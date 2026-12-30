"""El patio del templo, donde se filma al monje: losas claras, el salón con su techo de puntas alzadas, el arco rojo, bambúes, arces y faroles de piedra, y al fondo los cerros, de noche y con luna."""
import math, os, random, sys
A = os.path.dirname(os.path.abspath(__file__)); H = os.path.dirname(A); sys.path[:0] = [H, H + '/esfinge_boceto', H + '/negro_pelicula']
import numpy as np, foto as F, templo as T
from prismas import *
from tejados import caja_, pt, ventana
from raton_ladron import bola, aro
X, Y, Z = V(1, 0, 0), V(0, 1, 0), V(0, 0, 1)
P0, P1, P2 = rgb('#5e6076'), rgb('#9294a8'), rgb('#bcbccb'); RO0, RO1 = rgb('#7c2420'), rgb('#d8523c'); MA0, MA1 = rgb('#4a2c22'), rgb('#96664a'); TJ0, TJ1 = rgb('#2c3a5c'), rgb('#6c86b0'); CR0, CR1 = rgb('#a89a86'), rgb('#e8dcc4')
gi = lambda a: np.array([[math.cos(a), 0, math.sin(a)], [0, 1, 0], [-math.sin(a), 0, math.cos(a)]])
def techo_curvo(m, c, w, l, y, h, a, vuelo=.9):
    """Cuatro aguas con los aleros que se levantan en las esquinas."""
    R = gi(a); N = 28; f = lambda u, t: (lambda sx, sz, e: c*V(1, 0, 1) + R @ V(sx*mz(w + vuelo, w*.10, u), 0, sz*mz(l + vuelo, l*.45, u)) + Y*(y + h*u**1.55 + .55*e*(1 - u)**3))(*esq(t))
    def esq(t): q = max(abs(math.cos(t)), abs(math.sin(t))); x, z = math.cos(t)/q, math.sin(t)/q; return x, z, (abs(x)*abs(z))**5
    U = np.linspace(0, 1, 8); P = [np.array([f(u, 2*math.pi*(i + .5)/N) for i in range(N)]) for u in U]; m.loft([P[0] - Y*.16] + P, lambda u, k, p, n: mz(TJ0, TJ1, min(1, max(0, .30 + .42*n[1] + .22*(k % 2) + .1*u))), 'Pelo', (True, True), jit=.05); [m.tubo([f(u, t) + Y*.05 for u in U], [.10]*8, mz(TJ0, TJ1, .8), 'Pelo', n=5, jit=.03) for t in (math.pi/4, 3*math.pi/4, 5*math.pi/4, 7*math.pi/4)]
    m.tubo([c*V(1, 0, 1) + R @ V(0, 0, s*l*.52) + Y*(y + h + .06 + .16*abs(s)) for s in (-1, -.5, 0, .5, 1)], [.16]*5, mz(TJ0, TJ1, .9), 'Pelo', n=6, jit=.03); [m.gema(c*V(1, 0, 1) + R @ V(0, 0, s*l*.55) + Y*(y + h + .34), Y, .14, .22, rgb('#ffcf58'), 'Pelo', n=6) for s in (1, -1)]
