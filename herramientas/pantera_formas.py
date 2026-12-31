"""Colores, materiales y formas de la Pantera Muay Thai: lo que usan Nin, los efectos y la selva.

Colores: pelo negro de medianoche, canas de plata en el hocico, las cejas y la barba, satén rojo sangre con flamas de oro, cáñamo claro, tatuajes de oro y ojos ámbar. El rojo y el oro
son los contrarios del verde azulado de la selva: se lo encuentra aunque sea de noche. Todo lo que da luz es tibio (faroles, tatuajes, brasas); todo lo que no, es frío.
"""
import math, os, sys
import numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI)
from prismas import *
from escultura import elip, cono, rumbo, malla, pano, normales, ruido, cordel, banda
from caracol_formas import Masa, bola, aro, X, Y, Z, TAU, C_, lim_, espiral, hojita
from pulga_formas import calco, polar, estrella_

# ------------------------------------------------------------------------------ paleta
NE0, NE1, NE2, NE3, NE4, NE5 = (q*.68 for q in C_('#777ba3', '#44486d', '#2e314d', '#212337', '#171927', '#0b0c15'))          # pelo negro de medianoche, de la luz a la sombra
CN0, CN1, CN2, CN3 = C_('#e4e2ee', '#b5b2c8', '#83809c', '#57546e')                                          # canas: hocico, cejas y barba
HO0, HO1, HO2, HO3 = CN0, CN1, CN2, CN3
RS0, RS1, RS2, RS3 = C_('#c99aa0', '#94586a', '#5f3344', '#371b28')                                          # nariz, orejas y almohadillas: cuero gastado
CI0, CI1 = C_('#dcb8b4', '#a87f84')                                                                         # cicatrices
ES0, ES1, ES2, ES3, ES4 = C_('#fff3a0', '#ffc928', '#f58a0c', '#a63f04', '#2e0f02')                          # iris ámbar
FU0, FU1, FU2, FU3, FU4 = C_('#ff8a66', '#ea3527', '#c01722', '#860e1c', '#480711')                          # satén rojo sangre
OR0, OR1, OR2, OR3 = C_('#ffe9a0', '#f5bf3e', '#d18f24', '#7f4c13')                                          # oro
CU0, CU1, CU2, CU3 = C_('#fbf0d8', '#e8d3a8', '#c6a670', '#8d6e42')                                          # cáñamo
VN0, VN1, VN2, VN3 = C_('#f1e8d6', '#d3c5aa', '#a39275', '#6b5c47')                                          # algodón sucio
JA0, JA1, JA2 = C_('#ffffff', '#f6f3e0', '#ccd3a4')                                                          # blanco hueso
CA0, CA1, CA2 = C_('#ffdc4a', '#ff9f1c', '#d5640c')                                                          # naranjo de farol
HV0, HV1, HV2, HV3 = C_('#b9e86a', '#5fb84a', '#2c7f3e', '#164a2c')                                          # hojas
VI0, VI1, VI2 = C_('#55526a', '#2e2c3a', '#181720')                                                          # negro de tela: forros y pretina
BO0, BO1, BO2 = C_('#3a0c1c', '#7a2238', '#aa4257')                                                          # boca
LE0, LE1 = C_('#d9707c', '#a83c50')                                                                         # lengua
MF0, MF1 = C_('#fff6de', '#e4d3ac')                                                                         # marfil: colmillos y garras
TI0, TI1 = C_('#f0b544', '#b87d28')                                                                         # tatuajes de oro, sin encender
BLANCO, ESCL, ESCL2, NEGRO, TINTA = C_('#ffffff', '#f9f0da', '#cdbf9e', '#07060d', '#1c1226')

