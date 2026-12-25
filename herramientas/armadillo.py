"""Armadillo caballero (Fortaleza del Huargo, Nv 20, minijefe), hecho desde cero: Don Rodela, que nació con la armadura puesta, y Miga, la hormiga que es su escudera.

Un armadillo ya es un caballero: láminas que se montan una sobre otra, cola de maza y un hocico que calza justo en la visera de un yelmo. Al cerrarse queda una bola perfecta,
porque todas las láminas giran sobre el mismo eje, como la visera. Los armadillos comen hormigas; él juró por su honor no comerse a la suya, y el que no está de acuerdo es su lengua.

    python3 herramientas/armadillo.py salida.glb [--quieto | Clip1,Clip2]

Ejes: y arriba, +z adelante, «D» = +x. Medidas en bloques (el Maine Coon mide 1,83).
"""
import math, os, sys
import numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI)
from armadillo_formas import *
from blando import Blando, marco3
RAIZ = os.path.dirname(AQUI); SALIDA = os.path.join(RAIZ, 'arte3d/pruebas/armadillo/Armadillo_caballero.glb'); NOMBRE = 'Armadillo_caballero'
LADOS = (('D', 1), ('I', -1))

# ------------------------------------------------------------------------------ cabeza
HC = V(0, 1.665, .190)
CRA = Masa(elip(HC + V(0, .004, -.012), (.212, .200, .216)), (elip(HC + V(.092, -.078, .060), (.094, .082, .100)), .07), (elip(HC + V(-.092, -.078, .060), (.094, .082, .100)), .07))
def cara_(az, el, h=0.0): return CRA.desde(HC, az, el, h)
def angulos(c): q = np.asarray(c, float) - HC; r = np.linalg.norm(q); return math.degrees(math.atan2(q[0], q[2])), math.degrees(math.asin(q[1]/r))
# el hocico: radio y altura del eje según qué tan adelante (z medido desde el centro de la cabeza)
HZ = np.array([.02, .07, .12, .18, .24, .30, .36, .42, .460, .486, .498]); HR = np.array([.176, .160, .138, .115, .098, .085, .077, .071, .062, .042, .012])
def ej_(z): return -.070 - .100*max(0.0, z)/.5 + .030*max(0.0, (z - .30)/.2)**2          # apenas respingado
def hr(z): return float(np.interp(z, HZ, HR))
KB = -.30                                                       # a qué altura del hocico va la boca (en radios)
def labio(z, s, h=0.0): r = hr(z); return HC + V(s*(r*math.sqrt(1 - KB*KB)*.96 + h), ej_(z) + KB*r, z)
def sobre_hocico(z, a, h=0.0): r = hr(z) + h; t = math.radians(a); return HC + V(math.cos(t)*r*.96, ej_(z) + math.sin(t)*r, z)          # a = 0 a la derecha, 90 arriba
def color_piel(c, n, u=0, v=0):
    q = np.asarray(c, float) - HC; b = piel(c, n); b = mz(b, NZ0, .30*lim_(1.2 - math.hypot((abs(q[0]) - .125)/.055, (q[1] + .075)/.045)));          # cachetes colorados
    return mz(b, PI0, .55*lim_(-float(n[1])*1.2 - .1))
