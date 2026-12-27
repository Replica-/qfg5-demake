"""The enlarged logo alone on black, for painting over. -> logo_g.png (1536x648)"""
import numpy as np
from PIL import Image
from scipy import ndimage as nd
R = 'E:/development/qfg5-demake/build/title/'; X0, S = 180, 4; c = lambda x: (x - X0) * S
m = np.asarray(Image.open(R + 'logo4/logo_src_x4.png').convert('RGB')).astype(float); k = m.max(2) > 40
k[207 * S:] = False; k[158 * S:, :c(395)] = False; k[158 * S:, c(468):] = False; k[200 * S:, :c(424)] = False; k[200 * S:, c(442):] = False
a = nd.gaussian_filter(nd.binary_dilation(nd.binary_closing(k, iterations=3), iterations=5).astype(float), 2)[..., None]
Image.fromarray((m * a).clip(0, 255).astype(np.uint8)).resize((1536, 648), Image.LANCZOS).save(R + 'logo_g.png')
