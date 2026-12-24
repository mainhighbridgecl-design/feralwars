"""Cabra montañista (Picos del Aullido, Nv 17), rehecha desde cero como personaje con el estilo del Ratón ladrón, la Ardilla y la Gaviota.

Quién es: la que sube a todas las cumbres primero y clava su banderita para que nadie se olvide. Se rompió la punta del cuerno izquierdo
en su primera cumbre y en su lugar se amarró un piolet: el pico del piolet sigue la curva del cuerno que le falta. Todo lo que lleva es
de montaña: gafas de glaciar con anteojeras de cuero en la frente (se las baja antes de saltar), bufanda larga a rayas que flamea con
el viento, la cuerda naranja enrollada en bandolera con su mosquetón y una brújula colgando, mitones de lana (uno remendado), una
rodillera de cuero de la vez que rodó, y una mochila con la banderita de cumbre y el catalejo en el bolsillo.

Su chiste propio: en la mochila viaja una pica (el conejito de las piedras), su compañera de cordada, con un gorrito de lana y unas gafas
igualitas a las de ella. Se asoma a mirar, se esconde cuando hay pelea y, si la cabra cae, sale a clavarle la banderita al lado.

Se modela en la pose de reposo en bloques: +z adelante, y arriba, "D" es +x. Los ojos son los de la ardilla (esferas con párpados que
giran), con la pupila de cabra: un rectángulo acostado. Las piezas Fx van escondidas (escala 0.002) y las usan los clips.

Uso: python3 herramientas/cabra.py [salida.glb] [Clip1,Clip2 | --quieto]   (por defecto arte3d/pruebas/cabra/Cabra_montanista.glb)
"""
import math, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from prismas import *
from ardilla import peinar, vuelta, cinta

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
X, Y, Z = V(1, 0, 0), V(0, 1, 0), V(0, 0, 1); TAU = 2*math.pi
NOMBRE = 'Cabra_montanista'

F0, F1, F2, F3, F4 = (rgb(c) for c in ('#f6cf98', '#e3a96c', '#c4844b', '#975f32', '#643d1f'))               # pelaje de cabra montés
C0, C1, C2, C3 = (rgb(c) for c in ('#fff8ea', '#f4e3c4', '#dfc59d', '#bc9d72'))                               # crema del pecho, hocico y panza
K0, K1, K2 = (rgb(c) for c in ('#6a4429', '#43291a', '#26170e'))                                              # raya oscura de las patas
H0, H1, H2, H3, H4 = (rgb(c) for c in ('#f2e6c8', '#d8c39a', '#b49d74', '#87704e', '#5a4a33'))                 # cuernos
P0, P1, P2 = (rgb(c) for c in ('#5a4844', '#382c2a', '#1c1615'))                                              # pezuñas
B0, B1, B2, BC = (rgb(c) for c in ('#ff5f52', '#dc343c', '#9c1f2b', '#fff1d8'))                               # bufanda roja y crema
M0, M1, M2, MP = (rgb(c) for c in ('#6fe0d2', '#2fb0a4', '#1b726d', '#ffd24a'))                               # mitones de lana y el remiendo
Q0, Q1, Q2, QA = (rgb(c) for c in ('#ffbb55', '#f6841f', '#b9560e', '#3b6fd6'))                               # cuerda naranja con hebra azul
A0, A1, A2, A3 = (rgb(c) for c in ('#b8c86a', '#8aa043', '#5f7329', '#3c4a1a'))                               # mochila de lona
L0, L1, L2, HILO = (rgb(c) for c in ('#c27e46', '#93562a', '#5e3417', '#f3dcab'))                             # cuero
S0, S1, S2, S3 = (rgb(c) for c in ('#f1f4f8', '#c3cad6', '#8a93a4', '#545c6c'))                               # acero del piolet
MA0, MA1 = rgb('#d99a55'), rgb('#9c6230')                                                                     # mango de madera
O0, O1, O2 = (rgb(c) for c in ('#ff9d4a', '#ef6a1d', '#a8420e'))                                              # mosquetón de aluminio
VI0, VI1, VI2 = (rgb(c) for c in ('#bff0ff', '#58b8ee', '#1d5f9c'))                                           # vidrio de las gafas
I0, I1, I2, I3 = (rgb(c) for c in ('#fff4b8', '#ffcc48', '#e2871a', '#5a2a07'))                               # iris dorado de cabra
PK0, PK1, PK2, PK3 = (rgb(c) for c in ('#d6c4ad', '#ad9580', '#7f6857', '#4d3d31'))                           # la pica
LA0, LA1 = rgb('#ff6b5a'), rgb('#c8343a')                                                                     # gorrito de la pica
LT0, LT1 = rgb('#f3e2b5'), rgb('#c9ab72')                                                                     # latón de la brújula y el catalejo
BLANCO, NEGRO, OJO, NARIZ, BOCA, LENGUA, ROSA = (rgb(c) for c in ('#fffdf4', '#17100f', '#1d0c0a', '#3a2422', '#5c1520', '#e98585', '#f2a08c'))
TURQ = rgb('#3fd0c0')

PLUMA = ((0, .85), (.28, 1.0), (.64, .60), (1, 0))
CORTO = ((0, .62), (.42, 1.0), (1, 0))
LANA = ((0, .55), (.32, 1.0), (.75, .85), (1, .18))           # mechón de lana, de punta redonda
HC = V(0, .708, .040)                                          # centro de la cabeza


def materiales(m):
    m.material('Pelo', (0.5, 0.5, 0.5), rug=0.8)
    m.material('Cuerno', (0.5, 0.5, 0.5), met=0.10, rug=0.55)        # cuernos y pezuñas con lustre
    m.material('Metal', (0.6, 0.6, 0.6), met=0.55, rug=0.28)         # acero, latón y aluminio
    m.material('Vidrio', (0.4, 0.4, 0.4), met=0.30, rug=0.12)
    m.material('Brillo', (0.03, 0.03, 0.03), emis=(1.0, 0.97, 0.92), fuerza=1.0, rug=0.7)
    m.material('FxSol', (0.03, 0.02, 0.01), emis=(1.0, 0.74, 0.16), fuerza=1.0, rug=0.7)
    m.material('FxRojo', (0.03, 0.01, 0.01), emis=(1.0, 0.10, 0.07), fuerza=1.0, rug=0.7)
    m.material('FxHielo', (0.03, 0.03, 0.04), emis=(0.62, 0.90, 1.0), fuerza=1.15, rug=0.7)


# ------------------------------------------------------------------------------ ayudas
def anillo(m, c, eje, R, r, cols, n=24, n2=7, arriba=Y, fase=0.0, mat='Pelo'):
    """Toro: cols(i) da el color del tramo i (aros, lazadas)."""
    c = np.asarray(c, float); S, N = marco(eje, arriba); e = uni(eje)
    for i in range(n):
        a0, a1 = TAU*(i + fase)/n, TAU*(i + 1 + fase)/n; Q = []
        for a in (a0, (a0 + a1)/2, a1):
            o = S*math.cos(a) + N*math.sin(a); Q.append(np.array([c + o*R + (o*math.cos(b) + e*math.sin(b))*r for b in (TAU*(k + .5)/n2 for k in range(n2))]))
        m.loft(Q, cols(i), mat, (False, False), .02, .02)

def amarra(m, c, eje, R, vueltas, gr, cols, arriba=Y, paso=.010):
    """Vueltas de cuerda apretadas alrededor de algo (el piolet al cuerno, la bandera al palo)."""
    S, N = marco(eje, arriba); e = uni(eje)
    for k in range(vueltas):
        P = [c + e*(paso*(k + a/TAU) - paso*vueltas*.5) + (S*math.cos(a) + N*math.sin(a))*R for a in np.linspace(0, TAU, 13)]
        m.tubo(P, [gr]*13, cols[k % len(cols)], n=5, tapas=(False, False))

def rombos(m, c, eje, R, h, filas, col_a, col_b, arriba=Y, n=12):
    """Tejido de lana: anillos con punto de media (un tono por punto) para mitones y gorritos."""
    S, N = marco(eje, arriba); e = uni(eje)
    for f in range(filas):
        for k in range(n):
            a = TAU*(k + .5*(f % 2))/n; o = S*math.cos(a) + N*math.sin(a); p = c + e*(h*(f + .5)/filas - h*.5) + o*R
            m.gema(p, o, .0060, .0022, col_a if (k + f) % 3 else col_b, 'Pelo', n=4, h2=.002, arriba=e, aplana=.7)


# ------------------------------------------------------------------------------ tronco
#          y     ancho adelante atrás  corrimiento z
CADERA = [(.128, .072, .062, .072, -.014), (.148, .124, .110, .124, -.012), (.186, .158, .146, .156, -.008), (.236, .170, .160, .164, -.002), (.288, .165, .155, .154, .003), (.334, .152, .142, .136, .006), (.372, .134, .126, .116, .008), (.398, .096, .090, .084, .010)]
PECHO = [(.288, .094, .092, .082, .008), (.328, .128, .121, .110, .010), (.366, .146, .138, .126, .012), (.410, .148, .142, .128, .014), (.462, .134, .132, .116, .017), (.512, .106, .106, .096, .020), (.552, .066, .066, .062, .022)]

