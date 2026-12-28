"""Las piezas sueltas de las habilidades del Mastín tibetano Berserker y Chamán: arte3d/vivos/perro_mastin_tibetano/efectos_clases.glb.

    python3 herramientas/mastin_tibetano_clases_efectos.py [foto.jpg]

Las usan juego3d/habilidades/recetas_berserker.gd y recetas_chaman.gd. Todo sale de lo que lleva cada uno: del Berserker, la puerta rota (tablas, trancas, la aldaba), los cuernos y
sus patas; del Chamán, la manta (el árbol y el río), la corona (hojas, flores, bayas) y el tótem. Medidas en bloques; miran hacia +Z y se apoyan en y = 0.
"""
import math, os, random, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from prismas import *
from raton_ladron import bola
import mastin_tibetano as MC, mastin_tibetano_clases as Q
from mastin_tibetano import X, Y, Z
from placas import superficie, placa, bisel, ribete, region
from mastin_tibetano_clases import c_, H0, H1, H2, H3, H4, B0, B1, B2, B3, S0, S1, S2, S3, V0, V1, V2, V3, V4, D0_, D1_, D2_, D3_, W0, W1, W2, Q0, Q1, Q2, C0, C1, N0
from maine_coon_efectos import escribir
SAL = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'arte3d', 'vivos', 'perro_mastin_tibetano', 'efectos_clases.glb')
W = V(1, 1, 1); lz = lambda a, b, n, k=.5: mz(a, b, min(1, max(0, .5 + k*(n[1]*.75 + n[2]*.35 - n[0]*.15))))
MA, MB, MC_, MD = c_('#9a6a42', '#774c2c', '#53321d', '#37200f')
def hoja(m, p, d, L, w, tono=1, arriba=Y, dobla=(0, 0, 0)): a, b = ((V3, V2), (V2, V1), (V2, V0), (V4, V2))[tono % 4]; m.mechon(p, d, L, w, w*.28, a, b, arriba=arriba, dobla=dobla, quilla=.45, perfil=((0, .15), (.20, .75), (.45, 1.0), (.72, .72), (.90, .28), (1, 0)), jit=.05)

