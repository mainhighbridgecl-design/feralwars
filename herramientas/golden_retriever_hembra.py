"""Golden Retriever hembra, corazón de primavera: diseño en 3D de la compañera de golden_retriever.py. No necesita Godot ni nada fuera de numpy.

Quién es: él trae de vuelta lo que se pierde; ella lo entierra. Guarda sus huesos bajo tierra «para después» y nunca se acuerda dónde. De cada uno sale una flor. Por eso el
reino está lleno de flores, y por eso anda siempre con tierra en la nariz y en las patas. Es paciente, porfiada y no tiene apuro: sabe que todo sale si uno lo riega.

Es la de hoy: crema, con pestañas, rubor y vestido rosado, y el bastón de piedra verde con adornos rojos. Lo suyo, y no de él: talle angosto y caderas anchas, hocico corto y
cerrado con la puntita de la lengua afuera, orejas que se le levantan en las puntas, chasquilla, y la cola en alto como un plumero.

  python3 herramientas/golden_retriever_hembra.py salida.glb [--pose=quieta] [--luz=90]

Se arma ya en su pose. Mira hacia +Z; D es +X (su izquierda) e I es -X (su derecha, la del arma). La ropa está en golden_retriever_hembra_ropa.py.

De los archivos de él se usan solo las herramientas, en una copia privada (G): cómo se hace un mechón, cómo se pide una mano en el mango, cómo se dobla el cuerpo. Las medidas,
la cara, el pelaje y la cola son de ella, y a él no se le mueve un pelo.
"""
import importlib.util, math, os, random, sys
import numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI)

def copia(archivo, **en_lugar_de):
    """Una copia privada de <archivo>.py. en_lugar_de: qué módulo recibe cuando importa cada nombre."""
    n = archivo + '_de_la_golden'; sp = importlib.util.spec_from_file_location(n, os.path.join(AQUI, archivo + '.py')); q = importlib.util.module_from_spec(sp); antes = {k: sys.modules.get(k) for k in en_lugar_de}; sys.modules.update(en_lugar_de); sys.modules[n] = q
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
from golden_retriever import c_, X, Y, Z, polar, frente, gau, tabla, anillos, alrededor, onda, PLUMA, RAIZ, CORTO

NOMBRE = G.NOMBRE = 'Golden_Retriever_Hembra'
# ------------------------------------------------------------------------------ colores: crema, no dorado
D0, D1, D2, D3, D4, D5, D6 = c_('#fff1cf', '#ffe2a6', '#fbcd84', '#eeb161', '#d28e45', '#a56733', '#6e4322')           # de la punta al sol hasta la raíz
C0, C1, C2, C3 = c_('#fff6de', '#ffe8b8', '#fccf88', '#e4a656')                                                        # las plumas claras
U0, U1, U2 = c_('#7a4a44', '#3a211f', '#190f0f')                                                                      # trufa (más rosada que la de él), borde de los ojos
PAD, PAD2 = c_('#6a463b', '#8f6352')
BOCA, LENGUA, LENGUA2, ENCIA, ROSA, ROSA2 = c_('#571824', '#ff95a4', '#e2667c', '#8a4448', '#ffc0b4', '#e59a90')
RUBOR = c_('#ff9d9a')[0]; T_0, T_1, T_2, T_3 = c_('#c08a58', '#96633b', '#6d4327', '#472a19')                          # tierra
G.LUCES = LUCES = G.LUCES + ('Petalo', 'Rocio')
VOLCAR = 'D0 D1 D2 D3 D4 D5 D6 C0 C1 C2 C3 U0 U1 U2 PAD PAD2 BOCA LENGUA LENGUA2 ENCIA ROSA ROSA2'.split()
for _k in VOLCAR: setattr(G, _k, globals()[_k])
_s = lambda a, b: (mz(a, b, .28), b)
LOMO, COSTADO, CLARO = (_s(D4, D1), _s(D4, D2), _s(D3, D1)), (_s(D3, D1), _s(D4, D1), (D2, D0)), ((C3, C0), (C2, C0), (C3, C1)); G.LOMO, G.COSTADO, G.CLARO = LOMO, COSTADO, CLARO

# ------------------------------------------------------------------------------ medidas: talle angosto, caderas anchas, cabeza grande
#          y      z     lado  adelante atrás
TRONCO = [(.812, -.010, .226, .190, .196), (.872, -.003, .206, .180, .180), (.932, .004, .200, .182, .174), (1.010, .012, .226, .208, .186), (1.095, .018, .262, .236, .206), (1.180, .015, .280, .230, .214), (1.252, .009, .256, .194, .200), (1.318, .012, .196, .158, .168), (1.376, .020, .150, .134, .142)]
CADERA = [(.572, -.012, .110, .112, .120), (.626, -.016, .228, .190, .222), (.702, -.020, .298, .232, .276), (.776, -.018, .290, .222, .262), (.830, -.012, .250, .200, .222), (.878, -.006, .196, .160, .170)]
P_T, P_C = tabla(TRONCO), tabla(CADERA)
en_torso = superficie(lambda g, y: P_T(g, y), lambda g, y: P_T.eje(y)); en_cad = superficie(lambda g, y: P_C(g, y), lambda g, y: P_C.eje(y))
HOMBRO, CODO, MUNECA = V(.318, 1.212, -.008), V(.462, .968, -.046), V(.560, .730, .078)
INGLE, RODILLA, TOBILLO, PLANTA = V(.160, .704, -.014), V(.208, .430, .046), V(.216, .160, -.038), V(.223, .043, .116)
KM = .985
RB = lambda t: float(np.interp(t, (-.05, .12, .40, .70, .92, 1.05), (.084, .097, .093, .080, .073, .072)))
RA = lambda t: float(np.interp(t, (-.05, .10, .34, .66, .90, 1.02), (.075, .087, .088, .076, .066, .065)))
RM = lambda t: float(np.interp(t, (-.08, .10, .40, .72, .92, 1.05), (.150, .176, .164, .126, .102, .096)))
RC = lambda t: float(np.interp(t, (-.05, .10, .34, .66, .92, 1.04), (.094, .104, .099, .084, .077, .077)))
def ancho(y): return float(np.interp(y, (.70, .82, .92, 1.00, 1.10, 1.20, 1.34), (24, 30, 36, 42, 50, 56, 62)))            # medio ancho de lo claro de la panza, en grados
HC = V(0, 1.632, .118); TC = V(0, .004, .008)
def h_(x, y, z): return HC + V(x, y, z)
COLA = [(0, .768, -.225), (.060, .772, -.345), (.190, .815, -.425), (.345, .920, -.452), (.470, 1.070, -.434), (.535, 1.235, -.392), (.530, 1.375, -.345)]
for _k in 'TRONCO CADERA P_T P_C en_torso en_cad HOMBRO CODO MUNECA INGLE RODILLA TOBILLO PLANTA KM RB RA RM RC ancho HC TC h_ COLA'.split(): setattr(G, _k, globals()[_k])
GESTO, EJES_MANO, EJE_OJO, AGARRE, Pose, ase, baston_en = G.GESTO, G.EJES_MANO, G.EJE_OJO, G.AGARRE, G.Pose, G.ase, G.baston_en

def materiales(m):
    G.materiales(m); m.material('Petalo', (.52, .50, .52), emis=(.050, .010, .022), fuerza=1.0, rug=.6); m.material('Rocio', (.40, .50, .56), emis=(.14, .30, .40), fuerza=.9, rug=.1, met=.4)

