"""QFG3's large battle hero fades out below the thighs. For the painter the trousers go on down instead; the fade is put back afterwards."""
import sys; sys.path[:0]=['build/hero']
import numpy as np, src
from PIL import Image
def legs(key):
    """The sprite with whole trousers, and how much of each row of them is left (1 above, 0 at the bottom); None if there is no fade."""
    im=src.cel(*key); a=np.asarray(im).astype(int).copy(); h,w=a.shape[:2]; r,g,b,al=[a[...,i] for i in range(4)]; l=a[...,:3].max(2)
    tr=(al>0)&(b>=r+4)&(g>=r)&(l<190)&(b<g*1.35); tr[:int(h*.55)]=False
    if tr.sum()<30: return im,None
    cols=np.nonzero(tr.sum(0)>=2)[0]; rows=np.nonzero((tr).sum(1)>=4)[0]; top,bot=rows.min(),h-1; dark=(al>0)&(l<62); start=h
    for y in range(h-1,top,-1):   # the first row from which on the legs are mostly dark
        n=((al>0)[y,cols[0]:cols[-1]+1]).sum(); 
        if n and (tr[y]&(l[y]>=62)).sum()>n*.45: start=y+1; break
    for x in range(cols[0],cols[-1]+1):
        ys=np.nonzero(tr[:,x]&(l[:,x]>=50))[0]
        if not len(ys): continue
        last=ys.max(); c=a[max(0,last-1),x,:3] if tr[max(0,last-1),x] else a[last,x,:3]
        if last>=start-6: a[last+1:,x,:3]=c; a[last+1:,x,3]=255
    return Image.fromarray(a.astype('uint8')),start
if __name__=='__main__':
    ks=[k for k in src.every() if k[1] in src.BIG]; print(len(ks)); o=Image.new('RGB',(1700,900),(96,110,96)); x=y=4; rh=0; seen=set()
    for k in ks:
        t=(src.cel(*k).tobytes()); 
        if t in seen: continue
        seen.add(t); im,s=legs(k); h=im.height; c0=src.cel(*k); z=2
        for q in (c0,im):
            q=q.crop((0,int(h*.5),q.width,h)); q=q.resize((q.width*z,int(q.height*z*1.2)),0)
            if x+q.width>1696: x=4; y+=rh+4; rh=0
            o.paste(q,(x,y),q); x+=q.width+(3 if q is c0 else 3); rh=max(rh,q.height)
        x+=10; print(k[1:],h,s,end='; ')
    o.save('build/hero/look.png')
