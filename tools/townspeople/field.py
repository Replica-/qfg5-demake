"""The monsters in the rooms, seen from every side: QFG5's model wearing four paintings: straight from the front, a little from the side (that of the battle), from the side, from
behind. To the right they are the mirror image, as in the older games.   Run from build/folk; sheet and paint make build/folk/foe/<face|side|back><model>*.png.
field.py sheet|page [models] [views]    field.py paint [models] (Fooocus's Python)    field.py frames [models]    field.py versus <model>"""
import sys, os
A = sys.argv[1:] or ['none']
sys.argv = [sys.argv[0], 'none']
R = 'E:/development/qfg5-demake/'
sys.path[:0] = [R + 'tools/townspeople', R + 'tools']
import monster as B  # noqa: E402
import numpy as np  # noqa: E402
from PIL import Image  # noqa: E402

W, G, C = B.W, B.G, B.C
C[74] = (8, (0, 12, 6, 4, 2, 18), 'fierce barbarian raider, pale bone helmet shaped like a horned beast skull with curved ivory horns and glowing red eyes, dark leather hood, heavy dented '
         'grey iron plate armour with iron spikes on shoulders, elbows and knees, brown leather straps and brass buckles, raising a long straight steel sword, black leather boots, beside him a '
         'round grey steel shield with a black iron rim')
B.HIDE[74] = ('bow01', 'bow02', 'quiver2', 'left bowhand', 'right arrowhand', 'Cylinder04', 'Cylinder05', 'Cylinder06')
C[136] = (0, (), 'dead')   # DEAD1, the body that the game puts in the place of whoever fell and that can be searched: one pose
# What the side and back views show plainly and the battle's descriptions had wrong: the wizard is a centaur, most of them carry spears.
WHO = {69: C[69][2].replace('short sword', 'holding a long spear'),
       75: 'fierce barbarian chieftain, pale yellowish bone helmet shaped like a horned beast skull with long curved ivory horns, dented bright grey steel cuirass and black iron plate armour on '
           'arms and legs with iron spikes on the thighs, raising a battle axe with a steel blade, black iron boots, beside him a round wooden shield with an iron rim',
       76: 'old centaur wizard, human upper body on the body of a white horse, one creature, four horse legs with grey hooves, long white horse tail, long white beard and grey hair, red cap with a '
           'gold band, sleeveless dark blue shirt with a red and gold eye emblem on the chest, thick bare arms with red wristbands, red bands round the front legs, holding a red staff, smooth white horse hide',
       79: 'merman warrior, pale green skin, black hair and beard, green cap, bare muscular back and chest, golden bracelets, one long green scaly fish tail with a yellow fin at its end instead of '
           'legs, holding a steel trident'}
WHO.update({m: C[m][2] + ', holding a long spear' for m in range(89, 95)})
WHO[83] = 'floating ghost, pale grey skeleton skull, ribcage and thin bony arms spread wide, below the ribs one long trailing torn dark grey burial cloth, tapering like smoke'
WHO[136] = 'dead barbarian raider lying flat on his back on the ground, limp, arms spread out, pale bone helmet shaped like a horned beast skull with curved ivory horns, light grey steel ' \
    'breastplate, golden shoulder plates, grey steel plates on the thighs, bronze knee guards, black leather boots'
for m in (74, 1074):
    WHO[m] = 'broad shouldered muscular man, flat masculine steel breastplate, ' + C[m][2]
BONY = (83, 84, 85)         # from behind the painter turned their skulls round to us
FRONTS = (74, 75, 76, 79, 136)   # painted anew from the front too; the others wear the battle's painting
VIEWS = {'face': 0, 'front': -29, 'side': -90, 'back': -155}   # where each painting was seen from
SAY = {'face': 'seen straight from the front, facing the viewer, symmetrical, ', 'front': '', 'side': 'seen exactly from the side, in profile facing left, ', 'back': 'seen from behind, back view, back of the head, no face to be seen, '}
NOT = {'face': 'profile, side view, ', 'front': '', 'side': 'front view, looking at viewer, ', 'back': 'face, eyes, front view, looking at viewer, '}
DIRS = ((0, 'face'), (-45, 'front'), (-90, 'side'), (-135, 'back'), (180, 'back'))   # front, front-left, left, back-left, back: drawn from which painting