def materiales(m):
    """Colores medidos para la luz del juego (el sol multiplica por 2): la base de lo mate va en 0,5."""
    m.material('Pelo', (.5, .5, .5), rug=.62); m.material('Piel', (.5, .5, .5), rug=.45); m.material('Tela', (.5, .5, .5), rug=.80); m.material('Saten', (.52, .52, .52), rug=.30); m.material('Cuerda', (.5, .5, .5), rug=.92); m.material('Flor', (.52, .52, .52), rug=.7)
    m.material('Oro', (.60, .60, .60), met=.36, rug=.28); m.material('Ojo', (.36, .36, .36), emis=(.30, .27, .20), fuerza=1.0, rug=.3); m.material('Iris', (.40, .40, .40), emis=(.34, .13, .01), fuerza=1.0, rug=.3); m.material('IrisB', (.40, .40, .40), emis=(.62, .36, .05), fuerza=1.0, rug=.3)
    m.material('Nariz', (.5, .5, .5), rug=.30); m.material('Marfil', (.52, .52, .52), rug=.35); m.material('Tatuaje', (.60, .60, .60), met=.36, rug=.42); m.material('Metal', (.55, .55, .55), met=.36, rug=.34); m.material('Papel', (.52, .52, .52), rug=.9); m.material('Gema', (.5, .5, .5), rug=.12); m.material('Madera', (.5, .5, .5), rug=.75)
    [m.material(n, (.5, .5, .5), rug=r) for n, r in (('Mojado', .35), ('Piedra', .85), ('Corteza', .9), ('Hoja', .5))]          # la selva
    m.material('Tinta', (.4, .4, .4), rug=.5); m.material('Brillo', (.05, .05, .05), emis=(1.0, 1.0, 1.0), fuerza=1.3, rug=.4)
    # los tatuajes encendidos: oro con el centro casi blanco
    m.material('Mancha', (.10, .06, .01), emis=(1.0, .56, .08), fuerza=1.55, rug=.6); m.material('ManchaB', (.10, .09, .05), emis=(1.0, .86, .44), fuerza=1.75, rug=.6)
    m.material('Llama', (.05, .05, .03), emis=(1.0, .95, .72), fuerza=2.0, rug=.6)
    m.material('Prendido', (.02, .05, .10), emis=(.09, .40, 1.0), fuerza=2.7, rug=.6); m.material('PrendidoB', (.05, .09, .10), emis=(.60, .88, 1.0), fuerza=3.1, rug=.6)          # los tatuajes, cuando les corre la corriente
    # efectos
    m.material('FxOro', (.06, .04, .01), emis=(1.0, .62, .12), fuerza=1.55, rug=.7); m.material('FxOro2', (.06, .06, .04), emis=(1.0, .90, .56), fuerza=1.85, rug=.7); m.material('FxAmbar', (.06, .03, .01), emis=(1.0, .36, .05), fuerza=1.35, rug=.7); m.material('FxAgua', (.10, .14, .18), emis=(.42, .78, 1.0), fuerza=.85, rug=.5); m.material('FxLuna', (.04, .06, .08), emis=(.55, .85, 1.0), fuerza=1.4, rug=.7); m.material('FxRojo', (.04, .01, .01), emis=(1.0, .13, .06), fuerza=1.3, rug=.7)
SIN_LUZ = ('Ojo', 'Iris', 'IrisB', 'Brillo', 'Mancha', 'ManchaB', 'Prendido', 'PrendidoB', 'Llama', 'FxOro', 'FxOro2', 'FxAmbar', 'FxAgua', 'FxLuna', 'FxRojo')

# ------------------------------------------------------------------------------ cómo recibe la luz cada cosa (c = centro de la cara, n = hacia dónde mira)
def agranda(m, piezas, c, k):
    """Lo modelado cómodo se lleva a su tamaño: agranda caras y coyunturas alrededor de c."""
    c = np.asarray(c, float)
    for n in piezas:
        q = m.piezas[n]; q['pivote'] = c + (q['pivote'] - c)*k
        for f in q['caras']: f[0] = c + (f[0] - c)*k
