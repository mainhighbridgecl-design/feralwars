"""Mapache Chatarrero (Pueblo Tejado, Nv 12), rehecho desde cero como personaje con el motor de la Ardilla bellotera.

Quién es: un juntador de cachureos que hurga en la basura de los gatos del pueblo. Cree que todo lo que brilla es un tesoro y que
todo lo que encuentra es suyo. Lo que lleva encima lo cuenta: casco de lata de conserva abollada con una cuchara de antena (ahí
vive una mosca), su chapita dorada con carita que es su tesoro, bandolera con chapitas de munición, honda, bolso, bufanda de trapo
y una cola anillada que usa de bodega. En la espalda lleva el cartel del Ratón ladrón: su rival, el único que le roba a él.

Se arma con las mismas piezas que la ardilla (los clips de ardilla_clips.py le sirven), pero con su propio pelaje, antifaz, cola
anillada y más baja, orejas redondas, más gordo y con sus propios cachureos.

Uso: python3 herramientas/mapache.py [salida.glb] [Clip1,Clip2]   (por defecto arte3d/pruebas/mapache/Mapache_chatarrero.glb)
"""
import inspect, math, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from prismas import *
import ardilla as A

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
X, Y, Z = V(1, 0, 0), V(0, 1, 0), V(0, 0, 1); TAU = 2*math.pi

# ------------------------------------------------------------------------------ paleta (gris mapache, blanco, antifaz negro, lata, oro de chapita)
PAL = dict(R=('#d8d4cd', '#b9b3aa', '#968f87', '#736d67', '#4e4945', '#2e2a28'), C=('#fbf9f3', '#ece8df', '#d2ccc0'), G=('#3b3533', '#252120', '#151312'),
           N=('#ffe27e', '#e8b53a', '#b07e1c', '#6e4a10'), I=('#ffe9a0', '#f7b938', '#c4711a', '#3c1d08'), H=('#86d8ca', '#43a99b', '#24786d', '#134b45'))
for k, cs in PAL.items():
    for i, c in enumerate(cs): setattr(A, f'{k}{i}', rgb(c))
A.NARIZ = rgb('#141011')
LATA0, LATA1, LATA2, LATA3 = (rgb(c) for c in ('#e9eef2', '#b9c3cc', '#86919c', '#525b66'))
ROJO, ROJO2, CREMA = rgb('#e8483c'), rgb('#a3202b'), rgb('#fff1cf')
MOSCA0, MOSCA1, ALA = rgb('#3f6b52'), rgb('#18291f'), rgb('#cfe5f2')
NEGRO_ = rgb('#1a1616')

# más gordo y bajito de cadera: el que come de la basura
A.CADERA = [(y, w*1.13, f*1.12, b*1.10, z) for y, w, f, b, z in A.CADERA]
A.PECHO = [(y, w*1.07, f*1.06, b*1.06, z) for y, w, f, b, z in A.PECHO]
# cola: más baja que la de la ardilla, se va hacia atrás y sube recién al final; pelo más corto y denso
A.COLA = [V(0, .204, -.118), V(0, .190, -.232), V(0, .224, -.352), V(0, .304, -.448), V(0, .420, -.500), V(0, .556, -.508), V(0, .680, -.482), V(0, .778, -.468), V(0, .842, -.522)]
A.GRUESO = [.058, .094, .124, .140, .146, .142, .126, .094, .046]
A.PELO = [.100, .160, .205, .228, .236, .228, .196, .146, .100]

_parchar_pendiente = [(A.cola, [
    ("color_cola((i + u)/n, abs(nn[0]), max(0, float(np.dot(nn, eN))))", "color_cola((i + u)/n, abs(nn[0]), max(0, float(np.dot(nn, eN))), i)"),
    ("color_cola(k2*.92, lado, lom), mz(color_cola(min(1, k2 + .16), lado, lom*.6), R0, .30 + .35*lado*k2)", "color_cola(k2, lado, lom, i), mz(color_cola(k2, lado, lom*.6, i), R0 if i % 2 == 0 else G0, .20 + .25*lado*k2)"),
    ("C1, C0, arriba=o, dobla=-o*.26", "G1, G0, arriba=o, dobla=-o*.26"), ("C1, C0, arriba=N, perfil=PLUMA", "G1, G0, arriba=N, perfil=PLUMA")])]


