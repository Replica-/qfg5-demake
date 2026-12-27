"""shoulders.py: all front walking and running frames and the standing one, as installed -> build/shoulders.png"""
from PIL import Image, ImageDraw
R='E:/development/qfg5-demake/'; ks=['3-5-2-0']+[f'3-0-2-{i}' for i in range(8)]+[f'3-1-2-{i}' for i in range(5)]; W=300; H=350
o=Image.new('RGB',(7*W,2*H),(70,110,150)); d=ImageDraw.Draw(o)
for i,k in enumerate(ks):
    im=Image.open(R+'dist/hero/'+k+'.png').convert('RGBA'); c=im.crop((0,int(im.height*.1),im.width,int(im.height*.55))); s=min(W/c.width,(H-16)/c.height); c=c.resize((int(c.width*s),int(c.height*s)),Image.LANCZOS); o.paste(c,(i%7*W+(W-c.width)//2,i//7*H+16),c); d.text((i%7*W+3,i//7*H+2),k,fill='white')
o.save(R+'build/shoulders.png')
