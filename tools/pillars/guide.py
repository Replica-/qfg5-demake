"""Layout of the battle's panels with Greek columns, 8 x 9.6 pixels to one of QFG3's -> ComfyUI/input/pillars.png"""
from PIL import Image,ImageDraw
import json
R='E:/development/qfg5-demake/'; KX,KY=8,9.6
S=Image.new('RGB',(1536,1024),(50,70,225)); AT={'hero':(40,40,83,51),'enemy':(36,640,84,29),'box':(800,160,83,64)}
MAR,SH,GO,DK,RED=(238,230,210),(176,164,140),(214,164,66),(110,68,24),(140,28,28)
marble=Image.open(R+'art/sheet.png').convert('RGB').crop((562,92,830,368))
def column(d,X,Y,x,y,w,h):          # capital, fluted shaft, base
    r=lambda a,b,c,e,f: d.rectangle([X+a*KX,Y+b*KY,X+c*KX-1,Y+e*KY-1],fill=f)
    r(x-1,y,x+w+1,y+1.2,GO); r(x-.5,y+1.2,x+w+.5,y+4,(232,190,92)); r(x-.5,y+4,x+w+.5,y+4.5,DK)
    r(x,y+4.5,x+w,y+h-3,MAR)
    n=4
    for i in range(n): r(x+w*(i+.55)/n,y+5,x+w*(i+.9)/n,y+h-3.4,SH)
    r(x+w*.86,y+4.5,x+w,y+h-3,(150,138,118)); r(x-.5,y+h-3,x+w+.5,y+h-1.6,GO); r(x-1,y+h-1.6,x+w+1,y+h,MAR); r(x-1,y+h-.4,x+w+1,y+h,SH)
for name,(X,Y,w,h) in AT.items():
    t=marble.resize((round(w*KX),round(h*KY)),Image.LANCZOS); S.paste(t,(X,Y)); d=ImageDraw.Draw(S)
    r=lambda a,b,c,e,f: d.rectangle([X+a*KX,Y+b*KY,X+c*KX-1,Y+e*KY-1],fill=f)
    if name!='box':
        r(0,0,w,1.6,GO); r(0,1.6,w,2,DK); r(0,h-1.6,w,h,SH); r(0,h-2,w,h-1.6,GO)
        column(d,X,Y,1.2,1.4,4.6,h-2.6); column(d,X,Y,w-5.8,1.4,4.6,h-2.6)
        x0=26 if name=='hero' else 27
        for y in ((15,26,37) if name=='hero' else (15,)): r(x0-1,y-1,x0+48,y+10,GO); r(x0-.4,y-.4,x0+47.4,y+9.4,DK); r(x0,y,x0+47,y+9,(0,0,0))
    else:
        r(0,0,w,1,GO); r(0,h-1,w,h,DK); r(0,0,1,h,GO); r(w-1,0,w,h,DK)
        for v,x,y in ((1,0,0),(2,52,0),(3,0,36),(4,54,36)):
            c=Image.open(R+f'build/panel_550-{v}-0.png'); c=c.resize((round(c.width*KX),round(c.height*KY)),Image.BICUBIC); S.paste(c,(round(X+x*KX),round(Y+y*KY)),c)
        d=ImageDraw.Draw(S); o=[(23+a,2+b) for a,b in ((8,0),(29,0),(37,10),(37,50),(29,60),(8,60),(0,50),(0,10))]
        d.polygon([(X+a*KX,Y+b*KY) for a,b in o],fill=GO); o=[(41.5+(a-41.5)*.93,32+(b-32)*.955) for a,b in o]; d.polygon([(X+a*KX,Y+b*KY) for a,b in o],fill=RED)
        P=lambda *q: [(X+a*KX,Y+b*KY) for a,b in q]
        d.polygon(P((41.5,5),(56,12.5),(27,12.5)),fill=GO); d.polygon(P((41.5,6.7),(52,11.7),(31,11.7)),fill=MAR); r(26.5,12.5,56.5,14.5,MAR); r(26.5,14.2,56.5,14.8,DK)
        column(d,X,Y,28,14.8,5,41); column(d,X,Y,50,14.8,5,41); r(26.5,55.8,56.5,57.6,MAR); r(26.5,57.6,56.5,58.2,SH)
        c=Image.open(R+'build/panel_550-7-0.png').crop((11,5,27,57)); px=c.load()
        for y in range(c.height):                 # the sword alone, without the carving
            for x in range(c.width):
                p=px[x,y]; q=abs(x-7.5)
                if (y>11 and q>3) or (y<=11 and q>7.6) or (y<9 and q>3): px[x,y]=(0,0,0,0)
        c=c.resize((round(16*KX*.8),round(52*KY*.75)),Image.BICUBIC); S.paste(c,(round(X+41.5*KX-c.width/2),round(Y+15.5*KY)),c)
S.save('C:/development/ComfyUI_windows_portable/ComfyUI/input/pillars.png'); S.save(R+'build/pillars/guide.png'); json.dump(AT,open(R+'build/pillars/at.json','w'))
