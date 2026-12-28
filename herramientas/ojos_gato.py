"""ojos_gato.py: los modelos de ojos de los gatos. Cada uno es otra forma de ojo (no solo otro color) y sirve para el macho y para la hembra.

Todo va en grados sobre el globo del ojo (x hacia su lado, y hacia arriba) y colgado de los mismos huesos de siempre: Cabeza (el ojo), Pupila (mira para los lados),
PupilaG (crece de noche o cuando se enternece) y Parpado. Así cada animación, cada emoción y la mirada del juego funcionan igual con todos.

  hw medio ancho · U y D cuánto abre hacia arriba y hacia abajo · filo de las puntas (.5 redondo, 1 almendra) · tilt cuánto sube la punta de afuera · pico hacia dónde se corre lo más alto
  borde la línea oscura del contorno · cierra cuánto gira el párpado respecto de las animaciones (1 = 60 grados cierran del todo) · mira cuánto se mueve la pupila respecto de las animaciones

Los colores salen de los tres tonos que eligió el jugador: t = 0 la luz, .5 el medio, 1 el borde; som los oscurece (1 = tal cual). Solo numpy.
"""
import math, random
import numpy as np
NEGRO = (.055, .034, .038); BLANCO = (1.0, 1.0, 1.0); AMBAR = ((1.0, .8745, .3843), (1.0, .7176, .1765), (.9843, .549, .1098))
FIJO, IRIS = 0, 3                                               # de qué es cada cara: lo mismo que en maine_coon_tonos.py (4 es el otro ojo)
OJOS = {                                                        # el orden es el de la lista del juego: los nuevos van al final
    'luna': dict(n='Luna', hw=33.5, U=28, D=25, filo=(.62, .56), tilt=.16, pico=.14, borde=0, cierra=1.0, mira=.6),
    'eclipse': dict(n='Eclipse', hw=33, U=27, D=26.5, filo=(.54, .50), tilt=.10, pico=.10, borde=2.4, cierra=1.0, mira=.45),
    'gota': dict(n='Gota', hw=30, U=33, D=29, filo=(.70, .50), tilt=.22, pico=.40, borde=2.4, cierra=1.08, mira=.7),
    'canica': dict(n='Canica', hw=34, U=27, D=27, filo=(.56, .50), tilt=.08, pico=.06, borde=2.4, cierra=1.0, mira=.8),
    'gota_a': dict(n='Gota a', gota=(28.0, -1.5, 43.5, 52), borde=2.4, cierra=1.12, mira=.6),
    'gota_b': dict(n='Gota b', gota=(28.5, -1.5, 44.0, 54), borde=0, cierra=1.12, mira=.6),
    'gota_c': dict(n='Gota c', gota=(28.5, -1.5, 43.0, 47), borde=2.2, cierra=1.12, mira=.6),
    'huellita': dict(n='Huellita', hw=32, U=29, D=27, filo=(.52, .50), tilt=.08, pico=.10, borde=0, cierra=1.0, mira=.5),
    'gema': dict(n='Gema', hw=32.5, U=28.5, D=27, filo=(.54, .52), tilt=.08, pico=.08, borde=2.6, cierra=1.0, mira=.6),
}

def interpola(tonos, t):
    a, b, c = (np.array(q, float) for q in tonos); return a + (b - a)*t*2 if t < .5 else b + (c - b)*(t*2 - 1)
def _gota(r, y0, punta, ang, sg, n=64):
    """El contorno de una gota: un círculo de radio r a la altura y0 y una punta a esa distancia, inclinada hacia la oreja."""
    a = math.radians(ang); T = np.array([math.cos(a)*punta*sg, y0 + math.sin(a)*punta]); C = [np.array([math.cos(t)*r, y0 + math.sin(t)*r*1.08]) for t in np.linspace(0, 2*math.pi, n, endpoint=False)]; o = []
    for p in C:                                                 # lo que mira a la punta se estira hacia ella, con los lados apenas hundidos
        d = (p - (0, y0))/r; k = max(0.0, float(d @ ((T - (0, y0))/np.linalg.norm(T - (0, y0))))); o.append(p + (T - p)*(max(0, k - .30)/.70)**2.4*.96)
    return np.array(o)
