"""La peluquería de Miraluna: el puesto donde los gatos se cambian el look (juego3d/mundo/peluqueria.gd).

Es la cabeza de un gato gigante que se está haciendo la permanente: rulos en el copete, los ojos cerrados de gusto (de vez en cuando abre uno para mirar cómo va
quedando), faroles colgados de los bigotes y dos trenzas que le caen hasta el suelo y hacen de columnas. Adentro: el sillón, el espejo con orejas, los frascos con los
colores de verdad del pelaje (maine_coon_tonos.py) y mechones de todos los que ya pasaron.

    python3 herramientas/peluqueria.py                      escribe arte3d/objetos/peluqueria/{peluqueria,tijera,peineta}.glb

En bloques. La calle queda hacia +z. Una sola malla con huesos y una animación, «Vida» (24 s): gira el poste, se mecen los faroles, mueve las orejas, corta la tijera del
letrero y espía. «PielBaja» es la misma, para verla de lejos. La pinta juego3d/materiales/facetado.gdshader. La tijera y la peineta son de Rulo, el peluquero: van en
las medidas de su mano y de su cabeza (maine_coon.py).
"""
import sys, os, math, random, time
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from maine_coon import *
from maine_coon import oreja as oreja_de_gato
from maine_coon_vivo import trenza_gorda
import maine_coon_tonos as TN
SAL = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'arte3d', 'objetos', 'peluqueria', 'peluqueria.glb')

W0, W1, W2, W3 = (rgb(c) for c in ('#b98563', '#8f5b44', '#673c38', '#3c2130'))                                      # madera ciruela
P0, P1, P2, P3 = (rgb(c) for c in ('#c39ae8', '#8f5cc4', '#623a95', '#3b2160'))                                      # violeta de la ciudad
M0, M1, M2 = (rgb(c) for c in ('#f6ead2', '#e3cfae', '#c4a987'))                                                      # marfil
Q0, Q1, Q2 = (rgb(c) for c in ('#9ff0e4', '#45c9bd', '#1f8c8a'))                                                      # turquesa
S0, S1, S2 = (rgb(c) for c in ('#ffc2d4', '#ff86ab', '#d24f7e'))                                                      # rosado chicle
HEAD = V(0, 3.36, 0.0); RAD = V(2.72, 1.42, 2.08)
VUELTA = 24.0
az = random.Random(31)


def materiales_(m):
    materiales(m)
    m.material('Farol', (.2, .1, .03), emis=(1.0, .47, .13), fuerza=1.05, rug=.5)
    for k, (_, a, *_r) in enumerate(TN.PELAJES[:12]): c = TN.tonos(a)[2]; c = c + (c - c.mean())*.35; m.material(f'Frasco{k}', (.3, .3, .3), emis=tuple(float(x) for x in np.where(np.clip(c, 0, 1) <= .04045, np.clip(c, 0, 1)/12.92, ((np.clip(c, 0, 1) + .055)/1.055)**2.4)), fuerza=.95, rug=.2)
    m.material('Espejo', (.4, .5, .6), emis=(.23, .42, .55), fuerza=.62, rug=.2)
    m.material('Reflejo', (.5, .6, .7), emis=(.62, .84, .95), fuerza=.80, rug=.2)


# ------------------------------------------------------------------------------ piso, paredes y muebles
def piso(m):
    m.pieza('Fijo', V(0, 0, 0))
    a = .76; m.caja(V(0, .000, 0), X, Z, Y, (4*a, 2.5*a, .014), P3, b=.2)
    for i in range(8):
        for j in range(5):
            x, z = (i - 3.5)*a, -1.52 + j*a; c = M0 if (i + j) % 2 else P2
            m.caja(V(x, .006, z), X, Z, Y, (a*.492, a*.492, .026), lambda u, k, ce, n, c=c: np.asarray(c)*(1.0 if n[1] > .5 else .7), b=.5, jit=.03, jit_p=.05)
    for sg in (1, -1): m.caja(V(sg*(4*a + .06), .02, 0), X, Y, Z, (.065, .055, 2.5*a + .12), oro, 'Metal', b=.35)
    m.caja(V(0, .02, 2.5*a + .06), Y, Z, X, (.055, .065, 4*a), oro, 'Metal', b=.35)


def pared(m):
    m.en('Fijo'); n = 13; w = 5.5/n
    for i in range(n):                                                                                                 # tablas de alto parejo, con el zócalo más claro
        x = -2.75 + (i + .5)*w; t = az.uniform(-.06, .06)
        m.caja(V(x, 1.45, -1.80), X, Z, Y, (w*.485, .055, 1.45), lambda u, k, c, q, t=t: mz(W2, W3, .35 + t*3), b=.35, jit=.04)
        m.caja(V(x, .50, -1.735), X, Z, Y, (w*.47, .035, .46), lambda u, k, c, q, t=t: mz(P1, P2, .5 + t*4), b=.4, jit=.03)
    m.caja(V(0, 1.02, -1.70), Y, Z, X, (.055, .07, 2.76), oro, 'Metal', b=.35); m.caja(V(0, .06, -1.70), Y, Z, X, (.07, .06, 2.76), W3, b=.35)
    for sg in (1, -1):                                                                                                  # los postes de atrás
        m.caja(V(sg*2.66, 1.5, -1.62), X, Z, Y, (.12, .12, 1.5), W1, b=.35); m.caja(V(sg*2.66, .12, -1.62), X, Z, Y, (.17, .17, .12), G2, 'Metal', b=.35)


