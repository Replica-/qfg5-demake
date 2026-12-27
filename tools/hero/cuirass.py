"""The hero's vest as a moulded leather breastplate, with the sprite's own shadows under the chest.
  python cuirass.py guide <sheet> <game-view-loop-cel>...   up to 6 frames -> cu/<sheet>_in.png, _m.png, .json
  <fooocus python> -s cuirass.py paint <sheet> [denoise] [seed]   -> cu/<sheet>_<seed>.png
  python cuirass.py join <sheet> <seed> <folder>            into copies of the frames in <folder>
"""
import sys, os, json
sys.path[:0] = ['E:/development/qfg5-demake/build/hero']
import numpy as np
from PIL import Image, ImageFilter
import scipy.ndimage as nd
R = 'E:/development/qfg5-demake/'; W = R + 'build/hero/cu/'; GREEN = (108, 132, 96); CW, CH = 512, 608
BROWN = ((115, 63, 51), (135, 87, 67), (91, 43, 35))
SRC = os.environ.get('SRC', R + 'build/hero/before_cuirass/')       # the frames as they were; SRC=<folder> to start from others
def parts(key):
    import src
    g, n, l, c = map(int, key.split('-'))
    s = np.asarray(src.raw(g, n, l, c).convert('RGBA')); p = Image.open(f'{SRC}{key}.png').convert('RGBA')
    v = np.zeros(s.shape[:2], bool)
    for b in BROWN + (((108, 66, 53), (119, 72, 60), (147, 92, 76)) if g == 4 else ((159, 111, 87),) if n == 2 else ()): v |= (s[..., :3] == b).all(2)
    v &= s[..., 3] > 0; v = nd.binary_closing(np.pad(v, 2), np.ones((3, 3)))[2:-2, 2:-2] & (s[..., 3] > 0) & (s[..., :3].max(2) > 40) & (s[..., :3].min(2) < 150)
    L, k = nd.label(v); z = nd.sum(v, L, range(1, k + 1)); o = nd.find_objects(L); top = o[int(np.argmax(z))][0].start if k else 0
    v = np.isin(L, [i + 1 for i in range(k) if z[i] > z.max() * .1 and o[i][0].start >= top - 1])     # nothing above the shoulders: QFG4 has this brown in his face
    up = lambda a, how=Image.BICUBIC: np.asarray(Image.fromarray(np.pad(a.astype('float32'), 3, mode='edge' if a.dtype != bool else 'constant')).resize(p.size, how))
    m = np.clip((up(v) - .3) / .4, 0, 1)
    f = lambda q, sg: nd.gaussian_filter(q * v, sg) / np.maximum(nd.gaussian_filter(v.astype(float), sg), 1e-3)
    lum = s[..., :3].astype(float) @ [.3, .59, .11]
    shade = up(f(lum, .8) - f(lum, 5))                          # where the sprite is darker or lighter than the leather round it
    black = ((s[..., :3].max(2) < 40) & (s[..., 3] > 0)).sum(1); rows = np.nonzero(v.any(1))[0]
    belt = [y for y in rows if black[y] >= 4] if len(rows) else []
    return s, p, m, shade, (max(belt) + 4) * p.height / (s.shape[0] + 6) if belt else None
