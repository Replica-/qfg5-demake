import sys; R='D:/development/qfg5-demake/'; sys.path[:0]=[R+'tools']
import numpy as np, model3d as M
from PIL import Image,ImageDraw
SS,SM=15.46,15.29
def rend(m,an,f,turn,s,box):
    md,mv=M.Model(m),M.Moves(an); p=M.points(md,mv,f); r=Image.fromarray(np.asarray(M.draw(md,p,turn,s,box)).clip(0,255).astype('uint8'),'RGBA'); o=Image.new('RGB',r.size,(150,140,120)); o.paste(r,(0,0),r); return o
if __name__=='__main__':
    for m,name,turn,an in ((38,'sarra',24,3800),(37,'marrak',26,3702)):
        im=Image.open(f'c_{name}_y.png').convert('RGB'); md=M.Model(m)
        p=np.concatenate(M.points(md,M.Moves({38:3801,37:3701}[m]),0)); s=1000/(p[:,2].max()-p[:,2].min()); print(name,'px per unit',s,p[:,2].min(),p[:,2].max())
    L=[Image.open('c_sarra_y.png').convert('RGB')]+[rend(38,a,f,24,SS,(-373.3/SS,-3,(832-373.3)/SS,1088/SS-3)) for a,f in ((3800,0),(3802,0))]
    L2=[Image.open('c_marrak_y.png').convert('RGB')]+[rend(37,a,f,26,SM,(-416/SM,-3,416/SM,1088/SM-3)) for a,f in ((3702,0),(3701,19))]
    for n,l in (('pg_s.png',L),('pg_m.png',L2)):
        o=Image.new('RGB',(840*3,1090))
        for i,q in enumerate(l): o.paste(q,(840*i,0))
        o.resize((1890,818)).save(n)
