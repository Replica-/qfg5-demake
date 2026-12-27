"""The magic user's hands painted once more, each alone and large, so that they have real fingers and knuckles at one level of detail.
  python handfine.py guide                         the crops and their words, from copies of the frames in m140/prehands
  <fooocus python> -s handfine.py paint            -> m140/hf<cel>_<hand>_<seed>.png (768 x 768), from the frames in m140/prehands
  python handfine.py join <cel>:<hand>:<seed>... [folder]   hands not named stay as they were; into art/hero/
  python handfine.py sheet <out.png>               every take beside what was there"""
import sys, os, math, shutil
sys.path[:0] = ['E:/development/qfg5-demake/build/hero']
import numpy as np
from PIL import Image, ImageFilter
R = 'E:/development/qfg5-demake/'; W = R + 'build/hero/m140/'; PRE = W + 'prehands/'; S = 768; SEEDS = tuple(int(x) for x in os.environ.get('SEEDS', '6,1').split(','))
TONE = (222, 160, 118)
DRAW = ((5, 1), (6, 0), (6, 1), (8, 0), (8, 1), (9, 1), (10, 1))
import magehands as H
def box(c, h):
    import src
    s = src.raw(3, 140, 0, c); p = Image.open(f'{PRE}3-140-0-{c}.png').convert('RGBA'); qx, qy = p.width / (s.width + 6), p.height / (s.height + 6)
    wx, wy, fx, fy, shape = H.HANDS[c][h]; cx, cy = ((wx + fx) / 2 + 3) * qx, ((wy + fy) / 2 + 3) * qy; half = round(5 * qy)
    r = math.hypot((fx - wx) * qx, (fy - wy) * qy) * .75 + qx; ang = math.degrees(math.atan2(-(fy - wy) * qy, (fx - wx) * qx))
    return p, (round(cx) - half, round(cy) - half, round(cx) + half, round(cy) + half), (cx, cy, r, qx), shape, ang
def crop(c, h):
    p, b, _, shape, ang = box(c, h); g = Image.new('RGB', p.size, (108, 132, 96)); g.paste(p, (0, 0), p)
    g = g.crop(b).resize((S, S), Image.BICUBIC)
    if (c, h) in DRAW:                                          # painted alone these lost their shape: the hand is drawn in first
        import src
        s = src.raw(3, 140, 0, c); qx, qy = p.width / (s.width + 6), p.height / (s.height + 6); size = (round((s.width + 6) * H.PX), round((s.height + 6) * H.PY))
        d = H.hand(size, *H.HANDS[c][h]).crop((round(b[0] / qx * H.PX), round(b[1] / qy * H.PY), round(b[2] / qx * H.PX), round(b[3] / qy * H.PY))).resize((S, S), Image.LANCZOS); g.paste(d, (0, 0), d)
    return g, shape, ang
def words(shape, ang):
    way = 'pointing up' if 45 <= ang < 135 else 'pointing down' if -135 <= ang < -45 else 'pointing to the right' if -45 <= ang < 45 else 'pointing to the left'
    what = "a man's small closed fist, knuckles and folded fingers" if shape == 'fist' else "a man's open hand with straight fingers held together, " + ('seen edge on, ' if shape == 'side' else 'the back of the hand, ') + 'fingers ' + way
    return f"gouache painting, 1990s adventure game character art, close up of {what}, natural tanned skin, loose white shirt sleeve at the wrist, brown leather behind, simple soft shading, broad brush strokes, painterly"
NOT = "extra fingers, six fingers, long fingers, claws, spread fingers, two hands, deformed, ring, jewellery, bracelet, glove, bracer, outline, line art, cartoon, photo, 3d render, text, watermark, face, eye"
def paint():
    F = 'C:/development/fooocus/Fooocus_win64_2-5-0/Fooocus'; sys.argv = sys.argv[:1]; sys.path.insert(0, F); os.chdir(F)
    from modules import config
    config.update_files()
    from modules.patch import PatchSettings, patch_settings, patch_all
    patch_all()
    import modules.default_pipeline as P, modules.core as core
    patch_settings[os.getpid()] = PatchSettings(sharpness=2.0, adaptive_cfg=7.0)
    enc = lambda t: P.clip_encode(texts=[t], pool_top_k=1); neg = enc(NOT); D = float(os.environ.get('D', .5))
    for c in H.HANDS:
        for h in range(len(H.HANDS[c])):
            if os.environ.get('DRAWN') and (c, h) not in DRAW: continue
            a = np.asarray(Image.open(f'{W}hf{c}_{h}_in.png').convert('RGB')); pos = enc(open(f'{W}hf{c}_{h}.txt').read())
            for seed in SEEDS:
                lat = core.encode_vae(vae=P.final_vae, pixels=core.numpy_to_pytorch(a))
                o = P.process_diffusion(positive_cond=pos, negative_cond=neg, steps=30, switch=30, width=S, height=S, image_seed=seed, callback=None, sampler_name='dpmpp_2m_sde_gpu', scheduler_name='karras', latent=lat, denoise=D, tiled=False, cfg_scale=5.0, disable_preview=True)[0]
                b = lambda x: np.asarray(Image.fromarray(x).filter(ImageFilter.GaussianBlur(40))).astype(float)
                Image.fromarray((o + (b(a) - b(o)) * .6).clip(0, 255).astype('uint8')).save(f'{W}hf{c}_{h}_{seed}.png'); print('painted', c, h, seed, flush=True)