# ------------------------------------------------------------------------------ cabeza
#          z      y     lado  arriba abajo: redonda y alta de frente, como de cachorra
CRANEO = [(-.290, .022, .100, .100, .092), (-.256, .026, .214, .184, .168), (-.170, .034, .312, .252, .238), (-.052, .038, .354, .284, .266), (.058, .032, .356, .284, .274), (.142, .014, .330, .264, .264), (.202, -.012, .284, .222, .238), (.244, -.044, .216, .162, .194), (.270, -.070, .144, .096, .128)]
CANO = ((.145, -.082, .200, .114, .118), (.222, -.102, .180, .101, .100), (.298, -.115, .157, .089, .084), (.368, -.123, .135, .077, .070), (.422, -.127, .110, .064, .055), (.452, -.128, .080, .046, .041), (.466, -.128, .044, .026, .025))
ABRE = lambda: GESTO.get('boca', 'cerrada') == 'abierta'
def en_cara(m, az, el, piezas=('Cabeza',)):
    a, e = math.radians(az), math.radians(el); d = V(math.sin(a)*math.cos(e), math.sin(e), math.cos(a)*math.cos(e)); return m.pegar(list(piezas), [HC + TC + d*1.4], [-d])[0]
def claro(q):
    """Cuánto de claro hay en ese punto: hocico, un antifaz que sube entre los ojos y las mejillas bajas."""
    x, y, z = q; ho = suave((z - .205 + .55*max(0, -y - .04))/.12); raya = suave((.060 + .06*max(0, y) - abs(x))/.05)*suave((z - .02)/.14)*suave((.30 - y)/.10); me = suave((-.090 - y - .10*abs(x))/.14)*suave((z + .08)/.16); return min(1.0, ho + .75*me + .85*raya)
def rubor(q):
    x, y, z = q; return .62*math.exp(-((abs(x) - .232)/.060)**2 - ((y + .098)/.042)**2)*(1 if z > .06 else 0)
def tierra(q):
    """La mancha del cachete izquierdo: un dedazo, para que se note que es tierra y no un dibujo."""
    x, y, z = q; return .92*min(1.0, 1.5*math.exp(-((x - .118)/.046)**2 - ((y + .112)/.034)**2) + 1.2*math.exp(-((x - .150)/.030)**2 - ((y + .150)/.022)**2)) if z > .20 else 0.0
def color_cara(q, base): return mz(mz(base, RUBOR, rubor(q)), T_1, tierra(q))
def color_cabeza(u, k, c, n):
    q = c - HC; f = claro(q); return color_cara(q, mz(mz(D3, D1, min(1, max(0, .42 + .42*n[1] + .55*q[2]))), mz(C2, C0, min(1, max(0, .56 + .45*n[1]))), f))

def cabeza(m):
    m.pieza('Cuello', (0, 1.296, .020), 'Torso'); m.loft([ovalo((0, y, z), X, Z, a, b, c, n=14, fase=.5) for y, z, a, b, c in ((1.216, -.002, .170, .150, .168), (1.306, .014, .152, .142, .156), (1.400, .036, .148, .140, .150), (1.500, .054, .152, .140, .152))], lambda u, k, c, n: D2 if n[2] > .1 else D4, jit=.05)
    m.pieza('Cabeza', (0, 1.416, .056), 'Cuello'); m.loft([ovalo(h_(0, y, z), X, Y, a, b, c, n=26, p=2.15, fase=.5) for z, y, a, b, c in CRANEO], color_cabeza, jit=.025); ab = ABRE()
    m.loft([ovalo(h_(0, y, z), X, Y, a, b, c, n=18, p=2.4, fase=.5) for z, y, a, b, c in CANO], lambda u, k, c, n: color_cara(c - HC, mz(C2, C0, min(1, max(0, .58 + .5*n[1])))) if n[1] > -.62 or not ab else BOCA, jit=.025)
    P = [(0, .078, .214), (0, .020, .252), (0, -.018, .306), (0, -.036, .362), (0, -.050, .418)]; secs = []              # el puente, angosto y respingado
    for i, (q, w, h) in enumerate(zip(P, (.050, .060, .060, .054, .040), (.016, .026, .022, .018, .015))): a, b = np.array(P[max(0, i - 1)]), np.array(P[min(4, i + 1)]); S, N = marco(uni(b - a), Z + Y*.6); secs.append(ovalo(h_(*q), S, N, w, h, .034, n=12, p=2.3, fase=.5))
    m.loft(secs, lambda u, k, c, n: color_cara(c - HC, mz(D1, C0, min(1, max(0, u*1.4 - .1 + .2*n[1])))), jit=.025)
    for sg in (1, -1): belfo(m, sg)
    boca(m); nariz(m)

#        z      x     y      a     b     c
BELFO = ((.100, .184, -.140, .024, .036, .034), (.160, .180, -.152, .050, .068, .062), (.230, .157, -.163, .071, .087, .079), (.300, .128, -.170, .080, .092, .084), (.364, .093, -.170, .083, .089, .080), (.414, .064, -.164, .072, .075, .065), (.450, .046, -.156, .056, .056, .048), (.468, .040, -.151, .036, .037, .031), (.478, .038, -.149, .010, .010, .008))
def belfo(m, sg):
    """Cachetes redondos y levantados: la sonrisa le empieza ahí."""
    m.en('Cabeza'); ab = ABRE(); s = GESTO.get('sonrisa', 1.0)
    m.loft([ovalo(h_(sg*x, y + .036*s*max(0, (.26 - z)/.16), z), X, Y, a, b, c, n=16, p=2.15, fase=.5) for z, x, y, a, b, c in BELFO], lambda u, k, c, n: color_cara(c - HC, mz(C2, C0, min(1, max(0, .62 + .42*n[1] + .15*n[2])))) if not (ab and n[1] < -.42 and n[0]*sg < .35 and c[2] - HC[2] < .44) else (mz(ENCIA, BOCA, .45) if n[1] > -.75 else BOCA), jit=.025)
    for i, (z, dy) in enumerate(((.400, .016), (.368, -.022), (.322, .010), (.286, -.026))):
        q = m.pegar(['Cabeza'], [h_(sg*.60, -.150 + dy, z)], [V(-sg, 0, 0)])[0]
        if q: p, n = q; m.gema(p + n*.001, n, .0070, .0030, D4, 'Pelo', n=6, jit_p=0); d = uni(V(sg*1, -.02 - .12*(i % 2), -.16)); L = .110 - .010*i; m.tubo([p + d*L*t + V(0, -.12, -.22)*L*t*t for t in np.linspace(0, 1, 6)], [.0030*(1 - t)**.6 + .0004 for t in np.linspace(0, 1, 6)], C1, 'Pelo', n=4, jit=0)

