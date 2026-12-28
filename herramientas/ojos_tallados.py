"""ojos_tallados.py: ojos de gato con la misma talla que los de siempre (ojo_vivo en maine_coon_vivo.py): iris en capas de facetas, párpado con volumen y su línea gruesa, ceja y la cuenca en sombra.
Entre uno y otro cambia la forma del ojo, la pupila y el arco del párpado; el acabado es el mismo. Va en las medidas del modelo (sin la escala del juego). Solo numpy."""
import math
import numpy as np
from prismas import Modelo, V, mz, rgb, uni
from raton_ladron import tela
O0, O1, O2, O3, O4, O5 = (rgb(c) for c in ('#ffd58e', '#f9ad4c', '#ec8426', '#cb5f16', '#8d3a10', '#5a230d')); C0, C1, C2 = (rgb(c) for c in ('#fff6e6', '#fbe6c2', '#e8c997')); K1 = rgb('#ea8d88'); U0, U1, U2 = (rgb(c) for c in ('#5a4a48', '#2c2020', '#120c0d'))
AMBAR = LUZ_, MEDIO, BORDE = (1.0, .8745, .3843), (1.0, .7176, .1765), (.9843, .549, .1098)
# material -> (tono del iris, sombra, alfa); los demás son pelo
IRIS = {'Iris': (1.0, 1.0, .40), 'IrisMedio': (.5, 1.0, .40), 'IrisLuz': (0.0, 1.0, .42), 'IrisSombra': (1.0, .60, .40), 'Reflejo': (.85, .42, .40), 'Reflejo2': (.6, .66, .40), **{f'I{k}': (k/10, 1.0, .40) for k in range(11)}}

class Talla:
    def __init__(g, sg, c, n, s, u, R, ella, de):
        g.de = de
        g.sg, g.c, g.n, g.s, g.u, g.R, g.ella = sg, np.asarray(c, float), np.asarray(n, float), np.asarray(s, float), np.asarray(u, float), R, ella; g.m = m = Modelo('ojo', 11 if sg > 0 else 12)
        for q in ('Cabeza', 'Pupila', 'PupilaG', 'Parpado'): m.pieza(q, g.c)
        m.jit, m.jit_p = .03, .02
        for q in ('Pelo', 'Brillo', 'Fijo', *IRIS): m.material(q)
    def d(g, x, y): x, y = math.radians(x*g.sg), math.radians(y); return g.n*math.cos(x)*math.cos(y) + g.s*math.sin(x)*math.cos(y) + g.u*math.sin(y)
    def q(g, x, y, r): return g.c + g.d(x, y)*(g.R + r)
    def dp(g, x, y): x, y = math.radians(x*g.sg), math.radians(y); return g.s*math.sin(x) + (g.n*math.cos(y) + g.u*math.sin(y))*math.cos(x)      # en los párpados, que giran sobre su lado
    def capas(g, C, capas, col, mat, jit=.01, cen=None, tapa=True):
        """capas: (cuánto del contorno, a qué altura sobre el globo)"""
        C = np.asarray(C, float); cen = C.mean(0) if cen is None else np.asarray(cen, float); g.m.loft([np.array([g.q(*(cen + (p - cen)*f), r) for p in C]) for f, r in capas], col, mat, (False, tapa), jit, 0.0)
    def ovalo(g, x, y, a, b, n, gira=0.0): t0 = math.radians(gira); return np.array([(x + math.cos(t)*a*math.cos(t0) - math.sin(t)*b*math.sin(t0), y + math.cos(t)*a*math.sin(t0) + math.sin(t)*b*math.cos(t0)) for t in (2*math.pi*(k + .5)/n for k in range(n))])
    def raya(g, P, ancho, alto, col, perfil, r=.0, hueso='Cabeza'): g.m.en(hueso); g.m.trazo([(g.q(x, y, r), g.d(x, y)) for x, y in P], ancho, alto, col, 'Pelo', perfil)

