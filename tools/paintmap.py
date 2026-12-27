"""The map of Marete seen from above, painted over in the manner of QFG3's travel maps (its pictures 150 to 180).

  python tools/paintmap.py guide                         build/map/src.png -> build/map/guide.png, in QFG3's colours, twice as large
  <fooocus python> -s tools/paintmap.py paint NAME [denoise canny seed ip] [x y]   tiles -> build/map/<NAME>.png; with x y one tile only
  <fooocus python> -s tools/paintmap.py again NAME       streams and roads back in, painted over lightly -> NAME2.png
  <fooocus python> -s tools/paintmap.py rocks NAME       every rock from close by -> NAMEr.png
  <fooocus python> -s tools/paintmap.py places NAME [which..]   city, ruins and mounds from close by -> NAME_full.png
  python tools/paintmap.py save NAME                     -> art/map.jpg

src.png is the game's own IMG/9000.IMG, 2304 x 1600. Coasts, mountains, rivers and roads must stay on their pixels: the
game's walking areas are drawn along them.
"""
import os
import sys

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__))).replace('\\', '/')
WORK = HERE + '/build/map/'
FOOOCUS = 'C:/development/fooocus/Fooocus_win64_2-5-0/Fooocus'
TILE, STEP = 1024, 768  # in pixels of the large picture
POSITIVE = ('gouache painting, 1990s Sierra adventure game VGA background, wide view from high above over %s, rich texture, countless small '
            'brush dabs, saturated deep colours, strong contrast, deep shadows, visible brush strokes, painterly, warm light')
NEGATIVE = ('stars, sparkles, leaves in the water, photo, photorealistic, satellite photo, 3d render, blurry, people, characters, animals, text, letters, watermark, signature, frame, '
            'border, buildings, houses, roofs, village, bricks, orange, pink, flat colours, cel shading, cartoon, vector art, outlines, smooth, map, '
            'faded, washed out, pale, pastel, haze, lawn, meadow, grass plain')
LAND = ('a wild greek island, dense very dark olive green palm groves, many palm trees with feathery star shaped crowns seen from above, cypresses, brown earth '
        'between them, eroded craggy grey and tan rock ridges with dark crevices, bright blue streams, sandy beaches, deep dark navy blue sea '
        'with white surf along the coast')
ROCKS = ('rugged grey and tan boulders and rock ridges with dark crevices between dark green palm trees, sandy beaches, deep dark navy blue sea')
SEA = 'deep dark navy blue sea with soft long brush strokes, white surf'
CITY = ('a small ancient greek harbour city, white and ochre houses with red tile roofs, large round stone arena, blue canals with bridges, '
        'palm trees, tan rocks around, dirt road, sandy beach, deep blue sea')

# The roads as they run on src.png, roughly; trace() finds the middle of the pale line between these points.
ROADS = [
    [(1277, 840), (1292, 862), (1327, 947), (1345, 960), (1365, 967), (1385, 969), (1400, 982), (1425, 996), (1455, 992), (1485, 986), (1500, 972), (1507, 960),
     (1525, 947), (1545, 930), (1552, 922)],
    [(1348, 962), (1360, 980), (1365, 997), (1355, 1007), (1337, 1015), (1331, 1026), (1342, 1036), (1357, 1045), (1356, 1062)],
    [(1356, 1062), (1315, 1065), (1302, 1070), (1292, 1082), (1280, 1067), (1260, 1070), (1245, 1082), (1240, 1100), (1250, 1112), (1240, 1127), (1247, 1145),
     (1255, 1160), (1257, 1185), (1267, 1202), (1287, 1217), (1307, 1227), (1325, 1236), (1342, 1222), (1362, 1230), (1385, 1242), (1410, 1250), (1435, 1252),
     (1450, 1260), (1460, 1272)],
    [(1385, 1242), (1389, 1225), (1382, 1215)],
    [(1000, 1080), (1015, 1092), (1035, 1102), (1060, 1104), (1080, 1117), (1105, 1126), (1112, 1142), (1140, 1147), (1155, 1162), (1164, 1176), (1175, 1161),
     (1195, 1170), (1215, 1167), (1230, 1157), (1247, 1153)],
    [(1112, 1142), (1115, 1165), (1125, 1180), (1120, 1187)],
]
# Places painted large, one by one: middle, width in map pixels, what is there.
STONES = 'palm trees seen from above, tan and grey rocks with dark crevices, dark undergrowth'
# The city first: the rocks round it are laid over its edge, or it grows houses there.
PLACES = {'city': ((1318, 1186), 176, .46, CITY),
          'canal': ((1283, 1108), 140, .4, 'a bright blue stream running down a gorge between pale stacked rocks, dirt road, ' + STONES),
          'white': ((1222, 1236), 130, .36, 'pale stacked layered boulders, sandy beach, blue sea, ' + STONES),
          'mound': ((1183, 1050), 120, .39, 'low round terraced earth mounds, ring above ring, brown and tan, among ' + STONES),
          'tower': ((1188, 1118), 110, .36, 'a tall pale rounded rock tower of piled boulders, thin blue brooks, ' + STONES),
          'terraces': ((1095, 1175), 140, .38, 'layered banded boulders like terraced domes, winding dirt road, sandy beach, blue sea, ' + STONES),
          'rocks': ((1030, 1130), 130, .34, 'layered banded boulders, dirt road, ' + STONES),
          'tip': ((1455, 1285), 130, .36, 'layered banded rocks on a headland, sandy beach, deep blue sea, ' + STONES),
          'cape': ((1610, 908), 120, .38, 'rocky headland with sandy beach, deep blue sea with white surf, ' + STONES),
          'ring': ((1311, 1078), 100, .36, 'an ancient round ruin of grey stone rings on terraced rocks, stacked stone walls beside it, dirt road, ' + STONES)}


