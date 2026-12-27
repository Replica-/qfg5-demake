"""The magic user's last frames (view 140, loop 0, cels 8 to 10), one at a time, each with its own words.
In 8 and 9 the skin at his collar is his bare chest in the open shirt, not a hand: one fist is before his belly, the other arm bent at his side.
  python mage3.py guide           -> m140/g<cel>.png (hands outlined by hand from the sprite's pixels)
  <fooocus python> -s mage3.py paint  -> m140/p<cel>_<seed>.png
  python mage3.py join <cel>:<seed>... [folder]"""
import sys, os
sys.path[:0] = ['E:/development/qfg5-demake/build/hero']
import numpy as np, mage140 as M
from PIL import Image, ImageFilter
import scipy.ndimage as nd
W = M.W; GREEN = M.GREEN; CW, CH = 768, 1024; ROWS = 46; Z = 2.2
WHO = "gouache painting, 1990s adventure game character art, upper body of a blond hero man, stiff moulded brown leather cuirass over a white shirt with loose white sleeves, the shirt open at the collar showing his bare chest, "
END = ", black belt with gold buckle, blue grey trousers, plain olive green background, crisp clean edges, visible brush strokes, painterly"
SAY = {8: "his right arm bent with a small closed fist held in front of his belly, his left arm bent at his side with the hand hidden",
       9: "his body turned slightly, his right arm hanging bent with a small closed fist in front of his belly, his left arm bent at his side with the hand hidden",
       10: "his arms folded across his chest below the open collar, forearms in white sleeves crossed, two small closed hands resting on the forearms"}
