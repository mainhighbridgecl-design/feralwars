"""El Maine Coon, corazón de león, para jugar con él: el boceto de maine_coon.py hecho de piezas que se mueven.

Qué cambia respecto del boceto (que era una estatua ya en su pose):
  cara       hocico, comisuras, colmillos, lengua, dos párpados por ojo, pupila que se agranda y ojos cerrados de contento: con eso gesticula
  pelo       la gola va en 8 gajos por vuelta y la nuca en 10, para que se erice y se meza; la cola son 9 tramos
  mantita    tela de verdad (pano.py) sobre una grilla de huesos
  ropa       lo que se pone y se saca va en su ranura: el material lleva su nombre detrás («Metal|armadura»). «sin_armadura» es lo que se ve cuando no la lleva (maine_coon_pelaje.py)
  rasgos     lo que se elige al crearlo y cambia la forma va en ranuras «var_...»: oreja mordida o sana, cicatrices, trenzas. Los colores no: esos los pinta el juego (maine_coon_tonos.py)

Las ranuras son las del juego: casco, armadura, pantalones, zapatos y arma; «_epico» y «_legendario» son los adornos de esas rarezas.
Uso: python3 maine_coon_vivo.py salida.glb [--quieto] [--solo=Idle,Ataque1]
"""
import math, os, random, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import maine_coon as MC
import maine_coon_pelaje as PJ
from maine_coon import *

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ESCALA = .78                                                    # del modelo a bloques: con los pinceles de las orejas mide 1,88
RANURAS = ('armadura', 'pantalones', 'zapatos', 'casco', 'arma')
EJE_COM = {}                                                    # eje alrededor del que gira cada comisura (para que siga la curva del hocico)

def viste(m, ranura, f, *a, **k):
    """Corre f y anota en qué ranura va cada cara nueva. ranura: un nombre, o una función (pieza, cara) -> nombre o None (siempre puesto)."""
    n0 = {n: len(q['caras']) for n, q in m.piezas.items()}; r = f(*a, **k)
    for n, q in m.piezas.items():
        for c in q['caras'][n0.get(n, 0):]:
            if '|' in c[3]: continue
            s = ranura(n, c) if callable(ranura) else ranura
            if s: mt = c[3] + '|' + s; m.mats.setdefault(mt, m.mats[c[3]]); c[3] = mt
    return r
def ranura_de(mat): return mat.split('|')[1] if '|' in mat else ''


# ------------------------------------------------------------------------------ cabeza
CRANEO_ = CRANEO[:4] + [(.060, .008, .348, .275, .205), (.155, -.008, .318, .248, .152), (.225, -.028, .270, .205, .124), (.280, -.046, .205, .150, .104), (.312, -.058, .140, .095, .088)]       # el paladar va arriba: así la boca puede abrir
def color_cr(u, k, c, n):
    q = c - HC
    return BOCA if n[1] < -.30 and q[2] > .02 and abs(q[0]) < .165 else MC.color_cabeza(u, k, c, n)

def cabeza_viva(m):
    m.pieza('Cuello', (0, 1.420, .010), 'Torso'); m.loft([ovalo((0, y, z), X, Z, a, b, c, n=12, fase=.5) for y, z, a, b, c in ((1.340, -.005, .230, .175, .200), (1.430, .010, .205, .105, .190), (1.520, .035, .190, .030, .180), (1.600, .055, .190, .030, .175))], lambda u, k, c, n: C1 if n[2] > .2 else O3, jit=.05)
    m.pieza('Cabeza', (0, 1.540, .050), 'Cuello'); m.loft([ovalo(h_(0, y, z), X, Y, a, b, c, n=20, p=2.25, fase=.5) for z, y, a, b, c in CRANEO_], color_cr)
    for sg in (1, -1):
        m.loft([ovalo(h_(sg*x, y, z), X, Y, a, b, n=10, p=2.2, fase=.5) for z, x, y, a, b in ((-.060, .235, -.070, .060, .070), (.020, .236, -.080, .108, .118), (.115, .214, -.088, .112, .118), (.195, .172, -.094, .090, .090), (.250, .132, -.098, .050, .050))], lambda u, k, c, n: O1 if n[1] > .25 else (BOCA if n[1] < -.30 and abs(c[0]) < .150 and c[2] > HC[2] + .06 else C1), jit=.05)
    P = [(0, .150, .236), (0, .070, .276), (0, .000, .322), (0, -.044, .372), (0, -.060, .398)]; W_ = (.052, .062, .064, .060, .046); H_ = (.012, .030, .040, .042, .032); secs = []
    for i, (q, w, h) in enumerate(zip(P, W_, H_)): a, b = np.array(P[max(0, i - 1)]), np.array(P[min(4, i + 1)]); S, N = marco(uni(b - a), Z + Y*.6); secs.append(ovalo(h_(*q), S, N, w, h, .05, n=10, p=2.4, fase=.5))
    m.loft(secs, lambda u, k, c, n: mz(O1, C1, min(1, max(0, .35 + u*.9))) if abs(n[0]) < .75 else mz(O2, C2, min(1, u*1.1)), jit=.04)
    m.tubo([h_(0, -.082, .412), h_(0, -.118, .412), h_(0, -.150, .402)], [.0075, .0085, .0095], U1, 'Piel', n=5)      # el surco de la nariz a la boca
    bola(m, h_(0, -.190, .000), (.135, .110, .080), mz(BOCA, U2, .7), 'Piel', n=10, jit=.03)                           # lo hondo de la garganta
    for sg, l in ((1, 'D'), (-1, 'I')):                                                                                # el hocico levanta el labio de cada lado
        m.pieza('Hocico' + l, h_(sg*.075, -.050, .240), 'Cabeza'); m.loft([ovalo(h_(sg*x, y, z), X, Y, a, b, c, n=12, p=2.6, fase=.5) for z, x, y, a, b, c in ((.180, .062, -.094, .060, .052, .056), (.240, .076, -.100, .094, .072, .078), (.310, .080, -.104, .098, .076, .082), (.362, .075, -.106, .084, .064, .072), (.392, .064, -.106, .054, .042, .048))], lambda u, k, c, n: C1 if n[1] > .3 else C0, jit=.035)
    MC.nariz(m); boca(m); arrugas(m)

def boca(m):
    m.en('Cabeza'); m.loft([ovalo(h_(0, y, z), X, Y, a, .024, n=10, fase=.5) for z, y, a in ((.060, -.130, .130), (.180, -.146, .130), (.290, -.150, .105), (.370, -.146, .060))], lambda u, k, c, n: BOCA if n[1] < 0 else ENCIA, 'Piel')
    for sg, l in ((1, 'D'), (-1, 'I')):
        L = linea([(.000, -.148), (.022, -.162), (.052, -.170), (.088, -.167)], n=3); P = m.pegar(['Hocico' + l, 'Cabeza'], [h_(sg*x, y, .70) for x, y in L], [V(0, 0, -1)]*len(L)); m.en('Hocico' + l); m.trazo(P, .0150, .0095, U1, 'Piel', lambda u: 1.0)
        L = linea([(.080, -.168), (.108, -.162), (.134, -.147), (.157, -.121), (.174, -.090), (.184, -.060)], n=3); P = m.pegar(['Hocico' + l, 'Cabeza'], [h_(sg*x, y, .70) for x, y in L], [V(0, 0, -1)]*len(L)); p0 = P[0][0]
        m.pieza('Comisura' + l, p0, 'Hocico' + l); EJE_COM[l] = uni(p0 - h_(sg*.082, -.100, .285)); m.trazo([(p + n*.004, n) for p, n in P], .0165, .0105, U1, 'Piel', lambda u: 1 - .74*u**1.4)          # la punta de la raya: sube o baja con el ánimo
        p = h_(sg*.060, -.158, .400); m.pieza('Colmillo' + l, p, 'Hocico' + l); m.loft([np.array([p + V(math.cos(t)*w, -y, math.sin(t)*w*.8 + .010*(y/.128)) for t in (2*math.pi*(q + .5)/7 for q in range(7))]) for y, w in ((-.012, .0190), (.004, .0195), (.058, .0150), (.102, .0070), (.128, .0008))], [C1, C0, C0, C0, C0], 'Piel', jit=.02, jit_p=.01)
        q = lambda u, dy, dz: labio(sg, u, dy, dz); n_ = V(-sg, .15, .3); m.pieza('Mejilla' + l, h_(sg*.150, -.150, .150), 'Cabeza')                                                                # la piel de la comisura: se estira entre el labio y la quijada
        tela(m, [[(q(u, .014, -.012), n_) for u in (.55, .70, .85, 1.0)], [(h_(sg*x, -.180, z), n_) for x, z in ((.120, .275), (.142, .215), (.152, .150), (.152, .085))]], .008, lambda u, v, c, n: mz(ENCIA, BOCA, .45), 'Piel', jit=.03)
    m.blandas.update({'Mejilla' + l: (lambda P: (['Cabeza', 'Mandibula'], (lambda k: np.stack([k, 1 - k], 1))((P[:, 1] > HC[1] - .168).astype(float)))) for l in 'DI'})
    m.pieza('Dientes', h_(0, -.150, .350), 'Cabeza')
    for sg in (1, -1):
        for x in (.012, .032): m.loft([biselada(h_(sg*x, -.156 - y, .376), X, Z, .0095*f, .008*f, .4) for y, f in ((-.010, 1), (.016, 1), (.024, .7))], [C1, C0, C0], 'Piel', jit=.02)
        for z, L_ in ((.262, .040), (.205, .034)): m.gema(h_(sg*(.136 + (.262 - z)*.2), -.158, z), -Y, .017, L_, C0, 'Piel', n=6)
    m.pieza('Mandibula', h_(0, -.120, .060), 'Cabeza')
    m.loft([ovalo(h_(0, y, z), X, Y, a, b, c, n=12, p=2.4, fase=.5) for z, y, a, b, c in ((.020, -.190, .150, .030, .052), (.110, -.202, .160, .030, .060), (.200, -.212, .140, .034, .058), (.280, -.216, .110, .040, .054), (.340, -.214, .078, .040, .046), (.372, -.210, .042, .026, .028))], lambda u, k, c, n: BOCA if n[1] > .92 else mz(C1, C0, .4), jit=.04)
    for sg in (1, -1): m.tubo([h_(sg*x, y, z) for x, y, z in ((.142, -.172, .110), (.128, -.178, .200), (.100, -.180, .280), (.066, -.181, .336), (.0, -.183, .358))], [.008, .011, .011, .011, .010], U1, 'Piel', n=5)
    az = random.Random(12)
    for j, (z, L, W) in enumerate(((.335, .110, .040), (.280, .150, .062), (.215, .165, .084), (.150, .150, .100))):                                                   # la barbita
        for i, x in enumerate((-1, -.34, .34, 1) if j % 2 else (-.7, 0, .7)): m.mechon(h_(x*W*.86, -.244, z), (x*.34, -1, .10 - .10*j), L*(1 - .22*abs(x))*az.uniform(.92, 1.08), .032, .020, C1, C0, arriba=(x*.4, .1, 1), dobla=(-x*.1, 0, -.35), quilla=.5, perfil=((0, .95), (.35, 1), (.72, .58), (1, 0)))
    m.pieza('DientesB', h_(0, -.178, .320), 'Mandibula')
    for sg in (1, -1):
        p = h_(sg*.058, -.174, .318); m.loft([np.array([p + V(math.cos(t)*w, y, math.sin(t)*w*.8) for t in (2*math.pi*(q + .5)/7 for q in range(7))]) for y, w in ((-.010, .0190), (.024, .0170), (.062, .0095), (.086, .0008))], [C1, C0, C0, C0], 'Piel', jit=.02)
        m.loft([biselada(h_(sg*.020, -.178 + y, .336), X, Z, .015*f, .008*f, .4) for y, f in ((-.006, 1), (.016, 1), (.022, .7))], [C1, C0, C0], 'Piel', jit=.02)
    cl = lambda u, k, c, n: mz(LENGUA, K2, .55) if abs(c[0]) < .018 and n[1] > .5 else mz(K2, LENGUA, .75)
    m.pieza('Lengua0', h_(0, -.145, .060), 'Mandibula'); m.loft([ovalo(h_(0, y, z), X, Y, a, b, c, n=12, p=2.3, fase=.5) for z, y, a, b, c in ((.030, -.146, .050, .018, .018), (.110, -.140, .076, .020, .020), (.190, -.140, .086, .020, .020), (.225, -.142, .080, .017, .016))], cl, 'Piel', jit=.03)
    m.pieza('Lengua1', h_(0, -.142, .200), 'Lengua0'); m.loft([ovalo(h_(0, y, z), X, Y, a, b, c, n=12, p=2.3, fase=.5) for z, y, a, b, c in ((.180, -.142, .083, .018, .018), (.250, -.145, .080, .017, .015), (.305, -.150, .060, .014, .012), (.336, -.152, .028, .009, .007))], cl, 'Piel', jit=.03)