def guide(sheet, keys):
    O = Image.new('RGB', (CW * 3, CH * 2), GREEN); M = Image.new('L', O.size, 0); plan = []
    for key in keys:
        i = len(plan); s, p, m, shade, belt = parts(key)
        if (m > .5).sum() < 300: print('no vest:', key); continue
        a = np.asarray(p).astype(float); al = a[..., 3:] / 255
        rgb = a[..., :3]; brown = (rgb[..., 0] > rgb[..., 1] * 1.18) & (rgb[..., 0] < 215) & (rgb.max(2) > 45)      # not a sleeve or hand painted over it
        m = m * nd.gaussian_filter(nd.binary_opening(brown, iterations=2).astype(float), 1.5)
        rgb = rgb * (1 + (np.clip(shade, -40, 40) / 95 * m))[..., None]                                              # the sprite's shadows, stronger
        if belt:                                                # the slit the painter cut into the hem: dark specks between leather and leather
            w8 = np.maximum(nd.gaussian_filter(m, (2, 7)), 1e-3); soft = np.stack([nd.gaussian_filter(rgb[..., j] * m, (2, 7)) / w8 for j in range(3)], -1)
            dark = (rgb.sum(2) < soft.sum(2) * .82) & (m > .6) & (np.arange(p.height)[:, None] > belt)
            dk = nd.gaussian_filter(nd.binary_dilation(dark, iterations=2).astype(float), 1.2)[..., None]; rgb = rgb * (1 - dk) + soft * dk
        flat = (rgb * al + np.array(GREEN) * (1 - al)).clip(0, 255).astype(np.uint8)
        ys, xs = np.nonzero(m > .5); cy, cx = (ys.min() + ys.max()) // 2, (xs.min() + xs.max()) // 2; k = min(2.1, (CH - 60) / (ys.max() - ys.min() + 1))
        w, h = round(CW / k), round(CH / k); x0, y0 = cx - w // 2, cy - h // 2
        big = Image.new('RGB', (p.width + 2 * w, p.height + 2 * h), GREEN); big.paste(Image.fromarray(flat), (w, h))
        bm = Image.new('L', big.size, 0); bm.paste(Image.fromarray((m * 255).astype(np.uint8)), (w, h))
        box = (x0 + w, y0 + h, x0 + 2 * w, y0 + 2 * h); at = (i % 3 * CW, i // 3 * CH)
        O.paste(big.crop(box).resize((CW, CH), Image.BICUBIC), at); M.paste(bm.crop(box).resize((CW, CH), Image.BICUBIC), at); plan.append([key, int(x0), int(y0), w, h])
    O.save(f'{W}{sheet}_in.png'); M.save(f'{W}{sheet}_m.png'); json.dump(plan, open(f'{W}{sheet}.json', 'w'))
def paint(sheets, d, seed):
    F = 'C:/development/fooocus/Fooocus_win64_2-5-0/Fooocus'; sys.argv = sys.argv[:1]; sys.path.insert(0, F); os.chdir(F)
    from modules import config
    config.update_files()
    from modules.patch import PatchSettings, patch_settings, patch_all
    patch_all()
    import modules.default_pipeline as P, modules.core as core, extras.preprocessors as pre
    patch_settings[os.getpid()] = PatchSettings(sharpness=2.0, adaptive_cfg=7.0)
    CN = F + '/models/controlnet/control-lora-canny-rank128.safetensors'; P.refresh_controlnets([CN])
    enc = lambda t: P.clip_encode(texts=[t], pool_top_k=1)
    pos = enc("gouache painting, 1990s adventure game character sheet, torsos of the same hero man wearing a stiff moulded brown leather cuirass, hardened leather breastplate shaped to the chest muscles, smooth thick boiled leather, clear shadow under the chest, sleeveless, over a white shirt with loose sleeves, black belt with gold buckle, plain olive green background, crisp clean edges, visible brush strokes, painterly")
    neg = enc("soft cloth, fabric, suede, wrinkles, folds, creases, loose vest, waistcoat, buttons, lacing, seams, stitching, slit, pockets, straps, rivets, metal, emblem, fur, blurry, pixelated, photo, 3d render, text, watermark, scenery, extra limbs, frame, border")
    for sheet in sheets:
      if os.path.exists(f'{W}{sheet}_{seed}.png'): continue
      a = np.asarray(Image.open(f'{W}{sheet}_in.png').convert('RGB')); h, w = a.shape[:2]
      p, n = core.apply_controlnet(pos, neg, P.loaded_ControlNets[CN], core.numpy_to_pytorch(pre.canny_pyramid(a, 64, 128)[..., None].repeat(3, 2)), .35, 0, .6)
      lat = core.encode_vae(vae=P.final_vae, pixels=core.numpy_to_pytorch(a))
      o = P.process_diffusion(positive_cond=p, negative_cond=n, steps=30, switch=30, width=w, height=h, image_seed=seed, callback=None, sampler_name='dpmpp_2m_sde_gpu', scheduler_name='karras', latent=lat, denoise=d, tiled=False, cfg_scale=5.0, disable_preview=True)[0]
      b = lambda x: np.asarray(Image.fromarray(x).filter(ImageFilter.GaussianBlur(14))).astype(float)
      Image.fromarray((o + (b(a) - b(o)) * .6).clip(0, 255).astype('uint8')).save(f'{W}{sheet}_{seed}.png'); print('painted', sheet, seed, flush=True)
def join(sheet, seed, folder):
    t = Image.open(f'{W}{sheet}_{seed}.png').convert('RGB'); M = Image.open(f'{W}{sheet}_m.png')
    for i, (key, x0, y0, w, h) in enumerate(json.load(open(f'{W}{sheet}.json'))):
        p = Image.open(f'{SRC}{key}.png').convert('RGBA'); a = np.asarray(p).astype(float)
        box = (i % 3 * CW, i // 3 * CH, i % 3 * CW + CW, i // 3 * CH + CH)
        new = Image.new('RGB', p.size); new.paste(t.crop(box).resize((w, h), Image.LANCZOS), (x0, y0))
        m = Image.new('L', p.size, 0); m.paste(M.crop(box).resize((w, h), Image.LANCZOS), (x0, y0)); m = np.asarray(m).astype(float) / 255
        L, k = nd.label(m > .3)                                 # QFG4 has the leather's brown in his face too: only the large pieces, none above the shoulders
        if k:
            z = nd.sum(m > .3, L, range(1, k + 1)); o = nd.find_objects(L); top = o[int(np.argmax(z))][0].start
            keep = np.isin(L, [j + 1 for j in range(k) if z[j] > z.max() * .08 and o[j][0].start >= top - 2]); m = m * nd.gaussian_filter(nd.binary_dilation(keep, iterations=3).astype(float), 1)
        m = m[..., None]
        a[..., :3] = a[..., :3] * (1 - m) + np.asarray(new) * m
        Image.fromarray(a.clip(0, 255).astype(np.uint8), 'RGBA').save(f'{folder}/{key}.png')
if __name__ == '__main__':
    what, sheet = sys.argv[1:3]
    if what == 'guide': guide(sheet, sys.argv[3:])
    elif what == 'paint': paint(sheet.split(','), .42, 6)
    else: os.makedirs(sys.argv[4], exist_ok=True); join(sheet, int(sys.argv[3]), sys.argv[4])
