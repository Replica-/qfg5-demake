"""Style G, every frame -> art/hero/styleG.  finalg.py [sheets, comma separated | heads]
The six heads of walking are the sample's (finalst.py); all others are painted by paintg.py, build/hero/g/h_*.png."""
import sys,json,os; sys.path[:0]=['build/hero']; pre=sys.argv[1] if len(sys.argv)>1 else ''; sys.argv=['finalst.py','G','n_none']
import numpy as np, finalst as F, src; from boots import boots,trousers,mend; from PIL import Image; from scipy import ndimage as nd
A=F.A; C=384; P=json.load(open('build/hero/plan.json')); Q=json.load(open('build/hero/plan140.json')); N=json.load(open('build/hero/plan3.json')); A.P={**P,'use':{**P['use'],**Q['use']}}
import hashlib
def golden(im):
    """Kept in build/hero/g/gold, as it is slow."""
    os.makedirs('build/hero/g/gold',exist_ok=True); f='build/hero/g/gold/'+hashlib.md5(im.tobytes()).hexdigest()+'.png'
    if os.path.exists(f):
        try: return Image.open(f).convert('RGB')
        except OSError: pass
    o=golden_(im); o.save(f+f'.{os.getpid()}.tmp','PNG'); 
    try: os.replace(f+f'.{os.getpid()}.tmp',f)
    except OSError: pass          # another process has just written it
    return o
def golden_(im):
    """The hair of every head gets the golds of the front one, by how light it is."""
    a=np.asarray(im).astype(float); m=nd.binary_closing(nd.binary_opening(F.hair(a),iterations=2),iterations=2)&~((a[...,2]>a[...,1]*.62)&(a[...,0]>a[...,1]*1.22)); L,n=nd.label(m)
    if not n: return im
    z=nd.sum(m,L,range(1,n+1)); m=np.isin(L,1+np.nonzero(z>z.max()*.08)[0])
    if m.sum()<600: return im
    w=nd.gaussian_filter(m.astype(float),2)[...,None]; l=a@[.3,.59,.11]; p,q=np.percentile(l[m],(3,97)); t=F.lo+(l-p)/max(25,q-p)*(F.hi-F.lo); g=np.stack([np.interp(t,F.rl,F.ramp[:,i]) for i in range(3)],-1)
    return Image.fromarray((a*(1-w)+g*w).clip(0,255).astype('uint8'))
def clean(im):
    """QFG3 draws a black line behind his hair; painted it is a black smear on the ground."""
    a=np.asarray(im).copy(); m=nd.binary_dilation(a.max(2)<66,iterations=13); m[:,int(C*.36):]=False; m[int(C*.7):]=False; i=a.astype(int); m&=~((i[...,0]>150)&(i[...,2]<i[...,0]*.55)); a[m]=src.BG
    d=nd.binary_dilation(a.max(2)<50,iterations=5); d[:int(C*.52)]=False; d[int(C*.86):]=False; d[:,:int(C*.5)]=False; a[d]=src.BG; return Image.fromarray(a)
