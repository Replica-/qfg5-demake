"""Styles 5 and G: the samples' own heads on bodies painted by the samples' recipe -> art/hero/style5, styleG.  finalst.py 5|G [sheet prefix]"""
import sys,json,os; sys.path[:0]=['build/hero']; ST,pre=sys.argv[1],(sys.argv[2:] or [''])[0]; sys.argv=sys.argv[:1]
import numpy as np, assemble as A, src, gold; from boots import boots,mend; from base import place; from PIL import Image
from scipy import ndimage as nd
C=384; OUT='art/hero/'; os.makedirs(OUT,exist_ok=True); HD=json.load(open('build/hero/heads.json'))['room']; PL=place('room'); U=A.P['use']
G=Image.open('build/hero/all_n6_heads.png' if ST=='5' else 'build/hero/room_g_heads.png').convert('RGB'); c,cols=(384,4) if ST=='5' else (448,3)
def sample(i,ox,oy):
    """The head of the sample's figure i, cut as the plan cuts this drawing's head."""
    im,x,y,w,h=PL[i]; hx,hy,s=HD[i]; sx,sy=w/im.width,h/im.height; k=c/s; g=G.crop((i%cols*c,i//cols*c,i%cols*c+c,i//cols*c+c)); a=np.asarray(g).astype(float)
    q=Image.new('RGB',(3*c,3*c),src.BG); q.paste(g,(c,c)); X=(x+(ox-.5)*sx-hx)*k+c; Y=(y+(oy-.2)*sy-hy)*k+c
    return q.crop((round(X),round(Y),round(X+14*sx*k),round(Y+11.67*sy*k))).resize((C,C),Image.LANCZOS)
H={}; u=U['3:0:2:2']; H['0:2:0']=sample(3,u[1],u[2]); u=U['3:0:0:1']; H['0:0:0']=sample(1,u[1],u[2])
extra=Image.open(json.load(open('build/hero/st/pick.json'))[ST]).convert('RGB')
for i,k in enumerate(('0:4:0','0:3:0','0:6:0','2:6:0')): H[k]=extra.crop((i%2*C,i//2*C,i%2*C+C,i//2*C+C))
# one set of golds for every head: those of the front one
def hair(a): return gold.hairlike(a,.64,.56)&(np.abs(a-A.BG).max(2)>45)
f=np.asarray(H['0:2:0']).astype(float); m=nd.binary_opening(hair(f),iterations=2); m[int(C*.62):]=False; v=f[m]; l=v@[.3,.59,.11]; qs=np.percentile(l,(3,15,32,50,68,85,97)); ramp=np.array([v[np.abs(l-q)<5].mean(0) for q in qs]); rl=ramp@[.3,.59,.11]; lo,hi=qs[0],qs[-1]
for k in ('0:0:0','0:4:0','0:3:0','0:6:0','2:6:0'):
    a=np.asarray(H[k]).astype(float); m=nd.binary_closing(nd.binary_opening(hair(a),iterations=2),iterations=2)&~((a[...,2]>a[...,1]*.62)&(a[...,0]>a[...,1]*1.22)); L,n=nd.label(m)
    if n: z=nd.sum(m,L,range(1,n+1)); m=np.isin(L,1+np.nonzero(z>z.max()*.08)[0])
    w=nd.gaussian_filter(m.astype(float),2)[...,None]; l=a@[.3,.59,.11]; p,q=np.percentile(l[m],(3,97)); t=lo+(l-p)/max(25,q-p)*(hi-lo); g=np.stack([np.interp(t,rl,ramp[:,i]) for i in range(3)],-1); H[k]=Image.fromarray((a*(1-w)+g*w).clip(0,255).astype('uint8'))
for k,v in H.items(): A.CELL[k]=(v,'face')
A.SHIFT=json.load(open('build/hero/st/shifts.json')).get(ST,{}) if os.path.exists('build/hero/st/shifts.json') else {}
S=Image.new('RGB',(C*6,C)); [S.paste(v,(i*C,0)) for i,v in enumerate(H.values())]; S.save(f'build/hero/st/set_{ST}.png')
n=0; N=json.load(open('build/hero/plan3.json'))
for nm,fr,sx,sy in N['bodies']:
    fn=f'build/hero/st/{nm}_c.png'
    if not nm.startswith('n_walk') or pre and nm not in pre.split(',') or not os.path.exists(fn): continue
    a=np.asarray(Image.open(fn).convert('RGB')); s=np.asarray(Image.open(f'build/hero/sheets/{nm}.png').convert('RGB'))
    for key,x,y,w,h in fr:
        key=tuple(key); c0=boots(mend(a[y:y+h,x:x+w],key,sx,sy),key,sx,sy); im=Image.fromarray(A.frame(key,c0,s[y:y+h,x:x+w],sx,sy)); k='-'.join(map(str,key)); im.save(OUT+k+'.png'); n+=1
        for d,o in N['same'].items():
            if o==k: im.save(OUT+d+'.png'); n+=1
print(ST,n,'frames')
