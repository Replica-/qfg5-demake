"""python watch.py <pid> <seconds>: log the hero's animation, position and facing from a running game."""
import ctypes
import math
import struct
import sys
import time

k = ctypes.WinDLL("kernel32")
k.OpenProcess.restype = ctypes.c_void_p
k.ReadProcessMemory.argtypes = [ctypes.c_void_p, ctypes.c_void_p, ctypes.c_void_p, ctypes.c_size_t, ctypes.c_void_p]
h = k.OpenProcess(0x0410, False, int(sys.argv[1]))


def read(a, n):
    b = ctypes.create_string_buffer(n)
    return b.raw if k.ReadProcessMemory(h, a, b, n, None) else bytes(n)


def u32(a):
    return struct.unpack("<I", read(a, 4))[0]


addrs = []
for line in open("dist/qfg5_2d.log", encoding="latin-1"):
    if line.startswith("model "):
        a = int(line.split()[1], 16)
        if a not in addrs:
            addrs.append(a)
end = time.time() + float(sys.argv[2])
last = {}
while time.time() < end:
    for a in addrs:
        d = read(a, 0x180)
        if struct.unpack_from("<I", d, 0)[0] != 0x50DAE0 or struct.unpack_from("<I", d, 8)[0] != 10:
            continue
        anim = u32(u32(u32(a + 0xC) + 0x64) + 4)
        x, y, z = struct.unpack_from("<3d", d, 0x140)
        yaw, = struct.unpack_from("<d", d, 0x158)
        t, = struct.unpack_from("<d", d, 0x68)
        rect = struct.unpack_from("<4i", d, 0x3C)
        view = u32(a + 0x38)
        cam = struct.unpack("<3d", read(u32(view + 0x14) + 0x78, 24))
        px, py = last.get(a, (x, y))
        move = math.atan2(y - py, x - px) if abs(x - px) + abs(y - py) > 0.3 else None
        toward = math.atan2(y - cam[1], x - cam[0])
        print("%x anim %d t %.2f pos %.1f %.1f %.1f yaw %.2f move %s camera-to-hero %.2f rect %s" % (
            a, anim, t, x, y, z, yaw, "%.2f" % move if move is not None else "-", toward, rect))
        last[a] = (x, y)
    time.sleep(0.25)
