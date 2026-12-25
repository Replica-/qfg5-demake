"""c_<name>_<way>.png -> cut out, as high as his model is beside the hero's, art/hero/10-<number>-<loop>-<cel>.png (and p). castcut.py sheet|save"""
import sys; R='E:/development/qfg5-demake/'; W=R+'build/folk/'; sys.path[:0]=[R+'tools',W]
import numpy as np
from PIL import Image,ImageDraw,ImageFilter
from scipy import ndimage as nd
K=8.4; M=3
#      name: way, model, animation it is measured in, number, loop
USE={'ferrari':('g',46,4600,46,0),'guard':('w',45,4521,45,0),'guard42':('w',42,4221,42,0),'guard44':('w',44,4421,44,0),'guard43':('w',43,4312,43,0),'marrak':('y',37,3701,37,0),'sarra':('y',38,3801,38,0),'arestes':('n',51,5100,51,0),'ann':('x',52,5204,52,0),'julanar':('z',54,5403,54,0),'facs':('n',50,5001,50,0),'banker':('n',57,5703,57,0),
 'gort':('n',32,3207,32,0),'minos':('d',33,3300,33,0),'fenris':('c',63,6300,63,0),'sibyl':('n',64,6400,64,0),'queen':('d',66,6600,66,0),'kokeeno':('sp',30,3000,30,0),'town':('n',72,7205,72,0)}
SAME={'guard':('guardturn',(28,108,99),(28,108,99)),'guard42':('guardturn',(30,112,104),(166,34,140)),'guard44':('guardside',(98,42,120),(168,30,36)),'guard43':('guardside',(44,70,150),(30,40,140))}  # picture of, waistcoat, the rest
def source(name,way):
    global CLOSE; CLOSE=0
    im=Image.open(W+f'c_{SAME[name][0] if name in SAME else name}_{way}.png').convert('RGB')
    if name=='ferrari':   # the dark line under his shoes
        q=np.asarray(im).copy(); f=(q.max(2)<52)&(np.arange(q.shape[0])[:,None]>1022); q[nd.binary_dilation(f,iterations=2)&(np.arange(q.shape[0])[:,None]>1022)]=(108,132,96); im=Image.fromarray(q)
    if name=='julanar':   # the folds of her sleeves had the ground's green; her body the colour of her face
        q=np.asarray(im).astype(float); h,w=q.shape[:2]; y,x=np.mgrid[:h,:w]; band=(y>300)&(y<592)&((x<332)|(x>488)); white=(q.min(2)>165)&band; near=nd.binary_closing(white,iterations=15)&band; f=near&~white&(q[...,1]>=q[...,0]-4); f=nd.gaussian_filter(f.astype(float),1.2)[...,None]; q=q*(1-f)+(np.array([186,192,190.])+(q.mean(2,keepdims=True)-120)*.35)*f
        s=(y>285)&(y<610)&(x>345)&(x<478)&(q[...,0]>q[...,1]*1.25)&(q[...,2]>q[...,1]*.7)&(q[...,0]>150); s=nd.gaussian_filter(nd.binary_opening(s,iterations=2).astype(float),1.5)[...,None]; q=q+np.array([8,20,18.])*s; im=Image.fromarray(q.clip(0,255).astype('uint8'))
    if name=='minos':   # the shadow beside his boots, and a red speck on one
        d=ImageDraw.Draw(im); g=im.getpixel((620,900)); d.polygon([(471,975),(545,975),(545,1060),(425,1060),(432,1034),(452,1026),(466,1008)],fill=g); d.rectangle((490,818,506,868),fill=g); d.polygon([(466,822),(491,818),(490,868),(466,868)],fill=(8,8,8))
    return dyed(im,*SAME[name][1:],SAME[name][0]=='guardside') if name in SAME else im
