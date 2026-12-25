"""Finds the head in every hero cel and groups heads that are the same drawing."""
import sys,json; sys.path[:0]=['build/hero']
import numpy as np, frames
from PIL import Image,ImageDraw
def lab(m):
    L=np.zeros(m.shape,int); n=0; best=(0,0)
    for y,x in zip(*np.nonzero(m)):
        if L[y,x]: continue
        n+=1; st=[(y,x)]; L[y,x]=n; k=0
        while st:
            a,b=st.pop(); k+=1
            for i in(-1,0,1):
                for j in(-1,0,1):
                    p,q=a+i,b+j
                    if 0<=p<m.shape[0] and 0<=q<m.shape[1] and m[p,q] and not L[p,q]: L[p,q]=n; st.append((p,q))
        best=max(best,(k,n))
    return L==best[1],best[0]
def rgb(g,n,l,c):
    pal,L=frames.view(g,n); w,h,dx,dy,sk,px=L[l][1][c]; a=np.frombuffer(bytes(px[:w*h]),np.uint8).reshape(h,w); p=np.array(pal,int)[a]; ok=a!=sk
    if g==4: ok&=~((p[...,0]<40)&(p[...,1]>200)&(p[...,2]>150))
    return p,ok
BIG=(23,24,26,27,28)
def head(g,n,l,c):
    p,ok=rgb(g,n,l,c); r,gg,b=p[...,0],p[...,1],p[...,2]
    hair=ok&(r>150)&(gg>r*.6)&(gg<r*.93)&(b<gg*.78)&(r-b>80); 
    if n in BIG: hair=ok&(r>125)&(gg>r*.58)&(gg<r*.93)&(b<gg*.68)
    if n not in(43,): hair[int(p.shape[0]*(.6 if n not in(7,35) else 1)):]=0
    m,k=lab(hair); 
    if k<6: return None
    ys,xs=np.nonzero(m); return int(xs.min()),int(ys.min()),int(xs.max())+1,int(ys.max())+1,k
if __name__=='__main__':
    H=[]; miss=[]
    for (g,n),ls in sorted(frames.used().items()):
        L=frames.view(g,n)[1]
        for l in sorted(ls):
            if l>=len(L) or L[l][0]: continue
            for c in range(len(L[l][1])):
                h=head(g,n,l,c); (H if h else miss).append(((g,n,l,c),h))
    print('heads',len(H),'without',[m[0] for m in miss])
    G=[]
    for key,(x0,y0,x1,y1,k) in H:
        p,ok=rgb(*key); big=key[1] in BIG; Wd,Ht=(26,26) if big else (13,12); q=np.where(ok[...,None],p,128); q=np.pad(q,((8,30),(30,30),(0,0)),constant_values=128)
        def win(dx,dy): X,Y=30+x0-1+dx,8+y0-1+dy; return q[max(0,Y):max(0,Y)+Ht,X:X+Wd]
        for grp in G:
            if grp['big']!=big or grp['g']!=key[0]: continue
            e,dx,dy=min((np.abs(win(i,j)[:Ht-3]-grp['im'][:Ht-3]).mean(),i,j) for i in(-2,-1,0,1,2) for j in(-1,0,1))
            if e<(9 if not big else 8): grp['m'].append((key,x0-1+dx,y0-1+dy)); break
        else: G.append({'big':big,'g':key[0],'im':win(0,0),'m':[(key,x0-1,y0-1)]})
    print('groups',len(G),sorted([len(x['m']) for x in G],reverse=True))
    json.dump([{'big':x['big'],'m':x['m']} for x in G],open('build/hero/groups.json','w'))
    S=88; o=Image.new('RGB',(20*S,((len(G)+19)//20)*(S+12)),(40,40,50)); d=ImageDraw.Draw(o)
    for i,x in enumerate(G): o.paste(Image.fromarray(x['im'].astype('uint8')).resize((S-4,S-4),0),(i%20*S,i//20*(S+12)+12)); k=x['m'][0][0]; d.text((i%20*S,i//20*(S+12)),f'{k[1]}:{k[2]}:{k[3]} x{len(x["m"])}',fill=(255,255,0))
    o.save('build/hero/groups.png')
