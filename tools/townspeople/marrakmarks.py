"""Marrak's markings, tail and darker trousers as in QFG5, from c_marrak_y0.png (after kattatrim.py). guide -> d_marrak9_<v>.png (B gentle, short tail; C stronger, longer tail); paint -> v_marrak9_<v>.png; join <v> [-] -> c_marrak_<v>9.png; page -> marrak_marks.png; use <v> -> c_marrak_y.png"""
import os,shutil,sys; A=sys.argv[1:]; R='D:/development/qfg5-demake/'; W=R+'build/folk/'; sys.path[:0]=[R+'tools',W]; sys.argv=sys.argv[:1]
import numpy as np, scipy.ndimage as nd
from PIL import Image,ImageDraw
if not os.path.exists(W+'c_marrak_y0.png'): shutil.copy(W+'c_marrak_y.png',W+'c_marrak_y0.png')
G=nd.gaussian_filter; y,x=np.mgrid[0:1088,0:832].astype(float); BOX=(300,40,520,328); GR=np.array((108,132,96.))
def poly(P,b=.5): m=Image.new('L',(832*4,1088*4)); ImageDraw.Draw(m).polygon([(u*4,v*4) for u,v in P],fill=255); return G(np.asarray(m.resize((832,1088),Image.LANCZOS)).astype(float)/255,b)
def curve(P,n=120):
    from scipy.interpolate import CubicSpline
    P=np.array(P,float); t=np.r_[0,np.cumsum(np.hypot(*np.diff(P,axis=0).T))]; return CubicSpline(t,P)(np.linspace(0,t[-1],n))
def ribbon(P,w,b=.8):
    q=curve(P); d=np.gradient(q,axis=0); d/=np.hypot(*d.T)[:,None]; n=np.c_[-d[:,1],d[:,0]]; w=np.interp(np.linspace(0,1,120),np.linspace(0,1,len(w)),w)[:,None]; return poly(list(q+n*w)+list((q-n*w)[::-1]),b)
def base(): return np.asarray(Image.open(W+'c_marrak_y0.png').convert('RGB')).astype(float)
def trousers(a): r,g,b=[a[...,i] for i in range(3)]; m=(b>g*1.25)&(b>r*1.05)&(y>500)&(y<1000); l,n=nd.label(nd.binary_closing(m,iterations=2)); s=nd.sum(m,l,range(1,n+1)); return np.isin(l,1+np.nonzero(s>1500)[0])
if A[0]=='guide':
    import model3d as M, castcut as C; md=M.Model(37); w=M.points(md,M.Moves(C.USE['marrak'][2]),0); r=np.asarray(M.draw(md,w,26,10,(-30,0,30,40)))[...,:4].astype(float); m=(r[...,3]>200)&(r[...,2]>r[...,1]*1.6)&(r[...,2]>r[...,0]*1.1); goal=np.median(r[m][:,:3],0); s0=base(); t=trousers(s0); now=np.median(s0[t],0); print('trousers QFG5',goal.round(),'ours',now.round())
    for v,k in (('B',.62),('C',.95)):
        a=s0.copy(); fur=((a[...,0]>a[...,1]*1.08)&(a[...,1]>a[...,2]*1.12)&(y<232)); fur=G(fur.astype(float),1)
        tm=G(t.astype(float),.7)[...,None]; tgt=np.maximum(goal,(58,24,98)) if v=='C' else (np.maximum(goal,(58,24,98))+now)/2; l=a.mean(2)/now.mean(); a=a*(1-tm)+tgt*(l[...,None]**1.25)*tm
        def put(m,c,q,mul=True):
            m=(m*fur*q*k).clip(0,1)[...,None]; lum=(a.mean(2,keepdims=True)/150) if mul else 1; a[:]=a*(1-m)+np.array(c,float)*lum*m
        put(poly([(330,64),(352,82),(372,96),(352,116),(340,108),(332,84)],3),(196,88,56),.60); put(poly([(478,66),(490,60),(500,90),(484,112),(464,104),(456,98)],3),(190,84,54),.55)       # reddish ears
        put(poly([(392,86),(456,88),(452,104),(446,122),(441,108),(437,138),(431,116),(425,130),(420,110),(411,121),(405,104),(396,106)],1.6),(205,122,38),.85)          # patch on the forehead
        put(poly([(364,147),(380,137),(404,134),(420,139),(420,146),(402,142),(382,145)],1.6),(204,120,40),.9); put(poly([(448,140),(460,134),(474,137),(474,143),(460,141),(449,146)],1.4),(200,116,40),.85)
        for i,(p,q) in enumerate((((331,124),(357,129)),((329,139),(362,144)),((328,155),(360,158)),((328,171),(352,171)))): put(ribbon([p,((p[0]+q[0])/2,(p[1]+q[1])/2-2),q],[2.9,3.1,.4],.7),(112,62,34),.85,False)     # stripes at the temple
        put(poly([(404,200),(412,190),(432,184),(444,196),(446,214),(434,221),(412,220),(405,212)],3),(248,236,216),.75,False); put(poly([(452,206),(466,196),(472,206),(466,217),(452,216)],2.5),(226,206,180),.6,False); put(poly([(408,224),(452,223),(466,221),(456,232),(430,235),(414,232)],3),(240,226,202),.55,False)   # white muzzle, chin
        for u,h in ((416,202),(424,199),(420,209),(429,207),(436,202),(459,205),(465,203),(462,210)): put(np.exp(-((x-u)**2+(y-h)**2)/1.6),(84,56,46),.95,False)
        P,wd=([(292,632),(272,626),(252,615)],[7,6.2,2.2]) if v=='B' else ([(300,650),(272,676),(240,700),(212,692),(198,664),(202,640)],[8,8,7.6,7,6,2.5])       # the tail, behind leg and hand
        T=ribbon(P,wd,.7); d=nd.distance_transform_edt(T>.5); d=d/max(d.max(),1); ta=np.array((184,136,84.))*(.62+.5*d)[...,None]; g=np.random.default_rng(3); n=G(g.normal(size=x.shape),(1,2.4)); ta*=(1+.05*n/n.std())[...,None]
        if v=='C': ta*=(1-.30*(np.sin((x+y*.6)/4.6)>.55))[...,None]
        bg=np.abs(s0-GR).sum(2)<46; bg=G(nd.binary_opening(bg,iterations=1).astype(float),.8); T=(T*bg)[...,None]; a=a*(1-T)+ta*T
        Image.fromarray(a.clip(0,255).astype('uint8')).save(W+f'd_marrak9_{v}.png')
