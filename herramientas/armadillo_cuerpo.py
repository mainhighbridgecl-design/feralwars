"""El cuerpo de Don Rodela: el caparazón de siete láminas, la barriga con su sobreveste, brazos y piernas de armadura, y la cola de maza.

El caparazón: todas las láminas son gajos de la misma bola y giran sobre un solo eje, de costado a costado, como la visera de un yelmo. Parado van montadas en la espalda; al
rodar se abren en abanico y cierran la bola entera. El hueco que deja el cuello lo tapa el yelmo, con el penacho afuera.
"""
import math
import numpy as np
from armadillo_formas import *
from armadillo import LADOS, NOMBRE
from blando import marco3

# ------------------------------------------------------------------------------ coyunturas en reposo
CA, PZ, PE, CU = V(0, .640, .020), V(0, .700, .020), V(0, 1.020, .030), V(0, 1.385, .085)          # cadera, barriga, pecho, cuello
HOM, COD, MUN = V(.455, 1.240, .125), V(.640, 1.015, .085), V(.632, .775, .225)                   # hombro, codo, muñeca (lado D)
CAD, ROD, TOB, BOL = V(.205, .590, .030), V(.268, .368, .168), V(.250, .135, .012), V(.268, .048, .170)          # cadera, rodilla, tobillo, bola del pie
CO, RC, AX, EX = V(0, 1.03, -.040), .600, .570, 2.40            # el caparazón: centro, radio, medio ancho y qué tan de barril es
EM = 2.05                                                       # tamaño de las manos
esp = lambda p, s: np.asarray(p, float)*V(s, 1, 1)
ZP = {}          # ejes de manos en reposo, para el actor
PSAL = [0.0, 0.0, 0.0]                                          # dónde cuelga el salero

# ------------------------------------------------------------------------------ el caparazón
NC = 7; BAJA = [.0125*i for i in range(NC)]                     # cada lámina va por debajo de la anterior
ATRAS = [70 + 9.6*i for i in range(6)] + [184.0]                # borde de atrás de cada una, parado (grados desde arriba hacia la espalda)
ANCHO = [None] + [42.0]*5 + [80.0]
GIRA = [-68.0 + 27.3*i for i in range(6)] + [80.0]              # cuánto gira cada una para cerrar la bola
def frente_s(x): return -25.0 + 37.0*math.exp(-(abs(x)/.258)**4)          # el escote del cuello en la primera
def con_(phi, s, h=0.0, baja=0.0):
    """Punto y normal del caparazón: phi = grados desde arriba hacia atrás; s = -1 a 1 de costado a costado."""
    k = 1 - baja/RC; a, R = AX*k, RC*k; x = a*math.sin(max(-1, min(1, s))*math.pi/2*.985); q = abs(x)/a; r = R*(1 - q**EX)**(1/EX); f = math.radians(phi); rad = V(0, math.cos(f), -math.sin(f)); n = uni(X*math.copysign(q**(EX - 1)/a, x) + rad*(max(1e-6, r/R)**(EX - 1)/R)); return CO + X*x + rad*r + n*h, n
