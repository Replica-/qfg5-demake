# scraps of the painter's grey-green ground at the edge of a finished picture. ground.py <loop> ... mends those in art/hero/d
import sys,glob,os; import numpy as np, scipy.ndimage as nd
from PIL import Image
def scraps(c,al,keep=None):   # c: colours, al: 0..1
    r,g,b=(nd.gaussian_filter(c[...,i].astype(np.float32),.8) for i in range(3)); q=(g-r>8)&(g-b>4)&(g>62)&(g<165)&(r-b<34)&(al>.05)
    if keep is not None: q&=~keep
    h=nd.binary_opening((r>165)&(g>115)&(b<150)&(r-b>60)&(g>r*.68)&(al>.5),iterations=4); l,n=nd.label(h); zone=np.zeros(al.shape,bool)
    if n: z=nd.sum(h,l,range(1,n+1)); h=l==1+int(np.argmax(z)); ys,xs=np.where(h); d=int(.45*max(np.ptp(ys),np.ptp(xs)))+6; zone[max(0,ys.min()-d):ys.max()+d,max(0,xs.min()-d*2):xs.max()+d*2]=True
    thick=nd.binary_opening(q&(r-b<14)&(g-b>10),iterations=4); q=(q&zone)|thick
    out=np.pad(al<.3,3,constant_values=True); t=np.pad(nd.binary_dilation(q)&(al>.05)&((g-r>2)&(g-b>0)&(r-b<40)&(zone|thick)),3); l,n=nd.label(t); z=nd.sum(np.pad(q,3),l,range(1,n+1)); e=set(np.unique(l[nd.binary_dilation(out,iterations=3)]))-{0}
    return np.isin(l,[i for i in e if z[i-1]>12])[3:-3,3:-3]
def clear(c,al,q):
    if not q.any(): return c,al
    a=al*(1-np.clip(nd.gaussian_filter(q*1.,.8)*1.7,0,1)); core=(al>.9)&~nd.binary_dilation(q,iterations=2); i=nd.distance_transform_edt(~core,return_indices=True)[1]; near=nd.binary_dilation(q,iterations=3)[...,None]
    return np.where(near,c[i[0],i[1]],c),a
if __name__=='__main__':
    for L in sys.argv[1:]:
        for f in glob.glob(f'art/hero/d/{L}-*.png'):
            u=np.asarray(Image.open(f)).astype(np.float32); q=scraps(u[...,:3],u[...,3]/255); c,a=clear(u[...,:3],u[...,3]/255,q)
            if q.sum()>12: im=Image.fromarray(np.dstack([c,a*255]).clip(0,255).astype('uint8')); [im.save(f'{D}/{os.path.basename(f)}') for D in ('art/hero/d','dist/hero/d')]; print(os.path.basename(f),int(q.sum()))
