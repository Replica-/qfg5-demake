"""The shield of the sword frames as the sprite has it: outlines traced by hand, the sprite's own shading, a plain gold rim, no ornament.
His painted arm, hand and blade stay in front. From g/v (after paintvest.py) to g/w: input and mask for paintvest.py with DIR=w."""
import sys,json; sys.path[:0]=['build/hero']; import numpy as np, src, assemble as A; from PIL import Image,ImageDraw; from scipy import ndimage as nd
P={'23-0-0':[(73,48.5),(91,46),(91,61),(89.5,68),(87,74),(80,84),(76,84.5),(73,78),(72,70),(73,60)],
'23-1-0':[(46.5,50),(62,48),(75.6,46),(75.6,74),(65,86),(56,86),(46,77)],
'23-1-2':[(1,77.5),(5,76),(16,76),(16,83),(18,90),(20,97.5),(7,97.5),(1,91)],
'23-1-3':[(.5,41),(9,33.5),(17,37),(21,43),(24.5,50),(21,58),(15,64),(8,64),(3,60),(0,54)],
'23-1-4':[(.5,34),(9,38),(11,44),(11,52),(9,61),(7,64),(4,64),(2,58),(0,47)],
'23-1-5':[(.5,33),(8,36),(11,37.5),(11,50),(9,58.5),(8,61),(4.5,61),(2,55),(0,46)],
'23-1-6':[(29,22),(40,19.5),(53.5,17),(57,28),(60,38),(59,44),(51,52),(47,53),(43,53),(32,46),(28,40)],
'23-1-7':[(51,23),(60,21.5),(75,20),(76,35),(77,41),(76,48),(70,57),(62,57),(53,50),(52,42)],
'23-2-0':[(57.5,34),(64,33),(71,32),(71,50),(69,59),(66,66),(63,70),(60,69.5),(55.5,63),(55.5,52),(57,42)],
'23-2-1':[(58.5,32),(64,31),(76,30),(76,54),(73,61),(69,67.5),(65,67.5),(57.5,59.5),(57.5,48)],
'23-2-2':[(55,33),(66,32),(76,32),(76,55),(74,61),(68,67.5),(62,67.5),(53,60),(53,49),(55,40)],
'23-2-3':[(51,23.5),(60,21),(75,20),(75.5,30),(77,42),(76,49),(70,57),(62,57),(53,50),(52,38)],
'23-2-4':[(28,27),(48.5,26),(50,35),(51,43),(45,51),(40,54),(34,54),(25,47),(23,42),(24,38)],
'26-0-0':[(55,35),(71,33),(71,48.5),(69.5,58),(66,65),(62.5,69.5),(59.5,69.5),(53.5,61),(53,52),(55,46)],
'26-0-1':[(31,26.5),(40,25),(47.5,24),(47.5,40),(46,50),(42,57),(40,60),(33,60),(25,52),(24.5,48),(26,38)],
'26-0-2':[(30,17),(37,15.5),(45,15.5),(45,30),(44,40),(41,46),(36,51),(30,51),(22,43),(21,40),(26,31)],
'26-0-3':[(25,10),(30,8),(35.5,8),(36,16),(38,24),(38,32),(37,39),(33,46),(28,46),(24,40),(28,28),(25,18)],
'26-0-5':[(26,22),(40,20.5),(49,19),(50.5,28),(51.5,40),(51,46),(44,54),(39,54),(28,46),(28,36)],
'26-1-0':[(63,34.5),(70,34),(81,33),(81,57),(77,63),(73,70),(69,70),(62,61),(62,50),(63,42)],
'26-1-1':[(30,64),(45,61),(57,59.5),(58,75),(58,89),(48,100),(38,100),(30,91),(32,82)],
'26-1-2':[(24,77),(34,75.5),(34,88),(35,94),(35,103),(29,102),(25,95)],
'26-1-3':[(25,38.5),(34,38),(34,52),(34.5,59),(27,60),(27,47)],
'26-1-5':[(55,35),(64,34),(71,33.5),(71,49),(69,60),(64,67),(62,70),(58,69.5),(53,61),(53,52),(55,46)]}
P['23-2-5']=P['23-2-4']; M=A.M; BG=np.array([108,132,96.]); N=json.load(open('build/hero/plan3.json'))
for nm,fr,sx,sy in N['bodies']:
    if not nm.startswith('n_sword'): continue
    a=np.asarray(Image.open(f'build/hero/g/v/{nm}.png').convert('RGB')).copy(); mask=np.zeros(a.shape[:2])
    for key,x,y,w,h in fr:
        k='-'.join(map(str,key[1:])); s=np.s_[y:y+h,x:x+w]
        if k not in P: continue
        p=a[s].astype(float); I=Image.new('L',(w*4,h*4)); ImageDraw.Draw(I).polygon([((u+M)*sx*4,(v+M)*sy*4) for u,v in P[k]],fill=255); poly=nd.gaussian_filter(np.asarray(I).astype(float),sx*2.2)>127; dist=nd.zoom(nd.distance_transform_edt(poly),.25,order=1)[:h,:w]/4; cov=np.asarray(Image.fromarray((poly*255).astype('uint8')).resize((w,h),Image.BOX)).astype(float)/255
        q=np.asarray(src.raw(*key)).astype(int); r,g,b,al=q[...,0],q[...,1],q[...,2],q[...,3]>0; mx,mn=q[...,:3].max(2),q[...,:3].min(2)
        up=lambda z:np.asarray(Image.fromarray(np.pad(z,M).astype('float32')).resize((w,h),Image.BICUBIC))
        small=np.asarray(Image.fromarray((cov*255).astype('uint8')).resize((q.shape[1]+2*M,q.shape[0]+2*M),Image.BOX))[M:-M,M:-M]>200
        occ=al&((mx-mn<40)&(mx>88)|(b>r+15)&(mx>70)|(r>135)&(b>r*.42)); occ=nd.binary_closing(np.pad(occ,4),iterations=2)[4:-4,4:-4]
        good=al&small&~nd.binary_dilation(occ)&~((r>125)&(b>r*.4)); f=lambda z:np.stack([nd.gaussian_filter(q[...,j]*good.astype(float),z)/np.maximum(nd.gaussian_filter(good.astype(float),z),1e-4) for j in range(3)],-1); c=np.where((nd.gaussian_filter(good.astype(float),1.8)>.12)[...,None],f(1.8),f(6))
        C=np.stack([np.asarray(Image.fromarray(np.pad(c[...,j],M,mode='edge').astype('float32')).resize((w,h),Image.BICUBIC)) for j in range(3)],-1)
        # no rim where his body hides the edge
        body=al&~occ&~((b>r-4)&(mx>30)); open_=(cov<.5)&~nd.binary_dilation(up((body&~small).astype(float))>.5,iterations=2); edge=nd.distance_transform_edt(~open_)
        dist=np.where(edge<dist+sx*1.2,dist,99.)
        rng=np.random.default_rng(7); grain=nd.gaussian_filter(rng.normal(size=(h,w)),(14,1.6))*11+nd.gaussian_filter(rng.normal(size=(h,w)),(3,3))*5; C=C*(1+grain[...,None]*.09)
        # rim: gold, brown along the top, a dark line inside it and outside
        ys=np.arange(h)[:,None]/sy-M; xs=np.arange(w)[None]/sx-M; T=P[k]; (x0,y0),(x1,y1)=T[0],max(T[:4],key=lambda t:t[0]-t[1]); ty=y0+(y1-y0)*np.clip((xs-x0)/max(x1-x0,1),0,1); top=np.clip(1.6-(ys-ty)*.6,0,1)[...,None]
        gold=np.array([186,130,50.])*(1-top)+np.array([138,82,32.])*top; e=sx*1.35; prof=np.clip(1-np.abs(dist-e*.62)/(e*.75),0,1)[...,None]; rim=(dist<e*1.25).astype(float); rim=nd.gaussian_filter(rim,.8)[...,None]
        inside=np.exp(-((dist-e*1.6)/(sx*.8))**2)[...,None]*.45; S=C*(1-inside); S=S*(1-rim)+gold*(.55+.55*prof)*rim
        # what lies in front, as painted
        R,G,B=p[...,0],p[...,1],p[...,2]; pm,pn=p.max(2),p.min(2); front=(pm-pn<62)&(pm>98)|(R>128)&(G>R*.48)&(B>R*.36)|(B>R+10)&(B>80); near=nd.binary_dilation(up(occ.astype(float))>.35,iterations=int(sx*1.1)); core=nd.binary_erosion(up(occ.astype(float))>.6,iterations=int(sx*.5)); fr_=nd.binary_closing(nd.binary_opening(front&near,iterations=1),iterations=3)|core; fr_=nd.gaussian_filter(fr_.astype(float),.9)
        t=(cov*(1-fr_))[...,None]
        # what the first painting had of the shield beyond the outline goes
        sil=up(al.astype(float)); old=nd.binary_dilation(cov>.3,iterations=int(sx*7))&(cov<.5)&(nd.gaussian_filter(sil,sx*.5)<.42)&~(front&near); og=nd.gaussian_filter(old.astype(float),.8)[...,None]; p=p*(1-og)+BG*og
        a[s]=(p*(1-t)+S*t).clip(0,255).astype('uint8'); mask[s]=np.maximum(mask[s],t[...,0]*np.clip(dist/2,0,1))
    Image.fromarray(a).save(f'build/hero/g/w/{nm}_in.png'); Image.fromarray((mask*255).astype('uint8')).save(f'build/hero/g/w/{nm}_m.png')
