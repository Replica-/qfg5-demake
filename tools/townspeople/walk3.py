"""klein's walk sheets -> art/hero/10-<model>-<1 side|2 front|3 back>-<0..7>.png and p. walk3.py [save] models.. ; look at build/folk/rest/walk_<model>.png and .gif"""
import sys; R='E:/development/qfg5-demake/'; sys.path[:0]=[R+'tools',R+'build/folk']; A=sys.argv[1:]; sys.argv=sys.argv[:1]
import glob,numpy as np, castcut as C, model3d as M, walk1 as V
from PIL import Image,ImageDraw
from scipy import ndimage as nd
G=np.array([*V.KEY],float); HIGH=V.HIGH; K=C.K
def key(q):     # bright green ground: what is greener than anything they wear, in the light or in the shadow; no green left on the rim
    r,g,b=q[...,0],q[...,1],q[...,2]; k=(g-np.maximum(r,b))/np.maximum(g,40); al=np.maximum(np.clip((.42-k)/.14,0,1),np.clip((158-g)/22,0,1)*(np.arange(len(g))[:,None]<900)); al=nd.gaussian_filter(nd.binary_opening(al>.5,iterations=2)*al,.8)
    ok=nd.binary_erosion(al>.95,iterations=3); i=nd.distance_transform_edt(~ok,return_distances=False,return_indices=True); near=al<.999; near=nd.binary_dilation(near,iterations=2); a=q.copy(); a[near]=q[i[0],i[1]][near]; return np.dstack([a,al*255])
def sheet(m,v,h):
    s=np.asarray(Image.open(V.I+f'walk_{m}_{v}_{h}.png').convert('RGB')).astype(float); f=sorted(glob.glob(R+f'build/folk/rest/w{m}_{v}_{h}_*.png'))[-1]; q=Image.open(f).convert('RGB').resize((1536,1024),Image.LANCZOS)
    sil=np.abs(s-np.array(V.ground(m))).max(2)>9; sil=nd.binary_closing(sil,iterations=2); lab,_=nd.label(~sil); sil|=(np.bincount(lab.ravel())<700)[lab]
    q=np.asarray(q).astype(float); g=[0,2,1] if m in V.BLUE else [0,1,2]; a=key(q[...,g])[...,g+[3]];
    al=a[...,3]/255; lab,_=nd.label(al>.3); n=np.bincount(lab.ravel()); al=al*((n>2500)[lab]&(lab>0)); w=(sil&(al>.6)).astype(float)
    b=lambda x: nd.gaussian_filter(x*w[...,None],(20,20,0))/np.maximum(nd.gaussian_filter(w,20),.02)[...,None]
    a[...,:3]=(a[...,:3]+.35*(b(s)-b(a[...,:3]))).clip(0,255); return Image.fromarray(np.dstack([a[...,:3],al*255]).clip(0,255).astype('uint8'))
HEADOF={(70,'front'):{i:7 for i in range(8)},(71,'front'):{i:7 for i in range(8)},(73,'front'):{i:7 for i in range(8)}}
for m_ in (103,104,105): HEADOF[m_,'front']={i:1 for i in range(8)}; HEADOF[m_,'back']={i:0 for i in range(8)}
HEADOF[103,'side']=HEADOF[105,'side']={3:2,7:6}
# klein lifts and lowers the heads seen from the front: the one of this frame on all of them, where the model has its head
def top(m,h,i,v='front'):     # of the model's head on the sheet: middle, upper edge
    s=np.asarray(Image.open(V.I+f'walk_{m}_{v}_{h}.png').convert('RGB')).astype(float)[:,i*384:i*384+384]; a=np.abs(s-np.array(V.ground(m))).max(2)>9; y=np.nonzero(a.any(1))[0][0]; return round(np.nonzero(a[y+20:y+60].any(0))[0][[0,-1]].mean()),y
def sethead(c,at,head,hat,hair=False):
    c=np.asarray(c.convert('RGBa')).astype(float); q=nd.shift(np.asarray(head.convert('RGBa')).astype(float),(at[1]-hat[1],at[0]-hat[0],0),order=1)
    y,x=np.mgrid[:c.shape[0],:c.shape[1]]; y=y-at[1]; x=np.abs(x-at[0]); w=((y<118)|((y<158)&(x<58-np.clip(y-100,0,99)*.5))).astype(float); w=((y<62)|((y<168)&(x<80))).astype(float) if hair else w; w=nd.gaussian_filter(w,(3,3) if hair else (9,6))[...,None]; return Image.fromarray((c*(1-w)+q*w).clip(0,255).astype('uint8'),'RGBa').convert('RGBA')
def clean(c):     # flecks of the head that was there before
    a=np.array(c); lab,_=nd.label(a[...,3]>60); n=np.bincount(lab.ravel()); a[...,3]=np.where(nd.binary_dilation((n>1200)[lab]&(lab>0),iterations=3),a[...,3],0); return Image.fromarray(a)
