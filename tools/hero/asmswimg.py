"""The painted stroke: art/hero/5-<tilt>-0-<n>.png, lying head to the right, then turned head up as the game holds it."""
import sys; sys.path[:0]=['build/hero']; sys.argv=['x','G','n_none']; import finalst as F; import numpy as np; from PIL import Image; from scipy import ndimage as nd; from gold import gold
BG=np.array([112,122,134],float); st=lambda x,a,b:np.clip((x-a)/(b-a),0,1); head=F.H['0:0:0'].convert('RGB'); C=84      # 89 was 6% too big against the body, measured on QFG5's figure (the user asked)
def eye(im):
    """At this size his eye was a blue-grey smudge (the user: "hollow eyes?"): the shadow in the socket becomes skin, and an eye is drawn: white, dark iris, lid."""
    from PIL import ImageDraw,ImageFilter
    x=np.asarray(im).astype(float); yy,xx=np.mgrid[0:384,0:384]; box=(xx>138)&(xx<250)&(yy>138)&(yy<204); cold=box&(x[...,2]>x[...,0]-48); w=nd.gaussian_filter(cold.astype(float),2.5)[...,None]
    x=x*(1-w)+np.array([196,140,108])*w; big=Image.fromarray(x.clip(0,255).astype('uint8')).resize((1536,1536),Image.LANCZOS); d=ImageDraw.Draw(big); cx,cy=4*213,4*169
    d.polygon([(cx-46,cy+2),(cx-8,cy-20),(cx+34,cy-12),(cx+44,cy+4),(cx+20,cy+16),(cx-20,cy+14)],fill=(236,226,210))      # the white, seen from the side
    d.ellipse([cx+2,cy-20,cx+40,cy+18],fill=(52,84,120)); d.ellipse([cx+13,cy-10,cx+33,cy+10],fill=(12,14,20)); d.ellipse([cx+12,cy-14,cx+22,cy-5],fill=(235,240,245))
    d.line([(cx-50,cy+2),(cx-8,cy-24),(cx+36,cy-18),(cx+50,cy+2)],fill=(74,48,34),width=11); d.line([(cx-36,cy+14),(cx+22,cy+20)],fill=(150,100,78),width=5)
    d.line([(cx-56,cy-58),(cx+10,cy-70),(cx+58,cy-50)],fill=(150,104,52),width=13)                                          # the brow
    return big.filter(ImageFilter.GaussianBlur(2.2)).resize((384,384),Image.LANCZOS)
# head=eye(head)      # no longer: the user wanted the face as when he walks sideways, with its own soft eye
def walking(cell):
    """The head exactly as on the finished frame of his walk (3-0-0-0), laid where the cell has its own: the user compared the two and wanted them alike."""
    yel=lambda x:(x[...,0]>190)&(x[...,1]>140)&(x[...,2]<120)
    c=np.asarray(cell).astype(int); y,x=np.nonzero(yel(c)); w=Image.open('E:/development/qfg5-demake/art/hero/3-0-0-0.png').convert('RGBA'); wa=np.asarray(w).astype(int); wy,wx=np.nonzero(yel(wa)&(wa[...,3]>200)&(np.arange(wa.shape[0])[:,None]<170))
    s=(x.max()-x.min())/(wx.max()-wx.min()); w2=w.crop((0,0,w.width,190)).resize((round(w.width*s),round(190*s)),Image.LANCZOS); o=Image.new('RGB',cell.size,(112,122,134)); o.paste(w2,(round(x.min()-wx.min()*s),round(y.min()-wy.min()*s)),w2); return o
head=walking(head)
import os; NOD=float(os.environ.get('NOD',18))
def matte(a,lo,hi): return nd.gaussian_filter(st(np.abs(a-BG).max(2),lo,hi),.5)
def notleather(sk,c,m):
    """Highlights on the leather pass for skin and were wiped with the old face (specks behind his hair): a small one with leather all round it stays."""
    L,n=nd.label(sk); o=sk.copy()
    for i,s in enumerate(nd.find_objects(L)):
        s=tuple(slice(max(0,q.start-3),q.stop+3) for q in s); b=L[s]==i+1; ring=nd.binary_dilation(b,iterations=3)&~b
        if b.sum()<40 and m[s][ring].mean()>.9 and c[s][ring][:,0].mean()<165 and c[s][ring][:,2].mean()<110: o[s]&=~b
    return o
