"""Que nada se atraviese: corre cada animación del Maine Coon y, donde la espada, una mano o una hombrera se meten en el cuerpo, las aparta lo justo.

    python3 herramientas/maine_coon_despeja.py [Clip,Clip]        escribe herramientas/maine_coon_despeja.json, que lee maine_coon_clips.clips()

Trabaja con lo macizo de cada pieza (choques.py), no con aproximaciones. En cada cuadro junta los puntos hundidos y busca el movimiento más chico que los saca:
correr y girar la espada (y con ella las dos manos, si la agarra con las dos), correr la mano suelta, abrir el codo, correr la hombrera. Después lo reparte entre
los cuadros vecinos para que no se note, y vuelve a mirar. Lo que no se arregla así (una espada que pasa de un lado al otro por el medio del pecho) pide una postura
intermedia en la animación: al final dice cuáles quedaron.
"""
import json, math, os, sys, time
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import choques as K
from prismas import *
from raton_ladron_huesos import M_
AQUI = os.path.dirname(os.path.abspath(__file__)); RUTA = os.path.join(AQUI, 'maine_coon_despeja.json')

# dónde no puede meterse y con cuánto aire tiene que quedar (en medidas del modelo; negativo = se perdona eso)
DURO = {**{n: .012 for n in ('Torso', 'Pecho', 'Peto', 'Cadera', 'Cinto')}, **{n: .010 for n in ('Cabeza', 'HocicoD', 'HocicoI', 'Mandibula', 'OrejaD', 'OrejaI', 'Nariz', 'Copete')}}
PIERNA = {n: .006 for l in 'DI' for n in K.pierna(l)}; HOMB = {'HombreraD': .004, 'HombreraI': .004}; BR = {n: .002 for n in ('BrazoD', 'BrazoI', 'AntebrazoD', 'AntebrazoI')}; FALDA = {n: -.020 for n in K.FALDA}; PELO = {n: -.045 for n in K.PELO}; COLA = {n: -.050 for n in K.COLA}
ESPADA_EN = {**DURO, **PIERNA, **HOMB, **BR, **FALDA, **PELO, **COLA}
def brazo_en(l): o = 'I' if l == 'D' else 'D'; return {**{n: -.012 for n in DURO}, **{n: -.012 for n in PIERNA}, 'Hombrera' + o: -.012, 'Antebrazo' + o: -.012, 'Brazo' + o: -.012}
MANO = ('Mano', 'Dedos', 'Puntas', 'Pulgar'); FUERA_ANTEBRAZO = ()


class Suave:
    """Lo hundido y hacia dónde queda la salida más corta, en cualquier punto de una pieza."""
    def __init__(s, B):
        from scipy.ndimage import distance_transform_edt, gaussian_filter
        den = B.D > 0; af = distance_transform_edt(~den)*B.h; D = np.where(den, B.D - B.h/2, -af + B.h/2).astype(np.float32); G = gaussian_filter(D, 2.0); s.g = -np.stack(np.gradient(G, B.h), -1).astype(np.float32); s.D, s.o, s.h, s.n, s.c, s.r = D, B.o, B.h, np.array(B.n), B.c, B.r
    def mira(s, P):
        q = np.floor((P - s.o)/s.h + .5).astype(int); ok = ((q >= 0) & (q < s.n)).all(1); d = np.full(len(P), -1.0, np.float32); g = np.zeros((len(P), 3), np.float32); i = q[ok]; d[ok] = s.D[i[:, 0], i[:, 1], i[:, 2]]; g[ok] = s.g[i[:, 0], i[:, 1], i[:, 2]]; return d, g

def raleo(P, n):
    """n puntos bien repartidos."""
    if len(P) <= n: return P
    e = [0]; d = np.linalg.norm(P - P[0], axis=1)
    for _ in range(n - 1): k = int(d.argmax()); e.append(k); d = np.minimum(d, np.linalg.norm(P - P[k], axis=1))
    return P[e]


