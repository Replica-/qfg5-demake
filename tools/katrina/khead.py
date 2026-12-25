# her head painted large from version B: front (frame 6) and side (standing), side by side
import sys,os
W='D:/development/qfg5-demake/build/people/'; F='C:/development/fooocus/Fooocus_win64_2-5-0/Fooocus'
import numpy as np
from PIL import Image,ImageFilter
b=Image.open(W+'kv_B2.png').convert('RGB'); S=Image.new('RGB',(1152,768),(108,132,96))
for i,cx in enumerate((171,512)):
    S.paste(b.crop((cx-72,75,cx+72,267)).resize((576,768),Image.BICUBIC),(i*576,0))
S.save(W+'kh_in.png')
if len(sys.argv)>1: sys.exit()
sys.argv=sys.argv[:1]; sys.path.insert(0,F); os.chdir(F)
from modules import config; config.update_files()
from modules.patch import PatchSettings,patch_settings,patch_all; patch_all()
import modules.default_pipeline as P, modules.core as core, extras.preprocessors as pre
patch_settings[os.getpid()]=PatchSettings(sharpness=2.0,adaptive_cfg=7.0)
C=F+'/models/controlnet/control-lora-canny-rank128.safetensors'; P.refresh_controlnets([C])
enc=lambda t:P.clip_encode(texts=[t],pool_top_k=1)
pos=enc('gouache painting, 1990s Sierra adventure game VGA portrait, the same noble grown woman from the front and in profile, slim calm serious face, '
 'even dark eyes, straight nose, red lips, big bushy wavy reddish dark brown hair with a fringe, falling on her bare shoulders, white ruffled neckline, purple '
 'corset with white lacing, red sleeves, plain olive green background, simple soft shading, visible brush strokes, painterly')
neg=enc('photo, photorealistic, 3d render, blurry, pixelated, straps, necklace, choker, earring, hat, hood, smile, angry, crooked eyes, deformed face, girl, child, doll, man, text, watermark, frame, border')
a=np.asarray(S); h,w=a.shape[:2]; bl=lambda x:np.asarray(Image.fromarray(x).filter(ImageFilter.GaussianBlur(24))).astype(float)
l=core.numpy_to_pytorch(pre.canny_pyramid(a,64,128)[...,None].repeat(3,2)); p,n=core.apply_controlnet(pos,neg,P.loaded_ControlNets[C],l,.3,0,.6)
for name,seed,d in (('1',6,.42),('2',1,.46),('3',5,.46),('4',3,.5)):
    o=P.process_diffusion(positive_cond=p,negative_cond=n,steps=30,switch=30,width=w,height=h,image_seed=seed,callback=None,
        sampler_name='dpmpp_2m_sde_gpu',scheduler_name='karras',latent=core.encode_vae(vae=P.final_vae,pixels=core.numpy_to_pytorch(a)),
        denoise=d,tiled=False,cfg_scale=5.0,disable_preview=True)[0]
    o=(o+(bl(a)-bl(o))*.5).clip(0,255).astype('uint8'); Image.fromarray(o).save(W+'kh_%s.png'%name); print('painted',name,flush=True)
