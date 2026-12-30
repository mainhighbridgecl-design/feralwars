"""La ropa del gato negro monje, él y ella, por ranuras (casco_monje, armadura_monje, pantalones_monje, zapatos_monje, arma_monje). Se arma encima del mismo cuerpo y de los
mismos huesos del ladrón (negro_vivo.py): sus telas cuelgan de los campos que ya existen (Falda, Manto, ColaDB_, ColaIB_, Cresta*), así que cualquier animación del gato le sirve.

Los dos son monjes de la luna: el emblema es el mismo, la media luna de plata con el ojo de gato adentro.
Él, la luna llena: túnica azafrán cruzada, manto granate de parches sobre un solo hombro, collar de cuentas de madera, faja, calabaza, trenza larga de cordón y guanteletes de
acero con cara de gato. Ella, la luna nueva y el loto: chaqueta rosa peonía con solapas de jade, hombros de pétalos, dos moños de seda, cola de dos paños y aros de oro en los brazos.
Lo de siempre sigue: naranjo (él) y rosado (ella), faja café, vendas crema y puños de acero con remaches de oro.
"""
import math, random
from contextlib import contextmanager
import numpy as np
from scipy.spatial import cKDTree
import negro_cuerpo as NB, mau_cuerpo as B, negro_ropa as T
import esfinge as G, esfinge_ropa as R, esfinge2_ropa as R2, esfinge_cuerpo as C, esfinge_vivo as EV
from prismas import *
from placas import superficie, linea, placa
from raton_ladron import bola, aro, disco
from escultura import malla, normales, pano, cordel, banda
X, Y, Z, S = G.X, G.Y, G.Z, G.S
W1, t_, ac, tn, tm, met, cordon, placas = T.W1, T.t_, T.ac, T.tn, T.tm, T.met, T.cordon, T.placas
plata = T.plata; sm = C.sm; rad = math.radians

# ------------------------------------------------------------------------------ los colores
def paleta():
    q = lambda *h: tuple(rgb(x) for x in h)
    if not S['ella']: return dict(M=q('#ffc070', '#f58a24', '#cf5d12', '#96400c', '#5a230a'), T=q('#d8604a', '#a33226', '#74201d', '#471114'), L=q('#a9764c', '#74482c', '#4a2c1c', '#291711'), I=q('#fff2d6', '#e9d5ab', '#c0a578', '#86704f'), G=q('#fff3b8', '#ffcf58', '#d9932c', '#80501a'))
    return dict(M=q('#ffd9e6', '#ff9dc0', '#e8689a', '#b5417a', '#722553'), T=q('#a8f2de', '#49c4aa', '#23877a', '#10504d'), L=q('#b98a72', '#82543f', '#553327', '#301c17'), I=q('#fffaf2', '#f3e6d6', '#cdb9a6', '#8f7d70'), G=q('#fff3b8', '#ffcf58', '#d9932c', '#80501a'))
@contextmanager
def tonos():
    with T.con_tonos(**paleta()): yield
ACERO = [rgb(h) for h in ('#ffffff', '#d3dfee', '#98a9c2', '#5d6b86')]; MAD = [rgb(h) for h in ('#c9803f', '#8f4f24', '#5a2d15', '#341808')]
acero = lambda u, k, c, n: mz(ACERO[2], ACERO[0], ac(.36 + .50*n[1] + .22*n[2]))
def materiales(m):
    ella = S['ella']
    for n, r in (('TelaP', .85), ('TelaS', .85), ('Crema', .9), ('Madera', .5), ('Hojita', .8)): m.material(n, (.56, .56, .56), rug=r)
    m.material('LuzM', (.16, .10, .02), emis=(1.0, .56, .10) if not ella else (.16, .95, .74), fuerza=1.0, rug=.3)
    m.material('LunaM', (.16, .14, .10), emis=(1.0, .80, .38) if not ella else (1.0, .60, .80), fuerza=1.0, rug=.3)
    m.material('Chi', (.05, .12, .16), emis=(.22, .78, 1.0), fuerza=1.1, rug=.3)

# ------------------------------------------------------------------------------ colgarse de los huesos que ya están
def cadena_de(m, nombre):
    """La cadena de huesos del ladrón: (lugares, pesos(u))."""
    k = EV.CADENAS[nombre]; H, n = k['h'], len(k['h']); P = [m.piezas[h]['pivote'].copy() for h in H] + [np.asarray(k['punta'], float).copy()]
    def w(u):
        x = np.clip(u, 0, 1)*n; W = np.zeros((len(x), n + 1)); i = np.clip(np.floor(x).astype(int), 0, n - 1); t = x - i; q = np.arange(len(x)); a = np.where(t < .5, .5*sm(1 - t/.5), 0.0); b = np.where((t >= .5) & (i < n - 1), .5*sm((t - .5)/.5), 0.0); W[q, i + 1] = 1 - a - b; W[q, i] += a; W[q, np.minimum(n, i + 2)] += b; return [k['madre']] + H, W
    return P, w
def por_linea(P, w, K=48):
    """Pesos por cercanía a una línea de puntos."""
    L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(np.array(P), axis=0), axis=1))]); s = np.linspace(0, L[-1], K + 1); Q = np.stack([np.interp(s, L, np.array(P)[:, i]) for i in range(3)], 1); ar = cKDTree(Q); return Q, lambda X_: w(ar.query(X_)[1]/K)
def suaviza(P, n=8):
    cl = [(i/(len(P) - 1), np.asarray(p, float)) for i, p in enumerate(P)]; return [curva(cl, t) for t in np.linspace(0, 1, (len(P) - 1)*n + 1)]
def rigidas(ce, f):
    """Cada cuenta se mueve entera, con el peso de su centro."""
    ce = np.array(ce); H, W = f(ce); ar = cKDTree(ce); return lambda X_: (H, np.asarray(W)[ar.query(X_)[1]])
def cinta(m, pz, P, w, ancho, cols, grosor=.011, punta_=.8, filo=None, nor=None, co=5, onda=.014, mat='TelaS', dorso=None):
    """Una cinta de tela a lo largo de P; cols: (oscuro, claro)."""
    K = len(P) - 1; m.pieza(pz, (0, 0, 0), G.NOMBRE); Q = []
    for j, p in enumerate(P):
        d = uni(P[min(K, j + 1)] - P[max(0, j - 1)]); n = uni(np.asarray(nor, float) if nor is not None else V(0, .15, -1)); n = uni(n - d*np.dot(n, d)); s = np.cross(d, n); a = ancho*float(np.interp(j/K, (0, .12, .7, 1), (.55, .85, 1.0, 1.12))); Q.append([p + s*a*z + n*(onda*math.cos(z*5 + j*.45)) - Y*(.045*(j == K)*(abs(z) if punta_ > 0 else 1 - abs(z))) for z in np.linspace(-1, 1, co)])
    Q = np.array(Q); N = normales(Q, V(0, 1.2, 0)); pano(m, Q, N, grosor, lambda c, n_, u, v: mz(t_('G2'), t_('G1'), .7) if .84 < u < .91 else mz(cols[0], cols[1], ac(.40 + .4*n_[1] + .28*math.cos(v*12 + u*5))), mat, dorso=(lambda c, n_, u, v: cols[0]) if dorso is None else dorso, borde=filo if filo is not None else t_('G1'), jit=.03); EV.blanda(m, pz, w)

# ------------------------------------------------------------------------------ dibujos
def estampa(m, f, c, hacer, k, u_=None):
    """Dibuja algo plano en el punto c = (v, u) de la tela f y después lo dobla con ella."""
    p, n = f(*c, .010); ab = uni(f(c[0], min(.98, c[1] + .12))[0] - f(c[0], max(.02, c[1] - .12))[0]); u = -ab if ab[1] < 0 else ab; n0 = len(m.piezas[m.act]['caras']); hacer(p, n, u); s = uni(np.cross(u, n)); u2 = np.cross(n, s); dv, du = .16, .14
    a, b = f(min(.99, c[0] + dv), c[1])[0], f(max(.01, c[0] - dv), c[1])[0]; an = float(np.linalg.norm(a - b))/(min(.99, c[0] + dv) - max(.01, c[0] - dv)); sg = 1 if (a - b) @ s > 0 else -1; a, b = f(c[0], min(.99, c[1] + du))[0], f(c[0], max(.01, c[1] - du))[0]; al = float(np.linalg.norm(a - b))/(min(.99, c[1] + du) - max(.01, c[1] - du))
    for q in m.piezas[m.act]['caras'][n0:]:
        o = []
        for x in q[0]: e = x - p; pp, nn = f(min(.99, max(.01, c[0] + sg*(e @ s)/an)), min(.99, max(.01, c[1] - (e @ u2)/al)), .010); o.append(pp + nn*max(.002, e @ n))
        q[0] = np.array(o); w = m._normal(q[0]); lw = np.linalg.norm(w); w = w/lw if lw > 1e-12 else q[1]; q[1] = w if w @ q[1] > -.2 else -w
def ficha(m, P, n, h, col, mat='Metal'): P = np.asarray(P, float); m.loft([P - n*.004, P + n*h, P*.86 + P.mean(0)*.14 + n*h*1.35], col, mat, (False, True), jit=.02, jit_p=.01)
def huella(m, c, n, u, k, col, mat='Metal', h=.007):
    """La huella: almohadilla y cuatro dedos."""
    s = np.cross(u, n); q = lambda x, y: c + (s*x + u*y)*k
    ficha(m, [q(x, y) for x, y in ((0, .22), (.24, .08), (.42, -.20), (.34, -.44), (.12, -.40), (0, -.36), (-.12, -.40), (-.34, -.44), (-.42, -.20), (-.24, .08))], n, h, col, mat)
    for x, y, a, b in ((-.46, .18, .13, .19), (-.17, .48, .14, .21), (.17, .48, .14, .21), (.46, .18, .13, .19)): ficha(m, [q(x + a*math.cos(t), y + b*math.sin(t)) for t in np.arange(9)*2*math.pi/9], n, h, col, mat)
