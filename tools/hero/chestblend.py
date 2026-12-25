"""Neck and chest take the colour of the face: chestblend.py <out folder> <strength>. Starts from the copies in build/hero/before_chest."""
import sys,json,os; sys.path[:0]=['build/hero']; import src,numpy as np; from PIL import Image; from scipy import ndimage as nd
B='build/hero/before_chest/'; U={}
for f in ('plan','plan140','planfix'): U.update(json.load(open(f'build/hero/{f}.json')).get('use',{}))
# heads of the frames where the open chest is to be seen; elsewhere it would be the leather that is taken for skin
OPEN='0:2:0 0:4:0 4:2:0 4:2:2 15:0:3 20:0:0 20:0:2 20:0:4 20:0:6 20:0:9 33:0:2 43:0:1 43:0:2 43:0:3 43:0:5 43:0:6 43:2:1 56:0:2'.split()+[f'140:{l}:{c}' for l in range(3) for c in range(11)]
def place(k): key=k.replace('-',':'); return U.get(key) or U.get(key[2:])
def skinlike(a):
    r,g,b=[a[...,i] for i in range(3)]; return (r>125)&(r>g*1.16)&(r<g*1.95)&(g>b*1.02)&(b>r*.28)&(g<r*.86)
def warm(a):      # skin in the neck's red shadow too, but neither shirt nor dark leather
    r,g,b=[a[...,i] for i in range(3)]; return (r>118)&(r>g*1.16)&(r<g*2.6)&(g>b)
def recolour(a,m,ft,S):
    """The hue of the face at every brightness (a little warmer in the shade), shadows a little gentler, brightness towards the face's."""
    L=a[...,:3].mean(2); ct=tone(a,m).mean(); lf=ft.mean(); N=ct+(L-ct)*.82+np.clip(lf-ct,-22,22)*.7; dark=np.clip((lf-N)/lf,0,.6)[...,None]
    want=(ft/lf+dark*np.array([.22,-.05,-.17]))*N[...,None]; w=nd.gaussian_filter(nd.binary_closing(m,iterations=2).astype(float),2.2)*nd.binary_dilation(m,iterations=2)
    a[...,:3]+=w[...,None]*(want-a[...,:3])*S; return a
SIDE='3-2-0-3 3-2-0-4 3-2-0-5 3-2-0-6 4-49-0-3 4-49-0-4 4-49-0-5 4-49-0-6'.split()
def side(k):
    """Seen from the side with the shirt open: chest and shirt fronts drawn as the sprite has them (the painter made leather of it)."""
    im=Image.open(B+k+'.png').convert('RGBA'); a=np.asarray(im).astype(float); q=np.pad(np.asarray(src.raw(*map(int,k.split('-'))).convert('RGBA')).astype(int),((3,3),(3,3),(0,0))); t,ox,oy=place(k); ox+=3; oy+=3
    H,W=a.shape[:2]; r,g,b,al=[q[...,i] for i in range(4)]; L=q[...,:3].mean(2); top=oy+7
    skin=(al>0)&(r>=0x74)&(r>g*1.22); skin[:top]=0; skin[top,ox+7:]=0; skin[oy+18:]=0; skin[:,:ox+1]=0; skin[:,ox+8:]=0; lab,n=nd.label(skin); s=lab==lab[top,ox+3]; assert lab[top,ox+3],k
    near=nd.binary_dilation(s,np.ones((3,3)))&(al>0); near[:top]=0; near[top,ox+7:]=0; near[top,:ox+3]=0
    face=np.asarray(Image.fromarray(((al>0)&(r>190)&(r>g*1.15)).astype('uint8')*255).resize((W,H),0))>0; yy=np.arange(H)[:,None]; fm=face&skinlike(a)&(yy<(oy+7)*H/q.shape[0])&(yy>(oy+3)*H/q.shape[0])&(np.arange(W)[None]>(ox+5.5)*W/q.shape[1])&(a[...,0]>a[...,1]*1.32); ft=tone(a,fm)
    # left and right edge of the skin in every row, smoothed, narrowing to a point below; a collar one pixel wide along both
    z=H/q.shape[0]; zx=W/q.shape[1]; R=[y for y in range(top,oy+18) if s[y].any()]; lo=np.array([np.nonzero(s[y])[0].min() for y in R],float); hi=np.array([np.nonzero(s[y])[0].max()+1 for y in R],float)
    lo,hi=[nd.gaussian_filter1d(v,1.3,mode='nearest') for v in (lo,hi)]; end=R[-1]+1.3; mid=(lo[-1]+hi[-1])/2
    Y=np.arange(H)/z; c=np.array(R)+.5; l=np.interp(Y,np.r_[c,end],np.r_[lo,mid]); h=np.interp(Y,np.r_[c,end],np.r_[hi,mid]); X=(np.arange(W)/zx)[None]; l,h,Y=l[:,None],h[:,None],Y[:,None]
    e=lambda d,w=.22: 1/(1+np.exp(-np.clip(d/w,-30,30))); inside=e(end+.6-Y,.22)*e(Y-top-.3,.18)
    u=((X-l)/np.maximum(h-l,.5)).clip(0,1); v=Y-(oy+9.7); lv=.80+.17*np.sin(np.pi*(.15+.62*u))-.10*np.exp(-((Y-top)/1.1)**2)
    lv=lv-.12*np.exp(-((v-.9*(u-.5))/.35)**2)*np.sin(np.pi*u)+.05*np.exp(-((v-.9*(u-.5)-.7)/.4)**2)-.045*np.exp(-((u-.62)/.13)**2)*np.clip(v-.6,0,1)
    skinc=(ft/ft.mean()+(1-lv)[...,None]*np.array([.22,-.05,-.17]))*(ft.mean()*lv)[...,None]
    collar=e(X-l+1.05)*e(h+.95-X)*inside*e(Y-(oy+8.3),.25)*e(1.05*np.clip((end+.9-Y)/1.6,0,1)-abs(X-mid)+np.maximum(h-l,0)*.5+.05,.2); shade=.9+.1*np.clip((X-l+1)/1.2,0,1); cw=(shade[...,None]*np.array([228,223,219])); a[...,:3]=a[...,:3]*(1-collar[...,None])+cw*collar[...,None]
    m=(e(X-l,.16)*e(h-X,.16)*inside*e(end-Y,.2))[...,None]; edge=1-.22*np.exp(-((X-l)/.35)**2)-.12*np.exp(-((h-X)/.3)**2); a[...,:3]=a[...,:3]*(1-m)+skinc*edge[...,None]*m
    # specks of the old collar in the air before the throat
    air=np.asarray(Image.fromarray(nd.binary_erosion(al==0,np.ones((1,2)),border_value=1).astype('uint8')*255).resize((W,H),0))/255.; air=nd.gaussian_filter(air,z*.2)*(X>h+.25)*(X<h+4)*(Y>top+.9)*(Y<oy+12); a[...,3]*=1-air; return a
