"""Modelado por PRISMAS facetados (el nivel de los modelos de Astra: Mantis, Grifo, Dragón, Heraldo).

En vez de cajas pegadas, cada forma es un volumen con secciones que cambian (músculos, patas, cráneo), mechones con
quilla que se superponen (melena, flecos) y piezas de oro o de luz encima. Las piezas son rígidas, cada una con su punto
de giro, y las animaciones quedan grabadas dentro del .glb.

    m = Modelo("Leon_del_Alba")
    m.material("Pelo"); m.material("Sol", (1, .6, .1), emis=(1, .6, .1), fuerza=3)
    m.pieza("Lomo", (0, 1.5, 0))
    m.loft([ovalo(...), ovalo(...), ...], color)            # volumen por secciones
    m.mechon(p0, direccion, largo, ancho, grosor, c0, c1)   # mechón con quilla y punta
    m.hornear_luz()                                         # sombra de contacto en los colores de vértice
    m.clip("Idle_loop", 4.0, pose)                          # pose(t) -> {pieza: dict(r=matriz 3x3, t=desplaz., s=escala)}
    m.escribir("modelo.glb")

Ejes: y arriba, +z adelante; "D" es +x (como en los modelos de Astra). Todo se modela en la pose de reposo, en medidas
del mundo. Colores: lineales (usar rgb("#rrggbb")). En Godot el material necesita vertex_color_use_as_albedo = true.
"""
import ctypes, hashlib, json, math, os, random, struct, subprocess, tempfile
import numpy as np


# ------------------------------------------------------------------ ayudas
def V(x, y, z): return np.array((x, y, z), float)

def uni(a):
    a = np.asarray(a, float)
    if a.shape == (3,): x, y, z = a.tolist(); n = math.sqrt(x*x + y*y + z*z)
    else: n = float(np.linalg.norm(a))
    return a/n if n > 1e-9 else a

