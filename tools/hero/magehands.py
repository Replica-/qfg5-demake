"""The magic user casting his spell (view 140, loop 0, cels 4 to 10). The painter kept confusing his hands, so the user marked them:
for each hand an arrow from wrist to fingertips, in sprite pixels, and its shape. The hands are drawn from those arrows, then painted over gently.
  python magehands.py guide               -> m140/h<cel>.png
  <fooocus python> -s magehands.py paint  -> m140/hp<cel>_<seed>.png
  python magehands.py join <cel>:<seed>... [folder]      onto the frames as they are in art/hero (boots and breastplate stay)
  python magehands.py page <out.png> [folder]            sprite, guide, result"""
import sys, os, math
sys.path[:0] = ['E:/development/qfg5-demake/build/hero']
import numpy as np, mage140 as M
from PIL import Image, ImageFilter, ImageDraw
W = M.W; R = M.R; GREEN = M.GREEN; CW, CH = 896, 1024; Z = 2.2; PX, PY = 8.4 * Z, 10.08 * Z
# wrist x, y, fingertips x, y, shape (fist, side: open hand seen from the side, back: open hand with its back to us)
HANDS = {4: [(5.4, 17.2, 1.7, 15.1, 'side'), (34.2, 14.2, 34.0, 8.7, 'side')],
         5: [(2.6, 9.9, 5.0, 6.2, 'side'), (20.4, 13.3, 17.0, 8.8, 'side')],
         6: [(10.9, 10.0, 13.0, 6.0, 'side'), (19.6, 19.3, 16.9, 15.3, 'side')],
         7: [(10.4, 17.6, 12.8, 14.1, 'fist'), (18.4, 19.0, 15.4, 15.5, 'fist')],
         8: [(10.5, 25.4, 12.2, 23.0, 'back'), (18.2, 16.9, 15.6, 13.2, 'side')],
         9: [(9.1, 25.8, 11.1, 24.2, 'fist'), (18.4, 16.9, 15.6, 14.1, 'fist')],
         10: [(7.1, 22.1, 12.0, 22.0, 'fist'), (19.1, 22.9, 14.6, 23.0, 'fist')]}
OWNHEAD = (4, 5)                        # the others take the head of cel 10, which never had a hand painted beside it
WHO = "gouache painting, 1990s adventure game character art, upper body of a blond wizard hero man casting a spell, stiff moulded brown leather cuirass over a white shirt with loose white sleeves, "
END = ", black belt with gold buckle, blue grey trousers, plain olive green background, crisp clean edges, visible brush strokes, painterly"
SAY = {4: "arms spread wide, one open hand held out low to the side, the other arm stretched out with the open hand held upright",
       5: "both forearms raised, two open hands held up at shoulder height with the fingers pointing up",
       6: "one open hand raised in front of his shoulder with the fingers pointing up, the other open hand held in front of his chest",
       7: "two small closed fists held close together in front of his chest",
       8: "one open hand resting flat against his belly with straight fingers, the other open hand raised in front of his chest with straight fingers pointing up",
       9: "one small closed fist in front of his belly, the other small closed fist raised in front of his chest",
       10: "arms folded low, two small closed fists meeting in front of his belly"}
