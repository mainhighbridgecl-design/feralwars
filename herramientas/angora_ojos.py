"""Los ojos del Angora: uno de ámbar (D, su izquierda) y uno de hielo (I, su derecha).

Los primeros eran redondos, con un aro claro alrededor y el párpado de otro color: a Rober le parecieron «de sapo» dos veces (28 y 29-dic-2026). Lo que hacía el sapo y cómo queda ahora:
  se veía el iris entero, redondo     ->  almendra con las dos puntas afiladas, y el color la llena de lado a lado: arriba lo corta el párpado y abajo el borde
  párpado gris en forma de cúpula     ->  del mismo pelo de la cara, con su línea oscura gruesa y la ceja encima
  aro claro y bola salida             ->  sin aro; reborde oscuro hundido, y el globo asoma menos
  raya finita en el medio             ->  pupila ancha de gato, con volumen
El color va tallado como una piedra, en facetas de siete tonos (así brilla distinto en cada cara), lo mismo que los ojos que ya se eligen en el juego.
"""
import math
import numpy as np
from prismas import *
from raton_ladron import tela
from angora_pelo import W0, W1, W2, W3, W4, W5, W6

Y = V(0, 1, 0); LUZ1 = V(1, 1, 1)
U0, U1, U2 = (rgb(c) for c in ('#5b4c6d', '#2b2037', '#130c1b'))
# del brillo de abajo al borde en sombra
AMBAR = ('#fff3a0', '#ffd84a', '#ffb51f', '#f58b0c', '#cf6206', '#8f3c08', '#4f1f0a')
HIELO = ('#d2fbff', '#86e9ff', '#3fc4ff', '#1896f5', '#0f66cf', '#123f93', '#121f55')
R_OJO, ASOMA, INCLINA = .172, .0265, .25                         # radio del globo, cuánto asoma de la cara, y cuánto sube la almendra hacia la oreja
AIRE = .0245                                                    # a qué altura del globo va el párpado: debajo caben la pupila grande y los brillos
ALMENDRA = ((43, 1.5), (35, 12.5), (23.5, 20.5), (9.5, 24.6), (-5, 24.4), (-18.5, 19.4), (-30, 9.6), (-41.5, -5.5), (-31, -11.8), (-18, -17.2), (-4, -20.4), (10, -20.6), (23, -16.4), (34, -8.2))
NOMBRES = [f'Ambar{k}' for k in range(7)] + [f'Hielo{k}' for k in range(7)]                          # materiales con luz propia

def materiales(m):
    for nom, L in (('Ambar', AMBAR), ('Hielo', HIELO)):
        for k, h in enumerate(L): c = rgb(h); m.material(f'{nom}{k}', tuple(c*.12), emis=tuple(float(q) for q in c), fuerza=1.0, rug=.4)

class Globo:
    """Un ojo visto en grados: x hacia la oreja, y hacia arriba."""
    def __init__(g, m, sg, p): g.m, g.sg, g.l = m, sg, 'D' if sg > 0 else 'I'; g.n = uni(V(sg*.43, .055, 1)); g.R = R_OJO; g.c = p + g.n*(ASOMA - R_OJO); g.s = uni(np.cross(Y, g.n)); g.u = np.cross(g.n, g.s); g.t = 'Ambar' if sg > 0 else 'Hielo'
    def d(g, x, y): x, y = math.radians(x*g.sg), math.radians(y); return g.n*math.cos(x)*math.cos(y) + g.s*math.sin(x)*math.cos(y) + g.u*math.sin(y)
    def q(g, x, y, r): return g.c + g.d(x, y)*(g.R + r)
    def dp(g, x, y): x, y = math.radians(x*g.sg), math.radians(y); return g.s*math.sin(x) + (g.n*math.cos(y) + g.u*math.sin(y))*math.cos(x)       # para lo que gira de costado: párpados
    def cara(g, P, mat, c=LUZ1): P = np.array(P); no = np.cross(P[2] - P[0], P[-1] - P[1]) if len(P) > 3 else np.cross(P[1] - P[0], P[2] - P[0]); no = no/max(1e-12, np.linalg.norm(no)); s = 1 if no @ g.n > 0 else -1; g.m.cara(P[::s], no*s, c, mat)
