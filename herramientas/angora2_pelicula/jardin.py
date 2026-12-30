"""El jardín donde se filma al Angora: losas de mármol con incrustaciones turquesa, un quiosco de cúpulas de plomo, canteros de tulipanes, una fuente, cipreses, árboles de flor rosada, guirnaldas de
lámparas de vidrio y, al fondo, rocas en punta con globos que suben al amanecer."""
import math, os, random, sys
A = os.path.dirname(os.path.abspath(__file__)); H = os.path.dirname(A); sys.path[:0] = [H, H + '/esfinge_boceto', H + '/negro_pelicula', H + '/monje_pelicula']
import numpy as np, foto as F, templo as T
from prismas import *
from tejados import caja_, pt
from patio import gi
from raton_ladron import bola, aro
X, Y, Z = V(1, 0, 0), V(0, 1, 0), V(0, 0, 1); TAU = 2*math.pi
M0, M1, M2 = rgb('#98a0b4'), rgb('#d0d2dc'), rgb('#fbf6ee'); OR0, OR1 = rgb('#a8701c'), rgb('#ffdc78'); PL0, PL1 = rgb('#46648c'), rgb('#9cc0de'); TU0, TU1 = rgb('#14707c'), rgb('#5cd8d0'); AZ0, AZ1 = rgb('#1c3c94'), rgb('#6c9cf0'); CO0, CO1 = rgb('#b02c3c'), rgb('#ff8a78')
VI = ('VidT_', 'VidA_', 'VidC_', 'VidZ_')
o_ = lambda c0, c1, b=.42: (lambda u, k, p, n: mz(c0, c1, min(1, max(0, b + .40*n[1] + .22*n[2]))))
def tulipan(m, c, h, az, c0, c1, gira=0.0):
    d = V(az.uniform(-.10, .10), 0, az.uniform(-.10, .10))*h; b = c + d + Y*h; ve = (rgb('#2f6a3c'), rgb('#8cc864')); m.tubo([c, c + d*.4 + Y*h*.5, b], [.016, .014, .012], ve[1]*.8, 'Pelo', n=4, jit=0)
    for i in range(2): g = gira + math.pi*i + .4; m.mechon(c, uni(V(math.cos(g)*.55, 1, math.sin(g)*.55)), h*.80, .055, .014, *ve, arriba=V(math.cos(g), 0, math.sin(g)), dobla=V(math.cos(g), -.5, math.sin(g))*h*.16, mat='Pelo', quilla=.4, perfil=((0, .5), (.35, 1), (.75, .6), (1, 0)), jit=.02, jit_p=0)
    for i in range(6): g = gira + TAU*i/6; o = V(math.cos(g), 0, math.sin(g)); r = .050 if i % 2 else .036; m.mechon(b + o*r*.6, uni(Y + o*.16), .19, .066, .016, c0, c1, arriba=o, dobla=-o*.030, mat='Pelo', quilla=.5, perfil=((0, .5), (.35, 1), (.7, .72), (1, 0)), jit=.02, jit_p=0)