def color_cola(k, lado, lomo, i=None):
    """Anillos: un tramo gris y uno negro; la punta negra entera."""
    i = int(k*8) if i is None else i
    if i >= 7: return mz(A.G1, A.G0, .3*lado)
    oscuro = i % 2 == 1
    c = mz(A.G1, A.G0, .5*lado) if oscuro else mz(mz(A.R3, A.R2, .5), A.R1, .55*lado)
    return mz(c, A.R4 if not oscuro else A.G2, .35*lomo*(1 - k))
A.color_cola = color_cola


def color_cabeza(u, k, c, n):
    """Antifaz negro de bandido, cejas y hocico blancos y una raya oscura que baja por la frente."""
    x, y, z = abs(c[0]), c[1] - A.HC[1], c[2] - A.HC[2]
    if z > .04 and x < .026 + .02*max(0, y - .05) and y > -.030: return mz(A.R4, A.R5, .4)          # raya de la frente
    bajo = -.050 - .040*min(1, max(0, (x - .07)/.08))          # el antifaz cae hacia los cachetes
    if z > -.035 and x > .024 and bajo < y < .046 + .012*min(1, x/.12): return mz(A.G1, A.G0, .25 + .25*max(0, n[1]))
    if z > .02 and x > .020 and .046 < y < .086: return mz(A.C0, A.C1, .3)          # cejas blancas
    if y < -.062: return mz(A.C1, A.C0, .5) if z > -.02 else mz(A.R2, A.C2, .35)
    if n[1] > .55: return mz(A.R2, A.R1, .45)
    return mz(A.R3, A.R1, min(1, max(0, .40 + .5*n[1] + 1.0*z)))
A.color_cabeza = color_cabeza


def _parchar(fn, cambios):
    """Rehace una función de ardilla.py con su código cambiado (para no copiar 30 líneas por un detalle)."""
    s = inspect.getsource(fn)
    for a, b in cambios:
        assert a in s, f'no está en {fn.__name__}: {a[:60]}'; s = s.replace(a, b)
    exec(compile(s, A.__file__, 'exec'), A.__dict__)


for _f, _c in _parchar_pendiente: _parchar(_f, _c)

# cabeza: sin las paletas de roedor; dos colmillitos y un hocico más largo y fino
_parchar(A.cabeza, [
    ("(.214, -.056, .056, .044, .036), (.230, -.056, .030, .027, .022))", "(.214, -.056, .060, .046, .038), (.240, -.058, .040, .034, .028), (.258, -.058, .020, .018, .016))"),
    ("m.gema(HC + V(0, -.026, .228)", "m.gema(HC + V(0, -.040, .252)"), ("m.gema(HC + V(.006, -.020, .2395)", "m.gema(HC + V(.006, -.032, .2640)"),
    ("m.caja(HC + V(.0118, -.0965, .2070)", "[m.gema(HC + V(s_*.020, -.0950, .1960), uni(V(0, -1, .25)), .0062, .0120, DIENTE, 'Pelo', n=5) for s_ in (1, -1)]; 0 and m.caja(HC + V(.0118, -.0965, .2070)"),
    ("m.loft([q(-.0046), q(.0046)], DIENTE, jit=.02)", "pass"),
])


def orejas(m):
    """Orejas redondas y anchas, grises con borde blanco y adentro oscuro; la izquierda con un tajo de pelea callejera."""
    for l, s in (('D', 1), ('I', -1)):
        b = A.HC + V(s*.150, .112, -.034); d = uni(V(s*.50, 1, -.12)); S, N = marco(d, V(s*.35, 0, 1)); m.pieza('Oreja' + l, b, 'Cabeza')
        F = ((-.030, .042, .022, 0), (.012, .060, .024, 0), (.046, .058, .020, 0), (.072, .044, .015, 0), (.090, .022, .010, 0), (.098, .006, .006, 0))
        if s < 0: F = F[:3] + ((.060, .036, .017, -.012),) + F[3:]
        borde = lambda u, k, c, n: mz(A.R2, A.R3, u*.6) if u < .62 else mz(A.C1, A.C0, .5)
        m.loft([ovalo(b + d*y - N*.006 + S*s*cx, S, N, w, g*.45, g, n=10, p=2.2) for y, w, g, cx in F], borde)
        m.loft([ovalo(b + d*y + N*(.0045 + .003*(y > .01)) + S*s*cx, S, N, w*.60, .0040, .010, n=8, p=2.2) for y, w, g, cx in F[:-2]], [A.G1, A.G2], jit=.02)
        for i in range(5): g = (i - 2)/2; m.mechon(b + d*(.078 - .012*abs(g)) + S*g*.040 + N*.004, uni(d*.6 + S*g*.7 - N*.3), .020, .016, .008, A.C1, A.C0, arriba=N, perfil=A.CORTO)          # flequito blanco del borde
        for i in range(3): m.mechon(b + d*(.006 + .016*i) + S*(-s)*.012*(i - 1) + N*.012, uni(d*.7 + N*.6 + S*(i - 1)*.3), .048, .016, .010, A.C2, A.C1, arriba=N, perfil=A.CORTO)
