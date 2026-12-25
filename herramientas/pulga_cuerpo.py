"""El cuerpo de la Pulga luchadora: tronco de placas, cuatro brazos vendados, patas de resorte con botas de lucha, la panza de atrás, los tirantes y la capa.

La capa es tela de verdad (pano.py): se la deja caer sobre los hombros y la panza, y donde se queda quieta, ahí queda modelada.
"""
import math
import numpy as np
from pulga_formas import *
from pulga import LADOS, NOMBRE, X, Y, Z
from blando import marco3
import pano as PA

# ------------------------------------------------------------------------------ coyunturas en reposo
CA = V(0, .560, 0); PZ = V(0, .622, 0); PE = V(0, .735, -.004); CU = V(0, .858, -.012)          # cadera, guata, pecho, cuello
HOM = {1: V(.176, .812, .000), 2: V(.148, .700, .018)}          # hombro, codo y muñeca de cada par de brazos (lado D; el otro es espejo)
COD = {1: V(.262, .676, -.016), 2: V(.226, .594, .000)}
MUN = {1: V(.306, .540, .040), 2: V(.252, .488, .058)}
ESC = {1: 1.0, 2: .80}
CAD, ROD, TOB, BOL = V(.088, .520, .000), V(.206, .452, .162), V(.196, .176, -.120), V(.206, .042, .062)          # cadera, rodilla, tobillo y bola del pie
GA0, GD, GL = V(0, .566, -.072), uni(V(0, -.40, -.92)), .400          # la panza de atrás: de dónde sale, hacia dónde y su largo
esp = lambda p, s: np.asarray(p, float)*V(s, 1, 1)
ZP = {}          # ejes de manos y pies en reposo, para el actor

def piel(c, n, base=Q1, osc=Q2, cla=Q0): return mz(mz(osc, base, lim_(.45 + .6*float(n[1]))), cla, .45*lim_(float(n[1])*1.6 - .7))
def plaquitas(k, a=Q1, b=Q2, c=Q3): return lambda u, i, q, n: c if (u*k) % 1 > .84 else mz(b, a, lim_(.40 + .6*float(n[1]) + .3*float(n[2])))

def cuerpo(m):
    tronco(m); gaster(m)
    for l, s in LADOS:
        pierna(m, l, s)
        for k in (1, 2): brazo(m, l, s, k)
    tirantes(m); capa(m)