def berserker(m):
    az = random.Random(3)
    m.pieza('Cuernos', (0, 0, 0))                                                                                       # los suyos, enteros los dos, para embestir
    for sg in (1, -1):
        L = [V(sg*x, y, z) for x, y, z in ((.10, .02, -.12), (.30, .05, -.10), (.50, .08, .02), (.62, .14, .22), (.62, .22, .46), (.52, .28, .66))]; cl = [(i/5, p) for i, p in enumerate(L)]; us = np.linspace(0, 1, 15); m.tubo([curva(cl, u) for u in us], [(.135*(1 - u)**.72 + .008)*(1 + (.06 if i % 2 else -.02)*(u < .75)) for i, u in enumerate(us)], lambda u, k, c, n: mz(B2, B0, min(1, .2 + u)), 'Pelo', n=8, jit=.05)
    m.tubo([V(-.16, .02, -.12), V(0, .05, -.14), V(.16, .02, -.12)], [.13, .15, .13], lambda u, k, c, n: lz(H4, H1, n), 'Metal', n=8)
    for i in range(3):                                                                                                  # astillas de la puerta
        m.pieza(f'Astilla{i}', (0, 0, 0)); L, w = az.uniform(.30, .46), az.uniform(.05, .085); sc = lambda t, k, dx=0.: np.array([V(dx + x*w*k, -L/2 + L*t, z*w*.42*k) for x, z in ((1, 1), (-1, 1), (-1, -1), (1, -1))]); m.loft([sc(0, .15, w*.5), sc(.12, .8, w*.2), sc(.55, 1.0), sc(.82, .7, -w*.25), sc(1, .08, -w*.4)], lambda u, k, c, n: mz(lz(MD, MA, n), MB, .3), 'Pelo', jit=.08)
    m.pieza('Tranca', (0, 0, 0)); qx = lambda x, h, w, dx=0.: np.array([V(x + dx*(1 if a > 0 else -1), y*h, z*w) for a, y, z in ((1, 1, .55), (1, .55, 1), (-1, -.55, 1), (-1, -1, .55), (-1, -1, -.55), (1, -.55, -1), (1, .55, -1), (1, 1, -.55))])          # una viga de la puerta: madera astillada, con sus flejes de fierro
    m.loft([qx(-.56, .018, .014, .05), qx(-.50, .046, .034, .04), qx(-.46, .058, .042), qx(-.18, .054, .044), qx(.10, .060, .041), qx(.44, .056, .043), qx(.51, .040, .034, -.05), qx(.58, .012, .012, -.05)], lambda u, k, c, n: mz(lz(MD, MA, n), MC_, .55 if (k + int((c[0] + 1)*7)) % 4 == 0 else 0), 'Pelo', jit=.07)
    for x, w in ((-.34, .046), (.02, .036), (.36, .046)): m.loft([qx(x - w, .064, .049), qx(x - w*.8, .072, .057), qx(x + w*.8, .072, .057), qx(x + w, .064, .049)], lambda u, k, c, n: lz(H4, H1, n, .6), 'Metal', jit=.05); [m.gema(V(x, sy*.032, .057), Z, .015, .014, H0, 'Metal', n=6) for sy in (1, -1)]
    for i, a in enumerate((0, 1, 0)): Q.aro(m, V(-.40, -.095 - .062*i, .02), Z if a else X, .034, .0095, H2, 'Metal', n=9, n2=5)
    m.pieza('Placa', (0, 0, 0)); R_ = .56; cil = superficie(lambda u, v: V(math.sin(u/R_)*R_, v, math.cos(u/R_)*R_ - R_ - .35*v*v), lambda u, v: V(0, v, -R_)); BO = [(-.205, .195), (-.10, .165), (0, .200), (.10, .165), (.205, .195), (.215, .02), (.150, -.130), (0, -.250), (-.150, -.130), (-.215, .02)]
    mart = lambda u, v, p, n, d: mz(lz(H4, H1, n, .5), H0 if (int((u + 1)*17) + int((v + 1)*13)*3) % 5 == 0 else H3, .30); placa(m, cil, BO, du=.052, dv=.060, grosor=.042, col=mart, mat='Metal', jit=.06); ribete(m, cil, BO, .021, lambda u, k, c, n: lz(H3, H0, n, .6), 'Metal', n=6, cerrada=True, alza=.004)
    bisel(m, cil, region([(-.048, .120), (0, .152), (.048, .120), (.040, -.095), (0, -.175), (-.040, -.095)]), [(0, 0), (.014, .030)], .05, .06, lambda *q: H2, 'Metal'); bisel(m, cil, region([(-.196, .060), (.196, .060), (.200, .002), (-.200, .002)]), [(0, 0), (.006, .017)], .05, .05, lambda *q: H4, 'Metal')          # el nervio del medio y el fleje que lo cruza
    for u, v, a in ((-.165, .031, .018), (.165, .031, .018), (-.085, .031, .018), (.085, .031, .018), (-.160, .150, .004), (.160, .150, .004), (-.105, -.105, .004), (.105, -.105, .004)): p_, n_ = cil(u, v); m.gema(p_ + n_*a, n_, .0175, .017, Q0 if a > .01 else H0, 'Metal', n=6)
    for u, v, L, g in ((.075, .098, .075, .5), (-.110, -.045, .060, -.7), (.095, -.060, .050, .9)): c, s_ = math.cos(g), math.sin(g); bisel(m, cil, region([(u + x*c - y*s_, v + x*s_ + y*c) for x, y in ((-L, 0), (0, .0065), (L, 0), (0, -.0065))]), [(0, 0), (.002, .003)], .05, .05, lambda *q: H0, 'Metal')                                                # sus rayones
    m.pieza('Pata', (0, 0, 0))                                                                                          # la huella de su pata, que queda marcada en el suelo
    for x, z, a, b in ((0, -.10, .30, .25), (-.32, .16, .115, .15), (-.115, .33, .12, .16), (.115, .33, .12, .16), (.32, .16, .115, .15)): m.loft([np.array([V(x + math.cos(t)*a*k, y, z + math.sin(t)*b*k*(1 - .18*(math.sin(t) < 0)*(a > .2))) for t in np.linspace(0, 2*math.pi, 11)[:-1]]) for y, k in ((0, 1.0), (.020, .92), (.030, .60))], W, 'Pelo', (False, True), jit=.02)
    m.pieza('Colmillos', (0, 0, 0))                                                                                     # la dentellada: cuatro arriba y cuatro abajo, en arco
    for sy in (1, -1):
        for x, L in ((-.36, .34), (-.13, .22), (.13, .22), (.36, .34)): m.mechon(V(x, sy*.40, -abs(x)*.35), uni(V(-x*.25, -sy, .12)), L, .070, .060, C1, W, arriba=Z, quilla=1, perfil=((0, .8), (.25, 1), (.7, .55), (1, .02)), jit=.02)

