"""Kokeeno's shield: larger and before his hand, as in QFG5. guide|paint -> c_kokeeno_n.png"""
import sys; A=sys.argv[1:]; R='E:/development/qfg5-demake/'; W=R+'build/folk/'; sys.path[:0]=[R+'tools']; sys.argv=sys.argv[:1]
import numpy as np
from PIL import Image,ImageDraw,ImageFilter
SH=[(300,404),(340,396),(384,384),(430,396),(476,408),(478,520),(462,590),(430,650),(386,700),(344,650),(312,590),(298,520)]
if A[0]=='guide':
    import scipy.ndimage as nd
    exec(open(W+'mend2.py',encoding='utf-8').read().split("p=Pic('gort'")[0])
    p=Pic('kokeeno','hand',0,0,1); inn=[(386+(x-386)*.9,535+(y-535)*.92) for x,y in SH]
    p.poly(SH,(170,132,66),1,.25); p.poly(inn,(44,48,62),1,.2); p.poly([q for q in inn if q[0]<=388]+[(386,684)],(58,62,78),2,.2)
    c=np.asarray(Image.open(W+'c_kokeeno_h.png').convert('RGB')).astype(float); m=(c.min(2)>150); m[:440]=0; m[620:]=0; m[:,:325]=0; m[:,402:]=0; m=nd.binary_opening(m,iterations=1); l,k=nd.label(m); m=l==1+np.argmax([ (l==i+1).sum() for i in range(k)]); ys,xs=np.where(m); q=Image.fromarray((m*255).astype('uint8')).crop((xs.min()-3,ys.min()-3,xs.max()+4,ys.max()+4)); q=q.resize((round(q.width*1.35),round(q.height*1.35)),Image.LANCZOS)
    f=p.im.copy(); f.paste((206,200,184),(386-q.width//2,528-q.height//2),q); f.save(W+'d_shield.png'); print(q.size)
else:
    import people as P; run=P.painter(); im=Image.open(W+'d_shield.png').convert('RGB'); b=(180,330,596,874)
    run(np.asarray(im.crop(b).resize((832,1088),Image.LANCZOS)),'gouache painting, 1990s Sierra adventure game VGA character art, greek hoplite guard in profile, arm hidden behind a large dark slate shield with a worn bronze rim, a white sitting greyhound painted on the shield, bronze cuirass, red pleated kilt, wooden spear, dramatic warm side light, scratches and soft highlights on the shield, plain olive green background, visible brush strokes, painterly','hand on the shield, fingers, cartoon, vector art, flat shading, outlines, 3d render, text, watermark, man on shield, frame, border',{'p':(6,.4),'q':(6,.5)},.45,24,.45,W+'v_shield_%s.png')
    old=Image.open(W+'c_kokeeno_hand.png').convert('RGB'); q=Image.new('L',old.size); ImageDraw.Draw(q).polygon([(386+(x-386)*1.05,535+(y-535)*1.03) for x,y in SH],fill=255); q=q.filter(ImageFilter.GaussianBlur(3))
    for w in 'pq': n=im.copy(); n.paste(Image.open(W+f'v_shield_{w}.png').convert('RGB').resize((416,544),Image.LANCZOS),b[:2]); o=old.copy(); o.paste(n,(0,0),q); o.save(W+f'c_kokeeno_s{w}.png')
