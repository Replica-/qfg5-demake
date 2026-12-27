"""The diagonal sneaking frames (3-2-4, 4-49-4) had a wedge of nothing between the raised shoulder and his collar (the user: "weird gap here"), and two a slit beside
the belt: filled with leather as far as the sprite's outline goes. Three buckles that unbuckle.py cannot find are set by hand. Run after vestsmooth.py.
neckgap.py -> art/hero, from copies in build/hero/before_gap (made on the first run)."""
import sys,os,shutil; sys.path[:0]=['E:/development/qfg5-demake/build/hero']
import numpy as np, src; from brass import brass; from PIL import Image; from scipy import ndimage as nd
R='E:/development/qfg5-demake/'; OUT=R+'art/hero/'; KEEP=R+'build/hero/before_gap/'; os.makedirs(KEEP,exist_ok=True); G=nd.gaussian_filter
def load(k):
    if not os.path.exists(KEEP+k+'.png'): shutil.copy(OUT+k+'.png',KEEP+k+'.png')
    return np.asarray(Image.open(KEEP+k+'.png').convert('RGBA')).astype(float)
def save(k,a): Image.fromarray(a.clip(0,255).astype('uint8'),'RGBA').save(OUT+k+'.png')
def buckle(a,cx,cy,w=28,h=26,slope=0.):
    r,g,b=a[...,0],a[...,1],a[...,2]; yy,xx=np.mgrid[0:a.shape[0],0:a.shape[1]]; yy=yy-slope*(xx-cx); near=(np.abs(xx-cx)<w*.95)&(np.abs(yy-cy)<h*.95)
    skin=near&(r>150)&(r-b>45)&(g<r*.74)&(g>r*.5); skin=nd.binary_opening(skin,iterations=2)
    gold=near&(r>85)&(g>r*.68)&(b<r*.6)&~skin; gold=nd.binary_dilation(gold,iterations=3)&near&~skin
    ix=nd.distance_transform_edt(gold,return_distances=False,return_indices=True); f=a[ix[0],ix[1],:3]; belt=np.abs(yy-cy)<8; f=np.where(belt[...,None],np.array([14,12,12.]),f)
    k=G(gold.astype(float),1)[...,None]; a[...,:3]=a[...,:3]*(1-k)+G(f,(1.2,1.2,0))*k
    return brass(a,cx,cy,w,h,slope,G(skin.astype(float),.8))
