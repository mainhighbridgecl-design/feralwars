"""Formas y colores del Caracol ermitaño: lo que usan su cuerpo, su templo, Ratito y los efectos.

Colores: piel lavanda, manto azafrán, muros de barro, tejas de jade y luz de ámbar. Los tibios y los fríos se alternan, así cada cosa se lee sola:
manto (tibio) sobre piel (fría), piel sobre muro (tibio), muro bajo teja (fría), y la luz de las ventanas encima de todo.
"""
import math, os, sys
import numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI)
from prismas import *
from escultura import elip, cono, Masa as _Masa, rumbo, malla, pano, normales, ruido, cordel, banda

X, Y, Z = V(1, 0, 0), V(0, 1, 0), V(0, 0, 1); TAU = 2*math.pi
C_ = lambda *h: tuple(rgb(c) for c in h)

# ------------------------------------------------------------------------------ paleta
L0, L1, L2, L3, L4, L5 = C_('#e0d2f4', '#b7a0dd', '#8f77c4', '#69539e', '#483874', '#2b2149')          # piel: lavanda
S0, S1, S2, S3 = C_('#fbeedd', '#ecd2c4', '#d0abb0', '#a07a90')                                        # vientre, labios y ruedo del pie
R0, R1, R2, R3 = C_('#ffcf6b', '#f3a02f', '#cd6f1a', '#8a4110')                                        # manto azafrán
U0, U1, U2 = C_('#b24a6a', '#82304f', '#531d36')                                                       # ribete y parche ciruela
B0, B1, B2, B3, B4 = C_('#f6dcae', '#e3bd85', '#c49560', '#97693f', '#5f4029')                         # barro
M0, M1, M2, M3 = C_('#b9714a', '#87492f', '#5a2f21', '#381c15')                                        # madera
T0, T1, T2, T3, T4 = C_('#a2e3cc', '#5bb8a4', '#318b87', '#206268', '#16424d')                         # teja de jade
K0, K1, K2 = C_('#e89a6a', '#c8643c', '#8c3e26')                                                       # teja de greda: los parches del techo
G0, G1, G2, G3 = C_('#dbe778', '#a5c244', '#6f962f', '#426722')                                        # musgo
V0, V1, V2, V3 = C_('#f4f6e2', '#d5dec0', '#a8b795', '#728367')                                        # barba de viejo
P0, P1, P2, P3 = C_('#d6cfc6', '#aca49b', '#807975', '#55504f')                                        # piedra
O0, O1, O2, O3 = C_('#ffe9ad', '#f4bd52', '#bd7f2a', '#724815')                                        # bronce
A0, A1, A2 = C_('#fff29a', '#ffd02e', '#e09a12')                                                       # Ratito: amarillo banana
H0, H1, H2, H3 = C_('#c9f07a', '#83cf49', '#459a35', '#24642a')                                        # helecho
ROSA, ROSA2, ROSA3 = C_('#ffb3bf', '#f27f97', '#bf4a69')
BOCA, BOCA2, LEN, LEN2 = C_('#4a1030', '#9a3558', '#ff9aa6', '#dc5f7c')
BLANCO, ESCL, ESCL2, NEGRO, TINTA = C_('#ffffff', '#fffdf4', '#ded6ea', '#140e1c', '#2a1a22')
IR0, IR1, IR2, IR3 = C_('#fff0a0', '#ffc043', '#d47a14', '#5a2a08')                                    # iris ámbar
F0, F1, F2 = C_('#e8fff6', '#7dffd8', '#22cfae')                                                       # fuego fatuo
AGUA, AGUA2 = C_('#cfeefc', '#7cc4e8')
RUEDO = (R1, R2)

def lim_(x, a=0.0, b=1.0): return min(b, max(a, x))