class Despeja:
    def __init__(s, m, ch, C, G):
        s.m, s.ch, s.C, s.G = m, ch, C, G; s.e = C.E_['e']; s.S = {}; s.P = {n: raleo(ch.puntos(n), k) for n, k in (('Mandoble', 420), ('ManoD', 40), ('ManoI', 40), ('DedosD', 24), ('DedosI', 24), ('PuntasD', 16), ('PuntasI', 16), ('PulgarD', 10), ('PulgarI', 10), ('AntebrazoD', 70), ('AntebrazoI', 70), ('HombreraD', 160), ('HombreraI', 120))}
    def solido(s, n):
        if n not in s.S: B = s.ch.bulto(n); s.S[n] = Suave(B) if B is not None else None
        return s.S[n]
    def hundidos(s, a, W, X, en, extra=0.0):
        """Puntos de la pieza a que quedaron dentro de algo: [(lugar en el mundo, cuánto hay que correrlo, hacia dónde)]."""
        P = X[a] + s.P[a] @ W[a].T; c = P.mean(0); R = float(np.linalg.norm(P - c, axis=1).max()); sal = []
        for b, aire in en.items():
            if b == a or b not in W: continue
            S = s.solido(b)
            if S is None or np.linalg.norm(X[b] + W[b] @ S.c - c) > R + S.r + max(0, aire): continue
            d, g = S.mira((P - X[b]) @ W[b]); f = d + aire + extra; q = f > 0
            if q.any():
                g = g[q] @ W[b].T; L = np.linalg.norm(g, axis=1); ok = L > .15; i = np.where(q)[0][ok]; g = g[ok]/L[ok][:, None]; f = f[q][ok]
                if len(i): sal.append((P[i], f, g))
        if a.startswith(('Mano', 'Dedos', 'Puntas', 'Pulgar', 'Antebrazo')):                                            # y el piso
            q = P[:, 1] < .012
            if q.any(): sal.append((P[q], .012 - P[q, 1], np.tile([0.0, 1.0, 0.0], (int(q.sum()), 1))))
        if not sal: return None
        return tuple(np.concatenate([q[i] for q in sal]) for i in range(3))


# ------------------------------------------------------------------------------ cómo se aplica a una postura
N_C = 24                                                        # espada: corre 3, gira 3 | mano izquierda: corre 3 | mano derecha sin espada: corre 3 | codos: 3 y 3 | hombreras: 3 y 3
E_COR, E_GIR, M_D, M_I, P_D, P_I, H_D, H_I = (slice(3*i, 3*i + 3) for i in range(8))
def _exp(w):
    a = float(np.linalg.norm(w)); return np.eye(3) if a < 1e-9 else eje_giro(np.asarray(w)/a, a)

def aplica(p, c, e):
    """Suma a la postura p las correcciones c (en el marco en que está pedida cada mano) y deja la mano izquierda donde está el mango, si lo agarra."""
    if c is not None:
        q = p['manoI']; a, d = uni(q[3:6]), uni(q[6:9]); RM = M_(a, cruz(d, a)) @ e.ma['I']['M'].T; Q = q[:3] + RM @ e.agarre['I']; R = _exp(c[E_GIR]); q[3:6], q[6:9] = R @ a, R @ d; q[:3] = Q + c[E_COR] + c[M_I] - R @ RM @ e.agarre['I']; q[13:16] += c[P_I]; p['manoD'][13:16] += c[P_D]; p['homb'][:3] += c[H_D]; p['homb'][3:] += c[H_I]
    w = a_dos(p)
    if c is not None: p['manoD'][:3] += c[M_D]*(1 - w)
    if w > .002: agarra(p, e, w)
    return p

def a_dos(p):
    """Cuánto agarra el mango la mano izquierda: viaja suelta casi todo el camino y se prende al final."""
    return suave(min(1.0, max(0.0, (float(p['dosm'][0]) - .55)/.40)))

