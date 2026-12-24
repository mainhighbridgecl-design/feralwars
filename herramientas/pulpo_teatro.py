"""El escenario del video: un teatro de muelle. Tablas gastadas, telones hechos de velas, cuerdas, faroles y candilejas de concha.

Todo va un tono más apagado que el Pulpo (así él y sus efectos mandan). Uso: python3 pulpo_teatro.py <salida.glb>
"""
import math, sys
import numpy as np
from prismas import *
from raton_ladron import bola, aro
from pulpo import X, Y, Z, TAU, malla, concha, perla
F = .62
def c_(h, k=F): return rgb(h)*k
def teatro(ruta):
    m = Modelo('Teatro', 23); m.material('Pelo', (.5, .5, .5), rug=.95); m.material('Oro', (.5, .5, .5), rug=.55); m.material('Nacar', (.5, .5, .5), rug=.6)
    az = m.az; m.pieza('Piso', (0, 0, 0)); R = 6.9; CZ = .9
    T = [c_(h, .58) for h in ('#a8764c', '#946540', '#b98658', '#85583a', '#9c7050')]
    z = CZ - R
    while z < CZ + R:          # tablas a lo ancho, de distinto largo, con clavos
        w = .36 + .06*az.random(); L = math.sqrt(max(0, R*R - (z + w/2 - CZ)**2)); x = -L + .0
        while x < L - .2:
            l = min(1.6 + 1.7*az.random(), L - x); k = T[int(az.random()*4.99)]; y = .0045 - .0015*az.random(); g = .014
            q = np.array([V(x + g, y, z + g), V(x + g, y, z + w - g), V(x + l - g, y, z + w - g), V(x + l - g, y, z + g)]); m.cara(q, Y, k*(1 + az.uniform(-.06, .06)), 'Pelo')
            for v in (.35, .7): m.cara(np.array([V(x + g, y + .0006, z + w*v), V(x + g, y + .0006, z + w*v + .010), V(x + l - g, y + .0006, z + w*v + .010 + .02*(az.random() - .5)), V(x + l - g, y + .0006, z + w*v)]), Y, k*.80, 'Pelo')
            for xx in (x + .07, x + l - .07): m.gema(V(xx, y + .002, z + w*.5), Y, .012, .003, c_('#4a4350'), 'Oro', n=6)
            x += l
        z += w
    m.loft([np.array([V(math.sin(a)*r, y, CZ + math.cos(a)*r) for a in (TAU*k/60 for k in range(60))]) for r, y in ((R + .02, -.30), (R + .02, -.004), (R - .02, .0012))], c_('#4c3226', .62), 'Pelo', jit=.10)
    # telón de fondo: tres velas grandes cosidas, con pliegues
    m.pieza('Telon', (0, 0, 0)); RT = 6.3; A0, A1 = math.radians(48), math.radians(240); n = 174; H = 6.4
    def pl(j, v): a = A0 + (A1 - A0)*j/n; r = RT + .17*math.sin(a*46) + .07*math.sin(a*19 + 1) - .22*(1 - v)*math.sin(a*46 + .6)*.5; return V(math.sin(a)*r, .02 + H*v, CZ + math.cos(a)*r)
    VV = (0, .06, .12, .30, .5, .72, .92, 1.0); C1, C2 = [c_(h, .60) for h in ('#2e6f7d', '#1d5162', '#3d8794')], [c_(h, .56) for h in ('#1f5a6b', '#174657', '#2f7280')]
    malla(m, [[pl(j, v) for j in range(n + 1)] for v in VV], lambda i, j, c, q: c_('#d9a441', .60) if i == 1 else ((C1 if (j//25) % 2 else C2)[(j*7 % 3)])*(1.0 - .10*(i == 0)), 'Pelo', hacia=lambda c: V(0, c[1], CZ) - c, jit=.04)
    for k in range(7):          # guirnalda de velas recogidas arriba, con fleco dorado
        a0 = A0 + (A1 - A0)*k/7; a1 = A0 + (A1 - A0)*(k + 1)/7; r = RT - .55
        def pg(u, v): a = a0 + (a1 - a0)*u; h = 1.15*4*u*(1 - u); rr = r - .30*math.sin(math.pi*v)*math.sin(math.pi*u)**.5; return V(math.sin(a)*rr, 5.15 - h*v - .16*v + (1 - v)*.45, CZ + math.cos(a)*rr)
        malla(m, [[pg(u, v) for u in np.linspace(0, 1, 15)] for v in np.linspace(0, 1, 7)], lambda i, j, c, q: (c_('#b8434f', .62), c_('#9c3344', .62))[(i) % 2] if i < 5 else c_('#e0b04a', .70), 'Pelo', hacia=lambda c: V(0, c[1] + 1, CZ) - c, jit=.04)
        for u in np.linspace(.04, .96, 17): p = pg(u, 1.0); m.mechon(p, -Y, .16, .030, .020, c_('#e0b04a', .72), c_('#b07a2c', .62))
        p = pg(0, .2); bola(m, p + uni(V(0, 0, CZ) - p*V(1, 0, 1))*.05, .15, c_('#e0b04a', .72), 'Oro', n=9); [m.mechon(p + V(0, -.10, 0), uni(V(.25*math.sin(q), -1, .25*math.cos(q))), .55, .035, .03, c_('#e0b04a', .70), c_('#b07a2c', .6)) for q in (TAU*i/7 for i in range(7))]
    # concha gigante de oro al medio, palos y cuerdas a los costados
    am = math.radians(156); p = V(math.sin(am)*(RT - .62), 4.55, CZ + math.cos(am)*(RT - .62)); e = uni(V(0, 0, CZ) - p*V(1, 0, 1)); concha(m, p - Y*.55, Y, e, 1.25, (c_('#ffe2a0', .74), c_('#e2ab45', .70), c_('#8a5a20', .6)), n=7, comba=.20); perla(m, p - Y*.52 + e*.24, .19, n=11)
    for g in (52, 236):
        a = math.radians(g); b = V(math.sin(a)*(RT - .35), 0, CZ + math.cos(a)*(RT - .35)); m.tubo([b + Y*y for y in np.linspace(0, 6.6, 9)], [.19, .20, .18, .17, .17, .16, .15, .15, .14], [c_('#8a6042'), c_('#6d4a34')], n=9, jit=.06); [m.tubo([b + Y*(y + .02*k) + V(math.sin(q)*.20, 0, math.cos(q)*.20) for k, q in enumerate(TAU*i/10 for i in range(11))], [.035]*11, c_('#c9ad7c'), n=5) for y in (1.1, 1.17, 1.24, 3.6, 3.67)]
    # candilejas: conchas con velita al pie del telón
    m.pieza('Luces', (0, 0, 0))
    for i in range(15):
        a = A0 + (A1 - A0)*(i + .5)/15; r = RT - 1.0; p = V(math.sin(a)*r, 0, CZ + math.cos(a)*r); e = uni(V(0, 0, CZ) - p); concha(m, p + Y*.03, uni(Y - e*.1), e, .34, (c_('#ffe9d2', .8), c_('#f0a98e', .74), c_('#a85a58', .6)), n=4); m.tubo([p - e*.12, p - e*.12 + Y*.12], [.05, .045], c_('#fff0d0', .9), n=7); m.mechon(p - e*.12 + Y*.12, Y, .16, .040, .040, rgb('#ffd27a'), rgb('#fff3c4'), perfil=((0, .5), (.35, 1), (1, .02)))
    m.pieza('Barriles', (0, 0, 0))
    for x, zz, s in ((4.9, -1.9, 1.0), (5.5, -1.1, .85), (-3.3, -3.9, .95)): c = V(x, 0, zz); m.loft([ovalo(c + Y*y*s, X, Z, r*s, r*s, n=12, p=2) for y, r in ((0, .34), (.10, .39), (.45, .45), (.80, .39), (.90, .34))], lambda u, k, q, nn: (c_('#8f6038'), c_('#7a5030'))[k % 2], jit=.06); [aro(m, c + Y*y*s, Y, r*s, .024, c_('#5a5568'), 'Oro', n=14, n2=4, arriba=Z) for y, r in ((.14, .405), (.45, .455), (.76, .405))]
    m.hornear_luz(dist=.7, minimo=.45, gama=.85, tinte=(.92, .92, 1.0), sin_piezas=['Luces']); m.clip('Quieto', .1, lambda t: {'Piso': dict(t=V(0, 1e-5, 0))}); return m.escribir(ruta)
if __name__ == '__main__': print(teatro(sys.argv[1] if len(sys.argv) > 1 else '/tmp/pulpo_teatro.glb'))
