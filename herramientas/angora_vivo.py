"""El Angora, corazón de ángel, para jugar con él: el boceto de angora.py hecho de piezas que se mueven, con la ropa de sus tres clases sobre un solo esqueleto.

    import angora_vivo as G; m = G.construir(True)            todo junto; angora_juego.py lo reparte: modelo.glb (Clérigo y lo de todos), mago.glb y arquero.glb

Qué cambia respecto del boceto (que era una estatua ya en su pose):
  cara       hocico, comisuras, colmillos, lengua, dos párpados por ojo, pupila que se agranda y ojos cerrados de contento: con eso gesticula
  pelo       la gola va en 8 gajos por vuelta y la nuca en 10, para que se erice y se meza; la cola son 9 tramos
  telas      falda, mangas y capas son tela de verdad (pano.py) sobre una grilla de huesos; la punta del sombrero y la de la capucha, cadenas
  ropa       lo que se pone y se saca va en su ranura: el material lleva su nombre detrás («Tela|armadura», «Tela|armadura_mago»)

Ranuras del juego: casco, armadura, pantalones, zapatos y arma; las del Clérigo, tal cual, y las de las otras dos clases con su nombre detrás. Las del pelo:
  sin_<ranura>              se ve cuando NO la lleva: el pelo que esa ropa tapa
  con_<ranura>              solo cuando sí, en cualquier clase (la gola corta adelante, para que se vea la ropa)
  con_<ranura>_suya, _mago, _arquero   lo que con esa ropa sigue a la vista: la sandalia deja ver los dedos, la bota no
  sin_armadura_ni_pantalones           cuando faltan las dos
«_epico» y «_legendario» son los adornos de esas rarezas. Sin nada puesto no lleva NADA. El esqueleto está en angora_huesos.py.
"""
import math, os, random, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import angora as A, angora_pelaje as PJ, angora_ropa as R
from angora import *
from angora import h_, H_, HC, KC
from angora_pelo import Peine, spl
from maine_coon import guedeja
from raton_ladron import bola, aro, disco, tela
from pano import Pano, elipsoide, capsula

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ESCALA = .78                                                    # del modelo a bloques, con porte 1 (como los demás gatos)
RANURAS = ('armadura', 'pantalones', 'zapatos', 'casco', 'arma')
CLASES = ('clerigo', 'mago', 'arquero')
SUF = {'clerigo': '', 'mago': '_mago', 'arquero': '_arquero'}     # cómo termina el nombre de las ranuras de cada clase
CLASE = os.environ.get('ANGORA', 'clerigo')                     # de cuál se saca la foto: ANGORA=mago python3 vista_rapida.py ...
W1_ = V(1, 1, 1)
sm = lambda x: (lambda q: q*q*(3 - 2*q))(np.clip(x, 0, 1))
EJE_COM = {}                                                    # eje alrededor del que gira cada comisura, para que siga la curva del hocico
N_COLA = 9

def viste(m, ranura, f, *a, **k):
    """Corre f y anota en qué ranura va cada cara nueva. ranura: un nombre, o una función (pieza, cara) -> nombre o None (siempre puesto)."""
    n0 = {n: len(q['caras']) for n, q in m.piezas.items()}; r = f(*a, **k)
    for n, q in m.piezas.items():
        for c in q['caras'][n0.get(n, 0):]: marca(m, c, ranura(n, c) if callable(ranura) else ranura)
    return r
def marca(m, c, s):
    if s and '|' not in c[3]: mt = c[3] + '|' + s; m.mats.setdefault(mt, m.mats[c[3]]); c[3] = mt
def copia(c, s, m): q = [np.array(c[0]), np.array(c[1]), np.array(c[2]), c[3].split('|')[0]]; marca(m, q, s); return q
def ranura_de(mat): return mat.split('|')[1] if '|' in mat else ''


class Reposo:
    """El cuerpo quieto, con las mismas preguntas que la Pose del boceto: así la ropa se dibuja igual que allá."""
    def __init__(s, m): s.m = m; s.P = s.pos = {n: q['pivote'].copy() for n, q in m.piezas.items()}; s.W = {n: np.eye(3) for n in m.piezas}; s.vi = np.zeros(3); s.sueltas = {}
    def mundo(s, n, x): return np.asarray(x, float).copy()
    def giro(s, n, d): return np.asarray(d, float).copy()
    def en(s, n, sup): return sup


# ------------------------------------------------------------------------------ la cara
CRANEO_ = CRANEO[:4] + [(.060, .008, .334, .275, .200), (.155, -.008, .304, .248, .150), (.225, -.028, .254, .205, .124), (.280, -.046, .190, .150, .104), (.312, -.058, .128, .095, .088)]          # el paladar va arriba: así la boca puede abrir
def color_cr(u, k, c, n):
    q = c - HC; return BOCA if n[1] < -.30 and q[2] > .02 and abs(q[0]) < .150 else A.color_cabeza(u, k, c, n)
def cabeza_viva(m):
    m.pieza('Cuello', (0, 1.430, .000), 'Torso'); m.loft([ovalo((0, y, z), X, Z, a, b, c, n=12, fase=.5) for y, z, a, b, c in ((1.330, -.010, .172, .140, .155), (1.420, .004, .158, .118, .148), (1.500, .025, .150, .070, .142), (1.590, .045, .156, .050, .150))], lambda u, k, c, n: C1 if n[2] > .2 else W4, jit=.04)
    m.pieza('Cabeza', (0, 1.530, .035), 'Cuello'); m.loft([ovalo(h_(0, y, z), X, Y, a, b, c, n=20, p=2.25, fase=.5) for z, y, a, b, c in CRANEO_], color_cr)
    for sg in (1, -1): m.loft([ovalo(h_(sg*x, y, z), X, Y, a, b, n=10, p=2.2, fase=.5) for z, x, y, a, b in ((-.060, .226, -.070, .060, .070), (.020, .226, -.078, .104, .114), (.115, .204, -.086, .106, .112), (.190, .162, -.092, .084, .084), (.242, .124, -.096, .046, .046))], lambda u, k, c, n: W1 if n[1] > .25 else (BOCA if n[1] < -.30 and abs(c[0]) < .140 and c[2] > HC[2] + .06 else C1), jit=.04)
    P = [(0, .150, .236), (0, .070, .274), (0, .000, .316), (0, -.044, .362), (0, -.060, .388)]; W_ = (.044, .053, .055, .051, .040); H_n = (.012, .028, .037, .039, .030); secs = []                      # el puente de la nariz, recto
    for i, (q, w, h) in enumerate(zip(P, W_, H_n)): a, b = np.array(P[max(0, i - 1)]), np.array(P[min(4, i + 1)]); S, N = marco(uni(b - a), Z + Y*.6); secs.append(ovalo(h_(*q), S, N, w, h, .05, n=10, p=2.4, fase=.5))
    m.loft(secs, lambda u, k, c, n: mz(W2, C1, min(1, max(0, .35 + u*.9))) if abs(n[0]) < .75 else mz(W2, C2, min(1, u*1.1)), jit=.04)
    m.tubo([h_(0, -.082, .402), h_(0, -.118, .402), h_(0, -.150, .392)], [.0068, .0078, .0086], U1, 'Piel', n=5)          # el surco de la nariz a la boca
    bola(m, h_(0, -.182, .000), (.120, .100, .076), mz(BOCA, U2, .7), 'Piel', n=10, jit=.03)                                # lo hondo de la garganta
    for sg, l in ((1, 'D'), (-1, 'I')):                                                                                   # el hocico levanta el labio de cada lado
        m.pieza('Hocico' + l, h_(sg*.066, -.048, .232), 'Cabeza'); m.loft([ovalo(h_(sg*x, y, z), X, Y, a, b, c, n=12, p=2.6, fase=.5) for z, x, y, a, b, c in ((.180, .056, -.094, .054, .048, .052), (.240, .068, -.100, .084, .066, .072), (.306, .071, -.104, .088, .070, .076), (.354, .066, -.106, .075, .059, .066), (.382, .057, -.106, .048, .038, .044))], lambda u, k, c, n: C1 if n[1] > .3 else C0, jit=.035)
    nariz(m); boca_viva(m); arrugas(m)

