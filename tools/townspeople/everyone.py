from PIL import Image,ImageDraw,ImageFont
F=lambda s: ImageFont.truetype('C:/Windows/Fonts/segoeuib.ttf',s); S=.8
R=[("The hero, and the people who return from the older games",[('Hero','3-5-2-0'),('Rakeesh','3-190-2-0'),('Erasmus','1-30-8-0'),('Toro','1-139-1-1'),('Bruno','1-65-2-1'),('Ugarte','2-189-0-0'),('Nawar','2-203-0-0'),('Salim','3-292-3-5'),('Katrina','4-292-0-0')]),
("QFG5's own people",[('Ferrari','10-46-0-0'),('Abdim','10-45-0-0'),('Abdum','10-42-0-0m'),('Abduel','10-44-0-0'),('Abdull','10-43-0-0'),('Marrak','10-37-0-0'),('Sarra','10-38-0-0'),('Arestes','10-51-0-0'),('Gnome Ann','10-52-0-0')]),
("",[('Julanar','10-54-0-0'),('Head of FACS','10-50-0-0'),('Banker','10-57-0-0'),('Gort','10-32-0-0'),('Minos','10-33-0-0'),('Fenris','10-63-0-0'),('Sibyl','10-64-0-0'),('Mermaid queen','10-66-0-0'),('Kokeeno','10-30-0-0'),('Townsman','10-72-0-0')])]
def get(f):
    m=f.endswith('m'); f=f.rstrip('m'); a=Image.open(f'art/hero/{f}.png').convert('RGBA'); a=a.resize((round(a.width*S),round(a.height*S)),Image.LANCZOS); a=a.crop(a.getbbox()); return a.transpose(Image.FLIP_LEFT_RIGHT) if m else a
rows=[(t,[(n,get(f)) for n,f in r]) for t,r in R]; W=2400; hs=[max(i.height for _,i in r)+(70 if t else 20)+60 for t,r in rows]
o=Image.new('RGB',(W,sum(hs)+20),(150,140,120)); d=ImageDraw.Draw(o); y=0
for (t,r),h in zip(rows,hs):
    if t: d.text((24,y+14),t,font=F(34),fill=(40,30,20))
    gap=(W-sum(i.width for _,i in r))/(len(r)+1); x=gap; b=y+h-56
    for n,i in r: o.paste(i,(int(x),b-i.height),i); d.text((x+i.width/2,b+8),n,font=F(26),fill=(20,16,12),anchor='ma'); x+=i.width+gap
    y+=h
o.save('build/folk/everyone.png'); print(o.size)
