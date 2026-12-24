"""Lince Comando (Bosque y Prado), hecho desde cero: un veterano de selva que pelea con el cuerpo, como los soldados: Krav Maga.

Quién es: el soldado más duro del monte y el más llorón cuando nadie lo ve. No usa armas: puños, codos, rodillas, agarres y derribos.
Se toma todo como una misión. En el bolsillo del pecho lleva a su único recluta, el Cabo Cascarón, un pollito que nació en su casco y
cree que él es su papá; lo entrena, lo cuida y se derrite cuando le hace el saludo. Guarda la carta de su mamá junto a la mantita de
cuando era cachorro. Y por más que quiera, sigue siendo un gato: si pasa una mariposa, se le olvida la guerra.

Lo que lleva: boina carmesí con insignia de tres garras y una plumita del cabo, pintura de camuflaje, un ojo pálido con cicatriz, patillas
de lince, chaleco verde sin mangas, musculosa, chapas con forma de pez, parche de «MAMÁ» en el brazo, coderas y rodilleras de choque,
guantes sin dedos, vendas, reloj digital, pantalón de camuflaje y botas rotas por donde le salen las garras.

Se modela parado, en bloques (mide 1,38 hasta la boina). Piezas rígidas con su punto de giro. Ejes: y arriba, +z adelante; «D» es +x.
Lo que empieza con Fx son efectos que esperan escondidos (escala 0,002).

    comando.py          el modelo                         marcial.py         motor de pelea para dos cuerpos que se agarran
    recluta.py          el rival de práctica              comando_fx.py      efectos y señales
    comando_clips.py    esperas, paseos y emociones       comando_ataques.py la pelea (el lince y el rival, a la vez)
    comando_lamina.py   láminas                           comando_video.py, comando_sonido.py   el video

Uso: python3 herramientas/comando.py [salida.glb] [Clip,Clip...|-]     («-» = sin animaciones; por defecto arte3d/pruebas/comando/Lince_comando.glb)
"""
import math, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from prismas import *
from escultura import *
from raton_ladron import bola, aro, disco, costura

class Masa(Masa):
    """La misma de escultura.py, pero deja de avanzar los rayos apenas todos tocaron la piel."""
    def rayo(s, O, D, lejos=.9, sube=0.0):
        O, D = np.asarray(O, float), np.asarray(D, float); O, D = np.broadcast_arrays(O, D); D = D/np.linalg.norm(D, axis=-1, keepdims=True); t = np.full(D.shape[:-1], float(lejos))
        for _ in range(60):
            d = s(O + D*t[..., None]) - sube; t = np.maximum(0.0, t - d*.9)
            if np.abs(d).max() < 4e-5: break
        return O + D*t[..., None]

_malla = malla
def malla(m, P, col, mat='Pelo', **k): _malla(m, P, col, mat, **k)

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); SALIDA = os.path.join(RAIZ, 'arte3d/pruebas/comando/Lince_comando.glb')
X, Y, Z = V(1, 0, 0), V(0, 1, 0), V(0, 0, 1); TAU = 2*math.pi

F0, F1, F2, F3, F4, F5 = (rgb(c) for c in ('#fff3dc', '#f7c27c', '#e79a48', '#bf6d2c', '#7a4222', '#3a2018'))      # pelaje: crema, dorado, canela, óxido, manchas
K0, K1 = rgb('#3a3138'), rgb('#171218')                                                                            # negro de pinceles y rayas
V0, V1, V2, V3, V4 = (rgb(c) for c in ('#a9b565', '#7f8d42', '#5d6c31', '#414d25', '#272f18'))                      # chaleco oliva
J0, J1, J2, J3 = (rgb(c) for c in ('#5f8a45', '#7d5733', '#232a1a', '#c6b47a'))                                    # camuflaje: verde, café, negro, arena
R0, R1, R2, R3 = (rgb(c) for c in ('#ff5a4e', '#e01f2d', '#a10f20', '#560712'))                                    # carmesí
L0, L1, L2, L3 = (rgb(c) for c in ('#dba869', '#ad743b', '#74481f', '#43280f'))                                    # cuero
B0, B1, B2, B3 = (rgb(c) for c in ('#6a5a50', '#453a36', '#2b2425', '#171315'))                                    # botas y goma
S0, S1, S2, S3, S4 = (rgb(c) for c in ('#f2f5f8', '#b9c2cc', '#7d8894', '#4a535f', '#2a3039'))                     # acero
O0, O1, O2 = (rgb(c) for c in ('#ffe79a', '#f5b93a', '#b9751c'))                                                   # latón
H0, H1, H2 = (rgb(c) for c in ('#fff8ea', '#e9dcc0', '#bda98a'))                                                   # vendas y papel
P0, P1, P2 = (rgb(c) for c in ('#fff07a', '#ffd23a', '#e79c17'))                                                   # el pollito
M0, M1, M2 = (rgb(c) for c in ('#bfe4ff', '#7cbcf2', '#3f7fc4'))                                                   # la mantita
BOCA, BOCA2, LEN, LEN2, NEGRO, BLANCO, ESCL, ESCL2, NARIZ = (rgb(c) for c in ('#4a0d1c', '#9c2c3e', '#ff8a96', '#d9566c', '#120c10', '#ffffff', '#fffef4', '#e6dcc6', '#c25a52'))
CIC, CIC2 = rgb('#ffb0a0'), rgb('#d9705f')                                                                         # cicatriz
PIN = rgb('#35502a')                                                                                               # pintura de guerra
IV = {'D': tuple(rgb(c) for c in ('#f4ff7a', '#b6e63a', '#5fae1e', '#1f4a10')), 'I': tuple(rgb(c) for c in ('#eaf7ff', '#b4dcf2', '#6ea9cc', '#24465f'))}      # iris: verde, y el pálido

def materiales(m):
    m.material('Pelo', (.5, .5, .5), rug=.9); m.material('Tela', (.5, .5, .5), rug=.95); m.material('Cuero', (.5, .5, .5), rug=.6); m.material('Goma', (.5, .5, .5), rug=.5)
    m.material('Tinta', (.10, .10, .10), rug=.35); m.material('Metal', (.60, .60, .62), met=.40, rug=.30); m.material('Oro', (.60, .58, .54), met=.36, rug=.34)
    m.material('Ojo', (.42, .42, .42), emis=(.26, .25, .23), fuerza=1.0, rug=.3); m.material('IrisD', (.30, .34, .10), emis=(.16, .26, .02), fuerza=1.0, rug=.3); m.material('IrisI', (.34, .36, .38), emis=(.17, .23, .28), fuerza=1.0, rug=.3)
    m.material('Brillo', (.05, .05, .05), emis=(1.0, 1.0, 1.0), fuerza=1.15, rug=.4); m.material('Humo', (.44, .44, .44), emis=(.20, .19, .17), rug=1.0)
    E = lambda n, c, f=1.0: m.material(n, tuple(.05*x + .008 for x in c), emis=c, fuerza=f, rug=.7)
    E('FxRojo', (1.0, .060, .040), 1.1); E('FxNaranja', (1.0, .36, .05), 1.1); E('FxSol', (1.0, .76, .18), 1.1); E('FxVerde', (.34, 1.0, .10), 1.0); E('FxAgua', (.20, .66, 1.0), 1.0); E('FxRosa', (1.0, .22, .42), 1.05); E('FxLila', (.80, .72, 1.0), 1.0)

def esp(p, s): return V(p[0]*s, p[1], p[2])
def simetrico(L): return [-q for q in L[:0:-1]] + list(L)

# ------------------------------------------------------------------------------ telas y pelaje
def pelo(c, n, claro=0.0, sem=0, man=.69):
    """Canela arriba, dorado abajo, y las manchas del lince."""
    f = .5 + .5*float(n[1]); b = mz(F1, F2, min(1, .25 + f*.9)); r = ruido(c, 19, 2 + sem); b = mz(b, F3, .55*lim_((r - .55)/.2)) if r > .55 else mz(b, F1, .35*(r < .25))
    if ruido(c, 27, 7 + sem) > man: b = F4 if ruido(c, 40, 3) > .35 else F5
    return mz(b, F0, claro) if claro > 0 else b
def camuflaje(c, n=None, u=0, v=0, k=1.0):
    a, b = ruido(c, 12, 1), ruido(c, 15, 5); q = J1 if a > .60 else (J2 if b > .63 else (J3 if b < .30 else J0)); f = 1.0 if n is None else .86 + .16*float(n[1]); return q*f*k
def oliva(c, n, u=0, v=0):
    f = min(1, max(0, .52 + .48*n[1])); b = mz(V3, V2, f*2) if f < .5 else mz(V2, V1, (f - .5)*2); r = ruido(c, 14, 3); return mz(b, V0, .22) if r > .72 else (mz(b, V4, .24) if r < .25 else b)
def lim_(x): return min(1.0, max(0.0, x))

# ------------------------------------------------------------------------------ cabeza
HC = V(0, 1.170, .020); TOE = 13.0; RO = .078; EC = {'D': V(.090, 1.200, .112), 'I': V(-.090, 1.200, .112)}
CAB = Masa(elip((0, 1.188, -.008), (.196, .172, .178)), (elip((0, 1.128, .070), (.160, .100, .125)), .10), (elip((.100, 1.110, .080), (.088, .072, .088)), .07), (elip((-.100, 1.110, .080), (.088, .072, .088)), .07), (elip((0, 1.106, .165), (.078, .058, .076)), .055))
def boca_el(az): return -25.5 + 11*(min(abs(az), 60)/60)**1.8
def cara_(az, el, sube_=0.0): return CAB.desde(HC, az, el, sube_)

def color_cara(c, n, u=0, v=0):
    q = c - HC; b = pelo(c, n, man=.78); ax = abs(q[0])
    hoc = lim_((q[2] - .115)/.04)*lim_((-.022 - q[1])/.022 + .35*(ax < .026))*lim_((.092 - ax)/.018); b = mz(b, F0, hoc)                                                  # hocico
    for l in 'DI':                                                                                                                                 # ojera clara
        d = np.linalg.norm((c - EC[l])[:2]*np.array([1.0, 1.15])); b = mz(b, F0, .92*lim_((.093 - d)/.010)) if q[2] > .05 else b
    b = mz(b, F0, .85*lim_((-.072 - q[1])/.03)*(q[2] > -.05))                                                                                      # mejillas de abajo
    if q[1] > .075 and q[2] > .02 and (abs(ax - .030) < .010 or abs(ax - .074 - .15*(q[1] - .1)) < .011): b = F5                                    # la «M» de la frente
    if q[2] < -.02 and q[1] > .0 and (abs(ax - .045) < .012 or abs(ax - .115) < .012): b = F4                                                       # rayas de la nuca
    return b

