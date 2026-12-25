"""The fighter of the selection screen (3-140-1-0 to 5), run after faces140.py: one straight sword in all frames instead of jagged ones, 1-0 made from 1-1 (its hand lay below the
belt, with a second one beside it). From build/folk/f140 (as faces140.py leaves them) -> art/hero"""
R='D:/development/qfg5-demake/'
import numpy as np, scipy.ndimage as nd
from PIL import Image,ImageDraw
G=nd.gaussian_filter
def load(c): return np.asarray(Image.open(R+f'build/folk/f140/3-140-1-{c}.png').convert('RGBA')).astype(float)
def grid(a): h,w=a.shape[:2]; return np.mgrid[0:h,0:w].astype(float)
def poly(a,P): h,w=a.shape[:2]; m=Image.new('L',(w*4,h*4)); ImageDraw.Draw(m).polygon([(u*4,v*4) for u,v in P],fill=255); return np.asarray(m.resize((w,h),1))/255.
def warm(a): r,g,b=a[...,0],a[...,1],a[...,2]; return (r>b*1.22)&(r>g*1.06)                     # skin, hair, leather, brass
def dark(a): return a[...,:3].max(2)<70
def wipe(a,m,keep):
    m=nd.binary_dilation((m>.4)&~keep,iterations=1)&~keep; a=a.copy(); a[...,3]*=1-G(m.astype(float),.6).clip(0,1); a[...,3][m]=0
    L,n=nd.label(a[...,3]>40); s=nd.sum(L>0,L,range(1,n+1)); a[...,3]*=np.isin(L,1+np.nonzero(s>400)[0])|(a[...,3]<=40)&False|np.isin(nd.grey_dilation(L,3),1+np.nonzero(s>400)[0]); return a
def near(a,p,q,w,lo=0,hi=1.2):
    y,x=grid(a); d=np.subtract(q,p,dtype=float); n=np.hypot(*d); d/=n; t=((x-p[0])*d[0]+(y-p[1])*d[1])/n; v=abs(-(x-p[0])*d[1]+(y-p[1])*d[0]); return ((t>lo)&(t<hi)&(v<w)).astype(float)
def over(a,c,m): al=a[...,3]/255; o=m+al*(1-m); rgb=(c*m[...,None]+a[...,:3]*(al*(1-m))[...,None])/np.maximum(o,1e-3)[...,None]; return np.dstack([rgb,o*255])
def sword(a,p,q,half=6.6,guard=15):
    K=3; h,w=a.shape[:2]; y,x=np.mgrid[0:h*K,0:w*K]/K; d=np.subtract(q,p,dtype=float); n=np.hypot(*d); d/=n; u=(x-p[0])*d[0]+(y-p[1])*d[1]; v=-(x-p[0])*d[1]+(y-p[1])*d[0]; v=v*(1 if d[0]>0 else -1)     # v > 0: the lower edge
    wd=half*(1-.30*u/n)*np.clip((n-u)/26,0,1)**.62; m=np.clip((wd-abs(v))*K,0,1)*(u>0)*(u<n); s=v/np.maximum(wd,.5); g=G(np.random.default_rng(4).normal(size=y.shape),4); g/=g.std()
    c=np.where((s<0)[...,None],(214,224,234.),(140,160,186.)); c=c+(1-abs(s))[...,None]*np.where((s<0)[...,None],(18,16,12.),(-14,-12,-6.)); c=c+np.exp(-((s+.05)/.13)**2)[...,None]*28; c=c*(1+.022*g+.05*np.sin(u/17))[...,None]*(1-.42*np.clip((abs(s)-.78)/.22,0,1))[...,None]
    e=np.clip((guard-abs(v))*K,0,1)*np.clip((2.7-abs(u+1.2)-(abs(v)>guard-3)*-.8)*K,0,1); ec=np.array((196,158,70.))*(1.12-.55*np.clip((u+3.5)/5,0,1)-.25*np.clip(v/guard,0,1))[...,None]
    sm=lambda z:z.reshape(h,K,w,K,-1).mean((1,3)); al=sm(m)[...,0]; a=over(a,sm(c*m[...,None])/np.maximum(al,1e-3)[...,None],al); al=sm(e)[...,0]; return over(a,sm(ec*e[...,None])/np.maximum(al,1e-3)[...,None],al)
