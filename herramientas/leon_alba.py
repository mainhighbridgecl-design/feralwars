"""León del Alba, rehecho desde cero al nivel de los modelos de Astra (Mantis, Grifo, Dragón, Heraldo). Versión 3.

El amanecer sale en su melena: blanca de luz junto a la cara, oro, naranja, coral y, en lo más hondo, el violeta de la
noche que se va. Cuerpo de león de verdad (pecho hondo, cintura recogida, músculos por secciones), zarpas de cinco dedos
con garras de oro, medio sol de rayos flotando sobre los hombros y vetas de luz en las patas. La melena sigue por el lomo
y todo el cuerpo de atrás lleva pelaje en capas (al usuario no le gustaron las piezas de metal ahí: solo pelo). Los ojos son una
luz blanca sin pupila; al atacar los tapa la pieza «Furia», roja.

Animaciones: leon_alba_clips.py (las 11 primeras) y leon_alba_ataques.py (los seis ataques nuevos). Videos: leon_alba_video.py y
leon_alba_ataques_video.py.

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
    m.material('Sol', (0.02, 0.008, 0.001), emis=(1.0, 0.40, 0.040), fuerza=1.12, rug=0.7)
    m.material('Alba', (0.03, 0.024, 0.014), emis=(1.0, 0.68, 0.34), fuerza=1.15, rug=0.7)
    m.material('Ojo', (0.03, 0.03, 0.03), emis=(1.0, 0.95, 0.86), fuerza=1.15, rug=0.7)           # luz blanca
    m.material('OjoBorde', (0.03, 0.03, 0.03), emis=(0.80, 0.72, 0.58), fuerza=1.0, rug=0.7); m.material('FuriaNucleo', (0.03, 0.01, 0.01), emis=(1.0, 0.50, 0.42), fuerza=1.2, rug=0.7)
    m.material('Furia', (0.02, 0.0, 0.002), emis=(1.0, 0.03, 0.05), fuerza=1.15, rug=0.7)         # la misma luz cuando ataca


# ------------------------------------------------------------------------------ cuerpo
#           z     cy    ancho  arriba abajo ancho_abajo
CUERPO = [(-1.64, 1.72, 0.15, 0.13, 0.18, 0.11), (-1.54, 1.68, 0.34, 0.33, 0.42, 0.27), (-1.30, 1.61, 0.54, 0.51, 0.62, 0.45), (-0.98, 1.56, 0.660, 0.585, 0.65, 0.54),
          (-0.64, 1.54, 0.625, 0.550, 0.66, 0.51), (-0.30, 1.53, 0.645, 0.550, 0.73, 0.53), (0.06, 1.53, 0.690, 0.572, 0.79, 0.55), (0.42, 1.54, 0.725, 0.625, 0.82, 0.56),
          (0.78, 1.56, 0.730, 0.685, 0.83, 0.54), (1.08, 1.60, 0.600, 0.610, 0.72, 0.43), (1.28, 1.64, 0.330, 0.410, 0.45, 0.27)]

def color_cuerpo(u, k, c, n):
    if c[2] > 0.72 and c[1] > 1.42: return mz(M5, M6, min(1, max(0, (2.1 - c[1])/1.0)))          # debajo de la melena
    if n[1] > 0.6: return mz(P2, P3, 0.25)
    if n[1] < -0.72: return P1
    return mz(P2, P3, 0.30 + 0.45*abs(n[0])) if n[1] > -0.35 else mz(P3, P2, 0.5)

def seccion_cuerpo(z, k=1.0):
    f = [curva([(q[0], q[i]) for q in CUERPO], z) for i in range(1, 6)]
    return ovalo((0, f[0], z), X, Y, f[1]*k, f[2]*k, f[3]*k, n=14, p=2.35, rx2=f[4]*k)

def cuerpo(m):
    """Tronco en tres tramos que se meten uno dentro del otro: costillas (respiran), panza y grupa. La columna se dobla en la cintura
    y en la cadera; los giros están arriba, junto al espinazo, para que el lomo no se quiebre y la panza se estire y se junte."""
    m.pieza('Leon_del_Alba', (0, 0, 0))
    m.pieza('Lomo', (0, 1.62, 0.20), 'Leon_del_Alba')
    m.pieza('Costillas', (0, 1.56, 0.42), 'Lomo')
    m.loft([seccion_cuerpo(z, k) for z, k in ((-0.20, .955), (-0.12, .995), (0.06, 1), (0.28, 1), (0.50, 1), (0.76, 1), (0.98, 1), (1.14, 1), (1.28, 1))], color_cuerpo)
    m.pieza('Cintura', (0, 1.80, -0.14), 'Lomo')
    m.pieza('Panza', (0, 1.60, -0.28), 'Cintura')
    m.loft([seccion_cuerpo(z, k) for z, k in ((-0.94, .78), (-0.84, .93), (-0.64, .982), (-0.42, .988), (-0.18, .988), (0.04, .980), (0.20, .93), (0.30, .78))], color_cuerpo)
    m.pieza('Grupa', (0, 1.80, -0.66), 'Cintura')
    m.loft([seccion_cuerpo(z, k) for z, k in ((-1.64, 1), (-1.54, 1), (-1.34, 1), (-1.10, 1), (-0.86, 1), (-0.70, 1), (-0.58, .995), (-0.50, .955))], color_cuerpo)

def tramo_cuerpo(z): return 'Costillas' if z > -0.10 else ('Panza' if z > -0.52 else 'Grupa')

def vientre(m):
    """Fleco del vientre."""
    # fleco del vientre: dos filas por lado, más largo adelante
    for z in (0.42, 0.22, 0.02, -0.18, -0.38, -0.60, -0.82):
        m.en(tramo_cuerpo(z)); q = seccion_cuerpo(z); y = q[:, 1].min()
        for sg in (1, -1):
            m.mechon((sg*0.12, y + 0.06, z), (sg*0.16, -1, -0.62), 0.30 - 0.06*(z < -0.3), 0.115, 0.055, P1, P0, arriba=(sg*0.8, 0, 0.6), dobla=(0, 0.1, -0.28))
            m.mechon((sg*0.33, y + 0.15, z - .08), (sg*0.42, -1, -0.80), 0.27 - 0.06*(z < -0.3), 0.115, 0.050, P2, P1, arriba=(sg, .1, 0.5), dobla=(-sg*.10, 0.1, -0.26))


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

# articulaciones de una pata (lado +x): hombro, codo, muñeca / cadera, rodilla, corvejón, tobillo
FRENTE = (V(0.56, 1.60, 0.74), V(0.635, 0.99, 0.52), V(0.590, 0.30, 0.70)); TRASERA = (V(0.40, 1.54, -1.02), V(0.605, 1.02, -0.60), V(0.560, 0.58, -1.27), V(0.560, 0.235, -1.13))

def gordo(k, secc): return [(t, *(r*k for r in rs)) for t, *rs in secc]

def pata_delantera(m, sg):
    l = 'D' if sg > 0 else 'I'; H, C, W = (q*V(sg, 1, 1) for q in FRENTE)
    pel = lambda a, b: (lambda u, k, c, n: mz(mz(a, b, u), P1, 0.35*max(0, -n[0]*sg)) if n[1] > -0.8 else P4)
    # paleta: sube y baja con cada paso y se lleva el brazo
    m.pieza('Hombro' + l, (sg*0.42, 1.98, 0.50), 'Lomo')
    m.hueso(V(sg*0.36, 2.10, 0.44), V(sg*0.56, 1.52, 0.74), [(0, .11, .14, .18), (.22, .19, .25, .29), (.60, .25, .31, .34), (1, .22, .26, .28)], pel(M6, M5))
    m.pieza('MusloFrente' + l, H, 'Hombro' + l)
    m.hueso(H + V(-sg*0.05, 0.32, -0.05), C, gordo(1.05, [(0, .13, .16, .20), (.12, .22, .30, .33), (.34, .285, .385, .41), (.60, .270, .33, .355), (.84, .212, .25, .28), (1, .172, .21, .23)]), pel(P2, P3))
    m.pieza('TibiaFrente' + l, C, 'MusloFrente' + l)
    m.hueso(C + V(0, 0.08, -0.03), W, gordo(1.13, [(0, .160, .190, .220), (.14, .228, .238, .262), (.36, .232, .230, .238), (.66, .186, .182, .182), (.90, .160, .164, .160), (1, .164, .170, .164)]), pel(P3, P2))
    for i, (t, L) in enumerate(((0.02, .30), (.20, .28), (.38, .24), (.56, .19))):          # flecos del codo y de atrás del antebrazo
        p = mz(C, W, t); m.mechon(p + V(sg*0.03, 0.03, -0.180 + .02*i), (sg*0.10, -0.52, -1), L, 0.105, 0.06, P3, P1, arriba=(sg, 0.4, 0), dobla=(0, -0.35, 0))
    for i, t in enumerate((.16, .36, .56)):       # escamas de pelo por delante
        p = mz(C, W, t); m.mechon(p + V(sg*0.08, 0.08, 0.198 - .02*i), (0, -1, 0.10), 0.27, 0.110, 0.05, P2, P1, arriba=(sg*0.35, 0, 1), dobla=(0, 0, -0.22), quilla=0.2)
    m.pieza('PieFrente' + l, W, 'TibiaFrente' + l)
    zarpa(m, sg, (W[0] + sg*0.01, 0.02, W[2] + 0.14), 0.292, 0.48, 0.235, 'Garra' + l)

def pata_trasera(m, sg):
    l = 'D' if sg > 0 else 'I'; H, R, K, W = (q*V(sg, 1, 1) for q in TRASERA)
    pel = lambda a, b: (lambda u, k, c, n: mz(mz(a, b, u), P1, 0.35*max(0, -n[0]*sg)) if n[1] > -0.8 else P4)
    m.pieza('MusloTrasera' + l, H, 'Grupa')
    # el anca es de la cadera (no gira con la pata: si girara, asomaría por encima del lomo al correr); el muslo sale de adentro
    m.en('Grupa'); c = V(sg*.475, 1.545, -1.03); q = lambda f, x: ovalo(c + V(sg*x, 0, 0), Z, Y, .57*f, .53*f, .50*f, n=12, p=2.3)
    m.loft([q(.80, -.16), q(1.0, .0), q(.97, .14), q(.82, .250), q(.60, .315), q(.30, .345)], lambda u, k, cc, n: mz(P1, P2, .75) if u > .75 else (mz(mz(P2, P3, .35), P1, .30*max(0, n[1])) if n[1] > -.6 else P3))
    m.en('MusloTrasera' + l)
    m.hueso(H + V(sg*0.04, 0.10, 0.0), R, gordo(1.12, [(0, .20, .28, .28), (.16, .30, .40, .39), (.40, .315, .415, .40), (.64, .285, .365, .375), (.86, .215, .255, .28), (1, .170, .195, .215)]), pel(P2, P3), lado=(1, 0, 0), n=12)
    m.hueso(V(sg*.53, 1.44, -1.34), V(sg*.590, .80, -1.10), [(0, .16, .20, .18), (.28, .235, .26, .23), (.62, .190, .20, .18), (.88, .125, .13, .12), (1, .07, .08, .07)], pel(P2, P3), lado=(1, 0, 0), n=10)
    m.pieza('TibiaTrasera' + l, R, 'MusloTrasera' + l)
    m.hueso(R + V(0, 0.07, 0.03), K, gordo(1.24, [(0, .150, .185, .195), (.18, .202, .222, .238), (.45, .175, .188, .208), (.78, .128, .142, .148), (1, .118, .134, .138)]), pel(P3, P3), lado=(1, 0, 0))
    m.pieza('CanaTrasera' + l, K, 'TibiaTrasera' + l)
    m.hueso(K + V(0, 0.05, -0.02), W, gordo(1.24, [(0, .110, .122, .135), (.2, .134, .148, .154), (.6, .128, .136, .136), (1, .144, .152, .146)]), pel(P3, P2), lado=(1, 0, 0))
    for t, L in ((0.0, .23), (.28, .19)):
        p = mz(K, W, t); m.mechon(p + V(0, 0.05, -0.125), (0, -0.60, -1), L, 0.100, 0.05, P3, P1, arriba=(sg, 0.3, 0), dobla=(0, -0.3, 0))
    m.pieza('PieTrasera' + l, W, 'CanaTrasera' + l)
    zarpa(m, sg, (W[0] + sg*0.005, 0.02, W[2] + 0.15), 0.275, 0.45, 0.215, 'GarraTrasera' + l, True)

def flecos_patas(m):
    """Mechones anchos detrás de la paleta y en el filo de atrás del muslo: cosen las patas al cuerpo sin marcar huesos."""
    for sg in (1, -1):
        l = 'D' if sg > 0 else 'I'
        def fila(pz, pts, w, hunde=.05):
            for (y, z, L) in pts:
                q = m.pegar([pz], [(sg*1.6, y, z)], [(-sg, 0, 0)])[0]
                if q: m.en(pz); m.mechon(q[0] - V(sg*hunde, 0, 0), uni(V(sg*.10, -.52, -1)), L, w, .055, mz(P3, P2, .55), mz(P2, P1, .4), arriba=(sg, .25, 0), dobla=(-sg*.20, -.12, 0), quilla=.3)
        fila('MusloFrente' + l, ((1.70, 0.50, .40), (1.50, 0.44, .44), (1.30, 0.42, .42), (1.13, 0.44, .34)), .150)


# ------------------------------------------------------------------------------ cola
COLA = [V(0, 1.85, -1.42), V(0, 1.87, -1.70), V(0.02, 1.71, -1.95), V(0.05, 1.43, -2.11), V(0.10, 1.11, -2.22), V(0.16, 0.87, -2.38), V(0.22, 0.79, -2.60), V(0.27, 0.89, -2.82), V(0.30, 1.11, -2.96)]

def cola(m):
    """Cola peluda: mechones en anillos que se superponen, más largos por el lomo, del color del cuerpo en la raíz y del amanecer
    hacia la punta, que es una llama."""
    tonos = [(P3, P1), (P3, P1), (mz(P3, M1, .3), P1), (mz(P3, M1, .6), mz(P1, M0, .6)), (mz(M2, M1, .6), M0), (M2, M1), (mz(M2, M3, .5), M1), (M3, M2)]; pa = 'Grupa'; Nd = V(0, 1, 0); q = lambda p, S, N, r: ovalo(p, S, N, r, r, n=8, p=2.4, fase=0.5); az = m.az
    for i in range(8):
        a, b = COLA[i], COLA[i + 1]; r = 0.138 - 0.0085*i; d = uni(b - a); Nd = uni(Nd - d*np.dot(Nd, d)); S = np.cross(d, Nd); c0, c1 = tonos[i]
        m.pieza(f'Cola{i}', a, pa); pa = f'Cola{i}'
        m.loft([q(a - d*0.05, S, Nd, r*.80), q(a + d*0.03, S, Nd, r*.96), q(mz(a, b, 0.6), S, Nd, r*.90), q(b + d*0.02, S, Nd, r*.82)], mz(c0, P4, .20))
        for j, t0 in enumerate((.00, .50)):
            for k in range(6):
                g = 2*math.pi*(k + .5*j)/6 + math.pi/2; o = S*math.cos(g) + Nd*math.sin(g); arr = max(0, float(np.dot(o, Nd)))
                m.mechon(mz(a, b, t0) + o*r*.66, d + o*(.15 + .17*arr), (.40 - .012*i)*(1 + .40*arr)*(1 + az.uniform(-.08, .10)), r*.74, r*.40, mz(c0, P4, .08), c1, arriba=o, dobla=-o*.10 - Y*.05, quilla=.3, jit_p=.05)
    m.pieza('Mecha', COLA[8], pa); c = COLA[8]; d = uni(COLA[8] - COLA[7])
    # la punta es una llama de amanecer
    S, N = marco(d, (0, 0, -1))
    for anillo, (n, L, ab, cc, w) in enumerate(((8, .50, 1.05, (M5, M4), .110), (8, .66, .72, (M4, M3), .118), (7, .80, .46, (M3, M1), .112), (5, .92, .22, (M2, M0), .095), (3, 1.0, .06, (M1, M0), .070))):
        for i in range(n):
            a = 2*math.pi*(i + 0.5*(anillo % 2))/n; o = S*math.cos(a) + N*math.sin(a)
            m.mechon(c + o*0.05 - d*0.06 + d*0.05*anillo, d*1.0 + o*ab, L*(0.90 + 0.18*((i*7) % 5)/4), w, 0.055, cc[0], cc[1], arriba=o, dobla=-o*ab*0.40 + V(0, 0.14, 0.05), punta=('Alba', M0) if anillo == 4 else None)


# ------------------------------------------------------------------------------ pelaje del lomo, las ancas y el trasero (con el tronco ya estirado)
def tramo_lomo(z): return 'Costillas' if z > -0.10 else ('Panza' if z > -0.74 else 'Grupa')
TRONCO = ['Costillas', 'Panza', 'Grupa']

def manto(m):
    """La melena sigue por el lomo: mechones anchos en filas ordenadas, encendidos junto al espinazo y del color del cuerpo hacia los
    costados, que se aclaran hasta la raíz de la cola. Va en cinco piezas para que ondee."""
    az = m.az; tonos = [M6, M5, M4, mz(M3, M4, .3), M3, mz(M2, M3, .3), M2, mz(M2, P2, .5), mz(P2, M1, .3), P2]; F = 10; paso_ = 19.0; filas = []
    for k in range(F):                                             # primero se busca la piel de todas las filas, después se peina
        u = k/(F - 1); z = .10 - 1.96*u; A = curva([(0, 84), (.35, 82), (.60, 72), (.80, 56), (1, 34)], u)
        an = [q for j in range(6) for q in ((j*paso_, -j*paso_) if j else (0,))] if k % 2 == 0 else [q for j in range(5) for q in ((j + .5)*paso_, -(j + .5)*paso_)]; an = [g for g in an if abs(g) <= A]
        O = [V(math.sin(math.radians(g)), math.cos(math.radians(g)), 0) for g in an]; filas.append((k, u, z, A, list(zip(an, O, m.pegar(TRONCO, [V(0, 1.55, z) + o*1.9 for o in O], [-o for o in O])))))
    for k, u, z, A, L_ in filas:
        pz = f'Manto{min(4, k//2)}'; c0, c1 = tonos[k], mz(tonos[k], tonos[min(F - 1, k + 1)], .8)
        if pz not in m.piezas: m.pieza(pz, (0, max(q[0][1] for _, _, q in L_ if q) - .05, z), {'Costillas': 'Lomo', 'Panza': 'Cintura', 'Grupa': 'Grupa'}[tramo_lomo(z)])
        m.en(pz)
        for g, o, q in L_:
            if not q: continue
            n = uni(q[1]*.35 + o*.65); d = V(o[0]*.34, -.30*abs(o[0]), -1); d = uni(d - n*np.dot(d, n)); L = (.66 - .16*u)*(1 + az.uniform(-.05, .07)); w = .150 - .024*u; f = suave((abs(g)/84 - .22)/.62)*suave(u*2.2)
            m.mechon(q[0] - n*.05, d + n*.22, L, w, .074, mz(mz(c0, c1, .15), mz(P3, P2, .35), f), mz(c1, mz(P2, P1, .5), f), arriba=n, dobla=-n*.13 - Y*.10*abs(g)/84, quilla=.35, jit_p=.05)

ANCA = V(.475, 1.545, -1.39); ANCA_R = V(.345, .53, .57)
def en_anca(m, sg, ro, g):
    """Punto y normal en la cúpula del anca: ro de 0 (el centro) a 1 (el borde), g en grados (0 adelante, 90 arriba, 180 atrás)."""
    a = math.radians(g); e = V(sg*math.sqrt(max(0, 1 - ro*ro)), ro*math.sin(a), ro*math.cos(a)); c = ANCA*V(sg, 1, 1); n = uni(e/ANCA_R); return m.pegar(['Grupa'], [c + e*ANCA_R + n*.9], [-n])[0]

def pelo_ancas(m):
    """Pelo del anca y del trasero: capas que siguen la redondez del muslo hacia atrás y abajo, todas del color del cuerpo, y una falda
    más larga por atrás de la pata, con las puntas apenas doradas."""
    az = m.az; fl = []; z0 = -3.4
    for sg in (1, -1):
        l = 'D' if sg > 0 else 'I'
        for k in range(10):                                        # borde de arriba y de atrás del anca
            g = 72 + 184*k/9; q = en_anca(m, sg, .88, g); a = math.radians(g)
            if q: fl.append(('Grupa', q, V(sg*.08, -.62 - .10*math.sin(a), -.80 + .10*math.cos(a)), .40, .122, .060, mz(P3, P2, .55), mz(P1, P0, .3)))
        TR = ('Costillas', 'Panza', 'Grupa', 'MusloTrasera' + l)
        for f, y in enumerate((1.98, 1.79, 1.60, 1.41, 1.22, 1.05)):          # costado, anca y muslo: mechones largos en filas parejas
            u = f/5; Zs = [-.02 - .19*k - .095*(f % 2) for k in range(11)]; H = {pz: m.pegar([pz], [(sg*1.9, y, z) for z in Zs], [(-sg, 0, 0)]*11) for pz in TR}
            for k, z in enumerate(Zs):
                op = [(abs(h[k][0][0]), pz, h[k]) for pz, h in H.items() if h[k] and abs(h[k][0][0]) > .34]
                if not op: continue
                _, pz, q = max(op, key=lambda w: w[0])
                if (y < 1.12 and (z < -1.40 or not pz.startswith('Muslo'))) or (y > 1.70 and z > -.75): continue
                n = uni(q[1]*.6 + V(sg*.6, .05, 0)); fl.append((pz, (q[0], n), V(sg*.03, -.72, -.70), .48 - .06*u, .128, .058, mz(P3, M2, .10), mz(P1, M1, .20), .11))
        for y, xs, L, cc in ((1.92, (.10, .30, .48), .38, (P2, P1)), (1.74, (.20, .38, .55), .40, (P3, P1)), (1.54, (.12, .30, .47, .64), .42, (mz(P3, M1, .3), P1)), (1.35, (.22, .39, .55, .70), .42, (mz(P3, M2, .20), mz(P1, M1, .30))), (1.17, (.32, .47, .62, .76), .40, (mz(P3, M2, .30), mz(P1, M1, .45))), (1.00, (.38, .52, .66, .79), .36, (mz(P3, M2, .40), mz(P1, M1, .55))), (.84, (.46, .59, .72), .30, (mz(P3, M2, .50), mz(P1, M1, .65)))):
            for x in xs:
                q = m.pegar(['Grupa', 'MusloTrasera' + l], [(sg*x, y, z0)], [(0, 0, 1)])[0]
                if q and q[0][2] < -1.05: fl.append((('Grupa' if y > 1.30 else 'MusloTrasera' + l), (q[0], uni(q[1] + V(sg*.25*x, .1, -.35))), V(sg*(.04 + .20*x), -1, -.05), L, .112, .062, cc[0], cc[1]))
    for sg in (1, -1):                                                # brazo: se asoma por la melena al correr
        l = 'D' if sg > 0 else 'I'
        for f, y in enumerate((2.02, 1.87, 1.70, 1.53, 1.36, 1.19, 1.03)):
            Zs = [1.02 - .175*k - .0875*(f % 2) for k in range(5)]
            for z, q in zip(Zs, m.pegar(['MusloFrente' + l], [(sg*1.9, y, z) for z in Zs], [(-sg, 0, 0)]*5)):
                if q: fl.append(('MusloFrente' + l, (q[0], uni(q[1]*.6 + V(sg*.6, .05, 0))), V(sg*.03, -.90, -.42), .40, .112, .054, mz(P3, M2, .10), mz(P1, M1, .20), .10))
    c = COLA[0] + V(0, 0, -.36); dq = uni(COLA[1] - COLA[0]); S, N = marco(dq, Y)          # collar de pelo que tapa la raíz de la cola
    for j, (n_, r, t, L) in enumerate(((11, .245, .02, .44), (9, .160, .08, .42))):
        for k in range(n_):
            a = 2*math.pi*(k + .5*j)/n_ + math.pi/2; o = S*math.cos(a) + N*math.sin(a); fl.append(('Grupa' if j == 0 else 'Cola0', (c + dq*t + o*r, uni(o - dq*.25)), dq + o*.10 - Y*.12, L, .112, .058, mz(P3, P2, .4), P1))
    for pz, (p, n), d, L, w, t, c0, c1, *al in fl:
        al = al[0] if al else .18; d = uni(d - n*np.dot(d, n)); m.en(pz); m.mechon(p - n*.045, d + n*al, L*(1 + az.uniform(-.07, .09)), w, t, c0, c1, arriba=n, dobla=-n*al*.62, quilla=.35, jit_p=.05)


# ------------------------------------------------------------------------------ cabeza
HC = V(0, 2.22, 1.66)            # centro del cráneo
def h_(x, y, z): return HC + V(x, y, z)

# ojo «guerrero» (lo eligió el usuario entre cuatro): redondo por abajo y cortado arriba por la línea de la ceja. Puntos de la luz: x hacia afuera, y hacia arriba
OJO = np.array([(-.104*math.cos(2*math.pi*k/14), min(.092*math.sin(2*math.pi*k/14), .026 - .26*.104*math.cos(2*math.pi*k/14))) for k in range(14)]); OJO_MARCO = .026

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
        # ojo: marco oscuro y, adentro, una luz sin pupila con el borde más suave; «Furia» es la misma luz cuando ataca
        F = uni(V(sg*.50, .04, .86)); La = uni(V(sg*.86, .02, -.50)); La = uni(La - F*np.dot(La, F)); Ua = np.cross(F, La)*sg; c = h_(sg*.212, .078, .318); cp = (OJO.max(0) + OJO.min(0))/2
        fo = lambda k, mas, z: np.array([c + La*x + Ua*y + F*z for x, y in (cp + (OJO - cp)*(k + mas/np.maximum(1e-6, np.linalg.norm(OJO - cp, axis=1)))[:, None])])
        m.loft([fo(1, OJO_MARCO, -.10), fo(1, OJO_MARCO, .022), fo(1, OJO_MARCO*.35, .040)], LINEA*.30, jit=.01)
        m.pieza('Ojo' + l, c, 'Cabeza'); m.loft([fo(1, 0, .024), fo(1, 0, .046), fo(.80, 0, .060)], P0, 'OjoBorde', jit=0, jit_p=0); m.loft([fo(.80, 0, .050), fo(.74, 0, .066), fo(.40, 0, .076)], P0, 'Ojo', jit=0, jit_p=0)
        m.pieza('Furia' + l, c, 'Cabeza', escala=.002); m.loft([fo(1, .010, .026), fo(1, .010, .054), fo(.78, 0, .074)], P0, 'Furia', jit=0, jit_p=0); m.loft([fo(.46, 0, .064), fo(.42, 0, .080), fo(.20, 0, .086)], P0, 'FuriaNucleo', jit=0, jit_p=0)
        # párpado: tapa el ojo desde arriba; escondido mientras está abierto. Su nodo va girado como el ojo para cerrar parejo
        pv = c + Ua*(OJO[:, 1].max() + OJO_MARCO*.8); Rp = np.column_stack([La*sg, Ua, F]); m.pieza('Parpado' + l, pv, 'Cabeza', escala=.002); m.parpados[l] = Rp; lo = lambda Q: np.array([pv + Rp.T @ (w_ - pv) for w_ in Q])
        m.loft([lo(fo(1, OJO_MARCO*.8, .030)), lo(fo(1, OJO_MARCO*.8, .080)), lo(fo(.72, 0, .094))], [P3, P2, P1], jit=.01)
        m.en('Cabeza')
        # ceja: gruesa, sobre el ojo
        a, e = h_(sg*.070, .150, .385), h_(sg*.316, .205, .165); d = uni(e - a); S, N = marco(d, V(sg*.35, .75, .56)); lb = float(np.linalg.norm(e - a))
        m.loft([biselada(a + d*(u*lb), S, N, w_, t_, .45) for u, w_, t_ in ((-.10, .010, .006), (.06, .036, .018), (.26, .052, .024), (.56, .052, .034), (.84, .038, .027), (1.04, .012, .008))], [P1, P1, P2, P3])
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
           ((0, 2.010, 0.950), (0, .42, 1), (.590, .490, .510), (.92, .88, .84), .156, 36, 24, (0, 170), (M4, M3), 'Lomo'),
           ((0, 1.900, 0.700), (0, .58, 1), (.670, .470, .420), (.84, .86, .70), .158, 48, 20, (0, 128), (mz(M5, M6, .45), M5), 'Lomo'),
           ((0, 1.850, 0.440), (0, .72, 1), (.690, .430, .400), (.70, .72, .60), .150, 62, 14, (0, 100), (M7, M6), 'Lomo')]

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
    for fila, (y, z, L, w, cc, xs) in enumerate(((0.86, 0.98, .38, .135, (M5, M4), (.12, .34)), (1.02, 1.10, .44, .135, (M5, M4), (0, .23, .44)), (1.24, 1.23, .52, .135, (M4, M3), (.12, .34, .52)),
                                                   (1.46, 1.32, .54, .132, (M3, M2), (0, .21, .41, .57)), (1.66, 1.38, .52, .124, (M2, M1), (.10, .29, .47)))):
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


def estirar_tronco(m, z0=-.15, z1=-.75, extra=.36):
    """Tronco más largo: lo que está entre z0 y z1 se estira y todo lo de atrás (ancas, patas de atrás y cola) se corre."""
    f_ = lambda z: np.where(z >= z0, z, np.where(z > z1, z0 + (z - z0)*(1 + extra/(z0 - z1)), z - extra))
    for q in m.piezas.values():
        q['pivote'] = np.array([q['pivote'][0], q['pivote'][1], float(f_(q['pivote'][2]))])
        for f in q['caras']:
            f[0] = np.column_stack([f[0][:, 0], f[0][:, 1], f_(f[0][:, 2])]); n = uni(m._normal(f[0])); f[1] = n if np.dot(n, f[1]) >= 0 else -n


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
        for pz, a, b, r, t0 in (('TibiaFrente' + l, FRENTE[1]*V(sg, 1, 1), FRENTE[2]*V(sg, 1, 1), .208, .68), ('CanaTrasera' + l, TRASERA[2]*V(sg, 1, 1), TRASERA[3]*V(sg, 1, 1), .190, .40)):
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
    c = V(0, 1.20, 1.425); F = uni(V(0, .10, 1)); U = uni(Y - F*F[1]); m.pieza('SolPecho', c, 'Lomo')
    an = lambda r, z, n=12, f=0: np.array([c + (X*math.cos(a) + U*math.sin(a))*r + F*z for a in (2*math.pi*(k + f)/n for k in range(n))])
    m.loft([an(.150, -.05), an(.165, .0), an(.160, .035), an(.122, .045), an(.112, .012)], [O3, O1, O0, O1], 'Oro', tapas=(True, True))
    m.loft([an(.104, .00, 8), an(.104, .030, 8), an(.066, .062, 8), an(.026, .074, 8)], M0, 'Alba', jit=0, jit_p=0)
    for k in range(12):
        a = 2*math.pi*k/12 + math.pi/2; o = X*math.cos(a) + U*math.sin(a); L = .20 if k % 2 == 0 else .125
        m.mechon(c + o*.140, o, L, .040 if k % 2 == 0 else .030, .026, O1, O0, arriba=F, mat='Oro', perfil=((0, .8), (.25, 1), (1, 0)))

def collar(m):
    m.en('SolPecho')
    for sg in (1, -1):
        K = [V(sg*.13, 1.25, 1.44), V(sg*.28, 1.38, 1.42), V(sg*.45, 1.56, 1.30), V(sg*.60, 1.74, 1.10)]; cc = [(k/3, q) for k, q in enumerate(K)]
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
    m.pieza('Arco', C, 'Rayos')
    for i in range(8):                     # arco partido en ocho tramos, con el filo encendido
        g0, g1 = (i - 4)*19.2 + 2.2, (i - 3)*19.2 - 2.2; q, h2 = [], []
        for k in range(5):
            o, lat, F = eje(mz(g0, g1, k/4)); f = (.62, .96, 1.12, .96, .62)[k]; q.append(biselada(C + o*R, o, F, .036*f, .024*f, .5))
            o, lat, F = eje(mz(g0 + 1, g1 - 1, k/4)); h2.append(biselada(C + o*(R - .056), o, F, .010*f, .010*f, .5))
        m.loft(q, O0, 'Oro'); m.loft(h2, M1, 'Sol', jit=0, jit_p=0)


def marcas(m):
    """Vetas de luz pegadas al pelaje: en los brazos y en la canilla de atrás."""
    pf = lambda u: max(0.02, math.sin(math.pi*u**.75))**.8
    for sg in (1, -1):
        l = 'D' if sg > 0 else 'I'; d = (-sg, 0, 0)
        def raya(pz, pts, ancho, mat='Sol', al=.016):
            P = [curva([(k/(len(pts) - 1), V(sg*1.4, *q)) for k, q in enumerate(pts)], u) for u in np.linspace(0, 1, 5*(len(pts) - 1) + 1)]
            m.en(pz); m.trazo(m.pegar([pz], P, [d]*len(P)), ancho, al, M1, mat, pf)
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
    for sg in (1, -1):                       # rayo de cada ojo: largo 1 hacia +z; el clip lo estira hasta el piso
        l = 'D' if sg > 0 else 'I'; q0 = m.piezas['Ojo' + l]['pivote'].copy(); m.pieza('FxMirada' + l, q0, 'Cabeza', .002)
        ci = lambda z, r: np.array([q0 + V(r*math.cos(a), r*math.sin(a), z) for a in (2*math.pi*k/8 for k in range(8))])
        m.loft([ci(0, .5), ci(.04, 1.0), ci(.96, 1.0), ci(1.0, 1.5)], P0, 'FuriaNucleo', jit=0, jit_p=0)
    b2 = b + Z*.22
    for i in range(4):
        m.pieza(f'FxOnda{i}', b2, 'Cabeza', .002); aro(b2, 1.0, Z, 48, .020, .014, 'Alba' if i % 2 == 0 else 'Sol', M1, tramos=8); puas(b2, 1.06, Z, 16, .26, .026, 'Sol', M1, .35)
    c = V(0, .05, 1.0); m.pieza('FxSuelo', c, 'Leon_del_Alba', .002)
    aro(c, 1.0, Y, 60, .020, .010, 'Sol', M1); aro(c, .88, Y, 48, .012, .008, 'Alba', M0, tramos=12, hueco=.3); puas(c, 1.03, Y, 24, .20, .022, 'Sol', M1)


def construir(con_clips=True):
    m = Modelo('Leon_del_Alba'); materiales(m); cuerpo(m); vientre(m)
    for sg in (1, -1): pata_delantera(m, sg); pata_trasera(m, sg)
    flecos_patas(m); cola(m); cabeza(m); diadema(m)
    acortar_hocico(m, ['Cabeza', 'Mandibula'], HC[2] + .34, .82)
    escalar(m, ['Cabeza', 'Mandibula', 'OjoD', 'OjoI', 'FuriaD', 'FuriaI', 'ParpadoD', 'ParpadoI', 'OrejaD', 'OrejaI'], h_(0, -.02, -.10), 1.13)
    marcas(m); brazaletes(m); estirar_tronco(m)
    pelo_ancas(m); manto(m)
    melena(m); sol_del_pecho(m); collar(m); medio_sol(m); estirar_patas(m)
    m.hornear_luz(sin_piezas=[n for n in m.orden if n.startswith(('Rayo', 'Parpado'))], sin_mats=('Sol', 'Alba', 'Ojo', 'OjoBorde', 'Furia', 'FuriaNucleo'))
    efectos(m)
    if con_clips:
        from leon_alba_clips import animar
        animar(m)
    return m


if __name__ == '__main__':
    salida = sys.argv[1] if len(sys.argv) > 1 else os.path.join(RAIZ, 'arte3d/pruebas/leon_alba/Leon_del_Alba.glb')
    print(construir().escribir(salida))
