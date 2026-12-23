"""Sample where a running 32-bit QfG5.exe is executing: python where.py <pid>"""
import collections
import ctypes as C
import ctypes.wintypes as W
import struct
import sys
import time

k = C.WinDLL("kernel32", use_last_error=True)
ps = C.WinDLL("psapi", use_last_error=True)
k.OpenProcess.restype = k.OpenThread.restype = k.CreateToolhelp32Snapshot.restype = W.HANDLE
for f in (k.ReadProcessMemory, k.CloseHandle, k.SuspendThread, k.ResumeThread, k.Wow64GetThreadContext,
          k.Thread32First, k.Thread32Next, ps.EnumProcessModulesEx, ps.GetModuleBaseNameA):
    f.argtypes = None


class TE(C.Structure):
    _fields_ = [("size", W.DWORD), ("u", W.DWORD), ("tid", W.DWORD), ("pid", W.DWORD),
                ("a", C.c_long), ("b", C.c_long), ("f", W.DWORD)]


pid = int(sys.argv[1])
hp = W.HANDLE(k.OpenProcess(0x410, 0, pid))
mods = (C.c_void_p * 512)()
need = W.DWORD()
ps.EnumProcessModulesEx(hp, mods, C.sizeof(mods), C.byref(need), 1)
names = []
for m in mods[:need.value // C.sizeof(C.c_void_p)]:
    b = C.create_string_buffer(260)
    ps.GetModuleBaseNameA(hp, C.c_void_p(m), b, 260)
    names.append((m, b.value.decode()))
names.sort()
print("modules:", ", ".join(n for _, n in names))


def sym(a):
    best = [(b, n) for b, n in names if b <= a]
    if not best or a - best[-1][0] > 0x2000000:
        return hex(a)
    return "%s+%x" % (best[-1][1], a - best[-1][0]) if best[-1][0] != 0x400000 else "exe:%x" % a


snap = W.HANDLE(k.CreateToolhelp32Snapshot(4, 0))
te = TE()
te.size = C.sizeof(TE)
tids = []
ok = k.Thread32First(snap, C.byref(te))
while ok:
    if te.pid == pid:
        tids.append(te.tid)
    ok = k.Thread32Next(snap, C.byref(te))
for tid in tids:
    ht = W.HANDLE(k.OpenThread(0x4A, 0, tid))
    hits = collections.Counter()
    stack = []
    for i in range(20):
        ctx = C.create_string_buffer(716)
        struct.pack_into("<I", ctx, 0, 0x10007)
        k.Wow64SuspendThread(ht)
        good = k.Wow64GetThreadContext(ht, ctx)
        eip, = struct.unpack_from("<I", ctx, 0xB8)
        esp, = struct.unpack_from("<I", ctx, 0xC4)
        if i == 0:
            buf = C.create_string_buffer(4096)
            got = C.c_size_t()
            k.ReadProcessMemory(hp, C.c_void_p(esp), buf, 4096, C.byref(got))
            stack = [v for v in struct.unpack_from("<%dI" % (got.value // 4), buf) if 0x401000 <= v < 0x507000]
        k.ResumeThread(ht)
        if good:
            hits[sym(eip)] += 1
        time.sleep(0.02)
    print("thread", tid, hits.most_common(6))
    print("   exe stack values:", [hex(v) for v in stack[:24]])
