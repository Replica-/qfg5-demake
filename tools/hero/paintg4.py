"""More variations: light to medium repaints whose heads are then painted again, larger, after the hero's portrait."""
import sys,os,traceback; R='D:/development/qfg5-demake/build/hero/'; sys.path[:0]=['D:/development/qfg5-demake/build/hero']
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
r,f=ST['room'].replace('plain grey','plain olive green'),ST['fight'].replace('plain grey','plain olive green').replace('black boots, ','')
TT={'walk':r,'rest':r.replace('several poses','several action poses'),'pose':r,'g4':r.replace('several poses','fencing poses with steel sword and steel shield'),'sword':f,'bare':f.replace('glowing light blue sword and wooden shield','holding a short glowing light blue dagger')}
for v in TT.values(): assert 'olive green' in v
TT={k:enc(v) for k,v in TT.items()}; NB={0:NEGB,1:enc("boots, shoes, feet, knees, blurry, pixelated, pixel art, mosaic, photo, 3d render, text, watermark, scenery, extra limbs, deformed face, beard, long hair, frame, border, jeans, pockets")}
NEG=enc("dog, puppy, animal, fur, paws, collar, pouch, blurry, pixelated, pixel art, mosaic, photo, 3d render, text, watermark, scenery, extra limbs, deformed face, beard, long hair, frame, border, jeans, pockets")
T=enc("gouache painting, 1990s adventure game character sheet, full body, the same fallen blond hero man lying face down on the ground, unconscious, human head with short golden hair, his face resting sideways on the floor, arms stretched forward, brown leather vest over white shirt with loose sleeves, black belt, blue grey trousers, black boots, plain olive green background, crisp clean edges, visible brush strokes, painterly")
a=np.asarray(Image.open(f'{S}n_rest_4_soft.png').convert('RGB'))
for seed,d,e in ((11,.42,.5),(21,.48,.4),(31,.42,.5),(41,.36,.6)):
    Image.fromarray(lock(run(a,T,d,seed,edge=e),a,.6)).save(f'{S}alt/n_rest_4_{seed}.png'); print(seed,flush=True)
