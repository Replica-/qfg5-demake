import numpy as np, scipy.ndimage as nd
from PIL import Image,ImageDraw,ImageFont
T='build/title/klein/'; Z=2; W,H=856*Z,480*Z; ld=lambda p,s:np.asarray(Image.open(p).convert('RGB').resize(s,1)).astype(float)
menu=ld('art/title.png',(W,H)); g=ld(T+'G_00001_.png',(490*Z,200*Z)); y0,x0=16*Z,190*Z; sl=np.s_[y0:y0+200*Z,x0:x0+490*Z]
def edge(h,w,r=26): y,x=np.mgrid[:h,:w]; return np.clip(np.minimum.reduce([x,w-1-x,y,h-1-y])/r,0,1)
for (a,b,c,d) in ((654,58,672,78),(590,132,606,148)):   # registered and trade mark from the old picture
    q=np.s_[(b-16)*Z:(d-16)*Z,(a-190)*Z:(c-190)*Z]; m=edge((d-b)*Z,(c-a)*Z,4)[...,None]; g[q]=g[q]*(1-m)+menu[b*Z:d*Z,a*Z:c*Z]*m
def lay(base,out,keep=None):
    o=base.copy(); m=edge(200*Z,490*Z); 
    if keep is not None: m=m*(1-keep[sl])
    o[sl]=o[sl]*(1-m[...,None])+g*m[...,None]; Image.fromarray(o.clip(0,255).astype('uint8')).save(out)
lay(menu,T+'C2_1.png')
e=ld(T+'E_00001_.png',(W,H)); r,gg,b=e[...,0],e[...,1],e[...,2]; d=np.abs(nd.gaussian_filter(e,(3,3,0))-nd.gaussian_filter(menu,(3,3,0))).sum(2)>70; Y,X=np.mgrid[:H,:W]; reg=((X<262*Z)&(Y>42*Z))|(Y>158*Z)
gold=(gg>r*.62)&(gg>110)&(Y<150*Z); k=nd.binary_opening(d&reg&~gold,iterations=3); k=nd.binary_closing(k,iterations=6); l,n=nd.label(k); z=nd.sum(k,l,range(1,n+1)); k=np.isin(l,[i+1 for i,v in enumerate(z) if v>4000]); lay(e,T+'E2_1.png',nd.gaussian_filter(k*1.,2))
