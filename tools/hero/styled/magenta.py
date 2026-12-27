import sys
from PIL import Image
o=Image.new('RGB',(1800,1400),(205,90,205)); x=y=H=0
for k in sys.argv[2:]:
    a=Image.open(k if '/' in k else f'art/hero/d/{k}.png'); a=a.crop(a.getbbox())
    if x+a.width>1800: x=0;y+=H+4;H=0
    o.paste(a,(x,y),a); x+=a.width+6; H=max(H,a.height)
o.crop((0,0,1800,min(1400,y+H))).save(sys.argv[1])
