"""The people still in 3D, as guides for klein: QFG5's own figure on green, large, at three quarters. rest1.py -> ComfyUI/input/rest_<model>.png"""
import sys; sys.path[:0]=['tools','build/folk']
t=open('build/folk/versus.py',encoding='utf-8').read(); exec(t[:t.index("P=[(46")])
TURN={}
def guide(m,anim=None,turn=205):
    im=view(m,anim or m*100,turn,960); k=min(960/im.height,760/im.width); im=im.resize((round(im.width*k),round(im.height*k)),Image.LANCZOS)
    o=Image.new('RGB',(832,1088),(108,132,96)); o.paste(im,((832-im.width)//2,1040-im.height),im); return o
if __name__=='__main__':
    for m in [35,36,39,40,41,48,56,59,60,61,65,67,70,71,73,103,104,105,113]: guide(m).save('C:/development/ComfyUI_windows_portable/ComfyUI/input/rest_%d.png'%m)
