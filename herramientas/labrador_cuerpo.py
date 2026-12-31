"""El Labrador que uno ocupa, él y ella: el cuerpo sin nada puesto. El primer perro hecho con el estilo de los gatos nuevos: va encima del gato negro (negro_cuerpo.py: mechón grande del
Maine Coon), que va encima del Mau y del Esfinge. De ellos salen el esqueleto, las manos y los pesos de la piel; la cabeza, la boca, la nariz, las orejas y la cola son de perro y están aquí.

Lo de aquí es lo que hace a esta raza:
  - Cabeza ancha con el escalón entre la frente y el hocico, hocico largo y cuadrado con los labios que cuelgan, y una nariz grande.
  - Orejas caídas en triángulo, pegadas a la mejilla, más oscuras que la cara.
  - La cola de nutria: gruesa donde nace, que se va afinando, sin flecos.
  - Pelo denso y corto para esta familia: los mismos mechones trabados, más anchos y más acostados, y un cuello de toro. Chocolate él, chocolate con leche ella.
  - Los ojos con la forma y el tamaño de los del Bobtail («esos son los ojos que me gustan para todos los gatos»), con la pupila redonda y menos inclinados, que es lo de perro. Verdes, como siempre.
"""
import math, random
import numpy as np
from scipy.spatial import cKDTree
import negro_cuerpo as NB, mau_cuerpo as B, mau_pelo as MP
G, E2, C = B.G, B.E2, B.C
G.NOMBRE = 'Labrador'
from prismas import *
from raton_ladron import bola, tela
from escultura import malla
X, Y, Z, S = G.X, G.Y, G.Z, G.S
h_, sm, tono = C.h_, C.sm, C.tono
_K = lambda *a: [tono(q) for q in a]
def ss(x): x = np.clip(x, 0, 1); return x*x*(3 - 2*x)
ac = lambda x: min(1.0, max(0.0, x))

# ------------------------------------------------------------------------------ la cola de nutria: gruesa, sube por su izquierda
C.COLA[:] = [V(0, .812, -.140), V(.015, .765, -.290), V(.075, .765, -.430), V(.180, .835, -.545), V(.290, .965, -.610), V(.375, 1.125, -.625), V(.420, 1.270, -.600)]
C.JUNTAS[:] = [C.curva_cola()(i/C.N_COLA) for i in range(C.N_COLA + 1)]

# ------------------------------------------------------------------------------ quién: medidas y colores
def sexo(q):
    NB._sexo(q); ella = S['ella']; T = E2.tonos
    if not ella:                                                                                                       # chocolate, con la punta caramelo
        T('K', '#dba26e', '#a1653c', '#734328', '#4f2c1b', '#351d13', '#20110c'); T('Q', '#6a3d25', '#482717', '#2f180f', '#1a0d08'); T('M', '#b98cff', '#7a45d0', '#4f2896', '#331764', '#1a0b38'); T('T', '#d4ff9a', '#6cf06a', '#23a24a', '#0e5230')
        S.update(HC=V(0, 1.790, .060), HOMBRO=V(.318, 1.300, -.005), CODO=V(.512, 1.052, -.055), MUNECA=V(.636, .810, .075), INGLE=V(.142, .800, -.010), RODILLA=V(.186, .484, .064), TOBILLO=V(.202, .165, -.035), PLANTA=V(.206, .045, .115), brazo=1.14, cabeza=(1.12, 1.08, 1.06), oreja=1.0, ojo=1.14, an=1.0, mano=1.20, pata=1.20)
    else:                                                                                                              # chocolate con leche, con la punta miel rosada
        T('K', '#f3cba9', '#c98d6a', '#9b5f46', '#6f4032', '#4b2b25', '#2e1a18'); T('Q', '#8a513c', '#62372b', '#42241e', '#261412'); T('M', '#ffb0f2', '#e052c0', '#a52a90', '#6b195f', '#380b34'); T('T', '#c4ffd6', '#5cf0a4', '#1fa67c', '#0d544a')
        S.update(HC=V(0, 1.785, .062), HOMBRO=V(.264, 1.298, -.005), CODO=V(.446, 1.045, -.055), MUNECA=V(.570, .806, .075), INGLE=V(.140, .800, -.010), RODILLA=V(.180, .486, .064), TOBILLO=V(.192, .165, -.035), PLANTA=V(.196, .045, .115), brazo=.95, cabeza=(1.07, 1.05, 1.02), oreja=1.02, ojo=1.21, an=.86, mano=1.08, pata=1.08)
    T('U', '#3c2620', '#1d110f', '#0d0707'); T('G', '#fff3b8', '#ffcf58', '#d9932c', '#80501a'); T('I', '#fffbe9', '#efe2c0', '#c9b48a', '#8d7752')
G.sexo = B.sexo = sexo
def materiales(m):
    """Los ojos verdes del brujo, que brillan en la sombra de la capucha."""
    e = S['ella']; A = lambda n, b, em, f=1.0: m.material(n, b, emis=em, fuerza=f, rug=.4)
    A('Iris', (.01, .08, .03), (.008, .190, .045) if not e else (.006, .20, .095)); A('IrisMedio', (.02, .12, .04), (.085, .70, .115) if not e else (.055, .72, .31)); A('IrisLuz', (.08, .14, .05), (.60, 1.0, .24) if not e else (.44, 1.0, .56), 1.1)
    m.material('OrejaLuz', (.54, .54, .54), emis=(.050, .018, .012), fuerza=1.0, rug=.7); m.material('Pelaje', (.56, .56, .56), rug=.72)
B.materiales = materiales

