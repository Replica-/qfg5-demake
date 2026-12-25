"""frames/<anim>-<n>.png of puppet.py -> art/hero/10-<model>-<loop>-<cel>.png (and p): the game's own point in the middle of the picture's foot line."""
import glob,os,shutil; R='D:/development/qfg5-demake/'; W=R+'build/folk/'
import numpy as np
from PIL import Image
K,M=8.4,3; OX,OY=100,300
for model,mid,s,f,loops in ((37,416,15.29,.4682139,{0:(3701,1),1:(3702,99),2:(3701,99)}),(38,373.3,15.46,.44995045,{0:(3800,1),1:(3800,99),2:(3801,99),3:(3802,99),4:(3803,99),5:(3805,99),6:(3806,99)})):
    cx,gy=(mid+OX)*f,(1088-3*s+OY)*f
    for l,(an,most) in loops.items():
        F=sorted(glob.glob(W+f'frames/{an}-*.png'),key=lambda q:int(q[:-4].split('-')[-1]))[:most]; I=[Image.open(q) for q in F]; B=[i.getbbox() for i in I]
        half=int(np.ceil(max(max(cx-b[0],b[2]-cx) for b in B)/K)); w=2*half; h=int(np.ceil((gy-min(b[1] for b in B))/K/1.2)); size=(round((w+2*M)*K),round((h+2*M)*K*1.2)); x0,y0=round(cx-size[0]/2),round(gy+M*K*1.2-size[1])
        for old in glob.glob(R+f'art/hero/10-{model}-{l}-*.png')+glob.glob(R+f'dist/hero/10-{model}-{l}-*.png'): os.remove(old)      # made by this file or castcut.py
        for c,i in enumerate(I):
            o=i.crop((x0,y0,x0+size[0],y0+size[1])); n=f'10-{model}-{l}-{c}'; o.save(R+f'art/hero/{n}.png'); o.convert('RGBa').resize((w+2*M,h+2*M),Image.BOX).convert('RGBA').save(R+f'art/hero/{n}p.png')
            for e in ('','p'): shutil.copy(R+f'art/hero/{n}{e}.png',R+f'dist/hero/{n}{e}.png')
        print(model,l,an,len(I),size)
