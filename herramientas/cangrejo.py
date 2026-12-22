"""Cangrejo boxeador (Puerto Sardina, Nv 15): un peso pesado de verdad, con patas de cangrejo.

Quién es: pelea parado, de perfil y con la guardia arriba, como los boxeadores de verdad. Guantes de cuero rojo con pulgar, puño blanco y
cordones; short de raso negro y dorado con elástico ancho; botas altas de box; vendas; protector bucal; un ojo en tinta y la cuenta de sus
nocauts rayada en el caparazón. De cangrejo le quedan el caparazón con púas en los hombros, los ojos en antenas (asoman por arriba de la
guardia), los abdominales, que son las placas de la panza, y las patitas de los costados.
Los colores son los del cangrejo arcoíris: caparazón azul, patas naranjas y cara crema.

Medidas en bloques; y arriba, +z adelante; "D" = +x, su brazo izquierdo (el del jab). La pose de reposo es parado derecho con los brazos
doblados. Las piezas Fx van escondidas en escala 0.002.

Uso: python3 herramientas/cangrejo.py [salida.glb [Clip,Clip]]   (por defecto arte3d/pruebas/cangrejo/Cangrejo_boxeador.glb)
"""
import math, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from prismas import *
from ardilla import cinta

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
X, Y, Z = V(1, 0, 0), V(0, 1, 0), V(0, 0, 1); TAU = 2*math.pi

S0, S1, S2, S3, S4 = (rgb(c) for c in ('#a9c6ff', '#6c95fb', '#3f66e0', '#2c43ae', '#161b52'))                         # caparazón
Q0, Q1 = rgb('#7ff0ee'), rgb('#2fbfd0')                                                                                # turquesa
B0, B1, B2 = (rgb(c) for c in ('#fff0c9', '#ffd58b', '#f0a045'))                                                       # borde del caparazón y púas
O0, O1, O2, O3, O4 = (rgb(c) for c in ('#ffb765', '#ff8a35', '#f1601d', '#bd3b12', '#6d1f0d'))                         # patas y brazos
C0, C1, C2, C3 = (rgb(c) for c in ('#fffaea', '#ffeccb', '#fbd09a', '#e79f62'))                                        # cara y panza
G0, G1, G2, G3 = (rgb(c) for c in ('#ff6b58', '#e8202c', '#b50f22', '#6b0a1a'))                                        # cuero rojo de los guantes
N0, N1, N2 = (rgb(c) for c in ('#5b5478', '#2b2540', '#120f1e'))                                                       # raso negro del short
W0, W1, W2 = (rgb(c) for c in ('#fffdf6', '#efe6d4', '#c9bda6'))                                                       # cuero blanco, vendas y cordones
A0, A1, A2 = (rgb(c) for c in ('#ffe07a', '#f7b92a', '#c07a10'))                                                       # dorado
K0, K1, K2 = (rgb(c) for c in ('#e6b27a', '#bf8550', '#7f5230'))                                                       # goma, corcho y madera
MORADO, MORADO2 = rgb('#8a5bb0'), rgb('#5c3a86')                                                                       # ojo en tinta
I0, I1, I2, I3 = (rgb(c) for c in ('#fff08a', '#ffc232', '#e67f12', '#4d2307'))                                        # iris
BLANCO, NEGRO, OJO, BOCA, LENGUA, ROJO, ROJO2 = (rgb(c) for c in ('#fffdf6', '#14101c', '#1a1030', '#5a1026', '#ee6f7c', '#ef3340', '#a81a2c'))
CURITA, CURITA2 = rgb('#f3c08d'), rgb('#ffe3bd')

CADERA_, CINTURA, HOMBRO_, BASE_CARA = .460, .560, .860, .921          # alturas: cadera, bisagra de la cintura, hombros y origen de la cara
SUBE, KB = .050, 1.13          # el piso del dibujo está en -SUBE (al final se levanta todo); tamaño de la bota
def L(x, h, d): return V(x, BASE_CARA + h, .040 + d)                    # punto de la cara: h desde el borde de arriba, d hacia adelante
UP, FR = Y, Z

def materiales(m):
    m.material('Pelo', (0.5, 0.5, 0.5), rug=0.8)
    m.material('Nuez', (0.5, 0.5, 0.5), met=0.35, rug=0.35)          # lustroso: cuero, raso, caparazón
    m.material('Brillo', (0.03, 0.03, 0.03), emis=(1.0, 0.97, 0.92), fuerza=1.0, rug=0.7)
    m.material('FxSol', (0.03, 0.02, 0.01), emis=(1.0, 0.74, 0.16), fuerza=1.0, rug=0.7)
    m.material('FxNaranja', (0.03, 0.02, 0.01), emis=(1.0, 0.42, 0.10), fuerza=1.0, rug=0.7)
    m.material('FxRojo', (0.03, 0.01, 0.01), emis=(1.0, 0.10, 0.07), fuerza=1.0, rug=0.7)
    m.material('FxPerla', (0.42, 0.50, 0.56), emis=(0.26, 0.52, 0.72), fuerza=1.0, rug=0.25)
    m.material('FxNacar', (0.56, 0.42, 0.52), emis=(0.62, 0.42, 0.62), fuerza=1.0, rug=0.25)
    m.material('FxAgua', (0.01, 0.02, 0.03), emis=(0.10, 0.66, 1.0), fuerza=1.0, rug=0.7)
    m.material('FxOro', (0.05, 0.02, 0.01), emis=(1.0, 0.30, 0.03), fuerza=1.0, rug=0.7)
    m.material('FxAmbar', (0.05, 0.03, 0.01), emis=(1.0, 0.62, 0.14), fuerza=1.0, rug=0.7)

# ------------------------------------------------------------------------------ tronco: espalda ancha, cintura angosta
#          y     ancho adelante atrás  corrimiento z
CARNE = [(.500, .150, .120, .110, .000), (.545, .188, .150, .130, .000), (.595, .230, .172, .150, .002), (.655, .280, .186, .160, .006), (.715, .324, .193, .165, .010), (.780, .356, .195, .170, .014),
         (.845, .372, .190, .170, .020), (.905, .362, .172, .160, .028), (.960, .318, .137, .135, .036), (1.000, .240, .092, .100, .044), (1.017, .140, .052, .060, .050)]
CC = V(0, .780, .030)          # centro del caparazón
#   contorno del lado derecho, desde arriba al medio hasta abajo al medio
SILUETA = [(0, .243), (.13, .250), (.250, .238), (.342, .198), (.398, .128), (.410, .048), (.382, -.044), (.328, -.124), (.262, -.194), (.188, -.246), (.098, -.274), (0, -.280)]
INCLINA = .13
def contorno(v, e=1.0, d=0.0):
    """Punto del borde del caparazón. v: 0 = arriba al medio, 1 = costado derecho hacia abajo, 2 = vuelta entera; e: tamaño; d: hacia atrás."""
    v = v % 2.0; s = 1 if v <= 1 else -1; w = v if v <= 1 else 2 - v; x, h = curva([(i/(len(SILUETA) - 1), V(*p, 0)) for i, p in enumerate(SILUETA)], w)[:2]; x, h = x*s*e, h*e
    return CC + V(x, h, INCLINA*h) + uni(V(0, INCLINA, -1))*d

def torso(m):
    m.pieza('Cangrejo', (0, 0, 0)); m.pieza('Cuerpo', (0, CADERA_, 0), 'Cangrejo'); m.pieza('Cadera', (0, CADERA_, 0), 'Cuerpo'); m.pieza('Torso', (0, CINTURA, 0), 'Cadera'); m.pieza('Carne', (0, CINTURA, 0), 'Torso')
    def color(u, k, c, n):
        f = float(n[2])
        return mz(O2, O1, min(1, max(0, .5 + .5*float(n[1]) + .3*f)))
    ys = [q[0] for q in CARNE]; fino = sorted(set(ys + [a + (b - a)*k/3 for a, b in zip(ys[:-2], ys[1:-1]) for k in (1, 2)])); en = lambda y: curva([(q[0], V(q[1], q[2], q[3])) for q in CARNE], y); zc = lambda y: curva([(q[0], q[4]) for q in CARNE], y)
    m.loft([(lambda q: ovalo((0, y, zc(y)), X, Z, q[0], q[1], q[2], n=46, p=2.3))(en(y)) for y in fino], color, jit=.012, jit_p=0)
    # peto claro: una placa que sigue la piel, con el borde redondeado
    ancho = lambda y: curva([(.500, .118), (.560, .148), (.630, .186), (.710, .230), (.790, .262), (.850, .268), (.905, .240), (.950, .178), (.975, .110), (.988, .030)], y); ys = [.506, .54, .58, .62, .66, .70, .74, .78, .82, .86, .895, .925, .948, .966, .979, .988]; NX = 18; us = [math.sin(math.pi/2*(2*i/NX - 1)*.96)/math.sin(math.pi/2*.96) for i in range(NX + 1)]
    G_ = [[(lambda q: q[0] + q[1]*(.0055 if 0 < i < NX else -.002))(piel(m, u*ancho(y), y - BASE_CARA)) for i, u in enumerate(us)] for y in ys]
    for a in range(len(ys) - 1):
        for i in range(NX): q = np.array([G_[a][i], G_[a][i + 1], G_[a + 1][i + 1], G_[a + 1][i]]); nn = uni(Modelo._normal(q)); q, nn = (q, nn) if nn[2] > 0 else (q[::-1], -nn); m.cara(q, nn, np.clip((C2 if i in (0, NX - 1) or a == len(ys) - 2 else mz(mz(C2, C1, .6), C0, min(1, max(0, .30 + 2.2*(ys[a] - .62) + .2*(1 - abs(us[i])))))*(1 + m.az.uniform(-.012, .012))), 0, 1), 'Pelo')
    # abdominales: las placas de la panza del cangrejo, de a dos
    for i, (y, w, h) in enumerate(((.716, .062, .0205), (.671, .059, .0200), (.627, .053, .0190))):
        for s in (1, -1):
            c, n = piel(m, s*(w + .007), y - BASE_CARA); n = uni(n + Z*.6); U = uni(Y - n*np.dot(Y, n)); S = np.cross(U, n)
            m.loft([biselada(c + n*z, S, U, w*q, h*q, .75) for z, q in ((-.012, 1.0), (.006, .98), (.015, .82), (.019, .52))], lambda u, k, x, nn: mz(C2, C0, min(1, max(0, .45 + .75*float(nn[1])))) if u > .3 else C3, jit=.02)

