"""La ropa de la Angora: tres clases, y las tres salen de la misma caja de música. Cinco ranuras en cada una: casco, armadura, pantalones, zapatos y arma.

  clerigo   la bailarina de la caja: corpiño, tutú largo, llave de cuerda en la espalda y, de cayado, un carrusel con su propia bailarina adentro
  mago      el cisne y el pájaro de fuego: tutú de plato, un ala de hielo y otra de fuego, y una clave de sol de bastón
  arquero   la ninfa cazadora: corola de pétalos, carcaj de zampoña, un ruiseñor que le anidó en el moño y un arco que también es arpa

La llave es a ella lo que la primera pluma es a él: va en las tres. Gira cuando baila, y cuando carga un milagro se la ve darse cuerda.
Todo se dibuja en reposo (E = Reposo); la tela se mueve después, con la misma grilla de huesos de él. Las medidas son las de antes del porte.
"""
import math, random
import numpy as np
from prismas import *
import angora as A, angora_ropa as R
from angora import X, Y, Z, HC, KC, H_, h_, G0, G1, G2, G3, U2
from angora_ropa import Lienzo, galon, bordado, patita, pluma, dorado, dora, tinta, suelta, falda, desde_eje, pie_de, suela, spl
from angora_pelo import Peine
from placas import superficie, linea, region, bisel
from raton_ladron import bola, aro, disco, estrella, costura
from gallo_espartano import polar

# ------------------------------------------------------------------------------ colores («superior», los del diseño)
hx = lambda *c: tuple(rgb(q) for q in c)
C = hx('#fffefb', '#fff3ea', '#f1dcd4', '#c9a9a4')                                                                    # marfil
B = hx('#d5ebff', '#8cc0fa', '#4384e4', '#2b58b4', '#1a346f')                                                          # raso azul
T = hx('#ffffff', '#e9f1fd', '#c2d3ef', '#93a9d3')                                                                    # tul
S = hx('#ffe4ea', '#ffb3c7', '#f0769b', '#ab4069')                                                                    # cintas rosadas: las de siempre, en todas las rarezas
def materiales(m): pass

def raso(P, k=.42, a=.40, b=.26):
    """El raso: la luz le corre de golpe. P: del más claro al más oscuro."""
    n_ = len(P) - 1
    def f(u, v, c, n): x = min(1, max(0, k + a*n[1] + b*n[2])); x = (1 - x)*n_; i = min(n_ - 1, int(x)); return mz(P[i], P[i + 1], x - i)
    return f
def liso(P, k=.45, a=.45, b=.2): f = raso(P, k, a, b); return lambda u, q, c, n: f(u, 0, c, n)
def cinta(m, P, N, w, col, g=.006, mat='Tela', punta=0.0):
    """Una cinta de raso por los puntos P, con la cara hacia N. punta: cuánto del final se corta en V."""
    Q = []
    for i, (p, n) in enumerate(zip(P, N)):
        d = uni(P[min(len(P) - 1, i + 1)] - P[max(0, i - 1)]); n = uni(n - d*np.dot(n, d)); s = cruz(n, d); ww = w(i/(len(P) - 1)) if callable(w) else w; Q.append([p + s*ww*x + (d*punta*abs(x) if i == len(P) - 1 else 0) for x in (-1, -.5, 0, .5, 1)])
    ce = np.array(P); L = Lienzo(np.array(Q), lambda p: N[int(np.argmin(((ce - p)**2).sum(1)))], False, g); L.teje(m, col, mat=mat); return L


# ------------------------------------------------------------------------------ lo que llevan las tres
def llave(m, c, d, up, k=1.0, col=None, gema=None):
    """La llave de cuerda: vástago, collarín y dos alas redondas, como una mariposa. c: de dónde sale; d: hacia afuera."""
    d, up = uni(d), uni(up); s = cruz(up, d); q = lambda x, y, z: c + (s*x + up*y + d*z)*k; co = dorado() if col is None else col
    m.tubo([q(0, 0, -.02), q(0, 0, .085)], [.0185*k]*2, co, 'Metal', n=8); [aro(m, q(0, 0, z), d, r*k, g*k, G1, n=14, n2=5, arriba=up) for z, r, g in ((.012, .036, .011), (.034, .026, .008), (.078, .026, .009))]
    z0 = .108
    for sg in (1, -1):                                                                                                 # cada ala: un aro grueso, la chapa de adentro y una lágrima calada
        ce = lambda t, f=1.0: q(sg*(.112 + (.092*math.cos(t) - .012*math.cos(2*t))*f), (.074*math.sin(t) + .014*math.sin(2*t)*1.0)*f + .006, z0); an = np.linspace(0, 2*math.pi, 25); m.tubo([ce(a) for a in an], [.0165*k]*25, co, 'Metal', n=7, tapas=(False, False))
        m.loft([np.array([ce(a, f) + d*k*h for a in an[:-1]]) for f, h in ((.98, -.004), (.98, .004), (.52, .006), (.50, .0))], lambda u, j, cc, n: G2 if u < .3 else mz(G2, G1, .5 + .4*n[1]), 'Metal', (False, False), .02); m.loft([np.array([ce(a, f) - d*k*h for a in an[:-1]]) for f, h in ((.98, .004), (.52, .006))][::-1], G2, 'Metal', (False, False), .02)
        m.tubo([q(sg*x, y, z0) for x, y in ((.018, .0), (.060, .020), (.105, .004), (.150, .020))], [.0085*k]*4, G1, 'Metal', n=5); b = q(sg*.212, .010, z0); bola(m, b, .017*k, G0, 'Metal', n=8)
    bola(m, q(0, 0, z0), (.034*k, .030*k, .034*k), G1, 'Metal', n=10, eje=d); m.gema(q(0, 0, z0 + .026), d, .021*k, .013*k, S[2] if gema is None else gema, 'Piel', n=8)
    return q
def lazo(m, c, d, up, k=1.0, col=None, caidas=()):
    """Un lazo de raso: dos orejas llenas y el nudo."""
    d, up = uni(d), uni(up); s = cruz(up, d); q = lambda x, y, z: c + (s*x + up*y + d*z)*k; co = raso(S) if col is None else col
    for sg in (1, -1):
        eje = spl([q(sg*.012, 0, .012), q(sg*.075, .030, .040), q(sg*.150, .034, .040), q(sg*.185, .004, .022), q(sg*.140, -.020, .008), q(sg*.060, -.008, .006), q(sg*.010, 0, .008)], 14); w = [.020, .040, .056, .066, .071, .070, .066, .068, .070, .068, .060, .048, .036, .026, .020]
        P = [[p + up*k*w[i]*x + d*k*.010*math.sin(x*5 + i) for x in (-1, -.6, -.2, .2, .6, 1)] for i, p in enumerate(eje)]; ce = q(sg*.095, .004, .022); Lienzo(np.array(P), lambda p: p - ce, False, .006*k).teje(m, co)
    m.loft([ovalo(q(x, 0, .016), up, d, a*k, b*k, n=10, p=2.2) for x, a, b in ((-.030, .020, .014), (-.016, .034, .024), (.016, .034, .024), (.030, .020, .014))], liso(S) if col is None else (lambda u, j, c_, n: co(u, 0, c_, n)), 'Tela', jit=.02)

def corpino(m, E, arriba, abajo, col, k=.024, nc=60, nf=12, nombre='Corpino', busto=.012, forro=None):
    """El corpiño, sobre el tronco. arriba y abajo: la altura del escote y del borde de abajo según los grados (0 = adelante)."""
    f = A.tronco(E); m.pieza(nombre, (0, 0, 0)); P = []
    for h in np.linspace(0, 1, nf):
        fila = []
        for j in range(nc): g = 360*j/nc; y = mz(arriba(g), abajo(g), h); p, n = f(g, float(y)); a = abs(((g + 180) % 360) - 180); fila.append(p + n*(k + busto*math.exp(-((a - 27)/20)**2 - ((y - 1.225)/.055)**2)))
        P.append(fila)
    L = Lienzo(np.array(P), desde_eje(E), True, .012); L.teje(m, col, forro=forro); return L
def cintura(m, E, y, alto, k, col, borde=None, nombre='Cenidor'):
    m.pieza(nombre, (0, 0, 0)); return R.ceñidor(m, E, y, alto, k, col, borde=borde)
def pretina(E): return A.tronco(E)
def zapatilla(m, E, l, col, puntera, suela_=None):
    """La zapatilla de punta, del porte de una pata: la punta dura y chata, el empeine abierto y la cinta que se cruza."""
    m.pieza('Zapato' + l, (0, 0, 0)); q, g = pie_de(E, l); S_ = [(-.128, .064, .040, .050, .042), (-.108, .072, .066, .068, .056), (-.060, .070, .078, .066, .058), (.000, .060, .088, .050, .050), (.050, .057, .094, .047, .047), (.100, .057, .092, .052, .046), (.146, .057, .080, .052, .046), (.182, .056, .066, .046, .042), (.206, .056, .056, .040, .038)]
    fc = lambda u, j, c, n: (puntera if u > .72 else col)(u, 0, c, n); m.loft([ovalo(q(0, y, z), g(1, 0, 0), g(0, 1, 0), a, b, c_, n=16, p=2.3, fase=.5) for z, y, a, b, c_ in S_], fc, 'Tela', (True, True), .015)
    bo = [q(math.cos(a)*.074, .124 + .020*math.cos(a*2) - .012*math.sin(a), -.040 + math.sin(a)*.090) for a in np.linspace(0, 2*math.pi, 25)]; m.tubo(bo, [.0095]*25, S[1], 'Tela', n=6, tapas=(False, False)); suela(m, q, tinta(C[3], C[2], .5), .074, (-.120, .190))
    return q, g
def cintas_pierna(m, E, l, col, vueltas=2.0, t0=.98, t1=.30, r0=.076, r1=.098, w=.0165):
    """Las cintas de la zapatilla: dos que suben cruzándose por la canilla, y un lazo atrás."""
    K, F = E.pos['Canilla' + l], E.pos['Pie' + l]; d = uni(F - K); s = uni(X - d*d[0]); n = cruz(d, s); sg = 1 if l == 'D' else -1
    for e in (1, -1):
        P, N = [], []
        for t in np.linspace(0, 1, 27): a = math.pi*.5 + e*2*math.pi*vueltas*t*.5 + 0; r = r0 + (r1 - r0)*t + .004*e; u = n*math.sin(a) + s*math.cos(a); c = mz(F, K, 1 - (t0 + (t1 - t0)*t)); P.append(mz(K, F, t0 + (t1 - t0)*t) + u*r); N.append(u)
        cinta(m, P, N, w, col, .005)
    a = -math.pi*.5; u = n*math.sin(a) + s*math.cos(a); lazo(m, mz(K, F, t1) + u*(r1 + .004), u, Y, .42, col)


