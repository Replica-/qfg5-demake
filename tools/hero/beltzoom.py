"""python build/hero/beltzoom.py out.png x0,y0,x1,y1 label=pic...: the belt enlarged, below it the same much brighter, so that leftovers show"""
import sys,numpy as np; from PIL import Image,ImageDraw,ImageFont
F=ImageFont.truetype('arial.ttf',22); b=tuple(int(v) for v in sys.argv[2].split(',')); k=6; w,h=(b[2]-b[0])*k,(b[3]-b[1])*k; L=[a.split('=') for a in sys.argv[3:]]
o=Image.new('RGB',((w+8)*len(L),2*h+44),(40,40,40)); d=ImageDraw.Draw(o)
for n,(t,p) in enumerate(L):
    i=Image.open(p).convert('RGBA'); c=Image.new('RGB',i.size,(108,132,96)); c.paste(i,(0,0),i); c=c.crop(b).resize((w,h),3); o.paste(c,(n*(w+8),36)); o.paste(Image.fromarray((255*(np.asarray(c)/255.)**.45).astype('uint8')),(n*(w+8),h+42)); d.text((n*(w+8)+6,6),t,fill='white',font=F)
o.save(sys.argv[1])
