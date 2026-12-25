"""Sarra's pan pipes held aslant as in QFG5 (flute.py measures it). After `sarraface.py use C` (c_sarra_C.png). guide -> d_sarra7.png; paint -> v_sarra7_*.png; join <take> -> c_sarra_y.png (- = as drawn)"""
import sys; A=sys.argv[1:]; R='D:/development/qfg5-demake/'; W=R+'build/folk/'; sys.path[:0]=[R+'tools']; sys.argv=sys.argv[:1]
import numpy as np, scipy.ndimage as nd
from PIL import Image,ImageDraw
S=6; BOX=(262,150,466,417); LEAN=np.tan(np.radians(8)); TOP=206.
L=lambda P: [(240+(u-960)/3.7,130+v/3.7) for u,v in P]                     # measured on an enlargement of 3.7
HANDS=[L([(1130,690),(1200,570),(1255,548),(1300,543),(1326,556),(1342,604),(1378,636),(1388,690),(1374,742),(1340,780),(1275,798),(1150,830)]),L([(1545,648),(1580,628),(1690,650),(1745,790),(1760,900),(1650,890),(1590,836),(1552,772),(1540,705)])]
def poly(P,b=.5): m=Image.new('L',(832*4,1088*4)); ImageDraw.Draw(m).polygon([(u*4,v*4) for u,v in P],fill=255); return nd.gaussian_filter(np.asarray(m.resize((832,1088),Image.LANCZOS)).astype(float)/255,b)
if A[0]=='guide':
    a=np.asarray(Image.open(W+'c_sarra_C.png').convert('RGB')).astype(float); y,x=np.mgrid[0:1088,0:832].astype(float); hand=np.maximum(poly(HANDS[0]),poly(HANDS[1])); src=a.copy()
    old=poly([(317,204.5),(411.5,204.5),(411.5,300),(403,322),(390,326),(366,334),(350,334),(338,300),(317,286)],.7)*(1-hand)
    f=np.zeros_like(a); line=239+(x-300)*.42; k=np.clip((y-205)/34,0,1)[...,None]                  # what is behind them: neck, trimmed collar, bodice
    f[:]=np.array((96,62,36.))*(1-k)+np.array((120,80,48.))*k; f=np.where((y>line)[...,None],np.array((206,160,44.)),f); pur=np.array((84,42,110.))*(1-.35*np.clip((y-250)/80,0,1))[...,None]; f=np.where((y>line+6)[...,None],pur,f); f=nd.gaussian_filter(f,(.8,.8,0))
    a=a*(1-old[...,None])+f*old[...,None]
    nk=poly([(296,196),(322,204),(326,246),(296,234)],1.2)*(a[...,0]>a[...,2]*1.3)*(a[...,1]<a[...,0]*.75)*(y<line+1); nk=nd.gaussian_filter(nk,.8)[...,None]; k=np.clip((y-198)/40,0,1)[...,None]; a=a*(1-nk)+(np.array((88,58,34.))*(1-k)+np.array((128,86,52.))*k)*nk      # the neck, dark under the chin
    x0,x1=319.,408.; n=8; w=(x1-x0)/n; im=Image.fromarray(a.clip(0,255).astype('uint8')).crop(BOX).resize(((BOX[2]-BOX[0])*S,(BOX[3]-BOX[1])*S),Image.BICUBIC); q=np.asarray(im).astype(float); Y,X=np.mgrid[0:q.shape[0],0:q.shape[1]]; X=X/S+BOX[0]; Y=Y/S+BOX[1]
    u=X-(Y-TOP)*LEAN; i=np.floor((u-x0)/w); c=(u-x0)/w-i-.5; end=292+i*9.5; on=(i>=0)&(i<n)&(Y>TOP+1.6*(2*c)**2)&(Y<end-1.8*(2*c)**2)&(np.abs(c)<.47)
    sh=nd.gaussian_filter(np.roll(on.astype(float),(3*S,3*S),(0,1)),2.5*S)[...,None]*.45; q=q*(1-sh)                       # their shadow on her
    gap=((u>x0)&(u<x1)&(Y>TOP+2)&(Y<end-3))[...,None]; q=np.where(gap,(66,38,20),q)
    g=np.random.default_rng(4); tint=1+.07*g.normal(size=n+2)[np.clip(i,0,n).astype(int)]; grain=nd.gaussian_filter(g.normal(size=X.shape),(26,2)); grain/=grain.std()
    l=(1.0-.62*np.abs(c+.14)**1.4*2.0)*tint*(1+.035*grain)*(1-.16*(u-x0)/(x1-x0))*(1-.20*np.clip((Y-300)/60,0,1)); col=np.array((226,180,112.))*l[...,None]; col+=np.array((34,34,30.))*np.exp(-((c+.17)/.09)**2)[...,None]
    d2=TOP+58+(u-x0)*.78
    for m in (np.abs(Y-(TOP+17))<5,np.abs(Y-d2)<5): col=np.where(m[...,None],np.array((184,56,32.))*(l*1.02)[...,None],col)
    for e in (TOP+12,TOP+22,d2-5,d2+5): col=np.where((np.abs(Y-e)<.7)[...,None],col*.55,col)
    col=np.where((Y<TOP+4.2)[...,None]&(((c/.36)**2+((Y-TOP-2.3)/1.5)**2)<1)[...,None],(70,40,22),col); s=nd.gaussian_filter(on.astype(float),S*.25)[...,None]; q=q*(1-s)+col*s
    small=np.asarray(Image.fromarray(q.clip(0,255).astype('uint8')).resize((BOX[2]-BOX[0],BOX[3]-BOX[1]),Image.LANCZOS)).astype(float); a[BOX[1]:BOX[3],BOX[0]:BOX[2]]=small
    dark=nd.gaussian_filter(hand,3); a*=(1-.35*dark*(1-hand)*poly([(330,262),(424,262),(424,298),(404,330),(400,345),(352,345),(352,310)],3))[...,None]; h=hand[...,None]; a=a*(1-h)+src*h                       # fingers in front
    m=(poly([(300,170),(412,170),(412,205),(300,205)],.6)*(y<205.5))[...,None]; a=a*(1-m)+src*m; Image.fromarray(a.clip(0,255).astype('uint8')).save(W+'d_sarra7.png')
