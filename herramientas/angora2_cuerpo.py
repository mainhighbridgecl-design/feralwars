"""El Angora que uno ocupa, él y ella: el cuerpo sin nada puesto. Va encima del gato negro (negro_cuerpo.py: mechón grande del Maine Coon y dientes adentro de la boca),
que va encima del Mau y del Esfinge. Es el segundo diseño: el primero (angora*.py, en cuenta-b) a Rober no le gustó mucho («mejóralo», 30-dic-2026).

Lo de aquí es lo que hace a esta raza:
  - Un ojo de cada color, como los gatos blancos de Ankara: el izquierdo ámbar y el derecho azul. La forma y el tamaño son los del Bobtail («esos son los ojos que me gustan para todos los gatos»).
  - Blanco que se lee: la punta de cada mechón es nieve y la raíz, celeste (él) o rosada (ella). Una vuelta clara y una en sombra, para que no sea una bola blanca.
  - La cola de pluma: la más grande del juego. Mechones de seda que se abren hacia la punta y pasan del blanco al color de cada uno.
  - La gola en punta de corazón, pinceles en las orejas y flecos largos en codos y corvas. La cara queda despejada: ningún pelo tapa los ojos.
"""
import math, random
import numpy as np
from scipy.spatial import cKDTree
import negro_cuerpo as NB, mau_cuerpo as B, mau_pelo as MP
G, E2, C = B.G, B.E2, B.C
G.NOMBRE = 'Angora'
from prismas import *
X, Y, Z, S = G.X, G.Y, G.Z, G.S
h_, sm, tono = C.h_, C.sm, C.tono
NIV = 7
_K = lambda *a: [tono(q) for q in a]
def ss(x): x = np.clip(x, 0, 1); return x*x*(3 - 2*x)

# ------------------------------------------------------------------------------ la cola: nace angosta, da la vuelta por su izquierda y sube como una pluma
C.COLA[:] = [V(0, .812, -.140), V(.030, .690, -.330), V(.170, .560, -.500), V(.420, .560, -.600), V(.640, .740, -.620), V(.735, 1.010, -.590), V(.700, 1.290, -.560), V(.735, 1.520, -.540), V(.860, 1.660, -.520)]
C.JUNTAS[:] = [C.curva_cola()(i/C.N_COLA) for i in range(C.N_COLA + 1)]

def sexo(q):
    NB._sexo(q); ella = S['ella']; T = E2.tonos
    if not ella:                                                                                                       # nieve con sombra celeste
        T('K', '#ffffff', '#f6faff', '#dbe7f8', '#aac0e3', '#7890be', '#55699a'); T('Q', '#dcecff', '#a6cdf8', '#74a5e2', '#5382c4'); T('M', '#7fb2ff', '#2f6fe0', '#1d469e', '#132e6b', '#0b1b42'); T('T', '#8ff0e6', '#2fbfc0', '#157f8c', '#0c4a56')
        S.update(HC=V(0, 1.800, .085), HOMBRO=V(.290, 1.314, -.005), CODO=V(.484, 1.060, -.055), MUNECA=V(.610, .812, .075), INGLE=V(.132, .820, -.010), RODILLA=V(.176, .495, .066), TOBILLO=V(.192, .165, -.035), PLANTA=V(.196, .045, .115), brazo=1.02, cabeza=(1.15, 1.10, 1.10), oreja=1.18, ojo=1.16, an=.94, mano=1.16, pata=1.16)
    else:                                                                                                              # nieve con sombra rosada
        T('K', '#ffffff', '#fff8fa', '#fde5ec', '#ecbfd0', '#c290ac', '#8c6486'); T('Q', '#ffe4ed', '#ffb9d1', '#f088ae', '#c6608c'); T('M', '#ffc2dc', '#f86fae', '#c93d86', '#86265e', '#4b1438'); T('T', '#a6f4e4', '#45cdb8', '#208f86', '#125250')
        S.update(HC=V(0, 1.795, .085), HOMBRO=V(.248, 1.308, -.005), CODO=V(.428, 1.052, -.055), MUNECA=V(.554, .808, .075), INGLE=V(.133, .820, -.010), RODILLA=V(.174, .497, .066), TOBILLO=V(.186, .165, -.035), PLANTA=V(.190, .045, .115), brazo=.88, cabeza=(1.10, 1.07, 1.06), oreja=1.20, ojo=1.23, an=.82, mano=1.05, pata=1.05)
    T('U', '#4a4a62', '#23233a', '#0d0d1a') if not ella else T('U', '#5e3f56', '#341f33', '#140b16'); T('G', '#fff3b8', '#ffcf58', '#d9932c', '#80501a'); T('I', '#ffffff', '#f6ead2', '#d3bf9c', '#957f5e')