# ------------------------------------------------------------------------------ tronco
def elipse(y, a, b, z=0.0, n=20, p=2.3): return ovalo((0, y, z), X, Z, a, b, n=n, p=p)
def tronco(m):
    m.pieza('Cadera', CA, NOMBRE); sec = [(.448, .052, .048), (.462, .098, .078), (.488, .132, .104), (.522, .146, .114), (.560, .140, .110), (.596, .122, .097), (.612, .112, .090)]
    m.loft([elipse(*q) for q in sec], lambda u, k, c, n: AM1 if abs(c[2]) < .030 and abs(n[0]) > .75 else mz(mz(AZ3, AZ2, lim_(.4 + .7*float(n[1]) + .3*float(n[2]))), AZ1, .4*lim_(float(n[1]))), 'Tela', jit=.035)
    SU = Masa(elip(V(0, .535, 0), (.147, .090, .115)))
    for l, s in LADOS: f = sobre(SU, V(0, .545, 0), V(s*.80, 0, .60)); calco(m, f, estrella_(.036), lambda c, n: BL0, 'Tela', h=.007, borde=BL2, centro=(0, 0))
    # cinturón de campeona
    m.pieza('Cinturon', V(0, .603, 0), 'Cadera'); m.loft([elipse(y, a, b) for y, a, b in ((.580, .131, .104), (.581, .137, .110), (.603, .131, .105), (.624, .122, .098), (.625, .115, .091), (.623, .112, .088), (.582, .124, .097), (.580, .131, .104))], lambda u, k, c, n: AZ3 if u > .70 else mz(BL2, BL1, lim_(.5 + .5*float(n[1]))), 'Cuero', (False, False), jit=.03)
    for y, a, b in ((.584, .1375, .1105), (.621, .1240, .1000)): m.tubo(list(elipse(y, a, b)) + [elipse(y, a, b)[0]], [.0030]*21, O1, 'Bronce', n=5, tapas=(False, False), jit=.02)
    c = V(0, .600, .116); e = uni(V(0, .10, 1)); disco(m, c, e, .064, .009, AM1*1.10, 'Bronce', n=20, col_canto=O2); aro(m, c + e*.008, e, .059, .0062, AM2, n=20, n2=6)
    f = lambda x, y, h, c=c, e=e: c + X*x + np.cross(e, X)*y + e*(.0095 + h); [calco(m, f, [(x + a*math.cos(t), y + b*math.sin(t)) for t in (TAU*i/12 for i in range(12))], lambda q, n: mz(FU2, FU1, lim_(.4 + .6*float(n[1]))), 'Mascara', h=.0085, borde=FU3, centro=(x, y), hundido=0) for x, y, a, b in ((0, -.0125, .0215, .0165), (-.0265, .0105, .0085, .0108), (-.0100, .0245, .0088, .0118), (.0100, .0245, .0088, .0118), (.0265, .0105, .0085, .0108))]          # una huella: a quién le ganó el título
    for i in range(10): a = TAU*(i + .5)/10; m.gema(f(.050*math.cos(a), .050*math.sin(a), 0), e, .0052, .0040, BL0 if i % 2 else FU1, 'Bronce' if i % 2 else 'Mascara', n=7)
    for s in (1, -1): p = V(s*.092, .602, .086); d = uni(V(s*.75, .05, .66)); disco(m, p, d, .027, .007, O0, 'Bronce', n=12, col_canto=O2); m.gema(p + d*.007, d, .0125, .006, AZ1, 'Mascara', n=8)
    # guata: tres pares de placas, que en una pulga ya vienen marcadas
    m.pieza('Panza', PZ, 'Cadera'); m.loft([elipse(y, a, b) for y, a, b in ((.606, .098, .080), (.622, .106, .086), (.660, .110, .090), (.700, .116, .094), (.728, .122, .096))], lambda u, k, c, n: Q3 if (c[1] - .612) % .038 < .007 else (piel(c, n) if n[2] < .35 else mz(VI2, VI1, .5)), 'Piel', jit=.035)
    for i, (y, w) in enumerate(((.638, .032), (.671, .0345), (.704, .036))):
        for s in (1, -1): m.act = 'Panza'; bola(m, V(s*(w + .003), y, .0795 + .0035*i), (w, .0158, .0175), lambda u, k, q, n: mz(mz(VI2, VI1, lim_(.5 + .7*float(n[1]))), VI0, .6*lim_(float(n[1]) + .2)), 'Piel', n=12, eje=Y, filas=(-.95, -.65, -.1, .45, .80, .97), p=2.8, jit=.025)
    # pecho: malla azul con su rayo, y un poco de cuello de caparazón
    m.pieza('Pecho', PE, 'Panza'); S = [(.712, .108, .090), (.722, .126, .101), (.748, .152, .118), (.784, .172, .126), (.820, .166, .117), (.846, .132, .096), (.862, .088, .074), (.870, .062, .060)]
    escote = lambda c: c[1] > .838 - .040*lim_(1 - abs(c[0])/.075)*(1 if c[2] > 0 else .3)
    m.loft([elipse(y, a, b, -.004, n=26) for y, a, b in S], lambda u, k, c, n: piel(c, n, Q1, Q2) if escote(c) else mz(mz(AZ3, AZ2, lim_(.35 + .7*float(n[1]) + .3*float(n[2]))), AZ1, .55*lim_(float(n[1])*1.4)), 'Tela', jit=.035)
    MA = Masa(elip(V(0, .784, -.004), (.1735, .090, .1275), None)); g = lambda x, y, h=.0: MA.rayo(V(x*.35, y, -.01), uni(V(x*2.2, (y - .784)*.6, 1)), .5, h)
    ra = [(-.150, .806), (-.098, .760), (-.060, .800), (.004, .744), (.050, .802), (.096, .758), (.150, .806)]
    m.tubo([g(x, y, .003) for x, y in ra], [.0125]*len(ra), lambda u, k, c, n: AM1, 'Tela', n=6, aplana=.45, arriba=Z, jit=.03); m.tubo([g(x, y - .0145, .0005) for x, y in ra], [.0060]*len(ra), AM2, 'Tela', n=5, aplana=.5, arriba=Z, jit=.03)
    m.pieza('Cuello', CU, 'Pecho'); m.loft([ovalo(V(0, y, z), X, Z, r, r*.95, n=14) for y, z, r in ((.846, -.010, .064), (.866, -.010, .060), (.892, -.002, .058), (.918, .006, .062), (.945, .012, .064))], plaquitas(3.0), 'Piel', jit=.03)

