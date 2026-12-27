"""The chest of the front frames painted by Stable Diffusion: a breastplate with a man's pecs (the user: not round, not pointed, nothing drawn by hand).
<fooocus python> -s build/hero/chestsd.py out_folder key,key D:E:SEED:FLAT...   FLAT: how much of the painter's old light and shadow on the leather is evened out before (0..1)"""
import sys,os; os.environ.setdefault('SRC','E:/development/qfg5-demake/build/front_before/')
R='E:/development/qfg5-demake/'; B=R+'build/hero/'; F='C:/development/fooocus/Fooocus_win64_2-5-0/Fooocus'
import numpy as np; from PIL import Image
CELL,N=768,2; GREEN=(108,132,96)
def leather(a):
    import scipy.ndimage as nd
    r,g,b=a[...,0],a[...,1],a[...,2]; on=(r>g*1.22)&(r<200)&(a[...,:3].max(2)>40)&(b>g*.55)&(a[...,3]>200); L,k=nd.label(nd.binary_opening(on,iterations=2)); z=nd.sum(on,L,range(1,k+1)); m=np.isin(L,[i+1 for i in range(k) if z[i]>z.max()*.12])
    ys=np.nonzero(m)[0]; belt=((a[...,:3].max(2)<62)&(a[...,3]>200)).sum(1); lo=int(np.percentile(ys,30)); bt=lo+int(np.argmax(belt[lo:ys.max()])); m[bt:]=False; return nd.binary_fill_holes(nd.binary_closing(m,iterations=3))&(r>g*1.12)&(a[...,3]>200)&(r<215),bt
def cells(keys,flat):
    import scipy.ndimage as nd; G=nd.gaussian_filter; out=[]
    for k in keys:
        a=np.asarray(Image.open(os.environ['SRC']+k+'.png').convert('RGBA')).astype(float); m,bt=leather(a); ys,xs=np.nonzero(m); cy,cx=(ys.min()+bt)//2+8,(xs.min()+xs.max())//2; w=int(max(xs.max()-xs.min(),bt-ys.min())*1.45)//2*2; f=m.astype(float)
        lum=a[...,:3].mean(2); low=G(lum*f,6)/np.maximum(G(f,6),1e-3); c=a[...,:3]*(1+(np.median(lum[m])/np.maximum(low,1)-1)*flat*G(f,1))[...,None]
        al=a[...,3:]/255; c=c*al+np.array(GREEN)*(1-al); box=(cx-w//2,cy-w//2,cx-w//2+w,cy-w//2+w); pad=np.pad(c,((w,w),(w,w),(0,0)),mode='constant',constant_values=0); pad[np.pad(np.zeros(m.shape),w,constant_values=1)>0]=GREEN
        fm=np.pad(G(nd.binary_erosion(m,iterations=1).astype(float),1),w); y,x=box[1]+w,box[0]+w
        out.append((Image.fromarray(pad[y:y+w,x:x+w].clip(0,255).astype('uint8')).resize((CELL,CELL),Image.BICUBIC),Image.fromarray((fm[y:y+w,x:x+w]*255).astype('uint8')).resize((CELL,CELL),Image.BICUBIC),box,w))
    return out
if __name__=='__main__':
    ARG=sys.argv[1:]; sys.argv=sys.argv[:1]; OUT=R+ARG[0]+'/'; os.makedirs(OUT,exist_ok=True)
    keys=ARG[1].split(','); takes=[tuple(float(q) for q in t.split(':')) for t in ARG[2:]]
    sys.path.insert(0,F); os.chdir(F)
    from modules import config; config.update_files()
    from modules.patch import PatchSettings,patch_settings,patch_all; patch_all()
    import modules.default_pipeline as P, modules.core as core, extras.preprocessors as pre, scipy.ndimage as nd
    patch_settings[os.getpid()]=PatchSettings(sharpness=2.0,adaptive_cfg=7.0); CN=F+'/models/controlnet/control-lora-canny-rank128.safetensors'; P.refresh_controlnets([CN]); enc=lambda t:P.clip_encode(texts=[t],pool_top_k=1)
    pos=enc("gouache painting, 1990s Sierra adventure game VGA character art, chest of a strong man seen from the front, plain brown leather breastplate jerkin moulded over flat square male pectoral muscles, straight horizontal shadow under the chest, flat stomach, even on both sides, white shirt with open collar, black belt, warm side light, soft painterly shading, plain olive green background, crisp edges, visible brush strokes, painterly")
    neg=enc("woman, female, breasts, cleavage, bust, round cups, pointed, uneven, open vest, buttons, seams, lacing, zipper, pockets, straps, emblem, ornament, metal armor, cartoon, flat colour, outline, photo, 3d render, blurry, text, watermark, frame, border")
    for d,e,seed,flat in takes:
        for i in range(0,len(keys),N):
            ks=keys[i:i+N]; cs=cells(ks,flat); img=np.full((CELL,CELL*N,3),GREEN,np.uint8); mk=np.zeros((CELL,CELL*N))
            for j,c in enumerate(cs): img[:,j*CELL:(j+1)*CELL]=c[0]; mk[:,j*CELL:(j+1)*CELL]=np.asarray(c[1])/255.
            p,n=core.apply_controlnet(pos,neg,P.loaded_ControlNets[CN],core.numpy_to_pytorch(pre.canny_pyramid(img,64,128)[...,None].repeat(3,2)),e,0,.6) if e else (pos,neg)
            o=P.process_diffusion(positive_cond=p,negative_cond=n,steps=30,switch=30,width=CELL*N,height=CELL,image_seed=int(seed),callback=None,sampler_name='dpmpp_2m_sde_gpu',scheduler_name='karras',latent=core.encode_vae(vae=P.final_vae,pixels=core.numpy_to_pytorch(img)),denoise=d,tiled=False,cfg_scale=5.0,disable_preview=True)[0].astype(float)
            w=np.maximum(nd.gaussian_filter(mk,70),1e-3); b=lambda x:np.stack([nd.gaussian_filter(x[...,q]*mk,70)/w for q in range(3)],-1); o=o+(b(img.astype(float))-b(o))*.8      # the leather's own colour back, on the broadest scale only
            for j,(k,c) in enumerate(zip(ks,cs)):
                a=np.asarray(Image.open(os.environ['SRC']+k+'.png').convert('RGBA')).astype(float); (x0,y0,x1,y1),wd=c[2],c[3]; small=np.asarray(Image.fromarray(o[:,j*CELL:(j+1)*CELL].clip(0,255).astype('uint8')).resize((wd,wd),Image.LANCZOS)).astype(float); f=np.asarray(c[1].resize((wd,wd),Image.LANCZOS))/255.
                X0,Y0,X1,Y1=max(0,x0),max(0,y0),min(a.shape[1],x1),min(a.shape[0],y1); sl=np.s_[Y0-y0:Y1-y0,X0-x0:X1-x0]; a[Y0:Y1,X0:X1,:3]=a[Y0:Y1,X0:X1,:3]*(1-f[sl][...,None])+small[sl]*f[sl][...,None]
                Image.fromarray(a.clip(0,255).astype('uint8'),'RGBA').save(f'{OUT}{k}_{d:g}_{e:g}_{int(seed)}_{flat:g}.png')
            print('done',d,e,seed,flat,ks,flush=True)
