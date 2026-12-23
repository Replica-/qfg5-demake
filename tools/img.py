"""Reads QFG5 room backdrops (a strip of a 4000-pixel panorama, stored by columns).

python img.py <out folder> 2000 2100 ...
"""
import os
import struct
import sys

from PIL import Image

import spk


def backdrop(archive, number):
    d = archive.read("IMG/%d.IMG" % number)
    pal = archive.read("NOD/%d.NOD" % number)[-1024:]  # red green blue unused
    h, w = struct.unpack_from("<2I", d, 32)
    px, p = bytearray(), 64
    for _ in range(w):
        col = bytearray()
        while d[p]:
            c = d[p]
            if c < 128:
                col += d[p + 1:p + 2] * c
                p += 2
            else:
                col += d[p + 1:p + 257 - c]
                p += 257 - c
        p += 1
        px += col[:h].ljust(h, b"\0")
    im = Image.frombytes("P", (h, w), bytes(px))
    im.putpalette(b"".join(pal[i:i + 3] for i in range(0, 1024, 4)))
    return im.convert("RGB").transpose(Image.Transpose.TRANSPOSE)


if __name__ == "__main__":
    s = spk.Spk(spk.DEFAULT_DATA + r"\CDN.SPK")
    os.makedirs(sys.argv[1], exist_ok=True)
    for a in sys.argv[2:]:
        im = backdrop(s, int(a))
        im.save(os.path.join(sys.argv[1], a + ".png"))
        print(a, im.size)
