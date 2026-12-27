# step 2: vest's level shadow, clean edge, his head at the place of the current one, then half and half with the current picture (style D)
import sys; sys.path[:0]=['build/klein']
import numpy as np, scipy.ndimage as nd, cv2
from PIL import Image,ImageDraw,ImageFont
from faithsheet import G,H
from back import figure
from deep import leather
L=sys.argv[1]; lp=int(L[-1]); W='build/klein/walk/'+L+'/'; import deep,json; RUN=not L.startswith('3-0-'); SH=json.load(open(W+'shift.json')) if RUN else [0]*8; N=len(SH) if RUN else 7 if lp==0 else 8; HH=1152 if L.startswith('3-1-') else 1024 if L=='3-0-0' else 1088
rd=lambda p:np.asarray(Image.open(p).convert('RGB')).astype(np.float32); mk=lambda a:np.abs(a-G).sum(2)>30
g=lambda x,r:np.stack([nd.gaussian_filter(x[...,c],r) for c in range(3)],2); within=lambda x,m,r:g(x*m[...,None],r)/np.maximum(nd.gaussian_filter(m*1.,r),.03)[...,None]
Y,X=np.mgrid[:HH,:704].astype(np.float32); gr=lambda a:cv2.cvtColor(a.clip(0,255).astype('uint8'),cv2.COLOR_RGB2GRAY)
wp=lambda a,f:cv2.remap(a.astype(np.float32),X+f[...,0].astype(np.float32),Y+f[...,1].astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
import glob
pad=lambda a:np.concatenate([a,np.zeros((HH-1024,704,3),np.float32)+G.astype(np.float32)]) if HH>1024 and len(a)==1024 else a
one=lambda p:pad(np.asarray(Image.open(p).convert('RGB').resize((704,1024),1)).astype(np.float32))
if lp in (4,6):   # the diagonals' heads: this walk's own frame, painted clearer, with the colours of the current one
    k={4:3,6:2}[lp]; V='build/klein/walk/3-0-%d/'%lp; deep.y=np.arange(1088)[:,None]; fitH=lambda a:np.concatenate([a,np.zeros((max(0,HH-len(a)),704,3),np.float32)+G.astype(np.float32)])[:HH]; hold=rd(V+f'now{k}.png'); hold[1024:]=G; hold=fitH(hold); c=fitH(rd(V+f'col{k}.png')); h=one(sorted(glob.glob(H+f'hd{lp}_*.png'))[-1]); mc=mk(c); mh=figure(h); w=nd.gaussian_filter((mh&nd.binary_dilation(mc,iterations=6))*1.,1.5)[...,None]; head=(G*(1-w)+(h+(within(c,mc,20)-within(h,mh,20))*.8)*w).clip(0,255)
else: k={0:'3-0-0-2',2:'3-0-2-6',3:'3-0-3-2'}[lp]; head=one(H+f'm7_{k}_back.png'); hold=one(H+f'now_{k}.png')
deep.y=np.arange(HH)[:,None]
NECK={0:178,2:196,3:180,4:186,6:180}[lp]
ys,xs=np.where(mk(hold)[:170]); box=(xs.min(),ys.min(),xs.max()+1,150); tpl=hold[box[1]:box[3],box[0]:box[2]].astype('uint8')
hm0=nd.gaussian_filter(nd.binary_dilation(figure(head))*1.,1.5)
F=[]
for n in range(N):
    sh=SH[n]; deep.y=np.arange(HH)[:,None]-sh; d=rd(W+f'body{n}.png'); t=rd(W+f'trace{n}.png'); fl=rd(W+f'flat{n}.png'); b=rd(W+f'col{n}.png'); now=rd(W+f'now{n}.png')
    m=leather(t)&leather(g(d,2)); a0=fl[leather(t)].mean(0); fl=np.where(leather(t)[...,None],a0+(fl-a0)*1.35,fl); m=nd.binary_erosion(m,iterations=2); w=nd.gaussian_filter(m*1.,3)[...,None]; d=(d+(within(fl,m,7)-within(d,m,7))*w).clip(0,255)
    s=mk(t); f=np.abs(d-G).sum(2)>70; m=nd.binary_fill_holes(nd.binary_opening((f&nd.binary_dilation(s,iterations=5))|nd.binary_erosion(s,iterations=6),iterations=2)); m&=nd.binary_dilation(s,iterations=5)
    near=nd.distance_transform_edt(~nd.binary_erosion(m,iterations=5),return_indices=True)[1]; rim=(nd.binary_dilation(m,iterations=2)&~nd.binary_erosion(m,iterations=5))[...,None]; d=np.where(rim,d*.4+d[near[0],near[1]]*.6,d); w=nd.gaussian_filter(nd.binary_erosion(m,iterations=2)*1.,1.4)[...,None]; a=G*(1-w)+d*w
    r=cv2.matchTemplate(now[:260+max(0,sh)].astype('uint8'),tpl,cv2.TM_SQDIFF_NORMED); v,_,(px,py),_=cv2.minMaxLoc(r); dx,dy=px-box[0],py-box[1]   # where his head is in this frame
    e=nd.shift(head,(dy,dx,0),order=1,mode='nearest'); hm=nd.shift(hm0,(dy,dx),order=1); q=np.clip((NECK+dy-Y)/16+.5,0,1); a=G*q[...,None]+a*(1-q[...,None]); w=(hm*q)[...,None]; a=a*(1-w)+e*w
    Image.fromarray(a.clip(0,255).astype('uint8')).save(W+f'fine{n}.png')
    dd=cv2.DISOpticalFlow_create(2); dd.setFinestScale(1); fw=dd.calc(gr(g(a,3)),gr(g(b,3)),None); fw=np.stack([nd.gaussian_filter(fw[...,c],11) for c in range(2)],2).clip(-20,20)
    gold=(t[...,0]>170)&(t[...,1]>130)&(t[...,2]<130)&(Y>395+sh)&(Y<500+sh)&(t[...,0]-t[...,1]<75)&(lp not in (3,6)); z=nd.gaussian_filter(nd.binary_dilation(gold,iterations=8)*1.,4); z=np.clip(z*1.3,0,1)[...,None]   # one buckle, not two
    fw=fw*(1-z); o=wp(a,-.5*fw)*(.5+.5*z)+wp(b,.5*fw)*(.5-.5*z); mo=mk(o); body=np.clip((Y-(NECK+dy+45))/30,0,1)[...,None]; tr=(t[...,1]>t[...,0]-6)&(t[...,1]-t[...,2]>25)&s&(Y>440+sh); wt=nd.gaussian_filter(tr*1.,3)[...,None]   # trousers in the sprite's green
    o=o+(within(t,s,14)-within(o,mo,14))*(.35+.55*wt)*body*nd.gaussian_filter(mo*1.,1.5)[...,None]
    ml=nd.binary_erosion(leather(fl)&leather(g(o,2)),iterations=2); o=o+(within(fl,ml,8)-within(o,ml,8))*.6*nd.gaussian_filter(ml*1.,3)[...,None]
    Image.fromarray(o.clip(0,255).astype('uint8')).save(W+f'd{n}.png'); print(n,'head',dx,dy,'match %.3f'%v,'moved %.1f'%np.abs(fw[mk(a)]).mean(),'gold',int(gold.sum()))
ft=ImageFont.truetype('arialbd.ttf',20); T=round(230*HH/704); S=Image.new('RGB',(N*230,3*T),(108,132,96)); 
for n in range(N):
    for r,k in enumerate(('src','now','d')): S.paste(Image.open(W+f'{k}{n}.png').resize((230,round(230*HH/704)),1),(n*230,r*T))
S.save('build/look/walk'+L+'.png')
