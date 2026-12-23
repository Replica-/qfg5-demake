"""python monsters.py: every monster model with its animation names (index within the model: name frames)."""
import re, struct, spk
data = {}
first = {}
for a in ("HDNW", "HDN", "CDN"):
    s = spk.Spk(spk.DEFAULT_DATA + "\\%s.SPK" % a)
    for k in s.entries:
        m = re.match(r"(ANM|MDL)/(\d+)\.", k)
        if not m: continue
        n, d = int(m[2]), s.read(k)
        if m[1] == "MDL": first[n] = struct.unpack_from("<I", d, 0x24)[0]
        else: data[n] = (d[8:24].split(b"\0")[0].decode("latin1"), struct.unpack_from("<I", d, 28)[0])
for n, f in sorted(first.items()):
    if 60 <= n <= 115:
        print(n, "first", f, " ".join("%d:%s" % (a - f, data[a][0]) for a in sorted(data) if f <= a < f + 100))
