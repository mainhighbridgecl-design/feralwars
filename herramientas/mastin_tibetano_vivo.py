"""El Mastín tibetano, corazón de montaña, para jugar con él: el boceto de mastin_tibetano.py hecho de piezas que se mueven.

Qué cambia respecto del boceto (que era una estatua ya en su pose):
  cara       belfos que se levantan, comisuras, colmillos, lengua de tres tramos que cuelga, dos párpados por ojo, pupila que se achica o se agranda, arrugas en el
             hocico y ojos cerrados de contento. Las manchas de fuego de la frente son sus cejas
  orejas     se doblan por la mitad: aletean al correr y al sacudirse
  melena     el aro de la cara en 10 gajos, la nuca en 10, el cuello en 8 por vuelta: se eriza y se mece. Lo que cambia con la ropa va dos veces, cada vez en su ranura
  cola       nueve tramos en una vuelta floja, con el penacho aparte: el pelo largo siempre busca quedar abajo, también cuando la baja
  frazada    tela de verdad (pano.py), abierta atrás para que salga la cola; se dobla entre 32 huesos
  puerta     va en el brazo izquierdo o plantada en el suelo; el farol y la argolla de la aldaba cuelgan de ella, y la correa gira con la mano
  maza       en la mano derecha, con su borla

Las ranuras son las del juego: casco, armadura, pantalones, zapatos y arma (la puerta y la maza juntas); «sin_<ranura>» es lo que se ve cuando no la lleva;
«_epico» y «_legendario», los adornos de esas rarezas (mastin_tibetano_adornos.py).
Uso: python3 mastin_tibetano_vivo.py salida.glb [--quieto] [--solo=Idle,Ataque1] [--sin=armadura]
"""
import math, os, random, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mastin_tibetano as MC                                    # se llama MC, como en el Maine Coon: así sirven las herramientas que leen G.MC
import mastin_tibetano_pelaje as PJ
from mastin_tibetano import *
from mastin_tibetano_copias import GV
from placas import superficie

RAIZ_ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ESCALA = .78                                                    # del modelo a bloques: mide 1,72 con la melena. En el juego se agranda con su porte, 1,336: 2,3 bloques, como el Maine Coon
RANURAS = GV.RANURAS; viste, ranura_de = GV.viste, GV.ranura_de
EJE_COM = {}                                                    # eje alrededor del que gira cada comisura
I3_ = np.eye(3)

class reusa:
    """Mientras dura, pedir una pieza que ya existe solo la elige: sirve para dibujar sobre la misma pieza la ropa y el pelo que la reemplaza."""
    def __init__(s, m): s.m = m
    def __enter__(s): f = type(s.m).pieza.__get__(s.m); s.m.pieza = lambda n, *a, **k: (s.m.en(n), n)[1] if n in s.m.piezas else f(n, *a, **k); return s.m
    def __exit__(s, *a): del s.m.pieza


# ------------------------------------------------------------------------------ cabeza
CARAS_ = ('Cabeza', 'HocicoD', 'HocicoI')
def cabeza_viva(m):
    GESTO.clear(); GESTO['boca'] = 'abierta'; craneo(m)                              # la boca se pinta por dentro siempre: cerrada no se ve
    m.en('Cabeza'); bola(m, h_(0, -.205, .075), (.185, .115, .120), BOCA, 'Piel', n=12, jit=.03); m.loft([ovalo(h_(0, y, z), X, Y, a, .030, n=10, fase=.5) for z, y, a in ((.120, -.190, .150), (.260, -.200, .150), (.390, -.204, .132), (.480, -.200, .094), (.515, -.194, .050))], lambda u, k, c, n: ENCIA if n[1] < .2 else BOCA, 'Piel', jit=.04)
    for sg in (1, -1): [diente(m, h_(sg*x, -.214, z), V(0, -1, 0), L, r) for x, z, L, r in ((.118, .400, .044, .021), (.134, .335, .042, .022), (.142, .268, .038, .022))]                                                # las muelas
    for sg, l in ((1, 'D'), (-1, 'I')):                                                                                # el belfo de cada lado, con su borde negro: se levanta para gruñir y para sonreír
        m.pieza('Hocico' + l, h_(sg*.165, -.070, .340), 'Cabeza'); hocico(m, sg)
        for f in m.piezas['Hocico' + l]['caras']:                                                                      # por abajo, piel oscura de labio: con la boca cerrada también se ve
            if f[1][1] <= -.52 and f[1][0]*sg > -.30: f[2] = mz(F4, U1, .50)
        cl = [(i/(len(LABIO) - 1), V(sg*x, 0, z)) for i, (x, z) in enumerate(LABIO)]; d = uni(V(0, .80, -.60))
        q = [x for x in m.pegar(['Hocico' + l, 'Cabeza'], [h_(p[0], -.300, p[2]) - d*.8 for p in (curva(cl, u) for u in np.linspace(0, 1, 19))], [d]*19) if x is not None]; m.en('Hocico' + l); m.trazo(q, .0125, .0105, U1, 'Piel', lambda w: 1.0 - .55*w)
        P = [x for x in (en_cara(m, sg*a, e, ('Cabeza', 'Hocico' + l)) for a, e in ((62, -50), (67, -45), (71.5, -38), (74.5, -30))) if x is not None]; p0 = P[0][0]; m.pieza('Comisura' + l, p0, 'Hocico' + l); EJE_COM[l] = uni(P[1][1]); m.trazo([(p + n*.002, n) for p, n in P], .0125, .0100, U1, 'Piel', lambda w: 1 - .80*w**1.3)      # la punta de la raya: sube o baja con el ánimo
        m.pieza('Colmillo' + l, h_(sg*.082, -.212, .474), 'Cabeza'); diente(m, h_(sg*.082, -.212, .474), V(sg*.05, -1, .10), .112, .0245)
    m.pieza('Dientes', h_(0, -.212, .500), 'Cabeza'); [diente(m, h_(sg*x, -.216, z), V(0, -1, .05), L, r) for sg in (1, -1) for x, z, L, r in ((.018, .506, .040, .0150), (.047, .500, .046, .0160))]
    m.pieza('Mandibula', h_(0, -.160, .060), 'Cabeza')
    m.loft([ovalo(h_(0, y, z), X, Y, a, b, c, n=14, p=2.5, fase=.5) for z, y, a, b, c in ((.040, -.238, .210, .040, .060), (.140, -.254, .206, .040, .066), (.240, -.262, .184, .040, .066), (.340, -.264, .156, .040, .062), (.420, -.258, .122, .040, .056), (.468, -.248, .084, .034, .044), (.488, -.242, .046, .022, .026))], lambda u, k, c, n: BOCA if n[1] > .55 else mz(F2, F0, min(1, max(0, .35 + .5*u - .25*n[1]))), jit=.045)
    bor = [(.186, -.224, .060), (.182, -.222, .180), (.162, -.226, .290), (.134, -.226, .380), (.100, -.222, .448), (.052, -.216, .482)]; bor = bor + [(0, -.214, .490)] + [(-x, y, z) for x, y, z in bor[::-1]]; m.tubo([h_(*q) for q in bor], [.0125]*len(bor), U1, 'Piel', n=6, jit=.03); barba(m)
    m.pieza('DientesB', h_(0, -.226, .440), 'Mandibula')
    for sg in (1, -1): diente(m, h_(sg*.074, -.228, .440), V(sg*.10, 1, .10), .088, .0215); [diente(m, h_(sg*x, -.226, z), V(0, 1, .05), L, r) for x, z, L, r in ((.016, .470, .034, .0135), (.043, .464, .038, .0140))]; [diente(m, h_(sg*x, -.232, z), V(0, 1, 0), .036, .019) for x, z in ((.120, .350), (.140, .275))]
    lengua_viva(m); trufa(m); gruñido(m)

