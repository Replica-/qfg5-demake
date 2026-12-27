"""Upper bodies of sneaking sideways, painting beside sprite, with the sprite's grid numbers: sidepage.py out folder keys..."""
import sys; sys.path[:0]=['build/hero']; import src; from PIL import Image,ImageDraw
K=sys.argv[3:]; Z=13; N=2; CW=44*Z; CH=round(27*Z*1.2); S=Image.new('RGB',(N*(2*CW+20),((len(K)+1)//N)*(CH+22)),(74,86,104)); d=ImageDraw.Draw(S)
for i,k in enumerate(K):
    q=src.raw(*map(int,k.split('-'))).convert('RGBA'); p=Image.new('RGBA',(q.width+6,q.height+6)); p.paste(q,(3,3)); a=Image.open(sys.argv[2]+k+'.png').convert('RGBA'); x,y=i%N*(2*CW+20),i//N*(CH+22)+18
    for j,(im,f) in enumerate(((a,1),(p,0))):
        im=im.resize((p.width*Z,round(p.height*Z*1.2)),f).crop((0,0,CW,CH)); S.paste(im,(x+j*CW,y),im)
    d.text((x+3,y-16),f'{k}  {p.size}',fill='yellow',font_size=14)
    for c in range(0,44,5): d.text((x+CW+c*Z,y),str(c),fill='cyan',font_size=11)
    for r in range(0,27,5): d.text((x+CW-14,y+r*Z*1.2),str(r),fill='cyan',font_size=11)
S.save(sys.argv[1]); print(S.size)