def regions(k):
    """Painted picture, soft mask of face skin, soft mask of neck and chest skin."""
    im=Image.open(B+k+'.png').convert('RGBA'); a=np.asarray(im).astype(float); key=tuple(map(int,k.split('-'))); q=np.asarray(src.raw(*key).convert('RGBA')).astype(int)
    H,W=a.shape[:2]; sy,sx=H/(q.shape[0]+6),W/(q.shape[1]+6); t,ox,oy=place(k); s=1.9 if key[1] in src.BIG or key[1]==140 else 1.
    r,g,b,al=[q[...,i] for i in range(4)]; sk=(al>0)&(r>150)&(r>g*1.15)&(r<g*1.75)&(g>b*1.05)&(b>60)
    sk=np.pad(sk,3); yy,xx=np.mgrid[:sk.shape[0],:sk.shape[1]]; cx=ox+3+7*s; near=(abs(xx-cx)<7*s)
    chin=oy+3+(7.2 if s==1 else 14)
    # only what hangs together with the neck, so that hands before the chest stay as they are
    # (the light leather has the colour of skin in the shade: below the neck only what is brighter counts)
    R=np.pad(r,3); low=sk&near&(yy>=chin)&(yy<chin+11*s)&((R>185)|((yy<chin+2.2*s)&(abs(xx-cx)<3.6*s))); lab,n=nd.label(low,np.ones((3,3))); keep=np.zeros_like(low)
    for i in range(1,n+1):
        ys=np.nonzero(lab==i)[0]
        if ys.min()<=chin+2.5*s: keep|=lab==i
    up=lambda m: np.asarray(Image.fromarray((m*255).astype('uint8')).resize((W,H),0))>0
    like=skinlike(a)&(a[...,3]>200); chest=nd.binary_dilation(up(keep),iterations=max(1,int(sx*.35)))&warm(a)&(a[...,3]>200); face=up(sk&near&(yy<chin)&(yy>oy+3+2*s))&like
    return a,face,chest,chin*sy
def tone(a,m):
    v=a[...,:3][m]; w=v[v[:,0]>v[:,1]*1.27]; v=w if len(w)>60 else v; l=v.mean(1)      # without the hair
    return v[(l>=np.percentile(l,35))&(l<=np.percentile(l,90))].mean(0)
if __name__=='__main__':
    O=sys.argv[1]; S=float(sys.argv[2]); os.makedirs(O,exist_ok=True); n=0
    for f in sorted(os.listdir(B)):
        k=f[:-4]
        if k.endswith('p') or k.split('-')[1] in ('190','292','602','22') or not place(k) or place(k)[0] not in OPEN: continue
        a,face,chest,cy=regions(k)
        if face.sum()<150 or chest.sum()<250: continue
        recolour(a,chest,tone(a,face),S)
        Image.fromarray(a.clip(0,255).round().astype('uint8')).save(O+k+'.png'); n+=1
    for k in SIDE: Image.fromarray(side(k).clip(0,255).round().astype('uint8')).save(O+k+'.png'); n+=1
    print(n,'frames')
