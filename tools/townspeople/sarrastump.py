"""Sarra's seat: a plain cut stump, straight sides, no roots (the user found them out of place). Works on c_sarra_y.png as sarratiara.py leaves it (kept as c_sarra_S.png). guide -> d_sarra12.png; paint -> v_sarra12_*.png; join <take> -> c_sarra_y.png (- = as drawn)"""
import os,shutil,sys; A=sys.argv[1:]; R='D:/development/qfg5-demake/'; W=R+'build/folk/'; sys.path[:0]=[R+'tools']; sys.argv=sys.argv[:1]
import numpy as np, scipy.ndimage as nd
from PIL import Image,ImageDraw
G=nd.gaussian_filter; y,x=np.mgrid[0:1088,0:832].astype(float); GR=np.array((108,132,96.)); BOX=(150,540,630,1068)
def poly(P,b=.5): m=Image.new('L',(832*4,1088*4)); ImageDraw.Draw(m).polygon([(u*4,v*4) for u,v in P],fill=255); m=np.asarray(m.resize((832,1088),Image.LANCZOS)).astype(float)/255; return G(m,b) if b else m
FOOT=[(200,690),(222,762),(226,766),(226,802),(232,824),(246,832),(256,842),(270,847),(280,840),(290,847),(298,836),(297,815),(288,790),(286,760),(286,690)]
def leg():                                                   # trouser leg by its colour, and the foot
    a=np.asarray(Image.open(W+'c_sarra_S.png').convert('RGB')).astype(float); m=(a[...,1]>a[...,0]*1.6)&(a[...,2]>a[...,0]*1.2)&(y>540)&(y<772); l,n=nd.label(nd.binary_closing(m,iterations=2)); m=l==1+np.argmax(nd.sum(m,l,range(1,n+1)))
    return np.maximum(nd.binary_dilation(m,iterations=1).astype(float),(poly(FOOT,0)>.5)*(y>758))
def side(v): return np.interp(v,(560,700,860,980,1050),(181,191,193,188,180)),np.interp(v,(560,600,650,700,760,860,980,1050),(555,554.5,557.5,563.5,570,579,588,597))
l_,r_=side(y); t=(x-l_)/(r_-l_); body=(np.clip((x-l_)+.5,0,1)*np.clip((r_-x)+.5,0,1)*np.clip(1008+40*np.sqrt(np.clip(1-(2*t-1)**2,0,1))-y+.5,0,1))*(y>556)
if A[0]=='guide':
    src=np.asarray(Image.open(W+'c_sarra_S.png').convert('RGB')).astype(float); g=np.random.default_rng(8); N=lambda a,b: (lambda n: n/n.std())(G(g.normal(size=x.shape),(a,b)))
    wob=6*N(70,30); warp=lambda n: nd.map_coordinates(n,[y,np.clip(x+wob,0,831)],order=1); ridge=warp(N(60,3.2)); fine=warp(N(26,1.1)); broad=warp(N(140,13)); cr=np.clip(-ridge-1.05,0,2); lit=1.10-.95*np.abs(t-.33).clip(0,1)**1.35*1.25
    c=np.array((128,78,41.))*(lit*(1+.10*broad+.12*ridge+.06*fine)*(1-.42*np.clip(cr,0,1)))[...,None]; c=c*(1-.42*np.clip((y-930)/120,0,1)**1.5)[...,None]
    k=np.clip((y-(np.interp(x,(200,284,330),(640,640,735))+10*np.sin(x/17)))/np.interp(x,(200,284,330),(40,40,70)),0,1); foot=G(leg(),.6); k=np.maximum(k,G(nd.binary_dilation((np.abs(src-GR).sum(2)<48)&(body>0)&(y>604),iterations=2).astype(float),1)); sf=G(np.roll(leg(),(9,5),(0,1)),5); c*=(1-.50*sf*np.clip((y-620)/60,0,1))[...,None]
    crack=np.exp(-((x-(368+4*np.sin(y/19)))/(3.2*np.clip((835-y)/110,0,1)+.3))**2)*(y<835)*(y>690); c*=(1-.72*crack)[...,None]
    old=(np.abs(src-GR).sum(2)>40)&(y>650); gone=G(nd.binary_dilation(old&(x<l_+2)|old&(x>r_-2)|old&(y>1000),iterations=4).astype(float),1)*(1-foot)*np.where(y<700,(x>r_-1)|(x<l_),1)
    a=src*(1-gone[...,None])+GR*gone[...,None]; m=(body*k*(1-foot))[...,None]; a=a*(1-m)+c*m; ew=(y>700)|((y>606)&(x>500)); edge=(body*ew*(1-foot))[...,None]; a=np.where((edge<1)&ew[...,None]&(foot[...,None]<.01),GR*(1-edge)+a*edge,a)
    Image.fromarray(a.clip(0,255).astype('uint8')).save(W+'d_sarra12.png')
elif A[0]=='paint':
    import people as P; run=P.painter()
    run(np.asarray(Image.open(W+'d_sarra12.png').convert('RGB').crop(BOX).resize((960,1056),Image.LANCZOS)),'gouache painting, 1990s Sierra adventure game VGA art, plain round tree stump cut flat at top and bottom, straight sides, rough brown bark with vertical grooves, furry bare foot and teal trouser leg hanging down in front of it, plain olive green background, warm side light from the left, visible brush strokes, painterly','roots, branches, trunks, logs, leaves, grass, face, cartoon, comic, vector art, flat shading, 3d render, plastic, blurry, text, watermark, frame, border',{'j':(6,.42),'k':(5,.42)},.35,24,.4,W+'v_sarra12_%s.png')
else:
    im=Image.open(W+'d_sarra12.png').convert('RGB'); a=np.asarray(im).astype(float); b=BOX
    if A[1]!='-':
        q=im.copy(); q.paste(Image.open(W+f'v_sarra12_{A[1]}.png').convert('RGB').resize((b[2]-b[0],b[3]-b[1]),Image.LANCZOS),b[:2]); keep=leg(); m=G(nd.binary_erosion(body>.5,iterations=2).astype(float),1.2)*(1-G(nd.binary_dilation(keep>.5,iterations=1).astype(float),.8))*np.clip((y-np.interp(x,(200,284,330),(645,620,625)))/50,0,1); a=a*(1-m[...,None])+np.asarray(q)*m[...,None]
    n=20; mx=np.where(x>r_-n,2*(r_-n)-x,x); f=np.dstack([nd.map_coordinates(a[...,i],[y,mx],order=1) for i in range(3)])*(1-.30*np.clip((x-(r_-n))/n,0,1))[...,None]      # a clean right edge
    v=np.clip((y-606)/14,0,1)*np.clip((900-y)/40,0,1)*(x>500); k=(np.clip((x-(r_-n))/6,0,1)*v)[...,None]; a=a*(1-k)+f*k; e=(np.clip(r_-x+.5,0,1))[...,None]; a=np.where((v>0)[...,None]&(x>r_-3)[...,None],a*e+GR*(1-e),a)
    Image.fromarray(a.clip(0,255).astype('uint8')).save(W+'c_sarra_y.png')
