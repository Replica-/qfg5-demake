"""python build/hero/chestfrom.py picture x0,x1,y_shoulder,y_belt out_folder keys...: the vest that Stable Diffusion painted by itself (build/cuirass_sd) in the hero's browns on his front frames, fitted from edge to edge and shoulder to belt.
From build/front_before; the result is the layout for chestsd.py."""
import sys,os; os.environ['SRC']='E:/development/qfg5-demake/build/front_before/'; sys.path[:0]=['E:/development/qfg5-demake/build/hero']
import numpy as np; from PIL import Image; from scipy import ndimage as nd
from chestsd import leather
G=nd.gaussian_filter; NU,NV=241,240
def rim(on,top,belt):
    ys=np.arange(int(top),int(belt)); L=np.array([(np.nonzero(on[y])[0][[0,-1]] if on[y].any() else (np.nan,np.nan)) for y in ys],float); ok=~np.isnan(L[:,0]); L=np.stack([np.interp(ys,ys[ok],L[ok,i]) for i in (0,1)],1)
    return ys,*(nd.gaussian_filter1d(nd.median_filter(L[:,i],9,mode='nearest'),3,mode='nearest') for i in (0,1))
def source(path,box):
    a=np.asarray(Image.open(path).convert('RGB')).astype(float); x0,x1,y0,y1=box; r,g,b=a[...,0],a[...,1],a[...,2]; on=(g>b*1.35)&(g>r*.86)&(r>b*1.25)&(a.max(2)<190); on[:, :x0]=on[:,x1:]=False; on[:y0]=on[y1:]=False
    on=nd.binary_opening(on,iterations=3); L,k=nd.label(on); on=L==1+int(np.argmax(nd.sum(on,L,range(1,k+1)))); on=nd.binary_erosion(nd.binary_closing(on,iterations=6),iterations=5); ys,l,q=rim(on,y0,y1)
    v=np.linspace(0,len(ys)-1,NV); u=np.linspace(0,1,NU); yy=y0+v[:,None]+0*u; xx=np.interp(v,range(len(ys)),l)[:,None]*(1-u)+np.interp(v,range(len(ys)),q)[:,None]*u
    k=(nd.map_coordinates(on.astype(float),[yy,xx],order=1)>.95).astype(float); c=nd.map_coordinates(G(a.mean(2),2),[yy,xx],order=1)*k; out=np.zeros_like(c); left=np.ones_like(c)
    for sg in (.8,4,10,25,60): w=G(k,sg); have=np.clip(w/(.6 if sg==.8 else .05),0,1)*left; out+=G(c,sg)/np.maximum(w,1e-6)*have; left-=have
    out/=np.maximum(1-left,1e-3); return out.argsort(axis=None).argsort().reshape(out.shape)/out.size      # 0 the darkest place, 1 the lightest
if __name__=='__main__':
    box=tuple(int(q) for q in sys.argv[2].split(',')); T=source(sys.argv[1],box); Image.fromarray((T*255).astype('uint8')).save('build/chest_source.png'); O=sys.argv[3]+'/'; os.makedirs(O,exist_ok=True)
    m7=np.asarray(Image.open(os.environ['SRC']+'3-0-2-7.png').convert('RGBA')).astype(float); on,_=leather(m7); px=m7[nd.binary_erosion(on,iterations=3)][:,:3]; ramp=px[np.argsort(px.mean(1))]; ramp=np.stack([nd.uniform_filter1d(ramp[:,z],len(ramp)//15,mode='nearest') for z in range(3)],-1)      # his own browns, dark to light
    for key in sys.argv[4:]:
        a=np.asarray(Image.open(os.environ['SRC']+key+'.png').convert('RGBA')).astype(float); m,bt=leather(a); ys,xs=np.nonzero(m); top=ys.min(); Y,l,q=rim(m,top,bt-1); yy,xx=np.mgrid[0:a.shape[0],0:a.shape[1]].astype(float)
        t=nd.map_coordinates(T,[np.clip((yy-top)/(bt-top),0,1)*(NV-1),np.clip((xx-np.interp(yy,Y,l))/np.maximum(np.interp(yy,Y,q)-np.interp(yy,Y,l),1),0,1)*(NU-1)],order=1); new=ramp[(np.clip(t,0,.999)*len(ramp)).astype(int)]; new=np.stack([G(new[...,z],.7) for z in range(3)],-1)
        f=np.clip(G(nd.binary_dilation(m,iterations=1).astype(float),.8),0,1)*(yy<bt)*(a[...,3]>200); skin=(a[...,0]>185)|(a[...,:3].min(2)>135); f=f*~skin; a[...,:3]=a[...,:3]*(1-f[...,None])+new*f[...,None]; Image.fromarray(a.clip(0,255).astype('uint8'),'RGBA').save(f'{O}{key}_layout.png')
