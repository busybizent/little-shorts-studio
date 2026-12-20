"""Run with Python 3.11, kokoro==0.9.4, soundfile, numpy and espeak-ng.
CPU only. Official model: https://huggingface.co/hexgrad/Kokoro-82M
Candidate voices are provisional; individual provenance and listening review pending.
No voice cloning, paid API or changes to existing renderer.
"""
from pathlib import Path
import json
import numpy as np
import soundfile as sf
from kokoro import KPipeline

OUT = Path("v3-audition")
LINES = [
    ("Milo", "Wait... where did the rainbow go?"),
    ("Pip", "Oh! Look under that sparkly leaf!"),
    ("Milo", "A tiny rainbow seed!"),
    ("Pip", "Quick, let's give it a little water."),
]
def main():
    OUT.mkdir(exist_ok=True)
    pipeline = KPipeline(lang_code="a", device="cpu")
    manifest = []
    for take, voices in enumerate([{"Milo":"af_sky","Pip":"am_fenrir"}, {"Milo":"af_heart","Pip":"am_puck"}], 1):
        for i, (speaker, line) in enumerate(LINES):
            voice = voices[speaker]
            chunks = [audio for _, _, audio in pipeline(line, voice=voice, speed=1.0)]
            audio = np.concatenate(chunks)
            assert audio.size and np.isfinite(audio).all()
            path = OUT / f"take{take}_{i}_{speaker}.wav"
            sf.write(path, audio, 24000, subtype="PCM_16")
            decoded, rate = sf.read(path)
            assert rate == 24000 and len(decoded) == len(audio)
            manifest.append(dict(file=path.name, speaker=speaker, text=line, voice=voice, duration=len(audio)/rate, peak=float(np.max(np.abs(decoded)))))
    (OUT/"manifest.json").write_text(json.dumps(manifest, indent=2))
if __name__ == "__main__":
    main()