def caparazon(m):
    m.pieza('Coraza', CO, NOMBRE); S_ = np.linspace(-1, 1, 23)
    for l, s in LADOS:          # las bisagras: tapan la punta de todas las láminas y son los cubos de la rueda
        c = CO + X*s*(AX - .012); n = X*s; disco(m, c + n*.012, n, .150, .030, ACERO, 'Acero', n=18, col_canto=AC3, bisel=.35); aro(m, c + n*.040, n, .138, .014, OR1, 'Oro', n=18, n2=6); f = lambda x, y, h, c=c, n=n, s=s: c + n*(.042 + h) + Y*y - Z*s*x
        calco(m, f, estrella_(.104, .50, 8), lambda q, nn: TU2, 'Mascara', h=.010, borde=TU3, centro=(0, 0)); disco(m, c + n*.058, n, .038, .014, OR1, 'Oro', n=10, col_canto=OR2, bisel=.5); [remache(m, f(.120*math.cos(a), .120*math.sin(a), .0), n, .011) for a in (TAU*(i + .5)/8 for i in range(8))]
    for i in range(NC):
        m.pieza(f'Concha{i}', CO, 'Coraza'); b = BAJA[i]; at = ATRAS[i]; fr = (lambda x: frente_s(x)) if i == 0 else (lambda x, a=at - ANCHO[i]: a); nf = (12, 6)[1 <= i <= 5]; U = np.linspace(0, 1, nf)
        xs = [AX*math.sin(s*math.pi/2*.985) for s in S_]; Q = [[con_(fr(x) + (at - fr(x))*u, s, 0, b) for s, x in zip(S_, xs)] for u in U]; P = np.array([[q[0] for q in f] for f in Q]); N = np.array([[q[1] for q in f] for f in Q])
        def col(c, n, u, v, i=i): q = acero(c, n)*(1.0 if int(v*22) % 2 else .925); return mz(q, AC4, .55) if (u > .80 and 1 <= i <= 5 and int(v*44) % 2 == 0 and 0) else q
        pano(m, P - N*.022, N, .022, col, 'Acero', dorso=AC4, borde=AC3, jit=.035); G = lambda ph, s, h=.0, b=b: con_(ph, s, h, b)
        borde = lambda f_, r, col=ORO, mat='Oro', a=-.955, z=.955: ribete(m, [G(f_(AX*math.sin(s*math.pi/2*.985)), s, .001)[0] for s in np.linspace(a, z, 25)], r, col, mat, puntas=False)
        borde(lambda x: at - .9, .0125 if i in (0, 6) else .0100)
        if i == 0: borde(lambda x: frente_s(x) + .8, .0165)
        if 1 <= i <= 5:          # bandas: una fila de placas alargadas con su remache
            for j in range(-5, 6):
                s = j*.158; cc = at - 7.2; f = lambda x, y, h, s=s, cc=cc, G=G: G(cc + y, s + x, h)[0]; calco(m, f, [(-.066, -3.6), (.066, -3.6), (.066, 2.2), (0, 3.6), (-.066, 2.2)], lambda c, n, j=j: acero(c, n)*(1.04 - .06*(j % 2)), 'Acero', h=.011, borde=AC3, centro=(0, 0), jit=.035, pasos=(1.0, .5, .1))
            for j in range(-3, 4):          # lo que solo se ve cuando está hecho bola: placas largas, con su remache
                s = j*.262; cc = at - 25.5; f = lambda x, y, h, s=s, cc=cc, G=G: G(cc + y, s + x, h)[0]; calco(m, f, [(-.108, -9.5), (.108, -9.5), (.118, -7.5), (.118, 7.5), (.108, 9.5), (-.108, 9.5), (-.118, 7.5), (-.118, -7.5)], lambda c, n, j=j: acero(c, n)*(1.05 - .07*(j % 2)), 'Acero', h=.0095, borde=AC3, centro=(0, 0), jit=.03, pasos=(1.0, .5, .1)); p, n = G(cc, s, .006); m.gema(p, n, .013, .005, AC0, 'Acero', n=6)
        else:          # escudos: placas hexagonales, como la de un armadillo de verdad
            F_ = np.arange(-14, 66, 12.6) if i == 0 else np.arange(126, 180, 12.6); tam = (.105, 7.0)
            for a_, ph in enumerate(F_):
                for j in range(-5, 6):
                    s = (j + .5*(a_ % 2))*.182; x = AX*math.sin(max(-1, min(1, s))*math.pi/2*.985)
                    if abs(s) > .90 or (i == 0 and ph - 8.5 < frente_s(abs(x) - .02)): continue
                    f = lambda x_, y, h, s=s, ph=ph, G=G: G(ph + y, s + x_, h)[0]; me = abs(s) < .10; oroo = me and ((i == 0 and a_ == 4) or (i == 6 and a_ == 2)); calco(m, f, hexa(*tam), (lambda c, n: oro(c, n)) if oroo else (lambda c, n, q=a_*3 + j: acero(c, n)*(1.05 - .045*(q % 3))), 'Oro' if oroo else 'Acero', h=.016 if oroo else .012, borde=OR2 if oroo else AC3, centro=(0, 0), jit=.04, pasos=(1.0, .5, .1))
                    if oroo: p, n = G(ph, s, .018); m.gema(p, n, .024, .016, TU1, 'Mascara', n=8)
    m.pieza('Nucleo', CO, 'Coraza', .002); bola(m, CO, (.50, .52, .52), AC5, 'Tinta', n=14, eje=X, jit=.02)          # lo oscuro de adentro: solo se ve por las rendijas mientras se cierra

# ------------------------------------------------------------------------------ tronco
def elipse(y, a, b, z=0.0, n=24, p=2.2): return ovalo((0, y, z), X, Z, a, b, n=n, p=p)
TR = Masa(elip(V(0, .845, .045), (.418, .335, .395)), (elip(V(0, 1.140, .035), (.385, .270, .320)), .10))
def frente_t(x, y, h=0.0): return TR.rayo(V(x*.45, y*.75 + .24, .0), uni(V(x*1.35, (y - .96)*.55, 1)), .9, h)
def densa(L, paso=.0262):
    """Las mismas secciones, pero con una fila por cada anillito de la malla."""
    y = np.arange(math.floor(L[0][0]/paso)*paso, L[-1][0] + paso*.99, paso); return [elipse(q, *[float(np.interp(q, [a[0] for a in L], [a[i] for a in L])) for i in (1, 2, 3)], n=48) for q in y]
