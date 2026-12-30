"""El Siamés que uno ocupa, él y ella: el cuerpo sin nada puesto. Va encima del gato negro (negro_cuerpo.py: mechón grande del Maine Coon, cresta del lomo y dientes adentro de la boca),
que va encima del Mau y del Esfinge.

Lo de aquí es lo que hace a esta raza:
  - Los puntos: crema en el cuerpo y oscuro en la cara, las orejas, los brazos, las piernas y la cola. No son manchas: el color pasa de a poco, mechón por mechón (campo).
    Él, puntos café sello; ella, lila, como siempre en el juego.
  - Ojos azul zafiro, almendrados, más chicos y más hundidos que los del gato negro (Rober, del Angora: «parecen de sapo»).
  - Orejas enormes y abiertas, cara en cuña, cuerpo largo y flaco.
  - La punta de la cola quebrada, la seña de los siameses de antes.
"""
import math, random
import numpy as np
import negro_cuerpo as NB, mau_cuerpo as B, mau_pelo as MP
G, E2, C = B.G, B.E2, B.C
G.NOMBRE = 'Siames'
from prismas import *
X, Y, Z, S = G.X, G.Y, G.Z, G.S
h_, sm, tono = C.h_, C.sm, C.tono
NIV = 7                                                                      # escalones entre el crema y el punto

# ------------------------------------------------------------------------------ la cola quebrada
if len(C.COLA) == 8:                                                         # dos puntos más: sube derecho y se dobla de golpe, casi en ángulo
    C.COLA[-1:] = [V(-.705, 1.120, -.470), V(-.745, 1.165, -.462), V(-.900, 1.205, -.445)]; C.JUNTAS[:] = [C.curva_cola()(i/C.N_COLA) for i in range(C.N_COLA + 1)]

def sexo(q):
    B._sexo(q); ella = S['ella']; T = E2.tonos
    if not ella:                                                                                                       # crema tibio y café sello
        T('K', '#fffdf4', '#fff3dc', '#f6e0bc', '#dcbc92', '#a98566', '#6a5140'); T('Q', '#8f5f43', '#62402f', '#40281f', '#241512'); T('M', '#9fdcff', '#3a92ee', '#1f5cb8', '#173b7c', '#0b1f47'); T('T', '#ff9a7a', '#e8412f', '#a81f28', '#5a0f1c')
        S.update(HC=V(0, 1.805, .085), HOMBRO=V(.286, 1.316, -.005), CODO=V(.478, 1.060, -.055), MUNECA=V(.604, .812, .075), INGLE=V(.130, .830, -.010), RODILLA=V(.174, .500, .066), TOBILLO=V(.190, .165, -.035), PLANTA=V(.194, .045, .115), brazo=1.0, cabeza=(1.12, 1.08, 1.12), oreja=1.30, ojo=1.17, an=.90, mano=1.16, pata=1.14)
    else:                                                                                                              # marfil y lila
        T('K', '#ffffff', '#fff6f4', '#f4e6e8', '#dcc6ce', '#a68e9c', '#6a5666'); T('Q', '#c3a3bd', '#94748f', '#6c5170', '#443148'); T('M', '#a9e4ff', '#4aa2f2', '#2a68c4', '#1c4286', '#0f234e'); T('T', '#ffc0dc', '#ff5a9e', '#c22a74', '#6b123f')
        S.update(HC=V(0, 1.800, .085), HOMBRO=V(.246, 1.310, -.005), CODO=V(.424, 1.052, -.055), MUNECA=V(.550, .808, .075), INGLE=V(.132, .830, -.010), RODILLA=V(.172, .502, .066), TOBILLO=V(.184, .165, -.035), PLANTA=V(.188, .045, .115), brazo=.88, cabeza=(1.07, 1.05, 1.08), oreja=1.33, ojo=1.22, an=.80, mano=1.05, pata=1.03)
    T('U', '#3a2a2a', '#1a1012', '#0a0608'); T('G', '#fff3b8', '#ffcf58', '#d9932c', '#80501a'); T('I', '#ffffff', '#dfe6f2', '#aeb9cf', '#76829c')
