"""After kattamatch.py: Marrak's necklace, every feather drawn by itself, and Sarra's kohl. guide -> d_<name>6.png; paint -> v_<name>6_*.png; join name:take -> c_<name>_y.png (take - = as drawn)"""
import sys; A=sys.argv[1:]; R='D:/development/qfg5-demake/'; W=R+'build/folk/'; sys.path[:0]=[R+'tools']; sys.argv=sys.argv[:1]
import numpy as np, scipy.ndimage as nd
from PIL import Image,ImageDraw,ImageFilter
BOX={'marrak':(286,196,532,518),'sarra':(262,70,436,298)}; Q=6
def curve(P,n=60):
    from scipy.interpolate import CubicSpline
    P=np.array(P,float); t=np.r_[0,np.cumsum(np.hypot(*np.diff(P,axis=0).T))]; return CubicSpline(t,P)(np.linspace(0,t[-1],n))
class Pen:
    def __init__(s,a,box): s.b=box; s.im=Image.fromarray(a.astype('uint8')).crop(box).resize(((box[2]-box[0])*Q,(box[3]-box[1])*Q),Image.BICUBIC)
    def p(s,P): return [((x-s.b[0])*Q,(y-s.b[1])*Q) for x,y in P]
    def __call__(s,P,c,k=1.,w=0,b=0):
        m=Image.new('L',s.im.size); d=ImageDraw.Draw(m); v=round(255*k); d.line(s.p(P),fill=v,width=max(1,round(w*Q)),joint='curve') if w else d.polygon(s.p(P),fill=v)
        s.im.paste(tuple(int(q) for q in c),(0,0),m.filter(ImageFilter.GaussianBlur(b*Q)) if b else m)
    def back(s,a): b=s.b; o=a.copy(); o[b[1]:b[3],b[0]:b[2]]=np.asarray(s.im.resize((b[2]-b[0],b[3]-b[1]),Image.LANCZOS)); return o
def feather(D,root,mid,tip,wide,seed):
    g=np.random.default_rng(seed); q=curve([root,mid,tip],80); d=np.gradient(q,axis=0); d/=np.hypot(*d.T)[:,None]; n=np.c_[-d[:,1],d[:,0]]; t=np.linspace(0,1,80)
    w=wide*np.interp(t,(0,.10,.16,.30,.55,.80,.93,1),(0,0,.55,1,.92,.62,.30,0)); L,Rr=w*(1+.05*np.sin(t*31+seed)),w*.86*(1+.06*np.sin(t*27+seed*2))
    for s in g.uniform(.35,.85,2): k=np.abs(t-s)<.016; (L if g.random()<.5 else Rr)[k]*=.45                       # where the barbs have parted
    l,r=q+n*L[:,None],q-n*Rr[:,None]; D(list(l+(4,5))+list(r[::-1]+(4,5)),(38,14,10),.55,b=2.2)                       # its shadow on him
    D(list(l)+list(r[::-1]),(222,220,214)); D(list(l)+list(q[::-1]),(168,168,172))
    for i in range(10,76,2):
        for e,s in ((l,1),(r,-1)):
            j=min(79,i+7); c=(120,120,126) if g.random()<.5 else (246,244,238); D([q[i],q[i]*.0+q[j]+(e[j]-q[j])*.97],c,.55,w=.45)
    D(list(l[60:])+list(r[60:][::-1]),(96,92,94),.40,b=.8); D(list(q[:78]),(74,64,58),1,w=.95); D(list(q[:70]-(.35,0)),(236,228,210),.7,w=.35)
    D(list(q[2:14]),(88,48,26),1,w=3.0); D(list(q[4:7]),(196,60,40),1,w=3.1)                                          # bound on with a red thread
