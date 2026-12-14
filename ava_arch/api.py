"""HTTP and WebSocket interfaces to the analysis engine."""

from fastapi import FastAPI, HTTPException, WebSocket, WebSocketDisconnect
from pydantic import BaseModel, Field, ValidationError

from .analysis import MAX_TEXT_LENGTH, analyze, generate_script


app = FastAPI(title="AVA-ARCH", version="0.1.0")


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
