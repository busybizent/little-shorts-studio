#!/usr/bin/env python3
"""Fail the pilot before rendering if speaker visemes are missing or leak to listeners."""
import json
from pathlib import Path

shots = json.loads(Path("pilot_timing.json").read_text())
data = json.loads(Path("lipsync_frames.json").read_text())
fps = int(data["fps"])
expected = sum(int(s["frames"]) for s in shots)
assert data["frame_count"] == expected, (data["frame_count"], expected)
for name in ("Milo", "Pip"):
    cues = data.get(name)
    assert isinstance(cues, list) and len(cues) == expected, (name, len(cues or []), expected)

active_frames = {"Milo": 0, "Pip": 0}
active_shapes = {"Milo": set(), "Pip": set()}
rest_frames = {"Milo": 0, "Pip": 0}
offset = 0
for shot in shots:
    speaker = shot["speaker"]
    assert speaker in ("Milo", "Pip"), f"Unknown speaker: {speaker}"
    count = int(shot["frames"])
    listener = "Pip" if speaker == "Milo" else "Milo"
    for i in range(offset, offset + count):
        spoken = data[speaker][i]
        resting = data[listener][i]
        assert spoken["cue"] != "X" or float(spoken["opening"]) <= 0.03, (
            f"{speaker} has only rest cues throughout shot frame {i+1}"
        )
        if spoken["cue"] != "X" and float(spoken["opening"]) > 0.03:
            active_frames[speaker] += 1
            active_shapes[speaker].add(spoken["cue"])
        assert resting["cue"] == "X" and float(resting["opening"]) <= 0.03, (
            f"Listener {listener} is animated during {speaker}'s shot at frame {i+1}: {resting}"
        )
        rest_frames[listener] += 1
    offset += count

for name in ("Milo", "Pip"):
    assert active_frames[name] > 0, f"No visible speech visemes for {name}"
    assert len(active_shapes[name]) >= 2, (
        f"{name} has fewer than two distinct active mouth shapes: {active_shapes[name]}"
    )
    assert rest_frames[name] > 0, f"No listener-rest frames validated for {name}"
    print(f"{name}: {active_frames[name]} active frames, "
          f"{len(active_shapes[name])} mouth shapes, {rest_frames[name]} listener-rest frames")
print(f"PASS: speaker-specific viseme timelines cover {expected} frames at {fps} fps.")
