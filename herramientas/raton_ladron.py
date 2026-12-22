"""Ratón Ladrón (105), rehecho desde cero al nivel de los modelos de Astra: es el primer mob que se farmea.

La historia va en lo que lleva puesto, todo robado y todo a su tamaño: el collar de un gato con su cascabel le sirve de cinturón
(¿quién le puso el cascabel al gato?), una espina de pescado es la daga, una tapa de botella la hombrera, un botón cierra la
correa, y en el saco remendado asoman un pescado, una copa, monedas y un ovillo de lana. En la punta de la cola lleva un farol
para robar de noche.

Se modela en la pose de reposo, en medidas cómodas (~2 de alto) y al final se achica (ESCALA). Piezas rígidas con su punto de
giro. Ejes: y arriba, +z adelante; "D" es +x. Los efectos (humo, monedas, trampa, estelas) son piezas escondidas que cuelgan de la raíz.

Animaciones: raton_ladron_clips.py (qué hace) y raton_ladron_huesos.py (esqueleto e inercia). Sonidos: raton_ladron_sonidos.py.
Paquete de Godot: raton_ladron_paquete.py. Revisar: revisar_movimiento.py y revisar_torcidas.py.

Uso: python3 herramientas/raton_ladron.py [salida.glb] [--quieto] [--solo=Idle_loop,Punalada]
     (por defecto arte3d/pruebas/raton/Raton_Ladron.glb; tarda un minuto y medio con las 25 animaciones)
"""
import math, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from prismas import *

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
X, Y, Z = V(1, 0, 0), V(0, 1, 0), V(0, 0, 1)
BOTIN = ('Pescado', 'Hueso', 'Ovillo', 'Queso', 'Copa')
ESCALA = 0.40                                                  # 2,1 de alto con orejas -> 0,84 m

G0, G1, G2, G3, G4, G5 = (rgb(c) for c in ('#dcdfe9', '#b3b8cb', '#8b90a9', '#686c89', '#4a4c69', '#33344d'))      # pelaje
C0, C1, C2, C3 = (rgb(c) for c in ('#f8e8cf', '#e8cda8', '#cda680', '#97705a'))                                      # crema
R0, R1, R2, R3, R4 = (rgb(c) for c in ('#ffcfd0', '#f7a3aa', '#df7587', '#a94a63', '#6d2b45'))                       # rosado
N0, N1, N2, N3 = (rgb(c) for c in ('#4d4570', '#2f2947', '#1d192e', '#120f1d'))                                      # antifaz
K0, K1, K2, K3 = (rgb(c) for c in ('#e8505a', '#c22f42', '#8c1e35', '#561328'))                                      # rojo
P0, P1, P2, P3 = (rgb(c) for c in ('#5d6494', '#434a76', '#2f3457', '#1f223c'))                                      # pantalón
S0, S1, S2, S3, S4 = (rgb(c) for c in ('#ecd0a0', '#d2ab73', '#ae834f', '#7f5a35', '#543a24'))                       # arpillera
L0, L1, L2, L3 = (rgb(c) for c in ('#b06e40', '#824a2a', '#59311d', '#371d13'))                                      # cuero
O0, O1, O2, O3 = (rgb(c) for c in ('#ffdf82', '#f7b335', '#cf7f1d', '#844a14'))                                      # oro
H0, H1, H2, H3 = (rgb(c) for c in ('#fffbec', '#efe2c0', '#cbb78d', '#8d7a58'))                                      # hueso
F0, F1, F2, F3 = (rgb(c) for c in ('#c9ecf2', '#7fbdd8', '#4a86b4', '#2c527f'))                                      # pescado
T0, T1, T2 = (rgb(c) for c in ('#62dcc0', '#2fa891', '#1c6d64'))                                                     # lana
Q0, Q1, Q2 = (rgb(c) for c in ('#ffe07a', '#f8bb3c', '#d08a1f'))                                                     # queso
M0, M1, M2 = (rgb(c) for c in ('#e4e8ee', '#aab2c0', '#6b7384'))                                                     # metal
OSC, BOCA, LENGUA = rgb('#1a1220'), rgb('#5a1a2e'), rgb('#e77f8d')
LUZ = rgb('#f3ff9a')


def materiales(m):
    m.material('Pelo', (0.56, 0.56, 0.56), rug=0.85)                       # pelo, tela, cuero: todo lo mate
    m.material('Metal', (0.62, 0.62, 0.62), met=0.35, rug=0.34)            # oro, tapa, cascabel
    m.material('Ojo', (0.30, 0.30, 0.30), emis=(0.62, 0.60, 0.56), fuerza=1.0, rug=0.4)
    m.material('Iris', (0.10, 0.06, 0.01), emis=(1.0, 0.50, 0.05), fuerza=1.0, rug=0.4)
    m.material('Brillo', (0.10, 0.10, 0.10), emis=(1.0, 1.0, 1.0), fuerza=1.2, rug=0.4)
    m.material('Tajo', (0.06, 0.05, 0.12), emis=(0.34, 0.24, 1.0), fuerza=1.0, rug=0.6); m.material('Alerta', (0.10, 0.02, 0.01), emis=(1.0, 0.035, 0.03), fuerza=1.05, rug=0.6); m.material('Chispa', (0.10, 0.07, 0.01), emis=(1.0, 0.72, 0.16), fuerza=1.5, rug=0.6)
    m.material('Farol', (0.04, 0.05, 0.01), emis=(0.62, 1.0, 0.09), fuerza=1.35, rug=0.5)


# ------------------------------------------------------------------------------ ayudas de forma
def bola(m, c, r, col, mat='Pelo', n=10, p=2.2, eje=Y, filas=(-.96, -.72, -.28, .24, .70, .95), giro_=0.0, **k):
    """Elipsoide facetado: r = (lado, eje, fondo)."""
    c = np.asarray(c, float); S, N = marco(eje, Z if abs(np.dot(uni(eje), Z)) < .9 else Y); e = uni(eje)
    r = (r, r, r) if np.isscalar(r) else r
    q = [ovalo(c + e*f*r[1], S, N, r[0]*math.sqrt(1 - f*f), r[2]*math.sqrt(1 - f*f), n=n, p=p, fase=giro_ + .5*(i % 2)*0) for i, f in enumerate(filas)]
    m.loft(q, col, mat, **k)


def escalar(m, nombres, centro, k):
    """Agranda piezas ya hechas alrededor de un punto."""
    c = np.asarray(centro, float)
    for n in nombres:
        q = m.piezas[n]; q['pivote'] = c + (q['pivote'] - c)*k
        for f in q['caras']: f[0] = c + (f[0] - c)*k


def aro(m, c, eje, r, g, col, mat='Metal', n=14, n2=6, arriba=Y, desde=0.0, hasta=1.0, r2=None):
    """Anillo de sección redonda (g = grosor); r2: segundo radio si es ovalado."""
    c = np.asarray(c, float); S, N = marco(eje, arriba); e = uni(eje); r2 = r if r2 is None else r2; secs = []
    for i in range(n + 1):
        a = 2*math.pi*(desde + (hasta - desde)*i/n); o = S*math.cos(a)*r + N*math.sin(a)*r2; d = uni(o)
        secs.append(np.array([c + o + d*g*math.cos(b) + e*g*math.sin(b) for b in (2*math.pi*(k + .5)/n2 for k in range(n2))]))
    m.loft(secs, col, mat, (hasta - desde < .999,)*2, jit=.02, jit_p=.02)


def disco(m, c, eje, r, h, col, mat='Metal', n=12, bisel=.25, col_canto=None, arriba=Y):
    """Ficha con canto biselado: monedas, tapas, botones."""
    c = np.asarray(c, float); S, N = marco(eje, arriba); e = uni(eje); cc = col if col_canto is None else col_canto
    q = lambda z, f: np.array([c + e*z + (S*math.cos(a) + N*math.sin(a))*r*f for a in (2*math.pi*(k + .5)/n for k in range(n))])
    m.loft([q(-h, 1 - bisel*.6), q(-h*.4, 1), q(h*.4, 1), q(h, 1 - bisel*.6)], lambda u, k, cen, nor: col if abs(np.dot(nor, e)) > .8 else cc, mat, jit=.02, jit_p=.03)


def cuerda(m, pts, r, c0=S1, c1=S3, n=5, paso=1.15, mat='Pelo'):
    """Cuerda trenzada: cuentas inclinadas de dos tonos a lo largo de la línea."""
    P = [np.asarray(p, float) for p in pts]; L = [0]
    for a, b in zip(P[:-1], P[1:]): L.append(L[-1] + np.linalg.norm(b - a))
    cl = list(zip(L, P)); k = max(2, int(L[-1]/(r*2*paso))); N = Y
    for i in range(k):
        a, b = curva(cl, L[-1]*i/k), curva(cl, L[-1]*(i + 1)/k); d = uni(b - a); S, N = marco(d, N); w = (b - a)*.16
        q = lambda p, f, t: np.array([p + (S*math.cos(g) + N*math.sin(g))*r*f + d*r*.55*math.cos(g + t) for g in (2*math.pi*(j + .5)/n for j in range(n))])
        m.loft([q(a - w, .62, 0), q(mz(a, b, .5), 1.0, 0), q(b + w, .62, 0)], c0 if i % 2 == 0 else c1, mat, jit=.04)


def tela(m, malla, grosor, col, mat='Pelo', jit=.04):
    """Paño con espesor: malla [fila][columna] de (punto, normal)."""
    A = np.array([[np.asarray(p, float) + np.asarray(n, float)*grosor for p, n in f] for f in malla]); B = np.array([[np.asarray(p, float) for p, n in f] for f in malla]); F, C = len(malla), len(malla[0])
    base = 1 + m.az.uniform(-.03, .03)
    def quad(p, u, v, fuera):
        p = np.array(p); q = [p[0]]
        for x in p[1:]:
            if np.linalg.norm(x - q[-1]) > 1e-6: q.append(x)
        if len(q) > 1 and np.linalg.norm(q[0] - q[-1]) < 1e-6: q.pop()
        if len(q) < 3: return
        for tri in ((q[0], q[1], q[2]),) + (((q[0], q[2], q[3]),) if len(q) > 3 else ()):
            t = np.array(tri); n = np.cross(t[1] - t[0], t[2] - t[0]); a = np.linalg.norm(n)
            if a < 1e-10: continue
            n /= a
            if np.dot(n, fuera) < 0: t, n = t[::-1], -n
            c = col(u, v, t.mean(0), n) if callable(col) else col
            m.cara(t, n, np.clip(np.asarray(c)*base*(1 + m.az.uniform(-jit, jit)), 0, 1), mat)
    for i in range(F - 1):
        for j in range(C - 1):
            nm = uni(sum(np.asarray(malla[a][b][1], float) for a, b in ((i, j), (i, j + 1), (i + 1, j + 1), (i + 1, j)))); u, v = (i + .5)/(F - 1), (j + .5)/(C - 1)
            quad((A[i][j], A[i][j + 1], A[i + 1][j + 1], A[i + 1][j]), u, v, nm); quad((B[i][j], B[i][j + 1], B[i + 1][j + 1], B[i + 1][j]), u, v, -nm)
    for i in range(F - 1):
        for j, s in ((0, 1), (C - 1, -1)):
            w = A[i][j] - A[i][j + s]; quad((A[i][j], A[i + 1][j], B[i + 1][j], B[i][j]), (i + .5)/(F - 1), j/(C - 1), w)
    for j in range(C - 1):
        for i, s in ((0, 1), (F - 1, -1)):
            w = A[i][j] - A[i + s][j]; quad((A[i][j], A[i][j + 1], B[i][j + 1], B[i][j]), i/(F - 1), (j + .5)/(C - 1), w)


def costura(m, pares, largo, ancho, col, mat='Pelo'):
    """Puntadas: pares = [(punto, normal, dirección)]."""
    for p, n, d in pares:
        d = uni(np.asarray(d, float) - np.asarray(n, float)*np.dot(d, n)); s = np.cross(n, d); m.caja(np.asarray(p, float) + np.asarray(n, float)*ancho*.45, s, n, d, (ancho, ancho*.7, largo), col, mat, b=.45, jit=.02)


