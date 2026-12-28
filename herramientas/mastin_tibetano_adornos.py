"""Lo que se le suma al Mastín tibetano: adornos de épico y legendario, y lo que le flota alrededor en las gracias.

  épico        hielo de amatista: le crece en los cerros del hombro, en la cumbre, en la puerta y en la maza
  legendario   las banderitas de los cachorros. Cada uno que salvó le dejó la suya: le salen de los hombros como dos guirnaldas de luz que flamean solas. Detrás de la
               cumbre, el sol que sale (el mismo de la frazada), y en los tobillos, copos de luz
"""
import math, random
import numpy as np
import mastin_tibetano as MC
from mastin_tibetano import *
from mastin_tibetano_copias import GV
import types

viste, cristal = GV.viste, GV.cristal
EFECTOS = ('Corazon', 'Destello', 'Nota', 'Vena', 'Gota', 'Admira', 'Zeta', 'Estrella', 'Nube', 'Lluvia', 'Polvo', 'Copo', 'Nevada', 'Roca', 'HuesoG', 'Onda')

def epico(m):
    az = random.Random(77)
    def hombros():
        for l, sg, L_ in (('D', 1, ((.20, .150, .11, .80, .9, .55, .190, .034), (.13, .120, -.21, .45, .8, -.70, .215, .036), (.27, .050, -.08, 1.1, .45, -.20, .150, .028), (.24, .060, .16, 1.0, .5, .55, .130, .026))),
                          ('I', -1, ((.05, .175, -.05, .30, 1, -.25, .200, .034), (.11, .145, .05, .75, 1, .20, .155, .029), (-.02, .165, .07, -.05, 1, .45, .130, .026), (.14, .110, -.10, 1.0, .7, -.55, .140, .027)))):
            H = HOMBRO*V(sg, 1, 1); m.en('Hombrera' + l); [cristal(m, H + V(sg*x, y, z), V(sg*dx, dy, dz), L, r, az) for x, y, z, dx, dy, dz, L, r in L_]
    def corona():
        m.en('Casco')
        for t, L, r in ((90, .190, .032), (62, .150, .027), (118, .150, .027), (38, .110, .022), (142, .110, .022), (270, .170, .030), (245, .130, .025), (295, .130, .025)): a = math.radians(t); d = V(math.cos(a), 0, math.sin(a)); k = .200 if d[2] > 0 else .318; cristal(m, h_(d[0]*.300, .212 + .150*max(0, d[2])**1.7, -.045 + d[2]*k*.92), uni(d*.55 + Y*.95), L, r, az)
    def arma():
        import mastin_tibetano_vivo as G; O, S, U, N, c = G._ejes_puerta(); q = lambda x, y, z: c + S*x + U*y + N*z; m.en('Puerta')
        for x, y, dx, dy, L, r in ((.395, .640, .75, .75, .190, .034), (.425, .555, 1.0, .25, .140, .027), (.330, .705, .35, 1.0, .150, .028), (-.395, .640, -.75, .75, .160, .030), (-.330, .705, -.30, 1.0, .125, .025), (-.425, -.640, -1.0, -.45, .130, .026)): cristal(m, q(x, y, .012), S*dx + U*dy + N*.30, L, r, az)
        O, a, f, n = G._ejes_arma(); m.en('Mandoble'); u = O + a*.6; [cristal(m, u + a*h + (f*x + n*z)*.150, uni((f*x + n*z) + a*.45*np.sign(h)), L, r, az) for h, x, z, L, r in ((.12, 1, 1, .120, .025), (.12, -1, 1, .100, .022), (-.12, 1, -1, .105, .023), (.12, -1, -1, .120, .025))]
    viste(m, 'armadura_epico', hombros); viste(m, 'casco_epico', corona); viste(m, 'arma_epico', arma)