def caparazon(m):
    """Un escudo en la espalda: domo azul con placas, borde claro de conchitas y púas en los hombros."""
    m.pieza('Caparazon', CC, 'Torso'); n = 34; vs = np.linspace(0, 2, n + 1)[:-1]
    SEC = [(.84, -.030), (.950, -.016), (1.0, .002), (1.0, .024), (.975, .064), (.910, .114), (.800, .160), (.630, .198), (.420, .224), (.200, .236), (.050, .239)]
    m.loft([np.array([contorno(v, e, d) for v in vs]) for e, d in SEC], lambda u, k, c, nn: S4 if nn[2] < .3 else mz(S4, S3, .4), 'Nuez', jit=.05)
    sup = lambda x, h: m.pegar(['Caparazon'], [CC + V(x, h, -.8)], [Z], 1.4)[0]
    # ---- placas: celdas alrededor de semillas en espejo, encogidas para dejar la junta
    sem = [(0, .62), (0, .12), (0, -.36), (0, -.80), (.33, .74), (.36, .30), (.36, -.12), (.31, -.52), (.66, .66), (.72, .18), (.66, -.30), (.52, -.82), (.98, .40), (1.0, -.08), (.94, -.56), (.24, 1.06), (.60, 1.04)]
    sem = sem + [(-x, d) for x, d in sem if x > 0]; junta = .030; me = lambda q: (q[0]*.398, q[1]*(.236 if q[1] > 0 else .262))
    borde = np.array([[(contorno(v, .945) - CC)[0]/.398, (lambda h: h/(.236 if h > 0 else .262))((contorno(v, .945) - CC)[1])] for v in np.linspace(0, 2, 49)[:-1]])
    m.placas = []
    for i, (px, pd) in enumerate(sem):
        p = np.array([px, pd]); pol = list(borde)
        for j, q in enumerate(sem):
            if j == i: continue
            q = np.array(q); d = q - p; D = np.linalg.norm(d); d = d/D; li = float(np.dot(p + q, d))/2 - junta; sal = []
            for a in range(len(pol)):
                A, B = pol[a], pol[(a + 1) % len(pol)]; da, db = np.dot(A, d) - li, np.dot(B, d) - li
                if da <= 0: sal.append(A)
                if da*db < 0: sal.append(A + (B - A)*da/(da - db))
            pol = sal
            if len(pol) < 3: break
        if len(pol) < 3: continue
        sim = [pol[0]]
        for q in pol[1:]:
            if np.linalg.norm(q - sim[-1]) > .12: sim.append(q)
        if np.linalg.norm(sim[0] - sim[-1]) < .07: sim.pop()
        pol = np.array(sim)
        if len(pol) < 3: continue
        cen = pol.mean(0); pts = [sup(*me(q)) for q in pol] + [sup(*me(cen))] + [sup(*me(cen + (q - cen)*.80)) for q in pol]; k = len(pol)
        if any(q is None for q in pts): continue
        r = math.hypot(px, pd); esp = .017 if r < .8 else .012; col = mz(S1, S0, .35) if abs(px) < .01 and -.5 < pd < .5 else (mz(S2, S1, .75) if r < .60 else (S2 if r < .92 else mz(S3, S2, .55)))
        if (abs(px), pd) in ((.36, -.12), (.66, .66), (0, -.80)): col = mz(Q1, S2, .25)
        c = pts[k][0] + pts[k][1]*(esp*1.45); base = [q[0] - q[1]*.004 for q in pts[:k]]; alto = [q[0] + q[1]*esp for q in pts[k + 1:]]; m.placas.append((c, pts[k][1], col)); nu = pts[k][1]
        for a in range(k):
            b = (a + 1) % k
            for q, tono in ((np.array([base[a], base[b], alto[b], alto[a]]), .80), (np.array([alto[a], alto[b], c]), 1.0)):
                nn = uni(Modelo._normal(q)); fu = uni(q.mean(0) - pts[k][0] + nu*.02)
                if np.dot(nn, nu if tono == 1.0 else fu) < 0: q, nn = q[::-1], -nn
                m.cara(q, nn, np.clip(col*tono*(1 + m.az.uniform(-.05, .05)), 0, 1), 'Nuez')
    # ---- borde de conchitas y púas en los hombros
    N_ = 38; bk = uni(V(0, INCLINA, -1))
    for i in range(N_):
        p, q = contorno(2*i/N_, 1.012, .010), contorno(2*(i + 1)/N_, 1.012, .010); d = uni(q - p); c = (p + q)/2; o = uni(np.cross(d, bk)); o = o if np.dot(o, c - CC) > 0 else -o; la = float(np.linalg.norm(q - p))
        m.loft([biselada(c + d*z*la - o*.006, o, bk, .022*w, .026*w, .5) for z, w in ((-.52, .72), (-.36, 1.0), (.36, 1.0), (.52, .72))], lambda u, k, x, n_, i=i: mz(B1, B0, .75) if i % 2 else mz(B1, B2, .22), 'Nuez', jit=.03)
    for s in (1, -1):
        for v, La, w in ((.215, .058, .034), (.300, .094, .042), (.385, .122, .047), (.470, .094, .042), (.550, .060, .034)):
            p = contorno(v if s > 0 else 2 - v, 1.01, .012); o = uni(p - contorno(v if s > 0 else 2 - v, .80, .012)); m.mechon(p - o*.020, uni(o + Y*.22 + bk*.10), La, w, .028, mz(O1, O2, .3), C0, arriba=bk, dobla=Y*.30, perfil=((0, 1.0), (.42, .74), (.84, .32), (1, .10)), quilla=.8, jit_p=.03)
    # ---- la cuenta de sus nocauts, pintada en el lomo, y dos curitas en cruz
    q0 = sup(-.215, .030); nn = uni(q0[1] + V(-.10, .05, 0)); U = uni(Y - nn*np.dot(Y, nn)); S = np.cross(U, nn); c = q0[0] + nn*.0265
    for gr, dy in ((4, .064), (4, -.058)):
        for i in range(gr): m.caja(c + S*(-.066 + i*.038) + U*(dy + .004*((i*3) % 4 - 1)), S, uni(U + S*.05*((i*5) % 3 - 1)), nn, (.0072, .046 - .003*(i % 2), .0045), W0, b=.5, jit=.03)
        m.caja(c + S*(-.010) + U*dy + nn*.006, uni(S + U*.52), uni(U - S*.52), nn, (.096, .0072, .0045), W0, b=.5, jit=.03)
    for an_, dx in ((38, 0), (-50, .002)):
        a = math.radians(an_); c_ = (.225, .080); P = [sup(c_[0] + dx + math.cos(a)*t, c_[1] + math.sin(a)*t) for t in np.linspace(-.080, .080, 9)]; me_ = uni(sum(nn for _, nn in P)); P = [(p + me_*(.024 if an_ > 0 else .030), uni(nn + me_)) for p, nn in P]
        P = [(P[k][0] if k in (0, 8) else (P[k - 1][0] + P[k][0]*2 + P[k + 1][0])/4, P[k][1]) for k in range(9)]; cinta(m, P, .0240, .0060, lambda u, k, q, nn: CURITA2 if .34 < u < .66 else CURITA)

# ------------------------------------------------------------------------------ cara: jeta de boxeador, con protector bucal
def piel(m, x, h, pz=('Carne',)):
    """Punto de la cara (y su normal) mirando de frente a (x, h)."""
    for e in (0, 4e-4, -7e-4, 1.5e-3):          # un rayo justo en la junta de dos caras puede pasar de largo
        q = m.pegar(list(pz), [V(x + e*.7, BASE_CARA + h + e, 1.0)], [-Z], 1.4)[0]
        if q is not None: return q

