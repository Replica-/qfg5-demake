"""Legs, feet and Gort's head put right by hand, before again.py paints over them. -> f_<name>.png (start) and m_<name>.png (what is taken)"""
import numpy as np
from PIL import Image,ImageDraw,ImageFilter
from scipy import ndimage as nd
W='D:/development/qfg5-demake/build/folk/'; SKIN=(206,146,104)
SRC={'kokeeno':'c_kokeeno_d','guard':'c_guard_e','ferrari':'ferrari_port_fit1','julanar':'c_julanar_d','ann':'c_ann_d','gort':'c_gort_c','town':'c_town_d'}
def smooth(p,n=3):
    p=np.array(p,float)
    for _ in range(n): q=np.roll(p,-1,0); p=np.stack([p*.75+q*.25,p*.25+q*.75],1).reshape(-1,2)
    return [tuple(x) for x in p]
class Pic:
    def __init__(s,n): s.n=n; s.a=np.asarray(Image.open(W+SRC[n]+'.png').convert('RGB')).astype(float); s.o=s.a.copy(); s.ground=np.median(s.a[1050:1080,20:120].reshape(-1,3),0)
    def clear(s,box,test=None):
        x0,y0,x1,y1=box; m=np.zeros(s.a.shape[:2],bool); m[y0:y1,x0:x1]=1
        if test is not None: m&=nd.binary_dilation(test(*(s.o[...,i] for i in range(3)))&m,iterations=5)
        s.a[m]=s.ground
    def shape(s,pts,rgb,light=.22,n=3):   # lit from the left and above
        m=Image.new('L',(s.a.shape[1],s.a.shape[0])); p=smooth(pts,n) if n else pts; ImageDraw.Draw(m).polygon(p,fill=255); m=np.asarray(m.filter(ImageFilter.GaussianBlur(1.6))).astype(float)[...,None]/255
        P=np.array(p); y,x=np.mgrid[:s.a.shape[0],:s.a.shape[1]]; u=(x-P[:,0].min())/np.ptp(P[:,0]); v=(y-P[:,1].min())/np.ptp(P[:,1]); s.a=s.a*(1-m)+m*np.array(rgb)*(1+light-light*1.3*u-light*.7*v)[...,None]
    def line(s,pts,rgb,w=4): im=Image.fromarray(s.a.clip(0,255).astype('uint8')); ImageDraw.Draw(im).line(pts,fill=rgb,width=w,joint='curve'); s.a=np.asarray(im).astype(float)
    def back(s,test,box): x0,y0,x1,y1=box; m=np.zeros(s.a.shape[:2],bool); m[y0:y1,x0:x1]=1; m&=test(*(s.o[...,i] for i in range(3))); s.a=np.where(m[...,None],s.o,s.a)
    def save(s,box=None):
        Image.fromarray(s.a.clip(0,255).astype('uint8')).save(W+f'f_{s.n}.png'); m=Image.new('L',(s.a.shape[1],s.a.shape[0]),0 if box else 255)
        if box: ImageDraw.Draw(m).rectangle(box,fill=255); m=m.filter(ImageFilter.GaussianBlur(5))
        m.save(W+f'm_{s.n}.png')
p=Pic('kokeeno'); p.clear((322,700,580,1060)); BR=(150,92,46); SO=(84,52,34)
for dx,k in ((82,.84),(0,1)):   # the far leg first, both feet to the left
    c=lambda q:tuple(v*k for v in q); S=lambda pts:[(x+dx,y-(8 if dx else 0)) for x,y in pts]
    p.shape(S([(352,725),(436,725),(432,790),(420,850),(368,850),(356,790)]),c(SKIN)); p.shape(S([(372,985),(412,985),(420,1016),(416,1036),(340,1040),(322,1034),(330,1022),(362,1010)]),c(SKIN))
    p.shape(S([(364,838),(424,838),(430,880),(424,930),(414,992),(374,992),(366,930),(360,880)]),c(BR)); p.line(S([(318,1040),(345,1044),(420,1041)]),SO,7); p.line(S([(352,1014),(372,1036)]),SO,5); p.line(S([(376,1004),(416,1010)]),SO,5); p.line(S([(364,858),(426,858)]),tuple(int(v*k) for v in (196,144,66)),5)
