"""El Angora que uno ocupa: el clérigo, él y ella, con todo lo que se pone y listo para moverse.

    import angora2_vivo as G; G.quien('ella'); m = G.construir()            un proceso por cada uno: las medidas son globales

El cuerpo es el de angora2_cuerpo.py. Los huesos de la ropa y del bastón son los del Esfinge (esfinge_vivo.py): se arma su ropa, se le sacan las caras y quedan los huesos;
encima va la del Angora (angora2_ropa.py). Así sirven sus posturas con bastón, su falda y su capa con el tajo para la cola.
Ranuras: casco, armadura, pantalones, zapatos y arma (el bastón); «_epico» y «_legendario», «sin_<ranura>» y «var_*», como en las otras razas. Sin nada puesto no lleva NADA.
"""
import math, random, sys
import numpy as np
import angora2_cuerpo as AC, negro_cuerpo as NB, mau_cuerpo as B, mau_pelo as MP, mau_vivo as MV, esfinge_vivo as EV, esfinge as G, esfinge_cuerpo as C, esfinge_ropa as R, esfinge2_ropa as R2, negro_ropa as T, angora2_ropa as Q
import bipedo, esfinge_huesos as EH
from bipedo import punta as _punta
from prismas import *
X, Y, Z, S = G.X, G.Y, G.Z, G.S
NOMBRE = EV.NOMBRE = MV.NOMBRE = G.NOMBRE = 'Angora'; h_ = C.h_; W1 = V(1, 1, 1); t_ = T.t_
def _pu(m, P, n): return m.puntas[n] if n in getattr(m, 'puntas', {}) else _punta(m, P, n)
bipedo.punta = EH.punta = _pu                                                                                             # la punta de cada hueso, aunque ya no tenga caras
RANURAS = EV.RANURAS; ESCALA = .78
EJES_MANO, EJE_OJO, EJE_COM = G.EJES_MANO, G.EJE_OJO, C.EJE_COM
CADENAS, FALDA, CAPA, MANGA, Vista, cola_de, nueva_falda, nueva_capa, nueva_manga = EV.CADENAS, EV.FALDA, EV.CAPA, EV.MANGA, EV.Vista, EV.cola_de, EV.nueva_falda, EV.nueva_capa, EV.nueva_manga
viste, ranura_de, cuelga_de, blanda, cristal, _ejes_arma = EV.viste, EV.ranura_de, EV.cuelga_de, EV.blanda, EV.cristal, EV._ejes_arma
RASGOS, formas, VARIANTES = MV.RASGOS, MV.formas, MV.VARIANTES
choques_falda, choques_manga = EV.choques_falda, EV.choques_manga
def choques_capa(E, **k):
    """Las alas cuelgan por fuera de la falda, que en estos dos es ancha."""
    a, b, c = (.425, .44, .370) if not S['ella'] else (.450, .44, .400); return EV.choques_capa(E, **k) + [EV.elipsoide(E.mundo('Cadera', V(0, .420, -.005)), E.W['Cadera'], (a, b, c))]
