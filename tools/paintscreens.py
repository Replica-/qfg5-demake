"""The painted full-screen pictures of the new-game screens (art/chooser.png and art/sheet.png), made from QFG3's own
pictures 140 (three doorways) and 145 (the page of numbers). Run from the project folder with Fooocus's Python:

  C:/development/fooocus/Fooocus_win64_2-5-0/python_embeded/python.exe -s tools/paintscreens.py [chooser] [sheet]

The settings are what gives the style; CLAUDE.md explains them. paint() can be used for other screens as well."""
import os
import struct
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
FOOOCUS = "C:/development/fooocus/Fooocus_win64_2-5-0/Fooocus"
QFG3 = r"D:\Games\Quest for Glory 3"
W, H = 1344, 768
WORK = os.path.join(ROOT, "build", "screens")

CHOOSER = ("gouache painting, 1990s adventure game background, ancient roman temple portico with three open rectangular doorways "
           "between white marble columns with gilded corinthian capitals, carved golden eagle with spread wings and laurel wreath on the "
           "entablature, crimson roman banners, through the doorways a sunny mediterranean harbour town with white walls and red tiled roofs "
           "above a blue sea, stone terrace with marble steps, potted laurel and cypress leaves in the corners, visible brush strokes, "
           "painterly, warm light")
CHOOSER_NOT = ("egyptian, hieroglyphs, lion, sphinx, jungle, photo, photorealistic, 3d render, blurry, people, characters, "
               "statue in doorway, text, watermark, signature, frame, border")
SHEET = ("gouache painting, 1990s adventure game character sheet background, two large blank smooth white marble tablets with ornate "
         "gilded frames on the wall of an ancient roman temple, blank marble name plaque at the top between crimson and gold roman "
         "ornaments, in the centre a doorway with gilded lintel opening on a blue sea and a white harbour town with red roofs, marble "
         "pedestal in front of the doorway, visible brush strokes, painterly, warm light")
SHEET_NOT = ("egyptian, hieroglyphs, writing, letters, text, inscription, cracks, jungle, photo, 3d render, blurry, people, characters, "
             "watermark, signature")


def picture(number):
    """A background of QFG3 as the player saw it."""
    import sci
    from PIL import Image
    g = sci.Game(QFG3)
    d = g.read(1, number)
    po, c = struct.unpack_from("<II", d, 28)
    w, h, _, _, skip, packed = struct.unpack_from("<HHhhBB", d, c)
    s, lit = struct.unpack_from("<II", d, c + 24)
    px = bytearray(d[s:s + w * h]) if not packed else bytearray()
    while len(px) < w * h:
        n = d[s]
        s += 1
        if n & 0xC0 == 0xC0:
            px += bytes([skip]) * (n & 63)
        elif n & 0x80:
            px += bytes([d[lit]]) * (n & 63)
            lit += 1
        else:
            px += d[lit:lit + n]
            lit += n
    base = sci.palette(g.read(sci.PALETTE, 999))
    pal = sci.palette(d[po:], base) if po else base
    im = Image.new("RGB", (w, h))
    im.putdata([pal[b] for b in px[:w * h]])
    return im.resize((W, H), Image.LANCZOS)


def blank_sheet(portico):
    """Picture 145 with empty tablets instead of its lettering, and the sea of the other picture in its doorway."""
    import numpy as np
    from PIL import Image
    a = np.asarray(picture(145)).astype(float).copy()
    rng = np.random.default_rng(1)
    sx, sy = W / 320, H / 190
    for x0, y0, x1, y1 in ((10, 32, 118, 147), (208, 32, 313, 147), (10, 156, 118, 183), (208, 156, 313, 183), (61, 2, 265, 17), (129, 29, 194, 45)):
        x0, x1, y0, y1 = int(x0 * sx), int(x1 * sx), int(y0 * sy), int(y1 * sy)
        n = Image.fromarray((rng.random(((y1 - y0) // 24 + 2, (x1 - x0) // 50 + 2)) * 255).astype("uint8")).resize((x1 - x0, y1 - y0), Image.BICUBIC)
        a[y0:y1, x0:x1] = np.array((232, 222, 200)) + (np.asarray(n).astype(float)[..., None] - 128) * 0.12
    view = portico.crop((585, 215, 745, 455)).resize((int(55 * sx), int(70 * sy)))
    x, y = int(134 * sx), int(56 * sy)
    a[y:y + view.height, x:x + view.width] = np.asarray(view)
    return Image.fromarray(a.clip(0, 255).astype("uint8"))


def paint(source, prompt, negative, denoise, seed):
    """Image to image with the settings of these screens. source: a W x H picture."""
    global P, core
    import numpy as np
    from PIL import Image
    if "P" not in globals():
        argv, sys.argv = sys.argv, sys.argv[:1]  # Fooocus reads its own arguments
        sys.path.insert(0, FOOOCUS)
        os.chdir(FOOOCUS)
        from modules import config
        config.update_files()
        from modules.patch import PatchSettings, patch_all, patch_settings
        patch_all()
        import modules.core as core
        import modules.default_pipeline as P
        patch_settings[os.getpid()] = PatchSettings(sharpness=2.0, adaptive_cfg=7.0)
        sys.argv = argv
    encode = lambda t: P.clip_encode(texts=[t], pool_top_k=1)
    latent = core.encode_vae(vae=P.final_vae, pixels=core.numpy_to_pytorch(np.asarray(source)))
    return Image.fromarray(P.process_diffusion(
        positive_cond=encode(prompt), negative_cond=encode(negative), steps=30, switch=30, width=W, height=H, image_seed=seed,
        callback=None, sampler_name="dpmpp_2m_sde_gpu", scheduler_name="karras", latent=latent, denoise=denoise, tiled=False,
        cfg_scale=5.0, disable_preview=True)[0])


def fit(im):
    """The size of the game's wide screen; what is too much is cut off at the bottom."""
    from PIL import Image
    return im.convert("RGB").resize((856, 489), Image.LANCZOS).crop((0, 0, 856, 480))


if __name__ == "__main__":
    from PIL import Image
    want = sys.argv[1:] or ["chooser", "sheet"]
    os.makedirs(WORK, exist_ok=True)
    portico = os.path.join(WORK, "chooser.png")
    if "chooser" in want:
        paint(picture(140), CHOOSER, CHOOSER_NOT, 0.62, 6).save(portico)
        fit(Image.open(portico)).save(os.path.join(ROOT, "art", "chooser.png"))
    if "sheet" in want:
        im = paint(blank_sheet(Image.open(portico).convert("RGB")), SHEET, SHEET_NOT, 0.60, 5)
        im.save(os.path.join(WORK, "sheet.png"))
        fit(im).save(os.path.join(ROOT, "art", "sheet.png"))