for v,ns in (('3-2-4-',range(7)),('4-49-4-',range(7)),('3-2-0-',(0,1,2,7)),('4-49-0-',(0,1,2,7))):      # from the side it is a nick behind the neck
    for n in ns:
        k=v+str(n); a=load(k); H,W=a.shape[:2]; s=np.asarray(src.raw(*map(int,k.split('-'))).convert('RGBA'))[...,3]>0; s=np.pad(s,3)
        out=G(np.asarray(Image.fromarray((s*255).astype('uint8')).resize((W,H),Image.NEAREST)).astype(float)/255,3.2)>.5; al=a[...,3]/255; rgb=a[...,:3]
        brown=(rgb[...,0]>rgb[...,1]*1.18)&(rgb[...,0]<185)&(rgb.max(2)>60)&(rgb[...,2]<rgb[...,0]*.75)&(al>.9); brown=nd.binary_erosion(nd.binary_opening(brown,iterations=2),iterations=2)
        yy,xx=np.mgrid[0:H,0:W]; hair=(rgb[...,0]>190)&(rgb[...,1]>140)&(rgb[...,2]<120)&(al>.9)&(yy<H*.28); L,m=nd.label(hair); hair=L==1+np.argmax(nd.sum(hair,L,range(1,m+1))); hy,hx=np.nonzero(hair); left,mid=hx.min(),int(np.median(hx))
        lea=(rgb[...,0]>rgb[...,2]*1.12)&(rgb.max(2)<170)&(al>.6)&(xx<left+4)&(xx>left-W*.2)&(yy<H*.32); ly,lx=np.nonzero(nd.binary_opening(lea,iterations=2)); ay=ly.min(); ax=int(lx[ly<=ay+3].max())      # the tip of the shoulder
        gap=np.zeros((H,W),bool); body=(al>.6)&~((rgb.max(2)<105)&(rgb[...,1]>rgb[...,0]*.8))                                                        # without the dark olive edge
        for y in range(ay+1,min(H,ay+70)):                                             # row by row from the leather to the hair or the collar
            row=np.nonzero(~body[y,ax-14:mid])[0]+ax-14
            if not len(row): continue
            for r in np.split(row,np.nonzero(np.diff(row)>1)[0]+1):
                if r[0]>ax-14 and r[-1]<mid-1 and len(r)<64 and (al[y,r]<.98).any(): gap[y,r]=True
        gap=nd.binary_opening(np.pad(gap,2),iterations=1)[2:-2,2:-2]; L,m=nd.label(nd.binary_dilation(gap,iterations=1)); gap&=np.isin(L,[q for q in range(1,m+1) if (gap&(L==q)).sum()>25]); rim=nd.binary_dilation(gap,iterations=2)&body&(rgb.max(2)<120)
        solid=nd.binary_closing(np.pad(al>.6,12),iterations=6)[12:-12,12:-12]; slit=solid&(al<.9)&(yy>H*.28)&(yy<H*.5); L,m=nd.label(slit); slit=np.isin(L,[q for q in range(1,m+1) if (L==q).sum()>60]); slit&=nd.binary_dilation(nd.binary_erosion(solid,iterations=5),iterations=1)
        if '-0-' in v: slit[:]=False      # between his hands there is really nothing
        fill=gap|rim|slit; d,ix=nd.distance_transform_edt(~brown,return_indices=True); f=G(rgb[ix[0],ix[1]],(2.5,2.5,0))
        edge=np.clip(nd.distance_transform_edt(np.pad((al>.5)|fill,1))[1:-1,1:-1]/7,0,1); f=f*(.62+.38*edge)[...,None]                 # a little darker towards the outline
        w=np.clip(G(fill.astype(float),.9)*1.25,0,1); w=np.where(fill,np.maximum(w,.9),w*(al>.5)); keepcol=(rgb.min(2)>150)|hair; w=np.where(keepcol&(al>.9),0,w)
        a[...,:3]=np.where((al<.5)[...,None]&(w>0)[...,None],f,rgb*(1-w[...,None])+f*w[...,None]); a[...,3]=np.maximum(al,G(((al>.5)|fill).astype(float),.8)*(w>0))*255
        if k=='4-49-4-1': a=buckle(a,117,222,28,24)
        if k=='3-2-4-6': a=buckle(a,107,199,26,24,.05)
        if k=='4-49-4-6': a=buckle(a,111,208,26,24,.03)
        save(k,a); print(k,int(gap.sum()),int(slit.sum()))
save('3-1-2-3',buckle(load('3-1-2-3'),118,233)); save('3-1-2-4',buckle(load('3-1-2-4'),120,237))

