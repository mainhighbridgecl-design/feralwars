import sys, numpy as np
sys.path.insert(0,'/home/claude/gatos-vs-perros/herramientas')
import revisar_movimiento as R
G=R.Glb(sys.argv[1])
for a in sys.argv[2:]:
    cl,n,t0,t1=a.split(':'); cl=cl if cl in G.clips else cl+'_loop'; t,P=G.mundo(cl); i=G.nom.index(n)
    print(cl,n)
    for k in range(len(t)):
        if float(t0)<=t[k]<=float(t1): print('  %.3f'%t[k], np.round(P[k,i,0],3).tolist(), 'eje', np.round((P[k,i,1]-P[k,i,0])/.05,2).tolist())
