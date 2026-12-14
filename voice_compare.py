"""Create same-text Piper samples for comparison with the Kokoro audition pack."""
from pathlib import Path
import json
import subprocess
import sys
import soundfile as sf

ROOT = Path("voice-audition")
PIPER = ROOT / "piper"
PIPER.mkdir(parents=True, exist_ok=True)

TEXT = {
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

# Both voices are on Piper's upstream commercial-use list, subject to the
# exact downloaded MODEL_CARD and attribution obligations.
CANDIDATES = [
    ("milo", "en_US-joe-medium", "CC0 dataset; rdh base (CC0)"),
    ("milo", "en_US-mike-medium", "CC0 dataset; rdh base (CC0)"),
    ("pip", "en_GB-alba-medium", "CC BY 4.0 dataset; hifi_tts_92 base CC BY 4.0; attribution required"),
]

records = []
for character, voice, license_note in CANDIDATES:
    output = ROOT / f"piper-{character}-{voice}.wav"
    cmd = [
        sys.executable, "-m", "piper_tts",
        "--data-dir", str(PIPER),
        "-m", voice,
        "-f", str(output),
        "--", TEXT[character],
    ]
    subprocess.run(cmd, check=True)
    info = sf.info(output)
    records.append({
        "engine": "Piper TTS 1.6.1",
        "character": character,
        "voice": voice,
        "text": TEXT[character],
        "file": str(output),
        "license_note": license_note,
        "sample_rate": info.samplerate,
        "channels": info.channels,
        "duration_seconds": round(info.duration, 2),
    })

manifest_path = ROOT / "piper-manifest.json"
manifest_path.write_text(json.dumps({
    "purpose": "Human audition only; no automatic voice selection.",
    "engine_license": "GPL-3.0-or-later",
    "engine_source": "https://github.com/OHF-Voice/piper1-gpl",
    "commercial_voice_reference": "https://github.com/OHF-Voice/piper1-gpl/blob/main/docs/COMMERCIAL_USE.md",
    "voice_model_cards": [
        "piper/en/en_US/joe/medium/MODEL_CARD",
        "piper/en/en_US/mike/medium/MODEL_CARD",
        "piper/en/en_GB/alba/medium/MODEL_CARD",
    ],
    "candidates": records,
    "note": "Listen for naturalness, intelligibility, warmth, accent and character distinction. Preserve the included MODEL_CARD files. The project cannot listen to these samples automatically.",
}, indent=2) + "\n", encoding="utf-8")
print(json.dumps(records, indent=2))