# ------------------------------------------------------------------------------ la panza de atrás
def gaster(m):
    """Cuatro placas que se montan una sobre otra, con su fila de cerdas en cada borde."""
    S_, N_ = X, uni(np.cross(GD, X)); N_ = N_ if N_[1] > 0 else -N_; q = lambda t, a, b: ovalo(GA0 + GD*GL*t + N_*.022*math.sin(math.pi*t), S_, N_, a, b, n=20, p=2.2); az = m.az
    rad = lambda t: float(np.interp(t, (-.06, .06, .20, .38, .56, .74, .88, 1.0), (.050, .092, .124, .137, .132, .106, .070, .024)))
    pl = ((-.06, .30, 0), (.24, .52, 1), (.46, .73, 1), (.67, 1.0, 2))
    for i in range(3): t = (0, .30, .66)[i]; m.pieza(f'Gaster{i}', GA0 + GD*GL*t, f'Gaster{i - 1}' if i else 'Cadera'); m.ejes[f'Gaster{i}'] = marco3(GD, X)
    for j, (a, b, h) in enumerate(pl):
        m.act = f'Gaster{h}'; T = np.linspace(a, b, 7); ult = j == 3; R = [rad(t)*(1 + (.050*((t - a)/(b - a))**2 if not ult else 0)) for t in T]; secs = [q(t, r_, r_*.93) for t, r_ in zip(T, R)]; secs += [q(b - .012, R[-1]*.90, R[-1]*.84)] if not ult else []
        m.loft(secs, lambda u, k, c, n, ult=ult: (Q3 if u > .80 and not ult else AM1 if .62 < u <= .80 and not ult else mz(mz(Q2, Q1, lim_(.35 + .8*float(n[1]))), Q0, .4*lim_(float(n[1])*2 - 1))) if n[1] > -.45 else mz(VI2, VI1, .5), 'Piel', jit=.035)
        for i in range(13 if not ult else 6):          # cerdas
            g = math.pi*(i + .5)/(13 if not ult else 6); t = b - .02 if not ult else .93; r_ = rad(t)*1.03; o = S_*math.cos(g) + N_*math.sin(g); p = GA0 + GD*GL*t + N_*.022*math.sin(math.pi*t) + (S_*math.cos(g) + N_*.93*math.sin(g))*r_; m.mechon(p - o*.004, uni(GD*.85 + o*.62), (.034 if not ult else .062)*az.uniform(.85, 1.15), .0070, .0052, OSC2, OSC, arriba=o, mat='Pelo', quilla=.7, perfil=((0, .8), (.3, 1), (1, 0)))

