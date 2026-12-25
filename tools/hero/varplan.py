import sys,json; sys.path[:0]=['build/hero']
import numpy as np, src; from PIL import Image
def epx(a):
    """Scale2x: twice the size with clean slanting edges instead of blur."""
    p=np.pad(a,((1,1),(1,1),(0,0)),mode='edge').astype(int); eq=lambda x,y:np.abs(x-y).max(-1)<28; E=p[1:-1,1:-1]; B,D,F,H=p[:-2,1:-1],p[1:-1,:-2],p[1:-1,2:],p[2:,1:-1]; c=~eq(B,H)&~eq(D,F); o=np.repeat(np.repeat(E,2,0),2,1)
    for (i,j),x,y in (((0,0),D,B),((0,1),B,F),((1,0),D,H),((1,1),H,F)): m=c&eq(x,y); o[i::2,j::2][m]=x[m]
    return o.astype('uint8')
def crisp(im,sx,sy,m=3):
    f=Image.new('RGB',(im.width+2*m,im.height+2*m),src.BG); f.paste(im,(m,m),im); a=np.asarray(f)
    for _ in range(3): a=epx(a)
    return Image.fromarray(a).resize((round(f.width*sx),round(f.height*sy)),Image.LANCZOS)
if __name__=='__main__':
    out=[]
    for nm,ks,sx,sy in (('v_room',[(3,0,2,1),(3,0,0,0),(3,0,3,0),(3,0,4,0),(3,1,0,2)],7.2,8.64),('v_fight',[(3,23,0,0),(3,23,1,3)],5.2,6.24)):
        o=Image.new('RGB',(1344,768),src.BG); x=6; fr=[]
        for k in ks: f=crisp(src.cel(*k),sx,sy); y=(768-f.height)//2; o.paste(f,(x,y)); fr.append([list(k),x,y,f.width,f.height]); x+=f.width+6
        print(nm,x); o.save(f'build/hero/sheets/{nm}.png'); out.append([nm,fr,sx,sy])
    json.dump(out,open('build/hero/varplan.json','w'))
    Image.open('build/hero/room_m6.png').crop((0,0,1344,768)).resize((900,514)).save('build/hero/look.png')
