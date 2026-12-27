# step 4 for the other poses, after wc3.py: scraps of ground beside the hair go (greenish and outside the older picture's outline); the older head on OLD. wc4.py <out folder> frame..
import sys,os,numpy as np, scipy.ndimage as nd
from PIL import Image
OLD={'4-53-0-4','4-53-0-5','4-53-0-6','4-53-0-7','4-53-0-8','4-56-0-0','4-56-0-8'}
rd=lambda p:np.asarray(Image.open(p).convert('RGBA')).astype(np.float32)
src='build/hero/after_wc3/'; out=sys.argv[1]; os.makedirs(out,exist_ok=True)
for k in sys.argv[2:]:
    a=rd(src+k+'.png'); b=np.asarray(Image.open(f'art/hero/{k}.png').convert('RGBA').resize(a.shape[1::-1],Image.LANCZOS)).astype(np.float32)
    if a.shape!=b.shape: print('SIZE',k,a.shape,b.shape); continue
    r,g,bl=(b[...,i] for i in range(3)); al=b[...,3]>128
    hair=al&(r>165)&(g>115)&(bl<140)&(r-bl>70)&(r-g>14)&(g>r*.7); l,n=nd.label(nd.binary_opening(hair,iterations=4))
    if not n: print('no hair',k); continue
    z=nd.sum(hair,l,range(1,n+1)); hair=l==1+int(np.argmax(z)); zone=nd.binary_dilation(hair,iterations=44)
    inside=nd.binary_dilation(nd.binary_closing(np.pad(al,12),iterations=6)[12:-12,12:-12],iterations=1); R,G,B,A=(a[...,i] for i in range(4))
    bad=zone&~inside&(A>0)&(G>R-14); left=(A>40)&~bad; l,n=nd.label(left)
    if n: lone=[i+1 for i,(v,t) in enumerate(zip(nd.sum(left,l,range(1,n+1)),nd.sum(left&inside,l,range(1,n+1)))) if t<.3*v and v<900]; bad|=np.isin(l,lone)&zone
    bad=nd.binary_dilation(bad,iterations=2)&zone&~inside; w=np.clip(nd.gaussian_filter(bad*1.,1),0,1); w=np.where(bad,1,w*(~inside)); a[...,3]=A*(1-w)
    if k in OLD:
        o=np.asarray(Image.open(f'build/hero/before_wc3/{k}.png').convert('RGBA').resize(a.shape[1::-1],Image.LANCZOS)).astype(np.float32); s=(o[...,0]-o[...,2]>24)&(o[...,0]>62)&(o[...,3]>128); hh=hair|(s&nd.binary_dilation(hair,iterations=22)); hh=nd.binary_dilation(nd.binary_closing(np.pad(hh,12),iterations=6)[12:-12,12:-12],iterations=5); w=nd.gaussian_filter(hh*1.,2)[...,None]
        A2=a[...,3:]*(1-w)+o[...,3:]*w; a=np.dstack([(a[...,:3]*a[...,3:]*(1-w)+o[...,:3]*o[...,3:]*w)/np.maximum(A2,1),A2])
    c=int((a[...,3]<A-60).sum()); Image.fromarray(a.clip(0,255).round().astype('uint8')).save(f'{out}/{k}.png')
    if c>150: print(k,c)