# ------------------------------------------------------------------------------ patas de resorte
def pierna(m, l, s):
    H, K, A, B = (esp(p, s) for p in (CAD, ROD, TOB, BOL)); dm, dc, dp = uni(K - H), uni(A - K), uni(B - A); lm, lc, lp = (float(np.linalg.norm(q)) for q in (K - H, A - K, B - A))
    lado = X; f = lambda a, d, L, t, r, r2=None, n=14, p=2.2: ovalo(a + d*L*t, *(lambda e: (e, np.cross(d, e)))(uni(lado - d*np.dot(lado, d))), r, r if r2 is None else r2, n=n, p=p)
    # muslo de tambor
    m.pieza('Muslo' + l, H, 'Cadera'); m.ejes['Muslo' + l] = marco3(dm, X); TS = ((-.30, .056), (-.12, .084), (.06, .100), (.28, .104), (.50, .096), (.72, .078), (.92, .058), (1.06, .044))
    m.loft([f(H, dm, lm, t, r) for t, r in TS], lambda u, k, c, n: mz(mz(Q2, Q1, lim_(.35 + .7*float(n[1]) + .2*float(n[2]))), Q0, .30*lim_(float(n[1])*2 - 1.0)) if (u*8) % 2 < 1.72 else Q3, 'Piel', jit=.035)
    m.loft([f(H, dm, lm, t, r) for t, r in ((-.26, .062), (-.10, .0905), (.06, .1065), (.19, .1115), (.20, .1040))], lambda u, k, c, n: AM1 if u > .62 else mz(AZ3, AZ2, lim_(.4 + .7*float(n[1]))), 'Tela', (True, False), jit=.035)          # pierna del calzón
    # rodillera
    kp = uni(uni(K - H)*1.0 - uni(A - K)*.75 + V(s*.12, .10, .30)); c = K + kp*.018; m.pieza('Rodilla' + l, K, 'Canilla' + l if 0 else 'Muslo' + l); bola(m, c, (.057, .062, .034), lambda u, k, q, n: mz(AM2, AM1, lim_(.45 + .6*float(n[1]))) if s > 0 else mz(FU2, FU1, lim_(.45 + .6*float(n[1]))), 'Cuero', n=14, eje=uni(Y - kp*np.dot(Y, kp)), filas=(-.95, -.70, -.25, .25, .70, .95), p=2.5)
    KM = Masa(elip(c, (.058, .063, .036), np.column_stack([uni(np.cross(Y, kp)), np.cross(kp, uni(np.cross(Y, kp))), kp]))); g = sobre(KM, c, kp)
    if s > 0: calco(m, g, estrella_(.031, .47), lambda q, n: BL0, 'Mascara', h=.0055, borde=AM3, centro=(0, 0))
    else: [m.tubo([g(-.024*k, -.024, .003), g(-.008*k, -.008, .0045 + .002*(k > 0)), g(.008*k, .008, .0045 + .002*(k > 0)), g(.024*k, .024, .003)], [.0070]*4, BL0 if k > 0 else BL1, 'Tela', n=5, aplana=.6) for k in (1, -1)]          # parche cruzado
    # canilla: cerdas atrás y la bota desde la mitad
    m.pieza('Canilla' + l, K, 'Muslo' + l); m.ejes['Canilla' + l] = marco3(dc, X)
    m.loft([f(K, dc, lc, t, r, n=12) for t, r in ((-.08, .040), (.02, .048), (.16, .053), (.32, .048), (.48, .040), (.60, .038))], plaquitas(4.0), 'Piel', jit=.035); at = uni(-Z - dc*np.dot(-Z, dc))
    for i in range(5):
        for x in (1, -1): p = K + dc*lc*(.10 + .075*i) + at*.040 + X*x*.016; m.mechon(p, uni(at*.75 + dc*.65 + X*x*.25), .056 - .004*i, .0085, .0065, OSC2, OSC, arriba=at, mat='Pelo', quilla=.8, perfil=((0, .9), (.3, 1), (1, 0)))
    bo = [(.50, .0530), (.505, .0580), (.565, .0585), (.570, .0500), (.70, .0470), (.86, .0445), (1.00, .0470), (1.06, .0400)]; m.loft([f(K, dc, lc, t, r, n=14) for t, r in bo], lambda u, k, c, n: mz(BL2, BL0, lim_(.45 + .6*float(n[1]) + .4*float(n[2]))), 'Cuero', jit=.03)
    for t, r in ((.507, .0585), (.562, .0590)): p = f(K, dc, lc, t, r, n=14); m.tubo(list(p) + [p[0]], [.0036]*15, AM1, 'Cuero', n=5, tapas=(False, False), jit=.02)
    ad = -at; e = uni(np.cross(dc, ad)); R_ = lambda t: float(np.interp(t, (.57, .70, .86, 1.0), (.0505, .0475, .0450, .0475)))
    for i in range(4):          # cordones
        t0, t1 = .615 + .088*i, .615 + .088*(i + 1)
        for x in (1, -1): m.tubo([K + dc*lc*t + ad*(R_(t)*math.cos(q) + .002) + e*R_(t)*math.sin(q) for t, q in ((t0, .52*x), ((t0 + t1)/2, 0), (t1, -.52*x))], [.0038]*3, (FU1, FU2)[x < 0], 'Tela', n=5, jit=.02)
    m.loft([f(K, dc, lc, t, r, n=12) for t, r in ((.575, .0480), (.58, .0512), (.60, .0512), (.605, .0480))], AZ2, 'Cuero', jit=.03) if s < 0 else None
    # pie: el empeine cae hacia adelante; suela amarilla; dos uñas que rompieron la bota
    m.pieza('Pie' + l, A, 'Canilla' + l); m.ejes['Pie' + l] = marco3(dp, X); q = lambda t, a, b: f(A, dp, lp, t, a, b, n=14, p=2.4)
    m.loft([q(-.22, .026, .026), q(-.10, .042, .040), q(.12, .045, .043), q(.40, .044, .040), q(.70, .049, .038), q(.96, .056, .036), q(1.08, .050, .030)], lambda u, k, c, n: mz(BL2, BL0, lim_(.45 + .6*float(n[1]) + .3*float(n[2]))), 'Cuero', jit=.03); up = uni(np.cross(dp, X)); up = up if up[1] > 0 else -up
    m.tubo([A + dp*lp*t + up*h for t, h in ((-.16, -.034), (.10, -.046), (.40, -.043), (.70, -.040), (.98, -.036))], [.016, .021, .021, .024, .026], AM2, 'Cuero', n=6, aplana=.55, arriba=up, jit=.03); g = lambda x, t, h=0.0: A + dp*lp*t + X*x + up*(.042 + h - 9*x*x)
    for i in range(3): [m.tubo([g(x*.026, .20 + .20*i, .001), g(0, .29 + .20*i, .003), g(-x*.026, .38 + .20*i, .001)], [.0038]*3, (FU1, FU2)[x < 0], 'Tela', n=5, jit=.02) for x in (1, -1)]
    # la estrella del costado
    h = lambda x, y, a: A + dp*lp*(.42 - y/lp*.0) + dp*x*1.0 + up*y + X*s*(.0445 + a - 6*y*y); calco(m, h, estrella_(.021, .47), AZ2, 'Cuero', h=.004, borde=AZ3, centro=(0, 0))
    m.pieza('Punta' + l, B, 'Pie' + l); fz = uni(V(s*.06, 0, 1)); ld = uni(np.cross(Y, fz)); w = lambda z, a, b, y: ovalo(V(B[0], y, B[2]) + fz*z, ld, Y, a, b, n=14, p=2.6)
    m.loft([w(-.036, .044, .032, .046), w(-.012, .056, .037, .046), w(.030, .063, .037, .045), (w(.064, .058, .033, .041)), w(.088, .042, .024, .035), w(.098, .020, .012, .030)], lambda u, k, c, n: mz(BL2, BL0, lim_(.45 + .7*float(n[1]))) if c[1] > .020 or n[1] > .2 else AM2, 'Cuero', jit=.03)
    m.loft([w(z, a, .0095, .0105) for z, a in ((-.036, .050), (.0, .064), (.036, .070), (.072, .062), (.100, .040), (.108, .018))], lambda u, k, c, n: AM1 if n[1] > -.5 else AM3, 'Cuero', jit=.03)
    for x in (.021, -.021): b = V(B[0], .034, B[2]) + ld*x + fz*.080; m.mechon(b, uni(fz + ld*x*6 - Y*.10), .058, .0135, .0115, Q3, OSC, arriba=Y, dobla=V(0, -.55, 0), mat='Piel', perfil=((0, .9), (.3, 1), (.7, .62), (1, 0)))
    ZP['pie' + l] = dict(dm=dm, dc=dc, dp=dp)

