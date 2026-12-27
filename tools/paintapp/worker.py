"""Holds the model for paintapp.py. Run by Fooocus's Python: a job as a line of JSON in, lines of JSON out. Ends when its input is closed."""
import json, os, sys
F = os.environ['FOOOCUS']; sys.argv = sys.argv[:1]; say_to = os.fdopen(os.dup(1), 'w', encoding='utf-8'); os.dup2(2, 1)     # what the libraries print goes elsewhere
def say(**k): say_to.write(json.dumps(k) + '\n'); say_to.flush()
sys.path.insert(0, F); os.chdir(F)
import numpy as np
from PIL import Image
from modules import config; config.update_files()
from modules.patch import PatchSettings, patch_settings, patch_all; patch_all()
import modules.default_pipeline as P, modules.core as core, extras.preprocessors as pre
CN = F + '/models/controlnet/control-lora-canny-rank128.safetensors'; ready = False; now = (config.default_base_model_name, ())
say(ready=True)
for line in sys.stdin:
    try:
        j = json.loads(line); want = (j['model'] or config.default_base_model_name, tuple((n, w) for n, w in j['loras']))
        if want != now:
            say(note='Changing the model...'); now = None
            P.refresh_everything(refiner_model_name='None', base_model_name=want[0], loras=[(n, w) for on, n, w in config.default_loras if on] + list(want[1])); now = want
        patch_settings[os.getpid()] = PatchSettings(sharpness=2.0, adaptive_cfg=7.0); enc = lambda t: P.clip_encode(texts=[t], pool_top_k=1); pos, neg = enc(j['prompt']), enc(j['negative'])
        a = np.asarray(Image.open(j['source']).convert('RGB')) if j['source'] else None; h, w = a.shape[:2] if a is not None else (j['height'], j['width'])
        if a is not None and j['outline'] > 0:
            if not ready: P.refresh_controlnets([CN]); ready = True
            pos, neg = core.apply_controlnet(pos, neg, P.loaded_ControlNets[CN], core.numpy_to_pytorch(pre.canny_pyramid(a, 64, 128)[..., None].repeat(3, 2)), j['outline'], 0, .6)
        lat = core.encode_vae(vae=P.final_vae, pixels=core.numpy_to_pytorch(a)) if a is not None else core.generate_empty_latent(w, h, 1)
        for i in range(j['count']):
            o = P.process_diffusion(positive_cond=pos, negative_cond=neg, steps=j['steps'], switch=j['steps'], width=w, height=h, image_seed=j['seed'] + i, callback=None, sampler_name='dpmpp_2m_sde_gpu', scheduler_name='karras',
                                    latent=lat, denoise=j['strength'] if a is not None else 1.0, tiled=False, cfg_scale=j['cfg'], disable_preview=True)[0]
            name = f"{j['name']}_{j['seed'] + i}.png"; Image.fromarray(np.asarray(o).astype(np.uint8)).save(os.path.join(j['out'], name)); say(file=name, seed=j['seed'] + i)
        say(done=True)
    except Exception as e: say(error=f'{type(e).__name__}: {e}')
