"""Old sprites dressed as QFG5's townspeople: guides for the painter. cast.py guide [name ..] -> build/folk/g_<name>.png and look.png"""
import sys; R='D:/development/qfg5-demake/'; sys.path[:0]=[R+'tools',R+'build/folk']; W=R+'build/folk/'
import numpy as np
from PIL import Image,ImageDraw,ImageFilter
G=(108,132,96); SIZE=(832,1088); TEAL,WHITE,SKIN=(30,112,104),(214,200,176),(196,134,92)
_c={}
def base(b):
    if not _c:
        import os,pickle; f=W+'bases.pkl'
        if os.path.exists(f): _c.update(pickle.load(open(f,'rb')))
        else:
            from ags import every; w=(4035,4044,12389,12390,12138,12139,12367,12368,4591,4588,4582); _c.update(every(lambda i,a,b:i in w)); pickle.dump(dict(_c),open(f,'wb'))
    if isinstance(b,int): im=_c[b]
    else:
        import people as P; im=P.cel(b)
    return np.asarray(im.convert('RGBA')).astype(float)
class Fig:
    """A sprite with room round it; coordinates stay those of the sprite."""
    def __init__(s,b,pad=(8,10,8,4)):
        a=base(b); s.px,s.py=pad[0],pad[1]; s.a=np.zeros((a.shape[0]+pad[1]+pad[3],a.shape[1]+pad[0]+pad[2],4)); s.a[pad[1]:pad[1]+a.shape[0],pad[0]:pad[0]+a.shape[1]]=a; s.over=[]
    def sel(s,box,what):
        r,g,b=[s.a[...,i] for i in range(3)]; on=s.a[...,3]>0; y,x=np.mgrid[:s.a.shape[0],:s.a.shape[1]]; x=x-s.px; y=y-s.py
        m=on&(x>=box[0])&(y>=box[1])&(x<box[2])&(y<box[3]); hi,lo=np.maximum(np.maximum(r,g),b),np.minimum(np.minimum(r,g),b)
        return m&{'all':on,'green':(g>r+12)&(g>b+8),'blue':(b>r+12),'grey':(hi-lo<26),'warm':(r>b+22),'dark':hi<80,'light':lo>140,'red':(r>g+55),'skin':(r>b+30)&(r>110),'olive':(np.abs(r-g)<34)&(g>b+22)}[what]
    def dye(s,box,what,rgb,con=1.):
        m=s.sel(box,what)
        if m.any():
            l=s.a[...,:3].mean(2); q=l[m]/max(20,np.median(l[m])); s.a[m,:3]=(np.array(rgb)*np.clip(1+(q-1)*con,.4,1.55)[:,None]).clip(0,255)
        return s
    def rub(s,box,what='all'): s.a[s.sel(box,what),3]=0; return s
    def poly(s,pts,rgb,light=.16): s.over.append(('p',pts,rgb,light)); return s   # lit from the left: light to dark across
    def line(s,pts,rgb,w=1.): s.over.append(('l',pts,rgb,w)); return s
    def face(s,model,box,mirror=False,fade=0,tone=None):   # QFG5's portrait of him, without the blue behind it, its head at box
        import spk,gra; im=gra.frames(spk.Spk(spk.DEFAULT_DATA+r'\CDN.SPK').read('GRA/%d.GRA'%(100000+model)))[0][0].convert('RGBA'); a=np.asarray(im).copy(); a[(a[...,2]>200)&(a[...,0]<60)&(a[...,1]<60),3]=0
        im=Image.fromarray(a); im=im.crop(im.getbbox())
        if fade or tone:   # the neck runs out below, and the skin in the body's colour
            a=np.asarray(im).astype(float); h,w=a.shape[:2]; y,x=np.mgrid[:h,:w]
            if tone: r,g,b=(a[...,i] for i in range(3)); m=(r>g+12)&(g>=b) if model!=32 else (a[...,:3].mean(2)>62)&~(g>r+12); l=a[...,:3].mean(2)/np.median(a[...,:3].mean(2)[m]); a[...,:3]=np.where(m[...,None],a[...,:3]*.35+.65*np.array(tone)*np.clip(l,.3,1.35)[...,None],a[...,:3])
            if fade: a[...,3]*=np.clip((h-1-y-h*.16*np.abs(x/w*2-1)**2)/(h*fade),0,1)
            im=Image.fromarray(a.clip(0,255).astype('uint8'))
        s.over.append(('f',box,im.transpose(Image.FLIP_LEFT_RIGHT) if mirror else im,0)); return s
    def under(s,pts,rgb,light=.2): s.over.insert(0,('u',pts,rgb,light)); return s
    def squash(s,y0,k):   # the rows below y0 that much shorter
        a=s.a; j=y0+s.py; low=Image.fromarray(a[j:].clip(0,255).astype('uint8')); low=low.resize((low.width,round(low.height*k)),Image.NEAREST); s.a=np.vstack([a[:j],np.asarray(low).astype(float)]); return s
    def flip(s): s.mir=True; return s
    def big(s,h=1000):
        a=s.a.copy(); im=Image.fromarray(a.clip(0,255).astype('uint8')); K=16; H,V=im.width*K,round(im.height*K*1.2)
        o=im.convert('RGBa').resize((H,V),Image.BICUBIC).convert('RGBA'); f=lambda p:((p[0]+s.px)*K,(p[1]+s.py)*K*1.2)
        for kind,pts,rgb,v in s.over:
            if kind=='f':
                (x0,y0),(x1,y1)=f(pts[:2]),f(pts[2:]); q=rgb.convert('RGBa').resize((round(x1-x0),round(y1-y0)),Image.BICUBIC).convert('RGBA'); o.alpha_composite(q,(round(x0),round(y0))); continue
            m=Image.new('L',o.size); d=ImageDraw.Draw(m)
            if kind in 'pu':
                q=[f(p) for p in pts]; d.polygon(q,fill=255); x0,x1=min(p[0] for p in q),max(p[0] for p in q); t=np.clip((np.arange(H)-x0)/max(1,x1-x0),0,1); c=np.array(rgb)[None]*(1+v-2*v*t)[:,None]; l=np.broadcast_to(c[None],(V,H,3))
            else: d.line([f(p) for p in pts],fill=255,width=round(v*K),joint='curve'); l=np.broadcast_to(np.array(rgb,float),(V,H,3))
            lay=Image.fromarray(np.dstack([l,np.full((V,H),255)]).clip(0,255).astype('uint8'),'RGBA'); lay.putalpha(m.filter(ImageFilter.GaussianBlur(3)))
            if kind=='u': lay.alpha_composite(o); o=lay
            else: o.alpha_composite(lay)
        o=o.crop(o.getbbox())
        if getattr(s,'mir',0): o=o.transpose(Image.FLIP_LEFT_RIGHT)
        k=min(h/o.height,780/o.width); o=o.resize((round(o.width*k),round(o.height*k)),Image.LANCZOS); p=Image.new('RGB',SIZE,G); p.paste(o,((SIZE[0]-o.width)//2,1044-o.height),o); return p
def pants(f,l,r,waist=31,foot=47.4):
    for i,(x0,x1,k0,k1) in enumerate((l,r)):
        f.poly([(x0,waist),(x1,waist),(k1,38),(k1-.6,44),(k1-2,foot),(k0+2,foot),(k0+.4,44),(k0,38)],WHITE,.2)
        for u in (.35,.68): f.line([(x0+(x1-x0)*u,waist+2),(k0+(k1-k0)*u,40),(k0+(k1-k0)*(.5+(u-.5)*.5),foot-.8)],(176,160,132),.35)
def slipper(f,x,y,way): f.poly([(x-way*2.4,y-2.4),(x+way*1.2,y-2.2),(x+way*4,y-1.2),(x+way*5.2,y-2.6),(x+way*4.6,y+.4),(x-way*2.4,y+.4)],TEAL,.1)
def guard():
    f=Fig(4035).rub((0,0,21,12)).rub((0,30,21,53)); slipper(f,7,50,-1); slipper(f,14,50,1); f.line([(7,46),(7,49)],SKIN,2); f.line([(14,46),(14,49)],SKIN,2); pants(f,(2.8,10.6,1.6,10.2),(10.6,18.2,10.9,19.4))
    f.poly([(3,27.5),(18,27.5),(18.3,31.8),(2.8,31.8)],TEAL); f.poly([(3,14.5),(7.4,12.6),(8,15.6),(3.4,17)],TEAL); f.poly([(18,14.5),(13.6,12.6),(13,15.6),(17.6,17)],TEAL); f.poly([(3.4,23),(6.4,23.4),(5.6,28),(3.4,28)],TEAL); f.poly([(17.6,23),(14.6,23.4),(15.4,28),(17.6,28)],TEAL)
    f.dye((0,9,21,31),'skin',(192,128,84)); f.poly([(7.4,10.6),(13.6,10.6),(15,14.4),(6,14.4)],(176,114,74),.2); f.face(45,(6.2,-2,14.8,13.6),fade=.14,tone=(196,130,86)); return f
def guardside():
    f=Fig(4044).rub((0,0,23,6)).rub((0,31,23,53)).dye((0,5,23,9),'green',(40,30,26)); slipper(f,7.2,50.4,1); slipper(f,12.4,50.8,1); f.line([(7,46),(7,49.4)],SKIN,2); f.line([(12,46),(12,49.8)],SKIN,2); pants(f,(5,10.6,3.4,10.2),(8,16,8,16.4))
    f.poly([(5.2,27.4),(16,27.4),(16.2,31.8),(5,31.8)],TEAL); f.poly([(5.4,14),(8.4,12.8),(8.2,17),(7.2,27.6),(5.2,27.6),(4.8,19)],TEAL); f.rub((0,24,23,31),'green')
    f.rub((0,0,23,12)); f.poly([(6,13.2),(13,13),(14.4,16),(8.6,17.6),(8,27.6),(5,27.6),(4.6,19)],TEAL,.22); f.poly([(9.6,24.6),(14.4,24.2),(15.6,28),(8.6,28)],TEAL); f.face(45,(4.8,-3.4,15,14.2),True)
    return f
def marrak():
    f=Fig(12389); f.dye((3,12,16,30),'olive',(178,30,34)); f.dye((0,12,4,26),'olive',(200,134,84)); f.dye((15,12,19,26),'olive',(200,134,84)); f.dye((0,14,19,30),'blue',(196,132,84)); f.dye((3,26,16,42),'blue',(74,42,134)); f.dye((3,26,16,42),'grey',(74,42,134)); f.dye((3,27,16,41),'all',(80,46,140),.8); f.dye((0,40,19,46),'all',(196,136,86)); f.dye((0,12,19,24),'blue',(196,136,86)); f.poly([(5,24),(14,24),(14,27.4),(5,27.4)],(214,176,50)); return f
def cat():
    from ags import every; im=every(lambda i,a,b:i==6542)[6542].convert('RGBA'); return im
def sarra():
    f=Fig(4591); f.dye((0,0,31,49),'warm',(204,146,78)); f.dye((0,0,31,30),'dark',(196,156,52)); f.dye((0,14,31,24),'blue',(112,34,132)); f.dye((0,24,31,49),'blue',(26,142,134)); f.rub((0,0,31,13))
    f.over.append(('f',(8.6,-3,22,13),(lambda im:im.crop((8,0,52,44)))(cat()),0)); f.poly([(9.4,13.5),(13,13),(15.4,16),(18,13),(21.6,13.5),(21,23.4),(10,23.4)],(112,34,132)); f.line([(10,23.6),(21,23.6)],(214,176,60),.7); f.poly([(6.8,13.6),(10,13),(9.8,19),(6,19.4)],(26,142,134)); f.poly([(21.2,13),(24.2,13.6),(25,19.4),(21.4,19)],(26,142,134))
    f.under([(5,34),(26,34),(28,49),(3,49)],(112,66,40)); return f
def arestes():
    f=Fig(12367); f.dye((0,8,29,27),'all',(112,58,34)); f.dye((0,24,29,31),'light',SKIN); f.dye((0,27,29,42),'dark',(176,82,36)); f.dye((0,0,29,8),'blue',SKIN); return f.flip()
def ann():
    f=Fig((4,327,0,0)); f.rub((0,0,12,5),'light'); f.rub((0,28,28,37)); f.poly([(7.5,28),(16.5,28),(16,38.5),(12.6,38.5),(12,30),(11.4,38.5),(7.6,38.5)],(226,170,132)); f.rub((0,36,28,43)); [f.poly([(x-1.4,37.6),(x+2.2,37.8),(x+5,39.4),(x+5.4,40.6),(x-1.6,40.6)],(180,26,32)) for x in (8.8,13.6)]
    f.poly([(6.4,4.6),(13.6,4.2),(9.6,-6)],(196,26,34)); f.poly([(6.2,4),(8.2,4),(8,9),(5.6,9)],(168,108,48)); return f
def julanar():
    f=Fig((1,97,5,0)); f.rub((0,8,3,49)); f.rub((17,8,20,49)); f.dye((0,0,20,12),'warm',(206,150,118)); f.dye((3,11,17,27),'blue',(28,92,52)); f.dye((3,26,17,46),'red',(34,96,50)); f.dye((0,44,20,49),'blue',(206,150,118))
    f.rub((0,0,20,9)); f.face(54,(5.2,-1,14.8,10.4)); f.squash(27,.78)
    f.poly([(2.6,25.6),(17.4,25.6),(19,29),(18.4,33),(1.6,33),(1,29)],(42,112,60)); f.poly([(1.8,32),(18.2,32),(18.4,42.4),(1.6,42.4)],(32,88,46)); f.line([(6,33),(5,42)],(22,64,34),.5); f.line([(10,32.6),(10,42)],(22,64,34),.6); f.line([(14,33),(15,42)],(22,64,34),.5); f.line([(3.4,22),(9.4,27)],(214,160,128),1.8); f.line([(16.6,22),(10.8,27.4)],(214,160,128),1.8); f.rub((0,42,20,60)); [f.poly([(x-1.4,41),(x+1.4,41),(x+1.6,44),(x-1.6,44)],(206,150,118)) for x in (6.6,13.4)]
    return f
def facs():
    f=Fig((1,57,2,0)); f.dye((0,8,27,27),'green',(170,172,176)); f.dye((0,9,27,24),'warm',(150,152,158)); f.dye((8,22,22,45),'all',(78,88,96)); f.rub((0,29,27,45))
    f.rub((0,0,27,8)); f.face(50,(6.6,-5,20.4,13.6)); f.poly([(9.6,11),(18,11),(16.6,20),(14,23.6),(11.4,20)],(222,222,226)); return f
def banker():
    f=Fig((4,160,2,0)); f.rub((0,27,30,51)); f.dye((0,8,30,28),'blue',(48,88,36)); f.dye((12,11,24,27),'red',(92,30,52)); f.rub((0,0,22,11)); f.rub((20,4,30,18)); f.face(57,(10.6,-1.5,22.4,13.6)); f.poly([(20,11),(25,12.5),(28.6,19),(28,26),(23,27),(22,16)],(48,88,36))
    f.line([(14,12),(14.6,26)],(92,58,136),1.6); f.line([(21,12),(23,25)],(92,58,136),1.6); return f
def gort(c=2):   # after QFG5: green skin, dark sleeveless vest, brown short sleeves, black ragged shorts, big shoes; stands like QFG1's brute
    f=Fig((1,450,2,c)); G2,VE,SH,TR,SO=(146,158,96),(34,50,34),(132,80,40),(40,38,43),(96,58,34)
    f.dye((0,0,40,60),'all',G2,.9); f.dye((8,9,21,25),'all',VE,.8); f.dye((12.5,9,16.5,25),'all',SH,.7); f.dye((0,8,8,20),'all',SH,.7); f.dye((21,8,40,20),'all',SH,.7); f.dye((6,24,23,41),'all',TR,.7)
    f.rub((22,24,26,33),'dark'); f.rub((21.5,30,27,34),'grey')
    for x,y in ((9.6,51.4),(16.6,52.6)): f.poly([(x-1.9,y-4.6),(x+1.7,y-4.6),(x+2.2,y-2),(x+2.6,y+.6),(x+1.6,y+1.8),(x-2.2,y+1.8),(x-3,y+.4),(x-2.4,y-2)],SO,.2)
    f.poly([(11.4,8),(17.6,8),(17,12.4),(14.4,14),(12,12.4)],(122,134,78),.1); f.face(32,(8.6,-4.4,21,11.4),True,fade=.14,tone=(158,170,98)); return f
def minos():
    f=Fig((3,408,1,0)); f.dye((0,8,20,37),'blue',(104,24,30)); f.dye((0,8,20,37),'dark',(70,16,22)); f.dye((0,24,20,45),'light',(62,24,26)); f.dye((0,24,20,45),'grey',(62,24,26)); f.rub((0,0,3,9)); f.dye((0,0,20,9),'blue',(150,146,144)); f.dye((9,0,20,9),'all',(188,186,184)); f.rub((0,0,20,8.6)); f.rub((10,8,20,12),'light'); f.face(33,(4.4,-1.6,14.2,10.4),True); return f
def town():   # 72, standing on the quay
    f=Fig((4,465,4,0)); f.dye((0,41,24,56),'all',(188,132,94)); f.dye((0,28,24,42),'all',(104,42,46)); f.dye((0,9,24,28),'blue',(34,60,40)); f.dye((0,9,24,28),'light',(150,132,88)); f.dye((0,9,24,24),'olive',(34,60,40)); f.dye((0,0,24,10),'red',(62,38,26))
    K=(168,148,100); f.poly([(2.4,10),(5,10.4),(5,17),(4.6,23),(1.8,21),(0,16.4),(.6,12.6)],K,.2); f.poly([(14.6,10),(16.4,10.6),(17,17),(17,23.6),(14.8,23.6),(14.4,16)],K,.2)
    f.poly([(9,15),(12,15),(12.4,24.6),(8.6,24.6)],K,.15); f.poly([(4,24),(16,24),(16,27.6),(3.4,27.6)],(120,92,54),.2); f.line([(5.6,3.4),(14.4,3.2)],(150,112,62),.8)
    for x0,x1,y in ((1,5.6,44),(1,5.4,46.6),(14,18.4,44),(14.4,18.8,46.6)): f.line([(x0,y),(x1,y+.4)],(52,34,26),.6)
    f.line([(1,50),(8.6,51)],(52,34,26),.8); f.line([(15,52),(22.4,51.4)],(52,34,26),.8); return f
def kokeeno():
    f=Fig((4,465,1,5)); f.a=f.a[:,::-1]; f.px=f.a.shape[1]-f.px-16; f.dye((0,40,16,56),'all',(196,138,98)); f.rub((0,0,16,10)); f.dye((0,9,16,28),'all',(150,96,52)); f.dye((6,10,12,18),'all',(150,152,158)); f.dye((0,26,16,34),'all',(150,30,34)); f.dye((0,34,16,41),'all',(196,138,98))
    f.poly([(3.4,41),(7.6,41),(7.2,51),(4,51)],(178,118,60)); f.poly([(8,41),(12,41),(11.6,51),(8.4,51)],(160,102,52)); f.poly([(2.4,26),(13,26),(14,35.4),(1.6,35.4)],(158,32,36)); [f.line([(x,28),(x-.3,35)],(104,20,26),.5) for x in (4.4,7,9.6,12)]
    f.over.append(('f',(1,-6,13,11.6),HELM(),0)); f.line([(-3,-10),(-3,54)],(96,62,38),1); f.poly([(-4.2,-8),(-3,-13.4),(-1.8,-8)],(196,200,206)); f.poly([(-2.6,14),(6.4,13),(7,22),(2.6,31),(-2.2,24)],(62,64,70)); f.line([(-2.6,14),(6.4,13),(7,22),(2.6,31),(-2.2,24),(-2.6,14)],(170,130,64),.6); return f
def HELM():
    import spk,gra; im=gra.frames(spk.Spk(spk.DEFAULT_DATA+r'\CDN.SPK').read('GRA/100030.GRA'))[0][0].convert('RGBA'); a=np.asarray(im).copy(); a[(a[...,2]>200)&(a[...,0]<60)&(a[...,1]<60),3]=0; im=Image.fromarray(a); return im.crop(im.getbbox())
def sibyl():
    f=Fig((1,315,1,0)); f.dye((0,0,40,60),'all',(34,120,124),.9); f.dye((0,0,40,15),'all',(190,148,88),.9)
    f.poly([(5.4,4),(8,3),(10.2,4.4),(10.6,8),(9.6,13),(6.4,13),(5,8)],(104,76,48),.3); f.poly([(9,22.6),(14.6,22),(15.4,29.6),(9.4,29.6)],(30,112,116),.3); f.line([(2.4,17.6),(17,17.6)],(206,160,60),.8); f.line([(1.4,45.4),(17.4,45.4)],(206,160,60),.6); return f
def shrunk(model,anim,turn,h,light=1.25):   # QFG5's model at a sprite's size, for whom the old games have nobody
    import model3d as M; md=M.Model(model); w=M.points(md,M.Moves(anim),0); D=(turn-180)%360; c=np.radians(D+90); e=np.concatenate(w); X=e[:,0]*-np.cos(c)+e[:,1]*np.sin(c); X0,X1=X.min(),X.max(); m=(X1-X0)*.15
    b=(X0-m,e[:,2].min()-2,X1+m,e[:,2].max()+2); q=M.draw(md,w,D,600/(b[3]-b[1]),b); q=q[0] if isinstance(q,tuple) else q; im=Image.fromarray(q.clip(0,255).astype('uint8')); im=im.crop(im.getbbox()); r=np.asarray(im.convert('RGBa').resize((round(im.width/im.height*h*1.2),h),Image.BOX).convert('RGBA')).astype(float)
    r[...,3]=np.where(r[...,3]>110,255,0); r[...,:3]=(255*(r[...,:3]/255)**(1/light)); f=Fig.__new__(Fig); f.px,f.py=4,4; f.a=np.pad(r,((4,4),(4,4),(0,0))); f.over=[]; return f
def fenris(): return shrunk(63,6300,182,44)
def queen():
    f=shrunk(66,6600,1,60); r,g,b=(f.a[...,i] for i in range(3)); y=np.arange(f.a.shape[0])[:,None]-f.py
    m=(f.a[...,3]>0)&(y>15)&(y<36)&(r>g-22)&(r-b<75); l=f.a[...,:3].mean(2)/max(1,np.median(f.a[...,:3].mean(2)[m])); f.a[...,:3]=np.where(m[...,None],np.clip(np.array((222,170,136.))*l[...,None],0,255),f.a[...,:3])
    f.line([(15,20.4),(26,20.4)],(212,168,50),.9) if 0 else None; return f
CAST={n:globals()[n] for n in 'guard guardside marrak sarra arestes ann julanar facs banker gort minos town kokeeno sibyl fenris queen'.split()}
if __name__=='__main__' and sys.argv[1]=='guide':
    N=sys.argv[2:] or list(CAST); o=Image.new('RGB',(1890,2*414))
    for j,n in enumerate(N):
        p=CAST[n]().big(); p.save(W+'g_%s.png'%n); q=p.resize((312,408)); ImageDraw.Draw(q).text((4,2),n,fill='white'); o.paste(q,(j%6*315,j//6*414))
    o.save(W+'look.png')
