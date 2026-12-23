"""python peek.py <pid> <expr> [bytes]: like probe.py, but the address may follow pointers, e.g. 566540>8 """
import struct, subprocess, sys, os, ctypes
k = ctypes.WinDLL("kernel32"); k.OpenProcess.restype = ctypes.c_void_p
k.ReadProcessMemory.argtypes = [ctypes.c_void_p]*3 + [ctypes.c_size_t, ctypes.c_void_p]
h = k.OpenProcess(0x410, False, int(sys.argv[1]))
def u32(a):
    b = ctypes.create_string_buffer(4); k.ReadProcessMemory(h, a, b, 4, None); return struct.unpack("<I", b.raw)[0]
parts = sys.argv[2].split(">"); a = u32(int(parts[0], 16))
for p in parts[1:]:
    a = u32(a + int(p, 16))
print("address %x" % a)
subprocess.run([sys.executable, os.path.join(os.path.dirname(__file__), "probe.py"), sys.argv[1], "%x" % a] + sys.argv[3:])
