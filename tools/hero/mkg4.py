t=open('build/hero/paintg3.py',encoding='utf-8').read(); i=t.index("NEG=NB[0]\nfor nm in")
t=t[:i]+'''NEG=enc("dog, puppy, animal, fur, paws, collar, pouch, blurry, pixelated, pixel art, mosaic, photo, 3d render, text, watermark, scenery, extra limbs, deformed face, beard, long hair, frame, border, jeans, pockets")
T=enc("gouache painting, 1990s adventure game character sheet, full body, the same fallen blond hero man lying face down on the ground, unconscious, human head with short golden hair, his face resting sideways on the floor, arms stretched forward, brown leather vest over white shirt with loose sleeves, black belt, blue grey trousers, black boots, plain olive green background, crisp clean edges, visible brush strokes, painterly")
a=np.asarray(Image.open(f'{S}n_rest_4_soft.png').convert('RGB'))
for seed,d,e in ((11,.42,.5),(21,.48,.4),(31,.42,.5),(41,.36,.6)):
    Image.fromarray(lock(run(a,T,d,seed,edge=e),a,.6)).save(f'{S}alt/n_rest_4_{seed}.png'); print(seed,flush=True)
'''
open('build/hero/paintg4.py','w',encoding='utf-8').write(t)
