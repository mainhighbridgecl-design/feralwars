"""Bisonte Blindado (el tanque del pelotón del Lince Comando), hecho desde cero: detrás de su escudo no le pasa nada a nadie.

Quién es: el más grande del campamento y también el más cuidadoso. Camina mirando el piso para no pisar flores, pide perdón cuando bota a alguien y,
cuando no hay pelea, teje con su propia lana: la mantita del lince la hizo él. Lleva fundas tejidas con pompón en los cuernos para no pinchar a nadie;
se las saca solo para pelear. En la escotilla de su giba vive Bolita, un quirquincho chico que se cree el comandante del tanque.

Lo que lleva: casco con visor y un faro (amarillo tranquilo, rojo cuando va a embestir), chaleco con plancha de acero y su letrero MURO, hombreras,
cinturón de eslabones de oruga, rodilleras, bufanda, ovillo y palillos, un bidoncito de mate, antena con banderín, y el escudo, que firmaron todos.

Se modela parado, en bloques (mide 1,56 hasta la giba y 1,80 con Bolita). Piezas rígidas con su punto de giro. Ejes: y arriba, +z adelante; «D» es +x.
Lo que empieza con Fx son efectos que esperan escondidos (escala 0,002).

    bisonte.py          el modelo                          bisonte_tabla.py    los ataques: daño, estado y cómo se esquivan
    bisonte_cuerpo.py   guardia, caras y compañero         bisonte_fx.py       avisos, golpes y señales de cada estado
    bisonte_clips.py    esperas, paseos y emociones        bisonte_ataques.py  la pelea (él y el recluta, a la vez)
    bisonte_campo.py    el puesto de avanzada              bisonte_video.py, bisonte_sonido.py, bisonte_lamina.py

Uso: python3 herramientas/bisonte.py [salida.glb] [Clip,Clip...|-]     («-» = sin animaciones; por defecto arte3d/pruebas/bisonte/Bisonte_blindado.glb)
"""
import math, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from prismas import *
from escultura import *
from raton_ladron import bola, aro, disco, costura, escalar

class Masa(Masa):
    """La misma de escultura.py, pero deja de avanzar los rayos apenas todos tocaron la piel."""
    def rayo(s, O, D, lejos=.9, sube=0.0):
        O, D = np.asarray(O, float), np.asarray(D, float); O, D = np.broadcast_arrays(O, D); D = D/np.linalg.norm(D, axis=-1, keepdims=True); t = np.full(D.shape[:-1], float(lejos))
        for _ in range(80):
            d = s(O + D*t[..., None]) - sube; t = np.maximum(0.0, t - d*.88)
            if np.abs(d).max() < 4e-5: break
        return O + D*t[..., None]

_malla = malla
def malla(m, P, col, mat='Pelo', **k): _malla(m, P, col, mat, **k)

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); SALIDA = os.path.join(RAIZ, 'arte3d/pruebas/bisonte/Bisonte_blindado.glb')
X, Y, Z = V(1, 0, 0), V(0, 1, 0), V(0, 0, 1); TAU = 2*math.pi

C0, C1, C2, C3 = (rgb(c) for c in ('#9a6a48', '#6e4630', '#4a2e21', '#2f1c16'))                    # lana oscura: cabeza, giba y brazos
M0, M1, M2, M3 = (rgb(c) for c in ('#f0bd78', '#cf8f4e', '#a0683a', '#754826'))                    # lana caramelo: el manto
G0, G1, G2 = (rgb(c) for c in ('#c7a08a', '#9b7665', '#6e5048'))                                   # hocico
H0, H1, H2 = (rgb(c) for c in ('#7a6570', '#54434d', '#33272f'))                                   # nariz y labios
Q0, Q1, Q2, Q3 = (rgb(c) for c in ('#fff1d6', '#d8c199', '#8a6e52', '#3d2e26'))                    # cuernos y pezuñas
S0, S1, S2, S3, S4 = (rgb(c) for c in ('#eef4f8', '#b4c2cd', '#7b8d9b', '#4f5f6c', '#2e3943'))     # acero a la vista
P0, P1, P2, P3 = (rgb(c) for c in ('#a8bfce', '#7892a3', '#566d7e', '#3a4b59'))                    # acero pintado
Y0, Y1, Y2, NEG = (rgb(c) for c in ('#ffe588', '#f8bd22', '#b97f0e', '#25242c'))                   # franjas de cuidado
R0, R1, R2, R3 = (rgb(c) for c in ('#ffa99a', '#f36a57', '#bd4039', '#7d2526'))                    # la bufanda
K0, K1, K2, K3, K4 = (rgb(c) for c in ('#c9c69a', '#9a9a68', '#73744a', '#50522f', '#33351f'))     # lona
L0, L1, L2, L3 = (rgb(c) for c in ('#c98a55', '#96603a', '#643d22', '#3a2213'))                    # cuero
O0, O1, O2 = (rgb(c) for c in ('#ffe79a', '#f0b43c', '#ad6f1c'))                                   # bronce
B0, B1, B2 = (rgb(c) for c in ('#fff8ea', '#eadfc8', '#bda98a'))                                   # tela blanca y papel
A0, A1, A2 = (rgb(c) for c in ('#ffd9c2', '#e8a98c', '#b97460'))                                   # Bolita: la piel
Z0, Z1, Z2, Z3 = (rgb(c) for c in ('#f6d9a4', '#cf9a63', '#9c6540', '#5f3a29'))                    # Bolita: el caparazón
BOCA, BOCA2, LEN, LEN2, NEGRO, BLANCO, ESCL, ESCL2 = (rgb(c) for c in ('#4c1426', '#a03c50', '#ff8fa0', '#dd5a72', '#120c14', '#ffffff', '#fffef6', '#e6e0ea'))
IR = tuple(rgb(c) for c in ('#c8fff2', '#58dccb', '#1f9a9c', '#0b4450'))                           # iris turquesa

def lim_(x): return min(1.0, max(0.0, x))
def esp(p, s): return V(p[0]*s, p[1], p[2])
def simetrico(L): return [-q for q in L[:0:-1]] + list(L)
def materiales(m):
    m.material('Pelo', (.5, .5, .5), rug=.9); m.material('Tela', (.5, .5, .5), rug=.95); m.material('Cuero', (.5, .5, .5), rug=.6); m.material('Goma', (.5, .5, .5), rug=.5); m.material('Tinta', (.10, .10, .10), rug=.35); m.material('Cuerno', (.52, .52, .52), rug=.45)
    m.material('Metal', (.60, .60, .62), met=.42, rug=.32); m.material('Pintura', (.54, .54, .55), met=.18, rug=.50); m.material('Oro', (.60, .58, .54), met=.36, rug=.34); m.material('Ojo', (.42, .42, .42), emis=(.26, .25, .25), fuerza=1.0, rug=.3); m.material('Iris', (.16, .40, .38), emis=(.08, .30, .28), fuerza=1.0, rug=.3)
    m.material('Brillo', (.05, .05, .05), emis=(1.0, 1.0, 1.0), fuerza=1.15, rug=.4); m.material('Humo', (.44, .44, .44), emis=(.20, .19, .17), rug=1.0); m.material('Vidrio', (.30, .44, .52), emis=(.10, .22, .28), fuerza=1.0, rug=.15)
    E = lambda n, c, f=1.0: m.material(n, tuple(.05*x + .008 for x in c), emis=c, fuerza=f, rug=.7)
    E('FxRojo', (1.0, .060, .040), 1.1); E('FxNaranja', (1.0, .36, .05), 1.1); E('FxSol', (1.0, .76, .18), 1.1); E('FxVerde', (.34, 1.0, .10), 1.0); E('FxAgua', (.20, .66, 1.0), 1.0); E('FxRosa', (1.0, .22, .42), 1.05); E('FxLila', (.62, .26, 1.0), 1.05); E('FxCoral', (1.0, .30, .22), 1.0)

# ------------------------------------------------------------------------------ colores que dependen del lugar
def _dos(f):
    """Sirve igual para malla y pano, que preguntan (centro, normal, u, v), y para loft, que pregunta (u, lado, centro, normal)."""
    return lambda a, b, c=0, d=0: f(c, d) if np.ndim(a) == 0 else f(a, b)
def lana(c, n, sem=0, luz=0.0):
    f = .5 + .5*float(n[1]); r = ruido(c, 15, 3 + sem); b = mz(C3, C2, lim_(f*1.6)); b = mz(b, C1, lim_((f - .35)*1.3 + .3*(r - .5))); return mz(b, C0, lim_(luz + .30*(r > .70)))
def miel(c, n, sem=0):
    f = .5 + .5*float(n[1]); r = ruido(c, 13, 7 + sem); b = mz(M3, M2, lim_(f*1.8)); b = mz(b, M1, lim_((f - .3)*1.5 + .3*(r - .5))); return mz(b, M0, .55*(r > .66))
@_dos
def lona(c, n):
    f = min(1, max(0, .52 + .48*float(n[1]))); b = mz(K3, K2, f*2) if f < .5 else mz(K2, K1, (f - .5)*2); r = ruido(c, 13, 3); return mz(b, K0, .22) if r > .72 else (mz(b, K4, .24) if r < .25 else b)
@_dos
def acero(c, n):
    f = .5 + .5*float(n[1]); r = ruido(c, 14, 6); b = mz(P2, P1, lim_(f*1.1)); return mz(b, S1, .55) if r > .80 else (mz(b, P3, .45) if r < .22 else (mz(b, P0, .30) if r > .66 else b))
def franjas(c, d, paso=.052, col=None):
    """Amarillo y negro en diagonal: d = dirección en que avanzan."""
    k = math.floor(float(np.dot(c, d))/paso); q = Y1 if k % 2 == 0 else NEG; r = ruido(c, 26, 5); return mz(q, S2, .5) if r > .84 else q

def letras():
    from zorrillo import letras as L_
    T = L_(); T.update({'0': T['O'], '8': [[(.50, .52), (.18, .70), (.24, .96), (.50, 1.0), (.76, .96), (.82, .70), (.50, .52), (.12, .28), (.20, .04), (.50, 0), (.80, .04), (.88, .28), (.50, .52)]], '1': [[(.22, .78), (.55, 1.0), (.55, 0)]], '2': [[(.10, .78), (.30, 1.0), (.70, .98), (.86, .72), (.10, 0), (.90, 0)]], '3': [[(.12, .92), (.50, 1.0), (.84, .80), (.50, .54), (.88, .26), (.50, 0), (.10, .10)]]}); return T
def escribe(m, punto, texto, alto, ancho, paso, r, col, mat='Tinta', n=4):
    T = letras(); x = -paso*(len(texto) - 1)/2
    for q in texto:
        if q != ' ': [m.tubo([punto(x + (a - .5)*ancho, (b - .5)*alto) for a, b in L], [r]*len(L), col, mat, n=n, jit=0) for L in T[q]]
        x += paso

def rizo(m, p, n, r, c0, c1, giro_=0.0, vueltas=1.25, alto=.55, mano_=1, mat='Pelo', lados=5):
    """Un rizo de lana: un cordón gordo que se enrosca y se levanta. n = hacia afuera."""
    p, n = np.asarray(p, float), uni(n); S, N = marco(n, Y if abs(n[1]) < .9 else Z); k_ = 9; P, R = [], []
    for k in range(k_ + 1): u = k/k_; a = giro_ + mano_*TAU*vueltas*u; q = r*(1 - .62*u); P.append(p + (S*math.cos(a) + N*math.sin(a))*q + n*r*(.10 + alto*u)); R.append(r*(.34 + .22*math.sin(math.pi*min(1, u*1.35 + .12))*(1 - .45*u)) if k < k_ else r*.10)
    m.tubo(P, R, [c0, c1], mat, n=lados, arriba=n, jit=.05, jit_p=.07)
def remache(m, p, n, r=.0085, col=S1): m.gema(p, n, r, r*.75, col, 'Metal', n=6, h2=.002)

# ------------------------------------------------------------------------------ cabeza: baja, adelante de la giba
CUE, HC = V(0, 1.200, .200), V(0, 1.235, .395)
TOE = 15.0; RO = .074; EC = {'D': V(.122, 1.284, .474), 'I': V(-.122, 1.284, .474)}
CAB = Masa(elip((0, 1.275, .365), (.206, .172, .172)), (cono((0, 1.215, .440), (0, 1.140, .590), .148, .108), .08), (elip((0, 1.128, .622), (.128, .080, .084)), .05), (elip((.122, 1.175, .415), (.088, .110, .118)), .07), (elip((-.122, 1.175, .415), (.088, .110, .118)), .07))
MOFL = 50
def boca_el(az): return -28.0 - 7.5*(min(abs(az), MOFL)/MOFL)**1.5
def cara_(az, el, sube_=0.0): return CAB.desde(HC, az, el, sube_)
def color_cara(c, n, u=0, v=0):
    q = c - HC; b = lana(c, n, 0, .05); hoc = lim_((q[2] - .115)/.05)*lim_((.035 - q[1])/.05); f = .5 + .5*float(n[1]); b = mz(b, mz(G2, G1, lim_(f*1.6)) if f < .6 else mz(G1, G0, (f - .6)*2.0), hoc)
    for l in 'DI': d = np.linalg.norm((c - EC[l])[:2]*np.array([1.0, 1.05])); b = mz(b, M2, .75*lim_((.094 - d)/.010))        # ojeras de color miel
    if abs(q[0]) < .030 - .10*max(0, -q[1]) and q[2] > .05 and q[1] > -.03: b = mz(b, M1, .55)                                  # raya del testuz
    return b

