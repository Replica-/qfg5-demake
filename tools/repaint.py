"""Repaints QFG5 backdrop crops in the hand-painted look of Quest for Glory 3 and 4, with the local
Fooocus install. Run with Fooocus's own Python:

  <fooocus>/python_embeded/python.exe -s repaint.py <in folder> <out folder> <denoise>...

Input pictures are named <anything>_day.png (QFG3: bright gouache) or <anything>_night.png (QFG4: dark, moody).
A whole panorama (wider than 1.7 times its height) is painted in overlapping pieces that are faded into each other and
saved at its own size as <anything>.png; one of 4000 columns goes all the way round, so its ends are joined too.
"""
import glob
import os
import sys

FOOOCUS = 'C:/development/fooocus/Fooocus_win64_2-5-0/Fooocus'
src, out, strengths = os.path.abspath(sys.argv[1]), os.path.abspath(sys.argv[2]), [float(a) for a in sys.argv[3:]]
os.makedirs(out, exist_ok=True)

COMMON = ('hand-painted background art from an early 1990s fantasy adventure game, traditional gouache painting on '
          'illustration board, visible brush strokes, crisp ink-like edges, simplified shapes, empty scene, no people, ')
STYLE = {
    'day': COMMON + 'warm saturated sunlight, ochre sand, turquoise shadows, lush painted foliage, storybook Mediterranean town',
    'night': COMMON + 'dark gothic mood, deep blue and violet shadows, glowing warm lamp light, gnarled organic shapes',
}
NEG = 'photo, photorealistic, 3d render, cgi, plastic, blurry, people, characters, text, watermark, signature, frame, border'

sys.argv = [sys.argv[0]]
sys.path.insert(0, FOOOCUS)
os.chdir(FOOOCUS)
import numpy as np
from PIL import Image
from modules import config
config.update_files()
from modules.patch import PatchSettings, patch_settings, patch_all
patch_all()
import modules.default_pipeline as pipeline
import modules.core as core

patch_settings[os.getpid()] = PatchSettings(sharpness=2.0, adaptive_cfg=7.0)
neg = pipeline.clip_encode(texts=[NEG], pool_top_k=1)


def paint(im, pos, denoise):
    im = im.resize((1216, 768), Image.LANCZOS)
    latent = core.encode_vae(vae=pipeline.final_vae, pixels=core.numpy_to_pytorch(np.asarray(im)))
    return Image.fromarray(pipeline.process_diffusion(
        positive_cond=pos, negative_cond=neg, steps=30, switch=30, width=1216, height=768, image_seed=7, callback=None,
        sampler_name='dpmpp_2m_sde_gpu', scheduler_name='karras', latent=latent, denoise=denoise, tiled=False,
        cfg_scale=5.0, disable_preview=True)[0])


def panorama(im, pos, denoise):
    src = np.asarray(im)
    h, w = src.shape[:2]
    tile, lap = round(h * 1216 / 768), round(h * 0.35)
    closed = w == 4000
    n = -(-w // (tile - lap)) if closed else max(1, -(-(w - lap) // (tile - lap)))
    starts = [round(i * w / n) for i in range(n)] if closed else [round(i * (w - tile) / max(1, n - 1)) for i in range(n)]
    total, weight = np.zeros((h, w, 3)), np.zeros((1, w, 1))
    for i, x in enumerate(starts):
        cols = np.arange(x, x + tile)
        cols = cols % w if closed else np.clip(cols, 0, w - 1)
        done = np.asarray(paint(Image.fromarray(src[:, cols]), pos, denoise).resize((tile, h), Image.LANCZOS), float)
        edge = np.minimum(np.arange(tile) + 1, tile - np.arange(tile)) / lap
        f = np.clip(edge * 1.6 - 0.3, 0.001, 1)  # keeps the outermost columns, where painting is least sure, out of it
        np.add.at(total, (slice(None), cols), done * f[None, :, None])
        np.add.at(weight, (slice(None), cols), f[None, :, None])
        print('piece', i + 1, 'of', n, flush=True)
    return Image.fromarray(np.clip(total / weight + 0.5, 0, 255).astype('uint8'))


for path in sorted(glob.glob(os.path.join(src, '*_*.png'))):
    stem = os.path.splitext(os.path.basename(path))[0]
    pos = pipeline.clip_encode(texts=[STYLE[stem.rsplit('_', 1)[1]]], pool_top_k=1)
    im = Image.open(path).convert('RGB')
    for d in strengths:
        if im.width > 1.7 * im.height:
            dst = os.path.join(out, stem.rsplit('_', 1)[0] + '.png')
            panorama(im, pos, d).save(dst)
        else:
            dst = os.path.join(out, '%s_%02d.png' % (stem, round(d * 100)))
            paint(im, pos, d).save(dst)
        print(dst, flush=True)
