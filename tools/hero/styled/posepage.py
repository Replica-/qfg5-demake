# posepage.py out.png loop..: sprite, current, D of every frame
import sys,glob
from PIL import Image,ImageDraw
Z=.2; rows=[]
for L in sys.argv[2:]:
    fs=sorted(glob.glob(f'build/klein/pose/{L}/size*.json'),key=lambda f:int(f[:-5].rsplit('size',1)[1])); r=[]
    for f in fs:
        n=f[:-5].rsplit('size',1)[1]; ims=[Image.open(f'build/klein/pose/{L}/{k}{n}.png').convert('RGB') for k in ('src','now')]; W,H=ims[0].size; o=Image.new('RGB',(W,H),(205,90,205))
        try: p=Image.open(f'art/hero/d/{L}-{n}.png'); z=(W-48-0)/p.width; p=p.resize((round(p.width*15.385/8),round(p.height*18.46/9.6)),1); o.paste(p,(24,24),p)
        except FileNotFoundError: pass
        r.append([i.resize((round(W*Z*1.2),round(H*Z*1.2)),1) for i in ims+[o]])
    rows.append((L,r))
W=max(sum(c[0].width for c in r) for _,r in rows); H=sum(3*max(c[0].height for c in r)+14 for _,r in rows); S=Image.new('RGB',(W,H),(50,50,50)); d=ImageDraw.Draw(S); y=0
for L,r in rows:
    d.text((2,y),L); y+=14; h=max(c[0].height for c in r); x=0
    for c in r:
        for i,im in enumerate(c): S.paste(im,(x,y+i*h))
        x+=c[0].width
    y+=3*h
S.save(sys.argv[1]); print(S.size)
