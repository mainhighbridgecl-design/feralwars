"""La ropa y las armas del Labrador nuevo: Brujo (la suya), Chamán y Rastreador. Todo se pone y se saca por partes, en las cinco ranuras del juego: casco, armadura, pantalones,
zapatos y arma. Nada le tapa los hombros ni los brazos: es un perro fuerte y se tiene que notar. Y todo está mordido, porque todo lo prueba:

  Brujo       La luna del báculo es la de verdad: le falta el mordisco que le dio él. Al libro le faltan tres hechizos, que se comió. Lleva una ollita, por si da hambre, y la bota
              izquierda le duró un día.
  Chamán      Los Labradores excavan. Todo lo que lleva lo desenterró: la máscara, el tambor, la raíz que usa de báculo (la mordió para saber qué era) y los hongos que brillan.
  Rastreador  Sigue rastros como detective, y casi siempre terminan en una cocina. El trabuco dispara galletas duras, y a la espalda va su hueso de la suerte.

pal(rareza, clase) pone los colores: las cuatro rarezas son las fases de la luna.
"""
import math, random
import numpy as np
import labrador_luna as L
from labrador_luna import *
GR = copia('golden_retriever_ropa', golden_retriever=G)                                                                 # del Golden, solo los ayudantes: telas que siguen al cuerpo, huella, cuentas, pluma, hoja
huella, cuentas, pluma_, hoja = GR.huella, GR.cuentas, GR.pluma_, GR.hoja
def torso_en(E):
    """La superficie del cuerpo ya posado: f(grados, altura, k) -> punto. k: cuánto se separa."""
    a, b = CINTURA
    def f(g, y, k=0.0):
        x = P_C(g, y, k) if y < a else P_T(g, y, k) if y > b else mz(P_C(g, y, k), P_T(g, y, k), (y - a)/(b - a)); w = suave((y - a + .06)/.22); return mz(E.mundo('Cadera', x), E.mundo('Torso', x), w)
    return f
GR.torso_en = torso_en
def PC(g, y, k=0.0): return P_C(g, y, k)
def cuello(E, g, y, k): c = math.cos(math.radians(g)); return E.mundo('Pecho', V(math.sin(math.radians(g))*(.310 + k), y, .030 + c*((.250 if c > 0 else .262) + k)))

# ------------------------------------------------------------------------------ colores
RAREZAS = ('normal', 'superior', 'epico', 'legendario')
def pal(r='superior', clase='brujo'):
    """Los colores de cada clase en cada rareza: las fases de la luna. Normal, sin luna (gastada, sin color); superior, la suya; épica, la luna roja del eclipse; legendaria, la luna llena.
    E: la tela de la clase; T: los ribetes; R: el color que salta; M: madera; L: cuero; A: fierro; O: bronce y oro; LU: la luna; S: la piedra verde; K: hueso y lino; P: el pantalón."""
    g = globals(); g['RAREZA'], g['CLASE'] = r, clase; q = lambda n, *h: g.update({n + str(i): x for i, x in enumerate(c_(*h))}); i_ = RAREZAS.index(r); el = lambda *o: o[i_]
    q('E', *el(('#b9b5c0', '#868291', '#615e6c', '#43414d', '#28262f'), dict(brujo=('#bba8ff', '#7b62dc', '#4d3aa6', '#312472', '#1b1344'), chaman=('#a4f2e4', '#3ec4b6', '#1d918f', '#136366', '#0a3c42'), rastreador=('#ecd0a0', '#c99d63', '#98703f', '#6b4c2b', '#3f2c1a'))[clase], ('#ffb4de', '#dd5aa6', '#96307c', '#5e1c58', '#300d30'), ('#a9c6ff', '#4a66c4', '#283883', '#171f56', '#0b0f30')))
    q('T', *el(('#cfc8b4', '#9a937e', '#696353', '#3e3a30'), dict(brujo=('#e3ffbe', '#a5e67f', '#57a655', '#2c6338'), chaman=('#ffe2a0', '#f6b445', '#bd7a22', '#70440f'), rastreador=('#ffc48a', '#f68a34', '#c05a18', '#6e300c'))[clase], ('#ffe2a8', '#ffb054', '#cc6f2c', '#74351a'), ('#fff6c0', '#ffd24a', '#d0902a', '#7a4a14')))
    q('R', *el(('#c9b3ac', '#957972', '#695049', '#3d2c28'), dict(brujo=('#ffb0d0', '#cf4f8e', '#8c2d68', '#4b173f'), chaman=('#ffb097', '#ee6a4b', '#b8402e', '#671f1c'), rastreador=('#d98a94', '#a8404f', '#742636', '#431522'))[clase], ('#d8b0ff', '#9a5ae0', '#643096', '#36174f'), ('#ffffff', '#dfe8ff', '#9fb2dc', '#5a6a98')))
    q('M', *(('#dfae78', '#a9764a', '#7a5033', '#523422', '#301d13') if i_ < 2 else ('#d79aa0', '#96555f', '#693542', '#45202d', '#28111a') if i_ == 2 else ('#fff8e6', '#eadfc8', '#c2b295', '#8d7d64', '#544936')))
    q('L', *(('#c98d5a', '#93603a', '#613c27', '#372118') if i_ < 2 else ('#c07a8c', '#83445a', '#55283c', '#2f1421') if i_ == 2 else ('#f2dcb0', '#c49a5c', '#85602f', '#4a3315')))
    q('A', *el(('#c4c5ca', '#8b8c95', '#62636d', '#43444d', '#282930'), ('#f1f5fa', '#b6c0d0', '#7f8ba1', '#515b71', '#2b3141'), ('#fbeaf4', '#d3a6c0', '#98647f', '#633a52', '#351b2c'), ('#ffffff', '#fbeec8', '#e2c684', '#b08c48', '#6a4f22')))
    q('O', *el(('#d6c6a2', '#a8946c', '#76654a', '#453a2a'), ('#fff0b0', '#ffcd58', '#d6922e', '#85541c'), ('#ffdcc0', '#ff9e6a', '#cf5a3c', '#7c2a22'), ('#fffbd8', '#ffe06e', '#f2ae34', '#a66a1c')))
    q('LU', *el(('#dcded6', '#b9bcb2', '#8f938a', '#686c64'), ('#fbffdc', '#e6f7a8', '#b4d877', '#7ba557'), ('#ffe6d2', '#ff9f86', '#e0594f', '#96283a'), ('#ffffff', '#fff3b4', '#ffd75c', '#d99a30')))
    q('S', *el(('#c2ccc4', '#8a988f', '#5e6b64', '#353f3a'), ('#8ef0c0', '#38c98a', '#1b8659', '#0d4532'), ('#ffc0e6', '#f0589e', '#a82470', '#56103c'), ('#ffffff', '#b8e2ff', '#5aa8f0', '#2456a8')))
    q('K', *el(('#dcd8cc', '#bdb7a8', '#928b7c'), ('#fffaf0', '#efe4cd', '#c2ad8c'), ('#fff2f4', '#ecd2d8', '#bd959f'), ('#ffffff', '#fff3d4', '#e6c98c')))
    q('P', *el(('#85827c', '#5f5c58', '#3c3a38'), dict(brujo=('#5b4a9a', '#372a6c', '#1a1240'), chaman=('#8a6a48', '#62482f', '#3a2a1c'), rastreador=('#7c8654', '#5a623f', '#39402a'))[clase], ('#7c3a72', '#52224e', '#2c1030'), ('#39498e', '#232d62', '#11163a')))
    for i in range(5): setattr(GR, f'E{i}', g[f'E{i}'])
pal()
def materiales_ropa(m): GR.materiales_ropa(m); m.material('Queso', (.66, .66, .60), emis=(.15, .20, .09), fuerza=1.0, rug=.9); m.material('Piedra', (.55, .62, .58), emis=(.03, .17, .09), fuerza=1.0, rug=.25); m.material('Sombra', (.16, .11, .24), emis=(.035, .010, .085), fuerza=1.0, rug=.4)
sube = lambda n, a=.45, y=.45, z=.20: min(1, max(0, a + y*n[1] + z*n[2]))
tela_ = lambda n, a=.44: mz(E4, E2, sube(n, a, .50, .22)) if a < .5 else mz(E3, E1, sube(n, a - .1, .50, .22))
cuero = lambda n, a=.42: mz(L3, L1, sube(n, a, .50, .18))
madera = lambda n, a=.45: mz(M4, M1, sube(n, a, .42, .22))
hueso_ = lambda n, a=.55: mz(K2, K0, sube(n, a, .42, .20))
fierro = lambda n, a=.44: mz(A4, A1, sube(n, a, .50, .16))
def oro(u, k, c, n): return mz(O3, O1, sube(n, .55, .45, .2))
F_ = lambda col, a=None: (lambda u, k, c, n: col(n) if a is None else col(n, a))

# ------------------------------------------------------------------------------ ayudantes
def parte(m, n, *a):
    """Desde aquí empieza algo que se mueve solo (la punta del sombrero, un colgante). En el boceto no cambia nada; en el modelo que se anima, pasa a su propia pieza."""
    f = getattr(m, 'partes', None)
    if f and n in f: f[n](*a)
def pano(m, f, us, vs, g_, col, mat='Tela', jit=.04): tela(m, [[f(u, v) for u in us] for v in vs], g_, (lambda a, b, c, n: col(b, a, c, n)) if callable(col) else col, mat, jit)      # col(a lo ancho, hacia abajo, punto, normal)
def banda(m, s, P, w, g, col, mat='Cuero', n=6, canto=None, jit=.04):
    """Una correa plana que sigue una línea de la superficie s(u, v)."""
    P = linea(P, n=n); S = []
    for i, q in enumerate(P):
        p, nn = s(*q); a, b = s(*P[max(0, i - 1)])[0], s(*P[min(len(P) - 1, i + 1)])[0]; t = uni(b - a); nn = uni(nn - t*np.dot(nn, t)); W = np.cross(nn, t); S.append((p, t, nn, W))
    m.loft([np.array([p + W*w, p + W*w*.82 + nn*g, p - W*w*.82 + nn*g, p - W*w, p - nn*.004]) for p, t, nn, W in S], (lambda u, k, c, nn: canto if canto is not None and k in (0, 2) else col(u, k, c, nn) if callable(col) else col), mat, jit=jit); return S
def cinta(m, P, N, w, g, col, mat='Tela', nx=5, jit=.04, onda_=0.0):
    """Un paño largo y angosto a lo largo de P, que mira hacia N."""
    K = len(P); F = []
    for i in range(K):
        d = uni(P[min(K - 1, i + 1)] - P[max(0, i - 1)]); n = np.asarray(N[i] if isinstance(N, list) else N, float); n = uni(n - d*np.dot(n, d)); s = np.cross(n, d); ww = w(i/(K - 1)) if callable(w) else w; F.append([(P[i] + s*ww*x + n*onda_*math.cos(x*3.1 + i*.9), n) for x in np.linspace(-1, 1, nx)])
    tela(m, F, g, (lambda a, b, c, nn: col(b, a, c, nn)) if callable(col) else col, mat, jit); return F
def mordida(ang=45, dc=1.02, rb=.60, dientes=4, h=.085, n=52):
    """El contorno de un disco de radio 1 al que le dieron un mordisco, con la marca de cada diente. ang: por dónde."""
    a = math.radians(ang); c = np.array([math.cos(a), math.sin(a)])*dc; de = math.acos((1 + dc*dc - rb*rb)/(2*dc)); P = [(math.cos(t), math.sin(t)) for t in np.linspace(a + de, a + 2*math.pi - de, n)]
    p0, p1 = np.array(P[-1]) - c, np.array(P[0]) - c; f0, f1 = math.atan2(p0[1], p0[0]), math.atan2(p1[1], p1[0]); me = a + math.pi; f0 = me + ((f0 - me + math.pi) % (2*math.pi) - math.pi); f1 = me + ((f1 - me + math.pi) % (2*math.pi) - math.pi)
    for u in np.linspace(0, 1, dientes*6 + 1)[1:-1]: f = f0 + (f1 - f0)*u; r_ = rb + h*abs(math.sin(dientes*math.pi*u))**.7; P.append(tuple(c + np.array([math.cos(f), math.sin(f)])*r_))
    return P
CRATERES = ((-.34, .30, .20), (-.52, -.22, .15), (.02, -.42, .24), (.42, -.50, .11), (-.16, -.04, .10), (-.10, .66, .12), (-.66, .12, .08), (.34, -.14, .09))
def luna(m, c, n, R, ang=45, arriba=Y, g=.20, mat='Queso', dos=True, **k):
    """Un pedazo de la luna: blanda como el queso, con sus cráteres y el mordisco. n: hacia dónde mira."""
    c = np.asarray(c, float); n = uni(n); s, t = marco(n, arriba); s = -s if np.dot(np.cross(s, t), n) < 0 else s; B = [(x*R, y*R) for x, y in mordida(ang, **k)]; caras = (1, -1) if dos else (1,)
    for z in caras:
        f = superficie(lambda x, y, z=z: c + s*x + t*y + n*z*(R*g*(1 - .55*(x*x + y*y)/(R*R))), lambda x, y: c); co = lambda u, v, p, nn, d: mz(LU2, LU0, min(1, max(0, .42 + .36*nn[1] + .26*float(np.dot(nn, n))*z + .9*min(.25, d/R)))) if d > .035*R else LU0
        chapa(m, f, B, du=R*.16, dv=R*.16, grosor=R*g*.46, col=co, mat=mat, canto=LU2, interior=False, jit=.03)
        for x, y, r_ in CRATERES:
            if min(math.hypot(x - px/R, y - py/R) for px, py in B) < r_*1.1 or not __import__('chapas').adentro(np.array(B), x*R, y*R): continue
            relieve(m, f, [(x*R + math.cos(q)*r_*R, y*R + math.sin(q)*r_*R) for q in np.linspace(0, 2*math.pi, 13)[:-1]], [(0, 0), (.22, R*.050), (.40, R*.044), (.62, R*.008)], lambda i, j, cc, nn: LU0 if i == 0 else LU1 if i == 1 else LU3, mat, .001)