def pelo(c, n, u=0, v=0, cla=0.0):
    """Negro azulado: violeta donde mira al cielo, casi negro abajo. cla: 0 a 1, más claro (pecho, panza)."""
    y = float(n[1]); b = mz(mz(NE4, NE3, lim_(.70 + .6*y)), NE2, lim_(.30 + .8*y)); b = mz(b, NE1, .35*lim_(y*1.6 - .7)); return mz(b, mz(CN3, CN2, lim_(.25 + .5*y)), cla) if cla else b
def hocico(c, n, u=0, v=0): y = float(n[1]); return mz(mz(CN3, CN2, lim_(.62 + .6*y)), CN1, .32*lim_(.20 + 1.0*y))          # las canas
def piel_rosa(c, n, u=0, v=0): return mz(mz(RS3, RS2, lim_(.50 + .7*float(n[1]))), RS1, .7*lim_(float(n[1])*1.3 + .1))
def saten(c, n, u=0, v=0):
    """Satén: claros y oscuros muy marcados según hacia dónde mira el pliegue."""
    y, z = float(n[1]), float(n[2]); q = lim_(.44 + .55*y + .22*abs(z)); b = mz(mz(FU4, FU3, lim_(q*2.6)), FU2, lim_(q*2.4 - .75)); return mz(b, FU1, .85*lim_(y*1.9 - .15))
def oro(c, n, u=0, v=0): y = float(n[1]); return mz(mz(OR2, OR1, lim_(.52 + .8*y)), OR0, .55*lim_(y*2 - .9))
def cuerda(c, n, u=0, v=0): return mz(mz(CU3, CU2, lim_(.55 + .6*float(n[1]))), CU1, lim_(.25 + .9*float(n[1])))
def violeta(c, n, u=0, v=0): return mz(mz(VI2, VI1, lim_(.5 + .7*float(n[1]))), VI0, .4*lim_(float(n[1])*1.6 - .4))
_f = lambda F: (lambda u, k, c, n: F(c, n))          # para lofts y tubos: (u, lado, centro, normal)
PELO, HOCICO, ROSA, SATEN, ORO, CUERDA, VIOLETA = _f(pelo), _f(hocico), _f(piel_rosa), _f(saten), _f(oro), _f(cuerda), _f(violeta)
def liso(a, b): return lambda u, k, c, n: mz(b, a, lim_(.5 + .6*float(n[1])))          # dos tonos cualquiera

# ------------------------------------------------------------------------------ mechones grandes, soga de verdad y dedos
PENACHO = ((0, .50), (.16, .92), (.36, 1.0), (.62, .74), (.84, .36), (1, 0))
def penacho(m, p, d, L, w, g, raiz, punta, arriba, dobla=(0, 0, 0), mat='Pelo', perfil=PENACHO, canto=.62, filo=.30, jit=.06):
    """Un mechón grueso de caras planas: seis lados, con lomo arriba. El color va de la raíz a la punta; el lomo, un punto más claro."""
    p, d, k = np.asarray(p, float), uni(d), np.asarray(dobla, float); S0 = []; az = m.az
    for u, f in perfil:
        c = p + (d*u + k*u*u)*L; S, N = marco(d + 2*k*u, arriba); f = max(f, .004); a = f*w*az.uniform(.94, 1.06); b = f*g; S0.append(np.array([c + S*a, c + S*a*filo + N*b, c - S*a*filo + N*b, c - S*a, c - S*a*.42 - N*b*canto, c + S*a*.42 - N*b*canto]))
    raiz, punta = np.asarray(raiz, float), np.asarray(punta, float); t = az.uniform(.90, 1.10); m.loft(S0, lambda u, k_, c, n: mz(raiz, punta, suave(u)**1.15)*t*(1.10 if k_ == 1 else 1.0 if k_ in (0, 2) else .82), mat, (True, False), jit=jit, jit_p=.0)
