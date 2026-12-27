"""After the breastplate pass: the magic user's hands exactly as they were before it. python handsback.py <with hands folder> <folder to mend>"""
import sys, math
sys.path[:0] = ['E:/development/qfg5-demake/build/hero']
import numpy as np, src, magehands as H
from PIL import Image
a, b = sys.argv[1:3]
for c, hands in H.HANDS.items():
    s = src.raw(3, 140, 0, c); o = Image.open(f'{a}3-140-0-{c}.png').convert('RGBA'); n = Image.open(f'{b}3-140-0-{c}.png').convert('RGBA'); x = np.asarray(o).astype(float); y = np.asarray(n).astype(float)
    qx, qy = o.width / (s.width + 6), o.height / (s.height + 6); gy, gx = np.mgrid[:o.height, :o.width]; m = np.zeros(o.size[::-1])
    for wx, wy, fx, fy, _ in hands:
        cx, cy = ((wx + fx) / 2 + 3) * qx, ((wy + fy) / 2 + 3) * qy; r = math.hypot((fx - wx) * qx, (fy - wy) * qy) * .75 + qx
        m = np.maximum(m, np.clip((r - np.hypot(gx - cx, gy - cy)) / qx + .5, 0, 1))
    Image.fromarray((y * (1 - m[..., None]) + x * m[..., None]).clip(0, 255).astype(np.uint8), 'RGBA').save(f'{b}3-140-0-{c}.png')
