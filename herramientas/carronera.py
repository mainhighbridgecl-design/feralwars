"""Hiena Carroñera (fortaleza), hecha desde cero: la caudilla de una horda que no existe.

Quién es: la bestia más temida de la fortaleza manda un ejército de tres espantapájaros. Los arma ella, con lo que los demás botan: un balde, un colador,
una escoba. Les pone orejas, les pinta colmillos, les pasa lista y les sirve sopa. «Donde otros ven chatarra, ella ve un soldado.» Pelea como si detrás
vinieran miles, y hay una sola cosa que no hace nunca: pegarle a uno de los suyos.
La acompaña Tizón, un murciélago que se cree dragón. Le toca el tambor, usa un casquito con cuernos y una punta de fierro amarrada a la cola, y venera el
cráneo de la hombrera, que según él es de su abuelo.

Lo que lleva: Herrumbre (una cuchilla del porte de una puerta), un caldero con cuero que es su tambor de guerra, el estandarte de la horda (una olla con
orejas y colmillos), una olla abollada de casco, con el mango puesto, y una hoz rota de cimera. Todo lo botó alguien y todo lo arregló ella.

Se modela parada, en bloques, y al final se agranda ESCALA veces: queda en 1,83 hasta el casco y 2,25 con el estandarte. Piezas rígidas con su punto de
giro. Ejes: y arriba, +z adelante; «D» es +x. Lo que empieza con Fx son efectos que esperan escondidos (escala 0,002).

    carronera.py          el cuerpo                              carronera_tabla.py    los ataques: daño, estado y cómo se esquivan
    carronera_cosas.py    armas, tambor, soldados y Tizón        carronera_fx.py       marcas, golpes y señales
    carronera_cuerpo.py   guardia, caras y lo que se mueve solo  carronera_ataques.py  la pelea (ella y el recluta, a la vez)
    carronera_clips.py    esperas, paseos y emociones            carronera_campo.py    el campamento
    carronera_video.py, carronera_sonido.py, carronera_lamina.py

Uso: python3 herramientas/carronera.py [salida.glb] [Clip,Clip...|-]     («-» = sin animaciones; por defecto arte3d/pruebas/carronera/Hiena_carronera.glb)
"""
import math, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from prismas import *
from escultura import *
from raton_ladron import bola, aro, disco, costura, cuerda
from zorrillo import Masa, malla, esp, simetrico, lim_, corazon_

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); SALIDA = os.path.join(RAIZ, 'arte3d/pruebas/carronera/Hiena_carronera.glb'); ESCALA = 1.12
X, Y, Z = V(1, 0, 0), V(0, 1, 0), V(0, 0, 1); TAU = 2*math.pi

P0, P1, P2, P3, P4 = (rgb(c) for c in ('#e2dabb', '#b9b491', '#8f8c6a', '#626149', '#3b3b2e'))          # pelaje ceniza verdoso
K0, K1, K2 = (rgb(c) for c in ('#454640', '#2a2c28', '#171816'))                                        # rayas, manos y hocico
M0, M1, M2, M3 = (rgb(c) for c in ('#b8623a', '#7a3a26', '#452318', '#241512'))                          # crin, con las puntas de óxido
S0, S1, S2, S3, S4 = (rgb(c) for c in ('#d9d3c6', '#a09a90', '#6c6863', '#454341', '#282726'))          # fierro
O0, O1, O2, O3 = (rgb(c) for c in ('#e6904a', '#b9632c', '#83401f', '#4d2616'))                          # óxido
H0, H1, H2, H3 = (rgb(c) for c in ('#f6eacb', '#dcc79c', '#ae9264', '#74603f'))                          # hueso
L0, L1, L2, L3 = (rgb(c) for c in ('#b07d4e', '#805636', '#573a24', '#352217'))                          # cuero
R0, R1, R2, R3 = (rgb(c) for c in ('#e4573a', '#b43425', '#761f1a', '#431110'))                          # trapo rojo
W0, W1 = rgb('#ff5a36'), rgb('#cf2a16')                                                                  # pintura de guerra
T0, T1, T2, T3 = (rgb(c) for c in ('#efe2bf', '#cdb98c', '#9c8659', '#655536'))                          # saco, cuerda y pellejo del tambor
B0, B1, B2 = (rgb(c) for c in ('#d08a78', '#a65a50', '#6c3434'))                                        # encías, orejas por dentro, palmas
BOCA, BOCA2, LEN, LEN2, NEGRO, BLANCO, ESCL, ESCL2 = (rgb(c) for c in ('#4a0f16', '#9a3038', '#f0808a', '#c4525e', '#100e0c', '#ffffff', '#fff6d2', '#e6d6a2'))
IR = tuple(rgb(c) for c in ('#ffe27a', '#ff9a1e', '#e8400e', '#5c1406'))                                # iris de brasa

def materiales(m):
    m.material('Pelo', (.5, .5, .5), rug=.9); m.material('Tela', (.5, .5, .5), rug=.95); m.material('Cuero', (.5, .5, .5), rug=.7); m.material('Hueso', (.5, .5, .5), rug=.6); m.material('Tinta', (.10, .10, .10), rug=.4)
    m.material('Hierro', (.60, .60, .60), met=.40, rug=.42); m.material('Oxido', (.52, .52, .52), rug=.9); m.material('Ojo', (.42, .42, .42), emis=(.26, .24, .18), fuerza=1.0, rug=.3); m.material('Iris', (.40, .20, .06), emis=(.42, .16, .03), fuerza=1.0, rug=.3)
    m.material('Brillo', (.05, .05, .05), emis=(1.0, 1.0, 1.0), fuerza=1.15, rug=.4); m.material('Humo', (.44, .44, .44), emis=(.18, .17, .16), rug=1.0); m.material('Pintura', (.52, .52, .52), rug=.6); m.material('Sombra', (.46, .44, .50), emis=(.030, .014, .040), rug=1.0); m.material('Caldo', (.34, .42, .22), emis=(.09, .16, .025), fuerza=1.0, rug=.3)
    E = lambda n, c, f=1.0: m.material(n, tuple(.05*x + .008 for x in c), emis=c, fuerza=f, rug=.7)
    E('FxRojo', (1.0, .060, .040), 1.1); E('FxNaranja', (1.0, .36, .05), 1.1); E('FxSol', (1.0, .76, .18), 1.1); E('FxAgua', (.20, .66, 1.0), 1.0); E('FxRosa', (1.0, .16, .46), 1.05); E('FxHueso', (.96, .90, .76), 1.0); E('FxTierra', (.42, .26, .14), .8)

# ------------------------------------------------------------------------------ colores que dependen del lugar
def raya(c, eje=1, paso=.105, f=0.0, corte=.52, sem=4):
    """Rayas de hiena rayada: tiemblan y se cortan solas. eje = a lo largo de qué va cambiando."""
    t = (c[eje] if np.isscalar(eje) else float(np.dot(c, eje)))/paso + f + .95*(ruido(c, 9, sem) - .5); w = .5 + .5*math.cos(TAU*t); return lim_((w - corte - .22*(ruido(c, 17, sem + 1) - .5))/.06)
def pelo(c, n, claro=0.0, osc=0.0, r=0.0, sem=0):
    """Ceniza verdosa: más clara abajo, más oscura en las puntas. r = cuánto de raya negra lleva ahí."""
    f = .5 + .5*float(n[1]); q = ruido(c*np.array([1.0, .5, 1.0]), 19, 3 + sem); b = mz(P4, P3, lim_(.35 + f*1.4)); b = mz(b, P2, lim_((f - .12)*1.5 + (q - .5)*.35)); b = mz(b, P1, lim_((f - .58)*1.5 + (q - .5)*.45)); b = mz(b, P4, lim_((.22 - q)*1.2)); b = mz(b, P0, claro); b = mz(b, K1, osc)
    return mz(b, mz(K2, K1, lim_(f*1.1)), .95*r)
def ambos(f):
    """loft pide el color como (u, k, centro, normal) y malla como (centro, normal, u, v): estos sirven para los dos."""
    return lambda a, b, c=0, d=0, **k: f(a, b, c, d, **k) if isinstance(a, np.ndarray) else f(c, d, a, b, **k)
@ambos
def fierro(c, n, u=0, v=0, mas=0.0):
    """Hierro mal forjado: martillazos claros y óxido que se come los bordes bajos."""
    f = .5 + .5*float(n[1]); q = ruido(c, 31, 8); o = ruido(c, 12, 15); b = mz(mz(S4, S3, lim_(f*1.6)), S2, lim_((f - .35)*1.3 + (q - .5)*1.1)); b = mz(b, S1, lim_((q - .70)*3.2)); return mz(b, mz(mz(O3, O2, lim_(f*1.6)), O1, lim_((f - .45)*1.4 + (q - .5)*.8)), lim_((o - .53 + mas)*4.0)*.90)
@ambos
def cuero(c, n, u=0, v=0): f = .5 + .5*float(n[1]); q = ruido(c, 22, 5); b = mz(mz(L3, L2, lim_(f*2)), L1, lim_((f - .4)*1.5 + (q - .5)*.7)); return mz(b, L0, lim_((q - .72)*3))
@ambos
def trapo(c, n, u=0, v=0): f = .5 + .5*float(n[1]); q = ruido(c, 16, 9); b = mz(mz(R3, R2, lim_(f*2)), R1, lim_((f - .3)*1.4 + (q - .5)*.6)); return mz(mz(b, R0, lim_((q - .70)*2.6)), R3, lim_((.24 - q)*4))
@ambos
def saco(c, n, u=0, v=0): f = .5 + .5*float(n[1]); q = ruido(c, 20, 2); b = mz(mz(T3, T2, lim_(f*2)), T1, lim_((f - .35)*1.5 + (q - .5)*.5)); return mz(mz(b, T0, lim_((q - .70)*2)), T3, lim_((.26 - q)*3))
@ambos
def osamenta(c, n, u=0, v=0): f = .5 + .5*float(n[1]); q = ruido(c, 18, 7); b = mz(mz(H3, H2, lim_(f*2)), H1, lim_((f - .25)*1.7)); return mz(mz(b, H0, lim_((f - .6)*1.6 + (q - .5)*.6)), H3, lim_((.22 - q)*4))

def remache(m, p, n, r=.0085, col=S1): m.gema(p, n, r, r*.75, col, 'Hierro', n=6, h2=.003)
def emblema(m, f, k=1.0, w=.0085, col=W1, mat='Pintura', n=5):
    """El dibujo de la horda: una olla con orejas y colmillos. f(x, y) da el lugar; mide 1 de alto por k."""
    T = lambda P, r=1.0: m.tubo([f(x*k, y*k) for x, y in P], [w*r]*len(P), col, mat, n=n, jit=0, aplana=.55)
    T([(-.40, .12), (.40, .12)], 1.25); T([(-.34, .10), (-.38, -.12), (-.27, -.36), (0, -.44), (.27, -.36), (.38, -.12), (.34, .10)], 1.1); [T([(s*.34, .16), (s*.44, .48), (s*.14, .18)]) for s in (1, -1)]; T([(-.27, -.12), (-.20, -.27), (-.10, -.12), (0, -.27), (.10, -.12), (.20, -.27), (.27, -.12)], .9); [m.gema(f(s*.16*k, .005*k), uni(np.cross(f(.1, 0) - f(0, 0), f(0, .1) - f(0, 0))), w*1.7, w*.6, col, mat, n=7) for s in (1, -1)]

