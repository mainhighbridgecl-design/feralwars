"""Golden Retriever, corazón de sol: diseño en 3D del sanador de los perros. Cuerpo hecho desde cero; de los otros personajes solo usa las herramientas (prismas.py,
bipedo.py y chapas.py). No necesita Godot ni nada fuera de numpy.

Quién es: todo lo que se pierde, él lo trae de vuelta. Un botón, una flecha, un amigo caído. Nació para eso: es un perro cobrador. Su bastón es el primer palo que le
tiraron; lo trajo corriendo, nadie se lo recibió, y lo cuidó tanto que le salieron hojas. Su secreto: todavía espera que alguien se lo vuelva a tirar.

Es el de hoy: dorado con el hocico y las puntas claras, ojos oscuros, túnica verde con ribete naranja, bastón con piedra verde y cuentas rojas.

  python3 herramientas/golden_retriever.py salida.glb [--pose=quieto] [--luz=90]

Se arma ya en su pose (no trae animaciones). Mira hacia +Z; D es +X (su izquierda) e I es -X (su derecha, la del arma). La ropa está en golden_retriever_ropa.py.
"""
import math, os, random, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from prismas import *
from chapas import superficie, linea, chapa, relieve, ribete, pano, espejado
from raton_ladron import bola, aro, disco, tela, costura, cuerda

X, Y, Z = V(1, 0, 0), V(0, 1, 0), V(0, 0, 1)
NOMBRE = 'Golden_Retriever'
c_ = lambda *h: tuple(rgb(q) for q in h)
D0, D1, D2, D3, D4, D5, D6 = c_('#ffeec6', '#fcd994', '#f2be6a', '#dd9e46', '#bd7a30', '#8f5522', '#5c3516')          # el dorado: de la punta al sol hasta la raíz
C0, C1, C2, C3 = c_('#fff5dc', '#fee4b6', '#efca8c', '#c99752')                                                        # las plumas claras: pecho, codos, muslos y cola
U0, U1, U2 = c_('#5b4238', '#2c1c18', '#140c0b')                                                                      # trufa, borde de los ojos, uñas
PAD, PAD2 = c_('#4a332c', '#6d4d42')                                                                                  # almohadillas
BOCA, LENGUA, LENGUA2, ENCIA, ROSA, ROSA2 = c_('#4a121b', '#ff8d97', '#d95a6d', '#8a4448', '#f3b49c', '#d98a78')
LUCES = ('Ojo', 'Iris', 'IrisMedio', 'IrisLuz', 'Brillo', 'Gema', 'Luz', 'Agua', 'Espuma', 'Sol')

def materiales(m):
    m.material('Pelo', (.57, .57, .57), rug=.85); m.material('Piel', (.57, .57, .57), rug=.45); m.material('Tela', (.57, .57, .57), rug=.9); m.material('Cuero', (.57, .57, .57), rug=.7)
    m.material('Metal', (.60, .60, .60), met=.42, rug=.30); m.material('Trufa', (.60, .60, .60), rug=.25, met=.31)
    m.material('Ojo', (.30, .27, .22), emis=(.30, .25, .18), fuerza=1.0, rug=.4); m.material('Iris', (.08, .03, .01), emis=(.115, .030, .008), fuerza=1.0, rug=.4)
    m.material('IrisMedio', (.10, .05, .01), emis=(.215, .060, .013), fuerza=1.0, rug=.4); m.material('IrisLuz', (.10, .07, .02), emis=(.62, .225, .040), fuerza=1.0, rug=.4); m.material('Brillo', (.1, .1, .1), emis=(1, 1, 1), fuerza=1.2, rug=.4)
    m.material('Gema', (.05, .16, .08), emis=(.10, .92, .30), fuerza=1.0, rug=.2); m.material('Luz', (.1, .14, .08), emis=(.52, 1.0, .40), fuerza=1.25, rug=.5); m.material('Sol', (.12, .09, .02), emis=(1.0, .70, .18), fuerza=1.35, rug=.6)
    m.material('Agua', (.20, .32, .40), emis=(.035, .24, .44), fuerza=.75, rug=.2, met=.31); m.material('Espuma', (.40, .42, .44), emis=(.50, .64, .70), fuerza=.55, rug=.6)

# ------------------------------------------------------------------------------ formas de base
def polar(g): g = math.radians(g); return V(math.sin(g), 0, math.cos(g))                                             # 0 = adelante, 90 = +x (su izquierda)
def frente(g): return abs(((g + 180) % 360) - 180)                                                                    # 0 adelante, 180 en el espinazo
def gau(x, c, s): return math.exp(-((x - c)/s)**2)
def tabla(T, p=2.2):
    """De secciones (y, z, lado, adelante, atrás) a punto(grados, y, afuera)."""
    ys = np.linspace(T[0][0], T[-1][0], 300); G = np.array([curva([(q[0], q[1:]) for q in T], y) for y in ys])
    def punto(g, y, k=0.0):
        z, a, f, b = (np.interp(y, ys, G[:, i]) for i in range(4)); s, c = math.sin(math.radians(g)), math.cos(math.radians(g)); r = ((abs(s)/a)**p + (abs(c)/(f if c >= 0 else b))**p)**(-1/p) + k; return V(s*r, y, z + c*r)
    punto.eje = lambda y: V(0, y, np.interp(y, ys, G[:, 0])); return punto
def anillos(T, m, col, n=22, p=2.2, **kw): m.loft([ovalo((0, q[0], q[1]), X, Z, q[2], q[3], q[4], n=n, p=p, fase=.5) for q in T], col, **kw)
def alrededor(a, b, lado, radio):
    a, b = np.asarray(a, float), np.asarray(b, float); d = uni(b - a); S = uni(np.asarray(lado, float) - d*np.dot(lado, d)); N = np.cross(d, S)
    return superficie(lambda g, t: a + (b - a)*t + (S*math.cos(math.radians(g)) + N*math.sin(math.radians(g)))*radio(g, t), lambda g, t: a + (b - a)*t)

PLUMA = ((0, .40), (.10, .74), (.28, 1.0), (.50, .97), (.70, .76), (.87, .43), (1, 0))                                   # mechón ancho y peinado, de punta suave
RAIZ = ((0, .12), (.10, .52), (.28, .96), (.50, 1.0), (.70, .78), (.87, .43), (1, 0))                                    # nace angosto: para donde se ve la raíz
CORTO = ((0, .62), (.34, 1.0), (.70, .66), (1, 0))
def onda(m, p, d0, d1, n0, L, w, g, c0, c1, riz=.06, fase=0.0, perfil=PLUMA, quilla=.40, mat='Pelo', jit=None, jit_p=.05, cm=None):
    """Mechón del Golden: largo, ancho y pegado, que hace una onda de lado a lado. Sale hacia d0 y termina yendo hacia d1; n0 mira hacia afuera del cuerpo."""
    d0, d1 = uni(d0), uni(d1); K = 14; x = np.asarray(p, float).copy(); P, D = [x.copy()], [d0]
    for i in range(K): d = uni(mz(d0, d1, suave(min(1, (i + .5)/K*1.25)))); x = x + d*L/K; P.append(x.copy()); D.append(d)
    N = np.asarray(n0, float); secs = []
    for u, f in perfil:
        i = u*K; a = int(min(K - 1, i)); c = mz(P[a], P[a + 1], i - a); S, N = marco(D[min(K, a + 1)], N); c = c + S*L*riz*math.sin(6.6*u + fase)*min(1, u*2.2); secs.append(np.array([c + S*w*f, c + N*g*f, c - S*w*f, c - N*g*quilla*f]))
    m.loft(secs, [c0, mz(c0, c1, .45) if cm is None else cm, c1], mat, (True, False), jit, jit_p); return P[-1]


# ------------------------------------------------------------------------------ cabeza
GESTO = {}                                                    # lo que cambia en la cara según la pose: boca = cerrada | abierta; ojos = feliz; lengua = 0 a 1; oreja = volteada
HC = V(0, 1.735, .135)
def h_(x, y, z): return HC + V(x, y, z)
#          z      y     lado  arriba abajo: cráneo ancho, apenas arqueado, con la frente que baja al hocico en un escalón suave
CRANEO = [(-.300, .010, .100, .095, .085), (-.268, .012, .210, .172, .165), (-.180, .018, .312, .240, .240), (-.060, .022, .358, .268, .272), (.055, .020, .364, .268, .280), (.145, .006, .342, .250, .268), (.210, -.016, .296, .214, .240), (.254, -.044, .226, .160, .195), (.282, -.066, .150, .098, .130)]
TC = V(0, -.005, .010)
def en_cara(m, az, el, piezas=('Cabeza',)):
    a, e = math.radians(az), math.radians(el); d = V(math.sin(a)*math.cos(e), math.sin(e), math.cos(a)*math.cos(e)); return m.pegar(list(piezas), [HC + TC + d*1.4], [-d])[0]
def claro(q):
    """Cuánto de claro hay en ese punto de la cara: hocico, labios, alrededor de los ojos y mejillas bajas."""
    x, y, z = q; ho = suave((z - .235 + .55*max(0, -y - .04))/.13); me = suave((-.105 - y - .10*abs(x))/.14)*suave((z + .06)/.16); return min(1.0, ho + .75*me)
def color_cabeza(u, k, c, n):
    q = c - HC; f = claro(q); return mz(mz(D4, D2, min(1, max(0, .42 + .42*n[1] + .55*q[2]))), mz(C2, C0, min(1, max(0, .52 + .45*n[1]))), f)
ABRE = lambda: GESTO.get('boca', 'abierta') == 'abierta'

