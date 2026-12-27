"""Paints the swimmer's guide (swimg.py) with the hero's body recipe: denoise 0.48, canny 0.35, colours back by 0.6 (14 px). Fooocus's Python."""
import sys,os; R='E:/development/qfg5-demake/build/hero/swimg/'
F='C:/development/fooocus/Fooocus_win64_2-5-0/Fooocus'; sys.argv=sys.argv[:1]; sys.path.insert(0,F); os.chdir(F)
import numpy as np
from PIL import Image,ImageFilter
from modules import config
config.update_files()
from modules.patch import PatchSettings,patch_settings,patch_all
patch_all()
import modules.default_pipeline as P, modules.core as core
import extras.preprocessors as pre
patch_settings[os.getpid()]=PatchSettings(sharpness=2.0,adaptive_cfg=7.0)
CN=F+'/models/controlnet/control-lora-canny-rank128.safetensors'; P.refresh_controlnets([CN])
enc=lambda t:P.clip_encode(texts=[t],pool_top_k=1)
POS=enc("gouache painting, 1990s adventure game character sheet, full body, seen from behind, several poses of the same blond hero man with his back to us, short straight golden hair, brown leather vest over white shirt with loose sleeves, black belt, blue grey trousers, black boots, plain olive green background, crisp clean edges, visible brush strokes, painterly")
NEG=enc("face, eyes, blurry, pixelated, pixel art, mosaic, photo, 3d render, text, watermark, scenery, extra limbs, beard, long hair, curly hair, frame, border, jeans, pockets, sword, cape")
def run(img,d,seed,edge):
    h,w=img.shape[:2]; p,n=core.apply_controlnet(POS,NEG,P.loaded_ControlNets[CN],core.numpy_to_pytorch(pre.canny_pyramid(img,64,128)[...,None].repeat(3,2)),edge,0,.6)
    lat=core.encode_vae(vae=P.final_vae,pixels=core.numpy_to_pytorch(img))
    return P.process_diffusion(positive_cond=p,negative_cond=n,steps=30,switch=30,width=w,height=h,image_seed=seed,callback=None,sampler_name='dpmpp_2m_sde_gpu',scheduler_name='karras',latent=lat,denoise=d,tiled=False,cfg_scale=5.0,disable_preview=True)[0]
def lock(o,src,k,r=14):
    b=lambda x:np.asarray(Image.fromarray(x).filter(ImageFilter.GaussianBlur(r))).astype(float)
    return (o+(b(src)-b(o))*k).clip(0,255).astype('uint8')
MODE=os.environ.get('SWIM','first')
if MODE=='first':
    for seed in (6,1,5):
        for p in (0,1):
            a=np.asarray(Image.open(R+f'guide{p}.png').convert('RGB')); Image.fromarray(lock(run(a,.48,seed,.35),a,.6)).save(R+f'paint{p}_{seed}.png'); print(p,seed,flush=True)
elif MODE=='up':     # the breaststroke frames, each figure large (swimup.py)
    POS=enc("gouache painting, 1990s adventure game character sheet, full body, side view, three poses of the same blond hero man stretching upwards, brown leather vest over white shirt with loose sleeves, black belt with gold buckle, blue grey trousers, black boots, plain grey background, crisp clean edges, visible brush strokes, painterly")
    NEG=enc("blurry, pixelated, pixel art, mosaic, photo, 3d render, plastic, smooth, airbrushed, toy, doll, text, watermark, scenery, extra limbs, beard, long hair, frame, border, jeans, pockets, sword, cape")
    for d,e in ((.5,.4),(.58,.4)):
        for q in ('00','01','10','11'):
            a=np.asarray(Image.open(R+f'up{q}.png').convert('RGB')); Image.fromarray(lock(run(a,d,6,e),a,.6)).save(R+f'upp{q}_{int(d*100)}.png'); print(q,d,flush=True)
else:      # SWIM=crawl: the assembled, arched frames once more, gently, so that arms and bend grow together
    for d in (.36,.44):
        for p in range(4):
            a=np.asarray(Image.open(R+f'crawl{p}.png').convert('RGB')); Image.fromarray(lock(run(a,d,6,.4),a,.6)).save(R+f'crawlp{p}_{int(d*100)}.png'); print(p,d,flush=True)
