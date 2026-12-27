"""The hero's boots drawn cleanly from the sprite's outline and painted once more.
  python bootsfix.py guide               every standing frame of the plan, six to a sheet -> bt/s000_in.png, _m.png, .json
  <fooocus python> -s bootsfix.py paint  -> bt/<sheet>_6.png
  python bootsfix.py join <folder>       into copies of the frames in <folder>
The frames are read from build/hero/before_boots (copies of art/hero made by guide)."""
import sys, os, json, shutil
sys.path[:0] = ['E:/development/qfg5-demake/build/hero']
import numpy as np
from PIL import Image, ImageFilter
import scipy.ndimage as nd
R = 'E:/development/qfg5-demake/'; W = R + 'build/hero/bt/'; SRC = R + 'build/hero/before_boots/'; GREEN = (108, 132, 96); CW, CH = 512, 608
def parts(key):
    import src
    g, n, l, c = map(int, key.split('-'))
    s = np.asarray(src.raw(g, n, l, c).convert('RGBA')); p = Image.open(f'{SRC}{key}.png').convert('RGBA'); on = s[..., 3] > 0
    rgb = s[..., :3].astype(int); grey = (rgb.max(2) - rgb.min(2) < 14)
    dark = on & (grey & (rgb.max(2) < 120) | (rgb.max(2) < 75)); h = s.shape[0]       # QFG4's boots are dark blue in places
    if h < 44: return None                                       # lying or crouching: left alone
    dark[:int(h * .62)] = False
    L, k = nd.label(dark, np.ones((3, 3)))
    if not k: return None
    z = nd.sum(dark, L, range(1, k + 1)); dark = np.isin(L, [i + 1 for i in range(k) if z[i] >= 6]); dark = nd.binary_closing(np.pad(dark, 2), np.ones((3, 3)))[2:-2, 2:-2] & on
    if dark.sum() < 20: return None
    up = lambda a: np.asarray(Image.fromarray(np.pad(a.astype('float32'), 3)).resize(p.size, Image.BICUBIC))
    sx = p.width / (s.shape[1] + 6); m = np.clip((nd.gaussian_filter(up(dark), sx * .45) - .42) / .16, 0, 1)   # the stairs of the pixels rounded off                    # a smooth outline from the pixels
    lum = np.where(dark, rgb.max(2), 0).astype(float); w = np.maximum(nd.gaussian_filter(dark.astype(float), .7), 1e-3)
    shine = up(nd.gaussian_filter(lum, .7) / w * dark)                                    # the sprite's own grey lights
    return s, p, m, shine
def keys():
    N = json.load(open(R + 'build/hero/plan3.json')); out = []
    for nm, fr, sx, sy in N['bodies']:
        if nm.split('_')[1] in ('sword', 'bare'): continue      # in battle the game fades his legs out
        out += ['-'.join(map(str, f[0])) for f in fr]
    return [k for k in dict.fromkeys(out) if os.path.exists(f'{R}art/hero/{k}.png')]