elif A[0]=='paint':
    import people as P; run=P.painter()
    for v,d in (('B',.30),('C',.32)):
        run(np.asarray(Image.open(W+f'd_marrak9_{v}.png').convert('RGB').crop(BOX).resize((832,1088),Image.LANCZOS)),'gouache painting, 1990s Sierra adventure game VGA portrait, noble face of a grown katta man, humanoid feline race, pale tan short fur, orange patch on the forehead, orange brows, short dark brown stripes at the temple, white muzzle with whisker spots, amber eyes, black nose, feather necklace, red waistcoat, warm side light from the left, visible brush strokes, painterly','house cat, tiger, human skin, whiskers, cartoon, comic, vector art, flat shading, 3d render, plastic, blurry, text, watermark, frame, border',{'x':(6,d)},.45,24,.4,W+f'tmp_m9{v}_%s.png'); shutil.move(W+f'tmp_m9{v}_x.png',W+f'v_marrak9_{v}.png')
elif A[0]=='join':
    v=A[1]; im=Image.open(W+f'd_marrak9_{v}.png').convert('RGB'); a=np.asarray(im).astype(float); b=BOX
    if '-' not in A[2:]: q=im.copy(); q.paste(Image.open(W+f'v_marrak9_{v}.png').convert('RGB').resize((b[2]-b[0],b[3]-b[1]),Image.LANCZOS),b[:2]); s=np.abs(base()-GR).sum(2)>60; m=G(nd.binary_erosion(s,iterations=2).astype(float),1.5)*poly([(312,46),(508,46),(508,226),(312,226)],3); a=a*(1-m[...,None])+np.asarray(q)*m[...,None]
    Image.fromarray(a.clip(0,255).astype('uint8')).save(W+f'c_marrak_{v}9.png')
elif A[0]=='page':
    import castcut as C, model3d as M; S=C.scale(); o=Image.new('RGB',(1900,1420),(150,140,120)); d=ImageDraw.Draw(o); keep=open(W+'c_marrak_y.png','rb').read(); md=M.Model(37); w=M.points(md,M.Moves(C.USE['marrak'][2]),0); r=Image.fromarray(np.asarray(M.draw(md,w,26,22,(-32,-1,34,67))).clip(0,255).astype('uint8'),'RGBA'); L=[("QFG5",r)]
    try:
        for v,n in (('y0','A  now'),('B9','B  gentle markings, short tail'),('C9','C  strong markings, longer tail')): shutil.copy(W+f'c_marrak_{v}.png',W+'c_marrak_y.png'); L.append((n,C.picture('marrak',S)[0]))
    finally: open(W+'c_marrak_y.png','wb').write(keep)
    for j,(n,i) in enumerate(L):
        i=i.crop(i.getbbox()); d.text((10+j*475,8),n,fill='white',font_size=24); f=i.resize((round(i.width*860/i.height),860),Image.LANCZOS); o.paste(f,(10+j*475,45),f); u=(.24,.62) if j==0 else (.20,.66); h=i.crop((int(i.width*u[0]),0,int(i.width*u[1]),int(i.height*.24))); h=h.resize((round(h.width*480/h.height),480),Image.LANCZOS); h=h.crop((0,0,min(h.width,465),480)); o.paste(h,(10+j*475,925),h)
    o.save(W+'marrak_marks.png')
elif A[0]=='use': shutil.copy(W+f'c_marrak_{A[1]}9.png',W+'c_marrak_y.png')
