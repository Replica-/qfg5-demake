"""The strongly painted body (model.py) under the calm head of the earlier painting -> c_<name>_n.png. join.py name:take .."""
import sys; W='E:/development/qfg5-demake/build/folk/'
import numpy as np
from PIL import Image
import scipy.ndimage as nd
from model import T
SEAM={'guard':165,'gort':0,'ann':255,'kokeeno':0,'julanar':262,'town':0,'banker':470,'sibyl':0,'arestes':0,'marrak':0,'guardside':0,'guardturn':0,'bankerf':0,'facsl':0}   # above this line the earlier head
for s in sys.argv[1:]:
    n,w=s.split(':'); c=np.asarray(Image.open(W+f'c_{n}_{T.get(n,"a")[0]}.png').convert('RGB')).astype(float); v=np.asarray(Image.open(W+f'v_{n}_{w}.png').convert('RGB')).astype(float)
    # the ground turns bluish in the painting: bring it back everywhere by the same step
    rim=np.r_[v[:12].reshape(-1,3),v[:,:12].reshape(-1,3),v[:,-12:].reshape(-1,3)]; g=np.median(rim,0); far=nd.gaussian_filter(np.abs(v-g).max(2),1.5); near=np.clip((34-far)/14,0,1)[...,None]; v=v+(np.array([108,132,96.])-g)*near   # the ground only, not the clothes
    k=np.clip((SEAM[n]+7-np.arange(c.shape[0]))/14,0,1)[:,None,None] if SEAM[n] else 0
    Image.fromarray((v*(1-k)+c*k).clip(0,255).astype('uint8')).save(W+f'c_{n}_n.png')
    if n=='kokeeno':   # his hound, which the painter made into a little man
        from PIL import ImageDraw
        a=np.asarray(Image.open(W+'c_kokeeno_n.png')).astype(float); q=Image.new('L',(832,1088)); ImageDraw.Draw(q).polygon([(110+x*1.955,y*1.957) for x,y in ((109,219),(130,212),(156,217),(156,268),(146,283),(138,295),(133,326),(118,300),(108,262))],fill=255)
        m=nd.gaussian_filter(np.asarray(q)/255.,2)[...,None]; Image.fromarray((a*(1-m)+c*m*.93).clip(0,255).astype('uint8')).save(W+'c_kokeeno_n.png')
    if n=='arestes':   # his trousers are brown in QFG5, not orange
        a=np.asarray(Image.open(W+'c_arestes_n.png')).astype(float); y=np.arange(1088)[:,None]; m=((y>560)&(a[...,0]>a[...,2]*2)&(a[...,0]>a[...,1]*1.45)).astype(float); m=nd.gaussian_filter(m,2)[...,None]; Image.fromarray((a*(1-m)+a*np.array((.78,.74,.9))*m).clip(0,255).astype('uint8')).save(W+'c_arestes_n.png')
    if n=='town':   # a darker shirt: his sleeve was too near the ground's green and was lost in the cut
        a=np.asarray(Image.open(W+'c_town_n.png')).astype(float); d=np.asarray(Image.open(W+'d_town.png')).astype(float); on=nd.binary_erosion(np.abs(d-np.array([108,132,96.])).max(2)>14,iterations=3); on=nd.binary_closing(on,iterations=4)
        g=on&(a[...,1]>a[...,0]*1.12); m=nd.gaussian_filter(g.astype(float),1.5)[...,None]; Image.fromarray((a*(1-m)+a*np.array((.72,.60,.62))*m).clip(0,255).astype('uint8')).save(W+'c_town_n.png')
    if n=='gort':   # no shadow on the floor
        a=np.asarray(Image.open(W+'c_gort_n.png')).astype(float); y=np.arange(1088)[:,None]; m=(y>925)&(a[...,0]<a[...,1]+4)&(a.max(2)<128)&(a.max(2)>48); m=nd.binary_dilation(m,iterations=2)&(a[...,0]<a[...,1]+10); m=nd.gaussian_filter(m.astype(float),1)[...,None]; Image.fromarray((a*(1-m)+np.array([108,132,96.])*m).astype('uint8')).save(W+'c_gort_n.png')
    if n=='guard':   # shaded silk near the ground's green would be lost in the cut
        a=np.asarray(Image.open(W+'c_guard_n.png')).astype(float); d=np.asarray(Image.open(W+'d_guard.png')).astype(float); on=nd.binary_erosion(np.abs(d-np.array([108,132,96.])).max(2)>14,iterations=5); y=np.arange(1088)[:,None]
        g=on&(y>705)&(y<985)&((np.arange(832)<396)|(np.arange(832)>450))&(np.abs(a-np.array([108,132,96.])).max(2)<62)&(a[...,2]<a[...,1]); m=nd.gaussian_filter(nd.binary_dilation(g,iterations=2).astype(float),2)[...,None]; Image.fromarray((a*(1-m)+(a.mean(2,keepdims=True)*np.array((1.34,1.22,.98)))*m).clip(0,255).astype('uint8')).save(W+'c_guard_n.png')
    if n in ('bankerf','facsl'): Image.open(W+f'c_{n}_n.png').save(W+f'c_{n[:-1]}_n.png')
    if n=='facsl':   # his grey robe is as grey as the ground: darker and bluer
        a=np.asarray(Image.open(W+'c_facs_n.png')).astype(float); d=np.asarray(Image.open(W+'d_facsl.png')).astype(float); on=nd.binary_erosion(np.abs(d-np.array([108,132,96.])).max(2)>12,iterations=6); y,x=np.mgrid[0:1088,0:832]
        from PIL import ImageDraw
        q=Image.new('L',(832,1088)); ImageDraw.Draw(q).polygon([(163,1036),(168,930),(222,705),(300,600),(560,560),(640,590),(718,680),(718,1036)],fill=255); g=(np.asarray(q)>0)&(y>560)&(a.max(2)-a.min(2)<46)&(a.max(2)<150); m=nd.gaussian_filter(nd.binary_closing(g,iterations=3).astype(float),2)[...,None]; l=a.mean(2,keepdims=True); Image.fromarray((a*(1-m)+m*l*np.array((.80,.82,.98))).clip(0,255).astype('uint8')).save(W+'c_facs_n.png')
    if n=='gort':   # flat hair and calm face of the guide, duller skin, clean ground between his legs
        a=np.asarray(Image.open(W+'c_gort_n.png')).astype(float); d=np.asarray(Image.open(W+'d_gort.png').convert('RGB')).astype(float); y,x=np.mgrid[0:1088,0:832]
        m=(np.clip((178-y)/16,0,1)*((x>372)|(y<140)))[...,None]; a=a*(1-m)+d*m
        G=np.array([108,132,96.]); r,g,b=(a[...,i] for i in range(3)); sk=(g>r*1.08)&(g>b*1.3)&(g>95)&(np.abs(a-G).max(2)>16); m=nd.gaussian_filter(sk.astype(float),1.5)[...,None]*np.clip((y-150)/30,0,1)[...,None]; l=a.mean(2,keepdims=True); a=a*(1-m)+m*(a*.62+l*.38*np.array((1.08,1.16,.78)))
        from PIL import ImageDraw
        q=Image.new('L',(832,1088)); D=ImageDraw.Draw(q); D.polygon([(317,800),(408,800),(400,870),(388,930),(388,975),(350,975),(345,930),(328,870)],fill=255); D.polygon([(420,800),(511,800),(505,862),(488,925),(484,968),(446,975),(442,930),(427,878)],fill=255); leg=np.asarray(q)>0
        green=(y>800)&(y<990)&(g>r*1.02)&(g>88); m=nd.gaussian_filter((green&leg).astype(float),1.5)[...,None]; l=v[...,:3].mean(2,keepdims=True); a=a*(1-m)+m*np.clip(l*np.array((1.13,1.22,.80))+np.array((12,14,4)),0,255)
        f=green&~leg; m=nd.gaussian_filter(nd.binary_dilation(f,iterations=1).astype(float),1)[...,None]; a=a*(1-m)+G*m
        Image.fromarray(a.clip(0,255).astype('uint8')).save(W+'c_gort_n.png')
    if n=='guardside':   # a silk sash like the turned guard's, not fur
        from PIL import ImageDraw
        a=np.asarray(Image.open(W+'c_guardside_n.png')).astype(float); s=Image.open(W+'c_guardturn_n.png').crop((258,606,466,732)).resize((330,130),Image.LANCZOS); f=np.zeros_like(a); f[598:728,250:580]=np.asarray(s,float)
        y,x=np.mgrid[0:1088,0:832]; g=(np.minimum(a[...,1],a[...,2])>a[...,0]+14)&(a[...,2]>a[...,1]*.72)&(y>596)&(y<735)&(x<584)&(x>240); g=nd.binary_closing(g,iterations=6)&(x<584)
        teal=(np.minimum(f[...,1],f[...,2])>f[...,0]+14)&(f[...,2]>f[...,1]*.72); i=nd.distance_transform_edt(~teal,return_distances=False,return_indices=True); f=f[i[0],i[1]]; sh=np.clip(nd.gaussian_filter(a.mean(2),14)/65,.6,1.3)[...,None]
        m=nd.gaussian_filter(g.astype(float),1.2)[...,None]; Image.fromarray((a*(1-m)+f*sh*m).clip(0,255).astype('uint8')).save(W+'c_guardside_n.png')
