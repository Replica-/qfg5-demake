"""gappage.py out.png keys...: sprite above, picture in art/hero below, upper body large."""
import sys; sys.path[:0]=['E:/development/qfg5-demake/build/hero']
import src; from PIL import Image, ImageDraw
R='E:/development/qfg5-demake/'; ks=sys.argv[2:]; W=330; H=360
o=Image.new('RGB',(len(ks)*W,2*H),(200,60,200)); d=ImageDraw.Draw(o)
for i,k in enumerate(ks):
    a=Image.open(R+'art/hero/'+k+'.png').convert('RGBA'); s=src.raw(*map(int,k.split('-'))).convert('RGBA'); t=Image.new('RGBA',(s.width+6,s.height+6)); t.paste(s,(3,3)); t=t.resize(a.size,Image.NEAREST)
    for j,im in enumerate((t,a)):
        c=im.crop((0,0,im.width,int(im.height*.55))); z=min(W/c.width,(H-14)/c.height); c=c.resize((int(c.width*z),int(c.height*z)),Image.LANCZOS if j else 0); o.paste(c,(i*W,j*H+14),c)
    d.text((i*W+3,1),f'{k} {a.size} x{z:.2f}',fill='white')
o.save(R+out) if (out:=sys.argv[1]) else 0