TON = ((rgb('#b81c34'), rgb('#ff7a68')), (rgb('#d8842c'), rgb('#ffe08a')), (rgb('#c8447c'), rgb('#ffc4dc')), (rgb('#7a3cb0'), rgb('#d8a8ff')), (rgb('#c8c4d4'), rgb('#ffffff')))
def cantero(m, r0, r1, a0, a1, az, tono, paso=.36):
    """Un cantero en arco, con su orilla de mármol y los tulipanes en hileras."""
    k = max(4, int(r1*(a1 - a0)/.5)); P_ = lambda r, a: pt(r, a)
    for r, s in ((r0, 1), (r1, 1)): L = [P_(r, a0 + (a1 - a0)*i/k) + Y*.08 for i in range(k + 1)]; m.tubo(L, [.11]*len(L), o_(M0, M2), 'Pelo', n=5, jit=.03)
    for a in (a0, a1): m.tubo([P_(r0, a) + Y*.08, P_(r1, a) + Y*.08], [.11, .11], o_(M0, M2), 'Pelo', n=5, jit=.03)
    for i in range(k): q = np.array([P_(r0, a0 + (a1 - a0)*i/k), P_(r0, a0 + (a1 - a0)*(i + 1)/k), P_(r1, a0 + (a1 - a0)*(i + 1)/k), P_(r1, a0 + (a1 - a0)*i/k)])*V(1, 0, 1) + Y*.06; m.cara(q if m._normal(q)[1] > 0 else q[::-1], Y, mz(rgb('#4c6a3c'), rgb('#7c9c54'), az.random()), 'Pelo')
    fil = max(1, int((r1 - r0 - .24)/paso)); 
    for f in range(fil + 1):
        r = r0 + .20 + (r1 - r0 - .40)*f/max(1, fil); n = max(2, int(r*(a1 - a0)/paso)); c0, c1 = TON[(tono + f//2) % len(TON)]
        for i in range(n): a = a0 + (a1 - a0)*(i + .5 + .25*(f % 2) + az.uniform(-.12, .12))/n; tulipan(m, P_(r, a) + Y*.05, az.uniform(.36, .52), az, c0*az.uniform(.9, 1.05), c1, az.uniform(0, 3))
def arco(q, w, y0, y1, n=9):
    """El contorno de un arco en punta: de la base izquierda a la derecha."""
    r = [(-w, y0), (-w, y0 + (y1 - y0)*.55)] + [(-w*math.cos(t)**.8, y0 + (y1 - y0)*(.55 + .45*(math.sin(t)**1.25))) for t in np.linspace(.12, math.pi/2, n)[:-1]] + [(0, y1)]; return [q(x, y) for x, y in r] + [q(-x, y) for x, y in r[-2::-1]]
def cupula(m, c, r, h, ti=(PL0, PL1), n=20, gajos=True):
    S_ = [(0, 1.04), (.05, 1.04), (.06, .98), (.22, 1.02), (.45, .93), (.66, .73), (.83, .45), (.95, .17), (1.0, .03)]; m.loft([ovalo(c + Y*y*h, X, Z, r*k, r*k, n=n, p=2, fase=.5) for y, k in S_], lambda u, k, p, n_: mz(*ti, min(1, max(0, .30 + .42*n_[1] + .26*n_[2] + (.14 if k % 2 else 0)*gajos))), 'Pelo', jit=.01); aro(m, c + Y*h*.03, Y, r*1.05, r*.035, OR1, 'Pelo', n=n, n2=5)
    b = c + Y*h; m.tubo([b - Y*.05, b + Y*r*.18, b + Y*r*.24, b + Y*r*.36], [r*.05, r*.035, r*.07, r*.02], o_(OR0, OR1), 'Pelo', n=7, jit=0)          # el remate: un tulipán de oro
    for i in range(6): g = TAU*i/6; o = V(math.cos(g), 0, math.sin(g)); m.mechon(b + Y*r*.34 + o*r*.03, uni(Y + o*.25), r*.36, r*.10, r*.03, OR0, OR1, arriba=o, dobla=-o*r*.07, mat='Pelo', quilla=.5, perfil=((0, .4), (.35, 1), (.7, .7), (1, 0)), jit=0, jit_p=0)
def quiosco(m, c, a, r=4.4, y0=1.0, h=3.6, lados=8, e=1.0):
    """El pabellón de ocho lados: gradas, columnas, arcos en punta con luz adentro, un friso de azulejos y la cúpula grande sobre su tambor."""
    for i in range(4): m.loft([ovalo(c + Y*y, X, Z, k, k, n=lados*2, p=2, fase=.5) for y, k in ((-.3, r + 1.5 - .32*i), (y0*(i + 1)/4 - .03, r + 1.5 - .32*i), (y0*(i + 1)/4, r + 1.47 - .32*i))], o_(M0, M2), 'Pelo', (False, True), jit=.02)
    an = r*math.cos(math.pi/lados); ld = r*math.sin(math.pi/lados)
    for i in range(lados):
        g = a + TAU*i/lados; o, s = V(math.sin(g), 0, math.cos(g)), V(math.cos(g), 0, -math.sin(g)); q = lambda x, y, d=0.0: c + o*(an + d) + s*x + Y*(y0 + y)
        L = arco(lambda x, y: q(x, y, .02), ld*.70, .05, h*.80); R_ = [q(-ld, .05, .02), q(-ld, h, .02), q(0, h, .02), q(ld, h, .02), q(ld, .05, .02)]
        n0 = o; me = len(L)//2; poli = [R_[0], R_[1], R_[2]] + L[:me + 1][::-1]; pol2 = [R_[2], R_[3], R_[4]] + L[me:][::-1]
        for pp in (poli, pol2):                                                                                          # el muro alrededor del arco, en abanico de cuadritos
            borde = pp[3:]; ext = [pp[0]]*1; f = lambda P, col: m.cara(P if m._normal(P) @ n0 > 0 else P[::-1], n0, col, 'Pelo')
            esq = pp[1]
            for j in range(len(borde) - 1): f(np.array([esq, borde[j], borde[j + 1]]), mz(M1, M2, .35 + .25*(j % 2)))
            f(np.array([pp[0], esq, borde[-1] if pp is poli else borde[0]]), mz(M1, M2, .5)) if pp is poli else f(np.array([pp[2], esq, borde[0]]), mz(M1, M2, .5)); f(np.array([pp[2] if pp is poli else pp[0], esq, borde[0] if pp is poli else borde[-1]]), mz(M1, M2, .6))
        m.tubo(L, [.085]*len(L), o_(OR0, OR1), 'Pelo', n=5, jit=0); z = np.array([p - o*.55 for p in L]); m.cara(z if m._normal(z) @ n0 > 0 else z[::-1], n0, V(1, 1, 1), 'Ventana')
        for j in range(9):                                                                                               # el friso: azulejos turquesa y azul con rombos de coral
            x = -ld + 2*ld*(j + .5)/9; w = ld/9*.94; p = np.array([q(x + dx*w, h*.90 + dy*.26, .05) for dx, dy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]); m.cara(p if m._normal(p) @ n0 > 0 else p[::-1], n0, mz(*((TU0, TU1) if j % 2 else (AZ0, AZ1)), .55), 'Pelo'); p = np.array([q(x + dx*w*.6, h*.90 + dy*.17, .07) for dx, dy in ((-1, 0), (0, -1), (1, 0), (0, 1))]); m.cara(p if m._normal(p) @ n0 > 0 else p[::-1], n0, mz(CO0, CO1, .7) if j % 2 else mz(M1, M2, .9), 'Pelo')
        v = c + V(math.sin(g + math.pi/lados), 0, math.cos(g + math.pi/lados))*r; m.tubo([v + Y*y0, v + Y*(y0 + .25), v + Y*(y0 + .30), v + Y*(y0 + h*.86), v + Y*(y0 + h*.92), v + Y*(y0 + h)], [.26, .26, .17, .15, .28, .30], o_(M0, M2, .5), 'Pelo', n=8, jit=.01); [aro(m, v + Y*(y0 + yy), Y, .21, .035, OR1, 'Pelo', n=10, n2=4) for yy in (.32, h*.85)]
    t = y0 + h; m.loft([ovalo(c + Y*y, X, Z, k, k, n=lados*2, p=2, fase=.5) for y, k in ((t - .02, r*1.02), (t + .08, r*1.14), (t + .22, r*1.16), (t + .30, r*1.02), (t + .85, r*.72), (t + 1.5, r*.70))], o_(M0, M2, .45), 'Pelo', (False, True), jit=.01); aro(m, c + Y*(t + .16), Y, r*1.17, .06, OR1, 'Pelo', n=lados*4, n2=4)
    for i in range(12): g = TAU*i/12; o, s = V(math.sin(g), 0, math.cos(g)), V(math.cos(g), 0, -math.sin(g)); q = lambda x, y: c + o*(r*.72) + s*x + Y*(t + .82 + y); z = np.array(arco(q, .24, .05, .60, 5)); m.cara(z if m._normal(z) @ o > 0 else z[::-1], o, V(1, 1, 1), 'Ventana')
    cupula(m, c + Y*(t + 1.45), r*.74, r*.80); [cupula(m, c + V(math.sin(a + TAU*(i + .5)/4), 0, math.cos(a + TAU*(i + .5)/4))*r*.93 + Y*(t + .28), r*.20, r*.26, n=12) for i in range(4)]
def cipres(m, c, h, az):
    m.loft([ovalo(c + Y*y*h + V(az.uniform(-.05, .05), 0, az.uniform(-.05, .05)), X, Z, k*h, k*h, n=9, p=2, fase=az.random()) for y, k in ((0, .02), (.04, .06), (.18, .105), (.40, .100), (.65, .070), (.85, .035), (1.0, .004))], lambda u, k, p, n: mz(rgb('#1c4a44'), rgb('#5c9a6c'), min(1, max(0, .30 + .30*n[1] + .30*n[2] + .22*(k % 2)))), 'Pelo', jit=.10)
def florido(m, c, h, az, c0, c1):
    P = [c, c + V(az.uniform(-.2, .2), h*.30, 0), c + V(az.uniform(-.2, .2), h*.52, az.uniform(-.2, .2))]; m.tubo(P, [.17, .13, .09], o_(rgb('#5c4048'), rgb('#a88a88')), 'Pelo', n=7, jit=.05)
    for i in range(9):
        g = 2.4*i; e = P[2] + V(math.cos(g)*h*(.12 + .20*(i % 3)/2), h*(.08 + .045*i), math.sin(g)*h*(.12 + .20*(i % 3)/2)); m.tubo([P[1 + i % 2], (P[2] + e)/2, e], [.06, .04, .03], rgb('#7a5c60'), 'Pelo', n=4, jit=.04); bola(m, e, (h*.17, h*.12, h*.17), o_(c0, c1), 'Pelo', n=9, jit=.14)
def lampara(m, c, r, i):
    """Una lámpara de mosaico: la bola de vidrios de colores entre dos tapas de latón."""
    for k in range(8):
        for j, (y0, r0, y1, r1) in enumerate(((-.80, .55, -.30, .94), (-.30, .94, .30, .94), (.30, .94, .80, .55))):
            a, b = TAU*k/8, TAU*(k + 1)/8; p = np.array([c + V(math.cos(t)*rr, yy, math.sin(t)*rr)*r for t, rr, yy in ((a, r0, y0), (b, r0, y0), (b, r1, y1), (a, r1, y1))]); n = uni(p.mean(0) - c); m.cara(p if m._normal(p) @ n > 0 else p[::-1], n, V(1, 1, 1), VI[(k + j + i) % 4])
    for y, k in ((-.82, .56), (.82, .56)): aro(m, c + Y*y*r, Y, k*r, .08*r, OR1, 'Pelo', n=10, n2=4)
    m.loft([ovalo(c + Y*y*r, X, Z, k*r, k*r, n=8, p=2, fase=.5) for y, k in ((-1.25, .03), (-1.05, .22), (-.84, .52))], o_(OR0, OR1), 'Pelo', jit=0); m.loft([ovalo(c + Y*y*r, X, Z, k*r, k*r, n=8, p=2, fase=.5) for y, k in ((.84, .54), (1.05, .30), (1.35, .10), (1.7, .02))], o_(OR0, OR1), 'Pelo', jit=0)
def poste(m, c, h): m.tubo([c - Y*.1, c + Y*.25, c + Y*.3, c + Y*h*.95, c + Y*h, c + Y*(h + .3)], [.17, .15, .075, .06, .11, .01], o_(TU0, TU1), 'Pelo', n=7, jit=.01); [aro(m, c + Y*yy, Y, .11, .03, OR1, 'Pelo', n=9, n2=4) for yy in (.32, h*.5, h*.93)]
def guirnalda(m, a, b, cae, n, i0):
    L = [mz(a, b, u) - Y*cae*4*u*(1 - u) for u in np.linspace(0, 1, 13)]; m.tubo(L, [.014]*13, rgb('#5c5060'), 'Pelo', n=4, jit=0)
    for i in range(n): u = (i + .5)/n; p = mz(a, b, u) - Y*cae*4*u*(1 - u); r = .20 + .05*((i + i0) % 3); d = .35 + .22*((i*2 + i0) % 3); m.tubo([p, p - Y*d], [.010, .010], rgb('#8a6a3c'), 'Pelo', n=4, jit=0); lampara(m, p - Y*(d + 1.6*r), r, i + i0)
def globo(m, c, r, i):
    P_ = ((CO0, CO1), (M1, M2), (TU0, TU1), (AZ0, AZ1), (OR0, OR1), (rgb('#c8447c'), rgb('#ffc4dc'))); a, b = P_[i % 6], P_[(i*2 + 1) % 6 if (i*2 + 1) % 6 != i % 6 else (i + 1) % 6]
    m.loft([ovalo(c + Y*y*r, X, Z, k*r, k*r, n=16, p=2, fase=.5) for y, k in ((-1.45, .16), (-1.1, .36), (-.6, .74), (0, .98), (.35, 1.0), (.75, .76), (1.0, .38), (1.08, .04))], lambda u, k, p, n: mz(*(a if (k//2) % 2 else b), min(1, max(0, .45 + .32*n[1] + .28*n[2]))), 'Pelo', jit=0); m.loft([ovalo(c + Y*y*r, X, Z, .13*r, .13*r, n=6, p=3, fase=.5) for y in (-1.95, -1.72)], rgb('#8a5c3c'), 'Pelo', (True, True), jit=0)
def arma(sal):
    m = Modelo('Jardin', 7); T.materiales(m); m.material('Ventana', (.2, .12, .03), emis=(1.0, .60, .22), fuerza=.80, rug=.6); m.material('AirC', (.9, .9, .9), rug=.5); m.material('Agua', (.10, .24, .32), rug=.15)
    for n_, c in zip(VI, ((.10, .85, .85), (1.0, .72, .18), (1.0, .34, .26), (.20, .46, 1.0))): m.material(n_, tuple(x*.3 for x in c), emis=c, fuerza=1.0, rug=.4)
    az = random.Random(31); m.pieza('Piso', (0, 0, 0)); R0 = 11.4
    caras_ = []
    for k in range(16):                                                                                                   # losas en ronda, partidas al medio, con una cenefa turquesa y otra azul
        ra, rb = 1.05 + .66*k, 1.05 + .66*(k + 1); n = 12 + 6*k
        for i in range(n):
            a, b = TAU*(i + .5*(k % 2))/n, TAU*(i + 1 + .5*(k % 2))/n; g = .020/rb; h = -.012 + az.uniform(-.010, .004); co = mz(*((TU0, TU1) if k == 5 and i % 2 else (CO0, CO1) if k == 5 and i % 4 == 0 else (AZ0, AZ1) if k == 10 and i % 2 else (TU0, TU1) if k == 10 and i % 4 == 0 else (M1, M2)), az.uniform(.25, .8)); q = lambda r, t, y: V(math.sin(t)*r, y, math.cos(t)*r); t = [q(ra + .02, a + g, h), q(ra + .02, b - g, h), q(rb - .02, b - g, h), q(rb - .02, a + g, h)]; m.loft([np.array(t)*V(1, 0, 1) - Y*.10, np.array(t)][::1], lambda u, k_, cc, n_: mz(co, M0, .35*(n_[1] < .8)), 'Pelo', (False, True), jit=.025, jit_p=.01)
    m.loft([ovalo((0, y, 0), X, Z, k, k, n=60, p=2) for y, k in ((-.10, 11.66), (-.030, 11.62), (-.030, .3))], mz(M0, M1, .55), 'Pelo', (False, True), jit=.01)
    for i in range(8):                                                                                                   # la estrella de ocho puntas del centro
        t = TAU*i/8; o, s = V(math.sin(t), 0, math.cos(t)), V(math.cos(t), 0, -math.sin(t)); f = lambda P, c: m.cara(P if m._normal(P)[1] > 0 else P[::-1], Y, c, 'Pelo'); y = Y*(-.004); f(np.array([y, o*.55 + s*.23 + y, o*1.02 + y]), mz(AZ0, AZ1, .55)); f(np.array([y, o*.55 - s*.23 + y, o*1.02 + y]), mz(AZ0, AZ1, .35)); o2, s2 = uni(o + s*math.tan(math.pi/8)), 0; f(np.array([o*.55 + s*.23 + y*2, o2*1.02 + y*2, o*1.02 + y*2]), mz(M1, M2, .8)); f(np.array([o*.55 - s*.23 + y*2, uni(o - s*math.tan(math.pi/8))*1.02 + y*2, o*1.02 + y*2]), mz(M1, M2, .7))
    for r in (1.05, 4.35, 5.01, 7.65, 8.31): aro(m, V(0, -.004, 0), Y, r, .030, mz(OR0, OR1, .6), 'Pelo', n=72, n2=4)
    m.loft([ovalo((0, y, 0), X, Z, k, k, n=40, p=2) for y, k in ((-.6, 36), (-.13, 35), (-.10, .3))], rgb('#7ca468'), 'Pelo', jit=.03); m.pieza('Cosas', (0, 0, 0))
    quiosco(m, V(0, -.1, -18.5), 0.0, 4.8); quiosco(m, pt(24, 2.35)*V(1, 0, 1), 2.35 + math.pi, 3.2, .7, 2.7)
    for i, (a0, a1) in enumerate(((.42, .98), (1.16, 1.72), (1.90, 2.62), (-.98, -.42), (-1.72, -1.16), (-2.62, -1.90))): cantero(m, 12.3, 14.4, a0, a1, az, i, .42); cantero(m, 16.0, 17.6, a0 + .05, a1 - .05, az, i + 2, .52)
    for x in (-5.4, 5.4): [cipres(m, V(x*k, -.1, z), h, az) for k, z, h in ((1.0, -13.4, 6.4), (1.55, -15.5, 7.6), (2.1, -18, 8.4))]
    [cipres(m, pt(r, a) - Y*.1, h, az) for a, r, h in ((1.30, 20, 7.4), (1.62, 21, 8.2), (-1.30, 20, 7.8), (-1.62, 21.5, 7.2), (2.9, 20, 7.0), (-2.9, 20, 7.6), (.62, 25, 9), (-.62, 25, 8.6))]
    [florido(m, pt(r, a) - Y*.1, h, az, rgb(c[0]), rgb(c[1])) for a, r, h, c in ((.98, 19.2, 4.8, ('#c85c94', '#ffd0e4')), (-.98, 19.2, 5.0, ('#c85c94', '#ffd0e4')), (2.10, 19.4, 4.4, ('#b8b0d0', '#ffffff')), (-2.10, 19.0, 4.6, ('#c85c94', '#ffd0e4')), (.46, 22.5, 5.2, ('#b8b0d0', '#ffffff')), (-.46, 22.5, 5.4, ('#c85c94', '#ffd0e4')), (2.72, 15.4, 4.2, ('#c85c94', '#ffd0e4')))]
    for x, z in ((-8.6, -9.0), (8.6, -9.0)):                                                                             # las fuentes, de tres platos
        c = V(x*1.32, 0, z*1.10)
        for y, r in ((.0, 1.9), (1.05, 1.05), (1.75, .55)): m.loft([ovalo(c + Y*(y + yy), X, Z, r*k, r*k, n=16, p=2, fase=.5) for yy, k in ((-.12 if y else 0, .30 if y else 1.0), (.10, .92 if y else 1.02), (.34 if not y else .20, 1.0), (.34 if not y else .20, .88), (.22 if not y else .12, .84))], o_(M0, M2), 'Pelo', (False, False), jit=.01); m.loft([ovalo(c + Y*(y + (.26 if not y else .15)), X, Z, r*k, r*k, n=16, p=2) for k in (.87, .05)], lambda u, k, p, n_: mz(rgb('#3c94b0'), rgb('#a8ecf0'), .3 + .4*az.random()), 'Pelo', (False, True), jit=.05)
        m.tubo([c, c + Y*1.9, c + Y*2.3], [.18, .10, .02], o_(M0, M2), 'Pelo', n=8, jit=0); [m.tubo([c + V(math.cos(t)*r*.90, y + .16, math.sin(t)*r*.90), c + V(math.cos(t)*r*1.12, y + .02, math.sin(t)*r*1.12), c + V(math.cos(t)*r*1.20, max(.24, y - .70), math.sin(t)*r*1.20)], [.020, .026, .016], rgb('#d4f8fc'), 'Pelo', n=4, jit=0) for y, r in ((1.05, 1.05), (1.75, .55)) for t in (TAU*i/8 + y for i in range(8))]
    PO = [pt(11.7, a) for a in (.24, 1.07, 1.81, 2.76, -2.76, -1.81, -1.07, -.24)]; [poste(m, p, 4.4) for p in PO]
    for i in range(8):
        a, b = PO[i] + Y*4.35, PO[(i + 1) % 8] + Y*4.35
        if i != 7: guirnalda(m, a, b, .70, 5 if i != 3 else 4, i)
    for i in range(120): g = az.uniform(0, 6.28); r = az.uniform(2.6, 11); c = pt(r, g, .010); t = az.uniform(0, 6.28); d, s = V(math.cos(t), 0, math.sin(t)), V(-math.sin(t), 0, math.cos(t)); p = np.array([c, c + d*.05 + s*.028, c + d*.12, c + d*.05 - s*.028]); m.cara(p if m._normal(p)[1] > 0 else p[::-1], Y, mz(rgb('#e86a9c'), rgb('#ffe0ec'), az.random()), 'Pelo')
    m.hornear_luz(dirs=30, dist=.9, minimo=.55, suelo=-9, sin_mats=('Fuego', 'Chispa', 'Sol', 'Hielo', 'HieloLuz', 'Ventana') + VI, tinte=(.92, .92, 1.0)); m.pieza('Lejos', (0, 0, 0))
    for i in range(46):                                                                                                  # las chimeneas de roca
        g = 6.2832*i/46 + az.uniform(-.06, .06); d = az.uniform(38, 70); c = pt(d, g); h = az.uniform(4.5, 11)*(1 if d > 50 else .65); w = h*az.uniform(.24, .38); m.loft([ovalo(c + Y*y, X, Z, r, r, n=9, p=2.2, fase=az.random()) for y, r in ((-2, w*1.5), (h*.25, w), (h*.62, w*.55), (h*.78, w*.36), (h*.80, w*.62), (h*.88, w*.58), (h*1.02, w*.05))], lambda u, k, p, n_: mz(rgb('#a8788c'), rgb('#ffd8b8'), min(1, max(0, .30 + .25*u + .25*n_[1] + .22*n_[2]))), 'Pelo', jit=.04)
    for i in range(22): g = 6.2832*(i + .5)/22 + az.uniform(-.10, .10); d = az.uniform(34, 62); globo(m, pt(d, g, d*az.uniform(.10, .27)), az.uniform(1.5, 2.3), i*5 + i//6)
    m.loft([ovalo((0, y, 0), X, Z, k, k, n=40, p=2) for y, k in ((-3, 90), (-1.2, 90), (-1.1, .5))], rgb('#b89a94'), 'Pelo', jit=.01)
    t = F.de_modelo(m); os.makedirs(os.path.dirname(sal), exist_ok=True); np.savez(sal, *t); print('jardín', len(t[0]))
if __name__ == '__main__': arma(sys.argv[1] if len(sys.argv) > 1 else F.TMP + '/M/jardin_t.npz')