# ------------------------------------------------------------------------------ CLÉRIGA: la bailarina de la caja de música
def tutu_largo(m, E, pe, fal):
    """PANTALONES. El tutú romántico: tres vueltas de tul y, encima, ocho pétalos de raso con ribete de oro."""
    m.pieza('Falda', (0, 0, 0)); az = random.Random(7)
    for j, (L_, vu, pl, fa, k) in enumerate(((.365, .300, 17, .4, .0), (.395, .325, 15, 1.3, .35), (.425, .345, 13, 2.2, .7))):
        P = falda(E, pe, .946 - .006*j, L_, vu, nc=68, nf=9, pl=pl, A=.026, k0=.020 + .006*(2 - j), ruedo=lambda u, pl=pl: 1 + .035*math.cos(math.radians(u)*pl*2), fase=fa); W = Lienzo(P, desde_eje(E), True, .006)
        W.teje(m, lambda u, v, c, n, k=k: mz(mz(T[2], T[1], k), T[0], min(1, max(0, .15 + .75*v**1.5 + .30*n[1]))), forro=lambda *q: T[2]); galon(m, W.fila(.985, n=68), .0065, .005, T[0], 'Tela', tapas=(False, False))
    fa = Lienzo(fal, desde_eje(E), True, .012); ra = raso(B, .50)
    for i in range(8):                                                                                                # los pétalos: uno sí y uno no, más largo
        u0 = (i + .5)/8; largo = .70 if i % 2 else .82; an = .078 if i % 2 else .072; filas = []
        for v in np.linspace(.0, 1.0, 13):
            w_ = an*(.86 + .22*math.sin(math.pi*min(1, v*1.15)))*(1 if v < .60 else math.sqrt(max(0, 1 - ((v - .60)/.40)**2))) + .0005; fila = []
            for x in np.linspace(-1, 1, 9): p, n = fa.f((u0 + w_*x) % 1, v*largo); fila.append(p + n*(.020 + (.012 if i % 2 else 0) + .020*math.sin(math.pi*v)*(1 - x*x) + .010*v) + uni(V(n[0], 0, n[2]))*.030*v**3)
            filas.append(fila)
        Pq = np.array(filas); ce = Pq.mean((0, 1)); H = Lienzo(Pq, lambda p: p - V(0, p[1] - .02, -.01), False, .008); H.teje(m, ra, forro=lambda u, v, c, n: B[3])
        bo = [Pq[k, 0] for k in range(13)] + [Pq[12 - k, -1] for k in range(1, 13)]; no = [H.N[k, 0] for k in range(13)] + [H.N[12 - k, -1] for k in range(1, 13)]; galon(m, (bo, no), .0085, .009, dorado())
        esc = (2*an*fa.esc(u0, .5)[0], largo*fa.esc(u0, .5)[1])
        if i % 2 == 0: campanita(m, H, .5, .60, .034, esc)
        else: corchea(m, H, .5, .58, .030, esc)
def corchea(m, L, u, v, r, esc, col=None, mat='Metal', **k):
    """Una nota, bordada."""
    co = dora if col is None else (lambda *z: col); kw = dict(mat=mat, du=.05, dv=.03, **k); bordado(m, L.f, R.oval(-.35, -.75, .52, .38, 20, 13), u, v, r, esc, co, **kw); bordado(m, L.f, [(.02, -.70), (.20, -.70), (.20, 1.05), (.02, 1.05)], u, v, r, esc, co, **kw); bordado(m, L.f, [(.10, 1.05), (.10, .62), (.72, .15), (.80, -.12), (.95, .30), (.62, .62)], u, v, r, esc, co, **kw)
def campanita(m, L, u, v, r, esc, col=None, mat='Metal', **k):
    co = dora if col is None else (lambda *z: col); kw = dict(mat=mat, du=.05, dv=.03, **k); bordado(m, L.f, [(-.80, -.55), (.80, -.55), (.56, -.15), (.48, .45), (.22, .85), (-.22, .85), (-.48, .45), (-.56, -.15)], u, v, r, esc, co, **kw); bordado(m, L.f, R.oval(0, -.84, .20, .20, 0, 9), u, v, r, esc, co, **kw)
def cinto_cleriga(m, E):
    m.pieza('Cenidor', (0, 0, 0)); K_ = R.ceñidor(m, E, .955, .030, .040, raso(S, .46), borde=dorado()); p, n = K_.f(0, .5); up = uni(Y - n*n[1]); s = cruz(up, n)
    disco(m, p + n*.006, n, .050, .012, G1, n=18, col_canto=G2); disco(m, p + n*.016, n, .039, .006, B[2], 'Tela', n=18); patita(m, superficie(lambda x, y: p + n*.022 + s*x + up*y, lambda x, y: p - n), 0, 0, .023, (1, 1), dora, mat='Metal', du=.02, dv=.02, sube=1.0)
    p, n = K_.f((-46/360) % 1, .8); suelta(m, E, 'Vendas', p + n*.016, 'Cenidor'); c = p + n*.060 - Y*.072; e = uni(cruz(n, Y)); m.tubo([p + n*.004, p + n*.052, c + Y*.040], [.006]*3, S[2], 'Tela', n=5)          # el cilindro de púas de la caja muda
    m.loft([ovalo(c + e*z, n, Y, r, r, n=14, p=2) for z, r in ((-.058, .020), (-.056, .036), (.056, .036), (.058, .020))], lambda u, k, cc, nn: mz(G2, G1, .5 + .4*nn[1]), 'Metal', jit=.02); [aro(m, c + e*z, e, .038, .0045, G0, n=14, n2=4) for z in (-.050, .050)]; az = random.Random(3)
    for i in range(26): a, z = az.uniform(0, 2*math.pi), az.uniform(-.042, .042); d = n*math.cos(a) + Y*math.sin(a); m.gema(c + e*z + d*.036, d, .0048, .0075, G0, 'Metal', n=4)
    p, n = K_.f((52/360) % 1, .8); suelta(m, E, 'Frasco0', p + n*.016, 'Cenidor'); c = p + n*.050; m.tubo([p + n*.004, c, c - Y*.040], [.005]*3, G1, 'Metal', n=5); campana(m, c - Y*.040, .034)
def campana(m, p, r, col=None, badajo=True):
    """Una campanita que cuelga del punto p."""
    m.loft([ovalo(p + Y*u*r, X, Z, q*r, q*r, n=12, p=2) for u, q in ((.0, .18), (-.10, .46), (-.55, .66), (-1.15, .78), (-1.55, 1.05), (-1.72, 1.12), (-1.76, .96))], dorado() if col is None else col, 'Metal', (True, True), .02); aro(m, p + Y*r*.10, Z, r*.16, r*.06, G1, n=8, n2=4)
    if badajo: bola(m, p - Y*r*1.86, r*.26, G2, 'Metal', n=7)

def escote(g):
    """El borde de arriba: corazón adelante, bajo el brazo se hunde y en la espalda baja en curva."""
    a = abs(((g + 180) % 360) - 180); return float(np.interp(a, (0, 10, 30, 52, 78, 100, 130, 155, 180), (1.262, 1.282, 1.300, 1.288, 1.246, 1.244, 1.290, 1.306, 1.300)))
def punta(g): a = abs(((g + 180) % 360) - 180); return float(np.interp(a, (0, 16, 45, 90, 180), (.885, .915, .940, .945, .935)))
def armadura_cleriga(m, E, pe):
    """ARMADURA. Corpiño de raso con la pechera de marfil acordonada, mangas de globo, la llave en la espalda y las dos cintas largas."""
    ra = raso(B, .50); L = corpino(m, E, escote, punta, lambda u, v, c, n: (raso(C, .55)(u, v, c, n) if min(u, 1 - u) < .062 + .020*(1 - v) else ra(u, v, c, n)), forro=lambda *q: B[4]); galon(m, L.fila(.012, n=60), .0125, .010, dorado(), tapas=(False, False)); galon(m, L.fila(.985, n=60), .0085, .009, dorado(), tapas=(False, False))
    for sg in (1, -1):
        PN = [L.f((sg*(.062 + .020*(1 - v))) % 1, v) for v in np.linspace(.03, .97, 12)]; galon(m, ([p for p, _ in PN], [n for _, n in PN]), .0075, .008, dorado())
        for g in (62, 118): PN = [L.f((sg*g/360) % 1, v) for v in np.linspace(.03, .97, 10)]; galon(m, ([p for p, _ in PN], [n for _, n in PN]), .0045, .005, liso(B, .75), 'Tela')
    for i in range(5):                                                                                                 # el cordón rosado, cruzado
        v0, v1 = .13 + .155*i, .13 + .155*(i + 1)
        for sg in (1, -1): p0, n0 = L.f((sg*.040) % 1, v0); p1, n1 = L.f((-sg*.040) % 1, v1); m.tubo([p0 + n0*.004, (p0 + p1)/2 + n0*.012, p1 + n1*.004], [.0058]*3, S[2], 'Tela', n=5); m.gema(p0 + n0*.003, n0, .0085, .006, G0, 'Metal', n=6)
    p, n = L.f(0, .06); m.en('Corpino'); m.gema(p + n*.012, n, .026, .018, S[2], 'Piel', n=8); aro(m, p + n*.008, n, .027, .006, G1, n=14, n2=5)                                                                    # la gema rosada: la de su bastón de siempre
    for sg, l in ((1, 'D'), (-1, 'I')): globo(m, E, l, raso(B, .55), T); puno(m, E, l)
    espalda(m, E, L)
def globo(m, E, l, col, tul):
    """La manga de globo: fruncida arriba y abajo, con un volante de tul."""
    m.pieza('Manga' + l, (0, 0, 0)); H, D = E.pos['Brazo' + l], E.pos['Antebrazo' + l]; d = uni(D - H); sg = 1 if l == 'D' else -1; s = uni(X*sg - d*(X[0]*sg*d[0])); n = cruz(d, s); H0 = H - d*.050
    def anillo(t, r, fr, nc=36, f0=0.0): return [H0 + d*t + (s*math.cos(a) + n*math.sin(a)*.98)*r*(1 + fr*math.cos(9*a + f0)) for a in (2*math.pi*j/nc for j in range(nc))]
    W = Lienzo(np.array([anillo(t, r, f) for t, r, f in ((.000, .078, .02), (.012, .104, .05), (.036, .132, .055), (.070, .146, .045), (.104, .140, .05), (.130, .116, .06), (.144, .092, .04))]), lambda p: (p - H0) - d*np.dot(p - H0, d), True, .007); W.teje(m, col, forro=lambda *q: B[3])
    for j, (t0, r1, L_) in enumerate(((.140, .150, .062), (.134, .165, .046))): V_ = Lienzo(np.array([anillo(t0 + L_*u, .088 + (r1 - .088)*u**.8, .02 + .07*u, 54, j) for u in (0, .33, .66, 1)]), lambda p: (p - H0) - d*np.dot(p - H0, d), True, .005); V_.teje(m, lambda u, v, c, n: mz(tul[2], tul[0], min(1, .2 + .8*v)), forro=lambda *q: tul[2])
    a_ = [2*math.pi*j/36 for j in range(37)]; galon(m, ([H0 + d*.142 + (s*math.cos(a) + n*math.sin(a))*.097 for a in a_], [s*math.cos(a) + n*math.sin(a) for a in a_]), .0110, .008, dorado(), tapas=(False, False))
def puno(m, E, l):
    """En cada muñeca, una cinta con su lazo."""
    D, W = E.pos['Antebrazo' + l], E.pos['Mano' + l]; d = uni(W - D); sg = 1 if l == 'D' else -1; s = uni(X*sg - d*(X[0]*sg*d[0])); n = cruz(d, s); m.pieza('Muneca' + l, (0, 0, 0)); c = W - d*.040; a_ = np.linspace(0, 2*math.pi, 25); galon(m, ([c + (s*math.cos(a) + n*math.sin(a))*.070 for a in a_], [s*math.cos(a) + n*math.sin(a) for a in a_]), .017, .008, liso(S, .55), 'Tela', tapas=(False, False)); u = uni(s*.8 - Z*.2 + Y*.2); u = uni(u - d*np.dot(u, d)); lazo(m, c + u*.072, u, uni(cruz(u, d)), .46)
def espalda(m, E, L, k=1.0):
    """Lo que más se le ve jugando: la llave, el lazo y dos cintas que le llegan a las rodillas."""
    p, n = L.f(.5, .40); n = uni(V(0, .06, -1)); suelta(m, E, 'Lazo', p, 'Torso'); lazo(m, p + n*.008 - Y*.03, n, Y, 1.12*k)
    for sg, l in ((1, 'D'), (-1, 'I')):
        m.pieza('Cinta' + l, (0, 0, 0)); a = p + n*.016 - Y*.045 + X*sg*.016; P = spl([a, a + V(sg*.060, -.070, -.050), a + V(sg*.120, -.200, -.150), a + V(sg*.150, -.340, -.215), a + V(sg*.185, -.480, -.225), a + V(sg*.180, -.600, -.235)], 18); E.__dict__.setdefault('cintas', {})[l] = P; cinta(m, P, [uni(V(sg*.25, .25, -1))]*19, lambda t: .024 + .016*min(1, t*2.2), raso(S, .46), .006, punta=.040)
    suelta(m, E, 'Llave', p + n*.030, 'Torso'); llave(m, p + n*.036, n, Y, 1.30*k)