AN = .134          # medio ancho de la boca
def boca_(x): return -.084 + .028*(abs(x)/AN)**2.2 + .011*x/AN          # línea de la boca: media sonrisa, sobradora
def cara(m):
    m.en('Carne'); boca = boca_
    N_ = 12; xs = np.linspace(-AN*1.02, AN*1.02, N_ + 1); FI = []          # hueco de la boca
    for cu in (.024, -.028, -.068, -.098): FI.append([(lambda q: q[0] + q[1]*.009)(piel(m, x, boca(x)*(1 if cu > -.05 else .9) + cu*math.sqrt(max(0, 1 - (x/(AN*1.05))**2)))) for x in xs])
    for k in range(3):
        for i in range(N_): q = np.array([FI[k + 1][i], FI[k + 1][i + 1], FI[k][i + 1], FI[k][i]]); nn = uni(Modelo._normal(q)); q, nn = (q, nn) if np.dot(nn, FR) > 0 else (q[::-1], -nn); m.cara(q, nn, BOCA*(1 + .12*math.sin(i*2.1 + k))*(1, .85, .7)[k], 'Pelo')
    P = [piel(m, x, boca(x) + .027*math.sqrt(max(0, 1 - (x/(AN*1.12))**2)) + .004) for x in np.linspace(-AN*1.10, AN*1.10, 15)]          # labio de arriba
    m.tubo([p + n*.006 for p, n in P], [.010, .014, .017, .0195, .021, .022, .022, .021, .022, .022, .021, .0195, .017, .014, .010], lambda u, k, c, n: mz(C2, C1, min(1, max(0, .5 + .6*float(n[1])))), n=7, jit=.02)
    for s in (1, -1): p, n = piel(m, s*AN*1.13, boca(s*AN) + .006); m.gema(p + n*.004, uni(n + X*s*.3), .016, .010, C2, 'Pelo', n=7, h2=.006)          # comisuras
    m.pieza('Protector', L(0, -.08, .19), 'Carne'); xs = np.linspace(-.106, .106, 13); SE = []          # protector bucal
    for x in xs:
        f = math.sqrt(max(.05, 1 - (x/.115)**2)); p, n = piel(m, x, boca(x) + .002*f); al = .0225*f**.5; SE.append(np.array([p + UP*al + n*.002, p + UP*al*.72 + n*.017, p - UP*al*.10 + n*.020, p - UP*al*.80 + n*.016, p - UP*al + n*.002]))
    m.loft(SE, lambda u, k, c, n: mz(Q1, S2, .12) if k == 2 else BLANCO, 'Nuez', jit=.015, jit_p=0)
    for x in (-.072, -.044, -.016, .016, .044, .072): p, n = piel(m, x, boca(x)); m.tubo([p + UP*.016 + n*.0185, p + n*.0208, p - UP*.004 + n*.0208], [.0010, .0014, .0010], mz(W2, S3, .35), n=4, jit=0, jit_p=0)
    m.pieza('Mandibula', L(0, -.062, .08), 'Torso'); Q = []; AM = .158; xs = np.linspace(-AM, AM, 13)          # mentón de peso pesado, con barba de tres días
    for x in xs:
        t = abs(x)/AM; p, n = piel(m, x, -.150 + .070*t**2.4); r = 1 - .62*t**2.2; c = p + n*(.012*r) - UP*.004; T = uni(np.cross(UP, n)); T = T if T[0] > 0 else -T
        Q.append(np.array([c + (UP*math.sin(a)*.046 + n*math.cos(a)*.046)*r*(1.0 if math.sin(a) < 0 else .92) for a in (TAU*(k + .5)/10 for k in range(10))]))
    m.loft(Q, lambda u, k, c, n: C1 if float(n[1]) > .72 else mz(C2, C1, min(1, max(0, .62 + .55*float(n[1]) + .25*float(n[2])))), jit=.02)
    me = lambda x, h: m.pegar(['Mandibula'], [V(x, BASE_CARA + h, 1.0)], [-Z], 1.4)[0]
    P = [me(0, -.150 + dy) for dy in (.020, .005, -.011, -.024)]; m.trazo([q for q in P if q], .0032, .0010, C3, 'Pelo', perfil=lambda u: math.sin(math.pi*(.12 + .76*u)))
    for x, h in ((-.088, -.136), (-.063, -.156), (-.045, -.136), (-.029, -.163), (.032, -.161), (.049, -.138), (.068, -.158), (.090, -.134), (-.078, -.171), (.081, -.175), (-.106, -.124), (.108, -.120)):
        q = me(x, h)
        if q: m.gema(q[0], q[1], .0034, .0010, mz(C3, O4, .55), 'Pelo', n=5, h2=.002)
    for x, w, al in ((-.066, .0135, .024), (-.036, .0135, .020), (.059, .0145, .025)): q = piel(m, x, -.100); m.caja(q[0] + q[1]*.012, X, UP, q[1], (w, al*.5, .008), BLANCO, 'Nuez', b=.35)          # dientes de abajo: falta uno
    m.pieza('Lengua', L(.054, -.098, .235), 'Mandibula', escala=.002); d = uni(FR*.8 - UP*.75 + X*.25); S, N = marco(d, UP); c = L(.054, -.096, .245); m.loft([ovalo(c + d*y, S, N, w, .0085, n=8, p=2.1) for y, w in ((-.02, .022), (.018, .025), (.044, .023), (.058, .012))], LENGUA, jit=.03)
    m.en('Carne'); SE = []          # nariz ancha, achatada y torcida de tanto golpe, con una curita atravesada
    for h, w, z, dx in ((.030, .016, .004, .004), (.014, .026, .020, .007), (-.008, .037, .036, .003), (-.026, .046, .042, -.003), (-.040, .043, .030, -.005), (-.049, .026, .006, -.005)): p, n = piel(m, dx, h); SE.append(ovalo(p + n*(z*.40), X, uni(n - Y*.30), w, z*.66 + .004, z*.40 + .006, n=12, p=2.2))
    m.loft(SE, lambda u, k, c, n: mz(O2, O1, min(1, max(0, .45 + .6*float(n[1]) + .25*float(n[2])))) if n[1] < .75 else O0, jit=.02, jit_p=0)
    P = [m.pegar(['Carne'], [V(x, BASE_CARA - .004 + .16*x, 1.0)], [-Z], 1.4)[0] for x in np.linspace(-.086, .092, 13)]; P = [(P[k][0] if k in (0, 12) else (P[k - 1][0] + P[k][0]*2 + P[k + 1][0])/4, P[k][1]) for k in range(13)]; cinta(m, [(p + n*.007, n) for p, n in P], .0165, .0050, lambda u, k, q, nn: CURITA2 if .34 < u < .66 else CURITA)

