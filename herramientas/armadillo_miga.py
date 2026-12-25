"""Miga, la hormiga escudera: mide una cuarta parte que Don Rodela y lo carga todo, a él también. Habla lo justo y no se impresiona con nada."""
import math
import numpy as np
from armadillo_formas import *
from armadillo import LADOS, NOMBRE
from blando import marco3

O_ = V(-1.05, 0, .620)                                          # dónde está parada en el modelo (el piso debajo de ella)
OT, OP, OC, OCC = O_ + V(0, .185, .0), O_ + V(0, .195, -.070), O_ + V(0, .240, .040), O_ + V(0, .345, .070)          # tórax, cintura, nuca y centro de la cabeza
RCM = (.112, .098, .100)
CAM = {(l, k): O_ + V(s*.045, .165, (.010, -.045)[k - 1]) for l, s in LADOS for k in (1, 2)}; PIM = {(l, k): O_ + V(s*(.150, .155)[k - 1], .0, (.075, -.125)[k - 1]) for l, s in LADOS for k in (1, 2)}; ROM = {(l, k): O_ + V(s*(.135, .140)[k - 1], .215, (.060, -.110)[k - 1]) for l, s in LADOS for k in (1, 2)}
HOMM = {l: O_ + V(s*.056, .225, .040) for l, s in LADOS}; LBM = .150          # hombros y largo de los brazos
def rojo(c, n, u=0, v=0): y = float(n[1]); return mz(mz(MG2, MG1, lim_(.45 + .8*y)), MG0, .55*lim_(y*2.0 - .9))
ROJO = lambda u, k, c, n: rojo(c, n)
def miga(m):
    m.pieza('Miga', O_, NOMBRE); m.gema(OT, Y, .01, .01, MG3, 'Piel', n=4)
    m.pieza('MiCuerpo', OT, 'Miga'); bola(m, OT + V(0, .010, 0), (.064, .066, .078), ROJO, 'Mascara', n=14, eje=uni(V(0, 1, .25)), jit=.03)
    # peto turquesa con estrella
    MA = Masa(elip(OT + V(0, .010, 0), (.066, .068, .080))); f = lambda x, y, h: MA.rayo(OT + V(x*.4, y + .004, 0), uni(V(x*2.2, y*1.2 + .10, 1)), .3, h); P = np.array([[f(x, y, .003) for x in np.linspace(-.042, .042, 7)] for y in np.linspace(.048, -.040, 6)]); N = np.array([[MA.normal(p) for p in q] for q in P]); pano(m, P, N, .006, lambda c, n, u, v: tela()(c, n), 'Tela', dorso=TU4, jit=.04); [ribete(m, [P[i][s] + N[i][s]*.004 for i in range(6)], .0042, puntas=False) for s in (0, -1)]; ribete(m, [p + n*.004 for p, n in zip(P[-1], N[-1])], .0042, puntas=False); calco(m, lambda x, y, h: f(x, y, .010 + h), estrella_(.020), lambda c, n: OR1, 'Oro', h=.005, borde=OR2, centro=(0, 0))
    m.pieza('MiPanza', OP, 'MiCuerpo'); bola(m, OP + V(0, .004, -.018), (.022, .024, .026), ROJO, 'Mascara', n=9); c = OP + V(0, .022, -.125); e = uni(V(0, .16, -1)); S_, N_ = marco(e, Y)
    m.loft([ovalo(c + e*.118*f_, S_, N_, .092*math.sqrt(1 - f_*f_), .084*math.sqrt(1 - f_*f_), n=16, p=2.1) for f_ in (-.98, -.80, -.50, -.46, -.10, -.06, .30, .34, .66, .70, .90, .985)], lambda u, k, q, n: MG3 if int(u*11) in (2, 4, 6, 8) else rojo(q, n), 'Mascara', jit=.03)
    # bolso con el juramento asomado
    m.act = 'MiCuerpo'; a = OT; m.tubo([a + V(-.050, .066, .020), a + V(.0, .078, .030), a + V(.052, .040, .040), a + V(.070, -.010, .020), a + V(.052, -.044, -.010)], [.0070]*5, CUERO, 'Cuero', n=5, aplana=.5); m.tubo([a + V(-.050, .066, .020), a + V(-.030, .070, -.040), a + V(.030, .040, -.066), a + V(.066, -.010, -.040), a + V(.052, -.044, -.010)], [.0070]*5, CUERO, 'Cuero', n=5, aplana=.5); m.caja(a + V(.082, -.020, -.012), X, Y, Z, (.018, .032, .036), CUERO, 'Cuero', b=.6); m.gema(a + V(.101, -.012, -.012), X, .0075, .004, OR1, 'Oro', n=6)
    cabeza(m)
    for l, s in LADOS:
        for k in (1, 2):
            H, R, P_ = CAM[l, k], ROM[l, k], PIM[l, k]; g = lambda a, d, L, t, r: ovalo(a + d*L*t, *(lambda q: (q, np.cross(d, q)))(uni(X - d*np.dot(X, d))), r, r, n=8, p=2.0); d1, L1, d2, L2 = uni(R - H), float(np.linalg.norm(R - H)), uni(P_ - R), float(np.linalg.norm(P_ - R))
            m.pieza(f'MiMuslo{l}{k}', H, 'MiCuerpo'); m.ejes[f'MiMuslo{l}{k}'] = marco3(d1, X); m.loft([g(H, d1, L1, t, r) for t, r in ((-.05, .015), (.35, .0175), (.85, .0135), (1.05, .0125))], ROJO, 'Mascara', jit=.03); bola(m, R, .0165, MG3, 'Mascara', n=8)
            m.pieza(f'MiPata{l}{k}', R, f'MiMuslo{l}{k}'); m.ejes[f'MiPata{l}{k}'] = marco3(d2, X); m.loft([g(R, d2, L2, t, r) for t, r in ((0, .0140), (.30, .0150), (.78, .0095), (.80, .0170), (.94, .0190), (1.0, .0160))], lambda u, i, c, n: VN2 if u > .55 else rojo(c, n), 'Mascara', jit=.03); bola(m, P_ + V(0, .012, .010), (.0200, .0125, .0280), VN1, 'Cuero', n=9)          # botitas
        h = HOMM[l]; d = uni(V(s*.35, -.55, .75)); m.pieza('MiBrazo' + l, h, 'MiCuerpo'); m.ejes['MiBrazo' + l] = marco3(d, X); m.loft([ovalo(h + d*LBM*t, *(lambda q: (q, np.cross(d, q)))(uni(X - d*np.dot(X, d))), r, r, n=8, p=2.0) for t, r in ((-.06, .016), (.10, .0185), (.45, .0150), (.52, .0165), (.95, .0135), (1.03, .0110))], lambda u, i, c, n: MG3 if .46 < u < .60 else rojo(c, n), 'Mascara', jit=.03)
        w = h + d*LBM; m.pieza('MiMano' + l, w, 'MiBrazo' + l); bola(m, w + d*.010, (.0205, .0190, .0210), CR1, 'Tela', n=9); aro(m, w - d*.006, d, .0165, .0050, TU2, 'Tela', n=9, n2=5)          # guantecitos
