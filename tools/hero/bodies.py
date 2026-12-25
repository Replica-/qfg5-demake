"""The bodies' sheets, 1536x896 on green: build/hero/plan3.json. Same drawings are painted once."""
import sys,json; sys.path[:0]=['build/hero']
import src,mktest,varplan; from PIL import Image,ImageFilter
def room(im,sx,sy):
    old,src.BG=src.BG,src.GREEN; f=varplan.crisp(src.plate(src.split(im)),sx,sy).filter(ImageFilter.GaussianBlur(.24*sx)); src.BG=old; return f
W,H=1536,704; B=[]; same={}; first={}
def put(keys,sx,sy,tag):
    m=max(src.cel(*k).height+6 for k in keys)*sy; wd=max(src.cel(*k).width+6 for k in keys)*sx; q=min(1,(H-12)/m,(W-12)/wd); print(tag,'scale',round(q,2)); sx,sy=sx*q,sy*q
    items=[]
    for k in keys:
        t=(k[1] in src.BIG,src.cel(*k).size,src.cel(*k).tobytes())
        if t in first: same['-'.join(map(str,k))]='-'.join(map(str,first[t])); continue
        first[t]=k; im=src.cel(*k); w,h=round((im.width+6)*sx),round((im.height+6)*sy)
        items.append((k,mktest.big(k,sx,sy,w,h) if k[1] in src.BIG else room(im,sx,sy).resize((w,h))))
    n=0; cur=None
    for k,f in items:                                    # neighbours of one movement stay together
        if cur is None or x+f.width>W-4:
            if cur is not None: x=6; y+=rh+4; rh=0
        if cur is None or y+f.height>H-2: n+=1; cur=[f'n_{tag}_{n}',Image.new('RGB',(W,H),src.GREEN),[],sx,sy]; B.append(cur); x=y=6; rh=0
        cur[1].paste(f,(x,y)); cur[2].append([list(k),x,y,f.width,f.height]); x+=f.width+4; rh=max(rh,f.height)
def loops(keys,sx,sy,tag,wide=2300):
    """One movement on one sheet, so that he is dressed the same in all of it; short movements of one view share."""
    G=[]; 
    for k in keys:
        t=(False,src.cel(*k).size,src.cel(*k).tobytes())
        if t in first: same['-'.join(map(str,k))]='-'.join(map(str,first[t])); continue
        first[t]=k
        if G and G[-1][0]==k[:3]: G[-1][1].append(k)
        else: G.append([k[:3],[k]])
    wd=lambda ks:sum((src.cel(*k).width+6)*sx+6 for k in ks)+12; parts=[]
    for g,ks in G:
        n=max(1,-(-wd(ks)//(wide/.84))); n=int(n); c=-(-len(ks)//n); parts+=[ks[i:i+c] for i in range(0,len(ks),c)]
    out=[]
    for ks in parts:
        if out and out[-1][0][:2]==ks[0][:2] and wd(out[-1]+ks)<=wide: out[-1]+=ks
        else: out.append(list(ks))
    for n,ks in enumerate(out,1):
        q=min(1,wide/wd(ks),740/max((src.cel(*k).height+6)*sy for k in ks)); X,Y=sx*q,sy*q; F=[(k,round((src.cel(*k).width+6)*X),round((src.cel(*k).height+6)*Y)) for k in ks]
        w=max(1024,-(-(sum(f[1]+6 for f in F)+12)//64)*64); h=max(576,-(-(max(f[2] for f in F)+12)//64)*64); b=[f'n_{tag}_{n}',Image.new('RGB',(w,h),src.GREEN),[],X,Y]; x=(w-sum(f[1]+6 for f in F))//2
        for k,fw,fh in F: y=h-6-fh; b[1].paste(room(src.cel(*k),X,Y).resize((fw,fh)),(x,y)); b[2].append([list(k),x,y,fw,fh]); x+=fw+6
        B.append(b)
E=list(src.every()); hgt={k:src.cel(*k).height for k in E}; walk=[k for k in E if k[1] in(0,1,2,5)]; big=[k for k in E if k[1] in src.BIG]
put([k for k in big if k[1] in (23,26)],5.2,6.24,'sword'); put([k for k in big if k[1] not in (23,26)],5.2,6.24,'bare'); loops(walk,8,9.6,'walk'); R=[k for k in E if k not in walk and k not in big]; loops([k for k in R if k[1]!=22],7.6,9.12,'rest'); loops([k for k in R if k[1]==22],7,8.4,'g4')
put([(3,140,l,c) for l,n in ((0,11),(1,6),(2,7)) for c in range(n)],6,7.2,'pose')
for b in B:
    if not b[0].startswith(('n_sword','n_bare')): b[1].save(f'build/hero/sheets/{b[0]}.png')
json.dump({'bodies':[[b[0],b[2],b[3],b[4]] for b in B],'same':same},open('build/hero/plan3.json','w')); print(len(B),'sheets',sum(len(b[2]) for b in B),'frames',len(same),'repeated',[ (b[0],len(b[2])) for b in B])
