#!/usr/bin/env python3
"""Run Rhubarb on separate character dialogue tracks and build Blender viseme frames.

Audio inputs must be full-length timeline tracks (silence where that character is
not speaking), both aligned to the same episode start. Rhubarb is an external
binary and must be installed separately; this script never downloads it.
"""
from __future__ import annotations
import argparse
import json
import shutil
import subprocess
import tempfile
from pathlib import Path

from lipsync import convert


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--milo", type=Path, required=True, help="Milo full-timeline WAV")
    p.add_argument("--pip", type=Path, required=True, help="Pip full-timeline WAV")
    p.add_argument("--frames", type=int, required=True)
    p.add_argument("--fps", type=int, default=12)
    p.add_argument("--output", type=Path, default=Path("lipsync_frames.json"))
    p.add_argument("--rhubarb", default="rhubarb", help="Rhubarb executable path")
    a = p.parse_args()

    binary = shutil.which(a.rhubarb) if not Path(a.rhubarb).is_file() else a.rhubarb
    if not binary:
        p.error("Rhubarb executable not found. Install Rhubarb and pass --rhubarb.")
    if a.frames < 1 or a.fps < 1:
        p.error("--frames and --fps must be positive")
    for path in (a.milo, a.pip):
        if not path.is_file():
            p.error(f"Audio file does not exist: {path}")

    result = {"fps": a.fps, "frame_count": a.frames}
    with tempfile.TemporaryDirectory(prefix="milo-pip-lipsync-") as tmp:
        for speaker, audio in (("Milo", a.milo), ("Pip", a.pip)):
            target = Path(tmp) / f"{speaker.lower()}.json"
            proc = subprocess.run(
                [binary, "-f", "json", "-o", str(target), str(audio)],
                text=True, capture_output=True,
            )
            if proc.returncode:
                raise RuntimeError(
                    f"Rhubarb failed for {speaker} ({proc.returncode}): "
                    f"{proc.stderr.strip() or proc.stdout.strip()}"
                )
            document = json.loads(target.read_text(encoding="utf-8"))
            result[speaker] = convert(document, a.fps, a.frames)

    a.output.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(f"Created {a.frames} frames at {a.fps} fps for Milo and Pip: {a.output}")


if __name__ == "__main__":
    main()
