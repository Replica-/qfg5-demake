"""Takes the frames the game never shows out of plan3.json and out of art/hero; the older sets go to build/hero/old."""
import json,os,shutil,re
N=json.load(open('build/hero/plan3.json')); shutil.copy('build/hero/plan3.json','build/hero/plan3_all.json')
drop=lambda k:k[:2]==[4,22] or k==[4,17,0,6] or k[:2]==[3,38] and k[3]!=1 or k[:2]==[4,54] and k[3] not in(1,2)
gone={'-'.join(map(str,f[0])) for b in N['bodies'] for f in b[1] if drop(f[0])}
for b in N['bodies']: b[1]=[f for f in b[1] if not drop(f[0])]
N['bodies']=[b for b in N['bodies'] if b[1]]; same=N['same']; gone|={d for d,o in same.items() if o in gone}; 
for d in list(same):
    k=list(map(int,d.split('-')))
    if drop(k): gone.add(d); del same[d]
print({d:o for d,o in same.items() if o in gone})
keep={'-'.join(map(str,f[0])) for b in N['bodies'] for f in b[1]}|set(same)
json.dump(N,open('build/hero/plan3.json','w')); G='art/hero/styleG'; have={f[:-4] for f in os.listdir(G)}; bad=[k for k in have if k not in keep and not k.startswith('5-')]
for k in bad: os.remove(f'{G}/{k}.png')
os.makedirs('build/hero/old/first',exist_ok=True)
for f in os.listdir('art/hero'):
    if f.endswith('.png'): shutil.move(f'art/hero/{f}',f'build/hero/old/first/{f}')
if os.path.isdir('art/hero/style5'): shutil.move('art/hero/style5','build/hero/old/style5')
print('removed',len(bad),sorted(bad)); print('needed',len(keep),'missing',sorted(keep-have))