# ------------------------------------------------------------------------------ ojos en la punta de dos antenas; uno, en tinta
RO, ALTO = .0840, 1.08
ANGULO = dict(arriba=30.0, abajo=-52.0)
def ojos(m):
    m.ojo = {}
    for l, s in (('D', 1), ('I', -1)):
        b = V(s*.118, .985, .085); c = V(s*.150, 1.142, .122); mi = mz(b, c, .46) + V(s*.006, 0, .006); tinta = l == 'D'
        m.en('Caparazon'); m.tubo([b + V(math.cos(a)*.052, .020 - .012*math.sin(a), math.sin(a)*.046) for a in np.linspace(0, TAU, 13)], [.0125]*13, lambda u, k, x, n: O2 if int(u*12) % 2 else O1, n=5, tapas=(False, False), jit=.02)          # cuenca
        an = lambda p, d, r, n=9: ovalo(p, *marco(d, Z), r, r, n=n, p=2.1); d1, d2 = uni(mi - b), uni(c - mi); tono = lambda u, k, x, n: mz(O2, O1, .35 + .5*max(0, n[2]))
        m.pieza('Tallo' + l, b, 'Torso'); m.loft([an(b - d1*.03, d1, .044), an(mz(b, mi, .35), d1, .041), an(mz(b, mi, .8), d1, .037), an(mi + d2*.012, d2, .035)], tono)
        m.pieza('Tallo2' + l, mi, 'Tallo' + l); m.loft([an(mi - d2*.012, d2, .035), an(mz(mi, c, .3), d2, .035), an(mz(mi, c, .7), d2, .045)], tono); m.loft([an(mz(mi, c, .06), d2, .036), an(mz(mi, c, .14), d2, .042), an(mz(mi, c, .28), d2, .042), an(mz(mi, c, .36), d2, .037)], [O1, O0], jit=.03)
        e = uni(V(s*.16, .02, 1)); S, N = marco(e, Y); m.ojo[l] = dict(S=S, N=N, e=e, s=s, c=c)          # ojo: esfera, dos párpados que giran sobre ella y las caras de repuesto
        dirp = lambda a, g: e*math.cos(math.radians(a)) + (S*math.cos(g) + N*math.sin(g))*math.sin(math.radians(a))
        def casquete(aa, r, col, cierra=True, n=16, mat='Pelo'):
            Q = [np.array([c + dirp(a, TAU*(k + .5)/n)*r for k in range(n)]) for a in aa]; m.loft(Q, col, mat, tapas=(False, cierra), jit=.01, jit_p=0)
        def pinta(u, k, x, n_):
            a = math.degrees(math.acos(min(1, max(-1, float(np.dot(uni(x - c), e)))))); y = float(np.dot(uni(x - c), N))
            if a > 37.4: b_ = BLANCO*(.80 + .20*min(1, max(0, .7 - 1.6*y))); return mz(b_, rgb('#ff9d8a'), .42*max(0, min(1, (a - 58)/30))) if tinta else b_
            return I3 if a > 31.5 else mz(I1, I0, min(1, max(0, -y*2.6))) if y < 0 else mz(I1, I2, min(1, y*2.9))
        m.pieza('Ojo' + l, c, 'Tallo2' + l)
        for a, b_, r in ((-15, 21, .0168), (16, -15, .0075)): d = uni(e + S*math.tan(math.radians(a)) + N*math.tan(math.radians(b_))); m.gema(c + d*RO*1.010, d, r, .0014, BLANCO, 'Brillo', n=7, h2=.002, arriba=N)
        casquete((176, 164, 148, 130, 112, 97), RO*1.115, lambda u, k, x, n_: mz(MORADO2 if tinta else O2, MORADO if tinta else O1, min(1, max(0, .5 + .6*float(n_[1])))), cierra=False)          # la nuca del ojo tapa el revés de los párpados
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
        th = np.radians(np.linspace(8, 172, 11) if s > 0 else np.linspace(172, 8, 11)); m.tubo([pt(a, .02) + uni(pt(a, 0) - c)*.0026 for a in th], [.0094, .0090, .0088, .0086, .0084, .0082, .0078, .0074, .0070, .0060, .0030], OJO, n=5, jit=0, jit_p=0)
        m.pieza('Bajo' + l, c, 'Ojo' + l); tapa(RO*1.070, -1, lambda j, i: mz(c1, C2 if not tinta else O1, .35 if j else (.60 if not tinta else .15)))
        m.pieza('Mareo' + l, c + e*RO, 'Ojo' + l, escala=.002); casquete((60, 48, 34, 20, 8), RO*1.034, BLANCO); m.tubo([c + dirp(3 + 34*u, TAU*2.4*u)*RO*1.040 for u in np.linspace(0, 1, 26)], [.0022 + .0039*u for u in np.linspace(0, 1, 26)], I3, n=4, jit=0, jit_p=0)
        m.pieza('Risa' + l, c + e*RO*1.05, 'Ojo' + l, escala=.002); m.tubo([c + dirp(math.degrees(math.atan2(math.hypot(x, y), 1)), math.atan2(y, x))*RO*1.112 for x, y in ((.66*math.cos(a), -.26 + .66*math.sin(a)) for a in np.linspace(.10, math.pi - .10, 11))], [.0046, .0088, .0104, .0112, .0118, .0120, .0118, .0112, .0104, .0088, .0046], OJO, n=5, jit=0, jit_p=0)
        m.pieza('Equis' + l, c + e*RO*1.09, 'Ojo' + l, escala=.002)
        for a in (45, 135): d = S*math.cos(math.radians(a)) + N*math.sin(math.radians(a)); m.caja(c + e*(RO*1.125), d, np.cross(e, d), e, (.045, .0098, .0068), OJO, b=.3)
        nc = uni(e*.80 + N*.60); b2 = c + nc*(RO*1.150); lad = uni(S*s - nc*np.dot(S*s, nc)); alt = uni(np.cross(nc, lad)); alt = alt*(1 if alt[1] > 0 else -1); m.pieza('Ceja' + l, b2, 'Ojo' + l); m.ojo[l].update(ceja=nc, alt=alt)          # ceja tupida; la del ojo golpeado, partida y con cinta
        Pc = [b2 + lad*x + alt*(.012*math.cos(x/.070*1.35) - .006) - nc*(5.2*x*x) for x in np.linspace(-.058, .066, 8)]
        m.loft([ovalo(p, uni(np.cross(nc, uni(Pc[min(7, i + 1)] - Pc[max(0, i - 1)]))), nc, r, .0085, n=7, p=2.2) for i, (p, r) in enumerate(zip(Pc, (.0060, .0125, .0150, .0150, .0140, .0120, .0090, .0035)))], lambda u, k, x, n: mz(OJO, S4, .5 + .5*max(0, float(n[1]))), jit=.05)
        if tinta: q = Pc[4]; d = uni(Pc[5] - Pc[3]); w = np.cross(nc, d); m.caja(q + nc*.0085, uni(w + d*.35), uni(d - w*.35), nc, (.0215, .0075, .0022), W0, b=.3)

# ------------------------------------------------------------------------------ brazos y guantes de box
GK = 1.08          # tamaño del guante
#        hombro                  codo                    muñeca            nudillos, dorso (en reposo el guante va derecho hacia arriba: así se aplasta a lo largo)
BRAZO = {l: (V(s*.350, HOMBRO_, .060), V(s*.424, .640, .140), V(s*.318, .772, .345), Y, Z) for l, s in (('D', 1), ('I', -1))}

#          y      z    giro  ancho afuera adentro      (el acolchado crece desde la muñeca y se dobla sobre los nudillos hacia la palma)
MOLDE = [(-.004, .000, 0, .070, .064, .062), (.028, .004, 0, .090, .084, .070), (.070, .008, 0, .108, .102, .074), (.115, .010, 6, .119, .111, .076), (.160, .008, 17, .124, .111, .076), (.198, -.002, 38, .123, .104, .068), (.221, -.022, 68, .118, .094, .056), (.222, -.052, 100, .109, .080, .046), (.200, -.077, 132, .096, .062, .036), (.178, -.088, 152, .080, .046, .030), (.164, -.086, 162, .050, .024, .018)]
def ejes_guante(l, a, do): a = uni(a); do = np.asarray(do, float); do = uni(do - a*np.dot(do, a)); return np.cross(a, do)*(1 if l == 'D' else -1), a, do

def guante(m, l, b, a, do, padre, k=GK):
    """Guante de box con cordones. b: muñeca; a: hacia los nudillos; do: dorso de la mano. El pulgar cae solo del lado que corresponde."""
    th, a, do = ejes_guante(l, a, do); P = lambda x, y, z: b + (th*x + a*y + do*z)*k; g = 'Guante' + l; m.pieza(g, b, padre); luz = uni(do*.62 + a*.70 + th*.25)
    def sec(i, n=18): y, z, gi, rx_, ou, inn = MOLDE[i]; gi = math.radians(gi); return ovalo(P(0, y, z), th, do*math.cos(gi) + a*math.sin(gi), rx_*k, ou*k, inn*k, n=n, p=2.3)
    def cuero(u, q, c, n):
        f = float(np.dot(n, luz)); base = mz(G2, G1, min(1, max(0, .52 + .62*f))); return mz(base, G0, .85*(f - .74)/.26) if f > .74 else base
    m.loft([sec(i) for i in range(len(MOLDE))], cuero, 'Nuez', jit=.018, jit_p=0)
    for s in (1, -1):          # costura con vivo, por los dos costados
        pts = []
        for i in range(1, 9): y, z, gi, rx_, ou, inn = MOLDE[i]; gi = math.radians(gi); pts.append(P(s*rx_*.985, y, z) - (do*math.cos(gi) + a*math.sin(gi))*inn*.10*k)
        m.tubo(pts, [.0054*k]*len(pts), G3, 'Nuez', n=5, jit=0)
    m.pieza('Pulgar' + l, P(.066, .036, -.028), g)
    T = [(.050, .010, -.024, .028), (.088, .046, -.040, .043), (.114, .094, -.060, .0485), (.117, .144, -.083, .0485), (.101, .188, -.106, .0430), (.086, .210, -.115, .0310), (.076, .219, -.119, .0140)]
    m.tubo([P(*t[:3]) for t in T], [t[3]*k for t in T], cuero, 'Nuez', n=12, arriba=do, jit=.018, jit_p=0)
    m.en(g)          # puño de cuero blanco con vivos dorados y etiqueta con una pinza bordada
    an = lambda y, rx_, rz_, n=18: ovalo(P(0, y, 0), th, do, rx_*k, rz_*k, n=n, p=2.2)
    m.loft([an(*q) for q in ((.012, .080, .074), (.004, .087, .081), (-.030, .084, .078), (-.072, .089, .083), (-.102, .095, .089), (-.110, .093, .087))], lambda u, q, c, n: mz(W1, W0, min(1, max(0, .5 + .6*float(np.dot(n, luz))))), jit=.02, tapas=(True, False))
    m.loft([an(-.110, .093, .087), an(-.104, .082, .076), an(-.060, .070, .064)], [W2, G3], hueco=True, tapas=(False, True))
    for y, r, rz_ in ((.006, .0865, .0805), (-.100, .0950, .0890)): m.tubo([P(math.cos(t)*r, y, math.sin(t)*rz_) for t in np.linspace(0, TAU, 21)], [.0068*k]*21, lambda u, q, c, n: mz(A1, A0, .5 + .5*float(np.dot(n, luz))), 'Nuez', n=6, tapas=(False, False), jit=0)
    c = P(0, -.048, .0835); m.caja(c, th, a, do, (.043*k, .027*k, .0040*k), N2, b=.5)
    for t in (1, -1): m.mechon(c + (do*.0046 - a*.016 + th*t*.005)*k, uni(a + th*t*.75), .036*k, .0085*k, .0024*k, A0, A1, arriba=do, dobla=-th*t*1.15 + a*.1, perfil=((0, .8), (.45, 1.15), (1, .12)), jit_p=0)
    pal = lambda x, y: m.pegar([g], [P(x, y, -.3)], [do], .6)[0]          # abertura y cordones, por la palma
    LE = [q for q in (pal(0, y) for y in np.linspace(-.098, .070, 9)) if q]; cinta(m, LE, .0165*k, .0030*k, G3)
    ys = np.linspace(-.088, .062, 6); pt = lambda x, y, z=.0072: (lambda q: q[0] + q[1]*z*k)(pal(x, y))
    for i in range(5):
        for t in (1, -1): m.tubo([pt(t*.024, ys[i], .003), pt(0, (ys[i] + ys[i + 1])/2, .0125 if t > 0 else .0085), pt(-t*.024, ys[i + 1], .003)], [.0048*k]*3, W0, n=5, jit=0, jit_p=0)
    for y in ys:
        for t in (1, -1): p, n = pal(t*.026, y); m.gema(p + n*.001, n, .0064*k, .0022*k, A1, 'Nuez', n=6, h2=.002)
    c = pt(0, -.092, .012); fu = -do; m.pieza('Lazo' + l, c, g)          # moño
    for t in (1, -1):
        m.tubo([c, c + (th*t*.030 + a*.012 + fu*.010)*k, c + (th*t*.050 - a*.002 + fu*.012)*k, c + (th*t*.034 - a*.014 + fu*.010)*k, c], [.0048*k]*5, W0, n=5, jit=0)
        m.tubo([c, c + (th*t*.014 - a*.026 + fu*.010)*k, c + (th*t*.024 - a*.058 + fu*.004)*k], [.0048*k, .0048*k, .0044*k], [W0, W1], n=5, jit=0)
    m.gema(c, fu, .0088*k, .007*k, W0, 'Pelo', n=7)

