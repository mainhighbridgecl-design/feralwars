"""El escenario del video: el ring de Tonelada, en la cumbre de los Picos del Aullido, cuando se está poniendo el sol.
Un ring de sumo de tierra apisonada con sus fardos de paja, banderas de los campeones, tambor, faroles de papel, pinos nevados, la cordillera y, abajo,
el mar de nubes. El público son monos de nieve: saltan en el asiento cada vez que él pisa fuerte.

cumbre(ruta) arma el ring; publico(ruta), los monos de nieve (piezas sueltas, para que salten); sendero(ruta), un camino largo para las marchas; cielo()
devuelve los triángulos pintados del fondo. Todo va un tono más apagado que él: es blanco, y blanco sobre nieve clara no se lee.
Uso: python3 oso_dohyo.py <carpeta>
"""
import math, os, sys
import numpy as np
from prismas import *
from raton_ladron import bola
from raton_ladron import aro as _aro
def aro(m, c, e, r, w, col, mat='Oro', **k): _aro(m, c, e, r, w, col, mat, **k)
X, Y, Z, TAU = V(1, 0, 0), V(0, 1, 0), V(0, 0, 1), 2*math.pi
F = .60; WHITE = V(1, 1, 1); CZ, RR, PL = .85, 3.45, 4.35          # centro del ring, radio, medio lado de la tarima
def c_(h, k=F): return rgb(h)*k
NI = [c_(h, .62) for h in ('#a9b8e6', '#9aaadb', '#b7c4ee', '#8d9dd0')]; TI = [c_(h, .60) for h in ('#c08a58', '#b57f50', '#c99562', '#aa7547')]; TI_O = c_('#7c5233', .60); RO = [c_(h, .55) for h in ('#7c83ab', '#6a7199', '#8d94bb', '#565d84')]; PA = [c_(h, .62) for h in ('#e2bd6e', '#caa152', '#f0d089')]; VE = [c_(h, .56) for h in ('#2f7a5c', '#235f4a', '#3c9270')]; MA = [c_(h, .58) for h in ('#7a4c34', '#5c3827', '#8f5c40')]
def pol(a, r, y=0.0, cz=CZ): return V(math.sin(a)*r, y, cz + math.cos(a)*r)
def materiales(m):
    m.gema = lambda p, nn_, r, h, col, mat='Pelo', **k: Modelo.gema(m, p, nn_, r, h, col, mat, **k)
    m.material('Pelo', (.5, .5, .5), rug=.95); m.material('Oro', (.5, .5, .5), met=.2, rug=.6); m.material('Farol', (.03, .02, .01), emis=(1.0, .50, .16), fuerza=.86); m.material('FarolB', (.03, .02, .01), emis=(1.0, .74, .34), fuerza=.95)
def pino(m, c, s=1.0, nieve=.55):
    az = m.az; m.tubo([c - Y*.1, c + Y*.55*s], [.085*s, .065*s], MA[1], n=7, jit=.06); n = 6; g0 = az.uniform(0, TAU)
    for i in range(n):
        u = i/(n - 1); y = (.40 + 1.85*u)*s; r = (.80*(1 - u) + .16)*s; k = 9 if i < 3 else 7
        for j in range(k):
            a = TAU*(j + .5*(i % 2))/k + g0; d = V(math.sin(a), 0, math.cos(a)); L = r*az.uniform(.88, 1.12); q = c + Y*(y + .30*s) + d*.05*s; col = VE[int(az.random()*2.99)]; m.mechon(q, uni(d - Y*.42), L, .20*s*(1.1 - .5*u), .055*s, col, VE[1], arriba=Y, dobla=-Y*.10*s, perfil=((0, .5), (.35, 1), (.75, .75), (1, .10)), jit=.05)
            if az.random() < nieve: m.mechon(q + Y*.045*s + d*.06*s, uni(d - Y*.40), L*.74, .15*s*(1.1 - .5*u), .045*s, NI[2], NI[0], arriba=Y, dobla=-Y*.08*s, perfil=((0, .5), (.35, 1), (.75, .7), (1, .12)), jit=.05)
    m.mechon(c + Y*2.45*s, Y, .42*s, .11*s, .10*s, NI[2], NI[2])
def roca(m, c, s=1.0, nieve=True):
    az = m.az; bola(m, c + Y*.16*s, (.42*s, .34*s, .36*s), lambda u, k, q, n: RO[(k + int(u*5)) % 4]*(1.0 if n[1] > -.2 else .8), n=8, jit=.13)
    if nieve: bola(m, c + Y*.33*s, (.33*s, .20*s, .28*s), lambda u, k, q, n: NI[(k*3) % 4], n=8, jit=.08)
