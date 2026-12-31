"""El Bobtail japonés que uno ocupa (gato_gato_rubio), él y ella: el cuerpo sin nada puesto. Va encima de negro_cuerpo.py, que va encima de los módulos del Mau y del Esfinge.

Lo de aquí es lo que hace a esta raza:
  - El rabo: un pompón redondo de mechones que se abren como un crisantemo. No hay otra cola así en el juego.
  - Él, dorado y blanco con rayas de atigrado. Ella, tricolor (mi-ke): blanca con manchas doradas y negras, como las gatas de la suerte. De qué es cada punto lo dice que_es(P).
  - Ojos verde jade, orejas anchas y paradas, pómulos altos, cuerpo largo de saltarín. En el pecho y la panza, ningún dibujo.
"""
import math, random
import numpy as np
from scipy.spatial import cKDTree
import negro_cuerpo as N0
import mau_cuerpo as B, mau_pelo as MP, negro_dientes as DI
from raton_ladron import bola
G, E2, C = B.G, B.E2, B.C
G.NOMBRE = 'Bobtail'
from prismas import *
X, Y, Z, S = G.X, G.Y, G.Z, G.S
h_, sm, tono = C.h_, C.sm, C.tono
BL = [rgb(q) for q in ('#ffffff', '#fbf3e6', '#e6d8c6', '#b9a796', '#857468')]                                         # lo blanco: punta de nieve y raíz de perla tibia
NG = [rgb(q) for q in ('#8a7f86', '#544a52', '#332b33', '#1d171d', '#0f0b0f')]                                         # lo negro de ella

# ------------------------------------------------------------------------------ quién: medidas y colores
def sexo(q):
    N0._sexo(q); ella = S['ella']; T = E2.tonos
    T('K', '#fff0c9', '#ffd281', '#f3a940', '#cd7a26', '#8f4c18', '#542a12')
    if not ella:
        T('Q', '#d9822e', '#a85318', '#74330f', '#431c0b'); T('M', '#ff8a68', '#dd342c', '#a71d23', '#6e111a', '#3a0810'); T('T', '#8ea3da', '#45599a', '#2a3768', '#161d3c')
        S.update(HC=V(0, 1.800, .085), HOMBRO=V(.306, 1.312, -.005), CODO=V(.500, 1.060, -.055), MUNECA=V(.626, .812, .075), INGLE=V(.136, .815, -.010), RODILLA=V(.180, .492, .066), TOBILLO=V(.196, .165, -.035), PLANTA=V(.200, .045, .115), brazo=1.08, cabeza=(1.16, 1.11, 1.10), oreja=1.02, ojo=1.16, an=.95, mano=1.18, pata=1.18)
    else:
        T('Q', '#8a7f86', '#4a4048', '#2c242b', '#151014'); T('M', '#d8b0ff', '#9c60e4', '#6e38b0', '#48207a', '#281048'); T('T', '#ffd9ea', '#ff93c0', '#dc5a92', '#872b57')
        S.update(HC=V(0, 1.795, .085), HOMBRO=V(.256, 1.306, -.005), CODO=V(.438, 1.050, -.055), MUNECA=V(.562, .808, .075), INGLE=V(.136, .815, -.010), RODILLA=V(.176, .494, .066), TOBILLO=V(.188, .165, -.035), PLANTA=V(.192, .045, .115), brazo=.92, cabeza=(1.12, 1.08, 1.07), oreja=1.06, ojo=1.23, an=.84, mano=1.06, pata=1.06)
    T('U', '#40353c', '#1d171d', '#0e0a0e'); T('G', '#fff3b8', '#ffcf58', '#d9932c', '#80501a'); T('I', '#ffffff', '#f4ead8', '#cdbda4', '#8f7f6b')
G.sexo = B.sexo = sexo
def materiales(m):
    ella = S['ella']; j = (.02, .10, .04) if not ella else (.02, .10, .07)
    m.material('Iris', j, emis=(.020, .200, .055) if not ella else (.020, .20, .095), fuerza=1.0, rug=.4); m.material('IrisMedio', (.03, .12, .04), emis=(.13, .62, .13) if not ella else (.10, .62, .28), fuerza=1.0, rug=.4); m.material('IrisLuz', (.08, .14, .05), emis=(.60, 1.0, .26) if not ella else (.46, 1.0, .52), fuerza=1.05, rug=.4)
    m.material('OrejaLuz', (.54, .54, .54), emis=(.10, .035, .03), fuerza=1.0, rug=.7); m.material('Pelaje', (.56, .56, .56), rug=.72)
