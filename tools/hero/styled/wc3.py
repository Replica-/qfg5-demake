# step 3 for the other poses: like wa3.py, but every frame on its own canvas; his head clearer where one of the four painted heads fits; what is not him laid back on. wc3.py <loop> ...
import sys,os,glob,json; sys.path[:0]=['build/klein']
import numpy as np, scipy.ndimage as nd, cv2, deep, ground
from PIL import Image
from faithsheet import G,H as HE
from back import figure
from deep import leather
KX,KY=960/52/1.2,960/52; Q='build/klein/pose/'
rd=lambda p:np.asarray(Image.open(p).convert('RGB')).astype(np.float32); mk=lambda a:np.abs(a-G).sum(2)>30
g=lambda x,r:np.stack([nd.gaussian_filter(x[...,c],r) for c in range(x.shape[2])],2); within=lambda x,m,r:g(x*m[...,None],r)/np.maximum(nd.gaussian_filter(m*1.,r),.03)[...,None]
gr=lambda a:cv2.cvtColor(a.clip(0,255).astype('uint8'),cv2.COLOR_RGB2GRAY); deep.y=300
def head(lp):
    if lp in (4,6):
        k={4:3,6:2}[lp]; V='build/klein/walk/3-0-%d/'%lp; hold=rd(V+f'now{k}.png'); hold[1024:]=G; c=rd(V+f'col{k}.png'); h=np.concatenate([np.asarray(Image.open(sorted(glob.glob(HE+f'hd{lp}_*.png'))[-1]).convert('RGB').resize((704,1024),1)).astype(np.float32),np.zeros((64,704,3),np.float32)+G]); mc=mk(c); mh=figure(h); w=nd.gaussian_filter((mh&nd.binary_dilation(mc,iterations=6))*1.,1.5)[...,None]; hd=(G*(1-w)+(h+(within(c,mc,20)-within(h,mh,20))*.8)*w).clip(0,255)
    else: k={0:'3-0-0-2',2:'3-0-2-6',3:'3-0-3-2'}[lp]; r=lambda p:np.asarray(Image.open(p).convert('RGB').resize((704,1024),1)).astype(np.float32); hd=r(HE+f'm7_{k}_back.png'); hold=r(HE+f'now_{k}.png')
    neck={0:178,2:196,3:180,4:186,6:180}[lp]; ys,xs=np.where(mk(hold)[:170]); box=(xs.min(),ys.min(),xs.max()+1,150); a=nd.gaussian_filter(nd.binary_dilation(figure(hd))*1.,1.5); y=np.arange(len(hd))[:,None]; a=a*np.clip((neck-y)/16+.5,0,1); z=slice(0,neck+16); return hold[box[1]:box[3],box[0]:box[2]].astype('uint8'),box,hd[z],a[z],neck
HD={l:head(l) for l in (0,2,3,4,6)}
def put(sh,x,dy,dx):   # x at that place of a canvas
    o=np.zeros(sh+x.shape[2:],np.float32); y0,x0=max(0,dy),max(0,dx); y1,x1=min(sh[0],dy+x.shape[0]),min(sh[1],dx+x.shape[1]); o[y0:y1,x0:x1]=x[y0-dy:y1-dy,x0-dx:x1-dx]; return o