def cabeza(m):
    m.pieza('Cuello', (0, 1.365, .020), 'Torso'); m.loft([ovalo((0, y, z), X, Z, a, b, c, n=14, fase=.5) for y, z, a, b, c in ((1.280, -.005, .235, .195, .215), (1.380, .015, .215, .185, .205), (1.480, .040, .205, .180, .195), (1.585, .062, .205, .175, .195))], lambda u, k, c, n: D3 if n[2] > .1 else D4, jit=.05)
    m.pieza('Cabeza', (0, 1.500, .062), 'Cuello'); m.loft([ovalo(h_(0, y, z), X, Y, a, b, c, n=26, p=2.2, fase=.5) for z, y, a, b, c in CRANEO], color_cabeza, jit=.03)
    ab = ABRE()
    # el caño: derecho, hondo y ancho
    m.loft([ovalo(h_(0, y, z), X, Y, a, b, c, n=18, p=2.5, fase=.5) for z, y, a, b, c in ((.150, -.070, .212, .124, .120), (.245, -.088, .196, .112, .104), (.345, -.100, .176, .100, .086), (.445, -.108, .158, .090, .072), (.525, -.112, .136, .078, .060), (.570, -.114, .104, .058, .046), (.588, -.114, .060, .034, .028))], lambda u, k, c, n: (mz(C2, C0, min(1, max(0, .55 + .5*n[1]))) if n[1] > -.62 or not ab else BOCA), jit=.03)
    P = [(0, .098, .222), (0, .042, .264), (0, .010, .334), (0, -.006, .428), (0, -.020, .522)]; secs = []                  # el puente: una huincha dorada que baja de la frente a la nariz
    for i, (q, w, h) in enumerate(zip(P, (.060, .074, .078, .070, .052), (.018, .030, .026, .022, .018))): a, b = np.array(P[max(0, i - 1)]), np.array(P[min(4, i + 1)]); S, N = marco(uni(b - a), Z + Y*.6); secs.append(ovalo(h_(*q), S, N, w, h, .04, n=12, p=2.3, fase=.5))
    m.loft(secs, lambda u, k, c, n: mz(mz(D2, D1, .5 + .4*n[1]), C1, min(1, max(0, u*1.25 - .30))), jit=.03)
    for sg in (1, -1): belfo(m, sg)
    boca(m); nariz(m)

#        z      x     y      a     b     c
BELFO = ((.115, .196, -.128, .024, .040, .036), (.185, .190, -.140, .048, .072, .066), (.275, .168, -.150, .070, .090, .084), (.370, .142, -.156, .080, .096, .092), (.455, .112, -.156, .084, .092, .090), (.522, .082, -.150, .076, .076, .074), (.565, .058, -.142, .056, .052, .050), (.586, .046, -.136, .024, .022, .022))
def belfo(m, sg):
    """El labio de arriba: lleno pero corto, sin colgar. La comisura sube: por eso siempre parece que sonríe."""
    m.en('Cabeza'); ab = ABRE(); s = GESTO.get('sonrisa', 1.0)
    m.loft([ovalo(h_(sg*x, y + .030*s*max(0, (.30 - z)/.18), z), X, Y, a, b, c, n=16, p=2.2, fase=.5) for z, x, y, a, b, c in BELFO], lambda u, k, c, n: mz(C2, C0, min(1, max(0, .58 + .42*n[1] + .15*n[2]))) if not (ab and n[1] < -.42 and n[0]*sg < .35 and c[2] - HC[2] < .56) else (mz(ENCIA, BOCA, .45) if n[1] > -.75 else BOCA), jit=.03)
    for i, (z, dy, dx) in enumerate(((.505, .020, .004), (.470, -.022, .006), (.420, .012, .004), (.380, -.030, .006), (.335, .004, .004))):                 # los puntitos de donde salen los bigotes
        q = m.pegar(['Cabeza'], [h_(sg*.60, -.140 + dy, z)], [V(-sg, 0, 0)])[0]
        if q: p, n = q; m.gema(p + n*.001, n, .0085, .0035, D5, 'Pelo', n=6, jit_p=0); d = uni(V(sg*1, -.10 - .12*(i % 2), -.18)); L = .125 - .012*i; m.tubo([p + d*L*t + V(0, -.16, -.24)*L*t*t for t in np.linspace(0, 1, 6)], [.0034*(1 - t)**.6 + .0004 for t in np.linspace(0, 1, 6)], C1, 'Pelo', n=4, jit=0)

LABIO = ((.000, -.200, .586), (.040, -.206, .574), (.080, -.214, .536), (.112, -.222, .474), (.138, -.222, .398), (.160, -.212, .314), (.180, -.188, .232), (.196, -.150, .176), (.206, -.112, .140))
def boca(m):
    """La boca del Golden: comisuras que suben hasta la mejilla y, si está contento (casi siempre), la lengua afuera."""
    ab = ABRE(); m.en('Cabeza')
    for sg in (1, -1):                                                                                                  # el borde oscuro del labio, que sigue el belfo por fuera
        P = [curva([(i/(len(LABIO) - 1), V(sg*x, y, z)) for i, (x, y, z) in enumerate(LABIO)], u) for u in np.linspace(0, 1, 17)]; q = m.pegar(['Cabeza'], [h_(p[0]*1.0, p[1] - (.10 if i < 11 else .0), p[2]) + V(sg*.25, -.45 if i < 11 else -.10, .20 if i < 4 else .05)*1.0 for i, p in enumerate(P)], [-V(sg*.25, -.45 if i < 11 else -.10, .20 if i < 4 else .05) for i in range(17)], 1.2)
        m.trazo([x for x in q if x is not None], .0110, .0090, U1, 'Piel', lambda w: 1.0 - .45*w)
    m.pieza('Mandibula', h_(0, -.150, .090), 'Cabeza')
    m.loft([ovalo(h_(0, y, z), X, Y, a, b, c, n=16, p=2.4, fase=.5) for z, y, a, b, c in ((.030, -.224, .196, .034, .060), (.120, -.236, .188, .034, .064), (.225, -.240, .166, .034, .060), (.330, -.240, .140, .034, .054), (.425, -.234, .112, .034, .048), (.490, -.226, .082, .030, .040), (.522, -.220, .048, .020, .026))], lambda u, k, c, n: BOCA if n[1] > .55 and ab else mz(C2, C0, min(1, max(0, .42 + .3*u - .2*n[1]))), jit=.03)
    if not ab: return
    m.en('Cabeza'); bola(m, h_(0, -.160, .130), (.150, .090, .105), BOCA, 'Piel', n=12, jit=.03)
    for sg in (1, -1): diente(m, h_(sg*.076, -.196, .500), V(sg*.06, -1, .06), .050, .0180); [diente(m, h_(sg*x, -.190, z), V(0, -1, 0), .030, .0170) for x, z in ((.112, .430), (.128, .362), (.140, .295))]
    m.en('Mandibula'); bor = [(.182, -.206, .080), (.176, -.204, .185), (.152, -.206, .300), (.124, -.206, .398), (.090, -.202, .474), (.044, -.198, .514)]; bor = bor + [(0, -.196, .523)] + [(-x, y, z) for x, y, z in bor[::-1]]; m.tubo([h_(*q) for q in bor], [.0115]*len(bor), U1, 'Piel', n=6, jit=.03)
    for sg in (1, -1): diente(m, h_(sg*.066, -.206, .466), V(sg*.10, 1, .06), .058, .0180); [diente(m, h_(sg*x, -.206, z), V(0, 1, .04), .024, .0120) for x, z in ((.016, .500), (.042, .490))]
    lengua(m, GESTO.get('lengua', 1.0))

def diente(m, p, d, L, r, n=7):
    d = uni(d); S, N = marco(d, Z); m.loft([np.array([p + d*L*t + (S*math.cos(a) + N*math.sin(a)*.85)*r*w for a in (2*math.pi*(k + .5)/n for k in range(n))]) for t, w in ((-.15, .95), (.10, 1.0), (.50, .78), (.82, .36), (1, .04))], [C1, C0, C0, C0], 'Piel', jit=.02, jit_p=.01)
def lengua(m, fuera=1.0):
    """Ancha y larga: le cuelga hacia un lado, con el surco al medio y una pequita (muchos Golden la tienen)."""
    m.pieza('Lengua', h_(0, -.205, .200), 'Mandibula'); a = [(0, V(0, -.215, .060)), (.20, V(0, -.194, .190)), (.42, V(.004, -.184, .350)), (.60, V(.016, -.182, .474)), (.72, V(.030, -.200, .552)), (.85, V(.044, -.262, .586)), (1, V(.056, -.345, .582))]; b = [(0, V(0, -.215, .060)), (.22, V(0, -.198, .160)), (.45, V(0, -.192, .260)), (.65, V(0, -.194, .350)), (.85, V(0, -.200, .410)), (1, V(0, -.206, .440))]
    K = 13; ce = lambda t: mz(curva(b, t), curva(a, t), fuera); an = lambda t: float(np.interp(t, (0, .2, .5, .72, .90, .97, 1), (.062, .084, .090, .096, .080, .052, .016))); g = lambda t: .022*(1 - .30*t); secs = []; F = []
    for i in range(K):
        t = i/(K - 1); d = uni(ce(min(1, t + .04)) - ce(max(0, t - .04))); N = uni(np.cross(d, X)); N = N if N[1] > -.2 and (N[1] > 0 or N[2] > 0) else -N; c = h_(*ce(t)); w = an(t); S = uni(np.cross(N, d)); F.append((c, S, N, w)); secs.append(np.array([c + S*w*x + N*g(t)*h for x, h in ((-1, .0), (-.74, .90), (-.30, 1.05), (0, .55), (.30, 1.05), (.74, .90), (1, .0), (.6, -.7), (0, -.9), (-.6, -.7))]))
    m.loft(secs, lambda u, k, c, n: mz(LENGUA2, LENGUA, min(1, .20 + .95*u + (.10 if k in (0, 1, 4, 5) else -.10))) if k < 6 else LENGUA2, 'Piel', jit=.025)
    c, S, N, w = F[9]; m.gema(c - S*w*.48 + N*.021, N, .0135, .003, rgb('#a83f55'), 'Piel', n=7, jit=0, jit_p=0)