def contorno(q, sg):
    """Los dos bordes del ojo: arriba(x) y abajo(x)."""
    if 'gota' in q:
        P = _gota(*q['gota'], sg); x0, x1 = P[:, 0].min(), P[:, 0].max(); q['hw'], q['tilt'] = (x1 - x0)/2, .20; q['m'] = (x0 + x1)/2; X_ = np.linspace(x0, x1, 61); N = len(P); S, B = [], []
        for x in X_:
            y = [P[i][1] + (P[(i + 1) % N][1] - P[i][1])*(x - P[i][0])/(P[(i + 1) % N][0] - P[i][0]) for i in range(N) if (P[i][0] - x)*(P[(i + 1) % N][0] - x) <= 0 and abs(P[(i + 1) % N][0] - P[i][0]) > 1e-9]; S.append(max(y) if y else q['gota'][1]); B.append(min(y) if y else q['gota'][1])
        q['U'], q['D'] = max(S), -min(B); m = (x0 + x1)/2; return lambda x: float(np.interp(x + m, X_, S)), lambda x: float(np.interp(x + m, X_, B))
    hw, pk = q['hw'], q['pico']
    def g(x, f): o = max(-1.0, min(1.0, x*sg/hw)); t = (o - pk)/(1 - pk) if o > pk else (o - pk)/(1 + pk); return max(0.0, 1 - t*t)**f
    return lambda x: x*sg*q['tilt'] + q['U']*g(x, q['filo'][0]), lambda x: x*sg*q['tilt'] - q['D']*g(x, q['filo'][1])

