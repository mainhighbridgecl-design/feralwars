"""La ropa y las armas del Husky siberiano: Ninja (la suya), Brujo y Berserker. Todo se pone y se saca por partes, en las cinco ranuras del juego: casco, armadura, pantalones,
zapatos y arma. Todo viene del mismo trineo, el que tiraba antes de ser ninja:

  Ninja       La cuerda roja es la del trineo: con ella amarra, trepa y jala. Al cinto lleva a Don Tronco, su doble: le pintó la cara él mismo y está convencido de que son iguales.
              La máscara no es para esconderse, es para acordarse de no hablar. Los cascabeles van amordazados con trapos. Los shuriken son copos de nieve de acero.
  Brujo       Su magia son los secretos que se guardó: los tiene en un frasco y brillan como la aurora. El báculo es un patín del trineo. El cuaderno tiene candado y perdió la llave.
  Berserker   Era el perro de punta y nunca aprendió a frenar: las hachas son los dos frenos del trineo, que arrancó de un tirón. El manto se lo hizo con el pelo que botó en primavera
              y el copete se le congeló un invierno y no se lo quitó más.

La cuerda roja está en las tres. pal(rareza, clase) cambia los colores: normal (gastado), superior (los de siempre), epico (amatista y oro) y legendario (la noche con su aurora).
"""
import math, random
import numpy as np
import husky_siberiano as H
from husky_siberiano import *
GR = copia('golden_retriever_ropa', golden_retriever=G)                                                                 # del Golden, solo los ayudantes: huella, telas que siguen al cuerpo, cuentas
huella, cuentas, PALMA, DEDOS_H = GR.huella, GR.cuentas, GR.PALMA, GR.DEDOS_H
# Las alturas de la ropa están escritas en las del primer Husky (cintura .885, hombro 1.286, cuello 1.45); ya() las lleva a este cuerpo.
KH = 1.24                                                                                                             # lo que va al hombro, más grande
def PC(g, y, k=0.0): return P_C(g, ya(y), k)
def torso_en(E):
    """La superficie del cuerpo ya posado: f(grados, altura, k) -> punto. k: cuánto se separa."""
    def f(g, y, k=0.0):
        y = ya(y); x = P_C(g, y, k) if y < 1.158 else P_T(g, y, k) if y > 1.220 else mz(P_C(g, y, k), P_T(g, y, k), (y - 1.158)/.062); w = suave((y - 1.09)/.22); return mz(E.mundo('Cadera', x), E.mundo('Torso', x), w)
    return f
GR.torso_en = torso_en
def PP_(E, g, y, k): return E.mundo('Pecho', V(math.sin(math.radians(g))*(.268 + k), ya(y), .034 + math.cos(math.radians(g))*((.226 if math.cos(math.radians(g)) > 0 else .240) + k)))      # la base del cuello

# ------------------------------------------------------------------------------ colores
M0, M1, M2, M3, M4 = c_('#e2b27e', '#b17c4c', '#815433', '#58381f', '#342013')                                           # madera
L0, L1, L2, L3 = c_('#c08a60', '#8a5a3c', '#5b3a2a', '#33211b')                                                       # cuero
K0, K1, K2 = c_('#fffdf6', '#ece6da', '#b9b2a8')                                                                      # corteza de abedul y lino
V0, V1, V2, V3 = c_('#dcf78c', '#92d44e', '#4e9c3d', '#2a5f30')                                                       # el sapo
AU = c_('#4dffa0', '#2fe0c8', '#4a9dff', '#9a5cff', '#ff5cc0')                                                        # la aurora, de abajo hacia arriba
def aurora(u):
    u = min(.9999, max(0.0, u))*(len(AU) - 1); i = int(u); return mz(AU[i], AU[i + 1], u - i)
def pal(r='superior', clase='ninja'):
    """E: la tela de la clase; R: lo rojo (bufanda, cuerda, arnés); T: los ribetes; A: acero; O: oro; I: hielo; P: la piel de los bordes; M: madera; Q: el pelo del manto."""
    g = globals(); g['RAREZA'] = r; q = lambda n, *h: g.update({n + str(i): x for i, x in enumerate(c_(*h))})
    sup = dict(ninja=('#98a6d6', '#5a69a4', '#374374', '#242d50', '#131930'), brujo=('#a6e6e2', '#4fa6ad', '#25707f', '#144858', '#0a2a38'), berserker=('#a9bccb', '#6b8499', '#455c71', '#2d3e50', '#18222e'))[clase]
    q('E', *dict(normal=('#b3b3b0', '#83847f', '#5f605d', '#434442', '#282928'), superior=sup, epico=('#dcc2ff', '#a478e4', '#7147b8', '#4b2d85', '#2a1852'), legendario=('#9fc4ff', '#4a62c4', '#27307c', '#141a4e', '#0a0d2c'))[r])
    q('R', *dict(normal=('#d8b0a0', '#a87566', '#7d5047', '#50322e'), superior=('#ff9c88', '#ee4b42', '#c12b36', '#7c1828'), epico=('#ffe9a6', '#ffc44c', '#cf8b28', '#80511a'), legendario=('#b8ffe0', '#3fe0b8', '#3b8fe8', '#5a3cc0'))[r])
    q('T', *dict(normal=('#c9bca4', '#978a72', '#665c4b'), superior=('#ff9c88', '#e0443e', '#9c2230'), epico=('#ffe9a6', '#f0b440', '#a06a20'), legendario=('#fff3a8', '#ffc640', '#c67f1c'))[r])
    q('A', *dict(normal=('#c6c8cc', '#8d9098', '#656872', '#464952', '#2a2c33'), superior=('#f2f9ff', '#b9c9df', '#8193b2', '#525f7e', '#2c344a'), epico=('#f6ecff', '#cfaef6', '#9a70d0', '#66429a', '#3a2162'), legendario=('#ffffff', '#f8eed8', '#e2cda2', '#b4966a', '#705a3a'))[r])
    q('O', *dict(normal=('#d2bb95', '#a88a5e', '#7a6040', '#4d3b27'), superior=('#fff2ae', '#ffd05a', '#dc982e', '#8b571a'), epico=('#fff2ae', '#ffcb55', '#d8922c', '#85521a'), legendario=('#fffbd6', '#ffdf6e', '#f2ad32', '#a8681c'))[r])
    q('I', *dict(normal=('#e6eef2', '#b3c4cc', '#83979f', '#596a72', '#374349'), superior=('#f4feff', '#b8eeff', '#68c8f2', '#2f88c8', '#1a4d86'), epico=('#fcf2ff', '#e2bcff', '#b07af2', '#7042c6', '#3e227c'), legendario=('#f0fff8', '#a8ffdc', '#4fe4d0', '#3f9ff0', '#5a48c8'))[r])
    q('P', *dict(normal=('#dcd8d0', '#aaa69e', '#77746e'), superior=('#ffffff', '#dfe5f0', '#a4afc4'), epico=('#ffffff', '#e8dcf8', '#b09cd0'), legendario=('#ffffff', '#fff4dc', '#e0c890'))[r])
    q('M', *(('#fffaf0', '#f0e2c4', '#c9ad7e', '#8d6f48', '#5c4630') if r == 'legendario' else ('#e2b27e', '#b17c4c', '#815433', '#58381f', '#342013')))
    for i, x in enumerate((B1, N0, N1, N2, N3)): g[f'Q{i}'] = x if r != 'legendario' else mz(x, O0, .35) if i < 4 else mz(x, O2, .45)      # el pelo del manto: en el legendario le entró la luz
    g['GEMA'] = dict(normal='Aurora2', superior='Aurora1', epico='GemaE', legendario='Sol')[r]; GR.pal(r, 'chaman')
    for i in range(5): setattr(GR, f'E{i}', g[f'E{i}'])
pal()
def materiales_ropa(m): GR.materiales_ropa(m); m.material('Tinta', (.60, .60, .60), rug=.9); m.material('HieloR', (.42, .50, .56), emis=tuple(np.array(I2)*.34), fuerza=.9, rug=.1, met=.4)
sube = lambda n, a=.45, y=.45, z=.20: min(1, max(0, a + y*n[1] + z*n[2]))
tela_ = lambda n, a=.42: mz(E4, E2, sube(n, a, .50, .22))
rojo = lambda n, a=.45: mz(R3, R1, sube(n, a, .50, .20))
rojo_ = lambda u, k, c, n: rojo(n, .5)
lino = lambda n, a=.52: mz(K2, K0, sube(n, a, .40, .25)) if RAREZA != 'legendario' else mz(O2, O0, sube(n, a, .4, .2))
cuero = lambda n, a=.42: mz(L3, L1, sube(n, a, .50, .18))
def oro(u, k, c, n): return mz(O2, O1, min(1, max(0, .55 + .6*n[1])))
def acero_(n, a=.44): return mz(A4, A1, sube(n, a, .50, .16))
def chapa_ac(base=.44, canto=.009): return lambda u, v, p, n, d: A0 if d < canto else acero_(n, base)
ESC_T = (math.radians(1)*.28, 1.0)
FIB = lambda g: ((g + 180) % 360) - 180

# ------------------------------------------------------------------------------ ayudantes
def banda(m, s, L, w, g, col, mat='Cuero', n=6, canto=None, jit=.05):
    """Una correa plana que sigue una línea de la superficie s(u, v)."""
    L = linea(L, n=n); S = []
    for i, q in enumerate(L):
        p, nn = s(*q); a, b = s(*L[max(0, i - 1)])[0], s(*L[min(len(L) - 1, i + 1)])[0]; t = uni(b - a); nn = uni(nn - t*np.dot(nn, t)); W = np.cross(nn, t); ww = w(i/(len(L) - 1)) if callable(w) else w; S.append((p, t, nn, W, ww))
    m.loft([np.array([p + W*ww, p + W*ww*.82 + nn*g, p - W*ww*.82 + nn*g, p - W*ww, p - nn*.004]) for p, t, nn, W, ww in S], (lambda u, k, c, nn: canto if canto is not None and k in (0, 2) else col(u, k, c, nn) if callable(col) else col), mat, jit=jit); return S
def cinta(m, P, N, w, g, col, mat='Tela', nx=5, jit=.04, onda_=0.0):
    """Un paño largo y angosto a lo largo de P, que mira hacia N."""
    K = len(P); F = []
    for i in range(K):
        d = uni(P[min(K - 1, i + 1)] - P[max(0, i - 1)]); n = np.asarray(N[i] if isinstance(N, list) else N, float); n = uni(n - d*np.dot(n, d)); s = np.cross(n, d); ww = w(i/(K - 1)) if callable(w) else w; F.append([(P[i] + s*ww*x + n*onda_*math.cos(x*3.1 + i*.9), n) for x in np.linspace(-1, 1, nx)])
    tela(m, F, g, col, mat, jit); return F
def hojilla(m, p, d, n, L, w, g, c0, c1, perfil=((0, .75), (.30, 1.0), (.72, .62), (1, .03)), mat='Metal', dobla=0.0):
    """Una hoja de acero de cuatro caras: canto claro y lomo oscuro."""
    p = np.asarray(p, float); d = uni(d); n = uni(np.asarray(n, float) - d*np.dot(n, d)); s = np.cross(n, d); S = []
    for u, f in perfil: c = p + d*L*u + s*dobla*L*u*u; S.append(np.array([c + s*w*f, c + n*g*f, c - s*w*f, c - n*g*f]))
    m.loft(S, lambda u, k, c, nn: c1 if k in (0, 3) else c0, mat, jit=.03)
def copo(m, f, u0, v0, r, esc=(1, 1), alza=0.0, col=None, mat='Metal', alto=.010, pata=True, col2=None):
    """Su emblema: un copo de nieve de seis puntas con la huella al medio."""
    col = O1 if col is None else col; q = lambda P: [(u0 + x*r/esc[0], v0 + y*r/esc[1]) for x, y in P]; r_in = .40 if pata else .12
    for k in range(6):
        a = math.pi/6 + k*math.pi/3; c, s = math.cos(a), math.sin(a); ro = lambda P: [(x*c - y*s, x*s + y*c) for x, y in P]
        relieve(m, f, q(ro([(r_in, -.055), (.80, -.050), (1.0, 0), (.80, .050), (r_in, .055)])), [(0, 0), (.45, alto)], col, mat, alza, esc=esc)
        for t, L in ((.60, .30), (.80, .17)):
            for z in (1, -1): b = z*math.radians(56); ex, ey = math.cos(b), math.sin(b); relieve(m, f, q(ro([(t - ey*z*.040, ex*z*.04*0), (t + ex*L, ey*L), (t + .075, z*.01)])), [(0, 0), (.4, alto*.8)], col, mat, alza, esc=esc)
    if pata: huella(m, f, u0, v0 - .02*r/esc[1], r*.34, col if col2 is None else col2, esc, alza, mat, alto)
def copo_acero(m, c, n, r=.170, arriba=Y, veneno=True, g=.012):
    """Un shuriken: un copo de nieve de acero. No hay dos iguales, dice él. En las puntas, el veneno del sapo."""
    c = np.asarray(c, float); n = uni(n); S, N = marco(n, arriba)
    for k in range(6):
        a = math.pi/6 + k*math.pi/3 + .04*math.sin(k*2.1); e = S*math.cos(a) + N*math.sin(a); la = np.cross(n, e); hojilla(m, c + e*r*.10, e, n, r*.92, r*.105, g, A2, A0, ((0, .9), (.25, 1.0), (.62, .72), (.82, .50), (1, .02)))
        for t, L in ((.44, .40), (.68, .24)):
            for z in (1, -1): hojilla(m, c + e*r*t, uni(e*.62 + la*z*.80), n, r*L, r*.060, g*.8, A2, A0, ((0, .8), (.35, 1), (1, .03)))
        if veneno: m.gema(c + e*r*.98, e, r*.050, r*.085, V(1, 1, 1), 'Veneno', n=6)
    aro(m, c, n, r*.150, r*.052, O1, n=12, n2=6)

# ------------------------------------------------------------------------------ la cabeza por fuera, para lo que va encima
_CZ = [q[0] for q in CRANEO]
def seccion(z): return [float(np.interp(z, _CZ, [q[i] for q in CRANEO])) for i in (1, 2, 3, 4)]
def domo(k, cae=0.0):
    """La cabeza por fuera: (vuelta, z). vuelta: 0 = su izquierda, 90 = arriba, 180 = su derecha; negativa, bajo la mejilla."""
    def p(t, z):
        y, a, b, c = seccion(max(-.255, z)); at = min(1.0, max(0.0, (-.255 - z)/.10)); kk = k*(1 - at*.25); a, b, c = a*(1 - at*.92), b*(1 - at*.92), c*(1 - at*.92); co, si = math.cos(math.radians(t)), math.sin(math.radians(t)); r = (abs(co)**2.1 + abs(si)**2.1)**(-1/2.1); return h_(co*r*(a + kk*(1 - at)), y + si*r*((b if si > 0 else c) + kk*(1 - at)) - cae*max(0, -z - .1), z - k*at*.9)
    return superficie(p, lambda t, z: h_(0, .02, min(.10, z)))