LEN = [(0, V(0, -.232, .080)), (.24, V(0, -.207, .190)), (.50, V(0, -.199, .320)), (.72, V(0, -.203, .420)), (.90, V(0, -.211, .500)), (1, V(0, -.217, .540))]
def lengua_viva(m):
    """Tres tramos: adentro está escondida; cuando jadea sale, dobla sobre el labio y le cuelga."""
    an = lambda t: float(np.interp(t, (0, .2, .5, .75, .92, 1), (.070, .092, .097, .095, .070, .024))); g = lambda t: .024*(1 - .35*t)
    def sec(t): c = curva(LEN, t); d = uni(curva(LEN, min(1, t + .04)) - curva(LEN, max(0, t - .04))); N = uni(np.cross(d, X)); N = N if N[1] > 0 else -N; w = an(t); return np.array([h_(*c) + X*w*x + N*(g(t)*h - .012*(1 - abs(x))*(h > 0)*(abs(x) < .3)) for x, h in ((-1, 0), (-.72, .85), (-.30, 1), (0, .72), (.30, 1), (.72, .85), (1, 0), (.6, -.7), (0, -.9), (-.6, -.7))])
    pa = 'Mandibula'
    for i, (a, b, pv) in enumerate(((0, .40, .0), (.36, .74, .38), (.70, 1.0, .72))): pa = m.pieza(f'Lengua{i}', h_(*curva(LEN, pv)), pa); m.loft([sec(t) for t in np.linspace(a, b, 5)], lambda u, k, c, n, a=a, b=b: mz(LENGUA2, LENGUA, min(1, .25 + .95*(a + (b - a)*u))) if k not in (2, 3) else LENGUA2, 'Piel', jit=.03)

def gruñido(m):
    """Las arrugas del hocico: solo cuando muestra los dientes."""
    m.pieza('Arrugas', h_(0, .010, .380), 'Cabeza', .002)
    for sg in (1, -1):
        for j, z in enumerate((.452, .392, .332)): m.trazo(m.pegar(['Cabeza'], [h_(sg*x, .5, z - .10*t) for x, t in ((.028, 0), (.060, .20), (.098, .60), (.128, 1.0))], [V(0, -1, 0)]*4), .0100 - .001*j, .010, P5, 'Pelo', lambda w: math.sin(math.pi*(.12 + .76*w)))

def ojo_vivo(m, sg):
    """El ojo del boceto con lo que hace falta para actuar: el iris se mueve con la mirada, la pupila es un disco aparte (se achica del susto, se agranda de noche), y dos párpados."""
    if MC.ESTILO != 'miel':
        import mastin_tibetano_ojos as OJ                                                                              # los cinco de botón, cada uno en su ranura: se elige uno al personalizar
        with reusa(m): return [viste(m, f'var_ojos_{k}', OJ.ojo, m, sg, True, n) for k, n in enumerate(OJ.ORDEN)]
    l = 'D' if sg > 0 else 'I'; p, _ = en_cara(m, sg*25, 9, ('Cabeza',)); n = uni(V(sg*.30, .02, 1)); R = .154; c = p + n*.012 - n*(R - .034); s = uni(np.cross(Y, n)); u = np.cross(n, s); EJE_OJO[l] = (c, n, s, u, R); di = lambda x, y: s*math.sin(math.radians(x))*math.cos(math.radians(y)) + n*math.cos(math.radians(x))*math.cos(math.radians(y)) + u*math.sin(math.radians(y))
    def tapa(ang, r, col, mat, off=(0, 0), ex=1.0, ey=1.0, n_=20, anillos=(1, .66, .30), jit=.01, corte=None):
        def q(f):
            o = []
            for k in range(n_): a = 2*math.pi*(k + .5)/n_; x, y = math.cos(a)*ex*ang*f + off[0], math.sin(a)*ey*ang*f + off[1]; x, y = corte(x, y) if corte else (x, y); o.append(c + di(x, y)*r)
            return np.array(o)
        m.loft([q(f) for f in anillos], col, mat, (False, True), jit, .0)
    def forma(k): return lambda x, y: (x, max(-27*k*math.sqrt(max(0, 1 - (x/(39*k))**2))**.85 - x*sg*.10, min(y, 27*k*math.sqrt(max(0, 1 - (x/(39*k))**2))**.75 - x*sg*.12)))
    m.pieza('Ojo' + l, c, 'Cabeza'); tapa(43, R + .004, U2, 'Pelo', anillos=(1, .9), corte=forma(1.18)); tapa(38, R + .009, C0, 'Ojo', corte=forma(1.0)); o = (-sg*2.0, .5)
    m.pieza('Pupila' + l, c, 'Cabeza'); tapa(26.5, R + .0110, U1, 'Pelo', o, corte=forma(.985)); tapa(24, R + .0125, V(1, 1, 1), 'Iris', o, corte=forma(.97)); tapa(21, R + .0145, V(1, 1, 1), 'IrisMedio', (o[0], o[1] - 2.0), ey=.90, corte=forma(.955)); tapa(15, R + .0165, V(1, 1, 1), 'IrisLuz', (o[0], o[1] - 6.5), ex=1.12, ey=.72, corte=forma(.93))
    tapa(5.6, R + .0262, C0, 'Brillo', (o[0] + 9.0, o[1] + 10.5), n_=9, anillos=(1, .5)); tapa(2.6, R + .0262, C0, 'Brillo', (o[0] - 8.5, o[1] - 8.0), n_=7, anillos=(1, .5))
    m.pieza('PupilaG' + l, c + di(*o)*(R + .0195), 'Pupila' + l); tapa(20.5, R + .0205, U2, 'Pelo', o, anillos=(1, .72, .40), n_=16)          # al 62 % es la de siempre
    m.pieza('Parpado' + l, c, 'Cabeza'); rr = R + .0285; filas = []
    for e, k0 in ((33, 1.012), (37, 1.016), (44, 1.004), (55, .996), (68, .978), (83, .944), (99, .898), (113, .79), (129, .53)):
        f = []
        for x, k1 in ((-64, .70), (-56, .90), (-46, 1), (-34, 1), (-23, 1), (-11, 1), (0, 1), (11, 1), (23, 1), (34, 1), (46, 1), (56, .90), (64, .70)): xx = math.radians(x); y = math.radians(e - (.0046*x*x if e < 46 else .002*x*x) - x*sg*(.15 if e < 40 else .12 if e < 50 else .05)); d = s*math.sin(xx) + (n*math.cos(y) + u*math.sin(y))*math.cos(xx); f.append((c + d*rr*k0*k1, d))
        filas.append(f)
    tela(m, filas, .009, lambda uu, v, cc, nor: U1 if uu < .15 else (P2 if uu < .30 else P3), jit=.05)
    m.pieza('ParpadoB' + l, c, 'Cabeza'); rr = R + .0265; filas = []                                                   # el de abajo: escondido hasta que sonríe con los ojos
    for e, k0 in ((-38, 1.004), (-43, 1.002), (-55, .984), (-69, .95), (-85, .88)):
        f = []
        for x, k1 in ((-58, .84), (-44, .97), (-29, 1), (-14, 1), (0, 1), (14, 1), (29, 1), (44, .97), (58, .84)): xx = math.radians(x); y = math.radians(e + .0050*x*x - x*sg*.10); d = s*math.sin(xx) + (n*math.cos(y) + u*math.sin(y))*math.cos(xx); f.append((c + d*rr*k0*k1, d))
        filas.append(f)
    tela(m, filas, .007, lambda uu, v, cc, nor: U1 if uu < .22 else mz(P3, F3, .5), jit=.05)
    m.en('Cabeza'); q = []; q2 = []                                                                                    # la bolsa de abajo, que le cuelga un poco
    for x in np.linspace(-38, 38, 11): y = -28.5*math.sqrt(max(0, 1 - (x/46)**2)) - x*sg*.12; d = di(x, y); q.append((c + d*(R + .006), d)); d = di(x*1.04, y*1.16 - 2.5); q2.append(c + d*(R + .002))
    m.trazo(q[1:-1], .0125, .014, U1, 'Piel', lambda w: .16 + .90*math.sin(math.pi*w)); m.tubo(q2, [.008, .013, .017, .020, .022, .023, .022, .020, .017, .013, .008], lambda uu, k, cc, nn: mz(P3, F3, .45 + .3*nn[1]), 'Pelo', n=6)
    m.pieza('Feliz' + l, c, 'Cabeza', .002); R2_ = R + .0385                                                           # cerrados de contento: ^ ^
    tela(m, [[(c + di(x, y)*R2_*(1 - .06*(abs(x)/46)**4), di(x, y)) for x in np.linspace(-46, 46, 11)] for y in np.linspace(40, -36, 8)], .005, lambda uu, v, cc, nn: mz(P3, F2, min(1, max(0, uu*1.5 - .35))), jit=.05)
    m.tubo([c + di(x, y - x*sg*.10)*(R2_ + .010) for x, y in ((-37, -13), (-28, -2), (-15, 7), (0, 11), (15, 7), (28, -2), (37, -13))], [.009, .015, .0190, .0200, .0190, .015, .009], U2, 'Pelo', n=6, jit=0)

