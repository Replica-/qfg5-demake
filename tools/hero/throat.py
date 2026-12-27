"""python build/hero/throat.py face throat [out.png]: pixels to the left. The standing hero facing us (3-5-2-0): his face and the markings of the throat (shadow under the chin, sinews, hollow) go to the middle of the collar's opening; collar, vest and all else stay where they are.
The markings are lifted off the plain skin and set down again as they are, nothing bent. From build/hero/before_standvest/pecs.png."""
import sys,numpy as np; from PIL import Image,ImageDraw; from scipy import ndimage as nd
HEAD,TH=int(sys.argv[1]),int(sys.argv[2]); a=np.asarray(Image.open('build/hero/before_standvest/pecs.png').convert('RGBA')).astype(float); H,W=a.shape[:2]; a[...,:3]*=a[...,3:]/255; y,x=np.mgrid[:H,:W].astype(float); k=6
def poly(P,s):
    m=Image.new('L',(W*k,H*k)); ImageDraw.Draw(m).polygon([(int(p*k),int(q*k)) for p,q in P],fill=255); return nd.gaussian_filter(np.asarray(m.resize((W,H),Image.BOX))/255.,s)
left=lambda z,n:np.concatenate([z[:,n:],np.zeros_like(z[:,:n])],1) if n else z
j=poly([(60,0),(185,0),(172,96),(150,104),(146,105.5),(141,103.5),(139,104),(135.8,108),(130,111.3),(123,113.4),(116.7,113.3),(110,111.3),(103.3,107),(99.5,103),(96,107),(90,105),(80,100)],.6)      # head and hair down to the jaw
open_=poly([(97,108),(140,106),(139,125),(136,145),(131,163),(122,178),(114,181),(106,172),(99,155),(95,135),(93.5,120)],.1)>.5      # the skin inside the collar
skin=open_&(j<.02); idx=nd.distance_transform_edt(~skin,return_distances=False,return_indices=True); body=a*(1-j[...,None]); under=(j>=.02)&(x>99)&(x<np.interp(y,[97,107],[132,142]))&(y>97)
full=a[tuple(idx)]; body[under]=full[under]      # the neck goes on behind the chin
g=lambda z,s:np.stack([nd.gaussian_filter(z[...,q],s) for q in range(3)],-1)/np.maximum(nd.gaussian_filter(w,s),1e-3)[...,None]
w=(skin|under).astype(float); plain=g(full[...,:3]*w[...,None],9); mark=full[...,:3]-plain      # the markings alone
zone=poly([(104,98),(137,98),(136,120),(134,133),(127,140),(112,140),(106,132),(103,118)],2.2)*(skin|under)      # where they lie
z0=zone[...,None]; z1=left(zone,TH)[...,None]*nd.gaussian_filter(nd.binary_erosion(skin|under,iterations=2).astype(float),1)[...,None]
new=body[...,:3]-mark*z0; new=new*1.0+left(mark,TH)*z1-0; body[...,:3]=np.where((skin|under)[...,None],new,body[...,:3])
h=left(a*j[...,None],HEAD); o=body*(1-h[...,3:]/255)+h
v=o[...,3]; solid=v>250; gap=nd.binary_closing(solid,np.ones((3,3)),iterations=3)&~solid&(y>97)&(y<113)&(x>78)&(x<150); near=o[tuple(nd.distance_transform_edt(~solid,return_distances=False,return_indices=True))]; o=np.where(gap[...,None],o+near*(1-v[...,None]/255),o)
if HEAD:      # stray pixels where the hair met the collar
    q=np.stack([nd.gaussian_filter(nd.median_filter(o[...,c],9),.8) for c in range(4)],-1); s=(poly([(80,100),(104,100),(104,112),(80,111)],1.2)+poly([(134,96),(149,96),(149,107),(134,107)],1.2)).clip(0,1)*(1-left(j,HEAD)); o=o*(1-s[...,None])+q*s[...,None]
if HEAD: o*=(1-poly([(82,102),(90,102),(90,106),(87,107.2),(82,107.2)],.5))[...,None]      # a last fleck of the old hair
al=o[...,3:]; o[...,:3]=np.where(al>1,o[...,:3]*255/np.maximum(al,1),0); im=Image.fromarray(o.clip(0,255).round().astype('uint8'))
if len(sys.argv)>3: im.save(sys.argv[3])
else:
    for q in ('art/hero','dist/hero','build/front_before'): im.save(q+'/3-5-2-0.png')