OPEN = (4, 5, 6, 8)        # frames with open hands: the painter closes them unless told not to
NOT = "ring, jewellery, extra hands, extra arms, third hand, missing hand, spread fingers, claws, long fingers, gloves, bracers, leather sleeves, brown sleeves, necklace, blurry, pixelated, pixel art, mosaic, photo, 3d render, text, watermark, scenery, deformed hands, beard, frame, border"
SK, SH, LN = (232, 176, 132), (196, 132, 98), (104, 58, 44)
def hand(size, wx, wy, fx, fy, shape, k=3):
    """One hand as a picture with alpha, drawn three times too large."""
    im = Image.new('RGBA', (size[0] * k, size[1] * k), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    w = np.array([(wx + 3) * PX, (wy + 3) * PY]) * k; f = np.array([(fx + 3) * PX, (fy + 3) * PY]) * k
    v = f - w; L = math.hypot(*v); u = v / L; n = np.array([-u[1], u[0]]); P = lambda t, s: tuple(w + u * L * t + n * L * s)
    if shape == 'fist':
        half = .40; body = [P(0, half * .8), P(.25, half), P(.8, half), P(1.0, half * .6), P(1.02, 0), P(1.0, -half * .6), P(.8, -half), P(.25, -half), P(0, -half * .8)]
        d.polygon(body, fill=SK); d.polygon([P(.0, -half * .8), P(.25, -half), P(.8, -half), P(1.0, -half * .6), P(.95, -half * .2), P(.2, -half * .35)], fill=SH)
        d.line(body + [body[0]], fill=LN, width=2 * k, joint='curve')
        for s in (-.5, 0, .5): d.line([P(.62, half * s), P(.98, half * s * .9)], fill=LN, width=k)             # the folded fingers
        d.line([P(.60, -half * .85), P(.60, half * .85)], fill=LN, width=k)                                    # the knuckles
        d.polygon([P(.25, half * .9), P(.7, half * 1.05), P(.75, half * .6), P(.3, half * .5)], fill=SK, outline=LN)    # the thumb across
    else:
        half = .30 if shape == 'side' else .36
        body = [P(0, half * .75), P(.45, half), P(.8, half * .8), P(1.0, half * .35), P(1.0, -half * .35), P(.8, -half * .8), P(.45, -half), P(0, -half * .75)]
        d.polygon(body, fill=SK); d.polygon([P(0, -half * .75), P(.45, -half), P(.8, -half * .8), P(1.0, -half * .35), P(.95, -half * .05), P(.1, -half * .3)], fill=SH)
        d.line(body + [body[0]], fill=LN, width=2 * k, joint='curve')
        for s in ((-.4, -.05, .3) if shape == 'back' else (-.25, .2)): d.line([P(.48, half * s), P(.99, half * s * .6)], fill=LN, width=k)       # the fingers lie together
        d.polygon([P(.15, half * .8), P(.5, half * 1.45), P(.62, half * 1.3), P(.42, half * .7)], fill=SK, outline=LN)                    # the thumb
    return im.resize(size, Image.LANCZOS).filter(ImageFilter.GaussianBlur(1.2))
def top(c):
    """The painted frame above the chin, at the guide's size: s, chin, picture."""
    s, chin = M.plain(c); x0h = M.plain.head[0]; size = (round((s.width + 6) * PX), round((s.height + 6) * PY))
    if c in OWNHEAD: old = Image.open(f'{R}art/hero/3-140-0-{c}.png').convert('RGBA').resize(size, Image.LANCZOS)
    else:
        s10, _ = M.plain(10); x10 = M.plain.head[0]; M.plain(c); o10 = Image.open(f'{W}before/3-140-0-10.png').convert('RGBA'); k10 = PY / (o10.height / (s10.height + 6))
        o10 = o10.resize((round(o10.width * k10), round(o10.height * k10)), Image.LANCZOS); old = Image.new('RGBA', size, (0, 0, 0, 0)); old.paste(o10, (round((x0h - x10) * PX), 0))
    return s, chin, old
def guide(c):
    s, chin, old = top(c); big, m = M.big(s, Z); cut = round((chin - 4 + 3) * PY)
    mix = Image.new('L', big.size, 0); mix.paste(255, (0, 0, big.width, cut)); mix = mix.filter(ImageFilter.GaussianBlur(6))
    flat = Image.new('RGB', big.size, GREEN); flat.paste(old, (0, 0), old); out = Image.composite(flat, big, mix)
    for h in HANDS[c]: p = hand(big.size, *h); out.paste(p, (0, 0), p)
    old.save(f'{W}head{c}.png'); O = Image.new('RGB', (CW, CH), GREEN); O.paste(out.crop((0, 0, out.width, min(out.height, CH))), ((CW - out.width) // 2, 0)); O.save(f'{W}h{c}.png')
def paint():
    F = 'C:/development/fooocus/Fooocus_win64_2-5-0/Fooocus'; sys.argv = sys.argv[:1]; sys.path.insert(0, F); os.chdir(F)
    from modules import config
    config.update_files()
    from modules.patch import PatchSettings, patch_settings, patch_all
    patch_all()
    import modules.default_pipeline as P, modules.core as core, extras.preprocessors as pre
    patch_settings[os.getpid()] = PatchSettings(sharpness=2.0, adaptive_cfg=7.0)
    CN = F + '/models/controlnet/control-lora-canny-rank128.safetensors'; P.refresh_controlnets([CN])
    enc = lambda t: P.clip_encode(texts=[t], pool_top_k=1); seeds = [int(x) for x in os.environ.get('SEEDS', '6,1').split(',')]
    D = float(os.environ.get('D', .40)); E = float(os.environ.get('E', .6)); only = os.environ.get('ONLY')
    for c in SAY:
        if only and str(c) not in only.split(','): continue
        a = np.asarray(Image.open(f'{W}h{c}.png').convert('RGB')); h, w = a.shape[:2]; pos = enc(WHO + SAY[c] + END); neg = enc(('closed fist, clenched hand, ' if c in OPEN else '') + NOT)
        for seed in seeds:
            p, n = core.apply_controlnet(pos, neg, P.loaded_ControlNets[CN], core.numpy_to_pytorch(pre.canny_pyramid(a, 64, 128)[..., None].repeat(3, 2)), E, 0, .6)
            lat = core.encode_vae(vae=P.final_vae, pixels=core.numpy_to_pytorch(a))
            o = P.process_diffusion(positive_cond=p, negative_cond=n, steps=30, switch=30, width=w, height=h, image_seed=seed, callback=None, sampler_name='dpmpp_2m_sde_gpu', scheduler_name='karras', latent=lat, denoise=D, tiled=False, cfg_scale=5.0, disable_preview=True)[0]
            b = lambda x: np.asarray(Image.fromarray(x).filter(ImageFilter.GaussianBlur(20))).astype(float)
            Image.fromarray((o + (b(a) - b(o)) * .6).clip(0, 255).astype('uint8')).save(f'{W}hp{c}_{seed}.png'); print('painted', c, seed, flush=True)
def join(c, seed, dst):
    s, chin = M.plain(c); old = Image.open(f'{R}build/hero/m140/now/3-140-0-{c}.png').convert('RGBA'); o = np.asarray(old).astype(float)
    sy, sx = old.height / (s.height + 6), old.width / (s.width + 6); yy = np.arange(old.height)[:, None]; xx = np.arange(old.width)[None, :]
    if c not in OWNHEAD: o = np.where((yy < (chin + 1) * sy)[..., None], np.asarray(Image.open(f'{W}head{c}.png').resize(old.size, Image.LANCZOS)).astype(float), o)
    bw, bh = round((s.width + 6) * PX), round((s.height + 6) * PY)
    t = Image.open(f'{W}hp{c}_{seed}.png').convert('RGB'); full = Image.new('RGB', (bw, bh), GREEN); full.paste(t.crop(((CW - bw) // 2, 0, (CW - bw) // 2 + bw, min(bh, CH))), (0, 0))
    new = np.asarray(full.resize(old.size, Image.LANCZOS)).astype(float)
    import scipy.ndimage as nd                                  # every hand as plain as the rest of him: no drawn lines, knuckles or specks
    n = int(round(old.width / (s.width + 6) * .8)) | 1; med = np.stack([nd.gaussian_filter(nd.median_filter(new[..., i], size=n), .5) for i in range(3)], -1)
    for wx, wy, fx, fy, shape in HANDS[c]:
        qx, qy = old.width / (s.width + 6), old.height / (s.height + 6); cx, cy = ((wx + fx) / 2 + 3) * qx, ((wy + fy) / 2 + 3) * qy
        r = math.hypot((fx - wx) * qx, (fy - wy) * qy) * .75 + qx; gy, gx = np.mgrid[:old.height, :old.width]
        m = np.clip((r - np.hypot(gx - cx, gy - cy)) / qx + .5, 0, 1)[..., None]; new = new * (1 - m) + med * m
    d = new - np.array(GREEN, float); far = np.sqrt((d ** 2).sum(2)); green = new[..., 1] - np.maximum(new[..., 0], new[..., 2])
    al = np.clip((far - 16) / 26, 0, 1) * np.clip((14 - green) / 10 + (far > 70), 0, 1) * 255
    top_, bottom = (chin - 4 + 3) * sy, (M.plain.belt + 3) * sy
    beside = 1 - np.clip((xx - (M.plain.head[0] + 3) * sx) / sx + 1, 0, 1) * np.clip(((M.plain.head[1] + 3) * sx - xx) / sx + 1, 0, 1)
    f = np.maximum(np.clip((yy - top_) / sy, 0, 1), beside * np.clip((yy - top_) / sy + 9, 0, 1)) * np.clip((bottom - yy) / sy, 0, 1)
    for wx, wy, fx, fy, shape in HANDS[c]:                      # a hand before his face or below the belt comes along too
        cx, cy = ((wx + fx) / 2 + 3) * sx, ((wy + fy) / 2 + 3) * sy; r = math.hypot((fx - wx) * sx, (fy - wy) * sy) * .8
        f = np.maximum(f, np.clip((r - np.hypot(xx - cx, yy - cy)) / (sx * .8) + 1, 0, 1))
    f = f[..., None]; out = o.copy(); out[..., :3] = o[..., :3] * (1 - f) + new * f; out[..., 3:] = o[..., 3:] * (1 - f) + al[..., None] * f
    Image.fromarray(out.clip(0, 255).astype(np.uint8), 'RGBA').save(f'{dst}3-140-0-{c}.png')
def page(out, folder):
    import src
    H = 520; cells = []
    for c in HANDS:
        s = src.raw(3, 140, 0, c).convert('RGBA'); rows = min(s.height, 44); s = s.crop((0, 0, s.width, rows)); k = H / (rows * 1.2)
        a = Image.new('RGB', (round(s.width * k), H), GREEN); sp = s.resize(a.size, Image.NEAREST); a.paste(sp, (0, 0), sp)
        p = Image.open(f'{folder}3-140-0-{c}.png').convert('RGBA'); q = p.height / (src.raw(3, 140, 0, c).height + 6)
        p = p.crop((round(3 * p.width / (s.width + 6)), round(3 * q), p.width - round(3 * p.width / (s.width + 6)), round((rows + 3) * q))).resize(a.size, Image.LANCZOS)
        b = Image.new('RGB', a.size, GREEN); b.paste(p, (0, 0), p); cells.append((c, a, b))
    O = Image.new('RGB', (sum(a.width + 8 for _, a, _ in cells), 2 * H + 30), (40, 40, 40)); d = ImageDraw.Draw(O); x = 0
    for c, a, b in cells: d.text((x + 4, 2), f'frame {c}', fill=(255, 255, 255)); O.paste(a, (x, 16)); O.paste(b, (x, H + 24)); x += a.width + 8
    O.save(out)
if __name__ == '__main__':
    what = sys.argv[1]
    if what == 'guide':
        import shutil
        os.makedirs(W + 'now', exist_ok=True)
        for c in HANDS:
            if not os.path.exists(f'{W}now/3-140-0-{c}.png'): shutil.copy(f'{R}art/hero/3-140-0-{c}.png', W + 'now/')      # the frames with boots and breastplate, before the hands
            guide(c)
    elif what == 'paint': paint()
    elif what == 'page': page(sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else R + 'art/hero/')
    else:
        dst = sys.argv[-1] if '/' in sys.argv[-1] else R + 'art/hero/'
        for q in sys.argv[2:]:
            if ':' in q and '/' not in q: c, sd = map(int, q.split(':')); join(c, sd, dst)
