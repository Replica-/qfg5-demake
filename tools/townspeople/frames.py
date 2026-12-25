"""All animations of a model: list them, or draw every nth frame. frames.py list 37 | frames.py draw <model> <anim> <turn> <count> out.png"""
import sys; A=sys.argv[1:]; R='E:/development/qfg5-demake/'; sys.path[:0]=[R+'tools']
import numpy as np, model3d as M
from PIL import Image,ImageDraw
if A[0]=='list':
    md=M.Model(int(A[1])); print(md.name,'first',md.first,[p[0] for p in md.parts])
    for (k,n) in sorted(k for k in (M.raw('MDL',int(A[1])) and M._files) if k[0]=='ANM' and int(A[1])*100<=k[1]<int(A[1])*100+100):
        mv=M.Moves(n)
        if len(mv.at[0])!=len(md.parts): print(n,mv.name,'other parts'); continue
        d=np.abs(np.diff(mv.at,axis=0)).max((0,2)); print(n,mv.name,mv.frames,'frames; moving:',[md.parts[i][0] for i in np.argsort(-d)[:9] if d[i]>.02])
else:
    m,an,turn,c=map(int,A[1:5]); md=M.Model(m); mv=M.Moves(an); fr=[round(i*mv.frames/c)%mv.frames for i in range(c)]; P=[M.points(md,mv,f) for f in fr]; z=np.concatenate(sum(P,[])); lo,hi=z[:,2].min()-1,z[:,2].max()+1; W=(hi-lo)*.42 if m==37 else (hi-lo)*.46
    cols=min(c,8); s=1900/cols/(2*W); h=round((hi-lo)*s); o=Image.new('RGB',(1900,(h+22)*((c+cols-1)//cols)),(150,140,120)); d=ImageDraw.Draw(o)
    for i,(f,p) in enumerate(zip(fr,P)):
        r=Image.fromarray(np.asarray(M.draw(md,p,turn,s,(-W,lo,W,hi))).clip(0,255).astype('uint8'),'RGBA'); x,y=round(i%cols*1900/cols),i//cols*(h+22); o.paste(r,(x,y+20),r); d.text((x+4,y+2),f'{an} frame {f}',fill='white',font_size=15)
    o.save(A[5]); print(mv.name,mv.frames,'heights',lo,hi)