# ------------------------------------------------------------------------------ cuatro brazos vendados
def brazo(m, l, s, k):
    H, C, W = (esp(d[k], s) for d in (HOM, COD, MUN)); e = ESC[k]; db, da = uni(C - H), uni(W - C); lb, la = float(np.linalg.norm(C - H)), float(np.linalg.norm(W - C)); i = f'{k}{l}'
    f = lambda a, d, L, t, r, n=11: ovalo(a + d*L*t, *(lambda q: (q, np.cross(d, q)))(uni(Z - d*np.dot(Z, d))), r*e, r*e, n=n, p=2.2)
    m.pieza('Hombro' + i, H, 'Pecho'); bola(m, H + V(s*.004, .004, 0), tuple(np.array((.060, .056, .057))*e), lambda u, q, c, n: piel(c, n) if (float(n[1]) < .62) else mz(Q1, Q0, .6), 'Piel', n=13, eje=uni(V(s*.75, .66, 0)), jit=.035)
    for j in range(5 if k == 1 else 3): a = (j - (2 if k == 1 else 1))*.42; o = uni(V(s*.80, .58*math.cos(a), .75*math.sin(a))); m.mechon(H + o*.050*e, uni(o + V(s*.35, .2, 0)), .034*e, .0085, .0065, OSC2, OSC, arriba=Z, mat='Pelo', perfil=((0, .9), (.3, 1), (1, 0)))          # cerdas del hombro
    m.pieza('Brazo' + i, H, 'Hombro' + i); m.ejes['Brazo' + i] = marco3(db, Z); m.loft([f(H, db, lb, t, r) for t, r in ((-.05, .040), (.12, .048), (.36, .0545), (.60, .0485), (.84, .0375), (1.02, .0345))], plaquitas(3.0), 'Piel', jit=.035)
    co = (k == 1 and s > 0) or (k == 2 and s < 0); c1, c2 = (AM1, AM2) if co else (FU1, FU2)
    if k == 1 and s < 0: m.loft([f(H, db, lb, t, r) for t, r in ((.78, .0395), (.79, .0450), (.95, .0445), (1.10, .0430), (1.11, .038))], lambda u, q, c, n: mz(AZ3, AZ2, lim_(.4 + .6*float(n[1]))), 'Tela', jit=.03)          # codera
    m.pieza('Antebrazo' + i, C, 'Brazo' + i); m.ejes['Antebrazo' + i] = marco3(da, Z); m.loft([f(C, da, la, t, r) for t, r in ((-.06, .0330), (.06, .0385), (.26, .0455), (.50, .0425), (.74, .0345), (1.0, .0300))], plaquitas(3.0), 'Piel', jit=.035)
    m.loft([f(C, da, la, t, r) for t, r in ((.50, .0420), (.505, .0480), (.74, .0440), (.745, .0390))], lambda u, q, c, n: mz(c2, c1, lim_(.45 + .6*float(n[1]) + .3*float(n[2]))), 'Tela', jit=.03)          # muñequera
    for j in range(3): t = .80 + .085*j; m.loft([f(C, da, la, t + d, r) for d, r in ((-.004, .0310), (0, .0355), (.060, .0350), (.066, .0310))], BL0 if j % 2 else BL1, 'Tela', jit=.03)          # vendas
    # mano: palma vendada, tres dedos y pulgar
    fd = da; n0 = uni(V(-s, 0, 0) - fd*np.dot(V(-s, 0, 0), fd)); wd = np.cross(fd, n0); ZP['mano' + i] = dict(d=fd, n=n0, w=wd); m.pieza('Mano' + i, W, 'Antebrazo' + i); P = lambda a, b, c: W + (fd*a + n0*b + wd*c)*e
    sg = 1 if np.dot(wd, Z) > 0 else -1          # hacia adelante está el pulgar
    m.loft([ovalo(P(a, 0, 0), wd, n0, r*e, h*e, n=11, p=2.5) for a, r, h in ((-.008, .024, .021), (.010, .0325, .0235), (.030, .0375, .0240), (.048, .0365, .0215), (.056, .031, .018))], lambda u, q, c, n: BL1 if (u*5) % 1 < .80 else BL2, 'Tela', jit=.03)
    m.pieza('Dedos' + i, P(.050, 0, 0), 'Mano' + i); fl = lambda a: math.radians(a); g1 = lambda a, c: fd*math.cos(fl(14))*a + n0*math.sin(fl(14))*a + wd*c
    for j in (-1, 0, 1): m.act = 'Dedos' + i; a = P(.048, 0, 0) + wd*j*.0225*e; b = a + (fd*math.cos(fl(14)) + n0*math.sin(fl(14)) + wd*j*.07)*.036*e; m.tubo([a, mz(a, b, .5), b], [.0128*e, .0122*e, .0118*e], lambda u, q, c, n: mz(Q1, Q0, lim_(.5 + .6*float(n[1]))), 'Piel', n=7, jit=.03)
    yb = P(.048, 0, 0) + (fd*math.cos(fl(14)) + n0*math.sin(fl(14)))*.036*e; m.pieza('Yemas' + i, yb, 'Dedos' + i)
    for j in (-1, 0, 1): a = yb + wd*(j*.0225 + j*.0025)*e; b = a + (fd*math.cos(fl(34)) + n0*math.sin(fl(34)) + wd*j*.05)*.032*e; m.tubo([a, mz(a, b, .55), b, b + (b - a)*.18], [.0120*e, .0116*e, .0098*e, .0040*e], lambda u, q, c, n: mz(Q1, Q0, lim_(.5 + .6*float(n[1]))), 'Piel', n=7, jit=.03)
    pb = P(.014, .004, .030*sg); m.pieza('Pulgar' + i, pb, 'Mano' + i); pd = uni(fd*.62 + wd*sg*.70 + n0*.35); m.tubo([pb - pd*.010*e, pb + pd*.020*e, pb + uni(pd + fd*.35)*.044*e, pb + uni(pd + fd*.45)*.056*e], [.0140*e, .0138*e, .0118*e, .0050*e], lambda u, q, c, n: mz(Q1, Q0, lim_(.5 + .6*float(n[1]))), 'Piel', n=7, jit=.03); ZP['mano' + i]['sg'] = sg

