"""Sapo ninja (Pantano Pulga), hecho desde cero: una rana arborícola de ojos rojos que se cree la sombra más silenciosa del pantano.

Quién es: un ninja aplicado y teatral, que hace cada movimiento como si lo estuvieran mirando. Le falla el cuerpo: cuando se pone
nervioso se le infla el buche y se le escapa un CROAC. Anda siempre con su maestro, un grillo de cien años que medita sentado en su
capucha y lo corrige a bastonazos. El sapo lleva años aguantándose las ganas de comérselo.

Lo que lleva: traje violeta de noche con capucha (los ojos salen por dos agujeros), cinta roja con placa y colas largas, máscara que se
sube y se baja, cota de malla, faja roja, hombrera de láminas, guanteletes con placas, vendas, sandalias de paja, una ESTRELLA NINJA más
grande que él en la espalda (se pliega y se abre), kunais en el muslo, estuche de estrellas, bombas de humo, garfio con cuerda, un
pergamino y un onigiri de mosca para el camino.

Se modela en reposo, medio agachado, en bloques (mide 0,97 hasta los ojos). Piezas rígidas con su punto de giro. Ejes: y arriba, +z
adelante; «D» es +x. Lo que empieza con Fx son efectos que esperan escondidos (escala 0,002).

    shinobi.py          el modelo                         shinobi_poses.py    esqueleto, manos, resortes y ayudas de actuación
    shinobi_clips.py    esperas, paseos y emociones       shinobi_ataques.py  la pelea
    shinobi_lamina.py   láminas                           shinobi_video.py, shinobi_sonido.py   el video

Uso: python3 herramientas/shinobi.py [salida.glb] [Clip,Clip...|-]     («-» = sin animaciones; por defecto arte3d/pruebas/shinobi/Sapo_ninja.glb)
"""
import math, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from prismas import *
from escultura import *
from raton_ladron import bola, aro, disco, costura

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); SALIDA = os.path.join(RAIZ, 'arte3d/pruebas/shinobi/Sapo_ninja.glb')
X, Y, Z = V(1, 0, 0), V(0, 1, 0), V(0, 0, 1); TAU = 2*math.pi

V0, V1, V2, V3, V4 = (rgb(c) for c in ('#c8f65a', '#8fe036', '#5cbb2a', '#368a26', '#1d5a22'))                # piel lima
C0, C1, C2, C3 = (rgb(c) for c in ('#fffbd6', '#f8eaa0', '#dcc163', '#a58a3a'))                                # garganta y panza
N0, N1, N2, N3 = (rgb(c) for c in ('#ffc05a', '#ff9328', '#ea6812', '#a23f0c'))                                # dedos naranjos
A0, A1, A2 = (rgb(c) for c in ('#57c0ff', '#2478ea', '#17459f'))                                               # franjas azules
M0, M1, M2, M3, M4 = (rgb(c) for c in ('#8468dc', '#5539ac', '#3b277f', '#271a5a', '#160d38'))                 # tela violeta
R0, R1, R2, R3 = (rgb(c) for c in ('#ff6a55', '#f5262c', '#b81322', '#6a0a1a'))                                # rojo
H0, H1, H2, H3 = (rgb(c) for c in ('#fff6e2', '#ead9b4', '#c2a87c', '#8a7350'))                                # vendas y papel
S0, S1, S2, S3, S4 = (rgb(c) for c in ('#f3f7ff', '#bcc7da', '#808ca8', '#49526e', '#272c42'))                 # acero
O0, O1, O2, O3 = (rgb(c) for c in ('#ffe390', '#f7b838', '#c9801f', '#7d4a14'))                                # oro y bronce
L0, L1, L2 = (rgb(c) for c in ('#b5773f', '#824e28', '#4c2b17'))                                               # cuero y madera
G0, G1, G2, G3 = (rgb(c) for c in ('#c98b4a', '#8e5527', '#5a3016', '#321a0c'))                                # el grillo
P0, P1 = rgb('#f3d98a'), rgb('#c79c45')                                                                        # paja
BOCA, BOCA2, LEN, LEN2, NEGRO, BLANCO, ESCL, ESCL2 = (rgb(c) for c in ('#5c1026', '#a8324a', '#ff7f94', '#d94a68', '#120a1c', '#ffffff', '#fffdf0', '#e9dcc0'))
I0, I1, I2, I3 = (rgb(c) for c in ('#ff9a3c', '#ff3a26', '#d3101c', '#5a0510'))                                # iris

def materiales(m):
    m.material('Piel', (.5, .5, .5), rug=.45); m.material('Garganta', (.5, .5, .5), emis=(.085, .075, .030), rug=.45); m.material('Tela', (.5, .5, .5), rug=.9)
    m.material('Tinta', (.10, .10, .10), rug=.35); m.material('Metal', (.60, .60, .62), met=.40, rug=.30); m.material('Oro', (.60, .58, .54), met=.36, rug=.34)
    m.material('Ojo', (.42, .42, .42), emis=(.26, .25, .23), fuerza=1.0, rug=.3); m.material('Iris', (.30, .10, .08), emis=(.62, .045, .03), fuerza=1.0, rug=.3)
    m.material('Brillo', (.05, .05, .05), emis=(1.0, 1.0, 1.0), fuerza=1.15, rug=.4); m.material('Humo', (.44, .44, .46), emis=(.20, .19, .27), rug=1.0); m.material('Sombra', (.42, .42, .42), emis=(.060, .016, .150), rug=.8)
    E = lambda n, c, f=1.0: m.material(n, tuple(.05*x + .008 for x in c), emis=c, fuerza=f, rug=.7)
    E('FxRojo', (1.0, .045, .035), 1.1); E('FxNaranja', (1.0, .36, .05), 1.1); E('FxSol', (1.0, .76, .18), 1.1); E('FxVioleta', (.46, .16, 1.0), 1.1); E('FxLila', (.80, .62, 1.0), 1.0); E('FxVeneno', (.42, 1.0, .06), 1.05); E('FxAgua', (.20, .66, 1.0), 1.0); E('FxRosa', (1.0, .22, .42), 1.05); E('FxAcero', (.78, .88, 1.0), .95)


# ------------------------------------------------------------------------------ cabeza
HC = V(0, .700, .055); TOE = 21.0; ALZA = 5.0; RO = .110; EC = {'D': V(.170, .842, .112), 'I': V(-.170, .842, .112)}
CAB = Masa(elip((0, .702, .040), (.286, .148, .212)), (elip((0, .672, .150), (.212, .098, .148)), .12), (elip((.165, .655, .060), (.125, .094, .152)), .09), (elip((-.165, .655, .060), (.125, .094, .152)), .09),
           (elip((.162, .785, .098), .100), .07), (elip((-.162, .785, .098), .100), .07))
def boca_el(az): return -13 + 8.5*(min(abs(az), 82)/82)**1.7
def cara_(az, el, sube_=0.0): return CAB.desde(HC, az, el, sube_)
def simetrico(L): return [-q for q in L[:0:-1]] + list(L)

def color_piel(c, n, u=0, v=0, cabeza_=True):
    q = c - HC if cabeza_ else V(0, 1, 0); f = suave((n[1] + .35)/1.25); b = mz(V0, V1, min(1, f*1.7)) if f < .6 else mz(V1, V2, (f - .6)/.4); r = ruido(c, 17, 1)
    if r > .66 and n[1] > -.25: b = mz(b, V3, .62)
    elif r < .22: b = mz(b, V0, .45)
    if q[1] < -.030 - .02*abs(q[0]): b = mz(b, C1, suave((-.030 - q[1])/.05)*.75)
    return b

def cabeza(m):
    m.pieza('Cabeza', (0, .598, .012), 'Pecho'); az = simetrico([0, 8, 16, 25, 34, 44, 54, 64, 76, 90]); fr = (0, .10, .24, .42, .62, .82, 1.0)
    P = np.array([[cara_(a, boca_el(a) + (46 - boca_el(a))*f) for a in az] for f in fr]); malla(m, P, color_piel, ref=HC)
    # labio de arriba y paladar
    L = [cara_(a, boca_el(a) + .5, .002) for a in np.linspace(-82, 82, 25)]; m.tubo(L, [.004] + [.0085]*23 + [.004], [V2, V1, V1, V2], 'Piel', n=5, jit=.03)
    bo = np.array([cara_(a, boca_el(a), -.002) for a in np.linspace(-88, 88, 21)]); ce = V(0, .700, .045); malla(m, np.array([bo*(1 - f) + (ce + V(0, .018*math.sin(math.pi*f), 0))*f for f in (0, .16, .5, .97)]), lambda c, n, u, v: mz(BOCA2, BOCA, min(1, u*1.8)), ref=lambda c: -Y, jit=.03)
    # ollares, pecas y el pliegue que va del ollar al ojo
    for s in (1, -1):
        p = cara_(s*13, 6.5); n = CAB.normal(p); t = uni(V(s*.75, .35, .1) - n*np.dot(V(s*.75, .35, .1), n)); m.loft([ovalo(p - n*.004, t, np.cross(n, t), .0185, .0125, n=8), ovalo(p + n*.007, t, np.cross(n, t), .0150, .0095, n=8)], V2, 'Piel'); m.loft([ovalo(p + n*.0068, t, np.cross(n, t), .0100, .0052, n=7), ovalo(p + n*.0082, t, np.cross(n, t), .0080, .0036, n=7)], V4, 'Piel', jit=0)
        for a, e, r in ((24, 1, .0070), (31, 6, .0052), (28, -5, .0046), (40, 1, .0060), (6, 15, .0048), (47, -3, .0046)):
            q = cara_(s*a + (2 if s < 0 else 0), e); k = CAB.normal(q); m.gema(q + k*.0005, k, r, .0030, V3 if r > .005 else V0, 'Piel', n=6, h2=.004)
    mandibula(m); ojos(m); capucha(m); cinta(m); mascara(m)

def mandibula(m):
    m.pieza('Mandibula', (0, .650, -.015), 'Cabeza'); az = simetrico([0, 10, 20, 31, 42, 54, 66, 78]); fr = (0, .10, .28, .52, .76, 1.0)
    col = lambda c, n, u, v: mz(V1, C0, suave(u*3.4)) if u < .30 else (mz(C0, C1, u) if ruido(c, 26, 5) < .70 else mz(C1, C2, .35))
    malla(m, np.array([[cara_(a, boca_el(a) - .8 + (-66 - boca_el(a))*f) for a in az] for f in fr]), col, 'Garganta', ref=HC)
    L = [cara_(a, boca_el(a) - 1.6, .001) for a in np.linspace(-80, 80, 23)]; m.tubo(L, [.004] + [.0085]*21 + [.004], [V1, V0, V0, V1], 'Piel', n=5, jit=.03)
    bo = np.array([cara_(a, boca_el(a) - 1.2, -.003) for a in np.linspace(-84, 84, 19)]); ce = V(0, .655, .030); malla(m, np.array([bo*(1 - f) + (ce - V(0, .032*math.sin(math.pi*f), 0))*f for f in (0, .16, .5, .97)]), lambda c, n, u, v: mz(BOCA2, BOCA, min(1, u*1.6)), ref=lambda c: Y, jit=.03)
    m.pieza('Lengua', (0, .652, .085), 'Mandibula'); q = lambda z, a, h, y: ovalo((0, y, z), X, Y, a, h, h*.7, n=10, fase=.5, p=2.4); m.loft([q(.075, .055, .010, .650), q(.120, .082, .017, .655), (q(.180, .088, .018, .657)), q(.232, .068, .015, .656), q(.262, .034, .009, .653)], lambda u, k, c, n: LEN if n[1] > .3 else LEN2, 'Piel')
    m.caja(V(0, .6735, .165), X, Y, Z, (.0035, .0022, .062), LEN2, 'Piel', b=.4)
    # comisuras: el pliegue de la sonrisa (gira hacia arriba o hacia abajo)
    for s, l in ((1, 'D'), (-1, 'I')):
        p = cara_(s*66, boca_el(66), .004); m.pieza('Comisura' + l, p, 'Cabeza'); n = CAB.normal(p); d = uni(V(s*.35, 0, -1) - n*np.dot(V(s*.35, 0, -1), n)); m.tubo([p - d*.010, p + d*.012 + Y*.001, p + d*.030 + Y*.004, p + d*.042 + Y*.010], [.0045, .0062, .0052, .0008], V4, 'Piel', n=5, jit=.02)
    # cachetes y buche
    for s, l in ((1, 'D'), (-1, 'I')): c = V(s*.196, .652, .118); m.pieza('Cachete' + l, c, 'Cabeza', ); bola(m, c, (.058, .052, .062), lambda u, k, c_, n: mz(V0, V1, .5 + .5*n[1]) if ruido(c_, 24, 2) < .66 else V2, 'Piel', n=10)
    c = V(0, .600, .112); m.pieza('Buche', c, 'Cabeza'); bola(m, c, (.118, .050, .086), lambda u, k, c_, n: mz(C0, C1, .5 - .5*n[1]) if (k + int(u*6)) % 5 else C2, 'Garganta', n=14, filas=(-.98, -.84, -.55, -.18, .22, .60, .88, .99))