if A[0]=='guide':
    a=np.asarray(Image.open(W+'c_marrak_z.png').convert('RGB')).astype(float); y,x=np.mgrid[0:1088,0:832]
    old=(y>232)&(y<336)&(x>292)&(x<498)&(np.ptp(a,axis=2)<62)&(a.min(2)>78); old|=(y>232)&(y<272)&(x>316)&(x<470)&(a.max(2)<112)&(a[...,0]<a[...,1]*2); old=nd.binary_dilation(old,iterations=4)&(y>228)&(np.abs(a-(108,132,96)).sum(2)>50)
    ix=nd.distance_transform_edt(old,return_distances=False,return_indices=True); f=a[ix[0],ix[1]]; s=nd.gaussian_filter(old.astype(float),1)[...,None]; a=a*(1-s)+np.where(old[...,None],nd.gaussian_filter(f,(3,3,0)),a)*s
    z=np.load(W+'kb_marrak.npz')['M'][...,0]; D=Pen(a,BOX['marrak']); C=curve([(322,230),(338,247),(364,260),(394,266),(424,265),(450,256),(468,238)],90)
    D(list(C+(2,5)),(50,20,12),.5,w=8,b=2)
    F=[((331,241),(319,262),(314,296),6.0),((459,248),(471,270),(475,300),5.6),((348,253),(339,282),(337,322),6.6),((444,259),(453,288),(455,324),6.2),((368,261),(363,294),(364,341),7.0),((425,265),(431,298),(430,344),6.8),((397,266),(396,304),(399,357),7.4)]
    for i,(p,m,q,w) in enumerate(F): feather(D,p,m,q,w,i+3)
    D(list(C),(50,32,22),1,w=6.5); g=np.random.default_rng(1)
    for i in range(300): u=C[g.integers(0,90)]+g.normal(0,1.6,2); D([u,u+g.normal(0,2.4,2)+(0,1.2)],((92,62,40),(30,20,14),(126,88,58))[i%3],.8,w=.6)      # the cord is of fur
    o=D.back(a); Image.fromarray(o.clip(0,255).astype('uint8')).save(W+'d_marrak6.png')
    a=np.asarray(Image.open(W+'c_sarra_z.png').convert('RGB')).astype(float); D=Pen(a,BOX['sarra']); K=(16,10,12)
    for u,s,far in ((338,-1,1.),(391.5,1,.64)):                            # s = which way her temple lies
        E=lambda P:[(u+s*px*far,140+py) for px,py in P]
        D(E([(-19,5),(-12,-9),(2,-15),(16,-11),(28,-15),(22,-3),(12,8),(-2,11),(-13,9)]),(60,30,22),.75,b=2.4)          # smoky lid
        D(E([(-13,-7),(0,-13),(13,-9),(17,-4),(2,-9),(-12,-3)]),(34,120,112),.85,b=.9)                              # a little of her teal on it
        D(E([(-20,6),(-14,-3),(-6,-8.5),(4,-9.5),(12,-6),(19,-5),(30,-12),(24,-1),(15,3.5),(8,8),(-2,9.5),(-11,8)]),K,1,b=.35)        # kohl, drawn out to a wing
        D(E(curve([(-13,3.4),(-7,-3.2),(2,-5),(10,-1.2),(13.5,1),(6,5),(-3,6),(-13,3.4)])),(238,228,204),1,b=.25)
        D(E([(5.6*np.cos(t)+.5,5.3*np.sin(t)+.2) for t in np.linspace(0,6.28,30)]),(216,158,40)); D(E([(5.6*np.cos(t)+.5,5.3*np.sin(t)+.2) for t in np.linspace(3.5,5.9,14)]),(120,74,18),.8,w=1.6); D(E([(1.9*np.cos(t)+.5,4.6*np.sin(t)+.2) for t in np.linspace(0,6.28,24)]),K); q=(u-2,137.6); D([(q[0]+1.5*np.cos(t),q[1]+1.5*np.sin(t)) for t in np.linspace(0,6.28,16)],(255,252,244))
        D(E([(-13,9),(-6,13),(4,14),(12,11),(4,12),(-6,11)]),(206,160,112),.5,b=.8)
    o=D.back(a); m=(np.abs(a-np.array((224,176,44))).sum(2)<150)&(x>402); o[m]=a[m]; Image.fromarray(o.clip(0,255).astype('uint8')).save(W+'d_sarra6.png')
elif A[0]=='paint':
    import people as P; run=P.painter()
    T={'marrak':('chest of a katta man with pale tan short fur, necklace of long slender grey and white bird feathers hanging down from a brown fur cord, each feather different, with quill and fine barbs, open red waistcoat',{'j':(6,.30),'k':(1,.38)}),'sarra':('face of a noble katta woman with brown short fur, amber eyes with heavy black egyptian kohl drawn out to winged corners, teal eye shadow, cream muzzle, striped yellow and green headdress, wooden pan pipes',{'j':(6,.24),'k':(1,.32)})}
    for n in A[1:] or T:
        run(np.asarray(Image.open(W+f'd_{n}6.png').convert('RGB').crop(BOX[n]).resize((832,1088),Image.LANCZOS)),'gouache painting, 1990s Sierra adventure game VGA character art, '+T[n][0]+', warm side light from the left, visible brush strokes, painterly','claws, teeth, beads, leaves, human skin, cartoon, comic, vector art, flat shading, 3d render, plastic, blurry, text, watermark, frame, border',T[n][1],.4,24,.4,W+f'v_{n}6_%s.png')
else:
    for w in A[1:]:
        n,t=w.split(':'); b=BOX[n]; im=Image.open(W+f'd_{n}6.png').convert('RGB'); a=np.asarray(im).astype(float)
        if t!='-':
            q=im.copy(); q.paste(Image.open(W+f'v_{n}6_{t}.png').convert('RGB').resize((b[2]-b[0],b[3]-b[1]),Image.LANCZOS),b[:2]); m=np.zeros((1088,832)); c=(300,236,494,372) if n=='marrak' else (300,116,402,164); m[c[1]:c[3],c[0]:c[2]]=1; m=nd.gaussian_filter(m,4)[...,None]; a=a*(1-m)+np.asarray(q)*m
        Image.fromarray(a.clip(0,255).astype('uint8')).save(W+f'c_{n}_y.png')
