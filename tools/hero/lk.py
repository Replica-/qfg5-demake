import os,sys; from PIL import Image,ImageDraw
d0,out,cols,*F=sys.argv[1:]; c=int(cols); F=[f for f in F if os.path.exists(f'{d0}/{f}.png')]; w=1880//c
S=Image.new('RGB',(1880,-(-len(F)//c)*w),(70,60,50)); d=ImageDraw.Draw(S)
for i,f in enumerate(F):
    a=Image.open(f'{d0}/{f}.png'); k=min((w-10)/a.height,(w-10)/a.width); a=a.resize((int(a.width*k),int(a.height*k))); S.paste(a,(i%c*w,i//c*w+10),a); d.text((i%c*w+5,i//c*w+2),f,fill='yellow')
S.save(out)