def lunita(m, f, u0, v0, r, esc=(1, 1), ang=45, col=None, mat='Queso', alto=.008, alza=.0, **k):
    """La luna mordida, bordada o pintada sobre una tela: su emblema."""
    B = [(u0 + x*r/esc[0], v0 + y*r/esc[1]) for x, y in mordida(ang, **k)]; g_ = superficie(lambda u, v: (lambda q: q[0] + q[1]*(alza + alto))(f(u, v)), lambda u, v: f(u, v)[0] - f(u, v)[1]); chapa(m, g_, B, du=r*.25/esc[0], dv=r*.25/esc[1], grosor=alto, col=col or (lambda u, v, p, n, d: LU0 if d < r*.07 else mz(LU2, LU1, sube(n, .55, .3, .1))), mat=mat, esc=esc, interior=False, jit=.03)
    if r > .07:
        for x, y, q in CRATERES[:6]:
            if min(math.hypot(x - px, y - py) for px, py in mordida(ang, **k)) < q*1.05: continue
            relieve(m, g_, [(u0 + (x + math.cos(a)*q)*r/esc[0], v0 + (y + math.sin(a)*q)*r/esc[1]) for a in np.linspace(0, 2*math.pi, 11)[:-1]], [(0, 0), (.30, .004)], LU3 if col is None else E2, mat, .001, esc=esc)
def huesito(m, c, e, k=1.0, mat='Cuero', col=None, n=None):
    """Un hueso: dos cabezas a cada lado. Casi todo lo que lleva tiene uno."""
    c = np.asarray(c, float); e = uni(e); s = uni(np.cross(e, Z if abs(e[2]) < .9 else X) if n is None else np.cross(e, n)); co = col or F_(hueso_); m.tubo([c - e*.100*k, c - e*.045*k, c + e*.045*k, c + e*.100*k], [.034*k, .025*k, .025*k, .034*k], co, mat, n=10, jit=.03); [bola(m, c + e*z*.118*k + s*x*.030*k, (.036*k, .034*k, .032*k), co, mat, n=10, jit=.03) for z in (1, -1) for x in (1, -1)]
def dientes_en(m, p, n, d, k=1.0, col=None):
    """Marcas de dientes: cuatro hoyitos en fila."""
    s = np.cross(n, d); [m.gema(p + d*(x*.022*k) + s*(.006*k*(1 - (x/1.5)**2)) + n*.001, n, .0085*k, .003, M4 if col is None else col, 'Pelo', n=6) for x in (-1.5, -.5, .5, 1.5)]
def vendas(m, a, b, radio, t0, t1, paso, c0, c1, lado, mat='Tela', n=15):
    a, b = np.asarray(a, float), np.asarray(b, float); e = uni(b - a); S, N = marco(e, lado)
    for i, t in enumerate(np.arange(t0, t1, paso)): r_ = radio(min(1, t)) + .016; q = lambda tt, rr: np.array([p + e*.017*(1 if i % 2 else -1)*np.dot(uni(p - mz(a, b, tt)), S) for p in ovalo(mz(a, b, tt), S, N, rr, rr, n=n, p=2.1, fase=.5)]); m.loft([q(t - paso*.62, r_ - .013), q(t - paso*.44, r_ + .001), q(t + paso*.44, r_ - .001), q(t + paso*.62, r_ - .014)], c0 if i % 2 else c1, mat, jit=.05)
def anillo_en(m, c, e, r, g, col, mat='Cuero', n=24, lado=Z, apl=1.0): S, N = marco(uni(e), lado); m.tubo([c + (S*math.cos(a) + N*math.sin(a))*r for a in np.linspace(0, 2*math.pi, n + 1)], [g]*(n + 1), col, mat, n=7, aplana=apl, tapas=(False, False))

# ------------------------------------------------------------------------------ ropa común
def pantalon(m, col, hasta=.55, flojo=.030, baja=1.0):
    m.en('Cadera'); m.loft([ovalo((0, y - (.030 if i == 0 else .012 if i == 1 else 0), z), X, Z, a + .024, b + .024, c + .024, n=26, p=2.2, fase=.5) for i, (y, z, a, b, c) in enumerate(tramos(CADERA, 9))], col, 'Tela', jit=.04)
    for sg in (1, -1):
        l = 'D' if sg > 0 else 'I'; H_, R, K = (q*V(sg, 1, 1) for q in (INGLE, RODILLA, TOBILLO)); d, e = uni(R - H_), uni(K - R); m.en('Muslo' + l); m.hueso(H_ - d*.03, R + d*.03, [(t, RM(t) + a, RM(t) + a + .002, RM(t) + a) for t, a in ((0, .016), (.12, .020), (.30, flojo), (.50, flojo + .010), (.72, flojo + .020), (.90, flojo + .018), (1, flojo))], col, 'Tela', n=18, jit=.04)
        m.en('Canilla' + l); m.hueso(R - e*.04, mz(R, K, hasta), [(t, RC(t*hasta) + a, RC(t*hasta) + a, RC(t*hasta) + a) for t, a in ((0, flojo + .014), (.30, flojo + .016), (.72, flojo + .006), (1, .016))], col, 'Tela', n=18, jit=.04)
def cinturon(m, y=1.150, k=.066, al=.040, hebilla=True, col=None):
    m.pieza('Cinto', (0, y, -.005), 'Cadera'); an = lambda yy, kk: np.array([PC(g, yy, kk) for g in np.linspace(0, 360, 45)[:-1]]); m.loft([an(y - al, k - .016), an(y - al*.82, k), an(y + al*.82, k + .002), an(y + al, k - .014)], col or F_(cuero), 'Cuero', (False, False), jit=.04)
    for s in (-1, 1): m.tubo([PC(g, y + s*al*.72, k + .003) for g in np.linspace(0, 360, 45)], [.0055]*45, L1, 'Cuero', n=5, tapas=(False, False))
    if hebilla: c = PC(0, y, k + .008); disco(m, c, Z, .078, .016, O2, n=20, col_canto=O3); aro(m, c + Z*.014, Z, .070, .0095, O1, n=22, n2=6); f = superficie(lambda a, b: c + X*a + Y*b + Z*.010, lambda a, b: c - Z); lunita(m, f, 0, 0, .054, ang=40, alto=.010)
def suela_bota(m, sg, col, punta=True, puno=None, suela=None, z1=.300):
    """Una bota gruesa, de caña corta."""
    l = 'D' if sg > 0 else 'I'; K = TOBILLO*V(sg, 1, 1); R = RODILLA*V(sg, 1, 1); x = K[0]; cx = lambda z: x + sg*(.004 + .02*max(0, z)); su = L3 if suela is None else suela; co = lambda u, k, c, n: su if c[1] < .036 else col(n)
    m.en('Canilla' + l); m.hueso(mz(R, K, .36), K + V(0, .02, 0), [(t, r_, r_, r_) for t, r_ in ((0, .168), (.25, .166), (.6, .154), (1, .148))], F_(col), 'Cuero', n=18, jit=.04)
    if puno is not None: m.hueso(mz(R, K, .28), mz(R, K, .50), [(t, r_, r_, r_) for t, r_ in ((0, .166), (.06, .186), (.80, .182), (1, .170))], puno, 'Cuero', n=18, jit=.05)
    m.en('Pie' + l); bo = lambda z, y, a, b, q_: ovalo(V(cx(z), y, z), X, Y, a, b, q_, n=20, p=2.6, fase=.5); m.loft([ovalo(V(x, y, z), X, Z, a, b, n=18, p=2.2, fase=.5) for y, z, a, b in ((.270, -.044, .132, .138), (.190, -.036, .132, .144), (.110, -.018, .138, .156))], F_(col), 'Cuero', jit=.04)
    F = [(-.178, .078, .076, .056, .070), (-.146, .090, .118, .082, .086), (-.040, .100, .142, .104, .096), (.060, .094, .156, .096, .090), (.150, .086, .164, .086, .082), (z1 - .065, .082, .150, .078, .078), (z1 - .022, .076, .110, .056, .064), (z1, .070, .052, .026, .036)]
    m.loft([bo(*q) for q in (F if punta else F[:4])], co, 'Cuero', (True, punta), jit=.04); m.loft([bo(z, .026, a*1.05, .022, .026) for z, y, a, b, c in (F if punta else F[:4])], lambda u, k, c, n: su, 'Cuero', jit=.04); return bo, F
def dedos_afuera(m, sg):
    """La bota mordida: la punta ya no está y se le ven los dedos."""
    l = 'D' if sg > 0 else 'I'; L.pata(m, sg, l, TOBILLO*V(sg, 1, 1)); L.pelaje_pata(m, sg)

# ============================================================================== BRUJO
def sombrero(m):
    """El sombrero de brujo, con la punta quebrada. Al ala le falta un mordisco: lo probó el día que se lo regalaron."""
    m.pieza('Casco', h_(0, .22, -.03), 'Cabeza'); inc = rx(math.radians(-19)) @ rz(math.radians(6)); O_ = h_(0, .196, -.030); q = lambda x, y, z: O_ + inc @ V(x, y, z); N = 72; B0_, BW = math.radians(40), math.radians(27)
    def borde(a): u = ((a - B0_ + math.pi) % (2*math.pi) - math.pi)/BW; return 0 if abs(u) >= 1 else .145*math.sqrt(1 - u*u) + .040*abs(math.sin(2*math.pi*u))**.7
    def aro_(y, r_, on=0.0, mu=0.0): return np.array([q(math.sin(a)*(r_ - mu*borde(a))*1.04, y + on*(math.cos(2*a) + .30*math.sin(3*a + .6)), math.cos(a)*(r_ - mu*borde(a))) for a in (2*math.pi*(i + .5)/N for i in range(N))])
    co = lambda u, k, c, n: tela_(n, .40 if n[1] > 0 else .30)
    m.loft([aro_(-.014, .318), aro_(-.020, .42, -.020, .1), aro_(-.012, .535, -.050, 1), aro_(.004, .548, -.052, 1), aro_(.016, .532, -.050, 1), aro_(.018, .42, -.020, .1), aro_(.030, .318)], co, 'Tela', (False, False), jit=.04); m.loft([aro_(.008, .320), aro_(.010, .2), aro_(.012, .02)], E4, 'Tela', (False, True))
    m.loft([aro_(.012, .326), aro_(-.045, .322), aro_(-.095, .306), aro_(-.098, .290)], lambda u, k, c, n: mz(E4, E3, sube(n, .4)), 'Tela', (False, False), jit=.04)                                # el forro, que lo calza a la cabeza
    P = aro_(.004, .546, -.052, 1); m.tubo(list(P) + [P[0]], [.0125]*(N + 1), lambda u, k, c, n: mz(T3, T1, sube(n, .55, .4, .2)), 'Tela', n=5, tapas=(False, False))
    cl = [(0, (0, .00, 0)), (.18, (0, .135, -.010)), (.36, (.014, .270, -.040)), (.52, (.050, .385, -.095)), (.66, (.120, .455, -.175)), (.80, (.220, .455, -.250)), (.92, (.310, .385, -.290)), (1, (.350, .310, -.300))]; ce = lambda u: q(*curva([(t, np.array(p)) for t, p in cl], u)); K = 26; S = []
    for i in range(K + 1):
        u = i/K; d = uni(ce(min(1, u + .03)) - ce(max(0, u - .03))); s, n = marco(d, inc @ Z); r_ = float(np.interp(u, (0, .05, .18, .36, .52, .66, .80, .92, 1), (.340, .334, .292, .222, .168, .122, .082, .050, .018)))*(1 + .045*math.sin(u*37) + .02*math.sin(u*61)); S.append(np.array([ce(u) + (s*math.cos(a) + n*math.sin(a))*r_*(1 + .018*math.sin(a*5 + u*9)) for a in (2*math.pi*(k + .5)/24 for k in range(24))]))
    parte(m, 'cono', [ce(u) for u in np.linspace(.40, 1, 25)]); m.loft(S, lambda u, k, c, n: tela_(n, .46), 'Tela', (False, True), jit=.045); parte(m, 'casco')
    anb = lambda y, r_: np.array([q(math.sin(a)*r_, y, math.cos(a)*r_ - .006) for a in (2*math.pi*(i + .5)/40 for i in range(40))]); m.loft([anb(.030, .336), anb(.034, .350), anb(.098, .334), anb(.102, .318)], lambda u, k, c, n: mz(T3, T1, sube(n, .50, .4, .25)), 'Tela', (False, False), jit=.04)
    f = superficie(lambda a, y: q(math.sin(math.radians(a))*(.352 - .25*(y - .034)), y, math.cos(math.radians(a))*(.352 - .25*(y - .034)) - .006), lambda a, y: q(0, y, 0)); es = (math.radians(1)*.345, 1.0)
    for a, an, rb in ((-58, 0, .96), (-29, 0, .80), (29, 180, .80), (58, 180, .96)): lunita(m, f, a, .066, .026, es, ang=an, alto=.007, rb=rb, dientes=1, h=.0)
    agacha_orejas(m, O_, inc, caras=getattr(m, 'orejas', None), techo=lambda r_, a: -.060 - .050*min(1, r_/.53)**2*(math.cos(2*a) + .30*math.sin(3*a + .6)))
    c = q(.0, .066, .352); n_ = inc @ V(0, .10, 1); luna(m, c + n_*.010, n_, .062, ang=38, arriba=inc @ Y, dos=False)                                        # al medio, la suya
    e = ce(1.0); parte(m, 'colgante', e); m.tubo([e, e - Y*.050], [.006]*2, T2, 'Tela', n=5); huesito(m, e - Y*.090 + X*.004, V(.55, .75, .1), .62); parte(m, 'casco')
