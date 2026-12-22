"""León del Alba, rehecho desde cero al nivel de los modelos de Astra (Mantis, Grifo, Dragón, Heraldo).

El amanecer sale en su melena: blanca de luz junto a la cara, oro, naranja, coral y, en lo más hondo, el violeta de la
noche que se va. Cuerpo de león de verdad (pecho hondo, cintura recogida, músculos por secciones), zarpas de cinco dedos
con garras de oro, medio sol de rayos flotando sobre los hombros y vetas de luz en hombros y ancas.

Uso: python3 herramientas/leon_alba.py [salida.glb]   (por defecto arte3d/pruebas/leon_alba/Leon_del_Alba.glb)
"""
import math, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from prismas import *

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
X, Y, Z = V(1, 0, 0), V(0, 1, 0), V(0, 0, 1)

# pelaje: oro pálido, casi blanco en hocico, zarpas y vientre (así resaltan la melena, el oro y la luz)
P0, P1, P2, P3, P4, P5 = (rgb(c) for c in ('#fff5df', '#ffeabb', '#ffdc93', '#f1ba62', '#bb7a33', '#77481f'))
# melena: del sol (junto a la cara) a la noche (en el fondo)
M0, M1, M2, M3, M4, M5, M6, M7 = (rgb(c) for c in ('#ffeaa6', '#ffcf48', '#ffa51d', '#f97618', '#e64626', '#bf2949', '#82245c', '#431a50'))
O0, O1, O2, O3 = (rgb(c) for c in ('#ffd770', '#f6ab2e', '#cf7718', '#844510'))          # oro
NARIZ, NARIZ2, BOCA, LINEA, LENGUA = (rgb(c) for c in ('#5b2733', '#8a4550', '#6d1622', '#331620', '#d4596a'))
DIENTE, DIENTE2 = rgb('#fff6df'), rgb('#e8cf9a')


def materiales(m):
    # medidos en Godot con la luz del juego: el sol multiplica por 2 lo que ilumina, así que el pelaje va a la mitad (si no, la
    # cara se quema en blanco) y lo que brilla lleva casi todo su color en la emisión
    m.material('Pelo', (0.5, 0.5, 0.5), rug=0.8)
    m.material('Oro', (0.5, 0.5, 0.5), met=0.35, rug=0.38)
    m.material('Sol', (0.10, 0.06, 0.01), emis=(1.0, 0.50, 0.056), fuerza=1.25, rug=0.5)
    m.material('Alba', (0.10, 0.09, 0.06), emis=(1.0, 0.81, 0.48), fuerza=1.35, rug=0.5)
    m.material('Ojo', (0.22, 0.12, 0.015), emis=(1.0, 0.42, 0.03), fuerza=0.9, rug=0.3)


# ------------------------------------------------------------------------------ cuerpo
#           z     cy    ancho  arriba abajo ancho_abajo
CUERPO = [(-1.52, 1.62, 0.13, 0.13, 0.14, 0.10), (-1.42, 1.60, 0.30, 0.28, 0.32, 0.24), (-1.20, 1.57, 0.42, 0.40, 0.46, 0.34), (-0.92, 1.54, 0.45, 0.43, 0.48, 0.36),
          (-0.60, 1.52, 0.40, 0.40, 0.42, 0.31), (-0.28, 1.52, 0.42, 0.41, 0.47, 0.34), (0.08, 1.53, 0.50, 0.45, 0.58, 0.40), (0.45, 1.54, 0.56, 0.52, 0.66, 0.42),
          (0.80, 1.56, 0.56, 0.58, 0.68, 0.40), (1.08, 1.60, 0.46, 0.52, 0.60, 0.33), (1.26, 1.64, 0.26, 0.34, 0.38, 0.20)]

def color_cuerpo(u, k, c, n):
    if c[2] > 0.62: return mz(M5, M6, min(1, max(0, (1.9 - c[1])/1.0)))          # debajo de la melena
    if n[1] > 0.6: return mz(P2, P3, 0.25)
    if n[1] < -0.72: return P1
    return mz(P2, P3, 0.30 + 0.45*abs(n[0])) if n[1] > -0.35 else mz(P3, P2, 0.5)

def seccion_cuerpo(z):
    f = [curva([(q[0], q[i]) for q in CUERPO], z) for i in range(1, 6)]
    return ovalo((0, f[0], z), X, Y, f[1], f[2], f[3], n=14, p=2.35, rx2=f[4])

def cuerpo(m):
    m.pieza('Leon_del_Alba', (0, 0, 0))
    m.pieza('Lomo', (0, 1.55, 0.10), 'Leon_del_Alba')
    m.loft([seccion_cuerpo(z) for z in (-0.44, -0.20, 0.08, 0.34, 0.60, 0.86, 1.08, 1.26)], color_cuerpo)
    m.pieza('Grupa', (0, 1.58, -0.36), 'Lomo')
    m.loft([seccion_cuerpo(z) for z in (-1.52, -1.42, -1.22, -0.98, -0.74, -0.50, -0.26)], color_cuerpo)


def espinazo(m):
    """Placas de pelo que se superponen por el espinazo y fleco del vientre."""
    # espinazo: placas de oro que se superponen, cada una con su filo de luz
    for k, (z, pz) in enumerate(((0.24, 'Lomo'), (0.02, 'Lomo'), (-0.20, 'Lomo'), (-0.44, 'Grupa'), (-0.68, 'Grupa'), (-0.92, 'Grupa'), (-1.16, 'Grupa'))):
        m.en(pz); y = seccion_cuerpo(z)[:, 1].max(); w = 0.135 - 0.006*k; pf = ((0, .62), (.30, 1), (.68, .74), (1, 0))
        m.mechon((0, y - 0.015, z + 0.16), (0, 0.13, -1), 0.40, w, 0.070, O2, O0 if k % 2 else O1, arriba=Y, dobla=(0, -0.17, 0), perfil=pf, quilla=0.2, mat='Oro')
        m.mechon((0, y - 0.005, z + 0.10), (0, 0.13, -1), 0.30, w*.16, 0.082, M1, M0, arriba=Y, dobla=(0, -0.14, 0), perfil=((0, 0), (.3, .9), (.68, .74), (1, 0)), quilla=0, mat='Sol', jit=0, jit_p=0)
    # fleco del vientre
    for z, pz in ((0.30, 'Lomo'), (0.10, 'Lomo'), (-0.10, 'Lomo'), (-0.30, 'Lomo'), (-0.52, 'Grupa'), (-0.74, 'Grupa')):
        m.en(pz); q = seccion_cuerpo(z); y = q[:, 1].min()
        for sg in (1, -1):
            m.mechon((sg*0.10, y + 0.05, z), (sg*0.16, -1, -0.55), 0.30 - 0.05*(z < -0.4), 0.085, 0.045, P1, P0, arriba=(sg*0.8, 0, 0.6), dobla=(0, 0.1, -0.28))


