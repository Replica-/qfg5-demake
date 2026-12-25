"""QFG2's sprites of a person's size -> contact sheets; and one by number."""
import struct,sys,numpy as np
from PIL import Image,ImageDraw
def every(want):
    out={}
    with open(r'D:\Games\Quest for glory 2/Qfg2vga.001','rb') as f:
        f.seek(29); i=-1
        while True:
            i+=1; b=f.read(2)
            if len(b)<2 or i>30000: break
            d=struct.unpack('<H',b)[0]
            if not d: continue
            if d>4: print('end',i,d); break
            w,h,n=struct.unpack('<HHI',f.read(8))
            if not want(i,w,h): f.seek(n,1); continue
            s,p,buf=f.read(n),0,bytearray()
            while p<n:
                c=struct.unpack_from('b',s,p)[0]; p+=1; c=0 if c==-128 else c
                if c<0: buf+=s[p:p+d]*(1-c); p+=d
                else: buf+=s[p:p+d*(c+1)]; p+=d*(c+1)
            if d==2:
                v=np.frombuffer(bytes(buf[:w*h*2]),'<u2').astype(int); rgb=np.stack([(v>>11)*255//31,(v>>5&63)*255//63,(v&31)*255//31],1)
            elif d in(3,4): rgb=np.frombuffer(bytes(buf[:w*h*d]),np.uint8).reshape(-1,d)[:,2::-1].astype(int)
            else: continue
            a=np.where((rgb[:,0]>247)&(rgb[:,1]<8)&(rgb[:,2]>247),0,255)
            out[i]=Image.fromarray(np.dstack([rgb.reshape(h,w,3),a.reshape(h,w)]).astype('uint8'))
    return out
if __name__=='__main__':
    T=every(lambda i,w,h:44<=h<=68 and 14<=w<=48); print(len(T),min(T),max(T))
    ks=sorted(T); keep=[k for j,k in enumerate(ks) if j%3==0 and (np.asarray(T[k])[...,3]>0).mean()<.85]; print(len(keep))
    C,W,H=32,60,146; R=8
    for q in range(0,len(keep),C*R):
        s=Image.new('RGB',(C*W,R*H),(108,132,96)); d=ImageDraw.Draw(s)
        for j,k in enumerate(keep[q:q+C*R]):
            im=T[k]; im=im.resize((round(im.width*1.5),round(im.height*1.8)),0); x,y=j%C*W,j//C*H; s.paste(im,(x+W//2-im.width//2,y+H-2-im.height),im); d.text((x+2,y),str(k),fill='white')
        s.save(f'build/folk/q2_{q//(C*R)}.png')
    print((len(keep)-1)//(C*R)+1,'sheets')
