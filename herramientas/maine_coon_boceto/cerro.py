"""cerro.py salida.glb : un cerro del Bosque de los Bigotes al anochecer, con Miraluna y la luna llena detrás. Escenario del póster del Maine Coon."""
import math, os, random, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from prismas import *
from raton_ladron import bola
X, Y, Z = V(1, 0, 0), V(0, 1, 0), V(0, 0, 1)
c = lambda *h: [rgb(q) for q in h]
PASTO = c('#7fd0a0', '#4aa883', '#2b7f6d', '#1c5a55', '#123c40'); TIERRA = c('#8a6a72', '#65495a', '#443048', '#2a1d33'); FLOR = c('#ffc4de', '#f38fc3', '#d2609f', '#9c3f86', '#642a66'); TRONCO_ = c('#7a5068', '#54344f', '#372039')
TORRE = c('#8f8bd0', '#6a66ae', '#4c4a8a', '#363567'); TECHO = c('#7a5ac0', '#563b95', '#3b2870'); PIEDRA = c('#a7a5c4', '#7c7aa0', '#56557c', '#383858')

def arbol(m, x, z, h, az, hojas=FLOR, lejos=0.0):
    niebla = rgb('#8a6fb8'); tn = lambda q: mz(q, niebla, lejos); g = az.uniform(-.25, .25); P = [V(x, -.3, z), V(x + g*.3, h*.25, z), V(x + g*.9, h*.48, z - .05), V(x + g*1.0, h*.66, z)]; m.tubo(P, [h*.075, h*.055, h*.042, h*.030], lambda u, k, cc, n: tn(TRONCO_[0] if n[2] > .3 else TRONCO_[1]), n=7, jit=.05)
    for sg in (1, -1): m.tubo([P[2], P[2] + V(sg*h*.14, h*.10, h*.03), P[2] + V(sg*h*.24, h*.23, h*.02)], [h*.028, h*.020, h*.012], tn(TRONCO_[1]), n=5)
    for i in range(30):
        t = i/30; a = i*2.4; r = h*(.30*math.sqrt(1 - (t - .35)**2)); p = P[3] + V(math.cos(a)*r*.95, h*(-.16 + .52*t), math.sin(a)*r*.72); s = h*az.uniform(.080, .130)*(1.08 - .35*t)
        bola(m, p, (s*1.15, s*.82, s), lambda u, k, cc, n: tn(mz(hojas[2], hojas[0], min(1, max(0, .30 + .60*n[1] + .30*(cc[1] - P[3][1])/h + az.uniform(-.07, .07))))), n=8, eje=uni(V(az.uniform(-.4, .4), 1, az.uniform(-.4, .4))), giro_=az.random(), jit=.06)
        if lejos < .1:
            for j in range(16): e = uni(V(az.uniform(-1, 1), az.uniform(-.5, 1), az.uniform(-.6, 1))); m.mechon(p + e*V(s*1.05, s*.75, s*.9), uni(e + V(.3, -.35, 0)), s*az.uniform(.45, .75), s*.17, s*.05, hojas[2], hojas[az.choice((0, 0, 1))], arriba=e, dobla=(0, -.4, 0), quilla=.6, perfil=((0, .4), (.4, 1), (.8, .7), (1, 0)))

