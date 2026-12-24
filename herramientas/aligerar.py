"""Aligera un modelo de prismas.py para el juego: encuentra las caras que no se ven nunca, en ninguna animación y desde ningún lado
(lo que tapa el pelaje, lo de adentro del casco, el fondo del bolso), para no mandárselas al celular.

    from aligerar import caras_vistas
    ve = caras_vistas(m)                          # {pieza: [True / False por cara]}
    m.escribir_juego(ruta, ve=ve, ...)

Mira el modelo ya animado (m.clips) en muchos momentos y desde muchos lados, con un dibujado propio en C: de cada cara prueba cuatro
puntos contra lo que tiene delante. Si en ninguna prueba asoma, no va. Con 30 mil triángulos y 31 animaciones tarda medio minuto.
"""
import ctypes, hashlib, math, os, subprocess, tempfile
import numpy as np

_C = r'''
#include <math.h>
#include <stdlib.h>
#include <string.h>
/* T: n*9 vértices; D: nv*9 (derecha, arriba, hacia la cámara); C: centro; ext: medio ancho que entra en el cuadro; W: lado; V: visto (n) */
void mirar(int n,const float*T,int nv,const float*D,const float*C,float ext,int W,unsigned char*V){
  #pragma omp parallel
  { float*zb=malloc(sizeof(float)*W*W); float*Q=malloc(sizeof(float)*n*9); unsigned char*F=malloc(n);
    #pragma omp for schedule(dynamic,1)
    for(int v=0;v<nv;v++){ const float*r=D+v*9,*u=r+3,*f=r+6; float k=W*.5f/ext; for(int i=0;i<W*W;i++) zb[i]=-1e9f;
      for(int i=0;i<n;i++){ float*q=Q+i*9; const float*p=T+i*9; for(int j=0;j<3;j++){ float a=p[j*3]-C[0],b=p[j*3+1]-C[1],c=p[j*3+2]-C[2]; q[j*3]=W*.5f+(a*r[0]+b*r[1]+c*r[2])*k; q[j*3+1]=W*.5f-(a*u[0]+b*u[1]+c*u[2])*k; q[j*3+2]=a*f[0]+b*f[1]+c*f[2]; }
        float ar=(q[3]-q[0])*(q[7]-q[1])-(q[6]-q[0])*(q[4]-q[1]); F[i]=ar<-1e-7f; if(!F[i]) continue;          /* solo las que miran a la cámara, como en el juego */
        float x0=fminf(q[0],fminf(q[3],q[6])),x1=fmaxf(q[0],fmaxf(q[3],q[6])),y0=fminf(q[1],fminf(q[4],q[7])),y1=fmaxf(q[1],fmaxf(q[4],q[7])); int a0=(int)fmaxf(0,ceilf(x0-.5f)),a1=(int)fminf(W-1,floorf(x1-.5f)),b0=(int)fmaxf(0,ceilf(y0-.5f)),b1=(int)fminf(W-1,floorf(y1-.5f)); float iv=1/ar;
        for(int y=b0;y<=b1;y++) for(int x=a0;x<=a1;x++){ float px=x+.5f,py=y+.5f; float w1=((px-q[0])*(q[7]-q[1])-(q[6]-q[0])*(py-q[1]))*iv,w2=((q[3]-q[0])*(py-q[1])-(px-q[0])*(q[4]-q[1]))*iv; if(w1<0||w2<0||w1+w2>1) continue; float z=q[2]+(q[5]-q[2])*w1+(q[8]-q[2])*w2; if(z>zb[y*W+x]) zb[y*W+x]=z; } }
      static const float B[4][3]={{.3334f,.3333f,.3333f},{.7f,.15f,.15f},{.15f,.7f,.15f},{.15f,.15f,.7f}};
      for(int i=0;i<n;i++){ if(V[i]||!F[i]) continue; const float*q=Q+i*9; for(int j=0;j<4;j++){ float x=B[j][0]*q[0]+B[j][1]*q[3]+B[j][2]*q[6],y=B[j][0]*q[1]+B[j][1]*q[4]+B[j][2]*q[7],z=B[j][0]*q[2]+B[j][1]*q[5]+B[j][2]*q[8]; int a=(int)x,b=(int)y; if(a<0||b<0||a>=W||b>=W){V[i]=1;break;} if(z>=zb[b*W+a]-.004f){V[i]=1;break;} } } }
    free(zb); free(Q); free(F); } }
'''


