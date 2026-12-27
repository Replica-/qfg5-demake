"""python build/hero/neckzoom.py out.png label=picture...: chin, throat and collar large; the red line goes down from the middle of his mouth"""
import sys,numpy as np; from PIL import Image,ImageDraw,ImageFont
F=ImageFont.truetype('arial.ttf',28); G=(108,132,96); L=[a.split('=') for a in sys.argv[2:]]; o=Image.new('RGB',(640*len(L),900),G); d=ImageDraw.Draw(o)
for n,a in enumerate(L):
    i=Image.open(a[1]).convert('RGBA'); c=Image.new('RGB',i.size,G); c.paste(i,(0,0),i); o.paste(c.crop((60,75,168,215)).resize((648,840),3),(n*640,60)); d.text((n*640+320-d.textlength(a[0],font=F)/2,14),a[0],fill='white',font=F)
    x=n*640+(121.7-float(a[2])-60)*6; d.line((x,60,x,900),fill=(255,0,0))
    for q in range(80,215,10): d.line((n*640,60+(q-75)*6,n*640+12,60+(q-75)*6),fill='white'); d.text((n*640+14,50+(q-75)*6),str(q),fill='white')
o.save(sys.argv[1])
