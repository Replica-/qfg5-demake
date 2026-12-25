"""Every painted frame of the hero beside its original, and how well the outlines agree. pages.py"""
import sys,glob,os,re,numpy as np; sys.path[:0]=['build/hero']; import src
from PIL import Image,ImageDraw
P={'walk':['3-5-','3-11-','3-0-','3-1-','4-47-'],'move':['3-2-','4-48-','4-49-','3-6-','3-7-','3-35-','4-56-','4-17-','4-16-','4-53-','4-54-'],'poses':['3-4-','3-14-','3-15-','3-20-','3-31-','3-33-','3-38-','3-40-','3-43-','3-140-'],'battle':['3-23-','3-24-','3-26-','3-27-','3-28-']}
K=8.4; R=[]
for n,V in P.items():
    I=[]
    for v in V:
        F=sorted((f for f in glob.glob(f'art/hero/{v}*.png') if re.search(r'\d\.png$',f) and not f.endswith('p.png')),key=lambda f:tuple(map(int,os.path.basename(f)[:-4].split('-'))))
        for f in F:
            k=tuple(map(int,os.path.basename(f)[:-4].split('-'))); a=Image.open(f).convert('RGBA')
            try: o=src.cel(*k).convert('RGBA')
            except Exception as e: print(k,e); continue
            q=Image.new('RGBA',(o.width+6,o.height+6)); q.paste(o,(3,3)); s=a.resize(q.size,Image.BOX); A=np.asarray(s)[...,3]>127; B=np.asarray(q)[...,3]>127; R.append((round((A&B).sum()/max(1,(A|B).sum()),3),'%d-%d-%d-%d'%k))
            z=(2.6 if n!='battle' else 2.0); I.append((k,a.resize((round(q.width*z),round(q.height*z*1.2)),1),q.resize((round(q.width*z),round(q.height*z*1.2)),0)))
    x=y=h=0; W=1900; pos=[]; last=None
    for k,a,o in I:
        w=a.width+o.width-6
        if x+w>W or (last and last!=k[:3] and x+w*2>W): x=0; y+=h+16; h=0
        pos.append((x,y)); x+=w+4; h=max(h,a.height); last=k[:3]
    S=Image.new('RGB',(W,y+h+16),(74,86,104)); d=ImageDraw.Draw(S)
    for (k,a,o),(x,y) in zip(I,pos): S.paste(a,(x,y+14),a); S.paste(o,(x+a.width-6,y+14),o); d.text((x+2,y),'-'.join(map(str,k)),fill='yellow',font_size=12)
    S.save(f'build/folk/hero_{n}.png'); print(n,S.size,len(I))
print(sorted(R)[:40])