def boca_viva(m):
    m.en('Cabeza'); m.loft([ovalo(h_(0, y, z), X, Y, a, .024, n=10, fase=.5) for z, y, a in ((.060, -.130, .120), (.180, -.146, .120), (.290, -.150, .096), (.362, -.146, .054))], lambda u, k, c, n: BOCA if n[1] < 0 else ENCIA, 'Piel')
    for sg, l in ((1, 'D'), (-1, 'I')):
        L = linea([(.000, -.148), (.021, -.161), (.048, -.169), (.080, -.167)], n=3); P = m.pegar(['Hocico' + l, 'Cabeza'], [h_(sg*x, y, .70) for x, y in L], [-Z]*len(L)); m.en('Hocico' + l); m.trazo(P, .0118, .0075, U1, 'Piel', lambda u: 1.0)
        L = linea([(.074, -.168), (.098, -.160), (.120, -.146), (.138, -.126), (.150, -.106)], n=3); P = m.pegar(['Hocico' + l, 'Cabeza'], [h_(sg*x, y, .70) for x, y in L], [-Z]*len(L)); p0 = P[0][0]
        m.pieza('Comisura' + l, p0, 'Hocico' + l); EJE_COM[l] = uni(p0 - h_(sg*.076, -.098, .270)); m.trazo([(p + n*.003, n) for p, n in P], .0128, .0082, U1, 'Piel', lambda u: 1 - .76*u**1.3)          # la punta de la raya: sube o baja con el ánimo
        p = h_(sg*.054, -.150, .384); m.pieza('Colmillo' + l, p, 'Hocico' + l); m.loft([np.array([p + V(math.cos(t)*w, -y, math.sin(t)*w*.8 + .010*(y/.075)) for t in (2*math.pi*(q + .5)/7 for q in range(7))]) for y, w in ((-.012, .0160), (.004, .0165), (.034, .0125), (.060, .0060), (.075, .0008))], [C1, C0, C0, C0, C0], 'Piel', jit=.02, jit_p=.01)
        q = lambda u, dy, dz: labio(sg, u, dy, dz); n_ = V(-sg, .15, .3); m.pieza('Mejilla' + l, h_(sg*.140, -.150, .140), 'Cabeza')                                        # la piel de la comisura: se estira entre el labio y la quijada
        tela(m, [[(q(u, .014, -.012), n_) for u in (.55, .70, .85, 1.0)], [(h_(sg*x, -.180, z), n_) for x, z in ((.108, .262), (.128, .206), (.139, .146), (.140, .085))]], .008, lambda u, v, c, n: mz(ENCIA, BOCA, .45), 'Piel', jit=.03)
    m.blandas.update({'Mejilla' + l: (lambda P: (['Cabeza', 'Mandibula'], (lambda k: np.stack([k, 1 - k], 1))((P[:, 1] > HC[1] - .168).astype(float)))) for l in 'DI'})
    m.pieza('Dientes', h_(0, -.150, .340), 'Cabeza', .002)
    for sg in (1, -1):
        for x in (.011, .029): m.loft([biselada(h_(sg*x, -.156 - y, .366), X, Z, .0088*f, .0075*f, .4) for y, f in ((-.010, 1), (.014, 1), (.021, .7))], [C1, C0, C0], 'Piel', jit=.02)
        for z, L_ in ((.254, .034), (.200, .030)): m.gema(h_(sg*(.124 + (.254 - z)*.2), -.158, z), -Y, .015, L_, C0, 'Piel', n=6)
    m.pieza('Mandibula', h_(0, -.120, .060), 'Cabeza')
    m.loft([ovalo(h_(0, y, z), X, Y, a, b, c, n=12, p=2.4, fase=.5) for z, y, a, b, c in ((.020, -.190, .140, .030, .050), (.110, -.202, .148, .030, .056), (.200, -.211, .128, .034, .054), (.280, -.214, .098, .038, .050), (.336, -.212, .068, .037, .042), (.364, -.208, .036, .024, .026))], lambda u, k, c, n: BOCA if n[1] > .92 else mz(C1, C0, .4), jit=.04)
    for sg in (1, -1): m.tubo([h_(sg*x, y, z) for x, y, z in ((.132, -.172, .110), (.118, -.178, .200), (.092, -.180, .276), (.060, -.180, .330), (.0, -.182, .350))], [.007, .009, .009, .009, .008], U1, 'Piel', n=5)
    az = random.Random(12)
    for j, (z, L, W) in enumerate(((.328, .095, .036), (.274, .130, .056), (.210, .145, .076), (.146, .135, .092))):                                                             # la barbita
        for i, x in enumerate((-1, -.34, .34, 1) if j % 2 else (-.7, 0, .7)): m.mechon(h_(x*W*.86, -.240, z), (x*.34, -1, .10 - .10*j), L*(1 - .22*abs(x))*az.uniform(.92, 1.08), .030, .019, C1, C0, arriba=(x*.4, .1, 1), dobla=(-x*.1, 0, -.35), quilla=.5, perfil=((0, .95), (.35, 1), (.72, .58), (1, 0)))
    m.pieza('DientesB', h_(0, -.176, .310), 'Mandibula', .002)
    for sg in (1, -1):
        p = h_(sg*.053, -.172, .310); m.loft([np.array([p + V(math.cos(t)*w, y, math.sin(t)*w*.8) for t in (2*math.pi*(q + .5)/7 for q in range(7))]) for y, w in ((-.010, .0165), (.020, .0145), (.050, .0080), (.070, .0008))], [C1, C0, C0, C0], 'Piel', jit=.02)
        m.loft([biselada(h_(sg*.018, -.176 + y, .327), X, Z, .0135*f, .0075*f, .4) for y, f in ((-.006, 1), (.014, 1), (.020, .7))], [C1, C0, C0], 'Piel', jit=.02)
    cl = lambda u, k, c, n: mz(LENGUA, K2, .55) if abs(c[0]) < .016 and n[1] > .5 else mz(K2, LENGUA, .75)
    m.pieza('Lengua0', h_(0, -.145, .060), 'Mandibula'); m.loft([ovalo(h_(0, y, z), X, Y, a, b, c, n=12, p=2.3, fase=.5) for z, y, a, b, c in ((.030, -.146, .046, .018, .018), (.110, -.140, .070, .020, .020), (.190, -.140, .078, .020, .020), (.225, -.142, .073, .017, .016))], cl, 'Piel', jit=.03)
    m.pieza('Lengua1', h_(0, -.142, .195), 'Lengua0'); m.loft([ovalo(h_(0, y, z), X, Y, a, b, c, n=12, p=2.3, fase=.5) for z, y, a, b, c in ((.180, -.142, .076, .018, .018), (.245, -.145, .073, .017, .015), (.296, -.150, .055, .014, .012), (.325, -.152, .026, .009, .007))], cl, 'Piel', jit=.03)
    c = h_(0, -.190, .372); m.pieza('BocaO', c, 'Cabeza', .002); q = lambda z, k: ovalo(c + Z*z, X, uni(Y - Z*.35), .031*k, .026*k, .033*k, n=12, p=2.1, fase=.5)                                   # la boca chiquita y redonda de cuando algo lo deja sin palabras
    m.loft([q(-.03, 1.18), q(.018, 1.16), q(.024, .98)], mz(C1, K1, .35), 'Piel', jit=0); m.loft([q(.0235, .98), q(.004, .80)], BOCA, 'Piel', tapas=(False, True), jit=0); m.loft([q(.010, .56) - Y*.008, q(.020, .34) - Y*.010], LENGUA, 'Piel', jit=0)

def arrugas(m):
    """Se le marcan sobre la nariz cuando muestra los dientes."""
    m.pieza('Arrugas', h_(0, .040, .290), 'Cabeza', .002)
    for sg in (1, -1):
        for j, (y0, y1) in enumerate(((-.012, .022), (.026, .062), (.064, .098))): m.trazo(m.pegar(['Cabeza'], [h_(sg*x, y0 + (y1 - y0)*t, .8) for x, t in ((.020, 0), (.043, .40), (.068, .86), (.090, 1.0))], [-Z]*4), .0085 - .001*j, .008, W5, 'Pelo', lambda w: math.sin(math.pi*(.12 + .76*w)))