def inclina(P): return np.array([(x, y + x*INCLINA) for x, y in P], float)
def dentro(C, cen, f, k):
    """Un punto del contorno (k puede caer entre dos), llevado hacia el centro."""
    n = len(C); i = int(math.floor(k)) % n; a = k - math.floor(k); return cen + (C[i]*(1 - a) + C[(i + 1) % n]*a - cen)*f

def iris(g, C, cen):
    """Anillos de facetas corridas media cara entre uno y otro, como una piedra tallada: arriba la sombra del párpado, abajo se junta la luz."""
    n = len(C); az = g.m.az; F = ((1.03, .0085, 0), (.80, .0122, .5), (.55, .0142, 0), (.27, .0150, .5)); Q = [[g.q(*dentro(C, cen, f, k + co), r) for k in range(n)] for f, r, co in F]
    def tono(i, k):
        v = dentro(C, cen, 1, k) - cen; an = math.atan2(v[1], v[0]*1.0); al = math.sin(an); la = math.cos(an); b = (3.9, 2.7, 2.0, 2.4)[i] + (2.1, 1.7, 1.2, .8)[i]*max(0, al) - (1.0, 1.6, 1.9, 1.0)[i]*max(0, -al) + .5*la*(al > 0); return g.t + str(int(min(6, max(0, round(b + az.uniform(-.75, .75))))))
    for i in range(3):
        a, b = Q[i], Q[i + 1]; co = F[i][2]
        for k in range(n):                                       # cada anillo, en triángulos que se alternan
            k2 = (k + 1) % n
            if co == 0: g.cara((a[k], a[k2], b[k]), tono(i, k + .5)); g.cara((a[k2], b[k2], b[k]), tono(i, k + 1.0))
            else: g.cara((a[k], a[k2], b[k2]), tono(i, k + 1.0)); g.cara((a[k], b[k2], b[k]), tono(i, k + .5))
    M = g.q(*cen, .0150)
    for k in range(n): g.cara((Q[3][k], Q[3][(k + 1) % n], M), g.t + '3')
    S = [k for k in range(n) if C[k][1] - C[k][0]*INCLINA > 5]                                         # el filo de sombra que echa el párpado
    for a, b in zip(S[:-1], S[1:]): p, q = C[a], C[b]; g.cara((g.q(*p, .0150), g.q(*q, .0150), g.q(*(cen + (q - cen)*.84), .0152), g.q(*(cen + (p - cen)*.84), .0152)), g.t + '6')
def cuenta(g, x0, y0, a, b, sube, n=14, punta=.55):
    """La pupila: una cuenta negra con volumen. punta: 0 redonda, 1 rombo."""
    E = np.array([(x0 + math.copysign(abs(math.cos(t))**(1 + punta), math.cos(t))*a, y0 + math.sin(t)*b) for t in (2*math.pi*(k + .5)/n for k in range(n))]); ce = np.array((x0, y0)); F = ((1, .0156), (.80, .0186), (.46, .0206)); Q = [[g.q(*(ce + (p - ce)*f), r + sube) for p in E] for f, r in F]; M = g.q(x0, y0, .0212 + sube)
    for i in range(3):
        for k in range(n):
            k2 = (k + 1) % n; P = np.array((Q[i][k], Q[i][k2], Q[i + 1][k2], Q[i + 1][k]) if i < 2 else (Q[2][k], Q[2][k2], M)); no = np.cross(P[1] - P[0], P[2] - P[0]); no /= max(1e-12, np.linalg.norm(no)); no = no if no @ g.n > 0 else -no; g.cara(P, 'Pelo', mz(U2, U0, max(0, min(1, .02 + 1.1*(no @ g.u))))*g.m.az.uniform(.9, 1.1))
