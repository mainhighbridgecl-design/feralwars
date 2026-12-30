"""El Maine Coon con el estilo de los demás gatos (el del Angora de main, que Rober eligió el 30-dic-2026): el cuerpo sin nada puesto, él y ella.
Va encima del gato negro (negro_cuerpo.py), que va encima del Mau y del Esfinge: misma cara, mismas manos, misma piel que se dobla.

Lo que se queda del Maine Coon de siempre, que a Rober le gusta:
  - El más grande de todos: hombros anchos, pecho hondo, brazos y patas gruesas.
  - La melena de león, larga siempre. Él, suelta; ella, con su trenza.
  - Naranjo atigrado con gola crema, guantes y calcetines claros, pinceles negros en las orejas, ojos ámbar, la cicatriz y la oreja mordida.
Lo que toma del estilo nuevo: la cara despejada, los ojos del Bobtail («esos son los ojos que me gustan para todos los gatos») y el mechón en vueltas trabadas.
En el pecho y la panza, ningún dibujo.
"""
import math, random
import numpy as np
from scipy.spatial import cKDTree
import negro_cuerpo as NB, mau_cuerpo as B, mau_pelo as MP, negro_dientes as DI
G, E2, C = B.G, B.E2, B.C
G.NOMBRE = 'Maine_Coon'
from prismas import *
X, Y, Z, S = G.X, G.Y, G.Z, G.S
h_, sm, tono = C.h_, C.sm, C.tono
_K = lambda *a: [tono(q) for q in a]
def ss(x): x = np.clip(x, 0, 1); return x*x*(3 - 2*x)
BL = [rgb(q) for q in ('#fffaf0', '#fcecd2', '#ecd0a6', '#c49c70', '#8c6644')]                                         # lo crema

# ------------------------------------------------------------------------------ la cola: gruesa, da la vuelta por su izquierda y sube
C.COLA[:] = [V(0, .812, -.140), V(.050, .650, -.340), V(.230, .500, -.520), V(.500, .500, -.620), V(.735, .700, -.630), V(.840, .990, -.600), V(.820, 1.290, -.570), V(.850, 1.530, -.550), V(.980, 1.690, -.530)]
C.JUNTAS[:] = [C.curva_cola()(i/C.N_COLA) for i in range(C.N_COLA + 1)]

def sexo(q):
    NB._sexo(q); ella = S['ella']; T = E2.tonos
    if not ella:                                                                                                       # naranjo de fuego, rayas caoba
        T('K', '#ffe0a0', '#ffb347', '#f08322', '#c4570f', '#85310a', '#47180a'); T('Q', '#a8430f', '#76280a', '#491507', '#270b06'); T('M', '#8db8ff', '#3f7be6', '#2450b0', '#15316f', '#0a1a3e'); T('T', '#ff9a7a', '#e2412f', '#a81f24', '#5c0f18')
        S.update(HC=V(0, 1.815, .095), HOMBRO=V(.374, 1.322, -.005), CODO=V(.596, 1.050, -.055), MUNECA=V(.734, .792, .085), INGLE=V(.152, .812, -.010), RODILLA=V(.202, .490, .066), TOBILLO=V(.220, .165, -.035), PLANTA=V(.224, .045, .115), brazo=1.40, cabeza=(1.21, 1.14, 1.14), oreja=1.12, ojo=1.18, an=1.06, mano=1.36, pata=1.36)
    else:                                                                                                              # durazno, rayas canela
        T('K', '#fff0d2', '#ffcf98', '#f8a765', '#dc7a45', '#a34f30', '#602b1c'); T('Q', '#c9683a', '#9c4527', '#69291b', '#3b150f'); T('M', '#ffb9d6', '#f06aa4', '#c13f80', '#7f255a', '#461334'); T('T', '#a8f5e2', '#42ccb4', '#1f8f84', '#125250')
        S.update(HC=V(0, 1.805, .090), HOMBRO=V(.290, 1.312, -.005), CODO=V(.482, 1.050, -.055), MUNECA=V(.612, .803, .078), INGLE=V(.146, .812, -.010), RODILLA=V(.190, .492, .066), TOBILLO=V(.204, .165, -.035), PLANTA=V(.208, .045, .115), brazo=1.06, cabeza=(1.15, 1.10, 1.09), oreja=1.22, ojo=1.24, an=.92, mano=1.18, pata=1.18)
    T('U', '#4a332e', '#241512', '#100807'); T('G', '#fff6c4', '#ffd45c', '#dd952a', '#80501a'); T('I', '#ffffff', '#f7ecd4', '#d8c39d', '#978060')
G.sexo = B.sexo = sexo
def materiales(m):
    """Los ojos ámbar de siempre, con la talla del Bobtail."""
    A = lambda n, b, e, f=1.0: m.material(n, b, emis=e, fuerza=f, rug=.4)
    A('Iris', (.10, .04, .00), (.50, .15, .004)); A('IrisMedio', (.12, .08, .00), (1.0, .54, .03)); A('IrisLuz', (.14, .12, .02), (1.0, .90, .28), 1.05)
    m.material('OrejaLuz', (.54, .54, .54), emis=(.10, .035, .030), fuerza=1.0, rug=.7); m.material('Pelaje', (.56, .56, .56), rug=.8)
B.materiales = materiales

# ------------------------------------------------------------------------------ la forma: el grandote
def cabeza_en(F, k0=.0):
    """La cuña de los demás, con el hocico cuadrado y el mentón fuerte de esta raza."""
    c = S['HC']; f = np.array(S['cabeza']); e = lambda x, y, z, a, b, d, k, h='Cabeza', g='cabeza': F.elip(h, c + np.array((x, y, z))*f, np.array((a, b, d))*f, k, g=g); w = lambda a, b, ra, rb, k, h='Cabeza', g='cabeza': F.cono(h, c + np.array(a)*f, c + np.array(b)*f, ra, rb, k, g=g)
    e(0, .040, -.045, .294, .240, .262, k0); e(0, .060, .085, .246, .176, .190, .10)
    for sg in (1, -1): e(sg*.196, -.040, .088, .124, .090, .122, .080); e(sg*.142, -.102, .040, .116, .084, .130, .07); e(sg*.105, .144, .164, .102, .046, .072, .06)
    w((0, .080, .208), (0, -.020, .318), .084, .070, .07); e(0, -.088, .200, .124, .068, .122, .06)
    for sg in (1, -1): e(sg*.063, -.092, .300, .084, .064, .078, .030)
    M, q = 'Mandibula', 'quijada'
    for sg in (1, -1): w((sg*.092, -.144, .030), (sg*.046, -.172, .218), .070, .056, .045, M, q)
    e(0, -.172, .262, .072, .050, .066, .035, M, q)