# ------------------------------------------------------------------------------ patas
def zarpa(m, sg, c, ancho, largo, alto, nombre_garra, trasera=False):
    """Zarpa de león: empeine ancho, cuatro dedos con nudillo y garra de oro, y espolón."""
    x, y, z = c; zm = z - .13 if not trasera else z - .14
    m.loft([ovalo((x, y + alto*1.75, zm - .015), X, Z, ancho*0.50, ancho*0.53, n=10, p=3), ovalo((x, y + alto*1.30, zm - .005), X, Z, ancho*0.58, ancho*0.62, n=10, p=3), ovalo((x, y + alto*0.70, zm + .02), X, Z, ancho*0.80, ancho*0.80, n=10, p=3)], [P2, P1])
    m.loft([ovalo((x, y + alto*0.55, z - largo*0.62), X, Y, ancho*0.62, alto*0.62, alto*0.60, n=10, p=3), ovalo((x, y + alto*0.50, z - largo*0.36), X, Y, ancho*0.82, alto*0.86, alto*0.64, n=10, p=3),
            ovalo((x, y + alto*0.40, z + largo*0.02), X, Y, ancho*0.96, alto*0.84, alto*0.56, n=10, p=3), ovalo((x, y + alto*0.28, z + largo*0.26), X, Y, ancho*0.90, alto*0.58, alto*0.42, n=10, p=3)],
           lambda u, k, cc, n: mz(P1, P2, 0.4 - 0.4*u) if n[1] > -0.5 else P4)
    m.pieza(nombre_garra, (x, y + alto*0.55, z + largo*0.10), m.act)
    for i, (dx, dz) in enumerate(((-0.72, -0.10), (-0.26, 0.05), (0.26, 0.05), (0.72, -0.10))):
        cx = x + dx*ancho; cz = z + largo*(0.30 + dz); w = ancho*0.265; ab = dx*0.24
        dr = uni(V(ab, 0, 1)); la = uni(np.cross(Y, dr)); up = Y
        q = lambda t, yy, ww, h1, h2: ovalo(V(cx, y, cz) + dr*t*largo + up*(yy*alto), la, up, w*ww, alto*h1, alto*h2, n=8, p=2.8, fase=0.5)
        m.loft([q(-0.26, 0.50, 0.80, 0.34, 0.40), q(-0.05, 0.60, 1.0, 0.42, 0.52), q(0.16, 0.52, 1.02, 0.40, 0.46), q(0.31, 0.38, 0.86, 0.30, 0.34), q(0.38, 0.30, 0.50, 0.16, 0.20)],
               lambda u, k, cc, n: mz(P1, P0, u) if n[1] > -0.4 else P4)
        b = V(cx, y, cz) + dr*0.33*largo + up*alto*0.40
        m.tubo([b - dr*0.03, b + dr*0.060 + up*0.010, b + dr*0.115 - up*0.026, b + dr*0.140 - up*0.078], [w*0.48, w*0.44, w*0.28, 0], [O1, O0, O0], 'Oro', n=5, jit=0.02)
    if not trasera:
        b = V(x - sg*ancho*0.92, y + alto*1.05, z - largo*0.18)
        m.tubo([b, b + V(-sg*0.05, -0.02, 0.07), b + V(-sg*0.05, -0.09, 0.13)], [0.034, 0.030, 0], [O1, O0], 'Oro', n=5, jit=0.02)

def pata_delantera(m, sg):
    l = 'D' if sg > 0 else 'I'; H, C, W = V(sg*0.44, 1.62, 0.74), V(sg*0.53, 0.99, 0.55), V(sg*0.53, 0.30, 0.70)
    pel = lambda a, b: (lambda u, k, c, n: mz(mz(a, b, u), P1, 0.35*max(0, -n[0]*sg)) if n[1] > -0.8 else P4)
    m.pieza('MusloFrente' + l, H, 'Lomo')
    # paletilla y brazo
    m.hueso(H + V(-sg*0.05, 0.28, -0.04), C, [(0, .10, .12, .16), (.12, .17, .24, .27), (.34, .225, .31, .34), (.60, .215, .265, .29), (.84, .165, .195, .22), (1, .135, .165, .18)], pel(P2, P3))
    m.pieza('TibiaFrente' + l, C, 'MusloFrente' + l)
    m.hueso(C + V(0, 0.07, -0.03), W, [(0, .125, .150, .175), (.14, .175, .185, .205), (.36, .180, .180, .185), (.66, .140, .140, .140), (.90, .122, .128, .125), (1, .128, .135, .13)], pel(P3, P2))
    # flecos del codo y de atrás del antebrazo
    for i, (t, L) in enumerate(((0.02, .26), (.20, .24), (.38, .20), (.56, .16))):
        p = mz(C, W, t); m.mechon(p + V(sg*0.03, 0.03, -0.12), (sg*0.10, -0.42, -1), L, 0.075, 0.05, P3, P1, arriba=(sg, 0.4, 0), dobla=(0, -0.35, 0))
    for i, t in enumerate((.16, .36, .56)):       # escamas de pelo por delante
        p = mz(C, W, t); m.mechon(p + V(sg*0.06, 0.08, 0.13), (0, -1, 0.10), 0.25, 0.085, 0.045, P2, P1, arriba=(sg*0.35, 0, 1), dobla=(0, 0, -0.22), quilla=0.2)
    m.pieza('PieFrente' + l, W, 'TibiaFrente' + l)
    zarpa(m, sg, (W[0] + sg*0.01, 0.02, W[2] + 0.13), 0.225, 0.40, 0.20, 'Garra' + l)

def pata_trasera(m, sg):
    l = 'D' if sg > 0 else 'I'; H, R, K, W = V(sg*0.33, 1.52, -1.02), V(sg*0.48, 1.00, -0.66), V(sg*0.46, 0.56, -1.22), V(sg*0.46, 0.22, -1.10)
    pel = lambda a, b: (lambda u, k, c, n: mz(mz(a, b, u), P1, 0.35*max(0, -n[0]*sg)) if n[1] > -0.8 else P4)
    m.pieza('MusloTrasera' + l, H, 'Grupa')
    m.hueso(H + V(-sg*0.02, 0.22, -0.02), R, [(0, .11, .20, .18), (.14, .19, .33, .30), (.38, .235, .39, .37), (.64, .215, .30, .32), (.86, .165, .19, .22), (1, .13, .15, .17)], pel(P2, P3), lado=(1, 0, 0))
    m.pieza('TibiaTrasera' + l, R, 'MusloTrasera' + l)
    m.hueso(R + V(0, 0.06, 0.03), K, [(0, .115, .14, .15), (.18, .150, .165, .175), (.45, .125, .135, .150), (.78, .090, .100, .105), (1, .085, .100, .105)], pel(P3, P3), lado=(1, 0, 0))
    m.pieza('CanaTrasera' + l, K, 'TibiaTrasera' + l)
    m.hueso(K + V(0, 0.05, -0.02), W, [(0, .080, .090, .100), (.2, .098, .110, .115), (.6, .095, .100, .100), (1, .108, .115, .110)], pel(P3, P2), lado=(1, 0, 0))
    for t, L in ((0.0, .20), (.28, .17)):
        p = mz(K, W, t); m.mechon(p + V(0, 0.05, -0.07), (0, -0.55, -1), L, 0.06, 0.04, P3, P1, arriba=(sg, 0.3, 0), dobla=(0, -0.3, 0))
    m.pieza('PieTrasera' + l, W, 'CanaTrasera' + l)
    zarpa(m, sg, (W[0] + sg*0.005, 0.02, W[2] + 0.14), 0.200, 0.36, 0.175, 'GarraTrasera' + l, True)