def nariz(m):
    """Grande, oscura y siempre mojada."""
    m.pieza('Nariz', h_(0, -.040, .546), 'Cabeza'); hn = lambda x, y, z: h_(x, y, z + .046); per = ((.030, .044), (.060, .036), (.076, .010), (.066, -.018), (.038, -.034), (.013, -.048), (-.013, -.048), (-.038, -.034), (-.066, -.018), (-.076, .010), (-.060, .036), (-.030, .044)); q = lambda z, k, dy=0.0: np.array([hn(x*k, -.044 + y*k + dy, z - .10*max(0, y)*k) for x, y in per])
    m.loft([q(.482, 1.05), q(.528, 1.05), q(.562, .93, .002), q(.580, .62, .006), q(.586, .26, .010)], lambda u, k, c, n: mz(U1, U0, min(1, max(0, .10 + .75*n[1]))), 'Trufa', jit=.03)
    for sg in (1, -1): m.tubo([hn(sg*.024, -.056, .582), hn(sg*.043, -.046, .570), hn(sg*.062, -.030, .544)], [.0080, .0118, .0066], U2, 'Piel', n=6, aplana=.7)
    m.gema(hn(-.028, -.010, .570), uni(V(-.25, .75, .62)), .0165, .005, V(1, 1, 1), 'Brillo', n=7, aplana=.5); m.gema(hn(.026, -.008, .570), uni(V(.25, .75, .62)), .0075, .003, V(1, 1, 1), 'Brillo', n=6, aplana=.6)
    m.tubo([hn(0, -.088, .570), hn(0, -.125, .556), hn(0, -.186, .540)], [.0085, .0080, .0070], U2, 'Piel', n=5)

EJE_OJO = {}; ESTILO = 'ahora'; PARPADO = 62                                                                             # qué ojos lleva: 'ahora' o una de golden_retriever_ojos.OJOS
def ojo(m, sg):
    """Grande, oscuro y tibio, color avellana, con el borde negro. Casi no se le ve blanco: así es la raza."""
    l = 'D' if sg > 0 else 'I'; p, _ = en_cara(m, sg*27, 8); n = uni(V(sg*.34, .03, 1)); R = .150; c = p + n*.014 - n*(R - .036); s = uni(np.cross(Y, n)); u = np.cross(n, s); EJE_OJO[l] = (c, n, s, u, R); an = GESTO.get('pupila', 17.0); mi = GESTO.get('mirada', (0, 0))
    def tapa(ang, r, col, mat, off=(0, 0), ex=1.0, ey=1.0, n_=22, aros=(1, .66, .30), jit=.01, corte=None):
        def q(f):
            o = []
            for k in range(n_):
                a = 2*math.pi*(k + .5)/n_; x, y = math.cos(a)*ex*ang*f + off[0], math.sin(a)*ey*ang*f + off[1]
                if corte: x, y = corte(x, y)
                x, y = math.radians(x), math.radians(y); o.append(c + (n*math.cos(x)*math.cos(y) + s*math.sin(x)*math.cos(y) + u*math.sin(y))*r)
            return np.array(o)
        m.loft([q(f) for f in aros], col, mat, (False, True), jit, .0)
    def forma(k): return lambda x, y: (x, max(-28*k*math.sqrt(max(0, 1 - (x/(37*k))**2))**.95 - x*sg*.05, min(y, 30*k*math.sqrt(max(0, 1 - (x/(37*k))**2))**.85 - x*sg*.07)))
    m.pieza('Ojo' + l, c, 'Cabeza'); tapa(42, R + .004, U2, 'Pelo', aros=(1, .9), corte=forma(1.13)); tapa(37, R + .009, C0, 'Ojo', corte=forma(1.0))
    m.pieza('Pupila' + l, c, 'Cabeza'); o = (-sg*1.5 + mi[0], .5 + mi[1]); tapa(31.5, R + .0110, U1, 'Pelo', o, corte=forma(.985)); tapa(29.5, R + .0125, V(1, 1, 1), 'Iris', o, corte=forma(.97)); tapa(26, R + .0145, V(1, 1, 1), 'IrisMedio', (o[0], o[1] - 3.0), ey=.88, corte=forma(.955)); tapa(17, R + .0165, V(1, 1, 1), 'IrisLuz', (o[0], o[1] - 9.5), ex=1.10, ey=.62, corte=forma(.93))
    tapa(an, R + .0195, U2, 'Pelo', o, aros=(1, .6), n_=18); tapa(6.6, R + .0245, C0, 'Brillo', (o[0] + 8.5, o[1] + 11.0), n_=10, aros=(1, .5)); tapa(3.0, R + .0245, C0, 'Brillo', (o[0] - 8.5, o[1] - 7.5), n_=8, aros=(1, .5))
    m.pieza('Parpado' + l, c, 'Cabeza'); rr = R + .021; filas = []
    for e, k0 in ((34, 1.010), (37, 1.014), (43, 1.000), (52, .982), (64, .955), (78, .91), (93, .84), (108, .72), (124, .48)):
        f = []
        for x, k1 in ((-49, .84), (-44, .94), (-38, .99), (-30, 1), (-20, 1), (-10, 1), (0, 1), (10, 1), (20, 1), (30, 1), (38, .99), (44, .94), (49, .84)): xx = math.radians(x); y = math.radians(e - (.0082*x*x if e < 46 else .0040*x*x) - x*sg*(.08 if e < 50 else .03)); d = s*math.sin(xx) + (n*math.cos(y) + u*math.sin(y))*math.cos(xx); f.append((c + d*rr*k0*k1, d))
        filas.append(f)
    tela(m, filas, .009, lambda uu, v, cc, nor: U1 if uu < .14 else (D3 if uu < .28 else D2), jit=.04)
    m.en('Cabeza'); q = []; q2 = []                                                                                     # el párpado de abajo
    for x in np.linspace(-36, 36, 11): y = -29.0*math.sqrt(max(0, 1 - (x/43)**2)) - x*sg*.05; f = lambda xx, yy: s*math.sin(math.radians(xx))*math.cos(math.radians(yy)) + n*math.cos(math.radians(xx))*math.cos(math.radians(yy)) + u*math.sin(math.radians(yy)); d = f(x, y); q.append((c + d*(R + .006), d)); d = f(x*1.05, y*1.17 - 2.0); q2.append(c + d*(R + .002))
    m.trazo(q[1:-1], .0125, .014, U1, 'Piel', lambda w: .16 + .90*math.sin(math.pi*w)); m.tubo(q2, [.007, .012, .015, .018, .020, .021, .020, .018, .015, .012, .007], lambda uu, k, cc, nn: mz(D2, C1, .55 + .3*nn[1]), 'Pelo', n=6)

def cerrados(m, sg):
    """Los ojos cerrados de contento: ^ ^"""
    l = 'D' if sg > 0 else 'I'; c, n, s, u, R = EJE_OJO[l]; m.en('Cabeza')
    for k in ('Ojo', 'Pupila', 'Parpado'): m.piezas[k + l]['caras'] = []
    di = lambda x, y: s*math.sin(math.radians(x))*math.cos(math.radians(y)) + n*math.cos(math.radians(x))*math.cos(math.radians(y)) + u*math.sin(math.radians(y)); tela(m, [[(c + di(x, y)*(R + .012), di(x, y)) for x in np.linspace(-43, 43, 11)] for y in np.linspace(38, -34, 8)], .005, lambda uu, v, cc, nn: mz(D2, C1, min(1, max(0, uu*1.6 - .55))), jit=.04)
    m.tubo([c + di(x, y - x*sg*.06)*(R + .023) for x, y in ((-37, -13), (-28, -1), (-15, 9), (0, 13), (15, 9), (28, -1), (37, -13))], [.009, .015, .0190, .0205, .0190, .015, .009], U2, 'Pelo', n=6, jit=0)

def ceja(m, sg, el=31.5):
    """Dos manojitos claros sobre los ojos: suben, bajan y se fruncen."""
    l = 'D' if sg > 0 else 'I'; p, nn = en_cara(m, sg*24, el, ('Cabeza', 'Parpado' + l)); p = p + nn*.004; m.pieza('Ceja' + l, p, 'Cabeza'); a = uni(X*sg - nn*np.dot(X*sg, nn)); b = np.cross(nn, a)*sg; b = b if b[1] > 0 else -b; az = random.Random(15 + sg)
    for i in range(6): t = (i - 2.2)/2.8; q = p + a*(t*.074) + b*(-.010 - .022*t*t) + nn*.004; m.mechon(q, uni(a*(.85 + .10*t) + b*(.42 - .30*t) + nn*.05), .098*az.uniform(.92, 1.08)*(1 - .16*abs(t)), .026, .020, mz(D2, C2, .5), mz(D1, C0, .6), arriba=nn, dobla=-nn*.34, quilla=.4, perfil=CORTO)