def salon(m, c, a, w=4.6, l=2.5, y0=.9, h=2.6, dos=True):
    R = gi(a); q = lambda x, y, z: c + R @ V(x, y, z); caja_(m, c, (w + .9, l + .9), -.3, y0*.5, P0, P2, a); caja_(m, c, (w + .4, l + .4), y0*.4, y0, P0, P2, a); caja_(m, c, (w - .35, l - .35), y0, y0 + h, CR0, CR1, a)
    for x in np.linspace(-w, w, 6):
        for z in (l, -l): m.tubo([q(x, y0, z), q(x, y0 + h, z)], [.15, .14], lambda u, k, p, n: mz(RO0, RO1, .4 + .4*n[1] + .25*n[2]), 'Pelo', n=8, jit=.03)
    [m.tubo([q(-w - .2, y0 + yy, z), q(w + .2, y0 + yy, z)], [.10, .10], mz(RO0, RO1, .6), 'Pelo', n=5, jit=.03) for z in (l, -l) for yy in (h - .12, h - .55)]
    for i in range(5):
        x = (i - 2)*w*.40; e = .80 if i != 2 else 1.0
        for s in (1, -1): p = np.array([q(x + dx*e, y0 + yy, s*(l - .33)) for dx, yy in ((-.55, .25), (.55, .25), (.55, h - .75), (-.55, h - .75))]); n = R @ V(0, 0, s); m.cara(p if m._normal(p) @ n > 0 else p[::-1], n, V(1, 1, 1), 'Ventana'); [m.tubo([q(x + dx*e, y0 + .25, s*(l - .31)), q(x + dx*e, y0 + h - .75, s*(l - .31))], [.03, .03], MA0, 'Pelo', n=4, jit=0) for dx in (-.55, -.18, .18, .55)]; [m.tubo([q(x - .55*e, y0 + yy, s*(l - .31)), q(x + .55*e, y0 + yy, s*(l - .31))], [.03, .03], MA0, 'Pelo', n=4, jit=0) for yy in (.25, .95, h - .75)]
    techo_curvo(m, c, w, l, y0 + h, 1.7, a, 1.2)
    if dos: caja_(m, c, (w*.55, l*.55), y0 + h + 1.0, y0 + h + 2.5, CR0, CR1, a); techo_curvo(m, c, w*.56, l*.56, y0 + h + 2.4, 1.6, a, .9)
    for i in range(4): p = c + R @ V(0, 0, l + 1.0 + .34*i); caja_(m, p, (1.6, .20), -.2, y0*(1 - .25*i) - .10, P0, P2, a)
def arco(m, c, a, e=1.0):
    R = gi(a); q = lambda x, y, z=0: c + R @ V(x*e, y*e, z*e); ro = lambda u, k, p, n: mz(RO0, RO1, .42 + .42*n[1] + .22*n[2]); [m.tubo([q(s*1.75, -.1), q(s*1.62, 3.6)], [.19*e, .16*e], ro, 'Pelo', n=10, jit=.02) for s in (1, -1)]; [m.tubo([q(s*1.76, -.1), q(s*1.755, .42)], [.24*e, .235*e], rgb('#2a2636'), 'Pelo', n=10, jit=.02) for s in (1, -1)]
    m.loft([np.array([q(x, 3.62 + .30*abs(x/2.5)**2.4 + y, z) for y, z in ((0, .17), (0, -.17), (.30, -.21), (.30, .21))]) for x in np.linspace(-2.5, 2.5, 11)], ro, 'Pelo', jit=.02); m.loft([np.array([q(x, 3.94 + .30*abs(x/2.6)**2.4 + y, z) for y, z in ((0, .24), (0, -.24), (.13, -.20), (.13, .20))]) for x in np.linspace(-2.65, 2.65, 11)], rgb('#2f3a5a'), 'Pelo', jit=.02); m.tubo([q(-2.0, 2.95), q(2.0, 2.95)], [.12*e, .12*e], ro, 'Pelo', n=6, jit=.02); caja = lambda: None
    m.loft([np.array([q(x, y, z) for x, y in ((-.34, 3.05), (.34, 3.05), (.34, 3.60), (-.34, 3.60))]) for z in (-.08, .10)], rgb('#e8b84a'), 'Pelo', jit=.02)
    L = [q(x, 2.90 - .34*math.cos(x/1.55*math.pi/2)) for x in np.linspace(-1.55, 1.55, 11)]; m.tubo(L, [.065*e]*11, rgb('#e8d8a4'), 'Pelo', n=6, jit=.05); [m.loft([np.array([L[i] - Y*yy + V(dx, 0, 0) for dx in (-w, 0, w)] + [L[i] - Y*yy + R @ V(0, 0, .02)]) for yy, w in ((.05, .05), (.22, .08), (.40, .02))], rgb('#fffaf0'), 'Pelo', jit=0) for i in (2, 4, 6, 8)]
def farol_p(m, x, z, e=1.0):
    o = lambda y, r, n=6: ovalo((x, y*e, z), X, Z, r*e, r*e, n=n, p=2, fase=.5); g = lambda u, k, c, n: mz(P0, P2, .35 + .45*n[1] + .15*n[2]); m.loft([o(-.05, .34), o(.12, .32), o(.14, .13), o(.80, .12), o(.84, .27), o(.96, .30)], g, 'Pelo', jit=.04); m.loft([o(.96, .20), o(1.28, .20)], V(1, 1, 1), 'Ventana', (False, False), jit=0); [m.tubo([V(x + math.cos(t)*.22*e, .95*e, z + math.sin(t)*.22*e), V(x + math.cos(t)*.22*e, 1.30*e, z + math.sin(t)*.22*e)], [.035*e]*2, mz(P0, P1, .5), 'Pelo', n=4, jit=0) for t in np.arange(6)*math.pi/3]; m.loft([o(1.28, .46), o(1.34, .44), o(1.56, .12), o(1.62, .09), o(1.76, .01)], g, 'Pelo', jit=.04)
