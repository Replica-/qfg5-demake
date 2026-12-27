"""python build/hero/pecpage.py: build/pecs.png, the strengths of pecs.py beside the frame in use and the walking frame"""
from PIL import Image,ImageDraw,ImageFont
F=ImageFont.truetype('arial.ttf',32); G=(108,132,96); L=[('Now','art/hero/3-5-2-0.png'),('A  light','build/_pecA.png'),('B  medium','build/_pecB.png'),('C  strong','build/_pecC.png'),('Your walking frame','art/hero/3-0-2-6.png')]
o=Image.new('RGB',(500*5,1250),G); d=ImageDraw.Draw(o)
for n,(t,p) in enumerate(L):
    a=Image.open(p).convert('RGBA'); c=Image.new('RGB',a.size,G); c.paste(a,(0,0),a); x=132 if n==4 else 119
    d.text((n*500+250-d.textlength(t,font=F)/2,10),t,fill='white',font=F); o.paste(c.crop((x-88,95,x+88,310)).resize((492,602),3),(n*500+4,60)); q=c.crop((x-119,20,x+119,560)); o.paste(q,(n*500+131,690))
o.save('build/pecs.png')