def trace(pale):
    """The roads as a mask: the cheapest way over pale pixels from point to point."""
    import heapq
    cost = 1 + 14 * (1 - pale)
    out = np.zeros(pale.shape, bool)
    for line in ROADS:
        for (ax, ay), (bx, by) in zip(line, line[1:]):
            x0, y0, x1, y1 = min(ax, bx) - 12, min(ay, by) - 12, max(ax, bx) + 13, max(ay, by) + 13
            best, back, heap = {(ax, ay): 0}, {}, [(0, (ax, ay))]
            while heap:
                c, n = heapq.heappop(heap)
                if n == (bx, by):
                    break
                if c > best[n]:
                    continue
                for dx in (-1, 0, 1):
                    for dy in (-1, 0, 1):
                        m = n[0] + dx, n[1] + dy
                        if (dx or dy) and x0 <= m[0] < x1 and y0 <= m[1] < y1:
                            q = c + cost[m[1], m[0]] * (1.414 if dx and dy else 1)
                            if q < best.get(m, 1e9):
                                best[m], back[m] = q, n
                                heapq.heappush(heap, (q, m))
            n = bx, by
            while n != (ax, ay):
                out[n[1], n[0]] = True
                n = back[n]
    return out


def palms(im, wood):
    """Palm beside palm, as a layout for the painter: crowns of feathery leaves, light on the side of the sun."""
    from PIL import ImageDraw
    rng = np.random.RandomState(5)
    d = ImageDraw.Draw(im)
    spots = [(x + rng.uniform(-6, 6), y + rng.uniform(-6, 6)) for y in range(0, im.height, 15) for x in range(0, im.width, 16)]
    for x, y in spots:
        cx, cy = int(x) // 2, int(y) // 2
        if not (0 <= cx < wood.shape[1] and 0 <= cy < wood.shape[0]) or wood[cy, cx] < .75:
            continue
        size, turn, tone = rng.uniform(9, 14), rng.uniform(0, 6.3), rng.uniform(.75, 1.2)
        d.ellipse((x - size * .7 + 3, y - size * .5 + 5, x + size * .7 + 3, y + size * .6 + 5), fill=(14, 20, 8))
        n = rng.randint(8, 11)
        for i in range(n):
            a = turn + i * 6.283 / n + rng.uniform(-.15, .15)
            sun = max(0, np.cos(a - 3.9)) * .8 + .45
            tip = x + np.cos(a) * size, y + np.sin(a) * size * .85
            mid = x + np.cos(a + .18) * size * .55, y + np.sin(a + .18) * size * .5
            c = tuple(int(min(255, v * tone * sun)) for v in (92, 114, 28))
            d.line([(x, y), mid, tip], fill=c, width=3)
        d.ellipse((x - 1.5, y - 1.5, x + 1.5, y + 1.5), fill=(96, 84, 34))
    return im


