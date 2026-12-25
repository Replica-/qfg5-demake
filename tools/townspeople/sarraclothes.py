"""Sarra's clothes as in QFG5: open collar with yellow trim over a dark green piece, short bodice, bare waist, trimmed purple band. From c_sarra_P.png (after sarrapipes.py). guide -> d_sarra8.png; paint -> v_sarra8_*.png; join <take> -> c_sarra_y.png (- = as drawn)"""
import sys; A=sys.argv[1:]; R='D:/development/qfg5-demake/'; W=R+'build/folk/'; sys.path[:0]=[R+'tools']; sys.argv=sys.argv[:1]
import numpy as np, scipy.ndimage as nd
from PIL import Image,ImageDraw
BOX=(228,226,440,503); y,x=np.mgrid[0:1088,0:832].astype(float); G=nd.gaussian_filter
def poly(P,b=.5): m=Image.new('L',(832*4,1088*4)); ImageDraw.Draw(m).polygon([(u*4,v*4) for u,v in P],fill=255); return G(np.asarray(m.resize((832,1088),Image.LANCZOS)).astype(float)/255,b)
def masks():
    a=np.asarray(Image.open(W+'c_sarra_P.png').convert('RGB')).astype(float); r,g,b=[a[...,i] for i in range(3)]
    pur=(b>g*1.22)&(r>g*1.02)&(b>r*.8)&(poly([(236,234),(440,234),(440,408),(236,408)],0)>.5); pur=nd.binary_closing(pur,iterations=2)
    col=(poly([(294,224),(321.3,224),(326.6,262),(294,252)],0)>.5)&~((r>205)&(x<295.5)); belt=poly([(240,403),(300,404.5),(400,405),(425,401),(431,424),(430,432),(400,442),(362,449),(320,446),(290,439),(262,433),(238,434),(238,410)],0)>.5
    return a,pur,col,belt
if A[0]=='guide':
    a,pur,col,belt=masks(); src=a.copy(); al=G(nd.binary_dilation(pur|col|belt,iterations=1).astype(float),.7); g=np.random.default_rng(5); n=G(g.normal(size=x.shape),(5,1.2)); n/=n.std()
    side=np.clip((x-243)/184,0,1); t=2*side-1; round_=(1.10-.50*np.abs(t+.25)**2.2)                       # lit from the left, turning away at both sides
    fur=np.array((150,104,57.))*(round_*(1+.03*n))[...,None]
    bod=np.array((96,44,122.))*(round_*(1.05-.40*np.clip((y-262)/118,0,1)))[...,None]                        # short bodice
    for cx,cy,sx,sy,q in ((288,300,16,30,.22),(296,364,20,7,-.18),(400,362,16,8,-.18)): bod*=(1+q*np.exp(-((x-cx)/sx)**2-((y-cy)/sy)**2))[...,None]
    for k in range(5): bod*=(1-.16*np.exp(-((x-(262+k*36)-(y-380)*(.35-.17*k))/3.2)**2)*np.clip((y-350)/30,0,1))[...,None]   # gathers towards the hem
    tip=(354.,373.); sl=lambda side_: (tip[0]-272)/(tip[1]-235) if side_<0 else (444-tip[0])/(tip[1]-240); left=tip[0]-(tip[1]-y)*sl(-1); right=tip[0]+(tip[1]-y)*sl(1); d=np.minimum((x-left)*.86,(right-x)*.83)   # distance into the open V
    inn=np.where((y>266+(x-295)*.36)[...,None]&(y<297)[...,None],np.array((20,70,60.))*(1+.05*n)[...,None],fur*(.78+.10*np.clip((y-224)/40,0,1))[...,None])
    hem=383+3.5*(1-t**2); trim=399+33*(1-np.abs((x-342)/106).clip(0,1)**2.1); band=9+13*np.exp(-((x-342)/46)**2)
    f=np.where((y<hem)[...,None],bod,fur); f=np.where(((d>0)&(y<tip[1]))[...,None],inn,f)
    gold=lambda q: np.array((226,184,52.))*(1.08-.45*np.abs(q)**1.5)[...,None]*(round_*.95)[...,None]
    e=np.abs(d)<4.2; e&=(y<tip[1]+5); f=np.where(e[...,None],gold(d/4.2),f); f=np.where(((np.abs(np.abs(d)-4.6)<.7)&(y<tip[1]+5))[...,None],f*.6,f)
    be=y-hem; f*=(1-.42*np.exp(-np.clip(be,0,99)/6)*(be>0))[...,None]; f*=(1-.35*np.exp(-(be/1.1)**2))[...,None]        # the hem and its shadow on her
    mid=(be>0)&(y<trim); f*=np.where(mid,1-.10*np.exp(-((x-346)/3.5)**2)+.07*np.exp(-((x-318)/14)**2-((y-404)/10)**2),1)[...,None]
    nv=np.exp(-((x-346)/2.6)**2-((y-411)/3.4)**2); f*=(1-.55*nv*mid)[...,None]; f+=(20*np.exp(-((x-346)/4)**2-((y-416.5)/1.6)**2)*mid)[...,None]
    q=y-trim; pb=np.array((88,38,112.))*(round_*(1.05-.012*q.clip(0,30)))[...,None]; f=np.where((q>=0)[...,None],pb,f); f=np.where(((q>=0)&(q<6))[...,None],gold((q-3)/3),f); f=np.where((np.abs(q+.4)<.8)[...,None],f*.55,f); f=np.where((np.abs(q-6.4)<.7)[...,None],f*.6,f)
    bot=np.interp(x,(238,262,290,320,362,400,430),(434,433.5,440,447,450,443,433)); my=np.clip(2*bot-y+3,0,1087); teal=nd.map_coordinates(src[...,0],[my,x],order=1),nd.map_coordinates(src[...,1],[my,x],order=1),nd.map_coordinates(src[...,2],[my,x],order=1); teal=np.dstack(teal)      # trousers up to the band
    te=q>band+6; f=np.where(te[...,None],teal*(1-.35*np.exp(-np.clip(q-band-6,0,99)/4))[...,None],f); f=G(f,(.55,.55,0))
    a=a*(1-al[...,None])+f*al[...,None]
    fig=poly([(236,234),(440,234),(440,452),(236,452)],0)>.5; arm=(src[...,0]>src[...,2]*1.5)&(src[...,0]>src[...,1]*1.2)&~belt&~col&~pur&fig; sh=G(np.roll(arm.astype(float),(5,2),(0,1)),3); a*=(1-.38*sh*al*(y<384))[...,None]           # shadow of the arms on the bodice
    Image.fromarray(a.clip(0,255).astype('uint8')).save(W+'d_sarra8.png')
