"""All twelve swimming frames whole, lying as the game shows them, on a ground that shows up leftovers. swimwhole.py [tilt] [r,g,b] -> build/swimwhole_a.png, _b.png"""
import sys
from PIL import Image, ImageDraw
R='E:/development/qfg5-demake/'; T=sys.argv[1] if len(sys.argv)>1 else '0'; bg=tuple(int(v) for v in sys.argv[2].split(',')) if len(sys.argv)>2 else (200,40,160)
for tag,ns in (('a',range(6)),('b',range(6,12))):
    o=Image.new('RGB',(3*648,2*528),bg); d=ImageDraw.Draw(o)
    for i,n in enumerate(ns):
        im=Image.open(R+f'art/hero/5-{T}-0-{n}.png').convert('RGBA').rotate(-90,expand=True); im=im.resize((648,528),Image.LANCZOS); o.paste(im,(i%3*648,i//3*528),im); d.text((i%3*648+6,i//3*528+4),str(n),fill='white')
    o.save(R+f'build/swimwhole_{tag}.png')
