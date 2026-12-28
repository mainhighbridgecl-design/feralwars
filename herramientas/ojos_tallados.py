"""ojos_tallados.py: ojos de gato con la misma talla que los de siempre (ojo_vivo en maine_coon_vivo.py): iris en capas de facetas, párpado con volumen y su línea gruesa, ceja y la cuenca en sombra.
Entre uno y otro cambia la forma del ojo, la pupila y el arco del párpado; el acabado es el mismo. Va en las medidas del modelo (sin la escala del juego). Solo numpy."""
import math
import numpy as np
from prismas import Modelo, V, mz, rgb, uni
from raton_ladron import tela
O0, O1, O2, O3, O4, O5 = (rgb(c) for c in ('#ffd58e', '#f9ad4c', '#ec8426', '#cb5f16', '#8d3a10', '#5a230d')); C0, C1, C2 = (rgb(c) for c in ('#fff6e6', '#fbe6c2', '#e8c997')); K1 = rgb('#ea8d88'); U0, U1, U2 = (rgb(c) for c in ('#5a4a48', '#2c2020', '#120c0d'))
LUZ_, MEDIO, BORDE = (1.0, .8745, .3843), (1.0, .7176, .1765), (.9843, .549, .1098)
# material -> (tono del iris, sombra, alfa); los demás son pelo
IRIS = {'Iris': (1.0, 1.0, .40), 'IrisMedio': (.5, 1.0, .40), 'IrisLuz': (0.0, 1.0, .42), 'IrisSombra': (1.0, .60, .40), 'Reflejo': (.85, .42, .40), 'Reflejo2': (.6, .66, .40)}

class Talla:
    def __init__(g, sg, c, n, s, u, R, ella, de):
        g.de = de
        g.sg, g.c, g.n, g.s, g.u, g.R, g.ella = sg, np.asarray(c, float), np.asarray(n, float), np.asarray(s, float), np.asarray(u, float), R, ella; g.m = m = Modelo('ojo', 11 if sg > 0 else 12)
        for q in ('Cabeza', 'Pupila', 'PupilaG', 'Parpado'): m.pieza(q, g.c)
        m.jit, m.jit_p = .03, .02
        for q in ('Pelo', 'Brillo', *IRIS): m.material(q)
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

def cachorro(g):
    """La pupila grande y abombada de un gato de noche, en un ojo ancho que sube hacia la oreja."""
    C = np.array([(40, 14), (32, 22), (20, 27.5), (5, 29), (-11, 26), (-24, 18), (-33, 7.5), (-37.5, -5), (-30, -15), (-18, -21.5), (-4, -24.5), (12, -23), (25, -16), (35, -3)], float); cen = np.array((0., 1.0)); a = g.de['achica']; C = cen + (C - cen)*a; C[:, 1] += g.de['sube'] + C[:, 0]*g.de['inclina']; cen = cen + (0, g.de['sube']); g.C, g.cen = C, cen; y0 = g.de['sube']
    cuenca(g, C, cen, lambda p: 5.2 + 4.8*max(0, (p[0] - 26)/14)*(p[1] > 5) + 1.4*(p[0] < -34)); iris(g, C, cen); g.m.en('Pupila'); cuenta(g, 21.5*a, 23.5*a, -1.0, 1.2 + y0, 0, 12); g.m.en('PupilaG'); cuenta(g, 25.0*a, 25.5*a, -1.0, 1.0 + y0, .0022, 12)
    brillos(g, ((7.5*a, 11.0*a + y0, 6.4*a, 7.8*a, 6, -18, .0345), (-8.5*a, -9.0*a + y0, 3.2*a, 3.6*a, 5, 10, .0335)))

# el y ella: achica el tamaño del ojo · mete cuánto se hunde en la cuenca (todo se encoge hacia su centro) · sube e inclina lo mueven · monta cuántos grados lo tapa el párpado, y ceno cuánto más del lado de la nariz · punta a qué altura bajan sus dos puntas
# lo que el juego hace distinto con cada uno: cierra y mira (ver ojos_gato.py); abulta: cuánto se levanta el párpado al bajar, para pasar por encima de la pupila (de a poco, entre los dos giros de baja, que en él parten antes porque su párpado descansa más arriba); tope: hasta dónde crece la pupila
TALLADOS = dict(cachorro=dict(n='Gatito', hace=cachorro, cierra=1.04, mira=.5, abulta=1.085, tope=1.10, el=dict(achica=.93, mete=.91, sube=1.0, inclina=.06, monta=4.0, punta=(0.0, 24.5), mezcla=.15, ceno=7.5, baja=(-5, 11)), ella=dict(achica=.89, mete=.888, sube=3.0, inclina=.05, monta=-6.0, punta=(13.5, 25.5), mezcla=.10, baja=(4, 26))))

srgb = lambda c: np.where(np.asarray(c, float) <= .0031308, np.asarray(c, float)*12.92, 1.055*np.maximum(np.asarray(c, float), 1e-9)**(1/2.4) - .055)
def ojo(nombre, sg, c, n, s, u, R, e, tonos=(LUZ_, MEDIO, BORDE), ella=False):
    """Las caras, como quedan en el juego: h hueso, P puntos (con la escala), col y alfa, cl de qué son (0 fijo, 1 pelo, 3 iris), t y som."""
    q = TALLADOS[nombre]; de = q['ella' if ella else 'el']; g = Talla(sg, np.asarray(c)/e, n, s, u, R, ella, de); q['hace'](g); me = lambda P: (g.c + (P - g.c)*de['mete'])*e; T = [np.array(q, float) for q in tonos]; pelo = float(srgb(.56)); o = []
    for h in g.m.orden:
        for P, no, col, mat in g.m.piezas[h]['caras']:
            if mat in IRIS: t, som, a = IRIS[mat]; som = som*float(np.mean(col)); b = T[0] + (T[1] - T[0])*t*2 if t < .5 else T[1] + (T[2] - T[1])*(t*2 - 1); o.append(dict(h=h, P=me(P), n=no, col=np.clip(b*som, 0, 1), a=a, cl=3, t=t, som=som))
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
        r = np.linalg.norm(p); d = p/r; x = math.degrees(math.asin(max(-1, min(1, d @ s))))*sg; y = math.degrees(math.atan2(d @ u, d @ n)); viejo = (34 - .0047*x*x + x*.06) if ella else (32 - .0045*x*x + x*.13); xo = min(x1, max(x0, x)); nuevo = max(arriba(C, xo) - de['monta'] + de.get('ceno', 0)*x/40, de['punta'][x > 0] + (viejo - (14 if x > 0 else 9))*de['mezcla'] if abs(x) > 28 else -90) - .012*max(0, abs(x) - 40)**2; k = max(0, min(1, 1 - (y - viejo)/62)); y2 = math.radians(y + (nuevo - viejo)*k); xx = math.radians(x*sg); o.append(c + (s*math.sin(xx) + (n*math.cos(y2) + u*math.sin(y2))*math.cos(xx))*r*de['mete'])
    return np.array(o)