LABIO = ((.000, -.214, .462), (.034, -.226, .452), (.070, -.238, .418), (.101, -.243, .366), (.126, -.236, .304), (.150, -.214, .242), (.170, -.176, .190), (.186, -.128, .150))
def boca(m):
    """Cerrada y contenta, con la puntita de la lengua que se le olvida adentro. Cuando se ríe, se abre."""
    ab = ABRE(); m.en('Cabeza'); s = GESTO.get('sonrisa', 1.0)
    for sg in (1, -1):
        P = [curva([(i/(len(LABIO) - 1), V(sg*x, y + (0 if s >= 1 else (1 - s)*(-.012 - .55*max(0, x - .10))), z)) for i, (x, y, z) in enumerate(LABIO)], u) for u in np.linspace(0, 1, 17)]; q = m.pegar(['Cabeza'], [h_(p[0], p[1] - (.10 if i < 11 else 0), p[2]) + V(sg*.25, -.45 if i < 11 else -.10, .20 if i < 4 else .05) for i, p in enumerate(P)], [-V(sg*.25, -.45 if i < 11 else -.10, .20 if i < 4 else .05) for i in range(17)], 1.2)
        m.trazo([x for x in q if x is not None], .0095, .0080, U1, 'Piel', lambda w: 1.0 - .45*w)
    m.pieza('Mandibula', h_(0, -.156, .080), 'Cabeza')
    m.loft([ovalo(h_(0, y, z), X, Y, a, b, c, n=16, p=2.3, fase=.5) for z, y, a, b, c in ((.024, -.228, .184, .034, .058), (.105, -.243, .174, .035, .062), (.195, -.250, .150, .035, .058), (.282, -.251, .122, .034, .051), (.352, -.247, .093, .031, .044), (.400, -.239, .062, .025, .034), (.422, -.232, .034, .015, .020))], lambda u, k, c, n: BOCA if n[1] > .55 and ab else mz(C2, C0, min(1, max(0, .46 + .3*u - .2*n[1]))), jit=.025)
    le = GESTO.get('lengua', .5)
    if not ab:
        if le > 0:                                                                                                       # la puntita
            m.pieza('Lengua', h_(0, -.215, .380), 'Mandibula'); w = .040; x0 = .012; se = []
            for z, y, a, g in ((.380, -.222, .8, .012), (.438, -.226, .95, .014), (.466, -.238, 1.0, .015), (.474, -.258, .98, .014), (.470, -.278, .80, .012), (.462, -.291, .40, .008)): N = uni(V(0, 1, .35)) if z < .45 else uni(V(0, .25, 1)); d = uni(np.cross(X, N)); se.append(np.array([h_(x0, y - .010*le, z) + X*w*a*q_ + N*g*h for q_, h in ((-1, 0), (-.7, .85), (-.25, 1), (0, .55), (.25, 1), (.7, .85), (1, 0), (.6, -.6), (0, -.8), (-.6, -.6))]))
            m.loft(se, lambda u, k, c, n: mz(LENGUA2, LENGUA, min(1, .35 + .75*u)), 'Piel', jit=.02)
        return
    m.en('Cabeza'); bola(m, h_(0, -.166, .110), (.138, .086, .100), BOCA, 'Piel', n=12, jit=.03)
    for sg in (1, -1): G.diente(m, h_(sg*.062, -.206, .398), V(sg*.06, -1, .06), .034, .0140)
    m.en('Mandibula'); bor = [(.170, -.212, .070), (.163, -.212, .160), (.138, -.216, .255), (.109, -.217, .330), (.076, -.214, .384), (.038, -.210, .414)]; bor = bor + [(0, -.209, .421)] + [(-x, y, z) for x, y, z in bor[::-1]]; m.tubo([h_(*q) for q in bor], [.0100]*len(bor), U1, 'Piel', n=6, jit=.03)
    m.pieza('Lengua', h_(0, -.210, .170), 'Mandibula'); se = []                                                          # ancha y corta: se queda adentro
    for z, y, a, g in ((.060, -.224, .070, .018), (.150, -.206, .092, .021), (.250, -.200, .092, .021), (.330, -.202, .078, .019), (.378, -.209, .052, .014), (.396, -.214, .020, .007)): se.append(np.array([h_(0, y, z) + X*a*q_ + Y*g*h for q_, h in ((-1, 0), (-.74, .9), (-.3, 1.05), (0, .5), (.3, 1.05), (.74, .9), (1, 0), (.6, -.7), (0, -.9), (-.6, -.7))]))
    m.loft(se, lambda u, k, c, n: mz(LENGUA2, LENGUA, min(1, .35 + .8*u)), 'Piel', jit=.02)

def nariz(m):
    """Chica, en forma de corazón ancho y color cacao."""
    m.pieza('Nariz', h_(0, -.055, .432), 'Cabeza'); per = ((.012, .026), (.034, .036), (.056, .026), (.062, .004), (.046, -.020), (.016, -.040), (-.016, -.040), (-.046, -.020), (-.062, .004), (-.056, .026), (-.034, .036), (-.012, .026)); q = lambda z, k, dy=0.0: np.array([h_(x*k, -.066 + y*k + dy, z - .10*max(0, y)*k) for x, y in per])
    m.loft([q(.408, 1.05), q(.446, 1.06), q(.474, .94, .002), q(.489, .62, .005), q(.494, .26, .008)], lambda u, k, c, n: mz(U1, U0, min(1, max(0, .22 + .75*n[1]))), 'Trufa', jit=.03)
    for sg in (1, -1): m.tubo([h_(sg*.018, -.076, .490), h_(sg*.034, -.068, .480), h_(sg*.050, -.054, .458)], [.0062, .0092, .0052], U2, 'Piel', n=6, aplana=.7)
    m.gema(h_(-.024, -.040, .478), uni(V(-.25, .75, .62)), .0135, .004, V(1, 1, 1), 'Brillo', n=7, aplana=.5); m.gema(h_(.022, -.038, .478), uni(V(.25, .75, .62)), .0060, .0025, V(1, 1, 1), 'Brillo', n=6, aplana=.6)
    m.tubo([h_(0, -.104, .478), h_(0, -.140, .470), h_(0, -.200, .458)], [.0068, .0062, .0056], U2, 'Piel', n=5)

# ------------------------------------------------------------------------------ ojos: Brillo de sol, uno de los seis que eligió wAr, con sus pestañas
G.en_cara = en_cara
O = copia('golden_retriever_ojos', golden_retriever=G)
ESTILO = 'sol'
O.OJOS['sol'].update(az=25.5, el=6.5, R=.120, sale=.036, ceja=28.5)
O.OJOS['grande'].update(az=26.0, el=7.5, R=.130, sale=.038, ceja=30.5); O.OJOS['clasico'].update(az=25.0, el=6.0, R=.110, sale=.036, ceja=26.5)
def pestanas(m, sg, nombre):
    """Tres por ojo, en la punta de afuera del párpado: bajan con él al pestañear."""
    q = O.OJOS[nombre]; l = 'D' if sg > 0 else 'I'; c, n, s, u, R = EJE_OJO[l]; di = O.direc(n, s, u); hw = q['hw']; W_ = hw + 7; rr = R + q['alza']; sube = O.baja(q)*.10 - .6; m.en('Parpado' + l)
    for t, L, al, ab in ((.64, .040, 1.05, .34), (.82, .054, .72, .78), (.98, .050, .34, 1.05)):
        x = sg*t*W_; y = q['U']*math.sqrt(max(0.0, 1 - min(1.0, abs(x)/hw)**2)) - max(0, abs(x) - hw)*.55 + sube + .8; p = c + di(x, y)*rr*1.012; e = di(x, y); d = uni(u*al + s*sg*ab + n*.30); cu = uni(u*.9 + s*sg*.25); P = [p + (d*v + cu*.42*v*v)*L for v in np.linspace(0, 1, 6)]; m.tubo(P, [(.0078*(1 - v)**.7 + .0010) for v in np.linspace(0, 1, 6)], U2, 'Pelo', n=5, jit=0)
import ojos_perro as OP, ojos_tallados as OT                                                                                # los otros tres que eligió wAr, los tallados: Cachorro, Luna y Eclipse
SEIS = ('sol', 'cachorro', 'luna', 'eclipse', 'clasico', 'grande')                                                       # el primero es el que trae puesto
for _k in SEIS[1:4]: q_ = OP.PERROS[_k]; O.OJOS[_k] = dict(O.COMUN, tallado=True, az=25.0, el=8.0, R=.120, sale=.034, luces=(), hw=q_['hw'], U=q_['U'], D=q_['D'], ceja=30.0, gestos=q_['gestos'])
def tallado(m, sg, nombre):
    global LUCES
    q = O.OJOS[nombre]; l = 'D' if sg > 0 else 'I'; p, _ = en_cara(m, sg*q['az'], q['el']); n = uni(V(sg*.34, .03, 1)); R = q['R']; c = p + n*(q['sale'] - R); s = uni(np.cross(Y, n)); u = np.cross(n, s); EJE_OJO[l] = (c, n, s, u, R); g = OP.talla(nombre, sg, c, n, s, u, R); mi = GESTO.get('mirada', (0, 0)); gira = eje_giro(u, math.radians(mi[0]*.6)) @ eje_giro(s, -math.radians(mi[1]*.6)); lin = lambda x: np.where(np.asarray(x, float) <= .04045, np.asarray(x, float)/12.92, ((np.asarray(x, float) + .055)/1.055)**2.4)
    for h, pieza in (('Cabeza', 'Ojo'), ('Pupila', 'Pupila'), ('Parpado', 'Parpado')):
        m.pieza(pieza + l, c, 'Cabeza')
        for P, no, col, mat in g.m.piezas[h]['caras']:
            if h == 'Pupila': P = c + (P - c) @ gira.T
            if mat in OT.IRIS or mat == 'Fijo':
                if mat == 'Fijo': k, e = f'Fijo{round(col[0]*99)}', lin(col)
                else: t, som, _ = OT.IRIS[mat]; som = min(1.12, som*float(np.mean(col))); k = f'Ir{round(t*20)}_{round(som*16)}'; e = lin(np.clip(OT.interpola(OP.MIEL, t)*som, 0, 1))
                if k not in m.mats: m.material(k, tuple(e*.17), emis=tuple(e), fuerza=1.05, rug=.4)
                LUCES = LUCES if k in LUCES else (*LUCES, k); m.cara(P, no, (1, 1, 1), k)
            else: m.cara(P, no, col if mat != 'Brillo' else C0, mat)
