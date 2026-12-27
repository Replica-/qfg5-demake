"""One buckle only. mend() of boots.py laid a plain gold buckle where the sprite has it, over the painter's own, which sits a little elsewhere and is a different
thing in every frame (clover, ring, blob, green: build/unbuckle_tried.png). The user saw both: "if you don't place it properly and clean it up it doesn't work".
So: all gold round the place is taken away (belt and leather drawn through), then one buckle is drawn in the middle of the painted belt.
unbuckle.py -> art/hero, from copies in build/hero/before_buckle (made on the first run); build/unbuckle.png shows before and after."""
import sys,os,shutil; PART=[int(v) for v in sys.argv[2:4]] if sys.argv[1:2]==['part'] else [0,1]; sys.argv=['x','n_none']; sys.path[:0]=['build/hero']
import json, numpy as np, src; from PIL import Image, ImageDraw; from scipy import ndimage as nd
import boots as B; from brass import brass
G=B.G; up=B.up; ST=B.ST
def where(key,sx,sy,w,h):
    """The patch mend() drew, as it worked it out."""
    a=np.asarray(src.cel(*key)).astype(int); c=a[...,:3]; on=a[...,3]>0; r,gg,b=c[...,0],c[...,1],c[...,2]
    gold=on&(r>195)&(gg>r*.79)&(b<150)&(r-b>75); black=on&(c.max(2)<45); L,n=nd.label(gold,np.ones((3,3))); bk=np.zeros_like(on)
    for i in range(1,n+1):
        m=L==i
        if m.sum()<=14 and nd.binary_dilation(m,np.ones((3,3)))[black].sum()>=2: bk|=m
    y,x=np.nonzero(bk)
    if not (2<=len(y)<=16 and np.ptp(y)<=4 and np.ptp(x)<=5): return None
    bx=np.zeros_like(on); bx[y.min():y.max()+1,x.min():x.max()+1]=True; k=np.clip(G(up((bx&on)*255.,sx,sy,w,h,0),.22*sx)/255*1.25-.12,0,1); yy,xx=np.mgrid[0:h,0:w]; cy,cx=((y.min()+y.max()+1)/2+3)*sy,((x.min()+x.max()+1)/2+3)*sx; ry,rx=max(1.3,np.ptp(y)/2+.5)*sy,max(1.1,np.ptp(x)/2+.5)*sx
    e=np.maximum(np.abs(yy-cy)/ry,np.abs(xx-cx)/rx); return k*(1-ST(e,.85,1.0))