def cabeza(m):
    m.pieza('Cuello', (0, .955, -.005), 'Pecho'); G = np.array([[V(0, y, z) + V(math.sin(a)*w, 0, math.cos(a)*w*.95) for a in (TAU*j/18 for j in range(18))] for y, z, w in ((.930, -.012, .098), (.975, -.008, .092), (1.030, 0, .088), (1.090, .004, .092))]); malla(m, G, lambda c, n, u, v: mz(pelo(c, n), F0, .9*lim_((c[2] - .02)/.05)), 'Pelo', cv=True, ref=(0, 1.0, 0))
    m.pieza('Cabeza', (0, 1.045, -.005), 'Cuello'); az = simetrico([0, 5, 10, 16, 23, 31, 40, 50, 60, 72, 86, 102, 118, 134, 150, 166]) + [180]
    lo = lambda a: boca_el(a) if abs(a) <= 60 else boca_el(60) - 46*suave((abs(a) - 60)/26); fr = (0, .06, .14, .22, .31, .40, .50, .61, .73, .86, 1.0)
    P = np.array([[cara_(a, lo(a) + (88 - lo(a))*f) for a in az] for f in fr]); malla(m, P, color_cara, cv=True, ref=HC, jit=.03)
    # paladar, labio oscuro y colmillos de arriba
    bo = np.array([cara_(a, boca_el(a), -.003) for a in np.linspace(-58, 58, 17)]); ce = V(0, 1.105, .010); malla(m, np.array([bo*(1 - f) + (ce + V(0, .014*math.sin(math.pi*f), 0))*f for f in (0, .18, .5, .97)]), lambda c, n, u, v: mz(BOCA2, BOCA, min(1, u*1.8)), ref=lambda c: -Y, jit=.03)
    m.tubo([cara_(a, boca_el(a) + .2, .0005) for a in np.linspace(-56, 56, 19)], [.002] + [.0046]*17 + [.002], K0, 'Pelo', n=5, jit=.02)
    for s in (1, -1):
        p = cara_(s*17, boca_el(17) + 1.0, -.006); m.mechon(p, (s*.06, -1, .10), .043, .0105, .0085, H0, BLANCO, arriba=Z, perfil=((0, 1), (.45, .82), (.8, .42), (1, 0)), quilla=1, mat='Pelo')
        [m.gema(cara_(s*x, boca_el(x), -.007) - Y*.003, -Y, .0052, .008, BLANCO, 'Pelo', n=5) for x in (5, 10)]
    # hocico: dos almohadillas, surco, nariz y bigotes
    for s, l in ((1, 'D'), (-1, 'I')):
        c = V(s*.036, 1.097, .222); m.pieza('Hocico' + l, c, 'Cabeza'); bola(m, c, (.044, .031, .032), lambda u, k, q, n: F0 if n[1] > -.5 else mz(F0, F1, .4), 'Pelo', n=11, filas=(-.97, -.78, -.35, .1, .55, .86, .985)); [m.gema(c + uni(V(s*x, y, .9))*np.array([.044, .031, .032])*1.02, uni(V(s*x, y, .9)), .0042, .0022, F4, 'Pelo', n=5) for x, y in ((.35, .25), (.75, .1), (.45, -.35), (.95, -.35))]
        for i, (e, L) in enumerate(((.30, .17), (.02, .19), (-.26, .16))): q = c + V(s*.026, .008 - .010*i, .012); m.tubo([q, q + V(s*L*.45, e*L*.45 + .010, .012), q + V(s*L, e*L - .012, -.030)], [.0024, .0018, .0004], H0, 'Pelo', n=4, jit=0)
    m.en('Cabeza'); q = lambda y, w, z: np.array([V(w, y + .004, z), V(w*.5, y, z + .011), V(-w*.5, y, z + .011), V(-w, y + .004, z), V(0, y + .003, z - .025)]); m.loft([q(1.152, .021, .228), q(1.144, .029, .236), q(1.133, .026, .243), q(1.120, .009, .243), q(1.113, .003, .238)], lambda u, k, c, n: mz(NARIZ, F4, .35 if u > .5 else 0), 'Goma', jit=.03); [m.gema(V(s*.0135, 1.130, .2525), uni(V(s*.5, -.2, 1)), .0052, .002, K1, 'Goma', n=6) for s in (1, -1)]
    m.tubo([V(0, 1.114, .245), V(0, 1.100, .247), V(0, 1.082, .236)], [.003, .0034, .003], K0, 'Pelo', n=5)
    mandibula(m); ojos(m); marcas(m); orejas(m); patillas(m); boina(m)

def mandibula(m):
    m.pieza('Mandibula', (0, 1.088, .020), 'Cabeza'); az = simetrico([0, 7, 14, 23, 33, 44, 56]); fr = (0, .10, .28, .52, .76, 1.0)
    malla(m, np.array([[cara_(a, boca_el(a) - 1.2 + (-74 - boca_el(a))*f, -.002) for a in az] for f in fr]), lambda c, n, u, v: F0 if u < .7 else F1, 'Pelo', ref=HC, jit=.03)
    m.tubo([cara_(a, boca_el(a) - 2.4, -.001) for a in np.linspace(-54, 54, 17)], [.002] + [.0048]*15 + [.002], K0, 'Pelo', n=5, jit=.02)
    bo = np.array([cara_(a, boca_el(a) - 1.4, -.004) for a in np.linspace(-55, 55, 17)]); ce = V(0, 1.092, .015); malla(m, np.array([bo*(1 - f) + (ce - V(0, .024*math.sin(math.pi*f), 0))*f for f in (0, .16, .5, .97)]), lambda c, n, u, v: mz(BOCA2, BOCA, min(1, u*1.6)), ref=lambda c: Y, jit=.03)
    c = V(0, 1.052, .192); bola(m, c, (.046, .026, .036), lambda u, k, q, n: F0, 'Pelo', n=10); [m.mechon(cara_(s*12, boca_el(12) - 2, -.007), (0, 1, .05), .022, .0064, .0055, H0, BLANCO, arriba=Z, quilla=1, mat='Pelo') for s in (1, -1)]
    for x, L, g in ((0, .088, 0), (.020, .070, .22), (-.020, .070, -.22), (.038, .052, .4), (-.038, .052, -.4)): m.mechon(c + V(x, -.010, .012 - abs(x)*.3), uni(V(g, -1, .22)), L, .0165, .012, F0, F1 if x else F0, arriba=Z, dobla=(0, 0, -.22), mat='Pelo')          # chiva
    m.pieza('Lengua', (0, 1.090, .075), 'Mandibula'); q = lambda z, a, h, y: ovalo((0, y, z), X, Y, a, h, h*.7, n=10, fase=.5, p=2.4); m.loft([q(.060, .026, .008, 1.080), q(.110, .038, .012, 1.079), q(.165, .040, .012, 1.077), q(.200, .032, .010, 1.075), q(.216, .015, .006, 1.073)], lambda u, k, c, n: LEN if n[1] > .3 else LEN2, 'Goma')
    for s, l in ((1, 'D'), (-1, 'I')):
        p = cara_(s*53, boca_el(53) + .5, .002); m.pieza('Comisura' + l, p, 'Cabeza'); n = CAB.normal(p); d = uni(V(s*.35, 0, -1) - n*np.dot(V(s*.35, 0, -1), n)); m.tubo([p - d*.010, p + d*.010, p + d*.022 + Y*.003, p + d*.030 + Y*.008], [.0036, .0050, .0042, .0008], K0, 'Pelo', n=5, jit=.02)
        c = V(s*.118, 1.100, .118); m.pieza('Cachete' + l, c, 'Cabeza'); bola(m, c, (.040, .040, .042), lambda u, k, q, n: mz(F0, F1, .35*lim_(.4 + n[1])), 'Pelo', n=10)

def ojos(m):
    m.ojo = {}
    def capa(c, r, f0, f1, nf, l0=-84, l1=84, nl=13): return np.array([[c + r*V(math.sin(b), math.cos(b)*math.sin(a), math.cos(b)*math.cos(a)) for b in np.radians(np.linspace(l0, l1, nl))] for a in np.radians(np.linspace(f0, f1, nf))])
    def anillos(c, r, an, n=20): return np.array([[c + r*V(math.sin(math.radians(a))*math.cos(g), math.sin(math.radians(a))*math.sin(g), math.cos(math.radians(a))) for g in (TAU*(k + .5)/n for k in range(n))] for a in an])
    for l, s in (('D', 1), ('I', -1)):
        c = EC[l]; m.ojo[l] = dict(c=c, s=s); I0, I1, I2, I3 = IV[l]; m.pieza('Ojo' + l, c, 'Cabeza'); m.pieza('Globo' + l, c, 'Ojo' + l)
        P = anillos(c, RO, (.4, 11, 22, 30, 35.5, 40, 56, 74, 100, 140, 179)); cols = (I0, I0, I1, I2, I3)
        for i in range(10): malla(m, P[i:i + 2], (lambda q: (lambda p, n, u, v: mz(q, I2, .30*(int(v*20) % 3 == 0)) if q is not I3 else I3))(cols[i]) if i < 5 else (ESCL if i < 7 else ESCL2), 'Iris' + l if i < 5 else 'Ojo', cv=True, ref=c, jit=.05 if i < 4 else .01)
        m.pieza('Pupila' + l, c + Z*RO, 'Globo' + l); r = RO + .0030; f = lambda k: np.array([c + r*V(math.sin(math.radians(x)), math.sin(math.radians(y))*math.cos(math.radians(x)), math.cos(math.radians(x))*math.cos(math.radians(y))) for x, y in ((9.5*k*math.cos(g)*abs(math.cos(g))**.3, 23*k*math.sin(g)) for g in (TAU*(j + .5)/14 for j in range(14)))])
        m.loft([f(1.0) - Z*.004, f(1.0), f(.55) + Z*.0010, f(.05) + Z*.0013], NEGRO, 'Tinta', (False, True), jit=0, jit_p=0)
        m.pieza('Destello' + l, c, 'Ojo' + l)
        for x, y, a in ((-16, 18, 7.6), (14, -14, 3.6), (-5, 27, 2.6)):
            d = V(math.sin(math.radians(x)), math.sin(math.radians(y))*math.cos(math.radians(x)), math.cos(math.radians(x))*math.cos(math.radians(y))); q, w = marco(d); rr = RO*math.sin(math.radians(a)); g = lambda k, h: np.array([c + d*(RO*math.cos(math.radians(a)) + h) + (q*math.cos(t) + w*math.sin(t))*rr*k for t in (TAU*(j + .5)/8 for j in range(8))]); m.loft([g(1, .0035), g(1, .0060), g(.5, .0070)], BLANCO, 'Brillo', jit=0, jit_p=0)
        # párpados con delineado de gato; en el izquierdo la cicatriz también los cruza
        for nom, sg in (('Parpado', 1), ('Bajo', -1)):
            m.pieza(nom + l, c, 'Ojo' + l); r = RO + .0085; malla(m, capa(c, r, 0, sg*150, 9), lambda p, n, u, v, sg=sg: K0 if u < .05 else (mz(F0, F1, .75 - .6*lim_(u*2.2)) if sg > 0 else F0), 'Pelo', ref=c); malla(m, capa(c, r - .004, 0, sg*40, 3), K0, 'Pelo', ref=c, dentro=True)
            bs = np.radians(np.linspace(-86, 86, 15)); m.tubo([c + (r + .0008)*V(math.sin(b), 0, math.cos(b)) for b in bs], [.003] + [.0058 if sg > 0 else .0042]*13 + [.003], K1, 'Pelo', n=5, jit=.02)
            if l == 'I': m.tubo([c + (r + .0010)*V(math.sin(b), math.cos(b)*math.sin(a), math.cos(b)*math.cos(a)) for a, b in ((math.radians(sg*(4 + 14*i)), math.radians(-6 - sg*2 - 1.5*i)) for i in range(7))], [.0055, .0062, .0066, .0066, .0062, .0056, .004], CIC, 'Goma', n=5, jit=.03, aplana=.6)
        ob = V(s*1, .16, -.55); p = c + uni(V(s*.86, .06, .52))*(RO + .006); m.en('Ojo' + l); m.mechon(p, uni(ob), .046, .0085, .0040, K1, K1, arriba=V(s*.4, .2, 1), dobla=(0, .25, 0), mat='Pelo')          # raya del ojo
        # ceja gruesa de pelo
        m.pieza('Ceja' + l, c, 'Ojo' + l); r = RO + .021; T_ = [(-46, 48, .008), (-30, 55, .0175), (-8, 58, .0205), (14, 57, .0185), (34, 51, .012), (50, 43, .003)]
        def tramo(L):
            secs = []
            for x, a, w in L:
                x = x*s; b, e = math.radians(x), math.radians(a); o = V(math.sin(b), math.cos(b)*math.sin(e), math.cos(b)*math.cos(e)); up = uni(V(0, math.cos(e), -math.sin(e))); secs.append(np.array([c + o*(r - .012) + up*w, c + o*(r + .009) + up*w*.35, c + o*(r + .006) - up*w*.6, c + o*(r - .012) - up*w]))
            m.loft(secs, lambda u, k, q, n: F5 if n[1] > .4 else K1, 'Pelo', jit=.05)
        if l == 'D': tramo(T_)
        else: tramo([(-46, 48, .008), (-32, 54.5, .017), (-20, 57, .0195), (-14, 57.6, .013)]); tramo([(0, 58, .014), (6, 57.8, .0195), (18, 56.5, .018), (34, 51, .012), (50, 43, .003)])          # partida por la cicatriz
        # caras dibujadas
        sup = lambda x, y, h=.022: c + (RO + h)*V(math.sin(math.radians(x)), math.sin(math.radians(y))*math.cos(math.radians(x)), math.cos(math.radians(x))*math.cos(math.radians(y))); fr = sup(0, 0, 0)
        m.pieza('Risa' + l, fr, 'Ojo' + l, .002); m.tubo([sup(x, -10 + 24*math.cos(math.radians(x*2.05))) for x in np.linspace(-40, 40, 9)], [.003] + [.0085]*7 + [.003], K1, 'Pelo', n=5, jit=0)
        m.pieza('Equis' + l, fr, 'Ojo' + l, .002); [m.tubo([sup(-27*k, -27), sup(0, 0, .025), sup(27*k, 27)], [.007, .009, .007], K1, 'Pelo', n=5, jit=0) for k in (1, -1)]
        m.pieza('Mareo' + l, fr, 'Ojo' + l, .002); m.loft([np.array([sup(38*math.cos(t), 38*math.sin(t), h) for t in (TAU*(j + .5)/18 for j in range(18))]) for h in (.010, .014)], ESCL, 'Ojo', (False, True), jit=0); m.tubo([sup((4 + 30*k/30)*math.cos(k*.52), (4 + 30*k/30)*math.sin(k*.52), .017) for k in range(31)], [.0050]*30 + [.002], V3, 'Pelo', n=4, jit=0)
        m.pieza('Corazon' + l, fr, 'Ojo' + l, .002); H = corazon_(); m.loft([np.array([sup(x*2.2*k, (y + 1.5)*2.2*k, h) for x, y in H]) for k, h in ((1, .006), (1, .017), (.72, .023), (.05, .025))], [R2, R1, R0], 'FxRosa', (False, True), jit=.02)
        m.pieza('Llama' + l, fr, 'Ojo' + l, .002)
        for k, mat, h in ((1.0, 'FxRojo', .013), (.66, 'FxNaranja', .018), (.36, 'FxSol', .023)): m.loft([np.array([sup(x*k, (y - 6)*k + (1 - k)*-10, h + e) for x, y in ((-24, -22), (0, -30), (24, -22), (30, -4), (20, 10), (24, 30), (10, 18), (2, 46), (-8, 18), (-22, 32), (-20, 10), (-30, -4))]) for e in (-.004, .001)], BLANCO, mat, (False, True), jit=0)
        m.pieza('Agua' + l, c, 'Ojo' + l, .002); m.tubo([c + (RO + .012)*V(math.sin(b), -.30 - .20*math.cos(b*1.1), math.cos(b)*.92) for b in np.radians(np.linspace(-46, 46, 9))], [.003, .010, .014, .016, .017, .016, .014, .010, .003], BLANCO, 'FxAgua', n=6, jit=0, aplana=.8)          # lágrima que tiembla en el borde
