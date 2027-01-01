"""Labrador, corazón de luna: diseño en 3D, hecho desde cero, del que se comió un pedazo de la luna. No necesita Godot ni nada fuera de numpy.

Quién es: siempre tiene hambre. Una noche se subió al cerro más alto, le dio un mordisco a la luna, y desde entonces hace magia. No es malo: es goloso. Todo lo que tiene está
mordido: la luna, el sombrero, el libro, el báculo, la culata. Su secreto: no se la comió entera. Guardó un pedazo, por si alguien más tenía hambre.

La raza, para que se reconozca: cabeza ancha con el escalón marcado entre la frente y el hocico, hocico cuadrado y hondo, orejas cortas en triángulo que nacen atrás y caen pegadas
a la mejilla, cuello de toro, pecho de barril, pelo corto y tupido, manos y patas grandes (con membrana) y la cola de nutria: gruesa en la raíz, redonda y sin flecos.
Es el más macizo de los tres: 2,3 bloques, entre el Golden (2,1) y el Husky (2,5).

  python3 herramientas/labrador_luna.py salida.glb [--pose=solo] [--luz=90]

Se arma ya en su pose. Mira hacia +Z; D es +X (su izquierda) e I es -X (su derecha, la del arma). La ropa está en labrador_luna_ropa.py y las posturas en labrador_luna_poses.py.

De golden_retriever.py se usan solo las herramientas, en una copia privada (G): cómo se pide una mano en el mango, cómo se dobla el cuerpo, cómo se arma una mano. Las medidas, la
cara, las orejas, el pelo corto, las patas y la cola son suyas. El Labrador que está hoy en el juego (labrador_*.py) no se toca.
"""
import importlib.util, math, os, random, sys
import numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI)

def copia(archivo, **en_lugar_de):
    """Una copia privada de <archivo>.py. en_lugar_de: qué módulo recibe cuando importa cada nombre."""
    n = archivo + '_del_labrador'; sp = importlib.util.spec_from_file_location(n, os.path.join(AQUI, archivo + '.py')); q = importlib.util.module_from_spec(sp); antes = {k: sys.modules.get(k) for k in en_lugar_de}; sys.modules.update(en_lugar_de); sys.modules[n] = q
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

NOMBRE = G.NOMBRE = 'Labrador'
# ------------------------------------------------------------------------------ los tres pelajes de la raza
PELAJES = dict(
 chocolate=dict(D=('#c88f5f', '#a46e46', '#815033', '#663b26', '#4f2b1b', '#3b1f13', '#27130b'), C=('#e2b98c', '#c69466', '#a06f46', '#774c2e'), U=('#7d4a3c', '#48261f', '#1d0e0b')),
 amarillo=dict(D=('#fffaea', '#fbecc9', '#f2d9a6', '#e2bf84', '#c69f63', '#9c7644', '#6e4f2c'), C=('#fffdf5', '#fff3da', '#f4dfb6', '#d8b986'), U=('#4c3a36', '#241a19', '#0f0a0a')),
 negro=dict(D=('#8b91ab', '#616882', '#444a60', '#31364a', '#232737', '#181b28', '#0e1018'), C=('#a4aac2', '#767d98', '#525971', '#383d50'), U=('#43465a', '#1a1b25', '#08080c')))
BOCA, LENGUA, LENGUA2, ENCIA, ROSA, ROSA2 = c_('#4a1420', '#ff8b98', '#dc5a70', '#7c3f48', '#e8a792', '#b97764'); PAD, PAD2 = c_('#3b231c', '#5e3c30')
def pelaje(n='chocolate'):
    """Cambia los colores del pelo: chocolate (el suyo), amarillo o negro."""
    g = globals(); q = PELAJES[n]; g['PELAJE'] = n
    for i, x in enumerate(c_(*q['D'])): g[f'D{i}'] = x
    for i, x in enumerate(c_(*q['C'])): g[f'C{i}'] = x
    for i, x in enumerate(c_(*q['U'])): g[f'U{i}'] = x
    for k in ('BOCA', 'LENGUA', 'LENGUA2', 'ENCIA', 'ROSA', 'ROSA2', 'PAD', 'PAD2', 'U0', 'U1', 'U2', *(f'D{i}' for i in range(7)), *(f'C{i}' for i in range(4))): setattr(G, k, g[k])
    g['LOMO'], g['COSTADO'], g['PECHO'] = ((D5, D4), (D6, D4), (D5, D3)), ((D4, D3), (D5, D3), (D4, D2)), ((D4, D2), (D3, D2), (D4, D1))
pelaje()
G.LUCES = LUCES = G.LUCES + ('Luna', 'Luna2', 'Morado', 'Espiritu')

# ------------------------------------------------------------------------------ medidas: pecho de barril, cuello de toro, cintura firme, patas fuertes
#          y      z     lado  adelante atrás
TRONCO = [(1.105, -.012, .300, .252, .240), (1.180, -.004, .302, .272, .232), (1.275, .008, .330, .316, .236), (1.380, .020, .372, .352, .254), (1.490, .028, .412, .366, .278), (1.595, .028, .446, .354, .294), (1.690, .018, .438, .312, .294), (1.775, .012, .368, .258, .268), (1.850, .022, .290, .218, .228), (1.915, .036, .240, .200, .202)]
CADERA = [(0.850, -.012, .140, .140, .150), (0.910, -.014, .262, .226, .256), (0.990, -.016, .318, .264, .302), (1.065, -.014, .318, .264, .284), (1.120, -.012, .306, .258, .252), (1.185, -.006, .284, .240, .216)]
P_T, P_C = tabla(TRONCO), tabla(CADERA)
en_torso = superficie(lambda g, y: P_T(g, y), lambda g, y: P_T.eje(y)); en_cad = superficie(lambda g, y: P_C(g, y), lambda g, y: P_C.eje(y))
CINTURA = (1.118, 1.182)                                                                                              # entre estas dos alturas la ropa pasa de la cadera al torso
HOMBRO, CODO, MUNECA = V(.508, 1.690, -.010), V(.694, 1.352, -.066), V(.790, 1.020, .096)
INGLE, RODILLA, TOBILLO, PLANTA = V(.182, 1.010, -.014), V(.250, .606, .066), V(.272, .205, -.050), V(.280, .050, .135)
KM = 1.32
RB = lambda t: float(np.interp(t, (-.05, .12, .28, .46, .70, .92, 1.05), (.142, .164, .176, .168, .136, .114, .110)))      # el bíceps
RA = lambda t: float(np.interp(t, (-.05, .10, .26, .46, .70, .90, 1.02), (.114, .138, .149, .138, .110, .092, .090)))
RM = lambda t: float(np.interp(t, (-.08, .10, .30, .52, .74, .92, 1.05), (.150, .196, .212, .192, .154, .130, .122)))
RC = lambda t: float(np.interp(t, (-.05, .10, .30, .52, .74, .92, 1.04), (.118, .139, .144, .124, .104, .096, .098)))
def ancho(y): return 48.0
HC = V(0, 2.125, .170); TC = V(0, .000, .008)
def h_(x, y, z): return HC + V(x, y, z)
COLA = [(0, 1.040, -.250), (.030, .985, -.420), (.140, .955, -.580), (.320, .985, -.680), (.500, 1.090, -.690), (.640, 1.240, -.640)]      # recta y alegre: gruesa en la raíz y sin flecos
for _k in 'TRONCO CADERA P_T P_C en_torso en_cad HOMBRO CODO MUNECA INGLE RODILLA TOBILLO PLANTA KM RB RA RM RC ancho HC TC h_ COLA'.split(): setattr(G, _k, globals()[_k])
GESTO, EJES_MANO, EJE_OJO, AGARRE, Pose, ase, baston_en = G.GESTO, G.EJES_MANO, G.EJE_OJO, G.AGARRE, G.Pose, G.ase, G.baston_en