def color_tronco(u, k, c, n):
    if n[2] > .45 and abs(c[0]) < .090 + .20*max(0, .30 - abs(c[1] - .24)): return mz(C1, C2, min(1, max(0, (.36 - c[1])/.26)))          # pancita crema
    if n[1] < -.55: return C2
    if n[2] < -.82 and abs(c[0]) < .030: return F4          # la raya del lomo
    a = min(1, max(0, (c[1] - .12)/.36)); return mz(mz(F3, F2, a), F1, .25*max(0, n[1]))

def tronco(m):
    m.pieza('Cabra', (0, 0, 0)); m.pieza('Cuerpo', (0, 0, 0), 'Cabra')
    m.pieza('Cadera', (0, .240, -.012), 'Cuerpo'); m.pieza('Panza', (0, .240, -.012), 'Cadera'); m.loft([ovalo((0, y, z), X, Z, w, f, b, n=14, p=2.2) for y, w, f, b, z in CADERA], color_tronco)
    m.pieza('Pecho', (0, .340, -.008), 'Cadera'); m.pieza('Torso', (0, .340, -.008), 'Pecho'); m.loft([ovalo((0, y, z), X, Z, w, f, b, n=14, p=2.2) for y, w, f, b, z in PECHO], color_tronco)

def pelo_tronco(m):
    """La pechera larga y peluda de las cabras (crema, cae como barba) y el lomo pardo en capas, con la raya oscura."""
    ab = V(0, -1, 0); lom = lambda a, b, k: (lambda f: mz(mz(a, b, k), F1, .22*abs(f)))
    m.en('Torso'); e = V(0, 0, .014)
    for y, n, k, L in ((.358, 8, 0, .120), (.404, 8, .35, .126), (.450, 7, .7, .122), (.494, 6, 1, .110)):
        peinar(m, 'Torso', vuelta(e, y, 0, .92 - .10*k, n), ab, L, .036, mz(C3, C2, .4 + .6*k), mz(C1, C0, k), alza=.30, perfil=PLUMA)
    for y, n, k in ((.378, 8, .4), (.436, 7, .7), (.492, 6, 1)): peinar(m, 'Torso', vuelta(e, y, math.pi, 1.36, n), ab, .090, .042, lom(F4, F3, k), lom(F3, F1, .3 + .5*k), alza=.12, adentro=.16)
    m.en('Panza'); e = V(0, 0, 0)
    for y, n, k in ((.180, 7, .3), (.236, 8, .4), (.294, 8, .5), (.342, 8, .6)): peinar(m, 'Panza', vuelta(e, y, math.pi, 1.30, n), ab, .082, .044, lom(F4, F3, k), lom(F3, F2, .3 + k), alza=.12, adentro=.16)
    for s in (1, -1):
        for y in (.230, .326): peinar(m, 'Panza', vuelta(e, y, s*.98, .34, 3), V(-s*.18, -1, 0), .080, .038, F3, F1, alza=.12, adentro=.16)


# ------------------------------------------------------------------------------ patas de cabra: muslo, caña y pezuña partida
def piernas(m):
    m.pies = {}
    for l, s in (('D', 1), ('I', -1)):
        cad, rod, tob = V(s*.088, .232, -.010), V(s*.104, .150, .052), V(s*.098, .088, -.040)
        m.pieza('Muslo' + l, cad, 'Cadera')
        m.hueso(cad, rod, [(-.42, .050, .054, .058), (-.12, .080, .082, .086), (.25, .088, .090, .090), (.62, .078, .080, .078), (.96, .058, .058, .056), (1.18, .034, .034, .034)], lambda u, k, c, n: mz(F3, F1, min(1, max(0, .35 + .5*n[1]))) if s*n[0] > -.35 else F4, n=11, p=2.2)
        ce = mz(cad, rod, .4)
        for y, n_, L, k in ((.148, 7, .078, .5), (.188, 8, .090, .75), (.226, 7, .088, 1)): peinar(m, 'Muslo' + l, vuelta(ce, y, s*1.35, 1.75, n_, .3), V(s*.10, -1, -.12), L*.85, .038, mz(F4, F3, k), mz(F2, F1, k), alza=.16, adentro=.14)
        m.pieza('Pantorrilla' + l, rod, 'Muslo' + l)
        m.hueso(rod, tob, [(-.15, .034, .036, .036), (.15, .038, .040, .040), (.55, .032, .034, .034), (.95, .026, .027, .027), (1.18, .022, .022, .022)], lambda u, k, c, n: K0 if n[2] > .55 else (F3 if n[1] > -.2 else F4), n=8, p=2.2)
        if s < 0:          # rodillera de cuero, de la vez que rodó cerro abajo, con dos correas
            d = uni(V(-.10, .30, 1)); S, N = marco(d, Y); c = rod + d*.030 + V(0, -.008, 0)
            m.loft([ovalo(c + d*z, S, N, r, r*1.12, n=9, p=2) for z, r in ((-.014, .040), (.004, .038), (.018, .028), (.026, .012))], [L2, L1, L0], tapas=(False, True), jit=.05)
            for k_ in range(5): a = TAU*k_/5; m.gema(c + d*.020 + (S*math.cos(a) + N*math.sin(a))*.022, uni(d + (S*math.cos(a) + N*math.sin(a))*.5), .0034, .0024, HILO, 'Pelo', n=4)
            for dy in (.010, -.024): m.tubo([rod + V(.044*math.sin(a), dy - .004*math.cos(a), .044*math.cos(a)) for a in np.linspace(.7, TAU - .7, 9)], [.0060]*9, L2, n=4)
        m.pieza('Pie' + l, tob, 'Pantorrilla' + l)
        bot = V(s*.098, .030, .004)          # la cuartilla: de la caña al casco
        m.hueso(tob, bot, [(-.12, .022, .023, .023), (.20, .021, .022, .022), (.70, .019, .020, .020), (1.06, .020, .021, .021)], lambda u, k, c, n: K1 if n[2] > .4 else (F3 if n[1] > 0 else F4), n=8, p=2.2)
        for y, n_ in ((.060, 6), (.044, 6)): peinar(m, 'Pie' + l, vuelta(mz(tob, bot, .62), y, 0, 2.6, n_, .2), V(0, -1, .1), .034, .016, F3, F2, alza=.4, t=.012, perfil=CORTO)          # cerneja
        for g in (1, -1):          # las dos mitades del casco
            q = V(s*.098 + g*.0145, 0, .026); A = []
            for y, w, f, b in ((.000, .0160, .036, .030), (.012, .0168, .036, .030), (.026, .0140, .026, .026), (.034, .0100, .014, .018)): A.append(ovalo(q + V(0, y, -.004*(y > .02)), X, Z, w, f, b, n=9, p=2.3))
            m.loft(A, lambda u, k, c, n: P0 if n[1] > .3 else (P1 if n[1] > -.5 else P2), 'Cuerno', jit=.03)
            m.mechon(q + V(0, .004, .030), uni(V(0, -.2, 1)), .016, .012, .006, P1, P2, arriba=Y, perfil=((0, 1), (1, .4)), mat='Cuerno')          # la punta del casco
        for g in (1, -1): m.gema(V(s*.098 + g*.012, .018, -.016), uni(V(g*.3, .3, -1)), .0080, .006, P1, 'Cuerno', n=5)          # espolones
        m.pies[l] = dict(bola=V(s*.098, 0, .052), taco=V(s*.098, 0, -.012))


