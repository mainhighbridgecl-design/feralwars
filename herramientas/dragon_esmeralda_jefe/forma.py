"""Ayudas de forma del Dragón Esmeralda: distancias con unión suave (para esculpir músculos y cráneo), mallas con huesos,
escamas, cristales y tubos. Ejes del juego: y arriba, +z adelante, D = +x. Colores lineales (hx convierte #rrggbb)."""
import math, numpy as np
from scipy.spatial import cKDTree
from skimage.measure import marching_cubes

TAU = 2*math.pi
class Fino:
    """Cuánto detalle llevan las mallas. Así como está es el de la película; esmeralda_juego.py lo baja para el teléfono."""
    escamas, malla, lados, largo, grilla, ojo, simple = 1.0, 1.0, 1.0, 1.0, (30, 18), 1, False; chico = 0.0      # radio de las escamas, triángulos de lo esculpido, caras y tramos de los tubos, cuadros de la membrana, cada cuántos gajos del ojo, escamas y cristales de pocas caras
fino = Fino()
def V(*a): return np.array(a, float)
def uni(a):
    a = np.asarray(a, float); n = np.linalg.norm(a, axis=-1, keepdims=True); return a/np.maximum(n, 1e-12)
def mz(a, b, t): return np.asarray(a, float)*(1 - t) + np.asarray(b, float)*t
def lim(x, a=0.0, b=1.0): return np.clip(x, a, b)
def ss(a, b, x): x = np.clip((np.asarray(x, float) - a)/(b - a), 0, 1); return x*x*(3 - 2*x)
def hx(h):
    h = h.lstrip('#'); c = np.array([int(h[i:i + 2], 16)/255 for i in (0, 2, 4)]); return np.where(c <= .04045, c/12.92, ((c + .055)/1.055)**2.4)
def eje(e, a):
    e = uni(e); K = np.array([[0, -e[2], e[1]], [e[2], 0, -e[0]], [-e[1], e[0], 0]]); return np.eye(3) + math.sin(a)*K + (1 - math.cos(a))*(K @ K)
def catmull(P, n):
    """n puntos a paso parejo de largo sobre una curva que pasa por P."""
    P = np.asarray(P, float); Q = np.vstack([2*P[0] - P[1], P, 2*P[-1] - P[-2]]); out = []
    for i in range(1, len(Q) - 2):
        for u in np.linspace(0, 1, 24, endpoint=False):
            a, b, c, d = Q[i - 1:i + 3]; out.append(.5*((2*b) + (c - a)*u + (2*a - 5*b + 4*c - d)*u*u + (3*b - a - 3*c + d)*u**3))
    out.append(P[-1]); out = np.array(out); L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(out, axis=0), axis=1))])
    s = np.linspace(0, L[-1], n); return np.stack([np.interp(s, L, out[:, k]) for k in range(out.shape[1])], 1)

# ------------------------------------------------------------------ esculpir con distancias
def smin(a, b, k):
    h = np.maximum(k - np.abs(a - b), 0)/k; return np.minimum(a, b) - h*h*h*k/6
def smax(a, b, k): return -smin(-a, -b, k)