def ojo(m, sg, nombre):
    (tallado if 'tallado' in O.OJOS[nombre] else O.ojo)(m, sg, nombre); pestanas(m, sg, nombre)
def ojos_cerrados(m, sg, nombre):
    O.cerrados(m, sg, nombre); q = O.OJOS[nombre]; l = 'D' if sg > 0 else 'I'; c, n, s, u, R = EJE_OJO[l]; di = O.direc(n, s, u); k = q['hw']/37*1.12; m.en('Cabeza')
    for t, L, al, ab in ((30, .044, .55, .8), (39, .050, .10, 1.0)): x, y = sg*t*k, (-4 if t < 35 else -12)*k; p = c + di(x, y)*(R + .019); d = uni(u*al + s*sg*ab + n*.25); P = [p + (d*v + u*.40*v*v)*L for v in np.linspace(0, 1, 5)]; m.tubo(P, [.0080*(1 - v)**.7 + .0010 for v in np.linspace(0, 1, 5)], U2, 'Pelo', n=5, jit=0)
def ceja(m, sg, el):
    """Un manojito corto y redondo, más arriba y más al medio que el de él: siempre parece que está por preguntar algo."""
    l = 'D' if sg > 0 else 'I'; p, nn = en_cara(m, sg*21, el + 1.5, ('Cabeza', 'Parpado' + l)); p = p + nn*.004; m.pieza('Ceja' + l, p - nn*.15, 'Cabeza'); a = uni(X*sg - nn*np.dot(X*sg, nn)); b = np.cross(nn, a)*sg; b = b if b[1] > 0 else -b; az = random.Random(15 + sg); pe = GESTO.get('pena', 0.0)
    for i in range(5):
        t = (i - 1.8)/2.4; w = t*.056/.27; ni = uni(nn*math.cos(w) + a*math.sin(w)); ai = uni(a*math.cos(w) - nn*math.sin(w)); q = p + (ni - nn)*.27 + b*(-.006 - .026*t*t - .034*pe*t) + ni*.004                 # pena: la punta de adentro sube
        m.mechon(q, uni(ai*(.80 + .10*t) + b*((.50 - .36*t)*(1 - pe) - .22*pe) + ni*(.05 - .16*max(0, t))), .074*az.uniform(.92, 1.08)*(1 - .16*abs(t)), .018, .012, mz(D3, D4, .5), mz(D2, D3, .3), arriba=ni, dobla=-ni*.40, quilla=.4, perfil=CORTO)

# ------------------------------------------------------------------------------ orejas, chasquilla y pelo de la cabeza
def oreja(m, sg):
    """Nace alta, cae pegada a la mejilla y en la punta se le da vuelta hacia afuera. Nunca se las pudo aplastar."""
    l = 'D' if sg > 0 else 'I'; m.pieza('Oreja' + l, h_(sg*.272, .168, -.020), 'Cabeza'); az = random.Random(133 + sg); C_ = [(0, V(.206, .222, -.030)), (.12, V(.290, .238, -.016)), (.28, V(.350, .182, .010)), (.48, V(.376, .066, .032)), (.68, V(.376, -.056, .046)), (.86, V(.392, -.156, .056)), (1, V(.436, -.226, .066))]
    an = lambda t: float(np.interp(t, (0, .10, .26, .46, .66, .84, .95, 1), (.082, .114, .144, .162, .160, .126, .070, .012))); ce = lambda t: h_(*(curva(C_, t)*V(sg, 1, 1)))
    def ejes(t):
        d = uni(ce(min(1, t + .03)) - ce(max(0, t - .03))); N = uni(V(sg*.86, .36 - .50*t + .5*max(0, t - .7), .46)); N = uni(N - d*np.dot(N, d)); return d, np.cross(d, N), N
    ts = (0, .06, .13, .21, .30, .40, .50, .60, .69, .77, .84, .90, .95, 1.0); K = 11; xs = np.linspace(-1, 1, K); se = []
    for t in ts: d, W, N = ejes(t); w = an(t); g = .044*(1 - .45*t); se.append(np.array([ce(t) + W*w*x + N*g*(1 - .80*x*x) for x in xs] + [ce(t) + W*w*x - N*g*(.40 - .30*x*x) for x in xs[::-1][1:-1]]))
    m.loft(se, lambda u, k, c, n: mz(D5, D3, min(1, max(0, .34 + .40*n[1] + .45*u))) if k < 10 else (mz(ROSA2, D2, .35) if 11 < k < 18 else mz(D4, C2, .4)), jit=.04)
    for j, (u0, L, nn_) in enumerate(((.22, .180, 3), (.38, .190, 4), (.54, .195, 4), (.70, .190, 4), (.84, .170, 4), (.95, .140, 3))):      # ondas largas: miel arriba, crema en las puntas
        for i in range(nn_):
            x = ((i + .5)/nn_*2 - 1)*(.86 if j < 4 else .66); d, W, N = ejes(u0); v = max(0, (u0 - .45)/.55); a, b = ((D5, D3), (D4, D2), (D5, D2))[(i*2 + j) % 3]; b = mz(b, C1, .85*v)
            onda(m, ce(u0) + W*an(u0)*x*.86 + N*(.022 - .012*x*x), uni(d + N*.26 + W*x*.20), uni(d*(1 - .55*v) + N*(.06 + .95*v) + W*x*.34 - Y*.35*(1 - v) + Y*.42*v), N, L*az.uniform(.90, 1.10), .048, .017, a, b, riz=.13, fase=az.uniform(-.5, .5) + j*1.5, perfil=RAIZ, jit_p=.04)
    for x in (-.94, .94):
        for u0 in (.32, .48, .64, .80): d, W, N = ejes(u0); v = max(0, (u0 - .45)/.55); onda(m, ce(u0) + W*an(u0)*x*.86 + N*.002, uni(d*.9 + W*x*.5), uni(d*(1 - .5*v) + W*x*.35 + N*.7*v - Y*.35*(1 - v)), N, .150*az.uniform(.9, 1.1), .034, .015, D4, mz(D1, C1, v), riz=.12, fase=u0*9, perfil=RAIZ)