# The animations of those whose names say nothing: number: pictures, the first one is how they stand; and which are shown by the pictures of another (12 at most)
ONLY = {77: ({3: 6, 0: 7, 1: 7, 2: 7, 4: 6, 5: 6, 6: 6, 7: 4, 8: 6, 9: 6, 10: 6}, {}),
        95: ({2: 3, 0: 10, 3: 7, 1: 7, 4: 6, 5: 4, 7: 4, 8: 7, 9: 7, 10: 7, 13: 6, 11: 4}, {6: 11, 12: 11}),
        96: ({0: 8, 1: 7, 2: 7, 3: 7, 4: 7, 5: 7, 7: 6}, {6: 7}),
        97: ({9: 3, 10: 10, 0: 5, 1: 7, 4: 7, 14: 7, 5: 4, 6: 6, 7: 6, 8: 6, 2: 4, 13: 4}, {3: 13, 11: 9, 12: 13}),
        100: ({4: 4, 0: 10, 2: 7, 3: 7, 6: 6, 7: 6, 9: 6, 10: 6, 13: 7, 14: 8, 16: 8, 18: 7}, {1: 0, 5: 3, 8: 0, 11: 6, 12: 4, 15: 14, 17: 16})}
ONLY[114] = ONLY[100]
FALLS = {77: (8, 9, 10), 95: (8, 9, 10), 96: (5,), 97: (1, 4, 14), 100: (13, 18), 114: (13, 18)}   # these end somewhere else than they began
WALKS = {77: 3, 95: 0, 96: 0, 97: 10, 100: 0, 114: 0}


def geo(m, view):
    B.TURN = VIEWS[view]
    return B.Geo(m)


def name(m, view, take=''):
    own = view == 'front' and m not in FRONTS
    return W + (('p%d_%s' if take else 's%d%s') if own else view + ('%d_%s' if take else '%d%s')) % (m, take) + '.png'


N = [int(a) for a in A[1:] if a.isdigit()] or list(C)
JOBS = [(m, v) for m in N for v in VIEWS if (v != 'front' or m in FRONTS) and (v in A or not set(A) & set(VIEWS))]
if A[0] == 'sheet':
    for m, v in JOBS:
        Image.fromarray(geo(m, v).sheet()).save(name(m, v))
        print(m, v, flush=True)
elif A[0] == 'paint':
    import people as P
    run = P.painter()
    for m, v in JOBS:
        run(np.asarray(Image.open(name(m, v)).convert('RGB')), 'gouache painting, 1990s Sierra adventure game VGA character art, realistic full body figure, ' + ('' if m == 136 else SAY[v]) + ('smooth round back of a bare skull without eye sockets, spine and shoulder blades, ' if v == 'back' and m in BONY else '') + (WHO.get(m, C[m][2]) if (m, v) != (84, 'back') else 'white bones, rounded bald cranium, spine, ribcage and pelvis from behind, holding a sword, beside him a round black shield') +
            ', realistic anatomy, dramatic warm side light from the left, strong deep shadows, rich texture, plain olive green background, crisp edges, visible brush strokes, painterly',
            NOT[v] + ('woman, female, breasts, ' if m in (74, 1074) else 'gaping mouth, open jaws, ' if m == 82 else '') + ('legs, feet, thighs, buttocks, nude, human body, ' if m == 83 else '') + ('eye sockets, teeth, jaw, nose, grin, ' if v == 'back' and m in BONY else '') + ('trousers, boots, skirt, apron, feet, human legs, rider, ' if m in (76, 79) else '') + 'cartoon, comic, caricature, anime, disney, pixar, vector art, flat colours, flat shading, cel shading, line art, outlines, doll, toy, clip art, 3d render, low poly, plastic, '
            'blurry, pixelated, text, watermark, signature, scenery, ground shadow, extra limbs, extra fingers, second person, frame, border',
            {'e': (6, .44 if m == 136 else .34 if (m, v) == (84, 'back') else .44 if 'again' in A else .52)}, .4, 24, .6, W + '%s%d_%%s.png' % (v, m))
        print('done', m, v, flush=True)
