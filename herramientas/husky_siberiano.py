"""Husky siberiano, corazón de aurora: diseño en 3D del ninja de los perros. No necesita Godot ni nada fuera de numpy.

Quién es: el ninja más callado del norte, hasta que abre la boca. Camina sin ruido, borra sus huellas con la cola y nadie lo ve llegar. Pero es un husky: habla solo, contesta y
aúlla. Su secreto: no sabe guardar secretos. De noche se los cuenta todos al cielo, y el cielo se enciende: la aurora son sus secretos. Por eso usa máscara. No es para esconderse:
es para acordarse de no hablar.

Es el de hoy: gris y blanco, traje negro con pañuelo rojo, máscara en el hocico, ninjatō de hoja celeste con guarda dorada y shuriken de hielo. Lo suyo, y no de los otros perros:
la cara blanca en forma de corazón con el pico gris que baja entre los ojos, orejas paradas, hocico de cuña, un ojo con reflejo celeste y el otro miel, la «nariz de nieve» (la raya
rosada que a los husky de verdad les sale en invierno) y la cola que barre hacia un lado.

Es grande y fuerte sin dejar de ser esbelto: espalda ancha, pecho hondo, cintura fina y patas largas (2,5 bloques en el juego). La primera versión, más chica, está en el
commit 4afb309b; crece() trae sus posturas a este cuerpo.

  python3 herramientas/husky_siberiano.py salida.glb [--pose=solo] [--luz=90]

Se arma ya en su pose. Mira hacia +Z; D es +X (su izquierda) e I es -X (su derecha, la del ninjatō). La ropa está en husky_siberiano_ropa.py.

De golden_retriever.py se usan solo las herramientas, en una copia privada (G): cómo se pide una mano en el mango, cómo se dobla el cuerpo, cómo se arma una mano. Las medidas, la
cara, las orejas, el pelaje, las patas y la cola son suyas, y al Golden no se le mueve un pelo.
"""
import importlib.util, math, os, random, sys
import numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI)

def copia(archivo, **en_lugar_de):
    """Una copia privada de <archivo>.py. en_lugar_de: qué módulo recibe cuando importa cada nombre."""
    n = archivo + '_del_husky'; sp = importlib.util.spec_from_file_location(n, os.path.join(AQUI, archivo + '.py')); q = importlib.util.module_from_spec(sp); antes = {k: sys.modules.get(k) for k in en_lugar_de}; sys.modules.update(en_lugar_de); sys.modules[n] = q
    try: sp.loader.exec_module(q)
    finally:
        for k, v in antes.items():
            if v is None: sys.modules.pop(k, None)
            else: sys.modules[k] = v
    return q

G = copia('golden_retriever')
from prismas import *
from chapas import superficie, linea, chapa, relieve, ribete, pano, espejado
from raton_ladron import bola, aro, disco, tela, costura, cuerda
from golden_retriever import c_, X, Y, Z, polar, frente, gau, tabla, anillos, alrededor, onda, CORTO, RAIZ

NOMBRE = G.NOMBRE = 'Husky_Siberiano'
# ------------------------------------------------------------------------------ colores
N0, N1, N2, N3, N4, N5, N6 = c_('#c2cbdb', '#939fb6', '#69748c', '#475269', '#323b4f', '#222938', '#151923')           # el gris: de la punta al sol hasta la raíz
B0, B1, B2, B3 = c_('#ffffff', '#f6f8fc', '#dde4f0', '#b4bfd4')                                                        # lo blanco, con la sombra azulada de la nieve
U0, U1, U2 = c_('#4a4652', '#201d27', '#0f0d13')                                                                      # trufa, borde de los ojos, uñas
PAD, PAD2 = c_('#3a343e', '#5e5461'); NIEVE_NARIZ = c_('#f0a3a6')[0]
BOCA, LENGUA, LENGUA2, ENCIA, ROSA, ROSA2 = c_('#4a1420', '#ff8f9f', '#dc5f74', '#7c3f48', '#f7c0bc', '#d99a9c')
for _k, _v in dict(D0=N0, D1=N0, D2=N1, D3=N2, D4=N3, D5=N5, D6=N6, C0=B0, C1=B1, C2=B2, C3=B3, U0=U0, U1=U1, U2=U2, PAD=PAD, PAD2=PAD2, BOCA=BOCA, LENGUA=LENGUA, LENGUA2=LENGUA2, ENCIA=ENCIA, ROSA=ROSA, ROSA2=ROSA2).items(): setattr(G, _k, _v)      # con qué color trabajan las herramientas
G.LUCES = LUCES = G.LUCES + ('Aurora1', 'Aurora2', 'Aurora3', 'Aurora4', 'Veneno', 'Hielo')
PUA = ((0, .42), (.16, .90), (.40, 1.0), (.66, .70), (.86, .32), (1, 0))                                                # el pelo de nieve: derecho, tieso y en punta
LOMO, COSTADO, BLANCO, PASO = ((N6, N3), (N5, N4), (N6, N4)), ((N5, N2), (N5, N3), (N4, N2)), ((B2, B0), (B1, B0), (B2, B1)), ((N3, B3), (N2, B2), (N3, N0))

# ------------------------------------------------------------------------------ medidas: perro de tiro. Espalda ancha, pecho hondo, cintura corta y patas largas: fuerte arriba, esbelto abajo
#          y      z     lado  adelante atrás
TRONCO = [(1.155, -.012, .246, .204, .208), (1.225, -.004, .230, .196, .192), (1.295, .004, .240, .212, .194), (1.390, .016, .290, .256, .216), (1.495, .026, .356, .306, .250), (1.600, .026, .424, .318, .276), (1.695, .016, .420, .280, .284), (1.780, .010, .334, .222, .256), (1.855, .020, .246, .184, .204), (1.920, .034, .196, .166, .176)]
CADERA = [(0.890, -.012, .128, .126, .138), (0.950, -.014, .236, .200, .232), (1.030, -.016, .290, .236, .276), (1.105, -.014, .280, .224, .256), (1.160, -.012, .250, .204, .216), (1.220, -.006, .222, .184, .186)]
P_T, P_C = tabla(TRONCO), tabla(CADERA)
en_torso = superficie(lambda g, y: P_T(g, y), lambda g, y: P_T.eje(y)); en_cad = superficie(lambda g, y: P_C(g, y), lambda g, y: P_C.eje(y))
HOMBRO, CODO, MUNECA = V(.492, 1.712, -.010), V(.664, 1.380, -.066), V(.752, 1.050, .096)
INGLE, RODILLA, TOBILLO, PLANTA = V(.168, 1.050, -.014), V(.232, .636, .066), V(.250, .212, -.054), V(.256, .052, .132)
KM = 1.24
RB = lambda t: float(np.interp(t, (-.05, .12, .28, .46, .70, .92, 1.05), (.136, .152, .160, .150, .120, .103, .101)))      # el bíceps
RA = lambda t: float(np.interp(t, (-.05, .10, .26, .46, .70, .90, 1.02), (.106, .126, .134, .124, .100, .086, .084)))
RM = lambda t: float(np.interp(t, (-.08, .10, .30, .52, .74, .92, 1.05), (.140, .182, .200, .182, .146, .122, .116)))
RC = lambda t: float(np.interp(t, (-.05, .10, .30, .52, .74, .92, 1.04), (.110, .129, .133, .115, .094, .086, .088)))      # la pantorrilla
def ancho(y): return float(np.interp(y, (.98, 1.11, 1.23, 1.36, 1.49, 1.61, 1.78), (38, 42, 42, 46, 52, 60, 76)))           # medio ancho de lo blanco del pecho y la panza, en grados
V1 = dict(HOMBRO=V(.346, 1.286, -.008), CODO=V(.494, 1.030, -.050), MUNECA=V(.590, .782, .080), INGLE=V(.152, .756, -.012), TOBILLO=V(.216, .174, -.040))      # las medidas del primer Husky: de ahí se traducen sus posturas y su ropa
Y_V1, Y_V2 = (0, .174, .462, .620, .756, .824, .885, .926, .992, 1.075, 1.165, 1.250, 1.328, 1.396, 1.452, 1.716, 2.2), (0, .212, .636, .890, 1.050, 1.120, 1.178, 1.225, 1.295, 1.390, 1.495, 1.600, 1.705, 1.795, 1.875, 2.195, 2.68)
def ya(y): return float(np.interp(y, Y_V1, Y_V2))                                                                      # una altura del primer Husky, en este cuerpo
KP = TOBILLO[1]/V1['TOBILLO'][1]                                                                                       # las patas y las botas, más grandes
HC = V(0, 2.195, .175); TC = V(0, .000, .008)
def h_(x, y, z): return HC + V(x, y, z)
COLA = [(0, 1.105, -.225), (.090, 1.085, -.430), (.280, 1.030, -.590), (.520, 1.000, -.620), (.735, 1.070, -.560), (.865, 1.225, -.485), (.890, 1.405, -.430)]      # sale baja, barre hacia su izquierda y remata en alto: deja ver la espalda
for _k in 'TRONCO CADERA P_T P_C en_torso en_cad HOMBRO CODO MUNECA INGLE RODILLA TOBILLO PLANTA KM RB RA RM RC ancho HC TC h_ COLA ya'.split(): setattr(G, _k, globals()[_k])
GESTO, EJES_MANO, EJE_OJO, AGARRE, Pose, ase, baston_en = G.GESTO, G.EJES_MANO, G.EJE_OJO, G.AGARRE, G.Pose, G.ase, G.baston_en

