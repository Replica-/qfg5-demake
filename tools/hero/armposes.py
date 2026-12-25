"""The hero fighting with a spear, a trident or an axe, and thrusting while he swims: the painted poses with the bare hand
(QFG3's dagger ones, dagger taken out) with a weapon of weapons.py put into the hand.
Writes art/hero/<6 spear, 7 trident, 8 axe, 9 staff>-0-0-<pose>.png, each again as ...p.png in the sprite's own pixels, and
5-<tilt>-<1 spear, 2 trident, 3 dagger>-<n>.png. The poses are in the order of POSES, as in src/battle.cpp."""
import sys,math; sys.path[:0]=['build/hero']; import numpy as np, src; from PIL import Image,ImageDraw,ImageFilter; from scipy import ndimage as nd
M=3; W,H=240,140; E=147; K=5      # E: room for the weapon at both ends of the swimmer, 32 of his pixels; the picture in the sprite's pixels (his own is centred at its bottom); 5 x 6 of ours to one of them
G='build/hero/g/'
# erased: polygons round the dagger; hands (boxes): the one with the weapon, the other; spear and axe: (where held, degrees up, share of the length behind the hand, sleeve in front)
B=lambda a,b,c,d:[(a,b),(c,b),(c,d),(a,d)]
POSES={
'24-0-0':([B(-4,-4,11,17.2)],[(3,14,12,26),(69,29,82,41)],(7,20.5,-14,.15,0),(7,20.5,104)),
'24-1-0':([[(-2,-4),(14,-4),(20.5,8),(18.5,12),(9,17),(-2,8)]],[(12,12,22,24),(54,28,66,39)],(17,18.5,-22,.2,0),(17,17,128)),
'24-1-1':([[(28,-4),(39,-4),(52.5,10),(43,16.7),(37,13)],B(48.5,21,55,27)],[(41,13,52,25)],(46.5,20,-8,.3,1),(46.5,19.5,118)),
'24-1-2':([B(69,-4,83,15.8)],[(69,14,81,27)],(75,20,0,.42,1),(75,20,86)),
'24-1-3':([[(84.3,17),(100,3),(100,15),(85.5,23)]],[(75,13,87,27)],(80,20.5,-3,.42,1),(80,20.5,40)),
'24-1-4':([[(74,12.3),(83,-3),(91,-3),(91,9),(79,15.5)]],[(69,11,80,23)],(74.5,17,2,.42,1),(74.5,17,46)),
'24-1-6':([[(37.5,31.5),(46,32.8),(60,28),(60,35),(41,40),(37.5,38)]],[(28,28,39,39)],(33,34,4,.42,0),(33,34,3)),
'24-2-0':([B(8,-2,19,21.6)],[(9,20,19,32),(59,25,70,36)],(14.5,26,-5.5,.15,0),(14.5,25,94)),
'24-2-1':([[(16,9),(23,-4),(33,-4),(24.5,12),(20.5,14.2),(12,12),(12,9)]],[(11,11,21,21),(62,26,74,37)],(16.5,15.5,-19,.12,0),(16.5,15.5,78)),
'24-2-4':([B(66,15,82,27),B(57,12,65.5,17.4),B(58,25.4,66,30)],[(57,16,67,27)],(62,21.5,6,.38,1),(62,21.5,4)),
'27-0-0':([[(8,-4),(22,-4),(24,14),(24,18.4),(19.5,18.2),(10,18.4)]],[(12,16,21,28),(58,24,70,35)],(17,21.5,-11,.15,0),(17,21.5,96)),
'27-0-1':([[(45,22),(52,7),(63,7),(63,28),(56.5,26.3),(47.5,23.8)]],[(45,23,57,34)],(51,28,10,.38,1),(51,28,62)),
'27-0-2':([[(56,4),(72,4),(72,19.6),(60,21),(56,20)],B(62,26.5,68,31)],[(57,19,70,29)],(63.5,23.5,16,.38,1),(63.5,23.5,92)),
'27-1-0':([[(-4,-4),(21,-4),(21,5.5),(15,11),(-4,8)],B(22.6,7,29,15)],[(13,5,23,18),(86,27,98,38)],(19,12.5,-18,.15,0),(19,12,146)),
'27-1-1':([B(10,-4,27,18.2)],[(12,17,22,28),(46,49,57,59)],(17,22,-30,.2,0),(17,21,90)),
'27-1-2':([[(33,-4),(43,-4),(50,11),(49.5,14.5),(42,17.9),(36,20)]],[(39,16,51,29),(24,60,35,70)],(44.5,21.5,73,.6,0),(44.5,21,100))}
def weapon(k,length,fat=1.45,flip=False):
    a=Image.open(G+f'arm_{"spear" if k=="staff" else k}.png')
    if k=='staff': a=a.crop((0,0,1139,a.height))      # the spear without its head, up to the gold ring
    al=np.asarray(a)[...,3]; xs=np.nonzero(al.max(0)>128)[0]; x0,x1=xs[0],xs[-1]; a=a.crop((x0,0,x1+1,a.height)); s=length*K/a.width
    if flip: a=a.transpose(Image.FLIP_TOP_BOTTOM)
    b=np.asarray(a).astype(float); b[...,:3]*=b[...,3:]/255; ch=[Image.fromarray(b[...,i].astype('float32')).resize((round(a.width*s),round(a.height*s*fat)),Image.LANCZOS) for i in range(4)]
    return np.stack([np.asarray(c) for c in ch],-1).clip(0,255)      # colours multiplied by alpha