def orejas_vivas(m):
    """La oreja del boceto, doblada entre dos huesos: la base y la mitad que cuelga."""
    for sg, l in ((1, 'D'), (-1, 'I')):
        oreja(m, sg); ce = np.array([h_(*(curva(OREJA_C, t)*V(sg, 1, 1))) for t in np.linspace(0, 1, 61)]); q = m.piezas['Oreja' + l]; m.pieza('OrejaP' + l, ce[25], 'Oreja' + l); m.pieza('OrejaM' + l, (0, 0, 0), 'Oreja' + l); m.piezas['OrejaM' + l]['caras'] = q['caras']; q['caras'] = []
        def pesos(X_, ce=ce, l=l): t = np.linalg.norm(X_[:, None] - ce[None], axis=2).argmin(1)/60; k = np.clip((t - .26)/.34, 0, 1); k = k*k*(3 - 2*k); return ['Oreja' + l, 'OrejaP' + l], np.stack([1 - k, k], 1)
        m.blandas['OrejaM' + l] = pesos
PUNTA_O = {l: h_(*(OREJA_C[-1][1]*V(sg, 1, 1))) for sg, l in ((1, 'D'), (-1, 'I'))}

def detalles_cara(m):
    for sg, l in ((1, 'D'), (-1, 'I')):
        m.pieza('Bigotes' + l, h_(sg*.170, -.170, .440), 'Hocico' + l)
        for x, y, dx, dy, L in ((.158, -.122, 1, .02, .110), (.182, -.158, 1, -.12, .130), (.158, -.192, 1, -.26, .120), (.186, -.216, 1, -.42, .100)):
            q = m.pegar(['Hocico' + l], [h_(sg*x, y, 1.0)], [V(0, 0, -1)])[0]
            if q: p, n = q; m.en('Hocico' + l); m.gema(p + n*.001, n, .0090, .004, F4, 'Pelo', n=6); m.en('Bigotes' + l); d = uni(V(sg*dx, dy, .22)); m.tubo([p + d*L*t + V(0, -.20, -.34)*L*t*t for t in np.linspace(0, 1, 6)], [.0038*(1 - t)**.6 + .0004 for t in np.linspace(0, 1, 6)], U1, 'Pelo', n=4, jit=0)
        m.pieza('Rubor' + l, en_cara(m, sg*50, -9)[0], 'Cabeza', .002)                                                 # cachetes colorados: solo cuando se enternece
        for da in (-7, 0, 7): m.trazo([(p + n*.020, n) for p, n in (en_cara(m, sg*(50 + da) + sg*dx, -8 + dy) for dx, dy in ((3.0, 5.2), (0, 0), (-3.0, -5.2)))], .0150, .012, R1, 'Piel', lambda w: math.sin(math.pi*(.2 + .6*w)))


