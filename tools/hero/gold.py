"""One set of golds for his hair in every pose, on hair only: where the sprite has hair and the paint is hair-coloured."""
import numpy as np
from PIL import Image,ImageFilter
from scipy import ndimage as nd
GOLD=np.array([[96,62,18],[150,100,30],[196,142,46],[222,172,62],[240,198,84],[250,216,112],[255,234,156]],float); GL=GOLD@[.3,.59,.11]
def hairlike(a,k,j): r,g,b=a[...,0],a[...,1],a[...,2]; return (r>80)&(g>r*k)&(g<r*.97)&(b<g*j)
def gold(a,src,reach=14):
    a=a.astype(float); s=src.astype(float); near=nd.binary_dilation(nd.binary_opening(hairlike(s,.66,.66),iterations=3),iterations=reach)
    m=hairlike(a,.67,.60)&near; m=nd.binary_closing(nd.binary_opening(m,iterations=1),iterations=2); L,n=nd.label(m)
    if n: sz=nd.sum(m,L,range(1,n+1)); m=np.isin(L,1+np.nonzero(sz>=max(300,sz.max()*.02))[0])
    w=nd.gaussian_filter(m.astype(float),1.3)[...,None]; l=a@[.3,.59,.11]
    if m.sum()>200: lo,hi=np.percentile(l[m],(8,92)); l=np.clip(112+(l-lo)/max(20,hi-lo)*100,60,235)
    return (a*(1-w)+np.stack([np.interp(l,GL,GOLD[:,k]) for k in range(3)],-1)*w).clip(0,255).astype('uint8')
def sheet(nm,C=384):
    a=np.asarray(Image.open(f'build/hero/raw/{nm}.png').convert('RGB')); s=np.asarray(Image.open(f'build/hero/sheets/{nm}.png').convert('RGB')); o=a.copy()
    for y in range(0,a.shape[0],C):
        for x in range(0,a.shape[1],C): o[y:y+C,x:x+C]=gold(a[y:y+C,x:x+C],s[y:y+C,x:x+C])
    Image.fromarray(o).save(f'build/hero/heads/{nm}.png')