def filo(t): return .118 - .110*abs(math.cos(math.radians(t)))**1.6 + .030*max(0, -math.sin(math.radians(t)))
def capuchon(m, col, k=.042, borde=None, piel=True, fondo=-.335, atras=0.0, abre=44):
    """La capucha: deja afuera la cara, el pico gris de la frente y las orejas. El borde, de su propio pelo de invierno."""
    m.pieza('Casco', h_(0, .20, -.05), 'Cabeza'); f = domo(k, .10); ts = np.linspace(-abre, 180 + abre, 31); filo_ = lambda t: filo(t) - atras*(1 - .35*gau(t, 90, 30)); ss = np.linspace(0, 1, 13); F = []
    for s in ss: F.append([(lambda q, w: (q[0] + q[1]*w, q[1]))(f(t, mz(filo_(t), fondo, s)), .010*math.sin(s*9 + math.radians(t)*5)*min(1, s*4)) for t in ts])
    tela(m, F, .012, col, 'Tela', jit=.04); P = [f(t, filo_(t)) for t in ts]
    m.tubo([p + n*.012 for p, n in P], [.0150]*len(P), borde if borde is not None else (lambda u, kk, c, n: rojo(n)), 'Tela', n=6)
    if RAREZA == 'legendario': m.tubo([p + n*.034 + Z*.012 for p, n in P], [.0090]*len(P), V(1, 1, 1), 'Aurora2', n=5, jit=0)
    for sg in (1, -1):                                                                                                   # el ojal de cada oreja
        A = V(sg*.176, .150, -.034); su = uni(V(sg*.20, 1, -.06)); mi = uni(V(sg*.30, .05, 1)); aro(m, h_(*(A + su*.138)) - mi*.034, su, .120, .0150, T1, 'Tela', n=18, n2=6, arriba=mi, r2=.082)
    q, nq = f(0, fondo)[0]*V(0, 1, 1), uni(V(0, -.35, -1)); bola(m, q + nq*.004, (.056, .050, .040), rojo_, 'Tela', n=10); aro(m, q - nq*.012, nq, .052, .016, T1, 'Tela', n=14, n2=6)
    for i, (x, L_) in enumerate(((-.5, .150), (.35, .120))): cinta(m, [q + nq*(.030 + .03*u) + V(x*.12*u, -L_*u, 0) for u in np.linspace(0, 1, 5)], nq, .020, .008, rojo_, 'Tela', nx=3)
    if piel:
        az = random.Random(44)
        for j, (dz, L, w) in enumerate(((-.004, .098, .028), (.006, .080, .024))):
            for i, t in enumerate(np.linspace(-44, 224, 38 - 3*j)):
                p, n = f(t + az.uniform(-2, 2), filo(t) + dz); m.mechon(p + n*.006, uni(n*(.95 - .35*j) + Z*(.55 + .35*j) + np.cross(n, Z)*az.uniform(-.45, .45) - Y*.12), L*az.uniform(.92, 1.45), w, .012, P2, P0 if (i + j) % 3 else P1, arriba=uni(Z - n*.4), dobla=tuple(Z*-.10 + n*.05), quilla=.5, perfil=((0, .6), (.35, 1), (.72, .66), (1, .03)), jit_p=.05)
    return f

# ============================================================================== NINJA
def cinta_ninja(m, E=None, viento=V(0, 0, 0)):
    """La cinta de la frente, con su placa de acero: deja libres las orejas y el antifaz. Las dos puntas se le van con el viento."""
    m.pieza('Casco', h_(0, .20, -.05), 'Cabeza'); f = domo(.030); z_ = lambda t: .168 - .270*abs(math.cos(math.radians(t)))**1.7; ts = np.linspace(-14, 194, 33); w = lambda t: .034 + .010*gau(t, 90, 40)
    S = []
    for t in ts: q = [f(t, z_(t) + d) for d in (w(t), w(t)*.8, -w(t)*.8, -w(t))]; S.append(np.array([q[0][0] - q[0][1]*.012, q[1][0] + q[1][1]*.010, q[2][0] + q[2][1]*.010, q[3][0] - q[3][1]*.012]))
    m.loft(S, lambda u, k, c, n: rojo(n, .5) if k == 1 else R2, 'Tela', jit=.04)
    g_ = superficie(lambda x, y: (lambda q: q[0] + q[1]*.020)(f(90 - x*60/.34, z_(90 - x*60/.34) - y)), lambda x, y: h_(0, .02, .02)); es = (1, 1)      # la placa
    chapa(m, g_, linea([(-.135, .040, 1), (0, .050), (.135, .040, 1), (.146, -.034, 1), (0, -.050), (-.146, -.034, 1)], cerrada=True, n=4), du=.05, dv=.04, grosor=.016, col=chapa_ac(.52), esc=es); ribete(m, g_, linea([(-.135, .040, 1), (0, .050), (.135, .040, 1), (.146, -.034, 1), (0, -.050), (-.146, -.034, 1)], cerrada=True, n=4), .0070, O1, cerrada=True, n=5, alza=.010, esc=es)
    copo(m, lambda x, y: (lambda q: (q[0] + q[1]*.017, q[1]))(g_(x, y)), 0, 0, .042, col=I1, mat='HieloR', alto=.008, pata=False); [m.gema(*(lambda q: (q[0] + q[1]*.017, q[1]))(g_(x, y)), .0095, .007, O1, 'Metal', n=7) for x, y in ((-.112, .018), (.112, .018), (-.118, -.014), (.118, -.014))]
    if RAREZA == 'legendario': m.tubo([q[1] + V(0, .004, 0) for q in S], [.0080]*len(S), V(1, 1, 1), 'Aurora2', n=5, jit=0)
    q, nq = f(270, -.235)[0], None
def nudo_cinta(m, E, d):
    """El nudo en la nuca y las dos puntas, al viento."""
    q0 = h_(0, .060, -.330); q = E.mundo('Cabeza', q0); n = E.giro('Cabeza', -Z); vi = np.asarray(d.get('viento', V(0, 0, 0)), float); m.pieza('CintaNudo', (0, 0, 0)); bola(m, q, (.046, .038, .036), rojo_, 'Tela', n=9)
    for i, (x, L_) in enumerate(((-.55, .46), (.40, .38))):
        P = [q + n*(.02 + .30*L_*math.sin(u*1.5)) + E.giro('Cabeza', X)*(x*.36*u + .02*math.sin(u*7 + i)) - Y*(L_*u**1.25*.92) + vi*u*u*1.2 for u in np.linspace(0, 1, 11)]; cinta(m, P, uni(n + V(0, .3, 0)), lambda u: .026 + .014*u, .010, lambda u, v, c, nn: rojo(nn, .5) if u < .88 else (T0 if RAREZA == 'legendario' else K1), 'Tela', nx=5, onda_=.006)
def pechera(m, E, y0=1.090, y1=1.345, abre=50, k=.050):
    """El pelo del pecho, que se le sale por el escote. No hay chaqueta que lo aguante."""
    f = torso_en(E); m.pieza('Pechera', (0, 0, 0)); az = random.Random(141); s0 = superficie(lambda g, y: f(g, y, k), lambda g, y: f(g, y, -.2)); F = 7
    for j in range(F):
        y = mz(y1, y0 + .035, j/(F - 1)); lim = abre*((y - y0)/(y1 - y0))**.8; n = max(1, int(round(lim*2/13)))
        for i in range(n):
            g = ((i + .5)/n*2 - 1)*lim*.92 + az.uniform(-1.5, 1.5); p, nn = s0(g, y); a, b = BLANCO[(i + j) % 3]; onda(m, p - nn*.030, uni(-Y*.62 + nn*.66), uni(-Y + nn*.20), nn, .205*az.uniform(.92, 1.10)*(1 - .25*(j == F - 1)), .068, .032, a, b, riz=.03, fase=j*1.9 + i, perfil=PUA, jit_p=.05)
MASC = ((.150, -.080, .268, .118, .192), (.220, -.098, .248, .114, .182), (.300, -.104, .227, .104, .172), (.365, -.106, .204, .090, .156), (.415, -.112, .175, .064, .132), (.455, -.116, .141, .058, .106), (.486, -.122, .102, .045, .076), (.506, -.130, .062, .029, .050), (.517, -.136, .016, .009, .015))
def mascara(m):
    """La máscara, arriba: solo para pelear. Le deja libre la nariz."""
    m.pieza('Mascara', h_(0, -.10, .30), 'Cabeza'); f = lambda z, a, b, c, y, n=28: ovalo(h_(0, y, z), X, Y, a, b, c, n=n, p=2.25, fase=.5); S = [f(z, a + .006*math.sin(i*2.3), b, c, y) for i, (z, y, a, b, c) in enumerate(MASC)]; m.loft(S, lambda u, k, c, n: tela_(n, .40), 'Tela', (False, True), jit=.05); m.loft([S[0] + (S[0] - S[0].mean(0))*.0, S[0] + (S[0].mean(0) - S[0])*.05 + Z*.004], E4, 'Tela', (False, False))
    for q, r in ((S[0], .0135),): P = list(q) + [q[0]]; m.tubo(P, [r]*len(P), lambda u, k, c, n: rojo(n), 'Tela', n=5, tapas=(False, False))
    ms = lambda z: [float(np.interp(z, [q[0] for q in MASC], [q[i_] for q in MASC])) for i_ in (1, 2, 3, 4)]; g_ = superficie(lambda t, z: (lambda y, a, b, c: h_(math.cos(math.radians(t))*a, y + math.sin(math.radians(t))*(b if t > 0 else c), z))(*ms(z)), lambda t, z: h_(0, ms(z)[0], z - .05)); [copo(m, g_, t, .335, .048, (math.radians(1)*.19, 1.0), .002, T1, 'Tela', .006, pata=False) for t in (-6, 186)]
    for z, dy in ((.235, 0), (.290, 0), (.345, 0)):                                                                      # las arrugas de tanto subirla y bajarla
        y, a, b, c = [float(np.interp(z, [q[0] for q in MASC], [q[i_] for q in MASC])) for i_ in (1, 2, 3, 4)]; m.tubo([h_(math.cos(t)*(a + .002), y + math.sin(t)*((b if math.sin(t) > 0 else c) + .002), z + .012*math.sin(t*3 + z*40)) for t in np.linspace(-.75, 3.89, 22)], [.0070]*22, E3 if RAREZA != 'legendario' else E2, 'Tela', n=4)
    for sg in (1, -1): P = [h_(sg*(math.sin(math.radians(q))*.350), -.118 + .10*(q - 44)/80, .02 + math.cos(math.radians(q))*.268) for q in np.linspace(46, 80, 6)]; cinta(m, P, [uni(p - h_(0, -.03, .02)) for p in P], .016, .009, lambda u, v, c, n: tela_(n, .5), 'Tela', nx=3)

def jaqueta(m, E, d):
    """Chaqueta cruzada, acolchada y sin mangas: el frío es de otros. El escote lo abre su propio pecho."""
    f = torso_en(E); s0 = superficie(lambda g, y: f(g, y, .042), lambda g, y: f(g, y, -.2)); GR.tunica(m, E, .848, 1.410, .036, lambda y, g, n: tela_(n), 'Jaqueta', amp=.006, pliegues=14, n=48, filas=12); lim = lambda y: float(np.interp(y, (1.09, 1.20, 1.32, 1.43), (0, 24, 44, 62)))
    m.pieza('Solapas', (0, 0, 0)); banda(m, s0, [(-64, 1.430), (-46, 1.325), (-25, 1.200), (-2, 1.090), (20, 1.010)], .038, .014, lambda u, k, c, n: tela_(n, .60), 'Tela', canto=T1); banda(m, superficie(lambda g, y: f(g, y, .052), lambda g, y: f(g, y, -.2)), [(64, 1.430), (46, 1.325), (25, 1.200), (2, 1.090), (-24, 1.000), (-48, .920)], .042, .015, lambda u, k, c, n: tela_(n, .60), 'Tela', canto=T1)
    P = []
    for j, y in enumerate(np.arange(.945, 1.345, .058)):
        for i in range(17):
            g = FIB(360/17*(i + (.5 if j % 2 else 0)))
            if abs(g) < lim(y) + 14 or (y < 1.09 and abs(g - (y - 1.09)*300) < 13): continue
            p, n = s0(g, y); P += [(p + n*.002, n, Y), (p + n*.002, n, np.cross(Y, n))]
    costura(m, P, .0150, .0042, E0 if RAREZA != 'legendario' else O1, 'Tela')
    for sg in (1, -1):                                                                                                   # la sisa: un cordón rojo donde iría la manga
        H_ = E.pos['Brazo' + 'ID'[sg > 0]]; c = H_ - X*sg*.150 + Y*.010; m.tubo([c + V(sg*.030*math.sin(a), math.sin(a)*.176, math.cos(a)*.186) for a in np.linspace(0, 2*math.pi, 29)], [.0180]*29, lambda u, k, cc, n: rojo(n, .5), 'Tela', n=6, tapas=(False, False))
    pechera(m, E)
def cuerda_pecho(m, E):
    """La cuerda roja del trineo, cruzada: es la que sujeta a Don Tronco."""
    f = torso_en(E); m.pieza('CuerdaPecho', (0, 0, 0)); L = linea([(-64, 1.415), (-40, 1.325), (-14, 1.215), (12, 1.110), (40, 1.010), (72, .935), (110, .965), (146, 1.060), (180, 1.180), (214, 1.300), (248, 1.400), (296, 1.415)], n=5)
    for k_, dy in ((.092, 0), (.090, .028)): cuerda(m, [f(g, y + dy, k_ if abs(FIB(g)) < 75 else k_ - .024) for g, y in L], .0195, R1, R2, n=6)
def al_hombro(m, l, H_): m.en('Hombrera' + l) if 'Hombrera' + l in m.piezas else m.pieza('Hombrera' + l, H_, 'Hombro' + l)
def sode(m, sg=1):
    """La hombrera de tres láminas, amarradas con cordón. Una sola: la otra, dice, era para el hermano."""
    l = 'D' if sg > 0 else 'I'; H_ = HOMBRO*V(sg, 1, 1); br = uni(CODO*V(sg, 1, 1) - H_); al_hombro(m, l, H_); ex = uni(V(sg, .10, 0) - br*np.dot(V(sg, .10, 0), br)); la = np.cross(br, ex)*sg; es = (math.radians(1)*.18, 1.0); pass
    for j, (h0, h1, r0, r1, w) in enumerate([tuple(q*KH for q in z[:4]) + z[4:] for z in ((.300, .195, .222, .204, 56), (.210, .095, .214, .194, 62), (.110, -.040, .202, .150, 70))]):
        f = superficie(lambda g, h, r0=r0, r1=r1, h0=h0, h1=h1: H_ + (ex*math.cos(math.radians(g)) + la*math.sin(math.radians(g)))*mz(r1, r0, (h - h1)/(h0 - h1)) + br*(h - .060*(1 - math.cos(math.radians(g)))), lambda g, h: H_ + br*h); B = linea([(-w, h0, 1), (0, h0 + .014), (w, h0, 1), (w*.96, h1, 1), (0, h1 - .008), (-w*.96, h1, 1)], cerrada=True, n=4); chapa(m, f, B, du=11, dv=.05, grosor=.014, col=chapa_ac(.42 + .05*j), esc=es); ribete(m, f, linea([(-w, h0, 1), (0, h0 + .014), (w, h0, 1)], n=5), .0105, O1, alza=.002, esc=es, paso=.05, n=5)
        costura(m, [(*f(g, h0 - .056 + dy), uni(-br + la*z*.5)) for g in range(-int(w) + 12, int(w) - 6, 18) for dy, z in ((-.014, 1), (.014, -1))], 0.0205, .0080, R1, 'Tela')
    c = H_ + uni(ex*.62 - br*.78)*.196; n_ = uni(ex*.62 - br*.78); s_, t_ = marco(n_, Y); f = superficie(lambda x, y: c + s_*x + t_*y - n_*2.0*(x*x + y*y), lambda x, y: c - n_*.2); chapa(m, f, [(.132*math.cos(a), .132*math.sin(a)) for a in np.linspace(0, 2*math.pi, 21)[:-1]], du=.05, dv=.05, grosor=.014, col=chapa_ac(.52)); ribete(m, f, [(.127*math.cos(a), .127*math.sin(a)) for a in np.linspace(0, 2*math.pi, 21)[:-1]], .0085, O1, cerrada=True, n=5, alza=.002); huella(m, f, 0, -.004, .078, O1, alza=.002, alto=.010)