def cabeza(m):
    m.pieza('Cabeza', HC + V(0, -.150, -.075), m.nombre); az = np.linspace(-180, 180, 29)[:-1]
    malla(m, np.array([[cara_(a, e) for a in az] for e in (-88, -70, -54, -38, -24, -10, 4, 18, 32, 46, 60, 74, 89)]), color_piel, 'Piel', cv=True, ref=HC, jit=.03)
    # hocico: medio tubo abierto por abajo, donde va la boca
    A_ = np.linspace(-17.5, 197.5, 19); P = np.array([[sobre_hocico(z, a) for a in A_] for z in HZ]); malla(m, P, lambda c, n, u, v: mz(color_piel(c, n), PI0, .28*lim_(1 - abs(c[0])/.03)*lim_(float(n[1]))) if u < .80 else mz(color_piel(c, n), NZ0, .5), 'Piel', ref=lambda c: V(c[0], c[1] - HC[1] - ej_(c[2] - HC[2]), .15), jit=.028)
    for z in (.20, .26, .32): m.tubo([sobre_hocico(z, a, .0015) for a in np.linspace(32, 148, 9)], [.002] + [.0052]*7 + [.002], PI2, 'Piel', n=5, jit=.02)          # arrugas de tanto oler
    zz = (.05, .12, .20, .28, .36, .42, .455, .478); pal = np.array([[labio(z, s) + V(0, .012*(1 - s*s), 0) for s in (-1, -.5, 0, .5, 1)] for z in zz]); malla(m, pal, lambda c, n, u, v: mz(BOCA, BOCA2, lim_(u*1.3)), 'Piel', ref=lambda c: -Y, jit=.03)
    for s in (1, -1): m.tubo([labio(z, s, .001) for z in zz], [.0065]*7 + [.004], mz(PI2, NZ1, .4), 'Piel', n=6, jit=.02)
    m.tubo([labio(.478, s, .001) for s in (-1, -.5, 0, .5, 1)], [.0055]*5, mz(PI2, NZ1, .4), 'Piel', n=6, jit=.02)
    for s in (1, -1): p = labio(.440, s*.34) - V(0, .004, 0); m.caja(p - Y*.011, X, -Y, Z, (.0125, .0135, .0065), BL0, 'Piel', b=.35, jit=.02)          # dos dientes
    # frente: escudo de placas, como el de todo armadillo (se ve cuando se saca el yelmo) y tres pelos
    for i, (a, e, k) in enumerate([(0, 58, 1), (0, 78, 1), (24, 50, 1), (-24, 50, 1), (34, 68, 1), (-34, 68, 1), (180, 80, 1), (120, 74, 1), (-120, 74, 1), (0, 40, .8), (52, 46, .8), (-52, 46, .8), (150, 58, .9), (-150, 58, .9), (180, 60, 1), (85, 60, .9), (-85, 60, .9)]):
        p = cara_(a, e); n = CRA.normal(p); f = sobre(CRA, HC, n); calco(m, f, hexa(.050*k, .050*k), lambda c, n, i=i: acero(c, n)*(1 - .05*(i % 3)), 'Acero', h=.012, borde=AC3, centro=(0, 0), jit=.03)
    for i in range(3): p = cara_((-14, 8, 20)[i], 84); m.mechon(p, uni(V((-.35, .10, .45)[i], 1, -.2)), (.090, .115, .080)[i], .0062, .0050, PI3, PI2, arriba=Z, dobla=V(0, 0, -.45), mat='Pelo', perfil=((0, 1), (.5, .8), (1, 0)))
    n = HC + V(0, ej_(.478) + .034, .474); m.pieza('Nariz', n, 'Cabeza'); bola(m, n + V(0, .002, .004), (.047, .036, .034), lambda u, k, q, nn: mz(NZ2, NZ1, lim_(.25 + .8*float(nn[1]))), 'Piel', n=12, filas=(-.96, -.7, -.2, .35, .75, .96)); m.gema(n + V(-.012, .026, .022), uni(V(-.2, .8, .6)), .012, .004, BLANCO, 'Brillo', n=7); [m.gema(n + V(s*.019, -.010, .033), uni(V(s*.5, -.35, 1)), .0085, .0022, TINTA_, 'Piel', n=7) for s in (1, -1)]
    mandibula(m); ojos(m); orejas(m); bigote(m); yelmo(m)