def materiales(m):
    G.materiales(m)
    for n, e, f in (('Aurora1', (.10, 1.0, .46), .95), ('Aurora2', (.06, .74, .86), .95), ('Aurora3', (.42, .28, 1.0), 1.05), ('Aurora4', (1.0, .24, .70), .90), ('Veneno', (.26, .92, .12), .80)): m.material(n, tuple(q*.18 for q in e), emis=e, fuerza=f, rug=.5)
    m.material('Hielo', (.44, .54, .60), emis=(.05, .20, .32), fuerza=.9, rug=.1, met=.4)

# ------------------------------------------------------------------------------ cabeza
#          z      y     lado  arriba abajo: cuña ancha atrás que se angosta hacia el hocico
CRANEO = [(-.282, .014, .092, .090, .086), (-.248, .018, .198, .168, .160), (-.164, .026, .286, .236, .228), (-.050, .030, .322, .260, .256), (.054, .024, .320, .254, .262), (.136, .006, .294, .232, .254), (.194, -.020, .252, .194, .228), (.236, -.046, .190, .142, .186), (.262, -.066, .126, .088, .124)]
CANO = ((.140, -.058, .198, .120, .124), (.214, -.074, .174, .110, .106), (.290, -.083, .150, .099, .090), (.362, -.089, .129, .088, .076), (.428, -.093, .110, .077, .064), (.474, -.095, .084, .060, .050), (.496, -.095, .046, .032, .030))
ABRE = lambda: GESTO.get('boca', 'cerrada') == 'abierta'
def en_cara(m, az, el, piezas=('Cabeza',)):
    a, e = math.radians(az), math.radians(el); d = V(math.sin(a)*math.cos(e), math.sin(e), math.cos(a)*math.cos(e)); return m.pegar(list(piezas), [HC + TC + d*1.4], [-d])[0]
CORAZON = [(0, .016), (.020, .056), (.046, .140), (.088, .212), (.142, .230), (.198, .198), (.242, .124), (.276, .024), (.304, -.090), (.312, -.200), (.296, -.300)]      # el borde de arriba de lo blanco: dos lomas y, al medio, el pico gris
def gris(q):
    """Cuánto de gris hay en ese punto de la cara: 0 blanco, 1 gris. Lo blanco dibuja un corazón, como en los husky de verdad."""
    x, y, z = q; ax = abs(x); yb = float(np.interp(ax, [a for a, _ in CORAZON], [b for _, b in CORAZON])); f = suave((y - yb + .018)/.036)
    puente = suave((.034 - .050*max(0, z - .20) - ax)/.016)*suave((.425 - z)/.09)*(1 if y > -.075 else 0)              # la raya gris que baja por el puente del hocico y se pierde antes de la nariz
    atras = suave((-.02 - z)/.07); return min(1.0, max(f, puente*.80, atras))
def tono(q, n, k=0): return mz(mz(B2, B0, min(1, max(0, .60 + .45*n[1]))), mz(N4, N2, min(1, max(0, .36 + .42*n[1] + .12*k))), gris(q))
def color_cabeza(u, k, c, n): return tono(c - HC, n)

def cabeza(m):
    m.pieza('Cuello', (0, 1.830, .022), 'Torso'); m.loft([ovalo((0, y, z), X, Z, a, b, c, n=14, fase=.5) for y, z, a, b, c in ((1.720, -.002, .262, .196, .222), (1.830, .020, .226, .184, .206), (1.940, .056, .206, .176, .192), (2.060, .092, .196, .168, .180))], lambda u, k, c, n: B2 if n[2] > .1 else N4, jit=.05)
    m.pieza('Cabeza', (0, 1.960, .080), 'Cuello'); m.loft([ovalo(h_(0, y, z), X, Y, a, b, c, n=36, p=2.12, fase=.5) for z, y, a, b, c in [tuple(curva([(i/(len(CRANEO) - 1), np.array(q)) for i, q in enumerate(CRANEO)], u)) for u in np.linspace(0, 1, 15)]], color_cabeza, jit=.02); ab = ABRE()
    m.loft([ovalo(h_(0, y, z), X, Y, a, b, c, n=18, p=2.4, fase=.5) for z, y, a, b, c in CANO], lambda u, k, c, n: tono(c - HC, n) if n[1] > -.62 or not ab else BOCA, jit=.02)
    P = [(0, .072, .206), (0, .034, .244), (0, .012, .300), (0, -.003, .368), (0, -.018, .440)]; secs = []              # el puente: recto y angosto
    for i, (q, w, h) in enumerate(zip(P, (.046, .056, .056, .052, .042), (.012, .020, .018, .016, .013))): a, b = np.array(P[max(0, i - 1)]), np.array(P[min(4, i + 1)]); S, N = marco(uni(b - a), Z + Y*.6); secs.append(ovalo(h_(*q), S, N, w, h, .034, n=12, p=2.3, fase=.5))
    m.loft(secs, color_cabeza, jit=.02)
    for sg in (1, -1): belfo(m, sg)
    boca(m); nariz(m)

#        z      x     y      a     b     c
BELFO = ((.108, .180, -.112, .022, .036, .034), (.168, .176, -.124, .048, .068, .060), (.238, .156, -.133, .067, .087, .077), (.308, .127, -.138, .075, .091, .081), (.374, .097, -.138, .076, .087, .077), (.430, .070, -.131, .067, .072, .063), (.470, .050, -.122, .049, .050, .043), (.490, .042, -.118, .020, .020, .018))
def belfo(m, sg):
    """El labio firme, pegado al hocico: no le cuelga nada. Solo sube la comisura."""
    m.en('Cabeza'); ab = ABRE(); s = GESTO.get('sonrisa', 1.0)*(1.0 if sg > 0 else .55); in_ = GESTO.get('infla', 0.0)
    m.loft([ovalo(h_(sg*(x + .034*in_*gau(z, .27, .11)), y + .052*s*max(0, (.27 - z)/.16), z), X, Y, a*(1 + .60*in_*gau(z, .27, .12)), b*(1 + .34*in_*gau(z, .27, .12)), c*(1 + .30*in_*gau(z, .27, .12)), n=16, p=2.15, fase=.5) for z, x, y, a, b, c in BELFO], lambda u, k, c, n: mz(B2, B0, min(1, max(0, .62 + .42*n[1] + .15*n[2]))) if not (ab and n[1] < -.42 and n[0]*sg < .35 and c[2] - HC[2] < .46) else (mz(ENCIA, BOCA, .45) if n[1] > -.75 else BOCA), jit=.02)
    for i, (z, dy) in enumerate(((.414, .014), (.380, -.020), (.334, .010), (.298, -.026))):
        q = m.pegar(['Cabeza'], [h_(sg*.60, -.122 + dy, z)], [V(-sg, 0, 0)])[0]
        if q: p, n = q; m.gema(p + n*.001, n, .0070, .0030, N3, 'Pelo', n=6, jit_p=0); d = uni(V(sg*1, .02 - .12*(i % 2), -.20)); L = .080 - .008*i; m.tubo([p + d*L*t + V(0, -.12, -.20)*L*t*t for t in np.linspace(0, 1, 6)], [.0026*(1 - t)**.6 + .0004 for t in np.linspace(0, 1, 6)], N5, 'Pelo', n=4, jit=0)