def fases(m, c, n, u, k, col, n_=8, mat='Metal', r=.115, luz=None):
    """Un anillo con las fases de la luna, de nueva a llena y de vuelta."""
    s = np.cross(u, n)
    for i in range(n_):
        a = 2*math.pi*i/n_; o = u*math.cos(a) + s*math.sin(a); p = c + o*k; l = abs(((i/n_ + .5) % 1)*2 - 1); l = 1 - l; aro(m, p + n*.004, n, r*k, .016*k, col, mat, n=14, n2=4)        # l: cuánto se ve, 1 arriba
        if l > .05:
            sg = 1 if i <= n_/2 else -1; e = lambda x, y: p + (s*x*sg*-1 + u*y)*r*k*.86 + n*(.010*k + .004); L_ = [(math.sin(rad(t)), math.cos(rad(t))) for t in np.linspace(-90, 90, 9)]
            for (y0, w0), (y1, w1) in zip(L_[:-1], L_[1:]):
                q = [e(-(2*l - 1)*w0, y0), e(w0, y0), e(w1, y1), e(-(2*l - 1)*w1, y1)]; q = [z for a_, z in enumerate(q) if np.linalg.norm(z - q[a_ - 1]) > 1e-5]
                if len(q) < 3: continue
                q = np.array(q); q = q if m._normal(q) @ n > 0 else q[::-1]; m.cara(q, n, (luz if luz is not None else t_('G0')), mat if luz is None else 'LunaM')
def loto(m, c, n, u, k, cols, mat='Metal', h=.008):
    s = np.cross(u, n)
    for r0, L, w, N_, fa, co in ((.10, .92, .24, 8, 0, cols[0]), (.08, .62, .20, 8, .5, cols[1])):
        for i in range(N_): a = 2*math.pi*(i + fa)/N_; d = u*math.cos(a) + s*math.sin(a); p = np.cross(n, d); ficha(m, [c + (d*(r0 + L*y) + p*w*x)*k for y, x in ((0, .35), (.45, 1), (.78, .62), (1, 0), (.78, -.62), (.45, -1), (0, -.35))], n, h*(1.0 if L > .8 else 1.8), co, mat)
    ficha(m, [c + (u*math.cos(t) + s*math.sin(t))*.17*k for t in np.arange(10)*2*math.pi/10], n, h*2.6, t_('G0'), mat)

# ------------------------------------------------------------------------------ ARMADURA
def torso(m, E):
    """La túnica: cuerpo cruzado, izquierda sobre derecha, con las solapas anchas."""
    ella = S['ella']; m.pieza('Tunica', (0, 0, 0), G.NOMBRE); N = 72; ys = np.linspace(.862, 1.425 if not ella else 1.410, 18); M0, M1, M2, M3, M4 = (t_(f'M{i}') for i in range(5)); plie = lambda a, y: .0055*math.cos(rad(a*11 + y*90))*float(np.interp(y, (.86, .98, 1.12), (1, .9, 0)))
    of = lambda a, y: .042 + plie(a, y); P = np.array([R2.anillo_t(E, y, N, lambda a, y=y: of(a, y)) for y in ys]); ce = V(0, 1.1, 0)
    malla(m, P, lambda c, n, u, v: mz(M3, M1, ac(.40 + .40*n[1] + .22*n[2] + .10*math.cos(v*2*math.pi*11 + u*6))), 'TelaP', cv=True, ref=lambda q: (q - ce)*V(1, .1, 1), jit=.035)
    en = lambda y, g, k: R2.anillo_t(E, y, 1, lambda z: k, g, g + 1)[0]
    def solapa(L, k, w, c0, c1, mat):
        Q = linea(L, n=6); P_ = [en(y, g, k + (.020 if y > 1.36 else 0)) for y, g in Q]; nn = [uni((p - V(0, p[1], 0)) + Y*(.25 if p[1] > 1.36 else 0)) for p in P_]; banda(m, P_, nn, w, .012, lambda u, q, c, n: mz(c0, c1, ac(.42 + .4*n[1] + .25*n[2])), mat, jit=.03)
        for e in (1, -1): cordon(m, [p + uni(np.cross(n, uni(P_[min(len(P_) - 1, i + 1)] - P_[max(0, i - 1)])))*w*e + n*.010 for i, (p, n) in enumerate(zip(P_, nn))], .0062)
    c0, c1, mt = (t_('I2'), t_('I0'), 'Crema') if not ella else (t_('T2'), t_('T0'), 'TelaS')
    solapa([(1.425, 86), (1.418, 62), (1.375, 38), (1.290, 16), (1.180, -8), (1.060, -30), (.965, -46)], .052, .036, c0, c1, mt); solapa([(1.425, -86), (1.418, -62), (1.375, -38), (1.290, -16), (1.180, 8), (1.060, 30), (.965, 46)], .070, .036, c0, c1, mt)
    C.de_piel(m, 'Tunica')
def manga(m, E, l, sg):
    """La manga ancha hasta el codo, con su vuelta; en el antebrazo, las vendas."""
    ella = S['ella']; F = S['F2']; g = 'brazo' + l; H, Co, W = (E.pos[q + l] for q in ('Brazo', 'Antebrazo', 'Mano')); m.pieza('Manga' + l, (0, 0, 0), G.NOMBRE); N = 22; M0, M1, M2, M3, M4 = (t_(f'M{i}') for i in range(5)); d = uni(Co - H)
    def an(a, b, t, k, pl=0.0): P, n = B.en_hueso(F, a, b, np.full(N, t), 360*np.arange(N)/N, g); return P + n*(k + pl*np.cos(np.arange(N)*2*math.pi*5/N))[:, None]
    re = lambda q: q - (H + d*((q - H) @ d))
    ts = ((-.16, .040), (.02, .052), (.18, .066), (.36, .080), (.54, .092), (.70, .104), (.80, .112)) if not ella and sg > 0 else ((-.16, .026), (.02, .030), (.18, .034), (.36, .038), (.54, .044), (.70, .052), (.80, .058)) if not ella else ((-.16, .036), (.02, .046), (.16, .056), (.30, .068), (.44, .082), (.56, .098), (.63, .108))
    P = np.array([an(H, Co, t, k, .007*i/6) for i, (t, k) in enumerate(ts)]); malla(m, P, lambda c, n, u, v: mz(M3, M1, ac(.40 + .42*n[1] + .2*n[2] + .10*math.cos(v*2*math.pi*5))), 'TelaP', cv=True, ref=re, jit=.04)
    t1, k1 = ts[-1]; q0, q1, q2, q3 = an(H, Co, t1 - .10, k1 + .004, .007), an(H, Co, t1 - .095, k1 + .018, .007), an(H, Co, t1 + .03, k1 + .022, .007), an(H, Co, t1 + .035, k1 - .050); a, b, mt = (t_('I2'), t_('I0'), 'Crema') if not ella else (t_('T2'), t_('T0'), 'TelaS')
    malla(m, np.array([q0, q1, q2, q3]), lambda c, n, u, v: mz(a, b, ac(.42 + .42*n[1] + .2*n[2])) if u < .7 else mz(M4, M3, .3), mt, cv=True, ref=re, jit=.03); malla(m, np.array([q3, an(H, Co, t1 - .16, .020)]), lambda c, n, u, v: M4, 'TelaP', cv=True, ref=re, jit=.02, dentro=True); q = an(H, Co, t1 - .10, k1 + .012, .007); cordon(m, list(q) + [q[0]], .0070)
    m.pieza('Venda' + l, (0, 0, 0), G.NOMBRE); I0, I2 = t_('I0'), t_('I2')
    for i in range(9):
        t = .40 + .058*i; z = .020*(1 if i % 2 else -1); q0, q1 = an(Co, W, t - .042, .020), an(Co, W, t + .046, .025); q0 = q0 + uni(W - Co)*z*np.cos(np.arange(N)*2*math.pi/N)[:, None]; q1 = q1 + uni(W - Co)*z*np.cos(np.arange(N)*2*math.pi/N)[:, None]; ad = an(Co, W, t, .004)
        malla(m, np.array([mz(ad, q0, .6), q0, mz(q0, q1, .85), mz(ad, q1, .7)]), tm(I2, I0, .48), 'Crema', cv=True, ref=lambda q, t=t: q - (Co + (W - Co)*t), jit=.05)
    [C.de_piel(m, n + l) for n in ('Manga', 'Venda')]
def manto_hombro(m, E):
    """Él: el manto granate de parches, sobre el hombro izquierdo, sujeto adelante con un aro de oro."""
    en = S['en_hombros']; T0, T1, T2, T3 = (t_(f'T{i}') for i in range(4)); A = np.linspace(176, 396, 30); Vs = np.linspace(.02, 1.14, 10); bo = lambda a: float(np.interp(a, (176, 200, 235, 270, 330, 372, 396), (.50, .60, .86, 1.0, .98, .80, .46)))
    P = np.array([[en(a, .02 + (v - .02)*bo(a))[0] + en(a, .02 + (v - .02)*bo(a))[1]*(.034 + .030*math.exp(-((a - 270)/40)**2)*min(1, v*2) + .010*math.cos(rad(a*6))*v) for a in A] for v in Vs]); N = normales(P, E.mundo('Torso', V(0, 1.16, 0))); m.pieza('MantoH', (0, 0, 0), G.NOMBRE)
    def col(c, n, u, v): i, j = int(u*4.99), int(v*9.99); return mz((T3, T2)[(i + j) % 2], (T1, T0)[(i + j) % 2], ac(.36 + .42*n[1] + .22*n[2]))
    pano(m, P, N, .016, col, 'TelaS', dorso=lambda c, n, u, v: T3, borde=t_('G1'), jit=.03); f, _ = R.superficie_de(P, E.mundo('Torso', V(0, 1.16, 0)))
    ln = lambda L, r=.0056: m.tubo([f(v, u, .003)[0] for v, u in L], [r]*len(L), met, 'Metal', n=5, jit=.02)
    for u in (.2, .4, .6, .8): ln([(v, u) for v in np.linspace(.01, .99, 30)])
    for v in np.linspace(0, 1, 11)[1:-1]: ln([(v, u) for u in np.linspace(.02, .98, 9)])
    ln([(v, .985) for v in np.linspace(0, 1, 34)], .0115); [ln([(v, u) for u in np.linspace(.01, .985, 10)], .0105) for v in (.004, .996)]
    EV.blanda(m, 'MantoH', EV.pesos_pelerina)
