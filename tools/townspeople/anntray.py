"""Gnome Ann's tray, upright on her left hand as in QFG5's animation 5203: a blue bowl of fruit and a brass tankard. After annfix.py.
guide: c_ann_w.png -> d_anntray.png; paint (Fooocus) -> v_anntray_*.png and c_ann_x_*.png"""
import sys; A=sys.argv[1:]; R='E:/development/qfg5-demake/'; W=R+'build/folk/'; sys.path[:0]=[R+'tools']; sys.argv=sys.argv[:1]
import numpy as np, scipy.ndimage as nd
from PIL import Image,ImageDraw,ImageFilter
BOX=(416,60,832,604)
if A[0]=='guide':
    im=Image.open(W+'c_ann_w.png').convert('RGB'); y,x=np.mgrid[0:1088,0:832]
    def mask(P,b): m=Image.new('L',(832*2,1088*2)); ImageDraw.Draw(m).polygon([(u*2,v*2) for u,v in P],fill=255); return m.resize((832,1088),Image.LANCZOS).filter(ImageFilter.GaussianBlur(b))
    def poly(P,c,b=.8,dark=.45,dx=1):   # coloured, darker towards the right
        m=mask(P,b); xs=[p[0] for p in P]; t=np.clip((x-min(xs))/(max(xs)-min(xs)+1e-6),0,1)[...,None]; q=np.array(c,float)*(1.12-dark*t**1.4); im.paste(Image.fromarray(q.clip(0,255).astype('uint8')),(0,0),m)
    def el(cx,cy,a,b): return [(cx+a*np.cos(i*np.pi/24),cy+b*np.sin(i*np.pi/24)) for i in range(48)]
    g=tuple(int(v) for v in np.median(np.asarray(im)[:,-30:].reshape(-1,3),0)); im.paste(g,(0,0),mask([(552,480),(720,476),(720,800),(588,800),(586,740),(596,731),(596,704),(566,612),(530,545)],1.2))
    S=(224,160,120)
    poly([(566,470),(640,466),(672,492),(668,528),(636,540),(596,524),(570,496)],S,1.2)
    poly([(612,520),(604,480),(616,430),(630,360),(642,296),(674,294),(680,350),(686,420),(686,484),(672,528),(640,542)],S,1.2,.5)
    poly([(622,266),(706,262),(700,284),(684,302),(650,306),(632,294)],S,1,.4)
    for u in (642,660,678): im.paste((168,104,74),(0,0),mask([(u,272),(u+3,272),(u+5,292),(u+2,292)],.8))
    poly(el(664,256,122,17),(112,140,146),.6,.3); poly(el(664,250,122,16),(186,216,218),.6,.25)
    T=(30,96,140); poly([(560,190),(668,190),(660,236),(640,250),(588,250),(568,236)],T,.6,.55); poly(el(614,190,55,13),(18,58,90),.6,.3)
    for u,v,r,c in ((586,182,15,(206,54,50)),(612,176,17,(226,160,50)),(640,183,15,(104,166,60)),(600,190,12,(226,160,50)),(626,191,12,(206,54,50))): poly(el(u,v,r,r),c,.6,.5)
    poly([(559,192),(669,192),(667,204),(561,204)],(44,120,166),.6,.5)
    M=(190,150,62); d=[(752,152),(776,156),(780,196),(752,212)]; m=Image.new('L',im.size); ImageDraw.Draw(m).line([(738,150),(768,154),(774,190),(738,208)],fill=255,width=9,joint='curve'); im.paste((150,112,44),(0,0),m.filter(ImageFilter.GaussianBlur(.8)))
    poly([(690,128),(748,128),(742,160),(740,200),(750,246),(686,246),(696,200),(696,160)],M,.6,.6); poly(el(719,128,29,8),(236,226,196),.6,.2); poly([(692,206),(744,206),(745,214),(690,214)],(150,112,44),.6,.5)
    im.save(W+'d_anntray.png')
elif A[0]=='join':   # the chosen take, its ground made that of the rest: -> c_ann_x.png
    a=np.asarray(Image.open(W+f'c_ann_x{A[1]}.png').convert('RGB')).astype(float); y,x=np.mgrid[0:1088,0:832]; G=np.median(a[620:1000,-60:].reshape(-1,3),0); H=np.median(a[80:560,-24:].reshape(-1,3),0)
    d=nd.gaussian_filter(np.minimum(np.abs(a-H).max(2),np.abs(a-G).max(2)),1); near=d<17; l,n=nd.label(near); big=np.isin(l,np.unique(np.r_[l[:,-1],l[-1]])[1:]); m=nd.gaussian_filter((big&(x>524)&(y<640)).astype(float),1)[...,None]; Image.fromarray((a*(1-m)+G*m).clip(0,255).astype('uint8')).save(W+'c_ann_x.png')
else:
    import people as P; run=P.painter(); im=Image.open(W+'d_anntray.png').convert('RGB')
    run(np.asarray(im.crop(BOX).resize((832,1088),Image.LANCZOS)),'gouache painting, 1990s Sierra adventure game VGA character art, tavern barmaid carrying a round silver tray upright on the palm of her raised hand, bent sturdy bare arm with elbow and forearm, on the tray a blue glazed bowl full of apples and oranges and a tall brass tankard with a handle, white puffed linen sleeve, realistic anatomy, warm side light from the left, strong shadows, plain olive green background, crisp edges, visible brush strokes, painterly','two arms, extra hand, extra fingers, cartoon, comic, vector art, flat shading, line art, outlines, 3d render, plastic, blurry, text, watermark, scenery, table, frame, border',{'p':(6,.46),'q':(1,.5),'r':(3,.54)},.45,24,.45,W+'v_anntray_%s.png')
    keep=Image.new('L',im.size); ImageDraw.Draw(keep).polygon([(536,60),(832,60),(832,604),(560,604),(536,500),(532,380),(530,262)],fill=255); keep=keep.filter(ImageFilter.GaussianBlur(5))
    for w in 'pqr': n=im.copy(); n.paste(Image.open(W+f'v_anntray_{w}.png').convert('RGB').resize((416,544),Image.LANCZOS),BOX[:2]); o=im.copy(); o.paste(n,(0,0),keep); o.save(W+f'c_ann_x{w}.png')