def soga(m, P, r, cols, hilos=3, paso=5.2, n=9, hondo=.24, cierra=False, mat='Cuerda', jit=.05, tapas=True, fase=0.0):
    """Soga de verdad: hilos gordos que se tuercen. r = radio; paso = cada cuántos radios da la vuelta un hilo; cols = color de cada hilo."""
    P = [np.asarray(p, float) for p in P]; P = P + [P[0]] if cierra else P; L = [0.0]
    for a, b in zip(P[:-1], P[1:]): L.append(L[-1] + float(np.linalg.norm(b - a)))
    Pa = np.array(P); T = L[-1]; vu = T/(r*paso); vu = max(1, round(vu*hilos))/hilos if cierra else vu; k = max(4, int(vu*hilos*3.2)); en = lambda s: np.array([np.interp(s, L, Pa[:, i]) for i in range(3)]); N = V(.13, 1, .07); secs = []; az = m.az; h = T*.004
    if len(P) > 3: cl = list(zip(L, P)); en = lambda s: curva(cl, s)
    for i in range(k + (0 if cierra else 1)):
        s = T*i/k; a, b = (en((s - h) % T), en((s + h) % T)) if cierra else (en(max(0, s - h)), en(min(T, s + h))); d = uni(b - a); S, N = marco(d, N); f = TAU*vu*i/k + fase; c = en(s); pu = 1.0 if cierra or not tapas else lim_(.35 + 4*min(i, k - i)/k*T/r*.05 + .65*(0 < i < k))
        secs.append(np.array([c + (S*math.cos(g) + N*math.sin(g))*r*pu*(1 - hondo + hondo*abs(math.cos((g - f)*hilos/2))**.8) for g in (TAU*j/n for j in range(n))]))
    if cierra: secs.append(None); g_ = np.stack([np.linalg.norm(secs[0] - np.roll(secs[-2], q, 0), axis=1).sum() for q in range(n)]); secs[-1] = np.roll(secs[0], -int(np.argmin(g_)), 0)
    C = [np.asarray(c, float) for c in cols]
    def col(u, j, c, nn): g = TAU*(j + .5)/n; f = TAU*vu*u + fase; q = ((g - f)*hilos/TAU) % hilos; i = int(q + .5) % hilos; e = abs(q - round(q)); return C[i % len(C)]*(1.08 - .75*e)
    m.loft(secs, col, mat, (not cierra,)*2, jit=jit, jit_p=.0)
def dedo(m, P, R, col=None, mat='Pelo', n=10, p=3.3, ancho=(1, 0, 0), alto=1.0, tapas=(True, True), jit=.03):
    """Un tramo de dedo: cuadrado de cantos romos. P y R = puntos y radios; ancho = hacia dónde queda el lado."""
    P = [np.asarray(q, float) for q in P]; S0 = []; A = np.asarray(ancho, float)
    for i, q in enumerate(P): d = uni(P[min(i + 1, len(P) - 1)] - P[max(0, i - 1)]); s = uni(A - d*np.dot(A, d)); S0.append(ovalo(q, s, np.cross(d, s), R[i], R[i]*alto, n=n, p=p, fase=.5))
    m.loft(S0, col or PELO, mat, tapas, jit=jit)

# ------------------------------------------------------------------------------ piel sobre una masa
def espejo(p, s): return np.asarray(p, float)*V(s, 1, 1)
def manga(MA, eje, lado, n, lejos=.34, sube=0.0, desde=0.0):
    """Piel alrededor de un eje: por cada punto del eje, un anillo de rayos que caen desde afuera. eje = [(punto, dirección)]; lado = hacia dónde está el ángulo 0. Devuelve P[fila][columna]."""
    P = []
    for p, d in eje:
        d = uni(d); L = np.asarray(lado, float); L = uni(L - d*np.dot(L, d)); N = np.cross(d, L); a = TAU*(np.arange(n) + desde)/n; D = np.cos(a)[:, None]*L + np.sin(a)[:, None]*N; su = sube(p) if callable(sube) else sube; P.append(MA.rayo(np.asarray(p, float), D, lejos, su))
    return np.array(P)
