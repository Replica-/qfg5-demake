"""python probe.py <pid> <hex address> [bytes]: dump a live engine object and what it points to."""
import ctypes
import re
import struct
import sys

k = ctypes.WinDLL("kernel32", use_last_error=True)
k.OpenProcess.restype = ctypes.c_void_p
k.ReadProcessMemory.argtypes = [ctypes.c_void_p, ctypes.c_void_p, ctypes.c_void_p, ctypes.c_size_t,
                                ctypes.POINTER(ctypes.c_size_t)]
h = k.OpenProcess(0x0410, False, int(sys.argv[1]))
if not h:
    raise SystemExit("cannot open process")


def read(a, n):
    b, got = ctypes.create_string_buffer(n), ctypes.c_size_t()
    ok = k.ReadProcessMemory(h, a, b, n, ctypes.byref(got))
    return b.raw[:got.value] if ok else b""


def text(b):
    return [t.decode() for t in re.findall(rb"[ -~]{4,}", b)][:6]


base, size = int(sys.argv[2], 16), int(sys.argv[3], 0) if len(sys.argv) > 3 else 0x180
d = read(base, size)
for o in range(0, len(d) - 3, 4):
    v, = struct.unpack_from("<I", d, o)
    if not v:
        continue
    line = "+%03x %08x %d" % (o, v, v)
    if v > 0x10000:
        t = read(v, 96)
        if t:
            line += "  -> " + t[:24].hex(" ", 4) + " " + repr(text(t))
    print(line)
