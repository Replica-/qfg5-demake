"""python tools/floors.py: where the hero can walk, for F8: dist/floors/<picture>.png, as wide as the room's picture, 640 rows about its middle; 128 floor, 255 its edge.
From the game's own floors and cameras (tools/walkable.py). What stands in front of the floor is not left out."""
import os, sys
import numpy as np
from multiprocessing import Pool
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import walkable as W
O = W.R + 'dist/floors/'; TAU = 2 * np.pi
def one(n):
    try:
        cam = W.camera(n); x, y, h, a, b, cols = cam; im = Image.new('L', (4000, 640)); d = ImageDraw.Draw(im)
        for z, c in W.floors(n // 10):
            e = np.roll(c, -1, 0); k = np.clip(np.ceil(np.hypot(*(e - c).T) / .15), 1, 400).astype(int); c3, e3 = np.column_stack([c, z]), np.column_stack([e, np.roll(z, -1)]); p = np.concatenate([c3[i] + (e3[i] - c3[i]) * np.linspace(0, 1, k[i], endpoint=False)[:, None] for i in range(len(c))])
            z = np.append(p[:, 2], p[0, 2])
            if (h - z <= 0).any(): continue
            r = np.maximum(np.hypot(p[:, 0] - x, p[:, 1] - y), .05); t = np.unwrap(np.append(np.arctan2(p[:, 1] - y, p[:, 0] - x), np.arctan2(p[0, 1] - y, p[0, 0] - x))); col = (a - t) * W.TURN; row = 320 + np.minimum(W.TURN * (h - z) / np.append(r, r[0]), 3000)
            pts = list(zip(col, row))
            if abs(t[-1] - t[0]) > 3: pts += [(col[-1], 4000), (col[0], 4000)]                 # he can stand right under the camera
            s0 = -np.floor(col.min() / 4000) * 4000
            for s in (s0 - 4000, s0, s0 + 4000): d.polygon([(u + s, v) for u, v in pts], fill=128)
        m = np.asarray(im)[:, :cols] > 0
        if not m.any(): return n, 0
        q = m.copy()
        for ax, st in ((0, 1), (0, -1), (1, 1), (1, -1)): q &= np.roll(np.roll(m, st, ax), st, ax)
        q[:2] = m[:2]; q[-2:] = m[-2:]; Image.fromarray((m * 128 + (m & ~q) * 127).astype(np.uint8)).save(O + f'{n}.png'); return n, round(float(m.mean()), 3)
    except Exception as e: return n, repr(e)[:60]
if __name__ == '__main__':
    os.makedirs(O, exist_ok=True); ns = sorted(int(f[:-4]) for f in os.listdir(W.R + 'dist/backgrounds') if f[:-4].isdigit())
    with Pool(8) as p: out = p.map(one, ns)
    print(len(out), 'rooms; without a floor:', [o for o in out if not isinstance(o[1], float)])