p.back(lambda r,g,b:(r>g+45)&(g<82),(330,690,560,762)); p.save((322,752,590,1088))
p=Pic('guard'); p.clear((270,972,570,1060),lambda r,g,b:(g>r+22)&(b>r+14)); T=(34,118,108)
for f in (lambda x:x,lambda x:830-x):
    p.shape([(f(x),y) for x,y in ((342,968),(380,968),(382,1002),(342,1002))],(186,124,82)); p.shape([(f(x),y) for x,y in ((334,988),(388,988),(394,1014),(380,1036),(344,1048),(306,1046),(296,1032),(312,1012))],T); p.shape([(f(x),y) for x,y in ((346,984),(378,984),(376,1000),(348,1000))],(186,124,82))
p.save((250,982,600,1088))
p=Pic('ferrari'); p.clear((360,972,660,1062)); D=(18,62,44)
p.shape([(476,960),(538,960),(552,990),(596,1008),(606,1026),(596,1034),(480,1032),(470,1000)],D); p.shape([(366,964),(432,964),(442,996),(480,1018),(486,1036),(474,1044),(372,1042),(360,1006)],D)
for a,b in (((476,1031),(598,1034)),((368,1041),(478,1044))): p.line([a,b],(10,30,22),6)
p.back(lambda r,g,b:(r>b+50),(350,940,560,984)); p.save((345,976,680,1088))
p=Pic('julanar'); p.clear((300,1000,560,1060)); BO=(116,72,44)
for f in (lambda x:x,lambda x:826-x): p.shape([(f(x),y) for x,y in ((324,975),(374,975),(374,1022),(326,1022))],(214,160,130)); p.shape([(f(x),y) for x,y in ((322,1008),(376,1008),(380,1034),(364,1056),(326,1060),(302,1052),(304,1032))],BO)
p.back(lambda r,g,b:(g>r+20)&(g>b+12)&(g<135),(230,900,600,1010)); p.save((290,985,540,1088))
p=Pic('ann'); p.clear((230,955,480,1060)); 
for dx,c in ((0,(140,16,22)),(88,(190,26,32))): p.shape([(x+dx,y) for x,y in ((258,940),(312,940),(310,985),(260,985))],(214,156,116)); p.shape([(x+dx,y) for x,y in ((250,970),(312,970),(322,998),(350,1014),(354,1034),(250,1036),(244,1004))],c); p.line([(250+dx,1036),(350+dx,1036)],(70,14,16),5)
p.save()
p=Pic('gort'); r,g,b=(p.a[...,i] for i in range(3)); l=p.a.mean(2); m=nd.gaussian_filter(((l>140)&(r>=g-4)&(g>b+8)).astype(float),2.5)[...,None]; m[330:]*=0; yy=np.mgrid[:1088,:832][0]; hands=nd.gaussian_filter(((l>140)&(r>=g-6)&(yy>330)&(yy<620)).astype(float),2)[...,None]; m=np.maximum(m,hands)
q=np.clip((l-150)*.75+118,40,190)[...,None]*np.array((.96,1.06,.84)); p.a=p.a*(1-m)+q*m
p.shape([(312,150),(306,70),(318,40),(350,32),(420,32),(446,42),(452,84),(440,96),(424,80),(384,84),(350,84),(334,104),(330,150)],(30,28,28),.1); p.line([(352,112),(384,104),(420,108)],(84,58,52),4)
for x,y in ((362,108),(378,104),(394,104),(410,106)): p.line([(x,y-9),(x+2,y+9)],(70,48,44),3)
p.line([(330,196),(352,214),(360,232)],(84,58,52),3); p.save()
p=Pic('town'); p.save()
o=Image.new('RGB',(7*270,350))
for j,n in enumerate(SRC): o.paste(Image.open(W+f'f_{n}.png').resize((268,350),1),(j*270,0))
o.save(W+'look.png')
