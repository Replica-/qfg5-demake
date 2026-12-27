"""The hero's buckle, drawn into picture `a`: old brass, round corners, a soft edge and a little shade under it (the user: the first, bright and square, was "sticking out")."""
import numpy as np; from scipy import ndimage as nd
def brass(a,cx,cy,w,h,slope=0.,keep=None):
    """w, h: whole size in pixels; slope: of the belt; keep: 0..1, what lies in front of it."""
    yy,xx=np.mgrid[0:a.shape[0],0:a.shape[1]].astype(float); yy=yy-slope*(xx-cx)-cy; xx=xx-cx; w,h=w*.92,h*.92
    e=((np.abs(xx)/(w/2))**4+(np.abs(yy)/(h/2))**4)**.25; s=h/26
    on=(a[...,3]>200)*(1 if keep is None else 1-keep); k=nd.gaussian_filter((e<.95).astype(float),1.1*s)*on
    under=nd.gaussian_filter((((np.abs(xx)/(w/2))**4+(np.abs(yy-1.6*s)/(h/2))**4)**.25<1).astype(float),2.2*s)*on*.38; a[...,:3]*=(1-under)[...,None]      # it rests on the belt
    t=np.clip(.5-yy/h*.55-xx/w*.2,0,1)[...,None]; c=np.array([112,76,32.])*(1-t)+np.array([206,163,84.])*t
    inner=nd.gaussian_filter((e<.5).astype(float),1.3*s)[...,None]; c=c*(1-inner*.55); c=nd.gaussian_filter(c,(.9*s,.9*s,0)); k=(k*.93)[...,None]
    a[...,:3]=a[...,:3]*(1-k)+c*k; return a
