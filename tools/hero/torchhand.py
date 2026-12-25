"""The frames in which the hero was off: the torch and the hand on it when he is turned to our right (4-47-4, 4-48-4; taken from his
side view 4-47-0), and hands lost before his chest. Always from the copies in build/folk/t."""
import sys; sys.path[:0]=['build/hero']; import src,numpy as np
from PIL import Image; from scipy import ndimage as nd
T='build/folk/t/'; O='art/hero/'; M=3
def load(k): return np.asarray(Image.open(T+k+'.png').convert('RGBA')).astype(float)
def scale(k,a): s=src.raw(*map(int,k.split('-'))); return a.shape[1]/(s.width+2*M),a.shape[0]/(s.height+2*M)
def grid(k,a): fx,fy=scale(k,a); return (np.arange(a.shape[1])[None]+.5)/fx-M,(np.arange(a.shape[0])[:,None]+.5)/fy-M
def save(k,a):
    im=Image.fromarray(a.clip(0,255).astype('uint8')); s=src.raw(*map(int,k.split('-'))); im.save(O+k+'.png')
def lay(a,k,n,nk,at,to,mask,flip=False):
    """Part of picture nk (mask in its sprite pixels round the point at) on picture k with that point at to."""
    X,Y=grid(k,a); fx,fy=scale(nk,n); U=(to[0]-X if flip else X-to[0])+at[0]; V=Y-to[1]+at[1]; U,V=np.broadcast_arrays(U,V); c=[(V+M)*fy-.5,(U+M)*fx-.5]; pre=n[...,:3]*n[...,3:]/255
    al=nd.map_coordinates(n[...,3],c,order=1)/255; p=np.dstack([nd.map_coordinates(pre[...,i],c,order=1) for i in range(3)]); m=mask(U-at[0],V-at[1],p/np.maximum(al,.02)[...,None])*1.; ka=(al*m)[...,None]; A=a[...,3:]/255; na=ka+A*(1-ka)
    o=a.copy(); o[...,:3]=(p*m[...,None]+a[...,:3]*A*(1-ka))/np.maximum(na,1e-3); o[...,3:]=na*255; return o
box=lambda x0,y0,x1,y1,e=.5: (lambda U,V: np.clip((U-x0)/e+.5,0,1)*np.clip((x1-U)/e+.5,0,1)*np.clip((V-y0)/e+.5,0,1)*np.clip((y1-V)/e+.5,0,1))
def heal(a,bad,good):
    i=nd.distance_transform_edt(~(good&~bad),return_distances=False,return_indices=True); f=nd.gaussian_filter(a[...,:3][i[0],i[1]],(3,3,0)); w=nd.gaussian_filter(bad.astype(float),1.5)[...,None]; o=a.copy(); o[...,:3]=a[...,:3]*(1-w)+f*w; return o
#   frame: stick x, middle row of the hand
AT={'4-47-4-0':(10.5,22),'4-47-4-1':(12.3,24.4),'4-47-4-2':(8.5,26.6),'4-47-4-3':(7.4,26.6),'4-47-4-4':(11.3,23),'4-47-4-5':(7.4,26.6),'4-47-4-6':(9.4,26.6),'4-47-4-7':(13.4,25),'4-48-4-0':(11,21),'4-48-4-1':(11,21),'4-48-4-2':(11,21)}
FROM=[('4-47-0-0',(25.2,22)),('4-47-0-1',(23.4,21)),('4-47-0-6',(17.4,20)),('4-47-0-5',(19.6,20))]
if __name__=='__main__':
    for j,(k,to) in enumerate(AT.items()):
        a=load(k); X,Y=grid(k,a); r,g,b,al=[a[...,i] for i in range(4)]
        green=(g>r*1.04)&(g>b*1.02)&(g>45)&(Y<to[1]+1)&(np.abs(X-to[0])<7); green=nd.binary_dilation(green,iterations=4)&(al>40); body=(al>200)&(g<r*.98); a=heal(a,green,body)          # the old glow goes
        nk,at=FROM[j%4]; n=load(nk)
        def mask(U,V,c):
            r,g,b=c[...,0],c[...,1],c[...,2]; dark=c.max(2)<92; fire=(g>r*1.03)&(g>70); skin=(r>g*1.12)&(r>95)
            return box(-3.6,-14,4,-1.6)(U,V)*np.maximum(fire,dark)*(V<1)+box(-1.9,-1.8,3,2.1)(U,V)*(skin|dark)*1.+box(-1.3,1.9,1.6,6)(U,V)*dark
        save(k,lay(a,k,n,nk,at,to,lambda U,V,c: nd.gaussian_filter(np.clip(mask(U,V,c),0,1),.8)))