def pelusa(m):
    """El pelo corto de la cara, peinado de la nariz hacia atrás, y las mejillas largas que le enmarcan la sonrisa."""
    m.en('Cabeza'); az = random.Random(152); foco = h_(0, -.060, .400); Q = []
    def mata(q, L, w, g, a, b, abre=.13):
        p, n = q; d = p - foco; d = uni(d - n*np.dot(d, n)); r = m.pegar(['Cabeza'], [p + d*L*.72 + n*.30], [-n])[0]; d = uni(r[0] + n*.008 - p) if r is not None and np.linalg.norm(r[0] - p) < L*1.3 else d; la = np.cross(n, d)
        m.mechon(p - n*min(.012, g*.42) - d*.018, uni(d + n*abre + la*az.uniform(-.10, .10)), L*az.uniform(.90, 1.12), w, g, a, b, arriba=n, dobla=-n*.16, quilla=.4, perfil=CORTO, jit_p=.04)
    for j, e in enumerate((50, 38, 26, 13, 0, -13, -26, -38, -50)):
        for i in range(4): Q.append((j, i, 62 + 12*i + (6 if j % 2 else 0) - (12 if e < -20 else 0) - (10 if e > 45 else 0), e, .124 + .018*i, .038 + .003*i))
    for sg in (1, -1):
        for (j, i, a, e, L, w), q in [(z, en_cara(m, sg*z[2], z[3])) for z in Q]:
            if q is None: continue
            r = q[0] - HC; f = min(1, claro(r)*.8 + .30*(e < -26)); k = (i + j) % 2; mata(q, L, w, .017, color_cara(r, mz(D3 if k else D2, C2, f)), color_cara(r, mz(D1 if k else D0, C0, f)))
    for sg in (1, -1):                                                                                                   # las mejillas, que terminan en punta hacia afuera
        for i, (a, e, L) in enumerate(((90, 4, .20), (88, -10, .24), (83, -22, .26), (75, -34, .26), (64, -44, .24), (52, -52, .21), (38, -58, .17))):
            q = en_cara(m, sg*a, e)
            if q is None: continue
            p, n = q; onda(m, p - n*.020, uni(n*.70 + V(sg*.12, -.60 + .08*i, -.15)), uni(V(sg*(.70 - .11*i), -.75, -.20 + .05*i) + n*.14), n, L*az.uniform(.94, 1.08), .050, .022, D3 if i % 2 else C3, D0 if i < 2 else C0, riz=.12, fase=i*1.3, jit_p=.04)

def copete(m, arriba=True, baja=0):
    """El pelo de la cabeza va hacia atrás en ondas anchas; adelante, la chasquilla le cruza la frente hacia su izquierda. arriba=False: solo la nuca, para cuando lleva algo puesto."""
    m.pieza('Copete', h_(0, .264, .050), 'Cabeza'); az = random.Random(108); F = []; TE = V(0, .024, -.02)
    for j, (el, n, wd, L, w) in enumerate(((72, 6, 58, .175, .046), (87, 7, 74, .190, .052), (102, 7, 84, .205, .058), (117, 7, 86, .220, .062), (132, 7, 86, .235, .066), (147, 7, 82, .245, .068), (162, 7, 76, .250, .070), (177, 7, 68, .250, .070), (190, 6, 58, .240, .068))):
        for i in range(n): F.append((j, i, ((i + .5)/n*2 - 1)*wd + (3 if j % 2 else -3), el, L, w))
    def rayo(a, el): e = math.radians(el); r = V(math.sin(math.radians(a)), math.cos(math.radians(a))*math.sin(e), math.cos(math.radians(a))*math.cos(e)); return HC + TE + r*1.3, -r
    R_ = [rayo(a, el) for _, _, a, el, _, _ in F]; pega = m.pegar(['Cabeza'], [q[0] for q in R_], [q[1] for q in R_])
    for (j, i, a, el, L, w), q in zip(F, pega):
        if q is None or (not arriba and el < 128): continue
        p, n = q; e = math.radians(el); d = V(.30*math.sin(math.radians(a)), math.cos(e), -math.sin(e)); d = uni(d - n*np.dot(d, n)); k = (i*2 + j) % 3
        if abs(a) > 60 and el < 128: L *= .8
        onda(m, p - n*.014, uni(d + n*(.15 + .03*j)), uni(d*(1 if el < 120 else .4) - Y*(.05 + .11*j) + n*(.06 + .012*j)), n, L*az.uniform(.92, 1.08), w, .018 + .0010*j, (D4, D3, D4)[k], (D1, D0, D2)[k], riz=.12, fase=j*1.6 + i*.3, jit_p=.04)
    chasquilla(m, 1.0 if arriba else 1.1, baja)
def barrido(m, ruta, w, g, c0, c1, alza=.018, arco=.030, piezas=('Cabeza',), K=12, perfil=PLUMA):
    """Un mechón largo peinado sobre la piel: ruta = (az, el) por donde pasa. Se arquea al medio y vuelve a apoyarse en la punta."""
    cl = [(i/(len(ruta) - 1), V(a, e, 0)) for i, (a, e) in enumerate(ruta)]; Q = [en_cara(m, *curva(cl, i/K)[:2], piezas) for i in range(K + 1)]; Q = [q for q in Q if q is not None]
    if len(Q) < 4: return
    k = len(Q) - 1; P = [q[0] + q[1]*(alza + arco*math.sin(math.pi*min(1, i/k*1.05))) for i, q in enumerate(Q)]; S = []
    for u, f in perfil: i = u*k; a = int(min(k - 1, i)); c = mz(P[a], P[a + 1], i - a); d = uni(P[a + 1] - P[a]); n = uni(mz(Q[a][1], Q[a + 1][1], i - a)); L_ = uni(np.cross(n, d)); n = np.cross(d, L_); S.append(np.array([c + L_*w*f, c + n*g*f, c - L_*w*f, c - n*g*.5*f]))
    m.loft(S, [c0, mz(c0, c1, .5), c1], 'Pelo', (True, False), jit_p=.03)
def chasquilla(m, k=1.0, baja=0):
    """Nace a su derecha y barre la frente hacia su izquierda: tapa media ceja y deja los dos ojos libres."""
    for i, (r, w) in enumerate(((((-10, 82), (-4, 62), (10, 47), (30, 38)), .050), (((-4, 84), (6, 68), (24, 54), (48, 44)), .052), (((-14, 80), (-12, 62), (-3, 48), (11, 40)), .046), (((2, 86), (18, 74), (42, 62), (64, 50)), .050), (((-18, 80), (-24, 66), (-34, 56), (-48, 48)), .044), (((-22, 84), (-38, 74), (-54, 64), (-68, 52)), .044))):
        barrido(m, [(a*(1 + baja*.012), e - baja*min(1, (90 - e)/30)) for a, e in r], w*k, .026, (D4, D3, D3)[i % 3], (D0, D1, D0)[i % 3], alza=.014 + .004*(i % 3), arco=.034 - .003*i)
    q = None if baja else en_cara(m, -8, 84)
    if q: [onda(m, q[0] - q[1]*.012, uni(V(tx*.4, 1, .25)), uni(V(tx, .35, tz)), Z + Y*.2, L, .032, .018, D4, D0, riz=.10, fase=tx, perfil=RAIZ) for tx, tz, L in ((.9, .35, .150), (-.7, .25, .120), (.25, -.6, .150))]

def gorguera(m, E, viento=V(0, 0, 0), vestido=False, corta=1.0):
    """La pechera: una bufanda de plumas crema, más larga adelante, que se le abre hacia los lados."""
    m.pieza('Gorguera', (0, 0, 0)); az = random.Random(129); vi = np.asarray(viento, float)
    for j, (pz, y, z, a, f, b, N, L0, ab) in enumerate((('Pecho', 1.262, .010, .226, .176, .190, 14, .290, .34), ('Cuello', 1.330, .020, .184, .156, .172, 14, .280, .48), ('Cuello', 1.398, .036, .166, .148, .162, 13, .255, .62), ('Cuello', 1.462, .050, .158, .144, .158, 12, .215, .78))):
        if vestido and j == 0: continue
        for i in range(N):
            g = 360*(i + (.5 if j % 2 else 0))/N + az.uniform(-3, 3); d = polar(g); c = math.cos(math.radians(g)); G_ = frente(g); q = E.mundo(pz, V(d[0]*a, y, z + d[2]*(f if c > 0 else b))); D = E.giro(pz, d); fr = max(0, c)**1.4; L = L0*(1 + .42*fr)*corta
            u, v = ((C3, C0), (C2, C0), (D3, C0))[(i + j) % 3] if G_ < 70 else ((D3, D0), (D3, C1), (D4, D1))[(i + j) % 3] if G_ < 112 else ((D4, D1), (D4, D2), (D3, D1))[(i*2 + j) % 3]
            onda(m, q - D*.026, uni(D*(.62 + ab) - Y*.42), uni(-Y*(1 - .10*fr) + D*(.12 + .18*ab) + X*np.sign(d[0])*.18*(1 - abs(d[0])) + vi*(.4 + .4*az.random())), uni(D + Y*.45), L*az.uniform(.90, 1.10), .072, .030, u, v, riz=.12, fase=j*1.7 + i*.35, jit_p=.04)