# ------------------------------------------------------------------------------ la melena
GOLA, ARO, NUCA = {}, {}, {}                                    # gajo -> hacia afuera: para erizarlo
def _manojos(A, K):
    """Todos los manojos de la melena con esa ropa (A: lleva armadura; K: lleva casco): {cuál: (pieza, argumentos de mata)}. Cada uno tiene su propio azar, así el que no
    cambia con la ropa sale idéntico y va una sola vez."""
    S = {}; po = lambda k, pz, *a, **q: S.__setitem__(k, (pz, a, q))
    for j, (z, rx_, ry_, N, L, w, atr, ab) in enumerate(((.030, .384, .262, 23, .320, .064, .22, 1.10), (-.070, .392, .276, 23, .450, .074, .38, 1.10), (-.180, .350, .256, 21, .500, .076, .75, .95), (-.285, .245, .195, 16, .470, .074, 1.2, .70))):      # el aro de la cara
        for i in range(N):
            az = random.Random(1000*j + i); f = (i + (.5 if j % 2 else 0))/N; t = -.36*math.pi + 1.72*math.pi*f; c, s_ = math.cos(t), math.sin(t); r = V(c, s_, 0); al = max(0, s_); k = 1 + .10*max(0, -s_) - .26*al**2; bl = c > 0 and abs(t - .60) < (.17, .15, .16, 0)[j]
            if s_ > ((.72, .72, .66, .60) if K else (.86, .90, .90, .90))[j]: continue                                 # ahí va el casco, o el jopo
            co = math.exp(-((s_ + .28)/.50)**4)*(c > .1)*min(1, max(0, -s_*5)) if A else 0.0                           # sobre la cordillera se abre, para que se vea
            a, b = BLANCO[(i + j) % 3] if bl else (((F3, F0), (F4, F2), (F2, F0))[i % 3] if s_ < -.25 else TON[0][i % 4] if s_ < .30 else ((P4, P0), (P5, P1), (P3, P0))[i % 3]) if j == 0 else TON[j][(i*3 + j) % len(TON[j])]
            n_ = uni(r + V(0, .25, .35 - .5*j)); po((0, j, i), f'Aro{min(9, int(f*10))}', h_(c*rx_*.96, s_*ry_*.96 + .012, z) + n_*(.016 if bl else 0), uni(r*ab + V(0, .16 + .18*al - (.75*al if K else 0), -atr*.55)), uni(V(c*.72, 0, -atr*(.55 + .55*al)) + Y*(-.92 + 1.05*al**1.5*(1 if j < 2 else .45)*(.10 if K else 1)) + V(-.55, 0, -.75)*co), n_, L*k*(1 - .36*co)*az.uniform(.93, 1.07), w*(1.12 if bl else 1), a, b, tres=not bl)
    for j, (y, r, zz, L, nn, w) in enumerate(((.205, .200, .95, .480, 6, .074), (.120, .262, .92, .510, 7, .078), (.015, .300, .90, .490, 8, .078), (-.095, .300, .88, .440, 8, .076), (-.190, .262, .88, .380, 8, .072))):          # la nuca, hasta los hombros
        if K and j == 0: continue
        for i in range(nn):
            az = random.Random(9000 + 100*j + i); t = (i + (.25 if j % 2 else .5))/nn; d = polar(104 + 152*t); bl = t < .22 and j in (1, 2) and i == 1; a, b = BLANCO[(i + j) % 3] if bl else TON_N[(i*2 + j) % 6]
            po((1, j, i), f"Nuca{'A' if j < 2 else 'B'}{min(4, int(t*5))}", h_(d[0]*r, y, -.050 + d[2]*r*zz) + d*(.012 if bl else 0), uni(d*.9 + Y*(.36 - .12*j)), uni(d*(.42 - .04*j) - Y + V((t - .5)*-.5, 0, 0)), uni(d + Y*.7), L*az.uniform(.90, 1.10)*(1 - (.34*max(0, 1 - t/.34) if A else 0)), w, a, b, tres=not bl)
    for j, (pz, y, z, a, f, b, N, La, Ll, Lt, w, ab) in enumerate((('Gola', 1.420, .006, .330, .245, .262, 20, .420, .340, .230, .072, .34), ('Gola', 1.485, .012, .290, .216, .235, 20, .410, .370, .280, .074, .55), ('Gorja', 1.560, .040, .268, .205, .226, 19, .240 if A else .360, .380, .320, .072, .80), ('Gorja', 1.635, .065, .262, .200, .222, 18, .200 if A else .280, .360, .330, .068, 1.0))):
        if A and j < 2: continue                                                                                       # con armadura, adelante va el collar de lana y atrás la frazada
        for i in range(N):
            az = random.Random(20000 + 100*j + i); g = 360*(i + (.5 if j % 2 else 0))/N + az.uniform(-4, 4); d = polar(g); c = math.cos(math.radians(g)); G_ = abs(((g + 180) % 360) - 180); L = Ll + (La - Ll)*max(0, c)**1.5 + (Lt - Ll)*max(0, -c)**1.5; ab_ = ab*(1.0 - .45*max(0, c)**2); L *= 1 - (.40*math.exp(-((g - 92)/46)**4) if A else 0)
            u, v = ((F3, F0), (F2, F0), (F3, F1))[(i + j) % 3] if G_ < 44 else ((P4, F1), (P3, P0), (F4, F1))[(i + j) % 3] if G_ < 70 else TON_N[(i*2 + j) % 6]; po((2, j, i), f'{pz}{int(round(g/45)) % 8}', V(d[0]*a, y, z + d[2]*(f if c > 0 else b)) - d*.030, uni(d*(.75 + ab_) + Y*(.10*ab_ - .30)), uni(-Y + d*(.18 + .22*ab_)), uni(d + Y*.55), L, w, u, v)
    return S

def melena_viva(m):
    """La montaña de pelo. Cada gajo es un hueso con su resorte."""
    GOLA.clear(); ARO.clear(); NUCA.clear()
    for k in range(8): d = polar(45*k); m.pieza(f'Gola{k}', V(d[0]*.255, 1.450, .008 + d[2]*.195), 'Torso'); GOLA[f'Gola{k}'] = (45*k, d); m.pieza(f'Gorja{k}', V(d[0]*.215, 1.600, .052 + d[2]*.170), 'Cuello'); GOLA[f'Gorja{k}'] = (45*k, d)
    for k in range(10): t = -.36*math.pi + 1.72*math.pi*(k + .5)/10; d = V(math.cos(t), math.sin(t), 0); m.pieza(f'Aro{k}', h_(d[0]*.300, d[1]*.205 + .012, -.110), 'Cabeza'); ARO[f'Aro{k}'] = d
    for p_, y0 in (('A', .170), ('B', -.040)):
        for c in range(5): d = polar(104 + 152*(c + .5)/5); m.pieza(f'Nuca{p_}{c}', h_(d[0]*.215, y0, -.050 + d[2]*.200), 'Cabeza'); NUCA[f'Nuca{p_}{c}'] = d
    V4 = {(A, K): _manojos(A, K) for A in (0, 1) for K in (0, 1)}; igual = lambda a, b: (a is None and b is None) or (a is not None and b is not None and a[0] == b[0] and a[2] == b[2] and all(np.allclose(x, y, atol=1e-9) for x, y in zip(a[1], b[1]))); n = [0, 0, 0]
    for k in sorted({k for q in V4.values() for k in q}):
        q = {s: V4[s].get(k) for s in V4}; pon = lambda x, r: x is not None and viste(m, r, lambda: (m.en(x[0]), mata(m, random.Random(hash(k)), *x[1], **x[2])))
        if igual(q[0, 0], q[1, 0]) and igual(q[0, 0], q[0, 1]) and igual(q[0, 0], q[1, 1]): pon(q[0, 0], None); n[0] += 1
        elif igual(q[0, 0], q[1, 0]) and igual(q[0, 1], q[1, 1]): pon(q[0, 0], 'sin_casco'); pon(q[0, 1], 'casco'); n[1] += 1
        else: pon(q[0, 0], 'sin_armadura'); pon(q[1, 0], 'armadura'); n[2] += 1
    return n