def corazon_(): return [(16*math.sin(t)**3, 13*math.cos(t) - 5*math.cos(2*t) - 2*math.cos(3*t) - math.cos(4*t)) for t in (TAU*j/22 for j in range(22))]

def marcas(m):
    """La cicatriz, la pintura de guerra y las rayas de las mejillas, pegadas a la piel."""
    def raya(pts, w, h, col, mat='Pelo'): R = m.pegar(['Cabeza', 'CacheteD', 'CacheteI'], [cara_(a, e, .07) for a, e in pts], [-uni(CAB.normal(cara_(a, e))) for a, e in pts]); m.trazo(R, w, h, col, mat, lambda u: (4*u*(1 - u))**.35)
    m.en('Cabeza'); raya([(-22 - 2*i, 49 - 4.5*i) for i in range(5)], .0066, .0050, CIC, 'Goma'); raya([(-33 - 1.8*i, -4.5 - 3.4*i) for i in range(5)], .0068, .0050, CIC, 'Goma')
    for e in (44, 37): p = cara_(-24 - .3*(49 - e), e, .006); n = CAB.normal(p); m.caja(p, X, Y, n, (.013, .0022, .003), CIC2, 'Goma', b=.3)
    for s in (1, -1):
        for i, (a0, e0, a1, e1, w) in enumerate(((26, -2.5, 66, 2, .0120), (31, -12.0, 68, -9, .0105))): raya([(s*(a0 + (a1 - a0)*u), e0 + (e1 - e0)*u) for u in np.linspace(0, 1, 7)], w, .0042, (PIN, V4)[i], 'Tela')

def orejas(m):
    m.oreja = {}
    for s, l in ((1, 'D'), (-1, 'I')):
        b = V(s*.128, 1.300, -.022); up = uni(V(s*.42, 1, -.06)); fr = uni(V(s*.38, .05, 1)); fr = uni(fr - up*np.dot(fr, up)); la = np.cross(up, fr); H_ = .158; m.pieza('Oreja' + l, b, 'Cabeza'); m.oreja[l] = dict(up=up, la=la, fr=fr)
        an = lambda f: .070*(1 - max(f, 0)**1.7)*(1 - .18*math.sin(f*3)) + .003; sec = lambda f, g: b + up*(H_*f - .020*(1 - f)) + la*math.sin(g)*an(f) - fr*math.cos(g)*an(f)*.62 - fr*.012*f*f
        gs = np.radians(np.linspace(-118, 118, 15)); fs = [-.12, .06, .22, .38, .54, .69, .82, .92, 1.0]; G = np.array([[sec(f, g) for g in gs] for f in fs])
        if s < 0: [G.__setitem__((i, j), G[i, j] + (G[i, 7] - G[i, j])*q) for i, j, q in ((3, 0, .34), (4, 0, .62), (4, 1, .45), (5, 0, .30))]          # le falta un pedazo
        N = normales(G, b + up*H_*.4 + fr*.03); N = N*np.sign((N*(G - (b + up*H_*.4))).sum(-1, keepdims=True) + 1e-9); pano(m, G, N, .0085, lambda c, n, u, v: K1 if u > .80 else (F5 if (v < .07 or v > .93) else (F4 if ruido(c, 30, 4) > .72 else mz(F2, F3, u))), 'Pelo', dorso=lambda c, n, u, v: mz(rgb('#f3a58c'), F0, lim_(abs(v - .5)*3.0)), borde=F5)
        [m.mechon(b + up*(.012 + .012*i) + la*s*x + fr*.014, uni(up*1.0 + fr*.55 - la*s*x*7), L, .012, .006, F0, H0, arriba=fr, mat='Pelo') for i, (x, L) in enumerate(((-.034, .085), (-.012, .100), (.014, .092), (.036, .075)))]          # pelos de adentro
        t = b + up*H_*.93 - fr*.010; m.pieza('Pincel' + l, t, 'Oreja' + l); [m.mechon(t - up*.012 + la*x*.5, uni(up + la*x*4 - fr*.10), L, .0110, .0075, K1, K0, arriba=fr, dobla=(s*.12, 0, -.10), mat='Pelo') for x, L in ((0, .125), (.010, .100), (-.010, .096), (.017, .072), (-.017, .070))]

def patillas(m):
    """Las patillas del lince: mechones en capas que caen a los costados de la cara."""
    for s, l in ((1, 'D'), (-1, 'I')):
        p = V(s*.158, 1.125, .010); m.pieza('Patilla' + l, p, 'Cabeza')
        F_ = [(96, 6, .105, .032, F2, F1, 1.0, -.55), (112, -2, .110, .032, F3, F2, 1.0, -.75), (84, -10, .135, .036, F1, F0, .95, -.95), (104, -18, .150, .037, F2, F0, .85, -1.10), (124, -14, .120, .034, F3, F2, .9, -1.0), (72, -24, .125, .033, K0, F0, .70, -1.25), (92, -32, .165, .036, F1, F0, .62, -1.35), (112, -36, .150, .035, F0, F0, .55, -1.35), (62, -36, .105, .029, F0, H0, .42, -1.40), (80, -46, .145, .032, F0, H0, .35, -1.45), (134, -38, .110, .031, F2, F1, .5, -1.2)]
        for a, e, L, w, c0, c1, ox, oy in F_: q = cara_(s*a, e, -.012); m.mechon(q, uni(V(s*ox, oy, .22 - .0065*(a - 60))), L, w, .017, c0, c1, arriba=CAB.normal(q), dobla=(-s*.16, -.24, 0), mat='Pelo', jit=.05)
        for a, e, L in ((88, -4, .115), (98, -24, .130)): q = cara_(s*a, e, .012); m.mechon(q, uni(V(s*.75, -1.05, .02)), L, .0125, .010, K1, K1, arriba=CAB.normal(q), dobla=(-s*.16, -.22, 0), mat='Pelo')
        m.en('Cabeza')
        for a, e, L in ((150, -20, .10), (168, -26, .10), (156, 0, .09), (172, -6, .09), (160, -44, .10), (176, -48, .10)): q = cara_(s*a, e, -.010); n = CAB.normal(q); m.mechon(q, uni(n*.5 + V(s*.12, -1, -.25)), L, .034, .015, F3 if e > -30 else F2, F2 if e > -30 else F1, arriba=n, mat='Pelo')

def boina(m):
    """Boina de comando: ribete de cuero, tela que cae hacia un lado, insignia de latón con tres garras y una plumita."""
    m.pieza('Boina', V(.012, 1.325, .004), 'Cabeza'); n_ = 26; A_ = [TAU*k/n_ for k in range(n_)]; el = lambda a: 43 + 5*math.cos(a) - 4*math.sin(a); base = np.array([cara_(math.degrees(a), el(a), .010) for a in A_]); T = rz(math.radians(-17)) @ rx(math.radians(-4)); C_ = V(.040, 1.372, -.004)
    def an(rx_, rz_, y, pl=.0): return np.array([C_ + T @ V(math.sin(a)*rx_*(1 + pl*math.sin(5*a + 1)), y + .006*math.sin(3*a + rx_*20), math.cos(a)*rz_*(1 + pl*math.sin(7*a))) for a in A_])
    S_ = [base, base + (np.array([CAB.normal(p) for p in base]))*.012 + Y*.012, an(.186, .170, -.018, .02), an(.216, .196, .000, .035), an(.214, .193, .018, .035), an(.176, .160, .036, .03), an(.110, .100, .045, .03), an(.040, .036, .044)]
    col = lambda c, n, u, v: mz(mz(R2, R1, lim_(.45 + .75*float(n[1]))), R3, .30*(ruido(c, 16, 8) < .26)); malla(m, np.array(S_), col, 'Tela', cv=True, ref=C_ - Y*.02, jit=.045); m.cara(S_[-1][::-1] if Modelo._normal(S_[-1])[1] < 0 else S_[-1], Y, R1, 'Tela')
    m.tubo(list(base + np.array([CAB.normal(p) for p in base])*.004) + [base[0] + CAB.normal(base[0])*.004], [.0115]*(n_ + 1), lambda u, k, c, n: B1 if n[1] > 0 else B2, 'Cuero', n=6, tapas=(False, False), aplana=1.1); q = base[13]; [m.mechon(q + V(s*.006, -.004, -.012), uni(V(s*.35, -1, -.30)), .065, .0085, .0030, B1, B2, arriba=-Z, mat='Cuero') for s in (1, -1)]          # lacitos atrás
    m.tubo([C_ + T @ V(0, .044, 0), C_ + T @ V(.003, .058, 0)], [.008, .004], R2, 'Tela', n=6)
    # insignia
    p = cara_(-21, 53, .034); n = uni(CAB.normal(p) + V(0, -.45, .55)); u_ = uni(Y - n*n[1]); r = np.cross(u_, n); E = lambda x, y, h: p + r*x + u_*y + n*h; esc = ((0, .034), (.018, .028), (.028, .030), (.027, .004), (.018, -.018), (0, -.032), (-.018, -.018), (-.027, .004), (-.028, .030), (-.018, .028)); m.insignia = p
    m.loft([np.array([E(x*k, y*k, h) for x, y in esc]) for k, h in ((1.0, -.012), (1.08, .002), (1.0, .008), (.90, .009))], lambda u, k, c, q: O1 if u < .8 else O2, 'Oro', jit=.03); m.loft([np.array([E(x*.80, y*.80, h) for x, y in esc]) for h in (.006, .0105)], B3, 'Cuero', jit=.02)
    for x, y0, y1 in ((-.012, .016, -.012), (0, .019, -.017), (.012, .016, -.012)): m.tubo([E(x + .004, y0, .0115), E(x, (y0 + y1)/2, .0150), E(x - .005, y1, .0115)], [.0008, .0040, .0006], R0, 'Tela', n=5, jit=0)
    q = E(-.020, .026, -.004); m.mechon(q, uni(V(-.55, 1, -.10)), .088, .0145, .0035, P1, P0, arriba=n, dobla=(-.35, -.05, -.15), perfil=((0, .3), (.3, 1), (.65, .8), (1, 0)), mat='Pelo'); m.tubo([q, q + uni(V(-.55, 1, -.10))*.045 + n*.004], [.0018, .0010], H0, 'Pelo', n=4)


