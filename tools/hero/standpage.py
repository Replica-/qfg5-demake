"""python build/hero/standpage.py out.png sheet.png...: the figures of standsd.py with his finished face, whole and the chest large, beside the sprite and what is in the game"""
import sys,numpy as np; from PIL import Image,ImageDraw; from scipy import ndimage as nd
x0,y0,w,h=map(int,open('build/standsd2/place.txt').read().split()); art=Image.open('art/hero/3-5-2-0.png').convert('RGBA').resize((w,h),Image.LANCZOS); A=np.asarray(art).astype(float); G=(108,132,96)
def face(im):
    a=np.asarray(im).astype(float).copy(); chin=int(h*.183); row=np.arange(h)[:,None]; m=A[...,3]/255*np.clip((chin-row)/10+.5,0,1); sub=a[y0:y0+h,x0:x0+w]
    old=nd.gaussian_filter((nd.binary_dilation((np.abs(sub-np.array(G)).max(2)>34)&(row<chin-6),iterations=9)).astype(float),2)*np.clip((chin-14-row)/10+.5,0,1); bg=np.median(a[y0:y0+60,:40],(0,1)); sub=sub*(1-old[...,None])+bg*old[...,None]      # the painter's own head goes first
    a[y0:y0+h,x0:x0+w]=sub*(1-m[...,None])+A[...,:3]*m[...,None]; return Image.fromarray(a.clip(0,255).astype('uint8'))
now=Image.new('RGB',(448,960),G); now.paste(art,(x0,y0),art); L=[('sprite',Image.open('build/standsd2/layout.png')),('in the game now',now)]+[('ABCDEFGH'[i],face(Image.open(p).crop((0,0,448,960)))) for i,p in enumerate(sys.argv[2:])]
o=Image.new('RGB',(448*len(L),900+470)); d=ImageDraw.Draw(o)
for i,(n,im) in enumerate(L): o.paste(im.crop((0,40,448,940)),(i*448,0)); o.paste(im.crop((74,140,374,454)).resize((448,469),Image.LANCZOS),(i*448,901)); d.text((i*448+12,8),n,fill='white',font_size=40)
o.save(sys.argv[1])
