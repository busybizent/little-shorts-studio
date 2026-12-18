"""Align existing audition WAVs; never synthesize or modify source audio."""
import argparse
import json
import math
import subprocess
import tempfile
from pathlib import Path

SHAPES = set("ABCDEFGHX")

def align(source, output, binary):
    report = json.loads((source / "report.json").read_text())
    output.mkdir(parents=True, exist_ok=True)
    timeline = []
    offset = 0.4
    for sample in report["samples"]:
        speaker = sample["speaker"]
        if speaker not in ("milo", "pip"):
            raise ValueError("Unknown speaker")
        wav = source / sample["file"]
        duration = float(sample["seconds"])
        with tempfile.TemporaryDirectory() as tmp:
            dialog = Path(tmp) / "dialog.txt"
            dialog.write_text(sample["text"], encoding="utf-8")
            result = subprocess.run([binary, "-f", "json", "-r", "pocketSphinx",
                "-d", str(dialog), str(wav.resolve())], check=True,
                capture_output=True, text=True, timeout=180)
        data = json.loads(result.stdout)
        cues = data["mouthCues"]
        if not cues or abs(float(data["metadata"]["duration"]) - duration) > .03:
            raise ValueError("Missing cues or duration mismatch")
        previous = 0.0
        for cue in cues:
            start, end = float(cue["start"]), float(cue["end"])
            if not (math.isfinite(start) and math.isfinite(end) and
                    abs(start-previous) < .011 and start < end <= duration+.011
                    and cue["value"] in SHAPES):
                raise ValueError("Invalid cue: " + str(cue))
            previous = end
            timeline.append({"start": round(offset+start, 4),
                "end": round(offset+min(end,duration), 4),
                "milo": cue["value"] if speaker == "milo" else "X",
                "pip": cue["value"] if speaker == "pip" else "X"})
        if abs(previous-duration) > .03 or not any(c["value"] not in ("A","X") for c in cues):
            raise ValueError("Incomplete or static alignment")
        (output / (wav.stem+".json")).write_text(json.dumps(data, indent=2))
        offset += duration + .35
    (output / "timeline.json").write_text(json.dumps({
        "duration": offset, "default_shape": "X", "cues": timeline,
        "review": "Automatic cues only; visual and listening review pending"
    }, indent=2))

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--rhubarb", default="rhubarb")
    args = parser.parse_args()
    align(args.source, args.output, args.rhubarb)