G.sexo = B.sexo = sexo
def materiales(m):
    """Los ojos de Ankara: Iris…, ámbar (su izquierda); IrisB…, azul (su derecha)."""
    A = lambda n, b, e, f=1.0: m.material(n, b, emis=e, fuerza=f, rug=.4)
    A('Iris', (.10, .04, .00), (.46, .13, .004)); A('IrisMedio', (.12, .08, .00), (.98, .50, .03)); A('IrisLuz', (.14, .12, .02), (1.0, .88, .26), 1.05)
    A('IrisB', (.01, .03, .10), (.010, .080, .52)); A('IrisBMedio', (.02, .08, .14), (.045, .38, 1.0)); A('IrisBLuz', (.08, .12, .14), (.36, .88, 1.0), 1.05)
    m.material('OrejaLuz', (.54, .54, .54), emis=(.10, .035, .035), fuerza=1.0, rug=.7); m.material('Pelaje', (.56, .56, .56), rug=.8)
B.materiales = materiales
G.LUCES = tuple(G.LUCES) + ('IrisB', 'IrisBMedio', 'IrisBLuz')
_ojo = C.ojo
def ojo(m, sg):
    r = _ojo(m, sg)
    if sg < 0:
        for c in m.piezas['OjoI']['caras']:
            b = c[3].split('|')[0]
            if b.startswith('Iris') and not b.startswith('IrisB'): c[3] = 'IrisB' + b[4:]
    return r
C.ojo = ojo

# ------------------------------------------------------------------------------ el color: blanco, con el tono de cada uno solo en las puntas de la cola
def manchas(F, E): M = B.Manto(F, E); [M.ovalo(V(0, -9 - i, 0), Y, X, .01, .01) for i in range(3)]; return M.cierra()          # no hay dibujo
B.manchas = manchas
def claro(P, N, g):
    P, g = np.asarray(P, float), np.asarray(g); an = np.degrees(np.abs(np.arctan2(P[:, 0], P[:, 2]))); y = P[:, 1]; f = np.array(S['cabeza']); q = (P - S['HC'])/f
    r = np.isin(g, ('tronco', 'cuello')) & (an < np.interp(y, (.76, .95, 1.15, 1.36, 1.50), (30, 44, 52, 60, 70))); return r | (np.isin(g, ('cabeza', 'quijada')) & (q[:, 2] > .02))
B.claro = claro
def color(tipo, u, k):
    K0, K1, K2, K3, K4, Q0, Q1, Q2 = _K('K0', 'K1', 'K2', 'K3', 'K4', 'Q0', 'Q1', 'Q2')
    if tipo >= 100: return mz(color(0, u, k), mz(mz(Q2, Q1, .4), mz(Q1, Q0, k), u), (tipo - 100)/NIV)
    return {0: mz(mz(K3, K2, .45), mz(K1, K0, k), u), 1: mz(mz(K4, K3, .5), mz(K2, K1, k), u), 2: mz(mz(K2, K1, .55), K0, u*.6 + .4*k)}[int(tipo)]
