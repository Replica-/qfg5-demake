"""The leather of the battle frames as the sprite has it, closed and plain: input and mask for paintvest.py (g/v)."""
import sys,os,json; sys.path[:0]=['build/hero']; import numpy as np, src, legs, assemble as A; from PIL import Image; from scipy import ndimage as nd
N=json.load(open('build/hero/plan3.json')); B=json.load(open('build/hero/g/best.json'))['cels']; os.makedirs('build/hero/g/v',exist_ok=True); M=A.M
for nm,fr,sx,sy in N['bodies']:
    if not nm.startswith(('n_sword','n_bare')): continue
    a=np.asarray(Image.open(f'build/hero/g/{nm}_c.png').convert('RGB')).copy(); mask=np.zeros(a.shape[:2])
    for key,x,y,w,h in fr:
        k='-'.join(map(str,key)); s=np.s_[y:y+h,x:x+w]
        if k in B: a[s]=np.asarray(Image.open(f'build/hero/g/alt/{nm}_{B[k]}.png').convert('RGB'))[s]
        if k=='3-26-0-3':     # its blade comes from another take
            e=np.asarray(Image.open(f'build/hero/g/alt/{nm}_21.png').convert('RGB'))[s]; i=e.astype(int); m=(i[...,2]>i[...,0]+28)&(i[...,2]>105); m[int(h*.42):]=False; m[:,:int(w*.45)]=False; m=nd.gaussian_filter(nd.binary_dilation(nd.binary_opening(m,iterations=2),iterations=5).astype(float),1.5)[...,None]; a[s]=(a[s]*(1-m)+e*m).astype('uint8')
        im,_=legs.legs(tuple(key)); q=np.asarray(im).astype(int); r,g,b=q[...,0],q[...,1],q[...,2]
        v=(q[...,3]>0)&(r>g*1.22)&(r>50)&(r<186)&(b>r*.36)&(g<r*.78); v=nd.binary_closing(np.pad(v,3),iterations=2)[3:-3,3:-3]&(q[...,3]>0)&(q[...,:3].max(2)>40); v=nd.binary_opening(v,np.ones((3,3))); L,n=nd.label(v); z=nd.sum(v,L,range(1,n+1)); top=nd.find_objects(L)[int(np.argmax(z))][1]; v=np.isin(L,[i+1 for i,o in enumerate(nd.find_objects(L)) if z[i]>z.max()*.12 and (o[1].start+o[1].stop)/2<top.stop+2])      # not the shield
        f=lambda s:np.stack([nd.gaussian_filter(q[...,j]*v.astype(float),s)/np.maximum(nd.gaussian_filter(v.astype(float),s),1e-3) for j in range(3)],-1); c=f(1.6)+(f(1.6)-f(6))*.5+(f(.75)-f(1.6))*.55; c=np.where(v[...,None],c,f(3)); c=np.where(nd.binary_dilation(v,iterations=5)[...,None],c,f(9))      # the light on it, a little stronger, and its mottling
        up=lambda z:np.asarray(Image.fromarray(np.pad(z,M,mode='edge' if z is not v else 'constant').astype('float32')).resize((w,h),Image.BICUBIC))
        # the notches of the hem are bridged: below the belt, dark specks between leather and leather
        rows=np.nonzero(v.any(1))[0]; low=np.zeros_like(v); low[int(rows[0]+(rows[-1]-rows[0])*.72):]=True; v|=nd.binary_closing(np.pad(v,12),np.ones((1,11)))[12:-12,12:-12]&low&(q[...,3]>0)&~((q[...,:3].max(2)>150)&(q[...,2]>q[...,0]*.5))
        mv=np.asarray(Image.fromarray(np.pad(v,M).astype('float32')).resize((w,h),Image.BICUBIC)); mv=nd.gaussian_filter(np.clip((mv-.35)/.3,0,1),1.2)
        # hands, sleeves, blades and the belt that were painted over the leather stay
        p=a[s].astype(float); R,G,Bb=p[...,0],p[...,1],p[...,2]; other=(p.min(2)>150)|((R>175)&(G>R*.55))|(Bb>R+22)&(Bb>105)|((p.max(2)<44)); other=nd.binary_opening(other,iterations=4); e=nd.gaussian_filter(nd.binary_dilation(other,iterations=3).astype(float),1.2)
        belt=(q[...,3]>0)&(q[...,:3].max(2)<=40)
        if k in ('3-27-1-2','3-27-1-3','3-27-1-4'): mv[int(h*.4):int(h*.83),int(w*(.42 if k[-1]=='3' else .5)):]=0   # his fist
        mv=mv*(1-e); C=np.stack([up(c[...,j]) for j in range(3)],-1); t=mv[...,None]; rng=np.random.default_rng(5); C=C*(1+sum(nd.gaussian_filter(rng.normal(size=(h,w)),z)*z*(.08 if key[1]==28 else .09 if key[1] in (23,26) else .1) for z in (1.5,4)))[...,None]; a[s]=(p*(1-t)+C*t).clip(0,255).astype('uint8'); mask[s]=np.maximum(mask[s],mv)
    Image.fromarray(a).save(f'build/hero/g/v/{nm}_in.png'); Image.fromarray((mask*255).astype('uint8')).save(f'build/hero/g/v/{nm}_m.png')
