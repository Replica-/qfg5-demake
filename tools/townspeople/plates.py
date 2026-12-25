"""The kattas taken apart, so that they can move: the figure without arms (Sarra also without stump and pipes), the arms, the pipes, one banana.
plates.py guide -> e_*.png; paint -> u_*_<take>.png"""
import sys; A=sys.argv[1:]; R='D:/development/qfg5-demake/'; W=R+'build/folk/'; sys.path[:0]=[R+'tools',W]
import numpy as np, scipy.ndimage as nd
from PIL import Image,ImageDraw
G=nd.gaussian_filter; GR=np.array((108,132,96.)); y,x=np.mgrid[0:1088,0:832].astype(float)
def load(f): return np.asarray(Image.open(W+f).convert('RGB')).astype(float)
def save(a,f): Image.fromarray(a.clip(0,255).astype('uint8')).save(W+f)
def poly(P,b=.6,shape=(1088,832)):
    m=Image.new('L',(shape[1]*3,shape[0]*3)); ImageDraw.Draw(m).polygon([(u*3,v*3) for u,v in P],fill=255); m=np.asarray(m.resize(shape[::-1],Image.LANCZOS)).astype(float)/255; return G(m,b) if b else m
def line(P,w,b=.6):
    m=Image.new('L',(832*3,1088*3)); d=ImageDraw.Draw(m); d.line([(u*3,v*3) for u,v in P],fill=255,width=round(w*3),joint='curve'); return G(np.asarray(m.resize((832,1088),Image.LANCZOS)).astype(float)/255,b)
def fill(a,known):                                       # the colours of what is known run on into the rest
    o=np.zeros_like(a); w=np.zeros(known.shape)
    for s in (2,5,12,30,80):
        k=G(known.astype(float),s); c=np.dstack([G(a[...,i]*known,s) for i in range(3)])/np.maximum(k,1e-6)[...,None]; t=np.clip(k*6,0,1)*(1-w); o+=c*t[...,None]; w+=t
    return o/np.maximum(w,1e-6)[...,None]
def over(a,c,m): return a*(1-m[...,None])+c*m[...,None]
LFORE=[(171,337),(185,343),(224,350),(262,338),(290,318),(299,298),(306,284),(322,273),(330,270),(343,282),(347,296),(355,300),(356,318),(355,333),(340,344),(318,346),(305,351),(292,366),(262,383),(235,394),(205,406),(185,410),(176,401),(173,375),(174,355)]
RFORE=[(397,309),(408,301),(437,302),(446,317),(452,341),(478,347),(490,330),(516,311),(524,325),(532,340),(533,358),(544,378),(542,391),(528,398),(505,395),(478,384),(447,384),(430,372),(412,357),(402,337),(397,318)]
PIPES=[(320,204),(412,204),(421,302),(427,351),(333,287)]; XFOOT=[(299,562),(304,549),(318,540),(340,536),(355,524),(362,520),(374,519),(377,530),(382,550),(389,573),(372,577),(350,581),(335,593),(318,599),(305,591),(302,575)]
def pipes(a):                                            # whole again: what the hands hide goes on as higher up in the same tube
    o=a.copy(); hid=(poly(LFORE,0)>.05)|(poly(RFORE,0)>.05); hid=nd.binary_dilation(hid,iterations=3); m=poly(PIPES,.5); sh=.125
    for i in range(1088):
        if not 204<i<355: continue
        for q in np.nonzero(hid[i]&(m[i]>.02))[0]:
            t=232+(i*7)%22; xs=q-(i-t)*sh; o[i,q]=nd.map_coordinates(a[...,0],[[t],[xs]],order=1)[0],nd.map_coordinates(a[...,1],[[t],[xs]],order=1)[0],nd.map_coordinates(a[...,2],[[t],[xs]],order=1)[0]
    b=line([(326,262),(424,336)],9,.5)*hid; o=over(o,np.array((150,38,22.)),b)
    return o,m
