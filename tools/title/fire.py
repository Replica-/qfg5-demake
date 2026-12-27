# a loop of moving fire for the menu's lettering, from klein's paintings: N1 (no flames) and G (with flames). The ten flames of G are cut out, and every
# letter plays through several of them, some mirrored, fitted to its width. (Flames painted anew came out too tall and cut by the big letters.)
# writes art/title_fire.png: FR frames, COLS beside each other, of the part W x H at X,Y of title.png (src/title.cpp), and build/look/fire.gif
import numpy as np, scipy.ndimage as nd
from PIL import Image
FR,COLS=60,5; X,Y,W,H=246,72,364,84; S=3; cw,ch=490,200; T='build/title/klein/'; f32=np.float32
ld=lambda p:np.asarray(Image.open(p).convert('RGB').resize((cw*S,ch*S),Image.LANCZOS)).astype(f32)
N,G=ld(T+'N1_00001_.png'),ld(T+'G_00001_.png'); TOP=int((36.6+90)*S*1.0)-int(16*S*0)   # rows of the enlarged logo: where the small letters begin
TOP=int(round((290+122)/1600*cw*S))   # measured on the 1600 wide painting
d=G-N; f=nd.gaussian_filter(np.maximum(.35*d[...,0]+.5*d[...,1]+.15*d[...,2],0)+.5*np.maximum(d[...,1],0),1); a=np.clip((f-9)/42,0,1); l,n=nd.label(a>.05); z=nd.sum(a,l,range(1,n+1)); root=set(np.unique(l[TOP-6*S:TOP+S]))-{0}; a*=np.isin(l,[i for i in root if z[i-1]>90])
a*=np.clip((TOP+5*S-np.arange(ch*S))/(7*S),0,1)[:,None]
u=lambda x:int(round((x+220)/1600*cw*S))   # columns as in build/look/noflame.png
FL=[(20,112),(138,218),(272,322),(364,442),(474,552),(578,612),(620,660),(716,802),(832,872),(914,990),(1018,1100)]; HI=34*S   # the flames; the N has two
spr=[]
for x0,x1 in FL:
    q=np.s_[TOP-HI:TOP+6*S,u(x0):u(x1)]; b=a[q]*np.clip((nd.gaussian_filter(G[q][...,0],1)-165)/45,0,1); hh,ww=b.shape; high=np.clip((HI-np.arange(hh))/HI,0,1)[:,None]; half=1-.75*high**1.3; b*=np.clip((half-np.abs(np.linspace(-1,1,ww))[None])/.18+.6,0,1)*np.clip((1-high)/.12,0,1)   # a flame tapers: no streaks of the big letters' lit edges
    b*=np.clip(np.minimum(np.arange(b.shape[1]),np.arange(b.shape[1])[::-1])/(1.5*S),0,1)[None]; spr.append(np.dstack([G[q]*b[...,None],b]))
rng=np.random.default_rng(7); tile=128
def noise(sig): e=nd.gaussian_filter(rng.normal(size=(tile*2,tile*8)),sig,mode='wrap'); return (e/e.std()).astype(f32)
n1,n2=noise(12),noise(6); at=lambda n,x,v:nd.map_coordinates(n,[v%n.shape[0],x%n.shape[1]],order=1,mode='grid-wrap')
K=6; wide=[0,1,3,4,7,9,10]; slim=[2,5,6,8,3,4]
seq=[]
for c in range(len(FL)):
    src=wide if c in wide else slim; o=[s for s in rng.permutation(src) if s!=c]; seq.append([(c,0),(o[0],1),(o[1%len(o)],0),(c,1),(o[2%len(o)],1),(o[3%len(o)],0)])
