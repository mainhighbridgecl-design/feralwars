"""Cangrejo boxeador (Puerto Sardina, Nv 15), rehecho desde cero como personaje.

Quién es: un peso pluma que se cree peso pesado. Como el cangrejo boxeador de verdad, pelea con una anémona viva en cada pinza: son sus
guantes, y cada una tiene su genio (Zurda, la brava; Diestra, la buenaza). Arriba del caparazón, en un picoroco, vive su entrenador: un
camarón viejo con gorra y bigote que le grita por un caracol y que tira la toalla cuando pierde. Ocho patas, ocho botines: siete son del
mismo juego y uno es una bota de pescador. En la espalda lleva la cuenta de sus nocauts.
Los colores son los del cangrejo arcoíris: caparazón azul en mosaico, patas naranjas y cara crema. Todo lo que usa sale del puerto: soga,
corcho, lona de vela, conchas, una perla y algas.

El cuerpo va echado hacia atrás (ALFA): L(x, h, d) da un punto del cuerpo a "h" sobre el borde del caparazón y "d" hacia adelante.
Las piezas Fx y las caras de recambio van escondidas en escala 0.002.

Uso: python3 herramientas/cangrejo.py [salida.glb]   (por defecto arte3d/pruebas/cangrejo/Cangrejo_boxeador.glb)
"""
import math, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from prismas import *
from ardilla import cinta, trenza, TRAZOS

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
X, Y, Z = V(1, 0, 0), V(0, 1, 0), V(0, 0, 1); TAU = 2*math.pi

S0, S1, S2, S3, S4 = (rgb(c) for c in ('#a9c6ff', '#6c95fb', '#3f66e0', '#2c43ae', '#161b52'))                         # caparazón
M0, M1, M2 = (rgb(c) for c in ('#a58cff', '#7657e6', '#4c36ab'))                                                       # placas violetas
Q0, Q1 = rgb('#7ff0ee'), rgb('#2fbfd0')                                                                                # turquesa
B0, B1, B2 = (rgb(c) for c in ('#fff0c9', '#ffd58b', '#f0a045'))                                                       # borde del caparazón
O0, O1, O2, O3, O4 = (rgb(c) for c in ('#ffb765', '#ff8a35', '#f1601d', '#bd3b12', '#6d1f0d'))                         # patas y brazos
C0, C1, C2, C3 = (rgb(c) for c in ('#fffaea', '#ffeccb', '#fbd09a', '#e79f62'))                                        # cara y panza
G0, G1, G2, G3 = (rgb(c) for c in ('#ff7d78', '#ee2f45', '#c01733', '#770d27'))                                        # anémonas
T0, T1, T2 = (rgb(c) for c in ('#fff3f6', '#ffb3cd', '#f2689a'))                                                       # tentáculos
S_0, S_1, S_2 = (rgb(c) for c in ('#f6e3b8', '#d8b174', '#93683a'))                                                    # soga
N0, N1, N2 = (rgb(c) for c in ('#5a54c4', '#37317f', '#1d1946'))                                                       # raso del pantalón
W0, W1, W2 = (rgb(c) for c in ('#fffdf6', '#eee5d3', '#c9bda6'))                                                       # lona
K0, K1, K2 = (rgb(c) for c in ('#e6b27a', '#bf8550', '#7f5230'))                                                       # corcho y madera
A0, A1, A2 = (rgb(c) for c in ('#ffe05a', '#ffc21f', '#d98a0e'))                                                       # amarillo
P0, P1, P2, P3 = (rgb(c) for c in ('#ffe0d2', '#ffab95', '#f27a66', '#b8453a'))                                        # camarón
V0, V1, V2 = (rgb(c) for c in ('#a6dc5c', '#5aa63c', '#2c6a35'))                                                       # algas
MORADO, MORADO2 = rgb('#8a5bb0'), rgb('#5c3a86')                                                                       # ojo en tinta
I0, I1, I2, I3 = (rgb(c) for c in ('#fff08a', '#ffc232', '#e67f12', '#4d2307'))                                        # iris
BLANCO, NEGRO, OJO, BOCA, LENGUA, ROJO, ROJO2 = (rgb(c) for c in ('#fffdf6', '#14101c', '#1a1030', '#5a1026', '#ee6f7c', '#ef3340', '#a81a2c'))
CURITA, CURITA2 = rgb('#f3c08d'), rgb('#ffe3bd')

# ------------------------------------------------------------------------------ el cuerpo va echado hacia atrás
ALFA = math.radians(27); CU = V(0, .452, -.030); UP, FR = V(0, math.cos(ALFA), -math.sin(ALFA)), V(0, math.sin(ALFA), math.cos(ALFA))
def L(x, h, d): return CU + X*x + UP*h + FR*d
def loc(p): q = np.asarray(p, float) - CU; return float(q[0]), float(np.dot(q, UP)), float(np.dot(q, FR))

def materiales(m):
    m.material('Pelo', (0.5, 0.5, 0.5), rug=0.8)
    m.material('Nuez', (0.5, 0.5, 0.5), met=0.35, rug=0.35)          # mojado, lustroso
    m.material('Brillo', (0.03, 0.03, 0.03), emis=(1.0, 0.97, 0.92), fuerza=1.0, rug=0.7)
    m.material('FxSol', (0.03, 0.02, 0.01), emis=(1.0, 0.74, 0.16), fuerza=1.0, rug=0.7)
    m.material('FxNaranja', (0.03, 0.02, 0.01), emis=(1.0, 0.42, 0.10), fuerza=1.0, rug=0.7)
    m.material('FxRojo', (0.03, 0.01, 0.01), emis=(1.0, 0.10, 0.07), fuerza=1.0, rug=0.7)

#          h     ancho  adelante atrás
CARNE = [(-.272, .050, .050, .040), (-.256, .150, .132, .108), (-.214, .252, .212, .172), (-.150, .330, .262, .214), (-.080, .366, .288, .236), (-.010, .372, .290, .240), (.045, .330, .255, .215)]
CASCO = [(.012, .360, .262, .240), (-.010, .408, .290, .268), (-.016, .444, .314, .292), (.006, .460, .326, .304), (.036, .458, .322, .302), (.074, .432, .300, .284), (.114, .374, .256, .246), (.150, .290, .194, .190), (.176, .180, .118, .120), (.188, .076, .050, .050)]
PE, ATRAS = 2.35, .84          # qué tan cuadrado es el contorno y cuánto se angosta atrás
def contorno(g, a, f, b, h):
    """Punto del contorno del caparazón en el ángulo g (0 = costado derecho, 90 = adelante), en grados."""
    c, s = math.cos(math.radians(g)), math.sin(math.radians(g)); u = math.copysign(abs(c)**(2/PE), c); w = math.copysign(abs(s)**(2/PE), s); r = a if w >= 0 else a + (a*ATRAS - a)*min(1.0, -w*1.6); return L(u*r, h, w*(f if w >= 0 else b))

def cuerpo(m):
    m.pieza('Cangrejo', (0, 0, 0)); m.pieza('Cuerpo', L(0, -.08, 0), 'Cangrejo'); m.pieza('Carne', L(0, -.08, 0), 'Cuerpo')
    def color(u, k, c, n):
        x, h, d = loc(c); f = float(np.dot(n, FR)); cara = (x/.292)**2 + ((h + .082)/.150)**2
        if f > .10 and cara < 1: return mz(C1, C0, min(1, max(0, .5 + 3*(h + .10))))
        if h < -.205: return O3
        return mz(O2, O1, min(1, max(0, .5 + .6*float(np.dot(n, UP)) + .3*f)))
    m.loft([ovalo(L(0, h, 0), X, FR, a, f, b, n=26, p=2.3) for h, a, f, b in CARNE], color, jit=.025)

def caparazon(m):
    """Domo azul oscuro con placas encima, como un vitral. El borde es una hilera de conchitas claras con púas a los costados."""
    m.pieza('Caparazon', L(0, 0, 0), 'Cuerpo'); n = 28
    m.loft([ovalo(L(0, h, 0), X, FR, a, f, b, n=n, p=PE, rx2=a*ATRAS) for h, a, f, b in CASCO], lambda u, k, c, nn: S4 if float(np.dot(nn, UP)) > -.2 else mz(S4, S3, .5), 'Nuez', jit=.05)
    # ---- mosaico: celdas alrededor de semillas en espejo, encogidas para dejar la junta
    sem = [(0, .64), (.17, .30), (0, -.06), (0, -.50), (.36, .72), (.48, .34), (.36, -.06), (.27, -.42), (.25, -.80), (.68, .62), (.74, .16), (.62, -.32), (.54, -.72), (.96, .36), (.97, -.04), (.90, -.44), (.17, .96), (.53, 1.0), (.86, .80), (0, -1.0), (.42, -1.04), (.80, -.86)]
    sem = sem + [(-x, d) for x, d in sem if x > 0]; junta, radio = .026, 1.035; a0, f0, b0 = .440, .312, .292
    m.placas = []
    for i, (px, pd) in enumerate(sem):
        p = np.array([px, pd]); pol = [np.array([math.cos(t), math.sin(t)])*(radio - junta) for t in np.linspace(0, TAU, 37)[:-1]]
        for j, q in enumerate(sem):
            if j == i: continue
            q = np.array(q); d = q - p; D = np.linalg.norm(d); d = d/D; lim = float(np.dot(p + q, d))/2 - junta; sal = []
            for a in range(len(pol)):
                A, B = pol[a], pol[(a + 1) % len(pol)]; da, db = np.dot(A, d) - lim, np.dot(B, d) - lim
                if da <= 0: sal.append(A)
                if da*db < 0: sal.append(A + (B - A)*da/(da - db))
            pol = sal
            if len(pol) < 3: break
        if len(pol) < 3: continue
        sim = [pol[0]]          # se juntan los puntos casi iguales (el arco de afuera viene muy partido)
        for q in pol[1:]:
            if np.linalg.norm(q - sim[-1]) > .10: sim.append(q)
        if np.linalg.norm(sim[0] - sim[-1]) < .06: sim.pop()
        pol = np.array(sim)
        if len(pol) < 3: continue
        me = lambda q: (q[0]*a0*(1 if q[1] >= 0 else 1 + (ATRAS - 1)*min(1, -q[1]*1.2)), q[1]*(f0 if q[1] >= 0 else b0)); cen = pol.mean(0)
        R = lambda q: (lambda w: L(w[0], .70, w[1]))(me(q)); pts = m.pegar(['Caparazon'], [R(q) for q in pol] + [R(cen)] + [R(cen + (q - cen)*.80) for q in pol], [-UP]*(2*len(pol) + 1), 1.0); k = len(pol)
        if any(q is None for q in pts): continue
        r = float(np.linalg.norm(p)); esp = .016 if r < .8 else .012; k_ = (abs(px), pd); col = mz(S1, S0, .55) if r < .12 else (mz(S2, S1, .80) if r < .52 else (S2 if r < .80 else mz(S3, S2, .55)))
        if k_ in ((.36, -.06), (.54, -.72), (.96, .36)): col = M1
        elif k_ in ((.68, .62), (.62, -.32), (0, -1.0)): col = mz(Q1, S2, .20)
        elif k_ in ((.17, .96), (.90, -.44), (.42, -1.04), (.86, .80)): col = M2
        elif k_ in ((0, -.50), (.48, .34)): col = mz(S1, S0, .35)
        c = pts[k][0] + pts[k][1]*(esp*1.45); base = [q[0] - q[1]*.004 for q in pts[:k]]; alto = [q[0] + q[1]*esp for q in pts[k + 1:]]; m.placas.append((c, pts[k][1], col)); nu = pts[k][1]
        for a in range(k):
            b = (a + 1) % k
            for q, tono in ((np.array([base[a], base[b], alto[b], alto[a]]), .80), (np.array([alto[a], alto[b], c]), 1.0)):
                nn = uni(Modelo._normal(q)); fu = uni(q.mean(0) - pts[k][0] + nu*.02)
                if np.dot(nn, nu if tono == 1.0 else fu) < 0: q, nn = q[::-1], -nn
                m.cara(q, nn, np.clip(col*tono*(1 + m.az.uniform(-.05, .05)), 0, 1), 'Nuez')
    # ---- borde: conchitas trabadas
    for g in np.arange(-174, 180, 11.25):
        p, q = contorno(g, .461, .328, .306, .016), contorno(g + 11.25, .461, .328, .306, .016); d = uni(q - p); c = (p + q)/2; o = uni(np.cross(d, UP)); o = o if np.dot(o, c - CU) > 0 else -o; i = int(round((g + 174)/11.25)); la = float(np.linalg.norm(q - p))
        m.loft([biselada(c + d*z*la - o*.006, o, UP, .026*w, .029*w, .5) for z, w in ((-.52, .72), (-.36, 1.0), (.36, 1.0), (.52, .72))], lambda u, k, x, n_, i=i: mz(B1, B0, .75) if i % 2 else mz(B1, B2, .22), 'Nuez', jit=.03)
    for s in (1, -1):          # dientes de sierra en los costados, como los de una jaiba, y dos chicos en la frente
        for g, La, w in ((70, .060, .036), (54, .078, .040), (39, .092, .042), (24, .104, .044), (8, .118, .046), (-9, .070, .036)):
            p = contorno(g if s > 0 else 180 - g, .462, .334, .312, .018); o = uni(p - contorno(g if s > 0 else 180 - g, .30, .22, .20, .000)); m.mechon(p - o*.020, uni(o + UP*.16 + FR*.18), La, w, .026, mz(O1, O2, .3), C0, arriba=UP, dobla=FR*.26 + UP*.12, perfil=((0, 1.0), (.42, .74), (.84, .32), (1, .10)), quilla=.8, jit_p=.03)