BANDERAS = [rgb(c) for c in ('#3f8fe8', '#f6f3ea', '#ea4635', '#46b566', '#ffc93c')]
def legendario(m):
    W = V(1, 1, 1)
    def guirnaldas():
        """Dos tramos por lado, que el juego mueve como alas."""
        for l, sg in (('D', 1), ('I', -1)):
            A, B, C = V(sg*.330, 1.455, -.300), V(sg*.800, 1.830, -.560), V(sg*1.300, 1.930, -.900); h0 = m.pieza('Ala' + l, A, 'Torso'); h1 = m.pieza('AlaP' + l, B, h0); k = 0
            for h, P0_, P1_, n in ((h0, A, B, 4), (h1, B, C, 4)):
                cu = lambda t: mz(P0_, P1_, t) - Y*.085*4*t*(1 - t); m.en(h); m.tubo([cu(t) for t in np.linspace(0, 1, 8)], [.0100]*8, W, 'Aureola', n=5, jit=0); d = uni(P1_ - P0_)
                for i in range(n):
                    t = (i + .62)/(n + .25); c = cu(t); w, L = .062, .200 - .012*k; no = uni(np.cross(d, Y)); co = BANDERAS[k % 5]; k += 1; on = lambda u, v: no*(.030*math.sin(u*5.0 + k) + .010*v)*u
                    tela(m, [[(c + d*w*v - Y*(.004 + L*u - (.045*(1 - abs(v)) if u > .99 else 0)) + on(u, v), no) for v in (-1, -.5, 0, .5, 1)] for u in np.linspace(0, 1, 6)], .007, lambda u, v, cc, nn, co=co: co if .10 < u < .92 else mz(co, C0, .55), 'Pluma', jit=.03)
                    ce = c - Y*L*.48 + on(.48, 0)                                                                     # la patita de cada cachorro
                    for s in (1, -1): [m.gema(ce + d*x*.030 + Y*y*.030 + no*s*.0075, no*s, r_*.030, .0035, C0 if k % 5 != 2 else R2, 'Pluma', n=7, h2=.001) for x, y, r_ in ((0, -.35, .62), (-.80, .42, .26), (-.28, .86, .27), (.30, .84, .27), (.82, .38, .26))]
                    m.gema(c + Y*.004, Y, .014, .010, W, 'Aureola', n=6)
    def amanecer():
        c = h_(0, .250, -.330); m.pieza('Halo', c, 'Cabeza'); ar = lambda r, g, a0=-24, a1=204: m.tubo([c + V(math.cos(math.radians(a)), math.sin(math.radians(a)), 0)*r for a in np.linspace(a0, a1, 30)], [g]*30, W, 'Aureola', n=5, jit=0); ar(.460, .0140); ar(.395, .0075)
        for i in range(13): t = math.radians(-18 + 216*i/12); d = V(math.cos(t), math.sin(t), 0); m.mechon(c + d*.478, d, .185 if i % 2 == 0 else .105, .030, .010, W, W, arriba=Z, quilla=1, mat='Aureola', perfil=((0, .8), (.25, 1), (.7, .45), (1, 0)), jit=0, jit_p=0)
    def tobillos():
        for l, sg in (('D', 1), ('I', -1)):
            K = TOBILLO*V(sg, 1, 1); m.en('Pie' + l)
            for i, (a, y, r) in enumerate(((sg*70, .060, .052), (sg*118, -.010, .040), (sg*30, -.030, .034))): d = polar(a); c = K + d*.205 + Y*y; S_ = uni(np.cross(Y, d)); [m.loft([np.array([c + (S_*math.cos(t + q) + Y*math.sin(t + q))*r*k + d*h for q, k in ((-.16, .10), (0, 1.0), (.16, .10))] + [c + d*h]) for h in (-.006, .006)], W, 'Aureola', jit=0, jit_p=0) for t in (math.pi*j/3 + .2*i for j in range(6))]
    viste(m, 'armadura_legendario', guirnaldas); viste(m, 'casco_legendario', amanecer); viste(m, 'zapatos_legendario', tobillos)

def efectos(m):
    """Piezas escondidas que cada animación prende donde le sirven, modeladas en el origen mirando hacia adelante. Los corazones, las notas y demás son los del Maine Coon."""
    GV.MC = types.SimpleNamespace(NOMBRE=NOMBRE, ovillo_suelto=lambda m, c, r: m.pieza('OvilloG', (0, 0, 0))); GV.efectos(m)
    for n in [n for n in m.orden if n == 'OvilloG' or n.startswith('Hebra')]: del m.piezas[n]; m.orden.remove(n)
    e = lambda n: m.pieza(n, (0, 0, 0), NOMBRE, .002); W = V(1, 1, 1)
    for i in range(8):                                                                                                 # copos: seis brazos con su horquilla
        e(f'Copo{i}')
        for j in range(6 if i % 2 else 3): t = math.pi*j/3 if i % 2 else 2*math.pi*j/6; d = V(math.cos(t), math.sin(t), 0); p = V(-d[1], d[0], 0); m.tubo([d*(-.050 if i % 2 == 0 else .004), d*.055], [.0062, .0050], W, 'Nieve', n=4, jit=0); [m.tubo([d*s*.030, d*s*.045 + p*q*.017], [.0045, .0035], W, 'Nieve', n=4, jit=0) for q in (1, -1) for s in ((1, -1) if i % 2 == 0 else (1,))]
    for i in range(8): e(f'Nevada{i}'); az = random.Random(40 + i); [bola(m, V(az.uniform(-.05, .05), az.uniform(-.03, .05), az.uniform(-.05, .05)), az.uniform(.036, .068), lambda u, k, c, n: mz(N2, N0, .5 + .5*n[1]), 'Pelo', n=7, jit=.03) for _ in range(3)]
    for i in range(6): e(f'Roca{i}'); az = random.Random(60 + i); m.loft([np.array([V(math.cos(t)*r*az.uniform(.8, 1.2), y, math.sin(t)*r*az.uniform(.8, 1.2)) for t in (2*math.pi*(k + .5*(j % 2))/6 for k in range(6))]) for j, (y, r) in enumerate(((-.050, .030), (-.020, .066), (.024, .058), (.056, .022)))], lambda u, k, c, n: mz(rgb('#4b4650'), rgb('#a59a96'), .5 + .5*n[1]), 'Pelo', jit=.08)
    e('HuesoG'); hueso_(m, V(-.105, 0, 0), V(.105, 0, 0), .044)
    for i in range(3): e(f'Onda{i}'); m.tubo([V(math.sin(t)*.16, math.cos(t)*.16 - .10, 0) for t in np.linspace(-.80, .80, 9)], [.004, .010, .015, .018, .019, .018, .015, .010, .004], W, 'OroLuz', n=5, jit=0)
