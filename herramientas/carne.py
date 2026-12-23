"""Cuerpos de una sola piel. Se suman masas (huevos, tubos) que se funden unas con otras, y de ahí sale una malla sin costuras entre un músculo y otro, con su luz.
La misma suma, corrida hacia afuera y recortada, da la ropa: una coraza, una manta o un brazal que calzan justo, con ribete en todo el borde.

    c = Carne(); c.huevo((0, 1, 0), (.2, .25, .4)); c.tubo([hombro, codo, muñeca], [.06, .045, .03], k=.05)
    P, T, N = c.malla(.014)                                     # puntos, triángulos, normales
    p, n = c.toca(origen, direccion)                            # dónde toca la piel un rayo que viene de afuera
    m = Esculpido('Nombre'); m.piel(P, T, N, col=f, uv=g, ...)  # se junta con todo lo que ya sabe hacer Suave (lofts, mechones, tubos)
    m.prenda(c, .012, region, h=.012, ...)                      # la ropa: la piel corrida, solo donde region(P) > 0; devuelve los bordes para el ribete
"""
import math
import numpy as np
from prismas import *
from prismas import _lib
from piel_suave import Suave

LEJOS = 9.0


class Carne:
    def __init__(s): s.L = []
    def copia(s): q = Carne(); q.L = list(s.L); return q
    def mete(s, f, lo, hi, k=.05, resta=False): s.L.append((f, np.asarray(lo, float), np.asarray(hi, float), float(k), resta)); return s
    def huevo(s, c, r, R=None, k=.05, resta=False):
        """Elipsoide: centro, radios y giro opcional (columnas = ejes)."""
        c, r = np.asarray(c, float), np.asarray(r, float)*np.ones(3); R = np.eye(3) if R is None else np.asarray(R, float); e = np.abs(R) @ r
        def f(P): q = (P - c) @ R; k0 = np.linalg.norm(q/r, axis=-1); k1 = np.linalg.norm(q/(r*r), axis=-1); return np.where(k1 > 1e-9, k0*(k0 - 1)/np.maximum(k1, 1e-9), -r.min())
        return s.mete(f, c - e, c + e, k, resta)
    def par(s, c, r, R=None, k=.05, resta=False):
        """El mismo huevo a los dos lados."""
        c = np.asarray(c, float); s.huevo(c, r, R, k, resta); M = np.diag([-1., 1, 1]); return s.huevo(c*(-1, 1, 1), r, None if R is None else M @ np.asarray(R, float) @ M, k, resta)
    def tubo(s, pts, radios, k=.05, resta=False, aplana=None, n=None):
        """Tubo por una línea de puntos, con un radio en cada uno. aplana: (eje, cuánto) lo achata en esa dirección. n: lo redondea pasando una curva por los puntos."""
        Q = np.asarray(pts, float); r = np.asarray(radios, float)
        if n: u = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))]); t = np.linspace(0, u[-1], n); Q, r = np.array([curva(list(zip(u, Q)), x) for x in t]), np.array([curva(list(zip(u, r)), x) for x in t])
        A = np.eye(3)
        if aplana: e = uni(aplana[0]); A = np.eye(3) + (1/aplana[1] - 1)*np.outer(e, e)          # se mide en un espacio estirado
        Qa = Q @ A
        def f(P):
            P = np.asarray(P, float) @ A; d = np.full(P.shape[:-1], LEJOS)
            for i in range(len(Qa) - 1):
                a, b = Qa[i], Qa[i + 1]; ab = b - a; t = np.clip(((P - a) @ ab)/max(1e-12, ab @ ab), 0, 1); d = np.minimum(d, np.linalg.norm(P - a - t[..., None]*ab, axis=-1) - (r[i] + (r[i + 1] - r[i])*t))
            return d*(aplana[1] if aplana else 1.0)**.5
        m = r.max(); return s.mete(f, Q.min(0) - m, Q.max(0) + m, k, resta)
    def __call__(s, P, caja=True):
        P = np.asarray(P, float); fo = P.shape[:-1]; P = P.reshape(-1, 3); d = np.full(len(P), LEJOS)
        for f, lo, hi, k, resta in s.L:
            z = k + .05; i = np.flatnonzero(((P > lo - z) & (P < hi + z)).all(1)) if caja else np.arange(len(P))
            if not len(i): continue
            e = f(P[i]); a = d[i]
            if resta: e = -e; h = np.maximum(k - np.abs(a - e), 0)/max(k, 1e-9); d[i] = np.maximum(a, e) + h*h*k*.25
            else: h = np.maximum(k - np.abs(a - e), 0)/max(k, 1e-9); d[i] = np.minimum(a, e) - h*h*k*.25
        return d.reshape(fo)
    def normal(s, P, e=2.5e-3): P = np.asarray(P, float); E = np.eye(3)*e; G = np.stack([s(P + E[i]) - s(P - E[i]) for i in range(3)], -1); return G/np.maximum(1e-9, np.linalg.norm(G, axis=-1, keepdims=True))
    def caja(s, z=.06): lo = np.min([q[1] for q in s.L if not q[4]], 0); hi = np.max([q[2] for q in s.L if not q[4]], 0); return lo - z, hi + z
    def malla(s, h=.014, sube=0.0, campo=None, caja=None):
        """Cubos que marchan, por bloques: solo se miran los que tienen piel cerca."""
        from skimage.measure import marching_cubes
        F = campo or (lambda P: s(P) - sube); lo, hi = caja or s.caja(.05 + abs(sube)); n = np.ceil((hi - lo)/h).astype(int) + 1; B = 6; g = np.full(n, LEJOS, np.float32); ej = [lo[i] + np.arange(n[i])*h for i in range(3)]
        gr = [np.arange(0, n[i] + B - 1, B) for i in range(3)]; C = np.stack(np.meshgrid(*[lo[i] + (gr[i] + B/2)*h for i in range(3)], indexing='ij'), -1); d = F(C.reshape(-1, 3)).reshape(C.shape[:3]); cerca = np.argwhere(np.abs(d) < h*B*1.35 + .03)
        for q in cerca:
            a = [slice(gr[i][q[i]], min(gr[i][q[i]] + B, n[i])) for i in range(3)]; X_ = np.stack(np.meshgrid(*[ej[i][a[i]] for i in range(3)], indexing='ij'), -1)
            if X_.size: g[tuple(a)] = F(X_.reshape(-1, 3)).reshape(X_.shape[:3])
        lejos = g >= LEJOS*.9
        if lejos.any(): e = np.repeat(np.repeat(np.repeat(d, B, 0), B, 1), B, 2)[:n[0], :n[1], :n[2]]; g[lejos] = np.where(e[lejos] < 0, -.5, .5)
        P, T, _, _ = marching_cubes(g, 0.0, spacing=(h,)*3); P = P + lo
        for _ in range(2): P = P - s_normal(F, P)*np.clip(F(P), -h, h)[:, None]*.9          # cada punto, justo sobre la piel
        return P, T.astype(np.int64), s_normal(F, P)
    def toca(s, O, D, lejos=1.2, sube=0.0):
        """Desde afuera, por -D, hasta la piel. O: el centro; D: hacia dónde se mira desde ahí. Devuelve (puntos, normales)."""
        O, D = np.broadcast_arrays(np.asarray(O, float), np.asarray(D, float)); D = D/np.linalg.norm(D, axis=-1, keepdims=True); t = np.full(D.shape[:-1], float(lejos))
        for _ in range(80): t = np.maximum(0.0, t - np.clip(s(O + D*t[..., None]) - sube, -.05, .2)*.85)
        P = O + D*t[..., None]; return P, s.normal(P)
    def apoya(s, P, sube=0.0, veces=4):
        """Lleva puntos cercanos justo sobre la piel (o a «sube» de ella)."""
        P = np.array(P, float)
        for _ in range(veces): P = P - s.normal(P)*np.clip(s(P) - sube, -.08, .08)[..., None]
        return P, s.normal(P)
    def rincon(s, P, N, piso=True, pasos=(.03, .07, .14, .24)):
        """Cuánta luz le llega a cada punto (0 a 1): mira qué tan cerca hay otra parte del cuerpo, o el piso."""
        o = np.zeros(len(P)); w = 0
        for i, q in enumerate(pasos): X_ = P + N*q; d = np.minimum(s(X_), X_[:, 1] + .02) if piso else s(X_); k = .72**i; o += k*np.clip(d/q, 0, 1); w += k
        return o/w