def chaman(m):
    az = random.Random(8)
    for i in range(2):                                                                                                  # una raíz que sale de la tierra y se cierra como una garra
        m.pieza(f'Raiz{i}', (0, 0, 0)); L = [V(0, -.25, -.35), V(.02, .30, -.42), V(-.04, .78, -.30), V(.05, 1.12, .0), V(0, 1.10, .30), V(-.03, .86, .44)]; cl = [(k/5, p*V(1, az.uniform(.9, 1.1), 1)) for k, p in enumerate(L)]; us = np.linspace(0, 1, 13); m.tubo([curva(cl, u) + V(.02*math.sin(u*14 + i), 0, .02*math.cos(u*11)) for u in us], [.135*(1 - u)**.8 + .012 for u in us], lambda u, k, c, n: mz(lz(D3_, D1_, n), D2_, .25*(k % 2)), 'Pelo', n=7, jit=.09)
        for u, d in ((.30, V(1, .5, .1)), (.48, V(-1, .4, .2)), (.62, V(.9, .3, .6))): a = curva(cl, u); d = uni(d); m.tubo([a, a + d*.13 + Y*.04, a + d*.24 + Y*.12], [.045, .030, .008], D2_, 'Pelo', n=5, jit=.08); hoja(m, a + d*.22 + Y*.10, uni(d + Y*.6), .20, .070, az.randrange(3))
    for i in range(3):                                                                                                  # la espina: verde, curva, con su punta clara
        m.pieza(f'Espina{i}', (0, 0, 0)); h, r = (1.10, .86, .66)[i], (.150, .130, .115)[i]; q = lambda t, k, f=0: np.array([V(math.cos(a)*r*k, -.12 + (h + .12)*t, math.sin(a)*r*k + .20*t*t) for a in (2*math.pi*(j + f)/6 for j in range(6))]); m.loft([q(0, 1.15), q(.25, 1.0, .3), q(.55, .66), q(.82, .32, .3), q(1.0, .02)], lambda u, k, c, n: mz(mz(lz(V4, V1, n, .6), D3_, max(0, .55 - c[1]/h*1.6)), mz(C0, S0, .25), min(1, max(0, (c[1]/h - .66)*2.9))), 'Pelo', jit=.07)
        for s, t in ((1, .22), (-1, .38), (1, .55)): hoja(m, V(s*r*.7, h*t, .04), uni(V(s, .55, .15)), .24*(1 - t*.4), .075, az.randrange(3), dobla=-Y*.25)
    # un roble joven, con cara de tener sueño: el tronco, la copa y los dos brazos aparte, para que pegue
    m.pieza('Tronco', (0, 0, 0)); an = lambda y, r, f=0, dz=0.: np.array([V(math.cos(t)*r*(1 + .10*math.sin(3*t + y*4)), y, math.sin(t)*r*(1 + .10*math.cos(2*t)) + dz) for t in (2*math.pi*(j + f)/9 for j in range(9))]); m.loft([an(-.10, .46), an(.10, .33, .3), an(.45, .25), an(.95, .235, .3), an(1.35, .27), an(1.62, .33, .3), an(1.72, .20)], lambda u, k, c, n: mz(lz(D3_, D0_, n, .55), D2_, .30*(k % 2)), 'Pelo', jit=.07)
    for a in range(6): t = 2*math.pi*a/6 + .3; d = V(math.cos(t), 0, math.sin(t)); m.tubo([d*.18 + Y*.22, d*.42 + Y*.06, d*.66 - Y*.06], [.10, .075, .02], D3_, 'Pelo', n=5, jit=.09)
    for s in (1, -1): m.gema(V(s*.098, 1.13, .232), uni(V(s*.25, .05, 1)), .058, .026, H4, 'Pelo', n=9, h2=.01); m.gema(V(s*.105, 1.148, .262), Z, .016, .008, N0, 'Pelo', n=6, h2=.002); m.tubo([V(s*.170, 1.215, .205), V(s*.100, 1.235, .245), V(s*.040, 1.205, .250)], [.020, .026, .018], D3_, 'Pelo', n=5)
    m.tubo([V(-.075, .985, .240), V(0, .960, .262), V(.075, .985, .240)], [.014, .018, .014], H4, 'Pelo', n=5); m.mechon(V(0, 1.08, .235), uni(V(.1, .15, 1)), .16, .040, .036, D2_, D1_, arriba=Y, quilla=.6, perfil=((0, 1), (.7, .8), (1, .5)))
    m.pieza('Copa', V(0, 1.62, 0))
    for x, y, z, r in ((0, 2.02, 0, .60), (.40, 1.86, .10, .40), (-.42, 1.90, .02, .42), (.10, 1.92, .40, .38), (-.08, 1.94, -.42, .40), (.05, 2.44, .02, .40)): bola(m, V(x, y, z), (r, r*.82, r), lambda u, k, c, n: lz(V3, V1, n, .60) if (k + int(c[1]*9)) % 5 else lz(V2, V0, n, .5), 'Pelo', n=9, jit=.10)
    for _ in range(74): t, p = az.uniform(0, 6.28), az.uniform(-.35, 1.35); d = uni(V(math.cos(t)*math.cos(p), math.sin(p), math.sin(t)*math.cos(p))); c = V(0, 2.05, 0) + d*V(.70, .64, .70)*az.uniform(.90, 1.02); hoja(m, c, uni(d*.6 + V(az.uniform(-.7, .7), -.55, az.uniform(-.7, .7))), az.uniform(.22, .34), .10, az.randrange(4), arriba=d)
    for _ in range(7): t = az.uniform(0, 6.28); bola(m, V(math.cos(t)*.62, az.uniform(1.72, 2.20), math.sin(t)*.62), .046, lambda u, k, c, n: lz(S2, S0, n), 'Pelo', n=7)
    for l, sg in (('D', 1), ('I', -1)):
        m.pieza('Rama' + l, V(sg*.22, 1.30, .02)); P = [V(sg*.18, 1.30, .02), V(sg*.46, 1.46, .06), V(sg*.72, 1.42, .14), V(sg*.94, 1.56, .20)]; m.tubo(P, [.095, .078, .066, .050], lambda u, k, c, n: lz(D3_, D1_, n), 'Pelo', n=6, jit=.08); e = P[-1]
        for d in (V(sg*.7, .5, .3), V(sg*.9, -.05, .2), V(sg*.5, .3, .9), V(sg*.2, .9, .0)): d = uni(d); m.tubo([e, e + d*.17], [.034, .010], D2_, 'Pelo', n=5); hoja(m, e + d*.15, uni(d + Y*.2), .20, .072, az.randrange(3))
        bola(m, P[1] + V(sg*.06, .15, 0), (.19, .15, .18), lambda u, k, c, n: lz(V3, V1, n), 'Pelo', n=8, jit=.10)
    for i in range(3): m.pieza(f'Hoja{i}', (0, 0, 0)); hoja(m, V(0, -.10, 0), Y, .24, .080, i, arriba=Z, dobla=(0, 0, .3))
    m.pieza('Flor', (0, 0, 0)); Q.edelweiss(m, V(0, 0, 0), Y, .17)
    m.pieza('Semilla', (0, 0, 0)); bola(m, V(0, 0, 0), (.055, .075, .055), lambda u, k, c, n: lz(D2_, Q0, n), 'Pelo', n=8, eje=Y); [m.mechon(V(0, .05, 0), uni(V(s*.75, 1, .1)), .26, .070, .012, V1, V0, arriba=Z, dobla=V(s*.25, 0, 0), quilla=.2, perfil=((0, .25), (.3, .8), (.65, 1), (.9, .6), (1, .1))) for s in (1, -1)]
    m.pieza('Brote', (0, 0, 0)); m.tubo([V(0, -.05, 0), V(.01, .16, .01), V(-.01, .34, .02)], [.030, .024, .014], V2, 'Pelo', n=6); [hoja(m, V(0, y, .01), uni(d), .24, .090, t, dobla=-Y*.25) for y, d, t in ((.32, V(.8, .9, .1), 2), (.32, V(-.8, .9, .1), 1), (.20, V(.2, .5, .9), 0), (.36, V(0, 1, -.1), 2))]
    SUR = (0, .030, .004, .036, .000, .026, .010, .038, .002, .030, .006, .028, 0)
    for i, (w, h, R_) in enumerate(((.300, .270, .44), (.215, .235, .30), (.165, .185, .22))):                          # un pedazo de corteza: costillas y surcos, el borde quebrado y su musgo arriba
        m.pieza(f'Corteza{i}', (0, 0, 0)); rot = [az.uniform(-.030, .030) for _ in range(40)]
        def f(y, k, saca, i=i, w=w, h=h, R_=R_, rot=rot):
            u = np.linspace(-w*k, w*k, 13); e = lambda q, r, a: V(math.sin(q/R_)*r, y + a, math.cos(q/R_)*r - R_); bo = abs(y)/h
            return np.array([e(q, R_ + (.022 + SUR[(j + i*3) % 13])*saca, rot[(j*3 + i) % 40]*bo) for j, q in enumerate(u)] + [e(q, R_ - .030, rot[(j*3 + i) % 40]*bo) for j, q in reversed(list(enumerate(u)))])
        def tono(u, k, c, n, i=i, h=h):
            su = SUR[(k % 13 + i*3) % 13] < .012 and k < 12; b = lz(D2_, D0_, n, .55); return mz(b, D3_, .80) if su else mz(b, V3, .75) if c[1] > h*.45 and k < 12 and (k + i) % 3 == 0 else mz(D0_, C1, .5) if k == 12 or k == 25 else b
        m.loft([f(-h, .55, .35), f(-h*.86, .86, .9), f(-h*.40, 1.0, 1.0), f(h*.10, .97, 1.08), f(h*.58, .98, 1.0), f(h*.88, .84, .9), f(h, .52, .35)], tono, 'Pelo', jit=.10)
        for _ in range((6, 4, 3)[i]): q, y = az.uniform(-w*.8, w*.8), h*az.uniform(.25, .95); n_ = V(math.sin(q/R_), 0, math.cos(q/R_)); hoja(m, n_*(R_ + .045) - Z*R_ + Y*y, uni(n_*.5 + Y + X*az.uniform(-.6, .6)), .13*az.uniform(.8, 1.2), .046, az.randrange(3), arriba=n_)
    # el brazo del roble: una rama como un tronco, con la mano abierta, para pegar con ella
    for l, sg in (('D', 1), ('I', -1)):
        m.pieza('Brazo' + l, (0, 0, 0)); P = [V(sg*x, y, z) for x, y, z in ((-.10, -.04, -.02), (.20, .06, .0), (.52, .24, .05), (.84, .26, .15), (1.10, .16, .27), (1.26, .12, .34))]; cl = [(q/5, p) for q, p in enumerate(P)]; us = np.linspace(0, 1, 15); m.tubo([curva(cl, u) + V(0, .012*math.sin(u*23), .012*math.cos(u*19)) for u in us], [(.150 - .070*u + .020*math.sin(u*17) + .045*max(0, 1 - abs(u - .93)/.10)) for u in us], lambda u, k, c, n: mz(lz(D3_, D0_, n, .55), D3_, .55 if k % 3 == 0 else .10*(k % 2)), 'Pelo', n=10, jit=.09); e = P[-1]
        for d, L in ((V(sg*.9, .45, .15), .36), (V(sg*1.0, .02, .45), .40), (V(sg*.75, -.35, .60), .36), (V(sg*.25, .25, 1.0), .28)): d = uni(d); a, b = e + d*L*.55 + Y*.02, e + d*L - Y*.07 + Z*.05; m.tubo([e - d*.05, a, b], [.066, .048, .010], lambda u, k, c, n: lz(D3_, D1_, n), 'Pelo', n=6, jit=.09); [hoja(m, a + d*t, uni(d + V(0, q, 0)), .17, .062, az.randrange(3), arriba=Y) for t, q in ((.02, .9), (.09, -.7))]
        for u, d, L in ((.30, V(.1, 1, -.3), .26), (.46, V(.3, .9, .4), .30), (.60, V(-.1, .8, -.7), .26), (.72, V(.2, 1, .1), .28), (.52, V(.1, -.9, .3), .20)):
            a = curva(cl, u); d = uni(d*V(sg, 1, 1)); b = a + d*L; m.tubo([a, a + d*L*.6 + X*.02, b], [.040, .028, .010], D2_, 'Pelo', n=5, jit=.08)
            for q in range(7): t = az.uniform(.45, 1.05); r = uni(d + V(az.uniform(-1.1, 1.1), az.uniform(-.5, .8), az.uniform(-1.1, 1.1))); hoja(m, a + d*L*t, r, az.uniform(.17, .25), .080, az.randrange(3), arriba=uni(r + Y))
        for u in (.34, .58, .80): a = curva(cl, u); bola(m, a + V(0, .15, .02), .034, lambda u, k, c, n: lz(S2, S0, n), 'Pelo', n=7)
    # el espíritu del río: un pez hecho de agua, con la cola aparte
    m.pieza('Pez', (0, 0, 0)); s_ = lambda z, a, b, y=0.: np.array([V(math.cos(t)*a, y + math.sin(t)*b, z) for t in np.linspace(0, 2*math.pi, 11)[:-1]]); m.loft([s_(.86, .03, .03, .02), s_(.76, .16, .15, .02), s_(.52, .27, .28, .02), s_(.18, .30, .33), s_(-.20, .23, .27), s_(-.52, .12, .17), s_(-.70, .06, .11)], lambda u, k, c, n: mz(lz(W2, W0, n, .55), C0, max(0, -n[1] - .35)), 'Pelo', jit=.05)
    for s in (1, -1): m.gema(V(s*.215, .10, .56), uni(V(s, .25, .35)), .060, .030, C0, 'Pelo', n=9, h2=.01); m.gema(V(s*.240, .112, .572), uni(V(s, .25, .35)), .032, .022, H4, 'Pelo', n=8, h2=.008); m.mechon(V(s*.24, -.06, .22), uni(V(s, -.35, -.55)), .46, .17, .020, W1, C0, arriba=Y, dobla=(0, .25, 0), quilla=.3, perfil=((0, .35), (.4, 1), (.8, .8), (1, .1)))
    m.mechon(V(0, .26, .20), uni(V(0, .8, -.75)), .50, .24, .022, W1, C0, arriba=X, dobla=(0, 0, -.35), quilla=.3, perfil=((0, .8), (.35, 1), (.75, .6), (1, .05)))
    [m.tubo([V(sg*.10, -.06, .80), V(sg*.26, -.13, .86), V(sg*.38, -.10, .66), V(sg*.46, -.02, .44)], [.020, .017, .013, .004], C0, 'Pelo', n=5) for sg in (1, -1)]                      # los bigotes
    for sg in (1, -1):
        for y, z, r in ((.12, .20, .075), (.02, -.02, .060), (.10, -.24, .052), (-.02, .36, .040)): x = .30*math.sqrt(max(0, 1 - (y/.33)**2))*(1 - max(0, -z - .1)*.75); n_ = uni(V(sg, y*1.2, 0)); m.gema(V(sg*x*.93, y, z), n_, r, .022, N0, 'Pelo', n=8, h2=.008)
        m.mechon(V(sg*.13, -.24, .02), uni(V(sg*.35, -.45, -1)), .62, .13, .018, W1, C0, arriba=X, dobla=(0, .20, 0), quilla=.3, perfil=((0, .35), (.4, 1), (.8, .8), (1, .06)))
    m.pieza('PezCola', V(0, 0, -.66)); [m.mechon(V(0, 0, -.62), uni(V(0, sy*.70, -1)), .84, .20, .022, W1, C0, arriba=X, dobla=(0, sy*.18, 0), quilla=.3, perfil=((0, .3), (.30, .85), (.65, 1), (.88, .6), (1, .05))) for sy in (1, -1)]; m.mechon(V(0, 0, -.62), -Z, .52, .13, .020, W2, C0, arriba=X, quilla=.3, perfil=((0, .4), (.4, 1), (.8, .7), (1, .06)))
    # la cresta de una ola: se enrosca hacia adelante, con la espuma en el filo
    m.pieza('Cresta', (0, 0, 0)); n = 15; pf = [(-.95, .0), (-.70, .45), (-.40, .92), (-.02, 1.28), (.38, 1.38), (.68, 1.20), (.74, .98), (.52, 1.04), (.28, .98), (.12, .70), (.16, .34), (.42, .0)]; sec = []
    for i in range(n): x = -1.6 + 3.2*i/(n - 1); k = (1 - .66*abs(x/1.6)**2.1)*az.uniform(.90, 1.08); sec.append(np.array([V(x + az.uniform(-.04, .04), y*k, z*(.5 + .5*k) - .62*(x/1.6)**2 + az.uniform(-.03, .03)) for z, y in pf]))
    m.loft(sec, lambda u, k, c, nn: mz(lz(W1, C0, nn, .4), C0, .45) if k in (4, 5, 6) else lz(W2, W0, nn, .60), 'Pelo', jit=.06); [bola(m, V(x, (1 - .6*abs(x/1.6)**2)*az.uniform(1.12, 1.42), .62*(1 - .6*abs(x/1.6)**2) - .6*(x/1.6)**2 + az.uniform(-.12, .12)), az.uniform(.05, .13), lambda u, k, c, nn: lz(W0, N0, nn), 'Pelo', n=6, jit=.05) for x in np.linspace(-1.4, 1.4, 22)]
    m.pieza('Nube', (0, 0, 0)); [bola(m, V(x, y, z), (r, r*.72, r), lambda u, k, c, nn: mz(rgb('#8fb4d6'), rgb('#f4fbff'), min(1, max(0, .5 + .55*nn[1]))), 'Pelo', n=9, jit=.06) for x, y, z, r in ((0, .06, 0, .62), (.56, -.02, .08, .44), (-.58, -.03, .02, .46), (.22, .02, .42, .42), (-.20, .0, -.42, .44), (.10, .34, -.02, .42), (-.95, -.10, .06, .28), (.96, -.10, -.02, .27))]
    m.pieza('NubeN', (0, 0, 0)); [bola(m, V(x, y, z), (r, r*.72, r), lambda u, k, c, nn: mz(rgb('#26344c'), rgb('#8fa6c6'), min(1, max(0, .42 + .60*nn[1]))), 'Pelo', n=9, jit=.07) for x, y, z, r in ((0, .06, 0, .62), (.56, -.02, .08, .44), (-.58, -.03, .02, .46), (.22, .02, .42, .42), (-.20, .0, -.42, .44), (.10, .34, -.02, .42), (-.95, -.10, .06, .28), (.96, -.10, -.02, .27))]
    m.pieza('Gota', (0, 0, 0)); m.loft([np.array([V(math.cos(t)*r, y, math.sin(t)*r) for t in np.linspace(0, 2*math.pi, 8)[:-1]]) for y, r in ((-.10, .02), (-.075, .058), (-.02, .070), (.05, .040), (.13, .004))], lambda u, k, c, n: lz(W1, C0, n), 'Pelo', jit=.02)