# ------------------------------------------------------------------------------ cara: jeta de boxeador, con protector bucal
def piel(m, x, h, pz=('Carne',)):
    """Punto de la cara (y su normal) mirando de frente a (x, h)."""
    return m.pegar(list(pz), [L(x, h, .8)], [-FR], 1.2)[0]

def cara(m):
    m.en('Carne'); AN = .150          # medio ancho de la boca
    boca = lambda x: -.098 + .040*(abs(x)/AN)**2.2 + .010*x/AN          # línea de la boca: sonríe, un poco más de un lado
    # hueco de la boca y encías
    N_ = 12; xs = np.linspace(-AN*1.02, AN*1.02, N_ + 1); FI = []
    for cu in (.026, -.030, -.076, -.112): fila = [(lambda q: q[0] + q[1]*.009)(piel(m, x, boca(x)*(1 if cu > -.05 else .9) + cu*math.sqrt(max(0, 1 - (x/(AN*1.05))**2)))) for x in xs]; FI.append(fila)
    for k in range(3):
        for i in range(N_): q = np.array([FI[k + 1][i], FI[k + 1][i + 1], FI[k][i + 1], FI[k][i]]); nn = uni(Modelo._normal(q)); q, nn = (q, nn) if np.dot(nn, FR) > 0 else (q[::-1], -nn); m.cara(q, nn, BOCA*(1 + .12*math.sin(i*2.1 + k))*(1, .85, .7)[k], 'Pelo')
    # labio de arriba: grueso al medio y con comisuras marcadas
    P = [piel(m, x, boca(x) + .030*math.sqrt(max(0, 1 - (x/(AN*1.12))**2)) + .004) for x in np.linspace(-AN*1.10, AN*1.10, 15)]
    m.tubo([p + n*.006 for p, n in P], [.010, .015, .018, .0205, .022, .023, .023, .022, .023, .023, .022, .0205, .018, .015, .010], lambda u, k, c, n: mz(C2, C1, min(1, max(0, .5 + .6*float(np.dot(n, UP))))), n=7, jit=.02)
    for s in (1, -1): p, n = piel(m, s*AN*1.13, boca(s*AN) + .006); m.gema(p + n*.004, uni(n + X*s*.3), .017, .010, C2, 'Pelo', n=7, h2=.006)          # hoyuelos
    # protector bucal
    m.pieza('Protector', L(0, -.09, .20), 'Carne'); xs = np.linspace(-.118, .118, 13); SE = []
    for x in xs:
        f = math.sqrt(max(.05, 1 - (x/.128)**2)); p, n = piel(m, x, boca(x) + .002*f); S = X; al = .0245*f**.5; SE.append(np.array([p + UP*al + n*.002, p + UP*al*.72 + n*.017, p - UP*al*.10 + n*.020, p - UP*al*.80 + n*.016, p - UP*al + n*.002]))
    m.loft(SE, lambda u, k, c, n: mz(Q1, S2, .12) if k == 2 else BLANCO, 'Nuez', jit=.015, jit_p=0)
    for x in (-.080, -.050, -.018, .018, .050, .080): p, n = piel(m, x, boca(x)); m.tubo([p + UP*.017 + n*.0185, p + n*.0208, p - UP*.004 + n*.0208], [.0010, .0014, .0010], mz(W2, S3, .35), n=4, jit=0, jit_p=0)
    # mandíbula: mentón de peso pesado, partido, con barba de tres días
    m.pieza('Mandibula', L(0, -.075, .08), 'Cuerpo'); Q = []; xs = np.linspace(-.178, .178, 13)
    for x in xs:
        t = abs(x)/.178; p, n = piel(m, x, -.176 + .082*t**2.4); r = 1 - .62*t**2.2; c = p + n*(.012*r) - UP*.004; T = uni(np.cross(UP, n)); T = T if T[0] > 0 else -T
        Q.append(np.array([c + (UP*math.sin(a)*.050 + n*math.cos(a)*.046)*r*(1.0 if math.sin(a) < 0 else .92) for a in (TAU*(k + .5)/10 for k in range(10))]))
    m.loft(Q, lambda u, k, c, n: C1 if float(np.dot(n, UP)) > .72 else mz(C2, C1, min(1, max(0, .62 + .55*float(np.dot(n, UP)) + .25*float(np.dot(n, FR))))), jit=.02)
    for x, h, La in ((0, -.176, 1), ): P = [m.pegar(['Mandibula'], [L(x, h + dy, .8)], [-FR], 1.2)[0] for dy in (.022, .006, -.012, -.026)]; m.trazo([q for q in P if q], .0032, .0010, C3, 'Pelo', perfil=lambda u: math.sin(math.pi*(.12 + .76*u)))
    for i, (x, h) in enumerate(((-.098, -.160), (-.070, -.182), (-.050, -.160), (-.032, -.190), (.036, -.188), (.054, -.162), (.076, -.184), (.100, -.158), (-.086, -.200), (.090, -.204), (-.118, -.146), (.120, -.142))):
        q = m.pegar(['Mandibula'], [L(x, h, .8)], [-FR], 1.2)[0]; m.gema(q[0], q[1], .0036, .0010, mz(C3, O4, .55), 'Pelo', n=5, h2=.002)
    for x, w, al in ((-.074, .015, .026), (-.040, .015, .022), (.066, .016, .027)): q = piel(m, x, -.118); m.caja(q[0] + q[1]*.012, X, UP, q[1], (w, al*.5, .008), BLANCO, 'Nuez', b=.35)          # dientes de abajo: falta uno
    m.en('Carne')
    for an_, z in ((32, .0), (-52, .005)):
        a = math.radians(an_); P = [piel(m, .252 + math.cos(a)*t, -.052 + math.sin(a)*t) for t in np.linspace(-.046, .046, 7)]; cinta(m, [(p + n*(.004 + z), n) for p, n in P], .0150, .0045, lambda u, k, q, nn: CURITA2 if .34 < u < .66 else CURITA)
    m.pieza('Lengua', L(.060, -.115, .27), 'Mandibula', escala=.002); d = uni(FR*.8 - UP*.75 + X*.25); S, N = marco(d, UP); c = L(.060, -.112, .285); m.loft([ovalo(c + d*y, S, N, w, .0085, n=8, p=2.1) for y, w in ((-.02, .024), (.018, .027), (.044, .025), (.058, .013))], LENGUA, jit=.03)

