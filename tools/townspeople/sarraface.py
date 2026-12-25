"""More light and shadow in Sarra's face, several versions. guide -> d_sf_<v>.png; paint -> v_sf_<v>.png; page -> sarra_faces.png; use <v> -> c_sarra_y.png (the earlier one: c_sarra_y0.png)"""
import os,shutil,sys; A=sys.argv[1:]; R='E:/development/qfg5-demake/'; W=R+'build/folk/'; sys.path[:0]=[R+'tools',W]; sys.argv=sys.argv[:1]
import numpy as np, scipy.ndimage as nd
from PIL import Image,ImageDraw,ImageFilter
BOX=(262,54,436,282); V={'B':(.55,0,None),'C':(.9,0,None),'D':(1.25,0,None),'E':(.9,0,(1,.36)),'F':(1.25,0,(3,.42)),'G':(.8,1,(6,.34))}
if not os.path.exists(W+'c_sarra_y0.png'): shutil.copy(W+'c_sarra_y.png',W+'c_sarra_y0.png')
base=np.asarray(Image.open(W+'c_sarra_y0.png').convert('RGB')).astype(float); y,x=np.mgrid[0:1088,0:832].astype(float)
def poly(P,b): m=Image.new('L',(832*3,1088*3)); ImageDraw.Draw(m).polygon([(u*3,v*3) for u,v in P],fill=255); return nd.gaussian_filter(np.asarray(m.resize((832,1088),Image.LANCZOS)).astype(float)/255,b)
def skin():
    r,g,b=[base[...,i] for i in range(3)]; s=(r>g*1.2)&(g>b*1.15)&(g<r*.8)&(g<b*2.3)|((x>318)&(x<404)&(y>168)&(y<203)&(r>g)&(g>b)); s&=(poly([(284,120),(292,96),(310,82),(340,74),(380,76),(400,92),(405,130),(404,203),(284,216)],0)>.5); return nd.gaussian_filter(nd.binary_fill_holes(nd.binary_closing(s,iterations=2)).astype(float),1)
def eyes(): return np.maximum(poly([(314,122),(362,122),(362,154),(314,154)],2.5),poly([(376,124),(406,124),(406,154),(376,154)],2))
def guide(k,mark):
    a=base.copy(); r,g,b=[a[...,i] for i in range(3)]; n=nd.gaussian_filter(((poly([(290,200),(322,200),(322,238),(292,228)],0)>.5)&(r>g*1.25)&(r>b*1.3)&(g<r*.72)).astype(float),1)[...,None]; a=a*(1-n)+a.mean(2,keepdims=True)*np.array((1.30,.92,.55))*(1-.30*k*np.clip((226-y)/20,.3,1))[...,None]*n; s=skin(); dk=np.zeros((1088,832)); lt=dk.copy()
    if mark:                                                            # QFG5's own: pale cheeks and brows, dark round the muzzle and up the forehead
        for P,b,c,q in (([(296,150),(316,158),(334,166),(322,182),(300,190),(294,170)],6,(204,158,106),.6),([(318,120),(338,112),(358,118),(340,124)],4,(204,158,106),.55),([(382,118),(396,114),(402,122),(388,124)],3,(204,158,106),.5),([(362,78),(378,78),(376,112),(368,120),(360,108)],4,(92,50,26),.6),([(330,80),(344,78),(346,100),(338,106)],4,(92,50,26),.45),([(316,176),(326,168),(346,164),(362,172),(350,176),(330,180),(320,196)],2.5,(84,44,24),.55)):
            m=(poly(P,b)*s*q)[...,None]; a=a*(1-m)+np.array(c,float)*m
    for P,b,q in (([(284,90),(300,84),(345,72),(385,73),(405,90),(405,102),(385,88),(345,87),(312,98),(304,120),(302,216),(284,216)],5,.95),          # shadow of the headdress
                  ([(300,160),(318,164),(334,184),(326,203),(300,216),(292,190)],7,.8),([(388,150),(406,146),(406,203),(394,203),(396,180)],4,.9),       # cheek, far side
                  ([(352,122),(364,118),(368,140),(366,164),(358,160),(356,140)],4,.75),([(384,120),(388,140),(386,160),(381,160),(380,140)],2.5,.6),       # beside the nose
                  ([(316,124),(340,116),(362,124),(362,134),(314,134)],5,.6),([(364,184),(388,184),(384,192),(368,192)],2,.7),([(318,198),(404,198),(404,206),(318,206)],2.5,.75),([(286,200),(320,200),(320,236),(286,236)],4,.8)): dk=np.maximum(dk,poly(P,b)*q)
    for P,b,q in (([(368,112),(377,112),(382,150),(384,170),(376,172),(372,150)],3,.95),([(322,92),(350,88),(356,104),(330,110)],6,.7),([(316,158),(336,154),(352,160),(338,168),(320,166)],4.5,.8),([(330,182),(350,176),(362,184),(350,194),(334,194)],4,.55),([(388,158),(396,158),(396,166),(388,168)],3,.4)): lt=np.maximum(lt,poly(P,b)*q)
    dk*=s*k; lt*=s*k; g=nd.gaussian_filter(np.random.default_rng(2).normal(size=(1088,832)),(2.2,.8)); dk=dk*(1+.12*g/g.std())
    a=a*(1-(dk[...,None]*np.array((.50,.56,.60))).clip(0,.85)); m=(lt*.55).clip(0,.7)[...,None]; a=a*(1-m)+np.array((226,172,114.))*m; e=eyes()[...,None]; d=np.clip((np.abs(base-np.median(base[150:160,300:312].reshape(-1,3),0)).sum(2)-60)/40,0,1)[...,None]*e; return a*(1-d)+base*d
