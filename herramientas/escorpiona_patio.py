"""El escenario del video: el patio de armas de la Fortaleza del Huargo, desde que Doña Ponzoña se mudó con los niños. Está oscureciendo.
Todo lo peligroso quedó «a prueba de niños»: las lanzas con corcho, las almenas con almohadones, la puerta con una rejita de bebé y las gárgolas del
Huargo con gorrito tejido (una, además, con chupete). Al fondo cuelga la ropa: el chaleco de ocho mangas y los calcetines de a ocho.

patio(ruta) arma el patio; ropa(ruta), lo que cuelga del cordel y los faroles (piezas sueltas, para que se mezan y salten con los temblores);
adarve(ruta), un pasillo largo sobre la muralla para las marchas; cielo(noche) devuelve los triángulos pintados del fondo.
Todo va un tono más apagado que ella. Uso: python3 escorpiona_patio.py <carpeta>
"""
import math, os, sys
import numpy as np
from prismas import *
from raton_ladron import bola
from raton_ladron import aro as _aro
def aro(m, c, e, r, w, col, mat='Oro', **k): _aro(m, c, e, r, w, col, mat, **k)
X, Y, Z, TAU = V(1, 0, 0), V(0, 1, 0), V(0, 0, 1), 2*math.pi
F = .60; WHITE = V(1, 1, 1); CZ, R = .75, 6.1          # centro y radio del patio
def c_(h, k=F): return rgb(h)*k
PIE = [c_(h, .56) for h in ('#7d7fae', '#6f719f', '#898bba', '#656793', '#7678a6')]; LOS = [c_(h, .52) for h in ('#8a7f9c', '#7d728f', '#958aa6', '#716784', '#847995')]; JUNTA = c_('#3a3350', .55); MA = [c_(h, .58) for h in ('#8a5a3c', '#6c432c', '#a06f4b')]; CO = [c_(h, .62) for h in ('#d9a066', '#b97f4c')]
LA = {n: c_(h, .60) for n, h in dict(rojo='#d2485a', teal='#2fb3a8', crema='#f0dfc2', most='#e3aa3c', azul='#4d7fc8', rosa='#e88aa0', uva='#7a4a8c', gris='#a9b1cc').items()}
def lim_(x, a=0.0, b=1.0): return min(b, max(a, x))
def pol(a, r, y=0.0, cz=CZ): return V(math.sin(a)*r, y, cz + math.cos(a)*r)
def materiales(m):
    m.gema = lambda p, nn_, r, h, col, mat='Pelo', **k: Modelo.gema(m, p, nn_, r, h, col, mat, **k)
    m.material('Pelo', (.5, .5, .5), rug=.95); m.material('Oro', (.5, .5, .5), met=.2, rug=.6); m.material('Farol', (.03, .02, .01), emis=(1.0, .56, .18), fuerza=.90); m.material('FarolB', (.03, .02, .01), emis=(1.0, .80, .42), fuerza=1.0)
def bloque(m, c, e, w, h, g, y0=0.0):
    """Muro de sillares: w de ancho (tangente), h de alto, g de grueso; mira hacia e."""
    e = uni(e); S = uni(np.cross(Y, e)); az = m.az; f = max(1, int(round(h/.27))); hh = h/f
    for i in range(f):
        n = max(1, int(round(w/.50))); cor = [-.5 + (j + (.5 if i % 2 else 0) + az.uniform(-.08, .08)*(0 < j < n))/n for j in range(n + 1)]; cor[0] = -.5; cor = sorted(min(.5, q) for q in cor); cor[-1] = .5
        for a, b in zip(cor[:-1], cor[1:]):
            if b - a > .02: m.caja(c + S*w*(a + b)/2 + Y*(y0 + hh*(i + .5)) + e*az.uniform(-.014, .014), S, Y, e, (w*(b - a)/2 - .004, hh/2 - .004, g/2), PIE[int(az.random()*4.99)]*az.uniform(.92, 1.06), b=.16)
