"""The breaststroke frames (the user: "these are the correct frames for swimming") made more like the rest of him: each figure of the painted
sheets build/hero/g/swim<p>_model.png is stood upright, enlarged and painted once more with the bodies' recipe.
  python build/hero/swimup.py guide ; (Fooocus's Python) SWIM=up build/hero/swimgpaint.py ; python build/hero/swimup.py join [take] ; python build/hero/asmswimg.py"""
import sys, numpy as np
from PIL import Image
from scipy import ndimage as nd
G='build/hero/g/'; D='build/hero/swimg/'; BG=np.array([112,122,134],float); K=1.5; W,H=384,1024
def guide():
    for p in (0,1):
        a=Image.open(G+f'swim{p}_model.png').convert('RGB')
        for s in (0,1):
            o=Image.new('RGB',(W*3,H),tuple(BG.astype(int)))
            for k in range(3):
                n=s*3+k; c=a.crop((n%2*672,n//2*256,n%2*672+672,n//2*256+256)).rotate(90,expand=True).resize((W,int(672*K)),Image.LANCZOS)
                x=np.asarray(c).astype(float); r,g,b=x[...,0],x[...,1],x[...,2]
                vest=(r>g*1.25)&(r>b*1.4)&(r<215)&(r>70)&(g<150); w=nd.gaussian_filter(vest.astype(float),2)[...,None]; l=x.mean(2,keepdims=True)
                x=x*(1-w)+(l/118*np.array([150,96,62]))*w                          # the leather as dark and brown as when he walks
                o.paste(Image.fromarray(x.clip(0,255).astype('uint8')),(k*W,8))
            o.save(D+f'up{p}{s}.png')
def join(take='50'):
    for p in (0,1):
        a=Image.open(G+f'swim{p}_model.png').convert('RGB')
        for s in (0,1):
            o=Image.open(D+f'upp{p}{s}_{take}.png')
            for k in range(3):
                n=s*3+k; c=o.crop((k*W,8,k*W+W,8+int(672*K))); x=np.asarray(c).astype(float); h=x.shape[0]
                dark=(x.max(2)<95)&(np.abs(x-BG).max(2)>30)&(np.arange(h)[:,None]<.34*h); dark=nd.binary_dilation(dark,iterations=2)     # the painter puts something black into the hands he holds up: skin instead
                skin=(x[...,0]>170)&(x[...,1]>110)&(x[...,2]<170)&(x[...,0]-x[...,2]>40)&~dark
                if dark.any() and skin.any(): i=nd.distance_transform_edt(~skin,return_distances=False,return_indices=True); x[dark]=nd.gaussian_filter(x[i[0],i[1]],(2,2,0))[dark]*.94
                c=Image.fromarray(x.clip(0,255).astype('uint8')).resize((256,672),Image.LANCZOS).rotate(-90,expand=True); a.paste(c,(n%2*672,n//2*256))
        a.save(G+f'swim{p}.png')
if __name__=='__main__': guide() if sys.argv[1]=='guide' else join(*sys.argv[2:])