# ------------------------------------------------------------------------------ tronco
TOR = Masa(elip((0, .868, -.004), (.182, .128, .124)), (elip((.082, .888, .068), (.092, .062, .058)), .045), (elip((-.082, .888, .068), (.092, .062, .058)), .045), (elip((.128, .812, -.022), (.076, .100, .086)), .06), (elip((-.128, .812, -.022), (.076, .100, .086)), .06),
           (elip((.112, .950, -.022), (.098, .046, .070)), .055), (elip((-.112, .950, -.022), (.098, .046, .070)), .055), (elip((0, .700, .002), (.126, .110, .100)), .07), (elip((0, .560, -.004), (.146, .086, .120)), .06))
def tor(y, az, sube_=0.0): return TOR.rayo(V(0, y, 0), rumbo(az, 0), .5, sube_)
def tope(az, el, sube_=0.0): return TOR.desde(V(0, .860, 0), az, el, sube_, .6)
VUELTA = [360*k/28 for k in range(28)]

def tronco(m):
    m.pieza('Cadera', (0, .555, -.005), 'Lince'); P = np.array([[V(0, .462, 0)]*28] + [np.array([tor(y, a, .010 + .003*math.sin(math.radians(a*7))) for a in VUELTA]) for y in (.478, .505, .540, .575, .610)]); P[1] = V(0, .478, 0) + (P[1] - V(0, .478, 0))*.82; malla(m, P, lambda c, n, u, v: camuflaje(c, n), 'Tela', cv=True, ref=(0, .54, 0)); cinturon(m)
    # musculosa negra: abdomen (cintura) y pecho
    canal = lambda a, y: .0030*abs(math.sin(math.radians(a*6.5)))
    m.pieza('Cintura', (0, .665, 0), 'Cadera'); malla(m, np.array([[tor(y, a, .003 + canal(a, y)) for a in VUELTA] for y in (.600, .635, .670, .705, .745)]), lambda c, n, u, v: mz(B2, B1, .5 + .4*float(n[1]) + .35*(int(v*56) % 2)), 'Tela', cv=True, ref=(0, .67, 0))
    m.pieza('Pecho', (0, .745, 0), 'Cintura'); m.pieza('Torax', (0, .860, .010), 'Pecho'); AZ = [-64 + 128*j/18 for j in range(19)]
    malla(m, np.array([[tor(y, a, .003 + canal(a, y)) for a in AZ] for y in (.700, .735, .775, .815, .855)] + [[tope(a, e, .003 + canal(a, 0)) for a in AZ] for e in (10, 20, 27)]), lambda c, n, u, v: mz(B2, B1, .5 + .4*float(n[1]) + .35*(int(v*38) % 2)), 'Tela', ref=(0, .84, 0))
    malla(m, np.array([[tope(a, e, .001) for a in AZ] for e in (24, 34, 44, 56, 68)]), lambda c, n, u, v: mz(F0, F1, lim_(abs(c[0])*7 - .3)), 'Pelo', ref=(0, .84, 0))          # pelaje del escote
    m.tubo([tope(a, 27 + 5*abs(a)/64, .010) for a in np.linspace(-46, 46, 15)], [.0062]*15, B0, 'Tela', n=5)
    for a, e, L, w in ((0, 40, .120, .034), (13, 42, .100, .030), (-13, 42, .100, .030), (24, 47, .085, .026), (-24, 47, .085, .026), (6, 54, .105, .032), (-7, 54, .105, .032)): p = tope(a, e, -.006); m.mechon(p, uni(V(a*.012, -.75, .62)), L, w, .016, F0, F0 if a else H0, arriba=Z, dobla=(0, -.25, -.10), mat='Pelo')          # mata de pelo del pecho
    chaleco(m); chapas(m); cola(m)

FRENTE_ = lambda f: float(np.interp(f, (0, .35, .7, 1), (27, 23, 27, 40)))          # hasta dónde abre el chaleco (grados), de abajo al cuello
def chaleco(m):
    m.en('Pecho'); filas = [('y', y) for y in (.640, .668, .700, .735, .775, .815, .855)] + [('e', e) for e in (10, 21, 33, 46, 57)]; arr = lambda a, i: .0145 + .0040*math.sin(math.radians(a*5) + i*.9)*(1 if i < 6 else .4) + (.006 if i == 0 else 0); n_ = len(filas); P = []
    for i, (k, q) in enumerate(filas): ab = FRENTE_(i/(n_ - 1)); A = [ab + (360 - 2*ab)*j/33 for j in range(34)]; P.append([tor(q, a, arr(a, i)) if k == 'y' else tope(a, q, arr(a, i)) for a in A])
    P = np.array(P); N = normales(P, (0, .83, 0)); m.chal = P; pano(m, P, N, .0105, oliva, dorso=V4, borde=V3)
    for j in (0, -1): m.tubo([p + n*.010 for p, n in zip(P[:, j], N[:, j])], [.0068]*n_, V0, 'Tela', n=5)          # vivo del frente
    m.tubo([p + n*.009 for p, n in zip(P[0], N[0])], [.0070]*34, V0, 'Tela', n=5)
    for j in range(2, 32, 2): p, n = P[1][j], N[1][j]; m.caja(p + n*.0125 - Y*.008, uni(np.cross(Y, n)), Y, n, (.0085, .0018, .0018), V0, 'Tela', b=.4)          # pespunte del ruedo
    for j in (3, 9, 15, 18, 24, 30): m.tubo([P[i][j] + N[i][j]*.0112 for i in range(1, 7)], [.0024]*6, V3, 'Tela', n=4)          # costuras largas
    # cuello levantado, ochentero
    A = np.linspace(52, 308, 21); base = np.array([tope(a, 55, .020) for a in A]); alto = lambda a: .052*max(0.0, math.sin(math.radians((a - 52)/256*180)))**.4; G = np.array([[p + V(math.sin(math.radians(a))*.026*f, alto(a)*f, math.cos(math.radians(a))*.026*f) for p, a in zip(base, A)] for f in (0, .5, 1)]); NN = normales(G, (0, .97, 0)); pano(m, G, NN, .008, oliva, dorso=V1, borde=V0); m.tubo([p + n*.004 for p, n in zip(G[-1], NN[-1])], [.0058]*21, V0, 'Tela', n=5)
    # hombros: jirones de la manga arrancada
    for s in (1, -1):
        c = esp(S_J, s); d = uni(esp(E_J, s) - c); la, up = marco(d, Z)
        for k in range(15): a = TAU*k/15; o = la*math.cos(a) + up*math.sin(a); m.mechon(c - d*.012 + o*.088, uni(d*.9 + o*.42), .034 + .020*((k*7) % 5)/4, .0185, .0042, V2 if k % 2 else V1, V1 if k % 3 else V0, arriba=o, mat='Tela')
        aro(m, c - d*.016, d, .090, .0095, lambda u, k, q, n: V2 if n[1] < 0 else V1, 'Tela', n=18, n2=5, arriba=Z)
    # bolsillos: dos abajo con tapa, uno en el pecho con la armónica y el nido del cabo
    for s in (1, -1): bolsillo(m, tor(.690, s*50, .028), rumbo(s*50, 0), (.044, .036, .014), O1)
    p = tope(40, 6, .030); n = uni(rumbo(40, 6)); bolsillo(m, p, n, (.040, .036, .010), O1, tapa=False); t = uni(np.cross(Y, n)); u_ = np.cross(n, t); m.pieza('Armonica', p + u_*.036 + n*.004, 'Pecho'); armonica(m, p + u_*.036 + n*.004, t, u_, n); m.en('Pecho')
    p = tope(-38, 6, .038); n = uni(rumbo(-38, 8)); t = uni(np.cross(Y, n)); u_ = np.cross(n, t); m.nido = dict(p=p, n=n, t=t, u=u_)
    G = np.array([[p + t*math.sin(a)*(.050 + .004*f)*w + u_*(-.040 + .066*f) + n*(math.cos(a)*(.026 + .006*f) - .008) for a in np.radians(np.linspace(-90, 90, 11))] for f, w in ((0, .86), (.25, 1.0), (.6, 1.02), (1, 1.05))]); pano(m, G, normales(G, p - n*.02), .006, lambda c, k, u, v: V1 if ruido(c, 20, 2) < .6 else V2, borde=V0, dorso=V4); m.tubo([q + n*.002 for q in G[-1]], [.0056]*11, V0, 'Tela', n=5); [m.mechon(p + t*x + u_*.018 + n*.012, uni(u_ + t*x*9 + n*(.3 + z)), .040, .0045, .003, L0, P0, arriba=n, mat='Tela') for x, z in ((-.042, .2), (-.030, .6), (.032, .7), (.044, .1), (-.012, .9), (.014, .9))]          # pajita
    q = p + n*.029 - u_*.012; [m.tubo([q + t*(x + .006) + u_*.012, q + t*x + n*.003, q + t*(x - .006) - u_*.012], [.0006, .0042, .0006], R1, 'Tela', n=4) for x in (-.014, 0, .014)]
    # espalda: parche redondo con la silueta del lince y tres garras
    c = tope(180, 4, .026); n = -Z; E = lambda x, y, h: TOR.rayo(V(-x, c[1] + y, 0), -Z, .5, .026 + h); ci = lambda r, h: np.array([E(r*math.cos(a), r*math.sin(a), h) for a in (TAU*(k + .5)/22 for k in range(22))])
    m.loft([ci(.088, -.004), ci(.088, .004), ci(.080, .0055)], O1, 'Tela', (False, False), jit=.03); m.loft([ci(.080, .0048), ci(.040, .0058), ci(.003, .0062)], [R2, R1], 'Tela', (False, True), jit=.05)
    for sx in (1, -1): m.tubo([E(sx*.030, .020, .008), E(sx*.044, .050, .008), E(sx*.050, .074, .008)], [.018, .011, .002], K1, 'Tela', n=5, aplana=.35, arriba=-Z)
    m.loft([np.array([E(x*k, y*k - .004, h) for x, y in ((-.046, .026), (0, .034), (.046, .026), (.056, -.004), (.066, -.040), (.030, -.036), (0, -.054), (-.030, -.036), (-.066, -.040), (-.056, -.004))]) for k, h in ((1, .006), (1, .0095), (.85, .0110))], K1, 'Tela', (False, True), jit=.03); [m.gema(E(sx*.022, .004, .0118), -Z, .0085, .003, IV['D' if sx < 0 else 'I'][0], 'Tela', n=6) for sx in (1, -1)]
    for x in (-.026, 0, .026): m.tubo([E(x + .020, .066, .016), E(x + .004, .010, .020), E(x - .014, -.058, .016)], [.001, .0068, .001], H0, 'Tela', n=5, jit=0)