def piel(n, k=0.0, y=0.0): return mz(D5, D2, min(1, max(0, .40 + .26*n[1] + .30*n[2] + k)))
def materiales(m):
    G.materiales(m)
    m.material('Luna', (.20, .20, .15), emis=(.72, .92, .50), fuerza=1.0, rug=.7); m.material('Luna2', (.10, .16, .09), emis=(.26, .62, .26), fuerza=.95, rug=.7)
    m.material('Morado', (.10, .05, .17), emis=(.44, .14, .95), fuerza=1.0, rug=.5); m.material('Espiritu', (.34, .44, .50), emis=(.16, .44, .58), fuerza=.95, rug=.5)

# ------------------------------------------------------------------------------ el pelo corto: tupido y pegado. Poco contraste y largos disparejos, o parece un pescado
LISO = ((0, .20), (.20, .80), (.50, 1.0), (.80, .62), (1, 0))
def pelito(m, p, d0, d1, n, L, w, g, c0, c1, riz=.02, fase=0.0):
    """Un pelo suelto, finito y acostado, apenas más claro o más oscuro que la piel de abajo."""
    n = uni(n); t = uni(d1); t = uni(t - n*np.dot(t, n)); onda(m, p + n*.0010, uni(t + n*.03), uni(t - n*.16), n, L*.62, w*.21, .0062, mz(c0, c1, .35), c1, riz=riz, fase=fase, perfil=LISO, quilla=.3, jit_p=.05)
def manojo(m, p, d0, d1, n, L, w, g, c0, c1, riz=.03, fase=0.0): onda(m, p - n*g*.55, d0, d1, n, L, w, g, c0, c1, riz=riz, fase=fase, perfil=((0, .40), (.20, .90), (.45, 1.0), (.72, .66), (1, 0)), quilla=.35, jit_p=.04)
def elige(az, cols): r = az.random(); return cols[0] if r < .52 else cols[1] if r < .80 else cols[2]
def vuelta(m, f, d, t, n, L, w, tinte, az, g=.013, abre=.20, cae=.03, sin=None):
    for i in range(n):
        u = 360*(i + az.uniform(-.30, .30))/n + t*137
        if sin and sin(u): continue
        p, e = f(u, t + az.uniform(-.035, .035)); a, b = elige(az, tinte(u)); pelito(m, p, uni(d + e*abre), uni(d + e*cae), e, L*az.uniform(.72, 1.22), w*az.uniform(.85, 1.15), g, a, b, fase=i*.4)

# ------------------------------------------------------------------------------ cabeza
#          z      y     lado  arriba abajo
CRANEO = [(-.300, .010, .100, .096, .092), (-.264, .014, .216, .174, .172), (-.176, .022, .312, .240, .242), (-.056, .030, .354, .266, .272), (.056, .028, .356, .264, .280), (.144, .012, .334, .246, .272), (.206, -.014, .288, .208, .248), (.250, -.046, .220, .150, .204), (.280, -.068, .146, .092, .136)]
CANO = ((.140, -.066, .224, .128, .130), (.235, -.086, .212, .120, .116), (.335, -.100, .198, .112, .102), (.430, -.108, .184, .102, .090), (.505, -.112, .164, .088, .078), (.550, -.114, .130, .068, .060), (.572, -.114, .078, .042, .036))
ABRE = lambda: GESTO.get('boca', 'cerrada') == 'abierta'
def en_cara(m, az, el, piezas=('Cabeza',)):
    a, e = math.radians(az), math.radians(el); d = V(math.sin(a)*math.cos(e), math.sin(e), math.cos(a)*math.cos(e)); return m.pegar(list(piezas), [HC + TC + d*1.4], [-d])[0]
def claro(q):
    """Cuánto de claro hay en ese punto de la cara: el hocico, el mentón y un velo alrededor de los ojos."""
    x, y, z = q; ho = suave((z - .262 + .50*max(0, -y - .05))/.13); me = suave((-.130 - y - .12*abs(x))/.12)*suave((z + .02)/.16); oj = .55*gau(abs(x), .150, .085)*gau(y, .060, .075)*suave((z - .10)/.10); return min(1.0, .92*ho + .55*me + oj)
def tono(q, n, k=0.0): return mz(mz(D5, D2, min(1, max(0, .40 + .44*n[1] + .30*q[2] + k))), mz(C3, C0, min(1, max(0, .40 + .50*n[1] + k))), claro(q))
def color_cabeza(u, k, c, n): return tono(c - HC, n)

def cabeza(m):
    m.pieza('Cuello', (0, 1.800, .022), 'Torso'); m.loft([ovalo((0, y, z), X, Z, a, b, c, n=16, fase=.5) for y, z, a, b, c in ((1.690, -.002, .310, .232, .250), (1.790, .018, .278, .222, .236), (1.890, .050, .256, .214, .222), (1.990, .080, .246, .204, .212), (2.070, .100, .240, .196, .204))], lambda u, k, c, n: mz(D5, D2, min(1, max(0, .42 + .30*n[2] + .2*n[1]))), jit=.03)
    m.pieza('Cabeza', (0, 1.915, .080), 'Cuello'); m.loft([ovalo(h_(0, y, z), X, Y, a, b, c, n=36, p=2.20, fase=.5) for z, y, a, b, c in [tuple(curva([(i/(len(CRANEO) - 1), np.array(q)) for i, q in enumerate(CRANEO)], u)) for u in np.linspace(0, 1, 15)]], color_cabeza, jit=.02); ab = ABRE()
    for sg in (1, -1): bola(m, h_(sg*.244, -.084, .070), (.100, .118, .150), lambda u, k, c, n: tono(c - HC, n, .03), 'Pelo', n=14, jit=.02)      # la quijada, de tanto masticar
    m.loft([ovalo(h_(0, y, z), X, Y, a, b, c, n=20, p=2.9, fase=.5) for z, y, a, b, c in CANO], lambda u, k, c, n: tono(c - HC, n) if n[1] > -.62 or not ab else BOCA, jit=.02)      # el hocico, cuadrado
    P = [(0, .098, .198), (0, .046, .246), (0, .020, .316), (0, .006, .412), (0, -.008, .504)]; secs = []               # el puente, ancho; arriba, el escalón de la frente
    for i, (q, w, h) in enumerate(zip(P, (.070, .086, .090, .082, .064), (.016, .026, .022, .020, .016))): a, b = np.array(P[max(0, i - 1)]), np.array(P[min(4, i + 1)]); S, N = marco(uni(b - a), Z + Y*.6); secs.append(ovalo(h_(*q), S, N, w, h, .034, n=12, p=2.5, fase=.5))
    m.loft(secs, lambda u, k, c, n: mz(mz(D4, D2, min(1, max(0, .5 + .4*n[1]))), mz(C2, C1, .5 + .4*n[1]), min(1, max(0, u*1.3 - .35))), jit=.02)
    for sg in (1, -1): belfo(m, sg)
    boca(m); nariz(m)

