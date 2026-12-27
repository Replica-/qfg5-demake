"""python build/hero/standvest.py [5|6|7] [install]: gives the standing hero facing us (3-5-2-0) the vest, collar and open chest of his walking frame 3-0-2-<n>, bent to his standing outline.
Head, neck, sleeves, belt, trousers and boots stay. Starts from build/hero/before_standvest. Points in the pictures' own pixels, the same places in both frames."""
import sys,numpy as np; from PIL import Image,ImageDraw; from scipy import ndimage as nd; from scipy.interpolate import RBFInterpolator
A=[a for a in sys.argv[1:] if a.isdigit()] or ['5','6','7']; load=lambda p:np.asarray(Image.open(p).convert('RGBA')).astype(float); P=lambda l,ox:np.array([(x/3+ox,y/3+29) for x,y in l])
#      chin      jaw                  shoulder tips        armholes: two heights                       V's point  belt, upper edge                belt, lower edge     hem
T=P([(275,248),(200,235),(345,235),(78,300),(468,318),(105,430),(425,430),(110,530),(412,530),(268,480),(112,640),(392,640),(270,632),(108,690),(394,690),(98,828),(425,828),(270,842)],30)
S={'7':P([(330,248),(258,235),(400,235),(136,345),(513,350),(177,430),(470,430),(204,505),(458,505),(328,492),(212,574),(445,574),(330,570),(208,660),(452,662),(165,765),(470,775),(330,785)],19),
   '6':P([(327,248),(255,235),(398,235),(146,332),(536,334),(192,420),(476,430),(206,500),(444,500),(332,500),(214,570),(440,570),(326,566),(200,676),(455,676),(180,748),(484,735),(330,736)],19),
   '5':P([(235,248),(162,235),(305,235),(45,350),(445,325),(100,440),(400,430),(130,510),(383,510),(242,508),(145,592),(378,590),(255,588),(135,660),(385,660),(108,775),(415,780),(250,790)],19)}
# frame 6 again, in its own proportions from neck to belt (V, shadow below the chest and belly all 1.2 times as tall), with its dark armhole edges
T6=P([(275,248),(200,235),(345,235),(78,302),(470,320),(100,430),(434,430),(110,528),(414,528),(272,528),(272,584),(112,640),(392,640),(270,634),(108,690),(394,690),(98,828),(425,828),(270,842)],30)
S6=P([(327,248),(255,235),(398,235),(129,328),(553,330),(177,420),(507,420),(186,494),(467,494),(332,500),(332,541),(206,572),(446,572),(328,568),(200,676),(455,676),(180,748),(484,735),(330,736)],19)
HOLE=[(100,200),(150,285),(137,328),(150,365),(178,410),(192,445),(198,490),(198,535),(206,580),(180,640),(170,770),(500,760),(480,640),(447,580),(454,535),(466,490),(486,450),(510,410),(536,365),(549,330),(520,285),(560,200)]      # the leather in frame 6: beyond this its nearest colour goes on, no sleeve or ground
base=load('build/hero/before_standvest/3-5-2-0.png'); H,W=base.shape[:2]; yy,xx=np.mgrid[:H,:W]; g=np.stack([xx,yy],-1).reshape(-1,2).astype(float)
def poly(l,soft=.8):
    k=4; m=Image.new('L',(W*k,H*k)); ImageDraw.Draw(m).polygon([((x/3+30)*k,(y/3+29)*k) for x,y in l],fill=255); return nd.gaussian_filter(np.asarray(m.resize((W,H),Image.BOX))/255.,soft)
up=poly([(198,222),(345,222),(420,250),(462,285),(471,318),(456,350),(440,400),(425,440),(414,530),(398,634),(110,640),(112,530),(108,430),(86,350),(74,322),(66,290),(110,235)]); low=poly([(108,690),(392,690),(410,740),(427,826),(350,840),(240,843),(150,838),(97,828),(104,740)]); belt=poly([(100,632),(230,634),(236,620),(306,620),(312,632),(400,630),(400,690),(312,692),(306,706),(236,706),(230,690),(100,692)])
throat=poly([(180,200),(365,200),(352,232),(330,262),(318,285),(275,296),(232,285),(222,262),(196,232)],2.2)      # head and neck stay his own (the walking frames have a red band there)
for n in A:
    src=load(f'art/hero/3-0-2-{n}.png'); src[...,:3]*=src[...,3:]/255; t6=n=='6'
    if t6:
        q=Image.new('L',(src.shape[1],src.shape[0])); ImageDraw.Draw(q).polygon([(x/3+19,y/3+29) for x,y in HOLE],fill=1); q=nd.binary_erosion(np.asarray(q)>0,iterations=1); src=src[tuple(nd.distance_transform_edt(~q,return_distances=False,return_indices=True))]
    m=RBFInterpolator(T6 if t6 else T,S6 if t6 else S[n],kernel='thin_plate_spline',smoothing=.3)(g).reshape(H,W,2)
    w=np.stack([nd.map_coordinates(src[...,q],[m[...,1],m[...,0]],order=1) for q in range(4)],-1); b=base.copy(); b[...,:3]*=b[...,3:]/255
    brown=(w[...,0]>w[...,2]*1.5)&(low>.5); soft=np.stack([nd.median_filter(w[...,q],size=(25,17)) for q in range(3)],-1); soft=np.stack([nd.gaussian_filter(soft[...,q],3) for q in range(3)],-1); inn=nd.gaussian_filter(nd.binary_erosion(low>.5,iterations=7).astype(float),2.5)[...,None]
    w[...,:3]=w[...,:3]*(1-inn)+soft*inn      # the faint square patches below the belt go
    b[(xx<(76/3+30))&(yy>(284/3+29))&(yy<(322/3+29))]=0      # a stray line beside the shoulder
    side=np.clip((np.abs(xx-(272/3+30))-32)/6,0,1); w*=(1-side*(1-b[...,3]/255))[...,None]      # the shoulders keep his standing outline
    a=np.maximum(up*(1-throat),low)*(1-belt); o=b*(1-a[...,None])+w*a[...,None]; al=o[...,3:]; o[...,:3]=np.where(al>1,o[...,:3]*255/np.maximum(al,1),0); im=Image.fromarray(o.clip(0,255).round().astype('uint8')); im.save(f'build/_stand{n}.png')
if 'install' in sys.argv: im.save('art/hero/3-5-2-0.png'); im.save('dist/hero/3-5-2-0.png'); print('installed',A[-1])
def big(p):
    i=Image.open(p).convert('RGBA'); o=Image.new('RGB',i.size,(108,132,96)); o.paste(i,(0,0),i); return o.crop((20,24,i.width,345)).resize(((i.width-20)*3,321*3),3)
L=[big('build/hero/before_standvest/3-5-2-0.png')]+[big(f'build/_stand{n}.png') for n in A]+[big('art/hero/3-0-2-7.png')]; o=Image.new('RGB',(sum(i.width for i in L),963)); x=0
for i in L: o.paste(i,(x,0)); x+=i.width
o.save('build/_v.png')
