import os
from pathlib import Path
import httpx

_STT_URL = "https://api.sarvam.ai/speech-to-text"

def transcribe(wav_path: Path) -> str:
    api_key = os.environ["SARVAM_API_KEY"]
    with open(wav_path, "rb") as f:
        response = httpx.post(
            _STT_URL,
            headers={"api-subscription-key": api_key},
            data={"language_code": "en-IN", "model": "saaras:v3"},
            files={"file": ("audio.wav", f, "audio/wav")},
            timeout=30,
        )
    if response.status_code != 200:
        raise RuntimeError(f"STT failed [{response.status_code}]: {response.text}")
    transcript = response.json().get("transcript", "")
    if not transcript:
        raise RuntimeError("STT returned empty transcript")
    return transcript
