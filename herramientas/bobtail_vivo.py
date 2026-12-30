"""El Bobtail japonés que uno ocupa: el samurái, él y ella, con todo lo que se pone y listo para moverse.

    import bobtail_vivo as G; G.quien('ella'); m = G.construir()            un proceso por cada uno: las medidas son globales

Ranuras: casco, armadura, pantalones (con las vainas), zapatos y arma (la katana). «_epico» y «_legendario» son los adornos de esas rarezas, «sin_<ranura>» es el pelo que se ve
si esa ropa no está, «con_<ranura>» el pelo corto que lo reemplaza cuando sí está, y «var_*» las formas para elegir (RASGOS). Sin nada puesto no lleva NADA.
El cuerpo está en bobtail_cuerpo.py, la ropa en bobtail_ropa.py y el esqueleto en bobtail_huesos.py. Lo común sale del gato negro, del Mau y del Esfinge.
"""
import math, random, sys
import numpy as np
import bobtail_cuerpo as B
import esfinge as G, esfinge2 as E2, esfinge_ropa as R, esfinge2_ropa as R2, esfinge_cuerpo as C, esfinge_vivo as EV, mau_ropa as TM, mau_vivo as MV, bobtail_ropa as T
from prismas import *
from raton_ladron import aro, bola
from pano import capsula, elipsoide
X, Y, Z, S = G.X, G.Y, G.Z, G.S
NOMBRE = EV.NOMBRE = MV.NOMBRE = G.NOMBRE = 'Bobtail'; h_ = C.h_; W1 = V(1, 1, 1); t_ = T.t_
RANURAS = EV.RANURAS; ESCALA = .78
EJES_MANO, EJE_OJO, EJE_COM = G.EJES_MANO, G.EJE_OJO, C.EJE_COM
CADENAS, FALDA, CAPA, Vista, cola_de, nueva_falda, nueva_capa = EV.CADENAS, EV.FALDA, T.CAPA, EV.Vista, EV.cola_de, EV.nueva_falda, T.nueva_capa
viste, ranura_de, cuelga_de, blanda, cristal = EV.viste, EV.ranura_de, EV.cuelga_de, EV.blanda, EV.cristal
RASGOS, formas, VARIANTES = MV.RASGOS, MV.formas, MV.VARIANTES
def quien(q): EV.QUIEN = q; G.sexo(q); R2.colores()

def choques_falda(E): return R2.choques(E, x=.012) + ([capsula(*E.vaina, .100, .086)] if getattr(E, 'vaina', None) is not None else [])                    # la falda pasa por debajo de la vaina
def choques_capa(E, brazos=.150):
    L = R2.choques(E, True, .070)
    for l in 'DI': L += [capsula(E.pos['Antebrazo' + l], E.pos['Mano' + l], brazos, .120), capsula(E.pos['Mano' + l], E.mundo('Mano' + l, E.P['Dedos' + l]), .100, .085)]
    if getattr(E, 'cola', None) is not None: c, r1 = B.POM(); L += [capsula(E.cola[0], c, .120, r1 + .045)]
    if getattr(E, 'vaina', None) is not None: L += [capsula(*E.vaina, .070, .060)]
    return L

# ------------------------------------------------------------------------------ vestir
def armadura(m, E): T.armadura(m, E, choques_capa(E))
def pantalones(m, E): T.pantalones(m, E); viste(m, 'arma', T.vaina, m, E)
def flama(m, b, d, up, k, n0, sem, mats=('Sombra', 'Gema')):
    az = random.Random(sem)
    for i in range(n0): m.mechon(b + up*.012*i, uni(d + up*az.uniform(.1, .9) + np.cross(d, up)*az.uniform(-.5, .5)), .200*k*az.uniform(.8, 1.2), .034*k, .010, W1, W1, arriba=up, dobla=V(0, .35, 0), quilla=.6, mat=mats[i % 2], perfil=((0, .6), (.3, 1), (.7, .6), (1, 0)), jit=0, jit_p=0)
