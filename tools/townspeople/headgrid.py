import sys; R='D:/development/qfg5-demake/'; sys.path[:0]=[R+'tools']
import numpy as np, model3d as M
from PIL import Image,ImageDraw
f=sys.argv[1] if len(sys.argv)>1 else 'c_sarra_R'; md=M.Model(38); w=M.points(md,M.Moves(3801),0); o=Image.new('RGB',(1900,1010),(150,140,120))
for t,b,X,Y,s in ((24,(-8,53,8,69),0,0,560),(0,(-8,53,8,69),570,0,430),(80,(-8,53,8,69),570,440,430)):
    r=Image.fromarray(np.asarray(M.draw(md,w,t,50,b)).clip(0,255).astype('uint8'),'RGBA').resize((s,s)); o.paste(r,(X,Y),r)
p=Image.open(R+'build/folk/port38.png').convert('RGB'); o.paste(p.resize((400,int(p.height*400/p.width)),Image.BICUBIC),(0,570))
b=(250,20,450,230); k=4.4; i=Image.open(R+f'build/folk/{f}.png').convert('RGB').crop(b).resize((880,924),Image.LANCZOS); d=ImageDraw.Draw(i)
if len(sys.argv)<3:
    for x in range(260,450,20): d.line([((x-250)*k,0),((x-250)*k,924)],fill=(200,200,200)); d.text(((x-250)*k+2,2),str(x),fill='white',font_size=15)
    for y in range(40,230,20): d.line([(0,(y-20)*k),(880,(y-20)*k)],fill=(200,200,200)); d.text((2,(y-20)*k),str(y),fill='white',font_size=15)
o.paste(i,(1010,0)); o.save(R+'build/folk/look.png')
