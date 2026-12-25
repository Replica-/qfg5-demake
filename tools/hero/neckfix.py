"""Mends what looking at every head and neck brought up; after newface.py. Works on art/hero, from build/hero/base (made at the first run)."""
import sys,json,os,shutil; sys.path[:0]=['build/hero']; import torchhand as T,src,numpy as np
from PIL import Image; from scipy import ndimage as nd
B='build/hero/base/'; os.makedirs(B,exist_ok=True); lay,box,heal,grid=T.lay,T.box,T.heal,T.grid
def load(k): return np.asarray(Image.open(B+k+'.png').convert('RGBA')).astype(float)
S=Image.open('build/hero/st/set_G.png').convert('RGB'); st=lambda x,a,b:np.clip((x-a)/(b-a),0,1)
def headcell(new):   # front and new diagonal head cut out, without collar
    sys.argv=['x',new]; import newface as N; o={}
    for n,c in (('front',N.F.H['0:2:0']),('diag',N.cell(new))):
        a=np.asarray(c).astype(float); f=np.abs(a-N.A.BG).max(2); al=nd.gaussian_filter(N.A.eyes(st(f,36,66),a),1); y,x=np.mgrid[:384,:384]; r,g,b=[a[...,i] for i in range(3)]
        cut=np.clip((345-y)/22,0,1); white=(np.minimum(np.minimum(r,g),b)>125)&(a.max(2)-a.min(2)<42)&(y>255); vest=(y>275)&((x<(62 if n=='front' else 92))|(x>(235 if n=='front' else 232))); al*=cut*(1-nd.gaussian_filter((nd.binary_dilation(white,iterations=6)|vest).astype(float),2)); o[n]=np.dstack([a,al*255])
    return o
def head(a,k,h,at,deg,size=1.,front=None):
    """at: middle of the head in sprite pixels; deg: turned anticlockwise; front: what stays before it."""
    X,Y=grid(k,a); X,Y=np.broadcast_arrays(X,Y); t=np.radians(deg); u,v=(X-at[0])*1.0,(Y-at[1])*1.2; cx,cy=(150,190) if h is H['front'] else (150,180); k1=384/14/size
    U=cx+(u*np.cos(t)-v*np.sin(t))*k1; V=cy+(u*np.sin(t)+v*np.cos(t))*k1*(11.67*384/384/11.67)*(384/11.67/1.2)/(384/14); fx,_=T.scale(k,a); sm=max(.6,k1/fx*.45); pre=np.dstack([nd.gaussian_filter(h[...,i]*h[...,3]/255,sm) for i in range(3)]); ha=nd.gaussian_filter(h[...,3]/255,sm)
    al=nd.map_coordinates(ha,[V,U],order=1); p=np.dstack([nd.map_coordinates(pre[...,i],[V,U],order=1) for i in range(3)]); m=1-(front if front is not None else 0); ka=(al*m)[...,None]; A=a[...,3:]/255; na=ka+A*(1-ka); o=a.copy(); o[...,:3]=(p*np.asarray(m)[...,None]+a[...,:3]*A*(1-ka))/np.maximum(na,1e-3) if front is not None else (p+a[...,:3]*A*(1-ka))/np.maximum(na,1e-3); o[...,3:]=na*255; return o
def cel(k,shape):
    key=[int(x) for x in k.split('-')]
    for pl in ('planfix.json','plan140.json','plan3.json','plan.json'):
        for nm,fr,sx,sy in json.load(open('build/hero/'+pl)).get('bodies',[]):
            for q,x,y,w,h in fr:
                if list(q)==key:
                    for f in (f'build/hero/g/{nm}_c.png',f'build/hero/cels/{nm}.png'):
                        if os.path.exists(f): print(k,f,(h,w),shape[:2]); return np.asarray(Image.open(f).convert('RGB').crop((x,y,x+w,y+h)).resize((shape[1],shape[0]),1)).astype(float)
    raise SystemExit('no painting of '+k)
