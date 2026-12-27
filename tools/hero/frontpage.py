"""python build/hero/frontpage.py out.png [folder]: the vests of all front frames, standing, walking, running, sneaking, large"""
import sys, os
from PIL import Image, ImageDraw
D = sys.argv[2] if len(sys.argv) > 2 else 'art/hero/'
K = ['3-5-2-0'] + [f'3-{v}-2-{n}' for v in (0, 1, 2) for n in range(8) if os.path.exists(f'art/hero/3-{v}-2-{n}.png')]
o = Image.new('RGB', (7 * 300, -(-len(K) // 7) * 300), (70, 110, 150)); d = ImageDraw.Draw(o)
for i, k in enumerate(K):
    im = Image.open(D + k + '.png').convert('RGBA'); c = im.crop((0, int(im.height * .14), im.width, int(im.height * .5))); s = min(296 / c.width, 284 / c.height); c = c.resize((int(c.width * s), int(c.height * s)), Image.LANCZOS)
    o.paste(c, (i % 7 * 300, i // 7 * 300 + 14), c); d.text((i % 7 * 300 + 3, i // 7 * 300), k)
o.save(sys.argv[1])
