"""After QFG5's own figures: Ann anew, the guard's belly and scimitar, Julanar's sleeves, the dog on Kokeeno's shield. Run after feet.py"""
W='E:/development/qfg5-demake/build/folk/'; import sys; sys.path[:0]=['E:/development/qfg5-demake/tools']
exec(open(W+'feet.py',encoding='utf-8').read().split("p=Pic('kokeeno')")[0]); import spk,gra
def again(n): p=Pic(n); p.a=np.asarray(Image.open(W+f'f_{n}.png').convert('RGB')).astype(float); p.o=p.a.copy(); return p
p=again('guard'); SK=(196,130,86); T=(34,118,108)
p.shape([(338,430),(494,430),(530,500),(544,580),(520,650),(416,690),(312,650),(288,580),(302,500)],SK,.18)
p.shape([(272,582),(300,618),(350,650),(416,664),(482,650),(532,618),(560,582),(562,640),(540,690),(480,716),(416,726),(352,716),(292,690),(270,640)],T,.25)
p.back(lambda r,g,b:(np.abs(r-108)+np.abs(g-132)+np.abs(b-96)>60)&(r>b+45),(290,330,545,470))   # arms before the belly
p.line([(416,556),(416,566)],(120,74,48),6)
p.shape([(408,436),(426,436),(427,520),(407,520)],(58,44,36),.2,1); p.shape([(372,512),(460,512),(464,528),(368,528)],(96,84,60),.3,1)
p.shape([(402,526),(430,526),(440,640),(462,780),(470,880),(452,960),(420,1022),(410,960),(404,860),(400,700)],(158,162,168),.3,2); p.line([(418,540),(426,700),(438,860),(430,970)],(108,112,120),4); p.save((262,425,600,1088))
p=again('julanar'); r,g,b=(p.a[...,i] for i in range(3)); green=(g>r+12)&(g>b+8)&(np.abs(p.a-np.array([108,132,96.])).max(2)>14); m=np.zeros(r.shape,bool)
for f in (lambda x:x,lambda x:814-x):
    q=Image.new('L',(832,1088)); ImageDraw.Draw(q).polygon([(f(x),y) for x,y in ((250,300),(338,290),(346,420),(334,560),(262,570),(250,440))],fill=255); m|=np.asarray(q)>0
m=nd.gaussian_filter((m&green).astype(float),1.5)[...,None]; l=p.a.mean(2,keepdims=True); p.a=p.a*(1-m)+m*np.clip(l*1.25+95,90,235)*np.array((1,.985,.94)); p.save((235,280,590,1088))
p=again('kokeeno'); D=(206,200,186)
p.shape([(330,486),(346,470),(360,464),(366,450),(374,466),(380,482),(378,502),(388,526),(398,556),(400,592),(372,594),(374,574),(366,560),(364,594),(350,594),(354,556),(350,524),(356,500),(346,492),(332,494)],D,.12,1); p.line([(398,588),(410,578),(408,560)],D,5); p.line([(374,556),(378,574),(374,590)],(130,126,118),3); p.ellipse=None
p.save((296,400,590,1088))
p=Pic('ann'); p.a[:]=np.array((108,132,96.)); SK=(214,160,120); WH=(222,218,206); GR=(28,100,62); RE=(178,24,32)
def both(q,c,li=.2,n=3):
    for f in (1,-1): p.shape([(416+f*x*4,44+(y-585)*4.03) for x,y in q],c,li,n)
one=lambda q,c,li=.2,n=3:p.shape([(416+x*4,44+(y-585)*4.03) for x,y in q],c,li,n)
both([(-34,752),(-9,752),(-10,778),(-15,800),(-16,822),(-30,822),(-36,798),(-38,774)],SK); both([(-34,814),(-14,814),(-11,826),(-12,833),(-44,833),(-42,826)],RE)
both([(-54,682),(-38,682),(-40,712),(-46,734),(-44,752),(-52,762),(-62,756),(-62,734),(-58,712)],SK)
one([(-30,700),(30,700),(44,728),(54,756),(-54,756),(-44,728)],WH); one([(-26,700),(26,700),(42,726),(51,751),(-51,751),(-42,726)],GR,.3); one([(-18,704),(18,704),(24,730),(20,742),(-20,742),(-24,730)],WH,.12)
one([(-34,648),(34,648),(33,680),(26,704),(-26,704),(-33,680)],WH); both([(-52,654),(-34,646),(-28,664),(-34,690),(-54,692),(-62,676)],WH); one([(-27,699),(27,699),(27,708),(-27,708)],(34,30,30),.2,1); one([(-14,636),(14,636),(18,656),(0,664),(-18,656)],SK,.1)
for x in (-12,0,12): p.line([(416+x*4,790-300+130),(416+x*4.6,700)],(196,192,182),3)
im=gra.frames(spk.Spk(spk.DEFAULT_DATA+r'\CDN.SPK').read('GRA/100052.GRA'))[0][0].convert('RGBA'); a=np.asarray(im).copy(); a[(a[...,2]>200)&(a[...,0]<60)&(a[...,1]<60),3]=0; ys=np.where(a[...,3].any(1))[0]; a[int(ys[0]+np.ptp(ys)*.9):,:,3]=0; im=Image.fromarray(a); im=im.crop(im.getbbox()); H=262; im=im.convert('RGBa').resize((round(im.width/im.height*H),H),Image.BICUBIC).convert('RGBA')
o=Image.fromarray(p.a.clip(0,255).astype('uint8')).convert('RGBA'); o.alpha_composite(im,(416-im.width//2,40)); p.a=np.asarray(o.convert('RGB')).astype(float); p.save()
o=Image.new('RGB',(1890,612))
for j,n in enumerate(('guard','julanar','kokeeno','ann')): o.paste(Image.open(W+f'f_{n}.png').resize((468,612),1),(j*472,0))
o.save(W+'look.png')