B.materiales = materiales

# ------------------------------------------------------------------------------ de qué es cada punto: 0 dorado, 1 raya (él) o negro (ella), 2 blanco
# ella: (centro, radios, tipo) en las medidas de reposo; +X es su izquierda
MANCHAS_ELLA = (((.215, 2.06, .04), (.185, .26, .26), 0), ((-.215, 2.05, .00), (.200, .28, .25), 1), ((.02, 1.98, -.26), (.17, .17, .17), 0),
                ((.13, 1.24, -.22), (.215, .245, .20), 0), ((-.25, 1.06, -.10), (.150, .170, .17), 1), ((-.36, 1.20, -.03), (.150, .175, .16), 0), ((.475, 1.00, -.03), (.125, .165, .15), 1),
                ((.215, .70, -.07), (.140, .185, .17), 1), ((-.235, .62, .02), (.130, .200, .16), 0))
def que_es(P):
    P = np.atleast_2d(np.asarray(P, float)); f = np.array(S['cabeza']); q = (P - S['HC'])/f; r = np.zeros(len(P), int); y = P[:, 1]
    cab = (y > 1.52) & (np.abs(P[:, 0]) < .60)
    ola = .020*np.sin(P[:, 0]*31 + 1) + .018*np.sin(P[:, 1]*27) + .016*np.sin(P[:, 2]*29 + 2)                          # las orillas no van a compás
    if not S['ella']:
        an = np.degrees(np.abs(np.arctan2(P[:, 0], P[:, 2]))); tr = (np.abs(P[:, 0]) < np.interp(y, (.70, .85, 1.0, 1.35, 1.55), (.12, .22, .26, .26, .26))) & ~cab
        r[tr & (an < np.interp(y, (.70, .95, 1.15, 1.36, 1.55), (30, 40, 46, 54, 74)) + ola*300)] = 2
        ho = q[:, 2] > .02; llama = np.interp(q[:, 1], (-.05, .05, .16, .30), (.110, .060, .040, .012)); r[cab & ho & ((np.abs(q[:, 0]) + ola*.5 < llama) | (q[:, 1] < -.045 + .20*np.clip(.18 - q[:, 2], 0, 1)))] = 2; r[cab & (q[:, 1] < -.14)] = 2
        for sg in (1, -1):
            H, W, K_ = S['HOMBRO']*V(sg, 1, 1), S['MUNECA']*V(sg, 1, 1), S['TOBILLO']*V(sg, 1, 1); c = S['CODO']*V(sg, 1, 1); d = uni(W - c); e = P - W; b = (P[:, 0]*sg > .33) & (y < 1.30) & (y > .60); r[b & ((e @ d) + ola > -.120)] = 2
        r[(y < .335 + ola*1.2)] = 2
    else:
        r[:] = 2; m_ = np.full(len(P), 1.0)
        for c, ra, t in MANCHAS_ELLA: d = np.linalg.norm((P - np.array(c))/np.array(ra), axis=1) + ola*2.2; z = d < m_; r[z] = t; m_[z] = d[z]
        r[cab & (q[:, 2] > .05) & ((np.abs(q[:, 0]) < np.interp(q[:, 1], (-.05, .05, .20, .32), (.30, .070, .040, .010))) | (q[:, 1] < -.050))] = 2; r[cab & (q[:, 1] < -.09)] = 2
    return r
class Manto(B.Manto):
    def en_mancha(s, P):
        t = que_es(P)
        if S['ella']: return np.where(t == 1, .5, 9.0)
        return np.where(t == 2, 9.0, B.Manto.en_mancha(s, P))
def manchas(F, E): M = N0.manchas(F, E); M.__class__ = Manto; return M
B.manchas = manchas
def claro(P, N, g): return que_es(P) == 2
B.claro = claro
def color(tipo, u, k):
    K0, K1, K2, K3, K4, Q0, Q1, Q2, Q3 = (tono(q) for q in ('K0', 'K1', 'K2', 'K3', 'K4', 'Q0', 'Q1', 'Q2', 'Q3'))
    return {0: mz(mz(K4, K3, .7), mz(K2, K1, k), u), 1: mz(Q3, mz(Q2, Q1, k), u), 2: mz(BL[3], mz(BL[1], BL[0], k), u*.75 + .25*k)}[int(tipo)]