def torso(m):
    m.pieza('Cadera', CA, NOMBRE); m.loft(densa(((.515, .130, .120, .0), (.535, .235, .205, .005), (.575, .320, .285, .012), (.625, .365, .330, .022), (.680, .388, .352, .032))), lambda u, k, c, n: malla_cota(c, n), 'Acero', jit=.03)
    m.pieza('Panza', PZ, 'Cadera'); m.loft(densa(((.660, .372, .342, .030), (.690, .396, .366, .036), (.760, .412, .386, .044), (.850, .416, .392, .048), (.940, .408, .378, .046), (1.020, .392, .352, .042), (1.060, .374, .330, .038))), lambda u, k, c, n: malla_cota(c, n), 'Acero', jit=.03)
    m.pieza('Pecho', PE, 'Panza'); m.loft(densa(((.990, .376, .334, .040), (1.050, .392, .342, .040), (1.140, .394, .330, .036), (1.230, .378, .296, .036), (1.300, .330, .245, .048), (1.355, .245, .190, .070), (1.395, .165, .150, .088))), lambda u, k, c, n: malla_cota(c, n), 'Acero', jit=.03)
    # sobreveste: tela turquesa con ribete y su sello (él mismo, hecho bola, con corona)
    def tira(pieza, y0, y1, nf):
        m.act = pieza; w = lambda y: float(np.interp(y, (.60, .72, .90, 1.05, 1.20, 1.33), (.200, .222, .240, .236, .205, .165))); X_ = np.linspace(-1, 1, 11); Y0 = np.linspace(y0, y1, nf); P = np.array([[frente_t(x*w(y), y, .004 - (.013 if i == 0 and pieza == 'Pecho' else 0)) for x in X_] for i, y in enumerate(Y0)]); N = np.array([[TR.normal(p) for p in f] for f in P]); pano(m, P, N, .012, lambda c, n, u, v: tela()(c, n), 'Tela', dorso=TU4, borde=TU2, jit=.04)
        for s in (0, -1): ribete(m, [P[i][s] + N[i][s]*.008 for i in range(nf)], .0085, puntas=False)
        return P, N
    tira('Panza', .640, 1.035, 8); P, N = tira('Pecho', 1.005, 1.330, 7); ribete(m, [p + n*.010 for p, n in zip(P[-1], N[-1])], .0095, puntas=False)
    m.act = 'Panza'; c0 = (0, .860); f = lambda x, y, h: frente_t(x, c0[1] + y, .017 + h); calco(m, f, [(.108*math.cos(a), .108*math.sin(a)) for a in (TAU*i/22 for i in range(22))], lambda c, n: oro(c, n), 'Oro', h=.009, borde=OR2, centro=(0, 0)); calco(m, f, [(.080*math.cos(a), .080*math.sin(a)) for a in (TAU*i/18 for i in range(18))], lambda c, n: TU3, 'Tela', h=.013, borde=OR3, hundido=0, centro=(0, 0))
    calco(m, f, [(.060*math.cos(a), .060*math.sin(a)) for a in (TAU*i/18 for i in range(18))], lambda c, n: acero(c, n + V(0, .25, 0)), 'Acero', h=.020, borde=AC3, centro=(0, 0), hundido=-.006)          # él mismo, hecho bola
    for k in (-.78, -.40, 0, .40, .78): m.tubo([f(.058*k*math.cos(t), .058*math.sin(t), .0215 + .005*math.cos(t)*(1 - k*k*.6)) for t in np.radians(np.linspace(-84, 84, 7))], [.0030] + [.0042]*5 + [.0030], AC4, 'Acero', n=4, jit=.02)
    [calco(m, f, [(s*x, y) for x, y in ((.030, .048), (.052, .034), (.064, .082))], lambda c, n: PI1, 'Piel', h=.018, borde=PI2, centro=(s*.049, .055)) for s in (1, -1)]; calco(m, f, [(x*.52, y*.62 + .010) for x, y in ((-.115, .205), (-.150, .325), (-.070, .262), (0, .360), (.070, .262), (.150, .325), (.115, .205))], lambda c, n: oro(c, n), 'Oro', h=.010, borde=OR2, centro=(0, .170))
    cinto(m); faldon(m)
    m.pieza('Cuello', CU, 'Pecho')
    for i, (y, r, z) in enumerate(((1.360, .198, .082), (1.415, .176, .100), (1.468, .160, .118))): m.loft([ovalo(V(0, y + d, z + d*.3), X, Z, r + e, (r + e)*.94, n=18) for d, e in ((-.010, -.030), (-.012, .004), (.026, -.002), (.052, -.016), (.054, -.045))], ACERO, 'Acero', jit=.03); ribete(m, list(ovalo(V(0, y - .012, z - .004), X, Z, r + .004, (r + .004)*.94, n=18)), .0085, cierra=True)

