"""El gato negro que uno ocupa: el ladrón, él y ella, con todo lo que se pone y listo para moverse.

    import negro_vivo as G; G.quien('ella'); m = G.construir()            un proceso por cada uno: las medidas son globales

Ranuras: casco, armadura, pantalones, zapatos y arma (las dos dagas). «_epico» y «_legendario» son los adornos de esas rarezas, «sin_<ranura>» es el pelo que se ve si esa
ropa no está, «con_<ranura>» el pelo corto que lo reemplaza cuando sí está, y «var_*» las formas para elegir (RASGOS). Sin nada puesto no lleva NADA.
El cuerpo está en negro_cuerpo.py, la ropa en negro_ropa.py y el esqueleto en negro_huesos.py. Lo común sale del Mau (mau_vivo.py) y del Esfinge.
"""
import math, random, sys
import numpy as np
import negro_cuerpo as B
import esfinge as G, esfinge2 as E2, esfinge_ropa as R, esfinge2_ropa as R2, esfinge_cuerpo as C, esfinge_vivo as EV, mau_ropa as TM, mau_vivo as MV, negro_ropa as T
from prismas import *
from raton_ladron import aro, bola
from pano import capsula, elipsoide
X, Y, Z, S = G.X, G.Y, G.Z, G.S
NOMBRE = EV.NOMBRE = MV.NOMBRE = G.NOMBRE = 'Gato_negro'; h_ = C.h_; W1 = V(1, 1, 1); t_ = T.t_
RANURAS = EV.RANURAS; ESCALA = .78
EJES_MANO, EJE_OJO, EJE_COM = G.EJES_MANO, G.EJE_OJO, C.EJE_COM
CADENAS, FALDA, CAPA, Vista, cola_de, nueva_falda, nueva_capa = EV.CADENAS, EV.FALDA, T.CAPA, EV.Vista, EV.cola_de, EV.nueva_falda, T.nueva_capa
viste, ranura_de, cuelga_de, blanda, cristal = EV.viste, EV.ranura_de, EV.cuelga_de, EV.blanda, EV.cristal
RASGOS, formas, VARIANTES = MV.RASGOS, MV.formas, MV.VARIANTES
def quien(q): EV.QUIEN = q; G.sexo(q); R2.colores()

def choques_falda(E): return R2.choques(E, x=.012)
def choques_capa(E, brazos=.150):
    L = R2.choques(E, True, .070)
    for l in 'DI': L += [capsula(E.pos['Antebrazo' + l], E.pos['Mano' + l], brazos, .120), capsula(E.pos['Mano' + l], E.mundo('Mano' + l, E.P['Dedos' + l]), .100, .085)]
    if getattr(E, 'cola', None) is not None: L += [capsula(a_, b_, .170, .165) for a_, b_ in zip(E.cola[:-1], E.cola[1:])]
    return L

# ------------------------------------------------------------------------------ vestir
def armadura(m, E):
    ella = S['ella']; [m.pieza('Hombrera' + l, V(sg*.185, 1.345, -.005), 'Torso') for l, sg in (('D', 1), ('I', -1))]; T.torso(m, E); T.mangas(m, E); (T.petalos if ella else T.placas_cuervo)(m, E); T.hombros(m, E); T.capa(m, E, choques_capa(E)); T.bufanda(m, E); T.bandolera(m, E)
def pantalones(m, E): R2._cin.clear(); EV.campo_falda(m, E); T.faldones(m, E); T.cinto(m, E); T.colgantes(m, E)
def epico(m, E):
    """Cristales de luna en el hombro, la capucha y el filo de las dagas."""
    en = S['en_hombros']
    def hombros():
        for pz, a0, n_ in (('AstroD', 90, 5), ('AstroI', 270, 4)):
            m.en(pz)
            for i in range(n_): a = a0 + (i - (n_ - 1)/2)*19; p, n = en(a, .92); o = V(math.sin(math.radians(a)), 0, math.cos(math.radians(a))); cristal(m, p + n*.035, uni(o*.85 + Y*(.30 + .22*(i % 2))), .145 + .05*(i % 2), .026)
    def corona():
        m.en('Gorro')
        for l, a, k in ((-46, 90, .8), (-24, 92, 1.0), (24, 92, 1.0), (46, 90, .8)): p = R.casco(l, a, .062); n = uni(p - S['O_casco']); cristal(m, p, uni(n + Y*.6), .115*k, .021*k)
    def filos():
        for l in 'DI':
            G_, a, f, s = T.ejes_daga(l); m.en('Daga' + l)
            for i, x in enumerate((.20, .29, .37)): cristal(m, G_ + a*x - f*.030, uni(a*.9 - f*.9), .105 - .016*i, .017)
    viste(m, 'armadura_epico', hombros); viste(m, 'casco_epico', corona); viste(m, 'arma_epico', filos)
