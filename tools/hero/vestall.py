"""Buckle, leather and shoulder gap in the right order, always from the untouched copies: python build/hero/vestall.py"""
import glob,os,shutil,subprocess,sys
B='build/hero/'; O='art/hero/'; f=lambda p:sorted(os.path.basename(x) for x in glob.glob(p))
for d in ('before_gap','before_vest','before_buckle'):                       # back to the state before the first of them
    for n in f(B+d+'/*.png'): shutil.copy(B+d+'/'+n,O+n)
for n in f(B+'before_gap/*.png')+f(B+'before_vest/*.png'):
    for d in ('before_gap/','before_vest/'):
        if os.path.exists(B+d+n): os.remove(B+d+n)
def together(jobs):                                                            # parts that do not share frames, side by side
    ps=[subprocess.Popen([sys.executable,*j]) for j in jobs]; bad=[p.wait() for p in ps]
    if any(bad): sys.exit('failed')
together([[B+'unbuckle.py','part',str(i),'4'] for i in range(4)])
import re; ks=[n[:-4] for n in f(O+'*.png') if re.match(r'(3-[01245]|4-49)-\d+-\d+\.png$',n)]
for k in ks: shutil.copy(O+k+'.png',B+'before_vest/'+k+'.png')                     # all at once: the parts look at each other's frames
together([[B+'vestsmooth.py',*ks[i::5]] for i in range(5)])
together([[B+'neckgap.py']])
