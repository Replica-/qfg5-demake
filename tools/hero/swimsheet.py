from PIL import Image; import numpy as np
o=Image.new('RGB',(1344,1536))
for p in (0,1):
    a=np.asarray(Image.open(f'build/hero3d/swim{p}.png')).astype(float); c=a[...,:3]; r,g,b=c[...,0],c[...,1],c[...,2]; t=((b>r*1.15)&(g>r*1.12))[...,None]; l=c.mean(2,keepdims=True); c=np.where(t,l*np.array([.80,.98,1.08])*.92,c)
    al=a[...,3:]/255; s=Image.fromarray((c*al+np.array([112,122,134])*(1-al)).clip(0,255).astype('uint8')); s.save(f'build/hero/sheets/swim{p}.png'); o.paste(s,(0,768*p))
o.save('build/hero/look.png')
s=open('build/hero/paintall.py',encoding='utf-8').read(); i=s.index("import time; T=time.time()")
open('build/hero/paintswim.py','w',encoding='utf-8').write(s[:i]+'''
SW=enc("gouache painting, 1990s adventure game sprite sheet, the same blond hero man swimming breaststroke, side view, body lying level, golden blond hair, brown leather vest over white shirt with loose sleeves, black belt, blue grey trousers, tall black boots, plain grey background, crisp clean edges, visible brush strokes, painterly")
for d in (.42,.52):
    for p in (0,1):
        a=np.asarray(Image.open(f'{R}sheets/swim{p}.png').convert('RGB')); Image.fromarray(lock(run(a,SW,d,6,edge=.5),a,.6,10)).save(f'{R}raw/swim{p}_{int(d*100)}.png')
''')
