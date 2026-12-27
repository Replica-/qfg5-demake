# sprite, before, after on one page. g4.py out folder first last
import sys; sys.path[:0]=['build/hero','tools/hero']
import numpy as np, src
from PIL import Image,ImageDraw
out,fo,a,b=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]); K=open('build/klein/fight/backs.txt').read().split()[a:b]; BG=(150,140,128); cw,ch=330,400; N=2; o=Image.new('RGB',(cw*3*N,ch*-(-len(K)//N)),BG); d=ImageDraw.Draw(o)
for i,k in enumerate(K):
    x,y=i%N*cw*3,i//N*ch; s=Image.fromarray(np.asarray(src.raw(*map(int,k.split('-')))).astype('uint8')).convert('RGBA'); w,h=s.size; S=Image.new('RGBA',((w+6)*8,round((h+6)*9.6))); s=s.resize((w*8,round(h*9.6)),0); S.paste(s,(24,29),s)
    for j,p in enumerate((S,Image.open(f'build/hero/before_leather/{k}.png').convert('RGBA'),Image.open(f'{fo}/{k}.png').convert('RGBA'))): p=p.resize(S.size,1); z=min((cw-4)/p.width,(ch-4)/p.height); p=p.resize((int(p.width*z),int(p.height*z)),1); o.paste(p,(x+j*cw,y),p)
    d.text((x+4,y+ch-16),k)
o.save(out)
