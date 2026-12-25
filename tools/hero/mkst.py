"""Styles 5 and G: soft sheets of every walking frame (the samples' own preparation, on green), and the heads the samples lack."""
import sys,json; sys.path[:0]=['build/hero']; import src; from PIL import Image
N=json.load(open('build/hero/plan3.json'))
for nm,fr,sx,sy in N['bodies']:
    if not nm.startswith('n_walk'): continue
    s=Image.new('RGB',Image.open(f'build/hero/sheets/{nm}.png').size,src.GREEN)
    for k,x,y,w,h in fr: s.paste(src.soft(src.split(src.cel(*k)),sx,sy,3,src.GREEN).resize((w,h)),(x,y))
    s.save(f'build/hero/st/{nm}_soft.png')
g=Image.new('RGB',(768,768),src.BG); f=Image.open('build/hero/heads/h_face_0.png').convert('RGB'); b=Image.open('build/hero/heads/h_back_0.png').convert('RGB'); C=384
for i,c in enumerate((f.crop((2*C,0,3*C,C)),b.crop((0,0,C,C)),b.crop((C,0,2*C,C)),b.crop((2*C,0,3*C,C)))): g.paste(c,(i%2*C,i//2*C))
g.save('build/hero/st/heads_src.png')
Image.open('build/hero/all_n6_heads.png').convert('RGB').crop((0,0,C,C)).save('build/hero/st/ref_5.png'); Image.open('build/hero/room_g_heads.png').convert('RGB').crop((0,0,448,448)).save('build/hero/st/ref_g.png')
t=open('build/hero/paint5.py',encoding='utf-8').read(); t=t[:t.index('MIX={')].replace('NEG=enc(','NEGB=NEG=enc(',1)
t+='''
S=R+'st/'; NEGH=NEG
for n in '5g': REF[n]=ip.preprocess(np.asarray(Image.open(f'{S}ref_{n}.png').convert('RGB')),ip_adapter_path=IP)
ga=np.asarray(Image.open(S+'heads_src.png'))
HB=enc("gouache painting, 1990s Sierra adventure game VGA portrait, four heads of the same young blond hero man, first turned three quarters to the right, the others seen from behind, only the back of the head, thick shaggy tousled golden hair, layered, wavy locks covering the ears and the nape of the neck, open white collar, plain grey background, crisp edges, visible brush strokes, painterly")
for n,refs in (('5',[('5',.45),('user',.2)]),('g',[('g',.5),('q3s',.2)])):
    for d in (.5,.62):
        Image.fromarray(lock(run(ga,HB,d,6,edge=.3,face=refs),ga,.4,24)).save(f'{S}heads_{n}_{int(d*100)}.png'); print('heads',n,d,flush=True)
NEG=NEGB; BODY=enc(ST_ROOM)
import glob
for f in sorted(glob.glob(S+'n_walk_*_soft.png'),key=lambda f:int(f.split('_')[-2])):
    o=f.replace('_soft','_c')
    if os.path.exists(o): continue
    a=np.asarray(Image.open(f).convert('RGB')); Image.fromarray(lock(run(a,BODY,.48,6,edge=.35),a,.6)).save(o); print(o,flush=True)
'''
i=t.index("'room':")+7; j=t.index("',",i) if t[i]=="'" else t.index('",',i)
t=t.replace('enc(ST_ROOM)','enc(ST["room"].replace("plain grey","plain olive green"))')
open('build/hero/paintst.py','w',encoding='utf-8').write(t)
