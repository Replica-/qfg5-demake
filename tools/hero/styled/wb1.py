# side walk, step 1: sprite, traced sprite and current picture of each frame on one common canvas (704x1024), and the guide for the painter
import sys; sys.path[:0]=['tools','build/klein']
import numpy as np, scipy.ndimage as nd
from PIL import Image
import people as P
from faithsheet import G
KX,KY=960/52/1.2,960/52; N=int(sys.argv[2]) if len(sys.argv)>2 else 7; L=sys.argv[1] if len(sys.argv)>1 else '3-0-0'; W='build/klein/walk/'+L+'/'; import os; os.makedirs(W,exist_ok=True); lp=int(L[-1]); SG={0:22,2:38,4:30}.get(lp,0)
g=lambda x,r:np.stack([nd.gaussian_filter(x[...,c],r) for c in range(3)],2)
within=lambda x,m,r:g(x*m[...,None],r)/np.maximum(nd.gaussian_filter(m*1.,r),.03)[...,None]
import deep,json; HH=1152 if L.startswith('3-1-') else 1088; BASE=120 if HH>1100 else 40; SH=[]
from deep import leather
_,loops,_=P.sci_view(*map(int,L.split('-')[:2])); 
for n in range(N):
    c=P.cel((*map(int,L.split('-')),n)); w,h=c.size; print(n,c.size,'offsets',loops[int(L.split('-')[2])][1][n][2:4])
    X=lambda s:352+(s-w/2)*KX; Y=lambda s:BASE+(54-h+s)*KY; sh=round(Y(c.getbbox()[1]))-40; SH.append(sh); y=np.arange(HH)[:,None]-sh; deep.y=y
    s=Image.new('RGB',(704,HH),tuple(int(v) for v in G)); b=c.resize((round(w*KX),round(h*KY)),0); s.paste(b,(round(X(0)),round(Y(0))),b); s.save(W+f'src{n}.png')
    a=np.asarray(s).astype(int); q=a[...,0]*65536+a[...,1]*256+a[...,2]; col,inv=np.unique(q,return_inverse=True); inv=inv.reshape(q.shape); best=np.full(q.shape,-1.); lab=np.zeros(q.shape,int)
    for i in range(len(col)):
        v=nd.gaussian_filter((inv==i).astype(np.float32),(9,7.5)); m=v>best; best[m]=v[m]; lab[m]=i
    t=g(np.stack([col[lab]>>16,col[lab]>>8&255,col[lab]&255],2).astype(float),3); Image.fromarray(t.clip(0,255).astype('uint8')).save(W+f'trace{n}.png')
    p=Image.open(f'art/hero/{L}-{n}.png').convert('RGBA'); z=KX/8; p=p.resize((round(p.width*z),round(p.height*z)),1); o=Image.new('RGB',(704,HH),tuple(int(v) for v in G)); o.paste(p,(round(X(-3)),round(Y(-3))),p); o.save(W+f'now{n}.png')
    a=np.asarray(o).astype(float); mt=np.abs(t-G).sum(2)>30; mn=np.abs(a-G).sum(2)>30
    b2=a+(within(t,mt,12)-within(a,mn,12))*np.where(y>445,1.,.7)[...,None]*nd.gaussian_filter(mn*1.,1.5)[...,None]; Image.fromarray(b2.clip(0,255).astype('uint8')).save(W+f'col{n}.png')   # green trousers
    m=leather(t)&(y<425)&(y>(300 if lp in(2,4) else 250))&(SG>0); f=m*1.; s1=lambda v:nd.gaussian_filter1d(nd.gaussian_filter1d(v,SG or 1,axis=1),4,axis=0)
    fl=np.stack([s1(t[...,i]*f) for i in range(3)],2)/np.maximum(s1(f),.03)[...,None]; wt=nd.gaussian_filter(f,3)[...,None]*.8; fl=t*(1-wt)+fl*wt; Image.fromarray(fl.clip(0,255).astype('uint8')).save(W+f'flat{n}.png')
    Image.fromarray((fl*.55+b2*.45).clip(0,255).astype('uint8')).save(W+f'guide{n}.png')
o=Image.new('RGB',(N*230,3*335))
for n in range(N):
    for r,k in enumerate(('src','now','guide')): o.paste(Image.open(W+f'{k}{n}.png').resize((230,335),1),(n*230,r*335))
o.save('build/look/guide'+L+'.png')

json.dump(SH,open(W+'shift.json','w'))
