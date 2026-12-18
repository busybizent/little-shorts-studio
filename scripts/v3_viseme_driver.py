"""Apply Rhubarb timeline to named relative shape keys on two mouth meshes.
Run inside Blender; meshes must have Basis and A,B,C,D,E,F,G,H,X keys.
No rendering or changes to existing production workflow.
"""
import json
import math

SHAPES = "ABCDEFGHX"

def apply_timeline(scene, milo, pip, timeline_path):
    with open(timeline_path, encoding="utf-8") as f:
        data = json.load(f)
    fps = scene.render.fps / scene.render.fps_base
    cues = data["cues"]
    duration = float(data["duration"])
    if not math.isfinite(duration) or duration <= 0:
        raise ValueError("Invalid duration")
    previous = 0
    for cue in cues:
        if not previous <= cue["start"] < cue["end"] <= duration:
            raise ValueError("Overlapping or invalid cue")
        if any(cue[s] not in SHAPES for s in ("milo", "pip")):
            raise ValueError("Unknown shape")
        if cue["milo"] != "X" and cue["pip"] != "X":
            raise ValueError("Both characters speaking")
        previous = cue["end"]
    for obj in (milo, pip):
        keys = obj.data.shape_keys
        if keys is None or not keys.use_relative:
            raise ValueError("Relative shape keys required")
        if any(s not in keys.key_blocks for s in SHAPES):
            raise ValueError("Missing mouth shape on " + obj.name)
    scene.frame_start = 1
    scene.frame_end = math.ceil(duration * fps)
    index = 0
    for frame in range(1, scene.frame_end + 1):
        t = (frame - 1) / fps
        while index < len(cues) and cues[index]["end"] <= t:
            index += 1
        cue = cues[index] if index < len(cues) and cues[index]["start"] <= t else None
        for speaker, obj in (("milo", milo), ("pip", pip)):
            active = cue[speaker] if cue else "X"
            for shape in SHAPES:
                key = obj.data.shape_keys.key_blocks[shape]
                key.value = float(shape == active)
                key.keyframe_insert(data_path="value", frame=frame)
    scene.frame_set(1)
    return scene.frame_end
