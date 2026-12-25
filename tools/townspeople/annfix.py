"""After ann.py paint: pointed ears from the earlier painting, darker eyes, and no ground-coloured greys inside the skirt. v_annw_q -> c_ann_w.png"""
W='D:/development/qfg5-demake/build/folk/'
import numpy as np, scipy.ndimage as nd
from PIL import Image,ImageDraw,ImageFilter
q=Image.open(W+'v_annw_q.png').convert('RGB'); n=Image.open(W+'c_ann_n.png').convert('RGB')
for P,(dx,dy) in (([(299,166),(306,167),(320,184),(327,200),(326,222),(319,222),(314,196)],(5,8)),([(480,196),(490,182),(518,170),(520,176),(506,208),(494,230),(480,230)],(4,3))):
    m=Image.new('L',n.size); ImageDraw.Draw(m).polygon(P,fill=255); a=np.asarray(n).astype(float); s=(a[...,0]>a[...,1]*1.18)&(a[...,0]>95)&(a[...,0]<250); m=Image.fromarray((nd.gaussian_filter((np.asarray(m)>0)&s,.8,output=float)*255).astype('uint8'))
    b=np.asarray(n).astype(float)*np.array((1.0,.93,.95)); q.paste(Image.fromarray(b.clip(0,255).astype('uint8')),(dx,dy),m)
d=Image.new('RGBA',q.size); D=ImageDraw.Draw(d)
for x,y,s in ((361,200,1),(430,202,1)):
    D.ellipse((x-9,y-8,x+9,y+8),fill=(52,58,48,235)); D.ellipse((x-5,y-5,x+5,y+5),fill=(12,10,10,255)); D.ellipse((x-6,y-6,x-2,y-2),fill=(235,235,225,255)); D.arc((x-20,y-12,x+18,y+18),195,345,fill=(40,22,16,255),width=5)
d=d.filter(ImageFilter.GaussianBlur(.9)); q.paste(d.convert('RGB'),(0,0),d.getchannel('A'))
a=np.asarray(q).astype(float); e=np.r_[a[:,:40].reshape(-1,3),a[:,-40:].reshape(-1,3)]; G=np.median(e,0); y,x=np.mgrid[0:1088,0:832]
S=Image.new('L',q.size); ImageDraw.Draw(S).polygon([(312,532),(304,488),(526,488),(518,532),(560,610),(598,722),(560,730),(410,734),(262,730),(228,722),(268,610)],fill=255); S=nd.gaussian_filter(np.asarray(S)/255.,1.5)
near=np.abs(a-G).max(2)<70; green=(a[...,1]-a[...,0]>30)|((a[...,1]-a[...,0]>14)&(a.max(2)<100)); white=~green&(a.max(2)-a.min(2)<40)&(a.max(2)>80); l=a.mean(2,keepdims=True)
for k,c in ((green,l*np.array((.38,1.02,.56))),(white,np.clip(l*np.array((1.5,1.46,1.34)),0,238))):   # a deeper green, and shaded white cloth lighter than the ground
    m=(nd.gaussian_filter((k&near).astype(float),1.2)*S)[...,None]; a=a*(1-m)+c*m
sk=near&(S>.5)
# a fuller bodice as on QFG5's figure: neckline a little lower, the cloth rounded by light and shade, drawn in under it
w=np.clip(1-np.abs(x-410)/118,0,1)**.5; oy=y-14*w*np.clip((y-335)/45,0,1)*np.clip((468-y)/55,0,1); a=np.stack([nd.map_coordinates(a[...,c],[oy,x],order=1) for c in range(3)],-1)
cloth=nd.gaussian_filter(((a.min(2)>105)&(a.max(2)-a.min(2)<46)&(y>385)&(y<512)&(x>296)&(x<528)).astype(float),1.5); sh=np.zeros(x.shape)
for cx in (358,462):
    r=np.hypot((x-cx)/54,(y-428)/50); sh+=.10*np.exp(-((x-cx+14)**2/900+(y-412)**2/700)); sh-=.30*np.exp(-((r-1.0)/.13)**2)*np.clip((y-436)/26,0,1)
sh-=.16*np.exp(-((x-410)/7)**2)*np.clip((y-398)/14,0,1)*np.clip((474-y)/20,0,1); sh-=.12*np.clip((y-478)/10,0,1)*np.clip((512-y)/12,0,1)
s2=nd.gaussian_filter(sh,2)*cloth; a=a*(1+s2)[...,None]; B=Image.new('L',q.size); ImageDraw.Draw(B).polygon([(300,400),(520,400),(516,470),(522,512),(308,512),(304,470)],fill=255); ImageDraw.Draw(B).polygon([(554,452),(620,440),(646,436),(642,470),(634,478),(558,481)],fill=255); ImageDraw.Draw(B).polygon([(196,452),(276,454),(274,476),(198,474)],fill=255)   # and the cuffs
m=(nd.gaussian_filter(((a.max(2)-a.min(2)<46)&(a.max(2)<205)&(a.min(2)>70)).astype(float),1.5)*nd.gaussian_filter(np.asarray(B)/255.,1.5))[...,None]; l=a.mean(2,keepdims=True); a=a*(1-m)+m*np.clip(l*np.array((1.16,1.07,.94))+10,0,240)   # warm shade, or the cut takes it for ground
print('greys mended',int(sk.sum())); Image.fromarray(a.clip(0,255).astype('uint8')).save(W+'c_ann_w.png')
