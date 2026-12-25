import sys; R='D:/development/qfg5-demake/'; W=R+'build/folk/'; sys.path[:0]=[R+'tools']; sys.argv=sys.argv[:1]
import numpy as np
from PIL import Image
import people as P; run=P.painter()
im=Image.open(W+'c_gort_n.png').convert('RGB').crop((250,0,650,520)).resize((800,1040),Image.LANCZOS); q=Image.new('RGB',(832,1088),(108,132,96)); q.paste(im,(16,24))
run(np.asarray(q),"gouache painting, 1990s Sierra adventure game VGA portrait, frankenstein's monster, sage green skin, flat topped square head with short coarse black hair and a ragged fringe, heavy brow, sad deep set tired eyes, long upper lip, closed mouth, heavy jaw, wrinkles, thick neck, dark green waistcoat, brown linen shirt, realistic anatomy, dramatic warm side light from the left, strong shadows, plain olive green background, visible brush strokes, painterly",
 'cartoon, comic, caricature, anime, disney, pixar, vector art, flat shading, cel shading, line art, outlines, toy, 3d render, plastic, beret, hat, cap, teeth, fangs, bolts, stitches, text, watermark, signature, frame, border',{'p':(6,.46),'q':(6,.56),'r':(5,.56)},.35,24,.5,W+'h_gort_%s.png')