def legendario(m, E):
    """La luna llena de luz a la espalda, sombra viva en los tobillos y en las dagas, y tres estrellas sobre la cabeza."""
    ella = S['ella']
    def creciente(m, c, n, u, k, mat, g=.05, ab=128):
        s = np.cross(u, n); se = []; K = 26
        for i in range(K + 1): t = math.radians(mz(-ab, ab, i/K)); o = -s*math.cos(t)*0 + (-u*math.cos(t) + s*math.sin(t)); w = max(.01, .34*(math.cos(t/2.0))**1.2); se.append(np.array([c + o*k, c + o*k*(1 - w*.5) + n*g*k*.5, c + o*k*(1 - w), c + o*k*(1 - w*.5) - n*g*k*.5]))
        m.loft(se, W1, mat, jit=0, jit_p=0)
    def espalda():
        m.pieza('AlaD', V(0, 1.360, -.470), 'Torso'); creciente(m, V(0, 1.360, -.470), -Z, Y, .640, 'LunaLuz')
        m.pieza('AlaI', V(0, 1.360, -.470), 'Torso')
        for i in range(9): t = math.radians(-112 + 28*i); o = -Y*math.cos(t) + X*math.sin(t); cristal(m, V(0, 1.360, -.470) + o*.700, o, .120 if i % 2 == 0 else .070, .017, 'LunaLuz' if i % 2 == 0 else 'Gema')
    def estrellas():
        c = S['HC'] + V(0, .560, -.060); m.pieza('Aureola', c, 'Cabeza')
        for i, (x, y, k) in enumerate(((0, .035, .090), (.150, -.020, .060), (-.150, -.020, .060))): R2.estrella(m, c + V(x, y, .01), Z, Y, k, 'LunaLuz', W1); R2.estrella(m, c + V(x, y, -.01), -Z, Y, k, 'LunaLuz', W1)
    def llama(b, d, up, k, n0, sem):
        az = random.Random(sem)
        for i in range(n0): m.mechon(b + up*.012*i, uni(d + up*az.uniform(.1, .9) + np.cross(d, up)*az.uniform(-.5, .5)), .200*k*az.uniform(.8, 1.2), .034*k, .010, W1, W1, arriba=up, dobla=V(0, .35, 0), quilla=.6, mat='Sombra' if i % 2 else 'Gema', perfil=((0, .6), (.3, 1), (.7, .6), (1, 0)), jit=0, jit_p=0)
    def tobillos():
        for l, sg in (('D', 1), ('I', -1)): m.en('Zapato' + l); llama(S['TOBILLO']*V(sg, 1, 1) + V(sg*.080, .020, -.060), uni(V(sg*.5, .3, -.8)), V(0, 1, 0), 1.0, 6, 3)
    def filos():
        for l in 'DI': G_, a, f, s = T.ejes_daga(l); m.en('Daga' + l); [llama(G_ + a*x - f*.026, uni(a*.35 - f), a, .62, 3, 5 + i) for i, x in enumerate((.17, .28, .39))]
    viste(m, 'armadura_legendario', espalda); viste(m, 'casco_legendario', estrellas); viste(m, 'zapatos_legendario', tobillos); viste(m, 'arma_legendario', filos)

# ------------------------------------------------------------------------------ lo que aparece: emociones, gracias y dagas sueltas
def moneda(m, c=V(0, 0, 0), r=.070, n=Z):
    disco(m, c - n*.007, n, r, .014, t_('G1'), 'Metal', n=16)