def petalos(m, E):
    """Ella: tres vueltas de pétalos de loto, blancas y rosadas con la punta de jade."""
    en = S['en_hombros']; I0, I1, M0, M1, M2, T0, T1, T2 = (t_(q) for q in ('I0', 'I1', 'M0', 'M1', 'M2', 'T0', 'T1', 'T2')); m.pieza('Petalos', (0, 0, 0), G.NOMBRE); A, Vs, P = S['hombros']; k = len(Vs)*7//11; Q = P[:k] + 0; N = normales(Q, E.mundo('Torso', V(0, 1.18, 0)), cv=True); malla(m, Q + N*.010, tm(t_('M3'), M2, .4), 'TelaP', cv=True, ref=lambda q: q - E.mundo('Torso', V(0, 1.18, 0)), jit=.03)
    for fi, (v, n_, L, w, lev, cor, c, mt) in enumerate(((.52, 18, .240, .068, .04, 0, (t_('M3'), M1), 'TelaP'), (.385, 15, .185, .062, .10, .5, (M1, I0), 'Crema'), (.27, 12, .130, .050, .16, 0, (T2, T0), 'TelaS'))):
        for i in range(n_):
            a = 360*(i + cor)/n_; ab = min(a, 360 - a)
            if ab < (22, 26, 30)[fi]: continue
            p, n = en(a, v); q, _ = en(a, min(1.17, v + .34)); d = uni(q - p); la = abs(math.sin(rad(a))); placas(m, p + n*(.014 + .008*fi), uni(d + n*lev), n, L*(1 + .18*la), w, .026, .020, .05*la, c, forma=R.LOTO, g=.013, nervio=True, canto=.006, mat=mt)
    EV.blanda(m, 'Petalos', EV.pesos_pelerina)
def collar(m, E):
    """El collar de cuentas: él, de madera y grandes como nueces; ella, de jade y perla. Cuelga la luna."""
    ella = S['ella']; en = S['en_hombros']; pe = lambda y, g, k: R2.anillo_t(E, y, 1, lambda z: k, g, g + 1)[0]; a_, k_ = (.050, .082) if not ella else (.046, .080)
    H = [en(180, .10)[0] + V(0, a_, -.014), en(140, .14)[0] + V(0, a_, 0), en(105, .20)[0] + V(0, a_ + .006, 0), en(74, .28)[0] + V(0, a_, 0), pe(1.385, 40, k_ + .010), pe(1.300, 26, k_ + .010), pe(1.215, 14, k_ + .012), pe(1.165 if not ella else 1.190, 0, k_ + .014)]; H = H + [p*V(-1, 1, 1) for p in H[-2:0:-1]]
    if not ella:                                                                                                          # del lado del manto va por encima
        H = [p + (V(-.012, .022, .010) if p[0] < -.02 else 0) for p in H]
    P = []; n = len(H)
    for i in range(n): p0, p1, p2, p3 = (H[(i + d) % n] for d in (-1, 0, 1, 2)); P += [.5*((2*p1) + (p2 - p0)*t + (2*p0 - 5*p1 + 4*p2 - p3)*t*t + (3*p1 - p0 - 3*p2 + p3)*t**3) for t in np.arange(10)/10]
    P = np.array(P + P[:1]); L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]); r = .0415 if not ella else .0290; N_ = int(L[-1]/(2*r*1.02)); N_ += N_ % 2; mi = L[np.argmin(np.where(P[:, 2] > 0, P[:, 1], 9))]; m.pieza('Collar', (0, 0, 0), G.NOMBRE); ce = []
    for i in range(N_):
        s = (mi + i*L[-1]/N_) % L[-1]; p = np.array([np.interp(s, L, P[:, q]) for q in range(3)]); d = uni(np.array([np.interp((s + .01) % L[-1], L, P[:, q]) for q in range(3)]) - p); ce.append(p)
        if i == 0: continue
        esp = i % 7 == 0; c0, c1 = (MAD[2], MAD[0]) if not ella else ((t_('T2'), t_('T0')) if i % 2 else (t_('I2'), rgb('#ffffff'))); bola(m, p, r*(1.0 if not esp else 1.02), (lambda u, k, c, nn, c0=c0, c1=c1: mz(c0, c1, ac(.40 + .5*nn[1] + .2*nn[2]))) if not esp else met, 'Madera' if not esp and not ella else 'Metal', n=9 if not ella else 8, eje=d)
        if not ella and not esp: [aro(m, p + d*r*.62*e, d, r*.72, .0050, MAD[3], 'Madera', n=9, n2=4) for e in (1, -1)]
    c = ce[0] + V(0, -.020, .012); n = uni(V(0, .10, 1)); T.luna(m, c - Y*.045, n, Y, .078 if not ella else .066); aro(m, c + Y*.030, n, .024, .009, t_('G1'), n=12); q = c - Y*(.128 if not ella else .112); bola(m, q, .020, t_('G1'), 'Metal', n=8); ce.append(c - Y*.05)
    for i in range(7): t = 2*math.pi*i/7; m.tubo([q - Y*.010 + (X*math.cos(t) + Z*math.sin(t))*.008, q - Y*.060 + (X*math.cos(t) + Z*math.sin(t))*.018, q - Y*.115 + (X*math.cos(t) + Z*math.sin(t))*.016], [.009, .010, .006], tn(t_('T2'), t_('T0')), 'TelaS', n=5, jit=.04)
    ce.append(q - Y*.06); f = lambda Q: C.cuatro(*R.pesos_caida(Q)); EV.blanda(m, 'Collar', rigidas(ce, f))
FC, CC = T.FC, T.CC
def tela_manto(F, K, borde, de=(0, 1)):
    """Un paño que cuelga del campo Manto. borde(x): hasta qué fila llega (0..1) en cada columna."""
    Q = T.CAPA['X0']; P = np.array([[EV.catmull(Q, y/(F - 1)*borde(x/(K - 1))*(FC - 1), mz(*de, x/(K - 1))*(CC - 1)) for x in range(K)] for y in range(F)]); return P + (np.array([[0, 0, -.058]]) + P*V(.05, 0, 0))*C.sm(np.linspace(0, 1, F)*4.5)[:, None, None]          # más afuera que la capa del ladrón: abajo van la faja y las mangas
def de_manto(m, pz):
    c_, hp = T.CAPA['campo'], EV.pesos_pelerina
    def g(P): B1, W_ = c_.pesos(P); B2, W2 = hp(P); return B1 + B2[1:], np.concatenate([W_[:, :1]*W2[:, :1], W_[:, 1:], W_[:, :1]*W2[:, 1:]], 1)
    EV.blanda(m, pz, lambda P: C.cuatro(*g(P)))
def espalda(m, E):
    """Lo que más se le mira. Él: el manto de parches, redondo abajo, con la luna y sus ocho fases. Ella: dos paños como alas de mariposa con el loto y la luna."""
    ella = S['ella']; T0, T1, T2, T3, M0, M1, M2, M3, M4, I0, I1 = (t_(q) for q in ('T0', 'T1', 'T2', 'T3', 'M0', 'M1', 'M2', 'M3', 'M4', 'I0', 'I1'))
    if not ella:
        bo = lambda x: .985 - .22*abs(2*x - 1)**3.0; Q = tela_manto(26, 41, bo); f, N = R.superficie_de(Q, V(0, 1, .1)); m.pieza('MantoE', (0, 0, 0), G.NOMBRE); pli = lambda v: math.cos(v*math.pi*12)
        cu = .565; an, al = float(np.linalg.norm(f(.62, cu)[0] - f(.38, cu)[0]))/.24, float(np.linalg.norm(f(.5, cu + .12)[0] - f(.5, cu - .12)[0]))/.24; RR = .232; di = lambda v, u: math.hypot((v - .5)*an, (u - cu)*al); fu = lambda v, u: di(v, u) > RR
        def col(c, n, u, v):
            i, j = int(u*6.99), int(v*9.99); k = ac(.36 + .36*n[1] + .28*abs(n[0]) + .16*pli(v))
            if u > .90: return mz(M3, M1, k)
            return mz(M4, M2, k*.9) if not fu(v, u) else mz((T3, T2)[(i + j) % 2], (T1, T0)[(i + j) % 2], k)
        pano(m, Q, N, .016, col, 'TelaS', dorso=tm(M4, M2, .3), borde=t_('G1'), jit=.035); ln = lambda L, r=.0060: m.tubo([f(v, u, .003)[0] for v, u in L], [r]*len(L), met, 'Metal', n=5, jit=.02)
        def corta(L):
            o = [[]]
            for q in L:
                if fu(*q): o[-1].append(q)
                elif o[-1]: o.append([])
            [ln(q) for q in o if len(q) > 2]
        for u in np.arange(1, 7)/7*.9999: corta([(v, u) for v in np.linspace(.01, .99, 60)])
        for v in np.linspace(0, 1, 11)[1:-1]: corta([(v, u) for u in np.linspace(.02, .89, 40)])
        ln([(v, .90) for v in np.linspace(.01, .99, 40)], .0085); ln([(v, .992) for v in np.linspace(0, 1, 40)], .0125); [ln([(v, u) for u in np.linspace(.01, .99, 24)], .0115) for v in (.004, .996)]
        ln([(.5 + RR/an*math.sin(t), cu + RR/al*math.cos(t)) for t in np.linspace(0, 2*math.pi, 49)], .0120)
        estampa(m, f, (.5, cu), lambda c, n, u: T.luna(m, c, n, u, .098), .125); estampa(m, f, (.5, cu), lambda c, n, u: fases(m, c, n, u, .172, met, r=.235, luz=W1), .2)
        de_manto(m, 'MantoE')
    else:
        for i, (a, b) in enumerate(((0, .475), (.525, 1))):
            bo = (lambda x: float(np.interp(x, (0, .35, .75, 1), (.80, .985, .90, .66)))) if i == 0 else (lambda x: float(np.interp(1 - x, (0, .35, .75, 1), (.80, .985, .90, .66)))); Q = tela_manto(26, 21, bo, (a, b)); f, N = R.superficie_de(Q, V(0, 1, .1)); pz = f'MantoE{i}'; m.pieza(pz, (0, 0, 0), G.NOMBRE); pli = lambda v: math.cos(v*math.pi*7)
            pano(m, Q, N, .015, lambda c, n, u, v: mz(T2, T0, ac(.40 + .36*n[1] + .22*abs(n[0]))) if u > .88 else mz(mz(M3, M1, u), mz(M1, M0, 1 - u*.4), ac(.36 + .34*n[1] + .28*abs(n[0]) + .18*pli(v))), 'TelaP', dorso=tm(T3, T1, .35), borde=t_('G1'), jit=.03); ln = lambda L, r=.0060: m.tubo([f(v, u, .003)[0] for v, u in L], [r]*len(L), met, 'Metal', n=5, jit=.02)
            ln([(v, .88) for v in np.linspace(.01, .99, 22)], .0075); ln([(v, .992) for v in np.linspace(0, 1, 22)], .0115); [ln([(v, u) for u in np.linspace(.01, .99, 24)], .0110) for v in (.004, .996)]
            x = .50; estampa(m, f, (x, .46), lambda c, n, u: loto(m, c, n, u, .150, (M0, I0)), .15); az = random.Random(3 + i)
            for v, u, k in ((.24, .70, .046), (.74, .72, .052), (.52, .80, .034), (.26, .25, .040), (.74, .24, .036)): estampa(m, f, (v, u), lambda c, n, u_, k=k: loto(m, c, n, u_, k, (I0, M0), h=.005), k)
            de_manto(m, pz)