AIRE_P = .005                                                   # cuánto más afuera va el párpado, para que la pupila grande quepa debajo
def ojo_vivo(m, sg):
    """El ojo del boceto: metido en la cuenca, con la pupila aparte (se afina o se agranda) y un párpado de abajo que sube cuando sonríe. El izquierdo (D) es ámbar; el derecho (I), azul."""
    l = 'D' if sg > 0 else 'I'; z = '' if sg > 0 else 'Z'; p, _ = en_cara(m, sg*31, 9); n = uni(V(sg*.40, .10, 1)); R_ = .138; c = p + n*.006 - n*(R_ - .026); s = uni(np.cross(Y, n)); u = np.cross(n, s); EJE_OJO[l] = (c, n, s, u, R_)
    q3 = lambda x, y, r: c + (n*math.cos(x)*math.cos(y) + s*math.sin(x)*math.cos(y) + u*math.sin(y))*r
    def tapa(ang, r, col, mat, off=(0, 0), ex=1.0, ey=1.0, n_=18, anillos=(1, .66, .30), jit=.01, corte=None):
        def q(f):
            o = []
            for k in range(n_): a = 2*math.pi*(k + .5)/n_; x, y = math.cos(a)*ex*ang*f + off[0], math.sin(a)*ey*ang*f + off[1]; x, y = corte(x, y) if corte else (x, y); o.append(q3(math.radians(x), math.radians(y), r))
            return np.array(o)
        m.loft([q(f) for f in anillos], col, mat, (False, True), jit, .0)
    almendra = lambda k: lambda x, y: (x, max(-24*k*math.sqrt(max(0, 1 - (x/(37*k))**2))**.8 + x*sg*.20, min(y + x*sg*.12, 27*k*math.sqrt(max(0, 1 - (x/(37*k))**2))**.7 + x*sg*.24)))
    m.pieza('Ojo' + l, c, 'Cabeza'); tapa(40.5, R_ + .004, U2, 'Pelo', anillos=(1, .9), corte=almendra(1.17)); tapa(35, R_ + .009, W1_, 'Iris' + z, corte=almendra(1.0)); tapa(29, R_ + .0115, W1_, 'IrisMedio' + z, (0, -3.5), ey=.86, corte=almendra(.96)); tapa(20, R_ + .0135, W1_, 'IrisLuz' + z, (0, -7.0), ex=1.15, ey=.70, corte=almendra(.90))
    tapa(6.6, R_ + .0220, C0, 'Brillo', (-sg*3 + 9.5, 10.5), n_=8, anillos=(1, .5)); tapa(3.0, R_ + .0220, C0, 'Brillo', (-sg*3 - 8.0, -9.0), n_=6, anillos=(1, .5))
    m.pieza('Pupila' + l, c, 'Cabeza'); raya = lambda x, y: (max(-11.0*(1 - (abs(y)/25)**1.8), min(11.0*(1 - (abs(y)/25)**1.8), x)) - sg*3.0, y - .5); tapa(24, R_ + .0162, U2, 'Pelo', ex=.7, anillos=(1, .74, .46, .20), corte=raya)
    m.pieza('PupilaG' + l, q3(-math.radians(sg*3.0), math.radians(-.5), R_ + .0178), 'Pupila' + l, .002); tapa(21.5, R_ + .0178, U2, 'Pelo', (-sg*3.0, -.5), ex=.92, anillos=(1, .76, .52, .28, .1))           # la redonda: nace detrás de la raya y la ensancha cuando está oscuro o se enternece
    m.pieza('Parpado' + l, c, 'Cabeza'); rr = R_ + .018 + AIRE_P; filas = []
    for e, k0 in ((32, 1.012), (36, 1.014), (43, 1.000), (53, .986), (64, .958), (78, .915), (96, .85), (112, .74), (129, .52)):
        f = []
        for x, k1 in ((-62, .70), (-54, .90), (-44, 1), (-33, 1), (-22, 1), (-11, 1), (0, 1), (11, 1), (22, 1), (33, 1), (44, 1), (54, .90), (62, .70)): xx = math.radians(x); y = math.radians(e - (.0048*x*x if e < 45 else .002*x*x) + x*sg*(.035 if e < 45 else .02)); d = s*math.sin(xx) + (n*math.cos(y) + u*math.sin(y))*math.cos(xx); f.append((c + d*rr*k0*k1, d))
        filas.append(f)
    tela(m, filas, .008, lambda uu, v, cc, nor: U1 if uu < .16 else (W4 if uu < .28 else mz(PARP0, PARP1, min(1, (uu - .28)*1.5 + .55*max(0, abs(v - .5)*2 - .55)))), jit=.05)                               # claro en el filo y en sombra hacia la cuenca: así se hunde en vez de saltar
    m.pieza('ParpadoB' + l, c, 'Cabeza'); rr = R_ + .017 + AIRE_P*.8; filas = []                                          # el de abajo: escondido hasta que sonríe con los ojos
    for e, k0 in ((-37, 1.004), (-42, 1.002), (-54, .982), (-68, .945), (-84, .87)):
        f = []
        for x, k1 in ((-56, .84), (-42, .97), (-28, 1), (-14, 1), (0, 1), (14, 1), (28, 1), (42, .97), (56, .84)): xx = math.radians(x); y = math.radians(e + .0050*x*x + x*sg*.10); d = s*math.sin(xx) + (n*math.cos(y) + u*math.sin(y))*math.cos(xx); f.append((c + d*rr*k0*k1, d))
        filas.append(f)
    tela(m, filas, .007, lambda uu, v, cc, nor: U1 if uu < .22 else mz(PARP0, C1, .5), jit=.05)
    m.en('Cabeza'); q = []                                                                                             # la ojera clara: le abre la mirada
    for x in np.linspace(-33, 33, 9): y = -31*math.sqrt(max(0, 1 - (x/46)**2)) + x*sg*.20; a, b = math.radians(x), math.radians(y); d = n*math.cos(a)*math.cos(b) + s*math.sin(a)*math.cos(b) + u*math.sin(b); q.append((c + d*(R_ + .002), d))
    m.trazo(q, .018, .012, C0, 'Pelo', lambda w: .35 + .75*math.sin(math.pi*w))
    # ojos cerrados: de contento (^ ^) y serenos, como quien reza
    D = lambda x, y: s*math.sin(x)*math.cos(y) + n*math.cos(x)*math.cos(y) + u*math.sin(y); R2_ = R_ + .031
    for nom, P in (('Feliz', ((-34, -13), (-26, -3), (-15, 6), (0, 10), (15, 6), (26, -3), (34, -13))), ('Sereno', ((-34, 5), (-26, -4), (-15, -10), (0, -12), (15, -10), (26, -4), (34, 5)))):
        m.pieza(nom + l, c, 'Cabeza', .002); tela(m, [[(c + D(math.radians(x), math.radians(y))*R2_*(1 - .05*(abs(x)/44)**4), D(math.radians(x), math.radians(y))) for x in np.linspace(-44, 44, 11)] for y in np.linspace(40, -36, 8)], .004, lambda uu, v, cc, nn: mz(PARP1, PARP0, min(1, max(0, uu*1.5))), jit=.04); q = []
        for x, y in P: a, b = math.radians(x), math.radians(y + x*sg*.14); q.append(c + (s*math.sin(a) + (n*math.cos(b) + u*math.sin(b))*math.cos(a))*(R2_ + .008))
        m.tubo(q, [.008, .013, .0160, .0170, .0160, .013, .008], U2, 'Pelo', n=6, jit=0)

def bigotes_vivos(m):
    for sg, l in ((1, 'D'), (-1, 'I')):
        m.pieza('Bigotes' + l, h_(sg*.112, -.105, .316), 'Hocico' + l)
        for x, y, z, a, b, L in ((.117, -.076, .336, .30, .16, .44), (.128, -.098, .323, .10, .02, .50), (.126, -.120, .313, -.12, -.16, .47), (.115, -.140, .309, -.34, -.34, .38)):
            p = h_(sg*x, y, z); q = [p + V(sg*L*t, L*(a*t - (a - b)*t*t*.5 - .10*t*t), -.22*L*t - .16*L*t*t) for t in np.linspace(0, 1, 7)]; m.en('Bigotes' + l); m.tubo(q, [.0046*(1 - t)**.7 + .0006 for t in np.linspace(0, 1, 7)], C0, 'Pelo', n=4, jit=.0)
            r = m.pegar(['Hocico' + l], [p + V(sg*.2, 0, .12)], [V(-sg*.2, 0, -.12)])[0]
            if r: m.en('Hocico' + l); m.gema(r[0], r[1], .0075, .003, W5, 'Pelo', n=5)
        m.en('Cabeza')
        for a, b, L in ((.35, .8, .22), (.62, .62, .20)): p, n = en_cara(m, sg*26, 41); q = [p + n*.01 + V(sg*L*a*t, L*b*t, L*.7*t - L*.75*t*t) for t in np.linspace(0, 1, 6)]; m.tubo(q, [.0038*(1 - t)**.7 + .0006 for t in np.linspace(0, 1, 6)], C0, 'Pelo', n=4, jit=0)
        m.pieza('Rubor' + l, en_cara(m, sg*48, -13)[0], 'Cabeza', .002)                                                  # cachetes colorados: solo cuando se enternece
        for da in (-7, 0, 7): q = [en_cara(m, sg*(47 + da) + sg*dx, -9 + dy) for dx, dy in ((3.2, 5.5), (0, 0), (-3.2, -5.5))]; m.trazo([(p + n*.014, n) for p, n in q], .0135, .010, K0, 'Piel', lambda w: math.sin(math.pi*(.2 + .6*w)))


# ------------------------------------------------------------------------------ el pelo que se mueve
GOLA = {}                                                       # gajo -> (ángulo, hacia afuera): para erizarla
def capas(ropa): return [(a, b, ra + (.036 if ropa and i >= 3 else 0), rb + (.036 if ropa and i >= 3 else 0)) for i, (a, b, ra, rb) in enumerate(capsulas(Reposo_))]
class _R:
    mundo = staticmethod(lambda n, x: np.asarray(x, float))
Reposo_ = _R()
def gajos(m):
    GOLA.clear()
    for k in range(8):
        g = 45*k; d = polar(g); m.pieza(f'Gola{k}', V(d[0]*.185, 1.365, .005 + d[2]*.150), 'Torso'); GOLA[f'Gola{k}'] = (g, d); m.pieza(f'Gorja{k}', V(d[0]*.165, 1.498, .023 + d[2]*.145), 'Cuello'); GOLA[f'Gorja{k}'] = (g, d)
    for sg, l in ((1, 'D'), (-1, 'I')): m.pieza('Patilla' + l, h_(sg*.270, .040, -.040), 'Cabeza'); m.pieza('PatillaB' + l, h_(sg*.225, -.150, .050), 'Cabeza')
    for p_, y0 in (('A', .200), ('B', .020)):
        for c in range(5): d = polar(108 + 144*(c + .5)/5); m.pieza(f'Nuca{p_}{c}', h_(d[0]*.19, y0, -.040 + d[2]*.19), 'Cabeza')
    m.pieza('Copete', h_(.010, .240, .080), 'Cabeza')
def gola_viva(m, ropa):
    """La gola del boceto, cada mata en su gajo. ropa: la que se peina encima de la armadura, corta adelante para que se vea lo que lleva y sin las matas que quedarían debajo de la capa."""
    az = random.Random(23); pe = Peine(capas(ropa)); adelante = .26 if ropa else 1.0
    for j, (pz, y, z, a, f, b, N, La, Ll, Lt, w, ab, mg) in enumerate((('Gola', 1.330, .004, .205, .165, .165, 14, .400, .240, .170, .054, .30, .006), ('Gola', 1.392, .006, .180, .148, .155, 14, .400, .270, .200, .056, .55, .022), ('Gorja', 1.462, .016, .170, .146, .155, 13, .350, .290, .230, .054, .80, .044), ('Gorja', 1.530, .030, .168, .145, .155, 12, .270, .290, .240, .050, 1.0, .066))):
        for i in range(N):
            g = 360*(i + (.5 if j % 2 else 0))/N + az.uniform(-4, 4); d = polar(g); c = math.cos(math.radians(g))
            if ropa and c < -.60 and j < 2: continue
            q = V(d[0]*a, y, z + d[2]*(f if c > 0 else b)); L = (Ll + (La - Ll)*adelante*max(0, c)**1.6 + (Lt - Ll)*max(0, -c)**1.5); ab_ = ab*(1 - .40*max(0, c)**2); u, v = (NIEVE[i % 2] if c > .55 else CLARO[(i + j) % 3]) if (i + j) % 3 else PERLA[(i + j) % 3 if c < .55 else 1]
            m.en(f'{pz}{int(round(g/45)) % 8}'); az.random(); PJ.mata(m, pe, q - d*.030, uni(d*(.75 + ab_) + Y*(.10*ab_ - .30)), uni(-Y + d*(.18 + .22*ab_) - X*d[0]*max(0, c)*.55), uni(d + Y*.55), L, w, u, v, az, (mg*.3, mg + .012))
