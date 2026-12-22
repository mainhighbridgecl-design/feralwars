"""Cuervo Agorero (Pueblo Tejado, Nv 5), diseñado desde cero: un ave de verdad, con su propio esqueleto.

Quién es: el que anuncia la desgracia del pueblo. Se para en los tejados, tira cartas de tarot y le dice a cada gato qué mala suerte
le toca... y es el más supersticioso de todos: si la carta mala le sale a él, entra en pánico. Disfruta asustar: se ríe a graznidos.
Lo que lleva encima lo cuenta: sombrero de copa raído y parchado con una vela derretida en el ala (nunca se apaga del todo), una
carta y una pluma con punta roja en la cinta, manto deshilachado con forro rojo, collar de huesos con un ojo rojo que brilla y dos
llaves, y un morral con su baraja. Lo sigue una polilla calavera que se posa en el sombrero.

Cuerpo: plumas negras con brillo violeta, plumas erizadas en la garganta (como los cuervos grandes), pico grueso y curvo, ojos rojos
con párpados y cejas de plumas, alas armadas en tres tramos (brazo, antebrazo y mano) que se pliegan sobre el cuerpo y se abren
enteras para volar o atacar, patas de ave con garras. Solo unas plumas cortas atrás, como cualquier pájaro: sin cola de animal.

Las piezas Fx (cartas, plumas sueltas, aros, el sello del maleficio...) esperan escondidas en escala 0.002; las usan agorero_clips.py.

Uso: python3 herramientas/agorero.py [salida.glb] [Clip1,Clip2]   (por defecto arte3d/pruebas/cuervo/Cuervo_agorero.glb)
"""
import math, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from prismas import *

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
X, Y, Z = V(1, 0, 0), V(0, 1, 0), V(0, 0, 1); TAU = 2*math.pi

P0, P1, P2, P3, P4, P5 = (rgb(c) for c in ('#77709a', '#524c70', '#3a3552', '#28243b', '#1a1727', '#0f0d17'))          # plumas: negro con brillo violeta
G0, G1, G2 = (rgb(c) for c in ('#8c8796', '#67626f', '#433f49'))                                                       # garganta y pecho, gris violáceo
PICO0, PICO1, PICO2 = (rgb(c) for c in ('#7b7784', '#4a4752', '#25232a'))
PATA0, PATA1, PATA2 = (rgb(c) for c in ('#5d5a63', '#3f3c45', '#232127'))
OJO0, NEGRO, BLANCO = rgb('#f3e3b0'), rgb('#120f12'), rgb('#fff8ea')
ROJO, ROJO2, ROJO3 = rgb('#ff2828'), rgb('#b01a1c'), rgb('#5e0d10')
FIELTRO0, FIELTRO1, FIELTRO2 = (rgb(c) for c in ('#4d4558', '#352f3e', '#211d28'))
MANTO0, MANTO1, FORRO = rgb('#3a2f45'), rgb('#241d2c'), rgb('#7a1418')
CERA0, CERA1 = rgb('#f2e6c6'), rgb('#c9b78e')
HUESO0, HUESO1 = rgb('#efe6cf'), rgb('#bfb193')
CUERO0, CUERO1, CUERO2 = rgb('#6e4a35'), rgb('#4b3122'), rgb('#2e1d14')
ORO0, ORO1 = rgb('#e9c46a'), rgb('#9c7a2e')
PARCHE0, PARCHE1 = rgb('#4f5a3c'), rgb('#6b4a3a')
POL0, POL1, POL2 = rgb('#d9b25a'), rgb('#6e5230'), rgb('#2a2018')
HILO = rgb('#c9b78e')
PLUMA = ((0, .35), (.18, .88), (.70, 1.0), (.92, .62), (1, .12))
CORTA = ((0, .55), (.40, 1.0), (1, .15))


def materiales(m):
    m.material('Pelo', (0.5, 0.5, 0.5), rug=0.8)
    m.material('Nuez', (0.5, 0.5, 0.5), met=0.35, rug=0.35)          # lustre (pico, cristal, metal)
    m.material('Brillo', (0.03, 0.03, 0.03), emis=(1.0, 0.97, 0.92), fuerza=1.0, rug=0.7)
    m.material('Iris', (0.04, 0.01, 0.01), emis=(1.0, 0.16, 0.12), fuerza=1.0, rug=0.5)
    m.material('FxSol', (0.03, 0.02, 0.01), emis=(1.0, 0.70, 0.30), fuerza=1.0, rug=0.7)
    m.material('FxNaranja', (0.03, 0.02, 0.01), emis=(1.0, 0.42, 0.10), fuerza=1.0, rug=0.7)
    m.material('FxRojo', (0.03, 0.01, 0.01), emis=(1.0, 0.10, 0.07), fuerza=1.0, rug=0.7)
    m.material('FxVioleta', (0.02, 0.01, 0.03), emis=(0.62, 0.22, 1.0), fuerza=1.0, rug=0.7)


def pluma(m, p0, d, L, w, c0, c1, arriba=Y, dobla=(0, 0, 0), perfil=PLUMA, t=.0055):
    m.mechon(p0, d, L, w, t, c0, c1, arriba=arriba, dobla=dobla, perfil=perfil, quilla=.35)


# ------------------------------------------------------------------------------ cuerpo
EJE = uni(V(0, 1, .30)); BASE = V(0, .165, -.035); ADELANTE = uni(np.cross(X, EJE))
TRONCO = [(0, .040, .040, .040), (.030, .100, .110, .100), (.080, .146, .162, .140), (.150, .166, .186, .156), (.230, .160, .180, .150), (.300, .140, .150, .130), (.360, .110, .112, .100), (.410, .076, .076, .070), (.440, .050, .050, .050)]
def en_tronco(t): return BASE + EJE*t

def color_tronco(u, k, c, n):
    f = float(np.dot(n, ADELANTE)); s = max(0.0, float(np.dot(n, uni(V(-.5, .7, -.3)))))
    if f > .35: return mz(mz(G2, G1, min(1, max(0, (c[1] - .22)/.25))), G0, .25*s)          # pecho gris violáceo
    return mz(mz(P4, P3, .5 + .5*float(n[1])), P1, .45*s)