def bolsillo(m, p, n, h, boton, tapa=True):
    t = uni(np.cross(Y, n)); u = np.cross(n, t); m.caja(p, t, u, n, h, V1, 'Tela', b=.45); [m.caja(p + n*h[2] + t*h[0]*.86*k, t, u, n, (.0018, h[1]*.86, .0018), V3, 'Tela', b=.3) for k in (1, -1)]
    if tapa: m.caja(p + u*h[1]*.62 + n*h[2]*.55, t, uni(u + n*.12), n, (h[0]*1.07, h[1]*.46, h[2]*.62), V2, 'Tela', b=.4); m.gema(p + u*h[1]*.40 + n*h[2]*1.32, n, .0078, .0045, boton, 'Oro', n=7)

def armonica(m, c, t, u, n):
    m.caja(c, t, u, n, (.034, .012, .010), S1, 'Metal', b=.25); m.caja(c, t, u, n, (.0355, .0045, .0108), R1, 'Oro', b=.2); [m.caja(c + t*x + n*.0104, t, u, n, (.0024, .0030, .0010), B3, 'Tinta', b=.1) for x in np.linspace(-.029, .029, 8)]; m.armo = dict(c=np.asarray(c, float), t=t, u=u, n=n)

def chapas(m):
    """Las chapas de identificación, en forma de pez, con su cadena de bolitas."""
    b = tope(0, 26, .012); m.en('Pecho'); [m.gema(q, CAB.normal(q) if False else uni(q - V(0, .9, 0)), .0042, .0034, S1, 'Metal', n=5) for s in (1, -1) for q in [tope(s*a, e, .008) for a, e in ((62, 56), (52, 50), (43, 45), (34, 40), (26, 36), (18, 32), (10, 29), (4, 27))]]
    m.pieza('Chapas', b, 'Pecho')
    for i, (x, y, z, g, col) in enumerate(((.012, -.040, .006, -9, S1), (-.012, -.046, .011, 8, S0))):
        c = b + V(x, y, z); R = rz(math.radians(g)); E = lambda q, w, h: c + R @ V(q, w, h); f = [(0, .030), (.012, .020), (.0145, .002), (.009, -.016), (.004, -.022), (.014, -.036), (0, -.031), (-.014, -.036), (-.004, -.022), (-.009, -.016), (-.0145, .002), (-.012, .020)]
        m.loft([np.array([E(a, w, h) for a, w in f]) for h in (-.003, .003)], col, 'Metal', jit=.04); m.gema(E(0, .012, .0035), Z, .0032, .002, B3, 'Tinta', n=6); [m.caja(E(0, -.002 - .006*k, .0036), R @ X, R @ Y, Z, (.007 - .001*k, .0011, .0008), S3, 'Tinta', b=.2) for k in range(3)]; aro(m, E(0, .034, 0), Z, .005, .0014, S2, 'Metal', n=8, n2=4)

def cola(m):
    """Cola corta de lince, con la punta negra. Sale por un agujero del pantalón."""
    p = V(0, .600, -.122); d = uni(V(0, .10, -1)); pa = 'Cadera'
    for i, (L, r0, r1, c0, c1) in enumerate(((.052, .034, .040, F2, F3), (.050, .041, .040, F3, K0), (.046, .040, .020, K1, K1))):
        m.pieza(f'Cola{i}', p, pa); pa = f'Cola{i}'; q = p + d*L; S_, U_ = marco(d); m.loft([ovalo(p - d*.012, S_, U_, r0*.8, r0*.8, n=10), ovalo(p + d*.004, S_, U_, r0, r0, n=10), ovalo(mz(p, q, .6), S_, U_, (r0 + r1)/2*1.05, (r0 + r1)/2*1.05, n=10), ovalo(q + d*.004, S_, U_, r1*.85, r1*.85, n=10)], [c0, c1], 'Pelo'); [m.mechon(mz(p, q, .35) + (S_*math.cos(a) + U_*math.sin(a))*r0*.86, uni(d + (S_*math.cos(a) + U_*math.sin(a))*.42), .050, .018, .009, c0, c1, arriba=S_*math.cos(a) + U_*math.sin(a), mat='Pelo') for a in (TAU*(k + .5*(i % 2))/8 for k in range(8))]; p = q; d = uni(d + V(0, .28, 0))

def cinturon(m):
    m.en('Cadera'); A = [360*j/34 for j in range(34)]; P = np.array([[tor(.600 + h, a, .0165) for a in A] for h in (-.020, -.017, .017, .020)]); pano(m, P, normales(P, (0, .60, 0), cv=True), .0075, lambda c, n, u, v: L1 if abs(u - .5) < .34 else L2, 'Cuero', cv=True, dorso=L3)
    for a in range(20, 341, 40): p = tor(.600, a, .0165); o = rumbo(a, 0); m.caja(p + o*.006, uni(np.cross(Y, o)), Y, o, (.0085, .026, .0065), camuflaje(p)*.8, 'Tela', b=.4)
    p = tor(.600, 0, .026); m.caja(p, X, Y, Z, (.033, .026, .007), O1, 'Oro', b=.35); m.caja(p + Z*.006, X, Y, Z, (.022, .016, .004), O2, 'Oro', b=.3); [m.tubo([p + V(x + .005, .012, .0115), p + V(x, 0, .0145), p + V(x - .005, -.012, .0115)], [.0006, .0036, .0006], R1, 'Tela', n=4, jit=0) for x in (-.010, 0, .010)]
    # cantimplora con funda, a un costado
    a = 118; o = rumbo(a, 0); t = uni(np.cross(Y, o)); p = tor(.575, a, .050); m.pieza('Cantimplora', p + Y*.030, 'Cadera'); m.loft([ovalo(p + Y*y, t, o, w, g, n=12, p=2.6) for y, w, g in ((-.052, .024, .014), (-.046, .036, .021), (-.012, .042, .025), (.018, .038, .023), (.030, .020, .014))], lambda u, k, c, n: camuflaje(c, n), 'Tela'); m.tubo([p + Y*.028, p + Y*.044], [.0125, .0125], S2, 'Metal', n=9); m.tubo([p + Y*.042, p + Y*.054], [.0145, .0125], B2, 'Goma', n=9); m.tubo([p + V(0, .010, 0) + (t*math.cos(g)*.0425 + o*math.sin(g)*.0255) for g in np.linspace(0, TAU, 17)], [.0045]*17, L1, 'Cuero', n=5, tapas=(False, False))
    # bolsita con la carta de mamá: asoma el sobre con su sello de corazón
    a = -96; o = rumbo(a, 0); t = uni(np.cross(Y, o)); p = tor(.572, a, .034); m.pieza('BolsaCarta', p + Y*.026, 'Cadera'); m.caja(p, t, Y, o, (.040, .034, .016), L1, 'Cuero', b=.4); m.caja(p + Y*.012 + o*.0145, t, Y, o, (.0415, .016, .004), L2, 'Cuero', b=.35); m.gema(p + Y*.006 + o*.020, o, .008, .004, O1, 'Oro', n=6)
    m.pieza('Sobre', p + Y*.034, 'BolsaCarta'); e = p + Y*.050 + o*.002; m.caja(e, t, uni(Y + t*.10), o, (.031, .024, .0030), H0, 'Tela', b=.2); [m.tubo([e + t*s*.030 + Y*.022 + o*.0036, e + Y*.002 + o*.0040], [.0014]*2, H2, 'Tela', n=4) for s in (1, -1)]; H = corazon_(); m.loft([np.array([e + o*h + t*x*.00062 + Y*(y*.00062 + .004) for x, y in H]) for h in (.003, .0065)], R1, 'Tela', jit=.02)
    # la mantita de cachorro, enrollada atrás con dos correas
    c = V(0, .545, -.172); m.pieza('Rollo', c + V(0, .03, .03), 'Cadera'); [m.loft([ovalo(c + X*x, Y, Z, r, r, n=13, p=2) for x in np.linspace(-.112, .112, 9)], lambda u, k, q, n: P1 if (int(u*8) + k) % 4 == 0 and int(u*8) % 2 == 0 else (M0 if (k + int(u*8)) % 2 else M1), 'Tela') for r in (.036,)]
    for s in (1, -1): m.tubo([c + V(s*.1135, .030*math.cos(g)*(1 - g/14), .030*math.sin(g)*(1 - g/14)) for g in np.linspace(0, 13, 28)], [.0040]*28, M2, 'Tela', n=4)
    for x in (-.058, .058): m.tubo([c + V(x, .040*math.cos(g), .040*math.sin(g)) for g in np.linspace(0, TAU, 15)], [.0055]*15, L1, 'Cuero', n=5, tapas=(False, False)); m.caja(c + V(x, .010, -.042), X, Y, Z, (.010, .008, .004), O1, 'Oro', b=.3); m.tubo([c + V(x, .036, .010), c + V(x, .056, .040)], [.0055]*2, L1, 'Cuero', n=5)


# ------------------------------------------------------------------------------ brazos
S_J, E_J, W_J = V(.246, .908, -.012), V(.356, .726, -.026), V(.428, .556, .040)
def brazos(m):
    m.brazo, m.mano = {}, {}
    for s, l in ((1, 'D'), (-1, 'I')):
        Ho, E0, W0 = esp(S_J, s), esp(E_J, s), esp(W_J, s); d = uni(E0 - Ho); d2 = uni(W0 - E0); m.brazo[l] = dict(S=Ho, E=E0, W=W0); o = uni(X*s - d*np.dot(X*s, d)); f = np.cross(d, o); f = f if f[2] > 0 else -f
        piel = lambda c, n, oo=o, sem=s: mz(pelo(c, n, sem=3 + sem, man=.66), F0, lim_(-1.5*float(n @ oo) - .55))
        m.pieza('Brazo' + l, Ho, 'Pecho'); secs = [(-.38, .044, .044, .044), (-.26, .072, .070, .068), (-.05, .089, .084, .080), (.16, .092, .088, .082), (.34, .076, .078, .070), (.52, .064, .078, .061), (.70, .061, .074, .061), (.86, .049, .054, .053), (1.04, .043, .044, .046)]
        malla(m, np.array([[mz(Ho, E0, t) + o*math.cos(g)*w + f*math.sin(g)*(a if math.sin(g) > 0 else b) for g in (TAU*j/16 for j in range(16))] for t, w, a, b in secs]), lambda c, n, u, v: piel(c, n), 'Pelo', cv=True, ref=lambda c, A=Ho, D=d: c - A - D*float((c - A) @ D), jit=.035); m.loft([ovalo(mz(Ho, E0, t), o, f, .040, .040, n=16) for t in (-.385, -.38)], F2, 'Pelo')
        if s < 0: parche(m, Ho, E0, o, f)
        else: [m.tubo([q + (o*.98 + f*.2)*0 for q in L], [.0012, .0044, .0044, .0012], CIC, 'Goma', n=5, aplana=.6) for L in ([mz(Ho, E0, .10 + .11*k + .05*i) + (o*math.cos(.9 - .38*i) + f*math.sin(.9 - .38*i))*.0925 for i in range(4)] for k in range(3))]          # tres zarpazos viejos
        # antebrazo: músculo, vendas, y la codera de choque
        m.pieza('Antebrazo' + l, E0, 'Brazo' + l); o2 = uni(X*s - d2*np.dot(X*s, d2)); f2 = np.cross(d2, o2); f2 = f2 if f2[2] > 0 else -f2; sec = [(-.16, .030, .030), (0, .044, .045), (.18, .056, .054), (.38, .056, .053), (.62, .045, .043), (.84, .036, .035), (1.04, .034, .033)]; r_ = lambda t: float(np.interp(t, [q[0] for q in sec], [q[1] for q in sec]))
        malla(m, np.array([[mz(E0, W0, t) + o2*math.cos(g)*w + f2*math.sin(g)*h for g in (TAU*j/15 for j in range(15))] for t, w, h in sec]), lambda c, n, u, v, q=piel: q(c, n), 'Pelo', cv=True, ref=lambda c, A=E0, D=d2: c - A - D*float((c - A) @ D), jit=.035); m.loft([ovalo(mz(E0, W0, t), o2, f2, .030, .030, n=12) for t in (-.165, -.16)], F2, 'Pelo')
        for k in range(8): t = .40 + .078*k; m.tubo([mz(E0, W0, t + .035*math.sin(g + k*1.3)) + (o2*math.cos(g) + f2*math.sin(g))*(r_(t) + .0045 + .002*(k % 2)) for g in np.linspace(0, TAU, 16)], [.0125]*16, (H0, H1, H0, H2, H0, H1, H0, H1)[k], 'Tela', n=5, tapas=(False, False), aplana=.5, jit=.05)
        cordel(m, [mz(E0, W0, .46 + .40*g/(2*TAU)) + (o2*math.cos(g*s) + f2*math.sin(g*s))*(r_(.60) + .0095) for g in np.linspace(0, 2*TAU, 34)], .0036, [R1, R2], 'Tela', n=4)
        coraza(m, E0, uni(-f2 + o2*.25 - d*.0 + d2*-.35), d2, .058, .0, 'codo')
        [m.tubo([mz(E0, W0, t) + (o2*math.cos(g) + f2*math.sin(g))*(r_(t) + .0065) for g in np.linspace(0, TAU, 16)], [.0062]*16, B1, 'Goma', n=5, tapas=(False, False), aplana=.7) for t in (.10, .24)]
        if s > 0: reloj(m, mz(E0, W0, .90), d2, o2, f2, r_(.90))
        mano(m, l, s, W0, d2)

