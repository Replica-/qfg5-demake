"""The kattas in motion: the painted parts of plates.py laid on the joints of QFG5's own figures, frame by frame.
puppet.py parts -> z_parts.npz (once); puppet.py draw <name> <anim> [every] -> f_<anim>.png (a sheet) and frames/<anim>-<n>.png"""
import sys,os; A=sys.argv[1:]; R='D:/development/qfg5-demake/'; W=R+'build/folk/'; sys.path[:0]=[R+'tools',W]; sys.argv=sys.argv[:1]
import numpy as np, scipy.ndimage as nd, json
from PIL import Image,ImageDraw
import joints as J, plates as T
G=nd.gaussian_filter; GR=T.GR; load,poly,line,over,fill=T.load,T.poly,T.line,T.over,T.fill
OX,OY=100,300                                             # room round the canvas for what flies about: 1032 x 1388 in all
def key(a,lo=14,hi=34): return np.clip((np.abs(a-GR).max(2)-lo)/(hi-lo),0,1)
def rgba(a,m): m=np.clip(m,0,1); i=nd.distance_transform_edt(m<.97,return_distances=False,return_indices=True); return np.dstack([a[i[0],i[1]],m*255])
def parts():
    import castcut as C, people as P
    o={}; S=C.scale()
    def soft(a,name,al):                                  # as plain as the hero, measured at the size the game shows
        way,model,an,_,_=C.USE[name]; b=C.cutout(C.source(name,way)).getbbox(); H=max(20,round(C.height(model,an)*S)); f=round(H*C.K*1.2)/(b[3]-b[1]); w,h=round(a.shape[1]*f),round(a.shape[0]*f)
        q=Image.fromarray(np.dstack([a,al*255]).clip(0,255).astype('uint8')).convert('RGBa').resize((w,h),Image.LANCZOS).convert('RGBA'); s=np.asarray(C.plain(q,name)).astype(float); g=np.asarray(q).astype(float); u=np.zeros((h,w)); F=C.FINE[name]; u[round(F[1]*f):round(F[3]*f),round(F[0]*f):round(F[2]*f)]=.85; u=G(u,3); eyes=np.zeros((h,w)); eyes[round(140*f):round(176*f),round(376*f):round(490*f)]=.7 if name=='marrak' else 0; u=np.maximum(u,G(eyes,3))[...,None]; s[...,:3]=s[...,:3]*(1-u)+g[...,:3]*u; return s,f
    def cut(whole,m):                                     # a part of the softened figure
        h,w=whole.shape[:2]; m=np.asarray(Image.fromarray(m.astype('float32')).resize((w,h),Image.LANCZOS)).clip(0,1); return np.dstack([whole[...,:3],m*255])
    # Marrak
    a=load('c_marrak_y.png'); e=load('e_mplate.png'); u=load('u_mplate_a.png'); u=np.asarray(Image.fromarray(u.astype('uint8')).resize((832,1088),Image.LANCZOS)).astype(float); tr=G((poly([(500,560),(515,560),(532,600),(553,650),(566,692),(545,700),(505,690)],0)>.5).astype(float),4); inside=key(e); e2=over(e,u,tr*inside*key(u)*.8)
    al=np.asarray(C.cutout(Image.fromarray(e2.clip(0,255).astype('uint8')))).astype(float); o['mbody'],o['mf']=soft(al[...,:3],'marrak',al[...,3]/255)
    A0=np.asarray(C.cutout(Image.fromarray(a.astype('uint8')))).astype(float); al1=A0[...,3]/255; ws,_=soft(A0[...,:3],'marrak',al1); a1=np.dstack([np.asarray(Image.fromarray(ws[...,i].astype('float32')).resize((832,1088),Image.BICUBIC)) for i in range(3)])
    r,g,b=a[...,0],a[...,1],a[...,2]
    for s,P1,pr in (('R',[(150,200),(285,240),(296,262),(299,275),(300,350),(297,385),(291,410),(280,440),(262,452),(215,452),(150,452)],[(268,262),(282,256),(330,275),(330,380),(296,400)]),('L',[(700,230),(526,240),(529,300),(527,350),(526,420),(533,452),(590,456),(700,452)],[(553,262),(540,256),(500,275),(500,380),(530,400)])):
        k=poly(P1,.6)*al1; red=(r>g*2.2)&(r>90); k*=1-G(red.astype(float),.8); known=(k>.95); c=fill(a1,known); m=np.maximum(k,poly(pr,1.5)); el=np.hypot((T.x-(243 if s=='R' else 562))/33,(T.y-436)/30); m=np.maximum(m,np.clip((1-el)*20,0,1)); z=over(c,a1,G(nd.binary_erosion(k>.95,iterations=2).astype(float),1)); h,w=ws.shape[:2]; z=np.dstack([np.asarray(Image.fromarray(z[...,i].astype('float32')).resize((w,h),Image.LANCZOS)) for i in range(3)]); o['mup'+s]=cut(z,m)
    k=poly([(150,452),(180,395),(296,395),(290,440),(281,492),(262,560),(252,600),(255,660),(150,690)],.6)*al1; k*=1-G(((r>g*2.2)&(r>90)).astype(float),.8); k*=np.clip((np.maximum(0,33-np.hypot(T.x-243,(T.y-436)*1.1))+np.maximum(0,T.y-436)),0,1); k*=np.clip(35-np.abs((T.x-243)*.991+(T.y-436)*.133),0,1); o['mlow']=cut(ws,k)
    yel=((r>150)&(g>110)&(b<g*.75)|(r+g+b<200)&(np.abs(r-b)<60)&(r+4>b))&(T.y>545)&(T.y<695)&(T.x>505)&(T.x<690)&(poly([(520,548),(536,548),(552,590),(585,612),(640,592),(676,560),(690,570),(690,660),(610,700),(560,695),(515,650),(505,620),(516,580)],0)>.5); L,n=nd.label(nd.binary_closing(yel,iterations=3)); sz=nd.sum(yel,L,range(1,n+1)); yel=nd.binary_fill_holes(L==1+np.argmax(sz)); o['mbunch']=cut(ws,G(nd.binary_opening(yel,iterations=2).astype(float),.8))
    f=o['mf']
    q=load('u_arm_c.png'); q=np.asarray(Image.fromarray(q.astype('uint8')).resize((1152,640))).astype(float); m=np.asarray(C.cutout(Image.fromarray(q.astype('uint8')))).astype(float); q=m[...,:3]; m=m[...,3]/255; sk=(q[...,0]>q[...,2]*1.35)&(m>.9); xx=np.arange(1152)[None]; sk&=(xx<390)|(xx>690); want=np.median(o['mlow'][...,:3][(o['mlow'][...,3]>250)&(o['mlow'][...,0]>o['mlow'][...,2]*1.4)],0); have=np.median(q[sk],0); w=G(((q[...,0]>q[...,2]*1.2)&((xx<390)|(xx>690))).astype(float),2)[...,None]; q=q*(1-w)+q*(want/have)*w; print('arm colour',have,'->',want)
    z=Image.fromarray(np.dstack([q,m*255]).clip(0,255).astype('uint8')).convert('RGBa').resize((round(1152/4*f),round(640/4*f)),Image.LANCZOS).convert('RGBA'); K=P.DETAIL,P.LEAST; P.DETAIL,P.LEAST=6.,.45; t=np.asarray(z).astype(float); i=nd.distance_transform_edt(t[...,3]<250,return_distances=False,return_indices=True); t2=P.calm(t[...,:3][i[0],i[1]],t[...,3]>250,C.K); P.DETAIL,P.LEAST=K; o['marm']=np.dstack([t2,t[...,3]])
    q=np.asarray(C.cutout(Image.fromarray(load('u_ban_b.png').astype('uint8')))); o['mban']=np.asarray(Image.fromarray(q).convert('RGBa').resize((round(960*.2*f),round(640*.2*f)),Image.LANCZOS).convert('RGBA')).astype(float)
    # Sarra: the chest painted, but plain
    a=load('c_sarra_y.png'); e=load('e_splate.png'); u=np.asarray(Image.open(W+'u_splate_a.png').convert('RGB').resize((832,1088),Image.LANCZOS)).astype(float); A0=np.asarray(C.cutout(Image.fromarray(a.astype('uint8')))).astype(float)
    pu=lambda q:(q[...,2]>q[...,1]*1.5); 
    for c in ([(170,334),(186,340),(204,345),(226,349)],[(474,346),(482,338),(493,327),(505,318),(519,310)]): e=over(e,np.array((158,92,40.)),line(c,8)); e=over(e,np.array((206,150,70.)),line([(q,z-2) for q,z in c],2.5)*.8)
    w=G((pu(e)&pu(u)&(T.y>262)&(T.y<384)).astype(float),1.5)*.6; e2=over(e,u,w); al=np.asarray(C.cutout(Image.fromarray(e2.clip(0,255).astype('uint8')))).astype(float); m=al[...,3]/255; m*=1-((T.x>442)&(T.y>356)&(T.y<422)); m*=1-poly([(96,352),(222,362),(228,384),(232,420),(96,440)],1)*(~((e[...,1]>e[...,0]*1.4)&(np.abs(e-GR).max(2)>40))); m*=1-poly([(436,356),(480,354),(524,316),(560,312),(560,405),(436,405)],1)*(~((e[...,1]>e[...,0]*1.4)&(np.abs(e-GR).max(2)>40))&(T.x>430)); L,n=nd.label(m>.3); sz=nd.sum(m>.3,L,range(1,n+1)); m=np.where(np.isin(L,1+np.nonzero(sz>3000)[0]),m,0)
    o['sbody'],o['sf']=soft(al[...,:3],'sarra',m); q,pm=T.pipes(a); ws,_=soft(a,'sarra',A0[...,3]/255); wq,_=soft(over(a,q,pm),'sarra',np.maximum(A0[...,3]/255,pm))
    for s,P1,(cx,cy),st in (('R',T.LFORE,(203,373),[(170,336),(186,342),(224,349),(236,360),(232,392),(205,406),(185,410),(176,401),(173,375)]),('L',T.RFORE,(508,364),[(474,346),(490,330),(516,311),(524,325),(532,340),(533,358),(544,378),(542,391),(528,398),(505,395),(482,386),(474,366)])):
        k=poly(P1,.7); up=[(180,300),(232,310),(236,360),(170,350)] if s=='R' else [(462,320),(505,285),(530,340),(474,366)]; kn=(poly(st,.0)>.9)&(T.y>(352 if s=='R' else 345-(T.x-478)*.75)+9); kn=nd.binary_erosion(kn,iterations=3); wc=np.dstack([np.asarray(Image.fromarray(ws[...,i].astype('float32')).resize((832,1088),Image.BICUBIC)) for i in range(3)]); sm=fill(wc,kn); z=over(sm,wc,G(kn.astype(float),1)); h,w=ws.shape[:2]; z=np.dstack([np.asarray(Image.fromarray(z[...,i].astype('float32')).resize((w,h),Image.LANCZOS)) for i in range(3)]); o['sstub'+s]=cut(z,np.maximum(poly(st,.7),poly(up,2)))
        i=nd.distance_transform_edt(~nd.binary_erosion(poly(P1,0)>.5,iterations=5),return_distances=False,return_indices=True); wc=wc[i[0],i[1]]; wf=np.dstack([np.asarray(Image.fromarray(wc[...,i].astype('float32')).resize((w,h),Image.LANCZOS)) for i in range(3)]); d=np.hypot(T.x-cx,T.y-cy); away=(T.x>cx) if s=='R' else (T.x<cx); away2=np.where(away,1,np.clip((30-d),0,1)); o['sfore'+s]=cut(wf,k*away2)
    o['spipes']=cut(wq,pm); np.savez(W+'z_parts.npz',**o); print('scales',o['mf'],o['sf'])
