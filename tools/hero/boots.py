"""boots(paint, key, sx, sy): the boots stand where QFG3 has them, one before the other, with its lights on them; the paint only gives the leather."""
import sys; sys.path[:0]=['build/hero']; import numpy as np, src, varplan; from PIL import Image; from scipy import ndimage as nd
G=nd.gaussian_filter; ST=lambda x,a,b:np.clip((x-a)/(b-a),0,1)**2*(3-2*np.clip((x-a)/(b-a),0,1))
def mask(key):
    a=np.asarray(src.cel(*key)).astype(int); c=a[...,:3]; mx,mn=c.max(2),c.min(2); H=a.shape[0]; b=(a[...,3]>0)&(mx<112)&(mx-mn<=14); r,g=c[...,0],c[...,1]; brown=(a[...,3]>0)&(r-c[...,2]>22)&(r<190)
    L,n=nd.label(b,np.ones((3,3))); o=np.zeros_like(b)
    for i in range(1,n+1):
        m=L==i; ring=nd.binary_dilation(m,np.ones((3,3)))&~m&(a[...,3]>0); 
        if m.sum()<12 or (ring.sum() and brown[ring].mean()>.3): continue
        o|=m
    return nd.binary_closing(o,np.ones((2,2)))&(a[...,3]>0)|o, mx
def up(v,sx,sy,w,h,bg):
    old=src.BG; src.BG=(bg,)*3; q=Image.fromarray(v.clip(0,255).astype('uint8')); f=varplan.crisp(Image.merge('RGBA',[q]*3+[Image.new('L',q.size,255)]),sx,sy).resize((w,h)); src.BG=old; return np.asarray(f)[...,0].astype(float)
def boots(paint,key,sx,sy,ground=(108,132,96)):
    h,w=paint.shape[:2]; m,mx=mask(key)
    if m.sum()<20: return paint
    k=G(up(m*255.,sx,sy,w,h,0),.16*sx)/255; k=ST(k,.35,.65); full=np.asarray(src.cel(*key))[...,3]>0; fig=ST(G(up(full*255.,sx,sy,w,h,0),.16*sx)/255,.35,.65)
    sm=np.where(m,mx,0).astype(float); lit=G(up(sm,sx,sy,w,h,0),.34*sx)/np.maximum(G(up(m*255.,sx,sy,w,h,0),.34*sx)/255,.2)          # QFG3's grey lights, softened
    d=nd.distance_transform_edt(k>.5)/sx; body=11+12*ST(d,.0,1.6); v=body+np.clip(lit-14,0,90)*1.15; v=v[...,None]*np.array([1.04,1.0,.97])
    p=paint.astype(float); hi=(p-G(p,(sx*.6,sx*.6,0))).clip(-22,30)*.35; q=v+hi
    # where paint has a boot and the sprite nothing: ground again
    dark=(p.max(2)<78); near=nd.binary_dilation(k>.5,iterations=int(sx*2.5)); y=np.nonzero(m)[0]; top=(y.min()+3+1.5)*sy; out=G((dark&near&(fig<.4)&(np.arange(h)[:,None]>top)).astype(float),1.0); out=np.clip(out*2.2,0,1)*(1-fig)
    out=np.maximum(out,((1-fig)*nd.gaussian_filter(near.astype(float),2)*(np.arange(h)[:,None]>top))*(nd.distance_transform_edt(fig<.5)<sx*2.5))[...,None]
    p=p*(1-out)+np.array(ground,float)*out; k=k[...,None]; return (p*(1-k)+q*k).clip(0,255).astype('uint8')