def cinto(m):
    m.pieza('Cinto', V(0, .665, .025), 'Cadera'); m.loft([elipse(y, a, b, .030) for y, a, b in ((.632, .372, .340), (.634, .398, .368), (.665, .410, .380), (.696, .408, .378), (.698, .384, .352))], CUERO, 'Cuero', (False, False), jit=.035); [remache(m, V(math.sin(a)*.414, .665, .030 + math.cos(a)*.384), V(math.sin(a), 0, math.cos(a)), .013) for a in np.radians([-150, -115, -80, -52, 52, 80, 115, 150, 180])]
    c = V(0, .665, .414); m.caja(c, X, Y, Z, (.070, .052, .012), ORO, 'Oro', b=.5); m.caja(c + Z*.010, X, Y, Z, (.048, .032, .010), VN2, 'Cuero', b=.4); m.caja(c + V(.012, 0, .020), X, Y, Z, (.040, .008, .007), OR1, 'Oro', b=.4)
    # bolsa de cuero a su derecha, salero a su izquierda («por si acaso»)
    a = math.radians(47); o = V(math.sin(a), 0, math.cos(a)); la = V(math.cos(a), 0, -math.sin(a)); b = V(math.sin(a)*.425, .600, .030 + math.cos(a)*.395); m.caja(b, la, Y, o, (.056, .052, .032), CUERO, 'Cuero', b=.6); m.loft([biselada(b + Y*y + o*z, la, Y, .058*w, .010, .4) for y, z, w in ((.040, .010, 1), (.034, .040, 1.0))], CUERO, 'Cuero'); m.loft([np.array([b + la*x*.060 + Y*(.050 - .070*y - .020*(1 - abs(x))*y) + o*(.034 + .004*y) for x, y in ((-1, 0), (1, 0), (1, 1), (0, 1.35), (-1, 1))]) + o*h for h in (0, .009)], VN1, 'Cuero'); m.gema(b + o*.046 - Y*.038, o, .012, .008, OR1, 'Oro', n=7)
    a = math.radians(-47); o = V(math.sin(a), 0, math.cos(a)); la = V(math.cos(a), 0, -math.sin(a)); b = V(math.sin(a)*.440, .640, .030 + math.cos(a)*.410); m.pieza('Salero', b, 'Cinto'); PSAL[:] = b; m.tubo([b, b - Y*.030], [.006, .006], VN2, 'Cuero', n=5); ks_ = 1.38; q = lambda y, r: ovalo(b + Y*(y*ks_ + .012), X, Z, r*ks_, r*ks_, n=10, p=2.0)
    m.loft([q(-.145, .030), q(-.142, .036), q(-.105, .038), q(-.070, .030), q(-.066, .026)], lambda u, k, c, n: SAL if c[1] < b[1] - .125 else mz(VIDRIO, SAL, .25), 'Vidrio', jit=.02); m.loft([q(-.068, .028), q(-.066, .033), q(-.044, .032), q(-.030, .022), q(-.026, .008)], ACERO, 'Acero', jit=.02); [m.gema(b + V(.019*math.cos(t), -.026, .019*math.sin(t)), Y, .0060, .0020, NEGRO, 'Tinta', n=5) for t in (TAU*i/5 for i in range(5))]; o_ = o; [m.tubo([b + Y*y1 + o_*.053 + la*x1, b + Y*y2 + o_*.053 + la*x2], [.0042, .0042], TINTA_, 'Tinta', n=4, jit=0) for (x1, y1), (x2, y2) in zip(((.016, -.118), (-.004, -.112), (-.014, -.124), (.012, -.142), (.012, -.156), (-.004, -.166)), ((-.004, -.112), (-.014, -.124), (.012, -.142), (.012, -.156), (-.004, -.166), (-.016, -.160)))]