def materiales(m):
    """Colores medidos para la luz del juego (el sol multiplica por 2): la base de lo mate va en 0,5."""
    m.material('Piel', (.5, .5, .5), rug=.55); m.material('Pelo', (.5, .5, .5), rug=.85); m.material('Tela', (.5, .5, .5), rug=.9); m.material('Barro', (.5, .5, .5), rug=.95); m.material('Madera', (.5, .5, .5), rug=.85); m.material('Teja', (.5, .5, .5), rug=.5)
    m.material('Bronce', (.56, .56, .56), met=.36, rug=.34); m.material('Ojo', (.34, .34, .34), emis=(.42, .41, .40), fuerza=1.0, rug=.35); m.material('Iris', (.42, .42, .42), emis=(.24, .15, .03), fuerza=1.0, rug=.35); m.material('Tinta', (.4, .4, .4), rug=.6)
    m.material('Brillo', (.05, .05, .05), emis=(1.0, 1.0, 1.0), fuerza=1.25, rug=.4); m.material('Ventana', (.10, .06, .01), emis=(1.0, .56, .10), fuerza=1.5, rug=.6); m.material('Ventana2', (.10, .08, .03), emis=(1.0, .82, .36), fuerza=1.6, rug=.6)
    m.material('Fatuo', (.02, .08, .07), emis=(.10, .95, .70), fuerza=1.5, rug=.6); m.material('Fatuo2', (.06, .10, .09), emis=(.62, 1.0, .88), fuerza=1.7, rug=.6); m.material('Baya1', (.08, .02, .04), emis=(1.0, .22, .42), fuerza=1.2, rug=.6); m.material('Baya2', (.03, .06, .08), emis=(.26, .72, 1.0), fuerza=1.2, rug=.6)
    # efectos
    m.material('FxOro', (.05, .04, .01), emis=(1.0, .70, .16), fuerza=1.5, rug=.7); m.material('FxOro2', (.05, .05, .04), emis=(1.0, .92, .62), fuerza=1.7, rug=.7); m.material('FxRojo', (.04, .01, .01), emis=(1.0, .13, .06), fuerza=1.3, rug=.7); m.material('FxAgua', (.10, .14, .18), emis=(.42, .78, 1.0), fuerza=.85, rug=.5)
    m.material('Baba', (.46, .46, .50), emis=(.13, .10, .22), fuerza=.55, rug=.18); m.material('FxMorado', (.05, .03, .08), emis=(.52, .30, 1.0), fuerza=1.3, rug=.7); m.material('FxVerde', (.03, .06, .01), emis=(.45, .95, .16), fuerza=1.1, rug=.7); m.material('FxRosa', (.08, .03, .05), emis=(1.0, .34, .52), fuerza=1.1, rug=.7); m.material('FxGris', (.10, .10, .12), emis=(.60, .60, .72), fuerza=.9, rug=.7)
SIN_LUZ = ('Ojo', 'Iris', 'Brillo', 'Ventana', 'Ventana2', 'Fatuo', 'Fatuo2', 'Baya1', 'Baya2', 'FxOro', 'FxOro2', 'FxRojo', 'FxAgua', 'FxMorado', 'FxVerde', 'FxRosa', 'FxGris', 'Baba')          # a estos no se les hornea sombra

class Masa(_Masa):
    """La de escultura.py, pero deja de avanzar los rayos apenas todos tocaron la piel."""
    def rayo(s, O, D, lejos=.9, sube=0.0):
        O, D = np.asarray(O, float), np.asarray(D, float); O, D = np.broadcast_arrays(O, D); D = D/np.linalg.norm(D, axis=-1, keepdims=True); t = np.full(D.shape[:-1], float(lejos))
        for _ in range(70):
            d = s(O + D*t[..., None]) - sube; t = np.maximum(0.0, t - d*.88)
            if np.abs(d).max() < 4e-5: break
        return O + D*t[..., None]

# ------------------------------------------------------------------------------ barba de viejo
def hebra(m, p, d, L, w, lado, nn, fase=0.0, amp=.05, rizo=0.0, tonos=(V2, V1, V0), n=6, abre=0.0):
    """Una hebra de barba de viejo: baja ondulando, se afina y a veces termina en rulo. Es musgo que cuelga, no un palo."""
    d, lado, nn = uni(d), uni(lado), uni(nn); P = []; R_ = []
    for i in range(n + 1): u = i/n; P.append(p + d*L*u + lado*(amp*L*math.sin(TAU*.85*u + fase)*u**.7 + abre*L*u*u) + nn*(.35*amp*L*math.sin(TAU*1.1*u + fase*1.7)*u - .05*L*u*u)); R_.append(w*float(np.interp(u, (0, .10, .45, .75, 1), (.45, 1, .95, .68, .22 if not rizo else .42))))
    if rizo:
        t0 = uni(P[-1] - P[-2]); s_ = 1 if rizo > 0 else -1; r = abs(rizo); x = P[-1]
        for j in range(1, 6): t0 = eje_giro(nn, s_*math.radians(52)) @ t0; x = x + t0*r*(1 - .11*j); P.append(x); R_.append(w*(.42 - .065*j))
    m.tubo(P, R_, lambda u, k, c, q: mz(mz(tonos[0], tonos[1], lim_(u*2.2)), tonos[2], lim_(u*1.5 - .35)) if k % 4 != 2 else mz(tonos[0], tonos[1], u), 'Pelo', n=4, arriba=nn, aplana=.62, jit=.05)

