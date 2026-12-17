"""CPU-only Parler-TTS audition for Milo and Pip; never selects a production voice."""
from pathlib import Path
import json
import os

import numpy as np
import soundfile as sf
import torch
from parler_tts import ParlerTTSForConditionalGeneration
from transformers import AutoTokenizer

MODEL_ID = "parler-tts/parler-tts-mini-v1"
OUT = Path("parler-audition")
OUT.mkdir(exist_ok=True)

# Same two conversational lines as the existing Kokoro/Piper audition.
# These are style prompts, not voice cloning or references to real people.
TAKES = [
    {
        "character": "milo",
        "text": "Pip, wait! Did you see that? The rainbow was right over the Crystal Woods, and now... it's gone. Oh! Look at the little silver sparkles on the path. Maybe they're clues. I'm a tiny bit nervous, but I'm curious too. Will you come and help me?",
        "description": "A youthful, bright, light voice with a slightly higher pitch and a playful, curious, animated delivery. The character reacts with genuine surprise, then sounds warmly excited and gently reassuring. Natural conversational pacing, clear articulation, expressive pitch changes and small pauses. Very clear close-miked studio audio.",
    },
    {
        "character": "pip",
        "text": "I'm right beside you, Milo! Whoa, those sparkles are dancing. Let's follow them, but nice and slowly. Hmm... this flower is glowing! I wonder if it knows something. Don't worry, little friend; we'll work it out together. Ready? One careful step, then another!",
        "description": "A friendly, energetic, warm voice with a slightly lower, rounded pitch and a mischievous smile in the delivery. The character sounds lively and encouraging, with a playful reaction to surprises and a reassuring finish. Natural conversational pacing, clear articulation, expressive pitch changes and small pauses. Very clear close-miked studio audio.",
    },
]

def main():
    torch.set_num_threads(min(2, os.cpu_count() or 1))
    torch.manual_seed(23)
    model = ParlerTTSForConditionalGeneration.from_pretrained(
        MODEL_ID, low_cpu_mem_usage=True
    ).to("cpu")
    model.eval()
    text_tokenizer = AutoTokenizer.from_pretrained(MODEL_ID)
    description_tokenizer = AutoTokenizer.from_pretrained(
        model.config.text_encoder._name_or_path
    )
    records = []
    for take in TAKES:
        desc = description_tokenizer(
            take["description"], return_tensors="pt"
        ).input_ids
        prompt = text_tokenizer(take["text"], return_tensors="pt").input_ids
        with torch.inference_mode():
            audio = model.generate(
                input_ids=desc,
                prompt_input_ids=prompt,
                do_sample=True,
                temperature=1.0,
                guidance_scale=1.0,  # Disable classifier-free guidance to avoid incompatible unconditional DAC path.
            ).cpu().numpy().squeeze()
        if audio.ndim != 1 or not np.isfinite(audio).all() or np.max(np.abs(audio)) < 0.01:
            raise RuntimeError(f"Invalid generated audio for {take['character']}")
        filename = f"{take['character']}-parler-mini-v1.wav"
        sf.write(OUT / filename, audio, model.config.sampling_rate, subtype="PCM_16")
        info = sf.info(OUT / filename)
        records.append({
            "character": take["character"],
            "text": take["text"],
            "style_prompt": take["description"],
            "file": filename,
            "sample_rate": info.samplerate,
            "channels": info.channels,
            "duration_seconds": round(info.duration, 2),
            "size_bytes": (OUT / filename).stat().st_size,
        })
        print(f"Generated {filename}: {info.duration:.2f}s at {info.samplerate}Hz")
    (OUT / "manifest.json").write_text(json.dumps({
        "model": MODEL_ID,
        "model_license": "Apache-2.0 per upstream model card",
        "model_card": "https://huggingface.co/parler-tts/parler-tts-mini-v1",
        "purpose": "Human audition only; not a production selection.",
        "limitations": [
            "A valid WAV does not establish naturalness or intelligibility.",
            "A human must listen to both samples and compare them with Kokoro/Piper.",
            "Model licence does not by itself resolve every training-data or generated-audio rights question.",
            "Speaker descriptions are text prompts, not a guarantee of stable identity across all generations."
        ],
        "samples": records,
    }, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(records, indent=2))

if __name__ == "__main__":
    main()
