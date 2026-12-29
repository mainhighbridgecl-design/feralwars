"""El gato negro que uno ocupa, él y ella: el cuerpo sin nada puesto. Va encima de los módulos del Mau (mau_cuerpo, mau_pelo), que van encima de los del Esfinge.

Lo de aquí es lo que hace a esta raza:
  - Negro de verdad pero que se lee: base azul noche (él) o ciruela (ella) y puntas de luna. Un negro parejo era una mancha sin forma.
  - Rayas fantasma: las que se le ven a un gato negro al sol. Negro sobre casi negro, en costados, brazos, piernas y cola. En el pecho y la panza, nada.
  - La cresta del lomo: mechones largos que nacen en la nuca y bajan por el espinazo. Es lo que más se le mira, y se para con el susto.
  - Ojos de cobre y oro, orejas grandes y puntudas, cuerpo flaco de patas largas, bigotes blancos.
"""
import math, random
import numpy as np
import mau_cuerpo as B, mau_pelo as MP, negro_dientes as DI
G, E2, C = B.G, B.E2, B.C
G.NOMBRE = 'Gato_negro'
from prismas import *
X, Y, Z, S = G.X, G.Y, G.Z, G.S
h_, sm, tono = C.h_, C.sm, C.tono

_sexo = B._sexo
def sexo(q):
    _sexo(q); ella = S['ella']; T = E2.tonos
    if not ella:                                                                                                       # negro azulado
        T('K', '#8f98b8', '#50566f', '#30344a', '#1f2131', '#131420', '#0a0a11'); T('Q', '#1c1d2b', '#12131c', '#0a0a11', '#050508'); T('M', '#7d84c6', '#434a88', '#2c3060', '#1c1e42', '#0d0e22'); T('T', '#ff9a7a', '#e8412f', '#a81f28', '#5a0f1c')
        S.update(HC=V(0, 1.800, .085), HOMBRO=V(.292, 1.312, -.005), CODO=V(.486, 1.058, -.055), MUNECA=V(.612, .812, .075), INGLE=V(.132, .815, -.010), RODILLA=V(.176, .492, .066), TOBILLO=V(.192, .165, -.035), PLANTA=V(.196, .045, .115), brazo=1.02, cabeza=(1.15, 1.10, 1.09), oreja=1.16, ojo=1.34, an=.92, mano=1.16, pata=1.16)
    else:                                                                                                              # negro ciruela
        T('K', '#b796b6', '#65506a', '#3d3044', '#281f2f', '#19131f', '#0d0a11'); T('Q', '#241b2a', '#17111c', '#0e0a12', '#070509'); T('M', '#f59ad2', '#bf4d98', '#842f70', '#521c4b', '#290d28'); T('T', '#ffc0dc', '#ff5a9e', '#c22a74', '#6b123f')
        S.update(HC=V(0, 1.795, .085), HOMBRO=V(.250, 1.306, -.005), CODO=V(.430, 1.050, -.055), MUNECA=V(.556, .808, .075), INGLE=V(.134, .815, -.010), RODILLA=V(.174, .494, .066), TOBILLO=V(.186, .165, -.035), PLANTA=V(.190, .045, .115), brazo=.90, cabeza=(1.10, 1.07, 1.06), oreja=1.20, ojo=1.40, an=.82, mano=1.05, pata=1.05)
    T('U', '#3a2a3a', '#140d18', '#07050b'); T('G', '#fff3b8', '#ffcf58', '#d9932c', '#80501a')
    T('I', '#ffffff', '#dfe6f2', '#aeb9cf', '#76829c')                                                                 # acero y plata: en vez del lino del Mau
G.sexo = B.sexo = sexo
def materiales(m):
    """Los ojos de cobre, que brillan en la sombra."""
    m.material('Iris', (.10, .03, .00), emis=(.42, .10, .004), fuerza=1.0, rug=.4); m.material('IrisMedio', (.12, .07, .00), emis=(.95, .42, .02), fuerza=1.0, rug=.4); m.material('IrisLuz', (.14, .12, .02), emis=(1.0, .86, .20), fuerza=1.1, rug=.4)
    m.material('OrejaLuz', (.50, .50, .50), emis=(.085, .030, .040), fuerza=1.0, rug=.7); m.material('Pelaje', (.56, .56, .56), rug=.62)
B.materiales = materiales