# ------------------------------------------------------------------------------ formas (bola, aro y disco son los del ratón ladrón)
def bola(m, c, r, col, mat='Piel', n=10, p=2.2, eje=Y, filas=(-.96, -.72, -.28, .24, .70, .95), giro_=0.0, **k):
    """Elipsoide facetado: r = (lado, eje, fondo)."""
    c = np.asarray(c, float); S, N = marco(eje, Z if abs(np.dot(uni(eje), Z)) < .9 else Y); e = uni(eje); r = (r, r, r) if np.isscalar(r) else r
    m.loft([ovalo(c + e*f*r[1], S, N, r[0]*math.sqrt(1 - f*f), r[2]*math.sqrt(1 - f*f), n=n, p=p, fase=giro_) for f in filas], col, mat, **k)

def aro(m, c, eje, r, g, col, mat='Bronce', n=14, n2=6, arriba=Y, desde=0.0, hasta=1.0, r2=None, jit=.02):
    c = np.asarray(c, float); S, N = marco(eje, arriba); e = uni(eje); r2 = r if r2 is None else r2; secs = []
    for i in range(n + 1):
        a = TAU*(desde + (hasta - desde)*i/n); o = S*math.cos(a)*r + N*math.sin(a)*r2; d = uni(o); secs.append(np.array([c + o + d*g*math.cos(b) + e*g*math.sin(b) for b in (TAU*(k + .5)/n2 for k in range(n2))]))
    m.loft(secs, col, mat, (hasta - desde < .999,)*2, jit=jit, jit_p=.02)

def disco(m, c, eje, r, h, col, mat='Madera', n=12, bisel=.25, col_canto=None, arriba=Y, jit=.03):
    c = np.asarray(c, float); S, N = marco(eje, arriba); e = uni(eje); cc = col if col_canto is None else col_canto; q = lambda z, f: np.array([c + e*z + (S*math.cos(a) + N*math.sin(a))*r*f for a in (TAU*(k + .5)/n for k in range(n))])
    m.loft([q(-h, 1 - bisel*.6), q(-h*.4, 1), q(h*.4, 1), q(h, 1 - bisel*.6)], lambda u, k, cen, nor: col if abs(np.dot(nor, e)) > .8 else cc, mat, jit=jit, jit_p=.03)

def tabla(m, a, b, w, g, n, col, mat='Madera', jit=.05, b_=.3):
    """Tablón de a hasta b: w = medio ancho, g = medio espesor, n = hacia dónde mira."""
    a, b = np.asarray(a, float), np.asarray(b, float); d = uni(b - a); n = uni(np.asarray(n, float) - d*np.dot(n, d)); m.caja((a + b)/2, np.cross(n, d), n, d, (w, g, np.linalg.norm(b - a)/2), col, mat, b=b_, jit=jit)

def piedra(m, c, r, col=None, mat='Barro', eje=Y, n=7):
    """Piedra de río: bola algo torcida."""
    c = np.asarray(c, float); az = m.az; r = (r, r, r) if np.isscalar(r) else r; e = uni(np.asarray(eje, float) + V(az.uniform(-.25, .25), az.uniform(-.1, .1), az.uniform(-.25, .25))); col = (P0, P2) if col is None else col; t = az.uniform(-.18, .18)
    bola(m, c, r, lambda u, k, q, nn: mz(col[1], col[0], lim_(.45 + t + .5*float(nn[1]))), mat, n=n, eje=e, filas=(-.93, -.55, .12, .66, .94), giro_=az.uniform(0, 1), jit=.05)

def musgo(m, p, n, r, cuantos=9, cols=(G0, G1, G2), alto=.55, mat='Pelo'):
    """Mata de musgo: puñado de mechones cortos que se abren desde un punto."""
    p, n = np.asarray(p, float), uni(n); S, N = marco(n, Y if abs(n[1]) < .9 else Z); az = m.az
    m.gema(p + n*r*.10, n, r*.80, r*.34, cols[2], mat, n=7, h2=r*.15, jit=.08)
    for i in range(cuantos):
        a = TAU*(i*.618 + az.uniform(-.06, .06)); f = math.sqrt((i + .5)/cuantos); o = S*math.cos(a) + N*math.sin(a); q = p + o*r*.62*f + n*r*.12*(1 - f); d = uni(n*(1.15 - .75*f) + o*(.25 + .9*f))
        m.mechon(q, d, r*(alto + .45*(1 - f))*az.uniform(.8, 1.2), r*.30, r*.16, cols[2] if i % 3 else cols[1], cols[0] if i % 4 == 0 else cols[1], arriba=n, perfil=((0, .8), (.4, 1), (1, .05)), mat=mat)