def patillas(m):
    az = random.Random(24); pc = Peine(capas(True))
    for sg, l in ((1, 'D'), (-1, 'I')):
        for x, y, z, dx, dy, dz, L, a, b in ((.300, .130, -.050, 1, .30, -.55, .180, W4, W1), (.322, .070, -.030, 1, .10, -.50, .225, W3, W0), (.330, .005, -.015, 1, -.12, -.46, .265, W4, W1), (.322, -.060, .000, 1, -.34, -.42, .290, W3, W0), (.298, -.120, .020, .95, -.62, -.36, .290, C2, C0), (.258, -.170, .045, .80, -.90, -.24, .270, C2, C0), (.205, -.205, .080, .55, -1, -.10, .240, C1, C0), (.310, .040, -.120, 1, .05, -.8, .250, W5, W2), (.312, -.050, -.110, 1, -.25, -.8, .280, W4, W1), (.280, -.140, -.090, .9, -.6, -.6, .280, W4, W1)):
            m.en(('PatillaB' if y < -.10 and z > 0 else 'Patilla') + l); d = V(sg*dx, dy, dz); reparte(m, ('sin_casco', 'con_casco_suya', 'con_casco_mago') if z < -.02 else (None,), PJ.mata, m, pc, h_(sg*x*.90, y, z), uni(d + Y*.10), uni(d*.45 - Y*.85), uni(V(sg*.6, .35, .75)), L, .045, a, b, az, (-.02, .012))
def nuca_viva(m, sobre=False, pisos='AB'):
    """La nuca en cinco columnas por dos pisos. sobre: peinada por encima de la capa."""
    az = random.Random(12); caps = capas(sobre)
    if sobre: caps += [(V(x, 1.29, -.075), V(x*1.25, .96, -.105), .238, .240) for x in (-.13, 0, .13)] + [(V(x, 1.31, -.105), V(x*1.1, .98, -.150), .220, .236) for x in (-.13, 0, .13)]
    pe = Peine(caps)
    for j, (y, r, zz, L, nn, w) in enumerate(((.235, .150, .95, .330, 5, .056), (.180, .225, .95, .350, 6, .060), (.090, .268, .92, .330, 7, .060), (-.020, .280, .90, .280, 7, .058), (-.125, .245, .90, .230, 7, .054))):
        for i in range(nn):
            t = (i + (.25 if j % 2 else .5))/nn; d = polar(108 + 144*t); u, v = (CLARO[0], PERLA[0], CLARO[1], CLARO[2], PERLA[2])[(i*2 + j) % 5]; pz = 'A' if j < 2 else 'B'; k = az.uniform(.90, 1.10); m.en(f'Nuca{pz}{min(4, int(t*5))}')
            if pz in pisos: PJ.mata(m, pe, h_(d[0]*r, y, -.040 + d[2]*r*zz), uni(d*.9 + Y*(.40 - .14*j)), uni(d*(.40 - .04*j) - Y + V((t - .5)*-.5, 0, 0)), uni(d + Y*.7), L*k, w, u, v, az, (-.02, .030 + .008*(4 - j)))
def jopo_vivo(m, k=1.0, filas=(0, 99)):
    """El jopo del boceto: las cuatro primeras vueltas se mueven solas (Copete), las de atrás van pegadas al cráneo. k menor que 1: aplastado, el que asoma del sombrero."""
    antes = m.pieza, m.act
    for j0, j1, pz in ((0, 4, 'Copete'), (4, 9, 'Cabeza')):
        a, b = max(j0, filas[0]), min(j1, filas[1])
        if a >= b: continue
        q = Modelo('jopo', 5); q.piezas, q.orden, q.mats, q.az = {}, [], m.mats, random.Random(m.az.random()); PJ.jopo(q, Reposo(m), V(0, 0, 0), k); C_ = q.piezas['Copete']['caras']; m.en(pz)
        # cada guedeja mide lo mismo: se reparten por el orden en que se hicieron
        nn = (3, 4, 5, 5, 5, 6, 6, 6, 5) if k >= 1 else (3, 4, 5); tot = sum(nn); por = len(C_)//tot; assert por*tot == len(C_), (len(C_), tot); i0, i1 = sum(nn[:a])*por, sum(nn[:min(b, len(nn))])*por; m.piezas[pz]['caras'] += C_[i0:i1]

COLA_R = [V(0, .845, -.165), V(.030, .748, -.330), V(.130, .700, -.500), V(.310, .730, -.620), V(.490, .880, -.650), V(.590, 1.110, -.625), V(.640, 1.360, -.600), V(.740, 1.580, -.600)]
def curva_cola(): X_ = np.array(spl(COLA_R, 240)); s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(X_, axis=0), axis=1))]); return lambda u: np.array([np.interp(u*s[-1], s, X_[:, k]) for k in range(3)])
JUNTAS = [curva_cola()(i/N_COLA) for i in range(N_COLA + 1)]
RR_COLA = lambda u: float(np.interp(u, (0, .08, .22, .45, .70, .88, 1), (.046, .060, .086, .108, .106, .076, .026)))
def cola_viva(m):
    """El plumero más grande de todos los gatos, en nueve tramos. «ColaE» es el pelo parado del susto: escondido hasta que hace falta."""
    f = curva_cola(); az = random.Random(31); K = 27; X_ = [f(i/K) for i in range(K + 1)]; rr = RR_COLA; N = Z; M = []; pa = 'Cadera'; tr = lambda u: min(N_COLA - 1, int(max(0, u)*N_COLA + 1e-6))
    for i in range(N_COLA): pa = m.pieza(f'Cola{i}', JUNTAS[i], pa)
    for i, x in enumerate(X_): d = uni(X_[min(K, i + 1)] - X_[max(0, i - 1)]); S, N = marco(d, N); M.append((x, d, S, N))
    osc = lambda u: u < .94 and (u*8.4) % 1 > .52
    for i in range(N_COLA):                                                                                            # el cuerpo de la cola: cada tramo entra un poco en el que sigue
        a, b = i/N_COLA, (i + 1)/N_COLA; m.en(f'Cola{i}'); secs = []
        for u in np.linspace(a - .012 if i else 0, b + .030 if i < N_COLA - 1 else 1, 4): j = min(K - 1, int(min(K, max(0, u*K)))); secs.append(ovalo(f(u), M[j][2], M[j][3], rr(u)*.84, rr(u)*.84, n=9, p=2.1, fase=.5))
        m.loft(secs, lambda u, q, c, n: W3, jit=.04)
    for i in range(1, K + 1):
        x, d, S, N_ = M[i]; u = i/K; r = rr(u); n = 8 if u < .2 else 12; L = float(np.interp(u, (0, .10, .24, .50, .82, 1), (.110, .170, .260, .330, .330, .280))); o = osc(u + .02); m.en(f'Cola{tr(u - .03)}')
        for h in range(n):
            t = 2*math.pi*(h + (.5 if i % 2 else 0))/n; e = S*math.cos(t) + N_*math.sin(t); a, b = (((W3, W1), (W4, W1), (W3, W1)) if o else ((W2, W0), (W2, W0), (W3, W0)))[(h + i) % 3]
            guedeja(m, x + e*r*.55 - d*.02, uni(d*.60 + e*.95), uni(d*1.0 + e*.50), e, L*az.uniform(.88, 1.12), .047*(.86 + .40*r/.108), .025, a, b, ese=.18)
    x, d, S, N_ = M[-1]; m.en(f'Cola{N_COLA - 1}'); [guedeja(m, x + (S*a + N_*b)*.02, uni(d + (S*a + N_*b)*.4), uni(d + (S*a + N_*b)*.12), S*a + N_*b + Z*.01, .32, .044, .022, W3, W0) for a, b in ((1, 0), (-.5, .8), (-.5, -.8), (0, 0))]
    for i in range(1, N_COLA):
        m.pieza(f'ColaE{i}', (JUNTAS[i] + JUNTAS[i + 1])/2, f'Cola{i}', .002)
        for h in (.25, .75):
            u = (i + h)/N_COLA; x, d, S, N_ = M[int(u*K)]; x = f(u); r = rr(u)
            for k in range(11): t = 2*math.pi*(k + h)/11; e = S*math.cos(t) + N_*math.sin(t); m.mechon(x + e*r*.7, uni(e + d*.10), .36*az.uniform(.85, 1.15), .042, .030, W4 if osc(u) else W3, W0, arriba=d, quilla=1.0, perfil=((0, .8), (.35, 1), (.75, .5), (1, 0)))


# ------------------------------------------------------------------------------ el cuerpo, y qué ropa tapa cada parte
NADIE = 'sin_armadura_ni_pantalones'
def reparte(m, ranuras, f, *a, **k):
    """Corre f y deja lo que hizo en la primera ranura, con una copia en cada una de las otras."""
    n0 = {n: len(q['caras']) for n, q in m.piezas.items()}; f(*a, **k)
    for n, q in m.piezas.items():
        L = q['caras'][n0.get(n, 0):]
        for r in ranuras[1:]: q['caras'] += [copia(c, r, m) for c in L]
        for c in L: marca(m, c, ranuras[0])
