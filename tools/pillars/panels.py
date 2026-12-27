import sys; sys.path.insert(0,'E:/development/qfg5-demake/tools'); import people
from PIL import Image,ImageDraw
import numpy as np
o=Image.new('RGB',(1900,1250),(60,90,60)); d=ImageDraw.Draw(o); y=4
for v in (553,550,552,551):
    pal,loops,first=people.sci_view(3,v); x=4; tall=0
    for l,(m,cs) in enumerate(loops):
        if v==553 and l>1: break
        for n,(w,h,dx,dy,skip,px) in enumerate(cs):
            a=np.array(pal,np.uint8)[np.frombuffer(px,np.uint8).reshape(h,w)]; A=np.where(np.frombuffer(px,np.uint8).reshape(h,w)==skip,0,255).astype(np.uint8)
            i=Image.fromarray(np.dstack([a,A])); i=i.transpose(0) if m else i
            i.save(f'build/panel_{v}-{l}-{n}.png'); print(v,l,n,w,h,'mirror' if m else '')
            k=3; j=i.resize((w*k,round(h*k*1.2)),0)
            if x+j.width>1895: x=4; y+=tall+16; tall=0
            d.text((x,y),f'{v}-{l}-{n}'); o.paste(j,(x,y+11),j); x+=j.width+6; tall=max(tall,j.height)
    y+=tall+18
o.save('build/folk/rest/h.png')