elif A[0]=='paint':
    import people as P; run=P.painter()
    run(np.asarray(Image.open(W+'d_sarra7.png').convert('RGB').crop(BOX).resize((832,1088),Image.LANCZOS)),'gouache painting, 1990s Sierra adventure game VGA character art, katta woman with brown short fur playing wooden pan pipes held aslant in both hands, cane tubes of different length bound with red cord, fingers wrapped around the pipes, purple bodice with yellow trimmed collar, teal puffed sleeves, warm side light from the left, visible brush strokes, painterly','extra fingers, extra hands, human skin, cartoon, comic, vector art, flat shading, 3d render, plastic, blurry, text, watermark, frame, border',{'j':(6,.30),'k':(1,.38)},.45,24,.4,W+'v_sarra7_%s.png')
else:
    im=Image.open(W+'d_sarra7.png').convert('RGB'); a=np.asarray(im).astype(float); b=BOX
    if A[1]!='-':
        q=im.copy(); q.paste(Image.open(W+f'v_sarra7_{A[1]}.png').convert('RGB').resize((b[2]-b[0],b[3]-b[1]),Image.LANCZOS),b[:2]); m=poly([(312,207),(428,207),(446,300),(440,380),(380,384),(290,356),(290,290),(312,262)],4)[...,None]; m*=np.clip((np.mgrid[0:1088,0:832][0]-204)/4,0,1)[...,None]; a=a*(1-m)+np.asarray(q)*m
    Image.fromarray(a.clip(0,255).astype('uint8')).save(W+'c_sarra_y.png')