cwid,chei=cw*S,HI+6*S; base=np.asarray(Image.open('art/title.png').convert('RGB')).astype(f32); g=np.asarray(Image.open(T+'N1_00001_.png').convert('RGB').resize((cw,ch),Image.LANCZOS)).astype(f32)
cov=np.zeros((ch*S,cwid)); cov[(a>.03)]=1; cov=nd.gaussian_filter(nd.binary_dilation(cov>0,iterations=4*S)*1.,2*S)[::S,::S,None]; big=base.copy(); q=np.s_[16:216,190:680]; big[q]=big[q]*(1-cov)+g*cov
big[136:151,595:610]=base[136:151,595:610]; b0=big[Y:Y+H,X:X+W]; yy0=np.arange(chei); out=[]; sh=rng.permutation(len(FL))/len(FL)
for i in range(FR):
    t=i/FR; lay=np.zeros((ch*S,cwid,4),f32)
    for c,(x0,x1) in enumerate(FL):
        cx=(u(x0)+u(x1))/2; w0=u(x1)-u(x0); pad=4*S; wd=w0+2*pad; yy,xx=np.mgrid[:chei+8*S,:wd].astype(f32); yy-=8*S; up=np.clip((HI-yy)/HI,0,1.3); q=((t+sh[c])%1)*K; o=np.zeros(yy.shape+(4,),f32)
        vx=cx-wd/2+xx; dx=(at(n1,vx,yy+t*3*tile*2)*2.4+at(n2,vx+90,yy+t*4*tile*2)*1.)*S*up; dy=at(n2,vx+400,yy+t*4*tile*2)*1.*S*up
        for k in range(K):
            p=(q-k+K/2)%K-K/2
            if abs(p)>=1: continue
            s,mir=seq[c][k]; sp=spr[s]; sp=sp[:,::-1] if mir else sp; wgt=np.cos(p*np.pi/2)**.7; zy=1+.16*p; sx=(xx-pad+dx)*sp.shape[1]/w0; sy=HI-(HI-yy)/zy+dy+max(p,0)*4*S*np.minimum(up,1); m=np.dstack([nd.map_coordinates(sp[...,e],[sy,sx],order=1,mode='constant') for e in range(4)])
            core=nd.gaussian_filter(m[...,3],2); m=m*np.clip((wgt*1.7-(1-core))/.45,0,1)[...,None]; o=m+o*(1-m[...,3:])   # it shrinks to its heart, not to a ghost
        X0=int(round(cx-wd/2)); Y0=TOP-HI-8*S; r=np.s_[Y0:Y0+o.shape[0],X0:X0+wd]; lay[r]=o+lay[r]*(1-o[...,3:])
    s=lay.reshape(ch,S,cw,S,4).mean((1,3))[Y-16:Y-16+H,X-190:X-190+W]; fl=1+.04*np.sin(2*np.pi*(5*t+np.arange(W)/70))[None,:,None]; glow=nd.gaussian_filter(s[...,3],(6,6))[...,None]*np.array([30,13,0]); out.append((b0*(1-s[...,3:])+s[...,:3]*fl+glow*(1-s[...,3:])).clip(0,255))
e=np.minimum(np.minimum(np.arange(W),np.arange(W)[::-1])[None,:],np.minimum(np.arange(H),np.arange(H)[::-1])[:,None]); e=np.clip(e/6,0,1)[...,None]; out=[(f*e+base[Y:Y+H,X:X+W]*(1-e)).round().astype('uint8') for f in out]   # no edge round the part
R=-(-FR//COLS); A=np.zeros((R*H,COLS*W,3),np.uint8)
for i,f in enumerate(out): A[i//COLS*H:i//COLS*H+H,i%COLS*W:i%COLS*W+W]=f
Image.fromarray(A).save('art/title_fire.png',optimize=True); Z=[]
for f in out: v=base.copy().astype('uint8'); v[Y:Y+H,X:X+W]=f; Z.append(Image.fromarray(v[10:215,190:680]).resize((980,410),1))
Z[0].save('build/look/fire.gif',save_all=True,append_images=Z[1:],duration=40,loop=0); P=Image.new('RGB',(1500,5*330))
for j in range(5): P.paste(Z[j*4].crop((100,150,850,315)).resize((1500,330),1),(0,j*330))
P.save('build/look/fire.png'); D=lambda a,b:np.abs(a.astype(float)-b).mean(); print('step',round(np.mean([D(out[i],out[i-1]) for i in range(1,FR)]),2),'seam',round(D(out[0],out[-1]),2))