B.color = color
def tonos_pelo():
    K0, K1, K2, K3, K4, Q0, Q1, Q2, Q3 = (tono(q) for q in ('K0', 'K1', 'K2', 'K3', 'K4', 'Q0', 'Q1', 'Q2', 'Q3'))
    T = {0: ((mz(K4, K3, .35), mz(K2, K1, .55)), (mz(K4, K3, .7), K1), (K4, mz(K2, K1, .2)), (mz(K4, K3, .5), mz(K1, K0, .35))), 1: ((Q3, Q1), (Q3, mz(Q1, Q0, .5)), (mz(Q3, Q2, .5), Q1)), 2: ((BL[3], BL[0]), (mz(BL[4], BL[3], .5), BL[1]), (mz(BL[3], BL[2], .5), BL[0]))}
    T[3] = T[0]; return lambda k, az: T[k][az.randrange(len(T[k]))]
MP.tonos = tonos_pelo
def pinta(E, P, N, cav, g):
    t = que_es(P); M = S['manto']; e = M.en_mancha(P); k = np.clip(.56 + .26*N[:, 1] + .15*N[:, 2] + np.clip(cav*1.6, -.3, .2), 0, 1); ca = np.isin(g, ('cabeza', 'quijada')); o = np.zeros((len(P), 3)); f = np.array(S['cabeza']); q = (P - S['HC'])/f
    for i in range(len(P)):
        z = t[i] if S['ella'] else 2 if t[i] == 2 else 1 if e[i] < 1 and not (ca[i] and q[i, 2] > .02) else 0; c = color(z, .55 + .25*k[i], k[i])
        if ca[i] and z == 0: c = mz(c, tono('K1'), .40*float(suave((q[i, 2] - .02)/.2)))
        if ca[i] and z == 2: c = mz(c, BL[0], .35)
        o[i] = c
    return o
B.pinta = E2.pinta = pinta
def _rampa(k): k = min(1.0, max(0.0, k)); K = [tono(q) for q in ('K4', 'K3', 'K2', 'K1', 'K0')]; k *= 4; i = min(3, int(k)); return mz(K[i], K[i + 1], k - i)
B._rampa = G.rampa = _rampa
def _piel(c, n, mas=0.0, mancha=1.0):
    t = int(que_es(c)[0]); k = min(1, max(0, .60 + .24*n[1] + .08*n[2] + mas)); return _rampa(k) if t == 0 else mz(BL[2], BL[0], k) if t == 2 else mz(tono('Q2'), tono('Q0'), k)
G.piel = _piel
E2.malva = lambda: (BL[1], .60)

_matas = N0.matas
def matas(m, pieza, P, N, D, L, w, tipo, *a, **k):
    """El color de cada mechón sale de que_es, mirado un poco más abajo de la raíz. En él, las rayas que puso el Mau se quedan solo sobre lo dorado."""
    if pieza in ('Pelaje', 'PeloCabeza', 'Mejillas') or pieza.startswith('PeloPie'):
        P = np.asarray(P, float); D_ = np.asarray(D, float); t = que_es(P + D_/np.maximum(1e-9, np.linalg.norm(D_, axis=1, keepdims=True))*np.broadcast_to(np.asarray(L, float), len(P))[:, None]*.35); tipo = t if S['ella'] else np.where(t == 2, 2, np.where(np.asarray(tipo) == 1, 1, 0))
    return _matas(m, pieza, P, N, D, L, w, tipo, *a, **k)
MP.matas = matas

