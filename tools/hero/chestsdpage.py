"""python build/hero/chestsdpage.py folder out.png: every take of chestsd.py beside what is there"""
import sys,glob,os
from PIL import Image,ImageDraw
D=sys.argv[1]+'/'; fs=glob.glob(D+'*.png'); ks=sorted({os.path.basename(f).split('_')[0] for f in fs},reverse=True); ts=sorted({os.path.basename(f)[:-4].split('_',1)[1] for f in fs}); o=Image.new('RGB',((len(ts)+1)*300,len(ks)*330),(70,110,150)); d=ImageDraw.Draw(o)
for j,k in enumerate(ks):
    for i,t in enumerate(['now']+ts):
        f=f'art/hero/{k}.png' if t=='now' else f'{D}{k}_{t}.png'
        if not os.path.exists(f): continue
        im=Image.open(f).convert('RGBA'); c=im.crop((0,int(im.height*.14),im.width,int(im.height*.5))); s=min(296/c.width,310/c.height); c=c.resize((int(c.width*s),int(c.height*s)),Image.LANCZOS); o.paste(c,(i*300,j*330+16),c); d.text((i*300+4,j*330+2),f'{k}  '+('now' if t=='now' else f'{i}: {t}'),fill='white')
o.save(sys.argv[2])
