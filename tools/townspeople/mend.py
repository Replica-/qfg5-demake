"""Clothes after QFG5's own figures, on the chosen paintings: guard's waistcoat, Sibyl's sleeves, townsman's shirt, banker's robe. Writes c_<name>_m.png"""
W='E:/development/qfg5-demake/build/folk/'
import numpy as np
from PIL import Image,ImageDraw,ImageFilter
import scipy.ndimage as nd
F=832/468
def load(n,w): return np.asarray(Image.open(W+f'c_{n}_{w}.png').convert('RGB')).astype(float)
def area(*P):
    q=Image.new('L',(832,1088)); d=ImageDraw.Draw(q)
    for p in P: d.polygon([(x*F,y*F) for x,y in p],fill=255)
    return np.asarray(q)/255.
def dye(a,m,c,li=1.,soft=1.5):
    m=nd.gaussian_filter(m.astype(float),soft)[...,None]; l=a.mean(2,keepdims=True); k=l/np.median(l[m[...,0]>.7]); return a*(1-m)+m*np.clip(np.array(c,float)*(1+(k-1)*li),0,255)
def save(n,a): Image.fromarray(a.clip(0,255).astype('uint8')).save(W+f'c_{n}_m.png')
ground=lambda a,t=24:np.abs(a-np.array([108,132,96])).max(2)>t
# guard: the waistcoat goes on at both sides of the belly
a=load('guard','h'); left=[(150,262),(180,268),(174,296),(170,322),(158,322),(153,296)]; m=area(left,[(468-x,y) for x,y in left])
skin=(a[...,0]>a[...,1]*1.3)&(np.arange(1088)[:,None]<276*F); m*=~skin; s=nd.gaussian_filter(m,1.6)[...,None]; y=np.arange(1088)[:,None,None]/F
a=a*(1-s)+s*np.array((26,104,96))*(1.12-(y-262)/60*.35); save('guard',a)
# Sibyl: no ruled lines, ochre sleeves
a=load('sibyl','d')
for y0,y1 in ((int(222*F),int(238*F)),(int(555*F),int(569*F))):
    o=(a[...,0]>a[...,2]+18); o[:y0]=0; o[y1:]=0; o=nd.binary_dilation(o,iterations=5); o[:y0-4]=0; o[y1+4:]=0
    for x in np.where(o.any(0))[0]:
        v=np.where(o[:,x])[0]; t,b=v[0]-3,v[-1]+3; k=np.linspace(0,1,b-t+1)[:,None]; a[t:b+1,x]=a[t,x]*(1-k)+a[b,x]*k
teal=(a[...,2]>a[...,0]+18)&ground(a); m=area([(148,193),(186,198),(186,240),(176,300),(140,304),(131,240)],[(276,200),(300,193),(329,240),(329,312),(288,320),(258,286),(272,240)])*teal
a=dye(a,m,(172,122,52),.8,2); save('sibyl',a)
# townsman: dark green shirt
a=load('town','h'); r,g,b=(a[...,i] for i in range(3)); m=(r>b+22)&(g>r*.76)&(r>g-6)&ground(a,16)&(np.arange(1088)[:,None]<332*F)&(np.arange(1088)[:,None]>105*F)
m=nd.binary_opening(m,iterations=2); a=dye(a,m,(52,78,46),.9); save('town',a)
# banker: dark purple robe under the green one, no buttons
a=load('banker','b'); r,g,b=(a[...,i] for i in range(3)); X=area([(236,330),(328,330),(348,560),(236,560)]); but=(r>g+30)&(g>b+25)&(X>0)&(np.arange(1088)[:,None]>395*F); but=nd.binary_dilation(but,iterations=7)
i=nd.distance_transform_edt(but,return_distances=False,return_indices=True); q=a[i[0],i[1]]; q=np.stack([nd.gaussian_filter(q[...,c],7) for c in range(3)],-1); s=nd.gaussian_filter(but.astype(float),2)[...,None]; a=a*(1-s)+q*s
r,g,b=(a[...,i] for i in range(3)); m=area([(238,325),(332,325),(350,585),(236,585)])*(r>g+22)*(r>b+14); m=nd.binary_closing(m>0,iterations=3); a=dye(a,m,(70,34,84),.9); save('banker',a)
o=Image.new('RGB',(1890,612))
for j,n in enumerate(('guard','sibyl','banker','town')): o.paste(Image.open(W+f'c_{n}_m.png').resize((468,612),1),(j*472,0))
o.save(W+'look.png')