# ------------------------------------------------------------------------------ cuerpo
#         y     z     lado  adelante atrás
TRONCO = [(.55, .000, .180, .180, .180), (.60, .000, .262, .272, .235), (.70, .010, .292, .312, .252), (.80, .020, .276, .286, .244), (.90, .035, .242, .236, .226), (1.00, .052, .200, .186, .190), (1.08, .066, .152, .142, .148), (1.15, .080, .110, .105, .110)]
CADERA = [(.355, -.020, .120, .110, .120), (.400, -.020, .215, .205, .205), (.480, -.012, .278, .276, .248), (.560, .000, .300, .306, .262), (.620, .004, .300, .312, .262), (.660, .006, .286, .298, .250)]

def anillo_y(q, k=1.0, n=14, p=2.3): return ovalo((0, q[0], q[1]), X, Z, q[2]*k, q[3]*k, q[4]*k, n=n, p=p, fase=.5)

def color_tronco(u, k, c, n):
    if n[2] > .30 and abs(c[0]) < .185 - max(0, c[1] - .85)*.35: return mz(C1, C0, min(1, max(0, (c[1] - .55)/.45)))
    return mz(G2, G3, min(1, max(0, .35 - n[2]*.7)))

def cuerpo(m):
    m.pieza('Raton_Ladron', (0, 0, 0))
    m.pieza('Cadera', (0, .52, -.01), 'Raton_Ladron')
    m.loft([anillo_y(q) for q in CADERA], lambda u, k, c, n: mz(P1, P2, .3 + .5*(k % 2)) if n[1] > -.5 else P3)
    m.pieza('Torso', (0, .66, -.01), 'Cadera'); m.pieza('Pecho', (0, .82, .02), 'Torso')          # el pecho respira solo, sin mover los brazos
    m.loft([anillo_y(q) for q in TRONCO], color_tronco)
    # pelo del pecho y del lomo, en filas
    for y, xs, L in ((.80, (.055, .150), .17), (.90, (0, .105), .16), (.99, (.055,), .15)):
        for x in xs:
            for sg in ((1, -1) if x else (1,)):
                q = m.pegar(['Pecho'], [(sg*x, y, 1.0)], [(0, 0, -1)])[0]
                m.mechon(q[0] + V(0, .055, -.022), (sg*x*1.6, -1, .42), L*1.10, .058, .036, C2, C0, arriba=q[1], dobla=(0, 0, -.30), quilla=.3, jit_p=.05)
    for y, gs, L in ((.98, (150, 180, 210), .20), (.88, (118, 135, 165, 195, 225, 242), .20), (.76, (105, 125, 235, 255), .18)):
        for g in gs:
            a = math.radians(g); o = V(math.sin(a), 0, math.cos(a)); q = m.pegar(['Pecho'], [V(0, y, 0) + o], [-o])[0]
            if q: m.mechon(q[0] + V(0, .04, 0) - o*.012, uni(o*.34 - Y), L, .066, .034, G3, G2, arriba=q[1], dobla=-o*.20, quilla=.3)


def cinturon(m):
    """El collar del gato: cuero rojo con tachas de oro, hebilla y el cascabel colgando adelante."""
    m.en('Cadera'); n = 22; malla = []
    for y, k in ((.612, 1.045), (.640, 1.072), (.668, 1.072), (.694, 1.045)):
        q = ovalo((0, y, .006), X, Z, .300*k, .314*k, .264*k, n=n, p=2.3); malla.append([(p, uni(V(p[0], 0, p[2]))) for p in list(q) + [q[0]]])
    tela(m, malla, .022, lambda u, v, c, nn: K1 if abs(u - .5) < .3 else K2)
    q = ovalo((0, .653, .006), X, Z, .300*1.072 + .022, .314*1.072 + .022, .264*1.072 + .022, n=22, p=2.3)
    for i, p in enumerate(q):
        o = uni(V(p[0], 0, p[2]))
        if i % 2 == 0 and o[2] < .93: m.gema(p, o, .019, .017, O0, 'Metal', n=6, h2=.004)
    # hebilla al costado
    g = math.radians(-52); o = V(math.sin(g), 0, math.cos(g)); c = m.pegar(['Cadera'], [V(0, .653, 0) + o], [-o])[0][0]; s = np.cross(Y, o)
    for d, h in ((s*.062, (.014, .062, .016)), (-s*.062, (.014, .062, .016)), (Y*.052, (.075, .014, .016)), (-Y*.052, (.075, .014, .016))): m.caja(c + d + o*.012, s, Y, o, h, O1, 'Metal', b=.4)
    m.caja(c + o*.022, s, Y, o, (.052, .010, .010), O0, 'Metal', b=.4)
    # cascabel
    c = V(.02, .560, .372); m.pieza('Cascabel', c + V(0, .080, -.012), 'Cadera')
    aro(m, c + V(0, .092, -.010), X, .026, .010, O1, n=8, n2=5)
    bola(m, c, (.092, .088, .092), lambda u, k, cc, nn: O0 if nn[1] > .25 else (O1 if nn[1] > -.35 else O2), 'Metal', n=12, filas=(-.98, -.80, -.42, .0, .42, .80, .98))
    aro(m, c - V(0, .004, 0), Y, .092, .013, O1, n=14, n2=5)
    m.caja(c - V(0, .055, 0) + Z*.050, X, uni(V(0, .6, .8)), uni(V(0, -.8, .6)), (.012, .030, .040), OSC, 'Pelo', b=.4); m.caja(c - V(0, .055, 0) - Z*.0, Z, X, -Y, (.062, .011, .034), OSC, 'Pelo', b=.4)
    bola(m, c - V(0, .070, 0) + Z*.02, .020, O3, 'Metal', n=6, filas=(-.9, 0, .9))


# ------------------------------------------------------------------------------ cabeza
HC = V(0, 1.360, .130)
def h_(x, y, z): return HC + V(x, y, z)
#         z      y     lado  arriba abajo
CRANEO = [(-.375, .020, .080, .075, .075), (-.330, .020, .195, .170, .170), (-.225, .020, .300, .258, .245), (-.070, .012, .356, .302, .272), (.080, .000, .356, .298, .262), (.200, -.020, .316, .262, .235), (.300, -.048, .252, .208, .190),
          (.395, -.076, .186, .156, .142), (.490, -.098, .136, .114, .104), (.575, -.110, .100, .084, .074), (.635, -.114, .062, .054, .046)]

def color_cabeza(u, k, c, n):
    q = c - HC; az = abs(math.degrees(math.atan2(n[0], n[1] + 1e-9)))              # 0 arriba, 90 al costado
    if n[1] < -.45: return C1
    if q[2] > .24:                                               # hocico: lomo gris que se afina hacia la nariz, costados crema
        w = 46 - 62*(q[2] - .24); return mz(G2, G1, min(1, (q[2] - .24)/.3)) if az < w else mz(C1, C0, min(1, max(0, (q[2] - .24)/.22)))
    if n[1] > .45: return mz(G2, G3, min(1, max(0, .2 - q[2])*2))
    return mz(G1, G2, min(1, max(0, .5 - q[2]*2.0)))

def cabeza(m):
    m.pieza('Cuello', (0, 1.08, .055), 'Torso')
    m.loft([ovalo((0, 1.02, .045), X, Z, .150, .140, n=10, fase=.5), ovalo((0, 1.12, .070), X, Z, .140, .135, n=10, fase=.5), ovalo((0, 1.22, .095), X, Z, .150, .145, n=10, fase=.5)], G3)
    m.pieza('Cabeza', (0, 1.175, .085), 'Cuello')
    m.loft([ovalo(h_(0, y, z), X, Y, a, b, c, n=16, p=2.2, fase=.5) for z, y, a, b, c in CRANEO], color_cabeza)
    # mejillas llenas, claras, con mechones hacia atrás
    for sg in (1, -1):
        m.loft([ovalo(h_(sg*x, y, z), X, Y, a, b, n=10, p=2.2, fase=.5) for z, x, y, a, b in ((-.02, .235, -.105, .060, .070), (.05, .238, -.118, .112, .116), (.16, .214, -.130, .134, .122), (.27, .165, -.142, .118, .098), (.36, .118, -.146, .084, .070), (.43, .085, -.146, .040, .036))],
               lambda u, k, c, n: mz(G0, C0, u) if n[1] > -.4 else C1)
        for (x, y, z), d, L, w in (((.325, -.020, -.02), (1, .22, -.62), .22, .060), ((.335, -.085, .02), (1, -.02, -.52), .27, .068), ((.325, -.155, .03), (1, -.34, -.42), .27, .066), ((.280, -.215, .04), (.80, -.75, -.32), .22, .058), ((.300, -.115, .10), (1, -.18, -.30), .20, .054)):
            m.mechon(h_(sg*(x - .055), y, z), (sg*d[0], d[1], d[2]), L, w, w*.55, G1, G0, arriba=(sg*.3, .5, .8), dobla=(0, -.16, -.12), quilla=.5)
    # almohadillas de los bigotes: dos cachetitos adelante, debajo de la nariz
    for sg in (1, -1):
        m.loft([ovalo(h_(sg*x, y, z), X, Y, a, b, n=10, p=2.2, fase=.5) for z, x, y, a, b in ((.360, .062, -.112, .052, .048), (.410, .070, -.122, .080, .070), (.480, .064, -.130, .078, .068), (.545, .050, -.134, .062, .054), (.590, .040, -.134, .036, .032))], lambda u, k, c, n: mz(C0, G0, .25) if n[1] > .5 else (C0 if n[1] > -.4 else C1), jit=.03)
        q = m.pegar(['Cabeza'], [h_(sg*.62, -.075, .62)], [V(-sg*.62, .0, -.50)])[0]; p, n = q; d = uni(V(sg*.2, .15, -1) - n*np.dot(V(sg*.2, .15, -1), n)); t = np.cross(n, d)          # rubor
        m.loft([np.array([p + (d*math.cos(g)*.060 + t*math.sin(g)*.040)*f + n*z for g in (2*math.pi*(k + .5)/10 for k in range(10))]) for f, z in ((1.0, -.012), (1.0, .003), (.62, .008))], [mz(R1, C0, .35), R1], jit=.02)
    # copete
    for x, y, z, d, L, w in ((0, .285, .02, (0, 1, .10), .23, .058), (.055, .280, -.03, (.30, 1, -.12), .20, .052), (-.055, .280, -.03, (-.34, 1, -.10), .19, .052), (.02, .285, .09, (.12, .85, .55), .17, .046), (-.03, .270, -.11, (-.10, .9, -.55), .20, .056), (.06, .262, -.14, (.3, .8, -.65), .17, .052)):
        m.mechon(h_(x, y - .035, z), d, L, w, w*.6, G3, G1, arriba=(0, .2, 1), dobla=(0, 0, -.42), quilla=.6)
    # nuca
    for x, y, z, L in ((0, .10, -.33, .20), (.13, .06, -.31, .19), (-.13, .06, -.31, .19), (.07, -.06, -.34, .20), (-.07, -.06, -.34, .20), (.20, -.07, -.27, .18), (-.20, -.07, -.27, .18)):
        m.mechon(h_(x, y + .03, z + .02), (x*1.2, -.70, -1), L, .066, .036, G3, G2, arriba=(x, .5, -1), dobla=(0, -.35, .10), quilla=.4)
    # comisura de la boca: una sonrisa torcida hacia +x
    for sg, sube in ((1, .050), (-1, .018)):
        cl = [(i/4, V(sg*x, y, z)) for i, (x, y, z) in enumerate(((.095, -.200, .430), (.140, -.196, .360), (.185, -.180 + sube*.3, .290), (.225, -.150 + sube*.8, .225), (.250, -.112 + sube*1.25, .170)))]; o = uni(V(sg*.92, -.18, .50))
        m.trazo(m.pegar(['Cabeza'], [HC + curva(cl, u) + o*.4 for u in np.linspace(0, 1, 16)], [-o]*16), .0095, .0075, R4, 'Pelo', lambda u: .35 + .75*math.sin(math.pi*min(1, u*1.05))**.7)
    dientes(m); mandibula(m); nariz(m)