B.color = color
def tonos_pelo():
    """Tipo 0, nieve; 1, la vuelta en sombra; 2, la pechera; de 100 a 107, cada vez más del color de la punta de la cola."""
    K0, K1, K2, K3, K4, K5, Q0, Q1, Q2, Q3 = _K('K0', 'K1', 'K2', 'K3', 'K4', 'K5', 'Q0', 'Q1', 'Q2', 'Q3')
    T = {0: ((mz(K3, K2, .15), mz(K1, K0, .6)), (mz(K4, K3, .75), K1), (mz(K3, K2, .4), K0)), 1: ((mz(K4, K3, .35), mz(K2, K1, .50)), (mz(K4, K3, .10), mz(K2, K1, .25)), (mz(K4, K3, .55), mz(K2, K1, .8))), 2: ((mz(K3, K2, .55), K0), (mz(K3, K2, .85), K0), (mz(K3, K2, .3), mz(K1, K0, .7))),
         3: ((mz(K2, K1, .35), K0), (mz(K2, K1, .7), K0), (mz(K3, K2, .9), mz(K1, K0, .6))), 4: ((mz(K2, K1, .10), K0), (mz(K2, K1, .45), K0), (mz(K3, K2, .7), K1))}          # 3, la gola y la cola: casi pura nieve; 4, la cabeza
    Qs = ((mz(Q2, Q1, .45), mz(Q1, Q0, .30)), (mz(Q2, Q1, .8), mz(Q1, Q0, .85)), (mz(Q2, Q1, .25), mz(Q1, Q0, .1)))
    def f(k, az):
        if k < 100: return T[k][az.randrange(3)]
        v = (k - 100)/NIV; a, b = T[3][az.randrange(3)], Qs[az.randrange(3)]; return mz(a[0], b[0], min(1, v*1.1)), mz(a[1], b[1], v)
    return f
MP.tonos = NB.tonos_pelo = tonos_pelo
def pinta(E, P, N, cav, g):
    P = np.asarray(P, float); g = np.asarray(g); cl = claro(P, N, g); k = np.clip(.60 + .26*N[:, 1] + .14*N[:, 2] + np.clip(cav*1.6, -.3, .2), 0, 1); o = np.zeros((len(P), 3))
    for i in range(len(P)): o[i] = color(2 if cl[i] else 0, .62 + .28*k[i], k[i])
    return o
B.pinta = E2.pinta = pinta
def _rampa(k): k = min(1.0, max(0.0, k)); K = _K('K4', 'K3', 'K2', 'K1', 'K0'); k *= 4; i = min(3, int(k)); return mz(K[i], K[i + 1], k - i)
B._rampa = G.rampa = _rampa
G.piel = lambda c, n, mas=0.0, mancha=1.0: _rampa(.76 + .20*n[1] + .07*n[2] + mas)
E2.malva = lambda: (tono('K1'), .60)

# ------------------------------------------------------------------------------ el pelo: las mismas vueltas trabadas de siempre, una clara y una en sombra, y lo largo donde es seda
_matas = NB._matas; GRANDE = dict(Pelaje=(1.18, 1.22), PeloCabeza=(1.02, 1.14), Mejillas=(1.42, 1.18))
def matas(m, pieza, P, N, D, L, w, tipo, *a, **k):
    P = np.asarray(P, float); q = GRANDE.get(pieza, (1.0, 1.0)); L = np.broadcast_to(np.asarray(L, float), len(P))*q[0]; w = np.asarray(w, float)*q[1]; t = np.array(np.broadcast_to(np.asarray(tipo), len(P)))
    if pieza == 'Pelaje' and len(P):
        N_ = np.asarray(N, float); fila = np.round(P[:, 1]/.0655).astype(int); tr = np.abs(P[:, 0]) < .30; t = np.where(t == 2, 2, np.where(((fila % 2 == 0) & tr) | (N_[:, 1] < -.35), 1, 0))
        for sg in (1, -1):                                                                                              # los flecos: atrás del codo y de la corva, el doble de largo
            Co, W_, R_, I_ = (S[z]*V(sg, 1, 1) for z in ('CODO', 'MUNECA', 'RODILLA', 'INGLE')); at = np.clip(-N_[:, 2] - .15, 0, 1)
            L = L*(1 + .55*at*np.exp(-(np.linalg.norm(P - Co, axis=1)/.16)**2) + .55*at*np.exp(-(np.linalg.norm(P - (R_ + (I_ - R_)*.25), axis=1)/.19)**2))
    if pieza == 'PeloCabeza' and len(P): t = np.where(np.arange(len(P)) % 6 == 0, 1, 4)
    if pieza == 'Mejillas' and len(P): t = np.where(np.arange(len(P)) % 4 == 0, 1, 2)
    return _matas(m, pieza, P, N, D, L, w, t, *a, **k)