# ------------------------------------------------------------------------------ tirantes: por ahí la estira Roncha
TIR = V(0, .742, -.128)                                         # donde se juntan atrás
def tirantes(m):
    m.pieza('Tirante', TIR, NOMBRE); m.pieza('Tirantes', PE, NOMBRE); an, g = .0135, .0050
    for s in (1, -1):
        P = [V(s*.066, .606, .100), V(s*.071, .640, .106), V(s*.077, .690, .108), V(s*.083, .740, .119), V(s*.087, .790, .1235), V(s*.090, .826, .108), V(s*.090, .852, .070), V(s*.087, .863, .020), V(s*.080, .858, -.040), V(s*.064, .836, -.092), V(s*.036, .796, -.121), TIR + V(s*.006, .006, 0)]
        N = [V(0, -.1, 1), V(0, 0, 1), V(0, -.05, 1), V(0, 0, 1), V(0, .25, 1), V(s*.1, .7, .75), V(s*.1, 1, .35), V(s*.1, 1, -.1), V(s*.1, .85, -.5), V(0, .45, -.9), V(0, .1, -1), V(0, 0, -1)]
        banda(m, np.array(P), np.array([uni(n) for n in N]), an, g, lambda u, k, c, n: mz(FU2, FU1, lim_(.45 + .6*float(n[1]) + .3*float(n[2]))), 'Tela', jit=.03); q = P[1] + uni(N[1])*.006; m.caja(q, X, Y, Z, (.0170, .0140, .0045), O1, 'Bronce', b=.35)
    banda(m, np.array([TIR + V(0, .010, 0), TIR, V(0, .690, -.106), V(0, .640, -.096), V(0, .606, -.100)]), np.array([V(0, 0, -1)]*5, float), an*1.1, g, FU2, 'Tela', jit=.03); disco(m, TIR + V(0, 0, -.006), -Z, .0185, .0045, O1, 'Bronce', n=10, col_canto=O2)
    def pesos(P):          # abajo sigue a la cadera, arriba al pecho, y el nudo de atrás se puede tirar
        n = ['Cadera', 'Panza', 'Pecho', 'Tirante']; y = P[:, 1]; a = np.clip((y - .618)/.055, 0, 1); b = np.clip((y - .690)/.050, 0, 1); a, b = (q*q*(3 - 2*q) for q in (a, b)); W = np.stack([1 - a, a*(1 - b), a*b, 0*a], 1); d = np.linalg.norm((P - TIR)*np.array([1, 1, .8]), axis=1); at = np.clip(1 - (d - .020)/.105, 0, 1)*(P[:, 2] < -.02); at = at*at*(3 - 2*at); return n, np.concatenate([W[:, :3]*(1 - at[:, None]), at[:, None]], 1)
    m.blandas['Tirantes'] = pesos

# ------------------------------------------------------------------------------ la capa
FI, CO = 13, 17                                                 # nudos de la tela: filas y columnas
HF, HC_ = (0, 2, 4, 6, 9, 12), (0, 3, 6, 8, 10, 13, 16)          # cuáles llevan hueso
ARCO = 104.0
def agarre(c):
    """Dónde va cosido cada nudo de arriba, alrededor de los hombros (c de 0 a CO - 1, de derecha a izquierda del personaje)."""
    a = math.radians(ARCO*(1 - 2*c/(CO - 1))); return V(.158*math.sin(a), .858 + .010*math.cos(a), -.008 - .104*math.cos(a))
