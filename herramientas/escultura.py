"""Esculpir con masas que se funden: para piel y tela que siguen un cuerpo redondeado, sin costuras entre un músculo y otro.

Un cuerpo es una lista de masas (elipsoides y conos redondos) que se funden con un radio k. La piel sale tirando rayos hacia
adentro desde un centro (cabeza, tronco) o desde un eje (brazos, piernas), y la ropa es la misma piel corrida hacia afuera, con
pliegues. Todo termina en caras de prismas.Modelo, así que se hornea la luz, se anima y se exporta igual que siempre.

    CAB = Masa((elip((0, .7, .05), (.28, .15, .21)), 0), (elip((0, .67, .15), (.21, .10, .15)), .10))
    P = CAB.desde((0, .7, .05), az, el)                     # puntos de la piel mirando desde el centro (grados; 0, 0 = al frente)
    malla(m, P, color, cv=True, ref=(0, .7, .05))           # piel de una cara
    pano(m, P, CAB.normal(P), .012, color)                  # tela con espesor
"""
import math
import numpy as np
from prismas import *

def elip(c, r, R=None):
    """Elipsoide: centro, radios y giro opcional (matriz con los ejes por columnas)."""
    c, r = np.asarray(c, float), np.asarray(r, float)*np.ones(3)
    def f(p):
        q = p - c; q = q if R is None else q @ R; k0 = np.linalg.norm(q/r, axis=-1); k1 = np.linalg.norm(q/(r*r), axis=-1); return np.where(k1 > 1e-9, k0*(k0 - 1)/np.maximum(k1, 1e-9), -r.min())
    return f

def cono(a, b, ra, rb):
    """Cápsula con un radio en cada punta."""
    a, b = np.asarray(a, float), np.asarray(b, float); ab = b - a; L2 = float(ab @ ab)
    def f(p): t = np.clip(((p - a) @ ab)/L2, 0, 1); return np.linalg.norm(p - a - t[..., None]*ab, axis=-1) - (ra + (rb - ra)*t)
    return f

class Masa:
    def __init__(s, *L): s.L = [(q if isinstance(q, tuple) else (q, 0.0)) for q in L]
    def __call__(s, p):
        p = np.asarray(p, float); d = None
        for f, k in s.L:
            e = f(p)
            if d is None: d = e
            elif k <= 0: d = np.minimum(d, e)
            else: h = np.maximum(k - np.abs(d - e), 0)/k; d = np.minimum(d, e) - h*h*k*.25
        return d
    def normal(s, P, e=2e-3):
        P = np.asarray(P, float); G = np.stack([s(P + np.eye(3)[i]*e) - s(P - np.eye(3)[i]*e) for i in range(3)], -1); return G/np.maximum(1e-9, np.linalg.norm(G, axis=-1, keepdims=True))
    def rayo(s, O, D, lejos=.9, sube=0.0):
        """Desde afuera hacia O por -D: el primer punto de la piel (corrida «sube» hacia afuera)."""
        O, D = np.asarray(O, float), np.asarray(D, float); O, D = np.broadcast_arrays(O, D); D = D/np.linalg.norm(D, axis=-1, keepdims=True); t = np.full(D.shape[:-1], float(lejos))
        for _ in range(70): d = s(O + D*t[..., None]) - sube; t = np.maximum(0.0, t - d*.85)
        return O + D*t[..., None]
    def desde(s, c, az, el, sube=0.0, lejos=.9): return s.rayo(c, rumbo(az, el), lejos, sube)

def rumbo(az, el):
    """Dirección desde un centro: az = grados hacia la derecha del personaje (+x), 0 al frente; el = grados hacia arriba."""
    a, e = np.radians(np.asarray(az, float)), np.radians(np.asarray(el, float)); a, e = np.broadcast_arrays(a, e); return np.stack([np.sin(a)*np.cos(e), np.sin(e), np.cos(a)*np.cos(e)], -1)

def _pinta(m, col, c, n, u, v, base, jit):
    q = col(c, n, u, v) if callable(col) else col; return np.clip(np.asarray(q, float)*base*(1 + m.az.uniform(-jit, jit)), 0, 1)

