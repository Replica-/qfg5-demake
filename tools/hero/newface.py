"""Puts the new diagonal head (diag.py) in place of the old one, exactly where the plan laid it, in every frame that has it.
newface.py <take>: from build/hero/before (the torch frames from torchhand.py's result); a hand or star before the face stays."""
import sys,json,os; sys.path[:0]=['build/hero']; TAKE=sys.argv[1]; OUT=sys.argv[2] if len(sys.argv)>2 else 'art/hero/'; sys.argv=['finalst.py','G','n_none']
import numpy as np, finalst as F, assemble as A, src
from PIL import Image; from scipy import ndimage as nd
SOFT,FLAT=(float(v) for v in os.environ.get('SOFT','2.6,.15').split(',')); st=A.st; C=384; U={**json.load(open('build/hero/plan.json'))['use'],**json.load(open('build/hero/planfix.json')).get('use',{})}
def cell(take):
    v=Image.open(f'build/hero/g/diag/v_{take}.png').convert('RGB').resize((C,C),Image.LANCZOS); a=np.asarray(v).astype(float)
    rim=np.r_[a[:8].reshape(-1,3),a[:200,:20].reshape(-1,3)]; g=np.median(rim,0); far=nd.gaussian_filter(np.abs(a-g).max(2),1); a+=(np.array(src.BG)-g)*np.clip((40-far)/16,0,1)[...,None]            # its ground is the plan's ground again
    ref=np.asarray(F.H['0:2:0']).astype(float); m=nd.binary_closing(nd.binary_opening(F.hair(a),iterations=2),iterations=2); L,n=nd.label(m); z=nd.sum(m,L,range(1,n+1)); m=L==1+int(np.argmax(z))        # the same golds as the front head
    w=nd.gaussian_filter(m.astype(float),2)[...,None]; l=a@[.3,.59,.11]; p,q=np.percentile(l[m],(3,97)); t=F.lo+(l-p)/max(25,q-p)*(F.hi-F.lo); h=np.stack([np.interp(t,F.rl,F.ramp[:,i]) for i in range(3)],-1); a=a*(1-w)+h*w
    y,x=np.mgrid[:C,:C]; far=np.abs(a-src.BG).max(2)>40; b=np.stack([nd.gaussian_filter(nd.median_filter(a[...,i],9),SOFT) for i in range(3)],-1)      # as soft and as plain as the front head: broad strokes,
    big=np.stack([nd.gaussian_filter(a[...,i],14) for i in range(3)],-1); skin=nd.gaussian_filter(((b[...,0]>b[...,1]*1.12)&(b[...,2]>b[...,1]*.55)&far).astype(float),3)[...,None]; a=b+(big-b)*FLAT*skin      # and gentler shadows on the skin
    return Image.fromarray(a.clip(0,255).astype('uint8'))
def cut(im,sx,sy):
    c=np.asarray(im.resize((round(14*sx),round(11.67*sy)),Image.LANCZOS)).astype(float); f=np.abs(c-A.BG).max(2); return c,nd.gaussian_filter(A.eyes(st(f,36,66),c),.5)
if __name__=='__main__':
    OLD,NEW=F.H['0:4:0'],cell(TAKE); n=0
    for k,(t,ox,oy) in U.items():
        k=k.replace(':','-'); f=f'build/hero/before/{k}.png'
        if t!='0:4:0' or not os.path.exists(f) or k.startswith('4-49-6') or k=='4-49-4-7': continue
        if k.startswith(('4-47-4','4-48-4')): f=f'build/hero/torch/{k}.png'
        a=np.asarray(Image.open(f).convert('RGBA')).astype(float); q=src.raw(*map(int,k.split('-'))); sx,sy=a.shape[1]/(q.width+6),a.shape[0]/(q.height+6); (o,oa),(c,ca)=cut(OLD,sx,sy),cut(NEW,sx,sy); h,w=oa.shape
        x0,y0=round((ox-.5+3)*sx),round((oy-.2+3)*sy); Y0,X0=max(0,y0),max(0,x0); Y1,X1=min(a.shape[0],y0+h),min(a.shape[1],x0+w); s=np.s_[Y0:Y1,X0:X1]; z=np.s_[Y0-y0:Y1-y0,X0-x0:X1-x0]
        b=a[s]; o,oa,c,ca=o[z],oa[z],c[z],ca[z]; al=b[...,3]/255; yy,xx=np.mgrid[Y0-y0:Y1-y0,X0-x0:X1-x0]; r,p=yy/sy,xx/sx
        same=np.where((oa>.5)&(al>.5),np.abs(b[...,:3]-o).max(2)<26,np.abs(al-oa)<.3); same=nd.binary_opening(nd.binary_closing(same,iterations=3),iterations=2); m=nd.gaussian_filter(nd.binary_erosion(same,iterations=1,border_value=1).astype(float),1.2)*(1-st(r,8.7,10.2))*st(p,0,.7)*(1-st(p,12.8,13.6))
        na=al*(1-m)+ca*m; col=(b[...,:3]*(al*(1-m))[...,None]+c*(ca*m)[...,None])/np.maximum(na,.004)[...,None]; b[...,:3]=np.where(na[...,None]>.004,col,b[...,:3]); b[...,3]=na*255; a[s]=b
        im=Image.fromarray(a.clip(0,255).astype('uint8')); im.save(OUT+k+'.png'); n+=1
    print(n,'frames')