# ------------------------------------------------------------------------------ el rabo: un pompón
C.N_COLA = 3; C.COLA[:] = [V(0, .812, -.140), V(0, .826, -.215), V(0, .860, -.285), V(0, .905, -.345)]; C.JUNTAS[:] = [C.curva_cola()(i/C.N_COLA) for i in range(C.N_COLA + 1)]
def POM(): return V(0, .912, -.372), (.118 if not S['ella'] else .108)                                                  # centro y radio de donde nacen los mechones
def cola(m, fino=1.0):
    f = C.curva_cola(); nc = C.N_COLA; K = 24; X_ = [f(i/K) for i in range(K + 1)]; Nn = X; M = []; pa = 'Cadera'; az = random.Random(9); ella = S['ella']; col = tonos_pelo(); c0, r0 = POM(); d0 = uni(C.JUNTAS[-1] - C.JUNTAS[0])
    for i in range(nc): pa = m.pieza(f'Cola{i}', C.JUNTAS[i], pa)
    m.pieza('PielCola', (0, 0, 0), G.NOMBRE); r_ = lambda u: float(np.interp(u, (0, .3, .7, 1), (.105, .088, .085, .100)))*(1 if not ella else .92)
    for i, x in enumerate(X_): d = uni(X_[min(K, i + 1)] - X_[max(0, i - 1)]); Sx, Nn = marco(d, Nn); M.append((x, d, Sx, Nn))
    m.loft([ovalo(M[i][0], M[i][2], M[i][3], r_(i/K), r_(i/K), n=14, p=2.05, fase=.5) for i in range(K + 1)], lambda u, j, c, n: color(0 if not ella else 2, .4, .4 + .3*n[1]), 'Pelaje', jit=.02); bola(m, c0, r0*1.04, lambda u, k, c, n: color(0, .3, .4 + .3*n[1]), 'Pelaje', n=14)
    def tp(e):                                                                                                          # él: blanco como nieve, dorado en la base. Ella: mitad negro, mitad dorado
        if not ella: return 0 if e @ d0 < -.05 else 2
        return 1 if e[0]*.9 + e[1]*.35 + .12*math.sin(e[1]*7) > .10 else 0
    n_ = 118; I = np.arange(n_) + .5; y = 1 - 2*I/n_; t = math.pi*(1 + 5**.5)*I; E_ = np.stack([np.cos(t)*np.sqrt(1 - y*y), y, np.sin(t)*np.sqrt(1 - y*y)], 1); E_ = E_[E_ @ d0 > -.72]
    def pompon(pieza, largo, abre):
        """Los mechones salen de la bola y se doblan todos hacia el mismo lado: por eso parece una flor."""
        q = E_ @ d0; D = np.cross(d0, E_)*.55 + E_*1.0 - d0*.25*np.clip(q, 0, 1)[:, None]; D = D - E_*(D*E_).sum(1)[:, None]*.55; _matas(m, pieza, c0 + E_*r0*.90, E_, D + 1e-6, .150*largo*(1 if not ella else .95), .0400, [tp(e) for e in E_], az, col, abre=abre, cae=abre*.86, g=.55, ese=.22)
    m.pieza('PeloCola', (0, 0, 0), G.NOMBRE); esp = .05
    for j, u in enumerate((.06, .34, .62)):
        i = int(u*K); x, d, Sx, N_ = M[i]; n = 11; t = 2*np.pi*(np.arange(n) + .5*(j % 2))/n; e = Sx[None]*np.cos(t)[:, None] + N_[None]*np.sin(t)[:, None]; _matas(m, 'PeloCola', x[None] + e*r_(u)*.92, e, np.tile(d, (n, 1)), .105, .036, [2 if (q[1] < -.5 or ella) else 0 for q in e], az, col, abre=.75, cae=.30, g=.48)
    pompon('PeloCola', 1.0, 1.35)
    for nombre, es in (('Pincel', 1.0), ('PincelE', .002)):
        m.pieza(nombre, C.JUNTAS[-1], f'Cola{nc - 1}', es)
        for i in range(7): t = 2*math.pi*i/7; a_, b_ = marco(d0)[:2]; e = a_*math.cos(t) + b_*math.sin(t); G.E.guedeja(m, c0 + d0*(r0*1.00) + e*.018, uni(d0 + e*.8), uni(d0*.5 + e), e, .120*(1 if es == 1 else 1.3), .032, .016, *((tono('K3'), tono('K1')) if not ella else (tono('Q3'), tono('Q1'))), mat='Pelaje', perfil=((0, .6), (.35, 1), (.72, .70), (1, 0)))
    for i in range(nc): m.pieza(f'ColaE{i}', C.JUNTAS[i], f'Cola{i}', .002)
    pompon(f'ColaE{nc - 1}', 1.45, 2.4)
    for i in range(nc - 1): m.en(f'ColaE{i}'); G.E.guedeja(m, C.JUNTAS[i] + Y*.09, Y, uni(Y - Z), Y, .10, .03, .015, tono('K3'), tono('K1'), mat='Pelaje', perfil=((0, .6), (.35, 1), (1, 0)))
    ar = cKDTree(np.array(X_)); U = np.arange(K + 1)/K
    def pesos(P):
        P = np.asarray(P, float); u = U[ar.query(P)[1]]*nc; u = np.where(np.linalg.norm(P - c0, axis=1) < r0*2.6, np.maximum(u, np.where(np.linalg.norm(P - c0, axis=1) < r0*1.9, nc - .02, 0)), u); W = np.zeros((len(P), nc)); i = np.clip(np.floor(u).astype(int), 0, nc - 1); t = u - i; n = np.arange(len(P)); a = np.where((t < .5) & (i > 0), .5*sm(1 - t/.5), 0.0); b = np.where((t >= .5) & (i < nc - 1), .5*sm((t - .5)/.5), 0.0); W[n, i] = 1 - a - b; W[n, np.maximum(0, i - 1)] += a; W[n, np.minimum(nc - 1, i + 1)] += b; return [f'Cola{k}' for k in range(nc)], W
    m.blandas['PielCola'] = pesos; R = [q for q in MP.REG if q['pz'] == 'PeloCola']; a2 = cKDTree(np.concatenate([q['V'] for q in R])); de = np.repeat(np.arange(len(R)), [len(q['V']) for q in R]); Bc, Wc = pesos(np.array([q['raiz'] for q in R])); m.blandas['PeloCola'] = lambda X_: (Bc, Wc[de[a2.query(X_)[1]]])
    MP.REG[:] = [q for q in MP.REG if q['pz'] != 'PeloCola' and not q['pz'].startswith('ColaE')]
