#!/usr/bin/env python3
"""Convert Rhubarb Lip Sync JSON mouth cues into deterministic Blender frame data.

Rhubarb is intentionally an external, separately licensed executable. This adapter
does not download it or bundle its models; pass its JSON exports for each speaker.
"""
from __future__ import annotations
import argparse
import json
from pathlib import Path

# Approximate cartoon viseme profiles: (horizontal width, vertical opening).
# A-H are Rhubarb's mouth-shape labels; X is rest/silence.
VISEME = {
    "A": (0.82, 0.08),  # closed / M, B, P
    "B": (0.90, 0.22),  # small
    "C": (1.00, 0.42),  # open
    "D": (1.08, 0.76),  # wide open
    "E": (0.94, 0.94),  # open, rounded
    "F": (0.78, 0.68),  # lower lip / teeth
    "G": (0.88, 0.50),  # F/V-like
    "H": (0.72, 0.30),  # narrow
    "X": (1.00, 0.025), # resting mouth
}

def convert(document: dict, fps: int, frame_count: int) -> list[dict]:
    cues = document.get("mouthCues")
    if not isinstance(cues, list):
        raise ValueError("Rhubarb JSON must contain a mouthCues array")
    frames = []
    for frame in range(frame_count):
        t = (frame + 0.5) / fps
        selected = "X"
        for cue in cues:
            if cue.get("start", 0) <= t < cue.get("end", 0):
                selected = cue.get("value", "X")
                break
        if selected not in VISEME:
            raise ValueError(f"Unknown Rhubarb mouth cue: {selected}")
        width, opening = VISEME[selected]
        frames.append({"cue": selected, "width": width, "opening": opening})
    return frames

def main() -> None:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--milo", required=True, type=Path, help="Rhubarb JSON for Milo")
    p.add_argument("--pip", required=True, type=Path, help="Rhubarb JSON for Pip")
    p.add_argument("--fps", type=int, default=12)
    p.add_argument("--frames", type=int, required=True, help="Total rendered frames")
    p.add_argument("--output", type=Path, default=Path("lipsync_frames.json"))
    a = p.parse_args()
    if a.fps < 1 or a.frames < 1:
        p.error("--fps and --frames must be positive")
    result = {
        "fps": a.fps,
        "frame_count": a.frames,
        "Milo": convert(json.loads(a.milo.read_text()), a.fps, a.frames),
        "Pip": convert(json.loads(a.pip.read_text()), a.fps, a.frames),
    }
    a.output.write_text(json.dumps(result, indent=2) + "\\n")
    print(f"Wrote {a.frames} frames of speaker-specific viseme cues to {a.output}")

if __name__ == "__main__":
    main()
