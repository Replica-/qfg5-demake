import sys; R='D:/development/qfg5-demake/'; sys.path[:0]=[R+'tools']
import numpy as np, model3d as M
from PIL import Image,ImageDraw
f=sys.argv[1] if len(sys.argv)>1 else 'c_sarra_Q'; md=M.Model(38); w=M.points(md,M.Moves(3801),0)
r=Image.fromarray(np.asarray(M.draw(md,w,24,40,(-14,6,17,40))).clip(0,255).astype('uint8'),'RGBA'); r=r.resize((900,int(r.height*900/r.width)))
b=(200,390,620,880); k=2.2; o=Image.new('RGB',(1840,1085),(150,140,120)); o.paste(r,(0,0),r); i=Image.open(R+f'build/folk/{f}.png').convert('RGB').crop(b).resize((924,1078),Image.LANCZOS); d=ImageDraw.Draw(i)
if len(sys.argv)<3:
    for x in range(220,620,20): d.line([((x-200)*k,0),((x-200)*k,1078)],fill=(255,255,255) if x%100==0 else (120,150,140)); x%40==0 and d.text(((x-200)*k+2,2),str(x),fill='white',font_size=14)
    for y in range(400,880,20): d.line([(0,(y-390)*k),(924,(y-390)*k)],fill=(255,255,255) if y%100==0 else (120,150,140)); d.text((2,(y-390)*k),str(y),fill='white',font_size=14)
o.paste(i,(910,0)); o.save(R+'build/folk/look.png')