def domo(MA, c, d, lado, n, grados=(168, 146, 124, 104), lejos=.34):
    """La punta redonda de una manga: anillos de rayos que salen de c, desde el polo de atrás (180) hasta el costado (90)."""
    d = uni(d); L = np.asarray(lado, float); L = uni(L - d*np.dot(L, d)); N = np.cross(d, L); a = TAU*np.arange(n)/n; R = np.cos(a)[:, None]*L + np.sin(a)[:, None]*N; return np.array([MA.rayo(np.asarray(c, float), d*math.cos(math.radians(g)) + R*math.sin(math.radians(g)), lejos, 0.0) for g in grados])
def camino(P, n):
    """n puntos parejos sobre una línea quebrada, con su dirección."""
    P = [np.asarray(q, float) for q in P]; L = np.concatenate([[0], np.cumsum([np.linalg.norm(b - a) for a, b in zip(P[:-1], P[1:])])]); cl = list(zip(L, P)); out = []
    for s in np.linspace(0, L[-1], n): h = L[-1]*.01; out.append((curva(cl, s), uni(curva(cl, min(L[-1], s + h)) - curva(cl, max(0, s - h)))))
    return out
def sobre(MA, c, d, arriba=Y, lejos=.6):
    """Lleva (x, y) en metros a la piel de una masa, mirando desde afuera hacia c por la dirección d."""
    c = np.asarray(c, float); d = uni(d); ex = uni(np.cross(arriba, d)); ey = np.cross(d, ex)
    def f(x, y, h=0.0): return MA.rayo(c + ex*x + ey*y, d, lejos, h)
    return f

def mancha(m, f, contorno, col, mat, h=.0045, jit=.03, centro=None):
    """Una mancha: contorno plano llevado a la piel por f(x, y, alto). Un abanico de triángulos, sin canto: se funde con el pelo."""
    K = [np.asarray(q, float) for q in contorno]; ce = np.mean(K, 0) if centro is None else np.asarray(centro, float); c0 = f(*ce, h*1.08); P = [f(*q, h) for q in K]; fu = f(*ce, h + .02) - c0
    for a, b in zip(P, P[1:] + P[:1]):
        t = np.array([c0, a, b]); n = np.cross(t[1] - t[0], t[2] - t[0]); L = np.linalg.norm(n)
        if L < 1e-10: continue
        n = n/L; t, n = (t, n) if np.dot(n, fu) > 0 else (t[::-1], -n); c = col(c0, n) if callable(col) else col; m.cara(t, n, np.clip(np.asarray(c, float)*(1 + m.az.uniform(-jit, jit)), 0, 1), mat)
def petalos_roseta(r, sem, n=4, hueco=.20, gordo=.62, aplana=1.0):
    """Los pedazos de una roseta de pantera: manchas gruesas y disparejas alrededor de un claro. Devuelve contornos (x, y)."""
    az = np.random.default_rng(sem); g0 = az.uniform(0, TAU); L = []; W = az.uniform(.62, 1.38, n); W = W/W.sum()*TAU; a = g0
    for i in range(n):
        w = W[i]*(1 - hueco*az.uniform(.7, 1.3)); a0 = a + W[i]/2; a += W[i]; g = r*gordo*az.uniform(.74, 1.18); rr = r*az.uniform(.92, 1.06); k = max(4, int(w/.42)); T = np.linspace(-.5, .5, k); z = lambda t: math.cos(t*math.pi*.86)**.55
        af = [rr + g*.52*z(t)*az.uniform(.90, 1.10) for t in T]; ad = [rr - g*.48*z(t)*az.uniform(.86, 1.10) for t in T]; L.append([(q*math.cos(a0 + w*t), q*math.sin(a0 + w*t)*aplana) for q, t in zip(af, T)] + [(q*math.cos(a0 + w*t), q*math.sin(a0 + w*t)*aplana) for q, t in zip(ad[::-1], T[::-1])])
    return L