def forma():
    F = C.FormaBoca(); el = not S['ella']; H, Co, W, I_, R_, K_ = (S[q] for q in ('HOMBRO', 'CODO', 'MUNECA', 'INGLE', 'RODILLA', 'TOBILLO')); b = S['brazo']; T = lambda c, r, k=.06, h='Torso', **q: F.elip(h, c, r, k, g='tronco', **q)
    if el:                                                                                                              # pecho de león, cintura firme, caderas de tronco
        T((0, 1.200, .004), (.340, .230, .248)); T((0, .995, .024), (.262, .205, .226), .09); T((0, .812, -.020), (.248, .150, .222), .10, 'Cadera'); T((0, 1.350, -.012), (.290, .120, .198), .08)
        for sg in (1, -1): T((sg*.132, 1.258, .122), (.162, .104, .112), .05); T((sg*.172, 1.262, -.152), (.126, .146, .078), .05); T((sg*.258, 1.155, -.018), (.074, .144, .118), .05); F.cono('Torso', (0, 1.480, -.020), (sg*.292, 1.362, -.020), .100, .086, .07, g='tronco')
        F.cono('Cuello', (0, 1.360, .010), (0, 1.650, .055), .182, .170, .07, 'Cabeza', g='cuello')
    else:
        T((0, 1.205, .002), (.232, .206, .192)); T((0, 1.012, .022), (.192, .194, .184), .09); T((0, .815, -.018), (.230, .152, .206), .11, 'Cadera'); T((0, 1.336, -.010), (.190, .100, .152), .08)
        for sg in (1, -1): T((sg*.100, 1.246, .084), (.114, .088, .092), .05); T((sg*.114, 1.258, -.120), (.086, .120, .058), .05); F.cono('Torso', (0, 1.462, -.015), (sg*.226, 1.346, -.015), .076, .066, .07, g='tronco')
        F.cono('Cuello', (0, 1.360, .010), (0, 1.645, .050), .140, .134, .07, 'Cabeza', g='cuello')
    cabeza_en(F, .045)
    for l, sg in (('D', 1), ('I', -1)):
        h, c, w, i, r, k = (q*V(sg, 1, 1) for q in (H, Co, W, I_, R_, K_)); v = uni(w - c); g = 'brazo' + l; q = 1.14 if el else 1.02
        F.elip('Brazo' + l, h + V(sg*.014, -.004, 0), V(.148, .148, .142)*(1.0 if el else .80), .075, g=g); F.cono('Brazo' + l, h, c, .092*b, .070*b, .05, g=g); F.elip('Brazo' + l, h + (c - h)*.48 + Z*.030, V(.072, .112, .072)*b, .04, g=g); F.elip('Brazo' + l, h + (c - h)*.45 - Z*.036, V(.068, .114, .068)*b, .04, g=g)
        F.elip('Antebrazo' + l, c - Z*.018, V(.066, .066, .064)*b, .04, g=g); F.cono('Antebrazo' + l, c, w + v*.02, .072*b, .062*b, .04, g=g); F.elip('Antebrazo' + l, c + (w - c)*.32 + X*sg*.010, V(.086, .112, .084)*b, .04, g=g)
        g = 'pierna' + l; F.elip('Muslo' + l, i + (r - i)*.28 + V(sg*(.024 if el else .034), 0, .010), V(.136 if el else .146, .200, .152)*q, .11, g=g); F.cono('Muslo' + l, i, r, .136*q, .092*q, .06, g=g); F.elip('Muslo' + l, i + (r - i)*.58 + Z*.040, V(.092, .140, .082)*q, .05, g=g)
        F.elip('Canilla' + l, r + Z*.016, V(.090, .080, .084)*q, .04, g=g); F.cono('Canilla' + l, r, k + V(0, -.01, 0), .086*q, .072*q, .05, g=g); F.elip('Canilla' + l, r + (k - r)*.34 - Z*.044, V(.082, .120, .078)*q, .05, g=g); F.cono('Muslo' + l, i + V(sg*.030, .075, .080), i + (r - i)*.62 + V(sg*.020, 0, .078), .055*q, .040*q, .07, g=g)
    q_ = [z for z in F.L if z['g'] == 'quijada']; F.L = [z for z in F.L if z['g'] != 'quijada'] + q_; return F
C.cabeza_en = E2.cabeza_en = B.cabeza_en = cabeza_en; C.forma = B.forma = forma

# ------------------------------------------------------------------------------ de qué es cada punto: 0 naranjo, 1 raya, 2 crema
def que_es(P):
    P = np.atleast_2d(np.asarray(P, float)); f = np.array(S['cabeza']); q = (P - S['HC'])/f; r = np.zeros(len(P), int); y = P[:, 1]; cab = (y > 1.53) & (np.abs(P[:, 0]) < .62)
    ola = .020*np.sin(P[:, 0]*31 + 1) + .018*np.sin(P[:, 1]*27) + .016*np.sin(P[:, 2]*29 + 2); an = np.degrees(np.abs(np.arctan2(P[:, 0], P[:, 2]))); tr = (np.abs(P[:, 0]) < np.interp(y, (.70, .85, 1.0, 1.35, 1.55), (.12, .24, .30, .30, .28))) & ~cab
    r[tr & (an < np.interp(y, (.70, .95, 1.15, 1.36, 1.55), (26, 34, 42, 54, 74)) + ola*300)] = 2
    ax = np.abs(q[:, 0]); lim = np.interp(ax, (0, .10, .16, .20, .26, .32), (-.030, -.030, -.052, -.098, -.150, -.190)) + ola*.35; r[cab & (q[:, 2] > -.02) & (q[:, 1] < lim)] = 2; r[cab & (q[:, 1] < -.175)] = 2                                                                       # hocico y mentón
    r[cab & (q[:, 2] > .10) & (((ax - .118)/.075)**2 + ((q[:, 1] + .030)/.045)**2 < 1)] = 2                                                                # lo claro bajo los ojos
    for sg in (1, -1): W, c = S['MUNECA']*V(sg, 1, 1), S['CODO']*V(sg, 1, 1); d = uni(W - c); b = (P[:, 0]*sg > .36) & (y < 1.30) & (y > .58); r[b & (((P - W) @ d) + ola > -.085)] = 2          # guantes
    r[y < .285 + ola*1.2] = 2                                                                                           # y calcetines
    return r