#        z      x     y      a     b     c
BELFO = ((.118, .200, -.122, .026, .046, .040), (.190, .194, -.138, .054, .080, .068), (.275, .178, -.150, .078, .100, .086), (.365, .154, -.158, .091, .106, .090), (.445, .126, -.158, .096, .102, .086), (.508, .098, -.150, .089, .084, .070), (.550, .072, -.142, .066, .058, .050), (.572, .058, -.136, .030, .026, .024))
def belfo(m, sg):
    """El labio de arriba: lleno, cuadrado y un poco caído adelante. La comisura sube de un lado: siempre parece que hizo algo."""
    m.en('Cabeza'); ab = ABRE(); s = GESTO.get('sonrisa', 1.0)*(1.0 if sg > 0 else .60); in_ = GESTO.get('infla', 0.0); lim = GESTO.get('labio', (-.42, .35))
    m.loft([ovalo(h_(sg*(x + .030*in_*gau(z, .30, .12)), y + .046*s*max(0, (.30 - z)/.18), z), X, Y, a*(1 + .5*in_*gau(z, .30, .13)), b*(1 + .25*in_*gau(z, .30, .13)), c*(1 + .25*in_*gau(z, .30, .13)), n=18, p=2.3, fase=.5) for z, x, y, a, b, c in BELFO], lambda u, k, c, n: mz(C3, C0, min(1, max(0, .44 + .48*n[1] + .12*n[2]))) if not (ab and n[1] < lim[0] and n[0]*sg < lim[1] and c[2] - HC[2] < .54) else (mz(ENCIA, BOCA, .45) if n[1] > -.75 else BOCA), jit=.02)
    for i, (z, dy) in enumerate(((.490, .016), (.452, -.026), (.404, .010), (.362, -.032), (.318, .006))):                 # los puntitos del bigote, con un pelo corto
        q = m.pegar(['Cabeza'], [h_(sg*.60, -.140 + dy, z)], [V(-sg, 0, 0)])[0]
        if q: p, n = q; m.gema(p + n*.001, n, .0082, .0030, D5, 'Pelo', n=6, jit_p=0); d = uni(V(sg*1, .00 - .12*(i % 2), -.20)); L = .070 - .007*i; m.tubo([p + d*L*t + V(0, -.12, -.20)*L*t*t for t in np.linspace(0, 1, 5)], [.0028*(1 - t)**.6 + .0004 for t in np.linspace(0, 1, 5)], D6, 'Pelo', n=4, jit=0)

def boca(m):
    """Cerrada y cargada a un lado. Casi siempre se está relamiendo: la lengua le asoma por la comisura."""
    ab = ABRE(); m.en('Cabeza'); s = GESTO.get('sonrisa', 1.0)
    for sg in (1, -1):
        k_ = s*(1.0 if sg > 0 else .60); P = [h_(0, -.158, .578)]
        for z, x, y, a, b, c in [q_ for q_ in BELFO[::-1] if q_[0] > .15]: t = math.radians(np.interp(z, (.20, .28, .36, .44, .54), (mz(-48, 2, k_), mz(-56, -24, k_), mz(-64, -48, k_), -68, -80))); P.append(h_(sg*(x + (a + .002)*math.cos(t)), y + .046*k_*max(0, (.30 - z)/.18) + (c + .002)*math.sin(t), z))
        fin = P[-1]; P += [fin + V(sg*x, y*k_ + (1 - k_)*-.004, z) for x, y, z in ((.012, .028, -.022), (.014, .052, -.040), (.004, .074, -.054))]; m.tubo(P, [.0078, .0080, .0088, .0094, .0098, .0100, .0098, .0092, .0084, .0070, .0034][-len(P):], U2 if PELAJE != 'negro' else c_('#05050a')[0], 'Piel', n=6, jit=.02)
    m.pieza('Mandibula', h_(0, -.150, .090), 'Cabeza')
    m.loft([ovalo(h_(0, y, z), X, Y, a, b, c, n=16, p=2.5, fase=.5) for z, y, a, b, c in ((.030, -.222, .190, .034, .066), (.120, -.232, .182, .034, .070), (.225, -.236, .162, .034, .066), (.330, -.236, .138, .034, .058), (.420, -.230, .110, .034, .050), (.482, -.222, .080, .030, .040), (.512, -.216, .046, .020, .026))], lambda u, k, c, n: BOCA if n[1] > .55 and ab else mz(C3, C1, min(1, max(0, .36 + .3*u - .2*n[1]))), jit=.02)
    if not ab:
        if GESTO.get('relame', 0): relame(m, GESTO['relame'])
        return
    m.en('Cabeza'); bola(m, h_(0, -.160, .130), (.150, .090, .105), BOCA, 'Piel', n=12, jit=.03); dien = lambda p, d, L, r: m.loft([np.array([p + uni(d)*L*t + (marco(d, Z)[0]*math.cos(a) + marco(d, Z)[1]*math.sin(a)*.85)*r*w for a in (2*math.pi*(k + .5)/7 for k in range(7))]) for t, w in ((-.15, .95), (.10, 1.0), (.50, .78), (.82, .36), (1, .04))], c_('#fff8ea')[0], 'Piel', jit=.02, jit_p=.01)
    for sg in (1, -1): dien(h_(sg*.082, -.196, .488), V(sg*.06, -1, .06), .060, .0200); [dien(h_(sg*x, -.190, z), V(0, -1, 0), .032, .0180) for x, z in ((.118, .420), (.134, .352), (.146, .285))]
    m.en('Mandibula'); bor = [(.176, -.204, .080), (.170, -.202, .185), (.148, -.204, .300), (.122, -.204, .392), (.090, -.200, .464), (.044, -.196, .504)]; bor = bor + [(0, -.194, .513)] + [(-x, y, z) for x, y, z in bor[::-1]]; m.tubo([h_(*q) for q in bor], [.0120]*len(bor), U1, 'Piel', n=6, jit=.03)
    for sg in (1, -1): dien(h_(sg*.066, -.204, .456), V(sg*.10, 1, .06), .060, .0190); [dien(h_(sg*x, -.204, z), V(0, 1, .04), .024, .0125) for x, z in ((.016, .490), (.042, .480))]
    antes = G.C0; G.C0 = D5; G.lengua(m, GESTO.get('lengua', 1.0)); G.C0 = antes
def relame(m, k=1.0):
    """La lengua, que se le escapa por la comisura de la sonrisa y sube a limpiarse el bigote."""
    m.pieza('Lengua', h_(.06, -.20, .44), 'Mandibula'); cl = [(0, V(.060, -.222, .470)), (.18, V(.092, -.236, .528)), (.40, V(.134, -.206, .562)), (.64, V(.166, -.136, .548)), (.84, V(.170, -.072, .520)), (1, V(.158, -.034, .506))]; K = 15; S = []; cen = h_(.03, -.13, .40)
    an = lambda t: float(np.interp(t, (0, .2, .5, .78, .93, 1), (.040, .052, .058, .052, .034, .010)))
    for i in range(K):
        t = i/(K - 1)*k; c = h_(*curva(cl, t)); d = uni(curva(cl, min(1, t + .04)) - curva(cl, max(0, t - .04))); N = c - cen; N = uni(N - d*np.dot(N, d)); s = np.cross(N, d); w = an(i/(K - 1)); S.append(np.array([c + s*w*x + N*.024*h for x, h in ((-1, .0), (-.70, .85), (-.25, .95), (0, .55), (.25, .95), (.70, .85), (1, .0), (.6, -.6), (0, -.8), (-.6, -.6))]))
    m.loft(S, lambda u, kk, c, n: mz(LENGUA2, LENGUA, min(1, .30 + .8*u + (.12 if kk in (0, 1, 4, 5) else -.10))) if kk < 6 else LENGUA2, 'Piel', jit=.02)