def tiara(m, E):
    """CASCO. La coronita de la bailarina de la caja: un arco de oro entre las orejas con una estrella, perlas alrededor del moño y dos campanitas."""
    m.pieza('Tiara', (0, 0, 0)); q = lambda *x: E.mundo('Cabeza', h_(*x)); g = lambda *x: E.giro('Cabeza', V(*x)); az = np.linspace(-62, 62, 25)
    from scipy.ndimage import gaussian_filter1d
    an_ = np.linspace(-84, 84, 169); cr = [A.en_cara(m, a, 55 - 9*(a/62)**2) for a in an_]; Pc, Nc = (gaussian_filter1d(np.array([q_[i] for q_ in cr]), 9, axis=0, mode='nearest') for i in (0, 1)); Pc = (Pc + Pc[::-1]*V(-1, 1, 1))/2; Nc = (Nc + Nc[::-1]*V(-1, 1, 1))/2
    def en(a, el, alza): i = np.array([np.interp(a, an_, Pc[:, k]) for k in range(3)]); n = uni(V(*[np.interp(a, an_, Nc[:, k]) for k in range(3)])); return i + n*(alza + .012), n
    base = [en(a, 55 - 9*(a/62)**2, .046) for a in az]; m.en('Tiara'); m.tubo([p for p, _ in base], [.0115]*25, dorado(), 'Metal', n=6); m.tubo([p + Y*.026 + n*.004 for p, n in base], [.0070]*25, G1, 'Metal', n=5)
    al = lambda a: 55 - 9*(a/62)**2
    def ojiva(a0, a1, h, r, col, sale=.12, pico=.58):
        """Un arquito que nace del aro entre los dos ángulos y termina en punta."""
        L = []
        for t in np.linspace(0, 1, 13): a = a0 + (a1 - a0)*(t + .10*math.sin(2*math.pi*t)*.0); p, n = en(a, al(a), .046); k = 1 - abs(2*t - 1); L.append(p + uni(Y*.97 + n*sale)*h*(math.sin(k*math.pi/2)**pico*.86 + .14*k**3) + n*.004)
        m.en('Tiara'); m.tubo(L, [r]*13, col, 'Metal', n=6, tapas=(False, False)); return L[6]
    for a0, a1, h, r in ((-13, 13, .200, .0105), (14, 32, .142, .0092), (33, 48, .100, .0082), (49, 61, .068, .0074)):
        for sg in ((1,) if a0 < 0 else (1, -1)):
            to = ojiva(sg*a0, sg*a1, h, r, dorado()); ce = sg*(a0 + a1)/2 if a0 > 0 else 0.0; p, n = en(ce, al(ce), .050); u = uni(Y*.97 + n*.12)
            m.gema(p + u*h*.40, n, h*.155, .013, S[2] if a0 != 14 else B[1], 'Piel', n=9); m.gema(p + u*h*.40 + n*.006, n, h*.075, .012, S[0] if a0 != 14 else B[0], 'Piel', n=7)
            if a0 > 0: bola(m, to + Y*.013, .0145 - .00012*a0, C[0], 'Piel', n=9)
    for a in (13.5, 32.5, 48.5):
        for sg in (1, -1): p, n = en(sg*a, al(a), .048); bola(m, p + Y*.034, .0115, C[0], 'Piel', n=8)
    p, n = en(0, 55, .048); u = uni(Y*.95 + n*.10); c = p + u*.240; m.en('Tiara'); [estrella(m, c + n*z, r, .016, col, 'Metal', 5, .46, eje=n) for r, z, col in ((.056, 0, G2), (.045, .009, G0))]; m.gema(c + n*.022, n, .015, .010, S[2], 'Piel', n=6)
    import angora_hembra as H; mo = E.mundo('Cabeza', H.MONO); yb = -.120                                               # la red de perlas del moño
    for j, (dy, r) in enumerate(((yb + .010, .178), (yb + .058, .206))): a_ = np.linspace(0, 2*math.pi, 25); (m.tubo([mo + V(math.cos(a)*r, dy, math.sin(a)*r*.96) for a in a_], [.0095]*25, dorado(), 'Metal', n=6, tapas=(False, False)) if j == 0 else [bola(m, mo + V(math.cos(a)*r, dy + .012*math.sin(a*4), math.sin(a)*r*.96), .0125, C[0] if i % 2 else S[0], 'Piel', n=7) for i, a in enumerate(a_[:-1])])
    for sg in (1, -1): p, n = en(sg*66, 45, .040); suelta(m, E, 'Frasco1' if sg > 0 else 'Frasco2', p, 'Tiara'); m.tubo([p, p - Y*.030], [.0045]*2, G1, 'Metal', n=5); campana(m, p - Y*.030, .024)


# ---- al cuello
def gargantilla(m, E, clase):
    """ARMADURA. Una cinta al cuello, por encima del pelo: de raso con un camafeo (Clériga), mitad brasa y mitad hielo (Maga), o una enredadera con su flor (Arquera)."""
    m.pieza('Gargantilla', (0, 0, 0)); q = lambda a, k=1.0, dy=0.0: E.mundo('Cuello', V(math.sin(a)*.200*k, 1.470 - .030*math.cos(a) + dy, .016 + math.cos(a)*(.160 if math.cos(a) > 0 else .188)*k)); nn = lambda a: E.giro('Cuello', uni(V(math.sin(a), .05, math.cos(a))))
    an = np.linspace(-math.pi, math.pi, 41); P, N = [q(a) for a in an], [nn(a) for a in an]; f, n = q(0), nn(0); up = E.giro('Cuello', Y); s = cruz(up, n)
    if clase == 'clerigo':
        cinta(m, P, N, .0230, raso(S, .56), .008); [m.tubo([p + up*(sg*.0225) + d*.005 for p, d in zip(P, N)], [.0050]*41, C[0], 'Tela', n=5, tapas=(False, False)) for sg in (1, -1)]
        c = f + n*.012 - up*.014; m.loft([ovalo(c + n*z, s, up, a, b, n=18, p=2) for z, a, b in ((-.010, .040, .050), (.006, .044, .054), (.013, .038, .048))], dorado(), 'Metal', jit=.01); m.loft([ovalo(c + n*z, s, up, a, b, n=18, p=2) for z, a, b in ((.010, .036, .046), (.019, .026, .035))], liso(B, .42), 'Piel', jit=.02)
        o = c + n*.021; bola(m, o - up*.016 - s*.008, (.0090, .0072, .0050), G0, 'Metal', n=8, eje=up); m.tubo([o - up*.014, o + up*.018], [.0030, .0030], G0, 'Metal', n=5); m.tubo([o + up*.018, o + up*.012 + s*.010, o + up*.002 + s*.013], [.0042, .0034, .0012], G0, 'Metal', n=5); bola(m, c - up*.066 + n*.006, .0125, C[0], 'Piel', n=9)
    elif clase == 'mago':
        cinta(m, P, N, .0215, lambda u, v, c, d: mz(PM[3], PM[1], min(1, max(0, .45 + .5*d[1] + .3*d[2]))), .009); [m.tubo([p + up*(sg*.0215) + d*.006 for p, d in zip(P, N)], [.0062]*41, dorado(), 'Metal', n=5, tapas=(False, False)) for sg in (1, -1)]
        c = f + n*.014 - up*.012; m.loft([ovalo(c + n*z, s, up, r, r, n=20, p=2) for z, r in ((-.010, .046), (.006, .050), (.014, .043))], dorado(), 'Metal', jit=.01); m.loft([ovalo(c + n*z, s, up, r, r, n=20, p=2) for z, r in ((.010, .041), (.022, .028), (.028, .012))], lambda u, k, c_, d: mz(FU[2], FU[1], .5 + .5*d[1]) if (c_ - c) @ s > 0 else mz(HI[2], HI[0], .5 + .5*d[1]), 'Piel', jit=.02); m.tubo([c + up*.040 + n*.016, c + n*.031, c - up*.040 + n*.016], [.0040]*3, G0, 'Metal', n=5)
    else:
        for k in (0, 1): m.tubo([p + up*(.012*math.sin(a*6 + k*math.pi)) + d*(.004 + .006*math.cos(a*6 + k*math.pi)) for p, d, a in zip(P, N, an)], [.0080 - .0015*k]*41, VE[2 - k], 'Tela', n=5, tapas=(False, False))
        for i, a in enumerate(np.linspace(-2.7, 2.7, 13)): p, d = q(a), nn(a); hojita(m, p + d*.008, uni(cruz(up, d)*(1 if a > 0 else -1)*.7 + up*(.8 if i % 2 else -.8)), uni(d + up*.2), .066, .019, VE[3 if i % 2 else 2], VE[1])
        flor(m, f + n*.018 - up*.006, uni(n + up*.10), .050)


