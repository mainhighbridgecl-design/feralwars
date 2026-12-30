"""El Maine Coon guerrero del estilo nuevo, él y ella, con todo lo que se pone. Se arma como el Angora de main (angora2_vivo.py): primero los huesos de la ropa del Esfinge, sin sus
caras, y encima la ropa propia (maine2_ropa.py). Así sirven su falda y su capa con el tajo para la cola.

    import maine2_vivo as G; G.quien('ella'); m = G.construir()            un proceso por cada uno: las medidas son globales

Estado: DISEÑO para que Rober lo mire (30-dic-2026). No está en el juego ni tiene animaciones propias; las posturas de las láminas están en maine2_poses.py y las láminas en maine2_boceto/.
Necesita angora2_ropa.py, que llega con main: en una rama que todavía no lo tenga, no corre.
"""
import math, random, sys
import numpy as np
import maine2_cuerpo as AC, negro_cuerpo as NB, mau_cuerpo as B, mau_pelo as MP, mau_vivo as MV, esfinge_vivo as EV, esfinge as G, esfinge_cuerpo as C, esfinge_ropa as R, esfinge2_ropa as R2, negro_ropa as T, maine2_ropa as Q
import bipedo
from bipedo import punta as _punta
from prismas import *
from pano import elipsoide, capsula
X, Y, Z, S = G.X, G.Y, G.Z, G.S
NOMBRE = EV.NOMBRE = MV.NOMBRE = G.NOMBRE = 'Maine_Coon'; h_ = C.h_; W1 = V(1, 1, 1); t_ = T.t_
RANURAS = EV.RANURAS; ESCALA = .78
EJES_MANO, EJE_OJO, EJE_COM = G.EJES_MANO, G.EJE_OJO, C.EJE_COM
CADENAS, FALDA, CAPA, MANGA, Vista, cola_de, nueva_falda, nueva_capa = EV.CADENAS, EV.FALDA, EV.CAPA, EV.MANGA, EV.Vista, EV.cola_de, EV.nueva_falda, EV.nueva_capa
viste, ranura_de = EV.viste, EV.ranura_de
def quien(q): EV.QUIEN = q; G.sexo(q); R2.colores()
def choques(E, manto=False, x=0.0):
    """Con qué chocan la falda y la capa: las medidas de este cuerpo, que es más ancho que los demás."""
    b = lambda pz, q, r: elipsoide(E.mundo(pz, q), E.W[pz], r); el = not S['ella']; h = .275 if el else .240; L = [b('Cadera', V(0, .800, -.020), (h + x, .16, .245 + x)), b('Torso', V(0, 1.05, .006), (.290 if el else .225, .25, .260 if el else .235))]; ml, cl = (.176, .116) if el else (.150, .100)
    for l in 'DI': L += [capsula(E.pos['Muslo' + l], E.pos['Canilla' + l], ml + x, cl + .012 + x), capsula(E.pos['Canilla' + l], E.pos['Pie' + l], cl + .020 + x, cl + x), capsula(E.pos['Pie' + l] - V(0, .06, 0), E.pos['Garra' + l], .110, .110)]
    for l in 'DI': r, mu, pi_ = E.pos['Canilla' + l], E.pos['Muslo' + l], E.pos['Pie' + l]; k = .168 if el else .150; L += [capsula(r + (mu - r)*.16, r + (pi_ - r)*.10, k + x, k + x)]          # la rodillera: la falda le pasa por encima
    me = lambda n: (E.pos[n + 'D'] + E.pos[n + 'I'])/2; L += [capsula(me('Muslo'), me('Canilla') + E.W['Cadera'][:, 2]*.02, .165 + x, .135 + x), capsula(me('Canilla') + E.W['Cadera'][:, 2]*.02, me('Pie') + V(0, .06, 0), .135 + x, .110 + x)]
    if manto:
        L += [b('Torso', V(0, 1.250, -.010), (.400 if el else .345, .21, .335 if el else .300)), b('Cadera', V(0, .660, -.020), (.480 if el else .445, .32, .455 if el else .430))]          # la capa pasa por fuera de las escarcelas
        for l in 'DI': L += [capsula(E.pos['Brazo' + l], E.pos['Antebrazo' + l], .176 if el else .155, .170 if el else .150)]
    if getattr(E, 'cola', None) is not None: L += [capsula(E.cola[i], E.cola[i + 1], .120, .105) for i in range(min(4, len(E.cola) - 1))]
    return L
