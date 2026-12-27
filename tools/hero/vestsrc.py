"""vestsrc.py: the vest of some frames in every version kept -> build/vestsrc.png"""
import os; from PIL import Image, ImageDraw
R='E:/development/qfg5-demake/'; ks='3-5-2-0 3-0-2-0 3-0-2-5 3-1-2-1 3-5-4-0 3-5-3-0 3-5-0-0 3-4-2-0 3-0-4-4'.split(); W=230; H=270
ds=['build/hero/before_cuirass/','build/hero/cu/out/','build/hero/before_buckle/','art/hero/']
o=Image.new('RGB',(len(ks)*W,len(ds)*H),(70,110,150)); d=ImageDraw.Draw(o)
for i,k in enumerate(ks):
    for j,f in enumerate(ds):
        d.text((i*W+3,j*H+1),k+' '+f[-14:],fill='white'); p=R+f+k+'.png'
        if not os.path.exists(p): continue
        im=Image.open(p).convert('RGBA'); c=im.crop((0,int(im.height*.16),im.width,int(im.height*.56))); s=min(W/c.width,(H-14)/c.height); c=c.resize((int(c.width*s),int(c.height*s)),Image.LANCZOS); o.paste(c,(i*W,j*H+14),c)
o.save(R+'build/vestsrc.png')
