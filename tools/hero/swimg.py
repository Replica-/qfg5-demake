"""The swimmer in the hero's own style: QFG4 view 17, loop 2 (he rises, seen from behind, arms sweeping up), cels 1 to 5,
painted from the sprite like every other frame of him, never from QFG5's model.
  python build/hero/swimg.py guide      -> build/hero/swimg/guide.png (5 figures on the plain green)
  (Fooocus's Python) build/hero/swimgpaint.py
  python build/hero/swimg.py cut [take] -> art/hero/5-<tilt>-0-<n>.png, build/swimg.png to look at"""
import sys; sys.path[:0]=['build/hero']
import numpy as np
from PIL import Image,ImageFilter
from scipy import ndimage as nd
D='build/hero/swimg/'; G=np.array([108,132,96],float); S=8; W,H,ABOVE,HEAD=80,82,16,7; CW,CH=W*S,int(H*S*1.2)   # a cell: the game's 80x82 cel
CELS=[1,2,3,4,5]; ORDER=[0,0,1,2,3,4,4,4,3,2,1,0]      # twelve frames of the stroke
def cels():
    import frames as F
    pal,L=F.view(4,17); rgb=np.array([pal[i][:3] for i in range(256)],float); out=[]
    for n in CELS:
        w,h,dx,dy,skip,px=L[2][1][n][:6]; a=np.frombuffer(px,np.uint8).reshape(h,w); c=rgb[a]; m=a!=skip
        r,g,b=c[...,0],c[...,1],c[...,2]
        m&=~((g>200)&(b>180)&(r<90))                                           # the cyan shadow
        hairy=m&(((r>150)&(g>100)&(b<60))|((r>235)&(g>200)&(b<150))); ys,xs=np.nonzero(hairy&(np.arange(h)[:,None]<40))
        top=ys.min(); rows=ys<top+HEAD+2; left=int(np.median(xs[rows])); head=np.zeros_like(m); head[top:top+HEAD+3,left-7:left+8]=1
        spark=m&(r>190)&(g>130)&(b<140)&(r-b>90)&~head                         # sparkles: gold away from the hair
        lone=m&~nd.binary_opening(m|spark,np.ones((2,2)))&~head; spark|=lone&(r>150)&(b<120)
        body=nd.binary_opening(m&~spark,np.ones((2,2)))|(m&~spark&nd.binary_dilation(nd.binary_opening(m&~spark,np.ones((3,3))),iterations=2))
        lab,k=nd.label(body|(spark&nd.binary_erosion(nd.binary_fill_holes(body|spark),iterations=1))); big=lab==(np.bincount(lab.ravel())[1:].argmax()+1)
        arms=nd.label(body)[0]; keep=big.copy()
        for i in range(1,arms.max()+1):
            if (arms==i).sum()>12: keep|=arms==i                               # hands and sleeves that the sparkles cut off
        fill=spark&keep; idx=nd.distance_transform_edt(~(keep&~spark),return_distances=False,return_indices=True); c=np.where(fill[...,None],c[idx[0],idx[1]],c)
        r,g,b=c[...,0],c[...,1],c[...,2]; vest=(r>g*1.22)&(r>b*1.22)&(r>90)&(g<150)&(np.arange(c.shape[0])[:,None]>top+HEAD); l=c.mean(2)
        c=np.where(vest[...,None],(l[...,None]/150)*np.array([150,96,62]),c)    # QFG4's red waistcoat is the brown leather of his other pictures
        out.append((c.clip(0,255),keep,left,top))
    return out
def place(c,m,left,top):
    """In the game's cel: the middle of the hair at W/2, its top at ABOVE."""
    a=np.zeros((H,W,4)); h,w=m.shape
    for y in range(h):
        for x in range(w):
            X,Y=x-left+W//2,y-top+ABOVE
            if m[y,x] and 0<=X<W and 0<=Y<H: a[Y,X,:3]=c[y,x]; a[Y,X,3]=255
    return a
