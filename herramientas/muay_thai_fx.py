"""El fuego y la electricidad de los dos peleadores Muay Thai, dentro de la luz de rayos de pantera_luz.py.

El fuego es el del uppercut del Cangrejo boxeador (cangrejo_especiales_video.py): las mismas bocanadas («fogata»), los mismos colores (FUEGO), el mismo tamaño que sube y baja (LLAMA),
las mismas chispas y las mismas brasas (CENIZA). Acá además alumbra de verdad: cada llamarada deja una luz que rebota en el piso y en ellos.
La electricidad es nueva: relámpagos dibujados con su corazón blanco y su resplandor (pinta_rayos), que cambian de forma veinte veces por segundo, con chispas, destellos y arcos.

    s = Sim(escena, clip, defs, W)              los emisores de un clip, puestos en el mundo
    L.foto(..., luces=[*luces, *s.focos(t)], extra=s.pintor(t))          una foto; también sirve para Filma.cuadro

defs: dict(emisores, luces, halos, nodos, rayos). Un nodo puede ser una pieza del modelo o una función del segundo que devuelve su matriz, medida desde el lugar del mob (mira a +z).
"""
import ctypes, hashlib, math, os, subprocess, sys, tempfile
import numpy as np, cv2
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI); sys.path.insert(0, os.path.join(AQUI, 'espectro_elementos'))
import vfx, pantera_luz as L
from vfx import emisor, luz, halo, tramo
from estudio import Estudio
V = lambda *a: np.array(a, float); TAU = 2*math.pi; Y = V(0, 1, 0)
lim = lambda x, a=0.0, b=1.0: a if x < a else b if x > b else x
suave = lambda x: (lambda u: u*u*(3 - 2*u))(lim(x))
uni = lambda v: np.asarray(v, float)/max(1e-9, float(np.linalg.norm(v)))
def ks(t, *C):
    """Valor de una curva en el segundo t: (segundo, valor[, forma]). forma: s suave, l recta, a acelera, d frena."""
    if t <= C[0][0]: return np.asarray(C[0][1], float) if np.ndim(C[0][1]) else float(C[0][1])
    for p, q in zip(C, C[1:]):
        if t < q[0]:
            u = (t - p[0])/(q[0] - p[0]); f = q[2] if len(q) > 2 else 's'; u = {'s': u*u*(3 - 2*u), 'l': u, 'a': u*u, 'd': 1 - (1 - u)**2}[f]; a, b = np.asarray(p[1], float), np.asarray(q[1], float); r = a + (b - a)*u; return r if np.ndim(r) else float(r)
    return np.asarray(C[-1][1], float) if np.ndim(C[-1][1]) else float(C[-1][1])

# ------------------------------------------------------------------------------ colores
# los del Cangrejo, tal cual
FUEGO = [[0, [2.7, 1.7, .7, 0]], [.08, [2.8, 1.25, .30, .50]], [.32, [2.6, .62, .08, .50]], [.68, [1.9, .20, .03, .30]], [1, [.6, .03, .02, 0]]]; LLAMA = [[0, .45], [.2, 1], [.7, .75], [1, .2]]
CENIZA = [[0, [3.4, 1.5, .4, 0]], [.12, [3.4, 1.4, .3, .95]], [.6, [2.4, .5, .08, .85]], [1, [.8, .06, .03, 0]]]; RASPA = [[0, [4.0, 3.0, 1.6, 1]], [.5, [3.6, 1.6, .3, .95]], [1, [2.0, .4, .1, 0]]]
BRAVO = [[0, [2.8, 1.7, .6, 0]], [.07, [2.8, 1.15, .24, .46]], [.28, [2.6, .52, .06, .46]], [.62, [1.7, .15, .02, .32]], [1, [.4, .02, .01, 0]]]          # el mismo fuego, más rojo por fuera: para las explosiones grandes
CHISPA_F = [[0, [4.0, 2.6, 1.2, 1]], [.45, [3.6, 1.0, .2, .95]], [1, [1.4, .1, .03, 0]]]; HUMO = [[0, [.16, .13, .14, 0]], [.2, [.16, .13, .14, .40]], [1, [.26, .24, .26, 0]]]; CRECE = [[0, .35], [.3, .85], [1, 1.55]]
LUZ_F = [[0, [3.0, 1.8, .7, .34]], [.5, [2.9, .9, .15, .20]], [1, [1.5, .2, .04, 0]]]
# electricidad: blanco azulado que se va a azul y a violeta
AZUL, CIAN, VIOLETA, BLANCO, CLARO_R = V(.10, .46, 2.6), V(.38, 1.40, 3.1), V(1.05, .42, 2.9), V(2.7, 3.2, 3.8), V(.55, 1.60, 3.3)
CHISPA_R = [[0, [3.2, 3.8, 4.4, 1]], [.35, [1.1, 2.3, 4.2, .95]], [.75, [.35, .70, 3.2, .7]], [1, [.4, .15, 1.6, 0]]]; MOTA_R = [[0, [.6, 1.8, 3.6, 0]], [.15, [.8, 2.2, 3.8, .95]], [.6, [.35, .9, 3.2, .75]], [1, [.4, .2, 1.8, 0]]]
PLASMA = [[0, [1.2, 2.4, 3.6, 0]], [.10, [.55, 1.7, 3.4, .34]], [.45, [.18, .65, 2.9, .28]], [.8, [.35, .20, 2.0, .15]], [1, [.2, .05, .8, 0]]]; HUMO_R = [[0, [.16, .18, .26, 0]], [.2, [.16, .18, .28, .30]], [1, [.26, .28, .36, 0]]]