def s_normal(F, P, e=2.5e-3): E = np.eye(3)*e; G = np.stack([F(P + E[i]) - F(P - E[i]) for i in range(3)], -1); return G/np.maximum(1e-9, np.linalg.norm(G, axis=-1, keepdims=True))


def bordes(T):
    """Las orillas de una malla abierta: listas de puntos en orden (cerradas si vuelven al principio)."""
    E = np.concatenate([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]]); hay = {tuple(e) for e in E}; sig = {a: b for a, b in hay if (b, a) not in hay}; out = []
    while sig:
        a = next(iter(sig)); l = [a]
        while l[-1] in sig: l.append(sig.pop(l[-1]))
        out.append(l)
    return [l for l in out if len(l) > 8]


class Reparto:
    """De qué huesos es cada punto de la piel. partes: [(Carne de esa parte, f(puntos) -> (huesos, pesos)[, tau propio])]; donde dos partes se juntan, se mezclan en un ancho tau (el menor de las dos)."""
    def __init__(s, partes, tau=.020): s.tau = np.array([q[2] if len(q) > 2 else tau for q in partes]); s.p = [q[:2] for q in partes]; s.g = {}; s.h = list(dict.fromkeys(h for _, f in s.p for h in f(np.zeros((1, 3)))[0])); s.ix = {h: i for i, h in enumerate(s.h)}
    def calc(s, P):
        P = np.asarray(P, float); D = np.array([c(P, False) for c, _ in s.p]); w = np.exp(-(D - D.min(0))/np.minimum(s.tau[:, None], s.tau[D.argmin(0)][None])); w[w < .05] = 0; w = w/w.sum(0); W = np.zeros((len(P), len(s.h)))
        for x, (_, f) in zip(w, s.p): H, y = f(P); np.add.at(W, (slice(None), [s.ix[h] for h in H]), x[:, None]*y)
        return W
    def lote(s, L):
        """De una vez los puntos de muchas caras (de a una tardaría minutos)."""
        L = [p for p in L if id(p) not in s.g]
        if L:
            W = s.calc(np.concatenate(L)); a = 0
            for p in L: s.g[id(p)] = W[a:a + len(p)]; a += len(p)
    def __call__(s, P): q = s.g.get(id(P)); return s.h, (s.calc(P) if q is None else q)
    def fijo(s, p, a_todo=None): w = s.calc(np.asarray(p, float)[None]); return lambda P: (s.h, np.repeat(w, len(P), 0))