def flecos_patas(m):
    """Mechones detrás de la paletilla y del muslo: cosen las patas al cuerpo."""
    for sg in (1, -1):
        l = 'D' if sg > 0 else 'I'
        m.en('MusloFrente' + l)
        for i, (y, z, L) in enumerate(((1.86, 0.46, .34), (1.70, 0.42, .38), (1.54, 0.40, .40), (1.38, 0.39, .38), (1.22, 0.40, .32), (1.80, 0.62, .34), (1.62, 0.58, .38), (1.44, 0.57, .38), (1.27, 0.55, .32))):
            m.mechon((sg*(0.585 if i < 5 else 0.665), y, z), (sg*0.10, -0.42, -1), L, 0.105, 0.05, mz(P3, P2, .4), P1 if i > 4 else P2, arriba=(sg, 0.25, 0), dobla=(-sg*0.12, -0.10, 0), quilla=0.3)
        m.en('MusloTrasera' + l)
        for i, (y, z, L) in enumerate(((1.62, -1.24, .30), (1.44, -1.28, .34), (1.26, -1.24, .34), (1.10, -1.12, .30), (1.56, -1.04, .34), (1.38, -1.04, .36), (1.20, -0.98, .32))):
            m.mechon((sg*(0.44 if i < 4 else 0.565), y, z), (sg*0.12, -0.50, -1), L, 0.10, 0.05, mz(P3, P2, .4), P1 if i > 3 else P2, arriba=(sg, 0.25, 0), dobla=(-sg*0.12, -0.10, 0), quilla=0.3)


# ------------------------------------------------------------------------------ cola
COLA = [V(0, 1.66, -1.46), V(0, 1.58, -1.70), V(0.02, 1.38, -1.88), V(0.05, 1.12, -2.00), V(0.10, 0.88, -2.14), V(0.16, 0.74, -2.34), V(0.22, 0.74, -2.58), V(0.27, 0.88, -2.79), V(0.30, 1.10, -2.92)]

def cola(m):
    pa = 'Grupa'
    for i in range(8):
        a, b = COLA[i], COLA[i + 1]; r = 0.115 - 0.0075*i; d = uni(b - a)
        m.pieza(f'Cola{i}', a, pa); pa = f'Cola{i}'
        S, N = marco(d, (0, 1, 0.3)); q = lambda p, f: ovalo(p, S, N, r*f, r*f, n=8, p=2.4, fase=0.5)
        m.loft([q(a - d*0.05, 0.86), q(a + d*0.03, 1.06), q(mz(a, b, 0.6), 0.98), q(b + d*0.02, 0.90)], lambda u, k, c, n: mz(P2, P3, 0.5 + 0.3*(i % 2)) if n[1] > -0.4 else P1)
    m.pieza('Mecha', COLA[8], pa); c = COLA[8]; d = uni(COLA[8] - COLA[7])
    # la punta es una llama de amanecer
    S, N = marco(d, (0, 0, -1))
    for anillo, (n, L, ab, cc, w) in enumerate(((8, .50, 1.05, (M5, M4), .110), (8, .66, .72, (M4, M3), .118), (7, .80, .46, (M3, M1), .112), (5, .92, .22, (M2, M0), .095), (3, 1.0, .06, (M1, M0), .070))):
        for i in range(n):
            a = 2*math.pi*(i + 0.5*(anillo % 2))/n; o = S*math.cos(a) + N*math.sin(a)
            m.mechon(c + o*0.05 - d*0.06 + d*0.05*anillo, d*1.0 + o*ab, L*(0.90 + 0.18*((i*7) % 5)/4), w, 0.055, cc[0], cc[1], arriba=o, dobla=-o*ab*0.40 + V(0, 0.14, 0.05), punta=('Alba', M0) if anillo == 4 else None)
    for i in (2, 4, 6):                      # anillos de luz en la cola
        a, b = COLA[i], COLA[i + 1]; m.en(f'Cola{i}'); r = 0.115 - 0.0075*i; d = uni(b - a); S, N = marco(d, (0, 1, 0.3)); q = lambda p, f: ovalo(p, S, N, r*f, r*f, n=8, p=2.4, fase=0.5)
        m.loft([q(mz(a, b, .36), .98), q(mz(a, b, .40), 1.14), q(mz(a, b, .52), 1.14), q(mz(a, b, .56), .98)], M1, 'Sol', jit=0, jit_p=0)


# ------------------------------------------------------------------------------ cabeza
HC = V(0, 2.22, 1.66)            # centro del cráneo
def h_(x, y, z): return HC + V(x, y, z)