def mandibula(m):
    """Larga y fina, con la lengua adentro. La lengua larga son ocho tramos que solo salen cuando le gana."""
    m.pieza('Mandibula', HC + V(0, ej_(.05) + KB*hr(.05), .040), 'Cabeza'); S = []
    for z in (.03, .08, .14, .20, .27, .34, .40, .438, .458):
        r = hr(z)*.985; w = r*math.sqrt(1 - KB*KB)*.95; y0 = ej_(z) + KB*r - .004; y1 = ej_(z) - r*.98; f = 1 if z < .43 else (.88 if z < .45 else .55); S.append(np.array([HC + V(w*f*x, y0 + (y1 - y0)*y, z) for x, y in ((1, .02), (.97, .30), (.80, .62), (.48, .90), (0, 1.0), (-.48, .90), (-.80, .62), (-.97, .30), (-1, .02), (-.5, 0), (0, 0), (.5, 0))]))
    m.loft(S, lambda u, k, c, n: mz(BOCA2, BOCA, lim_(1 - u)) if n[1] > .6 else mz(color_piel(c, n), PI0, .5), 'Piel', jit=.028); [m.tubo([labio(z, s) - V(s*.004, .006, .004) for z in (.05, .12, .20, .28, .36, .42, .452)], [.0060]*6 + [.004], mz(PI2, NZ1, .35), 'Piel', n=6, jit=.02) for s in (1, -1)]
    y = lambda z: ej_(z) + KB*hr(z); m.pieza('Lengua', HC + V(0, y(.12) - .004, .12), 'Mandibula'); m.loft([ovalo(HC + V(0, y(z) - .001 + .006*(i % 2), z), X, Y, w, h, n=10, p=2.4) for i, (z, w, h) in enumerate(((.10, .034, .010), (.18, .042, .014), (.27, .041, .014), (.35, .036, .013), (.40, .025, .010), (.418, .008, .004)))], lambda u, k, c, n: LEN if n[1] > .3 else LEN2, 'Piel', jit=.03)
    a = HC + V(0, y(.30), .30); an = m.nombre
    for i in range(NLE): m.pieza(f'Lengua{i}', a + Z*LLE*i, an, .002); an = m.nombre; q = lambda t, w, h: ovalo(a + Z*LLE*(i + t), X, Y, w, h, n=9, p=2.3); w0, w1 = LEW[i], LEW[i + 1]; m.loft([q(-.10, w0*.9, .013), q(.3, w0, .016), q(.8, w1, .016), q(1.10, w1*.9, .013)] + ([q(1.45, w1*.55, .009)] if i == NLE - 1 else []), lambda u, k, c, n: mz(LEN, LEN2, .4) if n[1] > .3 and abs(c[0]) < .010 else (LEN if n[1] > -.2 else LEN2), 'Piel', jit=.03)
NLE, LLE = 8, .10; LEW = (.040, .037, .033, .030, .028, .028, .032, .040, .034)