def agacha_orejas(m, O_, inc, techo, caras=None):
    """Bajo un sombrero las orejas no lo atraviesan: lo que pasaba del ala queda doblado debajo."""
    for l in 'DI':
        for f in (caras(l) if caras else m.piezas['Oreja' + l]['caras']):
            P = np.array([inc.T @ (np.asarray(p) - O_) for p in f[0]]); lim = np.array([techo(math.hypot(p[0], p[2]), math.atan2(p[0], p[2])) for p in P])
            if (P[:, 1] <= lim).all(): continue
            P[:, 1] = np.minimum(P[:, 1], lim - .012*np.clip((P[:, 1] - lim)/.1, 0, 1)); T = np.array([O_ + inc @ p for p in P]).astype(f[0].dtype); n = np.cross(T[1] - T[0], T[2] - T[0]); a = np.linalg.norm(n); f[0] = T
            if a > 1e-10: n = n/a; f[1] = np.asarray(n if np.dot(n, f[1]) >= 0 else -n, f[1].dtype)
def esclavina(m, E, d):
    """La capucha caída alrededor del cuello, con un trocito de luna de broche."""
    m.pieza('Esclavina', (0, 0, 0)); gs = np.linspace(0, 360, 61); cb = lambda g: max(0, math.cos(math.radians(g)))
    for j, (y0, k0, al, gr, cae, fa) in enumerate(((1.850, .030, .105, .062, .020, 20), (1.790, .060, .100, .066, .035, 150))):
        F = []
        for i in range(12):
            v = i/11; w = math.sin(math.pi*min(1, .08 + v*.92))**.6; F.append(np.array([cuello(E, g, y0 - al*v - cae*cb(g)**1.5*(.4 + .6*v) + .010*math.sin(math.radians(g*3 + fa)), k0 + gr*w*(1 + .22*math.sin(v*10 + math.radians(g*2 + fa)) + .25*cb(g)) + .030*v) for g in gs[:-1]]))
        m.loft(F, lambda u, k, c, n, j=j: tela_(n, .56 if j == 0 else .47), 'Tela', (False, False), jit=.05)
    c = cuello(E, 0, 1.645, .188); n = E.giro('Pecho', uni(V(0, .10, 1))); disco(m, c - n*.006, n, .090, .016, O2, n=20, col_canto=O3); aro(m, c + n*.010, n, .082, .0110, O1, n=22, n2=6); luna(m, c + n*.012, n, .066, ang=42, dos=False, g=.30)
AB_BRUJO = lambda y: float(np.interp(y, (1.10, 1.25, 1.42, 1.60, 1.74), (15, 18, 26, 38, 50)))
def abierta(m, E, AB, y0, y1, k, col, pz, nx=49, ny=14, g_=.018, amp=.006):
    """Una prenda sin mangas abierta adelante: AB(y) dice cuántos grados a cada lado quedan a la vista. Devuelve la superficie del cuerpo."""
    f = torso_en(E); G_ = lambda u, y: AB(y) + (360 - 2*AB(y))*u; s = superficie(lambda u, y: f(G_(u, y), y, k + amp*math.cos(u*62 + y*7)*min(1, (y1 - y)/.12)), lambda u, y: f(G_(u, y), y, -.2)); m.pieza(pz, (0, 0, 0)); pano(m, s, np.linspace(0, 1, nx), np.linspace(y1, y0, ny), g_, col, 'Tela'); return f
def faldones(m, E, y0, y1, k, vuelo, AB, col, pz, viento, pliegues=10, amp=.020, nx=61, ny=14, g_=.016):
    """Los faldones de atrás y de los lados: adelante quedan abiertos para dar el paso. Devuelve en(g, u) -> punto y su superficie."""
    S = GR.falda(m, E, y0, y1, k, vuelo, lambda u, g, n: E2, pz, n=72, filas=15, pliegues=pliegues, amp=amp, viento=viento, puntas=.0); m.piezas[pz]['caras'].clear(); K = len(S) - 1; n_ = len(S[0])
    ce = S[0].mean(0)
    def en(g, u):
        v = (g % 360)/360*n_ - .5; a = int(math.floor(v)); i = min(K - 1, max(0, int(u*K))); w = u*K - i; h = lambda q: mz(S[q][a % n_], S[q][(a + 1) % n_], v - a); p = mz(h(i), h(i + 1), w); f_ = (.035 + .010*math.cos(g*.16)) - p[1]; return p if f_ <= 0 else p + uni((p - ce)*V(1, 0, 1))*f_*.85 + Y*f_      # sentado, la tela se tiende en el suelo
    s = superficie(lambda x, u: en(AB(u) + (360 - 2*AB(u))*x, u), lambda x, u: np.mean(S[min(K, int(u*K))], 0)); pano(m, s, np.concatenate([[0, .006], np.linspace(.02, .98, nx - 4), [.994, 1]]), np.linspace(0, .998, ny), g_, col, 'Tela'); return en, superficie(en, lambda g, u: np.mean(S[min(K, int(u*K))], 0))
ribete_ = lambda u, k, c, n: mz(T3, T1, sube(n, .55, .4, .2))
def toga(m, E, d):
    """La toga, sin mangas y abierta: se le ven el pecho y los brazos, y puede correr detrás de la comida. En el ruedo, las noches en que la luna fue perdiendo pedazos."""
    vi = np.asarray(d.get('viento', V(0, 0, 0)), float); AB = AB_BRUJO; f = abierta(m, E, AB, 1.110, 1.740, .034, lambda u, v, c, n: tela_(n, .46), 'Toga'); s1 = superficie(lambda g, y: f(g, y, .060), lambda g, y: f(g, y, -.2)); m.pieza('Solapas', (0, 0, 0)); ys = np.linspace(1.735, 1.130, 9)
    for z in (1, -1):
        banda(m, s1, [(z*(AB(y) + 9.5 - 5*(1.735 - y)), y) for y in ys], lambda q=0: .05 if False else .050, .012, None) if False else None
        an = [(z*(AB(y) + float(np.interp(y, (1.13, 1.30, 1.74), (3, 8, 12)))), y) for y in ys]; banda(m, s1, an, .046, .014, lambda u, k, c, n: tela_(n, .62), 'Tela', n=5); m.tubo([f(z*AB(y), y, .060) for y in np.linspace(1.735, 1.120, 20)], [.0165]*20, ribete_, 'Tela', n=6)
    for sg in (1, -1): H_ = E.pos['Brazo' + 'ID'[sg > 0]]; c = H_ - X*sg*.165 + Y*.006; m.tubo([c + V(sg*.030*math.sin(a), math.sin(a)*.196, math.cos(a)*.202) for a in np.linspace(0, 2*math.pi, 33)], [.0190]*33, ribete_, 'Tela', n=6, tapas=(False, False))
    A2_ = lambda u: 17 + 30*max(0, u)**.8; en, fs = faldones(m, E, 1.145, .500, .038, .130, A2_, lambda x, u, c, n: mz(T3, T1, sube(n, .55, .4, .2)) if u > .93 or x < .012 or x > .988 else tela_(n, .47) if u < .55 else tela_(n, .30), 'Faldon', vi)
    m.pieza('RuedoLuna', (0, 0, 0)); es = (math.radians(1)*.47, .655)
    for i in range(13):
        g = 54 + 252/12*i; k = abs(i - 6); rb = float(np.interp(k, (0, 1, 2, 3, 4, 5, 6), (.02, .40, .62, .82, .98, 1.10, 1.17))); rr = .054
        if rb < .1: B = [(g + math.cos(a)*rr/es[0], .735 + math.sin(a)*rr/es[1]) for a in np.linspace(0, 2*math.pi, 25)[:-1]]; chapa(m, superficie(lambda u, v: (lambda q: q[0] + q[1]*.026)(fs(u, v)), lambda u, v: fs(u, v)[0] - fs(u, v)[1]), B, du=5, dv=.03, grosor=.008, col=lambda u, v, p, n, dd: LU0 if dd < .005 else LU1, mat='Queso', esc=es, interior=False)
        else: lunita(m, fs, g, .735, rr, es, ang=0 if i < 6 else 180, alto=.008, alza=.018, rb=rb, dientes=3, h=.05)
    for g, L_, w in ((27, .40, .050), (36, .30, .046)):                                                                 # las puntas de la faja
        P = [f(g, 1.150, .100)] + [en(g, u*L_/.66) + uni(polar(g))*(.050 + .01*math.sin(u*5)) for u in np.linspace(.12, 1, 7)]; cinta(m, P, uni(polar(g)), w, .010, lambda u, v, c, n: mz(T3, T1, sube(n, .5)) if v > .86 else mz(R3, R1, sube(n, .46, .4, .2)), 'Tela', nx=4)
    return fs
def capa(m, E, d):
    """La capa corta: le cuelga de los hombros sin taparlos, termina justo sobre la cola y lleva su luna, enorme. Es lo que se ve al jugar."""
    vi = np.asarray(d.get('viento', V(0, 0, 0)), float)
    f = GR.lona(m, E, lambda v, u, c, n: mz(T3, T1, sube(n, .5, .4, -.2)) if (u < .05 or u > .95 or v > .93) else tela_(n, .42), 'Capa', y0=1.800, y1=1.175, w0=46, w1=56, sale=(.070, .215), viento=vi*.6, nx=25, ny=17, puntas=.0); m.pieza('LunaCapa', (0, 0, 0)); es = (.40, .625); lunita(m, lambda u, v: f(u, v, .012), 0, .525, .225, es, ang=-42, alto=.012, rb=.58, dientes=4)
    az = random.Random(8)
    for _ in range(34):
        x, t = az.uniform(-.88, .88), az.uniform(.06, .90)
        if math.hypot(x*.40, (t - .525)*.625) < .27: continue
        p, n = f(x, t, .013); m.gema(p, n, az.choice((.007, .010, .014)), .004, V(1, 1, 1), 'Brillo' if az.random() < .5 else 'Luna', n=4)
def libro(m, a, d, s, k=1.0):
    """El libro de maldiciones. Le faltan tres: se las comió."""
    c = a - Y*.165*k + d*.060*k; m.tubo([a, a - Y*.040 + d*.050], [.014]*2, L2, 'Cuero', n=6); ta = [(-.105, -.130), (.105, -.130), (.105, .030), (.075, .040), (.066, .070), (.036, .072), (.030, .104), (.004, .108), (-.004, .130), (-.105, .130)]
    for z, g_, co, mt, esc in ((.040, .012, lambda u, v, p, n, dd: O1 if dd < .008*k else mz(R3, R1, sube(n, .50, .4, .2)), 'Cuero', 1.0), (.026, .060, lambda u, v, p, n, dd: K1, 'Pelo', .90), (-.036, .012, lambda u, v, p, n, dd: R2, 'Cuero', 1.0)): f = superficie(lambda x, y, z=z: c + s*x + Y*y + d*z*k, lambda x, y: c - d); chapa(m, f, [(x*k*esc, y*k*esc) for x, y in ta], du=.12*k, dv=.14*k, grosor=g_*k, col=co, mat=mt, jit=.04)
    m.tubo([c - s*.108*k + Y*y*k for y in (-.128, .128)], [.040*k]*2, lambda u, kk, cc, n: mz(R3, R1, sube(n)), 'Cuero', n=8); f = superficie(lambda x, y: c + s*x + Y*y + d*.041*k, lambda x, y: c); lunita(m, f, -.018*k, -.030*k, .050*k, ang=45, alto=.008)
def ollita(m, a, d, s, k=1.0):
    """Una ollita con sopa de sombra, que siempre está caliente. Para el camino."""
    c = a - Y*.175*k + d*.104*k; rr = ((-.095, .040), (-.085, .078), (-.045, .104), (.005, .106), (.045, .090), (.062, .082), (.070, .096), (.082, .098), (.086, .084)); m.loft([ovalo(c + Y*y*k, s, d, r_*k, r_*k, n=18, p=2.0, fase=.5) for y, r_ in rr], F_(fierro, .30), 'Metal', jit=.04); m.loft([ovalo(c + Y*y*k, s, d, r_*k, r_*k, n=18, p=2.0, fase=.5) for y, r_ in ((.070, .084), (.074, .05), (.078, .004))], V(1, 1, 1), 'Luna', (False, True), jit=0)
    for x, y, z, q in ((.03, .088, .02, .020), (-.036, .086, -.01, .015), (.0, .092, -.036, .012), (.052, .105, .0, .010), (-.01, .128, .012, .009)): bola(m, c + (s*x + Y*y + d*z)*k, q*k, V(1, 1, 1), 'Luna', n=8, jit=0)
    for z in (1, -1): m.tubo([c + (s*z*.100 + Y*.050)*k, c + (s*z*.088 + Y*.130)*k, a + s*z*.010], [.0075*k]*3, A3, 'Metal', n=6)
    for g in (-.9, .3, 1.5): t_ = s*math.sin(g) + d*math.cos(g); m.caja(c + (t_*.066 - Y*.100)*k, np.cross(Y, t_), Y, t_, (.014*k, .022*k, .014*k), A3, 'Metal', b=.3)
def brazal_brujo(m, sg):
    l = 'D' if sg > 0 else 'I'; C, W = (q*V(sg, 1, 1) for q in (CODO, MUNECA)); m.en('Antebrazo' + l); vendas(m, C, W, RA, .30, .98, .088, lambda u, k, c, n: tela_(n, .60), lambda u, k, c, n: tela_(n, .45), V(sg, .35, -.35)); e = uni(W - C)
    for t in (.27, .97): anillo_en(m, mz(C, W, t), e, RA(t) + .010, .0200, lambda u, k, c, n: mz(T3, T1, sube(n, .55)), 'Tela')
    B = mz(HOMBRO, CODO, .70)*V(sg, 1, 1); e = uni((CODO - HOMBRO)*V(sg, 1, 1)); m.en('Brazo' + l); anillo_en(m, B, e, RB(.70) + .014, .0200, oro, 'Metal', apl=1.5)