def epico(m, E):
    """Cristales en las hombreras, en la frente y en la guarda de la katana."""
    def hombros():
        for l, sg in (('D', 1), ('I', -1)):
            H = S['HOMBRO']*V(sg, 1, 1); m.en('AstroD' if sg > 0 else 'AstroI')
            for i, z in enumerate((-.105, -.050, .005, .060, .110)): cristal(m, H + V(sg*(.150 if not S['ella'] else .130), .060, z), uni(V(sg*.75, .75 + .2*(i % 2), z*2.2)), .150 + .055*(i % 2), .026)
    def corona():
        m.en('Gorro')
        for l, a, k in ((-56, 84, .8), (-36, 80, 1.0), (36, 80, 1.0), (56, 84, .8)): p = R.casco(l, a, .062); n = uni(p - S['O_casco']); cristal(m, p, uni(n + Y*.7), .120*k, .022*k)
    def filo():
        G_, a, f, s = T.ejes_katana(); m.en('Mandoble'); x0 = T.GUARDA
        for i, (x, y) in enumerate(((.045, 1), (.095, 1), (.045, -1), (.090, -1))): cristal(m, G_ + a*(x0 + x) + f*y*.030, uni(a*.9 + f*y*.8), .110 - .02*(i % 2), .018)
    viste(m, 'armadura_epico', hombros); viste(m, 'casco_epico', corona); viste(m, 'arma_epico', filo)
def legendario(m, E):
    """Él, el sol naciente de luz a la espalda. Ella, un cerco de flores de cerezo encendidas. Los dos, fuego en los tobillos y en el lomo de la hoja."""
    ella = S['ella']; c = V(0, 1.400, -.500)
    def anillo(m, c, n, u, r, w, mat, K=40):
        s = np.cross(u, n); o = [u*math.cos(2*math.pi*i/K) + s*math.sin(2*math.pi*i/K) for i in range(K + 1)]; m.loft([np.array([c + q*(r - w), c + q*r + n*.012, c + q*(r + w), c + q*r - n*.012]) for q in o], W1, mat, (False, False), jit=0, jit_p=0)
    def espalda():
        m.pieza('AlaD', c.copy(), 'Torso'); m.pieza('AlaI', c.copy(), 'Torso')
        if not ella:
            m.en('AlaD'); anillo(m, c, -Z, Y, .560, .030, 'LunaLuz'); anillo(m, c, -Z, Y, .490, .010, 'Gema'); m.en('AlaI')
            for i in range(16):
                t = 2*math.pi*i/16; o = Y*math.cos(t) + X*math.sin(t); p = np.cross(o, Z); L = .230 if i % 2 == 0 else .130; w = .046 if i % 2 == 0 else .030; b = c + o*.610; q = [b - p*w*.6, b + o*L*.35 - p*w, b + o*L, b + o*L*.35 + p*w, b + p*w*.6]; m.loft([np.array(q) - Z*.010, np.array(q) + Z*.010], W1, 'LunaLuz' if i % 2 == 0 else 'Sombra', jit=0, jit_p=0)
        else:
            m.en('AlaD'); anillo(m, c, -Z, Y, .540, .010, 'LunaLuz')
            for i in range(8): t = 2*math.pi*i/8; o = Y*math.cos(t) + X*math.sin(t); [T.flor(m, c + o*.560 + Z*.006*e, Z*e, o, .100 if i % 2 == 0 else .070, (W1, W1), W1, 'LunaLuz', .006, False) for e in (1, -1)]
            m.en('AlaI')
            for i in range(24):
                t = 2*math.pi*i/24 + .13; o = Y*math.cos(t) + X*math.sin(t); p = np.cross(o, Z); b = c + o*(.690 + .045*math.sin(i*2.4)); d = uni(o*.5 + p); s = np.cross(d, Z); k = .040 + .010*(i % 3); q = np.array([b + (d*y + s*x)*k for x, y in ((0, -1), (.55, -.2), (.45, .8), (0, .5), (-.45, .8), (-.55, -.2))]); m.loft([q - Z*.006, q + Z*.006], W1, 'Sombra' if i % 3 == 0 else 'LunaLuz', jit=0, jit_p=0)
    def corona():
        h = S['HC'] + V(0, .640, -.050); m.pieza('Aureola', h, 'Cabeza'); [T.flor(m, h + Z*.012*e, Z*e, Y, .100, (W1, W1), W1, 'LunaLuz', .008, False) for e in (1, -1)]; [R2.estrella(m, h + V(x, -.035, .01*e), Z*e, Y, .050, 'LunaLuz', W1) for x in (.165, -.165) for e in (1, -1)]
    def tobillos():
        for l, sg in (('D', 1), ('I', -1)): m.en('Zapato' + l); flama(m, S['TOBILLO']*V(sg, 1, 1) + V(sg*.080, .020, -.060), uni(V(sg*.5, .3, -.8)), V(0, 1, 0), 1.0, 6, 3)
    def filo():
        G_, a, f, s = T.ejes_katana(); m.en('Mandoble'); L = T.LARGO()
        for i in range(6): u = .14 + .13*i; flama(m, G_ + a*(T.GUARDA + L*u) - f*(T.curva_hoja(u) + .026), uni(a*.75 - f*.7), a, .70, 2, 5 + i, ('LunaLuz', 'Sombra'))
    viste(m, 'armadura_legendario', espalda); viste(m, 'casco_legendario', corona); viste(m, 'zapatos_legendario', tobillos); viste(m, 'arma_legendario', filo)

