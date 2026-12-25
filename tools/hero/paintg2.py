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
W="blond hero man, short straight golden hair swept to the side, square jaw, stern brow, blue eyes, clean shaven, brown leather vest over white shirt with loose sleeves, black belt with gold buckle, blue grey trousers, black boots, "
ST={'room':"gouache painting, 1990s adventure game character sheet, full body, several poses of the same "+W+"plain grey background, crisp clean edges, visible brush strokes, painterly",
    'fight':"gouache painting, 1990s adventure game character sheet, seen from behind, poses of the same "+W+"glowing light blue sword and wooden shield, plain grey background, crisp clean edges, visible brush strokes, painterly",
    'head':"gouache painting, 1990s adventure game portrait, heads of the same "+W.split(', brown')[0]+", open white collar, plain grey background, crisp clean edges, visible brush strokes, painterly"}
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

S=R+'g/'; import time; t0=time.time(); NEGH=NEG
HB=enc("gouache painting, 1990s Sierra adventure game VGA portrait, heads of the same young blond hero man seen from behind, only the back of the head, thick shaggy tousled golden hair, full and layered, wavy locks covering the ears and the nape of the neck, open white collar, plain grey background, crisp edges, visible brush strokes, painterly")
HA=enc("gouache painting, 1990s Sierra adventure game VGA art, blond hero man seen from behind over his shoulder, face turned away from the viewer, lost profile, only his cheek and jaw visible, thick shaggy tousled golden hair, wavy layered locks, ear covered, open white collar, brown leather vest, plain grey background, crisp edges, visible brush strokes, painterly")
NA=enc("eyes, nose, mouth, looking at viewer, front view, portrait, helmet, hat, blurry, pixelated, photo, 3d render, text, watermark, deformed, beard, long hair, straight smooth hair, bald, frame, border")
for nm,kind,ks in json.load(open(R+'planfix.json'))['heads']:
    a=np.asarray(Image.open(f'{R}sheets/{nm}.png').convert('RGB'))
    for seed in (6,11): Image.fromarray(lock(run(a,HB if kind=='back' else H,.46,seed,edge=.3,face=[('q3s',.5)]),a,.6,24)).save(f'{S}{nm}{"" if seed==6 else "_11"}.png'); print(nm,seed,round(time.time()-t0),flush=True)
r,f=ST['room'].replace('plain grey','plain olive green'),ST['fight'].replace('plain grey','plain olive green').replace('black boots, ','')
TT={'walk':r,'rest':r.replace('several poses','several action poses'),'pose':r,'g4':r.replace('several poses','fencing poses with steel sword and steel shield'),'sword':f,'bare':f.replace('glowing light blue sword and wooden shield','holding a short glowing light blue dagger')}
for v in TT.values(): assert 'olive green' in v
TT={k:enc(v) for k,v in TT.items()}; NB={0:NEGB,1:enc("boots, shoes, feet, knees, blurry, pixelated, pixel art, mosaic, photo, 3d render, text, watermark, scenery, extra limbs, deformed face, beard, long hair, frame, border, jeans, pockets")}
NEGC=enc("boots, shoes, feet, knees, chest pockets, collar, straps, lettering, extra arm, blurry, pixelated, pixel art, mosaic, photo, 3d render, text, watermark, scenery, extra limbs, deformed face, beard, long hair, frame, border, jeans")
for nm in ['n_sword_3', 'n_sword_7', 'n_bare_2', 'n_bare_3', 'n_bare_7']:
    a=np.asarray(Image.open(f'{S}{nm}_soft.png').convert('RGB')); NEG=NEGC
    for d,e,seed in ((.42,.5,11),(.36,.6,21)): Image.fromarray(lock(run(a,TT[nm.split('_')[1]],d,seed,edge=e),a,.6)).save(f'{S}alt/{nm}_{seed}.png'); print(nm,seed,round(time.time()-t0),flush=True)
NEG=NB[0]
for nm in ['n_rest_1', 'n_rest_2', 'n_rest_3', 'n_rest_4', 'n_rest_9', 'n_rest_10', 'n_rest_11', 'n_rest_12', 'n_rest_13', 'n_rest_14', 'n_rest_15']:
    a=np.asarray(Image.open(f'{S}{nm}_soft.png').convert('RGB')); Image.fromarray(lock(run(a,TT['rest'],.48,6,edge=.35),a,.6)).save(f'{S}{nm}_c.png'); print(nm,round(time.time()-t0),flush=True)