def bambu(m, c, h, az):
    d = V(az.uniform(-.10, .10), 1, az.uniform(-.10, .10)); n = int(h/.62); co = az.random()
    for i in range(n): a, b = c + d*.62*i, c + d*.62*(i + .97); m.tubo([a, b], [.062, .058], lambda u, k, p, nn: mz(mz(rgb('#2f5a44'), rgb('#4a6a3a'), co), mz(rgb('#7cc08a'), rgb('#b4c870'), co), .4 + .35*nn[1] + .3*nn[2]), 'Pelo', n=6, jit=.03); m.tubo([b - d*.02, b + d*.03], [.070, .070], rgb('#cfe0a0'), 'Pelo', n=6, jit=0)
    for i in range(2, n + 1):
        for j in range(3): g = az.uniform(0, 6.28); b = c + d*.62*i; k = V(math.cos(g), az.uniform(-.1, .4), math.sin(g)); [m.mechon(b + k*.12*q, uni(k + V(az.uniform(-.4, .4), az.uniform(-.5, .2), az.uniform(-.4, .4))), az.uniform(.40, .66), .060, .012, rgb('#3f7a4c'), rgb('#a4dc84'), arriba=Y, dobla=V(0, -.14, 0), mat='Pelo', quilla=.5, perfil=((0, .4), (.35, 1), (1, 0))) for q in (1, 3)]
def arce(m, c, h, az, c0, c1):
    P = [c, c + V(.12, h*.30, .05), c + V(-.12, h*.58, -.08), c + V(.10, h*.82, .05)]; m.tubo(P, [.24, .18, .13, .06], lambda u, k, p, n: mz(MA0, MA1, .4 + .4*n[1] + .2*n[2]), 'Pelo', n=7, jit=.05); cen = []
    for i in range(6): g = 2.4*i; b = mz(P[1], P[3], .25 + .12*i); e = b + V(math.cos(g)*h*.32, h*(.10 + .03*i), math.sin(g)*h*.32); m.tubo([b, (b + e)/2 + Y*.12, e], [.08, .06, .03], MA0, 'Pelo', n=5, jit=.04); cen.append(e)
    cen.append(P[3] + Y*.25)
    for q in cen: bola(m, q, (h*.21, h*.13, h*.21), lambda u, k, p, n: mz(c0, c1, .36 + .45*n[1] + .18*n[2]), 'Pelo', n=10, jit=.09); bola(m, q + V(az.uniform(-.3, .3), h*.08, az.uniform(-.3, .3)), (h*.13, h*.09, h*.13), lambda u, k, p, n: mz(c0, c1, .5 + .45*n[1]), 'Pelo', n=9, jit=.09)