# ------------------------------------------------------------------------------ brazos con mitones
def brazos(m):
    m.mano = {}
    for l, s in (('D', 1), ('I', -1)):
        hom, cod, mun = V(s*.122, .462, .016), V(s*.190, .368, -.002), V(s*.174, .354, .124)
        m.pieza('Brazo' + l, hom, 'Pecho')
        m.hueso(hom, cod, [(-.24, .026, .028, .028), (-.05, .046, .048, .046), (.30, .050, .052, .050), (.75, .042, .044, .042), (1.12, .031, .033, .031)], [F1, F2, F3], n=9, p=2.2)
        dr = uni(cod - hom); S, N = marco(dr, V(s, .2, 0))
        for t, L, n_ in ((.02, .082, 6), (.46, .084, 7)):
            Q = []
            for i in range(n_): g = (i/(n_ - 1) - .5)*4.0; o = N*math.cos(g) + S*math.sin(g); Q.append((mz(hom, cod, t) + o*.2, -o, (i/(n_ - 1) - .5)*2))
            peinar(m, 'Brazo' + l, Q, dr, L, .028, mz(F3, F2, .5 + .5*(t < .3)), mz(F2, F1, .7), t=.015)
        m.pieza('Antebrazo' + l, cod, 'Brazo' + l)
        m.hueso(cod, mun, [(-.12, .029, .031, .031), (.10, .037, .039, .038), (.45, .034, .036, .035), (.80, .028, .029, .028), (1.04, .025, .026, .025)], [F2, F3, K0, K0], n=8, p=2.2)
        d = uni(mun - cod); S, N = marco(d, Y)
        m.pieza('Mano' + l, mun, 'Antebrazo' + l); c = mun + d*.040; m.mano[l] = dict(c=c, d=d)
        m.loft([ovalo(mun + d*z, S, N, r, r, n=12, p=2) for z, r in ((-.040, .036), (-.034, .041), (-.006, .042), (.006, .038))], lambda u, k, q, n: M2 if k % 2 else M1, jit=.03)          # puño elástico, con canalé
        F = ((-.004, .040, .033, .036), (.022, .052, .045, .047), (.058, .056, .050, .050), (.094, .050, .045, .045), (.116, .032, .031, .031), (.126, .011, .011, .011))
        m.loft([ovalo(mun + d*z, S, N, w, a, b, n=12, p=2.2) for z, w, a, b in F], lambda u, k, q, n: mz(M1, M0, max(0, n[1])*.8) if int(u*6) % 2 else mz(M1, M0, max(0, n[1])*.5)*.94, jit=.05)
        for i, z in enumerate((.028, .060)):          # dos rayas de punto blanco
            m.loft([ovalo(mun + d*(z + dz), S, N, w*1.02, w*1.02, n=12, p=2.2) for dz, w in ((-.006, .046 + .004*i), (.006, .047 + .003*i))], lambda u, k, q, n: BLANCO if k % 2 else C1, tapas=(False, False), jit=.03)
        p0 = mun + d*.030 + S*s*.000 + N*.038; dp = uni(d*.75 + N*.55 - S*s*.10)          # el pulgar del mitón, hacia arriba y adentro
        m.tubo([p0, p0 + dp*.024, p0 + dp*.044, p0 + dp*.054], [.0200, .0190, .0150, .0060], [M1, M0], n=8)
        if s > 0:          # remiendo amarillo con puntadas grandes
            o = -N; q = mun + d*.060 + o*.044; m.gema(q, o, .022, .0026, MP, 'Pelo', n=6, h2=.0026, arriba=d, aplana=.85)
            for k_ in range(6): a = TAU*k_/6; v = d*math.cos(a) + S*math.sin(a); m.caja(q + v*.022 + o*.0026, uni(v), uni(np.cross(o, v)), o, (.0055, .0016, .0012), M2, b=.2)
        else:          # el cordón que une los mitones, cortado: cuelga una punta con borla
            q = mun - N*.034 + S*s*.010; m.tubo([q, q + V(0, -.040, -.010), q + V(.004, -.070, -.004)], [.0040, .0040, .0036], BC, n=4); m.loft([ovalo(q + V(.004, -.074 + y, -.004), X, Z, r, r, n=7, p=2) for y, r in ((-.016, .006), (-.008, .012), (.004, .008))], B1)


# ------------------------------------------------------------------------------ colita
def cola(m):
    c = V(0, .262, -.162); m.pieza('Cola', c, 'Cadera'); d = uni(V(0, .70, -1))
    m.loft([ovalo(c + d*z, X, uni(np.cross(X, d)), w, w*.8, n=8, p=2.1) for z, w in ((-.010, .020), (.016, .030), (.040, .028), (.058, .014))], [F3, F2], jit=.05)
    for i, (a, L) in enumerate(((-.5, .060), (0, .072), (.5, .062), (-.25, .054), (.25, .056))):
        m.mechon(c + d*(.020 + .008*(i > 2)) + V(math.sin(a)*.012, 0, 0), uni(d + V(math.sin(a)*.45, .35*(i > 2), 0)), L, .020, .012, F4, K1, arriba=uni(np.cross(X, d)), dobla=V(0, .06, -.02), perfil=CORTO)


# ------------------------------------------------------------------------------ cabeza
CRANEO = [(-.168, .060, .058, .060, .000), (-.138, .124, .114, .112, .002), (-.074, .178, .158, .146, .004), (0, .196, .170, .156, .004), (.064, .190, .164, .150, .000), (.116, .160, .136, .132, -.008), (.150, .120, .100, .106, -.018), (.168, .080, .064, .074, -.026)]
HOCICO = [(.110, -.044, .106, .074, .072), (.160, -.056, .094, .066, .060), (.206, -.066, .078, .054, .050), (.244, -.074, .060, .044, .040), (.268, -.078, .040, .032, .030), (.280, -.080, .020, .018, .016)]

def color_cabeza(u, k, c, n):
    y = c[1] - HC[1]; z = c[2] - HC[2]
    if n[1] > .62: return mz(F2, F1, .5)
    if abs(c[0]) < .030 + .010*y*10 and z > .06 and y > -.02: return mz(F3, F4, .45)          # la raya oscura de la frente
    if y < -.070: return mz(C2, C1, .5) if z > -.03 else mz(F2, C2, .35)
    return mz(F3, F1, min(1, max(0, .45 + .5*n[1] + 1.2*z)))

def cabeza(m):
    m.cabeza_c = HC + V(0, .02, 0); m.pieza('Cuello', (0, .498, .016), 'Pecho')
    m.loft([ovalo(V(0, y, z), X, Z, w, f, b, n=12, p=2.2) for y, w, f, b, z in ((.486, .082, .088, .070, .016), (.530, .088, .094, .074, .022), (.580, .090, .096, .078, .028), (.626, .084, .090, .074, .030))], lambda u, k, c, n: C1 if n[2] > .2 else F3)
    m.pieza('Cabeza', (0, .576, .028), 'Cuello')
    m.loft([ovalo(HC + V(0, dy, z), X, Y, w, a, b, n=16, p=2.15) for z, w, a, b, dy in CRANEO], color_cabeza)
    # hocico largo de cabra, crema, un poco hacia abajo; por abajo es el paladar
    m.loft([ovalo(HC + V(0, y, z), X, Y, w, a, b, n=11, p=2.2) for z, y, w, a, b in HOCICO], lambda u, k, c, n: BOCA if n[1] < -.72 and abs(c[0]) < .05 else mz(mz(C2, C1, .5 + .5*n[1]), F2, .55*max(0, n[1] - .2)*(1 - u)))
    nz = HC + V(0, -.052, .282)          # la nariz: almohadilla oscura con fosas en coma
    m.gema(nz, uni(V(0, .25, 1)), .034, .010, NARIZ, 'Pelo', n=8, h2=.012, arriba=Y, aplana=.62)
    for s in (1, -1):
        m.gema(nz + V(s*.018, -.002, .008), uni(V(s*.5, -.2, 1)), .0085, .004, NEGRO, 'Pelo', n=6, h2=.004, arriba=Y, aplana=.55)
        m.gema(nz + V(s*.010, .010, .006), uni(V(0, .5, 1)), .0040, .002, C0, 'Brillo', n=5)
    piel = lambda x, y: (lambda q: q[0] + q[1]*.0016)(m.pegar(['Cabeza'], [HC + V(x, y, .6)], [V(0, 0, -1)], .7)[0])
    m.tubo([piel(0, y) for y in (-.064, -.078, -.094)], [.0030, .0034, .0034], NARIZ, n=4, jit=0, jit_p=0)          # rayita del labio
    for s in (1, -1): m.tubo([piel(s*x, y) for x, y in ((0, -.094), (.016, -.104), (.034, -.104), (.050, -.096), (.060, -.084))], [.0034, .0040, .0040, .0036, .0012], NARIZ, n=4, jit=0, jit_p=0)          # sonrisa
    m.pieza('Mandibula', HC + V(0, -.096, .120), 'Cabeza')
    m.loft([ovalo(HC + V(0, y, z), X, Y, w, a, b, n=9, p=2.2) for z, y, w, a, b in ((.120, -.112, .060, .010, .026), (.176, -.116, .052, .010, .024), (.222, -.116, .038, .010, .018), (.248, -.112, .018, .008, .010))], lambda u, k, c, n: BOCA if n[1] > .5 else C1)
    m.loft([ovalo(HC + V(0, -.104, z), X, Y, w, .006, n=7, p=2) for z, w in ((.140, .022), (.190, .026), (.226, .014))], LENGUA)
    q = piel(.030, -.104); m.pieza('Lengua', q - Z*.012, 'Cabeza', escala=.002); d = uni(V(.40, -.60, .62)); S, N = marco(d, V(0, 1, .6))
    m.loft([ovalo(q + d*y, S, N, w, .0060, n=8, p=2.1) for y, w in ((-.012, .0130), (.012, .0150), (.028, .0132), (.038, .0070))], [LENGUA, LENGUA], jit=.03)
    m.pieza('Perilla', HC + V(0, -.126, .200), 'Mandibula')          # la barba de chivo, trenzada, con una cuenta turquesa
    b = HC + V(0, -.124, .196)
    for i, (x, L) in enumerate(((-.016, .070), (.016, .072), (-.008, .086), (.008, .088), (0, .100))):
        m.mechon(b + V(x, 0, -.006*i), uni(V(x*2, -1, .30)), L, .018, .012, C2, C1, arriba=Z, dobla=V(0, .02, -.05), perfil=PLUMA)
    t = b + V(0, -.062, .022); m.gema(t, uni(V(0, -1, .2)), .0105, .010, TURQ, 'Cuerno', n=7, h2=.010, arriba=Z)
    m.tubo([t + V(0, .010, 0), t + V(0, .016, 0)], [.0080, .0070], L1, n=6)
    for l, s in (('D', 1), ('I', -1)):          # mejillas peludas, hacia atrás
        for i, (a, L) in enumerate(((.55, .074), (0, .086), (-.55, .076))):
            p = HC + V(s*.160, math.sin(a)*.052 - .040, -.030); m.mechon(p, uni(V(s*.55, math.sin(a)*.6 - .1, -.85)), L, .030, .016, F3, F1, arriba=uni(V(s, .2, .3)), dobla=V(0, .06, -.10), perfil=CORTO)