# ------------------------------------------------------------------------------ cabeza: ancha, adelantada y con la quijada salida
CUE = V(0, 1.225, .150); HC = V(0, 1.345, .300); TOE = 9.0; RO = .0640; EC = {'D': V(.097, 1.428, .384), 'I': V(-.097, 1.428, .384)}
CAB = Masa(elip((0, 1.388, .250), (.194, .150, .180)), (elip((.128, 1.285, .270), (.100, .100, .120)), .06), (elip((-.128, 1.285, .270), (.100, .100, .120)), .06), (cono((0, 1.308, .360), (0, 1.268, .520), .114, .100), .06), (cono((0, 1.222, .320), (0, 1.186, .505), .114, .102), .05), (elip((.084, 1.478, .345), (.082, .040, .056)), .04), (elip((-.084, 1.478, .345), (.082, .040, .056)), .04))
def cara_(az, el, sube_=0.0): return CAB.desde(HC, az, el, sube_)
AB_ = 72.0
def boca_y(a): u = min(abs(a), AB_)/AB_; return 1.226 + .034*u**2.2          # casi recta: tiene cara de pocos amigos
def boca_p(a, sube_=0.0, dy=0.0): return CAB.rayo(V(0, boca_y(a) + dy, HC[2]), rumbo(a, 0), .9, sube_)
def boca_el(a, dy=0.0): d = boca_p(a, 0, dy) - HC; return math.degrees(math.atan2(d[1], math.hypot(d[0], d[2])))
AZ_ = simetrico([0, 3, 6, 9, 12, 15, 18, 21.5, 25, 29, 34, 40, 47, 55, 63, 71, 78, 86, 95, 106, 120, 135, 150, 165]) + [180]

def color_cara(c, n, u=0, v=0):
    q = c - HC; ax = abs(q[0]); lado = lim_((ax - .10)/.05); b = pelo(c, n, r=raya(c, V(.25*np.sign(c[0]), .35, 1.0), .085, .2, .50)*lado*lim_((.16 - q[2])/.04)*.95)
    k = lim_((q[2] - .150)/.06)*lim_((.110 - ax)/.03)*lim_((.055 - q[1])/.03); b = mz(b, mz(K2, K0, lim_(.15 + .75*float(n[1]))), .95*k)          # el hocico negro
    for l in 'DI': d = np.linalg.norm((c - EC[l])[:2]*np.array([1.0, .95])); b = mz(b, K1, .90*lim_((.092 - d)/.014)*(q[2] > 0))
    if q[1] < -.02 and ax > .09: b = mz(b, P0, .42*lim_((ax - .09)/.05)*lim_((-.02 - q[1])/.05)*(1 - k))
    return b

def cabeza(m):
    m.pieza('Cuello', (0, 1.130, .020), 'Pecho'); G = np.array([[V(0, y, z) + V(math.sin(a)*w, math.cos(a)*w*-.42, math.cos(a)*w*.80) for a in (TAU*j/20 for j in range(20))] for y, z, w in ((1.085, -.060, .190), (1.145, -.020, .196), (1.205, .035, .192), (1.262, .095, .182), (1.310, .160, .166))]); malla(m, G, lambda c, n, u, v: pelo(c, n, .35*lim_((c[2] - .12)/.05), r=.9*raya(c, V(0, .5, .8), .085)*lim_((abs(c[0]) - .06)/.04)), 'Pelo', cv=True, ref=(0, 1.19, .03))
    m.pieza('Cabeza', tuple(CUE), 'Cuello'); az = AZ_; bo = {a: boca_el(a) for a in az if abs(a) <= AB_}
    lo = lambda a: bo[a] if abs(a) <= AB_ else bo[71] - (bo[71] + 74)*suave((abs(a) - 71)/24); fr = (0, .035, .08, .14, .21, .29, .38, .48, .59, .71, .84, 1.0)
    P = np.array([[cara_(a, lo(a) + (88 - lo(a))*f) for a in az] for f in fr]); malla(m, P, color_cara, cv=True, ref=HC, jit=.035)
    as_ = np.linspace(-71, 71, 33); bp = np.array([boca_p(a, -.003) for a in as_]); ce = V(0, 1.262, .220); malla(m, np.array([bp*(1 - f) + (ce + V(0, .020*math.sin(math.pi*f), 0))*f for f in (0, .10, .40, .97)]), lambda c, n, u, v: mz(B2, BOCA, min(1, u*2.2)), ref=lambda c: -Y, jit=.03)
    m.tubo([boca_p(a, .0010) for a in np.linspace(-71, 71, 37)], [.002] + [.0070]*35 + [.002], K2, 'Pelo', n=5, jit=.02); dientes(m, 1); nariz(m); mandibula(m); ojos(m); orejas(m); casco(m); pelambre(m); pintura(m)

def dientes(m, sg):
    """Arriba, dientes chicos y torcidos. Abajo, los dos colmillos que le suben por fuera del labio: uno con funda de fierro, el otro quebrado."""
    F = ((5, .020, .0100), (13, .017, .0095), (29, .026, .0105), (37, .020, .0110), (46, .024, .0125), (55, .018, .0120), (63, .012, .0095)) if sg > 0 else ((4, .015, .0095), (11, .018, .0090), (33, .020, .0110), (42, .022, .0125), (52, .018, .0120), (61, .012, .0095))
    for i, (a, L, w) in enumerate(F):
        for s in (1, -1):
            if (sg, i, s) in ((1, 1, -1), (-1, 1, 1)): continue          # le faltan dos
            a_ = s*a; p = boca_p(a_, -.0090, .008*sg); f = uni(rumbo(a_, 0)); m.mechon(p, uni(V(.12*math.sin(i*5 + s), -sg, 0) + f*.10), L, w, w*.62, H2, H0, arriba=f, perfil=((0, 1), (.45, .95), (.80, .60), (1, .12)), quilla=1, mat='Hueso', jit=.02)
    if sg < 0:
        for s in (1, -1):
            a = s*22; b = boca_p(a, .002, -.016); f = uni(rumbo(a, 0)); L = .108 if s > 0 else .078; P = [b - Y*.020 - f*.010, b + f*.008 + Y*L*.30, b + f*.013 + X*s*.004 + Y*L*.66, b + f*.006 + X*s*.012 + Y*L]; m.tubo(P, [.0190, .0185, .0130, .0012 if s > 0 else .0075], [H3, H1, H0, H0], 'Hueso', n=8, jit=.03); m.tubo([boca_p(a + x, .004, -.014) for x in (-7, 0, 7)], [.004, .0095, .004], B2, 'Pelo', n=5)
            if s > 0: aro(m, mz(P[1], P[2], .45), uni(P[2] - P[1]), .0158, .0042, O1, 'Oxido', n=11, n2=5); aro(m, mz(P[1], P[2], .72), uni(P[2] - P[1]), .0145, .0036, S1, 'Hierro', n=11, n2=5)

NA = V(0, 1.342, .612)
def nariz(m):
    """Nariz ancha y partida, con un aro de fierro y una llave que nadie sabe qué abre."""
    m.pieza('Nariz', NA - Z*.045, 'Cabeza'); q = lambda z, w, h, dy=0.0: ovalo(NA + V(0, dy, z), X, Y, w, h, h*.86, n=14, p=2.7); m.loft([q(-.040, .064, .042, .000), q(-.014, .070, .046, .003), q(.006, .062, .038, .005), q(.016, .040, .022, .007)], lambda u, k, c, n: mz(K2, K0, lim_(-.1 + .9*float(n[1]))), 'Cuero', jit=.03)
    for s in (1, -1): c = NA + V(s*.031, -.006, .010); f = lambda k, z: np.array([c + V(math.cos(a)*.0150*k, math.sin(a)*.0115*k, z) for a in (TAU*(j + .5)/10 for j in range(10))]); m.loft([f(1.15, -.004), f(1.0, .0035), f(.2, .0040)], NEGRO, 'Tinta', (False, True), jit=0)
    m.tubo([NA + V(0, .036, .000), NA + V(0, .008, .015), NA + V(0, -.024, .012)], [.0016, .0034, .0026], NEGRO, 'Tinta', n=4, jit=0); m.gema(NA + V(-.024, .026, .009), uni(V(-.2, .8, .6)), .0100, .003, BLANCO, 'Brillo', n=6, aplana=.6)
    m.pieza('Argolla', NA + V(0, -.024, .012), 'Nariz'); c = NA + V(0, -.050, .018); aro(m, c, uni(V(0, .25, 1)), .0275, .0052, S1, 'Hierro', n=15, n2=5); k = c + V(0, -.026, .006); aro(m, k - Y*.012, Z, .0100, .0032, O1, 'Oxido', n=9, n2=4); m.tubo([k - Y*.022, k - Y*.056], [.0036]*2, O1, 'Oxido', n=5); m.caja(k + V(.007, -.050, 0), X, Y, Z, (.007, .0050, .0026), O1, 'Oxido', b=.2); m.caja(k + V(.006, -.038, 0), X, Y, Z, (.005, .0032, .0026), O1, 'Oxido', b=.2); m.en('Cabeza')
    for s in (1, -1):
        for z, y, L in ((.505, 1.292, .085), (.480, 1.270, .100), (.448, 1.288, .085)): q = CAB.rayo(V(0, y, z), X*s, .4); m.tubo([q, q + V(s*L*.6, .004, .006), q + V(s*L, -.012, -.004)], [.0022, .0016, .0004], K2, 'Pelo', n=4, jit=0)

def mandibula(m):
    m.pieza('Mandibula', (0, 1.290, .170), 'Cabeza'); az = simetrico([0, 3, 6, 9, 12, 15, 18.5, 23, 29, 36, 44, 53, 62, 70]); fr = (0, .07, .18, .36, .62, 1.0); bo = {a: boca_el(a, -.0035) for a in az}
    malla(m, np.array([[cara_(a, bo[a] + (-79 - bo[a])*f, -.002) for a in az] for f in fr]), lambda c, n, u, v: mz(mz(K1, K0, .6), pelo(c, n, .30, r=.8*raya(c, V(0, .4, 1), .075, .3)*lim_((abs(c[0]) - .10)/.03)), lim_((abs(c[0]) - .066)/.04 + lim_((.38 - c[2])/.05))), 'Pelo', ref=HC, jit=.035)
    m.tubo([boca_p(a, .001, -.005) for a in np.linspace(-70, 70, 35)], [.002] + [.0070]*33 + [.002], K2, 'Pelo', n=5, jit=.02)
    bp = np.array([boca_p(a, -.004, -.004) for a in np.linspace(-70, 70, 29)]); ce = V(0, 1.236, .220); malla(m, np.array([bp*(1 - f) + (ce - V(0, .032*math.sin(math.pi*f), 0))*f for f in (0, .10, .42, .97)]), lambda c, n, u, v: mz(B2, BOCA, min(1, u*2.0)), ref=lambda c: Y, jit=.03); dientes(m, -1)
    m.pieza('Lengua', (0, 1.226, .270), 'Mandibula'); q = lambda z, a, h, y: ovalo((0, y, z), X, Y, a, h, h*.7, n=10, fase=.5, p=2.4); m.loft([q(.250, .044, .013, 1.220), q(.340, .056, .016, 1.216), q(.430, .056, .016, 1.211), q(.505, .046, .013, 1.207), q(.540, .024, .008, 1.205)], lambda u, k, c, n: LEN if n[1] > .3 else LEN2, 'Cuero'); m.tubo([V(0, 1.232, .30), V(0, 1.229, .42), V(0, 1.219, .50)], [.0035]*3, LEN2, 'Cuero', n=4)
    m.en('Mandibula')
    for k, (a, e, L) in enumerate(((26, -40, .066), (-26, -40, .066), (44, -36, .080), (-44, -36, .080), (60, -34, .090), (-60, -34, .090), (18, -58, .080), (-18, -58, .080), (42, -58, .086), (-42, -58, .086))): m.mechon(cara_(a, e, -.008), uni(V(math.sin(math.radians(a))*.7, -1, .10)), L, .034, .015, P2 if k % 2 else P3, P1, arriba=Z, dobla=(0, 0, -.25), mat='Pelo')
    b = cara_(0, -50, -.012); m.pieza('Barba', b, 'Mandibula'); [m.mechon(b + V(x, .004, z), uni(V(-x*3, -1, .22)), L, .021, .014, M2, M1 if k % 2 else M2, arriba=Z, mat='Pelo') for k, (x, z, L) in enumerate(((-.030, .0, .10), (.030, .0, .10), (0, .012, .15), (-.014, -.014, .13), (.014, -.014, .13)))]; aro(m, b + V(0, -.080, .020), uni(V(0, 1, -.2)), .0200, .0085, H1, 'Hueso', n=9, n2=5); [m.mechon(b + V(x, -.084, .022), uni(V(x*6, -1, .15)), .060, .014, .009, M1, M0, arriba=Z, mat='Pelo') for x in (-.009, .009)]          # la barba, con un anillo de hueso
    for s, l in ((1, 'D'), (-1, 'I')):
        p = boca_p(s*70, .002); m.pieza('Comisura' + l, p, 'Cabeza'); n = CAB.normal(p); d = uni(V(s*.10, .40, -1) - n*np.dot(V(s*.10, .40, -1), n)); m.tubo([p - d*.022, p + d*.010, p + d*.028 + Y*.004, p + d*.042 + Y*.012], [.0055, .0080, .0062, .0008], K2, 'Pelo', n=5, jit=.02)
        c = V(s*.166, 1.312, .305); m.pieza('Cachete' + l, c, 'Cabeza'); bola(m, c, (.056, .054, .068), lambda u, k, q, n: color_cara(q, n), 'Pelo', n=11)