S_, SA = 'sin_armadura', ('sin_armadura',)
PELO = dict(torso=SA, pechera=SA, alitas=SA, brazos=SA, antebrazos=SA, punos=(S_, 'con_armadura_suya', 'con_armadura_mago'), caderas=(NADIE,), caderas2=('sin_pantalones',), muslos=('sin_pantalones', 'con_pantalones_arquero'), canillas=('sin_zapatos', 'con_zapatos_suya', 'con_zapatos_mago'),
            tobillos=('sin_zapatos',), patas=('sin_zapatos',))    # el pelo de cada parte: en qué casos se ve
LISO = {**{n: SA for n in ('Torso', 'Pecho', 'HombroD', 'HombroI', 'BrazoD', 'BrazoI')}, 'Cadera': (NADIE,), **{n + l: ('sin_zapatos', 'con_zapatos_suya') for n in ('Pie', 'Garra') for l in 'DI'}, **{n + 'D': (S_, 'con_armadura_suya', 'con_armadura_mago') for n in ('Mano', 'Dedos', 'Puntas', 'Pulgar')}}       # y lo de abajo del pelo. La mano izquierda del arquero va con guante
def cuerpo_vivo(m):
    cuerpo(m); cabeza_viva(m); [oreja(m, s) for s in (1, -1)]; [f(m, s) for f in (ojo_vivo, ceja) for s in (1, -1)]; pelusa(m); bigotes_vivos(m); [f(m, s) for f in (brazo, pierna) for s in (1, -1)]
    for n, L in LISO.items():
        C_ = [c for c in m.piezas[n]['caras']]
        for r in L[1:]: m.piezas[n]['caras'] += [copia(c, r, m) for c in C_]
        for c in C_: marca(m, c, L[0])
    PJ.FINO = True
    try: pelaje(m)
    finally: PJ.FINO = False
    for n in [n for n in m.orden if n.startswith('Pelo.')]:                                                                # el pelo pasa a ser parte de su hueso, en la ranura de lo que lo tapa
        _, parte, hueso = n.split('.'); L = PELO[parte]; C_ = m.piezas[n]['caras']
        for r in L[1:]: m.piezas[hueso]['caras'] += [copia(c, r, m) for c in C_]
        for c in C_: marca(m, c, L[0])
        m.piezas[hueso]['caras'] += C_; del m.piezas[n]; m.orden.remove(n)
    gajos(m); viste(m, S_, gola_viva, m, False); viste(m, 'con_armadura', gola_viva, m, True); patillas(m); cola_viva(m)
    viste(m, 'sin_casco', nuca_viva, m); viste(m, 'con_casco_suya', nuca_viva, m, True); viste(m, 'con_casco_mago', nuca_viva, m, True, 'B')
    reparte(m, ('sin_casco', 'con_casco_suya'), jopo_vivo, m); viste(m, 'con_casco_mago', jopo_vivo, m, .30); viste(m, 'con_casco_arquero', jopo_vivo, m, filas=(0, 3))


# ------------------------------------------------------------------------------ pesos: la ropa que se dobla reparte su peso entre varios huesos
from scipy.spatial import cKDTree
from esfinge_vivo import Campo, Aro                             # la grilla de huesos de una tela y la tela en anillo: las del Esfinge
def limpia(B, W):
    """Junta los huesos repetidos y deja a lo más cuatro por punto."""
    u = list(dict.fromkeys(B)); Q = np.zeros((len(W), len(u))); [np.add.at(Q, (slice(None), u.index(b)), W[:, k]) for k, b in enumerate(B)]
    if len(u) > 4: k = np.argsort(-Q, 1)[:, 4:]; np.put_along_axis(Q, k, 0.0, 1)
    return u, Q/np.maximum(1e-9, Q.sum(1, keepdims=True))
def blanda(m, n, f): m.piezas[n].update(padre=NOMBRE, pivote=np.zeros(3)); m.blandas[n] = lambda P: limpia(*f(np.asarray(P, float)))
def rigida(m, n, madre, pivote=None): m.piezas[n].update(padre=madre, pivote=np.asarray(m.piezas[madre]['pivote'] if pivote is None else pivote, float).copy())
def nuevas(m, f, *a, **k): n0 = set(m.piezas); f(*a, **k); return [n for n in m.orden if n not in n0]
def mezcla_pesos(A_, B_, k):
    """k: cuánto manda el segundo reparto en cada punto."""
    (a, w), (b, v) = A_, B_; k = np.asarray(k, float)[:, None]; return list(a) + list(b), np.concatenate([w*(1 - k), v*k], 1)
def w_tronco(P):
    """La ropa pegada al cuerpo: entre la cadera y el torso, y cerca del hombro se va un poco con el brazo."""
    x, y = P[:, 0], P[:, 1]; ax = np.abs(x); d = x > 0; c = 1 - sm((y - .855)/.15); pe = sm((y - 1.06)/.16)*(1 - c); h = .70*sm((ax - .11)/.15)*sm((y - 1.16)/.12); b = .30*sm((ax - .20)/.10)*sm((y - 1.10)/.12); k = np.clip(1 - h - b, 0, 1)
    return ['Cadera', 'Torso', 'Pecho', 'HombroD', 'HombroI', 'BrazoD', 'BrazoI'], np.stack([c*k, (1 - c - pe)*k, pe*k, h*d, h*~d, b*d, b*~d], 1)
def w_pie(l):
    """El zapato: la caña sigue a la canilla y la punta se dobla con los dedos."""
    def f(P): y, z = P[:, 1], P[:, 2]; c = sm((y - .125)/.075); g = sm((z - .075)/.055)*(1 - c); return ['Pie' + l, 'Canilla' + l, 'Garra' + l], np.stack([1 - c - g, c, g], 1)
    return f

# ------------------------------------------------------------------------------ las telas de verdad
TELAS = {}                                                      # nombre -> lo que hace falta para simularla: plano, agarre, X0, campo, memoria
def lee(P, y, x, anillo):
    """La grilla del diseño leída en un punto cualquiera."""
    F, C_ = P.shape[:2]; y = min(F - 1.0001, max(0, y)); i = int(y); a = y - i; x = x % C_ if anillo else min(C_ - 1.0001, max(0, x)); j = int(x) % C_; b = x - int(x); j2 = (j + 1) % C_ if anillo else min(C_ - 1, j + 1); return (P[i, j]*(1 - b) + P[i, j2]*b)*(1 - a) + (P[i + 1, j]*(1 - b) + P[i + 1, j2]*b)*a
FF, CF = 9, 18; FHF, CHF = (0, 2, 5, 8), tuple(range(0, 18, 2))
def campo_falda(m, P, memoria=(0, 40, 26, 18, 13, 9, 7, 5.5, 4.5)):
    """Una sola grilla mueve la falda y todo lo que cuelga encima. P: la del diseño, con sus pliegues; la que se simula va sin ellos."""
    nf, nc = P.shape[:2]; w = max(1, int(round(nc*20/360))); Q = sum(np.roll(P, k, 1) for k in range(-w, w + 1))/(2*w + 1); X0 = np.array([[lee(Q, f*(nf - 1)/(FF - 1), c*nc/CF, True) for c in range(CF)] for f in range(FF)]); p = nueva_falda(X0); c = Campo('Falda', X0, FHF, CHF, 'Cadera', anillo=True); c.huesos(m, p.marcos(FHF, CHF, X0)); TELAS['Falda'] = dict(plano=X0, agarre=X0[0].copy(), X0=X0, campo=c, memoria=np.array(memoria, float))
def nueva_falda(X0, abre=1.60):
    """La falda tiene pliegues: cuando una pierna la empuja se abren y da más vuelo del que se ve. A lo ancho, entonces, puede estirarse hasta `abre` veces sin resistirse, cada vez más hacia el ruedo."""
    p = Aro(X0, **FALDA_P); F, C_ = X0.shape[:2]; f, c = np.divmod(p.ci, C_); X = np.asarray(X0, float); ci, cl, ck = [], [], []
    for (i, j), (fa, fb), (ca, cb), L, k in zip(p.ci, f, c, p.cl, p.ck):
        dc = min((ca - cb) % C_, (cb - ca) % C_); m_ = 1 + (abre - 1)*min(1.0, (fa + fb)/2/3.0)
        if dc == 0 or k < 0: ci.append((i, j)); cl.append(L); ck.append(k); continue
        d = X[fb, cb] - X[fa, ca]; an = float(np.linalg.norm(d[[0, 2]])); L2 = math.hypot(an*m_, float(d[1])); ci += [(i, j)]*2; cl += [L*.97, L2]; ck += [-.5*k, 1 + k]
    p.ci, p.cl, p.ck = np.array(ci, np.int32).copy(), np.array(cl, np.float32), np.array(ck, np.float32); return p
FALDA_P = dict(gravedad=15.0, aire=2.4, doblez=.12, roce=.22, freno=1.4, piso=.045)
def w_falda(P): return mezcla_pesos(TELAS['Falda']['campo'].pesos(P), w_tronco(P), sm((P[:, 1] - .885)/.065))
FC, CC = 10, 9; FHC, CHC = (0, 3, 6, 9), (0, 2, 4, 6, 8); CAPA_P = dict(gravedad=14.0, aire=3.0, doblez=.14, roce=.18, freno=1.3, piso=.060)
def campo_capa(m, P, memoria=(0, 6, 5, 4, 3.4, 3, 2.6, 2.3, 2, 1.8)):
    nf, nc = P.shape[:2]; X0 = np.array([[lee(P, f*(nf - 1)/(FC - 1), c*(nc - 1)/(CC - 1), False) for c in range(CC)] for f in range(FC)]); p = Pano(X0, **CAPA_P); c = Campo('Capa', X0, FHC, CHC, 'Torso'); c.huesos(m, p.marcos(FHC, CHC, X0)); TELAS['Capa'] = dict(plano=X0, agarre=X0[0].copy(), X0=X0, campo=c, memoria=np.array(memoria, float), corte=None)
