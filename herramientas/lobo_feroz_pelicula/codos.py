"""codos.py modelo.glb [Clip...] : codos y rodillas que se dan vuelta de un cuadro a otro (ángulo que gira el hueso de arriba, visto desde su madre, por cada 1/60 s)."""
import sys, numpy as np
sys.path.insert(0,'/home/claude/gatos-vs-perros/herramientas')
import revisar_movimiento as R
G=R.Glb(sys.argv[1]); LIM=float(__import__('os').environ.get('LIM','20'))
def mat(cl):
    a=G.clips[cl]; T={}; lar=max(range(len(a['samplers'])),key=lambda i:G.g['accessors'][a['samplers'][i]['input']]['count']); t=G.ac(a['samplers'][lar]['input'])[:,0]
    for c in a['channels']:
        if c['target']['path']=='rotation': T[G.nom[c['target']['node']]]=G.ac(a['samplers'][c['sampler']]['output']).astype(float)
    return t,T
for cl in (sys.argv[2:] or G.clips):
    cl=cl if cl in G.clips else cl+'_loop'; t,T=mat(cl); dt=t[1]-t[0]; out=[]
    for n in ('BrazoD','BrazoI','MusloD','MusloI','AntebrazoD','AntebrazoI','CanillaD','CanillaI'):
        q=T.get(n)
        if q is None or len(q)<3: continue
        d=np.abs((q[1:]*q[:-1]).sum(1)).clip(0,1); an=np.degrees(2*np.arccos(d))/(dt*60)
        i=0
        while i<len(an):
            if an[i]>LIM:
                j=i
                while j+1<len(an) and an[j+1]>LIM*.6: j+=1
                out.append('%s %.2f (%.0f° en total, máx %.0f)'%(n,t[i],an[i:j+1].sum()*dt*60,an[i:j+1].max())); i=j+1
            else: i+=1
    print('%-16s'%cl.replace('_loop',''), '; '.join(out) or 'bien')
