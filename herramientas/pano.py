"""Paño: tela de verdad (capas, estandartes, faldones) para los modelos facetados.

Se simula una malla de nudos (posición más distancias que se respetan, 240 pasos por segundo, en C) que cuelga de un borde agarrado al
cuerpo, choca con elipsoides y cápsulas que siguen a los huesos y siente el aire. Después no hace falta guardar la tela entera: unos pocos
huesos (uno cada dos o tres nudos) copian el lugar y el giro del paño, y la malla del modelo se dobla entre ellos (Modelo.blandas).

  p = Pano(plano)                 plano[fila][columna] = (x, y) del molde extendido: de ahí salen las distancias; la fila 0 es la agarrada
  p.poner(puntos)                 arranca desde esa forma
  p.paso(agarre, choques, dt)     agarre: dónde está ahora cada nudo de la fila 0; choques: ver elipsoide() y capsula()
  p.marcos(filas, columnas)       lugar y giro de los nudos elegidos, para los huesos

Medidas del modelo (antes de achicar): la gravedad va en esas medidas (9,8/escala).
"""
import ctypes, hashlib, math, os, subprocess, tempfile
import numpy as np

_C = r'''
#include <math.h>
#define E 15
/* x: lugar, v: velocidad, w: 1/masa (0 = agarrado; va de f0 a f1). Restricciones: pares ci, largo cl, rigidez ck.
   ck < 0: solo empuja (deja estirar); ck > 1: solo tira, con ck - 1 (deja juntarse).
   Choques: e0 -> e1, 15 numeros cada uno: centro, giro (9) y radios; si el ultimo radio es negativo es una capsula: a, b, ra, rb */
static void empuja(const float* q, float* p, float* n, int* toca){
  if(q[14]<0){ float a[3]={q[0],q[1],q[2]},d[3]={q[3]-q[0],q[4]-q[1],q[5]-q[2]}; float L=d[0]*d[0]+d[1]*d[1]+d[2]*d[2]+1e-12f,t=((p[0]-a[0])*d[0]+(p[1]-a[1])*d[1]+(p[2]-a[2])*d[2])/L; if(t<0)t=0; if(t>1)t=1;
    float o[3],l=0,r=q[6]+(q[7]-q[6])*t; for(int k=0;k<3;k++){ o[k]=p[k]-a[k]-d[k]*t; l+=o[k]*o[k]; } l=sqrtf(l); if(l<r&&l>1e-7f){ for(int k=0;k<3;k++){ n[k]=o[k]/l; p[k]+=n[k]*(r-l);} *toca=1; } return; }
  float d[3]={p[0]-q[0],p[1]-q[1],p[2]-q[2]},s[3],l=0; for(int k=0;k<3;k++){ s[k]=(d[0]*q[3+k]+d[1]*q[6+k]+d[2]*q[9+k])/q[12+k]; l+=s[k]*s[k]; } if(l>=1||l<1e-8f) return; l=sqrtf(l);
  float m=0,g[3]; for(int k=0;k<3;k++){ g[k]=0; for(int j=0;j<3;j++) g[k]+=q[3+3*k+j]*s[j]/q[12+j]; m+=g[k]*g[k]; } m=sqrtf(m)+1e-9f;
  for(int k=0;k<3;k++){ float y=0; for(int j=0;j<3;j++) y+=q[3+3*k+j]*q[12+j]*s[j]/l; p[k]=q[k]+y; n[k]=g[k]/m; } *toca=1;
}
void paso(int n,float*x,float*v,const float*w,const float*f0,const float*f1,int nc,const int*ci,const float*cl,const float*ck,int nt,const int*tr,int ne,const float*e0,const float*e1,int sub,float dt,int iter,const float*g,const float*vi,float aire,float freno,float roce,float piso,float*p,float*nn,int*to){
  float h=dt/sub;
  for(int s=0;s<sub;s++){ float a=(s+1.0f)/sub; float q[E*64]; for(int i=0;i<ne*E;i++) q[i]=e0[i]+(e1[i]-e0[i])*a;
    for(int i=0;i<n;i++) if(w[i]>0) for(int k=0;k<3;k++) v[i*3+k]+=g[k]*h;
    for(int t=0;t<nt;t++){ const int*T=tr+t*3; float *A=x+T[0]*3,*B=x+T[1]*3,*C=x+T[2]*3,u[3],r[3],N[3],V[3]; for(int k=0;k<3;k++){u[k]=B[k]-A[k];r[k]=C[k]-A[k];V[k]=(v[T[0]*3+k]+v[T[1]*3+k]+v[T[2]*3+k])/3-vi[k];}
      N[0]=u[1]*r[2]-u[2]*r[1];N[1]=u[2]*r[0]-u[0]*r[2];N[2]=u[0]*r[1]-u[1]*r[0]; float ar=sqrtf(N[0]*N[0]+N[1]*N[1]+N[2]*N[2])+1e-9f; float vn=(V[0]*N[0]+V[1]*N[1]+V[2]*N[2])/ar; float vm=sqrtf(V[0]*V[0]+V[1]*V[1]+V[2]*V[2]); float F=-aire*vn*(.4f+.6f*vm)*h; float lim=fabsf(vn)*.30f; if(F>lim)F=lim; if(F<-lim)F=-lim;
      for(int j=0;j<3;j++) if(w[T[j]]>0) for(int k=0;k<3;k++) v[T[j]*3+k]+=F*N[k]/ar; }
    float fr=1-freno*h; if(fr<0)fr=0;
    for(int i=0;i<n;i++){ to[i]=0; for(int k=0;k<3;k++){ if(w[i]>0){ v[i*3+k]*=fr; p[i*3+k]=x[i*3+k]+v[i*3+k]*h; } else p[i*3+k]=f0[i*3+k]+(f1[i*3+k]-f0[i*3+k])*a; } }
    for(int it=0;it<iter;it++){
      for(int c=0;c<nc;c++){ int i=ci[c*2],j=ci[c*2+1]; float W=w[i]+w[j]; if(W<=0) continue; float *A=p+i*3,*B=p+j*3; float d[3]={B[0]-A[0],B[1]-A[1],B[2]-A[2]}; float l=sqrtf(d[0]*d[0]+d[1]*d[1]+d[2]*d[2])+1e-9f; float k=ck[c]; if(k<0){ if(l>=cl[c]) continue; k=-k; } else if(k>1){ if(l<=cl[c]) continue; k-=1; } float m=(l-cl[c])/l/W*k; for(int q_=0;q_<3;q_++){ A[q_]+=d[q_]*m*w[i]; B[q_]-=d[q_]*m*w[j]; } }
      if(it%2==1||it==iter-1) for(int i=0;i<n;i++) if(w[i]>0){ for(int e=0;e<ne;e++) empuja(q+e*E,p+i*3,nn+i*3,to+i); if(p[i*3+1]<piso){p[i*3+1]=piso;nn[i*3]=0;nn[i*3+1]=1;nn[i*3+2]=0;to[i]=1;} } }
    for(int i=0;i<n;i++){ float z=0; for(int k=0;k<3;k++){ v[i*3+k]=(p[i*3+k]-x[i*3+k])/h; x[i*3+k]=p[i*3+k]; } if(to[i]){ float*N=nn+i*3; for(int k=0;k<3;k++) z+=v[i*3+k]*N[k]; for(int k=0;k<3;k++) v[i*3+k]=z*N[k]*(z>0?.2f:1.0f)+(v[i*3+k]-z*N[k])*(1-roce); }
      z=0; for(int k=0;k<3;k++) z+=v[i*3+k]*v[i*3+k]; if(z>2500){ z=50/sqrtf(z); for(int k=0;k<3;k++) v[i*3+k]*=z; } }
  }
}
'''
def _lib():
    if _lib.x is None:
        f = os.path.join(tempfile.gettempdir(), 'pano_' + hashlib.md5(_C.encode()).hexdigest()[:10])
        if not os.path.exists(f + '.so'):
            open(f + '.c', 'w').write(_C); subprocess.run(['gcc', '-O3', '-march=native', '-ffast-math', '-shared', '-fPIC', '-o', f + '.tmp.so', f + '.c', '-lm'], check=True); os.replace(f + '.tmp.so', f + '.so')
        p, i, fl = ctypes.c_void_p, ctypes.c_int, ctypes.c_float; L = ctypes.CDLL(f + '.so')
        L.paso.argtypes = [i, p, p, p, p, p, i, p, p, p, i, p, i, p, p, i, fl, i, p, p, fl, fl, fl, fl, p, p, p]; _lib.x = L
    return _lib.x
