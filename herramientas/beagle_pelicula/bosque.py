"""El bosque de otoño donde se filma al Beagle rastreador: un ruedo de tierra con una rosa de los vientos de piedra, el roble viejo con la puerta encendida y faroles de bellota, el arco de rosas, blancos de paja,
letreros con el sabueso de la veleta y los árboles amarillos y rojos hasta el fondo."""
import math, os, random, sys
A = os.path.dirname(os.path.abspath(__file__)); H = os.path.dirname(A); sys.path[:0] = [H, H + '/esfinge_boceto', H + '/negro_pelicula', H + '/monje_pelicula']
import numpy as np, foto as F, templo as T
from prismas import *
from tejados import pt
from raton_ladron import bola, aro
import beagle_disparos as BD, beagle_formas as BF, beagle_ropa as BR, esfinge as G
X, Y, Z = V(1, 0, 0), V(0, 1, 0), V(0, 0, 1); TAU = 2*math.pi; B = V(1, 1, 1)
_r = rgb; E0, E1 = _r('#5a3f2e'), _r('#a97c55'); P0, P1, P2 = _r('#6b6470'), _r('#a59c9c'), _r('#e0d4c0'); G0, G1 = _r('#3d5a2c'), _r('#a8b04a'); M0, M1 = _r('#3a2619'), _r('#8a6140'); L0, L1 = _r('#7a5330'), _r('#c8945a'); J0, J1 = _r('#c98f34'), _r('#f6d478')
COPA = [(_r(a), _r(b)) for a, b in (('#a83c1c', '#f4813a'), ('#b8641c', '#ffb648'), ('#a8801e', '#ffd85c'), ('#8a2c24', '#e4573c'), ('#6b7a28', '#c8cc54'))]
o_ = lambda c0, c1, b=.42: (lambda u, k, p, n: mz(c0, c1, min(1, max(0, b + .42*n[1] + .22*n[2]))))
def copa(m, c, r, az, cs, n=7, fa=7):
    """La copa de un árbol: bolas de hojas de dos tonos."""
    for i in range(n): a = 2.4*i; q = math.sqrt(i/n); k = r*az.uniform(.52, .72); bola(m, c + V(math.cos(a)*r*.78*q, r*(.40 - .62*q) + az.uniform(-.1, .1)*r, math.sin(a)*r*.78*q), (k, k*.84, k), o_(*COPA[cs[i % len(cs)]], .40), 'Pelo', n=fa, jit=.14)
def farol(m, p, az, k=.16):
    """Un farol con forma de bellota, colgando."""
    m.tubo([p + Y*.45, p + Y*k*.9], [.012, .012], M0, 'Pelo', n=4, jit=0); m.loft([ovalo(p + Y*k*y, X, Z, k*r, k*r, n=8, p=2, fase=.5) for y, r in ((1.05, .20), (.85, .85), (.45, 1.12), (.20, 1.0))], o_(M0, M1), 'Pelo', jit=.05); m.loft([ovalo(p + Y*k*y, X, Z, k*r, k*r, n=8, p=2, fase=.5) for y, r in ((.25, .88), (-.35, .92), (-.95, .55), (-1.35, .05))], B, 'Farol', jit=0, jit_p=0)
def arbol(m, c, h, az, cs, luz=False):
    g = az.uniform(0, TAU); P = [c - Y*.2]; d = uni(V(math.cos(g)*.10, 1, math.sin(g)*.10))
    for k in range(4): P.append(P[-1] + d*h*.15); d = uni(d + V(az.uniform(-.2, .2), .2, az.uniform(-.2, .2)))
    m.tubo(P, [h*q for q in (.072, .050, .042, .036, .028)], o_(M0, M1), 'Pelo', n=7, jit=.07); [m.tubo([P[0] + Y*.28, P[0] + V(math.cos(a)*h*.07, .16, math.sin(a)*h*.07), P[0] + V(math.cos(a)*h*.13, .08, math.sin(a)*h*.13)], [h*.036, h*.026, h*.008], o_(M0, M1), 'Pelo', n=5, jit=.05) for a in (g, g + 2.1, g + 4.2)]
    copa(m, P[-1] + Y*h*.10, h*.30, az, cs, 7, 6)
    if luz: a = math.atan2(-c[0], -c[2]); farol(m, P[3] + V(math.sin(a)*h*.17, -h*.02, math.cos(a)*h*.17), az)