RO = .084; EC = {l: HC + V(s*.104, .078, .142) for l, s in LADOS}
def ojos(m):
    """Grandes, color miel, con párpados de piel y cejas de caballero viejo: gruesas, crema y muy movedizas."""
    capa = lambda c, r, f0, f1, nf, l0=-86, l1=86, nl=13: np.array([[c + r*V(math.sin(b), math.cos(b)*math.sin(a), math.cos(b)*math.cos(a)) for b in np.radians(np.linspace(l0, l1, nl))] for a in np.radians(np.linspace(f0, f1, nf))])
    anillos = lambda c, r, an, n=24: np.array([[c + r*V(math.sin(math.radians(a))*math.cos(g), math.sin(math.radians(a))*math.sin(g), math.cos(math.radians(a))) for g in (TAU*(k + .5)/n for k in range(n))] for a in an])
    for l, s in LADOS:
        c = EC[l]; m.pieza('Ojo' + l, c, 'Cabeza'); m.pieza('Globo' + l, c, 'Ojo' + l); P = anillos(c, RO, (.4, 10, 18, 26, 32, 35, 52, 68, 88, 110)); cols = (IR0, IR0, IR1, IR2, IR3)
        for i in range(9): malla(m, P[i:i + 2], (lambda q, i=i: (lambda p, nn, u, v: mz(mz(q, IR0, .60*lim_((c[1] - p[1])/.03)), IR2, .40*(int(v*24) % 2 == 0)*(i in (2, 3))) if i < 4 else q))(cols[i]) if i < 5 else (lambda p, nn, u, v: mz(ESCL, ESCL2, lim_((p[1] - c[1])/.07))), 'Iris' if i < 5 else 'Ojo', cv=True, ref=c, jit=.035 if i < 4 else .01)
        Q = lambda x, y, h=0.0, c=c: c + (RO + h)*V(math.sin(math.radians(x)), math.sin(math.radians(y))*math.cos(math.radians(x)), math.cos(math.radians(x))*math.cos(math.radians(y)))
        m.pieza('Pupila' + l, c + Z*RO, 'Globo' + l); f = lambda k, h: np.array([Q(16*k*math.cos(g), 17.5*k*math.sin(g), h) for g in (TAU*(j + .5)/16 for j in range(16))]); m.loft([f(1.0, -.001), f(1.0, .0030), f(.55, .0040), f(.05, .0043)], NEGRO, 'Tinta', (False, True), jit=0, jit_p=0)
        m.pieza('Destello' + l, c, 'Ojo' + l)
        for x, y, a in ((-13, 15, 8.6), (12, -14, 4.2), (1, 26, 2.6)): f = lambda k, h: np.array([Q(x + a*k*math.cos(t), y + a*k*math.sin(t), h) for t in (TAU*(j + .5)/9 for j in range(9))]); m.loft([f(1, .0050), f(1, .0072), f(.5, .0082)], BLANCO, 'Brillo', jit=0, jit_p=0)
        for nom, sg in (('Parpado', 1), ('Bajo', -1)):
            m.pieza(nom + l, c, 'Ojo' + l); r = RO + (.0092 if sg > 0 else .0070); malla(m, capa(c, r, 0, sg*150, 10), lambda p, nn, u, v, sg=sg: PI3 if u < .05 else (mz(PI3, PI2, lim_(.25 + u*1.6)) if sg > 0 else mz(PI2, PI1, .35 + .30*(int(u*9) % 2))), 'Piel', ref=c); malla(m, capa(c, r - .004, 0, sg*40, 3), PI3, 'Piel', ref=c, dentro=True)
            bs = np.radians(np.linspace(-88, 88, 17)); m.tubo([c + (r + .0010)*V(math.sin(q), 0, math.cos(q)) for q in bs], [.004] + [.0078 if sg > 0 else .0054]*15 + [.004], TINTA_ if sg > 0 else PI2, 'Piel', n=6, jit=.02)
        # ceja: mechones crema peinados hacia afuera
        r = RO + .014; e = lambda b: math.radians(45 + 4*(b/60)**2); arco = lambda b, k=0.0: c + (r + k)*V(math.sin(math.radians(s*b)), math.cos(math.radians(b))*math.sin(e(b)), math.cos(math.radians(b))*math.cos(e(b))); m.pieza('Ceja' + l, c + r*V(0, math.sin(math.radians(45)), math.cos(math.radians(45))), 'Ojo' + l)
        m.tubo([arco(b) for b in np.linspace(-46, 50, 9)], [.007, .0135, .0165, .0175, .0175, .0165, .0150, .0120, .005], lambda u, k, q, nn: mz(PE3, PE2, lim_(.45 + .8*float(nn[1]))), 'Pelo', n=7, jit=.04)
        for i, b in enumerate(np.linspace(-44, 52, 9)): o = uni(arco(b) - c); L = .046 + .030*(i/8)**1.5; m.mechon(arco(b, .004), uni(V(s*(.55 + .5*i/8), .55 - .18*i/8, .15) + o*.55), L, .0165, .0115, PE3, PE1 if i % 2 else PE2, arriba=o, dobla=V(s*.10, -.35, 0), mat='Pelo', quilla=.7, perfil=((0, .8), (.35, 1), (.7, .6), (1, 0)))
        fr = Q(0, 0); sup = lambda x, y, h=.021, Q=Q: Q(x, y, h)
        m.pieza('Risa' + l, fr, 'Ojo' + l, .002); m.tubo([sup(x, -12 + 25*math.cos(math.radians(x*2.05))) for x in np.linspace(-40, 40, 9)], [.003] + [.0092]*7 + [.003], TINTA_, 'Piel', n=5, jit=0)
        m.pieza('Paz' + l, fr, 'Ojo' + l, .002); m.tubo([sup(x, 2 - 17*math.cos(math.radians(x*2.05))) for x in np.linspace(-40, 40, 9)], [.003] + [.0092]*7 + [.003], TINTA_, 'Piel', n=5, jit=0)
        m.pieza('Aprieta' + l, fr, 'Ojo' + l, .002); m.tubo([sup(-s*30, 20, .029), sup(s*22, 0, .033), sup(-s*30, -20, .029)], [.005, .0105, .005], TINTA_, 'Piel', n=5, jit=0)          # > <
        tapa = lambda: m.loft([np.array([sup(38*math.cos(t), 38*math.sin(t), h) for t in (TAU*(j + .5)/18 for j in range(18))]) for h in (.010, .014)], ESCL, 'Ojo', (False, True), jit=0)
        m.pieza('Equis' + l, fr, 'Ojo' + l, .002); tapa(); [m.tubo([sup(-26*k, -26), sup(0, 0, .025), sup(26*k, 26)], [.008, .010, .008], TINTA_, 'Piel', n=5, jit=0) for k in (1, -1)]
        m.pieza('Mareo' + l, fr, 'Ojo' + l, .002); tapa(); m.tubo([sup((4 + k)*math.cos(k*.52), (4 + k)*math.sin(k*.52), .017) for k in range(31)], [.0052]*30 + [.002], TU4, 'Piel', n=4, jit=0)
        m.pieza('Agua' + l, c, 'Ojo' + l, .002); m.tubo([c + (RO + .012)*V(math.sin(b_), -.32 - .20*math.cos(b_*1.1), math.cos(b_)*.92) for b_ in np.radians(np.linspace(-46, 46, 9))], [.003, .010, .014, .016, .017, .016, .014, .010, .003], BLANCO, 'FxAgua', n=6, jit=0, aplana=.8)