B.cola = cola
MP.mechones = lambda m, F, E: N0._mechones(m, F, E)                                                                     # sin la cresta del gato negro

# ------------------------------------------------------------------------------ orejas y cara
_oreja = N0._oreja
def oreja(m, sg):
    r = _oreja(m, sg); t = 0 if not S['ella'] or sg > 0 else 1
    if t == 1:                                                                                                          # la oreja negra de ella
        for c in m.piezas['OrejaI']['caras']:
            if c[3].split('|')[0] == 'Pelaje': k = float(np.max(c[2])); c[2] = mz(NG[3], NG[1], min(1, max(0, (k - .35)*1.5)))
    return r
B.oreja = oreja
def dibujos_cara(m, F, E):
    """Él: la M suave del atigrado y una raya en cada pómulo. Ella: nada, que las manchas ya la visten; solo el borde del ojo."""
    si = E2.Sitio(F, E); m.pieza('Marcas', (0, 0, 0), G.NOMBRE); ella = S['ella']; k = 1.0 if not ella else .86; col = (tono('Q2'), tono('Q0')) if not ella else (NG[3], NG[2]); T = lambda L, w, pf, K=20: E2.tinta(m, F, si.cara(E2._trazo(L, K)), w*k, pf, col, .0060 if L[0][1] < 60 else .0150, 'Pelaje'); cu = lambda u: min(1, .35 + 3*u)*max(0, 1 - u)**.7; lu = lambda u: math.sin(math.pi*min(1, max(0, .04 + .92*u)))**.7
    for sg in (1, -1):
        T([(sg*57, 7), (sg*68, 8), (sg*80, 4), (sg*92, -6)], .0190 if not ella else .0140, cu)
        if not ella: T([(sg*60, -18), (sg*72, -20), (sg*84, -28)], .0150, cu); T([(sg*12, 45), (sg*15, 56), (sg*20, 68)], .0160, lu, 18); T([(sg*27, 50), (sg*31, 60), (sg*37, 72)], .0140, lu, 18)
    for c in m.piezas['Marcas']['caras']:
        q = c[0].mean(0)
        if q[1] > S['HC'][1] + .22 and q[2] < S['HC'][2] + .06: c[3] = 'Pelaje|sin_casco'
    m.mats.setdefault('Pelaje|sin_casco', m.mats['Pelaje']); C.de_piel(m, 'Marcas', True)