def huargo(m, c, e, s=1.0, gorro='rojo', chupete=False):
    """Cabeza de lobo de piedra que mira hacia e, con su gorrito tejido."""
    e = uni(e); S = uni(np.cross(Y, e)); k = PIE; q = lambda x, y, z: c + (S*x + Y*y + e*z)*s
    m.loft([ovalo(q(0, y, z), S, Y, w*s, h*s, n=9, p=2.4) for z, y, w, h in ((-.30, .22, .20, .22), (-.08, .26, .27, .27), (.12, .28, .25, .23), (.26, .22, .15, .15), (.46, .17, .115, .11), (.58, .15, .08, .07))], lambda u, i, cc, n: k[(i*2) % 5]*(1.0 if n[1] > -.2 else .8), jit=.07); m.loft([ovalo(q(0, y, z), S, Y, w*s, h*s, n=7, p=2.4) for z, y, w, h in ((.16, .06, .13, .05), (.36, -.02, .10, .045), (.52, -.05, .065, .035))], k[3], jit=.07)
    for x in (1, -1):
        m.mechon(q(x*.17, .44, -.02), uni(Y*.7 + S*x*.55 - e*.15), .26*s, .085*s, .05*s, k[0], k[2], arriba=e); m.gema(q(x*.125, .33, .235), uni(e + S*x*.45 + Y*.1), .036*s, .012*s, c_('#2a2440'), n=7, h2=.004)
        for j in range(3): m.mechon(q(x*.24, .24 - .10*j, -.10 - .03*j), uni(S*x - Y*.5 - e*.35), .24*s, .08*s, .045*s, k[1], k[4], arriba=e)
        m.mechon(q(x*.055, .10, .50), -Y, .115*s, .020*s, .018*s, c_('#e8dcc0'), c_('#fff6e0'), arriba=e)
    m.gema(q(0, .205, .585), e, .045*s, .03*s, c_('#25243c'), n=6); g = LA[gorro]; o = q(0, .40, -.02); up = uni(Y - e*.10)
    m.loft([ovalo(o + up*y*s, S, uni(np.cross(S, up)), w*s, w*s*1.04, n=13, p=2) for y, w in ((.0, .262), (.045, .270), (.09, .262), (.17, .235), (.25, .165), (.30, .06))], lambda u, i, cc, n: LA['crema'] if u < .30 else (g if int(u*9) % 2 else g*.82), jit=.03); bola(m, o + up*.345*s, .075*s, LA['crema'], n=8, jit=.06)
    for x in (1, -1): m.tubo([o + S*x*.25*s, q(x*.24, .22, .10), q(x*.10, -.02, .20)], [.014*s]*3, LA['crema'], n=5)
    if chupete: p = q(0, .06, .60); m.gema(p, e, .085*s, .022*s, LA['rosa'], n=12, h2=.01); aro(m, p + e*.055*s - Y*.03*s, e, .055*s, .013*s, LA['crema'], 'Pelo', n=12, n2=5, arriba=Y); m.gema(p + e*.02*s, e, .030*s, .025*s, LA['crema'], n=7)
def farol(m, p, s=1.0):
    """Farolito redondo de papel con una luna calada."""
    m.loft([ovalo(p + Y*y*s, X, Z, r*s, r*s, n=10, p=2) for y, r in ((-.15, .07), (-.10, .125), (0, .155), (.10, .125), (.15, .07))], WHITE, 'Farol', jit=0, jit_p=0); [aro(m, p + Y*y*s, Y, r*s, .007*s, c_('#5a2a20'), n=10, n2=4, arriba=Z) for y, r in ((-.075, .140), (0, .157), (.075, .140))]; [m.loft([ovalo(p + Y*(y + d)*s, X, Z, .075*s, .075*s, n=8, p=2) for d in (-.02, .02)], c_('#3a2430'), jit=.02) for y in (-.16, .16)]; m.tubo([p - Y*.17*s, p - Y*.30*s], [.018*s, .004*s], LA['teal'], n=5)
def corcho(m, c, e, k=1.0): e = uni(e); S = uni(np.cross(e, X if abs(e[0]) < .9 else Z)); T = np.cross(e, S); m.loft([ovalo(c + e*z*k, S, T, r*k, r*k, n=9, p=2) for z, r in ((-.055, .040), (-.045, .046), (.05, .056), (.062, .050))], lambda u, i, q, n: CO[(i*3) % 2], jit=.05)
def lanza(m, a, b):
    """Una lanza... con el corcho puesto."""
    d = uni(b - a); m.tubo([a, b], [.030, .026], [MA[0], MA[2]], n=6, jit=.04); m.mechon(b, d, .30, .070, .020, c_('#9fa6c8'), c_('#d9def0'), mat='Oro', arriba=Z); corcho(m, b + d*.31, d, 1.35); m.tubo([b + V(math.sin(w), 0, math.cos(w))*.035 for w in np.linspace(0, TAU, 8)], [.014]*8, LA['rojo'], n=4)
