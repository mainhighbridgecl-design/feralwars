"""El lugar de las láminas: una terraza de piedra en el desierto, de noche, con la Gran Esfinge al fondo. Más apagado que los personajes."""
import math, os, random, sys
import numpy as np
import foto as F
from prismas import *
from raton_ladron import bola, aro
X, Y, Z = V(1, 0, 0), V(0, 1, 0), V(0, 0, 1)
P0, P1, P2, P3 = (rgb(q) for q in ('#a9b6d8', '#7a8cbc', '#52659c', '#33437c')); D0, D1, D2 = (rgb(q) for q in ('#86a6cc', '#587cb2', '#365492'))
def piso(m, r=5.2):
    """Losas en ruedas, cada una con su tono y su altura, y arena en las juntas."""
    az = random.Random(2); m.pieza('Piso', (0, 0, 0)); m.loft([ovalo((0, y, 0), X, Z, k, k, n=48, p=2.0) for y, k in ((-.60, r + .5), (-.10, r + .34), (-.065, r + .30))], lambda u, k, c, n: mz(D1, D2, .4), 'Pelo', jit=.05); ra = [0, .62, 1.30, 2.05, 2.90, 3.85, r]
    for i in range(len(ra) - 1):
        n = 1 if i == 0 else 6 + 5*i; g0 = az.uniform(0, 1)
        for j in range(n if i else 12):
            N = n if i else 12; a, b = (2*math.pi*(j + g0 + e)/N for e in (.0, 1.0)); h = -.012 + az.uniform(-.012, .006); q = .014; t = az.random(); co = mz(P1, P2, t*.8 + .1)
            def pt(rr, x, y): return V(math.sin(x)*rr, y, math.cos(x)*rr)
            K = 4; r0, r1 = ra[i] + q, ra[i + 1] - q; A = [a + q/max(.3, r1) + (b - a - 2*q/max(.3, r1))*k/K for k in range(K + 1)]; tapa = np.array([pt(r1, x, h) for x in A] + [pt(r0, x, h) for x in A[::-1]]); base = tapa*V(1, 0, 1) + V(0, -.09, 0); c = tapa.mean(0); m.loft([base, tapa*1.0 - V(0, .012, 0), (tapa - c)*.985 + c], lambda u, k, cc, n_: mz(co, P0, .25*(n_[1] < .8)), 'Pelo', jit=.03, jit_p=.02)
def duna(m, x, z, a, b, h, sem):
    az = random.Random(sem); N, M_ = 30, 9; f = lambda i, j: (lambda t, r: V(x + math.sin(t)*a*r, -1.2 + (h + 1.2)*(1 - r**1.7) + .10*h*math.sin(t*3 + sem)*r*(1 - r)*4, z + math.cos(t)*b*r))(2*math.pi*i/N, j/M_)
    for i in range(N):
        for j in range(M_): p = np.array([f(i, j), f(i, j + 1), f(i + 1, j + 1), f(i + 1, j)]) if j else np.array([f(i, 0), f(i, 1), f(i + 1, 1)]); n = m._normal(p); n = uni(n if n[1] > 0 else -n); p = p if m._normal(p)[1] > 0 else p[::-1]; m.cara(p, n, mz(D2, D0, min(1, max(0, .25 + .5*n[0] + .3*n[1])))*(1 + az.uniform(-.03, .03)), 'Pelo')
def columna(m, x, z, h, r, roto=False, sem=1):
    az = random.Random(sem); an = lambda y, k, n=12: ovalo((x, y, z), X, Z, k, k, n=n, p=2.1, fase=.5); pie = lambda y0, y1, k: m.loft([an(y0, k), an(y0 + .02, k + .03), an(y1 - .02, k + .03), an(y1, k)], lambda u, i, c, n: mz(P2, P1, .5 + .4*n[1]), 'Pelo', jit=.04); pie(-.05, .22, r*1.30); pie(.22, .36, r*1.12); y = .36; K = int((h - .9)/.46)
    for i in range(K): m.loft([an(y + .006, r*.93), an(y + .03, r*(1 - .012*i)), an(y + .43, r*(1 - .012*i)), an(y + .455, r*.93)], lambda u, k, c, n: mz(P3, P1, .35 + .35*(k % 2) + .2*n[1]), 'Pelo', jit=.05); y += .46
    if roto: m.loft([an(y, r*.95), an(y + .10, r*.95) + np.array([V(0, az.uniform(0, .34), 0) for _ in range(12)])], P2, 'Pelo', jit=.06); return
    for i, k in ((2, 1), (4, 1)): yy = .36 + .46*i; aro(m, V(x, yy, z), Y, r*1.0, .030, rgb('#b98b45'), n=16)
    m.loft([an(y, r*.95), an(y + .10, r*1.18), an(y + .34, r*1.55), an(y + .40, r*1.55), an(y + .42, r*1.35)], lambda u, k, c, n: mz(P2, P0, .4 + .3*(k % 2)) if u > .3 else rgb('#b98b45'), 'Pelo', jit=.04); m.caja(V(x, y + .55, z), X, Z, Y, (r*1.45, r*1.45, .13), P1, 'Pelo', b=.12)