def mueve(P, az, k): return np.array([(x + az.uniform(-k, k), y + az.uniform(-k, k)) for x, y in P])
def iris(g, C, cen, sombra=.985):
    """Tres capas de facetas, de lo oscuro del borde a la luz de abajo, con los cortes corridos para que ninguna calce con la otra; arriba, la sombra que echa el párpado."""
    m, az = g.m, g.m.az; baja = lambda f, y, ex=1.0, ey=1.0, salta=1, k=1.2: mueve([(cen[0] + (p[0] - cen[0])*f*ex, (p[1] - cen[1])*f*ey + y) for p in C[::salta]], az, k)
    g.capas(baja(1.02, cen[1], k=0), ((1, .0085), (.62, .0085)), V(1, 1, 1), 'Iris', .035, (cen[0], cen[1])); g.capas(baja(.87, cen[1] - 4.5, 1.0, .88), ((1, .0110), (.60, .0110)), V(1, 1, 1), 'IrisMedio', .035, (cen[0], cen[1] - 4)); g.capas(baja(.70, cen[1] - 9.5, 1.12, .74, 2, 1.6), ((1, .0132), (.55, .0132)), V(1, 1, 1), 'IrisLuz', .02, (cen[0], cen[1] - 8.5))
    A = [p for p in C if p[1] > cen[1] + 2]; X = [(cen[0] + (p[0] - cen[0])*sombra, cen[1] + (p[1] - cen[1])*sombra) for p in A]; B = [(cen[0] + (p[0] - cen[0])*.90, cen[1] + (p[1] - cen[1])*.70 + (1.8 if i % 2 else -1.0)) for i, p in enumerate(A)]
    for i in range(len(A) - 1):
        for t in ((X[i], X[i + 1], B[i + 1]), (X[i], B[i + 1], B[i])): P = np.array([g.q(*z, .0142) for z in t]); no = np.cross(P[1] - P[0], P[2] - P[0]); P = P if no @ g.n > 0 else P[::-1]; m.cara(P, g.n, V(1, 1, 1)*az.uniform(.86, 1.10), 'IrisSombra')
def cuenta(g, a, b, x0, y0, sube, n, reflejo=62, punta=0.0):
    """La pupila, tallada como una cuenta negra: facetas con volumen, y abajo le entra el color del ojo. punta: cuánto se afina arriba y abajo (0 redonda, 1 rombo)."""
    m, az = g.m, g.m.az; E = np.array([(x0 + math.copysign(abs(math.cos(t))**(1 + punta), math.cos(t))*a, y0 + math.sin(t)*b) for t in (2*math.pi*(k + .5)/n for k in range(n))]); F = ((1, .0150), (.86, .0225), (.56, .0290), (.22, .0325)); ce = np.array((x0, y0)); Q = [np.array([g.q(*(ce + (p - ce)*f), r + sube) for p in E]) for f, r in F]
    for i in range(3):
        for k in range(n):
            k2 = (k + 1) % n; P = np.array([Q[i][k], Q[i][k2], Q[i + 1][k2], Q[i + 1][k]]); no = np.cross(P[1] - P[0], P[2] - P[0]); no /= np.linalg.norm(no); s_ = 1 if no @ g.n > 0 else -1; no = no*s_; bajo = abs((math.degrees(2*math.pi*(k + 1)/n) - 270 + 180) % 360 - 180)
            if i == 0 and bajo < reflejo: mat, c = 'Reflejo', V(1, 1, 1)*az.uniform(.80, 1.05)*(1.10 - bajo/reflejo*.45)
            elif i == 1 and bajo < reflejo*.55: mat, c = 'Reflejo', V(1, 1, 1)*az.uniform(.48, .62)
            else: mat, c = 'Pelo', mz(U2, U1, max(0, min(1, .30 + 1.5*(no @ g.u))))*az.uniform(.85, 1.15)
            m.cara(P[::s_], no, c, mat)
    T = Q[3]; no = np.cross(T[1] - T[0], T[2] - T[0]); m.cara(T if no @ g.n > 0 else T[::-1], g.n, mz(U2, U1, .35), 'Pelo')