def nariz(m):
    """Ancha y siempre mojada: con ella encuentra hasta lo que no se perdió."""
    m.pieza('Nariz', h_(0, -.030, .536), 'Cabeza'); hn = lambda x, y, z: h_(x, y, z + .030); per = ((.032, .046), (.068, .038), (.088, .010), (.078, -.020), (.046, -.038), (.015, -.052), (-.015, -.052), (-.046, -.038), (-.078, -.020), (-.088, .010), (-.068, .038), (-.032, .046)); q = lambda z, k, dy=0.0: np.array([hn(x*k, -.034 + y*k + dy, z - .10*max(0, y)*k) for x, y in per])
    m.loft([q(.470, 1.05), q(.520, 1.06), q(.556, .94, .002), q(.576, .62, .006), q(.582, .26, .010)], lambda u, k, c, n: mz(U1, U0, min(1, max(0, .10 + .85*n[1]))), 'Trufa', jit=.03)
    for sg in (1, -1): m.tubo([hn(sg*.028, -.048, .578), hn(sg*.050, -.036, .566), hn(sg*.072, -.018, .538)], [.0090, .0134, .0074], U2, 'Piel', n=6, aplana=.7)
    m.gema(hn(-.032, .000, .566), uni(V(-.25, .75, .62)), .0180, .005, V(1, 1, 1), 'Brillo', n=7, aplana=.5); m.gema(hn(.030, .002, .566), uni(V(.25, .75, .62)), .0080, .003, V(1, 1, 1), 'Brillo', n=6, aplana=.6)
    m.tubo([hn(0, -.082, .566), hn(0, -.116, .560), hn(0, -.158, .556)], [.0088, .0084, .0084], U2, 'Piel', n=5)

# ------------------------------------------------------------------------------ ojos de botón, los que más le gustan a wAr, con un reflejo de miel abajo
G.en_cara = en_cara
O = copia('golden_retriever_ojos', golden_retriever=G)
ESTILO = 'clasico'
O.OJOS['clasico'].update(az=24.0, el=10.0, R=.120, sale=.042, ceja=31.0, fondo=((.110, .046, .012), (.460, .215, .055)))
def ojo(m, sg, e): O.D2, O.D3, O.C1, O.U1 = mz(D2, C1, .25), D4, C1, U2; O.ojo(m, sg, e)
def ceja(m, sg, el):
    """Dos manchitas claras: con ellas pide comida."""
    l = 'D' if sg > 0 else 'I'; p, nn = en_cara(m, sg*21.5, el + 1.0, ('Cabeza', 'Parpado' + l)); p = p + nn*.004; m.pieza('Ceja' + l, p - nn*.15, 'Cabeza'); a = uni(X*sg - nn*np.dot(X*sg, nn)); b = np.cross(nn, a)*sg; b = b if b[1] > 0 else -b; az = random.Random(15 + sg); pe = GESTO.get('pena', -.80)*(1 if sg > 0 else GESTO.get('pena_i', 1.0))
    for i in range(6):
        t = (i - 2.2)/2.8; w = t*.072/.27; ni = uni(nn*math.cos(w) + a*math.sin(w)); ai = uni(a*math.cos(w) - nn*math.sin(w)); q = p + (ni - nn)*.27 + b*(-.006 - .020*t*t - .034*pe*t) + ni*.004
        m.mechon(q, uni(ai*(.86 + .10*t) + b*((.44 - .40*t)*(1 - pe*.6) - .20*pe) + ni*(.05 - .16*max(0, t))), .088*az.uniform(.92, 1.08)*(1 - .16*abs(t)), .025, .017, D3, C1, arriba=ni, dobla=-ni*.40, quilla=.4, perfil=CORTO)

# ------------------------------------------------------------------------------ orejas y pelo de la cabeza
def oreja(m, sg):
    """En triángulo, corta y gruesa: nace atrás, se dobla hacia adelante y cae pegada a la mejilla. Cuando huele comida, se levantan solas."""
    l = 'D' if sg > 0 else 'I'; m.pieza('Oreja' + l, h_(sg*.270, .170, -.050), 'Cabeza'); az = random.Random(33 + sg); al = GESTO.get('alerta', 0.0)*(1 if sg > 0 else GESTO.get('alerta_i', .6))
    A = [(0, V(.232, .176, -.080)), (.12, V(.316, .202, -.040)), (.28, V(.384, .150, .004)), (.50, V(.414, .030, .030)), (.72, V(.410, -.098, .046)), (.90, V(.388, -.190, .058)), (1, V(.370, -.236, .064))]; B = [(0, V(.226, .182, -.080)), (.12, V(.310, .240, -.040)), (.28, V(.404, .236, .014)), (.50, V(.476, .150, .070)), (.72, V(.506, .034, .112)), (.90, V(.508, -.060, .140)), (1, V(.502, -.108, .150))]
    ce = lambda t: h_(*(mz(curva(A, t), curva(B, t), al)*V(sg, 1, 1))); an = lambda t: float(np.interp(t, (0, .10, .26, .42, .62, .80, .92, .98, 1), (.120, .160, .184, .176, .144, .104, .062, .030, .008)))
    def ejes(t):
        d = uni(ce(min(1, t + .03)) - ce(max(0, t - .03))); N = uni(V(sg*.80, .40 - .46*t + .22*al, .58 + .10*al)); N = uni(N - d*np.dot(N, d)); return d, np.cross(d, N), N
    ts = (0, .06, .13, .21, .30, .40, .50, .60, .69, .77, .84, .90, .95, 1.0); K = 13; xs = np.linspace(-1, 1, K); se = []; co = lambda x, t: .05*math.sin(3.1*t)*x                      # el borde de adelante, más curvo que el de atrás
    for t in ts: d, W, N = ejes(t); w = an(t); g = .040*(1 - .35*t); se.append(np.array([ce(t) + W*(w*x + co(x, t)*w) + N*g*(1 - .85*x*x) for x in xs] + [ce(t) + W*(w*x + co(x, t)*w) - N*g*(.42 - .32*x*x) for x in xs[::-1][1:-1]]))
    m.loft(se, lambda u, k, c, n: mz(D6, D3, min(1, max(0, .24 + .46*n[1] + .26*n[2] + .10*u))) if k < 12 else mz(ROSA2, D4, .50) if 13 < k < 21 else D5, jit=.03)
    for j, (u0, L, nn_) in enumerate(((.16, .120, 5), (.28, .125, 6), (.40, .125, 6), (.52, .120, 6), (.64, .112, 5), (.75, .102, 4), (.85, .088, 3))):
        for i in range(nn_): x = ((i + .5 + az.uniform(-.2, .2))/nn_*2 - 1)*.84; d, W, N = ejes(u0); g = .040*(1 - .35*u0); pelito(m, ce(u0) + W*an(u0)*x + N*g*(1 - .85*x*x), uni(d + N*.16), uni(d + N*.0 - W*x*.20), N, L*az.uniform(.78, 1.15), .034, .010, *((D6, D5) if az.random() < .45 else (D5, D4) if az.random() < .7 else (D5, D3)))