# ------------------------------------------------------------------------------ los dibujos, en alta
def _nube(n, sem, base=3, capas=6, baja=.55):
    """Ruido suave en varias escalas, de 0 a 1."""
    s, k = np.zeros((n, n), np.float32), 1.0
    for i in range(capas): c = base*2**i + 1; s += cv2.resize(np.random.default_rng(sem*31 + i).random((min(c, n), min(c, n))).astype(np.float32), (n, n), interpolation=cv2.INTER_CUBIC)*k; k *= baja
    s = (s - s.mean())/(s.std()*4.2) + .5; return np.clip(s, 0, 1)
def _paso(a, b, x): t = np.clip((x - a)/(b - a), 0, 1); return t*t*(3 - 2*t)
def _bocanada(n, sem):
    """La bocanada de fuego del Cangrejo («fogata») con más dibujo: revuelta por dentro y deshilachada en el borde."""
    y, x = np.mgrid[0:n, 0:n].astype(np.float32); x, y = (x + .5)/n*2 - 1, 1 - (y + .5)/n*2; q1, q2 = _nube(n, sem, 3), _nube(n, sem + 5, 3); xx, yy = x + .62*(q1 - .5), y + .62*(q2 - .5); ar = np.clip((yy + .35)/1.2, 0, 1); d = np.sqrt((xx/(.68 - .28*ar))**2 + ((yy + .10)/.80)**2)
    v = cv2.remap(_nube(n, sem + 11, 4, 6, .62), ((x + .55*(q2 - .5) + 1)*n/2).astype(np.float32), ((1 - y - .55*(q1 - .5))*n/2).astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT); hilo = 1 - np.abs(v*2 - 1); a = np.clip(1.12 - d + .55*(v - .5), 0, 1)**1.15*(.40 + .34*v + .42*hilo**2.2)*_paso(1.0, .80, np.hypot(x, y)); c = np.clip(1 - d*1.35, 0, 1)
    return np.concatenate([np.stack([np.ones_like(a), .80 + .20*c, .62 + .38*c], -1), np.clip(a*1.12, 0, 1)[..., None]], -1).astype(np.float32)
def _lengua(n, sem):
    """Una lengua de fuego a lo largo de x: la cabeza a la derecha, la cola en hilachas."""
    y, x = np.mgrid[0:n, 0:n].astype(np.float32); x, y = (x + .5)/n*2 - 1, 1 - (y + .5)/n*2; q = _nube(n, sem, 3, 5); u = (x + 1)/2; yy = y + (.62*(q - .5) + .16*np.sin(u*7 + sem))*(1 - u)**.8; an = .34*np.sqrt(np.clip(1 - ((u - .74)/.24)**2, 0, 1))*(u > .74) + .34*np.clip(u/.74, 0, 1)**1.15*(u <= .74); d = np.abs(yy)/np.maximum(an, 1e-3); v = cv2.resize(_nube(n, sem + 3, 5), None, fx=1, fy=1)
    a = np.clip(1.15 - d, 0, 1)**1.2*_paso(.02, .34, u)*(.45 + .55*(1 - np.abs(v*2 - 1)))*_paso(1.0, .88, np.abs(x))*_paso(1.0, .8, np.abs(y)); c = np.clip(1 - d*1.5, 0, 1)*u; return np.concatenate([np.stack([np.ones_like(a), .80 + .20*c, .60 + .40*c], -1), np.clip(a*1.15, 0, 1)[..., None]], -1).astype(np.float32)
