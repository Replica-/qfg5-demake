"""The weapons QFG3 has no picture of: a drawn layout of each, lying point to the right, painted like the hero (style G).
weapons.py            writes build/hero/g/arms_in.png
weapons.py paint      (Fooocus's Python) paints it: build/hero/g/arms<seed>.png
weapons.py cut SEED   cuts the weapons out: build/hero/g/arm_<name>.png with alpha"""
import sys,os; R='D:/development/qfg5-demake/build/hero/'; W,H=1344,768; BG=(108,132,96)
ROWS={'spear':96,'trident':250,'axe':430,'dagger':640}      # the middle of each row
def layout():
    from PIL import Image,ImageDraw,ImageFilter; K=3
    im=Image.new('RGB',(W*K,H*K),BG); d=ImageDraw.Draw(im); P=lambda pts,c:d.polygon([(x*K,y*K) for x,y in pts],fill=c)
    def shaft(y,x0,x1,r):
        for i in range(int(2*r*K)):
            t=i/(2*r*K); c=[int(v*(1.25-1.0*abs(t-.3)**.8)) for v in (150,98,52)]; d.line((x0*K,(y-r)*K+i,x1*K,(y-r)*K+i),fill=tuple(min(255,v) for v in c),width=1)
    HI,LO,MID=(214,232,244),(84,122,156),(150,186,210)
    y=ROWS['spear']; shaft(y,40,1120,9); P([(28,y),(46,y-12),(46,y+12)],LO); P([(40,y-12),(64,y-10),(64,y+10),(40,y+12)],MID)
    for x in (560,700): P([(x,y-12),(x+90,y-12),(x+90,y+12),(x,y+12)],(92,52,30)); [d.line(((x+q)*K,(y-12)*K,(x+q+9)*K,(y+12)*K),fill=(58,30,18),width=2*K) for q in range(0,82,12)]
    P([(1096,y-13),(1146,y-10),(1146,y+10),(1096,y+13)],(196,150,58)); P([(1140,y),(1176,y-27),(1200,y-29),(1316,y),(1200,y+29),(1176,y+27)],LO); P([(1140,y),(1176,y-27),(1200,y-29),(1316,y)],HI); P([(1140,y-3),(1310,y),(1140,y+3)],MID)
    y=ROWS['trident']; shaft(y,40,1130,9); P([(1100,y-13),(1150,y-11),(1150,y+11),(1100,y+13)],(196,150,58))
    P([(1146,y-7),(1312,y-3),(1322,y),(1312,y+3),(1146,y+7)],MID); P([(1280,y-10),(1326,y),(1280,y+10)],HI)
    for s in (-1,1): P([(1146,y+s*4),(1166,y+s*44),(1190,y+s*52),(1290,y+s*46),(1272,y+s*62),(1308,y+s*44),(1272,y+s*28),(1276,y+s*38),(1196,y+s*38),(1180,y+s*32),(1168,y+s*4)],HI if s<0 else LO)
    y=ROWS['axe']; shaft(y,300,1010,12); P([(286,y-16),(318,y-14),(318,y+14),(286,y+16)],(196,150,58))
    for q in range(0,170,14): d.line(((340+q)*K,(y-14)*K,(350+q)*K,(y+14)*K),fill=(58,30,18),width=3*K)
    P([(930,y-18),(1000,y-18),(1000,y+18),(930,y+18)],LO); P([(1000,y-7),(1034,y),(1000,y+7)],MID)
    P([(940,y-14),(990,y-14),(1012,y-50),(1052,y-86),(1010,y-106),(960,y-112),(906,y-104),(872,y-88),(916,y-52)],MID); P([(1052,y-86),(1010,y-106),(960,y-112),(906,y-104),(872,y-88),(912,y-90),(962,y-96),(1010,y-91)],HI)
    P([(944,y+14),(986,y+14),(980,y+40),(964,y+62),(950,y+40)],LO)
    y=ROWS['dagger']; P([(560,y-10),(668,y-9),(668,y+9),(560,y+10)],(74,44,30)); d.ellipse((534*K,(y-15)*K,566*K,(y+15)*K),fill=(196,150,58)); P([(664,y-40),(684,y-40),(690,y),(684,y+40),(664,y+40),(670,y)],(206,160,66)); P([(686,y-18),(860,y-13),(932,y),(860,y+13),(686,y+18)],LO); P([(686,y-18),(860,y-13),(932,y),(686,y)],HI)
    im=im.resize((W,H),Image.LANCZOS).filter(ImageFilter.GaussianBlur(1.2)); im.save(R+'g/arms_in.png')