def pelusa(m):
    """El pelo corto de la cara, peinado de la nariz hacia atrás. Entre los ojos y el hocico, limpio: ahí se lee la expresión."""
    m.en('Cabeza'); az = random.Random(52); foco = h_(0, -.050, .480); tapa = GESTO.get('_tapa'); Q = []
    for j, e in enumerate((58, 49, 40, 31, 22, 13, 4, -5, -14, -23, -32, -41, -50, -58)):
        for i in range(6): Q.append((58 + 9.5*i + (4.5 if j % 2 else 0) + az.uniform(-2, 2) - (12 if e < -20 else 0) - (8 if e > 45 else 0), e + az.uniform(-2, 2)))
    for sg in (1, -1):
        for (a, e), q in [(z, en_cara(m, sg*z[0], z[1])) for z in Q]:
            if q is None or (tapa and e > 20): continue
            p, n = q; d = p - foco; d = uni(d - n*np.dot(d, n)); f = min(1, claro(p - HC)); c0, c1 = elige(az, ((D4, D3), (D5, D3), (D4, D2))); L = .092*az.uniform(.75, 1.15); r = m.pegar(['Cabeza'], [p + d*L*.8 + n*.30], [-n])[0]; d1 = uni(r[0] + n*.006 - p) if r is not None and np.linalg.norm(r[0] - p) < L*1.4 else d; pelito(m, p, uni(d1 + n*.20), uni(d1 + n*.03), n, L, .027, .010, mz(c0, C3, f), mz(c1, C1, f))

def copete(m, arriba=True):
    """Pelo liso y pegado, peinado hacia atrás. arriba=False: solo la nuca, para cuando lleva algo puesto."""
    m.pieza('Copete', h_(0, .250, .050), 'Cabeza'); az = random.Random(208); F = []; TE = V(0, .02, -.02)
    for j, el in enumerate(range(50, 200, 9)):
        wd = float(np.interp(el, (50, 62, 78, 95, 115, 150, 180, 200), (22, 38, 58, 78, 90, 92, 80, 66))); n = max(3, int(round(wd*2/15)))
        for i in range(n): F.append((((i + .5 + az.uniform(-.25, .25))/n*2 - 1)*wd, el + az.uniform(-3, 3)))
    def rayo(a, el): e = math.radians(el); r = V(math.sin(math.radians(a)), math.cos(math.radians(a))*math.sin(e), math.cos(math.radians(a))*math.cos(e)); return HC + TE + r*1.3, -r
    R_ = [rayo(*q) for q in F]; pega = m.pegar(['Cabeza'], [q[0] for q in R_], [q[1] for q in R_])
    for (a, el), q in zip(F, pega):
        if q is None or (not arriba and el < 138): continue
        p, n = q; e = math.radians(el); d = V(.25*math.sin(math.radians(a)), math.cos(e), -math.sin(e)); d = uni(d - n*np.dot(d, n)); L = float(np.interp(el, (50, 90, 130, 200), (.085, .105, .125, .140)))*az.uniform(.78, 1.15); c0, c1 = elige(az, ((D4, D3), (D5, D3), (D4, D2)) if el < 90 else LOMO); pelito(m, p, uni(d + n*.18), uni(d*(1 if el < 130 else .6) - Y*(0 if el < 130 else .7) + n*.05), n, L, .034, .012, c0, c1)

def gorguera(m, E, viento=V(0, 0, 0), vestido=False, corta=1.0):
    """El cuello de toro: ahí el pelo es más tupido y un poco más largo, y baja en punta hacia el pecho. No es melena."""
    m.pieza('Gorguera', (0, 0, 0)); az = random.Random(229); vi = np.asarray(viento, float)
    for j, (pz, y, z, a, f, b, N, L0) in enumerate((('Pecho', 1.745, .012, .385, .288, .290, 21, .200), ('Cuello', 1.830, .030, .300, .246, .252, 19, .205), ('Cuello', 1.910, .054, .276, .232, .236, 17, .200), ('Cuello', 1.985, .078, .262, .220, .224, 15, .185))):
        for i in range(N):
            g = 360*(i + (.5 if j % 2 else 0) + az.uniform(-.12, .12))/N; d = polar(g); c = math.cos(math.radians(g)); G_ = frente(g); q = E.mundo(pz, V(d[0]*a, y, z + d[2]*(f if c > 0 else b))); D = E.giro(pz, d); u, v = elige(az, PECHO if G_ < 62 else COSTADO if G_ < 118 else LOMO); manojo(m, q - D*.014, uni(-Y + D*.62), uni(-Y + D*.20 + vi*.3), uni(D + Y*.35), L0*(1 + .22*max(0, c))*corta*az.uniform(.86, 1.14), .068, .026, u, v, fase=j*1.7 + i)

# ------------------------------------------------------------------------------ el pelaje, sin nada puesto
def tinte_torso(a): return PECHO if a < 50 else COSTADO if a < 122 else LOMO
def pelaje_torso(m, lim=None, baja=1.120):
    """lim: con ropa abierta, hasta cuántos grados del medio se ve el pecho."""
    az = random.Random(252); pz = lambda y: 'Pecho' if y > 1.45 else 'Torso'; ys = np.arange(1.790, 1.120, -.066)
    for j, y in enumerate(ys):
        n = 25 if y > 1.35 else 22
        for i in range(n): g = 360*(i + (.5 if j % 2 else 0) + az.uniform(-.28, .28))/n; yy = y + az.uniform(-.018, .018); a = frente(g); p, nn = en_torso(g, yy); ve = lim is None or a < lim(yy); c0, c1 = elige(az, tinte_torso(a)); p = p + nn*.004; m.en(pz(yy)); ce = -math.copysign(1, FIB(g))*(.30 if a < 50 else 0); la = np.cross(Y, nn); ve and pelito(m, p, uni(-Y + nn*.26 + la*ce), uni(-Y + nn*.05 + la*ce), nn, .165*az.uniform(.74, 1.2), .050*az.uniform(.85, 1.15), .016, c0, c1, fase=i)
    for j, y in enumerate(np.linspace(1.775, 1.400, 8)):                                                                 # la pechera: pelo más largo que se junta en punta al medio
        lim = mz(46, 7, j/7); n = max(2, int(round(lim*2/10)))
        for i in range(n): g = ((i + .5 + az.uniform(-.15, .15))/n*2 - 1)*lim; p, nn = en_torso(g, y); la = uni(np.cross(Y, nn)); k_ = math.copysign(min(1, abs(g)/20), g); m.en(pz(y)); c0, c1 = elige(az, PECHO); manojo(m, p + nn*(.004 + .012*(j < 6)), uni(-Y*.9 + nn*.42 - la*k_*.30), uni(-Y + nn*.06 - la*k_*.30), nn, .168*az.uniform(.86, 1.14), .052, .018, mz(c0, c1, .3), mz(c1, D1, .18), fase=i + j)
FIB = lambda g: ((g + 180) % 360) - 180
def pelaje_cadera(m):
    az = random.Random(271); m.en('Cadera')
    for j, y in enumerate((1.135, 1.070, 1.005, .940, .895)):
        for i in range(20): g = 360*(i + (.5 if j % 2 else 0) + az.uniform(-.28, .28))/20; a = frente(g); p, nn = en_cad(g, y + az.uniform(-.015, .015)); c0, c1 = elige(az, COSTADO if a < 122 else LOMO); pelito(m, p, uni(-Y + nn*.24), uni(-Y + nn*.05), nn, .150*az.uniform(.75, 1.15)*(.80 if a < 50 else 1), .050, .015, c0, c1)
