"""klein's paintings (build/folk/rest) of the later people: colours back, cut out, as plain as the hero -> art/hero/10-<model>-0-0.png and p.
The canvas is centred on the game's own point under the figure. rest2.py [save] [models..]"""
import sys; R='E:/development/qfg5-demake/'; sys.path[:0]=[R+'tools',R+'build/folk']; A=sys.argv[1:]; sys.argv=sys.argv[:1]
import numpy as np, castcut as C, model3d as M
from PIL import Image,ImageDraw
from scipy import ndimage as nd
IN='C:/development/ComfyUI_windows_portable/ComfyUI/input/rest_%d.png'
PIC={35:'k35_00002_',36:'w36_11_00001_',39:'k39_00001_',40:'k40_00001_',41:'x41_00001_',48:'z48_11_00001_',56:'k56_00001_',59:'x59_00001_',60:'k60_00002_',61:'k61_00001_',65:'k65_00001_',67:'x67_00001_',70:'k70_00002_',71:'k71_00001_',73:'k73_00001_',103:'k103_00002_',104:'k104_00001_',105:'k105_00001_',113:'k113_00001_'}
HEAD={35:.2,36:.24,39:.24,40:.45,41:.22,48:.2,56:.35,59:.3,60:.2,61:.2,65:.2,67:.45,113:.2}; TURN=205; BACK=.5
def guide(m): return IN.replace('%d','36k') if m==36 else IN%m
def raw(m):
    s=np.asarray(Image.open(guide(m)).convert('RGB')).astype(float); q=np.asarray(Image.open(R+'build/folk/rest/%s.png'%PIC[m]).convert('RGB').resize((832,1088),Image.LANCZOS)).astype(float)
    sil=np.abs(s-np.array(C.CLOSE or (108,132,96))).max(2)>9; sil=nd.binary_closing(sil,iterations=2); lab,_=nd.label(~sil); sil|=(np.bincount(lab.ravel())<900)[lab]; near=nd.binary_dilation(sil,iterations=16); return s,q,sil,near
def cut(m):
    s,q,sil,near=raw(m); a=np.asarray(C.cutout(Image.fromarray(q.astype('uint8')),m not in (60,61))).astype(float); a[...,:3]=np.where((nd.binary_erosion(sil,iterations=7)&(a[...,3]<200))[...,None],q,a[...,:3]); al=a[...,3]/255*nd.gaussian_filter(nd.binary_dilation(sil,iterations=11).astype(float),2)
    al=np.maximum(al,nd.gaussian_filter(nd.binary_erosion(sil,iterations=7).astype(float),1.2))   # what the ground's colour ate; the painter keeps to QFG5's outline
    core=sil&(al>.6)                                    # colours of QFG5's figure back, light and strokes stay the painter's
    f=lambda x,w: nd.gaussian_filter(x*w[...,None],(24,24,0))/np.maximum(nd.gaussian_filter(w,24),.02)[...,None]
    w=core.astype(float); a[...,:3]=(a[...,:3]+BACK*(f(s,w)-f(a[...,:3],w))).clip(0,255); return Image.fromarray(np.dstack([a[...,:3],al*255]).astype('uint8'))
def where(m):      # the canvas column of the game's point, and how high it lies, as rest1.py drew him
    p=np.concatenate(M.points(M.Model(m),M.Moves(m*100),0)); D=(TURN-180)%360; c=np.radians(D+90); X=p[:,0]*-np.cos(c)+p[:,1]*np.sin(c); s=np.asarray(Image.open(guide(m)).convert('RGB')).astype(float); on=np.abs(s-np.array([108,132,96])).max(2)>9; xs=np.where(on.any(0))[0]
    return xs[0]+(0-X.min())/(X.max()-X.min())*(xs[-1]-xs[0]),p[:,2].min(),np.ptp(p[:,2])
def picture(m,S):
    q=cut(m); mid,low,high=where(m); b=q.getbbox(); r=max(mid-b[0],b[2]-mid)+1; b=(int(mid-r),b[1],int(mid+r),b[3]); q=q.crop(b); H=max(20,round(high*S)); hh=round(H*C.K*1.2); ww=round(q.width*hh/q.height); wide=int(np.ceil(ww/C.K))
    n='m%d'%m; C.HEAD[n]=HEAD.get(m,.19); C.EYES[n]=.65; q=C.plain(q.convert('RGBa').resize((ww,hh),Image.LANCZOS).convert('RGBA'),n).convert('RGBa'); o=Image.new('RGBa',(round((wide+2*C.M)*C.K),round((H+2*C.M)*C.K*1.2))); o.paste(q,((o.width-ww)//2,round(C.M*C.K*1.2))); return o.convert('RGBA'),wide,H,low*S
if __name__=='__main__':
    S=C.scale(); N=[int(a) for a in A if a.isdigit()] or list(PIC); T=[('hero',Image.open(R+'art/hero/d/3-5-2-0.png').convert('RGBA'))]
    for m in N:
        im,w,h,low=picture(m,S); print(m,w,h,'lowest %.1f'%low,flush=True); T.append((m,im))
        if 'save' in A: f=R+'art/hero/10-%d-0-0'%m; im.save(f+'.png'); im.convert('RGBa').resize((w+2*C.M,h+2*C.M),Image.BOX).convert('RGBA').save(f+'p.png')
    o=Image.new('RGB',(10*300,2*760),(196,70,170)); x=y=0
    for m,im in T:
        im=im.resize((im.width,im.height),1); 
        if x+im.width>3000: x=0; y+=760
        o.paste(im,(x,y+750-im.height),im); ImageDraw.Draw(o).text((x+4,y+4),str(m),fill='white',font_size=24); x+=im.width
    o.save(R+'build/folk/rest/cut_%s.png'%(N[0]))
