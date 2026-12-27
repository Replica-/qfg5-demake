"""The magic user of the selection screen (view 140, loop 0), frames 6 to 9: his hands before the vest were painted as leather, and one arm was lost.
  python mage140.py guide            the sprites with the hands made plain, on one sheet -> m140/guide.png
  <fooocus python> -s mage140.py paint   three takes -> m140/take<seed>.png
  python mage140.py join <seed> [dir] back into the frames (from copies in m140/before), default art/hero/
"""
import sys, os, shutil
sys.path[:0] = ['E:/development/qfg5-demake/build/hero']
import numpy as np
from PIL import Image, ImageFilter
import scipy.ndimage as nd
R = 'E:/development/qfg5-demake/'; W = R + 'build/hero/m140/'
FR = (6, 7, 8, 9); K = 1.5; GREEN = (108, 132, 96); ROWS = 40; CW, CH = 768, 608
SKIN = {(199, 139, 99): (216, 152, 110), (203, 167, 131): (234, 182, 138), (219, 179, 127): (238, 190, 144), (179, 139, 107): (190, 128, 94)}
MAYBE = (159, 111, 87)
def plain(c):
    import src
    a = np.asarray(src.raw(3, 140, 0, c).convert('RGBA')).copy()
    rgb = a[..., :3]; sure = np.zeros(a.shape[:2], bool)
    for k in SKIN: sure |= (rgb == k).all(2)
    hair = np.zeros_like(sure)
    for k in ((199, 159, 71), (219, 183, 87), (255, 231, 123), (235, 215, 155), (163, 115, 43), (147, 91, 31), (235, 203, 103), (131, 75, 23)): hair |= (rgb == k).all(2)
    hair[18:] = False                                        # the buckle is gold too
    ys = np.where(hair.any(1))[0]; chin = ys.max() + 6          # the face ends some rows below the hair
    may = (rgb == MAYBE).all(2) & nd.binary_dilation(sure, np.ones((3, 3)))
    may[:chin - 4] = False
    out = a.copy()
    for k, v in SKIN.items():
        m = (rgb == k).all(2); m[:chin - 4] = False; out[m, :3] = v
    out[may, :3] = (186, 122, 90)
    xs = np.where(hair.any(0))[0]; black = (rgb == 0).all(2).sum(1); black[:chin + 4] = 0
    plain.head = (xs.min(), xs.max() + 1); plain.belt = int(np.argmax(black >= 5))      # columns of the head, first row of the belt
    return Image.fromarray(out), chin
def big(im, k=K):
    a = np.asarray(im).astype(float); al = a[..., 3:] / 255
    g = Image.fromarray((a[..., :3] * al + np.array(GREEN) * (1 - al)).astype(np.uint8))
    g = ImageOps_expand(g); m = ImageOps_expand(Image.fromarray(a[..., 3].astype(np.uint8)), 0)
    size = (round(g.width * 8.4 * k), round(g.height * 10.08 * k))
    return g.resize(size, Image.BICUBIC), m.resize(size, Image.BICUBIC)
def ImageOps_expand(im, fill=GREEN):
    o = Image.new(im.mode, (im.width + 6, im.height + 6), fill); o.paste(im, (3, 3)); return o