def agarra(p, e, w):
    """La mano izquierda sigue al mango aunque la espada se mueva: se calcula de donde quedó la derecha."""
    from raton_ladron_huesos import mezcla_giro
    q, o = p['manoI'], p['manoD']; a, d = uni(q[3:6]), uni(q[6:9]); RM = M_(a, cruz(d, a)) @ e.ma['I']['M'].T; Q = q[:3] + RM @ e.agarre['I'] + a*(float(p['dosm'][1]) + float(p['desliza'][0])); dd = p['dosm'][2:5]; dd = dd - a*np.dot(dd, a); dd = uni(dd) if np.linalg.norm(dd) > .03 else marco(a)[0]; RD = M_(a, cruz(dd, a)); c = Q - RD @ e.ma['D']['M'].T @ e.agarre['D']
    R0 = M_(uni(o[3:6]), cruz(uni(o[6:9]), uni(o[3:6]))); R = mezcla_giro(R0, RD, w); o[:3] = o[:3]*(1 - w) + c*w; o[3:6], o[6:9] = R[:, 0], R[:, 2]; o[9] = o[9]*(1 - w) + w; o[10:13] = o[10:13]*(1 - w) + q[10:13]*w


# ------------------------------------------------------------------------------ el que busca
class Clip:
    """Una animación con sus correcciones: una fila cada 1/60 de segundo."""
    def __init__(s, D, nombre, T, f, libre=False, bucle=False, fps=60):
        s.D, s.n, s.T, s.f, s.libre, s.bucle = D, nombre, T, f, libre, bucle; s.K = max(4, int(round(T*fps))); s.dt = T/s.K; s.c = np.zeros((s.K + 1, N_C)); s.fijo0 = s.fijo1 = None
    def pose(s, i, c=None): return aplica(s.f(s.T*i/s.K), s.c[i] if c is None else c, s.D.e)
    def corre(s, hace):
        """Recorre los cuadros en orden, con la memoria de los codos andando."""
        e = s.D.e; e._mem = {}; e._dt = s.dt
        for i in range(-6 if s.bucle else 0, s.K + 1):
            p = s.pose(i % s.K if i < 0 else i); o, W, pos = e.resolver(p)
            if i >= 0: hace(i, p, W, pos)
        e._dt = None
    def _marco(s, p, l, W): return marco_de(p, l, W, s.D.e)
    def paso(s, relaja=.6, tope=.10):
        D, e = s.D, s.D.e; dc = np.zeros_like(s.c); info = np.zeros(4)
        def hace(i, p, W, X):
            w2 = a_dos(p); suelta = float(p['espL'][0]) > .5; A, b = [], []; RI, RD = s._marco(p, 'I', W), s._marco(p, 'D', W); Q = X['ManoI'] + W['ManoI'] @ e.agarre['I']; arma = not s.libre and not suelta
            def filas(h, esc, gira=True):
                P, f, n = h; r = P - Q; esc = np.broadcast_to(np.asarray(esc, float), f.shape); A.append(np.concatenate([n*esc[:, None], np.cross(r, n)*esc[:, None] if gira else np.zeros_like(n)], 1)); b.append(f)
            def por_brazo(l, h): S, M_o = X['Antebrazo' + l], X['Mano' + l]; v = M_o - S; return np.clip(((h[0] - S) @ v)/float(v @ v), .25, 1.0)
            # la espada
            if arma:
                h = D.hundidos('Mandoble', W, X, ESPADA_EN if w2 > .5 else ESPADA_EN | {'ManoD': -.02, 'DedosD': -.02})
                if h: filas(h, 1.0); info[0] = max(info[0], h[1].max())
            # los brazos
            hs = {}
            for l in 'DI':
                en = brazo_en(l); L = [D.hundidos(n + l, W, X, en) for n in MANO]; L = [q for q in L if q]; fa = D.hundidos('Antebrazo' + l, W, X, {k: v for k, v in en.items()}); hs[l] = (tuple(np.concatenate([q[k] for q in L]) for k in range(3)) if L else None, fa)
                for q in hs[l]:
                    if q: info[1] = max(info[1], q[1].max())
            if arma:
                if hs['I'][0]: filas(hs['I'][0], 1.0, False)
                if hs['I'][1]: filas(hs['I'][1], por_brazo('I', hs['I'][1]), False)
                if w2 > .5:
                    if hs['D'][0]: filas(hs['D'][0], 1.0)
                    if hs['D'][1]: filas(hs['D'][1], por_brazo('D', hs['D'][1]), False)
            n_ = sum(map(len, b)); z = np.zeros(6)
            if n_:
                M = np.concatenate(A); v = np.concatenate(b); w_ = 1.0/(1 + v*8); H = (M*w_[:, None]).T @ M + np.diag([.05*n_ + .5]*3 + [(.05*n_ + .5)*.16]*3); z = np.linalg.solve(H, (M*w_[:, None]).T @ v)
            # que los brazos lleguen
            if arma:
                for l, k in (('I', 1.0), ('D', .7 if w2 > .5 else 0)):
                    if not k: continue
                    q = p['mano' + l]; S = X['Brazo' + l]; B = e.br[l]; T_ = _donde(q, W, X, e); u = T_ - S; L = float(np.linalg.norm(u)); f = L - .985*(B['a'] + B['b'])
                    if f > 0: z[:3] -= u/L*f*k; info[2] = max(info[2], f)
            dc[i, E_COR] = RI.T @ z[:3]; dc[i, E_GIR] = RI.T @ z[3:]
            # las manos sueltas
            for l, sl, li in (('D', M_D, w2 < .5), ('I', M_I, not arma)):
                R_ = RD if l == 'D' else RI
                if li:
                    a_, b_ = [], []
                    for q, es in zip(hs[l], (None, 1)):
                        if q: es_ = np.ones(len(q[1])) if es is None else por_brazo(l, q); a_.append(q[2]*es_[:, None]); b_.append(q[1])
                    if a_: M = np.concatenate(a_); v = np.concatenate(b_); dc[i, sl] = R_.T @ np.linalg.solve(M.T @ M + np.eye(3)*(.05*len(v) + .5), M.T @ v)
            # los codos: se abren hacia donde se sale el antebrazo
            for l, sl, sg in (('D', P_D, 1), ('I', P_I, -1)):
                q = hs[l][1]
                if q: k = np.clip(1 - por_brazo(l, q), 0, 1); v = (q[2]*(q[1]*k)[:, None]).sum(0)/max(1, len(q[1])); dc[i, sl] = (W['Torso'].T @ v)*V(sg, 1, 1)*14
            # las hombreras contra la cabeza
            for l, sl in (('D', H_D), ('I', H_I)):
                q = D.hundidos('Hombrera' + l, W, X, {n: -.022 for n in ('Cabeza', 'HocicoD', 'HocicoI', 'Mandibula', 'OrejaD', 'OrejaI', 'Copete')})
                if q: M, v = q[2], q[1]; info[3] = max(info[3], v.max()); dc[i, sl] = W['Hombro' + l].T @ np.linalg.solve(M.T @ M + np.eye(3)*(.05*len(v) + .5), M.T @ v)
        s.corre(hace); s.c += dc*relaja; return info
    def total(s):
        """Lo atravesado en toda la animación, más un poco por cada tirón que agreguen las correcciones."""
        q = [0.0]
        def hace(i, p, W, X): q[0] += s._coste(p, W, X)
        s.corre(hace); d = np.diff(s.c, axis=0)/s.dt; es = np.array([1.0]*3 + [.35]*3 + [.6]*3 + [.6]*3 + [.05]*6 + [.6]*6); return q[0]/len(s.c)*60 + .0009*float(((d*es)**2).mean(0).sum())
    def suaviza(s, sig=.028):
        from scipy.ndimage import gaussian_filter1d
        g = sig/s.dt
        if s.bucle: c = s.c[:-1]; c = gaussian_filter1d(c, g, axis=0, mode='wrap'); s.c[:-1] = c; s.c[-1] = c[0]
        else:
            s.c = gaussian_filter1d(s.c, g, axis=0, mode='nearest'); t = np.arange(s.K + 1)*s.dt
            for lado, fi in ((t, s.fijo0), (s.T - t, s.fijo1)):                                                        # sale de un reposo y vuelve a otro: ahí no se toca
                if fi is not None: k = np.clip(lado/.10, 0, 1); k = (k*k*(3 - 2*k))[:, None]; s.c = fi*(1 - k) + s.c*k
        s._topes()
    def quieta(s, i, vueltas=50):
        """Limpia una sola postura (la del cuadro i), sin mirar a las vecinas."""
        q = Clip.__new__(Clip); q.D, q.n, q.libre, q.bucle, q.K, q.dt, q.T = s.D, s.n, s.libre, False, 0, None, 1.0; q.c = s.c[i:i + 1].copy(); base = s.f(s.T*i/s.K); e = s.D.e; q.pose = lambda *_: aplica({a: v.copy() for a, v in base.items()}, q.c[0], e)
        def corre(hace): p = q.pose(); o, W, pos = e.resolver(p); hace(0, p, W, pos)
        q.corre = corre
        for k in range(vueltas):
            r = q.paso(.6); q._topes()
            if r[0] < .001 and r[1] < .002 and r[3] < .002: break
        s.c[i] = q.c[0]; return r
    def _coste(s, p, W, X):
        """Cuánto queda atravesado, en una sola cifra."""
        D = s.D; w2 = a_dos(p); suelta = float(p['espL'][0]) > .5; sq = lambda h, k: 0.0 if h is None else float((h[1]**2).sum())*k; q = 0.0
        if not s.libre and not suelta: q += sq(D.hundidos('Mandoble', W, X, ESPADA_EN if w2 > .5 else ESPADA_EN | {'ManoD': -.02, 'DedosD': -.02}), 1.0)
        for l in 'DI': en = brazo_en(l); q += sum(sq(D.hundidos(n + l, W, X, en), 3.0) for n in MANO) + sq(D.hundidos('Antebrazo' + l, W, X, en), 2.5)
        return q
    def planea(s, ts, cada=.045, malo=.010, ver=False):
        """El camino completo: en cada instante prueba sacar la espada por varios lados (adelante, afuera, arriba...) y después elige la seguidilla más limpia y más pareja."""
        n = max(3, int(round(s.T/cada))); fijas = {int(round(t/s.dt)) for t in ts if -1e-6 <= t <= s.T + 1e-6}; pasos = {int(round(s.K*k/n)) for k in range(n + 1)}; fj = sorted(fijas | {0, s.K})
        for a, b in zip(fj[:-1], fj[1:]):                                                                                # entre dos posturas cercanas, más seguido
            if (b - a)*s.dt < .36: pasos |= set(range(a, b, 2))
        ii = sorted({0, s.K} | fijas | pasos); ii = [i for k, i in enumerate(ii) if k == 0 or i in fijas or i - ii[k - 1] >= 2 or i == s.K]; e = s.D.e; CA = []
        def prueba(i, c0, vueltas):
            s.c[i] = c0; s.quieta(i, vueltas); p = s.pose(i); o, W, X = e.resolver(p); return s.c[i].copy(), s._coste(p, W, X)
        for i in ii:
            fi = s.fijo0 if i == 0 else s.fijo1 if i == s.K else None
            if fi is not None: CA.append([(np.array(fi, float), 0.0)]); continue
            p = s.pose(i, np.zeros(N_C)); o, W, X = e.resolver(p); antes = s._coste(p, W, X); L = [prueba(i, np.zeros(N_C), 40)]
            if (antes > .06 or L[0][1] > .002) and not s.libre and float(p['espL'][0]) < .5:
                RI = s._marco(p, 'I', W).T
                for d, w in (((0, 0, .22), (0, 0, 0)), ((-.24, 0, .06), (0, 0, 0)), ((-.18, .06, .20), (0, 0, 0)), ((0, .20, .16), (0, 0, 0)), ((.14, 0, .26), (0, 0, 0)), ((0, -.10, .26), (0, 0, 0)), ((0, 0, .20), (.7, 0, 0)), ((-.14, 0, .16), (0, 0, .7)), ((-.10, 0, .18), (0, -.7, 0)), ((0, 0, .20), (-.7, 0, 0))):
                    c0 = np.zeros(N_C); c0[E_COR], c0[E_GIR] = RI @ np.array(d), RI @ np.array(w); L.append(prueba(i, c0, 22))
            elif L[0][1] > .002 or antes > .10:                                                                       # la mano suelta: por adelante o por el costado
                for d in ((.20, 0, 0), (0, 0, .20), (.14, 0, .14), (.16, 0, -.12)): c0 = np.zeros(N_C); c0[M_D] = d; c0[M_I] = np.array(d)*(-1, 1, 1); L.append(prueba(i, c0, 22))
            CA.append(L)
        # la mejor seguidilla
        es = np.ones(N_C); es[E_COR] = es[M_D] = es[M_I] = 1/.10; es[E_GIR] = 1/.45; es[P_D] = es[P_I] = 1/1.2; es[H_D] = es[H_I] = 1/.10; ac = [np.array([q[1]*160 + .15*float(((q[0]*es)**2).sum()) for q in CA[0]])]; de = []
        for k in range(1, len(ii)):
            h = max(.02, (ii[k] - ii[k - 1])*s.dt); A = np.array([q[0] for q in CA[k - 1]])*es; f = []
            for c_, r in CA[k]: j = ac[-1] + ((A - c_*es)**2).sum(1)*(.035/h); b = int(j.argmin()); f.append((j[b] + r*160 + .15*float(((c_*es)**2).sum()), b))
            ac.append(np.array([q[0] for q in f])); de.append([q[1] for q in f])
        b = int(ac[-1].argmin()); camino = [b]
        for f in de[::-1]: b = f[b]; camino.append(b)
        camino = camino[::-1]
        if ver: print('   ', [(round(i*s.dt, 2), j, round(CA[k][j][1], 4)) for k, (i, j) in enumerate(zip(ii, camino)) if len(CA[k]) > 1])
        from scipy.interpolate import PchipInterpolator
        for k, (i, j) in enumerate(zip(ii, camino)): s.c[i] = CA[k][j][0]
        s.c = PchipInterpolator(ii, s.c[ii], axis=0)(np.arange(s.K + 1))
    def desde_claves(s, ts):
        """Limpia las posturas que se escribieron a mano (las de los segundos ts) y une esas correcciones: de ahí parte la búsqueda."""
        from scipy.interpolate import PchipInterpolator
        ii = sorted({int(round(t/s.dt)) for t in ts if -1e-6 <= t <= s.T + 1e-6} | {0, s.K}); R = {}
        for i in ii:
            if (i == 0 and s.fijo0 is not None): s.c[i] = s.fijo0
            elif (i == s.K and s.fijo1 is not None): s.c[i] = s.fijo1
            else: R[i] = s.quieta(i)
        s.c = PchipInterpolator(ii, s.c[ii], axis=0)(np.arange(s.K + 1)); return R
    def _topes(s):
        for sl, m in ((E_COR, .42), (E_GIR, 1.1), (M_D, .35), (M_I, .35), (P_D, 2.0), (P_I, 2.0), (H_D, .13), (H_I, .13)): L = np.linalg.norm(s.c[:, sl], axis=1, keepdims=True); s.c[:, sl] *= np.minimum(1, m/np.maximum(L, 1e-9))
    def busca(s, vueltas=26, ver=False):
        s.suaviza(.010); mejor = (s.total(), s.c.copy()); g = .016 if s.T < 1.4 and not s.bucle else .028
        if ver: print('   empieza en %.3f' % mejor[0])
        for k in range(vueltas):
            i = s.paso(.6); s.suaviza(g if k < vueltas - 5 else g*.6); t = s.total()
            if t < mejor[0]: mejor = (t, s.c.copy())
            if ver and (k % 4 == 0 or k == vueltas - 1): print('   vuelta %d: %.3f  espada %.1f, brazos %.1f, no llega %.1f, hombreras %.1f cm' % (k, t, *(i*78)))
        s.c = mejor[1]; return s
    def mide(s, pares=K.PARES):
        r = {}; e = s.D.e
        def hace(i, p, W, X):
            for nom, d, n, a, b, x in K.medir(s.D.ch, W, X, pares):
                if s.libre and a == 'Mandoble': continue
                r.setdefault(nom, []).append((round(i*s.dt, 3), round(d*78, 1), a, b, n))
        s.corre(hace); return r