def gema(g, x, y, a, b, r, n, gira=0.0):
    """Un brillo: cae del mismo lado en los dos ojos."""
    t0 = math.radians(gira); E = [((x + math.cos(t)*a*math.cos(t0) - math.sin(t)*b*math.sin(t0))*g.sg, y + math.cos(t)*a*math.sin(t0) + math.sin(t)*b*math.cos(t0)) for t in (2*math.pi*(k + .5)/n for k in range(n))]; M = g.q(x*g.sg, y, r + .0014); Q = [g.q(*p, r) for p in E]
    for k in range(n): g.cara((Q[k], Q[(k + 1) % n], M), 'Brillo')

def reborde(g, C, cen):
    """La línea oscura que lo rodea: gruesa arriba, fina abajo, y hacia la sien se va en punta."""
    n = len(C); v = C - cen; u = v/np.linalg.norm(v, axis=1, keepdims=True); al = C[:, 1] - C[:, 0]*INCLINA; W = np.array([4.6 + 1.6*(a > 0) + 7.0*max(0, (p[0] - 33)/10)**1.5 + 3.2*max(0, (-p[0] - 33)/9)**1.5 for p, a in zip(C, al)]); u = np.array([uni(np.append(q + ((.35, .25) if p[0] > 38 else (0, 0)), 0))[:2] for q, p in zip(u, C)])
    aro = lambda k, r: np.array([g.q(*(p + d*w*k), r) for p, d, w in zip(C, u, W)]); g.m.loft([aro(1.30, -.017), aro(.95, .0045), aro(.38, .0150), aro(0, .0125), aro(-.24, .0070)], lambda uu, k, c, no: mz(U1, U0, .20 + .5*max(0, no[1])) if uu < .5 else U2, 'Pelo', (False, False), .05, 0.0)

def pelo(n, k=0.0): return mz(W0, W3, min(1, max(0, .34 - .62*n[1] - .10*n[2] + k)))
def visera(g, filas, col, grueso=.007, gap=0.0):
    """Un párpado: filas = [(grados de alto, cuánto del radio, curva, inclinación)] desde el filo hacia atrás."""
    k2 = lambda x: float(np.interp(abs(x), (0, 40, 50, 60), (1, 1, .955, .80))); xs = np.linspace(-60, 60, 19); tela(g.m, [[(lambda d: (g.c + d*(g.R + AIRE + gap)*k*k2(x), d))(g.dp(x, e - cu*x*x + x*inc)) for x in xs] for e, k, cu, inc in filas], grueso, col, 'Pelo', jit=.035)