def tronco(m):
    m.pieza('Cuervo', (0, 0, 0)); m.pieza('Cuerpo', (0, .300, 0), 'Cuervo')
    m.loft([ovalo(en_tronco(t), X, ADELANTE, rx, rf, rb, n=16, p=2.2) for t, rx, rf, rb in TRONCO], color_tronco, jit=.04)
    # plumaje en capas: escamas de plumas que bajan por el cuerpo, del cuello a la panza
    for k_, t in enumerate(np.linspace(.415, .05, 11)):
        n_ = int(round(11 + 7*math.sin(math.pi*min(1, (t - .02)/.42)))); L = .050 + .040*math.sin(math.pi*min(1, (t - .02)/.42))
        c = en_tronco(t)
        for i in range(n_):
            g = TAU*(i + .5*(k_ % 2))/n_; o = X*math.sin(g) + ADELANTE*math.cos(g)
            q = m.pegar(['Cuerpo'], [c + o*.6], [-o], .8)[0]
            if q is None: continue
            p, nn = q; adelante = float(np.dot(o, ADELANTE)); d = uni(-EJE + o*.35)
            c0 = mz(G2, P3, .5) if adelante > .55 else mz(P5, P4, .5); c1 = mz(G2, G1, .4) if adelante > .55 else mz(P3, P1, .35)
            pluma(m, p - EJE*.004, uni(-EJE + o*.12), L*.80, .030, c0, c1, arriba=nn, dobla=nn*.03, perfil=CORTA)

def garganta(m):
    """Plumas erizadas de la garganta, como barba de cuervo grande: se esponjan cuando grazna."""
    m.pieza('Cuello', (0, .555, .070), 'Cuerpo')
    m.loft([ovalo(V(0, y, z), X, Z, r, r*1.05, n=12, p=2.2) for y, z, r in ((.540, .060, .090), (.585, .080, .085), (.625, .095, .078))], lambda u, k, c, n: P3 if n[2] < .3 else G2, jit=.04)
    m.pieza('Barba', (0, .600, .140), 'Cuello')
    for i in range(11):
        f = (i - 5)/5; p = V(f*.060, .615 - .010*abs(f), .150 - .030*abs(f)); d = uni(V(f*.45, -1, .45))
        pluma(m, p, d, .085 - .018*abs(f), .020, P3, mz(P1, G1, .3), arriba=uni(V(0, .2, 1)), dobla=V(0, 0, .04), perfil=((0, .5), (.3, 1.0), (1, .05)))
    for i in range(7):
        f = (i - 3)/3; p = V(f*.040, .585, .158); pluma(m, p, uni(V(f*.3, -1, .25)), .070, .016, P2, P0, arriba=Z, perfil=((0, .5), (.4, 1), (1, 0)))


# ------------------------------------------------------------------------------ cabeza
HC = V(0, .720, .095)
CRANEO = [(-.150, .050, .050, .050, 0), (-.122, .110, .112, .100, 0), (-.060, .146, .152, .128, 0), (0, .156, .160, .138, 0), (.060, .150, .150, .128, -.004), (.108, .122, .120, .108, -.010), (.145, .086, .082, .076, -.018), (.168, .046, .044, .040, -.024)]
def color_cabeza(u, k, c, n):
    s = max(0.0, float(np.dot(n, uni(V(-.4, .8, .2))))); y = c[1] - HC[1]
    if y < -.085 and n[2] > -.3: return mz(G2, P3, .4)
    return mz(mz(P4, P3, .5 + .5*float(n[1])), P0, .50*s**1.5)