def brasero(m, x, z, h=1.05, mt=('Fuego', 'Chispa', 'Sol'), sem=1):
    az = random.Random(sem); an = lambda y, k: ovalo((x, y, z), X, Z, k, k, n=10, p=2.1, fase=.5); oro = lambda u, k, c, n: mz(rgb('#6b4a26'), rgb('#c08f42'), min(1, max(0, .5 + .5*n[1]))); m.loft([an(-.02, .20), an(.05, .20), an(.10, .07), an(h - .22, .055), an(h - .16, .10), an(h, .26), an(h + .04, .27), an(h + .02, .20)], oro, 'Metal', jit=.05)
    for i in range(22): t = az.uniform(0, 2*math.pi); q = .15*math.sqrt(az.random()); k = 1 - q/.17; m.mechon(V(x + math.cos(t)*q, h - .02, z + math.sin(t)*q), uni(V(math.cos(t)*.16, 1, math.sin(t)*.16)), .16 + .34*k*az.uniform(.7, 1.2), .050*(.5 + .6*k), .036, V(1, 1, 1), V(1, 1, 1), arriba=Z, dobla=V(az.uniform(-.2, .2), .2, 0), quilla=1, mat=mt[0] if k < .4 else mt[1] if k < .72 else mt[2], perfil=((0, .4), (.22, 1), (.55, .7), (1, 0)), jit=0, jit_p=0)
def estrellas(m, n=420, sem=5):
    az = random.Random(sem)
    for _ in range(n):
        a, e = az.uniform(-62, 62), 6 + 62*az.random()**1.1; d = V(math.sin(math.radians(a))*math.cos(math.radians(e)), math.sin(math.radians(e)), -math.cos(math.radians(a))*math.cos(math.radians(e))); c = d*80; r = az.choice((.055, .07, .09, .13)); m.gema(c, -d, r, r*.4, V(1, 1, 1), 'Estrella', n=4)
def luna(m, c, r):
    c = np.asarray(c, float); d = uni(-c); s, n = marco(d, Y); an = lambda k, h, N=48: np.array([c + (s*math.cos(a) + n*math.sin(a))*r*k + d*h for a in (2*math.pi*i/N for i in range(N))]); m.loft([an(1.0, 0), an(.985, .1), an(.97, .2)], V(1, 1, 1), 'Luna', (False, True), jit=0, jit_p=0)
    for x, y, k in ((-.35, .30, .17), (.20, .48, .10), (.42, .05, .14), (-.10, -.20, .11), (-.52, -.22, .09), (.18, -.52, .15)): o = c + (s*x + n*y)*r + d*.4; m.loft([np.array([o + (s*math.cos(a) + n*math.sin(a))*r*k*q + d*h for a in (2*math.pi*i/20 for i in range(20))]) for q, h in ((1, 0), (.9, .1))], V(1, 1, 1), 'LunaSombra', (False, True), jit=0, jit_p=0)
def materiales(m):
    import esfinge as G
    G.materiales(m); m.material('Pelo', (.42, .42, .42), rug=.95); m.material('Estrella', (0, 0, 0), emis=(.90, .92, 1.0), fuerza=.95, rug=1); m.material('Luna', (0, 0, 0), emis=(1.0, .93, .80), fuerza=.80, rug=1); m.material('LunaSombra', (0, 0, 0), emis=(.92, .82, .72), fuerza=.74, rug=1)
