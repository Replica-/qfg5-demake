"""vestpage.py out.png keys...: upper body of each frame, before (build/hero/before_buckle) and now, large."""
import sys,os; from PIL import Image, ImageDraw
R='E:/development/qfg5-demake/'; out=sys.argv[1]; ks=sys.argv[2:]; W=420; H=520
o=Image.new('RGB',(len(ks)*W,2*H),(70,110,150)); d=ImageDraw.Draw(o)
for i,k in enumerate(ks):
    for j,f in enumerate((R+'build/hero/before_buckle/',R+'art/hero/')):
        p=f+k+'.png'
        if not os.path.exists(p): p=R+'art/hero/'+k+'.png'
        im=Image.open(p).convert('RGBA'); c=im.crop((0,int(im.height*.12),im.width,int(im.height*.6))); s=min(W/c.width,(H-16)/c.height); c=c.resize((int(c.width*s),int(c.height*s)),Image.LANCZOS); o.paste(c,(i*W,j*H+16),c)
    d.text((i*W+4,2),k+'  before / now below',fill='white')
o.save(R+out)