def ojos(m):
    m.ojo = {}
    def capa(c, r, f0, f1, nf, l0=-82, l1=82, nl=13):          # gajo de esfera: f = ángulo desde el frente hacia arriba, l = a los lados
        return np.array([[c + r*V(math.sin(b), math.cos(b)*math.sin(a), math.cos(b)*math.cos(a)) for b in np.radians(np.linspace(l0, l1, nl))] for a in np.radians(np.linspace(f0, f1, nf))])
    def anillos(c, r, an, n=18, ex=1.0, ey=1.0): return np.array([[c + r*V(math.sin(math.radians(a))*math.cos(g)*ex, math.sin(math.radians(a))*math.sin(g)*ey, math.cos(math.radians(a))) for g in (TAU*(k + .5)/n for k in range(n))] for a in an])
    for l, s in (('D', 1), ('I', -1)):
        c = EC[l]; m.ojo[l] = dict(c=c, s=s); m.pieza('Ojo' + l, c, 'Cabeza')
        # la bolsa del ojo: piel gruesa por atrás y por los lados
        malla(m, anillos(c, RO + .017, (64, 78, 96, 116, 138, 160, 179.5), 18), lambda p, n, u, v: color_piel(p, n) if u > .16 else V2, cv=True, ref=c)
        m.pieza('Globo' + l, c, 'Ojo' + l)
        P = anillos(c, RO, (.4, 13, 25, 35, 41.5, 47, 62, 80, 104, 140, 179), 20); cols = (I0, I0, I1, I2, I3)
        for i in range(10): malla(m, P[i:i + 2], (lambda q: (lambda p, n, u, v: mz(q, I1, .30*(int(v*20) % 3 == 0)) if q is not I3 else I3))(cols[i]) if i < 5 else (ESCL if i < 7 else ESCL2), 'Iris' if i < 5 else 'Ojo', cv=True, ref=c, jit=.05 if i < 4 else .01)
        m.pieza('Pupila' + l, c + Z*RO, 'Globo' + l); r = RO + .0035; an = [(0, 1), (30, .92), (60, .62), (90, .42)]; f = lambda k: np.array([c + r*V(math.sin(math.radians(x)), math.sin(math.radians(y))*math.cos(math.radians(x)), math.cos(math.radians(x))*math.cos(math.radians(y))) for x, y in ((8.5*k*math.cos(g)*abs(math.cos(g))**.35, 22*k*math.sin(g)) for g in (TAU*(j + .5)/14 for j in range(14)))])
        m.loft([f(1.0) - Z*.004, f(1.0), f(.55) + Z*.0012, f(.05) + Z*.0015], NEGRO, 'Tinta', (False, True), jit=0, jit_p=0)
        m.pieza('Destello' + l, c, 'Ojo' + l)
        for x, y, a in ((-17, 19, 7.2), (14, -13, 3.4), (-5, 27, 2.6)):
            d = V(math.sin(math.radians(x)), math.sin(math.radians(y))*math.cos(math.radians(x)), math.cos(math.radians(x))*math.cos(math.radians(y))); q, w = marco(d); rr = RO*math.sin(math.radians(a)); g = lambda k, h: np.array([c + d*(RO*math.cos(math.radians(a)) + h) + (q*math.cos(t) + w*math.sin(t))*rr*k for t in (TAU*(j + .5)/8 for j in range(8))]); m.loft([g(1, .004), g(1, .0068), g(.5, .0080)], BLANCO, 'Brillo', jit=0, jit_p=0)
        # párpados: persianas de piel con un filo oscuro
        for nom, sg in (('Parpado', 1), ('Bajo', -1)):
            m.pieza(nom + l, c, 'Ojo' + l); r = RO + .0125; P = capa(c, r, 0, sg*150, 9); malla(m, P, lambda p, n, u, v, sg=sg: (V4 if u < .06 else (color_piel(p, n) if sg > 0 else mz(V0, V1, .4 + .6*u))), ref=c); malla(m, capa(c, r - .005, 0, sg*40, 3), V4, ref=c, dentro=True)
            bs = np.radians(np.linspace(-84, 84, 15)); m.tubo([c + (r + .001)*V(math.sin(b), 0, math.cos(b)) for b in bs], [.003] + [.0066]*13 + [.003], V4, 'Piel', n=5, jit=.02)
            if sg > 0:                                          # verrugas y pestañita de piel
                for a, b, k in ((38, -34, .008), (55, 8, .010), (42, 38, .007), (74, -20, .008), (80, 30, .007)): a, b = math.radians(a), math.radians(b); d = V(math.sin(b), math.cos(b)*math.sin(a), math.cos(b)*math.cos(a)); m.gema(c + d*r, d, k, k*.45, V3, 'Piel', n=6, h2=.004)
        # ceja: una hoja de tela dura, pintada en la capucha
        d = V(0, math.sin(math.radians(52)), math.cos(math.radians(52))); m.pieza('Ceja' + l, c, 'Ojo' + l); r = RO + .029; secs = []
        for x, a, w in ((-48, 47, .010), (-30, 53, .019), (-6, 56, .0215), (20, 54, .017), (44, 46, .005)):
            x = x*s; b, e = math.radians(x), math.radians(a); o = V(math.sin(b), math.cos(b)*math.sin(e), math.cos(b)*math.cos(e)); up = uni(V(0, math.cos(e), -math.sin(e))); secs.append(np.array([c + o*(r - .006) + up*w, c + o*(r + .008) + up*w*.35, c + o*(r + .006) - up*w*.6, c + o*(r - .008) - up*w]))
        m.loft(secs, lambda u, k, q, n: M3 if n[1] > .4 else M4, 'Tela', jit=.05)
        # caras dibujadas: ojo feliz, equis, espiral, corazón, fuego y el ojo falso que se pintó en el párpado para dormir en la guardia
        sup = lambda x, y, h=.024: c + (RO + h)*V(math.sin(math.radians(x)), math.sin(math.radians(y))*math.cos(math.radians(x)), math.cos(math.radians(x))*math.cos(math.radians(y)))
        fr = sup(0, 0, 0)
        m.pieza('Risa' + l, fr, 'Ojo' + l, .002); m.tubo([sup(x, -10 + 24*math.cos(math.radians(x*2.05))) for x in np.linspace(-40, 40, 9)], [.004] + [.0105]*7 + [.004], NEGRO, 'Piel', n=5, jit=0)
        m.pieza('Equis' + l, fr, 'Ojo' + l, .002); [m.tubo([sup(-27*k, -27), sup(0, 0, .027), sup(27*k, 27)], [.009, .011, .009], NEGRO, 'Piel', n=5, jit=0) for k in (1, -1)]
        m.pieza('Mareo' + l, fr, 'Ojo' + l, .002); m.loft([np.array([sup(39*math.cos(t), 39*math.sin(t), h) for t in (TAU*(j + .5)/18 for j in range(18))]) for h in (.013, .017)], ESCL, 'Ojo', (False, True), jit=0); m.tubo([sup((4 + 31*k/30)*math.cos(k*.52), (4 + 31*k/30)*math.sin(k*.52), .020) for k in range(31)], [.0062]*30 + [.002], M3, 'Piel', n=4, jit=0)
        m.pieza('Corazon' + l, fr, 'Ojo' + l, .002); H = [(16*math.sin(t)**3, 13*math.cos(t) - 5*math.cos(2*t) - 2*math.cos(3*t) - math.cos(4*t)) for t in (TAU*j/22 for j in range(22))]; m.loft([np.array([sup(x*2.3*k, (y + 1.5)*2.3*k, h) for x, y in H]) for k, h in ((1, .008), (1, .020), (.72, .027), (.05, .029))], [R2, R1, R0], 'FxRosa', (False, True), jit=.02)
        m.pieza('Llama' + l, fr, 'Ojo' + l, .002)
        for k, mat, h in ((1.0, 'FxRojo', .016), (.66, 'FxNaranja', .021), (.36, 'FxSol', .026)): m.loft([np.array([sup(x*k, (y - 6)*k + (1 - k)*-10, h + e) for x, y in ((-24, -22), (0, -30), (24, -22), (30, -4), (20, 10), (24, 30), (10, 18), (2, 46), (-8, 18), (-22, 32), (-20, 10), (-30, -4))]) for e in (-.004, .001)], BLANCO, mat, (False, True), jit=0)
        m.pieza('Falso' + l, c, 'Parpado' + l, .002); g = lambda x, y, r_, h: np.array([c + (RO + .0125 + h)*V(math.sin(math.radians(x + r_*math.cos(t)))*1.0, math.sin(math.radians(y + r_*1.15*math.sin(t))), math.cos(math.radians(y + r_*1.15*math.sin(t)))*math.cos(math.radians(x + r_*math.cos(t)))) for t in (TAU*(j + .5)/12 for j in range(12))])
        for x, y, r_, h, col in ((0, 31, 27, .0035, BLANCO), (2*s, 30, 14, .0060, NEGRO), (-4, 36, 4.5, .0080, BLANCO)): m.loft([g(x, y, r_, h - .004), g(x, y, r_, h)], col, 'Tela', (False, True), jit=0)

# ------------------------------------------------------------------------------ capucha, cinta y máscara
VENTANA = [(0, 23), (28, 23), (42, 19), (50, 11), (56, -2), (60, -18), (64, -36), (70, -54), (84, -60), (120, -58), (180, -56)]
def pliegue(az, el):
    """Arrugas de la capucha: surcos que salen de la nuca y de los ojos."""
    a = abs(az); return .0075*math.sin(math.radians(a*4.1 + el*3.1))*suave((a - 60)/40) + .0045*math.sin(math.radians(el*9 + a*2))*suave((a - 40)/40) + .012*suave((a - 150)/30)*suave((el + 10)/40)*(1 - suave((el - 45)/30))
def color_tela(c, n, u=0, v=0):
    f = min(1, max(0, .52 + .48*n[1])); b = mz(M3, M2, f*2) if f < .5 else mz(M2, M1, (f - .5)*2); r = ruido(c, 13, 3); return mz(b, M0, .22) if r > .72 else (mz(b, M4, .22) if r < .25 else b)

def capucha(m):
    m.en('Cabeza'); az = simetrico([0, 9, 18, 28, 36, 43, 49, 53, 57, 60, 63, 67, 73, 82, 93, 106, 120, 134, 148, 160, 171]) + [180]; K = VENTANA; el0 = lambda a: float(np.interp(abs(a), [q[0] for q in K], [q[1] for q in K])); fr = (0, .07, .17, .29, .42, .55, .68, .80, .91, 1.0); P, N = [], []
    for f in fr:
        E = [el0(a) + (87 - el0(a))*f for a in az]; p = np.array([cara_(a, e, .013 + pliegue(a, e)) for a, e in zip(az, E)]); P.append(p); N.append(CAB.normal(p))
    P, N = np.array(P), np.array(N); m.cap_borde = P[0]
    pano(m, P, N, .010, color_tela, cv=True, dorso=M4, borde=M1)
    m.tubo([p + n*.006 for p, n in zip(P[0], N[0])] + [P[0][0] + N[0][0]*.006], [.0098]*(len(az) + 1), lambda u, k, c, n: M1 if n[1] > -.2 else M2, 'Tela', n=6, tapas=(False, False))          # dobladillo
    T = lambda a, e, h=.024: cara_(a, e, h + pliegue(a, e))
    for e0, e1 in ((40, 84),): m.tubo([T(0, e) for e in np.linspace(e0, e1, 9)] + [T(180, e) for e in np.linspace(84, -40, 13)], [.0058]*22, [M0, M1, M2], 'Tela', n=5)          # costura del medio
    pares = []
    for e in np.linspace(38, 80, 7):
        for s in (1, -1): p = T(s*7/max(.25, math.cos(math.radians(e))), e, .023); pares.append((p, CAB.normal(p), V(0, -.2, 1)))
    for e in np.linspace(70, -30, 11):
        for s in (1, -1): p = T(180 - s*6/max(.3, math.cos(math.radians(e))), e, .023); pares.append((p, CAB.normal(p), Y))
    costura(m, pares, .010, .0032, M0, 'Tela')
    # el rollo de tela por donde salen los ojos: se busca dónde la bolsa del ojo cruza la capucha
    for l, s in (('D', 1), ('I', -1)):
        c = EC[l]; A = uni(c - V(s*.075, .690, .030)); S_, U_ = marco(A, Z); R_ = RO + .017; pts = []
        for g in np.linspace(0, TAU, 25)[:-1]:
            o = S_*math.cos(g) + U_*math.sin(g); lo, hi = math.radians(40), math.radians(160)
            for _ in range(22):
                b = (lo + hi)/2; p = c + R_*(A*math.cos(b) + o*math.sin(b))
                if float(CAB(p)) - .023 > 0: lo = b
                else: hi = b
            b = (lo + hi)/2; pts.append(c + (R_ + .002)*(A*math.cos(b) + o*math.sin(b)))
        m.tubo(pts + [pts[0], pts[1]], [.0125]*26, lambda u, k, q, n: M1 if n[1] > .1 else M2, 'Tela', n=6, tapas=(False, False), jit=.07)
    # parche con puntadas, en la nuca
    q = lambda a, e, h: T(a, e, h); A_ = [(-138, 30), (-117, 34), (-112, 12), (-134, 6)]; G = np.array([[mz(mz(np.array(A_[0], float), np.array(A_[1], float), v), mz(np.array(A_[3], float), np.array(A_[2], float), v), u) for v in np.linspace(0, 1, 4)] for u in np.linspace(0, 1, 4)]); PP = np.array([[q(a, e, .024) for a, e in f] for f in G]); pano(m, PP, CAB.normal(PP), .004, lambda c, n, u, v: R2 if (int(u*3) + int(v*3)) % 2 else R1, borde=R3)
    pr = []
    for i in range(4):
        for j in range(4):
            a, b = np.array(A_[i], float), np.array(A_[(i + 1) % 4], float); w = a + (b - a)*(j + .5)/4; ce = np.mean(np.array(A_, float), 0); w = w + (w - ce)*.06; p = q(*w, .029); pr.append((p, CAB.normal(p), q(*ce, .03) - p))
    costura(m, pr, .012, .0034, H0, 'Tela')

def cinta(m):
    """La cinta roja de ninja: pasa entre los ojos, con placa de acero, se amarra atrás y le cuelgan dos colas largas."""
    m.en('Cabeza'); az = simetrico([0, 7, 14, 21, 28, 36, 46, 58, 72, 88, 105, 122, 140, 158, 172]) + [180]; me = lambda a: float(np.interp(abs(a), (0, 20, 34, 50, 72, 100, 140, 180), (36, 34, 27, 14, 5, 2, 4, 6))); an = lambda a: float(np.interp(abs(a), (0, 30, 60, 180), (9.5, 8, 6.5, 6.5)))
    P = np.array([[cara_(a, me(a) + an(a)*f, .0245 + .5*pliegue(a, me(a))) for a in az] for f in (-1, -.4, .4, 1)]); pano(m, P, CAB.normal(P), .0085, lambda c, n, u, v: R1 if abs(u - .5) < .3 else R2, cv=True, dorso=R3)
    # placa: acero curvo, remaches y la huella de un sapo grabada
    G = np.array([[cara_(a, 36.5 + e, .0345) for a in (-15, -10, -4, 4, 10, 15)] for e in (-9.5, -5, 1, 7, 10)]); G[0] = [cara_(a, 36.5 + e, .0345) for a, e in ((-12, -9), (-9, -10), (-4, -10.5), (4, -10.5), (9, -10), (12, -9))]; NN = CAB.normal(G); pano(m, G, NN, .011, lambda c, n, u, v: S0 if u > .72 else (S1 if (v < .2 or v > .8 or u < .2) else mz(S1, S2, .5)), 'Metal', borde=S2)
    T = lambda x, y, h=.0465: cara_(x, 36.5 + y, h)
    for x, y in ((-12.2, 7), (12.2, 7), (-9.8, -7.4), (9.8, -7.4)): p = T(x, y); m.gema(p, CAB.normal(p), .0058, .0040, O1, 'Oro', n=6)
    for a, b, r in (((0, -6), (0, -1), .0068), ((0, -1), (-6, 4.5), .0032), ((0, -1), (-2, 6), .0032), ((0, -1), (2, 6), .0032), ((0, -1), (6, 4.5), .0032)): m.tubo([T(*a), T(*mz(a, b, .5)), T(*b)], [r*.8, r, r*.8], R1, 'Tela', n=5, jit=0)
    for x, y in ((-6, 4.8), (-2, 6.4), (2, 6.4), (6, 4.8)): p = T(x, y); m.gema(p, CAB.normal(p), .0062, .0040, R1, 'Tela', n=7)
    # nudo y colas
    p = cara_(180, 6, .036); m.pieza('Nudo', p, 'Cabeza'); bola(m, p, (.026, .021, .019), lambda u, k, c, n: R1 if n[1] > -.1 else R2, 'Tela', n=8, filas=(-.95, -.4, .4, .95))
    for s in (1, -1): m.mechon(p + V(s*.014, .004, 0), (s*1, .42, -.45), .085, .030, .011, R2, R1, arriba=(0, .5, -1), dobla=(0, -.35, -.1), perfil=((0, .5), (.35, 1), (.75, .95), (1, .45)), mat='Tela')
    for s, l, ca in ((1, 'D', .42), (-1, 'I', .66)):
        q = p + V(s*.010, -.010, -.010); pa = 'Nudo'; d = uni(V(s*.52, -ca, -.80))
        for i in range(4):
            L = .092; r = q + d*L; nom = f'Cinta{l}{i}'; m.pieza(nom, q, pa); pa = nom; S_, N_ = marco(d, V(s*.3, 1, .1)); w0, w1 = (.014, .021, .025, .027)[i], (.021, .025, .027, .029)[i]
            if i < 3: m.loft([biselada(q - d*.008, S_, N_, w0, .0042, .5), biselada(mz(q, r, .5) + N_*.004*(-1)**i, S_, N_, (w0 + w1)/2, .0050, .5), biselada(r + d*.008, S_, N_, w1, .0042, .5)], [R1, R1, R2] if i % 2 else [R2, R1, R1], 'Tela', jit=.06)
            else:                                               # termina en dos picos con ribete dorado
                m.loft([biselada(q - d*.008, S_, N_, w0, .0042, .5), biselada(mz(q, r, .5), S_, N_, w1, .0045, .5)], [R1, R1], 'Tela', jit=.05); m.loft([biselada(mz(q, r, .48), S_, N_, w1*1.03, .0056, .5), biselada(mz(q, r, .58), S_, N_, w1*1.03, .0056, .5)], O1, 'Tela', jit=.03)
                for e in (1, -1): m.mechon(mz(q, r, .56) + S_*e*w1*.48, d + S_*e*.12, L*.62, w1*.50, .0046, R1, R0, arriba=N_, perfil=((0, 1), (.4, .8), (1, 0)), quilla=1, mat='Tela')
            q = r; d = uni(d + V(s*.04, -.20 if s > 0 else -.12, .10))

def mascara(m):
    """Dos paños cruzados: el de arriba va con la cabeza y el de abajo con la mandíbula, así se mueve cuando habla. Bajada queda hecha un rollo en el cuello."""
    az = simetrico([0, 8, 17, 26, 35, 44, 53, 61, 68]); top = lambda a: 1.5 + 2.6*math.cos(math.radians(min(90, abs(a)*2.2))) - 5*suave((abs(a) - 45)/25); hi = lambda c, n, u, v: mz(M2, M1, .5 + .5*n[1]) if ruido(c, 15, 6) < .6 else mz(M1, M0, .28); ar = lambda a, f: .0032*math.sin(a*.33 + f*7) + .0022*math.sin(a*.9)
    m.pieza('Mascara', V(0, .665, .20), 'Cabeza', ); P = np.array([[cara_(a, top(a) + (-24 - top(a))*f, .0105 + ar(a, f) + .006*f) for a in az] for f in (0, .16, .38, .62, .84, 1)]); pano(m, P, CAB.normal(P), .0065, hi, dorso=M4, borde=M0)
    m.pieza('MascaraB', V(0, .640, .18), 'Mandibula'); P = np.array([[cara_(a, -15 + (-72 + 15)*f, .0060 + ar(a + 9, f*1.4) + .0035*math.sin(f*6)) for a in az] for f in (0, .18, .38, .60, .82, 1)]); pano(m, P, CAB.normal(P), .0065, hi, dorso=M4, borde=M1)
    m.en('Mascara'); m.tubo([cara_(a, top(a) - .5, .017) for a in np.linspace(-66, 66, 19)], [.0045]*19, M0, 'Tela', n=5)
    # una sonrisa de colmillos bordada en rojo sobre la máscara: por si alguien duda de que es peligroso
    zz = [(-46 + 92*k/14, (-4.5 if k % 2 else -14.5) + 5*(abs(-46 + 92*k/14)/46)**2) for k in range(15)]
    for (a0, e0), (a1, e1) in zip(zz[:-1], zz[1:]):
        Q = [cara_(mz(a0, a1, f), mz(e0, e1, f)) for f in (0, .33, .66, 1)]; R = m.pegar(['Mascara'], [q + CAB.normal(q)*.06 for q in Q], [-CAB.normal(q) for q in Q]); m.trazo(R, .0062, .0042, R1, 'Tela', lambda u: 1.0)


