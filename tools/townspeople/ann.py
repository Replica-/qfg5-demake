"""Gnome Ann as in QFG5: a grown barmaid in an open, scooped blouse instead of a buttoned collar. guide|paint: c_ann_n.png -> d_annw.png -> v_annw_*.png"""
import sys; A=sys.argv[1:]; R='D:/development/qfg5-demake/'; W=R+'build/folk/'; sys.path[:0]=[R+'tools']; sys.argv=sys.argv[:1]
import numpy as np, scipy.ndimage as nd
from PIL import Image,ImageDraw,ImageFilter
if A[0]=='guide':
    im=Image.open(W+'c_ann_n.png').convert('RGB')
    def poly(P,c,b=1.5):
        m=Image.new('L',im.size); ImageDraw.Draw(m).polygon(P,fill=255); im.paste(c,(0,0),m.filter(ImageFilter.GaussianBlur(b)))
    def line(P,c,w,b=1.5):
        m=Image.new('L',im.size); ImageDraw.Draw(m).line(P,fill=255,width=w,joint='curve'); im.paste(c,(0,0),m.filter(ImageFilter.GaussianBlur(b)))
    poly([(290,300),(530,300),(536,380),(528,470),(300,470),(286,380)],(226,222,208),3)     # blouse without collar and buttons
    poly([(372,284),(452,284),(470,304),(516,312),(512,346),(486,372),(446,384),(410,387),(374,384),(334,372),(308,346),(304,312),(352,304)],(226,164,118),2)
    line([(366,318),(396,326)],(188,122,82),4,2.5); line([(454,318),(426,326)],(188,122,82),4,2.5); poly([(376,280),(448,280),(440,304),(412,314),(386,304)],(186,118,78),5)
    line([(411,362),(411,384)],(186,120,84),4,2.5)
    line([(304,312),(308,346),(334,373),(374,386),(410,389),(446,386),(486,373),(512,346),(516,312)],(246,244,236),9,1.2)
    for x in range(322,510,20): line([(x,384-abs(x-410)*.12),(410+(x-410)*.88,450)],(182,176,158),3,1.6)
    im.save(W+'d_annw.png')
else:
    import people as P; run=P.painter()
    run(np.asarray(Image.open(W+'d_annw.png').convert('RGB')),'gouache painting, 1990s Sierra adventure game VGA character art, realistic full body figure, sturdy stout middle aged gnome barmaid, mature woman about fifty years old, broad face with laugh lines, wrinkles around the eyes, strong chin, red lipstick, knowing smile, brown hair, pointed ears, red pointed cap, white linen peasant blouse with a wide open scooped neckline and puffed sleeves, black leather belt, dark green pleated skirt, white apron, thick sturdy legs, red shoes, realistic anatomy, dramatic warm side light from the left, strong deep shadows, plain olive green background, crisp edges, visible brush strokes, painterly',
        'child, girl, teenager, young, baby face, doll, toy, nude, lingerie, collar, buttons, cartoon, comic, caricature, anime, vector art, flat shading, line art, outlines, 3d render, plastic, blurry, text, watermark, signature, scenery, extra limbs, frame, border',{'p':(6,.5),'q':(1,.56),'r':(3,.6)},.35,24,.45,W+'v_annw_%s.png')
