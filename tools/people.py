"""The people who return from the older games, painted like the hero (style G, see CLAUDE.md).

  python tools/people.py list                        who they are and how many frames the game shows of each
  python tools/people.py sheets [name ..]            their sprites, enlarged softly -> build/people/<sheet>_in.png
  <fooocus python> -s tools/people.py heads [name ..]  one large head for each direction -> build/people/head_<name>_<way>.png
  python tools/people.py keep name way               that one is used from now on -> tools/heads/<face>.png
  <fooocus python> -s tools/people.py paint [name ..]  painted in the ways of WAYS -> build/people/<sheet>_<way>.png
  python tools/people.py cut [name ..]               the best way of every frame (BEST) -> art/hero/<game>-<view>-<loop>-<cel>.png
  python tools/people.py show out.png height name .. sprite and finished picture, one above the other

A frame is what a line of src/sprites.txt can show: mirrored loops count once. The painter makes pistols of daggers, so what is loose is taken out of the sprite before (bare) and put back into the finished picture (cut).
"""
import json
import os
import re
import struct
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))).replace('\\', '/')
WORK = ROOT + '/build/people/'
GREEN = (108, 132, 96)
GAMES = {1: r'D:\Games\Quest for Glory (VGA)', 2: r'D:\Games\Quest for glory 2', 3: r'D:\Games\Quest for Glory 3',
         4: r'D:\Games\Quest for Glory 4'}
RUNS = {(189, 0): (3882, 6), (189, 1): (3888, 8), (189, 2): (3896, 6), (203, 0): (4582, 5)}  # QFG2, as in src/qfg4.cpp

STYLE = ('gouache painting, 1990s adventure game character sheet, full body, several poses of the same %s, plain olive green '
         'background, simple soft shading, broad loose brush strokes, painterly')
NEG = 'blurry, pixelated, pixel art, mosaic, photo, 3d render, text, watermark, scenery, extra limbs, deformed face, frame, border'
PEOPLE = {  # model: name, what is to be seen, what must not be
    55: ('rakeesh', 'liontaur, a lion centaur with the upper body of a lion man on the four legged body of a lion, golden fur, long '
         'brown mane, calm noble lion face, open eyes, closed mouth, blue headband, green belt, purple pouch',
         'horse, human face, two legs, weapon, sword, bra, straps, roaring, teeth, closed eyes'),
    62: ('erasmus', 'old wizard, long purple robe, purple sleeves, tall pointed purple hat, long grey white beard, red mug',
         'young, stars, belt, trousers, open coat'),
    58: ('toro', 'minotaur, brown bull head with cream horns, blue eyes, brown fur, muscular, blue loincloth '
         'with a red pattern, golden bracelet, tail', 'human face, armour, necklace, chain, sling, bandage'),
    31: ('bruno', 'thief, stern man with short black hair and short black beard, sleeveless brown leather armour, bare arms, long dark '
         'grey cape, grey trousers, brown boots', 'hat, helmet, sleeves, hood, weapon, gun, wristband, bracer, gloves'),
    47: ('ugarte', 'small shifty man, white turban, black hair, loose blue violet coat, pink scarf, black trousers, sandals',
         'beard, boots, bow tie, three hands'),
    49: ('nawar', 'mature adult woman of forty, realistic proportions, strong dignified face behind a sheer violet veil over nose and '
         'mouth, long black hair, golden headband, blue bodice, wide blue harem trousers, barefoot',
         'girl, child, young, cartoon, big eyes, doll, man, beard, shoes'),
    53: ('salim', 'friendly hippie man, brown beard and long brown hair, purple headband, round blue glasses, purple jacket with yellow '
         'flowers, red shirt, blue jeans, sandals', 'boots, tie'),
    34: ('katrina', 'graceful grown woman, natural proportions, slim serious calm face, dark eyes, big bushy wavy reddish dark brown hair with '
         'a fringe, bare neck, bare shoulders, white ruffled neckline, purple corset with white lacing down the front and red trim, long loose '
         'red sleeves, long loose full opaque plain purple skirt, walking, bare feet flat on the ground, one foot lifted behind',
         'photorealistic, fine detail, airbrush, pin-up, angry, smile, shoulder straps, trousers, choker, necklace, stripes, high heels, shoes, '
         'hood, hat, girl, child, doll, man'),
}
OTHER = {
    (2, 203, 0): ('mature adult woman of forty, realistic proportions, dignified face, sheer lilac veil round her chin, long black hair, golden '
                  'headband, plain blue cropped bodice, bare arms with a thin gold bracelet, one hand raised to her chin, bare midriff, wide '
                  'blue harem trousers, barefoot', 'girl, child, young, cartoon, doll, man, beard, shoes, nude, shawl, yellow cloth, sleeves, scarf'),
    (3, 190, 4): ('liontaur seen from behind, back view, the back of his head is all long flowing brown mane, no face to be seen, broad bare golden '
                  'back and arms, on the four legged body of a lion walking away, green belt, blue band on the paw, green band on the tail',
                  'face, eyes, muzzle, nose, looking back, looking at viewer, profile, horse, human, sword, weapon'),
    (1, 31, 1): ('old wizard sitting, seen from the side, big purple robe, tall pointed purple hat, long white beard, drinking from a red '
                 'clay mug with a handle which he holds in his hand', 'young, stars, belt, trousers, pipe, pointing, two mugs, spoon'),
    # loops that need words of their own
    (1, 30, 8): ('old wizard, long purple robe, purple sleeves, tall pointed purple hat, long grey white beard, empty hands, clapping and '
                 'gesturing', 'young, stars, belt, trousers, open coat, cup, mug, glass, pipe, wand, book, holding'),
    (1, 65, 4): ('thief leaning back against a wall, standing on one leg, the other knee bent and raised, his foot against the wall '
               'behind him, stern man with short black hair and short black beard, sleeveless brown leather armour, bare arms, dark '
               'grey cape hanging down, grey trousers, brown boots',
               'smoke, dust, tail, fur, bag, hat, helmet, sleeves, hood, weapon, gun, wristband, bracer, gloves'),
    (2, 189, 0): ('small shifty man, front view, clear bright eyes under thick black eyebrows, white turban, black hair, loose blue violet '
                'coat with turquoise trim, pink scarf with a yellow stripe, black trousers, sandals',
                'sunglasses, glasses, black eye sockets, beard, boots, bow tie, three hands'),
}
# One large head for all frames of a direction: the frame it is measured in, how many of its pixels the large picture is wide,
# and the parts (from row, to row, from column, to column) of the sprite that it covers
FACES = {
    'erasmus_front': ((1, 30, 8, 0), 17, [(-2, 13.5, 4.3, 13.7)]),
    'erasmus_side': ((1, 31, 1, 0), 17, [(-2, 13.5, 3.5, 15)]),
    'bruno_side': ((1, 65, 0, 1), 17, [(-2, 9.6, 20, 31)]),
    'bruno_front': ((1, 65, 2, 1), 17, [(-2, 9.3, 14, 23)]),
    'bruno_turned': ((1, 65, 4, 0), 17, [(-2, 9.3, 3, 13), (-2, 6, 3, 13.01), (-2, 6, 12, 15.5)]),
    'ugarte_front': ((2, 189, 0, 1), 17, [(-2, 8.6, 2, 16), (8, 11.6, 5.6, 11.6)]),
    'ugarte_side': ((2, 189, 1, 3), 17, [(-2, 9, 4, 18), (8.5, 11, 4, 9.6)]),
    'nawar': ((2, 203, 0, 1), 17, [(-2, 10.5, 1, 14)]),
    'salim': ((3, 292, 3, 7), 17, [(-2, 9.8, 5, 14.6)]),
    'rakeesh_side': ((3, 190, 0, 0), 22, [(-2, 15, 53, 77)]),
    'rakeesh_front': ((3, 190, 2, 0), 22, [(-2, -1.9, 54, 76), (-2, 15, 56, 76)]),
    'toro': ((1, 139, 1, 1), 21, [(1, 21, 2, 17)]),
}
LOOPS = {(1, 30, 8): 'erasmus_front', (1, 31, 1): 'erasmus_side', (1, 65, 0): 'bruno_side', (1, 65, 2): 'bruno_front',
         (1, 65, 4): 'bruno_turned', (1, 65, 5): 'bruno_turned', (2, 189, 0): 'ugarte_front', (2, 189, 1): 'ugarte_side',
         (2, 203, 0): 'nawar', (3, 292, 3): 'salim', (3, 190, 0): 'rakeesh_side', (3, 190, 2): 'rakeesh_front', (1, 139, 1): 'toro'}