def _aro(n, sem=7):
    """El frente de un golpe de aire: un aro fino, cortado en hebras, que se deshace hacia adentro."""
    y, x = np.mgrid[0:n, 0:n].astype(np.float32); x, y = (x + .5)/n*2 - 1, (y + .5)/n*2 - 1; r, a = np.hypot(x, y), np.arctan2(y, x); az = np.random.default_rng(sem); h = sum(np.sin(a*k + f)*w for k, f, w in zip(az.integers(5, 60, 14), az.uniform(0, 6.28, 14), az.uniform(.3, 1, 14))); h = np.clip(.5 + h/6, 0, 1); b = .915 + .006*np.sin(a*5 + 1) + .004*np.sin(a*11); fino = np.exp(-((r - b)/.016)**2); cola = np.where(r < b, np.exp(-(b - r)/(.05 + .13*h)), 0)*(.25 + .75*h)*.55; al = np.clip(fino + cola, 0, 1)*_paso(1.0, .95, r); return np.concatenate([np.ones((n, n, 3)), al[..., None]], -1).astype(np.float32)
VARIAS = dict(fogata=4, lengua=3)
def _dibujos(n=256):
    if _dibujos.x is None:
        import texturas
        f = os.path.join(tempfile.gettempdir(), 'muay_thai_dibujos_v5_%d.npy' % n)
        if os.path.exists(f): _dibujos.x = np.load(f)
        else: _dibujos.x = np.ascontiguousarray(np.stack([texturas.textura(m, n) for m in texturas.NOMBRES] + [_bocanada(n, 40 + 17*i) for i in range(4)] + [_lengua(n, 90 + 13*i) for i in range(3)] + [_aro(n)]).astype(np.float32)); q = f'{f}.{os.getpid()}.npy'; np.save(q, _dibujos.x); os.replace(q, f)
        k = len(texturas.NOMBRES); vfx.TEX.update({f'fogata{i}': k + i for i in range(4)}); vfx.TEX.update({f'lengua{i}': k + 4 + i for i in range(3)}); vfx.TEX['aro'] = k + 7
    return _dibujos.x
_dibujos.x = None
import vista; _dibujos(); vista._texturas = _dibujos          # el pintor de estudio.py usa estos