def oreja(m, sg):
    """Corta para un perro de agua, colgante y pegada a la mejilla, un tono más oscura, con el fleco ondeado. La izquierda se le da vuelta cuando corre y no se da cuenta."""
    l = 'D' if sg > 0 else 'I'; m.pieza('Oreja' + l, h_(sg*.285, .150, -.015), 'Cabeza'); az = random.Random(33 + sg); vo = GESTO.get('oreja', '') == 'volteada' and sg > 0
    if not vo: C_ = [(0, V(.226, .196, -.020)), (.13, V(.306, .206, -.004)), (.30, V(.356, .146, .026)), (.52, V(.378, .024, .054)), (.74, V(.368, -.106, .074)), (.90, V(.344, -.196, .084)), (1, V(.328, -.244, .088))]
    else: C_ = [(0, V(.250, .176, -.005)), (.13, V(.300, .262, .010)), (.30, V(.292, .340, .010)), (.52, V(.200, .372, -.012)), (.74, V(.086, .352, -.040)), (.90, V(.010, .322, -.060)), (1, V(-.030, .300, -.070))]
    an = lambda t: float(np.interp(t, (0, .10, .26, .46, .66, .84, .95, 1), (.092, .120, .142, .152, .138, .100, .054, .010))); ce = lambda t: h_(*(curva(C_, t)*V(sg, 1, 1)))
    def ejes(t):
        d = uni(ce(min(1, t + .03)) - ce(max(0, t - .03))); N = uni(V(sg*.94, .34 - .52*t, .22)) if not vo else uni(np.cross(d, Z)*(1 if np.cross(d, Z)[1] > 0 else -1) + V(0, .25, .35)); N = uni(N - d*np.dot(N, d)); return d, np.cross(d, N), N
    ts = (0, .06, .13, .21, .30, .40, .50, .60, .69, .77, .84, .90, .95, 1.0); K = 11; xs = np.linspace(-1, 1, K); se = []
    for t in ts: d, W, N = ejes(t); w = an(t); g = .046*(1 - .45*t); se.append(np.array([ce(t) + W*w*x + N*g*(1 - .80*x*x) for x in xs] + [ce(t) + W*w*x - N*g*(.40 - .30*x*x) for x in xs[::-1][1:-1]]))
    fu, de = (lambda u, k, n: mz(D5, D3, min(1, max(0, .28 + .45*n[1] + .55*u)))), (lambda u, k, n: mz(ROSA2, D3, .45) if 11 < k < 18 else mz(D4, C2, .4))
    m.loft(se, lambda u, k, c, n: (fu(u, k, n) if k < 10 else de(u, k, n)) if not vo else (mz(ROSA2, ROSA, .6 + .4*n[1]) if 1 < k < 8 else D2 if k < 10 else fu(u, k, n)), jit=.045)
    if vo: 
        for x, u0, L in ((-.75, .80, .13), (-.30, .90, .15), (.25, .92, .15), (.72, .80, .13), (-.9, .5, .10), (.9, .5, .10)): d, W, N = ejes(u0); onda(m, ce(u0) + W*an(u0)*x*.8 - N*.012, uni(d + W*x*.35), uni(d*.8 + W*x*.5 - Y*.5), N, L, .032, .016, D4, D1, riz=.10, fase=x, perfil=RAIZ)
        return
    for j, (u0, L, nn_) in enumerate(((.30, .150, 3), (.46, .150, 4), (.62, .150, 4), (.77, .140, 4), (.89, .125, 3))):       # el pelo de la oreja: ondeado, más claro en las puntas
        for i in range(nn_): x = ((i + .5)/nn_*2 - 1)*(.86 if j < 4 else .62); d, W, N = ejes(u0); onda(m, ce(u0) + W*an(u0)*x*.86 + N*(.022 - .012*x*x), uni(d + N*.22 + W*x*.16), uni(d + N*.02 + W*x*.30 - Y*.35), N, L*az.uniform(.90, 1.10), .040, .015, D5 if (i + j) % 2 else D4, D2 if (i + j) % 2 else D3, riz=.09, fase=az.uniform(-.6, .6) + j*1.5, perfil=RAIZ, jit_p=.05)
    for x in (-.94, .94):                                                                                                # el borde
        for u0 in (.34, .50, .66, .80): d, W, N = ejes(u0); onda(m, ce(u0) + W*an(u0)*x*.86 + N*.002, uni(d*.9 + W*x*.5), uni(d + W*x*.10 - Y*.4), N, .130*az.uniform(.9, 1.1), .030, .014, D4, D1, riz=.10, fase=u0*9, perfil=RAIZ)

def pelusa(m):
    """El pelo corto de la cara, peinado de la nariz hacia atrás. Entre los ojos y el hocico, limpio: ahí se lee la expresión."""
    m.en('Cabeza'); az = random.Random(52); foco = h_(0, -.050, .500)
    def mata(q, L, w, g, a, b, abre=.13, sube=0.0):
        if q is None: return
        p, n = q; d = p - foco; d = uni(d - n*np.dot(d, n) + Y*sube); r = m.pegar(['Cabeza'], [p + d*L*.72 + n*.30], [-n])[0]; d = uni(r[0] + n*.008 - p) if r is not None and np.linalg.norm(r[0] - p) < L*1.3 else d; la = np.cross(n, d)
        m.mechon(p - n*min(.012, g*.42) - d*.018, uni(d + n*abre + la*az.uniform(-.10, .10)), L*az.uniform(.90, 1.12), w, g, a, b, arriba=n, dobla=-n*.16, quilla=.4, perfil=CORTO, jit_p=.05)
    Q = []
    for j, e in enumerate((50, 38, 26, 13, 0, -13, -26, -38, -50)):
        for i in range(4): Q.append((j, i, 60 + 12*i + (6 if j % 2 else 0) - (12 if e < -20 else 0) - (10 if e > 45 else 0), e, .118 + .018*i, .036 + .003*i))
    for sg in (1, -1):
        for (j, i, a, e, L, w), q in [(z, en_cara(m, sg*z[2], z[3])) for z in Q]:
            if q is None: continue
            f = claro(q[0] - HC)*.8 + .25*(e < -30); f = min(1, f); k = (i + j) % 2; mata(q, L, w, .017, mz(D4 if k else D3, C2, f), mz(D2 if k else D1, C0, f))
    # la patilla: enmarca la cara desde detrás de la oreja hasta la garganta
    for sg in (1, -1):
        for i, (a, e, L) in enumerate(((88, 8, .20), (86, -6, .22), (82, -19, .23), (75, -31, .23), (66, -41, .22), (55, -49, .20), (42, -56, .17))):
            q = en_cara(m, sg*a, e)
            if q is None: continue
            p, n = q; onda(m, p - n*.020, uni(n*.70 + V(sg*.10, -.60 + .08*i, -.20)), uni(V(sg*(.34 - .05*i), -1, -.36 + .05*i) + n*.10), n, L*az.uniform(.94, 1.08), .046, .022, D4 if i % 2 else D3, D1 if i < 3 else C0 if i % 2 else C1, riz=.08, fase=i*1.3, jit_p=.04)

def copete(m, arriba=True):
    """La cabeza lleva pelo corto y peinado hacia atrás, que se alarga en la nuca. Arriba, un remolino que no hay cómo peinar. arriba=False: solo la nuca, para cuando lleva algo puesto."""
    m.pieza('Copete', h_(0, .250, .060), 'Cabeza'); az = random.Random(8); F = []; TE = V(0, .02, -.02)
    for j, (el, n, wd, L, w) in enumerate(((58, 5, 34, .135, .034), (71, 6, 52, .150, .038), (84, 7, 72, .165, .042), (97, 8, 84, .175, .046), (110, 8, 88, .185, .050), (123, 8, 88, .195, .054), (136, 8, 86, .205, .058), (149, 8, 80, .215, .060), (162, 7, 74, .220, .062), (175, 7, 66, .220, .062), (188, 6, 58, .215, .062))):      # el: grados desde el frente, pasando por arriba, hasta la nuca
        for i in range(n): F.append((j, i, ((i + .5)/n*2 - 1)*wd + (2.5 if j % 2 else -2.5), el, L, w))
    def rayo(a, el): e = math.radians(el); r = V(math.sin(math.radians(a)), math.cos(math.radians(a))*math.sin(e), math.cos(math.radians(a))*math.cos(e)); return HC + TE + r*1.3, -r
    R_ = [rayo(a, el) for _, _, a, el, _, _ in F]; pega = m.pegar(['Cabeza'], [q[0] for q in R_], [q[1] for q in R_])
    for (j, i, a, el, L, w), q in zip(F, pega):
        if q is None or (not arriba and el < 130): continue
        p, n = q; e = math.radians(el); d = V(.25*math.sin(math.radians(a)), math.cos(e), -math.sin(e)); d = uni(d - n*np.dot(d, n)); k = (i*2 + j) % 3
        if abs(a) > 62 and el < 128: L *= .8
        onda(m, p - n*.014, uni(d + n*(.26 + .02*j)), uni(d*(1 if el < 120 else .4) - Y*(.05 + .11*j) + n*(.05 + .010*j)), n, L*az.uniform(.92, 1.08), w, .017 + .0010*j, (D4, D3, D5)[k] if el > 95 else (D3, D3, D4)[k], (D2, D1, D2)[k], riz=.07, fase=j*1.6 + i*.3, jit_p=.05)
    if not arriba: return
    q = m.pegar(['Cabeza'], [h_(-.012, .9, .085)], [V(0, -1, 0)])[0][0]
    for dx, dz, L, tx, tz in ((-.022, .010, .140, -.75, .55), (.010, .022, .165, .30, .75), (.030, -.006, .145, .95, .05), (-.004, -.020, .155, -.10, -.55), (.004, .004, .180, .15, .15)): onda(m, q + V(dx, -.012, dz), uni(V(tx*.35, 1, tz*.35)), uni(V(tx, .55, tz)), Z + Y*.2, L, .030, .017, D4, D1, riz=.12, fase=tx, perfil=RAIZ)

def gorguera(m, E, viento=V(0, 0, 0), vestido=False, corta=1.0):
    """El collar de pelo del Golden: por delante, plumas largas y claras que bajan al pecho; por los lados y la nuca, ondas doradas pegadas al cuello. No es melena de león."""
    m.pieza('Gorguera', (0, 0, 0)); az = random.Random(29); vi = np.asarray(viento, float)
    for j, (pz, y, z, a, f, b, N, L0, ab) in enumerate((('Pecho', 1.330, .010, .285, .205, .225, 17, .300, .30), ('Cuello', 1.405, .022, .246, .196, .212, 17, .290, .42), ('Cuello', 1.480, .040, .226, .188, .204, 16, .270, .55), ('Cuello', 1.552, .056, .216, .182, .200, 15, .230, .72))):
        if vestido and j == 0: continue
        for i in range(N):
            g = 360*(i + (.5 if j % 2 else 0))/N + az.uniform(-3, 3); d = polar(g); c = math.cos(math.radians(g)); G_ = frente(g); q = E.mundo(pz, V(d[0]*a, y, z + d[2]*(f if c > 0 else b))); D = E.giro(pz, d); fr = max(0, c)**1.4; L = L0*(1 + .30*fr)*corta
            u, v = ((C3, C0), (C2, C0), (D3, C1))[(i + j) % 3] if G_ < 50 else ((D4, D1), (D3, C1), (D4, D2))[(i + j) % 3] if G_ < 95 else ((D5, D2), (D4, D2), (D5, D3))[(i*2 + j) % 3]
            onda(m, q - D*.028, uni(D*(.62 + ab) - Y*.45), uni(-Y + D*(.10 + .16*ab) + vi*(.4 + .4*az.random())), uni(D + Y*.45), L*az.uniform(.90, 1.10), .066, .030, u, v, riz=.075, fase=j*1.7 + i*.35, jit_p=.05)