# ------------------------------------------------------------------------------ la cabeza
def cabeza_en(F, k0=.0):
    """Cráneo ancho, el escalón, el hocico largo y cuadrado con los belfos que caen sobre la quijada."""
    c = S['HC']; f = np.array(S['cabeza']); e = lambda x, y, z, a, b, d, k, h='Cabeza', g='cabeza': F.elip(h, c + np.array((x, y, z))*f, np.array((a, b, d))*f, k, g=g); w = lambda a, b, ra, rb, k, h='Cabeza', g='cabeza': F.cono(h, c + np.array(a)*f, c + np.array(b)*f, ra, rb, k, g=g)
    e(0, .040, -.050, .288, .232, .262, k0); e(0, .092, .062, .238, .158, .180, .10)
    for sg in (1, -1):
        e(sg*.188, -.045, .062, .118, .100, .128, .080); e(sg*.136, -.112, .020, .112, .086, .130, .07)
        e(sg*.112, .158, .140, .100, .044, .072, .06)
    w((0, .012, .190), (0, -.012, .425), .080, .070, .055); e(0, -.030, .420, .088, .062, .066, .040); e(0, -.080, .240, .118, .072, .130, .06)
    for sg in (1, -1): e(sg*.060, -.092, .356, .084, .084, .112, .026); e(sg*.076, -.108, .262, .074, .084, .120, .040)
    M, q = 'Mandibula', 'quijada'
    for sg in (1, -1): w((sg*.090, -.150, .015), (sg*.036, -.186, .290), .066, .046, .045, M, q)
    e(0, -.190, .330, .056, .040, .062, .035, M, q)
C.cabeza_en = E2.cabeza_en = B.cabeza_en = cabeza_en
C.bisagra = lambda: h_(0, -.092, -.005)
class _Boca:
    """El hueco de la boca que talla esfinge_cuerpo.piel es de hocico corto: aquí se alarga."""
    def __get__(s, o, t=None): return None if o is None else o.__dict__.get('_boca')
    def __set__(s, o, v):
        if v is not None: c, R, r = v; f = np.array(S['cabeza']); v = (c + R[:, 2]*.062*f[2] + R[:, 1]*.004, R, r*V(1.12, 1.06, 1.36))
        o.__dict__['_boca'] = v
C.FormaBoca.boca = _Boca()
def de_cara(P, W, wj):
    """Como en esfinge_cuerpo, con el hocico de perro."""
    IX = C.IX; f = np.array(S['cabeza']); q = (P - S['HC'])/f; ca = W[:, IX['Cabeza']].copy(); W[:, IX['Cabeza']] = 0; W[:, IX['Mandibula']] += ca*wj; r = np.ones(len(P)); fr = sm((q[:, 2] - .13)/.12)
    for l, sg in (('D', 1), ('I', -1)):
        co = .80*np.exp(-(((q - V(sg*.122, -.128, .200))/V(.055, .048, .100))**2).sum(1)); ho = .85*np.exp(-(((q - V(sg*.066, -.085, .360))/V(.070, .066, .110))**2).sum(1))*fr; ce = .62*np.exp(-(((q - V(sg*.112, .175, .175))/V(.090, .052, .10))**2).sum(1))
        W[:, IX['Comisura' + l]] += ca*co*(1 - .35*wj); W[:, IX['Mandibula']] -= ca*wj*co*.65; W[:, IX['Hocico' + l]] += ca*(1 - wj)*ho*(1 - co); W[:, IX['Ceja' + l]] += ca*(1 - wj)*ce
        W[:, IX['Cabeza']] -= ca*(1 - wj)*(ho*(1 - co) + ce) + ca*(co*(1 - .35*wj) - wj*co*.65)
    W[:, IX['Cabeza']] += ca*(1 - wj); return np.maximum(0, W)
C.de_cara = de_cara

# ------------------------------------------------------------------------------ el color
def manchas(F, E): M = B.Manto(F, E); [M.ovalo(V(0, -9 - i, 0), Y, X, .01, .01) for i in range(3)]; return M.cierra()          # no hay dibujo: el labrador es de un solo color
B.manchas = manchas
def claro(P, N, g):
    """Lo que se aclara, apenas: la pechera, por dentro de los miembros, manos y pies."""
    P, N, g = np.asarray(P, float), np.asarray(N, float), np.asarray(g); an = np.degrees(np.abs(np.arctan2(P[:, 0], P[:, 2]))); y = P[:, 1]; r = np.isin(g, ('tronco', 'cuello')) & (an < np.interp(y, (.76, .95, 1.15, 1.36, 1.50), (24, 34, 40, 46, 54)))
    for l, sg in (('D', 1), ('I', -1)):
        W, C_, K_, R_ = (S[z]*V(sg, 1, 1) for z in ('MUNECA', 'CODO', 'TOBILLO', 'RODILLA')); r |= (g == 'brazo' + l) & (((P - W) @ uni(W - C_)) > -.050); r |= (g == 'pierna' + l) & (((P - K_) @ uni(K_ - R_)) > -.050)
    return r
B.claro = claro
def color(tipo, u, k):
    K0, K1, K2, K3, K4 = _K('K0', 'K1', 'K2', 'K3', 'K4')
    return {0: mz(mz(K4, K3, .5), mz(K3, K2, .35 + .65*k), u), 1: mz(mz(K4, K3, .1), mz(K3, K2, k*.7), u), 2: mz(mz(K3, K2, .5), mz(K2, K1, .3 + .6*k), u*.7 + .3*k)}[int(tipo)]
B.color = color
def tonos_pelo():
    """0, el lomo; 1, la vuelta en sombra; 2, la pechera; 3, el cuello; 4, la cabeza; 5, las orejas y la punta de la cola."""
    K0, K1, K2, K3, K4, K5, Q0, Q1, Q2, Q3 = _K('K0', 'K1', 'K2', 'K3', 'K4', 'K5', 'Q0', 'Q1', 'Q2', 'Q3')
    T = {0: ((mz(K4, K3, .35), mz(K2, K1, .62)), (mz(K4, K3, .15), mz(K2, K1, .35)), (mz(K4, K3, .6), mz(K1, K0, .12))), 1: ((K5, mz(K3, K2, .75)), (mz(K5, K4, .5), K2), (K5, mz(K3, K2, .4))), 2: ((mz(K4, K3, .7), mz(K1, K0, .16)), (mz(K3, K2, .1), mz(K2, K1, .85)), (mz(K4, K3, .5), mz(K1, K0, .36))),
         3: ((mz(K4, K3, .4), mz(K1, K0, .20)), (mz(K4, K3, .7), mz(K1, K0, .42)), (mz(K5, K4, .7), mz(K2, K1, .55))), 4: ((mz(K3, K2, .15), mz(K2, K1, .60)), (mz(K3, K2, .35), mz(K2, K1, .88)), (mz(K4, K3, .7), mz(K2, K1, .30))), 5: ((Q3, mz(Q1, Q0, .35)), (mz(Q3, Q2, .6), Q0), (Q3, Q1))}
    return lambda k, az: T[int(k)][az.randrange(3)]
