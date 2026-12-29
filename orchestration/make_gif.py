#!/usr/bin/env python3
"""Joins the frames of Tests/walk_up_test.py: walk_up.gif for people, side_by_side.png for agents, who may see only a GIF's first frame.
Usage: make_gif.py <folder with walkup_*.png> <folder to write to> <frames made after this time>"""
import pathlib, shutil, sys
from PIL import Image, ImageDraw

src, out, since = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2]), float(sys.argv[3])
files = [f for f in sorted(src.glob("walkup_*.png")) if f.stat().st_mtime >= since]
if files:
    shutil.copy(files[-1], out / "last_moment.png")
if len(files) > 1:
    times = [f.stat().st_mtime for f in files]
    small = []
    for f in files:
        im = Image.open(f).convert("RGB")
        small.append(im.resize((640, round(im.height * 640 / im.width))))
    small[0].save(out / "walk_up.gif", save_all=True, append_images=small[1:], duration=333, loop=0, optimize=True)
    pick = sorted({round(i * (len(small) - 1) / 11) for i in range(12)}) if len(small) > 12 else range(len(small))
    w, h = small[0].size
    cols = 3
    sheet = Image.new("RGB", (w * cols, h * -(-len(pick) // cols)))
    for at, i in enumerate(pick):
        spot = ((at % cols) * w, (at // cols) * h)
        sheet.paste(small[i], spot)
        ImageDraw.Draw(sheet).text((spot[0] + 8, spot[1] + 8), f"{times[i] - times[0]:.1f} s", fill="yellow", stroke_width=2, stroke_fill="black")
    sheet.save(out / "side_by_side.png")
if files:
    print(f"pictures from the walk-up: {len(files)} frames; look at side_by_side.png and last_moment.png in the screenshots folder")
