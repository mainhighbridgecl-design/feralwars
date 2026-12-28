"""El Esfinge que uno ocupa: el gato mago, él y ella, con todo lo que se pone. Es el segundo diseño, hecho para moverse.

    import esfinge_vivo as G; G.quien('ella'); m = G.construir()            un proceso por cada uno: las medidas son globales

Las ranuras son las del juego: casco (capucha), armadura (túnica, pelerina, mangas y capa), pantalones (falda, cinto y lo que cuelga), zapatos (sandalias y
canilleras) y arma (bastón). «_epico» y «_legendario» son los adornos de esas rarezas; «sin_<ranura>» es la piel que se ve si esa ropa no está.
Sin nada puesto no lleva NADA: quién es lo dicen la cara, la piel y la tinta.

Lo que se dobla (m.blandas) reparte su peso: la túnica, como la piel; la pelerina, entre el torso y las hombreras; las faldas, todas en un mismo campo de tela; la capa y
las mangas, cada una en el suyo; la punta de la capucha, el velo y las cintas, en cadenas. El esqueleto está en esfinge_huesos.py.
"""
import inspect, math, random, sys
import numpy as np
from scipy.spatial import cKDTree
import esfinge as G, esfinge2 as E2, esfinge_ropa as R, esfinge2_ropa as R2, esfinge_cuerpo as C
from prismas import *
from placas import superficie, linea, placa, ribete
from raton_ladron import bola, aro, disco, tela
from pano import Pano, elipsoide, capsula
X, Y, Z, S = G.X, G.Y, G.Z, G.S
NOMBRE = G.NOMBRE; h_ = C.h_; sm = C.sm; W1 = V(1, 1, 1)
RANURAS = ('armadura', 'pantalones', 'zapatos', 'casco', 'arma')
ESCALA = .78                                                    # del modelo al mundo, con porte 1 (como los Maine Coon)
EJES_MANO, EJE_OJO, EJE_COM = G.EJES_MANO, G.EJE_OJO, C.EJE_COM
QUIEN = 'el'
def quien(q): global QUIEN; QUIEN = q; G.sexo(q); R2.colores()
def t_(n): return getattr(G, n)

# ------------------------------------------------------------------------------ vestir
def viste(m, ranura, f, *a, **k):
    """Corre f y anota en qué ranura va cada cara nueva. ranura: un nombre, o una función (pieza, cara) -> nombre o None (siempre puesto)."""
    n0 = {n: len(q['caras']) for n, q in m.piezas.items()}; r = f(*a, **k)
    for n, q in m.piezas.items():
        for c in q['caras'][n0.get(n, 0):]:
            if '|' in c[3]: continue
            s = ranura(n, c) if callable(ranura) else ranura
            if s: mt = c[3] + '|' + s; m.mats.setdefault(mt, m.mats[c[3]]); c[3] = mt
    return r
def ranura_de(mat): return mat.split('|')[1] if '|' in mat else ''
def nuevas(m, f, *a, **k): n0 = set(m.piezas); f(*a, **k); return [n for n in m.orden if n not in n0]
def cuelga_de(m, n, madre, pivote=None):
    """Una pieza rígida, armada en reposo, que sigue a un hueso."""
    m.piezas[n].update(padre=madre, pivote=np.asarray(m.piezas[madre]['pivote'] if pivote is None else pivote, float).copy())
def separa(m, de, nombre, pivote, padre, cual):
    """Pasa a una pieza nueva las caras de otra que cumplen cual(centro)."""
    C_ = m.piezas[de]['caras']; si = [cual(c[0].mean(0)) for c in C_]; m.pieza(nombre, pivote, padre); m.piezas[nombre]['caras'] = [c for c, z in zip(C_, si) if z]; m.piezas[de]['caras'] = [c for c, z in zip(C_, si) if not z]; return nombre
def blanda(m, n, f, padre=None): m.piezas[n]['padre'] = padre or NOMBRE; m.blandas[n] = f

MALLAS = {}                                                     # pieza -> (puntos, normales) de cada tela, tal como la dibujó el diseño
_pano = R2.pano
def _pano_anota(m, P, N, *a, **k): MALLAS[m.act] = (np.asarray(P, float).copy(), np.asarray(N, float).copy()); return _pano(m, P, N, *a, **k)
R2.pano = R.pano = _pano_anota

