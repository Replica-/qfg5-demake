"""Guides for the walk of the townspeople: 4 frames on a sheet of 1536x1024 -> ComfyUI/input/walk_<model>_<side|front|back>_<0|1>.png. walk1.py models.."""
import sys; A=[int(a) for a in sys.argv[1:]]; sys.path[:0]=['tools','build/folk']
import numpy as np, model3d as M; from PIL import Image
I='C:/development/ComfyUI_windows_portable/ComfyUI/input/'; ANIM={70:7003,71:7103,73:7303,103:10304,104:10404,105:10504,113:11302}
TURN={'side':270,'front':180,'back':0}; HIGH=760; KEY=(50,225,70); BLUE=(105,113)      # BLUE: who wears green as bright as the ground stands on a blue one, (50,70,225)
ground=lambda m: (50,70,225) if m in BLUE else KEY
def frames(m):   # the first frames only lead into the walk: eight evenly spaced ones of the part that repeats itself
    md=M.Model(m); mv=M.Moves(ANIM[m]); P=[np.concatenate(M.points(md,mv,f)) for f in range(mv.frames)]; best=min((np.abs(P[a]-P[b]).mean(),-(b-a),a,b) for a in range(3,mv.frames-17) for b in range(a+17,mv.frames-1)); _,_,a,b=best; print('repeats',a,b,'off by %.2f'%best[0]); return mv,[round(a+i*(b-a)/8) for i in range(8)]
def one(md,mv,f,turn,high):   # drawn with his own point in the middle of 384x1024, 60 above the lower edge
    w=M.points(md,mv,f); D=(turn-180)%360; c=np.radians(D+90); e=np.concatenate(w); k=HIGH/high
    b=(-192/k,-60/k,192/k,964/k); q=M.draw(md,w,D,k,b); q=q[0] if isinstance(q,tuple) else q; return Image.fromarray(q.clip(0,255).astype('uint8')).convert('RGBA')
if __name__=='__main__':
    for m in A:
        md=M.Model(m); mv,F=frames(m); high=np.ptp(np.concatenate(M.points(md,M.Moves(m*100),0))[:,2])
        for v,t in TURN.items():
            for h in (0,1):
                o=Image.new('RGB',(1536,1024),ground(m))
                for i in range(4): im=one(md,mv,F[h*4+i],t,high); o.paste(im,(i*384+(384-im.width)//2,1024-im.height),im)
                o.save(I+f'walk_{m}_{v}_{h}.png')
        print(m,mv.frames,F,im.size,flush=True)
