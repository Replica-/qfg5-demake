"""Sarra's gold tiara with the pink stone, black nose and dark ears as in QFG5. From c_sarra_R.png (after sarralegs.py). guide -> d_sarra11.png; paint -> v_sarra11_*.png; join <take> -> c_sarra_y.png (- = as drawn)"""
import sys; A=sys.argv[1:]; R='E:/development/qfg5-demake/'; W=R+'build/folk/'; sys.path[:0]=[R+'tools']; sys.argv=sys.argv[:1]
import numpy as np, scipy.ndimage as nd
from PIL import Image,ImageDraw
G=nd.gaussian_filter; S=6; BOX=(250,30,424,258); H,Wd=(BOX[3]-BOX[1])*S,(BOX[2]-BOX[0])*S; Y,X=np.mgrid[0:H,0:Wd].astype(float); X=X/S+BOX[0]; Y=Y/S+BOX[1]
def curve(P,n=160):
    from scipy.interpolate import PchipInterpolator as C
    P=np.array(P,float); t=np.r_[0,np.cumsum(np.hypot(*np.diff(P,axis=0).T))]; return [tuple(p) for p in C(t,P)(np.linspace(0,t[-1],n))]
def poly(P,b=.35): m=Image.new('L',(Wd,H)); ImageDraw.Draw(m).polygon([((u-BOX[0])*S,(v-BOX[1])*S) for u,v in P],fill=255); return G(np.asarray(m).astype(float)/255,b*S)
def line(P,w,b=.3): m=Image.new('L',(Wd,H)); ImageDraw.Draw(m).line([((u-BOX[0])*S,(v-BOX[1])*S) for u,v in P],fill=255,width=round(w*S),joint='curve'); return G(np.asarray(m).astype(float)/255,b*S)
LOW=curve([(283,114),(291,106),(303,97),(318,92),(334,92),(348,97),(358,106),(367,121)])+curve([(367,121),(374,107),(381,99),(389,96),(397,99),(403,106),(408,116)])[1:]
TOP=curve([(283,114),(288,100),(297,84),(311,70),(326,61),(344,57),(357,53),(366,45)])+curve([(366,45),(373,53),(382,62),(393,73),(402,90),(408,116)])[1:]
SHAPE=TOP+LOW[::-1]
if A[0]=='guide':
    im=Image.open(W+'c_sarra_R.png').convert('RGB'); a=np.asarray(im.crop(BOX).resize((Wd,H),Image.BICUBIC)).astype(float)
    def put(m,c): m=m[...,None]; a[:]=a*(1-m)+np.array(c,float)*m
    put(poly([(263,50),(286,63),(301,74),(289,92),(280,104),(272,97),(266,78)],2.2)*.74,(92,40,28)); put(poly([(413,50),(409,70),(401,88),(390,74),(400,64)],1.8)*.70,(84,38,26))        # ears, dark inside
    T=poly(SHAPE); sh=G(np.roll(T,(4*S,1*S),(0,1)),2.4*S)*(1-T); a*=(1-.45*sh)[...,None]                         # its shadow on the brow
    d=nd.distance_transform_edt(T>.5)/S; h=G(np.minimum(d,3.2)*1.0-np.exp(-((d-4.6)/.8)**2)*1.1+1.6*(1-np.exp(-np.clip(d-5,0,99)/5)),.5*S)*S; gy,gx=np.gradient(h); n=np.sqrt(gx*gx+gy*gy+1); l=(.50*gx+.62*gy+.62)/n     # rim, groove, slightly domed field
    u=(X-283)/125; sheen=.95-.30*np.abs(u-.36)**1.2*1.5+.22*np.exp(-((u-.30-(Y-80)*.002)/.05)**2)+.12*np.exp(-((u-.80)/.035)**2); g=np.clip(l*1.30*sheen,.12,1.5)[...,None]
    gold=np.where(g<.8,np.array((92,54,14.))+(np.array((224,176,46.))-np.array((92,54,14.)))*(g/.8),np.array((224,176,46.))+(np.array((255,244,176.))-np.array((224,176,46.)))*np.clip((g-.8)/.55,0,1)); a=a*(1-T[...,None])+gold*T[...,None]
    for P in (curve([(296,99),(312,82),(332,77),(348,80),(354,88)]),curve([(314,86),(326,82),(337,85),(334,90),(327,88)]),curve([(379,88),(386,82),(394,87),(400,98)])): put(line(P,1.1)*.55*T,(112,68,18)); put(line([(p+.9,q+1.0) for p,q in P],.7)*.45*T,(255,236,150))        # engraved scrolls
    put(line(LOW,.9,.25)*.8,(78,44,14)); put(line(TOP,.7,.25)*.6,(96,58,18))
    t=np.linspace(0,2*np.pi,60); cx,cy=366,79; drop=lambda k: [(cx+k*8.2*np.sin(v)*(.62+.38*(1-np.cos(v))/2*1.25 if 1 else 1),cy-k*13.5*np.cos(v)) for v in t]       # the stone, a drop with the point up
    put(poly(drop(1.34)),(120,74,20)); put(poly(drop(1.24)),(250,214,104)); put(poly(drop(1.07)),(92,20,72)); J=poly(drop(1.)); q=np.clip((Y-cy)/27+.5,0,1)[...,None]; a=a*(1-J[...,None])+(np.array((158,18,134.))*(1-q)+np.array((236,74,204.))*q)*J[...,None]
    put(poly([(cx-3.6,cy+1),(cx-1.2,cy-7),(cx-.2,cy-1),(cx-2,cy+5)],.5)*.9,(255,214,246)); put(poly([(cx+1,cy+8),(cx+4.6,cy+3),(cx+3.4,cy+9)],.5)*.6,(255,170,232))
    N=poly(curve([(365.5,179),(369,175.5),(378,174.5),(388,174),(393,177),(391.5,182),(386.5,187),(382,192.5)],60)+curve([(382,192.5),(376,188),(369,184),(365.5,179)],40),.5); put(N,(24,17,18)); put(line(curve([(382,191),(382.3,196),(381.5,202)],30),1.3,.5)*.85,(40,24,22))          # black nose
    put(poly([(371,178.6),(379,177),(388,177),(386,179.4),(377,180)],.9)*.55,(120,108,112)); put(poly([(369.5,183),(374,182.6),(376.5,186),(373,186)],.6)*.8,(4,2,3)); put(poly([(386,182),(390,181),(388,184.6),(385,185.6)],.6)*.8,(4,2,3))
    im.paste(Image.fromarray(a.clip(0,255).astype('uint8')).resize((BOX[2]-BOX[0],BOX[3]-BOX[1]),Image.LANCZOS),BOX[:2]); im.save(W+'d_sarra11.png')