def bandera(m, c, e, alto, col, em=0):
    """Las banderas altas de los campeones: paño angosto y largo, con un dibujo distinto cada una."""
    e = uni(e); S = uni(np.cross(Y, e)); m.tubo([c - Y*.4, c + Y*alto], [.045, .034], MA[0], n=6, jit=.04); m.tubo([c + Y*(alto - .10) - S*.05, c + Y*(alto - .10) + S*.74], [.022, .020], MA[1], n=5); bola(m, c + Y*(alto + .05), .07, c_('#e0a83a'), 'Oro', n=8); w, L = .62, alto - .75; N = 9
    C1, C2 = c_(col[0], .62), c_(col[1], .62)
    def p(u, v): return c + Y*(alto - .16 - v*L) + S*(.07 + w*u) + e*(.02 + .07*math.sin(v*7 + u*2)*v)
    for i in range(N):
        for j in range(3):
            q = np.array([p(j/3, i/N), p((j + 1)/3, i/N), p((j + 1)/3, (i + 1)/N), p(j/3, (i + 1)/N)]); k = C2 if i in (0, N - 1) else C1
            for s in (1, -1): qq = q if (Modelo._normal(q) @ e)*s > 0 else q[::-1]; m.cara(qq + e*s*.004, e*s, k*(1.0 if s > 0 else .8), 'Pelo')
    bl = c_('#f3ecda', .66); P = lambda x, y: p(x, y) + e*.022
    def disco_(x, y, r, col, mat='Pelo'): m.gema(P(x, y), e, r, .006, col, mat, n=14, h2=.004)
    for v0 in (.20, .50, .80)[:3]:
        if em == 0: [disco_(.5, v0, .19, bl), disco_(.5, v0 + .012, .10, C2)] + [disco_(.5 + x, v0 - .038 - .012*(abs(x) < .1), .045, C2) for x in (-.22, -.08, .08, .22)]          # zarpa
        elif em == 1: q = np.array([P(.12, v0 + .055), P(.88, v0 + .055), P(.5, v0 - .075)]); m.cara(q if Modelo._normal(q) @ e > 0 else q[::-1], e, bl, 'Pelo'); disco_(.72, v0 - .055, .065, C2)          # montaña y sol
        else: [m.tubo([P(.16, v0 - .03 + .035*k), P(.5, v0 - .055 + .035*k), P(.84, v0 - .03 + .035*k)], [.004, .022, .004], bl, n=4) for k in range(3)]          # tres trazos
def farol(m, p, s=1.0):
    m.loft([ovalo(p + Y*y*s, X, Z, r*s, r*s, n=10, p=2) for y, r in ((-.17, .07), (-.13, .12), (0, .155), (.13, .12), (.17, .07))], WHITE, 'Farol', jit=0, jit_p=0); [aro(m, p + Y*y*s, Y, r*s, .008*s, c_('#5a2a20'), n=10, n2=4, arriba=Z) for y, r in ((-.09, .140), (0, .158), (.09, .140))]; [m.loft([ovalo(p + Y*(y + d)*s, X, Z, .075*s, .075*s, n=8, p=2) for d in (-.02, .02)], c_('#3a2430'), jit=.02) for y in (-.18, .18)]; m.tubo([p - Y*.19*s, p - Y*.34*s], [.018*s, .004*s], c_('#c8453a'), n=5)
def tambor(m, c, e, s=1.0):
    """El tambor grande que marca los combates, en su caballete."""
    e = uni(e); S = uni(np.cross(Y, e)); o = c + Y*.98*s
    for x in (1, -1):
        for z in (1, -1): m.tubo([c + S*x*.52*s + e*z*.34*s - Y*.05, o + S*x*.30*s + e*z*.10*s - Y*.12*s], [.055*s, .050*s], MA[0], n=6, jit=.05)
        m.tubo([c + S*x*.46*s + Y*.26*s - e*.30*s, c + S*x*.46*s + Y*.26*s + e*.30*s], [.035*s, .035*s], MA[1], n=6)
    m.loft([ovalo(o + e*z*s, S, Y, r*s, r*s, n=18, p=2) for z, r in ((-.40, .46), (-.36, .50), (-.16, .58), (.16, .58), (.36, .50), (.40, .46))], lambda u, k, q, n: c_('#a83a30', .62)*(1.0 if k % 2 else .9), jit=.03)
    for z in (1, -1): m.gema(o + e*.402*s*z, e*z, .46*s, .008, c_('#ecdcb8', .66), n=20, h2=.004); [m.gema(o + e*z*.375*s + S*math.sin(a)*.495*s + Y*math.cos(a)*.495*s, uni(S*math.sin(a) + Y*math.cos(a)), .028*s, .018*s, c_('#e0a83a'), 'Oro', n=6) for a in np.linspace(0, TAU, 19)[:-1]]
    m.gema(o + e*.412*s - Y*.05*s, e, .15*s, .006, c_('#3a3560', .7), n=12, h2=.004); [m.gema(o + e*.412*s + S*x*s + Y*y*s, e, .058*s, .006, c_('#3a3560', .7), n=9, h2=.004) for x, y in ((-.19, .06), (-.07, .16), (.07, .16), (.19, .06))]

