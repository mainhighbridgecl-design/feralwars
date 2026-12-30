"""El Siamés que uno ocupa: el monje, él y ella, con todo lo que se pone y listo para moverse.

    import siames_vivo as G; G.quien('ella'); m = G.construir()            un proceso por cada uno: las medidas son globales

El esqueleto, las telas y las cadenas son los del gato negro (negro_vivo.py): se arma la ropa del ladrón, se le sacan las caras y quedan los huesos; encima va la del Siamés (siames_ropa.py).
Ranuras: casco, armadura, pantalones, zapatos y arma (los puños); «_epico» y «_legendario», «sin_<ranura>», «con_<ranura>» y «var_*», como en las otras razas. Sin nada puesto no lleva NADA.
"""
import math, random, sys
import numpy as np
import siames_cuerpo as SC, negro_vivo as NV, siames_ropa as Q, negro_ropa as T, mau_vivo as MV, esfinge_vivo as EV, esfinge as G, esfinge_cuerpo as C, esfinge_ropa as R, esfinge2_ropa as R2, mau_pelo as MP
import bipedo, negro_huesos as NH
from bipedo import punta as _punta
from prismas import *
from raton_ladron import aro, bola
X, Y, Z, S = G.X, G.Y, G.Z, G.S
NOMBRE = NV.NOMBRE = EV.NOMBRE = MV.NOMBRE = G.NOMBRE = 'Siames'; h_ = C.h_; W1 = V(1, 1, 1); t_ = T.t_
def _pu(m, P, n): return m.puntas[n] if n in getattr(m, 'puntas', {}) else _punta(m, P, n)
bipedo.punta = NH.punta = _pu                                                                                             # la punta de cada hueso, aunque ya no tenga caras
RANURAS = EV.RANURAS; ESCALA = .78
EJES_MANO, EJE_OJO, EJE_COM = G.EJES_MANO, G.EJE_OJO, C.EJE_COM
CADENAS, FALDA, CAPA, Vista, cola_de, nueva_falda, nueva_capa = EV.CADENAS, EV.FALDA, T.CAPA, EV.Vista, EV.cola_de, EV.nueva_falda, T.nueva_capa
viste, ranura_de, cuelga_de, blanda, cristal = EV.viste, EV.ranura_de, EV.cuelga_de, EV.blanda, EV.cristal
RASGOS, formas, VARIANTES = MV.RASGOS, MV.formas, MV.VARIANTES
choques_falda, choques_capa = NV.choques_falda, NV.choques_capa
def quien(q): EV.QUIEN = q; G.sexo(q); R2.colores()
def materiales(m): NV.materiales(m); Q.materiales(m); SC.materiales(m)

def efectos(m):
    """Lo que aparece en sus gestos: emociones, pétalos, el coco con que juega, la llamita de los golpes y el cuenco que canta."""
    EV._emociones(m); ella = S['ella']; e = lambda n: m.pieza(n, (0, 0, 0), NOMBRE, .002); az = random.Random(4)
    e('Coco'); bola(m, V(0, 0, 0), .098, lambda u, k, c, n: mz(rgb('#4a2a17'), rgb('#9a6236'), min(1, max(0, .4 + .5*n[1] + .16*math.sin(k*2.1)))), 'Madera', n=13); [m.gema(V(x, .086, z), uni(V(x, .1, z)), .012, .004, rgb('#2a150b'), 'Madera', n=6) for x, z in ((.026, .02), (-.026, .02), (0, -.028))]
    for i in range(6): t = 2*math.pi*i/6; m.mechon(V(math.cos(t)*.03, -.09, math.sin(t)*.03), uni(V(math.cos(t)*.5, -1, math.sin(t)*.5)), .050, .012, .004, rgb('#8a5a34'), rgb('#c99a62'), mat='Soga', jit_p=0)
    for l, sg in (('A', 1), ('B', -1)):                                                                                  # las dos mitades, para cuando lo parte
        e('Coco' + l); se = [ovalo(V(sg*x, 0, 0), Y, Z, r, r, n=13, p=2.1, fase=.5) for x, r in ((.002, .098), (.034, .092), (.066, .070), (.090, .036), (.098, .008))]; m.loft(se, lambda u, k, c, n: mz(rgb('#4a2a17'), rgb('#9a6236'), min(1, max(0, .4 + .5*n[1]))), 'Madera', (False, True), jit=.05); m.loft([ovalo(V(sg*x, 0, 0), Y, Z, r, r, n=13, p=2.1, fase=.5) for x, r in ((.050, .010), (.042, .056), (.002, .080), (.000, .097))], lambda u, k, c, n: rgb('#ffffff') if u < .9 else rgb('#7a4a28'), 'Crema', (True, False), jit=.02, hueco=False)
    e('Cuenco'); m.loft([ovalo(V(0, h, 0), X, Z, r, r, n=16, p=2, fase=.5) for h, r in ((-.050, .030), (-.046, .052), (-.020, .086), (.020, .100), (.046, .098), (.046, .088), (.016, .086), (-.020, .068), (-.034, .010))], Q.met, 'Metal', (True, True), jit=.02); [aro(m, V(0, y, 0), Y, r, .006, t_('G0'), n=20, n2=5) for y, r in ((.046, .094), (-.005, .092))]
    F_ = [(0, -.50), (.26, -.20), (.36, .16), (.20, .44), (.05, .36), (0, .42), (-.05, .36), (-.20, .44), (-.36, .16), (-.26, -.20)] if ella else [(0, -.50), (.16, -.24), (.24, .10), (.13, .40), (0, .56), (-.13, .40), (-.24, .10), (-.16, -.24)]
    for i in range(6):                                                                                                   # él, pétalos de la flor naranja del templo; ella, plumitas y jazmín
        e(f'Hoja{i}'); k = .115; c0, c1 = ((rgb('#e8620f'), rgb('#ffc24d')) if i % 2 else (rgb('#fff0c8'), rgb('#ffffff'))) if not ella else ((Q.PAVO[1], Q.PAVO[0]) if i % 2 else (rgb('#ffd3e2'), rgb('#ffffff'))); P = np.array([V(x*k, .010*math.cos(x*5), y*k) for x, y in F_]); ce = V(0, .016, -.01)
        for a in range(len(P)): q = np.array([ce, P[a], P[(a + 1) % len(P)]]); n = uni(np.cross(q[1] - q[0], q[2] - q[0])); co = mz(c0, c1, .35 + .6*(a % 2)); m.cara(q, n, co, 'Hojita'); m.cara(q[::-1], -n, mz(c0, co, .6), 'Hojita')
    for l in 'DI':
        e('Fulgor' + l); m.gema(V(0, 0, 0), Z, .045, .055, W1, 'LuzO', n=6)
        for j in range(10): t = 2*math.pi*j/10; o = V(math.cos(t), math.sin(t), 0); m.mechon(o*.01, o, .170 if j % 2 == 0 else .100, .017, .007, W1, W1, arriba=Z, mat='LuzO' if j % 2 == 0 else 'LuzA', quilla=.6, perfil=((0, 1), (.3, .6), (1, 0)), jit=0, jit_p=0)