def w_capa(P): return TELAS['Capa']['campo'].pesos(P)
def w_alas(P): return TELAS['Manto']['campo'].pesos(P)
# la capa del clérigo: dos alas de plumas. Cerradas cuelgan como una capa; «alas» las abre de verdad
FA, CA, TAJO = 9, 4, 4; FHA, CHA = (0, 3, 6, 8), (0, 1, 3, 4, 6, 7); U_A = (1.0, .69, .36, .03)
def ala_en(sg, u, t, abre=0.0):
    """Un punto de la capa de alas: u del hombro (0) a la muñeca del ala (1), t a lo largo de la pluma. abre: en grados; las de afuera giran más que las de adentro, como un abanico."""
    hu = [V(0, 0, 0), V(.070, .066, .022), V(.165, .088, .034), V(.262, .062, .030), V(.318, -.010, .022)]; b = np.array(spl(hu, 40))[int(round(u*40))]; k = abre/100.0; g = math.radians(abre*.42); b = V(b[0]*math.cos(g) - b[1]*math.sin(g), b[0]*math.sin(g) + b[1]*math.cos(g), b[2])*V(1 + .75*k, 1 + .75*k, 1)
    a = math.radians(float(np.interp(u, (0, .05, .64, .69, 1), (-13, -13, -3, -6, 15))) + abre*(.18 + .82*u)); L = float(np.interp(u, (0, .05, .64, .69, 1), (.53, .53, .60, .63, .88))); d, s_ = V(math.sin(a), -math.cos(a), 0), V(math.cos(a), math.sin(a), 0); x, y = b[0] + d[0]*L*t + s_[0]*.08*L*t*t, b[1] + d[1]*L*t + s_[1]*.08*L*t*t
    z = b[2] + .050 + (.035*math.sin(math.pi*min(1, t*1.1)) + .13*L*t*t)*(1 - .7*min(1, k)); return V(sg*.030, 1.285, -.232) + V(sg*x, y, -z + .55*max(0, x - .10)**2*max(0, 1 - 1.3*k))
def nudos_alas(abre=0.0): return np.array([[ala_en(1, u, f/(FA - 1), abre) for u in U_A] + [ala_en(-1, u, f/(FA - 1), abre) for u in U_A[::-1]] for f in range(FA)])
def campo_alas(m, memoria=(0, 14, 11, 9, 7.5, 6.5, 5.5, 5, 4.5)):
    X0 = nudos_alas(); p = Pano(X0, corte=(TAJO, 1), **CAPA_P); c = Campo('Manto', X0, FHA, CHA, 'Torso', tajo=TAJO); c.huesos(m, p.marcos(FHA, CHA, X0)); TELAS['Manto'] = dict(plano=X0, agarre=X0[0].copy(), X0=X0, campo=c, memoria=np.array(memoria, float), corte=(TAJO, 1), alas=True)
FM, CM = 7, 10; FHM, CHM = (0, 3, 6), (0, 2, 4, 6, 8); MANGA_P = dict(gravedad=15.0, aire=2.6, doblez=.10, roce=.20, freno=1.5, piso=.05)
def campo_manga(m, l, P, eje, memoria=(0, 30, 16, 10, 8, 6, 5)):
    """La boca de la manga cuelga de un aro que va por el antebrazo; de ahí para arriba, la manga sigue al brazo."""
    nf, nn = P.shape[:2]; i0 = (nf - 1)/2; X0 = np.array([[lee(P, i0 + f*(nf - 1 - i0)/(FM - 1), c*nn/CM, True) for c in range(CM)] for f in range(FM)]); D, W_ = m.piezas['Antebrazo' + l]['pivote'], m.piezas['Mano' + l]['pivote']; d = uni(W_ - D); ce = X0[0].mean(0); q0 = D + d*float((ce - D) @ d)
    m.pieza('AroManga' + l, ce, 'Antebrazo' + l); p = Aro(X0, **MANGA_P); c = Campo('Boca' + l, X0, FHM, CHM, 'AroManga' + l, anillo=True); c.huesos(m, p.marcos(FHM, CHM, X0)); TELAS['Manga' + l] = dict(plano=X0, agarre=X0[0].copy(), X0=X0, campo=c, memoria=np.array(memoria, float), eje=q0, s=float((ce - D) @ d), c0=ce, radio=float(np.linalg.norm(X0[0] - ce, axis=1).mean()))
def w_manga(l, P, corta=False):
    """P: la grilla del diseño, del hombro a la boca."""
    nf, nn = P.shape[:2]; ar = cKDTree(P.reshape(-1, 3)); fila = np.repeat(np.arange(nf), nn)/(nf - 1)
    def f(X_):
        i, d = (lambda q: (q[1], q[0]))(ar.query(X_, k=4)); t = (fila[i]/(d + 1e-4)).sum(1)/(1/(d + 1e-4)).sum(1); h = 1 - sm(t/.16); co = (.72, .22) if corta else (.44, .18); a = sm((t - co[0])/co[1]); r = [x + l for x in ('Hombro', 'Brazo', 'Antebrazo')], np.stack([h, (1 - h)*(1 - a), (1 - h)*a], 1)
        return r if corta else mezcla_pesos(r, TELAS['Manga' + l]['campo'].pesos(X_), sm((t - .44)/.14))
    return f
CADENAS = {}                                                    # nombre -> dict(h=[huesos], punta): lo que cuelga por tramos
def cadena(m, nombre, eje, cortes, madre):
    """Una punta blanda: eje, sus puntos; cortes, en qué índice nace cada hueso. Devuelve el reparto de pesos según lo cerca que quede cada punto del eje."""
    eje = np.array(eje, float); pa = madre; H = []
    for k, i in enumerate(cortes): pa = m.pieza(f'{nombre}{k}', eje[i], pa); H.append(pa)
    CADENAS[nombre] = dict(h=H, punta=eje[-1]); ar = cKDTree(eje); c = np.array(cortes, float); an = np.diff(np.append(c, len(eje) - 1))*.45
    def f(P):
        i = ar.query(P)[1].astype(float); q = np.stack([sm((i - (c[k] - an[k]*.5))/max(1.0, an[k])) for k in range(len(c))], 1); W = np.concatenate([1 - q[:, :1], q[:, :-1] - q[:, 1:], q[:, -1:]], 1); return [madre] + H, np.maximum(0, W)
    return f


# ------------------------------------------------------------------------------ la ropa de cada clase
def _ejes_arma():
    """Dónde agarra la mano derecha en reposo, hacia dónde apunta el arma (el pulgar), hacia dónde va su frente y el costado."""
    d, n, s = EJES_MANO['I']; W0 = MUNECA*V(-1, 1, 1); a = uni(s); f = uni(d - a*np.dot(d, a)); return AGARRE(W0, d, n), a, f, cruz(a, f)
LETRA = {'clerigo': 'C', 'mago': 'M', 'arquero': 'A'}
SOLAS = ('Tunica', 'Falda', 'Cenidor', 'Estola', 'Capa', 'MangaD', 'MangaI', 'ZapatoD', 'ZapatoI', 'Coraza', 'Correa', 'Sombrero', 'Capucha')          # telas y cueros: cada clase los suyos
JUNTAS_ = {'Cuaderno': 'Vendas', 'Senuelo': 'Vendas'}             # lo que cuelga del mismo lado del cinto comparte el hueso con lo de las otras clases
class Taller:
    """Donde se cose la ropa de una clase: un modelo con el mismo cuerpo. Después lo nuevo pasa al de verdad: lo que dos clases llevan en el mismo lugar comparte el hueso, lo demás lleva la letra de su clase."""
    def __init__(s, m, clase):
        if not hasattr(m, 'desnudo'): m.desnudo = list(m.orden)
        s.m, s.c = m, clase; q = s.q = Modelo('taller', 5); q.mats = m.mats; q.az = random.Random(5); q.orden = list(m.desnudo); q.piezas = {n: dict(m.piezas[n], caras=list(m.piezas[n]['caras'])) for n in m.desnudo}; q.blandas = {}; q.act = m.act; s.n0 = {n: len(p['caras']) for n, p in q.piezas.items()}; s.E = Reposo(q)
    def viste(s, ranura, f): viste(s.q, ranura + SUF[s.c], f)
    def entrega(s):
        m, q, nombre = s.m, s.q, {n: n for n in s.n0}
        def pasa(n):
            if n in nombre: return nombre[n]
            if n not in q.piezas: assert n in m.piezas, n; return n                                                     # el arma ya la trajo otra clase
            C_, p = q.piezas[n]['caras'], q.piezas[n]; x = n + LETRA[s.c] if n in SOLAS else JUNTAS_.get(n, n)
            if x in m.piezas and np.linalg.norm(np.asarray(m.piezas[x]['pivote']) - p['pivote']) > .045: x = n + LETRA[s.c]
            nombre[n] = x
            if not C_ and n not in q.puentes: return x
            if x in m.piezas: m.piezas[x]['caras'] += C_; return x
            ma = pasa(p['padre']) if p['padre'] else None; m.pieza(x, p['pivote'], ma, p['escala']); m.piezas[x]['caras'] = C_
            if n in q.blandas: m.blandas[x] = q.blandas[n]
            return x
        for n in q.orden:
            if n in s.n0: m.piezas[n]['caras'] += q.piezas[n]['caras'][s.n0[n]:]
            else: pasa(n)
def cuelga_sueltas(m, E, madres):
    for n, (p, d_) in E.sueltas.items():
        if n in m.piezas and m.piezas[n]['padre'] is None: rigida(m, n, madres.get(d_, d_), p)
