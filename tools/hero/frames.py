"""Every hero cel the game uses: (game, view, loop, cel), mirrored loops counted once."""
import re,sys; sys.path[:0]=['tools','build/chooser','build/buttons']
import sci
G={3:sci.Game(r'D:\Games\Quest for Glory 3'),4:sci.Game(r'D:\Games\Quest for Glory 4')}
BASE={k:sci.palette(g.read(sci.PALETTE,999)) for k,g in G.items()}
_v={}
def view(g,n):
    if (g,n) not in _v:
        d=G[g].read(0,n); po,L=sci.view(d,G[g].sci32); _v[g,n]=(sci.palette(d[po:],BASE[g]) if po else BASE[g],L)
    return _v[g,n]
def used():
    U={}
    for l in open('src/sprites.txt',encoding='utf-8'):
        m=re.match(r'10\s+(\S+)\s+(?:(\d):)?(\d+)\s+([\dm,]+)(.*)',l.split('#')[0].strip())
        if not m: continue
        g=int(m[2] or 4); n=int(m[3])
        if 'swim' in m[5]: continue
        for lp in m[4].split(','): U.setdefault((g,n),set()).add(int(lp.replace('m','')))
    for n in(23,24,26,27,28,43): U.setdefault((3,n),set()).update(range(len(view(3,n)[1])) if n!=43 else [0])
    return U
if __name__=='__main__':
    tot=0
    for (g,n),ls in sorted(used().items()):
        L=view(g,n)[1]; r=[]
        for l in sorted(ls):
            if l>=len(L): r.append(f'{l}:?'); continue
            m,cs=L[l]; r.append(f'{l}{"m" if m else ""}:{len(cs)}x{max(c[0] for c in cs)}x{max(c[1] for c in cs)}'); tot+=0 if m else len(cs)
        print(g,n,' '.join(r))
    print('cels',tot)