def _apagada(c, n): return mz(NE4, NE3, .25 + .5*lim_(float(n[1]) + .25))          # rosetas: más negras que el pelo, como en una pantera de verdad
def roseta(m, f, r, sem, luz=False, n=4, aplana=1.0, punto=True, h=None):
    """Una roseta sobre la piel. luz=False: pelo apenas más claro, casi no se ve; True: encendida, con un corazón casi blanco."""
    h = (.0018 if not luz else .0072) if h is None else h; az = np.random.default_rng(sem + 7)
    for P in petalos_roseta(r, sem, n, aplana=aplana):
        mancha(m, f, P, _apagada if not luz else OR1, 'Pelo' if not luz else 'Prendido', h)
        if luz: c = np.mean(np.array(P), 0); mancha(m, f, [tuple(c + (np.array(q) - c)*.50) for q in P], OR0, 'PrendidoB', h + .0022)
    if punto: x, y = az.uniform(-.16, .16, 2)*r; mancha(m, f, [(x + r*.24*az.uniform(.8, 1.2)*math.cos(t), y + r*.24*aplana*az.uniform(.8, 1.2)*math.sin(t)) for t in (TAU*(k + .5)/6 for k in range(6))], _apagada if not luz else OR1, 'Pelo' if not luz else 'Prendido', h)
def tinta(m, f, P, luz=False, centro=None, h=None):
    """Un trazo de tatuaje: oro viejo sobre el pelo negro; encendido, brilla con el corazón casi blanco."""
    h = (.0032 if not luz else .0070) if h is None else h; P = [np.asarray(q, float) for q in P]
    mancha(m, f, P, (lambda c, n: mz(TI1, TI0, lim_(.60 + .5*float(n[1])))) if not luz else OR1, 'Tatuaje' if not luz else 'Prendido', h, centro=centro)
    if luz: c = np.mean(P, 0) if centro is None else np.asarray(centro, float); mancha(m, f, [c + (q - c)*.52 for q in P], OR0, 'PrendidoB', h + .0020, centro=centro)
def pinta(m, f, r, luz=False, n=7, x=0.0, y=0.0, sem=0, h=None):
    """Una pinta suelta, medio torcida."""
    az = np.random.default_rng(sem + 91); h = (.0018 if not luz else .0072) if h is None else h; mancha(m, f, [(x + r*az.uniform(.78, 1.2)*math.cos(t), y + r*az.uniform(.78, 1.2)*math.sin(t)) for t in (TAU*(k + .5)/n for k in range(n))], _apagada if not luz else OR1, 'Pelo' if not luz else 'Prendido', h, centro=(x, y))

# ------------------------------------------------------------------------------ letras de verdad (tailandés incluido), recortadas sobre cualquier superficie
_FU = {}
def contornos(texto, fuente='/usr/share/fonts/opentype/tlwg/Loma-Bold.otf'):
    """El texto como polígonos de shapely, con alto de mayúscula 1 y centrado en x."""
    from fontTools.ttLib import TTFont
    from fontTools.pens.recordingPen import DecomposingRecordingPen
    from shapely.geometry import Polygon
    from shapely.ops import unary_union
    from shapely.affinity import translate, scale
    if fuente not in _FU: f = TTFont(fuente); _FU[fuente] = (f, f.getBestCmap(), f.getGlyphSet())
    f, cm, gs = _FU[fuente]; x = 0; G = []
    for ch in texto:
        g = cm[ord(ch)]; pen = DecomposingRecordingPen(gs); gs[g].draw(pen); A, P = [], []
        for op, a in pen.value:
            if op == 'moveTo': P = [a[0]]
            elif op == 'lineTo': P.append(a[0])
            elif op == 'curveTo': p0 = P[-1]; P += [tuple((1 - t)**3*np.array(p0) + 3*t*(1 - t)**2*np.array(a[0]) + 3*t*t*(1 - t)*np.array(a[1]) + t**3*np.array(a[2])) for t in (.25, .5, .75, 1)]
            elif op == 'qCurveTo': p0 = np.array(P[-1], float); Q = [np.array(q, float) for q in a]; ms = [(Q[i] + Q[i + 1])/2 for i in range(len(Q) - 2)] + [Q[-1]]; [(P.extend([tuple((1 - t)**2*p0 + 2*t*(1 - t)*Q[i] + t*t*e) for t in (.33, .66, 1)]), exec('')) and None for i, e in enumerate(ms)]
            elif op in ('closePath', 'endPath') and len(P) > 2: A.append(P)
        q = None
        for P in sorted(A, key=lambda P: -abs(Polygon(P).area)):
            z = Polygon(P).buffer(0); q = z if q is None else (q.difference(z) if q.contains(z.representative_point()) else q.union(z))
        if q is not None: G.append(translate(q, x, 0))
        x += f['hmtx'][g][0]
    u = unary_union(G); H = f['OS/2'].sCapHeight if getattr(f['OS/2'], 'sCapHeight', 0) else f['head'].unitsPerEm*.7; b = u.bounds; return scale(translate(u, -(b[0] + b[2])/2, 0), 1/H, 1/H, origin=(0, 0))