def quien(q): EV.QUIEN = q; G.sexo(q); R2.colores()
def materiales(m): EV.materiales(m); T.materiales(m); Q.materiales(m); AC.materiales(m)
EFECTOS = ('Corazon', 'Destello', 'Nota', 'Vena', 'Gota', 'Admira', 'Zeta', 'Estrella', 'Nube', 'Lluvia', 'Polvo', 'Plumita', 'Hojita', 'Polilla', 'SelloA', 'SelloM')
def efectos_de(m): return [n for n in m.orden if n.startswith(EFECTOS)]
MV.efectos_de = efectos_de
def sello(m, R_, n, arriba, fino=1.0):
    """El sello de su magia: seis tulipanes de tres plumas en ronda, con las puntas hacia afuera, entre dos aros."""
    a, b = marco(n, arriba)[:2]; q = lambda r, t, z=0.0: (a*math.cos(t) + b*math.sin(t))*r*R_ + n*z*R_
    for r, g in ((.60, .010), (.98, .013), (.925, .006)): h = [q(r, 2*math.pi*i/60) for i in range(60)]; m.tubo(h + h[:2], [g*R_*fino]*62, W1, 'LuzQ', n=4, jit=0, jit_p=0)
    for i in range(6):
        t = 2*math.pi*i/6; o = uni(q(1, t)); s = np.cross(n, o)
        for e, k, w in ((0, .33, .070), (1, .27, .050), (-1, .27, .050)): Q.petalo(m, q(.605, t) + s*e*.030*R_, uni(o + s*e*.62), n, k*R_, w*R_, -.9*e, mat='LuzP' if e == 0 else 'LuzQ', K=6, g=.10)
        t += math.pi/6; o = uni(q(1, t)); s = np.cross(n, o); Q.petalo(m, q(.18, t), o, n, .40*R_, .050*R_, 0, mat='LuzP', K=6, g=.10)
        for e in (1, -1): Q.petalo(m, q(.64, t) + s*e*.012*R_, uni(o*.4 + s*e), n, .16*R_, .026*R_, .6*e, mat='LuzQ', K=5, g=.10)
def efectos(m):
    """Lo que aparece en sus movimientos: las emociones, plumitas, pétalos, la polilla de luz que ronda la lámpara, el sello del suelo y el de la palma, y el brillo del bastón."""
    EV._emociones(m); ella = S['ella']; e = lambda n, pa=NOMBRE: m.pieza(n, (0, 0, 0), pa, .002); az = random.Random(5); pc = Q.plumas_()
    for i in range(8): e(f'Plumita{i}'); L = .20 + .05*(i % 3); x, zn = Q.recta(V(0, -L*.5, 0), Y, Z, L, 7, .22*(1 if i % 2 else -1), .12); Q.pluma(m, x, zn, .034, pc if i % 3 else (pc[0], pc[0], pc[1], pc[2]), 'Pluma', filo=None, cana=.0040)
    C_ = ((Q.CORAL[2], Q.CORAL[0]), (rgb('#f7629f'), rgb('#ffd3e6')), (rgb('#ffd45c'), rgb('#fff6c4'))) if ella else ((rgb('#1b469f'), rgb('#7fb2ff')), (Q.CORAL[2], Q.CORAL[0]), (rgb('#15808d'), rgb('#97f4ea')))
    for i in range(8): e(f'Hojita{i}'); Q.petalo(m, V(0, -.055, 0), Y, Z, .115, .040, .5 if i % 2 else -.5, C_[i % 3], g=.30, mat='Flor', K=7, cae=.35)
    e('Polilla'); m.loft([ovalo(V(0, 0, z), X, Y, r, r, n=7, p=2, fase=.5) for z, r in ((-.060, .006), (-.030, .017), (.004, .020), (.026, .015), (.040, .017), (.056, .006))], W1, 'LuzQ', jit=0, jit_p=0)
    for sg in (1, -1):
        m.tubo([V(sg*.006, .008, .050), V(sg*.024, .034, .078), V(sg*.040, .044, .080)], [.003, .003, .005], W1, 'LuzP', n=4, jit=0); n_ = 'Polilla' + ('D' if sg > 0 else 'I'); m.pieza(n_, (0, 0, 0), 'Polilla', 1.0)
        for d, L, w, mt in ((V(sg, 0, .42), .150, .058, 'LuzP'), (V(sg, 0, -.50), .105, .050, 'LuzQ')): x, zn = Q.recta(V(sg*.010, .012, .010), uni(d), Y, L, 6, 0, 0); Q.pluma(m, x, zn, w, None, mt, cana=0, g=.10, pf=((0, .25), (.35, .8), (.7, 1.0), (.9, .7), (1, .15)))
    e('SelloA'); sello(m, 1.0, Y, Z); e('SelloM'); sello(m, .30, Z, Y, 1.5)
    if 'FarolB' in m.piezas or 'Cubo' in m.piezas:                                                                        # el brillo de la luz del bastón: crece cuando junta magia
        G_, a, f, n = EV._ejes_arma(); pa = 'Cubo' if ella else 'FarolB'; c = G_ + a*S['foco_h'] if ella else m.piezas['FarolB']['pivote'] - a*.345; m.pieza('LuzB', c.copy(), pa, .002)
        for i in range(20): t = 2*math.pi*(i/12 if i < 12 else (i - 11.5)/8); o = uni((n if i < 12 else f)*math.cos(t) + a*math.sin(t)); m.mechon(c + o*.02, o, .46 if i % 3 == 0 else .27, .030, .012, W1, W1, arriba=f if i < 12 else n, mat='LuzQ|arma' if i % 3 else 'LuzP|arma', quilla=.6, perfil=((0, 1), (.3, .6), (1, 0)), jit=0, jit_p=0)
