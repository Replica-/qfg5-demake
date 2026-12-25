"""Sarra's trousers as in QFG5 (two plain close legs, the purple piece running down between them, no beads) and softer kohl. From c_sarra_Q.png (after sarraclothes.py). guide -> d_sarra10.png; paint -> v_sarra10_*.png; join <take> -> c_sarra_y.png (- = as drawn)"""
import sys; A=sys.argv[1:]; R='E:/development/qfg5-demake/'; W=R+'build/folk/'; sys.path[:0]=[R+'tools']; sys.argv=sys.argv[:1]
import numpy as np, scipy.ndimage as nd
from PIL import Image,ImageDraw
G=nd.gaussian_filter; y,x=np.mgrid[0:1088,0:832].astype(float); BOX=(186,392,638,792)
def poly(P,b=.5): m=Image.new('L',(832*4,1088*4)); ImageDraw.Draw(m).polygon([(u*4,v*4) for u,v in P],fill=255); m=np.asarray(m.resize((832,1088),Image.LANCZOS)).astype(float)/255; return G(m,b) if b else m
def base(): return np.asarray(Image.open(W+'c_sarra_Q.png').convert('RGB')).astype(float)
def cloth(a):
    r,g,b=[a[...,i] for i in range(3)]; m=(g>r*1.75)&(b>r*1.25)&(poly([(180,402),(640,402),(640,592),(300,592),(300,780),(180,780)],0)>.5); m=nd.binary_closing(m,iterations=4); l,n=nd.label(m); return l==1+np.argmax(nd.sum(m,l,range(1,n+1)))
LEFT=[(170,400),(240,400),(262,425),(285,441),(303,458),(327,495),(303,535),(289,562),(287,640),(288,768),(222,770),(170,640)]
SHIN=[(372,512),(397,523),(470,500),(597,464),(650,470),(650,600),(372,600)]; THIGH=[(360,495),(372,470),(395,441),(430,417),(445,400),(650,400),(650,520),(470,540),(420,520)]
def limb(m,R_):                                              # a round limb lit from the upper left
    d=nd.distance_transform_edt(m>.5).clip(0,R_)/R_; h=G(np.sqrt(np.clip(1-(1-d)**2,0,1))*R_,3.2); gy,gx=np.gradient(h); n=np.sqrt(gx*gx+gy*gy+1); return np.clip((.52*gx+.50*gy+.70)/n,0,1)
def fold(P,w,q):                                              # a soft crease: dark, with light beside it
    L=Image.new('L',(832,1088)); ImageDraw.Draw(L).line(P,fill=255,width=2,joint='curve'); m=G(np.asarray(L).astype(float)/255,w); m/=m.max(); return -q*m+q*.75*np.roll(m,(-round(w*1.5),-round(w*1.2)),(0,1))
