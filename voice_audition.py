"""Generate a small, reproducible Kokoro voice audition pack (no video render)."""
from pathlib import Path
import json
import numpy as np
import soundfile as sf
from kokoro import KPipeline

OUT = Path("voice-audition")
OUT.mkdir(exist_ok=True)
pipeline = KPipeline(lang_code="a")
# Same lines across candidates make listening comparisons fair.
tests = {
    "milo": "Oh! Pip, look! The rainbow has disappeared. Where did all the colours go?",
    "pip": "Hmm... I can see a tiny sparkle near that mushroom. Come on, let's take a closer look!",
}
candidates = {
    "milo": ["af_bella", "af_nicole", "af_sarah", "af_heart"],
    "pip": ["am_michael", "am_adam", "am_echo", "am_fenrir"],
}
records = []
for character, voices in candidates.items():
    for voice in voices:
        for speed in (0.92, 1.0):
            line = tests[character]
            pieces = [np.asarray(chunk[2], dtype=np.float32)
                      for chunk in pipeline(line, voice=voice, speed=speed)]
            audio = np.concatenate(pieces) if pieces else np.zeros(1, dtype=np.float32)
            # Small leading/trailing room tone helps judge natural phrasing.
            audio = np.concatenate([np.zeros(4800, dtype=np.float32), audio,
                                    np.zeros(7200, dtype=np.float32)])
            name = f"{character}-{voice}-speed{speed:.2f}.wav"
            sf.write(OUT / name, audio, 24000, subtype="PCM_16")
            records.append({
                "character": character, "voice": voice, "speed": speed,
                "text": line, "file": name, "sample_rate": 24000,
                "duration_seconds": round(len(audio) / 24000, 2),
            })
(OUT / "index.json").write_text(json.dumps({
    "note": "Audition candidates only; no voice selected automatically.",
    "model": "hexgrad/Kokoro-82M",
    "model_license_reference": "https://huggingface.co/hexgrad/Kokoro-82M",
    "package_reference": "https://github.com/hexgrad/kokoro",
    "candidates": records,
}, indent=2))
print(json.dumps(records, indent=2))
