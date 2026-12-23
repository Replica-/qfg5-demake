"""python disasm.py <hex address> [count]: disassemble QfG5.exe (needs capstone)."""
import struct
import sys

import capstone

b = open(r"D:\Games\qfg5\Quest for Glory 5\QfG5.exe", "rb").read()
pe, = struct.unpack_from("<I", b, 60)
n, = struct.unpack_from("<H", b, pe + 6)
s = pe + 24 + struct.unpack_from("<H", b, pe + 20)[0]
a, count = int(sys.argv[1], 16), int(sys.argv[2]) if len(sys.argv) > 2 else 60
for i in range(n):
    vs, va, rs, ro = struct.unpack_from("<4I", b, s + 40 * i + 8)
    if va <= a - 0x400000 < va + rs:
        o = ro + a - 0x400000 - va
        for k, ins in enumerate(capstone.Cs(capstone.CS_ARCH_X86, capstone.CS_MODE_32).disasm(b[o:o + 8000], a)):
            if k >= count:
                break
            print("%x %s %s" % (ins.address, ins.mnemonic, ins.op_str))