def _quad(m, p, fuera, col, mat, u, v, base, jit):
    q = [p[0]]
    for x in p[1:]:
        if np.linalg.norm(x - q[-1]) > 1e-6: q.append(x)
    if len(q) > 1 and np.linalg.norm(q[0] - q[-1]) < 1e-6: q.pop()
    if len(q) < 3: return
    q = np.array(q); n = Modelo._normal(q); a = float(np.linalg.norm(n))
    if a < 1e-11: return
    n = n/a
    if np.dot(n, fuera) < 0: q, n = q[::-1], -n
    m.cara(q, n, _pinta(m, col, q.mean(0), n, u, v, base, jit), mat)

def malla(m, P, col, mat='Piel', cu=False, cv=False, ref=(0, 0, 0), jit=.035, jit_p=.0, si=None, dentro=False):
    """Piel de una sola cara. P[i][j] = puntos; cu, cv = cierra en i o en j; ref = centro del volumen (o función del punto que da hacia afuera);
    si(c, u, v) = qué caras van."""
    P = np.asarray(P, float); A, B = P.shape[:2]; base = 1 + m.az.uniform(-jit_p, jit_p); na, nb = A if cu else A - 1, B if cv else B - 1; r = None if callable(ref) else np.asarray(ref, float)
    for i in range(na):
        for j in range(nb):
            p = [P[i, j], P[i, (j + 1) % B], P[(i + 1) % A, (j + 1) % B], P[(i + 1) % A, j]]; c = sum(p)/4; u, v = (i + .5)/na, (j + .5)/nb
            if si is not None and not si(c, u, v): continue
            f = ref(c) if r is None else c - r; _quad(m, p, -f if dentro else f, col, mat, u, v, base, jit)

def pano(m, P, N, g, col, mat='Tela', cu=False, cv=False, jit=.045, dorso=None, borde=None):
    """Tela con espesor g sobre la malla P, con normales N hacia afuera. dorso: color de adentro; borde: color del canto."""
    P, N = np.asarray(P, float), np.asarray(N, float); g = np.asarray(g, float); O = P + N*(g[..., None] if g.ndim == 2 else g); A, B = P.shape[:2]; base = 1 + m.az.uniform(-.03, .03); na, nb = A if cu else A - 1, B if cv else B - 1; dorso = col if dorso is None else dorso; borde = col if borde is None else borde
    for i in range(na):
        for j in range(nb):
            I, J = (i + 1) % A, (j + 1) % B; u, v = (i + .5)/na, (j + .5)/nb; f = N[i, j] + N[i, J] + N[I, J] + N[I, j]
            _quad(m, [O[i, j], O[i, J], O[I, J], O[I, j]], f, col, mat, u, v, base, jit); _quad(m, [P[i, j], P[i, J], P[I, J], P[I, j]], -f, dorso, mat, u, v, base, jit)
    if not cu:
        for i, k in ((0, 1), (A - 1, A - 2)):
            for j in range(nb): J = (j + 1) % B; _quad(m, [O[i, j], O[i, J], P[i, J], P[i, j]], P[i, j] - P[k, j], borde, mat, i/(A - 1), (j + .5)/nb, base, jit)
    if not cv:
        for j, k in ((0, 1), (B - 1, B - 2)):
            for i in range(na): I = (i + 1) % A; _quad(m, [O[i, j], O[I, j], P[I, j], P[i, j]], P[i, j] - P[i, k], borde, mat, (i + .5)/na, j/(B - 1), base, jit)

def normales(P, ref, cu=False, cv=False):
    """Normales de una malla cualquiera (promedio de las vecinas), hacia afuera de ref."""
    P = np.asarray(P, float); a = np.roll(P, -1, 0) - np.roll(P, 1, 0) if cu else np.gradient(P, axis=0); b = np.roll(P, -1, 1) - np.roll(P, 1, 1) if cv else np.gradient(P, axis=1); n = np.cross(a, b); n /= np.maximum(1e-9, np.linalg.norm(n, axis=-1, keepdims=True)); s = np.sign((n*(P - np.asarray(ref, float))).sum(-1, keepdims=True)); return n*np.where(s == 0, 1, s)