def brazos(m):
    for l, s in (('D', 1), ('I', -1)):
        hom, cod, mun, a, do = BRAZO[l]; m.pieza('Brazo' + l, hom, 'Torso'); d = uni(cod - hom); S, N = marco(d, V(s, .3, 0)); tono = lambda u, k, c, n: mz(O3, O1, min(1, max(0, .52 + .5*n[1] + .2*n[2])))
        m.hueso(hom, cod, [(-.10, .050, .052, .052), (.10, .066, .072, .064), (.34, .072, .086, .066), (.56, .068, .082, .064), (.80, .056, .062, .056), (1.0, .050, .052, .050), (1.14, .034, .034, .034)], tono, n=12, p=2.2)          # brazo, con bíceps
        H = [(-.082, .046), (-.066, .076), (-.034, .096), (.010, .104), (.052, .099), (.086, .084), (.094, .070)]; m.loft([ovalo(hom + d*y + N*.012, S, N, r, r*.97, n=13, p=2.15) for y, r in H], lambda u, k, c, n: B1 if u > .80 else mz(mz(O3, O1, min(1, max(0, .60 + .5*n[1] + .2*n[2]))), O0, .55*max(0, float(n[1]) - .45)/.55), jit=.025)          # hombro: una placa redonda con borde claro
        for t, r in ((.90, .054), (.98, .060), (1.06, .052)): m.loft([ovalo(mz(hom, cod, t + q), S, N, r*k, r*k, n=11, p=2.1) for q, k in ((-.045, .86), (0, 1.0), (.045, .86))], O0 if t == .98 else B1, jit=.03)          # codo
        m.pieza('Antebrazo' + l, cod, 'Brazo' + l); d = uni(mun - cod); S, N = marco(d, Y)
        m.hueso(cod, mun, [(-.16, .036, .038, .038), (.02, .058, .060, .058), (.26, .076, .078, .072), (.50, .074, .076, .070), (.80, .060, .062, .058), (1.02, .054, .056, .054)], tono, n=12, p=2.2)
        m.mechon(mz(cod, mun, .04) - d*.030, uni(V(s*.35, -.25, -1)), .085, .032, .026, O2, C0, arriba=Y, perfil=((0, 1), (.45, .7), (1, .08)), quilla=.8)          # púa del codo
        for t0 in (.335, .445): m.loft([ovalo(mz(cod, mun, t0 + q), S, N, r, r*1.02, n=12, p=2.1) for q, r in ((-.066, .074), (-.050, .0815), (.050, .0805), (.066, .072))], lambda u, k, c, n, t0=t0: mz(W0, W1, .8*((k + int(t0*50)) % 2)), jit=.04)          # vendas
        m.mechon(mz(cod, mun, .30) + S*.074*s, uni(-Y*.9 + S*s*.35), .085, .017, .004, W1, W0, arriba=S*s, dobla=V(0, -.1, -.3), perfil=((0, .9), (.8, 1.1), (1, .7)))
        guante(m, l, mun, a, do, 'Antebrazo' + l)

# ------------------------------------------------------------------------------ patitas de cangrejo a los costados
PATITA = [(V(.350, .800, -.010), V(.95, .06, -.34), .100, V(.42, -.90, .10), .120), (V(.322, .722, -.016), V(.94, -.14, -.36), .094, V(.30, -.95, .12), .112), (V(.282, .650, -.022), V(.90, -.34, -.36), .084, V(.16, -.98, .14), .100)]
def patitas(m):
    for l, s in (('D', 1), ('I', -1)):
        for i, (b, d1, L1, d2, L2) in enumerate(PATITA):
            e = V(s, 1, 1); b, d1, d2 = b*e, uni(d1*e), uni(d2*e); r = b + d1*L1; m.pieza(f'Pata{l}{i}', b, 'Torso'); tono = lambda u, k, c, n: mz(O3, O1, min(1, max(0, .5 + .6*n[1])))
            m.hueso(b - d1*.03, r, [(-.05, .020, .022, .022), (.25, .026, .030, .028), (.70, .026, .030, .028), (1.0, .021, .024, .022), (1.12, .012, .014, .013)], tono, n=8, p=2.2, lado=np.cross(d1, Y))
            m.pieza(f'Pua{l}{i}', r, f'Pata{l}{i}'); m.hueso(r, r + d2*L2, [(-.10, .014, .015, .015), (.05, .022, .024, .023), (.45, .019, .021, .020), (.85, .009, .010, .010), (1.0, .002, .002, .002)], [O1, O2, O4], n=7, p=2.2, lado=np.cross(d2, X))

