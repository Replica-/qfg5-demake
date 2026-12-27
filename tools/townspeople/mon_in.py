"""klein's paintings of the last monsters -> build/folk/foe/<..>_e.png as monster.py and field.py want them: the model's colours back by .6 (24 px), plain ground. mon_in.py models.."""
import sys,glob,numpy as np
from PIL import Image
from scipy import ndimage as nd
R='E:/development/qfg5-demake/build/folk/'; G=np.array([108,132,96.])
for m in sys.argv[1:]:
    for v in ('s','face','side','back'):
        s=np.asarray(Image.open(R+f'foe/{v}{m}.png').convert('RGB')).astype(float); f=sorted(glob.glob(R+f'rest/m{v}{m}_0*.png'))[-1]; q=np.asarray(Image.open(f).convert('RGB').resize((s.shape[1],s.shape[0]),Image.LANCZOS)).astype(float)
        w=(np.abs(s-G).max(2)>6).astype(float); b=lambda x: nd.gaussian_filter(x*w[...,None],(24,24,0))/np.maximum(nd.gaussian_filter(w,24),.02)[...,None]
        o=(q+.6*(b(s)-b(q))).clip(0,255); o[w==0]=G; Image.fromarray(o.astype('uint8')).save(R+'foe/'+(f'p{m}_e' if v=='s' else f'{v}{m}_e')+'.png')