OB = {l: (cara_(s*116, 46), uni(V(s*.40, 1, -.26))) for l, s in LADOS}; LO = .330
def orejas(m):
    """Largas y paradas como las de un burro: asoman por dos agujeros del yelmo y dicen lo que él no quiere decir."""
    for l, s in LADOS:
        b, d = OB[l]; f = uni(V(s*.40, .05, 1) - d*np.dot(V(s*.40, .05, 1), d)); w = np.cross(d, f); W_ = lambda t: float(np.interp(t, (-.08, .04, .22, .45, .68, .86, 1.0), (.034, .044, .070, .080, .068, .040, .004))); c = lambda t: b + d*LO*t - f*.030*math.sin(math.pi*t*.9)
        for i, (t0, t1) in enumerate(((-.08, .50), (.46, 1.0))):
            m.pieza(f'Oreja{l}{i}', c(max(0.0, t0)), 'Cabeza' if i == 0 else f'Oreja{l}0'); T = np.linspace(t0, t1, 7); k = lambda t, x: c(t) + w*W_(t)*x - f*.030*(1 - x*x)*(W_(t)/.08) ; P = np.array([[k(t, x) for x in (-1, -.72, -.36, 0, .36, .72, 1)] for t in T]); N = np.array([[uni(f + w*x*-.75) for x in (-1, -.72, -.36, 0, .36, .72, 1)] for t in T])
            pano(m, P - N*.006, N, .012, lambda c_, n, u, v: mz(NZ0, PI1, abs(v - .5)*2.2) if abs(v - .5) < .40 else PI1, 'Piel', dorso=lambda c_, n, u, v: mz(PI2, PI1, lim_(.4 + .5*float(n[1]))), borde=PI1, jit=.03)
            [m.tubo([k(t, x_) for t in T], [.0085]*6 + [.0085 if i == 0 else .003], PI1, 'Piel', n=6, jit=.02) for x_ in (-1, 1)]
        aro(m.en(f'Oreja{l}0'), c(.13), d, W_(.13) + .012, .0095, OR1, 'Oro', n=14, n2=6, arriba=f, r2=.046)          # argolla de oro
def bigote(m):
    """Tupido y con las puntas para arriba. Se le cae cuando está triste y se le para cuando se asusta."""
    for l, s in LADOS:
        b = labio(.452, s*.12) + V(0, .020, .012); P = [b + V(-s*.004, .002, .002), b + V(s*.034, .000, .006), b + V(s*.072, -.010, -.006), b + V(s*.108, -.006, -.024), b + V(s*.136, .020, -.036), b + V(s*.146, .054, -.040), b + V(s*.128, .078, -.036), b + V(s*.108, .066, -.032)]; col = lambda u, k, c, n: mz(PE3, PE1, lim_(.40 + .8*float(n[1]))) if k % 3 else PE2
        for i, (a, e, R_) in enumerate(((0, 3, (.0150, .0265, .0285, .0215)), (3, 7, (.0215, .0165, .0125, .0090, .0030)))): m.pieza(f'Bigote{l}{i}', P[a], 'Cabeza' if i == 0 else f'Bigote{l}0'); m.tubo(P[a:e + 1], R_, col, 'Pelo', n=8, jit=.05)
        m.act = f'Bigote{l}0'; [m.mechon(b + V(s*x, .004, .010), uni(V(s*.75, -.72, .15)), .052, .0140, .0090, PE3, PE1 if j % 2 else PE2, arriba=Z, dobla=V(s*.35, .10, 0), mat='Pelo', perfil=((0, .9), (.4, 1), (1, 0))) for j, x in enumerate((.012, .034, .056, .080))]

