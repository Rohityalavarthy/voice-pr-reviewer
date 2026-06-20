from pathlib import Path
import sounddevice as sd
import soundfile as sf
import numpy as np

_WAV_PATH = Path("/tmp/sarvam_input.wav")

def record(duration_seconds: int = 10, sample_rate: int = 16000) -> Path:
    print(f"Recording for {duration_seconds} seconds... speak now.")
    audio = sd.rec(
        int(duration_seconds * sample_rate),
        samplerate=sample_rate,
        channels=1,
        dtype="int16",
    )
    sd.wait()
    sf.write(_WAV_PATH, audio, sample_rate)
    print("Recording complete.")
    return _WAV_PATH
