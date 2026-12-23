"""python fight.py <pid> <seconds>: print the monster list, once per change."""
import ctypes, struct, sys, time
k = ctypes.WinDLL("kernel32"); k.OpenProcess.restype = ctypes.c_void_p
k.ReadProcessMemory.argtypes = [ctypes.c_void_p]*3 + [ctypes.c_size_t, ctypes.c_void_p]
h = k.OpenProcess(0x410, False, int(sys.argv[1]))
def rd(a, n):
    b = ctypes.create_string_buffer(n); k.ReadProcessMemory(h, a, b, n, None); return b.raw
def u(a): return struct.unpack("<i", rd(a, 4))[0]
def d(a): return struct.unpack("<d", rd(a, 8))[0]
t0 = time.time(); last = None
while time.time() - t0 < float(sys.argv[2]):
    m = u(0x566540); hero = u(u(0x5665B8) + 0x144); hs = u(u(0x568088) + 0x80)
    if not hero: time.sleep(.2); continue
    out = ["combat %d hero hp %d/%d mp %d sp %d" % (u(m+0x30), u(hs+0x4C), u(hs+0x48), u(hs+0x50), u(hs+0x54))]
    e = u(m + 8)
    while e:
        s, c = u(e + 0x608), u(e + 0x280)
        out.append("  %x id %d state %d target %s last %s hp %s cmb7c %x anim-state %x dist %.0f" % (
            e, u(e+0x2C), u(e+0x2EC), "hero" if u(e+0x4B4) == hero+0x10 else hex(u(e+0x4B4)), "hero" if u(e+0x358) == hero+0x10 else hex(u(e+0x358)),
            "%d/%d" % (u(s+0x4C), u(s+0x48)) if s else "-", u(c+0x7C), u(e+0x288),
            ((d(e+0x40)-d(hero+0x40))**2 + (d(e+0x48)-d(hero+0x48))**2) ** .5))
        e = u(e + 8)
    key = [x.rsplit(" dist", 1)[0] for x in out]
    if key != last: print("%.1f" % (time.time()-t0)); print("\n".join(out)); last = key
    time.sleep(.05)
