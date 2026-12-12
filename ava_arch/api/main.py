"""FastAPI application exposing the core analysis operations."""

from __future__ import annotations

from fastapi import FastAPI, File, HTTPException, UploadFile, WebSocket, WebSocketDisconnect

from ava_arch.api.schemas import MAX_TEXT_BYTES, AnalysisRequest, EntropyRequest
from ava_arch.core.entropy_calculator import EntropyCalculator
from ava_arch.core.markov_analyzer import MarkovChain
from ava_arch.core.neural_patterns import find_repeated_patterns
from ava_arch.core.script_processor import normalize_script

MAX_UPLOAD_BYTES = MAX_TEXT_BYTES

app = FastAPI(
    title="AVA-ARCH",
    description="Exploratory Markov and information-theoretic analysis of script text.",
    version="0.1.0",
)


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/analyze")
def analyze(request: AnalysisRequest) -> dict[str, object]:
    text = normalize_script(request.text)
    return {
        "length": len(text),
        "markov": MarkovChain(text).analyze(),
        "entropy": EntropyCalculator.analyze(text),
        "patterns": find_repeated_patterns(text),
    }


@app.post("/markov")
def markov(request: AnalysisRequest) -> dict[str, object]:
    return MarkovChain(normalize_script(request.text)).analyze()


@app.post("/entropy")
def entropy(request: EntropyRequest) -> dict[str, float | int]:
    return EntropyCalculator.analyze(
        normalize_script(request.text), renyi_alpha=request.renyi_alpha
    )


@app.post("/patterns")
def patterns(request: AnalysisRequest) -> dict[str, list[dict[str, object]]]:
    return {"patterns": find_repeated_patterns(normalize_script(request.text))}


@app.post("/upload")
async def upload(file: UploadFile = File(...)) -> dict[str, object]:
    content = bytearray()
    while chunk := await file.read(64 * 1024):
        content.extend(chunk)
        if len(content) > MAX_UPLOAD_BYTES:
            raise HTTPException(status_code=413, detail="Uploaded text exceeds 1 MB")
    try:
        text = normalize_script(bytes(content).decode("utf-8-sig"))
    except UnicodeDecodeError as error:
        raise HTTPException(status_code=400, detail="File must be valid UTF-8 text") from error
    return analyze(AnalysisRequest(text=text))


@app.websocket("/ws/analyze")
async def stream_analysis(websocket: WebSocket) -> None:
    await websocket.accept()
    try:
        while True:
            text = await websocket.receive_text()
            if len(text.encode("utf-8")) > MAX_UPLOAD_BYTES:
                await websocket.send_json({"error": "Text exceeds 1 MB"})
                continue
            await websocket.send_json(analyze(AnalysisRequest(text=text)))
    except WebSocketDisconnect:
        return