def colas(m, E):
    """Él: las dos puntas del nudo del manto, en la nuca. Ella: el gran moño de jade y sus cintas."""
    ella = S['ella']; c = (t_('T2'), t_('T0')) if ella else (t_('M3'), t_('M0'))
    for i, l in enumerate('DI'): P, w = cadena_de(m, f'Cola{l}B_'); L = suaviza(P, 3) if ella else suaviza([p + X*(1 if l == 'D' else -1)*.030*min(1, i/3) for i, p in enumerate(P)], 3); Q, pe = por_linea(L, w); cinta(m, f'Cinta{l}', L, pe, .034 if not ella else .062, c, mat='TelaS' if ella else 'TelaP')
    en = S['en_hombros']; p, n = en(182, .06); m.pieza('Mono', (0, 0, 0), G.NOMBRE); p = p + n*.060 + Y*.030; bola(m, p, (.046, .040, .036), tn(c[0], c[1]), 'TelaS' if ella else 'TelaP', n=9)
    for sg in (1, -1):
        for g, La, w_ in (((18, .235, .070), (-30, .175, .050)) if ella else ((14, .115, .042),)): d = uni(V(sg*math.cos(rad(g)), math.sin(rad(g)), -.42)); q = uni(np.cross(d, V(0, .2, -1))); se = [ovalo(p + d*La*t + V(0, 0, -.018*math.sin(math.pi*t)), q, uni(np.cross(d, q)), w_*a, .024*b, n=10, p=2.2) for t, a, b in ((0, .30, .8), (.25, .75, 1.3), (.6, 1.1, 1.6), (.9, .9, 1.2), (1, .5, .5))]; m.loft(se, lambda u, k, c_, n_: mz(c[0], c[1], ac(.40 + .45*n_[1] + .2*math.cos(k*1.9))), 'TelaS' if ella else 'TelaP', jit=.03)
    EV.blanda(m, 'Mono', lambda P: C.cuatro(*R.pesos_caida(P)))
def armadura(m, E): torso(m, E); [manga(m, E, l, sg) for l, sg in (('D', 1), ('I', -1))]; (petalos if S['ella'] else manto_hombro)(m, E); espalda(m, E); colas(m, E); collar(m, E)

# ------------------------------------------------------------------------------ PANTALONES
def de_pierna(I_, R_, K_, l):
    """Cada pernera sigue solo a su pierna: con los pesos de la piel, la tela del lado de adentro se iba con la otra."""
    a = float(np.linalg.norm(R_ - I_)); d1, d2 = uni(R_ - I_), uni(K_ - R_)
    def f(P):
        s_ = (P - I_) @ d1; r = (P - R_) @ uni(d1 + d2); h = sm((s_ + .10)/.22); k = sm((r + .085)/.170); W = np.zeros((len(P), 4)); W[:, 0] = 1 - h; W[:, 1] = h*np.clip(1 - 2*k, 0, 1); W[:, 3] = h*np.clip(2*k - 1, 0, 1); W[:, 2] = h - W[:, 1] - W[:, 3]; return ['Cadera', 'Muslo' + l, MED + l, 'Canilla' + l], W
    return f
MED = next(a for a, b, pa in C.MEDIOS if b == 'Canilla')
def bombachos(m, E):
    """Los pantalones anchos, recogidos bajo la rodilla."""
    F = S['F2']; M0, M1, M2, M3, M4 = (t_(f'M{i}') for i in range(5)); ella = S['ella']; a_, b_ = (t_('T3'), t_('T1')); N = 26
    m.pieza('Calzon', (0, 0, 0), G.NOMBRE); an = [R2.anillo_t(E, y, 28, lambda a, k=k: k, hueso='Cadera') for y, k in ((.905, .022), (.860, .028), (.815, .030), (.775, .026))]; c_ = an[-1].mean(0); an += [mz(an[-1], c_, .45) - V(0, .022, 0), mz(an[-1], c_, .92) - V(0, .030, 0)]
    malla(m, np.array(an), lambda c, n, u, v: mz(a_, b_, ac(.36 + .3*n[1] + .24*n[2])), 'TelaP' if not ella else 'TelaS', cv=True, ref=lambda q: q - V(0, .88, 0), jit=.03); C.de_piel(m, 'Calzon')      # el fondillo
    for l, sg in (('D', 1), ('I', -1)):
        I_, R_, K_ = (E.pos[q + l] for q in ('Muslo', 'Canilla', 'Pie')); g = 'pierna' + l; m.pieza('Bombacho' + l, (0, 0, 0), G.NOMBRE); an = lambda a, b, t, k, pl=0.0: (lambda q: q[0] + q[1]*(k + pl*np.cos(np.arange(N)*2*math.pi*6/N))[:, None])(B.en_hueso(F, a, b, np.full(N, t), 360*np.arange(N)/N, g))
        e = 0.0 if not ella else -.008; P = np.array([an(I_, R_, t, k + e, p) for t, k, p in ((-.04, .030, 0), (.14, .032, .002), (.34, .036, .003), (.56, .048, .005), (.78, .076, .009), (.96, .094, .010))] + [an(R_, K_, t, k + e, p) for t, k, p in ((.12, .098, .010), (.26, .094, .009), (.36, .070, .006), (.41, .034, .002))]); d1, d2 = uni(R_ - I_), uni(K_ - R_)
        malla(m, P, lambda c, n, u, v: mz(a_, b_, ac(.42 + .36*n[1] + .24*n[2] + .14*math.cos(v*2*math.pi*6))), 'TelaP' if not ella else 'TelaS', cv=True, ref=lambda q: (lambda a, d: q - (a + d*((q - a) @ d)))(*((I_, d1) if (q - R_) @ uni(d1 + d2) < 0 else (R_, d2))), jit=.035)
        q0 = an(R_, K_, .39, .046); cordon(m, list(q0) + [q0[0]], .0120); EV.blanda(m, 'Bombacho' + l, de_pierna(I_, R_, K_, l))
def faldas(m, E):
    """El vuelo de la túnica: abierto adelante y atrás, y el paño del medio con la luna."""
    ella = S['ella']; M0, M1, M2, M3, M4, T0, T1, T2, T3, I0, I1, I2, G1 = (t_(q) for q in ('M0', 'M1', 'M2', 'M3', 'M4', 'T0', 'T1', 'T2', 'T3', 'I0', 'I1', 'I2', 'G1')); n0 = set(m.piezas); L = .360 if not ella else .400
    for i, (a, b) in enumerate(((22, 158), (202, 338))):
        fo = lambda v, i=i: (1.0 + .16*(v if i == 0 else 1 - v)) if not ella else (.80 + .36*(v if i == 0 else 1 - v)**.8); f, Q = R.falda(m, E, f'Vuelo{i}', a, b, L, 11, 25, 1.26, lambda c, n, u, v: mz(M3, M1, ac(.38 + .36*n[1] + .22*abs(n[0]) + .16*math.cos(v*2*math.pi*6))) if u < .84 else mz(*((I2, I0) if not ella else (T2, T0)), ac(.44 + .4*n[1])), lambda c, n, u, v: M4, G1, V(0, 0, 0), k=.078, sale=.44, gordo=.092, ondas=6, hondo=.016, forma=fo, grosor=.015)
        for c in m.piezas[f'Vuelo{i}']['caras']: c[3] = 'TelaP'
        for z in (0, 1): R.ribete_en(m, f, [(z, u) for u in np.linspace(0, 1, 12)], .0095)
        R.ribete_en(m, f, [(v, .84) for v in np.linspace(.01, .99, 26)], .0060); R.ribete_en(m, f, [(v, 1) for v in np.linspace(0, 1, 26)], .0110)
    f, Q = R.falda(m, E, 'PanoM', -15, 15, .540 if not ella else .600, 15, 9, 1.16, (lambda c, n, u, v: mz(I2, I0, ac(.40 + .4*n[1] + .2*n[2]))) if not ella else (lambda c, n, u, v: mz(I2, I0, ac(.40 + .4*n[1] + .2*n[2]))), lambda c, n, u, v: I2, G1, V(0, 0, 0), k=.104, sale=.44, gordo=.100, forma=(lambda v: 1.0 - .20*abs(2*v - 1)) if not ella else (lambda v: .82 + .18*math.cos(math.pi*(v - .5))), grosor=.016)
    for c in m.piezas['PanoM']['caras']: c[3] = 'Crema'
    for z in (0, 1): R.ribete_en(m, f, [(z, u) for u in np.linspace(0, 1, 15)], .0110)
    R.ribete_en(m, f, [(v, 1) for v in np.linspace(0, 1, 9)], .0125); R.ribete_en(m, f, [(v, .82) for v in np.linspace(.03, .97, 7)], .0065); c, n = f(.5, .52, .008); u = uni(f(.5, .36)[0] - f(.5, .66)[0]); (huella(m, c, n, u, .075, tn(T2, T0), 'TelaS') if not ella else loto(m, c, n, u, .074, (M1, M0)))
    for n in [q for q in m.orden if q not in n0]: EV.de_falda(m, n)
