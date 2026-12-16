#!/usr/bin/env python3
"""Create a compact, human-inspectable contact sheet of the actual Blender frames.

This is visual evidence, not an automatic lip-sync verdict. The frame-difference
figures only detect whole-frame changes; a reviewer must inspect the mouth crops.
"""
from __future__ import annotations
import json
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

frames_dir = Path("pilot_frames")
files = sorted(frames_dir.glob("*.png"))
if not files:
    raise SystemExit("No rendered PNG frames found")
# Keep all frames when short; otherwise sample 24 evenly across the shot.
count = min(24, len(files))
indices = sorted({round(i * (len(files)-1) / max(1, count-1)) for i in range(count)})
chosen = [files[i] for i in indices]
thumb_w, thumb_h = 180, 320
label_h, cols = 30, 4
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
    draw.text((x+5, y+thumb_h+7), f"Frame {number}  |  {number/12:.2f}s", fill="white", font=font)
    # Whole-frame mean absolute difference is deliberately labelled as such;
    # it cannot establish mouth motion or audio synchronisation.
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
Path("pilot-frame-diagnostics.json").write_text(json.dumps({
    "sampled_frames": len(chosen),
    "total_rendered_frames": len(files),
    "fps": 12,
    "warning": "Whole-frame differences are not mouth-specific and do not prove lip-sync.",
    "frames": metrics
}, indent=2) + "\n")
print(f"Created contact sheet from {len(chosen)} of {len(files)} actual rendered frames.")
