"""fakeanim.py <pid> <animation> [seconds] - for looking at a sprite rule without getting the hero to do the thing.
Relabels the animation the hero is playing, so the sprite code believes it is another one, then puts it back."""
import ctypes, struct, sys, time
k = ctypes.WinDLL("kernel32")
k.OpenProcess.restype = ctypes.c_void_p
k.ReadProcessMemory.argtypes = k.WriteProcessMemory.argtypes = [ctypes.c_void_p] * 3 + [ctypes.c_size_t, ctypes.c_void_p]
h = k.OpenProcess(0x438, False, int(sys.argv[1]))


def rd(a):
    b = ctypes.create_string_buffer(4)
    if not k.ReadProcessMemory(h, a, b, 4, None):
        raise SystemExit("cannot read %x" % a)
    return struct.unpack("<I", b.raw)[0]


def wr(a, v):
    k.WriteProcessMemory(h, a, struct.pack("<I", v), 4, None)


hero = rd(rd(0x5665B8) + 0x144)
model = rd(hero + 0x30)
print("hero model", rd(model + 8))
end = time.time() + float(sys.argv[3] if len(sys.argv) > 3 else 5)
seen = {}
while time.time() < end:  # the game may switch to another animation meanwhile
    res = rd(rd(model + 0xC) + 0x64)
    if res:
        if res not in seen:
            seen[res] = rd(res + 4)
        wr(res + 4, int(sys.argv[2]))
    time.sleep(0.02)
for res, n in seen.items():
    wr(res + 4, n)
print("was", sorted(seen.values()))