def arrugas(m):
    """Se le marcan sobre la nariz cuando muestra los dientes."""
    m.pieza('Arrugas', h_(0, .040, .300), 'Cabeza', .002)
    for sg in (1, -1):
        for j, (y0, y1) in enumerate(((-.012, .022), (.026, .062), (.064, .098))): m.trazo(m.pegar(['Cabeza'], [h_(sg*x, y0 + (y1 - y0)*t, .8) for x, t in ((.020, 0), (.046, .40), (.074, .86), (.100, 1.0))], [V(0, 0, -1)]*4), .0095 - .001*j, .009, O4, 'Pelo', lambda w: math.sin(math.pi*(.12 + .76*w)))

AIRE_P = .006                                                   # cuánto más afuera va el párpado, para que la pupila grande quepa debajo
def ojo_vivo(m, sg):
    """El ojo del boceto, con la pupila aparte (se afina o se agranda) y un párpado de abajo que sube cuando sonríe."""
    l = 'D' if sg > 0 else 'I'; p, _ = en_cara(m, sg*31, 9); n = uni(V(sg*.40, .10, 1)); R = .152; c = p + n*.012 - n*(R - .030); s = uni(np.cross(Y, n)); u = np.cross(n, s); EJE_OJO[l] = (c, n, s, u, R); q3 = lambda x, y, r: c + (n*math.cos(x)*math.cos(y) + s*math.sin(x)*math.cos(y) + u*math.sin(y))*r
    def tapa(ang, r, col, mat, off=(0, 0), ex=1.0, ey=1.0, n_=18, anillos=(1, .66, .30), jit=.01, corte=None):
        def q(f):
            o = []
            for k in range(n_): a = 2*math.pi*(k + .5)/n_; x, y = math.cos(a)*ex*ang*f + off[0], math.sin(a)*ey*ang*f + off[1]; x, y = corte(x, y) if corte else (x, y); o.append(q3(math.radians(x), math.radians(y), r))
            return np.array(o)
        m.loft([q(f) for f in anillos], col, mat, (False, True), jit, .0)
    almendra = lambda k: lambda x, y: (x, max(-24*k*math.sqrt(max(0, 1 - (x/(37*k))**2))**.8 + x*sg*.20, min(y + x*sg*.12, 27*k*math.sqrt(max(0, 1 - (x/(37*k))**2))**.7 + x*sg*.24)))
    m.pieza('Ojo' + l, c, 'Cabeza'); tapa(40.5, R + .004, U2, 'Pelo', anillos=(1, .9), corte=almendra(1.17)); tapa(35, R + .009, V(1, 1, 1), 'Iris', corte=almendra(1.0)); tapa(29, R + .0115, V(1, 1, 1), 'IrisMedio', (0, -3.5), ey=.86, corte=almendra(.96)); tapa(20, R + .0135, V(1, 1, 1), 'IrisLuz', (0, -7.0), ex=1.15, ey=.70, corte=almendra(.90))
    tapa(6.6, R + .0220, C0, 'Brillo', (-sg*3 + 9.5, 10.5), n_=8, anillos=(1, .5)); tapa(3.0, R + .0220, C0, 'Brillo', (-sg*3 - 8.0, -9.0), n_=6, anillos=(1, .5))
    m.pieza('Pupila' + l, c, 'Cabeza'); raya = lambda x, y: (max(-13.0*(1 - (abs(y)/25)**2.0), min(13.0*(1 - (abs(y)/25)**2.0), x)) - sg*3.0, y - .5); tapa(24, R + .0162, U2, 'Pelo', ex=.8, anillos=(1, .78, .56, .34, .14), corte=raya)
    m.pieza('PupilaG' + l, q3(-math.radians(sg*3.0), math.radians(-.5), R + .0180), 'Pupila' + l); tapa(22, R + .0180, U2, 'Pelo', (-sg*3.0, -.5), ex=.92, anillos=(1, .76, .52, .28, .1))                 # la redonda: nace detrás de la raya y la ensancha cuando está oscuro o se enternece
    m.pieza('Parpado' + l, c, 'Cabeza'); rr = R + .018 + AIRE_P; filas = []
    for e, k0 in ((32, 1.012), (36, 1.014), (43, 1.002), (54, .996), (67, .980), (82, .950), (99, .905), (113, .80), (129, .54)):
        f = []
        for x, k1 in ((-62, .70), (-54, .90), (-44, 1), (-33, 1), (-22, 1), (-11, 1), (0, 1), (11, 1), (22, 1), (33, 1), (44, 1), (54, .90), (62, .70)): xx = math.radians(x); y = math.radians(e - (.0045*x*x if e < 45 else .002*x*x) + x*sg*(.13 if e < 36 else .10 if e < 45 else .05)); d = s*math.sin(xx) + (n*math.cos(y) + u*math.sin(y))*math.cos(xx); f.append((c + d*rr*k0*k1, d))
        filas.append(f)
    tela(m, filas, .008, lambda uu, v, cc, nor: U1 if uu < .16 else (O3 if uu < .28 else O2), jit=.05)
    m.pieza('ParpadoB' + l, c, 'Cabeza'); rr = R + .017 + AIRE_P*.8; filas = []                                         # el de abajo: escondido hasta que sonríe con los ojos
    for e, k0 in ((-37, 1.006), (-42, 1.004), (-54, .985), (-68, .95), (-84, .88)):
        f = []
        for x, k1 in ((-56, .84), (-42, .97), (-28, 1), (-14, 1), (0, 1), (14, 1), (28, 1), (42, .97), (56, .84)): xx = math.radians(x); y = math.radians(e + .0050*x*x + x*sg*.10); d = s*math.sin(xx) + (n*math.cos(y) + u*math.sin(y))*math.cos(xx); f.append((c + d*rr*k0*k1, d))
        filas.append(f)
    tela(m, filas, .007, lambda uu, v, cc, nor: U1 if uu < .22 else C1, jit=.05)
    m.en('Cabeza'); q = []                                                                                             # la ojera crema: le abre la mirada
    for x in np.linspace(-33, 33, 9): y = -31*math.sqrt(max(0, 1 - (x/46)**2)) + x*sg*.20; a, b = math.radians(x), math.radians(y); d = n*math.cos(a)*math.cos(b) + s*math.sin(a)*math.cos(b) + u*math.sin(b); q.append((c + d*(R + .002), d))
    m.trazo(q, .018, .012, C0, 'Pelo', lambda w: .35 + .75*math.sin(math.pi*w))
    # ojos cerrados de contento: una tapa y el arco ^ encima
    m.pieza('Feliz' + l, c, 'Cabeza', .002); D = lambda x, y: s*math.sin(x)*math.cos(y) + n*math.cos(x)*math.cos(y) + u*math.sin(y); R2_ = R + .034
    tela(m, [[(c + D(math.radians(x), math.radians(y))*R2_*(1 - .05*(abs(x)/44)**4), D(math.radians(x), math.radians(y))) for x in np.linspace(-44, 44, 11)] for y in np.linspace(40, -36, 8)], .004, lambda uu, v, cc, nn: mz(O1, C1, min(1, max(0, uu*1.5 - .35))), jit=.04); q = []
    for x, y in ((-34, -13), (-26, -3), (-15, 6), (0, 10), (15, 6), (26, -3), (34, -13)): a, b = math.radians(x), math.radians(y + x*sg*.14); q.append(c + (s*math.sin(a) + (n*math.cos(b) + u*math.sin(b))*math.cos(a))*(R2_ + .008))
    m.tubo(q, [.008, .013, .0165, .0175, .0165, .013, .008], U2, 'Pelo', n=6, jit=0)

def cicatriz_viva(m):
    c, n, s, u, R = EJE_OJO['I']; pf = lambda w: math.sin(math.pi*min(1, .10 + .82*w))**.7
    def q(x, y): a, b = math.radians(x), math.radians(y); d = s*math.sin(a) + (n*math.cos(b) + u*math.sin(b))*math.cos(a); return c + d*(R + AIRE_P + float(np.interp(y, [34, 44, 60, 76], [.036, .034, .031, .026]))), d
    m.en('ParpadoI'); m.trazo([q(x, y) for x, y in linea([(11, 74), (3, 61), (-6, 48), (-15, 35)], n=4)], .0125, .012, K0, 'Piel', pf); m.en('Cabeza'); m.trazo([en_cara(m, a, e) for a, e in linea([(-47, -3), (-50, -9), (-54, -16)], n=4)], .0115, .024, K1, 'Piel', pf)

def bigotes_vivos(m):
    for sg, l in ((1, 'D'), (-1, 'I')):
        m.pieza('Bigotes' + l, h_(sg*.120, -.105, .325), 'Hocico' + l)
        for i, (x, y, z, a, b, L) in enumerate(((.128, -.076, .345, .30, .16, .44), (.140, -.098, .332, .10, .02, .50), (.138, -.120, .322, -.12, -.16, .47), (.126, -.140, .318, -.34, -.34, .38))):
            p = h_(sg*x, y, z); q = [p + V(sg*L*t, L*(a*t - (a - b)*t*t*.5 - .10*t*t), -.22*L*t - .16*L*t*t) for t in np.linspace(0, 1, 7)]; m.en('Bigotes' + l); m.tubo(q, [.0050*(1 - t)**.7 + .0006 for t in np.linspace(0, 1, 7)], C0, 'Pelo', n=4, jit=.0)
            r = m.pegar(['Hocico' + l], [p + V(sg*.2, 0, .12)], [V(-sg*.2, 0, -.12)])[0]
            if r: m.en('Hocico' + l); m.gema(r[0], r[1], .0085, .003, O4, 'Pelo', n=5)
        m.en('Cabeza')
        for a, b, L in ((.35, .8, .22), (.62, .62, .20)): p, n = en_cara(m, sg*26, 41); q = [p + n*.01 + V(sg*L*a*t, L*b*t, L*.7*t - L*.75*t*t) for t in np.linspace(0, 1, 6)]; m.tubo(q, [.0038*(1 - t)**.7 + .0006 for t in np.linspace(0, 1, 6)], C0, 'Pelo', n=4, jit=0)
        # cachetes colorados: solo cuando se enternece
        m.pieza('Rubor' + l, en_cara(m, sg*48, -13)[0], 'Cabeza', .002)
        for da in (-7, 0, 7): q = [en_cara(m, sg*(47 + da) + sg*dx, -9 + dy) for dx, dy in ((3.2, 5.5), (0, 0), (-3.2, -5.5))]; m.trazo([(p + n*.016, n) for p, n in q], .0135, .010, K1, 'Piel', lambda w: math.sin(math.pi*(.2 + .6*w)))