def lomo_vivo(m):
    """La melena sigue por la espalda, como un manto. Con armadura no va: ahí cae la frazada."""
    for k in range(3): d = polar(180 + 44*(1 - k)); m.pieza(f'Lomo{k}', V(d[0]*.300, 1.390, d[2]*.235), 'Torso'); GOLA[f'Lomo{k}'] = (180 + 44*(1 - k), d)
    az = random.Random(77); tin = ((P5, P1), (P4, P0), (P6, P2), (P4, P1), (P6, P3))
    for j, (y, g0, n, L, w, k0, k1) in enumerate(((1.215, 30, 5, .290, .070, .55, .16), (1.300, 50, 8, .350, .074, .72, .24), (1.385, 72, 11, .380, .074, .88, .32))):
        for i in range(n):
            t = (i + .5)/n; g = 180 + g0*(2*t - 1) + az.uniform(-3, 3); p, nn = PJ.en_torso(g, y); d = polar(g); a, b = tin[(i*2 + j*3) % 5]; m.en(f'Lomo{0 if g > 204 else 2 if g < 156 else 1}')
            guedeja(m, p - nn*.030, uni(d*k0 + Y*.12), uni(-Y + d*k1 + X*az.uniform(-.10, .10)), uni(d + Y*.35), L*az.uniform(.90, 1.12)*(1 - .18*abs(g - 180)/90), w, .036, a, b, ese=.24, jit_p=.05)


# ------------------------------------------------------------------------------ la cola
N_COLA = 9
def curva_cola(): cl = [(i/(len(COLA_ALTA) - 1), np.array(q, float)) for i, q in enumerate(COLA_ALTA)]; X_ = np.array([curva(cl, u) for u in np.linspace(0, 1, 201)]); s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(X_, axis=0), axis=1))]); return lambda u: np.array([np.interp(u*s[-1], s, X_[:, k]) for k in range(3)])
JUNTAS = [curva_cola()(i/N_COLA) for i in range(N_COLA + 1)]
R_COLA = (.076, .084, .096, .098, .097, .094, .086, .072, .050)
PLUMA = {}                                                      # tramo -> hacia dónde le cae el penacho en reposo
def cola_viva(m, lado=-1):
    """La de la raza: nace alta, sube, da una vuelta floja sobre el lomo y cae para un lado. Pelo corto y chocolate arriba y por dentro; de lo demás, el penacho color fuego."""
    f = curva_cola(); az = random.Random(31); K = 18; X_ = [f(i/K) for i in range(K + 1)]; rr = lambda u: float(np.interp(u, (0, .10, .30, .60, .85, 1), (.076, .084, .098, .094, .070, .032))); ce = np.mean(X_[5:], 0); M = []; pa = 'Cadera'; tr = lambda u: min(N_COLA - 1, int(u*N_COLA + 1e-6)); PLUMA.clear(); caen = {}
    for i in range(N_COLA): pa = m.pieza(f'Cola{i}', JUNTAS[i], pa)
    for i in range(1, N_COLA): m.pieza(f'Pluma{i}', f((i + .35)/N_COLA), f'Cola{i}')
    for i, x in enumerate(X_): d = uni(X_[min(K, i + 1)] - X_[max(0, i - 1)]); o = x - ce; o = uni(o - d*np.dot(o, d)); M.append((x, d, o, np.cross(d, o)))      # o: hacia afuera de la vuelta; S: hacia atrás, a la vista
    def ejes(u): k = min(K - 1e-6, max(0, u*K)); i = int(k); d, o = uni(mz(M[i][1], M[i + 1][1], k - i)), mz(M[i][2], M[i + 1][2], k - i); o = uni(o - d*np.dot(o, d)); return f(u), d, o, np.cross(d, o)
    for i in range(N_COLA):                                                                                            # el cuerpo: cada tramo entra un poco en el que sigue
        a, b = i/N_COLA, (i + 1)/N_COLA; m.en(f'Cola{i}'); m.loft([ovalo(x, S, o, rr(u), rr(u), n=10, p=2.1, fase=.5) for u in np.linspace(a - .012 if i else 0, b + .030 if i < N_COLA - 1 else 1, 4) for x, d, o, S in (ejes(u),)], P5, jit=.05)
    for i in range(0, K):                                                                                              # el pelo corto, peinado hacia la punta: todo el contorno en la raíz; más arriba, por dentro
        x, d, o, S = M[i]; u = i/K; r = rr(u); m.en(f'Cola{tr(u)}')
        for q in range(9):
            t = 2*math.pi*(q + (.5 if i % 2 else 0))/9; e = o*math.cos(t) + S*math.sin(t); g = math.degrees(t) % 360
            if u > .20 and not 120 < g < 330: continue
            a, b = ((P4, P0), (P5, P1), (P4, P1))[(q*2 + i) % 3] if i % 2 else ((P6, P4), (P6, P3), (P5, P2))[(q*2 + i) % 3]; guedeja(m, x + e*r*.55 - d*.02, uni(d*.70 + e*(.75 + .45*min(0, math.sin(t)))), uni(d*1.0 + e*.22*(1 + min(0, math.sin(t))) - Y*.10), e, float(np.interp(u, (0, .3, 1), (.150, .185, .170)))*(1 - .30*max(0, -math.sin(t)))*az.uniform(.90, 1.10), .050, .028, a, b, ese=.16, jit_p=.05)
    for i in range(3, K + 1):                                                                                          # el penacho
        x, d, o, S = M[i]; u = i/K; r = rr(u); la = float(np.interp(u, (.16, .32, .55, .80, 1), (.220, .330, .440, .460, .380))); s = max(1, tr(max(0, u - .02))); m.en(f'Pluma{s}')
        for q in range(8 + i % 2):
            g = -16 + 145*(q + (0 if i % 2 else .5))/8 + az.uniform(-5, 5); t = math.radians(g); e = o*math.cos(t) + S*math.sin(t); lj = la*(.74 + .26*math.cos(math.radians(g - 62)))*az.uniform(.88, 1.12); bo = g < 14
            a, b = ((P5, P1), (P4, P0), (P6, P2))[(q + i) % 3] if bo else ((P4, F1), (F4, F1), (P3, F2))[(q + i) % 3] if g < 34 or g > 116 else ((F3, F0), (F2, F0), (F4, F1), (F3, F1))[(q*3 + i) % 4]; d0, d1 = uni(e*.95 + d*.42 + Y*(.22 if bo else .06)), uni(e*.26 + X*lado*(.62 - .22*u) - Y*(.80 if bo else 1.0) + V(az.uniform(-.08, .08), 0, 0)); caen.setdefault(s, []).append(d0*.4 + d1)
            guedeja(m, x + e*r*.50, d0, d1, uni(e + Y*.35), lj, .056, .031, a, b, ese=.20, jit_p=.05)
    x, d, o, S = M[-1]; m.en(f'Pluma{N_COLA - 1}'); [guedeja(m, x + (S*a + o*b)*.018, uni(d*.9 + (S*a + o*b)*.45), uni(d*.5 + (S*a + o*b)*.15 - Y*.7), S*a + o*b + Z*.01, .32*az.uniform(.9, 1.1), .050, .028, F3 if j % 2 else F2, F0) for j, (a, b) in enumerate(((1, 0), (.3, 1), (-.8, .6), (-.8, -.6), (.3, -1), (0, 0)))]
    PLUMA.update({s: uni(np.mean(v, 0)) for s, v in caen.items()})