# ------------------------------------------------------------------------------ campos de tela: una grilla de huesos que mueve todo lo que tiene cerca
class Campo:
    """La grilla de una tela en reposo. filas y cols: qué nudos son huesos; la fila 0 va agarrada. pesos(X): entre qué huesos queda cada punto. anillo: la última columna sigue
    con la primera. partes: tramos de columnas que no se cosen entre sí más abajo de la fila `corte` (el tajo de la capa)."""
    def __init__(s, nombre, Q, filas, cols, agarre, anillo=False, tajo=None, fino=6):
        s.n, s.Q, s.filas, s.cols, s.agarre, s.anillo, s.tajo = nombre, np.asarray(Q, float), list(filas), list(cols), agarre, anillo, tajo; F, C_ = s.Q.shape[:2]; vs = np.linspace(0, C_ if anillo else C_ - 1, (C_ if anillo else C_ - 1)*fino + 1); us = np.linspace(0, F - 1, (F - 1)*fino + 1)
        if tajo: vs = vs[(vs <= tajo - 1) | (vs >= tajo)]
        U, V_ = np.meshgrid(us, vs, indexing='ij'); s.uv = np.stack([U.ravel(), V_.ravel()], 1); s.arbol = cKDTree(s.punto(s.uv)); s.H = [f'{nombre}{f}_{c}' for f in s.filas[1:] for c in s.cols]
    def punto(s, uv):
        F, C_ = s.Q.shape[:2]; y = np.clip(uv[:, 0], 0, F - 1.0001); x = uv[:, 1] % C_ if s.anillo else np.clip(uv[:, 1], 0, C_ - 1.0001); i, j = y.astype(int), x.astype(int); a, b = (y - i)[:, None], (x - j)[:, None]; j2 = (j + 1) % C_ if s.anillo else j + 1; return (s.Q[i, j]*(1 - b) + s.Q[i, j2]*b)*(1 - a) + (s.Q[i + 1, j]*(1 - b) + s.Q[i + 1, j2]*b)*a
    def busca(s, X_): return s.uv[s.arbol.query(X_)[1]]
    def reparte(s, uv):
        fh, ch = np.array(s.filas, float), np.array(s.cols, float); C_ = s.Q.shape[1]; n = np.arange(len(uv)); W = np.zeros((len(uv), 1 + len(s.H))); i = np.clip(np.searchsorted(fh, uv[:, 0], 'right') - 1, 0, len(fh) - 2); a = np.clip((uv[:, 0] - fh[i])/(fh[i + 1] - fh[i]), 0, 1); x = uv[:, 1]; K = len(ch)
        if s.anillo: x = x % C_; j = (np.searchsorted(ch, x, 'right') - 1) % K; j2 = (j + 1) % K; paso = (ch[j2] - ch[j]) % C_; b = ((x - ch[j]) % C_)/paso
        else:
            j = np.clip(np.searchsorted(ch, x, 'right') - 1, 0, K - 2)
            if s.tajo: k = int(np.searchsorted(ch, s.tajo)); j = np.where(x <= s.tajo - 1, np.minimum(j, k - 2), np.maximum(j, k))
            j2 = j + 1; b = np.clip((x - ch[j])/(ch[j2] - ch[j]), 0, 1)
        ix = lambda r, c: np.where(r == 0, 0, 1 + (r - 1)*K + c)
        for r, c, q in ((i, j, (1 - a)*(1 - b)), (i, j2, (1 - a)*b), (i + 1, j, a*(1 - b)), (i + 1, j2, a*b)): np.add.at(W, (n, ix(r, c)), q)
        return [s.agarre] + s.H, W
    def pesos(s, X_): return s.reparte(s.busca(X_))
    def huesos(s, m, marcos):
        s.marcos = marcos
        for f in s.filas[1:]:
            for c in s.cols: m.pieza(f'{s.n}{f}_{c}', marcos[f, c][0], s.agarre)
class Aro(Pano):
    """Una tela en anillo (una manga): la última columna va cosida con la primera."""
    def __init__(s, plano, **k):
        super().__init__(plano, **k); P = np.asarray(plano, float); F, C_ = P.shape[:2]; pa = []; doblez, sesgo = k.get('doblez', .10), k.get('sesgo', .45)
        for f in range(F):
            for df, dc, kk in ((0, 1, 1.0), (1, 1, sesgo), (0, 2, -doblez)):
                for c in range(C_):
                    if c + dc >= C_ and f + df < F and not (f == 0 and df == 0): pa.append((s.k(f, c), s.k(f + df, (c + dc) % C_), float(np.linalg.norm(P[f + df, (c + dc) % C_] - P[f, c])), kk))
            if f + 1 < F: pa.append((s.k(f, 0), s.k(f + 1, C_ - 1), float(np.linalg.norm(P[f + 1, C_ - 1] - P[f, 0])), sesgo))
        s.ci = np.concatenate([s.ci, np.array([q[:2] for q in pa], np.int32)]).copy(); s.cl = np.concatenate([s.cl, np.array([q[2] for q in pa], np.float32)]); s.ck = np.concatenate([s.ck, np.array([q[3] for q in pa], np.float32)]); t = []
        for f in range(F - 1): a, b, d, e = s.k(f, C_ - 1), s.k(f, 0), s.k(f + 1, C_ - 1), s.k(f + 1, 0); t += [(a, d, b), (b, d, e)]
        s.tr = np.concatenate([s.tr, np.array(t, np.int32)]).copy()
    def marcos(s, filas, cols, X_=None):
        X_ = s.malla() if X_ is None else X_; C_ = s.C; r = {}
        for f in filas:
            for c in cols: dv = uni(X_[max(0, f - 1), c] - X_[min(s.F - 1, f + 1), c]); du = X_[f, (c + 1) % C_] - X_[f, (c - 1) % C_]; du = uni(du - dv*np.dot(du, dv)); r[f, c] = (X_[f, c], np.stack([du, dv, cruz(du, dv)], 1))
        return r
def catmull(Q, y, x, x0=0, x1=None):
    """La tela gruesa leída en un punto cualquiera, suave. x0, x1: entre qué columnas."""
    F = Q.shape[0]; x1 = Q.shape[1] - 1 if x1 is None else x1; y, x = min(F - 1.001, max(0, y)), min(x1 - .001, max(x0, x)); i, j = int(y), int(x); a, b = y - i, x - j; g = lambda q, lo, hi: min(hi, max(lo, q))
    cr = lambda A, t: A[0]*(-.5*t + t*t - .5*t**3) + A[1]*(1 - 2.5*t*t + 1.5*t**3) + A[2]*(.5*t + 2*t*t - 1.5*t**3) + A[3]*(-.5*t*t + .5*t**3); return cr([cr([Q[g(i + di, 0, F - 1), g(j + dj, x0, x1)] for dj in (-1, 0, 1, 2)], b) for di in (-1, 0, 1, 2)], a)

# ------------------------------------------------------------------------------ las cosas con que choca cada tela
class Vista:
    """Lo que las funciones del diseño piden de una postura, sacado del esqueleto en movimiento."""
    def __init__(s, P, W, pos, cola=None): s.P, s.W, s.pos, s.cola = P, W, pos, cola
    def mundo(s, n, x): return s.pos[n] + s.W[n] @ (np.asarray(x, float) - s.P[n])
    def giro(s, n, d): return s.W[n] @ np.asarray(d, float)
def cola_de(pos): return [pos[f'Cola{i}'] for i in range(0, C.N_COLA, 2)] if 'Cola0' in pos else None
def choques_falda(E, x=.012):
    L = R2.choques(E, x=x); return L
def choques_capa(E, brazos=.155):
    L = R2.choques(E, True, .100); ant = .125
    for l in 'DI': L += [capsula(E.pos['Antebrazo' + l], E.pos['Mano' + l], brazos, ant), capsula(E.pos['Mano' + l], E.mundo('Mano' + l, E.P['Dedos' + l]), .105, .090)]
    return L