def paint():
    F='C:/development/fooocus/Fooocus_win64_2-5-0/Fooocus'; sys.argv=sys.argv[:1]; sys.path.insert(0,F); os.chdir(F)
    import numpy as np; from PIL import Image,ImageFilter; from modules import config; config.update_files()
    from modules.patch import PatchSettings,patch_settings,patch_all; patch_all()
    import modules.default_pipeline as P, modules.core as core, extras.preprocessors as pre
    patch_settings[os.getpid()]=PatchSettings(sharpness=2.0,adaptive_cfg=7.0); CN=F+'/models/controlnet/control-lora-canny-rank128.safetensors'; P.refresh_controlnets([CN])
    enc=lambda t:P.clip_encode(texts=[t],pool_top_k=1); a=np.asarray(Image.open(R+'g/arms_in.png').convert('RGB'))
    p=enc('gouache painting, 1990s adventure game item sheet, ancient weapons lying in a row: a greek spear with a leaf shaped polished steel head and a worn wooden shaft with leather wrapping, a steel trident, a steel battle axe with a wooden handle, a steel dagger with a golden guard, plain olive green background, crisp clean edges, visible brush strokes, painterly')
    n=enc('ornament, lettering, blurry, pixelated, pixel art, photo, 3d render, text, watermark, scenery, hands, people, shadow, frame, border')
    p,n=core.apply_controlnet(p,n,P.loaded_ControlNets[CN],core.numpy_to_pytorch(pre.canny_pyramid(a,64,128)[...,None].repeat(3,2)),.5,0,.6)
    for seed in (6,1,5):
        lat=core.encode_vae(vae=P.final_vae,pixels=core.numpy_to_pytorch(a))
        o=P.process_diffusion(positive_cond=p,negative_cond=n,steps=30,switch=30,width=W,height=H,image_seed=seed,callback=None,sampler_name='dpmpp_2m_sde_gpu',scheduler_name='karras',latent=lat,denoise=.55,tiled=False,cfg_scale=5.0,disable_preview=True)[0]
        b=lambda x:np.asarray(Image.fromarray(x).filter(ImageFilter.GaussianBlur(14))).astype(float); Image.fromarray((o+(b(a)-b(o))*.6).clip(0,255).astype('uint8')).save(R+f'g/arms{seed}.png'); print(seed,flush=True)
def cut(seed):
    import numpy as np; from PIL import Image; from scipy import ndimage as nd
    a=np.asarray(Image.open(R+f'g/arms{seed}.png').convert('RGB')).astype(float); g=np.asarray(Image.open(R+'g/arms_in.png').convert('RGB')).astype(float); bg=np.array(BG,float)
    solid=np.abs(g-bg).max(2)>26; near=nd.binary_dilation(solid,iterations=4); m=((np.abs(a-bg).max(2)>30)&near)|nd.binary_erosion(solid,iterations=2); m=nd.binary_fill_holes(nd.binary_opening(m,iterations=1))|nd.binary_erosion(solid,iterations=1)
    al=nd.gaussian_filter(m.astype(float),.9); i=nd.distance_transform_edt(nd.binary_erosion(m,iterations=2)==0,return_distances=False,return_indices=True); c=a[i[0],i[1]]; c=np.where(nd.binary_erosion(m,iterations=2)[...,None],a,c)
    for k,y in ROWS.items():
        q=np.zeros(m.shape); h=dict(axe=125,dagger=74).get(k,60); q[y-h:y+h]=1; Image.fromarray(np.dstack([c,al*q*255]).astype('uint8')).crop((0,y-h,W,y+h)).save(R+f'g/arm_{k}.png')
if __name__=='__main__':
    if len(sys.argv)<2: layout()
    elif sys.argv[1]=='paint': paint()
    else: cut(sys.argv[2])
