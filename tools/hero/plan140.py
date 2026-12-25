import sys,json; sys.path[:0]=['build/hero']
import src,cluster; from PIL import Image
C=384; K=[(3,140,l,c) for l,n in ((0,11),(1,6),(2,7)) for c in range(n)]; sheets=[]; use={}
for i in range(0,24,8):
    s=Image.new('RGB',(4*C,2*C),src.BG); ks=[]
    for j,k in enumerate(K[i:i+8]):
        h=cluster.head(*k); ox,oy=h[0]-1,h[1]-1; nm=':'.join(map(str,k[1:])); use[nm]=[nm,ox,oy]; ks.append(nm); m=12; f=src.soft(src.cel(*k),16,19.2,m); x0=(ox-.5+m)*16; y0=(oy-.2+m)*19.2
        s.paste(f.crop((round(x0),round(y0),round(x0+14*16),round(y0+11.67*19.2))).resize((C,C),Image.BICUBIC),(j%4*C,j//4*C)); print(nm,h)
    n=f'h_pose_{i//8}'; s.save(f'build/hero/sheets/{n}.png'); sheets.append([n,'face',ks])
sx,sy=3.6,4.32; B=[]; x=y=9999; 
for k in K:
    f=src.soft(src.cel(*k),sx,sy,3)
    if x+f.width>1340: x=8; y+=rowh+2 if B else 0; rowh=0
    if not B or y+f.height>766: B.append([f'b_pose_{len(B)+1}',Image.new('RGB',(1344,768),src.BG),[]]); x=y=4; rowh=0
    B[-1][1].paste(f,(x,y)); B[-1][2].append([list(k),x,y,f.width,f.height]); x+=f.width+4; rowh=max(rowh,f.height)
for n,im,_ in B: im.save(f'build/hero/sheets/{n}.png')
print(len(B)); json.dump({'heads':sheets,'use':use,'bodies':[[n,fr,sx,sy] for n,_,fr in B]},open('build/hero/plan140.json','w'))