def choques_manga(E, l, palo=None):
    b = lambda pz, q, r: elipsoide(E.mundo(pz, q), E.W[pz], r); el = not S['ella']; k = 1.0 if el else .88; L = [b('Torso', V(0, 1.170, .000), (.285*k, .25, .235*k)), b('Cadera', V(0, .800, -.010), (.300*k, .20, .280*k)), b('Cadera', V(0, .560, .000), (.330*k, .30, .320*k)), capsula(E.pos['Antebrazo' + l], E.pos['Mano' + l], .112*k, .088*k), capsula(E.pos['Mano' + l], E.mundo('Mano' + l, E.P['Dedos' + l]), .080, .075), capsula(E.pos['Brazo' + l], E.pos['Antebrazo' + l], .120*k, .112*k)]
    L.append(capsula(*palo, .050, .050) if palo is not None else capsula(E.pos['Antebrazo' + l], E.pos['Mano' + l], .05, .05)); return L

# ------------------------------------------------------------------------------ la falda: un solo campo para todas sus capas
FF, CF = 9, 17; FHF, CHF = (0, 2, 5, 8), (0, 2, 4, 6, 8, 10, 12, 14, 16); FALDA = {}
def _molde_falda(E):
    k, vuelo, L = .028, (1.18 if not S['ella'] else 1.38), .700; gs = np.linspace(202, 518, CF); q = [R2.cintura(E, g, .905, k) for g in gs]; A = np.array([z[0] for z in q]); D = np.array([z[1] for z in q]); d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(A, axis=0), axis=1))]); d -= d[-1]/2
    pl = [[(d[c]*(1 + (vuelo - 1)*f/(FF - 1)), -L*f/(FF - 1)) for c in range(CF)] for f in range(FF)]; X0 = np.array([[A[c] + D[c]*(.02*min(f, 1) + .42*L*(f/(FF - 1))**1.2) - Y*L*.985*f/(FF - 1) for c in range(CF)] for f in range(FF)]); return pl, A, X0
def nueva_falda(): return Pano(FALDA['plano'], gravedad=15.0, aire=2.4, doblez=.12, roce=.22, freno=1.2, piso=.045)
def campo_falda(m, E):
    pl, A, X0 = _molde_falda(E); FALDA.update(plano=pl, agarre=A); p = nueva_falda(); p.poner(X0); ch = choques_falda(E)
    for i in range(300): p.paso(A, ch, 1/60)
    FALDA['X0'] = FALDA['plano'] = p.malla().copy(); c = FALDA['campo'] = Campo('Falda', p.malla(), FHF, CHF, 'Cadera'); c.huesos(m, p.marcos(FHF, CHF))
def de_falda(m, n):
    c = FALDA['campo']
    def f(P):
        B, W = c.pesos(P); k = sm((P[:, 1] - .860)/.050)[:, None]; W = W*(1 - k); W[:, 0] += k[:, 0]; return B, W
    blanda(m, n, f)

# ------------------------------------------------------------------------------ la capa
FC, CC, TAJO = 14, 14, 7; FHC, CHC = (0, 3, 6, 9, 13), (0, 2, 4, 6, 7, 9, 11, 13); CAPA = {}
def _u_capa(): a = .4857; return np.concatenate([np.linspace(0, a, TAJO), np.linspace(1 - a, 1, TAJO)])
def _cuelga_capa(E, pl, ag, X0, ch, viento, segundos=2.2, corte=None, **k):
    """En vez de simular la malla fina del diseño, simula una gruesa (la misma que después se mueve) y dibuja la fina encima."""
    pl, ag, X0 = np.asarray(pl, float), np.asarray(ag, float), np.asarray(X0, float); F, C_ = X0.shape[:2]; u = _u_capa()*(C_ - 1); v = np.linspace(0, F - 1, FC); md = C_//2; lado = lambda i: (0, md - 1) if i < TAJO else (md, C_ - 1); lee = lambda Q: np.array([[catmull(Q, y, x, *lado(i)) for i, x in enumerate(u)] for y in v]); p2 = lee(pl); x2 = lee(X0); a2 = lee(ag[None].repeat(3, 0))[0]; CAPA.update(plano=p2, agarre=a2)
    p = nueva_capa(); p.poner(x2)
    for i in range(360): p.paso(a2, ch, 1/60, viento)
    Q = p.malla(); CAPA['X0'] = Q.copy(); CAPA['plano'] = Q[:1] + (Q - Q[:1])*(1.10 if not S['ella'] else 1.03); CAPA['marcos'] = p.marcos(FHC, CHC); U = np.linspace(0, 1, C_); a = .4857; fino = np.array([[catmull(Q, y/(F - 1)*(FC - 1), (U[c]/a*(TAJO - 1)) if c < md else TAJO + (U[c] - (1 - a))/a*(TAJO - 1), *((0, TAJO - 1) if c < md else (TAJO, CC - 1))) for c in range(C_)] for y in range(F)]); return fino
def nueva_capa(): return Pano(CAPA['plano'], gravedad=14.0, aire=3.0, doblez=.14, roce=.18, freno=1.2, piso=.060, corte=(TAJO, 5))
def capa(m, E):
    v = R2.cuelga; R2.cuelga = _cuelga_capa
    try: R2.capa(m, E, 1.200 if not S['ella'] else 1.180)
    finally: R2.cuelga = v
    c = CAPA['campo'] = Campo('Manto', CAPA['X0'], FHC, CHC, 'Torso', tajo=TAJO); c.huesos(m, CAPA['marcos']); hp = pesos_pelerina
    def f(P):
        B, W = c.pesos(P); B2, W2 = hp(P); return B + B2[1:], np.concatenate([W[:, :1]*W2[:, :1], W[:, 1:], W[:, :1]*W2[:, 1:]], 1)
    blanda(m, 'Capa', lambda P: C.cuatro(*f(P)))
    CAPA['agarre_w'] = hp(CAPA['agarre'])[1]