class Globo:
    """Un ojo: c, n, s, u son el centro, hacia dónde mira, su lado y su arriba; R el radio y e la escala del modelo."""
    def __init__(g, q, sg, c, n, s, u, R, e, tonos=AMBAR):
        g.q, g.sg, g.c, g.n, g.s, g.u, g.R, g.e, g.tonos = q, sg, *(np.asarray(z, float) for z in (c, n, s, u)), R, e, tonos; g.arriba, g.abajo = contorno(q, sg); g.cx = -q.get('m', 0.0); g.caras = []      # cx: el centro de la gota, que no es el de su ancho
    def d(g, x, y): x, y = math.radians(x), math.radians(y); return g.n*math.cos(x)*math.cos(y) + g.s*math.sin(x)*math.cos(y) + g.u*math.sin(y)
    def en(g, x, y, sale): return g.c + g.d(x, y)*(g.R + sale)*g.e
    def cara(g, hueso, P, col, a, cl=FIJO, t=0.0, som=1.0, fila=0): g.caras.append(dict(h=hueso, P=np.array(P, float), col=np.clip(np.array(col, float), 0, 1), a=a, cl=cl, t=t, som=som, fila=fila))      # fila: en los párpados, a cuántos grados del borde está
    def pinta(g, t, som=1.0): return dict(col=interpola(g.tonos, t)*som, a=.40, cl=IRIS, t=t, som=som)
    def abanico(g, hueso, borde, sale, cen=None, aros=(1, .66, .30), **k):
        """Una mancha llena, apoyada en el globo: el contorno y anillos hacia adentro."""
        B = np.array(borde, float); cen = B.mean(0) if cen is None else np.array(cen, float); F = [[g.en(*(cen + (p - cen)*f), sale) for p in B] for f in aros]; N = len(B)
        for a, b in zip(F[:-1], F[1:]):
            for i in range(N): j = (i + 1) % N; g.cara(hueso, (a[i], a[j], b[j], b[i]), **k)
        m = g.en(*cen, sale)                                    # el centro, en triángulos: así una mancha con punta no se da vuelta
        for i in range(N): g.cara(hueso, (F[-1][i], F[-1][(i + 1) % N], m), **k)
    def borde(g, k=0.0, n=26, dentro=1.0):
        o = []
        for i in range(n):
            a = 2*math.pi*(i + .5)/n; x = g.q['hw']*math.cos(a); y = g.arriba(x) if math.sin(a) > 0 else g.abajo(x); m = (g.arriba(x) + g.abajo(x))/2; r = math.sqrt(max(0, 1 - (x/g.q['hw'])**2))
            o.append((x*dentro*(1 + k/g.q['hw']), m + (y - m)*dentro + (k if math.sin(a) > 0 else -k)*(.35 + .65*r)))
        return o
    def dentro(g, P, k=.96):
        """Recorta un contorno para que no se salga del ojo."""
        o = []
        for x, y in P: hw = g.q['hw']*k; x = max(-hw, min(hw, x)); a, b = g.arriba(x), g.abajo(x); m = (a + b)/2; o.append((x, max(m + (b - m)*k, min(m + (a - m)*k, y))))
        return o
    def redondo(g, x, y, r, ry=None, n=20, gira=0.0): a0 = math.radians(gira); return [(x + math.cos(a)*r*math.cos(a0) - math.sin(a)*(ry or r)*math.sin(a0), y + math.cos(a)*r*math.sin(a0) + math.sin(a)*(ry or r)*math.cos(a0)) for a in (2*math.pi*(i + .5)/n for i in range(n))]
    def raya(g, hueso, x, y, an, al, sale, n=8, p=1.6, k=None, **q):
        """La raya de gato, con puntas, hecha en tajadas para que no se hunda en el globo. k: recortada por los bordes del ojo."""
        S = np.linspace(-1, 1, n + 1); A = [[(x + s*an*(1 - abs(t)**p), y + al*t) for s in (-1, 0, 1)] for t in S]; A = [g.dentro(f, k) for f in A] if k else A; P = [[g.en(*z, sale) for z in f] for f in A]
        for a, b in zip(P[:-1], P[1:]):
            for i in (0, 1): g.cara(hueso, (a[i], a[i + 1], b[i + 1], b[i]), **q)
    def luz(g, hueso, P, sale=.0198, a=.48, aros=(1, .5), cen=None): g.abanico(hueso, P, sale, cen, aros, col=BLANCO, a=a)
    def media_luna(g, x, y, r, muerde=.62, gira=35, n=9):
        """Un cuarto de luna: el arco de afuera y el de adentro."""
        a0 = math.radians(gira); A = np.linspace(-2.05, 2.05, n); f = [(math.cos(a), math.sin(a)) for a in A]; q = [(math.cos(a)*(1 - muerde) - .30*0 + (math.cos(2.05))*muerde, math.sin(a)*.98) for a in A]; giro = lambda p: (x + r*(p[0]*math.cos(a0) - p[1]*math.sin(a0)), y + r*(p[0]*math.sin(a0) + p[1]*math.cos(a0))); return [giro(p) for p in f], [giro(p) for p in q]

    # -------------------------------------------------------------------------------------------------- el párpado
    def parpado(g, sale=.0245, pestanas=False):
        """Sigue el borde de arriba del ojo, con su línea oscura. Hasta bien arriba va más afuera que los brillos: al cerrarse los tapa. El color de cada cara lo pone después quien lo pasa al modelo (es pelo: cambia con el pelaje)."""
        q = g.q; hw = q['hw'] + max(4.0, q['borde'] + 2); sube = 1.6 + q['borde']*.55; T = (-1, -.90, -.78, -.60, -.40, -.20, 0, .20, .40, .60, .78, .90, 1) if 'gota' not in q else tuple(np.array((-1, -.86, -.66, -.42, -.18, .06, .28, .46, .60, .72, .83, .92, 1))*g.sg)[::g.sg]; F = []
        for de, k0, col in ((0, 1.002, 0), (3.6, 1.006, 1), (8, 1.003, 1), (17, 1.002, 1), (30, 1.002, 1), (43, 1.002, 1), (55, .992, 1), (68, .935, 1), (85, .80, 1), (102, .56, 1)):
            f = []
            for t in T:
                x = t*hw*(1 + .22*min(1, de/40)); xo = max(-q['hw'], min(q['hw'], x)); y0 = g.arriba(xo) - max(0, abs(x) - q['hw'])*.55; yr = g.arriba(0) + x*g.sg*q['tilt']*.6 - .0022*x*x; m = min(1, de/34); y = y0*(1 - m) + yr*m + sube + de; k1 = 1 - .30*max(0, (abs(t) - .74)/.26)**2
                xx, yy = math.radians(x), math.radians(y); d = g.s*math.sin(xx) + (g.n*math.cos(yy) + g.u*math.sin(yy))*math.cos(xx); f.append(g.c + d*(g.R + sale)*g.e*k0*k1)
            F.append(f)
        az = random.Random(7 if g.sg > 0 else 8)
        for i, (a, b) in enumerate(zip(F[:-1], F[1:])):
            for j in range(len(T) - 1): g.cara('Parpado', (a[j], a[j + 1], b[j + 1], b[j]), NEGRO, 1.0, FIJO if i == 0 else 1, som=1 if i == 0 else az.uniform(.94, 1.05), fila=(0, 5, 12, 23, 36, 49, 61, 76, 93)[i])
        a = F[0]; b = [p - (p - g.c)*.045 for p in F[0]]                                                                 # el canto, para que el borde tenga grosor
        for j in range(len(T) - 1): g.cara('Parpado', (b[j], b[j + 1], a[j + 1], a[j]), NEGRO, 1.0)
        if pestanas: g.pestanas(sale)
    def pestanas(g, sale):
        q = g.q; hw = q['hw'] + max(4.0, q['borde'] + 2); sube = 1.6 + q['borde']*.55
        for t, L, w, a in ((.42, .050, .0092, .25), (.60, .066, .0105, .45), (.77, .062, .0098, .70)) if 'gota' not in q else ((.12, .044, .0090, .15), (.42, .060, .0100, .40), (.76, .066, .0100, .72)):
            x = g.sg*t*hw; xo = max(-q['hw'], min(q['hw'], x)); y = g.arriba(xo) - max(0, abs(x) - q['hw'])*.55 + sube + 1.5; xx, yy = math.radians(x), math.radians(y); d = g.s*math.sin(xx) + (g.n*math.cos(yy) + g.u*math.sin(yy))*math.cos(xx); p = g.c + d*(g.R + sale)*g.e*.995
            v = d*.55 + g.s*g.sg*(.35 + a*.6) + g.u*(.75 - a*.25); v /= np.linalg.norm(v); la = np.cross(v, d); la /= np.linalg.norm(la); al = np.cross(la, v); m = p + v*L*.5*g.e + g.u*.004*g.e; z = p + v*L*g.e + g.u*.016*g.e
            for sa, sb in (((la, al)), ((al, -la)), ((-la, -al)), ((-al, la))): A = [p + sa*w*g.e, p + sb*w*g.e, m + sb*w*.72*g.e, m + sa*w*.72*g.e]; g.cara('Parpado', A, NEGRO, 1.0); g.cara('Parpado', (A[3], A[2], z), NEGRO, 1.0)

    def ceja_de_sombra(g, sale=.0155, alto=7.5, som=.62, t=1.0):
        """La sombra que el párpado le echa al ojo: una franja del color, más oscura, pegada al borde de arriba. Le da fondo y le quita la cara de susto."""
        hw = g.q['hw']*.95; X_ = np.linspace(-hw, hw, 13); a = [g.en(x, g.arriba(x)*.985, sale) for x in X_]; b = [g.en(x, max(g.arriba(x) - alto*(1 - .55*(x/hw)**4), g.abajo(x)), sale) for x in X_]
        for j in range(12): g.cara('Cabeza', (b[j], b[j + 1], a[j + 1], a[j]), **g.pinta(t, som))
    def de_abajo(g, sale=.0215):
        """El párpado de abajo de los ojos angostos (los demás usan el de siempre): pegado al borde, sube cuando sonríe."""
        q = g.q; T = (-1, -.75, -.5, -.25, 0, .25, .5, .75, 1); F = []
        for de, k0 in ((0, 1.0), (3.0, 1.003), (13, .990), (26, .955), (42, .89)): F.append([g.c + g.d(t*q['hw']*1.10, g.abajo(max(-q['hw'], min(q['hw'], t*q['hw']*1.10))) - q['borde']*.8 - .6 - de)*(g.R + sale)*g.e*k0*(1 - .05*max(0, abs(t) - .7)/.3) for t in T])
        for i, (a, b) in enumerate(zip(F[:-1], F[1:])):
            for j in range(8): g.cara('ParpadoB', (b[j], b[j + 1], a[j + 1], a[j]), NEGRO, 1.0, FIJO if i == 0 else 5)      # 5: lo claro de la cara, del color que tenga el suyo

