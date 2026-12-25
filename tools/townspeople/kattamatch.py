"""After kattaarms.py join: slimmer arms, and the fur in the colours of QFG5's own figures. c_<name>_x.png -> c_<name>_z.png"""
import sys; R='E:/development/qfg5-demake/'; W=R+'build/folk/'; sys.path[:0]=[R+'tools']
import numpy as np, scipy.ndimage as nd, model3d as M3
from PIL import Image,ImageDraw
G=np.array((108,132,96.)); y,x=np.mgrid[0:1088,0:832].astype(float)
def poly(P,b=0): m=Image.new('L',(832,1088)); ImageDraw.Draw(m).polygon([tuple(p) for p in P],fill=255); m=np.asarray(m).astype(float)/255; return nd.gaussian_filter(m,b) if b else m
def slim(a,area,axis,scale,gap=False):
    """The arm inside area drawn in towards its axis; scale = its width there in pixels, as measured on QFG5's figure (armwidth.py)."""
    r,g,b=[a[...,i] for i in range(3)]; ground=np.abs(a-G).sum(2)<50; red=(r>g*2.7)&(r>70); purple=(b>g*1.35)&(b>r*.95); teal=(g>r*1.5); fruit=nd.binary_closing((g>r*.69)&(r>105)&(b<g*.8)&(y>535)&(x>505),iterations=2)
    fruit=nd.binary_opening(fruit,iterations=3); l,n=nd.label(fruit); fruit=l==(1+np.argmax([(l==i+1).sum() for i in range(n)])) if n else fruit; fruit|=(poly([(508,536),(529,534),(541,556),(543,580),(512,584)])>.5)&~ground
    m=(poly(area)>.5)&~ground&~red&~purple&~teal&~fruit; m=nd.binary_opening(nd.binary_fill_holes(nd.binary_closing(m,iterations=3)),iterations=2); l,n=nd.label(m); m=l==(1+np.argmax([(l==i+1).sum() for i in range(n)]))
    big=nd.binary_dilation(m,iterations=3)&(poly(area,0)>.5); ix=nd.distance_transform_edt(big,return_distances=False,return_indices=True); back=a[ix[0],ix[1]]; far=nd.distance_transform_edt(big)>3
    if gap: back[far]=G                                            # between arm and body one sees the ground
    big&=~fruit; back=np.where(big[...,None],nd.gaussian_filter(back,(1.5,1.5,0)),back)
    P=np.array(axis,float); t=np.r_[0,np.cumsum(np.hypot(*np.diff(P,axis=0).T))]; u=np.linspace(0,t[-1],400); f=lambda k: nd.gaussian_filter1d(np.interp(u,t,k),16,mode='nearest'); X,Y=f(P[:,0]),f(P[:,1]); want=nd.gaussian_filter1d(np.interp(u,t,scale),7,mode='nearest'); dx,dy=np.gradient(X),np.gradient(Y); h=np.hypot(dx,dy); k=np.arange(-62,63)[:,None]
    on=m[(Y+k*dx/h).round().astype(int).clip(0,1087),(X-k*dy/h).round().astype(int).clip(0,831)]; W0=nd.gaussian_filter1d(nd.median_filter(on.sum(0).astype(float),15,mode='nearest'),7,mode='nearest'); S=(want/np.maximum(W0,8)).clip(.45,1.12); print('width was',[int(np.interp(q,u,W0)) for q in t],'now',[int(np.interp(q,u,W0*S)) for q in t])
    yy,xx=np.where(poly(area,6)>.02); i=np.argmin((xx[:,None]-X)**2+(yy[:,None]-Y)**2,1); sx=X[i]+(xx-X[i])/S[i]; sy=Y[i]+(yy-Y[i])/S[i]
    hold=nd.distance_transform_edt(~m,return_distances=False,return_indices=True); lay=a[hold[0],hold[1]]; soft=nd.gaussian_filter(m.astype(float),.7); k=nd.map_coordinates(soft,(sy,sx),order=1)[:,None]; c=np.stack([nd.map_coordinates(lay[...,j],(sy,sx),order=1) for j in range(3)],1)
    o=back.copy(); o[yy,xx]=back[yy,xx]*(1-k)+c*k; o[fruit]=a[fruit]; return o
def original(m,anim,turn,want):
    md=M3.Model(m); w=M3.points(md,M3.Moves(anim),0); q=[M3.draw(md,w,turn,14,(-32,-6,34,70),mark=p[0]) for p in md.parts if p[0] in want]; px=[]
    for r in q:
        pic,mk=(r[0],r[1]) if isinstance(r,tuple) else (r,None); px.append(pic[mk>.9][:,:3])
    p=np.concatenate(px); r,g,b=p.T.astype(float); return p[(r>g*1.05)&(g>b*1.05)&(g>r*.5)&(r>70)].astype(float)
