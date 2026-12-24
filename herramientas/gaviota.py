"""Gaviota Chillona (Puerto Sardina), rehecha desde cero como personaje con el estilo del Ratón ladrón, la Ardilla y el Mapache.

Quién es: la pregonera del muelle. Anuncia a gritos cada bote que llega, cada pescado que se cae y cada cosa que se le ocurre, aunque
nadie le pregunte. Todo lo que lleva lo sacó del mercado de pescado: su megáfono es el cucurucho de diario donde venden el pescado
frito (todavía tiene una mancha de aceite), el gorro es un barquito de papel hecho con la misma hoja, un salvavidas chico le hace de
cinturón y del cuello le cuelga un pito de contramaestre para llamar a la bandada. Una anilla roja en la pata: la anillaron una vez y
se la quedó como medalla.

Su chiste propio: en el barquito de papel viaja un cangrejito de capitán. Los cangrejos no tienen orejas, pero igual usa orejeras de
conchitas, y cada vez que ella grita se las aprieta con las pinzas.

Se modela en la pose de reposo (alas colgando a los costados, cucurucho en el ala derecha) en bloques; +z adelante, y arriba, "D" es +x.
Los ojos son los de la ardilla (esferas con párpados que giran). Las piezas Fx van escondidas (escala 0.002) y las usan los clips.

Uso: python3 herramientas/gaviota.py [salida.glb] [Clip1,Clip2]   (por defecto arte3d/pruebas/gaviota/Gaviota_chillona.glb)
"""
import math, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from prismas import *
from ardilla import peinar, vuelta, cinta

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
X, Y, Z = V(1, 0, 0), V(0, 1, 0), V(0, 0, 1); TAU = 2*math.pi
NOMBRE = 'Gaviota_chillona'

W0, W1, W2, W3, W4 = (rgb(c) for c in ('#ffffff', '#f1f4fa', '#dce2ee', '#b9c2d4', '#8d97ad'))               # plumas blancas
G0, G1, G2, G3, G4 = (rgb(c) for c in ('#bccbe4', '#8fa3c6', '#6c80a8', '#4f6189', '#36456a'))               # gris del manto y las alas
K0, K1, K2 = (rgb(c) for c in ('#474b5c', '#2a2c38', '#15161d'))                                                # puntas negras
Y0, Y1, Y2, Y3 = (rgb(c) for c in ('#fff07a', '#ffcf3a', '#eea11e', '#a8640f'))                                 # pico
MANCHA = rgb('#e8392f')
P0, P1, P2, P3 = (rgb(c) for c in ('#ffc3a8', '#f99a7c', '#d8705a', '#8e4334'))                                 # patas
I0, I1, I2, I3 = (rgb(c) for c in ('#fffbd0', '#ffe55c', '#e6a51c', '#5e3308'))                                 # iris
ARO = rgb('#ff5d3a')
S0, S1, S2 = (rgb(c) for c in ('#ff514a', '#e0302f', '#9e1c27'))                                                # salvavidas rojo
SB = rgb('#fffaf0')
C0, C1, C2 = (rgb(c) for c in ('#f4dfae', '#d6b77a', '#9c7a45'))                                                # cuerda
D0, D1, D2, D3 = (rgb(c) for c in ('#f6f1e3', '#e6dfcc', '#c9c0aa', '#9e957f'))                                 # papel de diario
TINTA, TINTA2, SELLO = rgb('#4a4e5e'), rgb('#7d8293'), rgb('#d8383a')
ACEITE = rgb('#e2c27a')
L0, L1, L2 = (rgb(c) for c in ('#ffe38f', '#f0b43e', '#a86c1c'))                                                # latón del pito
CA0, CA1, CA2, CA3 = (rgb(c) for c in ('#ff9356', '#f2622f', '#bd3b1d', '#6b1d10'))                             # cangrejo
CO0, CO1, CO2 = (rgb(c) for c in ('#ffe3ee', '#ffb3cd', '#e07aa2'))                                             # conchitas
BLANCO, NEGRO, BOCA, BOCA2, LENGUA = (rgb(c) for c in ('#fffdf6', '#15100f', '#c4374e', '#6a1626', '#f07c8a'))
ONDA = rgb('#ffffff')
N0, N1, N2 = (rgb(c) for c in ('#4f7fd8', '#2d55a6', '#1b336b'))                                                # pañuelo marinero

PLUMA = ((0, .85), (.28, 1.0), (.64, .60), (1, 0))
CORTO = ((0, .62), (.42, 1.0), (1, 0))
REDONDA = ((0, .55), (.30, 1.0), (.75, .80), (1, .16))          # pluma de remate redondo (cobertoras)
HC = V(0, .676, .024)                                           # centro de la cabeza


def materiales(m):
    m.material('Pelo', (0.5, 0.5, 0.5), rug=0.8)
    m.material('Pico', (0.5, 0.5, 0.5), met=0.25, rug=0.40)          # pico y patas con lustre
    m.material('Metal', (0.55, 0.55, 0.55), met=0.45, rug=0.30)      # latón del pito
    m.material('Brillo', (0.03, 0.03, 0.03), emis=(1.0, 0.97, 0.92), fuerza=1.0, rug=0.7)
    m.material('FxSol', (0.03, 0.02, 0.01), emis=(1.0, 0.74, 0.16), fuerza=1.0, rug=0.7)
    m.material('FxRojo', (0.03, 0.01, 0.01), emis=(1.0, 0.10, 0.07), fuerza=1.0, rug=0.7)
    m.material('Onda', (0.03, 0.03, 0.04), emis=(0.55, 0.86, 1.0), fuerza=1.25, rug=0.7)


# ------------------------------------------------------------------------------ ayudas
def pluma(m, p0, d, L, w, arriba, c0, c1, punta=None, dobla=(0, 0, 0), t=.010, perfil=None, raquis=True, espejo=None):
    """Pluma de ala con raquis: dos tonos a lo largo y una punta de otro color. espejo = (desde, hasta, color): mancha blanca de las primarias."""
    p0, d, g = np.asarray(p0, float), uni(d), np.asarray(dobla, float)
    perfil = perfil or ((0, .42), (.12, .80), (.40, 1.0), (.78, .86), (.94, .52), (1, .10))
    secs = []
    for u, f in perfil:
        c = p0 + (d*u + g*u*u)*L; S, N = marco(d + 2*g*u, arriba); secs.append(np.array([c + S*w*f, c + N*t*f, c - S*w*f, c - N*t*.45*f]))
    def col(u, k, x, n):
        a = mz(c0, c1, u)
        if punta is not None and u > .80: a = mz(a, punta, min(1, (u - .80)/.12))
        if espejo is not None and espejo[0] < u < espejo[1]: a = espejo[2]
        return a
    m.loft(secs, col, 'Pelo', (True, True), .03, .06)
    if raquis: m.tubo([p0 + (d*u + g*u*u)*L + marco(d + 2*g*u, arriba)[1]*t*.9 for u in (.02, .5, .95)], [t*.42, t*.32, t*.08], mz(c1, W1, .5), n=4, jit=0, jit_p=0)


def anillo(m, c, eje, R, r, cols, n=24, n2=7, arriba=Y, fase=0.0):
    """Toro: cols(i) da el color del tramo i (salvavidas, aros)."""
    c = np.asarray(c, float); S, N = marco(eje, arriba); e = uni(eje)
    for i in range(n):
        a0, a1 = TAU*(i + fase)/n, TAU*(i + 1 + fase)/n; Q = []
        for a in (a0, (a0 + a1)/2, a1):
            o = S*math.cos(a) + N*math.sin(a); Q.append(np.array([c + o*R + (o*math.cos(b) + e*math.sin(b))*r for b in (TAU*(k + .5)/n2 for k in range(n2))]))
        m.loft(Q, cols(i), 'Pelo', (False, False), .02, .02)