# ------------------------------------------------------------------------------ ojos en la punta de dos antenas; uno, en tinta
RO, ALTO = .0900, 1.10
ANGULO = dict(arriba=30.0, abajo=-52.0)
def ojos(m):
    m.ojo = {}
    for l, s in (('D', 1), ('I', -1)):
        b = L(s*.176, .050, .234); c = V(s*.200, .826, .188); mi = mz(b, c, .46) + V(s*.010, 0, .010); tinta = l == 'D'
        m.en('Caparazon'); q = m.pegar(['Caparazon'], [b + UP*.3], [-UP], .6)[0]; S, N = marco(UP, Z)          # cuenca: anillo de conchitas
        m.tubo([q[0] + (S*math.cos(a)*.050 + N*math.sin(a)*.046) + UP*(-.002 - .02*math.sin(a)) for a in np.linspace(0, TAU, 13)], [.0125]*13, lambda u, k, x, n: O2 if int(u*12) % 2 else O1, n=5, tapas=(False, False), jit=.02)
        # antena en dos tramos, con anillos
        an = lambda p, d, r, n=9: ovalo(p, *marco(d, Z), r, r, n=n, p=2.1); d1, d2 = uni(mi - b), uni(c - mi); tono = lambda u, k, x, n: mz(O2, O1, .35 + .5*max(0, n[2]))
        m.pieza('Tallo' + l, b, 'Cuerpo'); m.loft([an(b - d1*.03, d1, .046), an(mz(b, mi, .35), d1, .042), an(mz(b, mi, .8), d1, .038), an(mi + d2*.012, d2, .036)], tono); m.loft([an(mz(b, mi, .50), d1, .041), an(mz(b, mi, .58), d1, .046), an(mz(b, mi, .72), d1, .045), an(mz(b, mi, .80), d1, .039)], [O1, O0], jit=.03)
        m.pieza('Tallo2' + l, mi, 'Tallo' + l); m.loft([an(mi - d2*.012, d2, .036), an(mz(mi, c, .3), d2, .036), an(mz(mi, c, .7), d2, .046)], tono); m.loft([an(mz(mi, c, .16), d2, .037), an(mz(mi, c, .24), d2, .043), an(mz(mi, c, .38), d2, .043), an(mz(mi, c, .46), d2, .038)], [O1, O0], jit=.03)
        # ojo: esfera, dos párpados que giran sobre ella y las caras de repuesto
        e = uni(V(s*.20, .02, 1)); S, N = marco(e, Y); m.ojo[l] = dict(S=S, N=N, e=e, s=s, c=c)
        dirp = lambda a, g: e*math.cos(math.radians(a)) + (S*math.cos(g) + N*math.sin(g))*math.sin(math.radians(a))
        def casquete(aa, r, col, cierra=True, n=16, mat='Pelo'):
            Q = [np.array([c + dirp(a, TAU*(k + .5)/n)*r for k in range(n)]) for a in aa]; m.loft(Q, col, mat, tapas=(False, cierra), jit=.01, jit_p=0)
        def pinta(u, k, x, n_):
            a = math.degrees(math.acos(min(1, max(-1, float(np.dot(uni(x - c), e)))))); y = float(np.dot(uni(x - c), N))
            if a > 37.4: b_ = BLANCO*(.80 + .20*min(1, max(0, .7 - 1.6*y))); return mz(b_, rgb('#ff9d8a'), .42*max(0, min(1, (a - 58)/30))) if tinta else b_          # el ojo golpeado, algo inyectado
            return I3 if a > 31.5 else mz(I1, I0, min(1, max(0, -y*2.6))) if y < 0 else mz(I1, I2, min(1, y*2.9))
        m.pieza('Ojo' + l, c, 'Tallo2' + l)
        for a, b_, r in ((-15, 21, .0180), (16, -15, .0080)): d = uni(e + S*math.tan(math.radians(a)) + N*math.tan(math.radians(b_))); m.gema(c + d*RO*1.010, d, r, .0014, BLANCO, 'Brillo', n=7, h2=.002, arriba=N)
        m.pieza('Globo' + l, c, 'Ojo' + l); casquete((124, 104, 84, 62, 39, 36, 30, 19), RO, pinta)
        m.pieza('Pupila' + l, c + e*RO*1.010, 'Globo' + l); casquete((19.5, 12, 6), RO*1.010, NEGRO)
        c0, c1 = (MORADO2, MORADO) if tinta else (O2, O1)
        def tapa(r, lado, col, n=11):
            pt = lambda th, ph: c + (S*math.cos(th) + (e*math.cos(ph) + N*math.sin(ph))*math.sin(th))*r; TH = np.radians(np.linspace(5, 175, n)); PH = np.radians((0, 21, 42, 63, 86, 116, 150, 176))*lado
            for i in range(n - 1):
                for j in range(len(PH) - 1):
                    q = np.array([pt(TH[i], PH[j]), pt(TH[i + 1], PH[j]), pt(TH[i + 1], PH[j + 1]), pt(TH[i], PH[j + 1])]); n_ = uni(Modelo._normal(q)); f = uni(q.mean(0) - c)
                    if np.dot(n_, f) < 0: q, n_ = q[::-1], -n_
                    m.cara(q, n_, np.clip(col(j, i)*(1 + m.az.uniform(-.03, .03)), 0, 1), 'Pelo')
            return pt
        m.pieza('Parpado' + l, c, 'Ojo' + l); pt = tapa(RO*1.076, 1, lambda j, i: mz(c0, c1, min(1, .25 + .2*j)) if not tinta or j < 4 else mz(c1, O1, min(1, .35*(j - 3))))
        th = np.radians(np.linspace(8, 172, 11) if s > 0 else np.linspace(172, 8, 11)); m.tubo([pt(a, .02) + uni(pt(a, 0) - c)*.0026 for a in th], [.0100, .0096, .0094, .0092, .0090, .0088, .0084, .0080, .0074, .0064, .0030], OJO, n=5, jit=0, jit_p=0)
        m.pieza('Bajo' + l, c, 'Ojo' + l); tapa(RO*1.070, -1, lambda j, i: mz(c1, C2 if not tinta else O1, .35 if j else (.60 if not tinta else .15)))
        m.pieza('Mareo' + l, c + e*RO, 'Ojo' + l, escala=.002); casquete((60, 48, 34, 20, 8), RO*1.034, BLANCO); m.tubo([c + dirp(3 + 34*u, TAU*2.4*u)*RO*1.040 for u in np.linspace(0, 1, 26)], [.0024 + .0042*u for u in np.linspace(0, 1, 26)], I3, n=4, jit=0, jit_p=0)
        m.pieza('Risa' + l, c + e*RO*1.05, 'Ojo' + l, escala=.002); m.tubo([c + dirp(math.degrees(math.atan2(math.hypot(x, y), 1)), math.atan2(y, x))*RO*1.112 for x, y in ((.66*math.cos(a), -.26 + .66*math.sin(a)) for a in np.linspace(.10, math.pi - .10, 11))], [.0050, .0094, .0112, .0120, .0126, .0128, .0126, .0120, .0112, .0094, .0050], OJO, n=5, jit=0, jit_p=0)
        m.pieza('Equis' + l, c + e*RO*1.09, 'Ojo' + l, escala=.002)
        for a in (45, 135): d = S*math.cos(math.radians(a)) + N*math.sin(math.radians(a)); m.caja(c + e*(RO*1.125), d, np.cross(e, d), e, (.049, .0105, .0072), OJO, b=.3)
        # ceja: tupida, de tres mechones; flota pegada a lo alto del ojo
        nc = uni(e*.84 + N*.54); b2 = c + N*(RO*ALTO*1.02) + e*(RO*.66); lad = uni(S*s - nc*np.dot(S*s, nc)); alt = uni(np.cross(nc, lad)); alt = alt*(1 if alt[1] > 0 else -1); m.pieza('Ceja' + l, b2, 'Ojo' + l); m.ojo[l].update(ceja=nc, alt=alt)
        for dx, dy, La, w, tn in ((-.074, .000, .150, .0245, 0), (-.066, -.010, .128, .0190, .55)): m.mechon(b2 + lad*dx + alt*dy + nc*(.002 + .006*tn), uni(lad + alt*.10), La, w, .026, mz(S4, S3, tn), mz(S4, S3, .55 + .4*tn), arriba=nc, dobla=-alt*.30 - nc*.30, perfil=((0, .52), (.14, .88), (.42, 1.0), (.74, .82), (.92, .48), (1, .16)), jit_p=.03)

# ------------------------------------------------------------------------------ brazos, pinzas y guantes vivos
#        hombro                    codo                    muñeca                  eje del guante         hacia dónde mira
BRAZO = dict(D=(L(.366, -.068, .150), V(.575, .300, .262), V(.496, .414, .425), uni(V(.12, .93, .33)), V(.10, 0, 1)),
             I=(L(-.366, -.068, .150), V(-.565, .290, .215), V(-.452, .392, .372), uni(V(-.15, .94, .28)), V(-.04, 0, 1)))
GUANTE = [(0, .058), (.012, .090), (.045, .122), (.090, .146), (.140, .155), (.186, .147), (.221, .123), (.243, .090)]

def brazos(m):
    m.guante = {}
    for l, s in (('D', 1), ('I', -1)):
        hom, cod, mun, a, mira = BRAZO[l]; m.pieza('Brazo' + l, hom, 'Cuerpo')
        m.hueso(hom, cod, [(-.34, .034, .036, .036), (-.14, .052, .054, .052), (.12, .056, .062, .052), (.42, .062, .076, .054), (.70, .054, .062, .050), (1.0, .046, .048, .046), (1.16, .032, .032, .032)], lambda u, k, c, n: mz(O3, O1, min(1, max(0, .55 + .5*n[1] + .2*n[2]))), n=11, p=2.2)
        d = uni(cod - hom); S, N = marco(d, Y)
        for t, r in ((.90, .054), (.98, .058), (1.06, .050)): m.loft([ovalo(mz(hom, cod, t + q), S, N, r*k, r*k, n=11, p=2.1) for q, k in ((-.045, .86), (0, 1.0), (.045, .86))], O0 if t == .98 else B1, jit=.03)          # coyuntura
        for t, g_ in ((.16, .5), (.34, -.35), (.46, .75), (.62, .15)): o = uni(N*math.cos(g_) + S*math.sin(g_)*s); c = m.pegar(['Brazo' + l], [mz(hom, cod, t) + o*.3], [-o], .5)[0]; m.gema(c[0], c[1], .0105, .0075, O0, 'Pelo', n=6, h2=.004)
        m.pieza('Antebrazo' + l, cod, 'Brazo' + l); d = uni(mun - cod); S, N = marco(d, Z)
        m.hueso(cod, mun, [(-.20, .034, .036, .036), (.02, .050, .052, .050), (.30, .064, .066, .062), (.58, .062, .064, .060), (.86, .048, .050, .048), (1.02, .040, .042, .040)], lambda u, k, c, n: mz(O3, O1, min(1, max(0, .5 + .5*n[1] + .35*n[2]))), n=11, p=2.2)
        m.mechon(mz(cod, mun, .10) - uni(V(-s*1, 0, .2))*.044, uni(V(s, .35, -.35)), .070, .026, .022, O2, C0, arriba=Y, perfil=((0, 1), (.45, .7), (1, .08)), quilla=.8)          # púa del codo
        for t0 in (.62, .76, .90): m.loft([ovalo(mz(cod, mun, t0 + q), S, N, r, r, n=11, p=2.1) for q, r in ((-.085, .056), (-.06, .0655 - .012*(t0 - .6)*2), (.06, .0645 - .014*(t0 - .6)*2), (.085, .054))], lambda u, k, c, n, t0=t0: mz(W0, W1, .8*((k + int(t0*50)) % 2)), jit=.04)          # vendas
        if s < 0: m.mechon(mz(cod, mun, .70) - N*.052 + S*.02, uni(-Y - N*.4), .095, .016, .004, W1, W0, arriba=N, dobla=V(.1, -.1, -.3), perfil=((0, .9), (.8, 1.1), (1, .7)))
        # ---- pinza: abraza la anémona por abajo
        m.pieza('Pinza' + l, mun, 'Antebrazo' + l); f = uni(np.asarray(mira, float) - a*np.dot(mira, a)); la = uni(np.cross(a, f)); la = la*(1 if la[0]*s > 0 else -1); b = mun + a*.062          # la: hacia afuera del cuerpo
        m.loft([ovalo(mun + a*y, la, f, r, r*.88, n=11, p=2.2) for y, r in ((-.030, .030), (-.008, .056), (.030, .078), (.062, .074), (.076, .050))], lambda u, k, c, n: mz(O3, O1, min(1, max(0, .45 + .5*n[1] + .5*n[2]))))
        for o, k_, ab in ((uni(la + f*.10), 1.0, .030), (uni(-la*.80 - f*.62), .92, .030)):          # dos dedos con la punta clara, como en los cangrejos de verdad
            P = [mun + a*.030 + o*.042, mun + a*.062 + o*.112, b + a*.050 + o*.150, b + a*(.105*k_) + o*.172, b + a*(.150*k_) + o*.150]
            m.tubo(P, [.034, .038, .034, .025, .004], lambda u, k, c, n: C0 if u > .72 else (O0 if u > .50 else mz(O2, O1, .5 + .5*n[1])), n=7, arriba=a)
            for q, r in ((.30, .012), (.46, .010)): c = mz(P[1], P[3], q) + o*.032; m.gema(c, o, r, .010, O0, 'Pelo', n=5)
        anemona(m, l, s, b, a, f, la)