def cabeza(m):
    m.cabeza_c = HC.copy(); m.pieza('Cabeza', (0, .632, .085), 'Cuello')
    m.loft([ovalo(HC + V(0, dy, z), X, Y, w, a, b, n=18, p=2.15) for z, w, a, b, dy in CRANEO], color_cabeza, jit=.03)
    # pico: grueso en la base, curvo, con la punta en gancho
    PICO = [(.110, -.018, .066, .052, .022), (.170, -.024, .058, .044, .018), (.235, -.033, .044, .032, .012), (.295, -.046, .030, .022, .008), (.345, -.064, .016, .012, .005), (.372, -.086, .006, .004, .003)]
    cpico = lambda u, k, c, n: mz(mz(PICO2, PICO1, min(1, max(0, .5 + float(n[1])))), PICO0, max(0.0, float(n[1]) - .55)*1.6)
    m.loft([ovalo(HC + V(0, y, z), X, Y, w, a, b, n=12, p=2.3) for z, y, w, a, b in PICO], cpico, 'Nuez', jit=0)
    for s in (1, -1):
        m.gema(HC + V(s*.024, -.008, .205), uni(V(s*.6, .6, .5)), .0070, .0018, NEGRO, 'Pelo', n=6, h2=.002, aplana=.45)          # narina
        for i in range(5): pluma(m, HC + V(s*(.008 + .011*i), .008 + .004*i, .132 - .007*i), uni(V(s*.12, -.10, 1)), .072 - .008*i, .012, P3, P1, arriba=Y, dobla=V(0, -.08, 0), perfil=((0, 1), (1, .15)))          # cerdas
        m.gema(HC + V(s*.060, -.040, .118), uni(V(s, -.1, .5)), .011, .003, PICO2, 'Pelo', n=6)          # comisura
    m.pieza('PicoInf', HC + V(0, -.040, .118), 'Cabeza')
    m.loft([ovalo(HC + V(0, y, z), X, Y, w, a, b, n=10, p=2.3) for z, y, w, a, b in ((.115, -.044, .058, .006, .022), (.190, -.050, .046, .006, .017), (.262, -.060, .030, .005, .011), (.318, -.072, .014, .003, .005))],
           lambda u, k, c, n: ROJO3 if n[1] > .5 else mz(PICO2, PICO1, .4), 'Nuez', jit=0)
    m.loft([ovalo(HC + V(0, -.043, z), X, Y, w, .004, .004, n=8, p=2) for z, w in ((.125, .028), (.185, .024), (.230, .012))], rgb('#8a2a36'))          # lengua
    nuca(m)
    for z, n_, L, k in ((-.125, 11, .052, 0), (-.095, 13, .056, .15), (-.062, 15, .060, .3), (-.028, 15, .058, .6), (.008, 13, .054, .8), (.038, 9, .046, .9)):          # plumitas de la cabeza, peinadas hacia atrás
        for i in range(n_):
            g = math.pi*(.12 + .76*i/(n_ - 1)); o = V(math.cos(g), math.sin(g)*.95, 0)
            q = m.pegar(['Cabeza'], [HC + V(0, 0, z) + o*.5], [-o], .8)[0]
            if q is None: continue
            p, nn = q; pluma(m, p + nn*.002, uni(V(0, -.15, -1) - nn*.2 + o*.10), L, .028, P4, mz(P2, P0, .25 + .35*max(0.0, float(o[1]))), arriba=nn, dobla=nn*.02, perfil=CORTA)

    for z, n_, L in ((-.120, 9, .048), (-.085, 11, .052), (-.045, 11, .050), (-.005, 9, .046), (.035, 7, .040)):          # mejillas y nuca baja, peinadas hacia atrás y abajo
        for i in range(n_):
            g = -math.pi*(.10 + .80*i/(n_ - 1)); o = V(math.cos(g), math.sin(g)*.95, 0)
            if z > 0 and abs(o[0]) < .35: continue
            q = m.pegar(['Cabeza'], [HC + V(0, 0, z) + o*.5], [-o], .8)[0]
            if q is None: continue
            p, nn = q; pluma(m, p + nn*.002, uni(V(0, -.35, -1) - nn*.2 + o*.12), L, .026, P4, mz(P3, P1, .4), arriba=nn, dobla=nn*.02, perfil=CORTA)

    for r_, n_ in ((.085, 10), (.045, 6), (.0, 1)):          # coronilla de atrás: un remolino de plumas tapa el fondo del cráneo
        for i in range(n_):
            g = TAU*i/max(1, n_) + .3*r_; o = V(math.cos(g)*r_, math.sin(g)*r_, 0)
            q = m.pegar(['Cabeza'], [HC + o + V(0, 0, -.30)], [Z], .8)[0]
            if q is None: continue
            p, nn = q; pluma(m, p + nn*.002, uni(V(0, -.8, -.6) + o*3), .052, .028, P4, mz(P3, P1, .3), arriba=nn, dobla=nn*.02, perfil=CORTA)

def nuca(m):
    """Penacho desgreñado en la nuca, que asoma por debajo del sombrero."""
    m.pieza('Nuca', HC + V(0, .060, -.130), 'Cabeza')
    for i in range(9):
        f = (i - 4)/4; p = HC + V(f*.080, .050 - .020*abs(f), -.130 + .020*abs(f)); d = uni(V(f*.55, .25 - .2*abs(f), -1))
        pluma(m, p, d, .110 - .020*abs(f), .024, P4, P1, arriba=uni(V(0, 1, -.3)), dobla=V(0, -.06, 0), perfil=((0, .5), (.3, 1), (.8, .7), (1, .05)))

OJO = dict(r=.054, hondo=.030)
def ojos(m):
    m.ojo = {}
    for l, s in (('D', 1), ('I', -1)):
        p = m.pegar(['Cabeza'], [HC + V(s*.090, .026, .6)], [uni(V(-s*.35, 0, -1))], 1.0)[0][0]; e = uni(V(s*.48, .05, 1)); S, N = marco(e, Y); c = p - e*OJO['hondo']; r = OJO['r']
        m.ojo[l] = dict(c=c, e=e, S=S, N=N)
        m.pieza('Ojo' + l, c, 'Cabeza')
        dirp = lambda a, g: e*math.cos(math.radians(a)) + (S*math.cos(g) + N*math.sin(g))*math.sin(math.radians(a))
        Q = [np.array([c + dirp(a, TAU*(k + .5)/16)*r for k in range(16)]) for a in (0, 12, 26, 40, 56, 72, 90, 110, 130, 150, 170, 180)]
        def pinta(u, k, x, n_, c=c, e=e):
            a = math.degrees(math.acos(min(1, max(-1, float(np.dot(uni(x - c), e))))))
            return NEGRO if a < 13 else (ROJO if a < 30 else (ROJO3 if a < 34 else OJO0))
        m.loft(Q, pinta, 'Pelo', tapas=(False, False), jit=0, jit_p=0)
        m.loft([np.array([c + dirp(a, TAU*(k + .5)/16)*r*1.004 for k in range(16)]) for a in (0, 12, 27, 31)], lambda u, k, x, n_: NEGRO if u < .4 else ROJO, 'Iris', tapas=(False, False), jit=0, jit_p=0)          # el rojo brilla
        m.en('Cabeza')
        for a, b, rr in ((-16, 20, .0130), (15, -14, .0060)): d = uni(e + S*math.tan(math.radians(a)) + N*math.tan(math.radians(b))); m.gema(c + d*r*1.02, d, rr, .0012, BLANCO, 'Brillo', n=7, h2=.002, arriba=N)
        m.pieza('Parpado' + l, c, 'Cabeza')          # párpado de arriba: casquete que baja girando sobre S
        m.loft([np.array([c + (e*math.cos(math.radians(a))*math.cos(math.radians(g)) + S*math.sin(math.radians(g))*math.cos(math.radians(a)) + N*math.sin(math.radians(a)))*r*1.07 for g in np.linspace(-95, 95, 13)]) for a in (190, 150, 115, 90, 70, 48, 30, 22)],
               lambda u, k, x, n_: P1 if u > .9 else P3, tapas=(False, False), jit=.02, jit_p=0)
        m.pieza('Ceja' + l, c + N*r*1.05 - e*.010, 'Cabeza')          # ceja de plumas: se baja hacia el pico cuando está enojado
        for i in range(6):          # de la punta de adentro (junto al pico) hacia afuera y arriba: ceño de cuervo
            f = i/5; q0 = c + N*r*(.98 + .14*math.sin(f*math.pi)) - S*s*r*(.95 - 1.9*f) + e*.006
            pluma(m, q0, uni(S*s*.85 + N*(.25 + .3*f) - e*.30), .055 + .030*f, .019, P5, mz(P3, P1, .5), arriba=uni(N + e*.4), dobla=-N*.05, perfil=((0, .6), (.35, 1), (1, .1)))


