"""Offline CPU audition; no reference audio or production voice changes.
Install kokoro, soundfile, torch and upstream parler-tts in a compatible environment.
Run separately per engine. Record resolved dependencies before release.
"""
import argparse
import json
import pathlib
import time

LINES = [
    ("milo", "Wait... where did the rainbow go? Look, Pip! A tiny blue sparkle!"),
    ("pip", "Ooh, a clue! Come on, Milo. We can find the colours together."),
    ("milo", "But what if it's hiding? Oh! I think I see it."),
    ("pip", "You found it! Quick, let's give the sky its colours back!"),
]
VOICES = {"milo": "am_michael", "pip": "af_heart"}
DESCRIPTIONS = {
    "milo": "A youthful-sounding adult male voice, curious and playful, with expressive pitch, gentle pauses and clear close-miked speech in a quiet room.",
    "pip": "A bright adult female voice, friendly and mischievous, energetic but clearly articulated, with warm expressive pitch and clean close-miked speech.",
}

def main():
    p = argparse.ArgumentParser()
    p.add_argument("engine", choices=["kokoro", "parler"])
    p.add_argument("--out", default="auditions/matched")
    a = p.parse_args()
    import numpy as np
    import soundfile as sf
    import torch
    out = pathlib.Path(a.out) / a.engine
    out.mkdir(parents=True, exist_ok=True)
    torch.set_num_threads(4)
    if a.engine == "kokoro":
        from kokoro import KPipeline
        pipeline = KPipeline(lang_code="a", repo_id="hexgrad/Kokoro-82M")
        rate = 24000
        def synth(who, line):
            return np.concatenate([np.asarray(audio) for _, _, audio in pipeline(line, voice=VOICES[who], speed=1.0)])
    else:
        from parler_tts import ParlerTTSForConditionalGeneration
        from transformers import AutoTokenizer
        checkpoint = "parler-tts/parler-tts-mini-v1.1"
        model = ParlerTTSForConditionalGeneration.from_pretrained(checkpoint).eval()
        prompt = AutoTokenizer.from_pretrained(checkpoint)
        desc = AutoTokenizer.from_pretrained(model.config.text_encoder._name_or_path)
        rate = model.config.sampling_rate
        def synth(who, line):
            torch.manual_seed(42 if who == "milo" else 73)
            d = desc(DESCRIPTIONS[who], return_tensors="pt")
            t = prompt(line, return_tensors="pt")
            with torch.inference_mode():
                return model.generate(input_ids=d.input_ids, attention_mask=d.attention_mask, prompt_input_ids=t.input_ids, prompt_attention_mask=t.attention_mask).cpu().numpy().reshape(-1)
    report = []
    for i, (who, line) in enumerate(LINES):
        start = time.monotonic()
        audio = np.asarray(synth(who, line), dtype=np.float32).reshape(-1)
        if not audio.size or not np.isfinite(audio).all() or np.max(np.abs(audio)) < 0.001:
            raise ValueError("Invalid or silent sample")
        path = out / f"{i:02d}-{who}.wav"
        sf.write(path, audio, rate)
        decoded, sr = sf.read(path)
        assert sr == rate and len(decoded) == len(audio)
        report.append(dict(file=path.name, speaker=who, text=line, sample_rate=rate, seconds=len(audio)/rate, peak=float(np.max(np.abs(audio))), clipped_fraction=float(np.mean(np.abs(audio)>=1)), runtime=time.monotonic()-start))
    (out / "report.json").write_text(json.dumps({"engine":a.engine,"samples":report,"human_review":"pending","licensing":"candidate only; exact assets and revisions require verification"}, indent=2))
if __name__ == "__main__":
    main()
