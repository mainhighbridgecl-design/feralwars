"""El Beagle que uno ocupa, él y ella: el cuerpo sin nada puesto. Va encima del Labrador (labrador_cuerpo.py: la cabeza de perro, la nariz, la boca y los párpados), que va encima del gato negro.

Lo de aquí es lo que hace a esta raza:
  - Tricolor: la silla negra en el lomo, el fuego en la cabeza, los hombros y los muslos, y lo blanco en la cara, el pecho, la panza, las manos y los pies. De qué es cada punto lo dice que_es(P).
  - Las orejas: largas, bajas y de punta redonda, oscuras. Le llegan más abajo de la boca.
  - La cola en alto, derecha como una bandera, con la punta blanca: es lo que se ve entre el pasto cuando sigue un rastro.
  - La cara de pena que consigue galletas: la raya blanca que baja por la frente, y los ojos miel con la forma y el tamaño de los del Bobtail.
"""
import inspect, math, random
import numpy as np
import labrador_cuerpo as L_, negro_cuerpo as NB, mau_cuerpo as B, mau_pelo as MP
G, E2, C = B.G, B.E2, B.C
G.NOMBRE = 'Beagle'
from prismas import *
X, Y, Z, S = G.X, G.Y, G.Z, G.S
h_, sm, tono, ss, ac = C.h_, C.sm, C.tono, L_.ss, L_.ac
_K = lambda *a: [tono(q) for q in a]
BL = [rgb(q) for q in ('#ffffff', '#fdf6ea', '#ead9c4', '#bfa78f', '#8d7664')]                                         # lo blanco: punta de nieve y raíz tostada

# ------------------------------------------------------------------------------ la cola: una bandera
COLAS = {'el': ((0, .812, -.140), (-.010, .800, -.300), (-.040, .860, -.470), (-.080, .990, -.620), (-.110, 1.150, -.720), (-.130, 1.320, -.770), (-.125, 1.470, -.760)),
         'ella': ((0, .812, -.140), (-.020, .790, -.300), (-.100, .830, -.460), (-.230, .940, -.570), (-.350, 1.090, -.610), (-.440, 1.260, -.590), (-.470, 1.420, -.530))}          # la de él pasa por el aro del cuerno; la de ella, por el lado de la estrella
def _cola_de(q): C.COLA[:] = [V(*z) for z in COLAS[q]]; C.JUNTAS[:] = [C.curva_cola()(i/C.N_COLA) for i in range(C.N_COLA + 1)]
_cola_de('el')

# ------------------------------------------------------------------------------ quién: medidas y colores
def sexo(q):
    NB._sexo(q); ella = S['ella']; T = E2.tonos; _cola_de('ella' if ella else 'el')
    if not ella:
        T('K', '#ffc98a', '#ef9246', '#c8662a', '#94441b', '#622b13', '#38180c'); T('Q', '#5e5059', '#332b33', '#1e191f', '#0f0c10'); T('M', '#a9d878', '#4f9a48', '#2f6d3a', '#1d4a2c', '#0e2a1a'); T('T', '#ffe08a', '#f0a83a', '#b06a1e', '#5e3510')
        S.update(HC=V(0, 1.790, .066), HOMBRO=V(.306, 1.302, -.005), CODO=V(.498, 1.052, -.055), MUNECA=V(.622, .810, .075), INGLE=V(.138, .805, -.010), RODILLA=V(.182, .486, .064), TOBILLO=V(.198, .165, -.035), PLANTA=V(.202, .045, .115), brazo=1.08, cabeza=(1.10, 1.10, 1.02), oreja=1.0, ojo=1.16, an=.96, mano=1.18, pata=1.18)
    else:
        T('K', '#ffdcb0', '#f6b270', '#dc8748', '#ab5e30', '#784026', '#492616'); T('Q', '#8d6660', '#5e3f3d', '#3f2829', '#241617'); T('M', '#ffdcc6', '#f3ae92', '#dd8a70', '#a85a48', '#5c2c26'); T('T', '#b8fff0', '#3fd2bd', '#1c948b', '#0e5254')
        S.update(HC=V(0, 1.785, .066), HOMBRO=V(.258, 1.300, -.005), CODO=V(.440, 1.046, -.055), MUNECA=V(.564, .806, .075), INGLE=V(.138, .805, -.010), RODILLA=V(.178, .488, .064), TOBILLO=V(.190, .165, -.035), PLANTA=V(.194, .045, .115), brazo=.93, cabeza=(1.06, 1.07, .99), oreja=1.02, ojo=1.23, an=.85, mano=1.07, pata=1.07)
    T('U', '#3a2a28', '#1d1214', '#0c0709'); T('G', '#fff0b0', '#f6bf4e', '#c07f28', '#6e4315'); T('I', '#fffbe9', '#f3e6c8', '#cdb48c', '#8d7752')