def ojos(m):
    """Ojos de brasa bajo una visera de hueso. El izquierdo tiene una cicatriz que ella misma se cosió."""
    m.ojo = {}
    def capa(c, r, f0, f1, nf, l0=-84, l1=84, nl=13): return np.array([[c + r*V(math.sin(b), math.cos(b)*math.sin(a), math.cos(b)*math.cos(a)) for b in np.radians(np.linspace(l0, l1, nl))] for a in np.radians(np.linspace(f0, f1, nf))])
    def anillos(c, r, an, n=22): return np.array([[c + r*V(math.sin(math.radians(a))*math.cos(g), math.sin(math.radians(a))*math.sin(g), math.cos(math.radians(a))) for g in (TAU*(k + .5)/n for k in range(n))] for a in an])
    for l, s in (('D', 1), ('I', -1)):
        c = EC[l]; m.ojo[l] = dict(c=c, s=s); I0, I1, I2, I3 = IR; m.pieza('Ojo' + l, c, 'Cabeza'); m.pieza('Globo' + l, c, 'Ojo' + l); P = anillos(c, RO, (.4, 9, 17, 24, 30, 34.5, 54, 74, 100, 140, 179)); cols = (I0, I0, I1, I2, I3)
        for i in range(10): malla(m, P[i:i + 2], (lambda q, i=i: (lambda p, n, u, v: mz(mz(q, I0, .55*lim_((c[1] - p[1])/.03)), I3, .35*(int(v*22) % 3 == 0)*(i in (2, 3))) if q is not I3 else I3))(cols[i]) if i < 5 else (ESCL if i < 7 else ESCL2), 'Iris' if i < 5 else 'Ojo', cv=True, ref=c, jit=.04 if i < 4 else .01)
        S = lambda x, y, h=0.0: c + (RO + h)*V(math.sin(math.radians(x)), math.sin(math.radians(y))*math.cos(math.radians(x)), math.cos(math.radians(x))*math.cos(math.radians(y)))
        m.pieza('Pupila' + l, c + Z*RO, 'Globo' + l); f = lambda k, h: np.array([S(11*k*math.cos(g), 14*k*math.sin(g), h) for g in (TAU*(j + .5)/16 for j in range(16))]); m.loft([f(1.0, -.001), f(1.0, .0030), f(.55, .0040), f(.05, .0043)], NEGRO, 'Tinta', (False, True), jit=0, jit_p=0)
        m.pieza('Destello' + l, c, 'Ojo' + l)
        for x, y, a in ((-14, 15, 7.4), (12, -13, 3.6)): f = lambda k, h: np.array([S(x + a*k*math.cos(t), y + a*k*math.sin(t), h) for t in (TAU*(j + .5)/9 for j in range(9))]); m.loft([f(1, .0050), f(1, .0072), f(.5, .0082)], BLANCO, 'Brillo', jit=0, jit_p=0)
        for nom, sg in (('Parpado', 1), ('Bajo', -1)):
            m.pieza(nom + l, c, 'Ojo' + l); r = RO + .0080; malla(m, capa(c, r, 0, sg*150, 9), lambda p, n, u, v, sg=sg: K2 if u < .14 else mz(P4, P2, lim_((u - .16)*2.6)), 'Pelo', ref=c); malla(m, capa(c, r - .004, 0, sg*40, 3), K2, 'Pelo', ref=c, dentro=True)
            bs = np.radians(np.linspace(-88, 88, 15)); m.tubo([c + (r + .0010)*V(math.sin(b), 0, math.cos(b)) for b in bs], [.003] + [.0085 if sg > 0 else .0060]*13 + [.003], K2, 'Tinta', n=5, jit=.02)
        # la ceja: un alero grueso de hueso y pelo que le hace sombra al ojo
        m.pieza('Ceja' + l, c, 'Ojo' + l); r = RO + .020; secs = []
        for u in np.linspace(0, 1, 7): b, e = math.radians((-52 + 128*u)*s), math.radians(46 + 11*math.sin(math.pi*min(1, u*1.25)) - 10*max(0, u - .6)); o = V(math.sin(b), math.cos(b)*math.sin(e), math.cos(b)*math.cos(e)); up = uni(V(0, math.cos(e), -math.sin(e))); w_ = .0290*(.62 + .38*math.sin(math.pi*min(1, .22 + u*.8)))*(1 - .55*max(0, u - .7)/.3); secs.append(np.array([c + o*(r - .014) + up*w_, c + o*(r + .012) + up*w_*.55, c + o*(r + .016) - up*w_*.45, c + o*(r + .002) - up*w_*.95, c + o*(r - .016) - up*w_*.7]))
        m.loft(secs, lambda u, k, q, n: mz(K1, P4, lim_(.1 + .8*float(n[1]))), 'Pelo', jit=.05)
        for k, u in enumerate((.05, .20, .36, .52, .68, .84, .98)):
            if s < 0 and k == 4: continue          # ahí pasa la cicatriz
            i = min(5, int(u*6)); a = mz(secs[i], secs[i + 1], u*6 - i); m.mechon(a[1] - uni(a[1] - c)*.004, uni(V(s*(-.35 + 1.4*u), .62 - .25*u, .55)), .036 + .012*(k % 2), .013, .008, K2, K0, arriba=uni(a[1] - c), mat='Pelo')
        fr = S(0, 0); sup = lambda x, y, h=.022: S(x, y, h)
        m.pieza('Risa' + l, fr, 'Ojo' + l, .002); m.tubo([sup(x, -10 + 26*math.cos(math.radians(x*2.05))) for x in np.linspace(-42, 42, 9)], [.003] + [.0100]*7 + [.003], K2, 'Tinta', n=5, jit=0)
        m.pieza('Equis' + l, fr, 'Ojo' + l, .002); [m.tubo([sup(-29*k, -29), sup(0, 0, .025), sup(29*k, 29)], [.007, .0100, .007], W1, 'Pintura', n=5, jit=0) for k in (1, -1)]
        m.pieza('Mareo' + l, fr, 'Ojo' + l, .002); m.loft([np.array([sup(40*math.cos(t), 40*math.sin(t), h) for t in (TAU*(j + .5)/18 for j in range(18))]) for h in (.010, .014)], ESCL, 'Ojo', (False, True), jit=0); m.tubo([sup((4 + k)*math.cos(k*.52), (4 + k)*math.sin(k*.52), .017) for k in range(33)], [.0050]*32 + [.002], O3, 'Pintura', n=4, jit=0)
        m.pieza('Corazon' + l, fr, 'Ojo' + l, .002); Hh = corazon_(); m.loft([np.array([sup(x*2.3*k, (y + 1.5)*2.3*k, h) for x, y in Hh]) for k, h in ((1, .006), (1, .017), (.72, .023), (.05, .025))], [R2, R0, W0], 'FxRojo', (False, True), jit=.02)
        m.pieza('Agua' + l, c, 'Ojo' + l, .002); m.tubo([c + (RO + .012)*V(math.sin(b), -.30 - .20*math.cos(b*1.1), math.cos(b)*.92) for b in np.radians(np.linspace(-46, 46, 9))], [.003, .010, .014, .016, .017, .016, .014, .010, .003], BLANCO, 'FxAgua', n=6, jit=0, aplana=.8)

def orejas(m):
    """Orejas largas que salen para los lados, por debajo de la olla: una con tres argollas, la otra mascada."""
    m.oreja = {}
    for s, l in ((1, 'D'), (-1, 'I')):
        b = V(s*.168, 1.452, .205); up = uni(V(s*.88, .46, -.20)); fr = uni(V(s*.10, -.18, 1)); fr = uni(fr - up*np.dot(fr, up)); la = np.cross(up, fr); m.pieza('Oreja' + l, b, 'Cabeza'); m.oreja[l] = dict(up=up, la=la, fr=fr); H_ = .275
        F = (-.12, 0, .14, .30, .46, .62, .77, .89, .97, 1.0); an = lambda f: float(np.interp(f, F, (.040, .054, .074, .083, .080, .066, .046, .026, .010, .002))); gs = np.radians(np.linspace(-96, 96, 15)); G = np.array([[b + up*(H_*f - .012) + la*math.sin(g)*an(f) - fr*(math.cos(g)*an(f)*.42 - .020*f*f) - Y*.030*f*f for g in gs] for f in F])
        if s < 0: k = G.shape[1]; q = slice(0, 4) if la[1] < 0 else slice(k - 4, k); G[4:6, q] = G[4:6, q]*.55 + G[4:6, 6:7]*.45; G[7, q] = G[7, q]*.6 + G[7, 6:7]*.4          # dos mordiscos
        N = normales(G, b + up*H_*.4 + fr*.03); N = N*np.sign((N*(G - (b + up*H_*.4))).sum(-1, keepdims=True) + 1e-9); pano(m, G, N, .0110, lambda c, n, u, v: pelo(c, n, r=.95*lim_((u - .62)/.15), osc=.2), 'Pelo', dorso=lambda c, n, u, v: mz(B1, mz(B2, K1, .4), lim_(u*.9 + abs(v - .5)*.7)), borde=K1)
        ab = -1 if la[1] > 0 else 1; [m.mechon(b + up*.016 + la*x + fr*.004, uni(up + fr*.30 - la*x*5), L, .019, .009, P2, P1, arriba=fr, mat='Pelo') for x, L in ((-.040, .10), (-.012, .13), (.016, .13), (.042, .10))]
        for f_, x, L in ((.10, -.5, .11), (.10, .5, .11), (.30, 0, .12), (.34, -.62, .10), (.34, .62, .10), (.56, 0, .10)): g = math.asin(x); q = b + up*(H_*f_ - .012) + la*math.sin(g)*an(f_) - fr*(math.cos(g)*an(f_)*.46 + .008) - Y*.030*f_*f_; m.mechon(q, uni(up - fr*.12 + la*x*.25), L, .036, .012, K1 if f_ in (.30, .56) else P3, P4 if f_ in (.30, .56) else P2, arriba=-fr, mat='Pelo')
        if s > 0:
            for f, r in ((.34, .0200), (.50, .0175), (.65, .0150)): p = b + up*(H_*f - .012) + la*ab*an(f)*1.02 - Y*.030*f*f; aro(m, p + la*ab*r*.6, uni(up + fr*.25), r, .0042, S1 if f != .50 else O1, 'Hierro' if f != .50 else 'Oxido', n=11, n2=5, arriba=la)
        else: p = b + up*H_*.28 + la*ab*an(.28); q = p + la*ab*.010; m.tubo([q + fr*.030, q - fr*.034], [.0062, .0075], H0, 'Hueso', n=6); [m.gema(q + fr*z, fr, .0105, .008, H1, 'Hueso', n=7) for z in (.032, -.036)]          # un huesito atravesado