def estatua(x, z, esc, giro=0.0, y=0.0):
    """La Gran Esfinge: la misma cabeza del mago, en piedra y enorme, sobre un cuerpo echado."""
    T, C, E, M = F.abre(F.TMP + '/M/el-guardia-baston.npz'); c = T.mean(1); si = (c[:, 1] > 1.40) & (np.abs(c[:, 0]) < .56) & ~((c[:, 1] < 1.62) & (np.abs(c[:, 0]) > .43)); T, C, E, M = T[si], C[si], E[si], M[si]*0; g = (C*np.array([.30, .5, .20])).sum(1, keepdims=True)/.42; bri = E.max(1) > .4
    a, b = P3*.36, P0*.52; C2 = (a + (b - a)*np.clip(g*1.35 + .12, 0, 1)).astype(np.float32); E2 = np.where(bri[:, None], E*np.array([.55, .75, .75], np.float32), 0).astype(np.float32); C2[bri] = .02
    m = Modelo('Estatua', 3); materiales(m); m.pieza('Cuerpo', (0, 0, 0)); co = lambda u, k, c, n: mz(P3, P1, min(1, max(0, .35 + .45*n[1] + .25*n[0]))); az = random.Random(3)
    for i, (y0, a_, b_, zz) in enumerate(((.40, .62, .50, -.10), (.58, .60, .48, -.09), (.78, .56, .44, -.08), (.98, .52, .40, -.06), (1.16, .47, .36, -.05), (1.32, .42, .32, -.03))): m.loft([ovalo((0, y0 + h, zz), X, Z, a_*k, b_*k, n=22, p=2.5, fase=.5) for h, k in ((0, .985), (.012, 1), (.172, .985), (.184, .965))], co, 'Pelo', jit=.05)      # el pecho, en hiladas de piedra
    for sg in (1, -1):
        for j in range(6): zz = .30 + .30*j; m.loft([ovalo((sg*.40, .20 + h, zz), X, Z, .17*k, .155*k, n=12, p=3.2, fase=.5) for h, k in ((-.24, 1.0), (.10, 1.0), (.17, .86), (.19, .60))], co, 'Pelo', jit=.06)
        for t in (-.10, -.034, .034, .10): bola(m, V(sg*.40 + t, .10, 2.02), (.044, .10, .12), co, 'Pelo', n=8)
        m.loft([ovalo((sg*.62, .40, zz), X, Y, a_, b_, n=12, p=2.3, fase=.5) for zz, a_, b_ in ((-.3, .20, .34), (-.9, .30, .44), (-1.6, .36, .52), (-2.0, .20, .3))], co, 'Pelo', jit=.06)
    m.loft([ovalo((0, .52, zz), X, Y, a_, b_, n=16, p=2.4, fase=.5) for zz, a_, b_ in ((.10, .50, .50), (-.8, .56, .52), (-1.9, .50, .46), (-2.2, .3, .3))], co, 'Pelo', jit=.06); cu = F.de_modelo(m)
    t = tuple(np.concatenate(q) for q in zip((T, C2, E2, M), cu)); return F.pon(t, giro, esc, (x, y, z))
def base(nombre, cartel=False):
    r = F.TMP + f'/M/{nombre}.npz'; m = Modelo('Templo', 7); materiales(m); piso(m); m.pieza('Columnas', (0, 0, 0))
    L = ((-3.05, -2.6, 5.6, .40, False), (3.05, -2.6, 5.6, .40, False), (-4.4, -5.6, 4.6, .42, True), (4.4, -5.6, 6.0, .42, False), (-5.4, -.6, 5.2, .42, False), (5.4, -.6, 2.9, .42, True)) if cartel else ((-3.4, -2.7, 5.4, .40, False), (3.4, -2.7, 5.4, .40, False), (-5.6, -4.6, 4.2, .42, True), (5.8, -4.6, 5.4, .42, False))
    for i, (x, z, h, rr, ro) in enumerate(L): columna(m, x, z, h, rr, ro, i)
    for i, (x, z) in enumerate(((-2.45, -1.75), (2.45, -1.75)) if cartel else ((-2.5, -2.5), (2.5, -2.5))): brasero(m, x, z, 1.05, ('Hielo', 'Hielo', 'HieloLuz'), i)
    m.hornear_luz(dirs=36, dist=.9, minimo=.40, suelo=-9, sin_mats=('Fuego', 'Chispa', 'Sol', 'Hielo', 'HieloLuz'), tinte=(.92, .88, 1.0)); m.pieza('Lejos', (0, 0, 0))
    for i in range(40): a0, a1 = 2*math.pi*i/40, 2*math.pi*(i + 1)/40; m.cara(np.array([(math.sin(t)*r, -.75, math.cos(t)*r - 10) for t, r in ((a0, 3), (a0, 70), (a1, 70), (a1, 3))]), Y, mz(D1, D2, .35), 'Pelo')
    for i, (x, z, a, b, h) in enumerate(((-16, -30, 17, 8, 3.4), (17, -34, 18, 9, 4.2), (0, -46, 32, 10, 3.8), (-30, -44, 20, 10, 6.0), (32, -48, 20, 10, 5.4), (-9, -15, 8, 4, .9), (10, -17, 9, 4, 1.1))): duna(m, x, z, a, b, h, i)
    m.pieza('Cielo', (0, 0, 0)); estrellas(m); luna(m, (0, 18.6, -70) if cartel else (10.5, 15, -70), 11.0 if cartel else 4.0); a = F.de_modelo(m); e = estatua(0, -15.5, 5.2, 0, -6.1) if cartel else estatua(-5.6, -27, 5.4, 14, -7.7); np.savez(r, *(np.concatenate(q) for q in zip(a, e))); print(nombre, len(a[0]) + len(e[0])); return r
if __name__ == '__main__': [base(n, n == 'templo_cartel') for n in sys.argv[1:]]