class Esculpido(Suave):
    def __init__(s, *a, **k): super().__init__(*a, **k); s.pieles = []
    def con(s, **k):
        """Lo que va casi liso, va liso del todo: así las caras comparten sus puntos y el modelo pesa la tercera parte."""
        if k.get('suav', 0) >= .7: k = {**k, 'suav': 1.0, 'mezcla': 1.0}
        return super().con(**k)
    def piel(s, P, T, N, col, alfa=1.0, uv=None, uv2=None, peso=None, base=.56, luz=None, horneada=False):
        """Suma una malla ya hecha. col(P, N) -> colores; uv y uv2: f(P, N) -> dos columnas, o un arreglo por esquina de triángulo (uv); luz: 0 a 1 por punto (rincones). horneada: la sombra va en el color (plumas)."""
        s.pieles.append(dict(P=P, T=T, N=N, col=col, alfa=alfa, uv=uv, uv2=uv2, peso=peso, base=base, luz=luz, pieza=s.act, horneada=horneada)); return s
    def prenda(s, c, sube, region, h=.012, espesor=.006, caja=None, **k):
        """Ropa ajustada: la piel de c corrida «sube» hacia afuera (número o f(P)), solo donde region(P) > 0. Devuelve las orillas, alisadas, con su normal."""
        su = sube if callable(sube) else (lambda P: sube); F = lambda P: c(P) - su(P); P, T, N = c.malla(h, campo=F, caja=caja); r = region(P)
        # los puntos que quedan del otro lado se corren hasta la orilla, para que el corte no salga en serrucho
        for _ in range(3): G = np.stack([region(P + np.eye(3)[i]*3e-3) - region(P - np.eye(3)[i]*3e-3) for i in range(3)], -1)/6e-3; G = G - N*(G*N).sum(1)[:, None]; l = (G*G).sum(1); m = (np.abs(r) < 1.6*h*np.sqrt(l)) & (l > 1e-6); P[m] -= (G[m]*(r[m]/l[m])[:, None])*.8*(np.abs(r[m]) < .75*h*np.sqrt(l[m]))[:, None]; r = region(P)
        q = (r[T] > -1e-4).all(1); T = T[q]; u = np.unique(T); ix = np.full(len(P), -1); ix[u] = np.arange(len(u)); P, N, T = P[u], N[u], ix[T]; orillas = []
        for l in bordes(T):
            L = P[l].copy(); ce = l[0] == l[-1]
            for _ in range(6): M = (np.roll(L[:-1], 1, 0) + np.roll(L[:-1], -1, 0))/2 if ce else np.concatenate([L[:1], (L[:-2] + L[2:])/2, L[-1:]]); L = np.concatenate([M, M[:1]]) if ce else M
            orillas.append((L, s_normal(F, L)))
        s.piel(P, T, N, **k); return orillas
    def ribete(s, orillas, r, col, mat, n=6, cada=2, mete=.0, **k):
        for L, N in orillas:
            Q = L[::cada] if len(L) > 3*cada else L
            if np.linalg.norm(L[0] - L[-1]) < 1e-6 and np.linalg.norm(Q[-1] - L[0]) > 1e-6: Q = np.concatenate([Q, L[:1]])
            s.tubo(Q - (N[::cada] if len(Q) == len(N[::cada]) else 0)*mete, [r]*len(Q), col, mat, n=n, arriba=N[0], tapas=(False, False), **k)
    def _armar(s, nombres, ix):
        lotes = {}
        for n in nombres:
            for q, x in zip(s.piezas[n]['caras'], s.piezas[n].get('ctx') or []):
                if isinstance(x['peso'], Reparto): lotes.setdefault(id(x['peso']), (x['peso'], []))[1].append(q[0])
        for r, L in lotes.values(): r.lote(L)
        P, N, C, J, W, U, V2, I = super()._armar(nombres, ix); A = [[P], [N], [C], [J], [W], [U], [V2], [I]]; b = len(P)
        for q in s.pieles:
            p, t, nn = q['P'], q['T'], q['N']; c = np.clip(np.asarray(q['col'](p, nn), float), 0, 1)*q['base']; luz = np.ones(len(p)) if q['luz'] is None else np.asarray(q['luz'], float); uv2 = np.zeros((len(p), 2)) if q['uv2'] is None else np.asarray(q['uv2'](p, nn) if callable(q['uv2']) else q['uv2'], float).copy()
            if q['alfa'] < .97 or q['horneada']: c = c*luz[:, None]*(1 - (1 - np.array((1, .94, .9)))*(1 - luz[:, None]))          # en el pelo la sombra va aparte (UV2.x)
            else: uv2[:, 0] = luz
            if q['peso'] is None: j = np.zeros((len(p), 4), int); j[:, 0] = ix[q['pieza']]; w = np.zeros((len(p), 4)); w[:, 0] = 1
            else:
                H, w0 = q['peso'](p); H = np.array([ix[h] for h in H]); k = np.argsort(-w0, 1)[:, :4]; j = np.zeros((len(p), 4), int); w = np.zeros((len(p), 4)); j[:, :k.shape[1]] = H[k]; w[:, :k.shape[1]] = np.take_along_axis(w0, k, 1); w /= np.maximum(1e-9, w.sum(1, keepdims=True)); j[w < 1e-4] = 0
            w8 = np.floor(w*255 + .5).astype(int); w8[:, 0] += 255 - w8.sum(1); c8 = color8(np.concatenate([c, np.full((len(c), 1), q['alfa'])], 1))
            if q['uv'] is None or callable(q['uv']): uv = np.zeros((len(p), 2)) if q['uv'] is None else q['uv'](p, nn); sel, inv = np.arange(len(p)), t
            else:                                             # un lugar en el dibujo por cada esquina: se separan los puntos donde cambia
                e = np.asarray(q['uv'], float).reshape(-1, 2); f = t.reshape(-1); K = np.concatenate([f[:, None], np.round(e*400).astype(np.int64)], 1); _, pri, inv = np.unique(K, axis=0, return_index=True, return_inverse=True); sel = f[pri]; uv = e[pri]; inv = inv.reshape(-1, 3)
            for l, x in zip(A, (p[sel], nn[sel], c8[sel], j[sel], w8[sel].astype(np.uint8), uv, uv2[sel], (inv + b).astype(np.uint32))): l.append(x)
            b += len(sel)
        return tuple(np.concatenate(x) for x in A)
    def _tris(s, nombres=None, sin=()):
        T = super()._tris(nombres, sin)
        if nombres is None or 'piel' in s.__dict__.get('_con_piel', ()): L = [q['P'][q['T']].astype(np.float32) for q in s.pieles]; T = np.ascontiguousarray(np.concatenate([T.reshape(-1, 3, 3), *L])) if L else T
        return T
    def hornear(s, dist=.5, dirs=90, minimo=.36, gama=.85, tinte=(1.0, .94, .9), sin_mats=(), fuera=(), claras=()):
        """La luz de los rincones para todo: las caras de Suave y las pieles, mirando qué tapa a cada punto (todas las mallas juntas).
        fuera: piezas que no hacen sombra ni la reciben (lo que aparece y desaparece); claras: la hacen pero no la reciben (párpados, ojos)."""
        gua = {n: s.piezas[n]['caras'] for n in fuera}; col = [(f, np.array(f[2])) for n in claras for f in s.piezas[n]['caras']]
        for n in fuera: s.piezas[n]['caras'] = []
        L = _lib(); base = [f for n in s.orden for f in s.piezas[n]['caras'] if f[3] not in sin_mats]; T = [np.array((f[0][0], f[0][a], f[0][a + 1])) for f in base for a in range(1, len(f[0]) - 1)]; T = np.array(T, np.float32).reshape(-1, 3, 3)
        T = np.ascontiguousarray(np.concatenate([T, *[q['P'][q['T']].astype(np.float32) for q in s.pieles]])); L.preparar(T.ctypes.data, len(T)); g = math.pi*(3 - math.sqrt(5)); D = []
        for i in range(dirs): y = 1 - 2*(i + .5)/dirs; r = math.sqrt(1 - y*y); D.append((r*math.cos(g*i), y, r*math.sin(g*i)))
        D = np.ascontiguousarray(np.array(D, np.float32))
        def ao(P, N): P = np.ascontiguousarray(P.astype(np.float32)); N = np.ascontiguousarray(N.astype(np.float32)); o = np.zeros(len(P), np.float32); L.ao(len(P), P.ctypes.data, N.ctypes.data, len(D), D.ctypes.data, dist, 0.0, o.ctypes.data); return minimo + (1 - minimo)*np.clip(o, 0, 1)**gama
        if base:
            tn = np.asarray(tinte)
            for f, k in zip(base, ao(np.array([f[0].mean(0) for f in base]), np.array([f[1] for f in base]))): f[2] = f[2]*k*(1 - (1 - tn)*(1 - k))
        for q in s.pieles: q['luz'] = ao(q['P'] + q['N']*.004, q['N'])
        L.soltar()
        for n in fuera: s.piezas[n]['caras'] = gua[n]
        for f, c in col: f[2] = c