def hombro_tela(m, sg, col=None):
    l = 'D' if sg > 0 else 'I'; H_ = HOMBRO*V(sg, 1, 1); al_hombro(m, l, H_); bola(m, H_ + V(-sg*.006, -.006, 0), (.176, .172, .174), lambda u, k, c, n: tela_(n) if col is None else col(n), 'Tela', n=14, jit=.04)
def brazal_ninja(m, sg):
    """En el brazo de la espada, vendas; en el otro, varillas de acero amarradas."""
    l = 'D' if sg > 0 else 'I'; C, W = (q*V(sg, 1, 1) for q in (CODO, MUNECA)); e = uni(W - C); m.en('Antebrazo' + l); f = alrededor(C, W, V(sg, .35, -.35), lambda g, t: G.RA(t) + .020); S, N = marco(e, V(sg, .35, -.35))
    for i, t in enumerate(np.arange(.16, .98, .092)): r = G.RA(t) + .015; q = lambda tt, r_: np.array([p + e*.016*(1 if i % 2 else -1)*np.dot(uni(p - mz(C, W, tt)), S) for p in ovalo(mz(C, W, tt), S, N, r_, r_, n=13, p=2.2, fase=.5)]); m.loft([q(t - .058, r - .013), q(t - .040, r + .001), q(t + .040, r - .001), q(t + .058, r - .014)], (lambda u, k, c, n: lino(n, .60)) if i % 2 else (lambda u, k, c, n: lino(n, .44)), 'Tela', jit=.05)
    if sg > 0:
        for g in (-46, 0, 46, 92, -92): P = [f(g, t) for t in np.linspace(.20, .90, 6)]; m.loft([np.array([p + uni(np.cross(n, e))*.019*k, p + n*.013*k + uni(np.cross(n, e))*.008*k, p + n*.013*k - uni(np.cross(n, e))*.008*k, p - uni(np.cross(n, e))*.019*k]) for (p, n), k in zip(P, (.4, 1, 1, 1, 1, .4))], lambda u, k, c, n: A0 if k in (0, 2) else acero_(n, .5), 'Metal', jit=.03)
        for t in (.30, .56, .82): P = [mz(C, W, t) + (f(g, t)[0] - mz(C, W, t))*1.075 for g in np.linspace(0, 360, 19)]; m.tubo(P, [.0140]*19, R1, 'Tela', n=6, tapas=(False, False))
    else:
        for k_ in range(2): P = []; [P.append(mz(C, W, t) + (f(a, t)[0] - mz(C, W, t))*.985) for t, a in zip(np.linspace(.18, .94, 40), np.linspace(0, 760, 40) + 180*k_)]; m.tubo(P, [.0085]*40, R1, 'Tela', n=5)
def obi(m, nudo=True):
    """La faja, ancha y roja, con el nudo a un lado."""
    m.pieza('Cinto', (0, ya(.885), -.005), 'Cadera'); col = lambda u, k, c, n: rojo(n, .42); an = lambda y, k, z=0: np.array([PC(g, y + z*math.sin(math.radians(g)), k) for g in np.linspace(0, 360, 41)[:-1]])
    for y0, y1, k0 in ((.812, .862, .050), (.852, .906, .056)): m.loft([an(y0, k0 - .012, .008), an(y0 + .008, k0, .008), an(y1 - .008, k0 + .002, .008), an(y1, k0 - .012, .008)], col, 'Tela', (False, False), jit=.05)
    if not nudo: return
    d = polar(24); a = PC(24, .868, .070); s = uni(np.cross(Y, d)); bola(m, a + d*.012, (.044, .038, .034), lambda u, k, c, n: rojo(n, .5), 'Tela', n=10)
    for x, L, w, t in ((-.040, .270, .036, -.10), (.030, .215, .034, .22)): P = [a + d*.016 + s*(x*.3 + (x + t*.35)*u) - Y*L*u + d*(.045*u + .012*math.sin(u*5)) for u in np.linspace(0, 1, 8)]; cinta(m, P, d, lambda u, w=w: w*(.72 + .28*u), .009, lambda u, v, c, n: rojo(n, .5) if u < .82 else T0 if RAREZA == 'legendario' else K1, 'Tela')
def frasco_sapo(m, a, d, s, k=1.0):
    """El veneno se lo regaló un sapo. El frasco también es un sapo."""
    c = a - Y*.080*k + d*.050*k; li = lambda u, kk, cc, n: mz(V3, V1, sube(n, .42, .5, .15)); m.loft([ovalo(c + Y*y*k, s, d, w*k, t*k, n=14, p=2.3, fase=.5) for y, w, t in ((-.086, .046, .040), (-.076, .080, .066), (-.040, .100, .082), (.000, .096, .080), (.036, .078, .066), (.058, .050, .044))], li, 'Metal', jit=.04)
    m.loft([ovalo(c + (d*.060 - Y*.030 + Y*y)*k, s, d, w*k, .030*k, n=12, p=2.2, fase=.5) for y, w in ((-.045, .040), (-.030, .060), (.010, .064), (.028, .050))], lambda u, kk, cc, n: mz(V1, V0, sube(n)), 'Metal', jit=.03)
    for z in (1, -1):
        e = c + (s*z*.050 + Y*.048 + d*.034)*k; bola(m, e, (.030*k, .028*k, .028*k), li, 'Metal', n=10); n_ = uni(d + s*z*.35 + Y*.10); m.gema(e + n_*.022*k, n_, .021*k, .010*k, O1, 'Metal', n=10); m.trazo([(e + n_*.032*k + s*x*k, n_) for x in (-.014, 0, .014)], .0055*k, .003, U2, 'Piel', lambda w: 1); bola(m, c + (s*z*.074 - Y*.080 + d*.030)*k, (.034*k, .016*k, .030*k), li, 'Metal', n=8)
    m.trazo([(c + (s*x*.056 + Y*(.010 - .016*(1 - x*x)) + d*(.092 - .022*x*x))*k, uni(d + s*x*.4)) for x in np.linspace(-1, 1, 9)], .0060*k, .003, V3, 'Piel', lambda w: 1); [m.gema(c + (s*x + Y*y + d*z)*k, uni(d*z*8 + s*x*4), .010*k, .004*k, V0, 'Metal', n=7) for x, y, z in ((-.074, .004, .052), (.080, -.022, .046), (.070, .022, .040))]
    m.tubo([c + Y*.050*k, c + Y*.104*k], [.030*k, .034*k], M1, 'Cuero', n=9); aro(m, c + Y*.060*k, Y, .038*k, .0085*k, R1, 'Tela', n=14, n2=5)
def cascabeles(m, a, d, s, k=1.0):
    """Los del trineo. Un ninja no puede sonar, así que los amordazó con trapos; uno por uno, pidiéndoles perdón."""
    P = [a + Y*.01, a - Y*.10*k + d*.030*k, a - Y*.21*k + d*.028*k, a - Y*.32*k + d*.016*k]; cl = [(i/3, p) for i, p in enumerate(P)]; cinta(m, [curva(cl, u) for u in np.linspace(0, 1, 9)], d, .026*k, .009, lambda u, v, c, n: cuero(n, .5), 'Cuero')
    for u in (.24, .56, .88):
        c = curva(cl, u) + d*.042*k; bola(m, c, (.040*k, .040*k, .040*k), lambda uu, kk, cc, n: mz(O3, O1, sube(n, .45, .5, .2)), 'Metal', n=12); aro(m, c, uni(Y + s*.35), .0410*k, .0105*k, R1, 'Tela', n=16, n2=5); q = c + d*.036*k + Y*.004; bola(m, q, (.016*k, .014*k, .012*k), R1, 'Tela', n=7); [m.mechon(q, uni(s*z - Y*.55 + d*.25), .046*k, .014*k, .005, R2, R0, arriba=d, quilla=.5, perfil=((0, .5), (.6, 1), (1, .7)), mat='Tela') for z in (1, -1)]
def colgados_ninja(m):
    d = polar(62); frasco_sapo(m, PC(62, .858, .060), d, uni(np.cross(Y, d)), 1.06)
    d = polar(112); cascabeles(m, PC(112, .862, .062), d, uni(np.cross(Y, d)), .92)
    d = polar(-54); a = PC(-54, .850, .066); s = uni(np.cross(Y, d)); disco(m, a - Y*.012 + d*.012, d, .044, .010, L2, 'Cuero', n=14, col_canto=L1); [copo_acero(m, a - Y*(.082 + .004*i) + d*(.036 + .020*i) + s*(.018*(1 - 2*i)), uni(d + Y*.12), .094, Y + s*(.2 - .4*i), veneno=False, g=.007) for i in range(2)]
    d = polar(-104); a = PC(-104, .862, .062); s = uni(np.cross(Y, d))                                                 # el kunai y el resto de la cuerda
    for i, r in enumerate((.080, .070, .076)): cuerda(m, [a - Y*.080 + d*(.020 + .022*i) + (s*math.cos(t)*.86 + Y*math.sin(t))*r for t in np.linspace(0, 2*math.pi, 21)], .0125, R1, R2, n=6)
    q = a - Y*.150 + d*.046; m.tubo([q, q - Y*.050], [.013, .013], L3, 'Cuero', n=7); aro(m, q + Y*.012, d, .020, .0065, A2, n=12, n2=5); hojilla(m, q - Y*.050, -Y, d, .165, .034, .012, A4, A1, ((0, .5), (.22, 1), (1, .03)))
def faldones_ninja(m):
    """Cuatro paños sobre el pantalón. El de adelante lleva su emblema."""
    for i, (g, w0, w1, L) in enumerate(((0, .108, .130, .430), (180, .112, .134, .330), (52, .092, .114, .310), (-52, .092, .114, .310))):
        dd = polar(g); A_ = PC(g, .840, .044); s_ = uni(np.cross(Y, dd)); m.pieza(f'Faldon{i}', A_, 'Cadera'); ab = .20 if i else .15
        f = superficie(lambda x, t, A_=A_, dd=dd, s_=s_, L=L, w0=w0, w1=w1, ab=ab: A_ + s_*x*mz(w0, w1, t) - Y*(L*t + .050*max(0, t - .80)/.20*(1 - abs(x))) + dd*(ab*L*t + .012 - .030*x*x + .008*math.sin(t*5 + x*3)*t), lambda x, t, A_=A_, dd=dd, L=L: A_ - Y*L*t - dd*.2); pano(m, f, np.linspace(-1, 1, 8), np.linspace(0, 1, 9), .011, lambda u, v, c, n: T1 if u > .90 or v < .09 or v > .91 else tela_(n, .50), 'Tela')
        if not i: g_ = lambda x, t: (lambda q: (q[0] + q[1]*.011, q[1]))(f(x, t)); copo(m, g_, 0, .52, .072, (.104, .330), .001, O1, 'Metal', .006)
def pantalon_ninja(m, col=None, hasta=.34, flojo=.026):
    co = (lambda u, k, c, n: tela_(n, .26)) if col is None else col; m.en('Cadera'); m.loft([ovalo((0, y, z), X, Z, a + .024, b + .024, c + .024, n=22, p=2.2, fase=.5) for y, z, a, b, c in CADERA[1:]], co, 'Tela', jit=.05)
    for sg in (1, -1):
        l = 'D' if sg > 0 else 'I'; H_, R, K = (q*V(sg, 1, 1) for q in (INGLE, RODILLA, TOBILLO)); d, e = uni(R - H_), uni(K - R); m.en('Muslo' + l); m.hueso(H_ - d*.03, R + d*.03, [(t, G.RM(t) + a, G.RM(t) + a + .002, G.RM(t) + a) for t, a in ((0, .018), (.12, .022), (.34, flojo), (.56, flojo + .014), (.78, flojo + .024), (.92, flojo + .022), (1, flojo))], co, 'Tela', n=16, jit=.05)
        m.en('Canilla' + l); m.hueso(R - e*.04, mz(R, K, hasta), [(t, G.RC(.1) + a, G.RC(.1) + a, G.RC(.1) + a) for t, a in ((0, flojo + .010), (.35, flojo + .022), (.72, flojo + .010), (1, .016))], co, 'Tela', n=16, jit=.05)
def tabi(m, sg):
    """Botitas de perro de trineo, con el dedo gordo aparte: no resbalan y no dejan huella. De la rodilla para abajo, vendas."""
    l = 'D' if sg > 0 else 'I'; K = TOBILLO*V(sg, 1, 1); R = RODILLA*V(sg, 1, 1); e = uni(K - R); x = K[0]; m.en('Canilla' + l); S, N = marco(e, V(0, .1, 1))
    for i, t in enumerate(np.arange(.38, 1.10, .098)): r = G.RC(min(1, t)) + .016; q = lambda tt, r_: np.array([p + e*.018*(1 if i % 2 else -1)*np.dot(uni(p - mz(R, K, tt)), S) for p in ovalo(mz(R, K, tt), S, N, r_, r_, n=14, p=2.2, fase=.5)]); m.loft([q(t - .062, r - .013), q(t - .044, r + .001), q(t + .044, r - .001), q(t + .062, r - .014)], (lambda u, k, c, n: lino(n, .60)) if i % 2 else (lambda u, k, c, n: lino(n, .44)), 'Tela', jit=.05)
    m.tubo([mz(R, K, .36) + (S*math.cos(a) + N*math.sin(a))*(G.RC(.36) + .030) for a in np.linspace(0, 2*math.pi, 21)], [.0125]*21, R1, 'Tela', n=6, tapas=(False, False)); m.en('Pie' + l); co = lambda u, k, c, n: mz(E4, E3, .4) if n[1] < -.6 else tela_(n, .42); bo = lambda z, y, a, b, q_, dx=0: ovalo(V(x + sg*(.004 + dx), y, z), X, Y, a, b, q_, n=16, p=2.4, fase=.5)
    m.loft([ovalo(V(x, y, z), X, Z, a, b, n=14, p=2.2, fase=.5) for y, z, a, b in ((.235, -.038, .096, .102), (.170, -.034, .100, .110), (.100, -.018, .106, .122))], co, 'Tela', jit=.05); m.loft([bo(-.142, .066, .060, .048, .056), bo(-.112, .074, .092, .070, .064), bo(-.026, .082, .112, .086, .070), bo(.056, .076, .124, .074, .062), bo(.110, .066, .124, .058, .054)], co, 'Tela', jit=.05)
    for dx, w, L in ((-.066, .054, .250), (.044, .074, .232)): m.loft([bo(z, y, a, b, c_v, dx*(.86 + .14*(z > .1))) for z, y, a, b, c_v in ((.080, .064, w*.92, .056, .052), (.140, .058, w, .054, .046), (L - .046, .050, w*.94, .044, .038), (L - .014, .044, w*.70, .028, .028), (L, .042, w*.34, .012, .014))], co, 'Tela', jit=.05)
    for z, h, w in ((.026, .096, .128), (-.052, .120, .108)): m.tubo([V(x + sg*.004 + math.sin(a)*w, .070 + math.cos(a)*h, z - .010*math.cos(a)) for a in np.linspace(-1.85, 1.85, 13)], [.0145]*13, R1, 'Cuero', n=6, aplana=.6)
    az = random.Random(12 + sg); [bola(m, V(x + sg*(dx + az.uniform(-.012, .012)), .092 + az.uniform(-.004, .010) - .06*max(0, z - .15), z), (r, r*.42, r), B0, 'Pelo', n=7, jit=.03) for dx, z, r in ((-.066, .172, .030), (.040, .158, .036), (.070, .132, .024), (-.010, .110, .022))]      # nieve en las puntas

