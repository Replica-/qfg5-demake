"""The battle's panels with Greek pillars: every piece the battle draws -> art/hero/3-<view>-<loop>-<cel>.png (3 sprite pixels of empty margin).
Needs clean_2.png (approved painting), box.png (the same box emptied by klein), panel_*.png (QFG3's own pieces). Icons, sword and orb are QFG3's own pixels."""
import sys; sys.path.insert(0,'E:/development/qfg5-demake/build/pillars')
import numpy as np, os
from PIL import Image,ImageDraw,ImageFilter
from collections import Counter
import mock
from scipy import ndimage as nd
R='E:/development/qfg5-demake/'; KX,KY=16,19.2; W,H=83,64      # twice the painting: the icons stay sharp
OUT=R+'art/hero/'
NICHE=((32.4,4.4),(50.8,4.4),(58.6,13.4),(58.6,50.8),(51.4,59.4),(31.4,59.4),(24.9,50.8),(24.9,13.4))
full=mock.Image.open(R+'build/pillars/clean_2.png').convert('RGB')
old=full.crop((800,160,1464,774)).resize((W*KX,round(H*KY)),Image.LANCZOS)
new=Image.open(R+'build/pillars/box.png').convert('RGB').resize((1536,1024)).crop((271,52,1265,973)).resize(old.size,Image.LANCZOS)
S=lambda x,y: (round(x*KX),round(y*KY))
# no temple in the middle (the user): the painted wall between its columns is spread over the whole niche, inside the frame's own shadow
wall=new.crop((*S(37.6,24),*S(48.6,54))).resize((S(35,1)[0],S(1,56)[1]),Image.LANCZOS); q=Image.new('RGB',new.size); q.paste(wall,S(24,4))
o=Image.new('L',new.size); ImageDraw.Draw(o).polygon([S(x,y) for x,y in NICHE],fill=255); new=Image.composite(q,new,o.filter(ImageFilter.GaussianBlur(7)))
# corners: plain gold where the painter's warriors were
a=np.asarray(old).astype(float); n=np.asarray(new).astype(float)
yy,xx=np.mgrid[0:a.shape[0],0:a.shape[1]]; cx,cy=xx/KX,yy/KY
tri=np.zeros(a.shape[:2],bool)
for v,x,y in ((1,0,0),(2,52,0),(3,0,36),(4,54,36)):
    A=np.asarray(Image.open(R+f'build/panel_550-{v}-0.png'))[...,3]>0; A=nd.binary_erosion(np.pad(A,1),iterations=2)[1:-1,1:-1]
    m=np.asarray(Image.fromarray(A).resize(S(*A.shape[::-1]),0)); X,Y=S(x,y); h,w=m.shape; h=min(h,tri.shape[0]-Y); w=min(w,tri.shape[1]-X); tri[Y:Y+h,X:X+w]|=m[:h,:w]
red=nd.binary_dilation((a[...,0]-a[...,1]>45)&(a[...,1]<125)&tri,iterations=30)
gold=np.median(a[tri&~red],0); fig=tri
# the old gold, with the grain and some of the clouds of the new
low=np.dstack([nd.gaussian_filter(n[...,i],14) for i in range(3)]); b=gold+(low-np.median(low[tri],0))*.35; grain=n-low; m=nd.gaussian_filter(fig.astype(float),7)[...,None]
a=a*(1-m)+(b+grain)*m
# niche
o=Image.new('L',old.size); ImageDraw.Draw(o).polygon([S(23+p,2+q) for p,q in ((9,2),(28,2),(35,11),(35,49),(28,58),(9,58),(2,49),(2,11))],fill=255)
m=np.asarray(o.filter(ImageFilter.GaussianBlur(5)))[...,None]/255.; a=a*(1-m)+n*m
# the step's ends lay across the frame below: the frame's upper corners, turned over
o=Image.new('L',old.size); ImageDraw.Draw(o).polygon([S(x,y) for x,y in ((23,51),(60.4,51),(60.4,51.6),(52.4,62),(30.4,62),(23,51.6))],fill=255)
m=np.asarray(o.filter(ImageFilter.GaussianBlur(4)))[...,None]/255.; flip=np.zeros_like(a); T=round(64.1*KY); ys=np.arange(a.shape[0]); ok=(T-ys>=0)&(T-ys<a.shape[0]); flip[ok]=a[(T-ys)[ok]]; a=a*(1-m)+flip*m
a[(a[...,2]-a[...,0])>6]*=0; a[a.sum(2)==0]=(150,140,122); box=Image.fromarray(a.clip(0,255).astype(np.uint8))

def save(im,mask,v,l,c):          # im: the piece without margin; mask: alpha of the same size
    w,h=im.size; o=Image.new('RGBA',(w+6*KX,round(h+6*KY))); p=im.convert('RGBA'); p.putalpha(mask); o.paste(p,(3*KX,round(3*KY))); o.save(OUT+f'3-{v}-{l}-{c}.png')
def big(cel): return cel.resize(S(*cel.size),Image.NEAREST)
def plain(im):                    # the blue ground of the painting, which shows at the edges, becomes shaded marble
    q=np.asarray(im).astype(float); b=nd.gaussian_filter(np.clip((q[...,2]-q[...,0]-4)/14,0,1),.7)[...,None]; g=q.min(2,keepdims=True)*np.array([1.,.95,.86]); return Image.fromarray((q*(1-b)+g*b).clip(0,255).astype(np.uint8))