PORTRAIT = ('gouache painting, 1990s Sierra adventure game VGA portrait, %s, plain olive green background, simple soft shading, visible '
            'brush strokes, painterly')
HEAD = {  # what the large heads show, what they must not
    'erasmus': ('the same jolly old wizard from the front and in profile, kind wrinkled face, big nose, bushy white eyebrows, long white '
                'moustache and long flowing white grey beard, tall pointed plain purple wizard hat, purple robe', 'stars, moon, young, glasses, cup'),
    'bruno': ('the same stern thief in profile, from the front and turned a little, lean hard face, short black hair combed forward, short '
              'black beard and moustache, brown eyes, dark grey collar, brown leather', 'smile, long hair, hat, hood, helmet, earring'),
    'ugarte': ('the same small shifty man from the front and in profile, long nose, heavy eyelids, thick black eyebrows, brown eyes, clean '
               'shaven, black hair under a white wound turban, violet coat, pink scarf', 'beard, moustache, sunglasses, black eye sockets, angry, child'),
    'nawar': ('dignified beautiful mature woman of forty, turned a little, dark almond eyes, a sheer lilac veil hanging over her nose, mouth and chin, '
              'long black hair, thin golden headband with a small green jewel, bare shoulders, blue top',
              'girl, child, young, doll, big eyes, crown, beard, smile, teeth, hand over mouth, medical mask'),
    'salim': ('friendly hippie man, small round glasses with light blue lenses, long brown hair, full brown beard, plain purple headband, purple '
              'jacket, red shirt', 'hat, tie, angry, young, blindfold, mask, sunglasses'),
    'rakeesh': ('the same noble old lion man in profile and from the front, wise calm lion face, long flowing light brown mane, golden fur, '
                'blue headband', 'human face, roaring, teeth, open mouth, crown, armour'),
    'toro': ('minotaur in profile, brown bull head with cream horns, calm blue eye, brown fur, strong neck', 'human face, nose ring, armour, chain'),
}
WAYS = {'a': (6, .42), 'b': (1, .42), 'c': (5, .42)}  # seed, denoise
HEADWAYS = {'a': (6, .42), 'b': (1, .46), 'c': (5, .5), 'd': (3, .56)}
BEST = {'katrina': 'b', 'katrina4': 'a', (4, 292, 0, 6): 'a', (4, 602, 0, 0): 'c',
        'rakeesh': 'a', 'erasmus': 'a', 'erasmus1': 'c', 'erasmus2': 'c', 'toro': 'b', 'salim': 'a', 'nawar': 'a',
        'bruno': 'b', 'bruno10': 'c', 'bruno11': 'c', 'bruno12': 'c', 'bruno13': 'c', 'bruno14': 'c', 'bruno15': 'c', 'bruno16': 'a',
        'ugarte': 'b', 'ugarte3': 'c', 'ugarte4': 'c', 'ugarte5': 'c'}  # frame: way, where it is not the sheet's; sheet: way

# Bruno's daggers, in sprite pixels: from the pommel, or from the guard if his hand is round the hilt, to the point.
DAGGERS = {(4, 0): ('guard', 13, 28, 17, 32), (4, 1): ('guard', 18.4, 18.5, 26, 18.5), (4, 2): ('all', 17, 8, 24, 1),
           (4, 3): ('all', 23.7, 7.2, 17, 0), (4, 4): ('all', 24, 0, 17, 7), (4, 5): ('all', 17, 2, 24, 9),
           (4, 6): ('all', 16, 11, 23, 5), (4, 7): ('guard', 15, 27, 19, 31), (5, 0): ('guard', 16, 28, 20.3, 32.3),
           (5, 1): ('guard', 26.6, 14.2, 32, 8.8), (5, 3): ('guard', 40.4, 15, 47.6, 15)}
# Rakeesh's sword by loop: pommel, guard, end of the scabbard (none: behind the mane), and the box it is taken out of
SWORD = {0: ((51, 9), (56.6, 15.6), None, (48, 7, 56, 16)), 2: ((53.4, 10.6), (57.4, 16.6), None, (51, 10, 56, 17)),
         4: ((78.6, 9.4), (73, 15), (52.4, 29.6), None)}


def frames():
    """name -> [(game, view, loop, cel)] in the order of sprites.txt"""
    out = {p[0]: [] for p in PEOPLE.values()}
    for line in open(ROOT + '/src/sprites.txt', encoding='utf-8'):
        m = re.match(r'(\d+)\s+(\S+)\s+(?:(\d):)?(\d+)\s+([\dm,/]+)(.*)', line.split('#')[0].strip())
        if not m or int(m[1]) not in PEOPLE:
            continue
        game, number = int(m[3] or 4), int(m[4])
        span = re.search(r'cels=(\d+)-(\d+)', m[6])
        for entry in dict.fromkeys(n.strip('m') for n in m[5].split(',')):
            number, loop = (int(n) for n in entry.split('/')) if '/' in entry else (int(m[4]), int(entry))
            loop, count = source(game, number, loop)
            for c in range(count):
                f = (game, number, loop, c)
                if (not span or int(span[1]) <= c <= int(span[2])) and f not in out[PEOPLE[int(m[1])][0]]:
                    out[PEOPLE[int(m[1])][0]].append(f)
    return out