def _donde(q, W, X, e):
    """Adónde se pidió la mano, en el mundo."""
    ej = ((W['Torso'], X['Torso'], e.P['Torso']), (W['Cabeza'], X['Cabeza'], e.P['Cabeza']), (W[e.raiz], X[e.raiz], np.zeros(3))); T = np.zeros(3); ac = 0
    for (Rk, xk, pk), w in zip(ej, q[10:13]):
        if w > 1e-4: T += w*(xk + Rk @ (q[:3] - pk)); ac += w
    return T/ac

def marco_de(p, l, W_, e):
    """El giro del marco en que está pedida la mano l."""
    from raton_ladron_huesos import mezcla_giro
    R_, ac = None, 0.0
    for k, n in zip(range(10, 13), ('Torso', 'Cabeza', None)):
        w = float(p['mano' + l][k])
        if w < 1e-4: continue
        Rk = W_[e.raiz] if n is None else W_[n]; ac += w; R_ = Rk if R_ is None else mezcla_giro(R_, Rk, w/ac)
    return R_


_T = None; APAGADO = False                                       # apagado mientras busca: las animaciones salen como se escribieron
def tabla():
    """{clip: (segundos por fila, filas)} o {} si todavía no hay."""
    global _T
    if _T is None: _T = {n: (q['dt'], np.array(q['c'], float)) for n, q in json.load(open(RUTA)).items()} if os.path.exists(RUTA) else {}
    return _T
