"""mc_gatos.py: los siete gatos del juego (sus .glb de arte3d/vivos), vestidos y sin nada, en el primer segundo de Idle, para ponerlos al lado del rediseño."""
import os, sys, tempfile; os.environ.setdefault('OMP_NUM_THREADS', '2')
AQUI = os.path.dirname(os.path.abspath(__file__)); HERR = os.path.dirname(AQUI); RAIZ = os.path.dirname(HERR); sys.path[:0] = [AQUI, HERR, os.path.join(HERR, 'maine_coon_hembra_boceto')]
TMP = os.path.join(tempfile.gettempdir(), 'maine2_boceto') + '/'; os.makedirs(TMP, exist_ok=True)
import json,struct,sys,numpy as np
TI={5126:np.float32,5125:np.uint32,5123:np.uint16,5121:np.uint8,5122:np.int16,5120:np.int8}; CO={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4,'MAT4':16}
class Glb:
    def __init__(s,ruta):
        b=open(ruta,'rb').read(); n=struct.unpack('<I',b[12:16])[0]; s.j=json.loads(b[20:20+n]); s.B=memoryview(b)[28+n:]
        s.N=s.j['nodes']; s.pa={}
        for i,q in enumerate(s.N):
            for h in q.get('children',()): s.pa[h]=i
        s.ix={q.get('name'):i for i,q in enumerate(s.N)}
    def acc(s,i):
        a=s.j['accessors'][i]; v=s.j['bufferViews'][a['bufferView']]; t=TI[a['componentType']]; k=CO[a['type']]; o=v.get('byteOffset',0)+a.get('byteOffset',0); st=v.get('byteStride',0); w=np.dtype(t).itemsize*k
        if st and st!=w: r=np.lib.stride_tricks.as_strided(np.frombuffer(s.B,np.uint8,offset=o,count=st*(a['count']-1)+w),(a['count'],w),(st,1)).copy().view(t).reshape(a['count'],k)
        else: r=np.frombuffer(s.B,t,a['count']*k,o).reshape(a['count'],k)
        r=r.astype(np.float32)
        if a.get('normalized'): r=r/{5121:255,5123:65535,5122:32767,5120:127}[a['componentType']]
        return r
    def mundo(s,clip,t):
        T={i:np.array(q.get('translation',(0,0,0)),float) for i,q in enumerate(s.N)}; R={i:np.array(q.get('rotation',(0,0,0,1)),float) for i,q in enumerate(s.N)}; S={i:np.array(q.get('scale',(1,1,1)),float) for i,q in enumerate(s.N)}
        if clip:
            a=next(a for a in s.j['animations'] if a['name']==clip)
            for c in a['channels']:
                sa=a['samplers'][c['sampler']]; ti=s.acc(sa['input'])[:,0]; v=s.acc(sa['output']); n=c['target']['node']; p=c['target']['path']; k=int(np.clip(np.searchsorted(ti,t)-1,0,max(0,len(ti)-2))); u=0 if len(ti)<2 else float(np.clip((t-ti[k])/max(1e-6,ti[min(k+1,len(ti)-1)]-ti[k]),0,1)); x,y=v[k],v[min(k+1,len(v)-1)]
                if sa.get('interpolation')=='STEP': u=0
                if p=='rotation':
                    if np.dot(x,y)<0: y=-y
                    q=x*(1-u)+y*u; R[n]=q/np.linalg.norm(q)
                elif p=='translation': T[n]=x*(1-u)+y*u
                elif p=='scale': S[n]=x*(1-u)+y*u
        def M(i):
            x,y,z,w=R[i]; r=np.array([[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],[2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],[2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]]); m=np.eye(4); m[:3,:3]=r*S[i]; m[:3,3]=T[i]; return m
        W={}
        def g(i):
            if i not in W: W[i]=(g(s.pa[i])@M(i)) if i in s.pa else M(i)
            return W[i]
        for i in range(len(s.N)): g(i)
        return W
    def tris(s,ve,clip=None,t=0.0,gama=2.2):
        W=s.mundo(clip,t); T,C=[],[]
        for i,q in enumerate(s.N):
            if 'mesh' not in q or not ve(s.j['meshes'][q['mesh']]['name']): continue
            for p in s.j['meshes'][q['mesh']]['primitives']:
                A=p['attributes']; P=s.acc(A['POSITION']); I=s.acc(p['indices']).astype(int).ravel() if 'indices' in p else np.arange(len(P)); c=s.acc(A['COLOR_0'])[:,:3] if 'COLOR_0' in A else np.ones((len(P),3))
                if 'skin' in q:
                    sk=s.j['skins'][q['skin']]; ib=s.acc(sk['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1); J=np.stack([W[n]@ib[k] for k,n in enumerate(sk['joints'])]); ji=s.acc(A['JOINTS_0']).astype(int); w=s.acc(A['WEIGHTS_0']); w=w/np.maximum(1e-6,w.sum(1,keepdims=True)); Ph=np.c_[P,np.ones(len(P))]; Q=np.einsum('nk,nkij,nj->ni',w,J[ji],Ph)[:,:3]
                else: Q=(np.c_[P,np.ones(len(P))]@W[i].T)[:,:3]
                T.append(Q[I].reshape(-1,3,3)); C.append(c[I].reshape(-1,3,3).mean(1))
        T=np.concatenate(T).astype(np.float32); C=np.concatenate(C).astype(np.float32); return T,C,np.zeros_like(C),np.zeros(len(T),np.float32)
T=TMP+'gatos/'; os.makedirs(T,exist_ok=True)
def glb(q,n):
    f=os.path.join(RAIZ,'arte3d/vivos',q,n)
    if os.path.exists(f): return f
    import subprocess; f=T+q+'_'+n; os.path.exists(f) or open(f,'wb').write(subprocess.run(['git','-C',RAIZ,'show',f'origin/main:arte3d/vivos/{q}/{n}'],capture_output=True,check=True).stdout); return f
R=[('gato_maine_coon',1.22,1.134),('gato_esfinge',1.055,.986),('gato_mau_egipcio',1.0975,1.036),('gato_gato_negro',1.069,1.0084),('gato_gato_rubio',1.0975,1.036),('gato_siames',1.011,.9545),('gato_angora',.9916,.9404)]
BASE='cuerpo_0 var_entera_0 var_cicatriz_mc var_mordida_mc armadura_0 pantalones_0 zapatos_0 casco_0 arma_0 con_armadura_0 con_pantalones_0 con_zapatos_0 con_casco_0'.split()
DESN='cuerpo_0 var_entera_0 sin_armadura_0 sin_pantalones_0 sin_zapatos_0 sin_casco_0'.split()
def lin(t): return t[0],np.where(t[1]<=.04045,t[1]/12.92,((t[1]+.055)/1.055)**2.4).astype(np.float32)*.86,t[2],t[3]
def otros(g2,ve,W,ix):                                # piezas de otro .glb sobre los huesos del primero
    P0,C0=[],[]
    for i,q in enumerate(g2.N):
        if 'mesh' not in q or not ve(g2.j['meshes'][q['mesh']]['name']): continue
        for p in g2.j['meshes'][q['mesh']]['primitives']:
            A=p['attributes']; P=g2.acc(A['POSITION']); I=g2.acc(p['indices']).astype(int).ravel(); c=g2.acc(A['COLOR_0'])[:,:3]; sk=g2.j['skins'][q['skin']]; ib=g2.acc(sk['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1)
            J=np.stack([W[ix[g2.N[n]['name']]]@ib[k] for k,n in enumerate(sk['joints'])]); ji=g2.acc(A['JOINTS_0']).astype(int); w=g2.acc(A['WEIGHTS_0']); w=w/np.maximum(1e-6,w.sum(1,keepdims=True)); Q=np.einsum('nk,nkij,nj->ni',w,J[ji],np.c_[P,np.ones(len(P))])[:,:3]; P0.append(Q[I].reshape(-1,3,3)); C0.append(c[I].reshape(-1,3,3).mean(1))
    t=np.concatenate(P0).astype(np.float32); c=np.concatenate(C0).astype(np.float32); return t,c,np.zeros_like(c),np.zeros(len(t),np.float32)
def uno(q,clip='Idle_loop',t=1.0,desnudo=False):
    g=Glb(glb(q,'modelo.glb')); mc='maine_coon' in q; lista=list(DESN if desnudo else BASE)
    if q=='gato_maine_coon': lista+=['var_cicatriz_0','var_mordida_0']+(['sin_armadura_cic_0'] if desnudo else [])
    m=g.tris(lambda n: n in lista,clip,t)
    if mc:
        g2=Glb(glb(q,'ojos.glb')); nom=[x['name'] for x in g2.j['meshes']]; W=g.mundo(clip,t)
        if q=='gato_maine_coon' and clip=='Idle_loop': print('ojos',nom[:20])
        e=otros(g2,lambda n: n=='ojos_siempre_0',W,g.ix); m=tuple(np.concatenate(x) for x in zip(m,e))
    return lin(m)
if __name__=='__main__':
    for r,a,b in R:
        for q,e in ((r,a),(r+'_hembra',b)):
            for d in (False,True): np.savez(T+q+('_sin' if d else '')+'.npz',*uno(q,desnudo=d))
            m=uno(q); p=m[0].reshape(-1,3)*e; print(q,len(m[0]),'alto',p[:,1].max().round(2),'ancho',p[:,0].min().round(2),p[:,0].max().round(2))