def brillos(g, L):
    """L: (x, y, a, b, lados, giro, altura). Caen del mismo lado en los dos ojos."""
    g.m.en('Pupila')
    for x, y, a, b, n, gi, r in L:
        E = np.array([g.q(p[0]*g.sg, p[1], r) for p in g.ovalo(x, y, a, b, n, gi)]); M = E.mean(0) + g.n*.0022
        for k in range(n): P = np.array([E[k], E[(k + 1) % n], M]); no = np.cross(P[1] - P[0], P[2] - P[0]); g.m.cara(P if no @ g.n > 0 else P[::-1], g.n, V(1, 1, 1), 'Brillo')
def cuenca(g, C, cen, ancho, alto=1.0):
    """El reborde oscuro, con canto: sale del pelaje y vuelve a entrar hacia el iris. ancho(p) en grados, por punto."""
    W = np.array([ancho(p) for p in C]); v = C - cen; u = v/np.linalg.norm(v, axis=1, keepdims=True); aro = lambda k, r: np.array([g.q(*(p + d*w*k), r) for p, d, w in zip(C, u, W)]); g.m.en('Cabeza')
    g.m.loft([aro(1.35, -.016), aro(1.0, .006*alto), aro(.42, .0165*alto), aro(0, .0125), aro(-.20, .0050)], lambda uu, k, c, no: mz(U2, U1, .95) if uu < .5 else U2, 'Pelo', (False, False), .06, 0.0)

def _gota(r, y0, punta, ang, sg, n=64):
    """El contorno de una gota: un círculo de radio r a la altura y0 y una punta a esa distancia, inclinada hacia la oreja."""
    a = math.radians(ang); T = np.array([math.cos(a)*punta*sg, y0 + math.sin(a)*punta]); C = [np.array([math.cos(t)*r, y0 + math.sin(t)*r*1.08]) for t in np.linspace(0, 2*math.pi, n, endpoint=False)]; o = []
    for p in C:                                                 # lo que mira a la punta se estira hacia ella, con los lados apenas hundidos
        d = (p - (0, y0))/r; k = max(0.0, float(d @ ((T - (0, y0))/np.linalg.norm(T - (0, y0))))); o.append(p + (T - p)*(max(0, k - .30)/.70)**2.4*.96)
    return np.array(o)
def puesto(g, C, cen):
    """El contorno, ya en su lugar de la cara: más chico, subido e inclinado como diga el o ella. Devuelve también cuánto se achicó y cuánto subió."""
    C, cen = np.array(C, float), np.array(cen, float); a, y0 = g.de['achica'], g.de['sube']; C = cen + (C - cen)*a; C[:, 1] += y0 + C[:, 0]*g.de['inclina']; g.C, g.cen = C, cen + (0, y0); return C, g.cen, a, y0
def bola(g, C, cen, F, pinta, sube=0.0, giro=0.0):
    """El ojo entero abombado y tallado: anillos del contorno hacia el centro, F = (cuánto, a qué altura). pinta(anillo, faceta, ángulo desde afuera, cara): material y color. giro: cuánto se corre cada anillo, en facetas."""
    n = len(C); vu = lambda f, k: cen + (C[int(k) % n]*(1 - k % 1) + C[(int(k) + 1) % n]*(k % 1) - cen)*f; Q = [[g.q(*vu(f, k + i*giro), r + sube) for k in range(n)] for i, (f, r) in enumerate(F)]
    for i in range(len(F) - 1):
        for k in range(n):
            k2 = (k + 1) % n; P = np.array([Q[i][k], Q[i][k2], Q[i + 1][k2], Q[i + 1][k]]); no = np.cross(P[2] - P[0], P[3] - P[1]); no /= np.linalg.norm(no); s_ = 1 if no @ g.n > 0 else -1; d = vu(1, k + (i + .5)*giro + .5) - cen; mat, c = pinta(i, k, math.degrees(math.atan2(d[1], d[0])) % 360, no*s_); g.m.cara(P[::s_], no*s_, c, mat)
    M = g.q(*cen, F[-1][1] + sube); mat, c = pinta(len(F) - 1, 0, 90, g.n)                 # la cara del medio, desde el centro: así cierra bien también en un contorno hundido
    for k in range(n): P = np.array([Q[-1][k], Q[-1][(k + 1) % n], M]); g.m.cara(P if np.cross(P[1] - P[0], P[2] - P[0]) @ g.n > 0 else P[::-1], g.n, c, mat)
    g.F = F