# ------------------------------------------------------------------------------ tronco
#          y     ancho adelante atrás  corrimiento z
CADERA = [(.112, .050, .044, .060, -.040), (.130, .110, .100, .132, -.040), (.166, .152, .140, .176, -.034), (.218, .170, .158, .194, -.026), (.270, .168, .156, .186, -.018), (.318, .156, .148, .166, -.010), (.352, .138, .136, .142, -.004)]
PECHO = [(.296, .118, .116, .118, -.010), (.336, .150, .152, .150, -.004), (.380, .152, .160, .142, .006), (.424, .136, .148, .114, .016), (.464, .106, .118, .082, .024), (.500, .072, .082, .054, .030)]

def color_tronco(u, k, c, n):
    if n[2] < -.30 and c[1] > .28: return mz(G2, G1, .5 + .5*max(0, n[1]))          # el manto gris, en la espalda
    if n[1] < -.55: return W3
    return mz(W2, W0, min(1, max(0, .35 + .6*n[1] + .4*n[2])))

def tronco(m):
    m.pieza('Gaviota', (0, 0, 0)); m.pieza('Cuerpo', (0, 0, 0), 'Gaviota')
    m.pieza('Cadera', (0, .228, -.020), 'Cuerpo'); m.pieza('Panza', (0, .228, -.020), 'Cadera'); m.loft([ovalo((0, y, z), X, Z, w, f, b, n=14, p=2.2) for y, w, f, b, z in CADERA], color_tronco)
    m.pieza('Pecho', (0, .330, -.008), 'Cadera'); m.pieza('Torso', (0, .330, -.008), 'Pecho'); m.loft([ovalo((0, y, z), X, Z, w, f, b, n=14, p=2.2) for y, w, f, b, z in PECHO], color_tronco)

def plumas_tronco(m):
    """Pechera blanca esponjosa en capas, lomo gris y una plumita rebelde."""
    ab = V(0, -1, 0); bl = lambda a, b: (lambda f: mz(a, b, .25*abs(f)))
    m.en('Torso'); e = V(0, 0, .010)
    for y, n, k in ((.340, 9, 0), (.374, 9, .35), (.408, 8, .7), (.442, 7, 1)): peinar(m, 'Torso', vuelta(e, y, 0, 1.05 - .10*k, n), ab, .074, .046, mz(W3, W2, .4 + .6*k), mz(W1, W0, k), alza=.28, perfil=REDONDA)
    for y, n, k in ((.360, 7, .3), (.420, 6, .7)): peinar(m, 'Torso', vuelta(e, y, math.pi, 1.10, n), ab, .104, .044, bl(G3, G2), bl(G2, G1), alza=.24, perfil=REDONDA)
    m.mechon(V(.030, .452, .126), uni(V(.25, .55, 1)), .070, .016, .010, W1, W0, arriba=uni(V(0, 1, -.2)), dobla=V(.04, .10, 0), perfil=CORTO)          # la rebelde del pecho
    m.en('Panza'); e = V(0, 0, -.020)
    for y, n, k in ((.176, 10, .3), (.216, 10, .45), (.256, 10, .6), (.296, 10, .75), (.330, 9, .9)): peinar(m, 'Panza', vuelta(e, y, 0, 1.15, n), ab, .064, .046, mz(W3, W2, k), mz(W1, W0, k), alza=.26, perfil=REDONDA)
    for y, n, k in ((.196, 7, .4), (.256, 7, .6), (.310, 6, .8)): peinar(m, 'Panza', vuelta(e, y, math.pi, 1.25, n), ab, .090, .046, mz(W4, W3, k), mz(W2, W1, k), alza=.24, perfil=REDONDA)


def cuello(m):
    m.pieza('Cuello', (0, .470, .022), 'Pecho')
    m.loft([ovalo(V(0, y, z), X, Z, w, f, b, n=12, p=2.2) for y, w, f, b, z in ((.452, .086, .092, .070, .022), (.500, .090, .098, .072, .030), (.552, .094, .102, .078, .034), (.600, .090, .096, .076, .032), (.640, .080, .086, .068, .030))], lambda u, k, c, n: W1 if n[2] > -.3 else W2)
    for y, n_, k in ((.488, 9, .5), (.536, 9, 1)): peinar(m, 'Cuello', vuelta(V(0, 0, .030), y, 0, 2.2, n_, .4), V(0, -1, -.1), .076, .036, mz(W2, W1, k), W0, alza=.30, perfil=REDONDA)
    m.pieza('Buche', (0, .548, .100), 'Cuello')          # la garganta que se infla antes de gritar
    m.loft([ovalo(V(0, y, .088 + .030*math.sin(math.pi*(y - .48)/.13)), X, Z, w, f, f*.6, n=10, p=2.1) for y, w, f in ((.480, .040, .020), (.512, .066, .040), (.548, .072, .046), (.586, .060, .036), (.612, .030, .014))], lambda u, k, c, n: mz(W1, W0, max(0, n[1])))


def panuelo(m):
    """Pañuelo marinero a rayas anudado adelante, con las dos puntas sueltas (cuelgan y se mueven)."""
    m.en('Cuello'); c = V(0, .492, .028); n = 22
    def sec(a, h, t):
        o = V(math.sin(a), 0, math.cos(a)); r = (.100 + .010*max(0, math.cos(a)))
        return np.array([c + o*(r - t*.4) + V(0, h, 0), c + o*(r + t) + V(0, h*.6, 0), c + o*(r + t) - V(0, h*.6, 0), c + o*(r - t*.4) - V(0, h, 0)])
    for i in range(n):
        a0, a1 = TAU*i/n, TAU*(i + 1)/n; m.loft([sec(a0, .024, .014), sec((a0 + a1)/2, .025, .016), sec(a1, .024, .014)], N1 if i % 2 else BLANCO, 'Pelo', (False, False), .03, .02)
    k = c + V(0, -.006, .118); m.loft([ovalo(k + V(0, 0, z), X, Y, w, h, n=9, p=2) for z, w, h in ((-.020, .018, .016), (-.004, .028, .024), (.012, .026, .022), (.022, .014, .012))], lambda u, kk, q, nn: N1 if kk % 3 else BLANCO, jit=.04)          # nudo
    for nm, g, dx in (('PuntaA', 1, .010), ('PuntaB', -1, -.012)):
        p0 = k + V(dx, -.012, .006); m.pieza(nm, p0, 'Cuello'); d = uni(V(g*.42, -1, .22))
        S_, N_ = marco(d, Z); secs = []
        for u, w in ((0, .018), (.30, .040), (.62, .048), (.88, .034), (1.0, .004)):
            q = p0 + d*u*.150 + V(0, 0, .010*u*u); secs.append(np.array([q + S_*w, q + N_*.005, q - S_*w, q - N_*.004]))
        m.loft(secs, lambda u, kk, q, nn: BLANCO if int(u*5) % 2 else N1, jit=.03)

def menton(m):
    """Plumas bajo el pico y la mandíbula: tapan la unión con el cuello."""
    m.en('Cabeza')
    for i in range(9):
        f = (i - 4)/4; a = f*1.25; p = HC + V(math.sin(a)*.130, -.130 + .020*abs(f), .020 + math.cos(a)*.050); m.mechon(p, uni(V(math.sin(a)*.4, -1, -.15 + .25*math.cos(a))), .066 + .010*(1 - abs(f)), .032, .014, W1, W0, arriba=uni(V(math.sin(a), 0, math.cos(a))), dobla=V(0, 0, -.04), perfil=REDONDA)


