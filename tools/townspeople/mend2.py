"""Gort's flat hair and eyes, the guard's shoulders and his hands on the hilt. After mend.py; writes c_gort_m, c_guard_m"""
W='D:/development/qfg5-demake/build/folk/'
import numpy as np
from PIL import Image,ImageDraw,ImageFilter
Z=4
class Pic:
    def __init__(s,n,w,x0,y0,k): s.im=Image.open(W+f'c_{n}_{w}.png').convert('RGB'); s.f=lambda P:[((x0+x*k)*Z,(y0+y*k)*Z) for x,y in P]; s.k=k*Z; s.n=n
    def lay(s,draw,c,soft=1.,shade=None):
        q=Image.new('L',(s.im.width*Z,s.im.height*Z)); draw(ImageDraw.Draw(q)); q=q.resize(s.im.size,Image.BOX).filter(ImageFilter.GaussianBlur(soft)); m=np.asarray(q)[...,None]/255.
        a=np.asarray(s.im).astype(float); col=np.array(c,float)*np.ones_like(a)
        if shade:
            ys=np.where(m[...,0].max(1)>.1)[0]; t=np.clip((np.arange(a.shape[0])-ys[0])/max(1,np.ptp(ys)),0,1)[:,None,None]; col=col*(1+shade*(.5-t)*2)
        s.im=Image.fromarray((a*(1-m)+col*m).clip(0,255).astype('uint8'))
    def poly(s,P,c,soft=1.,shade=None): s.lay(lambda d:d.polygon(s.f(P),fill=255),c,soft,shade)
    def oval(s,x,y,a,b,c,soft=.7,shade=None): s.lay(lambda d:d.ellipse([*s.f([(x-a,y-b)])[0],*s.f([(x+a,y+b)])[0]],fill=255),c,soft,shade)
    def line(s,P,c,w,soft=.8): s.lay(lambda d:d.line(s.f(P),fill=255,width=round(w*s.k),joint='curve'),c,soft)
    def save(s): s.im.save(W+f'c_{s.n}_m.png')
p=Pic('gort','i',280,20,.375)
p.poly([(146,290),(134,100),(160,64),(530,28),(566,48),(580,205),(562,222),(546,168),(522,190),(500,148),(470,182),(438,146),(402,180),(364,152),(326,198),(288,178),(256,232),(226,214),(200,275),(176,256)],(27,27,32),1.2,.25)
for x in (210,290,370,450,520): p.line([(x,75),(x+6,140)],(48,50,58),7,1.5)
for x,y,a,b in ((386,352,36,18),(528,328,24,16)):
    p.oval(x,y,a,b,(222,222,196)); p.oval(x+3,y-1,b*.8,b*.85,(34,28,24)); p.oval(x-2,y-6,4,4,(235,235,220),.4); p.line([(x-a,y-2),(x-a*.4,y-b),(x+a*.5,y-b),(x+a,y-2)],(50,54,34),7)
a=np.asarray(p.im).astype(float); r,g,b=(a[...,i] for i in range(3)); m=((g>b*1.22)&(g>r*.97)&(g>120)&(abs(r-108)+abs(g-132)+abs(b-96)>40))[...,None]*1.; l=a.mean(2,keepdims=True); q=a*.8+l*.2; a=a*(1-m)+q*m*np.array((.93,.95,.93)); p.im=Image.fromarray(a.clip(0,255).astype('uint8')); p.save()
p=Pic('guard','m',220,280,.5); T=(28,108,99); K=(203,134,88); D=(118,70,44)
v=[(262,44),(262,130),(326,176),(292,206),(176,256),(148,205),(150,120),(200,76)]
p.poly(v,T,1.5,.18); p.poly([(785-x,y) for x,y in v],T,1.5,.18)
p.line([(110,412),(170,382),(300,374),(372,380)],D,8,2); p.line([(410,384),(480,392),(600,418),(684,410)],D,8,2); p.line([(150,290),(300,298),(360,300)],D,6,2); p.line([(430,306),(520,300),(640,290)],D,6,2)
p.oval(376,352,46,34,K,1.5,.2); p.oval(410,392,46,32,K,1.5,.2)
for y in (338,352,366): p.line([(350,y),(400,y+3)],D,4,.8)
for y in (380,394,407): p.line([(386,y+3),(440,y)],D,4,.8)
p.line([(334,372),(376,384),(420,364)],D,5,1.2); p.save()
o=Image.new('RGB',(1890,800)); o.paste(Image.open(W+'c_gort_m.png').crop((280,20,580,320)).resize((640,640),1),(0,0)); o.paste(Image.open(W+'c_guard_m.png').crop((220,240,620,680)).resize((727,800),1),(645,0)); o.paste(Image.open(W+'c_gort_m.png').resize((468,612),1),(1400,0)); o.save(W+'look.png')
