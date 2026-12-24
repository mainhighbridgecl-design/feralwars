"""Mirar una animación sin Godot y sin hornear el modelo entero: hornea solo los clips pedidos y los dibuja desde donde uno quiera, en medio minuto.

    python3 herramientas/vista_rapida.py maine_coon_vivo salida.jpg Idle:1.0,Correr:.35:150,Ataque1:.3:-40 [--horno=/tmp/gato.pkl] [--ropa=superior] [--tam=480]

Cada toma es Clip:segundo:giro (180 = de espaldas, que es como lo ve el jugador; 0 = de frente). Dibuja los triángulos de atrás para adelante, con las telas ya
dobladas por sus huesos: no es bonito, pero se ve qué asoma por dónde. Para la luz y el juego de verdad, las fotos de Godot.
"""
import importlib, math, os, sys
import cv2, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import al_juego as A, choques as K

def triangulos(ch):
    D={}
    for n in ch.vis:
        T=[];C=[]
        for f in ch.caras[n]:
            P=np.asarray(f[0],float)
            for a in range(1,len(P)-1): T.append((P[0],P[a],P[a+1])); C.append(np.asarray(f[2],float)[:3])
        if T: D[n]=(np.array(T),np.array(C))
    return D
def pinta(ch, D, W, X, az=180, el=17, tam=480, centro=1.0, alto=2.3, dist=3.4):
    """Una foto de la pose (W, X) mirada desde az grados (0 = de frente)."""
    e=ch.m.escala; Ts=[];Cs=[]
    for n,(T,C) in D.items():
        if n in ch.m.blandas:
            P=T.reshape(-1,3)
            if 'v_'+n not in ch.te: B,w=ch.m.blandas[n](P/e); ch.te['v_'+n]=(P,list(B),np.asarray(w,float),1)
            P,B,w,_=ch.te['v_'+n]; r=np.zeros((len(P),3))
            for k,b in enumerate(B):
                q=w[:,k]>1e-4
                if q.any(): r[q]+=w[q,k:k+1]*((P[q]-ch.pv[b])@W[b].T+X[b])
            Q=(r/np.maximum(1e-9,w.sum(1,keepdims=True))).reshape(-1,3,3)
        else: Q=(T.reshape(-1,3)-ch.pv[n])@W[n].T+X[n]; Q=Q.reshape(-1,3,3)
        Ts.append(Q); Cs.append(C)
    T=np.concatenate(Ts); C=np.concatenate(Cs); a,b=math.radians(az),math.radians(el); d=np.array([math.sin(a)*math.cos(b),math.sin(b),math.cos(a)*math.cos(b)]); de=np.array([math.cos(a),0,-math.sin(a)]); up=np.cross(d,de); ojo=np.array([0,centro,0])+d*dist
    R=T-ojo; z=-(R@d); f=tam/ (alto/dist); u=tam/2+(R@de)/z*f; v=tam/2-(R@up)/z*f
    N=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]); N/=np.maximum(1e-12,np.linalg.norm(N,axis=1,keepdims=True)); fr=(N@d); luz=.45+.55*np.clip(N@(d*.6+np.array([.35,.75,.1])),0,1); s=np.where(C<=.0031308,C*12.92,1.055*np.maximum(C,1e-9)**(1/2.4)-.055); K_=np.clip(s*luz[:,None]*255,0,255).astype(np.uint8)
    im=np.full((tam,tam,3),(150,170,120),np.uint8); o=np.argsort(-z.mean(1)); pts=np.stack([u,v],2); ok=(fr>-.02)
    P8=np.round(pts*16).astype(np.int32)
    for i in o:
        if ok[i]: cv2.fillConvexPoly(im,P8[i],(int(K_[i,2]),int(K_[i,1]),int(K_[i,0])),cv2.LINE_8,4)
    return im

if __name__ == '__main__':
    op = {a[2:].split('=')[0]: a.split('=')[1] for a in sys.argv[1:] if a.startswith('--')}; ar = [a for a in sys.argv[1:] if not a.startswith('--')]; TO = [q.split(':') for q in ar[2].split(',')]; tam = int(op.get('tam', 480))
    if 'horno' in op: m = A.cargar(op['horno'], ar[0])
    else: m = importlib.import_module(ar[0]).construir(True, solo=sorted({q[0] for q in TO}))
    ch = K.Choques(m, op.get('ropa', 'superior')); D = triangulos(ch); C = {c[0].replace('_loop', ''): c for c in m.clips}; I = []
    for q in TO: im = pinta(ch, D, *ch.mundo(C[q[0]][2](float(q[1]))), float(q[2]) if len(q) > 2 else 180, tam=tam); cv2.putText(im, ':'.join(q), (6, 18), 0, .5, (255, 255, 255), 1, cv2.LINE_AA); I.append(im)
    while len(I) % 6 and len(I) > 6: I.append(np.zeros_like(I[0]))
    cv2.imwrite(ar[1], np.vstack([np.hstack(I[i:i + 6]) for i in range(0, len(I), 6)]), [1, 90])
