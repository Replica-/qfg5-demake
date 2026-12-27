"""python tools/seams.py n..: evens out the join between the old rows and the 56 new ones above and below, build/rooms/wide/<n>.png (or wide_ext) -> build/rooms/wide_done/<n>.png"""
import os, sys
import numpy as np
from PIL import Image
from scipy import ndimage as nd
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/build/rooms/'; os.makedirs(R + 'wide_done', exist_ok=True); P = 56
for n in sys.argv[1:]:
    p = R + f'wide/{n}.png'; p = p if os.path.exists(p) else R + f'wide_ext/{n}.png'
    a = np.asarray(Image.open(p).convert('RGB')).astype(float); mode = 'wrap' if a.shape[1] == 4000 else 'nearest'
    for up in (True, False):
        b = a if up else a[::-1]                                  # b[P + 3] is the first row that is surely the old picture's
        diff = nd.median_filter(b[P + 4:P + 9].mean(0) - b[P - 7:P - 2].mean(0), (31, 1), mode=mode); diff = nd.gaussian_filter1d(np.clip(diff, -40, 40), 14, axis=0, mode=mode)
        diff *= np.exp(-(np.abs(diff).max(1, keepdims=True) / 27) ** 4)      # a large difference is another thing, not another shade
        f = np.concatenate([np.linspace(.25, 1, P - 1), [1, .9, .7, .45, .2]])[:, None, None]; b[:P + 4] += diff[None] * f
    Image.fromarray(a.clip(0, 255).astype(np.uint8)).save(R + f'wide_done/{n}.png'); print(n, a.shape)