def altura(g, x, y):
    """Lo que sobresale la bola en ese punto: ahí se apoyan los brillos."""
    d = np.array((x, y)) - g.cen; l = np.linalg.norm(d)
    if l < 1e-6: return g.F[-1][1]
    u, m = d/l, 1e-9
    for a, b in zip(g.C, np.roll(g.C, -1, 0)):
        M = np.array([u, a - b]).T
        if abs(np.linalg.det(M)) > 1e-9: s, w = np.linalg.solve(M, a - g.cen); m = max(m, s) if s > 0 and -1e-6 <= w <= 1 + 1e-6 else m
    f = l/m; return float(np.interp(f, [q[0] for q in g.F[::-1]], [q[1] for q in g.F[::-1]]))
def brillo(g, P, cen, hueso='Pupila', sale=.0030, espejo=True):
    """Un brillo de cualquier forma, tallado en gajos y apoyado en la bola. espejo: en los dos ojos cae del mismo lado."""
    g.m.en(hueso); q = lambda p, k=0: g.q(p[0]*(g.sg if espejo else 1), p[1], altura(g, p[0]*(g.sg if espejo else 1), p[1]) + sale + k); M = q(cen, .0012); E = [q(p) for p in P]
    for k in range(len(E)): T = np.array([E[k], E[(k + 1) % len(E)], M]); no = np.cross(T[1] - T[0], T[2] - T[0]); g.m.cara(T if no @ g.n > 0 else T[::-1], g.n, V(1, 1, 1), 'Brillo')
def negro(g, no, k=1.0): return 'Pelo', mz(U2, U1, max(0, min(1, .30 + 1.5*(no @ g.u))))*g.m.az.uniform(.85, 1.15)*k
def lunita(g, x, y, r, gira, hueso='Pupila', muerde=.50, n=9):
    """Un brillo en forma de luna: dos arcos que se juntan en las puntas."""
    A = np.radians(np.linspace(-122, 122, n)); f = np.array([(math.cos(q), math.sin(q)) for q in A])*r; p = f*(1, 1); p[:, 0] = f[0, 0] + (f[:, 0] - f[0, 0])*(1 - muerde); t0 = math.radians(gira); R = np.array([[math.cos(t0), -math.sin(t0)], [math.sin(t0), math.cos(t0)]]); f, p = (q @ R.T + (x, y) for q in (f, p)); g.m.en(hueso)
    for k in range(n - 1):
        T = np.array([g.q(z[0]*g.sg, z[1], altura(g, z[0]*g.sg, z[1]) + .0052 + (.0014 if e and 0 < i_ < n - 1 else 0)) for z, e, i_ in ((f[k], 0, k), (f[k + 1], 0, k + 1), (p[k + 1], 1, k + 1), (p[k], 1, k))]); no = np.cross(T[2] - T[0], T[3] - T[1]); g.m.cara(T if no @ g.n > 0 else T[::-1], g.n, V(1, 1, 1), 'Brillo')
def deg(a, b): return abs((a - b + 180) % 360 - 180)

def cachorro(g):
    """Gatito: la pupila grande y abombada de un gato de noche, en un ojo ancho que sube hacia la oreja."""
    C, cen, a, y0 = puesto(g, [(40, 14), (32, 22), (20, 27.5), (5, 29), (-11, 26), (-24, 18), (-33, 7.5), (-37.5, -5), (-30, -15), (-18, -21.5), (-4, -24.5), (12, -23), (25, -16), (35, -3)], (0, 1))
    cuenca(g, C, cen, lambda p: 5.2 + 4.8*max(0, (p[0] - 26)/14)*(p[1] > 5) + 1.4*(p[0] < -34)); iris(g, C, cen); g.m.en('Pupila'); cuenta(g, 21.5*a, 23.5*a, -1.0, 1.2 + y0, 0, 12); g.m.en('PupilaG'); cuenta(g, 25.0*a, 25.5*a, -1.0, 1.0 + y0, .0022, 12)
    brillos(g, ((7.5*a, 11.0*a + y0, 6.4*a, 7.8*a, 6, -18, .0345), (-8.5*a, -9.0*a + y0, 3.2*a, 3.6*a, 5, 10, .0335)))

