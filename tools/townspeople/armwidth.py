"""Widths of the arms on QFG5's figure and on ours, in canvas pixels, square to the arm."""
import sys; sys.path.insert(0,'tools'); import numpy as np, model3d as M, scipy.ndimage as nd
from PIL import Image,ImageDraw
def fig(m,a,t):
    md=M.Model(m); w=M.points(md,M.Moves(a),0); S=1000/67.; pic=M.draw(md,w,t,S,(-28,-6,28,70)); pic=pic[0] if isinstance(pic,tuple) else pic; ys,xs=np.where(pic[...,3]>128); return md,w,S,pic,ys.min(),ys.max()
def part(md,w,t,S,n): r=M.draw(md,w,t,S,(-28,-6,28,70),mark=n); return r[1]>.5
def widths(mask,A,B,n=9):
    A,B=np.array(A,float),np.array(B,float); d=(B-A)/np.hypot(*(B-A)); q=np.array((-d[1],d[0])); out=[]
    for i in range(n):
        c=A+(B-A)*(i+.5)/n; k=np.arange(-70,70); px=(c+k[:,None]*q).round().astype(int); v=mask[px[:,1].clip(0,mask.shape[0]-1),px[:,0].clip(0,mask.shape[1]-1)]; out.append(int(v.sum()))
    return out
if __name__=='__main__':
    o=Image.new('RGB',(1750,1000),(150,140,120)); X=0
    for m,a,t,names in ((37,3701,26,(('armR','4armR','handR'),('armL','4armL','handL'))),(38,3801,24,(('r up arm','r low arm','r hand'),('l up arm','l low arm','l hand')))):
        md,w,S,pic,y0,y1=fig(m,a,t); print(m,'height',y1-y0)
        for ns in names:
            for n in ns:
                k=part(md,w,t,S,n); ys,xs=np.where(k); p=np.c_[xs,ys].astype(float); c=p.mean(0); u,s,v=np.linalg.svd(p-c,full_matrices=False); e=(p-c)@v[0]; ax=v[0] if v[0][1]>0 else -v[0]; e=(p-c)@ax; print('  ',n,'from',(c+ax*e.min()).round(),'to',(c+ax*e.max()).round(),widths(k,c+ax*e.min(),c+ax*e.max()))
        f='marrak' if m==37 else 'sarra'; i=Image.fromarray(pic.clip(0,255).astype('uint8'),'RGBA').crop((0,y0,pic.shape[1],y1)); b=i.getbbox(); i=i.crop((b[0],0,b[2],520)); o.paste(i,(X,0),i); X+=i.width+10
        c=Image.open(f'build/folk/c_{f}_z.png').convert('RGB').crop((130 if m==38 else 180,44,600 if m==38 else 660,564)); o.paste(c,(X,0)); X+=c.width+20
    o.save('build/folk/look.png')
