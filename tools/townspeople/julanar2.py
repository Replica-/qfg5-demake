"""Julanar's clothes and build as on QFG5's model: scooped bodice with yellow trim, open below over a bare waist, yellow belt, dark
skirt with leaves, sandals. From c_julanar_n.png (first copy: c_julanar_n0.png). guide -> d_julanar2.png; paint; join <take> -> c_julanar_z.png"""
import sys,os,shutil; A=sys.argv[1:]; R='E:/development/qfg5-demake/'; W=R+'build/folk/'; sys.path[:0]=[R+'tools']; sys.argv=sys.argv[:1]
import numpy as np, scipy.ndimage as nd
from PIL import Image,ImageDraw
S=W+'c_julanar_n0.png'
if not os.path.exists(S): shutil.copy(R+'tools/townspeople/painted/c_julanar_n.png',S)
y,x=np.mgrid[0:1088,0:832].astype(float); G=nd.gaussian_filter; GR=np.array([108,132,96.]); C=410.
def poly(P,b=.6): m=Image.new('L',(832*3,1088*3)); ImageDraw.Draw(m).polygon([(u*3,v*3) for u,v in P],fill=255); return G(np.asarray(m.resize((832,1088),Image.LANCZOS)).astype(float)/255,b)
def curve(P,n=16):   # smooth line through points
    P=np.array(P,float); Q=np.vstack([2*P[0]-P[1],P,2*P[-1]-P[-2]]); o=[]
    for i in range(1,len(Q)-2):
        for t in np.linspace(0,1,n,endpoint=False): o.append(.5*((2*Q[i])+(-Q[i-1]+Q[i+1])*t+(2*Q[i-1]-5*Q[i]+4*Q[i+1]-Q[i+2])*t*t+(-Q[i-1]+3*Q[i]-3*Q[i+1]+Q[i+2])*t**3))
    return [tuple(p) for p in o]+[tuple(P[-1])]
def mir(P): return [(2*C-u,v) for u,v in P[::-1]]
L=curve([(372,256),(345,272),(328,290),(326,314),(332,345),(323,385),(322,418),(332,455),(342,505),(341,560),(336,604)]); TORSO=L+mir(L)
s=curve([(374,258),(356,282),(351,312),(362,348),(386,374),(410,384)]); SCOOP=s+mir(s)[1:]
o=curve([(410,404),(397,436),(379,490),(362,540),(350,600)]); OPEN=o[::-1]+mir(o[::-1])
BELT=curve([(339,570),(362,576),(388,592),(410,606),(432,592),(458,576),(481,570)])+curve([(486,594),(460,606),(434,624),(410,640),(386,624),(360,606),(334,594)])
def line(P,w):
    m=Image.new('L',(832*3,1088*3)); ImageDraw.Draw(m).line([(u*3,v*3) for u,v in P],fill=255,width=round(w*3),joint='curve'); return G(np.asarray(m.resize((832,1088),Image.LANCZOS)).astype(float)/255,.6)
