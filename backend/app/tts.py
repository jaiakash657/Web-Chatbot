# app/tts.py
"""
Optional TTS module.

This demo includes a placeholder. For production, use ElevenLabs, Google Cloud TTS, Coqui, or gTTS.

Return bytes of an audio file (wav/mp3) that the frontend can play after base64 decoding.
"""

import asyncio

async def text_to_speech_bytes(text: str) -> bytes:
    # Try to plug in a real TTS provider here.
    # For demo we return an empty bytes (frontend should fallback to speechSynthesis).
    await asyncio.sleep(0.05)
    return b""  # empty -> client should use speechSynthesis fallback if audio missing
