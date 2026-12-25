"""Where the joints of QFG5's figure are on our painting's canvas (832x1088), frame by frame."""
import sys; R='E:/development/qfg5-demake/'; sys.path[:0]=[R+'tools']
import numpy as np, model3d as M
WHO={'marrak':(37,26,15.29,416),'sarra':(38,24,15.46,373.3)}   # model, turn, pixels to a unit, middle
def project(name,p):
    _,turn,s,mid=WHO[name]; p=np.atleast_2d(p); c,q=np.cos(np.radians(turn+90)),np.sin(np.radians(turn+90)); cd,sd=np.cos(np.radians(8)),np.sin(np.radians(8))
    x,near,z=-c*p[:,0]+q*p[:,1],c*p[:,1]+q*p[:,0],p[:,2]; return np.stack([mid+x*s,1088-(z*cd-near*sd+3)*s,near*s],1)
class Pose:
    def __init__(self,name,anim): self.name=name; self.md=M.Model(WHO[name][0]); self.mv=M.Moves(anim); self.n=self.mv.frames; self.i={p[0]:k for k,p in enumerate(self.md.parts)}
    def joint(self,part,f): return project(self.name,self.mv.at[f%self.n,self.i[part],:3])[0]
    def mesh(self,part,f): a=self.mv.at[f%self.n,self.i[part]]; return project(self.name,self.md.parts[self.i[part]][1]@a[3:].reshape(3,3).T+a[:3])
    def axes(self,part,f): return self.mv.at[f%self.n,self.i[part],3:].reshape(3,3)
ANIMS={'marrak':(3700,3701,3702),'sarra':(3800,3801,3802,3803,3804,3805,3806)}
def meeting(name,A,B):
    """The point where two parts turn about each other: where it is in the first and in the second one's own measure."""
    rows,rhs=[],[]
    for an in ANIMS[name]:
        P=Pose(name,an)
        for f in range(P.n):
            a,b=P.mv.at[f,P.i[A]],P.mv.at[f,P.i[B]]; rows.append(np.hstack([a[3:].reshape(3,3),-b[3:].reshape(3,3)])); rhs.append(b[:3]-a[:3])
    # a joint that hardly turns is not settled by this: held then near the place where the two meshes are closest
    va,vb=(P.md.parts[P.i[q]][1] for q in (A,B)); wa,wb=(v@P.axes(q,0).T+P.mv.at[0,P.i[q],:3] for v,q in ((va,A),(vb,B))); d=np.linalg.norm(wa[:,None]-wb[None],axis=2); ia=np.argsort(d.min(1))[:6]; ib=np.argsort(d.min(0))[:6]; g=np.r_[va[ia].mean(0),vb[ib].mean(0)]
    k=.35; r=np.linalg.lstsq(np.vstack(rows+[np.eye(6)*k*len(rows)**.5]),np.concatenate(rhs+[g*k*len(rows)**.5]),rcond=None)[0]; e=np.vstack(rows)@r-np.concatenate(rhs); return r[:3],r[3:],np.abs(e).max()
LIMBS={'marrak':{'R':('chest','armR','4armR','handR'),'L':('chest','armL','4armL','handL')},'sarra':{'R':('torso','r up arm','r low arm','l hand'),'L':('torso','l up arm','l low arm','r hand')}}     # her hands have each other's names
def limbs(name):
    o={}
    for s,(c,u,l,h) in LIMBS[name].items():
        sh=meeting(name,c,u); el=meeting(name,u,l); wr=meeting(name,l,h); P=Pose(name,ANIMS[name][0]); v=P.md.parts[P.i[h]][1]; tip=v[np.argsort(-np.linalg.norm(v-wr[1],axis=1))[:5]].mean(0); o[s]=((u,sh[1]),(l,el[1]),(h,wr[1]),(h,tip)); print(name,s,'misfit %.2f %.2f %.2f'%(sh[2],el[2],wr[2]))
    return o
def places(P,L,f):
    """Shoulder, elbow, wrist, fingertips on the canvas."""
    return {s:np.array([project(P.name,P.axes(q,f)@v+P.mv.at[f%P.n,P.i[q],:3])[0] for q,v in j]) for s,j in L.items()}
if __name__=='__main__':
    from PIL import Image,ImageDraw
    from posepage import rend
    o=Image.new('RGB',(832*5,1088*2)); k=0
    for name,shots in (('sarra',((3800,0),(3802,0),(3804,4),(3804,17),(3805,28))),('marrak',((3702,0),(3702,8),(3701,0),(3701,19),(3700,14)))):
        L=limbs(name); _,t,s,mid=WHO[name]
        for an,f in shots:
            im=rend(WHO[name][0],an,f,t,s,(-mid/s,-3,(832-mid)/s,1088/s-3)); d=ImageDraw.Draw(im); P=Pose(name,an)
            for side,j in places(P,L,f).items(): d.line([tuple(q[:2]) for q in j],fill='white',width=5); [d.ellipse((q[0]-8,q[1]-8,q[0]+8,q[1]+8),fill='blue') for q in j]
            o.paste(im,(832*(k%5),1088*(k//5))); k+=1
    o.resize((1900,994)).save('look.png')
