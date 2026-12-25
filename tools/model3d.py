"""Draws QFG5's own 3D people without the game: any model, animation, frame and direction, large and on nothing.
python tools/model3d.py out.png <model> <animation> [frame]: the eight directions side by side.

MDL file: name at 0C, number of parts at 1C, of textures at 20, first animation at 24, 256 colours at 28 (0, r, g, b), offset of the
textures, then of the parts. Textures: first their offsets from there; each has its width and height as floats, its pixels from 24 on. A part: number of points, texture points and triangles at 60, their
offsets from the part at 6C. Triangles are 40 bytes: three points, three texture points, texture.
ANM file: number of parts at 18, of frames at 1C; from 24 for each frame and part 2 numbers, the place and a 3x3 matrix."""
import os
import re
import struct
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import spk  # noqa: E402

_files = {}


def raw(kind, number):
    """A file of the game, the loose ones before the archives' as the game does."""
    if not _files:
        for a in ('CDN', 'HDN', 'HDNW'):
            s = spk.Spk(spk.DEFAULT_DATA + '\\%s.SPK' % a)
            for k in s.entries:
                m = re.match(r'(ANM|MDL)/(\d+)\.', k)
                if m:
                    _files[m[1], int(m[2])] = s, k
    s, k = _files[kind, number]
    return s.read(k)


class Model:
    def __init__(self, number):
        d = raw('MDL', number)
        parts, skins, self.first = struct.unpack_from('<3I', d, 0x1C)
        self.name = d[12:28].split(b'\0')[0].decode('latin1')
        colours = np.frombuffer(d, np.uint8, 1024, 0x28).reshape(256, 4)[:, 1:4]
        at = struct.unpack_from('<%dI' % (1 + parts), d, 0x428)
        self.skins = []
        for o in struct.unpack_from('<%dI' % skins, d, at[0]):
            w, h = (int(q) for q in struct.unpack_from('<2f', d, at[0] + o))
            self.skins.append(colours[np.frombuffer(d, np.uint8, w * h, at[0] + o + 24).reshape(h, w)].astype(float))
        self.parts = []
        for o in at[1:]:
            nv, nt, nf, ov, ot, of = struct.unpack_from('<6I', d, o + 0x60)
            v = np.frombuffer(d, '<f4', nv * 3, o + ov).reshape(-1, 3).astype(float)
            t = np.frombuffer(d, '<f4', nt * 2, o + ot).reshape(-1, 2).astype(float)
            f = np.frombuffer(d, '<i4', nf * 10, o + of).reshape(-1, 10)
            self.parts.append((d[o:o + 16].split(b'\0')[0].decode('latin1'), v, t, f))


class Moves:
    def __init__(self, number):
        d = raw('ANM', number)
        self.name = d[8:24].split(b'\0')[0].decode('latin1')
        n, self.frames = struct.unpack_from('<2I', d, 0x18)
        self.at = np.frombuffer(d, '<f4', n * self.frames * 14, 0x24).reshape(self.frames, n, 14)[..., 2:].astype(float)


DIRECTIONS = {'right': 90, 'left': -90, 'front': 0, 'back': 180, 'front-right': 45, 'front-left': -45, 'back-right': 135, 'back-left': -135}


def points(model, moves, frame):
    """Where all points are in that frame: for each part x (forward), y, z (up)."""
    out = []
    for i, (_, v, _, _) in enumerate(model.parts):
        a = moves.at[frame % moves.frames, i]
        out.append(v @ a[3:].reshape(3, 3).T + a[:3])
    return out


