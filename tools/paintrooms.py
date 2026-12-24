"""Makes the full-height, hand-painted room pictures for dist\\backgrounds from the game's own ones, with the local Fooocus.

  python tools/paintrooms.py export <work>                    the game's pictures -> <work>/src
  <fooocus python> -s tools/paintrooms.py extend <work> [n..]   64 more rows above and below -> <work>/ext
  <fooocus python> -s tools/paintrooms.py paint <work> [n..]    painted over lightly -> <work>/new
  python tools/paintrooms.py sheet <work> <out.png> n..       old and new under each other

Without numbers every room is done; pictures that exist already are left alone, so a stopped run can be continued.
A room in <work>/kept is painted already: only the added rows are painted, the rest stays as it is.
"""
import os
import re
import sys

import numpy as np
from PIL import Image

FOOOCUS = 'C:/development/fooocus/Fooocus_win64_2-5-0/Fooocus'
HERE = os.path.dirname(os.path.abspath(__file__))
PAD, HIGH, ROUND = 64, 528, 4000  # a picture ROUND columns wide goes all the way round
DENOISE = 0.38  # bare rock, sea and large halls
GENTLE = 0.27  # where figures, signs and furniture must stay what they are
BROAD = [(2000, 2000), (2200, 2401), (2800, 2800), (3200, 3200), (3550, 3552), (3900, 3902), (4200, 4503), (5000, 5002),
         (5600, 5701), (7000, 7203), (7501, 7501), (7600, 7620), (7900, 7900), (7950, 7950)]
NATURAL = [(7000, 7050), (7200, 7203), (7600, 7600), (7610, 7620)]  # the added rows' own colours fit: grass, sand
AGAIN = {  # rooms whose added rows came out badly the usual way: another seed, and what is above and below only
    5301: (21, 'rugged brown rocky cave, jagged rocks, rough stone ceiling, dirt ground with stones'),
    5002: (34, 'huge brown rock cliffs, blue sky, dark bare ground with grass and stones'),
    5800: (21, 'rocky mountain, blue sky with small clouds, blue sea water with waves'),
}
LOCK = 0.75  # how much of the original's broad colours is put back

