"""El escenario del video: la azotea de la torre más alta de la Fortaleza del Huargo, de noche.
Baldosas gastadas, almenas, cabezas de huargo de piedra, estandartes rotos y braseros; detrás, la luna gigante y el volcán que hay al norte del castillo.

torre(ruta) arma la azotea; muralla(ruta), un adarve largo para las marchas; cielo() devuelve los triángulos pintados del fondo (brillan solos, no reciben luz).
Todo va un tono más apagado que el Conde. Uso: python3 murcielago_torre.py <carpeta>
"""
import math, os, sys
import numpy as np
from prismas import *
from raton_ladron import bola, aro
X, Y, Z, TAU = V(1, 0, 0), V(0, 1, 0), V(0, 0, 1), 2*math.pi
F = .60
def c_(h, k=F): return rgb(h)*k
PIE = [c_(h, .52) for h in ('#686d9a', '#5b608d', '#747aa8', '#535783', '#626796')]; JUNTA = c_('#2c2c48', .6)
def pol(a, r, y=0.0, cz=0.0): return V(math.sin(a)*r, y, cz + math.cos(a)*r)
def materiales(m): m.material('Pelo', (.5, .5, .5), rug=.95); m.material('Oro', (.5, .5, .5), met=.2, rug=.6); m.material('Fuego', (.02, .01, .01), emis=(1.0, .30, .04), fuerza=.95); m.material('FuegoB', (.02, .02, .01), emis=(1.0, .66, .20), fuerza=1.05)
def llama(m, p, s=1.0, n=6):
    az = m.az
    for i in range(n): a = TAU*i/n; d = V(math.sin(a), 0, math.cos(a)); m.mechon(p + d*.075*s, uni(Y + d*.22), (.24 + .10*az.random())*s, .060*s, .045*s, WHITE, WHITE, arriba=d, dobla=-d*.05*s, mat='Fuego', perfil=((0, .6), (.3, 1), (.7, .5), (1, 0)))
    for i in range(3): a = TAU*(i + .4)/3; d = V(math.sin(a), 0, math.cos(a)); m.mechon(p + d*.03*s, Y, (.24 + .06*i)*s, .050*s, .040*s, WHITE, WHITE, arriba=d, mat='FuegoB', perfil=((0, .6), (.3, 1), (.7, .5), (1, 0)))
WHITE = V(1, 1, 1); BR = (78, 181, 213)
def brasero(m, c, s=1.0):
    h = (c_('#4a4866'), c_('#38364f'))
    for i in range(3): a = TAU*i/3 + .4; d = V(math.sin(a), 0, math.cos(a)); m.tubo([c + d*.24*s, c + d*.10*s + Y*.42*s, c + d*.20*s + Y*.74*s], [.026*s, .022*s, .024*s], h[0], 'Oro', n=5); m.mechon(c + d*.20*s + Y*.72*s, uni(Y + d*.5), .16*s, .03*s, .03*s, h[0], h[1], mat='Oro')
    m.loft([ovalo(c + Y*y*s, X, Z, r*s, r*s, n=10, p=2) for y, r in ((.62, .08), (.70, .20), (.82, .26), (.86, .25))], lambda u, k, q, n: h[k % 2], 'Oro', jit=.06); aro(m, c + Y*.86*s, Y, .255*s, .022*s, c_('#8a6a3a', .7), 'Oro', n=12, n2=4, arriba=Z); llama(m, c + Y*.84*s, s)
