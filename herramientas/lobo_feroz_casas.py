"""Las tres casas de los chanchitos, para el video del Lobo Feroz: cada una es su propio .glb, armada con pedazos sueltos que salen volando con física.

  Casa_paja.glb       Quieta_loop, Tiembla, Vuela
  Casa_palos.glb      Quieta_loop, Tiembla, Vuela
  Casa_ladrillos.glb  Quieta_loop, Tiembla (y aguanta), Cae (cuando sopla Merienda)

La puerta mira a +Z, que es de donde viene el soplido. Medidas del mundo (metros).

  python3 herramientas/lobo_feroz_casas.py [carpeta de salida]
"""
import math, os, random, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from prismas import *
from placas import linea, franja, region, placa, ribete
from raton_ladron import bola, aro, disco, cuerda
from raton_ladron_huesos import mezcla_giro, lleva, TAU, I3
from lobo_feroz_bosque import NI, MA, PA, LA, TE, BL, NE, RO, X, Y, Z, materiales

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def plano(o, ex, ey, n): o, ex, ey, n = (np.asarray(q, float) for q in (o, ex, ey, n)); return lambda u, v: (o + ex*u + ey*v, n)
def cartel(m, n, o, ex, ey, ez):
    from lobo_feroz_trofeos import numero
    m.caja(o, ex, ey, ez, (.20, .125, .022), MA[1], 'Mate', b=.3); m.caja(o + ez*.008, ex, ey, ez, (.170, .098, .020), BL, 'Mate', b=.3); numero(m, plano(o + ez*.030, ex, ey, ez), n, .15, RO, 'Mate', gr=.008, w=.17)
def nieve(m, P, r, az, aplana=.55):
    for p, k in P: bola(m, p, (r*k, r*k*aplana, r*k*az.uniform(.85, 1.1)), lambda u, q, c, n: mz(NI[2], NI[0], .5 + .5*n[1]), 'Mate', n=9, giro_=az.random(), jit=.03)

