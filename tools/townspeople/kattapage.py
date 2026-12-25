"""Both kattas beside QFG5's figures at the same height -> kattas_vs.png"""
import sys; sys.path.insert(0,'tools'); import numpy as np, model3d as M; from PIL import Image,ImageDraw
BG=(150,140,120); H=860; o=Image.new('RGB',(2260,1480),BG); d=ImageDraw.Draw(o); x=30
def fig(m,a,t):
    md=M.Model(m); w=M.points(md,M.Moves(a),0); r=M.draw(md,w,t,14,(-32,-6,34,70)); r=r[0] if isinstance(r,tuple) else r; r=r.clip(0,255).astype('uint8')[...,:3]
    k=(r.astype(int).sum(2)>0)*255; i=Image.fromarray(np.dstack([r,k]).astype('uint8')); return i.crop(i.getbbox())
low=30
for m,a,t,n,cuts in ((37,3701,26,'Marrak',(.10,.56)),(38,3801,24,'Sarra',(.0,.46))):
    for who,i in (('QFG5',fig(m,a,t)),('ours',Image.open(f'art/hero/10-{m}-0-0.png'))):
        i=i.crop(i.getbbox()); k=H/i.height; j=i.resize((round(i.width*k),H),Image.LANCZOS); o.paste(j,(x,50),j); d.text((x+j.width//2-60,8),f'{n}, {who}',fill='white',font_size=30); x+=j.width+30
        c=i.crop((0,int(i.height*cuts[0]),i.width,int(i.height*cuts[1]))); c=c.crop(c.getbbox()); z=min(690/c.height,515/c.width); c=c.resize((round(c.width*z),round(c.height*z)),Image.LANCZOS); o.paste(c,(low,950),c); low+=535
print(x,low); o.save('build/folk/kattas_vs.png')
