"""Any monster for the battle screen, as foe.py does the invader: painted once ready, the painting laid on QFG5's model, every frame drawn with that paint.
monster.py sheet|paint|page [models]   monster.py frames <model> <take>   monster.py versus <model>      (paint with Fooocus's Python)"""
import sys; A=sys.argv[1:]; R='E:/development/qfg5-demake/'; W=R+'build/folk/foe/'; sys.path[:0]=[R+'tools',R+'build/folk']
import numpy as np, os
from PIL import Image
G=np.array([108,132,96.]); TURN=-29; DOWN=8; CW,CH=832,1088; FINE=2; TALL=480; MOST=13      # TALL: pixels of a frame's ready figure; MOST: frames of one animation
# model: (ready, the other animations the battle uses (src/battle.cpp, g_moves), who)
C={69:(9,(12,8,3,1,20),'greek hoplite warrior, bronze corinthian helmet with a tall purple horsehair crest, bronze muscle cuirass, purple tunic, bare muscular arms and thighs, purple and bronze greaves, sandals, short sword, beside him a tall dark grey shield with a silver helmet emblem'),
75:(8,(0,11,6,4,2,1),'fierce barbarian chieftain, pale yellowish bone helmet shaped like a horned beast skull with long curved horns and glowing red eyes, light grey steel plate armour with iron spikes, golden shoulder plates, raising a spiked iron mace, black leather boots, beside him a round wooden shield with a red wheel and iron rim'),
76:(0,(1,5,2,6),'fat old wizard with a long white beard, red pointed cap with a gold band, sleeveless dark blue shirt with a big red and gold eye emblem on the chest, thick bare arms with red wristbands, wide white baggy trousers, red boots'),
79:(0,(3,9,4,6,5),'merman warrior, pale green skin, black hair and beard, green cap, bare muscular chest, golden bracelets, long green scaly fish tail instead of legs, steel sword'),
80:(0,(1,2,12,13,15,6,4,3),'huge hulking green crocodile monster standing upright, wide open red mouth with yellow fangs, thick scaly dark green arms with claws, ribbed yellow brown belly, short thick legs'),
81:(9,(2,3,8,5,4,10),'dark blue sea dragon swimming towards the viewer, flat horned head, wide blue flippers like wings, spiny back'),
82:(9,(1,12,7,4,3,10),'dark crimson monstrous spiny shark seen from the front, wide grinning mouth with white fangs, pale eyes, long red spines and fins'),
83:(6,(9,10,11,8,4,0,7),'floating ghost, pale grey skeleton with a white skull and ribcage, thin bony arms spread wide, tattered grey shroud trailing down instead of legs'),
84:(8,(0,11,12,7,5,2,1),'skeleton warrior, white bones, grinning skull, bare ribcage, holding a short sword, beside him a round shield quartered dark blue and olive yellow with an iron rim'),
85:(8,(1,11,12,7,4,2,0),'orange brown skeleton demon with a horned skull, ribcage, long bony snake tail instead of legs, holding a pale bone club, beside it a round dark iron shield with a coiled snake'),
86:(5,(4,6,3,1,0),'huge fat ogre thug with yellow green skin, black topknot hair with a red band, small yellow eyes, tusks, bare chest and belly, thick arms, red shorts with a black belt, raising a big wooden club over his shoulder, bare feet'),
87:(5,(4,6,3,1,0),'huge fat ogre thug with yellow green skin, black topknot hair with a purple band, small yellow eyes, tusks, bare chest and belly, thick arms, purple shorts with a black belt, raising a big wooden club over his shoulder, bare feet'),
88:(5,(4,6,3,1,0),'huge fat ogre thug with yellow green skin, short black hair, small yellow eyes, tusks, bare chest and belly, thick arms, brown shorts with a black belt, raising a big wooden club over his shoulder, bare feet'),
89:(7,(10,11,6,0,4,3),'boar headed beast man warrior, dark grey boar head with white tusks, dark studded leather armour with a brown fur collar, green belt, dark trousers, pale shin guards, black boots'),
90:(7,(10,11,6,0,4,3),'bear headed beast man warrior, black bear head, dark red brown leather armour, green belt, dark red trousers, brown boots'),
91:(7,(10,11,6,0,4,3),'black panther headed beast man warrior, black cat head with pointed ears, olive leather armour with a yellow stripe, brown belt, dark teal trousers, brown boots with golden cuffs'),
92:(7,(10,11,6,0,4,3),'boar headed beast man warrior, grey brown boar head with white tusks, cream linen tunic, grey chain mail sleeves and leggings, green belt, tan boots'),
93:(7,(10,11,6,0,4,3),'brown bear headed beast man warrior, cream fur collar, red brown leather armour, red belt, brown trousers, tan boots'),
94:(7,(10,11,6,0,4,3),'tan cougar headed beast man warrior, cougar head with pointed ears, white linen tunic, red belt, brown trousers, grey steel shin guards, sandals'),
1074:(8,(11,6,4,2,18),'fierce barbarian archer, pale yellowish bone helmet shaped like a horned beast skull with curved ivory horns and glowing red eyes, bright light grey steel breastplate, dark red leather belt and loincloth, golden shoulder plates, light grey steel plate on the thighs with iron spikes, bronze knee guards, black leather boots, holding a long curved orange wooden bow in one hand and an arrow in the other, a brown leather quiver of arrows on his back'),
102:(6,(0,7,5,3,2,1),'green skinned goblin demon with long curved horns, grinning fanged face, raising a long scythe with a white blade, dark armour, a kite shield with a white skull on red and blue rays, green legs, one steel shin guard'),
77:(3,(0,1,2,7,4,5,6,8,9,10),'hydra, one thick coiled brown and olive scaled serpent body with three long necks and three dragon heads, each head with a wide spiny fan of pale skin behind it, ivory jaws with sharp teeth'),
95:(2,(4,3,11,7,8,0),'black winged demon, muscular night black skin, large black leathery bat wings, long curved silver white horns, glowing red eyes, white tusks, clawed hands and feet'),
96:(0,(2,3,7,1,5),'dark brown giant bat demon in flight, wide leathery bat wings with finger bones, small pointed ears, glowing red eyes, small fangs, furry body, clawed feet'),
97:(9,(6,7,8,5,3,1,10),'horned brute monster, tan hairless muscular upper body, bull like head with dark red curved horns, small red eyes, grinning white fangs, black hair down the middle of the chest, dark brown shaggy fur from the waist down'),
100:(4,(0,),'red dragon, crimson scales, pale ribbed belly and throat, red leathery wings, long neck, two pale horns, long tail, four clawed legs'),
114:(4,(0,),'blue dragon, deep blue scales, pale ribbed belly and throat, turquoise leathery wings, long neck, two pale horns, long tail, four clawed legs')}
HIDE={1074:('shield','SWORD h','left hand','right hand')}      # a number over 1000: the same model with other things in its hands (the invader's archer)
def proj(p):
    c,q=np.cos(np.radians(TURN+90)),np.sin(np.radians(TURN+90)); cd,sd=np.cos(np.radians(DOWN)),np.sin(np.radians(DOWN))
    x,near,z=p[:,0]*-c+p[:,1]*q,p[:,1]*c+p[:,0]*q,p[:,2]; return np.stack([x,z*cd-near*sd,near*cd+z*sd],1)      # right, up, towards us