def dyed(im,vest,rest,side=False):   # everything teal anew; the waistcoat is what lies between hat and sash
    a=np.asarray(im).astype(float); r,g,b=a[...,0],a[...,1],a[...,2]; m=nd.gaussian_filter(((np.minimum(g,b)>r+14)&(b>g*.72)&(np.abs(a-np.array([108,132,96])).max(2)>26)|((np.arange(a.shape[0])[:,None]>955)&(g>r+5)&(a.max(2)<92))).astype(float),1.2)[...,None]; l=a.mean(2,keepdims=True); l=l/np.median(l[m[...,0]>.8])
    B=Image.new('L',im.size); ImageDraw.Draw(B).polygon([(584,600),(560,592),(560,425),(628,425),(628,1050),(562,1050),(578,850)] if side else [(474,512),(512,512),(516,670),(534,760),(528,890),(498,1000),(450,1060),(452,960),(462,860)],fill=255); m[np.asarray(B)>0]=0   # not the blade
    y=np.arange(a.shape[0])[:,None,None]; v=(y>VEST[0])&(y<VEST[1]); c=np.where(v,np.array(vest,float),np.array(rest,float))*np.clip(l,.25,2.2); return Image.fromarray((a*(1-m)+c*m).clip(0,255).astype('uint8'))
VEST=(200,560)
CLOSE=0
def cutout(im,shade=True):
    a=np.asarray(im.convert('RGB')).astype(float); h,w=a.shape[:2]; y,x=np.mgrid[:h,:w]; u,v=x/w-.5,y/h-.5
    A=np.stack([np.ones_like(u),u,v,u*u,v*v,u*v,u**4,v**4],-1); ok=np.minimum(np.minimum(x,w-1-x),np.minimum(y,h-1-y))<40
    for _ in range(3):
        c=np.linalg.lstsq(A[ok][::7],a[ok][::7],rcond=None)[0]; g=A@c; d=np.abs(a-g).max(2); ok=d<16
    s=a.sum(2,keepdims=True); gs=g.sum(2,keepdims=True); ch=np.abs(a/np.maximum(s,1)-g/gs).max(2)*330; q=(s/gs)[...,0]; d=np.where((q>.45)&(q<1.25)&shade,np.minimum(d,ch),d)  # its shadows and the glow round him are ground too
    d=nd.gaussian_filter(d,.8); lab,_=nd.label(d<17); edge=np.unique(np.r_[lab[0],lab[-1],lab[:,0],lab[:,-1]]); out=np.isin(lab,edge[edge>0])
    size=np.bincount(lab.ravel()); hole=(lab>0)&~out&(size[lab]>260)&(nd.uniform_filter(d,5)<11); out|=hole
    fig=nd.binary_opening(~out,iterations=2); l,n=nd.label(fig); s=np.bincount(l.ravel()); s[0]=0; fig=(l>0)&(s[l]>s.max()*.02)
    if CLOSE: fig|=nd.binary_closing(np.pad(fig,40),iterations=CLOSE)[40:-40,40:-40]&(a.min(2)>118)     # white sleeves on a light ground
    fig=nd.binary_erosion(fig,iterations=1); al=nd.gaussian_filter(fig.astype(float),1.1)
    i=nd.distance_transform_edt(~nd.binary_erosion(fig,iterations=3),return_distances=False,return_indices=True); rim=~nd.binary_erosion(fig,iterations=3); a[rim]=a[i[0],i[1]][rim]  # no green on the rim
    return Image.fromarray(np.dstack([a,al*255]).clip(0,255).astype('uint8'))