def flequillo(m):
    m.en('Cabeza'); lom = lambda k: (lambda f: mz(mz(F3, F2, k), F1, .3*abs(f)))
    for z, n, L, k in ((-.128, 6, .090, .2), (-.088, 7, .094, .5), (-.040, 7, .094, .8)):          # nuca
        Q = []
        for i in range(n): f = (i - (n - 1)/2)/((n - 1)/2); a = math.pi/2 + f*1.45; o = V(math.cos(a), math.sin(a), 0); Q.append((HC + V(0, -.02, z) + o*.4, -o, f))
        peinar(m, 'Cabeza', Q, V(0, -.30, -1), L, .042, lom(k), lom(min(1, k + .3)), alza=.22)
    for x, L, a, w in ((-.026, .060, -.60, .022), (.022, .062, .62, .022), (-.002, .078, .04, .025), (.010, .050, .30, .018)):          # el mechón rizado entre los cuernos
        m.mechon(HC + V(x, .156, .086), uni(V(math.sin(a), .55, 1)), L, w, .018, F3, F1, arriba=uni(V(0, 1, -.5)), dobla=V(.1*a, -.80, -.14), perfil=CORTO)


def cuerno(m, s, roto=False):
    """Cuerno de cabra montés: nace arriba de la cabeza, sube y se curva hacia atrás, con nudos en la cara de adelante. El izquierdo
    está quebrado: devuelve el último punto y la dirección para amarrar ahí el piolet."""
    base = HC + V(s*.058, .142, .016); R = .186; tmax = 2.25 if not roto else 1.02; out = []; c0 = base - Z*R
    def P(t): return c0 + (Z*math.cos(t) + Y*math.sin(t + .10))*R + X*s*(.012 + .085*t/2.25 + .018*math.sin(t*1.4)), uni(-Z*math.sin(t) + Y*math.cos(t + .10) + X*s*.04)
    nn = 46 if not roto else 22; secs = []; cols = []
    for i in range(nn + 1):
        t = tmax*i/nn; p, d = P(t); u = t/2.25; r = .052*(1 - .80*u) + .004
        S, N = marco(d, X*s); fr = uni(p - c0 - d*np.dot(p - c0, d))          # hacia afuera de la curva (la cara de adelante)
        nudo = max(0.0, math.cos(TAU*t/.118))**6 if u < .92 else 0.0
        secs.append(ovalo(p, X*s, fr, r*.84, r*(1 + .22*nudo), r*.86, n=10, p=2.1)); cols.append(nudo)
    m.loft(secs, lambda u, k, c, n: mz(mz(H3, H1, min(1, max(0, .5 + .6*float(np.dot(n, V(-.3, .8, .4)))))), H0, cols[min(len(cols) - 1, int(u*len(cols)))]*.45), 'Cuerno', jit=.03)
    if not roto:
        p, d = P(tmax); m.gema(p + d*.010, d, .010, .014, H1, 'Cuerno', n=8, h2=.004)
    else:
        p, d = P(tmax); S, N = marco(d, X*s); A = []          # la quebradura: borde dentado y el centro más claro
        for k in range(10):
            a = TAU*k/10; o = S*math.cos(a) + N*math.sin(a); A.append(p + o*.016 + d*(.004 + .010*((k*7) % 3)/2))
        for k in range(10): q = np.array([p + d*.002, A[k], A[(k + 1) % 10]]); nn_ = Modelo._normal(q); q = q if np.dot(nn_, d) > 0 else q[::-1]; m.cara(q, uni(Modelo._normal(q)), H0 if k % 2 else H1, 'Cuerno')
        out = (p, d, P)
    return out

def cuernos(m):
    m.en('Cabeza'); cuerno(m, 1); p, d, P = cuerno(m, -1, roto=True)
    # el piolet amarrado al cuerno izquierdo: el mango va junto al pedazo que quedó y la cabeza de acero sigue la curva que falta
    s = -1; b0, d0 = P(.12); b1, d1 = P(1.62); ax = uni(b1 - b0); fuera = X*s*.036
    pie_ = b0 - ax*.110 + fuera; hd = b1 + fuera; m.piolet = dict(top=hd, ax=ax)
    L = float(np.linalg.norm(hd - pie_)); m.tubo([pie_ + ax*u for u in np.linspace(0, L, 7)], [.0110, .0116, .0116, .0114, .0112, .0110, .0106], lambda u, k, c, n: MA0 if int(u*9) % 3 else MA1, n=7)
    m.loft([ovalo(pie_ + ax*z, X, uni(np.cross(X, ax)), r, r, n=7, p=2) for z, r in ((-.036, .001), (-.024, .006), (-.006, .0105), (.004, .0115))], [S3, S2, S1], 'Metal')          # el regatón
    m.tubo([pie_ + ax*(.036 + .012*k) for k in range(5)], [.0124]*5, lambda u, k, c, n: L1 if int(u*5) % 2 else L2, n=7)          # puño de cuero
    c0 = HC + V(s*.058, .142, .016) - Z*.186
    pts = []
    for i in range(9):          # el pico: la curva del cuerno que le falta, de acero, con dientes abajo
        t = 1.62 + .70*i/8; p, d = P(t); pts.append(p + fuera*(1 - .5*i/8))
    rad = lambda p: uni(p - c0 - X*float(np.dot(p - c0, X)))
    secs = [ovalo(p, X, rad(p), .0070*(1 - .55*i/8) + .0012, .0110*(1 - .65*i/8) + .0016, .0150*(1 - .75*i/8) + .0010, n=6, p=1.6) for i, p in enumerate(pts)]
    m.loft(secs, lambda u, k, c, n: S0 if float(np.dot(n, Y)) > .3 else (S1 if u < .7 else S2), 'Metal', jit=.02)
    for i in range(2, 8): m.gema(pts[i] - rad(pts[i])*(.014*(1 - .7*i/8)), -rad(pts[i]), .0034, .0040, S3, 'Metal', n=3)          # dientes del pico
    r0 = rad(hd); A = [hd + r0*.010*k for k in range(5)]          # la azuela: plana y ancha, hacia arriba y adelante
    m.loft([ovalo(q, X, uni(np.cross(X, r0)), .0060 + .0100*(k/4), .0045, .0045, n=6, p=1.5) for k, q in enumerate(A)], [S1, S0], 'Metal', jit=.02)
    m.caja(hd, X, uni(np.cross(X, ax)), ax, (.0090, .0150, .0180), S2, 'Metal', b=.35)          # la cruz
    m.gema(hd + X*s*.010, X*s, .0055, .002, rgb('#e8483c'), 'Pelo', n=6)          # remache con una gotita de pintura roja
    m.tubo([hd - ax*.005 + X*s*.012, hd - ax*.040 + X*s*.020 + V(0, -.030, 0), hd - ax*.050 + X*s*.020 + V(0, -.070, 0)], [.0040, .0040, .0036], QA, n=4)          # la dragonera azul colgando
    for t, vu in ((.34, 5), (.88, 4)):          # amarras de cuerda naranja: el piolet contra el cuerno
        c, dc = P(t); mid = c + fuera*.5; amarra(m, mid, dc, .040*(1 - .40*t/2.25) + .018, vu, .0052, (Q1, Q0, Q1, QA), arriba=X)
        m.mechon(mid + X*s*.044 - Y*.010, uni(V(s*.3, -1, -.2)), .052, .0060, .0050, Q1, Q0, arriba=X, perfil=((0, 1), (.85, 1), (1, .6)))          # la punta suelta del nudo


def orejas(m):
    for l, s in (('D', 1), ('I', -1)):
        b = HC + V(s*.168, .062, -.040); d = uni(V(s*1, .10, -.18)); S, N = marco(d, Y); m.pieza('Oreja' + l, b, 'Cabeza')
        F = ((-.020, .026, .018), (.020, .040, .020), (.062, .042, .017), (.100, .030, .012), (.128, .012, .006))
        m.loft([ovalo(b + d*y - N*.004, S, N, w, g, g*.45, n=9, p=2.2) for y, w, g in F], lambda u, k, c, n: mz(F2, F4, u*.6) if n[1] > -.2 else F3)
        m.loft([ovalo(b + d*y - N*.0005, S, N, w*.60, .006, .002, n=7, p=2.2) for y, w, g in F[:-1]], [ROSA, mz(ROSA, C1, .4)], jit=.02)
        for i in range(3): m.mechon(b + d*(.010 + .016*i) + S*.010*(i - 1), uni(d*.7 - N*.6 + S*(i - 1)*.3), .040, .014, .008, C2, C1, arriba=-N, perfil=CORTO)          # pelito de adentro
        m.mechon(b + d*.118, uni(d + V(0, -.12, 0)), .050, .014, .010, F4, K1, arriba=Y, dobla=V(0, -.05, 0), perfil=CORTO)          # la puntita oscura


RO, HONDO, ALTO = .0710, .0440, 1.10
ANGULO = dict(arriba=38.0, abajo=-52.0)

