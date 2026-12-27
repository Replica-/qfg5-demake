# style D frames -> art/hero/d and dist/hero/d, cut out, in the size of the pictures in art/hero
import sys,os,json,glob; import numpy as np, scipy.ndimage as nd
from PIL import Image
G=np.array((108,132,96),np.float32); KX,KY=960/52/1.2,960/52
def cut(L,n):
    W=f'build/klein/walk/{L}/'; ref=Image.open(f'art/hero/{L}-{n}.png'); w=round(ref.width/8)-6; h=round(ref.height/9.6)-6
    d=np.asarray(Image.open(W+f'd{n}.png').convert('RGB')).astype(np.float32); s=np.abs(np.asarray(Image.open(W+f'src{n}.png').convert('RGB')).astype(np.float32)-G).sum(2)>30
    m=(np.abs(d-G).sum(2)>32)&nd.binary_dilation(s,iterations=9)|nd.binary_erosion(s,iterations=7); m=nd.binary_opening(m,iterations=2)
    lb,k=nd.label(m); sz=nd.sum(m,lb,range(1,k+1)); m=np.isin(lb,[i+1 for i,v in enumerate(sz) if v>400])
    hole=nd.binary_fill_holes(m)&~m; lb,k=nd.label(hole); sz=nd.sum(hole,lb,range(1,k+1)) if k else []; m|=np.isin(lb,[i+1 for i,v in enumerate(sz) if v<150])
    m=nd.binary_closing(np.pad(m,12),iterations=5)[12:-12,12:-12]; m=nd.gaussian_filter(m*1.,3)>.5   # no rags at the trousers
    a=nd.gaussian_filter(m*1.,1.6); a=np.clip((a-.35)/.55,0,1); core=nd.binary_erosion(m,iterations=3); i=nd.distance_transform_edt(~core,return_indices=True)[1]; c=np.where(core[...,None],d,d[i[0],i[1]])
    B=120 if L.startswith('3-1-') else 40; x0=352+(-3-w/2)*KX; y0=B+(54-h-3)*KY; box=(x0,y0,x0+(w+6)*KX,y0+(h+6)*KY)
    p=Image.fromarray(np.dstack([c*a[...,None],a*255]).clip(0,255).astype('uint8'),'RGBA')
    o=np.asarray(p.transform(p.size,Image.AFFINE,(1,0,0,0,1,0)).resize(ref.size,Image.LANCZOS,box=(max(0,box[0]),max(0,box[1]),min(p.width,box[2]),min(p.height,box[3])))).astype(np.float32) if min(box[:2])>=0 and box[2]<=p.width and box[3]<=p.height else None
    if o is None:   # part of the margin lies off the canvas
        q=Image.new('RGBA',(p.width+200,p.height+200)); q.paste(p,(100,100)); o=np.asarray(q.resize(ref.size,Image.LANCZOS,box=tuple(v+100 for v in box))).astype(np.float32)
    al=o[...,3:]; rgb=np.where(al>1,o[...,:3]*255/np.maximum(al,1),0); return Image.fromarray(np.concatenate([rgb,al],2).clip(0,255).astype('uint8'),'RGBA')
if __name__=='__main__':
    for f in ('art/hero/d','dist/hero/d'): os.makedirs(f,exist_ok=True)
    for L in sys.argv[1:]:
        N=len(glob.glob(f'build/klein/walk/{L}/src*.png'))
        for n in range(N): o=cut(L,n); [o.save(f'{f}/{L}-{n}.png') for f in ('art/hero/d','dist/hero/d')]
        r=np.asarray(Image.open(f'art/hero/{L}-0.png'))[...,3]>128; q=np.asarray(Image.open(f'art/hero/d/{L}-0.png'))[...,3]>128; print(L,N,'overlap %.3f'%((r&q).sum()/(r|q).sum()))
