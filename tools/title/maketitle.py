"""The title picture: a painting with the game's own logo laid on. python maketitle.py <painting> [out] -> art/title.png (856x480)

The logo comes from a shot of the game's own menu (menu_orig.bmp, taken with dist/title.png out of the way), cut to
logo_src.png (856x480 frame, columns 180 to 692, rows 0 to 216) and enlarged four times by Fooocus's upscaler
(logo4/logo_src_x4.png): that takes out the dither and gives clean edges. logoguide.py leaves the lettering alone on
black, and it is painted over (denoise 0.42, seed 6, CFG 5: at 0.52 'for' became 'the'): tools/title/logo.png. It is cut
out at that size and reduced again."""
import sys
import numpy as np
from PIL import Image
from scipy import ndimage as nd
R = 'E:/development/qfg5-demake/'; X0, S = 180, 4
p = Image.open(sys.argv[1]).convert('RGB').resize((856, 489), Image.LANCZOS).crop((0, 0, 856, 480))
import os
# LOGO: another take of the lettering, on black
big = Image.open(os.environ.get('LOGO', R + 'tools/title/logo.png')).convert('RGB').resize((2048, 864), Image.LANCZOS); m = np.asarray(big).astype(float); mx = m.max(2)
# The lettering stands on black, and the tip of the V on a nearly black sky: everything lit there is lettering. Solid, with
# its own dark edge, so that shaded parts of the letters do not turn into the painting.
c = lambda x: (x - X0) * S
k = mx > 40; k[207 * S:] = False; k[158 * S:, :c(395)] = False; k[158 * S:, c(468):] = False; k[200 * S:, :c(424)] = False; k[200 * S:, c(442):] = False; k[205 * S:, :c(429)] = False; k[205 * S:, c(437):] = False
k = nd.binary_dilation(nd.binary_closing(k, iterations=3), iterations=3); lab, n = nd.label(k); size = nd.sum(k, lab, range(1, n + 1)); k = np.isin(lab, [i + 1 for i in range(n) if size[i] >= 150])
a = nd.gaussian_filter(k.astype(float), 1.6); w, h = big.width // S, big.height // S
small = lambda v: np.asarray(Image.fromarray(v.clip(0, 255).astype(np.uint8)).resize((w, h), Image.LANCZOS)).astype(float)
al = small(a * 255) / 255; rgb = small(m * a[..., None]) / np.maximum(al, 1e-3)[..., None]
A = np.zeros((480, 856)); A[:h, X0:X0 + w] = al; C = np.zeros((480, 856, 3)); C[:h, X0:X0 + w] = rgb
shade = nd.gaussian_filter(A, 5)                                                # a dark glow keeps it readable on the sky
o = np.asarray(p).astype(float) * (1 - shade[..., None] * .7); o = o * (1 - A[..., None]) + C * A[..., None]
Image.fromarray(o.clip(0, 255).astype(np.uint8)).save(sys.argv[2] if len(sys.argv) > 2 else R + 'art/title.png')