elif A[0]=='paint':
    import people as P; run=P.painter()
    run(np.asarray(Image.open(W+'d_sarra11.png').convert('RGB').crop(BOX).resize((832,1088),Image.LANCZOS)),'gouache painting, 1990s Sierra adventure game VGA portrait, face of a noble grown katta woman, humanoid feline race, brown short fur, golden tiara with a point between the brows and a pink drop shaped jewel, dark ears, black cat nose, cream muzzle, amber eyes with soft brown eye make-up, striped yellow and green headdress at the sides, wooden pan pipes, warm side light from the left, visible brush strokes, painterly','human nose, human skin, cartoon, comic, vector art, flat shading, 3d render, plastic, blurry, text, watermark, frame, border',{'j':(6,.26),'k':(1,.35)},.45,24,.4,W+'v_sarra11_%s.png')
else:
    im=Image.open(W+'d_sarra11.png').convert('RGB')
    if A[1]!='-':
        b=(BOX[2]-BOX[0],BOX[3]-BOX[1]); q=np.asarray(Image.open(W+f'v_sarra11_{A[1]}.png').convert('RGB').resize(b,Image.LANCZOS)).astype(float); a=np.asarray(im.crop(BOX)).astype(float); m=np.maximum.reduce([poly(SHAPE,1.2),poly([(265,56),(286,66),(299,76),(287,94),(280,102),(273,96),(268,80)],1.5),poly([(410,56),(407,70),(400,84),(392,74)],1.5),poly([(360,170),(398,168),(398,194),(384,198),(366,192)],1.5)]); m=np.asarray(Image.fromarray((m*255).clip(0,255).astype('uint8')).resize(b,Image.LANCZOS)).astype(float)[...,None]/255; im.paste(Image.fromarray((a*(1-m)+q*m).clip(0,255).astype('uint8')),BOX[:2])
    im.save(W+'c_sarra_y.png')
