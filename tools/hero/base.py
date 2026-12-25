"""Two sheets of the hero (QFG3's, blue trousers): the small one of the rooms and the large one of the fights."""
import sys; sys.path[:0]=['tools','build/chooser']
import sci,struct,pics
from PIL import Image
def cel(n,l,c):
    v=pics.g.read(0,n); po,L=sci.view(v,False); pl=sci.palette(v[po:],pics.base) if po else pics.base; m,cs=L[l]; w,h,_,_,sk,px=cs[c]
    def f(p):
        r,g,b=p
        if g<r or r*5<=b*6: return p
        g=g*21//20; return (g*19//25,min(g,255),min(g*27//25,255))
    im=Image.new('RGBA',(w,h)); im.putdata([(0,0,0,0) if p==sk else (*f(pl[p]),255) for p in px])
    if m: im=im.transpose(Image.FLIP_LEFT_RIGHT)
    return im.crop(im.getbbox())
BG=(112,122,134)
ROWS={'room':([(5,2,0),(0,0,1),(0,0,4),(0,2,2),(5,3,0),(15,0,5)],10,12),'fight':([(23,0,0),(23,1,3),(23,2,3)],5,6)}
def place(k):
    fr,sx,sy=ROWS[k]; ims=[cel(*f) for f in fr]; tot=sum(i.width*sx for i in ims); 
    while tot>1290: sx*=.95; sy*=.95; tot=sum(i.width*sx for i in ims)
    gap=(1344-tot)/(len(ims)+1); x=gap; out=[]
    for i in ims: out.append((i,int(x),int(700-i.height*sy),int(i.width*sx),int(i.height*sy))); x+=i.width*sx+gap
    return out
if __name__=='__main__':
    for k in ROWS:
        o=Image.new('RGB',(1344,768),BG); s=Image.new('RGB',(336,192),BG)
        for i,x,y,w,h in place(k): b=i.resize((w,h),0); o.paste(b,(x,y),b); b=i.resize((w//4,h//4),0); s.paste(b,(x//4,y//4),b)
        o.save(f'build/hero/{k}_now.png'); print(k,[(p[0].size,p[1:]) for p in place(k)])
        lo=Image.new('RGB',(1344,768),BG)  # smooth start for the painter
        for i,x,y,w,h in place(k):
            f=Image.new('RGB',(i.width+2,i.height+2),BG); f.paste(i,(1,1),i); lo.paste(f.resize((int(w*f.width/i.width),int(h*f.height/i.height)),Image.BICUBIC),(x-w//i.width,y-h//i.height))
        lo.save(f'build/hero/{k}_soft.png')
