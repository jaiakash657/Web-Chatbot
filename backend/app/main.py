# app/main.py
import os
import base64
import asyncio
from fastapi import FastAPI, WebSocket, WebSocketDisconnect, HTTPException
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv

from app.ws_audio import AudioWebsocketHandler
from app.storage import Storage

load_dotenv()
ENABLE_SERVER_TTS = os.getenv("ENABLE_SERVER_TTS", "false").lower() in ("1", "true", "yes")

app = FastAPI(title="Customer Voice Bot - Backend")

# allow local dev from frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # tighten in prod
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# single global storage for demo. Replace with DB in production.
storage = Storage()
audio_ws_handler = AudioWebsocketHandler(storage, server_tts=ENABLE_SERVER_TTS)

@app.websocket("/ws/audio")
async def websocket_audio(ws: WebSocket):
    """
    WebSocket endpoint that accepts binary audio chunks and JSON control messages.
    Protocol (simple):
      - client sends JSON text frames: {"type":"meta","call_id":"...","action":"start"}
      - client sends binary audio frames for "audio_chunk"
      - client can send JSON text frames: {"type":"event","event":"end_call"}
    Server emits JSON frames:
      - {"type":"transcript","text":"..."}
      - {"type":"bot_text","text":"..."}
      - {"type":"bot_audio","audio_b64":"...","text":"..."}
      - {"type":"summary","summary":"..."}
    """
    await ws.accept()
    try:
        await audio_ws_handler.handle(ws)
    except WebSocketDisconnect:
        await audio_ws_handler.disconnect(ws)
    except Exception as e:
        # generic error
        print("WS error:", e)
        await audio_ws_handler.disconnect(ws)

@app.post("/summary")
async def get_summary(body: dict):
    """
    Example endpoint to summarize a saved transcript.
    Expects: { "call_id": "..." }
    """
    call_id = body.get("call_id")
    if not call_id:
        raise HTTPException(status_code=400, detail="call_id required")
    transcript = storage.get_transcript(call_id)
    if transcript is None:
        return JSONResponse({"ok": False, "error": "call not found"}, status_code=404)
    # For demo: echo transcript length + simple 'summary'. Replace with LLM summarizer.
    summary = {
        "duration_secs": storage.get_duration(call_id),
        "messages": len(transcript),
        "summary_text": "Summary: " + (transcript[:200] if isinstance(transcript, str) else "See transcript")
    }
    return {"ok": True, "summary": summary}
