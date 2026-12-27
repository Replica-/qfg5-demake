"""Holes at the shoulders: where the sprite is solid and the picture is not, in the upper body, on every frame of the hero -> list and build/shouldergaps.png (magenta)."""
import sys,glob,os,re; sys.path[:0]=['E:/development/qfg5-demake/build/hero']
import numpy as np, src; from PIL import Image, ImageDraw; from scipy import ndimage as nd
R='E:/development/qfg5-demake/'; found=[]; n=0
for p in sorted(glob.glob(R+'art/hero/[34]-*.png')):
    k=os.path.basename(p)[:-4]
    if not re.match(r'\d+-\d+-\d+-\d+$',k): continue
    try: s=np.asarray(src.raw(*map(int,k.split('-'))).convert('RGBA'))[...,3]>0
    except Exception: continue
    a=np.asarray(Image.open(p).convert('RGBA'))[...,3]>110; H,W=a.shape; s=np.pad(s,3); sx=W/s.shape[1]; n+=1
    s=nd.binary_closing(s); m=np.asarray(Image.fromarray((s*255).astype('uint8')).resize((W,H),Image.NEAREST))>0; y0=int(np.nonzero(m.any(1))[0][0]); low=y0+(H-y0)*.42
    hole=nd.binary_erosion(m,iterations=max(1,int(sx*.55)))&~a; hole[int(low):]=False; closed=nd.binary_closing(np.pad(a,20),nd.generate_binary_structure(2,1),iterations=9)[20:-20,20:-20]&~a; closed[int(low):]=False      # and notches in the outline itself
    hole|=nd.binary_opening(closed,iterations=2)&nd.binary_dilation(m,iterations=2); L,q=nd.label(hole)
    for i in range(1,q+1):
        c=L==i
        if c.sum()>=30: y,x=np.nonzero(c); found.append((int(c.sum()),k,int(x.mean()),int(y.mean())))
found.sort(reverse=True); print(n,'frames,',len(found),'places in',len({f[1] for f in found})); print(' '.join(f'{k}:{z}' for z,k,_,_ in found[:90]))
show=found[:60]; o=Image.new('RGB',(12*170,-(-max(1,len(show))//12)*190),(230,30,200)); d=ImageDraw.Draw(o)
for i,(z,k,x,y) in enumerate(show):
    im=Image.open(R+'art/hero/'+k+'.png').convert('RGBA').crop((x-84,y-84,x+84,y+84)); o.paste(im,(i%12*170,i//12*190+16),im); d.text((i%12*170+2,i//12*190+2),f'{k} {z}',fill='white'); d.ellipse((i%12*170+84-22,i//12*190+100-22,i%12*170+84+22,i//12*190+100+22),outline='yellow')
o.save(R+'build/shouldergaps.png')
