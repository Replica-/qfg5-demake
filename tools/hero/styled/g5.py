# the other weapons' poses: where they still show the dagger frame's old leather, the new leather
import os,shutil,cv2,numpy as np
from PIL import Image
P=[(24,0,0),(24,1,0),(24,1,1),(24,1,2),(24,1,3),(24,1,4),(24,1,6),(24,2,0),(24,2,1),(24,2,4),(27,0,0),(27,0,1),(27,0,2),(27,1,0),(27,1,1),(27,1,2)]
os.makedirs('build/klein/fight/outw',exist_ok=True); r=lambda p:np.asarray(Image.open(p).convert('RGBA')).astype(np.float32)
for i,t in enumerate(P):
    k='3-%d-%d-%d'%t
    if not os.path.exists(f'build/klein/fight/out/{k}.png'): continue
    a,b=r(f'build/hero/before_leather/{k}.png'),r(f'build/klein/fight/out/{k}.png'); ch=np.abs(a-b).max(2)>1.5; ys,xs=np.where(ch); y0,y1,x0,x1=ys.min(),ys.max()+1,xs.min(),xs.max()+1
    axe=None
    for g in (8,6,7,9):
        f=f'{g}-0-0-{i}.png'; s=f'art/hero/d/{f}'; bk=f'build/hero/before_leather/{f}'
        if not os.path.exists(bk): shutil.copy(s,bk)
        w=r(bk); res=cv2.matchTemplate(w[...,:3],a[y0:y1,x0:x1,:3],cv2.TM_SQDIFF,mask=np.repeat((ch[y0:y1,x0:x1]).astype(np.float32)[...,None],3,2)); _,_,(px,py),_=cv2.minMaxLoc(res)
        z=w[py:py+y1-y0,px:px+x1-x0]
        if g==8: axe=z.copy()
        A,B=a[y0:y1,x0:x1],b[y0:y1,x0:x1]; d=np.abs(z[...,:3]-A[...,:3]).max(2); other=cv2.morphologyEx((cv2.GaussianBlur(d,(0,0),1.5)>24).astype(np.uint8),cv2.MORPH_OPEN,np.ones((4,4),np.uint8)); n_,l_,st_,_=cv2.connectedComponentsWithStats(other); other=np.isin(l_,[i_ for i_ in range(1,n_) if st_[i_,4]>260]).astype(np.uint8); sh=(cv2.GaussianBlur(np.abs(z[...,:3]-axe[...,:3]).max(2),(0,0),1)>9).astype(np.uint8); sh=cv2.morphologyEx(cv2.morphologyEx(sh,cv2.MORPH_CLOSE,np.ones((7,7),np.uint8)),cv2.MORPH_OPEN,np.ones((5,5),np.uint8)); n_,l_,st_,_=cv2.connectedComponentsWithStats(sh); sh=np.isin(l_,[i_ for i_ in range(1,n_) if st_[i_,4]>250]).astype(np.uint8); other=np.maximum(other,sh); same=cv2.GaussianBlur((cv2.dilate(other,np.ones((3,3),np.uint8))==0).astype(np.float32),(0,0),1.2); same=np.clip((same-.4)/.5,0,1)[...,None]*(z[...,3:]>0); z[...,:3]=z[...,:3]*(1-same*ch[y0:y1,x0:x1,None])+(z[...,:3]*0+B[...,:3])*same*ch[y0:y1,x0:x1,None]; w[py:py+y1-y0,px:px+x1-x0]=z
        Image.fromarray(w.clip(0,255).astype('uint8')).save('build/klein/fight/outw/'+f); print(f,k,px-x0,py-y0,'taken %.2f'%(((same[...,0]>.5)&ch[y0:y1,x0:x1]).sum()/ch.sum()))