def ojos(m):
    """Los de la ardilla (esferas, párpados que giran, brillos quietos) con el iris dorado y la pupila de cabra: un rectángulo acostado."""
    m.ojo = {}
    for l, s in (('D', 1), ('I', -1)):
        p = m.pegar(['Cabeza'], [V(s*.100, HC[1] + .020, .6)], [V(0, 0, -1)], 1.0)[0][0]; e = uni(V(s*.46, .02, 1)); S, N = marco(e, Y); c = p - e*HONDO; m.ojo[l] = dict(S=S, N=N, e=e, s=s)
        m.en('Cabeza'); aro = []
        for i in range(17): a = TAU*i/16; q = m.pegar(['Cabeza'], [p + (S*math.cos(a) + N*math.sin(a)*ALTO)*.0660 + e*.2], [-e], .4)[0]; aro.append((q[0] if q else p) + e*.0012)
        m.tubo(aro, [.0074]*17, lambda u, k, x, n_: mz(C1, C2, .4) if x[1] < p[1] + .026 else mz(F2, F3, .4), n=5, tapas=(False, False), jit=.02, jit_p=0)
        dirp = lambda a, g: e*math.cos(math.radians(a)) + (S*math.cos(g) + N*math.sin(g))*math.sin(math.radians(a))
        def casquete(aa, r, col, cierra=True, n=14, mat='Pelo'):
            Q = [np.array([c + dirp(a, TAU*(k + .5)/n)*r for k in range(n)]) for a in aa]; m.loft(Q, col, mat, tapas=(False, cierra), jit=.01, jit_p=0)
        def pinta(u, k, x, n_):
            a = math.degrees(math.acos(min(1, max(-1, float(np.dot(uni(x - c), e)))))); y = float(np.dot(uni(x - c), N))
            return BLANCO*(.82 + .18*min(1, max(0, .7 - 1.6*y))) if a > 40.0 else (I3 if a > 35.0 else mz(I1, I0, min(1, max(0, -y*2.4))) if y < 0 else mz(I1, I2, min(1, y*2.8)))
        m.pieza('Ojo' + l, c, 'Cabeza')
        for a, b, r in ((-15, 21, .0150), (16, -15, .0066)): d = uni(e + S*math.tan(math.radians(a)) + N*math.tan(math.radians(b))); m.gema(c + d*RO*1.012, d, r, .0012, C0, 'Brillo', n=7, h2=.002, arriba=N)
        m.pieza('Globo' + l, c, 'Ojo' + l); casquete((106, 84, 62, 42, 39, 33, 20), RO, pinta)
        m.pieza('Pupila' + l, c + e*RO*1.010, 'Globo' + l)
        def pupila(ax_, ay_, r, col):          # rectángulo acostado de esquinas redondas, pegado a la esfera
            Q = []
            for f in (1.0, .62, .20):
                pts = []
                for k in range(16):
                    g = TAU*(k + .5)/16; cx, cy = math.cos(g), math.sin(g); px = math.copysign(abs(cx)**.45, cx)*ax_*f; py = math.copysign(abs(cy)**.45, cy)*ay_*f
                    pts.append(c + uni(e + S*math.tan(math.radians(px)) + N*math.tan(math.radians(py)))*r)
                Q.append(np.array(pts))
            m.loft(Q, col, 'Pelo', tapas=(False, True), jit=.01, jit_p=0)
        pupila(23, 8.5, RO*1.010, NEGRO)
        def tapa(r, lado, col):
            pt = lambda th, ph: c + (S*math.cos(th) + (e*math.cos(ph) + N*math.sin(ph))*math.sin(th))*r; TH = np.radians(np.linspace(6, 174, 10)); PH = np.radians((0, 21, 42, 63, 86, 116, 150))*lado
            for i in range(9):
                for j in range(6):
                    q = np.array([pt(TH[i], PH[j]), pt(TH[i + 1], PH[j]), pt(TH[i + 1], PH[j + 1]), pt(TH[i], PH[j + 1])]); n_ = uni(Modelo._normal(q)); f = uni(q.mean(0) - c)
                    if np.dot(n_, f) < 0: q, n_ = q[::-1], -n_
                    m.cara(q, n_, np.clip(col(j)*(1 + m.az.uniform(-.03, .03)), 0, 1), 'Pelo')
            return pt
        m.pieza('Parpado' + l, c, 'Ojo' + l); pt = tapa(RO*1.076, 1, lambda j: mz(F2, F1, min(1, .35 + .2*j)))
        th = np.radians(np.linspace(8, 172, 11) if s > 0 else np.linspace(172, 8, 11)); m.tubo([pt(a, .02) + uni(pt(a, 0) - c)*.0022 for a in th], [.0082, .0072, .0070, .0070, .0070, .0068, .0064, .0058, .0050, .0042, .0014], mz(OJO, K2, .4), n=5, jit=0, jit_p=0)          # pestañas
        for i, (a, L) in enumerate(((6, .030), (17, .026))):
            a = math.radians(a if s > 0 else 180 - a); q = pt(a, .02); m.mechon(q, uni(S*s + N*(.10 + .5*i) + e*.25), L, .0052, .0040, OJO, OJO, arriba=e, dobla=N*.35, perfil=((0, 1), (.5, .7), (1, 0)), jit=0, jit_p=0)
        m.pieza('Bajo' + l, c, 'Ojo' + l); tapa(RO*1.070, -1, lambda j: mz(F1, C1, .45 if j else .75))
        m.pieza('Mareo' + l, c + e*RO, 'Ojo' + l, escala=.002); casquete((60, 48, 34, 20, 8), RO*1.034, BLANCO)
        m.tubo([c + dirp(3 + 34*u, TAU*2.4*u)*RO*1.040 for u in np.linspace(0, 1, 26)], [.0020 + .0036*u for u in np.linspace(0, 1, 26)], I3, n=4, jit=0, jit_p=0)
        m.pieza('Risa' + l, c + e*RO*1.05, 'Ojo' + l, escala=.002); m.tubo([c + dirp(math.degrees(math.atan2(math.hypot(x, y), 1)), math.atan2(y, x))*RO*1.110 for x, y in ((.66*math.cos(a), -.26 + .66*math.sin(a)) for a in np.linspace(.10, math.pi - .10, 11))], [.0040, .0078, .0092, .0098, .0102, .0104, .0102, .0098, .0092, .0078, .0040], mz(OJO, K2, .3), n=5, jit=0, jit_p=0)
        m.pieza('Equis' + l, c + e*RO*1.09, 'Ojo' + l, escala=.002)
        for a in (45, 135): d = S*math.cos(math.radians(a)) + N*math.sin(math.radians(a)); m.caja(c + e*(RO*1.125), d, np.cross(e, d), e, (.040, .0085, .0060), OJO, b=.3)
        q = m.pegar(['Cabeza'], [p + N*.094 + e*.3], [-e], .6)[0]; b, nc = q; m.pieza('Ceja' + l, b + nc*.004, 'Cabeza'); lad = uni(S*s - nc*np.dot(S*s, nc)); alt = uni(np.cross(nc, lad)); alt = alt*(1 if alt[1] > 0 else -1); m.ojo[l].update(ceja=nc, alt=alt)
        for dx, dy, L, w in ((-.050, .006, .110, .0185), (-.044, -.004, .084, .0150)): m.mechon(b + lad*dx + alt*dy + nc*.004, uni(lad + alt*.06), L, w, .013, mz(F4, K2, .35), F4, arriba=nc, dobla=-alt*.24 - nc*.12, perfil=((0, .60), (.36, 1.0), (.72, .62), (1, 0)))


# ------------------------------------------------------------------------------ gafas de glaciar
def gafas(m):
    """Gafas de glaciar en la frente: dos vidrios redondos con montura de latón, anteojeras de cuero a los lados y la correa alrededor
    de la cabeza. El pivote está en el centro de la cabeza: girando en x bajan sobre los ojos (gafas=1 en los clips)."""
    piv = HC + V(0, .010, -.010); m.pieza('Gafas', piv, 'Cabeza'); m.gafas = dict(piv=piv, baja=44.0)
    ang = math.radians(40)          # en reposo quedan 40 grados más arriba que la línea de los ojos
    def sobre(x, a, extra=.006):
        o = V(0, math.sin(a), math.cos(a)); q = m.pegar(['Cabeza'], [piv + V(x, 0, 0) + o*.5], [-o], .7)[0]; return (q[0] + q[1]*extra, q[1]) if q else (piv + o*.18, o)
    for s in (1, -1):
        cpos, n = sobre(s*.058, ang, .018); n = uni(n + V(s*.25, 0, .3)); S, N = marco(n, Y)
        m.loft([ovalo(cpos + n*z, S, N, r, r, n=14, p=2) for z, r in ((-.010, .036), (-.004, .042), (.008, .042), (.012, .036))], lambda u, k, c, nn: LT0 if nn[1] > .2 else LT1, 'Metal', tapas=(False, False), jit=.02)          # montura
        m.loft([ovalo(cpos + n*z, S, N, r, r, n=14, p=2) for z, r in ((.006, .034), (.011, .028), (.013, .014))], lambda u, k, c, nn: mz(VI1, VI0, max(0, float(np.dot(nn, uni(V(-.3, .6, .7)))))), 'Vidrio', jit=.0)
        m.gema(cpos + n*.0135 + N*.012 - S*s*.010, n, .0080, .0012, C0, 'Brillo', n=6, h2=.001, arriba=N)          # el reflejo del sol
        lado = cpos + S*s*.040 - n*.010          # anteojera de cuero, con remaches
        m.loft([np.array([lado + S*s*.000 + N*.030 - n*z, lado + S*s*.018 + N*.022 - n*(z + .012), lado + S*s*.018 - N*.022 - n*(z + .012), lado - N*.030 - n*z]) for z in (0, .004)], L1, 'Pelo', jit=.04)
        for dy in (.018, -.018): m.gema(lado + N*dy + S*s*.004 + n*.003, n, .0040, .002, LT0, 'Metal', n=5)
        if s > 0: puente = cpos
        else: m.tubo([cpos + S*.042 + n*.004, mz(cpos, puente, .5) + n*.012 + N*.008, puente - S*.042 + n*.004], [.0055, .0060, .0055], [L1, L0, L1], n=5)          # puente de cuero
    Q = [q for q in m.pegar(['Cabeza'], [piv + V(math.sin(a)*.6, math.cos(ang)*.10 + math.sin(ang)*.0 + .02 - .03*math.cos(a), math.cos(a)*.6*0 - .30*math.cos(a)) for a in np.linspace(math.radians(48), math.radians(312), 18)], [V(-math.sin(a), 0, math.cos(a)*.6) for a in np.linspace(math.radians(48), math.radians(312), 18)], 1.0) if q is not None]
    cinta(m, [(p + n*.006, n) for p, n in Q], .0105, .0045, lambda u, k, c, n: L2 if k == 1 else L1, tapas=(True, True))          # la correa por la nuca