def ojo_vivo(m, sg):
    import angora as A
    p, _ = A.en_cara(m, sg*32, 6.5); g = Globo(m, sg, p); l = g.l; A.EJE_OJO[l] = (g.c, g.n, g.s, g.u, g.R); C = inclina(ALMENDRA); cen = np.array((-.5, 1.2))
    m.pieza('Ojo' + l, g.c, 'Cabeza'); reborde(g, C, cen); iris(g, C, cen); gema(g, 9.0, 10.0, 6.6, 7.6, .0236, 7, -20); gema(g, -9.5, -8.0, 3.1, 3.5, .0230, 6, 10)
    m.pieza('Pupila' + l, g.c, 'Cabeza'); cuenta(g, -1.5, .8, 11.2, 21.5, 0)
    m.pieza('PupilaG' + l, g.q(-1.5, .8, .0165), 'Pupila' + l, .002); cuenta(g, -1.5, .8, 21.0, 22.0, .0012, 14, .10)
    # el de arriba: pelo de la cara con su línea gruesa, el doblez y vuelta a la frente
    m.pieza('Parpado' + l, g.c, 'Cabeza'); visera(g, [(e, k, .0046 if e < 46 else .0030 if e < 58 else .0018, inc) for e, k, inc in ((29.0, 1.008, .20), (32.0, 1.024, .20), (36.0, 1.026, .20), (41.0, 1.014, .19), (45.0, 1.000, .17), (48.5, 1.010, .14), (54.0, 1.020, .11), (62.0, 1.010, .08), (72.0, .985, .06), (84.0, .94, .04), (98.0, .87, .02), (114.0, .76, 0))],
                                                          lambda uu, v, cc, no: mz(U1, U0, .15*max(0, no[1])) if uu < .17 else W3 if uu < .25 else pelo(no, .02) if uu < .39 else mz(W4, W3, .3) if uu < .47 else pelo(no, .10*max(0, abs(v - .5)*2 - .4)))
    m.pieza('ParpadoB' + l, g.c, 'Cabeza'); visera(g, [(e, k, -.0098, INCLINA) for e, k in ((-24.5, .956), (-27.5, .968), (-32.5, .966), (-41.0, .955), (-53.0, .930), (-67.0, .885), (-82.0, .81))], lambda uu, v, cc, no: U1 if uu < .15 else W3 if uu < .25 else pelo(no, .05), .006)
    # cerrados: de contento (^ ^) y serenos, como quien reza
    for nom, L in (('Feliz', ((-37, -13), (-27, -2), (-14, 7), (0, 10.5), (14, 8), (27, 0), (38, -11))), ('Sereno', ((-37, 6), (-27, -4), (-14, -11), (0, -13.5), (14, -12), (27, -6), (39, 4)))):
        m.pieza(nom + l, g.c, 'Cabeza', .002); R2 = g.R + AIRE + .012; tela(m, [[(g.c + g.dp(x, y)*R2*(1 - .06*(abs(x)/47)**4), g.dp(x, y)) for x in np.linspace(-47, 47, 15)] for y in np.linspace(43, -37, 10)], .004, lambda uu, v, cc, no: pelo(no, .10), jit=.035); q = [g.c + g.dp(x, y + x*INCLINA*.7)*(R2 + .008) for x, y in linea(L, n=3)]; K = len(q); m.tubo(q, [.0065 + .0120*math.sin(math.pi*(i + .6)/K) for i in range(K)], U2, 'Pelo', n=6, jit=0)
    return g

def linea(L, n=5):
    from placas import linea as f
    return f(L, n=n)
CEJA = ((-34, 31), (-24, 41), (-10, 49), (8, 54), (27, 54), (45, 49), (60, 41))                    # sobre el globo del ojo, de la nariz a la sien
def ceja(m, sg):
    """Cejas de verdad: guedejas de plata sueltas, gordas hacia la nariz y afiladas hacia la sien. En un gato blanco son las que dicen qué siente. Giran alrededor del ojo."""
    import angora as A
    l = 'D' if sg > 0 else 'I'; c, n, s, u, R = A.EJE_OJO[l]; g = Globo(m, sg, c + n*(R_OJO - ASOMA)); m.pieza('Ceja' + l, c, 'Cabeza'); PL = linea(CEJA, n=5); N = len(PL); az = m.az
    h = lambda t: float(np.interp(t, (0, .25, .7, 1), (.010, .022, .020, .008))); pt = lambda t, dy=0.0, dh=0.0: (lambda q: (g.c + q*(g.R + AIRE + h(t) + dh), q))(g.dp(float(np.interp(t*(N - 1), range(N), [a for a, _ in PL])), float(np.interp(t*(N - 1), range(N), [b for _, b in PL])) + dy))
    for t, w, L, dy, sube in ((.00, .034, .150, 0, .34), (.10, .041, .190, 2.0, .20), (.04, .030, .150, -4.0, .02), (.24, .041, .200, 1.5, .14), (.20, .032, .170, -4.5, .00), (.40, .036, .200, .5, .10), (.56, .029, .200, 0, .06), (.72, .021, .170, 0, .02)):
        (a, na), (b, _) = pt(t, dy), pt(min(1, t + .16), dy); d = uni(b - a); m.mechon(a - d*.014, uni(d + na*.10 + g.u*sube), L, w, .028, mz(W6, W5, .25 + .5*t), mz(W5, W3, .35), arriba=na, dobla=-na*.07 - g.u*(.10 + sube*.5), quilla=.45, perfil=((0, .62), (.24, 1), (.60, .78), (1, 0)), jit_p=.03)