def draw(model, where, turn, scale, box, down=8, fine=2, mark=None):
    """The model seen from somewhere: turn 0 = he looks at us, 90 = to the right; scale = pixels to one of its units;
    box = left, bottom, right, top in units round its feet; down = how much from above, in degrees. Colours and alpha.
    mark = the name of a part: also how much of each pixel shows that part."""
    s = scale * fine
    w, h = round((box[2] - box[0]) * scale) * fine, round((box[3] - box[1]) * scale) * fine
    colour, depth, marked = np.zeros((h, w, 3)), np.full((h, w), -1e9), np.zeros((h, w))
    c, q = np.cos(np.radians(turn + 90)), np.sin(np.radians(turn + 90))
    cd, sd = np.cos(np.radians(down)), np.sin(np.radians(down))
    lamp = np.array([-.45, .75, .5]) / np.linalg.norm([-.45, .75, .5])
    for (name, _, t, f), p in zip(model.parts, where):
        # right on the screen, towards us, up
        x, near, z = p[:, 0] * -c + p[:, 1] * q, p[:, 1] * c + p[:, 0] * q, p[:, 2]
        at = np.stack([(x - box[0]) * s, (box[3] - z * cd + near * sd) * s, near * cd + z * sd], 1)
        real = np.stack([x, near, z], 1)
        smooth = np.zeros_like(real)
        flat = np.cross(real[f[:, 1]] - real[f[:, 0]], real[f[:, 2]] - real[f[:, 0]])
        for k in range(3):
            np.add.at(smooth, f[:, k], flat)
        smooth /= np.linalg.norm(smooth, axis=1, keepdims=True) + 1e-9
        for tri in f:
            a = at[tri[:3]]
            uv = t[tri[3:6]]
            n = smooth[tri[:3]]
            x0, y0 = np.floor(a[:, :2].min(0)).astype(int).clip(0)
            x1, y1 = np.ceil(a[:, :2].max(0)).astype(int) + 1
            x1, y1 = min(x1, w), min(y1, h)
            area = (a[1, 0] - a[0, 0]) * (a[2, 1] - a[0, 1]) - (a[2, 0] - a[0, 0]) * (a[1, 1] - a[0, 1])
            if x0 >= x1 or y0 >= y1 or abs(area) < 1e-9:
                continue
            gy, gx = np.mgrid[y0:y1, x0:x1] + .5
            b1 = ((gx - a[0, 0]) * (a[2, 1] - a[0, 1]) - (a[2, 0] - a[0, 0]) * (gy - a[0, 1])) / area
            b2 = ((a[1, 0] - a[0, 0]) * (gy - a[0, 1]) - (gx - a[0, 0]) * (a[1, 1] - a[0, 1])) / area
            b0 = 1 - b1 - b2
            z = b0 * a[0, 2] + b1 * a[1, 2] + b2 * a[2, 2]
            ok = (b0 >= -1e-6) & (b1 >= -1e-6) & (b2 >= -1e-6) & (z > depth[y0:y1, x0:x1])
            if not ok.any():
                continue
            b = np.stack([b0[ok], b1[ok], b2[ok]], 1)
            skin = model.skins[min(tri[6], len(model.skins) - 1)]
            th, tw = skin.shape[:2]
            uvp = (b @ uv) * (tw, th) - .5
            i = np.floor(uvp).astype(int)
            r = uvp - i
            tex = sum(skin[(i[:, 1] + dy) % th, (i[:, 0] + dx) % tw] * ((r[:, 0] if dx else 1 - r[:, 0]) * (r[:, 1] if dy else 1 - r[:, 1]))[:, None]
                      for dx in (0, 1) for dy in (0, 1))
            light = LIGHT[0] + LIGHT[1] * np.abs((b @ n) @ lamp) if SIDES else LIGHT[0] + LIGHT[1] * (((b @ n) @ lamp) * np.sign(area) * -1).clip(0)
            colour[y0:y1, x0:x1][ok] = tex * light[:, None]
            depth[y0:y1, x0:x1][ok] = z[ok]
            marked[y0:y1, x0:x1][ok] = name == mark
    solid = (depth > -1e8).astype(float)
    small = lambda q: q.reshape(h // fine, fine, w // fine, fine, -1).mean((1, 3))
    a = small(solid)
    out = np.dstack([(small(colour * solid[..., None]) / np.maximum(a, 1e-6)).clip(0, 255), a * 255])
    return (out, small(marked)[..., 0]) if mark else out


LIGHT, SIDES = (.75, .55), False


if __name__ == '__main__':
    from PIL import Image
    m, a = Model(int(sys.argv[2])), Moves(int(sys.argv[3]))
    p = points(m, a, int(sys.argv[4]) if len(sys.argv) > 4 else 0)
    every = np.concatenate(p)
    print(m.name, a.name, a.frames, 'frames', every.min(0).round(1), every.max(0).round(1))
    r, pics = 44, []
    for d, turn in DIRECTIONS.items():
        q = draw(m, p, turn, 4, (-r, -12, r, 92))
        page = Image.new('RGB', (q.shape[1], q.shape[0]), (108, 132, 96))
        page.paste(Image.fromarray(q[..., :3].astype('uint8')), (0, 0), Image.fromarray(q[..., 3].astype('uint8')))
        pics.append(page)
    out = Image.new('RGB', (sum(q.width for q in pics) // 2, pics[0].height * 2))
    for i, q in enumerate(pics):
        out.paste(q, (i % 4 * q.width, i // 4 * q.height))
    out.save(sys.argv[1])