def roble(m, c, h, az):
    """El roble viejo: un tronco como una torre, con la puerta encendida, raíces que abrazan el suelo y la copa enorme."""
    o = lambda y, r, n=14: np.array([c + Y*y + V(math.cos(t)*r*(1 + .10*math.sin(3*t + y) + .05*math.cos(7*t)), 0, math.sin(t)*r*(1 + .10*math.sin(3*t + y))) for t in (TAU*(i + .5)/n for i in range(n))]); m.loft([o(y, r) for y, r in ((-.3, 2.75), (.5, 2.25), (1.6, 1.85), (3.2, 1.70), (5.0, 1.75), (6.4, 2.05))], o_(M0, M1, .36), 'Pelo', jit=.10, jit_p=.03)
    for i in range(9): a = TAU*i/9 + .2; e = V(math.cos(a), 0, math.sin(a)); m.tubo([c + e*1.7 + Y*1.1, c + e*2.6 + Y*.45, c + e*(3.5 + .5*(i % 2)) + Y*.10, c + e*(4.4 + .6*(i % 2)) - Y*.15], [.55, .45, .30, .08], o_(M0, M1, .38), 'Pelo', n=7, jit=.07)
    q = lambda r, h_, z: [c + V(math.cos(t)*r, .55 + h_*max(0, math.sin(t)) + (0 if math.sin(t) >= 0 else -.55), z) for t in np.linspace(-.25, math.pi + .25, 13)]; P = np.array(q(.78, 1.55, 2.02)); m.cara(P[::-1] if m._normal(P) @ Z < 0 else P, Z, B, 'Puerta'); m.tubo(q(.90, 1.70, 1.98), [.13]*13, o_(L0, L1), 'Pelo', n=6, jit=.05)
    for x in (-.28, .28): m.tubo([c + V(x, .1, 2.06), c + V(x, 2.0, 2.06)], [.035, .035], M0, 'Pelo', n=4, jit=0)
    m.tubo([c + V(-.7, 1.05, 2.06), c + V(.7, 1.05, 2.06)], [.035, .035], M0, 'Pelo', n=4, jit=0); BF.huella(m, c + V(0, 2.75, 1.92), uni(V(0, .05, 1)), Y, .34, 'Farol', .05)
    for i in range(8):
        a = TAU*i/8 + .3; e = V(math.cos(a), 0, math.sin(a)); m.tubo([c + Y*5.6 + e*.8, c + Y*7.0 + e*2.6, c + Y*8.0 + e*(4.4 + .5*(i % 2))], [.70, .45, .20], o_(M0, M1, .38), 'Pelo', n=7, jit=.07); copa(m, c + Y*(8.6 + .7*(i % 2)) + e*(4.3 + .6*(i % 3)), 2.7, az, (i % 4, (i + 1) % 4, 1), 7)
        if e[2] > -.2: farol(m, c + Y*(5.7 - .5*(i % 3)) + e*3.6, az, .30); m.tubo([c + Y*(6.1 - .5*(i % 3)) + e*3.6, c + Y*7.5 + e*3.5], [.015, .015], M0, 'Pelo', n=4, jit=0)
    copa(m, c + Y*10.8, 4.2, az, (0, 1, 2, 3), 9)
