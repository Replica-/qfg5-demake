import numpy as np, scipy.ndimage as nd
from PIL import Image,ImageDraw,ImageFont,ImageFilter
F=ImageFont.truetype('arialbd.ttf',24); K=('3-0-2-6','3-0-0-2','3-0-3-2'); H='build/klein/hero/'; G=np.array((108,132,96.))
def figure(a):
    bg=np.median(np.r_[a[:12].reshape(-1,3),a[:,:12].reshape(-1,3)],0); m=nd.binary_fill_holes(np.abs(a-bg).sum(2)>62); m=nd.binary_opening(m,iterations=2); l,n=nd.label(m); return l==1+np.argmax(nd.sum(m,l,range(1,n+1)))
def back(k,p,r=20,q=.7):
    src=np.asarray(Image.open(H+'src_%s.png'%k).convert('RGB')).astype(float); o=np.asarray(Image.open(H+p%k+'.png').convert('RGB').resize((src.shape[1],src.shape[0]),1)).astype(float)
    ms=np.abs(src-G).sum(2)>4; mo=figure(o)
    b=lambda x,m:np.stack([nd.gaussian_filter(x[...,c]*m,r) for c in range(3)],2)/np.maximum(nd.gaussian_filter(m.astype(float),r),.02)[...,None]   # only inside the figure
    v=o+(b(src,ms)-b(o,mo))*q; w=nd.gaussian_filter(mo.astype(float),1.5)[...,None]; v=(G*(1-w)+v*w).clip(0,255).astype('uint8'); Image.fromarray(v).save(H+(p%k).replace('_00001_','_back')+'.png'); return Image.fromarray(v)
if __name__=='__main__':
    o=Image.new('RGB',(5*444,3*640+36),(40,40,40)); D=ImageDraw.Draw(o)
    for c,(t,p,bk) in enumerate([('Original sprite','src_%s',0),('klein before','s_%s_00001_',0),('1  Soft','g1_%s_00001_',0),('2  1 + sprite\'s colours','g1_%s_00001_',1),('3  Softest + colours','g2_%s_00001_',1)]):
        D.text((c*444+8,5),t,font=F,fill='white')
        for r,k in enumerate(K): o.paste((back(k,p) if bk else Image.open(H+p%k+'.png').convert('RGB')).resize((440,640),1),(c*444,36+r*640))
    o.save('build/look/klein_faith.png')