# ---- el cayado: un carrusel
def carrusel(m, G_, a, f, k=1.0, base=None, E=None):
    """ARMA. El cayado de la caja de música: mástil de carrusel con su cinta en espiral; arriba, la tarima con espejitos, seis varas, el toldo con luces y, adentro, la bailarina, que gira. A un lado, la manivela."""
    a = uni(a); f = uni(np.asarray(f, float) - a*np.dot(f, a)); n = cruz(a, f); base = base if base is not None else -1.0; q = lambda u, x=0.0, z=0.0: G_ + a*u + f*x + n*z; ro = lambda t: f*math.cos(t) + n*math.sin(t); m.pieza('Mandoble', (0, 0, 0)); top = .640*k
    us = np.linspace(base, top, 44); fr = lambda u, j, c, nn: (lambda t: S[2] if t < .30 else S[1] if t < .38 else mz(C[2], C[0], min(1, max(0, .5 + .35*nn[1] + .3*nn[2]))))(((j + .5)/8 + (u*(top - base))*3.2) % 1.0); m.tubo([q(u) for u in us], [(.0245 if u > base + .06 else .022)*k for u in us], fr, 'Tela', n=8, jit=.015)
    for u, w in ((base + .035, .036), (base + .080, .031), (-.125, .033), (.125, .033), (top - .11, .036), (top - .05, .033)): aro(m, q(u), a, w*k*.88, .0100*k, dorado(), n=14, n2=5, arriba=f)
    bola(m, q(base + .006), (.030*k,)*3, G1, 'Metal', n=10); [aro(m, q(-.105 + .021*i), a, .0265*k, .0095*k, B[2] if i % 2 else B[3], 'Tela', n=10, n2=5, arriba=f) for i in range(11)]
    m.loft([ovalo(q(top + u*k), f, n, r*k, r*k, n=16, p=2) for u, r in ((-.030, .028), (.010, .040), (.040, .075), (.062, .128))], dorado(), 'Metal', (True, False), .02)                                           # la copa que sostiene la tarima
    y0 = .062; R_ = .150; m.loft([ovalo(q(top + (y0 + u)*k), f, n, r*k, r*k, n=24, p=2) for u, r in ((.0, .130), (.006, R_), (.052, R_), (.058, R_*.96), (.060, .004))], lambda u, j, c, nn: G1 if u > .72 else (B[2] if j % 4 < 2 else C[1]) if .2 < u < .7 else G2, 'Metal', (True, False), .02)
    for h in (.006, .052): m.tubo([q(top + (y0 + h)*k) + ro(t)*R_*k for t in np.linspace(0, 2*math.pi, 25)], [.0085*k]*25, dorado(), 'Metal', n=5, tapas=(False, False))
    for i in range(12): t = 2*math.pi*(i + .5)/12; e = ro(t); m.gema(q(top + (y0 + .029)*k) + e*R_*k*.995, e, .0145*k, .006*k, T[0] if i % 2 else S[1], 'Piel', n=6)
    yp = y0 + .060; yt = yp + .235
    for i in range(6): t = 2*math.pi*(i + .5)/6; e = ro(t); m.tubo([q(top + yp*k) + e*R_*.86*k, q(top + yt*k) + e*R_*.86*k], [.0068*k]*2, lambda u, j, c, nn: G0 if (int(u*9 + j*.34) % 2) else G2, 'Metal', n=6, jit=0)
    # el toldo: gajos blancos y azules, el ruedo en ondas y las ampolletas
    nc = 48; al = lambda j: .5 - .5*math.cos(2*math.pi*j/4); P = [[q(top + (yt + u)*k) + ro(2*math.pi*j/nc)*r*k*(1 + .02*al(j)*(u < .02)) for j in range(nc)] for u, r in ((.150, .012), (.118, .045), (.080, .096), (.045, .146), (.014, .186), (.0, .194))]
    W = Lienzo(np.array(P), lambda p: a*.6 + (p - q(0)) - a*np.dot(p - q(0), a), True, .006*k); ga = lambda u: int(u*12) % 2; W.teje(m, lambda u, v, c, nn: (raso(B, .55) if ga(u) else raso(C, .60))(u, v, c, nn), forro=lambda *z: S[1])
    P = [[q(top + (yt - h*(.030 + .022*al(j)))*k) + ro(2*math.pi*j/nc)*(.194 + .006*h)*k for j in range(nc)] for h in (0, .5, 1)]; W = Lienzo(np.array(P), lambda p: (p - q(0)) - a*np.dot(p - q(0), a), True, .006*k); W.teje(m, lambda u, v, c, nn: (raso(C, .60) if ga(u) else raso(B, .55))(u, v, c, nn), forro=lambda *z: S[1]); galon(m, W.fila(.97, n=96), .0055*k, .005*k, dorado(), tapas=(False, False))
    for i in range(12): t = 2*math.pi*i/12; bola(m, q(top + (yt + .002)*k) + ro(t)*.203*k, .0135*k, V(1, 1, 1), 'EstrellaC' if i % 2 else 'Estrella', n=8)
    bola(m, q(top + (yt + .160)*k), (.016*k,)*3, G1, 'Metal', n=8); c = q(top + (yt + .222)*k); [estrella(m, c, .056*k, .018*k, V(1, 1, 1), 'Estrella', 5, .45, eje=e) for e in (n, f)]
    # la bailarina, en su propia pieza: gira
    b = q(top + yp*k); suelta(m, E, 'Lucero', b, 'Mandoble'); disco(m, b + a*.006*k, a, .052*k, .006*k, S[1], 'Tela', n=16); figurita(m, b + a*.012*k, a, f, n, k)
    c = q(top + (y0 + .030)*k, 0, -R_*k); suelta(m, E, 'Campana', c, 'Mandoble'); m.tubo([c, c - n*.038*k, c - n*.040*k - a*.052*k], [.0075*k]*3, G1, 'Metal', n=6); m.tubo([c - n*.040*k - a*.052*k, c - n*.076*k - a*.052*k], [.0065*k]*2, G1, 'Metal', n=6); bola(m, c - n*.086*k - a*.052*k, .017*k, S[2], 'Piel', n=8)          # la manivela
    m.luz_arma = q(top + (yp + .12)*k); return m.luz_arma
def figurita(m, b, a, f, n, k):
    """Ella misma, en porcelana, de un dedo de alto: en punta, con los brazos en corona."""
    q = lambda u, x=0.0, z=0.0: b + (a*u + f*x + n*z)*k; bl, so = C[0], C[2]; co = lambda u, j, c, nn: mz(so, bl, min(1, max(0, .5 + .5*nn[1] + .2*nn[2])))
    m.tubo([q(.0), q(.040), q(.078)], [.0050*k, .0085*k, .0110*k], co, 'Piel', n=6); m.tubo([q(.078), q(.052, 0, .030), q(.040, 0, .004)], [.0100*k, .0085*k, .0050*k], co, 'Piel', n=6)                                    # una pierna derecha y la otra en passé
    m.loft([np.array([q(u + .006*math.cos(8*t)*w, math.cos(t)*r, math.sin(t)*r) for t in (2*math.pi*j/24 for j in range(24))]) for u, r, w in ((.074, .016, 0), (.068, .050, 1), (.076, .066, 1), (.084, .048, 1), (.090, .013, 0))], lambda u, j, c, nn: S[1] if j % 2 else S[0], 'Tela', jit=.01)
    m.loft([ovalo(q(u), f, n, r*k, r*.85*k, n=8, p=2) for u, r in ((.086, .012), (.100, .0135), (.118, .0165), (.128, .010))], lambda u, j, c, nn: B[2], 'Tela', jit=.01); m.tubo([q(.126), q(.138)], [.0055*k]*2, bl, 'Piel', n=6)
    bola(m, q(.153, 0, .002), (.0185*k, .0170*k, .0175*k), bl, 'Piel', n=10, eje=a); bola(m, q(.176), (.0095*k,)*3, bl, 'Piel', n=8); [m.mechon(q(.163, e*.011), uni(a + f*e*.35), .017*k, .0075*k, .004*k, S[1], bl, arriba=n, mat='Piel') for e in (1, -1)]
    for e in (1, -1): m.tubo([q(.122, e*.015), q(.146, e*.040), q(.176, e*.036), q(.196, e*.012)], [.0048*k, .0044*k, .0040*k, .0034*k], bl, 'Piel', n=5)
    m.tubo([q(.082, 0, -.014), q(.070, .018, -.048), q(.095, .040, -.066), q(.125, .036, -.062)], [.005*k, .008*k, .011*k, .003*k], co, 'Piel', n=6)


# ------------------------------------------------------------------------------ MAGA: el cisne y el pájaro de fuego
PM = hx('#efd4ff', '#b47be8', '#7a41c0', '#4f2790', '#2e155c', '#1a0b38')                                             # la noche del teatro
MF, MH = hx('#ff9ad0', '#d8479f', '#8c1f6c', '#551044'), hx('#b9bcff', '#6f70ee', '#3f3cb8', '#232273')              # la tela de cada mitad: D (su izquierda, el ojo ámbar) arde; I se congela
FU = hx('#fff4b0', '#ffce45', '#ff842a', '#e0401c', '#8e1d18'); HI = hx('#ffffff', '#c8f1ff', '#6cc6f6', '#2c7fd2', '#1c4c93')
lado = lambda u: (u % 1) < .5                                    # en los paños cerrados, de 0 a .5 es su izquierda
def corpino_maga(m, E, pe):
    """ARMADURA. Corpiño partido en dos, con cuello de cisne; en cada brazo un ala: la izquierda arde y la derecha es de cisne. Y la llave."""
    f1, f2 = raso(MF, .52), raso(MH, .52); L = corpino(m, E, lambda g: escote(g) + .012, punta, lambda u, v, c, n: (f1 if lado(u) else f2)(u, v, c, n), forro=lambda *q: PM[4]); galon(m, L.fila(.012, n=60), .0115, .010, dorado(), tapas=(False, False)); galon(m, L.fila(.985, n=60), .0085, .009, dorado(), tapas=(False, False))
    for g in (.4, 180.4): PN = [L.f((g/360) % 1, v) for v in np.linspace(.03, .97, 12)]; galon(m, ([p for p, _ in PN], [n for _, n in PN]), .0085, .009, dorado())
    for i, v in enumerate((.20, .40, .60, .80)): p, n = L.f(.001, v); m.gema(p + n*.010, n, .0125, .009, (FU[1], HI[1])[i % 2], 'Piel', n=6)
    for sg in (1, -1):                                                                                                 # las ballenas, y en cada costado su dibujo: lenguas de fuego que suben, plumas que bajan
        for g in (46, 100, 146): PN = [L.f((sg*g/360) % 1, v) for v in np.linspace(.03, .97, 10)]; galon(m, ([p for p, _ in PN], [n for _, n in PN]), .0042, .005, liso(MF if sg > 0 else MH, .85), 'Tela')
        esc = L.esc((sg*.07) % 1, .8)
        for i, g in enumerate((14, 32, 60, 80, 116, 134)):
            u = (sg*g/360) % 1
            if sg > 0: bordado(m, L.f, R.LLAMAS, u, .80 - .05*(i % 2), .036, esc, FU[2], .006, du=.02, dv=.05); bordado(m, L.f, R.LLAMAS, u, .84 - .05*(i % 2), .020, esc, FU[1], .010, du=.02, dv=.05)
            else: bordado(m, L.f, [(0, 1.5), (.42, .5), (.36, -.4), (0, -1), (-.36, -.4), (-.42, .5)], u, .78 - .05*(i % 2), .027, esc, HI[0], .006, du=.02, dv=.05)
    for sg, l in ((1, 'D'), (-1, 'I')): ala_brazo(m, E, l)
    espalda(m, E, L)
def ala_brazo(m, E, l):
    """Un ala cosida al brazo: las cobertoras por fuera y nueve plumas largas que cuelgan por atrás. Con los brazos abiertos se despliega."""
    sg = 1 if l == 'D' else -1; H, D, W = (E.pos[n + l] for n in ('Brazo', 'Antebrazo', 'Mano')); eje = spl([H + V(sg*.010, .035, -.01), mz(H, D, .5) + V(sg*.012, 0, -.012), D + V(sg*.010, 0, -.016), mz(D, W, .5) + V(sg*.004, 0, -.010), W - (W - D)*.05], 40); fue = l == 'D'; m.pieza('Manga' + l, (0, 0, 0)); az = random.Random(4)
    c1 = (lambda u, x: mz(FU[3], FU[2], min(1, u*2.2)) if u < .45 else mz(FU[2], FU[1], min(1, (u - .45)*3)) if u < .80 else FU[0]) if fue else (lambda u, x: mz(HI[1], HI[0], min(1, u*2.5)) if u < .62 else mz(HI[0], HI[2], min(1, (u - .62)*3.4)))
    c2 = (lambda u, x: mz(FU[4], FU[3], min(1, u*1.8)) if u < .6 else FU[2]) if fue else (lambda u, x: mz(HI[2], HI[1], min(1, u*1.8)) if u < .6 else HI[0]); ra = FU[1] if fue else HI[0]
    pt = lambda t: eje[int(round(min(1, max(0, t))*40))]; dr = lambda t: uni(pt(t + .06) - pt(t - .06))
    for i in range(10):                                                                                                # las largas: cuelgan hacia atrás y hacia afuera
        t = .06 + .90*i/9; p = pt(t); a = dr(t); at = uni(-Z + V(sg*.20, 0, 0)); d = uni(-Y*(.95 - .25*t) + at*(.62 + .10*math.sin(i)) + a*.22); L_ = (.290, .340, .385, .420, .440, .445, .430, .395, .345, .280)[i]; n = uni(V(sg, .10, -.35)); q = p + at*.048; P = spl([q, q + d*L_*.5 + at*.030, q + uni(d - Y*.35)*L_], 8); pluma(m, P, [n]*9, .047, c1, ra, comba=.14, g=.008, muescas=((.52, sg), (.70, -sg)) if i % 2 else ())
    for i in range(11): t = .04 + .90*i/10; p = pt(t); a = dr(t); at = uni(-Z*.8 + V(sg*.35, 0, 0)); d = uni(-Y*.55 + at*.55 + a*.45); L_ = .205; n = uni(V(sg, .22, -.18)); q = p + V(sg*.052, 0, -.020); pluma(m, spl([q, q + d*L_*.5 + n*.010, q + d*L_], 6), [n]*7, .041, c2, ra, comba=.2, g=.007)
    for i in range(12): t = .02 + .90*i/11; p = pt(t); a = dr(t); e = uni(V(sg, .25, .10) - a*np.dot(V(sg, .25, .10), a)); d = uni(a*.95 - Z*.42 + e*.10); q = p + e*.066; pluma(m, spl([q, q + d*.060 + e*.010, q + d*.125], 5), [e]*6, .034, (lambda u, x: mz(FU[2], FU[1], u) if u < .85 else FU[0]) if fue else (lambda u, x: mz(HI[1], HI[0], min(1, u*1.6))), ra, comba=.25, g=.007)
    a = dr(.98); c = pt(.985); s = uni(X*sg - a*(X[0]*sg*a[0])); n = cruz(a, s); a_ = np.linspace(0, 2*math.pi, 25); galon(m, ([c + (s*math.cos(q) + n*math.sin(q))*.070 for q in a_], [s*math.cos(q) + n*math.sin(q) for q in a_]), .016, .009, dorado(), tapas=(False, False)); b = c + s*.074; m.gema(b, s, .018, .012, FU[2] if fue else HI[2], 'Piel', n=6)
