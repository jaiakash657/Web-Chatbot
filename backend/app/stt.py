# app/stt.py
"""
STT placeholder.

Replace transcribe_audio_chunk() with a real STT streaming call:
- Deepgram Streaming API
- OpenAI Whisper (local or API)
- AssemblyAI etc.

The function accepts raw audio bytes (whatever you send from browser) and returns text.
"""

import asyncio

async def transcribe_audio_chunk(audio_bytes: bytes) -> str:
    # TODO: implement real STT here.
    # For now: return a simple placeholder echo or try to detect silence boundaries
    await asyncio.sleep(0.05)  # simulate compute latency
    # naive placeholder:
    return "[transcript placeholder] (replace with STT output)"