def diana(m, c, g, k=1.0):
    """Un blanco de paja con anillos, en su caballete; lleva una huella de perro en el medio."""
    f, s = V(math.sin(g), 0, math.cos(g)), V(math.cos(g), 0, -math.sin(g)); n = uni(f + Y*.16); u = uni(Y - n*(Y @ n)); ce = c + Y*1.15*k
    for e in (1, -1): m.tubo([c + s*e*.55*k + f*.12, ce + s*e*.28*k + Y*.72*k - f*.10], [.06*k, .05*k], o_(L0, L1), 'Pelo', n=5, jit=.04)
    m.tubo([c - f*.75*k, ce + Y*.55*k - f*.16], [.06*k, .05*k], o_(L0, L1), 'Pelo', n=5, jit=.04); m.loft([ovalo(ce + n*z*k, s, u, r*k, r*k, n=20, p=2) for z, r in ((-.16, .66), (-.10, .76), (.08, .76), (.14, .68))], o_(J0, J1), 'Pelo', jit=.09)
    for i, (r, co) in enumerate(((.66, '#f4ead0'), (.50, '#d8503a'), (.35, '#f4ead0'), (.20, '#d8503a'))): m.loft([ovalo(ce + n*(.135 + .012*i)*k, s, u, r*k, r*k, n=18, p=2), ovalo(ce + n*(.148 + .012*i)*k, s, u, r*.96*k, r*.96*k, n=18, p=2)], _r(co), 'Pelo', (False, True), jit=.03)
    BF.huella(m, ce + n*.195*k, n, u, .13*k, 'Pelo', .012, _r('#fff6dc'))
def letrero(m, c, g, az):
    m.tubo([c - Y*.1, c + Y*2.3], [.09, .07], o_(L0, L1), 'Pelo', n=6, jit=.05)
    for i, (y, a) in enumerate(((1.95, .25), (1.55, -.5), (1.18, .7))):
        d = V(math.cos(g + a), 0, -math.sin(g + a))*(1 if i != 1 else -1); n = uni(cruz(d, Y)); n = n if n @ -c > 0 else -n; P = [(-.15, -.14), (.72, -.14), (.96, 0), (.72, .14), (-.15, .14)]; BD.placa(m, P, .035, 'Pelo', None, c + Y*y + n*.10, d, Y); [q.__setitem__(2, mz(L0, L1, .4 + .5*max(0, q[1][1]) + .25*abs(q[1] @ n))) for q in m.piezas[m.act]['caras'][-7:]]; BF.huella(m, c + Y*y + n*.142 + d*.30, n, Y, .085, 'Pelo', .008, _r('#fff0c8'))
    BF.sabueso(m, c + Y*2.72, V(math.cos(g), 0, -math.sin(g)), Y, .75, .03, 'Pelo', _r('#8a5a2c'))
def rosal(m, c, r, az, n=9):
    for i in range(5): a = 2.4*i; bola(m, c + V(math.cos(a)*r*.5, r*.45 + .1*az.random(), math.sin(a)*r*.5), (r*.62, r*.52, r*.62), o_(_r('#27482a'), _r('#6d9a48')), 'Pelo', n=7, jit=.14)
    for i in range(n): a = 2.4*i + .5; e = uni(V(math.cos(a), .45 + .5*(i % 3), math.sin(a))); BD.rosita(m, c + Y*r*.45 + e*V(1, .9, 1)*r*.94, e, r*.26, 0)
def arco(m, c, g, az):
    s = V(math.cos(g), 0, -math.sin(g)); f = V(math.sin(g), 0, math.cos(g)); q = lambda t, r: c + s*math.cos(t)*r + Y*(1.9 + math.sin(t)*r if t > 0 and t < math.pi else 1.9)
    for z in (-.3, .3): P = [c + s*1.5 + f*z, *(q(t, 1.5) + f*z for t in np.linspace(.0, math.pi, 11)), c - s*1.5 + f*z]; m.tubo(P, [.07]*13, o_(L0, L1), 'Pelo', n=5, jit=.04)
    for i in range(26):
        u = i/25; t = math.pi*min(1, max(0, (u - .22)/.56)); p = q(t, 1.55) if .22 < u < .78 else c + s*(1.55 if u <= .22 else -1.55) + Y*1.9*(u/.22 if u <= .22 else (1 - u)/.22); p = p + f*.34*math.sin(i*2.1); bola(m, p, .30, o_(_r('#27482a'), _r('#6d9a48')), 'Pelo', n=6, jit=.14); e = uni(p - c - Y*1.6 + f*(1.2 if i % 2 else -.6)); BD.rosita(m, p + e*.25, e, .20, 0)