def casa_paja(m):
    az = random.Random(1); m.pieza('Casa', (0, 0, 0)); R_, H = 1.32, 1.62; N = 14; TO = (PA[0], PA[1], PA[1], PA[2], PA[2], PA[3]); m.pieza('Piso', (0, 0, 0), 'Casa'); disco(m, (0, .02, 0), Y, 1.55, .05, MA[2], 'Mate', n=20, col_canto=MA[3])
    m.pieza('Luz', (0, .8, 0), 'Casa'); bola(m, V(0, .85, 0), (.55, .55, .55), V(1, 1, 1), 'Ventana', n=8, jit=0)
    for i in range(N):
        a = TAU*(i + .5)/N; d = V(math.sin(a), 0, math.cos(a)); s = V(d[2], 0, -d[0]); w = R_*math.pi/N*1.02; pu = i in (0, N - 1); ve = i in (3, 10)
        if pu: continue
        m.pieza(f'Pared{i}', d*R_ + Y*H/2, 'Casa'); trozos = ((.0, H),) if not ve else ((0, .62), (1.16, H))
        for y0, y1 in trozos:
            for k in range(4):
                x = -w + 2*w*(k + .5)/4; o = d*(R_ + az.uniform(-.02, .02)) + s*x; m.tubo([o + Y*(y0 + .01), o + Y*(y0 + y1)/2 + d*.02, o + Y*(y1 + az.uniform(-.02, .05))], [w*.27, w*.31, w*.24], lambda u, q, c, n, t=mz(TO[az.randrange(5)], TO[az.randrange(6)], .5): mz(t, PA[3], .3*(q % 3 == 0)), 'Mate', n=6, arriba=d, jit=.08)
                for _ in range(3): q = o + d*w*.24 + Y*az.uniform(y0 + .05, y1); m.mechon(q, uni(Y*az.choice((-1, 1)) + d*.35 + s*az.uniform(-.3, .3)), az.uniform(.16, .34), .022, .012, PA[2], TO[az.randrange(3)], arriba=d, mat='Mate', quilla=.4)
        for y in (.42, 1.22): cuerda(m, [d*(R_ + .11) + s*x + Y*y for x in (-w, 0, w)], .026, RO, rgb('#8f1020'), mat='Mate') if not (ve and .62 < y < 1.16) else None
        if ve:
            o = d*(R_ + .04) + Y*.89; [m.caja(o + s*x + Y*y, s, Y, d, h, MA[0], 'Mate', b=.3) for x, y, h in ((0, .27, (w, .035, .07)), (0, -.27, (w*1.08, .040, .09)), (w*.95, 0, (.035, .27, .07)), (-w*.95, 0, (.035, .27, .07)), (0, 0, (.018, .26, .03)), (0, 0, (w, .018, .03)))]; nieve(m, [(o - Y*.225 + d*.05 + s*x, k) for x, k in ((-.16, 1), (.02, 1.2), (.17, .9))], .085, az, .4)
    m.pieza('Puerta', V(0, .62, R_ + .03), 'Casa'); f = plano(V(0, 0, R_ - .02), X, Y, Z); w = .40; placa(m, f, [(-w, .02), (w, .02), (w, .98)] + [(w*math.cos(t), .98 + .34*math.sin(t)) for t in np.linspace(0, math.pi, 9)[1:-1]] + [(-w, .98)], du=.16, dv=.6, grosor=.07, alza=.05, col=lambda u, v, p, n, d: (MA[0], MA[1], MA[0], mz(MA[0], MA[1], .5))[int((u + 2)/.16) % 4], mat='Mate', jit=.05); [m.caja(V(-.10, y, R_ + .05), X, Y, Z, (.28, .035, .016), NE, 'Metal', b=.3) for y in (.32, .90)]; bola(m, V(.27, .62, R_ + .075), .045, PA[1], 'Metal', n=8); cartel(m, 1, V(0, 1.10, R_ + .06), X, Y, Z)
    K = 11
    for i in range(K):
        a0 = TAU*i/K; am = a0 + math.pi/K; m.pieza(f'Techo{i}', V(math.sin(am)*.95, 2.15, math.cos(am)*.95), 'Casa'); f = lambda a, t: V(math.sin(a)*mz(.10, 1.86, t), mz(3.02, 1.42, t**1.12), math.cos(a)*mz(.10, 1.86, t)); A = np.linspace(a0, a0 + TAU/K, 4); m.loft([np.array([f(a, t) for a in A] + [f(a, t) - Y*.13 for a in A[::-1]]) for t in (0, .35, .7, .96)], PA[3], 'Mate', jit=.09)
        for t, n, L in ((.98, 6, .50), (.76, 5, .56), (.52, 4, .56), (.28, 3, .52)):
            for k in range(n): a = a0 + TAU/K*(k + .5 + az.uniform(-.3, .3))/n; p = f(a, t - .06); q = f(a, t); d = uni(q - p); nn = uni(np.cross(V(math.cos(a), 0, -math.sin(a)), d)); nn = nn if nn[1] > 0 else -nn; m.mechon(p + nn*.02 - d*.10, uni(d + nn*az.uniform(.02, .16)), L*az.uniform(.8, 1.2), .085, .034, PA[2], TO[az.randrange(4)], arriba=nn, dobla=(0, -.14, 0), mat='Mate', quilla=.4, perfil=((0, .8), (.35, 1), (.8, .8), (1, .15)), jit=.08)
        if i % 3 != 1: nieve(m, [(f(am + x, t) + Y*.11, k) for x, t, k in ((-.10, .42, 1.1), (.10, .56, 1.3), (-.02, .74, 1.0))], .20, az, .42)
    m.pieza('Punta', (0, 3.05, 0), 'Casa'); [m.mechon(V(0, 2.92, 0), uni(V(math.sin(g)*.5, 1, math.cos(g)*.5)), .52*az.uniform(.8, 1.2), .070, .035, PA[2], TO[az.randrange(4)], arriba=V(-math.sin(g), 0, -math.cos(g)), mat='Mate', quilla=.4) for g in np.linspace(0, TAU, 12)[:-1]]; aro(m, (0, 3.02, 0), Y, .13, .045, RO, 'Mate', n=12)
    for i in range(26): m.pieza(f'Brizna{i}', V(0, 1.3, .8), 'Casa', .002); [m.mechon(V(0, 1.3, .8) + V(az.uniform(-.05, .05), az.uniform(-.05, .05), 0), uni(V(az.uniform(-1, 1), az.uniform(-1, 1), az.uniform(-1, 1))), az.uniform(.25, .5), .022, .012, PA[2], TO[az.randrange(4)], mat='Mate', quilla=.5) for _ in range(4)]