def tutu_plato(m, E, pe):
    """PANTALONES. El tutú de plato: cinco vueltas de tul bien tiesas; la de arriba es medio fuego y medio hielo, y en el borde le salen lenguas y cristales."""
    m.pieza('Falda', (0, 0, 0)); f = A.tronco(E); nc = 72
    def disco_(y, R_, baja, on, col, forro, g=.007, fase=0.0):
        P = []
        for t in np.linspace(0, 1, 7):
            fila = []
            for j in range(nc): g_ = 360*j/nc; p, n = f(g_, y); D = uni(V(n[0], 0, n[2])); r0 = math.hypot(p[0], p[2]) + .018; r = mz(r0, R_*(1 + .05*max(0, -D[2])), t); fila.append(V(D[0]*r, y + .020*math.sin(math.pi*min(1, t*1.3))*(1 - t) - baja*t**1.6 + on*t*math.cos(18*math.radians(g_) + fase) + .040*t*max(0, -D[2]), D[2]*r))
            P.append(fila)
        W = Lienzo(np.array(P), lambda p: V(0, 1, 0), True, g); W.teje(m, col, forro=forro); return W
    for j, (y, R_, b, t_) in enumerate(((.905, .335, .105, PM[2]), (.914, .358, .088, PM[1]), (.923, .372, .068, PM[1]), (.932, .376, .046, PM[0]))): disco_(y, R_, b, .013, lambda u, v, c, n, t_=t_: mz(t_*.80, mz(t_, C[0], .45), v), lambda *q, t_=t_: t_*.70, fase=j*1.7)
    W = disco_(.942, .366, .026, .008, lambda u, v, c, n: (mz(MF[2], FU[3], v*2) if v < .5 else mz(FU[3], FU[1], (v - .5)*2)) if lado(u) else (mz(MH[2], HI[3], v*2) if v < .5 else mz(HI[3], HI[1], (v - .5)*2)), lambda *q: PM[2], .009); up = Y
    for i in range(13):                                                                                                # el borde de fuego: lenguas; el de hielo: cristales
        u = (i + .5)/26; p, n = W.f(u, .90); o = uni(V(p[0], 0, p[2])); k = (1.0, .66, .85, .58)[i % 4]
        for L_, w, col, h in ((.150, .042, FU[3], .002), (.108, .030, FU[2], .008), (.066, .018, FU[1], .014)): m.mechon(p + up*h - o*.045, uni(o + up*.10), L_*k + .03, w, .010, col, mz(col, FU[0], .35), arriba=up, dobla=up*.45 + cruz(up, o)*(.35 if i % 2 else -.35), quilla=.5, mat='Tela', perfil=((0, .75), (.28, 1), (.62, .52), (1, 0)), jit_p=.01)
        u = .5 + (i + .5)/26; p, n = W.f(u, .92); o = uni(V(p[0], 0, p[2])); L_ = (.120, .070, .095, .060)[i % 4]; r = (.021, .015, .018, .014)[i % 4]; s = cruz(up, o); a_ = uni(o + up*.16 + s*(.18 if i % 2 else -.12)); q0 = p - o*.030 + up*.010; S2, N2 = marco(a_, up); se = lambda z, f_: np.array([q0 + a_*z + (S2*math.cos(t) + N2*math.sin(t))*r*f_ for t in (2*math.pi*(k + .5)/6 for k in range(6))]); m.loft([se(0, .8), se(L_*.62, 1.0), se(L_, .05)], lambda uu, k, c, nn: HI[(k*2) % 3] if uu < .6 else HI[0], 'Piel', jit=.02)
    for i in range(9): u = (i + .5)/18; p, n = W.f(u, .48); m.gema(p + n*.004, n, .010, .008, FU[1], 'Piel', n=5); p, n = W.f(.5 + u, .48); estrella(m, p + n*.004, .019, .007, HI[0], 'Tela', 6, .40, eje=n)
def cinto_maga(m, E):
    m.pieza('Cenidor', (0, 0, 0)); K_ = R.ceñidor(m, E, .958, .024, .040, lambda u, v, c, n: raso(PM[2:], .55)(u, v, c, n), borde=dorado()); p, n = K_.f(0, .5); up = uni(Y - n*n[1]); s = cruz(up, n); disco(m, p + n*.006, n, .046, .012, G1, n=18, col_canto=G2)
    g = superficie(lambda x, y: p + n*.018 + s*x + up*y, lambda x, y: p - n); kw = dict(du=.02, dv=.02, sube=1.0); bordado(m, g, [(math.sin(t), math.cos(t)) for t in np.linspace(0, math.pi, 12)], 0, 0, .035, (1, 1), FU[2], .005, **kw); bordado(m, g, [(-math.sin(t), math.cos(t)) for t in np.linspace(0, math.pi, 12)][::-1], 0, 0, .035, (1, 1), HI[2], .005, **kw)
def sombrerito(m, E):
    """CASCO. Un sombrerito de maga puesto en el moño, con una pluma de cada ala, y en la frente una gota mitad brasa y mitad hielo."""
    import angora_hembra as H
    m.pieza('Sombrero', (0, 0, 0)); q = lambda *x: E.mundo('Cabeza', h_(*x)); g = lambda *x: E.giro('Cabeza', V(*x)); O = E.mundo('Cabeza', H.MONO) + g(.0, .118, .012); N = uni(g(.10, 1, .20)); S_ = uni(cruz(N, g(0, 0, 1))); F = cruz(S_, N); nc = 48
    P = [[O + (S_*math.sin(a) + F*math.cos(a))*r + N*(.030*math.sin(2*a + .6)*s*s - .045*s*s) for a in (2*math.pi*j/nc for j in range(nc))] for s, r in ((0, .100), (.12, .158), (.34, .188), (.62, .222), (1.0, .262))]
    W = Lienzo(np.array(P), lambda p: N, True, .010); W.teje(m, raso(PM[1:], .46), forro=lambda u, *z: MF[1] if lado(u) else MH[1]); m.tubo(W.fila(.995)[0], [.0095]*(W.C + 1), dorado(), 'Metal', n=5, tapas=(False, False))
    eje = spl([O, O + N*.120, O + N*.230 + S_*.008 - F*.010, O + N*.310 + S_*.045 - F*.045, O + N*.330 + S_*.115 - F*.080, O + N*.270 + S_*.165 - F*.095], 24); secs = []; Sx = S_
    for i, c in enumerate(eje): d = uni(eje[min(24, i + 1)] - eje[max(0, i - 1)]); Sx = uni(Sx - d*np.dot(Sx, d)); T_ = cruz(d, Sx); r = float(np.interp(i/24, (0, .12, .34, .60, .82, .95, 1), (.168, .150, .108, .070, .040, .018, .004)))*(1 + .06*math.sin(i*1.9)*(2 < i < 22)); secs.append(np.array([c + (Sx*math.cos(a + i*.10) + T_*math.sin(a + i*.10))*r*(1 + .05*math.cos(5*a)) for a in (2*math.pi*j/15 for j in range(15))]))
    m.loft(secs, lambda u, j, c, n: raso(PM[1:], .46)(0, 0, c, n), 'Tela', (False, True), .02, .01)
    a_ = [2*math.pi*i/36 for i in range(37)]; P = [O + (S_*math.sin(a) + F*math.cos(a))*.166 + N*.030 for a in a_]; Nn = [uni(S_*math.sin(a) + F*math.cos(a) + N*.2) for a in a_]; galon(m, (P[:19], Nn[:19]), .021, .008, liso(FU[1:], .55), 'Tela'); galon(m, (P[18:], Nn[18:]), .021, .008, liso(HI[1:], .55), 'Tela'); [m.tubo([x + N*dh for x in P], [.0055]*37, dorado(), 'Metal', n=5, tapas=(False, False)) for dh in (-.023, .023)]
    for e, L_, c1, ra in ((1, .330, lambda u, x: mz(FU[3], FU[2], min(1, u*2)) if u < .5 else mz(FU[2], FU[0], (u - .5)*2), FU[1]), (-1, .300, lambda u, x: mz(HI[2], HI[0], min(1, u*1.7)) if u < .75 else HI[1], HI[0])): p = O + S_*.060*e + F*.158 + N*.030; d = uni(S_*.95*e + N*.75 - F*.10); pluma(m, spl([p, p + d*L_*.5 + N*.035, p + d*L_ - N*.050], 9), [uni(F + N*.2)]*10, .046, c1, ra, comba=.25, muescas=((.42, 1), (.60, -1)))
    b = O + F*.176 + N*.030; disco(m, b, uni(F + N*.2), .030, .009, G1, n=14, col_canto=G2); m.gema(b + F*.010, uni(F + N*.2), .018, .012, PM[1], 'Piel', n=6)
    t = eje[-1]; suelta(m, E, 'Colgante', t, 'Sombrero'); [aro(m, t - Y*(.012 + .014*i), X if i % 2 else Z, .0085, .0028, G1, n=8, n2=4) for i in range(2)]; estrella(m, t - Y*.070, .034, .013, G0, 'Metal', 5, .46, eje=uni(F))
    az = np.linspace(-58, 58, 23); base = []                                                                           # la cadenita de la frente
    for a in az: p, n = A.en_cara(m, a, 51 - 13*math.cos(math.radians(a*1.5))); base.append(p + n*.034)
    m.en('Sombrero'); m.tubo(base, [.0062]*23, dorado(), 'Metal', n=5); p, n = A.en_cara(m, 0, 38); m.en('Sombrero'); c = p + n*.040 - Y*.020; R.doble_cristal(m, c, Y, X, .034, .017)