# ------------------------------------------------------------------------------ bufanda
def bufanda(m):
    """Bufanda larga a rayas rojas y crema, dos vueltas al cuello, anudada a un lado con las dos puntas sueltas y flecos."""
    m.en('Cuello'); c = V(0, .512, .020); n = 24
    def sec(a, h, t, r0):
        o = V(math.sin(a), 0, math.cos(a)); r = r0 + .010*max(0, math.cos(a))
        return np.array([c + o*(r - t*.4) + V(0, h, 0), c + o*(r + t) + V(0, h*.6, 0), c + o*(r + t) - V(0, h*.6, 0), c + o*(r - t*.4) - V(0, h, 0)])
    for vu, (dy, r0, h) in enumerate(((-.010, .102, .026), (.026, .098, .022))):
        for i in range(n):
            a0, a1 = TAU*i/n, TAU*(i + 1)/n; Q = [sec(a, h, .016, r0) + V(0, dy + .004*math.sin(a*2 + vu), 0) for a in (a0, (a0 + a1)/2, a1)]
            m.loft(Q, (B1 if (i + vu) % 4 < 2 else BC), 'Pelo', (False, False), .03, .02)
    k = c + V(-.070, -.004, .088); m.loft([ovalo(k + V(0, 0, z), X, Y, w, h, n=9, p=2) for z, w, h in ((-.018, .022, .022), (-.002, .032, .030), (.014, .030, .028), (.024, .016, .014))], lambda u, kk, q, nn: B1 if kk % 3 else BC, jit=.04)          # nudo
    m.bufanda = {}
    for nm, g, dx, L in (('BufandaA', 1, .006, .260), ('BufandaB', -1, -.012, .200)):
        p0 = k + V(dx, -.016, .008); m.pieza(nm, p0, 'Cuello'); d = uni(V(g*.18 - .10, -1, .22))
        S_, N_ = marco(d, Z); secs = []
        for u, w in ((0, .024), (.18, .032), (.40, .036), (.70, .036), (.96, .034), (1.0, .034)):
            q = p0 + d*u*L + V(0, 0, .024*u*u); secs.append(np.array([q + S_*w, q + N_*.006, q - S_*w, q - N_*.005]))
        m.loft(secs, lambda u, kk, q, nn: BC if int(u*7) % 2 else B1, jit=.03)
        e = p0 + d*L + V(0, 0, .024)
        for j in range(5): f = (j - 2)/2; m.mechon(e + S_*f*.028, uni(d + S_*f*.15), .030, .0045, .0040, BC, C1, arriba=N_, perfil=((0, 1), (1, .6)))          # flecos


