import sys,glob
from PIL import Image,ImageDraw,ImageFont
f=ImageFont.truetype('arial.ttf',26); C=[('Intro movie, now',Image.open('build/look/mov/t137.png')),('Menu, now',Image.open('art/title.png'))]
for k in sys.argv[2:]: C.append((k,Image.open(sorted(glob.glob(f'build/title/klein/{k}_*.png'))[-1])))
W=900; H=505; n=len(C); o=Image.new('RGB',(2*W+10,(n+1)//2*(H+36)),(30,30,30)); d=ImageDraw.Draw(o)
for i,(t,a) in enumerate(C):
    a=a.convert('RGB'); a=a.resize((W,round(a.height*W/a.width)),1); x,y=i%2*(W+10),i//2*(H+36); o.paste(a,(x,y+32)); d.text((x+6,y+2),t,font=f,fill=(255,255,255))
o.save(sys.argv[1])