HANDS = {8: [(9, 20, 14, 27)], 9: [(8, 22, 13, 28)], 10: [(7, 19, 11, 22), (13, 21, 19, 25)]}     # his fists, in sprite pixels: left, top, right, bottom
NOT = "hand on chest, hand at the collar, hand at the throat, raised hand, spread fingers, open palm, pointing, extra hands, extra arms, gloves, bracers, leather sleeves, necklace, blurry, pixelated, pixel art, photo, 3d render, text, watermark, scenery, deformed hands, beard, frame, border"
def guide(c):
    import src
    s, chin = M.plain(c); a = np.asarray(s).astype(float); raw = np.asarray(src.raw(3, 140, 0, c).convert('RGBA'))
    hands = np.zeros(a.shape[:2], bool); x0h = M.plain.head[0]
    for x0, y0, x1, y1 in HANDS[c]: hands[y0:y1, x0:x1] = True          # read off the sprite by hand
    big, m = M.big(Image.fromarray(a.astype(np.uint8)), Z); g = np.asarray(big).astype(float)
    up = lambda x: np.asarray(Image.fromarray(np.pad(x.astype('float32'), 3)).resize(big.size, Image.BICUBIC))
    h = nd.gaussian_filter(up(hands), 3) > .5; edge = nd.binary_dilation(h, iterations=3) & ~nd.binary_erosion(h, iterations=1)
    g[h] = g[h] * .5 + np.array([226, 168, 124]) * .5; g[edge] = g[edge] * .35 + np.array([96, 52, 40]) * .65        # a fist with a clear outline
    ys, xs = np.nonzero(h)
    if len(ys):                                                 # three knuckle lines
        L2, n2 = nd.label(h)
        for o in nd.find_objects(L2):
            y0, y1, x0, x1 = o[0].start, o[0].stop, o[1].start, o[1].stop
            for t in (.3, .5, .7):
                x = int(x0 + (x1 - x0) * t); g[y0 + (y1 - y0) // 3:y1 - (y1 - y0) // 4, x - 1:x + 1] = g[y0 + (y1 - y0) // 3:y1 - (y1 - y0) // 4, x - 1:x + 1] * .55 + np.array([120, 70, 52]) * .45
    s10, _ = M.plain(10); x10 = M.plain.head[0]; M.plain(c)        # the head of cel 10, which never had a hand beside it
    o10 = Image.open(f'{W}before/3-140-0-10.png').convert('RGBA'); k10 = big.height / (s.height + 6) / (o10.height / (s10.height + 6))
    o10 = o10.resize((round(o10.width * k10), round(o10.height * k10)), Image.LANCZOS); old = Image.new('RGBA', big.size, (0, 0, 0, 0)); old.paste(o10, (round((x0h - x10) * big.width / (s.width + 6)), 0))
    out = Image.fromarray(g.clip(0, 255).astype(np.uint8))
    if old is not None:
        top = round((chin - 4 + 3) * big.height / (s.height + 6)); mix = Image.new('L', big.size, 0); mix.paste(255, (0, 0, big.width, top)); mix = mix.filter(ImageFilter.GaussianBlur(6))
        flat = Image.new('RGB', big.size, GREEN); flat.paste(old, (0, 0), old); out = Image.composite(flat, out, mix); old.save(f'{W}head{c}.png')
    O = Image.new('RGB', (CW, CH), GREEN); O.paste(out.crop((0, 0, out.width, min(out.height, CH))), ((CW - out.width) // 2, 0)); O.save(f'{W}g{c}.png'); return out.size
def paint():
    F = 'C:/development/fooocus/Fooocus_win64_2-5-0/Fooocus'; sys.argv = sys.argv[:1]; sys.path.insert(0, F); os.chdir(F)
    from modules import config
    config.update_files()
    from modules.patch import PatchSettings, patch_settings, patch_all
    patch_all()
    import modules.default_pipeline as P, modules.core as core, extras.preprocessors as pre
    patch_settings[os.getpid()] = PatchSettings(sharpness=2.0, adaptive_cfg=7.0)
    CN = F + '/models/controlnet/control-lora-canny-rank128.safetensors'; P.refresh_controlnets([CN])
    enc = lambda t: P.clip_encode(texts=[t], pool_top_k=1); neg = enc(NOT)
    for c in SAY:
        a = np.asarray(Image.open(f'{W}g{c}.png').convert('RGB')); h, w = a.shape[:2]; pos = enc(WHO + SAY[c] + END)
        for seed in (6, 1):
            p, n = core.apply_controlnet(pos, neg, P.loaded_ControlNets[CN], core.numpy_to_pytorch(pre.canny_pyramid(a, 64, 128)[..., None].repeat(3, 2)), .5, 0, .6)
            lat = core.encode_vae(vae=P.final_vae, pixels=core.numpy_to_pytorch(a))
            o = P.process_diffusion(positive_cond=p, negative_cond=n, steps=30, switch=30, width=w, height=h, image_seed=seed, callback=None, sampler_name='dpmpp_2m_sde_gpu', scheduler_name='karras', latent=lat, denoise=.48, tiled=False, cfg_scale=5.0, disable_preview=True)[0]
            b = lambda x: np.asarray(Image.fromarray(x).filter(ImageFilter.GaussianBlur(20))).astype(float)
            Image.fromarray((o + (b(a) - b(o)) * .6).clip(0, 255).astype('uint8')).save(f'{W}p{c}_{seed}.png'); print('painted', c, seed, flush=True)
def join(c, seed, dst):
    s, chin = M.plain(c); old = Image.open(f'{W}before/3-140-0-{c}.png').convert('RGBA'); o = np.asarray(old).astype(float)
    hd = np.asarray(Image.open(f'{W}head{c}.png').resize(old.size, Image.LANCZOS)).astype(float); cut = (np.arange(old.height)[:, None] < (chin + 1) * old.height / (s.height + 6))[..., None]; o = np.where(cut, hd, o)
    bw, bh = round((s.width + 6) * 8.4 * Z), round((s.height + 6) * 10.08 * Z)
    t = Image.open(f'{W}p{c}_{seed}.png').convert('RGB'); full = Image.new('RGB', (bw, bh), GREEN); full.paste(t.crop(((CW - bw) // 2, 0, (CW - bw) // 2 + bw, min(bh, CH))), (0, 0))
    new = np.asarray(full.resize(old.size, Image.LANCZOS)).astype(float)
    d = new - np.array(GREEN, float); far = np.sqrt((d ** 2).sum(2)); green = new[..., 1] - np.maximum(new[..., 0], new[..., 2])
    al = np.clip((far - 16) / 26, 0, 1) * np.clip((14 - green) / 10 + (far > 70), 0, 1) * 255
    sy, sx = old.height / (s.height + 6), old.width / (s.width + 6); yy = np.arange(old.height)[:, None]; xx = np.arange(old.width)[None, :]
    top, bottom = (chin - 4 + 3) * sy, (M.plain.belt + 3) * sy
    beside = 1 - np.clip((xx - (M.plain.head[0] + 3) * sx) / sx + 1, 0, 1) * np.clip(((M.plain.head[1] + 3) * sx - xx) / sx + 1, 0, 1)
    f = (np.maximum(np.clip((yy - top) / sy, 0, 1), beside * np.clip((yy - top) / sy + 7, 0, 1)) * np.clip((bottom - yy) / sy, 0, 1))[..., None]
    out = o.copy(); out[..., :3] = o[..., :3] * (1 - f) + new * f; out[..., 3:] = o[..., 3:] * (1 - f) + al[..., None] * f
    Image.fromarray(out.clip(0, 255).astype(np.uint8), 'RGBA').save(f'{dst}3-140-0-{c}.png')
if __name__ == '__main__':
    what = sys.argv[1]
    if what == 'guide':
        import shutil
        if not os.path.exists(W + 'before/3-140-0-10.png'): shutil.copy(M.R + 'build/hero/before_cuirass/3-140-0-10.png', W + 'before/')
        for c in SAY: print(c, guide(c))
    elif what == 'paint': paint()
    else:
        dst = sys.argv[-1] if '/' in sys.argv[-1] else M.R + 'art/hero/'
        for q in sys.argv[2:]:
            if ':' in q and '/' not in q: c, sd = map(int, q.split(':')); join(c, sd, dst)
