"""El mismo dibujo de estudio.py, más rápido: normales, proyección y sombras en C con números de 32 bits, lo que no se mueve se prepara una sola vez, y la neblina y el
humo grandes se pintan a media resolución (son manchas suaves: no se nota). No toca estudio.py: al importarlo cambia Estudio.dibujar por esta versión.

    from caracol_rapido import fija;  tris_fijos = fija(tris)      # para la utilería que se repite cuadro a cuadro
"""
import ctypes, hashlib, math, os, subprocess, tempfile
import numpy as np, cv2
import estudio, vista
_C = r'''
#include <math.h>
#include <string.h>
static inline float mn(float a,float b){return a<b?a:b;} static inline float mx(float a,float b){return a>b?a:b;}
void normales(int n,const float*T,float*N){ for(int t=0;t<n;t++){ const float*v=T+t*9; float a=v[3]-v[0],b=v[4]-v[1],c=v[5]-v[2],d=v[6]-v[0],e=v[7]-v[1],f=v[8]-v[2]; float x=b*f-c*e,y=c*d-a*f,z=a*e-b*d,l=x*x+y*y+z*z; l=l>1e-24f?1.0f/sqrtf(l):0; N[t*3]=x*l;N[t*3+1]=y*l;N[t*3+2]=z*l; } }
/* qué triángulo se ve en cada punto. C: 0-2 cámara, 3-5 derecha, 6-8 arriba, 9-11 adelante, 12 foco */
void ids2(int W,int H,int n,const float*T,const float*C,float*IZ,int*ID){ float hw=W*.5f,hh=H*.5f,fo=C[12];
  for(int t=0;t<n;t++){ const float*p=T+t*9; float v[9]; int mal=0;
    for(int k=0;k<3;k++){ float a=p[k*3]-C[0],b=p[k*3+1]-C[1],c=p[k*3+2]-C[2]; float z=a*C[9]+b*C[10]+c*C[11]; if(z<=.02f){mal=1;break;} float iz=1/z; v[k*3]=hw+(a*C[3]+b*C[4]+c*C[5])*iz*fo; v[k*3+1]=hh-(a*C[6]+b*C[7]+c*C[8])*iz*fo; v[k*3+2]=iz; }
    if(mal) continue; float fx0=mn(v[0],mn(v[3],v[6])),fx1=mx(v[0],mx(v[3],v[6])),fy0=mn(v[1],mn(v[4],v[7])),fy1=mx(v[1],mx(v[4],v[7])); if(fx1<0||fy1<0||fx0>=W||fy0>=H) continue;
    int x0=(int)mx(0,fx0-.5f),y0=(int)mx(0,fy0-.5f),x1=(int)mn(W-1,fx1+.5f),y1=(int)mn(H-1,fy1+.5f); if(fx1-fx0<1&&(x0+.5f<fx0&&x0+1.5f>fx1)) continue; if(fy1-fy0<1&&(y0+.5f<fy0&&y0+1.5f>fy1)) continue;
    float ar=(v[3]-v[0])*(v[7]-v[1])-(v[6]-v[0])*(v[4]-v[1]); if(fabsf(ar)<1e-9f) continue; float ia=1/ar;
    float ax=(v[4]-v[7])*ia,bx=(v[7]-v[1])*ia, ay=(v[6]-v[3])*ia,by=(v[0]-v[6])*ia, a0=(v[3]*v[7]-v[6]*v[4])*ia,b0=(v[6]*v[1]-v[0]*v[7])*ia; int grande=(x1-x0)>12;
    for(int y=y0;y<=y1;y++){ float py=y+.5f,A=a0+ay*py,B=b0+by*py; int xa=x0,xb=x1;
      if(grande){ float l0=x0,l1=x1,e0[3]={A,B,1-A-B},e1[3]={ax,bx,-ax-bx}; for(int q=0;q<3;q++){ if(e1[q]>1e-9f) l0=mx(l0,-e0[q]/e1[q]-2); else if(e1[q]<-1e-9f) l1=mn(l1,-e0[q]/e1[q]+2); } xa=(int)l0; xb=(int)l1; if(l1<l0) continue; }
      float*z_=IZ+(size_t)y*W; int*i_=ID+(size_t)y*W;
      for(int x=xa;x<=xb;x++){ float px=x+.5f,a=((v[3]-px)*(v[7]-py)-(v[6]-px)*(v[4]-py))*ia,b=((v[6]-px)*(v[1]-py)-(v[0]-px)*(v[7]-py))*ia,c=1-a-b; if(a<0||b<0||c<0) continue; float z=a*v[2]+b*v[5]+c*v[8]; if(z>z_[x]){z_[x]=z;i_[x]=t;} } } } }
/* mapa de sombras. M: 3 filas de 4; B: cuánto brilla cada triángulo (lo que brilla más que lim no hace sombra) */
void mapa2(int R,int n,const float*T,const float*M,const float*B,float lim,float*Z){
  for(int t=0;t<n;t++){ if(B[t]>=lim) continue; const float*p=T+t*9; float v[9]; for(int k=0;k<3;k++) for(int q=0;q<3;q++) v[k*3+q]=M[q*4]*p[k*3]+M[q*4+1]*p[k*3+1]+M[q*4+2]*p[k*3+2]+M[q*4+3];
    float fx0=mn(v[0],mn(v[3],v[6])),fx1=mx(v[0],mx(v[3],v[6])),fy0=mn(v[1],mn(v[4],v[7])),fy1=mx(v[1],mx(v[4],v[7])); if(fx1<0||fy1<0||fx0>=R||fy0>=R) continue;
    int x0=(int)mx(0,fx0-.5f),y0=(int)mx(0,fy0-.5f),x1=(int)mn(R-1,fx1+.5f),y1=(int)mn(R-1,fy1+.5f); if(fx1-fx0<1&&(x0+.5f<fx0&&x0+1.5f>fx1)) continue; if(fy1-fy0<1&&(y0+.5f<fy0&&y0+1.5f>fy1)) continue;
    float ar=(v[3]-v[0])*(v[7]-v[1])-(v[6]-v[0])*(v[4]-v[1]); if(fabsf(ar)<1e-9f) continue; float ia=1/ar; float ax=(v[4]-v[7])*ia,bx=(v[7]-v[1])*ia; int grande=(x1-x0)>12;
    for(int y=y0;y<=y1;y++){ float py=y+.5f; int xa=x0,xb=x1;
      if(grande){ float A=(v[3]*(v[7]-py)-v[6]*(v[4]-py))*ia,D=(v[6]*(v[1]-py)-v[0]*(v[7]-py))*ia,l0=x0,l1=x1,e0[3]={A,D,1-A-D},e1[3]={ax,bx,-ax-bx}; for(int q=0;q<3;q++){ if(e1[q]>1e-9f) l0=mx(l0,-e0[q]/e1[q]-2); else if(e1[q]<-1e-9f) l1=mn(l1,-e0[q]/e1[q]+2); } xa=(int)l0; xb=(int)l1; if(l1<l0) continue; }
      float*z_=Z+(size_t)y*R;
      for(int x=xa;x<=xb;x++){ float px=x+.5f,a=((v[3]-px)*(v[7]-py)-(v[6]-px)*(v[4]-py))*ia,b=((v[6]-px)*(v[1]-py)-(v[0]-px)*(v[7]-py))*ia,c=1-a-b; if(a<0||b<0||c<0) continue; float z=a*v[2]+b*v[5]+c*v[8]; if(z<z_[x]) z_[x]=z; } } } }
/* pasa lo pintado a media resolución a la grande */
void dobla(int w,int h,const float*A3,const float*I3,const float*C1,float*A,float*I,float*C){ int W=w*2; for(int y=0;y<h;y++){ for(int x=0;x<w;x++){ int k=y*w+x; float c=C1[k]; const float*a=A3+k*3,*i=I3+k*3; if(c==0&&a[0]==0&&a[1]==0&&a[2]==0) continue;
      for(int s=0;s<2;s++) for(int q=0;q<2;q++){ int j=(y*2+s)*W+x*2+q; C[j]=c; for(int e=0;e<3;e++){ A[j*3+e]=a[e]; I[j*3+e]=i[e]; } } } } }
void mitad(int w,int h,const float*Z,float*z){ int W=w*2; for(int y=0;y<h;y++) for(int x=0;x<w;x++) z[y*w+x]=Z[(size_t)(y*2)*W+x*2]; }
'''
def _lib():
    if _lib.x is None:
        f = os.path.join(tempfile.gettempdir(), 'caracol_rapido_' + hashlib.md5(_C.encode()).hexdigest()[:10])
        if not os.path.exists(f + '.so'): open(f + '.c', 'w').write(_C); t = f'{f}.{os.getpid()}.so'; subprocess.run(['gcc', '-O3', '-march=native', '-ffast-math', '-shared', '-fPIC', '-o', t, f + '.c', '-lm'], check=True); os.replace(t, f + '.so')
        L = ctypes.CDLL(f + '.so'); p, i, r = ctypes.c_void_p, ctypes.c_int, ctypes.c_float; L.normales.argtypes = [i, p, p]; L.ids2.argtypes = [i, i, i, p, p, p, p]; L.mapa2.argtypes = [i, i, p, p, p, r, p]; L.dobla.argtypes = [i, i] + [p]*6; L.mitad.argtypes = [i, i, p, p]; _lib.x = L
    return _lib.x
