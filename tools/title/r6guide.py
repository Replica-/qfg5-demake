"""R6 with a small dragon silhouette in the orange sky at the right, clear of the logo. -> r6g.png"""
import numpy as np
from PIL import Image, ImageOps
R = 'E:/development/qfg5-demake/build/title/'
c = Image.open(R + 't/gen_9.png').convert('RGB').crop((895, 65, 1120, 180)); a = np.asarray(c).astype(float); k = Image.fromarray((((a[..., 2] > a[..., 0] * .9) & (a[..., 0] < 120)) * 255).astype(np.uint8))
im = Image.open(R + 'r/gen_16.png').convert('RGB'); s = .8; kb = ImageOps.mirror(k.resize((int(k.width * s), int(k.height * s)), Image.LANCZOS))
im.paste(Image.new('RGB', kb.size, (14, 14, 34)), (1085, 128), kb); im.save(R + 'r6g.png')
