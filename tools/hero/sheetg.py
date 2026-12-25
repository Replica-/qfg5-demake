"""Contact sheet of finished style G frames of the given sheets: sheetg.py out height sheets…  original small beside each"""
import sys,json; sys.path[:0]=['build/hero']; import src; from PIL import Image,ImageDraw
N={b[0]:b for b in json.load(open('build/hero/plan3.json'))['bodies']}; H=int(sys.argv[2]); W=1880; I=[]
import os
for s in sys.argv[3:]:
    for f in N[s][1]:
        k='-'.join(map(str,f[0])); p=f'art/hero/{k}.png'
        if not os.path.exists(p): continue
        a=Image.open(p); o=src.cel(*f[0]); q=Image.new('RGBA',(o.width+6,o.height+6)); q.paste(o,(3,3)); z=H/a.height; w=int(a.width*z); I.append((k,a.resize((w,H),Image.LANCZOS),q.resize((w//2,H//2),0)))
x=y=0; pos=[]
for k,a,o in I:
    w=a.width+o.width+6
    if x+w>W: x=0; y+=H+4
    pos.append((x,y)); x+=w
S=Image.new('RGB',(W,y+H+4),(74,86,104)); d=ImageDraw.Draw(S)
for (k,a,o),(x,y) in zip(I,pos): S.paste(a,(x,y),a); S.paste(o,(x+a.width,y+H//2),o); d.text((x+2,y+1),k,fill='yellow')
S.save(sys.argv[1]); print(S.size,len(I))
