"""Reads views (sprites) from an installed Quest for Glory 3 (SCI1.1) or 4 (SCI32).

python sci.py <game folder> list                       counts by resource type
python sci.py <game folder> views <out folder>         one contact sheet per view
python sci.py <game folder> views <out folder> 0 12    only these views
"""
import os
import struct
import sys
from collections import Counter

VIEW, PALETTE = 0, 11


def lzs(src, size):
    """STACpack decompression (method 32)."""
    out = bytearray()
    pos = bits = nbits = 0

    def get(n):
        nonlocal pos, bits, nbits
        while nbits < n:
            bits = (bits << 8) | (src[pos] if pos < len(src) else 0)
            pos += 1
            nbits += 8
        nbits -= n
        v = bits >> nbits
        bits &= (1 << nbits) - 1
        return v

    while len(out) < size and pos <= len(src) + 4:
        if not get(1):
            out.append(get(8))
            continue
        if get(1):
            off = get(7)
            if not off:
                break
        else:
            off = get(11)
        n = get(2)
        if n < 3:
            n += 2
        else:
            n = get(2)
            if n < 3:
                n += 5
            else:
                n = 8
                while True:
                    k = get(4)
                    n += k
                    if k != 15:
                        break
        for _ in range(n):
            out.append(out[-off])
    return bytes(out[:size])


def _huffman(rep):
    lengths = []
    for b in rep:
        lengths += [b & 15] * ((b >> 4) + 1)
    count = [lengths.count(n) for n in range(16)]
    offs = [0, 0]
    for n in range(1, 15):
        offs.append(offs[n] + count[n])
    symbol = [0] * len(lengths)
    for i, n in enumerate(lengths):
        if n:
            symbol[offs[n]] = i
            offs[n] += 1
    return count, symbol


LITLEN = _huffman([11, 124, 8, 7, 28, 7, 188, 13, 76, 4, 10, 8, 12, 10, 12, 10, 8, 23, 8, 9, 7, 6, 7, 8, 7, 6, 55, 8,
                   23, 24, 12, 11, 7, 9, 11, 12, 6, 7, 22, 5, 7, 24, 6, 11, 9, 6, 7, 22, 7, 11, 38, 7, 9, 8, 25, 11,
                   8, 11, 9, 12, 8, 12, 5, 38, 5, 38, 5, 11, 7, 5, 6, 21, 6, 10, 53, 8, 7, 24, 10, 27, 44, 253, 253,
                   253, 252, 252, 252, 13, 12, 45, 12, 45, 12, 61, 12, 45, 44, 173])
LENCODE = _huffman([2, 35, 36, 53, 38, 23])
DISTCODE = _huffman([2, 20, 53, 230, 247, 151, 248])


def explode(src, size):
    """PKWARE DCL decompression (methods 18-20)."""
    out = bytearray()
    pos = acc = have = 0

    def get(n):
        nonlocal pos, acc, have
        while have < n:
            acc |= (src[pos] if pos < len(src) else 0) << have
            pos += 1
            have += 8
        v = acc & ((1 << n) - 1)
        acc >>= n
        have -= n
        return v

    def decode(table):
        count, symbol = table
        code = first = index = 0
        for n in range(1, 14):
            code |= get(1) ^ 1
            c = count[n]
            if code < first + c:
                return symbol[index + code - first]
            index += c
            first = (first + c) << 1
            code <<= 1
        raise ValueError("bad code")

    lit, dictionary = get(8), get(8)
    base = [3, 2, 4, 5, 6, 7, 8, 9, 10, 12, 16, 24, 40, 72, 136, 264]
    extra = [0, 0, 0, 0, 0, 0, 0, 0, 1, 2, 3, 4, 5, 6, 7, 8]
    while len(out) < size:
        if get(1):
            k = decode(LENCODE)
            n = base[k] + get(extra[k])
            if n == 519:
                break
            low = 2 if n == 2 else dictionary
            dist = (decode(DISTCODE) << low) + get(low) + 1
            for _ in range(n):
                out.append(out[-dist])
        else:
            out.append(decode(LITLEN) if lit else get(8))
    return bytes(out[:size])


class Game:
    def __init__(self, folder):
        self.folder = folder
        with open(os.path.join(folder, "RESOURCE.MAP"), "rb") as f:
            m = f.read()
        with open(os.path.join(folder, "RESOURCE.000"), "rb") as f:
            self.vol = f.read()
        heads, p = [], 0
        while True:
            t, off = struct.unpack_from("<BH", m, p)
            heads.append((t, off))
            p += 3
            if t == 0xFF:
                break
        self.index = {}
        self.entry_size = None
        # Entries are number:u16 + offset, either u32 (SCI2) or u24 in words (SCI1.1).
        for size in (6, 5):
            if all((b[1] - a[1]) % size == 0 for a, b in zip(heads, heads[1:])):
                index = {}
                for (t, a), (_, b) in zip(heads, heads[1:]):
                    for q in range(a, b, size):
                        num = struct.unpack_from("<H", m, q)[0]
                        o = int.from_bytes(m[q + 2:q + size], "little") << (1 if size == 5 else 0)
                        index[(t & 0x7F, num)] = o
                if all(o + 13 <= len(self.vol) for o in index.values()):
                    self.index, self.entry_size = index, size
                    break
        # QFG1 VGA pairs the 6-byte index with SCI1.1's short resource headers.
        self.sci32 = self.entry_size == 6 and not all(
            struct.unpack_from("<BHHHH", self.vol, o)[4] in (0, 18, 19, 20) for o in self.index.values())
        if not self.index:
            raise SystemExit("RESOURCE.MAP layout not recognised: %r" % heads)

    def read(self, kind, num):
        for name in ("%d.%s" % (num, "V56" if kind == VIEW else "PAL"),):
            p = os.path.join(self.folder, "PATCHES", name)
            if os.path.exists(p):
                with open(p, "rb") as f:
                    d = f.read()
                return d[2 + (26 if d[1] == 0x80 else d[1]):]
        o = self.index[(kind, num)]
        fmt = "<BHIIH" if self.sci32 else "<BHHHH"
        t, n, packed, size, method = struct.unpack_from(fmt, self.vol, o)
        if n != num:
            raise ValueError("resource header mismatch at %d: %d for %d" % (o, n, num))
        o += struct.calcsize(fmt)
        d = self.vol[o:o + packed]
        if method == 0:
            return d
        if method == 32:
            return lzs(d, size)
        if method in (18, 19, 20):
            return explode(d, size)
        raise ValueError("compression method %d" % method)