def coraza(m, c, n, d, r, sube_, tipo):
    """Pieza dura de codera o rodillera: cúpula facetada con tres garras rojas pintadas."""
    n = uni(n); u = uni(d - n*np.dot(d, n)); t = np.cross(u, n); k = 1.0 if tipo == 'codo' else 1.0
    f = lambda a, q, h: c + (t*math.cos(a)*.88 + u*math.sin(a)*1.14)*r*q + n*h
    A_ = [TAU*(j + .5)/12 for j in range(12)]; H_ = [(1.0, .30, B2), (1.03, .46, S3), (.88, .72, S2), (.56, .93, S2), (.20, 1.0, S1)]; m.loft([np.array([f(a, q, r*h) for a in A_]) for q, h, _ in H_], lambda w, k_, p, v: (B2 if w < .25 else (S3 if (k_ % 3 == 0) else mz(S2, S1, lim_(.2 + .7*float(v @ Y))))), 'Metal', (False, True), jit=.05); m.tubo([f(a, 1.02, r*.34) for a in A_ + A_[:1]], [.0062]*13, B1, 'Goma', n=5, tapas=(False, False))
    al = lambda x, y: c + t*x*r + u*y*r + n*r*(1.03 - .52*(x*x*1.2 + y*y*.75)); [m.tubo([al(x + .10, .46), al(x + .02, .02), al(x - .08, -.42)], [.0006, r*.085, .0006], R1, 'Tela', n=5, jit=0) for x in (-.34, 0, .34)]

def trazos_(q):
    """Los trazos de una letra; la Á lleva su tilde."""
    from shinobi import TRAZOS
    return TRAZOS[q] if q != 'Á' else list(TRAZOS['A']) + [[(.44, 1.10), (.74, 1.36)]]

def parche(m, Ho, E0, o, f):
    """El parche bordado del brazo: un corazón con una cinta que dice MAMÁ."""
    d = uni(E0 - Ho); c0 = mz(Ho, E0, .20); B = lambda x, y, h: c0 + d*(-y) + (o*math.cos(x/.090 + .32) + f*math.sin(x/.090 + .32))*(float(np.interp(.20 - y/.21, (-.05, .16, .34, .52), (.089, .092, .077, .067))) + h); H = corazon_(); k = .0030
    m.loft([np.array([B(x*k*q, (y + 2)*k*q, h) for x, y in H]) for q, h in ((1.12, -.004), (1.12, .0035), (1.0, .0055), (.55, .0085), (.05, .0095))], lambda u, k_, c, n: H0 if u < .25 else (R1 if u < .7 else R0), 'Tela', (False, True), jit=.03)
    G = np.array([[B(x, -.004 + y + .010*math.sin(x*42), .0110) for x in np.linspace(-.060, .060, 11)] for y in (-.0135, 0, .0135)]); pano(m, G, normales(G, c0), .004, H0, borde=O1)
    for i, q in enumerate('MAMÁ'):
        for L in trazos_(q): m.tubo([B(-.040 + .0268*i + (a - .5)*.0185, -.0055 + .010*math.sin((-.040 + .0268*i)*42) + (b - .5)*.0148, .0165) for a, b in L], [.0021]*len(L), K1, 'Tinta', n=4, jit=0)

def reloj(m, c, d, o, f, r):
    """Reloj digital de plástico, el último grito de 1985."""
    n = uni(o*.55 - f*.85); t = np.cross(d, n); m.tubo([c + (o*math.cos(g) + f*math.sin(g))*(r + .011) for g in np.linspace(0, TAU, 17)], [.0085]*17, B2, 'Goma', n=5, tapas=(False, False), aplana=.5); q = c + n*(r + .017); m.caja(q, t, d, n, (.021, .019, .0080), B1, 'Goma', b=.35); m.caja(q + n*.0068, t, d, n, (.0155, .0110, .0022), rgb('#9fbf7a'), 'FxVerde', b=.15, jit=0); [m.caja(q + n*.0092 + t*x, t, d, n, (.0020, .0068, .0006), NEGRO, 'Tinta', b=.1) for x in (-.009, -.003, .005, .010)]; [m.gema(q + t*s*.0225 + d*x, t*s, .0034, .003, O1, 'Oro', n=5) for s in (1, -1) for x in (-.009, .009)]

def mano(m, l, s, W0, f0):
    """Zarpa con guante sin dedos: nudillos duros, cuatro dedos de dos falanges y garras."""
    p0 = uni(-X*s - f0*np.dot(-X*s, f0)); t0 = np.cross(f0, p0); t0 = t0 if t0[2] > 0 else -t0; at = lambda f, t, p=0.0: W0 + f0*f + t0*t + p0*p; m.pieza('Mano' + l, W0, 'Antebrazo' + l)
    m.loft([biselada(at(f, t), t0, -p0, w, h, .55) for f, t, w, h in ((-.016, 0, .031, .029), (.010, .001, .038, .030), (.040, .001, .047, .029), (.066, 0, .047, .025), (.080, 0, .039, .018))], lambda u, k, c, n: L0 if float(n @ p0) < -.4 else L1, 'Cuero', jit=.04)
    m.tubo([at(-.004, math.cos(g)*.036, math.sin(g)*.034) for g in np.linspace(0, TAU, 15)], [.0075]*15, L2, 'Cuero', n=5, tapas=(False, False), aplana=.7); m.caja(at(-.004, 0, -.036), t0, f0, -p0, (.012, .010, .004), O1, 'Oro', b=.3)
    G = np.array([[at(f, x*w, -.0285 - .006*(1 - x*x)) for x in (-1, -.5, 0, .5, 1)] for f, w in ((.018, .028), (.040, .036), (.062, .041), (.080, .040))]); pano(m, G, normales(G, at(.04, 0, .04)), .0065, lambda c, n, u, v: B1 if u < .6 else B2, 'Goma', borde=B0); [m.gema(at(.072, x, -.036), uni(-p0 + f0*.55), .0130, .0095, S2, 'Metal', n=7, h2=.004) for x in (.027, 0, -.027)]; m.tubo([at(.030, x, -.037) for x in (-.020, 0, .020)], [.003, .0042, .003], R1, 'Tela', n=4)
    [m.gema(at(.040, x, .0285), p0, .010, .004, LEN, 'Goma', n=7) for x in (0,)]; D = []
    for i, (b, dr, La, Lb, r) in enumerate(((at(.020, .038, .006), uni(f0*.62 + t0*.78 + p0*.14), .036, .030, .0170), (at(.074, .030, 0), uni(f0 + t0*.15), .035, .030, .0168), (at(.080, 0, 0), uni(f0), .038, .032, .0174), (at(.073, -.030, 0), uni(f0 - t0*.17), .033, .028, .0160))):
        a, c = f'Dedo{l}{i}a', f'Dedo{l}{i}b'; lado = uni(np.cross(dr, p0)); m.pieza(a, b, 'Mano' + l); e = b + dr*La; g = e + dr*Lb
        m.loft([ovalo(b - dr*.012, lado, p0, r*.94, r*.94, n=8), ovalo(b + dr*La*.35, lado, p0, r*1.03, r*1.0, n=8), ovalo(b + dr*La*.66, lado, p0, r*1.05, r*1.02, n=8)], lambda u, k, q, n: L0 if float(n @ p0) < 0 else L1, 'Cuero', jit=.03); aro(m, b + dr*La*.66, dr, r*1.0, .0032, L2, 'Cuero', n=9, n2=4, arriba=p0); m.loft([ovalo(b + dr*La*.5, lado, p0, r*.88, r*.88, n=8), ovalo(e - dr*.002, lado, p0, r*.92, r*.92, n=8), ovalo(e + dr*.006, lado, p0, r*.66, r*.66, n=8)], F1, 'Pelo')
        m.pieza(c, e, a); cc = lambda u, k, q, n: F0 if float(n @ p0) > .35 else mz(F1, F0, u*.8); m.loft([ovalo(e - dr*.007, lado, p0, r*.64, r*.64, n=8), ovalo(e + dr*.003, lado, p0, r*.94, r*.94, n=8), ovalo(e + dr*Lb*.62, lado, p0, r*1.02, r*.98, n=8), ovalo(g, lado, p0, r*.78, r*.76, n=8), ovalo(g + dr*.006, lado, p0, r*.40, r*.38, n=8)], cc, 'Pelo', jit=.03); m.gema(e + dr*Lb*.62 + p0*r*.86, p0, r*.55, .0035, LEN, 'Goma', n=6); m.mechon(g - dr*.004 - p0*r*.22, uni(dr - p0*.18), .024, .0052, .0062, H1, BLANCO, arriba=-p0, dobla=p0*.55, quilla=1, mat='Goma')
        ej = uni(np.cross(dr, p0)); ej = uni(np.cross(dr, uni(p0*.75 - t0*.55 + f0*.15))) if i == 0 else ej; D.append((a, c, ej, i, float(np.sign(np.dot(np.cross(ej, dr), p0)))))
    m.mano[l] = dict(f=f0, p=p0, t=t0, c=at(.056, 0, .022), dedos=D, s=s)


