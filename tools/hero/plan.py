"""Which head is painted for which cel, and the painter's sheets: heads.  Also the bodies' sheets."""
import sys,json; sys.path[:0]=['build/hero']
import src; from PIL import Image
G=json.load(open('build/hero/groups.json')); K=lambda s:tuple(int(x) for x in s.split(':'))
N={':'.join(map(str,x['m'][0][0][1:])):x for x in G}
# QFG4's coarser heads take QFG3's that look the same way
SAME={'47:0:0':'0:0:0','47:3:0':'0:3:0','47:4:0':'0:4:0','47:6:0':'0:6:0','49:0:1':'0:0:0','49:4:7':'0:4:0','16:0:0':'0:2:0','17:0:0':'0:4:0','17:0:4':'0:4:0','17:0:5':'0:4:0','54:4:0':'0:2:0','54:4:4':'0:2:0','54:4:5':'0:4:0','33:0:0':'0:4:0','33:0:1':'0:4:0','33:0:5':'0:4:0','31:0:0':'2:6:0','56:0:0':'0:4:0','6:0:0':'0:0:0'}
BACK=set('0:3:0 0:6:0 2:6:0 7:1:0 7:1:1 7:1:2 7:1:3 7:1:4 7:1:5 11:0:3 11:0:4 11:0:5 15:2:2 15:2:3 15:2:4 15:2:5 15:2:6 15:2:7 20:4:2 20:4:3 20:4:4 20:4:5 20:4:6 20:4:7 20:4:0 38:0:2 38:0:3 38:0:4 38:0:5 38:0:6 49:3:0 53:0:2 53:0:3 53:0:4 53:0:6 14:2:5 40:2:5 43:0:8 43:0:9'.split())
NONE=set('6:0:4 6:0:7 28:0:3 20:4:5 20:4:6 20:0:7 20:0:8 43:2:4 43:2:5 22:7:2 22:8:5 53:0:5 53:0:7 6:0:5 6:0:6 15:0:5 15:0:3'.split())   # hardly a head to be seen
jobs={'face':[],'back':[],'away':[]}; use={}
for k,x in N.items():
    if k in NONE or k in SAME and SAME[k] in N: continue
    jobs['away' if x['big'] else 'back' if k in BACK else 'face'].append(k)
for k,x in N.items():
    if k in NONE: continue
    t=SAME.get(k,k); t=t if t in N else k; a=x['m'][0]; b=N[t]['m'][0]
    # same place of the hair's top: groups are anchored there
    for key,ox,oy in x['m']: use[':'.join(map(str,key))]=[t,ox,oy]
C=384; sheets=[]
for kind,ks in jobs.items():
    for i in range(0,len(ks),8):
        s=Image.new('RGB',(4*C,2*C),src.BG)
        for j,k in enumerate(ks[i:i+8]):
            key,ox,oy=N[k]['m'][0]; big=N[k]['big']; w,h=(26,21.67) if big else (14,11.67); m=12; im=src.cel(*key); f=src.soft(im,16,16*1.2,m)
            x0=(ox-.5+m)*16; y0=(oy-.2+m)*19.2; s.paste(f.crop((round(x0),round(y0),round(x0+w*16),round(y0+h*19.2))).resize((C,C),Image.BICUBIC),(j%4*C,j//4*C))
        nm=f'h_{kind}_{i//8}'; s.save(f'build/hero/sheets/{nm}.png'); sheets.append([nm,kind,ks[i:i+8]])
print({k:len(v) for k,v in jobs.items()},len(sheets))
# bodies
BS=[]; W,H=1344,768
def put(keys,sx,sy,tag):
    m=3; cur=None; x=y=rowh=0; n=0
    def new():
        nonlocal cur,x,y,rowh,n; cur=[Image.new('RGB',(W,H),src.BG),[]]; x=y=8; rowh=0; n+=1; BS.append([f'b_{tag}_{n}',cur,sx,sy])
    new()
    for k in keys:
        f=src.soft(src.cel(*k),sx,sy,m)
        if x+f.width>W-4: x=8; y+=rowh+4; rowh=0
        if y+f.height>H-4: new()
        cur[0].paste(f,(x,y)); cur[1].append([list(k),x,y,f.width,f.height]); x+=f.width+4; rowh=max(rowh,f.height)
E_=list(src.every()); WALK=[k for k in E_ if k[1] in(0,1,2,5)]; put(WALK,5.2,6.24,'walk'); put([k for k in E_ if k[1] in src.BIG],2.9,3.48,'big'); put([k for k in E_ if k not in WALK and k[1] not in src.BIG],5.2,6.24,'rest')
for nm,(im,_),*_r in BS: im.save(f'build/hero/sheets/{nm}.png')
json.dump({'heads':sheets,'use':use,'bodies':[[nm,c[1],sx,sy] for nm,c,sx,sy in BS]},open('build/hero/plan.json','w')); print('bodies',len(BS),[b[0] for b in BS])
