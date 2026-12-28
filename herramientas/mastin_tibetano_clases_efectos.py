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
    m.pieza('Tranca', (0, 0, 0)); m.caja(V(0, 0, 0), X, Y, Z, (.50, .105, .045), lambda u, k, c, n: lz(H4, H1, n), 'Metal', b=.25); [m.gema(V(x, 0, .046), Z, .036, .028, H0, 'Metal', n=6) for x in (-.40, -.13, .13, .40)]                  # una tranca de fierro, con sus clavos
    m.pieza('Placa', (0, 0, 0)); a_ = lambda y, r: np.array([V(math.sin(t)*r, y, math.cos(t)*r - .52) for t in np.linspace(-.62, .62, 6)] + [V(math.sin(t)*(r - .05), y, math.cos(t)*(r - .05) - .52) for t in np.linspace(.62, -.62, 6)]); m.loft([a_(-.26, .52), a_(-.22, .56), a_(.22, .56), a_(.26, .52)], lambda u, k, c, n: lz(H4, H0, n, .55), 'Metal', jit=.04)          # una chapa curva, de las que se ponen encima
    [m.gema(V(math.sin(t)*.56, y, math.cos(t)*.56 - .52), V(math.sin(t), 0, math.cos(t)), .030, .024, Q0, 'Metal', n=6) for t in (-.48, .48) for y in (-.15, .15)]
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
        m.pieza(f'Espina{i}', (0, 0, 0)); h, r = (1.10, .86, .66)[i], (.150, .130, .115)[i]; q = lambda t, k, f=0: np.array([V(math.cos(a)*r*k, -.12 + (h + .12)*t, math.sin(a)*r*k + .20*t*t) for a in (2*math.pi*(j + f)/6 for j in range(6))]); m.loft([q(0, 1.15), q(.25, 1.0, .3), q(.55, .66), q(.82, .32, .3), q(1.0, .02)], lambda u, k, c, n: mz(lz(V4, V1, n, .6), V0, max(0, (c[1]/h - .72)*2.6)), 'Pelo', jit=.07)
        for s, t in ((1, .22), (-1, .38), (1, .55)): hoja(m, V(s*r*.7, h*t, .04), uni(V(s, .55, .15)), .24*(1 - t*.4), .075, az.randrange(3), dobla=-Y*.25)
    # un roble joven, con cara de tener sueño: el tronco, la copa y los dos brazos aparte, para que pegue
    m.pieza('Tronco', (0, 0, 0)); an = lambda y, r, f=0, dz=0.: np.array([V(math.cos(t)*r*(1 + .10*math.sin(3*t + y*4)), y, math.sin(t)*r*(1 + .10*math.cos(2*t)) + dz) for t in (2*math.pi*(j + f)/9 for j in range(9))]); m.loft([an(-.10, .46), an(.10, .33, .3), an(.45, .25), an(.95, .235, .3), an(1.35, .27), an(1.62, .33, .3), an(1.72, .20)], lambda u, k, c, n: mz(lz(D3_, D0_, n, .55), D2_, .30*(k % 2)), 'Pelo', jit=.07)
    for a in range(6): t = 2*math.pi*a/6 + .3; d = V(math.cos(t), 0, math.sin(t)); m.tubo([d*.18 + Y*.22, d*.42 + Y*.06, d*.66 - Y*.06], [.10, .075, .02], D3_, 'Pelo', n=5, jit=.09)
    for s in (1, -1): m.gema(V(s*.098, 1.13, .232), uni(V(s*.25, .05, 1)), .058, .026, H4, 'Pelo', n=9, h2=.01); m.gema(V(s*.105, 1.148, .262), Z, .016, .008, N0, 'Pelo', n=6, h2=.002); m.tubo([V(s*.170, 1.215, .205), V(s*.100, 1.235, .245), V(s*.040, 1.205, .250)], [.020, .026, .018], D3_, 'Pelo', n=5)
    m.tubo([V(-.075, .985, .240), V(0, .960, .262), V(.075, .985, .240)], [.014, .018, .014], H4, 'Pelo', n=5); m.mechon(V(0, 1.08, .235), uni(V(.1, .15, 1)), .16, .040, .036, D2_, D1_, arriba=Y, quilla=.6, perfil=((0, 1), (.7, .8), (1, .5)))
    m.pieza('Copa', V(0, 1.62, 0))
    for x, y, z, r in ((0, 2.02, 0, .60), (.40, 1.86, .10, .40), (-.42, 1.90, .02, .42), (.10, 1.92, .40, .38), (-.08, 1.94, -.42, .40), (.05, 2.44, .02, .40)): bola(m, V(x, y, z), (r, r*.82, r), lambda u, k, c, n: lz(V3, V1, n, .60) if (k + int(c[1]*9)) % 5 else lz(V2, V0, n, .5), 'Pelo', n=9, jit=.10)
    for _ in range(26): t, p = az.uniform(0, 6.28), az.uniform(-.2, 1.2); d = uni(V(math.cos(t)*math.cos(p), math.sin(p), math.sin(t)*math.cos(p))); c = V(0, 2.05, 0) + d*V(.72, .66, .72); hoja(m, c, uni(d + V(az.uniform(-.5, .5), -.35, az.uniform(-.5, .5))), .24, .085, az.randrange(3), arriba=d)
    for _ in range(7): t = az.uniform(0, 6.28); bola(m, V(math.cos(t)*.62, az.uniform(1.72, 2.20), math.sin(t)*.62), .046, lambda u, k, c, n: lz(S2, S0, n), 'Pelo', n=7)
    for l, sg in (('D', 1), ('I', -1)):
        m.pieza('Rama' + l, V(sg*.22, 1.30, .02)); P = [V(sg*.18, 1.30, .02), V(sg*.46, 1.46, .06), V(sg*.72, 1.42, .14), V(sg*.94, 1.56, .20)]; m.tubo(P, [.095, .078, .066, .050], lambda u, k, c, n: lz(D3_, D1_, n), 'Pelo', n=6, jit=.08); e = P[-1]
        for d in (V(sg*.7, .5, .3), V(sg*.9, -.05, .2), V(sg*.5, .3, .9), V(sg*.2, .9, .0)): d = uni(d); m.tubo([e, e + d*.17], [.034, .010], D2_, 'Pelo', n=5); hoja(m, e + d*.15, uni(d + Y*.2), .20, .072, az.randrange(3))
        bola(m, P[1] + V(sg*.06, .15, 0), (.19, .15, .18), lambda u, k, c, n: lz(V3, V1, n), 'Pelo', n=8, jit=.10)
    for i in range(3): m.pieza(f'Hoja{i}', (0, 0, 0)); hoja(m, V(0, -.10, 0), Y, .24, .080, i, arriba=Z, dobla=(0, 0, .3))
    m.pieza('Flor', (0, 0, 0)); Q.edelweiss(m, V(0, 0, 0), Y, .17)
    m.pieza('Semilla', (0, 0, 0)); bola(m, V(0, 0, 0), (.055, .075, .055), lambda u, k, c, n: lz(D2_, Q0, n), 'Pelo', n=8, eje=Y); [m.mechon(V(0, .05, 0), uni(V(s*.75, 1, .1)), .26, .070, .012, V1, V0, arriba=Z, dobla=V(s*.25, 0, 0), quilla=.2, perfil=((0, .25), (.3, .8), (.65, 1), (.9, .6), (1, .1))) for s in (1, -1)]
    m.pieza('Brote', (0, 0, 0)); m.tubo([V(0, -.05, 0), V(.01, .16, .01), V(-.01, .34, .02)], [.030, .024, .014], V2, 'Pelo', n=6); [hoja(m, V(0, y, .01), uni(d), .24, .090, t, dobla=-Y*.25) for y, d, t in ((.32, V(.8, .9, .1), 2), (.32, V(-.8, .9, .1), 1), (.20, V(.2, .5, .9), 0), (.36, V(0, 1, -.1), 2))]
    for i in range(3):                                                                                                  # un pedazo de corteza, con su musgo
        m.pieza(f'Corteza{i}', (0, 0, 0)); h, a0 = (.34, .28, .24)[i], (.52, .60, .46)[i]; f = lambda y, r, k=1.: np.array([V(math.sin(t)*r, y + .035*math.sin(t*7 + i), math.cos(t)*r - .46) for t in np.linspace(-a0*k, a0*k, 7)] + [V(math.sin(t)*(r - .07), y, math.cos(t)*(r - .07) - .46) for t in np.linspace(a0*k, -a0*k, 7)]); m.loft([f(-h, .47, .6), f(-h*.8, .52), f(0, .535), f(h*.7, .52), f(h, .47, .55)], lambda u, k, c, n: mz(lz(D3_, D0_, n, .5), D3_, .55*(k % 3 == 0)), 'Pelo', jit=.09)
        for _ in range(3): t = az.uniform(-a0*.7, a0*.7); hoja(m, V(math.sin(t)*.53, h*az.uniform(.2, .8), math.cos(t)*.53 - .46), uni(V(math.sin(t), .9, math.cos(t))), .15, .055, az.randrange(3))
    # el espíritu del río: un pez hecho de agua, con la cola aparte
    m.pieza('Pez', (0, 0, 0)); s_ = lambda z, a, b, y=0.: np.array([V(math.cos(t)*a, y + math.sin(t)*b, z) for t in np.linspace(0, 2*math.pi, 11)[:-1]]); m.loft([s_(.86, .03, .03, .02), s_(.76, .16, .15, .02), s_(.52, .27, .28, .02), s_(.18, .30, .33), s_(-.20, .23, .27), s_(-.52, .12, .17), s_(-.70, .06, .11)], lambda u, k, c, n: mz(lz(W2, W0, n, .55), C0, max(0, -n[1] - .35)), 'Pelo', jit=.05)
    for s in (1, -1): m.gema(V(s*.215, .10, .56), uni(V(s, .25, .35)), .060, .030, C0, 'Pelo', n=9, h2=.01); m.gema(V(s*.240, .112, .572), uni(V(s, .25, .35)), .032, .022, H4, 'Pelo', n=8, h2=.008); m.mechon(V(s*.24, -.06, .22), uni(V(s, -.35, -.55)), .46, .17, .020, W1, C0, arriba=Y, dobla=(0, .25, 0), quilla=.3, perfil=((0, .35), (.4, 1), (.8, .8), (1, .1)))
    m.mechon(V(0, .26, .20), uni(V(0, .8, -.75)), .50, .24, .022, W1, C0, arriba=X, dobla=(0, 0, -.35), quilla=.3, perfil=((0, .8), (.35, 1), (.75, .6), (1, .05)))
    m.pieza('PezCola', V(0, 0, -.66)); [m.mechon(V(0, 0, -.62), uni(V(0, s*.62, -1)), .62, .18, .022, W1, C0, arriba=X, dobla=(0, s*.12, 0), quilla=.3, perfil=((0, .3), (.35, .85), (.7, 1), (1, .08))) for s in (1, -1)]
    # la cresta de una ola: se enrosca hacia adelante, con la espuma en el filo
    m.pieza('Cresta', (0, 0, 0)); n = 15; pf = [(-.95, .0), (-.70, .45), (-.40, .92), (-.02, 1.28), (.38, 1.38), (.68, 1.20), (.74, .98), (.52, 1.04), (.28, .98), (.12, .70), (.16, .34), (.42, .0)]; sec = []
    for i in range(n): x = -1.6 + 3.2*i/(n - 1); k = (1 - .66*abs(x/1.6)**2.1)*az.uniform(.90, 1.08); sec.append(np.array([V(x + az.uniform(-.04, .04), y*k, z*(.5 + .5*k) - .62*(x/1.6)**2 + az.uniform(-.03, .03)) for z, y in pf]))
    m.loft(sec, lambda u, k, c, nn: mz(lz(W1, C0, nn, .4), C0, .45) if k in (4, 5, 6) else lz(W2, W0, nn, .60), 'Pelo', jit=.06); [bola(m, V(x, (1 - .6*abs(x/1.6)**2)*az.uniform(1.12, 1.42), .62*(1 - .6*abs(x/1.6)**2) - .6*(x/1.6)**2 + az.uniform(-.12, .12)), az.uniform(.05, .13), lambda u, k, c, nn: lz(W0, N0, nn), 'Pelo', n=6, jit=.05) for x in np.linspace(-1.4, 1.4, 22)]
    m.pieza('Nube', (0, 0, 0)); [bola(m, V(x, y, z), (r, r*.72, r), lambda u, k, c, nn: mz(rgb('#8fb4d6'), rgb('#f4fbff'), min(1, max(0, .5 + .55*nn[1]))), 'Pelo', n=9, jit=.06) for x, y, z, r in ((0, .06, 0, .62), (.56, -.02, .08, .44), (-.58, -.03, .02, .46), (.22, .02, .42, .42), (-.20, .0, -.42, .44), (.10, .34, -.02, .42), (-.95, -.10, .06, .28), (.96, -.10, -.02, .27))]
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
        L = [foto((n,), 30, 6, c, a) for n, c, a in (('Cuernos', .1, 1.8), ('Astilla0', 0, .7), ('Tranca', 0, 1.3), ('Placa', 0, .9), ('Pata', 0, 1.2), ('Colmillos', 0, 1.2), ('Raiz0', .5, 1.7), ('Raiz1', .5, 1.7), ('Espina0', .5, 1.5), ('Hoja1', 0, .5), ('Flor', 0, .5), ('Semilla', .1, .6), ('Brote', .25, .9), ('Corteza0', 0, 1.0), ('Cresta', .7, 3.4), ('Nube', 0, 2.4), ('Gota', 0, .4))] + [foto(('Tronco', 'Copa', 'RamaD', 'RamaI'), 20, 8, 1.4, 3.4), foto(('Pez', 'PezCola'), 60, 6, 0, 2.2), foto(('Pez', 'PezCola'), 10, 6, 0, 2.2)]
        while len(L) % 7: L.append(np.zeros_like(L[0]))
        cv2.imwrite(sys.argv[1], np.vstack([np.hstack(L[i:i + 7]) for i in range(0, len(L), 7)]), [1, 90])
