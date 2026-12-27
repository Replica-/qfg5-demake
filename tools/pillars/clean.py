"""Takes the painter's stray warriors off the hero panel: its right column mirrored to the left, marble from the enemy panel."""
from PIL import Image,ImageDraw,ImageFilter
import json
R='E:/development/qfg5-demake/'; AT=json.load(open(R+'build/pillars/at.json')); KX,KY=8,9.6
for s,o in ((6,2),(11,1)):
    a=Image.open(R+f'build/folk/rest/pillars_{s}_00001_.png').convert('RGB').resize((1536,1024),Image.LANCZOS)
    X,Y,w,h=AT['hero']; EX,EY=AT['enemy'][:2]
    def lay(p,x,y):
        m=Image.new('L',p.size,0); ImageDraw.Draw(m).rectangle([5,5,p.width-6,p.height-6],fill=255); a.paste(p,(x,y),m.filter(ImageFilter.GaussianBlur(3)))
    y0,y1=round(2.6*KY),round(13.6*KY); p=a.crop((EX+72,EY+y0,EX+72+round(66*KX),EY+y1)); lay(p,X+56,Y+y0)
    p=a.crop((EX+60,EY+y0,EX+60+round(17*KX),EY+round(24*KY))); lay(p,X+56,Y+y0)
    q=a.crop((X+round(w*KX)-62,Y,X+round(w*KX),Y+round(h*KY))) if s==6 else None
    if q: a.paste(q.transpose(0),(X,Y))
    else:   # both upper corners were covered: the enemy panel's capitals
        for x,e in ((X,EX),(X+round(w*KX)-76,EX+672-76)): a.paste(a.crop((e,EY,e+76,EY+round(14*KY))),(x,Y))
    a.save(R+f'build/pillars/clean_{o}.png')