# ------------------------------------------------------------------------------ cuerpo de nadador: pecho hondo, cintura marcada, patas grandes
#          y      z     lado  adelante atrás
TRONCO = [(.845, -.010, .236, .202, .200), (.915, -.004, .240, .214, .204), (1.000, .006, .266, .250, .218), (1.090, .016, .308, .284, .238), (1.180, .018, .342, .292, .252), (1.262, .012, .348, .268, .254), (1.335, .008, .306, .222, .234), (1.402, .014, .230, .180, .192), (1.460, .022, .182, .156, .164)]
CADERA = [(.600, -.010, .110, .115, .120), (.655, -.012, .224, .194, .214), (.735, -.014, .286, .234, .254), (.810, -.012, .278, .224, .240), (.865, -.008, .250, .206, .214), (.915, -.005, .200, .165, .170)]
P_T, P_C = tabla(TRONCO), tabla(CADERA)
en_torso = superficie(lambda g, y: P_T(g, y), lambda g, y: P_T.eje(y)); en_cad = superficie(lambda g, y: P_C(g, y), lambda g, y: P_C.eje(y))
HOMBRO, CODO, MUNECA = V(.392, 1.292, -.008), V(.560, 1.030, -.050), V(.668, .772, .080)
INGLE, RODILLA, TOBILLO, PLANTA = V(.166, .735, -.010), V(.222, .448, .052), V(.236, .168, -.040), V(.244, .045, .125)
EJES_MANO = {}; KM = 1.13
AGARRE = lambda W, d, n: W + (d*.098 + n*.072)*KM
RB = lambda t: float(np.interp(t, (-.05, .12, .40, .70, .92, 1.05), (.106, .122, .118, .102, .092, .090)))
RA = lambda t: float(np.interp(t, (-.05, .10, .34, .66, .90, 1.02), (.094, .108, .110, .094, .080, .078)))
RM = lambda t: float(np.interp(t, (-.08, .10, .40, .72, .92, 1.05), (.150, .178, .170, .138, .116, .108)))
RC = lambda t: float(np.interp(t, (-.05, .10, .34, .66, .92, 1.04), (.106, .118, .112, .096, .088, .088)))
def ancho(y): return float(np.interp(y, (.70, .82, .92, 1.03, 1.14, 1.24, 1.36), (22, 27, 33, 40, 46, 50, 56)))               # medio ancho de lo claro de la panza, en grados

def cuerpo(m):
    m.pieza(NOMBRE, (0, 0, 0)); pi = lambda u, k, c, n: C2 if frente(math.degrees(math.atan2(c[0], c[2] - .008))) < ancho(c[1]) - 4 else D4
    m.pieza('Cadera', (0, .765, -.010), NOMBRE); anillos(CADERA, m, pi, jit=.04); m.pieza('Torso', (0, .900, -.004), 'Cadera'); anillos([q for q in TRONCO if q[0] < 1.20], m, pi, jit=.04); m.pieza('Pecho', (0, 1.150, .010), 'Torso'); anillos([q for q in TRONCO if q[0] > 1.15], m, pi, jit=.04)

def brazo(m, sg):
    l = 'D' if sg > 0 else 'I'; H, C, W = (q*V(sg, 1, 1) for q in (HOMBRO, CODO, MUNECA)); d, e = uni(C - H), uni(W - C); dentro = lambda n: float(np.dot(n, V(-sg*.7, 0, -.6)))
    m.pieza('Hombro' + l, (sg*.155, 1.315, .000), 'Torso'); m.loft([ovalo(V(sg*x, y, z), Y, Z, a, b, n=12, fase=.5) for x, y, z, a, b in ((.170, 1.280, .000, .100, .130), (.285, 1.290, .000, .132, .150), (.392, 1.288, -.006, .138, .146), (.468, 1.250, -.012, .094, .106))], lambda u, k, c, n: mz(D4, D2, .5 + .4*n[1]), jit=.04)
    m.pieza('Brazo' + l, H, 'Hombro' + l); m.hueso(H - d*.02, C + d*.012, [(t, RB(t), RB(t)*1.03, RB(t)) for t in (0, .12, .40, .70, .92, 1)], lambda u, k, c, n: mz(D3, D2, .5 + .5*n[1]) if dentro(n) < .5 else C2, n=13, jit=.04)
    m.pieza('Antebrazo' + l, C, 'Brazo' + l); m.hueso(C - e*.02, W + e*.010, [(t, RA(t), RA(t)*1.03, RA(t)) for t in (0, .10, .34, .66, .90, 1)], lambda u, k, c, n: mz(mz(D3, D2, .5 + .5*n[1]), C1, max(0, u*1.5 - .75)), n=13, jit=.04); mano(m, sg, W, e)

def mano(m, sg, W, d):
    """Manaza suave: palma ancha, almohadillas oscuras, tres dedos gordos y pulgar, uñas cortas."""
    l = 'D' if sg > 0 else 'I'; n = uni(-X*sg - d*np.dot(-X*sg, d)); s = np.cross(n, d)*sg; EJES_MANO[l] = (d, n, s); az = random.Random(60 + sg); k = KM
    m.pieza('Mano' + l, W, 'Antebrazo' + l); b = lambda t, hs, hn: ovalo(W + d*t*k, s, n, hs*k, hn*k, n=14, p=2.7, fase=.5); m.loft([b(-.032, .066, .062), b(.012, .084, .068), b(.062, .101, .072), b(.108, .104, .064), b(.134, .086, .046)], lambda u, q, c, nn: C2 if np.dot(nn, n) > .3 else mz(C1, C0, .5 + .4*nn[1]), jit=.035)
    for x, t, r, r2, h in ((0, .050, .048, .038, .062), (.055, .102, .026, .024, .057), (0, .111, .027, .025, .057), (-.055, .102, .026, .024, .057)): m.loft([ovalo(W + (d*t + s*x + n*(h + dh))*k, s, d, r*f*k, r2*f*k, n=10, p=2.1, fase=.5) for dh, f in ((-.012, 1), (.006, 1), (.014, .80), (.018, .40))], lambda u, k_, c, nn: PAD if u < .5 else PAD2, 'Piel', jit=.03)
    for j, t in enumerate((-.040, .004, .050)):                                                                          # el dorso, de pelo corto
        for i in range(4 + j % 2): m.mechon(W + (d*t + s*(.044*(i - (3 + j % 2)/2)) - n*(.058 - .004*j))*k, uni(d - n*.20 + s*az.uniform(-.10, .10)), .112*k, .036*k, .015*k, C2 if (i + j) % 2 else C1, C0, arriba=-n, dobla=n*.14, quilla=.3, perfil=CORTO)
    A = W + d*.118*k; m.pieza('Dedos' + l, A, 'Mano' + l); cu = math.radians(14)
    def tramo(p, a, L, r0, r1):
        dd = uni(d*math.cos(a) + n*math.sin(a)); nn = uni(np.cross(s, dd)); m.loft([ovalo(p + dd*L*t, s, nn, (r0*(1 - t) + r1*t)*(1 if 0 < t < 1 else .82), (r0*(1 - t) + r1*t)*(.96 if 0 < t < 1 else .80), n=11, p=2.2, fase=.5) for t in (0, .22, .78, 1)], lambda u, q_, c, q: mz(C1, C0, .5 + .4*q[1]) if np.dot(q, n) < .3 else C2, 'Pelo', jit=.035); return p + dd*L
    fin = []
    for q, L, r in ((.070, .074, .0405), (0, .084, .0430), (-.070, .072, .0395)): tramo(A + (s*q - d*.018)*k, cu*.4, .046*k, r*1.14*k, r*1.10*k); fin.append((tramo(A + s*q*k, cu, L*k, r*k, r*.98*k), r*k))
    B = A + uni(d*math.cos(cu) + n*math.sin(cu))*.076*k; m.pieza('Puntas' + l, B, 'Dedos' + l)
    for p, r in fin: e = tramo(p - d*.005, cu*2.6, .054*k, r, r*.90); dd = uni(d*math.cos(cu*2.6) + n*math.sin(cu*2.6)); nd = uni(np.cross(s, dd)); m.loft([ovalo(e - dd*.030*k + nd*r*(.80 + h), s, dd, r*.66*f, r*.60*f, n=8, p=2.1, fase=.5) for h, f in ((-.20, 1), (.16, .92), (.30, .45))], PAD, 'Piel', jit=.04); m.mechon(e - dd*.018, dd, .036, r*.40, r*.46, U1, U0, arriba=-nd, dobla=n*.40, quilla=1.0, mat='Piel', perfil=((0, .85), (.25, 1), (.65, .72), (1, .15)), jit_p=.02)
    T = W + (s*.074 + d*.030 + n*.018)*k; m.pieza('Pulgar' + l, T, 'Mano' + l); td = uni(s*.62 + d*.62 + n*.42); tn = uni(np.cross(td, np.cross(n, td))); ts = np.cross(td, tn); q = lambda t, r: ovalo(T + td*t*k, ts, tn, r*k, r*k, n=11, p=2.2, fase=.5)
    m.loft([q(-.018, .036), q(.006, .046), q(.050, .044), q(.092, .039), q(.110, .028)], lambda u, k_, c, nn: mz(C1, C0, .5 + .4*nn[1]), jit=.035); m.mechon(T + td*.096*k, td, .034, .017, .019, U1, U0, arriba=-tn, dobla=tn*.4, quilla=1.0, mat='Piel', perfil=((0, .85), (.25, 1), (.65, .72), (1, .15)), jit_p=.02)