LABIO = ((.000, -.180, .484), (.036, -.193, .474), (.074, -.205, .440), (.106, -.210, .386), (.134, -.198, .322), (.158, -.166, .262), (.180, -.112, .218), (.202, -.050, .186))
def boca(m):
    """Cerrada, con la sonrisa cargada a su izquierda y un colmillo que no le cabe. Cerrarla del todo es lo que más le cuesta en la vida."""
    ab = ABRE(); m.en('Cabeza'); s = GESTO.get('sonrisa', 1.0)
    for sg in (1, -1):
        k_ = s*(1.0 if sg > 0 else .62); P = [h_(0, -.142, .494)]
        for z, x, y, a, b, c in [q_ for q_ in BELFO[::-1] if q_[0] > .15]: t = math.radians(np.interp(z, (.20, .27, .33, .40, .48), (mz(-46, 4, k_), mz(-55, -20, k_), mz(-62, -46, k_), -66, -78))); P.append(h_(sg*(x + (a + .002)*math.cos(t)), y + .052*k_*max(0, (.27 - z)/.16) + (c + .002)*math.sin(t), z))
        fin = P[-1]; P += [fin + V(sg*x, y*k_ + (1 - k_)*-.004, z) for x, y, z in ((.012, .026, -.020), (.014, .050, -.036), (.006, .070, -.048))]; m.tubo(P, [.0070, .0072, .0080, .0086, .0090, .0092, .0090, .0085, .0080, .0068, .0034][-len(P):], U1, 'Piel', n=6, jit=.02)
    if not ab and GESTO.get('colmillo', True): G.diente(m, h_(.098, -.206, .432), V(.10, -1, .12), .052, .0165)
    m.pieza('Mandibula', h_(0, -.138, .080), 'Cabeza')
    m.loft([ovalo(h_(0, y, z), X, Y, a, b, c, n=16, p=2.3, fase=.5) for z, y, a, b, c in ((.024, -.200, .172, .030, .056), (.105, -.206, .156, .030, .056), (.195, -.207, .128, .030, .050), (.285, -.206, .100, .028, .043), (.362, -.203, .076, .026, .036), (.410, -.198, .052, .021, .028), (.432, -.193, .028, .013, .017))], lambda u, k, c, n: BOCA if n[1] > .55 and ab else mz(B2, B0, min(1, max(0, .46 + .3*u - .2*n[1]))), jit=.02)
    if not ab: return
    m.en('Cabeza'); bola(m, h_(0, -.146, .118), (.140, .084, .100), BOCA, 'Piel', n=12, jit=.03)
    for sg in (1, -1): G.diente(m, h_(sg*.066, -.182, .416), V(sg*.06, -1, .06), .052, .0165); [G.diente(m, h_(sg*x, -.176, z), V(0, -1, 0), .026, .0150) for x, z in ((.098, .352), (.118, .294), (.133, .238))]
    m.en('Mandibula'); bor = [(.166, -.188, .070), (.158, -.188, .165), (.136, -.190, .262), (.109, -.190, .344), (.076, -.188, .402), (.038, -.184, .432)]; bor = bor + [(0, -.183, .440)] + [(-x, y, z) for x, y, z in bor[::-1]]; m.tubo([h_(*q) for q in bor], [.0100]*len(bor), U1, 'Piel', n=6, jit=.03)
    for sg in (1, -1): G.diente(m, h_(sg*.058, -.188, .392), V(sg*.10, 1, .06), .048, .0155)
    m.pieza('Lengua', h_(0, -.186, .170), 'Mandibula'); f = GESTO.get('lengua', .0); se = []                             # f = 1: la saca y le cuelga a un lado
    for i, (z, y, a, g) in enumerate(((.060, -.200, .066, .018), (.150, -.182, .088, .020), (.250, -.176, .088, .020), (.330, -.178, .078, .019), (.384, -.184, .063, .015), (.410, -.190, .028, .008))):
        x, dy, dz = 0, 0, 0
        if f: x, dy, dz = f*.040*(i/5)**2, -f*(.0 if i < 3 else (.004, .040, .120)[i - 3]), f*(.0 if i < 3 else (.060, .100, .092)[i - 3]); a *= 1 + .25*f*(i > 2)
        N = Y if not f or i < 4 else uni(V(0, .5, 1)); se.append(np.array([h_(x, y + dy, z + dz) + X*a*q_ + N*g*h for q_, h in ((-1, 0), (-.74, .9), (-.3, 1.05), (0, .5), (.3, 1.05), (.74, .9), (1, 0), (.6, -.7), (0, -.9), (-.6, -.7))]))
    m.loft(se, lambda u, k, c, n: mz(LENGUA2, LENGUA, min(1, .35 + .8*u)), 'Piel', jit=.02)

def nariz(m):
    """Grande y negra, con la raya rosada al medio: la «nariz de nieve», que a los husky les sale en invierno."""
    m.pieza('Nariz', h_(0, -.036, .448), 'Cabeza'); per = ((.017, .036), (.046, .041), (.070, .024), (.073, -.005), (.051, -.029), (.017, -.046), (-.017, -.046), (-.051, -.029), (-.073, -.005), (-.070, .024), (-.046, .041), (-.017, .036)); yc = -.052; q = lambda z, k, dy=0.0: np.array([h_(x*k, yc + y*k + dy, z - .10*max(0, y)*k) for x, y in per])
    m.loft([q(.424, 1.05), q(.470, 1.06), q(.506, .94, .002), q(.523, .62, .005), q(.529, .26, .008)], lambda u, k, c, n: mz(U1, U0, min(1, max(0, .16 + .75*n[1]))), 'Trufa', jit=.03)
    m.loft([np.array([h_(x*w, yc + y, z) + uni(V(0, a, b))*al for x, al in ((-1, -.004), (-.55, .0035), (.55, .0035), (1, -.004))]) for y, z, a, b, w in ((.049, .446, 1, .1, .012), (.046, .474, 1, .3, .019), (.037, .505, .8, .7, .021), (.012, .5275, .3, 1, .018), (-.014, .5250, -.1, 1, .012), (-.034, .511, -.4, 1, .006))], NIEVE_NARIZ, 'Trufa', (False, False), jit=.02)
    for sg in (1, -1): m.tubo([h_(sg*.027, yc - .012, .524), h_(sg*.046, yc - .002, .512), h_(sg*.061, yc + .013, .488)], [.0072, .0110, .0062], U2, 'Piel', n=6, aplana=.7)
    m.gema(h_(-.036, yc + .032, .508), uni(V(-.25, .75, .62)), .0150, .0045, V(1, 1, 1), 'Brillo', n=7, aplana=.5)
    m.tubo([h_(0, yc - .046, .508), h_(0, yc - .070, .502), h_(0, yc - .092, .494)], [.0074, .0074, .0080], U2, 'Piel', n=5)

# ------------------------------------------------------------------------------ ojos: cualquiera de los seis que eligió wAr; el reflejo de abajo, celeste a su izquierda y miel a su derecha
G.en_cara = en_cara
O = copia('golden_retriever_ojos', golden_retriever=G)
import ojos_perro as OP, ojos_tallados as OT
SEIS = ('clasico', 'luna', 'cachorro', 'eclipse', 'sol', 'grande'); ESTILO = 'clasico'                                   # el primero es el que trae puesto
O.OJOS['clasico'].update(az=24.5, el=8.5, R=.108, sale=.036, ceja=29.5); O.OJOS['sol'].update(az=25.0, el=9.0, R=.112, sale=.036, ceja=30.5); O.OJOS['grande'].update(az=25.5, el=9.0, R=.120, sale=.036, ceja=32.0)
O.D2, O.D3 = B1, B2                                                                                                    # el párpado, blanco como la cara
for _k in ('luna', 'cachorro', 'eclipse'): q_ = OP.PERROS[_k]; O.OJOS[_k] = dict(O.COMUN, tallado=True, az=25.0, el=9.0, R=.110, sale=.034, luces=(), hw=q_['hw'], U=q_['U'], D=q_['D'], ceja=31.5, gestos=q_['gestos'])
MIEL = OP.MIEL; CELESTE = ((.86, .98, 1.0), (.38, .74, .96), (.10, .30, .58))                                              # de los husky de verdad: uno de cada color
REFLEJO = {1: ((.020, .150, .280), (.170, .640, 1.00)), -1: ((.120, .045, .010), (.640, .300, .060))}
def tallado(m, sg, nombre):
    global LUCES
    q = O.OJOS[nombre]; l = 'D' if sg > 0 else 'I'; p, _ = en_cara(m, sg*q['az'], q['el']); n = uni(V(sg*.34, .03, 1)); R = q['R']; c = p + n*(q['sale'] - R); s = uni(np.cross(Y, n)); u = np.cross(n, s); EJE_OJO[l] = (c, n, s, u, R); g = OP.talla(nombre, sg, c, n, s, u, R); mi = GESTO.get('mirada', (0, 0)); gira = eje_giro(u, math.radians(mi[0]*.6)) @ eje_giro(s, -math.radians(mi[1]*.6)); lin = lambda x: np.where(np.asarray(x, float) <= .04045, np.asarray(x, float)/12.92, ((np.asarray(x, float) + .055)/1.055)**2.4); PA = {tuple(np.round(OP.PELO[i], 5)): v for i, v in enumerate((N1, N2, N3, N4, B1))}
    for h, pieza in (('Cabeza', 'Ojo'), ('Pupila', 'Pupila'), ('Parpado', 'Parpado')):
        m.pieza(pieza + l, c, 'Cabeza')
        for P, no, col, mat in g.m.piezas[h]['caras']:
            if h == 'Pupila': P = c + (P - c) @ gira.T
            if mat in OT.IRIS or mat == 'Fijo':
                if mat == 'Fijo': k, e = f'Fijo{round(col[0]*99)}', lin(col)
                else: t, som, _ = OT.IRIS[mat]; som = min(1.12, som*float(np.mean(col))); k = f'Ir{l}{round(t*20)}_{round(som*16)}'; e = lin(np.clip(OT.interpola(CELESTE if sg > 0 else MIEL, t)*som, 0, 1))
                if k not in m.mats: m.material(k, tuple(e*.17), emis=tuple(e), fuerza=1.05, rug=.4)
                LUCES = LUCES if k in LUCES else (*LUCES, k); m.cara(P, no, (1, 1, 1), k)
            else:
                if mat != 'Brillo' and h == 'Parpado' and float(np.max(col)) > .06: lu = float(np.mean(col)); col = mz(N5, N1, min(1, max(0, lu/.55)))      # el párpado, gris en vez de dorado
                elif mat != 'Brillo' and h == 'Cabeza' and float(np.max(col)) > .16: lu = float(np.mean(col)); col = mz(B3, B0, min(1, max(0, lu/.6)))
                m.cara(P, no, col if mat != 'Brillo' else B0, mat)
