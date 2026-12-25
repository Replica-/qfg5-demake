import sys; R='E:/development/qfg5-demake/'; sys.path[:0]=[R+'tools']
import numpy as np, model3d as M
from PIL import Image
md=M.Model(38); w=M.points(md,M.Moves(3801),0); box=(-14,38,16,62)
r,m=M.draw(md,w,24,40,box,mark='Flute'); r=np.asarray(r).clip(0,255).astype('uint8'); m=np.asarray(m); m=m>0 if m.ndim==2 else m.max(2)>0
y,x=np.nonzero(m); print('pipes box',x.min(),y.min(),x.max(),y.max())
for q in range(y.min(),y.max(),max(1,(y.max()-y.min())//10)):
    k=x[y==q]
    if len(k): print(q,k.min(),k.max(),'middle',(k.min()+k.max())/2)
c=np.cov(np.c_[x,y].T); e,v=np.linalg.eigh(c); d=v[:,1]*np.sign(v[1,1]); print('lean of long axis from upright, bottom to the right +: %.1f'%np.degrees(np.arctan2(d[0],d[1])))
a=Image.fromarray(r,'RGBA'); o=Image.new('RGB',(1900,1000),(150,140,120)); a=a.resize((900,int(a.height*900/a.width))); o.paste(a,(0,0),a)
i=Image.open(R+'build/folk/c_sarra_C.png').convert('RGB').crop((240,130,490,400)); o.paste(i.resize((925,999),Image.LANCZOS),(960,0)); o.save(R+'build/folk/look.png')