G.sexo = B.sexo = L_.sexo = sexo
def materiales(m):
    """Ojos miel: ámbar tostado él, miel clara ella."""
    e = S['ella']; A = lambda n, b, em, f=1.0: m.material(n, b, emis=em, fuerza=f, rug=.4)
    A('Iris', (.10, .035, .00), (.235, .060, .004) if not e else (.25, .080, .010)); A('IrisMedio', (.12, .06, .00), (.74, .255, .016) if not e else (.80, .34, .050)); A('IrisLuz', (.14, .11, .02), (1.0, .560, .100) if not e else (1.0, .68, .20), 1.08)
    m.material('OrejaLuz', (.54, .54, .54), emis=(.070, .026, .020), fuerza=1.0, rug=.7); m.material('Pelaje', (.56, .56, .56), rug=.72)
B.materiales = L_.materiales = materiales

# ------------------------------------------------------------------------------ de qué es cada punto: 0 fuego, 1 negro (chocolate en ella), 2 blanco
def que_es(P):
    P = np.atleast_2d(np.asarray(P, float)); f = np.array(S['cabeza']); q = (P - S['HC'])/f; r = np.zeros(len(P), int); x, y = P[:, 0], P[:, 1]; cab = (y > 1.52) & (np.abs(x) < .60)
    ola = .020*np.sin(x*31 + 1) + .018*np.sin(y*27) + .016*np.sin(P[:, 2]*29 + 2); an = np.degrees(np.abs(np.arctan2(x, P[:, 2] + .01)))
    tr = (np.abs(x) < np.interp(y, (.70, .85, 1.0, 1.30, 1.55), (.13, .235, .275, .262, .30))) & ~cab
    r[tr & (an > np.interp(y, (.80, .90, 1.05, 1.25, 1.40, 1.50, 1.56), (150, 112, 99, 97, 108, 132, 185)) + ola*330)] = 1                                                            # la silla
    r[tr & (an < np.interp(y, (.70, .85, 1.0, 1.2, 1.36, 1.56), (46, 50, 52, 56, 70, 96)) + ola*330)] = 2                                                                              # pecho y panza
    ho = q[:, 2] > .02; raya = np.interp(q[:, 1], (-.06, .02, .10, .20, .30), (.120, .070, .046, .040, .026))                                                                              # la raya de la frente, que se abre al llegar al hocico
    r[cab & ho & (np.abs(q[:, 0]) + ola*.35 < raya)] = 2; r[cab & (q[:, 2] > .205) & (q[:, 1] < .035 - .55*np.clip(.30 - q[:, 2], 0, 1))] = 2; r[cab & (q[:, 1] < -.150 + .10*np.clip(q[:, 2], 0, 1))] = 2
    for sg in (1, -1):
        W, c, H = S['MUNECA']*V(sg, 1, 1), S['CODO']*V(sg, 1, 1), S['HOMBRO']*V(sg, 1, 1); d = uni(W - c); b = (x*sg > .33) & (y < 1.30) & (y > .60); r[b & (((P - W) @ d) + ola > -.200)] = 2                  # los guantes, largos
        r[(x*sg > .04) & (y < .72) & (y > .40) & (x*sg < S['RODILLA'][0] - .045 + ola)] = 2                                                                                                # por dentro del muslo
    r[(y < .455 + ola*1.6) & (P[:, 2] > -.32)] = 2; return r
class Manto(B.Manto):
    def en_mancha(s, P): return np.where(que_es(P) == 1, .5, 9.0)
