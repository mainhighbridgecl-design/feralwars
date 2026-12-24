"""Pulpo vanidoso (jefe de Puerto Sardina, Nv 17), hecho desde cero con el estilo del Ratón ladrón, la Gaviota, la Cabra y el Cocodrilo.

Quién es: el más lindo del puerto, según él. Vive para mirarse. Tiene ocho brazos y con cuatro se arregla: el espejo es el ojo de buey de un
barco hundido (y siempre lo muestra a él, apunte donde apunte), el abanico está hecho de navajas (las almejas), el peine es una espina de
pescado y el perfume lo aprieta un pez globo con cara de susto. Lleva peluca de corte de espuma de mar, con un velero encima; en el velero
vive un camarón peluquero que lo retoca con sus tijeras y manda los cañones. Gorguera de conchas de ostión, camafeo con su propio perfil,
lunar en forma de estrella, bigote encerado y un tatuaje de corazón que dice YO.

Su secreto: debajo de la peluca es pelado. Tres pelos y un percebe. Cada vez que se le cae, el mundo se detiene.

Cambia de color de verdad: cada pieza de piel tiene otras tres pieles adentro (furia roja con anillos azules, gala de oro, pálida de susto)
que crecen desde el centro y le salen a manchas, en ola, de la cabeza a la punta de los brazos.

Se modela en la pose de reposo a tamaño real, en bloques: +z adelante, y arriba, "D" es +x. Las piezas Fx van escondidas (escala 0.002).

Uso: python3 herramientas/pulpo.py [salida.glb] [Clip1,Clip2 | --quieto]   (por defecto arte3d/pruebas/pulpo/Pulpo_vanidoso.glb)
"""
import math, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from prismas import *
from raton_ladron import bola, aro, disco, estrella as estrella_

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
X, Y, Z = V(1, 0, 0), V(0, 1, 0), V(0, 0, 1); TAU = 2*math.pi
NOMBRE = 'Pulpo_vanidoso'

K0, K1, K2, K3, K4 = (rgb(c) for c in ('#ffb0b4', '#f8649a', '#d63a8e', '#94288a', '#521a6b'))                   # piel: de coral al sol a violeta hondo
B0, B1, B2 = (rgb(c) for c in ('#ffe6cf', '#fbbd9f', '#e08a86'))                                                 # por debajo de los brazos, ventosas
E0, E1, E2, E3 = (rgb(c) for c in ('#fffaf0', '#ece6fb', '#c6bfea', '#8f86c4'))                                  # peluca de espuma
O0, O1, O2, O3 = (rgb(c) for c in ('#ffeea0', '#fcc23e', '#d08a20', '#84500f'))                                  # oro y bronce
T0, T1, T2, T3 = (rgb(c) for c in ('#a4f5e4', '#35cdbd', '#138a92', '#0c4e60'))                                  # turquesa: seda, iris, frasco
S0, S1, S2 = (rgb(c) for c in ('#b98cf0', '#7a4fcf', '#4a2c94'))                                                 # sombra de ojos
L0, L1, L2 = (rgb(c) for c in ('#ff7f8e', '#d81e4e', '#8a0f38'))                                                 # labios, rosas
N0, N1, N2 = (rgb(c) for c in ('#5a3a6e', '#2c1840', '#170c24'))                                                 # tinta: bigote, cejas, pestañas
C0, C1, C2, C3 = (rgb(c) for c in ('#fff4e2', '#ffd2b4', '#f79a86', '#d9647a'))                                  # conchas
W0, W1, W2 = (rgb(c) for c in ('#fffdf6', '#efe8dc', '#c9bfb6'))                                                 # encaje, hueso
M0, M1, M2, M3 = (rgb(c) for c in ('#d99a58', '#a9683a', '#74412a', '#46261c'))                                  # madera
V0, V1, V2, V3 = (rgb(c) for c in ('#f3e6c4', '#c9b07a', '#8d7a46', '#54492a'))                                  # navajas
A0, A1, A2, A3 = (rgb(c) for c in ('#eefcff', '#b7e2f4', '#6aa9d6', '#33608f'))                                  # vidrio del espejo
R0, R1, R2, R3 = (rgb(c) for c in ('#ff7a4e', '#e8371f', '#a11220', '#3d0818'))                                  # piel de furia
G0, G1 = rgb('#7ddc6a'), rgb('#2f8f4a')                                                                          # tallos, algas
P0, P1, P2 = (rgb(c) for c in ('#ffe27a', '#f0b23c', '#b8772a'))                                                 # pez globo
BLANCO, NEGRO, ESCLERA, BOCA, LEN0, LEN1 = (rgb(c) for c in ('#fffdf6', '#150b1c', '#fffdf2', '#3a0826', '#ff8fa6', '#d65a80'))

# ------------------------------------------------------------------------------ medidas que usan todos
#        y     ancho  adel.  atrás   z
CABEZA = [(1.03, .235, .215, .235, .02), (1.09, .335, .320, .310, .03), (1.18, .425, .425, .380, .04), (1.30, .480, .478, .430, .035), (1.44, .508, .490, .470, .02), (1.60, .515, .478, .500, .0), (1.75, .485, .435, .495, -.02), (1.88, .405, .355, .435, -.05), (1.97, .290, .250, .320, -.08), (2.02, .140, .120, .160, -.10)]
BASE = [(.47, .17, .17, .17, 0), (.52, .30, .30, .30, 0), (.60, .395, .395, .395, 0), (.70, .425, .425, .425, 0), (.80, .385, .385, .385, 0), (.90, .325, .320, .325, 0), (.98, .275, .265, .275, .0), (1.06, .22, .21, .22, .01)]
NS = 12          # tramos por brazo: más cortos hacia la punta, para que se enrosque suave
LARGO = np.array([.215, .210, .200, .188, .172, .155, .135, .115, .098, .084, .072, .062])
GROSOR = np.array([.152, .145, .134, .121, .106, .091, .077, .064, .052, .041, .031, .021, .008])
ANG = [math.radians(a) for a in (22.5, 67.5, 112.5, 157.5, 202.5, 247.5, 292.5, 337.5)]          # 0 = adelante, + hacia D
NOM = ('D0', 'D1', 'D2', 'D3', 'I3', 'I2', 'I1', 'I0')          # 0 adelante, 1 costado, 2 costado atrás, 3 atrás
R_BR, Y_BR = .285, .625
EMP = Y_BR
def radial(k): return V(math.sin(ANG[k]), 0, math.cos(ANG[k]))
def raiz_brazo(k): return radial(k)*R_BR + V(0, Y_BR, 0)
HC = V(0, 1.44, .02)


def materiales(m):
    m.material('Piel', (0.5, 0.5, 0.5), rug=0.55)                 # todo lo que cambia de color
    m.material('Pelo', (0.5, 0.5, 0.5), rug=0.8)
    m.material('Mojado', (0.5, 0.5, 0.5), met=0.10, rug=0.25)     # labios, seda, ventosas
    m.material('Nacar', (0.56, 0.56, 0.56), met=0.10, rug=0.3)
    m.material('Metal', (0.6, 0.6, 0.6), met=0.55, rug=0.28)
    m.material('Vidrio', (0.55, 0.55, 0.55), met=0.35, rug=0.1)
    m.material('Brillo', (0.03, 0.03, 0.03), emis=(1.0, 0.97, 0.92), fuerza=1.0, rug=0.7)
    m.material('Azul', (0.01, 0.02, 0.05), emis=(0.10, 0.62, 1.0), fuerza=1.3, rug=0.6)          # anillos de la furia
    m.material('Rosa', (0.05, 0.01, 0.03), emis=(1.0, 0.26, 0.58), fuerza=1.05, rug=0.6)         # su magia
    m.material('Cielo', (0.01, 0.04, 0.05), emis=(0.30, 0.94, 1.0), fuerza=1.05, rug=0.6)
    m.material('FxSol', (0.03, 0.02, 0.01), emis=(1.0, 0.74, 0.16), fuerza=1.0, rug=0.7)
    m.material('FxRojo', (0.03, 0.01, 0.01), emis=(1.0, 0.10, 0.07), fuerza=1.0, rug=0.7)
    m.material('Oro', (0.6, 0.6, 0.6), emis=(0.16, 0.09, 0.0), fuerza=1.0, met=0.55, rug=0.2)     # la piel de gala


# ------------------------------------------------------------------------------ ayudas de forma
def lim_(x): return max(0.0, min(1.0, float(x)))
def clava(C, y): return [curva([(q[0], q[i]) for q in C], y) for i in range(1, len(C[0]))]
def sup(C, y, a, fuera=0.0, p=2.2):
    """Punto y normal sobre el volumen de secciones C = (y, ancho, adelante, atrás, z); a = 0 adelante, + hacia D."""
    def pt(y, a):
        w, f, b, z = clava(C, y); s, c = math.sin(a), math.cos(a); return V(math.copysign(abs(s)**(2/p), s)*w, y, z + math.copysign(abs(c)**(2/p), c)*(f if c >= 0 else b))
    q = pt(y, a); n = uni(np.cross(pt(y, a + .03) - pt(y, a - .03), pt(y + .01, a) - pt(y - .01, a))); o = V(math.sin(a), 0, math.cos(a)); n = n if np.dot(n, o) > 0 else -n
    return q + n*fuera, n
def en_cara(m, x, y): return m.pegar(['Cabeza'], [V(x, y, 1.5)], [-Z], 3.0)[0]
def malla(m, P, col, mat='Pelo', cierra=False, hacia=None, jit=.03):
    """Superficie de una grilla de puntos [fila][columna]; col(i, j, centro, normal). hacia: función centro -> dirección que se mira."""
    F, C = len(P), len(P[0]); base = 1 + m.az.uniform(-.03, .03)
    for i in range(F - 1):
        for j in range(C if cierra else C - 1):
            q = np.array([P[i][j], P[i][(j + 1) % C], P[i + 1][(j + 1) % C], P[i + 1][j]]); u = [q[0]] + [q[k] for k in range(1, 4) if np.linalg.norm(q[k] - q[k - 1]) > 1e-6]
            if len(u) > 2 and np.linalg.norm(u[0] - u[-1]) < 1e-6: u.pop()
            if len(u) < 3: continue
            q = np.array(u); n = Modelo._normal(q); a = np.linalg.norm(n)
            if a < 1e-10: continue
            n = n/a; c = q.mean(0)
            if hacia is not None and np.dot(n, hacia(c)) < 0: q, n = q[::-1], -n
            m.cara(q, n, np.clip(np.asarray(col(i, j, c, n) if callable(col) else col)*base*(1 + m.az.uniform(-jit, jit)), 0, 1), mat)
