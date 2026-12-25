"""Before, after and original, large: chestpage.py out folder keys..."""
import sys,os; sys.path[:0]=['build/hero']; import src; from chestblend import place,B; from PIL import Image,ImageDraw
K=sys.argv[3:]; N=4; S=Image.new('RGB',(N*460,(len(K)+N-1)//N*190),(74,86,104)); d=ImageDraw.Draw(S)
for i,k in enumerate(K):
    q=src.raw(*map(int,k.split('-'))).convert('RGBA'); t,ox,oy=place(k); v=int(k.split('-')[1]); s=1.9 if v in src.BIG or v==140 else 1; x,y=i%N*460,i//N*190
    for j,f in enumerate((B+k+'.png',sys.argv[2]+k+'.png' if os.path.exists(sys.argv[2]+k+'.png') else 'art/hero/'+k+'.png',None)):
        a=Image.open(f).convert('RGBA') if f else q; m=3 if f else 0; fx,fy=a.width/(q.width+2*m),a.height/(q.height+2*m)
        c=a.crop((round((ox-1+m)*fx),round((oy+1*s+m)*fy),round((ox-1+16*s+m)*fx),round((oy+16*s+m)*fy))).resize((148,170),1 if f else 0); S.paste(c,(x+j*151,y+18),c)
    d.text((x+2,y+1),k+'  before / after / original',fill='yellow',font_size=13)
S.save(sys.argv[1])
