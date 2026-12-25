"""Neck and chest of every hero frame that shows skin there, beside its original. chests.py <out prefix> [measure]"""
import sys,json,glob,os; sys.path[:0]=['build/hero']; import src,numpy as np; from PIL import Image,ImageDraw
U={**json.load(open('build/hero/plan.json'))['use'],**json.load(open('build/hero/plan140.json')).get('use',{}),**json.load(open('build/hero/planfix.json')).get('use',{})}
F=[]
for f in glob.glob('art/hero/[34]-*.png'):
    k=os.path.basename(f)[:-4]
    if k.endswith('p') or k.split('-')[1] in ('190','292','602','22'): continue
    key=k.replace('-',':'); u=U.get(key) or U.get(key[2:])
    if u: F.append((tuple(map(int,k.split('-'))),k,u))
F.sort(); P=[]
for key,k,(t,ox,oy) in F:
    a=Image.open('art/hero/'+k+'.png').convert('RGBA'); q=src.raw(*key).convert('RGBA'); sx,sy=a.width/(q.width+6),a.height/(q.height+6)
    if key[1] in src.BIG: s=1.9
    else: s=1
    x0,y0,w,h=ox-1,oy+6*s,16*s,14*s; o=np.asarray(q.crop((round(x0),round(y0),round(x0+w),round(y0+h)))).astype(int); r,g,b,al=[o[...,i] for i in range(4)]; skin=(al>0)&(r>150)&(r>g*1.15)&(g>b*1.05)&(b>70)&(np.arange(o.shape[0])[:,None]>5*s)
    if skin.sum()<5*s: continue
    c=a.crop((round((x0+3)*sx),round((y0+3)*sy),round((x0+w+3)*sx),round((y0+h+3)*sy))).resize((150,158),1); e=q.crop((round(x0),round(y0),round(x0+w),round(y0+h))).resize((150,158),0); P.append((k,t,c,e))
N=6; R=9
for i in range(0,len(P),N*R):
    S=Image.new('RGB',(N*312,R*178),(74,86,104)); d=ImageDraw.Draw(S)
    for j,(k,t,c,e) in enumerate(P[i:i+N*R]):
        x,y=j%N*312,j//N*178; S.paste(c,(x,y+16),c); S.paste(e,(x+152,y+16),e); d.text((x+2,y),k+'  '+t,fill='yellow',font_size=13)
    S.save(f'{sys.argv[1]}_{i//(N*R)}.png')
print(len(F),len(P))