def anemona(m, l, s, b, a, f, la):
    """El guante: una anémona cerrada, redonda y brillante, con su cara, un collar de perlitas azules y el pulgar, que es una cría que le brota."""
    g = 'Guante' + l; m.pieza(g, b, 'Pinza' + l); m.guante[l] = dict(b=b, a=a, f=f, la=la); an = lambda t, r: ovalo(b + a*t, la, f, r, r*.95, n=18, p=2.12)
    m.loft([an(t, r) for t, r in GUANTE], lambda u, k, c, n: mz(mz(mz(G3, G2, min(1, u*3.2)), G1, min(1, max(0, u*1.9 - .25))), G0, (.34 if k % 3 == 0 else 0) + .35*max(0, float(np.dot(n, uni(V(-.4, .75, .5)))))**2), 'Nuez', jit=.03)
    for i in range(3): m.loft([ovalo(b + a*(.004 + .0165*i + q), la, f, r + .0045*i, (r + .0045*i)*.95, n=14, p=2.1) for q, r in ((-.0085, .082), (-.004, .0945), (.004, .0945), (.0085, .082))], S_1 if i % 2 else S_0, jit=.06)          # soga que lo amarra
    for i in range(14): t = TAU*(i + .5)/14; o = la*math.cos(t) + f*math.sin(t); m.gema(b + a*.233 + o*.106, uni(o + a*.55), .0145, .0095, mz(Q1, Q0, .35 + .4*(i % 2)), 'Nuez', n=6, h2=.008)          # perlitas azules
    m.pieza('Corona' + l, b + a*.236, g); m.loft([ovalo(b + a*t, la, f, r, r*.95, n=14, p=2.1) for t, r in ((.236, .092), (.250, .084), (.254, .050), (.246, .020))], [G2, T2, G3], tapas=(False, True), jit=.04)
    def tent(o, r0, ab, La, r, tono): p = b + a*.244 + o*r0; P = [p - a*.010, p + (a*.80 + o*ab*.35)*La*.34, p + (a*.86 + o*ab)*La*.70, p + (a*(1.02 - .25*ab) + o*ab*1.25)*La]; m.tubo(P, [r*1.05, r, r*.80, r*.72], [mz(T2, G1, .35), T2, mz(T2, T1, tono), T1], n=6, arriba=o, jit=.03); e = uni(P[-1] - P[-2]); m.gema(P[-1] + e*r*.25, e, r*.98, r*.95, T0, 'Pelo', n=6, h2=r*.8)
    for i in range(6): t = TAU*(i + .25)/6; tent(la*math.cos(t) + f*math.sin(t), .034, .34, .100 + .014*(i % 2), .0165, .7)
    for q in range(4):          # los de afuera van en cuatro grupos: cada uno se sacude por su cuenta
        m.pieza(f'Tent{l}{q}', b + a*.244 + (la*math.cos(TAU*(q + .5)/4) + f*math.sin(TAU*(q + .5)/4))*.06, 'Corona' + l)
        for i in range(3): t = TAU*(q + (i + .5)/3)/4; tent(la*math.cos(t) + f*math.sin(t), .070, .95, .086 + .012*((i + q) % 2), .0170, .35)
    # ---- pulgar: una cría que le está brotando, dormida
    o = uni(-la*.86 + f*.50); p0 = b + a*.070 + o*.120; P = [p0 - o*.030, p0 + o*.030 + a*.012, p0 + o*.052 + a*.048, p0 + o*.050 + a*.088]; m.pieza('Pulgar' + l, p0, g)
    m.tubo(P, [.034, .044, .045, .034], lambda u, k, c, n: mz(mz(G2, G1, .5 + .5*u), G0, .30*(k % 2)), 'Nuez', n=9, arriba=a, jit=.03); q = P[-1]
    for i in range(6): t = TAU*i/6; v = la*math.cos(t) + f*math.sin(t); m.tubo([q + v*.018, q + v*.028 + a*.020, q + v*.036 + a*.032], [.0085, .0080, .0070], [T2, T1, T0], n=5, jit=0)
    d = uni(o*.30 + f*.95); c = mz(P[1], P[2], .7)
    for t in (1, -1): z = uni(np.cross(a, d)); w = c + d*.0465 + z*t*.0160 + a*.008; m.tubo([w - z*.0075 + a*.0020, w - a*.0025, w + z*.0075 + a*.0020], [.0018, .0030, .0018], OJO, n=4, jit=0, jit_p=0)
    # ---- caras: Zurda (D) es la brava; Diestra (I), la buenaza
    pt = lambda x, y: m.pegar([g], [b + a*(.128 + y) + la*x*s + f*.5], [-f], .8)[0]          # x siempre hacia afuera
    def boton(x, y, r, h, col, ap=1.0, mt='Pelo', n=9, dz=.0006): q = pt(x, y); m.gema(q[0] + q[1]*dz, q[1], r, h, col, mt, n=n, h2=.003, arriba=a, aplana=ap)
    raya = lambda P, w=.0052, col=OJO, z=.0060: m.trazo([(lambda q: (q[0] + q[1]*z, q[1]))(pt(x, y)) for x, y in P], w, .0024, col, 'Pelo', perfil=lambda u: .55 + .45*math.sin(math.pi*u))
    ojo = lambda x, y, r=.0245, pu=.0115, dx=0, dy=0, ap=1.12: (boton(x, y, r, .0050, BLANCO, ap, n=10), boton(x + dx, y + dy, pu, .0026, NEGRO, 1.15, n=8, dz=.0056), boton(x + dx - .004, y + dy + .005, pu*.36, .0014, BLANCO, 1.0, 'Brillo', 5, .0090))
    X2 = .046
    m.pieza(f'Cara{l}A', b + a*.128 + f*.12, g)          # la de siempre
    if l == 'D':
        for t in (1, -1): ojo(t*X2, .016, dx=-t*.004, dy=-.003); raya(((t*(X2 + .028), .056), (t*X2, .044), (t*(X2 - .030), .029)), .0090, OJO, .0085)          # ceño
        q = [(-.044, -.022), (-.026, -.014), (0, -.012), (.026, -.014), (.044, -.022), (.034, -.046), (0, -.052), (-.034, -.046)]; Pq = [pt(x, y) for x, y in q]; c = np.mean([p for p, n in Pq], 0) + f*.0085; [(lambda T_: (lambda nn: m.cara(T_ if np.dot(nn, f) > 0 else T_[::-1], nn*np.sign(np.dot(nn, f)), BLANCO, 'Pelo'))(uni(Modelo._normal(T_))))(np.array([Pq[i][0] + Pq[i][1]*.0050, Pq[(i + 1) % 8][0] + Pq[(i + 1) % 8][1]*.0050, c])) for i in range(8)]          # dientes apretados
        raya([(x, y) for x, y in q + q[:1]], .0042, z=.0085); raya(((-.040, -.033), (-.013, -.032), (.013, -.032), (.040, -.033)), .0026, z=.0125); [raya(((x, -.015), (x, -.049)), .0024, z=.0125) for x in (-.020, 0, .020)]
    else:
        for t in (1, -1): ojo(t*X2, .012, .0225, .0145, dx=-t*.002); raya(((t*(X2 + .024), .046), (t*X2, .054), (t*(X2 - .022), .050)), .0056, OJO, .0080); boton(t*(X2 + .030), -.018, .0130, .0016, T2, .62, n=8)
        raya(((-.030, -.018), (-.017, -.031), (0, -.036), (.017, -.031), (.030, -.018)), .0050)
    m.pieza(f'Cara{l}B', b + a*.128 + f*.12, g, escala=.002)          # pegando: ojos cerrados con fuerza y boca abierta
    for t in (1, -1): raya(((t*(X2 + .022), .034), (t*(X2 - .012), .016)), .0068); raya(((t*(X2 - .012), .016), (t*(X2 + .022), -.002)), .0068)
    boton(0, -.034, .0260, .0030, BOCA, .82, n=10); boton(0, -.044, .0130, .0018, LENGUA, .6, n=8, dz=.0036)
    m.pieza(f'Cara{l}C', b + a*.128 + f*.12, g, escala=.002)          # viendo estrellas
    for t in (1, -1): raya(((t*X2 - .016, .032), (t*X2 + .016, .000)), .0062); raya(((t*X2 - .016, .000), (t*X2 + .016, .032)), .0062)
    raya(((-.034, -.030), (-.018, -.022), (-.002, -.032), (.016, -.022), (.034, -.032)), .0050)
    m.pieza(f'Cara{l}D', b + a*.128 + f*.12, g, escala=.002)          # contenta o dormida
    for t in (1, -1): raya(((t*(X2 + .018), .010), (t*X2 + t*.008, .024), (t*X2 - t*.008, .024), (t*(X2 - .018), .010)), .0066); boton(t*(X2 + .030), -.018, .0130, .0016, T2, .62, n=8)
    boton(0, -.026, .0190, .0026, BOCA, .75, n=9); boton(0, -.033, .0100, .0016, LENGUA, .55, n=7, dz=.0032)

