"""python build/hero/beltclean.py out_folder keys...|all: traces of the painter's old buckle beside and under the new one (the user saw them) are taken away. The belt's own edges are measured
in the clean columns left and right, belt and leather filled through from there, and the same buckle (brass.py) laid on again at its place. Starts from copies in build/hero/before_beltclean (made on the first run)."""
import sys,os,shutil,glob,numpy as np; from PIL import Image; from scipy import ndimage as nd
sys.path.insert(0,'build/hero'); from brass import brass
KEEP='build/hero/before_beltclean/'; os.makedirs(KEEP,exist_ok=True)
def lum(a): return a[...,:3].max(2)
def find(a):
    """middle and size of the buckle: gold frame with a dark brown middle"""
    r,g,b=a[...,0],a[...,1],a[...,2]; H,W=r.shape; Y=np.mgrid[:H,:W][0]
    gold=(r>58)&(r<215)&(g>r*.695)&(g<r*.86)&(b<r*.45)&(a[...,3]>200)&(Y>H*.3)&(Y<H*.62); L,n=nd.label(nd.binary_opening(nd.binary_fill_holes(gold),np.ones((9,5))))      # its middle has the same hue
    best=None
    for i in range(1,n+1):
        y,x=np.nonzero(L==i); h,w=np.ptp(y)+1,np.ptp(x)+1
        if not(14<=h<=36 and 8<=w<=36 and len(y)>.7*h*w): continue
        c=a[int(y.mean())-1:int(y.mean())+2,int(x.mean())-1:int(x.mean())+2,:3].mean((0,1)); 
        if not(35<c[0]<125 and c[0]>c[2]+15): continue
        if best is None or len(y)>best[0]: best=(len(y),(x.min()+x.max()+1)/2-.5,(y.min()+y.max()+1)/2-.5,w,h)
    return best and best[1:]
def edges(a,cx,cy,w,h):
    """upper and lower edge of the belt for every column"""
    H,W=a.shape[:2]; l=lum(a); al=a[...,3]>200; T=[]
    for c in range(max(0,int(cx-3.2*w)),min(W,int(cx+3.2*w)+1)):
        if abs(c-cx)<.92*w: continue
        y0=int(cy-h*.8); q=np.nonzero((l[y0:int(cy+h*.8),c]<58)&al[y0:int(cy+h*.8),c])[0]
        if len(q)<6: continue
        g=max(np.split(q,np.nonzero(np.diff(q)>1)[0]+1),key=len)
        if .35*h<len(g)<1.05*h: T.append((c,g[0]+y0-.5,g[-1]+y0+.5))
    if len(T)<8: return None
    T=np.array(T,float); X=T[:,0]-cx; two=(X<0).sum()>=5 and (X>0).sum()>=5; out=[]
    for k in (1,2):
        keep=np.ones(len(X),bool)
        for _ in range(5):
            p=np.polyfit(X[keep],T[keep,k],2 if two else 1); r=np.abs(np.polyval(p,X)-T[:,k]); keep=r<=max(1.2,1.6*np.median(r))
            if keep.sum()<6: return None
        out.append(p)
    x=np.arange(W)-cx; t,b=np.polyval(out[0],x),np.polyval(out[1],x); m=int(cx)
    if not(.35*h<b[m]-t[m]<1.1*h and abs((t[m]+b[m])/2-cy)<.35*h): return None
    return t,b
def through(a,hole,src):
    """colours of `src` led smoothly through `hole`"""
    ix=nd.distance_transform_edt(~src,return_distances=False,return_indices=True); z=a[...,:3].copy(); z[hole]=a[ix[0],ix[1],:3][hole]
    y,x=np.nonzero(hole)
    if not len(y): return z
    s=(slice(max(0,y.min()-3),y.max()+4),slice(max(0,x.min()-3),x.max()+4)); q,hh,ok=z[s].copy(),hole[s],(hole|src)[s]
    n=np.zeros(hh.shape); K=np.array([[0,1,0],[1,0,1],[0,1,0]],float); n=np.maximum(nd.convolve(ok.astype(float),K,mode='constant'),1)
    for _ in range(500):
        m=np.stack([nd.convolve(q[...,c]*ok,K,mode='constant')/n for c in range(3)],-1); q[hh]=m[hh]
    z[s]=np.where(hh[...,None],q,z[s]); return z
