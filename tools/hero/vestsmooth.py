"""Run after unbuckle.py. The leather of his vest from cu/out (cuirass.py), where it is clean, without the pits and blotches (they came with a later pass over the breastplate; the user: "weird holes in that frame"), and the front
standing frame with the same breastplate as when he walks (two chest shapes, a shadow under them; the user: it "doesn't have that same breast plate look").
vestsmooth.py [keys...]   default: views 0, 1, 4 and 5 of QFG3 (walking, running, standing). From copies in build/hero/before_vest (made on the first run).
build/vestsmooth.png: before and after."""
import sys,os,glob,shutil,re
os.environ['SRC']='E:/development/qfg5-demake/build/hero/before_vest/'
sys.path[:0]=['E:/development/qfg5-demake/build/hero']
import numpy as np, cuirass as C; from PIL import Image, ImageDraw; from scipy import ndimage as nd
R='E:/development/qfg5-demake/'; CLEAN=R+'build/hero/cu/out/'; OUTLINE=R+'build/hero/before_buckle/'; OUT=R+'art/hero/'; KEEP=R+'build/hero/before_vest/'; G=nd.gaussian_filter
FRONT=re.compile(r'$^')     # no chest is drawn any more (the user: "stop painting things manually"): chestsd.py has Stable Diffusion paint it
MODEL='3-0-2-7'; NU,NV=121,120
def rim(on,top,belt):
    """Left and right edge of the vest in each row from shoulder to belt, smoothed."""
    ys=np.arange(int(top),int(belt)); L=np.full(len(ys),np.nan); Q=L.copy()
    for i,y in enumerate(ys):
        x=np.nonzero(on[y])[0]
        if len(x): L[i],Q[i]=x[0],x[-1]
    ok=~np.isnan(L); L,Q=(np.interp(ys,ys[ok],e[ok]) for e in (L,Q)); return ys,*(nd.gaussian_filter1d(nd.median_filter(e,9,mode='nearest'),3,mode='nearest') for e in (L,Q))
def waist(a,m):
    """Upper edge of the painted belt: the first dark row right across."""
    ys,xs=np.nonzero(m>.5); x0,x1=np.percentile(xs,[25,75]).astype(int); dark=((a[...,:3].max(2)<62)&(a[...,3]>200))[:,x0:x1].mean(1); r=[y for y in range(int(ys.min()*.62+ys.max()*.38),ys.max()) if dark[y]>.4]
    return ys.min(),(r[0] if r else ys.min()+(ys.max()-ys.min())*.58)