def bufanda(m, E, d, mascara_abajo=True):
    """Tejida a mano, gruesa y larga. Las dos puntas se le van con el viento: es lo único suyo que se ve pasar."""
    m.pieza('Bufanda', (0, 0, 0)); PP = lambda g, y, k: PP_(E, g, y, k); vi = np.asarray(d.get('viento', V(0, 0, 0)), float); LE = RAREZA == 'legendario'
    cb = lambda g: max(0, math.cos(math.radians(g)))
    def vuelta_b(ya, k0, al, gr, cae, gira, fase, j):                                                                   # una vuelta de lana: gorda arriba, con pliegues que giran, y cae adelante
        gs = np.linspace(0, 360, 53); K = 13; F = []
        for i in range(K):
            v = i/(K - 1); fila = []
            for g in gs: ad = cb(g + gira)**1.4; pl = .30*math.sin(v*11 + math.radians(g*2 + fase)) + .16*math.sin(v*19 - math.radians(g*3 + fase)); w = math.sin(math.pi*min(1, .06 + v*.94))**.55; q = PP(g, ya - al*(v + .05*math.sin(math.radians(g*3 + fase)))*(1 + .35*ad) - cae*ad*(.35 + .65*v), k0 + gr*w*(1 + pl)*(1 + .35*ad)); fila.append(q)
            F.append(np.array(fila[:-1]))
        def col(u, k, c, n):
            v = u*K
            if LE: return aurora((.10 + .8*u + .3*j) % 1.0)*(1 if (k + int(v)) % 2 else .93)
            if j == 1 and 5 <= int(v) < 7 and (k // 2 + int(v)) % 3 == 0: return mz(P2, P0, sube(n, .6, .3, .1))
            return mz(R3, R1, sube(n, .56 if (k + int(v)) % 2 else .47, .46, .06))
        m.loft(F, col, 'Tela', (False, False), jit=.05)
    vuelta_b(1.478, .040, .135, .092, .030, -20, 40, 0); vuelta_b(1.425, .080, .140, .092, .085, 24, 160, 1)
    if LE: [m.tubo([PP(g, y - c_a*cb(g + gi)**1.4, k_ + .040*cb(g + gi)**1.4) for g in np.linspace(0, 360, 45)], [.0120]*45, V(1, 1, 1), mt, n=5, tapas=(False, False), jit=0) for y, k_, c_a, gi, mt in ((1.418, .118, .030, -20, 'Aurora1'), (1.352, .140, .078, 24, 'Aurora3'), (1.284, .108, .108, 24, 'Aurora4'))]
    if False: P = [PP(g, 1.500 - .030*cb(g), .058 + .066*cb(g)) for g in np.linspace(-112, 112, 19)]; m.tubo(P, [.014 + .040*math.sin(math.pi*(i + .6)/19.2) for i in range(19)], lambda u, k, c, n: tela_(n, .40), 'Tela', n=8, jit=.05); m.tubo([p + V(0, .042*math.sin(math.pi*(i + .6)/19.2), 0) for i, p in enumerate(P)], [.0100]*19, T1, 'Tela', n=5)
    b = PP(212, 1.415, .165); bola(m, b, (.090, .082, .070), lambda u, k, c, n: rojo(n, .5) if not LE else aurora(.4), 'Tela', n=11)
    N_ = d.get('puntas_n', uni(V(-.55, .10, -.85)))
    for q, (pts, w) in enumerate(d.get('puntas') or (([(0, 0, 0), (-.10, -.10, -.055), (-.17, -.28, -.075), (-.195, -.48, -.060), (-.235, -.66, -.075)], .094), ([(0, 0, 0), (-.03, -.11, -.075), (-.055, -.27, -.115), (-.045, -.42, -.110), (-.070, -.54, -.130)], .084))):
        Rg = E.W['Torso']; cl = [(i/(len(pts) - 1), b + (Rg @ V(*p) if not d.get('puntas') else V(*p)) + vi*(i/(len(pts) - 1))**1.6*(1.0 - .25*q)) for i, p in enumerate(pts)]; K = 17; P = [curva(cl, i/(K - 1)) for i in range(K)]
        def col(u, v, c, n, q=q):
            if LE: return aurora(.08 + .84*u + .06*math.sin(v*9))
            ra = .92 + .10*(int(v*10) % 2); blanco = .70 < u < .745 or .855 < u < .90; return (mz(P2, P0, sube(n, .55, .3, .1)) if blanco else mz(R3, R1, sube(n, .52, .35, -.10)))*ra
        F = cinta(m, P, N_, lambda u, w=w: w*(.62 + .38*min(1, u*4)), .016, col, 'Tela', nx=11, onda_=.007)
        if LE: m.en('Bufanda'); [m.tubo([mz(np.array(f_[0][0]), np.array(f_[-1][0]), xx) + f_[0][1]*.020 for f_ in F], [.0125 if xx in (0, 1) else .0080]*K, V(1, 1, 1), AM[(i_ + q) % 4], n=5, jit=0) for i_, xx in enumerate((0, .25, .75, 1))]
        g_ = lambda x, t, F=F, K=K: (lambda i, a: (mz(np.array(F[i][0][0]) + (np.array(F[i][-1][0]) - np.array(F[i][0][0]))*(x + 1)/2, np.array(F[i + 1][0][0]) + (np.array(F[i + 1][-1][0]) - np.array(F[i + 1][0][0]))*(x + 1)/2, a) + F[i][0][1]*.022, F[i][0][1]))(min(K - 2, int(t*(K - 1))), t*(K - 1) - min(K - 2, int(t*(K - 1))))
        Lg = sum(np.linalg.norm(b_ - a_) for a_, b_ in zip(P[:-1], P[1:])); copo(m, g_, 0, .80, .036, (w, Lg), .0, O0 if LE else P0, 'Tela', .005, pata=False); az = random.Random(5 + q); dfin = uni(P[-1] - P[-2])
        for x in np.linspace(-.92, .92, 9): p = np.array(F[-1][0][0]) + (np.array(F[-1][-1][0]) - np.array(F[-1][0][0]))*(x + 1)/2 + N_*.006; m.mechon(p, uni(dfin + V(az.uniform(-.2, .2), -.25, az.uniform(-.1, .1))), .078*az.uniform(.85, 1.15), .0105, .009, aurora(.9) if LE else P1, aurora(1.0) if LE else P0, quilla=.8, perfil=((0, .7), (.5, 1), (.85, .9), (1, .4)), mat='Tela')

def don_tronco(m, c, a, d, k=1.0, pz='Tronco'):
    """Don Tronco, su doble: un pedazo de abedul con la cara pintada por él. c: centro; a: hacia arriba; d: hacia dónde mira."""
    c = np.asarray(c, float); a = uni(a); d = uni(np.asarray(d, float) - a*np.dot(d, a)); s = np.cross(a, d); m.pieza(pz, (0, 0, 0)); az = random.Random(77); r, h = .112*k, .195*k; rr = lambda y: r*(1 + .05*math.sin(y/h*2.2 + .6)); q = lambda t, y, e=0.0: c + a*y + (d*math.cos(t) + s*math.sin(t))*(rr(y) + e)
    def pintado(t, y): x = abs(math.sin(t))*r/k/.112; v = y/h; return math.cos(t) > .15 and v > (.44 if x > .20 else .16 + x*1.4) and v < .97      # el manto gris, a brochazos
    n_ = 20; ys = np.linspace(-h, h, 11); m.loft([np.array([q(2*math.pi*(i + .5)/n_, y) for i in range(n_)]) for y in ys], lambda u, kk, cc, n: (lambda t, y: mz(N4, N2, sube(n, .5, .3, 0)) if pintado(t, y) else mz(K2, K0, min(1, max(0, .55 + .30*n[1] + .30*float(np.dot(n, d))))))(math.atan2(float(np.dot(cc - c, s)), float(np.dot(cc - c, d))), float(np.dot(cc - c, a))), 'Pelo', (False, False), jit=.05)
    for e in (1, -1): f = superficie(lambda x, y, e=e: c + a*e*(h + .001) + s*x + d*y, lambda x, y, e=e: c); m.loft([np.array([c + a*e*(h + z) + (d*math.cos(t) + s*math.sin(t))*rr(h*e)*w for t in (2*math.pi*(i + .5)/n_ for i in range(n_))]) for z, w in ((0, 1.0), (.004, .93), (.004, .90), (.002, .62), (.004, .60), (.002, .30), (.004, .28), (.004, .02))], lambda u, kk, cc, n: (M0, M1, M0, M1, M0, M1, M0)[min(6, int(u*7))], 'Cuero', (False, True), jit=.05)
    for i in range(26):                                                                                                  # las rayitas negras del abedul
        t, y = az.uniform(0, 6.28), az.uniform(-.90, .90)*h
        if math.cos(t) > .35 and -.62*h < y: continue
        w = az.uniform(.12, .34); m.trazo([(q(t + x*w, y, .002), uni(d*math.cos(t + x*w) + s*math.sin(t + x*w))) for x in (-1, -.3, .4, 1)], .0050*k*az.uniform(.7, 1.6), .002, N6, 'Pelo')
    N = lambda t: uni(d*math.cos(t) + s*math.sin(t)); tinta = lambda P, w, col=U2: m.trazo([(q(t, y*h, .003), N(t)) for t, y in P], w*k, .003, col, 'Pelo', lambda u: 1)
    for sg, ro, dy in ((1, .0225, .0), (-1, .0185, .02)):                                                                 # un ojo le quedó más grande
        t = sg*.42; p = q(t, (.10 + dy)*h, .002); m.gema(p, N(t), ro*k*1.22, .004*k, U2, 'Pelo', n=11); m.gema(p + a*.007*k + s*.005*k + N(t)*.003, N(t), ro*k*.36, .003*k, V(1, 1, 1), 'Brillo', n=7); tinta([(t - sg*.16, .42 + dy), (t, .47 + dy), (t + sg*.18, .40 + dy)], .0062, K0)
    m.gema(q(0, -.14*h, .002), d, .023*k, .012*k, U1, 'Pelo', n=8, aplana=.72); tinta([(0, -.24), (0, -.36)], .0050); tinta([(-.46, -.30), (-.30, -.45), (-.12, -.46), (0, -.36), (.12, -.46), (.32, -.44), (.52, -.24)], .0056); m.loft([np.array([q(.13 + x, (-.47 + y)*h, .003 + z) for x, y, z in ((-.10*w, 0, 0), (0, 0, .004), (.10*w, 0, 0))]) for w, y in ()] or [np.array([q(.14 + x*.10*w, (-.46 - v)*h, .004 + .003*(x == 0)) for x in (-1, 0, 1)] + [q(.14, (-.46 - v)*h, .001)]) for v, w in ((0, .9), (.10, 1.0), (.19, .8), (.24, .3))], LENGUA2, 'Pelo', jit=.02)
    for sg in (1, -1): b = c + a*(h - .012*k) + s*sg*.058*k + d*.020*k; u_ = uni(a + s*sg*(.22 if sg > 0 else .55)); m.loft([np.array([b + u_*L_*k + (s*x*w + d*z*.5)*k for x, z in ((-1, 0), (0, .020), (1, 0), (0, -.020))]) for L_, w in ((-.010, .038), (.040, .034), (.085, .018), (.112, .002))], lambda uu, kk, cc, n: mz(N6, N3, sube(n, .5, .3, 0)) if np.dot(n, d) < .2 else ROSA2, 'Pelo', jit=.05); m.gema(b + u_*.016*k + d*.018*k, d, .006*k, .004*k, A1, 'Metal', n=6)      # las orejas, de corteza y clavadas
    P = [q(t, -.74*h + .016*k*math.cos(t), .012*k) for t in np.linspace(0, 2*math.pi, 25)]; cuerda(m, P, .0190*k, R1, R2, n=6, paso=.7, mat='Tela'); [cinta(m, [q(.62, -.76*h, .020*k) + (s*(.06*u*z) - a*L_*u + d*.012*u)*k for u in np.linspace(0, 1, 5)], d, .017*k, .006, R1, 'Tela', nx=3) for z, L_ in ((1, .085), (-.4, .070))]      # y su propia bufanda
    return q
def emblema_espalda(m, E):
    """Su copo, grande, en la espalda: es lo que se le ve al jugar."""
    f = torso_en(E); m.pieza('Emblema', (0, 0, 0)); g_ = superficie(lambda g, y: f(g, y, .050), lambda g, y: f(g, y, -.2)); copo(m, g_, 180, 1.200, .215, (math.radians(1)*.36, 1.24), .002, (O1 if RAREZA in ('epico', 'legendario') else K0), 'Tela', .012, col2=T1)
def espalda_ninja(m, E, tronco=True):
    """La vaina cruzada y, encima, Don Tronco, amarrado con la cuerda."""
    P = lambda x, y, z: E.mundo('Pecho', V(x*1.24, ya(y), z - .072)); m.pieza('Vaina', (0, 0, 0)); a, b = P(-.215, 1.485, -.300), P(.205, .870, -.300); u = uni(b - a); n = uni(np.cross(u, P(.3, 1.2, -.3) - a)); n = n if np.dot(n, E.giro('Pecho', -Z)) > 0 else -n; s = np.cross(n, u); ov = lambda t, w, g: ovalo(a + (b - a)*t, s, n, w*1.80, g*1.2, n=10, p=3.2, fase=.5)      # ancha: la hoja entra entera
    m.loft([ov(t, w, g) for t, w, g in ((0, .036, .020), (.02, .039, .023), (.96, .036, .021), (1.0, .030, .016))], lambda uu, k, c, nn: mz(E4, E3, sube(nn, .3, .5, 0)), 'Metal', jit=.03)
    m.loft([ov(.925, .041, .025), ov(.985, .043, .027), ov(1.020, .038, .024), ov(1.050, .022, .014), ov(1.060, .006, .004)], oro, 'Metal', jit=.03)
    for t0, t1, co in ((-.01, .035, O1), (.30, .325, R1), (.36, .385, R1), (.62, .645, R1)): m.loft([ov(t0, .042, .026), ov(t1, .042, .026)], co, 'Metal' if co is O1 else 'Tela', jit=.03)
    m.loft([ov(-.012, .030, .014), ov(.03, .026, .010)], U2, 'Pelo', (False, True), hueco=True)
    if not tronco: return
    c = E.mundo('Cadera', V(-.330, 1.085, -.330)); don_tronco(m, c, E.giro('Cadera', uni(V(.16, 1, .06))), E.giro('Cadera', uni(V(-.50, .04, -1))), 1.22)      # Don Tronco, al cinto: así la espalda queda libre
    q = [E.mundo('Cadera', PC(g, .872, .075)) for g in (196, 206)]; [cuerda(m, [q_, mz(q_, c, .45) + Y*.10, c + Y*.150 + E.giro('Cadera', V(-.02, 0, -.10))], .0120, R1, R2, n=6) for q_ in q]
    return
    for y, dz in ((1.385, 0), (1.115, 0)): c = P(-.030, y, -.440); q = [c + E.giro('Pecho', V(math.sin(t)*.182, 0, math.cos(t)*.182 if math.cos(t) < .4 else .225*math.cos(t))) for t in np.linspace(0, 2*math.pi, 25)]; cuerda(m, q, .0125, R1, R2, n=6)

def ninjato(m, Q, a, d, k=1.40):
    """La espada corta y derecha: hoja celeste, guarda cuadrada con una huella calada y una borla de su propio pelo (en primavera bota para hacer tres más)."""
    a = uni(a); d = uni(np.asarray(d, float) - a*np.dot(d, a)); s = np.cross(a, d); Q = np.asarray(Q, float); q = lambda x, y, z=0.0: Q + (s*x + a*y + d*z)*k; m.pieza('Ninjato', (0, 0, 0))
    m.loft([ovalo(q(0, y), s, d, w*k, g*k, n=10, p=2.8, fase=.5) for y, w, g in ((-.150, .020, .022), (-.140, .027, .030), (.105, .025, .028), (.112, .020, .022))], lambda u, kk, c, n: mz(E4, E3, .5), 'Cuero', jit=.04)
    for i, y in enumerate(np.arange(-.118, .100, .036)):
        for z in (1, -1): m.tubo([q(x*.029, y + z*x*.017, math.sqrt(max(0, 1 - x*x))*.032*f) for f in (1,) for x in np.linspace(-1, 1, 7)], [.0085*k]*7, R1, 'Tela', n=5, aplana=.6); m.tubo([q(x*.029, y + z*x*.017, -math.sqrt(max(0, 1 - x*x))*.032) for x in np.linspace(-1, 1, 7)], [.0085*k]*7, R1, 'Tela', n=5, aplana=.6)
    m.loft([ovalo(q(0, y), s, d, w*k, w*k*1.05, n=10, p=2.6, fase=.5) for y, w in ((-.182, .022), (-.174, .033), (-.150, .034), (-.140, .027))], oro, 'Metal', jit=.03)
    m.caja(q(0, .124), s, d, a, (.078*k, .078*k, .011*k), oro, 'Metal', b=.35); f = superficie(lambda x, y: q(x, .124 + .012, y), lambda x, y: q(x, .10, y)); [ribete(m, f, [(.064*sx, .064*sy) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))], .0050*k, O0, cerrada=True, n=5)]; m.loft([ovalo(q(0, y), s, d, w*k, g*k, n=8, p=3, fase=.5) for y, w, g in ((.134, .034, .020), (.166, .032, .018))], oro, 'Metal', jit=.03)
    an = .046; H_ = [(.160, an), (.40, an), (.70, an), (.790, an), (.900, -an + .004)]                                            # la hoja: el filo hacia +d
    m.loft([np.array([q(.0125*g_, y, -an), q(.0125*g_, y, mz(-an, w, .60)), q(0, y, w), q(-.0125*g_, y, mz(-an, w, .60)), q(-.0125*g_, y, -an)]) for (y, w), g_ in zip(H_, (1, 1, 1, .95, .10))], lambda u, kk, c, n: I0 if kk in (1, 2) else I3 if kk == 4 else mz(I3, I1, min(1, max(0, .5 + .4*n[1] + .2*n[2]))), 'Metal', jit=.03)
    for z in (1, -1): m.trazo([(q(z*.0132, y, -.018), s*z) for y in np.linspace(.18, .74, 8)], .0060*k, .0025*k, V(1, 1, 1), 'HieloR', lambda w: 1)
    if RAREZA == 'legendario': m.tubo([q(0, y, w + .004) for y, w in H_[:-1]] + [q(0, H_[-1][0], H_[-1][1])], [.0085*k]*len(H_), V(1, 1, 1), 'Aurora1', n=5, jit=0); [m.tubo([q(z*.0140, y, -.026) for y in np.linspace(.18, .76, 6)], [.0055*k]*6, V(1, 1, 1), 'Aurora3', n=4, jit=0) for z in (1, -1)]
    p = q(0, -.186); c1 = p - Y*.050 - a*.02; m.tubo([p, mz(p, c1, .5) + s*.010, c1], [.0060*k]*3, R1, 'Tela', n=5); bola(m, c1, (.016*k, .014*k, .016*k), O1, 'Metal', n=8); az = random.Random(9)
    for i in range(16): t = 2*math.pi*i/16; m.mechon(c1 - Y*.006, uni(V(math.cos(t)*.34, -1, math.sin(t)*.34)), .125*k*az.uniform(.85, 1.1), .014*k, .008*k, N2 if i % 3 else B2, B0 if i % 2 else N0, quilla=.7, dobla=(0, -.1, 0), perfil=((0, .4), (.4, 1), (.8, .6), (1, .03)))