R2.choques = R.choques = choques
choques_falda = EV.choques_falda
def choques_capa(E, brazos=.170): return EV.choques_capa(E, brazos=brazos if not S['ella'] else .150)
def materiales(m): EV.materiales(m); T.materiales(m); Q.materiales(m); AC.materiales(m)
MV.efectos_de = EV.efectos_de = lambda m: []
SOBRAN = ('Punta', 'Farol', 'Papeles', 'Grimorio', 'Estuche', 'Embozo', 'Broche', 'Sello', 'Astro', 'Canillera', 'Sandalia', 'Aro0', 'Aro1', 'Aro2', 'Llama', 'Chispas', 'Cinto', 'Enagua', 'Pano', 'Faldon', 'Estola', 'Tunica', 'Pelerina', 'Venda', 'Capa', 'Capucha', 'Cogotera', 'Velo', 'Lazo', 'Libro', 'Tapa', 'Pagina', 'Runa', 'Chispita', 'Mota', 'Flor', 'Piso', 'Palma', 'Brillo', 'Frasco', 'Boca', 'AroManga', 'Manga', 'Baston', 'Cubo', 'Campana', 'Cinta', 'Gargantilla', 'Aureola', 'Ala')
def poda(m):
    while True:
        ma = {q['padre'] for q in m.piezas.values()}; L = [n for n, q in m.piezas.items() if not q['caras'] and n not in ma and n.startswith(SOBRAN)]
        if not L: return
        for n in L: m.piezas.pop(n); m.orden.remove(n); m.blandas.pop(n, None)
def _ropa(P, g):
    """La piel que queda debajo de la armadura se guarda con ella puesta. El pelo que cede lo dice mau_pelo.despeja."""
    P = np.asarray(P, float); r = np.full(len(P), '', dtype='U16'); g = np.asarray(g); r[(g == 'tronco') & (P[:, 1] > .900) & (P[:, 1] < 1.400)] = 'sin_armadura'; r[(g == 'tronco') & (P[:, 1] <= .900) & (P[:, 1] > .790)] = 'sin_pantalones'
    for l, sg in (('D', 1), ('I', -1)):
        H, Co, M, I_, R_, K_ = (S[z]*V(sg, 1, 1) for z in ('HOMBRO', 'CODO', 'MUNECA', 'INGLE', 'RODILLA', 'TOBILLO')); q = g == 'brazo' + l; t = ((P - Co) @ (M - Co))/((M - Co) @ (M - Co)); r[q & (t < .88)] = 'sin_armadura'
        a = ((P - I_) @ (R_ - I_))/((R_ - I_) @ (R_ - I_)); t = ((P - R_) @ (K_ - R_))/((K_ - R_) @ (K_ - R_)); r[(g == 'pierna' + l) & (a > .12) & (t < .06)] = 'sin_pantalones'; r[(g == 'pierna' + l) & (t >= .06) & (t < .92)] = 'sin_zapatos'
    return r
def huesos(m, h=.0135, hc=.0095, fino=1.0):
    E = C.Postura0(m); S.pop('en_hombros', None); EV.MALLAS.clear(); CADENAS.clear(); MANGA.clear(); C._ropa_encima = _ropa; S['_R'] = AC.cuerpo(m, h, hc, fino); E.cola = [np.asarray(q, float) for q in C.COLA]; R2.colores()
    for q in m.piezas.values(): q['caras'] = [list(c) for c in q['caras']]
    R2.pegada(m, ()); R2._cin.clear()
    for f in (EV.zapatos, EV.pantalones, EV.armadura, EV.casco): viste(m, 'mago', f, m, E)                                # los huesos de la ropa: las caras se van
    for q in m.piezas.values(): q['caras'] = [c for c in q['caras'] if not ranura_de(c[3]).startswith(('mago', 'armadura_', 'casco_', 'zapatos_'))]
    for n in [n for n in m.blandas if not m.piezas[n]['caras'] and n in ('Tunica', 'Pelerina', 'Capa', 'Capucha', 'Cogotera', 'Estola', 'Enagua')]: m.blandas.pop(n)
    return E
def ropa(m, E):
    with Q.tonos():
        R2._cin.clear()
        for r, f in (('zapatos', Q.zapatos), ('pantalones', Q.pantalones), ('armadura', Q.armadura), ('casco', Q.casco), ('arma', Q.armas)): viste(m, r, f, m, E)
        MP.despeja(m); AC.melena(m, S['F2'], E, vestida=True)
    poda(m)
def armar(m, h=.0135, hc=.0095, fino=1.0): E = huesos(m, h, hc, fino); ropa(m, E); return E
CLAROS = dict(MelenaV=.25, Melena=.20, Corona=.20, PeloCola=.18, PeloCabeza=.20)                                         # a los mechones se les devuelve parte de la luz que les quita la sombra de los rincones
def luz(m, dirs=60, minimo=.52, tinte=None):
    an = {n: [np.array(c[2], float) for c in m.piezas[n]['caras']] for n in CLAROS if n in m.piezas}; MV.luz(m, dirs, minimo=minimo, tinte=tinte or (1.0, .93, .90))
    for n, L in an.items():
        for c, v in zip(m.piezas[n]['caras'], L): c[2] = mz(np.asarray(c[2], float), v, CLAROS[n])
def se_ven(puesto): return {''} | {'sin_' + r for r in RANURAS if r not in puesto} | set(puesto) | {'con_' + r for r in puesto} | {'var_mordida', 'var_cicatriz'}
def construir(luz_=60, h=.0135, hc=.0095):
    m = Modelo(NOMBRE, 5); materiales(m); armar(m, h, hc)
    if luz_: luz(m, luz_)
    return m