A.orejas = orejas


def gorro(m):
    """Casco de lata de conserva abollada: costillas, etiqueta roja rota, anilla de abrir en la tapa y una cuchara de antena."""
    e = uni(V(-.16, 1, -.08)); c = A.HC + V(-.008, .112, -.014); m.pieza('Gorro', c, 'Cabeza'); S, N = marco(e, Z); m.casco = dict(c=c, e=e, S=S, N=N)
    R = .124; rota = lambda g: -.55 < ((g + 2.2) % TAU) - math.pi < .40          # dónde se rompió la etiqueta
    def anillo(y, r, n=28):
        P = []
        for i in range(n):
            g = TAU*i/n; ab = 1 - .16*max(0, math.cos(g - 2.5))**6*min(1, max(0, (y - .02)/.05))          # la abolladura
            P.append(c + e*y + (S*math.cos(g) + N*math.sin(g))*r*ab)
        return np.array(P)
    def pinta(u, k, x, n):
        g = math.atan2(float(np.dot(x - c, N)), float(np.dot(x - c, S))); y = float(np.dot(x - c, e))
        if .018 < y < .086 and not rota(g): return CREMA if .044 < y < .058 else (ROJO if int((g + 4)*3) % 5 else ROJO2)
        return mz(LATA2, LATA0, max(0, float(np.dot(n, uni(V(-.4, .7, .6))))))
    Y_ = [(-.016, R*.96), (-.010, R*1.02), (-.004, R)] + [(y, R*(1.0 if i % 2 else .975)) for i, y in enumerate(np.linspace(.004, .104, 13))] + [(.110, R*1.02), (.116, R*.98)]
    m.loft([anillo(y, r) for y, r in Y_], pinta, 'Nuez', tapas=(False, False), jit=.02)
    m.loft([anillo(y, r) for y, r in ((.104, R*.95), (.112, R*.95), (.114, R*.78), (.111, R*.70), (.111, R*.30))], lambda u, k, x, n: mz(LATA1, LATA0, .5), 'Nuez', tapas=(True, True), jit=.01)          # tapa con su borde
    m.loft([anillo(y, r) for y, r in ((-.016, R*.955), (-.010, R*.93), (.004, R*.92), (.100, R*.92))], LATA3, tapas=(False, True), jit=0, hueco=True)          # adentro, oscuro
    t = c + e*.113 + N*.040 + S*.020; m.tubo([t + (S*math.cos(a)*.030 + N*math.sin(a)*.020) + e*.004 for a in np.linspace(0, TAU, 12)], [.0050]*12, LATA1, 'Nuez', n=4, tapas=(False, False))          # anilla
    m.gema(t - N*.026, e, .010, .003, LATA2, 'Nuez', n=6)
    for g, L in ((.6, .052), (2.0, .046), (3.9, .058)): q = c + e*(.030 + .02*math.sin(g)) + (S*math.cos(g) + N*math.sin(g))*R*.99; m.mechon(q, uni(e*-.2 + (S*math.cos(g) + N*math.sin(g))), L*.5, .014, .003, ROJO, ROJO2, arriba=e, dobla=e*-.3)          # jirones de etiqueta
    for s in (1, -1):          # barbiquejo de cordel
        Q = [q for q in m.pegar(['Cabeza', 'Cachete' + ('D' if s > 0 else 'I')], [A.HC + V(s*x, y, z) for x, y, z in ((.40, .100, .010), (.40, .040, .012), (.40, -.030, .012), (.40, -.095, .020))], [V(-s, 0, 0)]*4, .6) if q is not None]
        Q += [q for q in m.pegar(['Cabeza'], [A.HC + V(s*x, -.5, .040) for x in (.10, .05, 0)], [Y]*3, .6) if q is not None]; m.en('Gorro'); A.cinta(m, [(p + n*.004, n) for p, n in Q], .0065, .005, [A.L1, A.HILO])
    p = c + e*.060 - S*.118 + N*.020; m.pieza('Pluma', p, 'Gorro'); d = uni(V(-.18, .96, -.12)); g = V(-.30, -.10, -.30)          # cuchara: el mango metido en la lata
    eje = [p + (d*u + g*u*u)*.240 for u in (0, .3, .6, .85, 1.0)]; m.tubo(eje, [.0070, .0062, .0056, .0056, .0060], [LATA2, LATA1, LATA0], 'Nuez', n=5, jit=0)
    q = p + (d + g)*.240 - uni(d + 2*g)*.004; dc = uni(d + 2*g); s_, n_ = marco(dc, V(.2, 0, 1))
    m.loft([ovalo(q + dc*y, s_, n_, w, w*.45, w*.12, n=10, p=2.1) for y, w in ((-.004, .006), (.010, .022), (.030, .030), (.050, .026), (.064, .012))], [LATA1, LATA0, LATA0], 'Nuez', jit=0)
