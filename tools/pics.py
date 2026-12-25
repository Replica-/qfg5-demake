"""Pictures of Quest for Glory III, and its base palette; the hero tools use `g` and `base`."""
import sys,struct; sys.path.insert(0,'tools')
import sci
from PIL import Image
g=sci.Game(r'D:\Games\Quest for Glory 3'); base=sci.palette(g.read(sci.PALETTE,999))
def pic(n):
    d=g.read(1,n); c=struct.unpack_from('<I',d,32)[0]; po=struct.unpack_from('<I',d,28)[0]
    w,h,dx,dy,skip,comp=struct.unpack_from('<HHhhBB',d,c); s,lit=struct.unpack_from('<II',d,c+24)
    px=bytearray()
    if not comp: px=d[s:s+w*h]
    else:
        while len(px)<w*h:
            n_=d[s]; s+=1
            if n_&0x80:
                if n_&0x40: px+=bytes([skip])*(n_&63)
                else: px+=bytes([d[lit]])*(n_&63); lit+=1
            else: px+=d[lit:lit+n_]; lit+=n_
    pal=sci.palette(d[po:],base) if po else base
    im=Image.new('RGB',(w,h)); im.putdata([pal[b] for b in px[:w*h]]); return im
