"""Mirar una animación sin Godot y sin hornear el modelo entero: hornea solo los clips pedidos y los dibuja desde donde uno quiera, en medio minuto.

    python3 herramientas/vista_rapida.py maine_coon_vivo salida.jpg Idle:1.0,Correr:.35:150,Ataque1:.3:-40 [--horno=/tmp/gato.pkl] [--ropa=superior] [--tam=480]

Cada toma es Clip:segundo:giro (180 = de espaldas, que es como lo ve el jugador; 0 = de frente). Lleva sombras y las telas dobladas
por sus huesos: alcanza para ver la forma, el color y qué asoma por dónde. Para la luz y el juego de verdad, las fotos de Godot.
"""
import ctypes, hashlib, importlib, math, os, subprocess, sys, tempfile
import cv2, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import al_juego as A, choques as K

_C = r"""
#include <math.h>
static inline float mn(float a,float b){return a<b?a:b;} static inline float mx(float a,float b){return a>b?a:b;}
#define CAJA(W_,H_) float ar=(v[3]-v[0])*(v[7]-v[1])-(v[6]-v[0])*(v[4]-v[1]); if(fabsf(ar)<1e-9f) continue; float ia=1/ar; \
  int x0=(int)mx(0,floorf(mn(v[0],mn(v[3],v[6])))),x1=(int)mn(W_-1,ceilf(mx(v[0],mx(v[3],v[6])))),y0=(int)mx(0,floorf(mn(v[1],mn(v[4],v[7])))),y1=(int)mn(H_-1,ceilf(mx(v[1],mx(v[4],v[7])))); \
  for(int y=y0;y<=y1;y++) for(int x=x0;x<=x1;x++){ float px=x+.5f,py=y+.5f; float a=((v[3]-px)*(v[7]-py)-(v[6]-px)*(v[4]-py))*ia,b=((v[6]-px)*(v[1]-py)-(v[0]-px)*(v[7]-py))*ia,c=1-a-b; if(a<0||b<0||c<0) continue;
/* T: n triangulos en el mundo; P: lo mismo ya en pixeles con 1/z; Q: vistos desde la luz (pixeles y hondura); N: normales; C: colores; L: luz */
void pinta(int n,const float*T,const float*P,const float*Q,const float*N,const float*C,const float*L,const float*ojo,int W,int H,int S,float*Z,float*SM,float*o){
  for(int t=0;t<n;t++){ const float*v=Q+t*9; CAJA(S,S) float z=a*v[2]+b*v[5]+c*v[8]; if(z<SM[y*S+x]) SM[y*S+x]=z; } }
  for(int t=0;t<n;t++){ const float*v=P+t*9; if(v[2]<=0||v[5]<=0||v[8]<=0) continue; const float*w=T+t*9,*q=Q+t*9,*m=N+t*3,*k=C+t*3; float nl=m[0]*L[0]+m[1]*L[1]+m[2]*L[2];
    CAJA(W,H) float iz=a*v[2]+b*v[5]+c*v[8]; if(iz<=Z[y*W+x]) continue; Z[y*W+x]=iz; float A=a*v[2]/iz,B=b*v[5]/iz,D=c*v[8]/iz; float s=0; float d[3]; for(int j=0;j<3;j++) d[j]=ojo[j]-(A*w[j]+B*w[3+j]+D*w[6+j]);
      if(nl>0){ float u=A*q[0]+B*q[3]+D*q[6],r=A*q[1]+B*q[4]+D*q[7],h=A*q[2]+B*q[5]+D*q[8]-.012f; int c_=0; for(int j=-1;j<=1;j++) for(int i=-1;i<=1;i++){ int X=(int)(u+i*1.5f),Y=(int)(r+j*1.5f); c_++; if(X<0||Y<0||X>=S||Y>=S||SM[Y*S+X]>=h) s++; } s/=c_; }
      float l=sqrtf(d[0]*d[0]+d[1]*d[1]+d[2]*d[2]),nv=(m[0]*d[0]+m[1]*d[1]+m[2]*d[2])/l; float bo=1-fabsf(nv); bo=bo*bo*bo*.22f; float am=.36f+.20f*m[1]+.10f*nv; float f=mx(0,nl)*s*1.05f; float*g=o+(y*W+x)*3;
      g[0]=k[0]*(am*.92f+f*1.05f)+bo*.10f; g[1]=k[1]*(am*.98f+f*.98f)+bo*.12f; g[2]=k[2]*(am*1.12f+f*.86f)+bo*.16f; } }
}
"""
def _lib():
    if _lib.x is None:
        f = os.path.join(tempfile.gettempdir(), 'vista_' + hashlib.md5(_C.encode()).hexdigest()[:10])
        if not os.path.exists(f + '.so'): open(f + '.c', 'w').write(_C); subprocess.run(['gcc', '-O3', '-march=native', '-ffast-math', '-shared', '-fPIC', '-o', f + '.so', f + '.c', '-lm'], check=True)
        _lib.x = ctypes.CDLL(f + '.so'); _lib.x.pinta.argtypes = [ctypes.c_int] + [ctypes.c_void_p]*7 + [ctypes.c_int]*3 + [ctypes.c_void_p]*3
    return _lib.x
_lib.x = None

