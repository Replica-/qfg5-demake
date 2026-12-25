"""Writes paintfull.py: every body sheet of plan3.json. Settings of the walking poses come from the command line: denoise edge lock radius."""
import sys
s=open('build/hero/painttest.py',encoding='utf-8').read(); i=s.index("for sh in ('v_fight'"); d,e,k,r=sys.argv[1:5]
open('build/hero/paintfull.py','w',encoding='utf-8').write(s[:i]+f'''
CLB=CL+"tall black boots, "; G="gouache painting, 1990s adventure game character sheet, "
TT={{'sword':T['v_fight'],'bare':T['v_fight'].replace("glowing light blue sword and wooden shield with golden rim, ","holding a short glowing light blue dagger, "),
    'walk':T['v_room'],'rest':G+"full body, many different action poses of the same "+CLB+Z,'pose':G+"full body, heroic poses of the same "+CLB+Z,'g4':G+"full body, fencing poses with steel sword and steel shield, of the same "+CLB+Z}}
TT={{k:enc(v.replace("grey background","olive green background")) for k,v in TT.items()}}; import time; t0=time.time()
for nm,fr,sx,sy in json.load(open(R+'plan3.json'))['bodies']:
    tag=nm.split('_')[1]; big=tag in('sword','bare'); f=f'{{R}}cels/{{nm}}.png'
    if os.path.exists(f) or ONLY and tag not in ONLY: continue
    NEG=NG['v_fight' if big else 'v_room']; a=np.asarray(Image.open(f'{{R}}sheets/{{nm}}.png').convert('RGB')); D,E,K,Q=(.48,.4,.6,14) if big else ({d},{e},{k},{r})
    Image.fromarray(lock(run(a,TT[tag],D,6,edge=E),a,K,Q)).save(f); print(nm,round(time.time()-t0),flush=True)
''')
