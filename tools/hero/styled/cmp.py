import sys; sys.path[:0]=['build/klein']
from PIL import Image,ImageDraw,ImageFont
F=ImageFont.truetype('arialbd.ttf',24); K=('3-0-2-6','3-0-0-2','3-0-3-2'); H='build/klein/hero/'; G=(108,132,96)
src={k:Image.open(H+'src_%s.png'%k).convert('RGB') for k in K}
def now(k):
    # the current painting at the sprite's own place and height
    import numpy as np
    s=np.abs(np.asarray(src[k]).astype(int)-G).sum(2)>4; y=np.where(s.any(1))[0]; x=np.where(s.any(0))[0]
    g=Image.open('art/hero/%s.png'%k).convert('RGBA'); g=g.crop(g.getchannel('A').point(lambda a:255*(a>40)).getbbox()); h=y[-1]-y[0]+1; g=g.resize((round(g.width*h/g.height),h),1)
    b=Image.new('RGB',(704,1024),G); b.paste(g,((x[0]+x[-1]-g.width)//2,int(y[0])),g); return b
o=Image.new('RGB',(5*444,3*640+36),(40,40,40)); D=ImageDraw.Draw(o)
for c,(t,p) in enumerate([('Original sprite','src_%s'),('In the game now',''),('1  Soft','g1_%s_00001_'),("2  1 + sprite's colours",'g1_%s_back'),('3  Softest + colours','g2_%s_back')]):
    D.text((c*444+8,5),t,font=F,fill='white')
    for r,k in enumerate(K): o.paste((Image.open(H+p%k+'.png').convert('RGB') if p else now(k)).resize((440,640),1),(c*444,36+r*640))
o.save('build/look/klein_vs_now.png')
# as large as in a room: about 150 pixels tall on the 480 rows, shown twice as large
z=Image.new('RGB',(4*330,3*350+36),G); D=ImageDraw.Draw(z)
for c,(t,p) in enumerate([('Original sprite','src_%s'),('In the game now',''),('Number 2','g1_%s_back'),('Number 3','g2_%s_back')]):
    D.text((c*330+8,5),t,font=F,fill='white')
    for r,k in enumerate(K): z.paste((Image.open(H+p%k+'.png').convert('RGB') if p else now(k)).resize((117,170),1).resize((234,340),1),(c*330+48,36+r*350))
z.save('build/look/klein_vs_now_small.png')