# ------------------------------------------------------------------------------ patas palmeadas
def patas(m):
    for l, s in (('D', 1), ('I', -1)):
        cad, rod, tob = V(s*.074, .176, -.018), V(s*.090, .108, .030), V(s*.086, .040, -.006)
        m.pieza('Muslo' + l, cad, 'Cadera')
        m.hueso(cad, rod, [(-.40, .040, .044, .046), (-.10, .062, .066, .068), (.30, .066, .068, .068), (.70, .052, .054, .054), (1.05, .030, .030, .030)], lambda u, k, c, n: mz(W2, W0, min(1, max(0, .4 + .6*n[1]))), n=11, p=2.2)
        ce = mz(cad, rod, .45)
        for y, n_, L, k in ((.140, 8, .052, .5), (.170, 8, .060, 1)): peinar(m, 'Muslo' + l, vuelta(ce, y, s*1.30, 1.9, n_, .3), V(s*.12, -1, 0), L, .034, mz(W3, W2, k), mz(W1, W0, k), alza=.32, perfil=REDONDA)          # pantalón de plumas
        m.pieza('Pantorrilla' + l, rod, 'Muslo' + l)
        m.hueso(rod, tob, [(-.10, .020, .021, .021), (.20, .0185, .019, .019), (.60, .0170, .0175, .0175), (1.10, .016, .016, .016)], lambda u, k, c, n: mz(P2, P1, min(1, max(0, .5 + .5*n[1] + .3*n[2]))), 'Pico', n=7, p=2.1)
        for t0 in (.36, .62, .86): m.loft([ovalo(mz(rod, tob, t0 + dz), X, Z, r, r, n=7, p=2) for dz, r in ((-.03, .0186), (0, .0200), (.03, .0186))], P2, 'Pico', jit=.04)          # escamitas
        if s < 0:          # la anilla de científico que se quedó de medalla
            q = mz(rod, tob, .58); m.loft([ovalo(q + V(0, dy, 0), X, Z, r, r, n=12, p=2) for dy, r in ((-.016, .0225), (-.012, .0250), (.012, .0250), (.016, .0225))], lambda u, k, c, n: SB if abs(n[1]) < .5 and k in (5, 6) else S1, 'Pico', jit=.02)
        m.pieza('Pie' + l, tob, 'Pantorrilla' + l)
        b = tob + V(0, -.020, .010); m.loft([ovalo(b + V(0, y, 0), X, Z, r, r*1.1, n=8, p=2) for y, r in ((-.010, .016), (.004, .022), (.016, .018))], P1, 'Pico')          # talón
        dedos = []
        for i, a in enumerate((-.50, 0, .50)):
            d = uni(V(math.sin(a)*s, 0, math.cos(a))); L = .096 if i == 1 else .082; p0 = b + d*.010; P = [p0 + d*L*u + V(0, -.010*u + .004*math.sin(math.pi*u), 0) for u in (0, .35, .70, 1.0)]; dedos.append(P)
            m.tubo(P, [.0120, .0105, .0090, .0060], [P1, P0], 'Pico', n=6)
            m.mechon(P[-1] + V(0, .001, 0), uni(d + V(0, -.45, 0)), .022, .0058, .0050, K1, K2, arriba=Y, perfil=((0, 1), (1, 0)))          # uñita
        for a_, b_ in ((0, 1), (1, 2)):          # membrana entre los dedos, con su borde recortado en arco
            A, B = dedos[a_], dedos[b_]; Q = []
            for j, u in enumerate((0, .35, .70, .97)):
                pa, pb = A[min(j, 3)], B[min(j, 3)]; mid = mz(pa, pb, .5) - (pb - pa)*0 + uni(mz(A[3], B[3], .5) - b)*(-.018*u*u)
                Q.append(np.array([pa + V(0, .003, 0), mid + V(0, .003, 0), pb + V(0, .003, 0), pb - V(0, .003, 0), mid - V(0, .003, 0), pa - V(0, .003, 0)]))
            m.loft(Q, lambda u, k, c, n: mz(P1, P2, .4) if n[1] > 0 else P2, 'Pico', jit=.03)
        m.mechon(b + V(0, -.004, -.012), uni(V(0, -.2, -1)), .030, .007, .006, P1, P2, arriba=Y, perfil=((0, 1), (1, .2)), mat='Pico')          # dedito de atrás


# ------------------------------------------------------------------------------ alas: los brazos, con primarias que hacen de dedos
def alas(m):
    m.ala = {}
    for l, s in (('D', 1), ('I', -1)):
        hom, cod, mun = V(s*.150, .440, -.016), V(s*.202, .348, -.046), V(s*.200, .262, .036)
        m.pieza('Brazo' + l, hom, 'Pecho')
        m.hueso(hom, cod, [(-.30, .040, .046, .050), (-.05, .056, .060, .062), (.35, .056, .058, .060), (.80, .046, .048, .050), (1.10, .034, .036, .036)], lambda u, k, c, n: mz(G2, G1, max(0, n[1])) if n[2] < .2 else mz(W2, W1, .5), n=10, p=2.2)
        dr = uni(cod - hom); S_, N_ = marco(dr, V(s, .1, 0))
        for t0, n_, L in ((.05, 6, .080), (.45, 6, .084)):          # cobertoras del hombro, como escamas
            Q = []
            for i in range(n_): g = (i/(n_ - 1) - .5)*3.6; o = N_*math.cos(g) + S_*math.sin(g); Q.append((mz(hom, cod, t0) + o*.2, -o, (i/(n_ - 1) - .5)*2))
            peinar(m, 'Brazo' + l, Q, dr, L, .034, mz(G3, G2, .3 + .5*(t0 > .3)), mz(G1, G0, .5), t=.014, perfil=REDONDA)
        m.pieza('Antebrazo' + l, cod, 'Brazo' + l)
        m.hueso(cod, mun, [(-.12, .030, .034, .036), (.15, .038, .042, .044), (.55, .034, .038, .040), (.95, .028, .030, .030), (1.08, .024, .025, .025)], lambda u, k, c, n: mz(G2, G1, max(0, n[1] + .3)), n=8, p=2.2)
        df = uni(mun - cod); atras = uni(V(0, -.10, -1) - df*np.dot(V(0, -.10, -1), df)); afuera = V(s, 0, 0)
        m.pieza('Remeras' + l, cod, 'Antebrazo' + l)          # secundarias: el borde de atrás del ala, con la punta blanca
        for i in range(6):
            u = .10 + .16*i; p0 = mz(cod, mun, u) + afuera*.010; d = uni(atras*.80 + df*(.30 + .10*i) - Y*.25)
            pluma(m, p0, d, .180 - .006*i, .028, afuera, G2, G1, W0, dobla=V(0, -.10, 0), t=.008)
        for i in range(5):          # cobertoras del antebrazo encima
            u = .08 + .19*i; pluma(m, mz(cod, mun, u) + afuera*.022 + Y*.006, uni(atras*.55 + df*.5 - Y*.35), .072, .028, afuera, G1, G0, dobla=V(0, -.06, 0), t=.009, perfil=REDONDA, raquis=False)
        m.pieza('Mano' + l, mun, 'Antebrazo' + l)
        m.loft([ovalo(mun + df*z, uni(np.cross(df, afuera)), afuera, w, a, a, n=8, p=2.2) for z, w, a in ((-.020, .026, .024), (.010, .032, .028), (.040, .028, .024), (.062, .016, .014))], lambda u, k, c, n: mz(G2, G1, max(0, n[1])))
        m.mechon(mun + df*.020 - atras*.024 + afuera*.012, uni(-atras*.6 + df*.6 + Y*.2), .060, .014, .010, G1, G0, arriba=afuera, perfil=CORTO)          # álula: el pulgar
        m.ala[l] = dict(hom=hom, cod=cod, mun=mun, df=df, atras=atras, afuera=afuera)
        for i in range(4):          # cuatro primarias, cada una su pieza: se abren en abanico y se cierran como dedos
            nm = f'Dedo{l}{i}'; p0 = mun + df*(.046 - .006*i) + atras*(.014*i - .004); m.pieza(nm, p0, 'Mano' + l)
            d = uni(df*1.0 + atras*(.10 + .22*i) - Y*.10); L = .230 - .018*i
            pluma(m, p0, d, L, .026 - .001*i, afuera, mz(G3, K0, .5), K1, K2, dobla=atras*.10, t=.010, espejo=(.74, .86, W0) if i < 2 else None)


