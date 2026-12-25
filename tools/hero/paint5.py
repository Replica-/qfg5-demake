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
NEG=enc("blurry, pixelated, pixel art, mosaic, photo, 3d render, text, watermark, scenery, extra limbs, deformed face, beard, long hair, curly hair, smile, frame, border, jeans, pockets")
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
MIX={'m':(.56,[('user',.3),('q3s',.2),('q3b',.2)]),'n':(.60,[('user',.45),('q3b',.2)]),'o':(.64,[('user',.35),('q3s',.15),('q2',.2)])}
C=384; src={k:Image.open(R+k+'_soft.png').convert('RGB') for k in HEADS}; A=[(k,h) for k in ('room','fight') for h in HEADS[k]]
g=Image.new('RGB',(C*4,C*2),(112,122,134))
for i,(k,(x,y,s)) in enumerate(A): g.paste(src[k].crop((x,y,x+s,y+s)).resize((C,C),Image.LANCZOS),(i%4*C,i//4*C))
ga=np.asarray(g)
for seed in (6,21,77,1234):
    for v,(hd,refs) in MIX.items():
        go=Image.fromarray(lock(run(ga,H,hd,seed,edge=.3,face=refs),ga,.5,24)); n=f'{v}{seed}'; go.save(f'{R}all_{n}_heads.png')
        for kk in ('room','fight'):
            im=Image.open(R+kk+'_c.png').convert('RGB')
            for i,(k,(x,y,s)) in enumerate(A):
                if k!=kk: continue
                m=Image.new('L',(s,s)); ImageDraw.Draw(m).ellipse((s*.04,0,s*.96,s*.9),fill=255); m=m.filter(ImageFilter.GaussianBlur(s*.04))
                im.paste(go.crop((i%4*C,i//4*C,i%4*C+C,i//4*C+C)).resize((s,s),Image.LANCZOS),(x,y),m)
            im.save(f'{R}{kk}_{n}.png')
        print(n,flush=True)