def huargo(m, c, e, s=1.0):
    """Cabeza de lobo de piedra que mira hacia e: gárgola de la fortaleza."""
    e = uni(e); S = uni(np.cross(Y, e)); k = PIE; q = lambda x, y, z: c + (S*x + Y*y + e*z)*s
    m.loft([ovalo(q(0, y, z), S, Y, w*s, h*s, n=9, p=2.4) for z, y, w, h in ((-.30, .22, .20, .22), (-.08, .26, .27, .27), (.12, .28, .25, .23), (.26, .22, .15, .15), (.46, .17, .115, .11), (.58, .15, .08, .07))], lambda u, i, cc, n: k[(i*2) % 5]*(1.0 if n[1] > -.2 else .8), jit=.07)
    m.loft([ovalo(q(0, y, z), S, Y, w*s, h*s, n=7, p=2.4) for z, y, w, h in ((.16, .06, .13, .05), (.36, -.02, .10, .045), (.52, -.05, .065, .035))], k[3], jit=.07)
    for x in (1, -1):
        m.mechon(q(x*.15, .44, -.06), uni(Y + S*x*.30 - e*.15), .30*s, .085*s, .05*s, k[0], k[2], arriba=e); m.gema(q(x*.125, .33, .235), uni(e + S*x*.45 + Y*.1), .036*s, .012*s, WHITE, 'Fuego', n=6, h2=.004)
        for j in range(3): m.mechon(q(x*.24, .24 - .10*j, -.10 - .03*j), uni(S*x - Y*.5 - e*.35), .24*s, .08*s, .045*s, k[1], k[4], arriba=e)
        m.mechon(q(x*.055, .10, .50), -Y, .115*s, .020*s, .018*s, c_('#d8d2c0', .7), c_('#fff6e0', .7), arriba=e); m.mechon(q(x*.045, -.035, .49), Y, .075*s, .016*s, .014*s, c_('#d8d2c0', .7), c_('#fff6e0', .7), arriba=e)
        m.caja(q(x*.11, .40, .20), uni(S + Y*x*-.35), Y, e, (.075*s, .022*s, .05*s), k[3])
    m.gema(q(0, .205, .585), e, .045*s, .03*s, c_('#25243c'), 'Pelo', n=6)
def bloque(m, c, e, w, h, g, y0=0.0):
    """Muro de sillares: w de ancho (tangente), h de alto, g de grueso; mira hacia e."""
    e = uni(e); S = uni(np.cross(Y, e)); az = m.az; f = max(1, int(round(h/.24))); hh = h/f
    for i in range(f):
        n = max(1, int(round(w/.46))); cor = [-.5 + (j + (.5 if i % 2 else 0) + az.uniform(-.08, .08)*(0 < j < n))/n for j in range(n + 1)]; cor[0] = -.5; cor = sorted(min(.5, q) for q in cor); cor[-1] = .5
        for a, b in zip(cor[:-1], cor[1:]):
            if b - a > .02: m.caja(c + S*w*(a + b)/2 + Y*(y0 + hh*(i + .5)) + e*az.uniform(-.012, .012), S, Y, e, (w*(b - a)/2 - .004, hh/2 - .004, g/2), PIE[int(az.random()*4.99)]*az.uniform(.92, 1.06), b=.16)
def almena(m, c, e, w=.74, tope=True): bloque(m, c, e, w, .72, .34); tope and m.caja(c + Y*.755, uni(np.cross(Y, uni(e))), Y, uni(e), (w/2 + .035, .040, .21), PIE[2], b=.3)
def estandarte(m, c, e, alto=2.5, col=('#7a2238', '#5a1830'), lado=1):
    """Asta con punta de lanza y un paño rojo rasgado con la garra del Huargo."""
    e = uni(e); S = uni(np.cross(Y, e)); m.tubo([c, c + Y*alto], [.034, .026], [c_('#5a4238'), c_('#3f2e2c')], n=6, jit=.05); m.mechon(c + Y*alto, Y, .24, .05, .02, c_('#a9a5c0'), c_('#e8e4f4'), mat='Oro'); m.tubo([c + Y*(alto - .16) - S*.06, c + Y*(alto - .10) + S*.92*lado], [.020, .018], c_('#4a3530'), n=5)
    C1, C2 = c_(col[0], .62), c_(col[1], .62); w, L = .74, 1.42; N = 7
    def p(u, v): return c + Y*(alto - .15 + .06*u - v*L*(1 - .30*abs(u - .45) - .10*math.sin(u*19))) + S*lado*(.08 + w*u*(1 - .10*v)) + e*(.05 + .09*math.sin(u*7 + v*3.6)*v + .10*v)
    for i in range(6):
        for j in range(N):
            u0, u1, v0, v1 = j/N, (j + 1)/N, i/6, (i + 1)/6
            if i == 5 and j in (1, 4): continue
            q = np.array([p(u0, v0), p(u1, v0), p(u1, v1), p(u0, v1)]); k = C1 if (i + j) % 2 else C2; k = c_('#b98a3c', .6) if i == 0 else k
            for s in (1, -1): qq = q if (Modelo._normal(q) @ e)*s > 0 else q[::-1]; m.cara(qq + e*s*.004, e*s, k*(1.0 if s > 0 else .8), 'Pelo')
    for k in range(3): a = p(.28 + .17*k, .30) + e*.030; b = p(.22 + .17*k, .66) + e*.045; m.tubo([a, (a + b)/2 + S*.02 + e*.012, b], [.010, .030, .004], c_('#d9b06a', .66), n=4)
