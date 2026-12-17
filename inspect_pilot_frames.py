#!/usr/bin/env python3
"""Create full-frame and speaker-aware mouth diagnostics from the actual render.

Pixel differences and Rhubarb labels are review aids, not proof of perceptual
audio/viseme synchronisation. The report keeps the final rendered mouth crops,
the intended speaker, and the corresponding source viseme together.
"""
from __future__ import annotations
import json
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageChops, ImageStat

frames_dir = Path("pilot_frames")
files = sorted(frames_dir.glob("*.png"))
if not files:
    raise SystemExit("No rendered PNG frames found")
shots = json.loads(Path("pilot_timing.json").read_text())[:2]  # The render workflow intentionally outputs only the first two dialogue turns.
lips = json.loads(Path("lipsync_frames.json").read_text())
fps = int(lips["fps"])
if fps != 24:
    raise SystemExit(f"Expected 24 fps diagnostics, got {fps}")
count = min(24, len(files))
indices = sorted({round(i * (len(files)-1) / max(1, count-1)) for i in range(count)})
chosen = [files[i] for i in indices]
regions = {
    "Milo": (125, 445, 235, 520),
    "Pip": (300, 455, 410, 530),
}
thumb_w, thumb_h, label_h, cols = 180, 320, 30, 4
rows = (len(chosen) + cols - 1) // cols
sheet = Image.new("RGB", (cols*thumb_w, rows*(thumb_h+label_h)), "#172033")
draw = ImageDraw.Draw(sheet)
font = ImageFont.load_default()
metrics = []
previous_full = None
previous_crops = {}
shot_ranges = []
cursor = 0
for shot in shots:
    end = cursor + int(shot["frames"])
    shot_ranges.append((cursor, end, shot["speaker"]))
    cursor = end
if len(files) != cursor:
    raise SystemExit(f"Rendered {len(files)} frames but timing describes {cursor}")
for name in ("Milo", "Pip"):
    if len(lips.get(name, [])) < len(files):
        raise SystemExit(f"{name} viseme timeline is shorter than the rendered preview")

for slot, path in enumerate(chosen):
    number = int(path.stem)
    frame_index = number - 1
    with Image.open(path) as source:
        frame = source.convert("RGB")
        frame.thumbnail((thumb_w, thumb_h), Image.Resampling.LANCZOS)
        full = source.convert("RGB").resize((96, 170))
        crops = {
            name: source.convert("RGB").crop(box).resize((96, 64), Image.Resampling.LANCZOS)
            for name, box in regions.items()
        }
    x, y = (slot % cols)*thumb_w, (slot // cols)*(thumb_h+label_h)
    sheet.paste(frame, (x, y))
    active_speaker = next((speaker for start, end, speaker in shot_ranges
                           if start <= frame_index < end), "unknown")
    cue_report = {}
    crop_diffs = {}
    for name in ("Milo", "Pip"):
        cue = lips[name][frame_index]
        cue_report[name] = {
            "cue": cue.get("cue", "X"),
            "opening": round(float(cue.get("opening", 0)), 3),
            "width": round(float(cue.get("width", 1)), 3),
            "is_listener_rest": name != active_speaker and cue.get("cue") == "X",
        }
        old = previous_crops.get(name)
        crop_diffs[name] = None if old is None else round(
            sum(ImageStat.Stat(ImageChops.difference(old, crops[name])).mean)/3, 3
        )
        previous_crops[name] = crops[name].copy()
    full_diff = None if previous_full is None else round(
        sum(ImageStat.Stat(ImageChops.difference(previous_full, full)).mean)/3, 3
    )
    previous_full = full.copy()
    draw.text((x+5, y+thumb_h+7), f"Frame {number} | {number/fps:.2f}s", fill="white", font=font)
    metrics.append({
        "frame": number,
        "time_seconds": round(number/fps, 3),
        "active_speaker": active_speaker,
        "visemes": cue_report,
        "mouth_crop_mean_abs_difference_from_previous_sample": crop_diffs,
        "whole_frame_mean_abs_difference": full_diff,
    })
sheet.save("pilot-contact-sheet.jpg", quality=90)

crop_w, crop_h, crop_label = 220, 130, 24
face_sheet = Image.new("RGB", (crop_w*2, len(chosen)*(crop_h+crop_label)), "#172033")
fd = ImageDraw.Draw(face_sheet)
for slot, path in enumerate(chosen):
    with Image.open(path) as source:
        frame = source.convert("RGB")
        for col, (name, box) in enumerate(regions.items()):
            crop = frame.crop(box).resize((crop_w, crop_h), Image.Resampling.LANCZOS)
            x, y = col*crop_w, slot*(crop_h+crop_label)
            face_sheet.paste(crop, (x, y))
            fd.text((x+5, y+crop_h+5), f"Frame {int(path.stem)} | {name} mouth", fill="white", font=font)
face_sheet.save("pilot-mouth-crops.jpg", quality=92)

Path("pilot-frame-diagnostics.json").write_text(json.dumps({
    "sampled_frames": len(chosen),
    "total_rendered_frames": len(files),
    "fps": fps,
    "warning": "Rhubarb labels and pixel differences are diagnostics only; they do not prove perceptual audio/viseme synchronisation.",
    "mouth_crop_regions_pixels": {name: list(box) for name, box in regions.items()},
    "frames": metrics,
}, indent=2) + "\n")
print(f"Created speaker-aware diagnostics and contact sheets from {len(chosen)} of {len(files)} rendered frames.")
