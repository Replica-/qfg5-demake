"""rest_page.py out.png [take] models..: QFG5's figure and klein's painting side by side"""
import sys,glob; from PIL import Image,ImageDraw
K=[int(a) for a in sys.argv[2:]]; w,h=300,392; o=Image.new('RGB',(5*2*w,-(-len(K)//5)*h)); d=ImageDraw.Draw(o)
for j,m in enumerate(K):
    f=sorted(glob.glob('build/folk/rest/k%d_*.png'%m))[-1]; x,y=j%5*2*w,j//5*h
    for i,p in enumerate(('C:/development/ComfyUI_windows_portable/ComfyUI/input/rest_%d.png'%m,f)): o.paste(Image.open(p).convert('RGB').resize((w,h),1),(x+i*w,y))
    d.text((x+4,y+3),str(m),fill='white',font_size=22)
o.save(sys.argv[1])
