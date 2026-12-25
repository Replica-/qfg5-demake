"""After feathers.py (Marrak) and kattabody.py join (Sarra): arms with muscle and fur, not smooth like sleeves. guide -> d_<name>5.png; paint; join name:take -> c_<name>_x.png"""
import sys; A=sys.argv[1:]; R='D:/development/qfg5-demake/'; W=R+'build/folk/'; sys.path[:0]=[R+'tools']
import importlib.util as iu; sys.argv=['x','none']
import numpy as np, scipy.ndimage as nd
from PIL import Image,ImageDraw,ImageFilter
src=open(W+'feathers.py',encoding='utf-8').read().split("if A[0]=='guide':")[0]; A2=A; exec(src); A=A2      # m_ and curve
IN={'marrak':'c_marrak_w.png','sarra':'c_sarra_u.png'}; BOX={'marrak':(195,230,605,766),'sarra':(140,180,570,742)}; G=np.array((108,132,96.))
AREA={'marrak':[(300,240),(262,240),(225,300),(195,470),(195,660),(262,660),(285,480),(300,400)],'marrak2':[(528,240),(600,280),(605,600),(560,620),(536,545),(520,470),(528,400)],'marrak3':[(330,262),(480,262),(474,430),(372,430)],
      'sarra':[(150,340),(222,346),(300,280),(360,285),(362,340),(300,352),(240,425),(150,425)],'sarra2':[(396,300),(440,300),(480,345),(530,315),(570,380),(560,420),(480,412),(396,350)]}
def fur(shape,ang,seed):
    n=np.random.default_rng(seed).normal(size=(1500,1500)); n=nd.gaussian_filter(n,(5,1.1)); n=nd.rotate(n,ang,reshape=False,order=1)[200:200+shape[0],300:300+shape[1]]; return n/n.std()
if A[0]=='guide':
    for n in IN:
        a=np.asarray(Image.open(W+IN[n]).convert('RGB')).astype(float); y,x=np.mgrid[0:1088,0:832]
        def D(P,c,b=.8,w=0,k=1.,only=None):
            global a; m=m_(P,b,w)*k
            if only is not None: m=m*only
            a=a*(1-m[...,None])+np.asarray(c,float)*m[...,None]
        if n=='marrak':
            D([(200,270),(251,282),(241,300),(236,318),(238,336),(236,354),(229,372),(225,392),(221,406),(214,424),(210,444),(210,474),(180,474),(180,270)],G); D([(620,250),(553,266),(564,288),(571,310),(572,328),(565,345),(568,362),(567,382),(572,400),(580,420),(584,440),(582,456),(620,456)],G)
        else: D([(224,349),(258,340),(286,323),(299,303),(306,282),(292,280),(262,306),(246,330)],(74,34,104),1)
        r,g,b=[a[...,i] for i in range(3)]; bgd=np.abs(a-G).sum(2)<52; skin=(r>g*1.2)&(g>b*1.12)&(g<r*.8)&(g>r*.45)&~bgd&(r>85); keys=[k for k in AREA if k.startswith(n)]
        z=np.maximum.reduce([m_(AREA[k],0) for k in keys]); s=nd.gaussian_filter((nd.binary_opening(nd.binary_fill_holes(nd.binary_closing(skin&(z>.5),iterations=2)),iterations=2)).astype(float),1.2)
        if n=='marrak': H,L,BR=(238,184,126),(96,48,24),(60,32,20)
        else: H,L,BR=(206,146,96),(70,38,24),(48,26,18)
        dark=lambda P,w=8,b=4,k=.95: D(curve(P),L,b,w,k,s); lite=lambda P,w=12,b=6,k=.95: D(curve(P),H,b,w,k,s)
        if n=='marrak':
            for P in ([(272,262),(256,280),(250,304)],[(244,350),(240,372),(238,390)],[(262,346),(258,366),(252,384)],[(228,414),(223,436),(222,460)],[(212,580),(216,600)]): lite(P)
            for P in ([(241,326),(256,334),(274,330),(292,312)],[(272,344),(270,368),(262,394)],[(292,340),(288,380),(278,430),(272,466)],[(230,402),(246,408),(264,402)],[(244,416),(242,440),(246,466)]): dark(P)
            for P in ([(540,262),(552,284),(558,304)],[(546,350),(550,370),(552,388)],[(562,414),(566,436),(568,452)]): lite(P)
            for P in ([(532,310),(544,330),(560,332),(570,320)],[(536,346),(537,372),(544,394)],[(566,346),(562,366),(564,384)],[(536,400),(552,406),(570,400)],[(538,418),(546,440),(548,452)]): dark(P)
            lite([(386,292),(400,306),(410,318)],14,7,.6); lite([(436,316),(450,304)],12,7,.6)
        else:
            for P in ([(182,360),(200,368),(236,358),(272,336)],[(312,296),(334,292)],[(530,340),(536,362)],[(440,330),(464,356),(494,368)],[(410,310),(428,312)]): lite(P,11,5)
            for P in ([(168,356),(170,384),(182,410),(214,402),(256,376),(294,346)],[(208,360),(204,378),(212,390)],[(410,350),(440,372),(480,398),(530,404)],[(508,350),(500,368),(508,384)]): dark(P,8,4.5)
            for P in ([(324,297),(353,301)],[(322,309),(354,314)],[(324,321),(350,327)],[(403,316),(428,314)],[(402,327),(428,326)],[(404,338),(426,338)]): D(P,L,.9,2.2,.8)
        for j,k in enumerate(keys):
            m=m_(AREA[k],2)*s; f=fur(m.shape,{'marrak':-6,'marrak2':8,'marrak3':0,'sarra':-62,'sarra2':60}[k],j); a=a*(1+(m*f*(.022 if k=='marrak3' else .04))[...,None])
        if n=='marrak':
            band=lambda P: D(curve(P),BR,.7,6)                                 # straps round the upper arms
            band([(238,336),(254,343),(276,343),(298,334)]); band([(528,336),(544,343),(560,342),(572,334)])
            for P,S in (([(207,474),(240,474),(279,490),(262,560),(252,578),(228,566),(204,563),(196,520)],[(222,520),(242,524),(258,530)]),([(522,462),(552,455),(586,460),(592,530),(566,530),(540,540),(530,506)],[(548,498),(565,496),(580,495)])):
                m=m_(P,1)*(a.max(2)<95); a=a*(1-m[...,None])+(np.array((84,82,94.))*(1.15-.5*np.clip((x-min(p[0] for p in P))/75,0,1))[...,None])*m[...,None]
                for u,v in S: D([(u+6*np.cos(t),v+7*np.sin(t)) for t in np.linspace(0,6.28,16)],(150,98,54),.8); D([(u-2+2.2*np.cos(t),v-3+2.2*np.sin(t)) for t in np.linspace(0,6.28,10)],(226,176,120),.8)
            for P in ([(208,475),(240,475),(278,491)],[(205,563),(230,567),(254,579)],[(521,465),(552,456),(586,462)],[(541,540),(566,531),(592,530)]): D(curve(P),(104,66,40),1,6)
        np.save(W+f'arm_{n}.npy',s.astype('float32')); Image.fromarray(a.clip(0,255).astype('uint8')).save(W+f'd_{n}5.png')
