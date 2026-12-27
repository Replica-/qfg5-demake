"""Gives every painted vest the sprite's own light and shadow (chest plates, shadow under the chest), so that all frames show the same breastplate.
  python vestshade.py <out folder> [strength] [keys...]     reads art/hero, default all frames of before_cuirass"""
import sys, os, glob
sys.path[:0] = ['E:/development/qfg5-demake/build/hero']
import numpy as np, cuirass as C
from PIL import Image
import scipy.ndimage as nd
R = C.R; out = sys.argv[1]; os.makedirs(out, exist_ok=True); K = float(sys.argv[2]) if len(sys.argv) > 2 else .8
keys = sys.argv[3:] or sorted(os.path.basename(f)[:-4] for f in glob.glob(R + 'build/hero/before_cuirass/*.png'))
for key in keys:
    s, _, m, shade, _ = C.parts(key); p = Image.open(f'{R}art/hero/{key}.png').convert('RGBA'); a = np.asarray(p).astype(float)
    if m.shape != a.shape[:2] or m.max() < .5: p.save(f'{out}/{key}.png'); continue
    q = p.height / (s.shape[0] + 6); lum = a[..., :3] @ [.3, .59, .11]; v = m * (a[..., 3] > 128)
    f = lambda sg: nd.gaussian_filter(lum * v, sg * q) / np.maximum(nd.gaussian_filter(v, sg * q), 1e-3)
    have = f(.8) - f(5); d = (shade - have) * K * nd.gaussian_filter(v, q * .4)
    g = np.clip((lum + d) / np.maximum(lum, 1), .45, 1.9)[..., None]; a[..., :3] = a[..., :3] * g
    Image.fromarray(a.clip(0, 255).astype(np.uint8), 'RGBA').save(f'{out}/{key}.png')
print(len(keys), 'frames')