# ------------------------------------------------------------------------------ el pelaje, sin nada puesto
def pelaje_torso(m):
    """Ondas anchas: el lomo miel muy claro, los costados crema y el pecho casi blanco. En el talle, cortas, para que se note la cintura."""
    az = random.Random(152); pz = lambda y: 'Pecho' if y > 1.08 else 'Torso'
    for j, (y, n, L, w) in enumerate(((1.300, 11, .235, .074), (1.206, 12, .230, .078), (1.112, 12, .215, .076), (1.022, 11, .190, .070), (.944, 10, .165, .064), (.872, 11, .165, .066))):
        for i in range(n):
            g = 360*(i + (.5 if j % 2 else 0))/n + 180 + az.uniform(-2, 2); a = frente(g); wa = ancho(y)
            if a < wa*.80: continue
            p, nn = en_torso(g, y); k = min(1, max(0, (a - 90)/60)); c0, c1 = (LOMO if k > .45 else COSTADO)[(i + j*2) % 3]
            if a < wa*1.20: c0, c1 = mz(c0, C3, .5), mz(c1, C0, .5)
            m.en(pz(y)); onda(m, p - nn*.024, uni(-Y*.62 + nn*.62), uni(-Y + nn*(.14 + .08*k)), nn, L*az.uniform(.94, 1.08), w, .030, c0, c1, riz=.13, fase=j*1.9 + (1.2 if math.sin(math.radians(g)) > 0 else -1.2), jit_p=.04)
    for j, y in enumerate((1.312, 1.232, 1.152, 1.072, .996, .926, .866)):
        w = ancho(y)*(1 if y > .92 else .8); n = max(4, int(round(w*2/22)))
        for i in range(n + j % 2):
            u = (i + (0 if j % 2 else .5))/n*2 - 1; g = u*w*.90 + az.uniform(-1.5, 1.5); p, nn = en_torso(g, y); la = uni(np.cross(Y, nn)); L = float(np.interp(y, (.86, .95, 1.10, 1.32), (.150, .175, .225, .265)))*az.uniform(.92, 1.08); c0, c1 = CLARO[(i + j*2) % 3]
            m.en(pz(y)); onda(m, p - nn*.022, uni(-Y*.60 + nn*.62 + la*u*.20), uni(-Y + nn*.12 - la*u*.26), nn, L, .066, .030, c0, c1, riz=.12, fase=i*1.1 + j, jit_p=.035)
def pelaje_cadera(m):
    az = random.Random(171); m.en('Cadera')
    for j, (y, n, L) in enumerate(((.812, 13, .185), (.738, 14, .185), (.668, 12, .145))):
        for i in range(n):
            g = 360*(i + (.5 if j % 2 else 0))/n + az.uniform(-3, 3); a = frente(g); p, nn = en_cad(g, y); de = min(1, max(0, (56 - a)/24)); c0, c1 = (COSTADO if a < 120 else LOMO)[(i*2 + j) % 3]
            if a < 40: c0, c1 = D3, mz(D1, C1, .4)
            onda(m, p - nn*.022, uni(-Y*.66 + nn*(.62 - .24*de)), uni(-Y + nn*(.22 - .16*de)), nn, L*(1 - .28*de)*az.uniform(.94, 1.06), .072, .030 - .008*de, c0, c1, riz=.11, fase=j*1.7 + i*.4, jit_p=.04)
def hombro_peludo(m, sg):
    l = 'D' if sg > 0 else 'I'; az = random.Random(190 + sg); H = HOMBRO*V(sg, 1, 1); ex = uni(V(sg, .30, 0)); ey = uni(np.cross(Z, ex)*sg); c = H + V(-sg*.004, -.004, 0); perf = [(-.090, .104), (-.026, .117), (.032, .112), (.078, .086), (.106, .052), (.118, .016)]
    R = lambda h: float(np.interp(h, [a for a, _ in perf], [b for _, b in perf])); f = superficie(lambda t, h: c + (ex*math.cos(math.radians(t)) + Z*math.sin(math.radians(t))*1.04)*R(h) + ey*h, lambda t, h: c + ey*h); m.pieza('Hombrera' + l, H, 'Hombro' + l)
    m.loft([np.array([c + (ex*math.cos(2*math.pi*(i + .5)/14) + Z*math.sin(2*math.pi*(i + .5)/14)*1.04)*r + ey*h for i in range(14)]) for h, r in perf], D3, jit=.05)
    for j, (h, n, L, w) in enumerate(((.088, 5, .165, .058), (.036, 8, .185, .062), (-.026, 8, .185, .062))):
        for i in range(n):
            t = 360*(i + (.5 if j % 2 else 0))/n + az.uniform(-5, 5)
            if math.cos(math.radians(t)) < -.45: continue
            p, nn = f(t, h); dn = uni(f(t, h - .02)[0] - p); a, b = COSTADO[(i*2 + j) % 3]; onda(m, p - nn*.020, nn*.62 + dn*.70, -Y*.9 + dn*.5 + nn*.18, nn, L*az.uniform(.92, 1.08), w, .027, a, b, riz=.12, fase=j*1.7 + i*.5, jit_p=.04)
def sucio(t, a, b):
    """Los guantes de tierra: del crema al café hacia la punta. No es su color."""
    k = suave((t - .50)/.50); return mz(a, T_2, k*.84), mz(b, T_1, k*.80)
def pelaje_brazo(m, sg, desde=0.0, codo=True, ante=1.0, corto=False):
    l = 'D' if sg > 0 else 'I'; az = random.Random(160 + sg); H, C, W = (q*V(sg, 1, 1) for q in (HOMBRO, CODO, MUNECA)); d, e = uni(C - H), uni(W - C); at = uni(V(sg*.10, 0, -1)); fb = alrededor(H, C, at, lambda g, t: RB(t)*.97); fa = alrededor(C, W, at, lambda g, t: RA(t)*.97); tb = lambda u: ((D2, C1), (D3, C0)) if math.cos(math.radians(u)) > .55 else None
    m.en('Brazo' + l)
    for j, (t, n, L) in enumerate(((.10, 8, .165), (.36, 8, .160), (.62, 8, .150), (.86, 8, .135))):
        if desde <= t: G.vuelta(m, fb, d, t, n, L, .052, COSTADO, az, corre=.5*(j % 2), fase=j*1.6, tinte=tb, riz=.10)
    if codo:
        for k, (g, t, L) in enumerate(((-30, .60, .19), (0, .66, .23), (30, .60, .19), (-18, .86, .24), (16, .90, .25), (0, 1.0, .25))): o, n = fb(g, t); onda(m, o - n*.016, uni(n*.85 + d*.35), uni(n*.34 - Y*.95 + d*.12), n, L*az.uniform(.94, 1.06), .044, .022, C3, C0, riz=.13, fase=k*1.3)
    m.en('Antebrazo' + l)
    for j, (t, n, L) in enumerate(((-.06, 8, .140), (.16, 8, .136), (.38, 8, .128), (.60, 8, .118), (.80, 8, .104))):
        if t > ante: continue
        k = max(0, t*1.4 - .3); G.vuelta(m, fa, e, t, n, L, .045, tuple(sucio(t, mz(a, C3, k), mz(b, C0, k)) for a, b in COSTADO), az, corre=.5*(j % 2), fase=j*1.6, abre=.50, cae=.18, g=.019, riz=.09, tinte=lambda u: ((C3, C0), (C2, C0)) if math.cos(math.radians(u)) > .55 and t < .55 else None)
    for k, (g, t, L) in enumerate(((-22, .10, .20), (18, .14, .21), (0, .28, .21), (-18, .42, .19), (16, .46, .18), (0, .60, .16))):
        if t < ante and (codo or t > .2) and not (corto and t < .5): o, n = fa(g, t); onda(m, o - n*.014, uni(n*.85 + e*.35), uni(n*.40 - Y*.85 + e*.35), n, L*az.uniform(.94, 1.06), .038, .020, C3 if k % 2 else C2, C0, riz=.13, fase=k*1.3)