# ------------------------------------------------------------------------------ el dibujo: rayas fantasma
def manchas(F, E):
    M = B.Manto(F, E); k = 1.0 if not S['ella'] else .90
    def tr(y, a, la, lb, incl=0.0):
        p, n = B.en_tronco(F, y, a); d = V(math.sin(math.radians(incl))*(1 if (a % 360) < 180 else -1), -1, 0); M.ovalo(p[0], n[0], d, la*k, lb*k)
    for y in np.arange(1.500, .74, -.060): tr(y, 180, .050, .030)
    for j, y in enumerate(np.arange(1.330, .80, -.131)):                                                                # costillas de tigre: del espinazo a los costados, sin llegar adelante
        for sg in (1, -1):
            for i, a in enumerate((160, 146, 132, 118, 104, 90, 76)): tr(y - .010*i, sg*a, .030*(1 - .06*i), .046, 0)
    f = np.array(S['cabeza']); O = S['HC'] + V(0, -.005, -.010)
    for a, e0, e1, w0 in ((0, 96, 184, .022), (30, 96, 172, .019), (-30, 96, 172, .019)):
        for j, e in enumerate(np.arange(e0, e1, 9.0)): x, z = math.radians(a), math.radians(e); d = V(math.sin(x), math.sin(z)*math.cos(x), math.cos(z)*math.cos(x)); p = B.rayo_de(F, O[None], uni(d*f)[None], ('cabeza',), .62); n = F.grad(p, 2e-3, lambda q: F.base(q, solo=('cabeza',))); M.ovalo(p[0], n[0], V(0, math.cos(z), -math.sin(z)), .036, w0)
    for l in 'DI':
        h, c, w, i_, r, t = (E.pos[q + l] for q in ('Brazo', 'Antebrazo', 'Mano', 'Muslo', 'Canilla', 'Pie'))
        for a, b, g, ts in ((h, c, 'brazo' + l, (.10, .42, .74)), (c, w, 'brazo' + l, (.10, .36, .62)), (i_, r, 'pierna' + l, (.06, .30, .54, .80)), (r, t, 'pierna' + l, (.14, .40, .66))):
            for t0 in ts:
                for q in range(-10, 211, 22): p, n = B.en_hueso(F, a, b, t0 + .05*math.cos(math.radians(q - 90)), q, g); d = np.cross(n[0], uni(b - a)); M.ovalo(p[0], n[0], d, .046*k, .026*k)
    return M.cierra()
B.manchas = manchas
def claro(P, N, g):
    """Lo que se aclara, apenas: hocico, mentón, garganta, manos y pies, color humo. Así un golpe o un paso se lee de lejos."""
    P, N, g = np.asarray(P, float), np.asarray(N, float), np.asarray(g); r = np.zeros(len(P), bool); f = np.array(S['cabeza']); q = (P - S['HC'])/f; an = np.degrees(np.abs(np.arctan2(P[:, 0], P[:, 2]))); y = P[:, 1]
    r |= np.isin(g, ('tronco', 'cuello')) & (an < np.interp(y, (.76, .95, 1.15, 1.36, 1.50), (20, 30, 36, 42, 54)))
    ca = np.isin(g, ('cabeza', 'quijada')); r |= ca & (((q[:, 1] < -.055) & (q[:, 2] > .14)) | ((q[:, 1] < -.150) & (q[:, 2] > .0)))
    for l, sg in (('D', 1), ('I', -1)):
        W, C_, K_, R_ = (S[z]*V(sg, 1, 1) for z in ('MUNECA', 'CODO', 'TOBILLO', 'RODILLA')); r |= (g == 'brazo' + l) & (((P - W) @ uni(W - C_)) > -.045); r |= (g == 'pierna' + l) & (((P - K_) @ uni(K_ - R_)) > -.045)
    return r
B.claro = claro
def color(tipo, u, k):
    K0, K1, K2, K3, K4, K5, Q0, Q1, Q2, Q3 = (tono(q) for q in ('K0', 'K1', 'K2', 'K3', 'K4', 'K5', 'Q0', 'Q1', 'Q2', 'Q3'))
    return {0: mz(mz(K4, K3, .5), mz(K3, K2, k), u), 1: mz(Q3, mz(Q2, Q1, k), u), 2: mz(mz(K3, K2, .5), mz(K2, K1, .35 + .5*k), u*.7 + .3*k)}[tipo]
