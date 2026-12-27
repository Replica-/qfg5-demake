"""QFG5's monsters as the battle screen shows them: facing us, ready. foes.py out.png"""
import sys; R='E:/development/qfg5-demake/'; sys.path[:0]=[R+'tools']
import numpy as np, model3d as M
from PIL import Image,ImageDraw
def view(model,anim,turn,h=380,f=0):
    md=M.Model(model); w=M.points(md,M.Moves(anim),f); D=(turn-180)%360; c=np.radians(D+90); e=np.concatenate(w); X=e[:,0]*-np.cos(c)+e[:,1]*np.sin(c); X0,X1=X.min(),X.max(); m=(X1-X0)*.1
    b=(X0-m,e[:,2].min()-2,X1+m,e[:,2].max()+2); q=M.draw(md,w,D,h/(b[3]-b[1]),b); q=q[0] if isinstance(q,tuple) else q; return Image.fromarray(q.clip(0,255).astype('uint8')).convert('RGBA')
L=[(69,9),(74,8),(75,8),(76,0),(79,0),(80,0),(81,9),(82,9),(83,6),(84,8),(85,8),(86,5),(87,5),(88,5),(89,7),(90,7),(91,7),(92,7),(93,7),(94,7),(102,6)]
o=Image.new('RGB',(7*300,3*420),(150,140,120)); d=ImageDraw.Draw(o)
for j,(m,a) in enumerate(L):
    try:
        im=view(m,m*100+a,180); im=im.crop(im.getbbox()); im.thumbnail((290,390)); x,y=j%7*300,j//7*420; o.paste(im,(x+(290-im.width)//2,y+415-im.height),im); d.text((x+6,y+4),'%d %s'%(m,M.Model(m).name),fill='white')
    except Exception as e: print(m,e)
o.save(sys.argv[1])