# ------------------------------------------------------------------------------ el pelo que se mueve
GOLA = {}                                                       # gajo -> (ángulo, hacia afuera): para erizarla
def melena_viva(m):
    """La gola en 8 gajos por vuelta (los de abajo siguen al pecho y los de arriba al cuello), las patillas, y la nuca en cinco columnas por dos pisos."""
    az = random.Random(23); GOLA.clear()
    for k in range(8):
        g = 45*k; d = polar(g); m.pieza(f'Gola{k}', V(d[0]*.235, 1.405, .005 + d[2]*.185), 'Torso'); GOLA[f'Gola{k}'] = (g, d); m.pieza(f'Gorja{k}', V(d[0]*.200, 1.545, .028 + d[2]*.168), 'Cuello'); GOLA[f'Gorja{k}'] = (g, d)
    def tinte(g, i, j):
        a = abs(((g + 180) % 360) - 180)
        if a < 34: return (C2, C0) if i % 3 else (C1, C0)
        if a < 58: return ((O2, O0), (C3, C1), (O2, O1))[i % 3]
        if a < 108: return ((O4, O2), (O3, O1), (O4, O1), (O5, O2))[(i + j) % 4]
        return ((O5, O3), (O4, O2), (O6, O4), (O5, O2))[(i + j) % 4]
    def mata(p, d0, d1, n, L, w, a, b, tres=True):
        s = uni(cruz(d0, n)) if np.linalg.norm(cruz(d0, n)) > .05 else uni(cruz(n, Y))
        for e, f, ww in ((0, 1.0, 1.0), (.72, .80, .72), (-.70, .76, .70))[:3 if tres else 1]: guedeja(m, p + s*w*e*.8 - n*(.014 if e else 0), d0 + s*e*.30, d1 + s*e*.24 + V(*(az.uniform(-.10, .10) for _ in 'xyz')), n, L*f*az.uniform(.92, 1.10), w*ww, w*.50*ww, mz(a, b, .0 if e == 0 else .12), mz(b, a, .0 if e == 0 else .30), ese=.25)
    for j, (pz, y, z, a, f, b, N, La, Ll, Lt, w, ab) in enumerate((('Gola', 1.372, .004, .270, .205, .222, 20, .285, .270, .180, .058, .30), ('Gola', 1.425, .006, .240, .185, .205, 20, .290, .310, .230, .060, .55), ('Gorja', 1.500, .020, .222, .185, .200, 19, .300, .330, .270, .058, .80), ('Gorja', 1.575, .035, .215, .180, .195, 18, .270, .330, .280, .054, 1.0))):
        for i in range(N):
            g = 360*(i + (.5 if j % 2 else 0))/N + az.uniform(-4, 4); d = polar(g); c = math.cos(math.radians(g)); q = V(d[0]*a, y, z + d[2]*(f if c > 0 else b)); L = Ll + (La - Ll)*max(0, c)**1.5 + (Lt - Ll)*max(0, -c)**1.5; ab_ = ab*(1.0 - .45*max(0, c)**2); u, v = tinte(g, i, j)
            k = min(1.0, max(0.0, (-.12 - c)/.28)) if pz == 'Gola' else 0.0                                         # la fila de abajo nace debajo de la mantita: atrás va corta y pegada a la espalda, o le salen puntas de pelo por el medio
            e_ = min(1.0, max(0.0, (-.12 - c)/.28)) if pz == 'Gorja' else 0.0                                       # y la de arriba cae por afuera de la mantita, más corta, para no cruzarla
            m.en(f'{pz}{int(round(g/45)) % 8}'); mata(q - d*(.030 + .020*k), uni(mz(uni(d*(.75 + ab_) + Y*(.10*ab_ - .30)), -Y + d*.10, k)), uni(mz(uni(-Y + d*(.18 + .22*ab_ + .34*e_)), -Y + d*.02, k)), uni(d + Y*.55), L*(1 - .45*k - .42*e_), w, u, v)
    for sg, l in ((1, 'D'), (-1, 'I')):
        m.pieza('Patilla' + l, h_(sg*.280, .040, -.040), 'Cabeza'); m.pieza('PatillaB' + l, h_(sg*.235, -.150, .050), 'Cabeza')
        for i, (x, y, z, dx, dy, dz, L, a, b) in enumerate(((.300, .130, -.050, 1, .30, -.55, .210, O4, O2), (.322, .070, -.030, 1, .10, -.50, .260, O3, O1), (.330, .005, -.015, 1, -.12, -.46, .300, O4, O2), (.322, -.060, .000, 1, -.34, -.42, .320, O2, O0), (.298, -.120, .020, .95, -.62, -.36, .310, C2, C0), (.258, -.170, .045, .80, -.90, -.24, .290, C2, C0), (.205, -.205, .080, .55, -1, -.10, .260, C1, C0), (.310, .040, -.120, 1, .05, -.8, .290, O5, O3), (.312, -.050, -.110, 1, -.25, -.8, .320, O5, O2), (.280, -.140, -.090, .9, -.6, -.6, .320, O4, O1))):
            m.en(('PatillaB' if y < -.10 and z > 0 else 'Patilla') + l); d = V(sg*dx, dy, dz); mata(h_(sg*x*.90, y, z), uni(d + Y*.10), uni(d*.45 - Y*.85), uni(V(sg*.6, .35, .75)), L, .046, a, b)
    for p_, y0 in (('A', .200), ('B', .020)):
        for c in range(5): d = polar(108 + 144*(c + .5)/5); m.pieza(f'Nuca{p_}{c}', h_(d[0]*.19, y0, -.040 + d[2]*.19), 'Cabeza')
    for j, (y, r, zz, L, nn, w) in enumerate(((.235, .150, .95, .420, 5, .058), (.180, .225, .95, .460, 6, .062), (.090, .268, .92, .440, 7, .062), (-.020, .280, .90, .380, 7, .060), (-.125, .245, .90, .300, 7, .056))):
        for i in range(nn):
            t = (i + (.25 if j % 2 else .5))/nn; g = 108 + 144*t; d = polar(g); u, v = ((O5, O3), (O4, O2), (O4, O1), (O5, O2), (O3, O1))[(i*2 + j) % 5]; m.en(f"Nuca{'A' if j < 2 else 'B'}{min(4, int(t*5))}")
            viste(m, 'sin_casco' if j < 2 else None, mata, h_(d[0]*r, y, -.040 + d[2]*r*zz), uni(d*.9 + Y*(.40 - .14*j)), uni(d*(.40 - .04*j) - Y*1.0 + V((t - .5)*-.5, 0, 0)), uni(d + Y*.7), L*az.uniform(.90, 1.10), w, u, v)

TRENZA = [V(-.150, 1.420, .215), V(-.185, 1.330, .290), V(-.180, 1.220, .325), V(-.172, 1.110, .322)]
def trenza_viva(m, r=.030):
    P, c0, c1 = TRENZA, O2, O4; L = [0]
    for a, b in zip(P[:-1], P[1:]): L.append(L[-1] + np.linalg.norm(b - a))
    cl = list(zip(L, P)); n = int(L[-1]/(r*.92)); N = Z; pa = 'Torso'; en = lambda u: m.en(f'Trenza{min(2, int(3*u/L[-1]))}')
    for k in range(3): pa = m.pieza(f'Trenza{k}', curva(cl, L[-1]*k/3), pa)
    for i in range(n): u = L[-1]*(i + .5)/n; c = curva(cl, u); d = uni(curva(cl, min(L[-1], u + .01)) - curva(cl, max(0, u - .01))); S, N = marco(d, N); sg = 1 if i % 2 else -1; k = 1 - .35*i/n; en(u); bola(m, c + S*sg*r*.42*k, (r*.70*k, r*1.05*k, r*.72*k), c0 if i % 3 else c1, n=7, eje=uni(d - S*sg*.75), jit=.05)
    for t in (.30, .86): c = curva(cl, L[-1]*t); d = uni(curva(cl, L[-1]*t + .01) - curva(cl, L[-1]*t - .01)); S, N = marco(d, Z); k = 1 - .35*t; en(L[-1]*t); m.loft([ovalo(c + d*h, S, N, r*q*k, r*q*k, n=9, p=2.1, fase=.5) for h, q in ((-.020, 1.05), (-.014, 1.28), (.014, 1.28), (.020, 1.05))], oro, 'Metal', jit=.02)
    d = uni(P[-1] - P[-2]); m.en('Trenza2'); [m.mechon(P[-1] - d*.012 + V(a, 0, b), uni(d + V(a*9, 0, b*9)), .085, .016, .012, c1, c0, arriba=Z, quilla=.6) for a, b in ((0, .006), (.008, -.004), (-.008, -.004))]