def molde():
    P = np.zeros((FI, CO, 3)); A = np.array([agarre(c) for c in range(CO)]); lo = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(A, axis=0), axis=1))]); lo = lo/lo[-1] - .5; w0 = np.linalg.norm(np.diff(A, axis=0), axis=1).sum()
    for f in range(FI):
        v = f/(FI - 1); w = w0*(1 - v) + 1.10*v
        for c in range(CO): P[f, c] = V(-lo[c]*w, -(.700 - .075*abs(2*lo[c])**2)*v, 0)
    return P
def choques_reposo():
    E = lambda c, r: PA.elipsoide(c, np.eye(3), r); R = np.column_stack([X, uni(np.cross(GD, X)), GD]); L = [E(V(0, .784, -.004), (.180, .098, .134)), E(V(0, .660, 0), (.122, .10, .102)), E(V(0, .530, 0), (.152, .10, .122)), PA.elipsoide(GA0 + GD*GL*.47 + V(0, .018, 0), R, (.152, .146, .235))]
    for s in (1, -1):
        for k in (1, 2): L += [PA.capsula(esp(HOM[k], s), esp(COD[k], s), .058*ESC[k], .042*ESC[k])]
        L += [PA.capsula(esp(CAD, s), esp(ROD, s), .106, .062), PA.capsula(esp(ROD, s), esp(TOB, s), .055, .055)]
    return L
def capa_reposo():
    """Se deja caer y se mira dónde queda."""
    if capa_reposo.x is None:
        P = molde(); p = PA.Pano(P, gravedad=9.0, aire=3.0, freno=2.2, roce=.5, iter=16, sub=2, doblez=.14); A = np.array([agarre(c) for c in range(CO)]); X0 = np.zeros_like(P)
        for f in range(FI):
            for c in range(CO): a = math.radians(ARCO*(1 - 2*c/(CO - 1))); v = f/(FI - 1); X0[f, c] = A[c] + V(math.sin(a)*.30, -.30, -math.cos(a)*.52)*v
        p.poner(X0); ch = choques_reposo(); [p.paso(A, ch, 1/60) for _ in range(420)]; capa_reposo.x = p.malla()
    return capa_reposo.x
capa_reposo.x = None
def _entre(G, f, c):
    """Un punto de la tela entre sus nudos (Catmull-Rom a lo largo y a lo ancho)."""
    F, C = G.shape[:2]; i, j = min(F - 2, int(f)), min(C - 2, int(c)); u, v = f - i, c - j; w = lambda t: (-.5*t + t*t - .5*t**3, 1 - 2.5*t*t + 1.5*t**3, .5*t + 2*t*t - 1.5*t**3, -.5*t*t + .5*t**3); wf, wc = w(u), w(v); o = np.zeros(3)
    ext = lambda a, n: (a, 0) if 0 <= a < n else ((0, 1) if a < 0 else (n - 1, -1))
    for a in range(4):
        for b in range(4):
            ii, di = ext(i - 1 + a, F); jj, dj = ext(j - 1 + b, C); q = G[ii, jj]
            if di: q = 2*q - G[ii + di, jj]
            if dj: q = 2*q - G[ii, jj + dj]
            o = o + wf[a]*wc[b]*q
    return o
