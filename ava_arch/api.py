"""HTTP and WebSocket interfaces to the analysis engine."""

from fastapi import FastAPI, HTTPException, WebSocket, WebSocketDisconnect
from fastapi.responses import HTMLResponse, JSONResponse
from pydantic import BaseModel, Field, ValidationError

from .analysis import MAX_TEXT_LENGTH, analyze, generate_script
from .information_orbs import OrbCreate, OrbMerge, OrbStore, render_dashboard


app = FastAPI(title="AVA-ARCH", version="0.1.0")
orb_store = OrbStore()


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
    return {"items": orb_store.list(query=query, tag=tag), "count": len(orb_store.list(query=query, tag=tag))}


@app.post("/orbs", status_code=201)
def create_orb(request: OrbCreate) -> dict:
    try:
        return orb_store.create(request)
    except ValueError as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc


@app.get("/orbs/{serial}")
def get_orb(serial: str) -> dict:
    orb = orb_store.get(serial)
    if orb is None:
        raise HTTPException(status_code=404, detail="Information orb not found")
    return orb


@app.put("/orbs/{serial}")
def update_orb(serial: str, request: OrbCreate) -> dict:
    try:
        orb = orb_store.update(serial, request)
    except KeyError as exc:
        raise HTTPException(status_code=404, detail="Information orb not found") from exc
    except ValueError as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc
    return orb


@app.delete("/orbs/{serial}", status_code=204)
def delete_orb(serial: str) -> None:
    try:
        orb_store.delete(serial)
    except KeyError as exc:
        raise HTTPException(status_code=404, detail="Information orb not found") from exc


@app.post("/orbs/{serial}/merge")
def merge_orb(serial: str, request: OrbMerge) -> dict:
    try:
        return orb_store.merge(serial, request)
    except KeyError as exc:
        raise HTTPException(status_code=404, detail="Information orb not found") from exc


@app.get("/orbs/export/json")
def export_orbs() -> JSONResponse:
    return JSONResponse(
        content=orb_store.export(),
        headers={"Content-Disposition": 'attachment; filename="ava-information-orbs.json"'},
    )