# ------------------------------------------------------------------------------ el pintor de relámpagos
_C = r'''
#include <math.h>
#include <string.h>
#include <stdlib.h>
/* S: por tramo x0,y0,z0,w0,x1,y1,z1,w1,luz0,luz1,rayo ; R: por rayo r,g,b,corazon,halo,alcance. De cada rayo se guarda la distancia mas corta: las uniones no se notan. */
void rayos(int W,int H,int n,const float*S,int nr,const float*R,const float*Z,float*A){
  float*D=(float*)malloc(sizeof(float)*W*H*2); int i=0;
  while(i<n){ int id=(int)S[i*11+10], j=i; float mnx=1e9f,mny=1e9f,mxx=-1e9f,mxy=-1e9f; const float*r=R+id*6;
    while(j<n&&(int)S[j*11+10]==id){ const float*s=S+j*11; for(int k=0;k<2;k++){ float w=s[k*4+3]*r[5]; if(s[k*4]-w<mnx)mnx=s[k*4]-w; if(s[k*4]+w>mxx)mxx=s[k*4]+w; if(s[k*4+1]-w<mny)mny=s[k*4+1]-w; if(s[k*4+1]+w>mxy)mxy=s[k*4+1]+w; } j++; }
    int x0=mnx<0?0:(int)mnx,y0=mny<0?0:(int)mny,x1=mxx>W-1?W-1:(int)mxx,y1=mxy>H-1?H-1:(int)mxy; if(x1<x0||y1<y0){ i=j; continue; }
    int bw=x1-x0+1,bh=y1-y0+1; for(int k=0;k<bw*bh;k++){ D[k*2]=1e9f; D[k*2+1]=0; }
    for(int q=i;q<j;q++){ const float*s=S+q*11; if(s[2]<=.05f||s[6]<=.05f) continue; float wm=(s[3]>s[7]?s[3]:s[7])*r[5]; float ax=s[0],ay=s[1],dx=s[4]-ax,dy=s[5]-ay,l2=dx*dx+dy*dy+1e-6f;
      int sx0=(int)floorf(fminf(ax,s[4])-wm),sx1=(int)ceilf(fmaxf(ax,s[4])+wm),sy0=(int)floorf(fminf(ay,s[5])-wm),sy1=(int)ceilf(fmaxf(ay,s[5])+wm); if(sx0<x0)sx0=x0; if(sx1>x1)sx1=x1; if(sy0<y0)sy0=y0; if(sy1>y1)sy1=y1;
      for(int y=sy0;y<=sy1;y++) for(int x=sx0;x<=sx1;x++){ float px=x+.5f-ax,py=y+.5f-ay,t=(px*dx+py*dy)/l2; t=t<0?0:t>1?1:t; float ex=px-t*dx,ey=py-t*dy,w=s[3]+(s[7]-s[3])*t; if(w<.05f) continue; float d=sqrtf(ex*ex+ey*ey)/w; if(d>r[5]) continue;
        float z=s[2]+(s[6]-s[2])*t; int k=y*W+x; float f=1; if(Z[k]<1e8f){ float dz=Z[k]-z; if(dz<=-.02f) continue; f=(dz+.02f)/.10f; if(f>1)f=1; } float*o=D+((y-y0)*bw+(x-x0))*2; if(d<o[0]){ o[0]=d; o[1]=(s[8]+(s[9]-s[8])*t)*f; } } }
    for(int y=0;y<bh;y++) for(int x=0;x<bw;x++){ float*o=D+(y*bw+x)*2; if(o[0]>1e8f) continue; float d=o[0],e=1-d/r[5]; e=e<0?0:e; float c=fabsf(r[3])*expf(-d*d*.9f),h=r[4]*(.75f/(1+d*d*.55f)+.10f*expf(-d*.16f))*e*e*(3-2*e); float*a=A+((y+y0)*W+x+x0)*3; if(r[3]<0){ a[0]+=(c*3.4f+h*r[0])*o[1]; a[1]+=(c*2.35f+h*r[1])*o[1]; a[2]+=(c*.70f+h*r[2])*o[1]; } else { a[0]+=(c*3.0f+h*r[0])*o[1]; a[1]+=(c*3.35f+h*r[1])*o[1]; a[2]+=(c*3.9f+h*r[2])*o[1]; } }          /* corazon negativo: tibio, para el fuego */
    i=j; }
  free(D); }
'''
def _lib():
    if _lib.x is None:
        f = os.path.join(tempfile.gettempdir(), 'muay_thai_fx_' + hashlib.md5(_C.encode()).hexdigest()[:10])
        if not os.path.exists(f + '.so'): open(f + '.c', 'w').write(_C); t = f'{f}.{os.getpid()}.so'; subprocess.run(['gcc', '-O3', '-march=native', '-ffast-math', '-shared', '-fPIC', '-o', t, f + '.c', '-lm'], check=True); os.replace(t, f + '.so')
        _lib.x = ctypes.CDLL(f + '.so'); p, i = ctypes.c_void_p, ctypes.c_int; _lib.x.rayos.argtypes = [i, i, i, p, i, p, p, p]
    return _lib.x
_lib.x = None
f32 = lambda a: np.ascontiguousarray(np.asarray(a, np.float32))

def quiebra(P, az, chueco=.16, vueltas=5, fijo=False):
    """Una línea que se quiebra como un relámpago: a cada tramo le corre el medio, cada vez menos. P: puntos por los que tiene que pasar."""
    P = np.asarray(P, float)
    for _ in range(vueltas):
        d = P[1:] - P[:-1]; l = np.linalg.norm(d, axis=1, keepdims=True); r = az.normal(0, 1, d.shape); r -= d*((r*d).sum(1, keepdims=True)/np.maximum(l*l, 1e-9)); m = (P[1:] + P[:-1])/2 + r*l*chueco; Q = np.empty((len(P) + len(m), 3)); Q[0::2] = P; Q[1::2] = m; P = Q
    return P