def put(dst,im,M,t):
    """im (its own pixels) laid on dst (premultiplied, canvas pixels times the scale): place = M @ place in im + t."""
    if abs(M-np.eye(2)).max()<1e-9:
        x0,y0=np.round(t).astype(int); h,w=im.shape[:2]; al=im[...,3:]/255; d=dst[y0:y0+h,x0:x0+w]; q=np.dstack([im[...,:3]*al,al])[:d.shape[0],:d.shape[1]]; d[:]=q+d*(1-q[...,3:]); return
    h,w=im.shape[:2]; c=np.array([[0,0],[w,0],[0,h],[w,h]],float)@M.T+t; x0,y0=np.floor(c.min(0)).astype(int); x1,y1=np.ceil(c.max(0)).astype(int); x0,y0=max(0,x0),max(0,y0); x1,y1=min(dst.shape[1],x1),min(dst.shape[0],y1)
    if x0>=x1 or y0>=y1: return
    yy,xx=np.mgrid[y0:y1,x0:x1]; I=np.linalg.inv(M); q=np.stack([xx-t[0],yy-t[1]],-1)@I.T; co=[q[...,1],q[...,0]]; al=im[...,3]/255; pre=np.dstack([im[...,:3]*al[...,None],al]); s=np.dstack([nd.map_coordinates(pre[...,i],co,order=3,cval=0,prefilter=True) for i in range(4)]); s=s.clip(0,255); s[...,3]=s[...,3].clip(0,1); d=dst[y0:y1,x0:x1]; d[:]=s+d*(1-s[...,3:])
