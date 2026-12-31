"""Del cuerpo del primer Husky al de ahora: las 167 animaciones se escribieron para un perro de 2,05 bloques y las hace uno de 2,5, más ancho, de brazos y patas más largos.

No basta con agrandar los números: con la cabeza del mismo porte y la espalda más ancha, una pata en el hocico quedaría flotando y otra en la cadera, metida en el cuerpo. Por
eso hay dos esqueletos. El viejo (husky_siberiano_antes.json: solo dónde nacía cada pieza, sacado del commit 4afb309b) hace la postura tal como se escribió, y de ahí se mira qué
estaba tocando cada mano: la cara, el pecho, un muslo, el suelo, la otra mano o nada. El nuevo toca lo mismo en su propio cuerpo.

    e.resolver(p)       recibe la postura escrita para el viejo y arma al nuevo
    e.viejo             el esqueleto de antes, con el que se escriben los agarres (espada, palma, puño) y se calculan los efectos de cada clip
    e.pasa(W, pos)(x)   un punto de cuando era chico (dónde salta la nieve, dónde brilla la hoja), en el cuerpo de ahora
"""
import json, math, os, types
import numpy as np
from prismas import *
from bipedo import Bipedo, I3, M_, cruz, lleva, mezcla_giro
import husky_siberiano as MC

DATOS = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'husky_siberiano_antes.json')))
A_ = lambda q: np.array(q, float)
KZ = 1.235                                                      # el paso: con esto camina y corre a la misma velocidad que todos, contando su porte
KPA = 1.42                                                      # las patas en el aire: lo que crecieron del muslo al tobillo
KE = 1.235                                                      # el tamaño de los efectos y lo que se abren
KB = 1.27                                                       # los brazos y las armas
R1 = types.SimpleNamespace(N_COLA=9, JUNTAS=[A_(q) for q in DATOS['juntas']], GOLA={n: (g, A_(d)) for n, (g, d) in DATOS['gola'].items()}, HOJAS={n: (g, A_(d)) for n, (g, d) in DATOS['hojas'].items()}, EJE_COM={l: A_(q) for l, q in DATOS['com'].items()}, EJE_DOBLEZ={l: A_(q) for l, q in DATOS['doblez'].items()},
                           HC=A_(DATOS['HC']), VAINA=(V(-.215, 1.485, -.300), V(.205, .870, -.300), V(.3, 1.2, -.3)), TRONCO_EJES=(V(.09, 1, .02), V(.03, .02, -1)), BOCA=.150, COLA_BASE=(0, .836, -.200))
R1.h_ = lambda x, y, z: R1.HC + V(x, y, z)

def _seccion(T):
    Q = np.array(T, float); ys = np.linspace(Q[0][0], Q[-1][0], 200); G = np.array([curva([(q[0], q[1:]) for q in Q], y) for y in ys])
    def f(y): return [float(np.interp(y, ys, G[:, i])) for i in range(4)]                                               # z, lado, adelante, atrás
    return f
_T1, _C1, _T2, _C2 = _seccion(DATOS['tronco']), _seccion(DATOS['cadera']), _seccion(MC.TRONCO), _seccion(MC.CADERA)
def _radio(sec, y, s, c): z, a, f, b = sec(y); return z, ((abs(s)/a)**2.2 + (abs(c)/(f if c >= 0 else b))**2.2)**(-1/2.2)
SUAVE = lambda d, a, b: 1 - suave((d - a)/(b - a))
LIMBOS = ((('Muslo', 'Canilla'), (.150, .125), (.200, .140)), (('Canilla', 'Pie'), (.110, .085), (.133, .100)))              # de dónde a dónde, y lo gordo que era y que es
RIGIDAS = {'Mandoble': KB, 'Hacha2': KB, 'Shuriken': 1.19, 'Tronco': 1.0, 'Frasco': KB, 'Cola8': 1.25}                        # lo que lleva en la mano, y cuánto creció