B.color = color
def tonos_pelo():
    """La raíz negra y la punta de luna: es lo que separa un mechón del otro."""
    K0, K1, K2, K3, K4, K5, Q0, Q1, Q2, Q3 = (tono(q) for q in ('K0', 'K1', 'K2', 'K3', 'K4', 'K5', 'Q0', 'Q1', 'Q2', 'Q3'))
    T = {0: ((K5, mz(K2, K1, .35)), (mz(K5, K4, .5), mz(K2, K1, .75)), (K5, mz(K3, K2, .7)), (K5, K2)), 1: ((Q3, Q1), (Q3, mz(Q1, Q0, .7)), (Q3, Q1)), 2: ((K4, mz(K1, K0, .22)), (mz(K5, K4, .4), K1), (K4, mz(K2, K1, .6))), 3: ((K5, mz(K1, K0, .55)), (K5, mz(K1, K0, .30)), (K5, K1))}
    return lambda k, az: T[k][az.randrange(len(T[k]))]
MP.tonos = tonos_pelo
def pinta(E, P, N, cav, g):
    M = S['manto']; e = M.en_mancha(P); cl = claro(P, N, g); k = np.clip(.52 + .30*N[:, 1] + .16*N[:, 2] + np.clip(cav*1.6, -.3, .2), 0, 1); ca = np.isin(g, ('cabeza', 'quijada')); o = np.zeros((len(P), 3)); f = np.array(S['cabeza']); q = (P - S['HC'])/f
    for i in range(len(P)):
        t = 2 if cl[i] else 1 if e[i] < 1 and not (ca[i] and q[i, 2] > .02) else 0; c = color(t, .55 + .25*k[i], k[i])
        if ca[i] and t == 0: c = mz(c, tono('K2'), .55*float(suave((q[i, 2] - .02)/.2))*(.5 + .5*k[i]))
        o[i] = c
    return o
B.pinta = E2.pinta = pinta
def _rampa(k): k = min(1.0, max(0.0, k)); K = [tono(q) for q in ('K5', 'K4', 'K3', 'K2', 'K1')]; k *= 4; i = min(3, int(k)); return mz(K[i], K[i + 1], k - i)
B._rampa = G.rampa = _rampa
G.piel = lambda c, n, mas=0.0, mancha=1.0: _rampa(.60 + .24*n[1] + .08*n[2] + mas)

_matas = MP.matas
GRANDE = dict(Pelaje=(1.16, 1.20), PeloCabeza=(1.14, 1.16), Mejillas=(1.18, 1.14), PeloCola=(1.22, 1.22))                  # largo y ancho del mechón, contra los del Mau: más cerca de los del Maine Coon
def matas(m, pieza, P, N, D, L, w, *a, **k): q = GRANDE.get(pieza, GRANDE['PeloCola'] if pieza.startswith('ColaE') else (1.0, 1.0)); return _matas(m, pieza, P, N, D, np.asarray(L, float)*q[0], np.asarray(w, float)*q[1], *a, **k)
MP.matas = matas
_radio = B.radio_cola
B.radio_cola = lambda u: _radio(u)*float(np.interp(u, (0, .12, .5, .8, 1), (1.0, 1.05, 1.30, 1.38, 1.15)))                 # la cola se llena hacia la punta

# ------------------------------------------------------------------------------ la cresta del lomo
def cresta(m, F, E):
    """Del cogote a la cola: tres hileras trabadas de mechones largos que se levantan."""
    az = random.Random(21); col = tonos_pelo(); k = 1.0 if not S['ella'] else .86; m.pieza('Cresta', (0, 0, 0), G.NOMBRE); P, N, D, L, W, A = [], [], [], [], [], []
    for j, y in enumerate(np.arange(1.500, .845, -.060)):
        u = (1.500 - y)/.655
        for i in ((0,) if j % 2 else (-1, 1)):
            p, n = B.en_tronco(F, y, 180 + i*(9 + 3*u)); n = uni(n[0]*V(1, .2, 1)); P.append(p[0]); N.append(n); D.append(uni(V(-i*.10, -1, -.25))); L.append((.300 - .095*u)*(1.0 if i == 0 else .86)*k); W.append(.050*k); A.append(1.55 - .40*u)
    P, N, D, L, W, A = (np.array(q) for q in (P, N, D, L, W, A)); g = np.array(['tronco']*len(P)); MP.matas(m, 'Cresta', P, N, D, L, W, np.full(len(P), 3), az, col, list(C._ropa_encima(P, g)), abre=A, cae=A*.50, g=.55, desv=.08); MP.pega(m, 'Cresta')