def manchas(F, E): M = B.Manto(F, E); [M.ovalo(V(0, -9 - i, 0), Y, X, .01, .01) for i in range(3)]; M.cierra(); M.__class__ = Manto; return M
B.manchas = manchas
def claro(P, N, g): return que_es(P) == 2
B.claro = L_.claro = claro
def color(tipo, u, k):
    K0, K1, K2, K3, K4, Q0, Q1, Q2, Q3 = _K('K0', 'K1', 'K2', 'K3', 'K4', 'Q0', 'Q1', 'Q2', 'Q3')
    return {0: mz(mz(K4, K3, .8), mz(K2, K1, k), u), 1: mz(Q3, mz(Q2, Q1, k), u), 2: mz(BL[3], mz(BL[1], BL[0], k), u*.75 + .25*k)}[int(tipo)]
B.color = L_.color = color
def tonos_pelo():
    """0, fuego; 1, la silla; 2, blanco; 5, las orejas; 6, fuego en sombra; 7, blanco con una peca."""
    K0, K1, K2, K3, K4, K5, Q0, Q1, Q2, Q3 = _K('K0', 'K1', 'K2', 'K3', 'K4', 'K5', 'Q0', 'Q1', 'Q2', 'Q3')
    T = {0: ((mz(K4, K3, .35), mz(K2, K1, .55)), (mz(K4, K3, .7), K1), (K4, mz(K2, K1, .2)), (mz(K4, K3, .5), mz(K1, K0, .30))), 1: ((Q3, Q1), (Q3, mz(Q1, Q0, .55)), (mz(Q3, Q2, .5), mz(Q2, Q1, .5))), 2: ((BL[3], BL[0]), (mz(BL[4], BL[3], .5), BL[1]), (mz(BL[3], BL[2], .5), BL[0])),
         5: ((Q3, mz(Q1, Q0, .35)), (mz(Q3, Q2, .6), mz(Q0, K3, .25)), (Q3, Q1)), 6: ((K5, mz(K3, K2, .6)), (K4, K2)), 7: ((BL[4], mz(K1, K0, .5)),)}
    T[3] = T[4] = T[0]; return lambda k, az: T[int(k)][az.randrange(len(T[int(k)]))]
MP.tonos = NB.tonos_pelo = L_.tonos_pelo = tonos_pelo
def pinta(E, P, N, cav, g):
    """La cara va pintada: fuego con la raya y el hocico blancos, unas pecas en los belfos y el párpado más claro."""
    P = np.asarray(P, float); t = que_es(P); k = np.clip(.56 + .28*N[:, 1] + .15*N[:, 2] + np.clip(cav*1.6, -.32, .2), 0, 1); ca = np.isin(g, ('cabeza', 'quijada')); f = np.array(S['cabeza']); q = (P - S['HC'])/f; o = np.zeros((len(P), 3)); K0, K1, K2, K3 = _K('K0', 'K1', 'K2', 'K3'); ella = S['ella']
    po = np.exp(-(((np.abs(q[:, 0]) - .180)/.075)**2 + ((q[:, 1] + .070)/.070)**2 + ((q[:, 2] - .16)/.10)**2)); ce = np.exp(-(((np.abs(q[:, 0]) - .108)/.052)**2 + ((q[:, 1] - .190)/.036)**2))*(q[:, 2] > .05); fr = ss((q[:, 2] - .02)/.2); no = ss((q[:, 1] - .12)/.10)*fr
    for i in range(len(P)):
        c = color(t[i], .55 + .25*k[i], k[i])
        if ca[i] and t[i] == 0: c = mz(c, mz(K2, K1, .4 + .6*k[i]), .55*fr[i]); c = mz(c, mz(K1, K0, k[i]), .55*ce[i]); c = mz(c, K3, .28*no[i]*(1 - ce[i])); c = mz(c, rgb('#ff8f84'), (.42 if ella else .10)*min(1, po[i]))
        if ca[i] and t[i] == 2: c = mz(c, BL[0], .35)
        o[i] = c
    return o