A.gorro = gorro


def mariquita(m):
    """Una mosca verde que vive en la lata: ojos rojos enormes y alas que zumban (las piezas se llaman como las de la mariquita)."""
    h = m.casco; o = uni(h['N']*.86 - h['S']*.50 + h['e']*.52); c = m.pegar(['Gorro'], [h['c'] + h['e']*.050 + o*.4], [-o], .6)[0]; p, n = c; n = uni(n + o)
    f = uni(V(.35, -.25, 1)); f = uni(f - n*np.dot(f, n)); S = np.cross(n, f); b = p + n*.006; m.bicho = dict(n=n, f=f)
    m.pieza('Mariquita', b, 'Gorro')
    m.loft([ovalo(b + f*z + n*.008, S, n, w, a, a, n=8, p=2.1) for z, w, a in ((-.040, .004, .004), (-.030, .012, .010), (-.014, .015, .013), (.002, .013, .012), (.012, .011, .011))], lambda u, k, x, nn: mz(MOSCA1, MOSCA0, max(0, float(np.dot(nn, n)))*.9), 'Nuez', jit=.03)
    for s in (1, -1):
        m.gema(b + f*.019 + S*s*.0095 + n*.012, uni(f + S*s*.9 + n*.3), .0090, .0075, rgb('#c2201c'), 'Nuez', n=7); m.gema(b + f*.022 + S*s*.0115 + n*.016, uni(f + S*s + n), .0026, .0010, CREMA, 'Brillo', n=5)
        for z in (-.006, .002, .010): m.tubo([b + f*z + S*s*.010 + n*.004, b + f*z + S*s*.020 - n*.002, b + f*(z + .004) + S*s*.026 - n*.010], [.0012, .0011, .0009], MOSCA1, n=3, jit=0)          # patitas
        m.pieza('Elitro' + ('D' if s > 0 else 'I'), b - f*.004 + n*.018 + S*s*.004, 'Mariquita'); q0 = b - f*.004 + n*.019 + S*s*.004
        m.loft([np.array([q0 + S*s*w - f*z + n*.0006*k for k, w in ((-1, -.002), (1, -.002), (1, .009), (-1, .009))]) for z, w in ((0, 0), (.012, .0), (.030, 0), (.044, 0))], [ALA, mz(ALA, CREMA, .4)], 'Brillo', jit=0, jit_p=0)
        m.loft([np.array([q0 + S*s*(.004 + w) - f*z + n*.0008*k for k, w in ((-1, -.006*f_), (1, -.006*f_), (1, .010*f_), (-1, .010*f_))]) for z, f_ in ((0, .2), (.010, .9), (.026, 1.0), (.040, .7), (.046, .1))], ALA, 'Nuez', jit=0, jit_p=0)
A.mariquita = mariquita


