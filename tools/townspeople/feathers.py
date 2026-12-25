"""After kattabody.py join: Marrak's even waistcoat, bare tan chest and necklace of feathers. guide -> d_marrak4.png; paint -> v_marrak4_*.png; join <take> -> c_marrak_w.png"""
import sys; A=sys.argv[1:]; R='D:/development/qfg5-demake/'; W=R+'build/folk/'; sys.path[:0]=[R+'tools']; sys.argv=sys.argv[:1]
import numpy as np, scipy.ndimage as nd
from PIL import Image,ImageDraw,ImageFilter
BOX=(240,176,572,610); K=4
def m_(P,b=.8,w=0):
    m=Image.new('L',(832*K,1088*K)); d=ImageDraw.Draw(m); q=[(x*K,y*K) for x,y in P]
    d.line(q,fill=255,width=round(w*K),joint='curve') if w else d.polygon(q,fill=255)
    m=np.asarray(m.resize((832,1088),Image.LANCZOS)).astype(float)/255; return nd.gaussian_filter(m,b) if b else m
def curve(P,n=60):
    from scipy.interpolate import CubicSpline
    P=np.array(P,float); t=np.r_[0,np.cumsum(np.hypot(*np.diff(P,axis=0).T))]; return [tuple(p) for p in CubicSpline(t,P)(np.linspace(0,t[-1],n))]
CORD=[(321,231),(340,246),(368,258),(396,264),(424,264),(448,256),(465,239)]
def feathers(D):
    D(curve(CORD),(52,34,24),.6,7); D(curve([(x,y-1.5) for x,y in CORD]),(98,68,46),.6,2)
    for (x,y),(u,v) in (((329,239),(298,276)),((347,250),(328,300)),((371,260),(362,317)),((397,265),(395,325)),((422,265),(428,324)),((444,258),(461,313)),((459,247),(490,291))):
        p,q=np.array((x,y),float),np.array((u,v),float); n=np.array((-(q-p)[1],(q-p)[0]))/np.hypot(*(q-p)); t=np.linspace(0,1,24); w=6.2*np.sin(np.pi*np.clip(t*.86+.14,0,1))**.7; L=[p+(q-p)*s+n*k for s,k in zip(t,w)]; Q=[p+(q-p)*s-n*k for s,k in zip(t,w)]
        D([tuple(a) for a in L+Q[::-1]],(226,224,216),.5); D([tuple(a) for a in L]+[tuple(q),tuple(p)],(172,172,172),.5)
        for s in (.35,.5,.65,.8):
            for g in (1,-1): c=p+(q-p)*s; D([tuple(c),tuple(c+n*g*5.4+(q-p)*.07)],(128,128,132),.4,.9)
        D([tuple(p),tuple(p+(q-p)*.95)],(84,78,76),.4,1.5)
