import sys; R='E:/development/qfg5-demake/'; sys.path[:0]=[R+'tools',R+'build/folk']
import numpy as np, model3d as M, castcut as C
from PIL import Image,ImageDraw
_,model,anim,_,_=C.USE['marrak']; md=M.Model(model); w=M.points(md,M.Moves(anim),0); p=np.concatenate(w); print('heights',p[:,2].min(),p[:,2].max(),anim)
z0,z1=p[:,2].min(),p[:,2].max(); h=z1-z0
def fig(box,k,mark=None):
    r=M.draw(md,w,26,k,box,mark=mark); return r
r,t=fig((-h*.4,z0-1,h*.4,z1+1),900/h,'tail'); full=Image.fromarray(np.asarray(r).clip(0,255).astype('uint8'),'RGBA'); t=np.asarray(t); t=t>0 if t.ndim==2 else t.max(2)>0; ys,xs=np.nonzero(t); print('tail visible',len(xs),(xs.min(),ys.min(),xs.max(),ys.max()) if len(xs) else '','figure',full.getbbox())
head=Image.fromarray(np.asarray(fig((-h*.14,z1-h*.22,h*.14,z1+.5),3000/h)).clip(0,255).astype('uint8'),'RGBA')
o=Image.new('RGB',(1950,1000),(150,140,120)); f=full.crop(full.getbbox()); f.thumbnail((620,980)); o.paste(f,(0,10),f); head.thumbnail((620,620)); o.paste(head,(560,0),head)
i=Image.open(R+'build/folk/c_marrak_y.png').convert('RGB').crop((280,30,480,240)).resize((720,756),Image.LANCZOS); d=ImageDraw.Draw(i)
for x in range(300,480,20): d.line([((x-280)*3.6,0),((x-280)*3.6,756)],fill=(200,200,200)); d.text(((x-280)*3.6+2,2),str(x),fill='white',font_size=14)
for y in range(40,240,20): d.line([(0,(y-30)*3.6),(720,(y-30)*3.6)],fill=(200,200,200)); d.text((2,(y-30)*3.6),str(y),fill='white',font_size=14)
o.paste(i,(1220,0)); b=Image.open(R+'build/folk/c_marrak_y.png').convert('RGB').crop((190,440,640,1060)).resize((260,358),Image.LANCZOS); o.paste(b,(880,630)); o.save(R+'build/folk/look.png')
