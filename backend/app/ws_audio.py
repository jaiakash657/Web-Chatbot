# app/ws_audio.py
import json
import asyncio
import base64
from datetime import datetime

from app.stt import transcribe_audio_chunk
from app.llm import get_llm_response
from app.tts import text_to_speech_bytes

class AudioWebsocketHandler:
    """
    Handles one or more websocket connections. For demo simplicity, this class
    handles each websocket independently and stores per-call transcript in Storage.
    In production, you may create per-call actors, worker queues, and stream STT to models.
    """

    def __init__(self, storage, server_tts=False):
        self.storage = storage
        self.server_tts = server_tts
        # active connections mapping (ws -> metadata)
        self.connections = {}

    async def handle(self, ws):
        self.connections[ws] = {"call_id": None, "buffer": bytearray(), "started_at": datetime.utcnow()}
        while True:
            msg = await ws.receive()
            if "text" in msg and msg["text"] is not None:
                # JSON control message
                try:
                    payload = json.loads(msg["text"])
                except:
                    await ws.send_text(json.dumps({"type":"error","error":"invalid json"}))
                    continue

                ptype = payload.get("type")
                if ptype == "meta" and payload.get("action") == "start":
                    call_id = payload.get("call_id") or f"call_{int(datetime.utcnow().timestamp())}"
                    self.connections[ws]["call_id"] = call_id
                    self.storage.create_call(call_id)
                    await ws.send_text(json.dumps({"type":"meta","status":"started","call_id":call_id}))
                    continue
                if ptype == "event" and payload.get("event") == "end_call":
                    # finalize: flush STT of any buffered audio -> transcript
                    await self._flush_buffer_and_process(ws)
                    call_id = self.connections[ws]["call_id"]
                    # send a summary back
                    transcript = self.storage.get_transcript(call_id)
                    await ws.send_text(json.dumps({"type":"summary","summary":transcript}))
                    # store duration or other metadata if present
                    self.connections[ws]["ended_at"] = datetime.utcnow()
                    await ws.close()
                    return
                # any other JSON message
                await ws.send_text(json.dumps({"type":"info","received":payload}))
            elif "bytes" in msg and msg["bytes"] is not None:
                # binary audio chunk
                chunk = msg["bytes"]
                # naive: append chunk to buffer; every N bytes flush to STT
                conn = self.connections[ws]
                conn["buffer"].extend(chunk)
                if len(conn["buffer"]) > 16000 * 2 * 1.0:  # ~1 second @ 16kHz 16bit mono
                    await self._flush_buffer_and_process(ws)
            else:
                # ignore other frames
                pass

    async def _flush_buffer_and_process(self, ws):
        conn = self.connections[ws]
        buf = bytes(conn["buffer"])
        conn["buffer"].clear()
        if not buf:
            return
        try:
            # STT: returns text for this chunk
            text = await transcribe_audio_chunk(buf)
            if text:
                # save transcript
                call_id = conn["call_id"]
                self.storage.append_transcript(call_id, {"from":"user","text":text,"ts":datetime.utcnow().isoformat()})
                # notify client with partial transcript
                await ws.send_text(json.dumps({"type":"transcript","text":text}))
                # get LLM response
                bot_text = await get_llm_response(text)
                # save bot message
                self.storage.append_transcript(call_id, {"from":"bot","text":bot_text,"ts":datetime.utcnow().isoformat()})
                # respond: either send bot text or audio b64 if server TTS enabled
                if self.server_tts:
                    audio_bytes = await text_to_speech_bytes(bot_text)
                    audio_b64 = base64.b64encode(audio_bytes).decode("ascii")
                    await ws.send_text(json.dumps({"type":"bot_audio","text":bot_text,"audio_b64":audio_b64}))
                else:
                    await ws.send_text(json.dumps({"type":"bot_text","text":bot_text}))
        except Exception as e:
            print("Error processing buffer:", e)
            await ws.send_text(json.dumps({"type":"error","error":str(e)}))

    async def disconnect(self, ws):
        # attempt to flush leftover buffer
        try:
            await self._flush_buffer_and_process(ws)
        except:
            pass
        self.connections.pop(ws, None)