elif A[0]=='paint':
    import people as P; run=P.painter()
    T={'marrak':'strong katta man with bare muscular furry arms, tawny golden short animal fur over round shoulder, biceps and forearm muscles, thin dark leather straps around his upper arms, grey leather bracers with bronze studs and brown fur trim, necklace of white feathers, open sleeveless red waistcoat, bare furry chest, yellow sash, purple trousers','sarra':'katta woman with bare furry forearms and hands, brown short animal fur, slender forearms, fingers holding wooden pan pipes, short puffed teal sleeves ending at the elbow, purple bodice, jewelled belt, teal trousers'}
    for n in A[1:] or T:
        run(np.asarray(Image.open(W+f'd_{n}5.png').convert('RGB').crop(BOX[n]).resize((832,1088),Image.LANCZOS)),'gouache painting, 1990s Sierra adventure game VGA character art, '+T[n]+', warm side light from the left, strong shadows, plain olive green background, crisp edges, visible brush strokes, painterly','long sleeves, sleeves on arms, shirt, gloves, smooth cloth, human skin, tabby stripes, cartoon, comic, vector art, flat shading, line art, outlines, 3d render, plastic, blurry, text, watermark, extra fingers, scenery, frame, border',{'j':(6,.36),'k':(1,.44)},.4,24,.4,W+f'v_{n}5_%s.png')
else:
    for w in A[1:]:
        n,t=w.split(':'); b=BOX[n]; im=Image.open(W+f'd_{n}5.png').convert('RGB'); q=im.copy(); q.paste(Image.open(W+f'v_{n}5_{t}.png').convert('RGB').resize((b[2]-b[0],b[3]-b[1]),Image.LANCZOS),b[:2]); keys=[k for k in AREA if k.startswith(n)]
        m=np.maximum.reduce([m_(AREA[k],0) for k in keys]); m=nd.gaussian_filter(nd.binary_dilation(m>.5,iterations=4).astype(float),2.5)
        if n=='marrak': m*=1-m_([(505,540),(620,540),(620,700),(505,700)],3)            # his hand with the bananas stays
        a=np.asarray(im)*(1-m[...,None])+np.asarray(q)*m[...,None]; r,g,b=[a[...,i] for i in range(3)]
        s=nd.gaussian_filter(((r>g*1.15)&(g>b*1.08)&(g<r*.82)&(r>60)).astype(float),.8)*np.load(W+f'arm_{n}.npy')*m; s=s[...,None]
        a=a*(1-s*(1-np.array((.98,.88,.76) if n=='marrak' else (1.,.95,.88))))                       # fur, the colour of the face, not human skin
        for j,k in enumerate(keys): a=a*(1+m_(AREA[k],2)[...,None]*s*fur(m.shape,{'marrak':-6,'marrak2':8,'marrak3':0,'sarra':-62,'sarra2':60}[k],j+9)[...,None]*(.025 if k=='marrak3' else .045))
        Image.fromarray(a.clip(0,255).astype('uint8')).save(W+f'c_{n}_x.png')