def ojo(m, sg, nombre):
    if 'tallado' in O.OJOS[nombre]: tallado(m, sg, nombre)
    else:
        l = 'D' if sg > 0 else 'I'; q = O.OJOS[nombre]; antes = q['fondo']; q['fondo'] = REFLEJO[sg]; m.mats.pop('IrisMedio', None); m.mats.pop('IrisLuz', None); O.ojo(m, sg, nombre); q['fondo'] = antes
        for n_ in ('IrisMedio', 'IrisLuz'):                                                                              # cada ojo con su color
            m.mats[n_ + l] = m.mats[n_]; global LUCES; LUCES = LUCES if n_ + l in LUCES else (*LUCES, n_ + l)
            for f in m.piezas['Pupila' + l]['caras']: f[3] = n_ + l if f[3] == n_ else f[3]
    delineado(m, sg, nombre)
def delineado(m, sg, nombre):
    """La raya negra del husky: sale de la punta de afuera del ojo y se pierde hacia la oreja."""
    q = O.OJOS[nombre]; l = 'D' if sg > 0 else 'I'; c, n, s, u, R = EJE_OJO[l]; e = q['hw']*R/57.3; m.en('Cabeza'); a0 = q['az'] + math.degrees(e/.33)*.72; P = [en_cara(m, sg*(a0 + da), q['el'] + de) for da, de in ((-1.5, 1.0), (3.5, 3.4), (8, 6.4), (12, 10))]; m.trazo([(p[0] + p[1]*.004, p[1]) for p in P if p is not None], .0125, .0050, U1, 'Pelo', lambda w: 1.0 - .95*w)
def ceja(m, sg, el):
    """Dos manchitas grises sobre lo blanco: suben, bajan y se fruncen. Con ellas exagera todo."""
    l = 'D' if sg > 0 else 'I'; p, nn = en_cara(m, sg*20.5, el + 1.0, ('Cabeza', 'Parpado' + l)); p = p + nn*.004; m.pieza('Ceja' + l, p - nn*.15, 'Cabeza'); a = uni(X*sg - nn*np.dot(X*sg, nn)); b = np.cross(nn, a)*sg; b = b if b[1] > 0 else -b; az = random.Random(15 + sg); pe = GESTO.get('pena', -.85)
    for i in range(5):
        t = (i - 1.9)/2.4; w = t*.060/.27; ni = uni(nn*math.cos(w) + a*math.sin(w)); ai = uni(a*math.cos(w) - nn*math.sin(w)); q = p + (ni - nn)*.27 + b*(-.004 - .020*t*t - .034*pe*t) + ni*.004
        m.mechon(q, uni(ai*(.86 + .10*t) + b*((.60 - .52*t)*(1 - pe) - .22*pe) + ni*(.05 - .16*max(0, t))), .080*az.uniform(.92, 1.08)*(1 - .16*abs(t)), .021, .014, N6, N4, arriba=ni, dobla=-ni*.40, quilla=.4, perfil=CORTO)

# ------------------------------------------------------------------------------ orejas y pelo de la cabeza
def oreja(m, sg):
    """Parada, en triángulo y gruesa de pelo. La izquierda se le dobla en la punta cuando se está aguantando un secreto."""
    l = 'D' if sg > 0 else 'I'; m.pieza('Oreja' + l, h_(sg*.176, .176, -.030), 'Cabeza'); az = random.Random(233 + sg); do = GESTO.get('oreja', 0.0)*(sg > 0); at = GESTO.get('orejas', 0.0)          # orejas: 1 = echadas hacia atrás
    A = V(sg*.170, .148, -.034); sube = uni(V(sg*(.17 + .34*at), 1, -.05 - .75*at)); L_ = .392; mira = uni(V(sg*(.30 + .5*at), .05 + .6*at, 1))
    def ejes(t):
        d = sube; c = A + sube*L_*t; N = mira
        if do and t > .56: a_ = do*min(1, (t - .56)/.18)*2.15; b_ = A + sube*L_*.56; ej = uni(np.cross(sube, mira)); d = eje_giro(ej, a_) @ sube; N = eje_giro(ej, a_) @ mira; c = b_ + mz(sube, d, .62)*L_*(t - .56)
        N = uni(N - d*np.dot(N, d)); return h_(*c), d, np.cross(d, N), N
    an = lambda t: float(np.interp(t, (0, .12, .30, .50, .70, .86, .95, 1), (.132, .138, .128, .104, .072, .041, .021, .004)))
    ts = (0, .08, .18, .30, .42, .54, .64, .74, .84, .92, 1.0); K = 13; xs = np.linspace(-1, 1, K); se = []
    for t in ts: c, d, W, N = ejes(t); w = an(t); se.append(np.array([c + W*w*x - N*w*(.52*(1 - x*x)) + N*w*.20*max(0, abs(x) - .82)/.18 for x in xs] + [c + W*w*x - N*(w*.86*(1 - x*x)**.8 + .020*(1 - t)) for x in xs[::-1][1:-1]]))
    def col(u, k, c, n):
        if k < 12: x = abs(xs[k] + xs[k + 1])/2; return mz(N6, N5, .5) if x > .84 or u > .90 else mz(ROSA2, ROSA, min(1, .35 + .5*u + .3*n[1])) if x < .56 else mz(B3, B1, .5 + .4*n[1])
        return mz(N6, N4, min(1, max(0, .40 + .45*n[1] - .20*u)))
    m.loft(se, col, jit=.04)
    for x, t0, L, w in ((-.62, .10, .190, .032), (.62, .10, .190, .032), (-.36, .02, .230, .038), (.36, .02, .230, .038), (0, -.02, .215, .042), (-.70, .30, .150, .026), (.70, .30, .150, .026), (-.55, .46, .110, .020), (.55, .46, .110, .020)):      # los pelos blancos de adentro
        c, d, W, N = ejes(max(0, t0)); onda(m, c + W*an(t0)*x*.92 - N*an(t0)*.40*(1 - x*x) + N*.004, uni(d*.95 + W*x*-.25 + N*.30), uni(d*1.0 - W*x*.55 + N*.12), N, L*az.uniform(.92, 1.08), w, .010, B3, B0, riz=.03, perfil=PUA, jit_p=.03)
    for j, (t0, n_, L) in enumerate(((.00, 6, .118), (.22, 5, .112), (.46, 4, .096))):                    # por atrás, pelo corto hacia arriba
        for i in range(n_): x = ((i + .5)/n_*2 - 1)*.80; c, d, W, N = ejes(t0); q = c + W*an(t0)*x - N*(an(t0)*.86*(1 - x*x)**.8 + .010); onda(m, q + N*.006, uni(d - N*.02 - W*x*.30), uni(d + N*.34 - W*x*.40), -N, L*az.uniform(.94, 1.06), .034, .008, N6, mz(N6, N5, .7) if (i + j) % 2 else N5, riz=.02, perfil=PUA, jit_p=.05)
    for x in (-1, 1):                                                                                                    # el canto
        for t0 in (.00, .22, .44): c, d, W, N = ejes(t0); onda(m, c + W*an(t0)*x*.93 - N*.016, uni(d - W*x*.26), uni(d - W*x*.44), N, .110*(1 - .3*t0), .016, .009, N6, N5, riz=.02, perfil=PUA, jit_p=.04)

