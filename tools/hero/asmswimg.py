"""The painted stroke: art/hero/5-<tilt>-0-<n>.png, lying head to the right, then turned head up as the game holds it."""
import sys; sys.path[:0]=['build/hero']; sys.argv=['x','G','n_none']; import finalst as F; import numpy as np; from PIL import Image; from scipy import ndimage as nd; from gold import gold
BG=np.array([112,122,134],float); st=lambda x,a,b:np.clip((x-a)/(b-a),0,1); head=F.H['0:0:0']; C=89
def matte(a,lo,hi): return nd.gaussian_filter(st(np.abs(a-BG).max(2),lo,hi),.5)
hc=np.asarray(head.resize((C,C),Image.LANCZOS)).astype(float); hm=matte(hc,36,66)*(1-st(np.mgrid[0:C,0:C][0]/C,.66,.72)); y,x=np.nonzero((hc[...,0]>190)&(hc[...,1]>140)&(hc[...,2]<120)); HT,HR=y.min(),x.max(); HI=Image.fromarray(np.dstack([hc,hm*255]).astype('uint8'))
show=Image.new('RGB',(1344,1536),(70,110,150))
for p in (0,1):
    a=np.asarray(Image.open(f'build/hero/g/swim{p}.png').convert('RGB')); g=np.asarray(Image.open(f'build/hero/sheets/swim{p}.png').convert('RGB')); a=gold(a,g,4).astype(float); g=g.astype(float)
    ga=nd.gaussian_filter((np.abs(np.asarray(Image.open(f'build/hero/sheets/swim{p}_alpha.png')).astype(float))>127).astype(float),1.0); al=np.maximum(st(ga,.35,.65),st(ga,.03,.1)*matte(a,36,66)); al*=np.where((ga<.7)&(np.abs(a-BG).max(2)<14),0,1); near=nd.distance_transform_edt(ga>.5)<8; al=np.where(near&(np.abs(a-BG).max(2)<17),0,al); al=nd.gaussian_filter(al,.6)      # no ground along his edge
    v=(a[...,0]>a[...,1]*1.45)&(a[...,0]>a[...,2]*1.8)&(a[...,0]<205); w=nd.gaussian_filter(nd.binary_opening(v,iterations=3).astype(float),2)[...,None]; a=a*(1-w)+a*[.9,.99,1.3]*w      # the vest as in his other pictures
    for k in range(6):
        X,Y=k%2*672,k//2*256; c=a[Y:Y+256,X:X+672]; m=al[Y:Y+256,X:X+672]; q=g[Y:Y+256,X:X+672]; h=(q[...,0]>185)&(q[...,1]>135)&(q[...,2]<115)&(q[...,0]-q[...,2]>90); h=nd.binary_opening(h,iterations=2); yy,xx=np.nonzero(h); t,r,l,b=yy.min(),xx.max(),xx.min(),yy.max()
        for tilt in (0,25):
            m2=m.copy(); wipe=np.zeros(m.shape); wipe[max(0,t-8):t+46,l-3:r+14]=1; keep=nd.gaussian_filter(np.where((np.abs(c-np.array([225,225,225])).max(2)<45)&(np.arange(256)[:,None]>t+20),0,wipe),1.2); m2=m2*(1-keep)
            im=Image.new('RGBA',(672,548)); im.paste(Image.fromarray(np.dstack([c,m2*255]).astype('uint8')),(0,146)); hh=HI
            big=Image.new('RGBA',(672,548)); big.paste(HI,(r+4-HR,146+t-2-HT)); piv=((l+r)//2-6,146+t+38)
            if tilt: big=big.rotate(-tilt,Image.BICUBIC,center=piv)
            im.alpha_composite(big) if True else 0
            if not tilt: show.paste(im.crop((0,146,672,402)),(X,p*768+Y),im.crop((0,146,672,402)))
            im.rotate(90,expand=True).resize((330,405),Image.LANCZOS).save(f'art/hero/5-{tilt}-0-{p*6+k}.png')
show.save('build/hero/swim_show.png')