# ------------------------------------------------------------------------------------------------------ cada modelo
def eclipse(g):
    """La pupila redonda y enorme de un gato de noche, con un anillo de color encendido alrededor."""
    sg = g.sg; o = (-sg*1.5, .5); g.abanico('Cabeza', g.borde(g.q['borde']), .004, aros=(1, .88), col=NEGRO, a=1.0); g.abanico('Cabeza', g.borde(), .0085, aros=(1, .80, .55), **g.pinta(1.0, .80)); g.abanico('Cabeza', g.dentro(g.redondo(*o, 28.5, 27)), .0105, aros=(1, .78, .55), **g.pinta(.55)); g.abanico('Cabeza', g.dentro(g.redondo(o[0], o[1] - 4.5, 25.5, 21.5), .93), .0125, aros=(1, .78, .55), **g.pinta(.0))
    g.ceja_de_sombra(.0140, 6.5, .60); g.abanico('Pupila', g.redondo(*o, 22.0, 22.5, 22), .0162, aros=(1, .72, .4), col=NEGRO, a=1.0); g.abanico('PupilaG', g.redondo(*o, 25.5, 25.0, 22), .0180, aros=(1, .72, .4), col=NEGRO, a=1.0)
    A, B = g.media_luna(o[0], o[1], 18.0, .20, -90, 9)                                                                  # abajo de la pupila, un reflejo tenue del mismo color
    for i in range(1, 7): g.cara('Cabeza', [g.en(*p, .0190) for p in (A[i], A[i + 1], B[i + 1], B[i])], **g.pinta(.6, .34))
    g.luz('Cabeza', g.redondo(o[0] + 8.5, 11.5, 7.6, n=10)); g.luz('Cabeza', g.redondo(o[0] - 8.5, -8.5, 3.3, n=8)); g.luz('Cabeza', g.redondo(o[0] - 10.5, 2.5, 1.7, n=6))

