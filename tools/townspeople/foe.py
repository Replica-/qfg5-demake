"""A monster for the battle screen, painted once and moved by QFG5's own animation: the painting is laid on the model as it stands ready, and every other
frame draws the model with that paint.   foe.py guide | frames | page"""
import sys; A=sys.argv[1:] if __name__=="__main__" else ["none"]; R='E:/development/qfg5-demake/'; W=R+'build/folk/foe/'; sys.path[:0]=[R+'tools',R+'build/folk']
import numpy as np, os
from PIL import Image
G=np.array([108,132,96.]); os.makedirs(W,exist_ok=True)
MODEL=74; READY=7408; TURN=-29; DOWN=8; S=12.5; CW,CH=832,1088      # the battle shows him turned like this; S = pixels to one of his units in the painting
HIDE=('bow01','bow02','quiver2','left bowhand','right arrowhand','Cylinder04','Cylinder05','Cylinder06')
def box(): return (-CW/2/S,-4.0,CW/2/S,-4.0+CH/S)
if A[0]=='size':
    import model3d as M
    md=M.Model(MODEL); p=M.points(md,M.Moves(READY),0)
    c,q=np.cos(np.radians(TURN+90)),np.sin(np.radians(TURN+90))
    for (n,v,_,f),w in zip(md.parts,p):
        x=w[:,0]*-c+w[:,1]*q; print('%-18s %4d faces  x %6.1f %6.1f  z %6.1f %6.1f'%(n,len(f),x.min(),x.max(),w[:,2].min(),w[:,2].max()))
S=11.5
def shot(md,p,hide=HIDE,b=None,fine=2):
    import model3d as M
    b=b or box(); keep=[i for i,q in enumerate(md.parts) if q[0] not in hide]
    class X: pass
    m2=X(); m2.parts=[md.parts[i] for i in keep]; m2.skins=md.skins
    return np.asarray(M.draw(m2,[p[i] for i in keep],TURN,S,b,down=DOWN,fine=fine))
if A[0]=='guide':
    import model3d as M
    md=M.Model(MODEL); p=M.points(md,M.Moves(READY),0)
    for tag,h in (('all',()),('sword',HIDE)):
        q=shot(md,p,h); a=q[...,3:]/255.; Image.fromarray((q[...,:3]*a+G*(1-a)).clip(0,255).astype('uint8')).save(W+f'guide_{tag}.png')
SW=1216; SHX=384        # the sheet: him without his shield, and the shield alone, this far to the right
def sheet():
    import model3d as M
    md=M.Model(MODEL); p=M.points(md,M.Moves(READY),0)
    q=shot(md,p,HIDE+('shield',)); o=np.zeros((CH,SW,4)); o[:,:CW]=q
    s=shot(md,p,tuple(n for n,_,_,_ in md.parts if n!='shield')); m=s[...,3]>0; ys,xs=np.nonzero(m); o[:,SHX:SHX+CW][m]=s[m]
    return o
if A[0]=='sheet':
    o=sheet(); a=o[...,3:]/255.; Image.fromarray((o[...,:3]*a+G*(1-a)).clip(0,255).astype('uint8')).save(W+'sheet.png'); Image.fromarray(o[...,3].astype('uint8')).save(W+'sheet_a.png')
if A[0]=='paint':
    import people as P; run=P.painter()
    run(np.asarray(Image.open(W+'sheet.png').convert('RGB')),'gouache painting, 1990s Sierra adventure game VGA character art, realistic full body figure, fierce barbarian raider standing ready turned slightly to the left, pale bone helmet shaped like a horned beast skull with curved ivory horns and glowing red eyes, dark leather hood, heavy dented grey iron plate armour with iron spikes on shoulders, elbows and knees, brown leather straps and brass buckles, bare hand raising a long straight steel sword, black leather boots, beside him a round grey steel shield with a black iron rim painted with a dark brown charging boar, realistic anatomy, dramatic warm side light from the left, strong deep shadows, worn metal texture, plain olive green background, crisp edges, visible brush strokes, painterly',
        'cartoon, comic, caricature, anime, disney, pixar, vector art, flat colours, flat shading, cel shading, line art, outlines, doll, toy, clip art, 3d render, low poly, plastic, blurry, pixelated, text, watermark, signature, scenery, ground shadow, extra limbs, extra fingers, second person, frame, border',
        {'a':(6,.52),'b':(6,.62),'c':(1,.58),'d':(3,.66)},.4,24,.45,W+'paint_%s.png'); print('painted',flush=True)

