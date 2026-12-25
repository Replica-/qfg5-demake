import sys,numpy as np,scipy.ndimage as nd; from PIL import Image
for f in sys.argv[1:]:
    al=np.asarray(Image.open(f'art/hero/{f}.png'))[...,3]; h=nd.binary_fill_holes(al>128)&~(al>128); l,n=nd.label(h); print(f,'enclosed gaps',[(int((l==i+1).sum()),tuple(int(v) for v in nd.center_of_mass(l==i+1))) for i in range(n)], 'soft inside',int((nd.binary_erosion(nd.binary_fill_holes(al>128),iterations=6)&(al<250)).sum()))