def dientes(m):
    m.en('Cabeza')
    m.loft([ovalo(h_(0, -.170, z), X, Y, a, b, n=8, fase=.5) for z, a, b in ((.40, .090, .030), (.50, .080, .034), (.585, .052, .028))], BOCA)
    for sg in (1, -1):
        c = h_(sg*.0270, -.212, .580); m.loft([biselada(c + V(0, .060, -.020), X, Z, .025, .020, .4), biselada(c + V(0, .010, -.002), X, Z, .0265, .020, .4), biselada(c + V(0, -.034, .005), X, Z, .0255, .017, .4), biselada(c + V(sg*.001, -.050, .003), X, Z, .020, .011, .4)], [H0, H0, H1] if sg < 0 else [O0, O0, O1], 'Pelo' if sg < 0 else 'Metal', jit=.01, jit_p=.01)

def mandibula(m):
    m.pieza('Mandibula', h_(0, -.150, .100), 'Cabeza')
    m.loft([ovalo(h_(0, y, z), X, Y, a, b, c, n=10, p=2.3, fase=.5) for z, y, a, b, c in ((.04, -.215, .120, .030, .040), (.14, -.225, .150, .034, .060), (.28, -.232, .126, .030, .058), (.40, -.236, .090, .026, .048), (.49, -.236, .058, .022, .036), (.535, -.232, .026, .014, .018))],
           lambda u, k, c, n: BOCA if n[1] > .7 else mz(C2, C0, u))
    m.loft([ovalo(h_(0, y, z), X, Y, a, .012, n=8, fase=.5) for z, y, a in ((.20, -.200, .050), (.34, -.200, .050), (.45, -.202, .036), (.50, -.206, .016))], LENGUA)
    for x, L in ((0, .13), (.045, .11), (-.045, .11)): m.mechon(h_(x, -.262, .44 - abs(x)), (x*2, -1, .30), L, .032, .020, C1, C0, arriba=(0, .2, 1), dobla=(0, 0, -.5), quilla=.5)     # barbita

def nariz(m):
    c = h_(0, -.088, .660); m.pieza('Nariz', h_(0, -.095, .600), 'Cabeza')
    m.loft([ovalo(c + V(0, y, z), X, Y, a, b, d, n=10, p=2.3, fase=.5) for z, y, a, b, d in ((-.055, -.006, .044, .040, .036), (-.022, .0, .066, .056, .048), (.018, .003, .064, .053, .044), (.046, .006, .040, .034, .028))], lambda u, k, cc, n: R0 if n[1] > .45 else (R1 if n[1] > -.2 else R2))
    for sg in (1, -1): m.caja(c + V(sg*.024, -.014, .040), X, Y, uni(V(sg*.35, -.1, 1)), (.0095, .012, .012), R4, 'Pelo', b=.4)
    m.gema(c + V(-.018, .034, .030), uni(V(-.2, .7, .7)), .012, .006, H0, 'Brillo', n=5)
    for sg in (1, -1):
        m.pieza('Bigote' + ('D' if sg > 0 else 'I'), h_(sg*.095, -.105, .500), 'Cabeza')
        for dy, dz, L, g in ((.022, .000, .44, .30), (.000, .012, .48, .02), (-.022, .000, .42, -.26)):
            b = h_(sg*.092, -.108 + dy, .500 + dz); d = uni(V(sg, g, .18)); m.tubo([b, b + d*L*.35 + V(0, .008, .010), b + d*L*.70 + V(0, -.004, -.004), b + d*L + V(0, -.045, -.040)], [.0075, .0062, .0042, 0], [H1, H0], n=4, jit=.01, jit_p=.01)
        m.en('Cabeza')
        for dy, dz in ((.022, .0), (.000, .014), (-.022, .0)): m.gema(h_(sg*.100, -.110 + dy, .497 + dz), uni(V(sg, 0, .4)), .0095, .006, G4, 'Pelo', n=5)


# ------------------------------------------------------------------------------ orejas
def oreja(m, sg):
    """Oreja enorme en forma de plato: adentro rosada y honda, afuera de pelo. La de -x está mordida; la de +x lleva el aro."""
    l = 'D' if sg > 0 else 'I'; base = h_(sg*.205, .215, -.070); m.pieza('Oreja' + l, base, 'Cabeza')
    U = uni(V(sg*.62, 1, -.12)); N = V(sg*.30, .10, 1); N = uni(N - U*np.dot(N, U)); W = np.cross(U, N)*sg                       # W hacia afuera
    C = base + U*.285; nA = 18
    def radio(a):                                                 # a: 0 = arriba (U), 90 = afuera (W)
        c = math.cos(a); r = .330 if c > 0 else mz(.330, .285, -c); r *= 1 + .05*math.sin(a)*(c > -.3)
        return r
    anch = lambda a: .300*(1 - .30*max(0, -math.cos(a))**1.6)
    def pt(a, f, prof=0.0, sep=0.0):
        r = radio(a)
        if sg < 0:                                               # mordida en el borde de afuera, arriba
            for a0, w0, h0 in ((math.radians(52), .20, .24), (math.radians(74), .14, .13)):
                q = abs(a - a0)/w0
                if q < 1: r *= 1 - h0*(1 - q)*f**3
        return C + U*math.cos(a)*r*f + W*math.sin(a)*anch(a)/.300*r*.915*f - N*(prof*(1 - f*f) + sep)
    A = [2*math.pi*k/nA for k in range(nA)]
    if sg < 0: A = sorted(A + [math.radians(q) for q in (46, 52, 58, 68, 74)])
    nA = len(A)
    def capa(fs, prof, sep, col, dentro):
        for i in range(len(fs) - 1):
            for k in range(nA):
                a, b = A[k], A[(k + 1) % nA] + (2*math.pi if k == nA - 1 else 0); q = [pt(a, fs[i], prof, sep), pt(b, fs[i], prof, sep), pt(b, fs[i + 1], prof, sep), pt(a, fs[i + 1], prof, sep)]
                if fs[i] == 0: q = q[1:]
                q = np.array(q)
                for t in ((0, 1, 2), (0, 2, 3)) if len(q) == 4 else ((0, 1, 2),):
                    T = q[list(t)]; n = np.cross(T[1] - T[0], T[2] - T[0]); s = np.linalg.norm(n)
                    if s < 1e-9: continue
                    n /= s
                    if (np.dot(n, N) > 0) != dentro: T, n = T[::-1], -n
                    c = col((fs[i] + fs[i + 1])/2, (a + b)/2, n); m.cara(T, n, np.clip(c*(1 + m.az.uniform(-.045, .045)), 0, 1), 'Pelo')
    capa((0, .22, .42, .60, .75, .86), .115, .0, lambda f, a, n: mz(mz(R2, R3, .35), mz(R1, R0, .35), min(1, max(0, f*1.05 + .22*math.cos(a) - .12 + .05*math.sin(5*a)))), True)
    capa((0, .40, .74, 1.0), .150, .055, lambda f, a, n: mz(G3, G2, f), False)
    # reborde de pelo, más claro
    for k in range(nA):
        a, b = A[k], A[(k + 1) % nA] + (2*math.pi if k == nA - 1 else 0)
        aros = [(pt(a, .86, .115, 0), pt(b, .86, .115, 0)), (pt(a, .90, .0, -.022), pt(b, .90, .0, -.022)), (pt(a, 1.0, .0, -.004), pt(b, 1.0, .0, -.004)), (pt(a, 1.0, .0, .055), pt(b, 1.0, .0, .055))]
        for i, (p, q) in enumerate(zip(aros[:-1], aros[1:])):
            T = np.array([p[0], p[1], q[1], q[0]]); n = np.cross(T[1] - T[0], T[2] - T[0]) + np.cross(T[2] - T[0], T[3] - T[0]); s = np.linalg.norm(n)
            if s < 1e-9: continue
            n /= s; o = uni(T.mean(0) - C); ref = (N*.4 - o, N, o)[i]
            if np.dot(n, ref) < 0: T, n = T[::-1], -n
            m.cara(T, n, np.clip((G1, G0, G1)[i]*(1 + m.az.uniform(-.05, .05)), 0, 1), 'Pelo')
    # venas que nacen en la raíz y se abren
    def en_oreja(x, y):                                           # x afuera, y arriba, en fracción del borde
        rr = math.hypot(x, y); a = math.atan2(x, y) % (2*math.pi); return pt(a, rr, .115, -.004), uni(N - (U*y + W*x)*.5)
    for P in (((.02, -.72), (.05, -.30), (.02, .12), (-.06, .56)), ((.05, -.30), (.24, .02), (.40, .38)), ((.02, .12), (-.22, .30), (-.40, .52)), ((.03, -.50), (.34, -.30), (.62, -.08)), ((.03, -.50), (-.26, -.30), (-.54, -.04)), ((.24, .02), (.46, .08), (.66, .24))):
        L = [curva([(i/(len(P) - 1), V(*q, 0)) for i, q in enumerate(P)], u) for u in np.linspace(0, 1, 9)]; m.trazo([en_oreja(q[0], q[1]) for q in L], .0105, .0045, mz(R2, R3, .45), 'Pelo', lambda u: 1.05 - .85*u)
    # pelusa en la raíz
    for x, d, L in ((-.05, -.25, .20), (.03, .05, .24), (.10, .35, .20)):
        m.mechon(base + U*.03 + W*x + N*.045, U + W*d*.6 + N*.22, L, .042, .026, C1, C0, arriba=N, dobla=-N*.10, quilla=.4)
    for x, d in ((-.07, -.4), (.02, 0), (.10, .5)): m.mechon(base - N*.06 + W*x - U*.02, U*.55 + W*d - N*.75, .19, .058, .034, G3, G2, arriba=-N, dobla=-Y*.3, quilla=.4)
    if sg > 0:                                                    # aro de oro
        a = math.radians(118); p = pt(a, .94); m.pieza('Aro', p, 'OrejaD'); aro(m, p + uni(W*.4 - Y)*.052, uni(N + W*.6), .056, .0125, O0, n=12, n2=6)
    return C, U, N, W


# ------------------------------------------------------------------------------ antifaz y ojos
TC = V(0, .030, .050)                                             # centro desde donde se proyecta el antifaz
def dir_cara(az, el): a, e = math.radians(az), math.radians(el); return V(math.sin(a)*math.cos(e), math.sin(e), math.cos(a)*math.cos(e))
def en_cara(m, az, el):
    d = dir_cara(az, el); return m.pegar(['Cabeza'], [HC + TC + d*1.4], [-d])[0]