def back(k):
    """From behind, sneaking: one shoulder ended in a spike and there was a notch beside the neck. One line now, from the end of each shoulder to the collar."""
    a=load(k); H,W=a.shape[:2]; al=a[...,3]/255; rgb=a[...,:3]; yy,xx=np.mgrid[0:H,0:W]
    hair=(rgb[...,0]>170)&(rgb[...,1]>120)&(rgb[...,2]<120)&(al>.9)&(yy<H*.28); L,m=nd.label(hair); hair=L==1+np.argmax(nd.sum(hair,L,range(1,m+1))); hy,hx=np.nonzero(hair); hl,hr,hb=np.percentile(hx,2),np.percentile(hx,98),np.percentile(hy,99)
    lea=(rgb[...,0]>rgb[...,2]*1.12)&(rgb[...,0]<190)&(rgb.max(2)>40)&(al>.6)&~nd.binary_dilation(hair,iterations=2)&(rgb[...,0]>rgb[...,1]*1.08); lea=nd.binary_opening(lea,iterations=2); L,m=nd.label(lea); lea=L==1+np.argmax(nd.sum(lea,L,range(1,m+1)))
    good=nd.binary_erosion(lea,iterations=4); ix=nd.distance_transform_edt(~good,return_distances=False,return_indices=True); f=G(rgb[ix[0],ix[1]],(3,3,0)); base=hb+2; zone=(yy>base-34)&(yy<base+26); roof=np.full(W,-1.)
    for side in (-1,1):
        rows=lea&(yy<base+22)&(yy>base-34); q=np.nonzero(rows.any(0))[0]; end=q.min()+5 if side<0 else q.max()-5; edge=hl if side<0 else hr
        ye=base+9.; c=np.arange(W); out_=(end-c)*(-side)*-1.; r=(c>=min(end,edge)-14*(side<0))&(c<=max(end,edge)+14*(side>0)); s=np.clip((c-end)/(edge-end),0,1); roof[r]=(ye+(base-4-ye)*np.sin(s*np.pi/2)+np.maximum(0,(end-c) if side<0 else (c-end))**1.35*.7)[r]      # round at the end, no horn
    inside=(roof[None]>=0)&(xx>=0); over=inside&zone&(yy<roof[None]-.5)&~nd.binary_dilation(hair,iterations=1)&(rgb.min(2)<125); under=inside&zone&(yy>=roof[None]-.5)&(xx>=np.nonzero((lea&(yy<base+22)&(yy>base-34)).any(0))[0].min()+5)&(xx<=np.nonzero((lea&(yy<base+22)&(yy>base-34)).any(0))[0].max()-5)&((al<.95)|((rgb.max(2)<95)&~good))&~hair
    a[...,3]=np.where(over,0,a[...,3]); depth=np.clip((yy-roof[None])/6,0,1); col=f*(.6+.4*depth)[...,None]; k_=G(under.astype(float),.7); k_=np.where(under,np.maximum(k_,.92),k_*(al>.5))[...,None]
    a[...,:3]=np.where((al<.5)[...,None]&under[...,None],col,a[...,:3]*(1-k_)+col*k_); sol=(a[...,3]>128)|under; a[...,3]=np.where(inside&zone,G(sol.astype(float),.8)*255,a[...,3]); save(k,a)
for k in [f'3-2-3-{i}' for i in range(7)]+[f'4-49-3-{i}' for i in range(6)]: back(k)

import glob,re
for p in sorted(glob.glob(OUT+'*.png')):                                         # pin holes in the leather of his back
    k=os.path.basename(p)[:-4]
    if not re.match(r'(3-[0125]|4-49)-[36]-\d+$',k) and not k=='4-49-4-7': continue
    a=np.asarray(Image.open(p).convert('RGBA')).astype(float); s=a[...,3]>215; hole=nd.binary_fill_holes(s)&~s; pink=(a[...,0]-a[...,1]>70)&(a[...,2]>a[...,1]*1.12)&(a[...,3]>60)&(np.arange(len(a))[:,None]<len(a)*.4)&(a[...,0]<200); L,m=nd.label(nd.binary_dilation(hole|pink,iterations=1))
    ids=[q for q in range(1,m+1) if 1<(L==q).sum()<170 and np.nonzero(L==q)[0].mean()<len(a)*.45]
    if not ids: continue
    h_=nd.binary_dilation(np.isin(L,ids),iterations=2); rgb=a[...,:3]; ring=nd.binary_dilation(h_,iterations=3)&~h_
    if np.median(rgb[ring].max(1))>190 or (a[...,3][ring]<200).mean()>.1: continue
    if not os.path.exists(KEEP+k+'.png'): shutil.copy(p,KEEP+k+'.png')
    ix=nd.distance_transform_edt(h_,return_distances=False,return_indices=True); a[...,:3]=np.where(h_[...,None],G(rgb[ix[0],ix[1]],(2,2,0)),rgb); a[...,3]=np.where(h_,255,a[...,3]); save(k,a); print('holes',k)