def tronco(m, a, b, r, az, puntas=True):
    a, b = np.asarray(a, float), np.asarray(b, float); d = uni(b - a); t = mz(MA[1], MA[3], az.random()*.9); c = (a + b)/2 + V(az.uniform(-.012, .012), az.uniform(-.012, .012), az.uniform(-.012, .012)); m.tubo([a, c, b], [r, r*1.04, r*.92], lambda u, k, q, n, t=t: mz(t, MA[3], .45*(k % 3 == 0)), 'Mate', n=7, jit=.08)
    if puntas:
        for p, s in ((a, -1), (b, 1)): m.loft([ovalo(p + d*s*h, *marco(d), r*f, r*f, n=7, fase=.5) for h, f in ((-.005, .94), (.010, .80))], MA[0], 'Mate', jit=.05)
def casa_palos(m):
    az = random.Random(2); W, D, H, T = 1.30, 1.12, 1.62, 2.72; m.pieza('Casa', (0, 0, 0)); m.pieza('Piso', (0, 0, 0), 'Casa'); m.caja((0, .03, 0), X, Y, Z, (W + .15, .05, D + .15), MA[2], 'Mate', b=.2); m.pieza('Luz', (0, .8, 0), 'Casa'); bola(m, V(0, .85, 0), (.7, .55, .6), V(1, 1, 1), 'Ventana', n=8, jit=0)
    te = lambda x: H + (T - H)*(1 - abs(x)/W); k = 0
    for z in (D, -D):
        for g in range(5):
            m.pieza(f'Pared{k}', V(-W + 2*W*(g + .5)/5, H*.55, z), 'Casa'); k += 1
            for j in range(3):
                x = -W + 2*W*(g + (j + .5)/3)/5
                if z > 0 and abs(x) < .40: tronco(m, (x, 1.32, z), (x, te(x) - .03, z), .083, az, False); continue
                if z > 0 and .52 < x < 1.06: tronco(m, (x, .02, z), (x, .62, z), .083, az, False); tronco(m, (x, 1.16, z), (x, te(x) - .03, z), .083, az, False); continue
                tronco(m, (x, .02, z), (x, te(x) - .03 + az.uniform(-.02, .03), z), .083, az)
            if g % 2 == 0: cuerda(m, [V(-W + 2*W*(g + q)/5, y, z + math.copysign(.10, z)) for q in (0, .5, 1) for y in (1.46,)], .022, PA[1], PA[3], mat='Mate')
    for x in (W, -W):
        for g in range(4):
            m.pieza(f'Pared{k}', V(x, H*.5, -D + 2*D*(g + .5)/4), 'Casa'); k += 1
            for j in range(3): z = -D + 2*D*(g + (j + .5)/3)/4; tronco(m, (x, .02, z), (x, H + az.uniform(-.02, .03), z), .083, az)
            if g % 2: cuerda(m, [V(x + math.copysign(.10, x), 1.30, -D + 2*D*(g + q)/4) for q in (0, .5, 1)], .022, PA[1], PA[3], mat='Mate')
    m.pieza('Marco', V(.79, .89, D + .06), 'Casa'); [m.caja(V(.79 + x, .89 + y, D + .07), X, Y, Z, h, MA[0], 'Mate', b=.3) for x, y, h in ((0, .28, (.32, .04, .05)), (0, -.28, (.35, .045, .09)), (.29, 0, (.04, .28, .05)), (-.29, 0, (.04, .28, .05)), (0, 0, (.018, .27, .02)), (0, 0, (.28, .018, .02)))]; nieve(m, [(V(.79 + x, .665, D + .13), q) for x, q in ((-.2, 1), (0, 1.2), (.19, .9))], .09, az, .4)
    m.pieza('Puerta', V(0, .66, D + .05), 'Casa'); placa(m, plano(V(0, 0, D), X, Y, Z), [(-.38, .02), (.38, .02), (.38, 1.30), (-.38, 1.30)], du=.19, dv=.7, grosor=.07, alza=.05, col=lambda u, v, p, n, d: (MA[0], MA[1], mz(MA[0], MA[1], .5), MA[0])[int((u + 2.001)/.19) % 4], mat='Mate', jit=.05); [m.caja(V(0, y, D + .065), X, Y, Z, (.37, .06, .022), MA[2], 'Mate', b=.3) for y in (.28, 1.05)]; bola(m, V(.27, .66, D + .085), .045, PA[1], 'Metal', n=8); cartel(m, 2, V(0, 1.52, D + .13), X, Y, Z)
    c, s = W + .26, T - H; pe = math.atan2(T - H, W)
    for sg in (1, -1):
        dn = V(sg*math.cos(pe), -math.sin(pe), 0); no = V(sg*math.sin(pe), math.cos(pe), 0); L = (W + .24)/math.cos(pe)
        for g in range(5):
            z = -D - .22 + (2*D + .44)*(g + .5)/5; o = V(0, T + .05, z); m.pieza(f'Techo{(g if sg > 0 else g + 5)}', o + dn*L/2, 'Casa')
            for j in range(3): q = o + Z*((2*D + .44)/5*((j + .5)/3 - .5)); tronco(m, q + dn*.03 + no*.05, q + dn*(L + az.uniform(-.06, .08)) + no*.05, .085, az)
            if (g + (sg > 0)) % 2 == 0: nieve(m, [(o + dn*L*t + no*.15 + Z*x, k_) for t, x, k_ in ((.25, -.05, 1.1), (.50, .08, 1.3), (.78, -.02, 1.0))], .22, az, .42)
    m.pieza('Cumbrera', (0, T + .14, 0), 'Casa'); tronco(m, (0, T + .15, -D - .42), (0, T + .15, D + .42), .105, az); nieve(m, [(V(0, T + .25, z), k_) for z, k_ in ((-.9, 1), (-.5, 1.3), (-.1, 1), (.35, 1.4), (.8, 1.1))], .17, az, .5)