EJE_OJO = {}
def antifaz(m):
    m.en('Cabeza')
    arr = [(0, 47), (14, 46), (30, 45), (48, 42), (66, 33), (90, 22), (130, 12), (180, 8)]; aba = [(0, 23), (12, 19), (24, 2), (38, -9), (56, -9), (74, -2), (90, -3), (130, -6), (180, -8)]
    az = [0, 7, 14, 22, 30, 39, 48, 57, 66, 78, 90, 108, 128, 150, 180]; az = [-q for q in az[:0:-1]] + az
    filas = []
    for t in (0, .34, .67, 1):
        f = []
        for a in az:
            u, d = curva(arr, abs(a)), curva(aba, abs(a)); q = en_cara(m, a, d + (u - d)*t); f.append((q[0], uni(q[1]*.4 + dir_cara(a, d + (u - d)*t)*.6)))
        filas.append(f)
    tela(m, filas, .020, lambda u, v, c, n: N0 if u > .67 and n[1] > .25 else (N1 if n[1] > -.1 else N2), jit=.06)
    # nudo atrás y dos cintas largas
    c = en_cara(m, 180, 0)[0] - Z*.030; m.pieza('Nudo', c + Z*.02, 'Cabeza')
    bola(m, c, (.046, .040, .036), N1, n=8, filas=(-.9, -.3, .4, .92))
    for sg in (1, -1): m.mechon(c + V(sg*.02, .01, -.01), (sg*1.0, .55, -.35), .15, .052, .020, N1, N0, arriba=(0, .4, -1), dobla=(0, -.2, -.1), perfil=((0, .45), (.4, 1), (.8, .95), (1, .55)))
    for sg, largo, cae in ((1, .185, .22), (-1, .170, .58)):
        l = 'D' if sg > 0 else 'I'; p = c + V(sg*.018, -.012, -.012); pa = 'Nudo'; d = uni(V(.95 if sg > 0 else .62, -cae, -.80))
        for i in range(3):
            q = p + d*largo; m.pieza(f'Cinta{l}{i}', p, pa); pa = f'Cinta{l}{i}'; s, nn = marco(d, V(sg*.25, 1, 0)); w0, w1 = (.030, .046, .054)[i], (.046, .054, .060)[i]
            if i < 2: m.loft([biselada(p - d*.012, s, nn, w0, .009, .5), biselada(mz(p, q, .5), s, nn, (w0 + w1)/2, .011, .5), biselada(q + d*.014, s, nn, w1, .009, .5)], [N1, N0], jit=.05)
            else:                                                 # punta en dos picos
                m.loft([biselada(p - d*.012, s, nn, w0, .009, .5), biselada(mz(p, q, .55), s, nn, w1, .010, .5)], [N1, K1], jit=.05)
                for e in (1, -1): m.mechon(mz(p, q, .52) + s*e*w1*.48, d + s*e*.16, largo*.62, w1*.52, .010, K1, K0, arriba=nn, perfil=((0, 1), (.4, .8), (1, 0)), quilla=1)
            p = q; d = uni(d + V(.10, -.16 if sg > 0 else -.34, .02))

def ojo(m, sg):
    """El ojo es una esfera que asoma del antifaz: la pupila gira adentro y el párpado baja como una persiana."""
    l = 'D' if sg > 0 else 'I'; p, nn = en_cara(m, sg*33, 15); n = uni(V(sg*.40, .10, 1)); R = .200; c = p + n*.012 - n*(R - .034); s = uni(np.cross(Y, n)); u = np.cross(n, s); EJE_OJO[l] = (c, n, s, u, R)
    def tapa(ang, r, col, mat, off=(0, 0), ex=1.0, ey=1.0, n_=12, anillos=(1, .66, .30), jit=.01, corte=None):
        """Casquete sobre la esfera: ang = medio ángulo en grados."""
        def q(f):
            out = []
            for k in range(n_):
                a = 2*math.pi*(k + .5)/n_; x, y = math.cos(a)*ex*ang*f + off[0], math.sin(a)*ey*ang*f + off[1]
                if corte: x, y = corte(x, y)
                x, y = math.radians(x), math.radians(y); out.append(c + (n*math.cos(x)*math.cos(y) + s*math.sin(x)*math.cos(y) + u*math.sin(y))*r)
            return np.array(out)
        m.loft([q(f) for f in anillos], col, mat, (False, True), jit, .0)
    m.pieza('Ojo' + l, c, 'Cabeza')
    def almendra(x, y):                                           # filo de arriba inclinado hacia la nariz: mirada pícara
        k = x*sg; return x, min(y, 31 + k*.22)
    tapa(34.5, R + .006, N3, 'Pelo', ex=1.0, ey=1.12, n_=16, anillos=(1, .9), corte=lambda x, y: (x, min(y, 34 + x*sg*.22)))
    tapa(32, R + .010, H0, 'Ojo', ex=.98, ey=1.12, n_=16, corte=almendra)
    m.pieza('Pupila' + l, c, 'Cabeza'); off = (-sg*4.5, -1)
    tapa(23.0, R + .014, L2, 'Pelo', off, ex=.94, ey=1.06, n_=16, anillos=(1, .8)); tapa(21.0, R + .0165, O1, 'Iris', off, ex=.94, ey=1.06, n_=16, anillos=(1, .72)); tapa(16.5, R + .019, rgb('#ffe98a'), 'Iris', (off[0], off[1] - 5.5), ex=.98, ey=.86, n_=14, anillos=(1, .72))
    tapa(12.6, R + .0225, N3, 'Pelo', off, ex=.90, ey=1.18, n_=14, anillos=(1, .6)); tapa(5.6, R + .0265, H0, 'Brillo', (off[0] + 7.0, off[1] + 9.5), n_=8, anillos=(1, .5)); tapa(2.7, R + .0265, H0, 'Brillo', (off[0] - 6.5, off[1] - 9.0), n_=6, anillos=(1, .5))
    # párpado: casquete del color del antifaz, abierto arriba; al girar tapa el ojo
    m.pieza('Parpado' + l, c, 'Cabeza'); rr = R + .029; filas = []
    for e, k0 in ((30, 1.012), (34.5, 1.012), (41, 1), (53, 1), (66, .990), (80, .970), (97, .940), (110, .84), (126, .56)):
        f = []
        for x, k1 in ((-54, .74), (-46, .93), (-38, 1), (-28, 1), (-19, 1), (-9.5, 1), (0, 1), (9.5, 1), (19, 1), (28, 1), (38, 1), (46, .93), (54, .74)):
            xx = math.radians(x); y = math.radians(e + (x*sg*.20 if e < 40 else x*sg*.10 if e == 41 else 0) + 3*(abs(x)/41)*(e < 40))
            d = s*math.sin(xx) + (n*math.cos(y) + u*math.sin(y))*math.cos(xx); f.append((c + d*rr*k0*k1, d))          # visera: gira sobre el eje de los costados sin angostarse
        filas.append(f)
    tela(m, filas, .008, lambda uu, v, cc, nor: rgb('#a79bdb') if uu < .13 and abs(v - .5) < .40 else (N0 if uu < .27 else N1), jit=.05)


def equis(m, sg):
    """Ojo en equis (se muestra solo cuando lo derrotan)."""
    l = 'D' if sg > 0 else 'I'; c, n, s, u, R = EJE_OJO[l]; p = c + n*(R + .040); m.pieza('Equis' + l, p, 'Cabeza', .002)
    for a in (1, -1): d = uni(s + u*a); m.caja(p, np.cross(d, n), n, d, (.019, .012, .098), H0, 'Ojo', b=.5, jit=0)
    m.pieza('Feliz' + l, p, 'Cabeza', .002); q = []               # ojo cerrado de contento: ^
    for x, y in ((-23, -9), (-17, 0), (-9, 7), (0, 10), (9, 7), (17, 0), (23, -9)): a, b = math.radians(x), math.radians(y); q.append(c + (s*math.sin(a) + (n*math.cos(b) + u*math.sin(b))*math.cos(a))*(R + .040))
    m.tubo(q, [.008, .0145, .0175, .0185, .0175, .0145, .008], H0, 'Ojo', n=6, jit=0)

def ceja(m, sg):
    """Ceja de pelo por encima del antifaz: es la que hace los gestos."""
    l = 'D' if sg > 0 else 'I'; p, nn = en_cara(m, sg*34, 49); m.pieza('Ceja' + l, p, 'Cabeza')
    P = [en_cara(m, sg*a, e) for a, e in ((14, 47), (24, 51), (34, 52.5), (46, 50), (58, 44))]
    for (q0, n0), (q1, n1), w in zip(P[:-1], P[1:], (.034, .038, .034, .028)):
        d = uni(q1 - q0); m.mechon(q0 + n0*.012 - d*.02, d + n0*.10, np.linalg.norm(q1 - q0)*1.75, w, .026, G4, G3, arriba=n0, dobla=-n0*.05, quilla=.3, perfil=((0, .7), (.35, 1), (.75, .7), (1, 0)))


# ------------------------------------------------------------------------------ brazos
HOMBRO, CODO, MUNECA = V(.215, 1.030, .045), V(.362, .822, -.020), V(.425, .655, .150)
EJES_MANO = {}; EJES_BOTIN = {}

def pelo_por(a, b, c0, c1):
    """Degradado a lo largo con el lado de abajo más oscuro."""
    return lambda u, k, c, n: mz(mz(c0, c1, u), G4, .30*max(0, -n[1]))

def brazo(m, sg):
    l = 'D' if sg > 0 else 'I'; H, C, W = (q*V(sg, 1, 1) for q in (HOMBRO, CODO, MUNECA))
    m.pieza('Hombro' + l, (sg*.085, 1.035, .045), 'Torso')
    m.loft([ovalo(V(sg*x, y, z), Y, Z, a, b, n=10, fase=.5) for x, y, z, a, b in ((.075, 1.030, .045, .085, .100), (.150, 1.035, .045, .105, .112), (.215, 1.028, .045, .098, .100), (.262, 1.012, .043, .068, .070), (.285, .998, .042, .030, .032))], G2)
    m.pieza('Brazo' + l, H, 'Hombro' + l); d = uni(C - H)
    m.hueso(H - d*.030, C + d*.012, [(0, .050, .052, .052), (.16, .086, .090, .088), (.45, .084, .086, .084), (.80, .068, .070, .068), (1, .050, .052, .050)], lambda u, k, c, n: mz(G2, G3, .25 + .5*max(0, -n[0]*sg)), n=10, jit=.05)
    for g, dy, L in (((-60, .02, .15), (-20, .0, .17), (20, .0, .17), (60, .02, .15)) if sg < 0 else ()) + (((0, -.055, .15), (-42, -.050, .14), (42, -.050, .14)) if sg < 0 else ((0, -.125, .12), (-46, -.120, .11), (46, -.120, .11))):
        a = math.radians(g); o = uni(V(sg*math.cos(a), .25, math.sin(a))); o = uni(o - d*np.dot(o, d)); m.mechon(H + o*.060 + d*(.030 - dy) , d + o*.36, L, .046, .028, G2, G1, arriba=o, dobla=-o*.22, quilla=.3)
    m.pieza('Antebrazo' + l, C, 'Brazo' + l); e = uni(W - C)
    m.hueso(C - e*.028, W + e*.010, [(0, .046, .050, .050), (.14, .070, .074, .072), (.42, .076, .080, .076), (.75, .060, .062, .060), (1, .046, .048, .046)], lambda u, k, c, n: mz(G2, G3, .2 + .4*max(0, -n[1])), n=10, jit=.05)
    for a, L in ((0, .15), (.9, .13), (-.9, .13)):
        o = uni(-e*.2 + V(sg*math.sin(a)*.9, -.45, -math.cos(a)*.9)); o = uni(o - e*np.dot(o, e)); m.mechon(C + o*.045 + e*.035, -e*.70 + o*.62, L, .040, .026, G3, G1, arriba=o, dobla=-Y*.25, quilla=.4)
    # muñequera: la D de cuero con tachas, la I de vendas
    S, N = marco(e, Y); L_ = np.linalg.norm(W - C)
    if sg > 0:
        q = lambda t, r: ovalo(C + e*L_*t, S, N, r, r, n=12, p=2.2, fase=.5)
        m.loft([q(.42, .074), q(.45, .088), q(.62, .084), q(.86, .069), q(.90, .056)], lambda u, k, c, n: L1 if k % 2 == 0 else mz(L1, L2, .4))
        for t, r in ((.47, .091), (.84, .073)): m.loft([q(t - .035, r - .006), q(t - .025, r + .004), q(t + .025, r + .003), q(t + .035, r - .008)], L0)
        for k in range(6):
            a = 2*math.pi*(k + .5)/6; o = S*math.cos(a) + N*math.sin(a); m.gema(C + e*L_*.655 + o*.080, o, .014, .013, O0, 'Metal', n=5, h2=.004)
    else:
        for i in range(5):
            t = .44 + .105*i; r = .0885 - .0058*i; q = lambda tt, rr, ld: np.array([p + e*ld*np.dot(uni(p - (C + e*L_*tt)), S)*.35 for p in ovalo(C + e*L_*tt, S, N, rr, rr, n=12, p=2.2, fase=.5)])
            ld = .022*(1 if i % 2 else -1); m.loft([q(t - .060, r - .006, ld), q(t - .048, r + .004, ld), q(t + .044, r + .001, ld), q(t + .058, r - .008, ld)], C1 if i % 2 else C2, jit=.03)
        o = uni(-N*.6 + S*.5); m.mechon(C + e*L_*.86 + o*.055, o + e*.2 - Y*.6, .13, .022, .008, C1, C0, arriba=S, dobla=-Y*.3, perfil=((0, .8), (.5, 1), (1, .5)))
    mano(m, sg, W, e)