def choques_cola(P, W, pos):
    """Lo que la cola no puede atravesar, ya con el gordo de la cola sumado: la espalda, las caderas, los muslos, las canillas y los pies."""
    Q = []; g = .085
    for l in 'DI':
        A, B, C = pos['Muslo' + l], pos['Canilla' + l], pos['Pie' + l]
        for a, b, r in ((A, B, .165), (B, C, .130), (C, C + W['Pie' + l] @ V(0, -.09, .13), .130)): u = b - a; L = float(np.linalg.norm(u)); u = u/max(L, 1e-6); S, N = marco(u); Q.append(((a + b)/2, np.stack([S, u, N], 1), np.array([r + g, L/2 + r*.75 + g, r + g])))
    Q.append((pos['Torso'] + W['Torso'] @ (V(0, 1.16, 0) - P['Torso']), W['Torso'], np.array([.40 + g, .42 + g, .33 + g]))); return Q
SUELO_COLA = [.12, .15, .18, .20, .21, .21, .20, .18, .15]


# ------------------------------------------------------------------------------ la frazada
FM, CM, CO_M, R0_M, LM, AN_M = 14, 18, 9, 5, 1.140, 1.030; U_M = np.r_[np.linspace(0, .5, CO_M), np.linspace(.5, 1, CO_M)]; FHM, CHM = (0, 3, 6, 9, 13), (0, 2, 5, 8, 9, 12, 15, 17); MANTA = {}
def plano_manta(): return [[((u - .5)*AN_M*(1 + .24*f/(FM - 1)), -LM*f/(FM - 1)) for u in U_M] for f in range(FM)]
def _agarre():
    """De dónde va tomada. En el boceto llegaba hasta el frente de los hombros; aquí empieza justo detrás: si no, cada vez que abre los brazos se la lleva puesta."""
    cl = list(zip(np.linspace(0, 1, 9), AGARRA_F)); return [curva(cl, .10 + .80*u) for u in U_M]
def agarre_manta(): return np.array([b + uni(b*V(1, 0, 1))*(.010 + .010*math.cos(u*2*math.pi*5)) for b, u in zip(_agarre(), U_M)])
def brazos_manta(W, pos):
    """Los brazos como los siente la frazada, con armadura y todo: [(desde, hasta, radio, radio)]."""
    L = []
    for l, sg in (('D', 1), ('I', -1)):
        L.append((pos['Brazo' + l], pos['Antebrazo' + l], .205, .165))
        if 'Mano' + l in pos: x = pos['Mano' + l]; L += [(pos['Antebrazo' + l], x, .165, .140), (x, x + W['Mano' + l] @ (EJES_MANO[l][0]*.16), .140, .120)]
    return L
def choques_manta(P, W, pos):
    """Lo que la frazada no puede atravesar: la espalda, las caderas, las hombreras, los brazos, las piernas y la cola, que abre el tajo y queda por fuera."""
    from pano import elipsoide, capsula
    en = lambda n, x: pos[n] + W[n] @ (np.asarray(x, float) - P[n]); b = lambda n, x, r: elipsoide(en(n, x), W[n], r)
    Q = [b('Torso', V(0, 1.240, .000), (.500, .30, .412)), b('Torso', V(0, 1.350, -.005), (.440, .15, .372)), b('Torso', V(0, 1.030, .000), (.455, .27, .392)), b('Cadera', V(0, .830, -.005), (.425, .20, .375)), b('Torso', V(0, 1.520, .01), (.30, .13, .26))]
    for l, sg in (('D', 1), ('I', -1)): Q.append(elipsoide(pos['Brazo' + l], W['Torso'], (.262, .240, .262) if sg > 0 else (.236, .225, .244))); Q.append(capsula(pos['Muslo' + l], pos['Canilla' + l], .235, .185))
    for i in (2, 3, 4, 5):                                                                                              # las tejas de los costados y de atrás, que se levantan con el muslo
        n = f'Faldon{i}'
        if n in pos: d = uni((P[n] - P['Cadera'])*V(1, 0, 1)); a = pos[n]; Q.append(capsula(a + W[n] @ (d*.012), a + W[n] @ (d*.050 - Y*.235), .098, .104))
    Q += [capsula(*q) for q in brazos_manta(W, pos)]
    if 'Cola0' in pos: x = [pos[f'Cola{i}'] for i in range(N_COLA)]; x.append(x[-1] + W['Cola8'] @ (JUNTAS[9] - JUNTAS[8])); r = (.080, .090, .100, .108, .110, .110, .108, .102, .092, .075); Q += [capsula(x[i], x[i + 1], r[i], r[i + 1]) for i in range(N_COLA)]
    return Q