def casco(m):
    """La olla: abollada, con el mango puesto, dos parches y una hoz rota de cimera."""
    c = V(0, 1.512, .232); m.pieza('Olla', c, 'Cabeza'); R = rx(math.radians(-15)); q = lambda p: c + R @ np.asarray(p, float); g = [TAU*j/26 for j in range(26)]
    ab = lambda a, y: 1 - .055*lim_(1 - abs(((a - .62 + math.pi) % TAU) - math.pi)/.42)*lim_(1 - abs(y - .075)/.06) - .04*lim_(1 - abs(((a - 4.4 + math.pi) % TAU) - math.pi)/.5)*lim_(1 - abs(y - .05)/.05)
    an = lambda r, y: np.array([q(V(math.sin(a)*r*ab(a, y), y, math.cos(a)*r*1.02*ab(a, y))) for a in g]); r0 = .186
    m.loft([an(r0*.985, -.012), an(r0*1.035, -.006), an(r0*1.040, .010), an(r0, .016), an(r0*1.01, .060), an(r0*.985, .098), an(r0*.90, .126), an(r0*.70, .144), an(r0*.30, .152)], lambda u, k, p, n: fierro(p, n, mas=.10 if u < .25 else -.02), 'Hierro', (False, True), jit=.05); m.loft([an(r0*.985, -.012), an(r0*.93, -.010), an(r0*.92, .04)], S4, 'Hierro', (False, False), jit=.03)
    for a in np.linspace(0, TAU, 15)[:-1]: n = uni(R @ V(math.sin(a), 0, math.cos(a))); remache(m, q(V(math.sin(a)*r0*1.04, .002, math.cos(a)*r0*1.06)), n, .0080, S0 if int(a*7) % 3 else O1)
    # el mango, a la izquierda; a la derecha solo quedan los remaches
    for y in (0,): h = lambda x, y_, z: q(V(-r0*1.0 - x, .070 + y_, z)); m.tubo([h(-.004, 0, .052), h(.034, .004, .050), h(.050, .006, .030), h(.050, .006, -.030), h(.034, .004, -.050), h(-.004, 0, -.052)], [.0100]*6, fierro, 'Hierro', n=7); [m.caja(h(.001, 0, z), Z, Y, X, (.017, .022, .005), S2, 'Hierro', b=.3) for z in (.052, -.052)]; [remache(m, h(.007, y_, z), -X, .006, O1) for z in (.052, -.052) for y_ in (.012, -.012)]
    [remache(m, q(V(r0*1.01, .070 + dy, z)), X, .0075, O2) for z in (.046, -.046) for dy in (.012, -.012)]
    for a, y, w, h_ in ((38, .070, .034, .026), (-52, .055, .026, .030)):          # parches clavados
        A = math.radians(a); n = uni(R @ V(math.sin(A), .12, math.cos(A))); p = q(V(math.sin(A)*r0*1.0, y, math.cos(A)*r0*1.02)); t = uni(np.cross(Y, n)); u_ = np.cross(n, t); m.caja(p + n*.002, t, u_, n, (w, h_, .0045), O1 if a > 0 else S1, 'Oxido' if a > 0 else 'Hierro', b=.25); [remache(m, p + t*x*w*.72 + u_*z*h_*.68 + n*.006, n, .0050, S3) for x in (1, -1) for z in (1, -1)]
    [m.tubo([q(V(math.sin(a)*r0*k, y, math.cos(a)*r0*k*1.02)) for a, y, k in P_], [.0008, .0026, .0008], S0, 'Hierro', n=4) for P_ in (((.05, .040, 1.015), (.16, .070, 1.02), (.30, .092, 1.005)), ((-.25, .045, 1.012), (-.14, .060, 1.018), (-.02, .062, 1.018)))]          # rayones
    # la hoz: sale de adelante y se curva hacia atrás
    m.caja(q(V(0, .146, .030)), X, R @ Y, R @ Z, (.030, .010, .066), S3, 'Hierro', b=.3); [remache(m, q(V(x, .157, z)), R @ Y, .0085, O1) for x in (.017, -.017) for z in (.075, -.015)]; ce_ = V(0, .118, -.075); S_ = []
    for i, u in enumerate(np.linspace(0, 1, 17)):
        a = math.radians(14 + 158*u); rr = .150 + .034*math.sin(math.pi*u*.9); w = .040*(1 - u**2.6) + .0025; w *= .62 if i == 6 else .80 if i == 11 else 1; d = R @ V(0, math.sin(a), math.cos(a)); p = q(ce_ + V(0, math.sin(a), math.cos(a))*rr); S_.append(np.array([p + d*w, p + X*.0088 - d*w*.1, p + X*.0072 - d*w, p - X*.0072 - d*w, p - X*.0088 - d*w*.1]))
    m.loft(S_, lambda u, k, p, n: mz(S0, O1, .35*(ruido(p, 30, 2) > .62)) if k in (0, 4) else fierro(p, n, mas=.10), 'Hierro', jit=.05); m.tubo([S_[0][0]*.5 + S_[0][2]*.5 - (R @ Z)*.0, S_[1].mean(0)], [.016, .013], L2, 'Cuero', n=7)

def pelambre(m):
    """Patillas pesadas y la crin: larga, sucia y volcada hacia atrás, de la nuca a la joroba. Se le eriza sola cuando se enoja."""
    for s, l in ((1, 'D'), (-1, 'I')):
        m.pieza('Patilla' + l, V(s*.185, 1.330, .235), 'Cabeza')
        for k, (a, e, L, w, ox, oy) in enumerate(((92, 2, .10, .040, 1.0, -.55), (80, -14, .12, .042, .9, -.85), (102, -14, .13, .042, .9, -.95), (120, -4, .12, .040, .8, -.8), (90, -32, .13, .042, .6, -1.1), (112, -30, .14, .042, .5, -1.2), (132, -20, .13, .040, .4, -1.1))): q = cara_(s*a, e, -.014); m.mechon(q, uni(V(s*ox, oy, -.10)), L, w, .020, P3 if k % 3 == 0 else P4, P1 if k % 3 == 0 else (P2 if k % 2 else K0), arriba=CAB.normal(q), dobla=(-s*.16, -.24, 0), mat='Pelo', jit=.06)
    r = np.random.default_rng(6)
    def peina(nom, padre, piv, filas):
        m.pieza(nom, piv, padre)
        for i, (y, z, w, n_, L, dy, dz) in enumerate(filas):
            for j, x in enumerate(np.linspace(-w, w, n_)): f = abs(x)/max(w, 1e-6); m.mechon(V(x, y - f*f*.050, z - f*.010), uni(V(x*3.2 + r.uniform(-.12, .12), dy - f*.35 + r.uniform(-.10, .10), dz)), L*(1 - .30*f)*r.uniform(.86, 1.12), .030, .016, M3 if (i + j) % 2 else M2, M0 if (i + j) % 3 == 0 else M1, arriba=Y, dobla=(0, -.45, -.10), mat='Pelo', jit=.06)
    peina('Crin0', 'Cabeza', V(0, 1.440, .090), ((1.500, .110, .120, 7, .17, .30, -1), (1.440, .085, .140, 8, .19, .02, -1), (1.375, .075, .140, 7, .18, -.35, -1)))
    peina('Crin1', 'Pecho', V(0, 1.310, .000), ((1.352, .040, .090, 6, .19, 1.0, -.75), (1.362, -.010, .120, 7, .21, .95, -1), (1.358, -.060, .135, 8, .21, .70, -1)))
    peina('Crin2', 'Pecho', V(0, 1.310, -.130), ((1.340, -.115, .140, 8, .19, .55, -1), (1.300, -.170, .130, 7, .17, .20, -1)))