def arma(sal):
    G.S['ella'] = True
    with BR.tonos(): _arma(sal)
def _arma(sal):
    m = Modelo('Bosque', 7); T.materiales(m); az = random.Random(21); [m.material(n, (.62, .62, .62), rug=.8) for n in ('Flor', 'Pluma', 'Madera', 'Metal', 'TelaS')]
    for n, c, f in (('Farol', (1.0, .62, .14), 1.35), ('Puerta', (1.0, .50, .10), .95), ('FueL', (1.0, .78, .30), .9), ('VidV', (1.0, .6, .1), 1.0)): m.material(n, tuple(x*.2 for x in c), emis=c, fuerza=f, rug=.6)
    m.pieza('Piso', (0, 0, 0)); n = 72; rr = (0, 1.2, 2.4, 3.6, 4.8, 6.0, 7.2, 8.4, 9.6, 11.0, 13.0, 16.0, 21.0, 34.0); al = lambda r, i: -.010 - .012*((i*7919 + int(r*31)) % 5)/5 - (.05 if r > 9 else 0) + (.02*max(0, r - 12))
    for j, (ra, rb) in enumerate(zip(rr[:-1], rr[1:])):                                                                  # tierra pisada al medio, pasto con hojas caídas afuera
        for i in range(n):
            a, b = TAU*i/n, TAU*(i + 1)/n; u = min(1, max(0, (rb - 7.6)/3.4)) + az.uniform(-.16, .16); co = mz(mz(E0, E1, az.uniform(.50, .80)), mz(G0, G1, az.uniform(.40, .85)), min(1, max(0, u))); q = np.array([V(math.sin(t)*r, al(r, k), math.cos(t)*r) for r, t, k in ((ra, a, i), (rb, a, i), (rb, b, i + 1), (ra, b, i + 1))]); m.cara(q if m._normal(q)[1] > 0 else q[::-1], Y, co, 'Pelo')
    BF.rosa_vientos(m, Y*-.022, Y, -Z, 3.3, 2.1, .58, .46, .030, (P2, mz(P1, P2, .45)), (mz(P0, _r('#c8643c'), .6), mz(P0, _r('#7a3c2c'), .6)), 'Pelo')
    for r, w in ((3.55, .07), (1.15, .05), (7.6, .06)): aro(m, V(0, -.022, 0), Y, r, w, mz(P0, P1, .7), 'Pelo', n=64, n2=4)
    for i in range(16): t = TAU*i/16; bola(m, V(math.sin(t)*7.6, .02, math.cos(t)*7.6), (.22, .12, .22), o_(P0, P2), 'Pelo', n=7, jit=.05)
    for i in range(520):                                                                                                 # las hojas caídas
        g = az.uniform(0, TAU); r = 3.8 + 15*az.random()**1.1; c = pt(r, g)*V(1, 0, 1) + Y*(.012 if r < 9 else .03 + .02*max(0, r - 12)); d = uni(V(math.cos(i*2.3), 0, math.sin(i*2.3))); k = az.uniform(.16, .30); co = COPA[i % 5]; q = [c + d*k*x + cruz(Y, d)*k*y + Y*h for x, y, h in ((-.5, 0, 0), (-.1, .24, .03), (.5, 0, .01), (-.1, -.24, .03))]; z = np.array(q); m.cara(z if m._normal(z)[1] > 0 else z[::-1], Y, mz(co[0], co[1], az.uniform(.3, 1)), 'Pelo')
    m.pieza('Cosas', (0, 0, 0)); roble(m, V(0, 0, -16.5), 1, az); arco(m, pt(11.2, 2.15)*V(1, 0, 1), 2.15 + math.pi, az)
    for g, r, k in ((-2.25, 10.2, 1.25), (-2.55, 11.6, 1.05), (2.62, 11.4, 1.15), (1.15, 11.0, 1.1), (-1.0, 11.4, 1.15)): diana(m, pt(r, g)*V(1, 0, 1), g + math.pi, k)
    letrero(m, pt(9.9, -1.75)*V(1, 0, 1), -1.75, az); letrero(m, pt(10.0, 1.62)*V(1, 0, 1), 1.62, az)
    for i in range(20):
        g = TAU*(i + .5)/20 + az.uniform(-.08, .08); r = az.uniform(11.4, 13.5)
        if abs((g + math.pi) % TAU - math.pi) < .35 or abs((g % TAU) - math.pi) < .30: continue
        rosal(m, pt(r, g)*V(1, 0, 1), az.uniform(.65, 1.05), az, 8)
    for i in range(34):
        g = TAU*i/34 + az.uniform(-.06, .06); r = az.uniform(16.0, 26); c = pt(r, g)*V(1, 0, 1)
        if abs(c[0]) < 7.5 and c[2] < 0: continue
        arbol(m, c + Y*.1, az.uniform(6.0, 9.5), az, ((0, 1, 3), (1, 2, 4), (2, 1, 0), (3, 0, 1))[i % 4], i % 3 == 0)
    for i in range(240):                                                                                                 # matas de pasto dorado
        g = az.uniform(0, TAU); r = az.uniform(8.6, 18); c = pt(r, g)*V(1, 0, 1) - Y*.05 + Y*.02*max(0, r - 12)
        for j in range(3): a = 2.1*j + g; m.mechon(c + V(math.cos(a), 0, math.sin(a))*.04, uni(V(math.cos(a)*.35, 1, math.sin(a)*.35)), az.uniform(.20, .46), .045, .012, G0, mz(G1, J1, .5*az.random()), arriba=V(math.cos(a), 0, math.sin(a)), dobla=V(math.cos(a), -.4, math.sin(a))*.08, mat='Pelo', quilla=.4, jit=.02, jit_p=0)
    m.hornear_luz(dirs=26, dist=.9, minimo=.52, suelo=-9, sin_mats=('Farol', 'Puerta', 'FueL', 'VidV'), tinte=(1.0, .92, .90)); m.pieza('Lejos', (0, 0, 0))
    for k, (d0, d1, h0, h1, cs) in enumerate(((31, 40, 9, 14, (('#7a4038', '#d8884c'), ('#8a5a34', '#e8b060'), ('#6a3440', '#c0605a'))), (48, 62, 15, 24, (('#6a4a64', '#b08490'), ('#7a5468', '#c89a90'), ('#5c4468', '#a07c98'))))):          # el bosque, cada vez más lejos y más lila
        for i in range(62):
            g = TAU*i/62 + az.uniform(-.04, .04); d = az.uniform(d0, d1); c = pt(d, g)*V(1, 0, 1); h = az.uniform(h0, h1); ca, cb = (rgb(z) for z in cs[i % 3])
            for j in range(3): a = 2.1*j; bola(m, c + V(math.cos(a)*h*.14, h*(.48 + .14*j), math.sin(a)*h*.14), (h*.27, h*.25, h*.27), o_(ca, cb, .36), 'Pelo', n=7, jit=.08)
            m.tubo([c - Y, c + Y*h*.5], [h*.05, h*.03], ca*.6, 'Pelo', n=5, jit=.03)
    t = F.de_modelo(m); os.makedirs(os.path.dirname(sal), exist_ok=True); np.savez(sal, *t); print('bosque', len(t[0]))
if __name__ == '__main__': arma(sys.argv[1] if len(sys.argv) > 1 else F.TMP + '/M/bosque_b.npz')