def botas_brujo(m):
    co = lambda n: mz(P2, P0, sube(n, .34, .5, .2)); pu = lambda u, k, c, n: tela_(n, .56)
    for sg in (1, -1):
        suela_bota(m, sg, co, punta=sg < 0, puno=pu, suela=T3); l = 'D' if sg > 0 else 'I'; K, R = TOBILLO*V(sg, 1, 1), RODILLA*V(sg, 1, 1); m.en('Canilla' + l); [anillo_en(m, mz(R, K, t), uni(K - R), .186 if t < .4 else .172, .0105, lambda u, k, c, n: mz(T3, T1, sube(n, .55)), 'Tela') for t in (.285, .50)]
        m.en('Pie' + l); x = K[0]; P = [V(x + math.sin(a)*.150, .098 + math.cos(a)*.108, .020) for a in np.linspace(-1.9, 1.9, 15)]; m.tubo(P, [.022]*15, F_(cuero, .5), 'Cuero', n=6, aplana=1.6); m.caja(P[7] + V(0, .010, .0), X, Z, Y, (.036, .030, .010), O1, 'Metal', b=.3)
        if sg > 0:                                                                                                      # la izquierda le duró un día: el borde quedó con la marca de los dientes
            dedos_afuera(m, sg); m.en('Pie' + l); S0 = []; S1 = []; S2 = []
            for i in range(40): a = 2*math.pi*(i + .5)/40; z = .062 + .030*abs(math.sin(a*4.5))**.7 + .020*math.sin(a*2 + 1); q = lambda r_, zz: V(x + sg*.006 + math.cos(a)*.158*r_, .094 + math.sin(a)*(.100 if math.sin(a) > 0 else .090)*r_, zz); S0.append(q(1.0, .020)); S1.append(q(1.035, z)); S2.append(q(.90, z - .010))
            m.loft([np.array(S0), np.array(S1), np.array(S2)], lambda u, k, c, n: co(n) if u < .5 else L0, 'Cuero', (False, False), jit=.05)
def baculo_luna(m, Q, a, d, k=1.0, abajo=1.08):
    """El báculo: una rama de dos puntas que agarra el pedazo de luna que le quedó. La madera tiene las marcas de sus dientes."""
    a = uni(a); d = uni(np.asarray(d, float) - a*np.dot(d, a)); s = np.cross(a, d); Q = np.asarray(Q, float); q = lambda x, y, z=0.0: Q + (s*x + a*y + d*z)*k; m.pieza('Baculo', (0, 0, 0)); yT = .740; ma = lambda u, kk, c, n: madera(n, .42 + .10*(kk % 2))
    ce = lambda y: (min(1, abs(y)/.25)*(.022*math.sin(y*5.3 + .6) + .010*math.sin(y*12)), y, min(1, abs(y)/.25)*.016*math.cos(y*4.1)); ys = np.linspace(-abajo/k, yT, 22); m.tubo([q(*ce(y)) for y in ys], [k*(.036 + .005*math.sin(y*9) + .014*max(0, (y - .45)/.3) + (.006 if i == 0 else 0)) for i, y in enumerate(ys)], ma, 'Cuero', n=9, arriba=d, jit=.06)
    x0, _, z0 = ce(yT); T = lambda x, y, z=0.0: q(x0 + x, yT + y, z0 + z); R = .262; cy = .345
    for z, top in ((1, .56), (-1, .50)): cl = [(0, V(0, -.06, 0)), (.16, V(z*.060, .030, 0)), (.40, V(z*.235, .105, .004)), (.64, V(z*.318, .270, .010)), (.84, V(z*.290, .440, .014)), (1, V(z*.215, top, .012))]; P = [T(*curva(cl, u)) for u in np.linspace(0, 1, 18)]; m.tubo(P, [k*float(np.interp(u, (0, .2, .6, .9, 1), (.046, .042, .030, .018, .004))) for u in np.linspace(0, 1, 18)], ma, 'Cuero', n=8, arriba=d, jit=.06)
    m.tubo([T(-.20, .100, -.01), T(-.275, .060, -.03), T(-.330, .085, -.05), T(-.350, .150, -.05)], [.020*k, .016*k, .011*k, .003*k], ma, 'Cuero', n=6, jit=.06); c = T(0, cy, 0); luna(m, c, d, R*k, ang=48, arriba=a, g=.20, rb=.62)
    for z in (1, -1): P = [c + (s*z*(.262 + .030*math.cos(t)) + a*(-.060 + .0*t) + d*.050*math.sin(t))*k for t in np.linspace(0, 2*math.pi, 13)]; [m.tubo([p + a*h*k for p in P], [.0095*k]*13, T1 if i % 2 else T2, 'Tela', n=5, tapas=(False, False)) for i, h in enumerate((-.020, 0, .020))]      # los amarres
    for i, y in enumerate(np.arange(-.105, .12, .030)): x_, _, z_ = ce(y); m.loft([ovalo(q(x_, y + dy, z_), s, d, r_*k, r_*k, n=10, fase=.5) for dy, r_ in ((-.017, .036), (-.010, .043), (.010, .043), (.017, .036))], E2 if i % 2 else E3, 'Tela', jit=.05)
    for y, t in ((.30, .5), (.36, -.4), (-.42, .8), (.52, 1.0)): x_, _, z_ = ce(y); e = d*math.cos(t) + s*math.sin(t); dientes_en(m, q(x_, y, z_) + e*.040*k, e, a, 1.3*k, M0)
    p = T(-.318, .262, .020); parte(m, 'dijeI', p); P = [p, p - Y*.090, p - Y*.160]; m.tubo(P, [.0060]*3, T2, 'Tela', n=5); cuentas(m, [P[0] - Y*.035, P[1]], .0160, (T1, O1)); huesito(m, P[2] - Y*.052, uni(V(.15, 1, .1)), .66); p = T(.318, .262, .020); parte(m, 'dijeD', p); P = [p, p - Y*.060, p - Y*.110]; m.tubo(P, [.0060]*3, T2, 'Tela', n=5); cuentas(m, P, .0165, (R1, O1, T1)); parte(m, 'arma'); return c
def orbe(c, r=.120, k=1.0):
    """La sombra que lanza: una bola de noche con chispas verdes."""
    def f(m, E, c=c):
        c = np.asarray(c(E) if callable(c) else c, float); m.pieza('Orbe', (0, 0, 0)); az = random.Random(5); bola(m, c, r, lambda u, kk, cc, n: mz(V(.35, .25, .6), V(1.6, 1.2, 2.4), sube(n, .4, .5, .2)), 'Sombra', n=16, filas=(-.97, -.85, -.6, -.3, 0, .3, .6, .85, .97), jit=.10)
        for q in range(4):
            ej = uni(V(az.gauss(0, 1), az.gauss(0, 1), az.gauss(0, 1))); s, t = marco(ej, Y if abs(ej[1]) < .9 else X); m.tubo([c + (s*math.cos(a) + t*math.sin(a))*r*(1.10 + .26*i/22) + ej*r*.10*math.sin(a*2) for i, a in enumerate(np.linspace(0, 4.9, 23))], [r*.085*math.sin(math.pi*(i + .6)/23.4)**.7 + .001 for i in range(23)], V(1, 1, 1), 'Morado' if q % 2 else 'Luna', n=5, aplana=1.5, jit=0)
        for i in range(22): v = uni(V(az.gauss(0, 1), az.gauss(0, 1), az.gauss(0, 1))); m.gema(c + v*r*az.uniform(1.25, 2.0), v, .0085*k, .016*k, V(1, 1, 1), 'Luna' if i % 3 else 'Brillo', n=4)
    return f

# ============================================================================== CHAMÁN
def zigzag(x, y, n=4, m_=3):
    """El tejido: bandas con zigzag. x e y de 0 a 1."""
    t = abs(((x*n) % 1) - .5)*2; v = (y*m_) % 1; w = v + (t - .5)*.34; return 0 if v < .08 else 1 if abs(w - .52) < .115 else 2 if abs(w - .52) < .20 else 3 if v > .95 else 4
TEJIDO = lambda q, n: (mz(R3, R1, sube(n, .5)), mz(K2, K0, sube(n, .6)), mz(T3, T1, sube(n, .5)), mz(R3, R1, sube(n, .5)), tela_(n, .52))[q]
def taparrabo(m, E, d):
    """Dos paños tejidos, adelante y atrás, sobre un pantalón corto. Lo demás es perro."""
    vi = np.asarray(d.get('viento', V(0, 0, 0)), float); S = GR.falda(m, E, 1.155, .560, .060, .060, lambda u, g, n: E2, 'Panos', n=72, filas=15, pliegues=6, amp=.010, viento=vi, puntas=.0); m.piezas['Panos']['caras'].clear(); K = len(S) - 1; n_ = len(S[0])
    def en(g, u): v = (g % 360)/360*n_ - .5; a = int(math.floor(v)); i = min(K - 1, max(0, int(u*K))); w = u*K - i; h = lambda q: mz(S[q][a % n_], S[q][(a + 1) % n_], v - a); return mz(h(i), h(i + 1), w)
    for g0, w, L_, n in ((0, 27, .998, 4), (180, 42, .80, 6)):
        s = superficie(lambda x, u: en(g0 + (x - .5)*2*w, u*L_), lambda x, u: np.mean(S[min(K, int(u*K))], 0)); pano(m, s, np.linspace(0, 1, 8*n + 1), np.linspace(0, 1, 31), .018, lambda u, v, c, nn: mz(T3, T1, sube(nn, .5)) if u < .045 or u > .955 else TEJIDO(zigzag(v, u, 4 if n == 4 else 3, 3 if n == 4 else 5), nn), 'Tela', jit=.05)
        for i in range(4*n + 1): x = (i + .3)/(4*n + .6); p, nn = s(x, 1); p = p + nn*.009; m.tubo([p + Y*.008, p - Y*.060 + vi*.10 + X*.006*math.sin(i*2.3)], [.0115, .0080], (K0, R1, T1)[i % 3], 'Tela', n=5); m.tubo([p - Y*.056 + vi*.10, p - Y*.100 + vi*.16], [.0130, .0060], (K1, R2, T2)[i % 3], 'Tela', n=5)
    return en
def calzon(m, col, hasta=.60):
    m.en('Cadera'); m.loft([ovalo((0, y - (.030 if i == 0 else .012 if i == 1 else 0), z), X, Z, a + .024, b + .024, c + .024, n=26, p=2.2, fase=.5) for i, (y, z, a, b, c) in enumerate(tramos(CADERA, 9))], col, 'Tela', jit=.04)
    for sg in (1, -1):
        l = 'D' if sg > 0 else 'I'; H_, R = (q*V(sg, 1, 1) for q in (INGLE, RODILLA)); d = uni(R - H_); m.en('Muslo' + l); m.hueso(H_ - d*.03, mz(H_, R, hasta), [(t, RM(t*hasta) + a, RM(t*hasta) + a + .002, RM(t*hasta) + a) for t, a in ((0, .016), (.2, .022), (.5, .030), (.85, .032), (1, .030))], col, 'Tela', n=18, jit=.04); anillo_en(m, mz(H_, R, hasta), d, RM(hasta) + .026, .016, lambda u, k, c, n: mz(T3, T1, sube(n, .5)), 'Tela')
def amonita(m, c, n, r):
    """Un caracol de piedra, de los de hace millones de años. Lo encontró buscando otra cosa."""
    n = uni(n); s, t = marco(n, Y); P, q = [], []; 
    for i in range(34): u = i/33; a = u*5.2*math.pi; rr = r*(1 - .86*u); P.append(c + (s*math.cos(a) + t*math.sin(a))*rr*.80 + n*(.10*r + .22*r*u)); q.append(r*.24*(1 - .80*u)*(1 + .12*(i % 2)))
    m.tubo(P, q, lambda u, k, c_, nn: mz(c_('#8b7a64')[0] if False else rgb('#7d6c58'), K0, sube(nn, .5, .4, .2)), 'Cuero', n=7, jit=.05); disco(m, c, n, r*.72, r*.12, rgb('#7d6c58'), 'Cuero', n=14)
def collar_chaman(m, E):
    """El collar de las cosas desenterradas: un hueso, un caracol de piedra, una llave, una moneda y un diente que era suyo."""
    f = torso_en(E); m.pieza('Collar', (0, 0, 0)); ca = lambda t: f(t*58, 1.745 - .285*math.cos(t*math.pi/2)**1.0, .072 + .020*math.cos(t*math.pi/2)); P = [ca(t) for t in np.linspace(-1, 1, 25)]; cuerda(m, P, .0115, L1, L3); N = lambda t: uni(f(t*58, 1.5, .1) - f(t*58, 1.5, 0)); cuentas(m, P[2:8], .020, (T1, R1, E1)); cuentas(m, P[17:23], .020, (T1, R1, E1))
    p = ca(-.34) + N(-.34)*.012 - Y*.012; huesito(m, p - Y*.085, uni(V(-.12, 1, 0)), .80, n=N(-.34)); m.tubo([p + Y*.010, p - Y*.040], [.008]*2, L1, 'Cuero', n=5)
    p = ca(0) + N(0)*.020 - Y*.075; amonita(m, p, N(0), .088); p = ca(.33) + N(.33)*.018 - Y*.030; n = N(.33); disco(m, p - Y*.020, n, .046, .012, O2, n=14, col_canto=O3); aro(m, p - Y*.020 + n*.010, n, .038, .005, O1, n=14, n2=5)
    p = ca(.62) + N(.62)*.016 - Y*.020; n = N(.62); aro(m, p - Y*.020, n, .026, .0085, O1, n=12, n2=6); m.tubo([p - Y*.044, p - Y*.135], [.0085]*2, O1, 'Metal', n=6); s = np.cross(n, Y); [m.caja(p - Y*y + s*.017, s, Y, n, (.016, .007, .006), O1, 'Metal', b=.2) for y in (.108, .128)]
    p = ca(-.64) + N(-.64)*.016; m.tubo([p, p - Y*.050, p - Y*.100 + X*.010], [.020, .017, .002], F_(hueso_), 'Cuero', n=8)
