"""Heads of one frame for each direction: painting, painting with the sprite's edges, sprite; lines every sprite pixel. headsize.py out folder keys..."""
import sys,os; sys.path[:0]=['build/hero']; import src,numpy as np; from PIL import Image,ImageDraw; from chestblend import place
Z=26; K=sys.argv[3:]; N=2; CW,CH=13*Z,round(14*Z*1.2); S=Image.new('RGB',(N*(3*CW+24),((len(K)+1)//N)*(CH+22)),(74,86,104)); d=ImageDraw.Draw(S)
for i,k in enumerate(K):
    q=src.raw(*map(int,k.split('-'))).convert('RGBA'); p=Image.new('RGBA',(q.width+6,q.height+6)); p.paste(q,(3,3)); t,ox,oy=place(k); a=Image.open(sys.argv[2]+k+'.png').convert('RGBA'); x,y=i%N*(3*CW+24),i//N*(CH+22)+20; x0,y0=ox+2,oy+2
    c=lambda im,f:im.crop((round(x0*im.width/p.width),round(y0*im.height/p.height),round((x0+13)*im.width/p.width),round((y0+14)*im.height/p.height))).resize((CW,CH),f)
    A,P=c(a,1),c(p,0); S.paste(A,(x,y),A); S.paste(P,(x+CW*2,y),P); m=A.copy(); S.paste(Image.blend(Image.new('RGB',m.size),Image.new('RGB',m.size),0),(x+CW,y)); S.paste(A,(x+CW,y),A); h=P.copy(); h.putalpha(h.getchannel('A').point(lambda v:v*120//255)); S.paste(h,(x+CW,y),h)
    for r in range(15):
        yy=y+round(r*Z*1.2); d.line((x,yy,x+3*CW,yy),fill=(150,160,175) if r%5 else (0,230,230)); d.text((x+3*CW+2,yy-6),str(r),fill='cyan',font_size=12)
    d.text((x+3,y-17),f'{k}  {t}',fill='yellow',font_size=15)
S.save(sys.argv[1]); print(S.size)