def casa_ladrillos(m):
    az = random.Random(3); W, D, H, T = 1.42, 1.22, 1.86, 3.02; m.pieza('Casa', (0, 0, 0)); m.pieza('Piso', (0, 0, 0), 'Casa'); m.caja((0, .04, 0), X, Y, Z, (W + .20, .07, D + .20), rgb('#8f8d88'), 'Mate', b=.2); m.pieza('Luz', (0, .8, 0), 'Casa'); bola(m, V(0, .95, 0), (.8, .65, .7), V(1, 1, 1), 'Ventana', n=8, jit=0)
    te = lambda x: H + (T - H)*(1 - abs(x)/W); LX, LY, J = .285, .118, .022; k = 0; MO, MO2 = rgb('#d8ccb6'), rgb('#a59880'); hu = {1: ((0, .66, .42, .72), (.86, 1.02, .30, .32), (-.86, 1.02, .30, .32)), -1: ()}
    def pared(ori, ex, n, a, techo, huecos, cols, filas):
        nonlocal k
        B = {}
        for j in range(int((T + .1)/(LY + J)) + 1):
            y0 = .11 + j*(LY + J); x = -a - (LX + J)*(.5 if j % 2 else 0)
            while x < a - .01:
                xa, xb = max(-a, x), min(a, x + LX); x += LX + J; c, ym = (xa + xb)/2, y0 + LY/2
                if xb - xa < .05 or ym > techo(c) - .03: continue
                if any(abs(c - q[0]) < q[2] + (xb - xa)/2 - .03 and abs(ym - q[1]) < q[3] + LY/2 - .02 for q in huecos): continue
                B.setdefault((min(cols - 1, int((c + a)/(2*a)*cols)), int(ym/filas)), []).append((xa, xb, y0))
        from shapely.geometry import box as cj; from shapely.ops import unary_union
        for (i, j), L in sorted(B.items()):
            q = np.mean([V((xa + xb)/2, y0 + LY/2, 0) for xa, xb, y0 in L], 0); m.pieza(f'Muro{k}', ori + ex*q[0] + Y*q[1], 'Casa'); k += 1
            for xa, xb, y0 in L: m.caja(ori + ex*(xa + xb)/2 + Y*(y0 + LY/2) + n*(.012 + az.uniform(-.008, .008)), ex, Y, n, ((xb - xa)/2, LY/2, .075), mz(LA[az.randrange(4)], LA[az.randrange(3)], .5), 'Mate', b=.16, jit=.05)
            placa(m, plano(ori, ex, Y, n), unary_union([cj(xa - J, y0 - J, xb + J, y0 + LY + J) for xa, xb, y0 in L]), du=.9, dv=.9, grosor=.12, alza=.055, col=MO, dentro=MO2, mat='Mate', jit=.04)
    for sg in (1, -1): pared(V(0, 0, sg*D), X, Z*sg, W, te, hu[sg], 5, .56)
    for sg in (1, -1): pared(V(sg*W, 0, 0), Z, X*sg, D, lambda c: H, (), 4, .56)
    m.pieza('Puerta', V(0, .74, D + .05), 'Casa'); w = .38; placa(m, plano(V(0, 0, D), X, Y, Z), [(-w, .10), (w, .10), (w, 1.06)] + [(w*math.cos(t), 1.06 + .30*math.sin(t)) for t in np.linspace(0, math.pi, 9)[1:-1]] + [(-w, 1.06)], du=.152, dv=.7, grosor=.07, alza=.06, col=lambda u, v, p, n, d: (rgb('#3f8f5a'), rgb('#377f4f'), rgb('#4fa56b'))[int((u + 3)/.152) % 3], mat='Mate', jit=.04); ribete(m, plano(V(0, 0, D), X, Y, Z), linea([(-.43, .10, 1), (-.43, 1.06), (-.30, 1.32), (0, 1.42), (.30, 1.32), (.43, 1.06), (.43, .10, 1)], n=3), .055, MO, 'Mate', n=6, alza=.08); [m.caja(V(-.10, y, D + .075), X, Y, Z, (.26, .035, .014), NE, 'Metal', b=.3) for y in (.40, 1.00)]; bola(m, V(.27, .72, D + .10), .045, PA[1], 'Metal', n=8); cartel(m, 3, V(0, 1.68, D + .12), X, Y, Z)
    for i, x in enumerate((.86, -.86)):
        m.pieza(f'Ventana{i}', V(x, 1.02, D + .08), 'Casa'); [m.caja(V(x + a, 1.02 + b, D + .09), X, Y, Z, h, BL if b > -.3 else MA[1], 'Mate', b=.3) for a, b, h in ((0, .33, (.33, .035, .05)), (0, -.34, (.37, .045, .10)), (.31, 0, (.035, .33, .05)), (-.31, 0, (.035, .33, .05)), (0, 0, (.018, .31, .02)), (0, 0, (.30, .018, .02)))]; nieve(m, [(V(x + a, .725, D + .15), q) for a, q in ((-.2, 1), (0, 1.2), (.21, .9))], .09, az, .4)
        for s in (1, -1): placa(m, plano(V(x + s*.52, 1.02, D + .10), X, Y, Z), [(-.155, -.32), (.155, -.32), (.155, .32), (-.155, .32)], [[(a*.045, .06 + b*.045) for a, b in ((0, -1.0), (-.95, .10), (-.70, .86), (0, .50), (.70, .86), (.95, .10))]], du=.103, dv=.5, grosor=.035, alza=.02, col=lambda u, v, p, n, d: (rgb('#3f8f5a'), rgb('#4fa56b'), rgb('#377f4f'))[int((u + 3)/.103) % 3], mat='Mate', jit=.04)
    pe = math.atan2(T - H, W); L = (W + .24)/math.cos(pe)
    for sg in (1, -1):
        dn = V(sg*math.cos(pe), -math.sin(pe), 0); no = V(sg*math.sin(pe), math.cos(pe), 0)
        for g in range(4):
            w = (2*D + .40)/4; z = -D - .20 + w*(g + .5); o = V(0, T + .10, z); m.pieza(f'Techo{(g if sg > 0 else g + 4)}', o + dn*L/2, 'Casa'); m.caja(o + dn*L/2 - no*.01, dn, no, Z, (L/2, .035, w/2 - .004), MA[2], 'Mate', b=.2)
            for j in range(7):
                for i in range(3): m.caja(o + dn*L*(1.02 - (j + .55)/7) + Z*(w*((i + .5)/3 - .5) + (.03 if j % 2 else -.03)*(0 if i in (0, 2) else 1)) + no*(.045 + .012*(j % 2)), uni(dn - no*.12), uni(no + dn*.12), Z, (L/7*.78, .022, w/6*.94), mz((TE[0], TE[1], TE[1], TE[2], TE[2], TE[3])[az.randrange(6)], TE[1], .35), 'Mate', b=.3, jit=.05)
            if (g + (sg < 0)) % 2 == 0: nieve(m, [(o + dn*L*t + no*.12 + Z*x, q) for t, x, q in ((.18, .1, 1.2), (.40, -.08, 1.4), (.66, .06, 1.2), (.90, -.03, .9))], .24, az, .40)
    m.pieza('Cumbrera', (0, T + .16, 0), 'Casa'); m.tubo([V(0, T + .16, z) for z in np.linspace(-D - .22, D + .22, 6)], [.075]*6, TE[3], 'Mate', n=6); nieve(m, [(V(0, T + .25, z), k_) for z, k_ in ((-1.0, 1.1), (-.55, 1.3), (-.1, 1.1), (.35, 1.4), (.85, 1.2))], .17, az, .5)
    c = V(.72, 2.70, -.55)
    for g in range(2):
        m.pieza(f'Chimenea{g}', c + Y*(.28 + .52*g), 'Casa')
        for j in range(4):
            y = -.12 + .135*(j + 4*g); q = 1.0 if g == 0 or j < 3 else 1.22
            for x in (1, -1):
                for z in (1, -1): m.caja(c + V(x*.135*q, y + .06, z*.135*q), X, Y, Z, (.128*q, .060, .128*q), mz(LA[az.randrange(4)], LA[1], .4), 'Mate', b=.18, jit=.05)
    m.loft([ovalo(c + Y*(1.0 + h), X, Z, r, r, n=9) for h, r in ((0, .15), (.16, .13))], NE, 'Mate')