def cruz(a, b):
    """Producto cruz. Con dos vectores sueltos tarda la vigésima parte que np.cross, y animar son millones."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    if a.shape != (3,) or b.shape != (3,): return np.cross(a, b)
    a0, a1, a2 = a.tolist(); b0, b1, b2 = b.tolist(); return np.array((a1*b2 - a2*b1, a2*b0 - a0*b2, a0*b1 - a1*b0))

def mz(a, b, t): return np.asarray(a, float)*(1 - t) + np.asarray(b, float)*t

def rgb(h):
    h = h.lstrip('#'); c = np.array([int(h[i:i + 2], 16)/255 for i in (0, 2, 4)])
    return np.where(c <= 0.04045, c/12.92, ((c + 0.055)/1.055)**2.4)

def suave(u):
    u = min(1.0, max(0.0, u)); return u*u*(3 - 2*u)

def curva(claves, t):
    """Interpola [(t, valor)...] con tangentes suaves (Catmull-Rom); valor escalar o vector."""
    ts = [c[0] for c in claves]; vs = [np.asarray(c[1], float) for c in claves]
    if t <= ts[0]: return vs[0].copy() if vs[0].ndim else float(vs[0])
    if t >= ts[-1]: return vs[-1].copy() if vs[-1].ndim else float(vs[-1])
    i = 0
    while ts[i + 1] < t: i += 1
    h = ts[i + 1] - ts[i]; u = (t - ts[i])/h
    def tg(k):
        if k == 0 or k == len(ts) - 1: return vs[k]*0.0
        return (vs[k + 1] - vs[k - 1])/(ts[k + 1] - ts[k - 1])
    m0, m1 = tg(i)*h, tg(i + 1)*h; u2, u3 = u*u, u*u*u
    r = (2*u3 - 3*u2 + 1)*vs[i] + (u3 - 2*u2 + u)*m0 + (-2*u3 + 3*u2)*vs[i + 1] + (u3 - u2)*m1
    return r if r.ndim else float(r)

def rx(a):
    c, s = math.cos(a), math.sin(a); return np.array([[1, 0, 0], [0, c, -s], [0, s, c]], float)
def ry(a):
    c, s = math.cos(a), math.sin(a); return np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]], float)
def rz(a):
    c, s = math.cos(a), math.sin(a); return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]], float)
def giro(x=0.0, y=0.0, z=0.0):
    """Grados: x cabecea (positivo = hacia abajo/adelante), y gira a los lados, z ladea."""
    return ry(math.radians(y)) @ rx(math.radians(x)) @ rz(math.radians(z))
def eje_giro(e, a):
    e = uni(e); K = np.array([[0, -e[2], e[1]], [e[2], 0, -e[0]], [-e[1], e[0], 0]])
    return np.eye(3) + math.sin(a)*K + (1 - math.cos(a))*(K @ K)

def color8(C):
    """Colores de vértice en bytes sRGB, como todos los modelos del juego: Godot en modo Compatibilidad los lee así
    (si se escriben lineales, como pide glTF, se ven más oscuros y saturados de lo que son)."""
    C = np.clip(np.asarray(C, float), 0, 1); q = np.where(C <= .0031308, C*12.92, 1.055*np.power(np.maximum(C, 1e-9), 1/2.4) - .055); q[:, 3] = C[:, 3]
    return (q*255 + .5).astype(np.uint8)

def cuat(R):
    t = np.trace(R)
    if t > 0:
        s = math.sqrt(t + 1)*2; q = ((R[2, 1] - R[1, 2])/s, (R[0, 2] - R[2, 0])/s, (R[1, 0] - R[0, 1])/s, s/4)
    elif R[0, 0] > R[1, 1] and R[0, 0] > R[2, 2]:
        s = math.sqrt(1 + R[0, 0] - R[1, 1] - R[2, 2])*2; q = (s/4, (R[0, 1] + R[1, 0])/s, (R[0, 2] + R[2, 0])/s, (R[2, 1] - R[1, 2])/s)
    elif R[1, 1] > R[2, 2]:
        s = math.sqrt(1 + R[1, 1] - R[0, 0] - R[2, 2])*2; q = ((R[0, 1] + R[1, 0])/s, s/4, (R[1, 2] + R[2, 1])/s, (R[0, 2] - R[2, 0])/s)
    else:
        s = math.sqrt(1 + R[2, 2] - R[0, 0] - R[1, 1])*2; q = ((R[0, 2] + R[2, 0])/s, (R[1, 2] + R[2, 1])/s, s/4, (R[1, 0] - R[0, 1])/s)
    q = np.array(q); return q/np.linalg.norm(q)

# ------------------------------------------------------------------ secciones
def ovalo(c, ex, ey, rx_, ry1, ry2=None, n=10, p=2.5, fase=0.0, rx2=None):
    """Sección redondeada de n lados (superelipse): radio rx_ a los lados, ry1 hacia +ey y ry2 hacia -ey.
    rx2: radio lateral abajo (si es distinto al de arriba)."""
    ry2 = ry1 if ry2 is None else ry2; rx2 = rx_ if rx2 is None else rx2
    c, ex, ey = np.asarray(c, float), np.asarray(ex, float), np.asarray(ey, float); out = []
    for k in range(n):
        a = 2*math.pi*(k + fase)/n; ca, sa = math.cos(a), math.sin(a)
        u = math.copysign(abs(ca)**(2/p), ca); w = math.copysign(abs(sa)**(2/p), sa)
        r = rx_ if w >= 0 else rx_ + (rx2 - rx_)*min(1.0, -w*1.6)
        out.append(c + ex*u*r + ey*w*(ry1 if w >= 0 else ry2))
    return np.array(out)

def biselada(c, ex, ey, hw, hh, b=0.3, hw2=None, hh2=None):
    """Rectángulo con esquinas cortadas (8 puntos); hw2/hh2: medio ancho y alto de abajo."""
    c, ex, ey = np.asarray(c, float), np.asarray(ex, float), np.asarray(ey, float)
    w1, w2, h1, h2 = hw, hw if hw2 is None else hw2, hh, hh if hh2 is None else hh2; bb = b*min(hw, hh)
    uv = [(w1, h1 - bb), (w1 - bb, h1), (-w1 + bb, h1), (-w1, h1 - bb), (-w2, -h2 + bb), (-w2 + bb, -h2), (w2 - bb, -h2), (w2, -h2 + bb)]
    return np.array([c + ex*u + ey*w for u, w in uv])

def marco(d, arriba=(0, 1, 0)):
    """Ejes para una sección perpendicular a d: (lado, arriba)."""
    d = uni(d); a = np.asarray(arriba, float); a = a - d*np.dot(a, d)
    if np.linalg.norm(a) < 1e-6: a = np.array([1.0, 0, 0]) - d*d[0]
    a = uni(a); return np.cross(a, d), a


_AO_C = r'''
#include <math.h>
#include <stdlib.h>
#include <string.h>
typedef struct { float lo[3], hi[3]; int iz, n; } Nodo;
static const float* T; static int* Id; static Nodo* No; static int cn;
static void caja(int a, int b, float* lo, float* hi){
  for(int k=0;k<3;k++){lo[k]=1e30f;hi[k]=-1e30f;}
  for(int i=a;i<b;i++) for(int v=0;v<3;v++) for(int k=0;k<3;k++){ float x=T[Id[i]*9+v*3+k]; if(x<lo[k])lo[k]=x; if(x>hi[k])hi[k]=x; }
}
static int eje_; static int cmp(const void* a,const void* b){ const float*p=T+*(int*)a*9,*q=T+*(int*)b*9;
  float x=p[eje_]+p[eje_+3]+p[eje_+6], y=q[eje_]+q[eje_+3]+q[eje_+6]; return x<y?-1:x>y; }
static int armar(int a,int b){
  int id=cn++; caja(a,b,No[id].lo,No[id].hi);
  if(b-a<=4){No[id].iz=a;No[id].n=b-a;return id;}
  float e=0;int ej=0; for(int k=0;k<3;k++){float d=No[id].hi[k]-No[id].lo[k]; if(d>e){e=d;ej=k;}}
  eje_=ej; qsort(Id+a,b-a,sizeof(int),cmp); int m=(a+b)/2;
  No[id].n=0; int l=armar(a,m); int r=armar(m,b); (void)l; No[id].iz=r; return id;
}
static float choque(const float* o,const float* d,float tmax){   /* distancia al primer triangulo o tmax */
  float inv[3]={1/d[0],1/d[1],1/d[2]}; int pila[96],sp=0; pila[sp++]=0; float best=tmax;
  while(sp){ int i=pila[--sp]; Nodo* q=&No[i]; float t0=0,t1=best;
    for(int k=0;k<3;k++){ float a=(q->lo[k]-o[k])*inv[k],b=(q->hi[k]-o[k])*inv[k]; if(a>b){float s=a;a=b;b=s;} if(a>t0)t0=a; if(b<t1)t1=b; }
    if(t0>t1) continue;
    if(q->n){ for(int j=q->iz;j<q->iz+q->n;j++){ const float* t=T+Id[j]*9;
        float e1[3]={t[3]-t[0],t[4]-t[1],t[5]-t[2]},e2[3]={t[6]-t[0],t[7]-t[1],t[8]-t[2]};
        float p[3]={d[1]*e2[2]-d[2]*e2[1],d[2]*e2[0]-d[0]*e2[2],d[0]*e2[1]-d[1]*e2[0]};
        float det=e1[0]*p[0]+e1[1]*p[1]+e1[2]*p[2]; if(fabsf(det)<1e-12f) continue; float id=1/det;
        float s[3]={o[0]-t[0],o[1]-t[1],o[2]-t[2]}; float u=(s[0]*p[0]+s[1]*p[1]+s[2]*p[2])*id; if(u<0||u>1) continue;
        float r[3]={s[1]*e1[2]-s[2]*e1[1],s[2]*e1[0]-s[0]*e1[2],s[0]*e1[1]-s[1]*e1[0]};
        float v=(d[0]*r[0]+d[1]*r[1]+d[2]*r[2])*id; if(v<0||u+v>1) continue;
        float h=(e2[0]*r[0]+e2[1]*r[1]+e2[2]*r[2])*id; if(h>1e-4f&&h<best) best=h; } }
    else { pila[sp++]=q->iz; pila[sp++]=i+1; } }
  return best;
}
void preparar(const float* tri,int n){ T=tri; Id=malloc(n*sizeof(int)); No=malloc(2*n*sizeof(Nodo)+64); cn=0; for(int i=0;i<n;i++)Id[i]=i; armar(0,n); }
void soltar(void){ free(Id); free(No); }
/* luz de contacto: fraccion de cielo libre en cada punto; lo que tapa cerca pesa mas que lo que tapa lejos */
void ao(int m,const float* P,const float* N,int nd,const float* D,float dist,float suelo,float* out){
  for(int i=0;i<m;i++){ const float* n=N+i*3; float o[3]; for(int k=0;k<3;k++) o[k]=P[i*3+k]+n[k]*0.004f; float w=0,l=0;
    for(int j=0;j<nd;j++){ const float* d=D+j*3; float c=d[0]*n[0]+d[1]*n[1]+d[2]*n[2]; if(c<=0.03f) continue; w+=c;
      float t=choque(o,d,dist); if(suelo>-1e8f&&d[1]<0){ float g=(suelo-o[1])/d[1]; if(g>0&&g<t) t=g+dist*0.5f>dist?dist:g+dist*0.5f; }
      l+=c*(t>=dist?1.0f:0.75f*t/dist); }
    out[i]=w>0?l/w:1; } }
void rayos(int m,const float* O,const float* D,float tmax,float* out){ for(int i=0;i<m;i++) out[i]=choque(O+i*3,D+i*3,tmax); }
'''

def _lib():
    if _lib.x is None:
        f = os.path.join(tempfile.gettempdir(), 'prismas_' + hashlib.md5(_AO_C.encode()).hexdigest()[:10])
        if not os.path.exists(f + '.so'):
            open(f + '.c', 'w').write(_AO_C)
            subprocess.run(['gcc', '-O3', '-march=native', '-ffast-math', '-shared', '-fPIC', '-o', f + '.tmp.so', f + '.c', '-lm'], check=True)
            os.replace(f + '.tmp.so', f + '.so')
        L = ctypes.CDLL(f + '.so'); p = ctypes.c_void_p; i, fl = ctypes.c_int, ctypes.c_float
        L.preparar.argtypes = [p, i]; L.ao.argtypes = [i, p, p, i, p, fl, fl, p]; L.rayos.argtypes = [i, p, p, fl, p]; _lib.x = L
    return _lib.x
_lib.x = None


def _claves_utiles(A, tol):
    """Qué cuadros de una pista hacen falta para que unirlos con rectas no se aparte más que tol."""
    queda, pila = {0, len(A) - 1}, [(0, len(A) - 1)]
    while pila:
        a, b = pila.pop()
        if b - a < 2: continue
        u = np.arange(a + 1, b); w = ((u - a)/(b - a))[:, None]; e = np.abs(A[u] - (A[a]*(1 - w) + A[b]*w)).max(1); k = int(e.argmax())
        if e[k] > tol: queda.add(int(u[k])); pila += [(a, int(u[k])), (int(u[k]), b)]
    return tuple(sorted(queda))


_VE_C = r'''
#include <math.h>
#include <stdlib.h>
/* qué triángulos se ven desde una dirección (z mayor = más cerca). Se saltea los que miran para el otro lado */
void ver(int W,int n,const float*T,int*ve){ int m=W*W; float*Z=malloc(m*sizeof(float)); int*I=malloc(m*sizeof(int)); for(int i=0;i<m;i++){Z[i]=-1e30f;I[i]=-1;}
  for(int t=0;t<n;t++){ const float*v=T+t*9; float ar=(v[3]-v[0])*(v[7]-v[1])-(v[6]-v[0])*(v[4]-v[1]); if(ar<=1e-7f) continue; float ia=1/ar;
    float x0=fminf(v[0],fminf(v[3],v[6])),x1=fmaxf(v[0],fmaxf(v[3],v[6])),y0=fminf(v[1],fminf(v[4],v[7])),y1=fmaxf(v[1],fmaxf(v[4],v[7])); int a0=(int)x0,a1=(int)x1+1,b0=(int)y0,b1=(int)y1+1; if(a0<0)a0=0; if(b0<0)b0=0; if(a1>W)a1=W; if(b1>W)b1=W;
    for(int y=b0;y<b1;y++) for(int x=a0;x<a1;x++){ float px=x+.5f,py=y+.5f; float a=((v[3]-px)*(v[7]-py)-(v[6]-px)*(v[4]-py))*ia,b=((v[6]-px)*(v[1]-py)-(v[0]-px)*(v[7]-py))*ia,c=1-a-b; if(a<-.02f||b<-.02f||c<-.02f) continue;
      float z=a*v[2]+b*v[5]+c*v[8]; int k=y*W+x; if(z>Z[k]){Z[k]=z;I[k]=t;} } }
  for(int i=0;i<m;i++) if(I[i]>=0) ve[I[i]]++; free(Z); free(I); }
'''
def _lib_ve():
    if _lib_ve.x is None:
        f = os.path.join(tempfile.gettempdir(), 'prismas_ve_' + hashlib.md5(_VE_C.encode()).hexdigest()[:10])
        if not os.path.exists(f + '.so'):
            open(f + '.c', 'w').write(_VE_C); subprocess.run(['gcc', '-O3', '-march=native', '-ffast-math', '-shared', '-fPIC', '-o', f + '.tmp.so', f + '.c', '-lm'], check=True); os.replace(f + '.tmp.so', f + '.so')
        L = ctypes.CDLL(f + '.so'); L.ver.argtypes = [ctypes.c_int, ctypes.c_int, ctypes.c_void_p, ctypes.c_void_p]; _lib_ve.x = L
    return _lib_ve.x
_lib_ve.x = None


class Modelo:
    def __init__(s, nombre, semilla=7):
        s.nombre = nombre; s.piezas = {}; s.orden = []; s.mats = {}; s.clips = []; s.az = random.Random(semilla); s.act = None
        s.jit, s.jit_p = 0.035, 0.05        # variación de tono por cara y por forma
        s.blandas, s.escala = {}, 1.0       # piezas que se doblan como tela: nombre -> f(puntos en reposo) -> [(pieza, peso de cada punto)...]

    # -------------------------------------------------------------- materiales y piezas
    def material(s, nombre, base=(1, 1, 1), emis=None, fuerza=1.0, met=0.0, rug=0.75, alfa=1.0):
        s.mats[nombre] = dict(base=tuple(base), emis=emis, fuerza=fuerza, met=met, rug=rug, alfa=alfa)

    def pieza(s, nombre, pivote, padre=None, escala=1.0):
        """escala: tamaño en reposo (0.002 = escondida: efectos que solo aparecen en algunos clips)."""
        assert nombre not in s.piezas, nombre
        s.piezas[nombre] = dict(pivote=np.asarray(pivote, float), padre=padre, caras=[], escala=escala); s.orden.append(nombre); s.act = nombre
        return nombre

    def en(s, nombre): s.act = nombre; return s

    # -------------------------------------------------------------- formas
    def cara(s, pts, nor, col, mat): s.piezas[s.act]['caras'].append([np.asarray(pts, float), np.asarray(nor, float), np.asarray(col, float), mat])

    @staticmethod
    def _normal(p):
        q = np.roll(p, -1, 0); return np.cross(p, q).sum(0) if len(p) > 3 else np.cross(p[1] - p[0], p[2] - p[0])

    def loft(s, secs, col, mat='Pelo', tapas=(True, True), jit=None, jit_p=None, hueco=False):
        """Une secciones de igual cantidad de puntos. col: un color, una lista (degradado a lo largo) o una función
        (u, k, centro, normal) -> color, con u de 0 a 1 a lo largo y k el lado. hueco: es un cuenco y se mira por dentro
        (el juego no dibuja las caras vistas por detrás)."""
        secs = [np.asarray(q, float) for q in secs]; n = len(secs[0]); m = len(secs) - 1
        jit = s.jit if jit is None else jit; jit_p = s.jit_p if jit_p is None else jit_p
        F = []
        for i in range(m):
            for k in range(n):
                k2 = (k + 1) % n; F.append(((i + 0.5)/m, k, np.array([secs[i][k], secs[i][k2], secs[i + 1][k2], secs[i + 1][k]])))
        if tapas[0]: F.append((0.0, -1, secs[0][::-1].copy()))
        if tapas[1]: F.append((1.0, -2, secs[-1].copy()))
        cen = np.mean([q.mean(0) for q in secs], 0); vol = 0.0
        for _, _, p in F:
            for a in range(1, len(p) - 1): vol += np.dot(p[0] - cen, np.cross(p[a] - cen, p[a + 1] - cen))
        base = 1 + s.az.uniform(-jit_p, jit_p)
        for u, k, p in F:
            if (vol < 0) != hueco: p = p[::-1]
            q = [p[0]]
            for x in p[1:]:
                if np.linalg.norm(x - q[-1]) > 1e-6: q.append(x)
            if len(q) > 1 and np.linalg.norm(q[0] - q[-1]) < 1e-6: q.pop()
            if len(q) < 3: continue
            p = np.array(q); nor = s._normal(p); a = np.linalg.norm(nor)
            if a < 1e-10: continue
            nor = nor/a
            if callable(col): c = col(u, k, p.mean(0), nor)
            elif isinstance(col, (list, tuple)):
                f = u*(len(col) - 1); i = min(int(f), len(col) - 2); c = mz(col[i], col[i + 1], f - i)
            else: c = col
            s.cara(p, nor, np.clip(np.asarray(c)*base*(1 + s.az.uniform(-jit, jit)), 0, 1), mat)

    def hueso(s, a, b, secs, col, mat='Pelo', lado=(1, 0, 0), n=10, p=2.5, **k):
        """Volumen a lo largo de a->b. secs: (t, medio ancho, radio adelante, radio atrás)."""
        a, b = np.asarray(a, float), np.asarray(b, float); d = uni(b - a); L = np.asarray(lado, float); L = uni(L - d*np.dot(L, d))
        ad = np.cross(d, L); ad = ad if ad[2] > 0 or (abs(ad[2]) < 1e-6 and ad[1] > 0) else -ad
        s.loft([ovalo(mz(a, b, q[0]) + (np.asarray(q[4]) if len(q) > 4 else 0), L, ad, q[1], q[2], q[3], n=n, p=p) for q in secs], col, mat, **k)

    def caja(s, c, ex, ey, ez, h, col, mat='Pelo', b=0.25, punta=(1.0, 1.0), **k):
        """Bloque con cantos cortados: medias medidas h=(x, y, z); punta: escala de la cara de adelante."""
        c = np.asarray(c, float); ex, ey, ez = (np.asarray(x, float) for x in (ex, ey, ez)); bz = b*min(h)
        def q(z, f): return biselada(c + ez*z, ex, ey, h[0]*f[0], h[1]*f[1], b)
        p = punta; r = 1 - bz/max(h[0], h[1])*0.9
        s.loft([q(-h[2], (r, r)), q(-h[2] + bz, (1, 1)), q(h[2] - bz, p), q(h[2], (p[0]*r, p[1]*r))], col, mat, **k)

    def mechon(s, p0, d, L, w, t, c0, c1=None, arriba=(0, 1, 0), dobla=(0, 0, 0), mat='Pelo', quilla=0.5, perfil=((0, .6), (.3, 1.0), (.66, .74), (1, 0)),
               punta=None, ladeo=0.0, jit=None, jit_p=0.09):
        """Mechón (o pluma, o placa en punta): nace en p0, sale hacia d y se dobla con dobla*u². La quilla mira hacia arriba.
        punta: material de brillo para el último tramo."""
        p0, d, g = np.asarray(p0, float), uni(d), np.asarray(dobla, float); c1 = c0 if c1 is None else c1
        secs = []
        for u, f in perfil:
            c = p0 + (d*u + g*u*u)*L; S, N = marco(d + 2*g*u, arriba)
            if ladeo: R = eje_giro(d + 2*g*u, ladeo); S, N = R @ S, R @ N
            secs.append(np.array([c + S*w*f, c + N*t*f, c - S*w*f, c - N*t*quilla*f]))
        if punta is None: s.loft(secs, [c0, c1], mat, (True, False), jit, jit_p)
        else:
            s.loft(secs[:-1], [c0, c1], mat, (True, True), jit, jit_p); s.loft(secs[-2:], c1 if isinstance(punta, str) else punta[1], punta if isinstance(punta, str) else punta[0], (False, False), 0, 0)

    def tubo(s, pts, radios, col, mat='Pelo', n=6, arriba=(0, 1, 0), aplana=1.0, tapas=(True, True), **k):
        """Tubo facetado por una línea de puntos; radio 0 al final = punta."""
        pts = [np.asarray(p, float) for p in pts]; secs = []; N = np.asarray(arriba, float)
        for i, p in enumerate(pts):
            d = uni(pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]); S, N = marco(d, N)
            secs.append(np.array([p + (S*math.cos(a) + N*aplana*math.sin(a))*radios[i] for a in (2*math.pi*(q + 0.5)/n for q in range(n))]))
        s.loft(secs, col, mat, tapas, **k)

    def gema(s, c, eje, r, h, col, mat, n=6, h2=None, arriba=(0, 1, 0), aplana=1.0, **k):
        """Gema: dos pirámides de n lados unidas por la base, a lo largo del eje."""
        c = np.asarray(c, float); eje = uni(eje); S, N = marco(eje, arriba); h2 = h if h2 is None else h2
        an = lambda f, z: np.array([c + eje*z + (S*math.cos(a) + N*aplana*math.sin(a))*r*f for a in (2*math.pi*(q + 0.5)/n for q in range(n))])
        s.loft([an(0, -h2), an(1, -h2*0.12), an(1, h*0.12), an(0, h)], col, mat, (False, False), **k)

    # -------------------------------------------------------------- superficie: marcas pegadas al cuerpo
    def _tris(s, nombres=None, sin=()):
        T = []
        for nm in (nombres or s.orden):
            for p, n, c, mt in s.piezas[nm]['caras']:
                if mt in sin: continue
                for a in range(1, len(p) - 1): T.append((p[0], p[a], p[a + 1]))
        return np.ascontiguousarray(np.array(T, np.float32))

    def pegar(s, nombres, origenes, direcciones, tmax=3.0):
        """Tira rayos contra las piezas nombradas; devuelve [(punto, normal)] o None donde no toca."""
        T = s._tris(nombres); L = _lib(); O = np.ascontiguousarray(np.array(origenes, np.float32)); D = np.ascontiguousarray(np.array([uni(d) for d in direcciones], np.float32))
        L.preparar(T.ctypes.data, len(T)); h = np.zeros(len(O), np.float32); L.rayos(len(O), O.ctypes.data, D.ctypes.data, tmax, h.ctypes.data); L.soltar()
        N = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); out = []
        for o, d, t in zip(O, D, h):
            if t >= tmax - 1e-4: out.append(None); continue
            p = o + d*t
            k = np.argmin(np.abs(np.sum((p - T[:, 0])*N, 1)/np.maximum(1e-9, np.linalg.norm(N, axis=1))) + np.linalg.norm(np.maximum(0, np.maximum(T.min(1) - p, p - T.max(1))), axis=1)*50)
            n = uni(N[k]); out.append((p.astype(float), n if np.dot(n, d) < 0 else -n))
        return out

    def trazo(s, puntos, ancho, alto, col, mat, perfil=None):
        """Marca en relieve sobre la superficie: puntos = [(punto, normal)] (de pegar); ancho con perfil a lo largo."""
        P = [q for q in puntos if q is not None]
        if len(P) < 2: return
        secs = []
        for i, (p, n) in enumerate(P):
            d = uni(P[min(i + 1, len(P) - 1)][0] - P[max(i - 1, 0)][0]); S = uni(np.cross(n, d)); u = i/(len(P) - 1)
            f = perfil(u) if perfil else math.sin(math.pi*min(1, max(0, 0.08 + 0.84*u)))
            secs.append(np.array([p + S*ancho*f - n*0.01, p + n*alto*(0.4 + 0.6*f), p - S*ancho*f - n*0.01]))
        s.loft(secs, col, mat, (True, True), 0.0, 0.0)

    # -------------------------------------------------------------- luz horneada
    def hornear_luz(s, sin_piezas=(), sin_mats=(), dist=0.75, dirs=110, minimo=0.34, gama=0.85, tinte=(1.0, 0.94, 0.9), suelo=0.0):
        """Oscurece los rincones (entre mechones, bajo el vientre, junto a las patas) en los colores de cada cara."""
        nom = [n for n in s.orden if n not in sin_piezas]; T = s._tris(nom, sin_mats); L = _lib(); L.preparar(T.ctypes.data, len(T))
        g = math.pi*(3 - math.sqrt(5)); D = []
        for i in range(dirs):
            y = 1 - 2*(i + 0.5)/dirs; r = math.sqrt(1 - y*y); D.append((r*math.cos(g*i), y, r*math.sin(g*i)))
        D = np.ascontiguousarray(np.array(D, np.float32)); F = [f for n in nom for f in s.piezas[n]['caras'] if f[3] not in sin_mats]
        P = np.ascontiguousarray(np.array([f[0].mean(0) for f in F], np.float32)); N = np.ascontiguousarray(np.array([f[1] for f in F], np.float32)); o = np.zeros(len(F), np.float32)
        L.ao(len(F), P.ctypes.data, N.ctypes.data, len(D), D.ctypes.data, dist, suelo, o.ctypes.data); L.soltar()
        tn = np.asarray(tinte)
        for f, a in zip(F, o):
            k = minimo + (1 - minimo)*float(a)**gama; f[2] = f[2]*k*(1 - (1 - tn)*(1 - k))
        return o

    # -------------------------------------------------------------- caras que nunca se ven
    def sacar_escondidas(s, fuera=(), por_clip=5, vistas=14, lado=900):
        """Para el juego: borra las caras que no se ven desde ningún lado en ninguna animación (lo que queda metido adentro de otra pieza). Dibuja
        el modelo en varios momentos de cada clip desde todo alrededor y se queda con las que aparecen aunque sea en un punto. Las caras vistas
        por detrás no cuentan ni tapan (el juego no las dibuja). fuera: piezas que no se tocan ni tapan (efectos). Devuelve (antes, después)."""
        N = [n for n in s.orden if n not in fuera]; T, D, J = [], [], []
        for j, n in enumerate(N):
            for k, f in enumerate(s.piezas[n]['caras']):
                p = f[0] - s.piezas[n]['pivote']
                for a in range(1, len(p) - 1): T.append((p[0], p[a], p[a + 1])); D.append(k); J.append(j)
        T, D, J = np.array(T), np.array(D), np.array(J); ve = np.zeros(len(T), np.int32); L = _lib_ve(); g = math.pi*(3 - math.sqrt(5)); poses = []
        for nom, dur, pose, _ in s.clips or [('', 1.0, lambda t: {}, 30)]:
            poses += [pose(dur*(i + .5)/por_clip) for i in range(por_clip)]
        for ip, o in enumerate(poses):
            M = {None: (np.eye(3), np.zeros(3))}
            for n in s.orden:
                q = o.get(n, {}); R, x = M[s.piezas[n]['padre'] if s.piezas[n]['padre'] else None]; e = np.asarray(q['s'], float)*np.ones(3) if 's' in q else np.ones(3)*s.piezas[n]['escala']; M[n] = (R @ (np.asarray(q['r'], float) if 'r' in q else np.eye(3))*e, x + R @ (s.reposo(n) + (np.asarray(q['t'], float) if 't' in q else 0)))
            A = np.array([M[n][0] for n in N]); B = np.array([M[n][1] for n in N]); W = np.einsum('tij,tvj->tvi', A[J], T) + B[J][:, None]; c = (W.min((0, 1)) + W.max((0, 1)))/2; r = np.linalg.norm(W - c, axis=2).max()*1.02
            for i in range(vistas):
                y = 1 - 1.75*(i + .5)/vistas; h = math.sqrt(max(0, 1 - y*y)); az = g*(i + ip*.37); d = np.array([h*math.cos(az), y, h*math.sin(az)]); S, U = marco(d, (0, 1, 0) if abs(y) < .95 else (1, 0, 0))
                q = np.ascontiguousarray(np.stack([((W - c) @ S/r*.5 + .5)*lado, ((W - c) @ U/r*.5 + .5)*lado, (W - c) @ d], 2).astype(np.float32)); L.ver(lado, len(q), q.ctypes.data, ve.ctypes.data)
        total = sum(len(s.piezas[n]['caras']) for n in N); queda = {(int(a), int(b)) for a, b in zip(J[ve > 0], D[ve > 0])}
        for j, n in enumerate(N): s.piezas[n]['caras'] = [f for k, f in enumerate(s.piezas[n]['caras']) if (j, k) in queda]
        return total, len(queda)

    # -------------------------------------------------------------- animaciones
    def clip(s, nombre, dur, pose, fps=30): s.clips.append((nombre, dur, pose, fps))

    def reposo(s, n):
        p = s.piezas[n]; return p['pivote'] - (s.piezas[p['padre']]['pivote'] if p['padre'] else 0)

    def _pesos(s, n, P, ix):
        """Huesos y pesos de los puntos P de la pieza n. Las rígidas siguen a su pieza; las blandas (capas, plumas) reparten entre las que dice su función."""
        J = np.zeros((len(P), 4), np.uint8 if len(ix) < 256 else np.uint16); W = np.zeros((len(P), 4)); J[:, 0] = ix[n]; W[:, 0] = 1          # con más de 255 huesos no caben en un byte
        if n in s.blandas:
            B, w = s.blandas[n](np.asarray(P, float)/s.escala); B = np.array([ix[b] for b in B]); w = np.asarray(w, float); k = np.argsort(-w, 1)[:, :4]; q = np.take_along_axis(w, k, 1); J[:, :k.shape[1]] = B[k]; W[:, :k.shape[1]] = q; W /= W.sum(1, keepdims=True); J[W < 1e-6] = 0
        W8 = np.floor(W*255 + .5).astype(int); W8[:, 0] += 255 - W8.sum(1); return J, W8.astype(np.uint8)

    # -------------------------------------------------------------- glb
    def escribir(s, ruta, piel=False, sueltas=()):
        """piel: en vez de una malla por pieza, una sola con esqueleto (cada pieza es un hueso) y una superficie por material. Hace falta si hay piezas
        blandas, y de paso Godot 4.7 no tuerce lo que se estira y gira a la vez. sueltas: piezas que van en otra malla, «PielEfectos» (humo, estelas),
        para que no hagan sombra ni les toque la simplificación automática de Godot."""
        buf = bytearray(); bv, ac = [], []
        def dato(a, tipo, comp, objetivo=None, mm=False, norm=False):
            while len(buf) % 4: buf.append(0)
            bv.append(dict(buffer=0, byteOffset=len(buf), byteLength=a.nbytes, **({'target': objetivo} if objetivo else {}))); buf.extend(a.tobytes())
            d = dict(bufferView=len(bv) - 1, componentType=comp, count=len(a), type=tipo)
            if norm: d['normalized'] = True
            if mm: d['min'] = [float(x) for x in np.atleast_1d(a.min(0))]; d['max'] = [float(x) for x in np.atleast_1d(a.max(0))]
            ac.append(d); return len(ac) - 1
        mats = []; im = {}
        for n, q in s.mats.items():
            d = dict(name=n, pbrMetallicRoughness=dict(baseColorFactor=[*q['base'], q['alfa']], metallicFactor=q['met'], roughnessFactor=q['rug']))
            if q['emis'] is not None:
                d['emissiveFactor'] = list(q['emis']); d['extensions'] = {'KHR_materials_emissive_strength': {'emissiveStrength': q['fuerza']}}
            if q['alfa'] < 1: d['alphaMode'] = 'BLEND'
            im[n] = len(mats); mats.append(d)
        nodos, mallas, ix, tri = [], [], {n: i for i, n in enumerate(s.orden)}, 0
        for n in s.orden:
            q = s.piezas[n]; t = s.reposo(n); d = dict(name=n, translation=[float(x) for x in t]); hijos = [ix[h] for h in s.orden if s.piezas[h]['padre'] == n]
            if hijos: d['children'] = hijos
            if q['escala'] != 1.0: d['scale'] = [q['escala']]*3
            pr = []
            for mt in dict.fromkeys(f[3] for f in q['caras']) if not piel else ():
                P, N, C, I = [], [], [], []
                for p, nor, c, m2 in q['caras']:
                    if m2 != mt: continue
                    b = len(P)
                    for x in p: P.append(x - q['pivote']); N.append(nor); C.append((*c, 1.0))
                    for a in range(1, len(p) - 1): I.append((b, b + a, b + a + 1))
                tri += len(I); I = np.array(I, np.uint32 if len(P) > 65535 else np.uint16).reshape(-1)
                pr.append(dict(attributes=dict(POSITION=dato(np.array(P, np.float32), 'VEC3', 5126, 34962, True), NORMAL=dato(np.array(N, np.float32), 'VEC3', 5126, 34962),
                                               COLOR_0=dato(color8(C), 'VEC4', 5121, 34962, norm=True)), indices=dato(I, 'SCALAR', 5125 if I.dtype == np.uint32 else 5123, 34963), material=im[mt]))
            if pr: d['mesh'] = len(mallas); mallas.append(dict(name=n, primitives=pr))
            nodos.append(d)
        extra = {}
        mallas = [] if piel else mallas; tri = 0 if piel else tri
        for nom, NN in ((('Piel', [n for n in s.orden if n not in sueltas]), ('PielEfectos', [n for n in s.orden if n in sueltas])) if piel else ()):
            pr = []
            for mt in s.mats:
                P, N, C, I, J, W, b = [], [], [], [], [], [], 0
                for n in NN:
                    Q = [f for f in s.piezas[n]['caras'] if f[3] == mt]
                    if not Q: continue
                    p = np.concatenate([f[0] for f in Q]); j, w = s._pesos(n, p, ix); P.append(p); J.append(j); W.append(w)
                    for f in Q:
                        k = len(f[0]); N.append(np.repeat(f[1][None], k, 0)); C.append(np.repeat(np.array([[*f[2], 1.0]]), k, 0)); I += [(b, b + a, b + a + 1) for a in range(1, k - 1)]; b += k
                if not I: continue
                tri += len(I); I = np.array(I, np.uint32 if b > 65535 else np.uint16).reshape(-1)
                pr.append(dict(attributes=dict(POSITION=dato(np.concatenate(P).astype(np.float32), 'VEC3', 5126, 34962, True), NORMAL=dato(np.concatenate(N).astype(np.float32), 'VEC3', 5126, 34962), COLOR_0=dato(color8(np.concatenate(C)), 'VEC4', 5121, 34962, norm=True),
                                               JOINTS_0=dato(np.concatenate(J), 'VEC4', 5121 if J[0].dtype == np.uint8 else 5123, 34962), WEIGHTS_0=dato(np.concatenate(W), 'VEC4', 5121, 34962, norm=True)), indices=dato(I, 'SCALAR', 5125 if I.dtype == np.uint32 else 5123, 34963), material=im[mt]))
            if pr: nodos.append(dict(name=nom, mesh=len(mallas), skin=0)); mallas.append(dict(name=nom, primitives=pr))
        if piel:
            ib = np.tile(np.eye(4, dtype=np.float32), (len(s.orden), 1, 1))
            for n in s.orden: ib[ix[n], 3, :3] = -np.asarray(s.piezas[n]['pivote'], np.float32)
            extra['skins'] = [dict(joints=list(range(len(s.orden))), inverseBindMatrices=dato(ib.reshape(-1, 16), 'MAT4', 5126), skeleton=ix[s.orden[0]])]
        anims = []
        for nombre, dur, pose, fps in s.clips:
            k = max(2, int(round(dur*(fps or f0))) + 1); ts = np.linspace(0, dur, k); pp = [pose(float(t)) for t in ts]; it = dato(ts.astype(np.float32), 'SCALAR', 5126, mm=True); ch, sa = [], []
            for n in s.orden:
                r0 = s.reposo(n); e0 = np.ones(3)*s.piezas[n]['escala']
                Q = [cuat(p[n]['r']) if n in p and 'r' in p[n] else np.array([0, 0, 0, 1.0]) for p in pp]
                for i in range(1, k):
                    if np.dot(Q[i], Q[i - 1]) < 0: Q[i] = -Q[i]
                X = [r0 + (np.asarray(p[n]['t']) if n in p and 't' in p[n] else 0) for p in pp]; E = [np.asarray(p[n]['s'], float)*np.ones(3) if n in p and 's' in p[n] else e0 for p in pp]
                for path, A, rep, tipo in (('rotation', Q, np.array([0, 0, 0, 1.0]), 'VEC4'), ('translation', X, r0, 'VEC3'), ('scale', E, e0, 'VEC3')):
                    A = np.array(A)
                    if np.abs(A - rep).max() < 1e-5: continue
                    sa.append(dict(input=it, output=dato(A.astype(np.float32), tipo, 5126), interpolation='LINEAR')); ch.append(dict(sampler=len(sa) - 1, target=dict(node=ix[n], path=path)))
            if ch: anims.append(dict(name=nombre, channels=ch, samplers=sa))
        while len(buf) % 4: buf.append(0)
        g = dict(asset=dict(version='2.0', generator='prismas.py'), scene=0, scenes=[dict(nodes=[ix[n] for n in s.orden if not s.piezas[n]['padre']] + list(range(len(s.orden), len(nodos))))], nodes=nodos, meshes=mallas, materials=mats,
                 accessors=ac, bufferViews=bv, buffers=[dict(byteLength=len(buf))], extensionsUsed=['KHR_materials_emissive_strength'], **extra)
        if anims: g['animations'] = anims
        js = json.dumps(g, separators=(',', ':'), ensure_ascii=False).encode(); js += b' '*(-len(js) % 4)
        os.makedirs(os.path.dirname(os.path.abspath(ruta)), exist_ok=True)
        with open(ruta, 'wb') as f:
            f.write(struct.pack('<III', 0x46546C67, 2, 28 + len(js) + len(buf))); f.write(struct.pack('<II', len(js), 0x4E4F534A)); f.write(js); f.write(struct.pack('<II', len(buf), 0x004E4942)); f.write(buf)
        return dict(nodos=len(nodos), triangulos=tri, clips=len(anims), kb=(28 + len(js) + len(buf))//1024)

    def _aligerar(s, P, N, C, J, I, total, peso, tono=46, poda=False, toscas=(), mas=None):
        """Una malla de unos `total` triángulos (pip install meshoptimizer). Se simplifica todo junto, así el detalle queda donde más se nota, sin
        mezclar piezas ni zonas de distinto color. peso: cuánto cuidar cada pieza (2 = como si midiera el doble; 0 = no va). tono: cuánto tienen
        que distinguirse dos colores (0-255) para que se respete el borde entre ellos. poda: borra también las partes sueltas más chicas que el error
        permitido (correas, remaches, escamas). toscas: piezas (número de hueso) hechas de chapas sueltas, que si no nunca bajan de cierta cuenta: se
        rehacen por volumen, sin respetar bordes ni colores (para la malla de lejos). mas: otros datos por vértice que también hay que llevar a las caras
        nuevas, (de qué mechón es, [medidas que se promedian], [números que se votan]); devuelve además (medidas, números) de cada vértice. No cambia
        ni la forma ni los colores."""
        import meshoptimizer as mo
        t = I[[peso.get(int(j), 1.0) > 0 for j in J[I[:, 0]]]]; j = J[t[:, 0]]; col = C[t[:, 0]].astype(int); zona = np.zeros(len(t), int); k = 0; tinte = np.zeros(len(t), int)
        for q in np.unique(j):                                                      # zonas de color: caras parecidas de una misma pieza (cada cara tiene un tono apenas distinto)
            m = np.where(j == q)[0]; jefes = []; tonos = []
            for f in m[np.argsort(-np.linalg.norm(np.cross(P[t[m, 1]] - P[t[m, 0]], P[t[m, 2]] - P[t[m, 0]]), axis=1))]:
                if q in toscas:                                                      # una sola zona, pero se recuerda de qué color era cada cara: después votan
                    d = [np.abs(col[f] - c).max() + 200*(col[f][3] != c[3]) for c in tonos]
                    if d and min(d) < 60: tinte[f] = int(np.argmin(d))
                    else: tinte[f] = len(tonos); tonos.append(col[f])
                    if jefes: zona[f] = jefes[0][1]; continue
                d = [np.abs(col[f] - c).max() + 200*(col[f][3] != c[3]) for c, _ in jefes]
                if d and min(d) < tono: zona[f] = jefes[int(np.argmin(d))][1]
                else: jefes.append((col[f], k)); zona[f] = k; k += 1
        v = P[t].reshape(-1, 3).astype(np.float64); u, inv = np.unique(np.concatenate([np.round(v, 4)*1e4, np.repeat(zona, 3)[:, None]], 1), axis=0, return_inverse=True); f = inv.reshape(-1, 3); ju = np.zeros(len(u), int); ju[f.reshape(-1)] = np.repeat(j, 3)
        u = u[:, :3]/1e4; x = np.array([u[k]*peso.get(int(q), 1.0) + (100.0*q, 0, 0) for k, q in enumerate(ju)], np.float32)              # las piezas, lejos una de otra
        ok = (f[:, 0] != f[:, 1]) & (f[:, 1] != f[:, 2]) & (f[:, 0] != f[:, 2]); f = f[ok].astype(np.uint32); zf = zona[ok]; tf = tinte[ok]; af = np.linalg.norm(np.cross(P[t[ok][:, 1]] - P[t[ok][:, 0]], P[t[ok][:, 2]] - P[t[ok][:, 0]]), axis=1); jt = j[ok]; ce = u[f].mean(1); cf = C[t[ok][:, 0]]; nf = N[t[ok][:, 0]]
        # cada pieza por separado, todas con el mismo error permitido: se busca el que deja la cuenta pedida
        G = [(q, f[ju[f[:, 0]] == q].reshape(-1)) for q in np.unique(ju)]
        def con(e):
            R = []
            for q, ind in G:
                w = np.unique(ind); xx = x[w]; ii = np.searchsorted(w, ind).astype(np.uint32); sal = np.zeros(len(ii), np.uint32)
                if q in toscas: n = mo.simplify_sloppy(sal, ii, np.ascontiguousarray(xx - xx.mean(0)), target_index_count=0, target_error=float(e/max(1e-6, np.ptp(xx, axis=0).max()))); R.append(w[sal[:n]].reshape(-1, 3)); continue
                n = mo.simplify(sal, ii, np.ascontiguousarray(xx - xx.mean(0)), target_index_count=0, target_error=float(e), options=mo.SIMPLIFY_ERROR_ABSOLUTE | (mo.SIMPLIFY_PRUNE if poda else 0)); R.append(w[sal[:n]].reshape(-1, 3))
            return R
        a, b = 1e-5, .2
        for _ in range(26):
            e = math.sqrt(a*b); R = con(e)
            if sum(map(len, R)) > total: a = e
            else: b = e
        if mas: me, m1, m2 = (np.asarray(q)[t[ok][:, 0]] for q in mas); mu = np.full(len(u), -1); mu[f.reshape(-1)] = np.repeat(me, 3)
        f2 = np.concatenate(con(b)); tri = u[f2]; nn = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0]); la = np.linalg.norm(nn, axis=1); ok = la > 1e-10; f2, tri, nn = f2[ok], tri[ok], nn[ok]/la[ok, None]; cm = tri.mean(1); zu = np.zeros(len(u), int); zu[f.reshape(-1)] = np.repeat(zf, 3); c2 = np.zeros((len(f2), 4), np.uint8)
        if mas: x1, x2 = np.zeros((len(f2), m1.shape[1]), np.float32), np.zeros((len(f2), m2.shape[1]), int)
        for q in np.unique(zu[f2[:, 0]]):                                           # el color: promedio de las caras viejas de su zona que tenía cerca y miraban para el mismo lado
            m = np.where(zu[f2[:, 0]] == q)[0]; o = np.where(zf == q)[0]; d = ((cm[m][:, None] - ce[o][None])**2).sum(-1); r2 = (la[ok][m]*.5)[:, None] + 1e-7; w = np.exp(-d/r2)*np.clip((nn[m][:, None]*nf[o][None]).sum(-1) + .3, .02, None) + 1e-12
            if mas:                                                                  # los otros datos: de las caras de su mismo mechón; en lo tosco, de las que más superficie tenían ahí
                g = w*af[o][None] if int(jt[o[0]]) in toscas else w*((me[o][None] == mu[f2[m, 0]][:, None]) + 1e-9); x1[m] = (g @ m1[o])/g.sum(1)[:, None]
                for k_ in range(m2.shape[1]): uq = np.unique(m2[o, k_]); x2[m, k_] = uq[np.stack([g[:, m2[o, k_] == v_].sum(1) for v_ in uq], 1).argmax(1)]
            if int(jt[o[0]]) in toscas:                                              # gana el color que más superficie tenía ahí: azul con ribete de oro sigue siendo azul, no beige
                w = w*af[o][None]; uq = np.unique(tf[o]); v_ = np.stack([w[:, tf[o] == k_].sum(1) for k_ in uq], 1); g_ = uq[v_.argmax(1)]; w = w*(tf[o][None] == g_[:, None]) + 1e-15*(tf[o][None] == g_[:, None])
                c2[m] = np.round((w[..., None]*cf[o][None]).sum(1)/w.sum(1)[:, None]).astype(np.uint8); c2[m, 3] = cf[o[(w > 0).argmax(1)], 3]; continue
            c2[m] = np.round((w[..., None]*cf[o][None]).sum(1)/w.sum(1)[:, None]).astype(np.uint8); c2[m, 3] = cf[o[0], 3] if len(np.unique(cf[o, 3])) == 1 else 255
        return (tri.reshape(-1, 3).astype(np.float32), np.repeat(nn, 3, 0).astype(np.float32), np.repeat(c2, 3, 0), np.repeat(ju[f2[:, 0]], 3), np.arange(len(tri)*3, dtype=np.uint32).reshape(-1, 3), *(((np.repeat(x1, 3, 0), np.repeat(x2, 3, 0)),) if mas else ()))

    def escribir_juego(s, ruta, fuera=(), sin_malla=(), fps=30, bajo=.30, sueltas=(), niveles=None, ralear=None, ve=None, efectos=None, velos=False, entera=None, mallas=None):
        """El modelo para el juego: una sola malla con esqueleto (cada pieza es un hueso), para dibujarlo de una vez en el celular.

        El color de cada cara va en COLOR_0 (bytes sRGB, ya con la base del material) y el alfa dice de qué es: 1 = pelo o piel, 0.8 =
        metal, menos de 0.55 = brilla (alfa/0.4 = fuerza). Lo pinta juego3d/materiales/facetado.gdshader.
        fuera: piezas que no van (efectos sueltos). sin_malla: van solo como hueso (puntos de donde salen efectos). bajo: parte de los
        triángulos que se queda la segunda malla, «PielBaja», para los celulares viejos (0 = sin ella); o varias, {'PielMedia': .33, 'PielBaja': .10};
        con {'_': .33, 'Pluma': 1} cada pieza se queda con la parte que se le diga. ve: qué caras se ven alguna vez (aligerar.caras_vistas).
        Para los monstruos comunes, que se ven de a muchos: sueltas = piezas que van en otra malla, «PielEfectos» (humo, estelas, monedas: el juego
        la muestra solo en los clips que la usan); niveles = [(nombre de la malla, triángulos, {pieza: peso}, tono[, poda, toscas])], en vez de `bajo`: mallas cada vez
        más livianas para cuando está lejos (peso 0 = esa pieza no va; más de 1 = conserva más detalle); ralear = (giro en radianes, lugar en
        bloques, escala), o una función pieza -> eso: borra las claves de animación que sobran, sin apartarse más que eso (y las de un efecto mientras no
        se ve). efectos = (triángulos, {pieza: peso}, tono): aligera también la malla de los efectos. velos: lo que deja ver a través (materiales con alfa) va
        en otra malla, «PielVelos», con su color y su alfa tal cual (juego3d/materiales/velo_elite.gdshader); si no, sale opaco. entera = lo mismo que efectos, pero para la malla de cerca («Piel»).
        mallas = las mallas ya hechas, [(nombre, P, N, C, J, I[, UV, UV2])], con J = lugar del hueso en s.orden sin los `fuera`: para los personajes que se visten por partes
        (maine_coon_juego.py). fps = None: cada animación con los cuadros con que se horneó."""
        orden = [n for n in s.orden if n not in fuera]; ix = {n: i for i, n in enumerate(orden)}; lin = lambda c: np.asarray(c, float); srgb = lambda c: np.where(lin(c) <= .0031308, lin(c)*12.92, 1.055*np.maximum(lin(c), 1e-9)**(1/2.4) - .055)
        def armar(NN, velo=False):
            P, N, C, J, I = [], [], [], [], []
            for n in NN:
                for k_, (p, nor, c, mt) in enumerate(s.piezas[n]['caras']):
                    if ve is not None and not ve[n][k_]: continue
                    q = s.mats[mt]
                    if velos and (q['alfa'] < 1) != velo: continue
                    if velo: col = np.clip(srgb(np.array(q['emis'] or q['base'])*q['fuerza']), 0, 1); al = q['alfa']
                    elif q['emis'] is not None: col = srgb(np.array(q['emis'])); al = min(.54, .4*q['fuerza'])
                    else: col = np.clip(np.asarray(color8([(*c, 1.0)])[0][:3], float)/255*srgb(np.array(q['base'])), 0, 1); al = .8 if q['met'] > .2 else 1.0
                    b = len(P)
                    for x in p: P.append(x); N.append(nor); C.append((*col, al)); J.append(ix[n])
                    for a in range(1, len(p) - 1): I.append((b, b + a, b + a + 1))
            return np.array(P, np.float32), np.array(N, np.float32), np.round(np.array(C)*255).astype(np.uint8), np.array(J), np.array(I, np.uint32)
        if mallas is None: P, N, C, J, I = armar([n for n in orden if n not in sin_malla and n not in sueltas]); mallas_ = [('Piel', P, N, C, J, I)]
        else: mallas_ = list(mallas); niveles, entera, velos = [], None, False
        for nom, total, peso, *mas in niveles or []: mallas_.append((nom, *s._aligerar(P, N, C, J, I, total, {ix[n]: w for n, w in peso.items() if n in ix}, *mas[:2], *[{ix[n] for n in q if n in ix} for q in mas[2:]])))
        if entera: mallas_[0] = ('Piel', *s._aligerar(P, N, C, J, I, entera[0], {ix[n]: w for n, w in entera[1].items() if n in ix}, *entera[2:]))
        if sueltas and mallas is None:
            q = armar([n for n in orden if n in sueltas])
            if efectos: q = s._aligerar(*q, efectos[0], {ix[n]: w for n, w in efectos[1].items() if n in ix}, *efectos[2:])
            mallas_.append(('PielEfectos', *q))
        if velos and any(s.mats[f[3]]['alfa'] < 1 for n in orden for f in s.piezas[n]['caras']): mallas_.append(('PielVelos', *armar(orden, True)))
        for nom_, parte in ([] if niveles is not None else bajo.items() if isinstance(bajo, dict) else [('PielBaja', bajo)] if bajo > 0 else []):
            import fast_simplification as fs
            Q = [[], [], [], [], []]; b = 0
            for j in np.unique(J):                                                   # pieza por pieza: se suelda, se simplifica y cada cara toma el color que gana entre las caras viejas que le quedan cerca
                t = I[J[I[:, 0]] == j]; u, inv = np.unique(np.round(P[t.reshape(-1)], 4), axis=0, return_inverse=True); f = inv.reshape(-1, 3).astype(np.int32); f = f[(f[:, 0] != f[:, 1]) & (f[:, 1] != f[:, 2]) & (f[:, 0] != f[:, 2])]
                pa_ = parte.get(orden[j], parte['_']) if isinstance(parte, dict) else parte; v2, f2 = (u.astype(np.float32), f) if len(f) < 24 or pa_ >= 1 else fs.simplify(u.astype(np.float32), f, 1 - pa_)
                if not len(f2): continue
                ce = P[t].mean(1); tri = v2[f2]; nn = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0]); la = np.linalg.norm(nn, axis=1); ok = la > 1e-9; tri, nn = tri[ok], nn[ok]/la[ok, None]; cm = tri.mean(1)
                nv = N[t[:, 0]]; cv = C[t[:, 0]].astype(np.int64); cl = (cv[:, 0]//20)*169 + (cv[:, 1]//20)*13 + cv[:, 2]//20; k = np.zeros(len(tri), int); m3 = len(tri)*3; W_ = np.array([[1/3, 1/3, 1/3], [.6, .2, .2], [.2, .6, .2], [.2, .2, .6], [.45, .45, .1], [.1, .45, .45], [.45, .1, .45]])
                for i_ in range(len(tri)):                                                # siete puntos votan: gana el color más repetido (así no aparece un manchón por una cara chica de al lado)
                    q_ = W_ @ tri[i_]; d_ = ((q_[:, None] - ce[None])**2).sum(-1) + .02*(1 - nv @ nn[i_]) - .05*np.minimum(0, (ce - cm[i_]) @ nn[i_]); g_ = d_.argmin(1); u_, c_ = np.unique(cl[g_], return_counts=True); g_ = g_[cl[g_] == u_[c_.argmax()]]; k[i_] = g_[d_[:, g_].min(0).argmin()]
                for d, x in zip(Q, (tri.reshape(-1, 3), np.repeat(nn, 3, 0), np.repeat(C[t[k, 0]], 3, 0), np.full(m3, j), np.arange(b, b + m3).reshape(-1, 3))): d.append(x)
                b += m3
            P2, N2, C2, J2, I2 = (np.concatenate(q) for q in Q); mallas_.append((nom_, P2.astype(np.float32), N2.astype(np.float32), C2, J2, I2.astype(np.uint32)))
        buf = bytearray(); bv, ac = [], []
        def dato(a, tipo, comp, objetivo=None, mm=False, norm=False):
            while len(buf) % 4: buf.append(0)
            a = np.ascontiguousarray(a); bv.append(dict(buffer=0, byteOffset=len(buf), byteLength=a.nbytes, **({'target': objetivo} if objetivo else {}))); buf.extend(a.tobytes()); d = dict(bufferView=len(bv) - 1, componentType=comp, count=len(a), type=tipo)
            if norm: d['normalized'] = True
            if mm: d['min'] = [float(x) for x in np.atleast_1d(a.min(0))]; d['max'] = [float(x) for x in np.atleast_1d(a.max(0))]
            ac.append(d); return len(ac) - 1
        nodos = []
        for n in orden:
            q = s.piezas[n]; d = dict(name=n, translation=[float(x) for x in s.reposo(n)]); hijos = [ix[h] for h in orden if s.piezas[h]['padre'] == n]
            if hijos: d['children'] = hijos
            if q['escala'] != 1.0: d['scale'] = [q['escala']]*3
            nodos.append(d)
        mallas = []
        for nom, p, nr, co, jo, ind, *uvs in mallas_:
            jj = np.zeros((len(p), 4), np.uint8 if np.max(jo) < 256 else np.uint16); jj[:, 0] = jo; ww = np.zeros((len(p), 4), np.uint8); ww[:, 0] = 255
            for n in s.blandas:                                                   # la tela reparte su peso entre varios huesos
                if n in ix and (jo == ix[n]).any(): k = np.where(jo == ix[n])[0]; jj[k], ww[k] = s._pesos(n, p[k], ix)
            at = dict(POSITION=dato(p, 'VEC3', 5126, 34962, True), NORMAL=dato(nr, 'VEC3', 5126, 34962), COLOR_0=dato(co, 'VEC4', 5121, 34962, norm=True), JOINTS_0=dato(jj, 'VEC4', 5121 if jj.dtype == np.uint8 else 5123, 34962), WEIGHTS_0=dato(ww, 'VEC4', 5121, 34962, norm=True), **{f'TEXCOORD_{k}': dato(np.asarray(uv, np.float32), 'VEC2', 5126, 34962) for k, uv in enumerate(uvs) if uv is not None})
            nodos.append(dict(name=nom, mesh=len(mallas), skin=0)); mallas.append(dict(name=nom, primitives=[dict(attributes=at, indices=dato(ind.reshape(-1), 'SCALAR', 5125, 34963), material=0)]))
        ib = np.tile(np.eye(4, dtype=np.float32), (len(orden), 1, 1))
        for n in orden: ib[ix[n], 3, :3] = -np.asarray(s.piezas[n]['pivote'], np.float32)      # por columnas, como pide glTF
        piel = dict(joints=list(range(len(orden))), inverseBindMatrices=dato(ib.reshape(-1, 16), 'MAT4', 5126), skeleton=ix[orden[0]]); anims = []
        for nombre, dur, pose, f0 in s.clips:
            k = max(2, int(round(dur*(fps or f0))) + 1); ts = np.linspace(0, dur, k); pp = [pose(float(t)) for t in ts]; it = dato(ts.astype(np.float32), 'SCALAR', 5126, mm=True); ch, sa = [], []; tiempos = {tuple(range(k)): it}
            for n in orden:
                r0 = s.reposo(n); e0 = np.ones(3)*s.piezas[n]['escala']; Q = [cuat(p[n]['r']) if n in p and 'r' in p[n] else np.array([0, 0, 0, 1.0]) for p in pp]
                for i in range(1, k):
                    if np.dot(Q[i], Q[i - 1]) < 0: Q[i] = -Q[i]
                X = [r0 + (np.asarray(p[n]['t']) if n in p and 't' in p[n] else 0) for p in pp]; E = [np.asarray(p[n]['s'], float)*np.ones(3) if n in p and 's' in p[n] else e0 for p in pp]; ra = ralear(n) if callable(ralear) else ralear
                if ra is not None and n in sueltas:                                    # mientras no se ve, se queda esperando donde va a aparecer (o donde se apagó)
                    ve_ = np.abs(np.array(E)).max(1) > .012; ve_[:-1] |= ve_[1:].copy(); ve_[1:] |= ve_[:-1].copy(); de = np.where(ve_)[0]
                    if not len(de): Q = [np.array([0, 0, 0, 1.0])]*k; X = [r0]*k
                    else: j_ = [int(i if ve_[i] else de[min(np.searchsorted(de, i), len(de) - 1)]) for i in range(k)]; Q = [Q[i] for i in j_]; X = [X[i] for i in j_]
                for path, A, rep, tipo in (('rotation', Q, np.array([0, 0, 0, 1.0]), 'VEC4'), ('translation', X, r0, 'VEC3'), ('scale', E, e0, 'VEC3')):
                    A = np.array(A); tol = 1e-5 if ra is None else ra[('rotation', 'translation', 'scale').index(path)]*(.5 if path == 'rotation' else 1)
                    if np.abs(A - rep).max() < tol: continue
                    if np.abs(A - A[0]).max() < tol: ti, A = dato(np.zeros(1, np.float32), 'SCALAR', 5126, mm=True), A[:1]
                    elif ra is None: ti = it
                    else:
                        q = _claves_utiles(A, tol)
                        if q not in tiempos: tiempos[q] = dato(ts[list(q)].astype(np.float32), 'SCALAR', 5126, mm=True)
                        ti, A = tiempos[q], A[list(q)]
                    sa.append(dict(input=ti, output=dato(A.astype(np.float32), tipo, 5126), interpolation='LINEAR')); ch.append(dict(sampler=len(sa) - 1, target=dict(node=ix[n], path=path)))
            if ch: anims.append(dict(name=nombre, channels=ch, samplers=sa))
        while len(buf) % 4: buf.append(0)
        raiz = [ix[n] for n in orden if not s.piezas[n]['padre']] + list(range(len(orden), len(nodos)))
        g = dict(asset=dict(version='2.0', generator='prismas.py'), scene=0, scenes=[dict(nodes=raiz)], nodes=nodos, meshes=mallas, skins=[piel], materials=[dict(name='Facetado', pbrMetallicRoughness=dict(baseColorFactor=[1, 1, 1, 1], metallicFactor=0, roughnessFactor=.8))],
                 accessors=ac, bufferViews=bv, buffers=[dict(byteLength=len(buf))])
        if anims: g['animations'] = anims
        js = json.dumps(g, separators=(',', ':'), ensure_ascii=False).encode(); js += b' '*(-len(js) % 4); os.makedirs(os.path.dirname(os.path.abspath(ruta)), exist_ok=True)
        with open(ruta, 'wb') as f:
            f.write(struct.pack('<III', 0x46546C67, 2, 28 + len(js) + len(buf))); f.write(struct.pack('<II', len(js), 0x4E4F534A)); f.write(js); f.write(struct.pack('<II', len(buf), 0x004E4942)); f.write(buf)
        return dict(huesos=len(orden), triangulos=[len(q[5]) for q in mallas_], vertices=[len(q[1]) for q in mallas_], clips=len(anims), kb=(28 + len(js) + len(buf))//1024)