def faja(m, E):
    """La faja: cuatro vueltas, el nudo al costado y las puntas, que cuelgan con el cascabel del cinto."""
    ella = S['ella']; L0, L1, L2, L3, T0, T2 = (t_(q) for q in ('L0', 'L1', 'L2', 'L3', 'T0', 'T2')); a, b = (L3, L1); m.pieza('Faja', (0, 0, 0), 'Cadera'); K = 60; ci = lambda g, y, k: R2.cintura(E, g, y, k)[0]
    for i, (y, inc) in enumerate(((.868, .010), (.902, -.012), (.938, .010), (.972, -.008))):
        o = lambda g: inc*math.sin(rad(g + 40*i)); P = np.array([[ci(360*j/K, y + dy + o(360*j/K), k) for j in range(K)] for dy, k in ((-.026, .066), (-.020, .096), (0, .108), (.020, .098), (.026, .066))]); at = np.clip(-np.cos(2*math.pi*np.arange(K)/K)*1.6, 0, 1)[None, :, None]; ej = V(0, 1, 0)*P; ro = P - ej - V(0, 0, P[..., 2].mean()); P = P - uni(ro.mean((0, 1)) + 1e-9)*0 - ro/np.linalg.norm(ro, axis=2, keepdims=True)*at*.030; malla(m, P, lambda c, n, u, v, i=i: mz(a, b, ac(.40 + .45*n[1] + .22*n[2] - .06*(i % 2))), 'Cuero', cv=True, ref=lambda q: (q - V(0, y, 0))*V(1, .4, 1), jit=.04)
    p, n = R2.cintura(E, 0, .920, .122); disco(m, p, n, .086, .020, t_('G2'), 'Metal', n=20); aro(m, p + n*.012, n, .080, .012, t_('G0'), n=24, n2=6); T.luna(m, p + n*.018, n, Y, .060)
    p, n = R2.cintura(E, 306, .915, .120); s = uni(np.cross(Y, n)); bola(m, p, (.052, .046, .040), tn(L2, L0), 'Cuero', n=9)
    for e in (1, -1): d = uni(s*e + Y*.25 + n*.1); m.loft([ovalo(p + d*.115*t, uni(np.cross(d, n)), n, .040*q, .018, n=9, p=2.2) for t, q in ((0, .4), (.4, .9), (.8, 1.1), (1, .5))], tn(L3, L1), 'Cuero', jit=.04)
    EV.cuelga_de(m, 'Faja', 'Cadera')
    m.pieza('PuntasF', m.piezas['Soga']['pivote'].copy(), 'Soga'); p0 = p - Y*.010 + n*.014
    for j, (dx, La, w) in enumerate(((-.034, .330, .042), (.036, .270, .040))):
        P = [p0 + s*(dx*(1 + 1.1*t)) - Y*La*t + n*(.028*math.sin(t*3.0) + .012*j) for t in np.linspace(0, 1, 8)]; banda(m, P, [n]*8, [w*q for q in np.linspace(.62, 1.05, 8)], .009, lambda u, k, c, n_: mz(t_('G2'), t_('G1'), .7) if u > .86 else mz(L3, L1, ac(.42 + .4*n_[2] + .3*n_[1])), 'Cuero', jit=.04)
        for i in range(5): q = P[-1] + s*w*(i - 2)*.42; m.tubo([q, q - Y*.055 + n*.004*(i % 2)], [.007, .004], t_('G1'), 'Metal', n=5, jit=.04)
    EV.cuelga_de(m, 'PuntasF', 'Soga')
def colgantes(m, E):
    """Él: la calabaza del agua y el rollo de las reglas. Ella: la campanita del templo y la tetera de viaje."""
    ella = S['ella']; pv = lambda n: m.piezas[n]['pivote'].copy(); p, n = R2.cintura(E, 52, .880, .118); s = uni(np.cross(Y, n))
    if not ella:
        m.pieza('Calabaza', pv('Bolsa'), 'Bolsa'); c = p - Y*.115 + n*.034; a, b = rgb('#a8541c'), rgb('#f2ad54'); m.loft([ovalo(c + Y*h, s, n, r, r, n=14, p=2.05, fase=.5) for h, r in ((-.092, .020), (-.082, .054), (-.050, .080), (-.012, .080), (.018, .056), (.034, .038), (.052, .044), (.074, .044), (.094, .026), (.106, .016))], lambda u, k, c_, n_: mz(a, b, ac(.36 + .5*n_[1] + .3*n_[2] + .1*math.cos(k*1.8))), 'Madera', jit=.03); cordon(m, [c + Y*.034 + (s*math.cos(t) + n*math.sin(t))*.041 for t in np.linspace(0, 2*math.pi, 13)], .0085, 'T0', 'T2', 'TelaS')
        m.tubo([c + Y*.104, c + Y*.132], [.013, .015], tn(t_('L2'), t_('L0')), 'Cuero', n=7); m.tubo([p + Y*.030, c + Y*.040 + n*.040], [.008, .008], t_('T1'), 'TelaS', n=5); T.luna(m, c - Y*.034 + n*.080, n, Y, .040, ojo=False); EV.cuelga_de(m, 'Calabaza', 'Bolsa')
        p, n = R2.cintura(E, 330, .880, .118); m.pieza('Rollo', pv('Frasco'), 'Frasco'); s = uni(np.cross(Y, n)); c = p - Y*.075 + n*.030; d = uni(s + Y*.25); m.tubo([c - d*.080, c + d*.080], [.034, .034], tn(t_('I2'), t_('I0')), 'Crema', n=10); [m.tubo([c + d*e*.080, c + d*e*.108], [.020, .016], tn(MAD[2], MAD[0]), 'Madera', n=8) for e in (1, -1)]; aro(m, c, d, .036, .009, t_('T1'), 'TelaS', n=12, n2=5, arriba=n); m.tubo([p + Y*.02, c + Y*.03], [.007, .007], t_('T1'), 'TelaS', n=5); EV.cuelga_de(m, 'Rollo', 'Frasco')
    else:
        m.pieza('Tetera', pv('Bolsa'), 'Bolsa'); c = p - Y*.105 + n*.034; m.loft([ovalo(c + Y*h, s, n, r, r, n=14, p=2.1, fase=.5) for h, r in ((-.058, .040), (-.050, .058), (-.014, .074), (.020, .066), (.040, .044), (.046, .046), (.058, .030), (.066, .010))], lambda u, k, c_, n_: mz(t_('T3'), t_('T0'), ac(.34 + .5*n_[1] + .3*n_[2])), 'Metal', jit=.03); bola(m, c + Y*.076, .013, t_('G1'), 'Metal', n=7)
        m.tubo([c + s*.060 - Y*.010, c + s*.100 + Y*.012, c + s*.118 + Y*.044], [.020, .014, .011], lambda u, k, c_, n_: mz(t_('T3'), t_('T0'), ac(.4 + .5*n_[1])), 'Metal', n=7); aro(m, c + Y*.055, n, .062, .0075, t_('G1'), n=14, n2=5, desde=0, hasta=.5); m.tubo([p + Y*.030, c + Y*.118], [.007, .007], t_('M2'), 'TelaP', n=5); loto(m, c + n*.072 - Y*.010, n, Y, .036, (t_('I0'), t_('M0')), h=.004); EV.cuelga_de(m, 'Tetera', 'Bolsa')
        p, n = R2.cintura(E, 330, .880, .118); m.pieza('Campana', pv('Frasco'), 'Frasco'); c = p - Y*.062 + n*.024; m.loft([ovalo(c + Y*h, X, Z, r, r, n=12, p=2, fase=.5) for h, r in ((-.052, .050), (-.046, .054), (-.030, .044), (.010, .036), (.030, .022), (.036, .008))], met, 'Metal', jit=.02); bola(m, c - Y*.060, .014, t_('G2'), 'Metal', n=7); m.tubo([p + Y*.03, c + Y*.034], [.007, .007], t_('M2'), 'TelaP', n=5); EV.cuelga_de(m, 'Campana', 'Frasco')
def pantalones(m, E): bombachos(m, E); faldas(m, E); faja(m, E); colgantes(m, E)