def almohadon(m, c, e, S, w, h, col):
    e, S = uni(e), uni(S); T = np.cross(e, S); m.loft([ovalo(c + e*z, S, T, w*q, h*q, n=14, p=3.4) for z, q in ((-.075, .55), (-.05, .92), (0, 1.0), (.05, .92), (.075, .55))], lambda u, k, q, n: col if (k//2) % 2 else col*.86, jit=.05)
    for x in (1, -1):
        for y in (1, -1): bola(m, c + S*x*w*.92 + T*y*h*.92, .030, LA['crema'], n=6)
def cubo(m, c, s, g, col, em):
    """Cubo de madera con un dibujo en cada cara."""
    d = V(math.sin(g), 0, math.cos(g)); S = uni(np.cross(Y, d)); m.caja(c + Y*s, S, Y, d, (s, s, s), MA[2]*1.08, b=.22)
    for e, a in ((d, S), (-d, -S), (S, -d), (-S, d)):
        o = c + Y*s + e*s*1.01
        if em == 0: [m.gema(o + a*x*s + Y*y*s, e, r*s, .006, col, n=9, h2=.003) for x, y, r in ((-.20, .14, .30), (.20, .14, .30))]; m.cara(np.array([o + a*-.44*s + Y*.06*s + e*.005, o + a*.44*s + Y*.06*s + e*.005, o - Y*.52*s + e*.005]) if Modelo._normal(np.array([o + a*-.44*s, o + a*.44*s, o - Y*.52*s])) @ e > 0 else np.array([o + a*-.44*s + Y*.06*s + e*.005, o - Y*.52*s + e*.005, o + a*.44*s + Y*.06*s + e*.005]), e, col, 'Pelo')
        elif em == 1: m.gema(o, e, .50*s, .006, col, n=14, h2=.003); m.gema(o + a*.22*s + Y*.10*s, e, .40*s, .010, MA[2]*1.08, n=12, h2=.003)
        else: [m.gema(o + a*x*s + Y*y*s, e, .20*s, .006, col, n=8, h2=.003) for x, y in ((0, .32), (.30, -.02), (-.30, -.02), (0, -.30), (0, 0))]
def mecedora(m, c, g, s=1.0):
    """El caballito mecedor... que acá es un huargo."""
    e = V(math.sin(g), 0, math.cos(g)); S = uni(np.cross(Y, e)); q = lambda x, y, z: c + (S*x + Y*y + e*z)*s
    for x in (1, -1): m.tubo([q(x*.26, .26 - .0, -.72), q(x*.26, .09, -.42), q(x*.26, .035, 0), q(x*.26, .09, .42), q(x*.26, .26, .72)], [.030*s, .036*s, .040*s, .036*s, .030*s], LA['rojo'], n=6, arriba=Y, aplana=.6); [m.tubo([q(x*.26, .06, z), q(x*.15, .52, z*.75)], [.045*s, .055*s], MA[0], n=6) for z in (-.34, .34)]
    [m.tubo([q(-.26, .10, z), q(.26, .10, z)], [.024*s]*2, MA[1], n=6) for z in (-.36, .36)]; m.loft([ovalo(q(0, y, z), S, Y, w*s, h*s, n=11, p=2.2) for z, y, w, h in ((-.46, .62, .10, .11), (-.36, .62, .20, .20), (0, .60, .22, .21), (.32, .64, .22, .23), (.46, .70, .16, .17))], lambda u, k, cc, n: LA['gris']*(.95 if k % 2 else .84), jit=.05); m.loft([ovalo(q(0, .60, z), S, Y, .235*s, .225*s, n=12, p=2.2) for z in (-.14, .12)], LA['teal'], jit=.03); m.mechon(q(0, .66, -.44), uni(-e + Y*.7), .34*s, .10*s, .09*s, LA['gris'], LA['crema'], arriba=Y)
    huargo(m, q(0, .66, .46), e, .80*s, 'azul'); m.tubo([q(-.24, .92, .42), q(.24, .92, .42)], [.022*s]*2, MA[2], n=6)

def pared(m, a0, a1, n, r=R, sin_=()):
    """La muralla del fondo, con almenas; unas cuantas llevan su almohadón."""
    for j in range(n):
        a = a0 + (a1 - a0)*(j + .5)/n; e = uni(-pol(a, 1.0, 0, 0)); S = uni(np.cross(Y, e)); w = (a1 - a0)/n*r; c = pol(a, r)
        if j in sin_: continue
        bloque(m, c, e, w + .01, 1.62, .40); m.caja(c + Y*1.66, S, Y, e, (w*.505, .045, .25), PIE[2], b=.3)
        if j % 2 == 0: bloque(m, c, e, w*.86, .54, .36, 1.70); m.caja(c + Y*2.28, S, Y, e, (w*.47, .045, .22), PIE[2], b=.3)
        if j % 4 == 2: almohadon(m, c + Y*2.04 + e*.27, e, S, w*.36, .20, LA[('rosa', 'most', 'teal', 'uva')[(j//4) % 4]]); m.tubo([c + Y*2.04 + e*.35 + S*x for x in np.linspace(-w*.44, w*.44, 5)], [.016]*5, LA['crema'], n=4)
CORDEL = (math.radians(172), math.radians(226), 4.95, 2.30)          # de dónde a dónde va el cordel de la ropa, radio y alto
def patio(ruta):
    m = Modelo('Patio', 31); materiales(m); az = m.az; m.pieza('Piso', (0, 0, 0)); an = [0, .55, 1.10, 1.68, 2.28, 2.90, 3.54, 4.20, 4.88, 5.55, R + .2]
    m.loft([np.array([pol(TAU*k/60, r, y) for k in range(60)]) for r, y in ((R + .3, -.5), (R + .3, -.004), (.01, .0010))], JUNTA, 'Pelo', jit=.05)
    for i in range(len(an) - 1):
        r0, r1 = an[i], an[i + 1]; n = 1 if i == 0 else max(6, int(round(TAU*(r0 + r1)/2/(.60 + .03*i)))); of = az.random()
        for j in range(n):
            a0, a1 = TAU*(j + of)/n, TAU*(j + 1 + of)/n; g = .012; k = LOS[int(az.random()*4.99)]*az.uniform(.93, 1.05); y = .0030 + .002*az.random()
            if i == 0: P = np.array([pol(TAU*u/14, r1 - g, y) for u in range(14)])
            else: da = g/((r0 + r1)/2); P = np.array([pol(a, r1 - g, y) for a in np.linspace(a0 + da, a1 - da, 3)] + [pol(a, r0 + g, y) for a in np.linspace(a1 - da, a0 + da, 3)])
            m.cara(P, Y, k, 'Pelo')
    # la alfombra de croché: vueltas de colores y el borde de ondas
    m.pieza('Alfombra', (0, 0, 0)); VU = [('most', .26), ('crema', .42), ('teal', .60), ('uva', .80), ('crema', .92), ('rojo', 1.10), ('uva', 1.26)]; r0 = 0.0
    for i, (col, r1) in enumerate(VU):
        n = 44
        for k in range(n):
            a0, a1 = TAU*k/n, TAU*(k + 1)/n; P = [V(math.sin(a)*r, .0062 + .0004*i, math.cos(a)*r) for a, r in ((a0, r0), (a0, r1), (a1, r1), (a1, r0))]; P = np.array(P if r0 else P[1:]); m.cara(P if Modelo._normal(P)[1] > 0 else P[::-1], Y, LA[col]*(.74 if k % 2 else .66), 'Pelo')
        r0 = r1
    for k in range(22): a = TAU*k/22; m.gema(V(math.sin(a)*1.28, .004, math.cos(a)*1.28), Y, .165, .0052, LA['crema']*.72, n=12, h2=.002)
    # la muralla, y en el medio la puerta de los lobos con la rejita de bebé
    m.pieza('Muro', (0, 0, 0)); A0, A1 = math.radians(38), math.radians(262); n = 25; pared(m, A0, A1, n, sin_=(12, 13)); ap = A0 + (A1 - A0)*13/n; e = uni(-pol(ap, 1, 0, 0)); S = uni(np.cross(Y, e)); c = pol(ap, R); q = lambda x, y, z=0.0: c + S*x + Y*y + e*z
    for s in (1, -1):          # los dos torreones de la puerta
        o = q(s*1.30, 0, .10); m.loft([ovalo(o + Y*y, S, e, r, r, n=12, p=2.2) for y, r in ((0, .56), (.12, .56), (.16, .50), (2.60, .46), (2.68, .56), (2.90, .56))], lambda u, k, cc, nn: PIE[(k*2 + int(u*13)) % 5], jit=.03); [m.caja(o + (S*math.sin(w) + e*math.cos(w))*.47 + Y*3.04, uni(S*math.cos(w) - e*math.sin(w)), Y, uni(S*math.sin(w) + e*math.cos(w)), (.115, .15, .08), PIE[k % 5], b=.2) for k in range(6) for w in [TAU*k/6]]
        huargo(m, o + Y*1.72 + e*.44, uni(e - S*s*.25), 1.0, 'rojo' if s > 0 else 'most', chupete=s < 0)
    AR = [(math.cos(w), math.sin(w)) for w in np.linspace(0, math.pi, 12)]
    for (x0, y0), (x1, y1) in zip(AR[:-1], AR[1:]): p = q((x0 + x1)/2*.94, 1.35 + (y0 + y1)/2*.94, .05); d = uni(S*(x0 + x1) + Y*(y0 + y1)); m.caja(p, uni(np.cross(d, e)), d, e, (.135, .15, .26), PIE[2]*1.06, b=.2)
    m.caja(q(0, 1.2, -.18), S, Y, e, (.86, 1.24, .06), MA[1]); [m.caja(q(-.74 + .247*k, 1.15, -.10), S, Y, e, (.112, 1.15, .03), MA[(k*2) % 3]*.94, b=.2) for k in range(7)]; [m.caja(q(0, y, -.05), S, Y, e, (.84, .055, .025), c_('#4a4866'), 'Oro') for y in (.55, 1.55)]; bloque(m, c, e, 1.9, .62, .40, 2.34); m.caja(c + Y*3.0, S, Y, e, (.98, .045, .25), PIE[2], b=.3)
    [aro(m, q(x, 1.05, .0), e, .09, .020, LA['most'], n=12, n2=5) for x in (-.14, .14)]
    for x in np.linspace(-.80, .80, 9): m.caja(q(x, .40, .42), S, Y, e, (.040, .36, .024), LA['crema'], b=.4)          # la reja de bebé
    [m.caja(q(0, y, .45), S, Y, e, (.90, .045, .022), LA['teal'], b=.4) for y in (.16, .66)]; m.gema(q(.62, .66, .475), e, .060, .03, LA['rojo'], n=9)
    m.pieza('Cosas', (0, 0, 0)); g0, g1, r, h = CORDEL
    for g in (g0, g1): p = pol(g, r); lanza(m, p - Y*.05, p + Y*(h + .12)); [m.gema(p + V(.12*math.sin(w), .02, .12*math.cos(w)), uni(V(math.sin(w), 1.5, math.cos(w))), .085, .07, PIE[k % 5], n=6, h2=.02, jit=.08) for k in range(6) for w in [TAU*k/6]]
    a, b = pol(g0, r, h), pol(g1, r, h); m.tubo([mz(a, b, u) - Y*.16*4*u*(1 - u) for u in np.linspace(0, 1, 15)], [.010]*15, LA['crema'], n=4)
    c = pol(math.radians(163), 4.95); [m.tubo([c + V(math.sin(w)*.24, 0, math.cos(w)*.24), c + V(math.sin(w)*.30, .34, math.cos(w)*.30)], [.02, .02], CO[k % 2], n=4) for k in range(12) for w in [TAU*k/12]]; [aro(m, c + Y*y, Y, rr, .026, CO[k % 2], 'Pelo', n=16, n2=5, arriba=Z) for k, (y, rr) in enumerate(((.03, .25), (.12, .265), (.21, .28), (.30, .295), (.36, .305)))]; [bola(m, c + V(x, .38, z), (.14, .09, .12), LA[k_], n=8, jit=.08) for x, z, k_ in ((-.10, .05, 'rojo'), (.12, .08, 'teal'), (.0, -.10, 'crema'))]          # el canasto de la ropa
    # la lancera, con todas las puntas encorchadas
    a = math.radians(128); c = pol(a, 5.35); e = uni(-pol(a, 1, 0, 0)); S = uni(np.cross(Y, e)); [m.caja(c + Y*y - e*.12, S, Y, e, (.62, .04, .05), MA[0]) for y in (.45, 1.15)]; [m.caja(c + S*x + Y*.62 - e*.16, S, Y, e, (.05, .62, .05), MA[1]) for x in (-.6, .6)]; [lanza(m, c + S*x + e*.12, c + S*(x*.96) + Y*1.62 - e*.05) for x in (-.42, -.14, .14, .42)]
    # la tabla donde los mide: siete rayitas, y Siete siempre la más baja
    a = math.radians(108); c = pol(a, 5.55); e = uni(-pol(a, 1, 0, 0)); S = uni(np.cross(Y, e)); m.caja(c + Y*.98, S, Y, e, (.40, .98, .05), MA[2], b=.12); m.caja(c + Y*2.0, S, Y, e, (.46, .06, .08), MA[0], b=.2); from escorpiona import cifra
    for k, (q_, y) in enumerate((('1', 1.66), ('2', 1.42), ('3', 1.26), ('5', 1.02), ('4', .86), ('6', .68), ('7', .30))): col = LA[('gris', 'uva', 'rojo', 'azul', 'rosa', 'teal', 'most')[k]]*1.12; m.caja(c + Y*y + e*.055 - S*.12, S, Y, e, (.20, .016, .008), col, b=.2); cifra(m, q_, c + Y*(y + .01) + e*.060 + S*.22, S, Y, .17, .018, col, 'Pelo')
    mecedora(m, pol(math.radians(90), 4.55), math.radians(-62), .98)
    for g, rr, s, gi, col, em in ((113, 4.35, .17, .3, 'rojo', 0), (118, 4.42, .17, .9, 'azul', 1), (115.4, 4.40, .15, .5, 'teal', 2), (76, 4.2, .16, 1.2, 'most', 1), (236, 4.5, .17, .4, 'rosa', 0), (240, 4.75, .16, 1.0, 'teal', 2)): cubo(m, pol(math.radians(g), rr, .34 if em == 2 and g == 115.4 else 0), s, gi, LA[col], em)
    bola(m, pol(math.radians(143), 4.55, .20), .20, lambda u, k, q, n: LA[('rojo', 'crema', 'azul', 'crema')[(k//3) % 4]], n=12)          # la pelota
    c = pol(math.radians(240), 5.1); m.loft([ovalo(c + Y*y, X, Z, r, r, n=12, p=2) for y, r in ((0, .05), (.10, .22), (.26, .30), (.36, .31))], lambda u, k, q, n: c_('#8a90b4')*(.9 if k % 2 else 1), 'Oro', jit=.03); bola(m, c + Y*.36, (.27, .06, .27), c_('#5a4038'), n=10); [(lambda w, L: (m.tubo([c + Y*.36 + V(math.sin(w), 0, math.cos(w))*.12, c + Y*(.36 + L) + V(math.sin(w), 0, math.cos(w))*.20], [.010, .010], c_('#4f8a52'), n=4), [m.gema(c + Y*(.36 + L) + V(math.sin(w), 0, math.cos(w))*.20 + V(math.sin(v)*.055, .01, math.cos(v)*.055), uni(V(math.sin(v), 1.4, math.cos(v))), .040, .012, LA['crema'], n=6) for v in np.linspace(0, TAU, 7)[:-1]], bola(m, c + Y*(.375 + L) + V(math.sin(w), 0, math.cos(w))*.20, .032, LA['most'], n=6)))(TAU*k/5 + .3, .22 + .10*(k % 3)) for k in range(5)]          # un casco de florero
    m.hornear_luz(dist=.6, minimo=.45, gama=.85, tinte=(.90, .92, 1.0), sin_piezas=['Alfombra'], sin_mats=('Farol', 'FarolB')); m.clip('Quieto', .1, lambda t: {'Piso': dict(t=V(0, 1e-5, 0))}); return m.escribir(ruta)

def patio2(ruta):
    """El otro lado de la muralla: solo para las tomas de espaldas (en las demás taparía la cámara)."""
    m = Modelo('Patio2', 35); materiales(m); m.pieza('Muro', (0, 0, 0)); pared(m, math.radians(262), math.radians(398), 15); [huargo(m, pol(math.radians(g), R - .16, 1.74), -pol(math.radians(g), 1, 0, 0), .95, k) for g, k in ((302, 'azul'), (346, 'uva'))]; [lanza(m, pol(math.radians(g), 5.5), pol(math.radians(g + 1), 5.75, 1.7)) for g in (318, 323, 328)]
    m.hornear_luz(dist=.6, minimo=.45, gama=.85, tinte=(.90, .92, 1.0)); m.clip('Quieto', .1, lambda t: {'Muro': dict(t=V(0, 1e-5, 0))}); return m.escribir(ruta)

def calcetin(m, p, S, e, col, col2, s=1.0): m.tubo([p, p - Y*.12*s, p - Y*.24*s, p - Y*.31*s + S*.03*s, p - Y*.33*s + S*.10*s, p - Y*.33*s + S*.17*s], [.058*s, .056*s, .058*s, .060*s, .056*s, .035*s], lambda u, k, c, n: col2 if u < .16 or u > .84 else (col if int(u*11) % 2 else col*.84), n=8, arriba=e, aplana=.72, jit=.03); m.caja(p + Y*.015, S, Y, e, (.014, .05, .020), MA[2], b=.3)
def chaleco(m, p, S, e, pares, s, C):
    """Un chaleco tejido a rayas con los pares de mangas que hagan falta."""
    L = .26*pares*s + .16*s; m.loft([ovalo(p - Y*y, S, e, w*s, .075*s, n=14, p=2.6) for y, w in ((-.02, .10), (.03, .17), (.09, .27), (L*.55, .29), (L*.95, .30), (L, .28))], lambda u, k, c, n: C[int(u*2.2*pares + .5) % len(C)], jit=.04)
    for i in range(pares):
        for x in (1, -1): y = .11*s + .25*s*i; a = p - Y*y + S*x*.24*s; m.tubo([a, a + S*x*.17*s - Y*.05*s, a + S*x*.30*s - Y*.20*s, a + S*x*.33*s - Y*.36*s], [.075*s, .070*s, .064*s, .060*s], lambda u, k, c, n, i=i: C[(int(u*4.4) + i) % len(C)], n=8, arriba=e, aplana=.8, jit=.04)
    [m.caja(p + Y*.03*s + S*x, S, Y, e, (.016, .055, .022), MA[2], b=.3) for x in (-.08*s, .08*s)]
N_ROPA = 0; FAROL_G = [(104, 4.9, 2.62), (120, 5.0, 2.40), (136, 5.0, 2.62), (152, 5.05, 2.95), (168, 5.0, 2.62)]          # faroles: azimut, radio y alto
def ropa(ruta):
    m = Modelo('Ropa', 33); materiales(m); g0, g1, r, h = CORDEL; a, b = pol(g0, r, h), pol(g1, r, h); S = uni(b - a); e = uni(np.cross(S, Y)); e = e if e @ (V(0, 0, CZ) - (a + b)/2) > 0 else -e; w = float(np.linalg.norm(b - a)); en = lambda u: mz(a, b, u) - Y*.16*4*u*(1 - u); k = 0
    def cosa(u, f): nonlocal k; m.pieza(f'Ropa{k}', en(u)); f(en(u) - Y*.03); k += 1
    P8 = [('rojo', 'crema'), ('teal', 'rojo'), ('most', 'uva'), ('azul', 'crema')]
    for i in range(4): cosa(.055 + .062*i, lambda p, i=i: calcetin(m, p, S, e, LA[P8[i][0]], LA[P8[i][1]], .95))
    cosa(.46, lambda p: chaleco(m, p, S, e, 4, 1.12, [LA['rojo'], LA['crema'], LA['teal'], LA['crema']]))
    for i in range(4): cosa(.675 + .058*i, lambda p, i=i: calcetin(m, p, S, e, LA[P8[3 - i][0]], LA[P8[3 - i][1]], .95))
    cosa(.93, lambda p: chaleco(m, p, S, e, 1, .52, [LA['most'], LA['crema']]))
    P = [pol(math.radians(g), rr, y) for g, rr, y in FAROL_G]; m.pieza('Cable', (0, 0, 0)); PT = [pol(math.radians(92), 5.6, 2.35)] + [p + Y*.24 for p in P] + [pol(g0, r, h + .10)]
    for p, q in zip(PT[:-1], PT[1:]): m.tubo([mz(p, q, u) - Y*.10*4*u*(1 - u) for u in np.linspace(0, 1, 9)], [.009]*9, c_('#4a3530'), n=4)
    for i, p in enumerate(P): m.pieza(f'Farol{i}', p + Y*.24); farol(m, p, 1.05); m.tubo([p + Y*.16, p + Y*.24], [.008, .008], c_('#4a3530'), n=4)
    m.hornear_luz(dist=.4, minimo=.5, gama=.9, tinte=(.92, .92, 1.0), sin_mats=('Farol', 'FarolB')); m.clip('Quieto', .1, lambda t: {'Ropa0': dict(t=V(0, 1e-5, 0))}); return m.escribir(ruta)

def adarve(ruta):
    """El camino de la muralla (de z = -11 a 11) para las marchas: las almenas van del lado +x."""
    m = Modelo('Adarve', 37); materiales(m); az = m.az; m.pieza('Piso', (0, 0, 0)); L = 11.0; q = lambda x0, x1, z0, z1, y: np.array([V(x0, y, z0), V(x0, y, z1), V(x1, y, z1), V(x1, y, z0)]); m.cara(q(-3.4, 2.3, -L, L, .001), Y, JUNTA, 'Pelo'); z = -L
    while z < L:
        w = az.uniform(.52, .68); x = -3.4
        while x < 2.28: l = min(az.uniform(.55, .95), 2.3 - x); m.cara(q(x + .010, x + l - .010, z + .010, z + w - .010, .0035 + .002*az.random()), Y, LOS[int(az.random()*4.99)]*az.uniform(.93, 1.05), 'Pelo'); x += l
        z += w
    CI = [LA[k]*.72 for k in ('uva', 'crema', 'teal', 'crema', 'uva')]; xs = [-.74, -.52, -.40, .40, .52, .74]          # la alfombra larga, también de croché
    for i in range(5):
        for k in range(int(2*L/.25)): z0 = -L + .25*k; m.cara(q(xs[i], xs[i + 1], z0, z0 + .25, .0068), Y, CI[i]*(1.0 if k % 2 else .90), 'Pelo')
    m.pieza('Muro', (0, 0, 0)); n = 22; w = 2*L/n
    for j in range(n):
        c = V(2.42, 0, -L + w*(j + .5)); bloque(m, c, -X, w + .01, .62, .40); m.caja(c + Y*.66, Z, Y, -X, (w*.505, .045, .25), PIE[2], b=.3)
        if j % 2 == 0: bloque(m, c, -X, w*.86, .54, .36, .70); m.caja(c + Y*1.28, Z, Y, -X, (w*.47, .045, .22), PIE[2], b=.3)
        if j % 4 == 2: almohadon(m, c + Y*1.02 - X*.26, -X, Z, w*.36, .20, LA[('rosa', 'most', 'teal', 'uva')[(j//4) % 4]])
        if j % 4 == 0: huargo(m, c + Y*1.34, -X, .86, ('rojo', 'azul', 'most', 'teal', 'uva', 'rojo')[(j//4) % 6], chupete=(j//4) % 3 == 1)
        if j % 4 == 3: p = c + V(-.38, 0, 0); lanza(m, p, p + Y*1.75); farol(m, p + Y*1.42 - X*.24, .95); m.tubo([p + Y*1.64, p + Y*1.64 - X*.24, p + Y*1.60 - X*.24], [.012]*3, c_('#4a3530'), n=4)
        if j % 4 == 1: cubo(m, c - X*.55 + Z*.2, .15, .4*j, LA[('rojo', 'azul', 'teal')[(j//4) % 3]], (j//4) % 3)
    m.hornear_luz(dist=.6, minimo=.45, gama=.85, tinte=(.90, .92, 1.0), sin_mats=('Farol', 'FarolB')); m.clip('Quieto', .1, lambda t: {'Piso': dict(t=V(0, 1e-5, 0))}); return m.escribir(ruta)
FAROLES = {'patio': [pol(math.radians(g), rr, y) for g, rr, y in FAROL_G[1:4]], 'adarve': [V(1.8, 1.42, -L_) for L_ in (7.5, 3.5, -.5, -4.5)]}

# ------------------------------------------------------------------------------ el cielo, pintado: triángulos que brillan solos
LUNA = (133.0, 12.5, 3.0); SOL = (166.0, 2.0)          # azimut, altura (y radio), en grados
def _dir(a, e, r=60.0): a, e = math.radians(a), math.radians(e); return V(math.sin(a)*math.cos(e), math.sin(e), math.cos(a)*math.cos(e))*r
def lin(h, k=1.0): c = rgb(h)*k; return np.where(c <= .04045, c/12.92, ((c + .055)/1.055)**2.4)
def cielo(noche=0.0):
    """(T, C, E, M) para el estudio. noche: 0 = recién se fue el sol, 1 = noche cerrada (para que ella brille a la luz de la luna)."""
    az = np.random.default_rng(9); T, E = [], []; d_ = [(-30, '#2a2450'), (-9, '#463a72'), (-3, '#80568a'), (0, '#b5707c'), (2.5, '#b87486'), (5.5, '#8c5f94'), (9, '#62508e'), (14, '#46457f'), (24, '#30346c'), (90, '#1e2250')]; n_ = [(-30, '#0c0c22'), (-9, '#141434'), (-3, '#1f1d48'), (0, '#282452'), (3, '#23234e'), (8, '#1b1e48'), (15, '#141840'), (28, '#0f1232'), (90, '#090b24')]; w_ = (1 - noche)**2.6
    def grad(e): f = lambda K: np.array([np.interp(e, [q[0] for q in K], np.array([lin(q[1]) for q in K])[:, i]) for i in range(3)]); return f(d_)*w_ + f(n_)*(1 - w_)*1.2
    al = lambda c: c*w_ + float(np.mean(c))*np.array([.24, .27, .74])*.60*(1 - w_)
    def cara(P, c):
        for i in range(1, len(P) - 1): T.append([P[0], P[i], P[i + 1]]); E.append(c)
    el = [-30, -14, -8, -5, -3, -1.5, 0, 1.5, 3, 4.5, 6, 8, 10, 13, 17, 23, 32, 48, 80]
    for i in range(len(el) - 1):
        for j in range(72): a0, a1 = 5*j, 5*j + 5; m_ = (el[i] + el[i + 1])/2; g = math.exp(-((((a0 + 2.5) - SOL[0] + 180) % 360 - 180)/34)**2 - ((m_ - SOL[1])/8)**2); gl = math.exp(-((((a0 + 2.5) - LUNA[0] + 180) % 360 - 180)/16)**2 - ((m_ - LUNA[1])/9)**2); cara([_dir(a0, el[i]), _dir(a1, el[i]), _dir(a1, el[i + 1]), _dir(a0, el[i + 1])], grad(m_)*az.uniform(.96, 1.05) + lin('#ffb07a')*.13*g*w_ + lin('#9ad8ff')*.05*gl)
    for _ in range(330):
        a, e = az.uniform(30, 290), 7 + 36*az.random()**1.1; s = az.uniform(.05, .12)*(1 + 1.6*(az.random() < .08)); br = az.uniform(.35, 1.0)*(.30*lim_((e - 8)/14) + .70*noche); c = lin(('#fff4d8', '#dfe4ff', '#cdeaff')[int(az.random()*2.99)])*br + grad(e)*(1 - br)
        if math.hypot(a - LUNA[0], e - LUNA[1]) < LUNA[2] + 1.0: continue
        for q in (0, 90): cara([_dir(a + s*math.cos(math.radians(q + w))*l, e + s*math.sin(math.radians(q + w))*l, 58) for w, l in ((0, 1), (90, .20), (180, 1), (270, .20))], c)
    A, H, R_ = LUNA; q = lambda r, w, d=56.0, x=0.0, y=0.0: _dir(A + x + r*math.cos(w), H + y + r*math.sin(w), d)          # luna creciente, como la del móvil
    for r, k in ((R_*1.9, .05), (R_*1.4, .10)): cara([q(r, TAU*i/30, 57.4 - r*.02) for i in range(30)], grad(H)*(1 - k) + lin('#cfe6ff')*k)
    lu = np.linspace(-1.75, 1.75, 22) + math.pi*.90; out = [q(R_, w) for w in lu]; inn = [q(R_*.80, math.pi*.90 + (w - math.pi*.90)*1.12, 56, .95*math.cos(math.pi*-.10), .95*math.sin(math.pi*-.10)) for w in lu]; [cara([a, b, d, c], lin('#fff0cc')*.86) for a, b, c, d in zip(out[:-1], out[1:], inn[:-1], inn[1:])]
    def nube(a, e, w, h, c, d=54.0):
        up = [(a - w/2 + w*u, e + h*math.sin(math.pi*u)**.7*(.55 + .45*abs(math.sin(u*9 + a)))) for u in np.linspace(0, 1, 13)]; [cara([_dir(p[0], e - .12*h, d), _dir(p2[0], e - .12*h, d), _dir(*p2, d), _dir(*p, d)], al(c)) for p, p2 in zip(up[:-1], up[1:])]
    for a, e, w, h, c in ((158, 4.4, 13, 1.0, '#c27a84'), (178, 7.4, 12, .9, '#9c6890'), (148, 8.6, 9, .7, '#8a5f90'), (120, 6.4, 14, 1.2, '#7a5690'), (196, 5.0, 14, 1.2, '#9a6488'), (212, 10, 16, 1.5, '#5c4a88'), (100, 10, 15, 1.4, '#584884'), (76, 6, 14, 1.2, '#6c5088'), (236, 7, 15, 1.3, '#6c5088')): nube(a, e, w, h, lin(c))
    def monte(P, c, d): [cara([_dir(a0, -12, d), _dir(a1, -12, d), _dir(a1, e1, d), _dir(a0, e0, d)], al(c)*az.uniform(.93, 1.07)) for (a0, e0), (a1, e1) in zip(P[:-1], P[1:])]
    monte([(a, 1.6 + 2.2*math.sin(a*.17) + 1.1*math.sin(a*.53 + 1) + .3*az.random()) for a in np.arange(20, 300, 2.2)], lin('#57487e'), 52); monte([(a, .4 + 1.4*math.sin(a*.27 + 2) + .8*math.sin(a*.8) + .3*az.random()) for a in np.arange(20, 300, 1.8)], lin('#3f3768'), 49)
    def torreon(a, w, e, techo, c=lin('#322c5a')):          # las otras torres de la fortaleza, con luz en las ventanas
        c = al(c); cara([_dir(a - w, -14, 45), _dir(a + w, -14, 45), _dir(a + w, e, 45), _dir(a - w, e, 45)], c); cara([_dir(a - w*1.28, e - .55, 44.9), _dir(a + w*1.28, e - .55, 44.9), _dir(a + w*1.28, e, 44.9), _dir(a - w*1.28, e, 44.9)], c*1.25)
        if techo: cara([_dir(a - w*1.35, e, 44.8), _dir(a + w*1.35, e, 44.8), _dir(a, e + techo, 44.8)], c*.80); cara([_dir(a, e + techo, 44.7), _dir(a + .05, e + techo + 1.0, 44.7), _dir(a - .05, e + techo + 1.0, 44.7)], c); cara([_dir(a, e + techo + 1.0, 44.7), _dir(a + .9, e + techo + .78, 44.7), _dir(a, e + techo + .55, 44.7)], lin('#b0354a')*.6)
        else: [cara([_dir(a + w*(x - .20), e, 44.8), _dir(a + w*(x + .20), e, 44.8), _dir(a + w*(x + .20), e + .42, 44.8), _dir(a + w*(x - .20), e + .42, 44.8)], c*1.1) for x in (-1.0, -.35, .35, 1.0)]
        for x, y in ((-.25, 1.6), (.30, 3.0)): cara([_dir(a + w*(x - .16), e - y, 44.6), _dir(a + w*(x + .16), e - y, 44.6), _dir(a + w*(x + .16), e - y + .62, 44.6), _dir(a + w*x, e - y + .95, 44.6), _dir(a + w*(x - .16), e - y + .62, 44.6)], lin('#ffb347')*.80)
    for a in ((116, 1.8, 15.5, 5.0), (124, 1.2, 12.5, 0), (171, 1.9, 17.0, 5.4), (180, 1.3, 13.0, 0), (199, 1.6, 15.0, 4.6), (214, 1.4, 13.0, 0), (96, 1.5, 14.0, 4.4), (146, 1.0, 12.4, 3.2)): torreon(*a)
    T, E = np.array(T), np.array(E); n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); m_ = (n*T.mean(1)).sum(1) > 0; T[m_] = T[m_][:, ::-1]          # todas de cara al centro: si no, les cae la luz del borde
    return T, np.zeros((len(T), 3)), E, np.zeros(len(T))
if __name__ == '__main__':
    d = sys.argv[1] if len(sys.argv) > 1 else '/tmp/escorpiona_video'; os.makedirs(d, exist_ok=True); L = sys.argv[2:] or ['patio', 'patio2', 'ropa', 'adarve']; [print(n, globals()[n](f'{d}/{n}.glb')) for n in L]
