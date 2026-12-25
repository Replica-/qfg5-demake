"""6c's body with the face of his QFG2 portrait. port.py draw | (fooocus python) port.py paint | port.py page"""
import os,sys; R='E:/development/qfg5-demake/'; W=R+'build/folk/'; sys.path.insert(0,R+'tools')
import numpy as np
from PIL import Image,ImageDraw,ImageFilter
BOX=(330,80,540,340); BIG=(840,1040); WAYS={'near':(6,.3),'free':(6,.42)}; what=sys.argv[1]
def pale(a):
    """The portrait's red brown skin as light as his hands; brows, hair, fez and lining stay."""
    from scipy import ndimage as nd
    r,g,b=a[...,0],a[...,1],a[...,2]; m=((r>g+18)&(g>b-12)&(r>62)&~((g>r*.68)&(b<g*.55))).astype(float)
    m[:int((178-80)/260*a.shape[0]*.62)]=0; m=nd.gaussian_filter(m,3)[...,None]
    l=a.mean(2,keepdims=True)/255; tone=np.interp(l,[0,.15,.3,.45,.6,.8,1],[0,.16,.40,.60,.74,.87,1])*255
    want=tone*np.array([1.17,.97,.84]); return (a*(1-m)+(want*.8+a*.2)*m).clip(0,255).astype('uint8')
if what=='draw':
    S=8; im=Image.open(W+'port_m.png').convert('RGB'); im=im.resize((im.width*S,im.height*S),Image.BICUBIC); sc=lambda q:[(x*S,y*S) for x,y in q]
    head=[(27,31),(27,35),(30,37),(31,41),(28,43),(26,46),(28,50),(31,54),(33.3,58),(33.6,64),(35.3,71),(38,76),(44,81),(54,86.5),(78,86.5),(76,84),(73.5,80),(73,75),(74,71),(77,68),(79.3,62),(79.3,55),(79,49),(80.3,45),(83.8,41),(83.3,37),(82.3,32),(82,27),(82,23),(78,11),(74,3),(66,1.4),(54,.6),(40,1.2),(31,3),(30,12),(29,24)]
    low=[(27,35),(34,33),(41,29),(50,24.3),(60,21.8),(70,22),(78,24.2),(82,27.4)]; fez=low+[(82,22),(74,3),(66,1.4),(54,.6),(40,1.2),(31,3),(29,24)]
    a=np.asarray(im).astype(float); a[:3*S]=a[3*S]                     # the frame cut the top off
    m=Image.new('L',im.size); ImageDraw.Draw(m).polygon(sc(fez),fill=255); m=np.asarray(m.filter(ImageFilter.GaussianBlur(3)))[...,None]/255.
    l=a.mean(2,keepdims=True); a=a*(1-m)+np.dstack([14+l*.32,22+l*.5,66+l*1.25]).clip(0,235)*m
    im=Image.fromarray(a.clip(0,255).astype('uint8')).convert('RGBA'); b=Image.new('RGBA',im.size); d=ImageDraw.Draw(b)
    d.polygon(sc(low+[(x,y-5.2) for x,y in low[::-1]]),fill=(224,188,36,255)); d.line(sc([(x,y-.6) for x,y in low]),fill=(150,112,18,255),width=9); d.line(sc([(x,y-3.6) for x,y in low]),fill=(250,228,100,255),width=9); im.alpha_composite(b.filter(ImageFilter.GaussianBlur(3)))
    m=Image.new('L',im.size); ImageDraw.Draw(m).polygon(sc(head),fill=255); im.putalpha(m.filter(ImageFilter.GaussianBlur(3)))
    full=Image.open(W+'ferrari_v23.png').convert('RGB'); old=np.asarray(full).astype(int); p=full.copy()
    e=Image.new('L',p.size); ImageDraw.Draw(e).polygon([(355,88),(525,88),(525,250),(512,285),(486,298),(470,306),(440,307),(400,296),(368,264),(350,240)],fill=255); p.paste(full.getpixel((345,120)),(0,0),e)
    s=2.02; h=im.convert('RGBa').resize((round(110*s),round(90*s)),Image.LANCZOS).convert('RGBA'); x0,y0=round(441-61*s),round(305-80*s)
    p.paste(h,(x0,y0),h)
    yy,xx=np.mgrid[:p.height,:p.width]; white=(old.min(2)>150)&(old.max(2)-old.min(2)<60)&(yy>255)&(yy<345)&(xx>360)&(xx<530)&((xx<440)|(yy>290)); green=(old[...,1]>old[...,0]+25)&(yy>262)&(old[...,0]<70)&(xx<530)&(xx>330)&(yy<345)
    k=Image.fromarray(((white|green)*255).astype('uint8')).filter(ImageFilter.MaxFilter(3)).filter(ImageFilter.GaussianBlur(1)); p.paste(full,(0,0),k)
    p.save(W+'port_full.png'); p.crop(BOX).resize((832,1024),Image.LANCZOS).save(W+'port_in.png')
elif what=='paint':
    import people as PP; run=PP.painter()
    run(np.asarray(Image.open(W+'port_in.png')),'gouache painting, 1990s Sierra adventure game VGA portrait, stern crime boss, clean shaven, heavy dark eyebrows, dark brown shadows all round his tired eyes, wrinkled forehead, big nose, sour mouth, heavy jowls, short dark hair, dark blue fez with a wide yellow band, white open collar, green coat, plain olive green background, simple soft shading, visible brush strokes, painterly',
        PP.NEG+', photorealistic, sunglasses, glasses, beard, moustache, goatee, stubble, crooked eyes, signature',WAYS,.4,24,.8,W+'port_%s.png')
else:
    T=[]
    for n in WAYS:
        f=Image.open(W+'port_full.png'); h=Image.fromarray(pale(np.asarray(Image.open(W+f'port_{n}.png')).astype(float))).resize((210,260),Image.LANCZOS); m=Image.new('L',(210,260)); ImageDraw.Draw(m).rectangle([6,6,203,248],fill=255); f.paste(h,BOX[:2],m.filter(ImageFilter.GaussianBlur(4)))
        ImageDraw.Draw(f).rectangle([300,860,352,960],fill=f.getpixel((290,900))); f.save(W+f'ferrari_port_{n}.png'); T.append((n,f))
    import spk,gra; q5=gra.frames(spk.Spk(spk.DEFAULT_DATA+r'\CDN.SPK').read('GRA/100046.GRA'))[0][0].convert('RGB'); q2=Image.open(W+'port_m.png').crop((10,2,100,88)); O=Image.open(W+'ferrari_slimmer.png')
    o=Image.new('RGB',(3*474+470,1088),(30,30,30))
    for i,(l,f) in enumerate([('before',O)]+T):
        g=f.resize((470,615),Image.LANCZOS); ImageDraw.Draw(g).text((8,6),{'before':'before (moustache)','near':'A, close to the portrait','free':'B, painted more freely'}[l],fill='white',font_size=26); o.paste(g,(i*474,0)); o.paste(f.crop((330,110,540,319)).resize((470,468),Image.LANCZOS),(i*474,619))
    for im,y,l in ((q2,0,'QFG2 portrait (mirrored)'),(q5,560,'QFG5 portrait')):
        g=im.resize((470,round(im.height*470/im.width)),Image.LANCZOS); o.paste(g,(3*474,y+40)); ImageDraw.Draw(o).text((3*474+8,y+6),l,fill='white',font_size=26)
    o.save(W+'ferrari_port_page.png')