def pintura(m):
    """Tres dedazos rojos en cada mejilla y uno que le cruza el hocico."""
    def dedo(P, w, sem): r = np.random.default_rng(sem); Q = [cara_(a, e, .0030) for a, e in P]; m.tubo(Q, [w*.35] + [w*r.uniform(.85, 1.12) for _ in Q[1:-1]] + [w*.30], W1, 'Pintura', n=6, jit=.04, aplana=.40, arriba=uni(Q[len(Q)//2] - HC))
    m.en('Cabeza')
    for s in (1, -1): [dedo([(s*(33 + 9*u + 3*i), 1 - 6.2*i - 13*u*u) for u in np.linspace(0, 1, 6)] if s > 0 else [(s*(36 + 34*u), 2 - 7*i - 5*u) for u in np.linspace(0, 1, 7)], .0125 - .0015*i, i + 5*s + 9) for i in range(3)]
    dedo([(x, 17 + 2.5*math.cos(x*.12)) for x in np.linspace(-22, 22, 9)], .0120, 3)
    a = cara_(-27, 34, .004); b = cara_(-37, 2, .004); Q = [cara_(-27 - 10*u, 44 - 45*u, .0030) for u in np.linspace(0, 1, 7)]          # la cicatriz del ojo izquierdo, cosida
    [m.tubo([Q[i], Q[i + 1]], [.0052, .0052], B0, 'Cuero', n=5) for i in (0, 5)]

# ------------------------------------------------------------------------------ tronco: joroba, hombros de puerta y panza
TOR = Masa(elip((0, .665, -.045), (.172, .115, .140)), (elip((0, .805, .020), (.196, .152, .176)), .08), (elip((0, 1.020, -.010), (.285, .205, .225)), .10), (elip((.262, 1.150, -.020), (.136, .122, .136)), .07), (elip((-.262, 1.150, -.020), (.136, .122, .136)), .07), (elip((0, 1.235, -.140), (.235, .165, .195)), .09), (elip((.112, 1.055, .140), (.125, .092, .080)), .05), (elip((-.112, 1.055, .140), (.125, .092, .080)), .05))
def tor(y, az, sube_=0.0): return TOR.rayo(V(0, y, 0), rumbo(az, 0), .7, sube_)
def tope(az, el, sube_=0.0): return TOR.desde(V(0, 1.060, -.02), az, el, sube_, .8)
VUELTA = [360*k/32 for k in range(32)]
def placa_(c, n): n = uni(n); t = uni(np.cross(Y, n)); u = np.cross(n, t); return lambda x, y, h=0.0: np.asarray(c, float) + t*x + u*y + n*h

def tronco(m):
    m.pieza('Cadera', (0, .665, -.045), 'Hiena'); P = np.array([[V(0, .545, -.045)]*32] + [[tor(y, a, .004) for a in VUELTA] for y in (.562, .590, .630, .675, .720)]); P[1] = V(0, .562, -.045) + (P[1] - V(0, .562, -.045))*.80; malla(m, P, lambda c, n, u, v: pelo(c, n, r=.9*raya(c, 1, .085)), 'Pelo', cv=True, ref=(0, .64, -.045)); faldas(m); cinturon(m); cola(m)
    m.pieza('Cintura', (0, .780, -.010), 'Cadera'); malla(m, np.array([[tor(y, a, .001) for a in VUELTA] for y in (.710, .736, .762, .788, .814, .840, .866, .890, .912)]), lambda c, n, u, v: pelo(c, n, .80*lim_((.150 - abs(c[0]))/.05)*(c[2] > 0), r=.95*raya(c, 1, .085)*lim_((abs(c[0]) - .105)/.04 + (c[2] < 0))), 'Pelo', cv=True, ref=(0, .81, 0))
    m.pieza('Pecho', (0, .905, .000), 'Cintura'); m.pieza('Torax', (0, 1.040, .010), 'Pecho')
    P = np.array([[tor(y, a, 0) for a in VUELTA] for y in (.862, .884, .908, .934, .960, .988, 1.016, 1.045)] + [[tope(a, q, 0) for a in VUELTA] for q in (4, 11, 18, 25, 32, 39, 46, 53, 61, 70, 86)]); malla(m, P, lambda c, n, u, v: pelo(c, n, .62*lim_((.135 - abs(c[0]))/.05)*(c[2] > .05)*lim_((1.12 - c[1])/.05), r=.95*raya(c, V(.55*np.sign(c[0]), .85, 0), .105, .1)*lim_((abs(c[0]) - .120)/.04 + (c[2] < 0))), 'Pelo', cv=True, ref=(0, 1.05, 0)); m.en('Torax')
    r = np.random.default_rng(9); F = [(y, a) for i, y in enumerate((1.13, 1.075, 1.02, .965, .915)) for a in (np.arange(-92, 93, 20.5) + 180 + (10 if i % 2 else 0))]          # la espalda, peinada en capas: las rayas van en el pelo
    for y, a in F: p = tor(y, a, -.007); f = rumbo(a, 0); k = raya(p, V(.55*np.sign(p[0]), .85, 0), .105, .1); m.mechon(p, uni(f*.34 - Y + V(np.sign(p[0])*.10, 0, 0)), .125*r.uniform(.9, 1.2), .044, .016, pelo(p, f, osc=.15, r=k), pelo(p - Y*.05, f, .06, osc=.1, r=k), arriba=f, mat='Pelo', jit=.05)
    r = np.random.default_rng(3)          # pelo del pecho y de la panza
    for y, a, L in [(1.10, x, .11) for x in (-34, -18, 0, 18, 34)] + [(1.045, x, .10) for x in (24, 38, 52)] + [(.985, x, .09) for x in (32, 48)]: p = tor(y, a, -.006); m.mechon(p, uni(rumbo(a, 0)*.42 - Y), L*r.uniform(.9, 1.15), .036, .014, P2, P0 if r.random() < .6 else P1, arriba=rumbo(a, 0), mat='Pelo')
    peto(m); arnes(m); collar(m); hombreras(m)

def peto(m):
    """Tres latas curvas remachadas, puestas en el lado del corazón: no le alcanzó para las dos."""
    m.en('Torax')
    for i, (y0, y1, a0, a1, h) in enumerate(((.880, .985, -96, 16, .020), (.955, 1.068, -100, 20, .030), (1.040, 1.150, -98, 12, .040))):
        az = np.linspace(a0, a1, 15); fs = (0, .10, .5, .90, 1.0); G = np.array([[tor(y0 + (y1 - y0)*f + (.007*math.sin(a*.19 + i*2) + .004*math.sin(a*.41))*(1 if f < .5 else -.4), a, h + .010*math.sin(math.pi*f) + (.004 if f in (0, 1.0) else 0)) for a in az] for f in fs]); pano(m, G, normales(G, (0, y0, 0)), .0075, lambda c, n, u, v, i=i: fierro(c, n, mas=(.02, -.04, .10)[i] + .22*(u > .8 or u < .2 or v < .06 or v > .94)), 'Hierro', dorso=S4, borde=O2, jit=.05)
        for a in (a0 + 6, a0 + 34, (a0 + a1)/2 + 8, a1 - 7): p = tor(y0 + (y1 - y0)*.80, a, h + .020); remache(m, p, rumbo(a, 0), .0100, S0 if (i + int(a)) % 2 else O1)
    q = tor(1.012, -38, .052); E = placa_(q, rumbo(-38, 4)); emblema(m, lambda x, y: E(x, y), .105, .0060)          # el emblema, pintado con el dedo
    for k, (a, y, g) in enumerate(((-14, 1.02, .5), (-70, .93, -.4), (-8, .93, .9))): E = placa_(tor(y, a, .040 if y > 1 else .034), rumbo(a, 0)); m.tubo([E(-math.cos(g)*.030, -math.sin(g)*.030), E(0, 0, .002), E(math.cos(g)*.030, math.sin(g)*.030)], [.0008, .0030, .0008], S0, 'Hierro', n=4)          # tajos que ya le pegaron
    # lo que le falta de peto son puntos: una cicatriz grande cosida con cordel
    Q = [tor(.985 - .115*u, 22 + 26*u, .003) for u in np.linspace(0, 1, 9)]; m.tubo(Q, [.003] + [.0068]*7 + [.003], B0, 'Cuero', n=5, aplana=.6, arriba=Z); costura(m, [(mz(Q[k], Q[k + 1], .5), rumbo(24 + 3*k, 0), np.cross(rumbo(24 + 3*k, 0), Q[k + 1] - Q[k])) for k in range(0, 8)], .0170, .0030, T3, 'Tela')

def arnes(m):
    """Correas de cuero que sujetan el tambor de la espalda."""
    m.en('Torax')
    def correa(P, w=.026, h=.014, hebilla=None):
        Q = [TOR.rayo(V(0, y, -.01), rumbo(a, 0), .7, h) if y < 1.14 else tope(a, (y - 1.14)*400, h) for a, y in P]; N = [uni(TOR.normal(q)) for q in Q]; banda(m, Q, N, w, .0060, cuero, 'Cuero', jit=.05)
        for i in range(1, len(Q) - 1): d = uni(Q[i + 1] - Q[i - 1]); t = np.cross(N[i], d); [m.caja(Q[i] + t*s*w*.72 + N[i]*.0065, d, t, N[i], (.0075, .0016, .0012), T2, 'Tela', b=.3) for s in (1, -1)]
        if hebilla is not None: q, n, d = Q[hebilla], N[hebilla], uni(Q[hebilla + 1] - Q[hebilla - 1]); t = np.cross(n, d); [m.tubo([q + n*.011 + d*x*.024 + t*y*.036 for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1), (-1, -1))], [.0052]*5, S1, 'Hierro', n=5, arriba=n, tapas=(False, False))]; m.tubo([q + n*.014 - d*.024, q + n*.015 + d*.028], [.0042, .0036], O1, 'Oxido', n=5)
    correa([(150, 1.10), (120, 1.16), (92, 1.20), (62, 1.18), (44, 1.13), (30, 1.07), (18, 1.00)], .030, .012); correa([(18, 1.00), (6, .945), (-8, .895), (-26, .868)], .030, .046, 1); correa([(-150, 1.10), (-120, 1.17), (-92, 1.21), (-64, 1.19), (-46, 1.15)], .030, .012)
    correa([(34, .905), (62, .915), (90, .930), (120, .955), (150, .985)], .024, .010)

def collar(m):
    """Un collar de cosas encontradas: colmillos propios, un dedal, un botón, una cuchara."""
    m.pieza('Collar', V(0, 1.150, .190), 'Torax'); pt = lambda a: tor(1.128 - .092*math.cos(math.radians(a*1.25))**2, a, .052 if a < 10 else .024); A_ = np.linspace(-62, 62, 19); m.tubo([pt(a) for a in A_], [.0062]*19, T3, 'Tela', n=5)
    for i, a in enumerate(np.linspace(-54, 54, 11)):
        p = pt(a) + rumbo(a, 0)*.006; f = rumbo(a, 0); aro(m, p, uni(pt(a + 2) - pt(a - 2)), .0090, .0030, T2, 'Tela', n=8, n2=4)
        if i in (0, 1, 3, 4, 6, 8, 10): L = .062 if i in (4, 6) else .046; m.mechon(p - Y*.006, uni(-Y + f*.20), L, .0125, .0110, H2, H0, arriba=f, quilla=1, dobla=f*-.18, mat='Hueso', perfil=((0, .85), (.25, 1), (.7, .62), (1, .06)))
        elif i == 5: q = p - Y*.032 + f*.006; m.loft([ovalo(q + V(0, y, 0), X, Z, r, r, n=10) for y, r in ((-.024, .0195), (.004, .0165), (.020, .0135), (.026, .006))], lambda u, k, c, n: S1 if (k + int(u*8)) % 2 else S2, 'Hierro')          # el dedal
        elif i == 2: q = p - Y*.026 + f*.006; disco(m, q, f, .0210, .0045, R1, 'Pintura', n=12, col_canto=R2); [m.gema(q + V(x, y, 0) + f*.0046, f, .0032, .001, NEGRO, 'Tinta', n=5) for x in (-.006, .006) for y in (-.006, .006)]          # un botón
        elif i == 7: q = p - Y*.012 + f*.006; m.tubo([q, q - Y*.052], [.0040, .0036], S1, 'Hierro', n=5); m.gema(q - Y*.070, f, .0170, .0050, S0, 'Hierro', n=10, aplana=1.35)          # una cuchara
        else: q = p - Y*.022 + f*.006; bola(m, q, .0165, O1, 'Oxido', n=8); m.gema(q - Y*.012, -Y, .006, .005, S3, 'Hierro', n=6)          # un cascabel mudo

def pincho_(m, p, d, L, r, aro_=True):
    """Un cuerno de hueso amarrado con un aro de fierro."""
    d = uni(d); cu = uni(Y - d*d[1]) if abs(d[1]) < .95 else Z; P = [p + d*L*u + cu*L*.22*u*u for u in (-.10, .12, .38, .66, .88, 1.0)]; m.tubo(P, [r*k for k in (1.0, 1.0, .82, .56, .28, .04)], [H3, H2, H1, H0, H0], 'Hueso', n=8, jit=.05); aro_ and aro(m, mz(P[1], P[2], .1), uni(P[2] - P[1]), r*1.04, r*.24, O2, 'Oxido', n=11, n2=5)

def hombreras(m):
    # la derecha: tres latas montadas una sobre otra, con cuernos
    m.pieza('HombreraD', V(.315, 1.190, -.010), 'Pecho')
    for i, (g0, g1, w, h) in enumerate(((22, 66, .156, .176), (-6, 40, .174, .194), (-38, 10, .160, .208))):
        c = V(.252, 1.108, -.012); G = np.array([[c + V(math.sin(b)*h*(1 + .02*math.sin(z*40)), math.cos(b)*h*.98, 0) + Z*z*(1 - .18*abs(math.sin(b))) for z in np.linspace(-w, w, 9)] for b in np.radians(np.linspace(g0, g1 + 14, 6))]); G[-1] += np.array([[0, .008*math.sin(j*2.1 + i), 0] for j in range(9)]); pano(m, G, normales(G, c), .0085, lambda c_, n, u, v, i=i: fierro(c_, n, mas=.03 + .20*(u > .82 or v < .1 or v > .9) - .05*(i == 1)), 'Hierro', dorso=S4, borde=O2, jit=.05)
        for z in (-.80, -.27, .27, .80): b = math.radians(g1 + 4); remache(m, c + V(math.sin(b)*(h + .010), math.cos(b)*(h + .010), 0) + Z*z*w*.98*(1 - .18*abs(math.sin(b))), V(math.sin(b), math.cos(b), 0), .0105, S0 if z > 0 else O1)
    for z, g, L in ((-.085, 30, .150), (.010, 24, .200), (.100, 30, .150)): b = math.radians(g); d = V(math.sin(b), math.cos(b), 0); pincho_(m, V(.252, 1.108, -.012) + d*.194 + Z*z, uni(V(.95, .62, z*2.4)), L, .029)
    # la izquierda: el cráneo del dragón. Según Tizón, su abuelo
    m.pieza('HombreraI', V(-.300, 1.200, .000), 'Pecho'); craneo(m, V(-.338, 1.276, .020), uni(V(-.55, -.14, .82)), 1.02)
    G = np.array([[V(-.250, 1.106, -.010) + V(-math.sin(b)*.166, math.cos(b)*.168, z*(1 - .2*math.sin(b))) for z in np.linspace(-.150, .150, 9)] for b in np.radians(np.linspace(-20, 74, 7))]); pano(m, G, normales(G, (-.250, 1.08, 0)), .012, lambda c, n, u, v: mz(M2, P3, .3*ruido(c, 20, 3)), 'Pelo', dorso=L3, borde=M3); r = np.random.default_rng(8)
    for k in range(20): z = -.145 + .29*(k % 10)/9; b = math.radians(76 - 22*(k // 10)); p = V(-.250, 1.106, -.010) + V(-math.sin(b)*.174, math.cos(b)*.176, z*(1 - .2*math.sin(b))); m.mechon(p, uni(V(-.55, -1, z*1.5)), .085*r.uniform(.8, 1.2), .026, .012, M2, M1 if k % 2 else P3, arriba=V(-1, .3, 0), mat='Pelo')

def craneo(m, c, d, k=1.0):
    """Cráneo de dragón chico: d = hacia dónde mira."""
    d = uni(d); la = uni(np.cross(Y, d)); up = np.cross(d, la); q = lambda x, y, z: c + (la*x + up*y + d*z)*k; os_ = lambda u, kk, p, n: osamenta(p, n); s_ = lambda z, w, h1, h2, y=0.0: ovalo(q(0, y, z), la, up, w*k, h1*k, h2*k, n=12, p=2.5)
    m.loft([s_(-.135, .050, .034, .040, .010), s_(-.105, .086, .062, .056, .010), s_(-.050, .100, .072, .056, .010), s_(.000, .086, .060, .044, .004), s_(.045, .060, .040, .034, -.006), s_(.100, .050, .032, .028, -.012), s_(.150, .054, .034, .026, -.012), s_(.182, .044, .024, .020, -.016), s_(.196, .020, .010, .010, -.018)], os_, 'Hueso', jit=.05)
    for s in (1, -1):
        e = q(s*.078, .030, .010); n = uni(la*s*.85 + d*.5 + up*.20); m.gema(e, n, .034*k, .006*k, NEGRO, 'Tinta', n=11, aplana=.80, arriba=up); aro(m, e - n*.001, n, .035*k, .0085*k, osamenta, 'Hueso', n=12, n2=5, arriba=up, r2=.029*k); m.gema(q(s*.030, .014, .176), uni(la*s*.6 + up*.6 + d*.5), .0105*k, .004*k, NEGRO, 'Tinta', n=7)
        P = [q(s*.058, .062, -.070), q(s*.092, .104, -.125), q(s*.128, .122, -.195), q(s*.146, .160, -.262), q(s*.140, .206, -.300)]; m.tubo(P, [.0285*k, .0250*k, .0190*k, .0110*k, .0010], [H3, H2, H2, H1, H0], 'Hueso', n=8, jit=.06); [aro(m, mz(P[i], P[i + 1], .5), uni(P[i + 1] - P[i]), r*k, .0036*k, H3, 'Hueso', n=9, n2=4) for i, r in ((0, .0265), (1, .0215), (2, .0150))]
        [m.mechon(q(s*(.052 - .02*abs(z - .12)*3), -.030, z), uni(-up + la*s*.18), L*k, .0085*k, .0070*k, H1, H0, arriba=la*s, quilla=1, mat='Hueso', perfil=((0, 1), (.5, .75), (1, .08))) for z, L in ((.045, .028), (.075, .034), (.105, .030), (.135, .040), (.162, .030))]
    [m.mechon(q(0, .064 - .022*i, -.05 + .05*i), uni(up + d*-.5), (.045 - .008*i)*k, .012*k, .010*k, H2, H0, arriba=d, quilla=1, mat='Hueso') for i in range(3)]; m.tubo([q(-.040, .040, .055), q(-.018, .043, .078), q(.004, .040, .070), q(.022, .036, .094)], [.0010, .0030, .0030, .0010], H3, 'Tinta', n=4)          # una grieta
    for s in (1, -1): m.tubo([q(s*.095, -.010, -.080), q(s*.105, -.060, -.060)], [.010*k, .012*k], L2, 'Cuero', n=6)          # amarrado con cuero

def cinturon(m):
    A = [360*j/36 for j in range(36)]; m.en('Cadera'); P = np.array([[tor(.722 + h, a, .018) for a in A] for h in (-.034, -.028, .028, .034)]); pano(m, P, normales(P, (0, .722, 0), cv=True), .0100, lambda c, n, u, v: cuero(c, n) if abs(u - .5) < .34 else L3, 'Cuero', cv=True, dorso=L3)
    [remache(m, tor(.722 + (.017 if k % 2 else -.017), 24 + 312*k/23, .029), rumbo(24 + 312*k/23, 0), .0085, S1 if k % 3 else O1) for k in range(24)]
    p = tor(.722, 0, .034); disco(m, p, Z, .068, .0085, S1, 'Hierro', n=18, col_canto=O1); disco(m, p + Z*.0080, Z, .054, .0035, S2, 'Hierro', n=16); emblema(m, lambda x, y: p + V(x, y, .0125), .082, .0050, W1); m.tubo([p + V(-.030, .074, .004), p + V(0, .086, .010), p + V(.030, .074, .004)], [.0065]*3, S3, 'Hierro', n=6)          # la hebilla es una tapa de olla
    # lo que cuelga: bolsa, llaves, un cucharón y el salero
    a = 58; q = tor(.655, a, .056); f = rumbo(a, 0); t = uni(np.cross(Y, f)); m.pieza('Bolsa', tor(.705, a, .030), 'Cadera'); m.loft([ovalo(q + V(0, y, 0), t, f, w, d1, d2, n=12, p=2.4) for y, w, d1, d2 in ((.050, .030, .018, .022), (.038, .044, .026, .030), (.004, .062, .042, .036), (-.036, .058, .040, .034), (-.054, .030, .020, .020))], lambda u, k, c, n: cuero(c, n), 'Cuero', jit=.05); m.tubo([q + t*.046 + V(0, .040, 0) + f*.022, q + V(0, .046, 0) + f*.034, q - t*.046 + V(0, .040, 0) + f*.022], [.0055]*3, T2, 'Tela', n=5); m.loft([biselada(q + f*(.040 + h) + V(0, -.012, 0), t, Y, .020, .018, .2) for h in (0, .004)], R1, 'Tela'); costura(m, [(q + f*.045 + t*x + V(0, -.012 + y, 0), f, Y if y == 0 else t) for x, y in ((.020, 0), (-.020, 0), (0, .018), (0, -.018))], .006, .0022, T0, 'Tela')
    m.pieza('Colgajos', tor(.700, -60, .030), 'Cadera')
    for a, L in ((-52, .085), (-66, .105)): q = tor(.700, a, .036); m.tubo([q, q - Y*L*.6], [.0034]*2, T3, 'Tela', n=4); k = q - Y*L*.72; aro(m, k, rumbo(a, 0), .0125, .0036, O1, 'Oxido', n=9, n2=4); m.tubo([k - Y*.013, k - Y*.052], [.0040]*2, O1, 'Oxido', n=5); m.caja(k + uni(np.cross(Y, rumbo(a, 0)))*.008 - Y*.046, uni(np.cross(Y, rumbo(a, 0))), Y, rumbo(a, 0), (.008, .005, .003), O1, 'Oxido')
    q = tor(.705, -84, .038); f = rumbo(-84, 0); m.tubo([q, q - Y*.150], [.0062, .0055], S1, 'Hierro', n=6); m.loft([ovalo(q - Y*(.165 + h) + f*.004, uni(np.cross(Y, f)), f, r, r*.9, n=11) for h, r in ((-.006, .030), (.004, .034), (.020, .028), (.030, .012))], fierro, 'Hierro')
def faldas(m):
    """Un trapo adelante y otro atrás, y a los lados tiras de cuero con latas."""
    m.en('Cadera')
    for nom, a0, a1, L in (('FaldaF', -30, 30, .285), ('FaldaT', 146, 214, .300)):
        p = tor(.705, (a0 + a1)/2, .010); m.pieza(nom, p, 'Cadera'); az = np.linspace(a0, a1, 13); G = []; r = np.random.default_rng(int(a1))
        dn = [r.uniform(-.035, .022) for _ in az]
        for f in np.linspace(0, 1, 9): y = .712 - L*f; G.append([tor(max(.668, y), a, .016 + .050*f + .012*f*math.sin(j*1.9))*V(1, 0, 1) + Y*(y + dn[j]*max(0, f - .6)/.4) for j, a in enumerate(az)])
        G = np.array(G); pano(m, G, normales(G, (0, .66, -.04)), .0070, lambda c, n, u, v: mz(trapo(c, n), R3, .55*(u > .86)), 'Tela', dorso=R3, borde=R2)
        for j in range(0, 13): q = G[-1][j]; m.mechon(q + Y*.010, uni(V(.12*math.sin(j*3), -1, .1)), .026 + .016*(j % 3), .0110, .0035, R2, R1 if j % 2 else R3, arriba=rumbo(az[j], 0), mat='Tela', perfil=((0, 1), (.5, .7), (1, .1)))
        if nom == 'FaldaF': E = lambda x, y: tor(.668, x*180, .058)*V(1, 0, 1) + Y*(.545 + y) + rumbo(x*180, 0)*.006; emblema(m, E, .118, .0068, T0)
        else: c = V(0, .590, tor(.668, 180, .058)[2] - .004); m.loft([np.array([c + V(x*k, y*k, -h) for x, y in ((-.046, -.040), (.042, -.046), (.048, .038), (-.040, .044))]) for k, h in ((1, -.006), (1, .004), (.92, .006))], saco, 'Tela', (False, True)); costura(m, [(c + V(x, y, -.006), -Z, Y if abs(y) > .03 else X) for x, y in ((-.02, .041), (.018, .040), (-.02, -.042), (.02, -.044), (-.043, 0), (.045, 0))], .010, .0026, T0, 'Tela')
    for s, l in ((1, 'D'), (-1, 'I')):
        p = tor(.705, s*88, .014); m.pieza('Falda' + l, p, 'Cadera')
        for i, a in enumerate((42, 66, 90, 114, 136)):
            f = rumbo(s*a, 0); t = uni(np.cross(Y, f)); q = tor(.700, s*a, .020); L = (.190, .225, .235, .225, .200)[i]; n = uni(f + Y*.10); Q = [q + f*(.004 + .034*u) - Y*L*u for u in (0, .33, .66, 1.0)]; banda(m, Q, [n]*4, [.034, .037, .036, .030], .0060, cuero, 'Cuero', jit=.06); E = placa_(Q[2] + n*.009, n)
            if (i + (s > 0)) % 2: m.loft([np.array([E(x*k, y*k, h) for x, y in ((-.027, -.034), (.027, -.034), (.031, .030), (-.031, .030))]) for k, h in ((1, -.003), (1, .003), (.86, .0065))], lambda u, k, c, n_: fierro(c, n_, mas=.08), 'Hierro', (False, True), jit=.05); [remache(m, E(x, .022, .004), n, .0062, S0) for x in (-.018, .018)]
            else: [remache(m, E(0, y, -.002), n, .0080, S1 if y > 0 else O1) for y in (.024, -.018)]

def cola(m):
    p = V(0, .690, -.170); pa = 'Cadera'
    for i in range(4):
        m.pieza(f'Cola{i}', p, pa); pa = f'Cola{i}'; q = p + V(0, (-.040, -.070, -.076, -.060)[i], (-.066, -.034, -.014, .004)[i]); m.tubo([p + (p - q)*.12, mz(p, q, .5), q], [.0320 - .003*i, .0300 - .003*i, .0260 - .003*i], lambda u, k, c, n: pelo(c, n), 'Pelo', n=8)
        [m.mechon(mz(p, q, .2) + V(math.cos(g), 0, math.sin(g))*.022, uni(uni(q - p) + V(math.cos(g), 0, math.sin(g))*.50), .105 + .022*i, .032, .014, (P4, P3, M2, M3)[i], (P2, P1, M1, M1)[i], arriba=V(math.cos(g), 0, math.sin(g)), mat='Pelo') for g in (TAU*(j + .5*(i % 2))/7 for j in range(7))]
        if i == 1: [aro(m, mz(p, q, u), uni(q - p), .0330, .0095, c, mt, n=11, n2=5) for u, c, mt in ((.55, H1, 'Hueso'), (.92, O1, 'Oxido'))]
        p = q
    [m.mechon(p + V(.007*math.cos(g), .012, .007*math.sin(g)), uni(V(.30*math.cos(g), -1, .30*math.sin(g) - .10)), .135, .032, .018, M3, M1 if k % 2 else M2, arriba=V(math.cos(g), 0, math.sin(g)), mat='Pelo') for k, g in enumerate(np.linspace(0, TAU, 7)[:-1])]

# ------------------------------------------------------------------------------ brazos: largos y pesados, casi le llegan a la rodilla
S_J, E_J, W_J = V(.350, 1.130, -.010), V(.500, .842, -.080), V(.548, .545, .082)
def brazos(m):
    m.brazo, m.mano = {}, {}
    for s, l in ((1, 'D'), (-1, 'I')):
        Ho, E0, W0 = esp(S_J, s), esp(E_J, s), esp(W_J, s); d = uni(E0 - Ho); d2 = uni(W0 - E0); m.brazo[l] = dict(S=Ho, E=E0, W=W0); o = uni(X*s - d*np.dot(X*s, d)); f = np.cross(d, o); f = f if f[2] > 0 else -f; eje = lambda A, D: (lambda c: c - A - D*float((c - A) @ D)); an = lambda A, B, t, w, h, a, b, n=18: np.array([mz(A, B, t) + a*math.cos(g)*w + b*math.sin(g)*h for g in (TAU*j/n for j in range(n))]); Lb = float(np.linalg.norm(E0 - Ho)); Lf = float(np.linalg.norm(W0 - E0))
        m.pieza('Brazo' + l, Ho, 'Pecho'); sec = [(-.34, .054, .054), (-.22, .098, .096), (-.10, .118, .114), (.02, .127, .122), (.14, .132, .127), (.26, .128, .126), (.38, .120, .122), (.50, .110, .114), (.62, .100, .104), (.74, .091, .096), (.88, .082, .084), (1.03, .070, .070)]; malla(m, np.array([an(Ho, E0, t, w, h, o, f) for t, w, h in sec]), lambda c, n, u, v: pelo(c, n, r=.95*raya(c, d, .088, .3*s)*lim_((float(n @ o) + .5)/.4)), 'Pelo', cv=True, ref=eje(Ho, d)); m.loft([ovalo(mz(Ho, E0, t), o, f, .062, .062, n=14) for t in (1.03, 1.045)], P3, 'Pelo'); r_ = lambda t: float(np.interp(t, [q[0] for q in sec], [q[1] for q in sec]))
        for k in range(18): g = TAU*(k + .5*(k // 9))/9; t = .34 + .30*(k // 9); q = o*math.cos(g) + f*math.sin(g); c = mz(Ho, E0, t) + q*r_(t)*.90; m.mechon(c, uni(d + q*.40), .092, .038, .015, pelo(c, q, r=raya(c, d, .088, .3*s)), pelo(c + d*.05, q, .15), arriba=q, mat='Pelo')
        if s < 0:          # un trapo rojo amarrado al brazo
            G = np.array([an(Ho, E0, t, r_(t) + .012, r_(t) + .014, o, f, 18) for t in (.46, .50, .58, .62)]); malla(m, G, trapo, 'Tela', cv=True, ref=eje(Ho, d)); b = mz(Ho, E0, .54) + (o*.7 + f*.7)*(r_(.54) + .016); m.gema(b, uni(o + f), .024, .016, R1, 'Tela', n=8)
        else:          # tres tajos viejos
            [m.tubo([mz(Ho, E0, .50 + .09*i) + (o*math.cos(g) + f*math.sin(g))*(r_(.5 + .09*i) + .002) for g in np.linspace(.35, 1.45, 5)], [.001, .0052, .0062, .0052, .001], B0, 'Cuero', n=5) for i in range(3)]
        m.pieza('Antebrazo' + l, E0, 'Brazo' + l); o2 = uni(X*s - d2*np.dot(X*s, d2)); f2 = np.cross(d2, o2); f2 = f2 if f2[2] > 0 else -f2; sec2 = [(-.18, .050, .050), (0, .078, .078), (.10, .096, .096), (.20, .107, .106), (.31, .112, .110), (.42, .110, .108), (.54, .102, .100), (.66, .092, .090), (.88, .071, .069), (1.04, .062, .060)]; r2 = lambda t: float(np.interp(t, [q[0] for q in sec2], [q[1] for q in sec2]))
        malla(m, np.array([an(E0, W0, t, w, h, o2, f2) for t, w, h in sec2]), lambda c, n, u, v: pelo(c, n, osc=.75*lim_((u - .72)/.2), r=.95*raya(c, d2, .085, .1)*lim_((float(n @ o2) + .5)/.4)), 'Pelo', cv=True, ref=eje(E0, d2)); m.loft([ovalo(mz(E0, W0, t), o2, f2, .044, .044, n=12) for t in (-.185, -.18)], P3, 'Pelo')
        [m.mechon(E0 - f2*.050 + o2*x, uni(-d2*.2 - f2*.8 + d2*.9), .10, .036, .016, P4, P2, arriba=-f2, mat='Pelo') for x in (-.034, 0, .034)]
        if s > 0:          # el brazal: dos medias latas, correas y tres púas
            for t0, t1, h in ((.30, .60, .018), (.56, .86, .024)): G = np.array([an(E0, W0, t, r2(t) + h + (.006 if t in (t0, t1) else 0), r2(t) + h + (.006 if t in (t0, t1) else 0), o2, f2, 18) for t in (t0, t0 + .03, (t0 + t1)/2, t1 - .03, t1)]); pano(m, G, normales(G, E0 + d2*Lf*(t0 + t1)/2, cv=True), .007, lambda c, n, u, v: fierro(c, n, mas=.20*(u < .15 or u > .85)), 'Hierro', cv=True, dorso=S4, borde=O2); [remache(m, mz(E0, W0, t1 - .055) + (o2*math.cos(g) + f2*math.sin(g))*(r2(t1 - .05) + h + .008), o2*math.cos(g) + f2*math.sin(g), .0085, S0) for g in np.linspace(0, TAU, 8)[:-1]]
            for t, L in ((.36, .080), (.54, .095), (.72, .080)): pincho_(m, mz(E0, W0, t) + (o2*.82 - f2*.57)*(r2(t) + .024), uni(o2*.82 - f2*.57 - d2*.35), L, .0190, False)
        else:          # el otro va vendado, con dos huesos de tablilla y una cadena
            n_ = 60; K = [mz(E0, W0, .16 + .80*k/n_) + (o2*math.cos(TAU*6.5*k/n_) + f2*math.sin(TAU*6.5*k/n_))*(r2(.16 + .80*k/n_) + .006) for k in range(n_ + 1)]; N_ = [uni(o2*math.cos(TAU*6.5*k/n_) + f2*math.sin(TAU*6.5*k/n_)) for k in range(n_ + 1)]; banda(m, K, N_, [.022 + .004*math.sin(k*1.1) for k in range(n_ + 1)], .0050, saco, 'Tela', jit=.06)
            for g in (.35, 2.5): q = o2*math.cos(g) + f2*math.sin(g); a, b = mz(E0, W0, .22) + q*(r2(.22) + .020), mz(E0, W0, .84) + q*(r2(.84) + .020); m.tubo([a, mz(a, b, .5), b], [.0135, .0105, .0135], osamenta, 'Hueso', n=7); [m.gema(p + (o2*math.sin(g) - f2*math.cos(g))*x, q, .0125, .012, H1, 'Hueso', n=7) for p in (a, b) for x in (.010, -.010)]
            for t in (.32, .70): aro(m, mz(E0, W0, t), d2, r2(t) + .020, .0070, L2, 'Cuero', n=18, n2=5, arriba=f2)
        mano(m, l, s, W0, d2)

def mano(m, l, s, W0, f0):
    """Mano negra y ancha, con garras que ya no se lima."""
    p0 = uni(-X*s - f0*np.dot(-X*s, f0)); t0 = np.cross(f0, p0); t0 = t0 if t0[2] > 0 else -t0; q = 1.42; at = lambda f, t, p=0.0: W0 + (f0*f + t0*t + p0*p)*q; m.pieza('Mano' + l, W0, 'Antebrazo' + l); piel = lambda u, k, c, n: mz(B2, K0, .60) if float(n @ p0) > .5 else mz(K2, K0, lim_(.2 + .9*float(n[1])))
    m.loft([biselada(at(f, t), t0, -p0, w*q, h*q, .55) for f, t, w, h in ((-.018, 0, .036, .034), (.008, .001, .043, .034), (.040, .001, .051, .033), (.066, 0, .052, .029), (.082, 0, .044, .020))], piel, 'Pelo', jit=.05)
    [m.mechon(at(.000 + .014*(k % 2), x, -.029), uni(f0 - p0*.30), .066, .025, .011, K1, P3, arriba=-p0, mat='Pelo') for k, x in enumerate((-.028, -.010, .010, .028))]; m.gema(at(.036, 0, .0320), p0, .028, .007, B2, 'Cuero', n=8); D = []
    for i, (b, dr, La, Lb, r) in enumerate(((at(.012, .043, .006), uni(f0*.60 + t0*.80 + p0*.14), .036, .029, .0180), (at(.076, .034, 0), uni(f0 + t0*.15), .037, .031, .0175), (at(.082, .001, 0), uni(f0), .040, .033, .0180), (at(.075, -.033, 0), uni(f0 - t0*.17), .034, .028, .0168))):
        La, Lb, r = La*q, Lb*q, r*q; a, c = f'Dedo{l}{i}a', f'Dedo{l}{i}b'; lado = uni(np.cross(dr, p0)); m.pieza(a, b, 'Mano' + l); e = b + dr*La; g = e + dr*Lb
        m.loft([ovalo(b - dr*.016, lado, p0, r*.92, r*.92, n=9), ovalo(b + dr*La*.45, lado, p0, r, r, n=9), ovalo(e - dr*.003, lado, p0, r*.95, r*.95, n=9), ovalo(e + dr*.009, lado, p0, r*.66, r*.66, n=9)], piel, 'Pelo')
        if i == 2 and s > 0: aro(m, b + dr*La*.5, dr, r*1.05, .0070, O1, 'Oxido', n=12, n2=5, arriba=-p0)
        if i in (1, 3) and s < 0: [aro(m, b + dr*La*u, dr, r*1.02, .0045, T1, 'Tela', n=11, n2=4, arriba=-p0) for u in (.3, .5, .7)]
        m.pieza(c, e, a); m.loft([ovalo(e - dr*.011, lado, p0, r*.64, r*.64, n=9), ovalo(e + dr*.005, lado, p0, r*.94, r*.94, n=9), ovalo(e + dr*Lb*.55, lado, p0, r*.92, r*.90, n=9), ovalo(e + dr*Lb*.88, lado, p0, r*.74, r*.70, n=9), ovalo(g, lado, p0, r*.40, r*.38, n=9)], piel, 'Pelo', jit=.03); m.mechon(e + dr*Lb*.66 - p0*r*.40, uni(dr + p0*.06), .066, r*.62, r*.46, H3, H1, arriba=-p0, dobla=p0*.45, mat='Hueso', perfil=((0, .8), (.35, .95), (.75, .55), (1, .05)))
        ej = uni(np.cross(dr, p0)); ej = uni(np.cross(dr, uni(p0*.75 - t0*.55 + f0*.15))) if i == 0 else ej; D.append((a, c, ej, i, float(np.sign(np.dot(np.cross(ej, dr), p0)))))
    m.mano[l] = dict(f=f0, p=p0, t=t0, c=at(.054, 0, .026), dedos=D, s=s)

# ------------------------------------------------------------------------------ piernas de animal: cortas, dobladas y con el talón en el aire
H_J, K_J, A_J = V(.150, .590, -.045), V(.218, .385, .092), V(.218, .188, -.078); GPIE = 13.0; PLANTA = .150; ATRAS = -.030
def piernas(m):
    m.pata = {}
    for s, l in ((1, 'D'), (-1, 'I')):
        H, K, A = esp(H_J, s), esp(K_J, s), esp(A_J, s); m.pata[l] = dict(H=H, K=K, A=A); d = uni(K - H); o = uni(X*s - d*np.dot(X*s, d)); f = np.cross(d, o); f = f if f[2] > 0 else -f; eje = lambda A_, D: (lambda c: c - A_ - D*float((c - A_) @ D))
        an = lambda A_, B_, t, w, a, b, o_, f_, n=18: np.array([mz(A_, B_, t) + o_*math.cos(g)*w + f_*math.sin(g)*(a if math.sin(g) > 0 else b) for g in (TAU*j/n for j in range(n))])
        m.pieza('Muslo' + l, H, 'Cadera'); sec = [(-.28, .064, .064, .068), (-.10, .112, .112, .118), (.04, .128, .126, .132), (.18, .134, .132, .136), (.32, .131, .130, .130), (.46, .122, .124, .120), (.60, .110, .114, .106), (.74, .098, .102, .096), (.88, .085, .089, .085), (1.06, .070, .072, .070)]
        malla(m, np.array([an(H, K, t, w, a, b, o, f) for t, w, a, b in sec]), lambda c, n, u, v: pelo(c, n, r=.95*raya(c, d, .082, .2)*lim_((float(n @ o) + .4)/.4)), 'Pelo', cv=True, ref=eje(H, d), jit=.05); m.loft([ovalo(mz(H, K, t), o, f, .066, .068, n=14) for t in (1.055, 1.065)], P3, 'Pelo')
        for k in range(10): g = TAU*(k + .5)/10; q = o*math.cos(g) + f*math.sin(g); c = mz(H, K, .50) + q*.106; m.mechon(c, uni(d + q*.36), .098, .042, .016, pelo(c, q, r=raya(c, d, .082, .2)), pelo(c + d*.06, q, .1), arriba=q, mat='Pelo')
        m.pieza('Pierna' + l, K, 'Muslo' + l); d2 = uni(A - K); o2 = uni(X*s - d2*np.dot(X*s, d2)); f2 = np.cross(d2, o2); f2 = f2 if f2[2] > 0 else -f2; sec = [(-.18, .050, .050, .050), (-.05, .072, .072, .074), (.12, .078, .072, .086), (.34, .070, .064, .080), (.58, .056, .052, .062), (.82, .050, .049, .054), (1.04, .050, .050, .054)]; r2 = lambda t: float(np.interp(t, [q[0] for q in sec], [q[1] for q in sec]))
        malla(m, np.array([an(K, A, t, w, a, b, o2, f2) for t, w, a, b in sec]), lambda c, n, u, v: pelo(c, n, osc=.8*lim_((u - .55)*1.8), r=.9*raya(c, d2, .075)), 'Pelo', cv=True, ref=eje(K, d2), jit=.05); m.loft([ovalo(mz(K, A, t), o2, f2, .048, .048, n=14) for t in (-.185, -.18)], P3, 'Pelo')
        n_ = 44; vu = 4.5; K_ = [mz(K, A, .30 + .68*k/n_) + (o2*math.cos(TAU*vu*k/n_) + f2*math.sin(TAU*vu*k/n_))*(r2(.30 + .68*k/n_) + .010) for k in range(n_ + 1)]; N_ = [uni(o2*math.cos(TAU*vu*k/n_) + f2*math.sin(TAU*vu*k/n_)) for k in range(n_ + 1)]; banda(m, K_, N_, [.022 + .004*math.sin(k*1.3) for k in range(n_ + 1)], .0052, saco if s < 0 else cuero, 'Tela', jit=.06)          # vendas y tiras de cuero en las canillas
        if s > 0:          # rodillera: el asiento de un taburete, con un clavo
            c = K + uni(f + f2)*.074; n = uni(f + f2 + Y*.1); disco(m, c, n, .080, .012, L1, 'Cuero', n=14, col_canto=L3); aro(m, c + n*.004, n, .080, .0075, O1, 'Oxido', n=16, n2=5); [remache(m, c + n*.012 + (o*math.cos(g) + np.cross(n, o)*math.sin(g))*.056, n, .0080, S1) for g in np.linspace(0, TAU, 7)[:-1]]; pincho_(m, c + n*.010, n, .070, .019)
            [m.tubo([c + o*k*.070 + Y*h, K + o*k*.080 + Y*h - n*.03, K - n*.072 + Y*h], [.0070]*3, L2, 'Cuero', n=5, aplana=1.5) for k in (1, -1) for h in (.026, -.032)]
        pie(m, l, s, A)

def pie(m, l, s, A):
    """Pata enorme de tres dedos, con una lata amarrada encima."""
    a = math.radians(s*GPIE); F, La = V(math.sin(a), 0, math.cos(a)), V(math.cos(a), 0, -math.sin(a)); at = lambda f, w, y: V(A[0], 0, A[2]) + F*f + La*w*s + Y*y; m.pata[l].update(F=F, La=La); neg = lambda u, k, c, n: mz(K2, K0, lim_(.2 + .9*float(n[1])))
    m.pieza('Pie' + l, A, 'Pierna' + l); mt = [(-.002, .196, .056, .056), (.012, .165, .056, .056), (.032, .130, .058, .054), (.058, .096, .064, .052), (.092, .070, .074, .048)]; dp = uni(at(.092, 0, .070) - at(0, 0, .196)); no = uni(np.cross(La*s, dp)); no = no if no[2] > 0 else -no
    m.loft([ovalo(at(f, 0, y), La, no, w, h, h, n=14, p=2.5) for f, y, w, h in mt], lambda u, k, c, n: pelo(c, n, osc=.75 + .2*u), 'Pelo', jit=.05); m.gema(at(-.034, 0, .182), uni(-F + Y*.1), .032, .020, K0, 'Cuero', n=8)
    m.loft([ovalo(at(f, 0, y), La, Y, w, h1, h2, n=14, p=2.6) for f, y, w, h1, h2 in ((.030, .052, .040, .040, .045), (.055, .052, .062, .044, .049), (.095, .046, .076, .042, .044), (.140, .040, .080, .032, .039), (.158, .038, .072, .026, .034))], neg, 'Pelo', jit=.05); m.loft([ovalo(at(f, 0, .010), La, Y, w, .010, .009, n=12) for f, w in ((.030, .030), (.060, .052), (.120, .060), (.150, .052))], K0, 'Cuero')
    G = np.array([[at(f, math.sin(b)*w, .044 + math.cos(b)*h) for b in np.radians(np.linspace(-66, 66, 9))] for f, w, h in ((.046, .078, .062), (.070, .086, .064), (.115, .092, .056), (.142, .092, .050))]); pano(m, G, normales(G, at(.09, 0, .02)), .0075, lambda c, n, u, v: fierro(c, n, mas=.05 + .2*(u > .8 or v < .12 or v > .88)), 'Hierro', dorso=S4, borde=O2); [remache(m, G[2][j] + uni(G[2][j] - at(.115, 0, .02))*.009, uni(G[2][j] - at(.115, 0, .02)), .0085, S0 if j % 4 else O1) for j in (1, 4, 7)]; m.tubo([at(.062, .080, .030), at(.060, .092, .010)], [.008]*2, L2, 'Cuero', n=5); m.tubo([at(.062, -.080, .030), at(.060, -.092, .010)], [.008]*2, L2, 'Cuero', n=5)
    b = at(PLANTA, 0, .034); m.pieza('Punta' + l, b, 'Pie' + l); m.loft([ovalo(at(f, 0, y), La, Y, w, h1, h2, n=14, p=2.6) for f, y, w, h1, h2 in ((.128, .038, .068, .030, .035), (.150, .036, .076, .028, .033), (.172, .034, .070, .024, .031))], neg, 'Pelo', jit=.04)
    for i, w0 in enumerate((-.052, 0, .052)):
        r = .0290 if w0 == 0 else .0265; L = .016 if w0 == 0 else 0; m.loft([ovalo(at(f + L, w0*k, y), La, Y, r*q, r*q*.95, r*q*.9, n=9) for f, y, q, k in ((.150, .034, .85, 1), (.184, .034, 1.06, 1.05), (.210, .031, .98, 1.08), (.226, .028, .60, 1.08))], neg, 'Pelo'); m.mechon(at(.212 + L, w0*1.09, .034), uni(F - Y*.16), .060, .0165, .0135, H3, H1, arriba=Y, dobla=(0, -.42, 0), mat='Hueso', perfil=((0, .9), (.4, .85), (.8, .45), (1, .05)))

# ------------------------------------------------------------------------------ armar
SIN_LUZ = ('Ojo', 'Iris', 'Brillo', 'Tinta', 'Caldo', 'FxRojo', 'FxNaranja', 'FxSol', 'FxAgua', 'FxRosa', 'FxHueso', 'FxTierra')
FANTASMAS = [n + l for l in 'DI' for n in ('Risa', 'Equis', 'Mareo', 'Corazon', 'Agua', 'TiFeliz', 'TiParp')]
def hornear_luz(m):
    import carronera_cosas as K; fx = [n for n in m.orden if n.startswith('Fx') or n in FANTASMAS]; G = K.grupos(m); su = set(n for g, *_ in G for n in g); cu = [n for n in m.orden if n not in su and n not in fx]; k = dict(sin_mats=SIN_LUZ, dirs=100, gama=.9, tinte=(1.0, .94, .92)); luz_contacto(m, cu, cu, dist=.24, minimo=.42, **k)
    for g, d, mi in G: luz_contacto(m, [n for n in g if n not in fx], [n for n in g if n not in fx], dist=d, minimo=mi, **k)
def agranda(m, k):
    """Todo el modelo y sus articulaciones, k veces más grande."""
    for n in m.orden:
        q = m.piezas[n]; q['pivote'] = q['pivote']*k
        for f in q['caras']: f[0] = f[0]*k
    for d in (m.brazo, m.pata):
        for q in d.values(): [q.__setitem__(c, q[c]*k) for c in 'SEWHKA' if c in q]
    for q in m.mano.values(): q['c'] = q['c']*k
    for q in m.ojo.values(): q['c'] = q['c']*k
def construir(con_clips=False, solo=None):
    m = Modelo('Hiena_carronera', 67); materiales(m); m.pieza('Hiena', (0, 0, 0)); tronco(m); cabeza(m); brazos(m); piernas(m); agranda(m, ESCALA)
    try: import carronera_cosas
    except ImportError: carronera_cosas = None
    if carronera_cosas: carronera_cosas.utileria(m)
    try: import carronera_fx
    except ImportError: carronera_fx = None
    if carronera_fx: carronera_fx.piezas(m)
    try: import carronera_cuerpo
    except ImportError: carronera_cuerpo = None
    if carronera_cuerpo: carronera_cuerpo.montar(m)
    if con_clips: hornear_luz(m); import carronera_clips; m.rival = carronera_clips.animar(m, solo)
    return m

def poda(m):
    """Saca las piezas de efecto que ningún clip muestra: pesan y no se ven nunca."""
    vi = set()
    for _, T, pose, fps in m.clips:
        for i in range(int(round(T*fps)) + 1):
            for n, q in pose(i/fps).items():
                if n not in vi and n.startswith('Fx') and 's' in q and float(np.max(np.abs(q['s']))) > .02: vi.add(n)
    fu = [n for n in m.orden if n.startswith('Fx') and n not in vi and not any(m.piezas[h]['padre'] == n for h in m.orden)]
    for n in fu: m.orden.remove(n); del m.piezas[n]
    return len(fu)

if __name__ == '__main__':
    sys.modules.setdefault('carronera', sys.modules['__main__']); a = sys.argv[1:]; f = a[0] if a else SALIDA; cl = a[1] if len(a) > 1 else ''; os.makedirs(os.path.dirname(os.path.abspath(f)), exist_ok=True)
    if cl == '-': m = construir(); hornear_luz(m); print(m.escribir(f))
    else:
        from shinobi import aliviar
        m = construir(True, set(cl.split(',')) if cl else None); print('sin uso:', poda(m)); print(m.escribir(f), aliviar(f))
        if m.rival is not None and any(m.rival.clips): r = os.path.join(os.path.dirname(f), 'Recluta_de_la_carronera.glb'); print(m.rival.escribir(r), aliviar(r))          # el recluta sale al lado, con los mismos clips
    print(len(m.orden), 'piezas', len([n for n in m.orden if not n.startswith('Fx')]), 'del cuerpo')