B.pinta = E2.pinta = L_.pinta = pinta
def _rampa(k): k = min(1.0, max(0.0, k)); K = _K('K4', 'K3', 'K2', 'K1', 'K0'); k *= 4; i = min(3, int(k)); return mz(K[i], K[i + 1], k - i)
B._rampa = G.rampa = L_._rampa = _rampa
def _piel(c, n, mas=0.0, mancha=1.0): t = int(que_es(c)[0]); k = min(1, max(0, .56 + .24*n[1] + .08*n[2] + mas)); return _rampa(k) if t != 2 else mz(BL[2], BL[0], k)
G.piel = _piel
E2.malva = lambda: (tono('K1'), .60)

# ------------------------------------------------------------------------------ el pelo: los mechones de siempre, con su color de que_es
_matas = L_._matas; GRANDE = dict(Pelaje=(1.10, 1.10), PeloCabeza=(.72, 1.10), Mejillas=(.80, 1.08)); ACUESTA = dict(Pelaje=(.96, .92), PeloCabeza=(.78, .50), Mejillas=(.75, .8))
def _tipo(P, D, L): D = np.asarray(D, float); return que_es(np.asarray(P, float) + D/np.maximum(1e-9, np.linalg.norm(D, axis=1, keepdims=True))*np.broadcast_to(np.asarray(L, float), len(P))[:, None]*.35)
def matas(m, pieza, P, N, D, L, w, tipo, az, col, ranura=None, **k):
    P = np.asarray(P, float); n = len(P)
    if not n: return
    q = GRANDE.get(pieza, (1.0, 1.0)); L = np.broadcast_to(np.asarray(L, float), n)*q[0]; w = np.broadcast_to(np.asarray(w, float), n)*q[1]; a = ACUESTA.get(pieza, (1, 1)); v = np.ones(n, bool); t = np.array(np.broadcast_to(np.asarray(tipo), n))
    for z, x, d in (('abre', a[0], .62), ('cae', a[1], .20)): k[z] = np.broadcast_to(np.asarray(k.get(z, d), float), n)*x
    if pieza in ('Pelaje', 'PeloCabeza', 'Mejillas') or pieza.startswith('PeloPie'): t = _tipo(P, D, L); t = np.where((t == 0) & (np.asarray(N)[:, 1] < -.35), 6, t)
    if pieza.startswith('PeloPie'): t[:] = 2
    if pieza == 'PeloCabeza':
        f = np.array(S['cabeza']); ad = np.clip(((P - S['HC'])[:, 2]/f[2] + .10)/.18, 0, 1); L = L*(.88 + 1.05*ad) + .018*ad; w = w*(1 + .10*ad); k['abre'] = k['abre'] + .06*ad; c = (np.abs(P - S['HC'])*V(1, 0, 0) + (P - S['HC'])*V(0, 1, 1))/f
        v &= ~((np.abs(c[:, 1] - .110) < .060) & (np.abs(c[:, 2] + .030) < .10) & (c[:, 0] > .19)); v &= ~((c[:, 2] > .13) & (c[:, 1] < .20))
    if pieza == 'Mejillas': c = (P - S['HC'])/np.array(S['cabeza']); v &= c[:, 1] < -.02
    ix = np.where(v)[0]; r = None if ranura is None else [ranura[i] for i in ix]; k = {z: (x[ix] if isinstance(x, np.ndarray) and x.shape == (n,) else x) for z, x in k.items()}
    return _matas(m, pieza, P[ix], np.asarray(N, float)[ix], np.asarray(D, float)[ix], L[ix], w[ix], t[ix], az, col, r, **k)
MP.matas = matas
def _matas_cuello(m, pieza, P, N, D, L, w, tipo, *a, **k):
    """El cuello y las orejas los arma el Labrador; aquí se les pone el color del beagle."""
    if pieza in ('Gola', 'GolaV'): tipo = _tipo(P, D, L) if pieza == 'Gola' else np.full(len(P), 2)
    elif pieza.startswith('Oreja'): tipo = np.full(len(P), 5)
    return _matas(m, pieza, P, N, D, L, w, tipo, *a, **k)
L_._matas = _matas_cuello