def pierna(m, sg):
    l = 'D' if sg > 0 else 'I'; H, R, K = (q*V(sg, 1, 1) for q in (INGLE, RODILLA, TOBILLO)); d, e = uni(R - H), uni(K - R)
    m.pieza('Muslo' + l, H, 'Cadera'); m.hueso(H - d*.03, R + d*.015, [(t, RM(t), RM(t)*1.02, RM(t)) for t in (0, .10, .40, .72, .92, 1)], lambda u, k, c, n: mz(D3, D2, .5 + .5*n[1]) if n[0]*sg > -.4 else C2, n=14, jit=.04)
    m.pieza('Canilla' + l, R, 'Muslo' + l); m.hueso(R - e*.02, K + e*.01, [(t, RC(t), RC(t)*1.02, RC(t)) for t in (0, .10, .34, .66, .92, 1)], lambda u, k, c, n: mz(mz(D3, D2, .5 + .5*n[1]), C1, max(0, u*1.5 - .70)), n=13, jit=.04); pata(m, sg, l, K)

def pata(m, sg, l, K):
    """Pata de nadador: cuatro dedos redondos con membrana entre medio. Los Golden la tienen de verdad."""
    m.pieza('Pie' + l, K, 'Canilla' + l); x = K[0]; bo = lambda z, y, a, b, q_: ovalo(V(x + sg*.004, y, z), X, Y, a, b, q_, n=14, p=2.4, fase=.5)
    m.loft([ovalo(V(x, y, z), X, Z, a, b, n=12, p=2.2, fase=.5) for y, z, a, b in ((.215, -.036, .086, .092), (.160, -.030, .094, .104), (.100, -.010, .104, .122))], lambda u, k, c, n: C1, jit=.035); m.loft([bo(-.146, .070, .062, .048, .060), bo(-.116, .080, .096, .070, .070), bo(-.026, .088, .118, .086, .078), bo(.066, .082, .134, .075, .072), bo(.140, .070, .140, .058, .058)], lambda u, k, c, n: mz(C3, C2, .5) if n[1] < -.75 else mz(C1, C0, .5 + .4*n[1]), jit=.035)
    G = V(PLANTA[0]*sg, .045, PLANTA[2]); m.pieza('Garra' + l, V(G[0], .050, .136), 'Pie' + l); D_ = ((-.106, .104, .0500, -.26), (-.037, .136, .0545, -.08), (.037, .136, .0545, .08), (.106, .104, .0500, .26))
    for dx, L, r, ab in D_:
        dr = uni(V(ab, 0, 1)); la = uni(np.cross(Y, dr)); b = V(G[0] + dx, .054, .126); q = lambda t, y, w, k: ovalo(b + dr*t*L + Y*y, la, Y, r*w, r*k, r*k*.95, n=11, p=2.2, fase=.5)
        m.loft([q(-.10, .007, .92, .95), q(.20, .014, 1.0, 1.12), q(.55, .009, 1.04, 1.04), q(.82, .000, .94, .90), q(1.0, -.010, .64, .60)], lambda u, k, cc, n: (PAD if .46 < u < .92 else C2) if n[1] < -.6 else mz(C1, C0, .5 + .5*max(0, n[1])), jit=.035)
        m.mechon(b + dr*L*.90 + Y*.004, uni(dr - Y*.24), .052, r*.30, r*.40, U1, U0, arriba=Y, dobla=-Y*.38, quilla=1.0, mat='Piel', perfil=((0, .85), (.25, 1), (.65, .72), (1, .12)), jit_p=.02)
        for a_ in (-.45, .45): m.mechon(b + dr*L*.16 + la*a_*r + Y*.044, uni(dr + Y*.18 + la*a_*.4), .066, .020, .010, C2, C0, arriba=Y, dobla=-Y*.45, quilla=.4)
    for (x0, L0, _, a0), (x1, L1, _, a1) in zip(D_[:-1], D_[1:]):                                                          # la membrana, entre dedo y dedo
        p0, p1 = V(G[0] + x0 + a0*.09, .046, .126 + L0*.66), V(G[0] + x1 + a1*.09, .046, .126 + L1*.66); q0, q1 = V(G[0] + x0, .058, .120), V(G[0] + x1, .058, .120); me = (p0 + p1)/2 - Z*.018; tela(m, [[(q0, Y), ((q0 + q1)/2, Y), (q1, Y)], [(p0, Y), (me, Y), (p1, Y)]], .010, lambda u, v, c, n: mz(ROSA2, C2, .35), 'Piel', jit=.03)


# ------------------------------------------------------------------------------ el pelaje, sin nada puesto
def vuelta(m, f, d, t, n, L, w, cols, az, abre=.62, cae=.24, g=.026, corre=0.0, sin=None, riz=.06, fase=0.0, tinte=None):
    """Una vuelta de mechones pegados alrededor de un hueso, que caen a lo largo de d."""
    for i in range(n):
        u = 360*(i + corre)/n + az.uniform(-.08, .08)*360/n
        if sin and sin(u): continue
        p, e = f(u, t); q = (tinte(u) if tinte else None) or cols; a, b = q[(i*2 + int(t*10)) % len(q)]; LL = L(u) if callable(L) else L
        onda(m, p - e*.020, uni(d*.62 + e*abre), uni(d + e*cae - Y*.12), e, LL*az.uniform(.92, 1.08), w, g, a, b, riz=riz, fase=fase + i*.4, jit_p=.05)

LOMO, COSTADO, CLARO = ((D5, D3), (D5, D2), (D4, D2)), ((D4, D2), (D4, D1), (D3, D1)), ((C3, C0), (C2, C0), (C3, C1))
def pelaje_torso(m):
    """Lomo dorado y ondeado, peinado hacia abajo; costados más claros; pecho y panza de plumas crema."""
    az = random.Random(52); pz = lambda y: 'Pecho' if y > 1.14 else 'Torso'
    for j, (y, n, L, w) in enumerate(((1.372, 13, .250, .074), (1.275, 14, .250, .076), (1.178, 14, .240, .076), (1.084, 13, .225, .073), (.994, 12, .205, .069), (.910, 12, .180, .064))):
        for i in range(n):
            g = 360*(i + (.5 if j % 2 else 0))/n + 180 + az.uniform(-2, 2); a = frente(g); wa = ancho(y)
            if a < wa*.80: continue
            p, nn = en_torso(g, y); k = min(1, max(0, (a - 90)/60)); cols = LOMO if k > .45 else COSTADO; c0, c1 = cols[(i + j*2) % 3]
            if a < wa*1.18: c0, c1 = mz(c0, C3, .5), mz(c1, C0, .5)
            m.en(pz(y)); onda(m, p - nn*.024, uni(-Y*.62 + nn*.66), uni(-Y + nn*(.20 + .08*k)), nn, L*az.uniform(.94, 1.08), w, .034, c0, c1, riz=.095, fase=j*1.9 + (1.2 if math.sin(math.radians(g)) > 0 else -1.2), jit_p=.05)
    for j, y in enumerate((1.390, 1.305, 1.220, 1.135, 1.055, .980, .915)):                                              # el pecho: plumas largas que se juntan al medio
        w = ancho(y)*(1 if y > .95 else .8); n = max(4, int(round(w*2/19)))
        for i in range(n + j % 2):
            u = (i + (0 if j % 2 else .5))/n*2 - 1; g = u*w*.90 + az.uniform(-1.5, 1.5); p, nn = en_torso(g, y); la = uni(np.cross(Y, nn)); L = float(np.interp(y, (.90, 1.0, 1.15, 1.40), (.170, .200, .250, .275)))*az.uniform(.92, 1.08); c0, c1 = CLARO[(i + j*2) % 3]
            m.en(pz(y)); onda(m, p - nn*.022, uni(-Y*.60 + nn*.66 + la*u*.20), uni(-Y + nn*.14 - la*u*.30), nn, L, .066, .034, c0, c1, riz=.075, fase=i*1.1 + j, jit_p=.04)

def pelaje_cadera(m):
    """Sigue el dorado del lomo. Por delante, corto y del color de los muslos: ni sentado ni tendido le cuelga nada."""
    az = random.Random(71); m.en('Cadera')
    for j, (y, n, L) in enumerate(((.842, 14, .185), (.768, 14, .180), (.700, 12, .140))):
        for i in range(n):
            g = 360*(i + (.5 if j % 2 else 0))/n + az.uniform(-3, 3); a = frente(g); p, nn = en_cad(g, y); de = min(1, max(0, (56 - a)/24)); cols = COSTADO if a < 120 else LOMO; c0, c1 = cols[(i*2 + j) % 3]
            if a < 40: c0, c1 = D3, mz(D1, C1, .4)
            onda(m, p - nn*.022, uni(-Y*.66 + nn*(.62 - .24*de)), uni(-Y + nn*(.22 - .16*de)), nn, L*(1 - .28*de)*az.uniform(.94, 1.06), .070, .032 - .008*de, c0, c1, riz=.08, fase=j*1.7 + i*.4, jit_p=.05)

def hombro_peludo(m, sg):
    """Donde irá la hombrera, un manojo que redondea el hombro."""
    l = 'D' if sg > 0 else 'I'; az = random.Random(90 + sg); H = HOMBRO*V(sg, 1, 1); ex = uni(V(sg, .30, 0)); ey = uni(np.cross(Z, ex)*sg); c = H + V(-sg*.006, -.004, 0); perf = [(-.110, .134), (-.030, .150), (.040, .144), (.096, .112), (.134, .070), (.150, .022)]
    R = lambda h: float(np.interp(h, [a for a, _ in perf], [b for _, b in perf])); aro_ = lambda t, h, r: c + (ex*math.cos(math.radians(t)) + Z*math.sin(math.radians(t))*1.04)*r + ey*h; f = superficie(lambda t, h: aro_(t, h, R(h)), lambda t, h: c + ey*h); m.pieza('Hombrera' + l, H, 'Hombro' + l)
    m.loft([np.array([aro_(360*(i + .5)/14, h, r) for i in range(14)]) for h, r in perf], D4, jit=.05)
    for j, (h, n, L, w) in enumerate(((.112, 6, .175, .058), (.050, 9, .200, .064), (-.030, 10, .205, .064))):
        for i in range(n):
            t = 360*(i + (.5 if j % 2 else 0))/n + az.uniform(-5, 5); ct = math.cos(math.radians(t))
            if ct < -.45: continue
            p, nn = f(t, h); dn = uni(f(t, h - .02)[0] - p); a, b = COSTADO[(i*2 + j) % 3]; onda(m, p - nn*.022, nn*.66 + dn*.70, -Y*.9 + dn*.5 + nn*.22, nn, L*az.uniform(.92, 1.08), w, .030, a, b, riz=.09, fase=j*1.7 + i*.5, jit_p=.05)