def pelusa(m):
    """El pelo corto de la cara, peinado de la nariz hacia atrás, y las patillas tiesas que le abren la cara en punta."""
    m.en('Cabeza'); az = random.Random(252); foco = h_(0, -.050, .420); Q = []; tapa = GESTO.get('_tapa')                      # tapa: con capucha, solo el pelo que asoma
    def mata(q, L, w, g, a, b, abre=.12):
        p, n = q; d = p - foco; d = uni(d - n*np.dot(d, n)); r = m.pegar(['Cabeza'], [p + d*L*.72 + n*.30], [-n])[0]; d = uni(r[0] + n*.008 - p) if r is not None and np.linalg.norm(r[0] - p) < L*1.3 else d; la = np.cross(n, d)
        m.mechon(p - n*min(.012, g*.42) - d*.018, uni(d + n*abre + la*az.uniform(-.08, .08)), L*az.uniform(.90, 1.10), w, g, a, b, arriba=n, dobla=-n*.14, quilla=.4, perfil=CORTO, jit_p=.04)
    for j, e in enumerate((52, 41, 30, 18, 6, -6, -18, -30, -42, -54)):
        for i in range(4): Q.append((j, i, 56 + 12*i + (6 if j % 2 else 0) - (12 if e < -20 else 0) - (8 if e > 45 else 0), e, .112 + .016*i, .034 + .003*i))
    pats = []                                                                                                            # dónde nacen, medido antes de poner el pelo corto
    for sg in (1, -1):
        for j, (e, L) in enumerate(((16, .140), (4, .155), (-8, .170), (-20, .182), (-32, .186), (-44, .180), (-55, .160))):
            for i, a in enumerate((104, 92, 80, 68, 56)):
                if a < 74 and e > -26 or a < 62 and e > -40 or tapa and a > 84: continue
                q = en_cara(m, sg*(a + (3 if j % 2 else -3)), e)
                if q is not None: pats.append((sg, j, i, L, e, q))
    for sg in (1, -1):
        for (j, i, a, e, L, w), q in [(z, en_cara(m, sg*z[2], z[3])) for z in Q]:
            if q is None or tapa and a > 78: continue
            f = gris(q[0] - HC); k = (i + j) % 2; f = 0 if f < .35 else 1 if f > .65 else .5; mata(q, L, w, .016, mz(B3 if k else B2, N5 if k else N4, f), mz(B1 if k else B0, N3 if k else N2, f))
    for sg, j, i, L, e, q in pats:                                                                                       # las patillas: pelo tieso que le enmarca la cara, blanco adelante y gris atrás
        p, n = q; f = (1, .85, .0, 0, 0)[i] if e > -30 else (1, .3, 0, 0, 0)[i]; onda(m, p - n*.020, uni(n*.60 + V(sg*.10, -.50, -.30)), uni(V(sg*(.60 - .10*(j > 4)), -.80, -.26) + n*.20), n, L*az.uniform(.94, 1.06), .042, .021, mz(B3 if (i + j) % 2 else B2, N6, f), mz(B0, N3, f), riz=.03, fase=i*1.3 + j, perfil=PUA, jit_p=.03)

def antifaz(m):
    """El borde del manto sobre la frente: mechones cortos y oscuros que dibujan el corazón blanco de la cara, con el pico que baja entre los ojos."""
    m.en('Cabeza'); az = random.Random(219); cl = [(i/(len(CORAZON) - 1), np.array(q)) for i, q in enumerate(CORAZON)]; Q = []
    for sg in (1, -1):
        for j, (alza, L, w) in enumerate(((.016, .074, .021), (.050, .084, .024))):
            for i, u in enumerate(np.linspace(.03, .66, 15 - j)):
                x, y = curva(cl, u); d2 = curva(cl, min(1, u + .04)) - curva(cl, max(0, u - .04)); no = uni(V(d2[1], -d2[0], 0)); no = no if no[1] < 0 else -no; Q.append((sg, i, j, x, y, no, alza, L, w))
    pe = m.pegar(['Cabeza'], [h_(sg*x - sg*no[0]*alza, y - no[1]*alza, .9) for sg, i, j, x, y, no, alza, L, w in Q], [-Z]*len(Q))
    for (sg, i, j, x, y, no, alza, L, w), q in zip(Q, pe):
        if q is None: continue
        p, n = q; d = uni(V(sg*(no[0]*.55 + .10*(i > 3)), -.75 + .25*no[1], 0)); d = uni(d - n*np.dot(d, n)); m.mechon(p + n*.004 - d*.014, uni(d + n*.14 + np.cross(n, d)*az.uniform(-.12, .12)), L*az.uniform(.86, 1.14), w, .012, N6, N5 if (i + j) % 2 else N4, arriba=n, dobla=-n*.16, quilla=.4, perfil=CORTO, jit_p=.04)
    for i, (y, z_) in enumerate(((.060, .9), (.020, .9), (-.012, .9))):                                                    # y el pico, que se pierde en el puente del hocico
        q = m.pegar(['Cabeza'], [h_(0, y + .03, z_)], [-Z])[0]
        if q is not None: p, n = q; d = uni(-Y - n*np.dot(-Y, n)); m.mechon(p + n*.004, uni(d + n*.10), .094 - .010*i, .026 - .004*i, .012, N6, N4, arriba=n, dobla=-n*.10, quilla=.4, perfil=CORTO)
def copete(m, arriba=True):
    """Corto y tieso, peinado hacia atrás; entre las orejas se le para una cresta chica. arriba=False: solo la nuca, para cuando lleva algo puesto."""
    m.pieza('Copete', h_(0, .250, .050), 'Cabeza'); az = random.Random(208); F = []; TE = V(0, .02, -.02)
    for j, (el, n, wd, L, w) in enumerate(((44, 3, 11, .078, .026), (55, 4, 20, .094, .030), (66, 5, 30, .112, .034), (78, 6, 42, .125, .038), (90, 7, 58, .138, .042), (103, 7, 74, .150, .046), (116, 8, 82, .162, .050), (129, 8, 84, .172, .052), (142, 8, 84, .182, .054), (155, 8, 80, .190, .056), (168, 7, 74, .196, .058), (181, 7, 66, .198, .058), (193, 6, 58, .194, .058))):
        for i in range(n): F.append((j, i, ((i + .5)/n*2 - 1)*wd + (2.5 if j % 2 else -2.5), el, L, w))
    def rayo(a, el): e = math.radians(el); r = V(math.sin(math.radians(a)), math.cos(math.radians(a))*math.sin(e), math.cos(math.radians(a))*math.cos(e)); return HC + TE + r*1.3, -r
    R_ = [rayo(a, el) for _, _, a, el, _, _ in F]; pega = m.pegar(['Cabeza'], [q[0] for q in R_], [q[1] for q in R_])
    for (j, i, a, el, L, w), q in zip(F, pega):
        if q is None or (not arriba and el < 134): continue
        p, n = q; e = math.radians(el); d = V(.25*math.sin(math.radians(a)), math.cos(e), -math.sin(e)); d = uni(d - n*np.dot(d, n)); k = (i*2 + j) % 3; ce = gau(a, 0, 13)*(1 if 74 < el < 125 else 0)
        onda(m, p - n*.014, uni(d + n*(.18 + .02*j + .55*ce)), uni(d*(1 if el < 120 else .4) - Y*(.03 + .10*j)*(1 - ce) + n*(.04 + .010*j + .35*ce)), n, L*az.uniform(.94, 1.06)*(1 + .25*ce), w, .016 + .0010*j, (N5, N6, N5)[k], (N3, N3, N2)[k], riz=.03, fase=j*1.6 + i*.3, perfil=PUA, jit_p=.05)

def gorguera(m, E, viento=V(0, 0, 0), vestido=False, corta=1.0):
    """El cuello de invierno: denso y parado, blanco adelante y gris por la nuca."""
    m.pieza('Gorguera', (0, 0, 0)); az = random.Random(229); vi = np.asarray(viento, float)
    for j, (pz, y, z, a, f, b, N, L0, ab) in enumerate((('Pecho', 1.670, .014, .350, .262, .262, 20, .300, .34), ('Pecho', 1.760, .010, .306, .228, .244, 19, .310, .46), ('Cuello', 1.845, .022, .256, .204, .222, 18, .300, .60), ('Cuello', 1.930, .050, .226, .192, .206, 17, .280, .76), ('Cuello', 2.010, .078, .212, .184, .198, 15, .245, .92))):
        if vestido and j < 2: continue
        for i in range(N):
            g = 360*(i + (.5 if j % 2 else 0))/N + az.uniform(-3, 3); d = polar(g); c = math.cos(math.radians(g)); G_ = frente(g); q = E.mundo(pz, V(d[0]*a, y, z + d[2]*(f if c > 0 else b))); D = E.giro(pz, d); fr = max(0, c)**1.4; L = L0*(1 + .28*fr)*corta
            u, v = BLANCO[(i + j) % 3] if G_ < 82 else PASO[(i + j) % 3] if G_ < 100 else COSTADO[(i + j) % 3] if G_ < 140 else LOMO[(i*2 + j) % 3]
            onda(m, q - D*.026, uni(D*(.62 + ab) - Y*.30), uni(-Y*.90 + D*(.24 + .24*ab) + vi*(.4 + .4*az.random())), uni(D + Y*.45), L*az.uniform(.92, 1.08), .076, .034, u, v, riz=.03, fase=j*1.7 + i*.35, perfil=PUA, jit_p=.04)

# ------------------------------------------------------------------------------ el pelaje, sin nada puesto: manto gris por el lomo y el resto nieve
def manto(a, wa): return 0 if a < wa else 1 if a < wa + 9 else 2 if a < 130 else 3
CAPAS = (BLANCO, PASO, COSTADO, LOMO)
def pelaje_torso(m):
    az = random.Random(252); pz = lambda y: 'Pecho' if y > 1.47 else 'Torso'
    for j, (y, n, L, w) in enumerate(((1.795, 14, .250, .086), (1.710, 16, .255, .088), (1.620, 17, .250, .088), (1.528, 17, .240, .086), (1.438, 16, .222, .080), (1.350, 15, .200, .072), (1.265, 14, .184, .068), (1.190, 14, .170, .066))):
        for i in range(n):
            g = 360*(i + (.5 if j % 2 else 0))/n + 180 + az.uniform(-2, 2); a = frente(g); wa = ancho(y); c = CAPAS[manto(a, wa)]; p, nn = en_torso(g, y); c0, c1 = c[(i + j*2) % 3]
            m.en(pz(y)); onda(m, p - nn*.022, uni(-Y*.66 + nn*.62), uni(-Y + nn*(.16 + .05*(a < 40))), nn, L*(1.14 if a < 40 and y > 1.46 else 1)*az.uniform(.94, 1.06), w, .034, c0, c1, riz=.03, fase=j*1.9 + i, perfil=PUA, jit_p=.05)