# ------------------------------------------------------------------------------ cola
def cola(m):
    c = V(0, .214, -.200); m.pieza('Cola', c, 'Cadera')
    for i in range(7):
        f = (i - 3)/3; d = uni(V(f*.55, .10 - .08*abs(f), -1)); pluma(m, c + V(f*.030, .004*(3 - abs(i - 3)), 0), d, .150 - .020*abs(f), .030, uni(V(0, 1, .15)), W2, W0, dobla=V(0, .08, 0), t=.010, raquis=False)
    for i in range(5):
        f = (i - 2)/2; pluma(m, c + V(f*.026, .022, .030), uni(V(f*.40, .25, -1)), .080, .030, uni(V(0, 1, .25)), G2, G1, t=.010, perfil=REDONDA, raquis=False)          # cobertoras grises de la rabadilla


# ------------------------------------------------------------------------------ cabeza
CRANEO = [(-.180, .030, .028, .030, .000), (-.168, .070, .066, .068, .000), (-.138, .124, .118, .114, .002), (-.074, .176, .166, .148, .004), (0, .192, .176, .156, .002), (.066, .186, .166, .150, -.004), (.118, .160, .136, .134, -.012), (.152, .118, .096, .108, -.022), (.172, .070, .052, .068, -.030)]

def color_cabeza(u, k, c, n):
    y = c[1] - HC[1]; z = c[2] - HC[2]
    if n[1] < -.5: return W2
    if abs(c[0]) > .118 and -.010 < y < .070 and -.060 < z < .050: return mz(G0, W3, .5)          # la manchita gris detrás del ojo
    return mz(W2, W0, min(1, max(0, .45 + .5*n[1] + 1.4*z)))

PICO_SUP = [(.112, .080, .060, .010, -.030), (.176, .070, .052, .010, -.038), (.246, .056, .043, .009, -.044), (.312, .042, .033, .008, -.049), (.356, .032, .028, .008, -.056), (.384, .023, .024, .009, -.072), (.402, .015, .019, .009, -.092), (.410, .007, .011, .007, -.110), (.412, .002, .004, .003, -.120)]
PICO_INF = [(.122, .068, .008, .030, -.054), (.186, .058, .007, .033, -.057), (.252, .046, .007, .034, -.060), (.312, .034, .006, .040, -.062), (.344, .026, .006, .034, -.062), (.370, .015, .005, .018, -.060), (.384, .005, .004, .005, -.058)]

def color_pico(u, k, c, n):
    if n[1] < -.65 and c[1] - HC[1] > -.064: return BOCA          # paladar
    return mz(mz(Y2, Y1, min(1, max(0, .5 + .7*n[1]))), Y0, max(0, n[1] - .3)*.6)

def cabeza(m):
    m.cabeza_c = HC + V(0, .02, 0); m.pieza('Cabeza', (0, .562, .028), 'Cuello')
    m.loft([ovalo(HC + V(0, dy, z), X, Y, w, a, b, n=16, p=2.15) for z, w, a, b, dy in CRANEO], color_cabeza)
    m.loft([ovalo(HC + V(0, dy, z), X, Y, w, a, b, n=10, p=2.2) for z, w, a, b, dy in PICO_SUP], color_pico, 'Pico')
    m.loft([ovalo(HC + V(0, -.050, z), X, Y, w, .030, .012, n=9, p=2.2) for z, w in ((.090, .060), (.120, .050), (.150, .030))], BOCA2, jit=.02)          # el fondo de la garganta
    for s in (1, -1):          # comisura y fosa nasal
        m.loft([ovalo(HC + V(s*x, -.046, z), X, Y, r, r, n=7, p=2) for z, x, r in ((.108, .060, .010), (.124, .060, .014), (.138, .052, .010))], Y3, 'Pico', jit=.02)
        m.mechon(HC + V(s*.030, -.010, .270), uni(V(s*.02, -.02, 1)), .044, .0034, .0024, Y3, Y3, arriba=V(s, .4, 0), perfil=((0, 1), (1, .3)), jit=0, jit_p=0)
    m.pieza('Mandibula', HC + V(0, -.056, .112), 'Cabeza')
    m.loft([ovalo(HC + V(0, dy, z), X, Y, w, a, b, n=9, p=2.2) for z, w, a, b, dy in PICO_INF], lambda u, k, c, n: BOCA if n[1] > .55 else mz(Y2, Y1, min(1, max(0, .4 + .5*n[2] - .3*n[1]))), 'Pico')
    for s in (1, -1): m.gema(HC + V(s*.022, -.088, .330), V(s, -.45, .10), .018, .004, MANCHA, 'Pico', n=7, h2=.006, arriba=Z, aplana=.75)          # la mancha roja
    m.loft([ovalo(HC + V(0, -.050, z), X, Y, w, .007, n=7, p=2) for z, w in ((.140, .026), (.200, .028), (.250, .018))], LENGUA)
    m.pieza('Lengua', HC + V(0, -.052, .160), 'Mandibula', escala=.002)          # la lengua que se asoma al reírse
    d = uni(V(0, -.20, 1)); S, N = marco(d, Y); q = HC + V(0, -.050, .150); m.loft([ovalo(q + d*y, S, N, w, .0060, n=8, p=2.1) for y, w in ((-.010, .020), (.050, .022), (.090, .018), (.112, .008))], [LENGUA, LENGUA], jit=.03)
    for l, s in (('D', 1), ('I', -1)):          # mejillas de plumas hacia atrás
        for i, (a, L) in enumerate(((.55, .072), (0, .084), (-.55, .074))):
            p = HC + V(s*.150, math.sin(a)*.052 - .030, -.040); m.mechon(p, uni(V(s*.55, math.sin(a)*.6 - .1, -.85)), L, .030, .016, W2, W0, arriba=uni(V(s, .2, .3)), dobla=V(0, .06, -.10), perfil=CORTO)

def plumas_cabeza(m):
    m.en('Cabeza'); bl = lambda k: (lambda f: mz(mz(W3, W2, k), W0, .3*abs(f)))
    for z, n, L, k in ((-.172, 5, .056, .0), (-.150, 6, .070, .1), (-.126, 7, .090, .2), (-.086, 7, .094, .5), (-.040, 7, .094, .8)):          # nuca
        Q = []
        for i in range(n): f = (i - (n - 1)/2)/((n - 1)/2); a = math.pi/2 + f*1.50; o = V(math.cos(a), math.sin(a), 0); Q.append((HC + V(0, -.02, z) + o*.4, -o, f))
        peinar(m, 'Cabeza', Q, V(0, -.30, -1), L, .040, bl(k), bl(min(1, k + .3)), alza=.22, perfil=REDONDA)
    m.pieza('Copete', HC + V(.010, .170, .062), 'Cabeza')          # el copete rebelde que se escapa del gorro
    for x, L, a, w in ((-.030, .080, -.55, .022), (.026, .084, .55, .022), (.000, .110, .05, .026)):
        m.mechon(HC + V(x + .010, .162, .060), uni(V(math.sin(a)*.6, .60, 1)), L, w, .016, W1, W0, arriba=uni(V(0, 1, -.6)), dobla=V(.10*a, -.65, -.10), perfil=CORTO)


RO, HONDO, ALTO = .0700, .0420, 1.10
ANGULO = dict(arriba=30.0, abajo=-50.0)