def splate():
    a=load('c_sarra_y.png'); o=a.copy()
    # no wood
    from importlib import util; sys.argv=['x','none','-']
    src=open(W+'sarrastump.py',encoding='utf-8').read().split("l_,r_=side(y)")[0]; ns={}; exec(src,ns); leg=ns['leg']()
    teal=(a[...,1]>a[...,0]*1.45)&(a[...,1]>a[...,2]*1.02)&(a[...,2]>a[...,0]*1.05); L,n=nd.label(nd.binary_opening(teal&(y>400),iterations=1)); s=nd.sum(teal,L,range(1,n+1)); teal=nd.binary_closing(np.isin(L,1+np.nonzero(s>1500)[0]),iterations=3)
    dark=(poly([(200,500),(330,500),(322,520),(300,545),(292,600),(292,700),(200,700)],0)>.5)&(a[...,0]<a[...,1]*1.02)&(a.sum(2)<230)
    keep=(teal|dark|(leg>.5)|(poly(XFOOT,0)>.5)|(poly([(290,440),(400,440),(400,470),(360,500),(352,502),(334,502),(322,497)],0)>.5))
    keep=nd.binary_fill_holes(nd.binary_opening(keep,iterations=2)); k=np.where(y>494,G(keep.astype(float),.9),1.); o=over(np.broadcast_to(GR,a.shape),o,k)
    # the bodice and the neck, whole
    r,g,b=a[...,0],a[...,1],a[...,2]; cover=(poly(LFORE,0)>.02)|(poly(RFORE,0)>.02)|(poly(PIPES,0)>.02); cover=nd.binary_dilation(cover,iterations=4)
    torso=[(262,214),(425,214),(440,250),(441,300),(433,350),(427,386),(346,387),(241,384),(232,352),(246,330),(247,285),(240,255)]
    V=[(272,214),(283,255),(305,288),(334,345),(353,373),(384,331),(418,281),(436,256),(443,214)]
    tm=poly(torso,.6); vm=poly(V,.6); pur=(b>g*1.55)&(b>r*1.02)&~cover&(y>250)&(y<384); skin=(r>g*1.3)&(g>b*1.25)&~cover&(y>386)&(y<415)&(x>250)&(x<420)
    P=fill(a,pur); s=fill(a,skin); nk=np.array((122,78,42.))*(1-.35*np.exp(-((y-222)/22)**2)-.22*np.clip((x-365)/70,0,1)+.10*np.exp(-((x-325)/28)**2-((y-300)/60)**2))[...,None]
    c=over(P,nk,vm); gn=poly([(294,262),(322,277),(353,294),(388,278),(424,264),(411,290),(387,320),(371,312),(353,304),(338,312),(324,322),(306,288)],.8); c=over(c,np.array((12,62,52.))*(1.12-.5*np.clip((x-300)/130,0,1))[...,None],gn)
    e=line([(283,255),(305,288),(334,345),(353,373)],8); c=over(c,np.array((214,168,34.)),e); e=line([(353,373),(384,331),(418,281),(436,256)],8); c=over(c,np.array((176,132,30.)),e); c=over(c,np.array((96,60,30.)),line([(289,258),(311,292),(338,345),(353,364),(380,328),(412,281),(428,260)],2)*.6)
    hd=nd.binary_dilation(cover,iterations=3)&(y<388)&(y>212); m=tm*G(hd.astype(float),1.2); o=over(o,c,m)
    belly=poly([(241,384),(300,386),(300,400),(262,398),(243,401)],.6)*(poly(LFORE,.6)); o=over(o,s,np.clip(belly*1.4,0,1))
    out=(poly(LFORE,0)>.01)|(poly(RFORE,0)>.01); out=nd.binary_dilation(out,iterations=3)&(tm<.02)&(y>300); hip=(y>384)&(x>236)&(x<440)&(poly([(236,398),(262,398),(262,420),(236,420)],0)>.5)
    sl=(g>r*1.5)&(y<352)&(y>200); out&=~nd.binary_dilation(sl&~cover,iterations=1); o=over(o,np.broadcast_to(GR,a.shape),G((out&~hip).astype(float),.8))
    # her mouth and chin, which the pipes hide
    ch=poly([(300,196),(405,196),(404,210),(396,224),(380,233),(356,235),(332,230),(312,218),(302,206)],1.2); fur=over(np.broadcast_to(np.array((116,76,42.)),a.shape),np.array((196,166,124.)),poly([(320,196),(400,196),(398,208),(388,222),(366,228),(340,223),(324,210)],4)); sh=np.clip((y-206)/26,0,1); fur=fur*(1-.30*sh)[...,None]; o=over(o,fur,ch*(np.clip((y-198)/5,0,1)))
    o=over(o,np.array((52,28,18.)),line([(381,196),(381,205),(372,212),(356,213),(340,208)],2.4)); o=over(o,np.array((52,28,18.)),line([(381,205),(389,211),(398,208)],2.4)); o=over(o,np.array((58,34,20.)),line([(312,222),(332,236),(356,241),(380,239),(398,229)],5,2)*.7)
    return a,o
