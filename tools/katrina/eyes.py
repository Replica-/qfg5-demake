# Katrina's eyes in the two large pictures: dark brown irises, pupil, a small light, a firmer lash line
import numpy as np, os, shutil
from PIL import Image
D='D:/development/qfg5-demake/tools/katrina/'; B='D:/development/qfg5-demake/build/people/'
for s in ('front','side'):
    if not os.path.exists(B+'k_%s_pale.png'%s): shutil.copy(D+'katrina_%s.png'%s,B+'k_%s_pale.png'%s)
def disc(a,cx,cy,rx,ry,col,w,soft=.35,top=None):
    y,x=np.mgrid[:a.shape[0],:a.shape[1]]; r=np.hypot((x-cx)/rx,(y-cy)/ry); m=np.clip((1+soft/2-r)/soft,0,1)*w
    if top is not None: m*=np.clip((y-top)/2,0,1)
    a[:]=a*(1-m[...,None])+np.array(col,float)*m[...,None]
a=np.asarray(Image.open(B+'k_front_pale.png').convert('RGB')).astype(float).copy()
for cx,cy in ((380,182.5),(455.5,186)):
    disc(a,cx,cy,7.2,7.8,(74,44,32),.88,.4,cy-7); disc(a,cx,cy,3.6,4,(18,10,10),.9,.6); disc(a,cx-2.4,cy-3,1.6,1.6,(235,225,215),.75,.8)
    disc(a,cx,cy-7.5,13,2.4,(44,20,20),.55,.9)
Image.fromarray(a.clip(0,255).astype('uint8')).save(D+'katrina_front.png')
s=np.asarray(Image.open(B+'k_side_pale.png').convert('RGB')).astype(float).copy()
disc(s,820.5,146,4.2,6.2,(58,32,24),.9,.5,140); disc(s,822,146,2.2,3.4,(16,9,9),.85,.7); disc(s,821,143,1.3,1.3,(230,220,212),.6,.9)
disc(s,816,139.5,14,2.2,(44,20,20),.5,.9)
b=Image.fromarray(s.clip(0,255).astype('uint8')); b.save(D+'katrina_side.png')

S=Image.new('RGB',(1500,1050)); S.paste(Image.fromarray(a.astype('uint8')).crop((330,140,510,220)).resize((750,333),3),(0,0)); S.paste(b.crop((780,100,880,180)).resize((1500,1200),3).crop((0,0,1500,700)),(0,345)); S.save(B+'keyes.png')