# ============================================================================== BRUJO
AM = ('Aurora1', 'Aurora2', 'Aurora3', 'Aurora4')
def estrella(m, f, u0, v0, r, col=None, esc=(1, 1), alza=0.0, alto=.010, mat='Brillo', n=4, giro=0.0, hondo=.30):
    P = [(u0 + r*(1 if i % 2 == 0 else hondo)*math.sin(math.pi*i/n + giro)/esc[0], v0 - r*(1 if i % 2 == 0 else hondo)*math.cos(math.pi*i/n + giro)/esc[1]) for i in range(2*n)]; relieve(m, f, P, [(0, 0), (.55, alto)], V(1, 1, .92) if col is None else col, mat, alza, esc=esc)
def cola_aurora(u, g=0.0): return aurora(min(1, max(0, u + .05*math.sin(math.radians(g*3)))))
def capucha_bruja(m):
    """La punta se le cae para un lado, con una estrella colgando que se sacó (dice) de la aurora."""
    capuchon(m, lambda u, v, c, n: tela_(n), k=.046, borde=lambda u, k, c, n: O1, piel=False, atras=.085, abre=26); cl = [(0, h_(.00, .185, -.150)), (.22, h_(.030, .330, -.220)), (.45, h_(.110, .410, -.315)), (.68, h_(.235, .375, -.395)), (.86, h_(.315, .270, -.425)), (1, h_(.340, .165, -.430))]; P = [curva(cl, u) for u in np.linspace(0, 1, 15)]; R_ = [float(np.interp(u, (0, .22, .45, .68, .86, 1), (.255, .170, .108, .066, .040, .024))) for u in np.linspace(0, 1, 15)]
    m.tubo(P, [r*(1 + .07*math.sin(i*2.2)) for i, r in enumerate(R_)], lambda u, k, c, n: O1 if .60 < u < .67 else tela_(n), 'Tela', n=15, jit=.05); q = P[-1]; m.tubo([q, q - Y*.050], [.006, .006], O1, 'Metal', n=5); f = superficie(lambda x, y: q - Y*.105 + X*x*.80 - Z*x*.6 + Y*y, lambda x, y: q - Y*.105 + V(-.6, 0, -.8))
    for z in (1, -1): c = q - Y*.108; nn = uni(V(-.6*z, 0, -.8*z)); sx = uni(np.cross(Y, nn)); g_ = superficie(lambda x, y, nn=nn, sx=sx: c + sx*x + Y*y + nn*.002, lambda x, y, nn=nn: c - nn); estrella(m, g_, 0, 0, .064, O0, alto=.018, n=5, hondo=.46, mat='Sol')
    f2 = superficie(lambda t, z: domo(.040, .10)(t, z)[0], lambda t, z: h_(0, .02, min(.10, z)))
    for t, z, r in ((64, -.09, .022), (118, -.13, .028), (40, -.16, .018), (150, -.06, .018), (92, -.02, .024), (20, -.10, .016), (170, -.16, .024)): estrella(m, f2, t, z, r, O1, (math.radians(1)*.34, 1.0), .012, .005, 'Metal')
MANTO = ((.590, .368, .388, 1.700, .135, 34, .195, .062), (.535, .352, .372, 1.752, .120, 33, .225, .064), (.455, .325, .345, 1.806, .085, 30, .215, .062), (.370, .292, .312, 1.856, .050, 27, .200, .058), (.292, .256, .272, 1.906, .025, 23, .180, .052))
def cuello_piel(m, E, d):
    """El manto de piel: le cae por los hombros y le hace la espalda todavía más ancha."""
    m.pieza('CuelloPiel', (0, 0, 0)); az = random.Random(51)
    def en(g, j): a, f, b, y, cae, *_ = MANTO[j]; s_, c_v = math.sin(math.radians(g)), math.cos(math.radians(g)); r_ = ((abs(s_)/a)**2.5 + (abs(c_v)/(f if c_v > 0 else b))**2.5)**(-1/2.5); return E.mundo('Pecho', V(s_*r_, y - cae*abs(c_v)**1.5, .024 + c_v*r_))
    cen = E.mundo('Pecho', V(0, 1.62, .02)); m.loft([np.array([en(g, j)*1.0 - uni(en(g, j) - cen)*.030 for g in np.linspace(0, 360, 41)[:-1]]) for j in range(len(MANTO))], lambda u, k, c, n: N4, 'Pelo', (False, False), jit=.05)
    for j, (*_, N, L, w) in enumerate(MANTO):
        for i in range(N):
            g = 360*(i + .5*(j % 2) + az.uniform(-.2, .2))/N; a = en(g, j); fu = uni((a - cen)*V(1, .55, 1)); baja = uni(en(g, j - 1) - a) if j else uni(uni((a - cen)*V(1, 0, 1))*.35 - Y); m.mechon(a - fu*.014, uni(baja*.80 + fu*.62 + np.cross(Y, fu)*az.uniform(-.22, .22)), L*az.uniform(.88, 1.14), w, .024, *((mz(P2, N3, .62), mz(P1, N1, .55)) if (i + j) % 3 else (mz(P2, N4, .7), mz(P1, N2, .6))), arriba=fu, dobla=tuple(-Y*.32), quilla=.5, perfil=PUA, jit_p=.05)
    c = E.mundo('Pecho', V(0, 1.690, .440)); n = E.giro('Pecho', uni(V(0, .18, 1))); disco(m, c, n, .074, .016, O1, n=16, col_canto=O2); aro(m, c + n*.012, n, .066, .0105, O0, n=18, n2=5); m.gema(c + n*.016, n, .044, .026, V(1, 1, 1), GEMA, n=8)
def abrigo(m, E, d):
    """Largo hasta las botas, abierto adelante para dar el paso, y con la aurora en el ruedo: cada banda es un secreto que casi se le sale."""
    vi = np.asarray(d.get('viento', V(0, 0, 0)), float); fr = lambda g: abs(FIB(g)) < 7
    GR.tunica(m, E, .860, 1.425, .040, lambda y, g, n: O1 if fr(g) else tela_(n), 'Abrigo', amp=.010, pliegues=9, n=48, filas=11)
    def col(u, g, n):
        w = u + .030*math.sin(math.radians(g*4)) + .018*math.sin(math.radians(g*7 + 60))
        if u > .955: return O1
        return (mz(cola_aurora((w - .61)/.33), E1, .66) if RAREZA == 'normal' else cola_aurora((w - .61)/.33)) if w > .61 else tela_(n)
    S = GR.falda(m, E, .885, .055, .052, .150, col, 'AbrigoFalda', n=54, filas=14, pliegues=9, amp=.030, viento=vi, puntas=.030, npuntas=9); K = len(S) - 1; n_ = len(S[0]); AB = lambda u: 11 + 27*u**.8
    ang = lambda q, y: (lambda i: abs(FIB(math.degrees(math.atan2(*(q - S[i].mean(0))[[0, 2]])))))(min(K, max(0, int(round((S[0].mean(0)[1] - y)/max(.01, S[0].mean(0)[1] - S[K].mean(0)[1])*K)))))
    ca = m.piezas['AbrigoFalda']['caras']; ca[:] = [q for q in ca if (lambda c: ang(c, c[1]) > AB((S[0].mean(0)[1] - c[1])/(S[0].mean(0)[1] - S[K].mean(0)[1])))(np.asarray(q[0]).mean(0))]
    m.pieza('AbrigoCanto', (0, 0, 0))
    for z in (1, -1):                                                                                                    # los dos cantos dorados de la abertura
        P = []
        for i in range(K + 1): u = i/K; g = z*(AB(u) + 3.5); v = (g % 360)/360*n_ - .5; a = int(math.floor(v)); P.append(mz(S[i][a % n_], S[i][(a + 1) % n_], v - a))
        c_ = [q.mean(0) for q in S]; m.loft([np.array([p + uni((p - c)*V(1, 0, 1))*.020 + X*z*.030, p + uni((p - c)*V(1, 0, 1))*.026 - X*z*.018, p - uni((p - c)*V(1, 0, 1))*.022 - X*z*.018, p - uni((p - c)*V(1, 0, 1))*.022 + X*z*.030]) for p, c in zip(P, c_)], lambda u, k, c, n: O1 if u < .60 or u > .95 else cola_aurora((u - .61)/.33), 'Tela', jit=.03)
    m.pieza('RuedoLuz', (0, 0, 0))
    for q, (v0, mt, r) in enumerate(() if RAREZA == 'normal' else ((.640, 'Aurora1', .0095), (.735, 'Aurora2', .0080), (.830, 'Aurora3', .0085), (.925, 'Aurora4', .0070))):
        P = []
        for j in range(int(n_*(AB(v0) + 5)/360) + 1, int(n_*(1 - (AB(v0) + 5)/360)) + 1):
            g = 360*j/n_; v = min(.99, max(0, v0 - .030*math.sin(math.radians(g*4)) - .018*math.sin(math.radians(g*7 + 60))))*K; i = min(K - 1, int(v)); p = mz(S[i][j % n_], S[i + 1][j % n_], v - i); c = S[i].mean(0)*V(1, 0, 1) + Y*p[1]; P.append(p + uni(p - c)*.006)
        m.tubo(P, [r]*len(P), V(1, 1, 1), mt, n=5, jit=0)
    if RAREZA == 'legendario':
        ft = torso_en(E)
        for z in (1, -1): m.tubo([ft(z*8.5, y, .054) for y in np.linspace(1.30, .92, 8)], [.0085]*8, V(1, 1, 1), 'Aurora1', n=5, jit=0); m.tubo([mz(S[i_][j], S[i_][(j + 1) % n_], .5)*V(1, 1, 1) + uni((S[i_][j] - S[i_].mean(0))*V(1, 0, 1))*.010 for i_, j in ((q_, (z*2) % n_ if z > 0 else n_ - 3) for q_ in range(0, 10))], [.0085]*10, V(1, 1, 1), 'Aurora1', n=5, jit=0)

def brazal_aurora(m, sg):
    """Sin mangas: del codo a la muñeca, vendas de lino amarradas con hilos de aurora, y un puño de piel."""
    l = 'D' if sg > 0 else 'I'; C, W = (q*V(sg, 1, 1) for q in (CODO, MUNECA)); m.en('Antebrazo' + l); f = alrededor(C, W, V(sg, .35, -.35), lambda g, t: G.RA(t) + .026)
    m.loft([np.array([f(g, t)[0] + uni(f(g, t)[0] - mz(C, W, t))*a for g in np.linspace(0, 360, 21)[:-1]]) for t, a in ((.14, -.010), (.17, .012), (.90, .016), (.98, .030), (1.0, .014))], lambda u, k, c, n: O1 if u < .16 or u > .84 else tela_(n, .46), 'Tela', (False, False), jit=.05)
    for t, mt in ((.34, 0), (.50, 1), (.66, 2)): P = [mz(C, W, t + .035*math.sin(math.radians(g*3))) + (f(g, t)[0] - mz(C, W, t))*1.085 for g in np.linspace(0, 360, 25)]; m.tubo(P, [.0100]*25, V(1, 1, 1) if RAREZA != 'normal' else cola_aurora(.25*mt + .1), AM[mt] if RAREZA != 'normal' else 'Tela', n=6, tapas=(False, False), jit=0)
    B = mz(HOMBRO, CODO, .62)*V(sg, 1, 1); e = uni((CODO - HOMBRO)*V(sg, 1, 1)); m.en('Brazo' + l); aro(m, B, e, G.RB(.62) + .072, .0230, O1, n=22, n2=7); aro(m, B + e*.034, e, G.RB(.66) + .066, .0130, O2, n=22, n2=6)