def colgante(m):
    """Collar de cordel con huesitos, dos llaves y un ojo rojo engarzado en hueso, que brilla."""
    m.en('Cuerpo'); c = V(0, .520, .055)
    m.tubo([c + V(.118*math.sin(a), -.020*math.cos(a), .108*math.cos(a)) for a in np.linspace(0, TAU, 19)], [.0055]*19, CUERO2, n=5, tapas=(False, False))
    for a in (-.9, -.5, .5, .9):          # huesitos en el cordel
        q = c + V(.120*math.sin(a), -.020*math.cos(a), .110*math.cos(a)); d = uni(V(math.cos(a), 0, -math.sin(a)))
        m.tubo([q - d*.013, q + d*.013], [.0050, .0050], HUESO0, n=5); [m.gema(q + d*k*.015, d, .0072, .0040, HUESO0, 'Pelo', n=6) for k in (1, -1)]
    o = V(0, .470, .190); m.pieza('Colgante', V(0, .505, .175), 'Cuerpo')
    m.tubo([V(0, .505, .172), o + V(0, .026, 0)], [.0035, .0035], CUERO2, n=4)
    m.tubo([o + V(.026*math.sin(a), .026*math.cos(a), 0) for a in np.linspace(0, TAU, 13)], [.0060]*13, HUESO0, n=5, tapas=(False, False))          # marco de hueso
    for a in (0, 1.6, 3.14, 4.7): m.gema(o + V(.030*math.sin(a), .030*math.cos(a), .002), uni(V(math.sin(a), math.cos(a), .3)), .0080, .010, HUESO1, 'Pelo', n=5)          # puntas
    m.gema(o + Z*.004, Z, .019, .008, ROJO, 'Iris', n=12, h2=.004); m.gema(o + Z*.012, Z, .0065, .002, NEGRO, 'Pelo', n=8); m.gema(o + V(-.007, .007, .013), Z, .004, .001, BLANCO, 'Brillo', n=5)
    for s, y in ((1, -.050), (-1, -.044)):          # dos llaves viejas
        k0 = o + V(s*.020, y + .020, -.004); m.tubo([k0 + V(.008*math.sin(a), .008*math.cos(a), 0) for a in np.linspace(0, TAU, 9)], [.0026]*9, ORO1, 'Nuez', n=4, tapas=(False, False))
        m.tubo([k0 - V(0, .008, 0), k0 - V(0, .040, 0)], [.0028, .0028], ORO1, 'Nuez', n=4); m.caja(k0 - V(-s*.006, .034, 0), X, Y, Z, (.006, .004, .002), ORO1, 'Nuez')


def morral(m):
    """Morral de cuero con su baraja: asoman cartas de tarot de dorso negro y borde rojo. La correa le cruza el pecho."""
    m.pieza('Morral', V(-.150, .330, .080), 'Cuerpo'); c = V(-.165, .285, .085)
    P = []
    for t in np.linspace(0, 1, 15):          # correa: del hombro derecho a la cadera izquierda, pegada al cuerpo
        y = .505 - .200*t; x = .110 - .260*t; q = m.pegar(['Cuerpo'], [V(x, y, .6)], [-Z], .9)[0]
        if q is not None: P.append(q[0] + q[1]*.006)
    m.en('Morral'); m.tubo(P, [.0085]*len(P), CUERO1, n=5)
    m.loft([ovalo(c + Y*y, X, Z, w, w*.55, n=12, p=2.4) for y, w in ((-.048, .020), (-.040, .050), (-.010, .058), (.026, .056), (.040, .050))], lambda u, k, x, n_: mz(CUERO1, CUERO0, max(0.0, float(n_[0]) + float(n_[2]))*.5), jit=.05)
    for i, (dx, a) in enumerate(((-.022, -14), (.000, 4), (.020, 16))):          # cartas
        g = math.radians(a); u = uni(V(math.sin(g), math.cos(g), 0)); q = c + V(dx, .060, .006*i)
        m.caja(q, uni(np.cross(u, Z)), u, Z, (.017, .026, .0018), lambda uu, k, x, n_: NEGRO if abs(n_[2]) > .5 else ROJO2, b=.15)
        m.gema(q + Z*.003, Z, .006, .001, ROJO, 'Iris', n=4, arriba=u)
    m.pieza('TapaMorral', c + V(0, .040, .030), 'Morral')
    m.caja(c + V(0, .018, .034), X, uni(V(0, 1, -.15)), uni(V(0, .15, 1)), (.056, .030, .004), lambda u, k, x, n_: mz(CUERO2, CUERO0, max(0.0, float(n_[1]))*.6), b=.3)
    m.gema(c + V(0, .002, .041), Z, .010, .004, ORO1, 'Nuez', n=8); m.trazo([q for q in m.pegar(['TapaMorral'], [c + V(x, .010, .3) for x in (-.040, 0, .040)], [-Z]*3, .5) if q is not None], .0016, .0010, HILO, 'Pelo')


