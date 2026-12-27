"""The selection screen's frames of one loop beside the sprites."""
import sys; sys.path[:0]=['E:/development/qfg5-demake/build/hero']
import src
from PIL import Image, ImageDraw, ImageFont
loop=int(sys.argv[1]); out=sys.argv[2]; folder=sys.argv[3] if len(sys.argv)>3 else 'art/hero/'
f=ImageFont.truetype('arial.ttf',18); H=330; ims=[]
c=0
while True:
    try: p=Image.open(f'{folder}3-140-{loop}-{c}.png').convert('RGBA')
    except FileNotFoundError: break
    s=src.raw(3,140,loop,c).convert('RGBA'); ims.append((s,p)); c+=1
W=max(round(p.width*H/p.height) for s,p in ims)+12
O=Image.new('RGB',(W*len(ims),H*2+8),(88,120,70)); d=ImageDraw.Draw(O)
for i,(s,p) in enumerate(ims):
    q=s.resize((round(s.width*H/(s.height*1.2)),H),0); O.paste(q,(i*W+(W-q.width)//2,0),q)
    q=p.resize((round(p.width*H/p.height),H),Image.LANCZOS); O.paste(q,(i*W+(W-q.width)//2,H+8),q); d.text((i*W+4,2),str(i),fill='white',font=f)
O.save(out); print(len(ims),[s.size for s,p in ims][:3])
