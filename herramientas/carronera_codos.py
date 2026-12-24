import sys; sys.path.insert(0,'/home/claude/feralwars/herramientas')
import numpy as np, math
from concurrent.futures import ProcessPoolExecutor
from estudio import Escena
G=sys.argv[1]; LIMI=float(sys.argv[2]) if len(sys.argv)>2 else 70
PZ=('BrazoD','BrazoI','AntebrazoD','AntebrazoI','ManoD','ManoI','MusloD','MusloI','PiernaD','PiernaI','PieD','PieI','Cabeza','Pecho','Cadera','Cuchilla','Tizon','HombreraD','HombreraI','Olla')
E=None
def una(c):
    global E
    E=E or Escena(G); ix={n['name']:i for i,n in enumerate(E.nodos) if n['name'] in PZ}; T=E.anims[c][1]; o=[]; A=None
    for f in range(int(T*30)+1):
        m=E.pose(c,f/30); B={}
        for n,i in ix.items():
            M=np.asarray(m[i])[:3,:3]; k=np.linalg.norm(M[:,0])
            if k<.05: continue
            B[n]=M/k
        if A:
            for n in B:
                if n in A:
                    a=math.degrees(math.acos(max(-1,min(1,(np.trace(A[n].T@B[n])-1)/2))))
                    if a>LIMI: o.append((round(f/30,2),n,round(a)))
        A=B
    return c,o
if __name__=='__main__':
    e=Escena(G)
    with ProcessPoolExecutor(4) as x:
        for c,o in x.map(una,list(e.anims)): print(c, ' '.join(f'{t}:{n}:{a}' for t,n,a in o)[:420] or 'ok')
