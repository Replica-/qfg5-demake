# the lettering klein painted (G: the enlarged logo) on the menu picture; everything else of that picture stays untouched. writes build/title/title_new.png
import numpy as np, scipy.ndimage as nd
from PIL import Image
m=np.asarray(Image.open('build/title/title_before.png').convert('RGB')).astype(float); g=np.asarray(Image.open('build/title/klein/G_00001_.png').convert('RGB').resize((490,200),Image.LANCZOS)).astype(float)
b=m[16:216,190:680]; y,x=np.mgrid[:200,:490]
g-=0; d=np.abs(nd.gaussian_filter(g,(1.2,1.2,0))-nd.gaussian_filter(b,(1.2,1.2,0))).sum(2)>42
l,n=nd.label(nd.binary_closing(d,iterations=3)); z=nd.sum(d,l,range(1,n+1)); k=np.isin(l,[i+1 for i,v in enumerate(z) if v>.1*z.max()]); k=nd.binary_dilation(nd.binary_fill_holes(k),iterations=3)
k&=(x>10)&(x<478)&(y>4)&(y<196)
for (x0,y0,x1,y1) in ((465,42,490,62),(405,121,418,134)): k[y0:y1,x0:x1]=False   # registered, trade mark: the old ones
a=nd.gaussian_filter(k*1.,1.6)[...,None]; o=m.copy(); o[16:216,190:680]=b*(1-a)+g*a
im=Image.fromarray(o.clip(0,255).round().astype('uint8')); im.save('build/title/title_new.png')
v=Image.new('RGB',(1470,1210)); c=(190,10,680,210)
v.paste(im.crop(c).resize((1470,600),1),(0,0)); v.paste(Image.open('build/title/title_before.png').convert('RGB').crop(c).resize((1470,600),1),(0,610)); v.save('build/look/logo.png')