def triangulos(ch):
    D={}
    for n in ch.vis:
        T=[];C=[]
        for f in ch.caras[n]:
            P=np.asarray(f[0],float)
            for a in range(1,len(P)-1): T.append((P[0],P[a],P[a+1])); C.append(np.asarray(ch.m.mats[f[3]]['emis'] if ch.m.mats.get(f[3], {}).get('emis') is not None else f[2],float)[:3])
        if T: D[n]=(np.array(T),np.array(C))
    return D
def pinta(ch, D, W, X, az=180, el=17, tam=480, centro=1.0, alto=2.3, dist=3.4, fondo=(.20, .30, .27), luz=(-38, 46), lente=2):
    """Una foto de la pose (W, X) mirada desde az grados (0 = de frente). luz: (giro respecto de la cámara, altura) de la luz principal, que hace sombra."""
    e = ch.m.escala; Ts, Cs = [], []
    for n, (T, C) in D.items():
        if n in ch.m.blandas:
            P = T.reshape(-1, 3)
            if 'v_' + n not in ch.te: B, w = ch.m.blandas[n](P/e); ch.te['v_' + n] = (P, list(B), np.asarray(w, float))
            P, B, w = ch.te['v_' + n]; r = np.zeros((len(P), 3))
            for k, b in enumerate(B):
                q = w[:, k] > 1e-4
                if q.any(): r[q] += w[q, k:k + 1]*((P[q] - ch.pv[b]) @ W[b].T + X[b])
            Q = (r/np.maximum(1e-9, w.sum(1, keepdims=True))).reshape(-1, 3, 3)
        else: Q = ((T.reshape(-1, 3) - ch.pv[n]) @ W[n].T + X[n]).reshape(-1, 3, 3)
        Ts.append(Q); Cs.append(C)
    T, C = np.concatenate(Ts), np.concatenate(Cs); N = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); N /= np.maximum(1e-12, np.linalg.norm(N, axis=1, keepdims=True))
    def ejes(a, b): a, b = math.radians(a), math.radians(b); d = np.array([math.sin(a)*math.cos(b), math.sin(b), math.cos(a)*math.cos(b)]); r = np.array([math.cos(a), 0, -math.sin(a)]); return d, r, np.cross(d, r)
    d, de, up = ejes(az, el); ojo = np.array([0, centro, 0]) + d*dist; g = tam*lente; R = T - ojo; z = -(R @ d); f = g/(alto/dist); P = np.stack([g/2 + (R @ de)/z*f, g/2 - (R @ up)/z*f, 1/z], 2)
    dl, rl, ul = ejes(az + luz[0], luz[1]); S = 1400; k = S/3.6; ce = np.array([0, .9, 0]); Q = np.stack([S/2 + ((T - ce) @ rl)*k, S/2 - ((T - ce) @ ul)*k, -((T - ce) @ dl)], 2)
    ok = (N*(ojo - T.mean(1))).sum(1) > 0; a = lambda x: np.ascontiguousarray(x.astype(np.float32)); T_, P_, Q_, N_, C_ = a(T), a(P), a(Q), a(N), a(C); Z = np.zeros((g, g), np.float32); SM = np.full((S, S), 1e9, np.float32); o = np.tile(np.asarray(fondo, np.float32), (g, g, 1)).astype(np.float32); p = lambda x: x.ctypes.data; l_, oj = a(dl), a(ojo)
    P_[~ok] = 0; _lib().pinta(len(T_), p(T_), p(P_), p(Q_), p(N_), p(C_), p(l_), p(oj), g, g, S, p(Z), p(SM), p(o)); o = np.clip(o*1.30, 0, None); o = o/(1 + .18*o); im = np.where(o <= .0031308, o*12.92, 1.055*np.maximum(o, 1e-9)**(1/2.4) - .055)
    return cv2.resize((np.clip(im, 0, 1)*255).astype(np.uint8)[..., ::-1], (tam, tam), interpolation=cv2.INTER_AREA)


if __name__ == '__main__':
    op = {a[2:].split('=')[0]: a.split('=')[1] for a in sys.argv[1:] if a.startswith('--')}; ar = [a for a in sys.argv[1:] if not a.startswith('--')]; TO = [q.split(':') for q in ar[2].split(',')]; tam = int(op.get('tam', 480))
    if 'horno' in op: m = A.cargar(op['horno'], ar[0])
    else: m = importlib.import_module(ar[0]).construir(True, solo=sorted({q[0] for q in TO}))
    ch = K.Choques(m, op.get('ropa', 'superior')); mo = importlib.import_module(ar[0]); ve = getattr(mo, 'se_ven', None) if hasattr(mo, 'RANURAS') else None
    if ve: va = ve({r: op.get('ropa', 'superior') for r in mo.RANURAS} if op.get('ropa', 'superior') else {}); ch.caras = {n: [f for f in q['caras'] if (f[3].split('|')[1] if '|' in f[3] else '') in va] for n, q in m.piezas.items()}          # la raza que sabe decir qué lleva puesto cada una de sus clases
    D = triangulos(ch); C = {c[0].replace('_loop', ''): c for c in m.clips}; I = []
    for q in TO: im = pinta(ch, D, *ch.mundo(C[q[0]][2](float(q[1]))), float(q[2]) if len(q) > 2 else 180, tam=tam); cv2.putText(im, ':'.join(q), (6, 18), 0, .5, (255, 255, 255), 1, cv2.LINE_AA); I.append(im)
    while len(I) % 6 and len(I) > 6: I.append(np.zeros_like(I[0]))
    cv2.imwrite(ar[1], np.vstack([np.hstack(I[i:i + 6]) for i in range(0, len(I), 6)]), [1, 90])