def huesos(m, c, s=1.0):
    k = (c_('#d8cfba', .62), c_('#b3a88f', .62))
    for g, p in ((.3, V(0, .05, 0)), (1.5, V(.12, .05, .16)), (2.3, V(-.12, .11, .06))): d = V(math.sin(g), .06, math.cos(g)); a, b = c + (p - d*.17)*s, c + (p + d*.17)*s; m.tubo([a, b], [.024*s, .024*s], k[0], n=6); [bola(m, q + V(math.cos(g)*z, 0, -math.sin(g)*z)*.022*s, .032*s, k[1], n=6) for q in (a, b) for z in (1, -1)]
def seto(m, c, n=5):          # yuyos secos entre las piedras
    for i in range(n): a = m.az.uniform(0, TAU); m.mechon(c + V(math.sin(a)*.03, 0, math.cos(a)*.03), uni(V(math.sin(a)*.5, 1, math.cos(a)*.5)), m.az.uniform(.08, .17), .010, .008, c_('#5d6a4a'), c_('#93955a'))

def torre(ruta):
    m = Modelo('Torre', 31); materiales(m); az = m.az; CZ = .75; R = 5.6
    m.pieza('Piso', (0, 0, 0)); an = [0, .62, 1.18, 1.78, 2.42, 3.06, 3.72, 4.40, 5.06, R]
    m.loft([np.array([pol(TAU*k/60, r, y, CZ) for k in range(60)]) for r, y in ((R + .10, -.5), (R + .10, -.004), (.01, .0010))], JUNTA, 'Pelo', jit=.05)
    for i in range(len(an) - 1):
        r0, r1 = an[i], an[i + 1]; n = 1 if i == 0 else max(6, int(round(TAU*(r0 + r1)/2/(.62 + .03*i)))); of = az.random()
        for j in range(n):
            a0, a1 = TAU*(j + of)/n, TAU*(j + 1 + of)/n; g = .010; k = PIE[int(az.random()*4.99)]*az.uniform(.93, 1.05); y = .0035 + .002*az.random(); q = 14 if i == 0 else 3
            if i == 0: P = np.array([pol(TAU*u/14, r1 - g, y, CZ) for u in range(14)])
            else: da = g/((r0 + r1)/2); P = np.array([pol(a, r1 - g, y, CZ) for a in np.linspace(a0 + da, a1 - da, q)] + [pol(a, r0 + g, y, CZ) for a in np.linspace(a1 - da, a0 + da, q)])
            m.cara(P, Y, k, 'Pelo')
            if i and az.random() < .22: p = pol((a0 + a1)/2 + az.uniform(-.3, .3)*(a1 - a0), (r0 + r1)/2, y + .0008, CZ); d = az.uniform(0, TAU); m.cara(np.array([p + V(math.sin(d + w)*l, 0, math.cos(d + w)*l) for w, l in ((0, .20), (.12, .02), (3.1, .16), (3.3, .02))]), Y, k*.66, 'Pelo')          # grietas
    m.pieza('Muro', (0, 0, 0)); A0, A1 = math.radians(46), math.radians(236); n = 17; Rm = R - .16
    for j in range(n):
        a = A0 + (A1 - A0)*(j + .5)/n; e = -pol(a, 1.0); w = (A1 - A0)/n*Rm; c = pol(a, Rm, 0, CZ); roto = j == 12
        bloque(m, c, e, w + .01, .40, .34)
        if j % 2 == 0: bloque(m, c, e, w*.98, .20 if roto else .40, .34, .40); roto or m.caja(c + Y*.835, uni(np.cross(Y, e)), Y, e, (w*.53, .040, .21), PIE[2], b=.3)
        else: m.caja(c + Y*.415, uni(np.cross(Y, e)), Y, e, (w*.50, .022, .20), PIE[2], b=.3)
    for j, s in ((2, 1.0), (8, 1.0), (14, 1.0)): a = A0 + (A1 - A0)*(j + .5)/n; huargo(m, pol(a, Rm, .86, CZ), -pol(a, 1), .92*s)
    for g, l in ((92, 1), (186, -1), (224, 1)): a = math.radians(g); estandarte(m, pol(a, Rm - .30, 0, CZ), -pol(a, 1), 2.35, lado=l)
    m.pieza('Braseros', (0, 0, 0)); [brasero(m, pol(math.radians(g), 4.75, 0, CZ), 1.0) for g in BR]
    m.pieza('Cosas', (0, 0, 0)); huesos(m, pol(math.radians(214), 4.5, 0, CZ), 1.0); huesos(m, pol(math.radians(66), 4.4, 0, CZ), .8); [seto(m, pol(math.radians(g), Rm - .22, 0, CZ)) for g in range(50, 236, 9)]
    c = pol(math.radians(118), 4.65, 0, CZ)          # el campanario chico: candelabro caído y un baúl con telarañas, sus muebles
    e = -pol(math.radians(118), 1); S = uni(np.cross(Y, e)); m.caja(c + Y*.20, S, Y, e, (.36, .18, .22), c_('#5b3a34')); m.caja(c + Y*.42, S, Y, uni(e - Y*.2), (.37, .06, .23), c_('#6d4740')); [m.caja(c + Y*.24 + S*x, S, Y, e, (.026, .21, .235), c_('#8a7448', .62), 'Oro') for x in (-.26, .26)]; m.gema(c + Y*.32 + e*.235, e, .05, .02, c_('#c29a48', .7), 'Oro', n=7)
    c2 = c + Y*.49 + S*.12; m.tubo([c2, c2 + Y*.26], [.05, .014], c_('#b08a45', .7), 'Oro', n=7)
    for x in (-.13, 0, .13): p = c2 + Y*(.26 + .02*(x == 0)) + S*x; m.tubo([c2 + Y*.20, p - Y*.03 + S*x*.1, p], [.012, .012, .02], c_('#b08a45', .7), 'Oro', n=5); m.tubo([p, p + Y*.10], [.019, .018], c_('#efe4cc', .8), n=6); m.mechon(p + Y*.10, Y, .115, .030, .028, WHITE, WHITE, mat='FuegoB', perfil=((0, .5), (.35, 1), (1, 0)))
    m.hornear_luz(dist=.6, minimo=.45, gama=.85, tinte=(.90, .92, 1.0), sin_piezas=['Braseros'], sin_mats=('Fuego', 'FuegoB')); m.clip('Quieto', .1, lambda t: {'Piso': dict(t=V(0, 1e-5, 0))}); return m.escribir(ruta)