def zapatos(m, f):
    for n in nuevas(m, f):
        if n.startswith('Zapato'): blanda(m, n, w_pie(n[-1]))
def telas(m):
    """Las grillas de huesos que mueven la ropa de las tres clases: una falda y un par de mangas para todas, las alas del Clérigo, y la capa que comparten el Mago y el Arquero."""
    E = Reposo(m); pe = Peine(capas(False)); campo_falda(m, R.falda(E, pe, .962, .735, vuelo=.150)); campo_alas(m); campo_capa(m, R.capa(E, pe))
    for sg, l in ((1, 'D'), (-1, 'I')): campo_manga(m, l, *(np.array(q) for q in R.manga(E, sg, r1=.212, cae=.20)))
def vestir_clerigo(m):
    T = Taller(m, 'clerigo'); q, E = T.q, T.E; q.puentes = (); pe = Peine(capas(False)); fal = R.falda(E, pe, .962, .735, vuelo=.150)
    def pantalones(): R.piernas_clerigo(q, E, pe, E.vi, fal); blanda(q, 'Falda', w_falda); blanda(q, 'Cenidor', w_tronco); cuelga_sueltas(q, E, {'Cenidor': 'Cadera'})
    def armadura():
        R.cuerpo_clerigo(q, E, pe, E.vi, fal); blanda(q, 'Tunica', w_falda); blanda(q, 'Estola', w_falda); blanda(q, 'Capa', w_alas); rigida(q, 'Broche', 'HombroD', E.sueltas['PlumaB'][0]); cuelga_sueltas(q, E, {})
        for l in 'DI': blanda(q, 'Manga' + l, w_manga(l, E.mangas[l][0]))
    def casco(): R.aureola(q, E); rigida(q, 'Aureola', 'Cabeza', H_(-.012, .060, -.016)); cuelga_sueltas(q, E, {})
    def arma(): G_, a, f, _ = _ejes_arma(); R.cayado(q, G_, a, f, 1.12, -.965, E=E); rigida(q, 'Mandoble', 'ManoI', G_); cuelga_sueltas(q, E, {})
    T.viste('pantalones', pantalones); T.viste('armadura', armadura); T.viste('zapatos', lambda: zapatos(q, lambda: R.zapatos_clerigo(q, E))); T.viste('casco', casco); T.viste('arma', arma); T.entrega()
def vestir_mago(m):
    T = Taller(m, 'mago'); q, E = T.q, T.E; q.puentes = ('Gorro0', 'Gorro1', 'Gorro2'); pe = Peine(capas(False)); fal = R.falda(E, pe, .962, .715, vuelo=.165, nc=104, ruedo=lambda u: 1.0 + (.030*math.sin(math.radians(u)*13) if u < 180 else .125*R.carambano((u - 180)/180, 13) - .02))
    def pantalones(): R.piernas_mago(q, E, pe, E.vi, fal); blanda(q, 'Falda', w_falda); blanda(q, 'Cenidor', w_tronco); cuelga_sueltas(q, E, {'Cenidor': 'Cadera'})
    def armadura():
        R.cuerpo_mago(q, E, pe, E.vi); blanda(q, 'Tunica', w_falda); blanda(q, 'Capa', w_capa)
        for l in 'DI': blanda(q, 'Manga' + l, w_manga(l, E.mangas[l][0]))
    def casco():
        R.sombrero(q, E, E.vi); eje, O, N = E.cono; w = cadena(q, 'Gorro', eje, (9, 16, 23), 'Cabeza')
        def f(P): B, W = w(P); k = sm(((P - O) @ N - .10)/.10)[:, None]; W = W*k; W[:, 0] += 1 - k[:, 0]; return B, W
        blanda(q, 'Sombrero', f); cuelga_sueltas(q, E, {'Sombrero': 'Cabeza'}); q.piezas['Colgante']['padre'] = 'Gorro2'
    def arma(): G_, a, f, _ = _ejes_arma(); R.baston_mago(q, G_, a, f, 1.08, -.965, E=E); rigida(q, 'Mandoble', 'ManoI', G_); cuelga_sueltas(q, E, {})
    T.viste('pantalones', pantalones); T.viste('armadura', armadura); T.viste('zapatos', lambda: zapatos(q, lambda: [R.babucha(q, E, l) for l in 'DI'])); T.viste('casco', casco); T.viste('arma', arma); T.entrega()
def vestir_arquero(m):
    T = Taller(m, 'arquero'); q, E = T.q, T.E; q.puentes = ('Punta0', 'Punta1', 'Punta2', 'HombreraI'); pe = Peine(capas(False))
    def pantalones(): R.piernas_arquero(q, E, pe, E.vi); blanda(q, 'Falda', w_falda); blanda(q, 'Cenidor', w_tronco); cuelga_sueltas(q, E, {'Cenidor': 'Cadera'})
    def armadura():
        mano = ('ManoD', 'DedosD', 'PuntasD', 'PulgarD'); antes = {n: q.piezas[n]['caras'] for n in mano}
        for n in mano: q.piezas[n]['caras'] = [[np.array(x) if k < 3 else x.split('|')[0] for k, x in enumerate(c)] for c in antes[n] if ranura_de(c[3]) == S_]
        R.cuerpo_arquero(q, E, pe, E.vi)
        for n in mano:                                                                                                 # el guante del halcón: la misma mano, de cuero
            for c in q.piezas[n]['caras']: marca(q, c, 'armadura_arquero')
            q.piezas[n]['caras'] = antes[n] + q.piezas[n]['caras']
        blanda(q, 'Tunica', w_falda); blanda(q, 'Capa', w_capa); [blanda(q, n, w_tronco) for n in ('Coraza', 'Correa')]
        for l in 'DI': blanda(q, 'Manga' + l, w_manga(l, E.mangas[l][0], True)); rigida(q, 'Guante' + l, 'Antebrazo' + l)
        q.pieza('HombreraI', V(-.225, 1.345, -.010), 'HombroI'); rigida(q, 'Hombro', 'HombreraI'); rigida(q, 'Carcaj', 'Torso', V(-.08, 1.16, -.305))
    def casco(): R.capucha(q, E, E.vi); w = cadena(q, 'Punta', E.punta, (20, 27, 34), 'Cabeza'); blanda(q, 'Capucha', w); cuelga_sueltas(q, E, {'Capucha': 'Cabeza'}); q.piezas['Cascabel']['padre'] = 'Punta2'
    T.viste('pantalones', pantalones); T.viste('armadura', armadura); T.viste('zapatos', lambda: zapatos(q, lambda: [R.bota(q, E, l) for l in 'DI'])); T.viste('casco', casco); T.viste('arma', lambda: arco_vivo(q, E)); T.entrega()
def sin_madre(m): return [n for n in m.orden if n != NOMBRE and m.piezas[n]['padre'] is None]


# ------------------------------------------------------------------------------ el arco que se dobla
PALA = [(0, 0), (.12, .012), (.28, .062), (.47, .045), (.64, -.060), (.76, -.110), (.835, -.070)]; J0, J1 = 5, 14                   # por dónde va la pala, y en qué punto de los 27 nace cada hueso
PUNTAS = (.823, -.070)                                          # la punta de la pala, donde nace la cuerda
ALTO_N, PASA = .070, (.092, .030)                               # a qué altura se pone la flecha en la cuerda, y por dónde pasa: encima del puño
def arco_vivo(m, E):
    """El arco de alas del boceto, partido para que se doble: empuñadura, dos huesos por pala, la cuerda en dos y la flecha."""
    G_, a, f, n = _ejes_arma(); q = lambda u, x=0.0, z=0.0: G_ + a*u + f*x + n*z; m.pieza('Arco', G_, 'Mandoble')
    for sg, L in ((1, 'A'), (-1, 'B')):
        P = spl([q(sg*u, x) for u, x in PALA], 26); h0 = m.pieza(f'Pala{L}0', P[J0], 'Arco'); h1 = m.pieza(f'Pala{L}1', P[J1], h0); m.pieza(f'Cuerda{L}', q(sg*PUNTAS[0], PUNTAS[1]), h1); r = [float(np.interp(i/26, (0, .12, .40, .75, 1), (.030, .034, .028, .019, .007)))*(1 + .09*math.sin(i*2.3)) for i in range(27)]
        m.pieza(f'PalaT{L}', (0, 0, 0)); m.tubo(P, r, lambda u, kk, c, nn: mz(R.L2, R.L0, min(1, max(0, .45 + .35*nn[1] + .3*nn[2]))), 'Cuero', n=8, jit=.05, aplana=.8, arriba=n); ar = cKDTree(np.array(P))
        def w(X_, ar=ar, h0=h0, h1=h1): i = ar.query(X_)[1].astype(float); x, y = sm((i - J0 + 2)/4), sm((i - J1 + 2.5)/5); return ['Arco', h0, h1], np.stack([1 - x, x*(1 - y), x*y], 1)
        blanda(m, f'PalaT{L}', w)
        for t, L_, w_ in ((.24, .215, .036), (.36, .245, .038), (.48, .245, .037), (.60, .220, .034), (.72, .180, .030), (.83, .135, .025)):                    # las plumas del ala, de tela encerada: verde al nacer y oro en la punta
            j = int(t*26); p = P[j]; d = uni(P[j + 1] - P[j]); o = uni(f - d*np.dot(f, d)); D = uni(d*.92 + o*.62); m.en(h0 if j < J1 else h1); R.pluma(m, spl([p + o*.010, p + (D*.5 + o*.05)*L_, p + (D*1.0 - o*.10)*L_], 7), [n]*8, w_, lambda u, x: G0 if u > .80 else mz(R.V3, R.V1, min(1, u*1.5)) if x < .6 else R.V0, G1, comba=.12, g=.009)
        for i, t in enumerate((.18, .55, .90)):                                                                        # hojas que le brotan
            j = int(t*26); p = P[j]; d = uni(P[min(26, j + 1)] - P[j]); o = -uni(f - d*np.dot(f, d)); s_ = n*(1 if i % 2 else -1); L_ = .085 + .02*(i % 2); D = uni(d*.5 + o*.6 + s_*.7); m.en('Arco' if j < J0 else h0 if j < J1 else h1); R.hoja(m, spl([p, p + D*L_*.5 + d*.01, p + D*L_], 5), [uni(cruz(D, d))]*6, .024, R.V2, R.V0, R.V3, comba=.2)
        m.en(h1); aro(m, P[-2], P[-1] - P[-2], .015, .005, G1, n=8, n2=4); m.en(f'Cuerda{L}'); m.tubo([q(sg*PUNTAS[0], PUNTAS[1]), q(ALTO_N, PUNTAS[1])], [.0040]*2, C0, 'Tela', n=5, jit=0)
    m.en('Arco'); [aro(m, q(-.075 + .0165*i), a, .0375, .0095, R.L3 if i % 2 else R.L2, 'Cuero', n=10, n2=5, arriba=f) for i in range(10)]; [aro(m, q(u), a, .040, .0085, R.dorado(), n=12, n2=5, arriba=f) for u in (-.098, .098)]; m.gema(q(.0, .034), f, .020, .012, R.V1, 'Piel', n=6)
    b = q(-.835, -.070); m.pieza('Raices', b, 'Arco', .002); az = random.Random(4)                                         # es de madera viva: cuando lo dejan parado en el suelo, se agarra
    for i in range(7): t = 2*math.pi*(i + .3)/7; d = f*math.cos(t) + n*math.sin(t); s_ = cruz(a, d); L_ = az.uniform(.10, .165); w = az.uniform(-.04, .04); m.tubo(spl([b + a*.055 + d*.004, b + a*.030 + d*.030, b + a*.010 + d*L_*.55 + s_*w, b - a*.004 + d*L_ + s_*w*.4], 7), [.0125*(1 - .80*(j/7)**1.2) for j in range(8)], lambda u, k, c, nn: mz(R.L3, R.L1, min(1, max(0, .4 + .5*(nn @ a)))), 'Cuero', n=6, jit=.05)
    for i, t in enumerate((.7, 3.3)): d = f*math.cos(t) + n*math.sin(t); R.hoja(m, spl([b + a*.020 + d*.050, b + a*.055 + d*.080, b + a*.060 + d*.125], 5), [a]*6, .022, R.V2, R.V0, R.V3, comba=.2)
    N0, d0 = q(ALTO_N, PUNTAS[1]), uni(q(*PASA) - q(ALTO_N, PUNTAS[1])); m.pieza('Flecha', N0, 'Arco'); R.flecha_(m, N0, d0, .92, n); m.pieza('FlechaL', N0, 'Flecha', .002); punta_luz(m, N0, d0, n)