def hombro_peludo(m, sg):
    l = 'D' if sg > 0 else 'I'; az = random.Random(290 + sg); H = HOMBRO*V(sg, 1, 1); ex = uni(V(sg, .30, 0)); ey = uni(np.cross(Z, ex)*sg); c = H + V(-sg*.004, -.004, 0); perf = [(-.190, .140), (-.100, .174), (-.010, .188), (.064, .170), (.118, .130), (.150, .080), (.164, .026)]
    R = lambda h: float(np.interp(h, [a for a, _ in perf], [b for _, b in perf])); f = superficie(lambda t, h: c + (ex*math.cos(math.radians(t)) + Z*math.sin(math.radians(t))*1.04)*R(h) + ey*h, lambda t, h: c + ey*h); m.pieza('Hombrera' + l, H, 'Hombro' + l)
    m.loft([np.array([c + (ex*math.cos(2*math.pi*(i + .5)/22) + Z*math.sin(2*math.pi*(i + .5)/22)*1.04)*r + ey*h for i in range(22)]) for h, r in [(h_v, R(h_v)) for h_v in np.linspace(-.190, .164, 13)]], lambda u, k, cc, n: piel(n, .04), jit=.022)
    for j, (h, n) in enumerate(((.140, 8), (.095, 12), (.044, 14), (-.010, 15), (-.066, 15), (-.124, 14))):
        for i in range(n):
            t = 360*(i + (.5 if j % 2 else 0) + az.uniform(-.25, .25))/n
            if math.cos(math.radians(t)) < -.50: continue
            p, nn = f(t, h); dn = uni(f(t, h - .02)[0] - p); a, b = elige(az, (PECHO if math.sin(math.radians(t)) > .55 else COSTADO if math.sin(math.radians(t)) > -.5 else LOMO)); pelito(m, p, uni(dn + nn*.26), uni(dn*.8 - Y*.5 + nn*.04), nn, .145*az.uniform(.76, 1.18), .046, .015, a, b)
def trapecio(m, sg):
    """El pelo que baja del cuello al hombro: tapa la unión y le hace la espalda de toro."""
    l = 'D' if sg > 0 else 'I'; az = random.Random(297 + sg); m.en('Hombro' + l)
    for j, x in enumerate((.160, .240, .330, .430)):
        for i, t in enumerate(np.linspace(-84, 84, 8)):
            t = math.radians(t + (11 if j % 2 else 0) - 5); c = V(sg*x, 1.716 - .10*max(0, x - .38), .000); n = V(0, math.cos(t), math.sin(t)); p = c + V(0, n[1]*.146, n[2]*.182); a, b = elige(az, PECHO if n[2] > .60 else COSTADO if n[2] > -.3 else LOMO); manojo(m, p - n*.004, uni(n*.24 + X*sg), uni(X*sg - Y*(.26 + .4*abs(n[2])) - n*.02), n, .165*az.uniform(.84, 1.16), .058, .014, mz(a, b, .4), b, fase=i)
def pelaje_brazo(m, sg, desde=0.0, codo=True, ante=1.0):
    l = 'D' if sg > 0 else 'I'; az = random.Random(260 + sg); H, C, W = (q*V(sg, 1, 1) for q in (HOMBRO, CODO, MUNECA)); d, e = uni(C - H), uni(W - C); at = uni(V(sg, .15, -.10)); fb = alrededor(H, C, at, lambda g, t: RB(t)*1.01); fa = alrededor(C, W, at, lambda g, t: RA(t)*1.01); ti = lambda u: LOMO if frente(u) < 50 else COSTADO if frente(u) < 125 else PECHO      # u = 0 mira hacia afuera
    m.en('Brazo' + l)
    for t in np.arange(.06, 1.0, .135):
        if desde <= t: vuelta(m, fb, d, t, 14, .140, .042, ti, az)
    S, N = marco(d, at)                                                                                                 # la punta del codo, para cuando lo dobla
    for j, (te, n, r) in enumerate(((84, 12, .112), (58, 10, .118), (32, 7, .122), (6, 3, .124))):
        for i in range(n if codo else 0):
            a = 2*math.pi*(i + .5*(j % 2))/n + az.uniform(-.1, .1); s = S*math.cos(a) + N*math.sin(a); te_ = math.radians(te); no = d*math.cos(te_) + s*math.sin(te_); tg = d*math.sin(te_) - s*math.cos(te_)
            if no[2] > .62: continue
            a_, b_ = elige(az, LOMO if no @ V(sg, 0, 0) > .35 else COSTADO); manojo(m, C + no*(r - .004) - tg*.045, uni(tg + no*.18), uni(tg - no*.15), no, .125*az.uniform(.85, 1.1), .046, .016, a_, b_)
    m.en('Antebrazo' + l)
    for t in np.arange(-.04, .92, .125):
        if t <= ante: vuelta(m, fa, e, t, 13, .128, .038, ti, az)
def pelaje_pierna(m, sg, arriba=True, abajo=True):
    l = 'D' if sg > 0 else 'I'; az = random.Random(275 + sg); H, R, K = (q*V(sg, 1, 1) for q in (INGLE, RODILLA, TOBILLO)); d, e = uni(R - H), uni(K - R); at = uni(V(sg, 0, -.10)); fm = alrededor(H, R, at, lambda g, t: RM(t)*1.01); fc = alrededor(R, K, at, lambda g, t: RC(t)*1.01); inte = lambda u: math.cos(math.radians(u)) < -.72; ti = lambda u: LOMO if frente(u) < 50 else COSTADO if frente(u) < 130 else PECHO
    if arriba: m.en('Muslo' + l); [vuelta(m, fm, d, t, 16, .150, .050, ti, az, g=.015, sin=inte if t < .3 else None) for t in np.arange(.05, .98, .125)]
    if abajo: m.en('Canilla' + l); [vuelta(m, fc, e, t, 14, .130, .042, ti, az) for t in np.arange(.02, .98, .120)]