def raster(tris,ids,extra,w,h):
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
class Geo:
    """The model ready, and where each of its points is on the sheet that is painted."""
    def __init__(s,m):
        import model3d as M
        s.M=M; s.m=m; s.n=m%1000; s.full=M.Model(s.n); s.keep=[i for i,q in enumerate(s.full.parts) if q[0] not in HIDE.get(m,())]
        class X: pass
        s.md=X(); s.md.parts=[s.full.parts[i] for i in s.keep]; s.md.skins=s.full.skins; s.p=s.pts(M.Moves(s.n*100+C[m][0]),0); s.names=[q[0] for q in s.md.parts]; s.sh=[n=='shield' for n in s.names]
        v=np.concatenate([proj(q) for q,h in zip(s.p,s.sh) if not h]); lo,hi=v.min(0),v.max(0); s.S=min(950/(hi[1]-lo[1]),720/(hi[0]-lo[0])); s.tall=hi[1]-lo[1]
        s.x0=(lo[0]+hi[0])/2-CW/2/s.S; s.top=hi[1]+(CH-(hi[1]-lo[1])*s.S)/2/s.S; s.two=any(s.sh); s.sw=CW+384*s.two; s.shx=0
        if s.two: q=proj(s.p[s.sh.index(True)]); s.shx=CW+170-((q[:,0].min()+q[:,0].max())/2-s.x0)*s.S
        s.base=[np.stack([(proj(q)[:,0]-s.x0)*s.S+h*s.shx,(s.top-proj(q)[:,1])*s.S],1) for q,h in zip(s.p,s.sh)]
    def pts(s,mv,fr): p=s.M.points(s.full,mv,fr); return [p[i] for i in s.keep]
    def owner(s):
        o=np.full((CH,s.sw),-1)
        for h in ((0,1) if s.two else (0,)):
            T=[];I=[]
            for k,q in enumerate(s.p):
                if s.sh[k]!=h: continue
                f=s.md.parts[k][3][:,:3]; a=np.concatenate([s.base[k],proj(q)[:,2:]],1); T.append(a[f]); I+=[k]*len(f)
            r,_,_=raster(np.concatenate(T),I,np.zeros((len(I),3,1)),s.sw,CH); o[r>=0]=r[r>=0]
        return o
    def sheet(s):
        o=np.zeros((CH,s.sw,3))+G
        class X: pass
        for h in ((0,1) if s.two else (0,)):
            m2=X(); m2.parts=[q for q,x in zip(s.md.parts,s.sh) if x==h]; m2.skins=s.md.skins; b=(s.x0,s.top-CH/s.S,s.x0+CW/s.S,s.top)
            q=np.asarray(s.M.draw(m2,[q for q,x in zip(s.p,s.sh) if x==h],TURN,s.S,b,down=DOWN)).astype(float); q=q[:CH,:CW]; a=q[...,3:]/255.
            if h: dx=round(s.shx); ys,xs=np.nonzero(q[...,3]>0); x0,x1=xs.min(),xs.max()+1; o[:q.shape[0],x0+dx:x1+dx]=(q[...,:3]*a+o[:q.shape[0],x0+dx:x1+dx][:, :0].sum()*0+G*(1-a))[:,x0:x1]
            else: o[:q.shape[0],:q.shape[1]]=q[...,:3]*a+G*(1-a)
        return o.clip(0,255).astype('uint8')