# ------------------------------------------------------------------------------ ocho patas, ocho botines
#         cadera (h, d)   rodilla alto   pie (x, z)   hacia dónde apunta
PATAS = [((-.128, .170), .400, (.420, .350), 24), ((-.140, .060), .432, (.615, .165), 60), ((-.146, -.055), .428, (.630, -.090), 100), ((-.140, -.165), .392, (.470, -.335), 142)]
def patas(m):
    m.pie = {}
    for l, s in (('D', 1), ('I', -1)):
        for i, ((h, d), yr, (px, pz), ang) in enumerate(PATAS):
            n = f'{l}{i}'; cad = L(s*.318, h, d); pie = V(s*px, 0, pz); tob = pie + Y*.112; rod = V(cad[0] + (pie[0] - cad[0])*.70, yr, cad[2] + (pie[2] - cad[2])*.70); r = V(s*math.sin(math.radians(ang)), 0, math.cos(math.radians(ang))); m.pie[n] = dict(cad=cad, rod=rod, tob=tob, pie=pie, r=r, ang=s*ang)
            m.pieza('Muslo' + n, cad, 'Cuerpo'); tono = lambda u, k, c, q: mz(O3, O1, min(1, max(0, .52 + .55*q[1])))
            m.hueso(cad, rod, [(-.22, .030, .034, .034), (.05, .042, .050, .046), (.42, .046, .056, .050), (.80, .040, .046, .042), (1.04, .034, .038, .036), (1.14, .022, .024, .022)], tono, n=9, p=2.2, lado=np.cross(uni(rod - cad), Y))
            dr = uni(rod - cad); S, N = marco(dr, Y); m.loft([ovalo(mz(cad, rod, .90 + q), S, N, w, w*1.12, n=9, p=2.1) for q, w in ((-.075, .038), (-.04, .0465), (.04, .0460), (.075, .036))], [B1, O0], jit=.03)
            for t, g_ in ((.24, .3), (.50, -.4), (.66, .5)): o = uni(N*math.cos(g_) + S*math.sin(g_)); c = m.pegar(['Muslo' + n], [mz(cad, rod, t) + o*.3], [-o], .5)[0]; m.gema(c[0], c[1], .0085, .0060, O0, 'Pelo', n=5, h2=.003)
            m.pieza('Canilla' + n, rod, 'Muslo' + n); m.hueso(rod, tob, [(-.10, .026, .028, .028), (.06, .036, .038, .036), (.32, .035, .037, .035), (.70, .026, .027, .026), (1.05, .021, .021, .021)], [O1, O2, O3], n=8, p=2.2, lado=np.cross(uni(tob - rod), r))
            for t in (.24, .44): c = mz(rod, tob, t); o = uni(r*.9 + Y*.3); m.gema(c + o*.034, o, .0085, .012, C1, 'Pelo', n=5)          # púas chicas
            m.pieza('Bota' + n, tob, 'Canilla' + n); (bota if n == 'I1' else botin)(m, pie, r)

def _suela(m, pie, f, S, col, mas=.005, alto=.017, k=1.0):
    P = [(-.050, .018), (-.040, .033), (-.005, .040), (.040, .046), (.074, .043), (.096, .024)]; q = lambda y, e: np.array([pie + f*z*k + S*(w + e)*k + Y*y for z, w in P] + [pie + f*z*k - S*(w + e)*k + Y*y for z, w in P[::-1]]); m.loft([q(.0, mas*.4), q(.004, mas), q(alto, mas)], col, jit=.06)

def botin(m, pie, f):
    """Botín de lona con puntera de goma, suela de corcho y cordones rojos."""
    S = np.cross(Y, f); _suela(m, pie, f, S, [K1, K0]); k = (0, 1, 2)
    m.loft([ovalo(pie + f*z + Y*(.012 + al*.5), S, Y, w, al*.5, n=9, p=2.5) for z, w, al in ((-.049, .020, .040), (-.038, .034, .064), (-.004, .039, .072), (.034, .043, .058), (.066, .043, .042), (.090, .028, .028))], lambda u, k, c, n: W2 if u > .72 else mz(W1, W0, min(1, max(0, .4 + .7*n[1]))), jit=.03)
    m.loft([ovalo(pie - f*.010 + Y*y, S, f, w, w*1.08, n=9, p=2.2) for y, w in ((.040, .036), (.070, .0375), (.100, .040), (.124, .0425), (.128, .0425), (.130, .036))], lambda u, k, c, n: ROJO if .55 < u < .78 else mz(W1, W0, min(1, max(0, .45 + .5*n[1] + .25*n[2]))), jit=.03)
    for i in range(3): y = .056 + .017*i; o = pie + f*(.0375 - .0015*i - (.003 if i else .0)) + Y*(y + .006*(i == 0)); m.tubo([o - S*.024 - f*.010 + Y*.006, o + f*.004, o + S*.024 - f*.010 - Y*.006], [.0042, .0054, .0042], ROJO2 if i % 2 else ROJO, n=4, jit=0)
    c = pie + f*.0375 + Y*.108
    for t in (1, -1): m.mechon(c, uni(S*t + f*.5 - Y*.25), .030, .0085, .0045, ROJO, ROJO2, arriba=f, dobla=-Y*.35, perfil=((0, .3), (.5, 1.0), (1, .3)), jit_p=.03)          # moñito

def bota(m, pie, f):
    """La que no hace juego: una bota de pescador amarilla, con parche."""
    S = np.cross(Y, f); _suela(m, pie, f, S, [K2, mz(K2, NEGRO, .4)], .007, .020, 1.06)
    m.loft([ovalo(pie + f*z*1.06 + Y*(.014 + al*.5), S, Y, w*1.10, al*.5, n=9, p=2.5) for z, w, al in ((-.049, .022, .044), (-.038, .036, .070), (-.004, .041, .078), (.034, .045, .064), (.066, .045, .048), (.090, .030, .032))], lambda u, k, c, n: mz(A2, A0, min(1, max(0, .45 + .6*n[1]))), 'Nuez', jit=.02)
    m.loft([ovalo(pie - f*.010 + Y*y, S, f, w, w*1.06, n=9, p=2.2) for y, w in ((.040, .040), (.080, .0415), (.118, .0455), (.146, .050), (.147, .055), (.160, .055), (.161, .044))], lambda u, k, c, n: A2 if u > .62 else mz(A1, A0, min(1, max(0, .4 + .5*n[1] + .3*n[2]))), 'Nuez', jit=.02)
    c = pie - f*.010 + S*.0445 + Y*.092; m.caja(c, f, Y, S, (.017, .015, .0030), mz(Q1, S2, .3), b=.4); [m.caja(c + f*x + Y*y + S*.003, f if x == 0 else Y, Y if x == 0 else f, S, (.0045, .0014, .0014), W0, b=.2, jit=0) for x, y in ((0, .0155), (0, -.0155), (.0175, 0), (-.0175, 0))]

# ------------------------------------------------------------------------------ pantalón de raso y cinturón de campeón
def _aro(m, y, n, fuera=0.0, z0=.02):
    """Contorno de la panza a la altura y (función del ángulo, 0 = adelante): [(punto, normal)]."""
    O, D = [], []
    for i in range(n): a = TAU*i/n; d = V(math.sin(a), 0, math.cos(a)); O.append(V(0, y(a), z0) + d*.9); D.append(-d)
    return [(p + nn*fuera, nn) for p, nn in m.pegar(['Carne'], O, D, 1.4)]
TALLE = lambda a: .312 + .026*math.cos(a)

def pantalon(m):
    n = 28; m.pieza('Calzon', L(0, -.18, 0), 'Cuerpo'); A = [_aro(m, (lambda a, dy=dy: TALLE(a) - dy), n, fu) for dy, fu in ((-.004, .006), (0, .013), (.026, .015), (.052, .013))]
    fondo = V(0, .196, .070); A = [np.array([p for p, _ in q]) for q in A] + [np.array([mz(p, fondo + (p - fondo)*V(1, .15, 1), .45) for p, _ in A[-1]]), np.array([mz(p, fondo, .86) for p, _ in A[-1]])]
    m.loft(A, lambda u, k, c, nn: mz(N1, N0, .55*max(0, nn[1] + .3)) if k % 7 else A1, 'Nuez', jit=.04)
    # elástico: banda clara con costuras
    P = _aro(m, TALLE, 40, .016); P = P + P[:1]; cinta(m, P, .0205, .0075, lambda u, k, c, nn: W0 if k == 1 else W1, tapas=(False, False))
    for i in range(0, 40): p, nn = P[i]; q = P[i + 1][0]; d = uni(q - p); c = (p + q)/2 + nn*.0082; m.caja(c, d, uni(np.cross(nn, d)), nn, (.0022, .0160, .0012), mz(W2, S2, .35), b=.2, jit=0)
    # faldones con ribete dorado: adelante y atrás
    for nm, a0, ab, La, fl in (('FaldaF', 0, .46, .150, .32), ('FaldaB', math.pi, .56, .165, .40)):
        Q = [_aro(m, TALLE, 60, .020)[int(round((a0 + ab*(2*i/6 - 1))/TAU*60)) % 60] for i in range(7)]; cen = Q[3][0]; m.pieza(nm, cen, 'Calzon'); lado = uni(Q[6][0] - Q[0][0]); fr = V(0, 0, 1 if a0 == 0 else -1)
        def pt(i, v): p, nn = Q[i]; x = (i - 3)/3; o = uni(V(nn[0], 0, nn[2])); return p + Y*(-.010 - La*v*(1 - .10*x*x)) + (o*fl*.55 + lado*x*.16)*La*v + o*(.0075*math.sin(i*2.1)*v)
        V_ = (0, .36, .70, .84, 1.0)
        for i in range(6):
            for j in range(4):
                q = np.array([pt(i, V_[j]), pt(i + 1, V_[j]), pt(i + 1, V_[j + 1]), pt(i, V_[j + 1])]); nn = uni(Modelo._normal(q)); q, nn = (q, nn) if np.dot(nn, fr) > 0 else (q[::-1], -nn); rib = j == 3 or i in (0, 5); col = mz(A1, A0, .4*((i + j) % 2)) if rib else mz(N1, N0, .35 + .35*((i + j) % 2))
                m.cara(q + nn*.0025, nn, np.clip(col*(1 + m.az.uniform(-.04, .04)), 0, 1), 'Nuez'); m.cara(q[::-1] - nn*.0025, -nn, (A2 if rib else N2), 'Pelo')

