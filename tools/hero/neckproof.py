"""python build/hero/neckproof.py: measures where neck, V and mouth lie at the start and now; build/neckflip.gif flips between the two, build/neckproof.png has them one above the other"""
import numpy as np; from PIL import Image,ImageDraw,ImageFont
F=ImageFont.truetype('arial.ttf',30); G=(108,132,96); S,N='build/hero/before_standvest/pecs.png','dist/hero/3-5-2-0.png'; A=[np.asarray(Image.open(p).convert('RGBA')).astype(int) for p in (S,N)]
def shift(y0,y1,x0,x1):
    r=A[0][y0:y1,x0:x1,:3]; return min(range(0,30),key=lambda d:np.abs(r-A[1][y0:y1,x0-d:x1-d,:3]).mean())
for n,b in (('mouth',(90,103,108,135)),('throat',(118,132,102,132)),('open chest',(140,175,100,135)),('point of the V',(185,203,108,133)),('belly leather',(212,232,108,132)),('buckle',(243,262,106,134)),('boots',(480,540,70,160))): print(f'{n:16} moved left by',shift(*b),'pixels')
def pic(p,t):
    i=Image.open(p).convert('RGBA'); c=Image.new('RGB',i.size,G); c.paste(i,(0,0),i); c=c.crop((45,85,195,250)).resize((900,990),3); o=Image.new('RGB',(900,1050),G); o.paste(c,(0,60)); d=ImageDraw.Draw(o); d.text((20,14),t,fill='white',font=F)
    for q in range(50,195,10): d.line(((q-45)*6,60,(q-45)*6,1050),fill=(225,225,225) if q%50 else (255,0,0))
    return o
a,b=pic(S,'Before any moves'),pic(N,"Now, the game's own file"); a.save('build/neckflip.gif',save_all=True,append_images=[b],duration=1000,loop=0); o=Image.new('RGB',(1810,1050)); o.paste(a,(0,0)); o.paste(b,(910,0)); o.save('build/neckproof.png')