def noends(c):     # loose ends of the red sash, in some frames only: filled with the skirt beside them
    a=np.asarray(c).astype(float); red=(a[...,3]>120)&(a[...,0]>a[...,1]*1.75)&(a[...,0]>90); n=red.sum(1); b=np.nonzero(n>.6*n[350:620].max())[0]; b=b[(b>350)&(b<620)].max()+3
    bad=(a[...,3]>120)&(a[...,0]>a[...,1]*1.45)&(a[...,2]<a[...,1]*1.05); X=np.nonzero(a[b+120,:,3]>200)[0]; bad[:,:X.min()]=False; bad[:,X.max():]=False; bad[:b]=False; bad[b+190:]=False; seed=nd.binary_opening(red&bad,iterations=3); bad=nd.binary_dilation(nd.binary_propagation(seed,mask=bad),iterations=6); bad[:b]=False; bad&=a[...,3]>120
    if not bad.any(): return c
    ok=~bad&(a[...,3]>200)&(a[...,1]>135)&(a[...,2]>110); ok[:b]=False; out=a.copy()
    for y in np.nonzero(bad.any(1))[0]:
        x=np.nonzero(ok[y])[0]; q=np.nonzero(bad[y])[0]
        for k in range(3): out[y,q,k]=np.interp(q,x,a[y,x,k])
    w=nd.gaussian_filter(bad.astype(float),2)[...,None]; f=np.dstack([nd.gaussian_filter(out[...,k],1.5) for k in range(3)]); out[...,:3]=np.where(bad[...,None],f,out[...,:3]); return Image.fromarray(out.clip(0,255).astype('uint8'))
def frames(m,S,high):
    f=high*S*K*1.2/HIGH; fx=high*S*K/HIGH*1.2      # one scale for all; sprite pixels are 1.2 times as tall as wide, the picture is not
    C.HEAD['w']=.19; C.EYES['w']=.65; out={}
    for l,v in enumerate(('side','front','back'),1):
        T=[sheet(m,v,h) for h in (0,1)]
        for h in (0,1):
            t=T[h]
            for i in range(4):
                c=t.crop((i*384,0,i*384+384,1024)); n=HEADOF.get((m,v),{}).get(h*4+i); c=c if n is None else sethead(c,top(m,h,i,v),T[n//4].crop((n%4*384,0,n%4*384+384,1024)),top(m,n//4,n%4,v),103<=m<=105); c=clean(c); c=noends(c) if (m,v,h*4+i) in ((103,'side',0),(103,'front',2),(103,'front',4),(103,'front',6)) else c; c=c.convert('RGBa').resize((round(384*fx),round(1024*f)),Image.LANCZOS).convert('RGBA'); bb=c.getbbox(); out[l,h*4+i]=(c,bb)
    return out,f
def step(m):     # sprite pixels covered in a frame: twice what a foot moves back, over eight
    md=M.Model(m); mv,F=V.frames(m); P=[M.points(md,mv,f) for f in range(F[0],F[-1]+3)]; n=[i for i,p in enumerate(md.parts) if 'foot' in p[0].lower()]; r=[np.ptp([p[i][:,ax].mean() for p in P]) for i in n for ax in (0,1)] or [0]; return max(r)*2/8
if __name__=='__main__':
    S=C.scale()
    for m in [int(a) for a in A if a.isdigit()]:
        high=np.ptp(np.concatenate(M.points(M.Model(m),M.Moves(m*100),0))[:,2]); D,f=frames(m,S,high); cx=round(384*f)/2; gy=964*f
        page=Image.new('RGB',(8*230,3*560),(196,70,170)); 
        for (l,c),(im,bb) in D.items():
            B=[b for (l2,_),(_,b) in D.items() if l2==l]; half=int(np.ceil(max(max(cx-b[0],b[2]-cx) for b in B)/K)); h=int(np.ceil((gy-min(b[1] for b in B))/K/1.2)); size=(round((2*half+2*C.M)*K),round((h+2*C.M)*K*1.2)); x0,y0=round(cx-size[0]/2),round(gy+C.M*K*1.2-size[1])
            a=im.getchannel('A'); q=C.plain(im.crop(bb),'w'); z=Image.new('RGBa',im.size); z.paste(q.convert('RGBa'),bb[:2]); o=z.convert('RGBA').crop((x0,y0,x0+size[0],y0+size[1]))
            if 'save' in A: n=R+f'art/hero/10-{m}-{l}-{c}'; o.save(n+'.png'); o.convert('RGBa').resize((2*half+2*C.M,h+2*C.M),Image.BOX).convert('RGBA').save(n+'p.png')
            page.paste(o,(c*230+115-o.width//2,(l-1)*560+550-o.height),o)
        page.save(R+f'build/folk/rest/walk_{m}.png'); print(m,'step %.1f'%(step(m)*S),flush=True)
        g=[]
        for c in range(8):
            t=Image.new('RGB',(3*230,560),(108,132,96)); [t.paste(page.crop((c*230,l*560,c*230+230,l*560+560)),(l*230,0)) for l in range(3)]; g.append(t)
        g[0].save(R+f'build/folk/rest/walk_{m}.gif',save_all=True,append_images=g[1:],duration=110,loop=0)
