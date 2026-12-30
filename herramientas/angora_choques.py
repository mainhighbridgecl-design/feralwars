"""Qué se atraviesa en el Angora: el arma y las manos con el cuerpo, la cabeza y las telas, la cola con las piernas, y lo que quede bajo el suelo.

    python3 herramientas/angora_choques.py horno.pkl [--solo=Reza,Pluma] [--clase=mago] [--fps=15] [--minimo=.03] [--todo]

horno.pkl: el modelo ya achicado con sus animaciones horneadas, (modelo, {clip: (segundos, poses)}, estado de angora_vivo). El pelo es blando y se deja hundir: lo que cuenta es el cuerpo de
adentro, que aquí son elipsoides puestos en cada hueso. Las telas se prueban de verdad: triángulo por triángulo contra el palo del arma.
"""
import math, os, sys, time
import numpy as np, cloudpickle
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import angora_vivo as G
from prismas import *
EST = ('GOLA', 'TELAS', 'CADENAS', 'EJES_MANO', 'EJE_OJO', 'EJE_COM', 'NUEVO')
# hueso: (centro, radios) en las medidas de modelar, con el cuerpo de ahora
CUERPO = {'Pecho': (V(0, 1.24, -.02), V(.330, .220, .265)), 'Torso': (V(0, .98, .0), V(.285, .240, .250)), 'Cadera': (V(0, .800, -.02), V(.290, .150, .235))}
CABEZA = [(V(0, 1.790, .045), V(.330, .285, .320)), (V(0, 1.660, .310), V(.145, .092, .170)), (V(0, 1.560, .270), V(.120, .055, .160))]
def huesos_(P):
    """[(nombre, hueso, desde, hasta, radio de un lado, radio del otro)]: las cápsulas de brazos, piernas y cola."""
    L = []
    for l in 'DI':
        L += [('brazo ' + l, 'Brazo' + l, P['Brazo' + l], P['Antebrazo' + l], .125, .105), ('antebrazo ' + l, 'Antebrazo' + l, P['Antebrazo' + l], P['Mano' + l], .100, .085), ('muslo ' + l, 'Muslo' + l, P['Muslo' + l], P['Canilla' + l], .165, .140), ('canilla ' + l, 'Canilla' + l, P['Canilla' + l], P['Pie' + l], .130, .110), ('pie ' + l, 'Pie' + l, P['Pie' + l] + V(0, -.10, .02), P['Pie' + l] + V(0, -.11, .20), .095, .085)]
    return L