def tambor(m, E):
    """El tambor: lo encontró enterrado, sin cuero, y le puso uno. La luna la pintó él, con el mordisco y todo. Va a la espalda, que es lo que se ve al jugar."""
    c = E.mundo('Pecho', V(0, 1.505, -.470)); n = uni(E.giro('Pecho', V(.05, .20, -1))); m.pieza('Tambor', (0, 0, 0)); s, t = marco(n, Y); s = -s if np.dot(np.cross(s, t), n) < 0 else s; R_, h = .320, .085; an = lambda z, r_, N=32: np.array([c + n*z + (s*math.cos(a) + t*math.sin(a))*r_ for a in (2*math.pi*(k + .5)/N for k in range(N))]); m.loft([an(z, r_) for z, r_ in ((-h, R_*.90), (-h*.9, R_), (0, R_*1.05), (h*.9, R_), (h, R_*.93))], lambda u, k, cc, nn: mz(madera(nn, .45), E2, .55 if k % 4 == 0 else 0), 'Cuero', jit=.05)
    m.loft([an(h*.86, R_*1.005), an(h*1.08, R_*.985), an(h*1.16, R_*.90), an(h*1.18, R_*.5), an(h*1.18, .01)], lambda u, k, cc, nn: mz(K2, K0, .62 + .05*(k % 3)) if u > .3 else K2, 'Tela', (False, True), jit=.03)
    f = superficie(lambda x, y: c + s*x + t*y + n*(h*1.19), lambda x, y: c); lunita(m, f, 0, 0, .205, ang=42, col=lambda u, v, p, nn, d_: mz(E2, E1, .5), mat='Tela', alto=.008, alza=.006)
    for i in range(16): a = 2*math.pi*i/16; r_ = .262; p = c + (s*math.cos(a) + t*math.sin(a))*r_ + n*h*1.19; m.gema(p, n, .0155 if i % 2 else .010, .004, R1 if i % 2 else T2, 'Tela', n=6)
    for i in range(18):
        a, b = 2*math.pi*i/18, 2*math.pi*(i + .5)/18; q = lambda a, z, k=1.055: c + n*z + (s*math.cos(a) + t*math.sin(a))*R_*k; m.tubo([q(a, h*.88, 1.02), q(mz(a, b, .5), 0, 1.075), q(b, -h*.88, 1.02)], [.0075]*3, K1, 'Tela', n=4); m.tubo([q(b, -h*.88, 1.02), q(b + math.pi/36, 0, 1.075), q(a + 2*math.pi/18, h*.88, 1.02)], [.0075]*3, K1, 'Tela', n=4)
    m.tubo(list(an(h*.90, R_*1.03)) + [an(h*.90, R_*1.03)[0]], [.0165]*33, lambda u, k, cc, nn: mz(R3, R1, sube(nn, .5)), 'Tela', n=6, tapas=(False, False))
    for i, (x, L_) in enumerate(((-.235, .19), (-.165, .23), (.165, .23), (.235, .19))): p = c + s*x - t*math.sqrt(R_*R_ - x*x)*1.02 + n*.02; m.tubo([p + t*.02, p - Y*.045], [.006]*2, L1, 'Cuero', n=4); cuentas(m, [p, p - Y*.045], .0140, (T1, O1)); pluma_(m, p - Y*.040, uni(-Y + s*x*.6 + n*.10), n, L_, .036, (R1, E1, K0, T1)[i], (R2, E2, K1, T2)[i], M3)
    return c
def correa(m, E, P, w=.040, k=.050, col=None, pz='Correa', mat='Cuero'):
    f = torso_en(E); m.pieza(pz, (0, 0, 0)); s = superficie(lambda g, y: f(g, y, k), lambda g, y: f(g, y, -.2)); banda(m, s, P, w, .016, col or F_(cuero, .46), mat, n=6); return s
def mascara(m):
    """La máscara de la luna, subida a la frente: le da calor. Duerme y sonríe, y al borde le falta un pedazo."""
    m.pieza('Casco', h_(0, .22, -.03), 'Cabeza'); tilt = rx(math.radians(-24)); O_ = h_(0, .330, .165); q = lambda x, y, z=0.0: O_ + tilt @ V(x, y, z); R_ = .232; n = tilt @ Z
    ra = lambda g: V(math.sin(math.radians(g))*.318, 0, math.cos(math.radians(g))*.318); ba = [h_(0, .150, -.030) + rx(math.radians(-14)) @ ra(g) for g in np.linspace(0, 360, 41)]; m.tubo(ba, [.026]*41, lambda u, k, c, nn: (mz(R3, R1, sube(nn, .5)), mz(K2, K0, sube(nn, .6)), mz(E4, E1, sube(nn, .5)))[int(u*36) % 3], 'Tela', n=6, aplana=1.5, tapas=(False, False))
    f = superficie(lambda x, y: q(x, y, .085*(1 - (x*x + y*y)/(R_*R_)) + .020), lambda x, y: q(x, y, -.4)); B = [(x*R_, y*R_) for x, y in mordida(38, rb=.46)]
    chapa(m, f, B, du=.035, dv=.035, grosor=.040, col=lambda u, v, p, nn, d: mz(M4, M2, .5) if d < .012 else mz(K1, K0, min(1, .35 + .6*max(0, nn[1]))) if u > 0 else mz(E3, E1, min(1, max(0, .35 + .55*nn[1]))), mat='Cuero', canto=M3, jit=.03)
    for z in (1, -1):
        cc = (z*.082, .018); P = [(cc[0] + math.cos(a)*.048, cc[1] - math.sin(a)*.030 + .010) for a in np.linspace(.25, math.pi - .25, 9)]; m.tubo([f(*p)[0] + f(*p)[1]*.006 for p in P], [.0100]*9, M4, 'Cuero', n=5)
        for a in (.5, 1.2, 1.95, 2.65): p0 = (cc[0] + math.cos(a)*.050, cc[1] - math.sin(a)*.032 + .010); p1 = (p0[0] + math.cos(a)*.018, p0[1] - math.sin(a)*.020); m.tubo([f(*p0)[0] + f(*p0)[1]*.005, f(*p1)[0] + f(*p1)[1]*.005], [.0065, .002], M4, 'Cuero', n=4)
        p, nn = f(z*.125, -.060); m.gema(p + nn*.002, nn, .027, .006, R1, 'Cuero', n=9)
    m.tubo([f(x, .010 - y)[0] + f(x, .010 - y)[1]*.012 for x, y in ((0, -.02), (.004, .03), (.016, .066), (-.006, .074))], [.010, .014, .016, .008], lambda u, k, c, nn: madera(nn, .50), 'Cuero', n=6)
    m.tubo([f(x, -.112 - .030*(1 - (x/.078)**2))[0] + f(x, -.112)[1]*.005 for x in np.linspace(-.078, .078, 11)], [.0095]*11, M4, 'Cuero', n=5)
    [m.gema(f(x, y)[0] + f(x, y)[1]*.002, f(x, y)[1], r_, .005, T1, 'Cuero', n=7) for x, y, r_ in ((0, .135, .022), (-.050, .150, .013), (-.092, .128, .011))]
    parte(m, 'plumas', q(0, R_*.55, -.01))
    for i, (g, L_, k) in enumerate(((-66, .24, 2), (-46, .31, 0), (-26, .37, 3), (-8, .40, 1), (10, .39, 0), (28, .34, 2), (47, .28, 3), (66, .22, 1))):      # las plumas
        a = math.radians(g); d = tilt @ V(math.sin(a), math.cos(a), -.30); pluma_(m, q(math.sin(a)*R_*.80, math.cos(a)*R_*.80, -.012 - .008*(i % 2)), d, n, L_, .050, (R1, E1, K0, T1)[k], (R2, E2, K1, T2)[k], (M3, E4, R2, R2)[k])
    for g in (-78, -56, 56, 78): a = math.radians(g); hoja(m, q(math.sin(a)*R_*.84, math.cos(a)*R_*.84, -.02), tilt @ V(math.sin(a), math.cos(a) - .1, -.3), n, .17, .050, S2, S1)
def hongo(m, p, d, k=1.0, mat='Luna'):
    """Un hongo que brilla de noche. También los probó."""
    d = uni(d); m.tubo([p - d*.01, p + d*.030*k, p + d*.055*k], [.014*k, .011*k, .012*k], K0, 'Tela', n=7); S, N = marco(d, Z if abs(d[2]) < .9 else X); m.loft([ovalo(p + d*y*k, S, N, r_*k, r_*k, n=12, p=2, fase=.5) for y, r_ in ((.046, .010), (.044, .046), (.056, .050), (.078, .038), (.092, .018))], lambda u, kk, c, n: V(1, 1, 1), mat, jit=0); [m.gema(p + (d*.078 + (S*math.cos(a) + N*math.sin(a))*.028)*k, uni(d + (S*math.cos(a) + N*math.sin(a))*.8), .0075*k, .004, V(1, 1, 1), 'Brillo', n=5) for a in (.3, 2.4, 4.4)]
def raiz(m, Q, a, d, k=1.0, abajo=1.08):
    """El báculo: la raíz más larga que ha desenterrado, todavía con tierra. Salió con una piedra verde agarrada, y los hongos le crecieron solos."""
    a = uni(a); d = uni(np.asarray(d, float) - a*np.dot(d, a)); s = np.cross(a, d); Q = np.asarray(Q, float); q = lambda x, y, z=0.0: Q + (s*x + a*y + d*z)*k; m.pieza('Baculo', (0, 0, 0)); ma = lambda u, kk, c, n: madera(n, .44 + .10*(kk % 2)); am = lambda y: min(1, abs(y)/.16)
    for j, (r0, fa) in enumerate(((.030, 0), (.026, 2.1), (.021, 4.2))):
        ys = np.linspace(-abajo/k, .56, 34); m.tubo([q(.017*math.cos(y*7.5 + fa)*(1 + .9*am(y)*.6) + am(y)*.020*math.sin(y*4.1), y, .017*math.sin(y*7.5 + fa)*(1 + .9*am(y)*.6)) for y in ys], [k*r0*(1 + .10*math.sin(y*11 + fa) - .35*max(0, -y - .8)) for y in ys], (lambda u, kk, c, n, j=j: madera(n, (.46, .36, .54)[j])), 'Cuero', n=8, jit=.06)
    c = q(.020, .790, .0); R_ = .150
    for j in range(5):                                                                                                   # los dedos de la raíz, que agarran la piedra
        t = 2*math.pi*j/5 + .5; L_ = (1.0, .82, 1.12, .9, 1.25)[j]; e = s*math.cos(t) + d*math.sin(t); e2 = s*math.cos(t + .7) + d*math.sin(t + .7); P = [q(.020, .50) + e*.02*k, c - a*.200*k + e*.090*k, c - a*.060*k + e*(.172*k), c + a*.080*k*L_ + e2*.158*k, c + a*.185*k*L_ + e2*.075*k]; cl = list(zip(np.linspace(0, 1, 5), P)); m.tubo([curva(cl, u) for u in np.linspace(0, 1, 13)], [k*float(np.interp(u, (0, .5, 1), (.030, .024, .005))) for u in np.linspace(0, 1, 13)], ma, 'Cuero', n=7, jit=.06)
    m.gema(c - a*.120*k, a, .118*k, .120*k, V(1, 1, 1), 'GemaE', n=7) if False else None
    S_, N_ = marco(a, d); m.loft([np.array([c + a*y*k + (S_*math.cos(t) + N_*math.sin(t))*r_*k for t in (2*math.pi*(i + .5*(j % 2))/7 for i in range(7))]) for j, (y, r_) in enumerate(((-.155, .030), (-.085, .098), (.010, .112), (.095, .082), (.165, .012)))], lambda u, kk, cc, n: mz(S2, S0, sube(n, .5, .45, .3)), 'Piedra', jit=.12)
    for y, t, r_ in ((.44, .4, 1.25), (.37, 1.3, .9), (.30, -.5, 1.05), (-.30, .9, 1.0), (-.38, -.2, .8), (.50, 2.6, .9)): e = d*math.cos(t) + s*math.sin(t); hongo(m, q(0, y) + e*.040*k, uni(e + a*.7), r_*k)
    for y, t, L_ in ((.22, 2.2, .14), (-.52, 1.2, .12), (-.70, -1.4, .15), (-.84, .3, .11), (-.60, 2.8, .10)): e = d*math.cos(t) + s*math.sin(t); p = q(0, y) + e*.030*k; m.tubo([p, p + (e*.6 - a*.3)*L_*.5*k, p + (e*.8 - a*.9)*L_*k], [.011*k, .008*k, .002], ma, 'Cuero', n=5, jit=.06)
    for i, y in enumerate(np.arange(-.105, .12, .030)): m.loft([ovalo(q(0, y + dy), s, d, r_*k, r_*k, n=10, fase=.5) for dy, r_ in ((-.017, .046), (-.010, .053), (.010, .053), (.017, .046))], (R1, K0, E1)[i % 3], 'Tela', jit=.05)
    for y, t in ((.19, .2), (-.17, .3)): e = d*math.cos(t) + s*math.sin(t); dientes_en(m, q(0, y) + e*.052*k, e, a, 1.3*k, M0)
    parte(m, 'dijeI', q(.02 - .11, .58, .03))
    for i, (x, L_) in enumerate(((-.05, .24), (.0, .28), (.05, .22))): p = q(.02 - .11, .56, .03) + d*x*k; m.tubo([p + a*.03*k, p - Y*.05], [.006]*2, L1, 'Cuero', n=4); cuentas(m, [p, p - Y*.05], .015, (T1, E1)); pluma_(m, p - Y*.045, uni(-Y - s*.25 + d*x*3), d, L_*k, .036*k, (R1, K0, E1)[i], (R2, K1, E2)[i], M3)
    parte(m, 'arma'); return c