class Manto(B.Manto):
    def en_mancha(s, P): return np.where(que_es(P) == 2, 9.0, B.Manto.en_mancha(s, P))
def manchas(F, E): M = _manchas(F, E); M.__class__ = Manto; return M
_manchas = B.manchas; B.manchas = manchas
B.claro = lambda P, N, g: que_es(P) == 2
def color(tipo, u, k):
    K0, K1, K2, K3, K4, Q0, Q1, Q2, Q3 = _K('K0', 'K1', 'K2', 'K3', 'K4', 'Q0', 'Q1', 'Q2', 'Q3')
    return {0: mz(mz(K4, K3, .7), mz(K2, K1, k), u), 1: mz(Q3, mz(Q2, Q1, k), u), 2: mz(BL[3], mz(BL[1], BL[0], k), u*.75 + .25*k)}[int(tipo)]
B.color = color
def tonos_pelo():
    """0 naranjo, 1 raya, 2 crema; 3 la melena, 4 su vuelta en sombra, 5 las puntas de miel; 6 lo casi negro de pinceles y punta de la cola."""
    K0, K1, K2, K3, K4, K5, Q0, Q1, Q2, Q3 = _K('K0', 'K1', 'K2', 'K3', 'K4', 'K5', 'Q0', 'Q1', 'Q2', 'Q3')
    T = {0: ((mz(K4, K3, .35), mz(K2, K1, .45)), (mz(K4, K3, .7), mz(K2, K1, .85)), (K4, mz(K2, K1, .15)), (mz(K4, K3, .5), mz(K1, K0, .25))), 1: ((Q3, Q1), (Q3, mz(Q1, Q0, .5)), (mz(Q3, Q2, .5), Q1)), 2: ((BL[3], BL[0]), (mz(BL[4], BL[3], .5), BL[1]), (mz(BL[3], BL[2], .5), BL[0])),
         3: ((K5, mz(K2, K1, .35)), (mz(K5, K4, .6), mz(K2, K1, .75)), (mz(K5, K4, .3), K2)), 4: ((Q3, mz(K4, K3, .55)), (mz(K5, Q3, .5), mz(K4, K3, .95)), (K5, mz(K3, K2, .3))), 5: ((mz(K4, K3, .3), mz(K1, K0, .45)), (K4, K1), (mz(K4, K3, .6), mz(K1, K0, .8))), 6: ((tono('U2'), tono('U1')), (tono('U2'), mz(tono('U1'), tono('U0'), .5)))}
    return lambda k, az: T[k][az.randrange(len(T[k]))]
MP.tonos = NB.tonos_pelo = tonos_pelo
def pinta(E, P, N, cav, g):
    t = que_es(P); M = S['manto']; e = M.en_mancha(P); k = np.clip(.56 + .26*N[:, 1] + .15*N[:, 2] + np.clip(cav*1.6, -.3, .2), 0, 1); ca = np.isin(g, ('cabeza', 'quijada')); o = np.zeros((len(P), 3)); f = np.array(S['cabeza']); q = (P - S['HC'])/f
    for i in range(len(P)):
        z = 2 if t[i] == 2 else 1 if e[i] < 1 and not (ca[i] and q[i, 2] > .02) else 0; c = color(z, .55 + .25*k[i], k[i])
        if ca[i] and z == 0: c = mz(c, tono('K1'), .34*float(suave((q[i, 2] - .02)/.2)))
        if ca[i] and z == 2: c = mz(c, BL[0], .35)
        o[i] = c
    return o
B.pinta = E2.pinta = pinta
def _rampa(k): k = min(1.0, max(0.0, k)); K = _K('K4', 'K3', 'K2', 'K1', 'K0'); k *= 4; i = min(3, int(k)); return mz(K[i], K[i + 1], k - i)
B._rampa = G.rampa = _rampa
def _piel(c, n, mas=0.0, mancha=1.0): t = int(que_es(c)[0]); k = min(1, max(0, .56 + .24*n[1] + .08*n[2] + mas)); return _rampa(k) if t == 0 else mz(BL[2], BL[0], k) if t == 2 else mz(tono('Q2'), tono('Q0'), k)
G.piel = _piel
E2.malva = lambda: (BL[1], .60)

# ------------------------------------------------------------------------------ el pelo
_matas = MP.matas if MP.matas.__module__ == 'mau_pelo' else NB._matas
GRANDE = dict(Pelaje=(1.30, 1.30), PeloCabeza=(1.10, 1.16), Mejillas=(1.20, 1.00), PeloPieD=(1.2, 1.25), PeloPieI=(1.2, 1.25))
def matas(m, pieza, P, N, D, L, w, tipo, *a, **k):
    q = GRANDE.get(pieza, (1.0, 1.0)); P = np.asarray(P, float); L = np.broadcast_to(np.asarray(L, float), len(P))*q[0]
    if pieza in GRANDE and len(P): D_ = np.asarray(D, float); t = que_es(P + D_/np.maximum(1e-9, np.linalg.norm(D_, axis=1, keepdims=True))*L[:, None]*.35); tipo = np.where(t == 2, 2, np.where(np.asarray(tipo) == 1, 1, 0))
    if pieza == 'PeloCabeza': L = L*1.05 + .034; k['g'] = .34
    if pieza == 'Mejillas': tipo = np.where(np.arange(len(P)) % 3 == 0, 4, np.where(np.arange(len(P)) % 3 == 1, 3, 5)); k['g'] = .34
    return _matas(m, pieza, P, N, D, L, np.asarray(w, float)*q[1], tipo, *a, **k)
