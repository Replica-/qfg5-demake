"""How well each painted vest keeps the sprite's light and shadow: correlation and strength, worst first. python vestscore.py [n]"""
import sys, os, glob, json
sys.path[:0] = ['E:/development/qfg5-demake/build/hero']
import numpy as np, cuirass as C
from PIL import Image
import scipy.ndimage as nd
R = C.R; rows = []
for f in sorted(glob.glob(R + 'build/hero/before_cuirass/*.png')):
    key = os.path.basename(f)[:-4]; s, _, m, shade, _ = C.parts(key); a = np.asarray(Image.open(f'{R}art/hero/{key}.png').convert('RGBA')).astype(float)
    if m.shape != a.shape[:2] or (m > .5).sum() < 400: continue
    q = a.shape[0] / (s.shape[0] + 6); lum = a[..., :3] @ [.3, .59, .11]; v = m * (a[..., 3] > 128)
    g = lambda sg: nd.gaussian_filter(lum * v, sg * q) / np.maximum(nd.gaussian_filter(v, sg * q), 1e-3)
    have = g(.8) - g(5); w = v > .8; x, y = shade[w], have[w]
    rows.append((float(np.corrcoef(x, y)[0, 1]), float(y.std() / max(x.std(), 1e-3)), key))
rows.sort(); json.dump(rows, open(R + 'build/hero/cu/score.json', 'w'))
for r in rows[:int(sys.argv[1]) if len(sys.argv) > 1 else 40]: print('%.2f %.2f %s' % r)
c = np.array([r[0] for r in rows]); print('frames', len(rows), 'median corr %.2f' % np.median(c), 'below .3:', int((c < .3).sum()), 'below .45:', int((c < .45).sum()))