def espejo(m):
    """Ovalado, con marco de oro y dos orejas de gato."""
    m.en('Fijo'); c = V(0, 1.72, -1.66); rx_, ry_ = .66, .86; an = [2*math.pi*(k + .5)/22 for k in range(22)]; ov = lambda f, z: np.array([c + V(math.cos(a)*rx_*f, math.sin(a)*ry_*f, z) for a in an])
    m.loft([ov(1.0, 0), ov(1.0, .050)], 'x' and (lambda u, k, ce, n: B1), 'Espejo', (False, True), jit=0, jit_p=0)
    for x0, an_ in ((-.30, .13), (-.05, .055)):                                                                         # los brillos en diagonal
        q = [V(x0 - .16, -.40, .056), V(x0 + an_ - .16, -.40, .056), V(x0 + an_ + .22, .50, .056), V(x0 + .22, .50, .056)]; m.cara([c + p for p in q], Z, B0, 'Reflejo')
    aro(m, c + V(0, 0, .03), Z, rx_ + .045, .075, lambda u, k, ce, n: mz(G2, G0, min(1, max(0, .35 + .5*n[1] + .25*n[2]))), n=22, n2=6, r2=ry_ + .045)
    for sg in (1, -1):
        b = c + V(sg*.40, ry_*.86, .02); U = uni(V(sg*.30, 1, 0)); S = V(U[1], -U[0], 0)
        m.loft([np.array([b + U*t + S*s*w + Z*z for s, z in ((-1, -.03), (1, -.03), (.8, .06), (-.8, .06))]) for t, w in ((-.10, .20), (.10, .17), (.30, .015))], oro, 'Metal'); m.loft([np.array([b + U*t + S*s*w + Z*z for s, z in ((-1, .05), (1, .05), (.6, .078), (-.6, .078))]) for t, w in ((-.02, .11), (.10, .09), (.21, .01))], K1, 'Pelo')
    huellita(m, c + V(0, ry_ + .16, .07), Z, Y, .15, G1, 'Metal', .035)
    m.pieza('Foquitos', c, 'Fijo')
    for k in range(14):                                                                                                # los foquitos de camarín
        t = 2*math.pi*(k + .5)/14
        if abs(math.cos(t)) < .25 and math.sin(t) > 0: continue
        m.gema(c + V(math.cos(t)*(rx_ + .05), math.sin(t)*(ry_ + .05), .135), Z, .056, .05, G1, 'Farol', n=6)
    m.en('Fijo')
    # la mesada, con peine, cepillo y tijeras
    m.caja(V(0, .93, -1.45), X, Z, Y, (.98, .24, .045), lambda u, k, ce, n: M0 if n[1] > .5 else W1, b=.4)
    for x in (-.86, .86): m.caja(V(x, .45, -1.46), X, Z, Y, (.06, .18, .45), W2, b=.35)
    peine(m, V(-.62, .99, -1.38), rot_y(-.35), .30); cepillo(m, V(.60, 1.0, -1.40), rot_y(.5), .30)


def rot_y(a): return ry(a)


def huellita(m, c, N, U, r, col, mat, h=.02):
    S = cruz(U, N)
    disco(m, c - U*r*.28, N, r*.62, h, col, mat, n=9, arriba=U)
    for a, d in ((-50, .92), (-17, 1.06), (17, 1.06), (50, .92)): a = math.radians(a); disco(m, c + (S*math.sin(a) + U*math.cos(a))*r*d - U*r*.12, N, r*.30, h*.9, col, mat, n=7, arriba=U)


def peine(m, c, R, L):
    ex, ez = R @ X, R @ Z; m.caja(c + Y*.02, ez, Y, ex, (.030, .016, L*.5), S1, b=.35)
    for i in range(9): m.caja(c + Y*.02 + ex*L*(-.44 + .11*i) + ez*.075, Y, ex, ez, (.010, .010, .055), S1, b=.3, punta=(.6, .5))


def cepillo(m, c, R, L):
    ex, ez = R @ X, R @ Z; m.loft([ovalo(c + Y*.05 + ex*L*t, ez, Y, w, .028, n=8, p=2.3) for t, w in ((-.62, .018), (-.55, .030), (-.10, .026), (.0, .062), (.25, .080), (.50, .062), (.58, .02))], Q1)
    for i in range(4):
        for j in (-1, 0, 1): m.gema(c + ex*L*(.08 + .12*i) + ez*j*.035 + Y*.02, Y, .009, .03, M0, 'Pelo', n=4)


def frascos(m):
    """Doce frascos, cada uno con un color de pelaje de los que se pueden elegir."""
    m.en('Fijo'); k = 0
    for sg in (-1, 1):
        x0 = sg*1.86
        for f, y in enumerate((1.28, 1.80, 2.32)):
            m.caja(V(x0, y, -1.56), Z, Y, X, (.20, .030, .62), lambda u, q, ce, n: W0 if n[1] > .5 else W1, b=.35)
            for s2 in (-1, 1): m.caja(V(x0 + s2*.50, y - .09, -1.62), X, Z, Y, (.025, .11, .07), G2, 'Metal', b=.3)
            for i in range(2):
                col = TN.tonos(TN.PELAJES[k][1]); base = np.clip(col[2]*1.12, 0, 1); claro = np.clip(col[0]*1.05, 0, 1); hondo = col[3]; k += 1; x = x0 + (-.27 if i == 0 else .25) + az.uniform(-.03, .03); h = (.30, .24)[(k + f) % 2]; r = (.115, .145)[(k + f) % 2]; c = V(x, y + .03, -1.53); n = 7
                fa = az.random(); m.loft([ovalo(c + Y*q, X, Z, r*w, r*w, n=n, p=2.1, fase=fa) for q, w in ((0, .80), (.03, 1.0), (h*.62, 1.0), (h*.72, .84))], base, f'Frasco{k - 1}', jit=0); m.loft([ovalo(c + Y*q, X, Z, r*w, r*w, n=n, p=2.1, fase=fa) for q, w in ((h*.72, .86), (h*.80, .66), (h*.86, .42), (h, .42), (h + .01, .50))], M0, jit=.04)
                bola(m, c + Y*(h + .035), (r*.50, .055, r*.50), W0, n=7, filas=(-.9, -.4, .4, .9))
    for sg in (-1, 1):                                                                                                  # toallas enrolladas, arriba de todo
        for i in range(3):
            c = V(sg*1.86 + (i - 1)*.26, 2.44 + .0, -1.55); m.loft([ovalo(c + Z*z, X, Y, r, r, n=9, p=2.0, fase=.5) for z, r in ((-.16, .085), (-.13, .105), (.13, .105), (.16, .085))], (S0, Q0, M0)[i], jit=.05)