FA = [V(0, .640, .412), V(0, .510, .430), V(0, .385, .432)]
def faldon(m):
    """La punta de la sobreveste, que cuelga entre las piernas: termina en almenas, como un castillo. A los lados, escarcelas de acero."""
    for i in range(3):
        m.pieza(f'Faldon{i}', FA[i], 'Cinto' if i == 0 else f'Faldon{i - 1}'); y0 = FA[i][1]; y1 = FA[i + 1][1] if i < 2 else .285; w = lambda y: .200 + .045*(.64 - y)/.36; X_ = np.linspace(-1, 1, 9); T = np.linspace(y0 + (.012 if i else 0), y1, 4); P = np.array([[V(x*w(y), y, FA[0][2] + .020*(1 - ((y - .46)/.2)**2) - .050*x*x) for x in X_] for y in T]); N = np.array([[uni(V(x*.5, .05, 1)) for x in X_] for _ in T]); pano(m, P - N*.006, N, .012, lambda c, n, u, v: tela()(c, n), 'Tela', dorso=TU4, jit=.04)
        for s in (0, -1): ribete(m, [P[k][s] for k in range(4)], .0085, puntas=False)
        if i == 2:
            for x0, x1 in ((-1, -.62), (-.24, .24), (.62, 1)): X2 = np.linspace(x0, x1, 3); Q = np.array([[V(x*w(y), y, FA[0][2] - .030 - .050*x*x + .012) for x in X2] for y in (.288, .240)]); pano(m, Q - V(0, 0, .006), np.tile(uni(V(0, .05, 1)), (2, 3, 1)), .012, lambda c, n, u, v: tela()(c, n), 'Tela', dorso=TU4, jit=.04); ribete(m, [Q[0][0], Q[1][0], Q[1][-1], Q[0][-1]], .0085, puntas=False)
    for l, s in LADOS:
        a = math.radians(s*72); o = V(math.sin(a), 0, math.cos(a)); la = V(math.cos(a), 0, -math.sin(a)); b = V(math.sin(a)*.400, .640, .030 + math.cos(a)*.370); m.pieza('Escarcela' + l, b, 'Cinto')
        for i in range(3): y = .635 - .062*i; w = .098 - .008*i; c = V(0, y, 0) + (b - Y*b[1]) + o*(.030 - .006*i + .010*i); P = np.array([[c + la*w*x - Y*(.078*t + (.020 if i == 2 else .0)*(1 - abs(x))*t) + o*(.022*t - .030*x*x) for x in np.linspace(-1, 1, 7)] for t in (0, .5, 1)]); N = np.array([[uni(o + la*x*.55 + Y*.2) for x in np.linspace(-1, 1, 7)]]*3); pano(m, P, N, .013, lambda q, n, u, v: acero(q, n), 'Acero', dorso=AC4, borde=AC3, jit=.035); ribete(m, [p + n*.007 for p, n in zip(P[-1], N[-1])], .0075, puntas=False); remache(m, c - Y*.020 + o*.014, o, .012)