def dark(im,f): return Image.fromarray((np.asarray(im)*f).clip(0,255).astype(np.uint8))
def outline(cel):                 # the piece's shape, with straight instead of stepped edges
    A=Image.fromarray(np.where(nd.binary_fill_holes(np.asarray(cel)[...,3]>0),255,0).astype(np.uint8)); return A.resize(S(*cel.size),Image.BICUBIC).point(lambda v:max(0,min(255,(v-90)*3)))
def icon(cel):                    # QFG3's figure alone: neither ground nor rim
    q=np.asarray(cel).copy(); A=q[...,3]>0; ink=[tuple(p) for p in q[A][:,:3]]; ground=Counter(ink).most_common(1)[0][0]
    d=nd.distance_transform_edt(np.pad(A,1))[1:-1,1:-1]; keep=A&(d>2.3)&(np.abs(q[...,:3].astype(int)-ground).sum(2)>12)
    lab,k=nd.label(keep,np.ones((3,3)))
    for i in range(1,k+1):
        if (lab==i).sum()<3: keep[lab==i]=False
    q[...,3]=np.where(keep,255,0); return Image.fromarray(q)
def sword():
    q=np.asarray(Image.open(R+'build/panel_550-7-0.png')).copy()
    for y,x in np.argwhere(q[6:16,14:21,3]==0): q[y+6,x+14]=q[y+6,x+15]      # a hole in the gem
    c=q.astype(int); keep=np.zeros(q.shape[:2],bool); grey=c[...,:3].max(2)-c[...,:3].min(2)<16
    G=[tuple(p) for p in q[6:20,10:28,:3].reshape(-1,3)]; plain=[g for g,_ in Counter(G).most_common(2)]
    for y in range(6,57):
        for x in range(9,28):
            t=tuple(q[y,x,:3]); keep[y,x]=(14<=x<=20 and y<16 and t!=plain[0]) or (16<=y<=19 and t not in plain) or (y>=18 and 14<=x<=21 and grey[y,x])
    keep[7:20]=nd.binary_fill_holes(nd.binary_closing(np.pad(keep[7:20],3),np.ones((3,3)),iterations=1)[3:-3,3:-3])
    for y in range(54,18,-1):       # the carving bites into the blade: the row below closes it
        for x in range(15,20):
            if not keep[y,x] and keep[y+1,x]: q[y,x]=q[y+1,x]; keep[y,x]=True
    q[...,3]=np.where(keep,255,0); i=Image.fromarray(q); return i.crop(i.getbbox())
def orb():
    q=np.asarray(Image.open(R+'build/panel_551-7-0.png')).copy(); c=q[...,:3].astype(int); k=((c[...,2]>c[...,0]+10)|((c[...,0]>c[...,1]*3)&(c[...,1]<60))); lab,n=nd.label(k,np.ones((3,3))); k=lab==1+np.argmax([(lab==i).sum() for i in range(1,n+1)]); k=nd.binary_fill_holes(k)
    q[...,3]=np.where(k,255,0); i=Image.fromarray(q); return i.crop(i.getbbox())
def put(im,cel,x,y,f=1.):         # with a soft shadow; f: size
    p=cel.resize((round(cel.width*KX*f),round(cel.height*KY*f)),Image.NEAREST); X,Y=S(x,y); X-=p.width//2; Y-=p.height//2
    s=Image.new('L',im.size); s.paste(p.split()[3],(X+9,Y+9)); im.paste(Image.new('RGB',im.size,(38,14,12)),(0,0),s.filter(ImageFilter.GaussianBlur(6)).point(lambda v:v*.6)); im.paste(p,(X,Y),p)
def main():
    os.makedirs(OUT,exist_ok=True); solid=Image.new('L',box.size,255)
    for v in (550,552): save(box,solid,v,0,0)
    PL={1:(0,0),2:(52,0),3:(0,36),4:(54,36),5:(2,11),6:(60,10)}
    for v in (550,552):
        for l,(x,y) in PL.items():
            for c in range(3):
                f=R+f'build/panel_{v}-{l}-{c}.png'
                if not os.path.exists(f): continue
                cel=Image.open(f); X,Y=S(x,y); g=box.crop((X,Y,X+S(*cel.size)[0],Y+S(*cel.size)[1]))
                if l>4 and v==550: save(g,Image.new('L',g.size,0),v,l,c); continue
                if c==1: g=dark(g,1.07)
                if c==2: g=dark(g,.76)
                i=big(icon(cel)); g.paste(i,(0,0),i); save(g,outline(cel),v,l,c)
    for v,thing,f,y in ((550,sword(),1.,32),(551,orb(),1.,32)):
        for c in (0,1):
            cel=Image.open(R+f'build/panel_{v}-7-{c}.png'); g=box.copy(); put(g,thing,41.6,y,f); X,Y=S(23,2); g=g.crop((X,Y,X+S(*cel.size)[0],Y+S(*cel.size)[1])); save(dark(g,1.12) if c else g,outline(cel),v,7,c)
    t=full.copy()
    for n,l in (('hero',1),('enemy',0)):
        mock.words(t,*mock.AT[n][:2],n); X,Y,w,h=mock.AT[n]; g=t.crop((X,Y,X+w*8,round(Y+h*9.6))).resize(S(w,h),Image.LANCZOS); save(plain(g),Image.new('L',g.size,255),553,0,l)
if __name__=='__main__': main()