def cabeza(m):
    m.parpados = {}
    m.pieza('Cuello', (0, 1.80, 0.92), 'Lomo')
    # volumen de adentro de la melena (los huecos se ven violetas, como fondo)
    m.loft([ovalo((0, 1.66, 0.62), X, uni(V(0, .8, -.6)), .50, .46, .42, n=10), ovalo((0, 1.86, 0.92), X, uni(V(0, .8, -.6)), .52, .46, .46, n=10), ovalo((0, 2.06, 1.20), X, uni(V(0, .9, -.4)), .44, .40, .42, n=10),
            ovalo((0, 2.18, 1.42), X, Y, .34, .32, .34, n=10)], [M7, M6, M5])
    m.pieza('Cabeza', (0, 2.18, 1.38), 'Cuello')
    pel = lambda u, k, c, n: mz(P2, P1, .55*max(0, n[1])) if n[1] > -.3 else P1
    q = lambda z, y, r, a, b, r2=None: ovalo(h_(0, y, z), X, Y, r, a, b, n=12, p=2.7, rx2=r2)
    m.loft([q(-.34, .06, .24, .22, .24), q(-.16, .06, .345, .30, .30), q(.04, .055, .365, .295, .31, .30), q(.19, .04, .345, .245, .29, .27), q(.30, .01, .265, .175, .24, .21)], pel)
    # frente: placa con arista que baja hasta el puente de la nariz
    for sg in (1, -1):
        m.loft([np.array([h_(sg*a, b, c) for a, b, c in sec]) for sec in (
            ((0, .375, -.10), (.20, .345, -.08), (.17, .29, -.06), (0, .31, -.08)), ((0, .350, .10), (.205, .315, .11), (.18, .25, .11), (0, .28, .10)),
            ((0, .268, .27), (.185, .232, .270), (.17, .16, .25), (0, .19, .25)), ((0, .205, .375), (.125, .178, .365), (.115, .11, .35), (0, .13, .34)))], [P2, P1, P1])
    m.loft([biselada(h_(0, y, z), X, uni(V(0, .90, .44)), w, t, .45) for y, z, w, t in ((.292, .215, .150, .008), (.240, .320, .140, .018), (.186, .405, .112, .020), (.140, .470, .076, .008))], [P2, P1, P1])
    # puente de la nariz: ancho y largo, con el lomo plano y los costados en bisel
    b = lambda z, y, w, hh: biselada(h_(0, y, z), X, uni(V(0, .96, .28)), w, hh, .5, hw2=w*1.22)
    m.loft([b(.22, .10, .135, .10), b(.38, .075, .128, .095), b(.58, .005, .122, .095), b(.735, -.055, .128, .085)], lambda u, k, c, n: mz(P1, P0, .25 + .5*u) if n[1] > .5 else mz(P2, P1, u))
    # nariz
    nz = lambda z, w1, w2, y1, y2: np.array([h_(w1, y1, z), h_(w1*.62, y1 + .022, z - .005), h_(-w1*.62, y1 + .022, z - .005), h_(-w1, y1, z), h_(-w1*.92, y1 - .045, z), h_(-w2, y2, z - .006), h_(w2, y2, z - .006), h_(w1*.92, y1 - .045, z)])
    m.loft([nz(.70, .126, .050, .010, -.115), nz(.785, .124, .046, -.004, -.112), nz(.808, .098, .032, -.022, -.100)], lambda u, k, c, n: NARIZ2 if n[1] > .4 else NARIZ, jit=.02)
    for sg in (1, -1):
        l = 'D' if sg > 0 else 'I'
        m.tubo([h_(sg*.062, -.050, .800), h_(sg*.094, -.046, .800), h_(sg*.116, -.026, .776)], [.017, .019, .008], LINEA, n=5)          # aletas
        # belfos (almohadillas del bigote)
        w = lambda z, x, y, r, a, b_: ovalo(h_(sg*x, y, z), X, Y, r, a, b_, n=9, p=2.3, fase=.3)
        m.loft([w(.34, .125, -.13, .105, .10, .11), w(.46, .142, -.160, .145, .130, .138), w(.62, .130, -.176, .146, .124, .146), w(.715, .110, -.180, .124, .106, .132), w(.775, .090, -.184, .090, .074, .098), w(.805, .072, -.186, .046, .036, .052)], lambda u, k, c, n: P0 if n[1] > -.5 else mz(P1, P3, .4))
        # pómulo: del rabillo del ojo al belfo
        S = uni(V(sg*.93, 0, .36)); D_ = uni(V(-sg*.24, -.22, 1)); U = uni(np.cross(D_, S)*sg); U = U if U[1] > 0 else -U
        m.loft([biselada(h_(sg*.325, -.015, .06), S, U, .05, .105, .4), biselada(h_(sg*.318, -.030, .20), S, U, .062, .115, .4), biselada(h_(sg*.262, -.075, .40), S, U, .055, .085, .4), biselada(h_(sg*.210, -.110, .53), S, U, .030, .050, .4)], [P2, P1, P1, P0])
        # quijada
        m.loft([ovalo(h_(sg*.255, -.19, -.16), X, Y, .09, .15, .13, n=8), ovalo(h_(sg*.270, -.20, .02), X, Y, .115, .19, .16, n=8), ovalo(h_(sg*.235, -.215, .22), X, Y, .09, .13, .12, n=8), ovalo(h_(sg*.195, -.215, .34), X, Y, .05, .07, .07, n=8)], [P3, P2, P1])
        # cuenca del ojo, ojo y párpado
        F = uni(V(sg*.50, .06, .86)); La = uni(V(sg*.86, .30, -.50)); La = uni(La - F*np.dot(La, F)); Ua = np.cross(F, La)*sg; c = h_(sg*.212, .078, .318)
        al = lambda a, b_, z, dx=0.: np.array([c + La*(x*a + dx) + Ua*(y*b_) + F*z for x, y in ((-1.0, -.42), (-.45, .62), (.25, .98), (1.0, .55), (.52, -.42), (-.25, -.86))])
        m.loft([al(.122, .078, -.10), al(.122, .078, .030), al(.108, .066, .038)], LINEA, jit=.01)
        m.pieza('Ojo' + l, c, 'Cabeza')
        m.loft([al(.090, .052, .030), al(.090, .052, .050), al(.066, .036, .056)], P0, 'Ojo', jit=0, jit_p=0)
        pu = lambda r, z: np.array([c - La*.006 + (La*math.cos(q) + Ua*math.sin(q))*r + F*z for q in (2*math.pi*k/8 for k in range(8))])
        m.loft([pu(.027, .048), pu(.027, .062), pu(.018, .065)], LINEA*.35, jit=0)
        m.gema(c + La*.010 + Ua*.018 + F*.067, F, .010, .006, P0, 'Alba', n=4)
        # párpado: tapa el ojo desde arriba; escondido mientras está abierto. Su nodo va girado como el ojo para cerrar parejo
        pv = c + Ua*.080; Rp = np.column_stack([La*sg, Ua, F]); m.pieza('Parpado' + l, pv, 'Cabeza', escala=.002); m.parpados[l] = Rp; lo = lambda Q: np.array([pv + Rp.T @ (q_ - pv) for q_ in Q])
        m.loft([lo(al(.117, .076, .030)), lo(al(.117, .076, .072)), lo(al(.086, .050, .084))], [P3, P2, P1], jit=.01)
        m.en('Cabeza')
        # ceja: gruesa y caída hacia el centro (la mirada)
        a, e = h_(sg*.070, .146, .385), h_(sg*.316, .222, .165); d = uni(e - a); S, N = marco(d, V(sg*.35, .75, .56)); lb = float(np.linalg.norm(e - a))
        m.loft([biselada(a + d*(u*lb), S, N, w_, t_, .45) for u, w_, t_ in ((-.10, .010, .006), (.06, .040, .016), (.26, .062, .021), (.56, .062, .031), (.84, .042, .025), (1.04, .012, .008))], [P1, P1, P2, P3])
        # blanco bajo el ojo y línea oscura del lagrimal
        m.mechon(h_(sg*.128, .010, .405), (sg*.62, .02, -.42), .205, .036, .022, P0, P0, arriba=(sg*.5, .3, 1), quilla=.2)
        m.mechon(h_(sg*.128, .052, .398), (sg*.02, -.42, .80), .185, .013, .012, LINEA, LINEA, arriba=(sg, .5, 0), quilla=.2, jit_p=0)
        # colmillos y muelas de arriba
        m.tubo([h_(sg*.140, -.235, .655), h_(sg*.158, -.340, .684), h_(sg*.150, -.455, .662)], [.043, .036, 0], [DIENTE2, DIENTE], n=6, jit=.01)
        for i in range(2): m.gema(h_(sg*(.022 + .036*i), -.262, .718 - .006*i), Y, .017, .030, DIENTE, 'Pelo', n=4)
        for i in range(3): m.gema(h_(sg*(.150 + .010*i), -.262, .56 - .085*i), Y, .024, .040, DIENTE, 'Pelo', n=4)
        # oreja redonda
        m.pieza('Oreja' + l, h_(sg*.27, .285, -.08), 'Cabeza')
        c0 = h_(sg*.335, .385, -.09); F = uni(V(sg*.42, .06, .90)); U = uni(V(sg*.52, .85, -.10)); U = uni(U - F*np.dot(U, F)); S = np.cross(U, F)
        ar = [(-.80, -.95), (-1.02, -.30), (-.88, .42), (-.42, .92), (.18, 1.0), (.72, .66), (.98, .02), (.86, -.95)]
        f = lambda e_, z: np.array([c0 + S*(x*.135*e_) + U*(y*.135*e_) + F*z for x, y in ar])
        m.loft([f(.72, -.075), f(1.0, -.030), f(1.0, .018), f(.80, .032)], [P4, P3, P2], tapas=(True, False)); m.loft([f(.80, .032), f(.66, .000)], [P4, mz(BOCA, P4, .35)], tapas=(False, True), jit=.02, hueco=True)
        for k in range(3): m.mechon(c0 - U*.10 + S*(.04*(k - 1)) + F*.015, U + S*.30*(k - 1) + F*.40, .125, .026, .018, P2, P1, arriba=F)
        m.en('Cabeza')
    # surco entre los belfos y paladar
    m.caja(h_(0, -.165, .745), X, Y, Z, (.007, .062, .018), LINEA)
    m.loft([biselada(h_(0, -.245, z), X, Y, w_, .022, .3) for z, w_ in ((.10, .17), (.40, .165), (.66, .085))], BOCA)
    for sg in (1, -1):                       # puntos del bigote y marcas del sol en el pómulo
        for q in m.pegar(['Cabeza'], [h_(sg*.6, y, z + .12) for y, z in ((-.120, .60), (-.160, .64), (-.205, .66), (-.150, .54), (-.200, .57))], [(-sg, 0, -.25)]*5):
            if q: m.gema(q[0], q[1], .0125, .007, LINEA, 'Pelo', n=4, jit=0)
        for pts, w in ((((-.035, .39), (-.060, .26), (-.060, .10)), .0105), (((-.085, .42), (-.115, .30), (-.120, .16)), .0085)):
            P = [curva([(k/2, h_(sg*.6, *q)) for k, q in enumerate(pts)], u) for u in np.linspace(0, 1, 9)]
            m.trazo(m.pegar(['Cabeza'], P, [(-sg, 0, 0)]*9), w, .009, M1, 'Sol', lambda u: max(.03, math.sin(math.pi*u**.7)))
    mandibula(m)