def pelaje_pierna(m, sg, arriba=True, abajo=True):
    l = 'D' if sg > 0 else 'I'; az = random.Random(175 + sg); H, R, K = (q*V(sg, 1, 1) for q in (INGLE, RODILLA, TOBILLO)); d, e = uni(R - H), uni(K - R); at = uni(V(sg*.12, 0, -1)); co = lambda u: math.cos(math.radians(u)); fm = alrededor(H, R, at, lambda g, t: RM(t)*.98); fc = alrededor(R, K, at, lambda g, t: RC(t)*.98); inte = lambda u: (at*co(u) + np.cross(d, at)*math.sin(math.radians(u)))[0]*sg < -.72
    if arriba:
        m.en('Muslo' + l)
        for j, (t, n, L) in enumerate(((.05, 10, .195), (.30, 10, .195), (.55, 10, .180), (.78, 9, .160), (.96, 9, .130))): G.vuelta(m, fm, d, t, n, L, .068, COSTADO, az, corre=.5*(j % 2), fase=j*1.6, sin=inte if t < .3 else None, g=.028, riz=.11, tinte=lambda u: ((D3, C1), (C3, C0)) if co(u) > .5 else None)
        for k, (g, t, L) in enumerate(((-36, .12, .26), (0, .16, .29), (36, .12, .26), (-18, .34, .30), (20, .36, .30), (0, .56, .29), (-34, .56, .24), (34, .56, .24), (0, .80, .22))): o, n = fm(g, t); onda(m, o - n*.020, uni(n*.95 + d*.25), uni(n*.42 - Y*.95), n, L*az.uniform(.94, 1.06), .056, .028, C3 if k % 2 else D3, C0, riz=.13, fase=k*1.3)
    if abajo:
        m.en('Canilla' + l)
        for j, (t, n, L) in enumerate(((.02, 9, .145), (.26, 9, .140), (.50, 9, .130), (.74, 9, .115))): k = max(0, t*1.3 - .30); G.vuelta(m, fc, e, t, n, L, .052, tuple(sucio(t*.95, mz(a, C3, k), mz(b, C0, k)) for a, b in COSTADO), az, corre=.5*(j % 2), fase=j*1.6, abre=.50, cae=.18, g=.021, riz=.09)
def pelaje_pata(m, sg):
    l = 'D' if sg > 0 else 'I'; x = TOBILLO[0]*sg; az = random.Random(185 + sg); m.en('Pie' + l)
    for j, z in enumerate((-.084, -.024, .034, .090)):
        for i in range(7): t = math.radians((i - 3)*30 + (9 if j % 2 else 0)); d = V(math.sin(t), math.cos(t), 0); a, b = sucio(.55 + .16*j + az.uniform(-.1, .1), C2 if (i + j) % 2 else C1, C0); m.mechon(V(x, .080, z) + V(d[0]*.112, d[1]*.068, 0), uni(d*.30 + Z - Y*.06), .116 - .020*(j == 3), .042, .016, a, b, arriba=d, dobla=-d*.26, quilla=.4, perfil=CORTO)
    for i in range(10): t = math.radians(80 + 200*(i + .5)/10); d = V(math.sin(t), 0, math.cos(t)); onda(m, V(x, .180, -.034) + d*.078, uni(d*.7 - Y*.55), uni(d*.50 - Y), d, .150*az.uniform(.9, 1.1), .042, .018, C2 if i % 2 else C3, C0, riz=.12, fase=i)
    bola(m, V(x + sg*.003, .016, .050), (.074, .016, .055), PAD, 'Piel', n=11, jit=.04)

def cola(m, pts, viento=V(0, 0, 0), cae=1.0, k=1.0):
    """El plumero: la lleva en alto, y las plumas se abren hacia atrás y hacia los lados."""
    m.pieza('Cola', (0, 0, 0)); az = random.Random(131); P = [np.asarray(q, float) for q in pts]; L = [0]
    for a, b in zip(P[:-1], P[1:]): L.append(L[-1] + np.linalg.norm(b - a))
    cl = [(l/L[-1], q) for l, q in zip(L, P)]; K = 17; X_ = [curva(cl, i/K) for i in range(K + 1)]; rr = lambda u: k*float(np.interp(u, (0, .12, .35, .65, .88, 1), (.084, .088, .080, .066, .046, .022))); vi = np.asarray(viento, float); M = []; cen = np.mean(P, 0) + V(-.06, .10, .22)
    for i, x in enumerate(X_): d = uni(X_[min(K, i + 1)] - X_[max(0, i - 1)]); f = x - cen; f = uni(f - d*np.dot(f, d)); M.append((x, d, f, np.cross(d, f)))                                                   # f: hacia afuera de la curva
    m.loft([ovalo(x, S, o, rr(i/K), rr(i/K), n=11, p=2.1, fase=.5) for i, (x, d, o, S) in enumerate(M)], D3, jit=.05)
    for i in range(K):                                                                                                  # por adentro de la curva, pelo corto peinado hacia la punta
        x, d, o, S = M[i]; u = i/K; r = rr(u); n = 9
        for q in range(n):
            t = 2*math.pi*(q + (.5 if i % 2 else 0))/n; e = o*math.cos(t) + S*math.sin(t)
            if math.cos(t) > .45 and u > .10: continue
            a, b = ((D4, D1), (D3, D1), (D4, D2))[(q*2 + i) % 3]; onda(m, x + e*r*.70 - d*.02, uni(d*.80 + e*.45), uni(d + e*.10), e, k*float(np.interp(u, (0, .3, 1), (.140, .165, .160)))*az.uniform(.92, 1.08), .046, .019, a, b, riz=.09, fase=i*1.3, jit_p=.04)
    for i in range(1, K + 1):                                                                                           # las plumas
        x, d, o, S = M[i]; u = i/K; r = rr(u); la = k*float(np.interp(u, (.05, .20, .45, .75, 1), (.150, .290, .400, .420, .330)))
        for q in range(7 - i % 2):
            g = -84 + 168*(q + (0 if i % 2 else .0))/(6 - i % 2) + az.uniform(-5, 5); t = math.radians(g); e = o*math.cos(t) + S*math.sin(t); a, b = (_s(D3, D0), (D1, C0), _s(D3, C1), (D2, D0))[(q*3 + i) % 4] if abs(g) < 60 else (_s(D3, C1), _s(D3, D0))[(q + i) % 2]
            onda(m, x + e*r*.55, uni(e*.95 + d*.50), uni(e*.62 + d*(.70 + .25*u) - Y*.42*cae + vi*.5), uni(S*(1 if math.sin(t) >= 0 else -1) + e*.4 + d*.1), la*(1 - .30*abs(g)/84)*az.uniform(.90, 1.10), .052, .022, a, b, riz=.12, fase=i*.9 + q*.3, jit_p=.04)
    x, d, o, S = M[-1]
    for j, (a, b) in enumerate(((1, 0), (.3, 1), (-.8, .6), (-.8, -.6), (.3, -1), (0, 0), (.7, .7), (.7, -.7))): onda(m, x + (S*a + o*b)*.014 - d*.03, uni(d + (S*a + o*b)*.40), uni(d*.8 + (S*a + o*b)*.40 - Y*.30*cae + vi*.4), S*a + o*b + Z*.01, .30*k*az.uniform(.9, 1.1), .044, .021, D2 if j % 2 else D1, C0, riz=.14, fase=j)