DEEP={'3-0-2-4':8,'3-0-2-5':18}      # marks further down the skirt
def clean(a,deep=0):
    a=a.astype(float); f=find(a)
    if f is None: return None,'no buckle found'
    cx,cy,w,h=f; e=edges(a,cx,cy,w,h)
    if e is None: return None,'belt not measured'
    t,b=e; H,W=a.shape[:2]; yy,xx=np.mgrid[:H,:W].astype(float); dx=np.abs(xx-cx); t,b=t[None]+0*yy,b[None]+0*yy; op=a[...,3]>200
    zone=dx<1.35*w; low=np.maximum(b+8,np.where(dx<w,cy+h/2+15+deep-6*(dx/w)**2,0)); up=np.minimum(t-6,np.where(dx<.7*w,cy-h/2-5,1e9)); l=lum(a)
    inb=(yy>t)&(yy<b); hole=zone&(yy>up)&(yy<low)&op; far=(yy>cy-3*h)&(yy<cy+3*h)
    z=through(a,hole,op&~hole&~((yy>t-3)&(yy<b+3))&(l>45)&(a[...,0]>a[...,2]*1.3)&far)      # leather everywhere in the hole
    bz=dx<1.15*w; band=through(a,bz&(yy>t-5)&(yy<b+5)&op,op&(yy>t+2.5)&(yy<b-2.5)&(l<40)&~bz)
    k=nd.gaussian_filter(np.clip(np.minimum(yy-t,b-yy)+.5,0,1),1.5); kb=k*bz; new=np.where(bz[...,None],z*(1-kb[...,None])+band*kb[...,None],a[...,:3])      # belt over leather, its edge as soft as elsewhere
    side=np.where(yy<(t+b)/2,yy<t-2.5,yy>b+2.5)&~bz; new=np.where(side[...,None],z,new)
    m=nd.gaussian_filter(((dx<np.where((yy>t-3)&(yy<b+3),1.05,1.25)*w)&(yy>up+1)&(yy<low-1)).astype(float),(1.2,2.2))*hole; o=a.copy(); o[...,:3]=a[...,:3]*(1-m[...,None])+new*m[...,None]
    p=np.polyfit(np.arange(W)[int(max(0,cx-w)):int(cx+w)]-cx,((t+b)/2)[0][int(max(0,cx-w)):int(cx+w)],1)[0]; return brass(o,cx,cy,w/.88,h/.88,float(np.clip(p,-.45,.45))),(cx,cy,w,h)
FULL=set("""3-5-2-0 3-5-4-0 3-0-2-0 3-0-2-1 3-0-2-2 3-0-2-3 3-0-2-4 3-0-2-5 3-0-2-6 3-0-2-7 3-0-4-7 3-1-2-1 3-1-2-2 3-1-4-2 3-1-4-4 3-2-2-0 3-2-2-1 3-2-2-2 3-2-2-3 3-2-2-4 3-2-2-5 3-2-2-6 3-2-4-2 3-2-4-4 3-2-4-5
3-43-0-3 3-43-0-4 3-43-0-5 3-6-0-0 4-16-0-0 4-16-0-1 4-16-0-2 4-16-0-3 4-16-0-4 4-16-0-5 4-16-0-7 4-16-0-8 3-140-0-1 3-140-0-3 3-140-0-4 3-140-0-7 3-140-0-8 3-140-1-3 4-49-2-0 4-49-2-2 4-49-2-3 4-49-2-4 4-49-4-5 4-53-0-1""".split())      # looked at one by one; from the side the wide filling eats sleeves and tilts the belt
def slivers(a):
    """the other frames: only the thin gold pieces round the buckle go, nothing else is touched"""
    a=a.astype(float); f=find(a)
    if f is None: return None,'no buckle found'
    cx,cy,w,h=f; H,W=a.shape[:2]; yy,xx=np.mgrid[:H,:W].astype(float); r,g,b=a[...,0],a[...,1],a[...,2]; e=((np.abs(xx-cx)/(w/2+1.5))**4+(np.abs(yy-cy)/(h/2+1.5))**4)**.25; op=a[...,3]>200
    near=(np.abs(xx-cx)<w/2+13)&(np.abs(yy-cy)<h/2+5)&op&(e>1); base=nd.median_filter(r,15); s=near&(r>50)&(g>r*.71)&(b<r*.62)&(r-base>12)&(r<235)
    L,n=nd.label(s,np.ones((3,3))); s=np.isin(L,[i for i in range(1,n+1) if 4<=(L==i).sum()<=170])
    if not s.any(): return None,'nothing to take away'
    hole=nd.binary_dilation(s,iterations=2)&(e>1)&op; z=through(a,hole,op&~hole&(e>1.12)); m=nd.gaussian_filter(hole.astype(float),.7)*(e>1)*op; a[...,:3]=a[...,:3]*(1-m[...,None])+z*m[...,None]; return a,f
if __name__=='__main__':
    out=sys.argv[1]; os.makedirs(out,exist_ok=True); K=sys.argv[2:]
    if K==['all']: K=sorted(os.path.basename(p)[:-4] for p in glob.glob('art/hero/[34]-*.png') if not p.endswith('p.png') and os.path.exists('build/hero/before_buckle/'+os.path.basename(p)))
    ok=[]
    for k in K:
        s=f'art/hero/{k}.png'
        if not os.path.exists(KEEP+k+'.png'): shutil.copy(s,KEEP+k+'.png')
        q=np.asarray(Image.open(KEEP+k+'.png').convert('RGBA')); r,i=clean(q,DEEP.get(k,0)) if k in FULL else slivers(q)
        if r is None: print(k,i); continue
        Image.fromarray(r.clip(0,255).round().astype('uint8')).save(f'{out}/{k}.png'); ok.append(k)
    print(len(ok),'of',len(K),'cleaned'); open(out+f'/list{K[0]}.txt','w').write(' '.join(ok))