def ojos(m):
    """Los de la ardilla: esferas, párpados que giran, brillos quietos; con el aro rojo de las gaviotas y cejas grises de pregonera."""
    m.ojo = {}
    for l, s in (('D', 1), ('I', -1)):
        p = m.pegar(['Cabeza'], [V(s*.096, HC[1] + .030, .6)], [V(0, 0, -1)], 1.0)[0][0]; e = uni(V(s*.46, .04, 1)); S, N = marco(e, Y); c = p - e*HONDO; m.ojo[l] = dict(S=S, N=N, e=e, s=s)
        m.en('Cabeza'); aro = []
        for i in range(17): a = TAU*i/16; q = m.pegar(['Cabeza'], [p + (S*math.cos(a) + N*math.sin(a)*ALTO)*.0650 + e*.2], [-e], .4)[0]; aro.append((q[0] if q else p) + e*.0014)
        m.tubo(aro, [.0050]*17, W2, n=5, tapas=(False, False), jit=.02, jit_p=0)          # borde de la cuenca
        dirp = lambda a, g: e*math.cos(math.radians(a)) + (S*math.cos(g) + N*math.sin(g))*math.sin(math.radians(a))
        def casquete(aa, r, col, cierra=True, n=14, mat='Pelo'):
            Q = [np.array([c + dirp(a, TAU*(k + .5)/n)*r for k in range(n)]) for a in aa]; m.loft(Q, col, mat, tapas=(False, cierra), jit=.01, jit_p=0)
        def pinta(u, k, x, n_):
            a = math.degrees(math.acos(min(1, max(-1, float(np.dot(uni(x - c), e)))))); y = float(np.dot(uni(x - c), N))
            return BLANCO*(.82 + .18*min(1, max(0, .7 - 1.6*y))) if a > 39.0 else (I3 if a > 33.5 else mz(I1, I0, min(1, max(0, -y*2.6))) if y < 0 else mz(I1, I2, min(1, y*2.9)))
        m.pieza('Ojo' + l, c, 'Cabeza')
        for a, b, r in ((-15, 21, .0150), (16, -15, .0066)): d = uni(e + S*math.tan(math.radians(a)) + N*math.tan(math.radians(b))); m.gema(c + d*RO*1.010, d, r, .0012, BLANCO, 'Brillo', n=7, h2=.002, arriba=N)
        m.pieza('Globo' + l, c, 'Ojo' + l); casquete((106, 84, 62, 41, 38, 32, 20), RO, pinta)
        m.pieza('Pupila' + l, c + e*RO*1.010, 'Globo' + l); casquete((17.5, 11, 5), RO*1.010, NEGRO)
        def tapa(r, lado, col):
            pt = lambda th, ph: c + (S*math.cos(th) + (e*math.cos(ph) + N*math.sin(ph))*math.sin(th))*r; TH = np.radians(np.linspace(6, 174, 10)); PH = np.radians((0, 21, 42, 63, 86, 116, 150))*lado
            for i in range(9):
                for j in range(6):
                    q = np.array([pt(TH[i], PH[j]), pt(TH[i + 1], PH[j]), pt(TH[i + 1], PH[j + 1]), pt(TH[i], PH[j + 1])]); n_ = uni(Modelo._normal(q)); f = uni(q.mean(0) - c)
                    if np.dot(n_, f) < 0: q, n_ = q[::-1], -n_
                    m.cara(q, n_, np.clip(col(j)*(1 + m.az.uniform(-.03, .03)), 0, 1), 'Pelo')
            return pt
        m.pieza('Parpado' + l, c, 'Ojo' + l); pt = tapa(RO*1.076, 1, lambda j: mz(W2, W0, min(1, .35 + .2*j)))
        th = np.radians(np.linspace(8, 172, 11) if s > 0 else np.linspace(172, 8, 11)); m.tubo([pt(a, .02) + uni(pt(a, 0) - c)*.0022 for a in th], [.0058, .0052, .0050, .0050, .0050, .0048, .0046, .0042, .0036, .0030, .0012], ARO, n=5, jit=0, jit_p=0)          # borde del párpado, rojo como el aro
        m.pieza('Bajo' + l, c, 'Ojo' + l); tapa(RO*1.070, -1, lambda j: mz(W1, W2, .45 if j else .75))
        m.pieza('Mareo' + l, c + e*RO, 'Ojo' + l, escala=.002); casquete((60, 48, 34, 20, 8), RO*1.034, BLANCO)
        m.tubo([c + dirp(3 + 34*u, TAU*2.4*u)*RO*1.040 for u in np.linspace(0, 1, 26)], [.0020 + .0036*u for u in np.linspace(0, 1, 26)], I3, n=4, jit=0, jit_p=0)
        m.pieza('Risa' + l, c + e*RO*1.05, 'Ojo' + l, escala=.002); m.tubo([c + dirp(math.degrees(math.atan2(math.hypot(x, y), 1)), math.atan2(y, x))*RO*1.110 for x, y in ((.66*math.cos(a), -.26 + .66*math.sin(a)) for a in np.linspace(.10, math.pi - .10, 11))], [.0040, .0078, .0092, .0098, .0102, .0104, .0102, .0098, .0092, .0078, .0040], K1, n=5, jit=0, jit_p=0)
        m.pieza('Equis' + l, c + e*RO*1.09, 'Ojo' + l, escala=.002)
        for a in (45, 135): d = S*math.cos(math.radians(a)) + N*math.sin(math.radians(a)); m.caja(c + e*(RO*1.125), d, np.cross(e, d), e, (.040, .0085, .0060), K2, b=.3)
        q = m.pegar(['Cabeza'], [p + N*.094 + e*.3], [-e], .6)[0]; b, nc = q; m.pieza('Ceja' + l, b + nc*.004, 'Cabeza'); lad = uni(S*s - nc*np.dot(S*s, nc)); alt = uni(np.cross(nc, lad)); alt = alt*(1 if alt[1] > 0 else -1); m.ojo[l].update(ceja=nc, alt=alt)
        for dx, dy, L, w in ((-.054, .006, .116, .0200), (-.046, -.006, .090, .0160)): m.mechon(b + lad*dx + alt*dy + nc*.004, uni(lad + alt*.04), L, w, .014, G3, G2, arriba=nc, dobla=-alt*.22 - nc*.12, perfil=((0, .60), (.36, 1.0), (.72, .62), (1, 0)))


# ------------------------------------------------------------------------------ gorro de barquito de papel
def _papel_cara(m, A, B, C, D_, col, grosor=.0035, nor_ref=None):
    """Cuadrilátero de papel con grosor (dos caras y el canto)."""
    P = np.array([A, B, C, D_], float); n = uni(Modelo._normal(P))
    if nor_ref is not None and np.dot(n, nor_ref) < 0: P, n = P[::-1], -n
    m.loft([P - n*grosor, P + n*grosor], col, 'Pelo', (True, True), .02, .02)
    return n