MP.matas = matas
def _de_cabeza(F, th, fi):
    """Puntos de la cabeza: th, grados desde la nariz; fi, grados alrededor (0 a su izquierda, 90 arriba)."""
    f = np.array(S['cabeza']); O = S['HC'] + V(0, -.005, -.010); a, b = np.radians(np.asarray(th, float)), np.radians(np.asarray(fi, float)); D = np.stack([np.cos(b)*np.sin(a), np.sin(b)*np.sin(a), np.cos(a)], 1); P = B.rayo_de(F, np.tile(O, (len(D), 1)), D*f/np.linalg.norm(D*f, axis=1, keepdims=True), ('cabeza', 'quijada'), .62); return P, F.grad(P, 2e-3, lambda q: F.base(q, solo=('cabeza', 'quijada')))
def melena(m, F, E, vestida=False):
    """La melena de león. Nace detrás de los pómulos (nunca sobre la cara), le hace una corona alrededor y cae: crema adelante, de fuego a los lados y atrás.
    vestida: la que se derrama por encima de la armadura y de la capa. Con ropa o sin ropa, siempre es larga."""
    ella = S['ella']; k = 1.0 if not ella else .90; az = random.Random(31 + vestida); col = tonos_pelo(); u_ = lambda q: q/np.maximum(1e-9, np.linalg.norm(q, axis=1, keepdims=True))
    if not vestida:
        m.pieza('Corona', (0, 0, 0), G.NOMBRE); f = np.array(S['cabeza'])                                                # las vueltas que enmarcan la cara: adelante miel y hacia atrás cada vez más oscuras, como en un león
        for j, (th, n, L0, w, ab, ca, D_, sale, tt) in enumerate(((150, 19, .360, .086, .85, .34, (.30, -.92, -.30), .020, (4, 3, 4)), (138, 23, .420, .090, .95, .44, (.42, -.90, -.24), .050, (4, 3, 4)), (126, 25, .450, .092, 1.05, .52, (.52, -.86, -.18), .072, (4, 3, 3)), (114, 27, .440, .090, 1.10, .58, (.58, -.82, -.12), .080, (3, 4, 3)), (103, 27, .390, .082, 1.15, .60, (.60, -.78, -.06), .068, (3, 5, 4)), (93, 27, .300, .070, 1.15, .60, (.56, -.76, .02), .040, (5, 3, 5)))):
            fi = np.linspace(-232, 52, n) + (5 if j % 2 else -2) + np.array([az.uniform(-2, 2) for _ in range(n)]); P, N = _de_cabeza(F, np.full(n, th), fi); sn, cs = np.sin(np.radians(fi)), np.cos(np.radians(fi)); baja = np.clip(-sn, 0, 1); q = (P - S['HC'])/f
            v = ~((np.abs(q[:, 0]) < .150) & (q[:, 1] < 0)); ore = np.min([np.linalg.norm((P - h_(g*.186, .170, -.030))/f, axis=1) for g in (1, -1)], 0); v &= ore > (.140 if th > 100 else .160)
            sa = sale*k*np.clip(1 - 1.1*np.clip(sn, 0, 1), 0, 1)*(1 if not ella else .8); P = P + N*sa[:, None]                                                          # nacen un poco afuera de la piel: así la melena tiene cuerpo y no son cuatro pelos parados
            D = X*(cs*D_[0])[:, None] + Y*(D_[1] + .40*np.clip(sn, 0, 1))[:, None] + Z*(D_[2] - .50*np.clip(sn, 0, 1))[:, None]; t = np.where((baja > .80) & (th < 125), 2, np.array([tt[(i + j) % 3] for i in range(n)])); L = L0*k*(1 - .22*np.clip(sn, 0, 1))*(1 - .30*(baja > .80))*np.array([az.uniform(.90, 1.14) for _ in range(n)])
            _matas(m, 'Corona', P[v], N[v], D[v], L[v], w*k, t[v], az, col, None, abre=ab*(1 - .25*np.clip(sn, 0, 1))[v], cae=ca*(1 - .35*np.clip(sn, 0, 1))[v], g=.36, ese=.20, desv=.10, hunde=.030)
        for j, (th, n, L) in enumerate(((150, 7, .34), (124, 6, .32), (100, 5, .30))):                                    # la cresta entre las orejas, que cae a la nuca
            fi = np.linspace(66, 114, n); P, N = _de_cabeza(F, np.full(n, th), fi); D = np.tile(-Z*.9 - Y*.30, (n, 1)); _matas(m, 'Corona', P, N, D, L*k, .054*k, [3 if (i + j) % 2 else 4 for i in range(n)], az, col, ['sin_casco' if th < 140 else '']*n, abre=1.15, cae=.46, g=.46, ese=.20, desv=.12)
        copete(m, F, k)
        MP.pega(m, 'Corona', True)
    n_ = 'MelenaV' if vestida else 'Melena'; m.pieza(n_, (0, 0, 0), G.NOMBRE)
    filas = ((1.605, 19, .270, .430, 1.30, .60, .068), (1.550, 21, .350, .500, 1.40, .70, .072), (1.490, 23, .430, .540, 1.35, .66, .074), (1.425, 23, .470, .520, 1.15, .52, .072), (1.355, 21, .450, .460, .95, .40, .068)) if not vestida else ((1.610, 18, .260, .420, 1.85, .92, .068), (1.570, 21, .320, .500, 2.25, .92, .072), (1.530, 22, .360, .560, 2.45, .84, .074))
    for j, (y, n, L0, L1, ab, ca, w) in enumerate(filas):
        a = 360*(np.arange(n) + .5*(j % 2) + np.array([az.uniform(-.09, .09) for _ in range(n)]))/n; fr = np.cos(np.radians(a)); la = np.abs(np.sin(np.radians(a))); P, N = B.en_tronco(F, np.full(n, y), a); N = u_(N*V(1, .25, 1)); P = P + N*((.034 if not vestida else .0)*k*np.clip(1 - np.cos(np.radians(a)), 0, 1))[:, None]; si = F.base(P, solo=('cabeza', 'quijada')) < (-.055 if not vestida else -.075)
        ce = np.clip(fr, 0, 1)**2.2; L = (L1 + (L0 - L1)*ce)*(1 - .10*la**2*(not vestida)); D = np.tile(-Y, (n, 1)) + X*(-np.sin(np.radians(a))*.62*np.clip(fr, 0, 1))[:, None] - Z*(.18*np.clip(-fr, 0, 1))[:, None]
        t = np.where(fr > np.interp(y, (1.35, 1.6), (.62, .50)), 2, np.where((np.arange(n) + j) % 3 == 0, 4, np.where((np.arange(n) + j) % 3 == 1, 3, 5))); v = ~si; r = ['con_armadura' if vestida else '' if j < 2 else 'sin_armadura']*int(v.sum())
        _matas(m, n_, P[v], N[v], D[v], L[v]*k, w*k, t[v], az, col, r, abre=ab, cae=ca*(1 - .42*ce[v]), g=.46, ese=.22, desv=.10)
    MP.pega(m, n_)