MP.matas = matas
B.mechoncitos = (lambda f: lambda m, F, P, N, D, L, w, tipo, *a, **k: f(m, F, P, N, D, L, w, np.where(np.asarray(tipo) == 1, 0, tipo), *a, **k))(B.mechoncitos)

def gola(m, F, E):
    """La gola: cuatro vueltas largas que nacen bajo la quijada y se juntan adelante en punta de corazón. Atrás cae sobre los hombros como una melena."""
    az = random.Random(31); col = tonos_pelo(); k = 1.0 if not S['ella'] else .90; m.pieza('Gola', (0, 0, 0), G.NOMBRE)
    for j, (y, n, L0, L1, ab, ca) in enumerate(((1.590, 17, .230, .240, 1.10, .46), (1.530, 19, .310, .290, 1.25, .60), (1.470, 21, .400, .320, 1.25, .62), (1.400, 21, .470, .310, 1.10, .48))):
        a = 360*(np.arange(n) + .5*(j % 2) + np.array([az.uniform(-.08, .08) for _ in range(n)]))/n; fr = np.cos(np.radians(a)); P, N = B.en_tronco(F, np.full(n, y), a); N = N*V(1, .30, 1); N /= np.linalg.norm(N, axis=1, keepdims=True); si = (F.base(P, solo=('cabeza', 'quijada')) < -.055)
        ce = np.clip(fr, 0, 1)**3; L = (L1 + (L0 - L1)*ce)*(1 - .16*np.abs(np.sin(np.radians(a)))**2); D = np.tile(-Y, (n, 1)) + X*(-np.sin(np.radians(a))*.85*np.clip(fr, 0, 1))[:, None]
        g = np.array(['cuello']*n); ti = np.full(n, 3); v = ~si; _matas(m, 'Gola', P[v], N[v], D[v], L[v]*k, .066*k, ti[v], az, col, [('' if j < 2 else 'sin_armadura')]*int(v.sum()), abre=ab, cae=ca*(1 - .45*ce[v]), g=.46, ese=.20, desv=.10)
    MP.pega(m, 'Gola')
def gola_vestida(m, E):
    """Con la túnica puesta, la gola no desaparece: se derrama por encima del cuello de oro."""
    F = S['F2']; az = random.Random(33); col = tonos_pelo(); k = 1.0 if not S['ella'] else .92; m.pieza('GolaV', (0, 0, 0), G.NOMBRE)
    for j, (y, n, L0, L1, ab, ca) in enumerate(((1.585, 16, .225, .200, 1.75, .85), (1.548, 19, .285, .235, 2.10, .80), (1.512, 19, .335, .250, 2.30, .74))):
        a = 360*(np.arange(n) + .5*(j % 2) + np.array([az.uniform(-.08, .08) for _ in range(n)]))/n; fr = np.clip(np.cos(np.radians(a)), 0, 1); P, N = B.en_tronco(F, np.full(n, y), a); N = N*V(1, .15, 1); N /= np.linalg.norm(N, axis=1, keepdims=True); v = ~(F.base(P, solo=('cabeza', 'quijada')) < -.075)
        L = L1 + (L0 - L1)*fr**3; D = np.tile(-Y, (n, 1)) + X*(-np.sin(np.radians(a))*.55*fr)[:, None]; _matas(m, 'GolaV', P[v], N[v], D[v], L[v]*k, .062*k, np.full(int(v.sum()), 3), az, col, ['con_armadura']*int(v.sum()), abre=ab, cae=ca, g=.46, ese=.20, desv=.10)
    MP.pega(m, 'GolaV')