def pelaje_cadera(m):
    az = random.Random(271); m.en('Cadera')
    for j, (y, n, L) in enumerate(((1.168, 13, .190), (1.090, 14, .196), (1.005, 14, .172), (0.940, 12, .140))):
        for i in range(n):
            g = 360*(i + (.5 if j % 2 else 0))/n + az.uniform(-3, 3); a = frente(g); p, nn = en_cad(g, y); de = min(1, max(0, (56 - a)/24)); c0, c1 = CAPAS[manto(a, 44)][(i*2 + j) % 3]
            onda(m, p - nn*.020, uni(-Y*.70 + nn*(.58 - .24*de)), uni(-Y + nn*(.18 - .12*de)), nn, L*(1 - .22*de)*az.uniform(.94, 1.06), .074, .030 - .006*de, c0, c1, riz=.03, fase=j*1.7 + i*.4, perfil=PUA, jit_p=.05)
def hombro_peludo(m, sg):
    l = 'D' if sg > 0 else 'I'; az = random.Random(290 + sg); H = HOMBRO*V(sg, 1, 1); ex = uni(V(sg, .30, 0)); ey = uni(np.cross(Z, ex)*sg); c = H + V(-sg*.004, -.004, 0); perf = [(-.170, .136), (-.090, .160), (-.010, .172), (.060, .156), (.112, .118), (.142, .072), (.154, .022)]
    R = lambda h: float(np.interp(h, [a for a, _ in perf], [b for _, b in perf])); f = superficie(lambda t, h: c + (ex*math.cos(math.radians(t)) + Z*math.sin(math.radians(t))*1.04)*R(h) + ey*h, lambda t, h: c + ey*h); m.pieza('Hombrera' + l, H, 'Hombro' + l)
    m.loft([np.array([c + (ex*math.cos(2*math.pi*(i + .5)/14) + Z*math.sin(2*math.pi*(i + .5)/14)*1.04)*r + ey*h for i in range(14)]) for h, r in perf], N4, jit=.05)
    for j, (h, n, L, w) in enumerate(((.122, 7, .170, .062), (.064, 9, .195, .068), (-.012, 10, .205, .070), (-.095, 10, .196, .066))):
        for i in range(n):
            t = 360*(i + (.5 if j % 2 else 0))/n + az.uniform(-5, 5)
            if math.cos(math.radians(t)) < -.45: continue
            p, nn = f(t, h); dn = uni(f(t, h - .02)[0] - p); a, b = (PASO if math.sin(math.radians(t)) > .72 else COSTADO)[(i*2 + j) % 3]; onda(m, p - nn*.020, nn*.60 + dn*.72, -Y*.9 + dn*.5 + nn*.16, nn, L*az.uniform(.93, 1.07), w, .031, a, b, riz=.03, fase=j*1.7 + i*.5, perfil=PUA, jit_p=.05)
def trapecio(m, sg):
    """El pelo que baja del cuello al hombro: tapa la unión y le hace la espalda de perro de tiro."""
    l = 'D' if sg > 0 else 'I'; az = random.Random(297 + sg); m.en('Hombro' + l)
    for j, x in enumerate((.200, .290, .385, .480)):
        for i, t in enumerate(np.linspace(-78, 78, 7)):
            t = math.radians(t + (11 if j % 2 else 0) - 5); c = V(sg*x, 1.728 - .10*max(0, x - .38), .000); n = V(0, math.cos(t), math.sin(t)); p = c + V(0, n[1]*.138, n[2]*.172); a, b = (PASO if n[2] > .82 else COSTADO if n[2] > .2 else LOMO)[(i*2 + j) % 3]
            onda(m, p - n*.020, uni(n*.50 + X*sg*.80), uni(X*sg*.86 - Y*(.22 + .5*abs(n[2])) + n*.10), n, .190*az.uniform(.93, 1.07), .064, .028, a, b, riz=.02, fase=j + i*.7, perfil=PUA, jit_p=.05)
def pelaje_brazo(m, sg, desde=0.0, codo=True, ante=1.0, corto=False):
    """Gris por fuera hasta medio antebrazo; por dentro y en el guante, blanco. Detrás del codo, un fleco corto."""
    l = 'D' if sg > 0 else 'I'; az = random.Random(260 + sg); H, C, W = (q*V(sg, 1, 1) for q in (HOMBRO, CODO, MUNECA)); d, e = uni(C - H), uni(W - C); at = uni(V(sg, .15, -.10)); fb = alrededor(H, C, at, lambda g, t: RB(t)*.97); fa = alrededor(C, W, at, lambda g, t: RA(t)*.97)      # u = 0 mira hacia afuera
    cu = lambda t: (lambda u: LOMO if frente(u) < 52 - 26*t else COSTADO if frente(u) < 92 - 40*t else PASO if frente(u) < 104 - 40*t else BLANCO)
    m.en('Brazo' + l)
    for j, (t, n, L) in enumerate(((.10, 10, .185), (.30, 10, .182), (.50, 10, .174), (.70, 9, .162), (.90, 9, .146))):
        if desde <= t: G.vuelta(m, fb, d, t, n, L, .062, COSTADO, az, corre=.5*(j % 2), fase=j*1.6, tinte=cu(0), riz=.02, g=.024, abre=.50, cae=.13)
    if codo:
        for k, (g, t, L) in enumerate(((76, .84, .190), (100, .90, .215), (124, .84, .190), (92, 1.0, .215), (112, 1.0, .215))): o, n = fb(-g*sg if False else (g if sg > 0 else -g), t); onda(m, o - n*.014, uni(n*.75 + d*.5), uni(n*.30 - Y*.80 + d*.25), n, L*az.uniform(.94, 1.06), .044, .022, N4 if k % 2 else B3, N1 if k % 2 else B0, riz=.03, fase=k*1.3, perfil=PUA)
    S, N = marco(d, at)                                                                                                 # la punta del codo, para cuando lo dobla: una tapa de mechones que de brazo estirado queda escondida
    for j, (te, n, L, r) in enumerate(((82, 10, .165, .104), (56, 9, .150, .110), (30, 6, .130, .114), (4, 2, .100, .116))):
        for i in range(n):
            a = 2*math.pi*(i + .5*(j % 2))/n + az.uniform(-.06, .06); s = S*math.cos(a) + N*math.sin(a); te_ = math.radians(te); no = d*math.cos(te_) + s*math.sin(te_); tg = d*math.sin(te_) - s*math.cos(te_)
            if no[2] > .62: continue
            c_a, c_b = (LOMO if no @ V(sg, 0, 0) > .35 else COSTADO if no @ V(sg, 0, 0) > -.15 else PASO)[(i*2 + j) % 3]; onda(m, C + no*r - tg*L*.35, uni(tg + no*.22), uni(tg - no*.25), no, L*az.uniform(.94, 1.06), .060, .024, c_a, c_b, riz=.02, fase=i*.7 + j, perfil=PUA)
    m.en('Antebrazo' + l)
    for j, (t, n, L) in enumerate(((-.06, 10, .162), (.12, 10, .160), (.30, 10, .152), (.48, 9, .142), (.66, 9, .132), (.82, 9, .118))):
        if t > ante: continue
        G.vuelta(m, fa, e, t, n, L, .054, BLANCO, az, corre=.5*(j % 2), fase=j*1.6, abre=.46, cae=.12, g=.021, riz=.02, tinte=cu(t*1.9) if t < .62 else None)
def pelaje_pierna(m, sg, arriba=True, abajo=True):
    """Muslo gris por fuera, con el pantalón blanco por atrás; de la rodilla para abajo, calcetas blancas."""
    l = 'D' if sg > 0 else 'I'; az = random.Random(275 + sg); H, R, K = (q*V(sg, 1, 1) for q in (INGLE, RODILLA, TOBILLO)); d, e = uni(R - H), uni(K - R); at = uni(V(sg, 0, -.10)); fm = alrededor(H, R, at, lambda g, t: RM(t)*.98); fc = alrededor(R, K, at, lambda g, t: RC(t)*.98); inte = lambda u: math.cos(math.radians(u)) < -.72
    cu = lambda t: (lambda u: LOMO if frente(u) < 48 - 36*t else COSTADO if frente(u) < 84 - 58*t else PASO if frente(u) < 96 - 62*t else BLANCO)
    if arriba:
        m.en('Muslo' + l)
        for j, (t, n, L) in enumerate(((.04, 12, .205), (.22, 12, .206), (.40, 12, .200), (.58, 11, .186), (.76, 11, .168), (.92, 10, .146))): G.vuelta(m, fm, d, t, n, L*1.10, .066, COSTADO, az, corre=.5*(j % 2), fase=j*1.6, sin=inte if t < .3 else None, g=.026, riz=.02, abre=.56 if j else .26, cae=.18, tinte=cu(t*.62))
        at2 = uni(V(sg*.12, 0, -1)); f2 = alrededor(H, R, at2, lambda g, t: RM(t)*.98)
        for k, (g, t, L) in enumerate(((-34, .16, .23), (0, .20, .26), (34, .16, .23), (-18, .36, .26), (20, .38, .26), (0, .54, .25), (-30, .54, .22), (30, .54, .22), (-14, .72, .21), (14, .72, .21), (0, .86, .20))): o, n = f2(g, t); onda(m, o - n*.018, uni(n*.85 + d*.35), uni(n*.32 - Y*.95), n, L*az.uniform(.94, 1.06), .060, .028, B3 if k % 2 else B2, B0, riz=.03, fase=k*1.3, perfil=PUA)
    if abajo:
        m.en('Canilla' + l)
        for j, (t, n, L) in enumerate(((.02, 11, .166), (.18, 11, .164), (.34, 10, .156), (.50, 10, .146), (.66, 9, .134), (.82, 9, .120), (.94, 9, .104))): G.vuelta(m, fc, e, t, n, L, .058, BLANCO, az, corre=.5*(j % 2), fase=j*1.6, abre=.46, cae=.14, g=.018, riz=.02, tinte=cu(.62 + t) if t < .3 else None)