def _chapa(m, c, eje, r, alto, arriba, col_cara, col_falda, dientes=21, mat='Nuez'):
    """Chapa de botella: tapa redonda con la falda ondulada. eje = hacia dónde mira la tapa."""
    S, N = marco(eje, arriba); n = dientes*2
    def anillo(z, rr, ond=0.0): return np.array([c + eje*z + (S*math.cos(TAU*i/n) + N*math.sin(TAU*i/n))*rr*(1 + ond*(1 if i % 2 else -1)) for i in range(n)])
    m.loft([anillo(-alto*.5, r*.86, .05), anillo(-alto*.46, r*1.02, .07), anillo(-alto*.05, r*1.03, .07), anillo(alto*.30, r*1.0, .04), anillo(alto*.48, r*.93), anillo(alto*.52, r*.70), anillo(alto*.56, r*.04)],
           lambda u, k, x, nn: col_cara if u > .66 else col_falda, mat, jit=0, jit_p=0)
    m.loft([anillo(-alto*.5, r*.86, .05), anillo(-alto*.44, r*.70)], A.N3, mat, tapas=(False, True), jit=0, jit_p=0)


def bellota(m, c, k=1.0):
    """Su tesoro: una chapa dorada gigante a la que le rayó una carita con un clavo."""
    e = uni(V(.06, 1, .04)); S, N = marco(e, Z); m.pieza('Bellota', c, 'Ardilla')
    cara_col = lambda u, q, x, n: mz(mz(A.N2, A.N1, .6), A.N0, max(0, float(np.dot(n, uni(V(-.4, .6, .65)))))**2*.8)
    S2, N2 = marco(N, e); n_ = 21*2
    def anillo(z, rr, ond=0.0): return np.array([c + N*z*k + (S2*math.cos(TAU*i/n_) + N2*math.sin(TAU*i/n_))*rr*k*(1 + ond*(1 if i % 2 else -1)) for i in range(n_)])
    m.loft([anillo(-.026, .074, .03), anillo(-.022, .086, .045), anillo(.000, .088, .045), anillo(.014, .086, .02), anillo(.024, .080), anillo(.029, .066), anillo(.033, .030), anillo(.034, .002)],
           lambda u, q, x, n: cara_col(u, q, x, n) if u > .5 else mz(A.N2, A.N1, .5 + .5*(q % 2)), 'Nuez', jit=0, jit_p=0)
    m.loft([anillo(-.026, .074, .03), anillo(-.020, .060)], A.N3, 'Nuez', tapas=(False, True), jit=0, jit_p=0)
    m.tubo([c + N*.0285*k + (S2*math.cos(a) + N2*math.sin(a))*.072*k for a in np.linspace(0, TAU, 25)], [.0040*k]*25, A.N0, 'Nuez', n=4, tapas=(False, False))          # el borde que brilla
    cara = lambda x, y: m.pegar(['Bellota'], [c + S*x*k + e*y*k + N*.3], [-N], .5)[0]
    boton = lambda x, y, r, h, col, ap=1.0, mat='Pelo', n=8, dz=.0004: (lambda q: m.gema(q[0] + q[1]*dz, q[1], r*k, h, col, mat, n=n, h2=.003, arriba=e, aplana=ap))(cara(x, y))
    raya = lambda P, g=.0036: m.trazo([cara(x, y) for x, y in P], g*k, .0030, A.OJO, 'Pelo', perfil=lambda u: 1.0)
    Q = [(-.024, .004), (.024, .004)]
    m.pieza('CaraA', c + N*.060*k, 'Bellota')          # contenta
    for x, y in Q: boton(x, y, .0098, .0020, A.OJO, 1.25); boton(x - .003, y + .004, .0034, .0014, A.C0, mat='Brillo', n=5, dz=.002)
    for sg in (1, -1): boton(sg*.044, -.018, .0085, .0014, A.ROSA, .6, n=7)
    raya(((-.016, -.016), (-.009, -.025), (0, -.028), (.009, -.025), (.016, -.016)))
    m.pieza('CaraB', c + N*.060*k, 'Bellota', escala=.002)          # «¡que no me roben!»
    for x, y in Q: boton(x, y + .002, .0165, .0020, A.BLANCO, 1.15, n=9); boton(x, y + .001, .0062, .0014, A.OJO, 1.1, n=6, dz=.002); raya(((x - .012, y + .026 + .004*(x < 0)), (x + .012, y + .026 + .004*(x > 0))), .0028)
    boton(0, -.030, .0115, .0020, A.BOCA, 1.3)
    m.pieza('CaraC', c + N*.060*k, 'Bellota', escala=.002)          # mareada
    for x, y in Q: raya(((x - .011, y - .011), (x + .011, y + .011)), .0034); raya(((x - .011, y + .011), (x + .011, y - .011)), .0034)
    raya(((-.018, -.026), (-.010, -.020), (-.002, -.027), (.007, -.020), (.018, -.027)))