def guide():
    import scipy.ndimage as nd
    a = np.asarray(Image.open(WORK + 'src.png').convert('RGB')).astype(float)
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    soft = lambda m, s: nd.gaussian_filter(m.astype(float), s)
    mix = lambda p, q, t: p + (q - p) * np.clip(t, 0, 1)
    water = np.clip((soft((b > r * 1.25) & (b > g * 1.02) & (b > 60), 1.0) - .35) / .3, 0, 1)
    dry = 1 - water
    grey = a @ [.299, .587, .114]
    green = (g > b * 1.25) & (g > r * .92) | (grey < 45)
    wood = np.clip((soft(green * dry, 4) / np.maximum(soft(dry, 4), .05) - .3) / .3, 0, 1)
    # the dark side of the volcano is brown rock, not wood: go by the colour of the whole neighbourhood
    hue = soft((g - r) * dry, 7) / np.maximum(soft(dry, 7), .05)
    yy, xx = np.mgrid[:grey.shape[0], :grey.shape[1]]
    wood = wood * np.where((xx - 890) ** 2 + (yy - 560) ** 2 < 420 ** 2, np.clip((hue + 5) / 6, 0, 1), 1)
    wood = wood * ((xx - 890) ** 2 + (yy - 550) ** 2 > 128 ** 2)  # nothing grows in the crater
    for x, y, far in ((1180, 1050, 30), (1206, 1058, 14), (1097, 1175, 16)):  # terraced mounds: the game's own pixels
        wood = wood * np.clip((np.hypot(xx - x, (yy - y) * 1.5) - far + 6) / 8, 0, 1)
    lands, n = nd.label(dry > .5)
    islet = np.concatenate([[False], nd.sum(dry > .5, lands, range(1, n + 1)) < 2500])[lands]
    even = lambda s: soft(grey * dry, s) / np.maximum(soft(dry, s), .02)
    broad, wide = even(3), even(22)
    shape = np.clip((broad - wide) / 42, -1, 1)[..., None]
    fine = np.clip((grey - broad) / 45, -1, 1)[..., None]
    # tree beside tree: round crowns, lit from the left, with the dark ground between them
    rng = np.random.RandomState(3)
    tops = nd.gaussian_filter(rng.randn(*grey.shape), 2.6)
    tops = np.clip(tops / tops.std() / 2.2, -1, 1)
    side = np.clip((np.roll(tops, -2, (0, 1)) - tops) * -1.3, -1, 1)[..., None]
    tops = tops[..., None]
    greens = mix(mix(np.array([44, 58, 16.]), np.array([16, 24, 8.]), -tops * 1.3 - fine * .5), np.array([82, 100, 28.]), side * .8 + fine * .5)
    earth = np.clip((soft((r > g * 1.25) & (r > b * 1.4) & (grey > 40) & (grey < 150), 2) - .35) / .3, 0, 1)[..., None] * wood[..., None]
    greens = mix(greens, np.array([122, 80, 44.]), earth * .8)
    # every boulder and ridge stays the game's own: its pixels, the dither smoothed away, a little warmer and with more contrast
    rocks = np.stack([nd.median_filter(a[..., c], 3) for c in range(3)], -1)
    rocks = np.clip((rocks - 110) * 1.12 + 112, 0, 255) * np.array([1.0, .98, .94])
    land = rocks + (greens - rocks) * wood[..., None]
    sand = np.clip((soft((r > 190) & (r > b * 1.3) & (g > b * 1.15), .8) - .3) / .4, 0, 1)[..., None]
    land = mix(land, np.array([232, 200, 130.]), sand)
    pale = soft((np.abs(r - g) < 32) & (g - b < 46) & (b - g < 14) & (grey > 68), 1.2)
    way = trace(np.clip(pale, 0, 1))
    beside = np.clip(soft(way, 3.2) * 9, 0, 1)[..., None]  # a dark verge, so that the road stands out
    land = mix(land, np.array([40, 42, 22.]), beside * .45)
    road = np.clip(soft(nd.binary_dilation(way, iterations=1), .8) * 1.25, 0, 1)[..., None]
    land = mix(land, np.array([206, 170, 116.]), road)
    sea = np.clip(a * np.array([.8, .92, .96]), 0, 255)  # the game's own deep blue
    out = land + (sea - land) * water[..., None]
    inland = nd.binary_dilation(nd.binary_opening(water > .5, iterations=9), iterations=14)
    Image.fromarray(np.clip(np.maximum(np.clip(1 - wood - road[..., 0] - sand[..., 0], 0, 1) * dry, soft(nd.binary_dilation(islet, iterations=5), 2)) * 255, 0, 255).astype(np.uint8)).resize(
        (2 * grey.shape[1], 2 * grey.shape[0]), Image.BICUBIC).save(WORK + 'rock.png')
    keep = np.maximum(road[..., 0], np.clip(soft((water > .5) & ~inland, .8) * 1.3, 0, 1))
    big = grey.shape[1] * 2, grey.shape[0] * 2
    Image.fromarray(np.clip(keep * 255, 0, 255).astype(np.uint8)).resize(big, Image.BICUBIC).save(WORK + 'keep.png')
    out = Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)).resize(big, Image.BICUBIC)
    out = palms(out, wood * dry * (1 - beside[..., 0] * .9) * (1 - sand[..., 0]) * (1 - earth[..., 0]) * (1 - islet))
    out.save(WORK + 'guide.png')