# ------------------------------------------------------------------------------ orejas, cejas y dibujos de la cara
_oreja = B.oreja
def oreja(m, sg):
    r = _oreja(m, sg)
    for c in m.piezas['Oreja' + ('D' if sg > 0 else 'I')]['caras']:
        b = c[3].split('|')[0]
        if b == 'Pelaje' and float(np.max(c[2])) > float(np.max(tono('K1'))): c[2] = mz(c[2], tono('K2'), .6)          # por dentro la pelusa no va blanca
        if b == 'OrejaLuz': c[2] = np.asarray(c[2])*V(.80, .62, .74)
    return r
B.oreja = oreja
def dibujos_cara(m, F, E):
    """El borde de humo que sale del ojo hacia la sien: separa el ojo del negro. Sin M ni delineado, que son del Mau."""
    si = E2.Sitio(F, E); m.pieza('Marcas', (0, 0, 0), G.NOMBRE); k = 1.0 if not S['ella'] else .86; col = (mz(tono('K3'), tono('K2'), .5), tono('K1')); T = lambda L, w, pf, K=20: E2.tinta(m, F, si.cara(E2._trazo(L, K)), w*k, pf, col, .0062, 'Pelaje'); cu = lambda u: min(1, .35 + 3*u)*max(0, 1 - u)**.7
    for sg in (1, -1): T([(sg*57, 8), (sg*68, 10), (sg*80, 8), (sg*92, 0)], .0180, cu); T([(sg*46, -26), (sg*57, -26), (sg*70, -29), (sg*82, -38)], .0150, cu)
    C.de_piel(m, 'Marcas', True)
B.dibujos_cara = dibujos_cara
def manos_y_patas(m):
    K0, K1, K2, K3 = (tono(q) for q in ('K0', 'K1', 'K2', 'K3'))
    for l in 'DI':
        for n in ('Mano', 'Dedos', 'Puntas', 'Pulgar', 'Pie', 'Garra'):
            for q in m.piezas[n + l]['caras']:
                a, b, cl = float(np.max(q[2])), float(np.min(q[2])), float(np.mean(q[2]))
                if S.get('almohadilla') and False: continue
                n_ = q[1]
                if id(q) in S['garras']: q[2] = mz(rgb('#cfd3e6'), rgb('#ffffff'), min(1, max(0, .5 + .5*n_[1]))); q[3] = 'Pelaje'; continue
                if id(q) in S['almoh']: q[2] = mz(rgb('#4a2f45'), rgb('#8a5a72'), min(1, max(0, .5 + .4*n_[2]))); q[3] = 'Pelaje'; continue
                q[2] = np.clip(mz(mz(K3, K2, .35), K1, min(1, max(0, .42 + .36*n_[1] + .12*n_[2]))), 0, 1); q[3] = 'Pelaje'
def cuerpo(m, h=.0135, hc=.0095, fino=1.0): R = B.cuerpo(m, h, hc, fino); DI.acomoda(m, 1/.78); return R      # los dientes, adentro de la boca
_mechones = MP.mechones
def mechones(m, F, E): _mechones(m, F, E); cresta(m, F, E)
MP.mechones = mechones
_manos = B.manos_y_patas
def _antes(m):
    """Separa garras y almohadillas por el color con que las hizo el Esfinge, antes de pintar todo de humo."""
    S['garras'], S['almoh'] = set(), set()
    for l in 'DI':
        for n in ('Mano', 'Dedos', 'Puntas', 'Pulgar', 'Pie', 'Garra'):
            for q in m.piezas[n + l]['caras']:
                c = np.asarray(q[2]); a = float(c.max())
                if float(np.abs(c - G.BLANCO).max()) < .16: S['garras'].add(id(q))
                elif c[1] < .60*a and c[0] > .7: S['almoh'].add(id(q))
    manos_y_patas(m)
B.manos_y_patas = _antes
rayo_de, en_hueso, en_tronco, uniN, pelaje, cola = B.rayo_de, B.en_hueso, B.en_tronco, B.uniN, B.pelaje, B.cola