TRENZA = [V(.255, 1.640, -.030), V(.345, 1.560, .120), V(.335, 1.450, .275), V(.290, 1.310, .360), V(.265, 1.160, .372), V(.262, 1.020, .350), V(.268, .900, .330)]
def trenza(m):
    """La trenza gorda de ella: nace detrás de la oreja izquierda y le cae por delante del hombro."""
    cl = [(i/(len(TRENZA) - 1), q) for i, q in enumerate(TRENZA)]; K = 15; X_ = [curva(cl, i/K) for i in range(K + 1)]; m.pieza('Trenza', TRENZA[0].copy(), 'Cabeza'); K0, K1, K2, K3, K4, K5, Q3 = _K('K0', 'K1', 'K2', 'K3', 'K4', 'K5', 'Q3'); fr = V(.30, .10, 1)
    for i in range(K):
        d = uni(X_[i + 1] - X_[i]); n = uni(fr - d*np.dot(fr, d)); s = np.cross(n, d); L = float(np.linalg.norm(X_[i + 1] - X_[i])); g = float(np.interp(i/K, (0, .3, .8, 1), (.070, .084, .070, .052)))
        for e in (1, -1):                                                                                               # dos gajos que se cruzan, como espiga
            o = X_[i] + d*L*(.5 if e > 0 else 0); c0, c1 = ((K5, K1), (Q3, K2))[(i + (e > 0)) % 2]; a_ = o + s*e*g*.95 - d*L*.30; b_ = o - s*e*g*.30 + d*L*1.25; dd = uni(b_ - a_); nn = uni(n - dd*np.dot(n, dd)); ss_ = np.cross(nn, dd)
            m.loft([np.array([a_ + (b_ - a_)*t + nn*(.020 + h*g*.62*math.cos(x)) + ss_*h*g*.60*math.sin(x) for x in (2*math.pi*(q + .5)/8 for q in range(8))]) for t, h in ((0, .15), (.18, .80), (.45, 1.0), (.75, .78), (1, .12))], lambda u, k, c, nr, c0=c0, c1=c1: mz(c0, c1, min(1, max(0, .30 + .50*nr[1] + .30*(nr @ n)))), 'Pelaje', jit=.03)
    p = X_[-1]; d = uni(X_[-1] - X_[-2]); a, b = marco(d)[:2]
    q = X_[14]; d_ = uni(X_[15] - X_[13]); a_, b_ = marco(d_)[:2]; m.loft([ovalo(q + d_*h + uni(fr)*.018, a_, b_, .052*k, .052*k, n=12, p=2.1, fase=.5) for h, k in ((-.030, .86), (-.018, 1.10), (.018, 1.10), (.030, .86))], lambda u, k, c, nr: mz(Q3, tono('Q0'), min(1, max(0, .35 + .42*nr[1] + .22*nr[2]))), 'Pelaje', jit=.03)          # amarrada con su mismo pelo: sin nada puesto no lleva nada
    for i in range(9): t = 2*math.pi*i/9; e = a*math.cos(t) + b*math.sin(t); G.E.guedeja(m, p + e*.022 + uni(fr)*.018, uni(d + e*.9), uni(d - e*.25), e, .200 + .03*(i % 2), .034, .016, K4 if i % 2 else Q3, K0 if i % 2 else K1, mat='Pelaje', perfil=((0, .6), (.35, 1), (.72, .66), (1, 0)))
def copete(m, F, k):
    """Él, el mechón rebelde de siempre, que se va para atrás. Ella, la chasquilla peinada hacia su derecha. Ninguno tapa los ojos."""
    ella = S['ella']; c = {3: ('K5', 'K1'), 4: ('Q3', 'K2'), 5: ('K4', 'K0')}; mt = 'Pelaje|sin_casco'; m.mats.setdefault(mt, m.mats['Pelaje'])
    L_ = ((66, 90, .30, .046, (.10, .62, -.60), (.06, .10, -1), 3), (68, 72, .27, .042, (.34, .60, -.55), (.40, .06, -1), 4), (68, 108, .28, .042, (-.30, .60, -.55), (-.34, .08, -1), 5), (80, 82, .33, .046, (.16, .66, -.45), (.12, .16, -1), 5), (80, 100, .31, .046, (-.16, .66, -.45), (-.16, .14, -1), 3), (58, 84, .20, .036, (.06, .50, -.40), (.16, .30, -1), 4)) if not ella else ((66, 62, .34, .050, (-.30, .60, .35), (-1, -.16, -.10), 3), (70, 74, .36, .050, (-.45, .60, .20), (-1, -.28, -.22), 5), (76, 86, .34, .048, (-.60, .52, .05), (-1, -.40, -.34), 4), (62, 80, .29, .044, (-.55, .50, .40), (-1, -.30, -.05), 5), (80, 66, .30, .046, (-.20, .70, -.20), (-.90, .10, -.70), 4), (84, 98, .30, .046, (-.50, .50, -.40), (-.80, -.30, -.70), 3))
    m.en('Corona')
    for th, fi, L, w, d0, d1, t in L_: P, N = _de_cabeza(F, [th], [fi]); n = N[0]; G.E.guedeja(m, P[0] - n*.014, uni(V(*d0) + n*.5), uni(V(*d1)), n, L*k, w, w*.46, *(tono(z) for z in c[t]), mat=mt, ese=.22, perfil=((0, .6), (.15, .9), (.36, 1), (.62, .78), (.84, .40), (1, 0)))