def hongo(m, b, d, h, r, col, mat='Pelo', pintas=True, abre=.62):
    """Hongo: pie curvo, sombrero con borde, laminillas claras debajo y pintas."""
    b, d = np.asarray(b, float), uni(d); q = b + d*h; m.tubo([b, b + d*h*.5 + V(0, h*.05, 0), q], [r*.30, r*.24, r*.22], [S1, S0], mat, n=7, jit=.04); S, N = marco(d, Z if abs(d[2]) < .9 else Y)
    m.loft([ovalo(q + d*r*y, S, N, r*w, r*w, n=11, p=2) for y, w in ((-.10, .40), (-.13, .92), (.00, 1.0), (.24, .90), (.46, .62), (.58, .30), (.61, .04))], lambda u, k, c, n_: S1 if np.dot(n_, d) < -.55 else mz(col[1], col[0], lim_(.35 + .7*float(np.dot(n_, d)))), mat, jit=.04)
    for i in range(5 if pintas else 0): a = TAU*(i*.41 + .1); f = (.50, .72, .30, .62, .44)[i]; o = S*math.cos(a) + N*math.sin(a); c = q + o*r*f*.98 + d*r*(.62 - .66*f*f); m.gema(c, uni(o*f*1.3 + d), r*(.13, .10, .15, .09, .12)[i], r*.05, S0, mat, n=6)

def hojita(m, p, d, L, w, arriba, c0, c1, dobla=(0, 0, 0), mat='Pelo'):
    m.mechon(p, d, L, w, w*.18, c0, c1, arriba=arriba, dobla=dobla, perfil=((0, .15), (.22, .82), (.5, 1), (.78, .62), (1, 0)), quilla=.6, mat=mat)

def nube(m, c, r, col, az, n=8, mat='Barro', k_=4):
    """Bocanada facetada: varias bolas pegadas."""
    c = np.asarray(c, float)
    for k in range(k_):
        o = V(0, 0, 0) if k == 0 else uni(V(az.uniform(-1, 1), az.uniform(-.5, .9), az.uniform(-1, 1)))*r*.55; q = r*(.80 if k == 0 else az.uniform(.42, .60)); bola(m, c + o, q, lambda u, kk, cc, nn: mz(col[1], col[0], .5 + .5*nn[1]), mat, n=n, eje=uni(V(az.uniform(-.5, .5), 1, az.uniform(-.5, .5))), filas=(-.96, -.62, .0, .62, .96), jit=.05)

def estrella(m, c, r, h, col, mat, puntas=5, hondo=.45, eje=Z):
    c = np.asarray(c, float); S, N = marco(eje, Y); e = uni(eje); P = [c + (S*math.sin(a) + N*math.cos(a))*(r if k % 2 == 0 else r*hondo) for k, a in enumerate(math.pi*k/puntas for k in range(2*puntas))]
    for k in range(2*puntas):
        for z in (1, -1):
            t = np.array([P[k], P[(k + 1) % (2*puntas)], c + e*h*z]); n = np.cross(t[1] - t[0], t[2] - t[0])
            if np.dot(n, e*z) < 0: t = t[::-1]; n = -n
            m.cara(t, uni(n), np.clip(np.asarray(col)*(1 + .10*(k % 2)), 0, 1), mat)

def espiral(c, S, N, r0, r1, vueltas, n=40, fase=0.0, sube=0.0, eje=None):
    """Puntos de una espiral plana de r0 (centro) a r1 (afuera)."""
    c = np.asarray(c, float); return [c + (S*math.cos(fase + TAU*vueltas*u) + N*math.sin(fase + TAU*vueltas*u))*(r0 + (r1 - r0)*u) + (eje*sube*u if eje is not None else 0) for u in np.linspace(0, 1, n)]