MP.tonos = NB.tonos_pelo = tonos_pelo
def pinta(E, P, N, cav, g):
    """La cara va pintada: el hocico y los pómulos más claros, el entrecejo y la nuca más oscuros."""
    P = np.asarray(P, float); g = np.asarray(g); cl = claro(P, N, g); k = np.clip(.52 + .30*N[:, 1] + .16*N[:, 2] + np.clip(cav*1.6, -.34, .2), 0, 1); ca = np.isin(g, ('cabeza', 'quijada')); f = np.array(S['cabeza']); q = (P - S['HC'])/f; o = np.zeros((len(P), 3)); K0, K1, K2, K3, K4 = _K('K0', 'K1', 'K2', 'K3', 'K4')
    ho = ss((q[:, 2] - .17)/.15); po = np.exp(-(((np.abs(q[:, 0]) - .175)/.085)**2 + ((q[:, 1] + .075)/.075)**2 + ((q[:, 2] - .16)/.10)**2)); ce = np.exp(-(((np.abs(q[:, 0]) - .108)/.050)**2 + ((q[:, 1] - .190)/.034)**2))*(q[:, 2] > .05); su = np.exp(-(q[:, 0]/.030)**2)*ss((q[:, 1] - .03)/.06)*ss((q[:, 2] - .08)/.08)
    for i in range(len(P)):
        if not ca[i]: o[i] = color(2 if cl[i] else 0, .55 + .25*k[i], k[i]); continue
        b = mz(mz(K3, K2, .45), mz(K2, K1, .55), k[i]); b = mz(b, mz(mz(K2, K1, .4), mz(K1, K0, .62), k[i]), min(1, .92*ho[i] + .62*po[i] + .55*ce[i])); o[i] = mz(b, mz(K4, K3, .7), .40*su[i]); o[i] = o[i] if not S['ella'] else mz(o[i], rgb('#ee7f92'), .34*min(1, po[i]))
    return o
B.pinta = E2.pinta = pinta
def _rampa(k): k = min(1.0, max(0.0, k)); K = _K('K4', 'K3', 'K2', 'K1', 'K0'); k *= 4; i = min(3, int(k)); return mz(K[i], K[i + 1], k - i)
B._rampa = G.rampa = _rampa
G.piel = lambda c, n, mas=0.0, mancha=1.0: _rampa(.56 + .22*n[1] + .08*n[2] + mas)
E2.malva = lambda: (tono('K1'), .60)

# ------------------------------------------------------------------------------ el pelo: las vueltas trabadas de siempre, más acostadas
_matas = NB._matas; GRANDE = dict(Pelaje=(1.12, 1.10), PeloCabeza=(.70, 1.12), Mejillas=(.80, 1.10)); ACUESTA = dict(Pelaje=(.92, .86), PeloCabeza=(.78, .50), Mejillas=(.75, .8))
def matas(m, pieza, P, N, D, L, w, tipo, az, col, ranura=None, **k):
    P = np.asarray(P, float); n = len(P); q = GRANDE.get(pieza, (1.0, 1.0)); L = np.broadcast_to(np.asarray(L, float), n)*q[0]; w = np.broadcast_to(np.asarray(w, float), n)*q[1]; t = np.array(np.broadcast_to(np.asarray(tipo), n)); a = ACUESTA.get(pieza, (1, 1)); v = np.ones(n, bool)
    for z, x, d in (('abre', a[0], .62), ('cae', a[1], .20)): k[z] = np.broadcast_to(np.asarray(k.get(z, d), float), n)*x
    if not n: return
    N_ = np.asarray(N, float)
    if pieza == 'Pelaje':
        fila = np.round(P[:, 1]/.0655).astype(int); tr = np.abs(P[:, 0]) < .32; t = np.where(t == 2, 2, np.where(((fila % 2 == 0) & tr) | (N_[:, 1] < -.35) | (~tr & (fila % 3 == 0)), 1, 0))
        t = np.where((P[:, 1] > 1.37) & (t != 2) & tr, 3, t)
    if pieza == 'PeloCabeza':
        ad = np.clip(((P - S['HC'])[:, 2]/S['cabeza'][2] + .10)/.18, 0, 1); L = L*(.88 + 1.05*ad) + .018*ad; w = w*(1 + .10*ad); k['abre'] = k['abre'] + .06*ad                   # adelante, en la coronilla, más largos: tan cortos se hundían y quedaban puntitos
        c = (np.abs(P - S['HC'])*V(1, 0, 0) + (P - S['HC'])*V(0, 1, 1))/np.array(S['cabeza']); v &= ~((np.abs(c[:, 1] - .150) < .055) & (np.abs(c[:, 2] + .030) < .10) & (c[:, 0] > .175)); v &= ~((c[:, 2] > .13) & (c[:, 1] < .20)); t = np.where((np.arange(n) % 5 == 0) & (ad < .5), 1, 4)
    if pieza == 'Mejillas': c = (P - S['HC'])/np.array(S['cabeza']); v &= c[:, 1] < -.02; t = np.where(np.arange(n) % 3 == 0, 0, 4)
    ix = np.where(v)[0]; r = None if ranura is None else [ranura[i] for i in ix]; k = {z: (x[ix] if isinstance(x, np.ndarray) and x.shape == (n,) else x) for z, x in k.items()}
    return _matas(m, pieza, P[ix], N_[ix], np.asarray(D, float)[ix], L[ix], w[ix], t[ix], az, col, r, **k)
MP.matas = matas
B.mechoncitos = (lambda f: lambda m, F, P, N, D, L, w, tipo, *a, **k: f(m, F, P, N, D, L, w, np.where(np.asarray(tipo) == 1, 0, tipo), *a, **k))(B.mechoncitos)