# ------------------------------------------------------------------------------ tronco
TOR = Masa(elip((0, .470, .004), (.148, .104, .114)), (elip((.118, .512, -.004), (.066, .058, .062)), .06), (elip((-.118, .512, -.004), (.066, .058, .062)), .06), (elip((0, .375, .006), (.120, .100, .102)), .06), (elip((0, .300, -.002), (.142, .078, .120)), .06))
def tor(y, az, sube_=0.0): return TOR.rayo(V(0, y, 0), rumbo(az, 0), .5, sube_)
def anillo(y, azs, sube_=0.0): return np.array([tor(y, a, sube_(a, y) if callable(sube_) else sube_) for a in azs])
VUELTA = [360*k/28 for k in range(28)]
ESCOTE = lambda y: float(np.interp(y, (.440, .470, .520, .580), (0, 11, 27, 44)))

def tronco(m):
    m.pieza('Cadera', (0, .285, -.005), 'Sapo'); ar = lambda a, y: .004*math.sin(math.radians(a*7)) + .002*math.sin(a*.3 + y*60)
    P = np.array([[V(0, .222, 0)]*28] + [anillo(y, VUELTA, lambda a, y_: .010 + ar(a, y_)) for y in (.236, .262, .290, .322)]); P[1] = V(0, .236, 0) + (P[1] - V(0, .236, 0))*.80; malla(m, P, lambda c, n, u, v: color_tela(c, n)*.86, 'Tela', cv=True, ref=(0, .30, 0))
    m.pieza('Cintura', (0, .345, .000), 'Cadera'); malla(m, np.array([anillo(y, VUELTA, .004) for y in (.300, .335, .372, .405)]), M3, 'Tela', cv=True, ref=(0, .35, 0))
    # faja: tres vueltas de tela roja, cada una un poco torcida
    for k, (y, h, sb, ti, c0, c1) in enumerate(((.328, .021, .012, 4, R2, R1), (.352, .022, .018, -5, R1, R1), (.376, .018, .013, 3, R2, R1))):
        A = [360*j/30 for j in range(30)]; yy = lambda a: y + math.sin(math.radians(a + 40*k))*ti*.0011; P = np.array([[tor(yy(a) + h*f, a, sb + .003*math.sin(math.radians(a*5 + 90*k))) for a in A] for f in (-1, -.35, .35, 1)]); pano(m, P, normales(P, (0, y, 0), cv=True), .007, lambda c, n, u, v, c0=c0, c1=c1: mz(c0, c1, .5 + .5*n[1]) if abs(u - .5) < .3 else c0, cv=True, dorso=R3)
    faja(m); m.pieza('Pecho', (0, .400, .000), 'Cintura'); m.pieza('Torax', (0, .470, .010), 'Pecho')
    # cota de malla (se ve en el escote) y chaqueta cruzada
    AZ = [-50 + 100*j/16 for j in range(17)]; malla(m, np.array([[tor(y, a, .002) for a in AZ] for y in np.linspace(.415, .582, 9)]), lambda c, n, u, v: S3 if (int(u*9) + int(v*17)) % 2 else S4, 'Metal', ref=(0, .47, 0))
    for sg in (1, -1):
        for k in range(-6, 7):
            Q = [(f, V(k*9 + sg*(f - .5)*62, .428 + .150*f, 0)) for f in np.linspace(0, 1, 12)]; Q = [q[1] for q in Q if abs(q[1][0]) < 49]
            if len(Q) > 2: m.tubo([tor(q[1], q[0], .0045) for q in Q], [.0026]*len(Q), S1, 'Metal', n=4, jit=.04)
    ys = (.392, .415, .440, .466, .494, .522, .550, .574); ab = lambda y: [ESCOTE(y) + (360 - 2*ESCOTE(y))*j/27 for j in range(28)]; pl = lambda a, y: .0135 + .0045*math.sin(math.radians(a*6) + y*30)*suave((.56 - y)/.1)
    P = np.array([[tor(y, a, pl(a, y)) for a in ab(y)] for y in ys]); pano(m, P, normales(P, (0, .47, 0)), .008, color_tela, borde=M1, dorso=M4)
    # solapas: la izquierda pasa por encima y baja hasta la faja del otro lado
    for sg, fin, sb in ((-1, 16, .024), (1, 42, .030)):
        Q = [tor(y, sg*(ESCOTE(y) + 3), sb) for y in (.582, .555, .525, .495, .468)] + [tor(y, -sg*a, sb) for y, a in ((.445, 3), (.425, fin*.4), (.405, fin*.75), (.390, fin))]; NN = [TOR.normal(q) for q in Q]; banda(m, Q, NN, [.016, .018, .019, .019, .019, .019, .019, .018, .017], .0065, lambda u, k, c, n: M0 if k in (1, 2) and n[2] > -.4 else M1); [m.tubo([q + n*.0075 + uni(np.cross(n, Q[min(i + 1, 8)] - Q[max(i - 1, 0)]))*e*.0135 for i, (q, n) in enumerate(zip(Q, NN))], [.0022]*9, R1, 'Tela', n=4, jit=.02) for e in (1, -1)]
    # espalda: costura, y la huella del clan bordada (la tapa la estrella hasta que la usa)
    c = V(0, .478, 0); f = lambda x, y, sb=.0245: tor(c[1] + y, 180 - math.degrees(math.asin(max(-1, min(1, x/.13)))), sb)
    for a, b, r in (((0, -.045), (0, -.008), .010), ((0, -.008), (-.045, .034), .0050), ((0, -.008), (-.016, .048), .0050), ((0, -.008), (.016, .048), .0050), ((0, -.008), (.045, .034), .0050)): q = [f(*mz(a, b, u)) for u in (0, .33, .66, 1)]; m.tubo(q, [r*.8, r, r, r*.8], R1, 'Tela', n=5, jit=.03)
    for x, y in ((-.047, .036), (-.017, .051), (.017, .051), (.047, .036)): q = f(x, y); m.gema(q, TOR.normal(q), .0125, .0065, R1, 'Tela', n=8)
    correa(m); cuello(m)

def faja(m):
    """El nudo de la faja, a un costado, con dos puntas que cuelgan y se mueven; y los faldones."""
    p = tor(.348, -52, .030); o = uni(V(p[0], 0, p[2])); m.pieza('NudoFaja', p, 'Cintura'); bola(m, p, (.030, .026, .021), lambda u, k, c, n: R1 if n[1] > -.2 else R2, 'Tela', eje=Y, n=9, filas=(-.95, -.4, .4, .95)); aro(m, p, uni(np.cross(o, Y)), .024, .006, R2, 'Tela', n=10, n2=5)
    for s, l, L in ((1, 'A', .075), (-1, 'B', .062)):
        q = p + V(0, -.012, 0) + np.cross(Y, o)*s*.012 + o*.004; pa = 'NudoFaja'; d = uni(-Y + np.cross(Y, o)*s*.30 + o*.16)
        for i in range(2):
            r = q + d*L; m.pieza(f'Faja{l}{i}', q, pa); pa = f'Faja{l}{i}'; S_, N_ = marco(d, o); w0, w1 = ((.016, .024), (.024, .029))[i]
            m.loft([biselada(q - d*.006, S_, N_, w0, .0045, .5), biselada(mz(q, r, .5) + N_*.004, S_, N_, (w0 + w1)/2, .005, .5), biselada(r + d*.004, S_, N_, w1, .0045, .5)], [R1, R2] if i else [R2, R1], 'Tela', jit=.06)
            if i: m.loft([biselada(mz(q, r, .80), S_, N_, w1*1.02, .0062, .5), biselada(mz(q, r, .92), S_, N_, w1*1.03, .0062, .5)], O1, 'Tela'); [m.mechon(r + S_*w1*x, d, .024, .0052, .004, R1, R0, arriba=N_, mat='Tela') for x in (-.8, -.4, 0, .4, .8)]
            q = r
    for i, (a, w, L, y) in enumerate(((2, 21, .125, 0), (66, 19, .085, 1), (122, 21, .088, 2), (180, 24, .120, 0), (-122, 21, .088, 2), (-74, 15, .070, 1))):
        o = rumbo(a, 0); q = tor(.312, a, .016); m.pieza(f'Faldon{i}', q, 'Cadera'); t = np.cross(Y, o); an = w/21*.052; G = [[q + t*x*an*(1 + .22*v) + o*(.004 + .030*v - .10*abs(x)**2*an) - Y*(L*v + (.018 if y == 0 else .010)*v*(1 - abs(x))) for x in np.linspace(-1, 1, 6)] for v in (0, .25, .5, .78, 1)]; G = np.array(G)
        pano(m, G, normales(G, V(0, .30, 0)), .007, lambda c, n, u, v, y=y: (R1 if u > .80 else ((M1 if y == 0 else M2) if .12 < v < .88 else R2)), borde=R2, dorso=M4)
        if y == 0:                                               # huella bordada en los faldones largos
            k = lambda x, v: q + t*x + o*(.017 + .030*v) - Y*(L*v + .004)
            for A_, B_, r in (((0, .62), (0, .42), .0075), ((0, .42), (-.026, .22), .0036), ((0, .42), (-.009, .15), .0036), ((0, .42), (.009, .15), .0036), ((0, .42), (.026, .22), .0036)): m.tubo([k(*A_), k(*mz(np.array(A_), np.array(B_), .5)), k(*B_)], [r*.8, r, r*.8], H0, 'Tela', n=5, jit=0)
            for x, v in ((-.027, .21), (-.0095, .14), (.0095, .14), (.027, .21)): m.gema(k(x, v), o, .0074, .0042, H0, 'Tela', n=7)

def correa(m):
    """La correa que sostiene la estrella gigante: cuero cruzado en el pecho, hebilla y gancho en la espalda."""
    m.en('Pecho'); Q = []
    for k in range(25): u = k/24; a = 62 - 360*u*.5 if False else None; Q.append(u)
    fr = [(.575, 34), (.548, 20), (.515, 6), (.480, -9), (.448, -24), (.418, -42), (.396, -60)]; P = [tor(y, a, .036) for y, a in fr]; NN = [TOR.normal(q) for q in P]; banda(m, P, NN, .0155, .0055, lambda u, k, c, n: L0 if k in (1, 2) else L1); [m.tubo([p + n*.0062 + uni(np.cross(n, P[min(i + 1, 6)] - P[max(i - 1, 0)]))*e*.0115 for i, (p, n) in enumerate(zip(P, NN))], [.0016]*7, P0, 'Tela', n=4) for e in (1, -1)]
    fr = [(.575, 146), (.545, 160), (.510, 176), (.475, 192), (.440, 208), (.410, 224), (.394, 238)]; P2 = [tor(y, a, .030) for y, a in fr]; banda(m, P2, [TOR.normal(q) for q in P2], .0155, .0055, L1)
    banda(m, [P[0], tor(.590, 60, .040), tor(.592, 95, .034), tor(.588, 125, .034), P2[0]], [TOR.normal(P[0]), V(.5, .8, .3), V(.4, .9, 0), V(.4, .8, -.3), TOR.normal(P2[0])], .0155, .0055, L0)
    c = P[4] + NN[4]*.008; d = uni(P[5] - P[3]); S_ = np.cross(NN[4], d); [m.caja(c + e, a, b, NN[4], h, O1, 'Oro', b=.4) for e, a, b, h in ((S_*.020, S_, d, (.0045, .019, .0045)), (-S_*.020, S_, d, (.0045, .019, .0045)), (d*.017, S_, d, (.024, .0045, .0045)), (-d*.017, S_, d, (.024, .0045, .0045)))]; m.caja(c + NN[4]*.004, S_, d, NN[4], (.003, .017, .003), O0, 'Oro', b=.4)
    for i in (0, 2, 5, 6): m.gema(P[i] + NN[i]*.0055, NN[i], .0055, .004, O1, 'Oro', n=6)
    g = tor(.478, 180, .030); disco(m, g, -Z, .030, .008, S2, 'Metal', n=12, col_canto=S3); m.tubo([g - Z*.004, g - Z*.030, g - Z*.036 + Y*.012, g - Z*.028 + Y*.022], [.0085, .0085, .0075, .004], S1, 'Metal', n=6)

def cuello(m):
    """El rollo de tela del cuello: tres vueltas flojas; ahí queda la máscara cuando se la baja."""
    m.pieza('Cuello', (0, .565, .010), 'Pecho')
    for k, (y, r, g, c0) in enumerate(((.548, .178, .024, M2), (.570, .170, .022, M1), (.528, .170, .020, M3))):
        A = np.linspace(0, TAU, 27)[:-1]; pts = [V(math.sin(a)*(r + .006*math.sin(3*a + k)), y + .007*math.sin(2*a + 1.7*k) - .012*math.cos(a), .010 + math.cos(a)*(r*.84 + .005*math.sin(4*a + 2*k))) for a in A]; m.tubo(pts + pts[:2], [g*(1 + .16*math.sin(5*a + k*2)) for a in A] + [g]*2, lambda u, kk, c, n, c0=c0: mz(c0, M0, .30*max(0, n[1])), 'Tela', n=7, tapas=(False, False), aplana=.85, jit=.07)
    m.pieza('MascaraBaja', (0, .575, .125), 'Cuello')
    for y, z, w, g, c0 in ((.560, .196, .130, .023, M1), (.536, .204, .108, .020, M2), (.580, .184, .138, .014, M0)): m.tubo([V(x*w, y - .016*(1 - x*x) + .004*math.sin(x*6), z - .085*x*x) for x in np.linspace(-1, 1, 11)], [g*.35] + [g]*9 + [g*.35], lambda u, k, c, n, c0=c0: mz(c0, M0, .3*max(0, n[1])), 'Tela', n=7, aplana=.8, jit=.06)


# ------------------------------------------------------------------------------ brazos y manos
S_J, E_J, W_J = V(.156, .514, -.004), V(.250, .394, -.030), V(.290, .266, .058)
def esp(p, s): return V(p[0]*s, p[1], p[2])
def franjas(c, base, eje, lado, a, paso=.026, ancho=.42):
    """Las franjas azules con borde amarillo que la rana esconde en los costados."""
    if np.dot(c - a, lado) < .2*np.linalg.norm(lado): return base
    return base