DEDOS = ((-.080, .078, .0410, -.20), (-.029, .108, .0440, -.06), (.029, .108, .0440, .06), (.080, .078, .0410, .20))
def pata(m, sg, l, K):
    """Pata de nieve: ovalada, compacta y con mechones entre los dedos, para no resbalar ni hacer ruido."""
    m.pieza('Pie' + l, K, 'Canilla' + l); x = K[0]; bo = lambda z, y, a, b, q_: ovalo(V(x + sg*.004, y, z), X, Y, a, b, q_, n=14, p=2.4, fase=.5); az = random.Random(66 + sg)
    m.loft([ovalo(V(x, y, z), X, Z, a, b, n=12, p=2.2, fase=.5) for y, z, a, b in ((.215, -.036, .074, .080), (.160, -.030, .080, .090), (.098, -.012, .088, .104))], lambda u, k, c, n: B1, jit=.03); m.loft([bo(-.128, .066, .052, .042, .054), bo(-.100, .074, .080, .060, .062), bo(-.022, .082, .098, .075, .070), bo(.058, .076, .110, .066, .064), bo(.122, .064, .112, .050, .050)], lambda u, k, c, n: mz(B3, B2, .5) if n[1] < -.75 else mz(B1, B0, .5 + .4*n[1]), jit=.03)
    g = V(x + sg*.006, .044, .112); m.pieza('Garra' + l, V(g[0], .048, .118), 'Pie' + l)
    for dx, L, r, ab in DEDOS:
        dr = uni(V(ab, 0, 1)); la = uni(np.cross(Y, dr)); b = V(g[0] + dx, .050, .110); q = lambda t, y, w, k: ovalo(b + dr*t*L + Y*y, la, Y, r*w, r*k, r*k*.95, n=11, p=2.2, fase=.5)
        m.loft([q(-.10, .007, .92, .95), q(.20, .016, 1.0, 1.16), q(.55, .010, 1.02, 1.06), q(.82, .000, .92, .90), q(1.0, -.010, .62, .60)], lambda u, k, cc, n: (PAD if .46 < u < .92 else B2) if n[1] < -.6 else mz(B1, B0, .5 + .5*max(0, n[1])), jit=.03)
        m.mechon(b + dr*L*.90 + Y*.004, uni(dr - Y*.20), .050, r*.30, r*.40, U2, U0, arriba=Y, dobla=-Y*.34, quilla=1.0, mat='Piel', perfil=((0, .85), (.25, 1), (.65, .72), (1, .12)), jit_p=.02)
        for a_ in (-.45, .45): m.mechon(b + dr*L*.14 + la*a_*r + Y*.040, uni(dr + Y*.18 + la*a_*.4), .060, .017, .009, B2, B0, arriba=Y, dobla=-Y*.45, quilla=.4)
    for x_ in (-.056, 0, .056): [m.mechon(V(g[0] + x_ + az.uniform(-.006, .006), .052, .176 + (.016 if not x_ else 0)), uni(Z + Y*(.30 - .22*j) + X*az.uniform(-.2, .2)), .062, .013, .008, B3, B0, arriba=Y, dobla=-Y*.5, quilla=.5) for j in range(3)]      # los mechones entre dedo y dedo
def pelaje_pata(m, sg):
    l = 'D' if sg > 0 else 'I'; x = TOBILLO[0]*sg; az = random.Random(285 + sg); m.en('Pie' + l)
    for j, z in enumerate((-.076, -.020, .036, .086)):
        for i in range(7): t = math.radians((i - 3)*30 + (9 if j % 2 else 0)); d = V(math.sin(t), math.cos(t), 0); m.mechon(V(x, .076, z) + V(d[0]*.104, d[1]*.066, 0), uni(d*.30 + Z - Y*.06), .108 - .018*(j == 3), .038, .015, B2 if (i + j) % 2 else B1, B0, arriba=d, dobla=-d*.26, quilla=.4, perfil=CORTO)
    for i in range(9): t = math.radians(95 + 170*(i + .5)/9); d = V(math.sin(t), 0, math.cos(t)); onda(m, V(x, .176, -.034) + d*.076, uni(d*.6 - Y*.65), uni(d*.24 - Y), d, .116*az.uniform(.9, 1.1), .034, .016, B2 if i % 2 else B3, B0, riz=.02, fase=i, perfil=PUA)
    bola(m, V(x + sg*.003, .016, .046), (.066, .015, .048), PAD, 'Piel', n=11, jit=.04)

def cola(m, pts, viento=V(0, 0, 0), cae=1.0, k=1.30):
    """La hoz: sube, da la vuelta y cae a un lado, gorda y pareja como una escobilla. Con ella borra las huellas. Gris por el lomo, blanca por debajo y en la punta."""
    m.pieza('Cola', (0, 0, 0)); az = random.Random(231); P = [np.asarray(q, float) for q in pts]; L = [0]
    for a, b in zip(P[:-1], P[1:]): L.append(L[-1] + np.linalg.norm(b - a))
    cl = [(l/L[-1], q) for l, q in zip(L, P)]; K = 20; X_ = [curva(cl, i/K) for i in range(K + 1)]; rr = lambda u: k*float(np.interp(u, (0, .10, .35, .65, .88, 1), (.070, .076, .074, .064, .046, .024))); vi = np.asarray(viento, float); M = []; cen = (P[0] + P[-1])/2*.55 + np.mean(P, 0)*.45
    for i, x in enumerate(X_): d = uni(X_[min(K, i + 1)] - X_[max(0, i - 1)]); f = x - cen; f = f - d*np.dot(f, d); f = uni(f) if np.linalg.norm(f) > .03 else (M[-1][2] if M else uni(Y - d*d[1])); M.append((x, d, f, np.cross(d, f)))      # f: hacia afuera de la curva, que es por donde va lo blanco
    m.loft([ovalo(x, S, o, rr(i/K), rr(i/K), n=11, p=2.1, fase=.5) for i, (x, d, o, S) in enumerate(M)], N4, jit=.05)
    for i in range(K + 1):
        x, d, o, S = M[i]; u = i/K; r = rr(u); n = 13; la = k*float(np.interp(u, (0, .12, .30, .60, .85, 1), (.110, .150, .205, .225, .215, .180)))
        for q in range(n):
            t = 360*(q + (.5 if i % 2 else 0))/n + az.uniform(-6, 6); co, se_ = math.cos(math.radians(t)), math.sin(math.radians(t)); e = o*co + S*se_; bl = co > .15 or u > .80 + .10*co; a, b = (BLANCO[(q + i) % 3] if bl else (PASO if co > -.20 else LOMO if co < -.62 else COSTADO)[(q*2 + i) % 3])
            onda(m, x + e*r*.62 - d*.012, uni(e*.90 + d*.62), uni(e*(.32 - .08*u) + d*.95 - Y*.10*cae + vi*.4), e, la*(1.06 + .16*max(0, co))*az.uniform(.92, 1.08), .066, .030, a, b, riz=.03, fase=i*1.1 + q, perfil=PUA, jit_p=.04)
    x, d, o, S = M[-1]
    for j in range(9): a = 2*math.pi*j/8; e = (S*math.cos(a) + o*math.sin(a))*(1 if j < 8 else 0); onda(m, x + e*.014 - d*.03, uni(d + e*.55), uni(d + e*.16 + vi*.3), e + o*.01, .200*k*az.uniform(.92, 1.08), .038, .020, B2 if j % 2 else B3, B0, riz=.03, fase=j, perfil=PUA)