def muralla(ruta):
    """Un adarve largo (de z = -9 a 9) para que camine, corra y vuele: las almenas van del lado +x."""
    m = Modelo('Muralla', 37); materiales(m); az = m.az; m.pieza('Piso', (0, 0, 0)); L = 10.0; q = lambda x0, x1, z0, z1, y: np.array([V(x0, y, z0), V(x0, y, z1), V(x1, y, z1), V(x1, y, z0)]); m.cara(q(-3.2, 2.0, -L, L, .001), Y, JUNTA, 'Pelo'); z = -L
    while z < L:
        w = az.uniform(.52, .68); x = -3.2
        while x < 1.98: l = min(az.uniform(.55, .95), 2.0 - x); m.cara(q(x + .010, x + l - .010, z + .010, z + w - .010, .0035 + .002*az.random()), Y, PIE[int(az.random()*4.99)]*az.uniform(.93, 1.05), 'Pelo'); x += l
        z += w
    m.pieza('Muro', (0, 0, 0)); n = 24; w = 2*L/n
    for j in range(n):
        c = V(2.05, 0, -L + w*(j + .5)); bloque(m, c, -X, w + .01, .40, .34)
        if j % 2 == 0: bloque(m, c, -X, w*.98, .40, .34, .40); m.caja(c + Y*.835, Z, Y, -X, (w*.53, .040, .21), PIE[2], b=.3)
        else: m.caja(c + Y*.415, Z, Y, -X, (w*.50, .022, .20), PIE[2], b=.3)
        if j % 6 == 2: huargo(m, c + Y*.86, -X, .85)
        if j % 6 == 5: estandarte(m, c - X*.32, -X, 2.2, lado=1)
    m.pieza('Braseros', (0, 0, 0)); [brasero(m, V(1.45, 0, z), .9) for z in (-7.4, -3.6, .3, 4.2, 8.0)]; m.pieza('Cosas', (0, 0, 0)); [seto(m, V(1.80, 0, z + .13*math.sin(z*9))) for z in np.arange(-L, L, .8)]
    m.hornear_luz(dist=.6, minimo=.45, gama=.85, tinte=(.90, .92, 1.0), sin_piezas=['Braseros'], sin_mats=('Fuego', 'FuegoB')); m.clip('Quieto', .1, lambda t: {'Piso': dict(t=V(0, 1e-5, 0))}); return m.escribir(ruta)