def guide():
    os.makedirs(SRC, exist_ok=True); todo = []
    for k in keys():
        if not os.path.exists(SRC + k + '.png'): shutil.copy(f'{R}art/hero/{k}.png', SRC)
        q = parts(k)
        if q is None: print('left alone:', k)
        else: todo.append((k, q))
    names = []
    for j in range(0, len(todo), 6):
        O = Image.new('RGB', (CW * 3, CH * 2), GREEN); M = Image.new('L', O.size, 0); plan = []; name = f's{j // 6:03d}'
        for i, (key, (s, p, m, shine)) in enumerate(todo[j:j + 6]):
            a = np.asarray(p).astype(float); al = a[..., 3] / 255
            old = (a[..., :3].max(2) < 120) & (al > .6)                  # the boot as it was painted keeps its light and shade
            boot = np.where(old[..., None], a[..., :3], 34.); mm = m[..., None]; rgb = a[..., :3] * (1 - mm) + boot * mm
            near = nd.gaussian_filter(nd.binary_dilation(m > .1, iterations=14).astype(float), 2)       # round the boots the old blur goes
            stray = near * (1 - m) * ((a[..., :3].max(2) < 95) | (al < .6))                               # dark smears outside the sprite's outline
            cuff = (a[..., 2] > a[..., 0] + 12) & (al > .5)                                                # trousers stay
            stray = stray * ~cuff; al2 = np.maximum(al * (1 - stray), m)
            flat = (rgb * al2[..., None] + np.array(GREEN) * (1 - al2[..., None])).clip(0, 255).astype(np.uint8)
            ys, xs = np.nonzero(near > .5); cy, cx = (ys.min() + ys.max()) // 2, (xs.min() + xs.max()) // 2
            kk = min(3.0, (CH - 40) / (ys.max() - ys.min() + 1), (CW - 40) / (xs.max() - xs.min() + 1))
            w, h = round(CW / kk), round(CH / kk); x0, y0 = int(cx - w // 2), int(cy - h // 2)
            big = Image.new('RGB', (p.width + 2 * w, p.height + 2 * h), GREEN); big.paste(Image.fromarray(flat), (w, h))
            bm = Image.new('L', big.size, 0); bm.paste(Image.fromarray((near * 255).astype(np.uint8)), (w, h))
            box = (x0 + w, y0 + h, x0 + 2 * w, y0 + 2 * h); at = (i % 3 * CW, i // 3 * CH)
            O.paste(big.crop(box).resize((CW, CH), Image.BICUBIC), at); M.paste(bm.crop(box).resize((CW, CH), Image.BICUBIC), at); plan.append([key, x0, y0, w, h])
        O.save(f'{W}{name}_in.png'); M.save(f'{W}{name}_m.png'); json.dump(plan, open(f'{W}{name}.json', 'w')); names.append(name)
    open(W + 'sheets.txt', 'w').write(','.join(names)); print(len(todo), 'frames,', len(names), 'sheets')
def paint():
    F = 'C:/development/fooocus/Fooocus_win64_2-5-0/Fooocus'; sys.argv = sys.argv[:1]; sys.path.insert(0, F); os.chdir(F)
    from modules import config
    config.update_files()
    from modules.patch import PatchSettings, patch_settings, patch_all
    patch_all()
    import modules.default_pipeline as P, modules.core as core, extras.preprocessors as pre
    patch_settings[os.getpid()] = PatchSettings(sharpness=2.0, adaptive_cfg=7.0)
    CN = F + '/models/controlnet/control-lora-canny-rank128.safetensors'; P.refresh_controlnets([CN])
    enc = lambda t: P.clip_encode(texts=[t], pool_top_k=1)
    pos = enc("gouache painting, 1990s adventure game character sheet, lower legs and feet of the same man walking, natural tall black leather riding boots, realistic foot shape with a rounded toe, instep, ankle, low heel and flat sole, straight boot shaft, soft grey highlight along the shin and on the toe, blue grey trousers tucked into the boots, plain olive green background, crisp clean edges, visible brush strokes, painterly")
    neg = enc("pointed toe, triangular, stump, club foot, hoof, blob, shapeless, buckles, straps, laces, spurs, fur, cuffs, folded tops, high heels, brown boots, shoes, bare feet, socks, smear, smudge, shadow on the ground, blurry, pixelated, photo, 3d render, text, watermark, scenery, extra legs, frame, border")
    D, E, TAG = float(os.environ.get('D', '.5')), float(os.environ.get('E', '.25')), os.environ.get('TAG', 'n'); only = os.environ.get('ONLY', '')
    for sheet in (only.split(',') if only else open(W + 'sheets.txt').read().split(',')):
        if os.path.exists(f'{W}{sheet}_{TAG}.png'): continue
        a = np.asarray(Image.open(f'{W}{sheet}_in.png').convert('RGB')); h, w = a.shape[:2]
        p, n = core.apply_controlnet(pos, neg, P.loaded_ControlNets[CN], core.numpy_to_pytorch(pre.canny_pyramid(a, 64, 128)[..., None].repeat(3, 2)), E, 0, .6)
        lat = core.encode_vae(vae=P.final_vae, pixels=core.numpy_to_pytorch(a))
        o = P.process_diffusion(positive_cond=p, negative_cond=n, steps=30, switch=30, width=w, height=h, image_seed=6, callback=None, sampler_name='dpmpp_2m_sde_gpu', scheduler_name='karras', latent=lat, denoise=D, tiled=False, cfg_scale=5.0, disable_preview=True)[0]
        b = lambda x: np.asarray(Image.fromarray(x).filter(ImageFilter.GaussianBlur(14))).astype(float)
        Image.fromarray((o + (b(a) - b(o)) * .6).clip(0, 255).astype('uint8')).save(f'{W}{sheet}_{TAG}.png'); print('painted', sheet, TAG, flush=True)
FROM = R + 'art/hero/'
def join(folder):
    os.makedirs(folder, exist_ok=True); TAG = os.environ.get('TAG', 'n'); only = os.environ.get('ONLY', '')
    for sheet in (only.split(',') if only else open(W + 'sheets.txt').read().split(',')):
        t = Image.open(f'{W}{sheet}_{TAG}.png').convert('RGB'); M = Image.open(f'{W}{sheet}_m.png')
        for i, (key, x0, y0, w, h) in enumerate(json.load(open(f'{W}{sheet}.json'))):
            p = Image.open(f'{FROM}{key}.png').convert('RGBA'); a = np.asarray(p).astype(float)      # with the breastplate of cuirass.py
            box = (i % 3 * CW, i // 3 * CH, i % 3 * CW + CW, i // 3 * CH + CH)
            new = Image.new('RGB', p.size, GREEN); new.paste(t.crop(box).resize((w, h), Image.LANCZOS), (x0, y0)); new = np.asarray(new).astype(float)
            m = Image.new('L', p.size, 0); m.paste(M.crop(box).resize((w, h), Image.LANCZOS), (x0, y0)); m = np.asarray(m).astype(float)[..., None] / 255
            d = new - np.array(GREEN, float); far = np.sqrt((d ** 2).sum(2)); green = new[..., 1] - np.maximum(new[..., 0], new[..., 2])
            al = (np.clip((far - 14) / 24, 0, 1) * np.clip((16 - green) / 10 + (far > 70), 0, 1) * 255)[..., None]
            # only boot comes in, and ground where boot was: his trousers stay as they were painted (the user: "too wrinkled")
            sprite = parts(key)[2]; grow = max(3, round(p.height / 90))                    # the sprite's boots and a little round them, so that feet can take shape
            cloth = (a[..., 2] > a[..., 0] + 9) & (a[..., 3] > 128) & ~(sprite > .5)
            take = nd.binary_dilation(sprite > .3, iterations=grow) & ~nd.binary_dilation(cloth, iterations=1)
            m = m * nd.gaussian_filter(take.astype(float), 1.0)[..., None]
            a[..., :3] = a[..., :3] * (1 - m) + new * m; a[..., 3:] = a[..., 3:] * (1 - m) + al * m
            Image.fromarray(a.clip(0, 255).astype(np.uint8), 'RGBA').save(f'{folder}/{key}.png')
if __name__ == '__main__':
    os.makedirs(W, exist_ok=True)
    {'guide': guide, 'paint': paint}.get(sys.argv[1], lambda: join(sys.argv[2]))()