# ---- the model wearing the painting -------------------------------------------------------------------------------------------------------
PPU=6; FINE=2                # the frames: pixels to one of his units; drawn this many times finer and reduced
ANIMS={8:'ready',0:'chop',12:'swipe',6:'injured',4:'dodge',2:'death',18:'run'}        # as src/battle.cpp (g_moves) uses them
def proj(p):
    c,q=np.cos(np.radians(TURN+90)),np.sin(np.radians(TURN+90)); cd,sd=np.cos(np.radians(DOWN)),np.sin(np.radians(DOWN))
    x,near,z=p[:,0]*-c+p[:,1]*q,p[:,1]*c+p[:,0]*q,p[:,2]; return np.stack([x,z*cd-near*sd,near*cd+z*sd],1)      # right, up, towards us
def raster(tris,ids,extra,w,h):
    """tris: n,3,3 (x, y in pixels, depth); extra: n,3,k values at the corners. -> id, depth, extra for each pixel."""
    oid=np.full((h,w),-1); dep=np.full((h,w),-1e9); out=np.zeros((h,w,extra.shape[2]))
    for a,i,e in zip(tris,ids,extra):
        x0,y0=np.floor(a[:,:2].min(0)).astype(int).clip(0); x1,y1=np.ceil(a[:,:2].max(0)).astype(int)+1; x1,y1=min(x1,w),min(y1,h)
        area=(a[1,0]-a[0,0])*(a[2,1]-a[0,1])-(a[2,0]-a[0,0])*(a[1,1]-a[0,1])
        if x0>=x1 or y0>=y1 or abs(area)<1e-9: continue
        gy,gx=np.mgrid[y0:y1,x0:x1]+.5
        b1=((gx-a[0,0])*(a[2,1]-a[0,1])-(a[2,0]-a[0,0])*(gy-a[0,1]))/area; b2=((a[1,0]-a[0,0])*(gy-a[0,1])-(gx-a[0,0])*(a[1,1]-a[0,1]))/area; b0=1-b1-b2
        z=b0*a[0,2]+b1*a[1,2]+b2*a[2,2]; ok=(b0>=-1e-6)&(b1>=-1e-6)&(b2>=-1e-6)&(z>dep[y0:y1,x0:x1])
        if not ok.any(): continue
        dep[y0:y1,x0:x1][ok]=z[ok]; oid[y0:y1,x0:x1][ok]=i; out[y0:y1,x0:x1][ok]=np.stack([b0[ok],b1[ok],b2[ok]],1)@e
    return oid,dep,out