def mano(m, sg, W, d):
    """Mano grande de guante sin dedos: palma, tres dedos en dos tramos y pulgar. d: hacia los dedos; n: hacia la palma; s: lado del pulgar."""
    l = 'D' if sg > 0 else 'I'; n = uni(-X*sg - d*np.dot(-X*sg, d)); s = np.cross(n, d)*sg; EJES_MANO[l] = (d, n, s)
    m.pieza('Mano' + l, W, 'Antebrazo' + l); b = lambda t, hs, hn, f=.45, cn=0: biselada(W + d*t + n*cn, s, n, hs, hn, f)
    m.loft([b(-.018, .040, .036), b(.012, .050, .041), b(.050, .064, .043), b(.082, .067, .038), b(.098, .058, .028)], lambda u, k, c, nn: (L1 if np.dot(nn, n) < .3 else L2), jit=.05)
    m.loft([b(-.022, .052, .046), b(-.010, .060, .054), b(.012, .061, .054), b(.022, .050, .044)], K1 if sg > 0 else L0)                                      # puño del guante
    m.caja(W + d*.050 - n*.046, s, n, d, (.036, .008, .026), L0, b=.6)
    for q in (-.022, 0, .022): m.gema(W + d*.086 + s*q*1.7 - n*.034, uni(-n + d*.4), .013, .012, O1, 'Metal', n=5, h2=.004)                                      # nudillos
    A = W + d*.090; m.pieza('Dedos' + l, A, 'Mano' + l); cu = math.radians(14)
    def tramo(p, a, L, r0, r1, col, tapas=(True, True)):
        dd = uni(d*math.cos(a) + n*math.sin(a)); nn = uni(np.cross(s, dd)); m.loft([ovalo(p + dd*L*t, s, nn, r0*(1 - t) + r1*t if 0 < t < 1 else (r0 if t == 0 else r1)*.86, (r0*(1 - t) + r1*t)*(.95 if 0 < t < 1 else .82), n=8, p=2.2, fase=.5) for t in (0, .22, .78, 1)], col, 'Pelo', tapas, jit=.04); return p + dd*L
    fin = []
    for q, L, r in ((.043, .052, .0235), (0, .057, .0245), (-.043, .050, .0230)):
        tramo(A + s*q - d*.012, cu*.4, .034, r*1.22, r*1.16, L1); fin.append((tramo(A + s*q, cu, L, r, r*.95, R1), r))                                            # dedal de cuero y dedo rosado
    B = A + uni(d*math.cos(cu) + n*math.sin(cu))*.053; m.pieza('Puntas' + l, B, 'Dedos' + l)
    for p, r in fin:
        e = tramo(p - d*.004, cu*2.6, .042, r*.96, r*.84, R1); dd = uni(d*math.cos(cu*2.6) + n*math.sin(cu*2.6)); m.tubo([e - dd*.012, e + dd*.012, e + dd*.034 + n*.012], [r*.62, r*.5, 0], [H1, H0], n=5, jit=.02)
    T = W + s*.048 + d*.022 + n*.012; m.pieza('Pulgar' + l, T, 'Mano' + l); td = uni(s*.62 + d*.62 + n*.42); tn = uni(np.cross(td, np.cross(n, td))); ts = np.cross(td, tn)
    q = lambda t, r: ovalo(T + td*t, ts, tn, r, r, n=8, p=2.2, fase=.5)
    m.loft([q(-.014, .022), q(.004, .029), q(.034, .028), q(.040, .022)], L1); m.loft([q(.030, .022), q(.045, .0235), q(.076, .022), q(.088, .015)], R1); m.tubo([T + td*.080, T + td*.100, T + td*.120 + d*.008], [.014, .011, 0], [H1, H0], n=5, jit=.02)


# ------------------------------------------------------------------------------ daga: hoja de hueso que sale de la boca de un pescado
def daga(m):
    d, n, s = EJES_MANO['D']; W = MUNECA; g = W + d*.082 + n*.048; a = uni(s*.86 + d*.52); b = uni(d - a*np.dot(d, a)); t = np.cross(a, b); EJES_BOTIN['Daga'] = (a, t); m.pieza('Daga', g, 'ManoD')
    P = lambda u, v=0, w=0: g + a*u + b*v + t*w
    # mango: cuerdas de cuero sobre madera y pomo con argolla
    for i in range(8):
        u = -.086 + .0205*i; q = lambda uu, r: ovalo(P(uu), b, t, r*1.12, r, n=8, p=2.2, fase=.5); m.loft([q(u - .003, .017), q(u + .004, .0215), q(u + .016, .0210), q(u + .0225, .017)], K1 if i % 2 == 0 else K2, jit=.04)
    m.gema(P(-.100), a, .029, .022, O1, 'Metal', n=6, h2=.022); aro(m, P(-.132), t, .015, .0055, O0, n=8, n2=5)
    for v, L in ((.5, .12), (-.4, .10)): m.mechon(P(-.142), -a + b*v*.6, L, .012, .005, K1, K0, arriba=t, dobla=-Y*.35, perfil=((0, .6), (.5, 1), (1, .3)))
    # cráneo del pescado (la guarda)
    sec = lambda u, hb, ht, v=0: ovalo(P(u, v), b, t, hb, ht, n=10, p=2.1, fase=.5)
    m.loft([sec(.070, .026, .021), sec(.086, .056, .034, .002), sec(.118, .068, .040, .004), sec(.152, .066, .038, .004), sec(.186, .054, .031, .002), sec(.208, .040, .024)], lambda u, k, c, nn: mz(H1, H0, u) if abs(np.dot(nn, t)) < .8 else H0, jit=.03)
    for sg in (1, -1):
        m.gema(P(.142, .020, sg*.0345), t*sg, .0215, .006, OSC, 'Pelo', n=7, h2=.004); m.gema(P(.142, .020, sg*.0385), t*sg, .0075, .005, LUZ, 'Farol', n=5, h2=.002)          # cuenca con una chispa
        for i, (u, v) in enumerate(((.092, .038), (.092, .012), (.093, -.014))): m.mechon(P(u + .012, v, sg*.034), -a + t*sg*.35 + b*(.5 - i*.5), .058, .014, .007, H1, H0, arriba=t*sg, quilla=.4)          # agalla
        for i, v in enumerate((.036, .018, -.018, -.034)): m.mechon(P(.196, v, sg*.017), a + t*sg*.10, .034 - .006*(abs(v) > .03), .0085, .0085, H0, H0, arriba=t*sg, quilla=1, perfil=((0, 1), (1, 0)))          # dientes
    m.mechon(P(.080, -.058), -a*.6 - b, .080, .016, .010, H2, H0, arriba=t, quilla=1, perfil=((0, 1), (.4, .8), (1, 0))); m.mechon(P(.088, .064), -a*.8 + b, .085, .018, .010, H2, H0, arriba=t, quilla=1, perfil=((0, 1), (.4, .8), (1, 0)))
    # hoja: filo por el lado +b, espinas por el lomo
    H = []
    for u, w0, w1, g_ in ((.196, -.026, .026, .013), (.225, -.029, .034, .014), (.290, -.026, .042, .0135), (.370, -.022, .043, .012), (.450, -.012, .038, .010), (.520, .004, .031, .0075), (.575, .020, .025, .003)):
        cv = .020*((u - .2)/.38)**2; e0, e1 = w0 + cv, w1 + cv; mm = mz(e0, e1, .42); H.append(np.array([P(u, e1), P(u, mm, g_), P(u, e0, .0045), P(u, e0, -.0045), P(u, mm, -g_)]))
    m.loft(H, lambda u, k, c, nn: H0 if k in (0, 4) else (H1 if k in (1, 3) else H2), jit=.03, jit_p=.01)
    for i, (u, L) in enumerate(((.240, .082), (.300, .076), (.360, .064), (.415, .050), (.465, .036))): m.mechon(P(u, -.016 + .010*(i > 2)), -b + a*.62, L, .0125, .0095, H2, H0, arriba=t, dobla=a*.45, quilla=1, perfil=((0, 1), (.35, .82), (1, 0)))
    for i in range(4): m.gema(P(.262 + .062*i, .006, 0), t, .0085, .0165 - .001*i, H2, 'Pelo', n=5)          # vértebras


# ------------------------------------------------------------------------------ piernas
INGLE, RODILLA, TOBILLO = V(.155, .480, -.005), V(.205, .305, .090), V(.200, .108, -.030)

def pierna(m, sg):
    l = 'D' if sg > 0 else 'I'; H, R, K = (q*V(sg, 1, 1) for q in (INGLE, RODILLA, TOBILLO)); d, e = uni(R - H), uni(K - R)
    m.pieza('Muslo' + l, H, 'Cadera')
    m.hueso(H - d*.045, R + d*.020, [(0, .070, .085, .085), (.18, .128, .142, .140), (.50, .138, .148, .144), (.80, .128, .134, .128), (1, .085, .090, .085)], lambda u, k, c, n: mz(P1, P2, .25 + .5*max(0, -n[1]) + .15*(k % 2)), n=12, jit=.05)
    if sg < 0:                                                    # parche del muslo
        parche_en(m, 'MusloI', mz(H, R, .50), V(-.30, .02, 1), -d, .052, .056, rgb('#d9943a'), 7)
    m.pieza('Canilla' + l, R, 'Muslo' + l); S, N = marco(e, Z)
    m.hueso(R - e*.030, K + e*.012, [(0, .070, .078, .075), (.18, .082, .088, .084), (.45, .066, .070, .072), (.78, .046, .050, .050), (1, .040, .044, .044)], lambda u, k, c, n: mz(G2, G3, .2 + .4*u), n=10, jit=.05)
    q = lambda t, r: ovalo(R + e*t, S, N, r, r*1.03, n=12, p=2.2, fase=.5)                      # dobladillo del pantalón
    m.loft([q(-.052, .092), q(-.040, .122), q(.030, .128), q(.044, .110)], lambda u, k, c, n: mz(P1, P2, .3 + .3*(k % 2)), jit=.05); m.loft([q(.020, .118), q(.030, .141), q(.066, .139), q(.078, .112)], lambda u, k, c, n: P0 if k % 2 == 0 else mz(P0, P1, .5), jit=.05)
    for g in (150, 180, 210, 100, 260):
        a = math.radians(g); o = S*math.sin(a)*sg + N*math.cos(a); m.mechon(R + e*.080 + o*.062, e + o*.42, .115, .036, .022, G3, G1, arriba=o, dobla=-o*.2, quilla=.4)
    for i in range(3):                                            # vendas del tobillo
        t = .148 + .030*i; r = .066 - .003*i; ld = .010*(1 if i % 2 else -1); qv = lambda tt, rr: np.array([p + e*ld*np.dot(uni(p - (R + e*tt)), S) for p in ovalo(R + e*tt, S, N, rr, rr, n=10, p=2.2, fase=.5)])
        m.loft([qv(t - .017, r - .010), qv(t - .012, r), qv(t + .012, r), qv(t + .018, r - .010)], C1 if i % 2 else C2, jit=.03)
    pie(m, sg, K)

