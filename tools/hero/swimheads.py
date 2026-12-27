"""Head and shoulders of the twelve swimming frames, lying as in the game: build/swimheads.png"""
from PIL import Image; import numpy as np, sys
R='E:/development/qfg5-demake/'; t=sys.argv[1] if len(sys.argv)>1 else '0'
o=Image.new('RGB',(6*270,2*270),(70,110,150))
for n in range(12):
    a=Image.open(R+'art/hero/5-%s-0-%d.png'%(t,n)).rotate(-90,expand=True); x=np.asarray(a).astype(int)
    y,xx=np.nonzero((x[...,3]>200)&(x[...,0]>200)&(x[...,1]>160)&(x[...,2]<110)); cx,cy=int(np.median(xx)),int(np.median(y))
    c=a.crop((cx-75,cy-35,cx+35,cy+75)).resize((270,270),Image.LANCZOS); o.paste(c,(n%6*270,n//6*270),c)
o.save(R+'build/swimheads.png')
