"""Reads QFG5 pictures and animations (.GRA), such as the portraits 101101-101607.

python gra.py <out.png> 101101-101199 ...   first frames on one sheet, each with its number and count of frames
"""
import struct
import sys

from PIL import Image, ImageDraw

import spk


def frames(d):
    """RGBA images, and the milliseconds each is shown."""
    pal = [struct.unpack_from("<H", d, 8 + 2 * i)[0] for i in range(256)]
    rgba = [((c >> 10 & 31) * 255 // 31, (c >> 5 & 31) * 255 // 31, (c & 31) * 255 // 31, 255 * (i > 0)) for i, c in enumerate(pal)]
    base, = struct.unpack_from("<I", d, 520)
    w, h, n, ms, kind = struct.unpack_from("<5I", d, base + 8)
    out = []
    for i in range(n):
        p = base + struct.unpack_from("<I", d, base + 28 + 4 * i)[0]
        px = []
        for _ in range(h):
            row = []
            while d[p]:
                c = d[p]
                if c < 128:
                    row += [d[p + 1]] * c
                    p += 2
                else:
                    row += d[p + 1:p + 257 - c]
                    p += 257 - c
            p += 1
            px += (row + [0] * w)[:w]
        im = Image.new("RGBA", (w, h))
        im.putdata([rgba[c] for c in px])
        out.append(im)
    return out, ms


if __name__ == "__main__":
    s = spk.Spk(spk.DEFAULT_DATA + r"\CDN.SPK")
    cells = []
    for a in sys.argv[2:]:
        lo, _, hi = a.partition("-")
        for n in range(int(lo), int(hi or lo) + 1):
            if "GRA/%d.GRA" % n in s.entries:
                try:
                    f, _ = frames(s.read("GRA/%d.GRA" % n))
                    cells.append((n, f[0], len(f)))
                except Exception as e:
                    print(n, repr(e))
    cw, ch = max(c[1].width for c in cells), max(c[1].height for c in cells) + 12
    cols = max(1, 1500 // cw)
    sheet = Image.new("RGB", (cw * cols, ch * -(-len(cells) // cols)), (60, 60, 90))
    for i, (n, im, k) in enumerate(cells):
        x, y = i % cols * cw, i // cols * ch
        sheet.paste(im, (x, y + 12), im)
        ImageDraw.Draw(sheet).text((x + 2, y), "%d x%d" % (n, k), fill="yellow")
    sheet.save(sys.argv[1])
    print(len(cells), "pictures")