class Rayos:
    """Los relámpagos de un cuadro. Cada uno con su color, su grosor (en bloques) y cuánto alumbra."""
    def __init__(s): s.P, s.R = [], []
    def linea(s, P, w=.012, col=AZUL, luz=1.0, corazon=1.0, halo=1.0, alcance=13.0, punta=.35):
        """P: los puntos. punta: cuánto queda del grosor en las puntas."""
        P = np.asarray(P, float); u = np.linspace(0, 1, len(P)); s.P.append((P, w*(punta + (1 - punta)*np.sin(np.pi*np.clip(u*.94 + .03, 0, 1))**.6), np.full(len(P), float(luz)))); s.R.append((*np.asarray(col, float), corazon, halo, alcance)); return P
    def rayo(s, a, b, az, w=.014, col=AZUL, luz=1.0, chueco=.17, vueltas=None, ramas=3, larga=.45, medio=(), halo=1.0, alcance=13.0, punta=.4, piso=None):
        """Un relámpago de a hasta b, con ramas. piso: a qué altura corre, si va pegado al suelo."""
        def baja(P):
            if piso is not None: P[:, 1] = piso + np.abs(P[:, 1] - piso)*.45
            return P
        a, b = np.asarray(a, float), np.asarray(b, float); L_ = float(np.linalg.norm(b - a)); n = vueltas or int(lim(round(math.log2(max(1.01, L_/.05))), 3, 8)); P = baja(quiebra([a, *medio, b], az, chueco, n - int(math.log2(len(medio) + 1)))); s.linea(P, w, col, luz, 1.0, halo, alcance, punta)
        for _ in range(ramas):
            i = int(az.integers(1, max(2, len(P) - 2))); d = uni(uni(P[min(len(P) - 1, i + 2)] - P[i]) + az.normal(0, .55, 3)); l = L_*larga*az.uniform(.35, 1.0)*(1 - .5*i/len(P)); Q = baja(quiebra([P[i], P[i] + d*l], az, chueco*1.15, max(2, n - 1))); s.linea(Q, w*.55, col, luz*.75, .8, halo*.8, alcance, .15)
        return P
    def arco(s, c, u, v, r, a0, a1, az, w=.012, col=AZUL, luz=1.0, tiembla=.06, n=26, halo=1.0, alcance=13.0):
        """Un arco de electricidad alrededor de c, en el plano u-v."""
        a = np.linspace(a0, a1, n); rr = r*(1 + az.normal(0, tiembla, n)); return s.linea(np.asarray(c, float) + np.outer(np.cos(a)*rr, u) + np.outer(np.sin(a)*rr, v) + az.normal(0, tiembla*r*.6, (n, 3)), w, col, luz, 1.0, halo, alcance)
    def suma(s, o): s.P += o.P; s.R += o.R; return s
    def mueve(s, W): s.P = [(p @ W[:3, :3].T + W[:3, 3], w, l) for p, w, l in s.P]; return s
def pinta_rayos(R, Z, CA, suma):
    if not R.P: return
    h, w = Z.shape; pos, r, u, f, foc = CA[:3], CA[3:6], CA[6:9], CA[9:12], float(CA[12]); S = []
    for i, (P, W_, L_) in enumerate(R.P):
        q = P - pos; z = q @ f; z2 = np.maximum(z, 1e-3); X = np.stack([w/2 + (q @ r)/z2*foc, h/2 - (q @ u)/z2*foc, z, np.maximum(W_/z2*foc, .42)], 1); S.append(np.concatenate([X[:-1], X[1:], L_[:-1, None], L_[1:, None], np.full((len(P) - 1, 1), i)], 1))
    S = f32(np.concatenate(S)); R_ = f32(R.R); _lib().rayos(w, h, len(S), S.ctypes.data, len(R_), R_.ctypes.data, f32(Z).ctypes.data, suma.ctypes.data)

# ------------------------------------------------------------------------------ partículas y resplandor sobre la foto
def junta(*P):
    """Varios montones de partículas en uno."""
    P = [p for p in P if p is not None and len(p['pos'])]
    if not P: return None
    o = {k: np.concatenate([np.asarray(p[k], float).reshape(len(p['pos']), *np.shape(P[0][k])[1:]) for p in P]) for k in P[0]}; o['add'] = o['add'].astype(bool); return o