# ------------------------------------------------------------------------------ brazos y piernas
def _tramo(a, d, L, lado, n=14, p=2.2): return lambda t, r, r2=None: ovalo(a + d*L*t, *(lambda e: (e, np.cross(d, e)))(uni(lado - d*np.dot(lado, d))), r, r if r2 is None else r2, n=n, p=p)
def anillos(k): return lambda u, i, c, n: PI3 if (u*k) % 1 > .86 else piel(c, n)
def brazo(m, l, s):
    H, C, W = (esp(p, s) for p in (HOM, COD, MUN)); db, da = uni(C - H), uni(W - C); lb, la = float(np.linalg.norm(C - H)), float(np.linalg.norm(W - C)); e = EM
    # hombrera de tres láminas con su rodela
    m.pieza('Hombro' + l, H, 'Pecho'); bola(m, H, (.112, .108, .112), PIEL, 'Piel', n=12); ax = uni(V(s*.80, .58, .10)); S_, N_ = marco(ax, Z)
    for i, (r, a0, a1) in enumerate(((.142, 0, 74), (.158, 0, 58), (.172, 0, 38))):
        T = np.linspace(4, a1, 6); P = np.array([[H + V(s*.012, .004, 0) + r*(ax*math.cos(math.radians(t)) + (S_*math.cos(g) + N_*math.sin(g))*math.sin(math.radians(t))) for g in (TAU*(k + .5)/20 for k in range(20))] for t in T]); N = np.array([[uni(p - H - V(s*.012, .004, 0)) for p in f] for f in P]); pano(m, P - N*.014, N, .014, lambda c, n, u, v: acero(c, n), 'Acero', cv=True, dorso=AC4, borde=AC3, jit=.03); ribete(m, list(P[-1]), .0085, cierra=True)
    remache(m, H + V(s*.012, .004, 0) + ax*.172, ax, .030); c = H + V(s*.075, -.012, .158); n = uni(V(s*.35, .05, 1)); disco(m, c, n, .058, .012, ACERO, 'Acero', n=14, col_canto=AC3, bisel=.4); aro(m, c + n*.010, n, .052, .0062, OR1, 'Oro', n=14, n2=5); m.gema(c + n*.012, n, .020, .012, TU1, 'Mascara', n=8)
    f = _tramo(H, db, lb, Z); m.pieza('Brazo' + l, H, 'Hombro' + l); m.ejes['Brazo' + l] = marco3(db, Z); m.loft([f(t, r) for t, r in ((-.02, .080), (.20, .088), (.45, .088), (.72, .078), (1.02, .068))], anillos(4.0), 'Piel', jit=.035)
    m.loft([f(t, r) for t, r in ((.28, .090), (.285, .098), (.60, .094), (.72, .088), (.725, .078))], ACERO, 'Acero', jit=.03); [ribete(m, list(f(t, r)), .0072, cierra=True) for t, r in ((.29, .099), (.71, .090))]
    f = _tramo(C, da, la, Z); m.pieza('Antebrazo' + l, C, 'Brazo' + l); m.ejes['Antebrazo' + l] = marco3(da, Z); m.loft([f(t, r) for t, r in ((-.08, .058), (.05, .070), (.25, .074), (.60, .066), (1.0, .056))], anillos(3.0), 'Piel', jit=.035)
    m.loft([f(t, r) for t, r in ((.22, .076), (.225, .088), (.45, .092), (.72, .080), (.95, .078), (1.03, .088), (1.035, .070))], ACERO, 'Acero', jit=.03); [ribete(m, list(f(t, r)), .0078, cierra=True) for t, r in ((.23, .089), (1.03, .089))]; o = uni(V(s*.85, .15, -.45)); banda(m, [C + da*la*t + o*r for t, r in ((.24, .089), (.45, .093), (.72, .081), (1.0, .084))], [o]*4, .012, .010, ORO, 'Oro')
    c = C + uni(uni(C - H) - uni(W - C))*.034; n = uni(V(s*.80, .10, -.60)); bola(m, c + n*.022, (.078, .046, .078), ACERO, 'Acero', n=14, eje=n, filas=(-.95, -.4, .2, .65, .95)); aro(m, c + n*.030, n, .080, .0085, OR1, 'Oro', n=16, n2=6); m.gema(c + n*.066, n, .020, .034, OR1, 'Oro', n=8)          # codera
    # mano: guante de cuero, nudillos de acero y tres garras de cavar
    fd = da; n0 = uni(V(-s, 0, 0) - fd*np.dot(V(-s, 0, 0), fd)); wd = np.cross(fd, n0); sg = 1 if np.dot(wd, Z) > 0 else -1; ZP['mano' + l] = dict(d=fd, n=n0, w=wd, sg=sg); m.pieza('Mano' + l, W, 'Antebrazo' + l); P = lambda a, b, c: W + (fd*a + n0*b + wd*c)*e
    m.loft([ovalo(P(a, 0, 0), wd, n0, r*e, h*e, n=12, p=2.5) for a, r, h in ((-.008, .026, .023), (.008, .0345, .0255), (.028, .0400, .0265), (.048, .0395, .0240), (.057, .033, .019))], CUERO, 'Cuero', jit=.03); m.loft([ovalo(P(a, -.004 - z, 0), wd, n0, r*e, h*e, n=12, p=2.5) for a, r, h, z in ((.004, .024, .020, .004), (.010, .034, .0245, .005), (.030, .037, .0250, .006), (.040, .030, .020, .006))], ACERO, 'Acero', jit=.03)
    fl = math.radians(12); m.pieza('Dedos' + l, P(.050, 0, 0), 'Mano' + l); yb = P(.048, 0, 0) + (fd*math.cos(fl) + n0*math.sin(fl))*.034*e
    for j in (-1, 0, 1): a = P(.046, 0, 0) + wd*j*.0245*e; b = a + (fd*math.cos(fl) + n0*math.sin(fl) + wd*j*.07)*.038*e; m.tubo([a, mz(a, b, .5), b], [.0148*e, .0142*e, .0134*e], PIEL, 'Piel', n=8, jit=.03); m.caja(mz(a, b, .45) - n0*.0110*e, wd, fd, -n0, (.0125*e, .0125*e, .0050*e), ACERO, 'Acero', b=.5)
    m.pieza('Yemas' + l, yb, 'Dedos' + l); g2 = math.radians(28)
    for j in (-1, 0, 1): a = yb + wd*(j*.0270)*e; d = uni(fd*math.cos(g2) + n0*math.sin(g2) + wd*j*.05); m.tubo([a - d*.006*e, a + d*.010*e], [.0128*e, .0122*e], PIEL, 'Piel', n=8); m.mechon(a + d*.004*e, d, (.058 if j == 0 else .050)*e, .0128*e, .0112*e, CR2, CR0, arriba=-n0, dobla=n0*.42, mat='Cuero', quilla=.8, perfil=((0, .9), (.25, 1), (.62, .68), (1, 0)), jit=.03)          # garras
    pb = P(.014, .004, .032*sg); m.pieza('Pulgar' + l, pb, 'Mano' + l); pd = uni(fd*.62 + wd*sg*.70 + n0*.35); m.tubo([pb - pd*.010*e, pb + pd*.018*e, pb + uni(pd + fd*.3)*.034*e], [.0160*e, .0152*e, .0125*e], PIEL, 'Piel', n=8, jit=.03); m.mechon(pb + uni(pd + fd*.3)*.028*e, uni(pd + fd*.4), .040*e, .0116*e, .0104*e, CR2, CR0, arriba=-n0, dobla=fd*.35, mat='Cuero', quilla=.8, perfil=((0, .9), (.25, 1), (.62, .68), (1, 0)), jit=.03)