def manto(m):
    """Manto corto y deshilachado sobre los hombros, negro violáceo con forro rojo; las tiras de atrás cuelgan y se mueven solas."""
    m.pieza('Manto', V(0, .560, -.010), 'Cuerpo')
    def arco(y, r, rz, z0, g0=-150, g1=150, n=17):
        A = []
        for g in np.linspace(math.radians(g0), math.radians(g1), n): A.append(V(r*math.sin(g), y, z0 + rz*math.cos(g)))
        return A
    capas = [(.585, .108, .100, .055), (.545, .160, .150, .030), (.500, .196, .182, .010), (.462, .212, .196, -.005)]
    for j in range(len(capas) - 1):
        a, b = arco(*capas[j]), arco(*capas[j + 1])
        for i in range(len(a) - 1):
            q = np.array([a[i], a[i + 1], b[i + 1], b[i]]); n = uni(np.cross(q[1] - q[0], q[3] - q[0])); fuera = uni(V(q[0][0], 0, q[0][2] - .02))
            n = n if np.dot(n, fuera) > 0 else -n; q2 = q if np.dot(np.cross(q[1] - q[0], q[2] - q[0]), n) > 0 else q[::-1]
            col = mz(MANTO1, MANTO0, .35 + .3*(i % 2))*(1 + m.az.uniform(-.05, .05)); m.cara(q2 + n*.003, n, np.clip(col, 0, 1), 'Pelo'); m.cara(q2[::-1] - n*.003, -n, FORRO, 'Pelo')
    for i, g in enumerate(np.linspace(-150, 150, 9)):          # flecos del borde
        if abs(g) < 60: continue
        r = math.radians(g); q = V(.212*math.sin(r), .465, -.005 + .196*math.cos(r)); o = uni(V(math.sin(r), 0, math.cos(r)))
        m.mechon(q, uni(V(0, -1, 0) + o*.25), .040 + .020*(i % 2), .012, .003, MANTO1, MANTO0, arriba=o)
    for i, g in enumerate((-152, -126, -100, 100, 126, 152, 180)):          # tiras largas de atrás
        r = math.radians(g); q = V(.205*math.sin(r), .470, -.005 + .190*math.cos(r)); o = uni(V(math.sin(r), 0, math.cos(r)))
        m.pieza(f'Tira{i}', q, 'Manto'); L = .120 + .030*((i*7) % 3)
        m.mechon(q, uni(V(0, -1, 0) + o*.22), L, .022, .004, MANTO1, MANTO0, arriba=o, dobla=o*.05, perfil=((0, 1), (.6, .9), (.8, .5), (.9, .8), (1, .2)))
        m.mechon(q - o*.004, uni(V(0, -1, 0) + o*.20), L*.9, .019, .003, FORRO, ROJO3, arriba=-o, perfil=((0, 1), (.7, .8), (1, .2)))
    m.gema(V(0, .565, .150), Z, .018, .008, ORO1, 'Nuez', n=8); m.gema(V(0, .565, .157), Z, .009, .003, ROJO2, 'Nuez', n=6)          # broche


# ------------------------------------------------------------------------------ alas (armadas abiertas, hacia +x; los clips las pliegan)
def alas(m):
    m.ala = {}
    for l, s in (('D', 1), ('I', -1)):
        H = V(s*.140, .470, -.030); E = H + V(s*.165, -.004, -.012); W = E + V(s*.140, .004, .010); T = W + V(s*.070, 0, -.004)
        m.ala[l] = dict(H=H, E=E, W=W, T=T)
        m.pieza('Ala' + l, H, 'Cuerpo'); m.hueso(H, E, [(-.10, .028, .030, .026), (.3, .030, .032, .026), (.8, .022, .024, .020), (1.08, .018, .018, .016)], lambda u, k, c, n: mz(P3, P1, max(0.0, float(n[1]))*.6), n=8)
        for i in range(5):          # terciarias
            f = i/4; p = mz(H, E, .15 + .80*f) + V(0, .006, -.010); pluma(m, p, uni(V(s*.10, -.04, -1)), .150 + .015*f, .040, P4, mz(P2, P0, .25), dobla=V(0, -.02, 0))
        for i in range(6):          # cobertoras del brazo
            f = i/5; p = mz(H, E, .05 + .90*f) + V(0, .016, .006); pluma(m, p, uni(V(s*.18, .02, -1)), .090, .036, P3, P1, perfil=CORTA)
        m.pieza('Codo' + l, E, 'Ala' + l); m.hueso(E, W, [(-.08, .020, .022, .018), (.4, .019, .021, .017), (1.06, .016, .017, .015)], lambda u, k, c, n: mz(P3, P1, max(0.0, float(n[1]))*.6), n=8)
        for i in range(8):          # secundarias
            f = i/7; p = mz(E, W, .04 + .92*f) + V(0, .004, -.008); pluma(m, p, uni(V(s*(.06 + .06*f), -.03, -1)), .205 - .010*f, .046, P4, mz(P2, P0, .30), dobla=V(0, -.03, 0))
        for i in range(8):          # cobertoras mayores y menores
            f = i/7; p = mz(E, W, .02 + .95*f) + V(0, .014, .004); pluma(m, p, uni(V(s*(.10 + .06*f), .02, -1)), .112, .038, P3, mz(P1, P0, .3), perfil=CORTA)
            if i % 2 == 0: pluma(m, p + V(0, .008, .010), uni(V(s*.16, .03, -1)), .060, .030, P2, P0, perfil=CORTA)
        m.pieza('Mano' + l, W, 'Codo' + l); m.hueso(W, T, [(-.10, .016, .018, .014), (.5, .013, .014, .012), (1.0, .006, .006, .006)], P2, n=7)
        for i in range(9):          # primarias: abanico de la punta, las de afuera más largas y separadas como dedos
            f = i/8; p = mz(W, T, .05 + .95*f) + V(0, .002, -.004)
            d = uni(V(s*(.10 + .95*f), -.03 - .03*f, -1 + .78*f)); L = .225 + .110*f - .040*f*f
            pluma(m, p, d, L, .040 - .010*f, P4, mz(P2, P0, .25 + .15*f), dobla=V(0, -.04*f, 0), perfil=((0, .35), (.18, .85), (.62, 1.0), (.88, .62), (1, .08)) if f > .6 else PLUMA)
        for i in range(6): f = i/5; pluma(m, mz(W, T, .05 + .85*f) + V(0, .014, .006), uni(V(s*(.25 + .5*f), .02, -1 + .5*f)), .085, .030, P3, P1, perfil=CORTA)
        pluma(m, W + V(0, .016, .012), uni(V(s*.3, .1, -.6)), .060, .020, P2, P0, perfil=CORTA)          # álula