# ------------------------------------------------------------------------------ física de los pedazos
G = 9.8
class Pedazo:
    """Un pedazo suelto: vuela, rebota, rueda y se acuesta."""
    def __init__(s, x0, t0, v, w, piso, az, T, tumba=True):
        s.t0, s.x0 = t0, np.asarray(x0, float); x, R = s.x0.copy(), I3.copy(); v, w = np.asarray(v, float).copy(), np.asarray(w, float).copy(); dt = 1/120; s.S = [(x.copy(), R.copy())]; b = 0
        for i in range(int((T - t0)/dt) + 2):
            v[1] -= G*dt; v *= 1 - .22*dt; x = x + v*dt; a = float(np.linalg.norm(w)); R = eje_giro(w/a, a*dt) @ R if a > 1e-4 else R
            if x[1] < piso:
                x[1] = piso; b += 1
                if v[1] < -.6: v[1] *= -.28; v[0] *= .62; v[2] *= .62; w *= .55
                else: v[1] = 0; v[0] *= 1 - 7*dt; v[2] *= 1 - 7*dt; w *= 1 - 9*dt
                if tumba and b > 1: k = int(np.argmax(np.abs(R[1]))) if False else int(np.argmax([abs((R @ e)[1]) for e in np.eye(3)])); e = R @ np.eye(3)[k]; ob = Y*np.sign(e[1] if abs(e[1]) > 1e-3 else 1); R = mezcla_giro(R, lleva(e, ob) @ R, min(1, 7*dt))
            s.S.append((x.copy(), R.copy()))
    def __call__(s, t):
        if t <= s.t0: return s.x0, I3
        k = (t - s.t0)*120; i = min(len(s.S) - 2, int(k)); f = min(1, k - i); a, b = s.S[i], s.S[i + 1]; return mz(a[0], b[0], f), b[1]