G.sexo = B.sexo = sexo
def materiales(m):
    m.material('Iris', (.01, .03, .10), emis=(.010, .075, .50), fuerza=1.0, rug=.4); m.material('IrisMedio', (.02, .08, .14), emis=(.045, .34, 1.0), fuerza=1.0, rug=.4); m.material('IrisLuz', (.08, .12, .14), emis=(.36, .84, 1.0), fuerza=1.05, rug=.4)
    m.material('OrejaLuz', (.54, .54, .54), emis=(.10, .035, .035), fuerza=1.0, rug=.7); m.material('Pelaje', (.56, .56, .56), rug=.8)
B.materiales = materiales

# ------------------------------------------------------------------------------ los puntos: cuánto oscurece cada lugar, de 0 a 1
def ss(x): x = np.clip(x, 0, 1); return x*x*(3 - 2*x)
def campo(P, cara=True):
    P = np.asarray(P, float).reshape(-1, 3); f = np.array(S['cabeza']); q = (P - S['HC'])/f; v = np.zeros(len(P))
    for sg in (1, -1):
        H, Co, W, R_, K_ = (S[z]*V(sg, 1, 1) for z in ('HOMBRO', 'CODO', 'MUNECA', 'RODILLA', 'TOBILLO'))
        d = W - Co; L = float(np.linalg.norm(d)); u = d/L; t = (P - Co) @ u/L; r = np.linalg.norm(P - (Co + np.clip(t, 0, 1.6)[:, None]*d), axis=1); v = np.maximum(v, ss((t + .34)/.86)*(r < .215)*(P[:, 0]*sg > .24))
        d = K_ - R_; t = (P - R_) @ d/(d @ d); v = np.maximum(v, ss((t + .16)/.80)*(P[:, 0]*sg > 0)*(P[:, 1] < .66))
    if cara:                                                                                                           # el antifaz: hocico, nariz y alrededor de los ojos, y sube angosto por la frente
        z = q[:, 2]; an = np.where(q[:, 1] > .03, .250 - .62*np.clip(q[:, 1] - .03, 0, .3), .250 - .20*np.clip(-q[:, 1] - .05, 0, .3)); e = np.sqrt((q[:, 0]/np.maximum(.05, an))**2 + (np.where(q[:, 1] > 0, q[:, 1]/.215, q[:, 1]/.235))**2*.55); v = np.maximum(v, ss((1.30 - e)/.62)*ss((z - .02)/.10)*(q[:, 1] < .30)*(q[:, 1] > -.30))
    return v
def lomo(P, N): return np.clip(-np.asarray(N)[:, 2], 0, 1)*ss((np.asarray(P)[:, 1] - .72)/.2)
def manchas(F, E):
    """No hay dibujo: un óvalo escondido para que las herramientas de las otras razas tengan qué mirar."""
    M = B.Manto(F, E); [M.ovalo(V(0, -9 - i, 0), Y, X, .01, .01) for i in range(3)]; return M.cierra()
B.manchas = manchas
def claro(P, N, g):
    P, N, g = np.asarray(P, float), np.asarray(N, float), np.asarray(g); an = np.degrees(np.abs(np.arctan2(P[:, 0], P[:, 2]))); return np.isin(g, ('tronco', 'cuello')) & (an < np.interp(P[:, 1], (.76, .95, 1.15, 1.36, 1.50), (26, 40, 46, 52, 64)))
B.claro = claro
_K = lambda *a: [tono(q) for q in a]
def base(u, k, lo=0.0):
    """Crema: u de la raíz a la punta."""
    K0, K1, K2, K3 = _K('K0', 'K1', 'K2', 'K3'); return mz(mz(mz(K3, K2, .55), mz(K2, K1, k), u), mz(K3, K2, .3 + .5*k), .40*lo)
def punto(u, k): Q0, Q1, Q2, Q3 = _K('Q0', 'Q1', 'Q2', 'Q3'); return mz(mz(Q3, Q2, .35), mz(Q1, Q0, k*.75), u)
def color(tipo, u, k):
    if tipo >= 100: v = (tipo - 100)/NIV; return mz(base(u, k), punto(u, k), v)
    K0, K1, K2 = _K('K0', 'K1', 'K2'); return {0: base(u, k), 1: punto(u, k), 2: mz(mz(K2, K1, .6), K0, u*.6 + .4*k)}[tipo]