def mandibula(m):
    m.pieza('Mandibula', h_(0, -.19, .06), 'Cabeza')
    q = lambda z, y, w, hh: biselada(h_(0, y, z), X, Y, w, hh, .45, hw2=w*.72)
    m.loft([q(.00, -.315, .205, .075), q(.26, -.358, .192, .086), q(.48, -.388, .160, .098), q(.640, -.396, .134, .112), q(.725, -.392, .098, .088), q(.760, -.382, .056, .048)], lambda u, k, c, n: BOCA if n[1] > .8 else mz(P2, P0, .3 + .7*u))
    m.loft([ovalo(h_(0, y, z), X, Y, w, .026, .02, n=8) for z, y, w in ((.12, -.268, .080), (.36, -.280, .086), (.55, -.283, .070), (.62, -.288, .035))], LENGUA)
    for sg in (1, -1):
        m.tubo([h_(sg*.082, -.290, .690), h_(sg*.088, -.225, .706), h_(sg*.084, -.170, .694)], [.024, .019, 0], [DIENTE2, DIENTE], n=6, jit=.01)
        m.gema(h_(sg*.026, -.282, .706), Y, .016, .026, DIENTE, 'Pelo', n=4)
        for i in range(3): m.gema(h_(sg*(.128 + .010*i), -.275, .54 - .085*i), Y, .022, .034, DIENTE, 'Pelo', n=4)
    # barba: corta y tupida, sigue la quijada
    for fila, (z, y, xs, L) in enumerate(((.24, -.385, (.05, .13), .30), (.38, -.420, (0, .085, .155), .32), (.51, -.440, (.045, .125), .30), (.63, -.450, (0, .080), .27), (.72, -.430, (.036,), .20))):
        for x in xs:
            for sg in ((1, -1) if x else (1,)):
                m.mechon(h_(sg*x, y + .05, z), (sg*x*1.6, -1, -.38), L*(1 - x*.9), .054, .038, mz(M2, P2, .3 + .1*fila), mz(M0, P1, .2*fila), arriba=(sg*x*5, .1, 1), dobla=(0, 0, -.30), quilla=.4)


# ------------------------------------------------------------------------------ melena
#          centro            eje               radio (lado, arriba, abajo)  largo (arriba, lado, abajo) ancho  atrás   n   desde..hasta colores    cuelga de
ANILLOS = [((0, 2.245, 1.665), (0, .03, 1), (.375, .375, .345), (.30, .34, .30), .084, 34, 22, (0, 180), (M1, M0), 'Cabeza'),
           ((0, 2.235, 1.520), (0, .08, 1), (.440, .420, .420), (.54, .52, .52), .106, 28, 24, (0, 180), (M2, M1), 'Cabeza'),
           ((0, 2.200, 1.350), (0, .16, 1), (.480, .450, .470), (.74, .68, .74), .130, 26, 24, (0, 180), (mz(M2, M3, .45), mz(M1, M2, .55)), 'Cuello'),
           ((0, 2.120, 1.160), (0, .28, 1), (.510, .480, .520), (.88, .80, .86), .146, 28, 24, (0, 180), (M3, M2), 'Cuello'),
           ((0, 2.010, 0.950), (0, .42, 1), (.540, .490, .510), (.92, .88, .84), .156, 36, 24, (0, 170), (M4, M3), 'Lomo'),
           ((0, 1.900, 0.700), (0, .58, 1), (.555, .450, .420), (.84, .86, .70), .158, 48, 20, (0, 128), (mz(M5, M6, .45), M5), 'Lomo'),
           ((0, 1.850, 0.440), (0, .72, 1), (.525, .380, .400), (.70, .72, .60), .150, 62, 14, (0, 100), (M7, M6), 'Lomo')]