def letrero(m, f, texto, alto, col, mat='Oro', h=.006, borde=None, paso=.030, ancho=1.0, gordo=0.0, y0=0.0):
    """Letras planas sobre la superficie f(x, y, alto). borde: (color, material, cuánto) pone una sombra más ancha debajo."""
    from shapely.affinity import scale, translate
    from shapely.geometry import box
    from placas import _partes, _triangulos
    q = translate(scale(contornos(texto) if isinstance(texto, str) else texto, alto*ancho, alto, origin=(0, 0)), 0, y0); q = q.buffer(gordo, join_style='mitre') if gordo else q
    for g, c, mt, hh in (([(q.buffer(borde[2], join_style='round'), borde[0], borde[1], h*.55)] if borde else []) + [(q, col, mat, h)]):
        a, b0, b, b1 = g.bounds
        for i in range(int((b - a)/paso) + 1):
            for j in range(int((b1 - b0)/paso) + 1):
                for z in _partes(g.intersection(box(a + i*paso, b0 + j*paso, a + (i + 1)*paso, b0 + (j + 1)*paso))):
                    v, t = _triangulos(z); P = [f(*p, hh) for p in v]; fu = f(*v.mean(0), hh + .02) - f(*v.mean(0), hh)
                    for k in t:
                        T_ = np.array([P[e] for e in k]); n = np.cross(T_[1] - T_[0], T_[2] - T_[0]); L = np.linalg.norm(n)
                        if L < 1e-12: continue
                        n = n/L; T_, n = (T_, n) if np.dot(n, fu) > 0 else (T_[::-1], -n); m.cara(T_, n, c(T_.mean(0), n) if callable(c) else c, mt)

def flama(x=0.0, y=0.0, k=1.0, s=1):
    """Una flama tailandesa (kranok): gota que sube y se enrosca hacia un lado. Contorno (x, y)."""
    L = [(-.50, 0), (-.44, .30), (-.30, .58), (-.10, .82), (.16, 1.04), (.46, 1.22), (.34, .98), (.30, .80), (.40, .66), (.58, .60), (.46, .48), (.44, .36), (.52, .20), (.50, 0)]; return [(x + s*k*a, y + k*b) for a, b in L]
def luna(r=1.0, x=0.0, y=0.0, gira=0.0, n=9, fina=.62):
    """Luna creciente: su sello. Contorno (x, y); se abre hacia arriba."""
    A = np.radians(np.linspace(205, 335, n)); af = [(r*math.cos(a), r*math.sin(a)) for a in A]; ce = r*fina; ad = [(r*.86*math.cos(a), r*.86*math.sin(a) + ce*.62) for a in np.radians(np.linspace(330, 210, n))]; L = af + ad[1:-1]; c, s_ = math.cos(math.radians(gira)), math.sin(math.radians(gira)); return [(x + a*c - b*s_, y + a*s_ + b*c) for a, b in L]