def perla(m, c, r, col=None, n=8): bola(m, c, r, col or (lambda u, k, q, nn: mz(rgb('#cfc4e6'), W0, .5 + .5*nn[1])), 'Nacar', n=n, filas=(-.92, -.45, .25, .80, .97), jit=.01, jit_p=.02)
def concha(m, c, fuera, arriba, R, cols, n=7, comba=.16, grueso=.018):
    """Concha de ostión: abanico con costillas que nace en c y se abre hacia "fuera"."""
    f = uni(fuera); up = np.asarray(arriba, float); up = uni(up - f*np.dot(up, f)); s = np.cross(up, f); A = np.linspace(-1.18, 1.18, 2*n + 1); c = np.asarray(c, float)
    def pt(r, i, z=0.0): a = A[i]; k = (1 - .10*abs(a)/1.18)*(1 + (.045 if i % 2 else -.03)*(r > .9)); return c + (f*math.cos(a) + s*math.sin(a))*R*r*k + up*(comba*R*math.sin(math.pi*min(1, r*.80)) + (R*.055*r if i % 2 else 0) + z)
    RR = (.10, .40, .72, 1.0); T = [[pt(r, i) for i in range(len(A))] for r in RR]; Q = [[pt(r, i, -grueso) for i in range(len(A))] for r in RR]
    malla(m, T, lambda i, j, q, nn: mz(cols[0], cols[1], (.15, .55, .95)[i])*(1.04 if j % 2 else .94), 'Nacar', hacia=lambda q: up, jit=.02); malla(m, Q, lambda i, j, q, nn: cols[2], 'Nacar', hacia=lambda q: -up, jit=.02); malla(m, [T[-1], Q[-1]], cols[0], 'Nacar', hacia=lambda q: q - c, jit=.02)
    m.caja(c + f*R*.05, s, up, f, (R*.20, R*.055, R*.09), cols[1], 'Nacar', b=.3)
def rizo_plano(m, c, e, arriba, r, g, col, vueltas=1.6, n=20, mat='Pelo'):
    """Espiral en un plano: la tapa de un bucle."""
    S, N = marco(e, arriba); P = [c + (S*math.cos(a) + N*math.sin(a))*r*(1 - .92*u) for u in np.linspace(0, 1, n) for a in [TAU*vueltas*u]]; m.tubo(P, [g*(1 - .45*u) for u in np.linspace(0, 1, n)], col, mat, n=4, arriba=e, jit=.03)


# ------------------------------------------------------------------------------ cuerpo
def color_piel(c, n, y0=.5, y1=2.0):
    h = lim_((c[1] - y0)/(y1 - y0)); g = mz(mz(K3, K2, lim_(h*2.2)), K1, lim_((h - .20)*1.3)); g = mz(g, K0, lim_(.55*max(0, n[1]) + .28*max(0, n[2])*h)); return mz(g, K3, .45) if n[2] < -.55 else g
def lunares(m, C, pieza, L):
    """Manchas de la piel: óvalos apenas levantados, más oscuros, con otro claro adentro."""
    m.en(pieza)
    for a, y, r in L: q, n = sup(C, y, a, .002); m.gema(q, n, r, r*.10, mz(K3, K2, .45), 'Piel', n=9, h2=.01, arriba=Y, aplana=.78); m.gema(q + n*r*.09, n, r*.58, r*.06, mz(K1, K0, .35), 'Piel', n=7, h2=.004, arriba=Y, aplana=.78)

def cuerpo(m):
    m.pieza('Pulpo', (0, 0, 0)); m.pieza('Cuerpo', (0, 0, 0), 'Pulpo'); m.pieza('Base', (0, .62, 0), 'Cuerpo'); m.pieza('Faldon', (0, .62, 0), 'Base')
    m.loft([ovalo((0, y, z), X, Z, w, f, b, n=16, p=2.1) for y, w, f, b, z in BASE], lambda u, k, c, n: mz(B1, B2, .5) if n[1] < -.75 else color_piel(c, n), 'Piel', jit=.03)
    # la membrana: triangulitos de piel entre brazo y brazo, como una falda corta
    for k in range(8):
        a, b = ANG[k], ANG[(k + 1) % 8] + (TAU if k == 7 else 0); P = []
        for i in range(5):
            v = i/4; r = mz(.36, .53, v); y = .665 - .125*v - .05*v*v; w = (b - a)*(.5 - .12*v); mm = (a + b)/2; P.append([V(math.sin(mm + w*t)*r*(1 - .10*v*(1 - t*t)), y + .045*v*t*t, math.cos(mm + w*t)*r*(1 - .10*v*(1 - t*t))) for t in (-1, -.5, 0, .5, 1)])
        for s in (1, -1): malla(m, [[q - Y*.012*(s < 0) for q in f] for f in P], (lambda i, j, c, n: mz(K2, K1, .25*i)) if s > 0 else (lambda i, j, c, n: B1), 'Piel', hacia=lambda c, s=s: V(c[0], .9, c[2])*s)
    # fajín de seda con su moño atrás
    Q = [ovalo((0, y, 0), X, Z, r, r, n=20, p=2.05) for y, r in ((.835, .372), (.842, .392), (.875, .378), (.905, .352), (.940, .330), (.948, .305))]; m.loft(Q, lambda u, k, c, n: (T1, T0, T1, T2, T1)[int((u*5 + k) % 5)] if u > .1 else T2, 'Mojado', tapas=(False, False), jit=.05)
    m.pieza('Mono', (0, .885, -.375), 'Base'); o = V(0, .885, -.375)
    for s in (1, -1):
        m.loft([ovalo(o + V(s*x, .06*math.sin(x*7), -.03 - .10*math.sin(x*9)), uni(V(-.2*s, 0, 1)), Y, d, h, n=9, p=2.1) for x, h, d in ((.0, .030, .025), (.06, .075, .045), (.13, .115, .055), (.21, .100, .045), (.245, .040, .02))], lambda u, k, c, n: T0 if n[1] > .25 else (T1 if n[1] > -.4 else T2), 'Mojado', jit=.04)
        m.pieza(f'Cola{"D" if s > 0 else "I"}', o + V(s*.02, -.02, -.03), 'Mono'); m.mechon(o + V(s*.02, -.02, -.03), uni(V(s*.34, -1, -.22)), .40, .070, .012, T2, T1, arriba=V(0, .2, -1), dobla=V(s*.10, 0, -.18), mat='Mojado', perfil=((0, .35), (.3, .8), (.75, 1.05), (.90, .95), (1, .25))); m.en('Mono')
    bola(m, o + V(0, 0, -.045), (.042, .052, .040), T1, 'Mojado', n=8)

def cuello(m):
    """Gorguera de conchas de ostión sobre encaje de red, chorrera y el camafeo con su propio perfil."""
    m.pieza('Cuello', (0, .96, 0), 'Base'); m.pieza('Gorguera', (0, 1.00, 0), 'Cuello'); n = 15
    for i in range(n):
        a = TAU*(i + .5)/n; o = V(math.sin(a), 0, math.cos(a)); t = (i*5) % 3; concha(m, V(0, 1.065 + .014*(i % 2), 0) + o*.225, uni(o - Y*(.42 + .10*(i % 2))), Y, .305 + .012*math.sin(i*2.3), ((C0, C2, C3), (C1, C3, C2), (W0, C1, C2))[t], comba=.15)
    m.loft([ovalo((0, y, .01), X, Z, r, r*.96, n=20, p=2.05) for y, r in ((.965, .27), (.985, .34), (1.055, .33), (1.070, .25))], lambda u, k, c, nn: W0 if k % 2 else W1, jit=.03)
    for i in range(30):          # la red: puntillas que asoman por debajo
        a = TAU*(i + .5)/30; o = V(math.sin(a), 0, math.cos(a)); m.mechon(V(0, .955, 0) + o*.31, uni(o - Y*(.95 + .25*(i % 2))), .150, .030, .006, W0, W1, arriba=Y, dobla=V(0, -.25, 0), perfil=((0, .7), (.55, 1.0), (1, .15)), jit=.02)
    for j, (y, w, z) in enumerate(((.955, .115, .335), (.885, .135, .385), (.805, .115, .425))):          # chorrera
        P = []
        for i in range(13): t = -1 + 2*i/12; P.append((V(w*t, y + .022*math.sin(i*math.pi*.5) - .02*t*t, z + .030*math.cos(i*math.pi) - .05*t*t), t))
        for s in (1, -1): malla(m, [[p - Z*.008*(s < 0) for p, t in P], [p + V(p[0]*.18, -.060, .026) - Z*.008*(s < 0) for p, t in P], [p + V(p[0]*.35, -.098 - .018*(i % 2), .012) - Z*.008*(s < 0) for i, (p, t) in enumerate(P)]], lambda i, jj, c, nn: W0 if jj % 2 else W1, hacia=lambda c, s=s: Z*s)
    c = V(0, .925, .405); m.pieza('Camafeo', c + Y*.06, 'Cuello'); e = uni(V(0, .10, 1)); S, N = marco(e, Y)          # él, de perfil, en porcelana
    m.loft([ovalo(c + e*z, S, N, .078*f, .096*f, n=20, p=2) for z, f in ((-.012, .92), (-.006, 1.08), (.010, 1.10), (.020, .98), (.016, .90))], lambda u, k, q, nn: O0 if nn[1] > 0 else O1, 'Metal', jit=.02); m.gema(c + e*.015, e, .073, .010, rgb('#5f86cf'), 'Mojado', n=20, h2=.002, arriba=N, aplana=1.22)
    for x, y, r, rr in ((.0, -.006, .034, .036), (.006, .034, .030, .022), (-.022, .046, .014, .014), (.0, .058, .013, .012), (.024, .044, .013, .013)): m.gema(c + e*.024 + S*x + N*y, e, r, .008, BLANCO, 'Nacar', n=10, h2=.004, arriba=N, aplana=rr/r)
    for i in range(5): a = -.9 + .45*i; m.mechon(c + e*.026 + N*-.030 + S*.022*a, uni(N*-1 + S*a*1.1), .040, .009, .004, BLANCO, BLANCO, 'Nacar' and e, dobla=S*.5*a, mat='Nacar', perfil=((0, 1), (.6, .7), (1, .1)))
    perla(m, c - N*.128, .024); m.tubo([c + N*.10, c + N*.135 - e*.03], [.010, .010], O1, 'Metal', n=5)
    for i in range(18): a = TAU*i/18; perla(m, c + e*.012 + (S*math.cos(a)*.094 + N*math.sin(a)*.112), .0105, n=6)