def _lib():
    f = os.path.join(tempfile.gettempdir(), 'aligerar_' + hashlib.md5(_C.encode()).hexdigest()[:10])
    if not os.path.exists(f + '.so'):
        open(f + '.c', 'w').write(_C); t = f'{f}.{os.getpid()}.so'; subprocess.run(['gcc', '-O3', '-march=native', '-ffast-math', '-fopenmp', '-shared', '-fPIC', '-o', t, f + '.c', '-lm'], check=True); os.replace(t, f + '.so')
    L = ctypes.CDLL(f + '.so'); p, i = ctypes.c_void_p, ctypes.c_int; L.mirar.argtypes = [i, p, i, p, p, ctypes.c_float, i, p]; return L


def mundo(m, pose):
    """{pieza: (matriz con escala, lugar del pivote)} de una postura de m.clips."""
    M = {}
    for n in m.orden:
        q, d = m.piezas[n], pose.get(n, {}); R = np.asarray(d['r'], float) if 'r' in d else np.eye(3); L = R*(np.ones(3)*np.asarray(d.get('s', q['escala']), float)); t = m.reposo(n) + np.asarray(d.get('t', 0.0), float)
        if q['padre']: A, o = M[q['padre']]; M[n] = (A @ L, o + A @ t)
        else: M[n] = (L, t)
    return M


def lados(n=34, desde=-8.0):
    """Direcciones repartidas, desde un poco más abajo del horizonte hasta arriba (la cámara nunca mira desde abajo del piso)."""
    D = []; y0 = math.sin(math.radians(desde))
    for i in range(n):
        y = y0 + (.985 - y0)*(i + .5)/n; a = i*2.399963; c = math.sqrt(1 - y*y); f = np.array([math.sin(a)*c, y, math.cos(a)*c]); r = np.cross([0, 1, 0], f); r /= np.linalg.norm(r); D.append(np.concatenate([r, np.cross(f, r), f]))
    return np.array(D, np.float32)


def caras_vistas(m, fuera=(), cada=.30, n_lados=26, W=440, siempre=()):
    """siempre: piezas que van enteras (las chicas que aparecen un instante)."""
    P, de = [], []
    for n in m.orden:
        if n in fuera or n in siempre: continue
        for k, (p, _, _, _) in enumerate(m.piezas[n]['caras']):
            for a in range(1, len(p) - 1): P.append([p[0], p[a], p[a + 1]]); de.append((n, k))
    P = np.array(P); nom = [n for n in m.orden if n not in fuera and n not in siempre]; ix = {n: i for i, n in enumerate(nom)}; cu = np.array([ix[n] for n, _ in de]); piv = np.array([m.piezas[n]['pivote'] for n in nom]); P = P - piv[cu][:, None]
    V = np.zeros(len(P), np.uint8); L = _lib(); D = lados(n_lados); g = 0
    for nombre, dur, pose, _ in m.clips:
        for t in np.linspace(0, dur, max(2, int(round(dur/cada)) + 1)):
            M = mundo(m, pose(float(t))); A = np.array([M[n][0] for n in nom]); o = np.array([M[n][1] for n in nom]); T = np.einsum('nij,nkj->nki', A[cu], P) + o[cu][:, None]; ve = np.abs(A[cu]).max((1, 2)) > .02          # lo escondido no tapa a nadie
            if not ve.any(): continue                                                    # está todo escondido (adentro del huevo)
            q = T[ve].astype(np.float32); c = ((q.min((0, 1)) + q.max((0, 1)))/2).astype(np.float32); e = float(np.linalg.norm(q - c, axis=2).max())*1.02; s = V[ve].copy(); g += 1
            a = g*.7; R = np.array([[math.cos(a), 0, math.sin(a)], [0, 1, 0], [-math.sin(a), 0, math.cos(a)]]); d = np.ascontiguousarray((D.reshape(-1, 3) @ R.T).reshape(-1, 9).astype(np.float32)); q = np.ascontiguousarray(q)
            L.mirar(len(q), q.ctypes.data, len(d), d.ctypes.data, c.ctypes.data, e, W, s.ctypes.data); V[ve] = s
    ve = {n: [n in siempre or n in fuera]*len(m.piezas[n]['caras']) for n in m.orden}
    for (n, k), v in zip(de, V):
        if v: ve[n][k] = True
    return ve