for _k in 'cabeza ceja oreja pelusa copete gorguera pelaje_torso pelaje_cadera hombro_peludo pelaje_brazo pelaje_pierna pelaje_pata cola CRANEO pata'.split(): setattr(G, _k, globals()[_k])
def cuerpo(m):
    m.pieza(NOMBRE, (0, 0, 0)); pi = lambda u, k, c, n: B2 if frente(math.degrees(math.atan2(c[0], c[2] - .008))) < ancho(c[1]) - 4 else N4
    m.pieza('Cadera', (0, 1.082, -.012), NOMBRE); anillos(CADERA, m, pi, jit=.04); m.pieza('Torso', (0, 1.202, -.004), 'Cadera'); anillos([q for q in TRONCO if q[0] < 1.51], m, pi, jit=.04); m.pieza('Pecho', (0, 1.470, .014), 'Torso'); anillos([q for q in TRONCO if q[0] > 1.46], m, pi, jit=.04)
def brazo(m, sg):
    l = 'D' if sg > 0 else 'I'; H, C, W = (q*V(sg, 1, 1) for q in (HOMBRO, CODO, MUNECA)); d, e = uni(C - H), uni(W - C); fuera = lambda n: float(n[0]*sg)
    m.pieza('Hombro' + l, (sg*.185, 1.740, .000), 'Torso'); m.loft([ovalo(V(sg*x, y, z), Y, Z, a, b, n=12, fase=.5) for x, y, z, a, b in ((.170, 1.722, .004, .128, .170), (.310, 1.724, .002, .146, .182), (.474, 1.710, -.008, .150, .168), (.576, 1.664, -.018, .106, .122))], lambda u, k, c, n: mz(N4, N3, .5 + .4*n[1]), jit=.04)
    m.pieza('Brazo' + l, H, 'Hombro' + l); m.hueso(H - d*.02, C + d*.012, [(t, RB(t), RB(t)*1.03, RB(t)) for t in (0, .12, .40, .70, .92, 1)], lambda u, k, c, n: mz(N4, N3, .5 + .5*n[1]) if fuera(n) > -.2 else B2, n=13, jit=.04)
    m.pieza('Antebrazo' + l, C, 'Brazo' + l); m.hueso(C - e*.02, W + e*.010, [(t, RA(t), RA(t)*1.03, RA(t)) for t in (0, .10, .34, .66, .90, 1)], lambda u, k, c, n: mz(N4, N3, .5 + .5*n[1]) if fuera(n) > -.1 + u*1.6 else B1, n=13, jit=.04); G.mano(m, sg, W, e)
def pierna(m, sg, calzada=False):
    l = 'D' if sg > 0 else 'I'; H, R, K = (q*V(sg, 1, 1) for q in (INGLE, RODILLA, TOBILLO)); d, e = uni(R - H), uni(K - R)
    m.pieza('Muslo' + l, H, 'Cadera'); m.hueso(H - d*.03, R + d*.015, [(t, RM(t), RM(t)*1.02, RM(t)) for t in (0, .10, .40, .72, .92, 1)], lambda u, k, c, n: mz(N4, N3, .5 + .5*n[1]) if n[0]*sg > .1 + .7*u else B2, n=14, jit=.04)
    m.pieza('Canilla' + l, R, 'Muslo' + l); m.hueso(R - e*.02, K + e*.01, [(t, RC(t), RC(t)*1.02, RC(t)) for t in (0, .10, .34, .66, .92, 1)], lambda u, k, c, n: mz(B2, B0, .5 + .4*n[1]), n=13, jit=.04)
    if calzada: m.pieza('Pie' + l, K, 'Canilla' + l)                                                                     # con botas no asoman los dedos
    else: pata(m, sg, l, K)

# ------------------------------------------------------------------------------ en su pose
from bipedo import posturas
from raton_ladron_huesos import pie, mano as man
BASE = dict(cadera=(0, -.022, 0), giro=(2, 0, 0), torso=(1, 0, 0), cabeza=(0, 0, 0), boca=0, parpadoD=.17, parpadoI=.17, cenoD=0, cenoI=0, respira=.4, pieD=pie(.000, 0, .020, 0, 12), pieI=pie(-.000, 0, -.020, 0, -14), manoD=man((.735, 1.010, .150), (-.3, .3, .9), (.14, -.98, .12), .34), manoI=man((-.735, 1.010, .150), (.3, .3, .9), (-.14, -.98, .12), .34))
con, mas, claves = posturas(BASE, {}); G.con, G.mas, G.claves, G.BASE = con, mas, claves, BASE

def armar(m, traje=None):
    """El cuerpo y lo que lleva puesto. Sin traje queda solo él, con todo su pelo."""
    for d in (EJES_MANO, EJE_OJO): d.clear()
    cuerpo(m); cabeza(m); e = GESTO.get('estilo', ESTILO); G.PARPADO = O.baja(O.OJOS[e])
    for f in (oreja, lambda m, s: ojo(m, s, e), lambda m, s: ceja(m, s, O.OJOS[e]['ceja'])):
        for s in (1, -1): f(m, s)
    if GESTO.get('ojos') == 'feliz': [O.cerrados(m, s, e) for s in (1, -1)]
    pelusa(m); antifaz(m); [brazo(m, s) for s in (1, -1)]; [pierna(m, s, traje in ('ninja', 'brujo')) for s in (1, -1)]
    if traje is None: copete(m); pelaje_torso(m); pelaje_cadera(m); [(trapecio(m, s), hombro_peludo(m, s), pelaje_brazo(m, s), pelaje_pierna(m, s), pelaje_pata(m, s)) for s in (1, -1)]
    else: import husky_siberiano_ropa as R; R.vestir(m, traje)
    agranda_patas(m)
def agranda_patas(m):
    """Las patas y las botas se dibujan en su medida de antes, a la altura del suelo, y aquí crecen."""
    for l, sg in (('D', 1), ('I', -1)):
        x0, z0 = TOBILLO[0]*sg, TOBILLO[2]; z1 = V1['TOBILLO'][2]; g = lambda P: np.stack([x0 + (P[..., 0] - x0)*KP, P[..., 1]*KP, z0 + (P[..., 2] - z1)*KP], -1)
        for n in ('Pie' + l, 'Garra' + l, 'Bota' + l):
            if n not in m.piezas: continue
            for f in m.piezas[n]['caras']: f[0] = g(np.asarray(f[0]))
            if n[0] == 'G': m.piezas[n]['pivote'] = g(np.asarray(m.piezas[n]['pivote']))

def solo():
    """Sin nada puesto: solo él."""
    return dict(nueva=True, p=con(giro=(1, 0, 0), torso=(0, 0, 0), cabeza=(-1, 0, 3)), viento=V(.04, 0, -.05))
POSES = dict(solo=solo)

LARGO = lambda M: np.linalg.norm(M['CODO'] - M['HOMBRO']) + np.linalg.norm(M['MUNECA'] - M['CODO'])
def crece(p):
    """Una postura del primer Husky, en el cuerpo de este: las manos a la misma parte del brazo, los pies más abiertos y la cadera en su altura."""
    q = {k: np.array(v, float).copy() for k, v in p.items()}; ka = LARGO(dict(HOMBRO=HOMBRO, CODO=CODO, MUNECA=MUNECA))/LARGO(V1); kl = INGLE[1]/V1['INGLE'][1]; q['cadera'] = q['cadera']*kl
    for l, sg in (('D', 1), ('I', -1)): M = V(sg, 1, 1); q['mano' + l][:3] = HOMBRO*M + (q['mano' + l][:3] - V1['HOMBRO']*M)*ka; q['pie' + l][:3] *= KP
    return q
MELENA = {None: 1.0, 'ninja': .60, 'brujo': .62, 'berserker': .9}                                                         # cuánta melena le deja ver la ropa
def construir(pose='solo', luz=90, sin=()):
    d = pose if isinstance(pose, dict) else (POSES.get(pose) or __import__('husky_siberiano_poses').POSES[pose])(); GESTO.clear(); GESTO.update(d.get('gesto', {})); m = Modelo(NOMBRE, 5); materiales(m); t = d.get('traje'); GESTO['_tapa'] = False
    if t is not None: import husky_siberiano_ropa as R; R.pal(d.get('rareza', 'superior'), t); R.materiales_ropa(m)
    armar(m, t); E = Pose(m, d['p'] if d.get('nueva') else crece(d['p'])); vi = d.get('viento', V(0, 0, 0)); MELENA[t] and gorguera(m, E, vi, t is not None, MELENA[t])
    if 'cola' not in sin: cola(m, [E.mundo('Cadera', q) for q in COLA] if d.get('cola') is None else d['cola'], vi, **d.get('op_cola', {}))
    if t is not None: import husky_siberiano_ropa as R; R.telas(m, E, t, d)
    for f in d.get('extra', ()): f(m, E)
    if luz: m.hornear_luz(sin_mats=LUCES + ('GemaE', 'Vela', 'Tinta'), dirs=luz, tinte=(.95, .97, 1.0))
    m.pose = E; return m

if __name__ == '__main__':
    import husky_siberiano as H
    sal = next(a for a in sys.argv[1:] if not a.startswith('--')); op = {a[2:].split('=')[0]: a.split('=')[1] if '=' in a else '1' for a in sys.argv[1:] if a.startswith('--')}
    m = H.construir(op.get('pose', 'solo'), int(op.get('luz', 90)), tuple(op.get('sin', '').split(','))); print(m.escribir(sal))