# ------------------------------------------------------------------------------ piernas y botas
H_J, K_J, A_J = V(.092, .530, -.004), V(.128, .308, .040), V(.134, .088, -.012); GPIE = 12.0
def piernas(m):
    m.pata = {}
    for s, l in ((1, 'D'), (-1, 'I')):
        H, K, A = esp(H_J, s), esp(K_J, s), esp(A_J, s); m.pata[l] = dict(H=H, K=K, A=A); d = uni(K - H); o = uni(X*s - d*np.dot(X*s, d)); f = np.cross(d, o); f = f if f[2] > 0 else -f; m.pieza('Muslo' + l, H, 'Cadera'); ar = lambda g, t: 1 + .035*math.sin(g*5 + t*9 + s) + .02*math.sin(g*9 - t*13)
        secs = [(-.24, .046, .048, .048), (-.10, .076, .078, .080), (.06, .088, .090, .094), (.28, .091, .092, .092), (.50, .084, .086, .080), (.72, .074, .078, .070), (.90, .066, .070, .064), (1.06, .060, .062, .060)]
        malla(m, np.array([[mz(H, K, t) + (o*math.cos(g)*w + f*math.sin(g)*(a if math.sin(g) > 0 else b))*ar(g, t) for g in (TAU*j/18 for j in range(18))] for t, w, a, b in secs]), lambda c, n, u, v: camuflaje(c, n), 'Tela', cv=True, ref=lambda c, A_=H, D=d: c - A_ - D*float((c - A_) @ D), jit=.05); m.loft([ovalo(mz(H, K, t), o, f, .058, .060, n=14) for t in (1.055, 1.065)], J2, 'Tela')
        # bolsillo de costado, con tapa
        q = mz(H, K, .46) + o*.092; m.caja(q, f, d, o, (.040, .044, .0125), camuflaje(q)*.92, 'Tela', b=.4); m.caja(q - d*.028 + o*.008, f, d, o, (.043, .018, .0100), J1 if s > 0 else J0, 'Tela', b=.4); m.gema(q - d*.022 + o*.019, o, .0075, .004, O1, 'Oro', n=7)
        if s < 0:                                               # curita en el muslo, con dibujitos: se la puso el cabo
            q = lambda x, y: mz(H, K, .42 + y) + (f*math.cos(x) + o*math.sin(x))*.0945; [m.caja(q(.12, .0), uni(d*c + (o if True else o)*k), uni(o*c - d*k), f, (.036, .0125, .0045), rgb('#ffb7c8'), 'Goma', b=.5) for c, k in ((.8, .6), (.8, -.6))]; m.gema(q(.12, 0) + f*.0055, f, .008, .003, R1, 'Goma', n=8)
        # canilla: pantalón metido en la bota, rodillera y bota
        m.pieza('Pierna' + l, K, 'Muslo' + l); d2 = uni(A - K); o2 = uni(X*s - d2*np.dot(X*s, d2)); f2 = np.cross(d2, o2); f2 = f2 if f2[2] > 0 else -f2; sec = [(-.16, .042, .042, .042), (-.04, .058, .058, .058), (.10, .064, .060, .066), (.28, .066, .058, .072), (.44, .068, .062, .074), (.54, .066, .062, .070), (.60, .050, .050, .054)]
        malla(m, np.array([[mz(K, A, t) + (o2*math.cos(g)*w + f2*math.sin(g)*(a if math.sin(g) > 0 else b))*(1 + .05*math.sin(g*6 + t*11)*(t > .2)) for g in (TAU*j/18 for j in range(18))] for t, w, a, b in sec]), lambda c, n, u, v: camuflaje(c, n), 'Tela', cv=True, ref=lambda c, A_=K, D=d2: c - A_ - D*float((c - A_) @ D), jit=.05); m.loft([ovalo(mz(K, A, t), o2, f2, .042, .042, n=14) for t in (-.165, -.16)], J2, 'Tela')
        coraza(m, K + f2*.006 + d2*.004, uni(f2 - d2*.10), -d2, .068, 0, 'rodilla'); [m.tubo([mz(K, A, t) + (o2*math.cos(g)*.0655 + f2*math.sin(g)*.066) for g in np.linspace(0, TAU, 17)], [.0068]*17, B1, 'Goma', n=5, tapas=(False, False), aplana=.7) for t in (.07, .25)]
        bo = [(.50, .053, .052, .056), (.56, .056, .055, .059), (.70, .050, .050, .055), (.86, .045, .048, .052), (1.00, .043, .050, .052), (1.10, .042, .050, .050)]; m.loft([ovalo(mz(K, A, t), o2, f2, w, a, b, n=16) for t, w, a, b in bo], lambda u, k, c, n: B1 if ruido(c, 22, 6) < .62 else B0, 'Cuero', jit=.05); aro(m, mz(K, A, .52), d2, .0565, .0080, B0, 'Cuero', n=18, n2=5, arriba=f2)
        for k in range(4):                                      # cordones
            t = .58 + .125*k; r_ = .0535
            for e in (1, -1): m.tubo([mz(K, A, t) + o2*e*.020 + f2*r_*.94, mz(K, A, t + .06) + f2*(r_ + .004), mz(K, A, t + .12) - o2*e*.020 + f2*r_*.94], [.0032]*3, J3, 'Tela', n=4)
        q = mz(K, A, .57) + f2*.058; [m.tubo([q, q + o2*e*.022 + Y*.010 + f2*.006, q + o2*e*.030 - Y*.008 + f2*.006, q + f2*.003], [.0030]*4, J3, 'Tela', n=4) for e in (1, -1)]
        pie(m, l, s, A)

def pie(m, l, s, A):
    """Bota de campaña: suela con tacos, puntera rota y tres garras que se le salieron."""
    a = math.radians(s*GPIE); F, La = V(math.sin(a), 0, math.cos(a)), V(math.cos(a), 0, -math.sin(a)); at = lambda f, w, y: V(A[0], 0, A[2]) + F*f + La*w*s + Y*y; m.pata[l].update(F=F, La=La); m.pieza('Pie' + l, A, 'Pierna' + l); cu = lambda u, k, c, n: B1 if ruido(c, 24, 6) < .6 else B0
    m.loft([ovalo(at(f, 0, y), La, Y, w, h1, h2, n=14, p=2.7) for f, y, w, h1, h2 in ((-.064, .050, .022, .024, .024), (-.054, .054, .040, .040, .032), (-.020, .060, .050, .050, .038), (.020, .056, .052, .044, .034), (.056, .050, .054, .030, .028), (.086, .046, .054, .022, .024))], cu, 'Cuero', jit=.04)
    su = lambda y, k, f0, f1: np.array([at(f, w*k, y) for f, w in L_(f0, f1)])
    def L_(f0, f1): t = np.linspace(0, 1, 7); an = lambda f: float(np.interp(f, (-.072, -.055, -.02, .03, .08, .12, .150, .166), (.012, .040, .047, .047, .057, .058, .044, .014))); R = [(f0 + (f1 - f0)*q, an(f0 + (f1 - f0)*q)) for q in t]; return R + [(f, -w) for f, w in R[::-1]]
    m.loft([su(.004, .96, -.072, .082), su(.007, 1.0, -.072, .084), su(.026, 1.02, -.072, .084), su(.030, .98, -.070, .082)], lambda u, k, c, n: B3 if n[1] < -.5 or u > .25 else B2, 'Goma', jit=.05)
    for f in (-.055, -.036, -.017): [m.caja(at(f, w, .005), La, Y, F, (.017, .005, .0065), B2, 'Goma', b=.2) for w in (.020, -.020)]
    m.tubo([at(-.066, 0, .034), at(-.069, 0, .070), at(-.060, 0, .104)], [.012, .010, .006], B2, 'Cuero', n=5)
    for i, f in enumerate((.012, .034, .056)): y = .1035 - .017*i; m.tubo([at(f, .030, y - .018), at(f + .004, 0, y), at(f, -.030, y - .018)], [.0034]*3, J3, 'Tela', n=4)
    b = at(.078, 0, .030); m.pieza('Punta' + l, b, 'Pie' + l); m.loft([ovalo(at(f, 0, y), La, Y, w, h1, h2, n=14, p=2.7) for f, y, w, h1, h2 in ((.072, .044, .052, .020, .022), (.092, .044, .056, .024, .024), (.120, .042, .056, .024, .022), (.144, .038, .046, .018, .018), (.158, .034, .026, .010, .012))], lambda u, k, c, n: B0 if u > .45 and n[1] > -.2 else cu(u, k, c, n), 'Cuero', jit=.05); m.loft([su(.004, .96, .078, .160), su(.007, 1.0, .076, .166), su(.024, 1.02, .076, .166), su(.028, .98, .078, .162)], lambda u, k, c, n: B3 if n[1] < -.5 or u > .25 else B2, 'Goma', jit=.05); [m.caja(at(f, w, .005), La, Y, F, (.020, .005, .0065), B2, 'Goma', b=.2) for f in (.092, .112, .132) for w in (.024, -.024)]; m.tubo([at(.128, w, y) for w, y in ((-.050, .034), (-.030, .056), (0, .064), (.030, .056), (.050, .034))], [.0045]*5, B2, 'Cuero', n=5)
    for w, g in ((-.028, -.14), (0, 0), (.028, .14)): q = at(.146 - abs(w)*.35, w, .036); m.gema(q - F*.004, uni(F + La*s*g), .0125, .009, F0, 'Pelo', n=7); m.mechon(q, uni(F + La*s*g + Y*.10), .040, .0090, .0085, H1, BLANCO, arriba=Y, dobla=(0, -.55, 0), quilla=1, mat='Goma')


# ------------------------------------------------------------------------------ el Cabo Cascarón
def pollito(m):
    """Un pollito con media cáscara de casco, pañuelo y muchas ganas. Se modela parado, con las patas en y = 0, y vive en el bolsillo."""
    a = V(0, 0, 0); q = m.nido; m.polo = q['p'] + q['u']*-.022 + q['n']*.008; m.pieza('Pollo', a, 'Lince'); B = lambda u, k, c, n: P0 if n[1] > .2 or n[2] > .55 else (P1 if n[1] > -.5 else P2)
    for s, l in ((1, 'D'), (-1, 'I')): m.pieza('PolPata' + l, V(s*.016, .024, 0), 'Pollo'); m.tubo([V(s*.016, .026, 0), V(s*.016, .004, .002)], [.0045, .0036], O2, 'Goma', n=5); [m.tubo([V(s*.016, .004, .002), V(s*.016 + math.sin(g)*.019, .0024, .002 + math.cos(g)*.019)], [.0036, .0014], O1, 'Goma', n=5) for g in (-.6, 0, .6)]
    m.pieza('PolCuerpo', V(0, .030, 0), 'Pollo'); bola(m, V(0, .052, -.002), (.040, .034, .038), B, 'Pelo', n=12, filas=(-.97, -.80, -.45, 0, .45, .80, .97)); [m.mechon(V(x*.4, .050 + .008*i, -.032), uni(V(x, .55, -1)), .026, .010, .005, P1, P0, arriba=Y, mat='Pelo') for i, x in enumerate((.3, -.3, 0))]
    m.tubo([V(math.sin(g)*.0305, .082 + .003*math.cos(g), math.cos(g)*.0290) for g in np.linspace(0, TAU, 15)], [.0075]*15, R1, 'Tela', n=5, tapas=(False, False)); m.mechon(V(0, .084, .026), uni(V(.05, -1, .45)), .034, .017, .0035, R1, R2, arriba=Z, perfil=((0, 1), (.5, .7), (1, 0)), mat='Tela')
    for s, l in ((1, 'D'), (-1, 'I')): p = V(s*.036, .064, 0); m.pieza('PolAla' + l, p, 'PolCuerpo'); m.mechon(p, uni(V(s*.42, -1, .10)), .046, .018, .008, P1, P2, arriba=X*s, dobla=(s*.3, .1, 0), perfil=((0, .6), (.35, 1), (.7, .8), (1, .25)), mat='Pelo')
    c = V(0, .118, .002); m.pieza('PolCabeza', V(0, .088, 0), 'PolCuerpo'); bola(m, c, (.041, .038, .039), B, 'Pelo', n=13, filas=(-.97, -.80, -.45, 0, .45, .80, .97)); [m.gema(c + V(s*.030, -.012, .024), uni(V(s*.8, -.2, .7)), .0085, .003, rgb('#ff9a6a'), 'Pelo', n=7) for s in (1, -1)]
    m.mechon(c + V(0, -.004, .034), uni(V(0, .02, 1)), .024, .0125, .0070, O1, O1, arriba=Y, dobla=(0, -.35, 0), mat='Goma'); m.pieza('PolPico', c + V(0, -.009, .034), 'PolCabeza'); m.mechon(c + V(0, -.010, .033), uni(V(0, -.05, 1)), .017, .0095, .0045, O2, O2, arriba=-Y, mat='Goma')
    for s, l in ((1, 'D'), (-1, 'I')):
        e = c + V(s*.0165, .0055, .0335); d = uni(V(s*.42, .1, 1)); m.pieza('PolOjo' + l, e, 'PolCabeza'); m.gema(e + d*.001, d, .0092, .0052, NEGRO, 'Tinta', n=10); m.gema(e + d*.0052 + V(-.002, .0032, 0), d, .0034, .0016, BLANCO, 'Brillo', n=6)
        m.pieza('PolFeliz' + l, e, 'PolCabeza', .002); S_ = np.cross(Y, d); m.tubo([e + d*.0050 + S_*x*.0085 + Y*(.0050*math.cos(x*1.4) - .002) for x in (-1, -.5, 0, .5, 1)], [.0012, .0022, .0024, .0022, .0012], NEGRO, 'Tinta', n=4)
        m.pieza('PolCeja' + l, e + V(0, .0120, .003), 'PolCabeza'); m.tubo([e + V(s*x, .0120 + y, .0035) for x, y in ((-.008, -.0024), (0, 0), (.009, .0016))], [.0014, .0026, .0010], F5, 'Pelo', n=4)
    # el casco: media cáscara con el borde quebrado, tres manchas de camuflaje y barbijo
    m.pieza('PolCasco', c + V(0, .016, 0), 'PolCabeza'); n_ = 18; cc = c + V(0, .010, -.001); A_ = [TAU*k/n_ for k in range(n_)]; G = np.array([[cc + V(math.sin(g)*.0475*math.cos(e), .0560*math.sin(e), math.cos(g)*.0465*math.cos(e)) for g, e in ((g, math.radians(e0 if i else (5 if k % 2 else 17))) for k, g in enumerate(A_))] for i, e0 in enumerate((0, 26, 44, 62, 78, 88))])
    pano(m, G, normales(G, cc, cv=True), .0035, lambda q, n, u, v: (J0 if ruido(q, 42, 2) > .5 else J1) if ruido(q, 34, 9) > .60 else H0, 'Tela', cv=True, dorso=H1, borde=H1); m.cara(G[-1][::-1] if Modelo._normal(G[-1])[1] < 0 else G[-1], Y, H0, 'Tela'); [m.tubo([c + V(s*.043, .016, .006), c + V(s*.036, -.018, .016), c + V(s*.010, -.036, .022)], [.0020]*3, L2, 'Cuero', n=4) for s in (1, -1)]