elif A[0]=='paint':
    import people as P; run=P.painter()
    run(np.asarray(Image.open(W+'d_sarra8.png').convert('RGB').crop(BOX).resize((832,1088),Image.LANCZOS)),'gouache painting, 1990s Sierra adventure game VGA character art, costume of a grown katta woman musician with brown short fur, short purple bodice with yellow trimmed collar over a dark green undershirt, brown fur waist with navel, purple waistband with yellow trim, teal silk trousers with folds, brown furry arms holding wooden pan pipes, warm side light from the left, visible brush strokes, painterly','nude, extra fingers, extra hands, human skin, belt buckle, jewels, cartoon, comic, vector art, flat shading, 3d render, plastic, blurry, text, watermark, frame, border',{'j':(6,.32),'k':(1,.40)},.45,24,.4,W+'v_sarra8_%s.png')
else:
    im=Image.open(W+'d_sarra8.png').convert('RGB'); a=np.asarray(im).astype(float); b=BOX
    if A[1]!='-':
        q=im.copy(); q.paste(Image.open(W+f'v_sarra8_{A[1]}.png').convert('RGB').resize((b[2]-b[0],b[3]-b[1]),Image.LANCZOS),b[:2]); _,p,c,e=masks(); m=G(nd.binary_dilation(p|c|e,iterations=2).astype(float),1.5); m*=np.clip((x-230)/5,0,1)*np.clip((438-x)/5,0,1)*np.clip((y-229)/5,0,1); a=a*(1-m[...,None])+np.asarray(q)*m[...,None]
    k=((a[...,0]>a[...,2]*1.35)&(a[...,1]<a[...,0]*.76)&(poly([(294,204),(319.5,204),(327,266),(294,262)],0)>.5)).astype(float); k=G(nd.binary_opening(k>0,iterations=1).astype(float),.8)[...,None]      # neck: one soft shadow under the chin
    s=np.clip((y-204)/52,0,1); s=(s*s*(3-2*s))[...,None]; a=a*(1-k)+(np.array((84,55,33.))*(1-s)+np.array((146,97,55.))*s)*k
    Image.fromarray(a.clip(0,255).astype('uint8')).save(W+'c_sarra_y.png')
