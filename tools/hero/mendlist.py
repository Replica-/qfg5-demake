"""Repairs found by looking at every frame beside its original. Boxes are in the sprite's pixels.
s: the sprite itself, softened (hands that became blades or buckles, gaps in arms)   w: dark marks on a sleeve go   x: nothing there   r: red goes brown"""
import numpy as np, src, assemble as A; from PIL import Image; from scipy import ndimage as nd
L={(3,2,2,3):[('w',29,9,36.5,17)],(3,14,0,1):[('s',14.5,10,21,14.5)],(3,2,3,4):[('r',3,15,24,25)],(3,2,3,5):[('r',3,15,26,25)],(3,31,0,0):[('w',8,10,17,24)],(3,40,2,6):[('x',5,5,9.4,8.8)],
(3,43,2,4):[('s',4.5,1,11.5,8)],(3,35,2,0):[('s',41,6,51.5,8.6)],(3,35,2,1):[('s',35.5,6.7,48.5,9.4)],(3,43,0,8):[('s',18,10,25,16),('h',50,15,60,24)],
(4,49,0,2):[('s',20,15.5,31,21)],(4,49,0,3):[('s',21,15.5,32,21)],(4,49,0,4):[('s',24,15.5,41,21)],(4,49,0,5):[('s',23,15.5,39,22)],(4,49,0,6):[('s',20,16,32,22)],(4,49,4,0):[('s',5,13,13,19)],(4,49,4,2):[('s',2,18,8.5,23)]}
for i in range(6): L[3,33,0,i]=[('s',10,14,20.5,22.4)]     # the striped box
def boxes(key):
    if key in L: return L[key]
    if key[0]==4 and key[1] in (47,48) and key[2] in (0,6):     # the hand on the torch
        q=np.asarray(src.cel(*key)).astype(int); r,g,b,a=[q[...,i] for i in range(4)]; H,W=a.shape; m=(a>0)&(r>150)&(g>r*.55)&(g<r*.85)&(b>r*.28)&(b<r*.75); m[:15]=0; m[29:]=0; m[:,:int(W*.6)]=0
        ys,xs=np.nonzero(m); return [('s',xs.min()-.3,ys.min()-1.2,xs.max()+2,ys.max()+2)] if len(ys) else []
    return []
def mendlist(a,key):
    B=boxes(key)
    if not B: return a
    M=A.M; q=np.asarray(src.cel(*key)).astype(float); H,W=q.shape[:2]; h,w=a.shape[:2]; o=a.astype(float).copy(); fx,fy=w/(W+2*M),h/(H+2*M)
    up=lambda z:np.asarray(Image.fromarray(np.pad(z,M).astype('float32')).resize((w,h),Image.BICUBIC)); al=(q[...,3]>0).astype(float); X=np.arange(w)[None]/fx-M; Y=np.arange(h)[:,None]/fy-M
    for t,x0,y0,x1,y1 in B:
        e=.5; m=np.clip((X-x0)/e+.5,0,1)*np.clip((x1-X)/e+.5,0,1)*np.clip((Y-y0)/e+.5,0,1)*np.clip((y1-Y)/e+.5,0,1); r,g,b=o[...,0],o[...,1],o[...,2]
        if t=='h':     # the head of the next frame, lying the same way
            N=Image.open('art/hero/3-43-0-9.png').convert('RGBA'); s=src.cel(3,43,0,9); gx,gy=N.width/(s.width+2*M),N.height/(s.height+2*M); c=N.crop([int(v) for v in ((58.7+M)*gx,(11+M)*gy,(70+M)*gx,(19.6+M)*gy)]).resize((int(11.3*fx),int(8.6*fy)),Image.LANCZOS)
            o[...,3]*=1-m; T=Image.new('RGBA',(w,h)); T.paste(c,(int((49.6+M)*fx),int((15.1+M)*fy))); n=np.asarray(T).astype(float); k=n[...,3:]/255*np.clip((X-49.6)/.6,0,1)[...,None]; A0=o[...,3:]/255; na=k+A0*(1-k); o[...,:3]=(n[...,:3]*k+o[...,:3]*A0*(1-k))/np.maximum(na,1e-3); o[...,3:]=na*255
        elif t=='s':
            W1=nd.gaussian_filter(al,.55); c=np.stack([np.where(W1>.02,nd.gaussian_filter(q[...,i]*al,.55)/np.maximum(W1,.02),0) for i in range(3)],-1); far=nd.distance_transform_edt(al==0,return_distances=False,return_indices=True); c=np.where((al>0)[...,None],c,c[far[0],far[1]]); C=np.stack([np.asarray(Image.fromarray(np.pad(c[...,i],M,mode='edge').astype('float32')).resize((w,h),Image.BICUBIC)) for i in range(3)],-1)
            S=np.clip((nd.gaussian_filter(up(al),fx*.35)-.38)*4.5,0,1); d=nd.distance_transform_edt(S>.5); C=C*(.72+.28*np.clip(d/(fx*.9),0,1))[...,None]; k=m[...,None]; A0=o[...,3:]/255; A1=S[...,None]; na=A0*(1-k)+A1*k; o[...,:3]=(o[...,:3]*A0*(1-k)+C*A1*k)/np.maximum(na,1e-3); o[...,3:]=na*255
        elif t=='x': o[...,3]*=1-m
        else:
            if t=='w': bad=(m>.5)&(o[...,3]>200)&(o[...,:3].max(2)<165)&(r<g*1.25)&(nd.distance_transform_edt(o[...,3]>200)>2); bad=nd.binary_dilation(bad,iterations=3)&(m>.5); good=(o[...,:3].min(2)>170)&(o[...,3]>250)
            else: bad=(m>.5)&(r>g*2.1)&(r>70); bad=nd.binary_dilation(bad,iterations=2); good=(r>90)&(r<170)&(g>r*.5)&(g<r*.72)&(o[...,3]>250)
            if not bad.any() or not good.any(): continue
            i=nd.distance_transform_edt(~(good&~bad),return_distances=False,return_indices=True); f=nd.gaussian_filter(o[...,:3][i[0],i[1]],(2,2,0)); v=nd.gaussian_filter(bad.astype(float),1)[...,None]; o[...,:3]=o[...,:3]*(1-v)+f*v
    return o.clip(0,255).astype('uint8')
