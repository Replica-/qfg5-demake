"""The hero's cels in the colours the game shows them, and as soft enlargements for the painter."""
import sys; sys.path[:0]=['D:/development/qfg5-demake/build/hero']
import numpy as np, frames
from scipy import ndimage as nd
from PIL import Image
BG=(112,122,134); GREEN=(108,132,96); BIG=(23,24,26,27,28)
import functools
@functools.lru_cache(None)
def cel(g,n,l,c):
    """For the painter: without the sparkles of his magic, boots all black, the vest one brown."""
    im=raw(g,n,l,c)
    if (g,n) in ((4,17),(4,49)):
        a=np.asarray(im).copy(); m=dust(im,n==17); i=nd.distance_transform_edt(m,return_distances=False,return_indices=True); a=a[i[0],i[1]]
        L,k=nd.label(a[...,3]>0,np.ones((3,3))); z=nd.sum(L>0,L,range(1,k+1)); a[...,3][L!=1+int(np.argmax(z))]=0; return Image.fromarray(a)
    if g!=3 or n in BIG or n==140: return im
    a=np.asarray(im).copy(); m=sparkles(im) if n in (15,20) else None
    if m is not None and m.any():
        i=nd.distance_transform_edt(m,return_distances=False,return_indices=True); a=a[i[0],i[1]]
        L,k=nd.label(a[...,3]>0,np.ones((3,3))); z=nd.sum(L>0,L,range(1,k+1)); a[...,3][L!=1+int(np.argmax(z))]=0
    def to(x,y): a[(a[...,:3]==x).all(2),:3]=y
    if n!=38: to((15,47,63),(30,30,33)); to((27,75,99),(62,61,64)); to((39,103,139),(104,103,106))
    if n==6: to((147,91,31),(135,87,67)); to((131,75,23),(115,63,51))
    return Image.fromarray(a)
def dust(im,n17=True):
    """QFG4's gold dust: specks away from him, and single gold pixels on him."""
    a=np.asarray(im).astype(int); on=a[...,3]>0; e=np.ones((3,3)); L,k=nd.label(on,e); m=on&(L!=1+int(np.argmax(nd.sum(on,L,range(1,k+1))))); h=a.shape[0]
    y=np.zeros(on.shape,bool)
    for c in ((255,227,119),(219,182,120),(191,131,23)): y|=on&(a[...,:3]==c).all(2)
    y[:int(h*.2)]=False; L,k=nd.label(y); z=nd.sum(y,L,range(1,k+1)) if k else []; skin=on&(a[...,:3]==(199,148,91)).all(2)
    for i in range(1,k+1):
        w=L==i
        if z[i-1]<=(3 if n17 else 0) and not (nd.binary_dilation(w)&skin).any(): m|=w
    L,k=nd.label(on&~m,e); return m|(on&~m&(L!=1+int(np.argmax(nd.sum(on,L,range(1,k+1))))))
def green(im):
    a=np.asarray(im).astype(int); return (a[...,3]>0)&((a[...,:3]==(59,255,59)).all(2)|(a[...,:3]==(187,255,247)).all(2))
def sparkles(im):
    """The pixels that are sparkles: very light yellow, and what hangs together with it but is not hair."""
    a=np.asarray(im).astype(int); on=a[...,3]>0; is_=lambda *c:on&(a[...,:3]==c).all(2); e=np.ones((3,3)); hair=is_(219,183,87)|is_(235,203,103)|is_(199,159,71)|is_(183,135,55)
    y=is_(255,251,187)|is_(255,231,123); L,k=nd.label(y,e); m=np.zeros(on.shape,bool)
    for i in range(1,k+1):
        w=L==i; near=(nd.binary_dilation(w,e)&hair).sum()
        if near<=1+.13*w.sum(): m|=w
    m|=is_(255,251,187); gold=(y|hair)&~m; thick=nd.binary_dilation(nd.binary_erosion(np.pad(gold,2),np.ones((2,2))),np.ones((2,2)),origin=-1)[2:-2,2:-2]; m|=y&~thick; L,k=nd.label(on,e); z=nd.sum(on,L,range(1,k+1))
    for i in range(1,k+1):
        if z[i-1]<z.max()*.05: m|=L==i
    # their white rays
    ray=nd.binary_dilation(m)&(is_(255,255,255))&(nd.uniform_filter((on&(a[...,:3].min(2)>200)).astype(float),5)<.3); return m|ray
@functools.lru_cache(None)
def raw(g,n,l,c):
    pal,L=frames.view(g,n); w,h,dx,dy,sk,px=L[l][1][c]; a=np.frombuffer(bytes(px[:w*h]),np.uint8).reshape(h,w); P=np.array(pal,int).copy(); clear=(P[:,0]<40)&(P[:,1]>200)&(P[:,2]>150)&(P[:,2]<230)&(g==4)
    for q in P:
        r,gg,b=q
        if g==3 and gg>=r and r*5>b*6: k=gg*21//20; q[:]=(k*19//25,min(k,255),min(k*27//25,255))
        if g==4 and r>140 and r*10>=gg*17 and gg>b and b*5>r*2: q[:]=(r*7//10,gg*4//5,b*4//5)
        elif g==4 and r>175 and gg>r*.45 and gg<r*.8 and b>gg*.55 and b<gg*.98: q[:]=(r,min(255,int(gg*1.07)),int(b*.92))   # less pink skin
    al=np.where((a==sk)|clear[a],0,255)
    return Image.fromarray(np.concatenate([P[a],al[...,None]],2).astype('uint8'))
def soft(im,sx,sy,m=3,bg=None):
    """On the grey ground with m pixels around."""
    f=Image.new('RGB',(im.width+2*m,im.height+2*m),bg or BG); f.paste(im,(m,m),im); return f.resize((round(f.width*sx),round(f.height*sy)),Image.BICUBIC)
def split(im,big=False):
    """The far leg clearly darker than the near one, as QFG3 shades them, so that the painter cannot take one for the other."""
    a=np.asarray(im).astype(float).copy(); r,g,b=a[...,0],a[...,1],a[...,2]; l=a[...,:3].max(2); t=(a[...,3]>0)&(b>r+8)&(g>=r)&(b<g*1.3)&(l>40)&(l<200); t[:int(a.shape[0]*.4)]=False
    k=np.clip((l-88)/(150-88),0,1); f=.66+.42*k; a[...,:3]=np.where(t[...,None],a[...,:3]*f[...,None],a[...,:3]); return Image.fromarray(a.clip(0,255).astype('uint8'))
def plate(im):
    """The armour's shading made stronger, so that its moulded chest plates are seen."""
    a=np.asarray(im).astype(float).copy(); r,g,b=a[...,0],a[...,1],a[...,2]; t=(a[...,3]>0)&(r-b>28)&(r<182)&(g<r*.72); t[:int(min(a.shape[0]*.12,8))]=False
    f=np.interp(r,[80,105,125,142,162,180],[.62,.74,.9,1.06,1.17,1.2]); a[...,:3]=np.where(t[...,None],a[...,:3]*f[...,None],a[...,:3]); return Image.fromarray(a.clip(0,255).astype('uint8'))
def every():
    for (g,n),ls in sorted(frames.used().items()):
        L=frames.view(g,n)[1]
        for l in sorted(ls):
            if l<len(L) and not L[l][0]:
                for c in range(len(L[l][1])): yield (g,n,l,c)