def palette(d, base=None):
    pal = list(base) if base else [(0, 0, 0)] * 256
    if len(d) < 13:
        return pal
    p = 13 + 2 * d[10]
    start, count, shared = d[p + 10], struct.unpack_from("<H", d, p + 14)[0], d[p + 17]
    q = p + 22
    for i in range(count):
        if shared:
            c, used = tuple(d[q:q + 3]), True
            q += 3
        else:
            used, c = d[q], tuple(d[q + 1:q + 4])
            q += 4
        if used and start + i < 256:
            pal[start + i] = c
    return pal


def view(d, sci32=True):
    """-> (palette offset, [(mirrored, [(w, h, dx, dy, skip, pixels)])])"""
    head = struct.unpack_from("<H", d, 0)[0] + 2  # the size field does not count itself
    loops = []
    for ln in range(d[2]):
        lp = head + d[12] * ln
        mirror = False
        if d[lp] != 0xFF:
            mirror = bool(d[lp + 1])
            lp = head + d[12] * d[lp]
        cels = []
        base = struct.unpack_from("<I", d, lp + 12)[0]
        for cn in range(d[lp + 2]):
            c = base + d[13] * cn
            w, h, dx, dy, skip, comp = struct.unpack_from("<HHhhBB", d, c)
            data, lit = struct.unpack_from("<II", d, c + 24)
            rows = struct.unpack_from("<I", d, c + 32)[0] if sci32 else 0
            if comp == 0:
                px = d[data:data + w * h]
            else:
                px = bytearray()
                r, s = data, lit
                for y in range(h):
                    if sci32:
                        r = data + struct.unpack_from("<I", d, rows + 4 * y)[0]
                        s = lit + struct.unpack_from("<I", d, rows + 4 * (y + h))[0]
                    line = bytearray()
                    while len(line) < w:
                        n = d[r]
                        r += 1
                        if n & 0x80:
                            if n & 0x40:
                                line += bytes([skip]) * (n & 0x3F)
                            else:
                                line += bytes([d[s]]) * (n & 0x3F)
                                s += 1
                        else:
                            line += d[s:s + n]
                            s += n
                        if n in (0, 0x80, 0xC0):
                            break
                    px += line[:w].ljust(w, bytes([skip]))
                px = bytes(px)
            cels.append((w, h, dx, dy, skip, px))
        loops.append((mirror, cels))
    return struct.unpack_from("<I", d, 8)[0], loops


def sheet(d, base, sci32=True):
    from PIL import Image, ImageDraw
    po, loops = view(d, sci32)
    pal = palette(d[po:], base) if po else base
    rows = [(max((c[1] for c in cs), default=0) + 2, sum(c[0] + 2 for c in cs)) for _, cs in loops]
    im = Image.new("RGB", (max([r[1] for r in rows] + [1]) + 24, max(1, sum(max(r[0], 12) for r in rows))), (90, 110, 140))
    dr = ImageDraw.Draw(im)
    y = 0
    for i, (mirror, cs) in enumerate(loops):
        dr.text((1, y), str(i), fill=(255, 255, 0))
        x = 24
        for w, h, _, _, skip, px in cs:
            cel = Image.new("RGB", (w, h))
            cel.putdata([pal[b] for b in px])
            mask = Image.new("L", (w, h))
            mask.putdata([0 if b == skip else 255 for b in px])
            if mirror:
                cel, mask = (a.transpose(Image.Transpose.FLIP_LEFT_RIGHT) for a in (cel, mask))
            im.paste(cel, (x, y), mask)
            x += w + 2
        y += max(rows[i][0], 12)
    return im


if __name__ == "__main__":
    g = Game(sys.argv[1])
    if sys.argv[2] == "list":
        print("entry size", g.entry_size, dict(Counter(k for k, _ in g.index)))
        print("views", sorted(n for k, n in g.index if k == VIEW))
        print("palettes", sorted(n for k, n in g.index if k == PALETTE))
    else:
        out = sys.argv[3]
        os.makedirs(out, exist_ok=True)
        base = palette(g.read(PALETTE, 999)) if (PALETTE, 999) in g.index else None
        want = [int(a) for a in sys.argv[4:]] or sorted(n for k, n in g.index if k == VIEW)
        bad = 0
        for n in want:
            try:
                sheet(g.read(VIEW, n), base or [(i, i, i) for i in range(256)], g.sci32).save(os.path.join(out, "%05d.png" % n))
            except Exception as e:
                bad += 1
                if bad < 8:
                    print("view", n, type(e).__name__, e)
        print(len(want) - bad, "of", len(want), "views written")