B.dibujos_cara = dibujos_cara
def manos_y_patas(m):
    """Guantes y calcetines de nieve, almohadillas rosadas y garras de marfil."""
    S['garras'], S['almoh'] = set(), set()
    for l in 'DI':
        for n in ('Mano', 'Dedos', 'Puntas', 'Pulgar', 'Pie', 'Garra'):
            for q in m.piezas[n + l]['caras']:
                c = np.asarray(q[2]); a = float(c.max()); n_ = q[1]
                if float(np.abs(c - G.BLANCO).max()) < .16: q[2] = mz(rgb('#c9a98c'), rgb('#fff2de'), min(1, max(0, .4 + .5*n_[1]))); q[3] = 'Pelaje'; S['garras'].add(id(q)); continue
                if c[1] < .64*a and c[0] > .55: q[2] = mz(rgb('#cf7f86'), rgb('#f9c6c4'), min(1, max(0, .5 + .4*n_[1] + .25*n_[2]))); q[3] = 'Pelaje'; S['almoh'].add(id(q)); continue
                q[2] = np.clip(mz(mz(BL[3], BL[2], .7), BL[0], min(1, max(0, .56 + .34*n_[1] + .12*n_[2]))), 0, 1); q[3] = 'Pelaje'
B.manos_y_patas = manos_y_patas
_esqueleto = E2.esqueleto
def esqueleto(m):
    """Las manos salen primero de un color cualquiera: así después se separan bien las garras y las almohadillas."""
    p = G.piel; G.piel = lambda *a, **k: V(.30, .30, .42)
    try: return _esqueleto(m)
    finally: G.piel = p
E2.esqueleto = esqueleto
def bigotes(m):
    """Los del Mau, y los dos de cada ceja más cortos y hacia los lados: derechos para arriba chocaban con la visera del casco."""
    v0 = m.tubo; q = [0]
    def tubo(P, r, *a, **k):
        q[0] += 1
        if (q[0] - 1) % 6 < 4: return v0(P, r, *a, **k)
        P = np.array(P); b = P[0]; sg = 1 if b[0] > 0 else -1; d = P - b; L = .105 if (q[0] - 1) % 6 == 4 else .082; t = np.linspace(0, 1, len(P)); return v0([b + V(sg*L*(.92*x), L*(.50*x - .26*x*x), L*(.62*x - .34*x*x)) for x in t], r, *a, **k)
    m.tubo = tubo
    try: _bigotes(m)
    finally: del m.tubo
_bigotes = B.E2.bigotes; B.E2.bigotes = B.bigotes = bigotes
def colmillos(m, k):
    """Los colmillos, hacia el medio y un poco más cortos: en este hocico blanco y angosto, al abrir la boca colgaban por fuera, sobre la barbilla."""
    for n in ('ColmilloD', 'ColmilloI'):
        C = m.piezas[n]['caras']; P = np.concatenate([np.asarray(c[0], float) for c in C]); y1, cx = P[:, 1].max(), (P[:, 0].min() + P[:, 0].max())/2
        def va(p): p = np.array(p, float); p[:, 0] -= .30*cx; p[:, 1] = y1 + (p[:, 1] - y1)*.85; p[:, 2] -= .012*k; return p
        m.piezas[n]['caras'] = [(va(c[0]),) + tuple(c[1:]) for c in C]
def cuerpo(m, h=.0135, hc=.0095, fino=1.0):
    R = B.cuerpo(m, h, hc, fino); DI.acomoda(m, 1/.78); colmillos(m, 1/.78)
    if S['ella']:                                                                                                       # sus párpados, blancos enteros: una mancha cortada ahí parece maquillaje corrido
        for n in ('ParpadoD', 'ParpadoI', 'ParpadoBD', 'ParpadoBI'):
            for i, q in enumerate(m.piezas[n]['caras']):
                c = np.asarray(q[2], float)
                if c[2] < .62*c[0]: q = list(q); q[2] = mz(BL[3], BL[0], min(1, float(c[0])*.95)); m.piezas[n]['caras'][i] = q
    return R
rayo_de, en_hueso, en_tronco, uniN, pelaje = B.rayo_de, B.en_hueso, B.en_tronco, B.uniN, B.pelaje