def cuello(m, F, E):
    """El cuello de toro del labrador: tres vueltas anchas que caen de la nuca a los hombros. Adelante se juntan en punta."""
    az = random.Random(31); col = tonos_pelo(); k = 1.0 if not S['ella'] else .90; m.pieza('Gola', (0, 0, 0), G.NOMBRE)
    for j, (y, n, L0, L1, ab, ca) in enumerate(((1.560, 15, .170, .200, .95, .34), (1.500, 17, .220, .235, 1.05, .42), (1.440, 19, .270, .250, 1.05, .44), (1.380, 19, .300, .235, .90, .32))):
        a = 360*(np.arange(n) + .5*(j % 2) + np.array([az.uniform(-.08, .08) for _ in range(n)]))/n; fr = np.cos(np.radians(a)); P, N = B.en_tronco(F, np.full(n, y), a); N = N*V(1, .30, 1); N /= np.linalg.norm(N, axis=1, keepdims=True); si = (F.base(P, solo=('cabeza', 'quijada')) < -.050); ce = np.clip(fr, 0, 1)**3; L = L1 + (L0 - L1)*ce
        D = np.tile(-Y, (n, 1)) + X*(-np.sin(np.radians(a))*.70*np.clip(fr, 0, 1))[:, None]; v = ~si; t = np.where(fr > .45, 2, 3); _matas(m, 'Gola', P[v], N[v], D[v], L[v]*k, .064*k, t[v], az, col, [('' if j < 2 else 'sin_armadura')]*int(v.sum()), abre=ab, cae=ca*(1 - .45*ce[v]), g=.44, ese=.16, desv=.10)
    MP.pega(m, 'Gola')
def gola_vestida(m, E):
    """Con la túnica puesta, el pecho peludo asoma por encima del embozo."""
    F = S['F2']; az = random.Random(33); col = tonos_pelo(); k = 1.0 if not S['ella'] else .92; m.pieza('GolaV', (0, 0, 0), G.NOMBRE)
    for j, (y, n, L0, L1, ab, ca) in enumerate(((1.590, 15, .235, .150, 1.55, .82), (1.555, 17, .270, .150, 1.95, .78), (1.520, 17, .290, .150, 2.20, .74))):
        a = 360*(np.arange(n) + .5*(j % 2) + np.array([az.uniform(-.08, .08) for _ in range(n)]))/n; fr = np.clip(np.cos(np.radians(a)), 0, 1); P, N = B.en_tronco(F, np.full(n, y), a); N = N*V(1, .15, 1); N /= np.linalg.norm(N, axis=1, keepdims=True); v = ~(F.base(P, solo=('cabeza', 'quijada')) < -.075) & (fr > .05)
        L = L1 + (L0 - L1)*fr**3; D = np.tile(-Y, (n, 1)) + X*(-np.sin(np.radians(a))*.45*fr)[:, None]; _matas(m, 'GolaV', P[v], N[v], D[v], L[v]*k, .056*k, np.full(int(v.sum()), 3), az, col, ['con_armadura']*int(v.sum()), abre=ab, cae=ca, g=.46, ese=.20, desv=.10)
    MP.pega(m, 'GolaV')
def _mechones(m, F, E): NB._mechones(m, F, E); cuello(m, F, E); peina_orejas(m)
MP.mechones = _mechones

# ------------------------------------------------------------------------------ la cola
def radio_cola(u): return (1.0 if not S['ella'] else .90)*float(np.interp(u, (0, .08, .25, .55, .82, 1), (.112, .104, .096, .080, .056, .026)))
B.radio_cola = radio_cola
def cola(m, fino=1.0):
    f = C.curva_cola(); nc = C.N_COLA; K = 84; X_ = [f(i/K) for i in range(K + 1)]; N = Z; M = []; pa = 'Cadera'; az = random.Random(9); ella = S['ella']; ke = 1.0 if not ella else .92
    for i in range(nc): pa = m.pieza(f'Cola{i}', C.JUNTAS[i], pa)
    m.pieza('PielCola', (0, 0, 0), G.NOMBRE)
    for i, x in enumerate(X_): d = uni(X_[min(K, i + 1)] - X_[max(0, i - 1)]); Sx, N = marco(d, N); M.append((x, d, Sx, N))
    m.loft([ovalo(M[i][0], M[i][2], M[i][3], radio_cola(i/K)*.92, radio_cola(i/K)*.92, n=14, p=2.05, fase=.5) for i in range(K + 1)], lambda u, j, c, n: color(0, .3, .3 + .3*n[1]), 'Pelaje', jit=.02)
    def sitio(u): x = min(K - 1e-6, max(0, u*K)); i = int(x); a = x - i; return tuple(mz(M[i][q], M[i + 1][q], a) for q in range(4))
    LT = float(sum(np.linalg.norm(b - a) for a, b in zip(X_[:-1], X_[1:]))); col = tonos_pelo(); esp = .0560
    LA = lambda u: float(np.interp(u, (0, .10, .40, .80, 1), (.135, .160, .165, .135, .100)))*ke; AB = lambda u: float(np.interp(u, (0, .2, .6, 1), (.70, .72, .62, .45)))
    def filas(alza, largo, pieza):
        for j, u in enumerate(np.arange(.012, .985, esp/LT)):
            x, d, Sx, N_ = sitio(u); r = radio_cola(u); w = .0500*float(np.interp(u, (0, .5, 1), (1.06, 1.0, .66)))*ke; n = max(6, int(round(2*math.pi*r/(w*1.02)))); t = 2*np.pi*(np.arange(n) + .5*(j % 2))/n; e = Sx[None]*np.cos(t)[:, None] + N_[None]*np.sin(t)[:, None]
            ti = [5 if u > .84 else 1 if j % 2 else 2 if q[1] < -.45 else 0 for q in e]; _matas(m, pieza(u), x[None] + e*r*.90, e, np.tile(d, (n, 1)), LA(u)*largo*np.array([az.uniform(.90, 1.10) for _ in range(n)]), w, ti, az, col, abre=AB(u)*(1 + alza*1.6), cae=.12*(1 + alza*4), g=.42, ese=.16)
    m.pieza('PeloCola', (0, 0, 0), G.NOMBRE); filas(0.0, 1.0, lambda u: 'PeloCola'); x, d, Sx, N_ = M[-1]; Q0, Q1, Q3 = _K('Q0', 'Q1', 'Q3')
    for nombre, abre, lar in (('Pincel', 1.0, 1.0), ('PincelE', 2.2, 1.15)):
        m.pieza(nombre, C.JUNTAS[-1] - d*.03, f'Cola{nc - 1}', 1.0 if abre == 1 else .002)
        for j, (n_, ab, L_, w) in enumerate(((7, .42, .110, .034), (4, .16, .150, .034))):
            for i in range(n_): t = 2*math.pi*(i + .5*(j % 2))/n_; e = Sx*math.cos(t) + N_*math.sin(t); G.E.guedeja(m, x - d*(.040 - .014*j) + e*.010, uni(d + e*ab*1.3*abre), uni(d - e*ab*(.40 if abre == 1 else -.5)), e, L_*lar*ke*az.uniform(.92, 1.08), w, w*.45, Q3, mz(Q1, Q0, .4 + .3*j), mat='Pelaje', perfil=((0, .6), (.35, 1), (.72, .70), (1, 0)))
    for i in range(nc): m.pieza(f'ColaE{i}', C.JUNTAS[i], f'Cola{i}', .002)
    filas(1.0, 1.15, lambda u: f'ColaE{min(nc - 1, int(u*nc))}')
    ar = cKDTree(np.array(X_)); U = np.arange(K + 1)/K
    def pesos(P):
        u = U[ar.query(P)[1]]*nc; W = np.zeros((len(P), nc)); i = np.clip(np.floor(u).astype(int), 0, nc - 1); t = u - i; n = np.arange(len(P)); a = np.where((t < .5) & (i > 0), .5*sm(1 - t/.5), 0.0); b = np.where((t >= .5) & (i < nc - 1), .5*sm((t - .5)/.5), 0.0); W[n, i] = 1 - a - b; W[n, np.maximum(0, i - 1)] += a; W[n, np.minimum(nc - 1, i + 1)] += b; return [f'Cola{k}' for k in range(nc)], W
    m.blandas['PielCola'] = pesos; R = [q for q in MP.REG if q['pz'] == 'PeloCola']; a2 = cKDTree(np.concatenate([q['V'] for q in R])); de = np.repeat(np.arange(len(R)), [len(q['V']) for q in R]); Bc, Wc = pesos(np.array([q['raiz'] for q in R])); m.blandas['PeloCola'] = lambda X_2: (Bc, Wc[de[a2.query(X_2)[1]]])
    MP.REG[:] = [q for q in MP.REG if q['pz'] not in ('PeloCola',) and not q['pz'].startswith('ColaE')]
