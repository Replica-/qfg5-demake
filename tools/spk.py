"""Read-only access to QFG5 .SPK archives (a ZIP central directory behind a custom header)."""
import collections
import os
import struct
import sys
import zlib

DEFAULT_DATA = r"D:\Games\qfg5\Quest for Glory 5\DATA"


class Spk:
    def __init__(self, path):
        self.path = path
        self.f = open(path, "rb")
        self.size = os.path.getsize(path)
        tail_len = min(self.size, 65558)
        self.f.seek(self.size - tail_len)
        tail = self.f.read()
        i = tail.rfind(b"PK\x05\x07")
        if i < 0:
            raise ValueError("no (altered) end-of-directory record in " + path)
        count, cd_size, cd_off = struct.unpack_from("<HII", tail, i + 10)
        eocd = self.size - tail_len + i
        # Offsets are relative to the start of the embedded zip, not the file.
        self.base = eocd - cd_size - cd_off
        self.f.seek(eocd - cd_size)
        cd = self.f.read(cd_size)
        self.entries = {}
        p = 0
        for _ in range(count):
            if cd[p:p + 4] != b"PK\x01\x02" and cd[p:p + 4] != b"PK\x01\x03":
                raise ValueError("bad directory entry at %d: %r" % (p, cd[p:p + 8]))
            method, = struct.unpack_from("<H", cd, p + 10)
            crc, csize, usize, nlen, xlen, clen = struct.unpack_from("<IIIHHH", cd, p + 16)
            off, = struct.unpack_from("<I", cd, p + 42)
            name = cd[p + 46:p + 46 + nlen].decode("latin-1")
            self.entries[name.upper()] = (method, crc, csize, usize, off)
            p += 46 + nlen + xlen + clen

    def read(self, name):
        method, crc, csize, usize, off = self.entries[name.upper()]
        self.f.seek(self.base + off)
        h = self.f.read(30)
        if h[:2] != b"PK":
            raise ValueError("bad local header for %s: %r" % (name, h[:8]))
        nlen, xlen = struct.unpack_from("<HH", h, 26)
        self.f.seek(nlen + xlen, 1)
        raw = self.f.read(csize)
        data = raw if method == 0 else zlib.decompress(raw, -15)
        if zlib.crc32(data) != crc:
            raise ValueError("crc mismatch for " + name)
        return data


if __name__ == "__main__":
    for n in ("CDA", "CDN", "HDN", "HDNW"):
        s = Spk(os.path.join(DEFAULT_DATA, n + ".SPK"))
        groups = collections.defaultdict(list)
        for name, e in s.entries.items():
            groups[(name.split("/")[0], os.path.splitext(name)[1])].append((name, e[3]))
        print("==", n, "base", s.base, "entries", len(s.entries))
        for k, v in sorted(groups.items(), key=lambda kv: -len(kv[1]))[:30]:
            print("  ", k, len(v), "bytes", sum(x[1] for x in v), "e.g.", [x[0] for x in v[:4]])
        first = next(iter(s.entries))
        print("   read test", first, len(s.read(first)))
