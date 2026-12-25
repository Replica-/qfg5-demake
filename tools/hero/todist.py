import json,shutil,os
N=json.load(open('build/hero/plan3.json')); done={b[0] for b in N['bodies'] if os.path.exists(f"build/hero/cels/{b[0]}.png")}; ks={'-'.join(map(str,f[0])) for b in N['bodies'] if b[0] in done for f in b[1]}; ks|={d for d,o in N['same'].items() if o in ks}
ks=[k for k in ks if os.path.exists(f'art/hero/{k}.png')]
for k in ks: shutil.copy(f'art/hero/{k}.png','dist/hero/')
print(len(ks),'frames in dist; others there:',sorted(set(f[:-4] for f in os.listdir('dist/hero'))-set(ks)))