def wipe(a,k,x0,y0,x1,y1): X,Y=grid(k,a); a=a.copy(); a[...,3]*=1-box(0,0,x1-x0,y1-y0)(X-x0,Y-y0); return a
if __name__=='__main__':
    new=sys.argv[1]; K='3-43-0-7 4-53-0-2 4-53-0-3 4-53-0-4 4-53-0-6 4-53-0-8 4-49-4-0 4-49-4-1 3-2-4-0 3-2-4-1 3-1-4-0 3-1-4-4 3-1-2-0 3-1-2-2 3-1-2-4'.split()
    for k in K: shutil.copy(('art/hero/' if k in('4-49-4-0','4-49-4-1','3-2-4-0','3-2-4-1','3-1-4-0','3-1-4-4') else 'build/hero/before/')+k+'.png',B)
    H=headcell(new); import newface as N0; rgb=lambda a:[a[...,i] for i in range(4)]
    k='3-43-0-7'; a=load(k); X,Y=grid(k,a); r,g,b,al=rgb(a); z=(X>41)&(X<56)&(Y>3)&(Y<15)&(al>150); bad=z&(r<g*1.22)&(a[...,:3].max(2)<175)&(b>g*.8); bad=nd.binary_dilation(bad,iterations=3)&z; hole=(X>46.3)&(X<51.6)&(Y>5)&(Y<8.4)&((al<=250)|(r<g*1.25)); hole=nd.binary_dilation(hole,iterations=4)&(X>46.3)&(X<51.6)&(Y>5.1)&(Y<8.2); good=(r>g*1.3)&(r>150)&(b>g*.45)&(al>250)&~nd.binary_dilation(hole,iterations=3); a=heal(a,bad|hole,good); a[...,3]=np.where(hole,255,a[...,3]); T.save(k,a)
    for k,R in (('4-53-0-2',(17.5,8.5,31.5,18.6)),('4-53-0-3',(5,11.5,19,22.6))):       # the patch lighter than the leather round it
        a=load(k); X,Y=grid(k,a); r,g,b,al=rgb(a); z=(X>R[0])&(X<R[2])&(Y>R[1])&(Y<R[3])&(al>60); hair=(r>185)&(g>r*.68)&(b<g*.72); L,n=nd.label(nd.binary_opening(hair&z,iterations=2)); s=nd.sum(L>0,L,range(1,n+1)); hair=nd.binary_dilation(L==1+int(np.argmax(s)),iterations=2)
        leather=(r>g*1.5)&(r>70)&(r<140)&(al>240)&~nd.binary_dilation(z,iterations=4)&(Y<27); med=np.median(a[...,:3][leather],0); sleeve=(np.minimum(np.minimum(r,g),b)>165)&((X>25)|(Y<13)); sleeve=nd.binary_dilation(sleeve,iterations=2); m=z&~hair&~sleeve; m=nd.gaussian_filter(m.astype(float),1.2)[...,None]
        t=1.08-.30*np.clip((X-R[0])/(R[2]-R[0]),0,1)*0-.22*np.exp(-(nd.distance_transform_edt(~hair)/14.))-.18*np.exp(-(nd.distance_transform_edt(al>60)/9.)); rng=np.random.default_rng(2); f=nd.gaussian_filter(rng.normal(size=al.shape),(9,4)); t*=1+.05*f/f.std(); a[...,:3]=a[...,:3]*(1-m)+med*t[...,None]*m; T.save(k,a)
    for k,h,at,deg,W in (('4-53-0-6','diag',(8.7,12.0),34,(-1,5,12.2,18.2)),('4-53-0-8','front',(18.6,16.6),-8,(14,10.5,24,20.4)),('4-53-0-4','diag',(8.3,20.6),-24,(1,14,13.4,27))):
        a=load(k); X,Y=grid(k,a); r,g,b,al=rgb(a); X2,Y2=np.broadcast_arrays(X,Y); z=(X2>W[0])&(X2<W[2])&(Y2>W[1])&(Y2<W[3]); white=(np.minimum(np.minimum(r,g),b)>135)&(al>60); L,n=nd.label(nd.binary_opening(white,iterations=2)); s=nd.sum(L>0,L,range(1,n+1)); big=np.isin(L,1+np.nonzero(s>s.max()*(.25 if k!='4-53-0-6' else .9))[0]); fr=nd.gaussian_filter(nd.binary_dilation(big,iterations=1).astype(float),1); fr=np.where(np.hypot(X2-at[0],(Y2-at[1])*1.0)<4.6,0,fr) if k=='4-53-0-8' else fr
        skin=z&((r>g*1.12)&(r>150)&(g>90))&(al>30); skin=nd.binary_dilation(nd.binary_closing(skin,iterations=4),iterations=3)&z&~big; body=(r>g*1.5)&(r<140)&(al>240)
        outer=nd.gaussian_filter(skin.astype(float),1); inside=nd.binary_fill_holes((al>200)&~skin); a2=heal(a,skin,body); a2[...,3]=a[...,3]*(1-outer*(~nd.binary_dilation(body&~skin,iterations=int(T.scale(k,a)[0]*1.6))))
        a2[...,3]=np.where(z&(np.hypot(X2-at[0],Y2-at[1])<8.5)&~big&~nd.binary_dilation(nd.binary_opening(body&~skin,iterations=3),iterations=5),0,a2[...,3]) if k!='4-53-0-8' else a2[...,3]
        if k=='4-53-0-6': a2[...,3]=np.where(Y2>14.6,a[...,3],a2[...,3])
        c=H[h].copy()
        if k=='4-53-0-4': c[...,3]*=np.clip((312-np.arange(384))/14,0,1)[:,None]      # only the chin shows over the arm
        o=head(a2,k,c,at,deg,1.,fr); L,n=nd.label(o[...,3]>8); s=nd.sum(L>0,L,range(1,n+1)); o[...,3]*=np.isin(L,1+np.nonzero(s>s.max()*.02)[0]); T.save(k,o)
    for k,n in (('3-2-4-0','3-2-4-1'),('4-49-4-0','4-49-4-1')):     # his right arm and the chest of the next frame
        a=load(k); N=load(n); X,Y=grid(k,a); a=wipe(a,k,-3,11,6,24); a=lay(a,k,N,n,(2,0),(0,0),lambda U,V,c: np.maximum(box(-6,10.6,14.2,19.6,1.6)(U,V),box(-6,10.6,5.4,24.6,1.)(U,V))); T.save(k,a)
    k='3-1-4-0'; a=load(k); N=load('3-1-4-4'); a=lay(a,k,N,'3-1-4-4',(0,0),(0,0),lambda U,V,c: box(11.6,8.6,20.2,19.4,1.2)(U,V)*1.); T.save(k,a)      # the chest of the last running frame
    k='3-1-2-0'; a=load(k); N=load('3-1-2-4'); a=lay(a,k,N,'3-1-2-4',(0,0),(OFF,0),lambda U,V,c: box(6.5,13.4,16.2,20.6,1.4)(U,V)*1.) if (OFF:=0) is not None else a; T.save(k,a)
    # the vest that stood up like a hood
    U={**json.load(open('build/hero/plan.json'))['use'],**json.load(open('build/hero/planfix.json')).get('use',{})}
    for i in range(3):
        k=f'3-31-0-{i}'; n='3-0-6-0'
        for q in (k,n): shutil.copy('build/hero/before/'+q+'.png',B)
        a=load(k); N=load(n); at,to=U[n.replace('-',':')][1:],U[k.replace('-',':')][1:]; Y=grid(k,a)[1]; X=grid(k,a)[0]
        lo=to[1]+13.6; w=1-np.clip((Y-lo)/1.2+.5,0,1); keep=np.clip((Y-(to[1]+10.8))/1+.5,0,1)*0; old=a[...,3].copy(); a[...,3]*=1-w*np.ones_like(X)*(1-keep)
        a=lay(a,k,N,n,at,to,lambda V1,V2,c: box(-8,-4,24,14.2,1.2)(V1,V2)*1.); a[...,3]=np.where(Y>to[1]+10.4,np.minimum(a[...,3],old),a[...,3]); T.save(k,a)
    for i in range(6):
        k=f'3-7-1-{i}'; shutil.copy('build/hero/before/'+k+'.png',B); a=load(k); X,Y=np.broadcast_arrays(*grid(k,a)); r,g,b,al=rgb(a); hair=(r>185)&(g>r*.68)&(b<g*.72); hy=np.percentile(Y[hair],96); L=(r>g*1.3)&(r<165)&(g<r*.8)&(al>200)&(Y>hy-3)&(Y<hy+8)&~nd.binary_dilation(hair,iterations=3); L=nd.binary_opening(L,iterations=2)
        w=nd.gaussian_filter(L.astype(float),13)+1e-3; f=np.dstack([nd.gaussian_filter(a[...,j]*L,13)/w for j in range(3)]); m=nd.gaussian_filter(nd.binary_erosion(L,iterations=1).astype(float),1.5)*(1-np.clip((Y-hy-5)/3,0,1)); m=(m*.88)[...,None]; a[...,:3]=a[...,:3]*(1-m)+f*m
        c=cel(k,a.shape); cr,cg,cb=[c[...,j] for j in range(3)]; q=src.raw(*map(int,k.split('-'))); s=np.zeros((q.height+6,q.width+6)); s[3:-3,3:-3]=np.asarray(q)[...,3]>0; s=np.asarray(Image.fromarray((s*255).astype('uint8')).resize((a.shape[1],a.shape[0]),Image.BICUBIC))/255.; lo3=np.minimum(np.minimum(cr,cg),cb)
        ok=((lo3>135)|((cr>cg*1.2)&(cr>140)&(cb>cg*.6)))&(s>.4)&(Y<hy-1); ok=nd.binary_opening(ok,iterations=2); gold=nd.binary_dilation((cr>150)&(cb<cg*.72)&(cg>cr*.62),iterations=2); ca=nd.gaussian_filter((ok&~gold).astype(float),1.)      # the sleeves behind the head, whole again from the painting
        A=a[...,3]/255; na=A+ca*(1-A); a[...,:3]=(a[...,:3]*A[...,None]+c*(ca*(1-A))[...,None])/np.maximum(na,1e-3)[...,None]; a[...,3]=na*255; T.save(k,a)
