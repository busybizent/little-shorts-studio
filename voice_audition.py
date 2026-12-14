"""Generate a reproducible, longer-form Kokoro voice audition pack (no video render)."""
from pathlib import Path
import json
import numpy as np
import soundfile as sf
from kokoro import KPipeline

OUT = Path("voice-audition")
OUT.mkdir(exist_ok=True)

# Longer conversational passages avoid judging a voice only on very short utterances.
# Identical text is used across candidates. Punctuation supplies natural phrasing,
# but Kokoro does not expose a true emotion/prosody control in this pipeline.
tests = {
    "milo": (
        "Pip, wait! Did you see that? The rainbow was right over the Crystal Woods, "
        "and now... it's gone. Oh, look at the little silver sparkles on the path! "
        "Maybe they're clues. I feel a tiny bit nervous, but I'm curious too. "
        "Will you come and help me find where the colours went?"
    ),
    "pip": (
        "I'm right beside you, Milo! Whoa, those sparkles are dancing. "
        "Let's follow them, but nice and slowly. Hmm... this flower is glowing! "
        "I wonder if it knows something. Don't worry, little friend; we'll work it "
        "out together. Ready? One careful step, then another!"
    ),
}

# Candidates are chosen from the upstream voice catalogue's stronger published
# quality grades where possible. This is a shortlist for listening, not a ranking.
candidates = {
    "milo": ["af_heart", "af_bella", "bf_emma", "af_nicole", "af_sarah"],
    "pip": ["am_michael", "am_fenrir", "am_puck", "bm_george", "af_kore"],
}
pipelines = {
    "a": KPipeline(lang_code="a"),
    "b": KPipeline(lang_code="b"),
}
records = []
for character, voices in candidates.items():
    line = tests[character]
    for voice in voices:
        lang = "b" if voice.startswith("b") else "a"
        for speed in (0.95, 1.0):
            chunks = [
                np.asarray(chunk[2], dtype=np.float32)
                for chunk in pipelines[lang](line, voice=voice, speed=speed)
            ]
            if not chunks:
                raise RuntimeError(f"No audio generated for {voice}")
            # Preserve phrase boundaries instead of hard-joining every sentence.
            pieces = [np.zeros(2880, dtype=np.float32)]
            for index, chunk in enumerate(chunks):
                pieces.append(chunk)
                if index != len(chunks) - 1:
                    pieces.append(np.zeros(4320, dtype=np.float32))
            pieces.append(np.zeros(6000, dtype=np.float32))
            audio = np.concatenate(pieces)
            name = f"{character}-{voice}-speed{speed:.2f}.wav"
            sf.write(OUT / name, audio, 24000, subtype="PCM_16")
            records.append({
                "character": character, "voice": voice, "language": lang,
                "speed": speed, "text": line, "file": name,
                "sample_rate": 24000, "channels": 1,
                "duration_seconds": round(len(audio) / 24000, 2),
            })

manifest = {
    "note": (
        "Audition candidates only; no voice selected automatically. "
        "Listen for naturalness, intelligibility, warmth and character distinction. "
        "Kokoro exposes speed but no explicit emotion control; punctuation and "
        "phrase breaks are not a substitute for expressive acting."
    ),
    "model": "hexgrad/Kokoro-82M",
    "model_license": "Apache-2.0 (see upstream model card and preserve notices)",
    "model_card": "https://huggingface.co/hexgrad/Kokoro-82M",
    "voice_catalogue": "https://huggingface.co/hexgrad/Kokoro-82M/blob/main/VOICES.md",
    "candidates": records,
}
(OUT / "index.json").write_text(json.dumps(manifest, indent=2))
print(json.dumps({"count": len(records), "samples": records}, indent=2))