def _mechones(m, F, E): NB._mechones(m, F, E); gola(m, F, E); pinceles(m)
MP.mechones = _mechones
def pinceles(m):
    """Los pinceles de las orejas: tres mechones de seda en la punta."""
    k = 1.0 if not S['ella'] else .92; K0, K2, Q1, Q2 = _K('K0', 'K2', 'Q1', 'Q2')
    for l, sg in (('D', 1), ('I', -1)):
        f, U, N, W_ = S['borde_' + l]; m.en('Oreja' + l)
        for x, L, a in ((0, .150, 0), (.25, .110, .28), (-.25, .110, -.24)): p = f(.93, x, .004); G.E.guedeja(m, p, uni(U + W_*a*.4), uni(U*.8 + W_*(a + .25*1) - N*.25), N, L*k, .021, .012, Q2, mz(Q1, K0, .35), mat='Pelaje', ese=.22, perfil=((0, .6), (.35, 1), (.72, .62), (1, 0)))

# ------------------------------------------------------------------------------ la cola de pluma
def radio_cola(u): return (1.0 if not S['ella'] else .94)*float(np.interp(u, (0, .06, .20, .55, .85, 1), (.098, .084, .078, .088, .078, .040)))
B.radio_cola = radio_cola
def cola(m, fino=1.0):
    f = C.curva_cola(); nc = C.N_COLA; K = 96; X_ = [f(i/K) for i in range(K + 1)]; N = Z; M = []; pa = 'Cadera'; az = random.Random(9); ella = S['ella']; ke = 1.0 if not ella else .95
    for i in range(nc): pa = m.pieza(f'Cola{i}', C.JUNTAS[i], pa)
    m.pieza('PielCola', (0, 0, 0), G.NOMBRE)
    for i, x in enumerate(X_): d = uni(X_[min(K, i + 1)] - X_[max(0, i - 1)]); Sx, N = marco(d, N); M.append((x, d, Sx, N))
    v_ = lambda u: float(ss((u - .52)/.50)); m.loft([ovalo(M[i][0], M[i][2], M[i][3], radio_cola(i/K)*.94, radio_cola(i/K)*.94, n=14, p=2.05, fase=.5) for i in range(K + 1)], lambda u, j, c, n: color(100 + v_(u)*NIV, .25, .3 + .3*n[1]), 'Pelaje', jit=.02)
    def sitio(u): x = min(K - 1e-6, max(0, u*K)); i = int(x); a = x - i; return tuple(mz(M[i][q], M[i + 1][q], a) for q in range(4))
    LT = float(sum(np.linalg.norm(b - a) for a, b in zip(X_[:-1], X_[1:]))); col = tonos_pelo(); esp = .0600
    LA = lambda u: float(np.interp(u, (0, .10, .30, .55, .78, .92, 1), (.120, .170, .270, .370, .390, .340, .270)))*ke; AB = lambda u: float(np.interp(u, (0, .2, .5, .85, 1), (.80, 1.15, 1.45, 1.30, .80))); CA = lambda u: float(np.interp(u, (0, .2, .5, .85, 1), (.16, .24, .34, .28, .12)))
    def filas(alza, largo, pieza):
        """Vueltas trabadas, cada vez más largas y más abiertas: hacia la punta se despliega como una pluma de avestruz."""
        for j, u in enumerate(np.arange(.012, .990, esp/LT)):
            x, d, Sx, N_ = sitio(u); r = radio_cola(u); w = .0540*float(np.interp(u, (0, .25, .6, 1), (.80, 1.02, 1.30, 1.10)))*ke; n = max(8, int(round(2*math.pi*r/(w*.98)))); t = 2*np.pi*(np.arange(n) + .5*(j % 2))/n; e = Sx[None]*np.cos(t)[:, None] + N_[None]*np.sin(t)[:, None]; v = v_(min(1, u + .05)); L = LA(u)*largo*np.array([az.uniform(.88, 1.12) for _ in range(n)])
            ti = [100 + int(round(v*NIV)) if v > .04 else 3 for q in e]; _matas(m, pieza(u), x[None] + e*r*.90, e, np.tile(d, (n, 1)) - Y*.30*(np.clip(e[:, 1:2], -1, .2) + 1)*(d[1] < .8)*(1 - alza), L*(1 + .22*np.clip(-e[:, 1], 0, 1)), w, ti, az, col, abre=AB(u)*(1 + alza), cae=CA(u)*(1 + alza*1.4), g=.42, ese=.30)
    m.pieza('PeloCola', (0, 0, 0), G.NOMBRE); filas(0.0, 1.0, lambda u: 'PeloCola')
    x, d, Sx, N_ = M[-1]; Q0, Q1, Q2, Q3 = _K('Q0', 'Q1', 'Q2', 'Q3')
    for nombre, abre, lar in (('Pincel', 1.0, 1.0), ('PincelE', 1.9, 1.15)):
        m.pieza(nombre, C.JUNTAS[-1] - d*.03, f'Cola{nc - 1}', 1.0 if abre == 1 else .002)
        for j, (n_, ab, L_, w) in enumerate(((10, .62, .230, .046), (7, .34, .285, .046), (4, .10, .320, .042))):
            for i in range(n_): t = 2*math.pi*(i + .5*(j % 2))/n_; e = Sx*math.cos(t) + N_*math.sin(t); G.E.guedeja(m, x - d*(.050 - .014*j) + e*.020, uni(d + e*ab*1.4*abre), uni(d - e*ab*(.30 if abre == 1 else -.5) + Y*.10), e, L_*lar*ke*az.uniform(.92, 1.08), w, w*.42, mz(Q3, Q2, .5), mz(Q1, Q0, .2 + .25*j), mat='Pelaje', perfil=((0, .6), (.35, 1), (.72, .70), (1, 0)))
    for i in range(nc): m.pieza(f'ColaE{i}', C.JUNTAS[i], f'Cola{i}', .002)
    filas(.75, 1.10, lambda u: f'ColaE{min(nc - 1, int(u*nc))}')
    ar = cKDTree(np.array(X_)); U = np.arange(K + 1)/K
    def pesos(P):
        u = U[ar.query(P)[1]]*nc; W = np.zeros((len(P), nc)); i = np.clip(np.floor(u).astype(int), 0, nc - 1); t = u - i; n = np.arange(len(P)); a = np.where((t < .5) & (i > 0), .5*sm(1 - t/.5), 0.0); b = np.where((t >= .5) & (i < nc - 1), .5*sm((t - .5)/.5), 0.0); W[n, i] = 1 - a - b; W[n, np.maximum(0, i - 1)] += a; W[n, np.minimum(nc - 1, i + 1)] += b; return [f'Cola{k}' for k in range(nc)], W
    m.blandas['PielCola'] = pesos; R = [q for q in MP.REG if q['pz'] == 'PeloCola']; a2 = cKDTree(np.concatenate([q['V'] for q in R])); de = np.repeat(np.arange(len(R)), [len(q['V']) for q in R]); Bc, Wc = pesos(np.array([q['raiz'] for q in R])); m.blandas['PeloCola'] = lambda X_2: (Bc, Wc[de[a2.query(X_2)[1]]])
    MP.REG[:] = [q for q in MP.REG if q['pz'] not in ('PeloCola',) and not q['pz'].startswith('ColaE')]
