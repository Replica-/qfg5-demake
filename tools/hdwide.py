"""<fooocus python> -s tools/hdwide.py n..: double-size picture of a widened room: the one it had (dist/backgrounds/hd, 1056 rows) in the middle, the new rows
of build/rooms/wide_done/<n>.png enlarged above and below -> build/rooms/wide_hd/<n>.png (1280 rows)"""
import os, sys
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import paintrooms as pr, hdrooms as hd
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/'; B = R + 'build/rooms/'
NS = sys.argv[1:]      # Fooocus empties the list
pr.fooocus(); os.makedirs(B + 'wide_hd', exist_ok=True); os.makedirs(B + 'before_wide/hd', exist_ok=True)
for n in NS:
    src = np.asarray(Image.open(B + f'wide_done/{n}.png').convert('RGB')); old = B + f'before_wide/hd/{n}.png'; live = R + f'dist/backgrounds/hd/{n}.png'
    if not os.path.exists(old) and os.path.exists(live) and Image.open(live).size[1] == 1056: Image.open(live).save(old)
    big = hd.enlarge(src, src.shape[1] == pr.ROUND).astype(np.float32)
    if os.path.exists(old):
        o = np.asarray(Image.open(old).convert('RGB')).astype(np.float32); f = np.clip(np.minimum(np.arange(1056), 1055 - np.arange(1056)) / 24, 0, 1)[:, None, None]
        big[112:1168] = big[112:1168] * (1 - f) + o * f
    Image.fromarray(big.clip(0, 255).astype(np.uint8)).save(B + f'wide_hd/{n}.png'); print('done', n, big.shape, flush=True)
