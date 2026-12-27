"""How close to the camera can the hero walk? Reads the game's own floors and cameras.
  python tools/walkable.py                 every room picture, worst first -> build/walkable.txt
  python tools/walkable.py draw n out.png  the walkable floor drawn over the painted room (red: his feet are below the screen)
RGD/<room>.RGD: floor polygons (height, corners, for each edge what lies behind it or -1 for a wall). NOD/<picture>.NOD: the camera (x, y, height).
IMG/<picture>.IMG: the angles at the left and right edge. The pictures are cylinders, 4000 columns all the way round."""
import os, struct, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import spk
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/'
S = spk.Spk(spk.DEFAULT_DATA + '/CDN.SPK')
TURN, HALF, TALL = 4000 / (2 * np.pi), 230, 6.0     # pixels per radian; rows from the middle of the screen to its edge; the hero's height

def floors(room):
    """The largest connected floor: a list of (heights, corners), a height for each corner: a floor is a plane, given by its height at 0,0 and a normal from the table at h[16]."""
    b = S.read(f'RGD/{room}.RGD'); h = struct.unpack_from('<22I', b)
    w = np.frombuffer(b, '<i4', (h[12] - h[10]) // 4, h[10]); e = np.frombuffer(b, '<i4', h[11] * 6, h[12]).reshape(-1, 6)
    z = np.frombuffer(b, '<f8', h[2] * 9, h[3]).reshape(-1, 9); v = np.frombuffer(b, '<f8', h[13] * 2, h[14]).reshape(-1, 2)
    t = np.frombuffer(b, '<f8', h[15] * 3, h[16]).reshape(-1, 3)[np.frombuffer(b, '<i4', h[2] * 18, h[3]).reshape(-1, 18)[:, 12]]
    high = lambda i, q: z[i, 0] - (q @ t[i, :2]) / t[i, 2]
    regions, p = [], 0
    for _ in range(h[2]): regions.append(w[p + 1:p + 1 + w[p]]); p += 1 + w[p]
    side, up = {}, list(range(h[2]))
    def top(i):
        while up[i] != i: up[i] = up[up[i]]; i = up[i]
        return i
    for i, r in enumerate(regions):
        for k in r:
            if e[k, 4] != -1: side.setdefault(frozenset((int(e[k, 2]), int(e[k, 3]))), []).append(i)
    for s, m in side.items():
        at = v[list(s)].mean(0)
        for i in m[1:]:
            if abs(high(i, at) - high(m[0], at)) < 1.5 and min(t[i, 2], t[m[0], 2]) > .6: up[top(i)] = top(m[0])
    size = {}
    for i, r in enumerate(regions):
        c = v[e[r, 2]]; x, y = c[:, 0], c[:, 1]; size[top(i)] = size.get(top(i), 0) + abs((x * np.roll(y, -1) - y * np.roll(x, -1)).sum()) / 2
    big = max(size, key=size.get)
    return [(high(i, v[e[r, 2]]), v[e[r, 2]]) for i, r in enumerate(regions) if top(i) == big and len(r) > 2]

def camera(n):
    x, y, z = struct.unpack_from('>3d', S.read(f'NOD/{n}.NOD'), 40); i = S.read(f'IMG/{n}.IMG'); rows, cols = struct.unpack_from('>2I', i)
    a, b = struct.unpack_from('>2d', i, 20 - 0) if False else struct.unpack_from('>2d', i, 16 + 4 - 4)
    return x, y, z, a, b, cols

def spots(fl, near=(0, 0), step=.5, far=30):
    """Points on the floor within `far` of the camera, half a unit apart."""
    out = []
    gx, gy = np.meshgrid(np.arange(near[0] - far, near[0] + far, step), np.arange(near[1] - far, near[1] + far, step)); g = np.stack([gx.ravel(), gy.ravel()], 1)
    for z, c in fl:
        lo, hi = c.min(0), c.max(0); q = g[((g >= lo) & (g <= hi)).all(1)]
        if not len(q): continue
        d = np.roll(c, -1, 0) - c; s = d[None, :, 0] * (q[:, None, 1] - c[None, :, 1]) - d[None, :, 1] * (q[:, None, 0] - c[None, :, 0]); q = q[(s >= -1e-9).all(1) | (s <= 1e-9).all(1)]
        k = np.linalg.lstsq(np.column_stack([c, np.ones(len(c))]), z, rcond=None)[0]; out.append(np.column_stack([q, q @ k[:2] + k[2]]))
    return np.concatenate(out) if out else np.zeros((0, 3))

def project(p, cam):
    x, y, z, a, b, cols = cam; d = np.hypot(p[:, 0] - x, p[:, 1] - y); t = np.arctan2(p[:, 1] - y, p[:, 0] - x)
    col = ((a - t) % (2 * np.pi)) * TURN; return col, TURN * (z - p[:, 2]) / np.maximum(d, .05), d

if __name__ == '__main__':
    rooms = sorted((int(n[4:-4]) for n in S.entries if n.startswith('NOD/')))
    if len(sys.argv) > 1:
        from PIL import Image, ImageDraw
        n = int(sys.argv[2]); cam = camera(n); im = Image.open(f'{R}dist/backgrounds/{n}.png').convert('RGB'); d = ImageDraw.Draw(im); col, row, dist = project(spots(floors(n // 10), cam[:2], .5, 60), cam); print(cam)
        for c, r in zip(col, row):
            if c < im.width and r < im.height / 2: d.rectangle((c - 1, im.height / 2 + r - 1, c + 1, im.height / 2 + r + 1), fill=(255, 40, 40) if r > HALF else (60, 255, 60))
        im.save(sys.argv[3]); sys.exit()
    L, cache = [], {}
    for n in rooms:
        try:
            cam = camera(n); room = n // 10
            if room not in cache: cache[room] = floors(room)
            p = spots(cache[room], cam[:2]); col, row, d = project(p, cam); m = (col < cam[5]) & (row > 0); row, d = row[m], d[m]
            L.append((int((row > HALF).sum()) / 4, n, d.min() if len(d) else 99, row.max() if len(d) else 0, cam[5]))
        except Exception as x: print(n, repr(x)[:90])
    L.sort(reverse=True); t = ['floor with feet below the screen (square units), picture, nearest distance, lowest row (screen ends at 230), columns'] + ['%7.1f %d %5.1f %5d %d' % q for q in L]
    open(R + 'build/walkable.txt', 'w').write('\n'.join(t)); print('\n'.join(t[:45])); print(sum(q[0] > 0 for q in L), 'of', len(L))