def cinturon(m):
    """Soga trenzada con una vieira, su perla y dos conchitas a los lados. Se lo ganó, o eso dice."""
    m.pieza('Cinturon', L(0, -.18, .20), 'Calzon'); n = 56; P = _aro(m, lambda a: TALLE(a) - .006, n, .030)
    for fa, col in ((0, S_0), (.5, S_1)): m.tubo([P[i % n][0] + (Y*math.sin(TAU*(i/n*13 + fa)) + P[i % n][1]*math.cos(TAU*(i/n*13 + fa)))*.0085 for i in range(n + 1)], [.0105]*(n + 1), col, n=5, tapas=(False, False), jit=.05)
    p, nn = _aro(m, lambda a: TALLE(a) - .044, 8, .078)[0]; f = uni(nn + Y*.10); U = uni(Y - f*np.dot(Y, f)); S = np.cross(U, f); m.pieza('Medalla', p, 'Cinturon'); R_ = .106
    m.loft([ovalo(p + f*z - U*.004, S, U, r, r*.94, n=18, p=2) for z, r in ((-.010, .090), (.004, .097), (.010, .088))], [A2, A1, A0], 'Nuez', jit=.03)          # base dorada
    cha = p - U*.072 + f*.010; ab = math.radians(76)
    for i in range(9):          # abanico de la vieira
        a0, a1 = -ab + 2*ab*i/9, -ab + 2*ab*(i + 1)/9; am = (a0 + a1)/2; d = lambda a, r, z: cha + (S*math.sin(a) + U*math.cos(a))*r + f*z; r1 = R_*1.26*(1 - .16*abs(am/ab)**2.2); c0, c1 = rgb('#ffd9c2'), rgb('#ff8f7c')
        for u0, u1 in ((.10, .42), (.42, .76), (.76, 1.0)):
            z = lambda u: .010 + .030*math.sin(math.pi*min(1, .15 + .75*u)); e = lambda u, k: d(a0 if k == 0 else a1 if k == 2 else am, r1*u*(1.0 if k == 1 or u < 1 else .955), z(u)*(.62 if k != 1 else 1.0))
            for k in (0, 1):
                q = np.array([e(u0, k), e(u0, k + 1), e(u1, k + 1), e(u1, k)]); nn_ = uni(Modelo._normal(q)); q, nn_ = (q, nn_) if np.dot(nn_, f) > 0 else (q[::-1], -nn_); m.cara(q, nn_, np.clip(mz(c0, c1, (.25 + .75*(1 - (u0 + u1)/2)) if u0 < .7 else .05)*(1 + m.az.uniform(-.03, .03)), 0, 1), 'Nuez')
    for t in (1, -1): m.caja(cha + S*t*.022 + f*.010 - U*.002, S, U, f, (.020, .012, .008), rgb('#ffb59e'), 'Nuez', b=.4)          # orejas de la charnela
    q = cha + U*.058 + f*.044; m.loft([ovalo(q + f*z, S, U, r, r, n=12, p=2) for z, r in ((-.016, .016), (-.005, .0260), (.007, .0270), (.017, .0200), (.024, .0080))], [rgb('#e8e2ff'), rgb('#fffafc'), BLANCO], 'Nuez', jit=.01, jit_p=0); m.gema(q + f*.0200 + S*-.008 + U*.010, uni(f + U*.5 - S*.4), .0060, .0020, BLANCO, 'Brillo', n=6)          # la perla
    for a in (-.62, .62):          # conchitas de los lados
        i = int(round(a/TAU*n)) % n; p2, n2 = P[i]; m.loft([ovalo(p2 + n2*z, *marco(n2, Y), r, r, n=11, p=2) for z, r in ((.004, .036), (.014, .037), (.022, .024), (.027, .008))], lambda u, k, c, q: mz(Q0, Q1, .25 + .6*(k % 2)), 'Nuez', jit=.03)

# ------------------------------------------------------------------------------ lo que cuenta la espalda
LETRAS = dict(K=((.05, 0, .05, 1), (.05, .45, .85, 1), (.30, .60, .92, 0)), O=((.22, 0, .78, 0), (.78, 0, 1, .28), (1, .28, 1, .72), (1, .72, .78, 1), (.78, 1, .22, 1), (.22, 1, 0, .72), (0, .72, 0, .28), (0, .28, .22, 0)), P=((.35, .05, .65, .05),))
def espalda(m):
    """La tabla donde lleva la cuenta de sus nocauts, la grieta cosida con hilo de pescar, curitas cruzadas y los inquilinos."""
    sup2 = lambda x, d: m.pegar(['Caparazon'], [L(x, .6, d)], [-UP], 1.0)[0]
    q0, n0 = sup2(0, -.165); n0 = uni(n0 + UP*.25); U = uni(UP - n0*np.dot(UP, n0)); U = uni(FR - n0*np.dot(FR, n0)); S = uni(np.cross(U, n0)); g = math.radians(-5); U, S = U*math.cos(g) + S*math.sin(g), S*math.cos(g) - U*math.sin(g)          # S: hacia la derecha del que la mira de atrás
    c = q0 + n0*.030; an, al = .150, .088; m.pieza('Tabla', c + U*al, 'Caparazon')
    for k_, (y0, y1, dx) in enumerate(((-al, -al*.36, .010), (-al*.32, al*.32, -.006), (al*.36, al, .004))):          # tres tablitas de cajón
        ym, hy = (y0 + y1)/2, (y1 - y0)/2; q = lambda x, z, e=0.0: np.array([c + S*(x + dx) + U*(ym + v*(hy - e)) + n0*(z*w_) for v, w_ in ((1, 1), (-1, 1), (-1, -1), (1, -1))]); m.loft([q(-an, .0085, .006), q(-an + .008, .0110), q(-.05, .0115), q(.06, .0110), q(an - .008, .0110), q(an, .0085, .005)], lambda u, k, x, nn, k_=k_: mz(K1, K2, (.15, .45, .30)[k_] + (.25 if k % 2 else 0) + .12*math.sin(u*9 + k_)), jit=.06)
    for x in (-.112, .112):          # travesaños de soga y nudos
        m.tubo([c + S*x + U*y + n0*z for y, z in ((al + .050, -.012), (al + .010, .013), (0, .0165), (-al - .008, .013))], [.0078]*4, [S_0, S_1], n=5); m.gema(c + S*x + U*(al - .012) + n0*.018, n0, .0150, .010, S_0, 'Pelo', n=6)
    P3 = lambda x, y, z=.0195: (c + S*x + U*y + n0*z, n0)
    def raya(x0, y0, x1, y1, g_, col=W0): m.trazo([P3(x0 + (x1 - x0)*t, y0 + (y1 - y0)*t) for t in (0, .5, 1)], g_, .0018, col, 'Pelo', perfil=lambda u: .84 + .16*math.sin(8*u + x0*70))
    x = -.097
    for ch, w in (('K', .058), ('P', .016), ('O', .066), ('P', .016)):
        for a, b, d, e in LETRAS[ch]: raya(x + a*w, .001 + b*.068, x + d*w, .001 + e*.068, .0068 if ch != 'P' else .0085)
        x += w + .015
    x = -.092          # palotes de a cinco: van doce
    for gr in (5, 5, 2):
        for i in range(min(gr, 4)): raya(x + i*.0150, -.068 + .003*(i % 2), x + i*.0150 + .003, -.024 - .003*(i % 3), .0040, C0)
        if gr == 5: raya(x - .010, -.062, x + .056, -.030, .0040, rgb('#ff8f7c'))
        x += .080
    m.en('Caparazon')          # grieta y puntadas, adelante; dos curitas en cruz
    G = [sup2(x, d) for x, d in ((.262, .135), (.290, .104), (.268, .076), (.306, .046), (.284, .016), (.318, -.012), (.300, -.040))]; m.trazo(G, .0105, .0040, NEGRO, 'Pelo', perfil=lambda u: .35 + .65*math.sin(math.pi*u))
    for i in (1, 3, 5): p, nn = G[i]; nn = uni(nn + UP); d = uni(G[6][0] - G[0][0]); t = np.cross(nn, d); m.tubo([p + t*.034 + nn*.004, p + nn*.018, p - t*.034 + nn*.004], [.0050, .0060, .0050], W0, n=5, jit=0)
    for an_, dx in ((38, 0), (-50, .002)):
        a = math.radians(an_); c_ = (-.225, .070); P = [sup2(c_[0] + dx + math.cos(a)*t, c_[1] + math.sin(a)*t) for t in np.linspace(-.084, .084, 9)]; me = uni(sum(nn for _, nn in P)); P = [(p + me*(.010 if an_ > 0 else .016), uni(nn + me)) for p, nn in P]; P = [(P[k][0] if k in (0, 8) else (P[k - 1][0] + P[k][0]*2 + P[k + 1][0])/4, P[k][1]) for k in range(9)]; cinta(m, P, .0250, .0060, lambda u, k, q, nn: CURITA2 if .34 < u < .66 else CURITA)
        for t in (1, 2, 6, 7):
            p, nn = P[t]; d = uni(P[min(8, t + 1)][0] - P[t - 1][0]); w = np.cross(nn, d); [m.gema(p + nn*.0062 + w*k, nn, .0034, .0008, C3, 'Pelo', n=5, h2=.001) for k in (-.012, .012)]
    # percebes de verdad, por el lado derecho de atrás, y un alga enganchada
    for x, d, k in ((.300, -.115, 1.0), (.345, -.060, .74), (.268, -.165, .66), (.352, -.130, .55)):
        p, nn = sup2(x, d); e = uni(nn + Y*.35 + X*.15); A, B = marco(e, Z); cr = lambda y, r, fa=0.0: np.array([p + e*y*k + (A*math.cos(t) + B*math.sin(t))*r*k*(1 + .10*math.cos(6*t + fa)) for t in (TAU*i/12 for i in range(12))]); m.loft([cr(-.012, .056), cr(.016, .050), cr(.046, .034), cr(.058, .027)], lambda u, q, c, n_: mz(rgb('#f4e9f2'), rgb('#c79fc0'), .75*(q % 2) + .2*(1 - u)), jit=.05, tapas=(True, False)); m.loft([cr(.058, .027), cr(.050, .020), cr(.034, .014)], rgb('#4a2a4e'), hueco=True, tapas=(False, True))
        for t in (1, -1): m.mechon(p + e*.036*k + A*t*.006*k, uni(e + A*t*.25), .030*k, .010*k, .008*k, C1, W0, arriba=B, perfil=((0, .8), (.5, 1), (1, .1)))

