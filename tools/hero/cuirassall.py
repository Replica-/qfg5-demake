"""Guides for every frame of the hero outside battle: sheets s000, s001, ... of six. Prints their names for cuirass.py paint."""
import sys, os, json, shutil; sys.path[:0] = ['E:/development/qfg5-demake/build/hero']
import cuirass as C
N = json.load(open(C.R + 'build/hero/plan3.json')); keys = []
for nm, fr, sx, sy in N['bodies']:
    if nm.split('_')[1] in ('sword', 'bare'): continue          # from behind, done by vest.py
    keys += ['-'.join(map(str, f[0])) for f in fr]
keys += [f'3-140-{l}-{c}' for l, n in ((0, 11), (1, 6), (2, 7)) for c in range(n)]
keys = [k for k in dict.fromkeys(keys) if os.path.exists(f'{C.R}art/hero/{k}.png')]
os.makedirs(C.SRC, exist_ok=True)
for k in keys:
    if not os.path.exists(C.SRC + k + '.png'): shutil.copy(f'{C.R}art/hero/{k}.png', C.SRC)
names = []
for i in range(0, len(keys), 6):
    n = f's{i // 6:03d}'; C.guide(n, keys[i:i + 6]); names.append(n)
open(C.W + 'sheets.txt', 'w').write(','.join(names)); print(len(keys), len(names))
