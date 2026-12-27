"""python build/hero/headpos.py [key...]: where head, neck opening, belt and feet lie across, in the original sprite and in the painting (sprite pixels); build/headpos.png lays them over each other"""
import sys; sys.path.insert(0,'build/hero'); import numpy as np, src; from PIL import Image,ImageDraw
G=(108,132,96); out=[]
for key in sys.argv[1:] or ['3-5-2-0','3-0-2-6']:
    s=src.raw(*map(int,key.split('-'))).convert('RGBA'); p=Image.open(f'art/hero/{key}.png').convert('RGBA'); s=s.crop(s.getbbox()); q=p.crop(p.getbbox()); k=q.height/s.height; kx=k/1.2; S=s.resize((round(s.width*kx),q.height),0); print(key,'sprite',s.size,'painting',q.size,'expected width',S.width,'px per sprite pixel',round(kx,2))
    def mid(im,a,b,f=None):
        z=np.asarray(im)[int(a*im.height):int(b*im.height)].astype(int); m=z[...,3]>128
        if f is not None: m&=f(z)
        r=[(np.nonzero(l)[0].min()+np.nonzero(l)[0].max())/2 for l in m if l.any()]; return round(float(np.median(r))/kx,2)
    skin=lambda z:(z[...,0]-z[...,2]>50)&(z[...,0]>150)
    for n,a,b,f in (('hair top',.01,.07,None),('head',.07,.15,None),('face/mouth',.13,.165,skin),('throat',.2,.24,skin),('belt',.42,.46,lambda z:z[...,:3].max(-1)<60),('buckle',.42,.47,lambda z:(z[...,0]-z[...,2]>50)&(z[...,0]>120)&(z[...,1]>90)),('thighs',.58,.66,None),('boots',.85,.99,None)):
        print(f'   {n:11}',*(mid(i,a,b,f) for i in (S,q)))
    w=max(S.width,q.width)+30; o=Image.new('RGB',(w*3,q.height+20),G); o.paste(S,(10,10),S); o.paste(q,(w+10,10),q); o.paste(S,(2*w+10,10),S); h=q.copy(); h.putalpha(h.getchannel('A').point(lambda v:v*.55)); o.paste(h,(2*w+10,10),h); d=ImageDraw.Draw(o)
    for i in range(3): d.line((i*w+10+S.width/2,0,i*w+10+S.width/2,o.height),fill=(255,0,0))
    out.append(o)
W=sum(o.width for o in out); z=Image.new('RGB',(W,max(o.height for o in out)),G); x=0
for o in out: z.paste(o,(x,0)); x+=o.width
z.save('build/headpos.png')
