"""Render captured Canvas fillRect commands to an illustrative QA contact sheet.

This is not a browser screenshot. The source is the exact generated page's
JavaScript executed by tests/test_offline.cjs --capture-ambient. Pillow is
optional and needed only to reproduce this documentation image.
"""
import argparse
import json
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont


def render_contact_sheet(source, destination):
    """Reconstruct each native 512×32 frame, then nearest-neighbor upscale it."""
    samples = json.loads(Path(source).read_text(encoding="utf-8"))
    sheet = Image.new("RGB", (1100, 620), "#0d141e")
    draw = ImageDraw.Draw(sheet)
    try:
        heading = ImageFont.truetype("DejaVuSans.ttf", 20)
        small = ImageFont.truetype("DejaVuSans.ttf", 13)
    except OSError:
        heading = small = ImageFont.load_default()
    draw.text((38, 20), "HERMES / AMBIENT SCENES", font=heading, fill="#81e8bb")
    draw.text((38, 50), "Native 512×32 pixel frames captured from the demo's drawing commands.",
              font=small, fill="#a8b5c8")
    for scene_index, (scene, frames) in enumerate(samples.items()):
        y = 90 + scene_index * 255
        draw.text((38, y), scene.upper(), font=heading, fill="#e8edf3")
        for frame_index, commands in enumerate(frames):
            frame = Image.new("RGB", (512, 32), "#05080c")
            pixels = ImageDraw.Draw(frame)
            for rect in commands:
                x, y0, w, h = (rect[key] for key in ("x", "y", "w", "h"))
                pixels.rectangle((x, y0, x + w - 1, y0 + h - 1), fill=rect["color"])
            frame = frame.resize((1024, 64), Image.Resampling.NEAREST)
            sheet.paste(frame, (38, y + 30 + frame_index * 69))
    sheet.save(destination)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", help="Captured JSON from the offline UI harness")
    parser.add_argument("destination", help="Output PNG contact sheet")
    args = parser.parse_args()
    render_contact_sheet(args.source, args.destination)