A.bellota = bellota


_CUENTA = [0]
def bellota_chica(m, c, eje, k=1.0, arriba=Z, tono=0.0):
    """Munición y cachureos: chapitas de colores (y de vez en cuando una tuerca)."""
    i = _CUENTA[0]; _CUENTA[0] += 1; S, N = marco(uni(eje), arriba)
    if i % 5 == 3:          # tuerca
        P = [np.array([c + S*math.cos(TAU*(j + .5)/6)*r*k + N*math.sin(TAU*(j + .5)/6)*r*k + uni(eje)*z*k for j in range(6)]) for z, r in ((-.008, .016), (.008, .016))]
        m.loft(P, mz(LATA2, LATA1, .5), 'Nuez', jit=0, jit_p=0); m.gema(c + uni(eje)*.0085*k, uni(eje), .0075*k, .001, LATA3, 'Nuez', n=6); return
    col = [(A.N1, A.N2), (ROJO, ROJO2), (LATA0, LATA2), (rgb('#4aa3ee'), rgb('#2360b8'))][i % 4]
    _chapa(m, c, uni(eje), .020*k, .010*k, arriba if abs(np.dot(uni(arriba), uni(eje))) < .9 else X, col[0], col[1], dientes=11)
A.bellota_chica = bellota_chica

# la bufanda es un calcetín a rayas: el trenzado toma los dos tonos
A.L0, A.L1, A.L2 = rgb('#a5774d'), rgb('#7a5233'), rgb('#4f331f')


def clips_del_mapache():
    """Los clips de la ardilla con los puntos de la cara del mapache: su nariz y su boca quedan más adelante y más abajo (hocico largo)."""
    import ardilla_clips as K
    if getattr(K, 'es_mapache', False): return K
    K.MASTICA = K.lugar('cabeza', (0, .550, .344), (4, 0, 0))
    def parcha(fn, cambios):
        s = inspect.getsource(fn)
        for a, b in cambios: assert a in s, (fn.__name__, a); s = s.replace(a, b)
        exec(compile(s, K.__file__, 'exec'), K.__dict__)
    parcha(K.vuelo_mariquita, [("lugar('cabeza', (0, .668, .272)", "lugar('cabeza', (0, .652, .298)"), ("V(0, .66, .30)", "V(0, .64, .32)")])          # la mosca se para en SU nariz
    parcha(K.p_mariquita, [("(0, .60, .34)", "(0, .59, .36)"), ("(0, .62, .36)", "(0, .61, .38)")])          # el estornudo sale de ahí
    parcha(K.p_duerme, [("F(V(.022, .640, .275))", "F(V(.020, .626, .298))")])          # el globito
    parcha(K.p_correr, [("bellota=lugar('cabeza', (0, .556 + .006*math.sin(TAU*u), .322)", "bellota=lugar('cabeza', (0, .550 + .006*math.sin(TAU*u), .344)")])
    parcha(K.p_rafaga, [("V(0, .575, .40)", "V(0, .565, .43)"), ("V(0, .575, .42)", "V(0, .565, .45)")])          # las chapitas salen de su boca
    K.CLIPS = [(n, T, K.__dict__[f.__name__]) for n, T, f in K.CLIPS]          # que las listas usen las funciones nuevas
    K.CLIPS_JUEGO = [(n, T, K.__dict__[f.__name__]) for n, T, f in K.CLIPS_JUEGO]
    K.es_mapache = True; return K


def construir(con_clips=True, solo=None):
    m = A.construir(False)
    m.nombre = 'Mapache_chatarrero'
    if con_clips: clips_del_mapache().animar(m, solo)
    return m


if __name__ == '__main__':
    sal = sys.argv[1] if len(sys.argv) > 1 else os.path.join(RAIZ, 'arte3d/pruebas/mapache/Mapache_chatarrero.glb')
    solo = set(sys.argv[2].split(',')) if len(sys.argv) > 2 else None
    os.makedirs(os.path.dirname(os.path.abspath(sal)), exist_ok=True)
    m = construir(True, solo); m.escribir(sal); print(sal)