def cabeza(m):
    m.pieza('Cuello', (0, 1.165, .130), 'Pecho'); G = np.array([[mz(V(0, 1.140, .06), V(0, 1.225, .33), t) + V(math.sin(a)*w, math.cos(a)*h*.92, -math.cos(a)*h*.30) for a in (TAU*j/20 for j in range(20))] for t, w, h in ((0, .200, .185), (.35, .188, .175), (.7, .178, .160), (1.0, .160, .145))]); malla(m, G, lambda c, n, u, v: lana(c, n, 4), 'Pelo', cv=True, ref=lambda c: c - (V(0, 1.140, .06) + V(0, .085, .27)*lim_((c[2] - .06)/.27)))
    m.pieza('Cabeza', tuple(CUE), 'Cuello'); az = simetrico([0, 4, 8, 13, 19, 26, 34, 42, 50, 60, 72, 86, 102, 118, 134, 150, 166]) + [180]
    lo = lambda a: boca_el(a) if abs(a) <= MOFL else boca_el(MOFL) - 38*suave((abs(a) - MOFL)/24); fr = (0, .05, .11, .17, .24, .32, .41, .51, .62, .74, .87, 1.0)
    P = np.array([[cara_(a, lo(a) + (88 - lo(a))*f) for a in az] for f in fr]); malla(m, P, color_cara, cv=True, ref=HC, jit=.03)
    bo = np.array([cara_(a, boca_el(a), -.003) for a in np.linspace(-MOFL + 1, MOFL - 1, 21)]); ce = V(0, 1.150, .400); malla(m, np.array([bo*(1 - f) + (ce + V(0, .014*math.sin(math.pi*f), 0))*f for f in (0, .18, .5, .97)]), lambda c, n, u, v: mz(BOCA2, BOCA, min(1, u*1.8)), ref=lambda c: -Y, jit=.03)
    m.tubo([cara_(a, boca_el(a) + .3, .001) for a in np.linspace(-MOFL + 2, MOFL - 2, 23)], [.002] + [.0075]*21 + [.002], H1, 'Goma', n=5, jit=.02)          # labio de arriba
    # el hocico: cojín de cuero ancho, dos ollares grandes y una hendidura
    c = V(0, 1.170, .678); m.pieza('Nariz', c - Z*.03, 'Cabeza'); m.loft([np.array([V(math.sin(a)*w, 1.168 + dy + math.cos(a)*h, z - .035*abs(math.sin(a))**2) for a in (TAU*(j + .5)/18 for j in range(18))]) for z, w, h, dy in ((.640, .108, .050, .002), (.690, .104, .046, 0), (.712, .088, .036, -.002), (.720, .050, .018, -.004))], lambda u, k, q, n: mz(H1, H0, lim_(.35 + .8*float(n[1]))), 'Goma', (False, True), jit=.04)
    for s, l in ((1, 'D'), (-1, 'I')): p = V(s*.054, 1.166, .706); e = uni(V(s*.55, -.05, 1)); m.pieza('Ollar' + l, p, 'Nariz'); aro(m, p, e, .0245, .0095, lambda u, k, c_, n: H0 if n[1] > 0 else H1, 'Goma', n=12, n2=5, arriba=Y, r2=.0205); m.gema(p + e*.003, e, .021, .004, H2*.5, 'Tinta', n=10)
    m.en('Nariz'); m.gema(V(-.012, 1.196, .708), uni(V(-.2, .8, .7)), .013, .003, BLANCO, 'Brillo', n=7, aplana=.5); m.tubo([V(0, 1.150, .718), V(0, 1.120, .712), V(0, 1.092, .700)], [.0035, .0045, .0030], H2, 'Goma', n=5)
    for s in (1, -1): [m.gema(cara_(s*(12 + 9*i), -20 - 2.4*(i % 2), .001), CAB.normal(cara_(s*(12 + 9*i), -20)), .0052, .0030, H1, 'Goma', n=5) for i in range(3)]
    mandibula(m); ojos(m); orejas(m); cuernos(m); melena(m); casco(m)

def mandibula(m):
    m.pieza('Mandibula', (0, 1.140, .360), 'Cabeza'); az = simetrico([0, 6, 12, 19, 27, 36, 46]); fr = (0, .10, .26, .48, .75, 1.0)
    malla(m, np.array([[cara_(a, boca_el(a) - 1.4 + (-78 - boca_el(a))*f, -.004) for a in az] for f in fr]), lambda c, n, u, v: mz(G2, G1, .5 + .6*float(n[1])) if u < .30 else lana(c, n, 2), 'Pelo', ref=HC, jit=.03)
    m.tubo([cara_(a, boca_el(a) - 2.8, -.001) for a in np.linspace(-MOFL + 4, MOFL - 4, 21)], [.002] + [.0085]*19 + [.002], H1, 'Goma', n=5, jit=.02)
    bo = np.array([cara_(a, boca_el(a) - 1.6, -.005) for a in np.linspace(-MOFL + 3, MOFL - 3, 21)]); ce = V(0, 1.125, .400); malla(m, np.array([bo*(1 - f) + (ce - V(0, .026*math.sin(math.pi*f), 0))*f for f in (0, .16, .5, .97)]), lambda c, n, u, v: mz(BOCA2, BOCA, min(1, u*1.6)), ref=lambda c: Y, jit=.03)
    for x, h, g in ((7.2, .036, .04), (-7.2, .036, -.04), (18, .022, .10), (-18, .022, -.10)): p = cara_(x, boca_el(x) - 2.2, -.010); d = uni(V(g, 1, .10)); m.caja(p + d*h*.45, uni(np.cross(d, V(p[0]*.4, 0, 1))), d, uni(V(p[0]*1.2, -.1, 1)), (.0165 if h > .03 else .011, h*.55, .0075), B0, 'Cuerno', b=.45, jit=.02)          # dos paletas que le asoman siempre
    m.pieza('Lengua', (0, 1.115, .470), 'Mandibula'); q = lambda z, a, h, y: ovalo((0, y, z), X, Y, a, h, h*.7, n=10, fase=.5, p=2.4); m.loft([q(.440, .034, .012, 1.112), q(.510, .048, .015, 1.100), q(.590, .050, .015, 1.090), q(.640, .038, .012, 1.084), q(.662, .018, .008, 1.080)], lambda u, k, c, n: LEN if n[1] > .3 else LEN2, 'Goma')
    # la barba: tres capas, y al final una trenza con una tuerca
    for a, e_, L, w, dz in ((0, -52, .17, .046, .10), (15, -50, .16, .042, .10), (-15, -50, .16, .042, .10), (30, -50, .14, .040, .08), (-30, -50, .14, .040, .08), (8, -62, .21, .046, .04), (-8, -62, .21, .046, .04), (24, -62, .19, .044, .03), (-24, -62, .19, .044, .03), (42, -56, .15, .042, .04), (-42, -56, .15, .042, .04), (0, -72, .20, .046, -.04), (20, -72, .19, .044, -.04), (-20, -72, .19, .044, -.04)):
        q = cara_(a, e_, -.014); m.mechon(q, uni(V(a*.006, -1, dz)), L, w, .026, C2, C1 if (a + e_) % 3 else C0, arriba=uni(V(a*.02, .2, 1)), dobla=(-a*.004, 0, -.16), mat='Pelo', perfil=((0, .75), (.3, 1.0), (.66, .80), (.9, .42), (1, .10)), jit=.05)
    p0 = cara_(0, -60, -.02) + V(0, -.02, .012); q = p0; pa = 'Mandibula'
    for i in range(3):
        d = uni(V(0, -1, .06 - .05*i)); L_ = .066; m.pieza(f'Barba{i}', q, pa); pa = f'Barba{i}'; w = .034 - .005*i
        for s in (1, -1): m.tubo([q + d*L_*u + X*s*w*.55*math.cos(u*math.pi*2)*(1 if i % 2 else -1) + Z*s*.010*math.sin(u*math.pi*2) for u in np.linspace(-.12, 1.1, 7)], [w*.62]*7, C1 if s > 0 else C0, 'Pelo', n=6, jit=.05)
        q = q + d*L_
    m.loft([np.array([q + V(math.cos(a)*r, y, math.sin(a)*r) for a in (TAU*(j + .5)/6 for j in range(6))]) for y, r in ((-.016, .024), (-.013, .028), (.011, .028), (.014, .024))], [O2, O1, O0], 'Oro', jit=.04); [m.mechon(q - Y*.012, uni(V(x, -1, z)), .055, .016, .010, C1, C0, arriba=Z, mat='Pelo') for x, z in ((0, .1), (.35, 0), (-.35, 0))]
    for s, l in ((1, 'D'), (-1, 'I')):
        p = cara_(s*(MOFL - 3), boca_el(MOFL - 3) + .5, .002); m.pieza('Comisura' + l, p, 'Cabeza'); n = CAB.normal(p); t = V(s*.35, 0, -1); d = uni(t - n*np.dot(t, n)); m.tubo([p - d*.016, p + d*.014, p + d*.032 + Y*.004, p + d*.044 + Y*.012], [.0060, .0082, .0064, .0010], H1, 'Goma', n=5, jit=.02)
        c = V(s*.146, 1.152, .480); m.pieza('Cachete' + l, c, 'Cabeza'); bola(m, c, (.062, .056, .064), lambda u, k, q, n: mz(lana(q, n, 1, .10), G2, .35), 'Pelo', n=11)

def corazon_(): return [(16*math.sin(t)**3, 13*math.cos(t) - 5*math.cos(2*t) - 2*math.cos(3*t) - math.cos(4*t)) for t in (TAU*j/22 for j in range(22))]
def ojos(m):
    """Ojos grandes, turquesa, con la pupila acostada de los bisontes, párpados pesados y cejas de lana color miel."""
    m.ojo = {}
    def capa(c, r, f0, f1, nf, l0=-84, l1=84, nl=13): return np.array([[c + r*V(math.sin(b), math.cos(b)*math.sin(a), math.cos(b)*math.cos(a)) for b in np.radians(np.linspace(l0, l1, nl))] for a in np.radians(np.linspace(f0, f1, nf))])
    def anillos(c, r, an, n=22): return np.array([[c + r*V(math.sin(math.radians(a))*math.cos(g), math.sin(math.radians(a))*math.sin(g), math.cos(math.radians(a))) for g in (TAU*(k + .5)/n for k in range(n))] for a in an])
    for l, s in (('D', 1), ('I', -1)):
        c = EC[l]; m.ojo[l] = dict(c=c, s=s); I0, I1, I2, I3 = IR; m.pieza('Ojo' + l, c, 'Cabeza'); m.pieza('Globo' + l, c, 'Ojo' + l); P = anillos(c, RO, (.4, 13, 23, 31, 37, 42, 57, 74, 100, 140, 179)); cols = (I0, I0, I1, I2, I3)
        for i in range(10): malla(m, P[i:i + 2], (lambda q, i=i: (lambda p, n, u, v: mz(mz(q, I0, .55*lim_((c[1] - p[1])/.03)), I2, .35*(int(v*22) % 2 == 0)*(i in (2, 3))) if q is not I3 else I3))(cols[i]) if i < 5 else (ESCL if i < 7 else ESCL2), 'Iris' if i < 5 else 'Ojo', cv=True, ref=c, jit=.04 if i < 4 else .01)
        S = lambda x, y, h=0.0: c + (RO + h)*V(math.sin(math.radians(x)), math.sin(math.radians(y))*math.cos(math.radians(x)), math.cos(math.radians(x))*math.cos(math.radians(y)))
        m.pieza('Pupila' + l, c + Z*RO, 'Globo' + l); f = lambda k, h: np.array([S(21*k*math.copysign(abs(math.cos(g))**.8, math.cos(g)), 16*k*math.sin(g), h) for g in (TAU*(j + .5)/16 for j in range(16))]); m.loft([f(1.0, -.001), f(1.0, .0030), f(.55, .0040), f(.05, .0043)], NEGRO, 'Tinta', (False, True), jit=0, jit_p=0)
        m.pieza('Destello' + l, c, 'Ojo' + l)
        for x, y, a in ((-15, 17, 8.4), (14, -13, 4.4), (-1, 27, 2.6)): f = lambda k, h: np.array([S(x + a*k*math.cos(t), y + a*k*math.sin(t), h) for t in (TAU*(j + .5)/9 for j in range(9))]); m.loft([f(1, .0050), f(1, .0072), f(.5, .0082)], BLANCO, 'Brillo', jit=0, jit_p=0)
        for nom, sg in (('Parpado', 1), ('Bajo', -1)):
            m.pieza(nom + l, c, 'Ojo' + l); r = RO + .0085; malla(m, capa(c, r, 0, sg*150, 9), lambda p, n, u, v, sg=sg: C3 if u < .05 else (mz(M2, C1, lim_(u*2.0)) if sg > 0 else mz(M2, C1, lim_(u*1.4))), 'Pelo', ref=c); malla(m, capa(c, r - .004, 0, sg*40, 3), C3, 'Pelo', ref=c, dentro=True)
            bs = np.radians(np.linspace(-86, 86, 15)); m.tubo([c + (r + .0008)*V(math.sin(b), 0, math.cos(b)) for b in bs], [.003] + [.0070 if sg > 0 else .0046]*13 + [.003], C3, 'Pelo', n=5, jit=.02)
        for a, L in ((76, .034), (62, .030), (48, .022)): m.en('Parpado' + l); b = math.radians(s*a); q = c + (RO + .009)*V(math.sin(b), 0, math.cos(b)); m.mechon(q, uni(V(s*.9, .28, .30)), L, .0056, .0034, C3, C3, arriba=Y, dobla=(0, .35, 0), mat='Pelo')          # pestañas de vaca
        # la ceja: un rollo de lana miel
        m.pieza('Ceja' + l, c, 'Ojo' + l); r = RO + .020; secs = []
        for x, a, w in ((-46, 40, .010), (-32, 47, .0215), (-10, 51, .0270), (14, 51, .0265), (34, 46, .0195), (52, 37, .006)): b, e = math.radians(x*s), math.radians(a); o = V(math.sin(b), math.cos(b)*math.sin(e), math.cos(b)*math.cos(e)); up = uni(V(0, math.cos(e), -math.sin(e))); secs.append(np.array([c + o*(r - .014) + up*w, c + o*(r + .013) + up*w*.45, c + o*(r + .010) - up*w*.6, c + o*(r - .014) - up*w]))
        m.loft(secs, lambda u, k, q, n: M0 if n[1] > -.1 else M2, 'Pelo', jit=.05)
        for x, a in ((-24, 50), (2, 53), (26, 49)): b, e = math.radians(x*s), math.radians(a); o = V(math.sin(b), math.cos(b)*math.sin(e), math.cos(b)*math.cos(e)); rizo(m, c + o*(r + .002), uni(o + Z*.3), .021, M1, M0, giro_=x, vueltas=1.0, mano_=s)
        fr = S(0, 0); sup = lambda x, y, h=.022: S(x, y, h)
        m.pieza('Risa' + l, fr, 'Ojo' + l, .002); m.tubo([sup(x, -10 + 24*math.cos(math.radians(x*2.05))) for x in np.linspace(-40, 40, 9)], [.003] + [.0095]*7 + [.003], C3, 'Pelo', n=5, jit=0)
        m.pieza('Equis' + l, fr, 'Ojo' + l, .002); [m.tubo([sup(-27*k, -27), sup(0, 0, .025), sup(27*k, 27)], [.008, .010, .008], M0, 'Pelo', n=5, jit=0) for k in (1, -1)]
        m.pieza('Mareo' + l, fr, 'Ojo' + l, .002); m.loft([np.array([sup(38*math.cos(t), 38*math.sin(t), h) for t in (TAU*(j + .5)/18 for j in range(18))]) for h in (.010, .014)], ESCL, 'Ojo', (False, True), jit=0); m.tubo([sup((4 + k)*math.cos(k*.52), (4 + k)*math.sin(k*.52), .017) for k in range(31)], [.0050]*30 + [.002], IR[2], 'Pelo', n=4, jit=0)
        m.pieza('Corazon' + l, fr, 'Ojo' + l, .002); H = corazon_(); m.loft([np.array([sup(x*2.2*k, (y + 1.5)*2.2*k, h) for x, y in H]) for k, h in ((1, .006), (1, .017), (.72, .023), (.05, .025))], [R2, R1, R0], 'FxRosa', (False, True), jit=.02)
        m.pieza('Llama' + l, fr, 'Ojo' + l, .002)
        for k, mat, h in ((1.0, 'FxRojo', .013), (.66, 'FxNaranja', .018), (.36, 'FxSol', .023)): m.loft([np.array([sup(x*k, (y - 6)*k + (1 - k)*-10, h + e) for x, y in ((-24, -22), (0, -30), (24, -22), (30, -4), (20, 10), (24, 30), (10, 18), (2, 46), (-8, 18), (-22, 32), (-20, 10), (-30, -4))]) for e in (-.004, .001)], BLANCO, mat, (False, True), jit=0)
        m.pieza('Agua' + l, c, 'Ojo' + l, .002); m.tubo([c + (RO + .012)*V(math.sin(b), -.30 - .20*math.cos(b*1.1), math.cos(b)*.92) for b in np.radians(np.linspace(-46, 46, 9))], [.003, .010, .014, .016, .017, .016, .014, .010, .003], BLANCO, 'FxAgua', n=6, jit=0, aplana=.8)