HEAD={'facs':.45,'banker':.42,'ferrari':.24,'gort':.2,'guardturn':.24,'guardside':.24,'marrak':.23,'sarra':.23,'ann':.27,'julanar':.3,'minos':.2,'kokeeno':.24,'town':.2,'arestes':.19,'sibyl':.24,'queen':.3,'fenris':.45}   # how far down the head goes
EYES={'guardturn':.7,'guardside':.7,'julanar':.68,'facs':.65,'fenris':.7,'town':.62,'sarra':.6,'marrak':.6,'gort':.6}   # small heads keep more, or the eyes go
FINE={'marrak':(300,232,494,364),'sarra':(262,44,416,198)}   # places on the painting
def plain(q,name):   # as plain as the hero: his detail (head 6 to 7, body 5.5), and no harder light on the face than his
    import people as P; n=SAME[name][0] if name in SAME else name; a=np.asarray(q.convert('RGBA')).astype(float); al=a[...,3]; on=al>250
    i=nd.distance_transform_edt(~on,return_distances=False,return_indices=True); c=a[...,:3][i[0],i[1]]; h=np.arange(a.shape[0])/a.shape[0]; e=HEAD[n]; w=np.clip((e+.015-h)/.03,0,1)[:,None,None]*np.ones(al.shape+(1,)); inner=nd.binary_erosion(on,iterations=5); out=np.zeros_like(c); keep=P.DETAIL,P.LEAST
    for part,want in ((w,6.3),(1-w,5.)):
        m=inner&(part[...,0]>.5); P.DETAIL,P.LEAST=want,(EYES.get(n,.5) if part is w else .3); d=P.calm(c,m,K)
        if part is w:
            l=d.mean(2); base=nd.gaussian_filter(l*on,22)/np.maximum(nd.gaussian_filter(on*1.,22),.02); s=l[m].std(); k=1 if n in('ann','facs','julanar','sibyl') else min(1,max(.75,48/s)); print(name,'face contrast %.0f x %.2f'%(s,k)); new=base+(l-base)*k; new=np.median(l[m])+(new-np.median(l[m]))*(.5+.5*k); d=d*(np.clip(new,4,250)/np.maximum(l,4))[...,None]
        out+=part*d
    P.DETAIL,P.LEAST=keep; return Image.fromarray(np.dstack([out,al]).clip(0,255).astype('uint8'))
def height(model,anim):
    import model3d as MD; p=np.concatenate(MD.points(MD.Model(model),MD.Moves(anim),0)); return p[:,2].max()-p[:,2].min()
def picture(name,scale):
    way,model,anim,_,_=USE[name]; q=cutout(source(name,way),name not in ('facs','gort'));  # his robe is as grey as a shadow
    b=q.getbbox()
    mid={'ann':417,'marrak':b[0]+.4185*(b[2]-b[0]),'sarra':373.3}   # where the game's own point is, if not in the middle
    if name in mid: c=round(mid[name]); r=max(c-b[0],b[2]-c); b=(c-r,b[1],c+r,b[3])
    q=q.crop(b); H=max(20,round(height(model,anim)*scale)); hh=round(H*K*1.2); ww=round(q.width*hh/q.height); wide=int(np.ceil(ww/K)); sharp=q.convert('RGBa').resize((ww,hh),Image.LANCZOS).convert('RGBA'); q=plain(sharp,name)
    if name in FINE:                                              # small things that must not be softened away: feathers, painted eyes
        u=np.zeros((hh,ww)); f=FINE[name]; kx,ky=ww/(b[2]-b[0]),hh/(b[3]-b[1]); u[round((f[1]-b[1])*ky):round((f[3]-b[1])*ky),round((f[0]-b[0])*kx):round((f[2]-b[0])*kx)]=.85; u=nd.gaussian_filter(u,3)[...,None]; A1,A2=np.asarray(q).astype(float),np.asarray(sharp).astype(float); A1[...,:3]=A1[...,:3]*(1-u)+A2[...,:3]*u; q=Image.fromarray(A1.clip(0,255).astype('uint8'))
    q=q.convert('RGBa')
    o=Image.new('RGBa',(round((wide+2*M)*K),round((H+2*M)*K*1.2))); o.paste(q,((o.width-ww)//2,round(M*K*1.2))); return o.convert('RGBA'),wide,H
def scale():
    import people as P; return P.cel((3,5,2,0)).height/height(10,1000)
if __name__=='__main__':
    N=sys.argv[2:] or list(USE); S=scale(); print('sprite pixels to a unit',S); o=Image.new('RGB',(7*270,3*660),(150,140,120)); hero=Image.open(R+'art/hero/3-5-2-0.png')
    for j,n in enumerate(['hero']+N):
        if n=='hero': im=hero
        else:
            im,w,h=picture(n,S); print(n,w,h)
            if sys.argv[1]=='save':
                _,_,_,num,l=USE[n]; f=R+'art/hero/10-%d-%d-0'%(num,l); im.save(f+'.png'); im.convert('RGBa').resize((w+2*M,h+2*M),Image.BOX).convert('RGBA').save(f+'p.png')
        x,y=j%7*270,j//7*660; o.paste(im,(x+135-im.width//2,y+650-im.height),im); ImageDraw.Draw(o).text((x+4,y+4),n,fill='black')
    o.save(W+'look.png')