def suelo_nieve(m, r0, r1, cz=CZ, y=-.42, hueco=None):
    """La nieve pisada: parches grandes, cada uno con su tono, que bajan hacia el borde de la cumbre."""
    az = m.az; rs = [r0 + (r1 - r0)*u**1.25 for u in np.linspace(0, 1, 10)]
    G = []
    for i, r in enumerate(rs): n = 40; G.append([pol(TAU*(j + .5*(i % 2))/n, r*az.uniform(.985, 1.015), y - .0*i - .55*max(0, (i - 5)/4)**2*2.2 + az.uniform(-.05, .05), cz) for j in range(n)])
    for i in range(len(rs) - 1):
        n = 40
        for j in range(n):
            a, b, c, d = G[i][j], G[i][(j + 1) % n], G[i + 1][(j + 1) % n], G[i + 1][j]
            for q in (np.array([a, b, c]), np.array([a, c, d])): nn = Modelo._normal(q); q, nn = (q, nn) if nn[1] > 0 else (q[::-1], -nn); m.cara(q, uni(nn), NI[int(az.random()*3.99)]*az.uniform(.93, 1.04), 'Pelo')

def cumbre(ruta):
    m = Modelo('Cumbre', 41); materiales(m); az = m.az; m.pieza('Piso', (0, 0, 0))
    # la tarima de tierra, con los cantos en talud
    q = [V(sx*PL, 0, CZ + sz*PL) for sx, sz in ((-1, -1), (-1, 1), (1, 1), (1, -1))]; N = 12
    for i in range(4):
        a, b = q[i], q[(i + 1) % 4]; ex = uni((a + b)/2 - V(0, 0, CZ))
        for k in range(N):
            for j in range(3): u0, u1 = k/N, (k + 1)/N; h0, h1 = -.16*j, -.16*(j + 1); p = [mz(a, b, u) + Y*h + ex*(-h*.55) + ex*0 for u, h in ((u0, h0), (u1, h0), (u1, h1), (u0, h1))]; p = np.array(p); nn = Modelo._normal(p); p, nn = (p, nn) if nn @ ex > 0 else (p[::-1], -nn); m.cara(p, uni(nn), TI[(k*3 + j) % 4]*(.86 - .06*j)*az.uniform(.94, 1.04), 'Pelo')
    M_ = 15; hh = 2*PL/M_
    for i in range(M_):          # tierra apisonada: baldosones apenas distintos
        for j in range(M_):
            x0, z0 = -PL + hh*i, CZ - PL + hh*j; c = V(x0 + hh/2, 0, z0 + hh/2); r = math.hypot(c[0], c[2] - CZ); P = np.array([V(x0, 0, z0), V(x0, 0, z0 + hh), V(x0 + hh, 0, z0 + hh), V(x0 + hh, 0, z0)]); m.cara(P, Y, TI[int(az.random()*3.99)]*az.uniform(.95, 1.03)*(1.04 if r < RR else .90), 'Pelo')
    for k in range(70): a = az.uniform(0, TAU); r = az.uniform(RR + .12, RR + .55); p = pol(a, r, .003); d = az.uniform(-.2, .2) + a + math.pi/2; m.cara(np.array([p + V(math.sin(d + w)*l, 0, math.cos(d + w)*l) for w, l in ((0, .20), (.18, .03), (3.14, .20), (3.3, .03))]), Y, TI[2]*1.10, 'Pelo')          # la arena peinada de afuera
    for s in (1, -1): m.caja(V(0, .004, CZ + s*.42), X, Y, Z, (.42, .004, .035), c_('#f2ece0', .66), b=.3)          # las dos rayas de salida
    for k in range(26):          # huellas viejas
        a = az.uniform(0, TAU); r = az.uniform(.8, RR - .3); p = pol(a, r, .0022); d = az.uniform(0, TAU); S, T_ = V(math.cos(d), 0, -math.sin(d)), V(math.sin(d), 0, math.cos(d)); e8 = lambda c, rx_, rz_: m.cara(np.array([c + S*math.sin(w)*rx_ + T_*math.cos(w)*rz_ for w in np.linspace(0, TAU, 9)[:-1]]), Y, TI_O*1.18, 'Pelo'); e8(p, .075, .06); [e8(p + T_*.105 + S*x, .022, .026) for x in (-.06, -.02, .02, .06)]
    m.pieza('Paja', (0, 0, 0)); n = 20          # los fardos de paja que marcan el borde, medio enterrados
    for j in range(n):
        a0, a1 = TAU*(j + .06)/n, TAU*(j + .94)/n; sal = .12 if j in (4, 9, 14, 19) else 0; L = [pol(a, RR + sal, .035) for a in np.linspace(a0, a1, 6)]; m.tubo(L, [.085, .115, .118, .118, .115, .085], lambda u, k, q, nn: PA[(k + int(u*9)) % 3], n=8, jit=.05); [aro(m, L[i], uni(L[min(5, i + 1)] - L[max(0, i - 1)]), .122, .014, PA[1]*.8, n=9, n2=4, arriba=Y) for i in (1, 3, 4)]
    m.pieza('Nieve', (0, 0, 0)); suelo_nieve(m, 4.2, 17.0)
    for k in range(34): a = az.uniform(0, TAU); sx, sz = [(1, 0), (-1, 0), (0, 1), (0, -1)][k % 4]; t = az.uniform(-1, 1)*PL; p = V(sx*(PL + .42) if sx else t, -.42, CZ + (sz*(PL + .42) if sz else t)); m.gema(p, Y, az.uniform(.22, .42), az.uniform(.08, .18), NI[k % 4], n=8, h2=.02, jit=.06)          # nieve arrimada a la tarima
    m.pieza('Arboles', (0, 0, 0)); PIN = [(52, 9.2, 1.5), (66, 11.0, 1.9), (78, 8.8, 1.35), (92, 10.8, 1.8), (103, 9.4, 1.3), (118, 11.6, 1.75), (196, 11.2, 1.8), (208, 9.6, 1.35), (222, 11.4, 1.95), (234, 9.3, 1.45), (249, 11.0, 1.7), (262, 9.5, 1.4), (276, 11.0, 1.7), (34, 11.0, 1.7), (18, 12.4, 1.8), (-60, 11.5, 1.6)]
    for g, r, s in PIN: pino(m, pol(math.radians(g), r, -.62), s)
    m.pieza('Rocas', (0, 0, 0)); [roca(m, pol(math.radians(g), r, -.50), s) for g, r, s in ((58, 7.6, 1.2), (86, 7.4, .8), (112, 8.2, 1.4), (201, 8.0, 1.3), (228, 7.6, .9), (243, 8.2, 1.3), (128, 9.4, 1.6), (186, 9.6, 1.5))]
    m.pieza('Banderas', (0, 0, 0)); BA = ((104, 6.0, 3.5, ('#b0352e', '#e0a83a'), 0), (121, 6.35, 3.8, ('#2c4f9e', '#d9e2f6'), 1), (187, 6.35, 3.8, ('#d98a2b', '#7c2c22'), 2), (205, 6.0, 3.5, ('#2c7a62', '#e9d9a0'), 0), (70, 6.2, 3.4, ('#6a3a8c', '#e0a83a'), 1), (238, 6.2, 3.4, ('#b0352e', '#e9d9a0'), 2))
    for g, r, h, col, em in BA: a = math.radians(g); bandera(m, pol(a, r, -.42), -pol(a, 1, 0, 0), h, col, em)
    # los postes de la tarima, con su guirnalda de faroles
    m.pieza('Postes', (0, 0, 0)); PO = [V(sx*(PL - .18), 0, CZ - PL + .18) for sx in (1, -1)]
    for p in PO: m.tubo([p - Y*.1, p + Y*2.75], [.075, .060], MA[2], n=8, jit=.04); [m.loft([ovalo(p + Y*(y + d), X, Z, .085, .085, n=8, p=2) for d in (-.03, .03)], c_('#b0352e'), jit=.02) for y in (.35, 1.4, 2.5)]; bola(m, p + Y*2.80, .09, c_('#e0a83a'), 'Oro', n=8)
    a, b = PO[0] + Y*2.62, PO[1] + Y*2.62; cu = [mz(a, b, u) - Y*.62*4*u*(1 - u) for u in np.linspace(0, 1, 17)]; m.tubo(cu, [.012]*17, MA[1], n=4); [farol(m, cu[i] - Y*.24, 1.05) for i in (2, 5, 8, 11, 14)]
    m.pieza('Tambor', (0, 0, 0)); tambor(m, V(-3.15, 0, CZ - 3.45), uni(V(.75, 0, 1)), .92)
    c = V(3.35, 0, CZ - 3.35); m.caja(c + Y*.24, X, Y, Z, (.34, .24, .26), MA[0]); m.caja(c + Y*.49, X, Y, Z, (.38, .025, .30), MA[2]); m.loft([ovalo(c + Y*y + X*.12, X, Z, r, r, n=12, p=2) for y, r in ((.51, .12), (.62, .16), (.72, .165))], lambda u, k, q, n: PA[k % 2], jit=.03); bola(m, c + Y*.72 + X*.12, (.15, .06, .15), NI[2]*1.15, n=9); m.loft([ovalo(c + Y*y - X*.20, X, Z, r, r, n=10, p=2) for y, r in ((.51, .09), (.74, .11))], MA[1], jit=.04)          # la mesita: sal y agua
    m.hornear_luz(dist=.6, minimo=.45, gama=.85, tinte=(.92, .92, 1.0), sin_mats=('Farol', 'FarolB')); m.clip('Quieto', .1, lambda t: {'Piso': dict(t=V(0, 1e-5, 0))}); return m.escribir(ruta)

