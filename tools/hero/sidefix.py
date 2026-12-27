"""Sneaking sideways, 3-2-0-n and 4-49-0-n: throat, collar, far hand and torch. sidefix.py make <out folder>. Starts from build/hero/before_side."""
import sys,os; sys.path[:0]=['build/hero']; import src,numpy as np; from PIL import Image; from scipy import ndimage as nd; from chestblend import place,tone,skinlike,recolour
B='build/hero/before_side/'; OPEN=[f'{g}-0-{n}' for g in ('3-2','4-49') for n in (3,4,5,6)]; ALL=[f'{g}-0-{n}' for g in ('3-2','4-49') for n in range(8)]
e=lambda d,w=.22: 1/(1+np.exp(-np.clip(d/w,-30,30)))
def load(k,D=B): return np.asarray(Image.open(D+k+'.png').convert('RGBA')).astype(float)
class F:
    def __init__(s,k,a=None):
        s.k=k; s.a=load(k) if a is None else a; s.q=np.pad(np.asarray(src.raw(*map(int,k.split('-'))).convert('RGBA')).astype(int),((3,3),(3,3),(0,0))); t,ox,oy=place(k); s.ox,s.oy=ox+3,oy+3
        s.H,s.W=s.a.shape[:2]; s.zy=s.H/s.q.shape[0]; s.zx=s.W/s.q.shape[1]; s.X=((np.arange(s.W)+.5)/s.zx)[None]; s.Y=((np.arange(s.H)+.5)/s.zy)[:,None]
        s.op=s.q[...,3]>0
    def up(s,m,b=.35): return nd.gaussian_filter(np.asarray(Image.fromarray((m*255).astype('uint8')).resize((s.W,s.H),0))/255.,(s.zy*b,s.zx*b))
    def lay(s,c,m): m=m[...,None]; s.a[...,:3]=s.a[...,:3]*(1-m)+c*m; s.a[...,3]=np.maximum(s.a[...,3],255*m[...,0])
def silhouette(f,x0,x1,y0,y1,grow=.25):
    """Nothing outside the sprite's outline in this window."""
    o=f.up(f.op,.4); w=e(f.X-x0,.1)*e(x1-f.X,.1)*e(f.Y-y0,.1)*e(y1-f.Y,.1); f.a[...,3]*=1-w*(1-np.clip(o*2.4,0,1))
def farhand():
    """One good hand for all of them: 3-2-0-3."""
    f=F('3-2-0-3'); return f
def tip(f):
    r,g,b=[f.q[...,i] for i in range(3)]; m=f.op&(r>140)&(r>g*1.2)&(g>b)&(np.arange(f.q.shape[1])[None]>f.ox+12)&(np.arange(f.q.shape[0])[:,None]>f.oy+14); ys,xs=np.nonzero(m); x1=xs.max(); return x1+1,ys[xs>=x1-1].min()
def hand(f,h):
    (x,y),(hx,hy)=tip(f),tip(h); dx,dy=x-hx,y-hy-(.55 if f.k=='3-2-0-5' else 0); L=8.6 if f.k.startswith('4-49') else 6.6
    L={'4-49-0-2':5.2,'4-49-0-3':5.6,'4-49-0-6':5.6,'3-2-0-5':8.6,'3-2-0-6':5.4}.get(f.k,L)
    # cut the old hand away, lay the new one behind what is left
    cut=e(f.X-(x-L),.12)*e(f.Y-(y-1.6),.1)*e(y+3.6-f.Y,.1); f.a[...,3]*=1-cut
    sh=nd.shift(np.dstack([h.a[...,:3]*h.a[...,3:]/255,h.a[...,3]]),(0,0,0),order=1); P=np.zeros_like(f.a); Y,X=np.mgrid[:f.H,:f.W]; sy=(Y/f.zy-dy)*h.zy; sx=(X/f.zx-dx)*h.zx
    P=np.dstack([nd.map_coordinates(sh[...,i],[sy,sx],order=1) for i in range(4)]); w=(e(f.X-(x-L-.5),.15)*e(f.Y-(y-1.8),.1)*e(y+3.8-f.Y,.1))[...,None]; P*=w
    if f.k.startswith('4-49'): lum=P[...,:3].mean(2,keepdims=True); 
    al=f.a[...,3:]/255; rgb=f.a[...,:3]*al+P[...,:3]*(1-al); A=al+P[...,3:]/255*(1-al); f.a[...,:3]=np.where(A>.01,rgb/np.maximum(A,.01),f.a[...,:3]); f.a[...,3]=A[...,0]*255
