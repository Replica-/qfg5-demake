# combat leather, step 3: only the leather of the new painting laid onto the present picture. g3.py out_folder
import sys,json,os; import numpy as np, scipy.ndimage as nd
from PIL import Image
KX,KY,PAD=15.385,18.46,24; O='build/klein/fight/all/'; out=sys.argv[1]; os.makedirs(out,exist_ok=True)
g=lambda x,r:np.stack([nd.gaussian_filter(x[...,c],r) for c in range(3)],2); W_=lambda x,m,r:g(x*m[...,None],r)/np.maximum(nd.gaussian_filter(m*1.,r),.02)[...,None]
OUTSIDE={'3-23-1-3':(.385,0,.47,.262),'3-28-0-5':(.55,0,1,.2),'3-26-1-1':(.5,0,1,.52),'3-28-0-6':(0,.5,.105,1)}   # neck, neck, hand: x0,y0,x1,y1 of the canvas
for k in open('build/klein/fight/backs.txt').read().split():
    if not os.path.exists(O+k+'_new.png'): continue
    rd=lambda s:np.asarray(Image.open(O+k+s).convert('RGB')).astype(float); n,c,m=rd('_new.png'),rd('_cur.png'),rd('_mask.png')[...,0]>128; H,W=m.shape
    if k in OUTSIDE: x0,y0,x1,y1=OUTSIDE[k]; m[int(y0*H):int(y1*H),int(x0*W):int(x1*W)]=False
    skin=nd.binary_opening((c[...,0]>172)&(c[...,0]-c[...,2]>62)&(c[...,1]-c[...,2]>22),iterations=2)&~nd.binary_erosion(m,iterations=30); TAN=k in ('3-23-1-1','3-23-1-2','3-23-1-3','3-23-1-5','3-24-1-1','3-24-1-2','3-24-1-5') or k[:6] in ('3-26-0','3-27-0')
    if not TAN: m&=~nd.binary_dilation(skin,iterations=3)
    else:   # pale and pink scraps between the leather and the sleeve or the edge belong to the leather
        body=np.abs(c-np.array([108,132,96])).sum(2)>45; pale=(c[...,0]-c[...,2]>30)&(c[...,0]-c[...,1]>14)&(c[...,0]<212)&(c[...,0]>100)&nd.binary_dilation(m,iterations=16)&body; xs=np.where(m)[1]; pale[:,int(xs.min()+(xs.max()-xs.min())*.6):]=False; ys=np.where(m.any(1))[0]; pale[:ys.min()+8]=False; m=nd.binary_closing(m|pale,iterations=3)&(m|pale|(c[...,0]<200))
    # the painter's leather where it is leather; elsewhere (he put a sleeve or belt there) the nearest leather
    r,gg,b=n[...,0],n[...,1],n[...,2]; ok=nd.binary_erosion((r>55)&(r<215)&(r-gg>14)&(r-b>22)&(gg-b<48),iterations=2)&nd.binary_erosion(m,iterations=2); f=W_(n,ok,5); bad=nd.gaussian_filter((~ok)*1.,2)[...,None]; n=n*(1-bad)+f*bad
    w=nd.gaussian_filter(nd.binary_erosion(m,iterations=3)*1.,2.2)
    w0,h0,CW,CH=json.load(open('build/klein/pose/%s/size%s.json'%tuple(k.rsplit('-',1)))); im=Image.open(f'build/hero/before_leather/{k}.png').convert('RGBA'); a=np.asarray(im).astype(float); bx=(PAD/CW*W,PAD/CH*H,(PAD+(w0+6)*KX)/CW*W,(PAD+(h0+6)*KY)/CH*H); R=lambda q:np.asarray(Image.fromarray(q.astype('float32')).resize(im.size,Image.LANCZOS,box=bx)); ww=np.clip(R(w),0,1)[...,None]
    N=np.stack([R(n[...,i]) for i in range(3)],2); a[...,:3]=a[...,:3]*(1-ww)+N*ww; Image.fromarray(a.clip(0,255).astype('uint8')).save(f'{out}/{k}.png')