# ------------------------------------------------------------------------------ ZAPATOS
def zapatos(m, E):
    """Vendas de la canilla al tobillo, amarradas en cruz, y sandalias de paja (él) o de seda (ella)."""
    ella = S['ella']; F = S['F2']; N = 20; I0, I2 = t_('I0'), t_('I2'); c0, c1, mt = (t_('L3'), t_('L1'), 'Cuero') if not ella else (t_('M3'), t_('M0'), 'TelaP')
    for l, sg in (('D', 1), ('I', -1)):
        a, b = E.pos['Canilla' + l], E.pos['Pie' + l]; g = 'pierna' + l; an = lambda t, k: (lambda q: q[0] + q[1]*k)(B.en_hueso(F, a, b, np.full(N, t), 360*np.arange(N)/N, g)); m.pieza('VendaP' + l, (0, 0, 0), G.NOMBRE); d = uni(b - a); co = np.cos(np.arange(N)*2*math.pi/N)[:, None]
        for i in range(8): t = .40 + .072*i; z = .018*(1 if i % 2 else -1); q0, q1, ad = an(t - .050, .020) + d*z*co, an(t + .056, .026) + d*z*co, an(t, .004); malla(m, np.array([mz(ad, q0, .6), q0, mz(q0, q1, .85), mz(ad, q1, .7)]), tm(I2, I0, .46), 'Crema', cv=True, ref=lambda q, t=t: q - (a + (b - a)*t), jit=.05)
        fr = lambda t, gr, k=.036: (lambda q: q[0][0] + q[1][0]*k)(B.en_hueso(F, a, b, t, gr, g))
        for s_ in (1, -1): cordon(m, [fr(mz(.44, .92, u), s_*360*1.5*u) for u in np.linspace(0, 1, 40)], .0085, 'T0' if not ella else 'M1', 'T2' if not ella else 'M3', 'TelaS' if not ella else 'TelaP')
        C.de_piel(m, 'VendaP' + l); x = S['TOBILLO'][0]*sg; k = (1.0 if not ella else .90)*1.10; m.pieza('SandaliaM' + l, S['TOBILLO']*V(sg, 1, 1), 'Pie' + l)
        su = [(-.142, .052), (-.120, .080), (-.045, .094), (.055, .112), (.120, .132), (.152, .124)]; pl = np.array([(x + sg*.004 + w*k, z) for z, w in su] + [(x + sg*.004 - w*k, z) for z, w in su[::-1]]); q = lambda y, e: np.array([V(u, y, w) for u, w in (pl - pl.mean(0))*e + pl.mean(0)]); pa, pb = (rgb('#8a6a34'), rgb('#ecd08a')) if not ella else (c0, c1)
        m.loft([q(-.018, .95), q(-.011, 1), q(.004, 1.0), q(.009, .97)], lambda u, i, c, n: mz(pa, pb, ac(.42 + .5*n[1] + .16*(i % 2))), 'Crema' if not ella else 'TelaP', jit=.06); m.loft([q(.008, .97), q(.011, 1.02), q(.019, 1.02), q(.023, .96)], lambda u, i, c, n: mz(c0, c1, ac(.4 + .5*n[1])), mt, jit=.04)
        ani = lambda z, y, a_, b_, c, e: ovalo(V(x + sg*.004, y, z), X, uni(V(0, 1, -.35)), a_*k + e, b_*k + e, c*k, n=16, p=2.4, fase=.5)
        for z, a_, b_ in ((-.014, .082, .074), (.040, .096, .066)): m.loft([ani(z + h, .072, a_, b_, .060, e) for h, e in ((-.026, .004), (-.021, .020), (.021, .020), (.026, .004))], lambda u, i, c, n: mz(c0, c1, ac(.36 + .6*n[1])), mt, jit=.04)
        p = V(x + sg*.004, .078 + .072*k, .034); n = uni(V(0, 1, .36)); (T.luna(m, p + n*.006, n, uni(V(0, .4, -1)), .036, ojo=False) if not ella else loto(m, p + n*.004, n, uni(V(0, .4, -1)), .046, (t_('I0'), t_('T0')), h=.006))

# ------------------------------------------------------------------------------ CASCO
def _frente(sube=.0): return linea([(0, 62), (26, 61), (50, 55), (68, 50), (79, 66), (82, 120), (72, 160), (46, 180), (20, 186), (0, 187), (-20, 186), (-46, 180), (-72, 160), (-82, 120), (-79, 66), (-68, 50), (-50, 55), (-26, 61)], cerrada=True, n=4)
def casco(m, E):
    """Él: cintillo de lino con placa de luna y una trenza larga de cordón que nace en la coronilla. Ella: dos moños envueltos en seda, peineta de loto y cintas."""
    T.TM.casco_base() if hasattr(T, 'TM') else T.T.casco_base(); ella = S['ella']; O = S['O_casco']; HC = S['HC']; T0, T1, T2, T3, M0, M1, M2, M3, M4, I0, I2, G1 = (t_(q) for q in ('T0', 'T1', 'T2', 'T3', 'M0', 'M1', 'M2', 'M3', 'M4', 'I0', 'I2', 'G1')); m.pieza('Cintillo', HC.copy(), 'Cabeza'); Q = _frente(); P = [R.casco(l, a, .040) for l, a in Q]; P.append(P[0]); nn = [uni(p - O) for p in P]; c0, c1, mt = (M3, M0, 'TelaP') if not ella else (T2, T0, 'TelaS'); K = len(P)
    banda(m, P, nn, .046, .014, lambda u, k, c, n: mz(c0, c1, ac(.42 + .42*n[1] + .22*n[2] + .10*math.cos(u*90))), mt, jit=.03, tapas=(False, False))
    for e in (1, -1): cordon(m, [p + uni(np.cross(n, uni(P[(i + 1) % (K - 1)] - P[(i - 1) % (K - 1)])))*.040*e + n*.013 for i, (p, n) in enumerate(zip(P, nn))], .0070)
    c = R.casco(0, 66, .066); n = uni(V(0, .30, 1)); up = uni(Y - n*Y.dot(n))
    if not ella:
        s = np.cross(up, n); pl = [c + (s*x + up*y)*.088 - n*(.10*x*x)*.088 for x, y in ((-1.25, .30), (-.62, .62), (0, .92), (.62, .62), (1.25, .30), (1.25, -.42), (.55, -.62), (0, -.72), (-.55, -.62), (-1.25, -.42))]; m.loft([np.array(pl) - n*.012, np.array(pl) + n*.010, np.array(pl)*.90 + c*.10 + n*.018], acero, 'Metal', (False, True), jit=.02); T.luna(m, c + n*.020, n, up, .056)
        for sg in (1, -1):
            for j in range(3): p = R.casco(sg*(34 + 13*j), 58 - 2.5*j, .056); m.gema(p, uni(p - O), .013, .011, G1, 'Metal', n=6)
        # la trenza
        P0, w = cadena_de(m, 'Cresta0_'); b0 = HC + V(0, .205, -.150); L = suaviza([b0, HC + V(0, .285, -.205)] + P0, 10); Lt = np.array(L); ar = cKDTree(Lt); la = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(Lt, axis=0), axis=1))]); i0 = 20; pe = lambda X_: w(np.clip((la[ar.query(X_)[1]] - la[i0])/(la[-1] - la[i0]), 0, 1)); m.pieza('Trenza', (0, 0, 0), G.NOMBRE); n_ = 15
        for i in range(n_):                                                                                               # cada vuelta de la trenza: dos gajos que se cruzan
            u = i/(n_ - 1); s_ = la[-1]*mz(.10, .93, u); p = np.array([np.interp(s_, la, Lt[:, q]) for q in range(3)]); d = uni(np.array([np.interp(s_ + .02, la, Lt[:, q]) for q in range(3)]) - np.array([np.interp(s_ - .02, la, Lt[:, q]) for q in range(3)])); r = float(np.interp(u, (0, .15, .6, 1), (.058, .064, .052, .034))); no = uni(np.cross(X, d)); no = no if no[2] < 0 or no[1] > 0 else -no
            for e in (1, -1): ej = uni(d*.95 + X*e*.62); m.gema(p + X*e*r*.52 + no*r*.18*(1 if i % 2 else -1)*e, ej, r*.78, r*1.45, (lambda u_, k, c_, n__, i=i, e=e: mz(M4, M1, ac(.40 + .45*n__[1] + .1)) if (i + (e > 0)) % 3 else mz(NB.tono('K3') if hasattr(NB, 'tono') else T3, NB.tono('K1') if hasattr(NB, 'tono') else T1, ac(.4 + .5*n__[1]))), 'TelaP', n=7, aplana=.9, jit=.03)
        d0 = uni(Lt[8] - Lt[0]); q0 = Lt[4]; m.loft([ovalo(q0 + d0*h, *marco(d0)[:2], r, r, n=14, p=2.1, fase=.5) for h, r in ((-.050, .090), (-.040, .104), (-.004, .092), (.024, .084), (.044, .090), (.052, .070))], met, 'Metal', jit=.02); T.luna(m, q0 + uni(np.cross(X, d0))*(-.094 if np.cross(X, d0)[1] < 0 else .094), uni(np.cross(X, d0))*(-1 if np.cross(X, d0)[1] < 0 else 1), d0, .046, ojo=False)
        e = Lt[-1]; d = uni(Lt[-1] - Lt[-8]); m.loft([ovalo(e - d*h, *marco(d)[:2], r, r, n=10, p=2.1, fase=.5) for h, r in ((.070, .034), (.060, .046), (.030, .046), (.012, .034))], met, 'Metal', jit=.02)
        for i in range(9): t = 2*math.pi*i/9; a_, b_ = marco(d)[:2]; o = a_*math.cos(t) + b_*math.sin(t); m.tubo([e - d*.016 + o*.018, e + d*.050 + o*.034, e + d*.125 + o*.024], [.014, .014, .003], tn(T3, T0), 'TelaS', n=5, jit=.05)
        EV.blanda(m, 'Trenza', pe)
        for sg in (1, -1): L2 = [Lt[i] + X*sg*(.060 + .050*i/len(Lt)) + V(0, -.12*(1 - i/len(Lt)), .02) for i in range(12, len(Lt), 6)]; cinta(m, f'CintaC{"D" if sg > 0 else "I"}', L2, pe, .034, (M3, M0), mat='TelaP', nor=V(0, .5, -1))
    else:
        T.luna(m, c + up*.040 + n*.010, n, up, .070, gira=1.57); loto(m, c - up*.012 + n*.010, n, up, .066, (M1, I0))
        for sg in (1, -1):
            for j, (l, a) in enumerate(((22, 66), (40, 62), (58, 56))): p = R.casco(sg*l, a - 7, .056); k = uni(p - O); m.tubo([p, p - Y*(.030 + .012*j) + k*.010], [.0045, .0045], G1, 'Metal', n=4); m.gema(p - Y*(.044 + .012*j) + k*.012, Y, .012, .020, W1, 'LuzM', n=6)
            b = HC + V(sg*.150, .235, -.205); m.pieza('MonoS' + ('D' if sg > 0 else 'I'), b.copy(), 'Cabeza'); ej = uni(V(sg*.45, .75, -.42)); a_, b_ = marco(ej)[:2]                       # los moños de seda
            m.loft([np.array([b + ej*h + (a_*math.cos(t) + b_*math.sin(t))*r*(1 + .07*math.cos(5*t)) for t in (2*math.pi*(i + .5)/20 for i in range(20))]) for h, r in ((-.050, .070), (-.030, .108), (.020, .128), (.070, .112), (.104, .066), (.112, .030))], lambda u, k, c_, n_: mz(M3, M0, ac(.36 + .46*n_[1] + .2*n_[2] + .14*math.cos(k*math.pi/2))), 'TelaP', jit=.03); aro(m, b - ej*.026, ej, .108, .017, G1, n=20, n2=6)
            for i in range(10): t = 2*math.pi*i/10; o = a_*math.cos(t) + b_*math.sin(t); placas(m, b - ej*.030 + o*.104, uni(o*.8 + ej*.6), uni(ej - o*.3), .078, .026, .008, .006, 0, (T2, T0) if i % 2 else (M1, I0), forma=R.LOTO, g=.009, nervio=False, canto=.005, mat='TelaS' if i % 2 else 'Crema')
            m.gema(b + ej*.112, ej, .022, .020, W1, 'LuzM', n=8); m.tubo([b + ej*.05 - a_*.20 + V(0, .03, 0), b + ej*.05 + a_*.20 + V(0, -.02, 0)], [.0085, .0085], met, 'Metal', n=6); bola(m, b + ej*.05 - a_*.205 + V(0, .03, 0), .020, tn(T2, T0), 'Metal', n=8)
        for i, w_ in ((0, .074), (1, .046), (2, .046)): P0, w = cadena_de(m, f'Cresta{i}_'); L = suaviza(P0, 4); _, pe = por_linea(L, w); cinta(m, f'CintaC{i}', L, pe, w_, (M3, M0) if i == 0 else (T2, T0), mat='TelaP' if i == 0 else 'TelaS', onda=.010)

