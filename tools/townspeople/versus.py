import sys; sys.path[:0]=['tools','build/folk']
import numpy as np, model3d as M
from PIL import Image,ImageDraw
def view(model,anim,turn,h=600):
    md=M.Model(model); w=M.points(md,M.Moves(anim),0); D=(turn-180)%360; c=np.radians(D+90); e=np.concatenate(w); X=e[:,0]*-np.cos(c)+e[:,1]*np.sin(c); X0,X1=X.min(),X.max(); m=(X1-X0)*.1
    b=(X0-m,e[:,2].min()-2,X1+m,e[:,2].max()+2); q=M.draw(md,w,D,h/(b[3]-b[1]),b); q=q[0] if isinstance(q,tuple) else q; im=Image.fromarray(q.clip(0,255).astype('uint8')).convert('RGBA'); return im.crop(im.getbbox())
P=[(46,4600,180,'Ferrari'),(45,4521,207,'Guard'),(42,4221,180,'Guard'),(43,4312,200,'Guard'),(44,4421,200,'Guard'),(37,3701,206,'Marrak'),(38,3801,204,'Sarra'),(51,5102,143,'Arestes'),(52,5204,168,'Ann'),(54,5403,171,'Julanar'),(50,5001,141,'FACS'),(57,5703,185,'Banker'),(33,3300,179,'Minos'),(30,3000,108,'Kokeeno'),(72,7205,91,'Townsman'),(64,6400,190,'Sibyl')]
o=Image.new('RGB',(8*330,2*430),(150,140,120)); d=ImageDraw.Draw(o)
for j,(m,a,t,n) in enumerate(P):
    x,y=j%8*330,j//8*430
    for i,im in enumerate((view(m,a,t),Image.open(f'art/hero/10-{m}-0-0.png').convert('RGBA'))):
        im=im.crop(im.getbbox()); im.thumbnail((160,395)); o.paste(im,(x+i*165+(160-im.width)//2,y+425-im.height),im)
    d.text((x+4,y+3),n,fill='black',font_size=20)
o.save('build/folk/versus.png')