ISLE = 'small rocky Greek island in the sea, stone houses with thatched and red tile roofs, palm trees, boulders, blue sky with small clouds, sandy shore'
HUT = 'dark empty Greek village hut inside, wooden roof beams, plain plaster walls, plank floor, unlit, black shadows at the sides'
PASS = 'mountain pass, tall grey boulders with green bushes, cliffs, dirt path, grass and ferns in the foreground'
CANYON = 'dry canyon with tall brown rock pillars, a giant nest of branches on top, cliffs, pale sky, dark sandy ground'
TEMPLE = 'dark night, ancient temple with crimson glowing columns, ring of red glowing lava, black jagged rocks, darkness'
SEABED = 'underwater scene, deep teal sea, sea floor with coral and dark rocks'
RUIN = 'underwater ruins of Atlantis, blue water, white marble columns, sea floor, dark walls'
ARENA = 'large round indoor arena at night, marble columns, purple and green banners, torches, bare sand floor, dark rows of seats'
TAVERN = 'large dim tavern inside, wooden balcony and beams, brick arches with barrels, tables and stools, stone floor, dark ceiling'
HADES = 'underworld cavern, red and orange glow, dark rock columns, lava, stone arches'
CLIFF = 'tall grey cliff wall, stone gate with a winged horned skull on top, bent old trees, grass, boulders in the foreground'
SCENES = [  # first number, last number, what is to be seen
    (2000, 2002, 'Greek city square by day, arcades, white bridges over canals, market stalls, red tile roofs, blue sky with small clouds'),
    (2100, 2101, 'Mediterranean harbour village, white houses with red tile roofs, stone gate, palm trees, rocky cliffs, blue sky, sandy ground, boulders'),
    (2200, 2200, 'Mediterranean town square, yellow stone houses with red tile roofs, rocky hills, blue sky with small clouds, grass, flat rocks and ferns'),
    (2300, 2300, 'Mediterranean hillside town, grey stone walls, red tile roofs, large rocks, bridge over a ravine, blue sky with small clouds'),
    (2400, 2401, 'round Greek throne hall at night, gold lit columns, long hanging banners, blue drapes, dark benches, polished golden floor with Greek key pattern'),
    (2500, 2511, TAVERN),
    (2600, 2600, 'dark green study inside, wooden ceiling beams, desk, bookshelf, dim light'),
    (2700, 2700, 'bright scholar\'s study inside, dark ceiling beams, desk with papers, bookshelves, wooden stairs'),
    (2800, 2800, 'purple cave home, carved stone facade, round window, dark rocks'),
    (2900, 3000, 'dim inn inside, wooden stairs and balcony, ceiling beams, wooden floor, lamp light'),
    (3100, 3100, 'bright apothecary shop inside, white walls, shelves with jars, potted plants, red dried herbs hanging, wooden floor'),
    (3200, 3200, 'dark rocky cave dwelling, stone columns, dim lamps, cool grey rock'),
    (3400, 3400, 'stone bank hall inside, iron grating, wooden roof beams, grey stone walls'),
    (3500, 3500, 'dark guild hall inside, wooden ceiling, torches, coloured banners, barrels in the foreground'),
    (3550, 3552, ARENA),
    (3600, 3700, 'rich dark villa hall inside, stairs with railing, arched doors, green and red carpet, lamp light'),
    (3700, 3700, 'dark villa bedroom, bed with blue cover, golden wings on the wall, stairs with railing, green and red carpet'),
    (3800, 3800, 'adventurers\' guild hall inside, trophies on the wall, suit of armour, red ceiling, polished floor'),
    (3900, 3902, 'sea shore by day, wooden house on stilts in the sea, small dock, blue sky with small clouds, calm water'),
    (4000, 4001, 'very dark laboratory inside, black and white checkered floor, wooden walls, pink glowing crystal machine, fireplace'),
    (4100, 4150, 'fairy-tale wizard castle floating in pink and violet clouds, golden domes, pointed blue tower roof'),
    (4150, 4150, 'giant face looking out of violet and pink clouds, small round temple with a pointed blue roof on a floating island'),
    (4200, 4200, 'wizard\'s great round hall, starry dark blue ceiling, gold trimmed teal wall panels, round golden sun and moon symbols, purple checkered floor'),
    (4400, 4400, 'underwater scene, blue sea floor, dark rocks, golden round door'),
    (4500, 4601, RUIN),
    (4700, 4800, 'dark enchanted forest at night, brown trees shaped like women with raised arms, green grass, ferns, mushrooms'),
    (4800, 4800, 'dark enchanted forest at night, ruins of stone columns, carved stone fountain, green grass, ferns'),
    (5000, 5002, 'ochre stone fortress with red tile roofs, huge brown cliffs behind, stone wall, bare ground'),
    (5100, 5200, 'palace hall inside, blue and white walls, gold trim, balcony, checkered floor, carpets'),
    (5300, 5301, 'rugged brown rocky lair, large roots and jagged rocks, bones, cave mouth with spikes'),
    (5400, 5400, 'dark blue cave with a bright opening to the sky, stalactites'),
    (5500, 5510, CLIFF),
    (5600, 5701, HADES),
    (5600, 5600, 'underworld cavern glowing red and orange, giant dragon skeleton, spine and ribs, dark rock'),
    (5800, 5800, ISLE), (5801, 5890, HUT), (5900, 5900, ISLE), (5910, 5980, HUT), (6000, 6000, ISLE), (6010, 6090, HUT),
    (6100, 6100, ISLE), (6110, 6180, HUT), (6200, 6200, ISLE), (6210, 6340, HUT),
    (6800, 6801, 'stone castle on a small rocky island at night, dark violet sky with stars, sea, palm trees'),
    (6810, 6811, 'stone castle with red tower roofs on a small rocky island by day, blue sky with small clouds, sea, palm trees, sand'),
    (6900, 6901, 'fortress courtyard at night, blue moonlight, white columns, towers, barrels, archery target, starry sky'),
    (6910, 6911, 'fortress courtyard by day, white columns, towers with red roofs, barrels, archery target, blue sky with small clouds'),
    (7000, 7050, PASS),
    (7200, 7203, CANYON),
    (7300, 7400, TEMPLE),
    (7500, 7500, 'stone fortress gate, tower with red roof, rock wall, palm trees, blue sky'),
    (7501, 7501, 'close view of a round archery target with blue, yellow and red rings before a grey stone wall'),
    (7600, 7620, 'rocky island with large boulders and palm trees, sandy shore, blue sky with small clouds, sea'),
    (7700, 7700, 'dark green fairy garden, large mushroom table, dense hedges, flowers, round stones'),
    (7800, 7800, 'misty violet graveyard, ruined temple gate, bare trees, cypresses, fog'),
    (7900, 7950, SEABED),
    (7910, 7910, 'underwater scene, teal sea floor, dark cliffs, sunken ship, fallen giant statue head, distant columns'),
    (9200, 9200, HUT),
]
PLAIN = 'late 1990s adventure game background, pre-rendered scenery, detailed texture, wide shot, empty scene, '
PAINTED = ('hand-painted background art from an early 1990s fantasy adventure game, traditional gouache painting on '
           'illustration board, visible brush strokes, simplified shapes, empty scene, no people, ')