# ------------------------------------------------------------------------------ brazos
def marco_brazo(k): d = uni(radial(k)*.94 - Y*.34); b = uni(-Y - d*np.dot(-Y, d)); return d, b, np.cross(d, b)          # a lo largo, lado de las ventosas, costado
def brazos(m):
    m.brazo = {}
    for k in range(8):
        d, b, l = marco_brazo(k); p = raiz_brazo(k); nm = NOM[k]
        for i in range(NS):
            n = f'Br{nm}_{i}'; m.pieza(n, p, f'Br{nm}_{i - 1}' if i else 'Cuerpo'); r0, r1, L = GROSOR[i], GROSOR[i + 1], LARGO[i]; ult = i == NS - 1
            def col(u, kk, c, nn, i=i, b=b, l=l):
                w = float(np.dot(nn, b)); s = i + u
                if w > .55: return mz(B1, B2, .15 + .5*lim_(s/NS))
                g = mz(mz(K2, K1, lim_(s/5)), mz(K3, K2, .35), lim_((s - 7)/4)); g = mz(g, K0, .50*max(0, -w)*(1 - .5*s/NS)); return mz(g, B1, .45) if w > .18 else g
            secs = [(-.30, r0*.80), (-.12, r0*.97), (.10, r0*1.0), (.55, (r0 + r1)/2), (1.0, r1*1.0), (1.14, r1*.86)] if not ult else [(-.30, r0*.80), (-.12, r0*.97), (.12, r0*.98), (.50, r0*.66), (.85, r0*.34), (1.05, .002)]
            m.loft([ovalo(p + d*L*u, l, -b, r*1.02, r*.98, r*.90, n=10, p=2.1) for u, r in secs], col, 'Piel', jit=.025, jit_p=.02)
            for j in ((0, 1) if i < 9 else (0,)):          # ventosas, de a dos y cada vez más chicas
                u = .22 + .50*j; r = r0 + (r1 - r0)*u; rv = max(.0085, r*.34)
                for s in (1, -1): c = p + d*L*u + b*r*.87 + l*s*r*.44; m.loft([ovalo(c + b*z, l, d, q, q, n=8, p=2) for z, q in ((-.012, rv*.9), (rv*.32, rv), (rv*.42, rv*.80), (rv*.12, rv*.45))], lambda u_, kk, q, nn: B0 if u_ < .72 else B2, 'Mojado', jit=.02, jit_p=.01)
            if i < 8:          # manchas del lomo
                r = (r0 + r1)/2; q = p + d*L*(.5 + .12*math.sin(k*2.1 + i)) - b*r*.985 + l*r*.18*math.sin(k + i*1.7); rr = r*(.50 if (i + k) % 2 else .36); m.gema(q, -b, rr, .012, mz(K3, K2, .45), 'Piel', n=9, h2=.02, arriba=d, aplana=1.25); m.gema(q - b*.010, -b, rr*.55, .008, mz(K1, K0, .35), 'Piel', n=7, h2=.004, arriba=d, aplana=1.25)
            m.brazo[(k, i)] = dict(p=p.copy(), d=d, b=b, l=l); p = p + d*L
        m.brazo[(k, NS)] = dict(p=p.copy())
    def anillo(k, i, u, g, col, mat='Metal', n=16, f=1.05):
        q = m.brazo[(k, i)]; r = GROSOR[i] + (GROSOR[i + 1] - GROSOR[i])*u; m.en(f'Br{NOM[k]}_{i}'); c = q['p'] + q['d']*LARGO[i]*u; aro(m, c, q['d'], r*f, g, col, mat, n=n, n2=5, arriba=q['b']); return c, r, q
    # joyas y puños: cada brazo con lo suyo
    for k in (0, 7):          # puños de encaje con cinta en los dos de adelante
        q = m.brazo[(k, 4)]; m.en(f'Br{NOM[k]}_4'); c0 = q['p'] + q['d']*LARGO[4]*.35; r = GROSOR[4]*.97
        for f, (z, R_, dz) in enumerate(((0, .078, .070), (.040, .062, .060))):
            nn_ = 22; A = [TAU*i/nn_ for i in range(nn_)]; o = lambda a: q['l']*math.cos(a) + q['b']*math.sin(a)
            for s in (1, -1): malla(m, [[c0 + q['d']*(z - .006*(s < 0)) + o(a)*r*.98 for a in A], [c0 + q['d']*(z + dz*.55 - .006*(s < 0)) + o(a)*(r + R_*.7 + .012*(i % 2)) for i, a in enumerate(A)], [c0 + q['d']*(z + dz*(1.0 + .25*(i % 2)) - .006*(s < 0)) + o(a)*(r + R_ + .010*(i % 2)) for i, a in enumerate(A)]], lambda i, j, c, nn: W0 if j % 2 else W1, cierra=True, hacia=lambda c, s=s, c0=c0, q=q: (c - c0 - q['d']*np.dot(c - c0, q['d'])*1.0 - q['d']*.05)*s)
        aro(m, c0 + q['d']*.004, q['d'], r*1.06, .016, T1, 'Mojado', n=16, n2=5, arriba=q['b'])
    for k, i, u, g, c_ in ((1, 4, .3, .013, O1), (1, 4, .62, .011, O0), (1, 5, .1, .012, O1), (6, 5, .4, .012, O1), (3, 7, .5, .010, O1), (4, 5, .3, .012, O0), (4, 5, .62, .010, O1)): anillo(k, i, u, g, c_)
    c, r, q = anillo(0, 7, .55, .013, O0); o = c - q['b']*r*1.12; m.gema(o - q['b']*.020, -q['b'], .034, .026, T1, 'Vidrio', n=6, h2=.02, arriba=q['d']); [m.mechon(o + (q['l']*math.cos(a) + q['d']*math.sin(a))*.030, -q['b'], .030, .007, .006, O1, O0, arriba=q['l'], mat='Metal', perfil=((0, 1), (1, .4))) for a in (TAU*j/6 for j in range(6))]          # el anillo de piedra
    q = m.brazo[(7, 6)]; m.en('BrI0_6'); c = q['p'] + q['d']*LARGO[6]*.7; r = GROSOR[6]*.95; [perla(m, c + (q['l']*math.cos(a) + q['b']*math.sin(a))*r*1.10, .021, n=7) for a in (TAU*j/11 for j in range(11))]          # pulsera de perlas
    # el tatuaje: un corazón que dice YO, en el lomo del brazo de adelante
    q = m.brazo[(7, 1)]; m.en('BrI0_1'); r = (GROSOR[1] + GROSOR[2])/2; o = q['p'] + q['d']*LARGO[1]*.50 - q['b']*r*1.00; e = -q['b']; u_ = -q['d']; S = np.cross(u_, e)
    for x in (.034, -.034): m.gema(o + S*x + u_*.022 + e*.004, e, .046, .010, L1, 'Mojado', n=10, h2=.03, arriba=u_)
    m.loft([np.array([o + u_*y + S*w + e*(z - .8*w*w*9*.35), o + u_*y + e*(z + .010), o + u_*y - S*w + e*(z - .8*w*w*9*.35), o + u_*y - e*.03]) for y, w, z in ((.030, .076, .006), (.0, .066, .008), (-.040, .034, .006), (-.075, .002, .0))], L1, 'Mojado', jit=.02)
    t = e*.020; Y_ = [((-.044, .036), (-.028, .010)), ((-.012, .036), (-.028, .010)), ((-.028, .010), (-.028, -.018))]
    for (x0, y0), (x1, y1) in Y_: m.tubo([o + S*x0 + u_*y0 + t, o + S*x1 + u_*y1 + t], [.0062, .0062], BLANCO, n=4, jit=0)
    m.tubo([o + S*(.022 + .019*math.cos(a)) + u_*(.009 + .026*math.sin(a)) + t for a in np.linspace(0, TAU, 11)], [.0060]*11, BLANCO, n=4, jit=0, tapas=(False, False))


