"""Take C's dragon into D (the two more realistic S8 paintings). -> s8final.png"""
import numpy as np
from PIL import Image
from scipy import ndimage as nd
R = 'E:/development/qfg5-demake/build/title/'


def dark(a):
    """Near black and not blue (hills and night sky are bluer), in the corner where the dragon flies."""
    m = np.zeros(a.shape[:2], bool); s = a[40:210, 60:360]
    m[40:210, 60:360] = (s.max(2) < 92) & (s[..., 2] - s[..., 0] < 26)
    return m


def largest(m):
    lab, n = nd.label(m); return lab == 1 + int(np.argmax(nd.sum(m, lab, range(1, n + 1))))


c = np.asarray(Image.open(R + 's8_0.55/s8g_6.png').convert('RGB')).astype(float); d = np.asarray(Image.open(R + 's8_0.55/s8g_7.png').convert('RGB')).astype(float)
mc = nd.binary_opening(dark(c)); mc[:86, :285] = False; mc = largest(mc)          # without the dark line where C's sky turns orange
all_d = dark(d); md = largest(nd.binary_opening(all_d))
ys, xs = np.nonzero(md); near = np.zeros_like(md); near[max(ys.min() - 8, 100):ys.max() + 25, xs.min() - 25:xs.max() + 25] = True       # its tail and claws are loose pieces
lab, n = nd.label(all_d & near & ~nd.binary_dilation(md, iterations=2)); small = np.isin(lab, [i for i in range(1, n + 1) if (lab == i).sum() < 700])      # not the hill below
hole = nd.binary_dilation(md | small, iterations=9)
w = (~hole & (d[..., 0] > 150) & (d[..., 0] > d[..., 2] + 60)).astype(float)       # D's dragon out: the orange sky round it, spread inwards
fill = np.dstack([nd.gaussian_filter(d[..., i] * w, 16) for i in range(3)]) / np.maximum(nd.gaussian_filter(w, 16), 1e-3)[..., None]
k = nd.gaussian_filter(hole.astype(float), 3)[..., None]; d = d * (1 - k) + fill * k
dy, dx = [int(round(q - p)) for p, q in zip(nd.center_of_mass(mc), nd.center_of_mass(md))]; dy -= 22                        # clear of the hills
a = nd.gaussian_filter(nd.binary_dilation(mc).astype(float), .8)[..., None]
a, cc = np.roll(a, (dy, dx), (0, 1)), np.roll(c, (dy, dx), (0, 1)); d = d * (1 - a) + cc * a
Image.fromarray(d.clip(0, 255).astype(np.uint8)).save(R + 's8final.png')
