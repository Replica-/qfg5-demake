"""Bodies with light and shadow like the hero's: relief from the colour regions, then painted large and strongly. guide|paint [names] -> d_<name>.png, v_<name>_<take>.png"""
import sys; A=sys.argv[1:] if __name__=="__main__" else ["none"]; R='D:/development/qfg5-demake/'; W=R+'build/folk/'; sys.path[:0]=[R+'tools',R+'build/folk']
import numpy as np
from PIL import Image
G=np.array([108,132,96.])
T={'marrakt':('0',"proud orange tabby cat man fruit seller turned slightly to the right, ginger tabby cat head, standing with legs apart, strong bare arms covered in striped ginger fur, dark leather wristbands and arm bands, open sleeveless red waistcoat over a cream furry chest, necklace of white claws, wide yellow silk sash, baggy purple silk trousers with deep folds, bare ginger cat feet, a bunch of yellow bananas in one hand"),
'sarrat':('0',"brown cat woman musician sitting on a big old tree stump with roots, one leg drawn up on the stump and one hanging down, playing wooden pan pipes held to her mouth with both furry hands, brown lynx cat head, yellow and green striped headdress, purple bodice with gold trim, puffed teal sleeves, baggy teal silk trousers with folds, bare cat feet, rough bark"),
'guardturn':('0',"very fat palace guard turned slightly to the right, shaved bald head under a short teal fez, brown skin, broad fierce face, thin black moustache, small pointed black goatee, golden earring, thick bare muscular arms, both hands on the hilt of a big curved scimitar standing point down before him, huge round bare belly, open sleeveless teal waistcoat, teal silk sash with folds below the belly, wide baggy cream silk pantaloons with many deep folds, teal leather slippers"),
'guardside':('0',"very fat palace guard in full profile facing right, shaved bald head under a short teal fez, brown skin, broad fierce face, thin black moustache, small pointed black goatee, golden earring, bare muscular arm stretched forward holding the hilt of a big curved scimitar standing point down before him, huge round bare belly, sleeveless teal waistcoat on his back, teal silk sash with folds, wide baggy cream silk pantaloons with many deep folds, pointed teal slippers"),
'bankerf':('0',"upper half of an old bald man facing the viewer, grey hair only above his ears, wrinkled stern face, thin lips, heavy dark green velvet robe with wide sleeves and a purple silk shawl collar crossed on the chest, dark purple tunic, hands folded in front"),
'facsl':('0',"upper half of an old scholar turned to the left, three quarter view, long white beard, bushy white eyebrows, cream turban cap with a dark band, wrinkled tanned face, dark grey tunic under a light grey linen robe with many creases, one arm resting before him"),
'guard':('m',"very fat bare chested palace guard, heavy round belly with a navel, thick folded arms with muscles, open teal waistcoat, teal silk sash with folds, both hands on the hilt of a big curved scimitar, wide baggy cream silk pantaloons with many deep folds gathered at the ankles, teal leather slippers"),
'gort':('m',"huge hulking man with sage green skin, open dark green wool waistcoat over a coarse brown linen shirt with rolled sleeves and many creases, strong green forearms with veins and big knuckled hands, ragged charcoal knee breeches with creases and torn hems, bare green calves, worn heavy brown leather shoes"),
'ann':('g',"short sturdy barmaid, white linen blouse with gathered puffed sleeves and many creases, black leather belt, dark green pleated skirt with deep folds, white linen apron with creases, sturdy bare calves with knees, red leather shoes"),
'kokeeno':('h',"greek hoplite guard in profile facing left, bronze corinthian helmet, grey metal cuirass with leather straps, strong bare arm, dark shield with a golden rim and a white hound, red pleated wool kilt with deep folds, muscular thighs with knees, embossed bronze greaves, leather sandals, wooden spear"),
'julanar':('g',"woman sitting, dark green velvet dress with golden embroidery and deep folds over the knees, white linen sleeves with many creases, hands in her lap, brown leather slippers"),
'town':('m',"lean greek townsman standing with both arms hanging straight down at his sides, relaxed hands beside his thighs, dark green linen shirt with many creases, black waistcoat, dark maroon wool knee breeches with deep folds, bare muscular calves, leather sandals"),
'banker':('m',"upper half of an old bald man, heavy dark green velvet robe with deep folds, purple silk lining and collar, dark purple silk tunic with creases, one hand at his belt"),
'sibyl':('m',"tall veiled prophetess, ochre linen hood with folds, dark empty face, wide ochre sleeves with creases, long teal silk robe with many deep vertical folds, darker in the folds")}
N=[a for a in A[1:] if a in T] or list(T)
if A[0]=='guide':
    import scipy.ndimage as nd
    for n in N:
        a=np.asarray(Image.open(W+f'c_{n}_{T[n][0]}.png').convert('RGB')).astype(float); on=np.abs(nd.gaussian_filter(a,(1,1,0))-G).max(2)>22; on=nd.binary_opening(on,iterations=2)
        s=nd.median_filter(a[::2,::2],size=(7,7,1)).repeat(2,0).repeat(2,1); e=np.sqrt(sum(nd.gaussian_gradient_magnitude(s[...,c],2)**2 for c in range(3)))
        reg=on&(e<9); d=np.minimum(nd.distance_transform_edt(reg),46.); h=np.sqrt(np.maximum(0,46**2-(46-d)**2)); h=nd.gaussian_filter(h,5); gy,gx=np.gradient(h)
        lit=np.clip(1-(.42*gx+.30*gy)*-.55-.16*(1-d/46),.5,1.35)            # light from the upper left, dark towards the edges
        rng=np.random.default_rng(3); f=nd.gaussian_filter(rng.normal(size=on.shape),(48,7)); f/=f.std(); lit*=1+.07*f*(d>5)
        lit=nd.gaussian_filter(np.where(on,lit,1),2)[...,None]; Image.fromarray((np.where(on[...,None],a*lit,a)).clip(0,255).astype('uint8')).save(W+f'd_{n}.png')
elif A[0]=="paint":
    import people as P; run=P.painter()
    for n in N:
        run(np.asarray(Image.open(W+f'd_{n}.png').convert('RGB')),'gouache painting, 1990s Sierra adventure game VGA character art, realistic full body figure, '+T[n][1]+', realistic anatomy, dramatic warm side light from the left, strong deep shadows, rich cloth texture, plain olive green background, crisp edges, visible brush strokes, painterly',
            'cartoon, comic, caricature, anime, disney, pixar, vector art, flat colours, flat shading, cel shading, line art, outlines, doll, toy, clip art, 3d render, plastic, blurry, pixelated, text, watermark, signature, scenery, ground shadow, extra limbs, extra fingers, frame, border',
            {'p':(6,.52),'q':(6,.64)} if n not in('marrakt','sarrat','guardturn','guardside','bankerf','facsl') else {'p':(6,.56),'q':(1,.6),'r':(3,.6)},.4,24,.45,W+f'v_{n}_%s.png'); print('painted',n,flush=True)