# Las trenzas que se pueden elegir (la melena suelta, con su trencita, es la de siempre). La de adelante es la de su izquierda; la otra es su espejo.
TRENZA_L = [V(.262, 1.560, .110), V(.266, 1.455, .238), V(.232, 1.325, .338), V(.205, 1.180, .376), V(.190, 1.030, .372), V(.182, .890, .346)]
TRENZA_E = [V(0, 1.930, -.225), V(0, 1.880, -.475), V(0, 1.710, -.620), V(0, 1.500, -.640), V(0, 1.290, -.600), V(0, 1.100, -.545), V(0, .940, -.500)]
def trenza_gorda(m, nombre, madre, P, r, tramos, raices, afuera, az):
    """Una trenza de tres cabos hecha de mechones: cada nudo cruza de un lado al otro. Nace juntando los mechones de «raices» [(punto, hacia dónde)], la amarra su propio pelo y termina en
    un pincel. Cada tramo es un hueso, para que cuelgue y se meza (maine_coon_huesos.py). afuera: hacia dónde mira la trenza."""
    L = [0.0]
    for a, b in zip(P[:-1], P[1:]): L.append(L[-1] + float(np.linalg.norm(b - a)))
    cl = list(zip(L, P)); T = L[-1]; en = lambda u: m.en(f'{nombre}{min(tramos - 1, int(tramos*max(0, u)/T))}'); pa = madre; g = lambda u: r*(1 - .30*u/T)*min(1, .62 + .38*u/(T*.12)); nudos = [g(0)*.30]
    while nudos[-1] < T*.93 - g(T)*.7: nudos.append(nudos[-1] + g(nudos[-1])*.62)                                         # tan seguidos que cada cabo pisa al de más arriba: con aire entre ellos parecen cuentas de un collar
    dire = lambda u: uni(curva(cl, min(T, u + .012)) - curva(cl, max(0, u - .012)))
    for k in range(tramos): pa = m.pieza(f'{nombre}{k}', curva(cl, T*k/tramos), pa)
    for q, d in raices:                                                                                                # el pelo que se junta
        en(0); q = np.asarray(q, float); a = curva(cl, T*.055); d = uni(d); fu = uni(uni(a - q) + dire(0)*.25); guedeja(m, q, d, fu, uni(np.asarray(afuera, float) + d*.3), float(np.linalg.norm(a - q))*1.16, r*.62, r*.40, O4 if az.random() < .3 else O3, O2 if az.random() < .6 else O1, ese=.10, jit_p=.05)
    for i, u in enumerate(nudos):
        c = curva(cl, u); d = dire(u); N = np.asarray(afuera, float); N = uni(N - d*np.dot(N, d)); S = uni(cruz(d, N)); sg = 1 if i % 2 else -1; k = g(u); eje = uni(d*.80 - S*sg*.60); la = uni(cruz(eje, N)); q = c + S*sg*k*.40 + N*k*(.05 + .04*(i % 2)); en(u)
        a, b = (O6, O5) if i % 3 == 1 else ((O4, O1), (O3, O0), (O3, O1), (O3, O0))[i % 4]                             # uno de los tres cabos es del color de las rayas: así se lee trenza de lejos. Hondo en la raíz y claro en la punta
        bola(m, q - N*k*.06, (k*.56, k*1.10, k*.66), O6 if i % 3 == 1 else mz(O3, O4, .4), n=8, eje=eje, jit=.05)
        for e, f in ((0, 1.0), (.55, .82), (-.55, .82)): m.mechon(q - eje*k*1.08 + la*k*.46*e + N*k*(.50 - .16*abs(e)), uni(eje + N*.10 + V(*(az.uniform(-.05, .05) for _ in 'xyz'))), k*2.16*f*az.uniform(.96, 1.05), k*.36, k*.20, a, b, arriba=N, dobla=-N*.30, quilla=.5, perfil=MECHA)
    u = T*.93; c = curva(cl, u); d = dire(u); S, N = marco(d, afuera); k = g(u); en(u)                                  # la amarra, con su propio pelo
    for h in (-.030, .000, .030): m.loft([ovalo(c + d*(h*r/.075 + x), S, N, k*w, k*w, n=9, p=2.1, fase=.5) for x, w in ((-.016*r/.075, .66), (-.008*r/.075, .86), (.008*r/.075, .86), (.016*r/.075, .66))], O6 if h == 0 else O5, 'Pelo', jit=.04)
    m.en(f'{nombre}{tramos - 1}'); c = P[-1] - d*r*.2
    for j, (nn, ab, l) in enumerate(((6, .46, 1.9), (6, .28, 2.7), (4, .10, 3.6))):
        for i in range(nn): t = 2*math.pi*(i + .5*(j % 2))/nn; e = S*math.cos(t) + N*math.sin(t); guedeja(m, c + e*k*.30, uni(d + e*ab), uni(d*1.0 + e*ab*.25), e, r*l*az.uniform(.82, 1.12), r*.36, r*.24, O5 if j == 0 and i % 2 else O4 if i % 3 else O3, O2 if (i + j) % 2 else O1, ese=.20, jit_p=.05)

def trenzas_adelante(m):
    """Dos trenzas gruesas que nacen detrás de los cachetes y le caen por el pecho."""
    for sg, l in ((1, 'D'), (-1, 'I')):
        az = random.Random(140 + sg); q = V(sg, 1, 1); trenza_gorda(m, 'Trenza' + l, 'Torso', [p*q for p in TRENZA_L], .080, 4, [(V(sg*x, y, z), V(sg*a, b, c)) for x, y, z, a, b, c in ((.240, 1.640, .020, .8, -.2, .4), (.285, 1.625, -.030, .9, -.3, .5), (.205, 1.610, .120, .5, -.2, .8), (.300, 1.580, .010, .9, -.6, .5), (.230, 1.580, .150, .4, -.5, .8))], V(sg*.35, .05, 1), az)

def trenza_atras(m):
    """Una trenza gruesa desde la coronilla hasta media espalda: es lo que más se le ve jugando."""
    az = random.Random(150); R = []
    for j, (y, n, gr, rr) in enumerate(((.175, 5, 78, .215), (.085, 6, 104, .262), (-.005, 5, 84, .285))):
        for i in range(n): d = polar(180 + gr*((i + .5)/n - .5)*1.7); R.append((h_(d[0]*rr, y, -.040 + d[2]*rr*.94), d*.85 + Y*(.30 - .20*j)))
    trenza_gorda(m, 'TrenzaE', 'Cabeza', TRENZA_E, .108, 5, R, V(0, .12, -1), az)

def orejas(m):
    """Las dos orejas. La derecha va dos veces donde está el mordisco: mordida y sana, cada una en su ranura."""
    viste(m, joyas, oreja, m, 1); viste(m, joyas, oreja, m, -1); q = Modelo('oreja', 5); materiales_vivos(q); q.pieza('Cabeza', (0, 0, 0)); oreja(q, -1, True); A, B = m.piezas['OrejaI']['caras'], q.piezas['OrejaI']['caras']; assert len(A) == len(B); n = 0
    for f, g in zip(list(A), B):
        if np.allclose(np.asarray(f[0]), np.asarray(g[0]), atol=1e-6): continue
        n += 1
        for c, r in ((f, 'var_mordida'), (g, 'var_sana')): mt = c[3] + '|' + r; m.mats.setdefault(mt, m.mats[c[3]]); c[3] = mt
        A.append(g)
    assert n, 'la oreja sana salió igual a la mordida'

def choques_trenza(P, W, pos, atras):
    """Lo que las trenzas no pueden atravesar, con lo gordo de la trenza ya sumado: el cuerpo con armadura y mantita, los hombros y la cabeza."""
    g = .076 if not atras else .098; T, t0 = W['Torso'], pos['Torso']; a = lambda c: t0 + T @ (np.asarray(c, float) - P['Torso']); r = lambda x, y, z: np.array([x + g, y + g, z + g])
    Q = [(a((0, 1.230, .010)), T, r(.365, .30, .300)), (a((0, 1.020, .005)), T, r(.310, .24, .268)), (pos['Cadera'] + W['Cadera'] @ (V(0, .850, -.005) - P['Cadera']), W['Cadera'], r(.300, .18, .262))]
    if atras: Q.append((pos['Cabeza'] + W['Cabeza'] @ (HC + V(0, .02, -.02) - P['Cabeza']), W['Cabeza'], r(.26, .27, .27)))
    else:
        for l in 'DI':
            if 'Brazo' + l in pos: Q.append((pos['Brazo' + l], T, r(.150, .150, .150)))
    return Q

N_COLA = 9
COLA = [V(0, .800, -.215), V(.030, .712, -.375), V(.130, .640, -.530), (.310, .640, -.640), (.500, .760, -.680), (.620, .960, -.660), (.680, 1.180, -.620), (.760, 1.370, -.600)]
def curva_cola(): cl = [(i/(len(COLA) - 1), np.array(q, float)) for i, q in enumerate(COLA)]; X_ = np.array([curva(cl, u) for u in np.linspace(0, 1, 201)]); s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(X_, axis=0), axis=1))]); return lambda u: np.array([np.interp(u*s[-1], s, X_[:, k]) for k in range(3)])
JUNTAS = [curva_cola()(i/N_COLA) for i in range(N_COLA + 1)]
def cola_viva(m):
    """El plumero de anillos oscuros, en nueve tramos. «ColaE» es el pelo parado del susto: escondido hasta que hace falta."""
    f = curva_cola(); az = random.Random(31); K = 22; X_ = [f(i/K) for i in range(K + 1)]; rr = lambda u: float(np.interp(u, (0, .08, .22, .45, .70, .88, 1), (.050, .072, .108, .140, .146, .105, .035))); N = Z; M = []; pa = 'Cadera'
    for i in range(N_COLA): pa = m.pieza(f'Cola{i}', JUNTAS[i], pa)
    for i, x in enumerate(X_): d = uni(X_[min(K, i + 1)] - X_[max(0, i - 1)]); S, N = marco(d, N); M.append((x, d, S, N))
    osc = lambda u: u > .93 or (u*7.2) % 1 > .56; tr = lambda u: min(N_COLA - 1, int(u*N_COLA + 1e-6))
    for i in range(N_COLA):                                                                                            # el cuerpo de la cola: cada tramo entra un poco en el que sigue
        a, b = i/N_COLA, (i + 1)/N_COLA; m.en(f'Cola{i}'); U = np.linspace(a - .012 if i else 0, b + .030 if i < N_COLA - 1 else 1, 4); secs = []
        for u in U: k = min(K, max(0, u*K)); j = min(K - 1, int(k)); d, S, N_ = M[j][1], M[j][2], M[j][3]; secs.append(ovalo(f(u), S, N_, rr(u)*.86, rr(u)*.86, n=9, p=2.1, fase=.5))
        m.loft(secs, lambda u, k, c, n, a=a, b=b: O5 if osc(a + (b - a)*u) else O3, jit=.05)
    for i in range(1, K + 1):
        x, d, S, N_ = M[i]; u = i/K; r = rr(u); n = 9 if u < .2 else 12; L = float(np.interp(u, (0, .2, .5, .85, 1), (.105, .185, .235, .235, .20))); o = osc(u + .02); m.en(f'Cola{tr(max(0, u - .02))}')
        for k in range(n): t = 2*math.pi*(k + (.5 if i % 2 else 0))/n; e = S*math.cos(t) + N_*math.sin(t); a, b = ((O6, O5), (O6, O4))[k % 2] if o else ((O2, O1), (O2, O0), (O3, O1), (O1, O0))[(k + i) % 4]; guedeja(m, x + e*r*.55 - d*.02, uni(d*.55 + e*.95), uni(d*1.0 + e*.42 - Y*.12), e, L*az.uniform(.88, 1.12), .046*(.8 + .4*r/.146), .024, a, b, ese=.15)
    x, d, S, N_ = M[-1]; [guedeja(m, x + (S*a + N_*b)*.02, uni(d + (S*a + N_*b)*.4), uni(d + (S*a + N_*b)*.1), S*a + N_*b + Z*.01, .24, .036, .020, O6, U1) for a, b in ((1, 0), (-.5, .8), (-.5, -.8), (0, 0))]
    for i in range(1, N_COLA):
        m.pieza(f'ColaE{i}', (JUNTAS[i] + JUNTAS[i + 1])/2, f'Cola{i}', .002)
        for h in (.25, .75):
            u = (i + h)/N_COLA; x, d, S, N_ = M[int(u*K)]; x = f(u); r = rr(u)
            for k in range(11): t = 2*math.pi*(k + h)/11; e = S*math.cos(t) + N_*math.sin(t); m.mechon(x + e*r*.7, uni(e + d*.10), .30*az.uniform(.85, 1.15), .040, .030, O6 if osc(u) else O3, O4 if osc(u) else O0, arriba=d, quilla=1.0, perfil=((0, .8), (.35, 1), (.75, .5), (1, 0)))


# ------------------------------------------------------------------------------ la mantita
FM, CM, LM = 13, 13, .800; FHM, CHM = (0, 3, 6, 9, 12), (0, 2, 4, 6, 8, 10, 12); MANTA = {}; U_M = np.linspace(0, 1, CM)
def plano_manta(): return [[((u - .5)*(.98 + .22*f/(FM - 1)), -LM*f/(FM - 1)) for u in U_M] for f in range(FM)]
def agarre_manta(): return np.array([V(.285*math.cos(math.pi*u), 1.425 - .015*math.sin(math.pi*u), .030 - .262*math.sin(math.pi*u)) + V(math.cos(math.pi*u), 0, -math.sin(math.pi*u))*.010*math.cos(u*2*math.pi*5) for u in U_M])
def brazos_manta(W, pos):
    """Los brazos como los siente la mantita, con armadura y todo: [(desde, hasta, radio, radio)]."""
    L = []
    for l, sg in (('D', 1), ('I', -1)):
        L.append((pos['Brazo' + l], pos['Antebrazo' + l], .180, .150))
        if 'Mano' + l in pos: x = pos['Mano' + l]; L += [(pos['Antebrazo' + l], x, .150, .125), (x, x + W['Mano' + l] @ V(sg*.075, -.135, .045), .125, .105)]
    return L

