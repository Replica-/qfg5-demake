"""More variations: light to medium repaints whose heads are then painted again, larger, after the hero's portrait."""
import sys,os,traceback; R='E:/development/qfg5-demake/build/hero/'; sys.path[:0]=['E:/development/qfg5-demake/build/hero']
F='C:/development/fooocus/Fooocus_win64_2-5-0/Fooocus'; ONLY=sys.argv[1:]; sys.argv=sys.argv[:1]; sys.path.insert(0,F); os.chdir(F)
import json, numpy as np
from PIL import Image,ImageFilter,ImageDraw
from modules import config
config.update_files()
from modules.patch import PatchSettings,patch_settings,patch_all
patch_all()
import modules.default_pipeline as P, modules.core as core
import extras.ip_adapter as ip, extras.preprocessors as pre
patch_settings[os.getpid()]=PatchSettings(sharpness=2.0,adaptive_cfg=7.0)
M=F+'/models/controlnet/'; CN=M+'control-lora-canny-rank128.safetensors'; IP=M+'ip-adapter-plus_sdxl_vit-h.bin'
P.refresh_controlnets([CN]); ip.load_ip_adapter(F+'/models/clip_vision/clip_vision_vit_h.safetensors',M+'fooocus_ip_negative.safetensors',IP)
enc=lambda t:P.clip_encode(texts=[t],pool_top_k=1)
W="blond hero man, short straight golden hair swept to the side, square jaw, calm face, blue eyes, clean shaven, brown leather vest over white shirt with loose sleeves, black belt with gold buckle, olive green trousers, black boots, "
ST={'room':"gouache painting, 1990s adventure game character sheet, full body, several poses of the same "+W+"plain grey background, soft blended shading, soft edges, visible brush strokes, painterly",
    'fight':"gouache painting, 1990s adventure game character sheet, seen from behind, poses of the same "+W+"glowing light blue sword and wooden shield, plain grey background, soft blended shading, soft edges, visible brush strokes, painterly",
    'head':"gouache painting, 1990s adventure game portrait, heads of the same "+W.split(', brown')[0]+", open white collar, plain grey background, soft blended shading, soft edges, visible brush strokes, painterly"}
NEGB=NEG=enc("blurry, pixelated, pixel art, mosaic, photo, 3d render, text, watermark, scenery, extra limbs, deformed face, beard, long hair, curly hair, smile, frame, border, jeans, pockets")
base=P.final_unet
def run(img,pos,d,seed,edge=0,face=0):
    h,w=img.shape[:2]; p,n=pos,NEG
    if edge: p,n=core.apply_controlnet(p,n,P.loaded_ControlNets[CN],core.numpy_to_pytorch(pre.canny_pyramid(img,64,128)[...,None].repeat(3,2)),edge,0,.6)
    P.final_unet=ip.patch_model(base,[(REF[n],.9,w) for n,w in face]) if face else base
    lat=core.encode_vae(vae=P.final_vae,pixels=core.numpy_to_pytorch(img))
    o=P.process_diffusion(positive_cond=p,negative_cond=n,steps=30,switch=30,width=w,height=h,image_seed=seed,callback=None,sampler_name='dpmpp_2m_sde_gpu',scheduler_name='karras',latent=lat,denoise=d,tiled=False,cfg_scale=5.0,disable_preview=True)[0]
    P.final_unet=base; return o
REF={n:ip.preprocess(np.asarray(Image.open(R+f'ref_{n}.png').convert('RGB')),ip_adapter_path=IP) for n in('q3s','q3b','q1','q2','user')}
def lock(o,src,k,r=14):
    b=lambda x:np.asarray(Image.fromarray(x).filter(ImageFilter.GaussianBlur(r))).astype(float)
    return (o+(b(src)-b(o))*k).clip(0,255).astype('uint8')
HEADS=json.load(open(R+'heads.json'))

NEG=enc("smooth, airbrushed, blurry, afro, tight curls, photo, 3d render, text, watermark, extra limbs, deformed face, beard, sleek combed hair, slicked back hair, straight hair, long hair, shoulder length hair, angry, frame, border")
H=enc("gouache painting, 1990s Sierra adventure game VGA portrait, heads of the same young blond hero man, thick shaggy tousled golden hair, full and layered, fringe swept across the forehead, wavy locks covering the ears and the nape of the neck, strong jaw, calm determined face, clean shaven, tanned skin, open white collar, warm side light, strong shadows, plain grey background, crisp edges, visible brush strokes, painterly")


O='E:/development/qfg5-demake/build/klein/hero/'; K=['3-0-2-6','3-0-0-2','3-0-3-2']; NEGH=NEG
NEG=enc('black outline, ink lines, line art, comic, cartoon, blurry, pixelated, pixel art, mosaic, photo, 3d render, text, watermark, scenery, extra limbs, deformed face, angry, beard, long hair, frame, border, jeans, pockets, buttons, seams, lapels, shiny, shadow on the ground')

C="gouache painting, 1990s adventure game character sheet, full body, three walking poses VIEWWORDS of the same "+W.replace("brown leather vest over white shirt with loose sleeves","plain one piece reddish brown leather jerkin, lighter broad breast plate over the chest, dark red brown band under the chest and dark sides, round open white collar, white loose sleeves")+"plain olive green background, soft blended shading, soft edges, visible brush strokes, painterly"


Wk='E:/development/qfg5-demake/build/klein/walk/'

J=[]
for k,what in ((1,'running'),):
    for d,view in ((2,'seen from the front'),(4,'seen from the front at an angle'),(0,'in side view'),(3,'seen from behind, no face,'),(6,'seen from behind at an angle, no face,')):
        L='3-%d-%d'%(k,d); J+=[([(L,0),(L,1),(L,2)],what,view),([(L,3),(L,4),(L,1)],what,view)]
J+=[([('3-5-2',0),('3-5-4',0),('3-5-0',0)],'standing','seen from the front and from the side'),([('3-5-3',0),('3-5-6',0),('3-5-3',0)],'standing','seen from behind, no face,')]
for g3,what,view in J:
    if all(os.path.exists(Wk+'%s/body%d.png'%x) for x in g3): continue
    bh='behind' in view
    ct=enc(C.replace('walking poses VIEWWORDS',what+' poses '+view).replace(', calm face, blue eyes, clean shaven','' if bh else ', calm face, blue eyes, clean shaven').replace('round open white collar, ','white collar, ' if bh else 'round open white collar, ').replace('black belt with gold buckle','plain black belt' if bh else 'black belt with gold buckle'))
    sh=lambda p:np.concatenate([np.asarray(Image.open(Wk+'%s/%s%d.png'%(L,p,n)).convert('RGB'))[:,96:608] for L,n in g3],1)
    b=lock(run(sh('guide'),ct,.45,6,edge=.5),sh('flat'),.8,9)
    for c,(L,n) in enumerate(g3):
        f=Wk+'%s/body%d.png'%(L,n)
        if os.path.exists(f): continue
        o=Image.new('RGB',(704,b.shape[0]),(108,132,96)); o.paste(Image.fromarray(b[:,c*512:c*512+512].copy()),(96,0)); o.save(f)
    print('SHEET',g3,flush=True)
print('READY',flush=True)