B.cola = cola

# ------------------------------------------------------------------------------ orejas, cejas, cara, manos y patas
def oreja(m, sg):
    r = NB._oreja(m, sg); K0, K1, K2, K3, Q1, Q2 = _K('K0', 'K1', 'K2', 'K3', 'Q1', 'Q2'); b0 = S['borde_' + ('D' if sg > 0 else 'I')]; f, U, N, W_ = b0; ba, pu = f(0, 0, 0), f(1, 0, 0); H = float(np.dot(pu - ba, U))
    for c in m.piezas['Oreja' + ('D' if sg > 0 else 'I')]['caras']:
        if c[3].split('|')[0] == 'Pelaje':
            t = float(np.dot(np.asarray(c[0]).mean(0) - ba, U))/H; k = min(1, max(0, .60 + .34*c[1][1] + .16*c[1][2])); c[2] = mz(mz(K3, K0, k), mz(Q2, Q1, k), .80*float(ss((t - .62)/.40)))
    return r
B.oreja = oreja
def ceja(m, sg):
    _ceja(m, sg); Q0, Q1, Q2, K3 = _K('Q0', 'Q1', 'Q2', 'K3')
    for c in m.piezas['Ceja' + ('D' if sg > 0 else 'I')]['caras']: c[2] = mz(mz(_K('K5')[0], _K('K4')[0], .5), mz(_K('K4')[0], K3, .45), min(1, max(0, .30 + .65*c[1][1])))