def pie(m, sg, K):
    """Pata larga de ratón: talón, empeine y cuatro dedos rosados con uña."""
    l = 'D' if sg > 0 else 'I'; x, z = K[0], K[2]; m.pieza('Pie' + l, K, 'Canilla' + l)
    m.loft([ovalo((x, y, zz), X, Y, a, b, c, n=10, p=2.4, fase=.5) for zz, y, a, b, c in ((z - .085, .050, .030, .028, .034), (z - .066, .052, .052, .046, .046), (z - .010, .062, .060, .066, .054), (z + .060, .054, .070, .050, .046), (z + .130, .044, .078, .034, .038), (z + .160, .040, .070, .024, .030))],
           lambda u, k, c, n: R2 if n[1] < -.5 else mz(R1, R0, max(0, n[1])*.6), jit=.04)
    c = V(x, .040, z + .128); m.pieza('Garra' + l, c, 'Pie' + l)
    for dx, L, r, ab in ((-.060, .080, .022, -.30), (-.021, .112, .0245, -.10), (.021, .112, .0245, .10), (.060, .080, .022, .30)):
        dr = uni(V(ab, 0, 1)); la = uni(np.cross(Y, dr)); b = V(x + dx, .034, z + .136)
        q = lambda t, y, w, h: ovalo(b + dr*t*L + Y*y, la, Y, r*w, r*h, r*h*.95, n=8, p=2.3, fase=.5)
        m.loft([q(-.20, .006, .85, .80), q(.05, .009, 1.0, 1.02), q(.45, .006, .92, .90), q(.70, .004, 1.04, 1.0), q(.95, -.002, .80, .72)], lambda u, k, cc, n: R2 if n[1] < -.5 else (R0 if n[1] > .4 else R1), jit=.04)
        t = b + dr*L*.86 + Y*.004; m.tubo([t, t + dr*.030 + Y*.006, t + dr*.062 - Y*.016], [r*.62, r*.52, 0], [H1, H0], n=5, jit=.02)


# ------------------------------------------------------------------------------ cola con el farol
COLA = [V(0, .455, -.225), V(.01, .335, -.385), V(.055, .232, -.560), V(.150, .175, -.725), V(.290, .165, -.860), V(.450, .200, -.945), V(.605, .290, -.970), V(.725, .425, -.945), V(.800, .590, -.880), V(.825, .765, -.800), V(.800, .935, -.720), V(.725, 1.075, -.655), V(.615, 1.140, -.615), V(.515, 1.105, -.590)]
# otras formas de la cola: estirada para correr, signo de pregunta en alerta, y pegada al cuerpo
FORMAS_COLA = [((0, .455, -.225), (.01, .400, -.45), (.03, .400, -.75), (.06, .500, -1.05), (.09, .700, -1.32), (.10, .950, -1.50), (.08, 1.18, -1.50), (.05, 1.32, -1.38)),
               ((0, .455, -.225), (.06, .345, -.42), (.24, .300, -.68), (.43, .400, -.90), (.50, .680, -1.00), (.47, 1.00, -.98), (.46, 1.30, -.88), (.54, 1.50, -.76), (.67, 1.52, -.66), (.75, 1.42, -.60)),
               ((0, .455, -.225), (.03, .300, -.40), (.12, .190, -.56), (.30, .140, -.66), (.52, .150, -.62), (.68, .230, -.46), (.72, .370, -.26), (.66, .500, -.12), (.56, .560, -.02), (.50, .520, .05)),
               ((0, .455, -.225), (.10, .345, -.40), (.34, .330, -.56), (.58, .500, -.58), (.70, .800, -.46), (.72, 1.10, -.28), (.70, 1.36, -.04), (.66, 1.47, .18), (.61, 1.42, .34))]
def cola(m):
    pa = 'Cadera'; nT = len(COLA) - 1; Nd = Y; rr = lambda u: mz(.066, .0205, u**.75)
    for i in range(nT):
        a, b = COLA[i], COLA[i + 1]; d = uni(b - a); S, Nd = marco(d, Nd); L = np.linalg.norm(b - a); nom = f'Cola{i}'; m.pieza(nom, a, pa); pa = nom; k = 3 if i < 10 else 2
        for j in range(k):                                        # anillos que se encajan, cada uno con su canto claro
            t0, t1 = j/k, (j + 1)/k; r0, r1 = rr((i + t0)/nT), rr((i + t1)/nT); q = lambda t, r: ovalo(mz(a, b, t), S, Nd, r, r, n=9, p=2.2, fase=.5)
            m.loft([q(t0 - .10, r0*.74), q(t0 + .04, r0*1.03), q(mz(t0, t1, .55), mz(r0, r1, .5)*1.0), q(t1 - .02, r1*.90), q(t1 + .06, r1*.74)], lambda u, kk, c, n: mz(R1, R0, max(0, n[1])) if u < .5 else mz(R2, R1, .4 + .6*max(0, n[1])), jit=.04, jit_p=.05)
        if i == nT - 1: m.tubo([b - d*.01, b + d*.045, b + d*.085 - Y*.030], [rr(1)*.95, rr(1)*.72, 0], [R1, R2], n=7)
    farol(m)

FAROL = V(.725, 1.060, -.655)
def farol(m):
    """Farolito de jaula con una luciérnaga viva adentro, colgado de la cola."""
    p = FAROL.copy(); m.pieza('Farol', p, 'Cola11'); aro(m, p - Y*.012, X*.6 + Z*.8, .036, .0075, M1, n=12, n2=5); c = p - Y*.175; q = lambda y, r, n=6: np.array([c + V(r*math.cos(a), y, r*math.sin(a)) for a in (2*math.pi*k/n for k in range(n))])
    m.loft([q(.128, .016), q(.120, .030), q(.096, .042), q(.082, .088), q(.070, .094), q(.060, .084)], lambda u, k, cc, n: M1 if k % 2 else M2, 'Metal')                               # techo
    m.loft([q(.150, .006), q(.140, .017), q(.126, .017)], O1, 'Metal')
    m.loft([q(-.066, .084), q(-.076, .094), q(-.092, .092), q(-.104, .064), q(-.112, .030)], lambda u, k, cc, n: M1 if k % 2 else M2, 'Metal')                                          # base
    for k in range(6):
        a = 2*math.pi*k/6; o = V(math.cos(a), 0, math.sin(a)); m.tubo([c + o*.082 + Y*.066, c + o*.092, c + o*.082 - Y*.072], [.0065, .0075, .0065], O2, 'Metal', n=5)
    aro(m, c, Y, .0905, .0055, O1, n=12, n2=5); m.gema(c - Y*.128, Y, .013, .018, O0, 'Metal', n=5)
    m.pieza('Luciernaga', c, 'Farol')
    bola(m, c - Y*.012, (.036, .042, .036), LUZ, 'Farol', n=8, filas=(-.95, -.5, .1, .6, .95), jit=0, jit_p=0); bola(m, c + Y*.040, (.022, .020, .022), N1, n=7, filas=(-.9, -.2, .5, .95))
    for sg in (1, -1):
        m.tubo([c + V(sg*.008, .054, .008), c + V(sg*.018, .070, .016), c + V(sg*.030, .074, .020)], [.0032, .0026, 0], N1, n=4)
        m.pieza('AlaLuz' + ('D' if sg > 0 else 'I'), c + V(sg*.012, .034, -.010), 'Luciernaga'); m.mechon(c + V(sg*.010, .034, -.012), (sg*1, .55, -.45), .070, .022, .003, rgb('#d7eeb0'), rgb('#b5d98a'), arriba=(0, .5, 1), mat='Pelo', perfil=((0, .4), (.45, 1), (.8, .8), (1, .2)), jit=0, jit_p=0)


# ------------------------------------------------------------------------------ correa, botón, ganzúas y tapa de botella
def correa(m):
    m.en('Pecho'); P = [(.120, 1.060, -.170), (.165, 1.115, -.060), (.172, 1.118, .045), (.150, 1.065, .150), (.085, .975, .240), (.000, .880, .290), (-.090, .790, .305), (-.185, .715, .270), (-.265, .665, .170), (-.300, .640, .030), (-.270, .625, -.130)]; q = []
    cl = [(i/(len(P) - 1), V(*p)) for i, p in enumerate(P)]
    for u in np.linspace(0, 1, 21):
        p = curva(cl, u); ej = V(0, min(p[1] - .02, 1.02), .02); o = uni(p - ej); h = m.pegar(['Pecho'], [ej + o*1.2], [-o])[0]; q.append((h[0], uni(h[1]*.5 + o*.5)))
    f = [[], [], [], []]
    for i, (p, n) in enumerate(q):
        d = uni(q[min(i + 1, 20)][0] - q[max(i - 1, 0)][0]); s = uni(np.cross(n, d))
        for k, w in enumerate((-.040, -.027, .027, .040)): f[k].append((p + s*w + n*.012, n))
    tela(m, f, .020, lambda u, v, c, n: L0 if abs(u - .5) > .3 else L1)
    costura(m, [(p + uni(np.cross(n, q[min(i + 1, 20)][0] - q[i - 1][0]))*w + n*.030, n, q[min(i + 1, 20)][0] - q[i - 1][0]) for i, (p, n) in enumerate(q) if 0 < i < 18 for w in (-.031, .031)], .010, .0040, C2)
    p, n = q[10]; c = p + n*.034; m.pieza('Boton', c, 'Pecho')                                          # botón de cuatro agujeros
    disco(m, c + n*.008, n, .058, .013, T1, 'Pelo', n=14, col_canto=T0); aro(m, c + n*.022, n, .043, .0075, T0, 'Pelo', n=14, n2=5); S, N = marco(n, Y)
    for a, b in ((1, 1), (1, -1), (-1, 1), (-1, -1)): m.gema(c + S*a*.0135 + N*b*.0135 + n*.021, n, .0075, .002, OSC, 'Pelo', n=5)
    for e in (S + N, S - N): m.tubo([c - uni(e)*.021 + n*.020, c + n*.031, c + uni(e)*.021 + n*.020], [.0045]*3, K0, n=4)
    m.en('Pecho')
    for i, dx, L, col in ((13, .010, .20, M0), (14, -.004, .17, M1)):                                    # aguja y ganzúa metidas en la correa
        p, n = q[i]; d = uni(V(.34 + dx*6, 1, .10) - n*np.dot(V(.34 + dx*6, 1, .10), n)); b = p + n*.040; m.tubo([b - d*L*.62, b - d*L*.40, b + d*L*.44], [0, .0085, .0085], col, 'Metal', n=5)
        if i == 13: aro(m, b + d*L*.51, n, .016, .0055, col, n=8, n2=5, r2=.024, arriba=d)
        else: s = np.cross(n, d); m.tubo([b + d*L*.42, b + d*L*.56, b + d*L*.60 + s*.022, b + d*L*.50 + s*.036], [.0085, .0080, .0080, .0065], col, 'Metal', n=5)

def tapa_hombro(m):
    """Hombrera: tapa de botella con la cara de un gato."""
    e = uni(V(.90, .38, .24)); c = V(.338, 1.046, .062) + e*.026; m.en('HombroD'); S, N = marco(e, Y); n = 32
    def q(z, r, dt=0): return np.array([c + e*z + (S*math.cos(a) + N*math.sin(a))*(r + (dt if k % 2 else -dt)) for k, a in enumerate(2*math.pi*(k + .5)/n for k in range(n))])
    m.loft([q(-.040, .138, .0085), q(-.032, .148, .0095), q(-.004, .136, .0070), q(.016, .118, .0015), q(.024, .104), q(.019, .096)], lambda u, k, cc, nn: (M0 if k % 2 else M1) if u < .55 else K1, 'Metal', jit=.03)
    disco(m, c + e*.018, e, .098, .006, K1, 'Metal', n=20, col_canto=K0); disco(m, c + e*.022, e, .076, .005, C0, 'Pelo', n=18, col_canto=O0)
    b = c + e*.028; m.loft([ovalo(b + e*z, S, N, .046*f, .036*f, .040*f, n=10, p=2.3, fase=.5) for z, f in ((-.004, 1), (.003, 1), (.007, .82))], N1)
    for sg in (1, -1): m.mechon(b + S*sg*.026 + N*.018, N + S*sg*.38, .042, .017, .008, N1, N0, arriba=e, perfil=((0, 1), (1, 0))); m.gema(b + S*sg*.018 + e*.007, e, .0085, .003, O0, 'Iris', n=5)


