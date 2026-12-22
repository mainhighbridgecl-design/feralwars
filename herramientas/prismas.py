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
    a = np.asarray(a, float); n = float(np.linalg.norm(a))
    return a/n if n > 1e-9 else a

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


class Modelo:
    def __init__(s, nombre, semilla=7):
        s.nombre = nombre; s.piezas = {}; s.orden = []; s.mats = {}; s.clips = []; s.az = random.Random(semilla); s.act = None
        s.jit, s.jit_p = 0.035, 0.05        # variación de tono por cara y por forma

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

    # -------------------------------------------------------------- animaciones
    def clip(s, nombre, dur, pose, fps=30): s.clips.append((nombre, dur, pose, fps))

    def reposo(s, n):
        p = s.piezas[n]; return p['pivote'] - (s.piezas[p['padre']]['pivote'] if p['padre'] else 0)

    # -------------------------------------------------------------- glb
    def escribir(s, ruta):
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
            for mt in dict.fromkeys(f[3] for f in q['caras']):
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
        anims = []
        for nombre, dur, pose, fps in s.clips:
            k = max(2, int(round(dur*fps)) + 1); ts = np.linspace(0, dur, k); pp = [pose(float(t)) for t in ts]; it = dato(ts.astype(np.float32), 'SCALAR', 5126, mm=True); ch, sa = [], []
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
        g = dict(asset=dict(version='2.0', generator='prismas.py'), scene=0, scenes=[dict(nodes=[ix[n] for n in s.orden if not s.piezas[n]['padre']])], nodes=nodos, meshes=mallas, materials=mats,
                 accessors=ac, bufferViews=bv, buffers=[dict(byteLength=len(buf))], extensionsUsed=['KHR_materials_emissive_strength'])
        if anims: g['animations'] = anims
        js = json.dumps(g, separators=(',', ':'), ensure_ascii=False).encode(); js += b' '*(-len(js) % 4)
        os.makedirs(os.path.dirname(os.path.abspath(ruta)), exist_ok=True)
        with open(ruta, 'wb') as f:
            f.write(struct.pack('<III', 0x46546C67, 2, 28 + len(js) + len(buf))); f.write(struct.pack('<II', len(js), 0x4E4F534A)); f.write(js); f.write(struct.pack('<II', len(buf), 0x004E4942)); f.write(buf)
        return dict(nodos=len(nodos), triangulos=tri, clips=len(anims), kb=(28 + len(js) + len(buf))//1024)

    def escribir_juego(s, ruta, fuera=(), sin_malla=(), fps=30, bajo=.30, ve=None):
        """El modelo para el juego: una sola malla con esqueleto (cada pieza es un hueso), para dibujarlo de una vez en el celular.

        El color de cada cara va en COLOR_0 (bytes sRGB, ya con la base del material) y el alfa dice de qué es: 1 = pelo o piel, 0.8 =
        metal, menos de 0.55 = brilla (alfa/0.4 = fuerza). Lo pinta juego3d/materiales/facetado.gdshader.
        fuera: piezas que no van (efectos sueltos). sin_malla: van solo como hueso (puntos de donde salen efectos). bajo: parte de los
        triángulos que se queda la segunda malla, «PielBaja», para los celulares viejos (0 = sin ella); o varias, {'PielMedia': .33,
        'PielBaja': .10}; con {'_': .33, 'Pluma': 1} cada pieza se queda con la parte que se le diga. ve: qué caras se ven alguna vez (aligerar.caras_vistas); las demás no van."""
        orden = [n for n in s.orden if n not in fuera]; ix = {n: i for i, n in enumerate(orden)}; lin = lambda c: np.asarray(c, float); srgb = lambda c: np.where(lin(c) <= .0031308, lin(c)*12.92, 1.055*np.maximum(lin(c), 1e-9)**(1/2.4) - .055)
        P, N, C, J, I = [], [], [], [], []
        for n in orden:
            if n in sin_malla: continue
            for k_, (p, nor, c, mt) in enumerate(s.piezas[n]['caras']):
                if ve is not None and not ve[n][k_]: continue
                q = s.mats[mt]
                if q['emis'] is not None: col = srgb(np.array(q['emis'])); al = min(.54, .4*q['fuerza'])
                else: col = np.clip(np.asarray(color8([(*c, 1.0)])[0][:3], float)/255*srgb(np.array(q['base'])), 0, 1); al = .8 if q['met'] > .2 else 1.0
                b = len(P)
                for x in p: P.append(x); N.append(nor); C.append((*col, al)); J.append(ix[n])
                for a in range(1, len(p) - 1): I.append((b, b + a, b + a + 1))
        P, N, C, J, I = np.array(P, np.float32), np.array(N, np.float32), np.round(np.array(C)*255).astype(np.uint8), np.array(J), np.array(I, np.uint32); mallas_ = [('Piel', P, N, C, J, I)]
        for nom_, parte in (bajo.items() if isinstance(bajo, dict) else [('PielBaja', bajo)] if bajo > 0 else []):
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
        for nom, p, nr, co, jo, ind in mallas_:
            jj = np.zeros((len(p), 4), np.uint8); jj[:, 0] = jo; ww = np.zeros((len(p), 4), np.uint8); ww[:, 0] = 255
            at = dict(POSITION=dato(p, 'VEC3', 5126, 34962, True), NORMAL=dato(nr, 'VEC3', 5126, 34962), COLOR_0=dato(co, 'VEC4', 5121, 34962, norm=True), JOINTS_0=dato(jj, 'VEC4', 5121, 34962), WEIGHTS_0=dato(ww, 'VEC4', 5121, 34962, norm=True))
            nodos.append(dict(name=nom, mesh=len(mallas), skin=0)); mallas.append(dict(name=nom, primitives=[dict(attributes=at, indices=dato(ind.reshape(-1), 'SCALAR', 5125, 34963), material=0)]))
        ib = np.tile(np.eye(4, dtype=np.float32), (len(orden), 1, 1))
        for n in orden: ib[ix[n], 3, :3] = -np.asarray(s.piezas[n]['pivote'], np.float32)      # por columnas, como pide glTF
        piel = dict(joints=list(range(len(orden))), inverseBindMatrices=dato(ib.reshape(-1, 16), 'MAT4', 5126), skeleton=ix[orden[0]]); anims = []
        for nombre, dur, pose, f0 in s.clips:
            k = max(2, int(round(dur*fps)) + 1); ts = np.linspace(0, dur, k); pp = [pose(float(t)) for t in ts]; it = dato(ts.astype(np.float32), 'SCALAR', 5126, mm=True); ch, sa = [], []
            for n in orden:
                r0 = s.reposo(n); e0 = np.ones(3)*s.piezas[n]['escala']; Q = [cuat(p[n]['r']) if n in p and 'r' in p[n] else np.array([0, 0, 0, 1.0]) for p in pp]
                for i in range(1, k):
                    if np.dot(Q[i], Q[i - 1]) < 0: Q[i] = -Q[i]
                X = [r0 + (np.asarray(p[n]['t']) if n in p and 't' in p[n] else 0) for p in pp]; E = [np.asarray(p[n]['s'], float)*np.ones(3) if n in p and 's' in p[n] else e0 for p in pp]
                for path, A, rep, tipo in (('rotation', Q, np.array([0, 0, 0, 1.0]), 'VEC4'), ('translation', X, r0, 'VEC3'), ('scale', E, e0, 'VEC3')):
                    A = np.array(A)
                    if np.abs(A - rep).max() < 1e-5: continue
                    if np.abs(A - A[0]).max() < 1e-5: ti, A = dato(np.zeros(1, np.float32), 'SCALAR', 5126, mm=True), A[:1]
                    else: ti = it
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
