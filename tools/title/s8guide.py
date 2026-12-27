"""Picture 4 with its dragon as a small silhouette at the upper left, clear of the logo. -> s8g.png"""
import numpy as np
from PIL import Image, ImageFilter, ImageOps
R = 'E:/development/qfg5-demake/build/title/'
im = Image.open(R + 't/gen_9.png').convert('RGB'); box = (895, 65, 1120, 180); c = im.crop(box); a = np.asarray(c).astype(float); m = (a[..., 2] > a[..., 0] * .9) & (a[..., 0] < 120)
k = Image.fromarray((m * 255).astype(np.uint8)); s = 1.35; big = ImageOps.mirror(c.resize((int(c.width * s), int(c.height * s)), Image.LANCZOS)); kb = ImageOps.mirror(k.resize(big.size, Image.LANCZOS))
grown = k.filter(ImageFilter.MaxFilter(13)); sky = Image.fromarray(np.asarray(c)[:, ::-1].copy()).filter(ImageFilter.GaussianBlur(18)); im.paste(Image.composite(sky, c, grown.filter(ImageFilter.GaussianBlur(3))), box[:2])
dark = Image.new('RGB', big.size, (16, 18, 40)); im.paste(dark, (60, 70), kb); im.save(R + 's8g.png')