def put(w,x,y,deg,back,size):
    """w turned by deg (up) with the point `back` along it at x, y of a picture of that size (our pixels)."""
    t=math.radians(deg); c,s=math.cos(t),math.sin(t); yy,xx=np.mgrid[0:size[1],0:size[0]].astype(float); dx,dy=xx-x,yy-y
    u=dx*c-dy*s+back*w.shape[1]; v=dx*s+dy*c+w.shape[0]/2
    return np.stack([nd.map_coordinates(w[...,i],[v,u],order=1,cval=0) for i in range(4)],-1)
def over(a,b): return b+a*(1-b[...,3:]/255)      # b on a
def pre(im): a=np.asarray(im.convert('RGBA')).astype(float); a[...,:3]*=a[...,3:]/255; return a
def save(a,f):
    a=a.clip(0,255); c=a[...,:3]*255/np.maximum(a[...,3:],1); Image.fromarray(np.dstack([c.clip(0,255),a[...,3]]).astype('uint8')).save(f,optimize=True)
def soft(m,s): return nd.gaussian_filter(m.astype(float),s)
def front(body,hands,sleeve,s,fine):
    """What of him lies in front of the weapon: the hands, and the sleeve of the arm that holds it out."""
    c=body[...,:3]*255/np.maximum(body[...,3:],1); r,g,b=c[...,0],c[...,1],c[...,2]; on=body[...,3]>90; m=np.zeros(on.shape,bool)
    skin=on&(r>128)&(g>r*.5)&(b>r*.3)&(r-b>18)&~((r<168)&(b<r*.52)&(g<r*.68)); white=on&(c.min(2)>105)&(c.max(2)-c.min(2)<48)
    for x0,y0,x1,y1 in hands: m[int((y0+M)*s[1]):int((y1+M)*s[1]),int((x0+M)*s[0]):int((x1+M)*s[0])]=1
    m&=skin
    if fine: m=nd.binary_closing(nd.binary_opening(m,iterations=1),iterations=6)&on
    if sleeve: x0,y0,x1,y1=hands[0]; z=np.zeros(m.shape,bool); z[:,int((x0-34+M)*s[0]):int((x1+M)*s[0])]=1; z=white&z; m|=nd.binary_closing(nd.binary_opening(z,iterations=2),iterations=3)&on if fine else z
    return soft(m,.8) if fine else m.astype(float)