def en(n, t):
    """Las correcciones de la animación n en el segundo t."""
    q = tabla().get(n.replace('_loop', ''))
    if q is None: return None
    dt, c = q; x = min(len(c) - 1.0, max(0.0, t/dt)); i = min(len(c) - 2, int(x)); u = x - i; return c[i]*(1 - u) + c[i + 1]*u


# de qué reposo sale cada animación y a cuál llega, cuando no lo dice ella misma
SALE = {'Recoge': 'Baile', 'Levanta': 'Caido', 'Se_duerme': 'Sentado', 'Despierta': 'Dormido', 'Se_para': 'Sentado', 'Aterriza': 'Aire'}
LLEGA = {'Planta': 'Baile', 'Cae': 'Caido', 'Se_duerme': 'Dormido', 'Despierta': 'Sentado', 'Se_sienta': 'Sentado', 'Salto': 'Aire'}
LETRA = {'I': 'Idle', 'G': 'Guardia', 'L': 'Libre', 'K': 'Guardia_libre'}
def sin_espada(n): return n in ('Libre', 'Guardia_libre', 'Caminar_libre', 'Correr_libre', 'Zarpazo1', 'Zarpazo2')

def graba_claves(*modulos):
    """Hace que cada animación recuerde en qué segundos tiene posturas escritas a mano."""
    orig = modulos[0].claves
    if getattr(orig, 'graba', False): return
    def f(L, *a, **k): g = orig(L, *a, **k); g.claves_ = [q[0] for q in L]; return g
    f.graba = True
    for q in modulos: q.claves = f
