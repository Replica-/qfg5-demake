"""Painted head on painted body, cut out: art/hero/<game>-<view>-<loop>-<cel>.png, 3 sprite pixels of margin all round."""
import sys,json,os; sys.path[:0]=['build/hero']
import numpy as np, src, legs; from PIL import Image; from scipy import ndimage as nd; from gold import gold,sheet
P=json.load(open(os.environ.get('PLAN','build/hero/plan.json'))); BG=np.array(src.BG,float); M=3; OUT='art/hero/'
for nm,_,_ in P['heads']:
    if os.path.exists(f'build/hero/raw/{nm}.png') and not os.path.exists(f'build/hero/heads/{nm}.png'): sheet(nm)
CELL={}
for nm,kind,ks in P['heads']:
    if os.path.exists(f'build/hero/heads/{nm}.png'):
        s=Image.open(f'build/hero/heads/{nm}.png')
        for j,k in enumerate(ks): CELL[k]=(s.crop((j%4*384,j//4*384,j%4*384+384,j//4*384+384)),kind)
SHIFT=json.load(open('build/hero/shifts.json')) if os.path.exists('build/hero/shifts.json') else {}
st=lambda x,a,b:np.clip((x-a)/(b-a),0,1)**2*(3-2*np.clip((x-a)/(b-a),0,1))
GR=np.array(src.GREEN,float)
def matte(paint,up,sx):
    """What is painted: not the green ground, within reach of the sprite; and its colours freed of that green."""
    c=paint.astype(float); green=c[...,1]-np.maximum(c[...,0],c[...,2]); far=np.abs(c-GR).max(2); al=1-(1-st(far,16,46))*st(green,5,17)
    al=al*st(up,.02,.14); solid=nd.binary_fill_holes(al>.5)&(nd.distance_transform_edt(up>.5)>sx*1.6); al=np.maximum(al,solid)*1.0
    L,n=nd.label(al>.3)
    if n>1: sz=nd.sum(al>.3,L,range(1,n+1)); al=np.where(np.isin(L,1+np.nonzero(sz<sx*sx*1.2)[0]),0,al)
    al=np.clip(nd.gaussian_filter(al,.7)*1.25-.18,0,1); sure=(al>.97)&(nd.distance_transform_edt(al>.5)>1.6); edge=~sure
    if sure.any(): i=nd.distance_transform_edt(~sure,return_distances=False,return_indices=True); near=c[i[0],i[1]]; w=np.clip(st(green,-4,8)+(al<.9),0,1)[...,None]; c=np.where(edge[...,None],c*(1-w)+near*w,c)
    return al,c
def eyes(a,c):
    """His eyes are as grey as the ground: what is missing in the middle of the face belongs to it. Gaps between locks stay."""
    was=a.copy(); a=a.copy(); L,n=nd.label(a<.97); out=np.unique(np.r_[L[0],L[-1],L[:,0],L[:,-1]]); r,g,b=c[...,0],c[...,1],c[...,2]; skin=(a>.97)&(r>g+22)&(b>g*.55)
    sz=np.bincount(L.ravel())
    for i,o in enumerate(nd.find_objects(L),1):
        if i in out or sz[i]>a.size*.02: continue
        o=tuple(slice(max(0,s.start-4),s.stop+4) for s in o); m=L[o]==i; ring=nd.binary_dilation(m,iterations=3)&~m
        if skin[o][ring].mean()>.3: a[o]=np.where(m,1,a[o])
    # an eye at the edge of the face: ground too narrow to be ground, with skin about it
    k=max(2,round(a.shape[1]*.022)); y,x=np.mgrid[-k:k+1,-k:k+1]; disk=x*x+y*y<=k*k+1; pad=np.pad(a<.6,k+2,constant_values=True)
    o=nd.binary_opening(pad,disk); L,_=nd.label(o); o=np.isin(L,np.setdiff1d(np.unique(np.r_[L[0],L[-1],L[:,0],L[:,-1]]),[0])); open_=nd.binary_dilation(o,iterations=2)[k+2:-k-2,k+2:-k-2]&(a<.97); near=nd.gaussian_filter(((r>g+22)&(b>g*.55)&(a>.6)).astype(float),a.shape[1]*.025)
    hole,m=nd.label(nd.binary_dilation(a<.6)&~open_)
    for i in range(1,m+1):
        w=hole==i
        if near[w].max()>.3 and w.sum()<a.size*.02 and near[w].mean()>.12: a[w]=1
    a[~open_&(near>.3)]=1
    L,n=nd.label((a==1)&(was<.6)); lock=(was>.9)&(r>g+15)&(b<g*.6)           # ground seen through a lock of hair stays ground
    for i in range(1,n+1):
        w=L==i; ring=nd.binary_dilation(w,iterations=3)&~w
        if lock[ring].mean()>.42: z=nd.binary_dilation(w,iterations=2); a[z]=was[z]
    return a
KEEP=set()  # frames whose sleeves lie before the head
SCALE={}   # view: how much bigger its heads are drawn
def frame(key,paint,srcp,sx,sy):
    """paint, srcp: the cell from the painted and unpainted sheet."""
    im=src.cel(*key); h,w=paint.shape[:2]; big=key[1] in src.BIG; foot=None
    if big: im,foot=legs.legs(key)
    al=np.pad(np.asarray(im)[...,3],M).astype(float); up=np.asarray(Image.fromarray(al.astype('uint8')).resize((w,h),Image.BICUBIC)).astype(float)/255
    up=nd.gaussian_filter(up,(sy*.28,sx*.28));
    body,col=matte(paint,up,sx); u=P['use'].get(':'.join(map(str,key))) or P['use'].get(':'.join(map(str,key[1:])))
    if u and u[0] in CELL:
        t,ox,oy=u; ox=ox+SHIFT.get(t,0); cell,kind=CELL[t]; z=SCALE.get(key[1],1); W,H=(26,21.67) if big else (14*z,11.67*z); pw,ph=round(W*sx),round(H*sy); x0=round((ox-.5+M)*sx); y0=round((oy-.2+M)*sy)
        c=np.asarray(cell.resize((pw,ph),Image.LANCZOS)).astype(float); f=np.abs(c-BG).max(2); ha=nd.gaussian_filter(eyes(st(f,36,66),c),.5)
        yy,xx=np.mgrid[0:ph,0:pw]; r=yy/sy; q=xx/sx; low=(17.0,19.5) if big else (8.6*z,10.4*z)
        blend=(1-st(r,*low))*st(q,0,.7)*(1-st(q,W-1.2,W-.4))
        # sleeves, hands and weapons before the head belong to this frame alone: only take over where hair, skin or nothing was
        zy=(np.arange(h)[:,None]-y0)/sy; zx=(np.arange(w)[None]-x0)/sx; near=(zy>-1)&(zy<(23 if big else 12.6*z))&(zx>-3)&(zx<W+3); body=np.where(near,body*st(up,.3,.62),body)
        full=np.zeros((h,w)); fc=np.zeros((h,w,3)); fa=np.zeros((h,w)); Y0,X0=max(0,y0),max(0,x0); Y1,X1=min(h,y0+ph),min(w,x0+pw); s=np.s_[Y0:Y1,X0:X1]; zz=np.s_[Y0-y0:Y1-y0,X0-x0:X1-x0]
        full[s]=blend[zz]; fc[s]=c[zz]; fa[s]=ha[zz]
        q0=np.pad(np.asarray(im).astype(int),((M,M),(M,M),(0,0))); blade=(q0[...,3]>0)&(q0[...,2]>q0[...,0]+14)&(q0[...,2]>90)
        if z>1 or key in KEEP: blade|=(q0[...,3]>0)&(np.ptp(q0[...,:3],axis=2)<26)&(q0[...,1]>70)      # so do sleeves and steel; and
        # a blade before or beside the head stays whole
        bl=np.asarray(Image.fromarray((nd.binary_dilation(blade)*255).astype('uint8')).resize((w,h),Image.BICUBIC))/255.; full=full*(1-st(nd.gaussian_filter(bl,sx*.25),.25,.6))
        full=full[...,None]; pre=col*body[...,None]*(1-full)+fc*fa[...,None]*full; body=body*(1-full[...,0])+fa*full[...,0]; col=np.where(body[...,None]>.004,pre/np.maximum(body[...,None],.004),col)
    return np.dstack([col.clip(0,255),body*255]).astype('uint8')
if __name__=='__main__':
    n=0
    for nm,fr,sx,sy in P['bodies']:
        f=f'build/hero/cels/{nm}.png'
        if not os.path.exists(f) or len(sys.argv)>1 and not nm.startswith(sys.argv[1]): continue
        a=np.asarray(Image.open(f).convert('RGB')); s=np.asarray(Image.open(f'build/hero/sheets/{nm}.png').convert('RGB')); a=gold(a,s,3)
        for key,x,y,w,h in fr: Image.fromarray(frame(tuple(key),a[y:y+h,x:x+w],s[y:y+h,x:x+w],sx,sy)).save(OUT+'-'.join(map(str,key))+'.png'); n+=1
    print(n,'frames')