def pierna(m, l, s):
    H, K, A, B = (esp(p, s) for p in (CAD, ROD, TOB, BOL)); dm, dc = uni(K - H), uni(A - K); lm, lc = float(np.linalg.norm(K - H)), float(np.linalg.norm(A - K))
    f = _tramo(H, dm, lm, X, 16); m.pieza('Muslo' + l, H, 'Cadera'); m.ejes['Muslo' + l] = marco3(dm, X); m.loft([f(t, r) for t, r in ((-.25, .110), (.0, .140), (.30, .146), (.65, .126), (1.05, .098))], lambda u, k, c, n: malla_cota(c, n), 'Acero', jit=.03); m.loft([f(t, r) for t, r in ((.30, .148), (.31, .156), (.62, .142), (.90, .120), (.91, .106))], ACERO, 'Acero', jit=.03); [ribete(m, list(f(t, r)), .0085, cierra=True) for t, r in ((.31, .157), (.89, .121))]
    kp = uni(uni(K - H) - uni(A - K)*.80 + V(s*.10, .10, .30)); c = K + kp*.030; m.pieza('Rodilla' + l, K, 'Muslo' + l); ey = uni(Y - kp*np.dot(Y, kp)); ex = np.cross(ey, kp); bola(m, c, (.108, .104, .070), ACERO, 'Acero', n=16, eje=ey, filas=(-.95, -.70, -.25, .25, .70, .95), p=2.4); g = lambda x, y, h: c + (ex*x + ey*y) + kp*(.072*math.sqrt(max(0, 1 - (x/.11)**2 - (y/.106)**2)) + h)
    calco(m, g, estrella_(.066, .52, 8), lambda q, n: oro(q, n), 'Oro', h=.011, borde=OR2, centro=(0, 0)); m.gema(g(0, 0, .008), kp, .024, .016, TU1, 'Mascara', n=8); o = X*s; m.loft([ovalo(c + o*(.088 + .010*i) - kp*.02, uni(ey), uni(kp), r, r*.95, n=12) for i, r in ((0, .062), (1, .074), (2, .070), (3, .040))], ACERO, 'Acero')
    f = _tramo(K, dc, lc, X, 16); m.pieza('Canilla' + l, K, 'Muslo' + l); m.ejes['Canilla' + l] = marco3(dc, X); m.loft([f(t, r) for t, r in ((-.10, .084), (.10, .094), (.40, .096), (.75, .080), (1.0, .072))], anillos(3.0), 'Piel', jit=.035); m.loft([f(t, r) for t, r in ((.20, .096), (.21, .108), (.45, .114), (.72, .098), (.95, .088), (1.04, .098), (1.05, .080))], ACERO, 'Acero', jit=.03); [ribete(m, list(f(t, r)), .0085, cierra=True) for t, r in ((.215, .109), (1.04, .099))]
    ad = uni(Z - dc*np.dot(Z, dc)); banda(m, [K + dc*lc*t + ad*r for t, r in ((.23, .110), (.45, .116), (.72, .100), (1.0, .094))], [ad]*4, .013, .010, ORO, 'Oro')
    # escarpe de láminas, abierto adelante para las garras
    fz = uni(V(s*.10, 0, 1)); ld = uni(np.cross(Y, fz)); q = lambda z, a, b, y, n=14: ovalo(V(A[0], y, A[2]) + fz*z, ld, Y, a, b, n=n, p=2.6); zb = float(np.dot(B - A, fz)); m.pieza('Pie' + l, A, 'Canilla' + l); m.loft([q(z, a, b, y) for z, a, b, y in ((-.098, .046, .036, .050), (-.080, .070, .052, .056), (-.030, .086, .070, .074), (.030, .092, .074, .078), (.090, .098, .062, .066), (zb + .010, .100, .052, .056))], lambda u, k, c, n: VN2 if c[1] < .016 else piel(c, n), 'Piel', jit=.03)
    for i, (z, a, b, y) in enumerate(((-.010, .092, .080, .082), (.048, .098, .078, .078), (.104, .104, .068, .070))): m.loft([q(z + d, a + e_, b + e_, y) for d, e_ in ((-.012, -.004), (-.010, .008), (.045, .010), (.070, .004), (.072, -.010))], lambda u, k, c, n: acero(c, n) if c[1] > .030 else VN2, 'Acero', jit=.03); m.tubo([x_ for x_ in q(z + .066, a + .006, b + .006, y, 18) if x_[1] > .030], [.0072]*sum(1 for x_ in q(z + .066, a + .006, b + .006, y, 18) if x_[1] > .030), OR1, 'Oro', n=5) if 0 else None
    m.pieza('Punta' + l, B, 'Pie' + l); q2 = lambda z, a, b, y: ovalo(V(B[0], y, B[2]) + fz*z, ld, Y, a, b, n=14, p=2.6); m.loft([q2(z, a, b, y) for z, a, b, y in ((-.030, .098, .050, .054), (.020, .102, .046, .050), (.060, .090, .036, .040), (.080, .060, .022, .028))], lambda u, k, c, n: VN2 if c[1] < .014 else piel(c, n), 'Piel', jit=.03); m.loft([q2(z, a, b, y) for z, a, b, y in ((-.034, .100, .052, .054), (-.032, .110, .062, .060), (.030, .110, .056, .056), (.050, .100, .046, .050), (.052, .088, .034, .044))], lambda u, k, c, n: acero(c, n) if c[1] > .030 else VN2, 'Acero', jit=.03)
    for j in (-1, 0, 1): b = V(B[0], .034, B[2]) + fz*.062 + ld*j*.056; m.mechon(b, uni(fz + ld*j*.20 + Y*.10), .098 if j == 0 else .086, .0260, .0220, CR2, CR0, arriba=Y, dobla=V(0, -.42, 0), mat='Cuero', quilla=.7, perfil=((0, .9), (.25, 1), (.62, .68), (1, 0)), jit=.03)

