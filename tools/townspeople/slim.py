"""Takes weight off the guards' bellies in the finished paintings (after join.py): slim.py warp: c_guard*_n.png -> c_guard*_s.png;
slim.py paint (Fooocus): the body once more, the head stays -> c_guard*_t.png, _u.png"""
import sys; A=sys.argv[1:]; sys.argv=sys.argv[:1]
import numpy as np, scipy.ndimage as nd
from PIL import Image,ImageDraw
W='D:/development/qfg5-demake/build/folk/'; G=np.array([108,132,96.]); y,x=np.mgrid[0:1088,0:832].astype(float)
def load(n): return np.asarray(Image.open(W+f'c_{n}_n.png').convert('RGB')).astype(float)
def pull(a,sx): return np.stack([nd.map_coordinates(a[...,c],[y,sx],order=1,mode='nearest') for c in range(a.shape[2])],-1)
def save(a,n): Image.fromarray(a.clip(0,255).astype('uint8')).save(W+f'c_{n}_s.png')
def poly(P,b=1.2): m=Image.new('L',(832,1088)); ImageDraw.Draw(m).polygon(P,fill=255); return nd.gaussian_filter(np.asarray(m)/255.,b)[...,None]
JAW={'guardturn':[(402,176),(411,180),(416,200),(432,208),(452,206),(470,204),(496,204),(508,200),(508,226),(498,244),(480,257),(455,257),(425,247),(408,228)],
 'guardside':[(343,158),(351,160),(357,180),(374,185),(396,190),(404,194),(426,188),(428,202),(424,215),(412,223),(392,219),(368,209),(349,193)]}
def stubble(a,n):   # grey stubble on cheeks, jaw and chin as in QFG5: a dull shade with short dark hairs, on skin only
    skin=nd.gaussian_filter(((a[...,0]>a[...,1]*1.22)&(a[...,0]>72)).astype(float),1)[...,None]; m=poly(JAW[n],3.2)*skin; r=np.random.default_rng(4).normal(size=a.shape[:2])
    f=nd.gaussian_filter(r,(1.5,.8)); f/=f.std(); l=a.mean(2,keepdims=True); c=l*np.array((.80,.76,.74))*(1-.17*np.clip(f,-1,2))[...,None]; return a*(1-.72*m)+c*.72*m
if A[0]=='warp':
    # turned: narrower towards the sword, most at the belly, hardly at the shoulders and not at the head
    a=load('guardturn'); k=np.interp(np.arange(1088),[0,240,330,480,640,760,1000,1088],[1,1,.93,.78,.70,.74,.84,.84]); k=nd.gaussian_filter1d(k,20)[:,None]; c=488.
    L=np.where(x<c-34,c-34-(c-34-x)/k,np.where(x>c+34,c+34+(x-c-34)/k,x)); save(pull(a,L),'guardturn')
    # profile: the belly drawn in behind the sword, which stays where it is
    a=load('guardside'); sw=poly([(556,360),(600,360),(632,500),(632,1060),(560,1060),(574,860),(580,700),(582,560),(576,528),(552,520),(552,505),(566,498),(560,470),(548,466),(548,400)],.8)
    skin=(a[...,0]>a[...,1]*1.42)&(a[...,0]>70)&(y>488); sw=sw*(1-nd.gaussian_filter(nd.binary_opening(skin,iterations=1).astype(float),.8)[...,None])
    arm=poly([(372,396),(556,414),(560,470),(480,482),(400,494),(372,480)],1.5)*(np.abs(a-G).max(2)>26)[...,None]
    ground=np.abs(a-G).max(2)<26; b=a*(1-sw)+G*sw; b[(b[...,0]>b[...,1]*1.3)&(x>572)&(y>476)]=G
    k=np.where(np.arange(1088)<468,1,nd.gaussian_filter1d(np.interp(np.arange(1088),[0,540,620,740,900,980,1088],[.80,.76,.72,.78,.9,1,1]),14))[:,None]; c=262.
    b=pull(b,np.where(x>c,c+(x-c)/k,x)); b=b*(1-arm)+a*arm; save(b*(1-sw)+a*sw,'guardside')
elif A[0]=='raise':   # the head of _s on the chosen body, sash and trousers up to his waist: -> c_guard*_w.png
    for n,w,seam in (('guardturn','t',250),('guardside','u',300)):
        a=np.asarray(Image.open(W+f'c_{n}_s.png')).astype(float); b=np.asarray(Image.open(W+f'v_{n}_{w}.png').convert('RGB')).astype(float)
        edge=(x<60)|(x>772); far=np.stack([nd.gaussian_filter1d(np.array([np.median(r[e]) for r,e in zip(b[...,c],edge)]),30) for c in range(3)],-1)[:,None]; b+=(G-far)*(1-nd.gaussian_filter((np.abs(b-far).max(2)>30).astype(float),2)[...,None])
        m=np.clip((seam-y)/24+.5,0,1)[...,None]; s=a; a=a*m+b*(1-m)
        a=stubble(a,n)
        if n=='guardside': q=nd.gaussian_filter(((x>556)&(y>524)).astype(float),.8)[...,None]; a=a*(1-q)+np.where((np.abs(s-G).max(2)>24)[...,None],s,G)*q   # the earlier blade, clearer against the ground
        oy=nd.gaussian_filter1d(np.interp(np.arange(1088),[0,518,556,668,985,1088],[0,518,612,726,985,1088]),4)[:,None]+0*x; Image.fromarray(np.stack([nd.map_coordinates(a[...,c],[oy,x],order=1) for c in range(3)],-1).clip(0,255).astype('uint8')).save(W+f'c_{n}_w.png')
else:
    sys.path[:0]=['D:/development/qfg5-demake/tools']; import people as P; run=P.painter()
    for n,pose,seam in (('guardturn','turned slightly to the right, thick bare muscular arms, both hands on the hilt of a big curved scimitar standing point down before him',250),('guardside','in full profile facing right, bare muscular arm stretched forward holding the hilt of a big curved scimitar standing point down before him',300)):
        im=Image.open(W+f'c_{n}_s.png'); run(np.asarray(im),'gouache painting, 1990s Sierra adventure game VGA character art, realistic full body figure, strong stocky palace guard with a broad chest and a firm flat stomach, '+pose+', shaved head under a short teal fez, black moustache, open sleeveless teal waistcoat over bare skin, teal silk sash with folds round the waist, wide baggy cream silk pantaloons with many deep folds, teal leather slippers, realistic anatomy, warm side light from the left, strong shadows, plain olive green background, crisp edges, visible brush strokes, painterly','fat, obese, big belly, paunch, shirt, cartoon, comic, caricature, anime, vector art, flat shading, line art, outlines, 3d render, plastic, blurry, text, watermark, signature, scenery, extra limbs, extra fingers, fur, frame, border',{'t':(6,.42),'u':(1,.5)},.4,24,.45,W+f'v_{n}_%s.png')
        a=np.asarray(im).astype(float); m=np.clip((seam-y)/24+.5,0,1)[...,None]
        for w in 'tu': b=np.asarray(Image.open(W+f'v_{n}_{w}.png').convert('RGB')).astype(float); Image.fromarray((a*m+b*(1-m)).clip(0,255).astype('uint8')).save(W+f'c_{n}_{w}.png')