def torre(m, x, z, h, r, az, techo=1.0):
    n = 8; q = lambda y, k: np.array([V(x + math.cos(t)*r*k, y, z + math.sin(t)*r*k) for t in (2*math.pi*(i + .5)/n for i in range(n))]); co = lambda u, k, cc, nn: mz(TORRE[3], TORRE[0], min(1, max(0, .30 + .35*nn[0] + .30*nn[2] + .25*cc[1]/h)))
    m.loft([q(-6, 1.12), q(h*.82, 1.0), q(h*.84, 1.22), q(h*.93, 1.24), q(h*.94, 1.05)], co, 'Lejos', jit=.03); m.loft([q(h*.93, 1.36), q(h*.93 + r*2.6*techo*.45, .72), q(h*.93 + r*2.6*techo, .02)], lambda u, k, cc, nn: mz(TECHO[2], TECHO[0], min(1, max(0, .35 + .5*nn[0] + .3*nn[1]))), 'Lejos', jit=.03)
    for i in range(int(h*2.6)):
        a = az.uniform(.15, .85)*math.pi; y = az.uniform(.12, .78)*h; d = V(math.cos(a), 0, math.sin(a)); p = V(x, y, z) + d*r*1.06; s = V(d[2], 0, -d[0]); w = r*.13; m.cara([p - s*w - Y*w*1.6, p + s*w - Y*w*1.6, p + s*w + Y*w*1.2, p + Y*w*2.2, p - s*w + Y*w*1.2], d, V(1, 1, 1), 'Luz')