def tiempos(f):
    f = getattr(f, 'sola', f)
    if hasattr(f, 'claves_'): return f.claves_
    for c in (f.__closure__ or ()):
        if hasattr(c.cell_contents, 'claves_'): return c.cell_contents.claves_

def _uno(a):
    """Busca una animación (corre en otro proceso)."""
    D, clips, n, c0, c1, vueltas = _G['D'], _G['clips'], *a; t0 = time.time(); nom, T, f, fx, fps, u = clips[n]; bucle = nom.endswith('_loop'); q = Clip(D, n, T, f, libre=sin_espada(n), bucle=bucle); q.fijo0, q.fijo1 = c0, c1
    if bucle: q.desde_claves(list(np.linspace(0, T, max(8, int(T*3)), endpoint=False)))
    else: q.planea(tiempos(f) or [0, T], cada=.033 if T < 1.4 else .07 if T < 2.5 else .10)
    if bucle: q.c[-1] = q.c[0]
    q.busca(vueltas); return n, q.dt, q.c, q.mide(), time.time() - t0
def guarda(sal, ruta=RUTA):
    """Escribe la tabla: las largas, una fila cada dos."""
    d = {}
    for n, q in sorted(sal.items()):
        c, dt = np.array(q['c'], float), q['dt']
        if len(c) > 90 and (len(c) - 1) % 2 == 0: c, dt = c[::2], dt*2
        if np.abs(c).max() > 5e-4: d[n] = dict(dt=round(dt, 6), c=[[float('%.3f' % v) if abs(v) > 4e-4 else 0 for v in f] for f in c])
    open(ruta, 'w').write('{\n' + ',\n'.join('"%s": %s' % (n, json.dumps(q, separators=(',', ':'))) for n, q in d.items()) + '\n}\n')