NEG = 'fire, candles, photo, photorealistic, 3d render, plastic, blurry, people, characters, text, watermark, signature, frame, border'
NEG_GENTLE = NEG.replace('fire, candles, ', '').replace('people, characters, ', '')
NEG_EXTEND = 'blurry, lowres, people, characters, text, watermark, logo, frame, border, black bars, picture in picture'


def scene(n):
    fits = [(b - a, text) for a, b, text in SCENES if a <= n <= b]
    if not fits:
        raise SystemExit('no description of room %d' % n)
    return min(fits)[1]


def export(work):
    sys.path.insert(0, HERE)
    import img
    import spk
    s = spk.Spk(spk.DEFAULT_DATA + r'\CDN.SPK')
    os.makedirs(work + '/src', exist_ok=True)
    for name in sorted(s.entries):
        m = re.match(r'IMG[/\\](\d+)\.IMG$', name)
        if m:
            scene(int(m.group(1)))
            img.backdrop(s, int(m.group(1))).save('%s/src/%s.png' % (work, m.group(1)))


def fooocus():
    global core, pipeline, iw, config
    sys.argv = sys.argv[:1]
    sys.path.insert(0, FOOOCUS)
    os.chdir(FOOOCUS)
    from modules import config
    config.update_files()
    from modules.patch import PatchSettings, patch_settings, patch_all
    patch_all()
    import modules.default_pipeline as pipeline
    import modules.core as core
    import modules.inpaint_worker as iw
    patch_settings[os.getpid()] = PatchSettings(sharpness=2.0, adaptive_cfg=7.0)