def sonaja(m, Q, a, d, k=1.0):
    """Un sonajero de calabaza lleno de semillas. Suena cada vez que mueve la cola."""
    a = uni(a); s, t = marco(a, d); Q = np.asarray(Q, float); m.pieza('Sonaja', (0, 0, 0)); m.tubo([Q - a*.150*k, Q - a*.05*k, Q + a*.10*k, Q + a*.19*k], [.030*k, .024*k, .024*k, .026*k], F_(madera, .46), 'Cuero', n=8); bola(m, Q - a*.160*k, .038*k, R1, 'Cuero', n=9); c = Q + a*.315*k
    m.loft([ovalo(c + a*y*k, s, t, r_*k, r_*k, n=18, p=2, fase=.5) for y, r_ in ((-.150, .032), (-.125, .075), (-.065, .128), (.010, .142), (.080, .116), (.128, .062), (.145, .012))], lambda u, kk, cc, n: (mz(R3, R1, sube(n, .5)) if .28 < u < .36 or .66 < u < .74 else mz(K2, K0, sube(n, .6)) if .36 <= u < .44 and kk % 2 else mz(rgb('#8c4f1e'), rgb('#f0ad52'), sube(n, .5, .45, .2))), 'Piel', jit=.04)
    for i in range(5): an = 2*math.pi*i/5; e = s*math.cos(an) + t*math.sin(an); pluma_(m, Q + a*.185*k + e*.030*k, uni(-a*.55 + e), a, .13*k, .026*k, (R1, E1, K0, T1, E1)[i], (R2, E2, K1, T2, E2)[i])
def brazos_chaman(m, sg):
    l = 'D' if sg > 0 else 'I'; C, W = (q*V(sg, 1, 1) for q in (CODO, MUNECA)); m.en('Antebrazo' + l); cols = (lambda u, k, c, n: mz(E4, E1, sube(n, .55)), lambda u, k, c, n: mz(K2, K0, sube(n, .55)), lambda u, k, c, n: mz(R3, R1, sube(n, .55))); e = uni(W - C)
    for i, t in enumerate(np.arange(.44, .99, .088)): r_ = RA(min(1, t)) + .018; m.hueso(mz(C, W, t - .044), mz(C, W, t + .044), [(0, r_ - .014, r_ - .014, r_ - .014), (.14, r_, r_, r_), (.86, r_, r_, r_), (1, r_ - .014, r_ - .014, r_ - .014)], cols[i % 3], 'Tela', n=16, jit=.05)
    B = mz(HOMBRO, CODO, .62)*V(sg, 1, 1); e = uni((CODO - HOMBRO)*V(sg, 1, 1)); m.en('Brazo' + l); anillo_en(m, B, e, RB(.62) + .020, .0240, F_(cuero, .5), 'Cuero', apl=1.6); s, t = marco(e, Z)
    for i, an in enumerate((-.9, -.3, .3, .9)): v = uni(X*sg*math.cos(an) + Z*math.sin(an)); pluma_(m, B + v*(RB(.62) + .034), uni(e + v*.34), v, .20, .036, (R1, K0, E1, T1)[i], (R2, K1, E2, T2)[i], M3)
    K, R = TOBILLO*V(sg, 1, 1), RODILLA*V(sg, 1, 1); m.en('Canilla' + l)
    for i, t in enumerate(np.arange(.52, .97, .105)): r_ = RC(min(1, t)) + .020; m.hueso(mz(R, K, t - .052), mz(R, K, t + .052), [(0, r_ - .014, r_ - .014, r_ - .014), (.14, r_, r_, r_), (.86, r_, r_, r_), (1, r_ - .014, r_ - .014, r_ - .014)], cols[i % 3], 'Tela', n=16, jit=.05)
def calabacin(m, a, d, s, k=1.0):
    """Una calabaza con caldo. Caldo de hueso, claro."""
    c = a - Y*.150*k + d*.060*k; m.tubo([a, a - Y*.06*k + d*.03*k], [.010]*2, L1, 'Cuero', n=5); m.loft([ovalo(c + Y*y*k, s, d, r_*k, r_*k, n=14, p=2, fase=.5) for y, r_ in ((-.130, .030), (-.118, .068), (-.060, .092), (.000, .074), (.030, .046), (.060, .050), (.092, .036), (.105, .024))], lambda u, kk, cc, n: mz(R3, R1, sube(n, .5)) if .30 < u < .42 else mz(rgb('#8c4f1e'), rgb('#f0ad52'), sube(n, .5, .45, .2)), 'Piel', jit=.04); m.tubo([c + Y*.095*k, c + Y*.135*k], [.020*k, .024*k], M2, 'Cuero', n=8)
def saquito(m, a, d, s, k=1.0):
    c = a - Y*.125*k + d*.060*k; m.loft([ovalo(c + Y*y*k, s, d, w*k, t*k, n=14, p=2.4, fase=.5) for y, w, t in ((-.110, .040, .030), (-.095, .088, .062), (-.045, .112, .082), (.010, .094, .068), (.045, .062, .046), (.062, .060, .044), (.090, .088, .064))], F_(cuero, .55), 'Cuero', jit=.05); aro(m, c + Y*.052*k, Y, .064*k, .012*k, T1, 'Tela', n=14, n2=5, r2=.048*k); huesito(m, c + Y*.100*k + s*.02*k, uni(Y + s*.5), .62*k); huesito(m, c + Y*.092*k - s*.035*k, uni(Y - s*.4 + d*.3), .5*k); f = superficie(lambda x, y: c + s*x + Y*y + d*(.086*k), lambda x, y: c); huella(m, f, 0, -.045*k, .046*k, T1, alto=.006, mat='Cuero')

# ============================================================================== RASTREADOR
def escoces(x, y):
    """Tela escocesa: 0 fondo, 1 franja oscura, 2 cruce, 3 hilo claro. x e y en cuadros."""
    a, b = (x % 1) < .42, (y % 1) < .42; hi = .64 < (x % 1) < .76 or .64 < (y % 1) < .76; return 2 if a and b else 3 if hi and not (a or b) else 1 if a or b else 0
CUADRO = lambda q, n: (mz(R2, R0, sube(n, .32, .36, .16)), mz(R3, R1, sube(n, .30, .40, .16)), mz(rgb('#1d0d14'), R2, sube(n, .28, .40, .16)), mz(T2, T0, sube(n, .45, .4, .2)))[q]
def camisa(m, E):
    f = torso_en(E); GR.tunica(m, E, 1.100, 1.760, .026, lambda y, g, n: CUADRO(escoces(g/30, y/.155), n), 'Camisa', amp=.003, pliegues=8, n=72, filas=26)
def mangas(m, sg):
    """Cortas y arremangadas: los antebrazos de cavar quedan libres."""
    l = 'D' if sg > 0 else 'I'; H, C = (q*V(sg, 1, 1) for q in (HOMBRO, CODO)); d = uni(C - H); m.en('Hombro' + l); co = lambda a, b: (lambda u, k, c, n: CUADRO(escoces(k/24*a, u*b), n)); m.loft([ovalo(V(sg*x, y, z), Y, Z, a + .026, b + .026, n=24, fase=.5) for x, y, z, a, b in tramos(((.170, 1.706, .004, .136, .186), (.320, 1.706, .002, .156, .196), (.490, 1.690, -.008, .162, .182), (.596, 1.644, -.018, .114, .130)), 9)], co(8, 2.4), 'Tela', jit=.03)
    m.en('Brazo' + l); m.hueso(H - d*.04, mz(H, C, .66), [(t, RB(t*.66) + a, RB(t*.66)*1.03 + a, RB(t*.66) + a) for t, a in zip(np.linspace(0, 1, 11), (.020, .030, .032, .034, .034, .036, .038, .040, .040, .038, .034))], co(8, 2.2), 'Tela', n=24, p=2.2, jit=.03); r_ = RB(.66); m.hueso(mz(H, C, .56), mz(H, C, .72), [(0, r_ + .030, r_ + .030, r_ + .030), (.10, r_ + .056, r_ + .056, r_ + .056), (.90, r_ + .052, r_ + .052, r_ + .052), (1, r_ + .010, r_ + .010, r_ + .010)], lambda u, k, c, n: mz(R3, R1, sube(n, .55)), 'Tela', n=20, jit=.04)
AB_RASTRO = lambda y: float(np.interp(y, (1.00, 1.20, 1.45, 1.74), (16, 15, 19, 34)))
def chaleco(m, E):
    """El chaleco de faena, con hombros naranjos para que nadie lo confunda con la presa. Los bolsillos van llenos de galletas."""
    f = abierta(m, E, AB_RASTRO, 1.040, 1.745, .052, lambda u, v, c, n: mz(T3, T1, sube(n, .46, .45, .2)) if v < .30 else tela_(n, .50), 'Chaleco', nx=49, ny=16, g_=.022, amp=.003); s = superficie(lambda g, y: f(g, y, .074), lambda g, y: f(g, y, -.2)); m.pieza('Bolsillos', (0, 0, 0))
    for z in (1, -1):
        m.tubo([f(z*AB_RASTRO(y), y, .066) for y in np.linspace(1.740, 1.040, 20)], [.0165]*20, F_(cuero, .50), 'Cuero', n=6); H_ = E.pos['Brazo' + 'ID'[z > 0]]; c = H_ - X*z*.170 + Y*.004; m.tubo([c + V(z*.030*math.sin(a), math.sin(a)*.206, math.cos(a)*.212) for a in np.linspace(0, 2*math.pi, 33)], [.0200]*33, F_(cuero, .50), 'Cuero', n=6, tapas=(False, False))
        for (g, y, w, h_i) in ((48, 1.235, 17, .070), (44, 1.475, 14, .058)):
            B = [(z*(g + a*w), y + b*h_i) for a, b in ((-1, -.8), (-.8, -1), (.8, -1), (1, -.8), (1, 1), (-1, 1))]; es = (math.radians(1)*.42, 1); chapa(m, superficie(lambda u, v: (lambda q: q[0] + q[1]*.034)(s(u, v)), lambda u, v: s(u, v)[0] - s(u, v)[1]), B, du=6, dv=.05, grosor=.036, col=lambda u, v, p, n, dd: tela_(n, .58), mat='Tela', esc=es, interior=False)
            for i, a in enumerate((-.5, .1, .62)): p, n = s(z*(g + a*w), y + h_i*1.0); huesito(m, p + n*.018 + Y*(.012 + .012*(i % 2)), uni(Y + X*(.35*(i - 1))), .66, n=n, col=lambda u, k, c, nn: mz(rgb('#8a5426'), rgb('#eebb74'), sube(nn, .55)))
    return s
def panuelo(m, E):
    """El pañuelo naranjo, con las puntas atrás."""
    m.pieza('Panuelo', (0, 0, 0)); gs = np.linspace(0, 360, 49); cb = lambda g: max(0, math.cos(math.radians(g))); F = []
    for i in range(9): v = i/8; w = math.sin(math.pi*min(1, .1 + v*.9))**.6; F.append(np.array([cuello(E, g, 1.845 - .125*v - .085*cb(g)**2*v, .030 + .066*w*(1 + .25*math.sin(v*9 + math.radians(g*2))) + .030*v) for g in gs[:-1]]))
    m.loft(F, lambda u, k, c, n: mz(T3, T1, sube(n, .5, .45, .2)) if (k + int(u*9)) % 6 else K0, 'Tela', (False, False), jit=.05); f = torso_en(E); s = superficie(lambda x, y: f(x, y, .095), lambda x, y: f(x, y, -.2)); P = lambda t: 1.72 - .250*t
    pano(m, superficie(lambda x, t: f(x*34*(1 - t)**.8, P(t), .100 + .030*math.sin(t*3)), lambda x, t: f(0, P(t), -.2)), np.linspace(-1, 1, 11), np.linspace(0, .97, 9), .014, lambda u, v, c, n: K0 if v > .93 or (int(u*10)*2 + int(v*8)) % 5 == 0 else mz(T3, T1, sube(n, .5, .45, .2)), 'Tela')
    c = cuello(E, 180, 1.775, .100); bola(m, c, (.046, .040, .036), T2, 'Tela', n=10); [cinta(m, [c, c + V(x*.06, -.05, -.06), c + V(x*.11, -.17, -.07)], V(0, .2, -1), lambda u: .030 + .030*u, .010, lambda u, v, cc, n: mz(T3, T1, sube(n, .5)), 'Tela', nx=3) for x in (1, -1)]
def gorra(m):
    """La gorra de detective, con dos viseras y una cinta arriba. La visera de adelante está probada."""
    m.pieza('Casco', h_(0, .22, -.03), 'Cabeza'); inc = rx(math.radians(-11)); O_ = h_(0, .150, -.030); q = lambda x, y, z: O_ + inc @ V(x, y, z); N = 48; prof = ((-.030, .336), (.030, .352), (.100, .346), (.167, .316), (.228, .260), (.270, .180), (.292, .090), (.298, .010))
    pr = []; [pr.extend([(mz(a[0], b[0], t), mz(a[1], b[1], t)) for t in (0, .5)]) for a, b in zip(prof[:-1], prof[1:])]; pr.append(prof[-1]); an = lambda y, r_: np.array([q(math.sin(a)*r_, y, math.cos(a)*r_) for a in (2*math.pi*(i + .5)/N for i in range(N))]); m.loft([an(y, r_) for y, r_ in pr], lambda u, k, c, n: CUADRO(escoces(k/6, u*3.4), n), 'Tela', (False, True), jit=.03); m.loft([an(-.030, .338), an(-.032, .358), an(.022, .362), an(.026, .344)], F_(cuero, .5), 'Cuero', (False, False), jit=.04); bola(m, q(0, .302, 0), (.030, .018, .030), T1, 'Tela', n=10)
    for de, L_, mu in ((0, .190, True), (180, .150, False)):
        def vis(a, r_, de=de, L_=L_, mu=mu):
            g = math.radians(de + a); bo = L_*math.cos(math.radians(a*1.02))**.7; u = (a - 22)/19; bo -= 0 if not mu or abs(u) >= 1 else .098*math.sqrt(1 - u*u) + .026*abs(math.sin(2*math.pi*u))**.7; R_ = .345 + bo*r_; return q(math.sin(g)*R_, -.010 - .20*bo*r_ - .10*max(0, bo*r_)**1.5, math.cos(g)*R_)
        s = superficie(vis, lambda a, r_: q(0, -.5, 0)); pano(m, s, np.linspace(-76, 76, 45), np.linspace(0, 1, 5), .022, lambda u, v, c, n: F_(cuero, .5)(0, 0, c, n) if v > .80 else CUADRO(escoces(u*9, v*1.1), n) if n[1] > 0 else R3, 'Tela', jit=.03)
    c = q(0, .328, 0); [m.tubo([c + inc @ V(x*t*.085, .035*math.sin(t*math.pi), z*.030*math.sin(t*math.pi)) for t in np.linspace(0, 1, 7)] , [.014]*7, T1, 'Tela', n=5, aplana=1.5) for x in (1, -1) for z in (1, -1)]; [m.tubo([c, c + inc @ V(x*.05, .0, .07), c + inc @ V(x*.075, -.05, .135)], [.012, .011, .010], T1, 'Tela', n=5) for x in (1, -1)]; bola(m, c, .024, T2, 'Tela', n=8)