def figure(a): return nd.binary_fill_holes(nd.binary_opening(np.abs(G(a,(1,1,0))-GR).max(2)>20,iterations=3))
def guide():
    a=np.asarray(Image.open(S).convert('RGB')).astype(float); r,g,b=[a[...,i] for i in range(3)]; src=a.copy(); on=figure(a)
    blob=lambda cx,cy,sx,sy: np.exp(-((x-cx)/sx)**2-((y-cy)/sy)**2)
    arm=((r>g*1.28)&(r>110)&(y>535)&(y<700)); arm=nd.binary_opening(nd.binary_closing(arm,iterations=2),iterations=2); arm=G(arm.astype(float),1)     # forearms and hands stay in front
    white=(np.minimum(np.minimum(r,g),b)>128)&(y>290)&(y<575); 
    # torso
    t=(x-C)/88; rnd=1.12-.42*np.abs(t+.22).clip(0,2)**2.2
    skin=np.array((214,150,112.))*(rnd*(1-.05*np.clip((y-300)/280,0,1)))[...,None]
    skin*=(1-.20*np.exp(-((y-268)/16)**2)+.06*blob(372,322,24,20)+.03*blob(446,322,24,20)-.10*np.exp(-((x-C)/3.5)**2)*np.clip((y-348)/14,0,1)*np.clip((388-y)/8,0,1))[...,None]
    skin*=(1-.38*np.exp(-np.clip(y-404,0,999)/26)*(y>398)-.07*np.exp(-((x-C)/4)**2)*np.clip((y-450)/30,0,1)*np.clip((548-y)/20,0,1)-.5*blob(C,556,3,5)+.09*blob(384,520,12,40))[...,None]
    bod=np.array((26,92,46.))*(rnd*(1+.42*blob(366,372,24,26)+.26*blob(448,374,24,26)-.36*blob(368,420,34,12)-.36*blob(452,420,34,12)-.28*np.exp(-((x-C)/7)**2)*(y<410)))[...,None]
    for k,(u,q) in enumerate(((348,.10),(360,-.10),(462,.10),(474,-.12))): bod*=(1-.16*np.exp(-((x-u-(y-500)*q)/3.4)**2)*np.clip((y-430)/30,0,1))[...,None]
    f=bod; k=poly(SCOOP)[...,None]; f=f*(1-k)+skin*k; k=poly(OPEN)[...,None]; f=f*(1-k)+skin*k
    gold=np.array((222,186,70.))
    for P,w in ((s+mir(s)[1:],6),(o[::-1],5),(mir(o),5),(mir(o[::-1])[::-1],5)):
        sh=np.roll(line(P,w),3,0)[...,None]; f=f*(1-.35*sh); k=line(P,w)[...,None]; f=f*(1-k)+gold*(rnd*1.02)[...,None]*k
    m=poly(TORSO)*(1-arm); neck=(r>g*1.9)&(y<290)&(y>240)&(r>60)&(b<60)&(r<175); neck=G(nd.binary_opening(neck,iterations=1).astype(float),.8); hair=((r>g*1.5)&(r>b*1.7)&(y<290)&((x<368)|(x>452))).astype(float); m*=1-np.maximum(neck,G(hair,.8)); m*=np.clip((y-250)/4,0,1)
    rest=(r>g*1.05)&(g>b*1.5)&(y>262)&(y<335)&((x<352)|(x>468))&(r>60); rest=G(nd.binary_dilation(rest,iterations=3).astype(float),1)[...,None]*(1-G(hair,.8))[...,None]*(y<330)[...,None]; a=a*(1-rest)+np.array((24,84,44.))*rest
    # the sleeves' own shade falls beside the bodice; what the old bodice leaves outside is sleeve or ground
    a=a*(1-m[...,None])+f*m[...,None]
    # skirt: darker, so that it is not lost on the green ground, with leaves
    sk=(g>r*1.12)&(g>b*1.12)&(y>560)&on; on|=poly([(262,712),(300,690),(372,690),(372,800),(262,800)],0)>.5; hole=poly([(262,712),(300,690),(372,690),(372,800),(262,800)],0)>.5; sk=(nd.binary_closing(sk,iterations=5)|hole)&on&(y>560)&(y<1010); k=G(sk.astype(float),1)*(1-arm)*(1-m*(y<600)); l=a.mean(2)
    lum=src.mean(2); bad=np.abs(src-GR).max(2)<24; i=nd.distance_transform_edt(bad,return_distances=False,return_indices=True); lum=np.where(bad,lum[i[0],i[1]]*.8,lum); lum=np.where(G(bad.astype(float),4)>.1,G(lum,5),lum); sc=np.array((30,78,40.))*(.42+.62*np.clip(G(lum,1.5)/72,.3,1.9))[...,None]; a=a*(1-k[...,None])+sc*k[...,None]
    rng=np.random.default_rng(4); im=Image.new('L',(832*2,1088*2)); D=ImageDraw.Draw(im); ve=Image.new('L',im.size); V=ImageDraw.Draw(ve); pts=[]
    while len(pts)<17:
        u,v=rng.uniform(275,560),rng.uniform(690,985)
        if all(np.hypot(u-p,v-q)>56 for p,q in pts): pts.append((u,v))
    for u,v in pts:
        an=rng.uniform(-.9,.9)+(np.pi/2 if rng.random()<.8 else 0); ln,wd=rng.uniform(19,27),rng.uniform(7,10); T=np.linspace(-1,1,22); up=[(ln*q,wd*(1-q*q)*(1-.35*q)) for q in T]; dn=[(ln*q,-wd*(1-q*q)*(1-.35*q)) for q in T[::-1]]; ca,sa=np.cos(an),np.sin(an); tr=lambda p:((u+p[0]*ca-p[1]*sa)*2,(v+p[0]*sa+p[1]*ca)*2)
        D.polygon([tr(p) for p in up+dn],fill=255); V.line([tr((-ln*1.5,3)),tr((-ln,0)),tr((ln*.9,0))],fill=255,width=3)
    k2=lambda i: G(np.asarray(i.resize((832,1088),Image.LANCZOS)).astype(float)/255,.7)*k
    lit=np.clip(G(lum,2)/72,.75,1.4)[...,None]; q=(k2(im)*.62)[...,None]; a=a*(1-q)+np.array((74,142,58.))*lit*q; q=(k2(ve)*.6)[...,None]; a=a*(1-q)+np.array((24,58,30.))*lit*q
    # belt
    bm=poly(BELT)*(1-arm); cy=np.interp(x,[334,C,486],[582,623,582]); go=np.array((220,186,78.))*(rnd*(1.05-.35*np.abs((y-cy)/17).clip(0,1.3)**2))[...,None]
    a*=(1-.4*np.roll(bm,5,0)*(1-arm))[...,None]; a=a*(1-bm[...,None])+go*bm[...,None]
    # sandals: bare feet with straps
    shoe=(y>985)&(r>g*1.18)&(g>b*1.25)&on&(y<1066); shoe=nd.binary_closing(shoe,iterations=4); k=G(shoe.astype(float),1)[...,None]; a=a*(1-k)+np.array((206,146,108.))*np.clip(G(src.mean(2),4)/88,.55,1.12)[...,None]*k
    for cx,d in ((342,-1),(487,1)):
        for yy,w in ((1006,7),(1027,9)):
            q=np.clip(1-np.abs(y-yy-((x-cx)/40)**2*7)/w,0,1); q=np.minimum(q*2.2,1)*G((nd.binary_dilation(shoe,iterations=2)&(np.abs(x-cx)<48)).astype(float),1); a=a*(1-q[...,None])+np.array((124,76,34.))*q[...,None]
        q=((nd.binary_dilation(shoe,iterations=3)&~nd.binary_erosion(shoe,iterations=2))&(y>1036)).astype(float); q=G(q,.8)[...,None]; a=a*(1-q)+np.array((92,56,28.))*q
        for t_ in range(4): u=cx+d*(-15+t_*10); q=(np.exp(-((x-u)/1.3)**2)*np.clip((y-1040)/5,0,1)*np.clip((1056-y)/4,0,1)*.5)[...,None]*k; a=a*(1-q)+np.array((120,72,52.))*q
    # the choker
    top=np.interp(x,(366,388,C,434,456),(247,261,266,261,247)); bot=top+17; q=G(((y>top)&(y<bot)&(x>369)&(x<454)).astype(float),.8)[...,None]; u=(x-C)/44
    sh=G(((y>=bot)&(y<bot+9)&(x>372)&(x<450)).astype(float),2.5)[...,None]; a*=1-.3*sh; a=a*(1-q)+np.array((138,18,24.))*(1.1-.5*np.abs(u+.2).clip(0,2)**2+.25*np.exp(-((y-top-5)/2.5)**2))[...,None]*q
    # hair a darker auburn, clean ground
    h=((src[...,0]>src[...,1]*1.55)&(src[...,0]>src[...,2]*1.6)&(y<275)&~((x>372)&(x<456)&(y>128))).astype(float); h=G(nd.binary_opening(h>0).astype(float),1.2)[...,None]; a=a*(1-h)+a*np.array((.74,.80,.86))*h
    halo=(x>538)&(y>330)&(y<560)&(src.min(2)<150)&(src[...,0]<src[...,1]*1.1); on&=~nd.binary_opening(halo,iterations=1); fig=on|(m>.3); q=G((~fig).astype(float),1)[...,None]; a=a*(1-q)+GR*q
    return a