def tidy(im):
    """Loose flecks beside him go."""
    q=np.asarray(im).copy(); L,n=nd.label(q[...,3]>60); z=nd.sum(q[...,3]>60,L,range(1,n+1)); q[...,3][np.isin(L,[i+1 for i in range(n) if z[i]<.02*z.max()])]=0; return Image.fromarray(q)
def seat(c,m,q,ga):
    """Arms held back (frames 6 to 8): the painter lets the trousers run out into the ground and swell up to the far fist, so the cut by colour left a hole there or a
    hump (the user: "part of the pants is missing", then "6, 7, 8 all look wrong"). The layout does not lie on the painting (its boots are shorter), so the upper edge
    is simply a straight line from the boot tops to the waist, as on QFG5's figure; what is cloth or ground above it goes."""
    dark=(c.max(2)<70)&(m>.5); bl=(c[...,2]-c[...,0]>26)&(c.max(2)<175)&(c.max(2)>80); brown=(c[...,0]-c[...,2]>45)&(c[...,0]<190)&(c[...,0]>80)&(c[...,1]<c[...,0]*.8)&(m>.5)
    Lb,nb=nd.label(nd.binary_dilation(brown,iterations=5)); brown&=Lb==1+np.argmax(nd.sum(brown,Lb,range(1,nb+1)))      # the largest brown piece (a dark strap divides it): his fists pass for leather too
    x1=np.nonzero(brown.sum(0)>8)[0].min(); xs=np.nonzero(dark.sum(0)>8)[0]; x0=xs[xs<x1-20].max()+3
    y0=np.nonzero((bl&(c[...,2]-c[...,0]>30)&(m>.5))[:,x0:x0+8].any(1))[0].min(); y1=np.nonzero(brown[:,x1:x1+8].any(1))[0].min()
    yy,xx=np.mgrid[0:m.shape[0],0:m.shape[1]]; d=yy-(y0+(y1-y0)*(xx-x0)/(x1-x0)); cool=((np.abs(c-BG).max(2)<40)|bl)&(xx>=x0-2)&(xx<=x1+6)
    m=np.where(cool,m*st(d,-1.5,1.5),m)
    # and the skirt of his tunic hangs on past the belt between the two arms, as on QFG5's figure: the painter had made trousers of it (the user: "part of the tunic that's been cut off")
    hem=cool&(m>.5)&(xx>x1-44+(yy-y1)*.35)&(xx<=x1+6); w=nd.gaussian_filter(hem.astype(float),1.0)[...,None]; br=np.median(c[brown&(xx<x1+40)],0); l=c.mean(2); l=l/np.median(l[hem])
    return c*(1-w)+(br*.92*(1+.7*(l-1))[...,None])*w,m
def cap(c,m,n=14):
    """A figure cut off by the lower edge of its cell (the lower boot of frame 2) gets a rounded end, mirrored from its last rows."""
    md=np.median(c[-6:][m[-6:]>.5],0) if (m[-6:]>.5).any() else 0; cc=np.concatenate([c,nd.gaussian_filter(c[:-n-1:-1],(3,3,0))*.5+md*.5]); mm=np.concatenate([m,np.zeros((n,m.shape[1]))]); Lc,kc=nd.label(m[-1]>.5); yy,xx=np.mgrid[0:n,0:m.shape[1]]
    for i in range(1,kc+1):
        x=np.nonzero(Lc==i)[0]; cx,w=(x[0]+x[-1])/2,(x[-1]-x[0])/2+1; mm[-n:]=np.maximum(mm[-n:],(((xx-cx)/w)**2+((yy+1)/min(n,w*.9))**2<1)*m[:-n-1:-1])
    return cc,mm