_lib.x = None

def elipsoide(c, R, r): """Centro, giro (3x3) y radios."""; return np.concatenate([np.asarray(c, float), np.asarray(R, float).reshape(9), np.asarray(r, float)*np.ones(3)])
def capsula(a, b, ra, rb=None): """De a hasta b, con radio ra en a y rb en b."""; return np.concatenate([np.asarray(a, float), np.asarray(b, float), [ra, ra if rb is None else rb], np.zeros(6), [-1.0]])


class Pano:
    def __init__(s, plano, gravedad=24.5, aire=5.0, freno=.9, roce=.35, piso=.012, iter=14, sub=2, doblez=.10, sesgo=.45, agarrados=None, corte=None):
        """agarrados: nudos fijos [(fila, columna)]; si no se dice, toda la fila 0. doblez y sesgo: qué tan dura es para doblarse y para deformarse en diagonal.
        corte = (columna, fila): un tajo entre la columna anterior y esa, desde esa fila hacia abajo (la cola de un gallo). Más arriba las dos columnas
        van cosidas: en el molde están en el mismo lugar."""
        P = np.asarray(plano, float); F, C = P.shape[:2]; s.F, s.C, s.n, s.corte = F, C, F*C, corte; s.k = lambda f, c: f*C + c; pares = []
        for f in range(F):
            for c in range(C):
                for df, dc, k in ((0, 1, 1.0), (1, 0, 1.0), (1, 1, sesgo), (1, -1, sesgo), (0, 2, -doblez), (2, 0, -doblez)):      # las de doblez solo empujan (negativo): dejan estirar, no plegarse del todo
                    if 0 <= f + df < F and 0 <= c + dc < C and not (f == 0 and df == 0) and not s.separa(f, c, f + df, c + dc): pares.append((s.k(f, c), s.k(f + df, c + dc), float(np.linalg.norm(P[f + df, c + dc] - P[f, c])), k))
        pares.sort(key=lambda q: (q[0]//C, q[3])); s.ci = np.array([q[:2] for q in pares], np.int32).copy(); s.cl = np.array([q[2] for q in pares], np.float32); s.ck = np.array([q[3] for q in pares], np.float32)
        s.fijos = [(0, c) for c in range(C)] if agarrados is None else list(agarrados); s.w = np.ones(s.n, np.float32); s.w[[s.k(*q) for q in s.fijos]] = 0; t = []
        for f in range(F - 1):
            for c in range(C - 1):
                if corte and c == corte[0] - 1: continue
                a, b, d, e = s.k(f, c), s.k(f, c + 1), s.k(f + 1, c), s.k(f + 1, c + 1); t += [(a, d, b), (b, d, e)] if (f + c) % 2 else [(a, d, e), (a, e, b)]
        s.tr = np.array(t, np.int32); s.g = np.array([0, -gravedad, 0], np.float32); s.aire, s.freno, s.roce, s.piso, s.iter, s.sub = aire, freno, roce, piso, iter, sub; s.x = None; s.e0 = None

    def separa(s, f, c, f2, c2):
        return s.corte is not None and (c < s.corte[0]) != (c2 < s.corte[0]) and max(f, f2) >= s.corte[1]

    def poner(s, puntos):
        s.x = np.ascontiguousarray(np.asarray(puntos, np.float32).reshape(-1, 3)).copy(); s.v = np.zeros_like(s.x); s.f0 = s.x.copy(); s.e0 = None

    def paso(s, agarre, choques, dt, viento=(0, 0, 0), extra=None):
        """extra: {(fila, columna): punto} de nudos que en este paso alguien tiene agarrados (una mano que toma la capa)."""
        f1 = s.f0.copy(); f1[[s.k(*q) for q in s.fijos]] = np.asarray(agarre, np.float32); w = s.w
        if extra:
            w = s.w.copy(); s.f0 = s.f0.copy()
            for q, x in extra.items(): k = s.k(*q); w[k] = 0; f1[k] = x; s.f0[k] = s.x[k]
        e1 = np.ascontiguousarray(np.array(choques, np.float32)) if len(choques) else np.zeros((0, 15), np.float32); e0 = e1 if s.e0 is None or len(s.e0) != len(e1) else s.e0; L = _lib()
        p, nn, to = np.zeros_like(s.x), np.zeros_like(s.x), np.zeros(s.n, np.int32); vi = np.array(viento, np.float32); d = lambda a: a.ctypes.data
        L.paso(s.n, d(s.x), d(s.v), d(w), d(s.f0), d(f1), len(s.ci), d(s.ci), d(s.cl), d(s.ck), len(s.tr), d(s.tr), len(e1), d(e0), d(e1), s.sub, dt, s.iter, d(s.g), d(vi), s.aire, s.freno, s.roce, s.piso, d(p), d(nn), d(to)); s.f0, s.e0 = f1, e1

    def malla(s): return s.x.reshape(s.F, s.C, 3).astype(float)

    def marcos(s, filas, cols, X=None):
        """{(fila, columna): (lugar, giro)}; el giro lleva los ejes (a lo ancho, hacia arriba, afuera) de cada nudo."""
        X = s.malla() if X is None else X; k = (tuple(filas), tuple(cols))
        if getattr(s, '_ind', (None,))[0] != k:
            Q = [(f, c, *((max(0, c - 1), min(s.C - 1, c + 1)) if not s.corte else (max(0, c - 1, s.corte[0]), min(s.C - 1, c + 1)) if c >= s.corte[0] else (max(0, c - 1), min(c + 1, s.corte[0] - 1)))) for f in filas for c in cols]; s._ind = (k, Q, *np.array(Q).T)
        _, Q, f, c, a, b = s._ind; dv = X[np.maximum(0, f - 1), c] - X[np.minimum(s.F - 1, f + 1), c]; dv = dv/np.maximum(1e-9, np.sqrt((dv*dv).sum(1)))[:, None]; du = X[f, b] - X[f, a]; du = du - dv*(du*dv).sum(1)[:, None]; du = du/np.maximum(1e-9, np.sqrt((du*du).sum(1)))[:, None]; R = np.stack([du, dv, np.cross(du, dv)], 2); x = X[f, c]
        return {(q[0], q[1]): (x[i], R[i]) for i, q in enumerate(Q)}
