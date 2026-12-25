import sys,json; sys.path[:0]=['build/hero']
import src,legs; from PIL import Image
VP=json.load(open('build/hero/varplan.json'))
def big(k,sx,sy,w,h):
    """A battle cel with whole trousers that run on past its foot."""
    im,s=legs.legs(k); m=3; f=Image.new('RGB',(im.width+2*m,im.height+2*m),src.GREEN); f.paste(im,(m,m),im)
    if s:
        row=im.crop((0,im.height-1,im.width,im.height))
        for i in range(m): f.paste(row,(m,m+im.height+i),row)
    return f.resize((w,h),Image.BICUBIC)
if __name__=='__main__':
    for nm,fr,sx,sy in VP:
        o=Image.new('RGB',(1344,768),src.GREEN)
        for k,x,y,w,h in fr: o.paste(big(tuple(k),sx,sy,w,h) if nm=='v_fight' else src.soft(src.split(src.cel(*k)),sx,sy,3,src.GREEN).resize((w,h)),(x,y))
        o.save(f'build/hero/sheets/{nm}_t.png')
    s=open('build/hero/paintrep.py',encoding='utf-8').read()
    for a,b in [("plain brown leather vest over white shirt","sleeveless brown leather armour jerkin of thick stiff hide over white shirt"),('tall black boots, "','"'),("poses of the same \"+CL+\"glowing","poses of the same \"+CL+\"seen from the thighs up, glowing"),("full body, several poses of the same \"+CL+Z","full body, several poses of the same \"+CL+\"tall black boots, \"+Z"),('NEG=enc("gloves','NG={k:enc(b+"gloves'),('beard, frame, border")\n','beard, frame, border") for k,b in (("v_room",""),("v_fight","boots, shoes, feet, socks, knees, "))}\n')]:
        assert s.count(a)==1,a; s=s.replace(a,b)
    s=s.replace('plain grey background','plain olive green background')
    i=s.index("for n,(d,seed"); open('build/hero/painttest.py','w',encoding='utf-8').write(s[:i]+"""for sh in ('v_fight','v_room'):
    NEG=NG[sh]; a=np.asarray(Image.open(f'{R}sheets/{sh}_t.png').convert('RGB')); big=sh=='v_fight'
    for n,(d,e,k,r) in ({'7':(.48,.4,.6,14)} if big else {'7':(.42,.6,.65,7),'8':(.36,.6,.65,7)}).items(): Image.fromarray(lock(run(a,enc(T[sh]),d,6,edge=e),a,k,r)).save(f'{R}raw/{sh}_{n}.png')
""")