def cells():
    for i, c in enumerate(FR): yield c, (i % 2 * CW, i // 2 * CH)
def guide():
    O = Image.new('RGB', (CW * 2, CH * 2), GREEN)
    for c, (x, y) in cells():
        s, chin = plain(c); g, m = big(s)
        old = Image.open(f'{W}before/3-140-0-{c}.png').convert('RGBA'); old = old.resize(g.size, Image.LANCZOS)
        top = round((chin - 4 + 3) * 10.08 * K)                 # above: the head as it is painted
        mix = Image.new('L', g.size, 0); mix.paste(255, (0, 0, g.width, top)); mix = mix.filter(ImageFilter.GaussianBlur(5))
        flat = Image.new('RGB', g.size, GREEN); flat.paste(old, (0, 0), old)
        g = Image.composite(flat, g, mix).crop((0, 0, g.width, round(ROWS * 10.08 * K)))
        O.paste(g, (x + (CW - g.width) // 2, y))
    O.save(W + 'guide.png')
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
    pos = enc("gouache painting, 1990s adventure game character sheet, upper body, four poses of the same blond hero man folding his arms across his chest, forearms in white sleeves crossing in front of the chest, small closed hands, loose fists with fingers together, stiff moulded brown leather cuirass over white shirt with loose white sleeves, black belt with gold buckle, blue grey trousers, plain olive green background, crisp clean edges, visible brush strokes, painterly")
    neg = enc("spread fingers, splayed fingers, open palm, claws, long fingers, pointing, waving, gloves, bracers, leather sleeves, brown sleeves, armour, extra arms, extra hands, missing arm, blurry, pixelated, pixel art, mosaic, photo, 3d render, text, watermark, scenery, deformed hands, beard, frame, border")
    a = np.asarray(Image.open(W + 'guide.png').convert('RGB')); h, w = a.shape[:2]
    for seed in (16, 11):
        p, n = core.apply_controlnet(pos, neg, P.loaded_ControlNets[CN], core.numpy_to_pytorch(pre.canny_pyramid(a, 64, 128)[..., None].repeat(3, 2)), .55, 0, .6)
        lat = core.encode_vae(vae=P.final_vae, pixels=core.numpy_to_pytorch(a))
        o = P.process_diffusion(positive_cond=p, negative_cond=n, steps=30, switch=30, width=w, height=h, image_seed=seed, callback=None, sampler_name='dpmpp_2m_sde_gpu', scheduler_name='karras', latent=lat, denoise=.46, tiled=False, cfg_scale=5.0, disable_preview=True)[0]
        b = lambda x: np.asarray(Image.fromarray(x).filter(ImageFilter.GaussianBlur(14))).astype(float)
        o = (o + (b(a) - b(o)) * .6).clip(0, 255).astype('uint8')
        Image.fromarray(o).save(f'{W}take{seed}.png'); print('take', seed, flush=True)
def join(seed, dst):
    t = Image.open(f'{W}take{seed}.png').convert('RGB')
    for c, (x, y) in cells():
        s, chin = plain(c); g, m = big(s)
        cell = t.crop((x + (CW - g.width) // 2, y, x + (CW - g.width) // 2 + g.width, y + round(ROWS * 10.08 * K)))
        old = Image.open(f'{W}before/3-140-0-{c}.png').convert('RGBA')
        full = Image.new('RGB', g.size, GREEN); full.paste(cell, (0, 0)); new = np.asarray(full.resize(old.size, Image.LANCZOS)).astype(float)
        d = new - np.array(GREEN, float); far = np.sqrt((d ** 2).sum(2)); green = (new[..., 1] - np.maximum(new[..., 0], new[..., 2]))
        al = np.clip((far - 16) / 26, 0, 1) * np.clip((14 - green) / 10 + (far > 70), 0, 1)       # what is not the ground
        sil = np.asarray(m.resize(old.size, Image.BICUBIC)).astype(float) / 255
        al = np.minimum(al, nd.grey_dilation(sil, size=13) > .3) * 255
        o = np.asarray(old).astype(float)
        sy = old.height / (s.height + 6)                          # the frames are not all at one scale
        top, bottom = (chin - 4 + 3) * sy, (plain.belt + 3) * sy            # the belt and its buckle stay
        sx = old.width / (s.width + 6); xx = np.arange(old.width)[None, :]
        beside = 1 - np.clip((xx - (plain.head[0] + 3) * sx) / sx + 1, 0, 1) * np.clip(((plain.head[1] + 3) * sx - xx) / sx + 1, 0, 1)
        yy = np.arange(old.height)[:, None]
        f = (np.maximum(np.clip((yy - top) / sy, 0, 1), beside * np.clip((yy - top) / sy + 7, 0, 1)) * np.clip((bottom - yy) / sy, 0, 1))[..., None]   # beside the head: from his ears down          # only between chin and belt
        out = o.copy(); out[..., :3] = o[..., :3] * (1 - f) + new * f; out[..., 3:] = o[..., 3:] * (1 - f) + al[..., None] * f
        Image.fromarray(out.clip(0, 255).astype(np.uint8), 'RGBA').save(f'{dst}3-140-0-{c}.png')
if __name__ == '__main__':
    os.makedirs(W + 'before', exist_ok=True)
    for c in FR:
        if not os.path.exists(f'{W}before/3-140-0-{c}.png'): shutil.copy(f'{R}art/hero/3-140-0-{c}.png', W + 'before/')
    what = sys.argv[1]
    if what == 'guide': guide()
    elif what == 'paint': paint()
    else: join(int(sys.argv[2]), sys.argv[3] if len(sys.argv) > 3 else R + 'art/hero/')
