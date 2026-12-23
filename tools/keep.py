"""Blends details of the original room back into a repainted one, inside soft-edged ellipses.

  python keep.py <original.png> <painted.png> <out.png> [x,y,rx,ry]...
"""
import sys

from PIL import Image, ImageDraw, ImageFilter

old = Image.open(sys.argv[1]).convert("RGB")
new = Image.open(sys.argv[2]).convert("RGB").resize(old.size, Image.LANCZOS)
mask = Image.new("L", old.size)
for a in sys.argv[4:]:
    x, y, rx, ry = map(int, a.split(","))
    ImageDraw.Draw(mask).ellipse([x - rx, y - ry, x + rx, y + ry], fill=255)
new.paste(old, (0, 0), mask.filter(ImageFilter.GaussianBlur(3)))
new.save(sys.argv[3])
print(sys.argv[3], new.size)
