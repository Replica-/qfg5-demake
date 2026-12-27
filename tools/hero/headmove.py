"""python build/hero/headmove.py head neck [out.png] (pixels to the left; the neck piece slides under the chin): the standing hero facing us: head, neck, open chest and collar moved to the left as ONE stiff piece (nothing in it bent; the user: "it should be moved as is").
Only the plain leather gives way: it is drawn after the collar on the right and covered on the left; the shading below the V follows it and is back in place at the belt. From build/hero/before_standvest/pecs.png."""
import sys,numpy as np; from PIL import Image,ImageDraw; from scipy import ndimage as nd
HEAD,D=int(sys.argv[1]),int(sys.argv[2]); a=np.asarray(Image.open('build/hero/before_standvest/pecs.png').convert('RGBA')).astype(float); H,W=a.shape[:2]; a[...,:3]*=a[...,3:]/255; y,x=np.mgrid[:H,:W].astype(float); e=lambda t:(lambda u:u*u*(3-2*u))(np.clip(t,0,1)); k=6
P=[(60,0),(185,0),(172,96),(156,104),(162,121),(163,131),(157,130),(149,124),(149,146),(147,165),(141,182),(131,198),(122,209),(107,196),(96.5,182),(89.5,169),(86,152),(83.5,133),(81.5,119),(88,107),(80,100)]
m=Image.new('L',(W*k,H*k)); ImageDraw.Draw(m).polygon([(int(p*k),int(q*k)) for p,q in P],fill=255); m=np.asarray(m.resize((W,H),Image.BOX))/255.
hard=m>.02; core=nd.binary_dilation(hard,iterations=1)
# the body without the piece: its place filled with the nearest leather of the same row
body=a.copy(); rows=range(100,214)
for r in rows:
    c=np.nonzero(core[r])[0]
    if not len(c): continue
    l,h=c.min()-1,c.max()+1; t=np.linspace(0,1,h-l+1)[:,None]; body[r,l:h+1]=body[r,l-2]*(1-t)+body[r,h+2]*t
body[:100]=0
s=body.copy(); f=nd.gaussian_filter(nd.binary_dilation(core,iterations=4).astype(float),2.5)[...,None]*(y>=122)[...,None]; al=np.maximum(nd.gaussian_filter(body[...,3],(7,2)),1); s=np.stack([nd.gaussian_filter(body[...,q],(7,2))/al*body[...,3] for q in range(3)]+[body[...,3]],-1); body=body*(1-f)+s*f
edge=np.interp(y,[150,165,182,198,209],[148,147,141,131,122]); right=1-e((x-edge)/(np.interp(y,[130,200],[173,166])-edge)); left=e((x-62)/22); amp=np.interp(y,[165,200],[min(D,7),D])      # little beside the collar, or the leather folds over
dl=amp*right*left*(1-e((y-206)/24))*(y>100)      # the leather's own shading follows
moved=np.stack([nd.map_coordinates(body[...,q],[y,x+dl],order=1) for q in range(4)],-1); w=((y>=118)&(dl>.01)).astype(float)[...,None]; body=body*(1-w)+moved*w
J=[(60,0),(185,0),(172,96),(150,104),(146,105.5),(141,103.5),(139,104),(135.8,108),(130,111.3),(123,113.4),(116.7,113.3),(110,111.3),(103.3,107),(99.5,103),(96,107),(90,105),(80,100)]      # head and hair down to the jaw
j=Image.new('L',(W*k,H*k)); ImageDraw.Draw(j).polygon([(int(p*k),int(q*k)) for p,q in J],fill=255); j=nd.gaussian_filter(np.asarray(j.resize((W,H),Image.BOX))/255.,.6)
neck=a.copy(); under=(j>.02)&(x>104)&(x<138)&(y>98); src=(m>.98)&(j<.01)&(y<135)&(x>103)&(x<139)&(a[...,0]-a[...,2]>45); idx=nd.distance_transform_edt(~nd.binary_erosion(src),return_distances=False,return_indices=True); neck[under]=np.stack([nd.gaussian_filter(a[tuple(idx)][...,q],1.5) for q in range(4)],-1)[under]      # his skin goes on behind the chin
nm=np.where(under,1,m*(1-j)); m=nm; a_head=a; a=neck
piece=np.zeros_like(a); mm=np.zeros_like(m); piece[:,:W-D]=a[:,D:]; mm[:,:W-D]=m[:,D:]; mm=mm[...,None]; o=body*(1-mm)+piece*mm; h=np.zeros_like(a); hm=np.zeros_like(m); h[:,:W-HEAD]=a_head[:,HEAD:]; hm[:,:W-HEAD]=j[:,HEAD:]; hm=hm[...,None]; o=o*(1-hm*h[...,3:]/255)+h*hm; v=o[...,3]; solid=v>250; gap=nd.binary_closing(solid,np.ones((3,3)),iterations=3)&~solid&(y>97)&(y<113)&(x>78)&(x<146); idx=nd.distance_transform_edt(~solid,return_distances=False,return_indices=True); near=o[tuple(idx)]; o=np.where(gap[...,None],o+near*(1-v[...,None]/255),o)      # pinholes between hair and collar
al=o[...,3:]; o[...,:3]=np.where(al>1,o[...,:3]*255/np.maximum(al,1),0); im=Image.fromarray(o.clip(0,255).round().astype('uint8'))
if len(sys.argv)>3: im.save(sys.argv[3])
else:
    for q in ('art/hero','dist/hero','build/front_before'): im.save(q+'/3-5-2-0.png')
