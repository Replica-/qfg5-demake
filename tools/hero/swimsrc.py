"""The swimmer's sprites: QFG4 view 17, loops 0 to 5, and the painted 4-17-0 frames below them."""
import sys; sys.path[:0]=['build/hero']
import frames as F, numpy as np
from PIL import Image
pal,L=F.view(4,17); P=np.array(pal)[:, :3] if np.array(pal).ndim==2 else None
O=Image.new('RGB',(1800,1500),(108,132,96)); y=0
for l in range(6):
    m,cs=L[l]; x=0
    for k,c in enumerate(cs):
        w,h,dx,dy,skip,px=c[:6]; a=np.frombuffer(px,np.uint8).reshape(h,w); rgb=np.array([pal[i][:3] for i in range(256)],np.uint8)[a]; rgb[a==skip]=(108,132,96)
        im=Image.fromarray(rgb).resize((w*3,int(h*3.6)),Image.NEAREST); O.paste(im,(x,y)); x+=im.width+10
    y+=230
x=0
for k in range(6):
    im=Image.open(f'art/hero/4-17-0-{k}.png').convert('RGBA'); im=im.resize((im.width*220//im.height,220)); O.paste(im,(x,y),im); x+=im.width+10
O.crop((0,0,1800,y+230)).save('build/swimsrc.png'); print(len(L[0][1]), len(L[2][1]))