# ------------------------------------------------------------------------------ piernas y botas de box
#         cadera                       rodilla                 tobillo
PIERNA = {l: (V(s*.110, CADERA_ - .005, .0), V(s*.148, .258, .048), V(s*.148, .060, 0)) for l, s in (('D', 1), ('I', -1))}
PUNTA = 12.0          # las puntas, algo abiertas
def piernas(m):
    m.pie = {}
    for l, s in (('D', 1), ('I', -1)):
        H, R, T = PIERNA[l]; tono = lambda u, k, c, n: mz(O3, O1, min(1, max(0, .52 + .45*n[1] + .3*n[2])))
        m.pieza('Muslo' + l, H, 'Cadera'); m.hueso(H, R, [(-.12, .058, .060, .060), (.15, .074, .078, .078), (.50, .072, .076, .076), (.85, .058, .062, .060), (1.04, .052, .056, .054), (1.14, .036, .038, .036)], tono, n=11, p=2.2)
        m.pieza('Canilla' + l, R, 'Muslo' + l); m.hueso(R, T, [(-.16, .036, .038, .038), (.02, .056, .060, .058), (.20, .060, .062, .066), (.45, .054, .054, .062), (.75, .042, .042, .046), (1.0, .036, .036, .038)], tono, n=11, p=2.2)
        d = uni(T - R); m.loft([ovalo(R + V(0, .004, .010) + Z*z, X, Y, r, r*1.05, n=9, p=2.1) for z, r in ((.022, .040), (.044, .040), (.058, .028), (.064, .012))], [O1, B1], jit=.03)          # rodilla
        f = uni(V(s*math.sin(math.radians(PUNTA)), 0, math.cos(math.radians(PUNTA)))); S = np.cross(Y, f); pie = V(T[0], -SUBE, T[2]); m.pie[l] = dict(f=f, S=S, pie=pie, bola=pie + f*.120*KB, taco=pie - f*.056*KB)
        # caña alta, con cordones cruzados por delante
        c = lambda y: mz(R, T, (R[1] - y)/(R[1] - T[1])); q = lambda y, rx_, rz_, n=13: ovalo(c(y), S, f, rx_, rz_, n=n, p=2.2)
        m.loft([q(.044, .048, .055), q(.070, .0525, .059), q(.104, .0570, .0620), q(.144, .0630, .0660), q(.180, .0675, .0700), q(.188, .0610, .0640)], lambda u, k, x, n: mz(W1, W0, min(1, max(0, .45 + .5*n[1] + .35*n[2]))), jit=.025)
        m.tubo([c(.180) + S*math.cos(t)*.0685 + f*math.sin(t)*.0710 for t in np.linspace(0, TAU, 19)], [.0072]*19, lambda u, k, x, n: mz(A1, A0, .5 + .5*n[1]), 'Nuez', n=6, tapas=(False, False), jit=0)
        fr = lambda x, y, z=.0: (lambda p: p[0] + p[1]*z)(m.pegar(['Canilla' + l], [c(y) + S*x + f*.3], [-f], .6)[0]); cinta(m, [m.pegar(['Canilla' + l], [c(y) + f*.3], [-f], .6)[0] for y in np.linspace(.058, .174, 7)], .0165, .0028, ROJO2)
        ys = np.linspace(.064, .170, 5)
        for i in range(4):
            for t in (1, -1): m.tubo([fr(t*.022, ys[i], .003), fr(0, (ys[i] + ys[i + 1])/2, .0118 if t > 0 else .0080), fr(-t*.022, ys[i + 1], .003)], [.0046]*3, ROJO, n=5, jit=0, jit_p=0)
        o = fr(0, .172, .010); m.pieza('Borla' + l, o, 'Canilla' + l)          # moño y borlas
        for t in (1, -1):
            m.tubo([o, o + S*t*.022 + Y*.010 + f*.010, o + S*t*.036 - Y*.002 + f*.012, o + S*t*.022 - Y*.010 + f*.010, o], [.0042]*5, ROJO, n=5, jit=0); e = o + S*t*.020 - Y*.044 + f*.010; m.tubo([o, o + S*t*.012 - Y*.020 + f*.012, e], [.0038]*3, ROJO2, n=5, jit=0)
            for g in range(5): a = TAU*g/5; m.mechon(e + V(math.cos(a), 0, math.sin(a))*.003, uni(V(math.cos(a)*.35, -1, math.sin(a)*.35)), .030, .0068, .0060, ROJO, W0, arriba=V(math.cos(a), .2, math.sin(a)), jit_p=.04)
        # el pie: suela plana de goma, cuero blanco y puntera
        m.pieza('Bota' + l, T, 'Canilla' + l); f, S, Y_ = f*KB, S*KB, Y*KB; su = [(-.066, .020), (-.054, .037), (-.010, .042), (.052, .051), (.104, .050), (.138, .033)]
        w_ = lambda y, e: np.array([pie + f*z + S*(w + e) + Y_*y for z, w in su] + [pie + f*z - S*(w + e) + Y_*y for z, w in su[::-1]]); m.loft([w_(.0, .001), w_(.004, .005), w_(.017, .005), w_(.019, .001)], lambda u, k, x, n: ROJO2 if .3 < u < .8 else K1, jit=.03)
        PI_ = [(-.062, .024, .046), (-.050, .038, .086), (-.018, .043, .104), (.018, .046, .098), (.056, .050, .072), (.098, .048, .053), (.126, .037, .040), (.142, .017, .022)]
        m.loft([ovalo(pie + f*z + Y_*(.014 + al*.5), S, Y_, w, al*.5, n=11, p=2.45) for z, w, al in PI_], lambda u, k, x, n: mz(N1, N0, .5*max(0, n[1])) if u > .74 or u < .12 else mz(W1, W0, min(1, max(0, .42 + .7*n[1]))), jit=.03)
        for t in (1, -1):          # franja dorada de los costados
            P = [m.pegar(['Bota' + l], [pie + f*z + Y_*y + S*t*.3], [-S*t], .6)[0] for z, y in ((.062, .030), (.036, .046), (.008, .066), (-.016, .090))]; m.trazo([(p + n*.0085, n) for p, n in P if p is not None], .0105, .0024, A1, 'Nuez', perfil=lambda u: .45 + .55*u)
        ar = lambda x, z, y=.0: (lambda p: p[0] + p[1]*y)(m.pegar(['Bota' + l], [pie + f*z + S*x + Y*.3], [-Y], .6)[0]); zs = (.030, .054, .078)
        for i in range(2):
            for t in (1, -1): m.tubo([ar(t*.021, zs[i], .003), ar(0, (zs[i] + zs[i + 1])/2, .0112 if t > 0 else .0078), ar(-t*.021, zs[i + 1], .003)], [.0042]*3, ROJO, n=5, jit=0, jit_p=0)