# ------------------------------------------------------------------------------ yelmo: lo único de su armadura que se puede sacar
def borde_y(a):
    """Hasta dónde baja el yelmo: abierto adelante para la cara, y con ala atrás."""
    a = abs((a + 180) % 360 - 180); return float(np.interp(a, (0, 30, 48, 62, 72, 82, 100, 130, 180), (43, 40, 30, 8, -16, -30, -36, -42, -44)))
YE = Masa(elip(HC + V(0, .010, -.018), (.240, .226, .242)), (elip(HC + V(0, -.120, -.120), (.190, .110, .170)), .06))
def yel(az, el, h=0.0): return YE.desde(HC, az, el, h)
EJV = HC + V(0, .030, -.012)                                    # la bisagra de la visera
def yelmo(m):
    m.pieza('Yelmo', HC, 'Cabeza'); az = [0, 10, 20, 30, 40, 50, 58, 66, 76, 88, 102, 118, 136, 155, 174]; az = [-a for a in az[:0:-1]] + az; fr = (0, .06, .14, .24, .36, .50, .66, .84, 1.0); al = lambda a, f: .030*max(0.0, 1 - f/.10)*suave((abs(a) - 95)/40)
    P = np.array([[yel(a, borde_y(a) + (89.6 - borde_y(a))*f, al(a, f)) for a in az] for f in fr]); malla(m, P, lambda c, n, u, v: acero(c, n)*(.93 if int(v*29) % 4 == 0 else 1), 'Acero', cv=True, ref=HC, jit=.028); malla(m, np.array([[yel(a, borde_y(a) + (89.6 - borde_y(a))*f, al(a, f) - .012) for a in az] for f in fr]), AC5, 'Acero', cv=True, ref=HC, jit=.02, dentro=True)
    ribete(m, [yel(a, borde_y(a), al(a, 0)) for a in az], .0125, cierra=True); [remache(m, yel(a, borde_y(a) + 11, .001), YE.normal(yel(a, borde_y(a) + 11)), .0125) for a in (18, 40, 96, 120, 146, 172, -18, -40, -96, -120, -146, -172)]
    # la cresta del medio y las bisagras
    M = [(0, e) for e in np.linspace(44, 88, 7)] + [(180, e) for e in np.linspace(86, -40, 14)]; P = [yel(a, e) for a, e in M]; N = [YE.normal(p) for p in P]; k = len(P); banda(m, P, N, [.013]*k, .016, ORO, 'Oro', jit=.03)
    for l, s in LADOS: p = V(s*.252, HC[1] + .030, HC[2] - .012); n = uni(V(s, 0, 0)); disco(m, p + n*.030, n, .056, .034, OR1, 'Oro', n=14, col_canto=OR2, bisel=.4); f = lambda x, y, h, p=p, n=n: p + n*(.064 + h) + Y*y + np.cross(n, Y)*x; calco(m, f, estrella_(.040, .46, 6), TU1, 'Mascara', h=.006, borde=TU3, centro=(0, 0))
    b = yel(180, 30, .0); n = YE.normal(b); g = uni(n + V(0, .95, 0)); m.tubo([b - n*.02, b + g*.030, b + g*.060], [.030, .027, .031], ORO, 'Oro', n=10, jit=.02)          # porta penacho
    penacho(m, b + g*.050, g); visera(m)
NP, LP = 6, .150
def penacho(m, b, g):
    """Una pluma de avestruz turquesa: seis tramos que se doblan para atrás."""
    D = [uni(v) for v in (V(0, .86, -.50), V(0, .98, -.20), V(0, .92, -.40), V(0, .55, -.83), V(0, -.10, -.99), V(0, -.70, -.70))]; P = [b]; [P.append(P[-1] + d*LP*(1 - .05*i)) for i, d in enumerate(D)]; az = m.az; AN_ = (.070, .120, .150, .158, .138, .098)
    for i in range(NP):
        m.pieza(f'Penacho{i}', P[i], 'Yelmo' if i == 0 else f'Penacho{i - 1}'); a, e, d = P[i], P[i + 1], D[i]; ar = uni(np.cross(X, d)); m.tubo([a - d*.004, e + d*.004], [.0100 - .0012*i, .0090 - .0012*i], TU3, 'Pelo', n=5)
        for j in range(4):
            t = (j + .5)/4; c = mz(a, e, t); L = AN_[i]*(1 + .10*math.sin(j*2.1 + i))
            for s in (1, -1): m.mechon(c, uni(d*.62 + X*s*.80 + ar*.12), L, .036, .0100, mz(TU3, TU2, t), TU1 if (i*4 + j) % 3 else TU0, arriba=ar, dobla=uni(d)*.45 - ar*.30, mat='Pelo', quilla=.6, perfil=((0, .55), (.35, 1), (.72, .72), (1, 0)))
            m.mechon(c, uni(d*.50 + ar*.75), L*.72, .032, .0100, TU2, TU0 if j % 2 else TU1, arriba=X, dobla=uni(d)*.5, mat='Pelo', quilla=.6, perfil=((0, .6), (.35, 1), (.72, .7), (1, 0)))
        if i == NP - 1: [m.mechon(e, uni(d + X*s*.35 + ar*q), .085, .024, .0085, TU2, TU0, arriba=ar, dobla=ar*-.6, mat='Pelo', perfil=((0, .7), (.35, 1), (.72, .7), (1, 0))) for s, q in ((0, 0), (1, .1), (-1, .1), (0, .5))]
