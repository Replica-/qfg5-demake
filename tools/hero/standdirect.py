"""python build/hero/standdirect.py out.png label=picture...: whole figures side by side"""
import sys; from PIL import Image,ImageDraw,ImageFont
F=ImageFont.truetype('arial.ttf',30); G=(108,132,96); L=[a.split('=') for a in sys.argv[2:]]; o=Image.new('RGB',(560*len(L),1240),G); d=ImageDraw.Draw(o)
for n,(t,p) in enumerate(L):
    a=Image.open(p).convert('RGBA'); c=Image.new('RGB',a.size,G); c.paste(a,(0,0),a); c=c.crop((0,20,a.width,560)); c=c.resize((round(c.width*2.16),1168),1); o.paste(c.crop((max(0,(c.width-556)//2),0,min(c.width,(c.width+556)//2),1168)),(n*560+max(0,(556-c.width)//2),64)); d.text((n*560+280-d.textlength(t,font=F)/2,14),t,fill='white',font=F)
o.save(sys.argv[1])
