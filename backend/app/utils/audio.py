import asyncio
import hashlib
import math
import os
import struct
import subprocess
import sys
import wave
from pathlib import Path

AUDIO_CACHE_DIR = Path(__file__).resolve().parents[2] / "audio_cache"


def _write_fallback_tone_wav(filepath: Path, duration_sec: float = 0.45) -> None:
    """Write a gentle notification chime WAV if OS speech synthesis is unavailable."""
    filepath.parent.mkdir(parents=True, exist_ok=True)
    sample_rate = 16000
    n_frames = int(sample_rate * duration_sec)
    with wave.open(str(filepath), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sample_rate)
        frames = bytearray()
        for i in range(n_frames):
            t = i / sample_rate
            env = math.sin(math.pi * min(1.0, i / n_frames))
            val = int(6000 * env * math.sin(2 * math.pi * 523.25 * t))
            frames.extend(struct.pack("<h", val))
        wf.writeframes(bytes(frames))


def _synthesize_windows_wav(text: str, filepath: Path) -> bool:
    if sys.platform != "win32":
        return False
    filepath.parent.mkdir(parents=True, exist_ok=True)
    safe_text = text.replace("'", " ").replace('"', " ").replace("`", " ")
    ps_script = (
        "Add-Type -AssemblyName System.Speech; "
        "$s = New-Object System.Speech.Synthesis.SpeechSynthesizer; "
        "$s.Rate = -1; "
        f"$s.SetOutputToWaveFile('{str(filepath)}'); "
        f"$s.Speak('{safe_text}'); "
        "$s.Dispose();"
    )
    try:
        res = subprocess.run(
            ["powershell", "-NoProfile", "-Command", ps_script],
            capture_output=True,
            timeout=10,
            check=False,
        )
        return res.returncode == 0 and filepath.exists() and filepath.stat().st_size > 100
    except Exception:
        return False


async def get_or_create_tts_wav(text: str, prefix: str = "tts") -> Path:
    """Generate and cache a real WAV audio file for spoken English text."""
    digest = hashlib.sha256(text.strip().encode("utf-8")).hexdigest()[:16]
    filepath = AUDIO_CACHE_DIR / f"{prefix}_{digest}.wav"
    if filepath.exists() and filepath.stat().st_size > 100:
        return filepath

    ok = await asyncio.to_thread(_synthesize_windows_wav, text, filepath)
    if not ok:
        await asyncio.to_thread(_write_fallback_tone_wav, filepath)
    return filepath
