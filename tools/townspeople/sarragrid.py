import sys; R='E:/development/qfg5-demake/'; sys.path[:0]=[R+'tools']
import numpy as np, model3d as M
from PIL import Image,ImageDraw
f=sys.argv[1] if len(sys.argv)>1 else 'c_sarra_P'
md=M.Model(38); w=M.points(md,M.Moves(3801),0); r=M.draw(md,w,24,40,(-12,31,14,60)); a=Image.fromarray(np.asarray(r).clip(0,255).astype('uint8'),'RGBA'); a=a.resize((900,int(a.height*900/a.width)))
b=(230,190,490,480); k=3.6; o=Image.new('RGB',(1860,1050),(150,140,120)); o.paste(a,(0,0),a)
i=Image.open(R+f'build/folk/{f}.png').convert('RGB').crop(b).resize((int(260*k),int(290*k)),Image.LANCZOS); d=ImageDraw.Draw(i)
if len(sys.argv)<3:
    for x in range(240,490,20): d.line([((x-230)*k,0),((x-230)*k,1044)],fill=(255,255,255) if x%100==0 else (150,150,150)); d.text(((x-230)*k+2,2),str(x),fill='white',font_size=14)
    for y in range(200,480,20): d.line([(0,(y-190)*k),(936,(y-190)*k)],fill=(255,255,255) if y%100==0 else (150,150,150)); d.text((2,(y-190)*k),str(y),fill='white',font_size=14)
o.paste(i,(915,0)); o.save(R+'build/folk/look.png')