def choques_manta(P, W, pos):
    """Lo que la mantita no puede atravesar: espalda, caderas, hombreras, brazos y el comienzo de la cola."""
    from pano import elipsoide, capsula
    T, t0, K, k0 = W['Torso'], pos['Torso'], W['Cadera'], pos['Cadera']; a = lambda R, x, pv, c: x + R @ (np.asarray(c, float) - pv); b = lambda c, r: elipsoide(a(T, t0, P['Torso'], c), T, r)
    Q = [b(V(0, 1.250, .000), (.390, .27, .305)), b(V(0, 1.040, .000), (.345, .23, .288)), elipsoide(a(K, k0, P['Cadera'], V(0, .870, -.005)), K, (.325, .18, .292)), b(V(0, 1.480, .01), (.21, .12, .21))]          # un par de centímetros de más: la tela se dibuja recta entre hueso y hueso y si no, se le asoma el cinturón
    for l, sg in (('D', 1), ('I', -1)): Q.append(elipsoide(pos['Brazo' + l], T, (.225, .205, .225) if sg > 0 else (.205, .195, .215))); Q.append(capsula(pos['Muslo' + l], pos['Canilla' + l], .190, .150))
    Q += [capsula(*q) for q in brazos_manta(W, pos)]
    if 'Cola0' in pos: Q += [capsula(pos['Cola0'], pos['Cola2'], .095, .145), capsula(pos['Cola2'], pos['Cola4'], .145, .175), capsula(pos['Cola4'], pos['Cola6'], .175, .180)]
    return Q

def choques_cola(P, W, pos):
    """Lo que la cola no puede atravesar: muslos, canillas, pies y caderas, ya con el gordo de la cola sumado."""
    Q = []; g = .105
    for l in 'DI':
        A, B, C = pos['Muslo' + l], pos['Canilla' + l], pos['Pie' + l]
        for a, b, r in ((A, B, .135), (B, C, .115), (C, C + W['Pie' + l] @ V(0, -.09, .13), .110)): u = b - a; L = float(np.linalg.norm(u)); u = u/max(L, 1e-6); S, N = marco(u); Q.append(((a + b)/2, np.stack([S, u, N], 1), np.array([r + g, L/2 + r*.75 + g, r + g])))
    Q.append((pos['Torso'] + W['Torso'] @ (V(0, 1.10, 0) - P['Torso']), W['Torso'], np.array([.33 + g, .36 + g, .27 + g]))); return Q

def manta_viva(m):
    """La mantita del boceto, dibujada sobre la forma en que cae sola; después se dobla entre 15 huesos."""
    from pano import Pano
    from scipy.spatial import cKDTree
    P = {n: q['pivote'] for n, q in m.piezas.items()}; W = {n: np.eye(3) for n in P}; pa = Pano(plano_manta(), gravedad=13.0, aire=3.0, doblez=.12, roce=.2, freno=1.4); ag = agarre_manta(); ab = uni(-Y - Z*.30); pa.poner([[ag[c] + ab*LM*f/(FM - 1) - Z*.02 for c in range(CM)] for f in range(FM)]); ch = choques_manta(P, W, {n: x for n, x in P.items() if not n.startswith('Cola')})        # sin la cola: si no, queda colgada encima de ella y el molde sale doblado
    for i in range(300): pa.paso(ag, ch, 1/60, (0, 0, -.35))
    Q = pa.malla(); MANTA.update(malla=Q, marcos=pa.marcos(FHM, CHM)); C, F = 21, 16                                    # se dibuja más fina de lo que se simula
    def pt(v, u): x, y = min(CM - 1.001, max(0, v*(CM - 1))), min(FM - 1.001, max(0, u*(FM - 1))); i, j = int(y), int(x); a, b = y - i, x - j; cr = lambda A, t: A[0]*(-.5*t + t*t - .5*t**3) + A[1]*(1 - 2.5*t*t + 1.5*t**3) + A[2]*(.5*t + 2*t*t - 1.5*t**3) + A[3]*(-.5*t*t + .5*t**3); g = lambda q, n: min(n - 1, max(0, q)); return cr([cr([Q[g(i + di, FM), g(j + dj, CM)] for dj in (-1, 0, 1, 2)], b) for di in (-1, 0, 1, 2)], a)
    ce = V(0, 1.1, 0)
    def f(v, u, k=.015):
        p = pt(v, u); du, dv = pt(min(1, v + .01), u) - pt(max(0, v - .01), u), pt(v, min(1, u + .01)) - pt(v, max(0, u - .01)); n = uni(np.cross(du, dv)); n = n if np.dot(n, p - ce) > 0 else -n; return p + n*k, n
    m.pieza('Manta', (0, 0, 0), 'Torso'); mal = [[f(c/(C - 1), r/(F - 1), 0) for c in range(C)] for r in range(F)]
    def cuadros(u, v, c, n):
        if u > .945 or v < .045 or v > .955: return C1 if int(v*40 + u*30) % 2 else C2
        i, j = int(u/.945*5), int((v - .045)/.91*7); return (T1, T2, T3)[(i*2 + j) % 3] if (i, j) not in ((3, 1), (1, 5)) else R2 if (i, j) == (3, 1) else mz(O1, C2, .3)
    tela(m, mal, .014, cuadros, jit=.05); esc = (1.08, LM); lado = 1.0 if (Q[2, -1] - Q[2, 0])[0] < 0 else -1.0
    def bord(P_, cv, cu, k, col, alto=.010): r = region([(cv + lado*x*k/esc[0], cu - y*k/esc[1]) for x, y in P_]); bisel(m, f, r, [(0, 0), (.006, alto), (.02, alto)], .05, .066, col, 'Pelo', esc=esc, jit=.05)
    lu = [(math.cos(t), math.sin(t)) for t in np.linspace(math.radians(42), math.radians(318), 22)] + [(.36 + .80*math.cos(t), .80*math.sin(t)) for t in np.linspace(math.radians(292), math.radians(68), 18)]; bord([(x*.96 - .02, y) for x, y in lu], .47, .62, .170, lambda *q: G1); c0 = (.47 + lado*.052/esc[0], .626); k = .077; bord(HUELLA, *c0, k, lambda *q: C0)
    for x, y, a, b_, g in DEDOS_H: g = math.radians(g); bord([(x + a*math.cos(t)*math.cos(g) - b_*math.sin(t)*math.sin(g), y + a*math.cos(t)*math.sin(g) + b_*math.sin(t)*math.cos(g)) for t in np.linspace(0, 2*math.pi, 11)[:-1]], *c0, k, lambda *q: C0)
    pez = [(-1, .55), (-.62, .12), (-.2, .46), (.35, .42), (.85, 0), (.35, -.42), (-.2, -.46), (-.62, -.12), (-1, -.55)]; est = [(math.cos(math.pi*i/5 + math.pi/2)*(1 if i % 2 == 0 else .42), math.sin(math.pi*i/5 + math.pi/2)*(1 if i % 2 == 0 else .42)) for i in range(10)]
    for P_, v, u, k, col in ((pez, .165, .40, .046, O0), (pez, .80, .82, .046, O0), (pez, .84, .30, .040, C1), (pez, .30, .86, .042, C1), (est, .26, .22, .030, G0), (est, .72, .16, .026, G0), (est, .86, .58, .030, G0), (est, .15, .70, .026, G0), (est, .56, .87, .026, G0)): bord(P_, v, u, k, (lambda *q, c=col: c), .007)
    az = random.Random(3)
    for c in np.linspace(0, 1, 36): p, n = f(c, .999); q, _ = f(c, .93); d = uni(p - q); m.mechon(p - n*.015 - d*.01, uni(d + V(az.uniform(-.2, .2), -.15, 0)), .066*az.uniform(.85, 1.15), .013, .008, C1, C0, arriba=n, quilla=.8, perfil=((0, .6), (.5, 1), (.85, .9), (1, .3)))
    for a in FHM[1:]:
        for c in CHM: m.pieza(f'Manta{a}_{c}', MANTA['marcos'][a, c][0], 'Torso')
    G = np.array([(v, u) for u in np.linspace(0, 1, 81) for v in np.linspace(0, 1, 97)]); arbol = cKDTree(np.array([pt(*q) for q in G])); H = ['Torso'] + [f'Manta{a}_{c}' for a in FHM[1:] for c in CHM]
    def pesos(X_):
        uv = G[arbol.query(X_)[1]]; w = np.zeros((len(X_), len(H))); fi, co = uv[:, 1]*(FM - 1), uv[:, 0]*(CM - 1); fh, chh = np.array(FHM, float), np.array(CHM, float); i = np.clip(np.searchsorted(fh, fi, 'right') - 1, 0, len(fh) - 2); j = np.clip(np.searchsorted(chh, co, 'right') - 1, 0, len(chh) - 2); a = np.clip((fi - fh[i])/(fh[i + 1] - fh[i]), 0, 1); b = np.clip((co - chh[j])/(chh[j + 1] - chh[j]), 0, 1); n = np.arange(len(X_)); K = len(CHM); ix = lambda r, c: np.where(r == 0, 0, 1 + (r - 1)*K + c)
        for r, c, q in ((i, j, (1 - a)*(1 - b)), (i, j + 1, (1 - a)*b), (i + 1, j, a*(1 - b)), (i + 1, j + 1, a*b)): np.add.at(w, (n, ix(r, c)), q)
        return H, w
    m.blandas['Manta'] = pesos
    # el nudo: dos puntas que asoman por delante, sobre el hombro izquierdo
    A = V(.205, 1.330, .268); m.en('Torso'); bola(m, A, (.062, .050, .046), lambda u, k, cc, n: T1 if k % 3 else T2, n=9, jit=.06)
    for q_, (d0, d1, L, w) in zip('AB', ((V(.35, -.75, .55), V(.10, -1, .16), .330, .066), (V(-.15, -.85, .5), V(-.16, -1, .20), .265, .058))):
        x = A.copy(); K = 9; P_ = []
        for i in range(K + 1): u = i/K; d = uni(mz(d0, d1, suave(u))); P_.append((x.copy(), d)); x = x + d*L/K
        h0 = m.pieza(f'Nudo{q_}0', A, 'Torso'); h1 = m.pieza(f'Nudo{q_}1', P_[5][0], h0); m.pieza(f'Nudo{q_}', (0, 0, 0), h0); malla = []
        for i, (q, d) in enumerate(P_): u = i/K; S = uni(cruz(Z, -d) + V(0, 0, .25*math.sin(u*5))); n_ = uni(cruz(S, d)); n_ = n_ if n_[2] > 0 else -n_; malla.append([(q + S*v*w*(.42 + .58*suave(u*1.8)) + n_*(.012*math.cos(v*5 + u*3)), n_) for v in np.linspace(-1, 1, 6)])
        tela(m, malla, .012, lambda u, v, c, n: C1 if u > .90 else (T1 if (int(u*4) + int(v*2)) % 2 else T2), jit=.05); q, d = P_[-1]
        for v in np.linspace(-.9, .9, 8): m.mechon(q + X*v*w, uni(d + V(v*.12, 0, .1)), .050, .010, .007, C1, C0, arriba=Z, quilla=.8, perfil=((0, .6), (.5, 1), (.85, .9), (1, .3)))
        ej = uni(P_[-1][0] - A); t1 = float(np.dot(P_[5][0] - A, ej)); m.blandas[f'Nudo{q_}'] = (lambda X_, A=A, ej=ej, t1=t1, L=L, h=(h0, h1): (list(h), (lambda k: np.stack([1 - k, k], 1))(np.clip(((X_ - A) @ ej - t1 + .22*L)/(.44*L), 0, 1))))


