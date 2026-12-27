"""<fooocus python> -s build/hero/standsd.py out_folder D:E:SEED...: the standing hero facing us (3-5-2-0), painted whole from the original sprite, three on a sheet (three variations each). Nothing drawn by hand."""
import sys,os; ARG=sys.argv[1:]; sys.argv=sys.argv[:1]; R='E:/development/qfg5-demake/'; sys.path[:0]=[R+'build/hero']; F='C:/development/fooocus/Fooocus_win64_2-5-0/Fooocus'; OUT=R+ARG[0]+'/'; os.makedirs(OUT,exist_ok=True)
import numpy as np, src; from PIL import Image; import scipy.ndimage as nd
GREEN=(108,132,96); s=np.pad(np.asarray(src.raw(3,5,2,0).convert('RGBA')),((3,3),(3,3),(0,0))); W,H,N=448,960,3
f=np.asarray(s,float); al=f[...,3:]/255; flat=Image.fromarray((f[...,:3]*al+np.array(GREEN)*(1-al)).astype('uint8')); k=min(900/(s.shape[0]*1.2),440/s.shape[1]); w,h=round(s.shape[1]*k),round(s.shape[0]*k*1.2); x0,y0=(W-w)//2,(H-h)//2
one=Image.new('RGB',(W,H),GREEN); one.paste(flat.resize((w,h),Image.BICUBIC),(x0,y0)); sheet=np.concatenate([np.asarray(one)]*N,1); one.save(OUT+'layout.png'); open(OUT+'place.txt','w').write(f'{x0} {y0} {w} {h}'); print('sprite',s.shape,'scale',k,flush=True)
sys.path.insert(0,F); os.chdir(F)
from modules import config; config.update_files()
from modules.patch import PatchSettings,patch_settings,patch_all; patch_all()
import modules.default_pipeline as P, modules.core as core, extras.preprocessors as pre
patch_settings[os.getpid()]=PatchSettings(sharpness=2.0,adaptive_cfg=7.0); CN=F+'/models/controlnet/control-lora-canny-rank128.safetensors'; P.refresh_controlnets([CN]); enc=lambda t:P.clip_encode(texts=[t],pool_top_k=1)
pos=enc("gouache painting, 1990s adventure game character sheet, full body, the same blond hero man standing and facing the viewer, golden hair, square jaw, clean shaven, plain smooth closed brown leather chest plate with a slight soft shadow just below the breast plate, even on both sides, white shirt with open collar and loose sleeves, black belt with small brass buckle, plain blue grey trousers, tall black boots, plain olive green background, crisp clean edges, visible brush strokes, painterly")
neg=enc("woman, breasts, cleavage, open vest, buttons, lacing, zipper, seams, pockets, straps, emblem, jeans, cartoon, flat colour, outline, photo, 3d render, blurry, pixelated, text, watermark, extra limbs, beard, long hair, frame, border")
b=lambda x:np.stack([nd.gaussian_filter(x[...,q].astype(float),14) for q in range(3)],-1)
for t in ARG[1:]:
    d,e,seed=(float(q) for q in t.split(':')); p,n=core.apply_controlnet(pos,neg,P.loaded_ControlNets[CN],core.numpy_to_pytorch(pre.canny_pyramid(sheet,64,128)[...,None].repeat(3,2)),e,0,.6)
    o=P.process_diffusion(positive_cond=p,negative_cond=n,steps=30,switch=30,width=W*N,height=H,image_seed=int(seed),callback=None,sampler_name='dpmpp_2m_sde_gpu',scheduler_name='karras',latent=core.encode_vae(vae=P.final_vae,pixels=core.numpy_to_pytorch(sheet)),denoise=d,tiled=False,cfg_scale=5.0,disable_preview=True)[0]
    Image.fromarray((o+(b(sheet)-b(o))*.5).clip(0,255).astype('uint8')).save(OUT+f'{d:g}_{e:g}_{int(seed)}.png'); print('done',t,flush=True)