def hacer(sal, petalos=True):
    m = Modelo('Cerro', 9); az = random.Random(9); m.material('Pelo', (.56, .56, .56), rug=.9); m.material('Lejos', (.40, .38, .52), emis=(.045, .035, .10), fuerza=1.0, rug=1.0); m.material('Luz', (.1, .08, .02), emis=(1.0, .62, .22), fuerza=1.5); m.material('Luna', (.05, .05, .05), emis=(1.0, .80, .52), fuerza=1.0); m.material('Crater', (.05, .05, .05), emis=(.90, .66, .42), fuerza=1.0); m.material('Estrella', (.05, .05, .05), emis=(.85, .88, 1.0), fuerza=1.1); m.material('Nube', (.30, .24, .36), emis=(.30, .13, .24), fuerza=1.0, rug=1.0)
    m.pieza('Piso', (0, 0, 0)); R = lambda a, r: r*(1 + .10*math.sin(a*3 + 1) + .07*math.sin(a*7)); n = 34
    alto = lambda x, z: .10*max(0, math.hypot(x, z) - 1.2)*math.sin(x*1.3 + 1)*math.cos(z*1.1) - .10*max(0, math.hypot(x, z) - 2.6)
    q = lambda r: np.array([V(R(a, r)*math.cos(a), alto(R(a, r)*math.cos(a), R(a, r)*math.sin(a)), R(a, r)*math.sin(a)) for a in (2*math.pi*i/n for i in range(n))]); rr = (.15, .5, .9, 1.3, 1.8, 2.4, 3.1, 3.9, 4.8)
    m.loft([q(r) for r in rr], lambda u, k, cc, nn: mz(PASTO[3], PASTO[1], min(1, max(0, .35 + az.uniform(-.25, .25)))) if (k*7 + int(u*31)) % 6 else TIERRA[1], tapas=(True, False), jit=.07); m.loft([q(4.8), q(4.9) - Y*.5, q(4.6) - Y*1.6, q(4.0) - Y*3.4], lambda u, k, cc, nn: TIERRA[1 + k % 3], tapas=(False, False), jit=.08)
    for i in range(1500):
        a, r = az.uniform(0, 2*math.pi), 4.7*math.sqrt(az.random()); x, z = r*math.cos(a), r*math.sin(a)
        if abs(x) < .46 and -.32 < z < .62: continue
        L = az.uniform(.07, .17)*(1 + .10*r); b = V(x, alto(x, z) - .01, z); m.mechon(b, uni(V(az.uniform(-.45, .45) + .18, 1, az.uniform(-.4, .4))), L, .017*az.uniform(.8, 1.4), .008, PASTO[3], PASTO[az.choice((0, 1, 1, 2))], arriba=(az.uniform(-1, 1), 0, 1), dobla=(.25, 0, .05), quilla=1, perfil=((0, .8), (.45, 1), (1, 0)))
    for i in range(46):                                                                                                # florcitas
        a, r = az.uniform(0, 2*math.pi), az.uniform(.75, 4.2); x, z = r*math.cos(a), r*math.sin(a); h = az.uniform(.09, .17); b = V(x, alto(x, z), z); t = b + V(.02, h, 0); m.tubo([b, t], [.005, .004], PASTO[2], n=4); co = (FLOR[0], C_ := rgb('#fff4d8'), rgb('#ffd670'))[i % 3]
        for k in range(5): e = 2*math.pi*k/5; m.mechon(t, uni(V(math.cos(e), .45, math.sin(e))), .034, .014, .004, co, co, quilla=1, perfil=((0, .3), (.6, 1), (1, .3)))
        m.gema(t + Y*.008, Y, .009, .006, rgb('#ffb347'), 'Pelo', n=5)
    for x, z, r in ((.92, .10, .24), (1.20, -.18, .16), (-1.05, -.42, .30), (-1.42, -.10, .17), (.30, -1.35, .22), (2.3, .5, .34), (-2.5, .6, .38)): bola(m, V(x, alto(x, z) + r*.25, z), (r*1.2, r*.72, r), lambda u, k, cc, nn: mz(PIEDRA[3], PIEDRA[0], min(1, max(0, .35 + .55*nn[1]))) if nn[1] < .80 else PASTO[1], n=9, eje=uni(V(az.uniform(-.3, .3), 1, az.uniform(-.3, .3))), giro_=az.random(), jit=.09)
    m.pieza('Peldano', (0, 0, 0)); bola(m, V(.300, .235*.25, .315), (.235*1.2, .235*.72, .235), lambda u, k, cc, nn: mz(PIEDRA[3], PIEDRA[0], min(1, max(0, .35 + .55*nn[1]))) if nn[1] < .80 else PASTO[1], n=9, eje=uni(V(.12, 1, -.10)), giro_=.4, jit=.09)      # donde apoya el pie: aparte, para poder sacarla
    m.pieza('Arboles', (0, 0, 0))
    for x, z, h in ((-3.55, -2.9, 4.7), (4.3, -3.4, 5.2), (-5.6, -6.2, 5.4), (6.2, -6.8, 5.6)): arbol(m, x, z, h, az)
    for x, z, h, l in ((-8.6, -11, 6.0, .22), (-5.6, -12.5, 5.2, .26), (8.8, -12, 6.2, .24), (5.8, -13.5, 5.0, .28), (-11.5, -15, 7.0, .36), (12.0, -16, 7.2, .36), (-19, -18, 6.0, .4)): m.pieza(f'A{x}', (0, 0, 0)); arbol(m, x, z, h, az, lejos=l)
    m.pieza('Miraluna', (0, 0, 0)); [torre(m, x, -46 + dz, h, r, az, t) for x, dz, h, r, t in ((-3.9, 2, 3.6, .62, 1.3), (-2.3, 0, 6.6, .70, 1.6), (-.6, 3, 4.6, .60, 1.4), (.9, 0, 3.0, .75, 1.1), (-17.6, 0, 4.0, .62, 1.4), (-15.6, 2, 6.0, .66, 1.5))]
    for x, z, w, h, t in ((-6, -52, 17, 1.9, .72), (4, -50, 12, 1.4, .60), (-20, -50, 14, 2.6, .66), (-1.5, -40, 9, .55, .42), (-14, -38, 10, 1.1, .46), (6, -34, 9, .9, .36), (-6, -28, 8, .35, .28), (-13, -24, 7, .9, .22), (3, -22, 7, .30, .16)):                       # lomas, cada vez más azules
        bola(m, V(x, -.9, z), (w, h + .9, w*.4), lambda u, k, cc, nn, t=t: mz(mz(PASTO[3], PASTO[2], .5 + .5*nn[1]), rgb('#8a6fc0'), t), 'Lejos', n=16, jit=.05)
        for i in range(int(w*2.2)): xx = x + az.uniform(-.85, .85)*w; yy = (h + .9)*math.sqrt(max(0, 1 - ((xx - x)/w)**2)) - 1.0; s_ = az.uniform(.30, .60)*(1.0 if z < -36 else .8); bola(m, V(xx, yy + s_*.5, z + w*.1), (s_*.8, s_, s_*.8), lambda u, k, cc, nn, t=t: mz(mz(FLOR[3], FLOR[1], .5 + .5*nn[1]) if (int(xx*9)) % 3 else mz(PASTO[3], PASTO[1], .5 + .5*nn[1]), rgb('#8a6fc0'), t*.9), 'Lejos', n=7, jit=.06)
    m.pieza('Luna', (0, 0, 0)); L = V(0, 0, 0); q = lambda r, z=0.0, o=(0, 0): np.array([L + V(o[0] + r*math.cos(a), o[1] + r*math.sin(a), z) for a in (2*math.pi*i/48 for i in range(48))]); m.loft([q(9.4), q(9.3, .1), q(.1, .12)], V(1, 1, 1), 'Luna', (False, True), jit=.012, jit_p=0)
    for x, y, r in ((-3.4, 2.6, 1.7), (2.6, 4.6, 1.2), (4.4, -.8, 1.9), (-1.0, -4.2, 1.5), (-5.6, -2.0, 1.0), (1.2, 1.0, .8), (6.4, 3.2, .8), (-2.0, 6.6, .9)): m.loft([q(r, .16, (x, y)), q(r*.5, .17, (x, y))], V(1, 1, 1), 'Crater', (False, True), jit=.01, jit_p=0)
    m.pieza('Cielo', (0, 0, 0))
    for i in range(150): a = az.uniform(-.62, .62); e = az.uniform(.12, .72); d = V(math.sin(a)*math.cos(e), math.sin(e), -math.cos(a)*math.cos(e))*88; r = az.uniform(.07, .19); m.gema(d, uni(-d), r, r*.3, V(1, 1, 1), 'Estrella', n=4)
    for x, y, w in ((-22, 13, 11), (17, 18, 13), (-7, 23.5, 9), (26, 9.5, 12), (3, 10.0, 10)):
        for k in range(6): bola(m, V(x + (k - 2.5)*w*.20 + az.uniform(-.5, .5), y + az.uniform(-.25, .25), -56 - k*.3), (w*az.uniform(.13, .21), .40*az.uniform(.7, 1.3), .5), V(1, 1, 1), 'Nube', n=8)
    if petalos:
        m.pieza('Petalos', (0, 0, 0))
        for i in range(120):
            p = V(az.uniform(-2.9, 2.9), az.uniform(.15, 4.4), az.uniform(-2.6, 1.7))
            if abs(p[0]) < .75 and p[2] > -.9 and p[1] < 2.5: continue
            d = uni(V(az.uniform(-1, 1), az.uniform(-.7, .7), az.uniform(-1, 1))); m.mechon(p, d, az.uniform(.05, .09), .022, .005, FLOR[1], FLOR[0], arriba=(az.uniform(-1, 1), az.uniform(-1, 1), 1), dobla=(0, .4, 0), quilla=1, perfil=((0, .2), (.4, 1), (.8, .8), (1, .1)))
    m.pieza('Luciernagas', (0, 0, 0))
    for i in range(64):
        x, y, z = az.uniform(-2.6, 2.6), az.uniform(.10, 1.5)**1.2, az.uniform(-2.8, 1.3)
        if abs(x) < .80 and z > -.9: continue
        r = az.uniform(.008, .015); m.gema(V(x, y, z), Y, r, r, V(1, 1, 1), 'Luz', n=5); m.gema(V(x, y, z), -Y, r, r, V(1, 1, 1), 'Luz', n=5)
    m.hornear_luz(sin_piezas=[n for n in m.orden if n not in ('Piso',)], dirs=40, dist=.6, suelo=-9); print(m.escribir(sal))
if __name__ == '__main__': hacer(sys.argv[1])