hc=np.asarray(head.resize((C,C),Image.LANCZOS)).astype(float); yy_,xx_=np.mgrid[0:C,0:C]/C; warm=(hc[...,0]-hc[...,2]>32)&(hc[...,0]>120)&(hc.min(2)<178)&~((hc[...,0]<172)&(yy_>.74)&(xx_<.44)); hm=matte(hc,36,66)*np.where(yy_>.6,nd.gaussian_filter(warm.astype(float),.7),1)*(1-st(yy_,.84,.95)); hm=np.where(yy_>.55,st(hm,.3,.75),hm); hm=np.maximum(hm,nd.binary_fill_holes(hm>.5)&(yy_<.7)); hm=np.where((yy_>.5)&(hm<.45),0,hm); L2,n2=nd.label(hm>.3); hm=hm*(L2==1+np.argmax(nd.sum(hm>.3,L2,range(1,n2+1)))); hm=np.where(yy_>.62,hm*nd.gaussian_filter(nd.binary_opening(hm>.4,structure=np.ones((5,5))).astype(float),.6),hm);  y,x=np.nonzero((hc[...,0]>190)&(hc[...,1]>140)&(hc[...,2]<120)); HT,HR=y.min(),x.max(); HI=Image.fromarray(np.dstack([hc,hm*255]).astype('uint8'))
show=Image.new('RGB',(1344,1536),(70,110,150))
for p in (0,1):
    a=np.asarray(Image.open(f'build/hero/g/swim{p}.png').convert('RGB')); g=np.asarray(Image.open(f'build/hero/sheets/swim{p}.png').convert('RGB')); a=a.astype(float); g=g.astype(float)      # no gilding: it put yellow on the sleeves, and the head is laid on anyway
    ga=nd.gaussian_filter((np.abs(np.asarray(Image.open(f'build/hero/sheets/swim{p}_alpha.png')).astype(float))>127).astype(float),1.0); al=np.maximum(st(ga,.35,.65),st(ga,.03,.1)*matte(a,36,66)); al*=np.where((ga<.7)&(np.abs(a-BG).max(2)<14),0,1); near=nd.distance_transform_edt(ga>.5)<8; al=np.where(near&(np.abs(a-BG).max(2)<17),0,al); al=nd.gaussian_filter(al,.6)      # no ground along his edge
    # His trousers are nearly the ground's grey: a fifth of them was cut away with it (notches along the legs, a gap at the knee; they only show on a ground that is not blue).
    # So what lies between sure pieces of leg (blue cloth, black boot) and has the ground's colour is leg; elsewhere what has the ground's colour and reaches the outside goes (grey smudges at shoulder and chin).
    # the second, wider closing is for his seat between the arms held back (frames 6 to 8) and only there: elsewhere it fills the gap between his outstretched arms with grey
    blue=(a[...,2]-a[...,0]>26)&(a.max(2)<200)&(a.max(2)>80)&(al>.5); legs=nd.binary_opening(blue|((a.max(2)<70)&(al>.5)),iterations=1); yq,xq=np.mgrid[-7:8,-7:8]; disk=xq*xq+yq*yq<=50
    gl=(np.abs(a-BG).max(2)<26)&~nd.binary_dilation(blue,iterations=6); out=al<.3; al=np.where(nd.binary_propagation(nd.binary_dilation(out),mask=gl|out),0,al)
    fill=nd.binary_closing(legs,structure=disk)&(np.abs(a-BG).max(2)<40)&nd.binary_dilation(blue,iterations=7); yq,xq=np.mgrid[-12:13,-12:13]; only=np.zeros(al.shape,bool); only[:256]=p==1; only[256:512,:672]=p==1; fill|=nd.binary_closing(al>.5,structure=xq*xq+yq*yq<=150)&(np.abs(a-BG).max(2)<40)&nd.binary_dilation(blue,iterations=14)&only; al=np.where(fill,1,al); hol=nd.binary_fill_holes(al>.5)&~(al>.5); Lh,nh=nd.label(hol); zh=nd.sum(hol,Lh,range(1,nh+1)); al=np.where(np.isin(Lh,[j+1 for j in range(nh) if zh[j]<150]),1,al); al=nd.gaussian_filter(al,.5)
    v=(a[...,0]>a[...,1]*1.45)&(a[...,0]>a[...,2]*1.8)&(a[...,0]<205); w=nd.gaussian_filter(nd.binary_opening(v,iterations=3).astype(float),2)[...,None]; a=a*(1-w)+a*[.9,.99,1.3]*w      # the vest as in his other pictures
    red=nd.binary_dilation((a[...,0]>150)&(a[...,0]>a[...,1]*1.9)&(a[...,0]>a[...,2]*1.9),iterations=2); ir=nd.distance_transform_edt(red,return_distances=False,return_indices=True); a=a[ir[0],ir[1]]      # a red spot at the collar of frame 9: nothing on him is red
    for k in range(6):
        X,Y=k%2*672,k//2*256; c=a[Y:Y+256,X:X+672]; m=al[Y:Y+256,X:X+672].copy(); L_,n_=nd.label(m>.3); z_=nd.sum(m>.3,L_,range(1,n_+1)); m[np.isin(L_,[i+1 for i in range(n_) if z_[i]<.12*z_.max()])]=0;      # loose pieces of the neighbouring figure
        q=g[Y:Y+256,X:X+672]; h=(q[...,0]>185)&(q[...,1]>135)&(q[...,2]<115)&(q[...,0]-q[...,2]>90); h=nd.binary_opening(h,iterations=2); yy,xx=np.nonzero(h); t,r,l,b=yy.min(),xx.max(),xx.min(),yy.max()
        if p==1 and k<3: c,m=seat(c.copy(),m,q,ga[Y:Y+256,X:X+672])
        for tilt in (0,25):
            m2=nd.gaussian_filter(nd.minimum_filter(m,3),.6); wipe=np.zeros(m.shape); wipe[max(0,t-8):t+46,l-3:r+14]=1; keep=nd.gaussian_filter(np.where((np.abs(c-np.array([225,225,225])).max(2)<45)&(np.arange(256)[:,None]>t+20),0,wipe),1.2); m2=m2*(1-keep); sk=np.zeros(m.shape); sk[max(0,t-14):t+74,max(0,l-12):r+28]=1; sk=sk*((c[...,0]>165)&(c[...,1]>95)&(c[...,1]<195)&(c[...,2]<165)&(c[...,0]-c[...,2]>42)); sk=notleather(sk>0,c,m); m2=m2*(1-nd.gaussian_filter(nd.binary_dilation(sk>0,iterations=2).astype(float),1))      # what is left of the painted face and throat
            im=Image.new('RGBA',(672,548)); cc_,mm_=cap(c,m2); im.paste(Image.fromarray(np.dstack([cc_,mm_*255]).clip(0,255).astype('uint8')),(0,146)); hh=HI
            hx,hy=r-5-HR,146+t+1-HT; big=Image.new('RGBA',(672,548)); big.paste(HI,(hx,hy)); piv=((l+r)//2-6,146+t+38)
            from PIL import ImageDraw,ImageFilter
            sk_=hc[(warm)&(yy_>.5)&(yy_<.72)&(hc[...,0]>170)]; SK=tuple(int(v) for v in np.median(sk_,0)*.88)+(255,)      # a neck behind jaw and collar, back to his shoulders (the head hung in front of the collar)
            nk=Image.new('RGBA',(672,548)); dr=ImageDraw.Draw(nk); nx,ny=hx+.36*C,hy+.65*C; dr.line([(nx,ny),(nx-32,ny+6)],fill=SK,width=18); nk=nk.filter(ImageFilter.GaussianBlur(1.3))
            big=big.rotate(-tilt-NOD,Image.BICUBIC,center=piv)      # NOD: on QFG5's figure he looks a little down (the user)
            nk=nk.rotate(-tilt-NOD,Image.BICUBIC,center=piv)
            nk.alpha_composite(im); nk.alpha_composite(big); im=nk
            if not tilt: show.paste(im.crop((0,146,672,402)),(X,p*768+Y),im.crop((0,146,672,402)))
            im=tidy(im); im.rotate(90,expand=True).resize((330,405),Image.LANCZOS).save(f'art/hero/5-{tilt}-0-{p*6+k}.png')
show.save('build/hero/swim_show.png')