_games, _views = {}, {}


def sci_view(game, number):
    sys.path.insert(0, ROOT + '/tools')
    import sci
    if game not in _games:
        g = sci.Game(GAMES[game])
        _games[game] = g, sci.palette(g.read(sci.PALETTE, 999))
    if (game, number) not in _views:
        g, base = _games[game]
        d = g.read(sci.VIEW, number)
        po, loops = sci.view(d, g.sci32)
        head = struct.unpack_from('<H', d, 0)[0] + 2
        first = [d[head + d[12] * i] for i in range(d[2])]
        _views[game, number] = sci.palette(d[po:], base) if po else base, loops, first
    return _views[game, number]


def source(game, number, loop):
    """The loop that this one mirrors, or itself, and its number of cels."""
    if game == 2:
        return loop, RUNS[number, loop][1]
    _, loops, first = sci_view(game, number)
    return (loop if first[loop] == 0xFF else first[loop]), len(loops[loop][1])


_ags = {}


def ags(number):
    from PIL import Image
    import numpy as np
    if not _ags:
        wanted = {first + i for first, n in RUNS.values() for i in range(n)}
        with open(GAMES[2] + '/Qfg2vga.001', 'rb') as f:
            f.seek(22)
            f.read(7)
            for i in range(max(wanted) + 1):
                depth = struct.unpack('<H', f.read(2))[0]
                if not depth:
                    continue
                w, h, size = struct.unpack('<HHI', f.read(8))
                if i not in wanted:
                    f.seek(size, 1)
                    continue
                d, p, px = f.read(size), 0, []
                while p < size:
                    c = struct.unpack_from('b', d, p)[0]
                    p += 1
                    c = 0 if c == -128 else c
                    if c < 0:
                        px += [d[p:p + depth]] * (1 - c)
                        p += depth
                    else:
                        px += [d[p + depth * k:p + depth * k + depth] for k in range(c + 1)]
                        p += depth * (c + 1)
                a = np.zeros((h * w, 4), np.uint8)
                for k, v in enumerate(px):
                    if depth == 2:
                        v = v[0] | v[1] << 8
                        rgb = ((v >> 11) * 255 // 31, (v >> 5 & 63) * 255 // 63, (v & 31) * 255 // 31)
                    else:
                        rgb = v[2], v[1], v[0]
                    clear = rgb[0] > 247 and rgb[1] < 8 and rgb[2] > 247
                    a[k] = (0, 0, 0, 0) if clear else (*rgb, 255)
                _ags[i] = Image.fromarray(a.reshape(h, w, 4))
    return _ags[number]


def cel(f):
    from PIL import Image
    game, number, loop, c = f
    if game == 2:
        return ags(RUNS[number, loop][0] + c)
    pal, loops, _ = sci_view(game, number)
    w, h, _, _, skip, px = loops[loop][1][c]
    im = Image.new('RGBA', (w, h))
    shadow = lambda c: game == 4 and c[0] < 40 and c[1] > 200 and 150 < c[2] < 230  # QFG4's, which the game leaves out too
    im.putdata([(*pal[v], 0 if v == skip or shadow(pal[v]) else 255) for v in px])
    return im


def blade(rgb):
    r, g, b = (rgb[..., i].astype(int) for i in range(3))
    return ((b > r + 25) & (g > r + 25)) | ((r > 170) & (abs(r - b) < 14) & (abs(r - g) < 14))


def bare(f):
    """The sprite without what is loose."""
    import numpy as np
    from scipy import ndimage as nd
    a = np.array(cel(f))
    solid = a[..., 3] > 0
    y, x = np.mgrid[:a.shape[0], :a.shape[1]]
    away = np.zeros_like(solid)   # to be cleared
    under = np.zeros_like(solid)  # to be filled from beside it
    if f[:2] == (1, 65) and f[2:] in DAGGERS:
        kind, x0, y0, x1, y1 = DAGGERS[f[2:]]
        near = (x + .5 > min(x0, x1) - 3) & (x + .5 < max(x0, x1) + 2) & (y + .5 > min(y0, y1) - 3) & (y + .5 < max(y0, y1) + 3)
        if kind == 'all':
            part, _ = nd.label(solid, np.ones((3, 3)))
            sizes = np.bincount(part.ravel())
            sizes[0] = 0
            away = solid & (part != sizes.argmax())
            if f[3] == 6:  # it touches his hand
                away |= near & solid & (y < 10) & (x > 15)
        else:
            m = near & solid & blade(a[..., :3])
            if f[2:] in ((4, 0), (4, 7), (5, 0)):
                under = m
            else:
                away = m | (near & solid & (x + .5 > x0 - 1) & (a[..., 0] < 215) & (a[..., 0] > a[..., 2] + 40) & (a[..., 1] > 55))
    if f[:2] == (3, 190):
        box = SWORD[f[2]][3]
        if box:
            away = solid & (x >= box[0]) & (x < box[2]) & (y >= box[1]) & (y < box[3])
            away &= ~((a[..., 0] > 100) & (a[..., 2] > 70) & (a[..., 2] < 140))  # not the mane
        else:
            away = solid & (x > 74) & (y < 20)
            (x0, y0), (x1, y1) = SWORD[4][1:3]
            t = ((x + .5 - x0) * (x1 - x0) + (y + .5 - y0) * (y1 - y0)) / ((x1 - x0) ** 2 + (y1 - y0) ** 2)
            off = np.hypot(x + .5 - x0 - t * (x1 - x0), y + .5 - y0 - t * (y1 - y0))
            under = solid & ~away & (off < 1.5) & (t > -.1) & (t < 1.1)
    if f[:2] == (3, 190):  # crumbs of the hilt
        part, _ = nd.label(solid & ~away, np.ones((3, 3)))
        sizes = np.bincount(part.ravel())
        away |= (part > 0) & (sizes[part] < 12)
    if f[0] == 4:  # stray specks of blue
        under = solid & (a[..., 2] > 150) & (a[..., 0] < 110)
    if f[:2] == (4, 602):  # a hole in the frill
        hole = nd.binary_fill_holes(solid) & ~solid & (y < 14)
        a[hole] = (232, 226, 222, 255)
        solid |= hole
    if f[:2] == (4, 602):  # two dark pixels at her throat, which get painted as a choker
        for row in range(7, 12):
            i = solid[row].nonzero()[0]
            if a[row, i[-1], 0] < 100 and a[row, i[-2], 0] < 100 and a[row, i[-3], 0] > 150:
                a[row, i[-2:], :3] = (206, 160, 124)
    if f[:2] == (4, 292):  # Katrina from the front, only drawn with her hood: bare shoulders under it, see drawn() for the head
        c = a[..., :3].astype(int)
        teal = solid & (c[..., 1] > c[..., 0] + 25) & (c[..., 2] > c[..., 0] + 25) & (y < 20)
        away = teal & (y < 9) | solid & (y < 9)
        a[..., :3][teal & (y >= 9)] = (236, 196, 164)
        a[..., :3][teal & (y == 13)] = (244, 240, 240)
        a[..., :3][teal & (y > 13)] = (136, 80, 130)
        if f[3] < 3:  # the sleeve reaches up to the frill
            left = (1, 2, 5)[f[3]]
            sleeve = (y > 13) & (y < 19) & (x >= left) & (x < left + 3)
            a[sleeve] = (196, 0, 0, 255)
            solid |= sleeve
    a[away] = 0
    solid &= ~away
    if under.any():
        i = nd.distance_transform_edt(~(solid & ~under), return_distances=False, return_indices=True)
        a[under] = a[i[0], i[1]][under]
    if f[:2] == (1, 65):  # QFG1 shades skin with pure red, which gets painted as a red collar
        c = a[..., :3].astype(float)
        red = solid & (c[..., 0] > 90) & (c[..., 1] < c[..., 0] * .56) & (c[..., 2] < c[..., 0] * .5)
        c[red] = c[red][:, :1] * (.94, .56, .42)
        orange = solid & (c[..., 0] > 200) & (c[..., 2] < 90)
        c[orange] = (222, 146, 106)
        pink = solid & (c[..., 0] > 215) & (c[..., 1] < 150) & ~orange & ~red
        c[pink] = (232, 160, 124)
        if f[2] == 4 or f[2:] == (5, 4):  # the belt beside his hand gets painted as a black glove: more hand
            part = (x < 12) & (x > 7) if f[2] == 4 else (x < 28) & (x > 23)
            top = 20 if f[2] == 4 else 19
            hand = solid & part & (y >= top) & (y < top + 3) & (c.max(2) < 130)
            c[hand] = (222, 146, 106)
            c[hand & (y == top + 2)] = (190, 112, 84)
        a[..., :3] = c
    if f[0] == 2 and f[1] == 203:  # the veil is a pattern of single pixels
        c = a[..., :3].astype(float)
        lilac = solid & (c[..., 2] > c[..., 1] + 40) & (c[..., 0] > 110)
        veil = nd.binary_closing(lilac, np.ones((3, 3))) & solid & (y > 4) & (y < 15)
        w = nd.uniform_filter(solid.astype(float), 3)
        soft = np.dstack([nd.uniform_filter(c[..., i] * solid, 3) / np.maximum(w, .01) for i in range(3)])
        a[..., :3][veil] = soft[veil]
    return a


def soft(a, k):
    """Enlarged: k pixels to one of the sprite, 1.2 times that in height; the colours do not mix with nothing."""
    from PIL import Image
    im = Image.fromarray(a).convert('RGBa')
    return im.resize((round(a.shape[1] * k), round(a.shape[0] * k * 1.2)), Image.BICUBIC).convert('RGBA')


def detail(a, m):
    """How much fine detail there is: deviation of the brightness from its 2-pixel blur. The hero's face has 4.6 to 5.1."""
    from scipy import ndimage as nd
    g = a[..., :3].mean(2)
    return ((g - nd.gaussian_filter(g, 2))[m] ** 2).mean() ** .5


def calm(a, m, k):
    """A large head as plain as the hero's: flat strokes (Kuwahara filter: each pixel takes the mean of the quietest of the four squares
    round it) keep hair, beard and outline, and of what lies in them - lashes, wrinkles, shine - only as much is put back as brings
    the detail to DETAIL at 8.4 pixels to one of the sprite's, but at least LEAST of it. A blur instead took the eyes away."""
    from scipy import ndimage as nd
    import numpy as np
    blur = lambda q, s: np.dstack([nd.gaussian_filter(q[..., i], s) for i in range(3)])
    r = max(2, round(STROKE * k))
    g, best, flat = a.mean(2), None, a
    for sy in (-1, 1):
        for sx in (-1, 1):
            box = lambda q: nd.shift(nd.uniform_filter(q, r + 1), (sy * r / 2, sx * r / 2), order=1, mode='nearest')
            spread = box(g * g) - box(g) ** 2
            c = np.dstack([box(a[..., i]) for i in range(3)])
            flat = c if best is None else np.where((spread < best)[..., None], c, flat)
            best = spread if best is None else np.minimum(best, spread)
    flat, a = blur(flat, .16 * k), blur(a, .1 * k)
    low, high = LEAST, 1
    for _ in range(7):
        s = (low + high) / 2
        low, high = (low, s) if detail(flat + (a - flat) * s, m) > DETAIL else (s, high)
    return flat + (a - flat) * low


STROKE, DETAIL, LEAST = .6, 5.0, .42


def bust(f, k, last=False):
    """Katrina's head and bodice, the same in every frame: colours times alpha, or nothing for others. It is laid on
    before painting and once more afterwards (last), then as soft as the hero.
    tools/katrina/katrina_front.png and katrina_side.png, 33.6 by 40.32 pixels to one of the sprite's, start at column FACE."""
    from PIL import Image
    from scipy import ndimage as nd
    import numpy as np
    if f[:2] not in ((4, 292), (4, 602)):
        return None
    front, (w, h) = f[1] == 292, cel(f).size
    im = Image.open('tools/katrina/katrina_%s.png' % ('front' if front else 'side')).convert('RGB')
    s = k / 33.6
    a = np.asarray(im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)).astype(float)
    if front:  # her hair as brown as it is from the side
        dark = nd.gaussian_filter(np.clip((105 - a.max(2)) / 45, 0, 1), .1 * k)[..., None]
        a = a + dark * (a * .25 + (16, 6, 4))
    whole = (np.abs(a - GREEN).max(2) > 30).astype(float)
    if last:
        a = calm(a, nd.binary_erosion(whole > 0, iterations=4) & (np.mgrid[:a.shape[0], :a.shape[1]][0] < 9 * k * 1.2), k)
    y, x = np.mgrid[:a.shape[0], :a.shape[1]]
    y, x = (y + .5) / k / 1.2, (x + .5) / k  # in sprite pixels
    m = nd.gaussian_filter(whole, .12 * k) > .55
    m = nd.gaussian_filter(nd.binary_erosion(m, iterations=max(1, round(.12 * k))).astype(float), .08 * k)
    if front:
        off = np.abs(x - FACE[0])
        wide = np.where(y < 14, np.interp(y, (8.8, 10.4), (8, 4.6)), 3.6)
        m = m * np.clip((wide - off) / (1.6 if last else 1) + .5, 0, 1) * np.clip(23.5 - y, 0, 1)
        left = HEADS[f[3]] - FACE[0]
    else:
        left = TURNED.get(f[2:], 0) - FACE[1]
        m = m * np.clip(((9.6 if last else 10.4) - y) / 1.2, 0, 1)
    out, x0 = np.zeros((round(h * k * 1.2), round(w * k), 4)), round(left * k)
    n, l, r = min(len(a), len(out)), max(0, x0), min(out.shape[1], x0 + a.shape[1])
    out[:n, l:r] = np.dstack([a * m[..., None], m * 255])[:n, l - x0:r - x0]
    return out