B.color = color
def tonos_pelo():
    K0, K1, K2, K3, K4, Q0, Q1, Q2, Q3 = _K('K0', 'K1', 'K2', 'K3', 'K4', 'Q0', 'Q1', 'Q2', 'Q3')
    A = ((mz(K3, K2, .20), K1), (mz(K3, K2, .35), mz(K1, K0, .45)), (K3, mz(K2, K1, .55)), (mz(K3, K2, .25), mz(K1, K0, .15))); Q = ((Q3, mz(Q1, Q0, .25)), (Q3, mz(Q1, Q0, .70)), (Q3, mz(Q2, Q1, .8)), (mz(Q3, Q2, .4), mz(Q1, Q0, .45))); W = ((mz(K3, K2, .7), K0), (mz(K2, K1, .3), K0), (K3, mz(K1, K0, .7)))
    L = ((mz(K4, K3, .80), mz(K2, K1, .45)), (mz(K4, K3, .55), mz(K2, K1, .05)), (K3, mz(K2, K1, .75)))
    def f(k, az):
        if k == 2: return W[az.randrange(3)]
        if k == 3: return L[az.randrange(3)]                                                                            # el lomo, tostado
        if k == 1: return Q[az.randrange(4)]
        v = 0.0 if k == 0 else (k - 100)/NIV; a, b = A[az.randrange(4)], Q[az.randrange(4)]; return mz(a[0], b[0], min(1, v*1.15)), mz(a[1], b[1], v)
    return f
MP.tonos = NB.tonos_pelo = tonos_pelo
def pinta(E, P, N, cav, g):
    P = np.asarray(P, float); g = np.asarray(g); cl = claro(P, N, g); v = campo(P); k = np.clip(.56 + .26*N[:, 1] + .14*N[:, 2] + np.clip(cav*1.6, -.3, .2), 0, 1); lo = lomo(P, N); o = np.zeros((len(P), 3))
    for i in range(len(P)): c = color(2 if cl[i] else 0, .60 + .25*k[i], k[i]) if not lo[i] > .3 else base(.6 + .25*k[i], k[i], lo[i]); o[i] = mz(c, punto(.55 + .30*k[i], k[i]), v[i])
    return o
B.pinta = E2.pinta = pinta
def _rampa(k): k = min(1.0, max(0.0, k)); K = _K('Q3', 'Q2', 'Q1', 'Q0', 'K3'); k *= 4; i = min(3, int(k)); return mz(K[i], K[i + 1], k - i)
B._rampa = G.rampa = _rampa
G.piel = lambda c, n, mas=0.0, mancha=1.0: _rampa(.46 + .22*n[1] + .08*n[2] + mas)

_matas = MP.matas
def matas(m, pieza, P, N, D, L, w, tipo, *a, **k):
    """El color de cada mechón sale del campo, mirado a media altura, y no del tipo que pidió la raza de abajo."""
    P, N, D = (np.asarray(q, float) for q in (P, N, D)); n = len(P)
    if n:
        t = np.array(np.broadcast_to(np.asarray(tipo), n)); L_ = np.broadcast_to(np.asarray(L, float), n)
        if pieza.startswith(('PeloCola', 'ColaE')): u = np.array([_u_cola(p) for p in P]); v = ss((u + .03)/.30); t = np.where(v < .97, 100 + np.round(v*NIV), 1)
        elif pieza.startswith('PeloPie'): t[:] = 1
        else:
            Q = P + D/np.maximum(1e-9, np.linalg.norm(D, axis=1, keepdims=True))*L_[:, None]*.45; v = campo(Q, pieza not in ('Pelaje', 'Cresta')); lo = lomo(P, N)
            if pieza == 'PeloCabeza': q = (P - S['HC'])/np.array(S['cabeza']); v = np.maximum(v, .70*ss((.17 - np.hypot(np.abs(q[:, 0]) - .175, q[:, 1] - .20))/.12))          # al pie de las orejas
            b = np.where((t == 2) & (v < .12) & (P[:, 1] > .74) & (N[:, 2] > -.1), 2, np.where((lo > .62) & (v < .12), 3, 100 + np.round(v*NIV))); t = np.where(pieza == 'Cresta', 3, b)
    else: t = tipo
    return _matas(m, pieza, P, N, D, L, w, t, *a, **k)