# ------------------------------------------------------------------------------ lo que aparece: emociones y gracias
def petalo(m, mat, k=.040, c0=None, c1=None):
    q = np.array([V(x, y, .35*y*y - .2)*k for x, y in ((0, -1), (.55, -.35), (.62, .35), (.32, .95), (0, .68), (-.32, .95), (-.62, .35), (-.55, -.35))]); m.loft([q - Z*k*.10, q + Z*k*.10], lambda u, i, c, n: mz(c0, c1, ac_(.5 + c[1]/k*.5)) if c0 is not None else W1, mat, jit=.01, jit_p=0)
ac_ = T.ac
def efectos(m):
    EV._emociones(m); e = lambda n: m.pieza(n, (0, 0, 0), NOMBRE, .002); I0, I1, I2 = t_('I0'), t_('I1'), t_('I2'); ROS = (rgb('#f48fb4'), rgb('#ffe3ec'))
    e('Moneda'); T.koban(m, V(0, 0, 0), Z, Y, .110)
    for i in range(10): e(f'PetaloX{i}'); petalo(m, 'Petalo' if i % 3 else 'Tela', .042 + .006*(i % 3), *ROS)              # los pétalos que lo siguen siempre
    e('PetaloG'); petalo(m, 'Tela', .085, *ROS); [(e(f'PetaloM{l}'), m.loft([np.array([V(x*sg, y, .012*math.cos(x*9))*V(1, 1, 1) for x, y in q]) + Z*h for h in (-.006, .006)], tn_(*ROS), 'Tela', jit=.01)) for l, sg in (('D', 1), ('I', -1)) for q in (((0, -.085), (.045, -.030), (.052, .030), (.027, .080), (0, .058)),)]   # el pétalo grande y sus dos mitades, ya cortado
    e('Cascabel'); T.cascabel(m, V(0, 0, 0), .070)
    e('Te'); m.loft([ovalo(V(0, h, 0), X, Z, a, a, n=14, p=2, fase=.5) for h, a in ((-.052, .034), (-.046, .044), (-.020, .058), (.050, .062), (.052, .054), (.030, .050))], lambda u, k, c, n: rgb('#7fae4a') if u > .9 else mz(T.NEG[2], T.NEG[0], ac_(.4 + .5*n[1])) if u < .45 else mz(I2, I0, ac_(.5 + .5*n[1])), 'Laca', jit=.02); T.flor(m, V(0, .012, .0605), Z, Y, .028, (rgb('#e0567e'), rgb('#f7a6bf')), t_('G1'), 'Tela', .003, False)
    for i in range(3): e(f'Vapor{i}'); m.gema(V(0, 0, 0), Y, .020, .040, I0, 'Tela', n=6)
    e('Pano'); q = np.array([[V(x*.085, .010*math.cos(x*4 + y*3), y*.060) for x in np.linspace(-1, 1, 7)] for y in np.linspace(-1, 1, 5)]); T.pano(m, q, np.array([[Y]*7]*5), .010, tn_(I2, I0), 'Tela', dorso=lambda *z: I2, borde=(T.SOL[1] if not S['ella'] else t_('T1')), jit=.04)
    e('Sol'); q = np.array([V(math.cos(t), math.sin(t), 0)*.5 for t in np.arange(28)*2*math.pi/28]); m.loft([q - Z*.01, q + Z*.01], W1, 'Sombra', jit=0, jit_p=0)
    for i in range(6): e(f'Hoja{i}'); m.gema(V(0, 0, 0), Y, .024, .040, W1, 'LunaLuz' if i % 2 else 'Gema', n=6)              # chispas
    for l in 'DI': e('Fulgor' + l); m.gema(V(0, 0, 0), Z, .030, .040, W1, 'LunaLuz', n=4); [m.mechon(V(math.cos(t), math.sin(t), 0)*.01, V(math.cos(t), math.sin(t), 0), .150 if j % 2 == 0 else .080, .014, .006, W1, W1, arriba=Z, mat='LunaLuz', quilla=.6, perfil=((0, 1), (.3, .6), (1, 0)), jit=0, jit_p=0) for j, t in enumerate(math.pi*k/4 for k in range(8))]