def windows(w, wide, lap):
    """First columns of the pieces, and how wide they are."""
    if w == ROUND:
        n = -(-w // (wide - lap))
        return [round(i * w / n) for i in range(n)], wide
    wide = min(w, wide)
    n = max(1, -(-(w - lap) // (wide - lap))) if w > wide else 1
    return [round(i * (w - wide) / max(1, n - 1)) for i in range(n)], wide


def level(full):
    """Takes the added bottom rows' broad colours back towards those of the picture's own last rows, where they went astray."""
    import scipy.ndimage as nd
    around = 'wrap' if full.shape[1] == ROUND else 'nearest'
    grey = lambda a: (a @ np.array([.299, .587, .114]))[..., None]
    n = PAD + 3
    rows = full[-n:][::-1].astype(float)
    edge = nd.gaussian_filter1d(full[-n - 20:-n].astype(float).mean(0), 40, axis=0, mode=around)[None]
    low = nd.gaussian_filter(rows, (6, 24, 0), mode=['nearest', around, 'nearest'])
    colour = low - grey(low) - (edge - grey(edge)) * grey(low) / np.maximum(grey(edge), 1)
    astray = np.clip((np.sqrt((colour ** 2).sum(-1, keepdims=True)) - 14) / 30, 0, 1)
    astray = astray * np.clip((grey(edge) - 12) / 20, 0, 1)  # an almost black edge says nothing about colour
    astray = nd.gaussian_filter(astray, (4, 16, 0), mode=['nearest', around, 'nearest'])
    fine = rows - low
    bright = grey(low) + 0.4 * (grey(edge) - grey(low))
    want = edge * bright / np.maximum(grey(edge), 1) + grey(fine) + 0.5 * (fine - grey(fine))
    ramp = np.clip((n - np.arange(n)) / 16, 0, 1)[:, None, None]
    out = full.copy()
    out[-n:] = np.clip(rows + (want - rows) * astray * ramp * 0.9 + 0.5, 0, 255)[::-1].astype(np.uint8)
    return out


def extend(src, seed=11, natural=False):
    import scipy.ndimage as nd
    full = np.pad(src, [[PAD, PAD], [0, 0], [0, 0]], mode='edge').copy()
    known = np.zeros(full.shape[:2], bool)
    known[PAD + 3:-PAD - 3] = True
    w = src.shape[1]
    starts, wide = windows(w, 856, 230)
    for x in starts:
        cols = np.arange(x, x + wide) % w
        k = known[:, cols]
        for a, b in ((0, PAD + 3), (HIGH - PAD - 3, HIGH)):  # some of the neighbour again, so the seam closes
            k[a:b] = nd.binary_erosion(k[a:b], np.ones((1, 49)), border_value=1)
        mask = np.where(k, 0, 255).astype(np.uint8)
        t = iw.current_task = iw.InpaintWorker(image=np.ascontiguousarray(full[:, cols]), mask=mask, use_fill=True, k=1.0)
        lat, lmask = core.encode_vae_inpaint(mask=core.numpy_to_pytorch(t.interested_mask), vae=pipeline.final_vae,
                                             pixels=core.numpy_to_pytorch(t.interested_image))
        fill = core.encode_vae(vae=pipeline.final_vae, pixels=core.numpy_to_pytorch(t.interested_fill))['samples']
        t.load_latent(latent_fill=fill, latent_mask=lmask)
        pipeline.final_unet = t.patch(inpaint_head_model_path=head, inpaint_latent=lat, inpaint_latent_mask=lmask, model=base)
        out = pipeline.process_diffusion(
            positive_cond=pos, negative_cond=neg, steps=24, switch=19, width=fill.shape[3] * 8, height=fill.shape[2] * 8,
            image_seed=seed, callback=None, sampler_name='dpmpp_2m_sde_gpu', scheduler_name='karras', latent={'samples': fill},
            denoise=1.0, tiled=False, cfg_scale=4.0, disable_preview=True)[0]
        full[:, cols] = t.post_process(out)
        known[:, cols] = True
    full[PAD + 3:-PAD - 3] = src[3:-3]
    return full if natural else level(full)


def paint(src, strength=DENOISE):
    import scipy.ndimage as nd
    w = src.shape[1]
    lap = 190
    starts, wide = windows(w, 852, lap)
    tall = 832
    broad = round(wide * tall / HIGH / 64) * 64
    total, weight = np.zeros(src.shape), np.zeros((1, w, 1))
    for x in starts:
        cols = np.arange(x, x + wide) % w
        im = Image.fromarray(src[:, cols]).resize((broad, tall), Image.LANCZOS)
        latent = core.encode_vae(vae=pipeline.final_vae, pixels=core.numpy_to_pytorch(np.asarray(im)))
        done = pipeline.process_diffusion(
            positive_cond=pos, negative_cond=neg, steps=18, switch=18, width=broad, height=tall, image_seed=7, callback=None,
            sampler_name='dpmpp_2m_sde_gpu', scheduler_name='karras', latent=latent, denoise=strength, tiled=False, cfg_scale=5.0,
            disable_preview=True)[0]
        done = np.asarray(Image.fromarray(done).resize((wide, HIGH), Image.LANCZOS), float)
        edge = np.minimum(np.arange(wide) + 1, wide - np.arange(wide)) / lap
        f = np.clip(edge * 1.6 - 0.3, 0.001, 1)[None, :, None]  # the outermost columns are painted least surely
        total[:, cols] += done * f
        weight[:, cols] += f
    out = total / weight
    mode = ['nearest', 'wrap' if w == ROUND else 'nearest', 'nearest']
    out += LOCK * (nd.gaussian_filter(src.astype(float), (18, 18, 0), mode=mode) - nd.gaussian_filter(out, (18, 18, 0), mode=mode))
    return np.clip(out + 0.5, 0, 255).astype(np.uint8)


def sheet(work, out, numbers):
    parts = []
    for n in numbers:
        for d in ('ext', 'new'):
            im = Image.open('%s/%s/%d.png' % (work, d, n))
            parts.append(im.resize((round(im.width * 300 / im.height), 300), Image.LANCZOS).crop((0, 0, 1700, 300)))
    all_ = Image.new('RGB', (max(p.width for p in parts), 304 * len(parts)))
    for i, p in enumerate(parts):
        all_.paste(p, (0, 304 * i))
    all_.save(out)


if __name__ == '__main__':
    what, work = sys.argv[1], os.path.abspath(sys.argv[2])
    if what == 'export':
        export(work)
    elif what == 'sheet':
        sheet(work, sys.argv[3], [int(a) for a in sys.argv[4:]])
    else:
        numbers = [int(a) for a in sys.argv[3:]] or sorted(int(f[:-4]) for f in os.listdir(work + '/src'))
        kept = lambda n: '%s/kept/%d.png' % (work, n)
        fooocus()
        read = lambda path: np.asarray(Image.open(path).convert('RGB'))
        encode = lambda text: pipeline.clip_encode(texts=[text], pool_top_k=1)
        neg = encode(NEG_EXTEND)
        if what == 'extend':
            head, patch = config.downloading_inpaint_models('v2.6')
            pipeline.refresh_everything('None', config.default_base_model_name, [], [(patch, 1.0)], use_synthetic_refiner=True)
            base = pipeline.final_unet
        folder = '%s/%s/' % (work, 'ext' if what == 'extend' else 'new')
        os.makedirs(folder, exist_ok=True)
        for n in numbers:
            dst = folder + '%d.png' % n
            if os.path.exists(dst):
                continue
            broad = any(a <= n <= b for a, b in BROAD)
            figures = not broad and scene(n) != HUT
            if what == 'extend':
                seed, text = AGAIN.get(n, (11, scene(n)))
                pos = encode(PLAIN + text)
            else:
                pos = encode((PAINTED.replace('no people, ', '') if figures else PAINTED) + scene(n))
                neg = encode(NEG_GENTLE if figures else NEG)
            if what == 'extend':
                out = extend(read(kept(n) if os.path.exists(kept(n)) else '%s/src/%d.png' % (work, n)), seed, any(a <= n <= b for a, b in NATURAL))
            else:
                old = read('%s/ext/%d.png' % (work, n))
                out = paint(old, DENOISE if broad else GENTLE)
                if os.path.exists(kept(n)):
                    y = np.arange(HIGH)
                    f = np.clip((np.minimum(y, HIGH - 1 - y) - PAD) / 24, 0, 1)[:, None, None]
                    out = np.clip(old * f + out * (1 - f) + 0.5, 0, 255).astype(np.uint8)
            Image.fromarray(out).save(dst + '.tmp', 'PNG')
            os.replace(dst + '.tmp', dst)
            print('done', n, flush=True)
