"""python build/hero/pecs.py: the standing hero's chest in stronger light and shadow (only the painted shading of the leather is deepened, nothing drawn): build/_pecA..C.png. 'install B' puts one in."""
import sys,numpy as np; from PIL import Image,ImageDraw; from scipy import ndimage as nd
a=np.asarray(Image.open('build/hero/before_standvest/vest.png').convert('RGBA')).astype(float); H,W=a.shape[:2]; c=a[...,:3]; L=c@[.3,.59,.11]
rg=Image.new('L',(W,H)); ImageDraw.Draw(rg).polygon([(x/3+30,y/3+29) for x,y in [(70,270),(480,270),(480,330),(440,430),(420,520),(405,634),(108,638),(108,520),(100,430),(74,330)]],fill=1)
r=c/np.maximum(L[...,None],1); w=np.clip((r[...,0]-r[...,2]-.42)/.12,0,1)*np.clip((132-L)/14,0,1)*(np.asarray(rg)>0)*(a[...,3]/255); w=nd.gaussian_filter(nd.grey_opening(w,3),1.0)*(np.asarray(rg)>0)     # the leather above the belt: not skin, collar, sleeves
n=lambda x,s:nd.gaussian_filter(x*w,s)/np.maximum(nd.gaussian_filter(w,s),1e-3)
S=n(L,2.5); M=n(L,34); mean=(L*w).sum()/w.sum()      # the soft shading; the wide surroundings
for k,(g,d) in {'A':(.14,.98),'B':(.26,.96),'C':(.4,.94)}.items():
    e=S-M; new=S+g*np.where(e<0,e,.3*e); f=np.maximum(new*d,np.minimum(S,30))/np.maximum(S,1); f=1+(f-1)*w; o=a.copy(); grey=L[...,None]; o[...,:3]=np.clip((grey+(c-grey)*1)*f[...,None],0,255); Image.fromarray(o.round().astype('uint8')).save(f'build/_pec{k}.png')
if sys.argv[1:2]==['install']:
    for q in ('art/hero','dist/hero','build/front_before'): Image.open(f'build/_pec{sys.argv[2]}.png').save(q+'/3-5-2-0.png')
