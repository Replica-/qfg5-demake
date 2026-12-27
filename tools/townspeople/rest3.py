"""The katta shopkeeper: Sarra's approved face on QFG5's figure, headdress pink and black -> ComfyUI/input/rest_36k.png"""
import numpy as np
from PIL import Image,ImageFilter,ImageDraw
from scipy import ndimage as nd
I='C:/development/ComfyUI_windows_portable/ComfyUI/input/'
s=Image.open('build/folk/c_sarra_R.png').convert('RGB'); a=np.asarray(s).astype(float)
on=np.abs(a-nd.gaussian_filter(np.broadcast_to(np.array([102,128,98.]),a.shape),0)).max(2)>30; on=nd.binary_opening(on,iterations=2); on=nd.binary_fill_holes(on)
M=Image.new('L',s.size); ImageDraw.Draw(M).polygon([(225,250),(240,130),(250,35),(430,35),(445,255),(412,250),(408,205),(320,205),(296,255)],fill=255); m=on&(np.asarray(M)>0)
r,g,b=a[...,0],a[...,1],a[...,2]; l=a.mean(2,keepdims=True)/150
gold=m&(r>175)&(g>130)&(b<95); dark=m&(g>r+8)&(l[...,0]<.75)&~gold
y,x=np.mgrid[:a.shape[0],:a.shape[1]]; dress=m&((x<297)|(x>408)|(y<92))&~((y<62)&((x<300)|(x>385)))&~((x<300)&(y<108)); 
a=np.where((dress&(r>140))[...,None],np.array([226,60,150.])*np.clip(l,.4,1.2),a); a=np.where((dress&(r<=140))[...,None],np.array([26,20,28.])*np.clip(l+.5,.5,1.4),a)
face=m&~dress; a=np.where(face[...,None],np.clip(a*np.array([1.22,1.16,1.0]),0,255),a)
h=Image.fromarray(np.dstack([a.clip(0,255),nd.gaussian_filter(m.astype(float),1)*255]).astype('uint8'),'RGBA').crop((225,35,448,258))
g=Image.open(I+'rest_36.png').convert('RGB'); p=np.asarray(g).copy(); p[:252]=(108,132,96); g=Image.fromarray(p); k=.98; h=h.resize((round(h.width*k),round(h.height*k)),1)
d=ImageDraw.Draw(g); d.polygon([(372,235),(480,235),(500,275),(440,320),(395,280)],fill=(196,140,84)); g.paste(h,(425-h.width//2,60),h); g.save(I+'rest_36k.png'); g.crop((200,30,640,560)).save('build/folk/rest/h.png')