def punta_luz(m, p, d, up):
    """La punta encendida del disparo cargado: tapa la de metal y va dejando savia de luz."""
    c = p + d*.92; s = cruz(d, up); m.loft([ovalo(c + d*u, up, s, r, r*.46, n=6, p=2) for u, r in ((-.034, .012), (-.012, .038), (.014, .029), (.092, .001))], W1_, 'Savia', jit=0)
    for i in range(9): t = i*2.4; e = up*math.cos(t) + s*math.sin(t); b = c - d*(.02 + .045*i); m.mechon(b + e*.022, uni(-d + e*.55), .085 + .01*(i % 3), .011, .008, W1_, arriba=e, mat='SaviaC' if i % 3 == 0 else 'Savia', quilla=.8, jit=0)


# ------------------------------------------------------------------------------ lo que flota: emociones, gracias y magia
def efectos(m):
    """Piezas escondidas que cada animación prende donde le sirven. Se modelan en el origen, mirando hacia adelante."""
    import maine_coon_vivo as MV
    n0 = set(m.piezas); MV.efectos(m)                                                                                   # corazones, notas, gotas, zetas, estrellas, polvo...: los de todos los gatos
    for n in [n for n in m.orden if n not in n0]:
        if n.startswith(('OvilloG', 'Hebra')): del m.piezas[n]; m.orden.remove(n)
        else: m.piezas[n]['padre'] = NOMBRE
    e = lambda n: m.pieza(n, (0, 0, 0), NOMBRE, .002)
    e('PlumaO'); R.primera(m, V(0, -.01, -.150), Z, Y, .34, .052, .20)                                                    # la pluma dorada: su secreto
    e('Llamita'); R.llamita(m, V(0, 0, 0), .150)
EFECTOS = ('Corazon', 'Destello', 'Nota', 'Vena', 'Gota', 'Admira', 'Zeta', 'Estrella', 'Nube', 'Lluvia', 'Polvo', 'PlumaO', 'Llamita')
def efectos_de(m): return [n for n in m.orden if n.startswith(EFECTOS)]


# ------------------------------------------------------------------------------ armar todo
def materiales_vivos(m):
    materiales(m); R.materiales(m); [m.material(n, tuple(q*.12 for q in c), emis=c, fuerza=f, rug=.6) for n, c, f in (('Amor', (1.0, .16, .20), 1.0), ('Rabia', (1.0, .07, .03), 1.1), ('Agua', (.24, .62, 1.0), 1.0), ('Sueno', (.17, .44, 1.0), 1.0), ('OroLuz', (1.0, .52, .045), 1.0))]
def armar(m):
    for d in (EJES_MANO, EJE_OJO, EJE_COM): d.clear()
    GESTO.clear(); TELAS.clear(); CADENAS.clear(); cuerpo_vivo(m); telas(m); vestir_clerigo(m); vestir_mago(m); vestir_arquero(m); efectos(m); q = sin_madre(m); assert not q, q

def luz(m, dirs=60, dist=.75, minimo=.44, gama=.85, tinte=(.90, .92, 1.0)):
    """La sombra de los rincones según lo que lleve puesto: el cuerpo sin la ropa, la ropa de cada clase con el cuerpo debajo, el arma sola."""
    import prismas; L = prismas._lib(); g = math.pi*(3 - math.sqrt(5)); D = []; LU = {n for n, q in m.mats.items() if q['emis'] is not None}
    for i in range(dirs): y = 1 - 2*(i + .5)/dirs; r = math.sqrt(1 - y*y); D.append((r*math.cos(g*i), y, r*math.sin(g*i)))
    D = np.ascontiguousarray(np.array(D, np.float32)); fx = set(efectos_de(m)); tn = np.asarray(tinte); siempre = lambda n: m.piezas[n]['escala'] > .5; base = lambda r: r == '' or r.startswith('sin_'); P_ = [(base, base, minimo)]
    for c in CLASES:
        ro = {r + SUF[c] for r in RANURAS if r != 'arma'}; co = {'con_' + r for r in RANURAS} | {'con_' + r + (SUF[c] or '_suya') for r in RANURAS}; P_ += [(lambda r, ro=ro, co=co: r == '' or r in ro or r in co, (lambda r, ro=ro, co=co, c=c: r in ro or r in co and (c == 'clerigo' or r.endswith(c))), minimo - .02), (lambda r, c=c: r == 'arma' + SUF[c], lambda r, c=c: r == 'arma' + SUF[c], minimo + .06),
                                                                                                                                                                 (lambda r, ro=ro: r == '' or r in ro, lambda r, c=c: any(r == f'{x}{SUF[c]}_{q}' for x in RANURAS for q in ('epico', 'legendario')), minimo)]
    for tapan, reciben, mi in P_:
        T_, F = [], []
        for n in m.orden:
            if n in fx or not siempre(n) and not n.startswith('ColaE'): continue
            for f in m.piezas[n]['caras']:
                r = ranura_de(f[3])
                if f[3] in LU: continue
                if tapan(r) and siempre(n):
                    for a in range(1, len(f[0]) - 1): T_.append((f[0][0], f[0][a], f[0][a + 1]))
                if reciben(r): F.append(f)
        if not T_ or not F: continue
        T_ = np.ascontiguousarray(np.array(T_, np.float32)); L.preparar(T_.ctypes.data, len(T_)); P = np.ascontiguousarray(np.array([f[0].mean(0) for f in F], np.float32)); N = np.ascontiguousarray(np.array([f[1] for f in F], np.float32)); o = np.zeros(len(F), np.float32); L.ao(len(F), P.ctypes.data, N.ctypes.data, len(D), D.ctypes.data, dist, 0.0, o.ctypes.data); L.soltar()
        for f, a in zip(F, o): k = mi + (1 - mi)*float(a)**gama; f[2] = f[2]*k*(1 - (1 - tn)*(1 - k))
def construir(con_clips=False, escala=ESCALA, solo=None, luz_=60):
    m = Modelo(NOMBRE, 5); materiales_vivos(m); armar(m)
    if luz_: luz(m, luz_)
    if con_clips: import angora_clips as K; K.animar(m, sys.modules[__name__], escala, solo)
    for q in m.piezas.values():
        q['pivote'] = q['pivote']*escala
        for f in q['caras']: f[0] = f[0]*escala
    m.escala = escala; return m
def se_ven(puesto, c=None):
    """Las ranuras a la vista. puesto: {ranura: rareza}; c: la clase (si no, CLASE)."""
    x = SUF[c or CLASE]; v = {''} | {'sin_' + r for r in RANURAS if r not in puesto}
    for r, q in puesto.items(): v |= {r + x, f'{r}{x}_{q}', 'con_' + r, 'con_' + r + (x or '_suya')}
    return v | ({NADIE} if 'armadura' not in puesto and 'pantalones' not in puesto else set())
