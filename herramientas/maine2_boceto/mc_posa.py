"""mc_posa.py el|ella: carga el personaje armado, lo pone en las posturas de las láminas (maine2_poses.py) con la tela simulada y guarda sus triángulos."""
import sys, os, time, math; from mc_ver import *; import cloudpickle
def carga(q):
    import maine2_vivo as MV2; MV2.quien(q); D=cloudpickle.load(open(TMP + f'{q}.pkl','rb')); MV2.S.update(D['S'])
    for a,b in (('EJES_MANO',MV2.EJES_MANO),('EJE_OJO',MV2.EJE_OJO),('EJE_COM',MV2.EJE_COM),('FALDA',MV2.FALDA),('CAPA',MV2.CAPA)): b.clear(); b.update(D[a])
    import maine2_huesos as HU, maine2_poses as PO; m=D['m']; m.pesos=D['PESOS']; import esfinge_huesos as EH_; z=EH_.Campo.__new__(EH_.Campo); z.__dict__.update(D['CAM']); EH_._CAMPO[MV2.S['ella']]=z; e=HU.esqueleto(m,MV2); ine=HU.inercia(m,e,MV2); PO.empieza(e); return m,e,ine,MV2,PO
def simula(e,ine,f,T=1.6,dt=1/60):
    """f(t) da la postura; se simula T segundos y queda el último cuadro"""
    ine.reinicia(); n=int(round(T/dt))
    for i in range(n): r=ine.paso(f((i+1)*dt),dt)
    return r
def malla_en(m,e,r,va,sin=()):
    o,W,pos=r; P=e.P; T_,C_,E_,M_=[],[],[],[]; G={}; global PZ; PZ=[]
    for n in m.orden:
        pa=e.padre[n]; q=o.get(n,{}); s=np.asarray(q.get('s',m.piezas[n]['escala']),float)*np.ones(3); R=np.asarray(q.get('r',np.eye(3)),float)*s
        d=P[n]-(P[pa] if pa else 0)+np.asarray(q.get('t',(0,0,0)),float)
        G[n]=(R,d) if not pa else (G[pa][0]@R, G[pa][1]+G[pa][0]@d)
    for n in m.orden:
        if n in sin: continue
        ca=[c for c in m.piezas[n]['caras'] if (c[3].split('|')[1] if '|' in c[3] else '') in va]
        if not ca: continue
        if n not in m.blandas and abs(np.linalg.det(G[n][0]))<1e-6: continue
        T=[];Co=[];Em=[];Me=[]
        for c in ca:
            p,mt=c[0],c[3]; q=m.mats[mt]; em=np.array(q['emis'],float)*q['fuerza'] if q['emis'] is not None else np.zeros(3); co=np.asarray(c[2])[:3]*np.array(q['base'])[:3]
            for a in range(1,len(p)-1): T.append((p[0],p[a],p[a+1])); Co.append(co); Em.append(em); Me.append(1. if q['met']>=.3 else .30 if mt.startswith('Acero') else 0.)
        X=np.array(T,float).reshape(-1,3)
        if n in m.pesos:
            B,w0=m.pesos[n]; idx=[]; b0=0
            for c in m.piezas[n]['caras']:
                k_=len(c[0])
                if (c[3].split('|')[1] if '|' in c[3] else '') in va: [idx.extend((b0,b0+a,b0+a+1)) for a in range(1,k_-1)]
                b0+=k_
            w=w0[idx]; Y=np.zeros_like(X)
            for k,b in enumerate(B):
                if w[:,k].max()<1e-6: continue
                R,x=G[b]; Y+=w[:,[k]]*(x+(X-P[b])@R.T)
        else: R,x=G[n]; Y=x+(X-P[n])@R.T
        PZ+=[n]*(len(Y)//3); T_.append(Y.reshape(-1,3,3)); C_.append(np.array(Co)); E_.append(np.array(Em)); M_.append(np.array(Me))
    return tuple(np.concatenate(x).astype(np.float32) for x in (T_,C_,E_,M_))
if __name__=='__main__':
    q=sys.argv[1]; m,e,ine,MV2,PO=carga(q); va=MV2.se_ven({x:'normal' for x in MV2.RANURAS}); nada=MV2.se_ven({})
    L={'el':[('HERO','HOMBRO',dict(mirada=(3,1)),va),('ACCION','RUGIDO',{},va),('NADA','DESNUDO',{},nada)],'ella':[('HERO','PLANTADO',dict(mirada=(5,1),cabeza=(-3,8,5)),va),('ACCION','GUARDIA',{},va),('NADA','DESNUDO',{},nada)]}[q]
    for s,n,k,v in L: p=getattr(PO,n)(**k); r=simula(e,ine,lambda t:p,T=2.0); t=malla_en(m,e,r,v); np.savez(TMP + f'F_{q}_{s}.npz',*t); np.save(TMP + f'F_{q}_{s}_pz.npy',np.array(PZ)); print(q,s,len(t[0]))
    # el mandoble solo, parado: a hacia arriba, f a un lado, s hacia la cámara
    import maine2_ropa as Q; G_,a,f,s=Q.ejes(); T,Co,Em,Me=[],[],[],[]
    for n in ('Mandoble',):
        for c in m.piezas[n]['caras']:
            mt=c[3]; r=mt.split('|')[1] if '|' in mt else ''
            if r not in va: continue
            w=m.mats[mt]; em=np.array(w['emis'],float)*w['fuerza'] if w['emis'] is not None else np.zeros(3); co=np.asarray(c[2])[:3]*np.array(w['base'])[:3]; X_=(np.asarray(c[0],float)-G_)@np.stack([-f,a,s],1); 
            for i in range(1,len(X_)-1): T.append((X_[0],X_[i],X_[i+1])); Co.append(co); Em.append(em); Me.append(.3 if mt.startswith('Acero') else 0.)
    np.savez(TMP + f'F_{q}_ESPADA.npz',np.array(T,np.float32),np.array(Co,np.float32),np.array(Em,np.float32),np.array(Me,np.float32)); T=np.array(T); print('espada',T.reshape(-1,3).min(0).round(2),T.reshape(-1,3).max(0).round(2))