def frame(L,n):
    W=Q+L+'/'; w0,h0,CW,CH=json.load(open(W+f'size{n}.json')); d,t,fl,b,now=(rd(W+f'{k}{n}.png') for k in ('body','trace','flat','col','now')); eff=np.asarray(Image.open(W+f'eff{n}.png').convert('L'))>128; sh=(CH,CW); gm,view,lp=map(int,L.split('-')); y=np.arange(CH)[:,None]
    lt=leather(t); m=lt&leather(g(d,2)); 
    if lt.any(): a0=fl[lt].mean(0); fl=np.where(lt[...,None],a0+(fl-a0)*1.35,fl)
    m=nd.binary_erosion(m,iterations=2); w=nd.gaussian_filter(m*1.,3)[...,None]; d=(d+(within(fl,m,7)-within(d,m,7))*w).clip(0,255)
    s=mk(t); f=np.abs(d-G).sum(2)>70; m=nd.binary_fill_holes(nd.binary_opening((f&nd.binary_dilation(s,iterations=5))|nd.binary_erosion(s,iterations=6),iterations=2))&nd.binary_dilation(s,iterations=5); m&=~(nd.binary_fill_holes(s)&~nd.binary_dilation(s,iterations=5))
    near=nd.distance_transform_edt(~nd.binary_erosion(m,iterations=5),return_indices=True)[1]; rim=(nd.binary_dilation(m,iterations=2)&~nd.binary_erosion(m,iterations=5))[...,None]; d=np.where(rim,d*.4+d[near[0],near[1]]*.6,d); w=nd.gaussian_filter(nd.binary_erosion(m,iterations=2)*1.,1.4)[...,None]; a=G*(1-w)+d*w
    # his head: the sprite's hair and the skin beside it are kept from the current picture
    r,gg,bb=t[...,0],t[...,1],t[...,2]; hair=(r>165)&(gg>115)&(bb<140)&(r-bb>70)&(r-gg>18)&(gg>r*.72); hair=nd.binary_opening(hair,iterations=5); l,k=nd.label(hair); hk=np.zeros(sh)
    if k:
        z=nd.sum(hair,l,range(1,k+1)); hair=l==1+int(np.argmax(z)); skin=(r-bb>45)&(r>150); hh=hair|(skin&nd.binary_dilation(hair,iterations=70)); l,k2=nd.label(hh); hh=np.isin(l,np.unique(l[hair])[np.unique(l[hair])>0]); hk=nd.gaussian_filter(nd.binary_dilation(nd.binary_closing(np.pad(hh,20),iterations=12)[20:-20,20:-20],iterations=5)*1.,4)
    a=a*(1-hk[...,None])+b*hk[...,None]; best=None; hz=np.zeros(sh)
    if k and view not in (6,35,43,53,56):
        hy,hx=map(int,nd.center_of_mass(hair))
        for q,(tpl,box,hd,al,neck) in HD.items():
            y0,x0=max(0,hy-170),max(0,hx-190); reg=now[y0:hy+170,x0:hx+190].astype('uint8')
            if reg.shape[0]<=tpl.shape[0] or reg.shape[1]<=tpl.shape[1]: continue
            v,_,(px,py),_=cv2.minMaxLoc(cv2.matchTemplate(reg,tpl,cv2.TM_SQDIFF_NORMED))
            if best is None or v<best[0]: best=(v,q,x0+px-box[0],y0+py-box[1])
        if best and best[0]<.006:
            _,q,dx,dy=best; _,_,hd,al,neck=HD[q]; hz=put(sh,al,dy,dx)*nd.gaussian_filter((nd.binary_dilation(s,iterations=5)&~nd.binary_erosion(lt,iterations=2))*1.,2); e=put(sh,hd,dy,dx); hz*=~(nd.gaussian_filter(mk(e)*1.,1.5)<.4); a=a*(1-hz[...,None])+e*hz[...,None]
    dd=cv2.DISOpticalFlow_create(2); dd.setFinestScale(1); fw=dd.calc(gr(g(a,3)),gr(g(b,3)),None); fw=np.stack([nd.gaussian_filter(fw[...,c],11) for c in range(2)],2).clip(-20,20)
    B=b; gold=(((r>170)&(gg>130)&(bb<130)&(r-gg<75))|((B[...,0]>135)&(B[...,1]>95)&(B[...,2]<100)&(B[...,0]-B[...,1]<65)&(B[...,1]-B[...,2]>25)&nd.binary_dilation(t.max(2)<50,iterations=10)))&~nd.binary_dilation(hk>.05,iterations=30); black=nd.binary_dilation(t.max(2)<50,iterations=12); lb,kk=nd.label(gold); gold=np.isin(lb,[i for i in range(1,kk+1) if 60<(lb==i).sum()<6000 and (black&(lb==i)).sum()>.5*(lb==i).sum()]); z=np.clip(nd.gaussian_filter(nd.binary_dilation(gold,iterations=8)*1.,4)*1.3,0,1)[...,None] if lp not in (3,6) and gold.any() else np.zeros(sh+(1,))
    Y,X=np.mgrid[:CH,:CW].astype(np.float32); wp=lambda a,f:cv2.remap(a.astype(np.float32),X+f[...,0].astype(np.float32),Y+f[...,1].astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    fw=fw*(1-z); o=wp(a,-.5*fw)*(.5+.5*z)+wp(b,.5*fw)*(.5-.5*z); mo=mk(o); free=(1-np.maximum(hk,hz))[...,None]; tr=(t[...,1]>t[...,0]-6)&(t[...,1]-t[...,2]>25)&s; wt=nd.gaussian_filter(tr*1.,3)[...,None]
    o=o+(within(t,s,14)-within(o,mo,14))*(.35+.55*wt)*free*nd.gaussian_filter(mo*1.,1.5)[...,None]
    ml=nd.binary_erosion(leather(fl)&leather(g(o,2)),iterations=2); o=(o+(within(fl,ml,8)-within(o,ml,8))*.6*nd.gaussian_filter(ml*1.,3)[...,None]*free).clip(0,255)
    # cut out, then sparkles, flames, blades from the current picture
    m=(np.abs(o-G).sum(2)>32)&nd.binary_dilation(s,iterations=9)|nd.binary_erosion(s,iterations=7); m=nd.binary_opening(m,iterations=2); l,k=nd.label(m); z=nd.sum(m,l,range(1,k+1)); m=np.isin(l,[i+1 for i,v in enumerate(z) if v>900]); m=nd.binary_closing(np.pad(m,12),iterations=5)[12:-12,12:-12]; m=nd.gaussian_filter(m*1.,3)>.5
    al=np.clip((nd.gaussian_filter(m*1.,1.6)-.35)/.55,0,1); core=nd.binary_erosion(m,iterations=3); i=nd.distance_transform_edt(~core,return_indices=True)[1]; c=np.where(core[...,None],o,o[i[0],i[1]]); c,al=ground.clear(c,al,ground.scraps(c,al))
    u=np.asarray(Image.open(W+f'rgba{n}.png').convert('RGBA')).astype(np.float32); ua=u[...,3]/255; big=view in (38,33,47,48,49,53); ew=np.clip(nd.gaussian_filter(nd.binary_dilation(eff,iterations=9 if big else 5)*1.,3 if big else 4),0,1)
    if view in (15,17,20): glow=np.clip((u[...,:3].min(2)*0+u[...,0]-90)/60,0,1)*np.clip((u[...,0]-u[...,2]*.9)/30,0,1); ew=np.where(nd.binary_dilation(s,iterations=3),ew*glow,ew)
    fa=al*(1-ew)+ua*ew if big else np.maximum(al*(1-ew)+np.maximum(al,ua)*ew,0); pre=c*(al*(1-ew))[...,None]+u[...,:3]*(ua*ew)[...,None]; pre+=c*(np.maximum(fa-al*(1-ew)-ua*ew,0))[...,None]
    sz=(round((w0+6)*8),round((h0+6)*9.6)); bx=(24,24,24+(w0+6)*KX,24+(h0+6)*KY); R=lambda q:np.asarray(Image.fromarray(q.astype(np.float32)).resize(sz,Image.LANCZOS,box=bx)); A=R(fa*255); C=np.stack([R(pre[...,i]) for i in range(3)],2)*255/np.maximum(A,1)[...,None]
    im=Image.fromarray(np.dstack([np.where(A[...,None]>1,C,0),A]).clip(0,255).astype('uint8')); [im.save(f'{D}/{L}-{n}.png') for D in ('art/hero/d','dist/hero/d')]; print(L,n,'head',best and (round(best[0],4),best[1]),'buckle',int(gold.sum()),flush=True)
for L in sys.argv[1:]:
    for f in sorted(glob.glob(Q+L+'/body*.png')): frame(L,int(f[:-4].rsplit('body',1)[1]))
