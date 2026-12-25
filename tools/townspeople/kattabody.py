"""After kattaq3.py: plain fur instead of tabby stripes, the QFG3-like head on the body. guide marrak:b sarra:a | paint | join name:headtake:bodytake -> c_<name>_u.png"""
import sys; A=sys.argv[1:]; R='D:/development/qfg5-demake/'; W=R+'build/folk/'; sys.path[:0]=[R+'tools']; sys.argv=sys.argv[:1]
import numpy as np, scipy.ndimage as nd
from PIL import Image,ImageDraw,ImageFilter
G=np.array((108,132,96.)); BOX={'marrak':(200,30,620,579),'sarra':(130,16,570,591)}; AT={'marrak':(302,34),'sarra':(234,19)}
RAMP={'marrak':((58,26,16),(190,116,62),(248,212,164)),'sarra':((40,22,16),(146,88,52),(238,192,142))}
def poly(P,b=0): m=Image.new('L',(832,1088)); ImageDraw.Draw(m).polygon(P,fill=255); return np.asarray(m.filter(ImageFilter.GaussianBlur(b)) if b else m).astype(float)/255
def load(f): return np.asarray(Image.open(W+f).convert('RGB')).astype(float)
def head(n,t):
    v=load(f'v_k{n}_{t}.png'); g=(np.abs(v-nd.median_filter(v[5:60,300:500].reshape(-1,3).mean(0),1)).sum(2)>48); g=nd.binary_fill_holes(nd.binary_opening(g,iterations=3)); q=lambda P:[((x-110)*1.7,y*1.7) for x,y in P]
    if n=='marrak': cut=poly(q([(100,0),(620,0),(620,470),(502,486),(500,530),(410,586),(330,586),(240,566),(196,545),(178,488),(100,440)]))
    else: cut=poly([(0,0),(832,0),(832,945),(0,965)]); g&=~((v[...,2]>v[...,1]*1.35)&(v[...,0]<v[...,2]*1.2)&(np.mgrid[0:1088,0:832][0]>760))
    m=nd.gaussian_filter(nd.binary_erosion((g*cut)>.5,iterations=3).astype(float),2.5); s=(208,272); k=lambda a: np.asarray(Image.fromarray(a.astype('uint8')).resize(s,Image.LANCZOS)).astype(float)
    V=np.zeros((1088,832,3)); M=np.zeros((1088,832,1)); x,y=AT[n]; V[y:y+272,x:x+208]=k(v); M[y:y+272,x:x+208,0]=k(m*255)/255; return V,M
def pipes(): return poly([(319,203),(409,203),(409,318),(396,326),(360,346),(319,346)],.8)[...,None]
if A[0]=='guide':
    for w in A[1:]:
        n,t=w.split(':'); a=load(f'c_{n}_t.png'); l=a.mean(2)/255; r,g,b=[a[...,i] for i in range(3)]; bg=np.abs(a-G).sum(2)<60
        if n=='marrak':
            a=a*(1-(e:=poly([(290,20),(620,20),(620,275),(552,252),(532,236),(506,212),(488,206),(480,230),(350,236),(322,228),(290,232)],1)[...,None]))+G*e
            e=poly([(346,205),(484,205),(478,300),(356,262)],2)[...,None]; a=a*(1-e)+np.array((200,140,90.))*e
            arms=poly([(216,240),(290,252),(300,340),(290,480),(262,520),(216,480)])+poly([(530,270),(548,250),(640,330),(640,470),(520,462),(520,330)]); fur=(arms>0)&(g>r*.40)&~bg&(np.max(a,2)>85)
            band=((poly([(200,455),(279,484),(264,556),(244,600),(200,590)])+poly([(515,455),(640,455),(640,545),(520,545)]))>0)&(b>r*1.15)&(b>g*1.25)&(l<.45); a[band]=np.stack([a[band].mean(1)*.62]*3,1)*(1,.95,.9)
            paws=((poly([(200,560),(270,540),(270,660),(200,700)])+poly([(530,520),(620,520),(620,650),(560,640)])+(np.mgrid[0:1088,0:832][0]>935))>0)&(r>g*1.25)&(g>b*1.15)&~bg&(r>70)&(g<r*.72); aim=.44
        else:
            a=a*(1-(e:=poly([(215,10),(460,10),(460,204),(424,206),(300,206),(240,212),(215,212)],1)[...,None]))+G*e
            e=poly([(284,206),(424,206),(424,275),(300,275)],1.5)[...,None]; a=a*(1-e)+np.array((92,42,122.))*e; a=a*(1-pipes())+load('c_sarra_t.png')*pipes()
            y=np.mgrid[0:1088,0:832][0]; arms=poly([(150,345),(215,352),(300,300),(330,270),(362,290),(352,335),(290,375),(200,425),(150,420)])+poly([(390,305),(440,300),(475,345),(530,320),(570,380),(560,415),(490,412),(392,340)])
            fur=(arms>0)&(r>b*1.35)&(r>g*1.15)&(g<r*.70)&~bg; paws=((poly([(300,515),(380,510),(380,605),(300,605)])+poly([(215,760),(300,770),(300,850),(215,850)]))>0)&(r>g*1.2)&(g>b*1.2)&~bg&(r>110); aim=.42
        fur=nd.binary_fill_holes(nd.binary_closing(fur,iterations=3)); f=fur.astype(float); L=nd.gaussian_filter(l*f,13)/(nd.gaussian_filter(f,13)+1e-6); d=nd.distance_transform_edt(fur); L=(L-L[fur].mean())*.7+aim+np.clip(d/16,0,1)*.10-.05
        p=paws.astype(float); L2=l-l[paws].mean()+aim; ramp=lambda L: np.stack([np.interp(L,(.05,.42,.8),[c[k] for c in RAMP[n]]) for k in range(3)],2)
        for m,q in ((p,L2),(f,L)): m=nd.gaussian_filter(m,1)[...,None]; a=a*(1-m)+ramp(q)*m
        V,M=head(n,t)
        if n=='sarra': M=M*(1-pipes())
        np.savez_compressed(W+f'kb_{n}.npz',V=V.astype('float32'),M=M.astype('float32'),F=nd.gaussian_filter(np.maximum(f,p),1.2)[...,None].astype('float32')); Image.fromarray((a*(1-M)+V*M).clip(0,255).astype('uint8')).save(W+f'd_{n}3.png')