def luna(g):
    """Luna: casi negro, como un pozo de noche. El brillo es una lunita, y el color se junta abajo."""
    C, cen, a, y0 = puesto(g, [(37, 9), (30, 18), (17, 23.5), (2, 25), (-13, 22.5), (-26, 15), (-34, 4), (-34.5, -8), (-28, -18), (-16, -25), (-1, -28), (14, -26.5), (27, -19.5), (35.5, -7)], (0, -2)); m, az = g.m, g.m.az
    cuenca(g, C, cen, lambda p: 4.6 + 3.0*max(0, (p[0] - 24)/14)*(p[1] > 2)); g.m.en('Cabeza')
    def pinta(i, k, ang, no):
        b = deg(ang, 270)
        if i == 0 and b < 74: return ('I0' if b < 26 else 'I2' if b < 50 else 'I6'), V(1, 1, 1)*(1.10 - .22*b/74)*az.uniform(.93, 1.05)
        if i == 1 and b < 60: return ('I1' if b < 26 else 'I4'), V(1, 1, 1)*(1.06 - .34*b/60)*az.uniform(.93, 1.05)
        if i == 2 and b < 48: return 'I6', V(1, 1, 1)*(.72 - .36*b/48)*az.uniform(.92, 1.06)
        return negro(g, no)
    bola(g, C, cen, ((1.0, .0075), (.86, .0165), (.70, .0225), (.44, .0285), (.18, .0310)), pinta)
    lunita(g, 5.5*a, 3.0*a + y0, 12.0*a, 30)
    es = lambda x, y, r: ([(x + math.cos(q)*r*(1 if i % 2 == 0 else .38), y + math.sin(q)*r*(1 if i % 2 == 0 else .38)) for i, q in enumerate(np.linspace(math.pi/2, 2.5*math.pi, 9)[:-1])], (x, y))
    brillo(g, *es(-12.5*a, -1.5*a + y0, 5.0*a)); [brillo(g, *es(x*a, y*a + y0, r*a), hueso='PupilaG', sale=.0042) for x, y, r in ((-18.0, 9.5, 3.6), (17.0, -6.0, 4.6), (-3.5, -8.5, 3.4))]

def corona(g, C, cen, a, y0, rx, ry, n):
    """Lo de adentro de Eclipse: el anillo encendido con sus puntas, la pupila al medio y dos brillos."""
    m, az = g.m, g.m.az; cuenca(g, C, cen, lambda p: 4.4); g.capas(C, ((1.02, .0085), (.60, .0085)), V(1, 1, 1), 'I9', .05, cen)
    # el anillo: gajos encendidos con un canto hacia la pupila, y las puntas de la corona, más claras
    g.m.en('Cabeza'); e = lambda k, f, r: g.q(*(cen + (np.array((math.cos(2*math.pi*k/n)*rx, math.sin(2*math.pi*k/n)*ry))*a*f)), r)
    def cara(P, mat, s): P = np.array(P); no = np.cross(P[1] - P[0], P[2] - P[0]); no = no if no @ g.n > 0 else -no; P = P if np.cross(P[1] - P[0], P[2] - P[0]) @ g.n > 0 else P[::-1]; m.cara(P, no/np.linalg.norm(no), V(1, 1, 1)*s, mat)
    for k in range(n):
        s = az.uniform(.94, 1.06)*(1.0 - .16*max(0, math.sin(2*math.pi*k/n))); cara((e(k - .5, .93, .0105), e(k + .5, .93, .0105), e(k + .5, .70, .0125), e(k - .5, .70, .0125)), 'I5', s)
        largo = .94 if k % 2 == 0 else .855; cara((e(k - .46, .67, .0138), e(k, largo, .0122), e(k, .67, .0146)), 'I1', s*1.02); cara((e(k, .67, .0146), e(k, largo, .0122), e(k + .46, .67, .0138)), 'I0', s*1.08)
    g.m.en('Pupila'); cuenta(g, 21.8*a, 21.0*a, 0, y0, .0010, 14, 0); g.m.en('PupilaG'); cuenta(g, 25.0*a, 24.2*a, 0, y0, .0020, 14, 0)
    brillos(g, ((8.6*a, 9.6*a + y0, 6.4*a, 6.4*a, 8, 0, .0342), (-9.0*a, -9.6*a + y0, 2.9*a, 2.9*a, 6, 0, .0335)))