class Foe:
    def __init__(s,paint):
        import model3d as M, scipy.ndimage as nd
        s.M=M; s.md=M.Model(MODEL); s.use=[i for i,q in enumerate(s.md.parts) if q[0] not in HIDE]; s.names=[s.md.parts[i][0] for i in s.use]
        p=M.points(s.md,M.Moves(READY),0); b=box(); s.base=[]; pic=np.asarray(Image.open(paint).convert('RGB')).astype(float)
        owner=np.full((CH,SW),-1)
        for shield in (0,1):
            T=[];I=[]
            for k,i in enumerate(s.use):
                if (s.names[k]=='shield')!=shield: continue
                v=proj(p[i]); f=s.md.parts[i][3][:,:3]; a=np.stack([(v[:,0]-b[0])*S+shield*SHX,(b[3]-v[:,1])*S,v[:,2]],1); T.append(a[f]); I+=[k]*len(f)
            o,_,_=raster(np.concatenate(T),I,np.zeros((len(I),3,1)),SW,CH); owner[o>=0]=o[o>=0]
        for k,i in enumerate(s.use):
            v=proj(p[i]); s.base.append(np.stack([(v[:,0]-b[0])*S+(s.names[k]=='shield')*SHX,(b[3]-v[:,1])*S],1))
        g0=np.asarray(Image.open(W+'sheet.png').convert('RGB')).astype(float); sh=nd.binary_erosion(owner==s.names.index('shield'),iterations=14)      # the boar on his shield, which the painter made a blot of
        blot=sh&(pic[...,0]>pic[...,2]+14); grey=np.median(pic[sh&~blot],0); lum=nd.gaussian_filter(pic.mean(2),6); w=nd.gaussian_filter(nd.binary_dilation(blot,iterations=5).astype(float),3)[...,None]*sh[...,None]
        pic=pic*(1-w)+(grey*(lum/lum[sh].mean())[...,None])*w
        boar=sh&(g0[...,0]>g0[...,2]+22)&(g0.mean(2)<120); boar=nd.gaussian_filter(nd.binary_closing(boar,iterations=3).astype(float),2.2)>.5; w=nd.gaussian_filter(boar.astype(float),1.2)[...,None]
        rng=np.random.default_rng(4); tx=nd.gaussian_filter(rng.normal(size=boar.shape),(2,6)); tx/=tx.std(); pic=pic*(1-w*.92)+(np.array([84,48,36.])*(1+.12*tx[...,None]))*w*.92
        Image.fromarray(pic.clip(0,255).astype('uint8')).save(W+'paint_used.png')
        green=(np.abs(pic-G).max(2)<26)|((pic[...,1]>pic[...,0]+8)&(pic[...,1]>pic[...,2]+14)); s.layer=[]; s.owner=owner
        spike=np.zeros(owner.shape,bool); lum=g0.mean(2)      # the iron spikes down his legs, which the painter smoothed away (the user: "the legs are meant to have spikes"): the model's own, as bright steel
        legs=np.isin(owner,[k for k,n in enumerate(s.names) if 'thigh' in n or 'leg' in n]); spike=legs&~nd.binary_dilation(nd.binary_opening(legs,iterations=9),iterations=2)      # what sticks out of the legs
        spike=nd.binary_opening(spike,iterations=1); sh_=np.clip(lum/max(lum[spike].mean(),1),.55,1.35)[...,None]; pic[spike]=(np.array([196,200,208.])*sh_)[spike]; green&=~spike
        Image.fromarray(pic.clip(0,255).astype('uint8')).save(W+'paint_used.png')
        for k in range(len(s.use)):
            ok=(nd.binary_erosion(owner==k,iterations=2)|(spike&(owner==k)))&~green
            if ok.sum()<40: s.layer.append(None); print('nothing to be seen of',s.names[k]); continue
            ix=nd.distance_transform_edt(~ok,return_distances=False,return_indices=True); L=pic[ix[0],ix[1]]; soft=np.stack([nd.gaussian_filter(L[...,c],3) for c in range(3)],2)
            w=nd.gaussian_filter((~ok).astype(float),1.5)[...,None]; s.layer.append(L*(1-w)+soft*w)
    def frame(s,mv,f,fb):
        """One frame within the box fb (left, bottom, right, top in his units round his feet): RGBA."""
        import scipy.ndimage as nd
        p=s.M.points(s.md,mv,f); w,h=round((fb[2]-fb[0])*PPU)*FINE,round((fb[3]-fb[1])*PPU)*FINE; T=[];I=[];E=[]
        for k,i in enumerate(s.use):
            v=proj(p[i]); fc=s.md.parts[i][3][:,:3]; a=np.stack([(v[:,0]-fb[0])*PPU*FINE,(fb[3]-v[:,1])*PPU*FINE,v[:,2]],1); T.append(a[fc]); I+=[k]*len(fc); E.append(s.base[k][fc])
        o,_,e=raster(np.concatenate(T),I,np.concatenate(E),w,h); out=np.zeros((h,w,4))
        for k in range(len(s.use)):
            m=o==k
            if not m.any(): continue
            L=s.layer[k] if s.layer[k] is not None else s.layer[s.names.index('torso')]
            out[m,:3]=np.stack([nd.map_coordinates(L[...,c],[e[m,1]-.5,e[m,0]-.5],order=1,mode='nearest') for c in range(3)],1); out[m,3]=255
        out[...,:3]*=out[...,3:]/255.; o4=out.reshape(h//FINE,FINE,w//FINE,FINE,4).mean((1,3)); a=o4[...,3:]; o4[...,:3]=np.where(a>0,o4[...,:3]/np.maximum(a,1e-6)*255,0); return o4.clip(0,255).astype('uint8')
if A[0]=='try':
    F=Foe(W+f'paint_{A[1]}.png'); M=F.M; fb=(-60,-4,60,92); row=[]
    for an,fr in ((8,0),(8,2),(0,4),(0,8),(12,6),(6,6),(4,8),(2,8),(2,20),(18,4)):
        mv=M.Moves(MODEL*100+an); q=F.frame(mv,min(fr,mv.frames-1),fb); im=Image.new('RGB',(q.shape[1],q.shape[0]),(70,110,150)); im.paste(Image.fromarray(q),(0,0),Image.fromarray(q)); row.append(im)
    o=Image.new('RGB',(5*row[0].width,2*row[0].height))
    for i,im in enumerate(row): o.paste(im,(i%5*im.width,i//5*im.height))
    o.save(W+'try.png')

if A[0]=='frames':
    F=Foe(W+f'paint_{A[1]}.png'); M=F.M; fb=(-96,-10,96,104); out=R+'art/hero/'; lines=[]; gx,gy=-fb[0]*PPU,fb[3]*PPU; ready=0
    for an in ANIMS:
        mv=M.Moves(MODEL*100+an)
        for fr in range(mv.frames):
            q=F.frame(mv,fr,fb); ys,xs=np.nonzero(q[...,3]>8); x0,x1,y0,y1=xs.min(),xs.max()+1,ys.min(),ys.max()+1
            if an==8 and fr==0: ready=y1-y0
            w=-(-(x1-x0+48)//8)*8; h=-(-(y1-y0+58)//48)*48; l=x0-(w-(x1-x0))//2; t_=y1+29-h; c=np.zeros((h,w,4),'uint8'); sx0,sy0=max(l,0),max(t_,0); sx1,sy1=min(l+w,q.shape[1]),min(t_+h,q.shape[0])
            c[sy0-t_:sy1-t_,sx0-l:sx1-l]=q[sy0:sy1,sx0:sx1]; Image.fromarray(c).save(out+f'11-{MODEL}-{an}-{fr}.png'); lines.append(f'{an} {fr} {gx-l:.1f} {gy-t_:.1f}'); print(an,fr,w,h,flush=True)
    open(out+f'11-{MODEL}.txt','w').write(f'ready {ready}\n'+'\n'.join(lines)+'\n')
if A[0]=='versus':        # QFG5's own figure above ours, the same frames
    import model3d as M
    md=M.Model(MODEL); L=[(8,0),(0,3),(0,7),(12,5),(6,5),(4,7),(2,6),(18,3)]; fb=(-45,-6,45,92); cw,ch=round(90*PPU),round(98*PPU); o=Image.new('RGB',(len(L)*cw,2*ch+40),(70,110,150))
    from PIL import ImageDraw; d=ImageDraw.Draw(o); at={}
    for l in open(R+f'art/hero/11-{MODEL}.txt').read().split('\n')[1:]:
        if l: a,f,x,y=l.split(); at[int(a),int(f)]=(float(x),float(y))
    for i,(an,fr) in enumerate(L):
        mv=M.Moves(MODEL*100+an); p=M.points(md,mv,fr); keep=[k for k,q in enumerate(md.parts) if q[0] not in HIDE]
        class X: pass
        m2=X(); m2.parts=[md.parts[k] for k in keep]; m2.skins=md.skins; q=np.asarray(M.draw(m2,[p[k] for k in keep],TURN,PPU,fb,down=DOWN)).clip(0,255).astype('uint8'); im=Image.fromarray(q,'RGBA'); o.paste(im,(i*cw,20),im)
        im=Image.open(R+f'art/hero/11-{MODEL}-{an}-{fr}.png'); x,y=at[an,fr]; o.paste(im,(round(i*cw+45*PPU-x),round(ch+40+92*PPU-y)),im)
    d.text((8,4),"QFG5's own",fill='white'); d.text((8,ch+24),'painted',fill='white'); o.save(R+'build/foe_versus.png')
