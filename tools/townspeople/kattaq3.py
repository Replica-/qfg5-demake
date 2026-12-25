"""Marrak's and Sarra's heads after QFG3's katta portrait (view 253, saved as katta_q3.png), in QFG5's colours. guide -> d_k<name>.png; paint [names] -> v_k<name>_*.png.
Coordinates: the portrait times 6 wide and 7.2 high."""
import sys; A=sys.argv[1:]; R='E:/development/qfg5-demake/'; W=R+'build/folk/'; sys.path[:0]=[R+'tools']; sys.argv=sys.argv[:1]
import numpy as np, scipy.ndimage as nd
from PIL import Image,ImageDraw,ImageFilter
G=(108,132,96); S=1.7
def mask(P,b=1.5,w=0):
    p=[((x-110)*S,y*S) for x,y in P]; m=Image.new('L',(832,1088)); d=ImageDraw.Draw(m); d.line(p,fill=255,width=round(w*S),joint='curve') if w else d.polygon(p,fill=255); return m.filter(ImageFilter.GaussianBlur(b))
fl=lambda m: np.asarray(m).astype(float)[...,None]/255
FUR={'marrak':((58,26,16),(200,124,66),(252,222,178)),'sarra':((40,22,16),(146,88,52),(238,192,142))}
if A[0]=='guide':
    s=np.asarray(Image.open(W+'katta_q3.png').convert('RGBA')).astype(float); r,g,b,al=[s[...,k] for k in range(4)]; y,x=np.mgrid[0:88,0:116]
    fur=(al>0)&(r>b+8)|((al>0)&(r+g+b<130)&(y<68)); lab,_=nd.label(fur); fur=nd.binary_fill_holes(lab==lab[50,45]); ix=nd.distance_transform_edt(~fur,return_distances=False,return_indices=True); c=s[...,:3][ix[0],ix[1]]
    up=lambda i: i.resize((696,634),Image.BICUBIC).crop((110,0,600,640)).resize((832,1088),Image.BICUBIC)
    head=np.asarray(up(Image.fromarray(c.astype('uint8'))).filter(ImageFilter.GaussianBlur(5))).astype(float); m=np.asarray(up(Image.fromarray((fur*255).astype('uint8'))).filter(ImageFilter.GaussianBlur(9))).astype(float)/255; m=np.clip((m-.5)*6+.5,0,1)[...,None]
    for n,ramp in FUR.items():
        l=head.mean(2)/255; f=np.stack([np.interp(nd.gaussian_filter(l,3),(.02,.41,.78),[c[k] for c in ramp]) for k in range(3)],2); near=fl(mask([(425,355),(500,355),(492,400),(470,425),(482,445),(400,470),(395,445),(445,425)],6)); dark=np.clip((.16-l)/.08,0,1)[...,None]*near; f=f*(1-dark)+np.array((26,18,16.))*dark
        im=Image.fromarray((f*.85+head*.15).clip(0,255).astype('uint8')); D=lambda P,c,b=1.5,w=0: im.paste(c,(0,0),mask(P,b,w))
        for u,v,k in ((352,284,1),(490,286,.72)):                      # amber eyes with a round pupil and a light
            D([(u-24*k,v+1),(u-10*k,v-12),(u+9*k,v-12),(u+23*k,v+3),(u+8*k,v+12),(u-12*k,v+11)],(206,160,70),1.5); D([(u-26*k,v),(u-10*k,v-13),(u+9*k,v-13),(u+25*k,v+3)],(28,18,14),1.5,5); D([(u-7*k,v-9),(u+7*k,v-9),(u+7*k,v+8),(u-7*k,v+8)],(24,16,14),2.5); D([(u-6*k,v-7),(u-1*k,v-7),(u-1*k,v-2),(u-6*k,v-2)],(250,244,226),1)
        o=np.zeros((1088,832,3))+G; o=o*(1-m)+np.asarray(im)*m; im=Image.fromarray(o.clip(0,255).astype('uint8'))
        if n=='sarra':                                                 # straight from the portrait she becomes a bear or a woman with cat's ears: Marrak's third take in brown
            v=np.asarray(Image.open(W+'v_kmarrak_c.png').convert('RGB')).astype(float); l=v.mean(2)/255; f=np.stack([np.interp(l,(.05,.40,.74),[c[k] for c in ramp]) for k in range(3)],2)
            e=np.maximum(fl(mask([(312,274),(352,266),(388,300),(340,304)],2)),fl(mask([(462,276),(510,272),(514,298),(470,304)],2))); f=f*(1-e)+v*e; g=nd.gaussian_filter((np.abs(v-G).sum(2)>45).astype(float),1.2)[...,None]
            im=Image.fromarray((f*g+np.array(G)*(1-g)).clip(0,255).astype('uint8')); D([(180,484),(240,512),(320,530),(410,530),(505,484),(560,600),(560,660),(110,660),(110,560)],tuple(int(v*.8) for v in ramp[1]),4)
        neck=[(170,430),(505,430),(520,660),(150,660)]; keep=im.copy(); D([(165,470),(500,470),(505,660),(160,660)],ramp[1] and tuple(int(v*.72) for v in ramp[1]),6); low=0*fl(mask([(0,0),(1,0),(1,1)])) if n=='sarra' else fl(mask([(100,520),(330,545),(500,500),(620,500),(620,660),(100,660)],10)); im=Image.fromarray((np.asarray(keep)*(1-low)+np.asarray(im)*low).astype('uint8'))
        if n=='marrak':
            D([(100,660),(100,560),(165,495),(205,500),(255,660)],(150,26,22)); D([(470,660),(505,490),(600,540),(610,660)],(170,30,24)); D([(180,490),(240,520),(320,542),(410,540),(500,492)],(38,26,22),1.5,9)
            for u,v,dx in ((200,502,-7),(248,524,-5),(298,538,-2),(348,544,0),(398,542,3),(444,526,6),(484,506,8)): D([(u-7,v),(u+7,v),(u+dx,v+42)],(240,232,210),1)
        else:
            hood=lambda P: im.paste((224,176,44),(0,0),mask(P)); L=[(182,196),(232,232),(250,320),(258,430),(250,560),(112,580),(118,430),(150,270)]; Rr=[(524,196),(562,290),(592,430),(600,570),(495,560),(500,470),(520,400),(518,300),(512,230)]; T=[(262,128),(300,100),(420,98),(452,124),(500,150),(526,196),(500,176),(420,158),(320,164),(240,226),(206,214)]
            D([(230,590),(260,520),(340,560),(420,560),(505,500),(600,560),(600,660),(110,660),(112,570)],(92,40,122))
            for P in (L,Rr,T): hood(P)
            stripes=[([(120+i*0,250+i*46),(262,232+i*46)],L) for i in range(8)]+[([(515,250+i*46),(610,262+i*46)],Rr) for i in range(8)]+[([(290,96),(270,190)],T),([(345,92),(335,170)],T),([(395,92),(395,168)],T),([(440,104),(452,176)],T)]
            for P,H in stripes: im.paste((44,72,48),(0,0),Image.fromarray(np.minimum(np.asarray(mask(P,1.5,15)),np.asarray(mask(H)))))
            D([(222,236),(268,190),(330,166),(420,160),(495,176),(530,214)],(232,190,80),1.5,10); D([(424,140),(438,162),(424,186),(410,162)],(240,240,240),1); D([(424,150),(432,162),(424,175),(416,162)],(150,70,170),1)
            D([(262,522),(340,560),(420,558),(503,500)],(218,170,50),1.5,16); D([(392,552),(410,552),(414,574),(401,590),(388,574)],(60,170,190),1)
        im.save(W+f'd_k{n}.png')