def melena(m):
    az = m.az
    for r, (c, eje, (rl, ru, rd), (Lu, Ll, Ld), w, atras, n, (f0, f1), (c0, c1), padre) in enumerate(ANILLOS):
        c, e = V(*c), uni(eje); U = uni(Y - e*np.dot(Y, e)); hechos = {}
        def sector(f): return 'S' if f < 42 else ('B' if f > 136 else 'L')
        k = n//2; al = math.radians(atras)
        for i in range(k + 1):
            f = f0 + (f1 - f0)*i/k
            if r % 2 == 1 and i < k: f += (f1 - f0)/k*0.5
            elif r % 2 == 1: continue
            jl, jw, ja, jb = 1 + az.uniform(-.10, .12), 1 + az.uniform(-.08, .10), az.uniform(-.07, .07), az.uniform(-.05, .05)
            for sg in ((1, -1) if 0.5 < f < 179.5 else (1,)):
                a = math.radians(f); o = U*math.cos(a) + X*sg*math.sin(a); t = f/180
                R = 1/math.sqrt((math.sin(a)/rl)**2 + (math.cos(a)/(ru if f < 90 else rd))**2)
                L = (Lu + (Ll - Lu)*math.sin(a) if f < 90 else Ld + (Ll - Ld)*math.sin(a))*jl
                d = uni(o*math.cos(al + ja) - e*math.sin(al + ja) + X*sg*jb); N = o*math.sin(al) + e*math.cos(al)
                cae = -Y*(.10 + .34*math.sin(a)) - e*.10*math.cos(a)*(f < 90)        # el peso del pelo
                if f > 136: cae = -Y*.10 - e*.12
                sc = sector(f); nm = f'Melena{r}' + (sc if sc != 'L' else ('D' if sg > 0 else 'I'))
                if nm not in m.piezas: m.pieza(nm, c, padre)
                m.en(nm); tono = mz(c0, c1, .5)
                ad = e*(.15*max(0, math.sin(math.radians(min(180, max(0, (f - 35)*1.25)))))) if r == 0 else 0
                p0 = c + o*R*.80 - e*.02 + ad; LL = L + R*.20
                m.mechon(p0, d, LL, w*jw, w*.52*jw, mz(c0, tono, .15), c1, arriba=N, dobla=cae, quilla=.35, jit_p=.10)
                if r in (1, 3, 5) and i % 3 == 1:            # pelo encendido por el sol: un hilo de luz por la quilla
                    m.mechon(p0 + d*.02, d, LL*.97, w*.15, w*.60*jw, M1, M0, arriba=N, dobla=cae, mat='Sol', quilla=0, perfil=((0, .3), (.2, 1.0), (.30, 1.02), (.66, .80), (.92, .30), (1, 0)), jit=0, jit_p=0)
    # pechera: el pelo que cae sobre el pecho, en filas
    m.pieza('Pechera', (0, 1.70, 1.05), 'Lomo')
    for fila, (y, z, L, w, cc, xs) in enumerate(((1.10, 0.96, .44, .125, (M5, M4), (0, .20, .38)), (1.28, 1.12, .52, .128, (M4, M3), (.10, .30, .47)), (1.48, 1.24, .54, .128, (M3, M2), (0, .20, .39, .54)),
                                                   (1.66, 1.33, .52, .122, (M2, M1), (.10, .29, .46)))):
        for x in xs:
            jl = 1 + az.uniform(-.08, .10)
            for sg in ((1, -1) if x else (1,)):
                m.mechon((sg*x, y + .22, z - x*x*.75), (sg*x*.55, -1, .30 - x*.5), L*jl*(1 - .25*x), w, w*.5, cc[0], cc[1], arriba=(sg*x*1.3, .25, 1), dobla=(0, 0, -.34), quilla=.35)


def acortar_hocico(m, nombres, z0, k):
    """Acerca a la cara todo lo que está delante de z0 (hocico de león, no de perro)."""
    f_ = lambda z: np.where(z > z0, z0 + (z - z0)*k, z)
    for n in nombres:
        for f in m.piezas[n]['caras']: f[0] = np.column_stack([f[0][:, 0], f[0][:, 1], f_(f[0][:, 2])])


def escalar(m, nombres, centro, k):
    """Agranda piezas ya hechas alrededor de un punto (la cabeza, estilizada)."""
    c = np.asarray(centro, float)
    for n in nombres:
        q = m.piezas[n]; q['pivote'] = c + (q['pivote'] - c)*k
        for f in q['caras']: f[0] = c + (f[0] - c)*k


def estirar_patas(m, y0=.30, y1=1.05, extra=.17):
    """Patas más largas sin tocar las zarpas: lo que está entre y0 e y1 se estira y lo de arriba sube."""
    f_ = lambda y: np.where(y <= y0, y, np.where(y < y1, y0 + (y - y0)*(1 + extra/(y1 - y0)), y + extra))
    for q in m.piezas.values():
        q['pivote'] = np.array([q['pivote'][0], float(f_(q['pivote'][1])), q['pivote'][2]])
        for f in q['caras']:
            f[0] = np.column_stack([f[0][:, 0], f_(f[0][:, 1]), f[0][:, 2]]); n = m._normal(f[0]); n = uni(n); f[1] = n if np.dot(n, f[1]) >= 0 else -n


# ------------------------------------------------------------------------------ oro y luz
def diadema(m):
    """Corona natural de rayos de oro con la gema del alba en la frente."""
    m.en('Cabeza'); g = h_(0, .335, .185); e = uni(V(0, .90, -.44)); F = uni(V(0, .44, .90))
    m.gema(g + F*.030, e, .050, .105, M0, 'Alba', n=4, aplana=.62)
    pts = [g + e*.150 + F*.008, g + X*.088 + F*.004, g - e*.145 + F*.012, g - X*.088 + F*.004]
    for i in range(4): m.tubo([pts[i], mz(pts[i], pts[(i + 1) % 4], .5) + F*.010, pts[(i + 1) % 4]], [.017, .021, .017], O0 if i % 3 == 0 else O1, 'Oro', n=5)
    for sg in (1, -1):
        for (x, y, z), d, L, w in (((.070, .345, .195), (.95, .22, -.30), .21, .034), ((.075, .300, .235), (.95, .02, -.22), .20, .030), ((.050, .390, .150), (.62, .80, -.30), .25, .036)):
            m.mechon(h_(sg*x, y, z), (sg*d[0], d[1], d[2]), L, w, .026, O1, O0, arriba=(sg*.2, .7, .7), dobla=(0, .16, -.30), mat='Oro', perfil=((0, .5), (.25, 1), (.65, .72), (1, 0)))
    for x, L, w in ((0, .50, .046), (.088, .40, .042), (-.088, .40, .042), (.170, .31, .038), (-.170, .31, .038)):
        b = h_(x, .365 - abs(x)*.22, .060 - abs(x)*.3); d = V(x*1.8, 1, .16)
        m.mechon(b, d, L, w, .034, O2, O0, arriba=(x, -.1, 1), dobla=(x*.3, 0, -.42), mat='Oro', quilla=.8, perfil=((0, .7), (.3, 1), (.68, .62), (1, 0)))

def brazaletes(m):
    for sg in (1, -1):
        l = 'D' if sg > 0 else 'I'
        for pz, a, b, r, t0 in (('TibiaFrente' + l, V(sg*0.53, 0.99, 0.55), V(sg*0.53, 0.30, 0.70), .150, .70), ('CanaTrasera' + l, V(sg*0.46, 0.56, -1.22), V(sg*0.46, 0.22, -1.10), .124, .42)):
            m.en(pz); d = uni(b - a); q = lambda t, f: (t, r*f, r*f*1.04, r*f*1.02)
            m.hueso(a, b, [q(t0 - .02, .93), q(t0, 1.07), q(t0 + .07, 1.07), q(t0 + .09, .98)], O1, 'Oro', n=10)
            m.hueso(a, b, [q(t0 + .09, .98), q(t0 + .11, 1.13), q(t0 + .17, 1.13), q(t0 + .19, .98)], O0, 'Oro', n=10)
            m.hueso(a, b, [q(t0 + .19, .98), q(t0 + .21, 1.07), q(t0 + .27, 1.07), q(t0 + .29, .93)], O1, 'Oro', n=10)
            c = mz(a, b, t0 + .14); ad = uni(V(sg*.25, 0, 1) - d*np.dot(V(sg*.25, 0, 1), d))
            m.gema(c + ad*r*1.16, d, .034, .060, M0, 'Alba', n=4, aplana=.8)
            for k, (w, L) in enumerate(((0, .22), (.62, .16), (-.62, .16))):
                o = uni(ad*math.cos(w) + np.cross(d, ad)*math.sin(w)); m.mechon(mz(a, b, t0 + .01) + o*r*1.0, -d + o*.10, L, .036, .026, O1, O0, arriba=o, dobla=o*.12, mat='Oro', perfil=((0, .8), (.35, 1), (1, 0)))