B.cola = cola

# ------------------------------------------------------------------------------ las orejas caídas
#            cuánto baja: lado, alto, fondo (en medidas de cabeza)
OREJA = ((-.10, .165, .178, -.040), (.0, .222, .190, -.034), (.12, .296, .172, -.018), (.26, .350, .112, -.004), (.46, .368, .016, .010), (.66, .364, -.078, .022), (.84, .350, -.152, .034), (1.0, .336, -.206, .044))
ANCHO = ((-.10, .070), (.0, .092), (.12, .116), (.26, .140), (.46, .150), (.62, .136), (.78, .102), (.90, .062), (.97, .030), (1.0, .010))
def oreja(m, sg):
    """Un triángulo de puntas redondas que nace alto, se dobla y cuelga pegado a la mejilla."""
    l = 'D' if sg > 0 else 'I'; ella = S['ella']; ko = S['oreja']; b = h_(sg*.215, .185, -.034); m.pieza('Oreja' + l, b, 'Cabeza'); Q0, Q1, Q2, Q3, K2, K3 = _K('Q0', 'Q1', 'Q2', 'Q3', 'K2', 'K3')
    ce = lambda t: (lambda q: h_(sg*(q[0] + (.012 if ella else 0)*t), q[1]*(1 if q[1] > 0 else ko), q[2]))([float(np.interp(t, [a[0] for a in OREJA], [a[i] for a in OREJA])) for i in (1, 2, 3)]); T_ = np.linspace(-.10, 1.0, 45); PC = np.array([ce(t) for t in T_])
    for _ in range(4): PC[1:-1] = (PC[:-2] + 2*PC[1:-1] + PC[2:])/4
    cen = lambda t: np.array([np.interp(t, T_, PC[:, i]) for i in range(3)]); an = lambda t: float(np.interp(t, [a for a, _ in ANCHO], [q for _, q in ANCHO]))*ko*(1.0 if not ella else .95)
    def pt(t, x, k=0.0):
        d = uni(cen(min(1, t + .03)) - cen(max(-.10, t - .03))); fr = uni(Z*.90 - X*sg*.36*ac((t + .02)/.30)); fr = uni(fr - d*np.dot(fr, d)); n = np.cross(d, fr)*(-sg); n = n if n[0]*sg + n[1] > 0 else -n; w = an(t); return cen(t) + fr*w*(x*(1 if x < 0 else 1.05) + .10*t) + n*(k - .030*x*x*min(1, max(0, t)*3) + .006*math.cos(x*7)*t), n
    ts = np.concatenate([np.linspace(-.10, .84, 20), (.89, .93, .97, 1.0)]); xs = np.linspace(-1, 1, 13); gr = lambda t: .0150*(1 - .45*max(0, t))
    fu = [[pt(t, x, gr(t)*(1 - .55*x*x))[0] for x in xs] for t in ts]; de = [[pt(t, x*.95, -gr(t)*.6)[0] for x in xs] for t in ts]; nor = lambda c: (lambda t: pt(t, 0)[1])(float(T_[int(np.argmin(np.linalg.norm(PC - c, axis=1)))]))
    malla(m, fu, lambda c, n, u, v: mz(mz(Q3, Q2, .6), mz(Q1, Q0, .6), ac(.45 + .30*n[1] + .25*n[2] - .10*u)), 'Pelaje', ref=nor, jit=.03); r0, r1 = mz(Q0, rgb('#b06a56'), .22), mz(Q2, Q1, .55); malla(m, de, lambda c, n, u, v: mz(r1, r0, ac(.30 + .5*u*(1 - abs(2*v - 1)))), 'OrejaLuz', ref=lambda c: -nor(c), jit=.025)
    ca = [(t, -1) for t in np.linspace(-.02, .985, 20)] + [(t, 1) for t in np.linspace(.985, -.02, 20)]; m.tubo([pt(t, x*.99, 0)[0] for t, x in ca], [.0130*(1 - .30*max(0, t)) for t, _ in ca], lambda u, k, c, n: mz(mz(Q2, Q1, .5), mz(Q0, K2, .6), ac(.45 + .45*n[1] + .25*n[2])), 'Pelaje', n=7, jit=.02)
    S['oreja_' + l] = (pt, gr, an); d0 = uni(cen(.6) - cen(.2)); S['borde_' + l] = (lambda t, x, k: pt(t, x, k)[0], d0, pt(.4, 0)[1], uni(pt(.4, 1)[0] - pt(.4, -1)[0])); return b