def construir():
    m = Modelo('Efectos_Clases', 3); MC.materiales(m); m.material('Hoja', (0.62, 0.62, 0.62), rug=.75); berserker(m); chaman(m); return m
if __name__ == '__main__':
    m = construir(); escribir(m, os.path.abspath(SAL))
    if len(sys.argv) > 1:
        sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)))); import cv2, vista_rapida as VR
        from choques import Choques
        def foto(NN, g, dist, cy, al):
            q = Modelo('x', 3); q.mats = m.mats; [(q.pieza(n, m.piezas[n]['pivote']), q.piezas[n].update(caras=m.piezas[n]['caras'])) for n in NN]; ch = Choques.__new__(Choques); ch.m = q; ch.caras = {n: q.piezas[n]['caras'] for n in NN}; ch.B, ch.Q, ch.te = {}, {}, {}; ch.pv = {n: np.asarray(q.piezas[n]['pivote'], float) for n in NN}; ch.pa = {n: None for n in NN}; ch.vis = list(NN); D = VR.triangulos(ch); im = VR.pinta(ch, D, *ch.mundo({}), g, 14, tam=330, dist=dist, centro=cy, alto=al); cv2.putText(im, NN[0], (6, 18), 0, .5, (255, 255, 255), 1, cv2.LINE_AA); return im
        L = [foto((n,), 30, 6, c, a) for n, c, a in (('Cuernos', .1, 1.8), ('Astilla0', 0, .7), ('Tranca', 0, 1.3), ('Placa', 0, .9), ('Pata', 0, 1.2), ('Colmillos', 0, 1.2), ('Raiz0', .5, 1.7), ('Raiz1', .5, 1.7), ('Espina0', .5, 1.5), ('Hoja1', 0, .5), ('Flor', 0, .5), ('Semilla', .1, .6), ('Brote', .25, .9), ('Corteza0', 0, .8), ('Corteza1', 0, .8), ('Corteza2', 0, .8), ('BrazoD', .1, 2.6), ('BrazoI', .1, 2.6), ('Cresta', .7, 3.4), ('Nube', 0, 2.4), ('Gota', 0, .4))] + [foto(('Tronco', 'Copa', 'RamaD', 'RamaI'), 20, 8, 1.4, 3.4), foto(('Pez', 'PezCola'), 60, 6, 0, 2.2), foto(('Pez', 'PezCola'), 10, 6, 0, 2.2)]
        while len(L) % 7: L.append(np.zeros_like(L[0]))
        cv2.imwrite(sys.argv[1], np.vstack([np.hstack(L[i:i + 7]) for i in range(0, len(L), 7)]), [1, 90])