def nada(): return {k: [] for k in ('pos', 'tam', 'rot', 'tex', 'col', 'add', 'suave', 'dir', 'estira')}
def pon(P, p, tam, col, tex='suave', add=True, su=.10, dir=None, est=1.0, rot=0.0): P['pos'].append(np.asarray(p, float)); P['tam'].append(tam); P['rot'].append(rot); P['tex'].append(vfx.TEX[tex]); P['col'].append(list(col)); P['add'].append(add); P['suave'].append(su); P['dir'].append(np.zeros(3) if dir is None else np.asarray(dir, float)); P['estira'].append(est)
def listo(P): o = {k: np.array(v, float) for k, v in P.items()}; o['add'] = o['add'].astype(bool); return o
def pintor(P=None, planos=(), R=None, brillo=1.0, antes=None, tapa=.86, techo=3.0, llama=1.0):
    """La función «extra» de pantera_luz: agrega partículas, planos y relámpagos a la foto todavía sin revelar. antes: otra función extra que va primero (humo, niebla)."""
    def f(im, Z, CA):
        if antes is not None: im = antes(im, Z, CA)
        h, w = Z.shape; suma, imt, cob = np.zeros((h, w, 3), np.float32), np.zeros((h, w, 3), np.float32), np.zeros((h, w), np.float32); pos, r, u, f_, foc = CA[:3], CA[3:6], CA[6:9], CA[9:12], float(CA[12])
        Estudio._particulas(P, list(planos), pos, r, u, f_, foc, w, h, np.ascontiguousarray(Z.astype(np.float32)), suma, imt, cob)
        if not suma.any() and (R is None or not R.P) and not cob.any(): return im
        sombra = suma.max(2)          # cuánto tapa lo de atrás: se mide antes de bajarle la luz
        if llama != 1: suma *= llama
        if techo: m = suma.max(2, keepdims=True); suma *= (techo*(1 - np.exp(-m/techo)) + .10*m)/np.maximum(m, 1e-6)          # donde se juntan muchas llamas no se quema todo a blanco: se siguen viendo por dentro
        if R is not None: pinta_rayos(R, Z, CA, suma)
        q = cv2.resize(suma, (max(1, w//4), max(1, h//4)), interpolation=cv2.INTER_AREA)*.55; k = h/720/2; g = lambda x: cv2.GaussianBlur(q, (0, 0), x*k); bl = cv2.resize(g(1.8)*.32 + g(6)*.22 + g(15)*.11 + g(38)*.035, (w, h), interpolation=cv2.INTER_LINEAR)
        tapa_ = (1 - np.exp(-np.maximum(sombra, suma.max(2))*.62))[..., None]*tapa; return (im*(1 - cob[..., None]) + imt)*(1 - tapa_) + suma + bl*brillo          # la llama tapa un poco lo que tiene detrás, como en el juego: sobre un fondo azul sale naranja y no rosada
    return f

def aro(t0, dura, r0, r1, color, nodo='Mundo', pos=(0, .05, 0), alfa=1.0, mira='y', **k): return dict(dict(t0=t0, dura=dura, r=(r0, r1), color=color, nodo=nodo, pos=pos, alfa=alfa, mira=mira), **k)
def mancha(t0, dura, r, color, nodo='Mundo', pos=(0, 0, 0), alfa=.8, **k): return dict(dict(t0=t0, dura=dura, r=r, color=color, nodo=nodo, pos=pos, alfa=alfa), **k)
def reparte(E):
    """Cada emisor de llamas se reparte entre varios dibujos, para que no se note que se repiten."""
    o = []
    for e in E:
        n = VARIAS.get(e['tex'], 1); o += [e] if n == 1 or e['cantidad'] < 2*n else [dict(e, tex=f"{e['tex']}{i}", cantidad=e['cantidad']//n + (i < e['cantidad'] % n)) for i in range(n)]
    return o
class Sim(vfx.Simulador):
    """Los emisores de un clip, puestos en el mundo con W. vuelve: el clip es un bucle de esos segundos."""
    suelo = -.005
    def __init__(s, esc, clip, defs, W=None, fps=30, dura=None, lazo=None):
        defs = dict(defs, emisores=reparte(defs.get('emisores', []))); super().__init__(esc, dict(dict(emisores=[], luces=[], halos=[], nodos={}, rayos=[], suelto=[], aros=[], manchas=[]), **defs), fps); s.W = np.eye(4) if W is None else np.asarray(W, float); s.lazo, s.dura = lazo, dura; s.fijar(clip)
    def _t(s, t): return t % s.lazo if s.lazo else lim(t, 0.0, s.dura) if s.dura else max(0.0, t)
    def mundo(s, t):
        k = int(round(t*s.fps*2)); c = (s.anim, k)
        if c not in s.cache: m = s.esc.pose(s.anim, s._t(k/(s.fps*2))); s.cache[c] = {i: s.W @ x for i, x in (m.items() if isinstance(m, dict) else enumerate(m))}
        return s.cache[c]
    def nodo(s, t, n):
        v = s.defs['nodos'].get(n)
        if v is not None: return s.W @ v(t)
        if n == 'Mundo': return s.W
        k = t*s.fps*2; a = math.floor(k + 1e-6); f = k - a; i = s.idx[n]; A = s.mundo(a/(s.fps*2))[i]; return A if f < 1e-3 else A*(1 - f) + s.mundo((a + 1)/(s.fps*2))[i]*f
    def _borde(s, e, t): v = e.get('ventana'); return (v[0] if 0 <= t - v[0] <= e['vida'] else None) if e['una_vez'] and v else super()._borde(e, t)
    def _pt(s, n, t, p): M = s.nodo(t, n); return M[:3, :3] @ np.asarray(p, float) + M[:3, 3]
    def punto(s, t, n, p=(0, 0, 0)): M = s.nodo(t, n); return M[:3, :3] @ np.asarray(p, float) + M[:3, 3]
    def focos(s, t, k=1.0):
        """Las luces como focos de pantera_luz: alumbran con la distancia, como una llama de verdad."""
        return [L.farol(p, np.asarray(c)*e*a*.42*k, .10 + .03*a) for p, c, e, a in s.luces(t)]
    def cuadro(s, t):
        """(partículas, planos, relámpagos) de ese segundo, ya en el mundo."""
        P, pl = s.particulas(t); R = Rayos()
        for a in s.defs['manchas']:          # lo quemado en el piso, debajo de todo
            u = (t - a['t0'])/a['dura']
            if 0 <= u < 1: f = min(1, (t - a['t0'])/a.get('entra', .08))*(1 - lim((u - a.get('queda', .55))/(1 - a.get('queda', .55)))); c = s._pt(a['nodo'], a.get('en', a['t0']), a.get('pos', (0, 0, 0))); r = a['r']; g = a.get('gira', 0.0); x, z = V(math.cos(g), 0, math.sin(g))*r, V(-math.sin(g), 0, math.cos(g))*r*a.get('largo', 1.0); c = V(c[0], s.W[1, 3] + a.get('y', .012), c[2]); pl.insert(0, ([c - x - z, c + x - z, c + x + z, c - x + z], vfx.TEX[a.get('tex', 'suave')], [*a['color'], a.get('alfa', .8)*f], a.get('add', False)))
        for a in s.defs['aros']:          # aros de choque: crecen rápido, frenan y se deshacen
            u = (t - a['t0'])/a['dura']
            if 0 <= u < 1:
                M = s.nodo(a.get('en', t), a['nodo']); c = M[:3, :3] @ np.asarray(a.get('pos', (0, 0, 0)), float) + M[:3, 3]; r = a['r'][0] + (a['r'][1] - a['r'][0])*(1 - (1 - u)**2.6); g = a.get('gira', 1.0)*(t - a['t0']) + a['t0']*7
                if a.get('mira', 'y') == 'y': x, y = V(1, 0, 0), V(0, 0, 1)
                else: q = uni(M[:3, 2]); x = uni(np.cross(Y, q)); y = np.cross(q, x)
                p, q = (x*math.cos(g) + y*math.sin(g))*r, (y*math.cos(g) - x*math.sin(g))*r; pl.append(([c - p - q, c + p - q, c + p + q, c - p + q], vfx.TEX[a.get('tex', 'aro')], [*a['color'], a.get('alfa', 1.0)*(1 - u)**1.6*min(1, u*12 + .3)], True))
        for f in s.defs['rayos']: q = Rayos(); f(q, t, s); R.suma(q)
        for f in s.defs['suelto']: x = f(t, s); P = junta(P, x) if x is not None else P
        return P, pl, R
    def pintor(s, t, **k): P, pl, R = s.cuadro(t); return pintor(P, pl, R, **k)