# ------------------------------------------------------------------------------ la cola
L_.radio_cola = B.radio_cola = lambda u: (1.0 if not S['ella'] else .90)*float(np.interp(u, (0, .10, .35, .70, .90, 1), (.098, .088, .076, .072, .056, .030)))
_ti = "5 if u > .84 else 1 if j % 2 else 2 if q[1] < -.45 else 0"; _src = inspect.getsource(L_.cola); assert _ti in _src
_ns = dict(vars(L_)); exec(_src.replace(_ti, "2 if u > .70 + .03*(j % 2) else 1 if (q[2] < .30 or u < .06) else 0").replace('mz(Q1, Q0, .4 + .3*j)', 'BL_[0]').replace('w*.45, Q3,', 'w*.45, BL_[2],'), _ns); _ns.update(_matas=_matas, BL_=BL, radio_cola=L_.radio_cola, tonos_pelo=tonos_pelo, color=color)
def cola(m, fino=1.0): _ns.update(radio_cola=L_.radio_cola, tonos_pelo=tonos_pelo, color=lambda t, u, k: color(2, u, k)); return _ns['cola'](m, fino)
B.cola = L_.cola = cola

# ------------------------------------------------------------------------------ las orejas: largas, bajas, de punta redonda
#            cuánto baja: lado, alto, fondo (en medidas de cabeza)
L_.OREJA = ((-.10, .175, .150, -.040), (.0, .232, .164, -.034), (.10, .300, .146, -.018), (.22, .348, .082, -.002), (.42, .372, -.050, .014), (.62, .374, -.165, .028), (.82, .362, -.262, .042), (1.0, .348, -.336, .050))
L_.ANCHO = ((-.10, .062), (.0, .082), (.12, .104), (.26, .124), (.46, .142), (.64, .150), (.78, .140), (.88, .112), (.95, .072), (.985, .036), (1.0, .010))

# ------------------------------------------------------------------------------ las cejas: levantadas hacia la nariz, la cara de pena que consigue galletas
_sc = inspect.getsource(L_.ceja)
for _a, _b in (('[(11, 35), (18, 42), (29, 47), (42, 48), (54, 43), (63, 35)]', '[(13, 48), (20, 51), (31, 50.5), (43, 47), (54, 40.5), (62, 33)]'), ('[(13, 39), (21, 43.5), (32, 46.5), (45, 46), (58, 39)]', '[(14, 47), (22, 50), (33, 50), (45, 46.5), (57, 39)]'), ("mz(_K('M3')[0], _K('M2')[0], .6)", "_K('K4')[0]")): assert _a in _sc; _sc = _sc.replace(_a, _b)
_nc = dict(vars(L_)); exec(_sc, _nc)
def ceja(m, sg): return _nc['ceja'](m, sg)
B.ceja = L_.ceja = ceja

# ------------------------------------------------------------------------------ guantes, calcetines y la orilla del ojo
def manos_y_patas(m):
    for l in 'DI':
        for n in ('Mano', 'Dedos', 'Puntas', 'Pulgar', 'Pie', 'Garra'):
            for q in m.piezas[n + l]['caras']:
                n_ = q[1]; q[3] = 'Pelaje'
                if id(q) in S['garras']: q[2] = mz(rgb('#3a2a28'), rgb('#8a7068'), ac(.35 + .6*n_[1])); continue
                if id(q) in S['almoh']: q[2] = mz(rgb('#3c2426'), rgb('#7a5250'), ac(.5 + .4*n_[2])); continue
                q[2] = np.clip(mz(mz(BL[3], BL[2], .7), BL[0], ac(.54 + .36*n_[1] + .14*n_[2])), 0, 1)
NB.manos_y_patas = L_.manos_y_patas = manos_y_patas
def bigotes(m):
    """Los del Labrador, un poco más cortos."""
    return _big(m)
_big = L_.bigotes; B.E2.bigotes = B.bigotes = bigotes
def cuerpo(m, h=.0135, hc=.0095, fino=1.0): return B.cuerpo(m, h, hc, fino)
gola_vestida = L_.gola_vestida
rayo_de, en_hueso, en_tronco, uniN, pelaje = B.rayo_de, B.en_hueso, B.en_tronco, B.uniN, B.pelaje
