"""Neck and shoulders of every walking, running, standing and sneaking frame on magenta -> build/necksheet_1.png, _2.png"""
import glob,os,re; import numpy as np; from PIL import Image, ImageDraw
R='E:/development/qfg5-demake/'; ks=sorted((k for k in (os.path.basename(p)[:-4] for p in glob.glob(R+'art/hero/*.png')) if re.match(r'(3-[0125]|4-49)-\d+-\d+$',k)),key=lambda k:[int(v) for v in k.split('-')]); S=190; N=11; half=-(-len(ks)//2)
for part in (0,1):
    q=ks[part*half:(part+1)*half]; o=Image.new('RGB',(N*S,-(-len(q)//N)*(S+13)),(235,30,205)); d=ImageDraw.Draw(o)
    for i,k in enumerate(q):
        im=Image.open(R+'art/hero/'+k+'.png').convert('RGBA'); a=np.asarray(im).astype(int); H=a.shape[0]; hair=(a[...,0]>190)&(a[...,1]>140)&(a[...,2]<120)&(a[...,3]>200); hair[H//4:]=0; y,x=np.nonzero(hair); cx,cy=int(np.median(x)),int(np.median(y)); c=im.crop((cx-90,cy-28,cx+90,cy+152)).resize((S,S),Image.LANCZOS); p=(i%N*S,i//N*(S+13)+13); o.paste(c,p,c); d.text((p[0]+2,p[1]-12),k,fill='white')
    o.save(R+f'build/necksheet_{part+1}.png')
print(len(ks))
