"""After model.py paint: Sarra's pan pipes and striped headdress (v_sarrat_q), Marrak's necklace of claws (v_marrakt_r). guide -> d_*2.png; paint -> c_marrakt_n.png, c_sarrat_n.png"""
import sys; A=sys.argv[1:]; R='E:/development/qfg5-demake/'; W=R+'build/folk/'; sys.path[:0]=[R+'tools']; sys.argv=sys.argv[:1]
import numpy as np, scipy.ndimage as nd
from PIL import Image,ImageDraw,ImageFilter
BOX={'sarrat':(184,16,556,502),'marrakt':(236,196,560,620)}
if A[0]=='guide':
    def tool(im):
        def mask(P,b,w=0):
            m=Image.new('L',(1664,2176)); d=ImageDraw.Draw(m); q=[(u*2,v*2) for u,v in P]; d.line(q,fill=255,width=w*2,joint='curve') if w else d.polygon(q,fill=255); return m.resize((832,1088),Image.LANCZOS).filter(ImageFilter.GaussianBlur(b))
        return lambda P,c,b=.8,w=0: im.paste(c,(0,0),mask(P,b,w))
    im=Image.open(W+'v_sarrat_q.png').convert('RGB'); a=np.asarray(im).astype(int); y,x=np.mgrid[0:1088,0:832]; D=tool(im)
    hand=(a[...,0]>120)&(a[...,0]>a[...,1]*1.35)&(a[...,2]<a[...,1]*.62)&(((x>288)&(x<362)&(y>272)&(y<340)&(y>250+(360-x)*.3))|((x>388)&(x<450)&(y>298)&(y<360))); hand=nd.binary_opening(nd.binary_fill_holes(nd.binary_closing(hand,iterations=2)),iterations=2); keep=im.copy()
    D([(318,262),(350,240),(388,238),(400,262),(416,300),(396,330),(372,364),(344,364),(340,320),(312,292)],(74,30,100),2)
    for i in range(8):
        u=320+i*11; e=346-i*4; D([(u,204),(u+11,204),(u+11,e),(u,e)],(206,154,88),.5); D([(u+3,206),(u+3,e-2)],(238,200,140),.7,2); D([(u+9,206),(u+9,e)],(104,66,34),.5,2); D([(u+1,205),(u+9,205)],(70,42,24),.5,3); D([(u,e),(u+10,e)],(104,66,34),.5,2)
    for v in (238,246): D([(320,v),(407,v-1)],(168,62,40),.6,5)
    im.paste(keep,(0,0),Image.fromarray((nd.gaussian_filter(hand.astype(float),1)*255).astype('uint8')))
    hat=im.copy(); D2=tool(hat)
    for q in ([(258,96),(276,100)],[(252,122),(272,124)],[(246,152),(270,150)],[(252,178),(274,174)],[(262,200),(280,192)],[(300,60),(306,46)],[(330,56),(332,44)],[(362,56),(364,46)],[(392,62),(398,52)],[(420,96),(430,92)],[(420,122),(432,120)],[(418,150),(430,152)],[(412,176),(424,182)]): D2(q,(56,78,44),1.2,8)
    im.paste(hat,(0,0),Image.fromarray((nd.gaussian_filter(((a[...,0]>120)&(a[...,2]<70)&(a[...,1]>85)&(y<215)).astype(float),1)*255).astype('uint8')))
    im.save(W+'d_sarrat2.png')
    im=Image.open(W+'v_marrakt_r.png').convert('RGB'); D=tool(im)
    D([(352,240),(374,256),(400,266),(428,267),(450,258),(464,240)],(44,32,28),.7,7)
    for u,v,dx,dy in ((358,247,-4,24),(374,257,-3,28),(392,264,-2,30),(411,267,0,32),(430,266,2,30),(446,260,3,27),(459,248,5,22)): D([(u-5,v),(u+5,v),(u+dx,v+dy)],(240,234,214),.6); D([(u+4,v+2),(u+dx,v+dy)],(150,130,100),.6,2)
    im.save(W+'d_marrakt2.png')
elif A[0]=='paint':
    import people as P; run=P.painter()
    for n,t,e in [q for q in (('sarrat','brown tabby cat woman musician playing a set of wooden pan pipes, many bamboo reeds of different length tied side by side, held to her mouth with both furry hands, yellow headdress with dark green stripes, purple bodice, puffed teal sleeves',.36),('marrakt','orange tabby cat man, necklace of white claws around his neck, creamy white chest fur, open red waistcoat, yellow silk sash',.32)) if q[0] in (A[1:] or BOX)]:
        im=Image.open(W+f'd_{n}2.png').convert('RGB'); b=BOX[n]
        run(np.asarray(im.crop(b).resize((832,1088),Image.LANCZOS)),'gouache painting, 1990s Sierra adventure game VGA character art, '+t+', warm side light from the left, strong shadows, plain olive green background, crisp edges, visible brush strokes, painterly','cartoon, comic, vector art, flat shading, line art, outlines, 3d render, plastic, blurry, text, watermark, extra fingers, scenery, frame, border',{'s':(6,e)},.45,24,.4,W+f'v_{n}_%s.png')
        m=Image.new('L',im.size); ImageDraw.Draw(m).rectangle((b[0]+14,b[1]+14,b[2]-14,b[3]-14),fill=255); o=im.copy(); q=im.copy(); q.paste(Image.open(W+f'v_{n}_s.png').convert('RGB').resize((b[2]-b[0],b[3]-b[1]),Image.LANCZOS),b[:2]); o.paste(q,(0,0),m.filter(ImageFilter.GaussianBlur(5))); o.save(W+f'c_{n}_n.png')
if A[0] in ('paint','last'):   # the two for castcut.py; the crack in the stump is not to show the ground
    for n in ('sarra','marrak'):
        a=np.asarray(Image.open(W+f'c_{n}t_n.png').convert('RGB')).astype(float)
        if n=='sarra': y,x=np.mgrid[0:1088,0:832]; m=(x>352)&(x<394)&(y>580)&(y<660)&(a[...,1]>a[...,0]*.98); m=nd.gaussian_filter(nd.binary_dilation(m,iterations=2).astype(float),1)[...,None]; a=a*(1-m)+np.array((44,27,17.))*m
        Image.fromarray(a.clip(0,255).astype('uint8')).save(W+f'c_{n}_t.png')
