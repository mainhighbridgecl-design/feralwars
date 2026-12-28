"""Los hechizos del segundo diseño: más grandes, con círculos en capas, el sello en el suelo y las marcas de tinta encendidas en la piel."""
import math, random
import numpy as np
import esfinge as G, esfinge2 as G2, esfinge_magia as M
from prismas import *
from raton_ladron import bola, aro
X, Y, Z, S, B = G.X, G.Y, G.Z, G.S, V(1, 1, 1)
TINTA = dict(fuego='Chispa', hielo='Hielo')
def espiral(m, f, r0, r1, vueltas, g0, mt, w=.012, K=60, c=None):
    """Un hilo de luz que sube girando alrededor de f(u)."""
    P = [f(u) + (X*math.cos(g0 + u*vueltas*2*math.pi) + Z*math.sin(g0 + u*vueltas*2*math.pi))*(r0 + (r1 - r0)*u) for u in np.linspace(0, 1, K)]; m.tubo(P, [.002 + w*math.sin(math.pi*i/(K - 1))**.8 for i in range(K)], B, mt, n=5, jit=0); return P
def sello(m, c, r, mt, giro=0.0): M.circulo(m, c, Y, r, mt, giro=giro, arriba=Z)
def efecto(m, E, cual):
    M.materiales(m); m.pieza('Magia', (0, 0, 0)); MD = E.mundo('ManoD', E.P['ManoD']); d, n, s = (E.W['ManoD'] @ q for q in G.EJES_MANO['D']); f = S.get('foco', MD); az = random.Random(5); pie = V(*(((E.pos['PieD'] + E.pos['PieI'])/2)*V(1, 0, 1)))
    if cual == 'fuego':
        p = MD + d*.13; va = uni(V(.25, .10, 1)); c = p + n*.44; M.circulo(m, p + n*.130, n, .30, giro=.3, arriba=Z); M.circulo(m, p + n*.200, n, .19, 'Chispa', giro=-.4, arriba=Z, signos=False); M.bola_fuego(m, c, .215, va, chispas=44)
        M.circulo(m, c, uni(n*.25 + va), .47, 'Escrito', giro=.8, arriba=n, signos=False)
        for i in range(4): P = [p + n*(.12 + .80*u) + (d*math.cos(i*1.57 + u*7) + s*math.sin(i*1.57 + u*7))*(.30 - .12*u) for u in np.linspace(0, 1, 34)]; m.tubo(P, [.003 + .012*math.sin(math.pi*k/33) for k in range(34)], B, ('Chispa', 'Fuego')[i % 2], n=5, jit=0)
        sello(m, pie + Y*.012, 1.02, 'Escrito', .2)
        for i in range(26): t = 2*math.pi*i/26 + az.uniform(-.1, .1); q = pie + (X*math.cos(t) + Z*math.sin(t))*az.uniform(.98, 1.10); M.lengua(m, q, uni(Y + (X*math.cos(t) + Z*math.sin(t))*az.uniform(-.2, .3)), az.uniform(.10, .30), az.uniform(.030, .055), ('Fuego', 'Chispa')[i % 2], Y*.4 + X*az.uniform(-.3, .3), uni(X*math.cos(t) + Z*math.sin(t)))
        for _ in range(46): t = az.uniform(0, 6.28); q = pie + (X*math.cos(t) + Z*math.sin(t))*az.uniform(.8, 1.25) + Y*az.uniform(.1, 2.6)**1.0; m.gema(q, Y, az.uniform(.006, .016), .018, B, az.choice(('Chispa', 'Sol', 'Fuego')), n=4)
    if cual == 'hielo':
        c = MD + d*.18 + V(-.06, .44, .14); M.circulo(m, MD + d*.24, uni(V(.10, 1, .35)), .32, 'Hielo', giro=.2, arriba=Z); M.circulo(m, MD + d*.34 + Y*.02, uni(V(.10, 1, .35)), .20, 'HieloLuz', giro=.9, arriba=Z, signos=False); eje = V(.52, -.22, .62); M.lanza_hielo(m, c + V(.02, .10, .05), eje, 1.12)
        M.circulo(m, c - uni(eje)*.10, uni(eje), .44, 'Hielo', giro=.5, signos=False)
        for k in range(3): P = [mz(f, MD + d*.2, u) + V(0, (.62 + .10*k)*math.sin(math.pi*u), -(.38 + .12*k)*math.sin(math.pi*u)) + V(math.cos(k*2 + u*9), math.sin(k*2 + u*9), 0)*.045 for u in np.linspace(.04, .96, 44)]; m.tubo(P, [.003 + .009*math.sin(math.pi*i/43) for i in range(44)], B, ('Hielo', 'HieloLuz')[k % 2], n=5, jit=0)
        sello(m, pie + Y*.012, .98, 'Hielo', .5)
        for i in range(18): t = 2*math.pi*i/18 + az.uniform(-.1, .1); e = X*math.cos(t) + Z*math.sin(t); L = az.uniform(.16, .46)*(1.15 if i % 3 == 0 else .75); dd = uni(Y + e*az.uniform(.15, .55)); M.cristal(m, pie + e*az.uniform(.98, 1.08) + dd*L*.30, dd, L, L*.17 + .012, sem=40 + i)
        for _ in range(26): t = az.uniform(0, 6.28); q = pie + (X*math.cos(t) + Z*math.sin(t))*az.uniform(.75, 1.25) + Y*az.uniform(.15, 2.7); M.copo(m, q, uni(V(az.uniform(-.5, .5), az.uniform(-.4, .4), 1)), az.uniform(.020, .050))