def orejas(m):
    """Orejas de vaca, caídas hacia los lados, con una argollita."""
    m.oreja = {}
    for s, l in ((1, 'D'), (-1, 'I')):
        b = V(s*.196, 1.262, .285); up = uni(V(s*1.0, -.20, -.10)); fr = uni(V(s*.05, -.30, 1)); fr = uni(fr - up*np.dot(fr, up)); la = np.cross(up, fr); m.pieza('Oreja' + l, b, 'Cabeza'); m.oreja[l] = dict(up=up, la=la, fr=fr); H_ = .185; an = lambda f: .058*math.sin(math.pi*lim_(.14 + .86*f))**.75 + .004
        gs = np.radians(np.linspace(-104, 104, 11)); G = np.array([[b + up*(H_*f - .015) + la*math.sin(g)*an(f) - fr*math.cos(g)*an(f)*.55 for g in gs] for f in (-.08, .10, .28, .46, .64, .80, .92, .985)]); N = normales(G, b + up*H_*.4 + fr*.03); N = N*np.sign((N*(G - (b + up*H_*.4))).sum(-1, keepdims=True) + 1e-9)
        pano(m, G, N, .010, lambda c, n, u, v: lana(c, n, 3, .1), 'Pelo', dorso=lambda c, n, u, v: mz(G0, G1, .5 + .4*math.sin(v*3)), borde=C2); [m.mechon(b + up*(.02 + .045*i) - la*.02*s, uni(up*.7 - la*.9 + fr*.2), .075, .020, .010, M2, M1, arriba=fr, mat='Pelo') for i in range(3)]
        if s < 0: p = b + up*H_*.72 - la*.030; aro(m, p, uni(up + fr*.3), .0165, .0042, O1, 'Oro', n=12, n2=5)

EJE_CU = [V(.176, 1.352, .345), V(.262, 1.356, .335), V(.350, 1.396, .335), V(.398, 1.480, .345), V(.392, 1.572, .365), V(.366, 1.632, .385)]
def cuernos(m):
    """Gruesos, abiertos y hacia arriba. El derecho está reparado con una abrazadera."""
    m.punta_c = {}
    for s, l in ((1, 'D'), (-1, 'I')):
        P = [esp(p, s) for p in EJE_CU]; cl = [(i/5, p) for i, p in enumerate(P)]; us = np.linspace(0, 1, 14); m.pieza('Cuerno' + l, P[0], 'Cabeza'); r_ = lambda u: float(np.interp(u, (0, .15, .45, .75, .93, 1), (.056, .058, .050, .034, .017, .003)))
        pts = [curva(cl, u) for u in us]; m.tubo(pts, [r_(u)*(1 + .05*(i % 2)*(u < .6)) for i, u in enumerate(us)], lambda u, k, c, n: mz(mz(Q3, Q2, lim_(u*2.6)), mz(Q1, Q0, lim_((u - .5)*2.4)), lim_((u - .22)*2.2)) if u < .90 else Q3, 'Cuerno', n=9, arriba=Z, jit=.05)
        m.punta_c[l] = (pts[-1], uni(pts[-1] - pts[-3])); aro(m, P[0] + (P[1] - P[0])*.18, uni(P[1] - P[0]), .060, .013, lambda u, k, c, n: S1 if n[1] > 0 else S2, 'Metal', n=14, n2=6, arriba=Z)
        if s > 0:
            u0 = .50; a, d = curva(cl, u0), uni(curva(cl, u0 + .05) - curva(cl, u0 - .05)); [aro(m, a + d*h, d, r_(u0) + .004, .0055, S1, 'Metal', n=12, n2=5, arriba=Z) for h in (-.022, .022)]; m.tubo([a - d*.022, a + d*.022], [r_(u0) + .0055]*2, S2, 'Metal', n=10, arriba=Z, tapas=(False, False)); o = uni(np.cross(d, X)*1.0); o = o if o[2] > 0 else -o; [remache(m, a + d*h + o*(r_(u0) + .006), o, .008) for h in (-.010, .012)]
        else: p = curva(cl, .60); m.tubo([p + V(.018, .036, .034), p + V(.004, .008, .040), p + V(.012, -.020, .036), p + V(-.004, -.044, .034)], [.0012, .0030, .0030, .0010], Q3, 'Cuerno', n=4, jit=0)          # una trizadura

def melena(m):
    """Lana en rizos alrededor de la cara: el flequillo que se escapa del casco, las patillas y la nuca."""
    m.en('Cabeza')
    for s in (1, -1):
        for a, e_, r in ((64, 6, .036), (74, -10, .040), (66, -24, .038), (84, 8, .040), (90, -14, .044), (80, -32, .042), (102, -2, .046), (106, -24, .046), (118, -8, .046), (96, -44, .044), (62, -42, .036)): q = cara_(s*a, e_, -.006); rizo(m, q, CAB.normal(q), r, C2, C0 if (a + e_) % 4 else M2, giro_=a*.7 + e_, mano_=s)
        for a, e_, L in ((70, -46, .15), (86, -52, .17), (102, -48, .17), (118, -40, .16)): q = cara_(s*a, e_, -.012); m.mechon(q, uni(V(s*.35, -1, -.05)), L, .044, .024, C2, C1, arriba=CAB.normal(q), dobla=(-s*.2, 0, 0), mat='Pelo', jit=.05)
    m.pieza('Copete', cara_(0, 44, -.01), 'Cabeza')
    for i, (a, e_, r) in enumerate(((0, 36, .036), (17, 38, .032), (-17, 38, .032), (9, 27, .026), (-10, 27, .025))): q = cara_(a, e_, .000); rizo(m, q, uni(CAB.normal(q) + Z*.3), r, C1, M1 if i in (0, 3) else C0, giro_=i*1.9, mano_=(-1)**i, vueltas=1.35)

EJE_K = V(0, 1.300, .345); FARO = V(0, 1.590, .392)
def casco_p(a, f, k=0.0):
    """Superficie del casco: a = grados alrededor (0 al frente), f = 0 en el borde, 1 arriba."""
    g = math.radians(a); fr = .5 + .5*math.cos(g); y0 = 1.352 + .040*fr**2 - .045*(1 - fr)**2; e = f*math.pi/2; return V(math.sin(g)*(.222 + k)*math.cos(e)**.80, y0 + (1.500 + k - y0)*math.sin(e)**.95, .345 + math.cos(g)*(.196 + k)*math.cos(e)**.80)
def casco(m):
    m.pieza('Casco', V(0, 1.38, .345), 'Cabeza'); n_ = 32; A = [360*k/n_ for k in range(n_)]; fs = (0, .05, .14, .28, .43, .58, .73, .87, .97); P = np.array([[casco_p(a, f) for a in A] for f in fs]); malla(m, P, acero, 'Pintura', cv=True, ref=EJE_K, jit=.05); m.cara(P[-1][::-1] if Modelo._normal(P[-1])[1] < 0 else P[-1], Y, P1, 'Pintura'); Q = np.array([[casco_p(a, f, -.012) for a in A] for f in (0, .25, .55, .85)]); malla(m, Q, L3, 'Cuero', cv=True, ref=EJE_K, dentro=True); m.cara(Q[-1] if Modelo._normal(Q[-1])[1] < 0 else Q[-1][::-1], -Y, L3, 'Cuero')
    m.tubo([casco_p(a, 0, .002) for a in A + [360]], [.0115]*(n_ + 1), S3, 'Metal', n=6, tapas=(False, False)); f_ = lambda a, f, h=0.0: casco_p(a, f, h)
    for a in (28, -28): m.tubo([f_(a, f, .004) for f in np.linspace(.03, .97, 9)], [.010]*9, P3, 'Pintura', n=5, aplana=.6)          # costillas
    banda(m, [f_(a, .5, .006) for a in np.linspace(180, 180 + 1, 2)], [Y, Y], .001, .001, P3, 'Pintura') if False else None
    for a in range(12, 360, 24): p = f_(a, .10, .003); remache(m, p, p - EJE_K, .0088)
    G = np.array([[f_(a, f, .004) for a in np.linspace(-9, 9, 5)] for f in np.linspace(.20, .96, 9)]); pano(m, G, normales(G, EJE_K), .003, lambda c, n, u, v: Y1 if ruido(c, 24, 3) < .74 else S1, 'Pintura', borde=Y2)          # franja del comandante
    escribe(m, lambda x, y: (lambda q: q + uni(q - EJE_K)*.006)(f_(58 + x*330, .30 + y*3.4)), '08', .10, .036, .050, .0052, B0, 'Tela')
    # el faro
    m.pieza('Faro', FARO - V(0, .088, .02), 'Casco'); m.caja(FARO - V(0, .070, .035), X, Y, Z, (.028, .036, .030), S3, 'Metal', b=.3); c = FARO; m.loft([np.array([c + V(math.cos(a)*r, math.sin(a)*r, z) for a in (TAU*(j + .5)/14 for j in range(14))]) for z, r in ((-.058, .018), (-.050, .034), (-.020, .050), (.012, .054), (.020, .054), (.020, .046), (.004, .044))], lambda u, k, q, n: mz(P2, P1, lim_(.5 + .6*float(n[1]))) if u < .62 else S1, 'Pintura', (True, False)); [m.tubo([c + V(-.050, y, .024), c + V(0, y, .036), c + V(.050, y, .024)], [.0035]*3, S3, 'Metal', n=4) for y in (.016, -.016)]
    lente = lambda n, col, mat, k=1.0: (m.pieza(n, c, 'Faro'), m.loft([np.array([c + V(math.cos(a)*r*k, math.sin(a)*r*k, z) for a in (TAU*(j + .5)/14 for j in range(14))]) for z, r in ((.003, .046), (.014, .040), (.021, .022), (.023, .002))], col, mat, (False, True), jit=0))
    lente('FaroA', BLANCO, 'FxSol'); lente('FaroR', BLANCO, 'FxRojo', 1.03); m.piezas['FaroR']['escala'] = .002
    # el visor: baja como la mirilla de un tanque
    m.pieza('Visor', V(0, 1.352, .358), 'Casco'); v = lambda a, y, h=0.0: V(math.sin(math.radians(a))*(.234 + h), y, .345 + math.cos(math.radians(a))*(.215 + h)); az = np.linspace(-74, 74, 27)
    def lamina(y0, y1, a0, a1, col=acero): q = [a for a in np.linspace(a0, a1, max(3, int(abs(a1 - a0)/6) + 1))]; G = np.array([[v(a, y) for a in q] for y in (y0, y1)]); pano(m, G, normales(G, EJE_K), .012, col, 'Pintura', dorso=P3, borde=S2)
    lamina(1.318, 1.372, -74, 74); lamina(1.196, 1.252, -74, 74, lambda c, n, u=0, v_=0: franjas(c, uni(V(1, .75, 0)), .034)); lamina(1.252, 1.318, -9, 9); [lamina(1.252, 1.318, s*52, s*74) for s in (1, -1)]
    for y in (1.376, 1.316, 1.254, 1.192): m.tubo([v(a, y, .010) for a in az], [.0050]*27, S2, 'Metal', n=5)
    for s in (1, -1): p = v(s*76, 1.340, .010); disco(m, p, X*s + Z*.2, .030, .012, S1, 'Metal', n=12); remache(m, p + X*s*.012, X*s, .011, O1)
    [remache(m, v(a, y, .012), v(a, y) - V(0, y, .345), .0070) for y in (1.345, 1.224) for a in (-60, -30, 0, 30, 60)]