def gorro(m):
    """Gorro de papel doblado (la primera parte del barquito), con las puntas a los lados y ladeado; columnas de letras, un titular, el
    dibujo de un pescado y el timbre rojo del mercado."""
    c = HC + V(-.006, .150, -.010); m.pieza('Gorro', c, 'Cabeza'); R = giro(-8, 4, -14); m.casco = dict(c=c, e=R @ Y)
    P = lambda x, y, z: c + R @ V(x, y, z)
    for zf, k in ((1, 1.0), (-1, .90)):          # las dos caras: triángulo de arriba sobre la banda doblada
        for a, b_ in ((-1, 0), (0, 1)):
            x0, x1 = .168*a, .168*b_
            n = _papel_cara(m, P(x0, .024, .050*zf), P(x1, .024, .050*zf), P(0, .150, .006*zf), P(0, .150, .006*zf), (lambda u, kk, q, nn, a=a: mz(D1, D0, .5) if a else D0) if zf > 0 else D1, nor_ref=V(0, 0, zf))
        _papel_cara(m, P(-.176, -.012, .056*zf), P(.176, -.012, .056*zf), P(.172, .030, .052*zf), P(-.172, .030, .052*zf), D2 if zf > 0 else D3, grosor=.0045, nor_ref=V(0, 0, zf))          # banda doblada hacia arriba
    f = R @ Z
    for j in range(5):          # columnas de letras en la cara de adelante
        for col_ in range(3):
            x = -.120 + col_*.078; y = .040 + .021*j
            if y > .132 - abs(x)*.75: continue
            w = .028 - .006*((j + col_) % 2); m.caja(P(x + .010, y, .050 + .006*(1 - y/.19) + .0042), R @ X, R @ Y, f, (w, .0030, .0010), TINTA2, b=.4, jit=0, jit_p=0)
    m.caja(P(-.004, .112, .021 + .0050), R @ X, R @ Y, f, (.030, .0080, .0012), TINTA, b=.3, jit=0, jit_p=0)          # titular
    q = P(.090, .062, .055); m.gema(q + f*.003, f, .028, .0016, SELLO, 'Pelo', n=10, h2=.0016, arriba=R @ Y)          # timbre del mercado
    m.gema(q + f*.0052, f, .018, .0012, D0, 'Pelo', n=10, h2=.0012, arriba=R @ Y)
    m.gema(q + f*.0064, f, .009, .0010, SELLO, 'Pelo', n=6, h2=.0010, arriba=R @ Y)
    q = P(-.078, .074, .040); m.gema(q + f*.004, R @ X, .022, .0030, TINTA, 'Pelo', n=6, h2=.0030, arriba=f, aplana=.25)          # el dibujo de un pescado
    m.gema(q + R @ V(-.030, 0, 0) + f*.004, R @ X, .010, .0030, TINTA, 'Pelo', n=3, h2=.0030, arriba=f, aplana=.25)
    for zf in (1, -1):          # el canto de la banda, un poco más oscuro
        m.caja(P(0, -.012, .056*zf), R @ X, R @ Y, R @ Z, (.176, .0030, .0040), D3, b=.4, jit=0, jit_p=0)


# ------------------------------------------------------------------------------ el cangrejito capitán
def cangrejo(m):
    """Va sentado en la punta del gorro: pinza grande a un lado, ojitos en palitos y orejeras de conchitas (no tiene orejas)."""
    h = m.casco; R = giro(-8, 4, -14); c = h['c'] + R @ V(.020, .166, .004); m.pieza('Cangrejo', c, 'Gorro')
    e = R @ Y; f = R @ Z; x = R @ X; m.cang = dict(c=c, e=e, f=f, x=x)
    m.loft([ovalo(c + e*y, x, f, w, w*.78, n=12, p=2.3) for y, w in ((-.012, .030), (-.004, .046), (.010, .052), (.022, .044), (.030, .024))], lambda u, k, q, n: mz(CA1, CA0, max(0, n[1])) if n[1] > -.4 else CA2)
    for i in range(6):          # puntitos del caparazón
        a = TAU*i/6 + .3; m.gema(c + e*.024 + (x*math.cos(a) + f*math.sin(a))*.026, uni(e + (x*math.cos(a) + f*math.sin(a))*.6), .0045, .002, CA2, 'Pelo', n=5)
    m.mechon(c + e*.010 + f*.040, uni(f - e*.2), .016, .022, .004, CA0, CA1, arriba=e, perfil=((0, 1), (.6, 1), (1, .4)))          # boquita
    for s in (1, -1):          # patitas que cuelgan del borde
        for i in range(3):
            a = math.radians(-20 + 30*i); d = uni(x*s*math.cos(a) - f*math.sin(a) - e*.5); q0 = c + x*s*.040 - f*(.012*i - .010)
            m.tubo([q0, q0 + d*.030 + e*.010, q0 + d*.052 - e*.020], [.0060, .0050, .0024], [CA1, CA2], n=5)
    for l, s in (('D', 1), ('I', -1)):
        b = c + e*.024 + x*s*.014 + f*.030; m.pieza('Ojito' + l, b, 'Cangrejo')
        m.tubo([b, b + e*.020 + x*s*.004 + f*.004, b + e*.036 + x*s*.008 + f*.006], [.0050, .0045, .0040], CA1, n=5)
        m.loft([ovalo(b + e*(.040 + y) + x*s*.009 + f*.007, x, f, r, r, n=8, p=2) for y, r in ((-.009, .004), (-.005, .0090), (.003, .0100), (.010, .0050))], lambda u, k, q, n: BLANCO if np.dot(n, f) > .55 else NEGRO)
        m.gema(b + e*.044 + x*s*.009 + f*.0172, f, .0040, .0010, NEGRO, 'Pelo', n=6)
        g = 1.35 if s > 0 else .85          # una pinza más grande que la otra
        b = c + x*s*.046 + f*.020 + e*.004; m.pieza('Pinza' + l, b, 'Cangrejo')
        d = uni(x*s*.6 + f*.7 + e*.35); m.tubo([b, b + d*.026*g], [.0075*g, .0090*g], CA1, n=6)
        q = b + d*.030*g; m.loft([ovalo(q + d*y, uni(np.cross(d, e)), e, w, w*.75, n=8, p=2.2) for y, w in ((-.006, .010), (.004, .016), (.018, .016), (.030, .010))], lambda u, k, q_, n: mz(CA1, CA0, max(0, n[1])), jit=.04)
        m.mechon(q + d*.026*g, uni(d + e*.4), .022*g, .008*g, .006*g, CA1, CA0, arriba=uni(np.cross(d, e)), perfil=((0, 1), (1, .1)))
        m.mechon(q + d*.024*g - e*.006, uni(d - e*.35), .018*g, .007*g, .005*g, CA2, CA1, arriba=uni(np.cross(d, e)), perfil=((0, 1), (1, .1)))
    m.pieza('Orejeras', c + e*.030, 'Cangrejo')          # el arco sobre el caparazón y las dos conchitas
    m.tubo([c + e*.030 + x*.052*math.cos(a) + e*.020*math.sin(a) for a in np.linspace(0, math.pi, 9)], [.0035]*9, rgb('#7fd4e8'), n=4)
    for s in (1, -1):
        q = c + x*s*.058 + e*.026; d = x*s
        for i in range(7):
            a = math.radians(-66 + 22*i); m.mechon(q - e*.016 + d*.006, uni(e*math.cos(a) + f*math.sin(a)), .040, .0105, .0040, CO1, CO0, arriba=d, perfil=((0, .5), (.7, 1), (1, .8)), jit=.04)
        m.gema(q - e*.018 + d*.006, d, .010, .005, CO2, 'Pelo', n=6)