N=[int(a) for a in A[1:] if a.isdigit()] or list(C)
if A[0]=='sheet':
    for m in N: Image.fromarray(Geo(m).sheet()).save(W+f's{m}.png'); print(m,flush=True)
elif A[0]=='paint':
    import people as P; run=P.painter()
    for m in N:
        run(np.asarray(Image.open(W+f's{m}.png').convert('RGB')),'gouache painting, 1990s Sierra adventure game VGA character art, realistic full body figure, '+C[m][2]+', realistic anatomy, dramatic warm side light from the left, strong deep shadows, rich texture, plain olive green background, crisp edges, visible brush strokes, painterly',
            'cartoon, comic, caricature, anime, disney, pixar, vector art, flat colours, flat shading, cel shading, line art, outlines, doll, toy, clip art, 3d render, low poly, plastic, blurry, pixelated, text, watermark, signature, scenery, ground shadow, extra limbs, extra fingers, second person, frame, border',
            {'e':(6,.52),'f':(1,.52)},.4,24,.6,W+f'p{m}_%s.png'); print('painted',m,flush=True)
elif A[0]=='page':
    for i in range(0,len(N),4):
        o=Image.new('RGB',(4*3*300,544),(30,30,30))
        for j,m in enumerate(N[i:i+4]):
            for k,n in enumerate((f's{m}',f'p{m}_e',f'p{m}_f')):
                if os.path.exists(W+n+'.png'): im=Image.open(W+n+'.png'); im=im.resize((300*im.width//832 if im.width>832 else 300,544)).crop((0,0,300,544)); o.paste(im,((j*3+k)*300,0))
        o.save(W+f'page{i//4}.png')
elif A[0]=='frames':
    import scipy.ndimage as nd
    m=N[0]; g=Geo(m); M=g.M; pic=np.asarray(Image.open(W+f'p{m}_{A[2]}.png').convert('RGB')).astype(float); g0=np.asarray(Image.open(W+f's{m}.png').convert('RGB')).astype(float); owner=g.owner()
    green=(np.abs(pic-G).max(2)<26)|((pic[...,1]>pic[...,0]+8)&(pic[...,1]>pic[...,2]+14))&(np.abs(pic-G).max(2)<60)
    lost=(owner>=0)&green&(np.abs(g0-G).max(2)>40); lost=nd.binary_dilation(nd.binary_opening(lost,iterations=2),iterations=2)&(owner>=0)&green      # what the painter left out (spikes, points): the model's own
    pic[lost]=g0[lost]; green&=~lost; layer=[]
    for k in range(len(g.names)):
        far=nd.binary_erosion(owner==k,iterations=9) if m in (95,97) else None      # klein's hands are a little larger than the model's and left their colour on the thigh
        ok=((far if far is not None and far.sum()>.3*(owner==k).sum() else nd.binary_erosion(owner==k,iterations=2))|(lost&(owner==k)))&~green
        if ok.sum()<30: layer.append(None); continue
        ix=nd.distance_transform_edt(~ok,return_distances=False,return_indices=True); L=pic[ix[0],ix[1]]; soft=np.stack([nd.gaussian_filter(L[...,c],3) for c in range(3)],2); w=nd.gaussian_filter((~ok).astype(float),1.5)[...,None]; layer.append(L*(1-w)+soft*w)
    flat=np.median(pic[(owner>=0)&~green],0)
    for k in range(len(g.names)):
        if layer[k] is None:      # never seen when ready: the model's own colours, toned to the painting
            sk=g.md.skins[min(g.md.parts[k][3][0,6],len(g.md.skins)-1)].reshape(-1,3).mean(0); layer[k]=np.zeros(pic.shape)+(sk*.5+flat*.5); print('not seen:',g.names[k])
    ppu=TALL/g.tall; out=R+'art/hero/'; lines=[]; ready=0
    for f in os.listdir(out):
        if f.startswith(f'11-{m}-') or f==f'11-{m}.txt': os.remove(out+f)
    for an in (C[m][0],)+C[m][1]:
        mv=M.Moves(g.n*100+an); step=-(-mv.frames//MOST)
        for cel,fr in enumerate(range(0,mv.frames,step)):
            p=g.pts(mv,fr); V=[proj(q) for q in p]; a=np.concatenate(V); fb=(np.floor(a[:,0].min())-2,np.floor(a[:,1].min())-2,np.ceil(a[:,0].max())+2,np.ceil(a[:,1].max())+2)
            w,h=round((fb[2]-fb[0])*ppu)*FINE,round((fb[3]-fb[1])*ppu)*FINE; T=[];I=[];E=[]
            for k,v in enumerate(V):
                fc=g.md.parts[k][3][:,:3]; t=np.stack([(v[:,0]-fb[0])*ppu*FINE,(fb[3]-v[:,1])*ppu*FINE,v[:,2]],1); T.append(t[fc]); I+=[k]*len(fc); E.append(g.base[k][fc])
            o,_,e=raster(np.concatenate(T),I,np.concatenate(E),w,h); q=np.zeros((h,w,4))
            for k in range(len(V)):
                mk=o==k
                if mk.any(): q[mk,:3]=np.stack([nd.map_coordinates(layer[k][...,c],[e[mk,1]-.5,e[mk,0]-.5],order=1,mode='nearest') for c in range(3)],1); q[mk,3]=255
            q[...,:3]*=q[...,3:]/255.; q=q.reshape(h//FINE,FINE,w//FINE,FINE,4).mean((1,3)); al=q[...,3:]; q[...,:3]=np.where(al>0,q[...,:3]/np.maximum(al,1e-6)*255,0); q=q.clip(0,255).astype('uint8')
            ys,xs=np.nonzero(q[...,3]>8); x0,x1,y0,y1=xs.min(),xs.max()+1,ys.min(),ys.max()+1
            if not lines: ready=y1-y0
            cw=-(-(x1-x0+48)//8)*8; ch=-(-(y1-y0+58)//48)*48; l=x0-(cw-(x1-x0))//2; t_=y1+29-ch; c=np.zeros((ch,cw,4),'uint8'); a0,b0=max(l,0),max(t_,0); a1,b1=min(l+cw,q.shape[1]),min(t_+ch,q.shape[0])
            c[b0-t_:b1-t_,a0-l:a1-l]=q[b0:b1,a0:a1]; Image.fromarray(c).save(out+f'11-{m}-{an}-{cel}.png'); lines.append(f'{an} {cel} {-fb[0]*ppu-l:.1f} {fb[3]*ppu-t_:.1f}'); print(m,an,cel,flush=True)
    open(out+f'11-{m}.txt','w').write(f'ready {ready}\n'+'\n'.join(lines)+'\n')
elif A[0]=='versus':
    m=N[0]; g=Geo(m); M=g.M; ppu=TALL/g.tall; at={}; L=[]
    for l in open(R+f'art/hero/11-{m}.txt').read().split('\n')[1:]:
        if l: a,f,x,y=l.split(); at[int(a),int(f)]=(float(x),float(y))
    for an in (C[m][0],)+C[m][1]:
        n=max(f for a,f in at if a==an)+1; L+=[(an,n//3),(an,2*n//3)] if an!=C[m][0] else [(an,0)]
    L=L[:9]; cw,ch=760,720; o=Image.new('RGB',(len(L)*cw//2,ch),(70,110,150))
    for i,(an,cel) in enumerate(L):
        mv=M.Moves(g.n*100+an); fr=cel*-(-mv.frames//MOST); p=g.pts(mv,fr); b=(-cw/4/ppu*2,-10/ppu*4,cw/4/ppu*2,(ch/2-10)/ppu*2)
        q=np.asarray(M.draw(g.md,p,TURN,ppu/2,b,down=DOWN)).clip(0,255).astype('uint8'); im=Image.fromarray(q,'RGBA'); o.paste(im,(i*cw//2,0),im)
        im=Image.open(R+f'art/hero/11-{m}-{an}-{cel}.png'); x,y=at[an,cel]; im=im.resize((im.width//2,im.height//2)); o.paste(im,(round(i*cw/2+cw/4-x/2),round(ch/2+(ch/2-10)-y/2)),im)
    o.save(R+f'build/versus{m}.png')
