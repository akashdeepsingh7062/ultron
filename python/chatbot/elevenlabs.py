"""Speak through ElevenLabs, using the voice chosen by VOICE_ID."""
import json
import os
import urllib.request
from pathlib import Path

VOICE_ID = os.environ.get("ELEVENLABS_VOICE_ID", "dXtC3XhB9GtPusIpNtQx")
MODEL_ID = "eleven_multilingual_v2"
KEY_FILE = Path(__file__).resolve().parent.parent / "elevenlabs_key.txt"


def api_key():
    key = os.environ.get("ELEVENLABS_API_KEY", "")
    if not key and KEY_FILE.exists():
        key = KEY_FILE.read_text(encoding="utf-8-sig")
    return key.strip()


def say(text):
    """Play text in the chosen voice. Raises on any failure."""
    request = urllib.request.Request(
        f"https://api.elevenlabs.io/v1/text-to-speech/{VOICE_ID}?output_format=pcm_16000",
        data=json.dumps({"text": text[:600], "model_id": MODEL_ID}).encode(),
        headers={"xi-api-key": api_key(), "Content-Type": "application/json"})
    with urllib.request.urlopen(request, timeout=20) as response:
        audio = response.read()
    import pyaudio
    player = pyaudio.PyAudio()
    try:
        stream = player.open(format=pyaudio.paInt16, channels=1, rate=16000, output=True)
        stream.write(audio)
        stream.stop_stream()
        stream.close()
    finally:
        player.terminate()
