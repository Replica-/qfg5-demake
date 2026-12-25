"""The heroes of the selection screen (view 140): the whole painted face laid on down to the chin (which is drawn out, the heads end below the mouth). finalg.py lets the heads fade out at row 8.6 to 10.4, which here is the mouth.
From the frames as finalg.py left them (build/folk/h140) and the heads build/hero/g/h_pose_*.png -> art/hero"""
import hashlib,json,os,sys; R='E:/development/qfg5-demake/'
import numpy as np, scipy.ndimage as nd
from PIL import Image,ImageDraw
P=json.load(open(R+'build/hero/plan140.json')); C=384; BG=np.array((112,122,134.)); SX,SY=3.6,4.32; G=nd.gaussian_filter; size={tuple(k):(w/SX,h/SY) for _,fr,_,_ in P['bodies'] for k,x,y,w,h in fr}
cells={}
for nm,_,ks in P['heads']:
    s=Image.open(R+f'build/hero/g/{nm}.png').convert('RGB')
    for j,k in enumerate(ks):
        c=s.crop((j%4*C,j//4*C,j%4*C+C,j//4*C+C)); g=R+'build/hero/g/gold/'+hashlib.md5(c.tobytes()).hexdigest()+'.png'; cells[k]=Image.open(g).convert('RGB') if os.path.exists(g) else c
MOUTH={'140:2:2':(10.2,11.8,10.9),'140:2:3':(10.2,10.6,10.),'140:2:5':(10.1,5.2,5.5)}      # where the script finds it wrongly: row, column, middle of the chin
OTHER={'140:0:6':'140:0:7','140:1:3':'140:1:4'}                                             # a second head shines through; the chin is cut off at the mouth
FRONT={'140:0:5':[(6.6,9.4),(8.2,8.6),(10,9.2),(11.5,10.2),(14.5,10.6),(14.5,16),(6.4,16)],'140:0:6':[(9.2,10.2),(11,9),(14.5,10),(14.5,16),(9.2,16)],'140:0:7':[(8.8,11.6),(10.4,10.7),(14.6,10.4),(14.6,16),(5,16),(5,13)],'140:0:8':[(3,12.6),(6,11.8),(11,12.4),(11,16),(3,16)],'140:0:9':[(9.6,10.4),(11.6,8.8),(14.6,9),(14.6,16),(8.8,16),(8.8,12)]}      # hands before the face, in sprite pixels from the corner of the head
def one(k):
    v,l,c=map(int,k.split(':')); im=Image.open(R+f'build/folk/h140/3-140-{l}-{c}.png').convert('RGBA'); o=np.asarray(im).astype(float); h,w=o.shape[:2]; sw,sh=size[3,v,l,c]; sx,sy=w/sw,h/sh; t=OTHER.get(k,k); _,ox,oy=P['use'][k]; pw,ph=round(14*sx),round(11.67*sy)
    c0=np.asarray(cells[t].resize((pw,ph),Image.LANCZOS)).astype(float); best=(1e18,0,0); X0,Y0=round((ox+2.5)*sx),round((oy+2.8)*sy); top=round(7.6*sy); f=np.abs(c0-BG).max(2)>60
    for dy in range(-round(sy),round(sy)+1):
        for dx in range(-round(1.5*sx),round(1.5*sx)+1):
            x,y=X0+dx,Y0+dy
            if x<0 or y<0 or x+pw>w: continue
            a=o[y:y+top,x:x+pw]; m=f[:top]&(a[...,3]>200); e=np.abs(a[...,:3]-c0[:top]).sum(2)[m].mean()+(~m&f[:top]).sum()*.02
            if e<best[0]: best=(e,x,y)
    e,x,y=best; yy,xx=np.mgrid[0:h,0:w]; r=(yy-y)/sy; q=(xx-x)/sx; full=np.zeros((h,w,3)); s=np.s_[y:min(h,y+ph),x:x+pw]; full[s]=c0[:min(h,y+ph)-y]
    R_,G_,B_=full[...,0],full[...,1],full[...,2]; skin=(R_>G_*1.18)&(R_>95)&(B_>R_*.30)&(G_>R_*.42); hair=(R_>120)&(G_>R_*.60)&(B_<G_*.62); inside=(r>=0)&(r<11.67)&(q>=0)&(q<14)
    # the face: skin and hair joined to the middle of it, without collar and ground
    m=nd.binary_closing((skin|hair)&inside,iterations=2); L,n=nd.label(m); mid=L[int(y+8*sy),int(x+7.4*sx)] or 1+int(np.argmax(nd.sum(m,L,range(1,n+1)))); m=nd.binary_fill_holes(L==mid); cx=q[(r>8)&(r<9)&m].mean(); 
    # the painted heads end just below the mouth: what is there is drawn out to a chin, rounded and shaded
    red=G(np.where(skin&(r>8.8)&(r<11)&(np.abs(q-cx)<3.2)&nd.binary_erosion(m,iterations=3),R_/np.maximum(G_,1),0),(.25*sy,.5*sx)); my,mx=np.unravel_index(np.argmax(red),red.shape); mr,mq=r[my,mx],q[my,mx]; mr,mq,jx=MOUTH.get(k,(mr,mq,cx+(mq-cx)*.75)); r0=mr+.45; end=max(11.2,min(11.62,r0+.08)); m0=m; LEN=2.25; chin=mr+LEN-np.clip(np.abs(q-jx)-.75,0,9)**2*.17
    rs=np.where(r>r0,r0+(r-r0)*(end-r0)/(mr+LEN-r0),r); full=np.dstack([nd.map_coordinates(full[...,i],[y+rs*sy,xx.astype(float)],order=1,mode='nearest') for i in range(3)]); m=nd.map_coordinates(m.astype(float),[y+rs*sy,xx.astype(float)],order=1,mode='nearest')>.5
    e_=lambda c_,w_:np.exp(-((r-mr-c_)/w_)**2); u=q-jx; low=np.clip((r-mr-.1)/.5,0,1); sh=1-.13*e_(.75,.26)*np.exp(-(u/1.0)**2)+.09*e_(1.4,.42)*np.exp(-((u+.25)/.9)**2)-low*.20*np.clip(1-(chin-r)/.75,0,1)-low*.10*np.clip((np.abs(u)-1.2)/2,0,1); full=full*sh[...,None]
    a=G(m.astype(float),.8)*(1 if k=='140:0:6' else np.clip((r-7.2)/1.1,0,1))*np.clip((chin-r)/.35,0,1)
    if k in FRONT:
        p=Image.new('L',(w*2,h*2)); ImageDraw.Draw(p).polygon([((x+u*sx)*2,(y+j*sy)*2) for u,j in FRONT[k]],fill=255); a*=1-G(np.asarray(p.resize((w,h),Image.LANCZOS)).astype(float)/255,.9)
    # under the chin: no second mouth or jaw, only neck in the shadow
    b=o[...,:3]; sk=(b[...,0]>b[...,1]*1.15)&(b[...,0]>80)&(b[...,2]>b[...,0]*.28)&(o[...,3]>200)&(r>8.4)&(r<14.6)&(np.abs(q-cx)<3.6)
    if k in FRONT: sk&=G(np.asarray(p.resize((w,h),Image.LANCZOS)).astype(float)/255,1)<.05
    wt=G(sk.astype(float),(1.0*sy,1.3*sx)); sm=np.dstack([G(np.where(sk,b[...,i],0),(1.0*sy,1.3*sx))/np.maximum(wt,1e-3) for i in range(3)]); sm*=(.66+.30*np.clip((r-chin)/2.0,0,1))[...,None]; z=(G(sk.astype(float),.8)*np.clip((14.6-r)/1.3,0,1))[...,None]; b=b*(1-z)+sm*z
    tone=np.median(o[...,:3][(r>5.5)&(r<7.5)&inside&(o[...,0]>o[...,2]*1.25)&(o[...,2]>o[...,0]*.35)&(o[...,3]>200)],0); src=np.median(full[(r>5.5)&(r<7.5)&skin&inside],0); full=full*np.clip(tone/np.maximum(src,1),.85,1.18)
    al=o[...,3].copy()
    if l==1 and c not in (3,4) or (l,c) in ((2,2),(2,3)):                                  # the old jaw beside the new one
        for i in range(max(0,int(y+7.6*sy)),min(h,int(y+(10.7 if l==1 else 12.6)*sy))):
            on=np.nonzero(a[min(i,int(y+10.6*sy))]>.5)[0]
            if not len(on): continue
            was=np.nonzero(m0[min(i,int(y+10.6*sy))])[0]; far=max(on.max(),was.max() if len(was) else 0)+1+(1.6 if l==1 else 4.2)*sx
            lim=on.max()+1-(max(0,(i-y)/sy-10.6))*.28*sx; row=(xx[i]>lim)&(xx[i]<far)&(b[i,:,0]>95)&(b[i,:,0]>b[i,:,2]*1.12)&(b[i,:,2]<205); al[i][nd.binary_dilation(row,iterations=2)&(xx[i]>lim)]=0
        al=np.minimum(o[...,3],G(al,.8))
    if k=='140:0:6':                                                    # nothing of the old hair round the new
        al[(r<8.2)&(r>-3)&(q>-3)&(q<16)&(a<.5)&(b[...,0]>b[...,2]*1.25)&(b[...,0]>110)]=0
    b=b*(1-a[...,None])+full*a[...,None]; al=np.maximum(al,a*255); print(k,'mouth %.1f %.1f middle %.1f'%(mr,mq,cx),'moved',x-X0,y-Y0,'error %.0f'%e); return Image.fromarray(np.dstack([b,al]).clip(0,255).astype('uint8'))
for k in cells:
    if k.startswith('140:') and (len(sys.argv)<2 or k.split(':')[1] in sys.argv[1:]): one(k).save(R+'art/hero/3-'+k.replace(':','-')+'.png')