def sillon(m):
    """El trono: respaldo con orejas, pies de garra y palanca."""
    m.en('Fijo'); c = V(-.98, 0, -.10); R = ry(math.radians(20)); q = lambda x, y, z: c + R @ V(x, y, z); ex, ez = R @ X, R @ Z
    m.loft([ovalo(q(0, y, 0), ex, ez, r, r, n=12, p=2.0, fase=.5) for y, r in ((.03, .44), (.09, .46), (.13, .34), (.17, .15), (.44, .13), (.47, .22), (.50, .30))], oro, 'Metal')
    m.loft([ovalo(q(0, y, .02), ex, ez, a, b, n=14, p=3.2, fase=.5) for y, a, b in ((.50, .40, .40), (.54, .47, .46), (.66, .49, .48), (.73, .43, .42))], lambda u, k, ce, n: mz(P1, P0, .8*max(0, n[1]) + .15) if u > .3 else P2, jit=.04)
    # respaldo
    def sec(t, w, g, y, z): return ovalo(q(0, y, z), ex, uni(ez*1.0 + Y*.12), w, g, n=14, p=3.0, fase=.5)
    m.loft([sec(0, .40, .07, .70, -.40), sec(0, .47, .105, .80, -.43), sec(0, .49, .11, 1.15, -.50), sec(0, .46, .105, 1.48, -.57), sec(0, .36, .07, 1.62, -.60)], lambda u, k, ce, n: mz(P1, P0, .25 + .5*max(0, np.dot(n, ez))), jit=.05)
    for x, y in ((-.22, .98), (.22, .98), (0, 1.18), (-.22, 1.36), (.22, 1.36)): p = q(x, y, -.355 - (y - .8)*.20); bola(m, p, (.030, .030, .022), G1, 'Metal', n=6, filas=(-.8, 0, .8))
    for sg in (1, -1):
        b = q(sg*.27, 1.56, -.59); U = uni(Y + ex*sg*.32 - ez*.15); S = uni(cruz(U, ez)); m.loft([np.array([b + U*t + S*s*w + ez*z for s, z in ((-1, -.06), (1, -.06), (.8, .07), (-.8, .07))]) for t, w in ((-.08, .17), (.12, .14), (.32, .012))], P1); m.loft([np.array([b + U*t + S*s*w + ez*z for s, z in ((-1, .05), (1, .05), (.6, .085), (-.6, .085))]) for t, w in ((-.02, .10), (.10, .08), (.22, .01))], K1)
        # brazos que terminan en pata
        m.tubo([q(sg*.50, .62, -.36), q(sg*.545, .90, -.30), q(sg*.55, .98, -.05), q(sg*.55, .97, .26)], [.055, .06, .068, .068], oro, 'Metal', n=6); bola(m, q(sg*.55, .97, .33), (.095, .075, .10), oro, 'Metal', n=8)
        for a in (-1, 0, 1): bola(m, q(sg*.55 + a*.055, .955, .41), (.032, .036, .038), oro, 'Metal', n=6, filas=(-.8, 0, .8))
        m.caja(q(sg*.55, 1.045, .02), ez, Y, ex, (.24, .028, .058), P1, b=.4)
    m.caja(q(0, .28, .56), ex, uni(Y*.5 + ez), uni(ez*.5 - Y), (.27, .11, .025), oro, 'Metal', b=.35); m.tubo([q(0, .38, .30), q(0, .30, .50)], [.05, .04], oro, 'Metal', n=6)
    m.tubo([q(.30, .30, .05), q(.50, .34, .12), q(.62, .46, .16)], [.022, .022, .018], G3, 'Metal', n=5); bola(m, q(.63, .49, .16), .042, S1, n=7)
    # la capa de corte, tirada sobre el brazo
    N = [[(q(.55 + .10*math.sin(v*3.1) + .03*v, 1.085 - .0*u - (0 if u < .3 else (u - .3)*.86), -.13 + .34*v + .02*math.sin(u*9)), uni(ex*(1 if u > .3 else .2) + Y*(.2 if u > .3 else 1))) for v in np.linspace(0, 1, 6)] for u in np.linspace(0, .95, 7)]
    tela(m, N, .012, lambda u, v, ce, n: Q1 if int(v*5.99) % 2 else M0, jit=.03)


