"""Painted heads over their originals, to judge them: heads2.py out sheets…"""
import sys; from PIL import Image,ImageDraw
import json; K={h[0]:h[2] for q in ('plan','plan140') for h in json.load(open(f'build/hero/{q}.json'))['heads']}
n=sys.argv[2:]; S=Image.new('RGB',(1840,len(n)*465)); d=ImageDraw.Draw(S)
for r,x in enumerate(n):
    a=Image.open(f'build/hero/g/{x}.png').convert('RGB'); b=Image.open(f'build/hero/sheets/{x}.png').convert('RGB')
    for j,k in enumerate(K[x]):
        c=(j%4*384,j//4*384,j%4*384+384,j//4*384+384)
        for i,q in enumerate((b,a)): S.paste(q.crop(c).resize((230,230)),(j*230,r*465+i*230))
        d.text((j*230+3,r*465+2),k,fill='yellow')
S.save(sys.argv[1])