def rot(g): c,s=np.cos(g),np.sin(g); return np.array([[c,-s],[s,c]])
def ang(v): return np.arctan2(v[1],v[0])
def along(g0,g1,k): return rot(g1)@np.diag([k,1])@rot(-g0)      # from direction g0 to g1, k times as long
def smooth(t): t=np.clip(t,0,1); return t*t*(3-2*t)
def nod(im,f,g,shift,pivot,y0,y1,leg=None):
    """The head (above y0, fading out to y1) turned by g about the neck and moved; leg = angle of the hanging shin."""
    h,w=im.shape[:2]; yy,xx=np.mgrid[0:h,0:w]/f; k=smooth((y1-yy)/(y1-y0)); c,s=np.cos(-g*k),np.sin(-g*k); dx,dy=xx-pivot[0]-shift[0]*k,yy-pivot[1]-shift[1]*k; X=pivot[0]+c*dx-s*dy; Y=pivot[1]+s*dx+c*dy
    if leg: k2=smooth((yy-480)/170)*np.where(xx<300,1,0); c,s=np.cos(-leg*k2),np.sin(-leg*k2); dx,dy=xx-245,yy-500; on=(k2>0); X=np.where(on,245+c*dx-s*dy,X); Y=np.where(on,np.where((X>297)&(yy>530),-99,500+s*dx+c*dy),Y)
    al=im[...,3]/255; pre=np.dstack([im[...,:3]*al[...,None],al]); o=np.dstack([nd.map_coordinates(pre[...,i],[Y*f,X*f],order=3) for i in range(4)]); o[...,3]=o[...,3].clip(0,1); return np.dstack([(o[...,:3]/np.maximum(o[...,3:],1e-3)).clip(0,255),o[...,3]*255])
