"""Generates the raw art of the Roman icon bar with the local Fooocus install; barsheet.py makes the bar from it.

  <fooocus>/python_embeded/python.exe -s romanbar.py <out folder> [icon name]...
"""
import os
import sys

FOOOCUS = 'C:/development/fooocus/Fooocus_win64_2-5-0/Fooocus'
out, only = os.path.abspath(sys.argv[1]), sys.argv[2:]
os.makedirs(out, exist_ok=True)

# The object alone; the ring around it is cut from one medallion so that all icons have the same.
ICON = ('%s, made of polished gold, single object centred, seen straight from the front, isolated on a plain flat dark '
        'crimson red background, bold simple silhouette, high contrast, soft studio light, antique style')
RING = ('a single round ancient Roman medallion seen straight from the front, bold polished gold bas-relief of one hooded '
        'cloaked figure crouching, holding a dagger in the centre, on a flat deep crimson Pompeian red enamel background, '
        'thick golden laurel wreath rim, simple strong silhouette, high contrast, game icon, plain black backdrop')
ICONS = {
    'walk': 'one strappy leather gladiator sandal, side view',
    'look': 'close-up of one giant human eye with eyelids and iris',
    'use': 'one human hand sculpture, open palm, five fingers spread',
    'talk': 'one ancient theatre comedy mask with wide open mouth',
    'sneak': 'bust of a thief in a deep hood, face hidden in shadow',
    'inventory': 'one closed wooden treasure chest with metal bands',
    'spells': 'one jagged zigzag lightning bolt symbol',
    'hero': 'one centurion helmet with tall crest, side view',
    'options': 'one ancient paper scroll, partly unrolled, with rolled ends',
}
MARBLE = ('flat polished white Carrara marble slab texture, soft grey veins, evenly lit, seen straight from the front, '
          'fills the whole picture, seamless')
PILLAR = ('one single short thick white marble Corinthian column, ornate gilded gold acanthus capital on top, deeply fluted '
          'round white shaft, gilded gold base at the bottom, whole column visible from top to bottom, seen straight from the '
          'front, centred, isolated on a plain pure black background, soft light from the left, sharp detail')
NEG = 'text, letters, watermark, signature, blurry, two objects, many objects, cropped, person holding, jewellery, coin'

sys.argv = [sys.argv[0]]
sys.path.insert(0, FOOOCUS)
os.chdir(FOOOCUS)
from PIL import Image
from modules import config
config.update_files()
from modules.patch import PatchSettings, patch_settings, patch_all
patch_all()
import modules.default_pipeline as pipeline
import modules.core as core

patch_settings[os.getpid()] = PatchSettings(sharpness=2.0, adaptive_cfg=7.0)
neg = pipeline.clip_encode(texts=[NEG], pool_top_k=1)
jobs = [(n, ICON % t, s) for n, t in ICONS.items() for s in (11, 12)] + [('ring', RING, 11), ('marble', MARBLE, 11)] + [('pillar', PILLAR, s) for s in (11, 12, 13, 14)]
for name, prompt, seed in jobs:
    if only and name not in only:
        continue
    w, h = (832, 1216) if name == 'pillar' else (1024, 1024)
    img = pipeline.process_diffusion(
        positive_cond=pipeline.clip_encode(texts=[prompt], pool_top_k=1), negative_cond=neg, steps=24, switch=24,
        width=w, height=h, image_seed=seed, callback=None, sampler_name='dpmpp_2m_sde_gpu', scheduler_name='karras',
        latent=None, denoise=1.0, tiled=False, cfg_scale=5.0, disable_preview=True)[0]
    dst = os.path.join(out, '%s_%d.png' % (name, seed))
    Image.fromarray(img).save(dst)
    print(dst, flush=True)