else:
    import people as P; run=P.painter()
    T={'marrak':'proud katta man, humanoid feline race, tawny orange golden short fur without stripes, stern calm human expression, human amber eyes under a heavy brow, long straight nose with black tip, thick strong neck, short pointed ears, necklace of white claws, open red waistcoat, seen three quarters from the right',
       'sarra':'noble grown katta woman, humanoid feline race, feline muzzle, brown short fur all over her face without stripes, calm wise expression, amber eyes, long straight nose with black tip, pointed ears, egyptian striped headdress of yellow and dark green cloth falling to the shoulders, golden circlet with a jewel, golden collar, purple dress, seen three quarters from the right'}
    for n in A[1:] or T:
        run(np.asarray(Image.open(W+f'd_k{n}.png').convert('RGB')),'gouache painting, 1990s Sierra adventure game VGA portrait, '+T[n]+', warm side light, plain olive green background, simple soft shading, visible brush strokes, painterly',('human skin, human nose, lips, eyebrows, makeup, ' if n=='sarra' else '')+'house cat, kitten, pet, realistic cat, tabby, whiskers, dog, bear, photo, cartoon, comic, anime, line art, outlines, 3d render, plastic, blurry, text, watermark, frame, border',{'a':(6,.36),'b':(1,.42),'c':(3,.46)} if n=='sarra' else {'a':(6,.42),'b':(1,.48),'c':(3,.54)},.4,24,.5,W+f'v_k{n}_%s.png')