class Bulto:
    """Lista de formas que se funden. Cada una: (tipo, datos, k, signo)."""
    def __init__(s): s.f = []
    def bola(s, c, r, k=.12, R=None, resta=False): s.f.append(('e', (V(*c), np.ones(3)*np.asarray(r, float), R), k, resta)); return s
    def hueso(s, a, b, ra, rb, k=.12, esc=None, R=None, resta=False): s.f.append(('c', (V(*a), V(*b), ra, rb, None if esc is None else np.asarray(esc, float), R), k, resta)); return s
    def par(s, metodo, *pts, **kw):
        """La misma forma a los dos lados (espejo en x)."""
        n = 1 if metodo == 'bola' else 2
        for sg in (1, -1):
            a = [(p[0]*sg, p[1], p[2]) if i < n else p for i, p in enumerate(pts)]; kw2 = dict(kw)
            if kw2.get('R') is not None and sg < 0: E = np.diag([-1., 1, 1]); kw2['R'] = E @ kw2['R'] @ E
            getattr(s, metodo)(*a, **kw2)
        return s
    @staticmethod
    def _uno(t, d, P):
        if t == 'e':
            c, r, R = d; q = P - c
            if R is not None: q = q @ R
            k0 = np.linalg.norm(q/r, axis=-1); k1 = np.linalg.norm(q/(r*r), axis=-1); return k0*(k0 - 1)/np.maximum(k1, 1e-9)
        a, b, ra, rb, esc, R = d; q = P - a; ab = b - a
        if esc is not None:                                     # sección ovalada: se aplasta el espacio alrededor del eje
            c = a; M = np.eye(3) if R is None else R; q = (q @ M)/esc; ab = (ab @ M)/esc
        h = np.clip(q @ ab/np.dot(ab, ab), 0, 1); d_ = np.linalg.norm(q - h[..., None]*ab, axis=-1) - (ra + (rb - ra)*h)
        return d_*(1 if esc is None else float(np.min(esc)))
    def _caja(s, t, d, m):
        if t == 'e': c, r, R = d; r = np.max(r); return c - r - m, c + r + m
        a, b, ra, rb, esc, R = d; r = max(ra, rb)*(1 if esc is None else np.max(esc)); return np.minimum(a, b) - r - m, np.maximum(a, b) + r + m
    def valor(s, P):
        P = np.asarray(P, float); D = np.full(P.shape[:-1], 1e3)
        for t, d, k, resta in s.f:
            v = s._uno(t, d, P); D = smax(D, -v, k) if resta else smin(D, v, k)
        return D
    def malla(s, paso):
        """Superficie por cubos marchantes; sólo calcula cada forma cerca de ella."""
        lo = np.min([s._caja(t, d, .1)[0] for t, d, k, r in s.f if not r], 0) - 2*paso; hi = np.max([s._caja(t, d, .1)[1] for t, d, k, r in s.f if not r], 0) + 2*paso
        n = np.ceil((hi - lo)/paso).astype(int) + 1; D = np.full(n, 1.0, np.float32); ax = [lo[i] + paso*np.arange(n[i]) for i in range(3)]
        for t, d, k, resta in s.f:
            a, b = s._caja(t, d, k + 3*paso); i0 = np.clip(np.floor((a - lo)/paso).astype(int), 0, n); i1 = np.clip(np.ceil((b - lo)/paso).astype(int) + 1, 0, n)
            if (i1 <= i0).any(): continue
            sl = tuple(slice(i0[q], i1[q]) for q in range(3)); G = np.stack(np.meshgrid(*[ax[q][sl[q]] for q in range(3)], indexing='ij'), -1); v = s._uno(t, d, G); D[sl] = smax(D[sl], -v, k) if resta else smin(D[sl], v, k)
        P, T, _, _ = marching_cubes(D, 0.0, spacing=(paso,)*3); P = P + lo; T = T[:, ::-1].astype(int)
        N = np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]]); c = P[T].mean(1); g = s.normal(c)
        if np.mean(np.sum(N*g, 1)) < 0: T = T[:, ::-1]
        return P, T
    def normal(s, P, e=.01):
        P = np.asarray(P, float); return uni(np.stack([s.valor(P + V(*(e if i == j else 0 for j in range(3)))) - s.valor(P - V(*(e if i == j else 0 for j in range(3)))) for i in range(3)], -1))
    def posar(s, P, pasos=4):
        P = np.asarray(P, float).copy()
        for _ in range(pasos): P -= s.normal(P)*s.valor(P)[..., None]*.9
        return P

def aligerar(P, T, meta):
    import fast_simplification
    r = 1 - meta*fino.malla/len(T)
    if r <= 0: return P, T
    p, t = fast_simplification.simplify(P.astype(np.float32), T.astype(np.int32), target_reduction=float(r)); return p.astype(float), t.astype(int)

