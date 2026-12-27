# style D for any other pose, step 1: traced sprite, current picture, both on one canvas as large as the frame needs, and the guide. wc1.py <loop> ...
import sys,os,glob,json; sys.path[:0]=['build/hero','tools','build/klein']
import numpy as np, scipy.ndimage as nd, src, deep
from PIL import Image
from faithsheet import G
from deep import leather
KX,KY=960/52/1.2,960/52; PAD=24; F=['build/klein/pose/']
g=lambda x,r:np.stack([nd.gaussian_filter(x[...,c],r) for c in range(3)],2)
within=lambda x,m,r:g(x*m[...,None],r)/np.maximum(nd.gaussian_filter(m*1.,r),.03)[...,None]
def olive(a):   # the blue trousers green
    r,gg,b=(a[...,i].astype(float) for i in range(3)); y=(r*77+gg*151+b*28)/256; k=np.clip((b-r-8)/12,0,1)*(gg>=r-2)*np.clip((185-y)/20,0,1); return np.dstack([r+(y*.96-r)*k,gg+(y*1.05-gg)*k,b+(y*.38-b)*k])
def effects(t):   # what is not him: sparkles, flames, torches, blades, the flask (in the sprite's pixels)
    im=src.raw(*t); a=np.asarray(im).astype(int); on=a[...,3]>0; r,gg,b=a[...,0],a[...,1],a[...,2]; v=t[:2]; e=np.zeros(on.shape,bool); s=np.ones((3,3))
    if v in ((3,15),(3,20)): e|=src.sparkles(im)
    if v in ((4,17),(4,49)): e|=src.dust(im,v[1]==17)
    if v[0]==4 and v[1] in (47,48,49):
        f=on&(gg>r+45)&(gg>120)|src.green(im); f=nd.binary_dilation(f,s)&on&~((r>150)&(b<gg-20)&(r>gg)); f=nd.binary_fill_holes(nd.binary_closing(np.pad(f,3),s,iterations=2))[3:-3,3:-3]&on if v[1]==49 else f; d=on&(a[...,:3].max(2)<70)
        if f.any():
            c=np.array(nd.center_of_mass(f)); yy,xx=np.mgrid[:on.shape[0],:on.shape[1]]; f|=d&(abs(xx-c[1])<5)&(yy>c[0]-3)&(yy<c[0]+14)&((abs(xx-on.shape[1]/2)>4)|(v[1]!=49))
        e|=nd.binary_closing(np.pad(f,3),np.ones((3,1)),iterations=2)[3:-3,3:-3]&on&(f|d)
    if v==(3,38): e|=nd.binary_dilation(on&(b>r+60)&(b>150),s)&on
    if v==(3,33): e|=nd.binary_closing(on&(((r>140)&(gg<90)&(b<110))|((b>gg+35)&(r>gg+25))|((r>220)&(gg>120)&(b<70))),s,iterations=2)
    if v==(4,53): 
        w=on&(abs(r-b)<50)&(r>120); hand=on&(r-b>50)&(r>150); ys=np.where(hand.any(1))[0]; w[ys.min() if len(ys) else 0:]=False; e|=w
    return e