def mplate():
    a=load('c_marrak_y.png'); o=a.copy(); r,g,b=a[...,0],a[...,1],a[...,2]
    ground=np.broadcast_to(GR,a.shape); left=poly([(180,215),(276,236),(280,247),(296,262),(299,275),(300,350),(297,385),(291,410),(284,440),(281,462),(284,468),(290,478),(290,520),(284,560),(278,604),(256,600),(240,700),(170,700)],.6)
    keep=poly([(250,612),(258,612),(276,622),(277,634),(270,632),(256,620)],0)                                      # the tip of his tail
    o=over(o,ground,left*(1-G(keep,.6))); right=poly([(527,245),(529,300),(527,350),(526,420),(523,455),(521,466),(512,474),(502,480),(504,518),(512,545),(524,580),(538,618),(553,655),(566,690),(720,690),(720,230),(600,230)],.6); o=over(o,ground,right)
    tr=poly([(507,540),(524,580),(538,618),(553,655),(567,692),(548,700),(500,700),(490,560)],.6); bun=nd.binary_dilation((r>120)&(g>95)&(b<g*.72)&(y>545)&(x>500)&(x<690)|(poly([(518,550),(536,550),(552,600),(560,690),(520,660),(508,620),(518,585)],0)>.5),iterations=5)
    p=(b>r*1.25)&(b>g*1.6)&~bun; c=fill(a,p&(x>455)&(y>560)&(y<730)); e=np.interp(y,(540,580,618,655,692),(508,524,538,553,567)); c=c*(1-.38*np.clip(1-(e-x)/16,0,1))[...,None]; o=over(o,c,tr*G(bun.astype(float),1.2))
    ch=[(296,262),(299,275)]; return a,o
def arm():                                               # his right forearm laid level, the hand open and upwards; 1152x640, four times as large
    a=load('c_marrak_y.png'); from math import atan2,cos,sin
    E,Wr=np.array((243,432.)),np.array((228,566.)); d=(Wr-E)/np.hypot(*(Wr-E)); k=4.; yy,xx=np.mgrid[0:640,0:1152].astype(float); u=(xx-190)/k; v=(yy-330)/k             # along the arm, across it
    px=E[0]+d[0]*u+d[1]*v; py=E[1]+d[1]*u-d[0]*v; s=np.dstack([nd.map_coordinates(a[...,i],[py,px],order=3,mode='nearest') for i in range(3)])
    half=np.interp(u,(-34,-20,0,18,40,60,70,100,135,142),(8,23,29,32,30,27,29,25,21,20)); m=np.clip((half-np.abs(v+np.interp(u,(-30,40,135),(-2,0,2))))*k/2+.5,0,1)*(u>-36)*(u<137)
    o=np.broadcast_to(GR,s.shape).copy(); lit=1.16-.52*np.clip((v/np.maximum(half,1)+1)/2,0,1)**1.4; fur=np.array((186,130,82.)); br=(u>47)&(u<130); base=np.where(br[...,None],np.array((70,72,84.)),fur); q=G(np.random.default_rng(3).normal(size=s.shape[:2]),(3,26)); q/=q.std(); c=base*(lit*(1+.05*q))[...,None]
    edge=np.exp(-((u-47)/2.6)**2)+np.exp(-((u-131)/2.6)**2); c=over(c,np.array((112,66,34.)),np.clip(edge,0,1)); o=over(o,c,m)
    for w in (76,92,108): z=np.hypot((u-w)/5.5,(v+1)/6.5); o=over(o,np.array((196,130,72.))*(1.15-.35*np.clip((v+6)/12,0,1))[...,None],np.clip((1-z)*8,0,1))
    P=lambda pts:poly([(190+p*k,330+t*k) for p,t in pts],1.5,(640,1152)); lh=np.array((196,142,94.))
    hand=P([(130,-18),(146,-17),(160,-13),(172,-10),(184,-9),(196,-12),(206,-15),(209,-11),(200,-4),(190,2),(180,9),(166,16),(150,20),(130,20)]); o=over(o,lh*(1.12-.40*np.clip((v+16)/36,0,1))[...,None],hand)
    for pts in ([(172,-3),(186,-4),(199,-7)],[(170,3),(182,3),(191,0)],[(168,9),(176,9),(183,6)]):
        z=Image.new('L',(1152,640)); ImageDraw.Draw(z).line([(190+p*k,330+t*k) for p,t in pts],fill=255,width=7,joint='curve'); o=over(o,np.array((104,62,34.)),G(np.asarray(z)/255.,1.8)*.8)
    th=P([(142,-14),(150,-20),(160,-26),(170,-30),(175,-27),(170,-21),(162,-14),(156,-9),(146,-8)]); o=over(o,lh*(1.10-.25*np.clip((v+28)/22,0,1))[...,None],th); z=Image.new('L',(1152,640)); ImageDraw.Draw(z).line([(190+p*k,330+t*k) for p,t in ((146,-8),(157,-8),(164,-14),(172,-21))],fill=255,width=6,joint='curve'); o=over(o,np.array((104,62,34.)),G(np.asarray(z)/255.,1.6)*.8)
    return o