for _k in 'cabeza ceja oreja pelusa copete gorguera pelaje_torso pelaje_cadera hombro_peludo pelaje_brazo pelaje_pierna pelaje_pata cola CRANEO'.split(): setattr(G, _k, globals()[_k])
def cuerpo(m):
    m.pieza(NOMBRE, (0, 0, 0)); pi = lambda u, k, c, n: C2 if frente(math.degrees(math.atan2(c[0], c[2] - .008))) < ancho(c[1]) - 4 else D3
    m.pieza('Cadera', (0, .735, -.012), NOMBRE); anillos(CADERA, m, pi, jit=.04); m.pieza('Torso', (0, .858, -.004), 'Cadera'); anillos([q for q in TRONCO if q[0] < 1.14], m, pi, jit=.04); m.pieza('Pecho', (0, 1.080, .010), 'Torso'); anillos([q for q in TRONCO if q[0] > 1.08], m, pi, jit=.04)
def brazo(m, sg):
    l = 'D' if sg > 0 else 'I'; H, C, W = (q*V(sg, 1, 1) for q in (HOMBRO, CODO, MUNECA)); d, e = uni(C - H), uni(W - C); dentro = lambda n: float(np.dot(n, V(-sg*.7, 0, -.6)))
    m.pieza('Hombro' + l, (sg*.125, 1.232, .000), 'Torso'); m.loft([ovalo(V(sg*x, y, z), Y, Z, a, b, n=12, fase=.5) for x, y, z, a, b in ((.135, 1.200, .000, .082, .108), (.232, 1.210, .000, .104, .118), (.318, 1.208, -.006, .108, .114), (.378, 1.178, -.012, .074, .082))], lambda u, k, c, n: mz(D3, D1, .5 + .4*n[1]), jit=.04)
    m.pieza('Brazo' + l, H, 'Hombro' + l); m.hueso(H - d*.02, C + d*.012, [(t, RB(t), RB(t)*1.03, RB(t)) for t in (0, .12, .40, .70, .92, 1)], lambda u, k, c, n: mz(D3, D1, .5 + .5*n[1]) if dentro(n) < .5 else C2, n=13, jit=.04)
    m.pieza('Antebrazo' + l, C, 'Brazo' + l); m.hueso(C - e*.02, W + e*.010, [(t, RA(t), RA(t)*1.03, RA(t)) for t in (0, .10, .34, .66, .90, 1)], lambda u, k, c, n: sucio(u, mz(mz(D3, D1, .5 + .5*n[1]), C1, max(0, u*1.5 - .6)), C1)[0], n=13, jit=.04)
    G.C0, G.C1, G.C2 = sucio(1.0, C0, C0)[1], sucio(.95, C1, C1)[1], sucio(1.0, C2, C2)[0]                                # las manos salen con el guante de tierra puesto
    try: G.mano(m, sg, W, e)
    finally: G.C0, G.C1, G.C2 = C0, C1, C2
def pierna(m, sg, calzada=False):
    G.pata_limpia = getattr(G, 'pata_limpia', G.pata)
    def pata(m, sg, l, K):
        if calzada: m.pieza('Pie' + l, K, 'Canilla' + l); return                                                       # con botas no asoman los dedos
        G.C0, G.C1, G.C2 = sucio(.98, C0, C0)[1], sucio(.90, C1, C1)[1], sucio(1.0, C2, C2)[0]
        try: G.pata_limpia(m, sg, l, K)
        finally: G.C0, G.C1, G.C2 = C0, C1, C2
    G.pata = pata; G.pierna(m, sg)

# ------------------------------------------------------------------------------ en su pose
from bipedo import posturas
from raton_ladron_huesos import pie, mano as man
BASE = dict(cadera=(0, -.018, 0), giro=(1, 0, 0), torso=(0, 0, 0), cabeza=(0, 0, 0), boca=0, parpadoD=.10, parpadoI=.10, cenoD=-4, cenoI=-4, respira=.4, pieD=pie(-.030, 0, .010, 0, 10), pieI=pie(.030, 0, -.010, 0, -12), manoD=man((.515, .735, .135), (-.3, .3, .9), (.14, -.98, .15), .30), manoI=man((-.515, .735, .135), (.3, .3, .9), (-.14, -.98, .15), .30))
con, mas, claves = posturas(BASE, {}); G.con, G.mas, G.claves, G.BASE = con, mas, claves, BASE

def armar(m, traje=None):
    """El cuerpo y lo que lleva puesto. Sin traje queda solo ella, con todo su pelo."""
    for d in (EJES_MANO, EJE_OJO): d.clear()
    cuerpo(m); cabeza(m); e = GESTO.get('estilo', ESTILO); G.PARPADO = O.baja(O.OJOS[e])
    for f in (oreja, lambda m, s: ojo(m, s, e), lambda m, s: ceja(m, s, O.OJOS[e]['ceja'])):
        for s in (1, -1): f(m, s)
    if GESTO.get('ojos') == 'feliz': [ojos_cerrados(m, s, e) for s in (1, -1)]
    pelusa(m); [brazo(m, s) for s in (1, -1)]; [pierna(m, s, traje == 'rastreador') for s in (1, -1)]
    if traje is None: copete(m); pelaje_torso(m); pelaje_cadera(m); [(hombro_peludo(m, s), pelaje_brazo(m, s), pelaje_pierna(m, s), pelaje_pata(m, s)) for s in (1, -1)]
    else: import golden_retriever_hembra_ropa as R; R.vestir(m, traje)

QUIETA = dict(giro=(0, 0, 0), torso=(-2, 0, 2), cabeza=(-2, 0, -5), cadera=(.010, -.018, 0))
def sola():
    """Sin nada puesto: solo ella."""
    return dict(p=con(**QUIETA), viento=V(.04, 0, -.05))
POSES = dict(sola=sola)

def construir(pose='sola', luz=90, sin=()):
    d = pose if isinstance(pose, dict) else (POSES.get(pose) or __import__('golden_retriever_hembra_poses').POSES[pose])(); GESTO.clear(); GESTO.update(d.get('gesto', {})); m = Modelo(NOMBRE, 5); materiales(m); t = d.get('traje')
    if t is not None: import golden_retriever_hembra_ropa as R; R.pal(d.get('rareza', 'superior'), t)
    armar(m, t); E = Pose(m, d['p']); vi = d.get('viento', V(0, 0, 0)); gorguera(m, E, vi, t is not None, d.get('gorguera', 1.0))
    if 'cola' not in sin: cola(m, [E.mundo('Cadera', q) for q in COLA] if d.get('cola') is None else d['cola'], vi, **d.get('op_cola', {}))
    if t is not None: import golden_retriever_hembra_ropa as R; R.telas(m, E, t, d)
    for f in d.get('extra', ()): f(m, E)
    if luz: m.hornear_luz(sin_mats=LUCES + ('GemaE', 'Vela', 'Sana', 'Polen', 'Tinta'), dirs=luz)
    m.pose = E; return m

if __name__ == '__main__':
    import golden_retriever_hembra as H
    sal = next(a for a in sys.argv[1:] if not a.startswith('--')); op = {a[2:].split('=')[0]: a.split('=')[1] if '=' in a else '1' for a in sys.argv[1:] if a.startswith('--')}
    m = H.construir(op.get('pose', 'sola'), int(op.get('luz', 90)), tuple(op.get('sin', '').split(','))); print(m.escribir(sal))