def canica(g):
    """Una bolita de vidrio: todo color, más claro abajo, con la raya fina de gato."""
    sg = g.sg; o = (-sg*2.0, .0); g.abanico('Cabeza', g.borde(g.q['borde']), .004, aros=(1, .88), col=NEGRO, a=1.0); g.abanico('Cabeza', g.borde(), .0080, aros=(1, .66, .3), **g.pinta(1.0, .72))
    for i, (r, ry, dy, t, som) in enumerate(((30.5, 26.5, -1.0, 1.0, 1.0), (28.0, 22.5, -4.2, .55, 1.0), (24.0, 17.0, -8.0, .12, 1.0))): g.abanico('Cabeza', g.dentro(g.redondo(o[0]*.5, dy, r, ry, 24), .95 - .02*i), .0095 + .0016*i, aros=(1, .66, .3), **g.pinta(t, som))
    g.ceja_de_sombra(.0150, 9.0, .66); g.raya('Pupila', *o, 8.6, 22.5, .0162, 8, 1.9, col=NEGRO, a=1.0); g.abanico('PupilaG', g.redondo(*o, 19.5, 21.5, 20), .0180, aros=(1, .72, .4), col=NEGRO, a=1.0)
    A, B = g.media_luna(0, -.5, 25.0, .13, -90, 11)                                                                     # la luz que atraviesa el vidrio y se junta abajo
    for i in range(2, 8): g.cara('Cabeza', [g.en(*p, .0190) for p in g.dentro((A[i], A[i + 1], B[i + 1], B[i]), .93)], col=np.minimum(1, interpola(g.tonos, 0)*.55 + .50), a=.44)
    g.luz('Cabeza', g.redondo(o[0] + 11.5, 12.5, 8.6, 7.4, n=12, gira=-30)); g.luz('Cabeza', g.redondo(o[0] + 20.5, 3.0, 2.3, n=7))

def luna(g):
    """Casi negros y brillantes, con una lunita de brillo y el color asomando abajo."""
    sg = g.sg; o = (-sg*1.0, 0); g.abanico('Cabeza', g.borde(), .0060, aros=(1, .66, .3), col=NEGRO, a=1.0)
    for i, (r, ry, dy, t, som) in enumerate(((25.0, 12.0, -12.0, 1.0, .26), (20.0, 8.0, -14.5, .75, .58), (13.5, 4.4, -16.4, .15, .95))): g.abanico('Cabeza', g.dentro(g.redondo(o[0], dy, r, ry, 22), .90 - .015*i), .0090 + .0016*i, aros=(1, .55), **g.pinta(t, som))
    A, B = g.media_luna(o[0] + 5.0, 7.0, 11.4, .55, 38, 9)
    for i in range(8): g.cara('Pupila', [g.en(*p, .0198) for p in (A[i], A[i + 1], B[i + 1], B[i])], BLANCO, .48)
    es = lambda x, y, r: [(x + math.cos(a)*r*(1 if i % 2 == 0 else .36), y + math.sin(a)*r*(1 if i % 2 == 0 else .36)) for i, a in enumerate(np.linspace(0, 2*math.pi, 9)[:-1])]; g.luz('Pupila', es(o[0] - 11.0, 1.5, 4.0), cen=(o[0] - 11.0, 1.5))
    for x, y, r in ((-15.0, 11.0, 5.2), (15.5, -5.5, 5.6), (-3.0, -7.5, 3.8)): g.luz('PupilaG', es(o[0] + x, y, r), .0194, cen=(o[0] + x, y))      # de noche, o cuando se enternece, se le llenan de estrellas