ASIENTOS = [(136 + 7.6*i, 6.45, .92 + .10*((i*5) % 4)/3) for i in range(6)] + [(129 + 7.4*i, 7.6, 1.05 + .12*((i*3) % 4)/3) for i in range(8)] + [(80, 6.6, 1.0), (88, 6.7, .85), (222, 6.6, 1.0), (214, 6.8, .85)]
def publico(ruta):
    """Los monos de nieve: cada uno con lo suyo (balde, bufanda, bigote de rama, orejas de gato o de perro). Cuerpo y cabeza van aparte, para que salten."""
    m = Modelo('Publico', 43); materiales(m); az = m.az; CO = ('#c8453a', '#2c4f9e', '#d98a2b', '#2c7a62', '#8a4aa0')
    for i, (g, r, s) in enumerate(ASIENTOS):
        a = math.radians(g); o = pol(a, r, -.42 + (.34 if r > 7 else .10)); e = uni(-pol(a, 1, 0, 0)); S = uni(np.cross(Y, e)); q = lambda x, y, z: o + (S*x + Y*y + e*z)*s; col = c_(CO[i % 5], .66); ni = lambda u, k, c, n: mz(NI[1], NI[2], lim_(.5 + .5*n[1]))*1.12
        m.pieza(f'Mono{i}', o); bola(m, q(0, .26, 0), (.33*s, .28*s, .31*s), ni, n=11, jit=.05); m.tubo([q(.27*math.sin(w), .50, .27*math.cos(w)*.95) for w in np.linspace(0, TAU, 11)], [.055*s]*11, col, n=6, jit=.05); m.mechon(q(.13, .48, .24), uni(-Y + e*.35), .26*s, .055*s, .025*s, col, col*.8, arriba=e)
        [m.gema(q(0, y, .305 + .008*(y > .2)), e, .024*s, .014*s, c_('#2b2440'), n=6) for y in (.20, .32)]
        for x in (1, -1): m.tubo([q(x*.28, .36, .04), q(x*.46, .50 + .14*((i + x) % 3), .10), q(x*.52, .62 + .16*((i + x) % 3), .10)], [.018*s, .014*s, .008*s], MA[1], n=5)
        m.pieza(f'Cabeza{i}', q(0, .50, 0), f'Mono{i}'); h = lambda x, y, z: q(x, .70 + y, z); bola(m, h(0, 0, 0), (.23*s, .215*s, .22*s), ni, n=11, jit=.05)
        for x in (1, -1): m.gema(h(x*.085, .045, .200), uni(e + S*x*.4), .030*s, .014*s, c_('#221d3a'), n=7)
        m.mechon(h(0, -.01, .20), e, .20*s, .040*s, .036*s, c_('#e07a2c', .66), c_('#e8903a', .66), perfil=((0, 1), (1, .1))); [m.gema(h(x, -.085 - .02*(abs(x) < .05), .195), uni(e - Y*.2), .014*s, .008*s, c_('#2b2440'), n=5) for x in (-.09, -.03, .03, .09)]
        t = i % 4
        if t == 0: m.loft([ovalo(h(0, y, 0), S, e, w*s, w*s, n=10, p=2) for y, w in ((.15, .19), (.30, .15), (.42, .13))], col, jit=.03); m.loft([ovalo(h(0, y, 0), S, e, .205*s, .205*s, n=10, p=2) for y in (.14, .175)], col*1.2, jit=.03)          # balde
        elif t == 1: [m.mechon(h(x*.12, .15, 0), uni(Y + S*x*.35), .19*s, .085*s, .04*s, NI[2]*1.1, NI[0], arriba=e) for x in (1, -1)]; [m.mechon(h(x*.12, .155, .02), uni(Y + S*x*.35), .13*s, .045*s, .03*s, c_('#e59aa6', .62), c_('#e59aa6', .62), arriba=e) for x in (1, -1)]          # orejas de gato
        elif t == 2: m.loft([ovalo(h(0, y, -.02), S, e, w*s, w*s, n=10, p=2) for y, w in ((.10, .225), (.18, .215), (.30, .10), (.33, .02))], col, jit=.04); bola(m, h(0, .36, -.02), .055*s, NI[2]*1.15, n=7)          # gorro
        else: [m.mechon(h(x*.16, .13, 0), uni(S*x - Y*.6 + e*.1), .24*s, .085*s, .04*s, MA[2], MA[0], arriba=e) for x in (1, -1)]          # orejas de perro
    m.pieza('Bancos', (0, 0, 0)); [m.caja(pol(math.radians((g0 + g1)/2), r, -.42 + y), uni(np.cross(Y, pol(math.radians((g0 + g1)/2), 1, 0, 0))), Y, uni(pol(math.radians((g0 + g1)/2), 1, 0, 0)), (math.radians(g1 - g0)*r/2, .05, .20), MA[k % 3], b=.2) for r, y, G_ in ((6.45, .05, (131, 146, 161, 179)), (7.6, .28, (124, 140, 155, 170, 186))) for k, (g0, g1) in enumerate(zip(G_[:-1], G_[1:]))]
    m.hornear_luz(dist=.4, minimo=.5, gama=.9, tinte=(.92, .92, 1.0)); m.clip('Quieto', .1, lambda t: {'Mono0': dict(t=V(0, 1e-5, 0))}); return m.escribir(ruta)