DEDOS = ((-.104, .104, .0530, -.26), (-.037, .140, .0580, -.08), (.037, .140, .0580, .08), (.104, .104, .0530, .26))
def pata(m, sg, l, K):
    """Pata de nadador, ancha y redonda, con membrana entre los dedos: los Labradores de verdad la tienen."""
    m.en('Pie' + l) if 'Pie' + l in m.piezas else m.pieza('Pie' + l, K, 'Canilla' + l); x = K[0]; bo = lambda z, y, a, b, q_: ovalo(V(x + sg*.004, y, z), X, Y, a, b, q_, n=16, p=2.5, fase=.5); az = random.Random(66 + sg); co = lambda u, k, c, n: mz(D5, D3, .3) if n[1] < -.7 else mz(D4, mz(D1, D2, .5), min(1, max(0, .40 + .45*n[1] + .15*n[2])))
    m.loft([ovalo(V(x, y, z), X, Z, a, b, n=14, p=2.2, fase=.5) for y, z, a, b in ((.250, -.046, .100, .104), (.180, -.036, .104, .116), (.110, -.014, .114, .134))], co, jit=.03); m.loft([bo(-.160, .074, .068, .052, .064), bo(-.128, .084, .104, .076, .074), bo(-.030, .094, .128, .092, .084), bo(.072, .088, .144, .082, .078), bo(.152, .074, .150, .062, .062)], co, jit=.03)
    g = V(x + sg*.006, .046, .148); m.pieza('Garra' + l, V(g[0], .052, .148), 'Pie' + l)
    for dx, L, r, ab in DEDOS:
        dr = uni(V(ab, 0, 1)); la = uni(np.cross(Y, dr)); b = V(g[0] + dx, .057, .136); q = lambda t, y, w, k: ovalo(b + dr*t*L + Y*y, la, Y, r*w, r*k, r*k*.95, n=12, p=2.2, fase=.5)
        m.loft([q(-.10, .007, .92, .95), q(.20, .015, 1.0, 1.14), q(.55, .010, 1.04, 1.06), q(.82, .000, .94, .90), q(1.0, -.010, .64, .60)], lambda u, k, cc, n: (PAD if .46 < u < .92 else D4) if n[1] < -.6 else mz(mz(D3, D4, .4), mz(D1, D2, .5), .35 + .5*max(0, n[1])), jit=.03)
        m.mechon(b + dr*L*.90 + Y*.004, uni(dr - Y*.24), .056, r*.32, r*.42, U2, U1, arriba=Y, dobla=-Y*.38, quilla=1.0, mat='Piel', perfil=((0, .85), (.25, 1), (.65, .72), (1, .12)), jit_p=.02)
    for (x0, L0, _, a0), (x1, L1, _, a1) in zip(DEDOS[:-1], DEDOS[1:]):
        p0, p1 = V(g[0] + x0 + a0*.09, .048, .136 + L0*.66), V(g[0] + x1 + a1*.09, .048, .136 + L1*.66); q0, q1 = V(g[0] + x0, .060, .130), V(g[0] + x1, .060, .130); me = (p0 + p1)/2 - Z*.018; tela(m, [[(q0, Y), ((q0 + q1)/2, Y), (q1, Y)], [(p0, Y), (me, Y), (p1, Y)]], .010, lambda u, v, c, n: mz(ROSA2, D3, .45), 'Piel', jit=.03)
def pelaje_pata(m, sg):
    l = 'D' if sg > 0 else 'I'; x = TOBILLO[0]*sg; az = random.Random(285 + sg); m.en('Pie' + l); bola(m, V(x + sg*.003, .017, .060), (.088, .018, .064), PAD, 'Piel', n=11, jit=.04)
    for j, z in enumerate((-.096, -.042, .012, .066, .114)):
        for i in range(8): t = math.radians((i - 3.5)*25 + az.uniform(-5, 5)); d = V(math.sin(t), math.cos(t), 0); pelito(m, V(x, .088, z) + V(d[0]*.134, d[1]*.086, 0), uni(d*.16 + Z), uni(Z - Y*.25), d, .104*az.uniform(.8, 1.1), .034, .012, *elige(az, ((D3, D2), (D4, D2), (D3, D1))))

def cola(m, pts, viento=V(0, 0, 0), cae=1.0, k=1.0):
    """La cola de nutria: gruesa en la raíz, redonda, que se afina pareja hasta la punta, con el pelo enrollado alrededor. Ni un fleco. Cuando huele comida, bota floreros."""
    m.pieza('Cola', (0, 0, 0)); az = random.Random(231); P = [np.asarray(q, float) for q in pts]; L = [0]
    for a, b in zip(P[:-1], P[1:]): L.append(L[-1] + np.linalg.norm(b - a))
    cl = [(l/L[-1], q) for l, q in zip(L, P)]; K = 22; X_ = [curva(cl, i/K) for i in range(K + 1)]; rr = lambda u: k*float(np.interp(u, (0, .10, .30, .60, .85, .95, 1), (.128, .134, .126, .100, .068, .046, .018))); M = []
    for i, x in enumerate(X_): d = uni(X_[min(K, i + 1)] - X_[max(0, i - 1)]); ab = -Y - d*np.dot(-Y, d); ab = uni(ab) if np.linalg.norm(ab) > .15 else M[-1][2]; M.append((x, d, ab, np.cross(d, ab)))
    m.loft([ovalo(x, S, o, rr(i/K), rr(i/K), n=16, p=2.1, fase=.5) for i, (x, d, o, S) in enumerate(M)], lambda u, kk, c, n: mz(D5, D3, min(1, max(0, .45 + .45*n[1]))), jit=.03)
    for i in range(K - 1):
        x, d, o, S = M[i]; u = i/K; r = rr(u); n = max(6, int(round(17*r/.128)))
        for q in range(n): t = 2*math.pi*(q + .5*(i % 2) + az.uniform(-.25, .25))/n; e = o*math.cos(t) + S*math.sin(t); gi = np.cross(d, e); a, b = elige(az, LOMO if e[1] > .2 else COSTADO if e[1] > -.5 else PECHO); pelito(m, x + e*r*1.01, uni(d + e*.24 + gi*.40), uni(d + e*.02 + gi*.34), e, .118*az.uniform(.78, 1.15)*(.62 + .38*r/.128), .042*(.55 + .45*r/.128), .015, a, b)

def tramos(T, n): ys = np.linspace(T[0][0], T[-1][0], n); K = [(q[0], np.array(q[1:])) for q in T]; return [(y, *curva(K, y)) for y in ys]
def cuerpo(m):
    co = lambda u, k, c, n: piel(n)
    m.pieza(NOMBRE, (0, 0, 0)); m.pieza('Cadera', (0, 1.045, -.012), NOMBRE); anillos(tramos(CADERA, 9), m, co, n=32, jit=.022); m.pieza('Torso', (0, 1.165, -.004), 'Cadera'); T = tramos(TRONCO, 18); anillos([q for q in T if q[0] < 1.52], m, co, n=34, jit=.022); m.pieza('Pecho', (0, 1.450, .016), 'Torso'); anillos([q for q in T if q[0] > 1.46], m, co, n=34, jit=.022)
def pectorales(m):
    """El pecho de barril, marcado: dos planchas que se juntan al medio."""
    m.en('Pecho')
    for sg in (1, -1): bola(m, V(sg*.168, 1.590, .234), (.214, .150, .112), lambda u, k, c, n: piel(n, .05), 'Pelo', n=18, p=2.3, eje=uni(V(sg*.30, 1, .10)), filas=(-.97, -.82, -.56, -.20, .20, .56, .82, .97), jit=.022)
def brazo(m, sg):
    l = 'D' if sg > 0 else 'I'; H, C, W = (q*V(sg, 1, 1) for q in (HOMBRO, CODO, MUNECA)); d, e = uni(C - H), uni(W - C); co = lambda u, k, c, n: piel(n)
    m.pieza('Hombro' + l, (sg*.195, 1.720, .000), 'Torso'); m.loft([ovalo(V(sg*x, y, z), Y, Z, a, b, n=14, fase=.5) for x, y, z, a, b in ((.170, 1.706, .004, .136, .186), (.320, 1.706, .002, .156, .196), (.490, 1.690, -.008, .162, .182), (.596, 1.644, -.018, .114, .130))], co, jit=.03)
    m.pieza('Brazo' + l, H, 'Hombro' + l); m.hueso(H - d*.02, C + d*.012, [(t, RB(t), RB(t)*1.03, RB(t)) for t in np.linspace(0, 1, 10)], co, n=20, p=2.2, jit=.022)
    m.pieza('Antebrazo' + l, C, 'Brazo' + l); m.hueso(C - e*.02, W + e*.010, [(t, RA(t), RA(t)*1.03, RA(t)) for t in np.linspace(0, 1, 10)], co, n=20, p=2.2, jit=.022)
    antes = [getattr(G, f'C{i}') for i in range(4)]; G.C0, G.C1, G.C2, G.C3 = mz(D1, D2, .55), mz(D2, D3, .45), mz(D3, D4, .3), D4; G.mano(m, sg, W, e); G.C0, G.C1, G.C2, G.C3 = antes
