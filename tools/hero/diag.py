"""The hero's head turned half to the right (cell 0:4:0), as the same young man as from the front. guide | paint | page"""
import sys,os; R='E:/development/qfg5-demake/build/hero/'; A=ARGS=sys.argv[1:]; W=R+'g/diag/'; os.makedirs(W,exist_ok=True)
import numpy as np
from PIL import Image,ImageDraw
from scipy import ndimage as nd
S=Image.open(R+'st/set_G.png').convert('RGB'); C=384; cell=lambda i: S.crop((i*C,0,i*C+C,C))
if A[0]=='guide':
    o=Image.new('RGB',(C*3,C*2)); [o.paste(cell(i),(i%3*C,i//3*C)) for i in range(6)]; o.save(W+'cells.png')
    cell(0).save(W+'front.png'); a=np.asarray(cell(2)).astype(float); fr=np.asarray(cell(0)).astype(float); y,x=np.mgrid[:C,:C].astype(float); B=lambda cx,cy,sx,sy:np.exp(-((x-cx)/sx)**2-((y-cy)/sy)**2)
    m=Image.new('L',(C,C)); ImageDraw.Draw(m).polygon([(128,120),(160,108),(238,160),(240,180),(236,230),(226,290),(205,305),(180,302),(130,265),(104,235),(100,190)],fill=255); face=np.asarray(m)>0; skin=face&(a[...,0]>a[...,2]*1.12)&~((a[...,2]<a[...,1]*.55)&(a[...,0]>170))
    w=nd.gaussian_filter(skin.astype(float),3)[...,None]; fs=fr[170:300,95:215].reshape(-1,3); tone=np.median(fs,0); l=a.mean(2); med=np.median(l[skin]); n=np.clip(tone.mean()+(l-med)*.5,40,235); q=tone/tone.mean()*n[...,None]; a=a*(1-w)+(q*.75+a*.25)*w
    for cx,cy in ((165,184),(226,173)):                           # calm blue eyes like the front ones
        e=(B(cx,cy,15,8)*.85)[...,None]; a=a*(1-e)+tone*.92*e; e=(B(cx,cy,9,5)*.95)[...,None]; a=a*(1-e)+np.array((205,200,196.))*e; e=(np.clip(1.6-np.hypot(x-cx-2,y-cy)/3.2,0,1))[...,None]; a=a*(1-e)+np.array((86,112,146.))*e; e=(np.clip(1.5-np.hypot(x-cx-2,y-cy)/1.5,0,1))[...,None]; a=a*(1-e)+np.array((38,42,54.))*e
        e=(np.exp(-((y-cy+5-((x-cx)/12)**2*2)/1.8)**2)*(np.abs(x-cx)<13)*.7)[...,None]; a=a*(1-e)+np.array((104,66,48.))*e
    Image.fromarray(a.clip(0,255).astype('uint8')).save(W+'d.png')
elif A[0]=='paint':
    sys.argv=[sys.argv[0],'nothing_']; src=open(R+'paintg.py',encoding='utf-8').read(); src=src[:src.index("for nm,kind,ks in json.load(open(R+'plan.json'))['heads']")]
    exec(compile(src,'paintg','exec'),globals())
    W=R+'g/diag/'; A=ARGS
    f=Image.open(W+'front.png').convert('RGB').crop((0,40,344,384)).resize((224,224),Image.LANCZOS); f.save(W+'ref.png'); REF['front']=ip.preprocess(np.asarray(f),ip_adapter_path=IP)
    NEG=enc("old man, middle aged, wrinkles, stern, angry, smile, grin, dark eyes, brown eyes, hard black shadows, straight hair, bowl cut, helmet hair, afro, tight curls, long hair, beard, photo, 3d render, blurry, text, watermark, deformed face, frame, border")
    H2=enc("gouache painting, 1990s Sierra adventure game VGA portrait, head of a young blond hero man of twenty five, three quarter view turned to the right, soft oval face, straight nose, calm light blue eyes, thick shaggy tousled golden hair with wavy locks over the ear and the nape of the neck, fringe swept across the forehead, clean shaven, lightly tanned skin, even soft light, open white collar, plain grey background, simple soft shading, visible brush strokes, painterly")
    g=Image.open(W+'d.png').convert('RGB').resize((768,768),Image.LANCZOS); a=np.asarray(g)
    for t,(d,s,e,w) in {'a':(.46,6,.3,.6),'b':(.52,1,.3,.7),'c':(.52,6,.25,.7),'d':(.58,3,.2,.75),'e':(.58,6,.2,.75),'f':(.64,1,.15,.8)}.items():
        if len(A)>1 and t not in A[1]: continue
        o=lock(run(a,H2,d,s,edge=e,face=[('front',w)]),a,.4,40); Image.fromarray(o).save(W+f'v_{t}.png'); print(t,flush=True)
