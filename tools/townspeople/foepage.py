"""Every painted monster: ready, an attack, hurt, death. foepage.py -> build/sprites_1.png, _2.png"""
import os
from PIL import Image, ImageDraw
R='E:/development/qfg5-demake/'; H=R+'art/hero/'
N={74:'Invader',1074:'Invader archer',69:'Hoplite',75:'Chieftain',76:'Wizard of Sifnos',79:'Merman',80:'Crocodile',81:'Sea dragon',82:'Shark',83:'Shade',84:'Lemure',85:'Mane',86:'Goon 1',87:'Goon 2',88:'Goon 3',89:'Black boarman',90:'Black bearman',91:'Black cougarman',92:'Brown boarman',93:'Brown bearman',94:'Brown cougarman',102:'Goblin'}
def frames(m):
    L=[l.split() for l in open(H+f'11-{m}.txt').read().split('\n')[1:] if l]; an=[]
    for a,c,_,_ in L:
        if a not in an: an.append(a)
    n=lambda a: sum(1 for x in L if x[0]==a)
    pick=[(an[0],0),(an[1],n(an[1])//2),(an[-3] if len(an)>4 else an[2],n(an[-3] if len(an)>4 else an[2])//2),(an[-2],n(an[-2])//2)]
    return [Image.open(H+f'11-{m}-{a}-{c}.png') for a,c in pick]
K=list(N); CW,CH=330,400
for page in range(2):
    ks=K[page*11:(page+1)*11]; rows=-(-len(ks)//3); o=Image.new('RGB',(3*4*CW//2+0,rows*(CH+24)),(70,110,150)); d=ImageDraw.Draw(o)
    for i,m in enumerate(ks):
        x0,y0=i%3*(4*CW//2),i//3*(CH+24); d.text((x0+6,y0+4),N[m],fill='white')
        for j,im in enumerate(frames(m)):
            im=im.copy(); im.thumbnail((CW//2*1,CH)); im2=im; o.paste(im2,(x0+j*CW//2+(CW//2-im2.width)//2,y0+20+CH-im2.height),im2)
    o.save(R+f'build/sprites_{page+1}.png'); print(o.size)