def drawn(f, k):
    """What gets painted: the sprite enlarged, and Katrina's bust, since QFG4 only has her hooded from the front."""
    from PIL import Image
    import numpy as np
    im = soft(bare(f), k)
    start = ROOT + '/tools/heads/start/%d-%d-%d-%d.png' % f
    if os.path.exists(start):  # an earlier painting, where the sprite itself is not clear enough
        s = Image.open(start).convert('RGBa')
        sx, sy = s.width / (cel(f).width + 2 * MARGIN), s.height / (cel(f).height + 2 * MARGIN)
        im = s.resize(im.size, Image.LANCZOS, (MARGIN * sx, MARGIN * sy, s.width - MARGIN * sx, s.height - MARGIN * sy)).convert('RGBA')
    top = face(f, k)
    if top is not None:
        mx, my, a = round(MARGIN * k), round(MARGIN * k * 1.2), np.asarray(im.convert('RGBa')).astype(float)
        h, w = a.shape[:2]
        head, zone = (np.pad(q, ((0, 2), (0, 2), (0, 0)))[my:my + h, mx:mx + w] for q in top)
        a = head + a * (1 - zone)
        im = Image.fromarray(a.clip(0, 255).round().astype('uint8'), 'RGBa').convert('RGBA')
    top = bust(f, k)
    if top is not None:
        a = np.asarray(im.convert('RGBa')).astype(float)
        if f[1] == 602:  # her old hair and face go
            a[:round(9 * k * 1.2)] = 0
        im = Image.fromarray(over(top, a).clip(0, 255).round().astype('uint8'), 'RGBa').convert('RGBA')
    return im