B.oreja = oreja
def peina_orejas(m):
    """El pelo de las orejas: filas cortas que corren hacia la punta."""
    col = tonos_pelo(); ella = S['ella']
    for l, sg in (('D', 1), ('I', -1)):
        pt, gr, an = S['oreja_' + l]; az = random.Random(17 + sg); m.en('Oreja' + l); P, N, D, L, T = [], [], [], [], []
        for j, t in enumerate(np.arange(-.04, .93, .092)):
            w = an(t); n = max(2, int(round(2*w/.050)))
            for i in range(n):
                x = -1 + 2*(i + .5 + .25*(1 if j % 2 else -1))/n
                if abs(x) > .98: continue
                p, nn = pt(t, x*.92, gr(t)*(1 - .5*x*x)); q, _ = pt(min(1.0, t + .14), x*.80, gr(t)); P.append(p); N.append(nn); D.append(q - p); L.append(.098*(1 - .25*max(0, t - .5)*2)); T.append(1 if (j + i) % 4 == 0 and t < .3 else 5)
        for q in (-.8, -.35, .1, .55, .95): p, nn = pt(.90 - .10*q*q, q*.75, .004); P.append(p); N.append(nn); D.append(pt(1.0, 0)[0] - pt(.7, q*.3)[0]); L.append(.075); T.append(5)
        r0 = len(MP.REG); _matas(m, 'Oreja' + l, np.array(P), np.array(N), np.array(D), np.array(L)*(1 if not ella else .95), .0310, T, az, col, None, abre=.34, cae=.03, g=.40, ese=.10, hunde=.006, desv=.10); del MP.REG[r0:]

# ------------------------------------------------------------------------------ los ojos, las cejas, la nariz y la boca
AZ, EL, ROLA = 34.5, 9.0, 9.0                                    # más separados que los de un gato y con la punta de afuera más baja
_ojo = C.ojo
def ojo(m, sg):
    l = 'D' if sg > 0 else 'I'; en0 = G.en_cara; G.en_cara = lambda m_, a, e, *q: en0(m_, *((math.copysign(AZ, a), EL) if abs(a) == 31 and e == 6 else (a, e)), *q)
    try: r = _ojo(m, sg)
    finally: G.en_cara = en0
    c, n, s, u, R = G.EJE_OJO[l]; M = eje_giro(n, math.radians(-sg*ROLA)); va = lambda p: c + (np.asarray(p, float) - c) @ M.T
    for z in ('Ojo', 'Pupila', 'PupilaG', 'Parpado', 'ParpadoB', 'Feliz'):
        q = m.piezas[z + l]; q['pivote'] = va(q['pivote'])
        for k in q['caras']: k[0], k[1] = va(k[0]), np.asarray(k[1], float) @ M.T
    if S['ella']:                                                                                                       # los párpados, con el magenta de ella
        for k in m.piezas['Parpado' + l]['caras']:
            v_ = float(np.mean(k[2])); al = float(uni(k[0].mean(0) - c) @ u); de = float(uni(k[0].mean(0) - c) @ n)
            if v_ > .014 and al < .90 and de > .38: k[2] = mz(k[2], mz(tono('M2'), tono('M1'), ac(.45 + .5*k[1][1])), .86*ac((.92 - al)/.22))
    G.EJE_OJO[l] = (c, n, s @ M.T, u @ M.T, R); s, u = s @ M.T, u @ M.T; U2 = tono('U2'); P = m.piezas['Pupila' + l]; P['caras'] = [k for k in P['caras'] if k[3].split('|')[0] == 'Brillo']; m.en('Pupila' + l)          # la pupila, redonda
    di = lambda x, y: n*math.cos(math.radians(x))*math.cos(math.radians(y)) + s*math.sin(math.radians(x))*math.cos(math.radians(y)) + u*math.sin(math.radians(y))
    m.loft([np.array([c + di(-sg*3 + 12.5*f*math.cos(a), 13.5*f*math.sin(a))*(R + .0165) for a in (2*math.pi*(k + .5)/18 for k in range(18))]) for f in (1, .7, .4, .12)], U2, 'Piel', (False, True), .0, .0); return r
C.ojo = ojo
def ceja(m, sg):
    """La ceja de mechón: gruesa hacia la nariz, más oscura que la cara."""
    l = 'D' if sg > 0 else 'I'; ella = S['ella']; m.pieza('Ceja' + l, G.en_cara(m, sg*AZ, 44)[0], 'Cabeza'); L = [(11, 35), (18, 42), (29, 47), (42, 48), (54, 43), (63, 35)] if not ella else [(13, 39), (21, 43.5), (32, 46.5), (45, 46), (58, 39)]; w, h = (.0285, .021) if not ella else (.0190, .014); P = [(p + n*(.006 if not ella else .024), n) for p, n in (G.en_cara(m, sg*a, e) for a, e in G.linea(L, n=6))]; K = len(P); se = []; Q0, Q1, Q2, Q3 = _K('Q0', 'Q1', 'Q2', 'Q3')
    for i, (p, n) in enumerate(P):
        d = uni(P[min(i + 1, K - 1)][0] - P[max(i - 1, 0)][0]); s = uni(np.cross(n, d)); s = s if s[1] < 0 else -s; u = i/(K - 1); f = max(.04, min(1, .58 + u*2.6)*(1 - u)**.62*1.25); se.append(np.array([p - s*w*.95*f - n*.010] + [p + s*w*math.cos(a)*-.92*f + n*h*math.sin(a)*f for a in np.radians((22, 50, 80, 110, 140, 165))] + [p + s*w*.86*f - n*.010]))
    ci = (lambda q: q) if not ella else (lambda q: mz(q, mz(_K('M3')[0], _K('M2')[0], .6), .42)); m.loft(se, lambda u, k, c, n: ci(mz(Q3, mz(Q2, Q1, .7), ac(.30 + .60*n[1] + .15*n[2]))), 'Pelaje', jit=.03)