# ------------------------------------------------------------------------------ tronco: un barril con giba
TOR = Masa(elip((0, .670, -.025), (.232, .165, .195)), (elip((0, .810, .030), (.268, .190, .228)), .10), (elip((0, 1.010, .010), (.318, .215, .248)), .12), (elip((.235, 1.120, -.020), (.140, .115, .145)), .09), (elip((-.235, 1.120, -.020), (.140, .115, .145)), .09), (elip((0, 1.290, -.120), (.215, .262, .215)), .13))
def tor(y, az, sube_=0.0): return TOR.rayo(V(0, y, 0), rumbo(az, 0), .7, sube_)
TO = V(0, 1.06, -.06)
def tope(az, el, sube_=0.0): return TOR.desde(TO, az, el, sube_, .8)
VUELTA = [360*k/32 for k in range(32)]
ESC_C, ESC_N = V(0, 1.532, -.165), uni(V(0, .93, -.36))          # la escotilla
def tronco(m):
    m.pieza('Cadera', (0, .640, -.015), 'Bisonte'); P = np.array([[V(0, .500, -.01)]*32] + [[tor(y, a, .010 + .004*math.sin(math.radians(a*7))) for a in VUELTA] for y in (.525, .560, .610, .670, .735)]); P[1] = V(0, .525, -.01) + (P[1] - V(0, .525, -.01))*.80; malla(m, P, lona, 'Tela', cv=True, ref=(0, .64, 0))
    m.pieza('Cintura', (0, .775, 0), 'Cadera'); L_ = np.array([[tor(y, a, .012 + .004*math.sin(math.radians(a*6) + y*40)) for a in VUELTA] for y in (.690, .735, .785, .835, .880)]); pano(m, L_, normales(L_, (0, .78, 0), cv=True), .010, lona, cv=True, dorso=K4)
    m.pieza('Pecho', (0, .870, 0), 'Cintura'); m.pieza('Torax', (0, 1.02, .01), 'Pecho')
    # chaleco: lona gruesa, abierto por los brazos
    az = [a for a in np.linspace(0, 360, 37)]; Pn = np.array([[tor(y, a, .020 + .004*math.sin(math.radians(a*5) + i)) for a in az[:-1]] for i, y in enumerate((.840, .880, .930, .985, 1.040))]); pano(m, Pn, normales(Pn, (0, .94, 0), cv=True), .014, lona, cv=True, dorso=K4, borde=K3); m.tubo([p + uni(p - V(0, p[1], 0))*.008 for p in list(Pn[0]) + [Pn[0][0]]], [.012]*37, K3, 'Tela', n=5, tapas=(False, False))
    Pw = np.array([[tope(a, e_, .010 + .010*(ruido(V(a*.05, e_*.05, 0), 3, 2) - .5)) for a in VUELTA] for e_ in (-6, 4, 14, 25, 37, 50, 64, 78, 88)]); malla(m, Pw, lambda c, n, u, v: miel(c, n) if c[2] < -.02 else lana(c, n, 1), 'Pelo', cv=True, ref=TO, jit=.06)          # los hombros y la giba, de lana
    for s in (1, -1):                                                                  # tirantes del chaleco
        q = [tope(s*(20 + 12*u), 14 + 44*u, .034) for u in np.linspace(0, 1, 6)]; banda(m, q, [uni(p - TO) for p in q], .034, .009, K2, 'Tela'); [m.tubo([p + uni(np.cross(uni(p - TO), uni(q[-1] - q[0])))*w for p in q], [.0050]*6, K0, 'Tela', n=4) for w in (.030, -.030)]
        p = q[1]; n = uni(p - TO); d = uni(q[2] - q[0]); m.caja(p + n*.010, np.cross(d, n), d, n, (.042, .018, .007), O1, 'Oro', b=.35)
    plancha(m); lana_cuerpo(m); escotilla(m); bufanda(m); cinturon(m); rabo(m); antena(m)

def plancha(m):
    """La plancha del pecho, con su letrero, y los bolsillos del tejido."""
    c = tor(.955, 0, .040); n = Z; E = lambda x, y, h=0.0: V(x, .955 + y, c[2] - x*x*.75 - max(0, -y)*.12 + h); W_, H_ = .175, .085; R_ = [(-W_, -.4), (-W_, .4), (-W_*.80, 1), (W_*.80, 1), (W_, .4), (W_, -.4), (W_*.80, -1), (-W_*.80, -1)]
    xs = np.linspace(-1, 1, 9); G = np.array([[E(x*W_*(1 if abs(y) < .6 else .86), y*H_) for x in xs] for y in (-1, -.55, 0, .55, 1)]); pano(m, G, np.broadcast_to(Z, G.shape), .016, acero, 'Pintura', dorso=P3, borde=S2)
    [remache(m, E(sx*W_*.80, sy*H_*.78, .018), Z, .0095) for sx in (1, -1) for sy in (1, -1)]; m.caja(E(0, .012, .020), X, Y, Z, (.108, .036, .005), B0, 'Tela', b=.2); escribe(m, lambda x, y: E(x, .012 + y, .0275 + x*x*.75), 'MURO', .048, .038, .052, .0052, NEG); G = np.array([[E(x, y, .0175) for x in np.linspace(-.145, .145, 25)] for y in (-.066, -.040)]); pano(m, G, np.broadcast_to(Z, G.shape), .003, lambda c_, n_, u, v: franjas(c_, uni(V(1, 1, 0)), .024), 'Pintura', borde=Y2)
    m.tubo([E(-.150, .060, .020), E(-.120, .020, .021), E(-.135, -.010, .020)], [.0015, .0035, .0010], S0, 'Metal', n=4)          # un rasguño
    m.en('Cintura')
    for s in (1, -1):
        a = s*24; p = tor(.800, a, .032); o = uni(rumbo(a, -6)); t = uni(np.cross(Y, o)); u = np.cross(o, t); m.caja(p, t, u, o, (.058, .052, .022), K1, 'Tela', b=.4)
        if s > 0: m.caja(p + u*.032 + o*.016, t, u, o, (.062, .026, .012), K2, 'Tela', b=.4); m.gema(p + u*.020 + o*.030, o, .012, .006, O1, 'Oro', n=8)
        else: ovillo(m, p + u*.052 + o*.004, .046, R1); [m.tubo([p + u*.02 + t*x, p + u*.150 + t*(x*1.9) + o*.01], [.0050, .0042], S1 if x > 0 else O1, 'Metal', n=5) for x in (.018, -.022)]; [m.gema(p + u*.153 + t*(x*1.9) + o*.01, u, .0105, .010, R2, 'Goma', n=7) for x in (.018, -.022)]; m.caja(p - u*.014 + o*.020, t, u, o, (.060, .032, .006), K2, 'Tela', b=.3)
def ovillo(m, c, r, col, hebras=9):
    """Un ovillo de lana."""
    c = np.asarray(c, float); bola(m, c, r*.94, mz(col, R3 if col is R1 else C3, .35), 'Tela', n=11)
    for k in range(hebras): a, b = k*2.4, k*1.1; e = uni(V(math.cos(a)*math.sin(b), math.cos(b), math.sin(a)*math.sin(b))); aro(m, c + e*r*.22*math.sin(k*1.7), e, r*.98*math.cos(.22*math.sin(k*1.7)), r*.10, mz(col, B0, .22*(k % 3)), 'Tela', n=14, n2=4)

def lana_cuerpo(m):
    """La giba y los hombros: rizos grandes adelante y un manto de mechones color miel que cae por la espalda."""
    m.en('Torax'); r = np.random.default_rng(8)
    for e_, n_, d_ in ((8, 13, .5), (24, 12, 0), (40, 10, .5), (56, 8, 0)):
        for k in range(n_):
            a = -104 + 208*(k + d_*.5 + .25)/n_; q = tope(a, e_, .004); n = uni(TOR.normal(q)); R_ = .056 + .010*r.uniform(-1, 1)
            if e_ < 30 and abs(abs(a) - 26) < 11 or (abs(a) < 30 and e_ < 34): continue
            rizo(m, q, n, R_, C2 if k % 3 else C1, C0 if k % 2 else C1, giro_=r.uniform(0, 6), mano_=1 if a > 0 else -1, vueltas=1.2)
    for e_, n_, L in ((76, 7, .20), (62, 9, .22), (48, 10, .24), (34, 11, .25), (20, 11, .26), (7, 11, .26), (-4, 11, .22)):
        for k in range(n_):
            a = 100 + 160*(k + .5*(int(e_) % 2) + .25)/n_; q = tope(a, e_, -.012); n = uni(TOR.normal(q)); d = uni(-Y*1.0 + n*.42 + V(0, 0, -.10)); w = L*r.uniform(.88, 1.12)
            if np.linalg.norm(q - ESC_C) < .150: continue
            m.mechon(q, d, w, .054, .026, M2 if k % 3 else M3, M1 if (k + int(e_)) % 2 else M0, arriba=n, dobla=n*-.18, mat='Pelo', perfil=((0, .60), (.28, 1.0), (.62, .82), (.88, .46), (1, .06)), jit=.05)
    for a in np.linspace(-34, 34, 7): q = tor(1.05, a, .024); m.mechon(q, uni(V(a*.012, -.9, .5)), .11, .042, .022, C2, C1, arriba=Z, dobla=(0, -.2, -.2), mat='Pelo')          # pechera

def escotilla(m):
    """El puesto de mando de Bolita: un anillo de acero remachado en la giba, con su tapa."""
    c, n = ESC_C, ESC_N; S_, U_ = marco(n, Z); m.en('Torax'); an = lambda r, h: np.array([c + n*h + (S_*math.cos(a) + U_*math.sin(a))*r for a in (TAU*(j + .5)/20 for j in range(20))])
    m.loft([an(.150, -.050), an(.146, .000), an(.134, .016), an(.104, .018), an(.098, .006), an(.096, -.06)], lambda u, k, q, v: acero(q, v) if u < .55 else P3, 'Pintura', (False, False)); m.loft([an(.098, -.030), an(.010, -.032)], NEG, 'Tinta', (False, True)); [remache(m, c + n*.017 + (S_*math.cos(a) + U_*math.sin(a))*.119, n, .0085) for a in (TAU*k/10 for k in range(10))]
    h = c + n*.020 - U_*.128 if (U_ @ Z) > 0 else c + n*.020 + U_*.128; at = uni(h - c - n*.02); m.bis = dict(eje=uni(np.cross(n, at)), n=n, at=at); m.pieza('Tapa', h, 'Torax'); tc = h - at*.118; m.loft([np.array([tc + n*z + (S_*math.cos(a) + U_*math.sin(a))*r for a in (TAU*(j + .5)/18 for j in range(18))]) for z, r in ((.000, .100), (.004, .110), (.016, .110), (.022, .094), (.026, .040))], acero, 'Pintura'); aro(m, tc + n*.036, S_, .024, .0055, S1, 'Metal', n=10, n2=5, desde=0, hasta=1); m.tubo([h - S_*.04, h + S_*.04], [.012]*2, S2, 'Metal', n=7)
    m.loft([np.array([tc - n*.001 + (S_*x + U_*y)*k for x, y in ((math.cos(a), math.sin(a)) for a in (TAU*(j + .5)/18 for j in range(18)))]) for k in (.096, .010)], Y1, 'Pintura', (False, True)) if False else None

def bufanda(m):
    """Tejida a mano: punto a punto, coral con franjas crema. Una punta cuelga adelante."""
    m.en('Pecho'); cc = lambda u: B0 if (u*13) % 1.0 < .26 else R1
    for lay, (y0, dy, R_, w) in enumerate(((1.100, .055, .262, .046), (1.148, .050, .250, .040))):
        g = np.linspace(0, TAU, 40); pts = [V(math.sin(a)*R_*1.02, y0 + dy*(-math.cos(a)*.95) + (.02 if lay else 0), .075 + math.cos(a)*R_*(.98 if math.cos(a) > 0 else .40)) for a in g]; nn = [uni(p - V(0, p[1] - .02, .06)) for p in pts]; banda(m, pts, nn, w, .020, lambda u, k, c, n, l=lay: mz(cc(u + l*.04), R3, .0 if n @ uni(c - V(0, c[1], .06)) > .2 else .45), 'Tela', tapas=(False, False), jit=.05)
        for i in range(0, 39): a = (pts[i] + pts[i + 1])/2 + nn[i]*.020; d = uni(pts[i + 1] - pts[i]); u_ = np.cross(nn[i], d); [m.tubo([a + u_*(q + .010) - d*.010, a + u_*q + nn[i]*.003, a + u_*(q + .010) + d*.010], [.0024, .0046, .0024], mz(cc(i/39 + lay*.04), BLANCO, .25), 'Tela', n=4, jit=.03) for q in (-.026, 0, .022)]          # la uve del punto derecho
    p = V(-.115, 1.055, .322); m.gema(p, uni(V(-.2, -.2, 1)), .052, .034, R1, 'Tela', n=9); pa = 'Pecho'; q = p + V(-.008, -.022, .012)
    for i in range(3):
        d = uni(V(-.10, -1, .06 - .05*i)); L_ = .096; m.pieza(f'Bufanda{i}', q, pa); pa = f'Bufanda{i}'; c0, c1 = q - d*.008, q + d*(L_ + .006); banda(m, [c0, mz(c0, c1, .5), c1], [Z]*3, .050 + .004*i, .014, lambda u, k, c, n, i=i: (B0 if .30 < u < .62 else R1) if n[2] > -.3 else R2, 'Tela', jit=.05)
        for r_ in range(4): [m.tubo([q + d*(.014 + .023*r_ - .008) + X*(x + .009) + Z*.016, q + d*(.014 + .023*r_ + .004) + X*x + Z*.019, q + d*(.014 + .023*r_ - .008) + X*(x - .009) + Z*.016], [.0022, .0044, .0022], mz(B0 if .30 < (r_ + .6)/4 < .62 else R1, BLANCO, .25), 'Tela', n=4, jit=.03) for x in (-.034, -.012, .011, .034)]
        q = q + d*L_
    for x in np.linspace(-.050, .050, 7): m.tubo([q + X*x, q + X*x*1.1 - Y*.030, q + X*x*1.2 - Y*.058 + Z*.004], [.0060, .0055, .0075], B0 if int(x*100) % 2 else R1, 'Tela', n=5)

