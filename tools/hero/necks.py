"""Head and neck of every painted frame, large, beside the original: necks.py out first last"""
import sys,glob,os,re,json,numpy as np; sys.path[:0]=['build/hero']; import src
from PIL import Image,ImageDraw
P={**json.load(open('build/hero/plan.json'))['use'],**json.load(open('build/hero/plan140.json'))['use']}
F=sorted((f for f in glob.glob('art/hero/[34]-*.png') if not f.endswith('p.png')),key=lambda f:tuple(map(int,os.path.basename(f)[:-4].split('-'))))
F=[f for f in F if int(os.path.basename(f).split('-')[1]) not in (190,292,602)]
if __name__=='__main__':
    lo,hi=int(sys.argv[2]),int(sys.argv[3]); print(len(F)); F=F[lo:hi]; Z=7; CW,CH=round(14*Z),round(15*Z*1.2); N=9; S=Image.new('RGB',(N*(2*CW+10),((len(F)+N-1)//N)*(CH+16)),(74,86,104)); d=ImageDraw.Draw(S)
    for i,f in enumerate(F):
        k=tuple(map(int,os.path.basename(f)[:-4].split('-'))); a=Image.open(f).convert('RGBA'); o=src.raw(*k).convert('RGBA'); q=Image.new('RGBA',(o.width+6,o.height+6)); q.paste(o,(3,3)); fx,fy=a.width/q.width,a.height/q.height
        A=np.asarray(q).astype(int); big=k[1] in src.BIG or k[1]==140; g=(A[...,3]>0)&(A[...,0]>170)&(A[...,1]>A[...,0]*.62)&(A[...,2]<A[...,1]*.72); y=np.nonzero(g.sum(1)>=3)[0]; y0=y.min() if len(y) else 3; xs=np.nonzero(g[y0:y0+8].any(0))[0]; c=(xs.min()+xs.max())/2+.5 if len(xs) else q.width/2; z=1.85 if big else 1.
        b=(c-7*z,y0-2,c+7*z,y0-2+15*z); s=(CW,CH); x,yy=i%N*(2*CW+10),i//N*(CH+16)+14
        p=a.crop([int(v) for v in (b[0]*fx,b[1]*fy,b[2]*fx,b[3]*fy)]).resize(s,1); S.paste(p,(x,yy),p); p=q.crop([round(v) for v in b]).resize(s,0); S.paste(p,(x+CW,yy),p); d.text((x+2,yy-13),'-'.join(map(str,k)),fill='yellow',font_size=12)
    S.save(sys.argv[1]); print(S.size)