def capa(m):
    G = capa_reposo(); D = PA.Pano.marcos(type('T', (), dict(F=FI, C=CO, corte=None, malla=lambda s: G))(), HF, HC_); m.capa = dict(G=G, D=D, molde=molde())
    for f in HF:
        for c in HC_: m.pieza(f'Capa{HF.index(f)}{HC_.index(c)}', D[f, c][0], NOMBRE); m.ejes[f'Capa{HF.index(f)}{HC_.index(c)}'] = D[f, c][1]
    m.pieza('Capa', G[0, CO//2], NOMBRE); nf, nc = 25, 45; U = np.linspace(0, FI - 1, nf); W_ = np.linspace(0, CO - 1, nc); P = np.array([[_entre(G, u, w) for w in W_] for u in U]); N = np.zeros_like(P)
    for i in range(nf):
        for j in range(nc): du = P[i, min(nc - 1, j + 1)] - P[i, max(0, j - 1)]; dv = P[min(nf - 1, i + 1), j] - P[max(0, i - 1), j]; n = np.cross(du, dv); N[i, j] = uni(n)
    if np.dot(N[nf//2, nc//2], -Z) < 0: N = -N
    def col(c, n, u, v): b = u > .93 or v < .035 or v > .965; return (mz(AM2, AM1, lim_(.5 + .5*float(n[1])))) if b else mz(mz(AZ3, AZ2, lim_(.55 + .6*float(n[1]))), AZ1, .35*lim_(float(n[1])*1.6))
    pano(m, P, N, .0065, col, 'Tela', dorso=lambda c, n, u, v: mz(FU2, FU1, .55), borde=AM2, jit=.035)
    # en la espalda, su sello: una roncha con tres rayos de picazón
    def en(x, y, h=0.0):          # x: a lo ancho, y: hacia arriba, en metros desde el centro del dibujo
        u, w = np.clip((.40 - y/.700)*(FI - 1), 0, FI - 1.001), np.clip((.5 - x/.78)*(CO - 1), 0, CO - 1.001); p = _entre(G, u, w); a = _entre(G, min(FI - 1.001, u + .4), w) - _entre(G, max(0, u - .4), w); b = _entre(G, u, min(CO - 1.001, w + .4)) - _entre(G, u, max(0, w - .4)); n = uni(np.cross(b, a)); n = n if np.dot(n, -Z + .4*Y) > 0 else -n; return p + n*(.0065 + h)
    en_ = lambda x, y, h: en(x, y, max(h, -.004))
    calco(m, en_, polar([(q, .086) for q in range(0, 360, 20)], 0, -.105), AM1, 'Tela', h=.004, borde=AM2, centro=(0, -.105)); calco(m, en_, polar([(q, .066) for q in range(0, 360, 24)], 0, -.105), lambda c, n: RR2, 'Tela', h=.008, borde=RR3, centro=(0, -.105)); calco(m, en_, polar([(q, .024) for q in range(0, 360, 40)], .022, -.082), RR0, 'Tela', h=.011, centro=(.022, -.082))
    for a, L in ((90, .092), (56, .080), (124, .080), (24, .064), (156, .064)):          # rayitas: finas en la roncha, gruesas afuera
        d = V(math.cos(math.radians(a)), math.sin(math.radians(a)), 0); q = V(-d[1], d[0], 0); b = d*.104 + V(0, -.105, 0); P_ = [b + q*.0045, b + d*L*.55 + q*.0125, b + d*L*.90 + q*.0150, b + d*L, b + d*L*.90 - q*.0150, b + d*L*.55 - q*.0125, b - q*.0045]; ce = b + d*L*.62; calco(m, en_, [(p[0], p[1]) for p in P_], AM1, 'Tela', h=.005, borde=AM2, centro=(ce[0], ce[1]))
    T_ = [(u, w, _entre(G, u, w)) for u in np.linspace(0, FI - 1, 37) for w in np.linspace(0, CO - 1, 49)]; Q = np.array([t[2] for t in T_]); UW = np.array([t[:2] for t in T_])
    def pesos(P):
        from scipy.spatial import cKDTree
        d, i = cKDTree(Q).query(np.asarray(P), k=4); w = 1/np.maximum(d, 1e-5)**2; w /= w.sum(1, keepdims=True); uw = (UW[i]*w[:, :, None]).sum(1); W = np.zeros((len(P), len(HF)*len(HC_))); s_ = lambda t: t*t*(3 - 2*t)
        for k, (u, v) in enumerate(uw):
            a = min(len(HF) - 2, int(np.searchsorted(HF, u, 'right')) - 1); b = min(len(HC_) - 2, int(np.searchsorted(HC_, v, 'right')) - 1); x, y = s_(lim_((u - HF[a])/(HF[a + 1] - HF[a]))), s_(lim_((v - HC_[b])/(HC_[b + 1] - HC_[b])))
            for q, z, p in ((a, b, (1 - x)*(1 - y)), (a + 1, b, x*(1 - y)), (a, b + 1, (1 - x)*y), (a + 1, b + 1, x*y)): W[k, q*len(HC_) + z] += p
        return [f'Capa{q}{z}' for q in range(len(HF)) for z in range(len(HC_))], W
    m.blandas['Capa'] = pesos
    # el cuello parado, en dos mitades, y los broches
    for l, s in LADOS:
        m.pieza('Solapa' + l, V(s*.090, .862, -.070), 'Pecho'); A = np.radians(np.linspace(2, 118, 13)); P = np.zeros((6, 13, 3)); N = np.zeros_like(P)
        for i, v in enumerate(np.linspace(0, 1, 6)):
            for j, a in enumerate(A): h = .172*(1 - .30*(j/12)**2.6); r = 1 + .62*v**1.25; o = V(s*math.sin(a), 0, -math.cos(a)); P[i, j] = V(s*.150*math.sin(a)*r, .858 + .010*math.cos(a) + h*v, -.008 - .102*math.cos(a)*r - .012*v); N[i, j] = uni(o - Y*.45)
        pano(m, P, N, .0065, lambda c, n, u, v: AM1 if u > .84 else mz(AZ3, AZ2, lim_(.5 + .6*float(n[1]))), 'Tela', dorso=lambda c, n, u, v: AM2 if u > .84 else mz(FU2, FU1, .6), borde=AM1, jit=.035)
        p = V(s*.150, .848, .034); d = uni(V(s*.45, .45, 1)); disco(m.en('Pecho'), p, d, .0225, .0075, O0, 'Bronce', n=12, col_canto=O2); m.gema(p + d*.0075, d, .0120, .0065, FU1, 'Mascara', n=8)
    m.tubo([V(.140, .848, .046), V(.070, .822, .108), V(0, .812, .124), V(-.070, .822, .108), V(-.140, .848, .046)], [.0045]*5, O1, 'Bronce', n=6, jit=.03)          # la cadenita
