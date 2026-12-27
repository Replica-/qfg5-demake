# the heroes of the choosing screen and the pixel-size pictures with other weapons, trousers in green
import sys,glob,os; sys.path[:0]=['build/klein']; import numpy as np, scipy.ndimage as nd, tint
from PIL import Image
def save(im,f): [im.save(d+'/'+os.path.basename(f)) for d in ('art/hero/d','dist/hero/d')]
for f in glob.glob('art/hero/[6789]-0-0-*p.png'):
    p=np.asarray(Image.open(f).convert('RGBA')).astype(float); r,g,b=(p[...,i] for i in range(3)); y=np.arange(len(p))[:,None]; k=(p[...,3]>60)&(b>r*1.2)&(g>=r)&(b<g*1.2)&(b<200)&(y>.55*len(p)); k=nd.binary_opening(np.pad(k,2),iterations=1)[2:-2,2:-2] if k.any() else k
    q=p.copy(); q[...,0]=np.where(k,g*.9,r); q[...,1]=np.where(k,g*.95,g); q[...,2]=np.where(k,g*.33,b); save(Image.fromarray(q.clip(0,255).astype('uint8')),f)
if len(sys.argv)>1: sys.exit()
for f in glob.glob('art/hero/3-140-*.png'):
    if not f[:-4].split('-')[-1].isdigit(): continue
    p=np.asarray(Image.open(f).convert('RGBA')).astype(float); a,al=p[...,:3],p[...,3]; on=al>60; r,g,b=a[...,0],a[...,1],a[...,2]; h=len(a)
    y=(r*77+g*151+b*28)/256; seed=nd.binary_opening(on&(b>r+18)&(g>=r)&(b<245)&(np.arange(h)[:,None]>.45*h),iterations=7); l,n=nd.label(seed)   # 7: wider than a sword
    if n: z=nd.sum(seed,l,range(1,n+1)); seed=np.isin(l,[i+1 for i,v in enumerate(z) if v>.05*z.max()])
    t=nd.binary_dilation(seed,iterations=45,mask=on&(b>r+1)&(b>g-6)&(y>28)&(np.arange(h)[:,None]>(.36 if '3-140-2' in f else .43)*h)); k=nd.gaussian_filter(t*1.,1.2)*on; o=np.dstack([r+(y*.98-r)*k,g+(y*1.07-g)*k,b+(y*.42-b)*k])
    save(Image.fromarray(np.dstack([o,al]).clip(0,255).astype('uint8')),f)