def guide():
    import os; os.makedirs(D,exist_ok=True); sheet=Image.new('RGB',(CW*5,CH),tuple(G.astype(int))); small=Image.new('RGBA',(W*5,H))
    for k,(c,m,left,top) in enumerate(cels()):
        a=place(c,m,left,top); im=Image.fromarray(a.astype('uint8'),'RGBA'); small.paste(im,(k*W,0))
        big=im.convert('RGBa').resize((CW,CH),Image.BICUBIC).convert('RGBA'); sheet.paste(big,(k*CW,0),big)
    small.save(D+'cels.png'); sheet.save(D+'guide_full.png'); print(sheet.size)
    # the painter takes about a megapixel: two sheets, the cells cut to where he is
    al=np.asarray(small)[...,3]; xs=np.nonzero(al.reshape(H,5,W).max((0,1)))[0]; ys=np.nonzero(al.max(1))[0]; x0,x1=max(0,xs.min()-3),min(W,xs.max()+4); y0,y1=0,min(H,ys.max()+3)
    open(D+'box.txt','w').write(f'{x0} {x1} {y0} {y1}'); cw=(x1-x0)*S; ch=int((y1-y0)*S*1.2)
    for p,ks in enumerate(([0,1,2],[3,4])):
        w=-(-cw*len(ks)//64)*64; h=-(-ch//64)*64; o=Image.new('RGB',(w,h),tuple(G.astype(int)))
        for i,k in enumerate(ks): o.paste(sheet.crop((k*CW+x0*S,int(y0*S*1.2),k*CW+x1*S,int(y0*S*1.2)+ch)),(i*cw,0))
        o.save(D+f'guide{p}.png'); print(o.size)
if __name__=='__main__': guide() if sys.argv[1]=='guide' else None

BASE=3; ARM=[1,2,3,4]; REACH=[3,3,3,-1,-1,0,0,0,1,2,3,3]; TURN=[-12,0,0,16]   # -1: the arm pulls through under him, out of sight; TURN: degrees the arm is turned about the shoulder, to lie along him or reach ahead   # the crawl: body of figure BASE; an arm is back, out, up and out, forward (from these figures); the other arm is half a stroke behind
def arm(c,cx):
    """The arm on the right of a figure: sleeve and hand."""
    r,g,b,al=[c[...,i].astype(float) for i in range(4)]; mx,mn=np.maximum(np.maximum(r,g),b),np.minimum(np.minimum(r,g),b)
    m=(((mn>125)&(mx-mn<70))|((r>165)&(g>105)&(b<175)&(r-b>35)&(g<r*.88)))&(al>80)&(np.arange(c.shape[1])[None,:]>cx+1.2*S)
    m=nd.binary_closing(m,iterations=3); lab,k=nd.label(m)
    if k: m=lab==(np.bincount(lab.ravel())[1:].argmax()+1)
    return nd.gaussian_filter(nd.binary_dilation(m,iterations=1).astype(float),.9)*al/255
def over(a,c,m):
    o=a.copy(); k=m[...,None]; t=k[...,0]+a[...,3]/255*(1-k[...,0]); o[...,:3]=(c[...,:3]*k+a[...,:3]*(a[...,3:]/255)*(1-k))/np.maximum(t,1e-6)[...,None]; o[...,3]=t*255; return o
def crawl(made,n):
    cx=int(made[BASE][1][0]); cs=[np.asarray(c).astype(float) for c,_ in made]; base=cs[BASE].copy()
    for side in (0,1):
        src=base[:,::-1] if side else base; q=2*cx-base.shape[1]                 # mirrored about cx
        m=arm(base if not side else np.roll(base[:,::-1],q,1),cx); m=nd.gaussian_filter(nd.binary_dilation(m>.2,iterations=3).astype(float),1)
        if side: m=np.roll(m,-q,1)[:,::-1]
        base[...,3]*=1-m
    out=base
    for side,pos in ((1,REACH[(n+6)%12]),(0,REACH[n])):
        if pos<0: continue
        c=cs[ARM[pos]]; m=arm(c,cx)
        if TURN[pos]:
            piv=(cx+3.0*S,made[BASE][1][1]+5.0*S*1.2); c=np.asarray(Image.fromarray(c.clip(0,255).astype('uint8'),'RGBA').rotate(TURN[pos],Image.BICUBIC,center=piv)).astype(float); m=np.asarray(Image.fromarray((m*255).astype('uint8')).rotate(TURN[pos],Image.BICUBIC,center=piv)).astype(float)/255
        if side: q=2*cx-c.shape[1]; c=np.roll(c,-q,1)[:,::-1]; m=np.roll(m,-q,1)[:,::-1]
        out=over(out,c,m)
    return out
BEST=[6,6,6,1,1]                     # the take of each figure
def headpic():
    sys.argv=['x','G','n_none']; import finalst as F
    st=lambda x,a,b:np.clip((x-a)/(b-a),0,1); BGH=np.array([112,122,134],float)
    x0,x1,y0,y1=map(int,open(D+'box.txt').read().split()); cw=(x1-x0)*S; ch=int((y1-y0)*S*1.2); VS=S*1.2
    hd=np.asarray(F.H['0:0:0'].convert('RGB')).astype(float); hm=nd.gaussian_filter(st(np.abs(hd-BGH).max(2),36,66),.8); n=hd.shape[0]
    hm*=1-st(np.mgrid[0:n,0:n][0]/n,.66,.72)                                   # fades out at the mouth's level... the neck
    ys,xs=np.nonzero(hm>.5); t,b,l,r=ys.min(),ys.max(),xs.min(),xs.max(); head=Image.fromarray(np.dstack([hd,hm*255]).astype('uint8'),'RGBA').crop((l,t,r+1,b+1))
    k=8.9*S/head.height; head=head.resize((int(head.width*k),int(head.height*k)),Image.LANCZOS)
    global SKIN; hp=np.asarray(head).astype(float); sk=(hp[...,3]>200)&(hp[...,0]>170)&(hp[...,2]<170)&(hp[...,1]<hp[...,0]*.82)&(hp[...,1]>100); SKIN=tuple(int(v) for v in np.median(hp[sk][:,:3],0)*.93)
    return head,st
def cells():
    st=lambda x,a,b:np.clip((x-a)/(b-a),0,1); x0,x1,y0,y1=map(int,open(D+'box.txt').read().split()); cw=(x1-x0)*S; ch=int((y1-y0)*S*1.2); VS=S*1.2; made=[]
    for i in range(5):
        p,j=(0,i) if i<3 else (1,i-3); a=np.asarray(Image.open(D+f'paint{p}_{BEST[i]}.png').convert('RGB')).astype(float)[:ch,j*cw:(j+1)*cw]
        own_=np.asarray(Image.open(D+'cels.png'))[...,3].astype(float)/255; own_=own_[y0:y1,i*W+x0:i*W+x1]
        sp=nd.gaussian_filter(np.asarray(Image.fromarray((own_*255).astype('uint8')).resize((cw,ch),Image.BICUBIC)).astype(float)/255,2.0)
        near=np.abs(a-G).max(2); al=np.clip((sp-.28)/.3,0,1)*np.where((sp<.75)&(near<24),0,1); al*=np.where((sp<.92)&(a[...,1]-np.maximum(a[...,0],a[...,2])>6)&(near<60),0,1); al=nd.gaussian_filter(al,.8)      # the sprite's own outline, a little wider; the ground's green along it is taken off
        cx,cy=(W//2-x0)*S,(ABOVE+HEAD/2-y0)*VS                                  # the middle of his head
        yy,xx=np.mgrid[0:ch,0:cw]; r_,g_,b_=a[...,0],a[...,1],a[...,2]
        own=(yy<cy+5.2*VS)&(np.abs(xx-cx)<8.5*S)&(r_>b_+38)&(r_>g_)&~((r_>200)&(g_>190)&(b_>170))   # hair and skin, not the sleeves
        own|=(yy<cy+4.6*VS)&(np.abs(xx-cx)<5.5*S)                                # and the collar behind it, which showed above the new head
        al*=1-nd.gaussian_filter(nd.binary_dilation(own,iterations=3).astype(float),1.2)
        cell=Image.new('RGBA',(CW,CH)); cell.paste(Image.fromarray(np.dstack([a,al*255]).clip(0,255).astype('uint8'),'RGBA'),(x0*S,int(y0*VS)))
        made.append((cell,(x0*S+cx,y0*VS+cy)))
    return made
def cut(show=True):
    head,st=headpic(); made=cells(); VS=S*1.2; page=Image.new('RGB',(4*415,900),(70,110,150))
    for tilt in (0,25):
        for n in range(12):
            im=Image.fromarray(crawl(made,n).clip(0,255).astype('uint8'),'RGBA'); cx,cy=made[BASE][1]; hh=head.rotate(90-tilt,Image.BICUBIC,expand=True)
            layer=Image.new('RGBA',im.size); layer.paste(hh,(int(cx-hh.width/2-.6*S),int(cy-hh.height/2+1.9*VS))); im.alpha_composite(layer)
            out=im.resize((330,405),Image.LANCZOS); out.save(f'art/hero/5-{tilt}-0-{n}.png')
            if not tilt: lying=out.rotate(-90,expand=True); page.paste(lying,(n%4*415,n//4*250-40),lying)
    page.crop((0,0,4*415,760)).save('build/swimg.png')
if __name__=='__main__' and sys.argv[1]=='cut': cut()

# --- the crawl with an arched back, painted once more over the assembled frames ---
ARCH=15                                  # chest and feet this far up (of our pixels, 8 to a sprite pixel), hips as far down, when he lies
def bend(a,cy):
    """Head-up as the frames are kept, 'up when he lies' is to the left here."""
    h,w=a.shape[:2]; y=np.arange(h); u=np.clip((y-(cy+h)/2)/((h-cy)/2),-1.25,1); dx=ARCH*(1-2*u*u)
    pm=a.copy(); pm[...,:3]*=pm[...,3:]/255; yy,xx=np.mgrid[0:h,0:w].astype(float); o=np.stack([nd.map_coordinates(pm[...,i],[yy,xx-dx[:,None]],order=1) for i in range(4)],-1)
    o[...,:3]=o[...,:3]*255/np.maximum(o[...,3:],1); return o,dx
def frames():
    made=cells(); cy=made[BASE][1][1]; out=[]
    for n in range(12):
        a,dx=bend(crawl(made,n),cy); out.append(a)
    return out,made[BASE][1],dx
def crawlguide():
    fr,(cx,cy),dx=frames(); x0,x1=8*S,72*S; cw=x1-x0; ch=CH-CH%8
    for p in range(4):
        o=Image.new('RGB',(1536,-(-ch//64)*64),tuple(G.astype(int)))
        for k in range(3):
            a=fr[p*3+k]; im=Image.fromarray(a.clip(0,255).astype('uint8'),'RGBA').crop((x0,0,x1,ch)); o.paste(im,(k*cw,0),im); im.save(D+f'crawl_{p*3+k}.png')
        o.save(D+f'crawl{p}.png'); print(o.size)
def final(take='36'):
    head,st=headpic(); fr,(cx,cy),dx=frames(); x0,x1=8*S,72*S; cw=x1-x0; ch=CH-CH%8; page=Image.new('RGB',(4*415,760),(70,110,150)); hx=float(np.interp(cy,np.arange(len(dx)),dx))
    for n in range(12):
        src=np.asarray(Image.open(D+f'crawl_{n}.png')).astype(float); p=np.asarray(Image.open(D+f'crawlp{n//3}_{take}.png').convert('RGB')).astype(float)[:ch,(n%3)*cw:(n%3+1)*cw]
        sp=nd.gaussian_filter(src[...,3]/255,1.6); near=np.abs(p-G).max(2); al=np.clip((sp-.3)/.3,0,1)*np.where((sp<.92)&(p[...,1]-np.maximum(p[...,0],p[...,2])>6)&(near<60),0,1); al=nd.gaussian_filter(al,.8)
        cell=Image.new('RGBA',(CW,CH)); cell.paste(Image.fromarray(np.dstack([p,al*255]).clip(0,255).astype('uint8'),'RGBA'),(x0,0))
        for tilt in (0,25):
            hh=head.rotate(90-tilt,Image.BICUBIC,expand=True); hc=(cx+hx-.6*S,cy+2.6*S*1.2); layer=Image.new('RGBA',cell.size); layer.paste(hh,(int(hc[0]-hh.width/2),int(hc[1]-hh.height/2)))
            # a neck from under the jaw into the collar, behind both (the user: "his head is disconnected from his body")
            from PIL import ImageDraw
            nk=Image.new('RGBA',cell.size); d=ImageDraw.Draw(nk); bx,by=cx+float(np.interp(cy+6.5*S*1.2,np.arange(len(dx)),dx)),cy+6.5*S*1.2; jx,jy=hc[0]+1.0*S,hc[1]+.4*S
            d.polygon([(jx-2.3*S,jy),(jx+2.3*S,jy),(bx+2.9*S,by),(bx-2.9*S,by)],fill=SKIN+(255,)); d.polygon([(jx-2.3*S,jy),(jx-.6*S,jy),(bx-1.2*S,by),(bx-2.9*S,by)],fill=tuple(int(v*.78) for v in SKIN)+(255,))
            nk=nk.filter(ImageFilter.GaussianBlur(2.2)); im=nk; im.alpha_composite(cell); im.alpha_composite(layer)
            out=im.resize((330,405),Image.LANCZOS); out.save(f'art/hero/5-{tilt}-0-{n}.png')
            if not tilt: lying=out.rotate(-90,expand=True); page.paste(lying,(n%4*415,n//4*250-40),lying)
    page.save('build/swimg.png')
if __name__=='__main__' and sys.argv[1]=='crawl': crawlguide()
if __name__=='__main__' and sys.argv[1]=='final': final(*sys.argv[2:])