def brazos(m):
    m.brazo, m.mano = {}, {}
    for s, l in ((1, 'D'), (-1, 'I')):
        Ho, E0, W0 = esp(S_J, s), esp(E_J, s), esp(W_J, s); d = uni(E0 - Ho); d2 = uni(W0 - E0); m.brazo[l] = dict(S=Ho, E=E0, W=W0)
        o = uni(X*s - d*np.dot(X*s, d)); f = np.cross(d, o)
        def piel(c, n, u=0, v=0, a=Ho, dd=d, oo=o):
            q = c - a; al = float(q @ dd); la = float(n @ oo)
            if la > .30: k = (al/.0265) % 1; return A1 if k < .50 else (C1 if k < .66 else A2)
            return color_piel(c, n, cabeza_=False)
        m.pieza('Brazo' + l, Ho, 'Pecho'); secs = [(-.10, .040, .042, .040), (.10, .050, .050, .048), (.35, .046, .047, .046), (.62, .038, .038, .040), (.85, .036, .036, .037), (1.04, .034, .034, .035)]; m.loft([ovalo(mz(Ho, E0, q[0]), o, f, q[1], q[2], q[3], n=12) for q in secs], lambda u, k, c, n: piel(c, n), 'Piel', jit=.03)
        # manga corta y suelta
        G = np.array([[mz(Ho, E0, t) + (o*math.cos(g) + f*math.sin(g))*(r + .005*math.sin(4*g + t*9 + s)) for g in (TAU*j/14 for j in range(14))] for t, r in ((-.30, .050), (-.05, .064), (.18, .068), (.40, .069), (.58, .074))]); N_ = normales(G, mz(Ho, E0, .2), cv=True); pano(m, G, N_, .007, color_tela, cv=True, dorso=M4, borde=M0)
        m.tubo([p + n*.005 for p, n in zip(G[-1], N_[-1])] + [G[-1][0] + N_[-1][0]*.005, G[-1][1] + N_[-1][1]*.005], [.0068]*16, R1, 'Tela', n=5, tapas=(False, False))
        # antebrazo: codo, vendas, guantelete de tela y placas
        m.pieza('Antebrazo' + l, E0, 'Brazo' + l); o2 = uni(X*s - d2*np.dot(X*s, d2)); f2 = np.cross(d2, o2); sec = [(-.12, .026, .026), (.0, .036, .036), (.18, .039, .040), (.42, .037, .038), (.72, .029, .030), (1.02, .024, .025)]; m.loft([ovalo(mz(E0, W0, q[0]), o2, f2, q[1], q[2], n=12) for q in sec], lambda u, k, c, n: piel(c, n, a=E0, dd=d2, oo=o2), 'Piel', jit=.03)
        r_ = lambda t: float(np.interp(t, [q[0] for q in sec], [q[1] for q in sec])); G = np.array([[mz(E0, W0, t) + (o2*math.cos(g) + f2*math.sin(g))*(r_(t) + .0045 + .0025*math.sin(3*g + t*20)) for g in (TAU*j/13 for j in range(13))] for t in (.34, .50, .68, .86, 1.0)]); pano(m, G, normales(G, mz(E0, W0, .6), cv=True), .006, lambda c, n, u, v: color_tela(c, n)*.92, cv=True, dorso=M4, borde=M1)
        for t in (.36, .97): m.tubo([mz(E0, W0, t) + (o2*math.cos(g) + f2*math.sin(g))*(r_(t) + .0125) for g in np.linspace(0, TAU, 15)], [.0052]*15, R1, 'Tela', n=5, tapas=(False, False))
        for i, (t0, t1) in enumerate(((.42, .60), (.58, .76), (.74, .92))):
            G = np.array([[mz(E0, W0, t) + (o2*math.cos(g) + f2*math.sin(g))*(r_(t) + .0135 + (.004 if t == t1 else 0)) for g in np.radians(np.linspace(-62, 62, 6))] for t in (t0, mz(t0, t1, .5), t1)]); pano(m, G, normales(G, mz(E0, W0, mz(t0, t1, .5))), .006, lambda c, n, u, v: S0 if u > .6 else (S1 if .15 < v < .85 else S2), 'Metal', borde=S2)
            for g in (-48, 48): g = math.radians(g); q = mz(E0, W0, mz(t0, t1, .5)); n = o2*math.cos(g) + f2*math.sin(g); m.gema(q + n*(r_(t0) + .021), n, .0048, .0032, O1, 'Oro', n=6)
        for k in range(3): t = .06 + .075*k; m.tubo([mz(E0, W0, t + .02*math.sin(g + k)) + (o2*math.cos(g) + f2*math.sin(g))*(r_(t) + .0035) for g in np.linspace(0, TAU, 13)], [.0095]*13, H0 if k % 2 == 0 else H1, 'Tela', n=5, tapas=(False, False), aplana=.55, jit=.05)
        mano(m, l, s, W0, d2)
    hombrera(m)

def mano(m, l, s, W0, f0):
    """Cuatro dedos con yema redonda, dos falanges cada uno: hacen sellos, puños, señas y agarran."""
    p0 = uni(-X*s - f0*np.dot(-X*s, f0)); t0 = np.cross(f0, p0); t0 = t0 if t0[2] > 0 else -t0; at = lambda f, t, p=0.0: W0 + f0*f + t0*t + p0*p; m.pieza('Mano' + l, W0, 'Antebrazo' + l)
    cp = lambda c, n: mz(N1, N0, .5 + .5*float(n @ p0)) if float(n @ p0) > -.3 else mz(N1, N2, .35)
    m.loft([biselada(at(f, t), t0, -p0, w, h, .55) for f, t, w, h in ((-.010, 0, .020, .017), (.012, .001, .026, .017), (.036, .001, .033, .0165), (.056, 0, .034, .0145), (.066, 0, .029, .0110))], lambda u, k, c, n: mz(V1, cp(c, n), suave(u*3)), 'Piel', jit=.03)
    # protector de acero en el dorso, amarrado con cuero
    G = np.array([[at(f, x*w, -.0165 - .004*(1 - x*x)) for x in (-1, -.5, 0, .5, 1)] for f, w in ((.004, .020), (.022, .026), (.042, .029), (.056, .022))]); pano(m, G, normales(G, at(.03, 0, .03)), .005, lambda c, n, u, v: S0 if .3 < v < .7 else S1, 'Metal', borde=S2); m.gema(at(.030, 0, -.0265), -p0, .0085, .005, R1, 'Oro', n=6)
    m.tubo([at(.028 + .002*math.sin(g), math.cos(g)*.0345, math.sin(g)*.0195) for g in np.linspace(0, TAU, 13)], [.0042]*13, L1, 'Tela', n=5, tapas=(False, False))
    D = []
    for i, (b, dr, La, Lb, r) in enumerate(((at(.018, .026, .004), uni(f0*.60 + t0*.80 + p0*.12), .032, .026, .0118), (at(.060, .023, 0), uni(f0 + t0*.24), .036, .030, .0108), (at(.066, 0, 0), uni(f0 - t0*.01), .040, .033, .0112), (at(.059, -.023, 0), uni(f0 - t0*.26), .034, .029, .0106))):
        a, c = f'Dedo{l}{i}a', f'Dedo{l}{i}b'; lado = uni(np.cross(dr, p0)); m.pieza(a, b, 'Mano' + l); e = b + dr*La; g = e + dr*Lb; cc = lambda u, k, q, n: mz(cp(q, n), N2, .25*(u < .15))
        m.loft([ovalo(b - dr*.010, lado, p0, r*.92, r*.92, n=8), ovalo(b + dr*La*.35, lado, p0, r*.96, r*.94, n=8), ovalo(e - dr*.003, lado, p0, r*.90, r*.90, n=8), ovalo(e + dr*.005, lado, p0, r*.66, r*.66, n=8)], cc, 'Piel', jit=.03)
        m.pieza(c, e, a); m.loft([ovalo(e - dr*.006, lado, p0, r*.62, r*.62, n=8), ovalo(e + dr*.003, lado, p0, r*.88, r*.88, n=8), ovalo(e + dr*Lb*.55, lado, p0, r*.72, r*.70, n=8), ovalo(g - dr*.004, lado, p0, r*.80, r*.70, n=8)], cc, 'Piel', jit=.03)
        q = g + dr*.004; m.loft([ovalo(q + dr*x, lado, p0, y_*1.42*r, y_*1.02*r, n=10) for x, y_ in ((-.0135, .55), (-.0085, .92), (0, 1.05), (.0085, .86), (.0130, .42))], lambda u, k, c_, n: N0 if float(n @ p0) > .1 else mz(N0, N1, .5), 'Piel', jit=.02)
        ej = uni(np.cross(dr, p0)); ej = uni(np.cross(dr, uni(p0*.75 - t0*.55 + f0*.15))) if i == 0 else ej; D.append((a, c, ej, i, float(np.sign(np.dot(np.cross(ej, dr), p0)))))
    m.mano[l] = dict(f=f0, p=p0, t=t0, c=at(.044, 0, .020), dedos=D, s=s)

def hombrera(m):
    """Solo en el hombro izquierdo: tres láminas laqueadas en rojo, cosidas con cordón."""
    Ho, E0 = esp(S_J, -1), esp(E_J, -1); d = uni(E0 - Ho); o = uni(-X - d*np.dot(-X, d)); f = np.cross(d, o); pa = 'BrazoI'
    for i, (t0, t1, r0, r1) in enumerate(((-.42, .00, .070, .086), (-.06, .30, .084, .090), (.24, .58, .088, .094))):
        nom = f'Lamina{i}'; m.pieza(nom, mz(Ho, E0, t0) + o*r0*.8, pa); G = np.array([[mz(Ho, E0, t) + (o*math.cos(g) + f*math.sin(g))*r + o*.004 for g in np.radians(np.linspace(-66, 66, 8))] for t, r in ((t0, r0), (mz(t0, t1, .5), mz(r0, r1, .55) + .003), (t1, r1))]); N_ = normales(G, mz(Ho, E0, .1)); pano(m, G, N_, .0075, lambda c, n, u, v: (R0 if u < .3 else R1) if .06 < v < .94 else R2, 'Oro', borde=O1)
        m.tubo([p + n*.006 for p, n in zip(G[-1], N_[-1])], [.0055]*8, O1, 'Oro', n=5)
        for j in range(1, 7):
            if i < 2: p, n = G[-1][j]*.65 + G[1][j]*.35, N_[1][j]; m.caja(p + n*.009, np.cross(n, d), d, n, (.0036, .014, .0030), H0, 'Tela', b=.4)
    c = mz(Ho, E0, -.36) + o*.072; m.gema(c + o*.010, o, .016, .009, O0, 'Oro', n=10); m.gema(c + o*.017, o, .008, .005, R1, 'Oro', n=6)


# ------------------------------------------------------------------------------ piernas y pies
H_J, K_J, A_J = V(.080, .276, -.004), V(.192, .222, .116), V(.166, .056, .000); GPIE = 20.0
def piernas(m):
    m.pata = {}
    for s, l in ((1, 'D'), (-1, 'I')):
        H, K, A = esp(H_J, s), esp(K_J, s), esp(A_J, s); m.pata[l] = dict(H=H, K=K, A=A); d = uni(K - H); la = uni(np.cross(Y, d)); up = np.cross(d, la); m.pieza('Muslo' + l, H, 'Cadera')
        ar = lambda g, t: 1 + .075*math.sin(g*5 + t*7 + s) + .03*math.sin(g*9 - t*11)
        G = np.array([[mz(H, K, t) - Y*dy + (la*math.cos(g)*w + up*math.sin(g)*h)*ar(g, t) for g in (TAU*j/18 for j in range(18))] for t, w, h, dy in ((-.30, .050, .056, 0), (-.05, .080, .084, .002), (.25, .090, .092, .006), (.55, .090, .090, .010), (.82, .078, .080, .010), (1.0, .058, .062, .004), (1.10, .043, .046, 0))]); malla(m, G, lambda c, n, u, v: color_tela(c, n), 'Tela', cv=True, ref=lambda c, H=H, K=K: c - mz(H, K, .5), jit=.05); m.loft([ovalo(mz(H, K, 1.08), la, up, .040, .043, n=12), ovalo(mz(H, K, 1.10), la, up, .040, .043, n=12)], M4, 'Tela')
        cordel(m, [mz(H, K, 1.03) + (la*math.cos(g)*.053 + up*math.sin(g)*.056) for g in np.linspace(0, TAU, 19)], .0075, [R1, R2], 'Tela')
        # remiendo de cuadros en un muslo, funda de kunais en el otro
        if s < 0:
            q = lambda u, v: mz(H, K, .28 + .36*u) - Y*.008 + (la*s*math.cos(.95 - 1.1*v) + up*math.sin(.95 - 1.1*v))*.0985; G = np.array([[q(u, v) for v in np.linspace(0, 1, 5)] for u in np.linspace(0, 1, 5)]); pano(m, G, normales(G, mz(H, K, .5)), .004, lambda c, n, u, v: O1 if (int(u*4) + int(v*4)) % 2 else O2, borde=O2); pr = []
            for a, b in (((0, 0), (0, 1)), ((0, 1), (1, 1)), ((1, 1), (1, 0)), ((1, 0), (0, 0))):
                for k in range(4): u, v = mz(np.array(a, float), np.array(b, float), (k + .5)/4); p = q(u + (u - .5)*.10, v + (v - .5)*.10); n = uni(p - mz(H, K, .5)); pr.append((p + n*.003, n, q(.5, .5) - p))
            costura(m, pr, .009, .0030, H0, 'Tela')
        # canilla: piel con franjas, vendas y (solo la derecha) una canillera de acero
        m.pieza('Pierna' + l, K, 'Muslo' + l); d2 = uni(A - K); o = uni(X*s - d2*np.dot(X*s, d2)); fr = np.cross(d2, o)*s; sec = [(-.10, .034, .036, .034), (.05, .043, .042, .046), (.26, .042, .036, .050), (.52, .033, .030, .038), (.80, .026, .027, .028), (1.05, .026, .028, .028)]
        def piel(c, n, K=K, d2=d2, o=o): al = float((c - K) @ d2); k = (al/.030) % 1; return (A1 if k < .50 else (C1 if k < .66 else A2)) if float(n @ o) > .25 else color_piel(c, n, cabeza_=False)
        m.loft([ovalo(mz(K, A, q[0]), o, fr, q[1], q[2], q[3], n=12) for q in sec], lambda u, k, c, n: piel(c, n), 'Piel', jit=.03); r_ = lambda t: float(np.interp(t, [q[0] for q in sec], [q[1] for q in sec]))
        for k in range(6): t = .48 + .098*k; m.tubo([mz(K, A, t + .032*math.sin(g + k*1.3)) + (o*math.cos(g) + fr*math.sin(g))*(r_(t) + .0045 + .002*(k % 2)) for g in np.linspace(0, TAU, 14)], [.0125]*14, (H0, H1, H0, H2, H0, H1)[k], 'Tela', n=5, tapas=(False, False), aplana=.55, jit=.05)
        cordel(m, [mz(K, A, .56 + .34*g/(2*TAU)) + (o*math.cos(g*s) + fr*math.sin(g*s))*(r_(.7) + .014) for g in np.linspace(0, 2*TAU, 30)], .0036, [R1, R2], 'Tela', n=4)
        if s > 0:
            G = np.array([[mz(K, A, t) + (o*math.sin(g)*1.0 + fr*math.cos(g))*(r_(t) + e) for g in np.radians(np.linspace(-58, 58, 6))] for t, e in ((.02, .012), (.18, .013), (.36, .014), (.52, .016))]); pano(m, G, normales(G, mz(K, A, .3)), .0065, lambda c, n, u, v: S0 if .38 < v < .62 else S1, 'Metal', borde=S2); [m.tubo([mz(K, A, t) + (o*math.sin(g) + fr*math.cos(g))*(r_(t) + .0145) for g in np.linspace(0, TAU, 14)], [.0050]*14, L1, 'Tela', n=5, tapas=(False, False)) for t in (.12, .42)]
        rod = K + d*.030 + fr*.004; m.loft([ovalo(rod + d*x, la, up, r*1.0, r*1.08, n=10) for x, r in ((-.012, .036), (.004, .037), (.014, .029), (.019, .014))], lambda u, k, c, n: R1 if u > .5 else R2, 'Oro'); aro(m, rod - d*.004, d, .0365, .0048, O1, 'Oro', n=12, n2=5, arriba=Y, r2=.0395)          # rodillera
        pie(m, l, s, A)

def pie(m, l, s, A):
    """Pata de rana con sandalia de paja: cuatro dedos largos con yema y membrana."""
    a = math.radians(s*GPIE); F, La = V(math.sin(a), 0, math.cos(a)), V(math.cos(a), 0, -math.sin(a)); at = lambda f, w, y: V(A[0], 0, A[2]) + F*f + La*w*s + Y*y; m.pata[l].update(F=F, La=La); m.pieza('Pie' + l, A, 'Pierna' + l)
    cp = lambda u, k, c, n: mz(N0, N1, .6 - .4*n[1]) if n[1] > -.4 else N2
    m.loft([ovalo(at(f, w, y), La, Y, rw, ru, rd, n=11) for f, w, y, rw, ru, rd in ((-.040, 0, .034, .018, .014, .014), (-.024, 0, .040, .028, .024, .024), (.004, 0, .046, .031, .030, .030), (.040, .002, .038, .034, .020, .022), (.078, .004, .030, .043, .014, .015), (.104, .005, .027, .047, .010, .011))], lambda u, k, c, n: mz(V1, cp(u, k, c, n), suave(u*2.6)), 'Piel', jit=.03)
    # suela trenzada y correas
    suela = lambda y, k: np.array([at(f, w*k, y) for f, w in ((-.052, 0), (-.046, .022), (-.020, .031), (.030, .035), (.080, .048), (.112, .050), (.128, .030), (.132, .004), (.128, -.022), (.112, -.040), (.080, -.040), (.030, -.031), (-.020, -.030), (-.046, -.022))]); m.loft([suela(.001, .94), suela(.005, 1.0), suela(.0125, 1.0), suela(.0165, .95)], lambda u, k, c, n: P1 if u < .5 else (P0 if (k % 2) else P1), 'Tela', jit=.08)
    for f in np.linspace(-.03, .11, 9): m.tubo([at(f, w, .0165) for w in (-.030, 0, .034)], [.0030]*3, P1, 'Tela', n=4)
    for w in (1, -1): m.tubo([at(.100, .004, .038), at(.066, .022*w + .003, .046), at(.030, .038*w, .040), at(.004, .038*w, .022)], [.0060, .0070, .0070, .0055], lambda u, k, c, n: R1 if n[1] > -.2 else R2, 'Tela', n=6, aplana=.7)
    m.tubo([at(-.030*math.cos(g) - .006, .036*math.sin(g), .052 + .010*math.cos(g)) for g in np.linspace(0, TAU, 15)], [.0066]*15, lambda u, k, c, n: R1 if n[1] > -.2 else R2, 'Tela', n=6, tapas=(False, False), aplana=.7); m.gema(at(.030, .003, .060), uni(F*.4 + Y), .012, .007, R0, 'Tela', n=7)
    b = at(.092, .004, .026); m.pieza('Punta' + l, b, 'Pie' + l); D = []
    for w0, an, L, r in ((.036, 27, .078, .0120), (.013, 9, .100, .0125), (-.012, -8, .096, .0122), (-.034, -27, .072, .0115)):
        g = math.radians(an); dr = uni(F*math.cos(g) + La*s*math.sin(g)); p = at(.090, w0, .024); q = p + dr*L - Y*.010; S_ = np.cross(Y, dr); D.append((p, dr, L, q)); m.loft([ovalo(mz(p, q, t) + Y*.006*math.sin(math.pi*t), S_, Y, r*k, r*k*.86, n=8) for t, k in ((-.10, .95), (.18, 1.0), (.42, .84), (.56, .96), (.80, .72), (.92, .74))], cp, 'Piel', jit=.03)
        m.loft([ovalo(q + dr*x + Y*y, S_, Y, .0205*k, .0125*k, n=11) for x, k, y in ((-.020, .55, .001), (-.012, .92, 0), (.002, 1.05, 0), (.014, .84, -.001), (.020, .42, -.002))], lambda u, k, c, n: N0 if n[1] > -.2 else N2, 'Piel', jit=.02)
    for (p0, d0, L0_, q0), (p1, d1, L1_, q1) in zip(D[:-1], D[1:]):          # membranas
        G = np.array([[mz(mz(p0, q0, t*.80), mz(p1, q1, t*.80), v) - uni(d0 + d1)*(.030*t*math.sin(math.pi*v)) - Y*(.004 + .004*math.sin(math.pi*v)) for v in np.linspace(0, 1, 5)] for t in (0, .35, .7, 1)]); pano(m, G, np.broadcast_to(Y, G.shape), .0035, lambda c, n, u, v: mz(N1, C1, .25 + .45*u))


