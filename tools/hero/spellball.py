"""A blue ball of magic forming between the magic user's hands (view 140, loop 0, cels 4 to 10): a spark that grows from frame to frame, always at the same point (the user: "keep it centered in one pivot point").
  python spellball.py [folder]     from copies without the ball in m140/noball, into art/hero/ by default"""
import sys, os, shutil
sys.path[:0] = ['E:/development/qfg5-demake/build/hero']
import numpy as np, src, mage140 as M, magehands as H
from PIL import Image
R = M.R; W = M.W; NO = W + 'noball/'; dst = sys.argv[1] if len(sys.argv) > 1 else R + 'art/hero/'; os.makedirs(NO, exist_ok=True)
SIZE = {4: .9, 5: 1.5, 6: 2.2, 7: 2.9, 8: 3.6, 9: 4.6, 10: 5.4}          # radius in sprite pixels
OPAC = {4: .62, 5: .72, 6: .8, 7: .86, 8: .9, 9: 0, 10: 0}             # never solid (the user), and it fades away as it spreads at the end
rng = np.random.default_rng(140)
def between(c):
    s = src.raw(3, 140, 0, c); M.plain(c); a, b = H.HANDS[c]; return (a[0] + a[2] + b[0] + b[2]) / 4 - (M.plain.head[0] + M.plain.head[1]) / 2, s.height - (a[1] + a[3] + b[1] + b[3]) / 4
PIVOT = tuple(np.median([between(c) for c in (7, 8, 9, 10)], 0))          # where his hands meet in the last frames
print('pivot: %.1f right of the head, %.1f above the feet' % PIVOT)
for c, r in SIZE.items():
    if not OPAC[c]: shutil.copy(NO + f'3-140-0-{c}.png', dst); continue          # 9: the game draws it there, swelling and fading (drawBurst in src/chooser.cpp)
    f = f'3-140-0-{c}.png'
    if not os.path.exists(NO + f): shutil.copy(R + 'art/hero/' + f, NO)
    s = src.raw(3, 140, 0, c); _, chin = M.plain(c); hc = (M.plain.head[0] + M.plain.head[1]) / 2; p = Image.open(NO + f).convert('RGBA'); a = np.asarray(p).astype(float); qx, qy = p.width / (s.width + 6), p.height / (s.height + 6)
    cx, cy = (hc + PIVOT[0] + 3) * qx, (s.height - PIVOT[1] + 3) * qy; rad = r * qx        # one point for all frames: beside his head's middle, above his feet
    gy, gx = np.mgrid[:p.height, :p.width]; d = np.hypot(gx - cx, (gy - cy) * qx / qy * 1.0) / rad
    op = OPAC[c]; body = np.exp(-(d / .8) ** 2.4); core = np.exp(-(np.hypot(gx - (cx - rad * .25), gy - (cy - rad * .3)) / (rad * .45)) ** 2); halo = np.exp(-(d / 1.9) ** 2) * .6 * op
    col = np.array([70, 150, 255.]) * (1 - core[..., None] * .85) + np.array([235, 250, 255.]) * core[..., None] * .85
    k = np.clip(body * op + core * op * .5, 0, 1)[..., None]; out = a.copy(); out[..., :3] = a[..., :3] * (1 - k) + col * k
    out[..., :3] = np.clip(out[..., :3] + halo[..., None] * np.array([40, 110, 255.]) * (1 - k), 0, 255)                 # the glow lights what is round it
    out[..., 3] = np.maximum(a[..., 3], np.clip(body * 255 * op + halo * 330 - 40, 0, 255))
    for _ in range(int(3 + r * 2)):                                                                  # a few sparks round it
        an, di = rng.uniform(0, 6.283), rng.uniform(1.3, 2.1) * rad; sx_, sy_ = cx + np.cos(an) * di, cy + np.sin(an) * di; sp = np.exp(-(np.hypot(gx - sx_, gy - sy_) / (qx * .28)) ** 2)[..., None] * min(1, op / .4 + .25)
        out[..., :3] = out[..., :3] * (1 - sp) + np.array([200, 235, 255.]) * sp; out[..., 3] = np.maximum(out[..., 3], sp[..., 0] * 255)
    Image.fromarray(out.clip(0, 255).astype(np.uint8), 'RGBA').save(dst + f)
print('done')