def join(picks, dst):
    for c in H.HANDS:
        out = None
        for h in range(len(H.HANDS[c])):
            p, b, (cx, cy, r, qx), _, _ = box(c, h); out = out if out is not None else np.asarray(p).astype(float).copy()
            if (c, h) not in picks: continue                    # no good take: the hand stays as it was
            t = np.asarray(Image.open(f'{W}hf{c}_{h}_{picks[(c, h)]}.png').convert('RGB').resize((b[2] - b[0], b[3] - b[1]), Image.LANCZOS)).astype(float)
            gy, gx = np.mgrid[b[1]:b[3], b[0]:b[2]]; m = np.clip((r - np.hypot(gx - cx, gy - cy)) / qx + .5, 0, 1)
            y0, y1, x0, x1 = max(b[1], 0), min(b[3], out.shape[0]), max(b[0], 0), min(b[2], out.shape[1]); sl = (slice(y0 - b[1], y1 - b[1]), slice(x0 - b[0], x1 - b[0]))
            tt = t[sl]; skin = (tt[..., 0] - tt[..., 2] > 35) & (tt @ [.3, .59, .11] > 85) & (m[sl] > .5)       # every hand in one skin colour
            if skin.sum() > 30: gain = np.clip(np.array(TONE) / tt[skin].mean(0), .8, 1.45); t = t.copy(); t[sl] = np.clip(tt * (1 + (gain - 1) * np.clip(m[sl], 0, 1)[..., None]), 0, 255)
            old = out[y0:y1, x0:x1]; mm = (m[sl] * (old[..., 3] > 60))[..., None]; old[..., :3] = old[..., :3] * (1 - mm) + t[sl] * mm
        Image.fromarray(out.clip(0, 255).astype(np.uint8), 'RGBA').save(f'{dst}3-140-0-{c}.png')
def sheet(out):
    n = sum(len(v) for v in H.HANDS.values()); O = Image.new('RGB', (n * 130, (1 + len(SEEDS)) * 130 + 14), (40, 40, 40)); from PIL import ImageDraw; d = ImageDraw.Draw(O); i = 0
    for c in H.HANDS:
        for h in range(len(H.HANDS[c])):
            d.text((i * 130 + 2, 1), f'{c} {"AB"[h]}', fill=(255, 255, 255))
            for j, t in enumerate(('in',) + SEEDS):
                if os.path.exists(f'{W}hf{c}_{h}_{t}.png'): O.paste(Image.open(f'{W}hf{c}_{h}_{t}.png').resize((128, 128), Image.LANCZOS), (i * 130, 14 + j * 130))
            i += 1
    O.save(out)
if __name__ == '__main__':
    os.makedirs(PRE, exist_ok=True)
    for c in (H.HANDS if sys.argv[1] == 'guide' else ()):
        if not os.path.exists(f'{PRE}3-140-0-{c}.png'): shutil.copy(f'{R}art/hero/3-140-0-{c}.png', PRE)
    what = sys.argv[1]
    if what == 'guide':
        for c in H.HANDS:
            for h in range(len(H.HANDS[c])): g, shape, ang = crop(c, h); g.save(f'{W}hf{c}_{h}_in.png'); open(f'{W}hf{c}_{h}.txt', 'w').write(words(shape, ang))
    elif what == 'paint': paint()
    elif what == 'sheet': sheet(sys.argv[2])
    else:
        dst = sys.argv[-1] if '/' in sys.argv[-1] else R + 'art/hero/'; picks = {}
        for q in sys.argv[2:]:
            if q.count(':') == 2: c, h, sd = q.split(':'); picks[(int(c), 'AB'.index(h))] = int(sd)
        join(picks, dst)