SOBRAN = ('Punta', 'Farol', 'Papeles', 'Grimorio', 'Estuche', 'Embozo', 'Broche', 'Sello', 'Astro', 'Canillera', 'Sandalia', 'Aro0', 'Aro1', 'Aro2', 'Llama', 'Chispas', 'Cinto', 'Enagua', 'Pano', 'Faldon', 'Estola', 'Tunica', 'Pelerina', 'Venda', 'Capa', 'Capucha', 'Cogotera', 'Velo', 'Lazo', 'Libro', 'Tapa', 'Pagina', 'Runa', 'Chispita', 'Mota', 'Flor', 'Piso', 'Palma', 'Brillo')
def poda(m):
    """Los huesos de la ropa del mago que se quedaron sin nada encima."""
    while True:
        ma = {q['padre'] for q in m.piezas.values()}; L = [n for n, q in m.piezas.items() if not q['caras'] and n not in ma and (n.startswith(SOBRAN) or n in ('MangaD', 'MangaI'))]
        if not L: return
        for n in L: m.piezas.pop(n); m.orden.remove(n); m.blandas.pop(n, None)

def _ropa(P, g):
    """La piel que queda adentro de la túnica se guarda con ella puesta. El pelo que cede lo dice mau_pelo.despeja."""
    P = np.asarray(P, float); r = np.full(len(P), '', dtype='U16'); g = np.asarray(g); r[(g == 'tronco') & (P[:, 1] > .960) & (P[:, 1] < 1.330)] = 'sin_armadura'
    for l, sg in (('D', 1), ('I', -1)): I_, R_, K_ = (S[z]*V(sg, 1, 1) for z in ('INGLE', 'RODILLA', 'TOBILLO')); a = ((P - I_) @ (R_ - I_))/((R_ - I_) @ (R_ - I_)); t = ((P - R_) @ (K_ - R_))/((K_ - R_) @ (K_ - R_)); r[(g == 'pierna' + l) & (a > .06) & (t < .50)] = 'sin_pantalones'          # bajo la falda larga no se ven: al levantar la rodilla la atravesaban
    return r
def huesos(m, h=.0135, hc=.0095, fino=1.0):
    """El cuerpo y los huesos de todo lo que se pone. Devuelve la postura de reposo."""
    E = C.Postura0(m); S.pop('en_hombros', None); EV.MALLAS.clear(); CADENAS.clear(); MANGA.clear(); C._ropa_encima = _ropa; S['_R'] = AC.cuerpo(m, h, hc, fino); E.cola = [np.asarray(q, float) for q in C.COLA]; R2.colores()
    for q in m.piezas.values(): q['caras'] = [list(c) for c in q['caras']]
    R2.pegada(m, ())
    for f in (EV.zapatos, EV.pantalones, EV.armadura, EV.casco): viste(m, 'mago', f, m, E)                                # los huesos de la ropa: las caras se van
    viste(m, 'mago', EV.baston, m); viste(m, 'mago', EV.legendario, m, E)
    P_ = {n: q['pivote'] for n, q in m.piezas.items()}; m.puntas = {n: _punta(m, P_, n) for n, q in m.piezas.items() if len(q['caras']) > 1 and ranura_de(q['caras'][0][3]).startswith('mago')}
    for q in m.piezas.values(): q['caras'] = [c for c in q['caras'] if not ranura_de(c[3]).startswith(('mago', 'armadura_', 'casco_', 'zapatos_'))]
    for n in [n for n in m.blandas if not m.piezas[n]['caras'] and n in ('Tunica', 'Pelerina', 'Capa', 'Capucha', 'Cogotera', 'Estola', 'Enagua')]: m.blandas.pop(n)
    return E