def gota(g):
    """Altos, en forma de gota: redondos abajo y en punta hacia la oreja. Oscuros arriba y claros abajo, con la pupila grande."""
    sg = g.sg; o = (-sg*1.5, -2.0); g.abanico('Cabeza', g.borde(g.q['borde']), .004, aros=(1, .88), col=NEGRO, a=1.0); g.abanico('Cabeza', g.borde(), .0080, aros=(1, .66, .3), **g.pinta(1.0, .50))
    for i, (r, ry, dy, t, som) in enumerate(((27.5, 25.0, -6.0, 1.0, .92), (25.0, 20.0, -10.5, .5, 1.0), (20.5, 13.0, -15.5, .05, 1.0))): g.abanico('Cabeza', g.dentro(g.redondo(0, dy, r, ry, 24), .95 - .02*i), .0095 + .0016*i, aros=(1, .66, .3), **g.pinta(t, som))
    g.ceja_de_sombra(.0150, 8.0, .42); g.abanico('Pupila', g.redondo(o[0], o[1] + 1.5, 14.0, 21.0, 20), .0162, aros=(1, .72, .4), col=NEGRO, a=1.0); g.abanico('PupilaG', g.redondo(o[0], o[1] + 1.5, 18.5, 22.5, 20), .0180, aros=(1, .72, .4), col=NEGRO, a=1.0)
    g.luz('Cabeza', g.redondo(o[0] + 7.5, 14.0, 6.2, 8.6, n=12, gira=-14)); g.luz('Cabeza', g.redondo(o[0] - 7.5, -9.5, 3.0, 4.0, n=8, gira=-14))

def gota_a(g):
    """Gota de rocío: la pupila llena casi todo, el color va de oscuro a claro sin cortes y el brillo también es una gota."""
    sg = g.sg; o = (g.cx - sg*.5, -1.0); g.abanico('Cabeza', g.borde(g.q['borde'], 34), .004, aros=(1, .88), col=NEGRO, a=1.0); g.abanico('Cabeza', g.borde(0, 34), .0075, aros=(1, .66, .3), **g.pinta(1.0, .55))
    for i, (r, ry, dy, t, som) in enumerate(((28.5, 29.0, -3.0, 1.0, .85), (27.5, 25.5, -6.5, .75, 1.0), (25.5, 20.5, -11.5, .40, 1.0), (21.5, 14.0, -17.0, .0, 1.0))): g.abanico('Cabeza', g.dentro(g.redondo(g.cx, dy, r, ry, 26), .96 - .015*i), .0092 + .0014*i, aros=(1, .66, .3), **g.pinta(t, som))
    g.abanico('Pupila', g.redondo(o[0], o[1], 19.5, 23.5, 24), .0162, aros=(1, .72, .4), col=NEGRO, a=1.0); g.abanico('PupilaG', g.redondo(o[0], o[1], 23.5, 26.0, 24), .0180, aros=(1, .72, .4), col=NEGRO, a=1.0)
    g.luz('Pupila', _gota(7.4, 0, 12.8, 58, 1, 16) + np.array([o[0] + 6.0, 8.0]), .0190); g.luz('Pupila', g.redondo(o[0] - 8.0, -11.0, 3.8, n=9)); g.luz('Pupila', g.redondo(o[0] - 11.0, .5, 1.6, n=6))