# ------------------------------------------------------------------------------ ARMA: los puños
def ejes(l): d, n, s = G.EJES_MANO[l]; sg = 1 if l == 'D' else -1; a = uni(s); d = uni(d - a*np.dot(d, a)); return S['MUNECA']*V(sg, 1, 1), d, -uni(n - d*np.dot(n, d) - a*np.dot(n, a)), a          # muñeca, hacia los dedos, el dorso, el pulgar
def mide(m, l):
    """Cuánto ocupa la mano, en sus ejes, para que el guantelete le calce."""
    W, d, b, a = ejes(l); P = np.concatenate([c[0] for c in m.piezas['Mano' + l]['caras']]) - W; f = lambda e, q: float(np.percentile(P @ e, q)); return dict(d=(f(d, 2), f(d, 98)), b=(f(b, 2), f(b, 98)), a=(f(a, 2), f(a, 98)))
def punos(m, E):
    ella = S['ella']; F = S['F2']; N = 20
    for l, sg in (('D', 1), ('I', -1)):
        W, d, b, a = ejes(l); z = mide(m, l); Co = E.pos['Antebrazo' + l]; Wr = E.pos['Mano' + l]; g = 'brazo' + l; an = lambda t, k: (lambda q: q[0] + q[1]*k)(B.en_hueso(F, Co, Wr, np.full(N, t), 360*np.arange(N)/N, g)); ref = lambda q: q - (Co + (Wr - Co)*(((q - Co) @ (Wr - Co))/((Wr - Co) @ (Wr - Co)))); m.pieza('Puno' + l, W.copy(), 'Mano' + l); am, bm = (z['a'][0] + z['a'][1])/2, z['b'][1]; ha = (z['a'][1] - z['a'][0])/2*1.12; ld = z['d'][1]; bc = (z['b'][0] + z['b'][1])/2; hb = (z['b'][1] - z['b'][0])/2*1.16; q = lambda x, y, h: W + a*(am + x*ha) + d*(y*ld) + b*(bm + h)
        S.setdefault('puno', {})[l] = W + d*(ld*1.35) + a*am + b*bc
        # la manopla: una banda de acero que abraza la palma por detrás de los dedos
        ov = lambda y, k: np.array([W + d*(y*ld) + a*(am + ha*k*math.copysign(abs(math.cos(t))**.8, math.cos(t))) + b*(bc + hb*k*math.copysign(abs(math.sin(t))**.8, math.sin(t))) for t in (2*math.pi*(i + .5)/18 for i in range(18))])
        m.loft([ov(.30, .98), ov(.34, 1.10), ov(.80, 1.13), ov(.86, 1.02)], acero if not ella else met, 'Metal', (False, False), jit=.02); [m.loft([ov(y - .035, 1.08), ov(y - .02, 1.20), ov(y + .02, 1.20), ov(y + .035, 1.08)], met if not ella else tn(t_('T2'), t_('T0')), 'Metal', (False, False), jit=.02) for y in (.34, .82)]
        if not ella:
            # la cara de gato de acero, en el dorso
            f = lambda x, y, h=0.0: q(x*1.02, .60 + y*.62, .020 + h - .030*x*x - .018*y*y); K = 16; bo = [(math.cos(t)*(1 + .06*math.cos(2*t)), math.sin(t)*.92) for t in np.arange(K)*2*math.pi/K]; m.loft([np.array([f(x*e, y*e, h) for x, y in bo]) for e, h in ((1.0, -.026), (1.0, .010), (.86, .026), (.50, .034), (.08, .036))], acero, 'Metal', (False, True), jit=.02)
            cordon(m, [f(x*1.0, y*1.0, .010) for x, y in bo + bo[:1]], .0075)
            for e in (1, -1):
                B0 = [f(e*.16, .84, .002), f(e*.98, .46, .002), f(e*.60, .56, .040)]; tip = f(e*.92, 1.62, .050); o = np.mean(B0, axis=0); w_ = lambda A_, B_: A_ + (B_ - A_)
                for i in range(3): A_, B_ = B0[i], B0[(i + 1) % 3]; no = np.cross(B_ - A_, tip - A_); no = uni(no); no = no if no @ ((A_ + B_ + tip)/3 - (o + tip)/2) > 0 else -no; pt_ = np.array([A_, B_, tip]); m.cara(pt_ if m._normal(pt_) @ no > 0 else pt_[::-1], no, mz(ACERO[2], ACERO[0], ac(.45 + .5*no[1])), 'Metal')
                m.tubo([B0[0], tip, B0[1]], [.0055, .0050, .0055], met, 'Metal', n=5, jit=.02); ce = f(e*.44, .06, .030); al = [(-.62*e, -.10), (-.25*e, .24), (.25*e, .34), (.72*e, .30), (.42*e, -.14), (0, -.26)]; ff = lambda k_, h: np.array([ce + (a*x + d*y)*k_ + b*h for x, y in al])      # ojos rasgados
                m.loft([ff(.044, -.004), ff(.044, .006), ff(.036, .010)], met, 'Metal', (False, True), jit=.02); m.loft([ff(.034, .009), ff(.026, .016), ff(.006, .018)], W1, 'LuzM', (False, True), jit=0); pu = np.array([ce + a*x*.034 + d*y*.034 + b*.019 for x, y in ((0, -.24), (.09, .05), (0, .32), (-.09, .05))]); m.cara(pu if m._normal(pu) @ b > 0 else pu[::-1], b, rgb('#1a1020'), 'Piel')
                m.tubo([f(e*.05, -.40, .034), f(e*.22, -.54, .028), f(e*.44, -.46, .026)], [.0045, .0050, .003], met, 'Metal', n=4)
                for y0, y1 in ((-.18, -.10), (-.36, -.40)): m.tubo([f(e*.55, y0, .026), f(e*1.12, y1, .004)], [.0035, .002], met, 'Metal', n=4)
            no3 = [f(x, y, .038) for x, y in ((-.15, -.22), (.15, -.22), (0, -.40))]; m.loft([np.array(no3) - b*.010, np.array(no3) + b*.004], t_('G1'), 'Metal', jit=.02)
            for i, x in enumerate((-.72, -.24, .24, .72)): p = q(x, 1.06, .004); m.loft([np.array([p + (a*math.cos(t) + b*math.sin(t))*r + (d*.72 + b*.42)*h for t in (2*math.pi*(j + .5)/8 for j in range(8))]) for h, r in ((-.030, .020), (0, .023), (.022, .021), (.066, .003))], lambda u, k, c, n: met(u, k, c, n) if u < .4 else acero(u, k, c, n), 'Metal', jit=.02)
            # el brazal: acampanado, con tres remaches
            m.pieza('Brazal' + l, (0, 0, 0), G.NOMBRE); P = np.array([an(t, k) for t, k in ((.60, .034), (.61, .062), (.72, .054), (.86, .048), (.955, .046), (.97, .030))]); malla(m, P, lambda c, n, u, v: mz(ACERO[2], ACERO[0], ac(.34 + .46*n[1] + .24*n[2])), 'Metal', cv=True, ref=ref, jit=.025)
            for t, k in ((.615, .062), (.80, .052), (.955, .048)): h = an(t, k); cordon(m, list(h) + [h[0]], .0110)
            for gr in (60, 100, 140): p, n = B.en_hueso(F, Co, Wr, .71, gr, g); m.gema(p[0] + n[0]*.056, n[0], .017, .013, t_('G1'), 'Metal', n=6)
            C.de_piel(m, 'Brazal' + l)
        else:
            # la medialuna sobre los nudillos y los pétalos en el dorso
            c = q(0, .95, .012); se = []
            for i in range(17): t = rad(mz(-112, 112, i/16)); w = .034*math.cos(t/1.32)**.8 + .002; o = d*math.cos(t) + a*math.sin(t); p = c + o*(ha*1.36) - d*ha*.62 + b*.006; se.append(np.array([p + o*w*.55, p + b*w*.42, p - o*w*.75, p - b*w*.42]))
            m.loft(se, lambda u, k, c_, n: mz(ACERO[1], ACERO[0], .8) if k in (0, 3) else acero(u, k, c_, n), 'Metal', jit=.02)
            for i, gr in enumerate((-58, -30, 0, 30, 58)): r = rad(gr); dd = uni(-d*math.cos(r) + a*math.sin(r) + b*.34); placas(m, q(0, .78, .010) + dd*.010, dd, b, .118 - .012*abs(i - 2), .034, .012, .010, 0, (t_('M2'), t_('I0')) if i % 2 == 0 else (t_('T2'), t_('T0')), forma=R.LOTO, g=.011, nervio=True, canto=.006, mat='Metal')
            m.gema(q(0, .78, .024), b, .026, .020, W1, 'LuzM', n=8, arriba=d); m.pieza('Aros' + l, (0, 0, 0), G.NOMBRE)
            for i, t in enumerate((.46, .57, .68, .79, .90)):                                                               # los cinco aros de hierro de los maestros, acá de oro
                h = an(t, .046); h2 = [.5*(h[j] + h[(j + 1) % N]) for j in range(N)]; m.tubo(list(h) + [h[0]], [.0165]*(N + 1), met if i % 2 == 0 else tn(t_('T2'), t_('T0')), 'Metal', n=7, jit=.02)
            C.de_piel(m, 'Aros' + l)