_ceja = B.ceja; B.ceja = ceja
def dibujos_cara(m, F, E):
    """El rabillo del ojo, que lo alarga. Nada más: la cara va limpia."""
    si = E2.Sitio(F, E); m.pieza('Marcas', (0, 0, 0), G.NOMBRE); k = 1.0 if not S['ella'] else .86; col = (tono('U1'), tono('U0')); cu = lambda u: min(1, .35 + 3*u)*max(0, 1 - u)**.7
    for sg in (1, -1): E2.tinta(m, F, si.cara(E2._trazo([(sg*56, 8), (sg*67, 12), (sg*78, 14)], 18)), .0165*k, cu, col, .0060, 'Pelaje')
    C.de_piel(m, 'Marcas', True)
B.dibujos_cara = dibujos_cara
def manos_y_patas(m):
    K0, K1, K2, K3 = _K('K0', 'K1', 'K2', 'K3')
    for l in 'DI':
        for n in ('Mano', 'Dedos', 'Puntas', 'Pulgar', 'Pie', 'Garra'):
            for q in m.piezas[n + l]['caras']:
                n_ = q[1]; q[3] = 'Pelaje'
                if id(q) in S['garras']: q[2] = mz(rgb('#c9b48c'), rgb('#fff3d6'), min(1, max(0, .5 + .5*n_[1]))); continue
                if id(q) in S['almoh']: q[2] = mz(rgb('#d9818c'), rgb('#ffc4c8'), min(1, max(0, .5 + .4*n_[2]))); continue
                q[2] = np.clip(mz(mz(K3, K2, .55), K0, min(1, max(0, .54 + .36*n_[1] + .12*n_[2]))), 0, 1)
NB.manos_y_patas = manos_y_patas
_esqueleto = E2.esqueleto
def esqueleto(m):
    """Las manos salen primero de un color cualquiera: así se separan bien las garras y las almohadillas de lo blanco."""
    p = G.piel; G.piel = lambda *a, **k: V(.30, .30, .42)
    try: return _esqueleto(m)
    finally: G.piel = p
E2.esqueleto = esqueleto
def bigotes(m):
    """Los del Mau, y los de cada ceja más cortos y hacia los lados: derechos para arriba chocan con lo que lleve en la frente."""
    v0 = m.tubo; q = [0]
    def tubo(P, r, *a, **k):
        q[0] += 1
        if (q[0] - 1) % 6 < 4: return v0(P, r, *a, **k)
        P = np.array(P); b = P[0]; sg = 1 if b[0] > 0 else -1; L = .105 if (q[0] - 1) % 6 == 4 else .082; t = np.linspace(0, 1, len(P)); return v0([b + V(sg*L*(.92*x), L*(.50*x - .26*x*x), L*(.62*x - .34*x*x)) for x in t], r, *a, **k)
    m.tubo = tubo
    try: _bigotes(m)
    finally: del m.tubo
_bigotes = B.E2.bigotes; B.E2.bigotes = B.bigotes = bigotes
def colmillos(m, k):
    """Los colmillos adentro de la boca, como los del Bobtail: hacia el medio, más cortos y más atrás."""
    for n in ('ColmilloD', 'ColmilloI'):
        L = m.piezas[n]['caras']; P = np.concatenate([np.asarray(c[0], float) for c in L]); y1, cx = P[:, 1].max(), (P[:, 0].min() + P[:, 0].max())/2
        def va(p): p = np.array(p, float); p[:, 0] -= .30*cx; p[:, 1] = y1 + (p[:, 1] - y1)*.85; p[:, 2] -= .012*k; return p
        m.piezas[n]['caras'] = [(va(c[0]),) + tuple(c[1:]) for c in L]
def cuerpo(m, h=.0135, hc=.0095, fino=1.0): R = NB.cuerpo(m, h, hc, fino); colmillos(m, 1/.78); return R
