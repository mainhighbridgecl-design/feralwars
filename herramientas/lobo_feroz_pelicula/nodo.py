"""nodo.py modelo.glb Clip t Nodo[,Nodo] : dónde está y hacia dónde miran sus ejes (x, y, z) en medidas del mundo"""
import sys, numpy as np
sys.path.insert(0,'/home/claude/gatos-vs-perros/herramientas')
import revisar_movimiento as R
G=R.Glb(sys.argv[1]); cl=sys.argv[2]; cl=cl if cl in G.clips else cl+'_loop'; tt=float(sys.argv[3]); a=G.clips[cl]; T={}
for c in a['channels']:
    sm=a['samplers'][c['sampler']]; u=G.ac(sm['input'])[:,0]; v=G.ac(sm['output']).astype(float); f=float(np.interp(tt,u,np.arange(len(u)))); i=min(len(u)-1,int(f)); j=min(len(u)-1,i+1); w=v[j]*(-1 if c['target']['path']=='rotation' and np.dot(v[i],v[j])<0 else 1); T.setdefault(c['target']['node'],{})[c['target']['path']]=v[i]+(w-v[i])*(f-i)
M={}
for i in G.orden:
    q,n=T.get(i,{}),G.N[i]; A=np.eye(4); r=R.girar(np.array([q.get('rotation',n.get('rotation',[0,0,0,1.]))],float))[0]; A[:3,:3]=r*np.array(q.get('scale',n.get('scale',[1,1,1.])),float); A[:3,3]=q.get('translation',n.get('translation',[0,0,0.])); M[i]=M[G.pa[i]]@A if i in G.pa else A
for n in sys.argv[4].split(','):
    m=M[G.nom.index(n)]; e=np.linalg.norm(m[:3,:3],axis=0); print('%-10s en %s  escala %s  x %s  y %s  z %s'%(n,np.round(m[:3,3],2).tolist(),np.round(e,3).tolist(),*[np.round(m[:3,k]/e[k],2).tolist() for k in range(3)]))