# ------------------------------------------------------------------------------ armas y lo que lleva encima
LOMO = V(0, .478, -.212); RE = .500          # la estrella: su centro en la espalda y su radio
def estrella(m):
    """La estrella ninja gigante: cuatro hojas que giran alrededor del aro del centro (se pliega en una sola)."""
    c = LOMO; m.pieza('Estrella', c, 'Sapo'); aro(m, c, Z, .060, .0170, lambda u, k, q, n: S1 if n[2] > .3 or n[2] < -.3 else S2, 'Metal', n=20, n2=8)
    for k in range(8): a = TAU*(k + .5)/8; o = V(math.cos(a), math.sin(a), 0); [m.gema(c + o*.060 + Z*z*.0160, Z*z, .0070, .0055, O0, 'Oro', n=6) for z in (1, -1)]
    aro(m, c, Z, .041, .0075, R1, 'Tela', n=16, n2=5); m.tubo([c - X*.040, c, c + X*.040], [.0125, .0145, .0125], L1, 'Tela', n=7); [m.tubo([c + X*x + V(0, .0160*math.cos(g), .0160*math.sin(g)) for g in np.linspace(0, TAU, 9)], [.0040]*9, L0 if i % 2 else L2, 'Tela', n=4, tapas=(False, False)) for i, x in enumerate(np.linspace(-.028, .028, 7))]
    m.punta = []
    for i in range(4):
        th = math.radians(3 + 90*i); m.pieza(f'Hoja{i}', c, 'Estrella'); dir_ = lambda a: V(math.cos(a), math.sin(a), 0); secs = []; dz = Z*(.0005*(i - 1.5))
        ST = [(.058, .030, .026, .0105), (.092, .052, .044, .0135), (.145, .078, .058, .0135), (.215, .090, .060, .0120), (.290, .083, .049, .0105), (.360, .064, .032, .0085), (.425, .040, .016, .0060), (.470, .018, .005, .0038), (RE, .001, .0005, .0010)]; ce = lambda r: th + .60*(max(0, r - .10)/.40)**1.7
        for r, w1, w2, h in ST:
            a = ce(r); o = dir_(a); da = (ce(r + .004) - ce(r - .004))/.008*r; tg = uni(o + V(-o[1], o[0], 0)*da); t = V(-tg[1], tg[0], 0); p = c + o*r + dz; secs.append(np.array([p - t*w1, p - t*w1*.62 + Z*h*.8, p + Z*h, p + t*w2*.55 + Z*h*.8, p + t*w2, p + t*w2*.55 - Z*h*.8, p - Z*h, p - t*w1*.62 - Z*h*.8]))
        m.loft(secs, lambda u, k, q, n: S0 if k in (0, 7) else (S1 if k in (3, 4) else (S3 if ruido(q, 22, i) < .55 else mz(S3, S2, .6))), 'Metal', jit=.05); m.punta.append(secs[-1].mean(0))
        for z in (1, -1):                                         # laca roja y remaches en cada hoja
            L = [c + dir_(ce(r))*r + dz + Z*z*(h + .0012) for r, h in ((.110, .0136), (.160, .0134), (.220, .0120), (.285, .0106), (.350, .0088))]; m.tubo(L, [.0085, .0115, .0100, .0070, .0010], R1, 'Oro', n=5, aplana=.35, arriba=Z); q = c + dir_(ce(.085))*.085 + dz + Z*z*.0125; m.gema(q, Z*z, .0080, .005, O1, 'Oro', n=6)
        m.pieza(f'Filo{i}', c, f'Hoja{i}', .002); P = [(secs[k][0] + (secs[k][0] - secs[k].mean(0))*.05) for k in range(1, 9)]; m.tubo(P, [.004, .0062, .0072, .0070, .0062, .0050, .0038, .0010], BLANCO, 'FxRojo', n=5, arriba=Z)
    m.pieza('Broche', c, 'Estrella', .002); m.gema(c + Z*.017, Z, .030, .008, BLANCO, 'FxRojo', n=10); m.gema(c - Z*.017, -Z, .030, .008, BLANCO, 'FxRojo', n=10)

def kunai(m, c, nom, papel=False):
    """Kunai: hoja hacia +y, mango vendado, argolla y cinta roja."""
    m.pieza(nom, c, 'Sapo') if nom not in m.piezas else m.en(nom); q = lambda y, w, h: np.array([c + V(w, y, 0), c + V(0, y, h), c + V(-w, y, 0), c + V(0, y, -h)])
    m.loft([q(.030, .009, .008), q(.044, .024, .010), q(.062, .027, .009), q(.105, .016, .006), q(.148, .0005, .0005)], lambda u, k, p, n: S0 if k in (0, 3) else S1, 'Metal', jit=.05); m.tubo([c + V(0, -.040, 0), c + V(0, .034, 0)], [.0080, .0085], S3, 'Metal', n=6)
    for i, y in enumerate(np.linspace(-.032, .024, 7)): m.tubo([c + V(.0105*math.cos(g), y + .002*math.sin(g), .0105*math.sin(g)) for g in np.linspace(0, TAU, 8)], [.0042]*8, H0 if i % 2 else H1, 'Tela', n=4, tapas=(False, False))
    aro(m, c + V(0, -.056, 0), Z, .0140, .0042, S2, 'Metal', n=10, n2=5)
    if not papel: [m.mechon(c + V(s*.004, -.066, 0), V(s*.35, -1, -.10), .070 - .012*(s > 0), .0095, .0025, R1, R0, arriba=Z, dobla=(s*.25, .1, -.25), perfil=((0, .6), (.4, 1), (.8, .9), (1, .2)), mat='Tela') for s in (1, -1)]
    else:                                                       # con papel explosivo
        G = np.array([[c + V(x*.030, -.068 - .105*v, .008*math.sin(v*4)) for x in (-1, -.33, .33, 1)] for v in np.linspace(0, 1, 6)]); pano(m, G, np.broadcast_to(Z, G.shape), .002, lambda c_, n, u, v: R1 if u < .14 or u > .86 else H0); [m.tubo([c + V(x0*.030, -.068 - .105*a, .008*math.sin(a*4) + z), c + V(x1*.030, -.068 - .105*b, .008*math.sin(b*4) + z)], [.0036]*2, NEGRO, 'Tinta', n=4) for z in (.0035, -.0015) for x0, a, x1, b in ((-.5, .30, .5, .30), (0, .22, 0, .78), (-.6, .52, .6, .52), (-.4, .76, .4, .70))]

def equipo(m):
    cin = lambda y, a, sb: tor(y, a, sb)
    # correas de la funda en el muslo derecho y dos kunais
    d = m.pata['D']; H, K = d['H'], d['K']; e = uni(K - H); la = uni(np.cross(Y, e)); up = np.cross(e, la); la = la if la[0] > 0 else -la; o = uni(la*.92 + up*.35); m.en('MusloD')
    for t in (.24, .52): m.tubo([mz(H, K, t) - Y*.008 + (la*math.cos(g) + up*math.sin(g))*.0965 for g in np.linspace(0, TAU, 19)], [.0060]*19, L1, 'Tela', n=5, tapas=(False, False))
    f = mz(H, K, .30) - Y*.008 + o*.106; ba = uni(-Y + o*.05 + e*.12); S_ = uni(np.cross(ba, o)); m.fundaK = []
    m.loft([biselada(f - ba*.030, S_, o, .042, .013, .5), biselada(f + ba*.030, S_, o, .042, .012, .5), biselada(f + ba*.074, S_, o, .030, .009, .5), biselada(f + ba*.088, S_, o, .020, .006, .5)], lambda u, k, c, n: L0 if n @ o > .4 else L1, 'Tela'); m.tubo([f - ba*.026 + S_*x*.043 + o*.0145*(1 - .25*abs(x)) for x in (-1, -.5, 0, .5, 1)], [.0034]*5, P0, 'Tela', n=4); m.gema(f + ba*.02 + o*.0125, o, .0085, .005, O1, 'Oro', n=6)
    for i, x in enumerate((.019, -.019)): q = f - ba*.050 + S_*x + o*.004; m.fundaK.append((q, ba, o)); kunai(m, q, f'Kunai{i}')
    # estuche de estrellas, atrás a la derecha
    q = cin(.332, 128, .030); o = rumbo(128, 0); t = np.cross(Y, o); m.pieza('Estuche', q + Y*.022, 'Cadera'); m.caja(q + o*.012 - Y*.014, t, Y, o, (.036, .034, .021), L0, 'Tela', b=.35); m.caja(q + o*.0145 + Y*.010, t, uni(Y - o*.18), o, (.039, .017, .023), L1, 'Tela', b=.35); m.gema(q + o*.038 - Y*.004, o, .0085, .006, O1, 'Oro', n=6)
    for x, g in ((-.018, 10), (.010, 35)): shuriken(m, q + t*x + Y*.030 + o*.010, .026, t*math.cos(math.radians(g)) + Y*math.sin(math.radians(g)), -t*math.sin(math.radians(g)) + Y*math.cos(math.radians(g)))
    # tres bombas de humo colgando a la izquierda, con carita
    for i, a in enumerate((-86, -100, -114)):
        q = cin(.322, a, .034); o = rumbo(a, 0); t = np.cross(Y, o); m.pieza(f'Bomba{i}', q, 'Cadera'); c = q - Y*(.040 + .007*(i % 2)) + o*.006; m.tubo([q, c + Y*.026], [.0030]*2, P1, 'Tela', n=4); bola(m, c, .0265, lambda u, k, c_, n: S3 if n[1] > .2 else S4, 'Metal', n=11, filas=(-.97, -.78, -.35, .1, .52, .85, .98)); m.tubo([c + (t*math.cos(g) + o*math.sin(g))*.0268 for g in np.linspace(0, TAU, 15)], [.0050]*15, (R1, O1, A1)[i], 'Tela', n=5, tapas=(False, False)); m.tubo([c + Y*.024, c + Y*.032], [.010, .008], S2, 'Metal', n=7)
        for x in (-1, 1): m.gema(c + uni(o + t*x*.38 + Y*.42)*.0262, uni(o + t*x*.38 + Y*.42), .0052, .0030, BLANCO, 'Tela', n=6)
    # garfio con cuerda, atrás a la izquierda
    q = cin(.330, -142, .034); o = rumbo(-142, 0); t = np.cross(Y, o); m.pieza('Garfio', q + Y*.010, 'Cadera'); c = q - Y*.036 + o*.010
    for r, z in ((.040, 0), (.034, .010), (.040, .019), (.033, .027)): cordel(m, [c + o*z + (t*math.cos(g)*.92 + Y*math.sin(g))*r for g in np.linspace(0, TAU, 17)], .0060, [P0, P1], 'Tela')
    b = c - Y*.050 + o*.018; m.tubo([c - Y*.018 + o*.02, b], [.0055]*2, S2, 'Metal', n=6)
    for g in (0, TAU/3, 2*TAU/3): h = t*math.cos(g) + o*math.sin(g); m.tubo([b, b - Y*.012 + h*.014, b - Y*.004 + h*.030, b + Y*.012 + h*.034], [.0060, .0062, .0050, .0008], S1, 'Metal', n=6)
    pergamino(m); onigiri(m)

def shuriken(m, c, r, ex, ey, col=(S0, S2)):
    """Estrella chica de cuatro puntas."""
    c = np.asarray(c, float); ex, ey = uni(ex), uni(ey); ez = np.cross(ex, ey); P = []
    for i in range(8): a = TAU*i/8; R_ = r if i % 2 == 0 else r*.36; P.append(c + (ex*math.cos(a) + ey*math.sin(a))*R_)
    for z in (1, -1):
        for i in range(8): t = np.array([P[i], P[(i + 1) % 8], c + ez*z*r*.16]); n = uni(np.cross(t[1] - t[0], t[2] - t[0])); t, n = (t, n) if n @ (ez*z) > 0 else (t[::-1], -n); m.cara(t, n, col[(i + (z > 0)) % 2]*(1 + m.az.uniform(-.05, .05)), 'Metal')
        m.gema(c + ez*z*r*.13, ez*z, r*.17, r*.10, R1, 'Oro', n=6)

def pergamino(m):
    """El pergamino de invocar, atravesado atrás de la cintura; le cuelga un papelito con su rival (el Husky ninja, el que usa veneno de sapo) tachado."""
    c = V(0, .338, -.158); m.perg = c; m.pieza('Pergamino', c, 'Cintura'); m.tubo([c - X*.120, c - X*.06 + V(0, .0006, 0), c + X*.06, c + X*.120], [.0310, .0318, .0318, .0310], lambda u, k, q, n: H0 if (k % 3) else H1, 'Tela', n=14); [m.tubo([c + X*s*x for x in (.118, .124, .134, .140)], [.0340, .0375, .0375, .0300], [R1, R2], 'Oro', n=14) for s in (1, -1)]; [m.tubo([c + X*s*x for x in (.138, .150, .160, .168)], [.0130, .0150, .0170, .0070], O1, 'Oro', n=9) for s in (1, -1)]
    for x in (-.045, .045): m.tubo([c + V(x, .0345*math.cos(g), .0345*math.sin(g)) for g in np.linspace(0, TAU, 15)], [.0055]*15, R1, 'Tela', n=5, tapas=(False, False))
    m.tubo([c + V(-.045, .02, -.030), c + V(0, .004, -.040), c + V(.045, .02, -.030)], [.0042]*3, O1, 'Tela', n=5)
    q = c + V(.078, -.030, -.012); m.pieza('Amuleto', q, 'Pergamino'); k = lambda x, y, z=0.0: q + V(x*.030, -.012 - .078*y, -.008 - z + .006*math.sin(y*3)); G = np.array([[k(x, y) for x in np.linspace(1, -1, 4)] for y in np.linspace(0, 1, 6)]); pano(m, G, np.broadcast_to(-Z, G.shape), .0022, lambda c_, n, u, v: H0 if .1 < u < .9 else H1); m.tubo([q, k(0, 0, .001)], [.0028]*2, R1, 'Tela', n=4)
    P_ = lambda L, col, z: m.cara(*(lambda p: (p, -Z) if Modelo._normal(p)[2] < 0 else (p[::-1], -Z))(np.array([k(x, y, z) for x, y in L])), col, 'Tela')
    P_([(-.62, .34), (-.55, .10), (-.28, .27), (.28, .27), (.55, .10), (.62, .34), (.62, .58), (.30, .80), (-.30, .80), (-.62, .58)], S2, .0035); P_([(-.40, .46), (0, .36), (.40, .46), (.30, .72), (-.30, .72)], BLANCO, .0045); P_([(-.13, .56), (.13, .56), (0, .64)], NEGRO, .0055)
    for s in (1, -1): P_([(s*.38, .43), (s*.16, .43), (s*.16, .50), (s*.38, .50)], A1, .0055); m.tubo([k(-.78*s, .14, .007), k(0, .47, .0085), k(.78*s, .82, .007)], [.0040]*3, R1, 'Tela', n=4)