class Katta:
    def __init__(self,name): self.name=name; Z=np.load(W+'z_parts.npz'); self.z={k:Z[k] for k in Z.files if k[0]==name[0]}; self.f=float(self.z[name[0]+'f']); self.L=J.limbs(name); self.rest=J.Pose(name,{'marrak':3701,'sarra':3800}[name]); self.q0=J.places(self.rest,self.L,0)
    def lay(self,d,part,M=np.eye(2),pivot=(0,0),to=None):   # part on the canvas: turned about pivot, which goes to `to`
        p=np.array(pivot,float); to=p if to is None else np.array(to,float); put(d,self.z[part],M,((to-M@p)+(OX,OY))*self.f)
    def head(self,P,f,part):
        e=lambda q,n:[J.project(self.name,q.axes(part,n)@np.array(v,float)+q.mv.at[n%q.n,q.i[part],:3])[0,:2] for v in ((0,0,0),(0,0,8))]; a,b=e(self.rest,0),e(P,f); g=ang(b[1]-b[0])-ang(a[1]-a[0]); return (g+np.pi)%(2*np.pi)-np.pi,b[0]-a[0]
    def frame(self,P,f):
        d=np.zeros((round(1388*self.f),round(1032*self.f),4)); return (self.marrak if self.name=='marrak' else self.sarra)(d,P,f)
    def marrak(self,d,P,f):
        q=J.places(P,self.L,f); fore=[]; g,sh=self.head(P,f,'head')
        for s in 'RL':
            S,E,Wr,Tp=q[s]; S0,E0,W0,T0=self.q0[s]; m=along(ang(E0-S0),ang(E-S),max(.55,np.hypot(*(E-S)[:2])/np.hypot(*(E0-S0)[:2]))) ; pe=np.array((243,436.) if s=='R' else (562,436.)); ps=S0[:2]; self.lay(d,'mup'+s,m,ps,S[:2]); e=S[:2]+m@(pe-ps); fore.append((s,e,Wr-E,Tp-Wr,Wr[2],Wr[:2]-e))
        body=nod(self.z['mbody'],self.f,g*.8,sh*.8,(405,235),232,262); put(d,body,np.eye(2),np.array((OX,OY))*self.f)
        items=[(z,'fore',(s,e,v,h,a)) for s,e,v,h,z,a in fore]; still=P.mv.name.startswith('FOLD')
        if True:
            for b in ('BANNANA02','BANNANA04','BANNANA05'): items.append((P.mesh(b,f)[:,2].mean(),'ban',b))
        for z,what,v in sorted(items,key=lambda i:i[0]):
            if what=='ban': self.banana(d,P,f,v)
            else: self.forearm(d,*v,flat=still and f>9)
        return d
    def forearm(self,d,s,e,v,h,aim,flat=False):
        k=np.clip(np.hypot(*v[:2])/153,.42,1.06); g=ang(v); down=abs((g-np.pi/2+np.pi)%(2*np.pi)-np.pi)
        if down<np.radians(33):
            m=along(ang((225-243,570-436.)),g,k)
            if s=='L': m=along(ang((243-225,570-436.)),g,k)@np.diag([-1,1])
            put(d,self.z['mlow'],m,(e-m@np.array((243,436.))+(OX,OY))*self.f); return
        g=ang(aim); k=np.clip(np.hypot(*aim)/135,.42,1.22)
        flip=np.diag([1,-1 if np.cos(g)<0 else 1]); a=self.z['marm']; el=np.array((190/4+3,330/4)); wr=np.array((190/4+127,330/4)); w=a.shape[1]; cut=round(wr[0]*self.f); fo,ha=a.copy(),a.copy(); fo[:,cut+2:]=0; dk=(a[...,0]<a[...,2]*1.3)|(a[...,3]<200); dk[:,cut+round(9*self.f):]=False; i=nd.distance_transform_edt(dk|(np.arange(w)[None]<cut+1),return_distances=False,return_indices=True); ha[...,:3]=a[...,:3][i[0],i[1]]; ha[:,:cut-round(7*self.f)]=0; hy=(np.arange(a.shape[0])/self.f-wr[1])[:,None]; ha[...,3]*=np.where(np.arange(w)[None]<cut+round(9*self.f),np.clip(19-np.abs(hy+1),0,1),1)
        m=rot(g)@np.diag([k,1])@flip; to=e+m@(wr-el); hk=np.clip(np.hypot(*h[:2])/88,.6,1); t=(ang(h)-g+np.pi)%(2*np.pi)-np.pi; t=np.clip(t,-.75,.75); mh=rot(g+t)@np.diag([hk,1])@flip
        if flat or np.sin(g)<-.45: xx=np.arange(w)/self.f*4; ha[...,3]*=np.clip((np.arange(a.shape[0])/self.f*4)[:,None]-np.interp(xx,(770,800,845,900,1000,1040),(246,256,284,298,274,266))[None],0,3)/3
        put(d,ha,mh,(to-mh@wr+(OX,OY))*self.f); put(d,fo,m,(e-m@el+(OX,OY))*self.f)
    def banana(self,d,P,f,b):
        p=P.mesh(b,f)[:,:2]; c=p.mean(0); u,sv,vt=np.linalg.svd(p-c,full_matrices=False); ax=vt[0]; t=(p-c)@ax; ln=t.max()-t.min(); n=np.array((-ax[1],ax[0])); w=(p-c)@n; bend=np.polyfit(t/ln,w,2)[0]; sgn=1 if bend<0 else -1; full=130; k=np.clip(ln/full,.45,1.1)
        # painted: 960*.2 wide, hollow side up, middle at (98,66)
        m=np.stack([ax*k*.92,n*sgn*.92],1); put(d,self.z['mban'],m,(c-m@np.array((97,68.))+(OX,OY))*self.f)
    def sarra(self,d,P,f):
        q=J.places(P,self.L,f); g,sh=self.head(P,f,'Head'); leg=0
        if P.mv.name.startswith('FIDGET_2'):
            s0,s1=(z.mv.at[n%z.n,z.i['rtfoot'],:3] for z,n in ((P,0),(P,f))); a,b=J.project('sarra',s0)[0],J.project('sarra',s1)[0]; leg=-np.arctan2(b[0]-a[0],300.)
        for s,c in (('R',(203,373.)),('L',(508,364.))): self.lay(d,'sstub'+s,np.eye(2),c,np.array(c)+(q[s][1]-self.q0[s][1])[:2]*.6)
        put(d,nod(self.z['sbody'],self.f,.24*np.tanh(g/.24),sh*.8/(1+(np.hypot(*sh)/45)**2)**.5,(350,232),215,268,leg),np.eye(2),np.array((OX,OY))*self.f); T_={}
        for s,c in (('R',(203,373.)),('L',(508,364.))):
            _,E,Wr,Tp=q[s]; _,E0,W0,T0=self.q0[s]; sh2=(E-E0)[:2]*.6; k=np.clip(np.hypot(*(Wr-E)[:2])/np.hypot(*(W0-E0)[:2]),.75,1.15); m=along(ang(W0-E0),ang(Wr-E),k); T_[s]=(m,np.array(c),np.array(c)+sh2)
        a,b=self.rest.mesh('Flute',0)[:,:2],P.mesh('Flute',f)[:,:2]; M=np.linalg.lstsq(np.c_[a,np.ones(len(a))],b,rcond=None)[0].T; B,t=M[:,:2],M[:,2]; u,sv,vt=np.linalg.svd(B); sv=sv.clip(.6,1.05); B=u@np.diag(sv)@vt
        if np.linalg.det(B)<0: B=u@np.diag([sv[0],-sv[1]])@vt
        m,c,to=T_['L']; hand=np.array((412,328.)); mh=M[:,:2]@hand+t; mine=to+m@(hand-c); off=(mine-mh); self.lay(d,'spipes',B,hand,mh+off*.75)
        for s in 'RL': m,c,to=T_[s]; self.lay(d,'sfore'+s,m,c,to)
        return d