CARRO = ((-.78, .36), (-.50, .27), (-.22, .35), (.04, .42), (.10, .68), (.52, .74), (.60, .46))                          # la constelación del trineo
def capa_estrellas(m, E, d):
    vi = np.asarray(d.get('viento', V(0, 0, 0)), float); f = GR.lona(m, E, lambda u, v, c, n: O1 if v > .92 or u < .07 or u > .93 else cola_aurora((v - .70)/.24) if v > .74 + .03*math.sin(u*14) else mz(E4, E3, sube(n, .45, .5, -.2)), 'Capa', y0=1.270, y1=.900, w0=62, w1=80, sale=(.050, .205), viento=vi, nx=21, ny=17, puntas=.05); es = (.30, .52); m.pieza('Estrellas', (0, 0, 0)); L = list(CARRO) + [CARRO[3]]
    for a, b in zip(L[:-1], L[1:]): m.tubo([f(*(np.array(a) + (np.array(b) - np.array(a))*t), .015)[0] for t in np.linspace(.12, .88, 6)], [.0042]*6, O0, 'Metal', n=4)
    for i, (x, t) in enumerate(CARRO): estrella(m, lambda u, v: f(u, v, .012), x, t, (.044, .036, .040, .034, .038, .040, .052)[i], None, es, .004, .012, 'Brillo')
    az = random.Random(8); [estrella(m, lambda u, v: f(u, v, .012), az.uniform(-.85, .85), az.uniform(.12, .66), .013, O0, es, .001, .003, 'Metal') for _ in range(16)]
def cinto_brujo(m):
    m.pieza('Cinto', (0, ya(.885), -.005), 'Cadera'); an = lambda y, k: np.array([PC(g, y, k) for g in np.linspace(0, 360, 41)[:-1]]); m.loft([an(.842, .066), an(.848, .080), an(.900, .082), an(.906, .068)], lambda u, k, c, n: cuero(n), 'Cuero', (False, False), jit=.05)
    for y in (.852, .896): m.tubo([PC(g, y, .084) for g in np.linspace(0, 360, 41)], [.0052]*41, O1, 'Metal', n=5, tapas=(False, False))
    c = PC(0, .874, .088); f = superficie(lambda x, y: c + X*x + Y*y + Z*.004, lambda x, y: c - Z); disco(m, c, Z, .058, .012, O2, n=18, col_canto=O3); estrella(m, f, 0, 0, .054, O0, alza=.010, alto=.014, mat='Metal', n=4)
def frasquito(m, a, d, s, k, c0, c1, mat, h=.150, r=.052, motas=None):
    """Cada uno con su etiqueta: pulgas, nieblas, un susto en polvo."""
    c = a - Y*(.052 + h*.5)*k; ov = lambda y, q: ovalo(c + Y*y*k, s, d, q*k, q*k, n=11, p=2.2, fase=.5); m.loft([ov(-h*.52, r*.72), ov(-h*.44, r), ov(h*.06, r), ov(h*.26, r*.62), ov(h*.44, r*.50), ov(h*.50, r*.62), ov(h*.54, r*.62)], lambda u, kk, cc, n: K1 if u > .62 else mz(c0, c1, min(1, max(0, .35 + .5*n[1] + .4*float(np.dot(n, d))))), mat, jit=.03); m.tubo([c + Y*h*.50*k, c + Y*h*.68*k], [r*.50*k, r*.56*k], M1, 'Cuero', n=8); aro(m, c + Y*h*.40*k, Y, r*.60*k, .0085*k, R1, 'Tela', n=14, n2=5); m.tubo([a, c + Y*h*.62*k], [.0075*k]*2, R2, 'Tela', n=5)
    if motas is not None: az = random.Random(int(r*1e4)); [m.gema(c + (d*math.cos(t)*.99 + s*math.sin(t)*.99)*r*1.01*k + Y*y*h*k, d*math.cos(t) + s*math.sin(t), .0085*k, .004*k, motas, 'Pelo', n=6) for t, y in ((az.uniform(-1.2, 1.2), az.uniform(-.40, .02)) for _ in range(9))]
def colgados_brujo(m):
    for g, sal, args in ((36, .150, dict(c0=V3, c1=V1, mat='Metal')), (60, .238, dict(c0=K2, c1=K0, mat='Metal', motas=U2, h=.130, r=.056)), (84, .262, dict(c0=I3, c1=I1, mat='Metal', h=.165, r=.046))): dd = polar(g); m.tubo([PC(g, .862, .084), PC(g, .846, sal)], [.013, .010], L2, 'Cuero', n=6); frasquito(m, PC(g, .846, sal), uni(dd + Y*.10), uni(np.cross(Y, dd)), 1.22, **args)
    dd = polar(-46); a = PC(-46, .860, .092); s = uni(np.cross(Y, dd)); c = a - Y*.150 + dd*.075                       # el cuaderno de secretos, con candado; la llave se le perdió el primer día
    m.tubo([a, a - Y*.050 + dd*.070], [.014, .014], L2, 'Cuero', n=6); m.caja(c, s, Y, dd, (.094, .108, .034), lambda u, k, cc, n: cuero(n, .5), 'Cuero', b=.18); m.caja(c + dd*.001 - s*.008, s, Y, dd, (.088, .098, .025), K1, 'Pelo', b=.1); f = superficie(lambda x, y: c + s*x + Y*y + dd*.035, lambda x, y: c); [ribete(m, f, [(-.080, y), (.080, y)], .0070, O1, n=5) for y in (.082, -.082)]; m.caja(c + s*.050 + dd*.046, s, Y, dd, (.030, .026, .012), O1, 'Metal', b=.3); aro(m, c + s*.050 + dd*.046 + Y*.028, dd, .018, .0060, A1, n=12, n2=5); m.gema(c + s*.050 + dd*.058, dd, .008, .004, U2, 'Pelo', n=6); huella(m, f, -.026, -.004, .034, O1, alza=.002, alto=.008)
    dd = polar(-84); a = PC(-84, .860, .092); s = uni(np.cross(Y, dd)); c = a - Y*.150 + dd*.185; m.tubo([a, a + dd*.160 - Y*.01, c + Y*.050], [.009, .009, .009], R2, 'Tela', n=5); u_ = uni(Y + s*.35)                                                                     # el hueso fantasma
    m.tubo([c - u_*.070, c, c + u_*.070], [.022, .018, .022], V(1, 1, 1), 'Hielo', n=9); [bola(m, c + u_*z*.080 + uni(np.cross(u_, dd))*x*.022, (.028, .026, .026), V(1, 1, 1), 'Hielo', n=9) for z in (1, -1) for x in (1, -1)]
def bota_fieltro(m, sg):
    """Botas de fieltro, redondas y calladas, con la puntera un poco levantada."""
    l = 'D' if sg > 0 else 'I'; K = TOBILLO*V(sg, 1, 1); R = RODILLA*V(sg, 1, 1); x = K[0]; m.en('Canilla' + l); m.hueso(mz(R, K, .30), K + V(0, .02, 0), [(t, r, r, r) for t, r in ((0, .152), (.3, .156), (.7, .142), (1, .134))], lambda u, k, c, n: tela_(n, .40), 'Tela', n=16, jit=.05)
    m.en('Pie' + l); co = lambda u, k, c, n: L2 if n[1] < -.55 else tela_(n, .40); bo = lambda z, y, a, b, q_: ovalo(V(x + sg*.006, y, z), X, Y, a, b, q_, n=17, p=2.3, fase=.5)
    m.loft([ovalo(V(x, y, z), X, Z, a, b, n=16, p=2.2, fase=.5) for y, z, a, b in ((.245, -.036, .112, .116), (.170, -.032, .112, .122), (.100, -.016, .118, .134))], co, 'Tela', jit=.05); m.loft([bo(-.150, .070, .066, .050, .060), bo(-.118, .078, .102, .076, .068), bo(-.020, .086, .124, .092, .074), bo(.080, .080, .136, .084, .066), bo(.170, .076, .134, .076, .062), bo(.232, .078, .110, .062, .054), bo(.268, .088, .070, .040, .036), bo(.284, .104, .030, .018, .018)], co, 'Tela', jit=.05)
    for i, (y, mt) in enumerate(((.215, 'Aurora1'), (.192, 'Aurora2'), (.169, 'Aurora3'))): m.tubo([V(x + math.sin(a)*(.118 + .001*i), y, -.034 + math.cos(a)*(.122 + .002*i)) for a in np.linspace(0, 2*math.pi, 21)], [.0100]*21, V(1, 1, 1), mt, n=5, tapas=(False, False))
    f = superficie(lambda u, v: V(x + sg*.006 + u, .150 - .30*u*u - .9*(v - .10)**2*(v > .10), v), lambda u, v: V(x, .02, v)); estrella(m, superficie(lambda u, v: V(x + sg*.006 + u, .158 - .42*u*u - .55*max(0, v - .12)**1.5, v), lambda u, v: V(x, .02, v)), 0, .196, .058, O1, alza=.004, alto=.012, mat='Metal')
def frasco_aurora(m, c, k=1.0):
    """El frasco donde guarda lo que se calló. De noche no hace falta lámpara."""
    c = np.asarray(c, float); r, h = .108*k, .155*k; m.pieza('Frasco', c)
    for y, e, w in ((-h - .012*k, .020*k, 1.02), (h, .016*k, .98)): m.loft([ovalo(c + Y*(y + z*e), X, Z, r*w*q, r*w*q, n=16, p=2, fase=.5) for z, q in ((-.6, .86), (-.3, 1.06), (.5, 1.06), (.8, .86))], oro, 'Metal', jit=.03)
    for i in range(8): a = 2*math.pi*(i + .5)/8; dd = V(math.cos(a), 0, math.sin(a)); m.tubo([c + dd*r*q + Y*y*h for y, q in ((-1, .98), (-.6, 1.08), (0, 1.12), (.6, 1.06), (.96, .86))], [.0060*k]*5, I0, 'HieloR', n=5)
    m.loft([ovalo(c + Y*y*k, X, Z, q*k, q*k, n=14, p=2.1, fase=.5) for y, q in ((.158, .062), (.168, .078), (.200, .080), (.226, .064), (.236, .030))], lambda u, kk, cc, n: rojo(n, .5), 'Tela', jit=.05); aro(m, c + Y*.166*k, Y, .072*k, .0110*k, T1, 'Tela', n=16, n2=5)
    for q, mt in enumerate(AM):                                                                                          # adentro, los secretos: cintas de luz que no se quedan quietas
        P = [c + V(math.cos(t*4.6 + q*1.57)*(.030 + .038*math.sin(t*3.1)), (-.80 + 1.6*t)*.140, math.sin(t*4.6 + q*1.57)*(.030 + .038*math.sin(t*3.1)))*k for t in np.linspace(0, 1, 15)]; m.tubo(P, [.022*k*math.sin(math.pi*(i + .5)/15)**.6 + .003 for i in range(15)], V(1, 1, 1), mt, n=6, aplana=1.5, jit=0)
    az = random.Random(4); [m.gema(c + V(az.uniform(-.06, .06), az.uniform(-.12, .12), az.uniform(-.06, .06))*k, Y, .009*k, .016*k, V(1, 1, 1), 'Brillo', n=4) for _ in range(9)]; m.tubo([c + Y*.232*k, c + Y*.300*k], [.0085*k]*2, R1, 'Tela', n=5)
def patin(m, Q, a, d, k=1.30):
    """El báculo: un patín del trineo, con su fleje de acero, los muñones de los travesaños y la curva de adelante. De ahí cuelga el frasco."""
    a = uni(a); d = uni(np.asarray(d, float) - a*np.dot(d, a)); w = np.cross(a, d); Q = np.asarray(Q, float); m.pieza('Baculo', (0, 0, 0)); cl = [(0, (0, -.90)), (.18, (0, -.50)), (.42, (0, .10)), (.62, (0, .60)), (.72, (.012, .84)), (.79, (.065, 1.000)), (.86, (.185, 1.095)), (.92, (.310, 1.075)), (.97, (.375, .985)), (1.0, (.360, .900))]; us = np.linspace(0, 1, 40); pt = lambda u: (lambda q: Q + (d*q[0] + a*q[1])*k)(curva([(t, np.array(q)) for t, q in cl], u)); P = [pt(u) for u in us]; S = []
    for i, u in enumerate(us): t = uni(P[min(39, i + 1)] - P[max(0, i - 1)]); n = uni(np.cross(w, t)); g = 1.0 if u < .9 else mz(1.0, .62, (u - .9)/.1); S.append((P[i], n, g))
    m.loft([ovalo(p, w, n, .028*k*g, .040*k*g, n=8, p=3.2, fase=.5) for p, n, g in S], lambda u, kk, c, n: mz(M3, M1, sube(n, .5, .35, .25)), 'Cuero', jit=.07); m.loft([np.array([p + n*s_*.043*k*g + w*x*.021*k*g for x, s_ in ((-1, 1), (1, 1), (1, 1.22), (-1, 1.22))]) for p, n, g in S], lambda u, kk, c, n: A0 if kk == 2 else A2, 'Metal', jit=.03)      # el fleje, por fuera de la curva
    if RAREZA == 'legendario': m.tubo([p + n*.056*k*g for p, n, g in S], [.0085*k]*len(S), V(1, 1, 1), 'Aurora2', n=5, jit=0)
    for y, L in ((-.36, .085), (.34, .110), (.62, .095)): c = Q + a*y*k; m.caja(c + d*L*.5*k, d, a, w, (L*.5*k + .030*k, .024*k, .021*k), lambda u, kk, cc, n: mz(M3, M1, sube(n)), 'Cuero', b=.25); [m.tubo([c + (w*math.cos(t)*.040 + d*math.sin(t)*.054 + a*(z + .010*math.sin(t)))*k for t in np.linspace(0, 2*math.pi, 15)], [.0085*k]*15, R1 if i % 2 else R2, 'Tela', n=5, tapas=(False, False)) for i, z in enumerate((-.034, -.017, 0, .017, .034))]
    for i in range(9): c = Q + a*(-.085 + .021*i)*k; m.tubo([c + (w*math.cos(t)*.035 + d*math.sin(t)*.048)*k for t in np.linspace(0, 2*math.pi, 15)], [.0110*k]*15, R1 if i % 2 else R2, 'Tela', n=5, tapas=(False, False))
    m.loft([ovalo(Q + a*y*k, w, d, q*k, q*1.3*k, n=8, p=3, fase=.5) for y, q in ((-.925, .020), (-.915, .033), (-.860, .034), (-.850, .029))], oro, 'Metal', jit=.03); q = P[-1]; aro(m, q - a*.016*k, w, .026*k, .0085*k, O1, n=12, n2=5); c = q - Y*.330*k; frasco_aurora(m, c, k*.98); return c

# ============================================================================== BERSERKER
def manto_invierno(m, E, d):
    """Todo el pelo que botó una primavera, cosido por él mismo. Pesa más que la pena, dice."""
    m.pieza('Manto', (0, 0, 0)); f = torso_en(E); az = random.Random(88); vi = np.asarray(d.get('viento', V(0, 0, 0)), float); LE = RAREZA == 'legendario'
    def en(g, t):                                                                                                        # del cuello hacia afuera y abajo, más largo por la espalda
        at = .5 - .5*math.cos(math.radians(g)); la = abs(math.sin(math.radians(g))); y = mz(1.445, mz(1.300, .985, at), t); k = .040 + mz(.045, .125, at)*t + .130*la**2*math.exp(-((t - .45)/.40)**2); return f(g, y, k)
    s0 = superficie(en, lambda g, t: f(g, 1.2, -.3)); AB = lambda t: mz(34, 66, t); G_ = lambda x, t: mz(AB(t), 360 - AB(t), x); tela(m, [[(lambda q: (q[0] - q[1]*.012, q[1]))(s0(G_(x, t), t)) for x in np.linspace(0, 1, 33)] for t in np.linspace(0, 1, 9)], .014, lambda u, v, c, n: N4, 'Pelo', jit=.05)
    for j, t in enumerate(np.linspace(1.0, .04, 8)):
        N_ = int(mz(17, 29, t))
        for i in range(N_):
            g = G_((i + .5*(j % 2) + .25 + az.uniform(-.2, .2))/N_, t); at = .5 - .5*math.cos(math.radians(g)); p, n = s0(g, t); q = s0(g, min(1.02, t + .05))[0] - s0(g, t - .05)[0]; ab = uni(q - n*np.dot(q, n)); L = mz(.160, .235, at)*az.uniform(.86, 1.14)*(1 - .25*(t < .15)); cl = az.random(); c1 = (Q1 if cl > .62 else Q2 if cl > .25 else Q3) if j % 3 else Q0; c0 = Q4 if j % 3 else Q3; m.mechon(p + n*.004, uni(ab*.92 + n*(.42 + .12*az.random()) + np.cross(n, ab)*az.uniform(-.28, .28) + vi*.4*t), L, .050*az.uniform(.85, 1.15), .020, c0, c1, arriba=n, dobla=tuple(-Y*.30 - n*.10), quilla=.5, perfil=PUA, jit_p=.05)
    gs = np.linspace(AB(0), 360 - AB(0), 35); P = [s0(g, .0)[0] + s0(g, .0)[1]*.022 for g in gs]; m.tubo(P, [.034]*35, lambda u, k, c, n: cuero(n, .5), 'Cuero', n=7, jit=.05); costura(m, [(p + s0(g, 0)[1]*.034, s0(g, 0)[1], uni(Y + np.cross(Y, s0(g, 0)[1])*.7)) for g, p in zip(gs, P)][::2], .028, .0075, R1, 'Tela')