def torch(f,t):
    """The clean torch head of 4-49-0-1, scraps round it gone."""
    def spot(g):
        q=g.q; m=g.op&(q[...,:3].max(2)<100)&(q[...,:3].max(2)-q[...,:3].min(2)<14)&(q[...,:3].max(2)>20)&(np.arange(q.shape[1])[None]>g.ox+8); ys,xs=np.nonzero(m); y=ys.min(); return xs[ys==y].mean()+.5,y
    (x,y),(tx,ty)=spot(f),spot(t); silhouette(f,x-5.5,x+4.5,y-.3,y+4.3)
    dx,dy=x-tx,y-ty; Y,X=np.mgrid[:f.H,:f.W]; sy=(Y/f.zy-dy)*t.zy; sx=(X/f.zx-dx)*t.zx; p=np.dstack([t.a[...,:3]*t.a[...,3:]/255,t.a[...,3]]); P=np.dstack([nd.map_coordinates(p[...,i],[sy,sx],order=1) for i in range(4)])
    w=e(f.X-(x-2.4),.12)*e(x+2.4-f.X,.12)*e(f.Y-(y-1.0),.2)*e(y+3.2-f.Y,.2); old=e(f.X-(x-3.2),.1)*e(x+3.2-f.X,.1)*e(f.Y-(y-.4),.2)*e(y+3.0-f.Y,.2)*(f.up(f.q[...,3]*(f.q[...,:3].min(2)>120)>0)<.3)
    f.a[...,3]*=1-old; al=P[...,3:]/255*w[...,None]; b=f.a[...,3:]/255; A=al+b*(1-al); rgb=P[...,:3]*w[...,None]+f.a[...,:3]*b*(1-al); f.a[...,:3]=np.where(A>.01,rgb/np.maximum(A,.01),f.a[...,:3]); f.a[...,3]=A[...,0]*255
def neckmask(f):
    q=f.q; r,g,al=q[...,0],q[...,1],q[...,3]; ox,oy=f.ox,f.oy; top=oy+7
    s=(al>0)&(r>=0x74)&(r>g*1.22); s[:top]=0; s[top,ox+7:]=0; s[oy+18:]=0; s[:,:ox+1]=0; s[:,ox+8:]=0; lab,n=nd.label(s); s=lab==lab[top,ox+3]
    R=[y for y in range(top,oy+18) if s[y].any()]; lo=np.array([np.nonzero(s[y])[0].min() for y in R],float); hi=np.array([np.nonzero(s[y])[0].max()+1 for y in R],float)
    lo,hi=[nd.gaussian_filter1d(v,1.3,mode='nearest') for v in (lo,hi)]; end=R[-1]+1.3; mid=(lo[-1]+hi[-1])/2; c=np.array(R)+.5; hi=np.minimum(hi,ox+6.5); lo=np.maximum(lo,ox+2.9)
    l=np.interp(f.Y,np.r_[c,end],np.r_[lo,mid]); h=np.interp(f.Y,np.r_[c,end],np.r_[hi,mid]); h=h-.35*np.exp(-((f.Y-oy-10.3)/1.3)**2)      # the throat curves into the chin
    l=nd.gaussian_filter1d(np.broadcast_to(np.maximum(l,ox+2.9)*(f.Y<oy+11)+l*(f.Y>=oy+11),l.shape)*1.,f.zy*.8,axis=0,mode='nearest'); return l,h,end,mid
