import sys
t=open('build/folk/versus.py',encoding='utf-8').read(); exec(t[:t.index("P=[(46")])
L=[(46,4600,184,'Ferrari'),(45,4521,207,'Guard'),(42,4221,155,'Guard'),(44,4421,261,'Guard'),(43,4312,261,'Guard'),(37,3701,206,'Marrak'),(38,3801,204,'Sarra'),(51,5102,143,'Arestes'),(52,5204,168,'Ann'),(54,5403,171,'Julanar'),(50,5001,141,'FACS'),(57,5703,185,'Banker'),(32,3207,204,'Gort'),(33,3300,179,'Minos'),(30,3000,108,'Kokeeno'),(72,7205,91,'Townsman'),(64,6400,190,'Sibyl'),(63,6300,182,'Fenris')]
R=open('src/sprites.txt',encoding='utf-8').read().split('\n')
o=Image.new('RGB',(9*290,2*430),(150,140,120)); d=ImageDraw.Draw(o)
for j,(m,a,tt,n) in enumerate(L):
    x,y=j%9*290,j//9*430; ours=Image.open(f'art/hero/10-{m}-0-0.png').convert('RGBA'); r=[l for l in R if l.startswith(f'{m} *')][0].split()[3].split(',')
    side=r[0 if tt>180 else -1]
    if side.endswith('m'): ours=ours.transpose(Image.FLIP_LEFT_RIGHT)
    for i,im in enumerate((view(m,a,tt),ours)): im=im.crop(im.getbbox()); im.thumbnail((140,390)); o.paste(im,(x+i*143+(140-im.width)//2,y+425-im.height),im)
    d.text((x+4,y+3),f'{n} {tt-180:+d}',fill='black',font_size=20)
o.save('build/folk/angles.png')