if A[0]=='guide': Image.fromarray(guide().clip(0,255).astype('uint8')).save(W+'d_julanar2.png')
elif A[0]=='paint':
    import people as P; run=P.painter()
    run(np.asarray(Image.open(W+'d_julanar2.png').convert('RGB')),'gouache painting, 1990s Sierra adventure game VGA character art, realistic full body figure, calm grown woman of thirty five sitting upright, long dark auburn hair, green eyes, red choker, fitted dark green velvet bodice with a scooped neckline and yellow trim, open at the front below the chest over a bare waist, white half length linen sleeves with creases, yellow pointed belt, long dark green skirt with a pattern of green leaves and deep folds, hands resting in her lap, brown leather sandals with straps, realistic anatomy, dramatic warm side light from the left, strong deep shadows, rich cloth texture, plain olive green background, crisp edges, visible brush strokes, painterly',
        'nude, naked, lingerie, bikini, girl, child, teenager, cartoon, comic, caricature, anime, vector art, flat colours, flat shading, cel shading, line art, outlines, doll, 3d render, plastic, blurry, chair, crown, jewels, text, watermark, signature, scenery, ground shadow, extra limbs, extra fingers, frame, border',{'j':(6,.40),'k':(1,.46),'l':(3,.46)},.4,24,.5,W+'v_julanar2_%s.png')