def trousers(paint,key,sx,sy):
    """QFG3's shading between and along the legs, over the painted cloth."""
    h,w=paint.shape[:2]; a=np.asarray(src.cel(*key)).astype(float); r,g,b=a[...,0],a[...,1],a[...,2]; m=(a[...,3]>0)&(b>r+8)&(g>=r-2)&(b<g*1.35)&(b>38)&(b<200)
    if m.sum()<30: return paint
    med=np.median(g[m]); f=up(np.where(m,g,med),sx,sy,w,h,int(med)); mm=up(m*255.,sx,sy,w,h,0)/255; p=paint.astype(float); blue=np.clip((p[...,2]-p[...,0]-4)/14,0,1)*np.clip((p[...,2]-p[...,1]*.92)/8,0,1); mk=G(np.minimum(mm,nd.grey_closing(blue,(7,7))),1.2)
    if (mk>.8).sum()<50: return paint
    W=lambda x,t:G(x*mk,t)/np.maximum(G(mk,t),.02); gg=p[...,1]; want=np.log(np.maximum(W(f,.42*sx),18)/med)*.95; have=np.log(np.maximum(W(gg,.7*sx),18)/np.median(gg[mk>.8])); q=np.exp(np.clip(want-.6*have,-.75,.18)*mk)
    gain=np.clip((np.array([86,121,134.])/np.maximum(np.median((p*q[...,None])[mk>.8],0),20))**.85,.6,1.6); p=p*(1+(gain-1)*mk[...,None]); z=p*q[...,None]; t=z[...,1]; lim=np.where(t>128,128+(t-128)*.35,t)/np.maximum(t,1); z=z*(1+(lim-1)*mk)[...,None]; return z.clip(0,255).astype('uint8')

def colour(key,sx,sy,w,h):
    old=src.BG; src.BG=(108,132,96); f=varplan.crisp(src.plate(src.split(src.cel(*key))),sx,sy).resize((w,h)); src.BG=old; f=np.asarray(f).astype(float); return G(f,(.4*sx,.4*sx,0))
def mend(paint,key,sx,sy):
    """What the painter left out (a hand, a foot) from the sprite, and the gold buckle."""
    h,w=paint.shape[:2]; a=np.asarray(src.cel(*key)).astype(int); c=a[...,:3]; on=a[...,3]>0; g=colour(key,sx,sy,w,h); p=paint.astype(float)
    fig=G(up(nd.binary_dilation(on)*0+on*255.,sx,sy,w,h,0),.2*sx)/255; far=np.abs(p-np.array([108,132,96.])).max(2); bare=(far<34)&(fig>.8); bare=nd.binary_opening(bare,iterations=max(1,int(sx*.45))); L,n=nd.label(bare)
    if n: sz=nd.sum(bare,L,range(1,n+1)); bare=np.isin(L,1+np.nonzero(sz>sx*sy*3)[0])
    if bare.any(): k=np.clip(G(nd.binary_dilation(bare,iterations=int(sx*.8)).astype(float),.35*sx)*fig,0,1)[...,None]; p=p*(1-k)+g*k
    r,gg,b=c[...,0],c[...,1],c[...,2]; H=a.shape[0]; gold=on&(r>195)&(gg>r*.79)&(b<150)&(r-b>75); black=on&(c.max(2)<45); L,n=nd.label(gold,np.ones((3,3))); bk=np.zeros_like(on)
    for i in range(1,n+1):
        m=L==i
        if m.sum()<=14 and nd.binary_dilation(m,np.ones((3,3)))[black].sum()>=2: bk|=m
    y,x=np.nonzero(bk)
    if 2<=len(y)<=16 and np.ptp(y)<=4 and np.ptp(x)<=5:
        bx=np.zeros_like(on); bx[y.min():y.max()+1,x.min():x.max()+1]=True; k=np.clip(G(up((bx&on)*255.,sx,sy,w,h,0),.22*sx)/255*1.25-.12,0,1); yy,xx=np.mgrid[0:h,0:w]; cy,cx=((y.min()+y.max()+1)/2+3)*sy,((x.min()+x.max()+1)/2+3)*sx; ry,rx=max(1.3,np.ptp(y)/2+.5)*sy,max(1.1,np.ptp(x)/2+.5)*sx
        e=np.maximum(np.abs(yy-cy)/ry,np.abs(xx-cx)/rx); k=k*(1-ST(e,.85,1.0)); t=np.clip(.55-(yy-cy)/ry*.35-(xx-cx)/rx*.12,0,1)[...,None]; col=np.array([120,78,22.])*(1-t)+np.array([252,214,112.])*t; col=np.where((e<.5)[...,None],col*.52,col); col=G(col,(.12*sx,.12*sx,0)); p=p*(1-k[...,None])+col*k[...,None]
    return p.clip(0,255).astype('uint8')