VIS = Masa(elip(HC + V(0, .004, 0), (.300, .272, .324)), (cono(HC + V(0, .050, .150), HC + V(0, .006, .392), .150, .028), .07))
def vis_ab(a): a = abs(a); return float(np.interp(a, (0, 18, 45, 70, 94), (-6, -12, -15, -8, 1)))          # hasta dónde baja: deja afuera el hocico y el bigote
def vis_ar(a): a = abs(a); return float(np.interp(a, (0, 30, 55, 75, 94), (37, 36, 31, 22, 13)))
def vis(a, f, h=0.0): e = vis_ab(a) + (vis_ar(a) - vis_ab(a))*f; return VIS.rayo(HC, rumbo(a, e), 1.1, h)
def visera(m):
    """Un pico de acero con dos rendijas. Tapa los ojos y nada más: el hocico, el bigote y la lengua quedan afuera. Se cierra sola cuando menos conviene."""
    m.pieza('Visera', EJV, 'Yelmo'); A_ = [-94, -86, -76, -66, -56, -47, -38, -30, -22, -14, -7, 0, 7, 14, 22, 30, 38, 47, 56, 66, 76, 86, 94]; F_ = np.linspace(0, 1, 9); G = lambda h: np.array([[vis(a, f, h) for a in A_] for f in F_]); cen = HC + V(0, .02, .0)
    malla(m, G(0), lambda c, n, u, v: acero(c, n), 'Acero', ref=cen, jit=.026); malla(m, G(-.013), lambda c, n, u, v: mz(AC5, AC4, .4), 'Acero', ref=cen, jit=.02, dentro=True); ribete(m, [vis(a, 0, -.004) for a in A_] + [vis(a, 1, -.004) for a in A_[::-1]], .0125, cierra=True)
    P = [vis(0, f, .001) for f in F_]; banda(m, P, [VIS.normal(p) for p in P], .0100, .010, ORO, 'Oro', jit=.03); q = lambda a, e, h=0.0: VIS.rayo(HC, rumbo(a, e), 1.1, h)
    for l, s in LADOS:
        g = lambda a, e, h=0.0, s=s: q(s*a, e, h); ra = [(11, 14.5), (24, 15.0), (40, 16.5), (57, 17.5), (59, 21.5), (54, 25.0), (40, 24.5), (24, 22.5), (11, 20.0)]; calco(m, g, ra, lambda c, n: mz(AC5, NEGRO, .7), 'Tinta', h=.004, borde=OR2, pasos=(1.0, .6, .1)); ribete(m, [g(a, e, .004) for a, e in ra], .0070, cierra=True)          # la rendija
        for a, e in ((16, 6), (24, 2), (32, -2), (27, 8), (35, 4), (43, 0), (46, 8)): p = g(a, e); n = VIS.normal(p); m.gema(p, n, .0125, .003, NEGRO, 'Tinta', n=8); aro(m, p, n, .0140, .0030, AC3, 'Acero', n=9, n2=4)          # respiraderos
        for a in (72, 84): p = g(a, (vis_ab(a) + vis_ar(a))/2); remache(m, p, VIS.normal(p), .0125)
        c = g(33, 20, .006); n = VIS.normal(g(33, 20)); m.pieza('Rendija' + l, c, 'Visera', .002); e1 = uni(np.cross(Y, n)); m.loft([ovalo(c + n*h, e1, np.cross(n, e1), .046*k, .0185*k, n=12, p=2.0) for k, h in ((1, -.004), (1, .003), (.5, .006))], IR0, 'FxOro2', jit=0, jit_p=0); m.gema(c + n*.006, n, .0125, .004, NEGRO, 'Tinta', n=8)