def sol_del_pecho(m):
    """El corazón del alba: un sol de oro con el núcleo encendido sobre la pechera."""
    c = V(0, 1.20, 1.345); F = uni(V(0, .10, 1)); U = uni(Y - F*F[1]); m.pieza('SolPecho', c, 'Lomo')
    an = lambda r, z, n=12, f=0: np.array([c + (X*math.cos(a) + U*math.sin(a))*r + F*z for a in (2*math.pi*(k + f)/n for k in range(n))])
    m.loft([an(.150, -.05), an(.165, .0), an(.160, .035), an(.122, .045), an(.112, .012)], [O3, O1, O0, O1], 'Oro', tapas=(True, True))
    m.loft([an(.104, .00, 8), an(.104, .030, 8), an(.066, .062, 8), an(.026, .074, 8)], M0, 'Alba', jit=0, jit_p=0)
    for k in range(12):
        a = 2*math.pi*k/12 + math.pi/2; o = X*math.cos(a) + U*math.sin(a); L = .20 if k % 2 == 0 else .125
        m.mechon(c + o*.140, o, L, .040 if k % 2 == 0 else .030, .026, O1, O0, arriba=F, mat='Oro', perfil=((0, .8), (.25, 1), (1, 0)))

def sol_chico(m, pieza, c, F, r):
    F = uni(F); S, N = marco(F, Y); m.en(pieza)
    an = lambda q, z, n=10: np.array([c + (S*math.cos(a) + N*math.sin(a))*q*r + F*z*r for a in (2*math.pi*k/n for k in range(n))])
    m.loft([an(1.0, -.5), an(1.12, 0), an(1.06, .28), an(.78, .34), an(.70, .14)], [O3, O1, O0, O1], 'Oro')
    m.loft([an(.66, .02, 8), an(.62, .26, 8), an(.30, .46, 8)], M0, 'Alba', jit=0, jit_p=0)
    for k in range(10):
        a = 2*math.pi*k/10 + math.pi/2; o = S*math.cos(a) + N*math.sin(a); L = r*(1.05 if k % 2 == 0 else .62)
        m.mechon(c + o*r*.98 - F*r*.10, o - F*.25, L, r*.26, r*.17, O1, O0, arriba=F, mat='Oro', perfil=((0, .8), (.25, 1), (1, 0)))

def soles_ancas(m):
    for sg in (1, -1):
        pz = 'MusloTrasera' + ('D' if sg > 0 else 'I'); q = m.pegar([pz], [(sg*1.5, 1.50, -.90)], [(-sg, 0, 0)])[0]
        sol_chico(m, pz, q[0] + q[1]*.012, q[1], .088)


def collar(m):
    m.en('SolPecho')
    for sg in (1, -1):
        K = [V(sg*.13, 1.25, 1.36), V(sg*.27, 1.38, 1.34), V(sg*.42, 1.56, 1.22), V(sg*.56, 1.74, 1.04)]; cc = [(k/3, q) for k, q in enumerate(K)]
        for i in range(6):
            a, b = curva(cc, i/6 + .012), curva(cc, (i + 1)/6 - .012); d = uni(b - a); F = uni(V(sg*.45, .15, 1) - d*np.dot(V(sg*.45, .15, 1), d)); S = np.cross(F, d); h = .050 if i % 2 == 0 else .040
            m.loft([biselada(a, S, F, h, .024, .5), biselada(mz(a, b, .5), S, F, h*1.12, .032, .5), biselada(b, S, F, h, .024, .5)], O0 if i % 2 == 0 else O1, 'Oro')
            if i % 2 == 0 and i: m.gema(mz(a, b, .5) + F*.034, F, .020, .016, M0, 'Alba', n=4)


def medio_sol(m):
    """El sol que nace detrás: rayos de oro con el filo de luz y un arco, flotando en abanico sobre los hombros."""
    C = V(0, 2.04, .58); m.pieza('Rayos', C, 'Lomo')
    def eje(g):
        a = math.radians(g); o = uni(V(math.sin(a), math.cos(a), -(.36 + .30*abs(math.sin(a))**1.3))); lat = V(math.cos(a), -math.sin(a), 0); F = uni(np.cross(lat, o)); return o, lat, F if F[2] > 0 else -F
    pf = ((0, 0), (.07, .55), (.20, 1.0), (.52, .70), (.80, .34), (1, 0)); R = 1.36
    for i in range(17):
        g = (i - 8)*9.6; o, lat, F = eje(g); f = abs(i - 8); gr = i % 2 == 0; sg = (i > 8) - (i < 8)
        L = (1.62, 0, 1.06, 0, 1.30, 0, .86, 0, .98)[f] if gr else .40 - .02*f; w = (.088 - .003*f) if gr else .040; r0 = R + (.10 if gr else .09)
        b = C + o*r0; m.pieza(f'Rayo{i}', b + o*L*.3, 'Rayos'); ab = lat*sg*(.07 if gr else .16) - F*.14
        m.mechon(b, o, L, w, .034 if gr else .022, O2, O0, arriba=F, dobla=ab, mat='Oro', quilla=1.0, perfil=pf)
        if gr:
            m.mechon(b + o*L*.07, o, L*.82, w*.46, .050, M1, M0, arriba=F, dobla=ab*.80, mat='Sol', quilla=1.0, perfil=pf, jit=0, jit_p=0)
            m.gema(b - o*.035, o, .036, .058, M0, 'Alba', n=4)
    m.en('Rayos')
    for i in range(8):                     # arco partido en ocho tramos, con el filo encendido
        g0, g1 = (i - 4)*19.2 + 2.2, (i - 3)*19.2 - 2.2; q, h2 = [], []
        for k in range(5):
            o, lat, F = eje(mz(g0, g1, k/4)); f = (.62, .96, 1.12, .96, .62)[k]; q.append(biselada(C + o*R, o, F, .036*f, .024*f, .5))
            o, lat, F = eje(mz(g0 + 1, g1 - 1, k/4)); h2.append(biselada(C + o*(R - .056), o, F, .010*f, .010*f, .5))
        m.loft(q, O0, 'Oro'); m.loft(h2, M1, 'Sol', jit=0, jit_p=0)