# ------------------------------------------------------------------------------ el saco del botín
BC, NK = V(.010, .450, -.585), V(-.335, 1.140, -.500); EJE_S = uni(NK - BC); LS = float(np.linalg.norm(NK - BC))
def saco_r(t, a):
    r = curva([(-.05, .085), (.00, .235), (.10, .355), (.28, .425), (.50, .415), (.70, .350), (.86, .272), (.95, .232), (1.02, .246), (1.08, .262)], t)
    ru = math.sin(41.7*a + 97.3*t)*43758.5; ru -= math.floor(ru)
    b = 1 + .045*math.sin(3*a + 1.1 + 2.0*t) + .045*(ru - .5)*suave(t/.1)*suave((1.0 - t)/.12) + .030*math.sin(5*a - 2.6*t) + .055*suave((t - .55)/.4)*math.cos(9*a) - .03*suave((.12 - t)/.1)*math.cos(8*a)
    return r*b
def saco_p(t, a, k=1.0, sal=0.0):
    c = BC + EJE_S*LS*t; ex = uni(X - EJE_S*np.dot(X, EJE_S)); ez = np.cross(ex, EJE_S); r = saco_r(t, a)*k + sal; w = math.sin(a); return c + ex*math.cos(a)*r + ez*w*r*(.72 if w > 0 else .94)

def parche_en(m, pz, c, nn, arriba, w, h, col_, giro_=0.0, hilo=None):
    """Parche de tela amoldado a una pieza, con puntadas en el borde."""
    m.en(pz); nn = uni(nn); q = m.pegar([pz], [c + nn*.5], [-nn])[0]; u = uni(np.cross(arriba, nn)); v = np.cross(nn, u); g = math.radians(giro_); u, v = u*math.cos(g) + v*math.sin(g), v*math.cos(g) - u*math.sin(g); malla = []
    for j in range(4):
        f = []
        for i in range(4):
            p = q[0] + u*w*(i/1.5 - 1) + v*h*(j/1.5 - 1); r = m.pegar([pz], [p + nn*.4], [-nn])[0]; f.append((r[0] if r else p, nn))
        malla.append(f)
    tela(m, malla, .012, col_, jit=.06); bd = []
    for i in range(4):
        for (p, _), d in ((malla[0][i], u), (malla[3][i], u), (malla[i][0], v), (malla[i][3], v)): bd.append((p*.90 + q[0]*.10 + nn*.011, nn, v if d is u else u))
    k = min(w, h)/.075; costura(m, bd, .016*k, .0055*k, C0 if hilo is None else hilo)

def saco(m):
    m.pieza('Saco', V(-.12, 1.00, -.16), 'Torso'); n = 20; A = [2*math.pi*(k + .5)/n for k in range(n)]; col = lambda u, k, c, nn: mz(S1, S2, .30 + .42*max(0, -nn[1]) + .16*(k % 2)) if u < .93 else S1
    m.pieza('SacoFondo', BC + EJE_S*LS*.40, 'Saco'); m.loft([np.array([saco_p(t, a) for a in A]) for t in (-.05, 0, .05, .12, .21, .31, .42, .53)], col, jit=.06)
    m.en('Saco'); m.loft([np.array([saco_p(t, a, k) for a in A]) for t, k in ((.36, .93), (.42, .985), (.52, 1), (.61, 1), (.70, 1), (.79, 1), (.87, 1), (.94, 1), (1.0, 1))], col, jit=.06)
    # boca: dobladillo vuelto hacia afuera y fondo oscuro
    m.pieza('SacoBoca', BC + EJE_S*LS*.90, 'Saco')
    m.loft([np.array([saco_p(t, a, 1, s_) for a in A]) for t, s_ in ((.965, .004), (.975, .034), (1.03, .044), (1.085, .030), (1.10, .006), (1.085, -.022), (1.00, -.030))], lambda u, k, c, nn: S0 if k % 2 == 0 else mz(S0, S1, .55), tapas=(False, False), jit=.05)
    m.loft([np.array([saco_p(t, a, 1, s_) for a in A]) for t, s_ in ((1.02, -.020), (1.00, -.012))], S4, tapas=(True, True), jit=0)
    cuerda(m, [saco_p(.945, 2*math.pi*k/24, 1, .016) for k in range(25)], .0165, S0, S2, n=5)
    a0 = 1.25; k0 = saco_p(.945, a0, 1, .030); o = uni(k0 - (BC + EJE_S*LS*.945)); bola(m, k0 + o*.012, .030, S1, n=7, filas=(-.9, -.2, .5, .95))
    # parches cosidos
    def parche(t, a, w, h, col_, giro_=0.0, pz='SacoFondo'):
        c = saco_p(t, a); parche_en(m, pz, c, uni(c - (BC + EJE_S*LS*t)), EJE_S, w, h, col_, giro_)
    parche(.30, math.radians(205), .085, .080, K1, 12); parche(.18, math.radians(-68), .078, .070, T2, -10); parche(.62, math.radians(-22), .066, .062, rgb('#d9943a'), 8, 'Saco')
    trampa(m); botin(m)

def trampa(m):
    """La trampa de la que se escapó, de trofeo."""
    a = math.radians(-84); c0 = saco_p(.93, a, 1, .030); m.pieza('Trampa', c0, 'Saco'); f = uni(saco_p(.56, a) - (BC + EJE_S*LS*.56)); d = uni(saco_p(.44, a) - saco_p(.70, a)); s = uni(np.cross(d, f)); f = np.cross(s, d); f = f if np.dot(f, saco_p(.56, a) - BC) > 0 else -f
    c = saco_p(.56, a) + f*.034; cuerda(m, [c0, saco_p(.80, a, 1, .020), c - d*.155 + f*.004], .011, S0, S2, n=5)
    m.caja(c, s, f, d, (.098, .015, .160), rgb('#c98f4e'), b=.35)
    for k in (-.5, .1, .6): m.caja(c + s*.098*k*1.2 + f*.0155, s, f, d, (.004, .002, .150), rgb('#9a6632'), b=.4)
    b = c + f*.024; m.tubo([b - s*.070, b + s*.070], [.013, .013], M2, 'Metal', n=7)                      # resorte
    for i in range(6): aro(m, b + s*(-.052 + .021*i), s, .015, .0055, M0, n=8, n2=4)
    w = [b - s*.072, b - s*.074 + d*.135 + f*.004, b + s*.074 + d*.135 + f*.004, b + s*.072]
    for p, q in zip(w[:-1], w[1:]): m.tubo([p, q], [.0072, .0072], M0, 'Metal', n=5)
    m.gema(c - d*.090 + f*.022, f, .032, .014, Q1, 'Pelo', n=5); m.tubo([c - d*.150 + f*.02, c - d*.03 + f*.030], [.0045, .0045], M1, 'Metal', n=5)

def botin(m):
    C_ = BC + EJE_S*LS*1.03; ex = uni(X - EJE_S*np.dot(X, EJE_S)); ez = np.cross(ex, EJE_S); at = lambda x, y, z: C_ + ex*x + EJE_S*y + ez*z; dr = lambda x, y, z: uni(ex*x + EJE_S*y + ez*z); az = m.az
    m.en('SacoBoca')                                              # montón de monedas
    for x, z, y, gx, gz in ((.02, .115, .020, .3, .6), (-.10, .095, .015, -.4, .5), (.115, .055, .022, .7, .2), (-.02, .060, .045, -.1, .3), (.05, -.005, .050, .2, -.1), (-.16, .02, .020, -.7, .2), (.14, -.06, .015, .6, -.4), (-.06, .13, .035, -.2, .9), (.07, .145, .038, .4, .95), (.0, -.12, .02, .1, -.6)):
        disco(m, at(x, y, z), dr(gx, 1, gz), .050, .0085, O0, n=12, col_canto=O2); aro(m, at(x, y, z) + dr(gx, 1, gz)*.0085, dr(gx, 1, gz), .036, .0045, O1, n=12, n2=4)
    pescado(m, at(-.120, -.02, -.045), dr(-.55, 1, -.10)); hueso_perro(m, at(.110, -.03, -.085), dr(.62, 1, -.32)); ovillo(m, at(-.005, .105, -.065)); queso(m, at(.050, .060, .070), dr(.35, 1, .42)); copa(m, at(-.045, .01, -.155), dr(-.10, 1, -.62))

def pescado(m, b, d):
    """Un pescado con cara de sorpresa."""
    m.pieza('Pescado', b, 'SacoBoca'); s = uni(np.cross(d, V(.25, 0, 1))); s = uni(s); f = np.cross(s, d); f = f if f[2] > 0 else -f; EJES_BOTIN['Pescado'] = (d, f); q = lambda t, a, h: ovalo(b + d*t, s, f, a, h, n=10, p=2.1, fase=.5)          # s: alto del pescado, f: su costado
    m.loft([q(-.05, .075, .050), q(.05, .098, .062), q(.14, .102, .066), q(.22, .088, .060), q(.285, .062, .046), q(.318, .040, .032)], lambda u, k, c, n: mz(F1, F2, .5 + .5*np.dot(n, s)) if np.dot(n, s) > -.2 else F0, jit=.06)
    c = b + d*.322; aro(m, c, d, .031, .0125, R1, 'Pelo', n=10, n2=5, r2=.026, arriba=f); m.gema(c - d*.006, d, .026, .002, OSC, 'Pelo', n=8)
    for sg in (1, -1):
        e = b + d*.222 + f*sg*.054 + s*.012; bola(m, e, (.036, .018, .036), H0, 'Ojo', n=10, eje=f*sg, filas=(-.9, .1, .6, .95)); m.gema(e + f*sg*.018, f*sg, .017, .004, OSC, 'Pelo', n=7); m.gema(e + f*sg*.021 + d*.008 + s*.006, f*sg, .0055, .003, H0, 'Brillo', n=5)
        for i in range(2): m.mechon(b + d*(.128 - .012*i) + f*sg*.058 - s*(.004 + .030*i), -d*.9 + f*sg*.42 - s*.12*i, .098, .026, .008, F2, F0, arriba=f*sg, quilla=.4)
        for t, v in ((.150, .040), (.150, -.030), (.098, .018), (.098, -.050), (.055, .044), (.055, -.018)): m.mechon(b + d*t + s*v + f*sg*(.060 - abs(v)*.35), -d + f*sg*.16, .044, .021, .007, F2, F1, arriba=f*sg, quilla=.3)
    for i, t in enumerate((.185, .135, .085, .035)): m.mechon(b + d*t + s*.090, -d*.55 + s, .070 + .010*(i in (1, 2)), .020, .008, F3, F1, arriba=f, quilla=1)

def hueso_perro(m, b, d):
    m.pieza('Hueso', b, 'SacoBoca'); s, f = marco(d, Z); EJES_BOTIN['Hueso'] = (d, f); q = lambda t, r: ovalo(b + d*t, s, f, r, r*.88, n=9, p=2.2, fase=.5); m.loft([q(-.04, .034), q(.06, .030), q(.16, .029), q(.235, .036), q(.262, .030)], [H1, H0], jit=.04)
    for sg in (1, -1): bola(m, b + d*.272 + s*sg*.036, (.044, .042, .040), lambda u, k, c, n: mz(H1, H0, .5 + .5*n[1]), n=9, eje=d)

