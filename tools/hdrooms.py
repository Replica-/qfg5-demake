"""Paints the rooms of dist\\backgrounds again in double size, for dist\\backgrounds\\hd, with the local Fooocus.

  <fooocus python> -s tools/hdrooms.py <from> <to> <denoise> n..

The finished painting is enlarged (Fooocus's ESRGAN), painted over lightly piece by piece, and its own broad colours put back, so
that the scene stays the one that is in the game. Pictures that exist already are left alone, so a stopped run can be continued.
"""
import os
import sys
import time

import numpy as np
from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import paintrooms as pr

K = 2
TALL, WIDE, LAP = 1088, 960, 200  # a piece as it is painted (rows, columns) and how far neighbours overlap


def enlarge(src, round_):
    """K times the size, by ESRGAN in pieces that overlap."""
    from modules.upscaler import perform_upscale
    h, w = src.shape[:2]
    out = np.zeros((h * K, w * K, 3), np.uint8)
    step, m = 480, 24
    for x in range(0, w, step):
        n = min(step, w - x)
        cols = np.arange(x - m, x + n + m)
        cols = cols % w if round_ else np.clip(cols, 0, w - 1)
        big = Image.fromarray(np.asarray(perform_upscale(np.ascontiguousarray(src[:, cols]))))
        big = np.asarray(big.resize((len(cols) * K, h * K), Image.LANCZOS))
        out[:, x * K:(x + n) * K] = big[:, m * K:(m + n) * K]
    return out


def paint(src, strength, pos, neg):
    import scipy.ndimage as nd
    round_ = src.shape[1] == pr.ROUND
    big = enlarge(src, round_)
    h, w = big.shape[:2]
    if round_:
        n = -(-w // (WIDE - LAP))
        starts, wide = [round(i * w / n) for i in range(n)], WIDE
    else:
        wide = min(w // 64 * 64, WIDE)
        n = max(1, -(-(w - LAP) // (wide - LAP))) if w > wide else 1
        starts = [round(i * (w - wide) / max(1, n - 1)) for i in range(n)]
    total, weight = np.zeros(big.shape, np.float32), np.zeros((1, w, 1), np.float32)
    for x in starts:
        cols = np.arange(x, x + wide) % w
        im = np.asarray(Image.fromarray(big[:, cols]).resize((wide, TALL), Image.LANCZOS))
        latent = pr.core.encode_vae(vae=pr.pipeline.final_vae, pixels=pr.core.numpy_to_pytorch(im))
        done = pr.pipeline.process_diffusion(
            positive_cond=pos, negative_cond=neg, steps=24, switch=24, width=wide, height=TALL, image_seed=7, callback=None,
            sampler_name='dpmpp_2m_sde_gpu', scheduler_name='karras', latent=latent, denoise=strength, tiled=False, cfg_scale=5.0,
            disable_preview=True)[0]
        done = np.asarray(Image.fromarray(done).resize((wide, h), Image.LANCZOS), np.float32)
        edge = np.minimum(np.arange(wide) + 1, wide - np.arange(wide)) / LAP
        f = np.clip(edge * 1.6 - 0.3, 0.001, 1)[None, :, None]
        total[:, cols] += done * f
        weight[:, cols] += f
    out = total / weight
    mode = ['nearest', 'wrap' if round_ else 'nearest', 'nearest']
    blur = lambda a: nd.gaussian_filter(a.astype(np.float32), (10 * K, 10 * K, 0), mode=mode)
    out += 0.9 * (blur(big) - blur(out))
    return np.clip(out + 0.5, 0, 255).astype(np.uint8)


if __name__ == '__main__':
    src, dst, strength = os.path.abspath(sys.argv[1]), os.path.abspath(sys.argv[2]), float(sys.argv[3])
    numbers = [int(a) for a in sys.argv[4:]] or sorted(int(f[:-4]) for f in os.listdir(src) if f[:-4].isdigit())
    os.makedirs(dst, exist_ok=True)
    pr.fooocus()
    encode = lambda text: pr.pipeline.clip_encode(texts=[text], pool_top_k=1)
    for n in numbers:
        path = '%s/%d.png' % (dst, n)
        if os.path.exists(path):
            continue
        t = time.time()
        broad = any(a <= n <= b for a, b in pr.BROAD)
        figures = not broad and pr.scene(n) != pr.HUT
        pos = encode((pr.PAINTED.replace('no people, ', '') if figures else pr.PAINTED) + pr.scene(n))
        neg = encode(pr.NEG_GENTLE if figures else pr.NEG)
        out = paint(np.asarray(Image.open('%s/%d.png' % (src, n)).convert('RGB')), strength, pos, neg)
        Image.fromarray(out).save(path + '.tmp', 'PNG')
        os.replace(path + '.tmp', path)
        print('done', n, out.shape, '%.0f s' % (time.time() - t), flush=True)