from raton_ladron import disco
def efectos(m):
    EV._emociones(m); e = lambda n: m.pieza(n, (0, 0, 0), NOMBRE, .002)
    e('Moneda'); m.loft([ovalo(V(0, 0, z), X, Y, r, r, n=16, p=2, fase=.5) for z, r in ((-.010, .066), (-.008, .074), (.008, .074), (.010, .066))], lambda u, k, c, n: mz(t_('G2'), t_('G0'), .55 + .4*n[1]), 'Metal', jit=.02); T.luna(m, V(0, 0, .010), Z, Y, .044, ojo=False); T.luna(m, V(0, 0, -.010), -Z, Y, .044, ojo=False)
    for i in range(6): e(f'DagaX{i}'); T.daga_chica(m, V(0, 0, -.02), Z, Y, 1.55)                                         # las de lanzar: apuntan a +Z
    e('Cascabel'); bola(m, V(0, 0, 0), .075, t_('G1'), 'Metal', n=12); aro(m, V(0, 0, 0), Y, .076, .010, t_('G2'), n=16); m.tubo([V(-.045, -.040, .055), V(0, -.045, .072), V(.045, -.040, .055)], [.010]*3, t_('U1'), 'Metal', n=5); aro(m, V(0, .088, 0), X, .022, .008, t_('G1'), n=10)
    e('Bomba'); bola(m, V(0, 0, 0), .078, t_('M4'), 'Cuero', n=12); aro(m, V(0, 0, 0), uni(V(.2, 1, 0)), .079, .011, t_('I1'), n=16); m.tubo([V(0, .075, 0), V(.012, .115, 0)], [.010, .009], rgb('#d8c08a'), 'Hilo', n=5); m.gema(V(.016, .130, 0), Y, .022, .034, W1, 'Ojito', n=6)
    e('Saco'); m.loft([ovalo(V(0, h, 0), X, Z, a, a, n=12, p=2.1, fase=.5) for h, a in ((-.085, .040), (-.066, .078), (-.010, .090), (.045, .060), (.066, .032), (.092, .056))], tn_(rgb('#8a3a1e'), rgb('#d9713a')), 'Tela', jit=.05)
    for i in range(6): e(f'Hoja{i}'); m.gema(V(0, 0, 0), Y, .030, .040, W1, 'Sombra' if i % 2 else 'Gema', n=6)             # jirones de sombra
    for l in 'DI': e('Fulgor' + l); m.gema(V(0, 0, 0), Z, .030, .040, W1, 'LunaLuz', n=4); [m.mechon(V(math.cos(t), math.sin(t), 0)*.01, V(math.cos(t), math.sin(t), 0), .150 if j % 2 == 0 else .080, .014, .006, W1, W1, arriba=Z, mat='LunaLuz', quilla=.6, perfil=((0, 1), (.3, .6), (1, 0)), jit=0, jit_p=0) for j, t in enumerate(math.pi*k/4 for k in range(8))]                                     # el destello del filo
tn_ = T.tn
EFECTOS = ('Corazon', 'Destello', 'Nota', 'Vena', 'Gota', 'Admira', 'Zeta', 'Estrella', 'Nube', 'Lluvia', 'Polvo', 'Moneda', 'DagaX', 'Cascabel', 'Bomba', 'Saco', 'Hoja', 'Fulgor')
def efectos_de(m): return [n for n in m.orden if n.startswith(EFECTOS)]

# ------------------------------------------------------------------------------ armar todo
def materiales(m): EV.materiales(m); T.materiales(m); B.materiales(m)
def _ropa(P, g):
    r = MV._ropa(P, g); g = np.asarray(g); y = P[:, 1]
    for l, sg in (('D', 1), ('I', -1)): pass
    return r
C._ropa_encima = _ropa
def armar(m, h=.0135, hc=.0095, fino=1.0):
    E = C.Postura0(m); S.pop('en_hombros', None); EV.MALLAS.clear(); CADENAS.clear(); S['_R'] = B.cuerpo(m, h, hc, fino); E.cola = [np.asarray(q, float) for q in C.COLA]; R2.colores()
    viste(m, 'zapatos', T.zapatos, m, E); viste(m, 'pantalones', pantalones, m, E); viste(m, 'armadura', armadura, m, E); viste(m, 'casco', T.capucha, m, E); viste(m, 'arma', T.armas, m, E); B.MP.despeja(m); epico(m, E); legendario(m, E); efectos(m)
    for n, q in m.piezas.items():
        if q['padre'] is None and n != NOMBRE: raise SystemExit(f'sin madre: {n}')
MV.efectos_de = efectos_de
luz, achica, se_ven, SIN_LUZ = MV.luz, EV.achica, MV.se_ven, MV.SIN_LUZ
def construir(con_clips=False, escala=ESCALA, solo=None, luz_=60, h=.0135, hc=.0095):
    m = Modelo(NOMBRE, 5); materiales(m); armar(m, h, hc)
    if luz_: luz(m, luz_)
    if con_clips: import negro_clips as K; K.animar(m, sys.modules[__name__], escala, solo)
    return achica(m, escala)