def _mechones(m, F, E):
    NB._mechones(m, F, E); melena(m, F, E); pinceles(m)
    if S['ella']: trenza(m)
MP.mechones = _mechones
def pinceles(m):
    """Los pinceles negros de las orejas, de lince."""
    k = 1.0 if not S['ella'] else .96; U0, U1, U2, K3 = _K('U0', 'U1', 'U2', 'K3')
    for l, sg in (('D', 1), ('I', -1)):
        f, U, N, W_ = S['borde_' + l]; m.en('Oreja' + l)
        for t0, x0, L, de in ((-.14, -.30, .25, .40), (-.12, -.44, .27, .34), (-.07, -.56, .28, .28), (.00, -.62, .27, .20), (.07, -.66, .25, .12), (.14, -.69, .22, .05), (.21, -.70, .18, .0), (-.15, -.08, .22, .30), (-.14, .14, .20, .24)): x = x0*sg; p = f(t0, x, .008); G.E.guedeja(m, p, uni(U*.55 + W_*sg*.60 + N*.60), uni(U*1.0 + W_*sg*de + N*.10), N, L*k, .0190, .0070, mz(BL[1], BL[0], .3), rgb('#fffaf0'), mat='Pelaje', ese=.24, perfil=((0, .7), (.35, 1), (.72, .60), (1, 0)))          # la pelusa crema, que se asoma
        for x, L, a in ((0, .235, 0), (.28, .165, .26), (-.28, .165, -.22), (.0, .190, .12)): p = f(.90, x, .004); G.E.guedeja(m, p, uni(U + W_*a*.4), uni(U*.8 + W_*(a + .30) - N*.35), N, L*k, .026, .015, U2, mz(U1, U0, .45), mat='Pelaje', ese=.24, perfil=((0, .6), (.35, 1), (.72, .62), (1, 0)))

# ------------------------------------------------------------------------------ la cola: un plumero anillado
def radio_cola(u): return (1.0 if not S['ella'] else .90)*float(np.interp(u, (0, .06, .20, .55, .85, 1), (.112, .100, .096, .104, .092, .046)))
B.radio_cola = radio_cola
def _tipo_cola(u): return (6 if not S['ella'] else 2) if u > .875 else 1 if u > .10 and ((u - .10)*7.1) % 1 < .40 else 0
def cola(m, fino=1.0):
    f = C.curva_cola(); nc = C.N_COLA; K = 96; X_ = [f(i/K) for i in range(K + 1)]; N = Z; M = []; pa = 'Cadera'; az = random.Random(9); ella = S['ella']; ke = 1.0 if not ella else .92; col = tonos_pelo()
    for i in range(nc): pa = m.pieza(f'Cola{i}', C.JUNTAS[i], pa)
    m.pieza('PielCola', (0, 0, 0), G.NOMBRE); ct = lambda u, k: (mz(tono('U2'), tono('U1'), k) if _tipo_cola(u) == 6 else color(min(2, _tipo_cola(u)), .3, k))
    for i, x in enumerate(X_): d = uni(X_[min(K, i + 1)] - X_[max(0, i - 1)]); Sx, N = marco(d, N); M.append((x, d, Sx, N))
    m.loft([ovalo(M[i][0], M[i][2], M[i][3], radio_cola(i/K)*.94, radio_cola(i/K)*.94, n=14, p=2.05, fase=.5) for i in range(K + 1)], lambda u, j, c, n: ct(u, .3 + .3*n[1]), 'Pelaje', jit=.02)
    def sitio(u): x = min(K - 1e-6, max(0, u*K)); i = int(x); a = x - i; return tuple(mz(M[i][q], M[i + 1][q], a) for q in range(4))
    LT = float(sum(np.linalg.norm(b - a) for a, b in zip(X_[:-1], X_[1:]))); esp = .0640
    LA = lambda u: float(np.interp(u, (0, .10, .30, .55, .78, .92, 1), (.130, .190, .290, .360, .370, .320, .250)))*ke; AB = lambda u: float(np.interp(u, (0, .2, .5, .85, 1), (.80, 1.15, 1.45, 1.30, .80))); CA = lambda u: float(np.interp(u, (0, .2, .5, .85, 1), (.18, .28, .38, .32, .14)))
    def filas(alza, largo, pieza):
        for j, u in enumerate(np.arange(.012, .990, esp/LT)):
            x, d, Sx, N_ = sitio(u); r = radio_cola(u); w = .0600*float(np.interp(u, (0, .25, .6, 1), (.80, 1.02, 1.26, 1.10)))*ke; n = max(8, int(round(2*math.pi*r/(w*.98)))); t = 2*np.pi*(np.arange(n) + .5*(j % 2))/n; e = Sx[None]*np.cos(t)[:, None] + N_[None]*np.sin(t)[:, None]; L = LA(u)*largo*np.array([az.uniform(.88, 1.12) for _ in range(n)]); o = _tipo_cola(min(1, u + .055))
            _matas(m, pieza(u), x[None] + e*r*.90, e, np.tile(d, (n, 1)) - Y*.30*(np.clip(e[:, 1:2], -1, .2) + 1)*(d[1] < .8)*(1 - alza), L*(1 + .22*np.clip(-e[:, 1], 0, 1)), w, [o if o else 3 if (i + j) % 3 == 0 else 0 for i in range(n)], az, col, abre=AB(u)*(1 + alza), cae=CA(u)*(1 + alza*1.4), g=.42, ese=.30)
    m.pieza('PeloCola', (0, 0, 0), G.NOMBRE); filas(0.0, 1.0, lambda u: 'PeloCola')
    x, d, Sx, N_ = M[-1]; c0, c1 = (tono('U2'), mz(tono('U1'), tono('U0'), .4)) if not ella else (BL[3], BL[0])
    for nombre, abre, lar in (('Pincel', 1.0, 1.0), ('PincelE', 1.9, 1.15)):
        m.pieza(nombre, C.JUNTAS[-1] - d*.03, f'Cola{nc - 1}', 1.0 if abre == 1 else .002)
        for j, (n_, ab, L_, w) in enumerate(((10, .62, .220, .050), (7, .34, .275, .050), (4, .10, .310, .046))):
            for i in range(n_): t = 2*math.pi*(i + .5*(j % 2))/n_; e = Sx*math.cos(t) + N_*math.sin(t); G.E.guedeja(m, x - d*(.050 - .014*j) + e*.022, uni(d + e*ab*1.4*abre), uni(d - e*ab*(.30 if abre == 1 else -.5) + Y*.10), e, L_*lar*ke*az.uniform(.92, 1.08), w, w*.42, c0, c1, mat='Pelaje', perfil=((0, .6), (.35, 1), (.72, .70), (1, 0)))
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
    r = NB._oreja(m, sg); K1, K3, U1, U2 = _K('K1', 'K3', 'U1', 'U2'); l = 'D' if sg > 0 else 'I'; f, U, N, W_ = S['borde_' + l]; ba, pu = f(0, 0, 0), f(1, 0, 0); H = float(np.dot(pu - ba, U))
    for c in m.piezas['Oreja' + l]['caras']:
        if c[3].split('|')[0] == 'Pelaje':
            t = float(np.dot(np.asarray(c[0]).mean(0) - ba, U))/H; k = min(1, max(0, .55 + .34*c[1][1] + .16*c[1][2]))
            if t > .60: c[2] = mz(np.asarray(c[2], float), mz(U2, U1, k), float(ss((t - .60)/.26)))
    return r
