"""Paints over f_<name>.png (feet.py) and takes the part shown by m_<name>.png. again.py [name ..] with Fooocus's Python; page with 'page'"""
import sys; A=sys.argv[1:]; R='D:/development/qfg5-demake/'; W=R+'build/folk/'; sys.path[:0]=[R+'tools']
import numpy as np
from PIL import Image,ImageFilter,ImageDraw
T={'gort':(1,"big hulking gentle giant with pale sage green skin, square flat topped head with short cropped black hair, heavy brow, small sad eyes, long upper lip, heavy jaw, closed mouth, broad sloping shoulders, long arms hanging down, large hands, bare forearms, sleeveless dark green vest open over a brown short sleeved linen shirt, ragged black knee length breeches, bare calves, big brown leather shoes"),
'ann':(1,"short sturdy cheerful young gnome woman standing seen from the front, brown curly hair, pointed ears, small pointed red cap, round friendly face, modest white blouse with puffed sleeves closed at the neck, black belt, knee length dark green skirt with a white apron, bare calves, red leather shoes"),
'town':(1,"lean greek townsman, weathered tanned face, brown hair, brown moustache, open dark green waistcoat over a loose khaki linen shirt with long sleeves, dark maroon knee breeches, bare calves, black strapped leather sandals"),
'kokeeno':(0,"greek city guard standing in profile facing left, both feet flat on the ground pointing left, bronze corinthian helmet, dark shield with a golden rim and a white sitting greyhound painted on it, red pleated kilt, bare thighs, brown leather greaves on both shins, leather sandals on both feet, spear"),
'guard':(0,"stout palace guard seen from the front, muscular folded arms, big round bare belly, open teal waistcoat, teal cloth sash hanging below the belly, a large curved steel scimitar standing point down before him, baggy cream white pantaloons, teal leather slippers"),
'ferrari':(0,"stout man in a green coat and ochre breeches, two dark green leather shoes, each under its own leg"),
'julanar':(0,"calm woman sitting, dark green dress with golden embroidery over a white linen blouse with white sleeves, hands in her lap, brown leather slippers under the hem")}
N=[a for a in A if a in T] or list(T)
if 'page' not in A:
    import people as PP; run=PP.painter()
    for n in N:
        full,l=T[n]; im=Image.open(W+f'f_{n}.png').convert('RGB')
        if full: im=im.filter(ImageFilter.MedianFilter(5)).filter(ImageFilter.GaussianBlur(2.5))
        run(np.asarray(im),'gouache painting, 1990s Sierra adventure game character, realistic full body figure of a '+l+', realistic human proportions, muted natural colours, soft warm side light with soft shadows, modelled forms, simple soft shading, plain olive green background, visible brush strokes, painterly',
            'cartoon, comic, caricature, anime, vector art, flat colours, line art, black outlines, ink, exaggerated, doll, toy, 3d render, plastic, photo, blurry, pixelated, text, watermark, signature, '+('coat, long sleeves, collar, tie, long trousers, boots, stockings, human skin, teeth, fangs, zombie, neon green, ' if n=='gort' else '')+'scenery, ground, shadow on the ground, extra legs, extra feet, extra limbs, deformed hands, frame, border, several people',{'g':(6,.5),'h':(5,.5),'i':(1,.5)} if n=='gort' else {'g':(6,.5),'h':(5,.5)} if full else {'g':(6,.4),'h':(5,.4)},.32,24,.45,W+f'r_{n}_%s.png')
        m=np.asarray(Image.open(W+f'm_{n}.png')).astype(float)[...,None]/255; o=np.asarray(Image.open(W+f'f_{n}.png').convert('RGB')).astype(float)
        for w in ('ghi' if n=='gort' else 'gh'): q=np.asarray(Image.open(W+f'r_{n}_{w}.png').convert('RGB')).astype(float); Image.fromarray((o*(1-m)+q*m).clip(0,255).astype('uint8')).save(W+f'c_{n}_{w}.png')
o=Image.new('RGB',(len(N)*270,2*355))
for j,n in enumerate(N):
    for i,w in enumerate('gh'): o.paste(Image.open(W+f'c_{n}_{w}.png').resize((268,350),1),(j*270,i*355))
o.save(W+'again_page.png'); print('page')
