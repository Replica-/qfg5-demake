import sys; sys.path[:0]=['build/hero']; import src; from PIL import Image,ImageDraw
F=sys.argv[2:]; Z=float(__import__('os').environ.get('Z','5.6')); S=Image.new('RGB',(1900,2000),(74,86,104)); d=ImageDraw.Draw(S); x=y=h=0
for k in F:
    a=Image.open(f'art/hero/{k}.png').convert('RGBA'); o=src.raw(*map(int,k.split('-'))).convert('RGBA'); q=Image.new('RGBA',(o.width+6,o.height+6)); q.paste(o,(3,3)); s=(round(q.width*Z),round(q.height*Z*1.2)); a=a.resize(s,1); q=q.resize(s,0); cut=(0,0,s[0],round(s[1]*.62)); a,q=a.crop(cut),q.crop(cut)
    if x+2*s[0]>1900: x=0; y+=h+20; h=0
    S.paste(a,(x,y+18),a); S.paste(q,(x+s[0]-20,y+18),q); d.text((x+4,y),k,fill='yellow',font_size=16); x+=2*s[0]-10; h=max(h,a.height)
S.crop((0,0,1900,y+h+20)).save(sys.argv[1])
