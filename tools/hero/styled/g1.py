# combat leather, step 1: the present picture, its leather's place, and there the sprite's own light and dark, smooth
import sys,glob,json; import numpy as np, scipy.ndimage as nd
from PIL import Image,ImageDraw
CUT={'3-26-0-1':[(345,600),(620,600),(620,930),(345,930),(328,760),(340,690)],'3-26-0-2':[(455,540),(720,540),(720,930),(415,930),(355,770),(372,650)],'3-26-0-3':[(425,250),(640,250),(700,1000),(485,1000),(445,870),(440,780),(490,640),(520,520),(425,460)],'3-26-1-1':[(312,600),(570,600),(570,1050),(340,1050),(318,990),(300,870),(312,720)]}; CUT['3-27-1-3']=[(420,560),(900,560),(900,1000),(420,1000)]; CUT.update({'3-23-1-1':[(290,640),(480,640),(480,950),(255,950),(250,790),(262,700)],'3-23-1-2':[(0,740),(150,740),(168,830),(170,900),(188,930),(188,1000),(0,1000)],'3-23-1-3':[(0,500),(310,500),(315,690),(298,740),(300,850),(300,950),(0,950)],'3-23-1-5':[(0,500),(200,500),(200,1000),(0,1000)],'3-23-2-4':[(420,480),(900,480),(900,950),(370,950),(370,820),(360,700),(385,600)],'3-23-2-5':[(410,520),(900,520),(900,950),(370,950),(365,700),(385,620)]}); CUT['3-26-0-4']=CUT['3-26-0-2']
KX,KY,PAD=15.385,18.46,24; G=np.array([108,132,96.]); O='build/klein/fight/all/'; rd=lambda p:np.asarray(Image.open(p).convert('RGB')).astype(np.float32)
def lea(a,wide=0):
    r,g,b=a[...,0],a[...,1],a[...,2]; return (r>70)&(r<200)&(r-g>20-wide)&(r-g<80)&(g-b<30+wide)&(g-b>-4)&(b<125)
def one(k):
    L,n=k.rsplit('-',1); P=f'build/klein/pose/{L}/'; t=rd(P+f'trace{n}.png'); H,W=t.shape[:2]; w,h,_,_=json.load(open(P+f'size{n}.json'))
    p=np.asarray(Image.open(f'build/hero/before_leather/{k}.png').convert('RGBA')).astype(np.float32); p[...,:3]*=p[...,3:]/255; sz=(round((w+6)*KX),round((h+6)*KY)); q=np.stack([np.asarray(Image.fromarray(p[...,i]).resize(sz,1)) for i in range(4)],2).clip(0,255); cur=np.tile(G,(H,W,1)).astype(np.float32); cur[PAD:PAD+sz[1],PAD:PAD+sz[0]]=q[...,:3]+G*(1-q[...,3:]/255)
    c=np.stack([nd.gaussian_filter(cur[...,i],2) for i in range(3)],2); m=nd.binary_opening(lea(c),iterations=5); st=nd.binary_opening(lea(t),iterations=4); l,z=nd.label(m); s=nd.sum(m&nd.binary_dilation(st,iterations=6),l,range(1,z+1)); m=np.isin(l,[i+1 for i,v in enumerate(s) if v>9000]); light=lea(c,16)&nd.binary_dilation(m,iterations=30); m=nd.binary_closing(np.pad(m|nd.binary_opening(light&st,iterations=4),30),iterations=9)[30:-30,30:-30]&(lea(c,22)|m); hl=nd.binary_fill_holes(m)&~m; ll,zz=nd.label(hl); m|=np.isin(ll,[i for i in range(1,zz+1) if (ll==i).sum()<40000 and c[ll==i].mean(0)[0]-c[ll==i].mean(0)[2]>28 and c[ll==i].mean(0)[0]<205 and c[ll==i].max(1).mean()>70])
    B9=np.stack([nd.gaussian_filter(cur[...,i],9) for i in range(3)],2); tan=k in ('3-23-1-1','3-23-1-2','3-23-1-3','3-23-1-5','3-24-1-1','3-24-1-2','3-24-1-5','3-26-0-1','3-26-0-2','3-26-0-3','3-26-0-4','3-27-0-1','3-27-0-2','3-27-0-3','3-27-0-4')
    if tan: # the pale patch and what lies round it
        pt=nd.binary_opening((c[...,0]>140)&(c[...,0]<200)&(c[...,0]-c[...,2]>38)&(c[...,1]-c[...,2]<48)&(c[...,0]-c[...,1]>18),iterations=3); xs=np.where(m)[1]; pt[:,int(xs.min()+(xs.max()-xs.min())*.62):]=False; ys=np.where(m.any(1))[0]; pt[:ys.min()+12]=False; m|=pt; m=nd.binary_fill_holes(nd.binary_closing(np.pad(m,30),iterations=8)[30:-30,30:-30]&(c[...,0]<205)&(c[...,0]>62))&(c[...,0]>62)
    else: m&=~nd.binary_dilation(nd.binary_opening((t[...,0]>196)&(t[...,0]-t[...,2]>52)&(t[...,0]-t[...,1]<85),iterations=5),iterations=12)
    if k in CUT:   # the shield beside the vest, traced by hand
        sc=H/1152; pl=Image.new('L',(W,H)); ImageDraw.Draw(pl).polygon([(x*sc,y*sc) for x,y in CUT[k]],fill=1); m&=np.asarray(pl)==0
    elif k.startswith('3-26'): m&=(B9[...,0]>104)&~((B9[...,1]-B9[...,2]>27)&~(tan&(B9[...,0]>140)))
    m=nd.binary_opening(m,iterations=5); l,z=nd.label(m); s=nd.sum(m,l,range(1,z+1)); m=np.isin(l,[i+1 for i,q_ in enumerate(s) if q_>9000])
    if k.startswith('3-26'):   # the shield's own pieces: far to the right of the back
        l,z=nd.label(m); x1=np.where(l==1+int(np.argmax(nd.sum(m,l,range(1,z+1)))))[1]; m=np.isin(l,[i for i in range(1,z+1) if np.where(l==i)[1].mean()<x1.max()-10])
    l,z=nd.label(m); s_=nd.sum(m,l,range(1,z+1)); m=np.isin(l,[i+1 for i,q_ in enumerate(s_) if q_>.1*s_.max()])
    if k=='3-28-0-3': m[:]=False
    v=(st&nd.binary_erosion(np.abs(t-G).sum(2)>30,iterations=6)); R=15 if k[:6] in ('3-24-0','3-24-2','3-26-1','3-27-1') and k not in ('3-24-2-4','3-24-2-5') else 7; f=nd.gaussian_filter(v*1.,R); sm=np.stack([nd.gaussian_filter(t[...,i]*v,R) for i in range(3)],2)/np.maximum(f,.02)[...,None]; near=nd.distance_transform_edt(f<.05,return_indices=True)[1]; sm=sm[near[0],near[1]]
    fw=nd.gaussian_filter(nd.binary_erosion(m,iterations=2)*1.,2)[...,None]; gd=cur*(1-fw)+(sm*.85+cur*.15)*fw; S=min(1,1152/H); s2=lambda x:Image.fromarray(x.clip(0,255).astype('uint8')).resize((round(W*S/64)*64,round(H*S/64)*64),1)
    s2(gd).save(O+k+'_guide.png'); s2(cur).save(O+k+'_cur.png'); s2(np.repeat(m[...,None]*255.,3,2)).save(O+k+'_mask.png')
if __name__=='__main__':
    for k in sys.argv[1:]: one(k)