def banana():
    yy,xx=np.mgrid[0:640,0:960].astype(float); cx,cy,ra=480.,60.,360.; ang=np.arctan2(xx-cx,yy-cy); rad=np.hypot(xx-cx,yy-cy); th=np.interp(ang,(-.86,-.80,-.66,-.3,.1,.45,.62,.70,.74),(20,18,34,66,72,58,34,18,14)); t=(rad-ra)/np.maximum(th,1); m=np.clip((1-np.abs(t))*th/2,0,1)*(ang>-.86)*(ang<.74); c=np.array((236,196,52.))*(1.12-.30*np.clip(t,0,1)-.10*np.clip(-t,0,1)+.08*np.exp(-((t+.2)/.2)**2))[...,None]; c=over(c,np.array((150,140,50.)),np.clip((-.66-ang)/.1,0,1)); c=over(c,np.array((52,36,22.)),np.clip((ang-.69)/.02,0,1)+np.clip((-.83-ang)/.02,0,1)); return over(np.broadcast_to(GR,c.shape),c,m)
if __name__=='__main__':
    if A[0]=='guide':
        a,o=splate(); save(o,'e_splate.png'); q,m=pipes(a); save(over(np.broadcast_to(GR,a.shape),q,m),'e_pipes.png'); _,o=mplate(); save(o,'e_mplate.png'); save(arm(),'e_arm.png'); save(banana(),'e_ban.png')
        S=[Image.open(W+f) for f in ('e_splate.png','e_pipes.png','e_mplate.png')]; L=Image.new('RGB',(832*3+600,1088)); [L.paste(q,(832*i,0)) for i,q in enumerate(S)]; L.paste(Image.open(W+'e_arm.png').resize((600,333)),(2496,0)); L.paste(Image.open(W+'e_ban.png').resize((600,400)),(2496,340)); L.resize((1900,668),Image.LANCZOS).save(W+'look.png')
    else:
        import people as P; run=P.painter(); I=lambda f:np.asarray(Image.open(W+f).convert('RGB')); neg='cartoon, comic, vector art, flat shading, 3d render, plastic, blurry, text, watermark, frame, border, '; tail=', plain olive green background, warm side light from the left, crisp edges, visible brush strokes, painterly'; h='gouache painting, 1990s Sierra adventure game VGA character art, '
        run(I('e_splate.png'),h+'full body figure of a grown noble brown katta woman, humanlike cat face with brown fur, closed calm mouth, cream muzzle, black nose, egyptian striped headdress and gold tiara, purple bodice with yellow trim over a dark green piece, modest open collar, puffy teal sleeves, bare waist, plain teal trousers, sitting'+tail,neg+'flute, pipes, hands, stump, wood, chair, cleavage, necklace',{'a':(6,.36),'b':(1,.42)},.4,24,.5,W+'u_splate_%s.png')
        run(I('e_mplate.png'),h+'full body figure of a muscular tan katta man without arms, red waistcoat over a bare chest, white feather necklace, golden sash, plain purple trousers with folds, bare feet'+tail,neg+'bananas, fruit, bag, arms, hands',{'a':(6,.36),'b':(1,.42)},.4,24,.5,W+'u_mplate_%s.png')
        run(I('e_arm.png'),h+'close up of one strong muscular tan arm of a man reaching level to the right, short tan fur, dark leather bracer with three brass studs, open human hand with the palm turned up, four fingers together and a thumb, realistic anatomy'+tail,neg+'claws, paw, extra fingers, two hands, sleeve, glove, banana, object in the hand',{'a':(6,.46),'b':(1,.5),'c':(3,.54),'d':(5,.5)},.4,24,.45,W+'u_arm_%s.png')
        run(I('e_ban.png'),h+'one single ripe yellow banana lying in a curve'+tail,neg+'bunch, two bananas, hand',{'a':(6,.46),'b':(1,.52)},.4,24,.45,W+'u_ban_%s.png')