def pelaje_brazo(m, sg, desde=0.0, codo=True, ante=1.0, corto=False):
    """Por delante corto y parejo; por atrás, del codo a la muñeca, las plumas largas de la raza. desde: se salta lo que tapa la manga; ante: hasta dónde llega en el antebrazo."""
    l = 'D' if sg > 0 else 'I'; az = random.Random(60 + sg); H, C, W = (q*V(sg, 1, 1) for q in (HOMBRO, CODO, MUNECA)); d, e = uni(C - H), uni(W - C); at = uni(V(sg*.10, 0, -1)); fb = alrededor(H, C, at, lambda g, t: RB(t)*.97); fa = alrededor(C, W, at, lambda g, t: RA(t)*.97); tb = lambda u: ((D3, C1), (D4, D1)) if math.cos(math.radians(u)) > .55 else None
    m.en('Brazo' + l)
    for j, (t, n, L) in enumerate(((.10, 9, .185), (.34, 9, .180), (.58, 9, .172), (.82, 9, .155))):
        if desde <= t: vuelta(m, fb, d, t, n, L, .058, COSTADO, az, corre=.5*(j % 2), fase=j*1.6, tinte=tb)
    if codo:
        for k, (g, t, L) in enumerate(((-34, .62, .20), (0, .66, .23), (34, .62, .20), (-22, .84, .24), (18, .86, .25), (0, 1.0, .25))): o, n = fb(g, t); onda(m, o - n*.018, uni(n*.85 + d*.35), uni(n*.30 - Y*.95 + d*.12), n, L*az.uniform(.94, 1.06), .048, .026, D3 if k % 2 else C3, C0, riz=.10, fase=k*1.3)
    m.en('Antebrazo' + l)
    for j, (t, n, L) in enumerate(((-.06, 9, .160), (.16, 9, .155), (.38, 9, .146), (.60, 8, .134), (.80, 8, .118))):
        if t > ante: continue
        k = max(0, t*1.5 - .50); vuelta(m, fa, e, t, n, L, .052, tuple((mz(a, C3, k), mz(b, C0, k)) for a, b in COSTADO), az, corre=.5*(j % 2), fase=j*1.6, abre=.52, cae=.18, g=.022, tinte=lambda u: ((C3, C0), (C2, C0)) if math.cos(math.radians(u)) > .55 else None)
    for k, (g, t, L) in enumerate(((-24, .10, .22), (20, .14, .23), (0, .28, .23), (-20, .42, .21), (18, .46, .20), (0, .60, .18), (0, .76, .15))):
        if t < ante and (codo or t > .2) and not (corto and t < .5): o, n = fa(g, t); onda(m, o - n*.016, uni(n*.85 + e*.35), uni(n*.38 - Y*.85 + e*.35), n, L*az.uniform(.94, 1.06), .044, .024, C3 if k % 2 else C2, C0, riz=.10, fase=k*1.3)

def pelaje_pierna(m, sg, arriba=True, abajo=True):
    """Muslos con «pantalón» de plumas claras por atrás; canilla corta y lisa."""
    l = 'D' if sg > 0 else 'I'; az = random.Random(75 + sg); H, R, K = (q*V(sg, 1, 1) for q in (INGLE, RODILLA, TOBILLO)); d, e = uni(R - H), uni(K - R); at = uni(V(sg*.12, 0, -1)); co = lambda u: math.cos(math.radians(u)); fm = alrededor(H, R, at, lambda g, t: RM(t)*.98); fc = alrededor(R, K, at, lambda g, t: RC(t)*.98); inte = lambda u: (at*co(u) + np.cross(d, at)*math.sin(math.radians(u)))[0]*sg < -.72
    if arriba:
        m.en('Muslo' + l)
        for j, (t, n, L) in enumerate(((.05, 11, .200), (.29, 11, .200), (.53, 11, .190), (.76, 10, .172), (.95, 10, .140))): vuelta(m, fm, d, t, n, L, .066, COSTADO, az, corre=.5*(j % 2), fase=j*1.6, sin=inte if t < .3 else None, g=.030, tinte=lambda u: ((D3, C1), (C3, C0)) if co(u) > .5 else None)
        for k, (g, t, L) in enumerate(((-40, .10, .26), (0, .12, .28), (38, .10, .26), (-22, .28, .30), (22, .30, .30), (-40, .46, .26), (0, .48, .30), (40, .46, .26), (-18, .66, .26), (18, .68, .25), (0, .84, .22))): o, n = fm(g, t); onda(m, o - n*.020, uni(n*.95 + d*.25), uni(n*.38 - Y*.95), n, L*az.uniform(.94, 1.06), .056, .030, C3 if k % 2 else D3, C0 if k % 3 else C1, riz=.10, fase=k*1.3)
    if abajo:
        m.en('Canilla' + l)
        for j, (t, n, L) in enumerate(((.02, 10, .155), (.24, 10, .150), (.46, 9, .140), (.67, 9, .126), (.86, 9, .108))): k = max(0, t*1.3 - .40); vuelta(m, fc, e, t, n, L, .054, tuple((mz(a, C3, k), mz(b, C0, k)) for a, b in COSTADO), az, corre=.5*(j % 2), fase=j*1.6, abre=.50, cae=.16, g=.022)
        for k, (g, t, L) in enumerate(((-18, .30, .15), (18, .34, .15), (0, .50, .15), (0, .72, .13))): o, n = fc(g, t); onda(m, o - n*.014, uni(n*.75 + e*.5), uni(n*.30 - Y), n, L, .038, .020, C3, C0, riz=.10, fase=k)
def pelaje_pata(m, sg):
    l = 'D' if sg > 0 else 'I'; x = TOBILLO[0]*sg; az = random.Random(85 + sg); m.en('Pie' + l)
    for j, z in enumerate((-.090, -.026, .038, .098)):
        for i in range(7): t = math.radians((i - 3)*30 + (9 if j % 2 else 0)); d = V(math.sin(t), math.cos(t), 0); m.mechon(V(x, .086, z) + V(d[0]*.124, d[1]*.076, 0), uni(d*.30 + Z - Y*.06), .128 - .020*(j == 3), .046, .018, C2 if (i + j) % 2 else C1, C0, arriba=d, dobla=-d*.26, quilla=.4, perfil=CORTO)
    for i in range(9): t = math.radians(95 + 170*(i + .5)/9); d = V(math.sin(t), 0, math.cos(t)); onda(m, V(x, .176, -.034) + d*.088, uni(d*.6 - Y*.65), uni(d*.24 - Y), d, .140*az.uniform(.9, 1.1), .042, .020, C2 if i % 2 else C3, C0, riz=.08, fase=i)
    bola(m, V(x + sg*.003, .016, .056), (.082, .017, .060), PAD, 'Piel', n=11, jit=.04)


# ------------------------------------------------------------------------------ la cola
COLA = [(0, .800, -.215), (.070, .800, -.345), (.205, .812, -.440), (.375, .872, -.490), (.535, .985, -.495), (.660, 1.150, -.450)]      # en el reposo de la cadera: nace gruesa y sube alegre
def cola(m, pts, viento=V(0, 0, 0), cae=1.0, k=1.0):
    """Cola de nutria: gruesa en la raíz, a la altura del lomo o un poco más arriba, nunca enroscada. De abajo le cuelga una bandera de plumas claras."""
    m.pieza('Cola', (0, 0, 0)); az = random.Random(31); P = [np.asarray(q, float) for q in pts]; L = [0]
    for a, b in zip(P[:-1], P[1:]): L.append(L[-1] + np.linalg.norm(b - a))
    cl = [(l/L[-1], q) for l, q in zip(L, P)]; K = 18; X_ = [curva(cl, i/K) for i in range(K + 1)]; rr = lambda u: k*float(np.interp(u, (0, .12, .35, .65, .88, 1), (.098, .102, .092, .074, .048, .022))); vi = np.asarray(viento, float); M = []
    for i, x in enumerate(X_): d = uni(X_[min(K, i + 1)] - X_[max(0, i - 1)]); ab = -Y - d*np.dot(-Y, d); ab = uni(ab) if np.linalg.norm(ab) > .15 else (M[-1][2] if M else uni(-Z)); M.append((x, d, ab, np.cross(d, ab)))
    m.loft([ovalo(x, S, o, rr(i/K), rr(i/K), n=11, p=2.1, fase=.5) for i, (x, d, o, S) in enumerate(M)], D4, jit=.05)
    for i in range(0, K):                                                                                               # arriba y a los lados: pelo dorado, peinado hacia la punta
        x, d, o, S = M[i]; u = i/K; r = rr(u); n = 10
        for q in range(n):
            t = 2*math.pi*(q + (.5 if i % 2 else 0))/n; e = o*math.cos(t) + S*math.sin(t)
            if math.cos(t) > .60 and u > .12: continue
            a, b = ((D5, D2), (D4, D2), (D4, D1))[(q*2 + i) % 3]; onda(m, x + e*r*.70 - d*.02, uni(d*.80 + e*.45), uni(d*1.0 + e*.08 - Y*.12*(math.cos(t) > 0)), e, k*float(np.interp(u, (0, .3, 1), (.150, .175, .165)))*az.uniform(.92, 1.08), .046, .020, a, b, riz=.06, fase=i*1.3, jit_p=.05)
    for i in range(2, K + 1):                                                                                           # la bandera
        x, d, o, S = M[i]; u = i/K; r = rr(u); la = k*float(np.interp(u, (.10, .28, .55, .80, 1), (.200, .330, .400, .370, .260)))
        for q in range(5 + i % 2):
            g = -58 + 116*(q + (0 if i % 2 else .5))/5 + az.uniform(-5, 5); t = math.radians(g); e = o*math.cos(t) + S*math.sin(t); a, b = ((C3, C0), (C2, C0), (D3, C1), (D3, C0))[(q*3 + i) % 4] if abs(g) < 48 else ((D4, C1), (D3, D1))[(q + i) % 2]
            onda(m, x + e*r*.55, uni(e*.90 + d*.55), uni(d*(.55 + .25*u) - Y*1.0*cae + e*.12 + vi*.5), uni(S*(1 if math.sin(t) >= 0 else -1) + e*.4), la*(1 - .18*abs(g)/58)*az.uniform(.90, 1.10), .050, .024, a, b, riz=.09, fase=i*.9, jit_p=.05)
    x, d, o, S = M[-1]
    for j, (a, b) in enumerate(((1, 0), (.3, 1), (-.8, .6), (-.8, -.6), (.3, -1), (0, 0))): onda(m, x + (S*a + o*b)*.014 - d*.03, uni(d + (S*a + o*b)*.35), uni(d*.9 + (S*a + o*b)*.10 - Y*.45*cae + vi*.4), S*a + o*b + Z*.01, .25*k*az.uniform(.9, 1.1), .042, .022, D3 if j % 2 else C2, C0, riz=.10, fase=j)