def lim_(x): return min(1.0, max(0.0, x))

def sendero(ruta):
    """El camino a la cumbre (de z = -10 a 10): nieve pisada con huellas, mojones, pinos y banderas del lado +x."""
    m = Modelo('Sendero', 47); materiales(m); az = m.az; L = 11.0; m.pieza('Piso', (0, 0, 0)); xs = [-9, -6.6, -4.6, -3.1, -1.9, -1.0, 0, 1.0, 1.9, 3.0, 4.4, 6.2, 9.0]; zs = np.arange(-L, L + .1, .9)
    al = lambda x, z: .0 if abs(x) < 1.05 else (.10*min(1, (abs(x) - 1.0)*1.1) + (.16*max(0, x - 2.4) if x > 0 else -.10*max(0, -x - 2.6)) + .05*math.sin(z*1.7 + x*2.3))
    G = [[V(x + (.15*math.sin(z*2.1 + i) if 0 < i < len(xs) - 1 and abs(x) > 1.2 else 0), al(x, z), z) for i, x in enumerate(xs)] for z in zs]
    for i in range(len(zs) - 1):
        for j in range(len(xs) - 1):
            a, b, c, d = G[i][j], G[i][j + 1], G[i + 1][j + 1], G[i + 1][j]; pis = abs(xs[j] + xs[j + 1])/2 < 1.0
            for q in (np.array([a, b, c]), np.array([a, c, d])): nn = Modelo._normal(q); q, nn = (q, nn) if nn[1] > 0 else (q[::-1], -nn); m.cara(q, uni(nn), (mz(NI[3], TI[1], .30) if pis else NI[int(az.random()*3.99)])*az.uniform(.94, 1.04), 'Pelo')
    for k in range(60): s_ = (-1)**k; z = -L + .36*k; e8 = lambda c, a, b: m.cara(np.array([c + X*math.sin(w)*a + Z*math.cos(w)*b for w in np.linspace(0, TAU, 9)[:-1]]), Y, NI[3]*.74, 'Pelo'); p = V(s_*.24 + .03*math.sin(k), .0028, z); e8(p, .085, .07); [e8(p + Z*.12 + X*x, .024, .03) for x in (-.07, -.024, .024, .07)]
    m.pieza('Cosas', (0, 0, 0)); [pino(m, V(x, al(x, z) - .1, z), s) for x, z, s in ((3.6, -9.4, 1.4), (5.0, -7.2, 1.8), (3.9, -4.6, 1.25), (5.6, -2.4, 1.9), (4.1, .2, 1.35), (5.2, 2.6, 1.8), (3.8, 5.2, 1.3), (5.4, 7.2, 1.9), (4.0, 9.8, 1.4))]; [roca(m, V(x, al(x, z), z), s) for x, z, s in ((2.5, -8.2, .8), (2.7, -3.2, 1.1), (2.4, 1.6, .7), (2.8, 6.3, 1.1), (-2.6, -5.0, .7), (-2.9, 3.6, .8))]
    for k, z in enumerate((-6.4, -1.2, 3.9, 8.6)): bandera(m, V(2.35, 0, z), -X, 3.0, (('#b0352e', '#e0a83a'), ('#2c4f9e', '#d9e2f6'), ('#d98a2b', '#7c2c22'), ('#2c7a62', '#e9d9a0'))[k], k % 3)
    for z in (-9.6, -4.8, -.1, 5.0, 9.6):          # mojones: piedras apiladas, cada vez más chicas
        y = .10
        for r in (.20, .16, .12, .08): bola(m, V(1.72, y + r*.55, z), (r, r*.62, r*.9), RO[int(az.random()*3.99)]*1.05, n=8, jit=.08); y += r*1.05
    m.hornear_luz(dist=.6, minimo=.45, gama=.85, tinte=(.92, .92, 1.0), sin_mats=('Farol', 'FarolB')); m.clip('Quieto', .1, lambda t: {'Piso': dict(t=V(0, 1e-5, 0))}); return m.escribir(ruta)