# ------------------------------------------------------------------------------ lo que lleva
def salvavidas(m):
    """Salvavidas de cinturón, ladeado, con su cabo."""
    c = V(0, .216, -.010); R = giro(6, 0, -5); e = R @ Y; m.en('Cadera')
    anillo(m, c, e, .188, .036, lambda i: (S1 if (i // 3) % 2 == 0 else SB), n=24, n2=8, arriba=R @ Z, fase=.5)
    S, N = marco(e, R @ Z)
    for k in range(4):          # el cabo que le da la vuelta, en guirnalda
        a0, a1 = TAU*(k/4 + .06), TAU*((k + 1)/4 + .06); P = []
        for u in np.linspace(0, 1, 9):
            a = mz(a0, a1, u); o = S*math.cos(a) + N*math.sin(a); P.append(c + o*(.188 + .042) - e*(.010 + .030*math.sin(math.pi*u)))
        m.tubo(P, [.0068]*9, [C1, C0, C1], n=5)
        a = a0; o = S*math.cos(a) + N*math.sin(a); m.tubo([c + o*(.188 + .028) + e*.032, c + o*(.188 + .046), c + o*(.188 + .028) - e*.034], [.0080, .0090, .0080], C2, n=5)          # amarra
    m.pieza('Cabo', c + R @ V(.150, -.030, .120), 'Cadera')          # el resto del cabo que cuelga
    q = c + R @ V(.150, -.030, .120); m.tubo([q, q + V(.010, -.040, .010), q + V(.004, -.080, .016), q + V(-.006, -.104, .010)], [.0070, .0068, .0066, .0060], [C1, C0], n=5)
    m.loft([ovalo(q + V(-.006, -.110 + y, .010), X, Z, r, r, n=7, p=2) for y, r in ((-.006, .006), (.002, .012), (.010, .009))], C2)          # nudo de la punta

def pito(m):
    """Pito de contramaestre colgado de un cordón trenzado."""
    m.en('Pecho'); P = [V(.080*math.sin(a), .468 - .010*math.cos(a), .028 + .086*math.cos(a)) for a in np.linspace(-2.2, 2.2, 13)]; m.tubo(P, [.0042]*13, [rgb('#5b8fd6'), rgb('#2f5ea8')], n=4, tapas=(False, False))
    q = V(.012, .398, .156); m.pieza('Pito', V(.002, .440, .120), 'Pecho')
    m.tubo([V(.002, .440, .120), q + V(-.006, .010, -.004)], [.0040, .0036], rgb('#2f5ea8'), n=4)
    d = uni(V(.25, -.20, 1)); m.tubo([q - d*.020, q, q + d*.046, q + d*.060], [.0060, .0072, .0060, .0050], [L1, L0], 'Metal', n=6)
    m.loft([ovalo(q + d*.070 + V(0, -.010, 0) + V(0, y, 0), X, Z, r, r, n=9, p=2) for y, r in ((-.016, .006), (-.010, .015), (.004, .018), (.016, .012), (.020, .004))], [L2, L1, L0], 'Metal')          # la bolita
    m.gema(q - d*.022, -d, .0062, .004, L2, 'Metal', n=6)

def megafono(m):
    """El cucurucho del pescado frito hecho megáfono: papel de diario enrollado, la boquilla doblada, la costura en espiral y una
    mancha de aceite. Se modela a lo largo de +z con el punto de agarre en el pivote."""
    c = V(.205, .210, .090); m.pieza('Megafono', c, 'Gaviota'); m.mega = dict(c=c, boca=c + Z*.135, atras=c - Z*.090)
    from actor import lugar; m.mega_lugar = lugar('D', tuple(c - (m.piezas['ManoD']['pivote'] + m.ala['D']['df']*.020)), (0, 0, 0))
    def col(u, k, q, n):
        z = q[2] - c[2]; a = math.atan2(q[1] - c[1], q[0] - c[0]); fila = int((z + .1)*90) % 3 == 0 and int(a*5) % 4 != 0
        if (q - (c + V(-.030, .036, .060)))@(q - (c + V(-.030, .036, .060))) < .0012: return mz(ACEITE, D1, .3)          # mancha de aceite
        if .085 < z < .102: return SELLO if int(a*4) % 2 else mz(SELLO, D0, .2)          # franja roja del aviso
        return mz(TINTA2, D1, .55) if fila else mz(D1, D0, max(0, n[1])*.7)
    m.loft([ovalo(c + Z*z, X, Y, r, r, n=14, p=2) for z, r in ((-.092, .019), (-.060, .026), (-.010, .042), (.050, .066), (.110, .092), (.140, .108))], col, tapas=(True, False), jit=.02)
    m.loft([ovalo(c + Z*z, X, Y, r, r, n=14, p=2) for z, r in ((.140, .102), (.050, .060), (-.010, .036))], D2, tapas=(False, False), hueco=True, jit=.02)          # por dentro
    m.loft([ovalo(c + Z*z, X, Y, r, r, n=14, p=2) for z, r in ((.132, .110), (.140, .114), (.150, .112))], D2, tapas=(False, False), jit=.02)          # el borde doblado de la boca
    m.loft([ovalo(c + Z*z, X, Y, r, r, n=10, p=2) for z, r in ((-.100, .016), (-.092, .022), (-.080, .022))], D3, jit=.02)          # la boquilla aplastada
    m.tubo([c + Z*z + V(math.cos(a), math.sin(a), 0)*(r + .0022) for z, r, a in ((zz, mz(.020, .108, (zz + .092)/.232), 1.2 + zz*28) for zz in np.linspace(-.088, .136, 16))], [.0026]*16, D3, n=4, jit=0)          # costura en espiral
    R_ = lambda z: float(np.interp(z, (-.092, -.060, -.010, .050, .110, .140), (.019, .026, .042, .066, .092, .108)))
    az = m.az
    for j, z in enumerate(np.arange(-.040, .126, .0115)):          # columnas de letras del diario, alrededor del cono
        for a0, a1 in ((.35, 1.25), (1.45, 2.45), (3.55, 4.45), (4.65, 5.75)):
            if .080 < z < .106: continue
            a = a0 + az.uniform(0, .08)
            while a < a1:
                L = az.uniform(.10, .26)*(.06/max(.04, R_(z)))*1.0; b = min(a1, a + L)
                if (j + int(a*7)) % 9 == 0: a = b + .06; continue
                am = (a + b)/2; o = V(math.cos(am), math.sin(am), 0); r = R_(z) + .0016; t = V(-math.sin(am), math.cos(am), 0)
                m.caja(c + o*r + Z*z, t, Z, o, ((b - a)*r*.5, .0026, .0010), TINTA2 if j % 4 else TINTA, b=.3, jit=0, jit_p=0); a = b + .05
    o = V(math.cos(.9), math.sin(.9), 0); m.caja(c + o*(R_(.115) + .002) + Z*.115, V(-math.sin(.9), math.cos(.9), 0), Z, o, (.040, .0075, .0012), TINTA, b=.3, jit=0, jit_p=0)          # titular
    o = V(math.cos(4.0), math.sin(4.0), 0); q = c + o*(R_(.070) + .003) + Z*.070; m.gema(q, V(-math.sin(4.0), math.cos(4.0), 0), .024, .0028, TINTA, 'Pelo', n=6, h2=.0028, arriba=o, aplana=.30)          # el dibujo de un pescado
    m.gema(q + V(-math.sin(4.0), math.cos(4.0), 0)*-.030, V(-math.sin(4.0), math.cos(4.0), 0), .011, .0028, TINTA, 'Pelo', n=3, h2=.0028, arriba=o, aplana=.30)


# ------------------------------------------------------------------------------ efectos (escondidos hasta que un clip los usa)
FX = dict(Onda=4, Estrella=3, Polvo=6, Pluma=6, Gaviotin=3, Nota=3, Zeta=3, Gota=1)
def gaviotin(m, o, k=1.0):
    """Gaviota chiquita de la bandada: cuerpo, alas en V y pico."""
    m.loft([ovalo(o + Z*z*k, X, Y, w*k, h*k, n=8, p=2.2) for z, w, h in ((-.060, .006, .006), (-.040, .020, .018), (0, .028, .026), (.040, .022, .022), (.062, .010, .010))], lambda u, kk, c, n: G1 if n[1] > .3 else W0)
    m.loft([ovalo(o + Z*z*k + V(0, .006*k, 0), X, Y, w*k, h*k, n=6, p=2) for z, w, h in ((.060, .010, .008), (.088, .004, .004))], Y1, 'Pico')
    for s in (1, -1):
        b = o + V(s*.020, .010, .004)*k; m.mechon(b, uni(V(s, .45, -.15)), .090*k, .020*k, .006*k, G2, G1, arriba=Y, perfil=((0, .8), (.4, 1), (1, .3)))
        m.mechon(b + V(s*.080, .036, -.012)*k, uni(V(s, -.20, -.25)), .050*k, .014*k, .005*k, K1, K1, arriba=Y, perfil=((0, 1), (1, .1)))

def efectos(m):
    o = V(0, .40, 0); chico = lambda n: m.pieza(n, o, 'Gaviota', escala=.002)
    chico('FxAviso'); m.loft([biselada(o + V(0, y, 0), X, Z, w, w*.8, .4) for y, w in ((-.045, .016), (.10, .034), (.115, .028))], BLANCO, 'FxRojo', jit=0, jit_p=0); m.caja(o + V(0, -.085, 0), X, Y, Z, (.020, .019, .017), BLANCO, 'FxRojo', b=.5, jit=0, jit_p=0)
    for i in range(FX['Onda']):          # ondas del grito: una franja de esfera con dientes; de costado se ve como ")" y de frente como un aro
        chico(f'FxOnda{i}'); n = 30
        def pt(th, ph, r): return o + V(math.sin(th)*math.cos(ph), math.sin(th)*math.sin(ph), math.cos(th))*r
        for j in range(n):
            Q = []
            for ph in (TAU*j/n, TAU*(j + .5)/n, TAU*(j + 1)/n):
                zig = .018 if abs(ph - TAU*(j + .5)/n) < 1e-9 else -.006; a0, a1 = math.radians(30), math.radians(41); R = .30 + zig
                Q.append(np.array([pt(a0, ph, R - .007), pt(a0, ph, R + .007), pt(a1, ph, R + .007), pt(a1, ph, R - .007)]))
            m.loft(Q, ONDA, 'Onda', (False, False), 0, 0)
    for i in range(FX['Estrella']):
        chico(f'FxEstrella{i}')
        for r1, r2, h, mat, n in ((.090, .036, .022, 'FxSol', 5), (.050, .022, .030, 'Brillo', 5)):
            A = [V(math.cos(TAU*k/(2*n) + math.pi/2), math.sin(TAU*k/(2*n) + math.pi/2), 0)*(r1 if k % 2 == 0 else r2) for k in range(2*n)]
            for s in (1, -1):
                for k in range(2*n): q = np.array([o + V(0, 0, s*h), o + A[k], o + A[(k + 1) % (2*n)]]); nn = Modelo._normal(q); q = q if nn[2]*s > 0 else q[::-1]; m.cara(q, uni(nn)*np.sign(nn[2])*s, BLANCO, mat)
    for i in range(FX['Polvo']):
        chico(f'FxPolvo{i}'); S, N = marco(uni(V(m.az.uniform(-.4, .4), 1, m.az.uniform(-.4, .4))), Z); e = np.cross(S, N)*-1
        m.loft([ovalo(o + e*y, S, N, r, r, n=7, p=2) for y, r in ((-.056, .014), (-.036, .046), (.002, .060), (.036, .044), (.055, .014))], mz(rgb('#eef1f6'), rgb('#c9d0dc'), .5*(i % 2)), jit=.05)
    for i in range(FX['Pluma']): chico(f'FxPluma{i}'); pluma(m, o - V(0, 0, .040), Z, .080, .020, Y, W1 if i % 3 else G1, W0 if i % 3 else G0, t=.006)
    for i in range(FX['Gaviotin']): chico(f'FxGaviotin{i}'); gaviotin(m, o, 1.6)
    chico('FxMarca')          # aviso en el suelo donde va a caer la bandada
    anillo(m, o + V(0, .004, 0), Y, .40, .012, lambda i: BLANCO, n=32, n2=4, arriba=Z)
    for i in range(8): a = TAU*i/8; d = V(math.sin(a), 0, math.cos(a)); m.caja(o + d*.30 + V(0, .004, 0), np.cross(Y, d), Y, d, (.010, .003, .050), BLANCO, 'FxRojo', b=.4, jit=0, jit_p=0)
    for i in range(FX['Nota']):          # "JA" de la risa
        chico(f'FxNota{i}'); col = rgb('#fff3c4')
        m.caja(o + V(-.030, .004, 0), X, Y, Z, (.006, .036, .005), col, 'FxSol', b=.3); m.caja(o + V(-.044, -.032, 0), X, Y, Z, (.018, .006, .005), col, 'FxSol', b=.3)
        for s in (1, -1): m.caja(o + V(.030 + s*.016, -.002, 0), uni(V(s*.42, 1, 0)), uni(V(-1, s*.42, 0)), Z, (.006, .038, .005), col, 'FxSol', b=.3)
        m.caja(o + V(.030, -.012, 0), X, Y, Z, (.012, .005, .005), col, 'FxSol', b=.3)
    for i in range(FX['Zeta']): chico(f'FxZeta{i}'); m.caja(o + V(0, .034, 0), X, Y, Z, (.034, .0085, .008), BLANCO); m.caja(o - V(0, .034, 0), X, Y, Z, (.034, .0085, .008), BLANCO); d = uni(V(.052, .060, 0)); m.caja(o, d, uni(np.cross(Z, d)), Z, (.040, .0085, .0078), BLANCO)
    chico('FxGota'); m.loft([ovalo(o + V(0, y, 0), X, Z, r, r, n=7, p=2) for y, r in ((-.026, .006), (-.018, .016), (-.004, .018), (.014, .010), (.036, .001))], [rgb('#9fd4ff'), rgb('#d8eeff'), BLANCO], 'Pico', jit=0)
    chico('FxGusano'); m.tubo([o + V(.030*math.sin(u*5), .012*math.sin(u*9), -.050 + .10*u) for u in np.linspace(0, 1, 9)], [.008, .010, .011, .011, .011, .011, .010, .009, .006], [rgb('#f4a3a3'), rgb('#e07b86')], n=5)


def construir(con_clips=True, solo=None):
    m = Modelo(NOMBRE, 13); materiales(m); m.angulo = ANGULO
    tronco(m); plumas_tronco(m); cuello(m); panuelo(m); cola(m); patas(m); alas(m); cabeza(m); menton(m); plumas_cabeza(m); ojos(m); gorro(m); cangrejo(m)
    salvavidas(m); pito(m); megafono(m); efectos(m)
    suelto = lambda n: n.startswith(('Fx', 'Globo', 'Pupila', 'Parpado', 'Bajo', 'Equis', 'Mareo', 'Risa', 'Lengua', 'Ojo', 'Megafono', 'Cangrejo', 'Pinza', 'Ojito', 'Orejeras'))
    m.hornear_luz(sin_piezas=[n for n in m.orden if suelto(n)], sin_mats=('Brillo',), dist=.34, minimo=.42, gama=.80, tinte=(1.0, .93, .90))
    for grupo in (('Megafono',), ('Cangrejo', 'Pinza', 'Ojito', 'Orejeras')): m.hornear_luz(sin_piezas=[n for n in m.orden if not n.startswith(grupo)], sin_mats=('Brillo',), dist=.10, minimo=.50, gama=.8, tinte=(1.0, .93, .90), suelo=-1e9)
    if con_clips:
        import gaviota_clips as A; A.animar(m, solo)
    else: m.clip('Reposo', .1, lambda t: {'Cuerpo': dict(t=V(0, 3e-5, 0))})
    return m

if __name__ == '__main__':
    ruta = sys.argv[1] if len(sys.argv) > 1 else os.path.join(RAIZ, 'arte3d/pruebas/gaviota/Gaviota_chillona.glb'); os.makedirs(os.path.dirname(ruta), exist_ok=True)
    quieto = len(sys.argv) > 2 and sys.argv[2] == '--quieto'
    m = construir(not quieto, None if quieto or len(sys.argv) <= 2 else set(sys.argv[2].split(','))); print(m.escribir(ruta), ruta)