ARMAS = {'clerigo': ('Mandoble', 'Lucero'), 'mago': ('Mandoble',), 'arquero': ('Arco', 'PalaTA', 'PalaTB')}
class Mira:
    def __init__(s, m, clase, ropa='superior'):
        s.m, s.c = m, clase; e = m.escala; s.pv = {n: np.asarray(q['pivote'], float) for n, q in m.piezas.items()}; s.pa = {n: q['padre'] for n, q in m.piezas.items()}; s.P = {n: x/e for n, x in s.pv.items()}; s.e = e; va = G.se_ven({r: ropa for r in G.RANURAS}, clase); s.cap = huesos_(s.P)
        s.arma, s.tela = {}, {}
        for n in m.orden:
            F = [f for f in m.piezas[n]['caras'] if G.ranura_de(f[3]) in va]
            if not F: continue
            T = np.array([(f[0][0], f[0][a], f[0][a + 1]) for f in F for a in range(1, len(f[0]) - 1)], float); w = None
            if n in m.blandas: B, w = m.blandas[n](T.reshape(-1, 3)/e); w = (list(B), np.asarray(w, float)); w = (w[0], w[1]/np.maximum(1e-9, w[1].sum(1, keepdims=True)))
            if any(G.ranura_de(f[3]).startswith('arma') for f in F) and n in ARMAS[clase]: Q = T.reshape(-1, 3); k = np.unique((Q/.02).round().astype(int), axis=0, return_index=True)[1]; s.arma[n] = (Q[k], None if w is None else (w[0], w[1][k]))
            elif w is not None: s.tela[n] = (T.reshape(-1, 3), w)
        s.mano = {l: {n: np.unique((np.concatenate([f[0] for f in m.piezas[n + l]['caras']])/.012).round(), axis=0)*.012 for n in ('Mano', 'Dedos', 'Puntas', 'Pulgar')} for l in 'DI'}
    def mundo(s, p):
        W, X = {}, {}
        for n in s.m.orden:
            q = p.get(n, {}); a = s.pa[n]; e = q.get('s', s.m.piezas[n]['escala']); R = np.asarray(q.get('r', np.eye(3)), float)*np.asarray(e, float); d = s.pv[n] - (s.pv[a] if a else 0) + np.asarray(q.get('t', (0, 0, 0)), float)
            if a: W[n], X[n] = W[a] @ R, X[a] + W[a] @ d
            else: W[n], X[n] = R, d
        return W, X
    def pon(s, n, P, w, W, X):
        if w is None: return (P - s.pv[n]) @ W[n].T + X[n]
        Q = np.zeros_like(P)
        for k, b in enumerate(w[0]):
            q = w[1][:, k] > 1e-4
            if q.any(): Q[q] += w[1][q, k:k + 1]*((P[q] - s.pv[b]) @ W[b].T + X[b])
        return Q
    def solidos(s, W, X, quita=()):
        """[(nombre, centro, giro inverso, radios)] en bloques."""
        L = []; e = s.e
        for n, (c, r) in CUERPO.items():
            if n in W: L.append(({'Pecho': 'pecho', 'Torso': 'panza', 'Cadera': 'cadera'}[n], X[n] + W[n] @ ((c - s.P[n])*e), np.linalg.inv(W[n]), r*e))
        for i, (c, r) in enumerate(CABEZA): L.append((('cráneo', 'hocico', 'mentón')[i], X['Cabeza'] + W['Cabeza'] @ ((c - s.P['Cabeza'])*e), np.linalg.inv(W['Cabeza']), r*e))
        for nom, h, a, b, ra, rb in s.cap:
            if nom in quita: continue
            A, B = (X[h] + W[h] @ ((q - s.P[h])*e) for q in (a, b)); u = B - A; l = float(np.linalg.norm(u)); u = u/max(l, 1e-9); S, N = marco(u); L.append((nom, (A + B)/2, np.stack([S, u, N]), np.array([(ra + rb)/2, l/2/e + (ra + rb)*.36, (ra + rb)/2])*e))
        return L
    def hundido(s, Q, so):
        """[(hondura en bloques, nombre)] de los puntos Q en cada sólido."""
        r = []
        for nom, c, Ri, ra in so:
            z = (Q - c) @ Ri.T/ra; g = np.linalg.norm(z, axis=1); k = int(g.argmin())
            if g[k] < 1: r.append((float((1 - g[k])*ra.min()), nom))
        return r
    def cuadro(s, p, tela=True):
        W, X = s.mundo(p); r = []; A = np.concatenate([s.pon(n, P, w, W, X) for n, (P, w) in s.arma.items()]); so = s.solidos(W, X); mI = X['ManoI']; MI = np.concatenate([(P - s.pv[n + 'I']) @ W[n + 'I'].T + X[n + 'I'] for n, P in s.mano['I'].items()]); MD = np.concatenate([(P - s.pv[n + 'D']) @ W[n + 'D'].T + X[n + 'D'] for n, P in s.mano['D'].items()])
        r += [('arma', n, h) for h, n in s.hundido(A, [q for q in so if q[0] not in ('antebrazo I', 'antebrazo D')])]
        r += [('mano D', n, h) for h, n in s.hundido(MD, [q for q in so if q[0] not in ('antebrazo D', 'brazo D')])] + [('mano I', n, h) for h, n in s.hundido(MI, [q for q in so if q[0] not in ('antebrazo I', 'brazo I')])]
        co = np.array([X[f'Cola{i}'] for i in range(3, 9)]); r += [('cola', n, h) for h, n in s.hundido(co, [q for q in so if not q[0].startswith('antebrazo')])]
        for nom, Q in (('arma', A), ('mano D', MD), ('mano I', MI)):
            y = float(Q[:, 1].min())
            if y < -.02: r.append((nom, 'suelo', -y))
        if tela:
            O = X['Mandoble'] if s.c != 'arquero' else X['Arco']
            if s.c != 'arquero':
                q = A - A.mean(0); d = np.linalg.svd(q[::max(1, len(q)//300)], full_matrices=False)[2][0]; d = d*math.copysign(1, float(d @ (X['Lucero' if s.c == 'clerigo' else 'Chispazo'] - O))); u = (A - O) @ d; segs = [(O + d*u.min(), O + d*u.max())]
            else: J = [X['CuerdaA'], X['PalaA1'], X['PalaA0'], X['Arco'], X['PalaB0'], X['PalaB1'], X['CuerdaB']]; segs = list(zip(J[:-1], J[1:]))
            for n, (P, w) in s.tela.items():
                T = s.pon(n, P, w, W, X).reshape(-1, 3, 3); e1, e2 = T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]
                for a, b in segs:
                    d = b - a; hh = np.cross(d, e2); D = (e1*hh).sum(1); ok = np.abs(D) > 1e-12; f = 1/np.where(ok, D, 1); s_ = a - T[:, 0]; x = f*(s_*hh).sum(1); q = np.cross(s_, e1); y = f*(q @ d); t = f*(e2*q).sum(1); k = ok & (x >= 0) & (y >= 0) & (x + y <= 1) & (t >= 0) & (t <= 1)
                    if k.any():
                        pu = a + d*t[k][:, None]; lejos = np.linalg.norm(pu - mI, axis=1) > .17
                        if lejos.any(): r.append(('arma', 'tela ' + n, .05 if lejos.sum() < 2 else float(np.ptp(t[k][lejos])*np.linalg.norm(d))))
        return r
def carga(ruta):
    m, L, est = cloudpickle.load(open(ruta, 'rb'))
    for n in EST: d = getattr(G, n); d.clear(); d.update(est[n])
    G.JUNTAS[:] = G.NUEVO['juntas']; return m, L
def repaso(m, L, clases, solo=None, fps=15, minimo=.03, ropa='superior'):
    tot = {}
    for c in clases:
        M = Mira(m, c, ropa)
        for n, (T, P) in L.items():
            if solo and n not in solo: continue
            de = getattr(m, 'de_quien', {}).get(n, getattr(m, 'de_quien', {}).get(n + '_loop', 'todos'))
            if de not in ('todos', c): continue
            pa = max(1, int(round(30/fps))); z = {}
            for i in range(0, len(P), pa):
                for a, b, h in M.cuadro(P[i]):
                    if h > minimo: z.setdefault((a, b), []).append((h, i/30))
            for (a, b), v in z.items(): tot[c, n, a, b] = (max(v), len(v), v[0][1], v[-1][1])
    return tot
if __name__ == '__main__':
    t0 = time.time(); op = {a[2:].split('=')[0]: a.split('=')[1] if '=' in a else '1' for a in sys.argv[1:] if a.startswith('--')}; ar = [a for a in sys.argv[1:] if not a.startswith('--')]; m, L = carga(ar[0]); R = repaso(m, L, op['clase'].split(',') if 'clase' in op else G.CLASES, op['solo'].split(',') if 'solo' in op else None, float(op.get('fps', 15)), float(op.get('minimo', .03)))
    for (c, n, a, b), ((h, t), k, t0_, t1_) in sorted(R.items(), key=lambda q: (q[0][0], q[0][1], -q[1][0][0])): print(f'{c:8s} {n:22s} {a:7s} en {b:16s} {h*100:5.1f} cm a los {t:.2f} s · {k} cuadros, de {t0_:.2f} a {t1_:.2f}')
    print(len(R), 'avisos,', round(time.time() - t0), 's')