def result(v):
    if v=='A': return Image.open(W+'c_sarra_y0.png').convert('RGB')
    im=Image.open(W+f'd_sf_{v}.png').convert('RGB')
    if not V[v][2]: return im
    b=BOX; q=im.copy(); q.paste(Image.open(W+f'v_sf_{v}.png').convert('RGB').resize((b[2]-b[0],b[3]-b[1]),Image.LANCZOS),b[:2]); m=(nd.binary_dilation(skin()>.5,iterations=2)*(y<204)).astype(float); m=nd.gaussian_filter(m,1.5)*(1-.6*eyes()); m=m[...,None]; return Image.fromarray((np.asarray(im)*(1-m)+np.asarray(q)*m).clip(0,255).astype('uint8'))
if A[0]=='guide':
    for v,(k,mark,_) in V.items(): Image.fromarray(guide(k,mark).clip(0,255).astype('uint8')).save(W+f'd_sf_{v}.png')
elif A[0]=='paint':
    import people as P; run=P.painter()
    for v,(_,mark,w) in V.items():
        if w: run(np.asarray(Image.open(W+f'd_sf_{v}.png').convert('RGB').crop(BOX).resize((832,1088),Image.LANCZOS)),'gouache painting, 1990s Sierra adventure game VGA portrait, face of a noble grown katta woman, humanoid feline race, brown short fur, '+('pale cheeks and brows, darker stripes on the forehead, ' if mark else '')+'dramatic warm side light from the left, deep shadows under the headdress and cheekbones, modelled nose and cheeks, amber eyes with heavy black kohl, teal eye shadow, cream muzzle, striped yellow and green headdress, wooden pan pipes, visible brush strokes, painterly','flat shading, flat colours, human nose, human skin, cartoon, comic, vector art, 3d render, plastic, blurry, text, watermark, frame, border',{'x':w},.4,24,.35,W+f'tmp_sf_{v}_%s.png'); shutil.move(W+f'tmp_sf_{v}_x.png',W+f'v_sf_{v}.png')
elif A[0]=='page':
    import castcut as C, model3d as M; S=C.scale(); C.FINE['sarra']=(288,72,408,204); o=Image.new('RGB',(2350,1330),(150,140,120)); d=ImageDraw.Draw(o); T=lambda x,y,s: d.text((x,y),s,fill='white',font_size=24)
    md=M.Model(38); w=M.points(md,M.Moves(3801),0); r=M.draw(md,w,24,40,(-17,40,20,68)); r=Image.fromarray(r.clip(0,255).astype('uint8'),'RGBA'); r=r.crop(r.getbbox()); r=r.crop((0,0,r.width,int(r.height*.62))); r.thumbnail((450,560)); o.paste(r,(10,40),r); T(10,6,"QFG5's figure")
    p=Image.open(W+'port38.png').crop((10,0,70,52)).resize((440,460),Image.BICUBIC); o.paste(p,(10,500)); T(10,465,"QFG5's portrait"); names={'A':'A  now','B':'B  light shading','C':'C  medium','D':'D  strong','E':'E  medium, painted','F':'F  strong, painted','G':"G  QFG5's markings"}; src=C.source
    for j,v in enumerate('ABCDEFG'):
        result(v).save(W+'c_sarra_y.png'); i=C.picture('sarra',S)[0]; b=i.getbbox(); i=i.crop(b); g=i.resize((round(i.width*.56),round(i.height*.56)),Image.LANCZOS); o.paste(g,(120+j*315,1030),g); T(140+j*315,1295,v+('  at game size' if v=='A' else '')); i=i.crop((round(i.width*.14),0,round(i.width*.60),round(i.height*.265))); k=460/i.width; i=i.resize((460,round(i.height*k)),Image.LANCZOS); X,Y=((470+(j%4)*470,40+(j//4)*460)); o.paste(i,(X,Y),i); T(X,Y-34,names[v])
    shutil.copy(W+'c_sarra_y0.png',W+'c_sarra_y.png'); o.save(W+'sarra_faces.png')
elif A[0]=='use': result(A[1]).save(W+'c_sarra_y.png')