EFECTOS = ('Corazon', 'Destello', 'Nota', 'Vena', 'Gota', 'Admira', 'Zeta', 'Estrella', 'Nube', 'Lluvia', 'Polvo', 'Coco', 'Cuenco', 'Hoja', 'Fulgor')
def efectos_de(m): return [n for n in m.orden if n.startswith(EFECTOS)]

def _ropa(P, g):
    """La piel que queda adentro de los bombachos y de la túnica se guarda con ellos puestos: al doblar la rodilla se asomaba. El pelo que cede lo dice mau_pelo.despeja."""
    r = np.full(len(P), '', dtype='U16'); g = np.asarray(g); r[(g == 'tronco') & (P[:, 1] > .960) & (P[:, 1] < 1.330)] = 'sin_armadura'
    for l, sg in (('D', 1), ('I', -1)): I_, R_, K_ = (S[z]*V(sg, 1, 1) for z in ('INGLE', 'RODILLA', 'TOBILLO')); a = ((P - I_) @ (R_ - I_))/((R_ - I_) @ (R_ - I_)); t = ((P - R_) @ (K_ - R_))/((K_ - R_) @ (K_ - R_)); r[(g == 'pierna' + l) & (a > .12) & (t < .30)] = 'sin_pantalones'
    return r
def armar(m, h=.0135, hc=.0095, fino=1.0):
    E = C.Postura0(m); S.pop('en_hombros', None); EV.MALLAS.clear(); CADENAS.clear(); C._ropa_encima = _ropa; S['_R'] = SC.cuerpo(m, h, hc, fino); E.cola = [np.asarray(q, float) for q in C.COLA]; R2.colores()
    for q in m.piezas.values(): q['caras'] = [list(c) for c in q['caras']]
    for f in (T.zapatos, NV.pantalones, NV.armadura, T.capucha, T.armas): viste(m, 'ladron', f, m, E)                     # los huesos de la ropa: las caras se van
    m.pieza('AlaD', V(0, 1.300, -.520), 'Torso'); m.pieza('AlaI', V(0, 1.300, -.520), 'Torso'); m.pieza('Aureola', S['HC'] + V(0, .560, -.060), 'Cabeza')
    P_ = {n: q['pivote'] for n, q in m.piezas.items()}; pun = {n: _punta(m, P_, n) for n, q in m.piezas.items() if len(q['caras']) > 1 and ranura_de(q['caras'][0][3]) == 'ladron'}
    for q in m.piezas.values(): q['caras'] = [c for c in q['caras'] if ranura_de(c[3]) != 'ladron']
    with Q.tonos():
        R2._cin.clear()
        for r, f in (('zapatos', Q.zapatos), ('pantalones', Q.pantalones), ('armadura', Q.armadura), ('casco', Q.casco), ('arma', Q.punos)): viste(m, r, f, m, E)
        MP.despeja(m); Q.epico(m, E, viste); Q.legendario(m, E, viste); efectos(m)
    m.piezas['HaloS']['padre'] = 'AlaD'
    P_ = {n: q['pivote'] for n, q in m.piezas.items()}; m.puntas = {**pun, **{h: _punta(m, P_, n) for h, n in (('Bolsa', 'CampanaS'), ('Soga', 'PuntasF'), ('Frasco', 'AmuletoS'))}}       # el hueso quedó sin caras: cuelga lo que lleva encima
    for n, q in m.piezas.items():
        if q['padre'] is None and n != NOMBRE: raise SystemExit(f'sin madre: {n}')
MV.efectos_de = efectos_de
def luz(m, dirs=60, minimo=.60): MV.luz(m, dirs, minimo=minimo, tinte=(1.0, .94, .90))          # el crema se ensucia con poca sombra: va más claro que en los otros
achica, se_ven, SIN_LUZ = EV.achica, MV.se_ven, MV.SIN_LUZ
def construir(con_clips=False, escala=ESCALA, solo=None, luz_=60, h=.0135, hc=.0095):
    m = Modelo(NOMBRE, 5); materiales(m); armar(m, h, hc)
    if luz_: luz(m, luz_)
    if con_clips: import siames_clips as K; K.animar(m, sys.modules[__name__], escala, solo)
    return achica(m, escala)