def onigiri(m):
    """Bola de arroz con alga y una mosca de relleno: el almuerzo. «OnigiriM» es el mismo, mordido."""
    c = tor(.318, 47, .052) - Y*.026; m.oni = c; o = rumbo(47, 0); t = np.cross(Y, o)
    for nom, mord in (('Onigiri', 0), ('OnigiriM', 1)):
        m.pieza(nom, c, 'Sapo', 1.0 if not mord else .002); A_ = [TAU*(k + .5)/21 for k in range(21)]
        def rad(a): r = .0265/max(.60, math.cos((a - math.pi/2) % (TAU/3) - math.pi/3)); return r*(.40 + .45*abs(math.sin((a - .5)*2.6))) if mord and .3 < a < 2.1 else r
        T3 = [t*math.cos(a) + Y*math.sin(a) for a in A_]; m.loft([np.array([c + d*rad(a)*f + o*z for d, a in zip(T3, A_)]) for f, z in ((.80, -.019), (1, -.011), (1, .011), (.80, .019))], lambda u, k, q, n: BLANCO if ruido(q, 90, 2) < .7 else H1, 'Tela', jit=.05); m.caja(c - Y*.0155, t, Y, o, (.0150, .0140, .0208), rgb('#17402c'), 'Tela', b=.2)
        if not mord:
            q = c + V(0, .021, 0) + o*.022; bola(m, q, (.0075, .0110, .0060), NEGRO, 'Tela', n=7, filas=(-.9, -.3, .4, .9)); [m.gema(q + t*x*.0055 + o*.003 + Y*.011, uni(o + t*x + Y*.5), .0042, .0034, R1, 'Oro', n=6) for x in (1, -1)]; [m.mechon(q + Y*.002 + o*.004, uni(t*x - Y*.75 + o*.25), .024, .0080, .0012, A0, S0, arriba=o, mat='Tela') for x in (1, -1)]


# ------------------------------------------------------------------------------ el Maestro Grillo
def grillo(m):
    b = cara_(180, 86, .024) + V(0, .0, .018); m.gri = b; m.pieza('Cojin', b, 'Cabeza'); m.loft([ovalo(b + Y*y, X, Z, r, r*.92, n=12, p=3.4) for y, r in ((-.004, .038), (.002, .050), (.010, .052), (.017, .040))], lambda u, k, c, n: R1 if n[1] < .7 else R0, 'Tela'); m.tubo([b + V(math.cos(g)*.0515, .006, math.sin(g)*.0475) for g in np.linspace(0, TAU, 17)], [.0034]*17, O1, 'Tela', n=5, tapas=(False, False)); [m.gema(b + V(x*.046, .006, z*.043), uni(V(x, -.1, z)), .0068, .014, O0, 'Tela', n=6) for x in (1, -1) for z in (1, -1)]
    a = b + Y*.016; m.pieza('Grillo', a, 'Cojin'); bola(m, a + V(0, .029, -.004), (.0240, .031, .0245), lambda u, k, c, n: (G0 if n[2] > .35 else G1) if int(u*9) % 2 else (mz(G0, C2, .4) if n[2] > .35 else G2), 'Piel', n=11)
    for s in (1, -1): m.mechon(a + V(s*.008, .050, -.018), uni(V(s*.10, -1, -.42)), .058, .0130, .0030, G2, G3, arriba=(s*.3, 0, -1), dobla=(0, -.1, .12), mat='Piel')          # alas plegadas
    m.tubo([a + V(math.cos(g)*.0245, .021 + .003*math.sin(g), math.sin(g)*.0250 - .004) for g in np.linspace(0, TAU, 13)], [.0052]*13, R1, 'Tela', n=5, tapas=(False, False)); m.gema(a + V(.006, .020, .022), Z, .0078, .005, R0, 'Tela', n=6)
    for s, l in ((1, 'D'), (-1, 'I')):
        p = a + V(s*.017, .014, .002); k = a + V(s*.047, .050, -.004); q = a + V(s*.038, .001, .026); m.pieza('GriPata' + l, p, 'Grillo'); m.tubo([p, mz(p, k, .30), mz(p, k, .7), k], [.0070, .0105, .0070, .0036], [G0, G1], 'Piel', n=6); m.tubo([k, mz(k, q, .5), q, q + V(s*.004, -.001, .012)], [.0040, .0034, .0030, .0016], G2, 'Piel', n=5); [m.mechon(mz(k, q, t), uni(V(s, .2, -.5)), .008, .0014, .0012, G3, G3, mat='Piel') for t in (.35, .55, .75)]
    c = a + V(0, .076, .004); m.pieza('GriCabeza', a + V(0, .055, .002), 'Grillo'); bola(m, c, (.0275, .0245, .0250), lambda u, k, q, n: (mz(G0, C2, .55) if n[2] > .45 and q[1] < c[1] + .006 else (G0 if n[1] > 0 else G1)), 'Piel', n=12)
    for s, l in ((1, 'D'), (-1, 'I')):
        e = c + V(s*.0150, .0040, .0180); d = uni(V(s*.55, .1, 1)); m.pieza('GriOjo' + l, e, 'GriCabeza', .002); m.gema(e + d*.002, d, .0098, .0062, NEGRO, 'Tinta', n=9); m.gema(e + d*.0062 + V(-.002, .0035, 0), d, .0032, .0018, BLANCO, 'Brillo', n=6)
        m.pieza('GriDuerme' + l, e, 'GriCabeza'); S_ = np.cross(Y, d); m.tubo([e + d*.0062 + S_*x*.0085 - Y*.0045*math.cos(x*1.4) + Y*.003 for x in (-1, -.5, 0, .5, 1)], [.0010, .0018, .0020, .0018, .0010], NEGRO, 'Tinta', n=4)
        m.pieza('GriCeja' + l, e + V(0, .0085, .004), 'GriCabeza'); [m.mechon(e + V(-s*.004 + s*x, .0085, .0045), uni(V(s*1.1, .10 - .32*i, .30)), .023 - .004*i, .0052, .0036, H0, BLANCO, arriba=(0, 1, .4), dobla=(0, -.55, 0), mat='Tela') for i, x in enumerate((0, .003, .001))]
        m.pieza('GriBigote' + l, c + V(s*.005, -.0075, .0250), 'GriCabeza'); m.mechon(c + V(s*.004, -.0070, .0245), uni(V(s*1.0, -.20, .35)), .043, .0044, .0036, H0, BLANCO, arriba=(0, 1, .3), dobla=(s*.1, -.75, 0), mat='Tela')
        h = a + V(s*.011, .092, .010); m.pieza('GriAnt' + l, h, 'GriCabeza'); m.tubo([h, h + V(s*.014, .024, .010), h + V(s*.030, .040, .026)], [.0024, .0020, .0017], G3, 'Piel', n=5); j = h + V(s*.030, .040, .026); m.pieza('GriAntP' + l, j, 'GriAnt' + l); m.tubo([j, j + V(s*.016, .010, .020), j + V(s*.030, .006, .038)], [.0017, .0015, .0012], G3, 'Piel', n=5); m.gema(j + V(s*.030, .006, .038), Z, .0034, .0034, R1, 'Piel', n=6)
        q = a + V(s*.0195, .042, .008); r = a + V(s*.031, .028, .022) if s < 0 else a + V(s*.036, .036, .026); m.pieza('GriBrazo' + l, q, 'Grillo'); m.tubo([q, mz(q, r, .5) + V(s*.005, -.003, -.002), r], [.0044, .0040, .0036], G1, 'Piel', n=5); m.gema(r, Z, .0056, .0056, G0, 'Piel', n=6)
    m.pieza('GriBarba', c + V(0, -.014, .021), 'GriCabeza'); [m.mechon(c + V(x, -.0125, .0205 - abs(x)*.4), uni(V(x*14, -1, .28)), L, .0068, .0052, H0, BLANCO, arriba=Z, dobla=(0, 0, -.25), mat='Tela') for x, L in ((0, .050), (.007, .042), (-.007, .042), (.013, .030), (-.013, .030))]
    m.pieza('GriSombrero', c + V(0, .016, 0), 'GriCabeza'); t = c + V(0, .0155, -.001); m.loft([ovalo(t + Y*y, X, Z, r, r, n=14, p=2) for y, r in ((-.003, .047), (.0015, .0475), (.012, .029), (.022, .013), (.030, .0015))], lambda u, k, q, n: P0 if k % 2 else P1, 'Tela', jit=.08); m.tubo([t + V(math.cos(g)*.0300, .0125, math.sin(g)*.0300) for g in np.linspace(0, TAU, 15)], [.0030]*15, R1, 'Tela', n=4, tapas=(False, False))
    h = a + V(.036, .036, .026); m.pieza('GriBaston', h, 'GriBrazoD'); m.tubo([h + V(.004, -.036, .004), h + V(.001, 0, 0), h + V(-.001, .034, -.002), h + V(.003, .046, 0), h + V(.011, .052, .003), h + V(.017, .046, .005)], [.0032, .0036, .0036, .0042, .0044, .0030], [L1, L0], 'Tela', n=6)


# ------------------------------------------------------------------------------ efectos (piezas escondidas que usan los clips)
def grumo(m, c, r, col, mat, sem=0, n=9, picos=0.0):
    """Bola irregular de humo, fuego o polvo: una coliflor de facetas."""
    c = np.asarray(c, float); F = (-.97, -.76, -.40, .02, .44, .78, .97); f_ = lambda a, f: r*(1 + (.34 + picos)*(ruido(V(math.sin(a)*math.sqrt(1 - f*f), f, math.cos(a)*math.sqrt(1 - f*f)), 2.6, sem) - .5))
    P = np.array([[c + f_(a + .5*(i % 2)*TAU/n, f)*V(math.sin(a + .5*(i % 2)*TAU/n)*math.sqrt(1 - f*f), f, math.cos(a + .5*(i % 2)*TAU/n)*math.sqrt(1 - f*f)) for a in (TAU*j/n for j in range(n))] for i, f in enumerate(F)]); cc = lambda q, k: np.clip(np.asarray(col(q, k, 0, 0) if callable(col) else col, float)*(1 + m.az.uniform(-.04, .04)), 0, 1)
    for i in range(len(F) - 1):
        for j in range(n):
            J = (j + 1) % n; tr = ((P[i, j], P[i, J], P[i + 1, j]), (P[i, J], P[i + 1, J], P[i + 1, j])) if i % 2 == 0 else ((P[i, j], P[i, J], P[i + 1, J]), (P[i, j], P[i + 1, J], P[i + 1, j]))
            for t in tr:
                t = np.array(t); k = np.cross(t[1] - t[0], t[2] - t[0]); L = np.linalg.norm(k)
                if L < 1e-12: continue
                k = k/L; t, k = (t, k) if k @ (t.mean(0) - c) > 0 else (t[::-1], -k); m.cara(t, k, cc(t.mean(0), k), mat)
    for i, s in ((0, -1), (-1, 1)): q = P[i]; q = q if Modelo._normal(q)[1]*s > 0 else q[::-1]; m.cara(q, V(0, s, 0), cc(q.mean(0), V(0, s, 0)), mat)

def nubecita(m, r, col, sem, n=4):
    """Una bola de humo con chichones, como coliflor."""
    grumo(m, (0, 0, 0), r*.86, col, 'Humo', sem, n=8)
    for k in range(n): a = k*TAU/n + sem*1.3; e = .55*math.sin(k*2.1 + sem); grumo(m, V(math.cos(a)*.62, e, math.sin(a)*.62)*r, r*(.50 + .10*math.sin(sem*3 + k)), col, 'Humo', sem*7 + k, n=7)
def plana(m, P, z, mat, col=None):
    """Figura cóncava (estrella) con el centro levantado: se arma desde el medio, por los dos lados."""
    P = [np.asarray(p, float) for p in P]; c = sum(P)/len(P); n = len(P); col = BLANCO if col is None else col
    for s in (1, -1):
        for i in range(n): t = np.array([P[i], P[(i + 1) % n], c + Z*z*s]); k = uni(np.cross(t[1] - t[0], t[2] - t[0])); t, k = (t, k) if k[2]*s > 0 else (t[::-1], -k); m.cara(t, k, col, mat)

TRAZOS = {'C': [[(.92, .80), (.62, 1.0), (.25, .92), (.05, .62), (.05, .38), (.25, .08), (.62, 0), (.92, .20)]], 'R': [[(.10, 0), (.10, 1.0), (.60, 1.0), (.86, .84), (.84, .62), (.58, .48), (.10, .48)], [(.48, .48), (.90, 0)]], 'O': [[(.50, 1.0), (.14, .84), (.02, .50), (.14, .16), (.50, 0), (.86, .16), (.98, .50), (.86, .84), (.50, 1.0)]], 'A': [[(.02, 0), (.50, 1.0), (.98, 0)], [(.22, .36), (.78, .36)]], '!': [[(.40, 1.05), (.34, .36)], [(.31, .06), (.30, .0)]],
          'T': [[(.0, 1.0), (1.0, 1.0)], [(.5, 1.0), (.5, 0)]], '?': [[(.08, .78), (.24, .98), (.60, 1.0), (.84, .80), (.74, .56), (.48, .40), (.46, .26)], [(.45, .05), (.45, 0)]], 'P': [[(.10, 0), (.10, 1.0), (.62, 1.0), (.88, .80), (.62, .50), (.10, .50)]], 'U': [[(.06, 1.0), (.08, .28), (.34, 0), (.66, 0), (.92, .28), (.94, 1.0)]], 'M': [[(.02, 0), (.10, 1.0), (.50, .42), (.90, 1.0), (.98, 0)]], 'F': [[(.10, 0), (.10, 1.0), (.88, 1.0)], [(.10, .52), (.70, .52)]]}
def palabra(m, c, texto, alto, mat, col, sombra=NEGRO, gira=0.0, crece=0.0):
    """Letras gordas de historieta, de frente (+z), con borde oscuro."""
    an = .74*alto; W_ = sum(an*(.42 if q == '!' else 1.0)*1.24*(1 + crece*i) for i, q in enumerate(texto)); x = -W_/2; R = rz(math.radians(gira))
    for i, q in enumerate(texto):
        k = 1 + crece*i; h = alto*k; w = an*k; ro = rz(math.radians((-7, 5, -4, 8, -6, 4)[i % 6])); ce = V(x + w*.5, .10*alto*math.sin(i*1.7), 0)
        for L in TRAZOS[q]:
            P = [np.asarray(c, float) + R @ (ce + ro @ V((a - .5)*w, (b - .5)*h, 0)) for a, b in L]; r = .125*alto*k; m.tubo(P, [r]*len(P), col, mat, n=6, arriba=Z, aplana=.8, jit=0); m.tubo([p - Z*.075*alto for p in P], [r*1.62]*len(P), sombra, 'Tinta', n=6, arriba=Z, aplana=.40, jit=0)
        x += w*(.42 if q == '!' else 1.0)*1.24

