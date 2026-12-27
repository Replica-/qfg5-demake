# battle, other weapons and the swimmer in style D: the same drawing, D's leather and green trousers, a little softer. tint.py <loop> ...
import sys,os,glob; import numpy as np, scipy.ndimage as nd
from PIL import Image
g=lambda x,r:np.stack([nd.gaussian_filter(x[...,c],r) for c in range(x.shape[2])],2)
def brown(a):
    r,gg,b=a[...,0],a[...,1],a[...,2]; m=(r-gg>16)&(r-b>20)&(r<205)&(gg<r*.76)&(b<r*.72)&(gg-b<48); return m
def leather(a,on,big):   # the vest: large brown pieces, not hands, shield or belt buckle
    m=nd.binary_opening(brown(a)&on,iterations=2); l,n=nd.label(m); z=nd.sum(m,l,range(1,n+1)); return np.isin(l,[i+1 for i,v in enumerate(z) if v>big*z.max()])
def olive(a,on,far):
    r,gg,b=(a[...,i] for i in range(3)); y=(r*77+gg*151+b*28)/256; k=np.clip((b-r-6)/14,0,1)*(gg>=r-4)*np.clip((225-y)/20,0,1)*far; k=nd.gaussian_filter(k,1)*on; return np.dstack([r+(y*.98-r)*k,gg+(y*1.07-gg)*k,b+(y*.42-b)*k])
TO=np.array([137.,86,70])   # D's leather on the walking frames
def do(f):
    p=np.asarray(Image.open(f).convert('RGBA')).astype(float); a,al=p[...,:3],p[...,3]; on=al>60; h,w=al.shape; r,gg,b=a[...,0],a[...,1],a[...,2]
    sw=os.path.basename(f)[0]=='5'; blade=on&(b>r+55)&(b>150)&(not sw); cloth=on&(b>r+9)&(b<=150); l,n=nd.label(nd.binary_dilation(blade,iterations=2)); hit=nd.sum(nd.binary_dilation(cloth,iterations=1)&nd.binary_dilation(blade,iterations=4)&~nd.binary_dilation(blade,iterations=2),nd.grey_dilation(l,size=(5,5)),range(1,n+1)) if n else []; ring=nd.sum(nd.binary_dilation(blade,iterations=4)&~nd.binary_dilation(blade,iterations=2),nd.grey_dilation(l,size=(5,5)),range(1,n+1)) if n else []; blade&=~np.isin(l,[i+1 for i in range(n) if hit[i]>.7*max(1,ring[i])]); far=~nd.binary_dilation(blade,iterations=max(2,h//60)); 
    m=leather(a,on,.12); cy=nd.center_of_mass(m)[0] if m.any() else h*.4; t=on&(b>r+10)&(gg>=r-4)&far; t=nd.binary_opening(t,iterations=1); l,n=nd.label(t); z=nd.sum(t,l,range(1,n+1)); c=nd.center_of_mass(t,l,range(1,n+1)); t=np.isin(l,[i+1 for i in range(n) if z[i]>.3*max(z[j] for j in range(n) if c[j][0]>cy or n==1) and c[i][0]>cy]) if n and any(c[j][0]>cy for j in range(n)) else np.zeros_like(t)
    o=olive(a,on,((np.arange(h)[:,None]>cy)&nd.binary_dilation(nd.binary_opening((b>r+28)&on,iterations=1),iterations=9,mask=(b>r+3)&on)&on if sw else nd.binary_dilation(nd.binary_closing(np.pad(t,12),iterations=8)[12:-12,12:-12],iterations=4))&far)   # the trousers alone, no steel
    if m.any():
        i=nd.distance_transform_edt(~on,return_indices=True,return_distances=False); q=nd.gaussian_filter(nd.binary_closing(m,iterations=2)*1.,1.5); q*=nd.gaussian_filter(brown(g(a,1))*1.,1); mean=a[m].mean(0); L=lambda x:x@np.array([.3,.59,.11]); k=TO/L(TO); lum=L(o)*(L(TO)/L(mean))**.5; t=lum[...,None]*k; o=o+(t-o)*(q*.75)[...,None]
    pre=o*al[...,None]/255; s=g(pre,1.1); sa=nd.gaussian_filter(al/255,1.1); s=s/np.maximum(sa,.02)[...,None]; soft=.45*nd.gaussian_filter((nd.binary_erosion(on,iterations=2)&~nd.binary_dilation(blade,iterations=2))*1.,1.5); top=np.zeros((h,w)); 
    hair=on&(r>150)&(gg>105)&(b<130)&(r-b>70); hy=nd.binary_dilation(hair,iterations=max(3,h//40)); soft*=1-nd.gaussian_filter(hy*1.,2); o=o+(s-o)*soft[...,None]
    return Image.fromarray(np.dstack([o,al]).clip(0,255).astype('uint8'))
if __name__=='__main__':
    for d in ('art/hero/d','dist/hero/d'): os.makedirs(d,exist_ok=True)
    for L in sys.argv[1:]:
        for f in glob.glob(f'art/hero/{L}-*.png'):
            if f[:-4].split('-')[-1].isdigit(): im=do(f.replace('\\','/')); [im.save(d+'/'+os.path.basename(f)) for d in ('art/hero/d','dist/hero/d')]