B.ceja = ceja
def nariz(m):
    """La nariz grande de perro, color hígado oscuro, con sus dos ventanas y el surco."""
    m.pieza('Nariz', h_(0, -.004, .455), 'Cabeza'); a, b, c_ = rgb('#1b0f0f'), rgb('#4b302c'), rgb('#7c5a54'); PF = ((.0, .054), (.042, .051), (.070, .034), (.079, .008), (.067, -.020), (.036, -.042), (.0, -.050)); L = list(PF) + [(-x, y) for x, y in PF[-2:0:-1]]
    q = lambda z, k, dy=0.0, kx=1.0: np.array([h_(x*k*kx, .002 + y*k + dy, z - .10*max(0, y)*.9 - .35*abs(x)**1.5) for x, y in L]); m.loft([q(.440, .96), q(.474, 1.04), q(.496, .98), q(.510, .80, .001), q(.517, .48, .003)], lambda u, k, c, n: mz(b, c_, ac((n[1] - .45)*1.6)) if n[1] > .45 else mz(a, b, ac(.35 + .6*n[1] + .25*n[2])), 'Piel', jit=.03)
    for sg in (1, -1): m.tubo([h_(sg*.019, -.013, .517), h_(sg*.040, -.007, .507), h_(sg*.059, .004, .486), h_(sg*.066, .013, .468)], [.0065, .0125, .0105, .0040], rgb('#050303'), 'Piel', n=6, aplana=.6, jit=0)
    m.tubo([h_(0, -.004, .519), h_(0, -.022, .510), h_(0, -.042, .492)], [.0028, .0040, .0036], rgb('#0a0606'), 'Piel', n=5, aplana=.5, jit=0)
    m.gema(h_(-.020, .030, .502), uni(V(-.25, .75, .75)), .0135, .005, G.BLANCO, 'Brillo', n=7); m.gema(h_(.016, .034, .498), uni(V(.2, .8, .6)), .0060, .003, G.BLANCO, 'Brillo', n=6)
G.nariz = nariz
def raya_boca():
    """Por dónde se juntan los belfos con la quijada: se busca en la forma misma. Del medio hacia atrás, por su izquierda (+X)."""
    F = S['masa'].F; gs = np.array([q['g'] for q in F.L]); r = []
    def busca(o, dirs):
        P = F.rayo(np.tile(o, (len(dirs), 1)), np.array(dirs), .5); _, c = F.base(P, True); j = np.where(gs[c] == 'quijada')[0]; return None if not len(j) else P[min(len(P) - 1, j.max() + 1)]
    E_ = np.radians(np.linspace(-80, 30, 111))
    for az in np.radians((0, 12, 24, 36, 48, 60, 72, 84)): r.append(busca(h_(0, -.150, .335), [V(math.sin(az)*math.cos(e), math.sin(e), math.cos(az)*math.cos(e)) for e in E_]))
    for z in (.300, .260, .220, .185, .155): r.append(busca(h_(0, -.150, z), [V(math.cos(e), math.sin(e), 0) for e in E_]))
    return np.array([q for q in r if q is not None])
def boca(m):
    """Los huesos del hocico y las comisuras, la raya de los belfos, colmillos, dientes y lengua."""
    f = np.array(S['cabeza']); U1, K4 = tono('U1'), tono('K4'); bl = G.BLANCO; ella = S['ella']; m.pieza('Mandibula', C.bisagra(), 'Cabeza'); M_ = S['masa']
    for l, sg in (('D', 1), ('I', -1)): m.pieza('Hocico' + l, h_(sg*.060, -.045, .260), 'Cabeza'); m.pieza('Comisura' + l, h_(sg*.112, -.126, .150), 'Cabeza'); C.EJE_COM[l] = Z
    m.pieza('Labio', (0, 0, 0), G.NOMBRE); R = raya_boca(); K = 40; s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(R, axis=0), axis=1))]); R = np.array([[np.interp(u*s[-1], s, R[:, i]) for i in range(3)] for u in np.linspace(0, 1, K)])
    for _ in range(6): R[1:-1] = (R[:-2] + 2*R[1:-1] + R[2:])/4; R[0, 1] = R[1, 1]; R[0, 0] = 0
    fin = np.linspace(0, 1, K); R[:, 1] += (.020 if not ella else .026)*np.clip((fin - .70)/.30, 0, 1)**1.6*f[1]                                                  # la comisura sube: media sonrisa
    for sg in (1, -1): P = R*V(sg, 1, 1); P, N = M_.F.acerca(P, 3, M_.F.base); m.trazo([(p + n*.0015, n) for p, n in zip(P, N)], .0130, .0055, U1, 'Piel', lambda u: 1.0 - .62*max(0, u - .55)/.45)
    q = [G.recta(m, 0, y) for y in np.linspace(-.040, (R[0, 1] - S['HC'][1])/f[1] + .004, 7)]; m.trazo(q, .0085, .0040, U1, 'Piel', lambda u: 1)                                       # del surco de la nariz a la boca
    for sg in (1, -1):
        for x, y in ((.050, -.060), (.074, -.056), (.092, -.070), (.060, -.084), (.084, -.090), (.070, -.108)): p, n = G.recta(m, sg*x, y); m.gema(p, n, .0062, .0024, K4, 'Piel', n=5)
    m.blandas['Labio'] = lambda X_: C.cuatro(*C.pesos_cuerpo(X_, np.zeros(len(X_))))
    for l, sg in (('D', 1), ('I', -1)):                                                                                  # los colmillos, detrás del belfo
        p = h_(sg*.050, -.112, .372); m.pieza('Colmillo' + l, p, 'Hocico' + l); L_ = .070 if not ella else .058; m.loft([np.array([p + V(math.cos(t)*w, -y, math.sin(t)*w*.8 + .10*y) for t in (2*math.pi*(q + .5)/8 for q in range(8))]) for y, w in ((-.020, .0165), (.004, .0170), (L_*.45, .0130), (L_*.80, .0066), (L_, .0008))], bl, 'Piel', jit=.02, jit_p=.01)
    m.pieza('Dientes', h_(0, -.108, .390), 'Cabeza')
    for sg in (1, -1):
        for x, z in ((.010, .404), (.029, .398)): m.loft([biselada(h_(sg*x, -.112 - y, z), X, Z, .0085*f_, .0068*f_, .4) for y, f_ in ((-.008, 1), (.012, 1), (.019, .7))], bl, 'Piel', jit=.02)
        for z, L_ in ((.300, .032), (.250, .030), (.200, .026)): m.gema(h_(sg*(.074 + (.300 - z)*.12), -.108, z), -Y, .015, L_, bl, 'Piel', n=6)
    m.pieza('DientesB', h_(0, -.164, .340), 'Mandibula')
    for sg in (1, -1): p = h_(sg*.040, -.166, .345); m.loft([np.array([p + V(math.cos(t)*w, y, math.sin(t)*w*.8) for t in (2*math.pi*(q + .5)/7 for q in range(7))]) for y, w in ((-.012, .0135), (.014, .0125), (.034, .0070), (.046, .0008))], bl, 'Piel', jit=.02); m.loft([biselada(h_(sg*.014, -.166 + y, .366), X, Z, .0115*f_, .0065*f_, .4) for y, f_ in ((-.008, 1), (.008, 1), (.014, .7))], bl, 'Piel', jit=.02)
    a, b = rgb('#f07a8c'), rgb('#b23a56'); cl = lambda u, k, c, n: mz(a, b, .55) if abs(c[0]) < .014 and n[1] > .5 else mz(b, a, .75)
    m.pieza('Lengua0', h_(0, -.152, .080), 'Mandibula'); m.loft([ovalo(h_(0, y, z), X, Y, a_*f[0], b_, c_, n=12, p=2.3, fase=.5) for z, y, a_, b_, c_ in ((.030, -.156, .038, .014, .016), (.120, -.150, .054, .017, .018), (.200, -.150, .058, .017, .018), (.240, -.152, .055, .015, .015))], cl, 'Piel', jit=.03)
    m.pieza('Lengua1', h_(0, -.150, .215), 'Lengua0'); m.loft([ovalo(h_(0, y, z), X, Y, a_*f[0], b_, c_, n=12, p=2.3, fase=.5) for z, y, a_, b_, c_ in ((.195, -.150, .056, .015, .016), (.270, -.153, .053, .014, .014), (.330, -.158, .040, .011, .011), (.355, -.160, .018, .007, .007))], cl, 'Piel', jit=.03)
    m.pieza('Arrugas', h_(0, .050, .330), 'Cabeza', .002)
    for sg in (1, -1):
        for j, (y0, y1) in enumerate(((.004, .030), (.034, .066))): m.trazo([G.recta(m, sg*x, y0 + (y1 - y0)*t) for x, t in ((.014, 0), (.034, .40), (.052, .86), (.066, 1.0))], .0085 - .001*j, .0095, tono('K3'), 'Piel', lambda w: math.sin(math.pi*(.12 + .76*w)))