def pecs(c):
    """The same leather and colours with the chest of a breastplate: the lower edge straight across, lifted only at the armpits, a narrow shadow, a flat belly (rounded, as painted, "now it looks like breasts", the user)."""
    lum=c.mean(2); order=np.argsort(lum.ravel()); ramp=c.reshape(-1,3)[order]; n=len(ramp); ramp=np.stack([nd.uniform_filter1d(ramp[:,z],n//12,mode='nearest') for z in range(3)],-1)      # his browns from dark to light
    v,a=np.mgrid[0:NV,0:NU].astype(float); v/=NV-1; a=np.abs(a/(NU-1)*2-1); S=lambda x:np.clip(x,0,1)**2*(3-2*np.clip(x,0,1))
    line=.60-.15*np.clip((a-.50)/.50,0,1)**2; d=v-line; plate=1/(1+np.exp(np.clip(d/.026,-40,40)))
    tone=plate*(.74+.14*np.exp(-((v-.33)/.17)**2-((a-.42)/.30)**2)-.20*np.exp(np.clip(d,-1,0)/.07)-.12*np.exp(-(v/.12)**2))      # lit in the middle of each side
    tone+=(1-plate)*(.60-.55*np.exp(-np.clip(d,0,None)/.12)-.40*S((a-.30)/.70))
    tone-=plate*(.60*S((a-.58)/.46)+.12*np.exp(-(a/.06)**2)*S((v-.35)/.1)); tone=G(tone,1.2)
    return ramp[(np.clip(tone,.02,.97)*(n-1)).astype(int)]
_model=None
def model():
    """The painted chest of MODEL, spread out from edge to edge and shoulder to belt, both sides alike."""
    global _model
    if _model is None:
        s,p,m,shade,b=C.parts(MODEL); a=np.asarray(p).astype(float); q=np.asarray(Image.open(CLEAN+MODEL+'.png').convert('RGBA')).astype(float)[...,:3]; top,belt=waist(a,m)
        on=(m>.5)&(a[...,3]>200)&(q[...,0]>q[...,1]*1.18)&(q[...,0]<200)&(q.max(2)>35); on=nd.binary_erosion(nd.binary_opening(on,iterations=2),iterations=2); ys,L,Q=rim(nd.binary_dilation(on,iterations=2),top,belt-2)
        v=np.linspace(0,len(ys)-1,NV); u=np.linspace(0,1,NU); yy=top+v[:,None]+0*u; xx=np.interp(v,range(len(ys)),L)[:,None]*(1-u)+np.interp(v,range(len(ys)),Q)[:,None]*u
        k=nd.map_coordinates(on.astype(float),[yy,xx],order=1)>.9; c=np.stack([nd.map_coordinates(q[...,z],[yy,xx],order=1) for z in range(3)],-1)
        k=k.astype(float); c=c*k[...,None]; c,k=c+c[:,::-1],k+k[:,::-1]; out=np.zeros_like(c); left=np.ones(k.shape)
        for sg in (1.2,3,7,15,40):                                              # where his throat is there is no leather: what is next to it goes on
            w=G(k,sg); have=np.clip(w/(.5 if sg==1.2 else .05),0,1)*left; out+=np.stack([G(c[...,z],sg)/np.maximum(w,1e-6) for z in range(3)],-1)*have[...,None]; left-=have
        _model=pecs(out/np.maximum(1-left,1e-3)[...,None])
    return _model
def chest(soft,m,a):
    h,wd=m.shape; top,belt=waist(a,m); ys,L,Q=rim(m>.4,top,belt-1); yy,xx=np.mgrid[0:h,0:wd].astype(float); l,q=np.interp(yy,ys,L),np.interp(yy,ys,Q)
    at=[np.clip((yy-top)/(belt-top),0,1)*(NV-1),np.clip((xx-l)/np.maximum(q-l,1),0,1)*(NU-1)]; new=np.stack([nd.map_coordinates(model()[...,z],at,order=1,mode='nearest') for z in range(3)],-1)
    lum=soft.mean(2); fine=np.clip(lum/np.maximum(G(lum*m,5)/np.maximum(G(m,5),1e-3),1),.9,1.1); new=new*(1+(fine-1)*.7)[...,None]
    up=np.clip((belt+3-yy)/6,0,1)[...,None]; return soft*(1-up)+new*up
keys=sys.argv[1:] or sorted(os.path.basename(f)[:-4] for f in glob.glob(OUT+'3-*.png') if re.match(r'3-(0|1|4|5)-\d+-\d+\.png$',os.path.basename(f)))
done=[]
for key in keys:
    if not os.path.exists(KEEP+key+'.png'): shutil.copy(OUT+key+'.png',KEEP+key+'.png')
    try: s,p,m,shade,belt=C.parts(key)
    except Exception as e: print('skipped',key,e); continue
    a=np.asarray(p).astype(float); rgb=a[...,:3]
    if (m>.5).sum()<300: continue
    brown=(rgb[...,0]>rgb[...,1]*1.10)&(rgb[...,0]<185)&(rgb.max(2)>45)&(a[...,3]>200); brown=nd.binary_closing(brown,iterations=3)&(rgb[...,0]<200)&(rgb.max(2)>40)&(a[...,3]>200)
    if not os.path.exists(CLEAN+key+'.png'): print('no clean leather',key); continue
    q=np.asarray(Image.open(CLEAN+key+'.png').convert('RGBA')).astype(float)
    if q.shape!=a.shape: print('size differs',key); continue
    if os.path.exists(OUTLINE+key+'.png'):                                         # what unbuckle.py changed stays as it is
        was=np.asarray(Image.open(OUTLINE+key+'.png').convert('RGBA')).astype(float); new=np.abs(was-a).max(2)>10
        if FRONT.match(key): new=np.where(np.arange(p.height)[:,None]>waist(a,m)[1]+4,new,nd.binary_opening(new&((rgb[...,0]<rgb[...,1]*1.40)|(rgb.max(2)<62)),iterations=1))      # there only buckle and belt: the leather round them gets the chest
        m=m*(1-np.clip(G(nd.binary_dilation(new,iterations=2).astype(float),1),0,1))
    qb=(q[...,0]>q[...,1]*1.10)&(q[...,0]<200)&(q.max(2)>40)&(q[...,2]>q[...,1]*.55); brown&=nd.binary_closing(qb,iterations=2)|(bool(FRONT.match(key))&(np.arange(p.height)[:,None]<waist(a,np.asarray(C.parts(key)[2]))[1]))      # leather in both, no gold
    if key.split('-')[2] in ('3','6'): brown=nd.binary_fill_holes(nd.binary_closing(brown,iterations=8))&(rgb[...,0]<200)&(rgb.min(2)<135)&(rgb.max(2)>45)&(rgb[...,0]>rgb[...,2]*1.12)&(a[...,3]>200)
    front=FRONT.match(key)
    if front: brown=nd.binary_dilation(nd.binary_fill_holes(nd.binary_closing(brown,iterations=6)),iterations=2)&(rgb.min(2)<125)&(rgb[...,0]>rgb[...,1]*1.12)&(rgb[...,0]<222)&(a[...,3]>200)|brown
    if front:                                                                      # the sprite's buckle left a hole in the leather above the belt
        top,belt=waist(a,m); yy=np.arange(p.height)[:,None]; m=np.maximum(m,G((nd.binary_closing(m>.5,iterations=30)&brown&(yy>top+(belt-top)*.5)&(yy<belt+1)).astype(float),.7))
    m=np.clip(m,0,1)*G(nd.binary_erosion(nd.binary_opening(brown,iterations=2),iterations=2).astype(float),1.5); back=key.split('-')[2] in ('3','6'); sg=6 if back else .9                 # his back has no chest to keep: the square patches there go
    w=np.maximum(G(m,sg),1e-3); rgb0=q[...,:3]
    soft=np.stack([G(rgb0[...,j]*m,sg)/w for j in range(3)],-1)                    # blurred inside the leather only: belt, shirt and hands do not run into it
    if front: soft=chest(soft,m,a)
    a[...,:3]=rgb*(1-m[...,None])+soft*m[...,None]
    if re.match(r'3-(0|1)-2-',key):                                                # walking and running towards us: the shoulders of the vest end in points (the user: "a bit pointy")
        on=a[...,3]>128; ys,xs=np.nonzero(m>.5); lim=ys.min()+(ys.max()-ys.min())*.32; rr=17; dy,dx=np.mgrid[-rr:rr+1,-rr:rr+1]; disk=dy*dy+dx*dx<=rr*rr
        tip=on&~nd.binary_opening(on,disk)&(np.arange(on.shape[0])[:,None]<lim)&(np.arange(on.shape[0])[:,None]>ys.min()-6)&nd.binary_dilation(brown,iterations=5)
        a[...,3]=a[...,3]*(1-np.clip(G(tip.astype(float),.8)*1.6,0,1))
    Image.fromarray(a.clip(0,255).astype('uint8'),'RGBA').save(OUT+key+'.png'); done.append(key)
print(len(done),'frames')
show=done[::max(1,len(done)//24)][:24]; o=Image.new('RGB',(12*300,-(-len(show)//12)*230),(70,110,150)); d=ImageDraw.Draw(o)
for i,k in enumerate(show):
    for j,f in enumerate((KEEP,OUT)):
        im=Image.open(f+k+'.png').convert('RGBA'); c=im.crop((0,int(im.height*.16),im.width,int(im.height*.56))); c.thumbnail((148,210)); o.paste(c,(i%12*300+j*150,i//12*230+14),c)
    d.text((i%12*300+2,i//12*230),k,fill='white')
o.save(R+'build/vestsmooth.png')
