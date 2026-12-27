"""The side face when he walks beside the swimmer's. -> build/facecmp.png"""
from PIL import Image, ImageDraw
import numpy as np
R='E:/development/qfg5-demake/'
def walk(f,h=120):
    im=Image.open(R+'art/hero/'+f).convert('RGBA'); a=np.asarray(im)[...,3]>40; t=np.nonzero(a.any(1))[0][0]; xs=np.nonzero(a[t:t+h].any(0))[0]; cx=(xs[0]+xs[-1])//2; return im.crop((cx-80,t-10,cx+80,t+h+20))
def swim(f):
    im=Image.open(R+'art/hero/'+f).convert('RGBA').rotate(-90,expand=True); a=np.asarray(im)[...,3]>40; r=np.nonzero(a.any(0))[0][-1]; ys=np.nonzero(a[:,r-60:r].any(1))[0]; return im.crop((r-84,ys[0]-8,r+12,ys[0]+82))
L=[(walk('3-0-0-0.png'),'walking, side view'),(swim('5-0-0-6.png'),'swimming (frame 6)'),(swim('5-0-0-9.png'),'swimming (frame 9)')]
o=Image.new('RGB',(3*640,680),(70,110,150)); d=ImageDraw.Draw(o)
for i,(c,n) in enumerate(L):
    s=min(620/c.width,630/c.height); c=c.resize((int(c.width*s),int(c.height*s)),Image.LANCZOS); o.paste(c,(i*640+(640-c.width)//2,40),c); d.text((i*640+8,8),n,fill='white')
o.save(R+'build/facecmp.png')