def picture(d): return Image.fromarray(np.dstack([d[...,:3]/np.maximum(d[...,3:],1e-3),d[...,3]*255]).clip(0,255).astype('uint8'))
if __name__=='__main__':
    if A[0]=='parts': parts()
    else:
        name,an=A[1],int(A[2]); ev=float(A[3]) if len(A)>3 else 1; k=Katta(name); P=J.Pose(name,an); fr=[round(i*ev) for i in range(int(np.ceil(P.n/ev))) if round(i*ev)<P.n]; os.makedirs(W+'frames',exist_ok=True); I=[]
        for i,f in enumerate(fr): im=picture(k.frame(P,f)); im.save(W+f'frames/{an}-{i}.png'); I.append(im)
        w,h=I[0].size; y0=int((0 if name=='marrak' and an!=3701 else 290)*k.f); w0,w1=int((OX+(90 if name=='sarra' else 60))*k.f),int((OX+(640 if name=='sarra' else 860))*k.f); h1=int((OY+(870 if name=='sarra' else 1060))*k.f); c=min(8,len(I)); o=Image.new('RGB',(c*(w1-w0),((len(I)+c-1)//c)*(h1-y0)),(108,120,140)); dr=ImageDraw.Draw(o)
        for i,im in enumerate(I): q=im.crop((w0,y0,w1,h1)); o.paste(q,(i%c*(w1-w0),i//c*(h1-y0)),q); dr.text((i%c*(w1-w0)+4,i//c*(h1-y0)+2),f'{an} frame {fr[i]}',fill='white',font_size=20)
        o.save(W+f'f_{an}.png'); print(an,P.n,len(I),I[0].size,o.size)