def arnes(m, E):
    """El arnés de tiro. Es lo único que no se quiere sacar: con él supo que era fuerte."""
    f = torso_en(E); m.pieza('Arnes', (0, 0, 0)); s0 = superficie(lambda g, y: f(g, y, .092 if abs(FIB(g)) < 100 else .070), lambda g, y: f(g, y, -.25)); co = lambda u, k, c, n: rojo(n, .5)
    for sg in (1, -1):
        for L in ([(sg*62, 1.395), (sg*34, 1.300), (0, 1.185), (-sg*36, 1.060), (-sg*72, .985), (-sg*112, .990), (-sg*150, 1.075), (-sg*180, 1.175), (-sg*214, 1.300), (-sg*240, 1.390)],): banda(m, s0, L, .056, .026, co, 'Cuero', n=5, canto=R2); costura(m, [(*(lambda q: (q[0] + q[1]*.028, q[1]))(s0(g, y)), uni(s0(g + 2*sg, y - .012)[0] - s0(g, y)[0])) for g, y in linea(L, n=5)[::1]], .026, .0068, K0, 'Tela')
    for g, y, r in ((0, 1.185, .078), (180, 1.170, .058)): p, n = s0(g, y); disco(m, p + n*.024, n, r, .012, L1, 'Cuero', n=16, col_canto=L2); aro(m, p + n*.042, n, r*.86, .0175, A2, n=20, n2=7); [m.gema(p + n*.036 + (X*math.cos(t) + uni(np.cross(n, X))*math.sin(t))*r*.44, n, .010, .008, O1, 'Metal', n=7) for t in (.8, 2.35, 3.9, 5.5)]
def hierro_hombro(m, sg=-1):
    """El pedazo del trineo que quedó, de hombrera; los carámbanos no se le derriten nunca."""
    l = 'D' if sg > 0 else 'I'; H_ = HOMBRO*V(sg, 1, 1); br = uni(CODO*V(sg, 1, 1) - H_); al_hombro(m, l, H_); ex = uni(V(sg, .10, 0) - br*np.dot(V(sg, .10, 0), br)); la = np.cross(br, ex)*sg; es = (math.radians(1)*.20, 1.0)
    for j, (h0, h1, r0, r1, w) in enumerate([tuple(q*KH for q in z[:4]) + z[4:] for z in ((.215, .080, .214, .196, 78), (.095, -.070, .204, .140, 86))]):
        f = superficie(lambda g, h, r0=r0, r1=r1, h0=h0, h1=h1: H_ + (ex*math.cos(math.radians(g)) + la*math.sin(math.radians(g)))*mz(r1, r0, (h - h1)/(h0 - h1)) + br*(h - .040*(1 - math.cos(math.radians(g)))), lambda g, h: H_ + br*h); B = linea([(-w, h0, 1), (0, h0 + .020), (w, h0, 1), (w*.94, h1, 1), (0, h1 - .010), (-w*.94, h1, 1)], cerrada=True, n=4); chapa(m, f, B, du=12, dv=.05, grosor=.018, col=chapa_ac(.32 + .08*j), esc=es); ribete(m, f, linea([(-w, h0, 1), (0, h0 + .020), (w, h0, 1)], n=5), .0140, A3 if RAREZA in ('normal', 'superior') else O1, alza=.004, esc=es, paso=.05, n=6)
        [m.gema(*(lambda q: (q[0] + q[1]*.020, q[1]))(f(g, h0 - .034)), .0130, .010, A0 if RAREZA in ('normal', 'superior') else O0, 'Metal', n=7) for g in np.linspace(-w*.82, w*.82, 6)]
        if not j:
            for i, g in enumerate(np.linspace(-w*.86, w*.86, 9)): p, n = f(g, h0 + .010); L_ = (.105, .170, .130, .205, .155, .220, .125, .175, .095)[i]; m.loft([np.array([p + br*L_*t + n*.004 + (la*math.cos(q) + n*math.sin(q))*.020*r for q in np.linspace(0, 2*math.pi, 7)[:-1]]) for t, r in ((-.12, 1.0), (.25, .82), (.65, .45), (1, .04))], lambda u, k, c, nn: mz(I1, I0, u) if k % 2 else mz(I2, I1, u), 'HieloR', jit=.05)
    c = H_ + uni(ex*.55 - br*.84)*.186; n_ = uni(ex*.55 - br*.84); s_, t_ = marco(n_, Y)
    for x, y, L_, r in ((0, 0, .230, .050), (.072, .038, .150, .038), (-.070, .028, .165, .040), (.012, -.075, .130, .035)): m.loft([np.array([c + s_*x + t_*y + uni(n_ + s_*x*3 + t_*y*3)*L_*t + (s_*math.cos(q) + t_*math.sin(q))*r*e for q in np.linspace(0, 2*math.pi, 6)[:-1]]) for t, e in ((-.25, 1), (.55, .82), (1, .04))], lambda u, k, cc, n: (I0, I1, I2)[k % 3], 'HieloR', jit=.05)
def brazal_hierro(m, sg):
    l = 'D' if sg > 0 else 'I'; C, W = (q*V(sg, 1, 1) for q in (CODO, MUNECA)); m.en('Antebrazo' + l); f = alrededor(C, W, V(sg, .35, -.35), lambda g, t: G.RA(t) + .026); m.loft([np.array([f(g, t)[0] for g in np.linspace(0, 360, 21)[:-1]]) for t in (.16, .20, .90, .94)], lambda u, k, c, n: cuero(n, .5), 'Cuero', (False, False), jit=.05); es = (math.radians(1)*.12, .30)
    g_ = superficie(lambda g, t: (lambda q: q[0] + q[1]*.012)(f(g, t)), lambda g, t: mz(C, W, t)); B = linea([(-64, .24, 1), (0, .16), (64, .24, 1), (56, .84, 1), (0, .92), (-56, .84, 1)], cerrada=True, n=4); chapa(m, g_, B, du=16, dv=.16, grosor=.014, col=chapa_ac(.40), esc=es); [m.gema(*(lambda q: (q[0] + q[1]*.016, q[1]))(g_(g, t)), .0110, .009, O1, 'Metal', n=7) for g in (-44, 44) for t in (.32, .54, .76)]
    for t in (.30, .56, .80): m.tubo([mz(C, W, t) + (f(g, t)[0] - mz(C, W, t))*1.17 for g in np.linspace(0, 360, 19)], [.0120]*19, R1 if t != .56 else R2, 'Tela', n=6, tapas=(False, False))
    copo(m, g_, 0, .53, .052, es, .016, I0, 'HieloR', .008, pata=False)
def cinto_berserker(m):
    m.pieza('Cinto', (0, ya(.885), -.005), 'Cadera'); an = lambda y, k: np.array([PC(g, y, k) for g in np.linspace(0, 360, 41)[:-1]]); m.loft([an(.800, .040), an(.808, .058), an(.908, .060), an(.916, .042)], lambda u, k, c, n: cuero(n), 'Cuero', (False, False), jit=.05)
    for y in (.818, .898): m.tubo([PC(g, y, .062) for g in np.linspace(0, 360, 41)], [.0085]*41, A3 if RAREZA in ('normal', 'superior') else O2, 'Metal', n=5, tapas=(False, False))
    [m.gema(PC(g, .858, .062), polar(g), .0150, .011, O1, 'Metal', n=7) for g in range(26, 340, 24) if g not in (170, 194)]; c = PC(0, .858, .066); disco(m, c, Z, .078, .016, A3, n=18, col_canto=A2); aro(m, c + Z*.018, Z, .068, .0130, A1, n=20, n2=6); f = superficie(lambda x, y: c + X*x + Y*y + Z*.016, lambda x, y: c - Z); huella(m, f, 0, -.004, .046, O1, alza=.004, alto=.012)
    d = polar(58); a = PC(58, .846, .070); s = uni(np.cross(Y, d)); aro(m, a - Y*.030 + d*.014, d, .046, .0120, A2, n=16, n2=6)                                 # la argolla con la cuerda del trineo, cortada
    cuerda(m, [a - Y*.070 + d*.016, a - Y*.170 + d*.034 + s*.012, a - Y*.290 + d*.034 - s*.006, a - Y*.400 + d*.020 + s*.010], .0240, R1, R2, n=7); q = a - Y*.405 + d*.020 + s*.010; az = random.Random(3); [m.mechon(q, uni(V(az.uniform(-.55, .55), -1, az.uniform(-.55, .55))), .085, .012, .008, R2, R0, quilla=.7, perfil=((0, .7), (.6, 1), (1, .3)), mat='Tela') for _ in range(9)]
def parches(m):
    """Se cae, se rompe el pantalón y lo cose. En ese orden, todos los días."""
    for l, g, t, r_, c in (('D', 8, .84, .056, 1), ('I', 6, .80, .048, 0)):
        sg = 1 if l == 'D' else -1; H_, R = INGLE*V(sg, 1, 1), RODILLA*V(sg, 1, 1); m.en('Muslo' + l); f = alrededor(H_, R, Z, lambda g_, t_: G.RM(t_) + .062); es = (math.radians(1)*.20, .40); B = [(sg*g + x*r_/es[0], t + y*r_/es[1]) for x, y in ((-1, -.8), (.9, -1), (1, .85), (-.85, 1))]; chapa(m, f, B, du=9, dv=.08, grosor=.010, col=(lambda u, v, p, n, d: rojo(n, .45)) if c else (lambda u, v, p, n, d: lino(n, .4)), mat='Tela', esc=es); costura(m, [(*(lambda q: (q[0] + q[1]*.012, q[1]))(f(*(np.array(B[i]) + (np.array(B[(i + 1) % 4]) - np.array(B[i]))*u))), uni((f(*B[(i + 2) % 4])[0] - f(*B[i])[0])*1.0)) for i in range(4) for u in (.1, .4, .7)], .016, .0050, L3, 'Tela')
def faldar(m):
    """Tiras de cuero con chapas: suenan cuando corre, y corre siempre."""
    for i, g in enumerate((-66, -40, -14, 14, 40, 66, 128, 156, 204, 232)):
        dd = polar(g); A_ = PC(g, .816, .046); s_ = uni(np.cross(Y, dd)); L = .255 if abs(g) < 90 else .220; m.pieza(f'Tira{i}', A_, 'Cadera'); f = superficie(lambda x, t, A_=A_, dd=dd, s_=s_, L=L: A_ + s_*x*.050 - Y*(L*t + .030*max(0, t - .82)/.18*(1 - abs(x))) + dd*(.24*L*t + .010 - .010*x*x), lambda x, t, A_=A_, dd=dd, L=L: A_ - Y*L*t - dd*.2); pano(m, f, np.linspace(-1, 1, 5), np.linspace(0, 1, 7), .013, lambda u, v, c, n, i=i: R1 if v > .88 else cuero(n, .5) if i % 2 else cuero(n, .30), 'Cuero'); [m.gema(*(lambda q: (q[0] + q[1]*.014, q[1]))(f(0, t)), .0150, .010, A1 if RAREZA in ('normal', 'superior') else O1, 'Metal', n=7) for t in (.30, .62)]
def grampon(m, sg):
    """Grampones amarrados a la pata, con los dedos afuera: para agarrarse al hielo, no para frenar."""
    l = 'D' if sg > 0 else 'I'; K = TOBILLO*V(sg, 1, 1); R = RODILLA*V(sg, 1, 1); x = K[0]; e = uni(K - R); m.en('Canilla' + l); S, N = marco(e, V(0, .1, 1))
    for i, t in enumerate(np.arange(.42, 1.06, .105)): r = G.RC(min(1, t)) + .018; q = lambda tt, r_: np.array([p + e*.020*(1 if i % 2 else -1)*np.dot(uni(p - mz(R, K, tt)), S) for p in ovalo(mz(R, K, tt), S, N, r_, r_, n=14, p=2.2, fase=.5)]); m.loft([q(t - .066, r - .013), q(t - .046, r + .001), q(t + .046, r - .001), q(t + .066, r - .014)], (lambda u, k, c, n: lino(n, .60)) if i % 2 else (lambda u, k, c, n: lino(n, .42)), 'Tela', jit=.05)
    [m.tubo([mz(R, K, t) + (S*math.cos(a) + N*math.sin(a))*(G.RC(t) + .030) for a in np.linspace(0, 2*math.pi, 21)], [.0140]*21, R1, 'Tela', n=6, tapas=(False, False)) for t in (.40, .70)]
    m.en('Pie' + l); an = lambda z, k, y0=.0: [V(x + sg*.006 + math.sin(a)*(.128 + k), .070 + math.cos(a)*(.092 + k), z - .010*math.cos(a)) for a in np.linspace(-1.75, 1.75, 13)]
    for z in (.070, -.040): P = an(z, .010 if z > 0 else .026); banda_ = [np.array([p + Z*.024, p + uni(p - V(x, .05, z))*.012 + Z*.018, p + uni(p - V(x, .05, z))*.012 - Z*.018, p - Z*.024]) for p in P]; m.loft(banda_, lambda u, k, c, n: cuero(n, .5), 'Cuero', jit=.05); m.gema(P[6] + Y*.014, Y, .016, .012, O1, 'Metal', n=8)
    for sx in (1, -1):
        m.caja(V(x + sg*.006 + sx*.134, .034, .010), Z, Y, X, (.120, .024, .012), acero_plano, 'Metal', b=.25)
        for z in (-.080, .010, .100): m.loft([np.array([V(x + sg*.006 + sx*(.140 + .016*t), .044 - .046*t, z) + V(math.cos(q)*.6, 0, math.sin(q))*.024*r for q in np.linspace(0, 2*math.pi, 5)[:-1]]) for t, r in ((0, 1), (.5, .66), (1, .06))], lambda u, k, c, n: A1 if k % 2 else A2, 'Metal', jit=.04)
