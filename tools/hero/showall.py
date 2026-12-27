"""python build/hero/showall.py: the hero's frames as they are in the game now, one row for each direction -> build/hero_*.png"""
import glob,re,os; from PIL import Image,ImageDraw,ImageFont
G=(108,132,96); F=ImageFont.truetype('arial.ttf',26); D={0:'side',2:'front',3:'back',4:'diagonal front',6:'diagonal back'}
def rows(v): 
    r={}
    for p in glob.glob(f'dist/hero/{v}-*.png'):
        m=re.fullmatch(re.escape(v)+r'-(\d+)-(\d+)\.png',os.path.basename(p))
        if m: r.setdefault(int(m[1]),[]).append((int(m[2]),p))
    return [(l,[p for _,p in sorted(x)]) for l,x in sorted(r.items())]
def page(out,views,H=300,tight=False):
    cut=lambda i:i.crop(i.getbbox()) if tight else i
    R=[(n[l] if isinstance(n,dict) else f'{n}, {D.get(l,l)}',[cut(Image.open(p).convert('RGBA')) for p in ps]) for v,n in views for l,ps in rows(v) if not isinstance(n,dict) or l in n]
    if tight=='row': R=[(R[0][0],[i for _,x in R for i in x])]
    k=H/max(i.height for _,x in R for i in x); R=[(n,[i.resize((max(1,round(i.width*k)),max(1,round(i.height*k))),1) for i in x]) for n,x in R]
    W=max(sum(i.width+16 for i in x) for _,x in R)+20; o=Image.new('RGB',(max(W,420),sum(max(i.height for i in x)+44 for _,x in R)+10),G); d=ImageDraw.Draw(o); y=6
    for n,x in R:
        d.text((10,y),n,fill='white',font=F); h=max(i.height for i in x); X=10
        for i in x: o.paste(i,(X,y+34+h-i.height),i); X+=i.width+16
        y+=h+44
    o.save(out); print(out,o.size)
page('build/hero_stand.png',[('3-5',{0:'Standing: side, front, back, diagonal front, diagonal back',2:'',3:'',4:'',6:''})],420,'row')
page('build/hero_walk.png',[('3-0','Walking')]); page('build/hero_run.png',[('3-1','Running'),('3-2','Sneaking')])
page('build/hero_battle.png',[('3-23',{0:'Sword and shield: ready',1:'Sword and shield: loop 1',2:'Sword and shield: loop 2'}),('3-26',{0:'Sword and shield: view 26, loop 0',1:'Sword and shield: view 26, loop 1'}),('3-24',{0:'Dagger: ready',1:'Dagger: loop 1',2:'Dagger: loop 2'}),('3-27',{0:'Dagger: view 27, loop 0',1:'Dagger: view 27, loop 1'})],260)
page('build/hero_swim.png',[('5-0',{0:'Swimming and flying (the game turns him flat)',1:'With spear',2:'With trident',3:'With dagger'})],420,True)