# ------------------------------------------------------------------------------ cosas que saca en las esperas
def utileria(m):
    # la carta de mamá: hoja con dobleces; por detrás (lo que se ve de frente) un corazón, un beso y MAMÁ
    m.pieza('Carta', (0, 0, 0), 'Lince', .002); f = lambda x, y: V(x*.105, y*.076, .010*abs(math.sin((y + 1)*math.pi*.75)) - .010*x*x); G = np.array([[f(x, y) for x in np.linspace(-1, 1, 7)] for y in np.linspace(-1, 1, 10)]); pano(m, G, np.broadcast_to(Z, G.shape), .0022, H0, dorso=H0, borde=H1)
    for k in range(6): y = .62 - .24*k; m.tubo([f(x, y) - Z*.0014 for x in np.linspace(-.78, .78 - .5*(k == 5), 7)], [.0016]*7, M2, 'Tinta', n=4, jit=0)          # lo escrito
    H = corazon_(); m.loft([np.array([f(.62 + x*.021, .30 + y*.026) + Z*h for x, y in H]) for h in (.0015, .0050)], R1, 'Tela', jit=.02)
    for i, q in enumerate('MAMÁ'):
        for L in trazos_(q): m.tubo([f(-.72 + .30*i + (a - .5)*.22, .30 + (b - .5)*.42) + Z*.0040 for a, b in L], [.0036]*len(L), R1, 'Tinta', n=4, jit=0)
    for sg, w in ((1, .30), (-1, .26)): m.tubo([f(.02 + x*.34, -.44 + sg*(.14 - .10*abs(x)) - (.03 if sg > 0 and abs(x) < .15 else 0)) + Z*.0040 for x in np.linspace(-1, 1, 9)], [.001, .005, .008, .009, .0075, .009, .008, .005, .001], R0, 'Tela', n=5, jit=.03, aplana=.4, arriba=Z)          # el beso
    m.pieza('Armonica2', (0, 0, 0), 'Lince', .002); q = m.armo; armonica(m, V(0, 0, 0), X*1.0, Y, Z); m.armo = q
    # mantita abierta, con patitos
    m.pieza('Manta', (0, 0, 0), 'Lince', .002); f = lambda x, y: V(x*.30, .008 + .007*math.sin(x*7 + y*3) + .005*math.sin(y*9), y*.24); G = np.array([[f(x, y) for x in np.linspace(-1, 1, 15)] for y in np.linspace(-1, 1, 12)])
    pat = lambda u, v: (int(u*11) in (2, 5, 8) and int(v*14) in (2, 6, 10)); pano(m, G, np.broadcast_to(Y, G.shape), .010, lambda c, n, u, v: P1 if pat(u, v) else (M2 if u < .09 or u > .91 or v < .07 or v > .93 else (M0 if (int(u*11) + int(v*14)) % 2 else M1)), borde=M2, dorso=M1)
    # mariposa
    m.pieza('Mariposa', (0, 0, 0), 'Lince', .002); m.tubo([V(0, 0, -.022), V(0, .002, 0), V(0, .003, .020)], [.003, .0062, .0045], K1, 'Pelo', n=6); [m.tubo([V(s*.002, .005, .020), V(s*.012, .018, .034)], [.0014, .0010], K1, 'Pelo', n=4) for s in (1, -1)]
    for s, l in ((1, 'D'), (-1, 'I')):
        m.pieza('Ala' + l, V(s*.004, .003, 0), 'Mariposa')
        for c0, esc, col in ((V(s*.036, .003, .016), (.036, .030), rgb('#ff5fa8')), (V(s*.028, .002, -.020), (.027, .022), rgb('#d23a8c'))):
            q = lambda k, h: np.array([c0 + V(math.cos(a)*esc[0]*k*(1 + .15*math.sin(2*a)), h, math.sin(a)*esc[1]*k) for a in (TAU*(j + .5)/12 for j in range(12))]); m.loft([q(1, -.001), q(1.02, .001), q(.78, .0022), q(.02, .0024)], lambda u, k, c, n, col=col: K1 if u < .5 else (P0 if u > .72 else col), 'Tela', jit=.04)
    # el arbusto: un matorral con dos ojos (camuflaje de campaña)
    m.pieza('Arbusto', (0, 0, 0), 'Lince', .002); az = random.Random(5)
    for i, (x, y, z, r) in enumerate(((0, .30, 0, .30), (.24, .22, .02, .22), (-.24, .22, 0, .23), (.10, .50, 0, .20), (-.12, .50, .03, .20), (0, .20, .22, .20), (.02, .22, -.22, .21))): matorral(m, V(x, y, z), r, i)
    for _ in range(190):
        a, e = az.uniform(0, TAU), az.uniform(-.1, 1.45); o = V(math.sin(a)*math.cos(e), math.sin(e), math.cos(a)*math.cos(e)); p = m.pegar(['Arbusto'], [V(0, .25, 0) + o*1.2], [-o], 1.6)[0] if False else None
        q = V(0, .28, 0) + o*np.array([.44, .40, .40])*az.uniform(.90, 1.02); m.mechon(q, uni(o + V(az.uniform(-.6, .6), az.uniform(-.2, .8), az.uniform(-.6, .6))), az.uniform(.07, .12), .024, .004, *((V2, V0), (rgb('#3f7a30'), rgb('#8fd04a')), (V3, V1))[_ % 3], arriba=o, mat='Tela')
    for s, l in ((1, 'D'), (-1, 'I')):
        e = V(s*.085, .36, .395); m.pieza('ArbOjo' + l, e, 'Arbusto'); m.gema(e, Z, .058, .020, ESCL, 'Ojo', n=14, h2=.03); m.gema(e + Z*.0165, Z, .036, .008, IV[l][1], 'Iris' + l, n=12); m.gema(e + V(0, 0, .0235), Z, .016, .004, NEGRO, 'Tinta', n=8, aplana=1.7); m.gema(e + V(-.012, .016, .0245), Z, .009, .003, BLANCO, 'Brillo', n=7)
def matorral(m, c, r, sem): from shinobi import grumo; G = (V3, V2, rgb('#2f5a24'), rgb('#4f8a34')); grumo(m, c, r, lambda q, n, u, v: G[int(ruido(q, 11, sem)*3.99)]*(.8 + .3*lim_(.5 + .5*float(n[1]))), 'Tela', sem + 200, n=11, picos=.35)


SIN_LUZ = ('Ojo', 'IrisD', 'IrisI', 'Brillo', 'FxRojo', 'FxNaranja', 'FxSol', 'FxVerde', 'FxAgua', 'FxRosa', 'FxLila', 'Tinta')
FANTASMAS = [n + l for l in 'DI' for n in ('Risa', 'Equis', 'Mareo', 'Corazon', 'Llama', 'Agua', 'PolFeliz')]
SUELTAS = ('Carta', 'Armonica2', 'Manta', 'Mariposa', 'AlaD', 'AlaI', 'Arbusto', 'ArbOjoD', 'ArbOjoI')
def hornear_luz(m):
    fx = [n for n in m.orden if n.startswith('Fx') or n in FANTASMAS]; po = [n for n in m.orden if n.startswith('Pol') and n not in fx]; cu = [n for n in m.orden if n not in fx and n not in SUELTAS and n not in po and n != 'Boina']; k = dict(sin_mats=SIN_LUZ, dist=.24, minimo=.42)
    luz_contacto(m, cu, cu, **k); luz_contacto(m, ['Boina'], cu + ['Boina'], **k); luz_contacto(m, po, po, sin_mats=SIN_LUZ, dist=.05, minimo=.6); luz_contacto(m, ['Arbusto'], ['Arbusto'], sin_mats=SIN_LUZ, dist=.25, minimo=.45)

KC, CUE = 1.17, V(0, 1.045, -.005)          # la cabeza se modela en su medida y al final se agranda desde el cuello
def grande(p): return CUE + (np.asarray(p, float) - CUE)*KC          # un punto de la cabeza, ya agrandado
def crece_cabeza(m):
    hijas = []; q = ['Cabeza']
    while q: n = q.pop(); hijas.append(n); q += [h for h in m.orden if m.piezas[h]['padre'] == n]
    from raton_ladron import escalar; escalar(m, hijas, CUE, KC)
def construir(con_clips=False, solo=None):
    m = Modelo('Lince_comando', 21); materiales(m); m.pieza('Lince', (0, 0, 0)); tronco(m); cabeza(m); crece_cabeza(m); brazos(m); piernas(m); pollito(m); utileria(m)
    try: import comando_fx; comando_fx.piezas(m)
    except ImportError: pass
    m.raiz = 'Lince'
    if con_clips: hornear_luz(m); import comando_clips; m.rival = comando_clips.animar(m, solo)
    return m

if __name__ == '__main__':
    a = sys.argv[1:]; f = a[0] if a else SALIDA; cl = a[1] if len(a) > 1 else ''
    if cl == '-': m = construir(); hornear_luz(m); print(m.escribir(f))
    else:
        from shinobi import aliviar
        m = construir(True, set(cl.split(',')) if cl else None); print(m.escribir(f), aliviar(f)); r = os.path.join(os.path.dirname(f), 'Recluta_de_trapo.glb')          # el recluta sale al lado, con los mismos clips
        if any(k for k in m.rival.clips): print(m.rival.escribir(r), aliviar(r))
    print(len(m.orden), 'piezas', len([n for n in m.orden if not n.startswith('Fx')]), 'del cuerpo')