def load():
    global P, core, pre, ip, enc, base, CN, REF, NEG
    sys.argv = sys.argv[:1]
    sys.path.insert(0, FOOOCUS)
    os.chdir(FOOOCUS)
    from modules import config
    config.update_files()
    from modules.patch import PatchSettings, patch_settings, patch_all
    patch_all()
    import modules.default_pipeline as P
    import modules.core as core
    import extras.ip_adapter as ip
    import extras.preprocessors as pre
    patch_settings[os.getpid()] = PatchSettings(sharpness=2.0, adaptive_cfg=7.0)
    m = FOOOCUS + '/models/controlnet/'
    CN = m + 'control-lora-canny-rank128.safetensors'
    adapter = m + 'ip-adapter-plus_sdxl_vit-h.bin'
    P.refresh_controlnets([CN])
    ip.load_ip_adapter(FOOOCUS + '/models/clip_vision/clip_vision_vit_h.safetensors', m + 'fooocus_ip_negative.safetensors', adapter)
    enc = lambda t: P.clip_encode(texts=[t], pool_top_k=1)
    NEG = enc(NEGATIVE)
    base = P.final_unet
    # the open country of QFG3's maps, without the dark branches in front
    look = [Image.open(WORK + 'q%d.png' % n).convert('RGB').crop(box).resize((224, 224), Image.LANCZOS)
            for n, box in ((180, (170, 85, 260, 175)), (170, (150, 60, 250, 160)))]
    REF = [ip.preprocess(np.asarray(i), ip_adapter_path=adapter) for i in look]


def run(img, text, denoise, edge, seed, look):
    h, w = img.shape[:2]
    p, n = enc(POSITIVE % text), NEG
    if edge:
        lines = pre.canny_pyramid(img, 64, 128)[..., None].repeat(3, 2)
        p, n = core.apply_controlnet(p, n, P.loaded_ControlNets[CN], core.numpy_to_pytorch(lines), edge, 0, .6)
    P.final_unet = ip.patch_model(base, [(r, .7, look) for r in REF]) if look else base
    lat = core.encode_vae(vae=P.final_vae, pixels=core.numpy_to_pytorch(img))
    o = P.process_diffusion(positive_cond=p, negative_cond=n, steps=30, switch=30, width=w, height=h, image_seed=seed, callback=None,
                            sampler_name='dpmpp_2m_sde_gpu', scheduler_name='karras', latent=lat, denoise=denoise, tiled=False,
                            cfg_scale=5.0, disable_preview=True)[0]
    P.final_unet = base
    return o


def lock(o, src, k=.8, r=24):
    from PIL import ImageFilter
    blur = lambda x: np.asarray(Image.fromarray(x).filter(ImageFilter.GaussianBlur(r))).astype(float)
    return np.clip(o + (blur(src) - blur(o)) * k, 0, 255)


def again(name):
    """Streams and roads laid back into the painting, for the second, light pass."""
    read = lambda n, m: np.asarray(Image.open(WORK + n + '.png').convert(m)).astype(float)
    k = read('keep', 'L')[..., None] / 255
    a = read(name, 'RGB')
    Image.fromarray((a + (read('guide', 'RGB') - a) * k).clip(0, 255).astype(np.uint8)).save(WORK + name + '_in.png')


def tile(img, rock, text, seed=6):
    """Woods, coast and sea freely; the rocks a second time, gently, so that each keeps its shape."""
    o = lock(run(img, text, .42, .6, seed, .2), img)
    if rock.mean() > .01:
        import scipy.ndimage as nd
        q = lock(run(img, ROCKS, .34, .8, seed, .2), img)
        o = o + (q - o) * np.clip(nd.gaussian_filter(nd.maximum_filter(rock[..., 0], 5), 3) * 1.2, 0, 1)[..., None]
    return o