# ------------------------------------------------------------------------------ cola de maza
NK, LK = 8, .132; CR_ = V(0, .690, -.470); DK = [uni(v) for v in (V(0, -.62, -.78), V(0, -.70, -.70), V(0, -.62, -.78), V(0, -.42, -.90), V(0, -.14, -.99), V(0, .16, -.98), V(0, .42, -.90), V(0, .60, -.80))]; PK = [CR_]; [PK.append(PK[-1] + d*LK*(1 - .02*i)) for i, d in enumerate(DK)]
RK = (.138, .124, .110, .097, .085, .074, .065, .058, .052); MAZA = PK[-1] + DK[-1]*.085
def cola(m):
    for i in range(NK):
        a, e, d = PK[i], PK[i + 1], DK[i]; L = float(np.linalg.norm(e - a)); f = _tramo(a, d, L, X, 14); r0, r1 = RK[i], RK[i + 1]; m.pieza(f'Cola{i}', a, 'Cadera' if i == 0 else f'Cola{i - 1}'); m.ejes[f'Cola{i}'] = marco3(d, X); m.loft([f(t, r) for t, r in ((-.16, r0*.80), (.10, r0*.92), (.60, r1*.94), (1.10, r1*.82))], PIEL, 'Piel', jit=.03)
        m.loft([f(t, r) for t, r in ((.02, r0*.92), (.05, r0*1.08), (.50, mz(r0, r1, .5)*1.12), (.84, r1*1.16), (.86, r1*.95))], lambda u, k, c, n: acero(c, n)*(1.0 if k % 2 else .93), 'Acero', jit=.03); ribete(m, list(f(.83, r1*1.17)), .0078, ORO if i % 2 else ACERO, 'Oro' if i % 2 else 'Acero', cierra=True)
    m.pieza('Maza', PK[-1], f'Cola{NK - 1}'); d = DK[-1]; c = MAZA; bola(m, c, (.100, .100, .100), ORO, 'Oro', n=14, eje=d, filas=(-.96, -.70, -.25, .25, .70, .96)); aro(m, c - d*.082, d, .062, .014, AC1, 'Acero', n=14); S_, N_ = marco(d, Y); aro(m, c, d, .099, .011, AC2, 'Acero', n=18)
    for o in [d] + [uni(S_*math.cos(g) + N_*math.sin(g)) for g in (TAU*i/6 for i in range(6))] + [uni(d*.72 + S_*math.cos(g) + N_*math.sin(g)) for g in (TAU*(i + .5)/6 for i in range(6))] + [uni(d*-.62 + S_*math.cos(g) + N_*math.sin(g)) for g in (TAU*(i + .5)/6 for i in range(6))]: m.tubo([c + o*.088, c + o*.112, c + o*.150], [.0250, .0215, .0060], ACERO, 'Acero', n=7, jit=.03)

def cuerpo(m):
    torso(m); caparazon(m); cola(m)
    for l, s in LADOS: brazo(m, l, s); pierna(m, l, s)
