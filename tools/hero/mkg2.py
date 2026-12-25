"""Second pass of style G: sheets whose sprites were cleaned, heads of the magic frames, other takes of the combat frames that failed."""
import sys,json,os; sys.path[:0]=['build/hero']; import src,mktest,numpy as np; from PIL import Image; from scipy import ndimage as nd
N=json.load(open('build/hero/plan3.json')); P=json.load(open('build/hero/plan.json')); C=384
CLEAN=['n_rest_%d'%i for i in (1,2,3,4,9,10,11,12,13,14,15)]
def sheets():
    for nm,fr,sx,sy in N['bodies']:
        if 'rest' not in nm: continue
        s=Image.new('RGB',Image.open(f'build/hero/sheets/{nm}.png').size,src.GREEN)
        for k,x,y,w,h in fr: s.paste(src.soft(src.split(src.cel(*k)),sx,sy,3,src.GREEN).resize((w,h)),(x,y))
        s.save(f'build/hero/g/{nm}_soft.png')
def top(key):
    a=np.asarray(src.cel(*key)).astype(int); r,g,b=a[...,0],a[...,1],a[...,2]; m=(a[...,3]>0)&(r>150)&(g>r*.68)&(b<g*.8); m[int(a.shape[0]*.4):]=False; L,n=nd.label(m); m=L==1+np.argmax(nd.sum(m,L,range(1,n+1))); y,x=np.nonzero(m); return int(x.min())-1,int(y.min())-1
def heads():
    ks=[k for h in P['heads'] for k in h[2] if k.startswith(('15:','20:'))]; ks=ks+['15:0:3','15:0:5']; ks+=['35:2:0','43:0:8','43:0:9'][:24-len(ks)]; out=[]; use={}
    for i in range(0,len(ks),8):
        s=Image.new('RGB',(4*C,2*C),src.BG)
        for j,k in enumerate(ks[i:i+8]):
            key=(3,*map(int,k.split(':'))); u=P['use'].get(':'.join(map(str,key))) or P['use'].get(k); ox,oy=u[1:] if u and k not in('15:0:3','15:0:5') else top(key)
            if k in('15:0:3','15:0:5'): use[':'.join(map(str,key))]=[k,ox,oy]
            f=src.soft(src.cel(*key),16,19.2,12); x0=(ox-.5+12)*16; y0=(oy-.2+12)*19.2; s.paste(f.crop((round(x0),round(y0),round(x0+14*16),round(y0+11.67*19.2))).resize((C,C),Image.BICUBIC),(j%4*C,j//4*C))
        nm=f'h_fix_{i//8}'; s.save(f'build/hero/sheets/{nm}.png'); out.append([nm,'back' if i//8==1 else 'face',ks[i:i+8]])
    json.dump({'heads':out,'use':use},open('build/hero/planfix.json','w')); print(out,use)
if __name__=='__main__':
    sheets(); heads(); R=[(3,23,1,6),(3,26,0,3),(3,27,0,2),(3,27,0,3),(3,24,1,7),(3,24,2,0),(3,24,1,2),(3,24,1,3),(3,24,1,4),(3,24,1,6)]
    alt=[b[0] for b in N['bodies'] if any(tuple(f[0]) in R for f in b[1])]; print(alt)
    t=open('build/hero/paintg.py',encoding='utf-8').read(); i=t.index("for nm,kind,ks in"); j=t.index("r,f=ST["); k=t.index("for nm,*_ in"); os.makedirs('build/hero/g/alt',exist_ok=True)
    t=t[:i]+f'''for nm,kind,ks in json.load(open(R+'planfix.json'))['heads']:
    a=np.asarray(Image.open(f'{{R}}sheets/{{nm}}.png').convert('RGB'))
    for seed in (6,11): Image.fromarray(lock(run(a,HB if kind=='back' else H,.46,seed,edge=.3,face=[('q3s',.5)]),a,.6,24)).save(f'{{S}}{{nm}}{{"" if seed==6 else "_11"}}.png'); print(nm,seed,round(time.time()-t0),flush=True)
'''+t[j:k]+f'''NEGC=enc("boots, shoes, feet, knees, chest pockets, collar, straps, lettering, extra arm, blurry, pixelated, pixel art, mosaic, photo, 3d render, text, watermark, scenery, extra limbs, deformed face, beard, long hair, frame, border, jeans")
for nm in {alt!r}:
    a=np.asarray(Image.open(f'{{S}}{{nm}}_soft.png').convert('RGB')); NEG=NEGC
    for d,e,seed in ((.42,.5,11),(.36,.6,21)): Image.fromarray(lock(run(a,TT[nm.split('_')[1]],d,seed,edge=e),a,.6)).save(f'{{S}}alt/{{nm}}_{{seed}}.png'); print(nm,seed,round(time.time()-t0),flush=True)
NEG=NB[0]
for nm in {CLEAN!r}:
    a=np.asarray(Image.open(f'{{S}}{{nm}}_soft.png').convert('RGB')); Image.fromarray(lock(run(a,TT['rest'],.48,6,edge=.35),a,.6)).save(f'{{S}}{{nm}}_c.png'); print(nm,round(time.time()-t0),flush=True)
'''
    open('build/hero/paintg2.py','w',encoding='utf-8').write(t)