def repartir(P, T, radio, semilla=1, exceso=14):
    """Puntos repartidos parejo sobre la malla, con distancia radio(p) entre ellos. Devuelve índices de triángulo y puntos."""
    rg = np.random.default_rng(semilla); A = P[T[:, 0]]; B = P[T[:, 1]]; C = P[T[:, 2]]; r0 = radio; radio = lambda p: r0(p)*fino.escamas; ar = np.linalg.norm(np.cross(B - A, C - A), axis=1)/2; cen = (A + B + C)/3; rr = radio(cen); w = ar/np.maximum(rr, 1e-6)**2*exceso; w = np.where(rr > 0, w, 0)
    n = rg.poisson(w); idx = np.repeat(np.arange(len(T)), n); u = rg.random((len(idx), 2)); f = u.sum(1) > 1; u[f] = 1 - u[f]; Q = A[idx] + (B - A)[idx]*u[:, :1] + (C - A)[idx]*u[:, 1:]; o = rg.permutation(len(idx)); idx, Q = idx[o], Q[o]; R = radio(Q)
    cel = {}; s = float(R.max()); out = []; K = np.floor(Q/s).astype(int)
    for i in range(len(Q)):
        kx, ky, kz = K[i]; ok = True; q = Q[i]; r = R[i]
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                for dz in (-1, 0, 1):
                    for j in cel.get((kx + dx, ky + dy, kz + dz), ()):
                        d = q - Q[j]; m = .5*(r + R[j])
                        if d[0]*d[0] + d[1]*d[1] + d[2]*d[2] < m*m: ok = False; break
                    if not ok: break
                if not ok: break
            if not ok: break
        if ok: cel.setdefault((kx, ky, kz), []).append(i); out.append(i)
    return idx[out], Q[out]

# ------------------------------------------------------------------ malla con huesos
class Malla:
    """Triángulos sueltos por grupo (cuerpo, membrana, gemas, ojos). Cada vértice lleva hasta 8 huesos (la membrana los usa)."""
    def __init__(s): s.g = {}
    def pon(s, grupo, P, T, col, J, W, brillo=0.0, liso=False, extra=None):
        """P (n,3), T (m,3), col: color por cara (m,3) o uno; J, W: (n,k) huesos y pesos o un índice; brillo por cara."""
        P = np.asarray(P, float); T = np.asarray(T, int); m = len(T); n = len(P); col = np.broadcast_to(np.asarray(col, float), (m, 3)).copy(); br = np.broadcast_to(np.asarray(brillo, float), (m,)).copy()
        if np.isscalar(J) or np.ndim(J) == 0: J = np.full((n, 1), int(J)); W = np.ones((n, 1))
        J = np.asarray(J, int); W = np.asarray(W, float); k = J.shape[1]
        if k < 8: J = np.pad(J, ((0, 0), (0, 8 - k))); W = np.pad(W, ((0, 0), (0, 8 - k)))
        ex = np.zeros((n, 3)) if extra is None else np.asarray(extra, float)
        s.g.setdefault(grupo, []).append((P, T, col, br, J, W, ex))
    def junta(s, grupo):
        L = s.g[grupo]; o = np.cumsum([0] + [len(x[0]) for x in L]); return dict(P=np.concatenate([x[0] for x in L]), T=np.concatenate([x[1] + q for x, q in zip(L, o)]), col=np.concatenate([x[2] for x in L]), br=np.concatenate([x[3] for x in L]), J=np.concatenate([x[4] for x in L]), W=np.concatenate([x[5] for x in L]), ex=np.concatenate([x[6] for x in L]))

def loft(secs, tapas=(True, True)):
    """Une secciones (lista de (n,3)) y devuelve P, T, u por cara, lado por cara, con las caras hacia afuera."""
    S = np.asarray(secs, float); m, n = S.shape[:2]; P = S.reshape(-1, 3); T, U, K = [], [], []
    for i in range(m - 1):
        for k in range(n):
            a, b, c, d = i*n + k, i*n + (k + 1) % n, (i + 1)*n + (k + 1) % n, (i + 1)*n + k; T += [(a, b, c), (a, c, d)]; U += [(i + .5)/(m - 1)]*2; K += [k]*2
    if tapas[0]: T += [(0, k + 1, k) for k in range(1, n - 1)]; U += [0.]*(n - 2); K += [-1]*(n - 2)
    if tapas[1]: o = (m - 1)*n; T += [(o, o + k, o + k + 1) for k in range(1, n - 1)]; U += [1.]*(n - 2); K += [-2]*(n - 2)
    T, U, K = np.array(T), np.array(U), np.array(K); A, B, C = P[T[:, 0]], P[T[:, 1]], P[T[:, 2]]; ar = np.linalg.norm(np.cross(B - A, C - A), axis=1); q = ar > 1e-10; T, U, K = T[q], U[q], K[q]; A, B, C = A[q], B[q], C[q]; cen = P.mean(0)
    if np.sum(np.einsum('ij,ij->i', A - cen, np.cross(B - cen, C - cen))) < 0: T = T[:, ::-1]
    return P, T, U, K