# ------------------------------------------------------------------------------ casco: una frente de acero que pasa entre las orejas y baja por la nuca
BORDE_C = [(0, 35, 1), (6, 41), (12, 48), (17, 57), (21, 66), (27, 75), (38, 81), (54, 80), (68, 74), (78, 63), (87, 52), (100, 43), (120, 38), (150, 35), (180, 34)]
def casco(m):
    """Deja libres las orejas, la cara y la melena: una punta de acero sobre el ceño, con la pata de oro, y una cresta de hojas doradas que sigue hasta la nuca."""
    f = superficie(lambda a, e: _sobre_craneo(a, e, .030), lambda a, e: HC + V(0, .02, -.02)); m.en('Cabeza'); L_ = linea([(g, e, *r) for g, e, *r in BORDE_C], n=5); g_, e_ = [q[0] for q in L_], [q[1] for q in L_]; bajo = lambda g: float(np.interp(abs((g + 180) % 360 - 180), g_, e_))
    M = [0, 3, 6, 9, 12, 15, 18, 21, 25, 30, 38, 46, 54, 62, 70, 78, 87, 96, 106, 118, 132, 148, 164, 180]; G = [-g for g in M[::-1]][:-1] + M; niv = (0, .10, .26, .46, .70, 1.0); mal = [[f(g, bajo(g) + (90 - bajo(g))*t) for g in G] for t in niv]
    for i in range(len(niv) - 1):
        for j in range(len(G) - 1):
            q = [mal[i][j], mal[i][j + 1], mal[i + 1][j + 1], mal[i + 1][j]]; nn = uni(sum(x[1] for x in q)); P = [x[0] for x in q]; c = mz(A2, A1, min(1, max(0, .30 + .50*nn[1] + .15*nn[2]))) if i else mz(A2, A0, .75)
            for T_ in ((P[0], P[1], P[2]), (P[0], P[2], P[3])):
                k = np.cross(T_[1] - T_[0], T_[2] - T_[0]); L = np.linalg.norm(k)
                if L < 1e-9: continue
                k = k/L; T_ = T_ if np.dot(k, nn) > 0 else T_[::-1]; k = k if np.dot(k, nn) > 0 else -k; m.cara(np.array(T_), k, c*(1 + m.az.uniform(-.04, .04)), 'Metal')
    for sg in (1, -1): P = [f(sg*g, e)[0] for g, e in L_]; m.tubo(P, [.0165 if g < 24 else .0125 for g in g_], oro, 'Metal', n=6, tapas=(False, False), jit=.02)
    m.gema(f(0, 40)[0] + f(0, 40)[1]*.014, f(0, 40)[1], .026, .020, B1, 'Metal', n=6)
    fh = superficie(lambda x, y: f(x, 62 + y)[0], lambda x, y: HC); huella(m, fh, 0, 0, .062, dorado, (math.radians(1)*.30*.5, math.radians(1)*.30), alza=.006, alto=.016, du=5, dv=5)
    az = random.Random(71); T = [(78 + i*13.0) for i in range(6)]                                                      # la cresta: hojas de oro, de la coronilla a la nuca
    for i, t in enumerate(T):
        p = f(0, t)[0] if t <= 90 else f(180, 180 - t)[0]; n_ = uni(p - HC); at = uni(cruz(X, n_)); at = at if at[2] < 0 or i > 1 else -at; at = -at if at[1] > .3 and i > 0 else at
        for sg in (0, 1, -1): L = (.150, .185, .205, .200, .180, .150)[i]*(1 if sg == 0 else .80); m.mechon(p - n_*.012 + X*sg*.022, uni(n_*(.95 - .08*i) + at*.80 + X*sg*.34), L, .046 if sg == 0 else .036, .022, G2 if sg else G1, G0 if sg == 0 else G1, arriba=uni(cruz(at, X) if False else n_*-.4 - at), dobla=at*.16 - n_*.05, quilla=.45, mat='Metal', perfil=((0, .55), (.30, 1), (.66, .70), (1, 0)), jit_p=.04)
    for j, (e0, L, w, N) in enumerate(((44, .165, .046, 9), (37, .200, .052, 10))):                                      # y las de la nuca, que caen sobre la melena
        for i in range(N): g = 180 + (i - (N - 1)/2)*(156/N); p, n_ = f(g, e0); q, _ = f(g, e0 - 4); d = uni(q - p); m.mechon(p - d*.02 + n_*(.012 - .006*j), uni(d + n_*(.62 - .12*j)), L*az.uniform(.94, 1.06), w, .020, G2, G1 if j else G0, arriba=n_, dobla=d*.10, quilla=.35, mat='Metal', perfil=((0, .6), (.35, 1), (.72, .66), (1, 0)), jit_p=.05)

def _sobre_craneo(a, e, k):
    """Punto a k del cráneo, en la dirección (acimut, elevación): el casco copia la forma de la cabeza, pero lisa."""
    a, e = math.radians(a), math.radians(e); d = V(math.sin(a)*math.cos(e), math.sin(e), math.cos(a)*math.cos(e)); r = 1/math.sqrt((d[0]/.352)**2 + (d[1]/.296)**2 + ((d[2] + .0)/(.318 if d[2] > 0 else .345))**2); return HC + V(0, .004, -.012) + d*(r + k)


# ------------------------------------------------------------------------------ adornos de épico y legendario
AMATISTA = [rgb(c) for c in ('#f3d9ff', '#cf8bff', '#9a4df0', '#5b1fae')]
def cristal(m, p, d, L, r, az):
    """Prisma de seis caras con punta: cada cara con su tono, para que se lea como cristal."""
    d = uni(d); S, N = marco(d, Z if abs(d[2]) < .8 else X); a0 = az.uniform(0, 1); q = lambda t, k: np.array([p + d*L*t + (S*math.cos(a) + N*math.sin(a))*r*k for a in (2*math.pi*(i + a0)/6 for i in range(6))]); m.loft([q(-.10, .75), q(.10, 1.0), q(.68, .92), q(1.0, .04)], lambda u, k, c, n: AMATISTA[(k*2 + (u > .6)) % 4] if u < .6 else AMATISTA[(k % 2)], 'Cristal', (False, False), jit=.05)

def epico(m):
    az = random.Random(77)
    def hombros():
        for l, sg in (('D', 1), ('I', -1)):
            H = HOMBRO*V(sg, 1, 1); m.en('Hombrera' + l)
            for i, (x, y, z, dx, dy, dz, L, r) in enumerate(((.06, .165, -.05, .35, 1, -.30, .235, .038), (.12, .135, .02, .75, 1, .05, .180, .032), (-.01, .165, -.02, -.10, 1, -.15, .165, .030), (.10, .120, -.12, .65, .8, -.75, .170, .030), (.165, .070, -.05, 1.1, .5, -.2, .125, .024), (.02, .150, -.12, .0, .9, -.8, .130, .025))): cristal(m, H + V(sg*x, y, z), V(sg*dx, dy, dz), L, r, az)
    def cresta():
        m.en('Cabeza')
        for i, (e, L) in enumerate(((78, .13), (102, .19), (124, .22), (146, .18), (166, .12))): g, el = (0, e) if e <= 90 else (180, 180 - e); p = _sobre_craneo(g, el, .06); n = uni(p - HC); cristal(m, p, n + V(0, .25, -.25), L, .030, az)
    def pomo():
        m.en('Mandoble'); G, a, f, n = _ejes_arma(); cristal(m, G - a*.315, -a, .090, .034, az); [cristal(m, G + a*.262 + f*sg*.085, a*.85 + f*sg*.55, .115, .024, az) for sg in (1, -1)]
    viste(m, 'armadura_epico', hombros); viste(m, 'casco_epico', cresta); viste(m, 'arma_epico', pomo)

def legendario(m):
    """Alas de luz en la espalda, un sol detrás de la cabeza y alitas en los tobillos."""
    az = random.Random(88)
    def alas():
        for l, sg in (('D', 1), ('I', -1)):
            h0 = m.pieza('Ala' + l, V(sg*.130, 1.330, -.290), 'Torso'); h1 = m.pieza('AlaP' + l, V(sg*.520, 1.640, -.430), h0); A, B, C = V(sg*.130, 1.330, -.290), V(sg*.520, 1.640, -.430), V(sg*.860, 1.760, -.520); at = V(0, .05, -1)
            m.en(h0); m.tubo([A, mz(A, B, .5) + Y*.03, B], [.040, .036, .028], oro, 'Metal', n=7, jit=.03); m.en(h1); m.tubo([B, mz(B, C, .5) + Y*.03, C], [.028, .024, .012], oro, 'Metal', n=7, jit=.03)
            for i in range(9): t = i/8; p = mz(B, C, t) + Y*.0; an = math.radians(mz(-100, 6, t**.9)); d = V(sg*math.cos(an), math.sin(an), -.10 - .02*i); m.en(h1); _pluma(m, p - at*.010*i, d, at, mz(.62, .56, t), .060, az)          # las largas
            for i in range(7): t = i/6; p = mz(A, B, .12 + .88*t); an = math.radians(mz(-96, -92, t)); d = V(sg*math.cos(an)*.6 + sg*.12, math.sin(an), -.10); m.en(h0); _pluma(m, p - at*.006*i, d, at, mz(.40, .60, t), .060, az)
            for q, (P0, P1, N, L) in enumerate(((A, B, 7, .23), (B, C, 6, .21))):
                m.en((h0, h1)[q])
                for i in range(N): t = (i + .5)/N; d = V(sg*(.15 + .55*q*t), -1 + .55*q*t, .05); _pluma(m, mz(P0, P1, t) - at*.030, d, at, L, .050, az, corta=True); _pluma(m, mz(P0, P1, t) - at*.045 + Y*.01, d, at, L*.55, .040, az, corta=True)
    def sol():
        c = h_(0, .150, -.300); m.pieza('Halo', c, 'Cabeza'); aro(m, c, Z, .340, .0125, V(1, 1, 1), 'Aureola', n=32, n2=5); aro(m, c, Z, .285, .0070, V(1, 1, 1), 'Aureola', n=30, n2=4)
        for i in range(20): t = 2*math.pi*i/20; d = V(math.cos(t), math.sin(t), 0); L = .150 if i % 2 == 0 else .085; m.mechon(c + d*.352, d, L, .024, .009, V(1, 1, 1), V(1, 1, 1), arriba=Z, quilla=1, mat='Aureola', perfil=((0, .8), (.25, 1), (.7, .45), (1, 0)), jit=0, jit_p=0)
    def tobillos():
        for l, sg in (('D', 1), ('I', -1)):
            K = TOBILLO*V(sg, 1, 1); m.en('Pie' + l)
            for i, (an, L) in enumerate(((62, .200), (40, .170), (18, .135))): a = math.radians(an); _pluma(m, K + V(sg*.095, -.010 - .02*i, -.040), V(sg*.45, math.sin(a), -math.cos(a)), V(sg, .1, .2), L, .034, az, corta=True)
    viste(m, 'armadura_legendario', alas); viste(m, 'casco_legendario', sol); viste(m, 'zapatos_legendario', tobillos)