def front(a,old,m): m=G((m>.5).astype(float),.7)*(old[...,3]/255); return over(a,old[...,:3],m)           # the hand before the hilt
O={}
a=load(1); a=wipe(a,poly(a,[(213,280),(406,280),(406,326),(214,326)]),warm(a)&(grid(a)[1]<215)); bare=a
O[1]=front(sword(a,(217,303),(388,306)),a,poly(a,[(185,280),(213,285),(214,318),(185,320)]))
# the standing pose: the same man, drawn together a little
h,w=load(0).shape[:2]; y,x=np.mgrid[0:h,0:w].astype(float); sy=y*586/593; sh=np.interp(y,(0,120,240,300,400,440,593),(18,18,15,19,28,32,32)); arm=np.clip((y-95)/30,0,1)*np.clip((262-y)/16,0,1); x2=np.where(x<78,78-(78-x)*(1+.40*arm),x); pre=np.dstack([bare[...,:3]*bare[...,3:]/255,bare[...,3]]); q=np.dstack([nd.map_coordinates(pre[...,i],[sy,x2+sh],order=1) for i in range(4)]); b=np.dstack([q[...,:3]/np.maximum(q[...,3:]/255,1e-3),q[...,3]]).clip(0,255)
O[0]=front(sword(b,(193,312),(287,426),6.2,13),b,poly(b,[(168,285),(192,290),(196,306),(186,320),(165,318)]))
a=load(2); y,x=grid(a); grey=(np.ptp(a[...,:3],axis=2)<26)&(a[...,:3].mean(2)<176); z=(poly(a,[(214,192),(236,196),(262,222),(282,238),(280,226),(300,226),(300,252),(276,258),(246,246),(218,212)])>.4)&nd.binary_dilation(nd.binary_opening(grey,iterations=1),iterations=2)&~warm(a); skin=warm(a)&(x>283)&(x<320)&(y>220)&(y<262); a[...,3][z]=0
white=(a[...,:3].min(2)>178)&(a[...,3]>240)&(x>228)&(x<300)&(y>150)&(y<240); i=nd.distance_transform_edt(~nd.binary_erosion(white,iterations=2),return_distances=False,return_indices=True); c=np.dstack([G(a[...,k][i[0],i[1]],2.5) for k in range(3)])
P=[(219,190),(232,201),(248,218),(264,233),(279,244),(286,246),(293,236),(296,227),(282,212),(262,196),(240,178),(226,176)]; m=G(poly(a,P),.6); lo=np.interp(x,(219,232,248,264,279,293),(190,201,218,233,244,248))-y; c=c*(1-.30*np.clip(1-lo/15,0,1))[...,None]; m*=np.clip(1-(lo-13)/7,0,1)+(1-np.clip(1-(lo-13)/7,0,1))*(a[...,3]<200); a=over(a,c,m)
o=nd.binary_dilation(nd.binary_opening(a[...,3]>120,iterations=3),iterations=2); box=(x>214)&(x<300)&(y>180)&(y<264); a[...,3]*=np.where(box,G(o.astype(float),.7),1)   # specks along the sleeve
a=wipe(a,np.maximum(near(a,(326,236),(390,34),17,.02,1.1),0),warm(a)); O[2]=front(sword(a,(326,232),(390,34)),a,poly(a,[(290,226),(318,232),(338,246),(330,275),(290,270)]))
a=load(3); y,x=grid(a); a=wipe(a,np.maximum(near(a,(346,148),(192,22),24,.02),poly(a,[(366,140),(396,150),(396,182),(378,180),(372,166)])*(np.ptp(a[...,:3],axis=2)<70)),warm(a)|dark(a)&(x>338)&(y>146)); O[3]=front(sword(a,(341,143),(196,25)),a,poly(a,[(346,138),(385,140),(390,190),(350,175)]))
a=load(4); y,x=grid(a); a=wipe(a,np.maximum(np.maximum(near(a,(246,78),(20,22),25,-.01),poly(a,[(238,36),(252,36),(249,100),(236,100)])),poly(a,[(280,55),(310,65),(303,82),(290,78)])),warm(a)); O[4]=front(sword(a,(244,77),(24,22)),a,poly(a,[(246,62),(300,62),(312,95),(246,102)]))
a=load(5); y,x=grid(a); a=wipe(a,np.maximum(np.maximum(near(a,(236,99),(18,20),24,.0),poly(a,[(214,84),(240,84),(238,136),(214,136)])),poly(a,[(282,112),(304,112),(304,138),(284,138)])*(np.ptp(a[...,:3],axis=2)<60)),warm(a)&(x>228)); O[5]=front(sword(a,(235,98),(26,23)),a,poly(a,[(238,84),(295,100),(295,125),(240,130)]))
for c,a in O.items(): Image.fromarray(a.clip(0,255).astype('uint8')).save(R+f'art/hero/3-140-1-{c}.png')