# ------------------------------------------------------------------------------ letras de un solo trazo (con tildes)
_O = [(.50, 1.0), (.18, .88), (.04, .60), (.04, .40), (.18, .12), (.50, 0), (.82, .12), (.96, .40), (.96, .60), (.82, .88), (.50, 1.0)]
TRAZOS = {'A': [[(.02, 0), (.50, 1.0), (.98, 0)], [(.20, .36), (.80, .36)]], 'B': [[(.10, 0), (.10, 1.0), (.58, 1.0), (.82, .80), (.58, .54), (.10, .54)], [(.58, .54), (.90, .30), (.62, 0), (.10, 0)]], 'C': [[(.92, .82), (.60, 1.0), (.22, .88), (.05, .55), (.08, .28), (.34, .02), (.68, .02), (.94, .20)]],
          'D': [[(.10, 0), (.10, 1.0), (.50, 1.0), (.88, .74), (.88, .26), (.50, 0), (.10, 0)]], 'E': [[(.88, 1.0), (.10, 1.0), (.10, 0), (.90, 0)], [(.10, .52), (.72, .52)]], 'F': [[(.88, 1.0), (.10, 1.0), (.10, 0)], [(.10, .52), (.72, .52)]], 'G': [[(.90, .82), (.62, 1.0), (.25, .92), (.05, .60), (.05, .36), (.25, .06), (.62, 0), (.90, .18), (.90, .48), (.56, .48)]],
          'H': [[(.10, 0), (.10, 1.0)], [(.90, 0), (.90, 1.0)], [(.10, .5), (.90, .5)]], 'I': [[(.50, 0), (.50, 1.0)]], 'Í': [[(.50, 0), (.50, .84)], [(.40, 1.04), (.72, 1.26)]], 'J': [[(.80, 1.0), (.80, .26), (.52, 0), (.20, .06), (.08, .28)]], 'L': [[(.12, 1.0), (.12, 0), (.88, 0)]], 'M': [[(.04, 0), (.10, 1.0), (.50, .36), (.90, 1.0), (.96, 0)]],
          'N': [[(.08, 0), (.08, 1.0), (.92, 0), (.92, 1.0)]], 'O': [_O], 'Ó': [[(x, y*.86) for x, y in _O], [(.42, 1.04), (.74, 1.26)]], 'P': [[(.10, 0), (.10, 1.0), (.62, 1.0), (.90, .78), (.62, .50), (.10, .50)]], 'Q': [_O, [(.60, .30), (.98, -.06)]], 'R': [[(.10, 0), (.10, 1.0), (.60, 1.0), (.88, .78), (.60, .52), (.10, .52)], [(.52, .52), (.92, 0)]],
          'S': [[(.90, .84), (.58, 1.0), (.20, .92), (.10, .70), (.36, .54), (.70, .44), (.92, .24), (.74, .04), (.40, 0), (.06, .16)]], 'T': [[(.02, 1.0), (.98, 1.0)], [(.50, 1.0), (.50, 0)]], 'U': [[(.08, 1.0), (.08, .30), (.30, .02), (.70, .02), (.92, .30), (.92, 1.0)]], 'V': [[(.02, 1.0), (.50, 0), (.98, 1.0)]], 'Z': [[(.04, 1.0), (.94, 1.0), (.04, 0), (.96, 0)]],
          '0': [_O], '1': [[(.22, .78), (.56, 1.0), (.56, 0)], [(.24, 0), (.88, 0)]], '2': [[(.08, .76), (.30, .98), (.66, .98), (.90, .74), (.80, .48), (.06, 0), (.94, 0)]], '3': [[(.08, .88), (.44, 1.0), (.84, .84), (.78, .60), (.42, .54), (.84, .44), (.92, .20), (.56, 0), (.06, .12)]],
          '!': [[(.50, 1.0), (.50, .32)], [(.50, .10), (.50, .02)]], '¡': [[(.50, .0), (.50, .68)], [(.50, .90), (.50, .98)]], '.': [[(.42, .0), (.58, .06)]], '?': [[(.10, .78), (.36, 1.0), (.72, .96), (.90, .72), (.52, .46), (.50, .28)], [(.50, .08), (.50, .0)]]}
def escribe(m, punto, texto, alto, ancho, paso, r, col, mat='Tinta', n=4):
    """Letras de tubo sobre cualquier superficie: punto(x, y) da el lugar."""
    x = -paso*(len(texto) - 1)/2
    for q in texto:
        if q != ' ': [m.tubo([punto(x + (a - .5)*ancho*(1 if q not in 'IÍ!¡.' else .8), (b - .5)*alto) for a, b in L], [r]*len(L), col, mat, n=n, jit=0) for L in TRAZOS[q]]
        x += paso