def cabeza(m):
    m.miojo = {}; m.pieza('MiCabeza', OC, 'MiCuerpo'); c = OCC; bola(m, c, RCM, ROJO, 'Mascara', n=18, filas=(-.97, -.80, -.52, -.18, .18, .50, .78, .96), p=2.15, jit=.028); HM = Masa(elip(c, RCM)); f = lambda x, y, h=0.0: HM.rayo(c + V(x*.35, y*.5, 0), uni(V(x*.9, y*.75, .100)), .3, h)
    for s in (1, -1): b = f(s*.040, -.070); m.mechon(b - Z*.006, uni(V(-s*.10, -.45, 1)), .044, .0125, .0100, MG3, MG2, arriba=Y, dobla=V(-s*.55, 0, 0), mat='Mascara', perfil=((0, .8), (.35, 1), (.7, .6), (1, 0)))          # mandíbulas
    for l, s in LADOS:
        e = f(s*.052, .012, -.006); n = uni(HM.normal(e)*V(.55, .6, 1)); ex = uni(np.cross(Y, n)); ey = np.cross(n, ex); g = lambda x, y, h, e=e, ex=ex, ey=ey, n=n: e + ex*x + ey*y + n*(.022*math.sqrt(max(0.0, 1 - (x/.041)**2 - (y/.046)**2)) + h)
        q = lambda k, r1=.0385, r2=.0435: [(r1*k*math.cos(t), r2*k*math.sin(t)) for t in (TAU*(i + .5)/18 for i in range(18))]
        m.miojo[l] = (ex, ey, n); m.pieza('MiOjo' + l, e, 'MiCabeza'); m.loft([np.array([g(x, y, h) for x, y in q(k)]) for k, h in ((1.04, -.010), (1.02, 0), (.86, 0), (.60, 0), (.30, 0), (.03, 0))], ESCL, 'Ojo', (False, True), jit=.01)
        m.pieza('MiPupila' + l, g(0, 0, 0), 'MiOjo' + l); o = g(0, 0, .0005); m.loft([np.array([o + ex*x + ey*y + n*h for x, y in q(k, .0205, .0235)]) for k, h in ((1, -.004), (1, .0028), (.5, .0040), (.05, .0042))], NEGRO, 'Tinta', (False, True), jit=0); m.gema(o + ex*-.0065 + ey*.0085 + n*.0040, n, .0068, .0020, BLANCO, 'Brillo', n=8)
        # párpado: una cortina desde arriba; se le baja a escala
        t_ = g(0, .0450, 0); m.pieza('MiParpado' + l, t_, 'MiOjo' + l); X_ = np.linspace(-1, 1, 11); P = np.array([[g(.0410*x*math.sqrt(max(0, 1 - y_*y_*.98)) if 0 else .0410*math.sin(x*math.pi/2)*1.0, .0450*(1 - 2*v_)*math.sqrt(max(0.0, 1 - math.sin(x*math.pi/2)**2*.98)) if 0 else .0450*math.cos(x*math.pi/2)*(1 - 2*v_), .0040) for x in X_] for v_, y_ in ((v, 1 - 2*v) for v in np.linspace(0, 1, 7))]); malla(m, P, lambda c_, nn, u, v: MG3 if u > .86 else rojo(c_, nn + V(0, .2, 0)), 'Mascara', ref=e - n*.2, jit=.02)
        m.pieza('MiCeja' + l, g(0, .052, .004), 'MiOjo' + l); m.tubo([g(-.034 if s > 0 else .034, .050, .004), g(0, .056, .006), g(.036 if s > 0 else -.036, .050, .003)], [.0040, .0068, .0036], MG3, 'Mascara', n=6)
        for nom, k in (('MiCierra', -1), ('MiFeliz', 1)):
            m.pieza(nom + l, e, 'MiOjo' + l, .002); m.loft([np.array([g(x, y, h) for x, y in q(kk, .0415, .0465)]) for kk, h in ((1.0, -.002), (1.0, .005), (.5, .006), (.03, .006))], lambda u, i, c_, nn: rojo(c_, nn), 'Mascara', (False, True), jit=.02); m.tubo([g(x, -.004 + k*(.018*math.cos(x/.036*1.5) - .007), .0095) for x in np.linspace(-.033, .033, 8)], [.002] + [.0060]*6 + [.002], TINTA_, 'Tinta', n=5, jit=0)
        m.pieza('MiAgua' + l, g(0, -.030, .006), 'MiOjo' + l, .002); m.tubo([g(x, -.026 - .012*math.cos(x/.034*1.4), .006) for x in np.linspace(-.034, .034, 7)], [.002, .007, .010, .011, .010, .007, .002], BLANCO, 'FxAgua', n=6, jit=0)
    b = lambda x, y, h=.002: f(x, y - .062, h)
    m.pieza('MiSeria', b(0, 0), 'MiCabeza'); m.tubo([b(x, .0) for x in np.linspace(-.026, .026, 6)], [.002, .0045, .0048, .0048, .0045, .002], TINTA_, 'Tinta', n=5, jit=0)
    m.pieza('MiRisa', b(0, 0), 'MiCabeza', .002); m.tubo([b(x, .010*(x/.03)**2 - .004) for x in np.linspace(-.032, .032, 8)], [.002] + [.0050]*6 + [.002], TINTA_, 'Tinta', n=5, jit=0)
    for nom, w, h in (('MiHabla', .017, .014), ('MiGrito', .030, .030)): m.pieza(nom, b(0, 0), 'MiCabeza', .002); K = [(w*math.cos(t), h*math.sin(t)) for t in (TAU*(i + .5)/14 for i in range(14))]; calco(m, lambda x, y, k: b(x, y - (.004 if nom == 'MiGrito' else 0), .001 + k), K, lambda c_, n: BOCA, 'Tinta', h=.004, borde=MG3, centro=(0, 0)); calco(m, lambda x, y, k: b(x, y - h*.45, .0055 + k), [(w*.62*math.cos(t), h*.34*math.sin(t)) for t in (TAU*(i + .5)/10 for i in range(10))], lambda c_, n: LEN2, 'Piel', h=.002, centro=(0, 0))
    # gorro de escudera con su plumita, y las antenas
    t = lambda a, e, h=0.0: HM.desde(c, a, e, h); az = np.linspace(-180, 180, 21)[:-1]; el = lambda a: 40 - 12*math.cos(math.radians(a)) + 8*abs(math.sin(math.radians(a))); m.act = 'MiCabeza'
    T = [np.array([t(a, el(a) - 3, .014) for a in az]), np.array([t(a, el(a) + 2, .020) for a in az]), np.array([t(a, el(a) + 12, .019) for a in az])]; cu = c + V(0, .098, -.010); T += [np.array([cu + V(.058*math.sin(math.radians(a)), .010, .058*math.cos(math.radians(a)) - .006) for a in az]), np.array([cu + V(.034*math.sin(math.radians(a)), .040, .034*math.cos(math.radians(a)) - .026) for a in az]), np.array([cu + V(.006*math.sin(math.radians(a)), .058, .006*math.cos(math.radians(a)) - .058) for a in az])]
    m.loft(T, lambda u, k, c_, n: tela()(c_, n) if u > .30 else mz(OR2, OR1, lim_(.5 + .6*float(n[1]))), 'Tela', jit=.035)
    p = t(-70, 44, .022); m.pieza('MiPluma', p, 'MiCabeza'); d = uni(V(-.30, .80, -.62)); m.tubo([p, p + d*.10], [.0040, .0025], CR2, 'Pelo', n=5); [m.mechon(p + d*.115*q, uni(d*.7 + V(s*.55, .1, -.1)), .040*(1 - .35*abs(q - .5)), .0120, .0040, CR1, CR0, arriba=Z, dobla=d*.4, mat='Pelo', perfil=((0, .6), (.4, 1), (1, 0))) for q in (.25, .45, .65, .85, 1.0) for s in (1, -1)]
    for l, s in LADOS:
        a0 = t(s*24, 34, -.002); a1 = a0 + V(s*.040, .075, .030); a2 = a1 + V(s*.038, .030, .062); m.pieza(f'MiAntena{l}0', a0, 'MiCabeza'); m.tubo([a0, mz(a0, a1, .5), a1], [.0078, .0062, .0066], MG2, 'Mascara', n=7); m.pieza(f'MiAntena{l}1', a1, f'MiAntena{l}0'); m.tubo([a1, mz(a1, a2, .5), a2, a2 + uni(a2 - a1)*.010], [.0066, .0078, .0098, .0040], ROJO, 'Mascara', n=7)
