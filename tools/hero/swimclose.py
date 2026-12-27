"""All twelve swimming heads, large, lying as the game shows them, on a dark and a light ground. swimclose.py [tilt] -> build/swimclose_a.png, _b.png"""
import sys
from PIL import Image, ImageDraw
import numpy as np
R='E:/development/qfg5-demake/'; T=sys.argv[1] if len(sys.argv)>1 else '0'
for tag,ns,bg in (('a',range(6),(24,40,30)),('b',range(6,12),(200,205,215))):
    o=Image.new('RGB',(3*560,2*480),bg); d=ImageDraw.Draw(o)
    for i,n in enumerate(ns):
        im=Image.open(R+f'art/hero/5-{T}-0-{n}.png').convert('RGBA').rotate(-90+int(T),expand=True,resample=Image.BICUBIC); a=np.asarray(im)[...,:3].astype(int); al=np.asarray(im)[...,3]
        y,x=np.nonzero((a[...,0]>190)&(a[...,1]>140)&(a[...,2]<120)&(al>200)); cx,cy=int(np.median(x)),int(np.median(y)); c=im.crop((cx-62,cy-40,cx+50,cy+56)).resize((560,480),Image.LANCZOS); o.paste(c,(i%3*560,i//3*480),c); d.text((i%3*560+6,i//3*480+4),str(n),fill='red')
    o.save(R+f'build/swimclose_{tag}.png')
