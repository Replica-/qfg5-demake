"""python build/hero/beltpage.py out.png folder [keys]: belts before and after, in pairs"""
import sys,numpy as np; sys.path.insert(0,'build/hero'); from PIL import Image,ImageDraw; import beltclean as B
n_=0; K=sys.argv[3:] or open(sys.argv[2]+'/list.txt').read().split(); n=4; w,h=110,80; k=min(3.4,3.4); W,Hh=int(w*1.75),int(h*1.75); o=Image.new('RGB',(n*(2*W+10),-(-len(K)//n)*(Hh+20)),(30,30,30)); d=ImageDraw.Draw(o)
for i,q in enumerate(K):
    s=Image.open(B.KEEP+q+'.png').convert('RGBA'); f=B.find(np.asarray(s).astype(float)); x,y=i%n*(2*W+10),i//n*(Hh+20); d.text((x+4,y+3),q,fill='white')
    for j,p in enumerate((B.KEEP,sys.argv[2]+'/')):
        a=Image.open(p+q+'.png').convert('RGBA'); c=Image.new('RGB',a.size,(108,132,96)); c.paste(a,(0,0),a); cx,cy=f[0],f[1]; o.paste(c.crop((int(cx-w/2),int(cy-h/2),int(cx+w/2),int(cy+h/2))).resize((W,Hh),3),(x+j*(W+2),y+18))
o.save(sys.argv[1]); print(o.size)
