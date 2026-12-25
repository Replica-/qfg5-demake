import sys; from PIL import Image,ImageDraw
K=sys.argv[2:]; S=Image.new('RGB',(1880,450*((len(K)+3)//4)),(74,86,104)); d=ImageDraw.Draw(S)
for i,k in enumerate(K): a=Image.open(f'art/hero/3-{k}.png').convert('RGBA'); a.thumbnail((465,445)); S.paste(a,(i%4*470,i//4*450),a); d.text((i%4*470,i//4*450),k,fill='yellow')
S.save(sys.argv[1])