def pose(i,key,kind,w,px):
    erase,hands,sp,ax=POSES[key]; o=src.cel(3,*map(int,key.split('-'))); s=(1,1) if px else (K,K*1.2)
    if px: b=np.zeros((o.height+2*M,o.width+2*M,4)); b[M:-M,M:-M]=pre(o)
    else: b=pre(Image.open(f'art/hero/3-{key}.png').resize(((o.width+2*M)*K,int((o.height+2*M)*K*1.2)),Image.LANCZOS))
    q=Image.new('L',(b.shape[1]*4,b.shape[0]*4)); d=ImageDraw.Draw(q)
    for p in erase: d.polygon([((x+M)*s[0]*4,(y+M)*s[1]*4) for x,y in p],fill=255)
    e=np.asarray(q.resize((b.shape[1],b.shape[0]),Image.BOX)).astype(float)/255; b=b*(1-(e>.5 if px else e)[...,None]); 
    c=b[...,:3]*255/np.maximum(b[...,3:],1); blue=(b[...,3]>0)&(c[...,2]>c[...,0]+26)&(c[...,2]>95); z=np.zeros(blue.shape,bool)
    x0,y0,x1,y1=hands[0]; z[max(0,int((y0-6+M)*s[1])):int((y1+4+M)*s[1]),max(0,int((x0-6+M)*s[0])):int((x1+6+M)*s[0])]=1; b=b*(1-(blue&z if px else soft(nd.binary_dilation(blue&z,iterations=2),.8))[...,None])
    L,n=nd.label(b[...,3]>60,np.ones((3,3))); sz=nd.sum(L>0,L,range(1,n+1)); b[(L>0)&(L!=1+int(np.argmax(sz)))]=0      # crumbs of the dagger
    A=np.zeros((int((H+2*M)*s[1]),int((W+2*M)*s[0]),4)); X=int((W//2-o.width//2)*s[0]); Y=A.shape[0]-b.shape[0]; A[Y:,X:X+b.shape[1]]=b
    x,y,deg,back,sl=sp if kind!='axe' else (*ax,.2,0); f=np.zeros(A.shape[:2]); f[Y:,X:X+b.shape[1]]=front(b,hands[:1] if kind=='axe' else hands,sl,s,not px)
    big=put(w,(x+M+W//2-o.width//2)*K,(y+M+H-o.height)*K*1.2,deg,back,((W+2*M)*K,int((H+2*M)*K*1.2)))
    if px: z=[np.asarray(Image.fromarray(big[...,j].astype('float32')).resize((A.shape[1],A.shape[0]),Image.BOX)) for j in range(4)]; z=np.stack(z,-1); t=z[...,3:]; z=np.where(t>105,np.concatenate([(z[...,:3]*255/np.maximum(t,1)/24).round()*24,np.full(t.shape,255)],-1),0); big=z.clip(0,255)
    out=over(A,big*(1-f[...,None])); save(out,f'art/hero/{dict(spear=6,trident=7,axe=8,staff=9)[kind]}-0-0-{i}{"p" if px else ""}.png')
def swim():
    """The stroke's own pictures: arms drawn back, going forward, stretched out; lying head to the right, 5 of our pixels to one."""
    show=Image.new('RGB',(1230,3*330),(70,110,150))
    for r,(k,L,back,fat) in enumerate((('spear',70,.42,1.6),('trident',70,.42,1.6),('dagger',22,.2,1.3))):
        w=weapon(k,L,fat)
        for n,(src_,x,y,deg) in enumerate(((10,286,175,1),(11,346,153,3),(0,331,148,5))):
            for tilt in (0,25):
                a=pre(Image.open(f'art/hero/5-{tilt}-0-{src_}.png').rotate(-90,expand=True)); big=np.zeros((a.shape[0],a.shape[1]+2*E,4)); big[:,E:E+a.shape[1]]=a
                c=a[...,:3]; m=np.zeros(a.shape[:2],bool); m[max(0,y-22):y+24,x-22:x+24]=1; m&=(a[...,3]>90)&(c[...,0]>128)&(c[...,1]>c[...,0]*.5)&(c[...,0]-c[...,2]>18); f=np.zeros(big.shape[:2]); f[:,E:E+a.shape[1]]=soft(nd.binary_closing(m,iterations=4)&(a[...,3]>90),.8)
                g=put(w,x+E,y,deg,back,(big.shape[1],big.shape[0])); o=over(big,g*(1-f[...,None]))
                if not tilt: q=Image.fromarray(o.clip(0,255).astype('uint8')); show.paste(q.convert('RGB').resize((410,round(410*q.height/q.width))),(n*410,r*330),q.getchannel('A').resize((410,round(410*q.height/q.width))))
                save(np.rot90(o),f'art/hero/5-{tilt}-{r+1}-{n}.png')
    show.save('build/hero/swimarm.png')
if __name__=='__main__':
    want=sys.argv[1:] or ['spear','trident','axe','staff','swim']
    for kind in want:
        if kind=='swim': swim(); continue
        w=weapon(kind,62 if kind=='axe' else 108 if kind=='staff' else 122,1.25 if kind=='axe' else 1.45,kind=='axe')
        for i,k in enumerate(POSES): pose(i,k,kind,w,0); pose(i,k,kind,w,1)
        S=Image.new('RGB',(4*480,4*292*1),(74,86,104)); d=ImageDraw.Draw(S)
        for i,k in enumerate(POSES):
            a=Image.open(f'art/hero/{dict(spear=6,trident=7,axe=8,staff=9)[kind]}-0-0-{i}.png').resize((480,340),Image.LANCZOS).crop((0,48,480,340)); S.paste(a,(i%4*480,i//4*292),a); d.text((i%4*480+4,i//4*292+4),f'{i}: {k}',fill='yellow')
        S.save(f'build/hero/show_{kind}.png')