# ------------------------------------------------------------------------------ en su pose: lo rígido lo acomoda el esqueleto
from bipedo import Bipedo, posturas
from raton_ladron_huesos import pie, mano as man
BASE = dict(cadera=(0, -.018, 0), giro=(2, 0, 0), torso=(2, 0, 0), cabeza=(0, 0, 0), boca=17, parpadoD=.10, parpadoI=.10, cenoD=-2, cenoI=-2, respira=.4, pieD=pie(.020, 0, .020, 0, 14), pieI=pie(-.020, 0, -.020, 0, -16), manoD=man((.640, .765, .130), (-.3, .3, .9), (.12, -.98, .15), .30), manoI=man((-.640, .765, .130), (.3, .3, .9), (-.12, -.98, .15), .30))
con, mas, claves = posturas(BASE, {})

class Pose:
    """El cuerpo ya resuelto: mundo(pieza, punto del reposo) y giro(pieza, dirección) sirven para lo que se hace en el lugar (cola, telas, armas)."""
    def __init__(s, m, p):
        e = Bipedo(m, NOMBRE, EJES_MANO, EJE_OJO, centro=(0, .80, 0), planta=(0, *(PLANTA - TOBILLO)[1:]), parpado=PARPADO, extras=s._extras, rodillas=.24, lado='I'); s.e, s.p, s.P = e, p, e.P; s.o, s.W, s.pos = e.resolver(p)
        for n in m.orden:
            if n not in s.W: pa = m.piezas[n]['padre']; s.W[n] = s.W[pa]; s.pos[n] = s.pos[pa] + s.W[pa] @ (s.P[n] - s.P[pa])
            R, x, k, P = s.W[n], s.pos[n], np.ones(3)*np.asarray(s.o.get(n, {}).get('s', 1.0), float), s.P[n]
            for f in m.piezas[n]['caras']: f[0] = x + ((f[0] - P)*k) @ R.T; f[1] = uni(R @ (f[1]/k))
        for n in m.orden: m.piezas[n]['pivote'] = np.zeros(3); m.piezas[n]['padre'] = None
    @staticmethod
    def _extras(e, p, poner, o, W, pos):
        for l, sg in (('D', 1), ('I', -1)):                                                                            # las hombreras acompañan a medias al brazo
            d = W['Hombro' + l].T @ uni(pos['Antebrazo' + l] - pos['Brazo' + l]); el = math.degrees(math.asin(max(-1, min(1, d[1])))); az_ = math.degrees(math.atan2(d[2], abs(d[0]) + .25)); poner('Hombrera' + l, ry(math.radians(-sg*.30*az_)) @ rz(sg*math.radians(max(-16, min(34, .50*(el + 52))))))
            c, n, la, _, _ = e.ojos[l]; ce, up, pa_ = float(p['ceno' + l][0]), float(p['ceja' + l][0]), float(p['parpado' + l][0]); poner('Ceja' + l, eje_giro(n, math.radians(sg*ce*1.15)) @ eje_giro(la, math.radians(-90*up + 13*max(-.6, pa_ - .25))), n*(.14*max(0, up) + .0016*abs(ce)))
    def mundo(s, n, x): return s.pos[n] + s.W[n] @ (np.asarray(x, float) - s.P[n])
    def giro(s, n, d): return s.W[n] @ np.asarray(d, float)
    def agarre(s, l):
        """El puño: centro del mango, hacia dónde apunta el pulgar y hacia dónde van los dedos."""
        d, n, t = EJES_MANO[l]; W0 = MUNECA*V(1 if l == 'D' else -1, 1, 1); return s.mundo('Mano' + l, AGARRE(W0, d, n)), s.giro('Mano' + l, t), s.giro('Mano' + l, d)

def ase(sg, Q, a, d, cierra=1.0, polo=(.9, -.55, -.35), w='R'):
    """La mano en un mango: Q es el punto del mango, a hacia dónde apunta el pulgar y d hacia dónde van los dedos."""
    a = uni(a); d = uni(np.asarray(d, float) - a*np.dot(d, a)); n = np.cross(d, a)*sg; return man(tuple(np.asarray(Q, float) - (d*.098 + n*.072)*KM), tuple(a), tuple(d), cierra, w, polo=polo)

def armar(m, traje=None):
    """El cuerpo y lo que lleva puesto. Sin traje queda solo él, con todo su pelo."""
    for d in (EJES_MANO, EJE_OJO): d.clear()
    cuerpo(m); cabeza(m)
    global PARPADO; e = GESTO.get('estilo', ESTILO); PARPADO = 62
    if e == 'ahora': f_ojo, f_cierra, el = ojo, cerrados, 31.5
    else: import golden_retriever_ojos as O; f_ojo, f_cierra, el = (lambda m, s: O.ojo(m, s, e)), (lambda m, s: O.cerrados(m, s, e)), O.OJOS[e]['ceja']; PARPADO = O.baja(O.OJOS[e])
    for f in (oreja, f_ojo, lambda m, s: ceja(m, s, el)):
        for s in (1, -1): f(m, s)
    if GESTO.get('ojos') == 'feliz': [f_cierra(m, s) for s in (1, -1)]
    pelusa(m); [brazo(m, s) for s in (1, -1)]; [pierna(m, s) for s in (1, -1)]
    if traje is None: copete(m); pelaje_torso(m); pelaje_cadera(m); [(hombro_peludo(m, s), pelaje_brazo(m, s), pelaje_pierna(m, s), pelaje_pata(m, s)) for s in (1, -1)]
    else: import golden_retriever_ropa as R; R.vestir(m, traje)

def solo():
    """Sin nada puesto: solo él."""
    return dict(p=con(giro=(1, 0, 0), torso=(1, 0, 0), cabeza=(-2, 0, 0)), viento=V(.04, 0, -.05))
def baston_en(x, z, inclina=(0, 0), y=.92): return V(x, y, z), uni(V(inclina[0], 1, inclina[1]))
def quieto():
    """Parado como en el juego, con el bastón plantado al lado."""
    Q, a = baston_en(-.735, .300, (-.03, .02)); return dict(traje='chaman', p=con(giro=(1, 0, 0), torso=(1, 0, 0), cabeza=(-2, 0, 0), manoI=ase(-1, Q, a, (.35, .05, .95), .95, polo=(.9, -.6, -.5))), viento=V(.05, 0, -.10), arma=1)
def guardian():
    Q, a = baston_en(-.745, .260, (-.03, .02)); return dict(gorguera=.80, traje='guardian', p=con(giro=(1, 0, 0), torso=(1, 0, 0), cabeza=(-2, 0, 0), manoI=ase(-1, Q, a, (.35, .05, .95), .95, polo=(.9, -.6, -.5)), manoD=ase(1, V(.700, .930, .300), (0, .05, 1), (0, -1, .05), .95, polo=(1.0, -.3, -.6))), viento=V(.05, 0, -.10), arma=1)
def rastreador():
    Q, u = V(-.300, .880, .400), uni(V(.70, .62, .16)); return dict(gorguera=.62, traje='rastreador', p=con(giro=(1, 0, 0), torso=(1, 0, 0), cabeza=(-2, 0, 0), manoI=ase(-1, Q, u, (.42, -.60, .62), .95, polo=(1.0, -.2, -.7)), manoD=ase(1, Q + u*.560, u, (-.55, .62, .55), .80, polo=(1.0, -.9, .1))), viento=V(.05, 0, -.10), arma=(Q, u))
POSES = dict(solo=solo, quieto=quieto, guardian=guardian, rastreador=rastreador)

def construir(pose='solo', luz=90, sin=()):
    d = pose if isinstance(pose, dict) else (POSES.get(pose) or __import__('golden_retriever_poses').POSES[pose])(); GESTO.clear(); GESTO.update(d.get('gesto', {})); m = Modelo(NOMBRE, 5); materiales(m); t = d.get('traje')
    if t is not None: import golden_retriever_ropa as R; R.pal(d.get('rareza', 'superior'), t)
    armar(m, t); E = Pose(m, d['p']); vi = d.get('viento', V(0, 0, 0))
    gorguera(m, E, vi, t is not None, d.get('gorguera', 1.0))
    if 'cola' not in sin: cola(m, [E.mundo('Cadera', q) for q in COLA] if d.get('cola') is None else d['cola'], vi, **d.get('op_cola', {}))
    if t is not None: import golden_retriever_ropa as R; R.telas(m, E, t, d)
    for f in d.get('extra', ()): f(m, E)
    if luz: m.hornear_luz(sin_mats=LUCES + ('GemaE', 'Vela', 'Sana', 'Rio'), dirs=luz)
    m.pose = E; return m

if __name__ == '__main__':
    import golden_retriever as G
    sal = next(a for a in sys.argv[1:] if not a.startswith('--')); op = {a[2:].split('=')[0]: a.split('=')[1] if '=' in a else '1' for a in sys.argv[1:] if a.startswith('--')}
    m = G.construir(op.get('pose', 'solo'), int(op.get('luz', 90)), tuple(op.get('sin', '').split(','))); print(m.escribir(sal))