def ropa(m, E):
    with Q.tonos():
        R2._cin.clear(); m.mats.setdefault('Pelaje|sin_zapatos', m.mats['Pelaje'])
        for n in [a + l for a in ('Pie', 'Garra', 'PeloPie') for l in 'DI']:                                              # las babuchas son cerradas: el pie se guarda entero
            for c in m.piezas[n]['caras']:
                if '|' not in c[3]: b = c[3] + '|sin_zapatos'; m.mats.setdefault(b, m.mats[c[3]]); c[3] = b
        for r, f in (('zapatos', Q.zapatos), ('pantalones', Q.pantalones), ('armadura', Q.armadura), ('casco', Q.casco), ('arma', Q.baston)): viste(m, r, f, m, E)
        MP.despeja(m); AC.gola_vestida(m, E); Q.epico(m, E, viste); Q.legendario(m, E, viste)
        for z in ('LuzP', 'LuzQ'): m.mats.setdefault(z + '|arma', m.mats[z])
        efectos(m)
    poda(m); [m.puntas.pop(n) for n in list(m.puntas) if n not in m.piezas or len(m.piezas[n]['caras']) > 1]          # lo que ya tiene lo suyo encima se mide de nuevo
    for n, q in m.piezas.items():
        if q['padre'] is None and n != NOMBRE: raise SystemExit(f'sin madre: {n}')
def armar(m, h=.0135, hc=.0095, fino=1.0): ropa(m, huesos(m, h, hc, fino))
CLAROS = dict(PeloCola=.62, PielCola=.62, Pincel=.62, PeloCabeza=.55, Gola=.40, GolaV=.45, Pelaje=.35, Mejillas=.40)                    # el blanco se ensucia con la sombra de los rincones: aquí se le devuelve parte
def luz(m, dirs=60, minimo=.60, tinte=None):
    ca = {n: (CLAROS.get(n) or (.45 if n.startswith(('AlaP', 'AlitaA')) else 0)) for n in m.piezas}; an = {n: [np.array(c[2], float) for c in m.piezas[n]['caras']] for n, k in ca.items() if k}; MV.luz(m, dirs, minimo=minimo, tinte=tinte or ((.93, .95, 1.0) if not S['ella'] else (1.0, .93, .96)))
    for n, L in an.items():
        for c, v in zip(m.piezas[n]['caras'], L):
            c[2] = mz(np.asarray(c[2], float), v, ca[n]); l = float(np.dot(c[2], (.3, .5, .2)))
            if n in ('PeloCabeza', 'Gola', 'GolaV', 'Pelaje') and l < .66: c[2] = mz(c[2], G.K2, min(.85, (.66 - l)/.22))          # ni el envés de los mechones baja del celeste (o rosado) claro
achica, se_ven, SIN_LUZ = EV.achica, MV.se_ven, MV.SIN_LUZ
def construir(con_clips=False, escala=ESCALA, solo=None, luz_=60, h=.0135, hc=.0095):
    m = Modelo(NOMBRE, 5); materiales(m); armar(m, h, hc)
    if luz_: luz(m, luz_)
    if con_clips: import angora2_clips as K; K.animar(m, sys.modules[__name__], escala, solo)
    return achica(m, escala)