elif A[0]=='paint':
    import people as P; run=P.painter()
    T={'marrak':'strong katta man, humanoid feline race, tawny orange golden short plain fur on his face and his bare muscular arms, no stripes, stern calm face, necklace of white claws, open red waistcoat over pale chest fur, yellow silk sash, dark studded leather bracers on his wrists, purple trousers, bananas in his hand',
       'sarra':'grown katta woman musician, humanoid feline race, brown short plain fur on her face and arms, no stripes, egyptian striped headdress of yellow and dark green cloth falling to her shoulders, playing wooden pan pipes held in both hands, purple bodice, puffed teal sleeves, teal trousers'}
    for n in A[1:] or T:
        im=Image.open(W+f'd_{n}3.png').convert('RGB'); run(np.asarray(im.crop(BOX[n]).resize((832,1088),Image.LANCZOS)),'gouache painting, 1990s Sierra adventure game VGA character art, '+T[n]+', warm side light from the left, strong shadows, plain olive green background, crisp edges, visible brush strokes, painterly','tabby, striped fur, house cat, whiskers, human skin, cartoon, comic, vector art, flat shading, line art, outlines, 3d render, plastic, blurry, text, watermark, extra fingers, scenery, frame, border',{'j':(6,.36),'k':(1,.44)},.4,24,.45,W+f'v_{n}3_%s.png')
else:
    for w in A[1:]:
        n,t=w.split(':'); b=BOX[n]; im=Image.open(W+f'd_{n}3.png').convert('RGB'); q=im.copy(); q.paste(Image.open(W+f'v_{n}3_{t}.png').convert('RGB').resize((b[2]-b[0],b[3]-b[1]),Image.LANCZOS),b[:2]); m=nd.gaussian_filter(poly([(b[0]+12,b[1]+2),(b[2]-12,b[1]+2),(b[2]-12,b[3]-14),(b[0]+12,b[3]-14)]),5)[...,None]
        a=np.asarray(im)*(1-m)+np.asarray(q)*m; z=np.load(W+f'kb_{n}.npz'); V,M=z['V'],z['M']; y=np.mgrid[0:1088,0:832][0]; M=M*np.clip(((232 if n=='marrak' else 215)-y)/16,0,1)[...,None]   # below that the painter's own neck
        if n=='marrak': a=a*(1-z['F']*(1-np.array((.93,.84,.74))))     # arms, hands and feet as deep as his face
        a=a*(1-M)+V*M
        if n=='marrak':                                               # QFG5's cream muzzle and chin; nose and mouth stay dark
            m=poly([(300+u/2.462,40+v/2.462) for u,v in [(256,412),(282,378),(326,360),(350,384),(372,404),(392,396),(402,378),(430,380),(438,415),(430,455),(412,488),(368,500),(312,488),(268,452)]],3); l=a.mean(2)/255
            m=(m*np.clip((l-.24)/.12,0,1))[...,None]; c=np.stack([np.interp(l,(.2,.38,.52,.68),q) for q in ((120,206,242,253),(74,164,216,238),(44,112,168,204))],2); a=a*(1-m*.92)+c*m*.92
        x=np.mgrid[0:1088,0:832][1]
        for u,rx in ((416,13),(645,11)):                              # the eyes must still be seen when he is sixty pixels high: amber, dark rim and pupil, a light
            u=u/4+AT[n][0]; v=483/4+AT[n][1]; d=((x-u)/rx)**2+((y-v)/6.5)**2; k=lambda e: np.clip((1-e)*2.5,0,1)[...,None]; ring=k(d)
            a=a*(1-ring)+np.array((30,18,14.))*ring; i=k(((x-u)/(rx-3))**2+((y-v-.6)/4.6)**2); a=a*(1-i)+np.array((236,184,62.))*i; i=k(((x-u-1)/3)**2+((y-v-.4)/4.4)**2); a=a*(1-i)+np.array((18,12,10.))*i; i=k(((x-u+2.2)/1.7)**2+((y-v+1.6)/1.7)**2); a=a*(1-i)+np.array((255,250,236.))*i
        Image.fromarray(a.clip(0,255).astype('uint8')).save(W+f'c_{n}_u.png')