def manta_viva(m):
    """La frazada del boceto dibujada sobre la forma en que cae sola; después se dobla entre 32 huesos."""
    from pano import Pano, capsula
    from scipy.spatial import cKDTree
    P = {n: q['pivote'] for n, q in m.piezas.items()}; W = {n: I3_ for n in P}; pa = Pano(plano_manta(), gravedad=13.0, aire=3.0, doblez=.16, roce=.2, freno=1.3, corte=(CO_M, R0_M)); ag = agarre_manta(); fu = [uni(b*V(1, 0, 1)) for b in _agarre()]
    pa.poner([[ag[c] - Y*LM*r/(FM - 1)*.98 + fu[c]*(.10*min(1, r/2.2)) + X*(.10*min(1, max(0, r - R0_M + 1)/2.2)*(1 if c < CO_M else -1)*max(0, 1 - abs(c - CO_M + .5)/4)) for c in range(CM)] for r in range(FM)])
    ch = choques_manta(P, W, {n: x for n, x in P.items() if not n.startswith('Cola')}) + [capsula(V(0, .900, -.300), V(0, .860, -.560), .115, .110), capsula(V(0, .90, -.48), V(0, .20, -.44), .060, .050)]                 # el molde: sin la vuelta de la cola, pero con el tajo abierto, para que se sepa de qué paño es cada punta
    for i in range(320): pa.paso(ag, ch, 1/60, (0, 0, -.45))
    Q = pa.malla(); MANTA.update(malla=Q, marcos=pa.marcos(FHM, CHM))
    def pt(col, u):                                                                                                    # col: columna de la simulación (con decimales, sin cruzar el tajo); u: de arriba abajo
        x, y = col, min(FM - 1.001, max(0, u*(FM - 1))); i, j = int(y), int(min(CM - 2, x)); a, b = y - i, x - j; lo, hi = (0, CO_M - 1) if x <= CO_M - 1 else (CO_M, CM - 1); cr = lambda A, t: A[0]*(-.5*t + t*t - .5*t**3) + A[1]*(1 - 2.5*t*t + 1.5*t**3) + A[2]*(.5*t + 2*t*t - 1.5*t**3) + A[3]*(-.5*t*t + .5*t**3); g = lambda q, a_, b_: min(b_, max(a_, q))
        return cr([cr([Q[g(i + di, 0, FM - 1), g(j + dj, lo, hi)] for dj in (-1, 0, 1, 2)], b) for di in (-1, 0, 1, 2)], a)
    cols = np.r_[np.linspace(0, CO_M - 1, 14), np.linspace(CO_M, CM - 1, 14)]; f_ = np.r_[np.linspace(0, R0_M/(FM - 1), 8), np.linspace(R0_M/(FM - 1), 1, 12)[1:]]; fina = np.array([[pt(c, u) for c in cols] for u in f_])                 # se dibuja más fina de lo que se simula; el tajo empieza justo en la misma fila
    m.pieza('Manta', (0, 0, 0), 'Torso')
    with reusa(m): teje(m, fina, V(0, 1.1, 0), X, AN_M, LM, 'Manta')
    for a in FHM[1:]:
        for c in CHM: m.pieza(f'Manta{a}_{c}', MANTA['marcos'][a, c][0], 'Torso')
    G = np.array([(c, u) for u in np.linspace(0, 1, 81) for c in np.r_[np.linspace(0, CO_M - 1, 49), np.linspace(CO_M, CM - 1, 49)]]); arbol = cKDTree(np.array([pt(*q) for q in G])); H = ['Torso'] + [f'Manta{a}_{c}' for a in FHM[1:] for c in CHM]
    def pesos(X_):
        cu = G[arbol.query(X_)[1]]; w = np.zeros((len(X_), len(H))); fi, co = cu[:, 1]*(FM - 1), cu[:, 0]; fh, chh = np.array(FHM, float), np.array(CHM, float); i = np.clip(np.searchsorted(fh, fi, 'right') - 1, 0, len(fh) - 2); j = np.clip(np.searchsorted(chh, co, 'right') - 1, 0, len(chh) - 2); K = len(CHM); j = np.where((co <= CO_M - 1) & (j >= K//2 - 1), K//2 - 2, j); j = np.where((co >= CO_M) & (j < K//2), K//2, j)
        a = np.clip((fi - fh[i])/(fh[i + 1] - fh[i]), 0, 1); b = np.clip((co - chh[j])/(chh[j + 1] - chh[j]), 0, 1); n = np.arange(len(X_)); ix = lambda r, c: np.where(r == 0, 0, 1 + (r - 1)*K + c)
        for r, c, q in ((i, j, (1 - a)*(1 - b)), (i, j + 1, (1 - a)*b), (i + 1, j, a*(1 - b)), (i + 1, j + 1, a*b)): np.add.at(w, (n, ix(r, c)), q)
        return H, w
    m.blandas['Manta'] = pesos


# ------------------------------------------------------------------------------ casco, puerta y maza
def colgados_vivos(m):
    """La llave y la bolsa; el hueso va aparte, porque a veces lo saca para roerlo."""
    h = MC.hueso_
    def suelto(m, a, b, r): m.pieza('HuesoB', a, 'Bolsa'); h(m, a, b, r); m.en('Bolsa')
    MC.hueso_ = suelto
    try: colgados(m)
    finally: MC.hueso_ = h

BANDERA = []
def casco_vivo(m):
    """La cumbre, con la banderita en tres huesos para que flamee."""
    casco(m, bandera=False); cz = -.045; A = h_(.022, .515, cz); U_ = uni(V(.20, 1, -.12)); T_ = A + U_*.300; m.en('Casco'); m.tubo([A - U_*.05, T_], [.0105, .0085], M1, 'Pelo', n=6); bola(m, T_ + U_*.008, .016, G1, 'Metal', n=7)
    vi = uni(V(.42, .02, -.90)); L_ = .260; al = .150; S_ = uni(np.cross(U_, vi)); en = lambda t: T_ - U_*(.018 + .5*al*(1 - .35*t)) + vi*L_*t - Y*.020*t*t; BANDERA[:] = [en(0), en(.34), en(.68), en(1.0)]; pa = 'Casco'
    for k in range(3): pa = m.pieza(f'Bandera{k}', BANDERA[k], pa)
    m.pieza('Bandera', (0, 0, 0), 'Casco'); F_ = [[(en(i/8) + U_*al*.5*(1 - .55*i/8)*v, S_) for v in (-1, -.5, 0, .5, 1)] for i in range(9)]; tela(m, F_, .008, lambda u, v, c, nn: mz(G1, G2, .15 + .35*(int(u*8) % 2)) if .10 < v < .90 else R1, jit=.04)
    ft = lambda x, y: en(min(1, max(0, x/L_))) + U_*y*(1 - .55*min(1, max(0, x/L_)))
    for s in (1, -1):                                                                                                  # la patita pintada con el dedo, por los dos lados
        fs = superficie(lambda x, y, s=s: ft(x, y) + S_*(.0085 if s > 0 else -.0005), lambda x, y, s=s: ft(x, y) - S_*s); r = .034; x0 = .095
        for x, y, a, b in ((0, -.30, .62, .50), (-.80, .42, .22, .28), (-.28, .86, .24, .30), (.30, .84, .22, .30), (.82, .38, .22, .26)): placa(m, fs, [(x0 + (x + a*math.cos(t))*r, (y + b*math.sin(t))*r) for t in np.linspace(0, 2*math.pi, 11)[:-1]], du=.02, dv=.02, grosor=.003, col=lambda *q: R1, mat='Pelo', cara_interior=False, alza=.002, jit=0)
    B0, t1, t2 = BANDERA[0].copy(), .34, .68
    m.blandas['Bandera'] = lambda X_: ([f'Bandera{k}' for k in range(3)], (lambda t: (lambda a, b: np.stack([1 - a, a*(1 - b), a*b], 1))(np.clip((t - t1 + .16)/.32, 0, 1), np.clip((t - t2 + .16)/.32, 0, 1)))(((X_ - B0) @ vi)/L_))

def _ejes_arma(): d, n, s = EJES_MANO['I']; W0 = MUNECA*V(-1, 1, 1); return AGARRE(W0, d, n), uni(s), uni(d), uni(np.cross(uni(s), uni(d)))
ASA = V(-.065, .030, -.235)                                     # dónde se agarra, desde el centro de la puerta: (a lo ancho, a lo alto, hacia adelante)
def _ejes_puerta():
    """La puerta en reposo, colgada del brazo: (lugar del agarre, S a lo ancho, U hacia arriba, N hacia adelante, centro)."""
    d, n, s = EJES_MANO['D']; G = AGARRE(MUNECA, d, n); S, U = -uni(s), -uni(d); N = np.cross(S, U); return G, S, U, N, G - (S*ASA[0] + U*ASA[1] + N*ASA[2])
GANCHO = (.250, .366, -.128)                                    # de dónde cuelga el farol
def puerta_viva(m):
    G, S, U, N, c = _ejes_puerta(); al = MC.aldaba; MC.aldaba = lambda m, c, F, U, r: al(m, c, F, U, r, suelta='Argolla')
    try: q = puerta(m, c, N, U, luz=False, correas=False)
    finally: MC.aldaba = al
    m.piezas['Puerta'].update(pivote=G, padre='ManoD'); v = lambda x, y, z=0.0: q(x, y, -.066 - z); m.en('Puerta'); m.tubo([v(.250, .400, -.006), v(.250, .398, .050), v(.250, .372, .064), v(.250, .356, .052)], [.0105, .0095, .0090, .0070], A3, 'Metal', n=6)      # el gancho
    a = q(*GANCHO) + U*.014; m.pieza('Farol', a, 'Puerta'); farol(m, a, cae=-U, k=1.12, S=S)
    m.pieza('Asa', G, 'Puerta'); m.tubo([G - S*.112, G - S*.06, G, G + S*.06, G + S*.112], [.0185, .0205, .0215, .0205, .0185], lambda u, k, cc, n: L1 if k % 2 else L2, 'Pelo', n=8, jit=.05)                                                                                      # la correa: una barra forrada en cuero y sus dos tirantes; gira con la mano
    for x in (-.112, .112): m.tubo([G + S*x + N*z - S*x*.12*(z/.17) for z in (-.022, .020, .075, .130, .172)], [.0125, .0120, .0110, .0115, .0135], lambda u, k, cc, n: L1 if k % 2 else L2, 'Pelo', n=6, arriba=U, aplana=2.4); m.gema(G + S*x - N*.026, -N, .0190, .010, G1, 'Metal', n=7)

def maza_viva(m):
    """Se llama Mandoble, como el arma del Maine Coon: las herramientas y el juego la buscan con ese nombre."""
    G, a, f, n = _ejes_arma(); maza(m, G, a, f, suelta=True); m.piezas['Mandoble'] = m.piezas.pop('Maza'); m.orden[m.orden.index('Maza')] = 'Mandoble'; m.piezas['Mandoble'].update(pivote=G, padre='ManoI'); A = G - a*.376; m.pieza('Borla', A, 'Mandoble'); borla(m, A, f, n, random.Random(8))


# ------------------------------------------------------------------------------ armar todo
def materiales_vivos(m):
    MC.materiales(m); W = lambda n, b, e, f=1.0, r=.6: m.material(n, b, emis=e, fuerza=f, rug=r)
    W('Amor', (.12, .02, .03), (1.0, .16, .20)); W('Rabia', (.12, .02, .01), (1.0, .07, .03), 1.1); W('Agua', (.05, .10, .14), (.24, .62, 1.0), 1.0, .4); W('Sueno', (.03, .06, .14), (.17, .44, 1.0)); W('OroLuz', (.12, .07, .01), (1.0, .52, .045)); W('Aureola', (.12, .10, .04), (1.0, .78, .26), 1.25)
    W('Nieve', (.30, .34, .40), (.62, .80, 1.0), .8); m.material('Cristal', (.62, .62, .62), rug=.25); m.material('Pluma', (.70, .70, .70), rug=.7)

def armar(m):
    """Todo él con todo lo que se puede poner. Sin ranura va lo que es solo cuerpo: cara, melena, cola, manos y patas."""
    for d in (EJES_MANO, EJE_OJO, EJE_COM): d.clear()
    viste(m, lambda n, c: 'pantalones' if n == 'Cadera' else 'armadura', cuerpo, m); q = m.piezas['Cadera']['caras']; m.piezas['Cadera']['caras'] = []
    viste(m, 'sin_pantalones', PJ.caderas, m); m.piezas['Cadera']['caras'] += q; viste(m, 'sin_armadura', PJ.torso, m)
    cabeza_viva(m); antes = en_cara.__defaults__; en_cara.__defaults__ = (CARAS_,)                                     # lo que se pinta en la cara busca también los belfos, que ahora son piezas aparte
    try: orejas_vivas(m); [f(m, s) for f in (ojo_vivo, mancha) for s in (1, -1)]; arrugas(m); pelusa(m); detalles_cara(m)
    finally: en_cara.__defaults__ = antes
    ani = PJ.anillo
    for s in (1, -1):
        brazo(m, s, True); q = pierna(m, s, True); viste(m, 'armadura', PJ.brazo_pelo, m, s, False); viste(m, 'sin_armadura', PJ.brazo_pelo, m, s, True); viste(m, 'armadura', brazal, m, s); viste(m, 'armadura', hombrera, m, s)
        with reusa(m): viste(m, 'sin_armadura', PJ.hombro_peludo, m, s)
        for desnudo in (False, True):                                                                                  # los muslos cambian con los pantalones; de la rodilla para abajo, con los zapatos
            en_m = lambda t: m.act.startswith('Muslo') and t < .8; PJ.anillo = lambda m_, f, d, t, *a, **k: viste(m_, ('sin_pantalones' if desnudo else 'pantalones') if en_m(t) else 'sin_zapatos', ani, m_, f, d, t, *a, **k)
            try: PJ.pierna_pelo(m, s, desnudo)
            finally: PJ.anillo = ani
        viste(m, 'sin_zapatos', PJ.pata_pelo, m, s, TOBILLO[0]*s); viste(m, 'zapatos', bota, m, s, *q)
    viste(m, 'armadura', peto, m); viste(m, 'armadura', collar, m); [viste(m, 'pantalones', f, m) for f in (cinto, panio, colgados_vivos)]; viste(m, 'casco', casco_vivo, m); viste(m, 'sin_casco', PJ.jopo, m)
    melena_viva(m); viste(m, 'sin_armadura', lomo_vivo, m); cola_viva(m); viste(m, 'armadura', manta_viva, m); viste(m, 'arma', puerta_viva, m); viste(m, 'arma', maza_viva, m)
    import mastin_tibetano_adornos as AD; AD.epico(m); AD.legendario(m); AD.efectos(m); GV.EFECTOS = AD.EFECTOS; GV.LUCES_ = LUCES + ('Amor', 'Rabia', 'Agua', 'Sueno', 'Aureola', 'OroLuz', 'Nieve'); m.extra = {}

def efectos_de(m): return GV.efectos_de(m)
def construir(con_clips=True, escala=ESCALA, solo=None, luz_=90):
    m = Modelo(NOMBRE, 5); materiales_vivos(m); armar(m)
    if luz_: GV.luz(m, luz_)
    if con_clips: import mastin_tibetano_clips as K; K.animar(m, sys.modules[__name__], escala, solo)
    for q in m.piezas.values():
        q['pivote'] = q['pivote']*escala
        for f in q['caras']: f[0] = f[0]*escala
    m.escala = escala; return m
def desviste(m, puesto, ojos=0): return GV.desviste(m, puesto, (f'var_ojos_{ojos}',))

if __name__ == '__main__':
    import mastin_tibetano_vivo as G
    sal = next((a for a in sys.argv[1:] if not a.startswith('--')), '/tmp/mastin/vivo.glb'); op = {a[2:].split('=')[0]: a.split('=')[1] if '=' in a else '1' for a in sys.argv[1:] if a.startswith('--')}
    m = G.construir('quieto' not in op, solo=op['solo'].split(',') if 'solo' in op else None, luz_=int(op.get('luz', 40))); ro = {r: op.get('rareza', 'superior') for r in RANURAS if r not in op.get('sin', '').split(',')}; print(G.desviste(m, ro).escribir(sal, piel=True, sueltas=G.efectos_de(m)))