FAROLES = {'cumbre': [V(x, 1.95, CZ - PL + .5) for x in (-3.0, 0, 3.0)], 'sendero': []}

# ------------------------------------------------------------------------------ el cielo, pintado: triángulos que brillan solos
SOL = (158.0, 4.6, 6.2)          # azimut, altura y radio, en grados
def _dir(a, e, r=60.0): a, e = math.radians(a), math.radians(e); return V(math.sin(a)*math.cos(e), math.sin(e), math.cos(a)*math.cos(e))*r
def lin(h, k=1.0): c = rgb(h)*k; return np.where(c <= .04045, c/12.92, ((c + .055)/1.055)**2.4)
def cielo(noche=0.0):
    """(T, C, E, M) para el estudio. noche: 0 = atardecer, 1 = se apagó el cielo (para la Osa Mayor y la aurora)."""
    az = np.random.default_rng(5); T, E = [], []; d_ = [(-30, '#3a2c58'), (-9, '#5f4a80'), (-3, '#94628a'), (0, '#bf7a74'), (2.5, '#c07e80'), (5.5, '#9a6892'), (9, '#6e5794'), (14, '#4d4a88'), (24, '#363a74'), (90, '#262a5c')]; n_ = [(-30, '#0c0c22'), (-9, '#151636'), (-3, '#23224c'), (0, '#2c2856'), (3, '#262650'), (8, '#1c2048'), (15, '#151a40'), (28, '#101434'), (90, '#0a0c26')]
    def grad(e): f = lambda K: np.array([np.interp(e, [q[0] for q in K], np.array([lin(q[1]) for q in K])[:, i]) for i in range(3)]); w = (1 - noche)**2.6; return f(d_)*w + f(n_)*(1 - w)*1.25
    dia = (1 - noche)**2; w_ = (1 - noche)**2.6; al = lambda c: c*w_ + float(np.mean(c))*np.array([.20, .28, .74])*.62*(1 - w_)          # de noche todo se va al azul
    def cara(P, c):
        for i in range(1, len(P) - 1): T.append([P[0], P[i], P[i + 1]]); E.append(c)
    el = [-30, -14, -8, -5, -3, -1.5, 0, 1.5, 3, 4.5, 6, 8, 10, 13, 17, 23, 32, 48, 80]
    for i in range(len(el) - 1):
        for j in range(72): a0, a1 = 5*j, 5*j + 5; m_ = (el[i] + el[i + 1])/2; g = math.exp(-((((a0 + 2.5) - SOL[0] + 180) % 360 - 180)/30)**2 - ((m_ - SOL[1])/9)**2); cara([_dir(a0, el[i]), _dir(a1, el[i]), _dir(a1, el[i + 1]), _dir(a0, el[i + 1])], grad(m_)*az.uniform(.96, 1.05) + lin('#ffb884')*.17*g*dia)
    if noche > .05:
        for _ in range(380):
            a, e = az.uniform(30, 290), 5 + 40*az.random()**1.2; s = az.uniform(.05, .12)*(1 + 1.5*(az.random() < .07)); c = lin(('#fff4d8', '#dfe4ff', '#cdeaff')[int(az.random()*2.99)])*az.uniform(.35, 1.0)*noche + grad(e)*(1 - noche)
            for q in (0, 90): cara([_dir(a + s*math.cos(math.radians(q + w))*l, e + s*math.sin(math.radians(q + w))*l, 58) for w, l in ((0, 1), (90, .20), (180, 1), (270, .20))], c)
        for b, (e0, col) in enumerate(((8.5, '#3fe0a0'), (12.5, '#46b8e0'), (17, '#8a6ae0'))):          # cortinas de aurora
            for k in range(92):
                a = 60 + 2.2*k; on = lambda q: e0 + 2.4*math.sin(q*.17 + b*1.7) + .8*math.sin(q*.41 + b); h = 5.0 + 2.2*math.sin(k*.45 + b) + 1.2*math.sin(k*1.3); y0, y1 = on(k), on(k + 1); fu = (.10 + .09*math.sin(k*.65 + b))*max(0.0, math.sin(k*.11 + b*2.1))**.5 if math.sin(k*.11 + b*2.1) > 0 else 0.0
                if fu > .01: [cara([_dir(a, y0 + h*u0, 57), _dir(a + 2.2, y1 + h*u0, 57), _dir(a + 2.2, y1 + h*u1, 57), _dir(a, y0 + h*u1, 57)], grad(y0 + h*u0) + lin(col)*fu*noche*q) for u0, u1, q in ((0, .12, .5), (.12, .35, 1.0), (.35, .65, .6), (.65, 1.0, .25))]
    A, H, R = SOL; H = H - 9*noche; q = lambda r, w, d=56.0: _dir(A + r*math.cos(w), H + r*math.sin(w), d); n = 40
    if noche < .98:
        for r, k in ((R*1.55, .10), (R*1.28, .22)): cara([q(r, TAU*i/n, 57.0 - r*.01) for i in range(n)], grad(H)*(1 - k*dia) + lin('#ffc890')*k*dia)
        cara([q(R, TAU*i/n) for i in range(n)], lin('#ff9a62')*.95*dia + grad(H)*noche); cara([q(R*.90, TAU*i/n, 55.8) for i in range(n)], lin('#ffb47c')*.98*dia + grad(H)*noche)
    def nube(a, e, w, h, c, d=54.0):
        up = [(a - w/2 + w*u, e + h*math.sin(math.pi*u)**.7*(.55 + .45*abs(math.sin(u*9 + a)))) for u in np.linspace(0, 1, 13)]; [cara([_dir(p[0], e - .12*h, d), _dir(p2[0], e - .12*h, d), _dir(*p2, d), _dir(*p, d)], al(c)) for p, p2 in zip(up[:-1], up[1:])]
    for a, e, w, h, c in ((146, 3.0, 11, .9, '#e08a78'), (168, 7.2, 10, .8, '#c87a86'), (150, 9.6, 8, .7, '#a86c8c'), (126, 8.0, 14, 1.3, '#8a5c8a'), (186, 5.2, 14, 1.2, '#b06e80'), (206, 10, 16, 1.6, '#75528a'), (100, 11, 15, 1.5, '#6c5088'), (76, 6, 14, 1.2, '#86588a'), (236, 7, 15, 1.3, '#84588a')): nube(a, e, w, h, lin(c))
    def pico(a, w, e, c1, c2, d, ns=.42):
        """Una montaña de dos caras, con la nieve de la punta en zigzag; la cara del lado del sol, más cálida."""
        k = 1 if a < SOL[0] else -1; Pm = (a + w*.10*k, -10); top = (a, e); L_, R_ = (a - w, -6), (a + w, -6); l = lambda p, q_, u: (p[0]*(1 - u) + q_[0]*u, p[1]*(1 - u) + q_[1]*u); D = lambda p, dd=0.0: _dir(p[0], p[1], d - dd)
        cL, cR = (c2, c1) if k > 0 else (c1, c2); cR, cL = (c1, c2) if k > 0 else (c2, c1)
        cara([D(L_), D(Pm), D(top)], al(cL)); cara([D(Pm), D(R_), D(top)], al(cR)); s1, s2 = lin('#f0c4c0')*.62, lin('#9c8cc0')*.50; sR, sL = (s1, s2) if k > 0 else (s2, s1)
        zz = [(.0, 1.0), (.25, .72), (.5, 1.05), (.75, .70), (1.0, .95)]
        for A_, B_, c in ((L_, Pm, sL), (Pm, R_, sR)):
            P = [l(top, l(A_, B_, u), ns*v*(.55 if A_ is Pm or B_ is Pm else .6)) for u, v in zz]; [cara([D(top, .2), D(p, .2), D(p2, .2)], al(c)) for p, p2 in zip(P[:-1], P[1:])]
    for a, w, e in ((40, 11, 6.0), (62, 12, 8.4), (84, 11, 6.2), (106, 13, 9.4), (126, 10, 6.6), (143, 9, 4.6), (178, 10, 5.6), (196, 13, 9.0), (218, 11, 6.4), (238, 13, 8.8), (262, 12, 6.4), (284, 12, 8.0), (310, 13, 7.0)): pico(a, w, e, lin('#7c5488'), lin('#4c3f78'), 52)
    for a, w, e in ((52, 9, 3.6), (74, 10, 4.8), (96, 9, 3.2), (116, 10, 5.4), (134, 7, 2.6), (187, 8, 3.2), (207, 10, 5.2), (228, 9, 3.6), (250, 10, 5.0), (272, 10, 4.0)): pico(a, w, e, lin('#5a4278'), lin('#352f62'), 50, .50)
    for f, (e, c, d) in enumerate(((-.6, '#d98c88', 49), (-2.4, '#b8788e', 48), (-4.6, '#8e648e', 47), (-7.5, '#66508a', 46))):          # el mar de nubes
        for k in range(48): a = 7.5*k + 3*f; w, h = 11.0, 1.5 + .7*math.sin(k*2.3 + f*1.9); up = [(a - w/2 + w*u, e + h*math.sin(math.pi*u)**.6) for u in np.linspace(0, 1, 8)]; [cara([_dir(p[0], e - 9, d), _dir(p2[0], e - 9, d), _dir(*p2, d), _dir(*p, d)], al(lin(c)*(.90 + .10*math.sin(k*1.7)))) for p, p2 in zip(up[:-1], up[1:])]
    T, E = np.array(T), np.array(E); n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); m_ = (n*T.mean(1)).sum(1) > 0; T[m_] = T[m_][:, ::-1]
    return T, np.zeros((len(T), 3)), E, np.zeros(len(T))
if __name__ == '__main__':
    d = sys.argv[1] if len(sys.argv) > 1 else '/tmp/oso_video'; os.makedirs(d, exist_ok=True); print(cumbre(f'{d}/cumbre.glb')); print(publico(f'{d}/publico.glb')); print(sendero(f'{d}/sendero.glb'))