MP.matas = matas
def _u_cola(p, K=60):
    f = C.curva_cola(); Q = S.setdefault('_puntos_cola', np.array([f(i/K) for i in range(K + 1)])); return float(np.argmin(((Q - p)**2).sum(1)))/K
_mech = B.mechoncitos
def mechoncitos(m, F, P, N, D, L, w, tipo, *a, **k):
    if len(P): v = campo(P); tipo = np.where((np.asarray(tipo) == 2) & (v < .1), 2, 100 + np.round(v*NIV))
    return _mech(m, F, P, N, D, L, w, tipo, *a, **k)
B.mechoncitos = mechoncitos

# ------------------------------------------------------------------------------ orejas, cejas y cara
def oreja(m, sg):
    r = NB._oreja(m, sg); K0, K1, Q0, Q1, Q2, Q3 = _K('K0', 'K1', 'Q0', 'Q1', 'Q2', 'Q3'); L = m.piezas['Oreja' + ('D' if sg > 0 else 'I')]['caras']; luz = False; n = 0
    for c in L:
        b = c[3].split('|')[0]; a = np.asarray(c[2], float)
        if b == 'OrejaLuz': c[2] = a*(V(.95, .80, .80) if not S['ella'] else V(1.0, .86, .94)); luz, n = True, 0; continue
        n = n + 1 if luz else 0                                                                                         # después de lo rosado viene el borde (245 caras) y después la pelusa
        if luz and n > 247 and n <= 247 + S.setdefault('_pelusa', 7*24): c[2] = mz(a, K0, .45)                          # la pelusa de adentro queda crema: contra el café es lo que más se ve de lejos
        else:
            c[2] = mz(Q3, mz(Q1, Q0, .4), min(1, max(0, .42 + .36*c[1][1] + .20*c[1][2])))
            if luz and n > 247: luz = False
    return r
B.oreja = oreja
def dibujos_cara(m, F, E):
    """Solo el lagrimal: una raya oscura que baja del ojo hacia la nariz y otra que alarga el rabillo. Hace el ojo almendrado."""
    si = E2.Sitio(F, E); m.pieza('Marcas', (0, 0, 0), G.NOMBRE); k = 1.0 if not S['ella'] else .86; col = _K('Q3', 'Q2'); T = lambda L, w, pf, K=20: E2.tinta(m, F, si.cara(E2._trazo(L, K)), w*k, pf, tuple(col), .0060, 'Pelaje'); cu = lambda u: min(1, .35 + 3*u)*max(0, 1 - u)**.7
    for sg in (1, -1): T([(sg*56, 9), (sg*68, 15), (sg*80, 20), (sg*90, 23)], .0190, cu)
    C.de_piel(m, 'Marcas', True)
B.dibujos_cara = dibujos_cara
def manos_y_patas(m):
    Q0, Q1, Q2, Q3 = _K('Q0', 'Q1', 'Q2', 'Q3')
    for l in 'DI':
        for n in ('Mano', 'Dedos', 'Puntas', 'Pulgar', 'Pie', 'Garra'):
            for q in m.piezas[n + l]['caras']:
                n_ = q[1]; q[3] = 'Pelaje'
                if id(q) in S['garras']: q[2] = mz(rgb('#d8cfc4'), rgb('#ffffff'), min(1, max(0, .5 + .5*n_[1]))); continue
                if id(q) in S['almoh']: q[2] = mz(rgb('#8a4f4a'), rgb('#d98f86'), min(1, max(0, .5 + .4*n_[2]))) if not S['ella'] else mz(rgb('#a8607e'), rgb('#f0a8bf'), min(1, max(0, .5 + .4*n_[2]))); continue
                q[2] = np.clip(mz(mz(Q3, Q2, .55), mz(Q1, Q0, .45), min(1, max(0, .44 + .36*n_[1] + .12*n_[2]))), 0, 1)
NB.manos_y_patas = manos_y_patas
rayo_de, en_hueso, en_tronco, uniN, pelaje, cola = B.rayo_de, B.en_hueso, B.en_tronco, B.uniN, B.pelaje, B.cola
cuerpo = NB.cuerpo
