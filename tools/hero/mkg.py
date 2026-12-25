"""Style G, everything: soft sheets of all bodies on green (build/hero/g/<sheet>_soft.png) and the painter's script paintg.py."""
import sys,json; sys.path[:0]=['build/hero']; import src,mktest; from PIL import Image
N=json.load(open('build/hero/plan3.json'))
for nm,fr,sx,sy in N['bodies']:
    s=Image.new('RGB',Image.open(f'build/hero/sheets/{nm}.png').size,src.GREEN)
    for k,x,y,w,h in fr: s.paste(mktest.big(tuple(k),sx,sy,w,h) if k[1] in src.BIG else src.soft(src.split(src.cel(*k)),sx,sy,3,src.GREEN).resize((w,h)),(x,y))
    s.save(f'build/hero/g/{nm}_soft.png')
t=open('build/hero/paint5.py',encoding='utf-8').read(); t=t[:t.index('MIX={')].replace('NEG=enc(','NEGB=NEG=enc(',1)
t+='''
S=R+'g/'; import time; t0=time.time(); NEGH=NEG
HB=enc("gouache painting, 1990s Sierra adventure game VGA portrait, heads of the same young blond hero man seen from behind, only the back of the head, thick shaggy tousled golden hair, full and layered, wavy locks covering the ears and the nape of the neck, open white collar, plain grey background, crisp edges, visible brush strokes, painterly")
HA=enc("gouache painting, 1990s Sierra adventure game VGA art, blond hero man seen from behind over his shoulder, face turned away from the viewer, lost profile, only his cheek and jaw visible, thick shaggy tousled golden hair, wavy layered locks, ear covered, open white collar, brown leather vest, plain grey background, crisp edges, visible brush strokes, painterly")
NA=enc("eyes, nose, mouth, looking at viewer, front view, portrait, helmet, hat, blurry, pixelated, photo, 3d render, text, watermark, deformed, beard, long hair, straight smooth hair, bald, frame, border")
for nm,kind,ks in json.load(open(R+'plan.json'))['heads']+json.load(open(R+'plan140.json'))['heads']:
    f=f'{S}{nm}.png'
    if os.path.exists(f) or ONLY and nm not in ONLY: continue
    a=np.asarray(Image.open(f'{R}sheets/{nm}.png').convert('RGB')); NEG=NA if kind=='away' else NEGH
    Image.fromarray(lock(run(a,{'face':H,'back':HB,'away':HA}[kind],.46,6,edge=.3,face=[('q3b' if kind=='away' else 'q3s',.5)]),a,.6,24)).save(f); print(nm,round(time.time()-t0),flush=True)
r,f=ST['room'].replace('plain grey','plain olive green'),ST['fight'].replace('plain grey','plain olive green').replace('black boots, ','')
TT={'walk':r,'rest':r.replace('several poses','several action poses'),'pose':r,'g4':r.replace('several poses','fencing poses with steel sword and steel shield'),'sword':f,'bare':f.replace('glowing light blue sword and wooden shield','holding a short glowing light blue dagger')}
for v in TT.values(): assert 'olive green' in v
TT={k:enc(v) for k,v in TT.items()}; NB={0:NEGB,1:enc("boots, shoes, feet, knees, blurry, pixelated, pixel art, mosaic, photo, 3d render, text, watermark, scenery, extra limbs, deformed face, beard, long hair, frame, border, jeans, pockets")}
for nm,*_ in json.load(open(R+'plan3.json'))['bodies']:
    f=f'{S}{nm}_c.png'; tag=nm.split('_')[1]
    if os.path.exists(f) or ONLY and nm not in ONLY: continue
    a=np.asarray(Image.open(f'{S}{nm}_soft.png').convert('RGB')); NEG=NB[tag in('sword','bare')]
    Image.fromarray(lock(run(a,TT[tag],.48,6,edge=.35),a,.6)).save(f); print(nm,round(time.time()-t0),flush=True)
NEG=NEGB; SW=enc(r.replace('full body, several poses of the same','the same').replace('olive green','grey').replace('plain grey','swimming breaststroke, side view, body lying level, plain grey')) if not ONLY or 'swim' in ONLY else 0
for p in (0,1):
    f=f'{S}swim{p}.png'
    if os.path.exists(f) or not SW: continue
    a=np.asarray(Image.open(f'{R}sheets/swim{p}_t.png').convert('RGB')); Image.fromarray(lock(run(a,SW,.48,6,edge=.45),a,.6,10)).save(f); print('swim',p,flush=True)
'''
open('build/hero/paintg.py','w',encoding='utf-8').write(t)