def G_(n): return t_(n)

# ------------------------------------------------------------------------------ lo que aparece en sus gestos: hojas y fogonazos propios, en los huesos que ya tenía el ladrón
def efectos(m):
    """Las hojitas del viento (de arce y naranjas en él; pétalos de peonía en ella) y el destello de los nudillos."""
    ella = S['ella']; hu = lambda n, h: m.pieza(n, m.piezas[h]['pivote'].copy(), h)
    if ella: F_ = [(0, -.50), (.26, -.20), (.36, .16), (.20, .44), (.05, .36), (0, .42), (-.05, .36), (-.20, .44), (-.36, .16), (-.26, -.20)]
    else: F_ = [(0, -.50), (.07, -.26), (.40, -.30), (.30, -.10), (.52, .10), (.22, .12), (0, .58), (-.22, .12), (-.52, .10), (-.30, -.10), (-.40, -.30), (-.07, -.26)]
    for i in range(6):
        hu(f'HojaM{i}', f'Hoja{i}'); k = .105; c0, c1 = ((t_('M1'), t_('I0')) if i % 2 else (t_('M0'), rgb('#ffffff'))) if ella else ((rgb('#d9541e'), rgb('#ffb347')) if i % 2 else (rgb('#a3341c'), rgb('#f28a2c')))
        P = np.array([V(x*k, .010*math.cos(x*5), y*k) for x, y in F_]); ce = V(0, .016, -.01)
        for a in range(len(P)):
            q = np.array([ce, P[a], P[(a + 1) % len(P)]]); n = uni(np.cross(q[1] - q[0], q[2] - q[0])); co = mz(c0, c1, .35 + .6*(a % 2)); m.cara(q, n, co, 'Hojita'); m.cara(q[::-1], -n, mz(c0, co, .6), 'Hojita')
    for l in 'DI':
        hu('FulgorM' + l, 'Fulgor' + l); m.gema(V(0, 0, 0), Z, .040, .050, W1, 'LunaM', n=6)
        for j in range(10): t = 2*math.pi*j/10; o = V(math.cos(t), math.sin(t), 0); m.mechon(o*.01, o, .165 if j % 2 == 0 else .095, .017, .007, W1, W1, arriba=Z, mat='LunaM' if j % 2 == 0 else 'LuzM', quilla=.6, perfil=((0, 1), (.3, .6), (1, 0)), jit=0, jit_p=0)

# ------------------------------------------------------------------------------ épico y legendario
def epico(m, E, viste):
    en = S['en_hombros']; ella = S['ella']; cr = lambda *a: EV.cristal(m, *a, mat='LuzM')
    def hombros():
        for l, a0 in (('D', 90), ('I', 270)):
            m.pieza('CristalH' + l, m.piezas['Hombrera' + l]['pivote'].copy(), 'Hombrera' + l)
            for i in range(5): a = a0 + (i - 2)*18; p, n = en(a, .80); o = V(math.sin(rad(a)), 0, math.cos(rad(a))); cr(p + n*.040, uni(o*.85 + Y*(.34 + .22*(i % 2))), .150 + .055*(i % 2), .027)
    def corona():
        m.en('Cintillo')
        for l, a, k in ((-46, 60, .8), (-24, 66, 1.0), (24, 66, 1.0), (46, 60, .8)): p = R.casco(l, a + 6, .050); cr(p, uni(uni(p - S['O_casco']) + Y*.7), .118*k, .021*k)
    def filos():
        for l in 'DI':
            W, d, b, a = ejes(l); z = mide(m, l); m.en('Puno' + l)
            for i, x in enumerate((-.6, 0, .6)): cr(W + d*(.36*z['d'][1]) + a*x*.052 + b*(z['b'][1] + .040), uni(b*.8 - d*.7 + a*x*.5), .110 + .03*(i == 1), .019)
    viste(m, 'armadura_monje_epico', hombros); viste(m, 'casco_monje_epico', corona); viste(m, 'arma_monje_epico', filos)
def legendario(m, E, viste):
    """Él: las ocho fases de la luna, de luz, en un anillo a su espalda. Ella: un loto de luz abierto. Los dos: luz en los tobillos y en los puños."""
    ella = S['ella']; c = V(0, 1.350, -.500)
    def atras():
        m.pieza('Halo', c.copy(), 'Torso')
        if not ella:
            for e in (-Z, Z): fases(m, c + e*.006, e, Y, .600, lambda u, k, c_, n: W1, r=.165, luz=W1, mat='LunaM')
            aro(m, c, Z, .600, .0085, W1, 'LuzM', n=48, n2=4); aro(m, c, Z, .455, .0060, W1, 'LunaM', n=40, n2=4)
            for i in range(8): t = 2*math.pi*(i + .5)/8; o = X*math.sin(t) + Y*math.cos(t); EV.cristal(m, c + o*.640, o, .120, .018, 'LuzM')
        else:
            for N_, L, w, fa, mt, r0 in ((12, .440, .092, 0, 'LunaM', .280), (12, .300, .070, .5, 'LuzM', .250)):
                for i in range(N_):
                    t = 2*math.pi*(i + fa)/N_; o = X*math.sin(t) + Y*math.cos(t); s = X*math.cos(t) - Y*math.sin(t); F_ = [c + o*(r0 + L*y) + s*w*x - Z*(.05*y) for y, x in ((0, .30), (.40, .95), (.72, .72), (1, 0), (.72, -.72), (.40, -.95), (0, -.30))]; g = [c + o*(r0 + .05 + (L - .10)*y) + s*(w - .017)*x - Z*(.05*y) for y, x in ((0, .30), (.40, .95), (.72, .72), (1, 0), (.72, -.72), (.40, -.95), (0, -.30))]
                    for a_ in range(7): b_ = (a_ + 1) % 7; pt_ = np.array([F_[a_], F_[b_], g[b_], g[a_]]); [m.cara(p_, uni(m._normal(p_)), W1, mt) for p_ in (pt_, pt_[::-1])]
            aro(m, c, Z, .262, .0080, W1, 'LunaM', n=36, n2=4)
    def corona():
        m.pieza('AuraC', m.piezas['Aureola']['pivote'].copy(), 'Aureola'); h = S['HC'] + V(0, .600, -.060)
        for i in range(9): t = 2*math.pi*i/9; p = h + V(math.cos(t)*.235, .018*math.cos(3*t), math.sin(t)*.235); bola(m, p, .030 if i % 3 == 0 else .021, W1, 'LunaM' if i % 3 == 0 else 'LuzM', n=8)
    def llama(b, d, up, k, n0, sem):
        az = random.Random(sem)
        for i in range(n0): m.mechon(b + up*.012*i, uni(d + up*az.uniform(.1, .9) + np.cross(d, up)*az.uniform(-.5, .5)), .200*k*az.uniform(.8, 1.2), .034*k, .010, W1, W1, arriba=up, dobla=V(0, .35, 0), quilla=.6, mat='LunaM' if i % 2 else 'LuzM', perfil=((0, .6), (.3, 1), (.7, .6), (1, 0)), jit=0, jit_p=0)
    def tobillos():
        for l, sg in (('D', 1), ('I', -1)): m.en('SandaliaM' + l); llama(S['TOBILLO']*V(sg, 1, 1) + V(sg*.080, .020, -.060), uni(V(sg*.5, .3, -.8)), V(0, 1, 0), 1.0, 6, 3)
    def filos():
        for l in 'DI': W, d, b, a = ejes(l); z = mide(m, l); m.en('Puno' + l); [llama(W + d*(z['d'][1]*x) + b*(z['b'][1] + .02), uni(b*.7 - d*.8), a, .70, 3, 5 + i) for i, x in enumerate((.35, .75))]
    viste(m, 'armadura_monje_legendario', atras); viste(m, 'casco_monje_legendario', corona); viste(m, 'zapatos_monje_legendario', tobillos); viste(m, 'arma_monje_legendario', filos)