def eclipse(g):
    """Eclipse: un ojo redondo con la pupila enorme justo al medio, y alrededor el anillo encendido, con sus puntas de luz."""
    n = 16; C, cen, a, y0 = puesto(g, [(math.cos(q)*31, math.sin(q)*29.5) for q in (2*math.pi*(k + .5)/n for k in range(n))], (0, 0)); corona(g, C, cen, a, y0, 31, 29.5, n)

def vetas(g, C, cen, borde):
    """La bolita de vidrio: todo color, con las vetas que giran hacia el centro."""
    az = g.m.az; cuenca(g, C, cen, borde); g.m.en('Cabeza')
    def pinta(i, k, ang, no):
        alto = math.sin(math.radians(ang)); veta = k % 2; t = [9, 6, 3, 2, 1][i] - (2 if veta else 0) + (1.5 if alto > .3 else -2.0 if alto < -.3 else 0); s = (1.0 - .34*max(0, alto)*(1 - .14*i) + .12*max(0, -alto))*(1.06 if veta else .93)*az.uniform(.96, 1.05); return f'I{int(max(0, min(10, round(t))))}', V(1, 1, 1)*s
    bola(g, C, cen, ((1.0, .0075), (.84, .0165), (.62, .0225), (.38, .0265), (.16, .0285)), pinta, giro=.38)
def canica(g):
    """Canica: una bolita de vidrio tallado, todo color, con las vetas que giran y la raya fina de gato."""
    n = 14; C, cen, a, y0 = puesto(g, [(math.cos(q)*33.5, math.sin(q)*(28 if math.sin(q) > 0 else 27)) for q in (2*math.pi*(k + .5)/n for k in range(n))], (0, 0)); m, az = g.m, g.m.az
    vetas(g, C, cen, lambda p: 4.2 + 2.6*max(0, (p[0] - 24)/10)*(p[1] > 0))
    def raya(x0, y0_, an, al, sube, p=1.5, N=6, ancho=(-1, 0, 1)):
        S = np.linspace(-1, 1, N + 1); w = lambda t: an*max(0, 1 - abs(t)**p); L = [[(x0 + s*w(t), y0_ + al*t) for s in ancho] for t in S]; Q = [[g.q(x, y, altura(g, x, y) + sube + .0008 + .0024*(1 - abs(ancho[i])**2)) for i, (x, y) in enumerate(f)] for f in L]
        for A, B in zip(Q[:-1], Q[1:]):
            for i in range(len(ancho) - 1): P = np.array([A[i], A[i + 1], B[i + 1], B[i]]); no = np.cross(P[2] - P[0], P[3] - P[1]); no /= max(1e-12, np.linalg.norm(no)); s_ = 1 if no @ g.n > 0 else -1; m.cara(P[::s_], no*s_, *negro(g, no*s_)[::-1])
    g.m.en('Pupila'); raya(0, y0 - .5, 7.4*a, 22.5*a, .0006); g.m.en('PupilaG'); raya(0, y0 - .5, 19.0*a, 23.5*a, .0034, 2.2, 8, (-1, -.5, 0, .5, 1))
    brillo(g, g.ovalo(11.5*a, 11.5*a + y0, 7.6*a, 5.8*a, 7, -28), (11.5*a, 11.5*a + y0), sale=.0082); brillo(g, g.ovalo(-13.0*a, -11.0*a + y0, 3.0*a, 2.6*a, 5, 0), (-13.0*a, -11.0*a + y0), sale=.0076)