BRASAS = {'torre': [pol(math.radians(g), 4.75, 1.05, .75) for g in BR], 'muralla': [V(1.45, .95, z) for z in (-7.4, -3.6, .3, 4.2, 8.0)]}

# ------------------------------------------------------------------------------ el cielo, pintado: triángulos que brillan solos
LUNA = (154.0, 5.2, 5.4)          # azimut, altura y radio, en grados
def _dir(a, e, r=60.0): a, e = math.radians(a), math.radians(e); return V(math.sin(a)*math.cos(e), math.sin(e), math.cos(a)*math.cos(e))*r
def lin(h, k=1.0): c = rgb(h)*k; return np.where(c <= .04045, c/12.92, ((c + .055)/1.055)**2.4)
def cielo(luna=1.0, tono=None):
    """(T, C, E, M) para el estudio. luna: cuánto brilla; tono: (color, cuánto) para teñir todo (eclipse rojo)."""
    az = np.random.default_rng(5); T, E = [], []; k1 = [(-30, '#0b0a18'), (-9, '#1a1430'), (-3, '#47284e'), (0, '#5a3158'), (3, '#4b2f62'), (8, '#352a5c'), (16, '#231f4a'), (30, '#151436'), (90, '#0c0c24')]
    def grad(e): x = [q[0] for q in k1]; c = np.array([lin(q[1]) for q in k1]); return np.array([np.interp(e, x, c[:, i]) for i in range(3)])
    def cara(P, c):
        for i in range(1, len(P) - 1): T.append([P[0], P[i], P[i + 1]]); E.append(c)
    el = [-30, -14, -8, -5, -3, -1.5, 0, 1.5, 3, 4.5, 6, 8, 10, 13, 17, 23, 32, 48, 80]
    for i in range(len(el) - 1):
        for j in range(72): a0, a1 = 5*j, 5*j + 5; m_ = (el[i] + el[i + 1])/2; g = math.exp(-((((a0 + 2.5) - LUNA[0] + 180) % 360 - 180)/26)**2 - ((m_ - LUNA[1])/11)**2); cara([_dir(a0, el[i]), _dir(a1, el[i]), _dir(a1, el[i + 1]), _dir(a0, el[i + 1])], grad(m_)*az.uniform(.96, 1.05) + lin('#c9a6d8')*.13*g*luna)
    for _ in range(420):          # estrellas de cuatro puntas
        a, e = az.uniform(40, 270), 2 + 34*az.random()**1.3; s = az.uniform(.05, .13)*(1 + 1.6*(az.random() < .08)); c = lin(('#fff4d8', '#dfe4ff', '#ffd9e4')[int(az.random()*2.99)])*az.uniform(.35, 1.0)
        if math.hypot((a - LUNA[0]), e - LUNA[1]) < LUNA[2] + 1.5: continue
        for q in (0, 90): cara([_dir(a + s*math.cos(math.radians(q + w))*l, e + s*math.sin(math.radians(q + w))*l, 58) for w, l in ((0, 1), (90, .20), (180, 1), (270, .20))], c)
    A, H, R = LUNA; q = lambda r, w, d=56.0, x=0.0, y=0.0: _dir(A + x + r*math.cos(w), H + y + r*math.sin(w), d); n = 40
    for r, k in ((R*1.42, .10), (R*1.20, .20)): cara([q(r, TAU*i/n, 57.5 - r*.01) for i in range(n)], grad(H)*(1 - k) + lin('#f3d9c0')*k*luna)
    L0, L1, L2 = (grad(H)*(1 - luna) + lin(h_)*k*luna for h_, k in (('#ffedc4', .80), ('#f7dca6', .76), ('#dcb985', .70)))
    cara([q(R, TAU*i/n) for i in range(n)], L0); lu = np.linspace(2.75, 6.05, 20); fi = [(q(R, w, 55.8), q(R*(1 - .30*math.sin(math.pi*(w - 2.75)/3.3)), w, 55.8)) for w in lu]; [cara([a0, a1, b1, b0], L2) for (a0, b0), (a1, b1) in zip(fi[:-1], fi[1:])]
    for x, y, r in ((-1.9, 1.3, 1.05), (.9, 2.4, .62), (1.9, -.4, .92), (-.6, -1.6, .75), (-3.1, -1.2, .55), (.4, .5, .42), (2.9, 1.9, .40), (-1.2, 3.6, .38), (1.1, -3.1, .58)): cara([q(r, TAU*i/11, 55.5, x, y) for i in range(11)], L2); cara([q(r*.80, TAU*i/11, 55.3, x + r*.10, y - r*.12) for i in range(11)], L1)
    def nube(a, e, w, h, c, d=54.0):
        up = [(a - w/2 + w*u, e + h*math.sin(math.pi*u)**.7*(.55 + .45*abs(math.sin(u*9 + a)))) for u in np.linspace(0, 1, 13)]; [cara([_dir(p[0], e - .12*h, d), _dir(p2[0], e - .12*h, d), _dir(*p2, d), _dir(*p, d)], c) for p, p2 in zip(up[:-1], up[1:])]
    nube(147.5, 2.4, 9.0, 1.1, lin('#5d4478')); nube(161.5, 6.6, 7.5, .9, lin('#6d5288')); nube(150.5, 8.4, 5.0, .6, lin('#7a5d92')); nube(128, 6.0, 12, 1.3, lin('#43366a')); nube(181, 4.8, 13, 1.4, lin('#4a3a70')); nube(205, 9.0, 14, 1.6, lin('#3a3064')); nube(104, 10, 13, 1.5, lin('#352d60')); nube(80, 5, 12, 1.2, lin('#43366a'))
    def monte(P, c, d): [cara([_dir(a0, -12, d), _dir(a1, -12, d), _dir(a1, e1, d), _dir(a0, e0, d)], c*az.uniform(.93, 1.07)) for (a0, e0), (a1, e1) in zip(P[:-1], P[1:])]
    monte([(a, -1.6 + 1.5*math.sin(a*.21) + .9*math.sin(a*.63 + 1) + .3*az.random()) for a in np.arange(20, 300, 2.2)], lin('#352c66'), 52)
    # el volcán: cono ancho con la boca encendida, hilos de lava y su humo
    va = 124.0; perfil = [(-15, -3.5), (-11.5, -1.4), (-8, 1.0), (-5, 3.6), (-3, 5.8), (-1.9, 7.1), (-.9, 6.5), (.5, 6.7), (1.7, 7.3), (3, 5.5), (5.4, 2.9), (8.6, .4), (12, -1.8), (16, -3.6)]
    for w, hh, x, y in ((3.4, 2.0, .2, 8.4), (4.6, 2.4, 1.6, 10.2), (6.2, 2.8, 3.8, 12.4), (8.0, 3.2, 6.6, 15.2)): cara([_dir(va + x + w/2*math.cos(z)*(1 + .10*math.sin(5*z)), y + hh/2*math.sin(z), 51.0 - y*.05) for z in np.linspace(0, TAU, 14)[:-1]], lin('#4a3050')*1.05 if y < 9 else lin('#3d2c52'))
    cara([_dir(va + 2.6*math.cos(z), 6.8 + 1.5*math.sin(z), 50.6) for z in np.linspace(0, TAU, 14)[:-1]], lin('#c4512f')*.62)
    P = [(va + a, e) for a, e in perfil]
    for (a0, e0), (a1, e1) in zip(P[:-1], P[1:]): cara([_dir(a0, -12, 50), _dir(a1, -12, 50), _dir(a1, e1, 50), _dir(a0, e0, 50)], lin('#2c1f4c')*(1.25 if a0 > va else .92)*az.uniform(.94, 1.06))
    cara([_dir(va - 1.9, 7.1, 49.9), _dir(va - .9, 6.5, 49.9), _dir(va + .5, 6.7, 49.9), _dir(va + 1.7, 7.3, 49.9), _dir(va + .5, 6.2, 49.9), _dir(va - .9, 6.05, 49.9)], lin('#ff9a3c')*.95)
    for x0, S_ in ((-.5, ((0, 0), (-.5, -1.4), (.1, -2.6), (-.9, -4.2), (-.6, -6.0), (-1.8, -8.6))), (.9, ((0, 0), (.6, -1.6), (.4, -2.9), (1.7, -4.8), (1.6, -6.6), (3.2, -9.0)))):
        for i in range(len(S_) - 1): (a, b), (c, d) = S_[i], S_[i + 1]; w = .24 - .02*i; cara([_dir(va + x0 + a - w, 6.4 + b, 49.8), _dir(va + x0 + a + w, 6.4 + b, 49.8), _dir(va + x0 + c + w*.85, 6.4 + d, 49.8), _dir(va + x0 + c - w*.85, 6.4 + d, 49.8)], lin('#ff6a24')*(.85 - .10*i))
    monte([(a, -3.0 + 1.0*math.sin(a*.33 + 2) + .7*math.sin(a*.9) + .3*az.random()) for a in np.arange(20, 300, 1.8)], lin('#1d1842'), 48)
    def torreon(a, w, e, techo, c=lin('#1a1640')):          # las otras torres de la fortaleza, con luz en las ventanas
        cara([_dir(a - w, -14, 45), _dir(a + w, -14, 45), _dir(a + w, e, 45), _dir(a - w, e, 45)], c); cara([_dir(a - w*1.28, e - .55, 44.9), _dir(a + w*1.28, e - .55, 44.9), _dir(a + w*1.28, e, 44.9), _dir(a - w*1.28, e, 44.9)], c*1.25)
        if techo: cara([_dir(a - w*1.35, e, 44.8), _dir(a + w*1.35, e, 44.8), _dir(a, e + techo, 44.8)], c*.86); cara([_dir(a, e + techo, 44.7), _dir(a + .05, e + techo + 1.0, 44.7), _dir(a - .05, e + techo + 1.0, 44.7)], c); cara([_dir(a, e + techo + 1.0, 44.7), _dir(a + .8, e + techo + .78, 44.7), _dir(a, e + techo + .55, 44.7)], lin('#7a2238')*.6)
        else: [cara([_dir(a + w*(x - .20), e, 44.8), _dir(a + w*(x + .20), e, 44.8), _dir(a + w*(x + .20), e + .42, 44.8), _dir(a + w*(x - .20), e + .42, 44.8)], c*1.1) for x in (-1.0, -.35, .35, 1.0)]
        for x, y in ((-.25, 1.6), (.30, 3.0)): cara([_dir(a + w*(x - .16), e - y, 44.6), _dir(a + w*(x + .16), e - y, 44.6), _dir(a + w*(x + .16), e - y + .62, 44.6), _dir(a + w*x, e - y + .95, 44.6), _dir(a + w*(x - .16), e - y + .62, 44.6)], lin('#ffb347')*.80)
    torreon(139, 1.05, 2.2, 2.6); torreon(169.5, 1.35, 3.4, 3.0); torreon(176.5, .95, .6, 0); torreon(192, 1.5, 2.6, 0); torreon(108, 1.3, 2.4, 2.8); torreon(212, 1.2, 3.6, 2.8); torreon(92, 1.0, 1.2, 0)
    T, E = np.array(T), np.array(E)
    n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); m_ = (n*T.mean(1)).sum(1) > 0; T[m_] = T[m_][:, ::-1]          # todas de cara al centro: si no, les cae la luz del borde
    if tono: E = E*(1 - tono[1]) + (E.mean(1, keepdims=True)*1.3*lin(tono[0]))*tono[1]
    return T, np.zeros((len(T), 3)), E, np.zeros(len(T))
if __name__ == '__main__':
    d = sys.argv[1] if len(sys.argv) > 1 else '/tmp/murcielago_video'; os.makedirs(d, exist_ok=True); print(torre(f'{d}/torre.glb')); print(muralla(f'{d}/muralla.glb'))