def poste(m, c, h, az): m.tubo([c - Y*.2, c + Y*h], [.13, .12], lambda u, k, p, n: mz(MA0, MA1, .42 + .4*n[1] + .2*n[2]), 'Pelo', n=9, jit=.04); [aro(m, c + Y*h*q, Y, .135, .022, rgb('#e8d8a4'), 'Pelo', n=12, n2=4) for q in (.80, .86, .92)]
def arma(sal):
    m = Modelo('Patio', 7); T.materiales(m); m.material('Ventana', (.2, .12, .03), emis=(1.0, .62, .20), fuerza=1.25, rug=.6); az = random.Random(31); m.pieza('Piso', (0, 0, 0)); L = 1.30; n = 13
    for i in range(-n, n + 1):
        for j in range(-n, n + 1):
            c = V(i*L + .5*L*(j % 2), 0, j*L); r = float(np.linalg.norm(c))
            if r > 11.5: continue
            h = -.014 + az.uniform(-.012, .006); co = mz(P1, P2, az.random()*.9)*(1 if r > 3.0 else 1.05); a = L/2 - .022; t = np.array([c + V(x*a, h, z*a) for x, z in ((1, 1), (1, -1), (-1, -1), (-1, 1))]); m.loft([t*V(1, 0, 1) - Y*.10, t - Y*.012, (t - c)*.98 + c], lambda u, k, cc, n_: mz(co, P0, .35*(n_[1] < .8)), 'Pelo', jit=.03, jit_p=.015)
    m.loft([ovalo((0, y, 0), X, Z, k, k, n=40, p=2) for y, k in ((-.6, 34), (-.13, 33), (-.10, .3))], lambda u, k, c, n_: mz(rgb('#33503e'), rgb('#54785a'), .5), 'Pelo', jit=.03); m.pieza('Cosas', (0, 0, 0))
    salon(m, V(0, 0, -14.6), 0.0); salon(m, pt(17.5, 2.05) *V(1, 0, 1), 2.05 + math.pi, 3.2, 2.0, .7, 2.3, False); salon(m, pt(17.0, -1.75), -1.75 + math.pi, 3.4, 2.0, .7, 2.3, False); arco(m, V(0, 0, 17.5), 0, 1.15); arco(m, V(0, 0, 22.5), 0, 1.3); [farol_p(m, x, z, 1.05) for x, z in ((-4.2, -10.4), (4.2, -10.4), (-3.4, 10.8), (3.4, 10.8), (9.6, -5.2), (-9.6, -5.2), (9.8, 4.4), (-9.8, 4.4))]
    for a0, k in ((.95, 11), (-.95, 11), (2.62, 8), (-2.62, 8)):
        for i in range(k): bambu(m, pt(az.uniform(*((21.5, 26) if abs(a0) < 1.5 else (13.0, 17.5))), a0 + az.uniform(-.24, .24)) - Y*.15, az.uniform(4.6, 7.4), az)
    for a, r, h, c in ((1.42, 20.6, 5.0, ('#8a2c1c', '#f0883a')), (-1.35, 20.8, 5.2, ('#96321e', '#ffa84a')), (.30, 19.6, 4.6, ('#a04a6a', '#ffc4dc')), (-.30, 19.8, 4.7, ('#8a2c1c', '#f0883a')), (2.62, 11.6, 3.8, ('#a04a6a', '#ffc4dc')), (-2.60, 11.7, 4.0, ('#96321e', '#ffa84a'))): arce(m, pt(r, a) - Y*.1, h, az, rgb(c[0]), rgb(c[1]))
    for i in range(5): poste(m, pt(9.6, 2.05 + .11*i), .7 + .32*(i % 3), az)
    for i in range(70): g = az.uniform(0, 6.28); r = az.uniform(3.4, 12); c = pt(r, g, .012); k = az.uniform(.05, .10); s = V(math.cos(3*g), 0, math.sin(3*g)); p = np.array([c + s*k, c + np.cross(Y, s)*k*.6, c - s*k, c - np.cross(Y, s)*k*.6]); m.cara(p if m._normal(p)[1] > 0 else p[::-1], Y, mz(rgb('#c4501e'), rgb('#ffb86a'), az.random()), 'Pelo')
    m.hornear_luz(dirs=30, dist=.9, minimo=.46, suelo=-9, sin_mats=('Fuego', 'Chispa', 'Sol', 'Hielo', 'HieloLuz', 'Ventana'), tinte=(.86, .90, 1.0)); m.pieza('Lejos', (0, 0, 0))
    for i in range(40): g = 6.2832*i/40 + az.uniform(-.06, .06); d = az.uniform(42, 66); c = pt(d, g); h = az.uniform(6, 15)*(1 if d > 52 else .6); w = az.uniform(8, 13); m.loft([ovalo(c + Y*y, X, Z, r, r, n=9, p=2, fase=az.random()) for y, r in ((-2, w), (h*.45, w*.60), (h*.8, w*.26), (h, .2))], lambda u, k, p, n_: mz(rgb('#3a4a86'), rgb('#7c8cc8'), .25 + .5*u + .25*n_[1]), 'Pelo', jit=.03)
    m.loft([ovalo((0, y, 0), X, Z, k, k, n=40, p=2) for y, k in ((-3, 90), (-1.2, 90), (-1.1, .5))], rgb('#33485a'), 'Pelo', jit=.01)
    t = F.de_modelo(m); os.makedirs(os.path.dirname(sal), exist_ok=True); np.savez(sal, *t); print('patio', len(t[0]))
if __name__ == '__main__': arma(sys.argv[1] if len(sys.argv) > 1 else F.TMP + '/M/templo.npz')