# ------------------------------------------------------------------------------ short de raso
LETRAS = dict(K=((.05, 0, .05, 1), (.05, .45, .85, 1), (.30, .60, .92, 0)), O=((.22, 0, .78, 0), (.78, 0, 1, .28), (1, .28, 1, .72), (1, .72, .78, 1), (.78, 1, .22, 1), (.22, 1, 0, .72), (0, .72, 0, .28), (0, .28, .22, 0)), P=((.35, .05, .65, .05),))
def short(m):
    """Raso negro con vivos dorados, tajos a los costados y elástico ancho con K.O. adelante. Cada pernera sigue a su muslo."""
    ple = lambda c, S, F_, rx_, rz_, n=32, k=.0055, fa=0.0: np.array([c + S*math.cos(t)*(rx_ + k*math.cos(8*t + fa)) + F_*math.sin(t)*(rz_ + k*math.cos(8*t + fa)) for t in (TAU*(i + .5)/n for i in range(n))])
    raso = lambda u, k, c, n: mz(mz(N2, N1, .35 + .65*(k % 4 in (0, 3))), N0, .55*max(0, float(np.dot(n, uni(V(-.3, .6, .6)))))**2)
    m.en('Cadera'); m.loft([ple(V(0, y, z), X, Z, a, b, k=q) for y, a, b, z, q in ((.596, .206, .158, .002, 0), (.560, .222, .170, .002, .003), (.510, .238, .182, .000, .0055), (.462, .244, .184, -.004, .0055), (.420, .216, .160, -.006, .004), (.400, .150, .110, -.006, 0))], raso, 'Nuez', jit=.03)
    for l, s in (('D', 1), ('I', -1)):
        H = PIERNA[l][0]; m.pieza('Pernera' + l, H, 'Cadera'); c = lambda y: V(s*(.124 + (.46 - y)*.34), y, .002 + (.46 - y)*.06)
        SE = [ple(c(y), X, Z, a, b, k=q, fa=.6) for y, a, b, q in ((.500, .108, .150, .003), (.462, .126, .170, .0055), (.420, .134, .176, .0065), (.380, .140, .182, .0075), (.350, .145, .187, .0085))]
        dor = lambda u, k, x, n: A0 if n[1] > .2 else mz(A1, A2, .55*((k//2) % 2))
        m.loft(SE, raso, 'Nuez', jit=.03, tapas=(True, False)); B = SE[-1]; cb = B.mean(0)
        m.loft([B, cb + (B - cb)*1.022 - Y*.004, cb + (B - cb)*1.026 - Y*.018, cb + (B - cb)*1.010 - Y*.022], dor, 'Nuez', jit=.02, tapas=(False, False))          # vivo del ruedo
        m.loft([cb + (B - cb)*1.010 - Y*.022, cb + (B - cb)*.955 - Y*.016, cb + (SE[2] - SE[2].mean(0))*.86 + Y*.050], [A2, N2, N2], hueco=True, tapas=(False, True))
        P = [m.pegar(['Pernera' + l], [V(s*.6, y, .004)], [-X*s], .8)[0] for y in (.490, .460, .428, .394, .358)]; P = [(p + n*.004, uni(X*s + Y*.1)) for p, n in P]; cinta(m, P, .0290, .0030, W0); cinta(m, [(p + n*.0024, n) for p, n in P], .0150, .0030, A1)          # franja del costado
        for q in range(9):          # flecos dorados, todo alrededor del ruedo
            t = TAU*(q + .25)/9; w = cb + (B[int(t/TAU*32) % 32] - cb)*1.018 - Y*.016; o = uni(V(w[0] - cb[0], 0, w[2] - cb[2])); m.mechon(w, uni(-Y + o*.10), .034, .0105, .0050, A1, A0, arriba=o, perfil=((0, .8), (.6, 1.0), (1, .5)), jit_p=.05)
    # elástico ancho
    m.pieza('Elastico', (0, .572, 0), 'Cadera'); ab = lambda y, e: ovalo(V(0, y, .004), X, Z, .2165 + e, .1760 + e, n=40, p=2.15)
    m.loft([ab(.540, .004), ab(.542, .013), ab(.572, .0150), ab(.604, .013), ab(.606, .004)], lambda u, k, c, n: mz(A1, A0, .25 + .5*(k % 2) + .25*max(0, n[2])), 'Nuez', jit=.015, jit_p=0)
    for y in (.5485, .5975): m.tubo([V(math.cos(t)*.2325, y, .004 + math.sin(t)*.1920) for t in np.linspace(0, TAU, 33)], [.0046]*33, N2, n=5, tapas=(False, False), jit=0)
    en = lambda x, y: m.pegar(['Elastico'], [V(x, y, 1)], [-Z], 1.4)[0]
    def raya(x0, y0, x1, y1, g_): p, n = en((x0 + x1)/2, (y0 + y1)/2); q0, q1 = en(x0, y0)[0], en(x1, y1)[0]; d = q1 - q0; la = float(np.linalg.norm(d)); d = uni(d - n*np.dot(d, n)); m.caja((q0 + q1)/2 + n*.0036, d, np.cross(n, d), n, (la/2 + g_*.55, g_, .0040), N2, b=.35, jit=0, jit_p=0)
    x = -.078
    for ch, w in (('K', .044), ('P', .008), ('O', .050), ('P', .008)):
        for a, b, d, e in LETRAS[ch]: raya(x + a*w, .5535 + b*.038, x + d*w, .5535 + e*.038, .0062)
        x += w + .0155

# ------------------------------------------------------------------------------ lo que aparece solo en algunas escenas
def efectos(m):
    O = V(0, 0, 0); chico = lambda n, o=O: m.pieza(n, o, 'Cangrejo', escala=.002); aro = lambda y, a, b, r, col, n=18, **k: m.tubo([V(math.cos(t)*a, y, math.sin(t)*b) for t in np.linspace(0, TAU, n + 1)], [r]*(n + 1), col, n=5, tapas=(False, False), **k)
    chico('FxBanquito'); red = lambda y, r, n=16: ovalo(O + Y*y, X, Z, r, r, n=n, p=2.05); m.loft([red(.186, .150), red(.192, .166), red(.216, .170), red(.234, .158), red(.240, .120)], [ROJO2, ROJO, ROJO], 'Nuez', jit=.03); aro(.190, .168, .168, .0085, A1, jit=.02)          # el banquito de su esquina
    for t in range(4): a = TAU*(t + .5)/4; d = V(math.cos(a), 0, math.sin(a)); m.tubo([d*.105 + Y*.190, d*.130 + Y*.095, d*.152 + Y*.004], [.0165, .0155, .0145], [K1, K2], n=6, jit=.06)
    aro(.080, .128, .128, .0080, K2, n=12)
    chico('FxBalde'); du = lambda y, r: np.array([V(math.cos(TAU*(k + .5)/14)*r, y, math.sin(TAU*(k + .5)/14)*r) for k in range(14)]); lata = (rgb('#c6cfdd'), rgb('#8b97ad'))
    m.loft([du(0, .070), du(.006, .076), du(.075, .088), du(.146, .100)], lambda u, k, c, n: mz(*lata, .8*(k % 2)), 'Nuez', jit=.04, tapas=(True, False)); m.loft([du(.146, .100), du(.142, .091), du(.112, .086)], [lata[0], lata[1]], hueco=True, tapas=(False, False)); m.loft([du(.111, .088), du(.116, .066), du(.114, .020)], [Q1, Q0, W0], 'Nuez', tapas=(False, True), jit=.05); aro(.146, .099, .099, .0070, lata[0]); aro(.040, .082, .082, .0055, ROJO, jit=0)
    m.tubo([V(.102*math.cos(t), .128 + .105*math.sin(t), .02) for t in np.linspace(0, math.pi, 11)], [.0050]*11, lata[1], n=5); m.caja(V(-.050, .152, .046), uni(V(1, .1, .5)), uni(V(-.2, 1, .1)), uni(V(-.5, 0, 1)), (.044, .024, .028), A0, b=.5, jit=.08)          # con su esponja
    chico('FxSoga'); arco = lambda t: V(.60*math.cos(t)*(1 + .10*math.sin(t)), .86*math.sin(t)**.85, -.05*math.sin(t)); m.tubo([arco(t) for t in np.linspace(.03, math.pi - .03, 29)], [.0100]*29, lambda u, k, x, n: mz(W0, ROJO, .85*(int(u*28) % 4 == 0)), n=6, jit=.03)          # cuerda de saltar
    for t in (.0, math.pi): e = arco(t); m.loft([ovalo(e + Y*y, X, Z, r, r, n=8, p=2.1) for y, r in ((-.055, .013), (-.048, .0185), (.010, .0165), (.034, .0185), (.042, .011))], [K1, K0], jit=.04)
    chico('FxToalla'); G_ = [[V((i/6 - .5)*.40, .032*math.sin(i*1.25 + j*.5) + .012*math.sin(j*2.2), (j/3 - .5)*.23) for j in range(4)] for i in range(7)]          # la toalla que tiran a la lona
    for i in range(6):
        for j in range(3): q = np.array([G_[i][j], G_[i + 1][j], G_[i + 1][j + 1], G_[i][j + 1]]); nn = uni(Modelo._normal(q)); q, nn = (q, nn) if nn[1] > 0 else (q[::-1], -nn); col = ROJO if i in (0, 5) else mz(W0, W1, .5*((i + j) % 2)); m.cara(q + nn*.003, nn, col, 'Pelo'); m.cara(q[::-1] - nn*.003, -nn, col*.9, 'Pelo')
    chico('FxProtector'); U_ = [V(math.sin(a)*.082, 0, math.cos(a)*.062) for a in np.linspace(-1.9, 1.9, 13)]          # el protector bucal, que sale volando
    m.loft([np.array([c + uni(V(c[0], 0, c[2]))*x + Y*y for x, y in ((-.010, -.020), (.012, -.018), (.015, .006), (.008, .020), (-.010, .018), (-.004, 0))]) for c in U_], lambda u, k, c, n: BLANCO if n[1] > .4 else mz(Q1, S2, .12), 'Nuez', jit=.02)
    chico('FxCampeon'); cu = [V(math.sin(a)*.36, .020*math.cos(a*2), math.cos(a)*.17 - .17) for a in np.linspace(-1.75, 1.75, 21)]; cinta(m, [(p, uni(V(p[0]*.42, 0, p[2] + .17))) for p in cu], .058, .010, N1, 'Nuez')          # cinturón de campeón
    placa = lambda c, f, r, al, n=16: [m.loft([ovalo(c + f*z, uni(np.cross(Y, f)), Y, r*e, r*al*e, n=n, p=2.1) for z, e in ((-.004, .96), (.010, 1.0), (.018, .90), (.019, .70))], [A2, A1, A0, A1], 'Nuez', jit=.03)]; placa(V(0, .018, .010), Z, .118, .92); placa(V(.225, .006, -.045), uni(V(.95, 0, .62)), .054, 1.0, 12); placa(V(-.225, .006, -.045), uni(V(-.95, 0, .62)), .054, 1.0, 12)
    A = [V(math.cos(TAU*k/10 + math.pi/2), math.sin(TAU*k/10 + math.pi/2), 0)*(.066 if k % 2 == 0 else .028) + V(0, .018, .030) for k in range(10)]
    for k in range(10): q = np.array([V(0, .018, .046), A[k], A[(k + 1) % 10]]); nn = uni(Modelo._normal(q)); q, nn = (q, nn) if nn[2] > 0 else (q[::-1], -nn); m.cara(q, nn, mz(ROJO, G0, .5*(k % 2)), 'Nuez')
    for i in range(8): a = TAU*(i + .5)/8; m.gema(V(math.cos(a)*.094, .018 + math.sin(a)*.086, .024), Z, .0110, .007, Q0 if i % 2 else BLANCO, 'Nuez', n=6, h2=.002)
    for i in range(3):          # impacto
        chico(f'FxEstrella{i}')
        for r1, r2, h, mt in ((.150, .060, .036, 'FxSol'), (.086, .038, .050, 'Brillo')):
            A = [V(math.cos(TAU*k/20), math.sin(TAU*k/20), 0)*(r1 if k % 2 == 0 else r2)*(1.0 if k % 4 == 0 else .80) for k in range(20)]
            for sg in (1, -1):
                for k in range(20): q = np.array([V(0, 0, sg*h), A[k], A[(k + 1) % 20]]); nn = Modelo._normal(q); q = q if nn[2]*sg > 0 else q[::-1]; m.cara(q, uni(nn)*np.sign(nn[2])*sg, C0, mt)
    for i in range(2):          # estelas: media luna para los golpes curvos y rayas para los rectos
        chico(f'FxLuna{i}'); AA = np.linspace(-1.05, 1.05, 15); w = lambda a, k=1.0: k*math.cos(a/1.05*math.pi/2)**.75*(.55 + .45*(a + 1.05)/2.1)
        for k_, mt, z in ((1.0, 'FxSol', 0), (.52, 'Brillo', .004)): m.loft([np.array([V(math.cos(a), math.sin(a), 0)*(1 + w(a, .15*k_)*q) + V(0, 0, z_ + z*np.sign(z_)) for q, z_ in ((1, 0), (.1, .010), (-1, 0), (.1, -.010))]) for a in AA], C0, mt, jit=0, jit_p=0)
        chico(f'FxRecta{i}')
        for k_ in range(5): a = TAU*(k_ + .3)/5; r = .105 + .020*(k_ % 2); p = V(math.cos(a)*r, math.sin(a)*r, 0); m.mechon(p, V(0, 0, -1), .34 + .12*((k_*3) % 5)/5, .0105, .0105, C0, C0, arriba=uni(p), mat='Brillo' if k_ % 2 else 'FxSol', quilla=1.0, perfil=((0, .1), (.12, 1.0), (.5, .7), (1, 0)), jit=0, jit_p=0)
    for i in range(8): chico(f'FxPolvo{i}'); m.loft([ovalo(O + Y*y, X, Z, r, r, n=7, p=2) for y, r in ((-.056, .014), (-.036, .046), (.002, .060), (.036, .044), (.055, .014))], mz(rgb('#f3e7cf'), rgb('#d9c39c'), .5*(i % 2)), jit=.05)
    for i in range(3): chico(f'FxBurbuja{i}'); m.loft([ovalo(O + Y*y, X, Z, r, r, n=9, p=2) for y, r in ((-.040, .006), (-.028, .028), (0, .040), (.028, .028), (.040, .006))], [S0, Q0, BLANCO], 'Nuez', jit=0); m.gema(V(-.016, .018, .032), uni(V(-.4, .5, 1)), .0085, .003, BLANCO, 'Brillo', n=6)
    # ---- lo que tira con sus especiales: la perla de marea (con su remolino de agua) y el arpón de luz
    chico('FxPerla'); n = 14; rr = .190; al = np.radians(np.linspace(-88, 88, 9))
    for i in range(8):
        for k in range(n):
            q = np.array([V(math.cos(a)*math.cos(b)*rr, math.sin(a)*rr, math.cos(a)*math.sin(b)*rr) for a, b in ((al[i], TAU*(k + .5*(i % 2))/n), (al[i], TAU*(k + 1 + .5*(i % 2))/n), (al[i + 1], TAU*(k + 1 + .5*((i + 1) % 2))/n), (al[i + 1], TAU*(k + .5*((i + 1) % 2))/n))]); nn = uni(q.mean(0)); q = q if np.dot(Modelo._normal(q), nn) > 0 else q[::-1]
            m.cara(q, nn, C0, 'FxPerla' if (i*3 + k*2) % 5 else 'FxNacar')
    m.gema(V(-.075, .105, .125), uni(V(-.6, .8, 1)), .036, .010, BLANCO, 'Brillo', n=7)
    chico('FxRemolino')
    for i in range(3):          # tres cintas de agua que la envuelven
        P = []
        for u in np.linspace(0, 1, 17): a = TAU*(i/3 + .62*u); h = (u - .5)*.30; r = math.sqrt(max(.01, .262**2 - (h*.9)**2)); P.append(V(math.cos(a)*r, h, math.sin(a)*r))
        m.tubo(P, [.0215*math.sin(math.pi*min(1, u*1.02 + .02))**.7 + .001 for u in np.linspace(0, 1, 17)], C0, 'FxAgua', n=4, arriba=Y, aplana=.45, jit=0, jit_p=0)
    chico('FxArpon')          # el gancho hecho lanza: hoja en cruz, cuatro garfios de pinza y un asta con dos hilos enroscados; apunta a +z
    for A_, B_ in ((X, Y), (Y, X)):          # tres capas: borde al rojo, medio ámbar y centro blanco (cada una más angosta y más gruesa que la de afuera)
        for mt, P_ in (('FxOro', ((.08, .020, .014), (.22, .185, .022), (.34, .205, .024), (.62, .130, .020), (1.16, .002, .002))), ('FxAmbar', ((.10, .012, .020), (.25, .132, .030), (.35, .146, .032), (.62, .090, .027), (1.13, .002, .002))), ('Brillo', ((.16, .008, .024), (.30, .072, .040), (.60, .046, .035), (1.10, .002, .002)))): m.loft([ovalo(V(0, 0, z), A_, B_, w, g, n=6, p=1.35) for z, w, g in P_], C0, mt, jit=0, jit_p=0)
        for s_ in (1, -1):
            for mt, an, gr, l_ in (('FxOro', .070, .034, .46), ('FxAmbar', .042, .044, .38)): m.mechon(A_*s_*.150 + Z*.30, uni(A_*s_*.95 - Z*.30), l_, an, gr, C0, C0, arriba=B_, dobla=(A_*-s_*.42 - Z*1.10)*(l_/.46), mat=mt, perfil=((0, .95), (.35, 1.0), (.7, .62), (1, .03)), quilla=.95, jit=0, jit_p=0)
    m.tubo([V(0, 0, z) for z in (.24, -.2, -.7, -1.30)], (.044, .040, .028, .002), C0, 'Brillo', n=6, jit=0, jit_p=0)
    for h in (0, math.pi): m.tubo([V(math.cos(a)*r, math.sin(a)*r, .14 - 1.25*u) for u in np.linspace(0, 1, 26) for a, r in ((8.5*u + h, .052 + .030*math.sin(math.pi*u)),)], [.0165*(1 - u)**.6 + .0008 for u in np.linspace(0, 1, 26)], C0, 'FxOro', n=4, jit=0, jit_p=0)
    for i in range(6): chico(f'FxGota{i}'); m.loft([ovalo(O + Y*y, X, Z, r, r, n=7, p=2) for y, r in ((-.026, .006), (-.018, .016), (-.004, .018), (.014, .010), (.036, .001))], [Q1, Q0, BLANCO], 'Nuez', jit=0)

ETAPAS = [materiales, torso, caparazon, cara, ojos, brazos, patitas, piernas, short]
def construir():
    m = Modelo('Cangrejo_boxeador', 15)
    for f in ETAPAS: f(m)
    a = V(0, SUBE, 0)          # se levanta todo: el piso queda en 0
    for n, q in m.piezas.items():
        if n == 'Cangrejo': continue
        q['pivote'] = q['pivote'] + a
        for c in q['caras']: c[0] = c[0] + a
    for l in 'DI': m.ojo[l]['c'] = m.ojo[l]['c'] + a; m.pie[l].update({k: m.pie[l][k] + a for k in ('pie', 'bola', 'taco')})
    efectos(m); return m

# ------------------------------------------------------------------------------ expresiones: lo que hace la cara en un instante
CONV = 9.0
GESTO = ('mira', 'parp', 'ceno', 'bajo', 'feliz', 'abre', 'pup', 'equis', 'mareo', 'cejas', 'tallos', 'boca', 'lengua', 'ojog')
def gesto(m, mira=(0, 0), parp=(0, 0), ceno=(0, 0), bajo=(0, 0), feliz=(0, 0), abre=(1, 1), pup=1.0, equis=0.0, mareo=0.0, cejas=((0, 0), (0, 0)), tallos=((0, 0), (0, 0)), boca=0.0, lengua=0.0, ojog=((0, 0, 0), (0, 0, 0)), t=0.0):
    """Devuelve {pieza: transformación}. Pares = (D, I). mira en grados; tallos = (adelante, afuera) en grados; boca en grados."""
    o = {}
    for i, l in enumerate('DI'):
        q = m.ojo[l]; g = q['s']; G = lambda a: eje_giro(q['S'], -math.radians(a)); f = feliz[i]; ad, af = tallos[i]; mm = mira if np.ndim(mira[0]) == 0 else mira[i]
        o['Tallo' + l] = dict(r=giro(x=ad*.5, z=-g*af*.5)); o['Tallo2' + l] = dict(r=giro(x=ad*.5, z=-g*af*.5)); o['Ojo' + l] = dict(s=np.array([abre[i], ALTO*abre[i], abre[i]]), r=giro(*ojog[i]))
        o['Globo' + l] = dict(r=giro(y=max(-46, min(46, mm[0] - g*CONV))) @ G(max(-26, min(26, mm[1])))); o['Pupila' + l] = dict(s=pup)
        up = ANGULO['arriba'] + (-40 - ANGULO['arriba'])*parp[i]; lo = ANGULO['abajo'] + (26 - ANGULO['abajo'])*bajo[i]*.55; up = up*(1 - f) - 74*f; lo = min(lo, up - 1)
        o['Parpado' + l] = dict(r=eje_giro(q['e'], g*math.radians(ceno[i]*(1 - f))) @ G(up)); o['Bajo' + l] = dict(r=G(max(lo, -76*f - (42*parp[i] + 60*(1 - parp[i]))*(1 - f)))); o['Risa' + l] = dict(s=max(.002, min(1, max(0, f*2.5 - 1.5))))
        o['Equis' + l] = dict(s=max(.002, equis)); o['Mareo' + l] = dict(s=max(.002, mareo), r=eje_giro(q['e'], g*t*7.5)); dy, an = cejas[i]; o['Ceja' + l] = dict(r=eje_giro(q['ceja'], g*math.radians(an)), t=q['alt']*dy)
    o['Mandibula'] = dict(r=giro(x=boca)); o['Lengua'] = dict(s=max(.002, lengua)); return o

if __name__ == '__main__':
    sal = sys.argv[1] if len(sys.argv) > 1 else os.path.join(RAIZ, 'arte3d/pruebas/cangrejo/Cangrejo_boxeador.glb'); os.makedirs(os.path.dirname(sal), exist_ok=True); m = construir(); m.hornear_luz()
    import cangrejo_clips; cangrejo_clips.animar(m, set(sys.argv[2].split(',')) if len(sys.argv) > 2 else None); print(m.escribir(sal))