def neck(f):
    ox,oy=f.ox,f.oy; l,h,end,mid=neckmask(f); X,Y=f.X,f.Y; a=f.a; jaw=oy+7.6+np.clip(X-ox-3.6,0,3)*.45; below=e(Y-oy-7,.13)
    fm=skinlike(a)&(a[...,3]>200)&(Y<oy+6.5)&(Y>oy+3)&(X>ox+5.5)&(a[...,0]>a[...,1]*1.32); ft=tone(a,fm)
    # air before the throat, and the vest closed up to the collar behind
    right=h+.95*e(Y-(oy+9.8),.3); air=e(X-right-.1,.1)*e(Y-(oy+7.7),.12)*e(oy+13-Y,.2)*(1-np.clip(f.up(f.op&(np.arange(f.q.shape[0])[:,None]>=oy+9),.3)*2,0,1)); a[...,3]*=1-air
    back=np.zeros_like(f.op); back[oy+7:oy+12,max(0,ox-3):ox+3]=1; need=f.up(f.op&back,.3)*(X<l); ok=(a[...,3]>230)&(a[...,:3].mean(2)<165)&(X<l+.2)&(Y>oy+7.5)&(Y<oy+14); i=nd.distance_transform_edt(~ok,return_distances=False,return_indices=True); fill=np.dstack([nd.gaussian_filter(a[...,j][tuple(i)],4) for j in range(3)]); hole=np.clip(need*1.5,0,1)*np.maximum(np.clip((250-a[...,3])/60,0,1),np.clip((a[...,:3].mean(2)-150)/30,0,1)*(X>ox-.2)); hole=nd.gaussian_filter(nd.grey_dilation(hole,size=(int(f.zy*.5),int(f.zx*.5))),f.zy*.2)*np.clip(need*1.5,0,1); 
    slv=(a[...,3]>200)&(a[...,:3].mean(2)>150)&(X<ox-.2+0*Y); lb,nn=nd.label(slv); slv=np.isin(lb,[i for i in range(1,nn+1) if (lb==i).sum()>f.zy*f.zx*6]); slv=nd.gaussian_filter(nd.binary_dilation(slv,iterations=int(f.zx*.45)).astype(float),f.zx*.18); hole=hole*(1-slv)
    win=ok&(X>ox-4)&(X<ox+1.2)&(Y<oy+12); vest=np.median(a[...,:3][win if win.sum()>200 else ok],0); vm=np.clip(need*1.7,0,1)*e(X-ox+2.6,.45)*e(oy+10.6-Y,.6)*(1-slv); hole=np.maximum(hole,vm); shade=(1-.22*np.exp(-np.maximum(l-1-X,0)/.7))[...,None]; f.lay(vest*shade,hole*e(Y-(oy+7.9),.2))
    a[...,3]*=1-(X<l-.8)*(X>ox-4)*(Y<oy+11)*(Y>oy+7.3)*(1-np.clip(f.up(f.op,.35)*2.2,0,1))
    u=((X-l)/np.maximum(h-l,.5)).clip(0,1); d=np.maximum(Y-jaw,0); lv=.98-.30*np.exp(-(d/1.25)**1.6)-.17*(1-u)**2-.06*(u>.0)*np.clip(u-.86,0,1)/.14
    # tendon from the ear to the pit of the neck, collarbone, a hint of the breast
    v=Y-(oy+10.2); tx=.18+.5*np.clip((Y-oy-6.5)/3.7,0,1); lv+=.055*np.exp(-((u-tx)/.1)**2)*(Y<oy+10.4)-.06*np.exp(-((u-tx-.17)/.1)**2)*(Y<oy+10.4)-.045*np.exp(-((v-.9*abs(u-.6))/.5)**2)*np.sin(np.pi*u)+.035*np.exp(-((v-.5-.5*abs(u-.6))/.35)**2)-.04*np.exp(-((u-.6)/.1)**2)*np.clip((v-.8)/1.5,0,1)
    skin=(ft/ft.mean()+(1-lv)[...,None]*np.array([.22,-.05,-.17]))*(ft.mean()*lv)[...,None]
    col=e(X-l+1.0,.18)*e(h+.9-X,.18)*e(Y-(oy+7.9),.2)*np.where(X>(l+h)/2,e(Y-(oy+9.9),.3),1)*e(1.05*np.clip((end+.9-Y)/1.6,0,1)-abs(X-mid)+np.maximum(h-l,0)*.5+.05,.2)*e(end+.75-Y,.15)
    sh=.87+.11*np.clip((X-l+1)/1.1,0,1)+.02*(X>mid); f.lay(sh[...,None]*np.array([230,225,220]),col*np.where(X<l,1,np.clip(f.up(f.op,.3)*1.6,0,1)))
    if f.k.startswith('4-49'):      # scraps of the old torch on the far sleeve
        q=f.q; wh=(q[...,3]>0)&(q[...,:3].min(2)>120)&(q[...,0]<q[...,1]*1.15); box=e(X-h-.8,.15)*e(Y-(oy+10),.3)*e(ox+13-X,.2)*e(oy+17-Y,.3); dark=nd.gaussian_filter((a[...,:3].mean(2)<165).astype(float),3); f.lay(np.array([196,188,176.])*(.93+.07*np.clip((X-h)/3,0,1))[...,None],np.clip(f.up(wh,.4)*1.5,0,1)*box*np.clip(dark*1.6,0,1))
    m=e(X-l,.14)*e(h-X,.14)*below*e(end-Y,.2); f.lay(skin,m); f.m=m; f.ft=ft