def cinturon(m):
    """Eslabones de oruga de un tanque de verdad, y lo que cuelga de ellos."""
    m.en('Cadera'); n_ = 22
    for k in range(n_):
        a = 360*(k + .5)/n_; p = tor(.700, a, .036); o = rumbo(a, 0); t = uni(np.cross(Y, o)); m.caja(p, t, Y, o, (.0330, .030, .012), S2 if k % 2 else S3, 'Metal', b=.35); m.caja(p + o*.012, t, Y, o, (.012, .024, .007), S1, 'Metal', b=.4); [m.caja(p + t*.032*q, t, Y, o, (.008, .010, .009), S4, 'Metal', b=.3) for q in (1, -1)]
    p = tor(.700, 0, .058); m.caja(p, X, Y, Z, (.062, .046, .010), Y1, 'Pintura', b=.35); m.caja(p + Z*.008, X, Y, Z, (.052, .036, .006), NEG, 'Tinta', b=.3); pezuna(m, lambda x, y: p + V(x, y - .002, .0165), .026, Y1)
    # faldar de placas a los costados
    for s in (1, -1):
        for i, (a, L_) in enumerate(((52, .150), (90, .165), (128, .150))):
            p = tor(.662, s*a, .040); o = rumbo(s*a, 0); t = uni(np.cross(Y, o)); d = uni(-Y + o*.16); m.pieza(f'Falda{"D" if s > 0 else "I"}{i}', p, 'Cadera'); G = np.array([[p + t*x*(.072 + .012*u) + d*L_*u + o*(.010 - .016*x*x) for x in (-1, -.5, 0, .5, 1)] for u in (0, .35, .75, 1.0)]); G[-1] = np.array([g + (-d*.022 if j in (0, 4) else 0) for j, g in enumerate(G[-1])]); pano(m, G, normales(G, p - o*.2), .011, acero, 'Pintura', dorso=P3, borde=S1)
            [remache(m, p + t*x + d*.022 + o*.024, o, .0080) for x in (.045, -.045)]
            if i == 1: G2 = np.array([[p + t*x*.082 + d*(L_*u) + o*(.0225 - .016*x*x) for x in np.linspace(-1, 1, 13)] for u in (.66, .86)]); pano(m, G2, normales(G2, p - o*.2), .002, lambda c, n, u, v, t=t: franjas(c, uni(t + Y), .024), 'Pintura', borde=Y2)
    # el bidoncito de mate, atrás a la izquierda, y la herramienta
    o = rumbo(-152, 0); t = uni(np.cross(Y, o)); p = tor(.650, -152, .085); m.pieza('Bidon', p + Y*.055, 'Cadera'); m.caja(p, t, Y, o, (.062, .072, .034), K2, 'Pintura', b=.45); m.caja(p + o*.030, t, Y, o, (.048, .054, .006), K1, 'Pintura', b=.35); escribe(m, lambda x, y: p + t*x + Y*y + o*.0375, 'MATE', .034, .020, .026, .0030, B0, 'Tela'); m.tubo([p + Y*.070 - t*.03, p + Y*.098 - t*.022, p + Y*.098 + t*.022, p + Y*.070 + t*.03], [.0070]*4, K3, 'Metal', n=5); m.gema(p + Y*.080 + t*.044, Y, .013, .012, O1, 'Oro', n=8)
    o = rumbo(152, 0); t = uni(np.cross(Y, o)); p = tor(.665, 152, .070); m.pieza('Llave', p + Y*.04, 'Cadera'); d = uni(-Y + t*.12); m.tubo([p + Y*.05, p + d*.13], [.0115, .0100], S1, 'Metal', n=6, aplana=.6); [m.caja(p + d*.15 + t*x, t, d, o, (.010, .026, .010), S1, 'Metal', b=.3) for x in (.020, -.020)]; m.caja(p + d*.132, t, d, o, (.030, .014, .010), S1, 'Metal', b=.3)

def pezuna(m, E, k, col, mat='Pintura', r=0.0):
    """La marca de la pezuña partida: el sello del Bisonte. E(x, y) da el lugar."""
    for s in (1, -1): Q = [(.10, -.95), (.62, -.80), (.92, -.20), (.80, .45), (.42, .98), (.14, .62), (.08, -.10)]; Q = Q if s > 0 else [(-x, y) for x, y in Q[::-1]]; P = np.array([E(x*k, y*k) for x, y in Q]); n = uni(np.cross(E(1, 0) - E(0, 0), E(0, 1) - E(0, 0))); m.loft([P - n*.004, P + n*.0016], col, mat, (False, True), jit=.04)

def rabo(m):
    p = V(0, .700, -.215); pa = 'Cadera'
    for i in range(4):
        d = uni(V(0, -1 - .5*i, -.95 + .28*i)); L_ = .085; m.pieza(f'Rabo{i}', p, pa); pa = f'Rabo{i}'; q = p + d*L_; m.tubo([p - d*.012, mz(p, q, .5), q + d*.004], [.024 - .004*i, .022 - .004*i, .019 - .004*i], lambda u, k, c, n: lana(c, n, 5, .1), 'Pelo', n=7)
        p = q
    [m.mechon(p - d*.01, uni(d + V(math.cos(a)*.45, 0, math.sin(a)*.45)), .125, .026, .016, C2, C3 if k % 2 else C1, arriba=V(math.cos(a), .2, math.sin(a)), mat='Pelo') for k, a in enumerate(TAU*j/6 for j in range(6))]; m.gema(p, d, .022, .016, R1, 'Tela', n=8)          # un moño de lana, también suyo

def antena(m):
    p = tope(-128, 36, .010); n = uni(V(-.12, 1, -.10)); m.en('Torax'); m.caja(p - Y*.01, X, Y, Z, (.034, .024, .034), P2, 'Pintura', b=.35); m.gema(p + Y*.018, Y, .020, .018, NEG, 'Goma', n=8); pa = 'Torax'; q = p + Y*.02
    for i, L_ in enumerate((.20, .20, .19)):
        m.pieza(f'Antena{i}', q, pa); pa = f'Antena{i}'; q2 = q + n*L_
        if i == 0: m.tubo([q + n*.016*k/2 + (X*math.cos(k*1.4) + Z*math.sin(k*1.4))*.011 for k in range(14)], [.0042]*14, S2, 'Metal', n=4)
        m.tubo([q, q2], [.0072 - .0014*i, .0060 - .0014*i], S3, 'Metal', n=5); q = q2
    m.gema(q, n, .012, .012, R1, 'Goma', n=8); m.pieza('Banderin', q - n*.022, 'Antena2'); a = q - n*.022; f = lambda u, w: a - Z*u*.215 + n*(-.052 + w*.052*(1 - u)) + X*.012*math.sin(u*7); G = np.array([[f(u, w) for u in np.linspace(0, .97, 8)] for w in (-1, 0, 1)]); pano(m, G, np.broadcast_to(X, G.shape), .0032, lambda c, n_, u, v: NEG if abs(v - .28) < .075 else Y1, 'Tela', borde=Y2)