# ------------------------------------------------------------------------------ la pelerina, los astros y el cuello
def pesos_pelerina(P):
    """El borde de afuera sigue a la hombrera, que acompaña a medias al brazo; el resto, al torso."""
    P = np.asarray(P, float); k = 1.0 if not S['ella'] else .88; w = .92*sm((np.abs(P[:, 0]) - .130*k)/(.230*k))*sm((P[:, 1] - 1.02)/.12); d = P[:, 0] > 0; return ['Torso', 'HombreraD', 'HombreraI'], np.stack([1 - w, w*d, w*~d], 1)
def armadura(m, E):
    ella = S['ella']; [m.pieza('Hombrera' + l, V(sg*.185, 1.345, -.005), 'Torso') for l, sg in (('D', 1), ('I', -1))]
    (R2.corse if ella else R2.tunica)(m, E); m.piezas['Tunica']['padre'] = NOMBRE; C.de_piel(m, 'Tunica')
    R2.placas_hombro(m, E, R2.filas_ella() if ella else R2.filas_el()); blanda(m, 'Pelerina', pesos_pelerina); (R2.lotos_hombro if ella else R2.astros)(m, E); [cuelga_de(m, 'Astro' + l, 'Hombrera' + l) for l in 'DI']
    for l, sg in (('D', 1), ('I', -1)): R2.mangas(m, E, sg); m.piezas['Venda' + l]['padre'] = NOMBRE; C.de_piel(m, 'Venda' + l); manga(m, E, l, sg)
    capa(m, E)
    if ella: R2.cuello_ella(m, E); blanda(m, 'Gargantilla', lambda P: C.cuatro(*R.pesos_caida(P))); R2.cinta_cielo(m, E); cintas(m)

# ------------------------------------------------------------------------------ las mangas
FM, CM, I0_ = 7, 12, 12; FHM, CHM = (0, 3, 6), (0, 2, 4, 6, 8, 10); MANGA = {}
def manga(m, E, l, sg):
    P, _ = MALLAS['Manga' + l]; NN = P.shape[1]; lee = lambda i, x: P[i, int(x) % NN]*(1 - x % 1) + P[i, (int(x) + 1) % NN]*(x % 1); Q = np.array([[lee(I0_ + 2*f, c*NN/CM) for c in range(CM)] for f in range(FM)])
    A, W = m.piezas['Antebrazo' + l]['pivote'], m.piezas['Mano' + l]['pivote']; d = uni(W - A); ce = Q[0].mean(0); q0 = A + d*((ce - A) @ d); g = dict(plano=Q, agarre=Q[0].copy(), X0=Q, eje=q0, s=float((ce - A) @ d), c0=ce, radio=float(np.linalg.norm(Q[0] - ce, axis=1).mean())); MANGA[l] = g
    m.pieza('AroManga' + l, ce, 'MedioCodo' + l); p = nueva_manga(l); p.poner(Q); c = g['campo'] = Campo('Boca' + l, Q, FHM, CHM, 'AroManga' + l, anillo=True); c.huesos(m, p.marcos(FHM, CHM)); ar = cKDTree(np.concatenate([P[i] for i in range(len(P))])); fila = np.repeat(np.arange(len(P)), NN)
    def f(X_):
        i = fila[ar.query(X_)[1]]; k = sm((i - I0_ + 6)/6.0)[:, None]; B, W = C.pesos_cuerpo(X_); B2, W2 = c.pesos(X_); return C.cuatro(B + B2, np.concatenate([W*(1 - k), W2*k], 1))
    blanda(m, 'Manga' + l, f)
def nueva_manga(l): return Aro(MANGA[l]['plano'], gravedad=15.0, aire=2.6, doblez=.10, roce=.20, freno=1.4, piso=.05)

# ------------------------------------------------------------------------------ cadenas: la punta de la capucha, el velo y las cintas
CADENAS = {}
def cadena(m, nombre, puntos, madre, n):
    """Huesos a lo largo de una línea; devuelve pesos(u) con u de 0 a 1."""
    L = [0.0]
    for a, b in zip(puntos[:-1], puntos[1:]): L.append(L[-1] + float(np.linalg.norm(b - a)))
    en = lambda s: np.array([np.interp(s*L[-1], L, [p[k] for p in puntos]) for k in range(3)]); H = []; pa = madre
    for i in range(n): pa = m.pieza(f'{nombre}{i}', en(i/n), pa); H.append(pa)
    CADENAS[nombre] = dict(h=H, punta=en(1.0), madre=madre, largo=L[-1])
    def w(u):
        x = np.clip(u, 0, 1)*n; W = np.zeros((len(x), n + 1)); i = np.clip(np.floor(x).astype(int), 0, n - 1); t = x - i; q = np.arange(len(x)); a = np.where(t < .5, .5*sm(1 - t/.5), 0.0); b = np.where((t >= .5) & (i < n - 1), .5*sm((t - .5)/.5), 0.0); W[q, i + 1] = 1 - a - b; W[q, i] += a; W[q, np.minimum(n, i + 2)] += b; return [madre] + H, W
    return w