B.oreja = oreja
def ceja(m, sg):
    """Cejas anchas, del caoba de las rayas y con el canto de miel: con ellas se hace el rey."""
    _ceja(m, sg); Q0, Q1, Q3, K2 = _K('Q0', 'Q1', 'Q3', 'K2')
    for c in m.piezas['Ceja' + ('D' if sg > 0 else 'I')]['caras']: c[2] = mz(mz(Q3, Q1, .5), mz(Q0, K2, .35), min(1, max(0, .25 + .70*c[1][1])))
_ceja = B.ceja; B.ceja = ceja
def dibujos_cara(m, F, E):
    """La M del atigrado en la frente, el rabillo del ojo y dos rayas en cada pómulo."""
    si = E2.Sitio(F, E); m.pieza('Marcas', (0, 0, 0), G.NOMBRE); k = 1.0 if not S['ella'] else .84; col = (tono('Q2'), tono('Q0')); T = lambda L, w, pf, K=20: E2.tinta(m, F, si.cara(E2._trazo(L, K)), w*k, pf, col, .0064 if L[0][1] < 60 else .0150, 'Pelaje'); cu = lambda u: min(1, .35 + 3*u)*max(0, 1 - u)**.7; lu = lambda u: math.sin(math.pi*min(1, max(0, .04 + .92*u)))**.7
    for sg in (1, -1):
        T([(sg*57, 8), (sg*68, 10), (sg*80, 6), (sg*92, -4)], .0200, cu); T([(sg*60, -17), (sg*72, -19), (sg*84, -27)], .0190, cu); T([(sg*54, -33), (sg*66, -36), (sg*77, -45)], .0160, cu)
        T([(sg*9, 40), (sg*11, 50), (sg*15, 62), (sg*18, 70)], .0190, lu, 20); T([(sg*24, 50), (sg*28, 60), (sg*34, 72)], .0180, lu, 18)
    T([(0, 50), (0, 58), (0, 66)], .0130, lu, 12)
    for c in m.piezas['Marcas']['caras']:
        q = c[0].mean(0)
        if q[1] > S['HC'][1] + .22 and q[2] < S['HC'][2] + .06: c[3] = 'Pelaje|sin_casco'
    m.mats.setdefault('Pelaje|sin_casco', m.mats['Pelaje']); C.de_piel(m, 'Marcas', True)
B.dibujos_cara = dibujos_cara
rad_ = math.radians
def _golpe(T, O, D):
    """El primer triángulo de T que toca, viniendo de afuera, cada rayo O + D*t: devuelve t (el mayor) y cuál fue."""
    a, u, v = T[:, 0], T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]; r = np.full(len(D), -1.0); q_ = np.full(len(D), -1)
    for i, d in enumerate(D):
        h = np.cross(d, v); de = (u*h).sum(1); ok = np.abs(de) > 1e-10; f = np.where(ok, 1/np.where(ok, de, 1), 0); s = O - a; x = f*(s*h).sum(1); q = np.cross(s, u); y = f*(q @ d); t = f*(v*q).sum(1); b = ok & (x >= -1e-4) & (y >= -1e-4) & (x + y <= 1 + 1e-4) & (t > .1)
        if b.any(): k = int(np.where(b, t, -1).argmax()); r[i], q_[i] = t[k], k
    return r, q_
