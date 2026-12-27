import sys; sys.path[:0]=['build/klein']
import numpy as np, scipy.ndimage as nd
from PIL import Image
from faithsheet import K,H,G
I='C:/development/ComfyUI_windows_portable/ComfyUI/input/'; y=np.arange(1024)[:,None]
g=lambda x,r:np.stack([nd.gaussian_filter(x[...,c],r) for c in range(3)],2)
rd=lambda p:np.asarray(Image.open(p).convert('RGB').resize((704,1024),1)).astype(float)
def leather(x):
    v=x.mean(2); m=(x[...,0]-x[...,1]>22)&(x[...,0]-x[...,2]>30)&(v<128)&(y>185)&(y<495); m=nd.binary_opening(m,iterations=3); l,n=nd.label(m); z=nd.sum(m,l,range(1,n+1)); return np.isin(l,[q+1 for q in range(n) if z[q]>900])
def deepen(x,k,r,q):   # the sprite's light and dark on the leather, compared within the leather only
    t=rd(H+f'trace_{k}.png'); m=nd.binary_erosion(leather(t)&leather(g(x,2)),iterations=2); w=nd.gaussian_filter(m*1.,3)[...,None]
    n=lambda p:g(p*m[...,None],r)/np.maximum(nd.gaussian_filter(m*1.,r),.05)[...,None]
    return (x+(n(t)-n(x))*q*w).clip(0,255)
if __name__=='__main__':
    for k in K: Image.fromarray(deepen(rd(H+f't2_{k}_lay.png'),k,5,.9).astype('uint8')).save(I+f'qfgdeep_{k}.png')