def casco(m, E):
    ella = S['ella']; (R2.loto_capucha if ella else R2.capucha)(m)
    if not ella:
        HC = S['HC']; Cu = [(0, V(0, .185, -.135)), (.16, V(0, .335, -.235)), (.34, V(.012, .480, -.340)), (.50, V(.040, .575, -.455)), (.64, V(.085, .590, -.585)), (.76, V(.130, .520, -.690)), (.88, V(.160, .390, -.745)), (1, V(.172, .250, -.750))]; cs = np.array([HC + curva(Cu, i/80) for i in range(81)]); rr = np.interp(np.linspace(0, 1, 81), (0, .10, .22, .40, .55, .70, .85, 1), (.300, .262, .216, .158, .118, .082, .050, .018)); p = cs[-1]; s0 = .24; i0 = int(s0*80)
        w = cadena(m, 'Punta', list(cs[i0:]), 'Cabeza', 5); separa(m, 'Capucha', 'Farol', p + V(0, -.010, 0), 'Punta4', lambda c: np.hypot(c[0] - p[0], c[2] - p[2]) < .075 and c[1] < p[1] - .004); ar = cKDTree(cs)
        def f(X_):
            d, i = ar.query(X_); u = (i/80 - s0)/(1 - s0); B, W = w(np.maximum(0, u)); no = (u <= 0) | (d > rr[i]*1.15 + .10) | (X_[:, 1] < HC[1] + .20) & (X_[:, 2] > HC[2] - .55); W[no] = 0; W[no, 0] = 1; return B, W
        blanda(m, 'Capucha', f); m.piezas['Capucha']['pivote'] = np.zeros(3)
        if 'en_hombros' not in S: hombros_sueltos(m, E)
        for n in nuevas(m, R2.cogotera, m, E):
            if n == 'Cogotera': blanda(m, n, lambda P: C.cuatro(*R.pesos_caida(P)))
            else: cuelga_de(m, n, 'Torso')
    else:
        for n in nuevas(m, R2.hojas_velo, m, E):
            P, _ = MALLAS[n]; w = cadena(m, n + '_', list(P.mean(1)), 'Cabeza', 4); ar = cKDTree(P.reshape(-1, 3)); K = P.shape[1]; F_ = P.shape[0]; blanda(m, n, lambda X_, w=w, ar=ar, K=K, F_=F_: (lambda q: w(q/(F_ - 1)))((ar.query(X_)[1]//K).astype(float)))
def cintas(m):
    for l in 'DI': P, _ = MALLAS['Cinta' + l]; w = cadena(m, f'Lazo{l}', list(P.mean(1)[::4]), 'Hombrera' + l, 7); ar = cKDTree(P.reshape(-1, 3)); K, F_ = P.shape[1], P.shape[0]; blanda(m, 'Cinta' + l, lambda X_, w=w, ar=ar, K=K, F_=F_: w((ar.query(X_)[1]//K)/(F_ - 1)))
def hombros_sueltos(m, E):
    """La forma de los hombros, sin dibujarla: la usan la capucha y la capa aunque se armen antes que la pelerina."""
    q = Modelo('x', 5); q.mats = m.mats; q.pieza(NOMBRE, (0, 0, 0)); R2.placas_hombro(q, E, ())

# ------------------------------------------------------------------------------ falda, cinto y lo que cuelga
def pantalones(m, E):
    R2._cin.clear(); campo_falda(m, E)
    for n in nuevas(m, R2.faldas, m, E): de_falda(m, n)
    R2.cinto(m, E); cuelga_de(m, 'Cinto', 'Cadera'); R2.colgantes(m, E); s0 = -1 if not S['ella'] else 1; an = lambda c: math.degrees(math.atan2(c[0]*s0, c[2]))
    for i, (g, lo, hi) in enumerate(((36, -99, 44), (52, 44, 60), (68, 60, 999))): p, n = R2.cintura(E, s0*g, .885, .100); separa(m, 'Frascos', f'Frasco{i}', p + Y*.02, 'Cadera', lambda c, lo=lo, hi=hi: lo <= an(c) < hi)
    m.piezas.pop('Frascos'); m.orden.remove('Frascos')
    if not S['ella']:
        for n, g, y, k in (('Grimorio', 62, .885, .110), ('Estuche', 98, .900, .110)): cuelga_de(m, n, 'Cadera', R2.cintura(E, g, y, k)[0] + Y*.02)
def zapatos(m, E):
    for l, sg in (('D', 1), ('I', -1)): R2.sandalia(m, sg); R2.canillera(m, E, sg); cuelga_de(m, 'Canillera' + l, 'Canilla' + l)

# ------------------------------------------------------------------------------ el bastón
def _ejes_arma():
    """Dónde lo agarra la mano derecha en reposo, hacia dónde apunta (el pulgar) y hacia dónde mira el ojo."""
    d, n, s = EJES_MANO['I']; W = S['MUNECA']*V(-1, 1, 1); a = uni(s); f = uni(d - a*np.dot(d, a)); return W + d*.092 + n*.066, a, f, cruz(a, f)
ABAJO = 1.05
def _parte(f, cambios):
    """El bastón del diseño, con cada cosa que se mueve en su propia pieza."""
    src = inspect.getsource(f)
    for a, b in cambios: assert src.count(a) == 1, (f.__name__, a, src.count(a)); src = src.replace(a, b)
    d = {}; exec(compile(src, f.__name__, 'exec'), R2.__dict__, d); return d[f.__name__]
def baston(m):
    G_, a, f, _ = _ejes_arma(); m.pieza('Baston', G_, 'ManoI'); ella = S['ella']; no = "m.pieza('Baston', (0, 0, 0)); "
    if not ella:
        for i in range(3): m.pieza(f'Aro{i}', (0, 0, 0), 'Baston')
        for n in ('Cubo', 'Llama', 'Chispas', 'FarolB', 'Papeles'): m.pieza(n, (0, 0, 0), 'Baston')
        fn = _parte(R2.baston, ((no, "m.en('Baston'); "), ("        x_, y_ = marco(eje,", "        m.en(f'Aro{i}'); x_, y_ = marco(eje,"), ("    cubo(m, c, .108, 20, a); llama", "    m.en('Cubo'); cubo(m, c, .108, 20, a); m.en('Llama'); llama"), ("    for i in range(12): o = s*az.uniform(-1, 1)", "    m.en('Chispas')\n    for i in range(12): o = s*az.uniform(-1, 1)"), ("        p = q(ba - .02, sg*.080);", "        m.en('Baston'); p = q(ba - .02, sg*.080);"), ("        if sg*(s @ X) < 0: farol(m, b, .125)", "        S['cuelga%d' % sg] = b; m.en('FarolB' if sg < 0 else 'Papeles')\n        if sg < 0: farol(m, b, .125)")))
        c = fn(m, G_, a, f); [m.piezas[n].update(pivote=np.asarray(c, float).copy()) for n in ('Aro0', 'Aro1', 'Aro2', 'Cubo', 'Llama', 'Chispas')]; m.piezas['FarolB']['pivote'] = S['cuelga-1'].copy(); m.piezas['Papeles']['pivote'] = S['cuelga1'].copy()
    else:
        for n in ('Cubo', 'Llama', 'Chispas', 'Campana0', 'Campana1', 'Campana2', 'Campana3'): m.pieza(n, (0, 0, 0), 'Baston')
        fn = _parte(R2.baston_ella, ((no, "m.en('Baston'); "), ("    [m.gema(q(c0 - .020, 0, e*.064), f*e, .024, .016, V(1, 1, 1), 'Gema', n=6) for e in (1, -1)]; cubo(m, c, .082, 20, a)", "    [m.gema(q(c0 - .020, 0, e*.064), f*e, .024, .016, V(1, 1, 1), 'Gema', n=6) for e in (1, -1)]; m.en('Cubo'); cubo(m, c, .082, 20, a); m.en('Baston')"), ("        p = P[i] + uni(P[i] - Lc)*.058;", "        p = P[i] + uni(P[i] - Lc)*.058; k_ = S['camp'] = (S.get('camp', -1) + 1) % 4; m.en(f'Campana{k_}'); m.piezas[f'Campana{k_}']['pivote'] = p.copy();"), ("    for i in range(10): t = 2*math.pi*i/10 + .2;", "    m.en('Llama')\n    for i in range(10): t = 2*math.pi*i/10 + .2;"), ("    for i in range(10): o = s*az.uniform(-1, 1)", "    m.en('Chispas')\n    for i in range(10): o = s*az.uniform(-1, 1)")))
        c = fn(m, G_, a, f); [m.piezas[n].update(pivote=np.asarray(c, float).copy()) for n in ('Cubo', 'Llama', 'Chispas')]
    S['foco_h'] = float((np.asarray(c) - G_) @ a); m.piezas['Llama']['pivote'] = np.asarray(c, float) - a*.04

# ------------------------------------------------------------------------------ adornos de épico y legendario
def cristal(m, p, d, L, w, mat='Gema'): d = uni(d); s, u = marco(d); m.loft([np.array([p + d*L*t + (s*math.cos(a) + u*math.sin(a))*w*f for a in (2*math.pi*(k + .5)/6 for k in range(6))]) for t, f in ((0, .62), (.34, 1.0), (.72, .62), (1, .02))], W1, mat, jit=0, jit_p=0)
def epico(m, E):
    ella = S['ella']
    def hombros():
        for l, sg in (('D', 1), ('I', -1)):
            m.en('Astro' + l)
            for i in range(5): a = (90 if sg > 0 else 270) + (i - 2)*21; p, n = S['en_hombros'](a, .985); o = V(math.sin(math.radians(a)), 0, math.cos(math.radians(a))); cristal(m, p + n*.020, uni(o*.85 + Y*(.42 + .20*(i % 2))), .135 + .050*(i % 2), .026)
    def corona():
        m.en('Capucha')
        if not ella:
            for i, (l, k) in enumerate(((-34, .8), (-18, 1), (0, 1.25), (18, 1), (34, .8))): p = R.casco(l, 92, .060); n = uni(p - S['O_casco']); cristal(m, p, uni(n + Z*.35), .110*k, .021*k)
        else:
            for l, a, k in ((-46, 66, .8), (-24, 76, 1), (24, 76, 1), (46, 66, .8)): p = R.casco(l, a, .070); n = uni(p - S['O_casco']); cristal(m, p, uni(n + Y*.5 + Z*.3), .120*k, .020*k)
    def punta():
        c = m.piezas['Cubo']['pivote']; G_, a, f, n = _ejes_arma(); m.pieza('Orbita', c.copy(), 'Baston')
        for i in range(3): t = 2*math.pi*i/3; o = f*math.cos(t) + n*math.sin(t); r = .395 if not ella else .345; cristal(m, c + o*r - a*.075, a, .150, .028)
    viste(m, 'armadura_epico', hombros); viste(m, 'casco_epico', corona); viste(m, 'arma_epico', punta)
def legendario(m, E):
    """Un sello de luz que gira a su espalda, una aureola con las tres magias sobre la cabeza y alitas de luz en los tobillos."""
    import esfinge_magia as M; ella = S['ella']; mt = 'Escrito' if not ella else 'Sello'
    def sello():
        c = V(0, 1.300, -.620); m.pieza('Sello', c, 'Torso'); M.circulo(m, c, -Z, .520, mt, giro=.2, arriba=Y); m.pieza('SelloB', c + V(0, 0, .030), 'Torso'); M.circulo(m, c + V(0, 0, .030), -Z, .330, 'Gema', giro=.7, arriba=Y, signos=False)
        for i in range(6): t = 2*math.pi*i/6; o = X*math.cos(t) + Y*math.sin(t); m.en('Sello'); cristal(m, c + o*.545, o, .110, .024, 'Gema' if i % 2 else mt)
    def aureola():
        c = S['HC'] + V(0, .400 if not ella else .470, -.060); m.pieza('Aureola', c, 'Cabeza'); r = .300; aro(m, c, uni(V(0, 1, -.18)), r, .0125, W1, 'Aureola', n=40); s, u = marco(uni(V(0, 1, -.18)), Z)
        for i in range(9): t = 2*math.pi*(i + .25)/9; o = s*math.cos(t) + u*math.sin(t); cristal(m, c + o*(r + .012), uni(o + Y*.35), .092 if i % 3 == 0 else .060, .017 if i % 3 == 0 else .011, ('Fuego', 'HieloLuz', 'Rayo')[(i//3) % 3] if i % 3 == 0 else 'Aureola')
    def tobillos():
        for l, sg in (('D', 1), ('I', -1)):
            m.en('Canillera' + l); b = S['TOBILLO']*V(sg, 1, 1) + V(sg*.085, .035, -.030)
            for i in range(4): d = uni(V(sg*(.55 - .10*i), .35 + .26*i, -.80 + .05*i)); m.mechon(b + V(0, .012*i, 0), d, .200 + .030*i, .030, .008, W1, W1, arriba=V(sg, 0, .3), dobla=V(0, .25, 0), quilla=.6, mat='Aureola', perfil=((0, .5), (.35, 1), (.75, .7), (1, 0)), jit=0, jit_p=0)
    viste(m, 'armadura_legendario', sello); viste(m, 'casco_legendario', aureola); viste(m, 'zapatos_legendario', tobillos)

# ------------------------------------------------------------------------------ lo que flota: las emociones y las gracias
def _emociones(m):
    """Corazones, notas, gotas, nubecita, zetas… son los mismos de los Maine Coon, para que en el juego se lean igual en todos."""
    import maine_coon_vivo as MV
    n0, ov = MV.MC.NOMBRE, MV.MC.ovillo_suelto; MV.MC.NOMBRE = NOMBRE
    def nada(m_, *a): m_.pieza('OvilloG', (0, 0, 0), NOMBRE, .002); m_.cara([(0, 0, 0), (.001, 0, 0), (0, .001, 0)], (0, 0, 1), (1, 1, 1), 'Pelo')
    MV.MC.ovillo_suelto = nada
    try: MV.efectos(m)
    finally: MV.MC.NOMBRE, MV.MC.ovillo_suelto = n0, ov
    for n in ['OvilloG'] + [f'Hebra{i}' for i in range(10)]: m.piezas.pop(n); m.orden.remove(n)
def efectos(m):
    _emociones(m); e = lambda n: m.pieza(n, (0, 0, 0), NOMBRE, .002); ella = S['ella']; hoja = 'Papel'; az = random.Random(8)
    # el libro de luz: se lo hace él mismo para estudiar, tenga o no el grimorio puesto
    e('Libro'); m.caja(V(0, 0, 0), X, Y, Z, (.012, .125, .010), W1, 'Sello', b=.2, jit=0)
    for l, sg in (('D', 1), ('I', -1)):
        m.pieza('Tapa' + l, (0, 0, 0), 'Libro', .002); q = lambda x, y, z: V(sg*x, y, z); m.loft([np.array([q(.004, -.130, -.012), q(.215, -.130, -.012), q(.215, .130, -.012), q(.004, .130, -.012)]), np.array([q(.004, -.130, -.002), q(.215, -.130, -.002), q(.215, .130, -.002), q(.004, .130, -.002)])], W1, 'Sello', jit=0, jit_p=0)
        m.loft([np.array([q(x, -.118, z), q(x, .118, z), q(x, .118, z + .012), q(x, -.118, z + .012)]) for x, z in ((.004, .000), (.050, .014), (.110, .016), (.200, .002))], W1, hoja, jit=0, jit_p=0)
        for i in range(6): y = .085 - .034*i; m.caja(q(.030 + .075, y, .0295), X, Y, Z, (.062*(1 - .30*(i % 3 == 2)), .0060, .0030), W1, 'Letra', b=.1, jit=0)
    m.pieza('Pagina', (0, 0, 0), 'Libro', .002); m.loft([np.array([V(x, -.116, z), V(x, .116, z), V(x, .116, z + .005), V(x, -.116, z + .005)]) for x, z in ((.004, .012), (.060, .030), (.130, .036), (.195, .030))], W1, hoja, jit=0, jit_p=0)
    for i in range(4): e(f'Runa{i}'); M_runa(m, i)
    e('Chispita'); m.gema(V(0, 0, 0), Y, .040, .052, W1, 'Sol', n=6)                                                     # la chispa con la que juega
    for i in range(6): t = 2*math.pi*i/6; m.mechon(V(math.cos(t), 0, math.sin(t))*.026, V(math.cos(t), .15, math.sin(t)), .070 if i % 2 else .100, .013, .010, W1, W1, mat='Rayo', perfil=((0, .8), (.4, .7), (1, 0)), jit=0, jit_p=0)
    for i in range(6): e(f'Mota{i}'); m.gema(V(0, 0, 0), Y, .016, .024, W1, ('Chispa', 'Sol', 'Rayo')[i % 3], n=4)
    # el loto de luz de ella, que se abre pétalo por pétalo
    if ella:
        for j, (n_, L, w, mt) in enumerate(((7, .190, .050, 'Loto'), (6, .150, .042, 'LotoLuz'))):
            for i in range(n_): n = f'Flor{j}_{i}'; e(n); m.mechon(V(0, 0, 0), Z, L, w, .012, W1, W1, arriba=Y, dobla=V(0, .28, 0), quilla=.5, mat=mt, perfil=((0, .35), (.35, .95), (.62, 1), (.86, .5), (1, 0)), jit=0, jit_p=0)
        e('FlorC'); m.gema(V(0, 0, 0), Y, .040, .050, W1, 'Sol', n=8)
    for l in 'FHR': m.pieza('Brillo' + l, (0, 0, 0), NOMBRE, .002)                                                        # huesos sin malla: su escala dice cuánto arde la tinta de la piel
    # el sello en el suelo de cada hechizo y el que sale de la palma, uno por magia
    import esfinge_magia as M
    for q, mt in (('Fuego', 'Chispa'), ('Hielo', 'Hielo'), ('Rayo', 'Rayo')): e('Piso' + q); M.circulo(m, V(0, 0, 0), Y, 1.0, mt, giro=.2, arriba=Z); e('Palma' + q); M.circulo(m, V(0, 0, 0), Z, .30, mt, giro=.3, arriba=Y); e('PalmaB' + q); M.circulo(m, V(0, 0, 0), Z, .19, {'Fuego': 'Sol', 'Hielo': 'HieloLuz', 'Rayo': 'RayoLuz'}[q], giro=-.4, arriba=Y, signos=False)
def M_runa(m, i):
    P = ([(0, .06), (.045, 0), (0, -.06), (-.045, 0), (0, .06)], [(-.04, -.055), (-.04, .055), (.04, .02), (-.04, -.01)], [(-.045, .05), (.045, .05), (-.045, -.05), (.045, -.05)], [(0, .06), (0, -.06), (.045, -.02), (0, .02), (-.045, -.02), (0, -.06)])[i]
    for a, b in zip(P[:-1], P[1:]): m.tubo([V(*a, 0), V(*b, 0)], [.0085, .0085], W1, 'Letra', n=5, jit=0)
EFECTOS = ('Corazon', 'Destello', 'Nota', 'Vena', 'Gota', 'Admira', 'Zeta', 'Estrella', 'Nube', 'Lluvia', 'Polvo', 'Libro', 'Tapa', 'Pagina', 'Runa', 'Chispita', 'Mota', 'Flor', 'Piso', 'Palma')
def efectos_de(m): return [n for n in m.orden if n.startswith(EFECTOS)]

# ------------------------------------------------------------------------------ armar todo
def materiales(m):
    G.materiales(m); m.material('Piel', (.54, .54, .54), rug=.55); m.material('Tinta', (.54, .54, .54), rug=.5); m.material('Petalo', (.56, .56, .56), emis=(.165, .070, .130), fuerza=1.0, rug=.7); R.materiales(m); import esfinge_magia as M; M.materiales(m)
    m.material('Amor', (.12, .02, .03), emis=(1.0, .16, .20), fuerza=1.0, rug=.6); m.material('Rabia', (.12, .02, .01), emis=(1.0, .07, .03), fuerza=1.1, rug=.6); m.material('Agua', (.05, .10, .14), emis=(.24, .62, 1.0), fuerza=1.0, rug=.4); m.material('Sueno', (.03, .06, .14), emis=(.17, .44, 1.0), fuerza=1.0, rug=.6); m.material('OroLuz', (.12, .07, .01), emis=(1.0, .52, .045), fuerza=1.0, rug=.6); m.material('Aureola', (.12, .10, .04), emis=(1.0, .78, .26), fuerza=1.25, rug=.6)
    ella = S['ella']; m.material('Sello', (.06, .04, .10), emis=(.42, .16, 1.0) if not ella else (1.0, .24, .66), fuerza=1.0, rug=.5); m.material('Papel', (.20, .18, .14), emis=(1.0, .86, .58), fuerza=.72, rug=.8); m.material('Letra', (.10, .05, .16), emis=(.30, .10, .78) if not ella else (.80, .10, .46), fuerza=.95, rug=.5); m.material('Loto', (.03, .12, .16), emis=(.12, .78, 1.0), fuerza=1.0, rug=.6); m.material('LotoLuz', (.12, .17, .18), emis=(.62, .97, 1.0), fuerza=1.0, rug=.6)
def armar(m, h=.0125, hc=.0092):
    E = C.Postura0(m); S.pop('en_hombros', None); MALLAS.clear(); CADENAS.clear(); MANGA.clear(); C.cuerpo(m, h, hc); E.cola = [np.asarray(q, float) for q in C.COLA]
    R2.pegada(m, ()); viste(m, 'zapatos', zapatos, m, E); viste(m, 'pantalones', pantalones, m, E); viste(m, 'armadura', armadura, m, E); viste(m, 'casco', casco, m, E); viste(m, 'arma', baston, m); epico(m, E); legendario(m, E); efectos(m)
    for n, q in m.piezas.items():
        if q['padre'] is None and n != NOMBRE: raise SystemExit(f'sin madre: {n}')

def _luces(m): return {n for n, q in m.mats.items() if q['emis'] is not None and n.split('|')[0] not in ('Petalo', 'PielLuz')}
def luz(m, dirs=60, dist=.75, minimo=.42, gama=.85, tinte=(1.0, .90, .94)):
    """La sombra de los rincones, según lo que lleve puesto: el cuerpo sin la ropa, la ropa con el cuerpo debajo y el bastón solo."""
    L = prismas_lib(); g = math.pi*(3 - math.sqrt(5)); D = []; LU = _luces(m)
    for i in range(dirs): y = 1 - 2*(i + .5)/dirs; r = math.sqrt(1 - y*y); D.append((r*math.cos(g*i), y, r*math.sin(g*i)))
    D = np.ascontiguousarray(np.array(D, np.float32)); fx = set(efectos_de(m)); tn = np.asarray(tinte); base = lambda r: r == '' or r.startswith('sin_'); ropa = lambda r: r in RANURAS and r != 'arma'
    for tapan, reciben, mi in ((base, base, minimo + .06), (lambda r: r == '' or ropa(r), ropa, minimo), (lambda r: r == 'arma', lambda r: r == 'arma', minimo + .06), (lambda r: r == '' or ropa(r), lambda r: r.endswith(('_epico', '_legendario')), minimo)):
        T, F = [], []
        for n in m.orden:
            if n in fx or m.piezas[n]['escala'] < .5: continue
            for f in m.piezas[n]['caras']:
                r = ranura_de(f[3])
                if f[3] in LU: continue
                if tapan(r):
                    for a in range(1, len(f[0]) - 1): T.append((f[0][0], f[0][a], f[0][a + 1]))
                if reciben(r): F.append(f)
        if not T or not F: continue
        T = np.ascontiguousarray(np.array(T, np.float32)); L.preparar(T.ctypes.data, len(T)); P = np.ascontiguousarray(np.array([f[0].mean(0) for f in F], np.float32)); N = np.ascontiguousarray(np.array([f[1] for f in F], np.float32)); o = np.zeros(len(F), np.float32); L.ao(len(F), P.ctypes.data, N.ctypes.data, len(D), D.ctypes.data, dist, 0.0, o.ctypes.data); L.soltar()
        for f, a in zip(F, o): k = mi + (1 - mi)*float(a)**gama; f[2] = f[2]*k*(1 - (1 - tn)*(1 - k))
def prismas_lib():
    import prismas; return prismas._lib()

def construir(con_clips=False, escala=ESCALA, solo=None, luz_=60, h=.0125, hc=.0092):
    m = Modelo(NOMBRE, 5); materiales(m); armar(m, h, hc)
    if luz_: luz(m, luz_)
    if con_clips: import esfinge_clips as K; K.animar(m, sys.modules[__name__], escala, solo)
    return achica(m, escala)
def achica(m, escala):
    for q in m.piezas.values():
        q['pivote'] = q['pivote']*escala
        for f in q['caras']: f[0] = f[0]*escala
    m.escala = escala; return m
def se_ven(puesto): return {''} | {'sin_' + r for r in RANURAS if r not in puesto} | set(puesto) | {f'{r}_{q}' for r, q in puesto.items()}