def efectos(m):
    F = lambda n, p=(0, 0, 0): m.pieza(n, p, 'Sapo', .002); lil = lambda a, b: (lambda c, n, u=0, v=0: mz(a, b, min(1, max(0, .5 + .5*float(n[1])))))
    HUM = lil(rgb('#8d7fd0'), rgb('#f4f0ff')); POL = lil(rgb('#8f97b8'), rgb('#dfe6f5'))
    for i in range(16): F(f'FxHumo{i}'); nubecita(m, .10, HUM, i, 4)
    for i in range(10): F(f'FxPolvo{i}'); grumo(m, (0, 0, 0), .055, POL, 'Humo', i + 20, n=7)
    for i in range(8): F(f'FxFuego{i}'); grumo(m, (0, 0, 0), .10, BLANCO, ('FxNaranja', 'FxRojo', 'FxSol', 'FxNaranja')[i % 4], i + 40, n=8, picos=.7)
    for i in range(10): F(f'FxVeneno{i}'); nubecita(m, .070, lil(rgb('#5b3a96'), rgb('#b6ff4a')), i + 60, 3)
    for i in range(6): F(f'FxBurbuja{i}'); bola(m, (0, 0, 0), .035, BLANCO, 'FxVeneno', n=9); m.gema(V(-.012, .016, .030), Z, .008, .004, BLANCO, 'Brillo', n=6)
    # estallido del golpe: puntas largas y cortas
    for i in range(5):
        F(f'FxEstrella{i}')
        for mat, k, z in (('FxNaranja' if i % 2 else 'FxVioleta', 1.0, 0), ('FxSol' if i % 2 else 'FxLila', .72, .010), ('Brillo', .42, .018)): P = [V(math.cos(a)*r*k, math.sin(a)*r*k, 0) for a, r in ((TAU*j/16, (.17 if j % 4 == 0 else .115) if j % 2 == 0 else .048) for j in range(16))]; plana(m, P, .012 + z*1.6, mat)
    # medialunas de los cortes (arco de radio 1 en el plano xz, de -70 a 70 grados) y tramos de cinta para las estelas
    for i in range(5):
        F(f'FxTajo{i}')
        for mat, w, h, r0 in ((('FxVioleta', 'FxRojo', 'FxVioleta', 'FxRojo', 'FxVioleta')[i], .20, .004, 1.0), ('FxLila', .115, .008, 1.012), ('Brillo', .040, .012, 1.020)):
            secs = []
            for a in np.linspace(-74, 74, 17): f = math.cos(math.radians(a*90/75))**.7*w; g = math.radians(a); o = V(math.sin(g), 0, math.cos(g)); secs.append(np.array([o*(r0 + .012), o*(r0 - f*.35) + Y*h, o*(r0 - f), o*(r0 - f*.35) - Y*h]))
            m.loft(secs, BLANCO, mat, jit=0)
    for k in range(2):
        for i in range(12): F(f'FxCinta{k}_{i}'); m.loft([biselada(V(0, 0, z), X, Y, .5, .10, .4) for z in (0, 1.0)], BLANCO, ('FxVioleta' if i > 6 else ('FxLila' if i > 1 else 'Brillo')) if k == 0 else ('FxRojo' if i > 5 else ('FxNaranja' if i > 1 else 'FxSol')), jit=0)
    for i in range(10): F(f'FxShuriken{i}'); shuriken(m, V(0, 0, 0), .058, X, Z)
    for i in range(2): F(f'FxPapel{i}'); kunai(m, V(0, 0, 0), f'FxPapel{i}', papel=True)
    for i in range(12):                                          # pétalos y hojas
        F(f'FxHoja{i}'); a, b = ((R1, R0), (V2, V0), (M1, M0))[i % 3]; G = np.array([[V(x*w, .010*math.cos(x*1.5) - .012*z*z*30, z) for x in (-1, -.5, 0, .5, 1)] for z, w in ((-.042, .002), (-.026, .016), (0, .022), (.024, .015), (.044, .001))]); pano(m, G, np.broadcast_to(Y, G.shape), .0025, lambda c, n, u, v, a=a, b=b: a if abs(v - .5) < .12 else mz(a, b, u))
    for i in range(3): F(f'FxOnda{i}'); m.loft([np.array([V(math.cos(a)*r, y, math.sin(a)*r) for a in (TAU*(j + .5)/36 for j in range(36))]) for r, y in ((1.0, .004), (.955, .022), (.86, .006), (.86, .002), (1.0, .002))], BLANCO, ('FxLila', 'FxSol', 'FxRojo')[i], (False, False), jit=0)
    for i in range(4): F(f'FxAnillo{i}'); aro(m, V(0, 0, 0), Z, 1.0, .045, BLANCO, ('FxSol', 'FxVeneno')[i % 2], n=30, n2=5)
    F('FxMarca')                                                  # el círculo rojo del suelo, con la huella del clan
    for r, g in ((1.0, .030), (.86, .012)): aro(m, V(0, .006, 0), Y, r*.42, g*.42, BLANCO, 'FxRojo', n=34, n2=4, arriba=Z)
    for k in range(12): a = TAU*k/12; m.caja(V(math.cos(a), 0, math.sin(a))*.392 + Y*.006, V(-math.sin(a), 0, math.cos(a)), Y, V(math.cos(a), 0, math.sin(a)), (.007, .003, .018), BLANCO, 'FxRojo', b=.3, jit=0)
    for a, b, r in (((0, -.20), (0, -.04), .040), ((0, -.04), (-.19, .13), .020), ((0, -.04), (-.07, .20), .020), ((0, -.04), (.07, .20), .020), ((0, -.04), (.19, .13), .020)): m.tubo([V(a[0], .008, a[1]), V((a[0] + b[0])/2, .008, (a[1] + b[1])/2), V(b[0], .008, b[1])], [r*.8, r, r*.8], BLANCO, 'FxRojo', n=5, aplana=.15, jit=0); m.gema(V(b[0], .008, b[1]), Y, r*2.2 if r < .03 else .001, .004, BLANCO, 'FxRojo', n=9)
    F('FxTronco'); tr = lambda u, k, c, n: (L1 if k % 2 else L2) if abs(n[1]) < .8 else P1          # el tronco de la sustitución: se puso su cinta y se ríe
    m.loft([ovalo((0, y, 0), X, Z, r, r*.96, n=13, p=2) for y, r in ((-.30, .130), (-.27, .138), (-.05, .126), (.16, .130), (.28, .134), (.30, .128))], tr, 'Tela', jit=.10); [m.tubo([V(math.cos(a)*r, .3015*s, math.sin(a)*r) for a in np.linspace(0, TAU, 17)], [.0045]*17, L1, 'Tela', n=4, tapas=(False, False)) for r in (.035, .07, .10) for s in (1, -1)]; m.tubo([V(.10, .05, .05), V(.20, .12, .07), V(.24, .20, .07)], [.030, .022, .016], [L1, L0], 'Tela', n=7); m.mechon(V(.24, .19, .07), (.6, .8, .2), .09, .030, .006, V2, V0, arriba=Z, mat='Tela')
    m.loft([ovalo((0, y, 0), X, Z, .1355, .131, n=18, p=2) for y in (.135, .140, .185, .190)], [R2, R1, R1, R2], 'Tela'); m.caja(V(0, .163, .134), X, Y, Z, (.046, .026, .008), S1, 'Metal', b=.4); [m.mechon(V(s*.01, .16, -.13), (s*.5, -.5, -.8), .17, .024, .006, R1, R0, arriba=Y, mat='Tela') for s in (1, -1)]
    for s in (1, -1): m.tubo([V(s*.050 + x, .070 + .016*math.cos(x*60), .131) for x in (-.022, -.011, 0, .011, .022)], [.004, .008, .008, .008, .004], NEGRO, 'Tinta', n=5)
    m.loft([np.array([V(x, y, z) for x, y in ((-.055, .015), (0, .004), (.055, .015), (.040, -.030), (0, -.048), (-.040, -.030))]) for z in (.118, .137)], [BOCA, BOCA], 'Tela'); m.caja(V(.0, -.026, .137), X, Y, Z, (.022, .010, .006), LEN, 'Tela', b=.4)
    # lengua: tramos de largo 1 hacia +z, y la punta pegajosa
    for i in range(12): F(f'FxLengua{i}'); m.loft([ovalo((0, 0, z), X, Y, .5, .30, .22, n=8, p=2.3) for z in (-.04, .5, 1.04)], lambda u, k, c, n: LEN if n[1] > .2 else LEN2, 'Piel', jit=.03)
    F('FxLenguaP'); m.loft([ovalo((0, 0, z), X, Y, r, r*.62, n=11) for z, r in ((-.030, .022), (-.010, .040), (.018, .050), (.042, .042), (.056, .018))], lambda u, k, c, n: LEN if n[1] > -.2 else LEN2, 'Piel'); [m.gema(V(x, .024, z), Y, .008, .005, LEN2, 'Piel', n=6) for x, z in ((-.018, .01), (.018, .012), (0, .032), (0, -.006))]
    # rollo de invocación desplegado en el suelo (largo 1 hacia +z) y la pata del ancestro
    F('FxRollo'); G = np.array([[V(x*.115, .004 + .004*math.sin(z*25), z) for x in (-1, -.5, 0, .5, 1)] for z in np.linspace(0, 1, 15)]); pano(m, G, np.broadcast_to(Y, G.shape), .003, lambda c, n, u, v: H0 if .12 < v < .88 else H1); aro(m, V(0, .011, .62), Y, .085, .0055, NEGRO, 'Tinta', n=22, n2=4, arriba=Z)
    for a, b, r in (((0, .56), (0, .61), .013), ((0, .61), (-.045, .655), .006), ((0, .61), (-.016, .675), .006), ((0, .61), (.016, .675), .006), ((0, .61), (.045, .655), .006)): m.tubo([V(a[0], .011, a[1]), V(b[0], .011, b[1])], [r, r*.9], NEGRO, 'Tinta', n=5, aplana=.3); m.gema(V(b[0], .011, b[1]), Y, r*2 if r < .01 else .001, .002, NEGRO, 'Tinta', n=7)
    az = random.Random(4)
    for k in range(9):
        for x in (-.05, 0, .05): z = .08 + .045*k; m.caja(V(x, .0105, z), X, Y, Z, (.013*az.uniform(.5, 1), .0015, .0035), NEGRO, 'Tinta', b=.2); m.caja(V(x, .0105, z + .010), X, Y, Z, (.0035, .0015, .010), NEGRO, 'Tinta', b=.2)
    F('FxPata'); pata_gigante(m)
    F('FxManta'); manta(m)
    F('FxFlor'); m.tubo([V(0, -.075, 0), V(.006, -.035, 0), V(0, 0, 0)], [.0045, .0040, .0040], V3, 'Tela', n=5); m.mechon(V(.004, -.045, 0), (1, .5, .2), .035, .011, .003, V2, V0, arriba=Y, mat='Tela'); [m.mechon(V(0, 0, .004), (math.cos(a), math.sin(a), .25), .036, .0125, .004, BLANCO, BLANCO, arriba=Z, mat='Tela') for a in (TAU*k/7 for k in range(7))]; m.gema(V(0, 0, .010), Z, .0125, .010, O1, 'Tela', n=8)          # la flor que le pone el maestro
    emociones(m)

def pata_gigante(m):
    """El pie de un sapo ancestral, con sandalia de samurái y todo; se modela apoyado en el piso, mirando hacia el sapo (-z)."""
    k = 5.2; A = V(0, .056, 0)*k; F_, La = -Z, -X; at = lambda f, w, y: (F_*f + La*w + Y*y)*k; pie_ = lambda c, n: (mz(V1, V2, .5) if ruido(c, 3.4, 7) < .62 else V3) if n[1] > -.35 else C1
    m.loft([ovalo(at(f, w, y), La, uni(Y + F_*t), rw*k, ru*k, rd*k, n=16) for f, w, y, rw, ru, rd, t in ((-.034, 0, 1.05, .074, .070, .070, 9), (-.031, 0, .60, .060, .058, .058, 9), (-.030, 0, .42, .052, .050, .050, 9), (-.026, 0, .30, .050, .050, .052, 9), (-.024, 0, .17, .040, .040, .044, 9), (-.016, 0, .105, .036, .038, .040, 5), (-.004, 0, .070, .038, .036, .036, 1.4))], lambda u, kk, c, n: pie_(c, n), 'Piel', jit=.05)
    m.loft([ovalo(at(f, w, y), La, Y, rw*k, ru*k, rd*k, n=14) for f, w, y, rw, ru, rd in ((-.052, 0, .036, .022, .020, .018), (-.030, 0, .042, .034, .030, .026), (.004, 0, .050, .037, .034, .032), (.040, .002, .040, .040, .022, .024), (.078, .004, .032, .049, .016, .017), (.108, .005, .028, .052, .012, .013))], lambda u, kk, c, n: pie_(c, n), 'Piel', jit=.05)
    D = []
    for w0, an, L, r in ((.040, 27, .078, .0140), (.014, 9, .098, .0145), (-.012, -8, .094, .0142), (-.037, -27, .072, .0135)):
        g = math.radians(an); dr = uni(F_*math.cos(g) + La*math.sin(g)); p = at(.092, w0, .026); q = p + dr*L*k - Y*.010*k; S_ = np.cross(Y, dr); D.append((p, dr, q)); m.loft([ovalo(mz(p, q, t) + Y*.006*k*math.sin(math.pi*t), S_, Y, r*k*j, r*k*j*.86, n=10) for t, j in ((-.10, .95), (.18, 1.0), (.42, .84), (.56, .98), (.80, .76), (.92, .78))], lambda u, kk, c, n: mz(pie_(c, n), N1, suave((u - .35)*2)), 'Piel', jit=.05); m.loft([ovalo(q + dr*x*k + Y*y*k, S_, Y, .0215*j*k, .0135*j*k, n=13) for x, j, y in ((-.020, .55, .001), (-.012, .92, 0), (.002, 1.05, 0), (.014, .84, -.001), (.020, .42, -.002))], lambda u, kk, c, n: N0 if n[1] > .2 else N1, 'Piel', jit=.04)
    for (p0, d0, q0), (p1, d1, q1) in zip(D[:-1], D[1:]): G = np.array([[mz(mz(p0, q0, t*.80), mz(p1, q1, t*.80), v) - uni(d0 + d1)*(.030*k*t*math.sin(math.pi*v)) - Y*.004*k for v in np.linspace(0, 1, 6)] for t in (0, .35, .7, 1)]); pano(m, G, np.broadcast_to(Y, G.shape), .0035*k, lambda c, n, u, v: mz(V1, C1, .25 + .5*u), 'Piel')
    su = lambda y, j: np.array([at(f, w*j, y) for f, w in ((-.066, 0), (-.058, .028), (-.024, .040), (.030, .044), (.080, .058), (.112, .060), (.130, .036), (.136, .004), (.130, -.028), (.112, -.050), (.080, -.049), (.030, -.040), (-.024, -.038), (-.058, -.028))]); m.loft([su(-.004, .96), su(.0, 1.0), su(.0115, 1.0), su(.0155, .95)], lambda u, kk, c, n: P1 if u < .5 else (P0 if kk % 2 else P1), 'Tela', jit=.10)
    for w in (1, -1): m.tubo([at(.100, .004, .042), at(.066, .024*w + .003, .052), at(.030, .043*w, .046), at(.004, .043*w, .022)], [q*k for q in (.0070, .0085, .0085, .0060)], lambda u, kk, c, n: R1 if n[1] > -.2 else R2, 'Tela', n=8, aplana=.7)
    m.tubo([at(-.030*math.cos(g) - .010, .044*math.sin(g), .078 + .012*math.cos(g)) for g in np.linspace(0, TAU, 21)], [.0085*k]*21, lambda u, kk, c, n: R1 if n[1] > -.2 else R2, 'Tela', n=8, tapas=(False, False), aplana=.7)
    for y in (.20, .235, .27): m.tubo([at(-.024 + .050*math.cos(g), .049*math.sin(g), y + .006*math.sin(g*2 + y*30)) for g in np.linspace(0, TAU, 21)], [.017*k]*21, H0 if y != .235 else H1, 'Tela', n=6, tapas=(False, False), aplana=.5, jit=.07)
    az = random.Random(9)
    for _ in range(26):
        a, y = az.uniform(0, TAU), az.uniform(.10, .40); p = m.pegar(['FxPata'], [at(-.024, 0, y) + V(math.sin(a), 0, math.cos(a))*.9], [-V(math.sin(a), 0, math.cos(a))], 1.2)[0]
        if p: r = az.uniform(.03, .065); m.gema(p[0], p[1], r, r*.5, V3 if az.random() < .6 else V0, 'Piel', n=7, h2=.02)

def manta(m):
    """El telón de camuflaje: un matorral pintado bastante mal. Se sostiene de las dos esquinas de arriba (en x = ±.34, y = 0)."""
    f = lambda x, y: V(x*.36, -.02*(1 - x*x) - .66*y, .020*math.sin(x*7 + y*2)*(.4 + y) + .02*math.sin(y*5)); G = np.array([[f(x, y) for x in np.linspace(-1, 1, 19)] for y in np.linspace(0, 1, 17)])
    def dib(c, n, u, v):
        x, y = v*2 - 1, 1 - u; q = V(x*2.2, y*2.6, 0); b = mz(A0, BLANCO, .25*y) if y > .62 + .10*math.sin(x*5) + .06*math.sin(x*13) else (V1 if ruido(q, 3.0, 3) > .52 else V2)
        if y < .16 + .02*math.sin(x*9): b = L0 if ruido(q, 4, 1) > .5 else L1
        for fx_, fy in ((-.62, .42), (-.18, .30), (.30, .48), (.66, .28)):
            d = math.hypot(x - fx_, (y - fy)*1.5)
            if d < .07: b = O0
            elif d < .17: b = R1
        if math.hypot(x - .62, (y - .86)*1.6) < .20: b = O1
        return b
    pano(m, G, np.broadcast_to(Z, G.shape), .006, dib, dorso=H1, borde=H0); m.tubo([f(x, 0) + Y*.004 for x in np.linspace(-1.04, 1.04, 13)], [.011]*13, L0, 'Tela', n=6)