def gota(g):
    """Gota (la G3b que eligió wAr): negra y brillante, con la punta hacia la oreja, un hilo de color por el borde de abajo y el brillo en forma de gota."""
    P = _gota(28.5, -1.5, 44.0, 54, 1, 16); mx = (P[:, 0].min() + P[:, 0].max())/2; C, cen, a, y0 = puesto(g, P - (mx, 0), (-mx, -1.5)); m, az = g.m, g.m.az; cuenca(g, C, cen, lambda p: 4.2); g.m.en('Cabeza')
    def pinta(i, k, ang, no):
        b = deg(ang, 262)
        if i == 0 and b < 84: return ('I0' if b < 34 else 'I3' if b < 62 else 'I7'), V(1, 1, 1)*(1.10 - .30*b/84)*az.uniform(.93, 1.05)
        if i == 1 and b < 60: return 'I8', V(1, 1, 1)*(.40 - .20*b/60)*az.uniform(.92, 1.06)
        return negro(g, no)
    bola(g, C, cen, ((1.0, .0080), (.855, .0170), (.69, .0232), (.44, .0285), (.18, .0310)), pinta); x0 = cen[0]*g.sg
    q = np.array([(0, -6.8), (5.2, -4.4), (6.6, .4), (4.8, 5.4), (2.6, 12.0), (-3.6, 5.6), (-6.4, .8), (-5.0, -4.6)])*a; t0 = math.radians(-24); R = np.array([[math.cos(t0), -math.sin(t0)], [math.sin(t0), math.cos(t0)]]); z = np.array((5.5*a + x0, 3.6*a + y0)); brillo(g, q @ R.T + z, z)
    brillo(g, g.ovalo(-8.5*a + x0, -10.0*a + y0, 3.6*a, 3.6*a, 6, 0), (-8.5*a + x0, -10.0*a + y0)); brillo(g, g.ovalo(9.5*a + x0, -10.5*a + y0, 4.2*a, 4.0*a, 6, 0), (9.5*a + x0, -10.5*a + y0), 'PupilaG', .0040); brillo(g, g.ovalo(-12.0*a + x0, 3.0*a + y0, 2.6*a, 2.6*a, 5, 0), (-12.0*a + x0, 3.0*a + y0), 'PupilaG', .0040)

# el y ella: achica el tamaño del ojo · mete cuánto se hunde en la cuenca (todo se encoge hacia su centro) · sube e inclina lo mueven · monta cuántos grados lo tapa el párpado, y ceno cuánto más del lado de la nariz · punta a qué altura bajan sus dos puntas
# cae: cuánto baja la línea del párpado por fuera del ojo, en los que tienen punta
# lo que el juego hace distinto con cada uno: cierra, cuánto gira el párpado respecto de las animaciones; mira, cuánto se mueve la pupila; abulta: cuánto se levanta el párpado al bajar, para pasar por encima de la pupila (de a poco, entre los dos giros de baja, que en él parten antes porque su párpado descansa más arriba); tope: hasta dónde crece la pupila
EL_ = dict(achica=.93, mete=.91, sube=1.0, inclina=.06, monta=4.0, punta=(0.0, 24.5), mezcla=.15, ceno=7.5, baja=(-5, 11))
ELLA_ = dict(achica=.89, mete=.888, sube=3.0, inclina=.05, monta=-6.0, punta=(13.5, 25.5), mezcla=.10, baja=(4, 26))
TALLADOS = dict(
    cachorro=dict(n='Gatito', hace=cachorro, cierra=1.04, mira=.5, abulta=1.085, tope=1.10, el=EL_, ella=ELLA_),
    luna=dict(n='Luna', hace=luna, cierra=1.04, mira=.45, abulta=1.085, tope=1.0, el=EL_, ella=ELLA_),
    eclipse=dict(n='Eclipse', hace=eclipse, cierra=1.04, mira=.4, abulta=1.095, tope=1.06, el=EL_, ella=ELLA_),
    gota=dict(n='Gota', hace=gota, cierra=1.10, mira=.4, abulta=1.085, tope=1.0, el=dict(EL_, cae=.4), ella=ELLA_),
    canica=dict(n='Canica', hace=canica, cierra=1.04, mira=.6, abulta=1.085, tope=1.0, el=EL_, ella=ELLA_))