HEAD=[(-1,-1),(14,-1),(14,9.42),(7.75,9.42),(7.25,10),(6.95,10.7),(6.5,10.35),(5.35,9.2),(4.5,8.75),(3.9,8.5),(2.5,8.45),(1.6,9.3),(-1,9.3)]      # sprite pixels from one left of and above the head's corner
TALL,WIDE=1.115,1.03      # QFG3 gives him one row more of face here than when he walks; the head was that of walking
def cleanhead():
    from PIL import ImageDraw
    f=F('3-2-0-0'); m=Image.new('L',(f.W,f.H)); ImageDraw.Draw(m).polygon([((x+f.ox-1)*f.zx,(y+f.oy-1)*f.zy) for x,y in HEAD],fill=255); m=nd.gaussian_filter(np.asarray(m)/255.,f.zy*.12)
    f.a[...,3]*=m; return f
def head(f,g):
    """The head of 3-2-0-0, as tall as the sprite's, in front of neck and collar."""
    X,Y=f.X-(f.ox-1),f.Y-(f.oy-1); f.a[...,3]*=1-e(8.3-Y,.05)*e(11.5-X,.05)*(X>-.5)
    gx=(X-5)/WIDE+5; gy=(Y-1.9)/TALL+1.9; sy=np.broadcast_to((gy+g.oy-1)*g.zy-.5,(f.H,f.W)); sx=np.broadcast_to((gx+g.ox-1)*g.zx-.5,(f.H,f.W))
    P=np.dstack([nd.map_coordinates(c,[sy,sx],order=1) for c in np.moveaxis(np.dstack([g.a[...,:3]*g.a[...,3:]/255,g.a[...,3]]),2,0)]); al=P[...,3:]/255; b=f.a[...,3:]/255; A=al+b*(1-al); rgb=P[...,:3]+f.a[...,:3]*b*(1-al)
    f.a[...,:3]=np.where(A>.01,rgb/np.maximum(A,.01),f.a[...,:3]); f.a[...,3]=A[...,0]*255
def build():
    h=farhand(); t=F('4-49-0-1'); g=cleanhead(); out={}
    for k in ALL:
        f=F(k)
        if k.startswith('4-49') and k[-1] in '0234567': torch(f,t)
        if k in OPEN+['4-49-0-2'] and k!='3-2-0-3': hand(f,h)
        if k in OPEN: neck(f)
        else: silhouette(f,f.ox+5.2,f.ox+12,f.oy+7.6,f.oy+10.5)
        head(f,g); out[k]=f
    return out
if __name__=='__main__':
    O=sys.argv[2]; os.makedirs(O,exist_ok=True)
    for k,f in build().items(): Image.fromarray(f.a.clip(0,255).round().astype('uint8')).save(O+k+'.png')