# ------------------------------------------------------------------------------ el entrenador, en su picoroco
KC = 1.30
def entrenador(m):
    """Un camarón viejo que lo entrena a gritos: gorra de paño, bigotazo, toalla al hombro y un caracol de megáfono. Al lado, la campana."""
    p, nn = m.pegar(['Caparazon'], [V(0, 1.2, .050)], [-Y], 1.2)[0]; b = p - Y*.012; F = uni(V(-.10, 0, 1)); D_ = uni(np.cross(Y, F)); q = lambda x, y, z: b + (D_*x + Y*y + F*z)*KC
    m.pieza('Picoroco', b, 'Caparazon'); cr = lambda y, r, k=.10, fa=0.0: np.array([q(math.cos(t)*r*(1 + k*math.cos(8*t + fa)), y, math.sin(t)*r*(1 + k*math.cos(8*t + fa))) for t in (TAU*i/16 for i in range(16))])
    m.loft([cr(-.034, .112, .13), cr(-.012, .108, .13), (cr(.018, .092, .12)), cr(.044, .076, .10), cr(.052, .072, .09), cr(.055, .064, .08)], lambda u, k, c, n: mz(mz(rgb('#fff4f2'), rgb('#d98fb4'), .92*((k//2) % 2)), rgb('#7d4f9c'), .55*max(0, .62 - u)), jit=.05, tapas=(True, False)); m.loft([cr(.055, .064, .08), cr(.046, .054, .05), cr(.010, .044, .03)], [rgb('#b06a94'), rgb('#3a1838')], hueco=True, tapas=(False, True))
    for t in range(5): g = TAU*(t + .3)/5; w0 = q(math.cos(g)*.076, .040, math.sin(g)*.076); m.gema(w0, uni(D_*math.cos(g) + F*math.sin(g) + Y*.7), .0085*KC, .005*KC, rgb('#fff4f2'), 'Pelo', n=5)
    m.pieza('Camaron', q(0, .055, -.006), 'Picoroco'); A = lambda y, z, r, ap=.92: ovalo(q(0, y, z), D_, uni(F + Y*.12), r*KC, r*ap*KC, n=10, p=2.1)
    for i, (y, z, r) in enumerate(((.034, -.006, .0265), (.056, -.010, .0300), (.080, -.012, .0325), (.104, -.009, .0335))): m.loft([A(y - .006, z, r*.90), A(y, z, r*1.06), A(y + .019, z, r*1.02), A(y + .026, z + .001, r*.88)], lambda u, k, c, n, i=i: mz(P0, C1, .5) if np.dot(n, F) > .72 else (P2 if u > .70 else P1), jit=.03)          # anillos del cuerpo
    ho = {}
    for l, s in (('D', 1), ('I', -1)): ho[l] = q(s*.032, .124, .002)
    # cabeza
    m.pieza('CamCabeza', q(0, .138, -.004), 'Camaron'); f = uni(F + Y*.10); u_ = uni(np.cross(f, D_)); h = q(0, .168, .004); H = lambda x, y, z: h + (D_*x + u_*y + f*z)*KC
    m.loft([ovalo(H(0, dy, z), D_, u_, w*KC, a*KC, b_*KC, n=11, p=2.15) for z, w, a, b_, dy in ((-.046, .014, .014, .014, .002), (-.034, .032, .030, .030, 0), (-.006, .042, .036, .036, 0), (.024, .039, .031, .032, -.002), (.046, .028, .020, .024, -.006), (.060, .014, .010, .013, -.009))], lambda u, k, c, n: mz(P1, P0, .7*max(0, n[1]) + .2) if n[1] > -.3 else mz(P0, C1, .5), jit=.03)
    for s in (1, -1):
        c = H(s*.0225, .012, .0400); m.gema(c, uni(f + D_*s*.30), .0150*KC, .0125*KC, BLANCO, 'Pelo', n=9, h2=.010*KC, arriba=u_, jit=0); m.gema(c + (f*.0100 - D_*s*.001 - u_*.002)*KC, uni(f + D_*s*.1), .0062*KC, .0040*KC, NEGRO, 'Pelo', n=7, arriba=u_); m.gema(c + (f*.0135 - D_*.003 + u_*.002)*KC, f, .0021*KC, .0014*KC, BLANCO, 'Brillo', n=5)
        m.loft([ovalo(c + (f*.0015 + u_*y)*KC, D_, f, r*KC, r*KC, n=9, p=2) for y, r in ((.0010, .0168), (.0080, .0150), (.0140, .0075))], [P2, P1], jit=.02)          # párpado cansado
        for dx, dy, La in ((-.012, .0165, .030), (-.004, .0195, .026)): m.mechon(c + (D_*s*dx + u_*dy + f*.0095)*KC, uni(D_*s + u_*(.10 + 8*(dy - .0165))), La*KC, .0062*KC, .0060*KC, W0, W1, arriba=f, dobla=-u_*.55, perfil=((0, .7), (.4, 1.0), (1, 0)))          # cejas blancas
        for dy, La, w, ca in ((-.0060, .060, .0125, .55), (-.0125, .044, .0105, 1.0)): m.mechon(H(s*.003, dy, .0575), uni(D_*s + f*.30 - u_*.12*ca), La*KC, w*KC, .0100*KC, W1, W0, arriba=uni(f + u_*.35), dobla=-u_*.75*ca - f*.45, perfil=((0, .55), (.35, 1.0), (.72, .62), (1, 0)))          # bigotazo
        m.pieza('Antena' + ('D' if s > 0 else 'I'), H(s*.012, .010, .050), 'CamCabeza'); m.tubo([H(s*x, y, z) for x, y, z in ((.012, .010, .050), (.040, .046, .068), (.078, .090, .056), (.112, .118, .016), (.134, .122, -.030), (.148, .108, -.070))], [.0040*KC, .0036*KC, .0032*KC, .0026*KC, .0020*KC, .0008*KC], [P3, P2, P1], n=5, jit=.03)
    # gorra de paño a cuadros
    g0, g1, g2 = rgb('#7f8f63'), rgb('#5a6a45'), rgb('#39462e'); e = uni(u_ - f*.10 + D_*.10); m.pieza('Gorra', H(0, .030, -.010), 'CamCabeza'); o = H(0, .026, -.008); pa = lambda u, k, c, n: mz(g0, g1, (k % 2)*.9) if int(u*5) % 2 else mz(g1, g2, (k % 2)*.7)
    m.loft([ovalo(o + (e*y + f*dz)*KC, D_, uni(np.cross(D_, e)), w*KC, a*KC, a2*KC, n=14, p=2.15) for y, w, a, a2, dz in ((-.004, .040, .038, .038, 0), (.006, .049, .044, .046, -.001), (.016, .050, .040, .047, -.003), (.025, .037, .026, .037, -.007), (.029, .014, .010, .014, -.010))], pa, jit=.04); vf = uni(np.cross(D_, e)); vf = vf if np.dot(vf, f) > 0 else -vf
    m.loft([np.array([o + (D_*x*w + vf*(.034 + z) + e*(y + .004))*KC for x, y in ((1, .0), (.6, .0030), (-.6, .0030), (-1, .0), (-.6, -.0028), (.6, -.0028))]) for z, w in ((-.010, .036), (.012, .034), (.026, .024), (.033, .012))], [g1, g2], jit=.04); m.gema(o + (e*.031 - f*.010)*KC, e, .0062*KC, .004*KC, g2, 'Pelo', n=6)
    # brazo del megáfono (D) y brazo que sostiene la toalla (I)
    for l, s, cod, man in (('D', 1, (.066, .104, .030), (.052, .140, .074)), ('I', -1, (-.064, .106, .020), (-.046, .078, .062))):
        k, w = q(*cod), q(*man); m.pieza('CamBrazo' + l, ho[l], 'Camaron'); m.tubo([ho[l], mz(ho[l], k, .5) + Y*.004, k], [.0105*KC, .0100*KC, .0085*KC], [P1, P2], n=6); m.pieza('CamMano' + l, k, 'CamBrazo' + l); m.tubo([k, mz(k, w, .6), w], [.0090*KC, .0092*KC, .0100*KC], [P2, P1], n=6); d = uni(w - k)
        for t in (1, -1): v = uni(np.cross(d, F) + D_*.01); m.mechon(w - d*.004, uni(d + v*t*.45), .024*KC, .0080*KC, .0072*KC, P1, P0, arriba=np.cross(d, v), dobla=-v*t*.5, perfil=((0, .8), (.5, 1), (1, .1)))
    w = q(.050, .148, .080); a_ = uni(F*.80 + Y*.26 + D_*.62); m.pieza('Caracola', w, 'CamManoD'); S, N = marco(a_, Y); ch = lambda z, r, ap=1.0: ovalo(w + a_*z*KC, S, N, r*KC, r*ap*KC, n=10, p=2.1)
    m.loft([ch(-.030, .0070), ch(-.012, .0105), ch(-.008, .0140), ch(.010, .0170), ch(.014, .0215), ch(.034, .0270), ch(.050, .0390), ch(.056, .0400)], lambda u, k, c, n: mz(C0, rgb('#f2a27e'), .85*(int(u*7) % 2)), 'Nuez', jit=.03, tapas=(True, False)); m.loft([ch(.056, .0400), ch(.050, .0330), ch(.026, .0190)], [rgb('#ffb7b0'), rgb('#a03a50')], hueco=True, tapas=(False, True))
    for t in range(4): g = TAU*(t + .5)/4; m.gema(w + a_*.020*KC + (S*math.cos(g) + N*math.sin(g))*.0215*KC, S*math.cos(g) + N*math.sin(g), .0055*KC, .008*KC, C0, 'Pelo', n=5)
    m.pieza('Toalla', q(-.036, .134, .000), 'Camaron'); T = [q(*c) for c in ((-.046, .040, -.066), (-.044, .078, -.054), (-.041, .118, -.036), (-.039, .136, -.008), (-.041, .126, .024), (-.047, .100, .042), (-.052, .078, .056), (-.056, .054, .066))]; NT = [uni(V(*v)) for v in ((0, .3, -1), (0, .4, -1), (0, 1, -.7), (0, 1, 0), (0, 1, .7), (0, .5, 1), (0, .4, 1), (0, .4, 1))]; cinta(m, list(zip(T, NT)), .0205*KC, .0052*KC, lambda u, k, c, n: ROJO if .06 < u < .15 or .86 < u < .94 else mz(W1, W0, .8 if n[1] > 0 else .3))
    # campana: una lapa dorada con badajo de perla, colgada de un palito
    a0 = q(-.030, .000, -.076); P = [a0, a0 + V(-.006, .090, -.014), a0 + V(-.010, .190, -.020), a0 + V(-.046, .232, -.022), a0 + V(-.098, .230, -.022)]; m.en('Picoroco'); m.tubo(P, [.0120, .0105, .0095, .0090, .0070], [K2, K1, K0], n=6, jit=.06); c = P[-1] + V(.008, -.006, 0); m.pieza('Campana', c, 'Picoroco'); m.tubo([c + Y*.006, c - Y*.022], [.0030, .0030], S_1, n=4)
    cam = lambda y, r: np.array([c + V(math.cos(t)*r*(1 + .06*math.cos(9*t)), y, math.sin(t)*r*(1 + .06*math.cos(9*t))) for t in (TAU*i/18 for i in range(18))]); m.loft([cam(-.018, .008), cam(-.026, .022), cam(-.048, .036), cam(-.070, .046), cam(-.074, .046)], lambda u, k, x, n: mz(A0, A2, .75*(k % 2)), 'Nuez', jit=.03, tapas=(True, False)); m.loft([cam(-.074, .046), cam(-.066, .040), cam(-.036, .022)], [A2, mz(A2, K2, .6)], 'Nuez', hueco=True, tapas=(False, True)); m.gema(c - Y*.074, Y, .0125, .0120, BLANCO, 'Nuez', n=8, h2=.012)

def cuerda(m):
    """Su cuerda de saltar: un alga enrollada, con mangos de corcho, colgada de una púa."""
    p = contorno(-9, .505, .33, .33, .018); m.pieza('Cuerda', p, 'Cuerpo'); c = p + V(.004, -.092, -.004); ej = uni(V(1, .10, -.25)); A = uni(np.cross(Y, ej)); B = np.cross(ej, A)
    for i, (r, dz, fa) in enumerate(((.088, 0, 0), (.080, .012, .4), (.092, -.011, .9), (.076, .004, 1.7))): m.tubo([c + ej*(dz + .004*math.sin(3*t + fa)) + (A*math.cos(t)*.82 + B*math.sin(t))*r for t in np.linspace(0, TAU, 17)], [.0088]*17, lambda u, k, x, n, i=i: mz(V1, V0 if i % 2 else V2, .35 + .3*(k % 2)), n=5, tapas=(False, False), jit=.05)
    m.tubo([c + B*.110 + ej*.004, c + B*.060 + ej*.024, c + B*.052 - ej*.020, c + B*.108 - ej*.010], [.0085]*4, V2, n=5)
    for x, y, g in ((.050, -.130, .25), (-.030, -.150, -.15)): t0 = c + A*x*.6 + B*-.080 + ej*.006; d = uni(-Y + A*g); m.tubo([t0, t0 + d*.040], [.0080, .0080], V1, n=5); q = t0 + d*.040; S, N = marco(d, ej); m.loft([ovalo(q + d*y_, S, N, r, r, n=8, p=2.1) for y_, r in ((-.004, .012), (.004, .0165), (.030, .0150), (.052, .0165), (.060, .011))], [K0, K1, K0], jit=.05); m.loft([ovalo(q + d*y_, S, N, r, r, n=8, p=2.1) for y_, r in ((.018, .0162), (.024, .0172), (.032, .0172), (.038, .0162))], ROJO)
    for i in range(3): t = 1.2 + i*2.0; o = A*math.cos(t)*.82 + B*math.sin(t); m.mechon(c + o*.088, uni(o + A*.5), .044, .013, .003, V2, V0, arriba=ej, dobla=-B*.3, perfil=((0, .3), (.45, 1.0), (1, 0)))          # hojitas

# ------------------------------------------------------------------------------ lo que aparece solo en algunas escenas
def efectos(m):
    O = V(0, 0, 0); chico = lambda n, o=O: m.pieza(n, o, 'Cangrejo', escala=.002)
    # el banquito de su esquina: tapa de corcho y tres patas de palo de playa
    chico('FxBanquito'); red = lambda y, r, n=14: ovalo(O + Y*y, X, Z, r, r, n=n, p=2.05); m.loft([red(.150, .148), red(.156, .160), red(.186, .163), red(.194, .152)], [K1, K0, K0], jit=.06)
    m.tubo([V(math.cos(t)*.164, .172, math.sin(t)*.164) for t in np.linspace(0, TAU, 19)], [.0095]*19, S_0, n=5, tapas=(False, False), jit=.05)
    for t in (.3, .3 + TAU/3, .3 + 2*TAU/3): d = V(math.cos(t), 0, math.sin(t)); m.tubo([d*.095 + Y*.155, d*.125 + Y*.080, d*.158 + Y*.004], [.0200, .0180, .0145], [K1, K2], n=6, jit=.08)
    m.tubo([V(math.cos(t)*.122, .080, math.sin(t)*.122) for t in np.linspace(0, TAU, 13)], [.0065]*13, S_1, n=4, tapas=(False, False))
    # balde con agua y esponja
    chico('FxBalde'); du = lambda y, r: np.array([V(math.cos(TAU*(k + .5)/12)*r, y, math.sin(TAU*(k + .5)/12)*r) for k in range(12)]); m.loft([du(0, .066), du(.006, .072), du(.070, .082), du(.134, .092)], lambda u, k, c, n: mz(K1, K2, .85*(k % 2)), jit=.06, tapas=(True, False)); m.loft([du(.134, .092), du(.130, .083), du(.104, .078)], [K0, K2], hueco=True, tapas=(False, False)); m.loft([du(.103, .080), du(.107, .062), du(.106, .020)], [Q1, Q0, W0], 'Nuez', tapas=(False, True), jit=.05)
    for y, r in ((.030, .0785), (.108, .0905)): m.tubo([V(math.cos(t)*r, y, math.sin(t)*r) for t in np.linspace(0, TAU, 15)], [.0070]*15, S_1, n=5, tapas=(False, False), jit=.05)
    m.tubo([V(.094*math.cos(t), .118 + .095*math.sin(t), .02) for t in np.linspace(0, math.pi, 11)], [.0060]*11, S_0, n=5); m.caja(V(-.050, .136, .046), uni(V(1, .1, .5)), uni(V(-.2, 1, .1)), uni(V(-.5, 0, 1)), (.040, .022, .026), A0, b=.5, jit=.08)
    # la cuerda abierta en arco, para saltar
    chico('FxSoga'); m.tubo([V(.62*math.cos(t)*(1 + .10*math.sin(t)), .74*math.sin(t)**.85, -.05*math.sin(t)) for t in np.linspace(0, math.pi, 27)], [.0105]*27, lambda u, k, x, n: mz(V1, V0, .5 + .5*math.sin(u*60)), n=6, jit=.06)
    for u in (.16, .30, .44, .58, .72, .86): t = math.pi*u; p = V(.62*math.cos(t)*(1 + .10*math.sin(t)), .74*math.sin(t)**.85, -.05*math.sin(t)); m.mechon(p, uni(V(math.cos(t), math.sin(t), .3) + X*.5), .070, .018, .004, V2, V0, arriba=Z, dobla=-Y*.2, perfil=((0, .3), (.45, 1.0), (1, 0)))
    # la toalla que tira el entrenador
    chico('FxToalla'); G_ = [[V((i/6 - .5)*.36, .030*math.sin(i*1.25 + j*.5) + .012*math.sin(j*2.2), (j/3 - .5)*.20) for j in range(4)] for i in range(7)]
    for i in range(6):
        for j in range(3):
            q = np.array([G_[i][j], G_[i + 1][j], G_[i + 1][j + 1], G_[i][j + 1]]); nn = uni(Modelo._normal(q)); q, nn = (q, nn) if nn[1] > 0 else (q[::-1], -nn); col = ROJO if i in (0, 5) else mz(W0, W1, .5*((i + j) % 2)); m.cara(q + nn*.003, nn, col, 'Pelo'); m.cara(q[::-1] - nn*.003, -nn, col*.9, 'Pelo')
    for i in range(3):          # impacto
        chico(f'FxEstrella{i}')
        for r1, r2, h, mt in ((.150, .060, .036, 'FxSol'), (.086, .038, .050, 'Brillo')):
            A = [V(math.cos(TAU*k/20), math.sin(TAU*k/20), 0)*(r1 if k % 2 == 0 else r2)*(1.0 if k % 4 == 0 else .80) for k in range(20)]
            for sg in (1, -1):
                for k in range(20): q = np.array([V(0, 0, sg*h), A[k], A[(k + 1) % 20]]); nn = Modelo._normal(q); q = q if nn[2]*sg > 0 else q[::-1]; m.cara(q, uni(nn)*np.sign(nn[2])*sg, C0, mt)
    for i in range(6): chico(f'FxPolvo{i}'); m.loft([ovalo(O + Y*y, X, Z, r, r, n=7, p=2) for y, r in ((-.056, .014), (-.036, .046), (.002, .060), (.036, .044), (.055, .014))], mz(rgb('#f3e7cf'), rgb('#d9c39c'), .5*(i % 2)), jit=.05)
    for i in range(4): chico(f'FxBurbuja{i}'); m.loft([ovalo(O + Y*y, X, Z, r, r, n=9, p=2) for y, r in ((-.040, .006), (-.028, .028), (0, .040), (.028, .028), (.040, .006))], [S0, Q0, BLANCO], 'Nuez', jit=0); m.gema(V(-.016, .018, .032), uni(V(-.4, .5, 1)), .0085, .003, BLANCO, 'Brillo', n=6)
    for i in range(3): chico(f'FxGota{i}'); m.loft([ovalo(O + Y*y, X, Z, r, r, n=7, p=2) for y, r in ((-.026, .006), (-.018, .016), (-.004, .018), (.014, .010), (.036, .001))], [Q1, Q0, BLANCO], 'Nuez', jit=0)

ETAPAS = [materiales, cuerpo, caparazon, cara, ojos, brazos, patas, pantalon, cinturon, espalda, entrenador, cuerda, efectos]
def construir():
    m = Modelo('Cangrejo_boxeador', 15)
    for f in ETAPAS: f(m)
    return m

# ------------------------------------------------------------------------------ expresiones: lo que hace la cara en un instante
CONV = 11.0
def gesto(m, mira=(0, 0), parp=(0, 0), ceno=(0, 0), bajo=(0, 0), feliz=(0, 0), abre=(1, 1), pup=1.0, equis=0.0, mareo=0.0, cejas=((0, 0), (0, 0)), tallos=((0, 0), (0, 0)), boca=0.0, lengua=0.0, caras='AA', ojog=((0, 0, 0), (0, 0, 0)), pieza=None, **k):
    """Devuelve {pieza: transformación}. Pares = (D, I). mira en grados; tallos = (adelante, afuera) en grados; boca en grados."""
    o = {}
    for i, l in enumerate('DI'):
        q = m.ojo[l]; g = q['s']; G = lambda a: eje_giro(q['S'], -math.radians(a)); f = feliz[i]; ad, af = tallos[i]
        o['Tallo' + l] = dict(r=giro(x=ad*.5, z=-g*af*.5)); o['Tallo2' + l] = dict(r=giro(x=ad*.5, z=-g*af*.5)); o['Ojo' + l] = dict(s=np.array([abre[i], ALTO*abre[i], abre[i]]), r=giro(*ojog[i]))
        o['Globo' + l] = dict(r=giro(y=max(-46, min(46, mira[0] - g*CONV))) @ G(max(-26, min(26, mira[1])))); o['Pupila' + l] = dict(s=pup)
        up = ANGULO['arriba'] + (-40 - ANGULO['arriba'])*parp[i]; lo = ANGULO['abajo'] + (26 - ANGULO['abajo'])*bajo[i]*.55; up = up*(1 - f) - 74*f; lo = min(lo, up - 1)
        o['Parpado' + l] = dict(r=eje_giro(q['e'], g*math.radians(ceno[i]*(1 - f))) @ G(up)); o['Bajo' + l] = dict(r=G(max(lo, -76*f - (42*parp[i] + 60*(1 - parp[i]))*(1 - f)))); o['Risa' + l] = dict(s=max(.002, min(1, max(0, f*2.5 - 1.5))))
        o['Equis' + l] = dict(s=max(.002, equis)); o['Mareo' + l] = dict(s=max(.002, mareo)); dy, an = cejas[i]; o['Ceja' + l] = dict(r=eje_giro(q['ceja'], g*math.radians(an)), t=q['alt']*dy)
        for c in 'ABCD': o[f'Cara{l}{c}'] = dict(s=1.0 if caras[i] == c else .002)
    o['Mandibula'] = dict(r=giro(x=boca)); o['Lengua'] = dict(s=max(.002, lengua)); o.update(pieza or {}); return o

if __name__ == '__main__':
    sal = sys.argv[1] if len(sys.argv) > 1 else os.path.join(RAIZ, 'arte3d/pruebas/cangrejo/Cangrejo_boxeador.glb'); os.makedirs(os.path.dirname(sal), exist_ok=True); m = construir(); m.hornear_luz(); print(m.escribir(sal))
