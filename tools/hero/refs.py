"""Head references: QFG3 sitting and battle, QFG1 and QFG2 portraits, on the plain grey."""
import sys; sys.path[:0]=['tools','build/chooser','build/buttons']
import sci,pics
import numpy as np
from PIL import Image,ImageFilter
BG=(112,122,134)
g1=sci.Game(r'D:\Games\Quest for Glory (VGA)'); b1=sci.palette(g1.read(sci.PALETTE,999))
def cel(g,b,n,l,c):
    v=g.read(0,n); po,L=sci.view(v,g.sci32); pl=sci.palette(v[po:],b) if po else b; w,h,_,_,sk,px=L[l][1][c]
    im=Image.new('RGB',(w,h)); im.putdata([BG if p==sk else tuple(pl[p]) for p in px[:w*h]]); return im
def up(im):
    s=max(im.size); q=Image.new('RGB',(s,s),BG); q.paste(im,((s-im.width)//2,(s-im.height)//2))
    return q.resize((448,448),Image.BICUBIC).filter(ImageFilter.GaussianBlur(448/s*.35)).resize((224,224),Image.LANCZOS)
a=cel(pics.g,pics.base,42,1,2); b=cel(pics.g,pics.base,23,0,0)
R={'q3s':up(a.crop((36,0,64,24))),'q3b':up(b.crop((38,24,66,50))),'q1':up(cel(g1,b1,503,1,0).crop((20,2,88,72))),'q2':Image.open('build/hero/face_ref.png').convert('RGB')}
o=Image.new('RGB',(4*226,224))
for i,(k,im) in enumerate(R.items()): im.save(f'build/hero/ref_{k}.png'); o.paste(im,(i*226,0))
o.save('build/hero/refs.png')