def hueso_gigante(m, E):
    """El hueso de la suerte: lleva años enterrándolo y desenterrándolo. Va cruzado a la espalda, con dos correas."""
    c = E.mundo('Pecho', V(0, 1.480, -.455)); e = uni(E.giro('Pecho', V(.76, .64, 0))); n = uni(E.giro('Pecho', V(0, .1, -1))); m.pieza('Hueso', (0, 0, 0)); k = 4.7; s = np.cross(e, n); co = lambda u, kk, cc, nn: mz(hueso_(nn, .52), K2, .35 if (kk*7) % 11 == 0 else 0)
    m.tubo([c + e*t*k for t in (-.100, -.070, -.035, 0, .035, .070, .100)], [r_*k for r_ in (.034, .027, .0235, .0225, .0235, .027, .034)], co, 'Cuero', n=14, jit=.03)
    for z in (1, -1):
        for x in (1, -1): bola(m, c + (e*z*.116 + s*x*.029)*k, (.0345*k, .0325*k, .0300*k), co, 'Cuero', n=14, eje=uni(e*z + s*x*.5), jit=.03)
    for t in (-.040, .040): p = c + e*t*k; m.hueso(p - e*.032, p + e*.032, [(0, .020*k, .020*k, .020*k), (.1, .0285*k, .0285*k, .0285*k), (.9, .0285*k, .0285*k, .0285*k), (1, .020*k, .020*k, .020*k)], F_(cuero, .46), 'Cuero', n=16, jit=.04); m.caja(p + n*.0295*k, e, s, n, (.026, .034, .012), O1, 'Metal', b=.3)
    for t, g in ((.012, .0), (-.008, .3)): dientes_en(m, c + e*t*k + uni(n + s*g)*.0225*k, uni(n + s*g), e, 2.1, M2)
    return c, e
def farol(m, a, d, s, k=1.0):
    """El farol lleva una miga de luna: la que le cayó del hocico."""
    c = a - Y*.190*k + d*.135*k; m.tubo([a, a - Y*.055*k + d*.08*k, c + Y*.135*k], [.010*k]*3, A3, 'Metal', n=5); [m.loft([ovalo(c + Y*y*k, s, d, r_*k, r_*k, n=10, p=2, fase=.5) for y, r_ in P], F_(lambda n: mz(O3, O1, sube(n, .5))), 'Metal', jit=.04) for P in (((-.110, .070), (-.100, .078), (-.084, .074)), ((.078, .074), (.090, .080), (.115, .050), (.135, .018)))]
    for i in range(5): t = 2*math.pi*i/5 + .3; e = s*math.cos(t) + d*math.sin(t); m.tubo([c + (e*.070 - Y*.090)*k, c + (e*.074)*k, c + (e*.070 + Y*.084)*k], [.0075*k]*3, O2, 'Metal', n=5)
    luna(m, c - Y*.004*k, uni(Z + X*.2), .062*k, ang=40, g=.45)
def lupa(m, Q, a, n, k=1.0):
    """La lupa. Para él, todo rastro es de comida hasta que se demuestre lo contrario."""
    a = uni(a); n = uni(np.asarray(n, float) - a*np.dot(n, a)); Q = np.asarray(Q, float); m.pieza('Lupa', (0, 0, 0)); m.tubo([Q - a*.140*k, Q - a*.10*k, Q, Q + a*.085*k], [.026*k, .032*k, .028*k, .026*k], F_(madera, .5), 'Cuero', n=10); m.tubo([Q + a*.080*k, Q + a*.175*k], [.030*k, .022*k], oro, 'Metal', n=10); c = Q + a*.335*k; aro(m, c, n, .168*k, .0215*k, O1, n=30, n2=8); S, N = marco(n, Y)
    f = lambda z: [np.array([c + n*z*h*k + (S*math.cos(t) + N*math.sin(t))*r_*k for t in (2*math.pi*(i + .5)/24 for i in range(24))]) for h, r_ in ((.000, .160), (.014, .120), (.022, .060), (.024, .005))]
    for z in (1, -1): m.loft(f(z), lambda u, kk, cc, nn: mz(rgb('#8fd0e6'), rgb('#e9fbff'), min(1, max(0, .55 + .5*float(np.dot(uni(cc - c + a*.001), uni(a + S*.6)))))), 'Metal', (False, True), jit=.02); m.tubo([c + n*z*.024*k + (S*math.cos(t) + N*math.sin(t))*.118*k for t in np.linspace(.5, 1.5, 8)], [.0095*k*math.sin(math.pi*(i + .7)/8.4) for i in range(8)], V(1, 1, 1), 'Brillo', n=5)
def trabuco(m, Q, u, up, k=1.0):
    """El trabuco lanza-galletas: dos cañones de bronce, un embudo lleno de munición y la culata mordida, porque una vez se quedó sin munición."""
    u = uni(u); up = uni(np.asarray(up, float) - u*np.dot(up, u)); s = np.cross(up, u); Q = np.asarray(Q, float); q = lambda x, y, z=0.0: Q + (u*x + up*y + s*z)*k; m.pieza('Trabuco', (0, 0, 0)); ma = lambda uu, kk, c, n: mz(M4, M1, min(1, max(0, .42 + .30*np.dot(n, up) + .28*n[1] + .08*(kk % 2))))
    f = lambda z: superficie(lambda x, y: q(x, y, z*(.046 - .30*max(0, x + .06)*0)), lambda x, y: q(x, y, 0)); B = [(.000, .040), (-.110, .018), (-.250, -.018), (-.380, -.046)] + [(-.440 + .060*math.cos(2.85 + 1.9*(t - .5)*-1 - math.pi) - .0, -.052 - .100*t) for t in ()] + [(-.392 - .118*t + .050*math.sin(math.pi*t) + .016*abs(math.sin(3*math.pi*t)), -.048 - .096*t - .034*math.sin(math.pi*t) - .012*abs(math.sin(3*math.pi*t))) for t in np.linspace(.04, .96, 16)] + [(-.514, -.150), (-.500, -.262), (-.400, -.222), (-.250, -.130), (-.120, -.060), (-.020, -.036), (.050, -.030), (.060, .030)]
    for z in (1, -1): chapa(m, f(z), [(x*1.0, y) for x, y in B], du=.05, dv=.05, grosor=.052, col=lambda uu, v, p, n, dd: M0 if dd < .012 and -.52 < uu < -.37 and -.17 < v < -.04 else ma(0, 0, p, n), mat='Cuero', canto=M1, esc=(k, k), interior=True, jit=.04)
    m.loft([ovalo(q(x, y), s, up, w*k, h*k, n=14, p=2.6, fase=.5) for x, y, w, h in ((.020, .010, .050, .050), (.050, .020, .062, .064), (.240, .026, .062, .064), (.270, .026, .050, .050))], F_(fierro, .40), 'Metal', jit=.04); m.loft([ovalo(q(x, y), s, up, w*k, h*k, n=14, p=2.6, fase=.5) for x, y, w, h in ((.250, -.016, .044, .036), (.300, -.020, .054, .046), (.560, -.016, .050, .040), (.640, -.006, .040, .026), (.660, .0, .018, .012))], ma, 'Cuero', jit=.05)
    for z in (1, -1): m.tubo([q(x, .050, z*.044) for x in (.240, .45, .66, .78)], [.0470*k, .0440*k, .0430*k, .0440*k], oro, 'Metal', n=14, tapas=(True, False), jit=.03); m.loft([ovalo(q(x, .050, z*(.044 + o_)), s, up, r_*k, r_*k, n=16, p=2, fase=.5) for x, o_, r_ in ((.770, 0, .045), (.830, .006, .056), (.890, .018, .078), (.930, .030, .100), (.945, .033, .106), (.952, .033, .100))], oro, 'Metal', (False, False), jit=.03); m.loft([ovalo(q(x, .050, z*(.044 + o_)), s, up, r_*k, r_*k, n=16, p=2, fase=.5) for x, o_, r_ in ((.952, .033, .100), (.930, .030, .088), (.880, .016, .062), (.800, 0, .036))], lambda *a_: rgb('#1a0f0a'), 'Cuero', (False, True), hueco=True)
    for x in (.330, .600): m.loft([ovalo(q(x + dx, .034), s, up, .100*k, .072*k, n=16, p=2.8, fase=.5) for dx in (-.016, .016)], F_(cuero, .5), 'Cuero', jit=.03)
    c = q(.145, .085); m.loft([ovalo(c + up*y*k, u, s, r_*k, r_*.92*k, n=14, p=2, fase=.5) for y, r_ in ((-.010, .040), (.040, .046), (.110, .100), (.128, .112), (.140, .112), (.146, .100), (.120, .080))], oro, 'Metal', (True, False), jit=.03); m.loft([ovalo(c + up*y*k, u, s, r_*k, r_*.92*k, n=14, p=2, fase=.5) for y, r_ in ((.122, .096), (.124, .01))], L3, 'Cuero', (False, True))
    az = random.Random(3); ga = lambda uu, kk, cc, nn: mz(rgb('#8a5426'), rgb('#f2c078'), sube(nn, .55)); [huesito(m, c + (up*(.150 + .020*(i % 3)) + u*az.uniform(-.055, .055) + s*az.uniform(-.050, .050))*k, uni(V(az.gauss(0, 1), az.gauss(0, 1), az.gauss(0, 1)) + up*.5), .70*k, col=ga) for i in range(7)]
    m.tubo([q(.150, -.040), q(.140, -.092), q(.090, -.112), q(.035, -.092), q(.020, -.050)], [.0095*k]*5, oro, 'Metal', n=6); m.tubo([q(.100, -.035), q(.092, -.064), q(.104, -.082)], [.0085*k]*3, A1, 'Metal', n=5); [m.tubo([q(.040, .070, z*.026), q(.018, .112, z*.026), q(-.012, .126, z*.026)], [.014*k, .011*k, .007*k], A1, 'Metal', n=6) for z in (1, -1)]
    for i, x in enumerate((-.145, -.118, -.091)): m.loft([ovalo(q(x + dx, -.026 + .1*(x + .12)), s, up, .044*k, .060*k, n=10, p=2.4, fase=.5) for dx in (-.012, .012)], T1 if i % 2 else R1, 'Tela', jit=.05)
def _armazon(Q, u, up, k):
    u = uni(u); up = uni(np.asarray(up, float) - u*np.dot(up, u)); s = np.cross(up, u); Q = np.asarray(Q, float); return u, up, s, lambda x, y, z=0.0: Q + (u*x + up*y + s*z)*k
def _trompeta(m, q, s, up, k, y, xs, z=0.0):
    """La boca de bronce, abierta como un embudo y oscura por dentro. xs: [(a lo largo, radio)]."""
    m.loft([ovalo(q(x, y, z), s, up, r_*k, r_*k, n=16, p=2, fase=.5) for x, r_ in xs], oro, 'Metal', (False, False), jit=.03); x1, r1 = xs[-1]; m.loft([ovalo(q(x, y, z), s, up, r_*k, r_*k, n=16, p=2, fase=.5) for x, r_ in ((x1, r1), (x1 - .018, r1*.86), (x1 - .055, r1*.58), (x1 - .120, r1*.34))], lambda *a_: rgb('#1a0f0a'), 'Cuero', (False, True), hueco=True)
