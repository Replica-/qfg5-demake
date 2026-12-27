"""Takes the pale lines out of the new boots: where a pixel became much lighter than it was, the old one stays. python bootclean.py <folder>"""
import sys, glob, os
import numpy as np
from PIL import Image
import scipy.ndimage as nd
R = 'E:/development/qfg5-demake/'; d = sys.argv[1]; n = 0
for f in sorted(glob.glob(d + '*.png')):
    k = os.path.basename(f); a = np.asarray(Image.open(f).convert('RGBA')).astype(float); b = np.asarray(Image.open(R + 'build/hero/before_boots/' + k).convert('RGBA')).astype(float)
    la, lb = a[..., :3].max(2), b[..., :3].max(2); pale = (la > lb + 30) & (la > 95) & (a[..., 3] > 40)
    pale |= (a[..., 3] > 40) & (b[..., 3] < 20) & (la > 95)          # light pixels where there was nothing
    if not pale.any(): continue
    m = nd.gaussian_filter(nd.binary_dilation(pale, iterations=2).astype(float), 1.0)[..., None]; o = a * (1 - m) + b * m
    Image.fromarray(o.clip(0, 255).astype(np.uint8), 'RGBA').save(f); n += 1
print(n, 'frames mended')