if A[0]=='guide':
    a=base(); src=a.copy(); old=cloth(a); om=G(nd.binary_dilation(old,iterations=1).astype(float),.7); inside=nd.binary_dilation(old,iterations=1)
    g=np.random.default_rng(6); n=G(g.normal(size=x.shape),(14,2)); n/=n.std()
    wood=np.array((74,40,22.))*(1+.10*n)[...,None]*(.62+.38*np.clip((y-496)/80,0,1))[...,None]; near=nd.map_coordinates(src[...,0],[y,(x+17).clip(0,831)],order=1),nd.map_coordinates(src[...,1],[y,(x+17).clip(0,831)],order=1),nd.map_coordinates(src[...,2],[y,(x+17).clip(0,831)],order=1); f=np.where((y<586)[...,None],wood,np.dstack(near)*.72)
    P=poly([(236,400),(262,425),(285,441),(303,458),(327,495),(343,499),(360,495),(372,470),(395,441),(430,417),(436,400)],.6); c=np.array((86,36,110.))*(1.02-.45*np.clip((y-440)/56,0,1)-.10*np.abs((x-344)/40).clip(0,1))[...,None]; f=f*(1-P[...,None])+c*P[...,None]
    teal=lambda l,cr: np.array((10,132,104.))*np.clip(.34+.86*l+cr,.22,1.3)[...,None]+np.array((26,40,36.))*np.clip(l+cr-.86,0,1)[...,None]*3
    T=[(THIGH,44,[([(436,440),(470,450),(520,452)],3.5,.10),([(425,470),(455,480),(500,480)],4,.10)]),(SHIN,34,[([(560,488),(588,498),(604,520)],3.2,.12),([(548,500),(570,512),(580,534)],3.2,.10),([(402,532),(410,548),(408,566)],2.6,.08)]),(LEFT,42,[([(250,440),(272,466),(300,482)],4,.09),([(226,556),(252,566),(284,560)],3.4,.12),([(224,575),(250,584),(282,578)],3.4,.09),([(236,742),(258,750),(284,746)],2.6,.08)])]
    for Q,r_,F in T:
        m=poly(Q,0)*inside; sh=G(np.roll(m,(5,3),(0,1)),4)[...,None]; f=f*(1-.42*sh); cr=sum(fold(*u) for u in F)+.022*n; m=G(m,.7)[...,None]; f=f*(1-m)+teal(limb(poly(Q,0)*inside,r_),cr)*m
    a=a*(1-om[...,None])+f*om[...,None]
    for (p,q,d) in (((226,765.5),(287,763),1),): a*=(1-.45*np.exp(-((y-(p[1]+(x-p[0])*(q[1]-p[1])/(q[0]-p[0])))/1.8)**2)*((x>225)&(x<287)))[...,None]    # hem
    row=G(src[783:789].mean(0),(1.5,0)); bd=poly([(226,765),(288,763),(284,784),(228,784)],.8)*np.clip((786-y)/5,0,1); a=a*(1-bd[...,None])+row[None]*bd[...,None]; fs=poly([(222,764),(292,762),(296,812),(222,812)],.5)*(src[...,0]>src[...,2]*1.6)*((x>226)&(x<289)); a*=(1-.36*np.exp(-np.clip(y-765,0,99)/13)*G(fs,1))[...,None]      # bare ankle, no beads
    e=np.maximum(poly([(300,122),(362,122),(362,156),(300,156)],2),poly([(374,124),(408,124),(408,156),(374,156)],2)); L=a.mean(2); iris=np.maximum(np.exp(-(((x-338)/7.5)**2+((y-140)/6.5)**2)**3),np.exp(-(((x-391.5)/5.5)**2+((y-140)/6.5)**2)**3)); k=np.clip((92-L)/60,0,1)*e*(1-iris)
    away=np.minimum(np.hypot((x-340)/15,(y-141)/8),np.hypot((x-390.5)/10,(y-141)/8)); q=(k*np.clip(.20+.40*(away-1),.18,.58))[...,None]; s=a*(1-q)+np.array((126,82,50.))*q; so=G(s,(1.3,1.3,0)); u=(e*np.clip((away-.95)/.35,0,1)*.55)[...,None]; a=s*(1-u)+so*u                    # kohl: brownish, fading out at the edge
    Image.fromarray(a.clip(0,255).astype('uint8')).save(W+'d_sarra10.png')
elif A[0]=='paint':
    import people as P; run=P.painter()
    run(np.asarray(Image.open(W+'d_sarra10.png').convert('RGB').crop(BOX).resize((1024,904),Image.LANCZOS)),'gouache painting, 1990s Sierra adventure game VGA character art, legs of a katta musician sitting on a tree stump, one leg hanging down, the other drawn up with the foot on the stump, plain close fitting teal trousers with a few soft creases at knee and hip, purple cloth panel in the middle, purple waistband with yellow trim, bare brown furry feet, warm side light from the left, visible brush strokes, painterly','nude, gathered pleats, baggy, jewels, beads, human skin, extra legs, extra feet, cartoon, comic, vector art, flat shading, 3d render, plastic, blurry, text, watermark, frame, border',{'j':(6,.36),'k':(1,.44)},.45,24,.4,W+'v_sarra10_%s.png')
else:
    im=Image.open(W+'d_sarra10.png').convert('RGB'); a=np.asarray(im).astype(float); b=BOX
    if A[1]!='-':
        q=im.copy(); q.paste(Image.open(W+f'v_sarra10_{A[1]}.png').convert('RGB').resize((b[2]-b[0],b[3]-b[1]),Image.LANCZOS),b[:2]); m=nd.binary_dilation(cloth(base()),iterations=1); m=G(m.astype(float),1.2)*(1-poly([(262,424),(285,440),(304,459),(326,493),(343,498),(361,493),(373,471),(396,441),(430,416)],1.5))*np.clip((766-y)/2,0,1)*np.clip((x-188)/4,0,1); a=a*(1-m[...,None])+np.asarray(q)*m[...,None]
    Image.fromarray(a.clip(0,255).astype('uint8')).save(W+'c_sarra_y.png')