# Paths the painter invented in the woods: middle, radius, and from how far off the palms over them are taken.
PATHS = [((1241, 1007), 17, (0, -30)), ((1299, 1050), 15, (-26, -22)), ((1307, 1060), 9, (-26, -26))]


def nopaths(full):
    old = full.copy()
    for (x, y), far, (dx, dy) in PATHS:
        r = 2 * far + 12
        part = lambda a, b: np.s_[2 * b - r:2 * b + r, 2 * a - r:2 * a + r]
        yy, xx = np.mgrid[-r:r, -r:r]
        f = np.clip((2 * far + 10 - np.hypot(xx, yy)) / 10, 0, 1)[..., None]
        full[part(x, y)] += (old[part(x + dx, y + dy)] - full[part(x, y)]) * f


def places(name, only=()):
    """City and ruin painted large from the game's own pixels, and put into the finished map."""
    import scipy.ndimage as nd
    global NEG
    load()
    NEG = enc(NEGATIVE.replace('buildings, houses, roofs, village, bricks, orange, pink, ', ''))
    full = np.asarray(Image.open(WORK + name + '.png').convert('RGB')).astype(float)
    nopaths(full)
    src, plan, layout = (Image.open(WORK + q + '.png').convert('RGB') for q in ('src', name, 'guide'))
    rock, keep = (Image.open(WORK + q + '.png').convert('L') for q in ('rock', 'keep'))
    for n, ((x, y), size, denoise, text) in PLACES.items():
        box = (x - size // 2, y - size // 2, x + size // 2, y + size // 2)
        if only and n not in only:
            continue
        img = nd.gaussian_filter(np.asarray(src.crop(box).resize((1024, 1024), Image.BICUBIC)).astype(float), (3.5, 3.5, 0))
        crop = lambda q: np.asarray(q.crop([2 * v for v in box]).resize((1024, 1024), Image.BICUBIC)).astype(float)
        m = np.ones((1024, 1024, 1)) if n == 'city' else nd.maximum_filter(crop(rock), 9)[..., None] / 255
        g = crop(plan)
        k = crop(keep)[..., None] / 255  # roads and streams as in the layout
        img = np.ascontiguousarray((g + (img - g) * m * (1 - k)).clip(0, 255).astype(np.uint8))
        o = lock(run(img, text, denoise, .7, 6, .15), img, .7)
        Image.fromarray(np.hstack([img, o.astype(np.uint8)])).resize((1024, 512), Image.LANCZOS).save(WORK + 'pl_' + n + '.png')
        Image.fromarray(o.astype(np.uint8)).save(WORK + n + '.png')
        small = np.asarray(Image.fromarray(o.astype(np.uint8)).resize((size * 2, size * 2), Image.LANCZOS)).astype(float)
        q = (np.arange(size * 2) + .5) / size - 1
        f = np.clip((1 - np.sqrt(q[None] ** 2 + q[:, None] ** 2)) / .3, 0, 1)[..., None]
        part = full[box[1] * 2:box[3] * 2, box[0] * 2:box[2] * 2]
        part += (small - part) * f
    # the thin brooks are lost each time: from the layout
    g = np.asarray(layout).astype(float)
    blue = nd.gaussian_filter(((g[..., 2] > g[..., 0] * 1.3) & (np.asarray(keep) > 90)).astype(float), 1)[..., None]
    full += (g - full) * blue * .75
    Image.fromarray(full.clip(0, 255).astype(np.uint8)).save(WORK + name + '_full.png')


def rocks(name, at=None):
    """Every rock once more from close by, from the game's own pixels, so that each keeps its bands and boulders."""
    import scipy.ndimage as nd
    load()
    full = np.asarray(Image.open(WORK + name + '.png').convert('RGB')).astype(float)
    src = Image.open(WORK + 'src.png').convert('RGB')
    rock, keep = (np.asarray(Image.open(WORK + q + '.png').convert('L')).astype(float) / 255 for q in ('rock', 'keep'))
    rock = rock * (1 - keep)
    size, step = 256, 200  # map pixels
    total, weight = np.zeros(full.shape), np.zeros(rock.shape + (1,))
    q = np.clip((np.minimum(np.arange(512), np.arange(512)[::-1]) + 1) / 100, 0, 1)
    f = (q[:, None] * q[None])[..., None]
    starts = lambda n: [round(i * (n - size) / m) for m in [-(-(n - size) // step)] for i in range(m + 1)]
    places_ = [at] if at else [(x, y) for y in starts(1600) for x in starts(2304)]
    for x, y in places_:
        part = np.s_[2 * y:2 * (y + size), 2 * x:2 * (x + size)]
        m = np.clip(nd.gaussian_filter(rock[part], 3) * 1.3 - .15, 0, 1)
        if m.mean() < .06:
            continue
        big = lambda a: np.asarray(Image.fromarray(a.clip(0, 255).astype(np.uint8)).resize((1024, 1024), Image.BICUBIC)).astype(float)
        img = np.asarray(src.crop((x, y, x + size, y + size)).resize((1024, 1024), Image.BICUBIC)).astype(float)
        img = nd.gaussian_filter(img, (2.4, 2.4, 0))
        g = big(full[part])
        img = g + (img - g) * big(m * 255)[..., None] / 255
        img = np.ascontiguousarray(img.clip(0, 255).astype(np.uint8))
        o = lock(run(img, 'layered banded boulders and rock ridges seen from above, grey, tan and white stone with dark crevices, dark green palm trees between, blue sea',
                     .36, .8, 6, .1), img, .8)
        total[part] += np.asarray(Image.fromarray(o.astype(np.uint8)).resize((512, 512), Image.LANCZOS)).astype(float) * f
        weight[part] += f
        print(x, y, flush=True)
    m = np.clip(nd.gaussian_filter(rock, 2) * 1.4 - .2, 0, 1)[..., None] * np.clip(weight, 0, 1)
    out = full + (total / np.maximum(weight, 1e-3) - full) * m
    Image.fromarray(out.clip(0, 255).astype(np.uint8)).save(WORK + name + 'r.png')


def words(part, x, y):
    if (part[..., 2] > part[..., 0] * 1.25).mean() > .97:
        return SEA
    return LAND


def paint(name, denoise=.52, edge=.6, seed=6, look=.45, at=None, source='guide'):
    full = np.asarray(Image.open(WORK + source + '.png').convert('RGB'))
    rock = np.asarray(Image.open(WORK + 'rock.png').convert('L')).astype(float)[..., None] / 255
    load()
    h, w = full.shape[:2]

    def one(x, y):
        t = np.ascontiguousarray(full[y:y + TILE, x:x + TILE])
        text = words(t, x, y)
        return tile(t, rock[y:y + TILE, x:x + TILE], text) if source == 'guide' else lock(run(t, text, denoise, edge, seed, look), t)

    if at:
        Image.fromarray(one(*at).astype(np.uint8)).save(WORK + name + '.png')
        return
    starts = lambda size: [round(i * (size - TILE) / n) for n in [-(-(size - TILE) // STEP)] for i in range(n + 1)]
    total, weight = np.zeros(full.shape), np.zeros((h, w, 1))
    ramp = np.clip((np.minimum(np.arange(TILE), np.arange(TILE)[::-1]) - 24) / 200, .0005, 1)
    f = (ramp[:, None] * ramp[None])[..., None]
    for y in starts(h):
        for x in starts(w):
            total[y:y + TILE, x:x + TILE] += one(x, y) * f
            weight[y:y + TILE, x:x + TILE] += f
            print(x, y, flush=True)
    Image.fromarray((total / weight + .5).clip(0, 255).astype(np.uint8)).save(WORK + name + '.png')


if __name__ == '__main__':
    what = sys.argv[1]
    if what == 'guide':
        guide()
    elif what == 'paint':
        v = sys.argv[3:]
        paint(sys.argv[2], *([float(v[0]), float(v[1]), int(v[2]), float(v[3])] if len(v) > 3 else []),
              at=(int(v[4]), int(v[5])) if len(v) > 5 else None)
    elif what == 'again':  # NAME -> NAME_in.png -> NAME2.png
        again(sys.argv[2])
        paint(sys.argv[2] + '2', .2, .7, 1, .2, source=sys.argv[2] + '_in')
    elif what == 'rocks':  # NAME -> NAMEr.png
        rocks(sys.argv[2], tuple(map(int, sys.argv[3:5])) if len(sys.argv) > 4 else None)
    elif what == 'places':
        places(sys.argv[2], sys.argv[3:])
    elif what == 'save':
        Image.open(WORK + sys.argv[2] + '.png').convert('RGB').save(HERE + '/art/map.jpg', quality=94, subsampling=0)
