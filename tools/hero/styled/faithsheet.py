import sys,os; sys.path[:0]=['build/klein']
import numpy as np, scipy.ndimage as nd
from PIL import Image,ImageDraw,ImageFont
from back import figure
K=('3-0-2-6','3-0-0-2','3-0-3-2'); H='build/klein/hero/'; G=np.array((108,132,96.)); F=ImageFont.truetype('arialbd.ttf',22)
def lay(k,p,r=11,q=.85):   # the sprite's own light and dark put back, and its outline kept
    t=np.asarray(Image.open(H+f'trace_{k}.png').convert('RGB')).astype(float); o=np.asarray(Image.open(H+p%k+'.png').convert('RGB').resize((704,1024),1)).astype(float)
    mt=np.abs(t-G).sum(2)>30; mo=figure(o); b=lambda x,m:np.stack([nd.gaussian_filter(x[...,c]*m,r) for c in range(3)],2)/np.maximum(nd.gaussian_filter(m*1.,r),.02)[...,None]
    v=o+(b(t,mt)-b(o,mo))*q; m=mo&nd.binary_dilation(mt,iterations=7); w=nd.gaussian_filter(m*1.,1.5)[...,None]; print(k,p,'outside the sprite %.1f%%, missing %.1f%%'%(100*(mo&~mt).sum()/mt.sum(),100*(mt&~mo).sum()/mt.sum()))
    i=Image.fromarray((G*(1-w)+v*w).clip(0,255).astype('uint8')); i.save(H+(p%k).replace('_00001_','_lay')+'.png'); return i
def sheet(T,out,w=340,h=670):
    o=Image.new('RGB',(len(T)*(w+4),3*h+34),(40,40,40)); D=ImageDraw.Draw(o)
    for c,(t,p,l) in enumerate(T):
        D.text((c*(w+4)+6,5),t,font=F,fill='white')
        for r,k in enumerate(K): o.paste((lay(k,p) if l else Image.open(H+p%k+'.png').convert('RGB').resize((704,1024),1)).crop((92,0,612,1024)).resize((w,h),1),(c*(w+4),34+r*h))
    o.save(out)
if __name__=='__main__': sheet([('Original','src_%s',0),('Traced','trace_%s',0),('A klein','t1_%s_00001_',0),('A + shading back','t1_%s_00001_',1),('B klein','t2_%s_00001_',0),('B + shading back','t2_%s_00001_',1)],'build/look/faith2.png')