def poste(m):
    """El poste de los peluqueros: gira la franja."""
    c = V(-3.42, 0, 1.52); m.en('Fijo')
    m.loft([ovalo(c + Y*y, X, Z, r, r, n=12, p=2.0, fase=.5) for y, r in ((0, .30), (.07, .30), (.12, .20), (.42, .085), (.56, .085), (.62, .21), (.70, .23), (.74, .19))], oro, 'Metal')
    m.loft([ovalo(c + Y*y, X, Z, r, r, n=12, p=2.0, fase=.5) for y, r in ((1.86, .19), (1.90, .23), (1.98, .21), (2.04, .12), (2.08, .10))], oro, 'Metal')
    for sg in (1, -1):
        U = uni(V(sg*.35, 1, 0)); b = c + V(sg*.115, 1.99, 0); m.loft([np.array([b + U*t + V(U[1], -U[0], 0)*s*w + Z*z for s, z in ((-1, -.03), (1, -.03), (.8, .04), (-.8, .04))]) for t, w in ((-.03, .085), (.07, .07), (.19, .008))], oro, 'Metal')
    bola(m, c + Y*2.16, .115, 'x' and G1, 'Farol', n=9)
    m.pieza('Poste', c + Y*1.30, 'Fijo'); n = 16; K = 15; COL = (S1, M0, Q1, M0)
    an = lambda y, f: np.array([c + V(math.cos(2*math.pi*(k + .5)/n + f)*.165, y, math.sin(2*math.pi*(k + .5)/n + f)*.165) for k in range(n)])
    for i in range(K):
        y0, y1 = .74 + 1.12*i/K, .74 + 1.12*(i + 1)/K; t = 2*math.pi*1.25/K; a, b = an(y0, t*i), an(y1, t*(i + 1))
        for k in range(n):
            p = np.array([a[k], b[k], b[(k + 1) % n], a[(k + 1) % n]]); nn = uni(np.cross(p[1] - p[0], p[2] - p[0])); m.cara(p, nn, np.clip(np.asarray(COL[(k//2) % 4])*az.uniform(.97, 1.03), 0, 1), 'Pelo')


def pizarra(m):
    """El letrero: una tijera de oro que corta sola y, abajo, un peine."""
    c = V(3.36, 0, 1.62); R = ry(math.radians(-14)); q = lambda x, y, z: c + R @ V(x, y, z); ex, ez = R @ X, R @ Z; m.en('Fijo')
    for sg in (1, -1):
        m.caja(q(sg*.40, .62, .0), ex, ez, uni(Y - ez*.10), (.045, .04, .64), W1, b=.35); m.caja(q(sg*.36, .50, -.30), ex, ez, uni(Y + ez*.34), (.035, .03, .52), W2, b=.35)
    U = uni(Y - ez*.10); N = uni(ez + Y*.10); o = q(0, .74, .01)
    m.caja(o, ex, U, N, (.38, .44, .028), P3, b=.3)
    for s, h in ((1, .47), (-1, .47)): m.caja(o + U*s*h, U, N, ex, (.045, .045, .42), oro, 'Metal', b=.35)
    bola(m, o + U*.60, (.09, .08, .06), G1, 'Metal', n=8); huellita(m, o + U*.60 + N*.06, N, U, .055, P2, 'Pelo', .012)
    g = o - U*.29 + N*.04                                                                                                  # el peine
    m.caja(g + U*.045, U, N, ex, (.030, .014, .26), G0, 'Metal', b=.3)
    for i in range(10): m.caja(g + ex*(-.235 + .052*i) - U*.02, ex, N, U, (.011, .010, .055), G1, 'Metal', b=.3)
    pv = o + U*.13 + N*.05                                                                                                 # la tijera: dos hojas en un tornillo
    for l, sg in (('A', 1), ('B', -1)):
        m.pieza('Tijera' + l, pv, 'Fijo'); D = uni(U*math.cos(.30) + ex*sg*math.sin(.30)); S = uni(cruz(N, D)); z = N*(.010*sg)
        m.loft([np.array([pv + z + D*t + S*s*w*1.0 + N*h for s, h in ((-1, -.008), (1, -.008), (1, .010), (-1, .010))]) for t, w in ((-.02, .034), (.06, .036), (.20, .026), (.30, .004))], lambda u, k, ce, n: mz(A1, A0, .75), 'Metal', jit=.03)
        D2 = -uni(U*math.cos(.42) + ex*sg*math.sin(.42)); m.tubo([pv + z, pv + z + D2*.10, pv + z + D2*.15], [.022, .020, .020], oro, 'Metal', n=5); aro(m, pv + z + D2*.225, N, .062, .018, oro, n=11, n2=5, r2=.078)
    m.en('Fijo'); disco(m, pv + N*.026, N, .026, .012, G0, 'Metal', n=7)


def sobras(m):
    """Mechones de todos los colores en el piso, y la escoba apoyada."""
    m.en('Fijo'); L = [(1.75, .75, 11), (2.05, .45, 9), (.35, .95, 8), (-.2, 1.35, 10), (-1.9, .85, 4), (1.2, 1.45, 2), (-1.55, 1.40, 7), (2.3, 1.2, 0), (.75, .35, 5)]
    for x, z, p in L:
        t = TN.tonos(TN.PELAJES[p % len(TN.PELAJES)][1])
        for q in range(4): a = 1.57*q + az.uniform(-.4, .4); d = V(math.cos(a), .16, math.sin(a)); e = V(math.cos(a + 1.7), .0, math.sin(a + 1.7)); guedeja(m, V(x, .045 + .012*q, z) - d*.05, d, e, Y, az.uniform(.26, .36), .062, .040, t[3], t[1], perfil=((0, .3), (.35, 1), (.75, .7), (1, 0)), ese=.3)
    a, b = V(2.30, .10, -.55), V(2.56, 1.62, -1.35); m.tubo([a, b], [.026, .022], W0, n=6); D = uni(a - b)
    bola(m, a + D*.0, (.07, .05, .07), G2, 'Metal', n=7, eje=D)
    for i in range(10): t = 2*math.pi*i/10; e = V(math.cos(t), 0, math.sin(t)); m.mechon(a + e*.03, uni(D + e*.34), .30, .040, .020, G2, G1, arriba=e, dobla=e*.05)


# ------------------------------------------------------------------------------ el gato gigante
def en_cabeza(m, x, y, piezas=('Cabezota',)): q = m.pegar(piezas, [V(x, y, 7)], [V(0, 0, -1)], 14)[0]; return q
def pelo_en(p):
    """Qué color toca en cada lugar de la cabezota: atigrado por los lados y atrás; la cara, lisa."""
    x, y, z = p - HEAD; a = math.degrees(math.atan2(abs(x), z)); h = y/RAD[1]
    if z > 0 and abs(x) < 1.02 and h < -.10: return 'claro'
    if a >= 52 and math.sin(a*.155 + 1.1*h) > .62: return 'raya'
    return 'pelo'
TON = {'pelo': ((O3, O1), (O3, O0), (O2, O0), (O3, O1)), 'raya': ((O6, O5), (O6, O4), (O5, O4)), 'claro': ((C2, C0), (C3, C1), (C2, C1))}


def cabezota(m):
    m.pieza('Cabezota', V(0, 2.75, 0), 'Fijo'); c = HEAD
    def color(u, k, p, n):
        if n[1] < -.9: return K2
        return {'pelo': O2, 'raya': O5, 'claro': C1}[pelo_en(p)]
    ys = (-.47, -.44, -.22, .02, .28, .54, .76, .92, 1.0); m.loft([ovalo(c + Y*RAD[1]*y, X, Z, RAD[0]*max(.02, math.sqrt(max(0, 1 - y*y)))*(.97 if y < -.45 else 1), RAD[2]*max(.02, math.sqrt(max(0, 1 - y*y))), n=30, p=2.25, fase=.5) for y in ys], color, jit=.04)
    normal = lambda p: uni(V((p[0] - c[0])/RAD[0]**2, (p[1] - c[1])/RAD[1]**2, (p[2] - c[2])/RAD[2]**2))
    # el pelo largo, por filas desde abajo; cae hacia afuera y hacia abajo
    for j, (h, n) in enumerate(((-.40, 30), (-.16, 32), (.10, 32), (.36, 30), (.60, 24), (.80, 16), (.95, 8))):
        for i in range(n):
            a = 2*math.pi*(i + .5*(j % 2) + az.uniform(-.12, .12))/n; f = math.sqrt(1 - h*h); p = c + V(math.sin(a)*RAD[0]*f, h*RAD[1], math.cos(a)*RAD[2]*f); N = normal(p); q = p - c; ad = math.degrees(abs(math.atan2(q[0], q[2])))
            if ad < 52 and h < .7: continue                                                                             # la cara lleva pelo corto
            baja = uni(-Y - N*np.dot(-Y, N)); lado = uni(cruz(Y, N))*math.copysign(1, q[0]); d = uni(baja + lado*(-.30 if ad < 60 else .12) + N*.20) if h < .75 else uni(N*.3 + V(q[0], 0, q[2] - .4)*.6)
            que = pelo_en(p); k0, k1 = TON[que][az.randrange(len(TON[que]))]; L = (.80 if h < 0 else .66)*az.uniform(.88, 1.16)*(1.18 if ad > 120 and h < -.1 else 1); guedeja(m, p - N*.03 - baja*.10, uni(d + N*.35), uni(d - N*(.05 if h < -.3 else .22)), N, L, .155*az.uniform(.9, 1.15), .062, k0, k1, perfil=((0, .55), (.28, 1), (.66, .78), (1, 0)), ese=.12)
    # el pelo corto de la cara: sale de la nariz para arriba y para los lados, y deja libres los ojos
    nz = V(0, 3.10, 0); y = 2.96
    for j in range(10):
        n = 13 - (j % 2)
        for i in range(n):
            x = (i - (n - 1)/2)*.268 + az.uniform(-.03, .03); t = en_cabeza(m, x, y + az.uniform(-.02, .02))
            if t is None: continue
            p, N = t; q = p - c; ad = math.degrees(abs(math.atan2(q[0], q[2])))
            if ad > 56 or (abs(x) < .92 and y < 3.20) or (abs(x) < .34 and y < 3.42) or ((abs(x) - 1.02)/.52)**2 + ((y - 3.50)/.27)**2 < 1: continue
            v = V(p[0]*1.0, (p[1] - nz[1])*1.25, 0); d = uni(v - N*np.dot(v, N)); m_ = abs(abs(x) - (.13 + .26*max(0, y - 3.62))) < .085 and y > 3.60 or abs(abs(x) - (.52 + .55*max(0, y - 3.66))) < .10 and y > 3.66 or abs(x) < .06 and y > 4.0
            cl = not m_ and (abs(x) < .30 and y < 3.62 or y < 3.16); k0, k1 = (O6, O5) if m_ else (C2, C0) if cl else ((O2, O1), (O3, O1), (O2, O0))[az.randrange(3)]
            m.mechon(p - N*.01 - d*.10, uni(d + N*.22), .40*az.uniform(.9, 1.1), .135, .045, k0, k1, arriba=N, dobla=-N*.12, quilla=.3, perfil=((0, .55), (.40, 1), (.76, .74), (1, 0)))
        y += .125
    # los cachetes, que se juntan con las trenzas
    for sg in (1, -1):
        for i, (x, y, L) in enumerate(((1.62, 3.42, .74), (1.70, 3.18, .82), (1.66, 2.96, .80), (1.50, 2.80, .66), (1.95, 3.30, .70), (2.05, 3.04, .72))):
            q = en_cabeza(m, sg*x, y); p, N = q; cl = i in (1, 2, 3); guedeja(m, p - N*.02, uni(V(sg*1, -.05, .35)), uni(V(sg*.75, -1, .10)), N, L, .15, .065, C2 if cl else O3, C0 if cl else O1, perfil=((0, .55), (.28, 1), (.66, .78), (1, 0)), ese=.2)


def cara_(m):
    """Los ojos cerrados de gusto, la nariz y las bigoteras."""
    m.en('Cabezota')
    for sg in (1, -1):                                                                                                  # bigoteras
        p, _ = en_cabeza(m, sg*.40, 3.00); bola(m, p + V(sg*.02, -.04, .05), (.52, .30, .36), lambda u, k, ce, n: mz(C2, C0, min(1, max(0, .55 + .5*n[1] + .2*n[2]))), n=14, eje=Y, jit=.03)
        m.mechon(p + V(-sg*.02, -.26, .26), uni(V(sg*.05, -1, .05)), .25, .055, .045, C1, C0, arriba=Z)               # un colmillito que le asoma
        for i in range(3): m.gema(p + V(sg*(.12 + .13*i), .02 - .07*(i % 2), .40 - .055*i - .02*(i == 2)), uni(V(sg*.3*i, 0, 1)), .022, .012, L2, 'Pelo', n=5)
    p, _ = en_cabeza(m, 0, 3.22); nz = p + V(0, -.02, .24)
    m.loft([np.array([nz + V(x*w, y, z*g) for x, z in ((-1, -.6), (-.86, .35), (-.4, .95), (.4, .95), (.86, .35), (1, -.6), (.4, -1), (-.4, -1))]) for y, w, g in ((-.17, .05, .07), (-.08, .17, .15), (.03, .27, .19), (.09, .25, .17), (.115, .17, .11))], lambda u, k, ce, n: mz(K2, K0, min(1, max(0, .35 + .7*n[1] + .3*n[2]))), 'Piel', jit=.03)
    for sg in (1, -1): bola(m, nz + V(sg*.135, -.045, .125), (.045, .022, .03), U1, n=7, filas=(-.8, 0, .8))
    m.caja(nz + V(0, -.26, .10), X, Z, Y, (.018, .03, .09), U1, b=.3)
    for sg in (1, -1): m.tubo([nz + V(0, -.34, .10), nz + V(sg*.16, -.44, .115), nz + V(sg*.36, -.44, .06), nz + V(sg*.52, -.33, -.04)], [.026, .034, .034, .018], U1, n=6)
    for l, sg in (('D', 1), ('I', -1)):                                                                                 # ojos: ^ ^ cerrados; el derecho a veces se abre
        P = []
        for t in np.linspace(-1, 1, 9): q = en_cabeza(m, sg*1.02 + t*.40, 3.38 + .24*(1 - abs(t)**1.9)); P.append(q[0] + q[1]*.035)
        m.pieza('Cierra' + l, mz(P[0], P[-1], .5) + Y*.12, 'Cabezota'); m.tubo(P, [.035, .055, .066, .072, .074, .072, .066, .055, .030], U1, n=7, arriba=Z)
        for k, (i, a) in enumerate(((0, 1.0), (1, .72), (2, .42)) if sg < 0 else ((8, 1.0), (7, .72), (6, .42))): e = uni(V(sg*a, .30 + .25*k, .35)); m.mechon(P[i] - e*.02, e, .22 - .03*k, .034, .024, U1, U1, arriba=Z)
        m.en('Cabezota')
        for i, x in enumerate((.72, .95, 1.20)): q, N = en_cabeza(m, sg*x, 3.90 + .05*(i == 1)); guedeja(m, q + N*.02, uni(V(sg*1, .35, .2)), uni(V(sg*1, -.35, 0)), N, .42, .085, .05, O6, O5, perfil=((0, .5), (.3, 1), (.7, .7), (1, 0)))          # las cejas
    q, N = en_cabeza(m, 1.02, 3.46); U = uni(Y - N*np.dot(Y, N)); S = cruz(U, N); m.pieza('OjoEspia', q + N*.02, 'Cabezota', escala=.002); o = q + N*.02
    ov = lambda a, b, z, n=18: np.array([o + S*math.cos(t)*a + U*math.sin(t)*b*(1 if math.sin(t) < 0 else .82) + N*(z - .10*(math.cos(t)*a)**2) for t in (2*math.pi*(k + .5)/n for k in range(n))])
    m.loft([ov(.40, .34, -.05), ov(.40, .34, .045), ov(.34, .28, .075)], U1, 'Pelo', jit=.02); m.loft([ov(.345, .285, .05), ov(.335, .275, .095)], G1, 'IrisLuz', jit=0); m.loft([ov(.10, .235, .08), ov(.085, .215, .115)], U2, 'Pelo', jit=0); disco(m, o + S*(-.085) + U*.115 + N*.125, N, .050, .008, B0, 'Brillo', n=8)


def bigotes_(m):
    for l, sg in (('D', 1), ('I', -1)):
        p, _ = en_cabeza(m, sg*.72, 2.98); b = p + V(sg*.10, -.02, .20); m.pieza('Bigote' + l, b, 'Cabezota')
        for a, q in (([V(0, .10, 0), V(sg*.75, .34, .32), V(sg*1.45, .46, .34), V(sg*1.98, .38, .20)], .85), ([V(0, -.08, 0), V(sg*.66, -.16, .32), V(sg*1.20, -.42, .42), V(sg*1.50, -.72, .40)], .8)): m.tubo([curva(list(enumerate(b + x for x in a)), t) for t in np.linspace(0, 3, 8)], [.030*q*(1 - .9*(t/3)**1.6) for t in np.linspace(0, 3, 8)], C0, n=5)
        pt = [b, b + V(sg*.62, .13, .40), b + V(sg*1.22, .12, .62), b + V(sg*1.62, -.06, .70), b + V(sg*1.70, -.16, .71)]; m.tubo([curva(list(enumerate(pt)), t) for t in np.linspace(0, 4, 11)], [.034 - .014*t/4 for t in np.linspace(0, 4, 11)], C0, n=6)
        t = pt[-1]; m.pieza('Farol' + l, t, 'Bigote' + l); aro(m, t - Y*.03, Z, .035, .010, G1, n=9, n2=4); m.tubo([t - Y*.05, t - Y*.17], [.010, .010], G3, 'Metal', n=4); c = t - Y*.42
        m.loft([ovalo(c + Y*y, X, Z, r, r, n=10, p=2.0, fase=.5) for y, r in ((.17, .10), (.20, .125), (.23, .07), (.26, .03))], oro, 'Metal'); m.loft([ovalo(c + Y*y, X, Z, r, r, n=10, p=2.0, fase=.5) for y, r in ((-.22, .07), (-.20, .125), (-.17, .10))], oro, 'Metal')
        m.loft([ovalo(c + Y*y, X, Z, r, r, n=10, p=2.0, fase=.5) for y, r in ((-.18, .11), (-.10, .185), (0, .205), (.10, .185), (.18, .11))], G1, 'Farol', jit=0, jit_p=0)
        for k in range(5): t_ = 2*math.pi*(k + .25)/5; e = V(math.cos(t_), 0, math.sin(t_)); m.tubo([c + e*.12 + Y*.18, c + e*.205, c + e*.12 - Y*.18], [.010, .012, .010], G2, 'Metal', n=4)
        m.mechon(c - Y*.22, -Y, .18, .05, .05, S1, S2, arriba=Z)


def orejas_(m):
    """Las orejas del Maine Coon, 3,1 veces más grandes: con su mordisco, sus argollas y sus pinceles."""
    for sg in (1, -1):
        q = Modelo('o', 5); materiales(q); q.pieza('Cabeza', HC); b = oreja_de_gato(q, sg); l = 'D' if sg > 0 else 'I'; pie = V(sg*1.50, 4.28, -.05); R = ry(math.radians(-sg*4)) @ rz(math.radians(-sg*5)); k = 3.1; m.pieza('Oreja' + l, pie, 'Cabezota')
        for p, n, c, mt in q.piezas['Oreja' + l]['caras']: m.cara([pie + R @ ((x - b)*k) for x in p], R @ n, c, mt)
        for i in range(9): t = 2*math.pi*i/9; e = V(math.cos(t), 0, math.sin(t)); m.en('Cabezota'); guedeja(m, pie + e*V(.34, 0, .16) - Y*.10, uni(e*.5 + Y), uni(e*1.0 + Y*.1), e, .46, .12, .06, O4, O1 if i % 3 else O0, perfil=((0, .6), (.3, 1), (.7, .7), (1, 0)))


def rulos(m):
    """Los rulos de la permanente, cada uno con su mechón enrollado."""
    m.en('Cabezota'); L = [(0, 1.30, 0, 1.0, S1), (0, .62, 0, 1.12, Q1), (0, -.10, 0, 1.10, S1), (-.78, .98, .30, .84, Q1), (.78, .98, -.30, .84, G1), (-.80, .30, .16, .92, G1), (.80, .30, -.16, .92, Q1)]
    for x, z, gi, k, col in L:
        y = HEAD[1] + RAD[1]*math.sqrt(max(0, 1 - (x/RAD[0])**2 - (z/RAD[2])**2)); N = uni(V(x/RAD[0]**2, (y - HEAD[1])/RAD[1]**2, z/RAD[2]**2)); r = .235*k; c = V(x, y, z) + N*r*1.02; E = uni(cruz(N, V(math.sin(gi), 0, math.cos(gi)))); S, N2 = marco(E, N); w = .40*k
        cil = lambda t, f, n=12: np.array([c + E*t + (S*math.cos(a) + N2*math.sin(a))*r*f for a in (2*math.pi*(q + .5)/n for q in range(n))])
        m.loft([cil(-w, .86), cil(-w, 1.0), cil(-w + .05, 1.0), cil(-w + .06, .88), cil(w - .06, .88), cil(w - .05, 1.0), cil(w, 1.0), cil(w, .86)], col, jit=.03)
        for sg in (1, -1): m.loft([cil(sg*w*1.002, .62), cil(sg*w*1.02, .60)], np.asarray(col)*.45, jit=0)
        n = 5
        for i in range(n):                                                                                              # el pelo enrollado: vueltas gordas, una al lado de la otra
            t = (i - (n - 1)/2)*(2*w - .38)/n; m.loft([cil(t + d*(w*2 - .38)/n, f) for d, f in ((-.52, .84), (-.26, 1.08), (.26, 1.10), (.52, .84))], lambda u, q, ce, nn, i=i: mz(O3, O1, .5 + .4*math.sin(q*1.3 + i)) if i != 2 else mz(O2, O0, .5 + .4*math.sin(q*1.3)), jit=.06)
        for i in range(3): p = c - N*r*.5 + E*(i - 1)*.20*k; d = uni(V(p[0]*.25, 0, 1.0 if z > .5 else -.6) + N*.1); guedeja(m, p, uni(d + N*.2), uni(d - N*.5), N, .52*k, .11, .05, O4, O1, perfil=((0, .6), (.3, 1), (.7, .7), (1, 0)))
        m.tubo([c - E*w*1.05 + N2*r*.4, c + E*w*1.05 + N2*r*.4*.9], [.016, .016], A0, 'Metal', n=5)


def columnas(m):
    """Las dos trenzas que le caen hasta el suelo."""
    for sg, l in ((1, 'D'), (-1, 'I')):
        a = random.Random(60 + sg); Pt = [V(sg*2.30, 3.05, 1.12), V(sg*2.58, 2.70, 1.42), V(sg*2.62, 2.10, 1.50), V(sg*2.62, 1.40, 1.50), V(sg*2.62, .82, 1.50), V(sg*2.62, .50, 1.50)]
        trenza_gorda(m, 'Columna' + l, 'Cabezota', Pt, .27, 1, [(V(sg*x, y, z), V(sg*b, c, d)) for x, y, z, b, c, d in ((2.05, 3.42, .95, .8, -.2, .5), (2.38, 3.36, .55, .9, -.3, .4), (1.85, 3.12, 1.35, .7, -.1, .7))], V(sg*.25, .02, 1), a)
        c = V(sg*2.62, .62, 1.50); aro(m, c, Y, .185, .055, S1 if sg > 0 else Q1, 'Pelo', n=14, n2=6)                 # el moño
        for s2 in (1, -1):
            for q in (0, 1): d = uni(V(s2*(.9 - .3*q), .45 - 1.1*q, .25)); guedeja(m, c + V(0, 0, .20), d, uni(d + V(0, -.5, 0)), Z, .34, .095, .03, S2 if sg > 0 else Q2, S0 if sg > 0 else Q0, perfil=((0, .35), (.4, 1), (.8, .95), (1, .55)))
        bola(m, c + V(0, 0, .25), .062, G1, 'Metal', n=8); m.en('Fijo'); m.loft([ovalo(V(sg*2.62, y, 1.50), X, Z, r, r, n=12, p=2.0, fase=.5) for y, r in ((0, .34), (.05, .34), (.09, .28))], oro, 'Metal')


def tijera():
    """La de Rulo, en la mano derecha: de oro, casi tan grande como su mano, y siempre cortando."""
    m = Modelo('Tijera', 5); materiales(m); K = 1.75; pv = V(-.030, -.175, .100); m.pieza('Mango', V(0, 0, 0)); N = uni(V(1, 0, .20)); U = uni(V(.0, -.62, 1)); U = uni(U - N*np.dot(U, N)); ex = cruz(U, N); disco(m, pv + N*.016, N, .015*K, .008, G0, 'Metal', n=7)
    for l, sg in (('A', 1), ('B', -1)):
        m.pieza('Hoja' + l, pv, 'Mango'); D = uni(U*math.cos(.10) + ex*sg*math.sin(.10)); S = uni(cruz(N, D)); z = N*(.007*sg)
        m.loft([np.array([pv + z + D*t*K + S*s*w*K + N*h for s, h in ((-1, -.006), (1, -.006), (1, .007), (-1, .007))]) for t, w in ((-.01, .017), (.03, .019), (.12, .015), (.19, .002))], lambda u, k, c, n: mz(A1, A0, .8), 'Metal', jit=.03)
        D2 = -uni(U*math.cos(.38) + ex*sg*math.sin(.38)); m.tubo([pv + z, pv + z + D2*.055*K, pv + z + D2*.075*K], [.013*K, .012*K, .012*K], oro, 'Metal', n=5); aro(m, pv + z + D2*.108*K, N, .031*K, .010*K, oro, n=10, n2=5, r2=.037*K)
    def corta(t): u = t*4; k = math.sin(math.pi*(u % 1))**2 if u < 5 else 0; return {'Hoja' + l: dict(r=eje_giro(N, sg*(.30*k + .04))) for l, sg in (('A', 1), ('B', -1))}
    m.clip('Corta_loop', 2.5, corta, 30); return m


def peineta():
    """El peine que Rulo lleva clavado en el copete."""
    m = Modelo('Peineta', 5); materiales(m); m.pieza('Peineta', V(0, 0, 0)); c = V(-.165, .345, .075); ex = uni(V(.86, .30, .20)); U = uni(V(-.42, 1, .12)); U = uni(U - ex*np.dot(U, ex)); N = cruz(ex, U); w = .155
    m.loft([np.array([c + ex*x*w + U*y + N*z for x, y in ((-1, -.020), (1, -.020), (1, .018), (.72, .050), (-.72, .050), (-1, .018))]) for z in (-.014, .014)], Q1)
    for i in range(9): m.caja(c + ex*(-.136 + .034*i) - U*.075, ex, N, U, (.0105, .0100, .062), Q0, b=.3)
    for x in (-.075, 0, .075): m.gema(c + ex*x + U*.012 + N*.018, N, .016, .012, G0, 'Metal', n=6)
    return m


def armar():
    m = Modelo('Peluqueria', 5); materiales_(m); piso(m); pared(m); espejo(m); frascos(m); sillon(m); poste(m); pizarra(m); sobras(m); cabezota(m); cara_(m); bigotes_(m); orejas_(m); rulos(m); columnas(m)
    for q in m.piezas.values():                                                                                        # cada cara con su propio material, sin pasar de lo que entiende el juego
        for f in q['caras']: assert f[3] in m.mats, f[3]
    m.hornear_luz(sin_piezas=('OjoEspia',), sin_mats=('Farol', 'Espejo', 'Reflejo', 'Brillo', 'IrisLuz'), dist=1.1, dirs=120, minimo=.40)
    return m


# ------------------------------------------------------------------------------ la vida del puesto
def vida(t):
    w = lambda n, f=0.0: math.sin(2*math.pi*(n*t/VUELTA + f)); P = {}; g = math.radians
    P['Poste'] = dict(r=ry(-2*math.pi*5*t/VUELTA))
    P['Cabezota'] = dict(r=rz(g(.5*w(3))) @ rx(g(.7*w(6, .1))), s=(1 + .004*w(6), 1 + .012*w(6), 1 + .004*w(6)))
    for l, sg in (('D', 1), ('I', -1)):
        P['Bigote' + l] = dict(r=rz(g(sg*(1.6*w(6, .15*sg) + .8*w(13, .3)))) @ ry(g(sg*1.2*w(9, .2)))); P['Farol' + l] = dict(r=rz(g(4.5*w(11, .2 + .3*sg))) @ rx(g(3.5*w(14, .1*sg))))
        P['Columna' + l + '0'] = dict(r=rz(g(.8*w(5, .1*sg))))
    def sacude(t0, k=1.0): u = t - t0; return 0 if u < 0 or u > 1.1 else k*math.sin(u*2*math.pi*3.2)*math.exp(-u*3.2)*min(1, u*12)*min(1, (1.1 - u)*6)
    P['OrejaD'] = dict(r=rz(g(-15*sacude(4.0) - 11*sacude(17.5) + 1.2*w(4))) @ rx(g(8*sacude(4.0)))); P['OrejaI'] = dict(r=rz(g(13*sacude(9.2) + 11*sacude(17.7) + 1.2*w(4, .4))) @ ry(g(10*sacude(9.2))))
    def corta(t0): u = (t - t0)/.42; return 0 if u < 0 or u > 1 else math.sin(math.pi*u)
    ab = 1 - max(corta(x) for x in (2.0, 2.5, 3.0, 10.0, 10.5, 14.0, 14.5, 15.0, 21.0, 21.5)); N = uni(ry(math.radians(-14)) @ (Z + Y*.10))
    for l, sg in (('A', 1), ('B', -1)): P['Tijera' + l] = dict(r=eje_giro(N, g(sg*17*(1 - ab))))
    k = suave(min(1, max(0, (t - 12.0)/.22)))*(1 - suave(min(1, max(0, (t - 14.1)/.25)))); mira = 0                      # abre un ojo, mira para los dos lados y se hace el dormido
    P['OjoEspia'] = dict(s=(max(.002, min(1, k*1.02)), max(.002, k), max(.002, min(1, k*1.02)))); P['CierraD'] = dict(s=(1, 1, 1) if k < .05 else (max(.002, 1 - k*1.4),)*3)
    return P


def main():
    t0 = time.time(); m = armar(); n = {k: sum(len(f[0]) - 2 for f in q['caras']) for k, q in m.piezas.items()}; print('triángulos', sum(n.values()), n, '%.0f s' % (time.time() - t0))
    m.clip('Vida_loop', VUELTA, vida, 15)
    r = m.escribir_juego(SAL, fps=15, niveles=[('PielBaja', 9500, {'Fijo': .62, 'Cabezota': 1.25, 'OjoEspia': 0, 'TijeraA': 2, 'TijeraB': 2, 'Poste': 1.5, 'Foquitos': 1.5, 'BigoteD': 4, 'BigoteI': 4, 'FarolD': 1.6, 'FarolI': 1.6, 'CierraD': 2.5, 'CierraI': 2.5, 'OrejaD': 1.0, 'OrejaI': 1.0, 'ColumnaD0': 1.15, 'ColumnaI0': 1.15}, 60)], entera=(22000, {'Fijo': .9, 'Foquitos': 3, 'FarolD': 1.6, 'FarolI': 1.6, 'Cabezota': 1.2, 'CierraD': 2, 'CierraI': 2, 'OjoEspia': 2, 'TijeraA': 2, 'TijeraB': 2, 'Poste': 1.6, 'ColumnaD0': .9, 'ColumnaI0': .9}, 46), bajo=0, ralear=lambda n: (.004, .002, .002))
    print(r, '%.0f s' % (time.time() - t0))
    for q in (tijera(), peineta()): q.hornear_luz(dist=.10, minimo=.55); print(q.nombre, q.escribir_juego(os.path.join(os.path.dirname(SAL), q.nombre.lower() + '.glb'), bajo=0))
if __name__ == '__main__': main()