elif A[0] == 'page':   # every sheet above its painting
    take, cell = 'e', (200, 262)
    for i in range(0, len(JOBS), 16):
        o = Image.new('RGB', (8 * cell[0], 4 * cell[1]), (30, 30, 30))
        for j, (m, v) in enumerate(JOBS[i:i + 16]):
            for k, f in enumerate((name(m, v), name(m, v, take))):
                if os.path.exists(f):
                    im = Image.open(f)
                    im.thumbnail(cell)
                    o.paste(im, (j % 8 * cell[0], (j // 8 * 2 + k) * cell[1]))
        o.save(W + 'fieldpage%d.png' % (i // 16))
elif A[0] == 'frames':
    # art/hero/12-<model>-<loop>-<cel>.png, loop = 5 * number of the animation in the list + direction, and 12-<model>.txt: pixels to one of the model's units, brightness, the animations that
    # stand for ready and for walking; then for each picture: animation, its frames, loop, cel, ground point
    import re
    import scipy.ndimage as nd
    import model3d as M
    TALL, FINE, DOWN = 256, 2, 12
    KIND = ((r'READY|FLOATING|FLOAT$', 3), (r'STANDING', 1), (r'WALK|WLK|SWIM0|SWIM$|ADVANCE|FLYING|DOGPD', 10), (r'RUN', 8), (r'DEATH|DETH', 7), (r'INJUR|HIT|DAMAGE', 4),
            (r'SHOOT|SPELL|BREATH', 7), (r'CHOP|SWIPE|SLASH|STAB|POUND|ATTACK|STRIKE|BITE|CLAW|TAILWHIP', 6), (r'FIDGET|BELLYUP', 4))
    only = next((int(a[1:]) for a in A if re.match(r'a\d+$', a)), None)

    def layers(m, view):
        """The painting of each part of the model, what is not to be seen of it filled in."""
        g = geo(m, view)
        pic, g0 = (np.asarray(Image.open(name(m, view, t)).convert('RGB')).astype(float) for t in ('e', ''))
        owner = g.owner()
        if m == 85:   # the dragon on his shield, of which the painter made a swirl: the model's own
            at = owner == g.names.index('shield')
            pic[at] = g0[at]
        green = (np.abs(pic - G).max(2) < 26) | ((pic[..., 1] > pic[..., 0] + 8) & (pic[..., 1] > pic[..., 2] + 14)) & (np.abs(pic - G).max(2) < 60)
        lost = (owner >= 0) & green & (np.abs(g0 - G).max(2) > 40)
        lost = nd.binary_dilation(nd.binary_opening(lost, iterations=2), iterations=2) & (owner >= 0) & green
        pic[lost] = g0[lost]
        green &= ~lost
        flat, out, seen = np.median(pic[(owner >= 0) & ~green], 0), [], []
        for k, part in enumerate(g.names):
            far = nd.binary_erosion(owner == k, iterations=9) if m in (95, 97) else None
            ok = ((far if far is not None and far.sum() > .3 * (owner == k).sum() else nd.binary_erosion(owner == k, iterations=2)) | (lost & (owner == k))) & ~green
            seen.append(ok.sum() / (g.S * g.S))   # in the model's own units, so that the paintings can be compared
            if ok.sum() < 30:
                skin = g.md.skins[min(g.md.parts[k][3][0, 6], len(g.md.skins) - 1)].reshape(-1, 3).mean(0)
                out.append(np.zeros(pic.shape) + skin * .5 + flat * .5)
                continue
            ix = nd.distance_transform_edt(~ok, return_distances=False, return_indices=True)
            q = pic[ix[0], ix[1]]
            soft = np.stack([nd.gaussian_filter(q[..., c], 3) for c in range(3)], 2)
            w = nd.gaussian_filter((~ok).astype(float), 1.5)[..., None]
            q = q * (1 - w) + soft * w
            out.append(np.stack([nd.gaussian_filter(q[..., c], g.S * g.tall / TALL / FINE / 2) for c in range(3)], 2))   # reduced a good deal: without this it sparkles
        return g, out, seen

    def faces(g, k, seen):
        """How far the thin side of a shield is turned to us, and which one: its sign."""
        v = g.md.parts[k][1]
        n = np.linalg.svd(v - v.mean(0), full_matrices=False)[2][2]
        n = n * np.sign(n[np.abs(n).argmax()])
        t = np.linalg.lstsq(np.c_[v, np.ones(len(v))], seen, rcond=None)[0]
        return (n @ t[:3])[2]

    def frame(worn, view, mv, fr, turn, ppu):
        g, layer, seen = worn[view]
        B.TURN, B.DOWN = turn, DOWN
        V = [B.proj(q) for q in g.pts(mv, fr)]
        layer, base = list(layer), list(g.base)
        for k, shield in enumerate(g.names):   # inside or outside: from the painting that shows the same side of it best
            if 'shield' not in shield.lower():
                v = max(worn, key=lambda v: worn[v][2][k])
                if seen[k] < .12 * worn[v][2][k]:   # hardly to be seen in this painting: from the one that shows most of it
                    layer[k], base[k] = worn[v][1][k], worn[v][0].base[k]
                continue
            now, best = faces(g, k, V[k]), {}
            for v, (g2, _, _) in worn.items():
                B.TURN = VIEWS[v]
                best[faces(g, k, B.proj(g2.p[k])) * np.sign(now)] = v
            g2, l2, _ = worn[best[max(best)]]
            layer[k], base[k] = l2[k], g2.base[k]
        B.DOWN = 8
        a = np.concatenate(V)
        x0, y0, x1, y1 = np.floor(a[:, 0].min()) - 2, np.floor(a[:, 1].min()) - 2, np.ceil(a[:, 0].max()) + 2, np.ceil(a[:, 1].max()) + 2
        w, h, T, I, U = round((x1 - x0) * ppu) * FINE, round((y1 - y0) * ppu) * FINE, [], [], []
        for k, v in enumerate(V):
            f = g.md.parts[k][3][:, :3]
            T.append(np.stack([(v[:, 0] - x0) * ppu * FINE, (y1 - v[:, 1]) * ppu * FINE, v[:, 2]], 1)[f])
            I += [k] * len(f)
            U.append(base[k][f])
        o, _, e = B.raster(np.concatenate(T), I, np.concatenate(U), w, h)
        q = np.zeros((h, w, 4))
        for k in range(len(V)):
            at = o == k
            if at.any():
                q[at, :3] = np.stack([nd.map_coordinates(layer[k][..., c], [e[at, 1] - .5, e[at, 0] - .5], order=1, mode='nearest') for c in range(3)], 1)
                q[at, 3] = 255
        q = q.reshape(h // FINE, FINE, w // FINE, FINE, 4).mean((1, 3))
        al = q[..., 3:]
        q[..., :3] = np.where(al > 0, q[..., :3] / np.maximum(al, 1e-6) * 255, 0)
        q = q.clip(0, 255).astype('uint8')
        ys, xs = np.nonzero(q[..., 3] > 8)
        l, r, t, b = xs.min(), xs.max() + 1, ys.min(), ys.max() + 1
        cw, ch = -(-(r - l + 48) // 8) * 8, -(-(b - t + 58) // 48) * 48   # with the margin of 3 of a sprite's pixels, 8 by 9.6 of ours
        left, top = l - (cw - (r - l)) // 2, b + 29 - ch
        c = np.zeros((ch, cw, 4), 'uint8')
        c[t - top:b - top, l - left:r - left] = q[t:b, l:r]
        return c, -x0 * ppu - left, y1 * ppu - top

    out = R + 'art/hero/'
    for m in N:
        worn = {v: layers(m, v) for v in VIEWS}
        g = worn['front'][0]
        n, ppu, L, lines, same, like = m % 1000, TALL / g.tall if m != 136 else 3.5, [], [], {}, []
        for a in range(40):
            try:
                mv = M.Moves(n * 100 + a)
            except KeyError:
                continue
            most = next((k for p, k in KIND if re.search(p, mv.name.upper()) and '2READY' not in mv.name.upper()), 0)
            if m in ONLY:
                most = ONLY[m][0].get(a, 0)
                if a in ONLY[m][1]:
                    like.append((a, mv.frames, ONLY[m][1][a]))
                    continue
            if n == 74 and mv.name in (('CHOP', 'SWIPE') if m > 1000 else ('SHOOT',)):
                most = 0   # the archer only shoots, the other never does
            if a == C[m][0] and m not in ONLY:
                most = 3
            kind = '' if m in ONLY else 'fidget' if most and 'FIDGET' in mv.name else 'attack' if most == 6 else ''
            if kind and len(same.setdefault(kind, [])) >= (1 if kind == 'fidget' else 2):
                like.append((a, mv.frames, same[kind][-1]))   # shown by the pictures of another one
                continue
            if most and kind:
                same[kind].append(a)
            if most:
                L.append((a, mv, most))
        L.sort(key=lambda q: q[0] != C[m][0])
        assert len(L) <= 12, (m, len(L))
        walk = next((a for p in (r'^WALK', 'SWIM', 'ADVANCE', 'FLYING', 'WALK') for a, mv, _ in L if re.search(p, mv.name.upper())), C[m][0]) if m not in WALKS else WALKS[m]
        if only is None:
            for f in os.listdir(out):
                if f.startswith('12-%d-' % m) or f == '12-%d.txt' % m:
                    os.remove(out + f)
        tops = np.concatenate([s.max(1) if s.ndim == 2 else s.reshape(-1, 3).max(1) for s in g.md.skins])
        for s, (a, mv, most) in enumerate(L):
            if only is not None and a != only:
                continue
            cels = min(most, mv.frames)
            ends = a in FALLS[m] if m in FALLS else re.search('DEATH|DETH', mv.name.upper())   # the last frame is how he lies there
            for d, (turn, view) in enumerate(DIRS):
                for c in range(cels):
                    fr = round(c * (mv.frames - 1) / max(1, cels - 1)) if ends else c * mv.frames // cels
                    q, x, y = frame(worn, view, mv, fr, turn, ppu)
                    Image.fromarray(q).save(out + '12-%d-%d-%d.png' % (m, s * 5 + d, c), optimize=True)
                    lines.append('%d %d %d %d %.1f %.1f' % (a, mv.frames, s * 5 + d, c, x, y))
        for a, frames, b in like:
            r = next(q.split() for q in lines if q.split()[0] == str(b))
            lines.append(' '.join([str(a), str(frames)] + r[2:]))
        if only is None:
            open(out + '12-%d.txt' % m, 'w').write('%.4f %.0f %d %d\n' % (ppu, np.percentile(tops, 95), C[m][0], walk) + '\n'.join(lines) + '\n')
        print(m, len(lines), 'pictures, walks with', walk, flush=True)
elif A[0] == 'versus':   # QFG5's own figure above ours: standing from every side, then walking, struck and dead
    import model3d as M
    for m in N:
        rows = [l.split() for l in open(R + 'art/hero/12-%d.txt' % m)]
        ppu, _, ready, walk = float(rows[0][0]), 0, int(rows[0][2]), int(rows[0][3])
        g, cw, ch = geo(m, 'front'), 300, 330
        dead = list(FALLS[m]) if m in FALLS else [int(r[0]) for r in rows[1:] if 'D' in M.Moves(m % 1000 * 100 + int(r[0])).name[:1] and int(r[0]) not in (ready, walk)]
        pick = [(ready, d, 0) for d in range(5)] + [(walk, d, 3) for d in range(5)] + [(dead[0], d, 6) for d in (1, 3)] * bool(dead)
        o = Image.new('RGB', (len(pick) * cw // 2, ch), (70, 110, 150))
        for i, (a, d, c) in enumerate(pick):
            r = next((r for r in rows[1:] if int(r[0]) == a and int(r[2]) % 5 == d and int(r[3]) == c), None)
            if not r:
                continue
            mv, k, half = M.Moves(m % 1000 * 100 + a), ppu / 2, ch / 2
            cels = max(int(q[3]) for q in rows[1:] if int(q[0]) == a) + 1
            fr = round(c * (mv.frames - 1) / max(1, cels - 1)) if a in dead else c * mv.frames // cels
            q = np.asarray(M.draw(g.md, g.pts(mv, fr), DIRS[d][0], k, (-cw / 4 / k, -22 / k, cw / 4 / k, (half - 22) / k), down=12)).clip(0, 255).astype('uint8')
            im = Image.fromarray(q, 'RGBA')
            o.paste(im, (i * cw // 2, 0), im)
            im = Image.open(R + 'art/hero/12-%d-%s-%s.png' % (m, r[2], r[3]))
            im = im.resize((im.width // 2, im.height // 2))
            o.paste(im, (round(i * cw / 2 + cw / 4 - float(r[4]) / 2), round(ch - 22 - float(r[5]) / 2)), im)
        o.save(R + 'build/field%d.png' % m)