for n in sys.argv[1:] or ('marrak','sarra'):
    a=np.asarray(Image.open(W+f'c_{n}_x.png').convert('RGB')).astype(float)
    if n=='marrak':
        a=slim(a,[(290,246),(262,240),(225,290),(190,470),(190,665),(262,665),(258,580),(270,540),(282,490),(284,466),(294,410),(300,340),(297,290)],[(282,262),(274,318),(266,350),(257,402),(247,440),(241,474),(234,520),(228,562),(226,585),(226,650)],[56,72,66,57,65,68,58,45,46,44],True)
        a=slim(a,[(532,246),(560,250),(590,320),(610,460),(610,660),(560,640),(545,610),(540,560),(530,545),(510,520),(507,455),(528,452),(530,440),(530,340)],[(540,262),(548,315),(549,350),(553,402),(557,435),(560,462),(565,500),(567,535),(565,560),(562,620)],[36,50,47,51,63,68,58,45,46,46],True)
        want=('armL','armR','4armL','4armR','handL','handR','foot'); fig=(37,3701,26); zones=[poly([(290,20),(520,20),(520,225),(470,250),(420,268),(360,258),(315,236)]),poly([(200,240),(300,240),(300,470),(262,665),(190,665)]),poly([(528,240),(600,240),(615,650),(540,650),(518,470)]),poly([(340,232),(470,232),(470,424),(376,424)]),(y>930).astype(float)]
    else:
        a=slim(a,[(150,346),(222,350),(262,336),(290,318),(302,300),(326,290),(326,350),(300,356),(240,425),(150,430)],[(190,352),(194,382),(222,376),(262,350),(296,324),(326,306)],[52,56,48,43,38,54]); a=slim(a,[(420,300),(440,300),(478,346),(530,316),(575,380),(560,425),(480,418),(428,374),(414,350)],[(522,335),(526,374),(496,374),(462,354),(432,328),(416,318)],[52,56,48,43,38,50])
        want=[q[0] for q in M3.Model(38).parts if any(k in q[0].lower() for k in ('arm','hand'))]; fig=(38,3801,24); zones=[poly([(260,20),(430,20),(410,100),(410,204),(268,204),(270,100)]),poly([(150,340),(330,280),(362,290),(355,345),(240,430),(150,430)]),poly([(396,300),(440,300),(530,310),(575,380),(560,425),(400,360)]),poly([(300,515),(380,510),(380,605),(300,605)]),poly([(215,760),(300,770),(300,850),(215,850)])]
    if n=='marrak': k=np.maximum(poly([(279,482),(289,482),(291,524),(279,524)]),poly([(590,536),(625,536),(625,592),(603,592),(592,575)]))*(a[...,0]>a[...,1]*1.05)*(a[...,1]<a[...,0]*.80); a=a*(1-k[...,None])+G*k[...,None]
    p=original(*fig,want); r,g,b=[a[...,i] for i in range(3)]; ground=np.abs(a-G).sum(2)<45
    s=(r>g*1.16)&(g>b*1.12)&(g>r*.46)&(g<r*.79)&(g<b*2.6)&(r>58)&~ground; z=np.maximum.reduce(zones); s=s&(z>.5)
    if n=='marrak': s|=(np.maximum(zones[1],zones[2])>.5)&(r>g*1.1)&(g>r*.40)&(g>b*1.12)&(r>np.where((y>322)&(y<354),118,84))&(g<r*.72)&~ground; s|=(zones[3]>.5)&(y<416)&(r>g*1.1)&(g>r*.40)&(g>b*1.12)&(r>84)&(g<r*.72)
    if n=='sarra': s&=~((x>318)&(x<410)&(y>202)&(y<272))&~((y>500)&(r<105))&~((y<215)&(g>b*2.0))
    s=nd.gaussian_filter(nd.binary_closing(s,iterations=1).astype(float),.8)[...,None]; o=a[s[...,0]>.9]; L=lambda q: q.mean(-1); lo,ls=L(o).mean(),L(o).std(); po,ps=L(p).mean(),L(p).std()
    print(n,want,'ours',o.mean(0).round(),'QFG5',p.mean(0).round(),'light',lo.round(1),ls.round(1),po.round(1),ps.round(1))
    aim=po if po<165 else 165; q=np.quantile(L(p),(.04,.25,.5,.75,.96)); C=[p[np.abs(L(p)-v)<6].mean(0) for v in q]; l=(L(a)-lo)*min(1.15,ps/ls)+aim; new=np.stack([np.interp(l,q+aim-po,[c[k]*(1+(aim-po)/po) for c in C]) for k in range(3)],2); over=np.clip(l-(q[-1]+aim-po),0,40)[...,None]*.7-np.clip((q[0]+aim-po)-l,0,90)[...,None]*1.
    hue=.14 if n=='marrak' else .2                                   # a little of the painting's own variety of colour
    a=a*(1-s)+((new+over)*(1-hue)+hue*a*(l/np.maximum(L(a),1))[...,None])*s
    if n=='sarra':
        m=poly([(234+u*.556,19+v*.556) for u,v in [(158,325),(182,298),(222,284),(240,300),(262,310),(280,298),(298,288),(305,320),(300,352),(255,366),(210,356),(172,345)]],2.2)*np.clip((a.mean(2)-52)/28,0,1)*((y<203)|(x<318)); m=m[...,None]; l=a.mean(2); a=a*(1-m*.9)+np.stack([np.interp(l,(50,110,150,200),v) for v in ((110,206,234,248),(82,184,214,232),(58,142,172,196))],2)*m*.9
        for u,rx in ((338,13),(395,11)):                              # her dark rimmed eyes
            v=140; d=((x-u)/(rx+7))**2+((y-v)/11.5)**2; e=((x-u)/rx)**2+((y-v)/6.2)**2; k=(np.clip((1-d)*1.8,0,1)*np.clip((e-.8)*3,0,1)*.78)[...,None]; a=a*(1-k)+np.array((34,20,16.))*k
    Image.fromarray(a.clip(0,255).astype('uint8')).save(W+f'c_{n}_z.png')