# ------------------------------------------------------------------------------ patas y plumas de atrás
def patas(m):
    m.pata = {}
    for l, s in (('D', 1), ('I', -1)):
        H = V(s*.070, .250, -.010); K = V(s*.074, .150, .040); A = V(s*.076, .022, .000); m.pata[l] = dict(H=H, K=K, A=A)
        m.pieza('Muslo' + l, H, 'Cuerpo'); m.hueso(H, K, [(-.1, .040, .042, .040), (.5, .044, .046, .044), (1.05, .030, .030, .030)], P3, n=9)
        for i in range(9):          # calzones de plumas
            g = TAU*i/9; o = V(math.sin(g), 0, math.cos(g)); p = mz(H, K, .25) + o*.040
            pluma(m, p, uni(V(0, -1, 0) + o*.35), .090, .028, P4, P2, arriba=o, perfil=CORTA)
        m.pieza('Tarso' + l, K, 'Muslo' + l)
        m.hueso(K, A, [(-.05, .016, .017, .016), (.5, .013, .014, .013), (1.0, .012, .013, .012)], lambda u, k, c, n: mz(PATA1, PATA0, max(0.0, float(n[2]))*.6), n=8)
        for t in np.linspace(.15, .92, 7): m.tubo([mz(K, A, t) + V(.0155*math.sin(a), 0, .0155*math.cos(a)) for a in np.linspace(-1.9, 1.9, 7)], [.0022]*7, PATA2, n=4, tapas=(False, False))          # escamas
        m.pieza('Pie' + l, A, 'Tarso' + l)
        for g, L in ((-28, .072), (0, .084), (28, .070), (180, .048)):          # tres dedos adelante y uno atrás, con garras
            d = uni(V(math.sin(math.radians(g)) + s*.0, -.02, math.cos(math.radians(g)))); q = A + V(0, -.006, 0)
            m.tubo([q, q + d*L*.5 + V(0, -.004, 0), q + d*L + V(0, -.010, 0)], [.0120, .0100, .0075], [PATA1, PATA0], n=6)
            m.mechon(q + d*L + V(0, -.010, 0), uni(d - Y*.6), .028, .0060, .0060, NEGRO, PATA2, arriba=Y, perfil=((0, 1), (1, 0)))
            for t in (.3, .65): m.tubo([q + d*L*t + V(0, -.004*t, 0) + V(.012*math.sin(a), .012*math.cos(a), 0)*0 + uni(np.cross(d, Y))*.012*math.sin(a) + Y*.010*math.cos(a) for a in np.linspace(-1.6, 1.6, 5)], [.0016]*5, PATA2, n=3, tapas=(False, False))

def plumas_atras(m):
    """Unas pocas plumas cortas de ave por debajo de las alas (no es una cola)."""
    m.pieza('Rabadilla', V(0, .215, -.140), 'Cuerpo')
    for i in range(7):
        f = (i - 3)/3; pluma(m, V(f*.030, .215, -.140), uni(V(f*.28, -.40, -1)), .125 - .015*abs(f), .034, P4, mz(P2, P0, .2), dobla=V(0, .02, 0))


# ------------------------------------------------------------------------------ sombrero, vela y polilla
def sombrero(m):
    """Sombrero de copa raído: la copa doblada, dos parches cosidos, cinta roja con una carta y una pluma, y una vela en el ala."""
    e = uni(V(-.10, 1, -.16)); c = HC + V(-.006, .128, -.028); m.pieza('Sombrero', c, 'Cabeza'); S, N = marco(e, Z); m.casco = dict(c=c, e=e, S=S, N=N)
    def anillo(y, r, n=22, bulto=0.0):
        dob = S*(.030*(max(0, y - .08)/.13)**2) - N*(.012*(max(0, y - .08)/.13)**2)
        return np.array([c + e*y + dob + (S*math.cos(g) + N*math.sin(g))*r*(1 - .07*max(0, math.cos(g - 2.2))**4*bulto) for g in (TAU*i/n for i in range(n))])
    def pinta(u, k, x, nn):
        y = float(np.dot(x - c, e))
        if .010 < y < .044: return ROJO2 if int(k) % 2 else mz(ROJO2, ROJO3, .35)
        g = mz(FIELTRO2, FIELTRO1, min(1, max(0.0, .5 + .7*float(np.dot(nn, e)))))
        return mz(g, FIELTRO0, max(0.0, y - .17)*7*(.5 + .5*math.sin(k*1.7)))          # gastado arriba
    Y_ = [(-.010, .092), (.010, .094), (.044, .092), (.080, .089), (.120, .090), (.160, .094), (.196, .100), (.212, .096)]
    m.loft([anillo(y, r, bulto=1.0 if y > .06 else 0) for y, r in Y_], pinta, tapas=(False, False), jit=.04)
    m.loft([anillo(.212, .096), anillo(.218, .086), anillo(.222, .040)], lambda u, k, x, n: FIELTRO1, tapas=(False, True), jit=.05)
    m.loft([anillo(y, r*.95) for y, r in ((-.010, .092), (.010, .090), (.150, .086))], FIELTRO2, tapas=(False, True), jit=0, hueco=True)
    def ala(y, r, curl=0.0, n=28):          # ala raída: radio irregular y bordes que suben a los costados
        return np.array([c + e*(y + curl*math.cos(g)**2*(1 if r > .12 else 0)) + (S*math.cos(g) + N*math.sin(g))*r*(1 - (.10*(abs(math.sin(g*3.3 + 1)) > .93) if r > .12 else 0) - .04*math.sin(g*5)*(r > .12)) for g in (TAU*i/n for i in range(n))])
    m.loft([ala(.004, .092), ala(.006, .172, .030), ala(-.006, .172, .030), ala(-.008, .092)], lambda u, k, x, nn: mz(FIELTRO2, FIELTRO1, max(0.0, float(np.dot(nn, e)))*.7), tapas=(False, False), jit=.05)
    for (g, y, w, h, col) in ((2.5, .110, .030, .026, PARCHE0), (-.6, .070, .026, .022, PARCHE1)):          # parches cosidos
        o = S*math.cos(g) + N*math.sin(g); q = c + e*y + o*.093; t = uni(np.cross(e, o))
        m.caja(q, t, e, o, (w, h, .002), col, b=.2)
        for i in range(6): a_ = TAU*i/6; m.caja(q + o*.0025 + t*w*.95*math.cos(a_) + e*h*.95*math.sin(a_), uni(t*math.sin(a_) - e*math.cos(a_)), o, uni(np.cross(t*math.sin(a_) - e*math.cos(a_), o)), (.0045, .0010, .0010), HILO, b=.2)
    o = S*math.cos(.9) + N*math.sin(.9); q = c + e*.030 + o*.097; t = uni(np.cross(e, o))          # carta en la cinta
    m.caja(q + e*.030, t, uni(e*.9 + t*.2), o, (.018, .030, .0016), lambda u, k, x, nn: NEGRO if float(np.dot(nn, o)) > .5 else ROJO2, b=.15); m.gema(q + e*.036 + o*.003, o, .007, .001, ROJO, 'Iris', n=4, arriba=e)
    m.pieza('Pluma', c + e*.028 - S*.096 + N*.010, 'Sombrero'); p = c + e*.028 - S*.096 + N*.010; d = uni(e*.95 - S*.35 - N*.20)
    pluma(m, p, d, .200, .022, P4, P1, arriba=-S, dobla=-N*.06 - S*.04, perfil=((0, .3), (.2, .9), (.75, 1), (1, .1)))
    pluma(m, p + d*.150, d, .060, .017, ROJO2, ROJO, arriba=-S, perfil=((0, 1), (1, .1)))          # punta roja
    # vela derretida en el ala del sombrero, adelante a la derecha
    g = 1.05; o = S*math.cos(g) + N*math.sin(g); b = c + o*.138 + e*.006; m.pieza('Vela', b, 'Sombrero')
    m.loft([ovalo(b + e*y, S, N, r, r, n=10, p=2.1) for y, r in ((-.002, .030), (.004, .026), (.010, .019), (.060, .018), (.068, .015), (.071, .010))], lambda u, k, x, nn: mz(CERA1, CERA0, max(0.0, float(np.dot(nn, e)))*.6 + .3), jit=.03)
    for a, L in ((.4, .030), (2.2, .045), (3.9, .022), (5.1, .036)): q = b + e*.066 + (S*math.cos(a) + N*math.sin(a))*.018; m.tubo([q, q - e*L*.5 + (S*math.cos(a) + N*math.sin(a))*.002, q - e*L], [.0050, .0046, .0055], CERA0, n=5)          # chorreones
    m.tubo([b + e*.070, b + e*.084], [.0018, .0014], NEGRO, n=4)
    m.pieza('Llama', b + e*.084, 'Vela')
    m.loft([ovalo(b + e*(.084 + y), S, N, r, r, n=8, p=2) for y, r in ((-.004, .004), (.004, .010), (.016, .011), (.030, .007), (.044, .001))], CERA0, 'FxNaranja', jit=0, jit_p=0)
    m.loft([ovalo(b + e*(.084 + y) + N*.002, S, N, r, r, n=7, p=2) for y, r in ((.000, .003), (.008, .006), (.018, .005), (.026, .001))], CERA0, 'FxSol', jit=0, jit_p=0)

