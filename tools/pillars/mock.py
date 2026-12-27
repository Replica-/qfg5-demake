"""python build/pillars/mock.py picture out: the painted panels with lettering, on a picture of the battle"""
import sys,json
from PIL import Image,ImageDraw,ImageFont,ImageFilter
R='E:/development/qfg5-demake/'; AT=json.load(open(R+'build/pillars/at.json')); KX,KY=8,9.6
F=lambda s: ImageFont.truetype('C:/Windows/Fonts/palab.ttf',s)
def words(im,X,Y,name):
    d=ImageDraw.Draw(im); q=AT[name]; mid=X+q[2]*KX/2
    def put(x,y,t,s,a): d.text((x+2,y+2),t,font=F(s),fill=(255,248,226),anchor=a); d.text((x,y),t,font=F(s),fill=(118,22,24),anchor=a)
    put(mid,Y+8.2*KY,{'hero':'HERO','enemy':'ENEMY'}[name],66,'mm')
    for y,t in ((19.5,'HP'),(30.5,'SP'),(41.5,'MP'))[:3 if name=='hero' else 1]: put(X+16*KX,Y+y*KY,t,60,'mm')
def pieces(path):
    a=Image.open(path).convert('RGB').resize((1536,1024),Image.LANCZOS); out={}
    for n,(X,Y,w,h) in AT.items():
        if n!='box': words(a,X,Y,n)
        out[n]=a.crop((X,Y,round(X+w*KX),round(Y+h*KY)))
    return out
if __name__=='__main__':
    s=Image.open(R+'dist/shots/b2.png').convert('RGB'); P=pieces(sys.argv[1]); k=2
    s=s.resize((s.width*k,s.height*k),Image.LANCZOS); off=round((s.width/k-640)/2)
    for n,(x,y) in {'hero':(4,4),'enemy':(232,4),'box':(234,134)}.items():
        w,h=AT[n][2:]; s.paste(P[n].resize((round(w*2*k),round(h*2.4*k)),Image.LANCZOS),(round((off+x*2)*k),round(y*2.4*k)))
    s.save(sys.argv[2])
