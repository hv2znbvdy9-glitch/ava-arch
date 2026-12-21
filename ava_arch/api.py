"""HTTP and WebSocket interfaces to the analysis engine."""

import asyncio

from fastapi import FastAPI, HTTPException, Request, WebSocket, WebSocketDisconnect
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.responses import StreamingResponse
from pydantic import BaseModel, Field, ValidationError

from .analysis import MAX_TEXT_LENGTH, analyze, generate_script
from .information_orbs import LiveOrbUpdate, OrbCreate, OrbMerge, OrbStore, render_dashboard
from .interconnect import OrbEventHub


app = FastAPI(title="AVA-ARCH", version="0.1.0")
orb_store = OrbStore()
orb_events = OrbEventHub()


class AnalysisRequest(BaseModel):
    text: str = Field(min_length=1, max_length=MAX_TEXT_LENGTH)
    alpha: float = Field(default=2.0, gt=0, allow_inf_nan=False)
    window_size: int = Field(default=32, ge=1, le=MAX_TEXT_LENGTH)


class GenerateRequest(BaseModel):
    alphabet: str = Field(min_length=1, max_length=MAX_TEXT_LENGTH)
    length: int = Field(ge=1, le=MAX_TEXT_LENGTH)
    seed: int | None = None


@app.get("/health")
def health() -> dict:
    return {"status": "ok"}


@app.post("/analyze")
def analyze_request(request: AnalysisRequest) -> dict:
    return analyze(request.text, request.alpha, request.window_size)


@app.post("/generate")
def generate_request(request: GenerateRequest) -> dict:
    try:
        return {"text": generate_script(request.alphabet, request.length, request.seed)}
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc


@app.websocket("/ws/analyze")
async def analyze_stream(websocket: WebSocket) -> None:
    await websocket.accept()
    try:
        while True:
            message = await websocket.receive_text()
            try:
                request = AnalysisRequest.model_validate_json(message)
                result = analyze(request.text, request.alpha, request.window_size)
            except ValidationError:
                await websocket.send_json({"error": "Invalid analysis request"})
            else:
                await websocket.send_json(result)
    except WebSocketDisconnect:
        pass


@app.get("/dashboard", response_class=HTMLResponse)
def dashboard() -> str:
    return render_dashboard(orb_store.list())


@app.get("/orbs")
def list_orbs(query: str = "", tag: str = "") -> dict:
    items = orb_store.list(query=query, tag=tag)
    return {"items": items, "count": len(items)}


@app.post("/orbs", status_code=201)
async def create_orb(request: OrbCreate) -> dict:
    try:
        orb = orb_store.create(request)
    except ValueError as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc
    await orb_events.publish("kugel-changed", orb)
    return orb


@app.get("/orbs/{serial}")
def get_orb(serial: str) -> dict:
    orb = orb_store.get(serial)
    if orb is None:
        raise HTTPException(status_code=404, detail="Information orb not found")
    return orb


@app.put("/orbs/{serial}")
async def update_orb(serial: str, request: OrbCreate) -> dict:
    try:
        orb = orb_store.update(serial, request)
    except KeyError as exc:
        raise HTTPException(status_code=404, detail="Information orb not found") from exc
    except ValueError as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc
    await orb_events.publish("kugel-changed", orb)
    return orb


@app.delete("/orbs/{serial}", status_code=204)
async def delete_orb(serial: str) -> None:
    try:
        orb_store.delete(serial)
    except KeyError as exc:
        raise HTTPException(status_code=404, detail="Information orb not found") from exc
    await orb_events.publish("kugel-changed", {"serial": serial, "deleted": True})


@app.post("/orbs/{serial}/merge")
async def merge_orb(serial: str, request: OrbMerge) -> dict:
    try:
        orb = orb_store.merge(serial, request)
    except KeyError as exc:
        raise HTTPException(status_code=404, detail="Information orb not found") from exc
    await orb_events.publish("kugel-changed", orb)
    return orb


@app.post("/interconnect/update")
async def update_live_orb(request: LiveOrbUpdate) -> dict:
    try:
        orb = orb_store.update_live(request)
    except KeyError as exc:
        raise HTTPException(status_code=404, detail="Information orb not found") from exc
    except LookupError as exc:
        raise HTTPException(status_code=404, detail="Linked information orb not found") from exc
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    await orb_events.publish("kugel-changed", orb)
    return orb


@app.get("/interconnect/events")
async def interconnect_events(request: Request) -> StreamingResponse:
    async def stream():
        queue = orb_events.subscribe()
        try:
            snapshot = {"items": orb_store.list()}
            yield orb_events.encode(0, "snapshot", snapshot)
            while not await request.is_disconnected():
                try:
                    event_id, name, payload = await asyncio.wait_for(queue.get(), timeout=15)
                    yield orb_events.encode(event_id, name, payload)
                except asyncio.TimeoutError:
                    yield ": keep-alive\n\n"
        finally:
            orb_events.unsubscribe(queue)

    return StreamingResponse(
        stream(),
        media_type="text/event-stream",
        headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
    )


@app.get("/orbs/export/json")
def export_orbs() -> JSONResponse:
    return JSONResponse(
        content=orb_store.export(),
        headers={"Content-Disposition": 'attachment; filename="ava-information-orbs.json"'},
    )