def _pluma(m, p, d, n, L, w, az, corta=False):
    """Pluma blanca con la punta de oro."""
    m.mechon(p, uni(d + V(az.uniform(-.03, .03), 0, 0)), L*az.uniform(.96, 1.04), w, .012, C0, C0, arriba=n, dobla=np.asarray(n)*(.10 if corta else .06), quilla=.6, perfil=((0, .45), (.22, .92), (.60, 1), (.80, .86)) + (((.90, .60), (1, .05)) if corta else ()), mat='Pluma', jit=.03, jit_p=.05)
    if not corta:
        d = uni(d); c = lambda u: p + (d*u + np.asarray(n, float)*.06*u*u)*L; S, N = marco(d, n); m.loft([np.array([c(u) + S*w*f, c(u) + N*.012*f, c(u) - S*w*f, c(u) - N*.007*f]) for u, f in ((.78, .87), (.90, .62), (1.0, .05))], G1, 'Pluma', (False, False), jit=.03)


# ------------------------------------------------------------------------------ el mandoble en su mano
def _ejes_arma(): d, n, s = EJES_MANO['I']; W0 = MUNECA*V(-1, 1, 1); return AGARRE(W0, d, n), uni(s), uni(d), uni(np.cross(uni(s), uni(d)))
def arma(m):
    G, a, f, n = _ejes_arma(); MC.mandoble(m, G, a, f, cinta=False); m.piezas['Mandoble'].update(pivote=G, padre='ManoI'); A = G - a*.350; m.pieza('Cinta', A, 'Mandoble'); m.pieza('Cascabel', A + V(.004, -.103, .006), 'Cinta')
    m.en('Mandoble'); m.tubo([G - a*.338, A], [.0075, .0075], R1, 'Pelo', n=5); [m.mechon(A + a*.004, uni(V(sg*.9, .30, .3)), .070, .026, .010, R1, R0, arriba=Z, dobla=V(0, -.35, 0), quilla=.5, perfil=((0, .3), (.35, 1), (.7, .95), (1, .30))) for sg in (1, -1)]
    m.en('Cinta'); m.tubo([A + V(.0, .01, 0), A + V(.012, -.050, .010), A + V(.004, -.105, .006)], [.0075]*3, R1, 'Pelo', n=5); [guedeja(m, A, V(sg*.5, -.6, .3), V(sg*.30, -1, .1), Z, .150 + .03*sg, .020, .007, R2, R1, perfil=((0, .5), (.4, 1), (.8, 1), (1, .5)), ese=.5) for sg in (1, -1)]
    m.en('Cascabel'); c = A + V(.004, -.150, .006); r = .046; bola(m, c, r, oro, 'Metal', n=12, jit=.03); aro(m, c, Y, r*1.02, .0055, G2, n=14, n2=5); m.loft([biselada(c + V(0, -.020 + y, 0) + Z*(r*.93), X, Y, .026*k, .0045*k + .001, .3) for y, k in ((0, 1), (.002, .9))], U2, 'Piel'); m.gema(c + V(0, -.034, r*.70), Z, .010, .005, U2, 'Piel', n=6); aro(m, c + Y*(r + .008), Z, .012, .0040, G1, n=9, n2=4)


# ------------------------------------------------------------------------------ efectos: lo que se le ve arriba de la cabeza y en las gracias
def efectos(m):
    """Piezas escondidas que cada animación prende donde le sirven. Las modela en el origen, mirando hacia adelante."""
    N0 = MC.NOMBRE; e = lambda n: m.pieza(n, (0, 0, 0), N0, .002); W = V(1, 1, 1)
    placa2 = lambda P, g, mat, col=W: m.loft([np.array([V(x, y, -g) for x, y in P]), np.array([V(x*1.0, y*1.0, g) for x, y in P])], col, mat, jit=0, jit_p=0)
    cor = [(.0, -.105), (.060, -.045), (.100, .010), (.098, .055), (.062, .080), (.022, .068), (.0, .038), (-.022, .068), (-.062, .080), (-.098, .055), (-.100, .010), (-.060, -.045)]
    for i in range(3): e(f'Corazon{i}'); m.loft([np.array([V(x*k, y*k, z) for x, y in cor]) for z, k in ((-.030, .55), (-.014, 1), (.014, 1), (.030, .55))], W, 'Amor', jit=0, jit_p=0)
    for i in range(3):
        e(f'Nota{i}'); bola(m, V(0, -.070, 0), (.044, .034, .020), W, 'OroLuz', n=8, eje=uni(V(.35, 1, 0)), jit=0); m.tubo([V(.036, -.062, 0), V(.036, .090, 0)], [.0095, .0095], W, 'OroLuz', n=5, jit=0)
        if i % 2 == 0: m.mechon(V(.036, .092, 0), V(.8, -.7, 0), .085, .022, .010, W, W, arriba=Z, mat='OroLuz', dobla=(0, -.5, 0), quilla=1, perfil=((0, 1), (.5, .8), (1, .1)), jit=0, jit_p=0)
        else: m.tubo([V(.036, .086, 0), V(.120, .070, 0)], [.018, .018], W, 'OroLuz', n=4, jit=0); m.tubo([V(.120, -.078, 0), V(.120, .078, 0)], [.0095, .0095], W, 'OroLuz', n=5, jit=0); bola(m, V(.086, -.084, 0), (.044, .034, .020), W, 'OroLuz', n=8, eje=uni(V(.35, 1, 0)), jit=0)
    e('Vena')                                                                                                          # la vena de la rabia
    for a in range(4): t = math.radians(45 + 90*a); r = lambda dx, dy: V(math.cos(t)*dx - math.sin(t)*dy, math.sin(t)*dx + math.cos(t)*dy, 0); m.tubo([r(.030, .085), r(.036, .036), r(.085, .030)], [.012, .019, .012], W, 'Rabia', n=6, jit=0)
    for i in range(3): e(f'Gota{i}'); m.loft([ovalo(V(0, y, 0), X, Z, r, r, n=8, p=2, fase=.5) for y, r in ((-.052, .012), (-.036, .036), (-.006, .044), (.030, .028), (.070, .004))], W, 'Agua', jit=0, jit_p=0)
    e('Admira'); m.loft([ovalo(V(0, y, 0), X, Z, r, r*.7, n=7, p=2.4, fase=.5) for y, r in ((-.035, .016), (.020, .030), (.120, .046), (.150, .030))], W, 'OroLuz', jit=0, jit_p=0); bola(m, V(0, -.092, 0), (.028, .028, .022), W, 'OroLuz', n=8, jit=0)
    for i in range(3): e(f'Zeta{i}'); [m.tubo([V(*a, 0), V(*b, 0)], [.0125, .0125], W, 'Sueno', n=5, jit=0) for a, b in (((-.050, .055), (.050, .055)), ((.048, .052), (-.048, -.052)), ((-.050, -.055), (.050, -.055)))]
    for i in range(6): e(f'Estrella{i}'); m.loft([np.array([V(math.cos(t)*r*k, math.sin(t)*r*k, z) for t, r in ((math.pi/2 + math.pi*j/5, .070 if j % 2 == 0 else .030) for j in range(10))]) for z, k in ((-.020, .2), (0, 1), (.020, .2))], W, 'OroLuz', jit=0, jit_p=0)
    for i in range(3):                                                                                                 # el destello del colmillo
        e(f'Destello{i}')
        for gi in (I3_, np.array([[0, 0, 1.0], [0, 1, 0], [-1, 0, 0]])): m.loft([np.array([gi @ V(math.cos(t)*r*k, math.sin(t)*r*k, z) for t, r in ((math.pi*j/4, .105 if j % 2 == 0 else .018) for j in range(8))]) for z, k in ((-.010, .2), (0, 1), (.010, .2))], W, 'Brillo', jit=0, jit_p=0)
    e('Nube'); az = random.Random(5); [bola(m, V(x, y, z), (r*1.1, r*.85, r), lambda u, k, c, n: mz(rgb('#59607a'), rgb('#a9b2cc'), .5 + .5*n[1]), 'Pelo', n=9, jit=.03) for x, y, z, r in ((-.150, 0, 0, .090), (-.050, .040, .02, .115), (.070, .035, -.02, .110), (.160, -.005, .01, .080), (.0, -.020, .05, .090))]
    for i in range(6): e(f'Lluvia{i}'); m.loft([ovalo(V(0, y, 0), X, Z, r, r, n=5, p=2, fase=.5) for y, r in ((-.040, .004), (-.020, .010), (.040, .002))], W, 'Agua', jit=0, jit_p=0)
    for i in range(8): e(f'Polvo{i}'); az = random.Random(20 + i); [bola(m, V(az.uniform(-.05, .05), az.uniform(-.02, .05), az.uniform(-.05, .05)), az.uniform(.040, .070), lambda u, k, c, n: mz(rgb('#a08a6c'), rgb('#efe0c2'), .5 + .5*n[1]), 'Pelo', n=7, jit=.03) for _ in range(3)]
    MC.ovillo_suelto(m, (0, 0, 0), .098); q = m.piezas['OvilloG']; q.update(padre=N0, escala=.002); q['caras'] = [f for f in q['caras'] if np.linalg.norm(f[0].mean(0)) < .125]                                                     # el ovillo con el que juega
    for i in range(10): e(f'Hebra{i}'); m.tubo([V(0, 0, -.078), V(0, 0, .078)], [.0082, .0082], R1, 'Pelo', n=5, jit=.03)
I3_ = np.eye(3)
EFECTOS = ('Corazon', 'Destello', 'Nota', 'Vena', 'Gota', 'Admira', 'Zeta', 'Estrella', 'Nube', 'Lluvia', 'Polvo', 'OvilloG', 'Hebra')
def efectos_de(m): return [n for n in m.orden if n.startswith(EFECTOS)]

# ------------------------------------------------------------------------------ la Furia del bosque: melena, punta de la cola y filo en llamas
def perfil_llama(x): return max(0.0, min(1.0, .35 + 3.4*x))*max(0.0, 1 - x)**.75
def llama(sal, pieza, p, d0, d1, n0, L, w, capa, fase, ese):
    """Una lengua de fuego pegada a una pieza. Cada punto sabe a qué altura está (u) y cuánto se aparta del medio (v): con eso el juego la alarga y la acorta sin moverle la malla."""
    d0, d1 = uni(d0), uni(d1); K = 14; x = np.asarray(p, float).copy(); P, D = [x.copy()], [d0]; q = cruz(uni(cruz(d0, d1)) if np.linalg.norm(cruz(d0, d1)) > 1e-3 else marco(d0, n0)[0], uni(d0 + d1))
    for i in range(K): u = (i + .5)/K; d = uni(mz(d0, d1, suave(min(1, u*1.15))) - q*ese*math.sin(math.pi*u)*(u - .45)*2.2); x = x + d*L/K; P.append(x.copy()); D.append(d)
    secs, uv = [], []; N = np.asarray(n0, float)
    for u in (0, .15, .34, .56, .78, 1): i = u*K; a = int(min(K - 1, i)); c = mz(P[a], P[a + 1], i - a); S, N = marco(D[min(K, a + 1)], N); f = perfil_llama(u); secs.append([c + S*w*f, c + N*w*.42*f, c - S*w*f, c - N*w*.42*f]); uv.append([(u, f), (u, 0), (u, -f), (u, 0)])
    for i in range(len(secs) - 1):
        for k in range(4):
            j = (k + 1) % 4; T = [((i, k), (i, j), (i + 1, j))] + ([((i, k), (i + 1, j), (i + 1, k))] if i < len(secs) - 2 else [])
            for t in T: q_ = np.array([secs[a][b] for a, b in t]); n = np.cross(q_[1] - q_[0], q_[2] - q_[0]); o = (secs[i][0] + secs[i][2])/2; t = t if np.dot(n, q_.mean(0) - o) > 0 else t[::-1]; sal.append((pieza, np.array([secs[a][b] for a, b in t]), np.array([uv[a][b] for a, b in t], float), capa, fase))

