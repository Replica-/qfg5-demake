"""contact sheet of all animations of a model at -45: anims.py models.."""
import sys; A=sys.argv[1:]; sys.path[:0]=['tools']
import model3d as M,numpy as np
from PIL import Image,ImageDraw
for m in map(int,A):
    md=M.Model(m); mv=[]
    for a in range(40):
        try: mv.append((a,M.Moves(m*100+a)))
        except KeyError: pass
    ref=np.concatenate(M.points(md,mv[0][1],0)); H=max(np.ptp(ref[:,2]),np.abs(ref[:,:2]).max()*1.4); W=150; k=95/H
    o=Image.new('RGB',(2*5*W+20,((len(mv)+1)//2)*W),(150,140,120)); d=ImageDraw.Draw(o)
    for i,(a,v) in enumerate(mv):
        for c in range(5):
            f=c*(v.frames-1)//4; im=M.draw(md,M.points(md,v,f),-45,k,(-W/2/k,-30/k,W/2/k,(W-30)/k),down=12); im=Image.fromarray(np.asarray(im).clip(0,255).astype('uint8'),'RGBA') if not isinstance(im,Image.Image) else im
            o.paste(im,((i%2)*(5*W+20)+c*W,i//2*W),im)
        d.text(((i%2)*(5*W+20)+3,i//2*W+2),f'{a} {v.name}',fill='yellow',font_size=16)
    o.save(f'build/folk/rest/anim_{m}.png')