# ------------------------------------------------------------------------------ brazos y manos
S_J, E_J, W_J = V(.352, 1.118, -.010), V(.478, .880, -.030), V(.500, .655, .095)
def brazos(m):
    m.brazo, m.mano = {}, {}
    for s, l in ((1, 'D'), (-1, 'I')):
        Ho, E0, W0 = esp(S_J, s), esp(E_J, s), esp(W_J, s); d = uni(E0 - Ho); d2 = uni(W0 - E0); m.brazo[l] = dict(S=Ho, E=E0, W=W0); o = uni(X*s - d*np.dot(X*s, d)); f = np.cross(d, o); f = f if f[2] > 0 else -f; eje = lambda A, D: (lambda c: c - A - D*float((c - A) @ D)); an = lambda A, B, t, w, h, a, b, n=18: np.array([mz(A, B, t) + (a*math.cos(g)*w + b*math.sin(g)*h)*(1 + .03*math.sin(g*5 + t*9)) for g in (TAU*j/n for j in range(n))])
        m.pieza('Brazo' + l, Ho, 'Pecho'); sec = [(-.42, .070, .074), (-.25, .110, .112), (-.02, .128, .126), (.22, .126, .122), (.48, .114, .112), (.78, .100, .100), (1.0, .090, .092), (1.10, .062, .064)]; malla(m, np.array([an(Ho, E0, t, w, h, o, f) for t, w, h in sec]), lambda c, n, u, v: lana(c, n, 2, .04), 'Pelo', cv=True, ref=eje(Ho, d), jit=.05)
        for k in range(16): t = .30 + .19*(k % 4) + .02*(k // 4); g = TAU*(k*.618); q = o*math.cos(g) + f*math.sin(g); r_ = float(np.interp(t, [z[0] for z in sec], [z[1] for z in sec])); rizo(m, mz(Ho, E0, t) + q*r_*.93, q, .042, C2, C0 if k % 3 else C1, giro_=k*1.3, mano_=s)
        hombrera(m, Ho, d, o, f, s, l)
        m.pieza('Antebrazo' + l, E0, 'Brazo' + l); o2 = uni(X*s - d2*np.dot(X*s, d2)); f2 = np.cross(d2, o2); f2 = f2 if f2[2] > 0 else -f2; sec = [(-.24, .058, .058), (-.08, .092, .092), (.16, .106, .104), (.42, .100, .098), (.66, .082, .080), (.86, .068, .066), (1.05, .062, .060)]; malla(m, np.array([an(E0, W0, t, w, h, o2, f2) for t, w, h in sec]), lambda c, n, u, v: lana(c, n, 6, .04), 'Pelo', cv=True, ref=eje(E0, d2), jit=.05)
        for k in range(12): t = .08 + .17*(k % 3); g = TAU*(k*.618 + .1); q = o2*math.cos(g) + f2*math.sin(g); rizo(m, mz(E0, W0, t) + q*.096, q, .038, C2, C0 if k % 3 else C1, giro_=k*1.7, mano_=-s)
        for k in range(11): g = TAU*(k + .5)/11; q = o2*math.cos(g) + f2*math.sin(g); m.mechon(mz(E0, W0, .46) + q*.086, uni(d2 + q*.42), .080, .032, .016, C2, C1 if k % 2 else M2, arriba=q, mat='Pelo')          # la manga de lana termina en flecos
        # muñequera de acero con remaches
        q = lambda t, r, h: np.array([mz(E0, W0, t) + (o2*math.cos(g) + f2*math.sin(g))*(r + h) for g in (TAU*(j + .5)/16 for j in range(16))]); m.loft([q(.70, .080, 0), q(.72, .080, .010), q(.97, .070, .012), q(1.0, .070, 0)], acero, 'Pintura', (False, False)); [aro(m, mz(E0, W0, t), d2, r, .0065, S1, 'Metal', n=16, n2=5, arriba=f2) for t, r in ((.72, .090), (.97, .082))]; [remache(m, mz(E0, W0, .845) + (o2*math.cos(g) + f2*math.sin(g))*.087, o2*math.cos(g) + f2*math.sin(g), .0090) for g in (TAU*j/7 for j in range(7))]
        mano(m, l, s, W0, d2)

def hombrera(m, Ho, d, o, f, s, l):
    """Tres láminas que se montan. La izquierda, franjas de cuidado; la derecha, su sello."""
    up = -d
    for i, (t0, t1, r0, r1) in enumerate(((.40, .72, .142, .134), (.14, .46, .154, .150), (-.20, .20, .138, .164))):
        G = np.array([[mz(Ho, Ho + d*.27, t) + (o*math.cos(g) + f*math.sin(g))*r + up*.02 for g in np.radians(np.linspace(-98, 98, 15))] for t, r in ((t0, r0), ((t0 + t1)/2, (r0 + r1)/2 + .004), (t1, r1))]); pano(m, G, normales(G, Ho + d*.1), .013, (lambda c, n, u, v: franjas(c, uni(V(0, 1, 1)), .045)) if (s < 0 and i == 2) else acero, 'Pintura', dorso=P3, borde=S1); m.tubo(list(G[-1] + normales(G, Ho + d*.1)[-1]*.007), [.0080]*15, S2, 'Metal', n=5); [remache(m, G[1][j] + uni(G[1][j] - mz(Ho, Ho + d*.27, (t0 + t1)/2))*.014, G[1][j] - mz(Ho, Ho + d*.27, (t0 + t1)/2), .0085) for j in (1, 13)]
    G = np.array([[Ho + up*(.055 + .060*math.sin(e_)) + (o*math.cos(g) + f*math.sin(g))*.138*math.cos(e_) + up*.018 for g in np.radians(np.linspace(-98, 98, 15))] for e_ in (0, .45, .85, 1.2)]); pano(m, G, normales(G, Ho), .012, acero, 'Pintura', dorso=P3, borde=S1)
    if s > 0: c = Ho + d*.030; pezuna(m, lambda x, y: c - d*(y) + (o*math.cos(x/.16 + .30) + f*math.sin(x/.16 + .30))*.1800, .048, B0, 'Tela')

def mano(m, l, s, W0, f0):
    """Tres dedos con punta de pezuña y guante de cuero con nudillos de acero."""
    p0 = uni(-X*s - f0*np.dot(-X*s, f0)); t0 = np.cross(f0, p0); t0 = t0 if t0[2] > 0 else -t0; at = lambda f, t, p=0.0: W0 + f0*f + t0*t + p0*p; m.pieza('Mano' + l, W0, 'Antebrazo' + l)
    m.loft([biselada(at(f, t), t0, -p0, w, h, .55) for f, t, w, h in ((-.025, 0, .052, .050), (.012, .001, .062, .052), (.052, .001, .074, .050), (.088, 0, .076, .043), (.108, 0, .064, .030))], lambda u, k, c, n: L1 if float(n @ p0) < -.4 else L2, 'Cuero', jit=.05); aro(m, at(-.014, 0), f0, .057, .013, L3, 'Cuero', n=16, n2=5, arriba=t0)
    G = np.array([[at(f, x*w, -.0480 - .008*(1 - x*x)) for x in (-1, -.5, 0, .5, 1)] for f, w in ((.030, .048), (.058, .060), (.092, .062))]); pano(m, G, normales(G, at(.06, 0, .06)), .010, acero, 'Pintura', borde=S1); [m.gema(at(.090, x, -.062), uni(-p0 + f0*.2), .0165, .0130, S1, 'Metal', n=6) for x in (-.036, 0, .036)]; m.gema(at(.055, 0, .0480), p0, .032, .006, H1, 'Goma', n=8); D = []
    for i, (b, dr, La, Lb, r) in enumerate(((at(.024, .058, .010), uni(f0*.62 + t0*.78 + p0*.14), .050, .046, .0285), (at(.100, .036, 0), uni(f0 + t0*.14), .052, .050, .0315), (at(.100, -.036, 0), uni(f0 - t0*.14), .050, .048, .0305))):
        a, c = f'Dedo{l}{i}a', f'Dedo{l}{i}b'; lado = uni(np.cross(dr, p0)); m.pieza(a, b, 'Mano' + l); e = b + dr*La; g = e + dr*Lb; pel = lambda u, k, q, n: lana(q, n, 6, .1)
        m.loft([ovalo(b - dr*.020, lado, p0, r*.94, r*.94, n=9), ovalo(b + dr*La*.30, lado, p0, r*1.06, r*1.02, n=9), ovalo(b + dr*La*.60, lado, p0, r*1.10, r*1.06, n=9)], lambda u, k, q, n: L1 if float(n @ p0) < 0 else L2, 'Cuero', jit=.03); m.loft([ovalo(b + dr*La*.4, lado, p0, r*.90, r*.90, n=9), ovalo(e - dr*.003, lado, p0, r*.94, r*.94, n=9), ovalo(e + dr*.010, lado, p0, r*.62, r*.62, n=9)], pel, 'Pelo')
        m.pieza(c, e, a); m.loft([ovalo(e - dr*.010, lado, p0, r*.62, r*.62, n=9), ovalo(e + dr*.004, lado, p0, r*.96, r*.96, n=9), ovalo(e + dr*Lb*.30, lado, p0, r*1.02, r*1.00, n=9)], pel, 'Pelo', jit=.03); m.loft([ovalo(e + dr*Lb*.24, lado, p0, r*1.08, r*1.06, n=9), ovalo(e + dr*Lb*.60, lado, p0, r*1.12, r*1.08, n=9), ovalo(g - dr*.004, lado, p0, r*.96, r*.80, n=9), ovalo(g + dr*.004, lado, p0, r*.70, r*.50, n=9)], lambda u, k, q, n: mz(Q3, Q2, lim_(.25 + .6*float(n @ -p0))), 'Cuerno', jit=.04)
        ej = uni(np.cross(dr, p0)); ej = uni(np.cross(dr, uni(p0*.75 - t0*.55 + f0*.15))) if i == 0 else ej; D.append((a, c, ej, i, float(np.sign(np.dot(np.cross(ej, dr), p0)))))
    m.mano[l] = dict(f=f0, p=p0, t=t0, c=at(.080, 0, .036), dedos=D, s=s)

# ------------------------------------------------------------------------------ piernas cortas, rodilleras y pezuñas herradas
H_J, K_J, A_J = V(.140, .605, -.012), V(.186, .372, .048), V(.190, .148, -.012); GPIE = 13.0
def piernas(m):
    m.pata = {}
    for s, l in ((1, 'D'), (-1, 'I')):
        H, K, A = esp(H_J, s), esp(K_J, s), esp(A_J, s); m.pata[l] = dict(H=H, K=K, A=A); d = uni(K - H); o = uni(X*s - d*np.dot(X*s, d)); f = np.cross(d, o); f = f if f[2] > 0 else -f; eje = lambda A_, D: (lambda c: c - A_ - D*float((c - A_) @ D)); ar = lambda g, t: 1 + .035*math.sin(g*5 + t*9 + s) + .02*math.sin(g*9 - t*13)
        an = lambda A_, B_, t, w, a, b, o_, f_, n=20: np.array([mz(A_, B_, t) + (o_*math.cos(g)*w + f_*math.sin(g)*(a if math.sin(g) > 0 else b))*ar(g, t) for g in (TAU*j/n for j in range(n))])
        m.pieza('Muslo' + l, H, 'Cadera'); sec = [(-.30, .072, .076, .080), (-.12, .118, .122, .128), (.10, .138, .140, .146), (.34, .138, .138, .138), (.60, .124, .126, .120), (.86, .108, .110, .104), (1.06, .090, .092, .090)]; malla(m, np.array([an(H, K, t, w, a, b, o, f) for t, w, a, b in sec]), lona, 'Tela', cv=True, ref=eje(H, d), jit=.05); m.loft([ovalo(mz(H, K, t), o, f, .088, .090, n=16) for t in (1.055, 1.065)], K3, 'Tela')
        q = mz(H, K, .52) + o*.134; m.caja(q, f, d, o, (.046, .054, .018), K1, 'Tela', b=.4); m.caja(q - d*.030 + o*.010, f, d, o, (.050, .024, .015), K2, 'Tela', b=.4); m.gema(q - d*.020 + o*.027, o, .011, .006, O1, 'Oro', n=8)
        if s < 0: parche_lana(m, mz(H, K, .42), d, o, f)
        m.pieza('Pierna' + l, K, 'Muslo' + l); d2 = uni(A - K); o2 = uni(X*s - d2*np.dot(X*s, d2)); f2 = np.cross(d2, o2); f2 = f2 if f2[2] > 0 else -f2; sec = [(-.22, .062, .062, .062), (-.05, .090, .092, .092), (.14, .100, .098, .104), (.40, .098, .092, .104), (.70, .080, .078, .084), (1.02, .070, .070, .072)]; malla(m, np.array([an(K, A, t, w, a, b, o2, f2) for t, w, a, b in sec]), lona, 'Tela', cv=True, ref=eje(K, d2), jit=.05); m.loft([ovalo(mz(K, A, t), o2, f2, .062, .062, n=16) for t in (-.225, -.22)], K3, 'Tela')
        # rodillera: cúpula de acero con un remache grande
        c = K + f2*.030; G = np.array([[c + (o2*math.sin(a)*.094 + f2*math.cos(a)*.088)*math.cos(e_) - d2*.094*math.sin(e_) for a in np.radians(np.linspace(-70, 70, 11))] for e_ in np.radians((-58, -32, -8, 16, 40, 62))]); N = normales(G, c - f2*.05); pano(m, G, N, .012, acero, 'Pintura', dorso=P3, borde=S1); p = c + f2*.102; m.gema(p, f2, .026, .013, Y1, 'Pintura', n=8); remache(m, p + f2*.012, f2, .012); [m.tubo([mz(K, A, t) + o2*math.cos(g)*.104 + f2*math.sin(g)*.104 for g in np.linspace(.6, TAU - 3.75 + 6.28*.5 + 2.9, 15)], [.0075]*15, L2, 'Cuero', n=5, tapas=(False, False), aplana=.6) for t in (.12,)]
        # canillera
        G = np.array([[mz(K, A, t) + (o2*math.sin(a)*w + f2*math.cos(a)*w*1.02) for a in np.radians(np.linspace(-82, 82, 11))] for t, w in ((.44, .110), (.62, .106), (.82, .098), (1.0, .104), (1.12, .116))]); N = normales(G, mz(K, A, .7) - f2*.03); pano(m, G, N, .013, acero, 'Pintura', dorso=P3, borde=S1); m.tubo([p_ + n_*.012 for p_, n_ in zip(G[:, 5], N[:, 5])], [.0095]*5, S2, 'Metal', n=5); [remache(m, G[i][j] + N[i][j]*.014, N[i][j], .0080) for i in (0, 3) for j in (2, 8)]
        for k in range(9): g = TAU*(k + .5)/9; q = o2*math.cos(g) + f2*math.sin(g); m.mechon(mz(K, A, .80) + q*.066, uni(d2 + q*.62), .105, .036, .018, C2, C1 if k % 2 else M2, arriba=q, dobla=d2*.3, mat='Pelo') if (q @ f2) < .75 else None          # flecos sobre la pezuña
        pie(m, l, s, A)

def parche_lana(m, c, d, o, f):
    """Un cuadrado tejido, para tapar un hoyo: con una flor."""
    q = lambda x, y, h: c + d*y + (f*math.cos(x) + o*math.sin(x))*(.139 + h); G = np.array([[q(x, y, 0) for x in np.linspace(-.42, .42, 6)] for y in np.linspace(-.052, .052, 6)]); pano(m, G, normales(G, c), .009, lambda c_, n, u, v: R1 if (int(u*5) + int(v*5)) % 2 else B0, 'Tela', borde=R2); e = q(0, 0, .010); n = f; S_, U_ = marco(n)
    [m.gema(e + (S_*math.cos(a) + U_*math.sin(a))*.018, n, .013, .006, Y0, 'Tela', n=7) for a in (TAU*k/5 for k in range(5))]; m.gema(e + n*.003, n, .010, .007, R2, 'Tela', n=7)

def pie(m, l, s, A):
    """Pezuña partida, ancha, con herradura de acero."""
    a = math.radians(s*GPIE); F, La = V(math.sin(a), 0, math.cos(a)), V(math.cos(a), 0, -math.sin(a)); at = lambda f, w, y: V(A[0], 0, A[2]) + F*f + La*w*s + Y*y; m.pata[l].update(F=F, La=La); m.pieza('Pie' + l, A, 'Pierna' + l); cu = lambda u, k, c, n: mz(Q3, Q2, lim_(.35 + .6*float(n[1])))
    m.loft([ovalo(at(f, 0, y), La, Y, w, h1, h2, n=14, p=2.6) for f, y, w, h1, h2 in ((-.092, .070, .040, .040, .050), (-.080, .078, .070, .064, .066), (-.030, .086, .086, .074, .076), (.030, .080, .088, .066, .070), (.072, .074, .088, .052, .064))], lambda u, k, c, n: lana(c, n, 7) if c[1] > .098 else cu(u, k, c, n), 'Cuerno', jit=.05)
    an = lambda f: float(np.interp(f, (-.104, -.080, -.03, .03, .09, .14, .18, .205), (.030, .070, .086, .090, .096, .094, .076, .034)))
    def su(y, k, f0, f1): t = np.linspace(0, 1, 9); R = [(f0 + (f1 - f0)*q, an(f0 + (f1 - f0)*q)) for q in t]; return np.array([at(f, w*k, y) for f, w in R + [(f, -w) for f, w in R[::-1]]])
    m.loft([su(.002, .97, -.104, .088), su(.006, 1.0, -.104, .090), su(.022, 1.0, -.104, .090), su(.026, .96, -.102, .088)], lambda u, k, c, n: S3 if n[1] < -.5 else S1, 'Metal', jit=.05)
    b = at(.080, 0, .040); m.pieza('Punta' + l, b, 'Pie' + l)
    for g in (1, -1):          # las dos uñas
        c = lambda f, y, w, h1, h2: ovalo(at(f, g*(.0480 - .10*max(0, f - .13)**1.0*.35), y), La, Y, w, h1, h2, n=11, p=2.8); m.loft([c(.066, .072, .040, .050, .062), c(.110, .070, .046, .050, .060), (c(.155, .060, .043, .044, .050)), c(.188, .050, .032, .030, .038), c(.204, .042, .014, .014, .020)], cu, 'Cuerno', jit=.05)
    m.loft([su(.002, .97, .084, .200), su(.006, 1.0, .082, .206), su(.022, 1.0, .082, .206), su(.026, .96, .084, .202)], lambda u, k, c, n: S3 if n[1] < -.5 else S1, 'Metal', jit=.05); [m.gema(at(f, g*w, .0275), Y, .0065, .003, S0, 'Metal', n=6) for g in (1, -1) for f, w in ((.112, .087), (.160, .078))]


# ------------------------------------------------------------------------------ el escudo: una puerta de tanque
EW, EH, ECU = .400, .610, .34          # medio ancho, medio alto y cuánto se curva
def esc_p(x, y, h=0.0): n = uni(V(2*ECU*x, 0, 1)); return V(x, y, -ECU*x*x) + n*h
def escudo(m):
    """Origen = la manilla. Mira a +z. Por delante, el sello y las franjas; por detrás, lo que solo ve él."""
    m.pieza('Escudo', V(0, 0, 0), 'Bisonte', .002); co = lambda y: EW*(1 - .30*lim_((abs(y) - .44)/.17)**1.3); ys = (-EH, -.575, -.50, -.40, -.27, -.14, 0, .14, .27, .36, .45, .53, .585, EH); us = np.linspace(-1, 1, 15); MI = (.355, .440, .235)          # la mirilla: y0, y1, medio ancho
    G = np.array([[esc_p(u*co(y), y) for u in us] for y in ys]); N = np.array([[uni(V(2*ECU*p[0], 0, 1)) for p in f] for f in G]); O = G + N*.030; hueco = lambda c: MI[0] < c[1] < MI[1] + .012 and abs(c[0]) < MI[2]
    def col(c, n, u=0, v=0): return franjas(c, uni(V(1, 1, 0)), .062) if c[1] < -.475 else acero(c*np.array([.8, .8, 1]), n)
    for M_, sg, cc in ((O, 1, col), (G, -1, lambda c, n, u=0, v=0: mz(P3, P2, .5 + .4*ruido(c, 9, 2)))): malla(m, M_, cc, 'Pintura', ref=(lambda c, sg=sg: Z*sg), si=lambda c, u, v: not hueco(c), jit=.045)
    bor = [(u*co(-EH), -EH) for u in us] + [(co(y), y) for y in ys[1:-1]] + [(u*co(EH), EH) for u in us[::-1]] + [(-co(y), y) for y in ys[1:-1][::-1]]; m.tubo([esc_p(x, y, .015) for x, y in bor + [bor[0], bor[1]]], [.024]*(len(bor) + 2), lambda u, k, c, n: S1 if ruido(c, 17, 4) > .42 else S2, 'Metal', n=6, tapas=(False, False))
    # mirilla con vidrio y marco
    f = [(x, y) for x, y in ((-MI[2], MI[0]), (0, MI[0]), (MI[2], MI[0]), (MI[2], MI[1]), (0, MI[1]), (-MI[2], MI[1]))]; m.tubo([esc_p(x, y, .030) for x, y in f + [f[0]]], [.0165]*7, S2, 'Metal', n=6, tapas=(False, False)); Gv = np.array([[esc_p(x, y, .012) for x in np.linspace(-MI[2], MI[2], 9)] for y in (MI[0], MI[1])]); [malla(m, Gv, lambda c, n, u, v: rgb('#bfe9f5') if (v*3.1 + u*.5) % 1 < .22 else rgb('#7fc4d8'), 'Vidrio', ref=(lambda c, sg=sg: Z*sg)) for sg in (1, -1)]; [m.tubo([esc_p(x, MI[0], .034), esc_p(x, MI[1], .034)], [.0075]*2, S3, 'Metal', n=5) for x in (-.08, .08)]
    for y in (.30, -.455): m.tubo([esc_p(u*co(y)*.96, y, .034) for u in np.linspace(-1, 1, 13)], [.0155]*13, P3, 'Pintura', n=5, aplana=.7)          # refuerzos
    [remache(m, esc_p(u*co(y)*.96, y + dy, .034), Z, .0125) for y, dy in ((.30, .0), (-.455, 0)) for u in (-.94, -.6, -.3, .3, .6, .94)]; [remache(m, esc_p(s*co(y)*.90, y, .032), Z, .0125) for s in (1, -1) for y in (-.32, -.16, 0, .16)]; [remache(m, esc_p(x, .535, .032), Z, .0125) for x in (-.2, 0, .2)]
    ci = lambda r, h, n_=30: np.array([esc_p(math.cos(a)*r, -.080 + math.sin(a)*r, h) for a in (TAU*(k + .5)/n_ for k in range(n_))]); m.loft([ci(.205, .024), ci(.205, .037), ci(.186, .038)], B0, 'Tela', (False, False), jit=.04); m.loft([ci(.176, .024), ci(.176, .035), ci(.08, .036), ci(.004, .036)], [R2, R1, R1], 'Tela', (False, True), jit=.06); pezuna(m, lambda x, y: esc_p(x, -.080 + y, .0385), .118, B0, 'Tela')          # el sello
    # abolladuras, rasguños y un parche soldado
    for x0, y0, x1, y1 in ((-.33, .22, -.22, .10), (-.30, .25, -.18, .14), (.24, -.36, .34, -.27), (.29, .08, .35, .20), (-.12, -.40, -.02, -.34)): m.tubo([esc_p(x0, y0, .031), esc_p((x0 + x1)/2, (y0 + y1)/2 + .006, .032), esc_p(x1, y1, .031)], [.0015, .0050, .0010], S0, 'Metal', n=4, jit=0)
    G2 = np.array([[esc_p(x, y, .030) for x in np.linspace(.215, .340, 4)] for y in np.linspace(.105, .235, 4)]); pano(m, G2, np.broadcast_to(Z, G2.shape), .010, lambda c, n, u, v: mz(P2, S2, .4), 'Metal', borde=S1); [remache(m, esc_p(x, y, .041), Z, .009) for x in (.23, .325) for y in (.12, .22)]
    firmas(m)
    # por detrás: manilla, antebrazo, la foto y el dibujo de Bolita
    m.tubo([esc_p(0, .10, -.002), V(0, .085, -.050), V(0, 0, -.062), V(0, -.085, -.050), esc_p(0, -.10, -.002)], [.016, .017, .0185, .017, .016], [S2, L1, L1, S2], 'Cuero', n=8, arriba=X); banda(m, [esc_p(x, .02, -.004 - .085*math.cos(x/.17*math.pi/2)) + X*.17 for x in np.linspace(-.12, .12, 7)] if False else [V(.20, y, -.03 - .075*math.cos(y/.10*math.pi/2)) for y in np.linspace(-.10, .10, 7)], [V(0, y*3, -1) for y in np.linspace(-.1, .1, 7)], .030, .006, L2, 'Cuero')
    q = lambda x, y, h=0.0: esc_p(x, y, -.004 - h)
    papel = lambda x, y, w, h, col, g: m.caja(q(x, y, .002), uni(V(-1, g, 0)), uni(V(g, 1, 0)), -Z, (w, h, .003), col, 'Tela', b=.05)
    papel(-.21, .16, .082, .064, B0, .10); m.caja(q(-.21, .162, .005), uni(V(-1, .1, 0)), uni(V(.1, 1, 0)), -Z, (.072, .048, .002), rgb('#a9d6ee'), 'Tela', b=.05); [m.gema(q(-.21 + dx, .150 + dy, .008), -Z, r_, .004, c_, 'Tela', n=9) for dx, dy, r_, c_ in ((.035, .004, .024, rgb('#e79a48')), (.006, -.002, .020, rgb('#8a6a4a')), (-.020, -.006, .018, rgb('#5a5070')), (-.046, .008, .030, C1))]          # el pelotón completo
    papel(.215, .235, .066, .080, B0, -.08); G3 = [(0, -.03, .034, C1), (0, .018, .024, C1), (.026, .034, .008, Q0), (-.026, .034, .008, Q0)]; [m.gema(q(.215 + dx, .235 + dy, .006), -Z, r_, .003, c_, 'Tela', n=8) for dx, dy, r_, c_ in G3]; m.gema(q(.215, .235 + .052, .006), -Z, .013, .003, A1, 'Tela', n=8); [m.gema(q(x, y, .007), -Z, .009, .005, R1, 'Goma', n=6) for x, y in ((-.21, .215), (.215, .305))]
def firmas(m):
    """Cada soldado del pelotón firmó el escudo: los tajos del lince, el ala del halcón, la margarita del zorrillo, el pollito y la patita de Bolita."""
    E = lambda x, y, h=0.0: esc_p(x, y, .0335 + h)
    for i in range(3): x = -.300 + .030*i; m.tubo([E(x + .018, .118), E(x + .004, .070), E(x - .012, .010 + .008*i)], [.0015, .0070, .0010], rgb('#ff5a4a'), 'Tela', n=4, jit=0)
    for i in range(4): m.tubo([E(.250, -.180 - .004*i), E(.290 + .012*i, -.150 - .022*i), E(.350 - .010*i, -.140 - .034*i)], [.0060, .0065, .0010], rgb('#8fc7ff'), 'Tela', n=4, jit=0)
    c = (-.292, -.235); [m.gema(E(c[0] + math.cos(a)*.024, c[1] + math.sin(a)*.024, .001), Z, .0145, .004, W_, 'Tela', n=7) for a, W_ in ((TAU*k/7, B0) for k in range(7))]; m.gema(E(*c, .003), Z, .0135, .005, Y1, 'Tela', n=8)
    c = (.300, .020); m.gema(E(*c), Z, .026, .006, Y0, 'Tela', n=10); m.gema(E(c[0], c[1] + .020, .001), Z, .022, .005, B0, 'Tela', n=8, aplana=.6); m.gema(E(c[0], c[1] - .004, .005), Z, .007, .004, R1, 'Tela', n=5); [m.gema(E(c[0] + s*.010, c[1] + .006, .005), Z, .0036, .002, NEGRO, 'Tinta', n=5) for s in (1, -1)]
    c = (-.290, -.375); m.gema(E(*c), Z, .017, .004, A1, 'Tela', n=8); [m.gema(E(c[0] + math.cos(a)*.026, c[1] + math.sin(a)*.026), Z, .0080, .003, A1, 'Tela', n=6) for a in (.7, 1.25, 1.9, 2.45)]
    escribe(m, lambda x, y: E(.262 + x, -.395 + y, .001), 'FRAGIL', .036, .020, .0265, .0030, B0, 'Tela')          # alguien le hizo una broma
    m.tubo([E(.262 - .0140, -.395 + .0232, .001), E(.262 - .0085, -.395 + .0310, .001)], [.0030]*2, B0, 'Tela', n=4, jit=0)          # la tilde de FRÁGIL


# ------------------------------------------------------------------------------ Bolita, el quirquincho comandante
def bolita(m):
    """Se modela parado, con el poto en y = 0; asoma de la escotilla de la guata para arriba. Mide un poco más que un puño del bisonte."""
    m.pieza('Bolita', V(0, 0, 0), 'Bisonte'); m.pieza('BoCuerpo', V(0, .03, 0), 'Bolita'); piel = lambda u, k, c, n: mz(A1, A0, lim_(.55 + .5*float(n[1]))); con = lambda c, n: mz(L1, M0, lim_(.35 + .6*float(n[1]))) 
    bola(m, V(0, .072, .006), (.062, .074, .056), lambda u, k, c, n: B0 if n[2] > .55 else piel(u, k, c, n), 'Pelo', n=13)
    # el caparazón: escudo de atrás, cinco bandas y escudo de los hombros, que lo abrazan hasta adelante
    def concha(y0, y1, w0, w1, A_, filas, col, borde=Z0):
        G = np.array([[V(math.sin(a)*w, mz(y0, y1, u) - .012*math.cos(a), -.002 - math.cos(a + math.pi)*-w*1.0) for a in np.radians(np.linspace(-A_, A_, 17))] for u, w in ((q, mz(w0, w1, q) + .003*math.sin(math.pi*q)) for q in np.linspace(0, 1, filas))]); G[..., 2] = -.002 - np.abs(np.cos(np.radians(np.linspace(-A_, A_, 17))))*np.sign(np.cos(np.radians(np.linspace(-A_, A_, 17))))*np.array([mz(w0, w1, q) for q in np.linspace(0, 1, filas)])[:, None]; pano(m, G, normales(G, (0, (y0 + y1)/2, 0)), .0085, col, 'Cuero', dorso=A2, borde=borde, jit=.04); return G
    esca = lambda k_: (lambda c, n, u, v: mz(mz(Z2, Z1, lim_(.25 + .7*float(n[1]))), Z0, .35*((int(v*k_) + int(u*3)) % 2)))
    concha(.004, .040, .066, .080, 128, 3, esca(16))
    for i in range(4): y = .036 + .021*i; concha(y, y + .025, .0845 - .0012*i, .0790 - .0012*i, 132, 2, lambda c, n, u, v, i=i: mz(Z3 if u < .30 else (Z1 if i % 2 else Z2), Z0, .42*(int(v*16) % 2)*(u > .3)))
    G = concha(.118, .166, .0820, .0600, 128, 4, esca(14)); [m.gema(G[j][k] + uni(G[j][k] - V(0, .10, 0))*.009, uni(G[j][k] - V(0, .10, 0)), .0092, .0050, Z0 if (j + k) % 2 else Z1, 'Cuero', n=6) for j in (1, 2) for k in range(1 + j % 2, 16, 2)]
    [m.mechon(V(x, .045 + .02*j, .056), uni(V(x*4, -.5, 1)), .022, .006, .003, B1, B0, arriba=Y, mat='Pelo') for j in range(2) for x in (-.018, .002, .020)]
    for s, l in ((1, 'D'), (-1, 'I')): p = V(s*.054, .102, .022); m.pieza('BoBrazo' + l, p, 'BoCuerpo'); q = p + V(s*.024, -.030, .020); m.tubo([p, q, q + V(-s*.004, -.018, .016)], [.0165, .0145, .0125], piel, 'Pelo', n=7); [m.mechon(q + V(-s*.004 + .006*k, -.024, .022), uni(V(.2*k, -.7, .8)), .020, .0050, .0040, Q1, Q0, arriba=Y, mat='Cuerno') for k in (-1, 0, 1)]
    m.pieza('BoCabeza', V(0, .140, .010), 'BoCuerpo'); c = V(0, .182, .020); CA = Masa(elip(c, (.052, .046, .050)), (cono(c + V(0, -.008, .030), c + V(0, -.024, .118), .029, .0125), .02)); P = np.array([[CA.desde(c, a, e_, 0, .2) for a in (0, 9, 20, 34, 50, 70, 95, 125, 155, 180, 205, 235, 265, 290, 310, 326, 340, 351)] for e_ in (-88, -62, -40, -22, -8, 6, 22, 42, 66, 88)]); malla(m, P, lambda q, n, u, v: B0 if n[1] < -.45 else mz(A1, A0, lim_(.55 + .5*float(n[1]))), 'Pelo', cv=True, ref=c, jit=.04)
    m.gema(c + V(0, -.021, .131), Z, .0105, .009, H1, 'Goma', n=8); m.gema(c + V(-.003, -.016, .138), uni(V(-.3, .6, .7)), .0030, .001, BLANCO, 'Brillo', n=5); m.tubo([c + V(x, -.0335 - .004*(1 - (x/.014)**2), .092 - abs(x)*1.5) for x in (-.014, -.007, 0, .007, .014)], [.0010, .0022, .0024, .0022, .0010], H2, 'Tinta', n=4)
    for s, l in ((1, 'D'), (-1, 'I')):
        e = c + V(s*.0270, .008, .0405); d = uni(V(s*.50, .10, 1)); m.pieza('BoOjo' + l, e, 'BoCabeza'); m.gema(e, d, .0165, .0060, ESCL, 'Ojo', n=12); m.gema(e + d*.0050, d, .0112, .0030, NEGRO, 'Tinta', n=11); m.gema(e + d*.0080 + V(-.0036, .0042, 0), d, .0040, .0016, BLANCO, 'Brillo', n=6)
        m.pieza('BoFeliz' + l, e, 'BoCabeza', .002); S_ = np.cross(Y, d); m.gema(e, d, .0165, .0055, A1, 'Pelo', n=12); m.tubo([e + d*.0070 + S_*x*.0115 + Y*(.0070*math.cos(x*1.4) - .003) for x in (-1, -.5, 0, .5, 1)], [.0014, .0030, .0034, .0030, .0014], H2, 'Tinta', n=4)
        b = c + V(s*.034, .036, -.010); up = uni(V(s*.62, 1, -.12)); fr = uni(V(s*.2, 0, 1)); fr = uni(fr - up*(fr @ up)); la = np.cross(up, fr); m.pieza('BoOreja' + l, b, 'BoCabeza'); G = np.array([[b + up*.062*f + la*math.sin(g)*w - fr*math.cos(g)*w*.45 for g in np.radians(np.linspace(-95, 95, 7))] for f, w in ((-.08, .010), (.18, .0165), (.50, .0195), (.80, .0160), (.94, .009), (1.0, .003))]); pano(m, G, normales(G, b + up*.03 + fr*.02), .0040, lambda c_, n, u, v: A1, 'Pelo', dorso=rgb('#ffb7b0'), borde=A2)
    # el casco es suyo de nacimiento: la placa de la frente, en escamas, que baja entre los ojos. Encima, las antiparras
    k = c + V(0, .020, -.007); m.pieza('BoCasco', k, 'BoCabeza'); G = np.array([[k + V(math.sin(a)*.0585*math.cos(e_), .046*math.sin(e_), math.cos(a)*.057*math.cos(e_)) for a in (TAU*j/16 for j in range(16))] for e_ in np.radians((6, 24, 46, 68, 86))]); pano(m, G, normales(G, k, cv=True), .0065, lambda c_, n, u, v: mz(Z2 if (int(v*16) + int(u*4)) % 2 else Z1, Z0, .35*lim_(float(n[1]))), 'Cuero', cv=True, dorso=A2, borde=Z0)
    q_ = lambda x, z: CA.rayo(c + V(x, -.004 - .17*max(0, z - .03), z), Y, .09, .0012); G = np.array([[q_(x*w, z) for x in (-1, -.5, 0, .5, 1)] for z, w in ((.044, .020), (.062, .0165), (.082, .0125), (.100, .008))]); pano(m, G, normales(G, c + V(0, -.03, .06)), .0045, lambda c_, n, u, v: Z1 if (int(u*3) + int(v*4)) % 2 else Z2, 'Cuero', borde=Z0)
    [m.gema(k + V(math.sin(a)*math.cos(e_)*.064, math.sin(e_)*.052, math.cos(a)*math.cos(e_)*.0625), V(math.sin(a)*math.cos(e_), math.sin(e_), math.cos(a)*math.cos(e_)), .0098, .0048, Z0 if j % 2 else Z1, 'Cuero', n=6) for e_, n_ in ((.62, 9), (1.08, 5), (1.5, 1)) for j, a in enumerate(TAU*(i + .5)/n_ for i in range(n_))]
    banda(m, [k + V(math.sin(a)*.0655, .013, math.cos(a)*.0635) for a in np.linspace(0, TAU, 17)], [V(math.sin(a), 0, math.cos(a)) for a in np.linspace(0, TAU, 17)], .0075, .0024, L3, 'Goma', tapas=(False, False))
    for s in (1, -1): p = k + V(s*.0200, .018, .0635); e = uni(V(s*.35, .30, 1)); aro(m, p, e, .0150, .0040, O1, 'Oro', n=12, n2=5); m.gema(p + e*.001, e, .0135, .0045, rgb('#a9e6f5'), 'Vidrio', n=10)
    # hecho bola
    m.pieza('BolaF', V(0, 0, 0), 'Bisonte', .002)
    for i in range(7): g0, g1 = -math.pi*.5 + math.pi*i/7, -math.pi*.5 + math.pi*(i + 1)/7; R_ = .098; G = np.array([[V(R_*math.sin(g), R_*math.cos(g)*math.cos(a), R_*math.cos(g)*math.sin(a))*(1.0 + .04*(j == 0)) for a in (TAU*q/18 for q in range(18))] for j, g in enumerate((g0, g1))]); malla(m, G, lambda c_, n, u, v, i=i: mz(Z3 if u < .16 and 0 < i < 6 else (Z1 if i % 2 else Z2), Z0, .42*(int(v*18) % 2)*(u > .16)), 'Cuero', cv=True, ref=(0, 0, 0))
    m.gema(V(0, .070, .070), uni(V(0, 1, 1)), .036, .006, A1, 'Pelo', n=9); [m.gema(V(s*.014, .082, .074), uni(V(s*.2, .8, 1)), .0085, .004, NEGRO, 'Tinta', n=8) for s in (1, -1)]; [m.gema(V(math.sin(b_)*.100, math.cos(b_)*math.cos(a)*.100, math.cos(b_)*math.sin(a)*.100), V(math.sin(b_), math.cos(b_)*math.cos(a), math.cos(b_)*math.sin(a)), .012, .006, Z0, 'Cuero', n=6) for b_ in (-1.15, 1.15) for a in (TAU*k_/7 for k_ in range(7))]

# ------------------------------------------------------------------------------ cosas que saca en las esperas y en la pelea
def utileria(m):
    R = 'Bisonte'; o = V(0, 0, 0); escudo(m); bolita(m); n_bo = [n for n in m.orden if n.startswith('Bo') and n not in ('Bolita',)]; escalar(m, n_bo, o, 1.32)
    for l in 'DI':          # las fundas de los cuernos, con pompón. Origen = la punta del cuerno, que entra por -y
        m.pieza('Funda' + l, o, R); q = lambda y, r: np.array([V(math.cos(a)*r*(1 + .05*(j % 2)), y, math.sin(a)*r*(1 + .05*(j % 2))) for j, a in enumerate(TAU*(k + .5)/14 for k in range(14))]); m.loft([q(-.150, .046), q(-.140, .050), q(-.115, .049), q(-.112, .042), q(-.060, .035), q(-.010, .024), q(.012, .012)], lambda u, k, c, n: B0 if u < .34 else (R1 if int(u*14) % 2 else R0), 'Tela', (False, True), jit=.05)
        c = V(0, .038, 0); grumo_(m, c, .044, B0 if l == 'D' else Y0)
    m.pieza('Ovillo', o, R, .002); ovillo(m, o, .085, R1, 13); m.pieza('OvilloA', o, R, .002); ovillo(m, o, .085, rgb('#6fb7e8'), 13)
    for i, col in enumerate((S1, O1)): m.pieza(f'Palillo{i}', o, R, .002); m.tubo([V(0, -.20, 0), V(0, .17, 0), V(0, .20, 0)], [.0090, .0090, .0015], col, 'Metal', n=6); m.gema(V(0, -.205, 0), Y, .020, .018, R2, 'Goma', n=8)
    for i in range(3):          # el tejido, que crece: tres tamaños
        m.pieza(f'Tejido{i}', o, R, .002); H_ = (.10, .22, .38)[i]; f = lambda x, y: V(x*.105, -y, .016*math.sin(y*16) + .010*x*x); G = np.array([[f(x, y) for x in np.linspace(-1, 1, 9)] for y in np.linspace(0, H_, 4 + 3*i)]); pano(m, G, np.broadcast_to(Z, G.shape), .010, lambda c, n, u, v, H_=H_: rgb('#6fb7e8') if int((-c[1])/.045) % 2 == 0 else B0, 'Tela', borde=rgb('#3f7fb0'))
        for r_ in range(int(H_/.030)): [m.tubo([f(x + .08, .012 + .030*r_ - .008) + Z*.012, f(x, .012 + .030*r_ + .006) + Z*.015, f(x - .08, .012 + .030*r_ - .008) + Z*.012], [.0024, .0050, .0024], mz(rgb('#6fb7e8') if int((.012 + .030*r_)/.045) % 2 == 0 else B0, BLANCO, .3), 'Tela', n=4, jit=.03) for x in np.linspace(-.82, .82, 7)]
    m.pieza('BufandaB', o, R, .002); [aro(m, V(0, .012*k, 0), Y, .062 + .004*(k % 2), .0165, rgb('#6fb7e8') if k % 2 else B0, 'Tela', n=16, n2=6) for k in range(2)]; banda(m, [V(.045, .0, .050), V(.060, -.045, .062), V(.062, -.095, .060)], [Z]*3, .022, .007, lambda u, k, c, n: B0 if .35 < u < .6 else rgb('#6fb7e8'), 'Tela')          # la bufanda chica de Bolita
    m.pieza('Mate', o, R, .002); m.loft([ovalo((0, y, 0), X, Z, r, r, n=13, p=2) for y, r in ((-.050, .020), (-.044, .036), (-.012, .050), (.022, .044), (.040, .036), (.046, .034))], [rgb('#c9822f'), rgb('#e6a94a'), rgb('#f3cb7a')], 'Cuero', jit=.05); aro(m, V(0, .044, 0), Y, .036, .0070, O1, 'Oro', n=14, n2=5); m.gema(V(0, .044, 0), Y, .033, .008, rgb('#7d9a3a'), 'Tela', n=11); m.tubo([V(.012, .03, 0), V(.030, .110, .010), V(.022, .135, .030)], [.0050, .0046, .0052], S0, 'Metal', n=5); pezuna(m, lambda x, y: V(x, y - .008, .0475 + 0*x), .020, B0, 'Tela')
    m.pieza('FlorP', o, R, .002); m.tubo([V(0, 0, 0), V(.006, .06, 0), V(0, .125, 0)], [.0050, .0045, .0040], rgb('#5e9f3c'), 'Tela', n=5); [m.mechon(V(0, .03, 0), uni(V(s, .6, .2)), .055, .016, .004, rgb('#4f8a34'), rgb('#7fbf4a'), arriba=Y, mat='Tela') for s in (1, -1)]; e = uni(V(0, .75, .66)); u_, w_ = marco(e, Z); c = V(0, .130, 0); [m.mechon(c, uni(u_*math.cos(a) + w_*math.sin(a) + e*.15), .042, .015, .004, rgb('#ff9ad0'), rgb('#ffd0ea'), arriba=e, perfil=((0, .45), (.4, 1), (.8, .8), (1, .3)), mat='Tela') for a in (TAU*k/7 for k in range(7))]; m.gema(c + e*.004, e, .015, .010, Y1, 'Tela', n=9)
    # el poste donde se rasca, entero y quebrado; el cartelito de «no se ve»; la fogata; el espejo es el propio escudo
    for n, a, b in (('Poste', 0, 1.32), ('Poste0', 0, .52), ('Poste1', .52, 1.32)):
        m.pieza(n, V(0, a if n == 'Poste1' else 0, 0), R, .002); m.tubo([V(.006*math.sin(y*9), y, 0) for y in np.linspace(a, b, 7)], [.070, .066, .064, .064, .062, .060, .058], lambda u, k, c, n_: L0 if ruido(c*np.array([1, .3, 1]), 26, 2) > .55 else L1, 'Tela', n=9, jit=.06)
        if n != 'Poste': y0 = .52; sg = 1 if n == 'Poste0' else -1; [m.mechon(V(math.cos(g)*.042, y0 - .01*sg, math.sin(g)*.042), uni(V(math.cos(g)*.25, sg, math.sin(g)*.25)), .07 + .03*(k % 2), .018, .012, M0, B1, arriba=X, mat='Tela') for k, g in enumerate(TAU*j/8 for j in range(8))]
        if n != 'Poste0': m.caja(V(0, 1.14, .070), X, Y, Z, (.185, .085, .014), M1, 'Tela', b=.2); escribe(m, lambda x, y: V(x, 1.14 + y, .087), 'BASE 8', .070, .042, .056, .0060, B0, 'Tela')
    m.pieza('Mata', o, R, .002)          # la mata donde «se esconde»
    for k in range(34): a = k*2.4; r_ = .05 + .16*((k*7) % 10)/10; p = V(math.cos(a)*r_, 0, math.sin(a)*r_*.7); m.mechon(p, uni(V(math.cos(a)*.55, 1.0, math.sin(a)*.5)), .22 + .10*((k*3) % 5)/5, .042, .012, rgb('#3f7a34'), rgb('#8fc24e') if k % 3 else rgb('#5f9f3e'), arriba=V(math.cos(a), 0, math.sin(a)), dobla=(math.cos(a)*.3, 0, math.sin(a)*.3), mat='Tela')
    m.pieza('Tronco', o, R, .002); m.loft([ovalo(V(x, 0, 0), Z, Y, r, r, n=12, p=2) for x, r in ((-.62, .098), (-.60, .112), (0, .104), (.60, .112), (.62, .098))], lambda u, k, c, n: (L1 if ruido(c*np.array([.3, 1, 1]), 24, 2) > .5 else L2) if abs(n[0]) < .6 else M0, 'Tela'); [m.tubo([V(s*.622, r_*math.cos(a), r_*math.sin(a)) for a in np.linspace(0, TAU, 13)], [.0035]*13, L2, 'Tela', n=4) for s in (1, -1) for r_ in (.032, .066)]; m.tubo([V(.25, .08, .04), V(.30, .19, .08)], [.030, .022], L1, 'Tela', n=6); m.mechon(V(.30, .19, .08), uni(V(.3, 1, .2)), .06, .024, .006, rgb('#5f9f3e'), rgb('#8fc24e'), arriba=Z, mat='Tela')
    m.pieza('PesaB', o, R, .002); m.tubo([V(-.075, 0, 0), V(.075, 0, 0)], [.006]*2, S1, 'Metal', n=5); [bola(m, V(s*.075, 0, 0), .026, S3, 'Metal', n=8) for s in (1, -1)]          # la pesa de Bolita: dos bolas de cojinete
    m.pieza('BanderaB', o, R, .002); m.tubo([V(0, -.05, 0), V(0, .20, 0)], [.0055]*2, M1, 'Tela', n=5); G = np.array([[V(u*.16, .125 + w*.060, .012*math.sin(u*6)) for u in np.linspace(0, 1, 7)] for w in (-1, 0, 1)]); pano(m, G, np.broadcast_to(Z, G.shape), .005, lambda c, n, u, v: B0 if (int(u*6) + int(v*8)) % 2 else B1, 'Tela', borde=B2)
def grumo_(m, c, r, col):
    """Pompón: una bola de motas de lana apretadas, redondas."""
    bola(m, c, r*.86, mz(col, B2, .35), 'Tela', n=10); g = math.pi*(3 - math.sqrt(5)); n_ = 34
    for i in range(n_): y = 1 - 2*(i + .5)/n_; h = math.sqrt(1 - y*y); d = V(h*math.cos(g*i), y, h*math.sin(g*i)); m.gema(c + d*r*.80, d, r*(.30 + .05*((i*7) % 3)), r*(.26 + .05*((i*5) % 3)), mz(col, B2, .28*((i*3) % 3)/2), 'Tela', n=7)

SIN_LUZ = ('Ojo', 'Iris', 'Brillo', 'Vidrio', 'FxRojo', 'FxNaranja', 'FxSol', 'FxVerde', 'FxAgua', 'FxRosa', 'FxLila', 'FxCoral', 'Tinta')
FANTASMAS = [n + l for l in 'DI' for n in ('Risa', 'Equis', 'Mareo', 'Corazon', 'Llama', 'Agua', 'BoFeliz')]
SUELTAS = ('Escudo', 'FundaD', 'FundaI', 'Ovillo', 'OvilloA', 'Palillo0', 'Palillo1', 'Tejido0', 'Tejido1', 'Tejido2', 'BufandaB', 'Mate', 'FlorP', 'Poste', 'Poste0', 'Poste1', 'Mata', 'Tronco', 'PesaB', 'BanderaB', 'BolaF')
def hornear_luz(m):
    fx = [n for n in m.orden if n.startswith('Fx') or n in FANTASMAS]; bo = [n for n in m.orden if n.startswith('Bo') and n != 'BolaF' and n not in fx]; ca = [n for n in m.orden if n.startswith(('Casco', 'Faro', 'Visor', 'Tapa', 'Antena', 'Banderin'))]; ex = set(fx) | set(bo) | set(SUELTAS)
    cu = [n for n in m.orden if n not in ex and n not in ca]; k = dict(sin_mats=SIN_LUZ, dist=.24, minimo=.46, gama=.9, tinte=(1.0, .93, .92)); luz_contacto(m, cu, cu, **k); luz_contacto(m, ca, cu + [n for n in ca if n != 'Visor'], **dict(k, dist=.14, minimo=.6)); luz_contacto(m, bo, bo, sin_mats=SIN_LUZ, dist=.06, minimo=.6)
    for n in ('Escudo', 'Ovillo', 'OvilloA', 'Tronco', 'Poste', 'Poste0', 'Poste1', 'Mata', 'Tejido2', 'FundaD', 'FundaI', 'BolaF'): luz_contacto(m, [n], [n], sin_mats=SIN_LUZ, dist=.14, minimo=.55, suelo=-1e9)

def construir(con_clips=False, solo=None):
    m = Modelo('Bisonte_blindado', 53); materiales(m); m.pieza('Bisonte', (0, 0, 0)); tronco(m); cabeza(m); brazos(m); piernas(m); utileria(m)
    try: import bisonte_fx; bisonte_fx.piezas(m)
    except ImportError as e: print('sin efectos', e)
    try: import bisonte_cuerpo; bisonte_cuerpo.montar(m)
    except ImportError as e: print('sin cuerpo', e)
    if con_clips: hornear_luz(m); import bisonte_clips; m.rival = bisonte_clips.animar(m, solo)
    return m

if __name__ == '__main__':
    a = sys.argv[1:]; f = a[0] if a else SALIDA; cl = a[1] if len(a) > 1 else ''; os.makedirs(os.path.dirname(os.path.abspath(f)), exist_ok=True)
    if cl == '-': m = construir(); hornear_luz(m); print(m.escribir(f))
    else:
        from shinobi import aliviar
        m = construir(True, set(cl.split(',')) if cl else None); print(m.escribir(f), aliviar(f))
        if m.rival is not None and any(m.rival.clips): r = os.path.join(os.path.dirname(f), 'Recluta_del_bisonte.glb'); print(m.rival.escribir(r), aliviar(r))          # el recluta sale al lado, con los mismos clips
    print(len(m.orden), 'piezas', len([n for n in m.orden if not n.startswith('Fx')]), 'del cuerpo')