tn_ = T.tn
EFECTOS = ('Corazon', 'Destello', 'Nota', 'Vena', 'Gota', 'Admira', 'Zeta', 'Estrella', 'Nube', 'Lluvia', 'Polvo', 'Moneda', 'Petalo', 'Cascabel', 'Te', 'Vapor', 'Pano', 'Sol', 'Hoja', 'Fulgor')
def efectos_de(m): return [n for n in m.orden if n.startswith(EFECTOS)]

# ------------------------------------------------------------------------------ armar todo
def materiales(m): EV.materiales(m); T.materiales(m); B.materiales(m)
def _ropa(P, g):
    r = MV._ropa(P, g); g = np.asarray(g)
    for l, sg in (('D', 1), ('I', -1)):                                                                                  # mangas y polainas enteras
        H, Co, M, R_, K_ = (S[z]*V(sg, 1, 1) for z in ('HOMBRO', 'CODO', 'MUNECA', 'RODILLA', 'TOBILLO')); q = g == 'brazo' + l; t2 = ((P - Co) @ (M - Co))/((M - Co) @ (M - Co)); r[q & (t2 < .92)] = 'sin_armadura'; t = ((P - R_) @ (K_ - R_))/((K_ - R_) @ (K_ - R_)); r[(g == 'pierna' + l) & (t > .02) & (t < .90)] = 'sin_zapatos'
    return r
C._ropa_encima = _ropa
def armar(m, h=.0135, hc=.0095, fino=1.0):
    E = C.Postura0(m); S.pop('en_hombros', None); EV.MALLAS.clear(); CADENAS.clear(); S['_R'] = B.cuerpo(m, h, hc, fino); E.cola = [np.asarray(q, float) for q in C.COLA]; R2.colores(); g_, a_, _ = T.vaina_ejes(E); E.vaina = (g_, g_ + a_*(T.LARGO() + .05))
    viste(m, 'zapatos', T.zapatos, m, E); viste(m, 'pantalones', pantalones, m, E); viste(m, 'armadura', armadura, m, E); viste(m, 'casco', T.casco, m, E); viste(m, 'arma', T.armas, m, E); [q.__setitem__('caras', [list(c) for c in q['caras']]) for q in m.piezas.values()]; B.MP.despeja(m); epico(m, E); legendario(m, E); efectos(m)
    for n, q in m.piezas.items():
        if q['padre'] is None and n != NOMBRE: raise SystemExit(f'sin madre: {n}')
MV.efectos_de = efectos_de
luz, achica, se_ven, SIN_LUZ = MV.luz, EV.achica, MV.se_ven, MV.SIN_LUZ
def construir(con_clips=False, escala=ESCALA, solo=None, luz_=60, h=.0135, hc=.0095):
    m = Modelo(NOMBRE, 5); materiales(m); armar(m, h, hc)
    if luz_: luz(m, luz_)
    if con_clips: import bobtail_clips as K; K.animar(m, sys.modules[__name__], escala, solo)
    return achica(m, escala)