# ------------------------------------------------------------------------------ cuerda en bandolera, mosquetón y brújula
def cuerda(m):
    """La cuerda de escalar enrollada: del hombro izquierdo a la cadera derecha, en tres vueltas, con su hebra azul."""
    m.en('Torso'); P = []
    for a in np.linspace(-.30, TAU - .30, 29):
        an = a + .62; d = V(math.sin(an), 0, math.cos(an)); y = .394 + .112*math.sin(an) - .010*math.cos(an); q = m.pegar(['Torso', 'Panza'], [V(0, y, .010) + d*.5], [-d], .7)[0]
        if q is not None: P.append((q[0], uni(q[1])))
    P = [(p, uni(P[max(0, i - 1)][1] + n + P[min(len(P) - 1, i + 1)][1])) for i, (p, n) in enumerate(P)]
    for j, (alto, lado) in enumerate(((.020, -.016), (.028, 0), (.020, .016))):
        pts = []
        for i, (p, n) in enumerate(P):
            dd = uni(P[min(i + 1, len(P) - 1)][0] - P[max(i - 1, 0)][0]); sd = uni(np.cross(n, dd)); pts.append(p + n*(alto + .004*math.sin(i*1.9 + j*2)) + sd*lado)
        m.tubo(pts, [.0105]*len(pts), lambda u, k, c, nn, j=j: QA if (int(u*60) + j) % 9 == 0 else (Q1 if k % 2 else Q0), n=6, tapas=(False, False))
    fr = [i for i, (p, n) in enumerate(P) if n[2] > .55]; p, n = P[fr[len(fr)//2 - 1]] if fr else P[0]
    m.cuerda_mosqueton = (p + n*.040, n)
    c = p + n*.042 + V(0, -.010, 0); e = uni(np.cross(n, X)); m.mosq = dict(c=c, n=n)          # mosquetón: una D de aluminio con el gatillo
    D = [c + Y*.024*math.cos(a) + X*.016*math.sin(a)*(1.15 if math.sin(a) > 0 else .80) for a in np.linspace(0, TAU, 15)]
    m.tubo(D, [.0050]*15, lambda u, k, cc, nn: O0 if nn[1] > 0 else O1, 'Metal', n=5, tapas=(False, False))
    m.tubo([c + X*.018 + Y*.010, c + X*.010 - Y*.020], [.0032, .0032], S1, 'Metal', n=4)
    m.pieza('Brujula', c - Y*.024, 'Pecho')          # la brújula de latón cuelga del mosquetón
    b = c - Y*.064 + n*.006; m.tubo([c - Y*.022, b + Y*.018], [.0030, .0030], L2, n=4)
    m.loft([ovalo(b + n*z, X, Y, r, r, n=14, p=2) for z, r in ((-.006, .020), (-.003, .024), (.004, .024), (.006, .021))], [LT1, LT0, LT0, LT1], 'Metal', jit=.02)
    m.gema(b + n*.0068, n, .0185, .0010, C0, 'Pelo', n=14, h2=.0010, arriba=Y)
    m.caja(b + n*.0080 + Y*.006, uni(X*.3 + Y), uni(np.cross(n, uni(X*.3 + Y))), n, (.0030, .0100, .0010), B1, b=.3)          # la aguja roja
    m.caja(b + n*.0080 - Y*.006, uni(X*.3 + Y), uni(np.cross(n, uni(X*.3 + Y))), n, (.0030, .0090, .0010), S2, b=.3)
    m.gema(b + Y*.026, Y, .0060, .004, LT1, 'Metal', n=6)


# ------------------------------------------------------------------------------ mochila, bandera, catalejo y la pica
def mochila(m):
    c = V(0, .430, -.196); m.pieza('Mochila', c + V(0, .060, .040), 'Pecho'); m.moch = dict(c=c)
    def caja_r(cc, hw, hh, hd, col, r=.4):
        m.loft([biselada(cc + Z*z, X, Y, hw*f, hh*f, r) for z, f in ((-hd, .86), (-hd*.72, 1.0), (hd*.72, 1.0), (hd, .92))], col, 'Pelo', jit=.04)
    caja_r(c, .118, .138, .062, lambda u, k, q, n: mz(A1, A0, max(0, n[1])*.6) if n[2] < .3 else A2)
    caja_r(c + V(0, -.040, -.064), .084, .070, .016, lambda u, k, q, n: mz(A2, A1, max(0, n[1])*.6))          # bolsillo de atrás
    m.caja(c + V(0, -.004, -.082), X, Y, Z, (.084, .0050, .004), L1, b=.3)
    m.caja(c + V(0, .100, -.020), X, uni(V(0, .2, -1)), uni(V(0, 1, .2)), (.110, .060, .012), lambda u, k, q, n: mz(A2, A1, .5), b=.35)          # la tapa de arriba
    for x in (-.050, .050):          # correas de la tapa con hebilla
        m.caja(c + V(x, .040, -.072), X, Y, Z, (.010, .070, .004), L1, b=.3); m.caja(c + V(x, -.002, -.078), X, Y, Z, (.014, .012, .004), LT1, 'Metal', b=.4)
    m.loft([ovalo(c + V(0, -.134 - y, -.006), X, Z, .100*f, .050*f, n=10, p=2) for y, f in ((-.012, .96), (0, 1.0), (.020, .94), (.034, .70))], [A2, A3], jit=.05)          # el saco de dormir enrollado abajo
    for x in (-.060, .060): m.tubo([c + V(x, -.120, -.060), c + V(x, -.150, -.064), c + V(x, -.182, -.040), c + V(x, -.180, .010)], [.0060]*4, L2, n=4)
    # tirantes: de la tapa por encima de los hombros, por el pecho y debajo de los brazos
    for s in (1, -1):
        Q = [q for q in m.pegar(['Torso', 'Panza'], [V(s*x, y, z) for x, y, z in ((.080, .520, -.40), (.090, .560, -.06), (.090, .560, .08), (.084, .500, .40), (.084, .430, .40), (.090, .360, .40))], [V(0, 0, 1), V(0, -1, 0), V(0, -1, 0), V(0, 0, -1), V(0, 0, -1), V(0, 0, -1)], 1.0) if q is not None]
        m.en('Torso'); cinta(m, [(p + n*.006, n) for p, n in Q], .0150, .0060, lambda u, k, cc, nn: L1 if k == 1 else L2, tapas=(False, True))
        q, n = Q[-1]; m.caja(q + n*.012, X, Y, n, (.016, .012, .0035), LT1, 'Metal', b=.4)
        Q2 = [q for q in m.pegar(['Torso', 'Panza'], [V(s*.6, .350, z) for z in (.040, -.040, -.120)], [V(-s, 0, 0)]*3, 1.0) if q is not None]
        if Q2: cinta(m, [(p + n*.005, n) for p, n in Q2], .0120, .0050, L2, tapas=(False, False))
    m.en('Torso'); m.tubo([V(-.084, .432, .10), V(0, .420, .150), V(.084, .432, .10)], [.0060]*3, L2, n=4)          # la correa del pecho
    # bolsillo del costado derecho con el catalejo de latón
    m.en('Mochila'); bc = c + V(.122, -.030, .002); m.loft([biselada(bc + X*x, Z, Y, .040*f, .052*f, .4) for x, f in ((-.010, .9), (0, 1.0), (.020, 1.0), (.030, .9))], A2, 'Pelo', jit=.04)
    k = bc + V(.018, .030, 0); m.pieza('Catalejo', k, 'Mochila'); m.catalejo = dict(c=k, e=Y)          # se modela parado (+y) con el agarre en el pivote
    m.loft([ovalo(k + Y*y, X, Z, r, r, n=12, p=2) for y, r in ((-.070, .014), (-.064, .016), (-.010, .016), (-.006, .019), (.040, .019), (.044, .022), (.096, .022), (.100, .018))], lambda u, kk, q, n: LT0 if n[1] > .2 or kk % 3 == 0 else LT1, 'Metal', jit=.02)
    m.loft([ovalo(k + Y*y, X, Z, r, r, n=12, p=2) for y, r in ((.010, .0195), (.032, .0195))], L1, tapas=(False, False))          # funda de cuero al medio
    m.gema(k + Y*.101, Y, .016, .001, VI1, 'Vidrio', n=10, h2=.001)
    # la banderita de cumbre: palo en el costado izquierdo, tela roja con la montaña y la pezuña
    m.en('Mochila'); bp = c + V(-.112, -.090, -.020); m.pieza('Bandera', bp, 'Mochila'); m.bandera = dict(c=bp)
    m.tubo([bp + Y*y for y in (0, .16, .40, .60)], [.0074, .0072, .0068, .0062], [MA0, MA1, MA0], n=6); m.gema(bp + Y*.604, Y, .0110, .010, LT0, 'Metal', n=6)
    m.loft([ovalo(bp + Y*y, X, Z, r, r, n=6, p=2) for y, r in ((-.040, .001), (-.026, .006), (-.004, .0076))], [S2, S1], 'Metal')
    top = bp + Y*.596; m.pieza('Tela', top, 'Bandera')
    for sg in (1, -1):
        for j in range(4):
            u0, u1 = j/4, (j + 1)/4; on = lambda u: .010*math.sin(u*TAU*.8)
            q = np.array([top + Z*(-.150*u0) + X*on(u0) - Y*(.045*u0), top + Z*(-.150*u1) + X*on(u1) - Y*(.045*u1), top + Z*(-.150*u1) + X*on(u1) - Y*(.090 - .045*u1), top + Z*(-.150*u0) + X*on(u0) - Y*(.090 - .045*u0)])
            q = q + X*sg*.0022; nn = uni(Modelo._normal(q)); q = q if np.dot(nn, X*sg) > 0 else q[::-1]; m.cara(q, uni(Modelo._normal(q)), B1 if j % 2 == 0 else mz(B1, B0, .5), 'Pelo')
        ce = top + Z*-.050 - Y*.045 + X*sg*.0040          # la montaña blanca con su nieve
        tri = np.array([ce + Z*.026 - Y*.018, ce - Z*.026 - Y*.018, ce + Y*.020]); nn = uni(Modelo._normal(tri)); tri = tri if np.dot(nn, X*sg) > 0 else tri[::-1]; m.cara(tri, uni(Modelo._normal(tri)), BLANCO, 'Pelo')
    m.tubo([top + Y*.002, top - Y*.092], [.0080, .0080], [MA0, MA1], n=6)
    # la pica en la mochila: cabeza redonda con orejitas, gorrito de lana y gafitas como las de la cabra
    pk = V(.092, .560, -.160); m.pieza('Pika', pk, 'Mochila'); m.pika = dict(c=pk)
    hc = pk + V(0, .046, .010)
    m.loft([ovalo(pk + V(0, y, 0), X, Z, r, r*.92, n=12, p=2.1) for y, r in ((-.030, .040), (-.002, .046), (.020, .044))], PK1, jit=.04)          # el cuerpito (asoma)
    m.loft([ovalo(hc + V(0, y, 0), X, Z, w, w*.92, n=14, p=2.1) for y, w in ((-.040, .020), (-.030, .040), (-.010, .050), (.012, .050), (.032, .040), (.044, .020))], lambda u, k, q, n: mz(PK1, PK0, max(0, n[1])*.6) if n[2] < .6 else mz(PK0, C1, .5), jit=.04)
    for s in (1, -1):
        e = uni(V(s*.80, .55, .15)); b = hc + V(s*.038, .028, -.004); m.loft([ovalo(b + e*y, uni(np.cross(e, Z)), Z, w, w*.55, n=9, p=2) for y, w in ((-.004, .014), (.012, .020), (.026, .016), (.032, .006))], lambda u, k, q, n: ROSA if n[2] > .5 else PK1)
        m.gema(hc + V(s*.022, .004, .046), uni(V(s*.3, .1, 1)), .0100, .006, NEGRO, 'Pelo', n=7, h2=.004, arriba=Y)          # ojitos negros
        m.gema(hc + V(s*.019, .008, .052), uni(V(s*.3, .2, 1)), .0035, .001, C0, 'Brillo', n=5)
        for i in range(2): m.mechon(hc + V(s*.012, -.012, .046), uni(V(s, .10 - .25*i, .25)), .044, .0016, .0016, PK3, PK3, perfil=((0, 1), (1, .2)), jit=0, jit_p=0)          # bigotes
    m.gema(hc + V(0, -.004, .052), uni(V(0, .2, 1)), .0070, .004, NARIZ, 'Pelo', n=6, h2=.004, arriba=Y)
    m.loft([ovalo(hc + V(0, .030 + y, -.004), X, Z, w, w, n=12, p=2) for y, w in ((-.004, .046), (.006, .046), (.030, .036), (.050, .020), (.060, .006))], lambda u, k, q, n: LA0 if int(u*5) % 2 else LA1, jit=.04)          # gorrito de lana
    m.loft([ovalo(hc + V(0, .094 + y, -.006), X, Z, r, r, n=9, p=2) for y, r in ((-.012, .006), (-.004, .016), (.008, .016), (.016, .006))], BC, jit=.05)          # pompón
    for s in (1, -1): m.loft([ovalo(hc + V(s*.020, .026, .040) + uni(V(s*.2, .5, 1))*z, X, Y, r, r, n=10, p=2) for z, r in ((-.002, .014), (.004, .015), (.006, .012))], lambda u, k, q, n: LT0 if u < .6 else VI0, 'Metal', jit=.02)          # gafitas en el gorro
    m.pieza('PikaMano', pk + V(.040, .010, .020), 'Pika')          # la patita que saluda
    m.loft([ovalo(pk + V(.040, .010, .020) + uni(V(.35, 1, .3))*y, X, Z, r, r, n=8, p=2) for y, r in ((-.004, .010), (.020, .014), (.034, .012), (.040, .005))], [PK1, PK0], jit=.04)
    m.pieza('PikaCierra', hc + V(0, .006, .050), 'Pika', escala=.002)          # ojitos cerrados (duerme)
    for s in (1, -1): m.tubo([hc + V(s*.022 + s*.010*math.cos(a), .006 + .004*math.sin(a), .054) for a in np.linspace(.2, math.pi - .2, 6)], [.0026]*6, NEGRO, n=4)


# ------------------------------------------------------------------------------ efectos (escondidos hasta que un clip los usa)
FX = dict(Estrella=3, Polvo=8, Roca=6, Copo=6, Vaho=3, Nota=3, Zeta=3, Cuerda=16)
def efectos(m):
    o = V(0, .40, 0); chico = lambda n, p=None: m.pieza(n, o if p is None else p, 'Cabra', escala=.002)
    chico('FxAviso'); m.loft([biselada(o + V(0, y, 0), X, Z, w, w*.8, .4) for y, w in ((-.045, .016), (.10, .034), (.115, .028))], BLANCO, 'FxRojo', jit=0, jit_p=0); m.caja(o + V(0, -.085, 0), X, Y, Z, (.020, .019, .017), BLANCO, 'FxRojo', b=.5, jit=0, jit_p=0)
    for i in range(FX['Estrella']):
        chico(f'FxEstrella{i}')
        for r1, r2, h, mat, n in ((.090, .036, .022, 'FxSol', 5), (.050, .022, .030, 'Brillo', 5)):
            A = [V(math.cos(TAU*k/(2*n) + math.pi/2), math.sin(TAU*k/(2*n) + math.pi/2), 0)*(r1 if k % 2 == 0 else r2) for k in range(2*n)]
            for s in (1, -1):
                for k in range(2*n): q = np.array([o + V(0, 0, s*h), o + A[k], o + A[(k + 1) % (2*n)]]); nn = Modelo._normal(q); q = q if nn[2]*s > 0 else q[::-1]; m.cara(q, uni(nn)*np.sign(nn[2])*s, BLANCO, mat)
    for i in range(FX['Polvo']):          # nieve en polvo: bolitas blancas azuladas
        chico(f'FxPolvo{i}'); S, N = marco(uni(V(m.az.uniform(-.4, .4), 1, m.az.uniform(-.4, .4))), Z); e = np.cross(S, N)*-1
        m.loft([ovalo(o + e*y, S, N, r, r, n=7, p=2) for y, r in ((-.056, .014), (-.036, .046), (.002, .060), (.036, .044), (.055, .014))], mz(rgb('#f6fbff'), rgb('#cfe0f2'), .5*(i % 2)), jit=.05)
    for i in range(FX['Roca']):          # piedras de la avalancha: anchas abajo y en punta
        chico(f'FxRoca{i}'); k = .8 + .25*(i % 3); col = (rgb('#9aa0ab'), rgb('#7c8290'), rgb('#b4a690'))[i % 3]
        m.loft([ovalo(o + V(0, y*k, 0), X, Z, w*k, w*k*.85, n=6, p=1.7, fase=.3*i) for y, w in ((-.030, .034), (-.010, .044), (.014, .034), (.034, .010))], [col*.8, col, col*1.1], jit=.08)
        m.gema(o + V(.010, .028*k, .006), uni(V(.2, 1, .1)), .018*k, .008, BLANCO, 'Pelo', n=5, aplana=.6)          # su gorrito de nieve
    for i in range(FX['Copo']):          # copos de seis brazos
        chico(f'FxCopo{i}')
        for k in range(3):
            a = math.pi*k/3; d = V(math.cos(a), math.sin(a), 0); m.caja(o, d, np.cross(Z, d), Z, (.040, .0042, .0030), BLANCO, 'FxHielo', b=.3, jit=0, jit_p=0)
            for sg in (1, -1):
                for u in (.55,):
                    b = o + d*sg*.040*u; v = uni(d*sg + np.cross(Z, d)*.8); w = uni(d*sg - np.cross(Z, d)*.8); m.caja(b + v*.008, v, np.cross(Z, v), Z, (.010, .0032, .0024), BLANCO, 'FxHielo', b=.3, jit=0, jit_p=0); m.caja(b + w*.008, w, np.cross(Z, w), Z, (.010, .0032, .0024), BLANCO, 'FxHielo', b=.3, jit=0, jit_p=0)
    for i in range(FX['Vaho']):          # el vaho del frío: nubecita blanca
        chico(f'FxVaho{i}')
        for dx, dy, r in ((0, 0, .030), (.030, .008, .024), (-.026, .006, .022), (.010, .024, .020)): m.loft([ovalo(o + V(dx, dy + y, 0), X, Z, rr, rr, n=8, p=2) for y, rr in ((-r*.9, r*.3), (-r*.4, r*.9), (r*.3, r*.9), (r*.85, r*.3))], [rgb('#ffffff'), rgb('#e4eef8')], jit=.03)
    for i in range(FX['Nota']):          # nota musical del canto tirolés
        chico(f'FxNota{i}'); col = rgb('#fff3c4')
        m.loft([ovalo(o + V(0, 0, z), X, Y, .020, .015, n=10, p=2, fase=.3) for z in (-.005, .005)], col, 'FxSol', jit=0); m.caja(o + V(.017, .040, 0), X, Y, Z, (.0040, .040, .0045), col, 'FxSol', b=.3); m.caja(o + V(.030, .074, 0), uni(V(1, -.6, 0)), uni(V(.6, 1, 0)), Z, (.016, .0050, .0045), col, 'FxSol', b=.3)
    for i in range(FX['Zeta']): chico(f'FxZeta{i}'); m.caja(o + V(0, .034, 0), X, Y, Z, (.034, .0085, .008), BLANCO); m.caja(o - V(0, .034, 0), X, Y, Z, (.034, .0085, .008), BLANCO); d = uni(V(.052, .060, 0)); m.caja(o, d, uni(np.cross(Z, d)), Z, (.040, .0085, .0078), BLANCO)
    chico('FxMarca')          # aviso en el suelo donde va a caer
    anillo(m, o + V(0, .004, 0), Y, .46, .012, lambda i: BLANCO, n=32, n2=4, arriba=Z, mat='FxRojo')
    for i in range(8): a = TAU*i/8; d = V(math.sin(a), 0, math.cos(a)); m.caja(o + d*.36 + V(0, .004, 0), np.cross(Y, d), Y, d, (.010, .003, .050), BLANCO, 'FxRojo', b=.4, jit=0, jit_p=0)
    chico('FxGrieta')          # la grieta que queda en el suelo después del salto
    for i in range(7):
        a = TAU*i/7 + .3; d = V(math.sin(a), 0, math.cos(a)); q = o + V(0, .003, 0); P = []
        for k in range(4): P.append(q.copy()); q = q + uni(d + V(math.sin(i*3 + k), 0, math.cos(i*5 + k))*.4)*(.10 - .015*k)
        m.tubo(P, [.012, .010, .007, .002], rgb('#2d3440'), n=4, aplana=.25)
    for i in range(FX['Cuerda']):          # tramos de la cuerda que se lanza (se ubican uno detrás de otro)
        chico(f'FxCuerda{i}'); m.tubo([o - Z*.072, o + Z*.072], [.0100, .0100], lambda u, k, c, n, i=i: QA if i % 5 == 2 and k % 2 else (Q1 if k % 2 else Q0), n=6)
    chico('FxGarfio')          # el garfio de tres uñas en la punta de la cuerda (apunta a +z)
    m.tubo([o - Z*.030, o + Z*.075], [.0135, .0120], S1, 'Metal', n=6); anillo(m, o - Z*.050, Z, .021, .0060, lambda i: S2, n=10, n2=4, arriba=Y, mat='Metal')
    for k in range(3):
        a = TAU*k/3; d = V(math.cos(a), math.sin(a), 0); P = [o + Z*.069, o + Z*.090 + d*.030, o + Z*.075 + d*.066, o + Z*.039 + d*.075]; m.tubo(P, [.0105, .0099, .0084, .0015], [S1, S0], 'Metal', n=5)


def construir(con_clips=True, solo=None):
    m = Modelo(NOMBRE, 17); materiales(m); m.angulo = ANGULO
    tronco(m); pelo_tronco(m); piernas(m); brazos(m); cola(m); cabeza(m); flequillo(m); cuernos(m); orejas(m); ojos(m); gafas(m); bufanda(m); cuerda(m); mochila(m); efectos(m)
    suelto = lambda n: n.startswith(('Fx', 'Globo', 'Pupila', 'Parpado', 'Bajo', 'Equis', 'Mareo', 'Risa', 'Lengua', 'Ojo', 'Catalejo', 'Bandera', 'Tela', 'Pika', 'Gafas', 'Brujula'))
    m.hornear_luz(sin_piezas=[n for n in m.orden if suelto(n)], sin_mats=('Brillo',), dist=.34, minimo=.42, gama=.80, tinte=(1.0, .93, .90))
    for grupo in (('Catalejo',), ('Bandera', 'Tela'), ('Pika',), ('Gafas',), ('Brujula',)): m.hornear_luz(sin_piezas=[n for n in m.orden if not n.startswith(grupo)], sin_mats=('Brillo',), dist=.10, minimo=.50, gama=.8, tinte=(1.0, .93, .90), suelo=-1e9)
    if con_clips:
        import cabra_clips as A; A.animar(m, solo)
    else: m.clip('Reposo', .1, lambda t: {'Cuerpo': dict(t=V(0, 3e-5, 0))})
    return m

if __name__ == '__main__':
    ruta = sys.argv[1] if len(sys.argv) > 1 else os.path.join(RAIZ, 'arte3d/pruebas/cabra/Cabra_montanista.glb'); os.makedirs(os.path.dirname(ruta), exist_ok=True)
    quieto = len(sys.argv) > 2 and sys.argv[2] == '--quieto'
    m = construir(not quieto, None if quieto or len(sys.argv) <= 2 else set(sys.argv[2].split(','))); print(m.escribir(ruta), ruta)