# ------------------------------------------------------------------------------ cabeza
def cabeza(m):
    m.cabeza_c = HC.copy(); m.pieza('Cabeza', (0, 1.06, 0), 'Cuello')
    yy = sorted({q[0] for q in CABEZA} | {1.24, 1.37, 1.52, 1.68, 1.82}); m.loft([ovalo((0, y, clava(CABEZA, y)[3]), X, Z, *clava(CABEZA, y)[:3], n=20, p=2.2) for y in yy], lambda u, k, c, n: color_piel(c, n, .75, 1.95), 'Piel', jit=.025)
    lunares(m, CABEZA, 'Cabeza', [(1.35, 1.58, .070), (1.75, 1.38, .055), (-1.45, 1.46, .066), (-1.9, 1.62, .050), (2.4, 1.50, .080), (-2.6, 1.40, .075), (3.1, 1.66, .070), (1.05, 1.17, .040), (-1.10, 1.16, .038)])
    m.en('Cabeza')
    for s in (1, -1):          # colorete
        q, n = en_cara(m, s*.335, 1.300); m.gema(q + n*.002, n, .074, .006, mz(K1, L1, .55), 'Piel', n=12, h2=.02, arriba=Y, aplana=.80); m.gema(q + n*.007, n, .046, .004, mz(K0, L1, .60), 'Piel', n=10, h2=.004, arriba=Y, aplana=.80)
    q, n = en_cara(m, .205, 1.205); estrella_(m, q + n*.006, .032, .010, N2, 'Pelo', eje=n)          # el lunar: una estrella pintada
    # la verdad: tres pelos y un percebe
    m.pieza('Pelada', (0, 2.0, -.08), 'Cabeza')
    for x, L, c_ in ((-.03, .19, .35), (.0, .24, -.1), (.035, .17, -.55)): p = V(x, 2.012, -.09); m.tubo([p, p + V(x*.8, L*.5, -.01), p + V(c_*.12, L*.95, -.02), p + V(c_*.26, L*.90, -.02)], [.008, .007, .005, .002], N1, n=4)
    q, n = sup(CABEZA, 1.90, .62); m.loft([ovalo(q + n*z, *marco(n), r, r, n=7, p=2) for z, r in ((-.02, .052), (.030, .036), (.056, .024), (.050, .012))], lambda u, k, c, nn: W2 if k % 2 else W1, jit=.05); m.gema(q + n*.050, n, .014, .012, N1, 'Pelo', n=5)
    # ---- boca: labios pintados que se abren desde las comisuras, dientes de perla
    o, n0 = en_cara(m, 0, 1.225); ZB = o[2]; m.boca = V(0, 1.225, ZB); pt = lambda x, y, f=0.0: (lambda q: q[0] + q[1]*f)(en_cara(m, x, y))
    AW = .150; m.pieza('Fondo', (0, 1.225, ZB - .03), 'Cabeza')
    A = [TAU*k/22 for k in range(22)]; m.loft([np.array([pt(AW*f*math.cos(a), 1.225 + .100*f*math.sin(a), g) for a in A]) for f, g in ((1.0, -.002), (.96, .010), (.60, .015), (.02, .017))], BOCA, 'Mojado', tapas=(False, True), jit=.02)
    m.pieza('Lengua', (0, 1.170, ZB - .02), 'Fondo'); m.gema(V(0, 1.172, ZB + .012), uni(V(0, .2, 1)), .070, .022, LEN0, 'Mojado', n=12, h2=.02, arriba=Y, aplana=.55); m.tubo([V(0, 1.195, ZB + .031), V(0, 1.160, ZB + .036)], [.006, .003], LEN1, n=4)
    def labio(arriba):
        P, R = [], []
        for i in range(15):
            t = -1 + 2*i/14; x = AW*1.02*t; e_ = (1 - abs(t)**2.4); dy = (.020*e_ + .013*math.exp(-((abs(t) - .26)/.16)**2) - .010*math.exp(-(t/.12)**2)) if arriba else -.026*e_
            q = pt(x, 1.225, .010 + (.026 if arriba else .034)*e_); P.append(q + Y*dy); R.append((.0065 + (.0225 if arriba else .0300)*e_**.8))
        return P, R
    esq = pt(AW, 1.225); m.bisagra = V(0, 1.225, esq[2] - .035)
    m.pieza('LabioA', m.bisagra, 'Cabeza'); P, R = labio(True); m.tubo(P, R, lambda u, k, c, n: mz(L1, L0, max(0, n[1])*.8 + .2*max(0, n[2])) if n[1] > -.4 else L2, 'Mojado', n=8, jit=.015)
    for i in range(6): x = (-.075 + .030*i); q = pt(x, 1.225, .004); perla(m, q + V(0, -.012, 0), .0165 if 0 < i < 5 else .0135, n=6)          # dentadura de perlas
    m.pieza('LabioB', m.bisagra, 'Cabeza'); P, R = labio(False); m.tubo(P, R, lambda u, k, c, n: mz(L1, L0, max(0, n[1])*.7 + .35*max(0, n[2])) if n[1] > -.5 else L2, 'Mojado', n=8, jit=.015); q = P[8]; m.gema(q + V(.020, .008, R[8]*.92), uni(V(.2, .3, 1)), .014, .003, BLANCO, 'Brillo', n=7, h2=.004, aplana=.5)
    m.pieza('Trompa', (0, 1.225, ZB - .02), 'Cabeza', escala=.002)          # el piquito del beso
    m.loft([np.array([V(r*math.cos(a)*(1.0 + .10*math.cos(6*a)*(z > .03)), 1.225 + r*math.sin(a)*(1.05 + .10*math.cos(6*a)*(z > .03)), ZB + z) for a in (TAU*(k + .5)/24 for k in range(24))]) for z, r in ((-.01, .058), (.030, .070), (.066, .074), (.088, .058), (.084, .030), (.060, .014))], lambda u, k, c, n: L2 if u > .80 else (mz(L1, L0, .3 + .5*max(0, n[1])) if (k//2) % 2 else L1), 'Mojado', tapas=(False, True), jit=.02)
    # ---- bigote encerado
    for l, s in (('D', 1), ('I', -1)):
        q, n = en_cara(m, s*.030, 1.318); p = q + n*.012; m.pieza('Bigote' + l, p, 'Cabeza'); P = [p + V(s*x, y, z) for x, y, z in ((-.012, .0, .004), (.030, .004, .026), (.085, -.012, .034), (.152, -.026, .028), (.222, -.012, .016), (.282, .026, .000), (.312, .078, -.018), (.292, .118, -.012), (.254, .112, .004), (.250, .084, .008))]; m.tubo(P, [.012, .022, .0235, .019, .0145, .0115, .0095, .0075, .0055, .002], lambda u, k, c, n_: mz(N1, N0, max(0, n_[1])), 'Mojado', n=7, jit=.02)


# ------------------------------------------------------------------------------ ojos
RO, ALTO = .152, 1.10
ANGULO = dict(arriba=30.0, abajo=-52.0)
def ojos(m):
    """Los del ratón (esferas con párpados que giran), con lo suyo: iris turquesa con oro, pupila acostada de pulpo, sombra y pestañas."""
    m.ojo = {}
    for l, s in (('D', 1), ('I', -1)):
        c = V(s*.205, 1.505, .352); e = uni(V(s*.24, -.02, 1)); S, N = marco(e, Y); m.ojo[l] = dict(S=S, N=N, e=e, s=s); m.en('Cabeza'); ce = c - e*.050
        bola(m, ce, (.186, .182, .180), lambda u, k, q, n: mz(K2, K1, .4 + .5*n[1]) if np.dot(n, e) < .45 else S1, 'Piel', n=16, eje=Y, filas=(-.96, -.80, -.50, -.12, .28, .62, .86, .97), jit=.02)
        dirp = lambda a, g: e*math.cos(math.radians(a)) + (S*math.cos(g) + N*math.sin(g))*math.sin(math.radians(a))
        m.tubo([c + dirp(75, a)*RO*1.06 for a in np.linspace(0, TAU, 25)], [.0165]*25, lambda u, k, x, n_: S1 if np.dot(x - c, N) > -.03 else mz(K3, S1, .4), 'Mojado', n=6, tapas=(False, False), jit=.02, jit_p=0)
        def casquete(aa, r, col, cierra=True, n=22, mat='Mojado'):
            m.loft([np.array([c + dirp(a, TAU*(k + .5)/n)*r for k in range(n)]) for a in aa], col, mat, tapas=(False, cierra), jit=.01, jit_p=0)
        def pinta(u, k, x, n_):
            a = math.degrees(math.acos(min(1, max(-1, float(np.dot(uni(x - c), e)))))); y = float(np.dot(uni(x - c), N))
            if a > 44.0: return ESCLERA*(.86 + .14*min(1, max(0, .7 - 1.6*y)))
            if a > 38.5: return T3
            if a > 24: return mz(T1, T0, min(1, max(0, -y*2.2))) if y < 0 else mz(T1, T2, min(1, y*2.2))
            return mz(O1, O0, min(1, max(0, .4 - y*2)))
        m.pieza('Ojo' + l, c, 'Cabeza')
        for a, b, r in ((-14, 21, .0330), (16, -15, .0140)): d = uni(e + S*math.tan(math.radians(a)) + N*math.tan(math.radians(b))); m.gema(c + d*RO*1.016, d, r, .002, BLANCO, 'Brillo', n=9, h2=.003, arriba=N)
        m.pieza('Globo' + l, c, 'Ojo' + l); casquete((106, 88, 66, 46, 43, 36, 26, 12), RO, pinta)
        m.pieza('Pupila' + l, c + e*RO*1.010, 'Globo' + l); Q = []          # acostada, ancha y de puntas redondas, apenas ondulada
        for f in (1.0, .60, .18):
            pts = []
            for k in range(18): g = TAU*(k + .5)/18; cx, sy = math.cos(g), math.sin(g); px = 23*f*math.copysign(abs(cx)**.62, cx); py = 10.5*f*math.copysign(abs(sy)**.72, sy) - 2.0*f*math.cos(px*.11); pts.append(c + uni(e + S*math.tan(math.radians(px)) + N*math.tan(math.radians(py)))*RO*1.012)
            Q.append(np.array(pts))
        m.loft(Q, NEGRO, 'Mojado', tapas=(False, True), jit=.01, jit_p=0)
        def tapa(r, lado, col):
            pt = lambda th, ph: c + (S*math.cos(th) + (e*math.cos(ph) + N*math.sin(ph))*math.sin(th))*r; TH = np.radians(np.linspace(6, 174, 13)); PH = np.radians((0, 16, 34, 56, 82, 112, 142))*lado
            for i in range(12):
                for j in range(6):
                    q = np.array([pt(TH[i], PH[j]), pt(TH[i + 1], PH[j]), pt(TH[i + 1], PH[j + 1]), pt(TH[i], PH[j + 1])]); n_ = uni(Modelo._normal(q)); f = uni(q.mean(0) - c)
                    if np.dot(n_, f) < 0: q, n_ = q[::-1], -n_
                    m.cara(q, n_, np.clip(col(i, j)*(1 + m.az.uniform(-.03, .03)), 0, 1), 'Mojado')
            return pt
        m.pieza('Parpado' + l, c, 'Ojo' + l); pt = tapa(RO*1.085, 1, lambda i, j: mz(T1, S1, .25*j) if j < 2 else (mz(S1, S0, .3*(i % 2)) if j < 4 else K2))          # sombra: turquesa al borde y violeta arriba
        m.tubo([pt(a, .02) + uni(pt(a, 0) - c)*.004 for a in np.radians(np.linspace(8, 172, 15))], [.0135]*15, N2, n=6, jit=0, jit_p=0)
        for a, L, k in ((152, .085, 1.5), (134, .120, 1.15), (114, .135, .75), (92, .130, .30), (70, .110, -.10)):          # pestañas postizas: más largas hacia afuera
            a_ = a if s < 0 else 180 - a; b0 = pt(math.radians(a_), .03); o_ = uni(b0 - c); dd = uni(o_*1.0 + N*.55 + S*(s*.42*k)); m.tubo([b0, b0 + dd*L*.45 + N*L*.02, b0 + dd*L*.80 + N*L*.16, b0 + dd*L + N*L*.36], [.0095, .0075, .0050, .0010], N2, n=5, jit=0, jit_p=0)
        for a in (50, 78, 104, 130): d = uni(pt(math.radians(a), math.radians(30)) - c); m.gema(c + d*RO*1.088, d, .0075, .003, O0, 'Brillo', n=5, h2=.004)          # escarcha
        m.pieza('Bajo' + l, c, 'Ojo' + l); tapa(RO*1.076, -1, lambda i, j: mz(K1, K0, .55 if j else .85) if j else mz(S1, K1, .5))
        m.pieza('Mareo' + l, c + e*RO, 'Ojo' + l, escala=.002); casquete((62, 50, 34, 20, 8), RO*1.034, BLANCO)
        m.tubo([c + dirp(3 + 40*u, TAU*2.6*u)*RO*1.042 for u in np.linspace(0, 1, 30)], [.0042 + .0085*u for u in np.linspace(0, 1, 30)], L1, n=4, jit=0, jit_p=0)
        m.pieza('Risa' + l, c + e*RO*1.05, 'Ojo' + l, escala=.002); m.tubo([c + dirp(math.degrees(math.atan2(math.hypot(x, y), 1)), math.atan2(y, x))*RO*1.12 for x, y in ((.68*math.cos(a), -.26 + .62*math.sin(a)) for a in np.linspace(.10, math.pi - .10, 11))], [.008, .015, .018, .019, .020, .020, .020, .019, .018, .015, .008], N2, n=5, jit=0, jit_p=0)
        for k, a in ((1, 2.75), (2, 2.45), (3, 2.15)): a_ = a if s < 0 else math.pi - a; b0 = c + dirp(math.degrees(math.atan2(math.hypot(.68*math.cos(a_), -.26 + .62*math.sin(a_)), 1)), math.atan2(-.26 + .62*math.sin(a_), .68*math.cos(a_)))*RO*1.12; dd = uni(V(s*(1.1 - .25*k), .8, .35)); m.tubo([b0, b0 + dd*.05, b0 + dd*.085 + Y*.02], [.009, .006, .001], N2, n=4, jit=0)
        m.pieza('Equis' + l, c + e*RO*1.09, 'Ojo' + l, escala=.002)
        for a in (45, 135): d = S*math.cos(math.radians(a)) + N*math.sin(math.radians(a)); m.caja(c + e*(RO*1.135), d, np.cross(e, d), e, (.085, .017, .012), N2, b=.3)
        m.pieza('Pepino' + l, c + e*RO*1.02, 'Ojo' + l, escala=.002)          # rodaja de pepino de mar para dormir
        disco(m, c + e*RO*1.16, e, .135, .020, rgb('#d8f2b0'), 'Mojado', n=16, col_canto=G1, arriba=N); [m.gema(c + e*(RO*1.16 + .020) + (S*math.cos(a) + N*math.sin(a))*.058, e, .014, .004, rgb('#a7d77c'), 'Mojado', n=6, h2=.002, arriba=S*math.cos(a) + N*math.sin(a), aplana=1.7) for a in (TAU*j/7 for j in range(7))]
        # ceja: un arco finito dibujado con tinta
        b = c + uni(N*.92 + e*.70)*RO*1.42; m.pieza('Ceja' + l, b, 'Cabeza'); m.ojo[l].update(ceja=e, alt=N); lad = uni(S*s)
        m.tubo([b + lad*x + N*y + e*z for x, y, z in ((-.105, -.030, .018), (-.060, .006, .016), (-.005, .030, .008), (.055, .030, -.012), (.110, .000, -.045), (.145, -.040, -.075))], [.010, .016, .017, .014, .010, .003], lambda u, k, q, n: mz(N1, N0, max(0, n[1])), 'Mojado', n=6, jit=.02)


# ------------------------------------------------------------------------------ peluca, velero y camarón
def aro_peluca(a):
    """Borde de la peluca: alto en la frente, más bajo a los lados y atrás."""
    c = math.cos(a); return 1.775 - .16*(1 - c)*.5 - .20*max(0, -c)**1.5
def peluca(m):
    m.pieza('Peluca', (0, 1.80, -.04), 'Pulpo'); n = 50; GIRA = .95; LOB = (0.0, .72, 1.0, .72, 0.0)
    def pt(v, j):
        """Torre de diez mechones gordos que suben torcidos, como un helado: j = columna (cinco por mechón)."""
        a = TAU*j/n - GIRA*v**1.2; y0 = aro_peluca(a); y = y0 + (2.440 - y0)*v; w = LOB[int(j) % 5]
        if v < .10: q, nn = sup(CABEZA, min(1.90, y), a, .030 + .25*v + .020*w); return q
        R = curva([(.08, .525), (.22, .580), (.42, .572), (.62, .520), (.80, .425), (.92, .300), (1.0, .10)], v)*(1 + .085*w*(1 - .35*v)); return V(math.sin(a)*R, y + .020*w, math.cos(a)*R*.96 - .035 - .045*v)
    VV = [0, .04, .09, .16, .26, .37, .48, .59, .70, .80, .88, .95, 1.0]; P = [[pt(v, j) for j in range(n)] for v in VV]
    def col(i, j, c, nn): g = j % 5; return mz((E1, E0, E0, E1, E3)[g], E2, .25*(1 - VV[i]) if g != 4 else 0)
    malla(m, P, col, 'Pelo', cierra=True, hacia=lambda c: c - V(0, 1.98, -.06), jit=.02)
    for k in range(26):          # el borde: rulitos de espuma pegados a la frente
        a = TAU*(k + .5)/26; q, nn = sup(CABEZA, aro_peluca(a) + .012, a, .036); bola(m, q, (.046, .042, .046), lambda u, kk, c, nn_: mz(E2, E0, .5 + .5*nn_[1]), n=7, eje=uni(nn + Y*.3), jit=.03)
    # bucles de los costados, con su espiral
    for l, s in (('D', 1), ('I', -1)):
        for i, (x, y, z, r) in enumerate(((.555, 1.830, .03, .092), (.575, 1.670, -.02, .083), (.555, 1.530, -.06, .072))):
            c = V(s*x, y, z); e = uni(V(s*.42, .0, 1)); m.pieza(f'Bucle{l}{i}', c + V(-s*.05, r*.9, -.02), 'Peluca'); S, N = marco(e, Y)
            m.loft([ovalo(c + e*q, S, N, r*f, r*f, n=14, p=2) for q, f in ((-.125, .55), (-.115, .90), (-.05, 1.0), (.06, 1.0), (.112, .93), (.120, .82))], lambda u, k, q, nn: mz(mz(E2, E3, .3), E0, lim_(.55 + .55*nn[1])), jit=.03); rizo_plano(m, c + e*.122, e, Y, r*.80, .016, E0, 1.7, 18); m.gema(c + e*.118, e, r*.80, .003, E2, 'Pelo', n=14, h2=.002, arriba=Y)
    # tirabuzones de la nuca
    for i, (a, L) in enumerate(((2.45, .52), (2.92, .60), (3.42, .58), (3.86, .50))):
        q, nn = sup(CABEZA, 1.50, a, .06); m.pieza(f'Rizo{i}', q, 'Peluca'); P, R = [], []
        for u in np.linspace(0, 1, 26): g = TAU*2.7*u + i; r = .050*(1 - .55*u); P.append(q + V(0, -L*u, 0) + (V(math.cos(g), 0, math.sin(g)))*r - nn*.02*u); R.append(.040*(1 - .62*u) if u < 1 else .002)
        m.tubo(P, R, lambda u, k, c, nn_: mz(E2, E0, lim_(.55 + .5*nn_[1])), n=6, jit=.03)
    # hilo de perlas en guirnalda, estrella de mar, coral, pluma de gaviota y lazo
    m.en('Peluca'); G = lambda a, y: (lambda R: V(math.sin(a)*R, y, math.cos(a)*R*.96 - .035))(curva([(1.80, .585), (1.96, .640), (2.10, .630), (2.24, .560)], y))
    for a0, a1, y0, y1, h in ((-.95, .30, 2.02, 2.10, .115), (.30, 1.45, 2.10, 1.98, .10), (1.45, 2.8, 1.98, 2.05, .11), (2.8, 5.33, 2.05, 2.02, .14)):
        k = max(8, int((a1 - a0)*13))
        for i in range(k): t = i/k; perla(m, G(a0 + (a1 - a0)*t, y0 + (y1 - y0)*t - h*4*t*(1 - t)), .0215 if i else .030, n=7)
    q = G(-.62, 1.93); e = uni(V(-.62, .1, 1)); S, N = marco(e, Y)
    for i in range(5): a = TAU*i/5 + .2; d = S*math.sin(a) + N*math.cos(a); m.mechon(q + e*.015, d, .128, .036, .030, rgb('#ff8a3c'), rgb('#ffc36b'), arriba=e, dobla=S*.12*math.cos(a), perfil=((0, 1.0), (.5, .72), (.85, .42), (1, .05))); [m.gema(q + e*(.036 - .014*u) + d*.115*u, e, .0085, .006, rgb('#fff0c0'), 'Pelo', n=5) for u in (.25, .5, .75)]
    q = G(1.02, 2.12)          # coral rojo
    for d, L, r in ((V(.75, .75, .30), .24, .022), (V(1.0, .20, .35), .17, .018), (V(.35, 1.0, .35), .20, .018)): d = uni(d); t = q + d*L; m.tubo([q - d*.03, q + d*L*.5 + V(.01, 0, .01), t], [r, r*.85, r*.55], [L1, L0], n=6); [m.tubo([q + d*L*u, q + d*L*u + uni(d + w)*L*.42], [r*.72, r*.35], [L1, L0], n=5) for u, w in ((.40, V(.2, .9, .4)), (.62, V(.6, -.5, .7)), (.78, V(-.6, .6, .3)))]
    p = G(-1.25, 2.02); m.pieza('Pluma', p, 'Peluca'); d = uni(V(-.72, .85, -.30)); g = V(-.35, -.10, -.55); L = .62; B_ = lambda u: p + (d*u + g*u*u)*L          # pluma de gaviota
    m.tubo([B_(u) for u in np.linspace(0, 1, 9)], [.012, .011, .010, .009, .008, .007, .005, .004, .001], W2, n=5); lado = uni(np.cross(d, V(0, .2, 1)))
    for i in range(17):
        u = .12 + .86*i/16
        for s in (1, -1): t = uni(d + 2*g*u); m.mechon(B_(u), uni(t*.75 + lado*s*(1 - .35*u)), .155*math.sin(math.pi*min(1, u*.80 + .16))**.8, .024, .006, W0, (rgb('#5b6484') if u > .72 else rgb('#dfe5f0')), arriba=uni(np.cross(t, lado)), dobla=t*.35, perfil=((0, .6), (.6, 1), (1, .2)), jit=.03)
    m.en('Peluca'); q = G(-.05, 1.905)          # lazo turquesa al medio, chico
    for s in (1, -1): m.loft([ovalo(q + V(s*x, .015*math.sin(x*20), .030), Z, Y, w*.5, w, n=8, p=2.1) for x, w in ((0, .018), (.035, .040), (.075, .050), (.105, .034), (.115, .010))], lambda u, k, c, nn: T0 if nn[1] > 0 else T1, 'Mojado', jit=.03); m.mechon(q + V(0, 0, .03), uni(V(s*.55, -1, .1)), .125, .026, .007, T1, T0, arriba=Z, mat='Mojado', perfil=((0, .4), (.8, 1), (1, .6)))
    m.gema(q + V(0, 0, .050), Z, .022, .014, L1, 'Vidrio', n=8, h2=.02)
    for i in range(19):          # el mar de espuma bajo el velero: bolitas de todos los portes y cuatro olas que rompen
        a = TAU*i/19 + .15; o = V(math.sin(a), 0, math.cos(a)); k = .034 + .020*(.5 + .5*math.sin(i*2.7)); bola(m, V(0, 2.402 + .016*math.sin(i*1.9), -.075) + o*(.262 - .05*(i % 3 == 1)), (k, k*.86, k), lambda u, kk, c, nn: mz(mz(A1, E2, .5), E0, .5 + .5*nn[1]), n=8, jit=.03)
    for a, k in ((.75, .62), (-1.05, .52), (2.3, .55), (3.9, .5)): o = V(math.sin(a), 0, math.cos(a)); b = V(0, 2.400, -.075) + o*.285; t = V(math.cos(a), 0, -math.sin(a))*(1 if a > 0 else -1); m.tubo([b - Y*.03, b + Y*.045*k + o*.01, b + Y*.095*k + t*.028*k, b + Y*.100*k + t*.070*k, b + Y*.066*k + t*.092*k, b + Y*.044*k + t*.070*k, b + Y*.056*k + t*.052*k], [.046*k, .040*k, .031*k, .023*k, .016*k, .010*k, .003], [mz(A1, E1, .4), E0], n=7, jit=.03)

BARCO = V(0, 2.455, -.06)
def barco(m):
    """El velero de la peluca: de costado al frente, para que se le vean los cañones."""
    o = BARCO; m.pieza('Barco', o, 'Peluca'); q = lambda x, y, z: o + V(x, y, z)
    H = [(-.290, .040, .085, .175), (-.265, .075, .030, .168), (-.17, .100, .0, .118), (-.02, .108, -.012, .092), (.13, .096, -.008, .098), (.24, .060, .020, .122), (.300, .012, .075, .140)]
    def sec(x, w, k, c): return np.array([q(x, c, w), q(x, c*.62 + k*.38, w*1.06), q(x, k + (c - k)*.30, w*.80), q(x, k, w*.22), q(x, k, -w*.22), q(x, k + (c - k)*.30, -w*.80), q(x, c*.62 + k*.38, -w*1.06), q(x, c, -w)])
    m.loft([sec(*h) for h in H], lambda u, k, c, n: (M0, O1, M1, M2, M1, O1, M0, M1)[k] if k != 1 and k != 5 else mz(L1, L2, .2), jit=.05)
    for s in (1, -1): m.tubo([q(x, c + .010, s*w) for x, w, k, c in H], [.012]*7, O1, 'Metal', n=5)
    m.canon = []
    for i, x in enumerate((-.155, -.015, .125)):          # tres cañones por banda: disparan perlas
        for s in (1, -1): b = q(x, .050, s*.098); disco(m, b, Z*s, .030, .008, O2, 'Metal', n=8, arriba=Y); m.tubo([b, b + Z*s*.045, b + Z*s*.075, b + Z*s*.082], [.018, .017, .022, .020], [N0, N1], 'Metal', n=8); m.gema(b + Z*s*.083, Z*s, .013, .002, NEGRO, 'Pelo', n=7)
        m.canon.append(q(x, .050, .185))
    m.caja(q(-.245, .195, 0), X, Y, Z, (.050, .040, .070), M0, b=.2); [m.gema(q(-.297, .197, z), -X, .016, .004, O0, 'Brillo', n=4, h2=.004) for z in (-.03, .03)]
    for x, h, r in ((-.075, .44, .013), (.125, .36, .011)): m.tubo([q(x, .06, 0), q(x + .010, h, 0)], [r, r*.6], [M1, M2], n=6); perla(m, q(x + .010, h + .010, 0), .015, n=6)
    m.tubo([q(.27, .13, 0), q(.40, .20, 0)], [.011, .005], M1, n=5)
    def vela(A, B, C, b, cols, dib=False):
        """Vela triangular con panza hacia adelante y franjas; la grande lleva un beso pintado."""
        A, B, C = (q(*p) for p in (A, B, C)); g = lambda u, v: A*(1 - u - v) + B*u + C*v + Z*b*4*(u*v + u*(1 - u - v) + v*(1 - u - v)); n = 6
        for s in (1, -1):
            for i in range(n):
                for j in range(n - i):
                    for t in ([(i, j), (i + 1, j), (i, j + 1)], [(i + 1, j), (i + 1, j + 1), (i, j + 1)]):
                        if max(a + b_ for a, b_ in t) > n: continue
                        w = np.array([g(a/n, b_/n) - Z*.006*(s < 0) for a, b_ in t]); nn = uni(np.cross(w[1] - w[0], w[2] - w[0])); w, nn = (w, nn) if nn[2]*s > 0 else (w[::-1], -nn); m.cara(w, nn, cols[j % 2]*(1 + m.az.uniform(-.03, .03)), 'Pelo')
        m.tubo([A, C], [.007, .007], M1, n=4)
        return g
    g = vela((-.085, .130, .012), (-.285, .175, .012), (-.066, .425, .012), .045, (W0, C1)); vela((.112, .125, .012), (-.050, .130, .012), (.130, .345, .012), .040, (W0, C1)); vela((.385, .195, .0), (.150, .140, .0), (.140, .330, .0), .030, (W0, T0))
    c = g(.30, .26) + Z*.008
    for dy, w, r in ((.012, .036, .011), (-.012, .034, .013)): m.tubo([c + V(w*t, dy*(1 - t*t*.9), .004 - .010*t*t) for t in np.linspace(-1, 1, 7)], [.002, r*.8, r, r*.85, r, r*.8, .002], L1, n=5)          # el beso de la vela
    b = q(-.065, .455, 0); m.pieza('Bandera', b, 'Barco'); m.loft([np.array([b + V(-x, .022*f + .010*math.sin(x*28), .003), b + V(-x, -.022*f + .010*math.sin(x*28), .003), b + V(-x, -.022*f + .010*math.sin(x*28), -.003), b + V(-x, .022*f + .010*math.sin(x*28), -.003)]) for x, f in ((0, 1), (.05, .85), (.10, .62), (.15, .36), (.19, .04))], [L1, L0], jit=.03)

CAMARON = V(.045, 2.555, -.04)
def camaron(m):
    """El peluquero: camarón limpiador, colorado con la raya blanca, tijeras por pinzas y un peinecito en la oreja que no tiene."""
    o = CAMARON; m.pieza('Camaron', o, 'Barco'); K = [(0, .0, .030, .033), (.030, .004, .040, .042), (.070, .008, .042, .044), (.105, .004, .036, .038), (.130, -.004, .026, .028)]; c1, c2 = rgb('#f0502f'), rgb('#ffa06b')
    m.loft([ovalo(o + V(0, y, z), X, Z, w, d, n=10, p=2.1) for y, z, w, d in K], lambda u, k, c, n: BLANCO if n[2] < -.6 and abs(c[0]) < .02 else (mz(c2, C0, .5) if n[2] > .55 else (c1 if int(u*8) % 2 else mz(c1, L2, .35))), 'Mojado', jit=.03)
    for i in range(3): m.mechon(o + V(0, .012, -.030), uni(V((i - 1)*.55, .10 + .5*(i == 1), -1)), .075, .022, .007, c1, c2, arriba=Y, mat='Mojado', perfil=((0, .4), (.7, 1), (1, .5)))          # cola
    for s in (1, -1):
        for i in range(2): m.tubo([o + V(s*.030, .020 + .022*i, .010), o + V(s*.062, .010 + .020*i, .018), o + V(s*.052, -.020, .024)], [.007, .006, .003], c2, n=4)
    m.loft([ovalo(o + V(0, y, .008), X, Z, r, r, n=10, p=2) for y, r in ((.112, .040), (.120, .049), (.128, .040))], W0, jit=.02)          # toallita al cuello
    h = o + V(0, .130, .0); m.pieza('CamaronCab', h, 'Camaron'); m.loft([ovalo(h + V(0, y, z), X, Z, w, d, n=10, p=2.1) for y, z, w, d in ((-.005, .0, .030, .030), (.020, .008, .044, .046), (.050, .010, .042, .046), (.075, .004, .028, .032), (.088, -.002, .010, .012))], lambda u, k, c, n: BLANCO if n[2] < -.55 and abs(c[0]) < .02 else mz(c1, c2, .3 + .5*max(0, n[2])), 'Mojado', jit=.03)
    m.mechon(h + V(0, .060, .030), uni(V(0, .40, 1)), .065, .014, .010, c1, c2, mat='Mojado')          # el pico de la frente
    for s in (1, -1):
        p = h + V(s*.036, .068, .034); m.tubo([h + V(s*.024, .055, .022), p], [.009, .008], c1, n=5); bola(m, p + V(s*.006, .010, .008), .024, BLANCO, 'Mojado', n=9); m.gema(p + V(s*.010, .011, .030), uni(V(s*.15, 0, 1)), .012, .003, NEGRO, 'Mojado', n=8, h2=.004)
        m.tubo([h + V(s*.006, .020, .048), h + V(s*.030, .016, .056), h + V(s*.050, .030, .050)], [.005, .005, .001], N1, n=4)          # bigotito
    m.pieza('Antenas', h + V(0, .070, .030), 'CamaronCab')
    for s in (1, -1): a = h + V(s*.012, .070, .034); m.tubo([a, a + V(s*.055, .075, .035), a + V(s*.140, .120, .030), a + V(s*.250, .110, .0), a + V(s*.330, .060, -.03)], [.0055, .0048, .0040, .0030, .0008], BLANCO, n=4)
    m.tijera = {}
    for l, s in (('D', 1), ('I', -1)):          # bracitos con tijera
        b = o + V(s*.040, .092, .014); m.pieza('CamBrazo' + l, b, 'Camaron'); e = b + V(s*.055, .012, .050); m.tubo([b, b + V(s*.045, -.014, .018), e], [.011, .010, .012], c1, n=6); m.pieza('Tijera' + l, e, 'CamBrazo' + l); d = uni(V(s*.25, .75, .60)); n_ = uni(np.cross(d, V(0, 0, 1)))
        bola(m, e, .017, O1, 'Metal', n=7); aro(m, e - d*.004 + n_*.026, uni(np.cross(d, n_)), .016, .005, L1, 'Mojado', n=9, n2=4); aro(m, e - d*.004 - n_*.026, uni(np.cross(d, n_)), .016, .005, L1, 'Mojado', n=9, n2=4)
        for t, nm in ((1, 'A'), (-1, 'B')): m.pieza(f'Hoja{l}{nm}', e, 'Tijera' + l); m.mechon(e, uni(d + n_*t*.13), .118, .013, .006, rgb('#dfe7f2'), BLANCO, arriba=np.cross(d, n_), mat='Metal', perfil=((0, .9), (.4, .85), (1, .02)), jit=.02)
        m.tijera[l] = dict(e=e, eje=uni(np.cross(d, n_)))


# ------------------------------------------------------------------------------ lo que lleva en las manos
ESPEJO = V(.98, 1.10, .42)          # centro de la empuñadura
def espejo(m):
    """Ojo de buey con marco de bronce, perlas, coral y una cabilla de timón por mango. El vidrio siempre lo refleja a él."""
    g = ESPEJO; m.pieza('Espejo', g, 'Pulpo'); c = g + V(0, .50, 0); m.espejo = dict(g=g, c=c, r=.300)
    m.loft([ovalo(g + Y*y, X, Z, r, r, n=9, p=2) for y, r in ((-.165, .018), (-.150, .032), (-.110, .036), (-.085, .024), (-.03, .030), (.03, .034), (.085, .028), (.110, .022), (.130, .036), (.165, .036), (.185, .026), (.22, .030))], lambda u, k, q, n: (M1 if k % 2 else M0) if .2 < u < .75 else O1, 'Metal', jit=.03)
    R = .300; m.loft([ovalo(c + Z*z, X, Y, r, r, n=30, p=2) for z, r in ((-.032, R - .02), (-.036, R + .028), (-.018, R + .050), (.018, R + .050), (.036, R + .030), (.032, R - .012), (.010, R - .025))], lambda u, k, q, n: O0 if n[2] > .5 else (O1 if n[2] > -.3 else O2), 'Metal', tapas=(True, False), jit=.03)
    for i in range(10): a = TAU*i/10; d = V(math.sin(a), math.cos(a), 0); m.gema(c + d*(R + .008) + Z*.036, Z, .017, .012, O2, 'Metal', n=6)
    m.gema(c - Z*.036, -Z, R*.80, .02, O2, 'Metal', n=20, h2=.004, arriba=Y); m.gema(c - Z*.056, -Z, .10, .014, O1, 'Metal', n=5, h2=.004, arriba=Y)
    m.caja(c + V(R + .062, 0, 0), X, Y, Z, (.030, .055, .026), O2, 'Metal', b=.3)          # bisagra
    # adornos del marco: caracoles, estrella y perlas
    for i, a in enumerate(np.linspace(-1.05, 1.05, 9)): d = V(math.sin(a), math.cos(a), 0); perla(m, c + d*(R + .062) + Z*.004, .030 - .012*abs(a), n=8)
    q = c + V(0, R + .075, .02); [m.mechon(q, V(math.sin(b), math.cos(b), 0), .098, .026, .020, rgb('#ff8a3c'), rgb('#ffc36b'), arriba=Z, perfil=((0, 1), (.5, .7), (1, .05))) for b in (TAU*j/5 for j in range(5))]
    for s in (1, -1): concha(m, c + V(s*(R*.78), -R*.80, .015), uni(V(s*.8, -.7, .1)), Z, .115, (C0, C2, C3), n=5)
    m.pieza('Vidrio', c, 'Espejo')          # el vidrio y, adentro, su cara: siempre lindo
    m.loft([ovalo(c + Z*z, X, Y, R*f, R*f, n=30, p=2) for z, f in ((.012, .93), (.020, .72), (.026, .40), (.028, .02))], lambda u, k, q, n: mz(mz(A2, A1, .5 + .5*(q[1] - c[1])/R), A0, .25*(u > .5)), 'Vidrio', tapas=(False, True), jit=.02)
    f = lambda x, y, z=0.0: c + V(x, y, .030 + z - .10*(x*x + y*y)); e = lambda x, y, rx_, ry_, col, z=0.0, mat='Mojado', n=14: m.gema(f(x, y, z), Z, rx_, .004, col, mat, n=n, h2=.012, arriba=Y, aplana=ry_/rx_)
    t = lambda c_: mz(c_, A1, .28); e(0, -.035, .125, .125, t(K1)); e(0, .092, .130, .072, t(E0), .004); e(-.085, .070, .045, .050, t(E1), .005); e(.085, .070, .045, .050, t(E1), .005); e(0, .150, .075, .045, t(E0), .005)
    for s in (1, -1): e(s*.050, -.015, .036, .040, t(BLANCO), .006); e(s*.048, -.018, .022, .024, t(T2), .009); m.tubo([f(s*(.050 + .042*math.cos(a)), -.012 + .042*math.sin(a), .014) for a in np.linspace(.2, math.pi - .2, 7)], [.003, .006, .007, .007, .007, .006, .003], N1, n=4); m.tubo([f(s*x, y, .012) for x, y in ((.008, -.075), (.040, -.080), (.070, -.066), (.078, -.046))], [.005, .006, .004, .001], N1, n=4)
    m.tubo([f(.034*x, -.108 - .006*(1 - x*x), .012) for x in np.linspace(-1, 1, 7)], [.002, .008, .011, .011, .011, .008, .002], L1, n=5)
    for x0, y0, x1, y1, w in ((-.215, .060, -.070, .215, .016), (-.225, -.005, -.010, .232, .008)): m.tubo([f(x0 + (x1 - x0)*u, y0 + (y1 - y0)*u, .010) for u in np.linspace(0, 1, 6)], [.001, w, w, w, w, .001], BLANCO, 'Brillo', n=4, aplana=.3, arriba=Z)
    m.pieza('Destello', c + Z*.04, 'Espejo', escala=.002); m.loft([ovalo(c + Z*z, X, Y, R*f, R*f, n=30, p=2) for z, f in ((.030, .94), (.042, .60), (.046, .02))], BLANCO, 'Cielo', tapas=(False, True), jit=0)          # cuando se carga de magia
    m.pieza('Grietas', c + Z*.03, 'Espejo', escala=.002)
    for i in range(9):
        a = TAU*i/9 + .3*math.sin(i*2); P = [f(.02, .03, .012)]; b = a
        for j in range(1, 5): b += .28*(-1)**(i + j); P.append(f(.02 + math.sin(b)*.062*j, .03 + math.cos(b)*.062*j, .012))
        m.tubo(P, [.010, .009, .007, .005, .002], NEGRO if i % 2 else BLANCO, 'Pelo', n=4, jit=0)

ABANICO = V(-.86, 1.02, .52); NAV = 9
def abanico(m):
    """Nueve navajas (las almejas) abiertas en abanico, con remache de perla, cinta y un pompón."""
    g = ABANICO; m.pieza('Abanico', g, 'Pulpo'); m.gema(g + Z*.034, Z, .034, .016, O1, 'Metal', n=10, h2=.012); perla(m, g + Z*.052, .020)
    b = g + V(0, -.040, 0); m.tubo([g, b, b + V(0, -.05, .01)], [.008, .007, .006], T1, 'Mojado', n=5); bola(m, b + V(0, -.075, .01), .030, L1, n=8); [m.mechon(b + V(0, -.085, .01), uni(V(.5*math.sin(a), -1, .5*math.cos(a))), .115, .012, .010, L1, L0) for a in (TAU*j/8 for j in range(8))]
    m.nav = []
    for i in range(NAV):
        z = .024 - .006*i; n = f'Nav{i}'; m.pieza(n, g, 'Abanico'); c = g + Z*z; L = .50
        S_ = []
        for u, w, t in ((.02, .018, .008), (.10, .026, .010), (.18, .034, .011), (.45, .037, .012), (.78, .036, .011), (.93, .030, .008), (1.0, .010, .003)): x = .035*math.sin(math.pi*u)*0; S_.append(np.array([c + V(x - w, L*u, 0), c + V(x - w*.35, L*u, t), c + V(x + w*.45, L*u, t*.9), c + V(x + w, L*u, 0), c + V(x + w*.3, L*u, -t*.55), c + V(x - w*.4, L*u, -t*.55)]))
        m.loft(S_, lambda u, k, q, nn, i=i: O1 if u < .16 else (mz(V0, S0, .55) if nn[2] < 0 else (mz(V1, S1, .35) if k == 0 else (mz(S0, W0, .35) if u > .86 else mz(mz(C2, C1, .4 + .6*u), W0, .30 + .55*(.5 + .5*math.sin(u*26)))))), 'Nacar', jit=.03)
        m.tubo([c + V(-.036, L*.44, .002), c + V(-.038, L*.78, .002), c + V(-.030, L*.95, .001), c + V(-.006, L*1.015, 0)], [.003, .0045, .004, .001], BLANCO, 'Metal', n=4)          # el filo
        m.nav.append(-math.radians(66) + math.radians(132)*i/(NAV - 1))

PEINE = V(.62, 1.55, -.42)
def peine(m):
    """Espina de pescado: la cola es el mango, las costillas los dientes; la cabeza todavía mira."""
    g = PEINE; m.pieza('Peine', g, 'Pulpo'); q = lambda x, y, z=0.0: g + V(x, y, z)
    m.tubo([q(0, -.10), q(0, .10), q(.006, .30), q(0, .46)], [.011, .013, .013, .012], [W1, W0], n=6); [m.gema(q(.003, .10 + .036*i), Y, .020, .010, W0, 'Pelo', n=6) for i in range(10)]
    for i in range(9): u = i/8; m.tubo([q(.004, .12 + .036*i), q(.055, .115 + .036*i), q(.125 - .035*abs(u - .45), .100 + .036*i)], [.0085, .0075, .002], [W1, W0], n=5); m.tubo([q(-.004, .12 + .036*i), q(-.035, .125 + .036*i), q(-.052, .118 + .036*i)], [.007, .006, .002], W1, n=5)
    for s in (1, -1): m.mechon(q(0, -.09), uni(V(s*.55, -1, 0)), .135, .040, .012, W0, rgb('#b9c6d6'), arriba=Z, dobla=V(s*.2, 0, 0), perfil=((0, .3), (.6, 1), (1, .15)))
    c = q(0, .525); m.loft([ovalo(c + V(0, y, 0), X, Z, w, d, n=10, p=2.1) for y, w, d in ((-.075, .034, .024), (-.040, .066, .036), (.010, .066, .036), (.055, .042, .026), (.080, .012, .010))], lambda u, k, qq, n: W0 if n[0] > -.3 else W1, jit=.03); m.gema(c + V(.018, .006, .034), Z, .020, .006, NEGRO, 'Pelo', n=8, h2=.01); m.gema(c + V(-.018, .006, -.034), -Z, .020, .006, NEGRO, 'Pelo', n=8, h2=.01); m.gema(c + V(.018, .009, .041), Z, .008, .002, BLANCO, 'Brillo', n=5)

PERFUME = V(-.66, 1.50, -.36)
def perfume(m):
    """Frasco de vidrio tallado; la perilla es un pez globo que cada vez se sorprende igual."""
    g = PERFUME; m.pieza('Perfume', g, 'Pulpo'); q = lambda x, y, z=0.0: g + V(x, y, z)
    m.loft([ovalo(q(0, y), X, Z, r, r*.72, n=8, p=2.0, fase=.5) for y, r in ((-.105, .070), (-.090, .098), (.0, .112), (.075, .088), (.105, .040), (.120, .034))], lambda u, k, c, n: (T0, T1, T2, T1)[k % 4], 'Vidrio', jit=.05)
    m.gema(q(0, -.01, .082), Z, .042, .008, L1, 'Mojado', n=10, h2=.002, aplana=.8); m.mechon(q(0, .0, .088), -Y, .050, .036, .006, L1, L1, arriba=Z, mat='Mojado', perfil=((0, 1), (1, .05)))          # etiqueta: corazón
    m.tubo([q(0, .115), q(0, .150)], [.040, .036], [O1, O0], 'Metal', n=9); m.tubo([q(0, .145), q(0, .185)], [.022, .020], O1, 'Metal', n=8); m.tubo([q(-.005, .178), q(.045, .186, .02), q(.075, .188, .032)], [.014, .012, .016], O0, 'Metal', n=7); m.boquilla = q(.085, .188, .036)
    m.tubo([q(0, .178), q(-.055, .190, -.01), q(-.115, .150, -.01), q(-.150, .090, 0)], [.011, .011, .011, .012], L2, n=6)
    c = q(-.170, .020); m.pieza('PezGlobo', q(-.152, .085), 'Perfume'); r = .085; bola(m, c, r, lambda u, k, qq, n: mz(P1, P0, .5 + .5*n[1]) if n[1] > -.35 else W0, 'Mojado', n=12, eje=Y, jit=.03)
    for i in range(26): y = 1 - 2*(i + .5)/26; h = math.sqrt(1 - y*y); a = i*2.39996; d = V(h*math.sin(a), y, h*math.cos(a)); (d[2] < .72 or abs(d[0]) > .62) and m.mechon(c + d*r*.97, d, .034, .010, .010, P2, P1, perfil=((0, 1), (1, .05)))
    for s in (1, -1): e = uni(V(s*.42, .26, 1)); bola(m, c + e*r*.92, .027, BLANCO, 'Mojado', n=9); m.gema(c + e*(r*.92 + .026), e, .012, .003, NEGRO, 'Mojado', n=7, h2=.004); m.mechon(c + V(s*r*.92, -.004, -.01), uni(V(s, .1, -.35)), .055, .024, .006, P1, P0, arriba=Y, perfil=((0, .5), (.6, 1), (1, .6)))
    aro(m, c + V(0, -.012, r*.99), Z, .013, .0065, L0, 'Mojado', n=9, n2=4); m.gema(c + V(0, -.012, r*.99), Z, .010, .002, BOCA, 'Pelo', n=7); m.pez = c


SUELTAS = ('Fx', 'Globo', 'Pupila', 'Parpado', 'Bajo', 'Equis', 'Mareo', 'Risa', 'Ojo', 'Pepino', 'Espejo', 'Vidrio', 'Destello', 'Grietas', 'Abanico', 'Nav', 'Peine', 'Perfume', 'PezGlobo', 'Camaron', 'Antenas', 'CamBrazo', 'Tijera', 'Hoja', 'Trompa', 'Br', 'Fondo', 'Lengua', 'Pelada')
SIN = ('Brillo', 'Azul', 'Rosa', 'Cielo', 'FxSol', 'FxRojo')

# ------------------------------------------------------------------------------ las otras pieles
RAMPA = dict(R=(R3, R2, R1, R0), G=(O3, O2, O1, O0), P=(rgb('#6d6690'), rgb('#a59fc4'), rgb('#d9d4ea'), rgb('#fbf8ff')))
MAT_TONO = dict(R='Mojado', G='Oro', P='Pelo')
def tono(T, c):
    """Lleva un color de su piel a la rampa de otra piel, según lo claro que sea."""
    l = lim_((float(np.dot(np.clip(c, 0, 1)**(1/2.2), (.30, .55, .15))) - .22)/.62); q = RAMPA[T]; f = l*3; i = min(2, int(f)); return mz(q[i], q[i + 1], f - i)
def pieles(m, antes):
    """Tres pieles más, apenas más grandes que la suya, escondidas en el centro de cada pieza: al crecer salen a manchas."""
    m.tonos = []
    for n in [n for n in m.orden if any(f[3] == 'Piel' for f in m.piezas[n]['caras'])]:
        F = [(f, a) for f, a in zip(m.piezas[n]['caras'], antes[n]) if f[3] == 'Piel']; q = {}; g = .0060 if not n.startswith('Br') else (.0055 if int(n.split('_')[1]) < 7 else .0035)
        for f, _ in F:
            for x in f[0]: k = tuple(np.round(x, 4)); q[k] = q.get(k, 0) + f[1]
        for T in 'RGP':
            nt = f'Tono{T}_{n}'; m.pieza(nt, m.piezas[n]['pivote'], n, escala=.002); m.tonos.append(nt)
            for f, a in F:
                p = np.array([x + uni(q[tuple(np.round(x, 4))])*g for x in f[0]]); luz = np.clip(f[2]/np.maximum(1e-4, a), 0, 1.2); m.cara(p, f[1], np.clip(tono(T, a)*luz, 0, 1), MAT_TONO[T])
    # anillos azules de la furia: los del pulpo más peligroso del mar
    def anillo(p, n, r, arriba): m.gema(p, n, r*1.28, .006, R3, 'Mojado', n=12, h2=.02, arriba=arriba); aro(m, p + n*.004, n, r*.86, r*.20, BLANCO, 'Azul', n=14, n2=4, arriba=arriba)
    m.en('TonoR_Cabeza')
    for a, y, r in ((.62, 1.70, .046), (-.62, 1.70, .046), (0, 1.80, .050), (1.15, 1.42, .052), (-1.15, 1.42, .052), (1.6, 1.62, .058), (-1.6, 1.62, .058), (2.2, 1.40, .062), (-2.2, 1.40, .062), (2.75, 1.66, .062), (-2.75, 1.66, .062), (3.14, 1.42, .066), (1.0, 1.84, .044), (-1.0, 1.84, .044), (2.3, 1.84, .050), (-2.3, 1.84, .050)): p, n = sup(CABEZA, y, a, .010); anillo(p, n, r, Y)
    for k in range(8):
        for i in range(9): q = m.brazo[(k, i)]; r = GROSOR[i] + (GROSOR[i + 1] - GROSOR[i])*.5; m.en(f'TonoR_Br{NOM[k]}_{i}'); w = .55*(-1)**i; e = uni(-q['b']*math.cos(w) + q['l']*math.sin(w)); anillo(q['p'] + q['d']*LARGO[i]*.5 + e*(r*1.0 + .004), e, r*.36, q['d'])


def construir(con_clips=True, solo=None, fx=True):
    m = Modelo(NOMBRE, 17); materiales(m); m.angulo = ANGULO
    cuerpo(m); cuello(m); brazos(m); cabeza(m); ojos(m); peluca(m); barco(m); camaron(m); espejo(m); abanico(m); peine(m); perfume(m)
    if fx: import pulpo_efectos as F; F.efectos(m)
    antes = {n: [f[2].copy() for f in m.piezas[n]['caras']] for n in m.orden}
    luz = dict(sin_mats=SIN, minimo=.44, gama=.80, tinte=(.97, .90, .98)); solo_ = lambda *g: [n for n in m.orden if not n.startswith(g)]
    m.hornear_luz(sin_piezas=[n for n in m.orden if n.startswith(SUELTAS)], dist=.50, **luz)
    m.hornear_luz(sin_piezas=[n for n in m.orden if not (n.startswith('Br') or n == 'Faldon')] , dist=.30, suelo=-1e9, **{**luz, 'sin_mats': SIN}) if False else None
    m.hornear_luz(sin_piezas=solo_('Br'), dist=.26, suelo=-1e9, **luz)
    for g in (('Espejo', 'Vidrio'), ('Abanico', 'Nav'), ('Peine',), ('Perfume', 'PezGlobo'), ('Camaron', 'CamBrazo', 'Antenas')): m.hornear_luz(sin_piezas=solo_(*g), dist=.12, suelo=-1e9, **luz)
    pieles(m, antes)
    if con_clips:
        import pulpo_ataques as A; A.animar(m, solo)
    else: m.clip('Reposo', .1, lambda t: {'Cuerpo': dict(t=V(0, 3e-5, 0))})
    return m

if __name__ == '__main__':
    ruta = sys.argv[1] if len(sys.argv) > 1 else os.path.join(RAIZ, 'arte3d/pruebas/pulpo/Pulpo_vanidoso.glb'); os.makedirs(os.path.dirname(ruta) or '.', exist_ok=True)
    quieto = len(sys.argv) > 2 and sys.argv[2] == '--quieto'
    m = construir(not quieto, None if quieto or len(sys.argv) <= 2 else set(sys.argv[2].split(','))); print(m.escribir(ruta), ruta, len(m.orden), 'piezas')
