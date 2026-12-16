#!/usr/bin/env python3
"""Create frame and face/mouth contact sheets from the actual Blender render.

Whole-frame differences are diagnostic only. The zoomed crops help a reviewer
judge whether each speaker's mouth is visibly changing; they do not prove
audio/viseme synchronisation by themselves.
"""
from __future__ import annotations
import json
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

frames_dir = Path("pilot_frames")
files = sorted(frames_dir.glob("*.png"))
if not files:
    raise SystemExit("No rendered PNG frames found")
count = min(24, len(files))
indices = sorted({round(i * (len(files)-1) / max(1, count-1)) for i in range(count)})
chosen = [files[i] for i in indices]
thumb_w, thumb_h, label_h, cols = 180, 320, 30, 4
rows = (len(chosen) + cols - 1) // cols
sheet = Image.new("RGB", (cols*thumb_w, rows*(thumb_h+label_h)), "#172033")
draw = ImageDraw.Draw(sheet)
font = ImageFont.load_default()
metrics = []
previous = None
for slot, path in enumerate(chosen):
    with Image.open(path) as source:
        frame = source.convert("RGB")
        frame.thumbnail((thumb_w, thumb_h), Image.Resampling.LANCZOS)
    x, y = (slot % cols)*thumb_w, (slot // cols)*(thumb_h+label_h)
    sheet.paste(frame, (x, y))
    number = int(path.stem)
    draw.text((x+5, y+thumb_h+7), f"Frame {number} | {number/12:.2f}s", fill="white", font=font)
    with Image.open(path) as source:
        current = source.convert("RGB").resize((96, 170))
    diff = None
    if previous is not None:
        import PIL.ImageChops as ImageChops
        import PIL.ImageStat as ImageStat
        diff = round(sum(ImageStat.Stat(ImageChops.difference(previous, current)).mean)/3, 3)
    metrics.append({"frame": number, "time_seconds": round(number/12, 3),
                    "whole_frame_mean_abs_difference": diff})
    previous = current.copy()
sheet.save("pilot-contact-sheet.jpg", quality=90)

# The current fixed two-character camera keeps the faces within these regions.
# Save paired, enlarged mouth crops for every sampled frame, including the
# non-speaking listener, so reviewers can compare active articulation vs rest.
crop_w, crop_h, crop_label = 220, 130, 24
face_sheet = Image.new("RGB", (crop_w*2, len(chosen)*(crop_h+crop_label)), "#172033")
fd = ImageDraw.Draw(face_sheet)
for slot, path in enumerate(chosen):
    with Image.open(path) as source:
        frame = source.convert("RGB")
        regions = [
            ("Milo mouth", (125, 445, 235, 520)),
            ("Pip mouth", (300, 455, 410, 530)),
        ]
        for col, (label, box) in enumerate(regions):
            crop = frame.crop(box).resize((crop_w, crop_h), Image.Resampling.LANCZOS)
            x, y = col*crop_w, slot*(crop_h+crop_label)
            face_sheet.paste(crop, (x, y))
            fd.text((x+5, y+crop_h+5), f"Frame {int(path.stem)} | {label}", fill="white", font=font)
face_sheet.save("pilot-mouth-crops.jpg", quality=92)

Path("pilot-frame-diagnostics.json").write_text(json.dumps({
    "sampled_frames": len(chosen),
    "total_rendered_frames": len(files),
    "fps": 12,
    "warning": "Whole-frame differences and fixed face crops are review aids only; they do not prove lip-sync.",
    "mouth_crop_regions_pixels": {"Milo": [125,445,235,520], "Pip": [300,455,410,530]},
    "frames": metrics
}, indent=2) + "\n")
print(f"Created full-frame and mouth-crop contact sheets from {len(chosen)} of {len(files)} rendered frames.")