acero_plano = lambda u, k, c, n: acero_(n, .40)
def casco_hierro(m):
    """El casco abollado, y el copete: se le congeló un invierno y ya no se lo piensa sacar."""
    m.pieza('Casco', h_(0, .20, -.05), 'Cabeza'); f = domo(.024); lo = lambda t: .108 - .085*abs(math.cos(math.radians(t)))**1.6 + .058*gau(t, 90, 13); ts = np.linspace(8, 172, 27); ss = np.linspace(0, 1, 12); Fz = lambda t, s_: mz(lo(t), -.325, s_); FE = RAREZA in ('normal', 'superior')
    tela(m, [[(lambda q, w: (q[0] + q[1]*w, q[1]))(f(t, Fz(t, s_)), .006*math.sin(t*.11 + s_*9)) for t in ts] for s_ in ss], .020, lambda u, v, c, n: acero_(n, .30 if int(v*6) % 2 else .38), 'Metal', jit=.05)
    P = [f(t, lo(t)) for t in ts]; m.loft([np.array([p + n*.006 + Z*.018, p + n*.032 + Z*.014, p + n*.034 - Z*.034, p + n*.006 - Z*.040]) for p, n in P], lambda u, k, c, n: mz(A3, A1, sube(n, .55)) if FE else mz(O3, O1, sube(n, .5)), 'Metal', jit=.05); [m.gema(P[i][0] + P[i][1]*.034 - Z*.010, P[i][1], .0135, .011, O1 if FE else A0, 'Metal', n=7) for i in range(1, 27, 3)]
    for t0, w in ((90, 11), (38, 6), (142, 6)):                                                                          # las costillas del casco, con remaches
        zs = np.linspace(lo(t0) - .02, -.320, 11); S = [[f(t0 + x*w, z) for x in (-1, -.8, .8, 1)] for z in zs]; m.loft([np.array([q[0][0] + q[0][1]*.014, q[1][0] + q[1][1]*.036, q[2][0] + q[2][1]*.036, q[3][0] + q[3][1]*.014]) for q in S], lambda u, k, c, n: mz(A4, A2, sube(n, .5)) if FE else mz(O3, O1, sube(n, .45)), 'Metal', jit=.05)
        if t0 != 90: [m.gema(p + n*.036, n, .0125, .010, O1 if FE else A0, 'Metal', n=7) for p, n in (f(t0, z) for z in zs[1::2])]
    az = random.Random(63)
    for j, (z, L_) in enumerate(((-.300, .190), (-.225, .175), (-.150, .150))):                                          # la melena de la nuca, que se le sale por debajo
        for i, t in enumerate(np.linspace(192, 348, 15 - j)): p, n = f(t + az.uniform(-3, 3), z); m.mechon(p - n*.016, uni(-Y*.85 + n*.40 - Z*.35 + X*az.uniform(-.2, .2)), L_*az.uniform(.85, 1.15), .040, .018, N4, N1 if i % 3 else B1, arriba=n, dobla=(0, -.2, .05), quilla=.5, perfil=PUA, jit_p=.05)
    for sg in (1, -1):
        A = V(sg*.176, .150, -.034); su = uni(V(sg*.20, 1, -.06)); mi = uni(V(sg*.30, .05, 1)); aro(m, h_(*(A + su*.124)) - mi*.034, su, .126, .0170, A3 if FE else O2, 'Metal', n=18, n2=6, arriba=mi, r2=.088); q, nq = f(90 - sg*92, lo(0) - .040); m.pieza('Correa' + ('D' if sg > 0 else 'I'), q, 'Casco'); cinta(m, [q + nq*.014 + V(-sg*.030*u*u, -.150*u, .012*u) for u in np.linspace(0, 1, 6)], nq, .024, .010, lambda u, v, c, n: cuero(n, .5), 'Cuero'); m.en('Casco')
    p, n = f(90, .118); d_ = uni(n + Z*.7); g_ = superficie(lambda x, y: p + d_*.034 + X*x + uni(np.cross(d_, X))*-y, lambda x, y: p - d_); disco(m, p + d_*.026, d_, .046, .010, A4, n=14, col_canto=A2); copo(m, g_, 0, 0, .046, alza=.006, col=I0, mat='HieloR', alto=.010, pata=False); az = random.Random(17)
    for i, (z, L_, r) in enumerate(((.075, .150, .046), (.025, .225, .060), (-.035, .290, .070), (-.105, .315, .072), (-.175, .300, .070), (-.245, .255, .062), (-.300, .190, .052))):              # la cresta de hielo
        for x, k_ in ((0, 1.0), (.034, .62), (-.036, .66)):
            p, n = f(90 - x*160, z + (0 if not x else -.018)); u_ = uni(n*(.92) - Z*(.30 + .10*i) + X*x*7 + V(az.uniform(-.05, .05), 0, 0)); s_, t_ = marco(u_, Z); m.loft([np.array([p + u_*L_*k_*t + (s_*math.cos(q)*.72 + t_*math.sin(q))*r*(.8 if x else 1)*e for q in np.linspace(0, 2*math.pi, 6)[:-1] + .3]) for t, e in ((-.08, 1.05), (.18, .92), (.62, .58), (1, .03))], (lambda u, k, c, nn: mz((I2, I1, I3, I1, I2)[k % 5], I0, min(1, .12 + .85*u))) if RAREZA != 'legendario' else V(1, 1, 1), 'HieloR' if RAREZA != 'legendario' else AM[(i + (0 if not x else 1 if x > 0 else 3)) % 4], jit=.05)
def hacha(m, Q, a, d, k=1.0, pz='Hacha'):
    """Los dos frenos del trineo, arrancados de cuajo: dos garras por atrás y, por delante, el filo que se congeló solo."""
    a = uni(a); d = uni(np.asarray(d, float) - a*np.dot(d, a)); w = np.cross(a, d); Q = np.asarray(Q, float); q = lambda x, y, z=0.0: Q + (d*x + a*y + w*z)*k; m.pieza(pz, (0, 0, 0)); T_ = .50
    m.loft([ovalo(q(.012*math.sin((y + .22)*4), y), d, w, r*1.15*k, r*k, n=9, p=2.6, fase=.5) for y, r in ((-.235, .022), (-.225, .036), (-.190, .034), (-.170, .028), (.10, .027), (.36, .030), (T_ + .075, .031), (T_ + .090, .024))], lambda u, kk, c, n: mz(M3, M1, sube(n, .5, .3, .2)), 'Cuero', jit=.07)
    for i in range(12): c = q(.012*math.sin((-.125 + .021*i + .22)*4), -.125 + .021*i); m.tubo([c + (d*math.cos(t)*.034 + w*math.sin(t)*.031)*k for t in np.linspace(0, 2*math.pi, 13)], [.0115*k]*13, R1 if i % 2 else R2, 'Tela', n=5, tapas=(False, False))
    m.loft([ovalo(q(0, y), d, w, .052*k*r, .046*k*r, n=8, p=3.4, fase=.5) for y, r in ((T_ - .135, .8), (T_ - .125, 1), (T_ + .045, 1), (T_ + .055, .8))], acero_plano, 'Metal', jit=.04); [m.gema(q(0, T_ + y, z*.046), w*z, .0135*k, .010*k, O1, 'Metal', n=7) for y in (-.095, .015) for z in (1, -1)]
    H_ = [(-.255, .150, .172, .002), (-.215, .115, .238, .010), (-.140, .072, .292, .015), (-.050, .040, .318, .018), (.040, .055, .312, .017), (.110, .100, .280, .013), (.165, .150, .225, .008), (.195, .186, .196, .002)]      # la hoja: (alto, donde nace, filo, grosor)
    m.loft([np.array([q(x0, T_ - .040 + y, g), q(mz(x0, x1, .66), T_ - .040 + y, g*.95), q(x1, T_ - .040 + y, 0), q(mz(x0, x1, .66), T_ - .040 + y, -g*.95), q(x0, T_ - .040 + y, -g)]) for y, x0, x1, g in H_], lambda u, kk, c, n: (acero_(n, .40), mz(I1, I0, .7), mz(I1, I0, .4), acero_(n, .40), A3)[kk], 'Metal', jit=.05)
    for z in (1, -1): f = superficie(lambda x, y, z=z: q(x, T_ - .050 + y, z*.017), lambda x, y: q(x, T_ - .050 + y, 0)); copo(m, f, .118, .0, .050*k, col=O1, alto=.008, pata=False); m.loft([np.array([q(x1 + e, T_ - .040 + y, h) for e, h in ((-.030, .007*z), (.006, 0), (-.034, .012*z))]) for y, x0, x1, g in H_[1:-1]], I0, 'HieloR', jit=.03)
    if RAREZA == 'legendario': m.tubo([q(x1 + .006, T_ - .040 + y, 0) for y, x0, x1, g in H_], [.0100*k]*len(H_), V(1, 1, 1), 'Aurora2', n=5, jit=0)
    for y0, z0 in ((-.010, .030), (-.010, -.030), (-.100, 0)):                                                            # las garras del freno
        cl = [(0, (0, y0, z0*.4)), (.30, (-.100, y0 + .040, z0)), (.60, (-.185, y0 + .010, z0*1.25)), (.85, (-.215, y0 - .075, z0*1.3)), (1, (-.190, y0 - .140, z0*1.3))]; m.tubo([q(*curva([(t, np.array(p)) for t, p in cl], u)) for u in np.linspace(0, 1, 11)], [k*r for r in np.interp(np.linspace(0, 1, 11), (0, .5, .8, 1), (.026, .023, .018, .002))], lambda u, kk, c, n: A0 if u > .82 else acero_(n, .40), 'Metal', n=7, jit=.04)
    for i, (x, y, L_) in enumerate(((.10, -.245, .070), (.16, -.225, .095), (.215, -.190, .060))): c = q(x, T_ - .040 + y); m.gema(c - Y*L_*.4*k, -Y, .014*k, L_*.75*k, I0, 'HieloR', n=5, h2=.012)
    c = q(0, -.240); aro(m, c - a*.018*k, w, .024*k, .0085*k, A2, n=12, n2=5); cuerda(m, [c - a*.036*k, c - a*.05*k - Y*.050, c - a*.05*k - Y*.110 + d*.010], .0130*k, R1, R2, n=6)

# ============================================================================== solo en el legendario
def brillos(m, E, t):
    """La noche se le quedó en la ropa: estrellas en la tela y un hilo de aurora en los bordes."""
    f = torso_en(E); az = random.Random(77); m.pieza('Estrellitas', (0, 0, 0))
    if t != 'berserker':
        for i in range(46): g = az.uniform(-150, 150); y = az.uniform(.93, 1.28); p, n = superficie(lambda a, b: f(a, b, .052 if t == 'ninja' else .056), lambda a, b: f(a, b, -.2))(g, y); r = az.choice((.0050, .0065, .0095)); m.gema(p, n, r, .004, V(1, 1, 1), 'Brillo', n=4)
    cinta_aurora(m, E, .26 if t == 'berserker' else .06)
def cinta_aurora(m, E, sube=0.0):
    """La aurora lo sigue: una cinta de luz que flota detrás de él, de un brazo al otro."""
    az = random.Random(5); cl = [(0, (1.01, 0.76, -0.61)), (.12, (1.23, 1.17, -0.73)), (.25, (1.13, 1.70, -0.87)), (.37, (0.88, 2.26, -0.85)), (.44, (0.55, 2.67, -0.80)), (.50, (0.03, 2.82, -0.78)), (.56, (-0.53, 2.67, -0.78)), (.63, (-0.88, 2.26, -0.78)), (.75, (-1.13, 1.70, -0.73)), (.88, (-1.23, 1.17, -0.61)), (1, (-0.98, 0.76, -0.52))]; m.pieza('CintaAurora', (0, 0, 0)); K = 72
    ce = lambda u: curva([(t, np.array(p)) for t, p in cl], u) + Y*sube*math.sin(math.pi*u)**2 + V(.030*math.sin(u*23), .055*math.sin(u*19 + .6), .05*math.sin(u*15))
    for q in range(9):                                                                                                   # nueve hebras: juntas en las puntas, abiertas y ondeando arriba
        mt = AM[(0, 0, 1, 1, 2, 2, 3, 3, 1)[q]]; P = [ce(u) + (V((u - .5)*1.9, .90*math.sin(math.pi*u), 0))*(.026*q - .05)*(.35 + math.sin(math.pi*u) + .45*math.sin(u*17 + q*.22)) + V(0, 0, -.012*q) for u in np.linspace(0, 1, K)]; m.tubo(P, [(.0160 if q % 2 else .0105)*min(1, 5*math.sin(math.pi*(i + .5)/K)) + .001 for i in range(K)], V(1, 1, 1), mt, n=5, aplana=1.2, jit=0)
    for i in range(34): u = az.random(); p = ce(u); m.gema(p + V(az.gauss(0, .10), az.gauss(0, .10), az.gauss(0, .05)), Y, .010, .019, V(1, 1, 1), 'Brillo' if i % 3 else AM[i % 4], n=4)
def hilo_ninja(m):
    for l in 'DI': sg = 1 if l == 'D' else -1; R, K = RODILLA*V(sg, 1, 1), TOBILLO*V(sg, 1, 1); S, N = marco(uni(K - R), V(0, .1, 1)); m.en('Canilla' + l); m.tubo([mz(R, K, .345) + (S*math.cos(a) + N*math.sin(a))*(G.RC(.36) + .044) for a in np.linspace(0, 2*math.pi, 21)], [.0080]*21, V(1, 1, 1), 'Aurora2', n=5, tapas=(False, False), jit=0)

# ============================================================================== lo que se pone en cada clase
def vestir(m, t):
    """Lo rígido: sigue a cada pieza del cuerpo."""
    S_ = (1, -1)
    if t == 'ninja':
        for s in S_: brazal_ninja(m, s); tabi(m, s)
        [(H.trapecio(m, s), H.hombro_peludo(m, s), H.pelaje_brazo(m, s, ante=.10)) for s in S_]; H.copete(m); sode(m, 1); pantalon_ninja(m); obi(m); colgados_ninja(m); faldones_ninja(m); cinta_ninja(m); GESTO.get('mascara') and mascara(m); RAREZA == 'legendario' and hilo_ninja(m)
    elif t == 'brujo':
        for s in S_: bota_fieltro(m, s); H.trapecio(m, s); H.hombro_peludo(m, s); H.pelaje_brazo(m, s, ante=.12); brazal_aurora(m, s)
        pantalon_ninja(m, lambda u, k, c, n: mz(E4, E3, sube(n, .5)), hasta=.60)
        cinto_brujo(m); colgados_brujo(m); capucha_bruja(m)
    else:
        H.pelaje_torso(m)
        for s in S_: H.pelaje_brazo(m, s); H.pelaje_pata(m, s); brazal_hierro(m, s); grampon(m, s)
        [(H.trapecio(m, s), H.hombro_peludo(m, s)) for s in S_]; hierro_hombro(m, -1); pantalon_ninja(m, lambda u, k, c, n: tela_(n, .46)); parches(m); cinto_berserker(m); faldar(m); casco_hierro(m)
def telas(m, E, t, d):
    """Lo blando y las armas: se hacen con la postura ya puesta."""
    ej = lambda a, q: q if a is None or isinstance(a, int) else a
    if RAREZA == 'legendario': brillos(m, E, t)
    if t == 'ninja':
        jaqueta(m, E, d); nudo_cinta(m, E, d); cuerda_pecho(m, E); bufanda(m, E, d, not GESTO.get('mascara')); emblema_espalda(m, E); espalda_ninja(m, E, d.get('tronco', True))
        if d.get('arma') is not None: Q, a, de = E.agarre('I'); ninjato(m, Q, ej(d['arma'], a), d.get('mira', V(0, 0, 1)))
        if d.get('shuriken'): c, n = d['shuriken'](E); m.pieza('Shuriken', (0, 0, 0)); copo_acero(m, c, n, d.get('sh_r', .205))
    elif t == 'brujo':
        abrigo(m, E, d); capa_estrellas(m, E, d); cuello_piel(m, E, d)
        if d.get('arma') is not None: Q, a, de = E.agarre('I'); E._frasco = patin(m, Q, ej(d['arma'], a), d.get('mira', V(-1, 0, .25)))
    else:
        manto_invierno(m, E, d); arnes(m, E)
        for l, c_a, c_m in (('I', 'arma', 'mira'), ('D', 'arma2', 'mira2')):
            if d.get(c_a) is not None: Q, a, de = E.agarre(l); hacha(m, Q, ej(d[c_a], a), d.get(c_m, V(0, 0, 1)), 1.55, 'Hacha' + l)