_lib.x = None
f32 = lambda a: np.ascontiguousarray(np.asarray(a, np.float32)); ptr = lambda a: a.ctypes.data
class Fija(tuple): pass
def fija(q):
    """(T, C, E, M) -> lo mismo en 32 bits y con las normales hechas."""
    if isinstance(q, Fija): return q
    T, C, E, M = q; T = f32(np.asarray(T).reshape(-1, 9)); N = np.empty((len(T), 3), np.float32); _lib().normales(len(T), ptr(T), ptr(N)); E = f32(E); return Fija((T, N, f32(C), E, f32(M), E.max(1) if len(E) else np.zeros(0, np.float32)))
def corrida(q, d):
    """Una copia de lo ya preparado, movida."""
    return Fija((q[0] + np.tile(f32(d), 3), *q[1:]))
_LUT = (lambda x: (np.where(x <= .0031308, x*12.92, 1.055*np.power(np.maximum(x, 1e-9), 1/2.4) - .055)*255 + .5).astype(np.uint8))(np.arange(4096)/4095)
_viejo = estudio.Estudio.dibujar
def dibujar(s, tris, cam, fov=32.0, amb=estudio.ALBA, luces=(), particulas=None, planos=None, glow=1.0, corre=(0, 0), centro=(0, 1.8, 0), radio=5.2, brillo=1.0, emblema=None, vineta=.55):
    L_, X = estudio._lib(), _lib(); W, H, R = s.W*s.ss, s.H*s.ss, s.R; L = [fija(q) for q in (tris if isinstance(tris, list) else [tris]) if len(q[0])]
    TT, NN, CC, EE, ME, BR = L[0] if len(L) == 1 else (np.concatenate([q[k] for q in L]) for k in range(6)); pos, r, u, f = cam; foc = (H/2)/math.tan(math.radians(fov)/2); CA = f32(np.concatenate([pos, r, u, f, [foc]]))
    B = s.__dict__.setdefault('_buf', {})
    def b(n, forma, v, t=np.float32):
        a = B.get(n)
        if a is None or a.shape != forma: a = B[n] = np.empty(forma, t)
        a.fill(v); return a
    IZ = b('iz', (H, W), 0); ID = b('id', (H, W), -1, np.int32); X.ids2(W, H, len(TT), ptr(TT), ptr(CA), ptr(IZ), ptr(ID))
    d = amb['clave'][0]; a1 = np.cross([0, 1, 0], d); a1 /= np.linalg.norm(a1); a2 = np.cross(d, a1); c = np.asarray(centro, float); k = R/(2*radio)
    MF = f32([[*(a1*k), R/2 - np.dot(a1, c)*k], [*(a2*k), R/2 - np.dot(a2, c)*k], [*(-d), 60 + np.dot(d, c)]]).copy(); SM = b('sm', (R, R), 1e9); X.mapa2(R, len(TT), ptr(TT), ptr(MF), ptr(BR), 1e9 if s.sin_sombra is None else s.sin_sombra, ptr(SM))
    luz = f32(np.concatenate([d, amb['clave'][1], amb['relleno'][0], amb['relleno'][1], amb['contraluz'][0], amb['contraluz'][1], amb['amb'][0], amb['amb'][1], amb['borde']]))
    env = f32(np.concatenate([*amb['cielo'], amb['sol'][0], amb['sol'][1], [amb['nubes'], amb['estrellas']], amb['lejos']])); g = amb['piso']
    gr = f32(np.concatenate([g['piedra'], g['junta'], g['oro'], [corre[0], corre[1], g['emblema'] if emblema is None else emblema, g['reflejo'], g['niebla'], g['baldosa']]]))
    PL = f32(np.array([[*p, *(np.asarray(c_, float)*e_), al] for p, c_, e_, al in luces]).reshape(-1, 7)) if len(luces) else np.zeros((1, 7), np.float32)
    out, emi, zb = b('out', (H, W, 3), 0), b('emi', (H, W, 3), 0), b('zb', (H, W), 0); L_.sombrear(W, H, ptr(ID), ptr(TT), ptr(NN), ptr(CC), ptr(EE), ptr(ME), ptr(CA), ptr(luz), R, ptr(SM), ptr(MF), len(luces), ptr(PL), ptr(env), ptr(gr), ptr(out), ptr(emi), ptr(zb), s.ss)
    suma, imt, cob = b('suma', (H, W, 3), 0), b('imt', (H, W, 3), 0), b('cob', (H, W), 0); P = particulas
    if P is not None and len(P['pos']) and s.ss == 2:          # lo grande y difuso, a media resolución
        z = (np.asarray(P['pos'], float) - pos) @ f; g_ = (P['tam']*.5/np.maximum(z, 1e-3)*foc > 70) & (np.asarray(P['estira'], float) < 1.001)
        if g_.any():
            w, h = W//2, H//2; z2, s2, i2, c2 = b('z2', (h, w), 0), b('s2', (h, w, 3), 0), b('i2', (h, w, 3), 0), b('c2', (h, w), 0); X.mitad(w, h, ptr(zb), ptr(z2)); s._particulas({q: np.asarray(v)[g_] for q, v in P.items()}, None, pos, r, u, f, foc/2, w, h, z2, s2, i2, c2); X.dobla(w, h, ptr(s2), ptr(i2), ptr(c2), ptr(suma), ptr(imt), ptr(cob)); P = {q: np.asarray(v)[~g_] for q, v in P.items()}
    s._particulas(P, planos, pos, r, u, f, foc, W, H, zb, suma, imt, cob)
    ss = s.ss*s.H/720; q = cv2.resize(emi, (W//4, H//4), interpolation=cv2.INTER_AREA)*.5 + cv2.resize(suma, (W//4, H//4), interpolation=cv2.INTER_AREA)*.55
    g1, g2 = (cv2.GaussianBlur(q, (0, 0), x*ss) for x in (1.8, 6.0)); q4 = cv2.resize(q, None, fx=.25, fy=.25, interpolation=cv2.INTER_AREA); g3 = cv2.resize(cv2.GaussianBlur(q4, (0, 0), 15.0*ss/4), (q.shape[1], q.shape[0]), interpolation=cv2.INTER_LINEAR)
    bl = f32((g1*.50 + g2*.40 + g3*.30)*glow); U = np.zeros((s.H, s.W, 3), np.uint8); L_.salida(W, H, s.ss, ptr(out), ptr(imt), ptr(cob), ptr(suma), ptr(bl), bl.shape[1], bl.shape[0], brillo, vineta, .72, ptr(U), ptr(_LUT)); return U
estudio.Estudio.dibujar = dibujar