def rifle(m, Q, u, up, k=1.0):
    """El largo: para galletas que se escapan lejos. La mira es la lupa de detective, parada sobre el cañón; la culata, mordida como todo."""
    u, up, s, q = _armazon(Q, u, up, k); m.pieza('Rifle', (0, 0, 0)); ma = lambda uu, kk, c, n: mz(M4, M1, min(1, max(0, .42 + .30*np.dot(n, up) + .28*n[1] + .08*(kk % 2)))); ov = lambda x, y, w, h, z=0.0, n=14, p=2.6: ovalo(q(x, y, z), s, up, w*k, h*k, n=n, p=p, fase=.5)
    f = lambda z: superficie(lambda x, y: q(x, y, z*.040), lambda x, y: q(x, y, 0)); B = [(.000, .036), (-.110, .016), (-.250, -.018), (-.380, -.046)] + [(-.392 - .118*t + .050*math.sin(math.pi*t) + .016*abs(math.sin(3*math.pi*t)), -.048 - .096*t - .034*math.sin(math.pi*t) - .012*abs(math.sin(3*math.pi*t))) for t in np.linspace(.04, .96, 16)] + [(-.514, -.150), (-.500, -.246), (-.400, -.206), (-.250, -.118), (-.120, -.056), (-.020, -.036), (.050, -.030), (.060, .030)]
    for z in (1, -1): chapa(m, f(z), B, du=.05, dv=.05, grosor=.046, col=lambda uu, v, p, n, dd: M0 if dd < .012 and -.52 < uu < -.37 and -.17 < v < -.04 else ma(0, 0, p, n), mat='Cuero', canto=M1, esc=(k, k), interior=True, jit=.04)
    m.loft([ov(x, y, w, h) for x, y, w, h in ((.020, .010, .046, .046), (.050, .020, .054, .058), (.230, .026, .054, .058), (.260, .026, .044, .046))], F_(fierro, .40), 'Metal', jit=.04); m.loft([ov(x, y, w, h) for x, y, w, h in ((.240, -.010, .040, .036), (.300, -.012, .046, .042), (.660, .000, .040, .034), (.780, .010, .032, .022), (.800, .014, .014, .010))], ma, 'Cuero', jit=.05)
    m.tubo([q(x, .052) for x in (.230, .50, .80, 1.10)], [.0400*k, .0360*k, .0330*k, .0320*k], oro, 'Metal', n=14, tapas=(True, False), jit=.03); _trompeta(m, q, s, up, k, .052, ((1.090, .034), (1.140, .042), (1.190, .060), (1.218, .078), (1.230, .080)))
    for x in (.360, .700, .980): m.loft([ov(x + dx, .040 if x < .9 else .052, .060 if x < .9 else .042, .064 if x < .9 else .042, n=16, p=2.8) for dx in (-.016, .016)], F_(cuero, .5), 'Cuero', jit=.03)
    m.tubo([q(.130, .070), q(.130, .132)], [.018*k, .014*k], A1, 'Metal', n=8); c = q(.130, .222); S_, N_ = s, up; m.tubo([c + (S_*math.cos(a) + N_*math.sin(a))*.088*k for a in np.linspace(0, 2*math.pi, 21)], [.0150*k]*21, oro, 'Metal', n=7, tapas=(False, False))      # la lupa, parada
    for z in (1, -1): g = [np.array([c + u*z*h_*k + (S_*math.cos(t) + N_*math.sin(t))*r_*k for t in (2*math.pi*(i + .5)/18 for i in range(18))][::z]) for h_, r_ in ((.000, .084), (.010, .060), (.015, .028), (.016, .004))]; m.loft(g, lambda uu, kk, cc, n: mz(rgb('#8fc4d8'), rgb('#eaf7fb'), .35 + .65*uu), 'Piel', (False, True), jit=.02)
    m.tubo([q(-.02 + .15*t, .085 + .05*math.sin(math.pi*t), -.050) for t in np.linspace(0, 1, 7)], [.006*k]*7, R1, 'Tela', n=5); huesito(m, q(1.060, .106), u, .42*k)                                            # el cordel y, de punto de mira, un huesito
    m.tubo([q(.150, -.036), q(.140, -.088), q(.090, -.106), q(.035, -.088), q(.020, -.046)], [.0090*k]*5, oro, 'Metal', n=6); m.tubo([q(.100, -.032), q(.092, -.060), q(.104, -.078)], [.0080*k]*3, A1, 'Metal', n=5); m.tubo([q(.170, .050, .046), q(.170, .046, .086), q(.155, .010, .104)], [.0110*k]*3, A1, 'Metal', n=6); bola(m, q(.152, -.002, .106), .0200*k, O1, 'Metal', n=8)
    for x in (-.145, -.118, -.091): m.loft([ov(x + dx, -.024 + .1*(x + .12), .040, .056, n=10, p=2.4) for dx in (-.012, .012)], T1 if x == -.118 else R1, 'Tela', jit=.05)
def pistola(m, Q, u, up, lado=1, k=1.0):
    """Las bizcocheras: la cacha es un hueso, el tambor es una galleta mordida y la boca, una trompetita. Q: el puño; u: hacia la boca; up: hacia la mira."""
    u, up, s, q = _armazon(Q, u, up, k); m.pieza('Pistola', (0, 0, 0)); ov = lambda x, y, w, h, z=0.0, n=12, p=2.6: ovalo(q(x, y, z), s, up, w*k, h*k, n=n, p=p, fase=.5); eje = uni(up*.94 - u*.34); fr = uni(np.cross(s, eje)); b = lambda y, x=0.0, z=0.0: np.asarray(Q, float) + (eje*y + fr*x + s*z)*k
    m.loft([ovalo(b(y), s, fr, w*k, h*k, n=11, p=2.3, fase=.5) for y, w, h in ((-.150, .034, .040), (-.110, .036, .042), (-.020, .035, .040), (.060, .037, .046), (.100, .038, .056))], F_(hueso_), 'Cuero', jit=.04); [bola(m, b(-.170, x), .043*k, F_(hueso_), 'Cuero', n=11, jit=.03) for x in (.034, -.034)]
    for y in (-.072, .030): m.loft([ovalo(b(y + d), s, fr, .041*k, .047*k, n=11, p=2.3, fase=.5) for d in (-.010, .010)], R1 if lado > 0 else T1, 'Tela', jit=.05)
    m.loft([ov(x, .120, w, h) for x, w, h in ((-.050, .026, .030), (-.030, .040, .046), (.120, .040, .046), (.140, .032, .036))], F_(fierro, .45), 'Metal', jit=.03); B = mordida(70 if lado > 0 else 110, 1.02, .55, 3); ga = lambda uu, v, p, n, dd: mz(rgb('#8a5426'), rgb('#f2c078'), .55) if dd > .014 else rgb('#9a6230')
    for z in (1, -1): c = q(.046, .120, z*.044); f = superficie(lambda x, y, c=c, z=z: c + (u*x*z + up*y)*.082*k, lambda x, y, c=c, z=z: c - s*z*.1 + (u*x*z + up*y)*.082*k); chapa(m, f, [(x*z, y) for x, y in B][::z], du=.30, dv=.30, grosor=.020*k, col=ga, mat='Cuero', canto=rgb('#9a6230'), esc=(.082*k, .082*k), interior=True, jit=.04); [bola(m, c + (u*math.cos(a)*r_*z + up*math.sin(a)*r_)*k + s*z*.020*k, .0085*k, rgb('#4a2412'), 'Cuero', n=6) for a, r_ in ((3.5, .040), (4.6, .046), (5.7, .036), (2.6, .046))]
    m.tubo([q(x, .128) for x in (.130, .200, .270)], [.0340*k, .0310*k, .0300*k], oro, 'Metal', n=12, tapas=(True, False), jit=.03); _trompeta(m, q, s, up, k, .128, ((.262, .032), (.300, .044), (.334, .064), (.346, .068)))
    m.tubo([q(-.030, .150), q(-.058, .182), q(-.080, .182)], [.0135*k, .0110*k, .0080*k], A1, 'Metal', n=6); m.tubo([q(.095, .078), q(.092, .030), q(.055, .010), q(.020, .024)], [.0078*k]*4, oro, 'Metal', n=6); m.tubo([q(.050, .074), q(.056, .044), q(.046, .030)], [.0068*k]*3, A1, 'Metal', n=5)
def funda(m, Q, u, sg):
    """La funda, amarrada al muslo. Q: dónde queda el puño guardada; u: hacia dónde apunta el cañón."""
    u = uni(u); fu = uni(V(sg, 0, -.12)); fu = uni(fu - u*np.dot(fu, u)); s = np.cross(u, fu); q = lambda x, y, z=0.0: np.asarray(Q, float) + u*x + fu*y + s*z; zc = sg*-.118
    m.loft([ovalo(q(x, .004, z_), s, fu, a, h, n=14, p=2.6, fase=.5) for x, a, h, z_ in ((.010, .104, .078, zc), (.026, .110, .084, zc), (.140, .098, .080, zc), (.260, .094, .078, zc), (.372, .086, .074, zc), (.382, .070, .060, zc))], lambda uu, kk, cc, n: L1 if uu < .10 else mz(L3, L1, min(1, max(0, .46 + .45*n[1] + .2*np.dot(n, fu)))), 'Cuero', jit=.05); huesito(m, q(.190, .090, zc), s*.8 + u*.6, .62)
    ce = lambda y: V(sg*.262, y, -.030); m.loft([ovalo(ce(y), X, Z, .232 + k_, .236 + k_, n=16, p=2.3) for y, k_ in ((.668, .000), (.666, .016), (.606, .010), (.604, -.004))], lambda uu, kk, cc, n: L2 if .2 < uu < .8 else L3, 'Cuero', (False, False), jit=.04)      # la correa que la amarra a la pierna
def botas_rastro(m):
    pu = lambda u, k, c, n: tela_(n, .62)
    for sg in (1, -1):
        suela_bota(m, sg, lambda n: mz(rgb('#2c1c12'), rgb('#8a5a34'), sube(n, .30, .5, .2)), puno=pu, suela=rgb('#d8c29a')); l = 'D' if sg > 0 else 'I'; m.en('Pie' + l); x = TOBILLO[0]*sg
        for i in range(4): z, y = .070 + .036*i, .252 - .020*i - .010*i; m.tubo([V(x - .055, y, z), V(x + sg*.004, y + .012, z + .010), V(x + .060, y, z)], [.0100]*3, T1, 'Tela', n=5)
def cartuchera(m):
    """Galletas duras, de las que duelen."""
    ga = lambda uu, kk, cc, nn: mz(rgb('#8a5426'), rgb('#f2c078'), sube(nn, .55))
    for g in (-34, -24, 24, 34, 150, 162, 198, 210): a, dd, s = en_cinto(g, 1.160, .092); huesito(m, a, uni(Y + s*.06), .78, n=dd, col=ga); m.caja(a + dd*.018, s, Y, dd, (.034, .022, .014), L1, 'Cuero', b=.3)

# ============================================================================== en qué va cada clase
def brazos(m, ante=.25, hombros=True):
    for s in (1, -1):
        if hombros: L.trapecio(m, s); L.hombro_peludo(m, s); L.pelaje_brazo(m, s, ante=ante)
        else: L.pelaje_brazo(m, s, ante=ante)
def en_cinto(g, y, k): dd = polar(g); return PC(g, y, k), dd, uni(np.cross(Y, dd))
def vestir(m, t):
    """Lo rígido: sigue a cada pieza del cuerpo."""
    if t == 'brujo':
        L.pectorales(m); L.pelaje_torso(m, lambda y: AB_BRUJO(y) + 6); brazos(m, .20); [brazal_brujo(m, s) for s in (1, -1)]; pantalon(m, lambda u, k, c, n: mz(P2, mz(P1, P0, .5), sube(n, .45, .5, .25)) if k % 4 < 2 else tela_(n, .40)); botas_brujo(m); cinturon(m, 1.150, .090); L.copete(m, False); sombrero(m)
        a, dd, s = en_cinto(-52, 1.140, .088); libro(m, a, uni(dd + Y*.06), s, 1.16); a, dd, s = en_cinto(66, 1.140, .088); ollita(m, a, dd, s, 1.18)
    elif t == 'chaman':
        L.pectorales(m); L.pelaje_torso(m); brazos(m, .30); [(brazos_chaman(m, s), L.pelaje_pierna(m, s), L.pelaje_pata(m, s)) for s in (1, -1)]; calzon(m, lambda u, k, c, n: mz(P2, P0, sube(n, .5, .5, .2))); cinturon(m, 1.150, .064, .052, False, lambda u, k, c, n: TEJIDO((1, 4, 0, 4, 2, 4)[k % 6], n)); c = PC(0, 1.150, .078); disco(m, c, Z, .086, .020, M2, 'Cuero', n=18, col_canto=M1); m.gema(c + Z*.016, Z, .058, .030, mz(S1, S0, .4), 'Piedra', n=8); L.copete(m, False); mascara(m)
        a, dd, s = en_cinto(-64, 1.135, .078); calabacin(m, a, dd, s, 1.15); a, dd, s = en_cinto(62, 1.140, .078); saquito(m, a, dd, s, 1.15)
    elif t == 'rastreador':
        brazos(m, .36, False); [mangas(m, s) for s in (1, -1)]; pantalon(m, lambda u, k, c, n: mz(P2, P0, sube(n, .44, .5, .25))); botas_rastro(m); cinturon(m, 1.150, .074); cartuchera(m); L.copete(m, False); gorra(m); a, dd, s = en_cinto(62, 1.140, .092); farol(m, a, dd, s, 1.25); a, dd, s = en_cinto(-62, 1.140, .092); saquito(m, a, dd, s, 1.15)
def telas(m, E, t, d):
    """Lo blando y las armas: se hacen con la postura ya puesta."""
    ej = lambda a, q: q if a is None or isinstance(a, int) else a
    if t == 'brujo':
        toga(m, E, d); capa(m, E, d); esclavina(m, E, d)
        if d.get('arma') is not None: Q, a, de = E.agarre('I'); E._luna = baculo_luna(m, Q, ej(d['arma'], a), d.get('mira', V(.15, 0, 1)), 1.06, d.get('abajo', 1.10))
    elif t == 'chaman':
        taparrabo(m, E, d); tambor(m, E); correa(m, E, [(-150, 1.72), (-100, 1.79), (-50, 1.74), (-20, 1.58), (16, 1.42), (56, 1.28), (100, 1.24), (150, 1.30)], .034, .050); collar_chaman(m, E)
        if d.get('arma') is not None: Q, a, de = E.agarre('I'); E._piedra = raiz(m, Q, ej(d['arma'], a), d.get('mira', V(.15, 0, 1)), 1.06, d.get('abajo', 1.10))
        if d.get('arma2') is not None: Q, a, de = E.agarre('D'); sonaja(m, Q, ej(d['arma2'], a), de, 1.05)
    elif t == 'rastreador':
        camisa(m, E); chaleco(m, E); panuelo(m, E); hueso_gigante(m, E)
        if d.get('arma') is not None: Q, a, de = E.agarre('I'); trabuco(m, Q, ej(d['arma'], a), d.get('mira', V(0, .3, -1)), 1.12)
        if d.get('arma2') is not None: Q, a, de = E.agarre('D'); lupa(m, Q, ej(d['arma2'], a), d.get('mira2', V(0, .1, 1)), 1.05)