def clave(m, G_, a, f, k=1.0, base=None, E=None):
    """ARMA. Una clave de sol tan alta como ella: con eso dirige a los elementos. En la vuelta de arriba, un hielo; en la de abajo, una brasa."""
    a = uni(a); f = uni(np.asarray(f, float) - a*np.dot(f, a)); n = cruz(a, f); base = base if base is not None else -1.0; q = lambda u, x=0.0, z=0.0: G_ + a*u + f*x + n*z; m.pieza('Mandoble', (0, 0, 0)); top = .500*k; e = .440*k
    m.tubo([q(u) for u in np.linspace(base, top + .020*k, 26)], [.0215*k]*26, lambda u, j, c, nn: mz(PM[5], PM[3], min(1, max(0, .42 + .5*nn[1] + .2*nn[2]))), 'Tela', n=8, jit=.02)
    for u, w in ((base + .03, .040), (base + .075, .034), (-.12, .036), (.12, .036), (top - .010*k, .044), (top - .060*k, .036)): aro(m, q(u), a, w*k*.88, .0100*k, dorado(), n=14, n2=5, arriba=f)
    bola(m, q(base + .004), (.028*k,)*3, G1, 'Metal', n=9); [aro(m, q(-.100 + .021*i), a, .0265*k, .0095*k, PM[1] if i % 2 else PM[2], 'Tela', n=10, n2=5, arriba=f) for i in range(10)]
    P2 = [(.060, .330), (.115, .405), (.215, .330), (.180, .165), (.030, .110), (-.150, .165), (-.225, .340), (-.150, .560), (.020, .760), (.165, .960), (.200, 1.170), (.140, 1.340), (.045, 1.260), (.000, 1.060), (.030, .780), (.070, .420), (.105, .080), (.080, -.150), (-.020, -.250), (-.120, -.190), (-.105, -.085)]
    K_ = 90; Q = spl([V(x, y, 0) for x, y in P2], K_); w = lambda u: 1.35*float(np.interp(u, (0, .06, .16, .30, .42, .52, .60, .70, .86, .95, 1), (.030, .026, .036, .050, .042, .048, .032, .030, .034, .030, .036)))
    cap = lambda i: q(top + Q[i][1]*e + .10*k, (Q[i][0] - .045)*e*1.12, .016*k*math.sin(i/K_*math.pi*5)); m.tubo([cap(i) for i in range(K_ + 1)], [w(i/K_)*e*1.15 for i in range(K_ + 1)], dorado(), 'Metal', n=8, arriba=n); bola(m, cap(K_), (.066*e*1.2,)*3, G1, 'Metal', n=10); bola(m, cap(0), (.050*e*1.2,)*3, G1, 'Metal', n=9)
    ce = lambda x, y: q(top + y*e + .10*k, (x - .045)*e*1.12)
    for nom, c, h, r, ms in (('Brasa', ce(-.045, .330), .058, .029, ('LlamaN', 'LlamaA', 'LlamaB')), ('Cristal', ce(.100, 1.130), .062, .026, ('Hielo', 'HieloC', 'LuzB'))):
        suelta(m, E, nom, c, 'Mandoble'); S2, N2 = marco(a, f); se = lambda z, f_: np.array([c + a*z*k + (S2*math.cos(t) + N2*math.sin(t))*r*k*f_ for t in (2*math.pi*(j + .5)/6 for j in range(6))]); F_ = [se(-h, .04), se(-h*.30, 1), se(h*.42, 1), se(h, .04)]; m.loft(F_, V(1, 1, 1), ms[0], jit=0)
        for i in range(3):
            for j in range(0, 6, 2): Q2 = np.array([F_[i][j], F_[i][(j + 1) % 6], F_[i + 1][(j + 1) % 6], F_[i + 1][j]]); nn = cruz(Q2[1] - Q2[0], Q2[3] - Q2[0]); nn = uni(nn) if np.linalg.norm(nn) > 1e-9 else a; nn = nn if np.dot(nn, Q2.mean(0) - c) > 0 else -nn; m.cara(Q2 + nn*.0012, nn, V(1, 1, 1), ms[1 + (i + j//2) % 2])
    m.luz_arma = ce(0, .7); return m.luz_arma


# ------------------------------------------------------------------------------ ARQUERA: la ninfa cazadora
VE = hx('#e2f7a8', '#9bd95e', '#4faa4a', '#2a7040', '#14432e')                                                        # hojas
PT = hx('#ffffff', '#ffe3ec', '#ffb0c9', '#ee7aa2', '#b5446f')                                                        # pétalos
MA = hx('#ffe6bd', '#e2b272', '#b07a40', '#6f4722')                                                                    # madera clara
def petalo(m, P, N, w, col, vena, g=.007, comba=-.20, punta_=1.0): pluma(m, P, N, w, col, vena, perfil=((0, .34), (.14, .70), (.34, .95), (.56, 1.0), (.76, .90), (.90, .60), (1, .10)), comba=comba, g=g)
def flor(m, c, d, r, col=None, n_=5, centro=None):
    """Una florcita abierta: cinco pétalos y el botón."""
    d = uni(d); S_, N = marco(d, Y); co = PT if col is None else col
    for i in range(n_): t = 2*math.pi*i/n_; e = S_*math.cos(t) + N*math.sin(t); petalo(m, spl([c + e*r*.12, c + e*r*.62 + d*r*.26, c + e*r*1.0 + d*r*.16], 5), [d]*6, r*.40, lambda u, x: mz(co[2], co[0], min(1, u*1.8)), co[1], g=.004, comba=-.15)
    bola(m, c + d*r*.14, r*.22, G1 if centro is None else centro, 'Tela', n=7)
hojita = lambda m, p, d, n, L_, w=None, a=None, b=None: R.hoja(m, spl([p, p + uni(d)*L_*.5 + uni(n)*L_*.07, p + uni(d)*L_], 5), [uni(n)]*6, w or L_*.27, VE[3] if a is None else a, VE[1] if b is None else b, VE[0], comba=.2)
def corpino_arquera(m, E, pe):
    """ARMADURA. Corpiño de hojas encimadas, cordón de enredadera con florcitas, la muñequera de corteza y, en la espalda, el carcaj: una zampoña con una flecha en cada caña."""
    L = corpino(m, E, escote, punta, raso(VE, .40), forro=lambda *q: VE[4]); f = A.tronco(E); az = random.Random(12)
    for j, (h, n_, L_, w) in enumerate(((.84, 13, .130, .040), (.62, 13, .130, .040), (.40, 13, .125, .039), (.18, 13, .115, .037))):
        for i in range(n_):
            g = 360*(i + .5*(j % 2))/n_ + az.uniform(-2, 2); a = abs(((g + 180) % 360) - 180)
            if a < 15: continue
            p, n = L.f((g/360) % 1, h - .10); hojita(m, p + n*.004, -Y*1.0 + n*.16, uni(n + Y*.15), L_, w, VE[3 if (i + j) % 2 else 2], VE[1 if (i + j) % 3 else 2]); m.en('Corpino')
    for i in range(18): g = 360*(i + .5)/18; p, n = L.f((g/360) % 1, .03); m.en('Corpino'); hojita(m, p + n*.004, Y*.85 + n*.55, uni(n - Y*.5), .078, .023, VE[2], VE[0])
    for i in range(6):                                                                                                 # la enredadera cruzada
        v0, v1 = .10 + .14*i, .10 + .14*(i + 1)
        for sg in (1, -1): p0, n0 = L.f((sg*.034) % 1, v0); p1, n1 = L.f((-sg*.034) % 1, min(.98, v1)); m.en('Corpino'); m.tubo([p0 + n0*.004, (p0 + p1)/2 + n0*.014, p1 + n1*.004], [.0052]*3, MA[1], 'Cuero', n=5)
    for v, sg in ((.10, 1), (.38, -1), (.66, 1)): p, n = L.f((sg*.034) % 1, v); m.en('Corpino'); flor(m, p + n*.010, n, .024)
    p, n = L.f(0, .06); m.en('Corpino'); m.gema(p + n*.014, n, .024, .017, S[2], 'Piel', n=8); aro(m, p + n*.010, n, .025, .006, G1, n=14, n2=5)
    for sg, l in ((1, 'D'), (-1, 'I')):                                                                                # mangas de pétalos
        m.pieza('Manga' + l, (0, 0, 0)); H, D = E.pos['Brazo' + l], E.pos['Antebrazo' + l]; d = uni(D - H); s = uni(X*sg - d*(X[0]*sg*d[0])); n = cruz(d, s); H0 = H - d*.045
        for j, (t0, L_, w, ab, k) in enumerate(((.030, .185, .056, .45, 1), (.010, .150, .052, .62, 0), (-.010, .110, .044, .80, 0))):
            for i in range(7):
                a = 2*math.pi*(i + .5*(j % 2))/7; e = s*math.cos(a) + n*math.sin(a)
                if e @ uni(X*sg) < -.72: continue
                p = H0 + d*t0 + e*.088; petalo(m, spl([p, p + uni(d + e*ab)*L_*.5 + e*.014, p + uni(d + e*ab*.55)*L_], 6), [uni(e - d*.2)]*7, w, (lambda u, x: mz(PT[3], PT[1], min(1, u*1.3)) if u < .8 else PT[0]) if j < 2 else (lambda u, x: mz(VE[3], VE[1], u)), PT[2] if j < 2 else VE[0], comba=.22)
        W = E.pos['Mano' + l]; d2 = uni(W - D); s2 = uni(X*sg - d2*(X[0]*sg*d2[0])); n2 = cruz(d2, s2); m.pieza('Muneca' + l, (0, 0, 0))
        if sg < 0:                                                                                                     # la del arco: corteza
            m.loft([np.array([D + d2*u + (s2*math.cos(a) + n2*math.sin(a))*r for a in (2*math.pi*(i + .5)/12 for i in range(12))]) for u, r in ((.085, .084), (.100, .090), (.200, .080), (.215, .074))], lambda u, j, c, nn: mz(MA[3], MA[1], min(1, max(0, .45 + .4*nn[1] + .25*(j % 2)))), 'Cuero', (False, False), .05)
            for u in (.105, .150, .198): an = np.linspace(0, 2*math.pi, 21); m.tubo([D + d2*u + (s2*math.cos(a) + n2*math.sin(a))*(.093 - .11*(u - .105)) for a in an], [.0055]*21, VE[2], 'Tela', n=5, tapas=(False, False))
        P = [D + d2*(.035 + .22*t) + (s2*math.cos(7.5*t) + n2*math.sin(7.5*t))*(.084 - .016*t + (.012 if sg < 0 else 0)) for t in np.linspace(0, 1, 26)]; m.tubo(P, [.0065*(1 - .5*i/25) for i in range(26)], VE[2], 'Tela', n=5)          # una enredadera por el antebrazo
        for i in (3, 9, 15, 21): e = uni(P[i] - (D + d2*float((P[i] - D) @ d2))); hojita(m, P[i], uni(d2*.6*(1 if i % 2 else -1) + e*.7), uni(e + d2*.2), .062, .018)
    zampona(m, E)
    p, n = L.f(.5, .96); n = uni(V(0, .10, -1)); suelta(m, E, 'Lazo', p, 'Cadera'); lazo(m, p + n*.012 - Y*.02, n, Y, .92)
    for sg, l in ((1, 'D'), (-1, 'I')):
        m.pieza('Cinta' + l, (0, 0, 0)); a = p + n*.016 - Y*.035 + X*sg*.014; P = spl([a, a + V(sg*.050, -.060, -.050), a + V(sg*.105, -.170, -.140), a + V(sg*.135, -.290, -.180), a + V(sg*.150, -.400, -.180), a + V(sg*.140, -.500, -.180)], 18); E.__dict__.setdefault('cintas', {})[l] = P; cinta(m, P, [uni(V(sg*.25, .25, -1))]*19, lambda t: .022 + .014*min(1, t*2.2), raso(S, .46), .006, punta=.036)
    suelta(m, E, 'Llave', p + n*.030, 'Cadera'); llave(m, p + n*.038, n, Y, 1.02)
def zampona(m, E):
    """El carcaj: siete cañas de zampoña atadas con una cinta. Cada caña guarda una flecha; la más larga, la que no dispara."""
    m.pieza('Carcaj', (0, 0, 0)); T_ = lambda *x: E.mundo('Pecho', V(*x)); a, b = T_(.110, 1.020, -.270), T_(-.190, 1.420, -.265); d = uni(b - a); S_ = uni(cruz(d, Z)); N = cruz(S_, d); N = N if N[2] < 0 else -N; az = random.Random(3); q = lambda x, u, z=0.0: a + S_*x + d*u + N*(z + 1.6*x*x)
    for i in range(7):
        x = (i - 3)*.047; L_ = .500 - .034*i; r = .0265; u0 = -.060 + .018*i; m.loft([ovalo(q(x, u), S_, N, rr, rr, n=9, p=2, fase=.5) for u, rr in ((u0, r*.55), (u0 + .012, r), (u0 + L_*.45, r*.97), (u0 + L_ - .012, r*1.02), (u0 + L_, r*1.06))], lambda u, k, c, n, i=i: mz(MA[3], MA[0], min(1, max(0, .42 + .35*n[1] - .30*n[2] + .10*(i % 2)))), 'Cuero', (True, False), .04)
        m.loft([ovalo(q(x, u), S_, N, rr, rr, n=9, p=2, fase=.5) for u, rr in ((u0 + L_, r*.94), (u0 + L_ - .06, r*.86))], MA[3]*.45, 'Cuero', (False, True), hueco=True); [aro(m, q(x, u0 + z), d, r*1.05, .0050, G1 if z > .1 else MA[2], n=10, n2=4) for z in (.02, L_ - .008)]
        if i in (0, 1, 3, 4, 6):
            h = (.215, .165, .150, .180, .140)[(0, 1, 3, 4, 6).index(i)]; p0, p1 = q(x, u0 + L_ - .04), q(x, u0 + L_ + h); m.tubo([p0, p1], [.0062]*2, MA[1], 'Cuero', n=5); co = (G0, PT[1], VE[1], PT[2], VE[0])[(0, 1, 3, 4, 6).index(i)]; c2 = (G2, PT[3], VE[3], PT[4], VE[2])[(0, 1, 3, 4, 6).index(i)]
            for k in range(3): t = 2*math.pi*k/3 + i; e = S_*math.cos(t) + N*math.sin(t); pluma(m, spl([p1 - d*(.115 - .10*u) + e*.026*hh for u, hh in ((0, .3), (.35, 1.0), (.8, 1.0), (1.0, .55))], 6), [uni(cruz(d, e))]*7, .021, lambda u, x, co=co, c2=c2: mz(c2, co, u), G1, comba=.05, g=.005)
    for z in (.085, .30): cinta(m, [q(x, z, .036 + .012*(abs(x) < .15)) for x in np.linspace(-.172, .172, 13)], [N]*13, .017, raso(S, .5) if z > .2 else raso(VE, .5), .006)
    flor(m, q(-.02, .30, .062), N, .046); [hojita(m, q(-.02 + x, .30 + y, .050), S_*x*10 + d*y*8, N, .085, .024) for x, y in ((.05, .02), (-.05, -.02), (.02, -.05))]
def corola(m, E, pe):
    """PANTALONES. Una corola dada vuelta: tres vueltas de pétalos que se abren hacia arriba en la punta, y los sépalos verdes encima."""
    f = A.tronco(E); m.pieza('Falda', (0, 0, 0)); az = random.Random(9)
    for j, (n_, y, L_, w, sale, sube, cols) in enumerate(((11, .925, .370, .098, 1.05, .22, (PT[3], PT[1], PT[0])), (11, .935, .300, .090, 1.30, .26, (PT[4], PT[2], PT[0])), (10, .945, .170, .054, 1.10, .06, (VE[3], VE[1], VE[0])))):
        for i in range(n_):
            g = 360*(i + .5*(j % 2))/n_ + az.uniform(-2, 2); p, nn = f(g, y); D = uni(V(nn[0], 0, nn[2])); L2 = L_*az.uniform(.96, 1.05); q0 = p + nn*(.016 + .012*j); at = max(0, -D[2])
            P = spl([q0, q0 + (D*sale*.45 - Y*.60)*L2*.42, q0 + (D*sale*.62 - Y*.86)*L2*.78, q0 + (D*(sale*.78 + sube) - Y*(.96 - .10*at))*L2], 9); N = [uni(D*(.75 + .1*k) + Y*(.55 - .02*k)) for k in range(10)]
            if j < 2: petalo(m, P, N, w, lambda u, x, c=cols: mz(c[0], c[1], min(1, u*1.7)) if u < .72 else mz(c[1], c[2], (u - .72)*3), cols[1], comba=.24, g=.008)
            else: R.hoja(m, P, N, w, cols[0], cols[1], cols[2], comba=.22)
def cinto_arquera(m, E):
    m.pieza('Cenidor', (0, 0, 0)); K_ = R.ceñidor(m, E, .955, .022, .046, lambda u, v, c, n: mz(MA[3], MA[1], min(1, max(0, .5 + .4*n[1] + .1*n[2]))), mat='Cuero', borde=liso(VE, .55)); p, n = K_.f(.03, .5); flor(m, p + n*.012, n, .056); [hojita(m, p + n*.006, V(math.cos(t), math.sin(t), .25), n, .085, .024) for t in (.3, 2.6, 4.2, 5.3)]
def nido(m, E):
    """CASCO. Un ruiseñor le hizo el nido en el moño y ella no tuvo corazón para sacarlo: ramitas, hojas, florcitas, y él arriba. En la frente, la luna de las cazadoras."""
    import angora_hembra as H
    m.pieza('Nido', (0, 0, 0)); mo = E.mundo('Cabeza', H.MONO); az = random.Random(8)
    for i in range(13):                                                                                                # las ramitas trenzadas alrededor del moño
        a0 = 2*math.pi*i/13; r = .186 + az.uniform(-.008, .018); y0 = -.066 + az.uniform(-.018, .040); P = [mo + V(math.cos(a0 + t)*r*(1 + .06*math.sin(t*5 + i)), y0 + .030*math.sin(t*3 + i*2), math.sin(a0 + t)*r*(1 + .06*math.sin(t*5 + i))) for t in np.linspace(0, 1.5, 9)]; m.tubo(P, [.0085, .010, .010, .010, .009, .009, .008, .007, .003], lambda u, k, c, n, i=i: mz(MA[3], MA[i % 2 + 1], min(1, max(0, .5 + .5*n[1]))), 'Cuero', n=5, jit=.04)
    for i in range(15): a = 2*math.pi*(i + az.uniform(-.2, .2))/15; e = V(math.cos(a), 0, math.sin(a)); p = mo + e*.200 + Y*(-.070 + .03*(i % 2)); hojita(m, p, uni(e*.75 + Y*(.55 if i % 2 else -.10) + cruz(Y, e)*(.7 if i % 3 else -.7)), uni(e*.5 + Y), .110 - .018*(i % 3), .030, VE[3 if i % 2 else 2], VE[1 if i % 3 else 0])
    for a, r in ((1.15, .046), (1.85, .036), (2.6, .040), (.35, .034), (4.2, .040), (5.3, .034)): e = V(math.cos(a), .20, math.sin(a)); flor(m, mo + e*.218 - Y*.050, e, r)
    p, n = A.en_cara(m, 0, 50); m.en('Nido'); c = p + n*.085; S_, U_ = X, uni(Y - n*n[1]); P = [];                   # la luna, acostada: los cuernos hacia arriba
    lu = lambda t, r, dy: c + S_*math.sin(t)*r - U_*(math.cos(t)*r - dy); an = np.linspace(-1.95, 1.95, 17); m.loft([biselada(mz(lu(t, .074, .0), lu(t, .062, .022), .5), uni(lu(t, .074, .0) - lu(t, .062, .022)), n, max(.0015, float(np.linalg.norm(lu(t, .074, .0) - lu(t, .062, .022)))/2), .007, .4) for t in an], dorado(.15), 'Metal', jit=.01); bola(m, c + U_*.012 + n*.004, .013, C[0], 'Piel', n=9)
    base = [A.en_cara(m, a, 45 + 13*(a/60)**2) for a in np.linspace(-64, 64, 25)]; m.en('Nido'); m.tubo([p + n*.036 for p, n in base], [.0062]*25, VE[2], 'Tela', n=5); [hojita(m, base[i][0] + base[i][1]*.036, uni(Y*.75 + V(math.copysign(.5, base[i][0][0]), 0, .1)), uni(base[i][1] + Y*.2), .062, .018) for i in (3, 6, 9, 15, 18, 21)]
    c = mo + Y*.176 + V(.0, 0, .0); suelta(m, E, 'Ruisenor', c, 'Nido'); ruisenor(m, c, V(.35, 0, 1), 1.22)
RU = hx('#fff1d8', '#e0733a', '#b9713c', '#955226', '#74401f', '#b04a22')                                             # el ruiseñor: garganta, cola, lomo
def ruisenor(m, c, d, k=1.0):
    """El ruiseñor: pardo dorado, el pecho de crema y la cola parada. c: entre las patas."""
    d = uni(V(d[0], 0, d[2])); s = cruz(Y, d); q = lambda x, y, z: c + (s*x + Y*y + d*z)*k; pa = lambda y, n: RU[0] if float(n @ d)*.8 - n[1]*.45 > .10 else mz(RU[4], RU[2], min(1, max(0, .5 + .5*n[1])))
    m.loft([ovalo(q(0, y, z), s, uni(Y*.75 - d*.66), a*k, b*k, n=11, p=2.1, fase=.5) for y, z, a, b in ((.030, -.062, .014, .014), (.040, -.040, .036, .034), (.058, -.006, .050, .048), (.084, .024, .046, .044), (.108, .040, .034, .034), (.124, .046, .018, .018))], lambda u, j, cc, n: pa(0, n), 'Pelo', jit=.03); h = q(0, .132, .050); bola(m, h, (.035*k, .033*k, .036*k), lambda u, j, cc, n: pa(0, n), 'Pelo', n=11, eje=Y)
    for sg in (1, -1):
        b = h + (s*sg*.027 + d*.018 + Y*.007)*k; bola(m, b, .0085*k, U2, 'Pelo', n=8); bola(m, b + (s*sg*.005 + d*.004 + Y*.004)*k, .0028*k, V(1, 1, 1), 'Brillo', n=5); p = q(sg*.042, .080, .010); [pluma(m, spl([p + (Y*.010*i)*k, p + (s*sg*.016 - Y*.018 - d*.045)*k, p + (s*sg*.004 - Y*(.026 - .010*i) - d*(.100 - .014*i))*k], 5), [uni(s*sg + Y*.25)]*6, .021*k, lambda u, x, i=i: mz(RU[3], RU[4], u) if i < 2 else RU[2], RU[2], comba=.2, g=.005) for i in range(3)]
        m.tubo([q(sg*.014, .034, -.004), q(sg*.015, .012, .002), q(sg*.016, .002, .012)], [.0040*k, .0032*k, .0028*k], RU[1], 'Piel', n=5)
    for i in range(5): t = (i - 2)*.16; p = q(0, .040, -.050); D = uni(Y*.72 - d*.75 + s*t); pluma(m, spl([p, p + D*.055*k, p + D*.120*k], 5), [uni(Y*.6 + d*.75)]*6, .017*k, lambda u, x: mz(RU[1], RU[5], u), RU[1], comba=.1, g=.005)
    for dy, tilt in ((.004, .22), (-.006, -.20)): m.mechon(h + d*.030*k + Y*dy*k, uni(d + Y*tilt), .030*k, .0095*k, .0062*k, G2, G1, arriba=Y*(1 if dy > 0 else -1), quilla=.8, mat='Piel', perfil=((0, 1), (.5, .62), (1, 0)), jit_p=0)          # el pico abierto: está cantando
def arpa(m, G, E):
    """ARMA. Un arco que también es arpa: madera clara con las puntas en voluta y, en cada pala, un marco con cinco cuerdas de oro. Se dobla con los mismos huesos que el de él."""
    G_, a, f, n = G._ejes_arma(); q = lambda u, x=0.0, z=0.0: G_ + a*u + f*x + n*z; m.pieza('Arco', G_, 'Mandoble'); J0, J1 = G.J0, G.J1; made = lambda u, k, c, nn: mz(MA[3], MA[0], min(1, max(0, .42 + .35*nn[1] + .3*nn[2])))
    for sg, L in ((1, 'A'), (-1, 'B')):
        P = spl([q(sg*u, x) for u, x in G.PALA], 26); h0 = m.pieza(f'Pala{L}0', P[J0], 'Arco'); h1 = m.pieza(f'Pala{L}1', P[J1], h0); m.pieza(f'Cuerda{L}', q(sg*G.PUNTAS[0], G.PUNTAS[1]), h1); r = [float(np.interp(i/26, (0, .12, .40, .75, 1), (.030, .036, .030, .020, .010))) for i in range(27)]
        m.pieza(f'PalaT{L}', (0, 0, 0)); m.tubo(P, r, made, 'Cuero', n=8, jit=.03, aplana=.8, arriba=n); ar = G.cKDTree(np.array(P))
        def w(X_, ar=ar, h0=h0, h1=h1): i = ar.query(X_)[1].astype(float); x, y = G.sm((i - J0 + 2)/4), G.sm((i - J1 + 2.5)/5); return ['Arco', h0, h1], np.stack([1 - x, x*(1 - y), x*y], 1)
        G.blanda(m, f'PalaT{L}', w); m.en(h1); e = P[-1]; d = uni(P[-1] - P[-3])                                          # la voluta
        V_ = [e + f*(-.052 + (.052 - .0052*i*.75)*math.cos(i*.42)) + a*sg*((.052 - .0052*i*.75)*math.sin(i*.42)) for i in range(13)]; m.tubo(V_, [.0125*(1 - .045*i) for i in range(13)], made, 'Cuero', n=7, jit=.03, arriba=n); bola(m, V_[-1], .017, G1, 'Metal', n=8); aro(m, P[-2], d, .017, .0055, G1, n=9, n2=4)
        m.en(h0); j0, j1 = J0 + 1, J1 + 1; A_, B_ = P[j0], P[j1]                                                            # el marco del arpa: una vara curva por dentro de la pala
        M_ = spl([A_, mz(A_, B_, .22) - f*.075, mz(A_, B_, .55) - f*.115, mz(A_, B_, .85) - f*.070, B_], 20); m.tubo(M_, [.012 + .004*math.sin(math.pi*i/20) for i in range(21)], made, 'Cuero', n=7, jit=.03, arriba=n)
        for i in range(5): t = .20 + .15*i; k = int(round(j0 + (j1 - j0)*(t + .10))); m.tubo([M_[int(round(t*20))], P[min(26, k)]], [.0030]*2, G0, 'Metal', n=4, jit=0); m.gema(P[min(26, k)] + n*.022, n, .0085, .006, G1, 'Metal', n=5)
        for t, k_ in ((.14, 1), (.55, -1), (.92, 1)): j = int(t*26); m.en('Arco' if j < J0 else h0 if j < J1 else h1); p = P[j]; [hojita(m, p, uni(f*.7 + a*sg*.5*s_ + n*.4*k_), uni(cruz(uni(f*.7 + a*sg*.5*s_ + n*.4*k_), n)), .080, .023) for s_ in (1, -1)]; flor(m, p + n*.026*k_, n*k_, .034)
        m.en(f'Cuerda{L}'); m.tubo([q(sg*G.PUNTAS[0], G.PUNTAS[1]), q(G.ALTO_N, G.PUNTAS[1])], [.0040]*2, PT[0], 'Tela', n=5, jit=0)
    m.en('Arco'); [aro(m, q(-.075 + .0165*i), a, .0375, .0095, S[1] if i % 2 else S[2], 'Tela', n=10, n2=5, arriba=f) for i in range(10)]; [aro(m, q(u), a, .040, .0085, dorado(), n=12, n2=5, arriba=f) for u in (-.098, .098)]; m.gema(q(.0, .034), f, .020, .012, S[2], 'Piel', n=6)
    b = q(-.835, -.070); m.pieza('Raices', b, 'Arco', .002); az = random.Random(4)                                       # parado en el suelo echa raíces, como el de él
    for i in range(7): t = 2*math.pi*(i + .3)/7; d = f*math.cos(t) + n*math.sin(t); s_ = cruz(a, d); L_ = az.uniform(.10, .165); w_ = az.uniform(-.04, .04); m.tubo(spl([b + a*.055 + d*.004, b + a*.030 + d*.030, b + a*.010 + d*L_*.55 + s_*w_, b - a*.004 + d*L_ + s_*w_*.4], 7), [.0125*(1 - .80*(j/7)**1.2) for j in range(8)], made, 'Cuero', n=6, jit=.05)
    N0, d0 = q(G.ALTO_N, G.PUNTAS[1]), uni(q(*G.PASA) - q(G.ALTO_N, G.PUNTAS[1])); m.pieza('Flecha', N0, 'Arco'); flecha(m, N0, d0, .92, n); m.pieza('FlechaL', N0, 'Flecha', .002); G.punta_luz(m, N0, d0, n)
def flecha(m, p, d, L_, up):
    """La flecha: plumas rosadas y, de punta, un pimpollo de acero."""
    d = uni(d); up = uni(up - d*np.dot(up, d)); s = cruz(d, up); m.tubo([p - d*.01, p + d*L_*.96], [.0072, .0066], MA[0], 'Cuero', n=6); m.tubo([p - d*.014, p + d*.012], [.010, .009], G1, 'Metal', n=6)
    for k in range(3): t = 2*math.pi*k/3 + .5; e = up*math.cos(t) + s*math.sin(t); pluma(m, spl([p + d*(.035 + .15*u) + e*.026*h for u, h in ((1, .30), (.6, .9), (.25, 1.0), (0, .8))], 6), [uni(cruz(d, e))]*7, .021, lambda u, x: mz(PT[3], PT[0], u), G1, comba=.05, g=.005)
    c = p + d*L_; m.loft([ovalo(c + d*u, up, s, r, r*.42, n=6, p=2) for u, r in ((-.030, .010), (-.012, .034), (.012, .026), (.085, .001))], tinta(G2, G0, .5), 'Metal', jit=0)


# ------------------------------------------------------------------------------ coserla
def tela_falda(E, pe): return falda(E, pe, .950, .430, .340, nc=72, nf=13, pl=12, A=.020, k0=.024, fase=.5)
def vestir_cleriga(m, G):
    Ta = G.Taller(m, 'clerigo'); q, E = Ta.q, Ta.E; q.puentes = tuple(f'Lazada{l}{i}' for l in 'DI' for i in range(3)); pe = Peine(G.capas(False)); fal = tela_falda(E, pe)
    def pantalones(): tutu_largo(q, E, pe, fal); G.blanda(q, 'Falda', G.w_falda); cinto_cleriga(q, E); G.blanda(q, 'Cenidor', G.w_tronco); G.cuelga_sueltas(q, E, {'Cenidor': 'Cadera'})
    def armadura():
        armadura_cleriga(q, E, pe); G.blanda(q, 'Corpino', G.w_tronco); gargantilla(q, E, 'clerigo'); G.rigida(q, 'Gargantilla', 'Cuello')
        for l in 'DI': G.rigida(q, 'Manga' + l, 'Brazo' + l); G.rigida(q, 'Muneca' + l, 'Antebrazo' + l); w = G.cadena(q, 'Lazada' + l, E.cintas[l], (3, 8, 13), 'Torso'); G.blanda(q, 'Cinta' + l, w)
        G.cuelga_sueltas(q, E, {})
    def casco(): tiara(q, E); G.rigida(q, 'Tiara', 'Cabeza'); G.cuelga_sueltas(q, E, {'Tiara': 'Cabeza'})
    def zap():
        for l in 'DI': zapatilla(q, E, l, raso(S, .52), raso(S, .60)); cintas_pierna(q, E, l, raso(S, .50)); G.blanda(q, 'Zapato' + l, G.w_pie(l))
    def arma(): G_, a, f, _ = G._ejes_arma(); carrusel(q, G_, a, f, 1.05, -.965, E); G.rigida(q, 'Mandoble', 'ManoI', G_); G.cuelga_sueltas(q, E, {})
    Ta.viste('pantalones', pantalones); Ta.viste('armadura', armadura); Ta.viste('zapatos', zap); Ta.viste('casco', casco); Ta.viste('arma', arma); Ta.entrega()

def zapatos_de(q, E, G, cols):
    for l in 'DI': zapatilla(q, E, l, *cols[l][:2]); cintas_pierna(q, E, l, cols[l][2]); G.blanda(q, 'Zapato' + l, G.w_pie(l))
def cintas_de(q, E, G, madre='Torso'):
    for l in 'DI': w = G.cadena(q, 'Lazada' + l, E.cintas[l], (3, 8, 13), madre); G.blanda(q, 'Cinta' + l, w)
PUENTES = tuple(f'Lazada{l}{i}' for l in 'DI' for i in range(3))
def vestir_maga(m, G):
    Ta = G.Taller(m, 'mago'); q, E = Ta.q, Ta.E; q.puentes = PUENTES; pe = Peine(G.capas(False))
    def pantalones(): tutu_plato(q, E, pe); G.rigida(q, 'Falda', 'Cadera'); cinto_maga(q, E); G.blanda(q, 'Cenidor', G.w_tronco); G.cuelga_sueltas(q, E, {'Cenidor': 'Cadera'})
    def armadura():
        corpino_maga(q, E, pe); G.blanda(q, 'Corpino', G.w_tronco); cintas_de(q, E, G); gargantilla(q, E, 'mago'); G.rigida(q, 'Gargantilla', 'Cuello')
        for l in 'DI': G.blanda(q, 'Manga' + l, w_brazo(q, l, G))
        G.cuelga_sueltas(q, E, {})
    def casco(): sombrerito(q, E); G.rigida(q, 'Sombrero', 'Mono'); G.cuelga_sueltas(q, E, {'Sombrero': 'Mono'})
    def arma(): G_, a, f, _ = G._ejes_arma(); clave(q, G_, a, f, 1.05, -.965, E); G.rigida(q, 'Mandoble', 'ManoI', G_); G.cuelga_sueltas(q, E, {})
    f_, h_2 = raso(FU[1:], .50), raso(HI, .46); Ta.viste('pantalones', pantalones); Ta.viste('armadura', armadura); Ta.viste('zapatos', lambda: zapatos_de(q, E, G, dict(D=(f_, raso(FU, .60), raso(FU, .45)), I=(h_2, raso(HI, .60), raso(HI, .40))))); Ta.viste('casco', casco); Ta.viste('arma', arma); Ta.entrega()
def w_brazo(m, l, G):
    """El ala: del hombro al codo va con el brazo; de ahí a la muñeca, con el antebrazo."""
    H, D, W = (np.asarray(m.piezas[n + l]['pivote'], float) for n in ('Brazo', 'Antebrazo', 'Mano'))
    def f(P): a, b = uni(D - H), uni(W - D); La, Lb = np.linalg.norm(D - H), np.linalg.norm(W - D); t = ((P - H) @ a)/La; k = G.sm((t - .80)/.40); return ['Brazo' + l, 'Antebrazo' + l], np.stack([1 - k, k], 1)
    return f
def vestir_arquera(m, G):
    Ta = G.Taller(m, 'arquero'); q, E = Ta.q, Ta.E; q.puentes = PUENTES; pe = Peine(G.capas(False))
    def pantalones(): corola(q, E, pe); G.blanda(q, 'Falda', G.w_falda); cinto_arquera(q, E); G.blanda(q, 'Cenidor', G.w_tronco); G.cuelga_sueltas(q, E, {'Cenidor': 'Cadera'})
    def armadura():
        corpino_arquera(q, E, pe); G.blanda(q, 'Corpino', G.w_tronco); cintas_de(q, E, G, 'Cadera'); gargantilla(q, E, 'arquero'); G.rigida(q, 'Gargantilla', 'Cuello'); G.rigida(q, 'Carcaj', 'Torso', V(-.05, 1.20, -.27))
        for l in 'DI': G.rigida(q, 'Manga' + l, 'Brazo' + l); G.rigida(q, 'Muneca' + l, 'Antebrazo' + l)
        G.cuelga_sueltas(q, E, {})
    def casco(): nido(q, E); G.rigida(q, 'Nido', 'Mono'); G.cuelga_sueltas(q, E, {'Nido': 'Mono'})
    c = (raso(PT, .46), raso(PT, .56), raso(VE, .50)); Ta.viste('pantalones', pantalones); Ta.viste('armadura', armadura); Ta.viste('zapatos', lambda: zapatos_de(q, E, G, dict(D=c, I=c))); Ta.viste('casco', casco); Ta.viste('arma', lambda: arpa(q, G, E)); Ta.entrega()

SOLAS = ('Corpino', 'Gargantilla', 'Falda', 'Cenidor', 'MangaD', 'MangaI', 'MunecaD', 'MunecaI', 'CintaD', 'CintaI', 'ZapatoD', 'ZapatoI', 'Tiara', 'Sombrero', 'Nido')
def vestir(m, G):
    G.SOLAS = SOLAS; E = G.Reposo(m); pe = Peine(G.capas(False)); G.campo_falda(m, tela_falda(E, pe))
    vestir_cleriga(m, G); vestir_maga(m, G); vestir_arquera(m, G)