def make(L,n):
    t=(*map(int,L.split('-')),n); c=src.cel(*t); w,h=c.size; W=int(np.ceil(((w+6)*KX+2*PAD)/8)*8); H=int(np.ceil(((h+6)*KY+2*PAD)/8)*8); D=F[0]+L+'/'; os.makedirs(D,exist_ok=True); deep.y=np.full((H,1),300)
    big=lambda a,q=0:np.asarray(Image.fromarray(a).resize((round(w*KX),round(h*KY)),q)); at=(round(PAD+3*KY),round(PAD+3*KX)); a=np.asarray(c); col=olive(a[...,:3]); 
    if t[0]==4: # QFG4's darker vest in QFG3's brown
        r,gg,b=(col[...,i] for i in range(3)); m=(r-gg>18)&(r-b>14)&(r<150)&(r<gg*1.95); col=np.where(m[...,None],col*[1.08,1.12,1.02],col)
    col=np.where(a[...,3:]>0,col,G).clip(0,255).astype('uint8'); s=np.tile(np.uint8(G),(H,W,1)); b=big(col); s[at[0]:at[0]+b.shape[0],at[1]:at[1]+b.shape[1]]=b
    E=effects(t); clean=np.zeros((H,W),bool); b=big((E*255).astype('uint8')); clean[at[0]:at[0]+b.shape[0],at[1]:at[1]+b.shape[1]]=b>0
    q=s[...,0].astype(int)*65536+s[...,1].astype(int)*256+s[...,2]; cs,inv=np.unique(q,return_inverse=True); inv=inv.reshape(q.shape); best=np.full(q.shape,-1.); lab=np.zeros(q.shape,int)
    for i in range(len(cs)):
        v=nd.gaussian_filter((inv==i).astype(np.float32),(9,7.5)); m=v>best; best[m]=v[m]; lab[m]=i
    tr=g(np.stack([cs[lab]>>16,cs[lab]>>8&255,cs[lab]&255],2).astype(float),3)
    p=Image.open(f'art/hero/{L}-{n}.png').convert('RGBA'); p=np.asarray(p).astype(float); p[...,:3]*=p[...,3:]/255; sz=(round((w+6)*KX),round((h+6)*KY)); P=np.stack([np.asarray(Image.fromarray(p[...,i].astype('float32')).resize(sz,1)) for i in range(4)],2).clip(0,255)
    now=np.zeros((H,W,4)); now[PAD:PAD+sz[1],PAD:PAD+sz[0]]=P; al=now[...,3:]/255; comp=now[...,:3]+G*(1-al); gr=olive(comp); mt=np.abs(tr-G).sum(2)>30
    ew=nd.gaussian_filter(nd.binary_dilation(clean,iterations=14)*1.,4)[...,None]; base=gr*(1-ew)+tr*ew; mn=np.abs(base-G).sum(2)>30   # nothing of the effects under the paint
    b2=base+(within(tr,mt,12)-within(base,mn,12))*.85*nd.gaussian_filter((mn|mt)*1.,1.5)[...,None]
    fl=tr
    if t[1] in (2,47,48,49) and t[2] in (0,2,4):   # the chest flat
        SG={0:22,2:38,4:30}[t[2]]; top=np.where(mt.any(1))[0][0]; yy=np.arange(H)[:,None]-top; m=leather(tr)&(yy<385)&(yy>(260 if t[2] else 210)); f=m*1.; s1=lambda v:nd.gaussian_filter1d(nd.gaussian_filter1d(v,SG,axis=1),4,axis=0); q=np.stack([s1(tr[...,i]*f) for i in range(3)],2)/np.maximum(s1(f),.03)[...,None]; wt=nd.gaussian_filter(f,3)[...,None]*.8; fl=tr*(1-wt)+q*wt
    sv=lambda x,k:Image.fromarray(x.clip(0,255).astype('uint8')).save(D+f'{k}{n}.png')
    sv(s,'src'); sv(tr,'trace'); sv(comp,'now'); sv(b2,'col'); sv(fl,'flat'); sv(fl*.55+b2*.45,'guide'); sv(clean*255.,'eff'); u=now.copy(); u[...,:3]=np.where(al>0,now[...,:3]/np.maximum(al,1/255),0); sv(u,'rgba'); json.dump([w,h,W,H],open(D+f'size{n}.json','w'))
if __name__=='__main__':
    for L in sys.argv[1:]:
        for f in sorted(glob.glob(f'art/hero/{L}-*.png')):
            n=f[:-4].split('-')[-1]
            if n.isdigit(): make(L,int(n))
        print(L,flush=True)
