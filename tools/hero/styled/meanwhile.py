# until a pose is painted: the picture from before in the sprite's own colours (green trousers). meanwhile.py <loop> ...
import sys,os,glob,json; import numpy as np, scipy.ndimage as nd
from PIL import Image
KX,KY=960/52/1.2,960/52; Q='build/klein/pose/'
for L in sys.argv[1:]:
    for f in glob.glob(Q+L+'/size*.json'):
        n=int(f[:-5].rsplit('size',1)[1]); W=Q+L+'/'; name=f'{L}-{n}.png'
        if os.path.exists('art/hero/d/'+name): continue
        w0,h0,CW,CH=json.load(open(f)); R=lambda k:np.asarray(Image.open(W+k).convert('RGB')).astype(np.float32); u=np.asarray(Image.open(W+f'rgba{n}.png').convert('RGBA')).astype(np.float32); eff=np.asarray(Image.open(W+f'eff{n}.png').convert('L'))>128
        on=u[...,3]>250; k=(on&~eff)*1.; diff=R(f'col{n}.png')-R(f'now{n}.png'); core=nd.binary_erosion(on,iterations=3)&~eff
        if core.any(): i=nd.distance_transform_edt(~core,return_indices=True)[1]; diff=diff[i[0],i[1]]
        w=(1-nd.gaussian_filter(nd.binary_dilation(eff,iterations=2)*1.,1.5))[...,None]; c=(u[...,:3]+diff*w).clip(0,255); a=u[...,3:]/255
        sz=(round((w0+6)*8),round((h0+6)*9.6)); bx=(24,24,24+(w0+6)*KX,24+(h0+6)*KY); r=lambda q:np.asarray(Image.fromarray(q.astype(np.float32)).resize(sz,Image.LANCZOS,box=bx)); A=r(a[...,0]*255); C=np.stack([r(c[...,j]*a[...,0]) for j in range(3)],2)*255/np.maximum(A,1)[...,None]
        im=Image.fromarray(np.dstack([np.where(A[...,None]>1,C,0),A]).clip(0,255).astype('uint8')); [im.save(D+name) for D in ('art/hero/d/','dist/hero/d/')]; open('build/klein/meanwhile.txt','a').write(name+'\n')