def temblor(t, i, k): return V(math.sin(t*47 + i*2.1), .5*math.sin(t*53 + i*1.3), math.sin(t*41 + i*.7))*.018*k, ry(.010*k*math.sin(t*44 + i)) @ rx(-.030*k + .012*k*math.sin(t*39 + i*1.7))
def clips(m, tipo):
    P = {n: m.piezas[n]['pivote'].copy() for n in m.orden}; az = random.Random(31); S = [n for n in m.orden if n not in ('Casa', 'Piso', 'Luz') and not n.startswith('Brizna')]; m.clip('Quieta_loop', 1.0, lambda t: {n: dict(r=I3) for n in S + ['Luz']}, 10); apaga = lambda t, a: dict(r=I3, s=max(.002, 1 - suave((t - a)/.16)))      # la lucecita de adentro se apaga cuando se van las paredes
    TT = 1.6 if tipo != 'ladrillos' else 3.0
    def tiembla(t):
        k = suave(t/.35)*(1 - suave((t - TT + .45)/.45)); d = {'Luz': dict(r=I3)}
        for i, n in enumerate(S):
            x, R = temblor(t, i, k*(1.0 + .9*(P[n][1] > 1.6))); d[n] = dict(r=R, t=x + V(0, .06*k*max(0, math.sin(t*23 + i)) if n.startswith(('Techo', 'Cumb', 'Punta')) else 0, 0))
        return d
    m.clip('Tiembla', TT, tiembla, 30)
    if tipo in ('paja', 'palos'):
        T = 3.4; F = {}; pesa = .85 if tipo == 'paja' else 1.0
        for i, n in enumerate(S):
            p = P[n]; alto = p[1]/3; t0 = .42 + .10*(1.3 - p[2])/2 + az.uniform(0, .10) - .10*n.startswith(('Techo', 'Punta', 'Cumb')); v = V(p[0]*az.uniform(1.6, 3.0) + az.uniform(-.9, .9), az.uniform(2.6, 5.4)*(.7 + .7*alto)/pesa**.5, -az.uniform(5.0, 9.5)/pesa + p[2]*.8); F[n] = Pedazo(p, t0, v, V(az.uniform(-7, 2), az.uniform(-4, 4), az.uniform(-5, 5)), .10 if n.startswith(('Pared', 'Techo')) else .07, az, T)
        def vuela(t):
            d = {'Luz': apaga(t, .44)}
            for i, n in enumerate(S):
                f = F[n]
                if t < f.t0: x, R = temblor(t, i, 1.5*suave(t/.3)); d[n] = dict(r=R, t=x)
                else: x, R = f(t); d[n] = dict(r=R, t=x - P[n])
            for i in range(26 if tipo == 'paja' else 0): u = (t - .42 - .02*(i % 9))/1.9; k = 'Brizna%d' % i; r = random.Random(i); d[k] = dict(r=ry(6*u + i) @ rx(7*u + i), t=V(r.uniform(-1.2, 1.2) + r.uniform(-2, 2)*u, r.uniform(-.9, 1.3) + 2.4*u - 2.6*u*u, -.6 - r.uniform(5, 11)*u), s=max(.002, suave(min(1, u*7))*(1 - suave((u - .7)/.3)))) if 0 < u < 1 else dict(r=I3, s=.002)
            return d
        m.clip('Vuela', T, vuela, 30)
    else:
        T = 3.6; F = {}; pri = min((n for n in S if n.startswith('Muro')), key=lambda n: abs(P[n][0] - .45) + abs(P[n][1] - .30)*1.2 + abs(P[n][2] - 1.22)*4)      # un ladrillo de abajo, adelante: con ese se viene todo
        for i, n in enumerate(S):
            p = P[n]; r = math.hypot(p[0], p[2])
            if n == pri: F[n] = Pedazo(p, .25, V(.12, .1, .9), V(2.2, 0, 0), .10, az, T); continue
            t0 = .95 + .16*(1.3 - p[2])/2.6 + .10*(1.5 - p[1]) + az.uniform(0, .10) + (.10 if n.startswith(('Techo', 'Cumb', 'Chim')) else 0); q = uni(V(p[0], 0, p[2])) if r > .05 else V(0, 0, 1); v = q*az.uniform(.5, 1.7) + V(az.uniform(-.3, .3), az.uniform(-.2, .5), .5); piso = .10 + max(0, .62*(1 - r/1.7))*az.uniform(.4, 1) + (.42*(1 - min(1, abs(p[0])/1.6)) if n.startswith(('Techo', 'Cumb')) else 0); F[n] = Pedazo(p, t0, v, V(q[2]*az.uniform(.5, 2.4), az.uniform(-.8, .8), -q[0]*az.uniform(.5, 2.4)), piso, az, T, tumba=not n.startswith('Techo'))
        def cae(t):
            d = {'Luz': apaga(t, 1.02)}
            for i, n in enumerate(S):
                f = F[n]
                if t < f.t0: x, R = temblor(t, i, .55*suave((t - .55)/.3)); d[n] = dict(r=R, t=x)
                else: x, R = f(t); d[n] = dict(r=R, t=x - P[n])
            return d
        m.clip('Cae', T, cae, 30)

if __name__ == '__main__':
    d = next((a for a in sys.argv[1:] if not a.startswith('--')), os.path.join(RAIZ, 'arte3d/pruebas/lobo'))
    for n, f in (('paja', casa_paja), ('palos', casa_palos), ('ladrillos', casa_ladrillos)): m = Modelo('Casa_' + n, 4); materiales(m); f(m); m.hornear_luz(sin_mats=('Ventana',), sin_piezas=('Luz',), dirs=48, dist=1.0, minimo=.45, suelo=0); clips(m, n); print(m.escribir(os.path.join(d, f'Casa_{n}.glb')))