own=set(F.H)|{'0:2:0'}
for nm,kind,ks in P['heads']+Q['heads']:
    f=f'build/hero/g/{nm}.png'
    if not os.path.exists(f): continue
    s=Image.open(f).convert('RGB')
    for j,k in enumerate(ks):
        if k not in own: A.CELL[k]=(golden((clean if k in ('23:1:0','23:1:6','26:0:0','27:0:1') else lambda q:q)(s.crop((j%4*C,j//4*C,j%4*C+C,j//4*C+C)))),kind)
# QFG4's fencing poses: bigger heads, from the side but for two; 17:0:6 is an arm, no head
A.SCALE[22]=1.45
for k,u in list(A.P['use'].items()):
    v=k.split(':')
    if '22' in v[:2] and len(v)>3 or v[0]=='22': A.P['use'][k]=['0:4:0' if k.endswith(('22:7:1','22:8:4')) else '0:0:0',u[1],u[2]]
    if k.endswith('17:0:6'): del A.P['use'][k]
# QFG4's back of the head is QFG3's; its climbing hero has skin like his vest: lighter
for k,u in A.P['use'].items():
    if u[0]=='49:3:0': u[0]='0:3:0'
def pale(im):
    a=np.asarray(im).astype(float); r,g,b=a[...,0],a[...,1],a[...,2]; m=(r>g*1.25)&(r<200)&(b>g*.62)&(r>70); m[int(C*.8):]=False; w=nd.gaussian_filter(m.astype(float),2)[...,None]
    return Image.fromarray((a*(1-w)+(a*[1.35,1.5,1.42]).clip(0,240)*w).astype('uint8'))
for k in list(A.CELL):
    if k.startswith('53:'): A.CELL[k]=(pale(A.CELL[k][0]),A.CELL[k][1])
# heads that could not be painted where they are: another of the same angle
def lend(key,t,dx=0,dy=0):
    n=':'.join(map(str,key)); u=A.P['use'].get(n) or A.P['use'].get(n[2:]) or HAIR[key]; A.P['use'][n]=[t,u[1]+dx,u[2]+dy]
def hair(key):
    a=np.asarray(src.cel(*key)).astype(int); r,g,b=a[...,0],a[...,1],a[...,2]; m=nd.binary_opening((a[...,3]>0)&(r>120)&(g>r*.6)&(b<g*.62)); m[int(a.shape[0]*.45):]=False; m[:,int(a.shape[1]*.5):]=False; L,n=nd.label(m); m=L==1+np.argmax(nd.sum(m,L,range(1,n+1))); y,x=np.nonzero(m); return ['',int(x.min())-1,int(y.min())-1]
HAIR={(3,28,0,3):hair((3,28,0,3))}
lend((3,28,0,3),'28:0:2')
for k in ((3,26,1,3),(3,27,1,3)): lend(k,'23:2:1'); A.KEEP.add(k)
def stars(a,key,sx,sy):
    """His magic: the sprite's own sparkles, each pixel a small glowing dot, over the picture that was painted without them."""
    if key[:2] not in ((3,15),(3,20),(4,17),(4,47),(4,48)): return a
    fire=key[1] in (47,48); im=src.raw(*key); m=np.pad((src.green if fire else src.dust if key[0]==4 else src.sparkles)(im).astype(float),A.M); c=np.pad(np.asarray(im)[...,:3].astype(float),((A.M,A.M),(A.M,A.M),(0,0))); h,w=a.shape[:2]
    if not m.any(): return a
    white=m*(c.min(2)>170); y,x=np.nonzero(m); core=np.zeros((h,w)); hot=np.zeros((h,w)); Y,X=np.mgrid[0:h,0:w]
    for i,j in zip(y,x):
        cy,cx=(i+.5)*sy,(j+.5)*sx; r=int(sy*1.6)+1; s=np.s_[max(0,int(cy)-r):int(cy)+r+1,max(0,int(cx)-r):int(cx)+r+1]; d=np.hypot((Y[s]-cy)/sy,(X[s]-cx)/sx)
        core[s]=np.maximum(core[s],np.clip(1.25-1.5*d,0,1)); hot[s]=np.maximum(hot[s],np.clip(1-2.2*d,0,1)*(1 if white[i,j] else .55))
    glow=np.clip(nd.gaussian_filter(m.repeat(1,0),1.1),0,1); glow=np.asarray(Image.fromarray(glow.astype('float32')).resize((w,h),Image.BICUBIC))*.75
    k=np.clip(np.maximum(core,glow),0,1)[...,None]; c0,c1=(np.array([60,226,84.]),np.array([205,255,215.])) if fire else (np.array([255,214,92.]),np.array([255,252,214.])); col=c0+(c1-c0)*np.clip(hot+core*.35,0,1)[...,None]
    o=a.astype(float); al=o[...,3:]/255; na=k+al*(1-k); rgb=(col*k+o[...,:3]*al*(1-k))/np.maximum(na,1e-3); return np.dstack([rgb,na*255]).clip(0,255).astype('uint8')
def tidy(a,key):
    """Specks far from him go, except where the sprite has them."""
    if key[1]==28 or key[1] not in src.BIG: return a
    L,n=nd.label(a[...,3]>20)
    if n>1: z=nd.sum(L>0,L,range(1,n+1)); a=a.copy(); a[...,3][~np.isin(L,[0,1+int(np.argmax(z))])]=0
    return a
from mendlist import mendlist
def strike(c0,srcp,key,sx,sy):
    """The blow from overhead: he leans into it, his face behind the shoulder and the sleeve. The head goes behind the body here."""
    n=':'.join(map(str,key)); u=A.P['use'].pop(n,None); v=A.P['use'].pop(n[2:],None); o=A.frame(key,c0,srcp,sx,sy).astype(float)
    if u: A.P['use'][n]=u
    if v: A.P['use'][n[2:]]=v
    M=A.M; h,w=o.shape[:2]; Y,X=np.mgrid[0:h,0:w]; gy=Y/sy-M; gx=X/sx-M; dy=11 if key[1]==26 else 0; R,G,B=o[...,0],o[...,1],o[...,2]
    old=(gy<18.5+dy)&(gx<27)&((R>150)&(B<R*.72)|(R>125)&(G>R*.62)&(B<R*.5)); old=nd.binary_closing(nd.binary_opening(old,iterations=1),iterations=4)&(o[...,:3].min(2)<150)&(gy<18.5+dy); old=nd.binary_dilation(old,iterations=3)&(o[...,:3].min(2)<175)&(gx<27); o[...,3]*=1-nd.gaussian_filter(old.astype(float),1)
    top=(gy<14.6+dy)&(gx<26)&(o[...,:3].min(2)<170); o[...,3][top]=0      # nothing of the painted head above the sleeve
    cell=np.asarray(A.CELL['23:2:1'][0]).astype(float); f=np.abs(cell-A.BG).max(2); cr,cg,cb=cell[...,0],cell[...,1],cell[...,2]; m=(f>30)&((cr>135)&(cg>cr*.6)&(cb<cg*.72)|(cr>120)&(cg>cr*.5)&(cg<cr*.86)&(cb<cr*.75)&(cr-cb>45)&(cr+cg>235)); m=nd.binary_fill_holes(nd.binary_closing(nd.binary_opening(m,iterations=2),iterations=6))&(cell.min(2)<165); L,k=nd.label(m); m=L==1+np.argmax(nd.sum(m,L,range(1,k+1))); ys,xs=np.nonzero(m[:int(C*.66)]); W,H=round(26*sx*STRIKE[2]),round(21.67*sy*STRIKE[2])
    im=Image.fromarray(np.dstack([cell,nd.gaussian_filter(m.astype(float),1.2)*255]).clip(0,255).astype('uint8')).rotate(STRIKE[3],Image.BICUBIC).resize((W,H),Image.LANCZOS); q=np.zeros((h,w,4)); x0=round((STRIKE[0]+M)*sx-xs.min()*W/C); y0=round((STRIKE[1]+dy+M)*sy-ys.min()*H/C)
    a=np.asarray(im).astype(float); a[int(.86*H):,:,3]=0; ya,xa=max(0,y0),max(0,x0); yb,xb=min(h,y0+H),min(w,x0+W); q[ya:yb,xa:xb]=a[ya-y0:yb-y0,xa-x0:xb-x0]; q[...,3]*=np.clip((STRIKE[4]+dy-gy)*.9,0,1)
    fa,ba=o[...,3:]/255,q[...,3:]/255; na=fa+ba*(1-fa); o=np.dstack([(o[...,:3]*fa+q[...,:3]*ba*(1-fa))/np.maximum(na,1e-3),na*255])
    f=nd.gaussian_filter(np.asarray(Image.fromarray(np.pad(np.asarray(src.cel(*key))[...,3]>0,M).astype('float32')).resize((w,int((np.asarray(src.cel(*key)).shape[0]+2*M)*sy)),Image.BICUBIC)).astype(float),sx*.4); f=np.pad(f,((0,max(0,h-f.shape[0])),(0,0)))[:h]; f=np.clip((f-.35)*4,0,1)*(gx<22)*(gy>15+dy)*(gy<30+dy); L=np.array([112,68,52.]); a0=o[...,3:]/255; f=f[...,None]*(1-a0); na=a0+f; o=np.dstack([(o[...,:3]*a0+L*f)/np.maximum(na,1e-3),na*255])
    # the hem is whole down to the bottom, where the game lets it fade
    low=(gy>gy.max()-M-6); solid=nd.binary_fill_holes(np.abs(c0.astype(int)-[108,132,96]).max(2)>26); al=nd.gaussian_filter((nd.binary_opening(solid,iterations=2)).astype(float),1); o[...,3]=np.where(low,np.maximum(o[...,3],al*255),o[...,3]); d=low&(o[...,0]<o[...,2]+26)&(gy>gy.max()-M-5)&(gx<33); g=nd.gaussian_filter(nd.binary_dilation(d,iterations=3).astype(float),1.5)[...,None]*low[...,None]; o[...,:3]=o[...,:3]*(1-g)+np.array([38,56,58.])*g
    return o.clip(0,255).astype('uint8')
STRIKE=(5.0,3.3,.78,6,18)     # left and top of the hair in the sprite's pixels, size, turn, where the nape ends
def combat(a,key,sx,sy):
    """Battle frames held against the sprite: nothing but hair outside its outline, no holes inside it, its own flames, no boot at the end of a thigh."""
    if key[1] not in src.BIG: return a
    im=np.asarray(src.cel(*key)); M=A.M; h,w=a.shape[:2]; up=lambda m:np.asarray(Image.fromarray(np.pad(m,M).astype('float32')).resize((w,int((m.shape[0]+2*M)*sy)),Image.BICUBIC)); fit=lambda q:np.pad(q,((0,max(0,h-q.shape[0])),(0,0)),mode='edge')[:h]
    al=im[...,3]>0; S=nd.gaussian_filter(fit(up(al.astype(float))),sx*.5); o=a.astype(float).copy(); r,g,b=o[...,0],o[...,1],o[...,2]; Y=np.arange(h)[:,None]/h
    if key[1]==28 and 3<=key[3]<6:
        q=im.astype(int); X=np.arange(al.shape[1])[None]/al.shape[1]; R,G,B=q[...,0],q[...,1],q[...,2]; f=al&(R>G*1.7)&(R>90)&(B<110)&(X>.42)|al&(R>220)&(G>90)&(B<90)&(X>.5)
        yy=np.arange(al.shape[0])[:,None]/al.shape[0]; body=nd.binary_opening(al,np.ones((9,9))) if key[3]>4 else np.zeros_like(al); f&=(yy<.5)&~nd.binary_dilation(body,iterations=1)
        if key[3]==5: f&=X>.62; red=(r>95)&(g<r*.42)&(b<r*.45)&(np.arange(w)[None]/w>.55)&(Y<.5); red=nd.binary_dilation(red,iterations=4)&((r>g*1.7)|(np.abs(r-g)<30)&(b<g)); o[...,3]*=1-nd.gaussian_filter(red.astype(float),1).clip(0,1)
        near=nd.binary_dilation(fit(up(f.astype(float)))>.1,iterations=int(sx*2.2)); xx=np.arange(w)[None]/w
        ball=(r>205)&(g>130)&(b<130); hand=(r>150)&(g>r*.5)&(b>r*.4)&(g<r*.85); body=nd.binary_dilation(nd.binary_opening(S>.5,iterations=int(sx)),iterations=1)
        keep=nd.gaussian_filter(nd.binary_opening(ball|hand|((r>170)&(np.abs(r-b)<50)),iterations=2).astype(float),1); o[...,3]*=np.where(near&(xx>.42)&(Y<.5)&(key[3]<5),keep.clip(0,1),1)
        c=np.stack([nd.median_filter(np.where(f,q[...,i],0),1) for i in range(3)],-1).astype(float); W=nd.gaussian_filter(f.astype(float),.6); C3=np.stack([nd.gaussian_filter(c[...,i]*f,.6)/np.maximum(W,1e-3) for i in range(3)],-1)
        k=np.clip(fit(up(nd.gaussian_filter(f.astype(float),.45)))*1.5,0,1)[...,None]; col=np.stack([fit(up(C3[...,i])) for i in range(3)],-1); col=(col*[1.15,1.1,1]).clip(0,255)
        A0=o[...,3:]/255; solid=(nd.gaussian_filter((ball|hand).astype(float),1)[...,None]>.5)*A0; k=k*(1-solid); na=k+A0*(1-k); o[...,:3]=(col*k+o[...,:3]*A0*(1-k))/np.maximum(na,1e-3); o[...,3]=(na*255)[...,0]
        return o.clip(0,255).astype('uint8')
    gold=nd.binary_dilation((r>140)&(g>r*.6)&(b<g*.72),iterations=3)&(Y<.55); far=nd.distance_transform_edt(S<.5); out=np.clip(1.5-(far-sx*1.9)/3,0,1); o[...,3]*=np.where(gold|(Y>.8),1,out)
    inside=nd.distance_transform_edt(S>.5)>sx*1.0; hole=inside&(o[...,3]<235)&(Y<.9)&nd.binary_fill_holes(o[...,3]>120)      # only what is closed all round
    if hole.any():
        i=nd.distance_transform_edt(~(nd.binary_erosion(o[...,3]>250,iterations=3)),return_distances=False,return_indices=True); v=nd.gaussian_filter(nd.binary_dilation(hole,iterations=2).astype(float),1.2)[...,None]; o[...,:3]=o[...,:3]*(1-v)+o[...,:3][i[0],i[1]]*v; o[...,3]=np.maximum(o[...,3],np.where(hole,255,0))
    if key[:3]==(3,27,1) and key[3] in (1,2,4):
        xx=np.arange(w)[None]/w; l=o[...,:3].max(2); m=nd.binary_dilation(((l<48)|(o[...,:3].min(2)>90))&(Y>.84)&(xx>.55),iterations=3)&(Y>.83); v=nd.gaussian_filter(m.astype(float),2)[...,None]; o[...,:3]=o[...,:3]*(1-v)+(np.array([34,58,62.])+l[...,None].clip(0,60)*.2)*v
    return o.clip(0,255).astype('uint8')
FIX=json.load(open('build/hero/planfix.json')); A.P['use'].update(FIX['use']); BEST=json.load(open('build/hero/g/best.json')) if os.path.exists('build/hero/g/best.json') else {'heads':{},'cels':{}}
for nm,kind,ks in FIX['heads']:
    for j,k in enumerate(ks):
        f=f'build/hero/g/{nm}{BEST["heads"].get(k,"")}.png'
        if os.path.exists(f): A.CELL[k]=(golden(Image.open(f).convert('RGB').crop((j%4*C,j//4*C,j%4*C+C,j//4*C+C))),kind)
A.P['use']['3:20:0:9'][0]='20:0:6'
for k in ['4:49:4:7']+[f'4:49:6:{i}' for i in range(8)]: A.P['use'][k][0]='2:6:0'     # seen from behind
A.SHIFT=json.load(open('build/hero/g/shifts.json')) if os.path.exists('build/hero/g/shifts.json') else {}
import functools
@functools.lru_cache(8)
def sheet(f): return np.asarray(Image.open(f).convert('RGB'))
if __name__=='__main__':
    n=0; no=[]
    for nm,fr,sx,sy in N['bodies']:
        fn=f'build/hero/g/{nm}_c.png'
        if nm.startswith('n_g4') or pre and nm not in pre.split(',') or not os.path.exists(fn): continue
        a=sheet(fn); s=sheet(f'build/hero/sheets/{nm}.png')
        for key,x,y,w,h in fr:
            key=tuple(key)
            if key==(4,17,0,6): continue   # not wanted, like the fencing poses
            big=key[1] in src.BIG; k='-'.join(map(str,key)); c0=a[y:y+h,x:x+w]; b=BEST['cels'].get(k)
            if b: c0=sheet(f'build/hero/g/alt/{nm}_{b}.png')[y:y+h,x:x+w]
            if big and os.path.exists(f'build/hero/g/v/{nm}.png'): c0=sheet(f'build/hero/g/v/{nm}.png')[y:y+h,x:x+w]     # with the closed leather of paintvest.py
            if big and os.path.exists(f'build/hero/g/w/{nm}.png'): c0=sheet(f'build/hero/g/w/{nm}.png')[y:y+h,x:x+w]     # with the shields of shields.py
            u=A.P['use'].get(':'.join(map(str,key))) or A.P['use'].get(':'.join(map(str,key[1:])))
            if not u or u[0] not in A.CELL: no.append(k)
            if not big: c0=mend(c0,key,sx,sy); c0=c0 if key[1]==22 else boots(c0,key,sx,sy)
            im=Image.fromarray(tidy(strike(c0,s[y:y+h,x:x+w],key,sx,sy),key) if key in ((3,26,1,3),(3,27,1,3)) else stars(combat(tidy(A.frame(key,c0,s[y:y+h,x:x+w],sx,sy),key),key,sx,sy),key,sx,sy)); im=Image.fromarray(mendlist(np.asarray(im.convert('RGBA')),key)); im.save(F.OUT+k+'.png'); n+=1
            for d,o in N['same'].items():
                if o==k: im.save(F.OUT+d+'.png'); n+=1
    print(n,'frames; no painted head:',no)