else:
    v=np.asarray(Image.open(W+f'v_julanar2_{A[1]}.png').convert('RGB')).astype(float); d=np.asarray(Image.open(W+'d_julanar2.png').convert('RGB')).astype(float)
    on=figure(d); far=G(nd.binary_dilation(on,iterations=2).astype(float),1.2)[...,None]; v=v*far+GR*(1-far)
    # her bare chest and waist in the colour of her arms, with the soft light of the guide; the bodice fuller, as drawn
    z=np.maximum(poly(SCOOP),poly(OPEN)); z=z*(v[...,0]>v[...,1]*1.18)*(v[...,2]>v[...,0]*.36)*(y<600); z=G(z,.8)[...,None]; ld=G(d.mean(2),1.5); lv=v.mean(2); sk=np.array((205,146,114.))*(np.clip(ld/158,.4,1.15)*.7+.3*np.clip(lv/150,.5,1.15))[...,None]; v=v*(1-z)+sk*z
    bo=poly(TORSO)*(v[...,1]>v[...,0]*1.15); bo=G(bo,1)[...,None]; gd=G(d[...,1],2)/88; v=v*(1-bo)+v*np.clip(.45+.62*gd,.6,1.5)[...,None]*bo
    lo=((v.max(2)<95)|((v[...,0]>v[...,1]*1.15)&(v[...,0]<150)))&(((x>474)&(x<520))|((x>318)&(x<345)))&(y>478)&(y<568)&(v.min(2)<60); lo=G(nd.binary_dilation(lo,iterations=1).astype(float),1)[...,None]; v=v*(1-lo)+np.array((20,58,32.))*lo
    k=np.clip((252-y)/14,0,1)[...,None]; Image.fromarray((v*(1-k)+d*k).clip(0,255).astype('uint8')).save(W+'c_julanar_z.png')
