import sys,json; sys.path[:0]=['build/hero']; import src; from PIL import Image
U=json.load(open('build/hero/plan.json'))['use']; C=384; g=Image.new('RGB',(768,768),src.BG)
for i,c in enumerate(('0:4:0','0:3:0','0:6:0','2:6:0')):
    k=(3,*map(int,c.split(':'))); u=U['3:'+c]; im=src.cel(*k); s=C/14; f=src.soft(im,s,s*1.2,3); x=round((u[1]-.5+3)*s); y=round((u[2]-.2+3)*s*1.2)
    p=Image.new('RGB',(f.width+800,f.height+800),src.BG); p.paste(f,(400,400)); g.paste(p.crop((400+x,400+y,400+x+C,400+y+C)),(i%2*C,i//2*C))
g.save('build/hero/st/heads_soft.png')
t=open('build/hero/paintst.py',encoding='utf-8').read(); i=t.index('ga=np.asarray(Image.open(S+')
t=t[:i]+'''ga=np.asarray(Image.open(S+'heads_soft.png'))
HB=enc("gouache painting, 1990s Sierra adventure game VGA portrait, four heads of the same young blond hero man, first turned three quarters to the right, the others seen from behind, only the back of the head, thick shaggy tousled golden hair, full and layered, wavy locks covering the ears and the nape of the neck, strong jaw, calm determined face, clean shaven, tanned skin, open white collar, plain grey background, crisp edges, visible brush strokes, painterly")
for n,d,seed,refs in (('g',.46,6,[('q3s',.5)]),('g',.54,6,[('g',.4),('q3s',.25)]),('g',.54,11,[('g',.4),('q3s',.25)]),('5',.6,6,[('user',.45),('q3b',.2)])):
    Image.fromarray(lock(run(ga,HB,d,seed,edge=.3,face=refs),ga,.55,24)).save(f'{S}soft_{n}_{int(d*100)}_{seed}.png'); print('heads',n,d,flush=True)
'''
open('build/hero/paintst2.py','w',encoding='utf-8').write(t)
p='build/hero/assemble.py'; t=open(p,encoding='utf-8').read()
a="        if skin[o][ring].mean()>.3: a[o]=np.where(m,1,a[o])\n    return a"
b="        if skin[o][ring].mean()>.3: a[o]=np.where(m,1,a[o])\n    s=(a>.9)&(r>g+18); q=max(3,round(a.shape[1]*.075)); shut=nd.binary_closing(np.pad(s,q),np.ones((1,q)))[q:-q,q:-q]&(a<.97)&(nd.gaussian_filter(skin.astype(float),a.shape[1]*.02)>.22)   # an eye at the edge of the face\n    a[nd.binary_dilation(shut)&(a<.97)&(nd.gaussian_filter(skin.astype(float),a.shape[1]*.02)>.22)&nd.binary_closing(np.pad(a>.9,q),np.ones((1,q+4)))[q:-q,q:-q]]=1\n    return a"
assert t.count(a)==1; open(p,'w',encoding='utf-8').write(t.replace(a,b))