def ovillo(m, c, r=.122):
    """Ovillo de lana: esfera envuelta en vueltas de hilo y dos agujas de tejer."""
    m.pieza('Ovillo', c, 'SacoBoca'); bola(m, c, r*.90, T2, n=12)
    for e, tono, rr, n in ((V(.2, 1, .3), T1, .97, 5), (V(1, .25, -.2), T0, 1.0, 5), (V(-.35, .3, 1), T1, 1.03, 3)):
        e = uni(e)
        for i in range(n): h = (i - (n - 1)/2)*.032; aro(m, c + e*h, e, math.sqrt(max(1e-4, (r*rr)**2 - h*h)), .0125, tono if i % 2 == 0 else mz(tono, T2, .4), 'Pelo', n=16, n2=4)
    for d in (V(.55, 1, -.35), V(-.25, 1, -.5)): d = uni(d); m.tubo([c - d*.05, c + d*.235], [.0085, .0085], S1, n=5); bola(m, c + d*.246, .021, K0, n=7, filas=(-.9, -.2, .5, .95))

def queso(m, b, d):
    """Cuña de queso con agujeros."""
    m.pieza('Queso', b, 'SacoBoca'); s, f = marco(d, Z); EJES_BOTIN['Queso'] = (d, s); L, w, h = .175, .062, .100; p = lambda t, x, y: b + d*t + s*x + f*y
    sec = lambda x, k: np.array([p(-.02, x, -.055*k), p(-.02, x, .070*k), p(L*.93, x, .052*k), p(L*1.0, x, .034*k), p(L*.96, x, .016*k)])
    m.loft([sec(-w, .93), sec(-w*.86, 1), sec(w*.86, 1), sec(w, .93)], lambda u, k, c, n: Q0 if abs(np.dot(n, s)) > .7 else (Q2 if k == 1 else Q1), jit=.03)
    for t, y, r in ((.052, .030, .021), (.100, .012, .016), (.128, .036, .012), (.030, -.012, .013)):
        for sg in (1, -1): m.gema(p(t, sg*w*1.005, y), s*sg, r, .0015, Q2, 'Pelo', n=8); m.gema(p(t, sg*w*1.02, y - .002), s*sg, r*.72, .0015, mz(Q2, L1, .45), 'Pelo', n=8)
    for t, x, r in ((.075, -.022, .017), (.120, .024, .013), (.035, .026, .012)): m.gema(p(t, x, .070 - .0165*t/.16 + .001), f, r, .0025, Q2 if r > .015 else mz(Q2, L1, .3), 'Pelo', n=8)

def copa(m, b, d):
    m.pieza('Copa', b, 'SacoBoca'); s, f = marco(d, Z); EJES_BOTIN['Copa'] = (d, f); q = lambda t, r: ovalo(b + d*t, s, f, r, r, n=12, p=2.0, fase=.5)
    m.loft([q(.02, .020), q(.09, .018), q(.105, .030), q(.120, .020), q(.140, .034), q(.168, .070), q(.215, .083), q(.275, .080), q(.292, .088), q(.300, .086)], lambda u, k, c, n: O0 if k % 2 else O1, 'Metal', tapas=(True, False), jit=.03)
    m.loft([q(.300, .086), q(.292, .074), q(.215, .064), q(.200, .040)], O2, 'Metal', tapas=(False, True), hueco=True)
    for k in range(5):
        a = 2*math.pi*k/5 + .3; o = s*math.cos(a) + f*math.sin(a); m.gema(b + d*.243 + o*.083, o, .018, .012, K0 if k % 2 == 0 else T0, 'Metal', n=6)


def nube(m, c, r, col, az, n=8):
    """Bocanada facetada: varias bolas pegadas."""
    c = np.asarray(c, float)
    for k in range(4):
        o = V(0, 0, 0) if k == 0 else uni(V(az.uniform(-1, 1), az.uniform(-.5, .9), az.uniform(-1, 1)))*r*.55; q = r*(.80 if k == 0 else az.uniform(.42, .60)); e = uni(V(az.uniform(-.5, .5), 1, az.uniform(-.5, .5))); bola(m, c + o, q, lambda u, kk, cc, nn: mz(col[1], col[0], .5 + .5*nn[1]), n=n, eje=e, filas=(-.96, -.62, .0, .62, .96), jit=.05)

def estrella(m, c, r, h, col, mat, puntas=5, hondo=.45, eje=Z):
    c = np.asarray(c, float); S, N = marco(eje, Y); e = uni(eje); P = [c + (S*math.sin(a) + N*math.cos(a))*(r if k % 2 == 0 else r*hondo) for k, a in enumerate(math.pi*k/puntas for k in range(2*puntas))]
    for k in range(2*puntas):
        for z in (1, -1):
            t = np.array([P[k], P[(k + 1) % (2*puntas)], c + e*h*z]); n = np.cross(t[1] - t[0], t[2] - t[0])
            if np.dot(n, e*z) < 0: t = t[::-1]; n = -n
            m.cara(t, uni(n), np.clip(np.asarray(col)*(1 + .10*(k % 2)), 0, 1), mat)

N_HUMO, N_MONEDA, N_POLVO = 10, 9, 5
def efectos(m):
    """Piezas sueltas de los efectos: cuelgan de la raíz, escondidas (escala 0,002) hasta que un clip las usa."""
    az = random.Random(5); o = V(0, .8, 0); ra = 'Raton_Ladron'; esc = lambda n, c=o: m.pieza(n, c, ra, .002)
    for i in range(N_HUMO): esc(f'Humo{i}'); nube(m, o, .30, [(rgb('#b9a9dd'), rgb('#6f5f9c')), (rgb('#8f7fbe'), rgb('#4d4276')), (rgb('#d9cff0'), rgb('#8a7bb5'))][i % 3], az)
    for i in range(N_POLVO): esc(f'Polvo{i}'); nube(m, o, .17, (rgb('#f3ead6'), rgb('#cbbd9f')), az, 7)
    for i in range(N_MONEDA):
        esc(f'Moneda{i}'); disco(m, o, Y, .066, .0105, O0, n=12, col_canto=O2); aro(m, o + Y*.0100, Y, .047, .0050, O1, n=12, n2=4); aro(m, o - Y*.0100, Y, .047, .0050, O1, n=12, n2=4)
        for sg in (1, -1): estrella(m, o + Y*.0105*sg, .026, .005, O1, 'Metal', 4, .42, Y*sg)
    for i in range(3): esc(f'Estrella{i}'); estrella(m, o, .085, .030, rgb('#ffd34a'), 'Chispa')
    for i in range(4): esc(f'Destello{i}'); estrella(m, o, .11, .016, H0, 'Brillo', 4, .16)
    esc('Choque'); estrella(m, o, .30, .050, H0, 'Brillo', 9, .42); estrella(m, o, .40, .030, rgb('#ffd34a'), 'Chispa', 7, .50)
    esc('Exclama', o); m.loft([biselada(o + Y*y, X, Z, a, a*.62, .4) for y, a in ((-.055, .034), (-.040, .046), (.230, .070), (.262, .056))], K0, 'Alerta', jit=0); m.loft([biselada(o + Y*y, X, Z, a, a*.72, .4) for y, a in ((-.175, .030), (-.160, .046), (-.110, .046), (-.095, .030))], K0, 'Alerta', jit=0)
    esc('Bomba'); bola(m, o, .085, lambda u, k, c, n: N1 if k % 2 else N2, n=10); m.loft([ovalo(o + Y*y, X, Z, a, a, n=8) for y, a in ((.070, .034), (.100, .034), (.106, .026))], M2, 'Metal'); m.tubo([o + Y*.10, o + V(.012, .135, 0), o + V(.040, .160, .01)], [.009, .008, .007], S1, n=5); estrella(m, o + V(.046, .170, .012), .040, .016, H0, 'Chispa', 6)
    # trampa que se tira: tabla, resorte y barra que se cierra
    esc('FxTrampa', V(0, .02, 0)); c = V(0, .02, 0); m.caja(c, X, Y, Z, (.150, .022, .240), rgb('#c98f4e'), b=.35)
    for k in (-.8, .15, .9): m.caja(c + X*.12*k + Y*.0225, X, Y, Z, (.006, .002, .225), rgb('#9a6632'), b=.4)
    m.tubo([c - X*.105 + Y*.036, c + X*.105 + Y*.036], [.019, .019], M2, 'Metal', n=7); m.gema(c + V(0, .040, .130), Y, .046, .022, Q1, 'Pelo', n=5); m.tubo([c + V(0, .03, .225), c + V(0, .045, .04)], [.007, .007], M1, 'Metal', n=5)
    for i in range(6): aro(m, c + V(-.080 + .032*i, .036, 0), X, .023, .008, M0, n=8, n2=4)
    pv = c + Y*.036; m.pieza('FxBarra', pv, 'FxTrampa'); w = [pv - X*.112, pv + V(-.116, .008, .200), pv + V(.116, .008, .200), pv + X*.112]
    for p, q in zip(w[:-1], w[1:]): m.tubo([p, q], [.0115, .0115], M0, 'Metal', n=5)


ALZA = .055
def alargar_piernas(m):
    """Piernas un poco más largas: lo que está entre el tobillo y la ingle se estira y todo lo demás sube. La cola y el farol suben enteros."""
    f_ = lambda y: np.where(y <= .125, y, np.where(y < .46, y + ALZA*(y - .125)/.335, y + ALZA))
    for n, q in m.piezas.items():
        rig = n.startswith(('Cola', 'Farol', 'Luci', 'AlaLuz', 'Saco', 'Trampa', 'Mano', 'Dedos', 'Puntas', 'Pulgar', 'Daga', 'Cascabel', 'Antebrazo', *BOTIN)); g = (lambda y: y + ALZA) if rig else f_
        q['pivote'] = np.array([q['pivote'][0], float(g(q['pivote'][1])), q['pivote'][2]])
        for f in q['caras']:
            f[0] = np.column_stack([f[0][:, 0], g(f[0][:, 1]), f[0][:, 2]])
            if not rig: n_ = uni(m._normal(f[0])); f[1] = n_ if np.dot(n_, f[1]) >= 0 else -n_


def construir(con_clips=True, escala=ESCALA, solo=None):
    m = Modelo('Raton_Ladron', semilla=11); m.jit, m.jit_p = .045, .04; materiales(m)
    cuerpo(m); cinturon(m); cabeza(m); antifaz(m)
    for sg in (1, -1): ojo(m, sg); ceja(m, sg); equis(m, sg)
    for sg in (1, -1): oreja(m, sg)
    for sg in (1, -1): brazo(m, sg); pierna(m, sg)
    daga(m); correa(m); tapa_hombro(m); cola(m); saco(m)
    escalar(m, ['ManoD', 'DedosD', 'PuntasD', 'PulgarD', 'Daga'], MUNECA, 1.16); escalar(m, ['ManoI', 'DedosI', 'PuntasI', 'PulgarI'], MUNECA*V(-1, 1, 1), 1.16); escalar(m, ['Daga'], m.piezas['Daga']['pivote'].copy(), 1.24)
    escalar(m, ['Farol', 'Luciernaga', 'AlaLuzD', 'AlaLuzI'], FAROL, 1.32)
    alargar_piernas(m); efectos(m)
    m.hornear_luz(sin_mats=('Ojo', 'Iris', 'Brillo', 'Farol', 'Tajo', 'Alerta', 'Chispa'), sin_piezas=[n for n in m.orden if m.piezas[n]['escala'] < .5 or n == 'FxBarra'], dist=.42, minimo=.42)
    if con_clips:
        from raton_ladron_clips import animar
        animar(m, sys.modules[__name__], escala, solo)
    for q in m.piezas.values():                                   # se modela cómodo y se achica al final
        q['pivote'] = q['pivote']*escala
        for f in q['caras']: f[0] = f[0]*escala
    return m


if __name__ == '__main__':
    ar = [a for a in sys.argv[1:] if not a.startswith('--')]; solo = [a[7:].split(',') for a in sys.argv[1:] if a.startswith('--solo=')]
    salida = ar[0] if ar else os.path.join(RAIZ, 'arte3d/pruebas/raton/Raton_Ladron.glb')
    print(construir('--quieto' not in sys.argv, solo=solo[0] if solo else None).escribir(salida))