_G = {}
def todo(m, ch, C, G, modulos, solo=None, vueltas=14, viejo=None, procesos=2, avisa=print):
    """Corre todas (o solo algunas, sobre lo que ya había) y devuelve {clip: {dt, c}} y lo que quedó sin arreglar."""
    import multiprocessing
    global APAGADO; APAGADO = True; graba_claves(C, *modulos); D = Despeja(m, ch, C, G); clips = {q[0].replace('_loop', ''): q for q in C.clips(D.e, G)}; _G.update(D=D, clips=clips); sal = dict(viejo or {}); mal = {}; va = lambda n: solo is None or n in solo
    bu = [n for n, q in clips.items() if q[0].endswith('_loop')]; c_0 = lambda n: np.array(sal[n]['c'][0], float) if n in sal else np.zeros(N_C)
    for tanda in (bu, [n for n in clips if n not in bu]):
        L = []
        for n in tanda:
            if not va(n): continue
            u = clips[n][5]; a, b = (LETRA.get(u[0]), LETRA.get(u[1])) if not isinstance(u, str) else (None, None); a, b = SALE.get(n, a), LLEGA.get(n, b); L.append((n, None if n in bu else c_0(a) if a else None, None if n in bu else c_0(b) if b else None, vueltas))
        for n in sorted({q for q, *_ in L}): D.solido('Torso')
        L.sort(key=lambda q: -clips[q[0]][1])
        with multiprocessing.get_context('fork').Pool(procesos) as po:
            for n, dt, c, r, s_ in po.imap_unordered(_uno, L): sal[n] = dict(dt=dt, c=np.round(c, 4).tolist()); mal[n] = r; avisa('%-16s %.0f s' % (n, s_), ' | '.join('%s %.1f a los %.2f (%s-%s) x%d' % (k.replace('espada en ', 'E:').replace(' en el cuerpo', ''), *(lambda p: (p[1], p[0], p[2], p[3]))(max(v, key=lambda z: z[1])), len(v)) for k, v in sorted(r.items(), key=lambda z: -max(x[1] for x in z[1])) if max(x[1] for x in v) >= 2.5) or 'limpia', flush=True)
    return sal, mal


if __name__ == '__main__':
    import maine_coon_vivo as G, maine_coon_clips as C, maine_coon_pelea as PE, maine_coon_gestos as GE
    K.H = .009; K.Bulto.__init__.__defaults__ = (.009,)                                                                # acá todo va en medidas del modelo, sin achicar
    solo = sys.argv[1].split(',') if len(sys.argv) > 1 else None; t0 = time.time(); m = Modelo(G.MC.NOMBRE, 5); G.materiales_vivos(m); G.armar(m); e = C.esqueleto(m, G); C.E_.update(e=e, R=G, m=m); ch = K.Choques(m, 'superior')
    viejo = {n: dict(dt=q['dt'], c=q['c']) for n, q in json.load(open(RUTA)).items()} if solo and os.path.exists(RUTA) else None; sal, mal = todo(m, ch, C, G, (PE, GE), solo=solo, viejo=viejo); guarda(sal); print('%.0f s' % (time.time() - t0))