def gota_b(g):
    """La gota hecha botón: negra y brillante, con un hilo de color que le corre por el borde de abajo."""
    sg = g.sg; o = (g.cx, -1.5); g.abanico('Cabeza', g.borde(0, 34), .0060, aros=(1, .66, .3), col=NEGRO, a=1.0); g.abanico('Cabeza', g.dentro(g.redondo(g.cx, -8, 26, 21, 26), .92), .0085, aros=(1, .66, .3), **g.pinta(1.0, .13))
    A = [(g.cx + math.cos(a)*25.5, -1.5 + math.sin(a)*27.3) for a in np.linspace(math.radians(188), math.radians(352), 15)]; w = lambda i: 4.6*math.sin(math.pi*(i + .35)/14.7)**.8
    for i in range(14):
        p, q = A[i], A[i + 1]; e = lambda z, k: (g.cx + (z[0] - g.cx)*(1 - k/25.5), -1.5 + (z[1] + 1.5)*(1 - k/25.5)); g.cara('Cabeza', [g.en(*z, .0110) for z in (p, q, e(q, w(i + 1)), e(p, w(i)))], **g.pinta(.55, 1.0)); g.cara('Cabeza', [g.en(*z, .0125) for z in (e(p, w(i)*.2), e(q, w(i + 1)*.2), e(q, w(i + 1)*.55), e(p, w(i)*.55))], **g.pinta(.0, 1.0))
    g.luz('Pupila', _gota(8.2, 0, 14.0, 60, 1, 18) + np.array([o[0] + 5.5, 7.0]), .0190); g.luz('Pupila', g.redondo(o[0] - 8.5, -9.5, 3.8, n=9)); g.luz('PupilaG', g.redondo(o[0] + 9.5, -10.0, 4.6, n=9), .0194); g.luz('PupilaG', g.redondo(o[0] - 12.0, 3.0, 2.8, n=8), .0194)

def gota_c(g):
    """Gota de miel: color parejo y limpio, la pupila redonda y grande y dos brillos."""
    sg = g.sg; o = (g.cx - sg*.5, -1.0); g.abanico('Cabeza', g.borde(g.q['borde'], 34), .004, aros=(1, .88), col=NEGRO, a=1.0); g.abanico('Cabeza', g.borde(0, 34), .0078, aros=(1, .66, .3), **g.pinta(1.0, .92)); g.abanico('Cabeza', g.dentro(g.redondo(g.cx, -4.5, 27.5, 26.0, 26), .93), .0100, aros=(1, .66, .3), **g.pinta(.5)); g.abanico('Cabeza', g.dentro(g.redondo(g.cx, -17.0, 19.5, 12.0, 22), .92), .0118, aros=(1, .66, .3), **g.pinta(.05)); g.ceja_de_sombra(.0145, 7.0, .55)
    g.abanico('Pupila', g.redondo(*o, 18.5, 20.5, 22), .0162, aros=(1, .72, .4), col=NEGRO, a=1.0); g.abanico('PupilaG', g.redondo(*o, 23.5, 25.0, 22), .0180, aros=(1, .72, .4), col=NEGRO, a=1.0)
    g.luz('Pupila', g.redondo(o[0] + 7.0, 8.5, 7.6, 8.8, n=12, gira=-20)); g.luz('Pupila', g.redondo(o[0] - 7.5, -10.5, 3.8, n=9))

def huellita(g):
    """Oscuros y brillantes, del color elegido pero hondo, y el brillo es una huellita de gato."""
    sg = g.sg; o = (-sg*.5, 0); g.abanico('Cabeza', g.borde(), .0060, aros=(1, .66, .3), col=NEGRO, a=1.0)
    for i, (r, ry, dy, t, som) in enumerate(((28.0, 25.0, -1.0, 1.0, .42), (26.0, 21.5, -4.0, .85, .62), (23.0, 16.5, -8.5, .6, .85))): g.abanico('Cabeza', g.dentro(g.redondo(0, dy, r, ry, 24), .92 - .01*i), .0085 + .0016*i, aros=(1, .66, .3), **g.pinta(t, som))
    g.abanico('Pupila', g.redondo(*o, 18.5, 19.5, 22), .0162, aros=(1, .72, .4), col=NEGRO, a=1.0); g.abanico('PupilaG', g.redondo(*o, 23.5, 23.5, 22), .0176, aros=(1, .72, .4), col=NEGRO, a=1.0)
    x, y = o[0] + 5.5, 5.5; g.luz('Pupila', [(x + a, y + b) for a, b in ((-5.6, -2.6), (-4.6, -4.8), (-1.8, -4.4), (0, -3.7), (1.8, -4.4), (4.6, -4.8), (5.6, -2.6), (3.4, 1.0), (1.3, 2.7), (-1.3, 2.7), (-3.4, 1.0))], cen=(x, y - 1.2))
    for a, b, r in ((-7.4, 3.0, 2.3), (-2.9, 6.7, 2.6), (2.9, 6.7, 2.6), (7.4, 3.0, 2.3)): g.luz('Pupila', g.redondo(x + a, y + b, r, r*1.25, n=9, gira=-a*2.2))
    g.luz('Pupila', g.redondo(o[0] - 10.0, -10.5, 3.0, n=8))