def ruido(p, esc=8.0, sem=0):
    """Ruido suave de 0 a 1 para manchas: mismo punto, mismo valor."""
    p = np.asarray(p, float)*esc + sem*17.13; i = np.floor(p).astype(int); f = p - i; f = f*f*(3 - 2*f); r = 0.0
    for dx in (0, 1):
        for dy in (0, 1):
            for dz in (0, 1):
                h = math.sin((i[0] + dx)*127.1 + (i[1] + dy)*311.7 + (i[2] + dz)*74.7 + sem*3.3)*43758.5453; h -= math.floor(h); r += h*(f[0] if dx else 1 - f[0])*(f[1] if dy else 1 - f[1])*(f[2] if dz else 1 - f[2])
    return r

def cordel(m, pts, r, cols, mat='Tela', n=5, paso=1.3, cierra=False):
    """Cordón torcido: tramos inclinados que alternan color."""
    P = [np.asarray(p, float) for p in pts]; P = P + [P[0]] if cierra else P; L = [0.0]
    for a, b in zip(P[:-1], P[1:]): L.append(L[-1] + float(np.linalg.norm(b - a)))
    cl = list(zip(L, P)); k = max(2, int(L[-1]/(r*2*paso))); N = V(.13, 1, .07)
    for i in range(k):
        a, b = curva(cl, L[-1]*i/k), curva(cl, L[-1]*(i + 1)/k); d = uni(b - a); S, N2 = marco(d, N); w = (b - a)*.18; q = lambda p, f: np.array([p + (S*math.cos(g) + N2*math.sin(g))*r*f + d*r*.6*math.cos(g) for g in (2*math.pi*(j + .5)/n for j in range(n))])
        m.loft([q(a - w, .60), q(mz(a, b, .5), 1.0), q(b + w, .60)], cols[i % len(cols)], mat, jit=.04)

def banda(m, P, N, w, g, col, mat='Tela', jit=.05, tapas=(True, True), b=.5):
    """Tira plana que sigue unos puntos con sus normales: w = medio ancho (o lista), g = medio espesor."""
    P = [np.asarray(p, float) for p in P]; n = len(P); secs = []
    for i in range(n): d = uni(P[min(i + 1, n - 1)] - P[max(i - 1, 0)]); k = uni(np.asarray(N[i], float) - d*np.dot(N[i], d)); W = w[i] if hasattr(w, '__len__') else w; secs.append(biselada(P[i], np.cross(k, d), k, W, g, b))
    m.loft(secs, col, mat, tapas, jit=jit)

def luz_contacto(m, piezas, tapan, dist=.30, dirs=110, minimo=.42, gama=.85, tinte=(1.0, .93, .96), suelo=0.0, sin_mats=()):
    """Como Modelo.hornear_luz, pero diciendo a quién se le hornea y quién le hace sombra (lo que se pone y se saca no debe dejar mancha)."""
    from prismas import _lib
    T = m._tris([n for n in tapan if any(f[3] not in sin_mats for f in m.piezas[n]['caras'])], sin_mats); L = _lib(); L.preparar(T.ctypes.data, len(T)); g = math.pi*(3 - math.sqrt(5)); D = []
    for i in range(dirs): y = 1 - 2*(i + .5)/dirs; r = math.sqrt(1 - y*y); D.append((r*math.cos(g*i), y, r*math.sin(g*i)))
    D = np.ascontiguousarray(np.array(D, np.float32)); F = [f for n in piezas for f in m.piezas[n]['caras'] if f[3] not in sin_mats]
    if F:
        P = np.ascontiguousarray(np.array([f[0].mean(0) for f in F], np.float32)); N = np.ascontiguousarray(np.array([f[1] for f in F], np.float32)); o = np.zeros(len(F), np.float32); L.ao(len(F), P.ctypes.data, N.ctypes.data, len(D), D.ctypes.data, dist, suelo, o.ctypes.data); tn = np.asarray(tinte)
        for f, a in zip(F, o): k = minimo + (1 - minimo)*float(a)**gama; f[2] = f[2]*k*(1 - (1 - tn)*(1 - k))
    L.soltar()