class Anclas:
    """Las partes del cuerpo viejo y del nuevo, ya en su pose: con ellas se pasa un punto de uno al otro."""
    def __init__(s, P1, P2, W1, pos1, W2, pos2): s.P1, s.P2, s.W1, s.pos1, s.W2, s.pos2 = P1, P2, W1, pos1, W2, pos2
    def cabeza(s, x):
        q = s.W1['Cabeza'].T @ (x - s.pos1['Cabeza']) + s.P1['Cabeza'] - R1.HC; e = (q - V(0, 0, .06))/V(.33, .30, .42); k = float(np.linalg.norm(e)); d = float(np.linalg.norm(q - V(0, 0, .06)))*(1 - 1/max(k, 1.0)); return d, s.pos2['Cabeza'] + s.W2['Cabeza'] @ (q + MC.HC - s.P2['Cabeza'])
    def tronco(s, x):
        t = s.W1['Torso'].T @ (x - s.pos1['Torso']) + s.P1['Torso']; c = s.W1['Cadera'].T @ (x - s.pos1['Cadera']) + s.P1['Cadera']; k = suave((t[1] - .80)/.20); R = []
        for q, n, sa, sb, y0, y1 in ((c, 'Cadera', _C1, _C2, .625, .925), (t, 'Torso', _T1, _T2, .870, 1.400)):
            y = min(y1, max(y0, q[1])); z = sa(y)[0]; v = V(q[0], 0, q[2] - z); r = max(1e-6, float(np.hypot(v[0], v[2]))); se, co = v[0]/r, v[2]/r; _, ra = _radio(sa, y, se, co); y2 = MC.ya(y); z2, rb = _radio(sb, y2, se, co); fuera = r - ra
            r2 = rb + fuera if fuera > 0 else rb*r/ra; R.append((math.hypot(max(0.0, fuera), q[1] - y), s.pos2[n] + s.W2[n] @ (V(se*r2, y2 + (q[1] - y), z2 + co*r2) - s.P2[n])))
        return R[0][0]*(1 - k) + R[1][0]*k, R[0][1]*(1 - k) + R[1][1]*k
    def pierna(s, x):
        me = (9.0, x)
        for l in 'DI':
            for (a, b), ra, rb in LIMBOS:
                A, B, C, D = s.pos1[a + l], s.pos1[b + l], s.pos2[a + l], s.pos2[b + l]; u = B - A; t = min(1.0, max(0.0, float((x - A) @ u/(u @ u)))); v = x - A - u*t; r = max(1e-6, float(np.linalg.norm(v))); g1 = ra[0] + (ra[1] - ra[0])*t; g2 = rb[0] + (rb[1] - rb[0])*t
                if r - g1 < me[0]: w = s.W2[a + l] @ s.W1[a + l].T @ v/r; me = (r - g1, C + (D - C)*t + w*(g2 + r - g1 if r > g1 else g2*r/g1))
        return me
    def rigida(s, n, x, k):
        q = s.W1[n].T @ (x - s.pos1[n]); return s.pos2[n] + s.W2[n] @ (q*k)

def junta_pesos(L, x0):
    """L: [(peso, lugar)]. Lo que nadie reclama se queda en x0."""
    w = np.array([q[0] for q in L]); m = float(w.max()) if len(w) else 0.0
    if m <= 1e-6: return x0
    k = w*w; k /= k.sum(); return x0*(1 - m) + sum(a*q[1] for a, q in zip(k, L))*m

def _viejo(completo, extras):
    P = DATOS['piezas']; solo = None if completo else {'Husky_Siberiano', 'Cadera', 'Torso', 'Pecho', 'Cuello', 'Cabeza', 'Tronco', 'Mandoble', 'Hacha2'} | {a + l for a in ('Hombro', 'Brazo', 'Antebrazo', 'Mano', 'Muslo', 'Canilla', 'Pie') for l in 'DI'}
    m = types.SimpleNamespace(orden=[n for n in P if solo is None or n in solo]); m.piezas = {n: dict(pivote=A_(P[n][0]), padre=P[n][1], escala=1.0) for n in m.orden}
    G, a, f, n = (A_(q) for q in DATOS['arma']); bo = A_(DATOS['planta']) - A_(DATOS['tobillo']); ojo = {l: tuple(A_(q) if isinstance(q, list) else q for q in L) for l, L in DATOS['ojo'].items()}
    e = Bipedo(m, 'Husky_Siberiano', {l: tuple(A_(q) for q in L) for l, L in DATOS['mano'].items()}, ojo, eje_arma=a, arma=None, centro=(0, .86, 0), planta=(0, bo[1], bo[2]), parpado=60*1.09, extras=extras(R1) if completo else None, rodillas=.24, lado='I', codos=None)
    e.filo = f; e.agarre = {'I': G - e.P['ManoI']}; e.agarre['D'] = e.agarre['I']*V(-1, 1, 1); e.R = R1; return e