MARGIN = 3  # as in src/qfg4.h
FACE = (12.05, 5.5)  # Katrina's bust pictures: the middle of her head from the front, and where her sprite begins from the side
HEADS = 8, 8, 12, 14, 15, 14, 12  # the middle of her head in the frames of view 292
TURNED = {(0, 0): 2, (0, 1): -2, (0, 2): -3, (0, 3): 1, (0, 4): 1, (0, 5): -4, (0, 6): 1}  # her head in view 602, against the standing one


def sheets(names):
    """Up to a megapixel of plain green a sheet, a loop to each (loops of one frame go together)."""
    from PIL import Image
    import numpy as np
    os.makedirs(WORK, exist_ok=True)
    plan = json.load(open(WORK + 'plan.json')) if os.path.exists(WORK + 'plan.json') else {}
    for name, fs in frames().items():
        if names and name not in names:
            continue
        for old in [s for s in plan if s.rstrip('0123456789') == name]:
            del plan[old]
        loops = {}
        for f in sorted(fs):
            loops.setdefault(f[0] if name == 'katrina' else f[:3], []).append(f)
        few = 2 if name == 'bruno' else 3  # the cape is wide
        loops = {(i, j): part[j:j + few] for i, part in enumerate(loops.values()) for j in range(0, len(part), few)}
        for number, part in enumerate(loops.values(), 1):
            cels = [bare(f) for f in part]
            w = max(c.shape[1] for c in cels) + 2 * MARGIN
            h = max(c.shape[0] for c in cels) + 2 * MARGIN
            k = 8.4
            W = 1024 if h * k * 1.2 <= 640 else 896
            H = 640 if h * k * 1.2 <= 640 else 896
            cols = len(cels)
            if W / cols / w < k:
                k = W / cols / w
            rows = -(-len(cels) // cols)
            im, places = Image.new('RGB', (W, H), GREEN), []
            for i, c in enumerate(cels):
                big = drawn(part[i], k)
                x = round((i % cols + .5) * W / cols - big.width / 2)
                y = round((i // cols + 1) * H / rows - MARGIN * k * 1.2 - big.height)
                im.paste(big, (x, y), big)
                places.append((part[i], x, y, k))
            sheet = name + (str(number) if len(loops) > 1 else '')
            im.save(WORK + sheet + '_in.png')
            plan[sheet] = places
            print('%-9s %2d frames, enlarged %.1f' % (sheet, len(part), k))
    json.dump(plan, open(WORK + 'plan.json', 'w'))


def painter():
    """Fooocus as a function: paints over the picture a, holding its outlines by edge; its colours come back by keep."""
    fooocus = 'C:/development/fooocus/Fooocus_win64_2-5-0/Fooocus'
    sys.argv = sys.argv[:1]
    sys.path.insert(0, fooocus)
    os.chdir(fooocus)
    import numpy as np
    from PIL import Image, ImageFilter
    from modules import config
    config.update_files()
    from modules.patch import PatchSettings, patch_settings, patch_all
    patch_all()
    import modules.default_pipeline as P
    import modules.core as core
    import extras.preprocessors as pre
    patch_settings[os.getpid()] = PatchSettings(sharpness=2.0, adaptive_cfg=7.0)
    canny = fooocus + '/models/controlnet/control-lora-canny-rank128.safetensors'
    P.refresh_controlnets([canny])
    enc = lambda t: P.clip_encode(texts=[t], pool_top_k=1)

    def run(a, wanted, unwanted, ways, edge, wide, keep, out):
        blur = lambda x: np.asarray(Image.fromarray(x).filter(ImageFilter.GaussianBlur(wide))).astype(float)
        h, w = a.shape[:2]
        lines = core.numpy_to_pytorch(pre.canny_pyramid(a, 64, 128)[..., None].repeat(3, 2))
        p, n = core.apply_controlnet(enc(wanted), enc(unwanted), P.loaded_ControlNets[canny], lines, edge, 0, .6)
        for way, (seed, denoise) in ways.items():
            latent = core.encode_vae(vae=P.final_vae, pixels=core.numpy_to_pytorch(a))
            o = P.process_diffusion(positive_cond=p, negative_cond=n, steps=30, switch=30, width=w, height=h, image_seed=seed,
                                    callback=None, sampler_name='dpmpp_2m_sde_gpu', scheduler_name='karras', latent=latent,
                                    denoise=denoise, tiled=False, cfg_scale=5.0, disable_preview=True)[0]
            o = (o + (blur(a) - blur(o)) * keep).clip(0, 255).astype('uint8')  # the sprite's own colours again
            Image.fromarray(o).save(out % way)
            print('painted', os.path.basename(out % way), flush=True)
    return run


def paint(names):
    import numpy as np
    from PIL import Image
    run, looks = painter(), {p[0]: p[1:] for p in PEOPLE.values()}
    for sheet, places in json.load(open(WORK + 'plan.json')).items():
        name = sheet.rstrip('0123456789')
        if names and name not in names and sheet not in names:
            continue
        a = np.asarray(Image.open(WORK + sheet + '_in.png').convert('RGB'))
        look = OTHER.get(tuple(places[0][0][:3]), looks[name])
        run(a, STYLE % look[0], NEG + ', ' + look[1], WAYS, .55, 12, .7, WORK + sheet + '_%s.png')


def heads(names):
    """The large heads, all directions of somebody in one picture, from the frames in art/hero."""
    import numpy as np
    from PIL import Image
    pages = {}
    for name in HEAD:
        if names and name not in names:
            continue
        mine = [f for f in FACES if f.split('_')[0] == name]
        w, h = (576, 768) if len(mine) > 1 else (832, 1088)
        page = Image.new('RGB', (w * len(mine), h), GREEN)
        for i, face in enumerate(mine):
            f, wide, parts = FACES[face]
            done = Image.open(ROOT + '/art/hero/%d-%d-%d-%d.png' % f).convert('RGBA')
            size = cel(f).width + 2 * MARGIN
            under = Image.new('RGBA', done.size, (*GREEN, 255))
            under.alpha_composite(done)
            s = done.width / size
            x0, y0 = window(face)
            box = [(x0 + MARGIN) * s, (y0 + MARGIN) * s * 1.2]
            box += [box[0] + wide * s, box[1] + wide * s * h / w]
            under = Image.fromarray(np.pad(np.asarray(under.convert('RGB')), ((200, 200), (200, 200), (0, 0)),
                                           constant_values=0) + 0)
            a = np.asarray(under).copy()
            a[:200] = a[-200:] = a[:, :200] = a[:, -200:] = GREEN
            page.paste(Image.fromarray(a).transform((w, h), Image.EXTENT, [b + 200 for b in box], Image.BICUBIC), (i * w, 0))
        page.save(WORK + 'head_%s_in.png' % name)
        pages[name] = np.asarray(page)
    if 'only' in names:
        return
    run = painter()
    for name, a in pages.items():
        run(a, PORTRAIT % HEAD[name][0], NEG + ', photorealistic, crooked eyes, deformed face, ' + HEAD[name][1], HEADWAYS, .3, 24, .5,
            WORK + 'head_' + name + '_%s.png')


def keep(name, way):
    from PIL import Image
    os.makedirs(ROOT + '/tools/heads', exist_ok=True)
    mine = [f for f in FACES if f.split('_')[0] == name]
    page = Image.open(WORK + 'head_%s_%s.png' % (name, way)).convert('RGB')
    w = page.width // len(mine)
    for i, face in enumerate(mine):
        page.crop((i * w, 0, i * w + w, page.height)).save(ROOT + '/tools/heads/%s.png' % face)


def window(face):
    """The corner of its large picture, in pixels of the sprite."""
    _, wide, parts = FACES[face]
    parts = parts[:1] if face == 'bruno_turned' else parts
    return (min(p[2] for p in parts) + max(p[3] for p in parts)) / 2 - wide / 2, min(p[0] for p in parts) + .5


_shift = {}


def shift(f):
    """How far the head of a frame is from where it is in the frame that its large picture was made for."""
    import numpy as np
    if f not in _shift:
        ref, _, parts = FACES[LOOPS[f[:3]]]
        a, b = (np.pad(bare(q).astype(int), ((30, 30), (60, 60), (0, 0))) for q in (ref, f))
        y, x = np.mgrid[:a.shape[0], :a.shape[1]]
        m = np.zeros(a.shape[:2], bool)
        for y0, y1, x0, x1 in parts:
            m |= (y - 30 >= y0) & (y - 30 < y1 - 1) & (x - 60 >= x0) & (x - 60 < x1)
        y, x = m.nonzero()
        best = None
        for dy in range(-3, 4):
            for dx in range(-32, 33):
                Y, X = y + dy, x + dx
                ok = (Y >= 0) & (Y < b.shape[0]) & (X >= 0) & (X < b.shape[1])
                if not ok.all():
                    continue
                d = np.abs(b[Y, X] - a[y, x]).clip(0, 90).sum(1).mean()
                if best is None or d < best[0]:
                    best = d, dx, dy
        _shift[f] = best[1:]
    return _shift[f]


def face(f, k, last=False):
    """The large head as it goes on a frame, colours times alpha, and how much of what is there goes. None for others."""
    from PIL import Image
    from scipy import ndimage as nd
    import numpy as np
    name = LOOPS.get(f[:3])
    if not name or not os.path.exists(ROOT + '/tools/heads/%s.png' % name):
        return None
    ref, wide, parts = FACES[name]
    im = Image.open(ROOT + '/tools/heads/%s.png' % name).convert('RGB')
    big = np.asarray(im).astype(float)
    whole = nd.gaussian_filter(np.abs(big - GREEN).max(2), 1.5) > 26
    green = nd.gaussian_filter(big[..., 1] - np.maximum(big[..., 0], big[..., 2]), 1.5)
    whole = whole & ((green < -14) | (big.max(2) > 165) | (big.max(2) < 85)) if name[:5] in ('rakee', 'salim') else whole | (green < 10)  # brown hair, grey cloth
    whole = nd.binary_fill_holes(nd.binary_opening(whole, iterations=3))
    part, n = nd.label(whole)
    whole = part == np.bincount(part.ravel())[1:].argmax() + 1
    inner = nd.binary_erosion(whole, iterations=round(.45 * im.width / wide), border_value=1)  # the ground's green at the edge
    i = nd.distance_transform_edt(~inner, return_distances=False, return_indices=True)
    big = big[i[0], i[1]]
    deep = nd.binary_erosion(whole, iterations=round(1.1 * im.width / wide), border_value=1)  # and its glow further in
    big[..., 1] = np.where(deep, big[..., 1], np.minimum(big[..., 1], np.maximum(big[..., 0], big[..., 2])))
    size = round(wide * k), round(im.height / im.width * wide * k)
    a = np.asarray(Image.fromarray(big.astype('uint8')).resize(size, Image.LANCZOS)).astype(float)
    m = np.asarray(Image.fromarray(whole.astype('float32')).resize(size, Image.BOX)).astype(float)
    if last:
        (x0, y0), (y, x) = window(name), np.mgrid[:size[1], :size[0]]
        y, x = y / k / 1.2 + y0, x / k + x0
        seen = np.any([(y > q[0]) & (y < q[1]) & (x > q[2]) & (x < q[3]) for q in parts], 0)  # not his plain clothes further down
        a = calm(a, nd.binary_erosion(m > .99, iterations=4) & seen, k)
        m = nd.gaussian_filter(m, .06 * k)
    c = cel(f)
    h, w = round((c.height + 2 * MARGIN) * k * 1.2), round((c.width + 2 * MARGIN) * k)
    (x0, y0), (dx, dy) = window(name), shift(f)
    X, Y = round((x0 + dx + MARGIN) * k), round((y0 + dy + MARGIN) * k * 1.2)
    out = np.zeros((h, w, 4))
    t, l, b, r = max(0, Y), max(0, X), min(h, Y + size[1]), min(w, X + size[0])
    out[t:b, l:r] = np.dstack([a * m[..., None], m * 255])[t - Y:b - Y, l - X:r - X]
    y, x = np.mgrid[:h, :w]
    y, x = (y + .5) / k / 1.2 - MARGIN - dy, (x + .5) / k - MARGIN - dx
    zone = np.zeros((h, w))
    for y0, y1, x0, x1 in parts:
        zone = np.maximum(zone, np.clip((y1 - y) / 1.2, 0, 1) * np.clip((x - x0) / .4, 0, 1) * np.clip((x1 - x) / .4, 0, 1) * (y > y0 - 2))
    if f[0] == 1 and f != ref:  # a hand or a mug before the face stays
        p, q = np.zeros((2, 200, 260, 4), int)
        for page, g in ((p, ref), (q, f)):
            s = bare(g)
            page[8:8 + s.shape[0], 60:60 + s.shape[1]] = s
        p = np.roll(p, (dy, dx), (0, 1))
        differs = (np.abs(p - q).max(2) > 60)[8 - MARGIN:8 + c.height + MARGIN, 60 - MARGIN:60 + c.width + MARGIN]
        part, n = nd.label(differs, np.ones((3, 3)))
        differs &= np.bincount(part.ravel())[part] > 3
        differs = np.asarray(Image.fromarray(differs.astype('float32')).resize((w, h), Image.BICUBIC)).astype(float)
        zone = zone * (1 - np.clip(nd.gaussian_filter(differs, .3 * k) * 2.4, 0, 1))
    return out * zone[..., None], zone[..., None]


def lay(out, art, box, a, b, thick):
    """Lays the part of a picture between box = (x0, x1) along its middle row from a to b, drawn thicker than true to scale."""
    from PIL import Image
    import numpy as np
    (ax, ay), (bx, by) = a, b
    length, half = np.hypot(bx - ax, by - ay), art.shape[0] / 2
    s = (box[1] - box[0]) / length  # its pixels to one of ours
    y, x = np.mgrid[:out.shape[0], :out.shape[1]]
    ux, uy = (bx - ax) / length, (by - ay) / length
    along = box[0] + ((x - ax) * ux + (y - ay) * uy) * s
    across = half + ((y - ay) * ux - (x - ax) * uy) * s / thick
    ok = (along >= box[0]) & (along < box[1]) & (across >= 0) & (across < art.shape[0] - 1)
    small = Image.fromarray(art).convert('RGBa')
    small = np.asarray(small.resize((round(art.shape[1] / s), max(1, round(art.shape[0] / s))), Image.LANCZOS)).astype(float)
    i = np.clip(across / art.shape[0] * small.shape[0], 0, small.shape[0] - 1).astype(int)
    j = np.clip(along / art.shape[1] * small.shape[1], 0, small.shape[1] - 1).astype(int)
    over = np.where(ok[..., None], small[i, j], 0)  # colours multiplied by alpha
    return over


def over(top, under):
    return top + under * (1 - top[..., 3:] / 255)


NECK = {(4, 602, 0, 1): 14.41, (4, 602, 0, 5): 12.42}  # where her neck ends in front, in sprite pixels


def cut(names):
    """The finished pictures. They cover the sprite and MARGIN of its pixels all round."""
    from PIL import Image
    from scipy import ndimage as nd
    import numpy as np
    dagger = np.asarray(Image.open(ROOT + '/build/hero/g/arm_dagger.png').convert('RGBA'))
    done = 0
    for sheet, places in json.load(open(WORK + 'plan.json')).items():
        if names and sheet.rstrip('0123456789') not in names and sheet not in names:
            continue
        pages = {}
        for f, x, y, k in places:
            f = tuple(f)
            way = BEST.get(f, BEST.get(sheet, BEST.get(sheet.rstrip('0123456789'), 'a')))
            if way not in pages:
                pages[way] = np.asarray(Image.open(WORK + '%s_%s.png' % (sheet, way)).convert('RGB')).astype(float)
            page = pages[way]
            ky, big = k * 1.2, np.asarray(drawn(f, k)).astype(float)
            mx, my = round(MARGIN * k), round(MARGIN * ky)
            h, w = big.shape[0] + 2 * my, big.shape[1] + 2 * mx
            rows = np.clip(np.arange(h) + y - my, 0, page.shape[0] - 1)
            cols = np.clip(np.arange(w) + x - mx, 0, page.shape[1] - 1)
            c = page[rows][:, cols]
            solid = np.pad(big[..., 3] > 127, ((my, my), (mx, mx)))
            ball = lambda r: np.hypot(*np.mgrid[-r:r + 1, -r:r + 1]) <= r + .3
            near, core = nd.binary_dilation(solid, ball(round(1.5 * k))), nd.binary_erosion(solid, ball(round(.9 * k)))
            m = (np.abs(c - GREEN).max(2) > 34) & near | core
            m = nd.binary_opening(m, ball(1)) | core
            part, n = nd.label(m)
            m = np.isin(part, [i for i in np.unique(part[solid & m]) if i and (part == i).sum() > k * k * 6])
            holes, n = nd.label(~m)
            for i in range(1, n + 1):  # pinholes, but not the gap between arm and body
                if (holes == i).sum() < k * k * 1.5:
                    m |= holes == i
            if f[0] == 4:  # nothing of Katrina is green
                m &= nd.gaussian_filter(c[..., 1] - np.maximum(c[..., 0], c[..., 2]), 1.5) < 5
            m = nd.gaussian_filter(m.astype(float), 1.5) > .6
            inner = nd.binary_erosion(m, ball(round(.45 * k)))  # the edge has the ground's green in it
            i = nd.distance_transform_edt(~inner, return_distances=False, return_indices=True)
            c = np.where(inner[..., None], c, c[i[0], i[1]])
            alpha = nd.gaussian_filter(m.astype(float), .8)[..., None]
            out = np.dstack([c * alpha, alpha * 255])
            head = bust(f, k, True)
            if head is not None:  # the same face and lacing in every frame; nothing of the painted head may show round it
                gy, gx = np.mgrid[:h, :w]
                edge = 8.4 + np.clip((gx + .5) / k - MARGIN - NECK.get(f, 99), 0, 1.6) * 1.1  # no step before her neck
                gone = np.clip((edge - (gy + .5) / ky + MARGIN) / .5, 0, 1)
                out = out * (1 - gone)[..., None]
                out = over(np.pad(head, ((my, h - my - len(head)), (mx, w - mx - head.shape[1]), (0, 0))), out)
            head = face(f, k, True)
            if head is not None:
                head, zone = (np.pad(q, ((0, 9), (0, 9), (0, 0)), mode='edge')[:h, :w] for q in head)
                out = head + out * (1 - zone)
            at = lambda q: ((q[0] + MARGIN) * k, (q[1] + MARGIN) * ky)
            if f[:2] == (1, 65) and f[2:] in DAGGERS:
                kind, x0, y0, x1, y1 = DAGGERS[f[2:]]
                out = over(lay(out, dagger, (534 if kind == 'all' else 662, 932), at((x0, y0)), at((x1, y1)), 1.6), out)
            if f[:2] == (3, 190):
                pommel, guard, end, _ = SWORD[f[2]]
                hilt = lay(out, dagger, (534, 692), at(pommel), at(guard), 1.7)
                if end:
                    gy, gx = np.mgrid[:h, :w]
                    (ax, ay), (bx, by) = at(guard), at(end)
                    d2 = (bx - ax) ** 2 + (by - ay) ** 2
                    t = ((gx - ax) * (bx - ax) + (gy - ay) * (by - ay)) / d2
                    off = ((gy - ay) * (bx - ax) - (gx - ax) * (by - ay)) / d2 ** .5 / k
                    wide = 1.0 - .25 * np.clip(t, 0, 1)
                    s = np.clip((wide - np.abs(off)) * k * .8, 0, 1) * np.clip(t * 60, 0, 1) * np.clip((1 - t) * 60, 0, 1)
                    shade = 1.15 - .6 * np.abs(off / wide + .25)
                    tip = ((t > .93) | (t < .05))[..., None]
                    col = np.where(tip, (196, 150, 58), (112, 62, 38)) * shade[..., None]
                    out = over(np.dstack([col.clip(0, 255) * s[..., None], s * 255]), out)
                    out = over(hilt, out)
                else:
                    out = over(out, hilt)
            if f[:2] == (2, 203):  # her veil: thin cloth over the painted face, where the sprite has its lilac pixels
                s = np.asarray(cel(f)).astype(float)
                lilac = (s[..., 3] > 0) & (s[..., 2] > s[..., 1] + 30) & (s[..., 0] > 140)
                lilac[:6] = lilac[12:] = False
                lilac = nd.binary_closing(np.pad(lilac, MARGIN), np.ones((3, 3)))
                veil = np.asarray(Image.fromarray(lilac.astype('float32')).resize((w, h), Image.BICUBIC)).astype(float)
                veil = np.clip(nd.gaussian_filter(veil, k * .45) * 1.6 - .3, 0, 1) * (out[..., 3] / 255)
                fold = .42 + .1 * np.sin(np.mgrid[:h, :w][1] / k * 2.6 + np.mgrid[:h, :w][0] / ky * .9)
                out = over(np.dstack([np.full((h, w, 3), (178, 96, 196.)) * (veil * fold)[..., None], veil * fold * 255]), out)
            al = np.maximum(out[..., 3:], 1)
            rgb = out[..., :3] / al * 255
            im = np.dstack([np.where(out[..., 3:] > 1, rgb, 0), out[..., 3]]).clip(0, 255).round().astype('uint8')
            Image.fromarray(im).save(ROOT + '/art/hero/%d-%d-%d-%d.png' % f)
            if f[:2] == (4, 292):  # the game has no such sprite: one in its pixels, for F12
                b = np.asarray(drawn(f, 8).convert('RGBa').resize(cel(f).size, Image.BOX).convert('RGBA')).copy()
                b[..., 3] = np.where(b[..., 3] > 127, 255, 0)
                Image.fromarray(np.pad(b, ((MARGIN, MARGIN), (MARGIN, MARGIN), (0, 0)))).save(ROOT + '/art/hero/%d-%d-%d-%dp.png' % f)
            done += 1
    print(done, 'pictures')


def show(out, height, names, ways=''):
    """Every frame: the sprite, and below it the finished picture, or the ways it has been painted in."""
    from PIL import Image
    tiles = []
    for sheet, places in json.load(open(WORK + 'plan.json')).items():
        if names and sheet.rstrip('0123456789') not in names and sheet not in names:
            continue
        for f, x, y, k in places:
            f = tuple(f)
            c = cel(f)
            size = round((c.width + 6) * k), round((c.height + 6) * k * 1.2)
            row = [Image.new('RGB', size, GREEN)]
            big = c.resize((round(c.width * k), round(c.height * k * 1.2)), Image.NEAREST)
            row[0].paste(big, (round(3 * k), round(3.6 * k)), big)
            for way in ways:
                x0, y0 = x - round(3 * k), y - round(3.6 * k)
                row.append(Image.open(WORK + '%s_%s.png' % (sheet, way)).convert('RGB').crop((x0, y0, x0 + size[0], y0 + size[1])))
            if not ways:
                done = Image.open(ROOT + '/art/hero/%d-%d-%d-%d.png' % f)
                row.append(Image.new('RGB', done.size, GREEN))
                row[1].paste(done, (0, 0), done)
            wide = round(size[0] * height / size[1])
            tile = Image.new('RGB', (wide, (height + 4) * len(row)))
            for i, im in enumerate(row):
                tile.paste(im.resize((wide, height), Image.LANCZOS), (0, i * (height + 4)))
            tiles.append(tile)
    im, x = Image.new('RGB', (sum(t.width + 4 for t in tiles), tiles[0].height)), 0
    for t in tiles:
        im.paste(t, (x, 0))
        x += t.width + 4
    im.save(out)
    print(out, im.size)


if __name__ == '__main__':
    what, rest = sys.argv[1], sys.argv[2:]
    if what == 'list':
        for name, fs in frames().items():
            print('%-8s %2d frames  %s' % (name, len(fs), sorted({(g, v, l) for g, v, l, _ in fs})))
    elif what == 'sheets':
        sheets(rest)
    elif what == 'heads':
        heads(rest)
    elif what == 'keep':
        keep(*rest)
    elif what == 'paint':
        paint(rest)
    elif what == 'ways':
        show(rest[0], int(rest[1]), rest[2:], WAYS)
    elif what == 'cut':
        cut(rest)
    else:
        show(rest[0], int(rest[1]), rest[2:])