def marcas(m):
    """Vetas de luz pegadas al pelaje: rayos que nacen de la cadera, rayas en el costado y en los brazos."""
    pf = lambda u: max(0.02, math.sin(math.pi*u**.75))**.8
    for sg in (1, -1):
        l = 'D' if sg > 0 else 'I'; d = (-sg, 0, 0)
        def raya(pz, pts, ancho, mat='Sol', al=.016):
            P = [curva([(k/(len(pts) - 1), V(sg*1.4, *q)) for k, q in enumerate(pts)], u) for u in np.linspace(0, 1, 5*(len(pts) - 1) + 1)]
            m.en(pz); m.trazo(m.pegar([pz], P, [d]*len(P)), ancho, al, M1, mat, pf)
        an = 'MusloTrasera' + l
        for g, r0, r1, w in ((-62, .24, .50, .024), (-90, .25, .60, .030), (-118, .24, .50, .024), (-34, .23, .40, .018), (-146, .23, .40, .018)):          # rayos que salen del sol del anca
            a = math.radians(g); raya(an, [(1.50 + math.sin(a)*r, -.90 + math.cos(a)*r) for r in (r0, (r0 + r1)/2, r1)], w)
        for pz, pts, w in (('Grupa', ((1.84, -.42), (1.66, -.50), (1.44, -.44)), .028), ('Grupa', ((1.80, -.58), (1.66, -.64), (1.50, -.60)), .022), ('Lomo', ((1.88, -.22), (1.66, -.32), (1.36, -.24)), .032), ('Lomo', ((1.86, -.04), (1.66, -.14), (1.42, -.08)), .026)): raya(pz, pts, w)
        for pts, w in ((((.88, .44), (.84, .56), (.74, .66)), .020), (((.78, .50), (.74, .60), (.65, .68)), .016)): raya('TibiaFrente' + l, pts, w)
        raya('TibiaTrasera' + l, ((.92, -.70), (.80, -.86), (.66, -1.06)), .018)


def efectos(m):
    """Motas de luz que flotan alrededor y efectos escondidos: zarpazo, fulgor de la boca y ondas del rugido."""
    az = m.az
    for i in range(16):
        a = 2*math.pi*(i*.618 % 1); r = 1.05 + .75*((i*.37) % 1); c = V(r*math.sin(a), .65 + 1.75*((i*.53) % 1), .35 + 1.15*r*math.cos(a)); g = .020 + .018*((i*.71) % 1)
        m.pieza(f'Mota{i}', c, 'Leon_del_Alba'); m.gema(c, Y, g, g*1.9, M0, 'Alba' if i % 3 else 'Sol', n=4)
    for sg in (1, -1):                       # zarpazo: cuatro tajos de luz que cruzan por delante
        c = V(0, 1.50, 2.10); m.pieza('FxTajo' + ('D' if sg > 0 else 'I'), c, 'Leon_del_Alba', .002)
        for k in range(4):
            of = V(sg*.075, .150, 0)*(k - 1.5); f = (.72, 1.0, .94, .62)[k]
            P = lambda s_: V(sg*(1.08 - 2.05*s_), 2.08 - 1.20*s_ - .16*math.sin(math.pi*s_), 1.86 + .62*math.sin(math.pi*s_)) + of
            for w, t, mt, col, s0 in ((.050, .016, 'Sol', M1, 0.0), (.020, .028, 'Alba', M0, .06)):
                secs = []
                for q in np.linspace(s0, 1 - s0, 17):
                    d = uni(P(min(1, q + .03)) - P(max(0, q - .03))); S = uni(np.cross(V(0, 0, 1), d)); N = np.cross(d, S); g = f*max(.02, math.sin(math.pi*q**1.35))**1.1
                    secs.append(np.array([P(q) + S*w*g, P(q) + N*t*g, P(q) - S*w*g*1.7, P(q) - N*t*g]))
                m.loft(secs, col, mt, jit=0, jit_p=0)
    k = 1.13; b = V(0, .17, 0) + h_(0, -.02, -.10) + (h_(0, -.27, .46) - h_(0, -.02, -.10))*k
    m.pieza('FxFulgor', b, 'Cabeza', .002); m.gema(b, Z, .125, .24, M0, 'Alba', n=8, h2=.16)
    def aro(c, r, F, n, anc, alt, mat, col, tramos=0, hueco=.18):
        """Aro fino; con tramos, partido en arcos afilados como los del sol de la espalda."""
        S, N = marco(F, Y)
        def sec(a, f=1): o = S*math.cos(a) + N*math.sin(a); return biselada(c + o*r, o, F, anc*f, alt*f, .5)
        if not tramos: m.loft([sec(2*math.pi*i/n) for i in range(n + 1)], col, mat, (False, False), jit=0, jit_p=0); return
        for k in range(tramos):
            a0 = 2*math.pi*(k + hueco/2)/tramos; a1 = 2*math.pi*(k + 1 - hueco/2)/tramos; h = max(3, n//tramos)
            m.loft([sec(a0 + (a1 - a0)*i/h, .15 + .85*math.sin(math.pi*i/h)**.6) for i in range(h + 1)], col, mat, jit=0, jit_p=0)
    def puas(c, r, F, n, L, w, mat, col, abre=0.0):
        S, N = marco(F, Y)
        for k in range(n):
            a = 2*math.pi*k/n; o = S*math.cos(a) + N*math.sin(a); m.mechon(c + o*r, o + F*abre, L*(1 if k % 2 == 0 else .55), w, w*.45, col, arriba=F, mat=mat, quilla=1, perfil=((0, 0), (.25, 1), (1, 0)), jit=0, jit_p=0)
    b2 = b + Z*.22
    for i in range(4):
        m.pieza(f'FxOnda{i}', b2, 'Cabeza', .002); aro(b2, 1.0, Z, 48, .020, .014, 'Alba' if i % 2 == 0 else 'Sol', M1, tramos=8); puas(b2, 1.06, Z, 16, .26, .026, 'Sol', M1, .35)
    c = V(0, .05, 1.0); m.pieza('FxSuelo', c, 'Leon_del_Alba', .002)
    aro(c, 1.0, Y, 60, .020, .010, 'Sol', M1); aro(c, .88, Y, 48, .012, .008, 'Alba', M0, tramos=12, hueco=.3); puas(c, 1.03, Y, 24, .20, .022, 'Sol', M1)


def construir(con_clips=True):
    m = Modelo('Leon_del_Alba'); materiales(m); cuerpo(m); espinazo(m)
    for sg in (1, -1): pata_delantera(m, sg); pata_trasera(m, sg)
    flecos_patas(m); cola(m); cabeza(m); diadema(m)
    acortar_hocico(m, ['Cabeza', 'Mandibula'], HC[2] + .34, .82)
    escalar(m, ['Cabeza', 'Mandibula', 'OjoD', 'OjoI', 'ParpadoD', 'ParpadoI', 'OrejaD', 'OrejaI'], h_(0, -.02, -.10), 1.13)
    marcas(m); soles_ancas(m); melena(m); brazaletes(m); sol_del_pecho(m); collar(m); medio_sol(m)
    estirar_patas(m)
    m.hornear_luz(sin_piezas=[n for n in m.orden if n.startswith(('Rayo', 'Parpado'))], sin_mats=('Sol', 'Alba', 'Ojo'))
    efectos(m)
    if con_clips:
        from leon_alba_clips import animar
        animar(m)
    return m


if __name__ == '__main__':
    salida = sys.argv[1] if len(sys.argv) > 1 else os.path.join(RAIZ, 'arte3d/pruebas/leon_alba/Leon_del_Alba.glb')
    print(construir().escribir(salida))