def emociones(m):
    """Señales de lo que siente: cuelgan de la cabeza o quedan sueltas."""
    C = lambda n, p, pa='Cabeza': m.pieza(n, p, pa, .002); G = lambda p, L, r, mat, d=-Y: m.loft([ovalo(np.asarray(p, float) + uni(d)*L*x, X, Z, r*k, r*k, n=8) for x, k in ((-.62, .06), (-.30, .42), (0, .85), (.22, 1.0), (.42, .78), (.54, .30))], BLANCO, mat, jit=.0)
    for s, l in ((1, 'D'), (-1, 'I')):
        p = EC[l] + V(s*.030, -.062, .085); C('FxLagrima' + l, p); G(p - Y*.020, .070, .021, 'FxAgua'); m.gema(p + V(-.006, -.028, .019), Z, .005, .003, BLANCO, 'Brillo', n=6)
        p = V(s*.290, .800, .100); C('FxSudor' + l, p); G(p, .080, .021, 'FxAgua'); m.gema(p + V(-.006, -.010, .019), Z, .005, .003, BLANCO, 'Brillo', n=6)
        p = cara_(s*47, 1.0, .004); C('FxRubor' + l, p); n = CAB.normal(p); t, w = marco(n); m.loft([np.array([p + (t*math.cos(a)*.030 + w*math.sin(a)*.018)*k + n*h for a in (TAU*(j + .5)/12 for j in range(12))]) for k, h in ((1, -.006), (1, .003), (.6, .005))], mz(R0, LEN, .5), 'Piel', jit=0); [m.tubo([p + t*(x - .004) - w*.010 + n*.0065, p + t*(x + .004) + w*.010 + n*.0065], [.0022]*2, R1, 'Piel', n=4) for x in (-.011, 0, .011)]
        for i in range(2): p = V(s*(.300 + .02*i), .775 + .03*i, .0); C(f'FxVapor{l}{i}', p, 'Sapo'); grumo(m, p, .040, BLANCO, 'Tela', 80 + i, n=7)
    p = V(.120, .905, .130); C('FxVena', p); [m.tubo([p + rz(a) @ V(.010, .034, 0), p + rz(a) @ V(.013, .013, .004), p + rz(a) @ V(.034, .010, 0)], [.0068, .0085, .0068], BLANCO, 'FxRojo', n=5) for a in (0, math.pi/2, math.pi, -math.pi/2)]
    for i, (x, y) in enumerate(((-.20, 1.05), (.20, 1.02), (.02, 1.13), (-.05, .98))):
        p = V(x, y, .10); C(f'FxCorazon{i}', p, 'Sapo'); H = [(16*math.sin(t)**3, 13*math.cos(t) - 5*math.cos(2*t) - 2*math.cos(3*t) - math.cos(4*t)) for t in (TAU*j/22 for j in range(22))]; m.loft([np.array([p + V(a*.0026*k, (b + 1.5)*.0026*k, z) for a, b in H]) for k, z in ((.55, -.016), (1, -.008), (1, .008), (.55, .016))], BLANCO, 'FxRosa', jit=0)
        C(f'FxBrillo{i}', p, 'Sapo')
        for mat, k, z in (('FxSol', 1.0, .004), ('Brillo', .55, .009)): P = [p + V(math.cos(a)*r*k, math.sin(a)*r*k, 0) for a, r in ((TAU*j/8, .062 if j % 2 == 0 else .013) for j in range(8))]; plana(m, P, z*2.2, mat)
    for i in range(3):
        p = V(.26 + .06*i, 1.0 + .09*i, .10); C(f'FxNota{i}', p, 'Sapo'); m.loft([ovalo(p + Z*z, uni(V(1, .35, 0)), uni(V(-.35, 1, 0)), .020, .014, n=9) for z in (-.008, .008)], BLANCO, 'FxSol', jit=0); m.tubo([p + V(.018, .006, 0), p + V(.018, .075, 0), p + V(.045, .055, 0)], [.0052, .0052, .0040], BLANCO, 'FxSol', n=5, jit=0)
        p = V(.22 + .075*i, .98 + .075*i, .08); C(f'FxZzz{i}', p, 'Sapo'); h = .026 + .009*i; [m.tubo([p + V(*q), p + V(*r)], [h*.24]*2, BLANCO, 'FxLila', n=6, jit=0) for q, r in (((-h, h, 0), (h, h, 0)), ((h, h, 0), (-h, -h, 0)), ((-h, -h, 0), (h, -h, 0)))]
    p = V(0, 1.16, .06); C('FxExclama', p, 'Sapo'); palabra(m, p, '!', .17, 'FxRojo', BLANCO); p = V(.10, 1.14, .06); C('FxPregunta', p, 'Sapo'); palabra(m, p, '?', .17, 'FxSol', BLANCO); p = V(0, 1.14, .10); C('FxCroac', p, 'Sapo'); palabra(m, p, 'CROAC!', .17, 'FxSol', BLANCO, gira=6, crece=.07); p = V(0, 1.10, .08); C('FxToc', p, 'Sapo'); palabra(m, p, 'TOC!', .09, 'FxSol', BLANCO, gira=8); p = V(0, 0, 0); C('FxPum', p, 'Sapo'); palabra(m, p, 'PUM!', .22, 'FxSol', BLANCO, sombra=R2, gira=7, crece=.10); p = V(0, 0, 0); C('FxPuf', p, 'Sapo'); palabra(m, p, 'PUF!', .13, 'FxLila', BLANCO, gira=-6, crece=.08)
    p = V(0, 1.14, .02); C('FxNube', p, 'Sapo'); [grumo(m, p + V(x, y, z), r, lil_(M3, M1), 'Tela', 90 + i, n=9) for i, (x, y, z, r) in enumerate(((0, 0, 0, .075), (.085, -.010, .010, .058), (-.085, -.008, 0, .060), (.040, .030, .020, .050), (-.045, .028, -.010, .052)))]; [m.tubo([p + V(x, -.080, z), p + V(x - .010, -.115, z)], [.0050, .0035], BLANCO, 'FxAgua', n=5, jit=0) for x, z in ((-.09, .02), (-.03, .04), (.03, 0), (.09, .03))]
    q = cara_(14, 7, .006); C('FxMoco', q); bola(m, q + V(.004, -.012, .042), .045, BLANCO, 'FxAgua', n=11); m.gema(q + V(-.012, .008, .080), Z, .010, .004, BLANCO, 'Brillo', n=6)
    q = cara_(40, boca_el(40) - 1, .006); C('FxBaba', q); G(q - Y*.045, .110, .016, 'FxAgua')
    C('FxMosca', (0, 0, 0), 'Sapo'); bola(m, (0, 0, 0), (.016, .014, .022), NEGRO, 'Tela', n=8); [m.gema(V(x*.011, .007, .017), uni(V(x, .3, 1)), .009, .007, R1, 'Oro', n=7) for x in (1, -1)]
    for s, l in ((1, 'D'), (-1, 'I')): C('FxAla' + l, V(s*.005, .012, -.002), 'FxMosca'); m.piezas['FxAla' + l]['escala'] = 1.0; m.mechon(V(s*.005, .012, -.002), (s*1.0, .25, -.45), .050, .017, .0015, A0, BLANCO, arriba=Y, mat='Tela')
def lil_(a, b): return lambda c, n, u=0, v=0: mz(a, b, min(1, max(0, .5 + .5*float(n[1]))))

FANTASMAS = [n for l in 'DI' for n in ('Risa' + l, 'Equis' + l, 'Mareo' + l, 'Corazon' + l, 'Llama' + l, 'Falso' + l, 'GriOjo' + l)] + ['OnigiriM', 'Broche'] + [f'Filo{i}' for i in range(4)]          # caras y brillos que esperan escondidos

def construir(con_clips=False, solo=None):
    m = Modelo('Sapo_ninja', 11); materiales(m); m.pieza('Sapo', (0, 0, 0)); tronco(m); cabeza(m); grillo(m); brazos(m); piernas(m); equipo(m); estrella(m); efectos(m)
    if con_clips: hornear_luz(m); import shinobi_clips; shinobi_clips.animar(m, solo)
    return m
SIN_LUZ = ('Ojo', 'Iris', 'Brillo', 'FxRojo', 'FxNaranja', 'FxSol', 'FxVioleta', 'FxLila', 'FxVeneno', 'FxAgua', 'FxRosa', 'FxAcero', 'Tinta'); QUITA = ('Mascara', 'MascaraB', 'MascaraBaja')
def hornear_luz(m):
    est = [n for n in m.orden if n == 'Estrella' or n.startswith(('Hoja', 'Broche', 'Kunai', 'Onigiri'))]; fx = [n for n in m.orden if n.startswith('Fx') or n in FANTASMAS]; cu = [n for n in m.orden if n not in fx and n not in QUITA and n not in est]
    k = dict(sin_mats=SIN_LUZ, dist=.26, minimo=.42); q = [n for n in QUITA if n in m.piezas]; luz_contacto(m, cu, cu, **k); luz_contacto(m, q, cu + q, **k); luz_contacto(m, est, est, sin_mats=SIN_LUZ, dist=.10, minimo=.55)
    luz_contacto(m, ['FxTronco'], ['FxTronco'], sin_mats=SIN_LUZ, dist=.2, minimo=.5); luz_contacto(m, ['FxPata'], ['FxPata'], sin_mats=SIN_LUZ, dist=1.0, minimo=.42); clones(m)

def clones(m):
    """Tres copias de sombra del propio sapo, ya en pose de ataque y aligeradas: salen del jutsu y se van en humo."""
    import shinobi_poses as sp, shinobi_clips as sc; from shinobi_poses import mano, pie, espejo
    kd, ki = sc.kunai_en(m, 'D'), sc.kunai_en(m, 'I'); atras = dict(cad=(0, -.05, .03), cadg=(30, 10, 0), cin=(8, 0, 0), pec=(12, 6, 0), cab=(-48, -8, 0), pD=pie(-.03, .10, -.34, 0, 50), pI=pie(.03, 0, .22, -4, 0), k0=kd, k1=ki)
    P = [dict(atras, mD=sc.arma('D', (.40, .46, -.20), (.5, .2, -.85), (-.2, -1, 0)), mI=sc.arma('I', (-.16, .50, .42), (.9, .1, .35), (0, -.2, -1))), dict(raiz=(0, .10, 0), cad=(0, 0, 0), cadg=(-8, 0, 0), cin=(-6, 0, 0), pec=(-12, 0, 0), cab=(6, 0, 0), pD=pie(-.02, .14, -.22, 0, 50), pI=pie(.02, .22, .16, 0, 30), k0=kd, k1=ki, mD=sc.arma('D', (.34, .80, .12), (.2, .9, -.35), (-1, .1, .1), inv=False), mI=sc.arma('I', (-.34, .80, .12), (-.2, .9, -.35), (1, .1, .1), inv=False)),
         dict(atras, cadg=(34, -10, 0), pec=(12, -8, 0), cab=(-50, 8, 0), pD=pie(-.03, 0, .22, 4, 0), pI=pie(.03, .10, -.34, 0, 50), mI=sc.arma('I', (-.40, .46, -.20), (-.5, .2, -.85), (.2, -1, 0)), mD=sc.arma('D', (.16, .50, .42), (-.9, .1, .35), (0, -.2, -1)))]
    fuera = set(FANTASMAS) | {'MascaraBaja', 'Lengua', 'Pergamino', 'Amuleto', 'Garfio', 'Onigiri', 'Estuche', 'Bomba0', 'Bomba1', 'Bomba2'}; bri = {'Iris'}; G = .036
    for i, k in enumerate(P):
        c = sp.Cuerpo(m); q = sp.actuar([(0, dict(k, c='enojo'))], vive=0)(0.0); r = sp.Resortes(c); q['viento'] = 1.1
        for _ in range(60): c.resolver(q, 0.0); r.paso(1/60, 1.1, 0.0)
        F, B = [], []
        for n in m.orden:
            if n.startswith(('Fx', 'Gri', 'Cojin')) or n in fuera: continue
            R, o, p0, e = c.W[n], c.pos[n], c.P[n], c.S.get(n, 1.0)
            for pts, nor, col, mt in m.piezas[n]['caras']:
                w = o + ((pts - p0)*e) @ R.T
                if mt in bri: B.append((w, R @ nor))
                elif n not in ('Falso',): t = [w[[0, j, j + 1]] for j in range(1, len(w) - 1)]; F += [(x, float(np.asarray(col, float).mean())) for x in t]
        celda, suma, cuenta = {}, [], []
        def ver(v):
            h = tuple(np.floor(v/G).astype(int))
            if h not in celda: celda[h] = len(suma); suma.append(np.zeros(3)); cuenta.append(0)
            j = celda[h]; suma[j] += v; cuenta[j] += 1; return j
        I = [(ver(t[0]), ver(t[1]), ver(t[2]), l, t) for t, l in F]; C_ = [a/b for a, b in zip(suma, cuenta)]; ya = set(); m.pieza(f'FxClon{i}', (0, 0, 0), 'Sapo', .002)
        for a, b, d, l, t in I:
            if len({a, b, d}) < 3 or frozenset((a, b, d)) in ya: continue
            ya.add(frozenset((a, b, d))); x = np.array([C_[a], C_[b], C_[d]]); nn = np.cross(x[1] - x[0], x[2] - x[0]); L = np.linalg.norm(nn); g = np.cross(t[1] - t[0], t[2] - t[0])
            if L < 1e-9: continue
            nn = nn/L; x, nn = (x, nn) if nn @ g >= 0 else (x[::-1], -nn); z = lim_(l*1.9 - .10); m.cara(x, nn, mz(M4, M0, z), 'Sombra')
        for w, nn in B: m.cara(w + nn*.004, nn, R1, 'FxRojo')
def lim_(x): return min(1.0, max(0.0, x))

def aliviar(ruta, tol=dict(rotation=.0008, translation=.0004, scale=.001)):
    """Borra del .glb las claves de animación que sobran (unir las que quedan no se aparta más que tol). El movimiento es el mismo y el archivo pesa la mitad."""
    import json, struct
    from prismas import _claves_utiles
    b = open(ruta, 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; j = json.loads(b[20:20 + n]); bin_ = b[28 + n:]; ac, bv = j['accessors'], j['bufferViews']; lado = dict(SCALAR=1, VEC2=2, VEC3=3, VEC4=4); antes = len(b)
    def crudo(v): return bin_[v.get('byteOffset', 0):v.get('byteOffset', 0) + v['byteLength']]
    anim = {q[k] for a in j['animations'] for q in a['samplers'] for k in ('input', 'output')}; leer = lambda i: np.frombuffer(crudo(bv[ac[i]['bufferView']]), np.float32, ac[i]['count']*lado[ac[i]['type']], ac[i].get('byteOffset', 0)).reshape(ac[i]['count'], -1)
    buf = bytearray(); V, A, nuevo, ya = [], [], {}, {}
    def pon(x, **k):
        while len(buf) % 4: buf.append(0)
        V.append(dict(k, buffer=0, byteOffset=len(buf), byteLength=len(x))); buf.extend(x); return len(V) - 1
    vistas = {}
    for i, q in enumerate(ac):
        if i in anim: continue
        w = q['bufferView']
        if w not in vistas: vistas[w] = pon(crudo(bv[w]), **{k: v for k, v in bv[w].items() if k not in ('buffer', 'byteOffset', 'byteLength')})
        nuevo[i] = len(A); A.append(dict(q, bufferView=vistas[w]))
    def dato(x, tipo, rango=False):
        x = np.asarray(x, np.float32); h = (tipo, x.tobytes())
        if h not in ya: ya[h] = len(A); A.append(dict(bufferView=pon(x.tobytes()), componentType=5126, count=len(x), type=tipo, **(dict(min=[float(x.min())], max=[float(x.max())]) if rango else {})))
        return ya[h]
    for a in j['animations']:
        for c in a['channels']:
            q = a['samplers'][c['sampler']]; t, y = leer(q['input']), leer(q['output']); tipo = ac[q['output']]['type']
            k = list(_claves_utiles(y.astype(float), tol[c['target']['path']])); q['input'], q['output'] = dato(t[k], 'SCALAR', True), dato(y[k], tipo)
    for me in j['meshes']:
        for p in me['primitives']: p['attributes'] = {k: nuevo[v] for k, v in p['attributes'].items()}; p.update({'indices': nuevo[p['indices']]} if 'indices' in p else {})
    for pi in j.get('skins', ()): pi['inverseBindMatrices'] = nuevo[pi['inverseBindMatrices']]
    j['accessors'], j['bufferViews'], j['buffers'] = A, V, [dict(byteLength=len(buf))]; J = json.dumps(j, separators=(',', ':')).encode(); J += b' '*(-len(J) % 4); buf.extend(b'\0'*(-len(buf) % 4))
    open(ruta, 'wb').write(struct.pack('<III', 0x46546C67, 2, 28 + len(J) + len(buf)) + struct.pack('<II', len(J), 0x4E4F534A) + J + struct.pack('<II', len(buf), 0x004E4942) + bytes(buf)); return f'{antes/1e6:.1f} -> {os.path.getsize(ruta)/1e6:.1f} MB'

if __name__ == '__main__':
    a = sys.argv[1:]; f = a[0] if a else SALIDA; cl = a[1] if len(a) > 1 else ''
    if cl == '-': m = construir(); hornear_luz(m)
    else: m = construir(True, set(cl.split(',')) if cl else None)
    print(m.escribir(f), aliviar(f), len(m.orden), 'piezas', len([n for n in m.orden if not n.startswith('Fx')]), 'del cuerpo')