def polilla(m):
    """Polilla calavera: se posa en el sombrero, revolotea y se asusta. Lleva una calavera dibujada en el lomo."""
    h = m.casco; b = h['c'] + h['e']*.228 + h['N']*.010; m.polilla_reposo = b.copy(); m.pieza('Polilla', b, 'Cuervo')
    f, n = Z, Y; S = X
    m.loft([ovalo(b + f*z + n*.010, S, n, w, a, a, n=8, p=2.1) for z, w, a in ((-.044, .003, .003), (-.034, .010, .009), (-.016, .012, .011), (0, .014, .012), (.012, .013, .012), (.022, .009, .009))],
           lambda u, k, x, nn: (POL0 if int(u*7) % 2 else POL2) if u < .55 else POL2, jit=.03)
    m.gema(b + f*.008 + n*.022, n, .0075, .0010, HUESO0, 'Pelo', n=8); [m.gema(b + f*(.010) + S*s*.0035 + n*.0230, n, .0020, .0010, NEGRO, 'Pelo', n=5) for s in (1, -1)]          # calavera
    for s in (1, -1):
        m.gema(b + f*.024 + S*s*.007 + n*.012, uni(f + S*s), .0045, .004, NEGRO, 'Nuez', n=6)
        m.tubo([b + f*.026 + S*s*.004 + n*.016, b + f*.040 + S*s*.012 + n*.028, b + f*.046 + S*s*.022 + n*.030], [.0012, .0012, .0026], POL2, n=4, jit=0)
        m.pieza('AlaPol' + ('D' if s > 0 else 'I'), b + f*.004 + n*.018 + S*s*.004, 'Polilla'); q0 = b + f*.004 + n*.019 + S*s*.004
        A_ = []
        for z, w in ((0, .004), (-.010, .026), (-.022, .040), (-.034, .040), (-.044, .026), (-.050, .006)): q = q0 + f*z; A_.append(np.array([q + S*s*.0004 + n*.002, q + S*s*w + n*.001, q + S*s*w - n*.001, q + S*s*.0004 - n*.002]))
        m.loft(A_, lambda u, k, x, nn: POL1 if .3 < u < .55 else POL2, jit=.03, jit_p=0)
        m.gema(q0 - f*.026 + S*s*.024 + n*.0030, n, .0070, .0010, POL0, 'Pelo', n=7)