def gema(g):
    """Una piedra tallada: el color hecho de facetas que brillan distinto, con la pupila al medio."""
    sg = g.sg; o = (-sg*1.0, -.5); g.abanico('Cabeza', g.borde(g.q['borde']), .004, aros=(1, .88), col=NEGRO, a=1.0); g.abanico('Cabeza', g.borde(), .0080, aros=(1, .66, .3), **g.pinta(1.0, .55)); N = 12; B = g.dentro([(math.cos(a)*40, math.sin(a)*40) for a in (2*math.pi*(i + .5)/N for i in range(N))], .94); M_ = [(o[0] + math.cos(a)*20.5, o[1] + math.sin(a)*20.0) for a in (2*math.pi*i/N for i in range(N))]; C = [(o[0] + math.cos(a)*11.0, o[1] + math.sin(a)*11.0) for a in (2*math.pi*(i + .5)/N for i in range(N))]
    B = [(o[0] + (x - o[0]), y) for x, y in g.dentro([(math.cos(a)*29.5, math.sin(a)*26.5 - .5) for a in (2*math.pi*(i + .5)/N for i in range(N))], .95)]
    def tono(P, k): a = np.mean(np.array(P), 0) - o; f = (a @ np.array([.35, -.94]))/max(1e-6, np.linalg.norm(a)); v = max(0, min(1, .50 - .46*f + k)); return g.pinta(v, 1.0 - .46*max(0, v - .45)/.55 + .12*max(0, .2 - v)/.2)
    en = lambda *P, h=.0105: [g.en(*z, h) for z in P]
    for i in range(N):
        j = (i + 1) % N; z = (-1)**i
        for P, k in (((B[i], B[j], M_[j]), .24*z), ((M_[i], B[i], M_[j]), -.24 + .12*z), ((M_[j], C[j], C[i]), .22), ((M_[i], M_[j], C[i]), -.05 - .20*z)): g.cara('Cabeza', en(*P), **tono(P, k))
    g.abanico('Pupila', g.redondo(*o, 15.0, 16.5, 12), .0162, aros=(1, .6), col=NEGRO, a=1.0); g.abanico('PupilaG', g.redondo(*o, 21.5, 22.0, 14), .0180, aros=(1, .72, .4), col=NEGRO, a=1.0)
    ro = lambda x, y, a, b: [(x + a, y), (x, y + b), (x - a, y), (x, y - b)]; g.luz('Cabeza', [(o[0] + 6.0 + math.cos(a)*r, 8.5 + math.sin(a)*r) for a, r in zip(np.linspace(0, 2*math.pi, 9)[:-1] + .35, (8.0, 6.2)*4)]); g.luz('Cabeza', ro(o[0] - 8.5, -9.0, 2.8, 3.8)); g.luz('Cabeza', ro(o[0] + 17.5, -1.5, 1.6, 2.2))

HACE = dict(luna=luna, eclipse=eclipse, gota=gota, gota_a=gota_a, gota_b=gota_b, gota_c=gota_c, canica=canica, huellita=huellita, gema=gema)
def ojo(nombre, sg, c, n, s, u, R, e, tonos=AMBAR, pestanas=False):
    """Todas las caras de un ojo, con la cara hacia afuera."""
    g = Globo(OJOS[nombre], sg, c, n, s, u, R, e, tonos); HACE[nombre](g); g.parpado(pestanas=pestanas); g.de_abajo() if g.q['D'] < 22 else None
    for f in g.caras:
        P = f['P']; q = np.cross(P[1] - P[0], P[2] - P[0]) + (np.cross(P[2] - P[0], P[3] - P[0]) if len(P) > 3 else 0)
        if q @ (P.mean(0) - g.c) < 0: f['P'] = P[::-1]
    return g