def marco(d, arriba=(0, 1, 0)):
    d = uni(d); a = np.asarray(arriba, float); a = a - d*np.dot(a, d)
    if np.linalg.norm(a) < 1e-5: a = V(1, 0, 0) - d*d[0]
    a = uni(a); return np.cross(a, d), a

def tubo(pts, radios, n=8, arriba=(0, 1, 0), aplana=1.0, fase=.5, fijo=False):
    n = n if fijo else max(3, round(n*fino.lados)); pts = np.asarray(pts, float); N = np.asarray(arriba, float); out = []
    for i, p in enumerate(pts):
        d = uni(pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]); S, N = marco(d, N); a = TAU*(np.arange(n) + fase)/n; out.append(p + (np.cos(a)[:, None]*S + np.sin(a)[:, None]*N*aplana)*radios[i])
    return loft(out)

def cristal(base, dire, r, L, rg, punta=.28, n=6, gira=None, aplana=1.0, raiz=.25, chato=0.0):
    """Prisma de seis caras con punta cortada en facetas disparejas, como una esmeralda en bruto. Devuelve P, T, u, k."""
    d = uni(dire); S, N = marco(d, V(0, 1, 0) if abs(d[1]) < .9 else V(0, 0, 1)); f = rg.uniform(0, TAU) if gira is None else gira; a = f + TAU*np.arange(n)/n + rg.uniform(-.07, .07, n); q = rg.uniform(.86, 1.12, n)
    an = lambda z, e, dz=0: base + d*(z + dz)[:, None] + (np.cos(a)[:, None]*S + np.sin(a)[:, None]*N*aplana)*(r*q*e)[:, None]
    u = np.ones(n); h = L*(1 - punta) + rg.uniform(-.10, .10, n)*L*punta*1.6; tip = base + d*L + (S*rg.uniform(-.3, .3) + N*rg.uniform(-.3, .3))*r
    if chato > 0:                                               # terminación plana, con canto biselado
        T3 = np.array([tip - d*L*punta*.5 + (np.cos(b)*S + np.sin(b)*N*aplana)*r*chato*w for b, w in zip(a, q)])
    else: T3 = np.repeat(tip[None], n, 0)
    if fino.simple: return loft([an(-raiz*L*u, .80*u), an(h, 1.0*u), T3], (False, chato > 0))
    return loft([an(-raiz*L*u, .72*u), an(0*u, 1.0*u), an(L*(1 - punta)*.55*u, 1.03*u), an(h, .97*u), T3])

ESC_P = np.array([(-.62, -.26, -.05), (-.62, .26, -.05), (-.05, .56, -.01), (.42, .38, .02), (.86, 0, .05), (.42, -.38, .02), (-.05, -.56, -.01), (-.34, 0, .105), (.36, 0, .165)])
ESC_T = np.array([(0, 6, 7), (1, 0, 7), (2, 1, 7), (3, 2, 7), (3, 7, 8), (4, 3, 8), (5, 4, 8), (5, 8, 7), (6, 5, 7)])[:, ::-1]
ESC_TONO = np.array([.88, .78, .92, .98, 1.04, 1.14, 1.20, 1.08, .97])         # cada faceta con su tono: se lee tallada aunque la luz sea pareja
ESC4_P = np.array([(-.62, -.28, -.05), (-.62, .28, -.05), (.05, .56, .0), (.86, 0, .05), (.05, -.56, .0), (-.22, 0, .15)])          # la misma escama con cuatro caras
ESC4_T = np.array([(1, 5, 2), (2, 5, 3), (3, 5, 4), (4, 5, 0)]); ESC4_TONO = np.array([.86, .96, 1.12, 1.18])
def escama_tipo(): return (ESC4_P, ESC4_T, ESC4_TONO) if fino.simple else (ESC_P, ESC_T, ESC_TONO)
def escamas(Q, N, D, tam, alto=None, ancho=None):
    """Una escama con quilla en cada punto Q, con normal N y punta hacia D. Devuelve P (k,9,3), T por escama y tono."""
    D = uni(D - N*np.sum(D*N, 1, keepdims=True)); S = np.cross(N, D); a = np.ones(len(Q)) if ancho is None else ancho; h = np.ones(len(Q)) if alto is None else alto; L = escama_tipo()[0][None]
    P = Q[:, None] + (D[:, None]*L[:, :, :1] + S[:, None]*L[:, :, 1:2]*a[:, None, None] + N[:, None]*L[:, :, 2:]*h[:, None, None])*tam[:, None, None]; return P