def furia_viva():
    az = random.Random(44); F = []; pf = lambda: az.uniform(0, 1)
    for n, (g, d) in GOLA.items():                                                                                     # la gola, menos la del mentón, que le taparía la boca
        fr = abs(((g + 180) % 360) - 180); alto = n[:4] == 'Gorj'
        if fr < 60: continue
        for capa, L, w in ((0, .46, .060), (1, .32, .044), (2, .20, .030)):
            for j in range((3, 2, 2)[capa]): dg = polar(g + az.uniform(-19, 19)); r = (.40, .34, .30)[capa]; p = V(dg[0]*r, (1.50 if alto else 1.36) + az.uniform(-.05, .06), .01 + dg[2]*r*.95); llama(F, n, p, dg + Y*.35, Y*1.0 + dg*.35 + V(az.uniform(-.25, .25), 0, -.2), dg, L*az.uniform(.7, 1.25), w*az.uniform(.8, 1.15), capa, pf(), az.uniform(-.9, .9))
    for p_ in 'AB':
        for c in range(5):
            for capa, L, w in ((0, .52, .062), (1, .36, .046), (2, .22, .032)):
                for j in range((3, 2, 2)[capa]): d = polar(108 + 144*(c + az.uniform(.05, .95))/5); r = (.36, .31, .27)[capa]; y = (.20 if p_ == 'A' else .02) + az.uniform(-.07, .07); llama(F, f'Nuca{p_}{c}', h_(d[0]*r, y, -.05 + d[2]*r), d + Y*.55, Y*1.0 + d*.25 + V(az.uniform(-.25, .25), 0, -.25), d, L*az.uniform(.7, 1.25), w*az.uniform(.8, 1.15), capa, pf(), az.uniform(-.9, .9))
    for capa, L, w in ((0, .42, .055), (1, .30, .040), (2, .18, .028)):
        for j in range((4, 3, 2)[capa]): x = az.uniform(-.13, .13); llama(F, 'Copete', h_(x, .27, .02 - .05*j), V(x*2, 1, -.2), V(x, 1, -.35), Z, L*az.uniform(.75, 1.2), w, capa, pf(), az.uniform(-.9, .9))
    f = curva_cola()
    for i in (6, 7, 8):
        for capa, L, w in ((0, .34, .050), (1, .24, .038), (2, .15, .026)):
            for j in range((4, 3, 2)[capa]): u = (i + az.uniform(.1, .9))/N_COLA; t = az.uniform(0, 2*math.pi); d = uni(f(min(1, u + .02)) - f(max(0, u - .02))); S, N = marco(d, Z); e = S*math.cos(t) + N*math.sin(t); llama(F, f'Cola{i}', f(u) + e*.10, e + d*.5, d + e*.35, e, L*az.uniform(.75, 1.2), w, capa, pf(), az.uniform(-.8, .8))
    G, a, fi, n = _ejes_arma()                                                                                         # el filo: las llamas corren hacia la punta
    for capa, N_, L0, L1_, w, dz in ((0, 17, .14, .34, .044, -.020), (1, 14, .10, .24, .034, .002), (2, 11, .06, .15, .024, .020)):
        for sg in (1, -1):
            for i in range(N_): u = min(1.82, max(.34, .36 + 1.44*((i + az.uniform(-.4, .4))/(N_ - 1)))); an = .100 if u < 1.5 else max(.012, .100*(1.86 - u)/.36); llama(F, 'Mandoble', G + a*u + fi*sg*an*.86 + n*dz, fi*sg*.75 + a*.75, a*1.0 + fi*sg*az.uniform(.05, .35), n, az.uniform(L0, L1_), w*az.uniform(.8, 1.15), capa, pf(), sg*az.uniform(0, .9))
        for j in (-1, 0, 1): llama(F, 'Mandoble', G + a*1.72 + fi*j*.02 + n*dz, a + fi*j*.4, a + fi*j*.1, n, L1_*(1.2 - .25*abs(j)), w, capa, pf(), .5*j)
    return F


# ------------------------------------------------------------------------------ armar todo
def materiales_vivos(m):
    MC.materiales(m)
    m.material('Amor', (.12, .02, .03), emis=(1.0, .16, .20), fuerza=1.0, rug=.6); m.material('Rabia', (.12, .02, .01), emis=(1.0, .07, .03), fuerza=1.1, rug=.6); m.material('Agua', (.05, .10, .14), emis=(.24, .62, 1.0), fuerza=1.0, rug=.4); m.material('Sueno', (.03, .06, .14), emis=(.17, .44, 1.0), fuerza=1.0, rug=.6); m.material('OroLuz', (.12, .07, .01), emis=(1.0, .52, .045), fuerza=1.0, rug=.6)
    m.material('Cristal', (.62, .62, .62), rug=.25); m.material('Pluma', (.70, .70, .70), rug=.7); m.material('Aureola', (.12, .10, .04), emis=(1.0, .78, .26), fuerza=1.25, rug=.6)

joyas = lambda n, c: 'casco' if c[3] == 'Metal' else None       # las argollas de la oreja y las cuentas de la trenza vienen con el casco
def armar(m):
    """Todo el gato con todo lo que se puede poner. Lo que va sin ranura (cara, melena, cola, manos) se ve siempre y es solo cuerpo; la mantita y los brazales
    vienen con la armadura; el cinto, la bolsa y el ovillo, con los pantalones; las argollas y las cuentas, con el casco."""
    for d in (MC.EJES, MC.EJES_MANO, MC.EJE_OJO, EJE_COM): d.clear()
    MC.GESTO.clear(); viste(m, lambda n, c: 'pantalones' if n == 'Cadera' else 'armadura', MC.cuerpo, m); viste(m, 'armadura', MC.peto, m); cabeza_viva(m); orejas(m); [f(m, s) for f in (ojo_vivo, ceja) for s in (1, -1)]; viste(m, 'var_cicatriz', cicatriz_viva, m); rayas(m); pelusa(m); bigotes_vivos(m)
    for s in (1, -1): brazo(m, s, False); viste(m, 'armadura', brazal, m, s); viste(m, 'armadura', hombrera, m, s); viste(m, lambda n, c: 'pantalones' if n[:-1] in ('Canilla', 'Rodillera') else 'zapatos' if n[:-1] == 'Pie' else None, pierna, m, s)
    viste(m, 'pantalones', cinto, m); viste(m, 'pantalones', colgados, m); melena_viva(m); PJ.sin_armadura(m, viste); viste(m, joyas, trenza_viva, m); viste(m, 'var_trenzas', trenzas_adelante, m); viste(m, 'var_trenza_atras', trenza_atras, m); cola_viva(m); viste(m, 'armadura', manta_viva, m); viste(m, 'casco', casco, m); viste(m, 'arma', arma, m); epico(m); legendario(m); efectos(m); m.extra = dict(fuego=furia_viva())

LUCES_ = LUCES + ('Amor', 'Rabia', 'Agua', 'Sueno', 'Aureola', 'OroLuz')
def luz(m, dirs=90, dist=.75, minimo=.34, gama=.85, tinte=(1.0, .94, .9)):
    """La sombra de los rincones, según lo que lleve puesto: el cuerpo se sombrea sin la ropa y la ropa con el cuerpo debajo (si no, sin peto quedaría con el pecho negro)."""
    L = prismas_lib(); g = math.pi*(3 - math.sqrt(5)); D = []
    for i in range(dirs): y = 1 - 2*(i + .5)/dirs; r = math.sqrt(1 - y*y); D.append((r*math.cos(g*i), y, r*math.sin(g*i)))
    D = np.ascontiguousarray(np.array(D, np.float32)); fx = set(efectos_de(m)); tn = np.asarray(tinte); base = lambda r: r == '' or (r.startswith('sin_') and r[4:] in RANURAS); ropa = lambda r: r in RANURAS
    for tapan, reciben in ((base, lambda r: base(r) or r.startswith(('sin_', 'var_'))), (lambda r: r == '' or ropa(r), ropa), (lambda r: r == '' or not r.startswith(('sin_', 'var_')), lambda r: r.endswith(('_epico', '_legendario')))):
        T, F = [], []
        for n in m.orden:
            if n in fx or m.piezas[n]['escala'] < .5: continue
            for f in m.piezas[n]['caras']:
                mt, r = f[3].split('|')[0], ranura_de(f[3])
                if mt in LUCES_ or not tapan(r): continue
                for a in range(1, len(f[0]) - 1): T.append((f[0][0], f[0][a], f[0][a + 1]))
                if reciben(r): F.append(f)
        T = np.ascontiguousarray(np.array(T, np.float32)); L.preparar(T.ctypes.data, len(T)); P = np.ascontiguousarray(np.array([f[0].mean(0) for f in F], np.float32)); N = np.ascontiguousarray(np.array([f[1] for f in F], np.float32)); o = np.zeros(len(F), np.float32); L.ao(len(F), P.ctypes.data, N.ctypes.data, len(D), D.ctypes.data, dist, 0.0, o.ctypes.data); L.soltar()
        for f, a in zip(F, o): k = minimo + (1 - minimo)*float(a)**gama; f[2] = f[2]*k*(1 - (1 - tn)*(1 - k))
def prismas_lib():
    import prismas; return prismas._lib()

def construir(con_clips=True, escala=ESCALA, solo=None, luz_=90):
    m = Modelo(MC.NOMBRE, 5); materiales_vivos(m); armar(m)
    if luz_: luz(m, luz_)
    if con_clips: import maine_coon_clips as K; K.animar(m, sys.modules[__name__], escala, solo)
    for q in m.piezas.values():
        q['pivote'] = q['pivote']*escala
        for f in q['caras']: f[0] = f[0]*escala
    m.extra['fuego'] = [(n, p*escala, uv, c, f) for n, p, uv, c, f in m.extra['fuego']]; m.escala = escala; return m

DE_SIEMPRE = ('var_mordida', 'var_cicatriz')                    # los rasgos con que nace
def desviste(m, puesto, rasgos=DE_SIEMPRE):
    """Deja solo lo que se vería con esa ropa y esos rasgos. puesto: {ranura: rareza}; rasgos: las ranuras «var_...» que lleva."""
    from bipedo import punta
    m.puntas = {n: punta(m, {n: m.piezas[n]['pivote']}, n) for n in m.orden if m.piezas[n]['caras']}                   # los resortes no dependen de lo que lleve puesto
    va = {''} | {('sin_' + r) for r in RANURAS if r not in puesto} | {r for r in puesto} | {f'{r}_{q}' for r, q in puesto.items()} | set(rasgos) | ({'sin_armadura_lisa' if 'var_sana' in rasgos and 'var_cicatriz' not in rasgos else 'sin_armadura_cic'} if 'armadura' not in puesto else set())
    for q in m.piezas.values(): q['caras'] = [f for f in q['caras'] if ranura_de(f[3]) in va]
    return m

if __name__ == '__main__':
    import maine_coon_vivo as G
    sal = next((a for a in sys.argv[1:] if not a.startswith('--')), '/tmp/mv/Maine.glb'); op = {a[2:].split('=')[0]: a.split('=')[1] if '=' in a else '1' for a in sys.argv[1:] if a.startswith('--')}
    m = G.construir('quieto' not in op, solo=op['solo'].split(',') if 'solo' in op else None, luz_=int(op.get('luz', 40))); ro = {r: op.get('rareza', 'superior') for r in RANURAS if r not in op.get('sin', '').split(',')}; print(G.desviste(m, ro).escribir(sal, piel=True, sueltas=G.efectos_de(m)))