# ------------------------------------------------------------------------------ efectos escondidos
FX = dict(Carta=6, Pluma=8, Humo=4, Estrella=3, Rafaga=3, Grito=3)
def efectos(m):
    o = V(0, .40, 0); chico = lambda n: m.pieza(n, o, 'Cuervo', escala=.002)
    for i in range(FX['Carta']):          # cartas de tarot: dorso negro con ojo rojo, frente hueso con una calavera
        chico(f'FxCarta{i}'); m.caja(o, X, Y, Z, (.032, .050, .0022), lambda u, k, x, nn: NEGRO if nn[2] < -.5 else (HUESO0 if nn[2] > .5 else ROJO2), b=.12)
        for z, col, mat in ((-.0026, ROJO, 'FxRojo'), (.0026, ROJO3, 'Pelo')):
            m.gema(o + Z*z*1.1, Z*np.sign(z), .012, .0008, col, mat, n=8)
        m.trazo([(o + V(x, y, -.0024), -Z) for x, y in ((-.026, .044), (.026, .044), (.026, -.044), (-.026, -.044), (-.026, .044))], .0018, .0006, ROJO, 'FxRojo', perfil=lambda u: 1.0)
        m.gema(o + V(0, .006, .0026), Z, .010, .0006, NEGRO, 'Pelo', n=7); [m.gema(o + V(s*.004, .008, .0034), Z, .0028, .0004, HUESO0, 'Pelo', n=5) for s in (1, -1)]
    for i in range(FX['Pluma']): chico(f'FxPluma{i}'); pluma(m, o - Y*.05, Y, .10, .028, P4, P1)
    for i in range(FX['Humo']):
        chico(f'FxHumo{i}'); S, N = marco(uni(V(m.az.uniform(-.4, .4), 1, m.az.uniform(-.4, .4))), Z); e = np.cross(S, N)*-1
        m.loft([ovalo(o + e*y, S, N, r, r, n=7, p=2) for y, r in ((-.056, .014), (-.036, .046), (.002, .060), (.036, .044), (.055, .014))], mz(rgb('#4a3f58'), rgb('#2a2335'), .5*(i % 2)), jit=.05)
    for i in range(FX['Estrella']):
        chico(f'FxEstrella{i}')
        for r1, r2, h, mat in ((.090, .036, .022, 'FxRojo'), (.050, .022, .030, 'Brillo')):
            A = [V(math.cos(TAU*k/10), math.sin(TAU*k/10), 0)*(r1 if k % 2 == 0 else r2) for k in range(10)]
            for s in (1, -1):
                for k in range(10): q = np.array([o + V(0, 0, s*h), o + A[k], o + A[(k + 1) % 10]]); nn = Modelo._normal(q); q = q if nn[2]*s > 0 else q[::-1]; m.cara(q, uni(nn)*np.sign(nn[2])*s, BLANCO, mat)
    for i in range(FX['Rafaga']):          # ráfaga del aletazo: arco de viento violeta
        chico(f'FxRafaga{i}'); Q = []
        for j in range(8): a = mz(-.9, .9, j/7); d = V(math.sin(a), 0, math.cos(a)); f = math.sin(math.pi*j/7); Q.append(np.array([o + d*(.55 + .060*f), o + d*.53 + V(0, .030*f, 0), o + d*(.55 - .080*f), o + d*.53 - V(0, .030*f, 0)]))
        m.loft(Q, BLANCO, 'FxVioleta' if i % 2 == 0 else 'Brillo', jit=0, jit_p=0)
    for i in range(FX['Grito']):          # aros del graznido
        chico(f'FxGrito{i}'); m.tubo([o + V(.20*math.sin(a), .20*math.cos(a), 0) for a in np.linspace(0, TAU, 25)], [.010]*25, BLANCO, 'FxRojo', n=5, tapas=(False, False))
    chico('FxSello')          # sello del maleficio en el suelo: aro, ojo y marcas
    m.tubo([o + V(.42*math.sin(a), 0, .42*math.cos(a)) for a in np.linspace(0, TAU, 37)], [.012]*37, BLANCO, 'FxRojo', n=5, tapas=(False, False))
    m.tubo([o + V(.30*math.sin(a), 0, .30*math.cos(a)) for a in np.linspace(0, TAU, 31)], [.006]*31, BLANCO, 'FxRojo', n=4, tapas=(False, False))
    for k in range(6): a = TAU*k/6; m.gema(o + V(.36*math.sin(a), 0, .36*math.cos(a)), Y, .030, .004, BLANCO, 'FxRojo', n=3)
    m.loft([np.array([o + V(math.cos(TAU*k/16)*.16, .004, math.sin(TAU*k/16)*.075*(1 - abs(math.cos(TAU*k/16))**3*.0)) for k in range(16)]), np.array([o + V(math.cos(TAU*k/16)*.13, .006, math.sin(TAU*k/16)*.050) for k in range(16)])], BLANCO, 'FxRojo', tapas=(False, False), jit=0, jit_p=0)
    m.gema(o + V(0, .008, 0), Y, .042, .004, NEGRO, 'Pelo', n=10)
    chico('FxAviso'); m.loft([biselada(o + V(0, y, 0), X, Z, w, w*.8, .4) for y, w in ((-.045, .016), (.10, .034), (.115, .028))], BLANCO, 'FxRojo', jit=0, jit_p=0); m.caja(o + V(0, -.085, 0), X, Y, Z, (.020, .019, .017), BLANCO, 'FxRojo')


def construir(con_clips=True, solo=None):
    m = Modelo('Cuervo_agorero', 13); materiales(m)
    tronco(m); garganta(m); cabeza(m); ojos(m); colgante(m); morral(m); manto(m); alas(m); patas(m); plumas_atras(m); sombrero(m); polilla(m); efectos(m)
    suelto = lambda n: n.startswith(('Fx', 'Ojo', 'Parpado', 'Polilla', 'AlaPol', 'Llama'))
    m.hornear_luz(sin_piezas=[n for n in m.orden if suelto(n)], sin_mats=('Brillo', 'Iris', 'FxNaranja', 'FxSol', 'FxRojo', 'FxVioleta'), dist=.34, minimo=.42, gama=.80, tinte=(1.0, .92, .96))
    if con_clips:
        import agorero_clips; agorero_clips.animar(m, solo)
    return m


if __name__ == '__main__':
    sal = sys.argv[1] if len(sys.argv) > 1 else os.path.join(RAIZ, 'arte3d/pruebas/cuervo/Cuervo_agorero.glb')
    solo = set(sys.argv[2].split(',')) if len(sys.argv) > 2 else None
    m = construir(solo != {'-'}, None if solo in (None, {'-'}) else solo); print(m.escribir(sal))
