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

import json,glob
Q='E:/development/qfg5-demake/build/klein/pose/'
SIDE,FRONT,BACK,DIAG='in side view','seen from the front','seen from behind, no face,','seen from the front at an angle'
T={'3-2':'sneaking','3-4':'bending down','3-6':'lying face down on the ground','3-7':'climbing with both arms raised','3-11':'kneeling, throwing','3-14':'throwing','3-15':'casting a spell','3-20':'casting a spell with raised arms','3-31':'reaching out a hand','3-33':'drinking from a flask','3-35':'crawling on the ground','3-38':'drawing a glowing blue sword','3-40':'crouching, picking something up','3-43':'falling to his knees','4-16':'flexing raised arms','4-17':'arms spread','4-47':'walking with a torch','4-48':'standing with a torch','4-49':'sneaking with a torch','4-53':'striking with a raised knife','4-54':'bending over','4-56':'stooping'}
V={0:SIDE,2:FRONT,3:BACK,4:DIAG,6:'seen from behind at an angle, no face,'}; S={'3-7-1':BACK,'3-15-0':FRONT,'3-15-2':V[6],'3-20-0':FRONT,'3-20-4':V[6],'3-31-0':V[6],'3-33-0':FRONT,'4-16-0':FRONT,'4-17-0':FRONT,'3-14-0':DIAG,'3-14-2':DIAG,'3-43-0':DIAG,'3-43-2':SIDE,'3-4-2':DIAG,'4-54-4':DIAG,'3-35-2':SIDE,'3-40-2':SIDE,'3-11-0':V[6],'3-6-0':SIDE,'4-53-0':DIAG}
ONLYL=open('E:/development/qfg5-demake/build/klein/poses.txt').read().split()
rd=lambda p:np.asarray(Image.open(p).convert('RGB'))
def busy():   # somebody else's work waits in ComfyUI: both do not fit on the card
    import urllib.request
    import subprocess
    if int(subprocess.run(['nvidia-smi','--query-gpu=memory.used','--format=csv,noheader,nounits'],capture_output=True,text=True).stdout.split()[0])>9000: return True
    try: q=json.load(urllib.request.urlopen('http://127.0.0.1:8188/queue',timeout=4)); return len(q['queue_running'])+len(q['queue_pending'])>0
    except OSError: return False
for L in ONLYL:
    todo=[n for n in range(20) if os.path.exists(Q+f'{L}/size{n}.json') and not os.path.exists(Q+f'{L}/body{n}.png')]; view=S.get(L,V.get(int(L.split('-')[2]),SIDE)); bh='behind' in view
    ct=enc(C.replace('walking poses VIEWWORDS',T[L.rsplit('-',1)[0]]+', poses '+view).replace(', calm face, blue eyes, clean shaven','' if bh else ', calm face, blue eyes, clean shaven').replace('round open white collar, ','white collar, ' if bh else 'round open white collar, ').replace('black belt with gold buckle','plain black belt' if bh else 'black belt with gold buckle'))
    while todo:
        gs=[]; w=h=0
        while todo:
            a=rd(Q+f'{L}/guide{todo[0]}.png'); W2=w+a.shape[1]; H2=max(h,a.shape[0])
            if gs and (-(-W2//64)*64)*(-(-H2//64)*64)>1850000: break
            gs.append((todo.pop(0),a,w)); w,h=W2,H2
        SW,SH=max(832,-(-w//64)*64),max(768,-(-h//64)*64); a=np.full((SH,SW,3),(108,132,96),np.uint8); f=a.copy()
        for n,q,x in gs: a[:q.shape[0],x:x+q.shape[1]]=q; k=rd(Q+f'{L}/flat{n}.png'); f[:k.shape[0],x:x+k.shape[1]]=k
        b=lock(run(a,ct,.45,6,edge=.5),f,.8,9)
        for n,q,x in gs: Image.fromarray(b[:q.shape[0],x:x+q.shape[1]].copy()).save(Q+f'{L}/body{n}.png')
        print('SHEET',L,[n for n,_,_ in gs],SW,SH,flush=True)
        if busy(): print('STEP ASIDE',flush=True); sys.exit(0)
print('READY',flush=True)