def cicatriz(m, F, E):
    """Un tajo viejo: le parte la ceja derecha y sigue en la mejilla. Se apoya en lo que haya arriba (piel, pelo o ceja) y el pedazo de la ceja se mueve con ella."""
    m.pieza('Tajo', (0, 0, 0), G.NOMBRE); m.mats.setdefault('Pelaje|var_cicatriz', m.mats['Pelaje']); c0, c1 = rgb('#d9776a'), rgb('#ffc9b6'); O = S['HC'] + V(0, -.010, .020); T, De = [], []
    for n in ('PielCabeza', 'CejaI', 'PeloCabeza', 'Marcas'):
        for q in m.piezas.get(n, {'caras': []})['caras']:
            p = np.asarray(q[0], float); d = p.mean(0) - O; az = math.degrees(math.atan2(d[0], d[2]))
            if -75 < az < 8 and d[1] > -.30:
                for k in range(1, len(p) - 1): T.append((p[0], p[k], p[k + 1])); De.append(n)
    T = np.array(T); di = lambda a, e: V(math.sin(rad_(a))*math.cos(rad_(e)), math.sin(rad_(e)), math.cos(rad_(a))*math.cos(rad_(e)))
    for L, w in (([(-13, 56), (-22, 42), (-31, 25)], 1.9), ([(-43, -14), (-48, -23), (-52, -33)], 1.6)):
        P = E2._trazo(L, 18); K = len(P); fi = []
        for i, (a, e) in enumerate(P):
            t0 = np.array(P[min(K - 1, i + 1)]) - np.array(P[max(0, i - 1)]); nn = np.array((-t0[1], t0[0]))/max(1e-9, np.hypot(*t0)); g = w*math.sin(math.pi*min(1, .04 + .92*i/(K - 1)))**.6; D = [di(a + nn[0]*g*x, e + nn[1]*g*x) for x in (-1, -.35, .35, 1)]; t, q = _golpe(T, O, D); fi.append([(O + d*(tt + .0055*(1 if abs(x) < .5 else .35)), De[k] if k >= 0 else 'PielCabeza', tt) for d, tt, k, x in zip(D, t, q, (-1, -.35, .35, 1))])
        for i in range(K - 1):
            for j in range(3):
                p = np.array([fi[i][j][0], fi[i][j + 1][0], fi[i + 1][j + 1][0], fi[i + 1][j][0]])
                if min(fi[a][b][2] for a, b in ((i, j), (i, j + 1), (i + 1, j + 1), (i + 1, j))) < 0: continue
                no = m._normal(p); l = np.linalg.norm(no)
                if l < 1e-12: continue
                no = no/l
                if no @ (p.mean(0) - O) < 0: p, no = p[::-1], -no
                m.en('CejaI' if fi[i][j][1] == 'CejaI' and fi[i + 1][j + 1][1] == 'CejaI' else 'Tajo'); m.cara(p, no, mz(c0, c1, .9 if j == 1 else .25), 'Pelaje|var_cicatriz')
    m.en('Tajo'); C.de_piel(m, 'Tajo', True)
B.cicatriz = cicatriz
def manos_y_patas(m):
    """Guantes y calcetines crema, almohadillas rosadas y garras de marfil."""
    for l in 'DI':
        for n in ('Mano', 'Dedos', 'Puntas', 'Pulgar', 'Pie', 'Garra'):
            for q in m.piezas[n + l]['caras']:
                n_ = q[1]; q[3] = 'Pelaje'
                if id(q) in S['garras']: q[2] = mz(rgb('#b98f66'), rgb('#fff0d4'), min(1, max(0, .45 + .5*n_[1]))); continue
                if id(q) in S['almoh']: q[2] = mz(rgb('#c8737a'), rgb('#f6bcb8'), min(1, max(0, .5 + .4*n_[1] + .25*n_[2]))); continue
                q[2] = np.clip(mz(mz(BL[3], BL[2], .6), BL[0], min(1, max(0, .54 + .34*n_[1] + .12*n_[2]))), 0, 1)
NB.manos_y_patas = manos_y_patas
_esqueleto = E2.esqueleto
def esqueleto(m):
    p = G.piel; G.piel = lambda *a, **k: V(.30, .30, .42)                                                               # así después se separan bien las garras y las almohadillas
    try: return _esqueleto(m)
    finally: G.piel = p
E2.esqueleto = esqueleto
def bigotes(m):
    """Los del Mau, y los de cada ceja más cortos y hacia los lados: derechos para arriba chocan con la corona."""
    v0 = m.tubo; q = [0]
    def tubo(P, r, *a, **k):
        q[0] += 1
        if (q[0] - 1) % 6 < 4: return v0(P, np.asarray(r)*1.12, *a, **k)
        P = np.array(P); b = P[0]; sg = 1 if b[0] > 0 else -1; L = .115 if (q[0] - 1) % 6 == 4 else .090; t = np.linspace(0, 1, len(P)); return v0([b + V(sg*L*(.92*x), L*(.50*x - .26*x*x), L*(.62*x - .34*x*x)) for x in t], r, *a, **k)
    m.tubo = tubo
    try: _bigotes(m)
    finally: del m.tubo
_bigotes = B.E2.bigotes; B.E2.bigotes = B.bigotes = bigotes
def colmillos(m, k):
    for n in ('ColmilloD', 'ColmilloI'):
        L = m.piezas[n]['caras']; P = np.concatenate([np.asarray(c[0], float) for c in L]); y1, cx = P[:, 1].max(), (P[:, 0].min() + P[:, 0].max())/2
        def va(p): p = np.array(p, float); p[:, 0] -= .24*cx; p[:, 1] = y1 + (p[:, 1] - y1)*.92; p[:, 2] -= .010*k; return p
        m.piezas[n]['caras'] = [(va(c[0]),) + tuple(c[1:]) for c in L]
def asoma(m):
    """El colmillo que se le asoma con la media sonrisa: solo a él, y solo de un lado. Al abrir la boca se guarda (maine2_huesos)."""
    if S['ella']: return
    p, n = G.recta(m, .086, -.142); m.pieza('Asoma', p.copy(), 'HocicoD'); m.mechon(p - n*.004 + Y*.010, uni(-Y + n*.16 + X*.06), .070, .0180, .0155, rgb('#f6e4bd'), rgb('#ffffff'), arriba=n, quilla=1, mat='Piel', perfil=((0, 1), (.35, .92), (.7, .60), (1, 0)), jit=0, jit_p=0)
def cuerpo(m, h=.0135, hc=.0095, fino=1.0): R = B.cuerpo(m, h, hc, fino); DI.acomoda(m, 1/.78); colmillos(m, 1/.78); asoma(m); return R