def pierna(m, sg, calzada=False):
    l = 'D' if sg > 0 else 'I'; H, R, K = (q*V(sg, 1, 1) for q in (INGLE, RODILLA, TOBILLO)); d, e = uni(R - H), uni(K - R); co = lambda u, k, c, n: piel(n)
    m.pieza('Muslo' + l, H, 'Cadera'); m.hueso(H - d*.03, R + d*.015, [(t, RM(t), RM(t)*1.02, RM(t)) for t in np.linspace(0, 1, 10)], co, n=22, p=2.2, jit=.022)
    m.pieza('Canilla' + l, R, 'Muslo' + l); m.hueso(R - e*.02, K + e*.01, [(t, RC(t), RC(t)*1.02, RC(t)) for t in np.linspace(0, 1, 10)], co, n=20, p=2.2, jit=.022)
    if calzada: m.pieza('Pie' + l, K, 'Canilla' + l)                                                                     # con botas no asoman los dedos
    else: pata(m, sg, l, K)
for _k in 'cabeza ceja oreja pelusa copete gorguera pelaje_torso pelaje_cadera hombro_peludo pelaje_brazo pelaje_pierna pelaje_pata cola CRANEO pata'.split(): setattr(G, _k, globals()[_k])

# ------------------------------------------------------------------------------ en su pose
from bipedo import posturas
from raton_ladron_huesos import pie, mano as man
BASE = dict(cadera=(0, -.022, 0), giro=(2, 0, 0), torso=(1, 0, 0), cabeza=(0, 0, 0), boca=0, parpadoD=.13, parpadoI=.13, cenoD=0, cenoI=0, respira=.4, pieD=pie(.020, 0, .030, 0, 15), pieI=pie(-.020, 0, -.020, 0, -18), manoD=man((.790, .985, .160), (-.3, .3, .9), (.10, -.98, .15), .34), manoI=man((-.790, .985, .160), (.3, .3, .9), (-.10, -.98, .15), .34))
con, mas, claves = posturas(BASE, {}); G.con, G.mas, G.claves, G.BASE = con, mas, claves, BASE
CALZADAS = ('brujo', 'rastreador')
def armar(m, traje=None):
    """El cuerpo y lo que lleva puesto. Sin traje queda solo él, con todo su pelo."""
    for d in (EJES_MANO, EJE_OJO): d.clear()
    cuerpo(m); cabeza(m); e = GESTO.get('estilo', ESTILO); G.PARPADO = O.baja(O.OJOS[e])
    for f in (oreja, lambda m, s: ojo(m, s, e), lambda m, s: ceja(m, s, O.OJOS[e]['ceja'])):
        for s in (1, -1): f(m, s)
    if GESTO.get('ojos') == 'feliz': [O.cerrados(m, s, e) for s in (1, -1)]
    pelusa(m); [brazo(m, s) for s in (1, -1)]; [pierna(m, s, traje in CALZADAS) for s in (1, -1)]
    if traje is None: pectorales(m); copete(m); pelaje_torso(m); pelaje_cadera(m); [(trapecio(m, s), hombro_peludo(m, s), pelaje_brazo(m, s), pelaje_pierna(m, s), pelaje_pata(m, s)) for s in (1, -1)]
    else: import labrador_luna_ropa as R; R.vestir(m, traje)
    agranda_cabeza(m)
KC, PCA = 1.085, V(0, 1.915, .080)
def hg(x, y, z): return PCA + (h_(x, y, z) - PCA)*KC                                                                  # un punto de la cabeza, ya crecida
def agranda_cabeza(m):
    """La cara manda: la cabeza se dibuja en su medida y aquí crece, con todo lo que lleva puesto."""
    de = {n for n in m.orden if n == 'Cabeza'}
    for n in m.orden:
        if m.piezas[n]['padre'] in de: de.add(n)
    for n in de:
        m.piezas[n]['pivote'] = PCA + (m.piezas[n]['pivote'] - PCA)*KC
        for f in m.piezas[n]['caras']: f[0] = PCA + (f[0] - PCA)*KC
    for l, (c, n, s, u, R) in list(EJE_OJO.items()): EJE_OJO[l] = (PCA + (c - PCA)*KC, n, s, u, R*KC)

COLA_ALTA = [V(*q_) for q_ in ((0, 1.060, -.250), (.030, 1.055, -.420), (.120, 1.110, -.590), (.240, 1.240, -.720), (.340, 1.420, -.790), (.400, 1.610, -.800))]                     # cuando está contento, o sea siempre que no lleve capa
def solo():
    """Sin nada puesto: solo él."""
    return dict(p=con(giro=(1, 0, 0), torso=(0, 0, 0), cabeza=(-1, 0, 3)), viento=V(.04, 0, -.05), gesto=dict(relame=1.0), cola=COLA_ALTA)
POSES = dict(solo=solo)
MELENA = {None: 1.0, 'brujo': .8, 'chaman': .8, 'rastreador': .8}
PISO = .70
def construir(pose='solo', luz=90, sin=()):
    d = pose if isinstance(pose, dict) else (POSES.get(pose) or __import__('labrador_luna_poses').POSES[pose])(); pelaje(d.get('pelaje', 'chocolate')); GESTO.clear(); GESTO.update(d.get('gesto', {})); m = Modelo(NOMBRE, 5); materiales(m); t = d.get('traje'); GESTO['_tapa'] = t is not None
    import labrador_luna_ropa as R; R.pal(d.get('rareza', 'superior'), t or 'brujo'); R.materiales_ropa(m)
    armar(m, t); E = Pose(m, d['p']); vi = d.get('viento', V(0, 0, 0)); gorguera(m, E, vi, t is not None, MELENA[t])
    if 'cola' not in sin: cola(m, [E.mundo('Cadera', q) for q in COLA] if d.get('cola') is None else d['cola'], vi, **d.get('op_cola', {}))
    if t is not None: import labrador_luna_ropa as R; R.telas(m, E, t, d)
    for f in d.get('extra', ()): f(m, E)
    if luz:
        an = [(f, np.array(f[2], float)) for n in m.orden for f in m.piezas[n]['caras'] if f[3] == 'Pelo']; m.hornear_luz(sin_mats=LUCES + ('GemaE', 'Vela', 'Queso', 'Sombra'), dirs=luz, tinte=(.98, .95, .96))
        for f, c0 in an: k_ = float(np.sum(f[2])/max(1e-6, np.sum(c0))); f[2] = np.asarray(f[2]*(PISO/k_), f[2].dtype) if k_ < PISO else f[2]      # el pelo corto no se ensucia: entre pelito y pelito la sombra no pasa de ahí
    m.pose = E; return m

if __name__ == '__main__':
    import labrador_luna as L
    sal = next(a for a in sys.argv[1:] if not a.startswith('--')); op = {a[2:].split('=')[0]: a.split('=')[1] if '=' in a else '1' for a in sys.argv[1:] if a.startswith('--')}
    m = L.construir(op.get('pose', 'solo'), int(op.get('luz', 90)), tuple(op.get('sin', '').split(','))); print(m.escribir(sal))
