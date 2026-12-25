"""Arestes and the townsman on the hero's own painted standing frames (the user's idea). guide -> d_<n>.png; paint with Fooocus's Python -> v_<n>_<take>.png"""
import sys; A=sys.argv[1:]; R='D:/development/qfg5-demake/'; W=R+'build/folk/'; sys.path[:0]=[R+'tools',R+'build/folk']; sys.argv=sys.argv[:1]
import numpy as np
from PIL import Image
G=(108,132,96)
T={'marrak':('3-5-2-0',"proud orange tabby cat man, ginger striped tabby cat head, bare muscular arms covered in short ginger striped fur hanging at his sides, dark leather wristbands, open sleeveless red waistcoat over a cream furry chest, necklace of small white bones, wide yellow silk sash, baggy purple silk trousers, bare ginger cat feet"),
'arestes':('3-5-4-0',"lean gloomy man, long straight dark brown hair falling to his shoulders, long drooping dark moustache, clean chin, tired stern face, dark reddish brown long sleeved wool tunic laced at the chest, black leather belt with a square brass buckle, plain rust brown wool trousers falling straight over black leather shoes, arms hanging at his sides"),
'gort':('3-5-4-0',"huge broad shouldered hulking man with sage green skin, frankenstein's monster, flat topped short black hair, heavy brow, open dark green wool waistcoat over a coarse brown linen shirt with sleeves rolled above the elbow, strong bare green forearms and big green hands hanging at his sides, ragged charcoal knee breeches with creases, bare green calves, big worn brown leather shoes"),
'town':('3-5-0-0',"weathered greek townsman in profile, long dark brown hair to the shoulders, short dark beard, dark green linen shirt, dark olive waistcoat, dark maroon wool knee breeches, bare calves, black strapped leather sandals, both arms hanging at his sides")}
N=[a for a in A[1:] if a in T] or list(T)
if A[0]=='guide':
    import scipy.ndimage as nd
    exec(open(W+'mend2.py',encoding='utf-8').read().split("p=Pic('gort'")[0])
    for n in N:
        h=Image.open(R+f'art/hero/{T[n][0]}.png').convert('RGBA'); h=h.crop(h.getbbox()); k=1000/h.height; h=h.convert('RGBa').resize((round(h.width*k*(1.36 if n=='gort' else 1)),1000),Image.LANCZOS).convert('RGBA')
        q=Image.new('RGB',(832,1088),G); x0=416-h.width//2; q.paste(h,(x0,44),h); al=Image.new('L',q.size); al.paste(h.getchannel('A'),(x0,44)); al=np.asarray(al)/255.; a=np.asarray(q).astype(float); a0=a.copy()
        r,g,b=(a0[...,i] for i in range(3)); y=(np.arange(1088)[:,None]-44)/1000*np.ones(r.shape); on=al>.5; mx,mn=a0.max(2),a0.min(2)
        hair=on&(y<.17)&(r>90)&(g>r*.62)&(b<g*.6)&(g>80)
        white=on&(y>.09)&(y<.62)&(mn>95)&(mx-mn<48); blue=on&(y>.46)&(y<.8)&(b>r+3); boot=on&(y>.76)&(mx<100)&~blue; belt=on&(y>.33)&(y<.5)&(mx<62)
        vest=on&(y>.13)&(y<.62)&~white&~belt&(r>g*1.18)&(r<196)&(g<128)&(b>g*.68)&~((y>.46)&(g>105))
        x=(np.arange(832)-x0)/h.width*np.ones(r.shape); buckle=(b<g*.58)&(g>70)&(r>105)&(y>.3)&(y<.45); hand=(y>.455)&(r>135)&(r>g*1.15)&((x<.33)|(x>.72) if n in('arestes','gort') else (x>.35)&(x<.9) if n=='town' else (x<.24)|(x>.76))
        blue=blue&(y>.5); white=white&(y<.52)
        vest=on&(y>.158)&(y<.53)&~white&~blue&~nd.binary_dilation(buckle,iterations=2)&~belt&~hand
        rest=on&(y>=.53)&(y<.79)&~hand&~boot; blue=blue|rest
        def dye(m,c,li=1.):
            global a; m=nd.gaussian_filter(nd.binary_closing(m,iterations=2).astype(float),1.6)[...,None]*al[...,None]; l=a0.mean(2,keepdims=True); med=np.median(l[m[...,0]>.7]); a=a*(1-m)+m*np.clip(np.array(c,float)*(1+(np.minimum(l/med,1.5)-1)*li),0,255)
        dark=(74,48,30)
        dye(hair,dark,.9)
        if n=='arestes': dye(white,(98,46,30),1.3); dye(vest,(98,46,30),.9); dye(blue,(134,64,32)); dye(boot&(y<.93),(122,58,30),.45)
        elif n=='marrak':
            sash=on&(y>.355)&(y<.455)&(x>.2)&(x<.8)&~white; dye(white,(206,140,78),1.2); dye(vest,(168,28,30),.9); dye(on&(y>.12)&(y<.3)&(abs(x-.5)<.13),(232,204,164),.6); dye(sash,(206,164,42),.35); dye(blue,(86,52,142)); dye(boot&(y<.945),(86,52,142),.3); dye(on&(y>=.945),(206,140,78),.5)
        elif n=='gort':
            GS=(142,160,98); skin=on&(y>.13)&(r>135)&(r>g*1.12)&~white&~buckle; arm=((x<.3)|(x>.86))&(y>.45)&(y<.6)
            dye(vest|belt|buckle,(38,54,38),.8); dye(on&(y>.12)&(y<.485)&(abs(x-.6)<.1),(122,74,36),.5); dye(white&(y<.33),(122,74,36),1.2); dye(on&(y>=.33)&(y<.6)&(white|hand|arm),GS,.75); dye(on&(y>.485)&(y<.76)&~hand&~arm&~white,(48,46,52),.9); dye(on&(y>=.755)&(y<.925),GS,.12); dye(on&(y>=.925),(98,60,34),.5)
        else: dye(white,(62,88,54),1.3); dye(vest,(46,56,36),.9); dye(blue,(104,42,44)); dye(boot&(y<.945),(188,126,86),.3)
        p=Pic.__new__(Pic); p.im=Image.fromarray(a.clip(0,255).astype('uint8')); p.f=lambda P:[((x0+x*h.width)*Z,(44+y*1000)*Z) for x,y in P]; p.k=Z; p.n=n
        if n=='marrak':
            for sx in (.09,.91):
                for i in range(7): yy=.19+i*.034; p.line([(sx-.07,yy),(sx,yy+.008),(sx+.07,yy)],(120,66,34),9,2)
                p.line([(sx-.08,.43),(sx+.08,.43)],(48,40,44),30,1.5)
            for i in range(-3,4): p.line([(.5+i*.035,.155+.012*(3-abs(i))),(.5+i*.04,.178+.012*(3-abs(i)))],(240,236,220),6,1)
            c=Image.open(W+'c_marrak_d.png').convert('RGB'); ca=np.asarray(c).astype(float); m=nd.binary_fill_holes(nd.binary_opening(np.abs(ca-np.array(G)).max(2)>30,iterations=2)); ys=np.where(m.any(1))[0]; e=int(ys[0]+.215*np.ptp(ys)); m[e:]=0; xs=np.where(m.any(0))[0]
            hd=np.dstack([ca,nd.gaussian_filter(m.astype(float),1.5)*255*np.clip((e-np.arange(1088))/16,0,1)[:,None]]).astype('uint8'); hd=Image.fromarray(hd,'RGBA').crop((xs[0]-4,ys[0]-4,xs[-1]+4,e)); k=.215*1000/hd.height; hd=hd.resize((round(hd.width*k),round(hd.height*k)),Image.LANCZOS)
            aa=np.asarray(p.im).copy(); aa[:44+148]=G; p.im=Image.fromarray(aa); p.im.paste(hd,(416-hd.width//2,30),hd)
        elif n=='gort':
            p.poly([(.22,.74),(.83,.74),(.82,.775),(.77,.762),(.7,.785),(.58,.764),(.46,.787),(.34,.765),(.22,.78)],(48,46,52),1.2); p.line([(.55,.78),(.55,.93)],(84,98,54),8,3)
            c=np.asarray(Image.open(W+'c_gort_brute.png').convert('RGB')).astype(float); m=nd.binary_fill_holes(nd.binary_opening(np.abs(c-np.array(G)).max(2)>26,iterations=2)); yy,xx=np.mgrid[0:1088,0:832]
            m=m&(yy<300)&(xx>330)&(xx<560)&(yy<262+np.clip((60-abs(xx-440))*.6,-200,40)); xs=np.where(m[:200].any(0))[0]; hd=Image.fromarray(np.dstack([c,nd.gaussian_filter(m.astype(float),2)*255]).astype('uint8'),'RGBA').crop((xs[0]-6,20,xs[-1]+6,304)); k=.86; hd=hd.resize((round(hd.width*k),round(hd.height*k)),Image.LANCZOS)
            aa=np.asarray(p.im).copy(); aa[:44+122]=G; p.im=Image.fromarray(aa); p.poly([(.4,.12),(.72,.12),(.68,.18),(.6,.215),(.46,.18)],(128,146,90),2,.2); p.im.paste(hd,(430-hd.width//2,8),hd)
        elif n=='arestes':
            p.poly([(.30,.06),(.38,.08),(.40,.12),(.36,.165),(.25,.17),(.26,.1)],dark,2,.1)
            p.line([(.52,.117),(.61,.112),(.70,.117)],(48,30,20),9,1.5); p.line([(.525,.117),(.515,.142)],(48,30,20),8,1.5); p.line([(.695,.117),(.70,.14)],(48,30,20),7,1.5)
            for i in range(4): p.line([(.58,.18+i*.024),(.66,.195+i*.024)],(40,20,14),3); p.line([(.66,.18+i*.024),(.58,.195+i*.024)],(40,20,14),3)
        else:
            p.poly([(.2,.05),(.44,.06),(.46,.11),(.42,.165),(.2,.165),(.17,.1)],dark,2,.1); p.poly([(.60,.118),(.86,.112),(.84,.135),(.62,.14)],(66,42,28),2.5)
            for y0 in (.84,.875,.91): p.line([(.2,y0),(.7,y0+.012)],(40,28,22),7)
        (p.im if n=='gort' else p.im.transpose(Image.FLIP_LEFT_RIGHT)).save(W+f'd_{n}.png')
else:
    import people as P; run=P.painter()
    for n in N:
        run(np.asarray(Image.open(W+f'd_{n}.png').convert('RGB')),'gouache painting, 1990s Sierra adventure game VGA character art, realistic full body figure of a '+T[n][1]+', realistic anatomy, warm side light, soft deep shadows in the folds, plain olive green background, crisp edges, visible brush strokes, painterly',
            ('teeth, fangs, zombie, ' if n=='gort' else '')+'blond, cartoon, comic, caricature, anime, vector art, flat colours, cel shading, line art, outlines, toy, 3d render, plastic, boots, hands behind back, blurry, pixelated, text, watermark, signature, scenery, ground shadow, extra limbs, frame, border',
            {'p':(6,.46),'q':(1,.54)},.4,24,.5,W+f'v_{n}_%s.png'); print('painted',n,flush=True)