CADERA_K, PIE_XZ = V(1.35, 1.44, 1.35), V(KZ, 1.30, KZ)
def traductor(e, extras):
    """Le enseña al esqueleto nuevo e a recibir las posturas del viejo."""
    base = e.resolver; R1.ESCALA = e.R.ESCALA; e.viejo = _viejo(True, extras); chico = _viejo(False, extras); so = {n for n in chico.P}
    grande = Bipedo(types.SimpleNamespace(orden=[n for n in e.m.orden if n in so], piezas={n: dict(pivote=e.P[n], padre=e.padre[n], escala=1.0) for n in so if n in e.P}), e.raiz, {l: (e.ma[l]['d'], e.ma[l]['n'], e.ma[l]['s']) for l in 'DI'}, e.ojos, eje_arma=e.ma['I']['a'], centro=e.centro, planta=e.planta, parpado=e.par, rodillas=e.rod, lado=e.lado, codos=None)
    ka = (e.br['D']['a'] + e.br['D']['b'])/(chico.br['D']['a'] + chico.br['D']['b'])
    def cuerpo(p):
        """Lo que no son las manos: la cadera a su altura, los pies más abiertos, los saltos más altos."""
        q = {k: v.copy() for k, v in p.items()}; q['cadera'] = q['cadera']*CADERA_K; r = q['raiz']; q['raiz'] = r*V(KZ, 1.25 if r[1] > 0 else 1.35, KZ)
        for l in 'DI': f = q['pie' + l]; su = min(1.0, max(0.0, float(f[7]))); f[:3] = f[:3]*(PIE_XZ*(1 - su) + KPA*su)
        for a in ('desliza', 'desliza2'): q[a] = q[a]*KB
        for a in ('espL', 'hacL'): q[a][1:4] *= KB
        return q
    def resolver(p):
        q = cuerpo(p); _, W1, pos1 = chico.resolver(p); _, W2, pos2 = grande.resolver(q); an = Anclas(chico.P, e.P, W1, pos1, W2, pos2); R0, r0 = W2[e.raiz], pos2[e.raiz]; R0v, r0v = W1[e.raiz], pos1[e.raiz]; k = float(p['tro'][0]); tro = None
        if k > .001:                                                                                                    # Don Tronco fuera del cinto: lo sostiene en el mismo lugar del cuerpo
            x = r0v + R0v @ p['tro'][1:4]; y = junta_pesos([(SUAVE(d, .10, .50), z) for d, z in (an.cabeza(x), an.tronco(x))], r0 + R0 @ (p['tro'][1:4]*V(KZ, 1.22, KZ))); q['tro'][1:4] = R0.T @ (y - r0); tro = (x, y)
        X = {}
        for l, sg in (('D', 1), ('I', -1)):
            Rm = W1['Mano' + l]; x = pos1['Mano' + l] + Rm @ chico.agarre[l]; S1 = pos1['Torso'] + W1['Torso'] @ (chico.P['Brazo' + l] - chico.P['Torso']); S2 = pos2['Torso'] + W2['Torso'] @ (e.P['Brazo' + l] - e.P['Torso'])
            L = [(SUAVE(d, .05, .30), z) for d, z in (an.cabeza(x),)] + [(SUAVE(d, .03, .22), z) for d, z in (an.tronco(x),)] + [(SUAVE(d, .02, .16), z) for d, z in (an.pierna(x),)]
            if tro is not None: d = float(np.linalg.norm(x - tro[0])); L.append((k*SUAVE(d, .26, .46)*1.3, tro[1] + (x - tro[0])*1.05))
            y = junta_pesos([(min(1.0, w), z) for w, z in L], S2 + (x - S1)*ka); su = SUAVE(x[1], .10, .42); y[1] = y[1]*(1 - su) + x[1]*1.24*su; X[l] = (x, y, Rm)                              # cerca del suelo, el suelo manda
        d = X['D'][0] - X['I'][0]; w = SUAVE(float(np.linalg.norm(d)), .20, .46)                                        # las dos manos juntas siguen juntas
        if w > 0: c = (X['D'][1] + X['I'][1])/2; X = {l: (x, y*(1 - w) + (c + d*sg*.5*1.20)*w, R) for (l, (x, y, R)), sg in zip(X.items(), (1, -1))}
        for l, (x, y, Rm) in X.items():
            H = R0.T @ Rm @ chico.ma[l]['M']; a, dd = H[:, 0], cruz(H[:, 0], H[:, 1]); R_ = R0 @ M_(a, cruz(dd, a)) @ e.ma[l]['M'].T; z = q['mano' + l]; z[:3] = R0.T @ (y - R_ @ e.agarre[l] - r0); z[3:6], z[6:9] = a, dd; z[10:13] = 0, 0, 1
        return base(q)
    e.resolver = resolver
    def pasa(p, W, pos):
        """El mapa de los efectos: con la postura p del viejo y el nuevo ya resuelto."""
        _, W1, pos1 = e.viejo.resolver(p); an = Anclas(e.viejo.P, e.P, W1, pos1, W, pos); va = [(n, k) for n, k in RIGIDAS.items() if n in W1 and n in W]
        def punto(x):
            x = np.asarray(x, float); b = V(x[0]*KE, MC.ya(x[1]) if x[1] < 2.2 else 2.68 + (x[1] - 2.2)*1.1, x[2]*KE); L = []
            d, z = an.cabeza(x); L.append((SUAVE(d, .20, .75), z))
            for n, k in va:
                if n in ('Mandoble', 'Hacha2'): a = W1[n] @ e.viejo.ma['I' if n == 'Mandoble' else 'D']['a']; t = float((x - pos1[n]) @ a); d = float(np.linalg.norm(x - pos1[n] - a*min(1.25, max(-.9, t))))
                else: d = float(np.linalg.norm(x - pos1[n]))
                L.append((SUAVE(d, .10, .40), an.rigida(n, x, k)))
            for l in 'DI': d = float(np.linalg.norm(x - pos1['Mano' + l] - W1['Mano' + l] @ e.viejo.agarre[l])); g = e.viejo.agarre[l]; L.append((SUAVE(d, .10, .36), pos['Mano' + l] + W['Mano' + l] @ (e.agarre[l] + (W1['Mano' + l].T @ (x - pos1['Mano' + l]) - g)*1.2)))
            return junta_pesos(L, b)
        return punto, W1, pos1
    e.pasa = pasa; return e