C.boca = boca
def bigotes(m):
    """Cortos y oscuros: largos lo volvían gato. Cuatro por lado y dos en cada ceja."""
    m.en('Cabeza'); c = tono('U1')
    for sg in (1, -1):
        for x, y, a, L in ((.074, -.056, .10, .100), (.092, -.074, -.10, .115), (.084, -.098, -.32, .105), (.070, -.120, -.55, .085)): p, n = G.recta(m, sg*x, y); m.tubo([p + V(sg*L*t, L*(a*t - .32*t*t), L*(.30*t - .55*t*t)) for t in np.linspace(0, 1, 8)], [.0046*(1 - t)**.7 + .0008 for t in np.linspace(0, 1, 8)], c, 'Piel', n=4, jit=0)
        for a, L in ((30, .085), (40, .070)): p, n = G.en_cara(m, sg*a, 50); m.tubo([p + V(sg*L*.75*t, L*(.62*t - .30*t*t), L*(.60*t - .35*t*t)) for t in np.linspace(0, 1, 7)], [.0038*(1 - t)**.7 + .0007 for t in np.linspace(0, 1, 7)], c, 'Piel', n=4, jit=0)
B.E2.bigotes = B.bigotes = bigotes
def dibujos_cara(m, F, E):
    """El borde oscuro del ojo que se alarga apenas hacia la sien. Nada más."""
    si = E2.Sitio(F, E); m.pieza('Marcas', (0, 0, 0), G.NOMBRE); k = 1.0 if not S['ella'] else .86; col = (tono('U1'), tono('U0')); cu = lambda u: min(1, .35 + 3*u)*max(0, 1 - u)**.7
    for sg in (1, -1): E2.tinta(m, F, si.cara(E2._trazo([(sg*60, 3), (sg*69, 3), (sg*77, 0)], 16)), .0150*k, cu, col, .0060, 'Pelaje')
    C.de_piel(m, 'Marcas', True)
B.dibujos_cara = dibujos_cara
def manos_y_patas(m):
    K0, K1, K2, K3 = _K('K0', 'K1', 'K2', 'K3')
    for l in 'DI':
        for n in ('Mano', 'Dedos', 'Puntas', 'Pulgar', 'Pie', 'Garra'):
            for q in m.piezas[n + l]['caras']:
                n_ = q[1]; q[3] = 'Pelaje'
                if id(q) in S['garras']: q[2] = mz(rgb('#2b1a18'), rgb('#7a5a50'), ac(.35 + .6*n_[1])); continue          # las uñas, oscuras como la nariz
                if id(q) in S['almoh']: q[2] = mz(rgb('#4a2a26'), rgb('#8a5a50'), ac(.5 + .4*n_[2])); continue
                q[2] = np.clip(mz(mz(K3, K2, .55), mz(K1, K0, .30), ac(.42 + .40*n_[1] + .16*n_[2])), 0, 1)
NB.manos_y_patas = manos_y_patas
_esqueleto = E2.esqueleto
def esqueleto(m):
    """Las manos salen primero de un color cualquiera: así se separan bien las garras y las almohadillas."""
    p = G.piel; G.piel = lambda *a, **k: V(.30, .30, .42)
    try: return _esqueleto(m)
    finally: G.piel = p
E2.esqueleto = esqueleto
def cuerpo(m, h=.0135, hc=.0095, fino=1.0): return B.cuerpo(m, h, hc, fino)
rayo_de, en_hueso, en_tronco, uniN, pelaje = B.rayo_de, B.en_hueso, B.en_tronco, B.uniN, B.pelaje