srgb = lambda c: np.where(np.asarray(c, float) <= .0031308, np.asarray(c, float)*12.92, 1.055*np.maximum(np.asarray(c, float), 1e-9)**(1/2.4) - .055)
def interpola(tonos, t):
    """El color del iris entre sus tres tonos: 0 la luz, .5 el medio, 1 el borde."""
    a, b, c = (np.array(q, float) for q in tonos); return a + (b - a)*t*2 if t < .5 else b + (c - b)*(t*2 - 1)
def ojo(nombre, sg, c, n, s, u, R, e, tonos=(LUZ_, MEDIO, BORDE), ella=False):
    """Las caras, como quedan en el juego: h hueso, P puntos (con la escala), col y alfa, cl de qué son (0 fijo, 1 pelo, 3 iris), t y som."""
    q = TALLADOS[nombre]; de = q['ella' if ella else 'el']; g = Talla(sg, np.asarray(c)/e, n, s, u, R, ella, de); q['hace'](g); return como_quedan(g, e, tonos)
def como_quedan(g, e, tonos):
    """De la talla a las caras del juego."""
    me = lambda P: (g.c + (P - g.c)*g.de['mete'])*e; T = [np.array(q, float) for q in tonos]; pelo = float(srgb(.56)); o = []
    for h in g.m.orden:
        for P, no, col, mat in g.m.piezas[h]['caras']:
            if mat in IRIS: t, som, a = IRIS[mat]; som = som*float(np.mean(col)); b = T[0] + (T[1] - T[0])*t*2 if t < .5 else T[1] + (T[2] - T[1])*(t*2 - 1); o.append(dict(h=h, P=me(P), n=no, col=np.clip(b*som, 0, 1), a=a, cl=3, t=t, som=som))
            elif mat == 'Fijo': o.append(dict(h=h, P=me(P), n=no, col=np.asarray(col, float), a=.40, cl=0, t=0, som=1))      # un color que no cambia con el pelo ni con el iris
            elif mat == 'Brillo': o.append(dict(h=h, P=me(P), n=no, col=np.ones(3), a=.48, cl=0, t=0, som=1))
            else: f = srgb(np.clip(col, 0, 1))*pelo; o.append(dict(h=h, P=me(P), n=no, col=f, a=1.0, cl=0 if f.max() < .24 or min(f)/max(f) > .55 else 1, t=0, som=1))
    return o

def arriba(C, x):
    """El borde de arriba de un contorno."""
    y = [a[1] + (b[1] - a[1])*(x - a[0])/(b[0] - a[0]) for a, b in zip(C, np.roll(C, -1, 0)) if (a[0] - x)*(b[0] - x) <= 0 and abs(a[0] - b[0]) > 1e-9]; return max(y)
def corre_parpado(P, nombre, sg, c, n, s, u, ella):
    """El párpado de siempre, con su talla y sus colores, llevado al arco de este ojo: su línea monta sobre el borde de arriba y de ahí hacia la frente se va juntando con el que era."""
    q = TALLADOS[nombre]; de = q['ella' if ella else 'el']; g = Talla(sg, c, n, s, u, .15, ella, de); q['hace'](g); C = g.C; x0, x1 = C[:, 0].min() + .5, C[:, 0].max() - .5; o = []
    for p in np.asarray(P, float) - c:
        r = np.linalg.norm(p); d = p/r; x = math.degrees(math.asin(max(-1, min(1, d @ s))))*sg; y = math.degrees(math.atan2(d @ u, d @ n)); viejo = (34 - .0047*x*x + x*.06) if ella else (32 - .0045*x*x + x*.13); xo = min(x1, max(x0, x)); nuevo = max(arriba(C, xo) - de['monta'] + de.get('ceno', 0)*x/40, de['punta'][x > 0] + (viejo - (14 if x > 0 else 9))*de['mezcla'] if abs(x) > 28 else -90) - .012*max(0, abs(x) - 40)**2 - de.get('cae', 0)*max(0, x - x1); k = max(0, min(1, 1 - (y - viejo)/62)); y2 = math.radians(y + (nuevo - viejo)*k); xx = math.radians(x*sg); o.append(c + (s*math.sin(xx) + (n*math.cos(y2) + u*math.sin(y2))*math.cos(xx))*r*de['mete'])
    return np.array(o)
