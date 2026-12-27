"""Adds 56 more rows above and below to rooms of dist\\backgrounds (528 rows -> 640), so that the view can stand further back where the hero may walk right up to
the camera (tools/walkable.py says where). The added strip cannot be walked on: the game's floors stay as they are.
  <fooocus python> -s tools/widenrooms.py n..      -> build/rooms/wide/<n>.png
The old 528 rows are not touched. The new ones are outpainted as in paintrooms.py and painted over gently, for the same brush strokes."""
import os, sys
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import paintrooms as pr
pr.PAD, pr.HIGH = 56, 640
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/'
numbers = [int(a) for a in sys.argv[1:]]
pr.fooocus()
read = lambda p: np.asarray(Image.open(p).convert('RGB'))
encode = lambda text: pr.pipeline.clip_encode(texts=[text], pool_top_k=1)
head, patch = pr.config.downloading_inpaint_models('v2.6')
pr.head = head
pr.pipeline.refresh_everything('None', pr.config.default_base_model_name, [], [(patch, 1.0)], use_synthetic_refiner=True)
pr.base = pr.pipeline.final_unet
pr.neg = encode(pr.NEG_EXTEND)
for n in numbers:
    e = f'{ROOT}build/rooms/wide_ext/{n}.png'
    if os.path.exists(e): continue
    pr.pos = encode(pr.PLAIN + pr.scene(n))
    Image.fromarray(pr.extend(read(f'{ROOT}dist/backgrounds/{n}.png'), 11, any(a <= n <= b for a, b in pr.NATURAL))).save(e); print('extended', n, flush=True)
pr.pipeline.refresh_everything('None', pr.config.default_base_model_name, [], [], use_synthetic_refiner=False)
pr.iw.current_task = None      # or the sampler still thinks of the last piece
pr.neg = encode(pr.NEG_GENTLE)
for n in numbers:
    pr.pos = encode(pr.PAINTED + pr.scene(n)); old = read(f'{ROOT}build/rooms/wide_ext/{n}.png'); new = pr.paint(old, pr.GENTLE)
    y = np.arange(640); f = np.clip((np.minimum(y, 639 - y) - 56) / 16, 0, 1)[:, None, None]
    Image.fromarray(np.clip(old * f + new * (1 - f) + .5, 0, 255).astype(np.uint8)).save(f'{ROOT}build/rooms/wide/{n}.png'); print('done', n, flush=True)
