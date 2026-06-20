import os
from pathlib import Path
import httpx
import soundfile as sf
import sounddevice as sd

_TTS_URL = "https://api.sarvam.ai/text-to-speech"
_OUT_PATH = Path("/tmp/sarvam_output.wav")

def speak(text: str) -> None:
    text = text[:2000]
    response = httpx.post(
        _TTS_URL,
        headers={"api-subscription-key": os.environ["SARVAM_API_KEY"]},
        json={
            "inputs": [text],
            "target_language_code": "en-IN",
            "speaker": "priya",
            "model": "bulbul:v3",
        },
        timeout=30,
    )
    if response.status_code != 200:
        raise RuntimeError(f"TTS failed [{response.status_code}]: {response.text}")
    data = response.json()
    import base64
    audio_b64 = data["audios"][0]
    audio_bytes = base64.b64decode(audio_b64)
    _OUT_PATH.write_bytes(audio_bytes)
    audio, samplerate = sf.read(_OUT_PATH)
    print(text)
    sd.play(audio, samplerate)
    sd.wait()
