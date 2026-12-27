import sys,numpy as np
from PIL import Image,ImageDraw
K=open('build/klein/k290.txt').read().split(); a,b=int(sys.argv[2]),int(sys.argv[3]); K=K[a:b]; o=Image.new('RGB',(15*130,140*((len(K)+14)//15)),(205,90,205)); d=ImageDraw.Draw(o)
for i,k in enumerate(K):
    q=Image.open(f'build/klein/wc4/{k}.png').convert('RGBA'); u=np.asarray(q).astype(int); m=(u[...,0]>165)&(u[...,1]>115)&(u[...,2]<140)&(u[...,3]>200)&(u[...,0]-u[...,2]>70)&(u[...,0]-u[...,1]>14)&(u[...,1]>u[...,0]*.7)
    import scipy.ndimage as nd
    l,n=nd.label(nd.binary_opening(m,iterations=4))
    if n: y,x=map(int,nd.center_of_mass(l==1+int(np.argmax(nd.sum(m,l,range(1,n+1))))))
    else: y,x=80,q.width//2
    c=q.crop((x-65,y-60,x+65,y+72)).resize((128,130),1); o.paste(c,(i%15*130,i//15*140),c); d.text((i%15*130,i//15*140+128),k,fill=(255,255,255))
o.save(sys.argv[1])