# ------------------------------------------------------------------------------ armado
VISTA = -62.0                                                   # la visera arriba
def construir(con_clips=True, solo=None, fx=True, procesos=2):
    import armadillo_cuerpo as B, armadillo_equipo as Q, armadillo_miga as O
    m = Blando(NOMBRE, 23); m.jit, m.jit_p = .035, .04; materiales(m); m.pieza(NOMBRE, (0, 0, 0)); cabeza(m); B.cuerpo(m); Q.equipo(m); O.miga(m)
    if fx:
        import armadillo_fx as F; F.piezas(m)
    m.madre = {n: m.piezas[n]['padre'] for n in m.orden}          # quién cuelga de quién lo lleva el actor; en el archivo todas cuelgan de la raíz
    for n in m.orden[1:]: m.piezas[n]['padre'] = NOMBRE
    hornear_luz(m)
    if con_clips:
        import armadillo_clips as K; K.animar(m, solo, procesos)
    else: m.clip('Reposo', .1, lambda t: {'Cabeza': dict(t=V(0, 3e-5, 0)), 'Visera': dict(r=giro(x=VISTA)), **{n + l: dict(r=g) for l in 'DI' for n, g in (('Parpado', giro(x=-30)), ('Bajo', giro(x=36)), ('Ceja', giro(z=(1 if l == 'D' else -1)*4)))}})
    return m
def hornear_luz(m):
    """Sombra de contacto por grupos: lo que se mueve suelto no le deja mancha a lo demás."""
    luz = dict(sin_mats=SIN_LUZ, minimo=.46, gama=.85, tinte=(1.0, .93, .96)); viva = [n for n in m.orden if m.piezas[n]['escala'] > .5]; fuera = lambda *g: [n for n in m.orden if n not in viva or not any(n.startswith(q) for q in g)]
    m.hornear_luz(sin_piezas=fuera('Cabeza', 'Mandibula', 'Nariz', 'Ojo', 'Globo', 'Parpado', 'Bajo', 'Ceja', 'Oreja', 'Bigote'), dist=.16, suelo=-1e9, **luz); m.hornear_luz(sin_piezas=fuera('Yelmo', 'Penacho'), dist=.12, suelo=-1e9, **luz); m.hornear_luz(sin_piezas=fuera('Visera'), dist=.12, suelo=-1e9, **luz)
    m.hornear_luz(sin_piezas=fuera('Cadera', 'Cinto', 'Panza', 'Pecho', 'Cuello', 'Faldon', 'Escarcela', 'Salero'), dist=.20, suelo=-1e9, **luz); m.hornear_luz(sin_piezas=fuera('Concha', 'Coraza'), dist=.09, suelo=-1e9, **luz); m.hornear_luz(sin_piezas=fuera('Muslo', 'Canilla', 'Rodilla', 'Pie', 'Punta'), dist=.14, suelo=-1e9, **luz)
    m.hornear_luz(sin_piezas=fuera('Hombro', 'Brazo', 'Antebrazo', 'Mano', 'Dedos', 'Yemas', 'Pulgar'), dist=.10, suelo=-1e9, **luz); m.hornear_luz(sin_piezas=fuera('Cola'), dist=.10, suelo=-1e9, **luz); m.hornear_luz(sin_piezas=fuera('Mi'), dist=.07, suelo=-1e9, **luz); m.hornear_luz(sin_piezas=fuera('Lanza', 'Pendon'), dist=.08, suelo=-1e9, **luz); m.hornear_luz(sin_piezas=fuera('Escudo'), dist=.10, suelo=-1e9, **luz)
def sueltas(m): return [n for n in m.orden if n.startswith('Fx')]
def guardar(m, ruta): os.makedirs(os.path.dirname(os.path.abspath(ruta)), exist_ok=True); return m.escribir(ruta, sueltas=sueltas(m))

if __name__ == '__main__':
    a = [q for q in sys.argv[1:] if not q.startswith('--')]; quieto = '--quieto' in sys.argv; m = construir(not quieto, set(a[1].split(',')) if len(a) > 1 else None, fx=not quieto); print(guardar(m, a[0] if a else SALIDA), len(m.orden), 'piezas')