if A[0]=='guide':
    a=np.asarray(Image.open(W+'c_marrak_u.png').convert('RGB')).astype(float); G=np.array((108,132,96.)); y,x=np.mgrid[0:1088,0:832]
    def D(P,c,b=.8,w=0):
        global a; k=m_(P,b,w)[...,None]; a=a*(1-k)+np.asarray(c,float)*k
    def shade(P,c,f,b=.8):
        global a; k=m_(P,b)[...,None]; a=a*(1-k)+(np.asarray(c,float)*f[...,None]).clip(0,255)*k
    tan=np.array((206,140,84))
    D([(455,176),(600,176),(600,330),(576,320),(562,284),(546,258),(520,240),(480,226),(466,230)],G); D([(236,176),(325,176),(325,232),(298,238),(270,250),(252,272),(240,300),(230,330)],G)                                  # whiskers and the high right shoulder
    side=np.clip(1.12-(x-280)/520,.6,1.15)
    shade([(322,230),(298,238),(271,251),(254,274),(243,302),(262,330),(300,350),(330,300)],(184,110,60),1.08-0*x,2.5)
    shade([(472,228),(520,241),(545,259),(561,285),(572,318),(556,340),(526,350),(500,300)],(184,110,60),.94-0*x,2.5)
    shade([(318,228),(345,250),(396,266),(440,260),(468,228),(490,250),(490,440),(360,440),(330,280)],tan,side)       # chest
    for P,w in (([(418,270),(420,330),(418,420)],5),([(378,338),(396,350),(418,346),(440,350),(462,336)],6),([(384,376),(418,380),(456,374)],4),([(386,404),(418,408),(456,402)],4)): D(curve(P),(150,92,52),2.2,w)
    D([(384,300),(412,300),(410,336),(386,330)],(226,168,112),6); D([(428,302),(456,302),(454,330),(430,336)],(210,150,96),6)
    f=1.1-.35*np.clip((x-290)/250,0,1)+.10*np.sin(x/13+y/60); red=(170,28,22)
    shade([(325,232),(300,240),(287,250),(296,290),(299,340),(293,410),(283,466),(310,479),(345,488),(370,489),(381,470),(384,400),(380,330),(372,290),(350,258),(336,246)],red,f)
    shade([(467,232),(500,236),(533,250),(530,290),(530,340),(531,400),(529,462),(510,478),(488,488),(470,489),(462,470),(460,400),(463,330),(468,290),(470,256)],red,f)
    for P in ([(372,290),(380,330),(384,400),(381,470),(370,489)],[(468,290),(463,330),(460,400),(462,470),(470,489)],[(283,466),(310,479),(345,488),(370,489)],[(470,489),(488,488),(510,478),(529,462)]): D(curve(P),(92,14,14),.7,2.5)
    for P in ([(312,300),(318,370),(308,440)],[(346,320),(350,390),(342,460)],[(500,300),(504,370),(498,440)]): D(curve(P),(112,16,16),4,8)
    feathers(D); z=np.load(W+'kb_marrak.npz'); M=z['M']*np.clip((236-y)/14,0,1)[...,None]; a=a*(1-M)+np.asarray(Image.open(W+'c_marrak_u.png').convert('RGB'))*M; Image.fromarray(a.clip(0,255).astype('uint8')).save(W+'d_marrak4.png')
elif A[0]=='paint':
    import people as P; run=P.painter(); im=Image.open(W+'d_marrak4.png').convert('RGB')
    run(np.asarray(im.crop(BOX).resize((832,1088),Image.LANCZOS)),'gouache painting, 1990s Sierra adventure game VGA character art, chest of a strong katta man with tawny golden short plain fur, bare muscular tan chest, necklace of long grey and white feathers hanging from a brown fur cord, open sleeveless red cloth waistcoat with even fronts, yellow silk sash, bare muscular arms, dark leather bracers, warm side light from the left, strong shadows, plain olive green background, crisp edges, visible brush strokes, painterly','claws, teeth, fangs, spikes, white chest hair, buttons, shirt, cartoon, comic, vector art, flat shading, line art, outlines, 3d render, plastic, blurry, text, watermark, scenery, frame, border',{'j':(6,.36),'k':(1,.44),'l':(3,.50)},.4,24,.45,W+'v_marrak4_%s.png')
else:
    b=BOX; im=Image.open(W+'d_marrak4.png').convert('RGB'); q=im.copy(); q.paste(Image.open(W+f'v_marrak4_{A[1]}.png').convert('RGB').resize((b[2]-b[0],b[3]-b[1]),Image.LANCZOS),b[:2])
    m=nd.gaussian_filter(m_([(b[0]+12,b[1]+12),(b[2]-12,b[1]+12),(b[2]-12,470),(518,500),(506,b[3]-20),(b[0]+12,b[3]-20)],0),5)[...,None]; a=np.asarray(im)*(1-m)+np.asarray(q)*m
    k=m_(curve([(562,298),(566,312),(568,330),(570,350),(573,374)])+[(562,374),(558,340)],1.2)[...,None]; a=a*(1-k)+np.array((172,98,48.))*k      # no notch below the shoulder
    z=np.load(W+'kb_marrak.npz'); y=np.mgrid[0:1088,0:832][0]; M=z['M']*np.clip((236-y)/14,0,1)[...,None]; o=np.asarray(Image.open(W+'c_marrak_u.png').convert('RGB')).astype(float)
    Image.fromarray((a*(1-M)+o*M).clip(0,255).astype('uint8')).save(W+'c_marrak_w.png')