N=json.load(open('build/hero/plan3.json')); done=[]; slopes={}; OUT='art/hero/'; KEEP='build/hero/before_buckle/'
for at,(nm,fr,sx,sy) in enumerate(N['bodies']):
    if at%PART[1]!=PART[0]: continue
    fn=f'build/hero/g/{nm}_c.png'
    if nm.startswith('n_g4') or not os.path.exists(fn): continue
    for key,x,y,w,h in fr:
        key=tuple(key); k='-'.join(map(str,key))
        if key[1] in src.BIG or key==(4,17,0,6): continue
        m=where(key,sx,sy,w,h)
        if m is None or m.max()<.3: continue
        for d in [k]+[d for d,o in N['same'].items() if o==k]:
            f=OUT+d+'.png'
            if not os.path.exists(f): continue
            if not os.path.exists(KEEP+d+'.png'): shutil.copy(f,KEEP+d+'.png')
            im=np.asarray(Image.open(KEEP+d+'.png').convert('RGBA')).astype(float)
            if im.shape[:2]!=(h,w): print('size differs',d); continue
            if key[1] in (47,48): continue      # a torch in his hand there, no buckle
            if d in ('3-1-2-0','3-43-0-7','3-43-2-5','3-43-2-6'): continue      # a hand before it, or the belt aslant: left as they were
            r,g_,b_=im[...,0],im[...,1],im[...,2]; near=nd.binary_dilation(m>.3,iterations=int(sx*1.5)); ys,xs=np.nonzero(m>.3); cy0,cx0=ys.mean(),xs.mean(); hh,ww=np.ptp(ys)+1,np.ptp(xs)+1
            gold=(r>120)&(g_>r*.70)&(b_<r*.50)&(r-b_>55)&(im[...,3]>200)&near; gold=nd.binary_fill_holes(nd.binary_closing(gold,iterations=3))&near
            L,n=nd.label(gold); gold=np.isin(L,[q for q in range(1,n+1) if (L==q).sum()>12])
            if not gold.any(): continue
            out=nd.binary_dilation(gold|(m>.3),iterations=3)
            dark=(im[...,:3].max(2)<70)&(im[...,3]>200)&~out; band=nd.binary_dilation(out,np.ones((1,2*int(sx*2)+1)))&dark       # the belt to the left and right of it
            wide=ww>hh*.75; cy=cy0; top=bot=None; slope=0.
            # the belt's own slope, from its middle in every column to the left and right (the user: "you have to factor in the angle and placement")
            ys_,xs_=[],[]; reach=int(sx*4.5); solid=(im[...,:3].max(2)<62)&(im[...,3]>200)&~out
            for c in range(max(0,int(cx0)-reach),min(im.shape[1],int(cx0)+reach)):
                q=np.nonzero(solid[max(0,int(cy0-hh)):int(cy0+hh),c])[0]
                if len(q)>=5:
                    g=max(np.split(q,np.nonzero(np.diff(q)>1)[0]+1),key=len)
                    if 5<=len(g)<=hh*1.1: ys_.append(g.mean()+max(0,int(cy0-hh))); xs_.append(c)
            if len(xs_)>=10 and np.ptp(xs_)>=sx*2:
                X,Y=np.array(xs_,float),np.array(ys_); keep=np.ones(len(X),bool)
                for _ in range(4):
                    p=np.polyfit(X[keep],Y[keep],1); r_=np.abs(np.polyval(p,X)-Y); keep=r_<=max(2.,1.5*np.median(r_))
                    if keep.sum()<8: break
                if keep.sum()>=8 and np.median(r_)<3.5: slope=float(np.clip(p[0],-.45,.45)); line=float(np.polyval(p,cx0))
                else: line=None
            else: line=None
            slopes[d]=slope
            if band.sum()>30:
                by=np.nonzero(band)[0]; top,bot=np.percentile(by,8),np.percentile(by,92)
                mid=np.median(by); half=min((bot-top)/2,hh*.31); top,bot=mid-half,mid+half      # dark edges of the leather are not belt
                if abs((top+bot)/2-cy0)<hh*.6: cy=(top+bot)/2
                else: top=bot=None
            if line is not None and abs(line-cy0)<hh*.6: cy=line; top,bot=(cy-min((bot-top)/2,hh*.31),cy+min((bot-top)/2,hh*.31)) if top is not None else (cy-hh*.28,cy+hh*.28)
            if key[2] in (4,5,1,7): ww*=.84      # turned half away: narrower
            ix=nd.distance_transform_edt(out,return_distances=False,return_indices=True); fill=im[ix[0],ix[1],:3]
            if top is not None:                                   # the belt goes through, black from edge to edge
                yy0=np.arange(im.shape[0])[:,None]-slope*(np.arange(im.shape[1])[None]-cx0); inb=(yy0>=top)&(yy0<=bot)&out; fill=np.where(inb[...,None],np.array([14,12,12.]),fill)
                side=out&~inb; lea=(im[...,:3].max(2)>70)&~out&(im[...,3]>200); ix=nd.distance_transform_edt(~lea,return_distances=False,return_indices=True); fill=np.where(side[...,None],im[ix[0],ix[1],:3],fill)
            fill=nd.gaussian_filter(fill,(1.3,1.3,0)); w_=nd.gaussian_filter(out.astype(float),1.0)[...,None]; im[...,:3]=im[...,:3]*(1-w_)+fill*w_
            yy,xx=np.mgrid[0:im.shape[0],0:im.shape[1]].astype(float); yy=yy-slope*(xx-cx0); ry,rx=hh/2,ww/2      # upright sides, top and bottom along the belt
            if top is not None and wide: ry=max(ry,(bot-top)/2*1.28)
            im=brass(im,cx0,cy,2*rx,2*ry,slope); Image.fromarray(im.clip(0,255).astype('uint8')).save(f); done.append((d,m))
print(len(done),'frames')
W=150; o=Image.new('RGB',(12*W,-(-len(done)//12)*190),(70,110,150)); dr=ImageDraw.Draw(o)
for i,(d,m) in enumerate(done):
    y,x=np.nonzero(m>.3); cy,cx=int(y.mean()),int(x.mean())
    for j,p in enumerate((KEEP,OUT)):
        c=Image.open(p+d+'.png').convert('RGBA').crop((cx-37,cy-40,cx+38,cy+40)); o.paste(c,(i%12*W+j*75,i//12*190+14),c)
    dr.text((i%12*W+2,i//12*190),d,fill='white')
o.save('build/unbuckle.png' if PART[1]==1 else f'build/unbuckle_{PART[0]}.png'); print(o.size)
print({k:round(v,2) for k,v in slopes.items() if abs(v)>.06})
