"""El escenario de la película: la terraza del boceto, agrandada para que quepan los hechizos (alcance 8, áreas de 7 bloques). Más apagada que los personajes."""
import math, os, random, sys
A = os.path.dirname(os.path.abspath(__file__)); H = os.path.dirname(A); sys.path[:0] = [H, H + '/esfinge_boceto']
import numpy as np, foto as F, templo as T
from prismas import *
def arma(sal):
    m = Modelo('Plaza', 7); T.materiales(m); T.piso(m, 5.2); m.pieza('Anillo', (0, 0, 0)); az = random.Random(12); X, Y, Z = T.X, T.Y, T.Z; ra = [5.2, 6.3, 7.5, 8.8, 10.3]
    pt = lambda r, a, y: V(math.sin(a)*r, y, math.cos(a)*r)
    for i in range(len(ra) - 1):
        n = 40 + 6*i; g0 = az.uniform(0, 1)
        for j in range(n):
            a, b = (2*math.pi*(j + g0 + e)/n for e in (0, 1)); h = -.012 + az.uniform(-.012, .006); q = .014; r0, r1 = ra[i] + q, ra[i + 1] - q; t = az.random(); co = mz(T.P1, T.P2, t*.8 + .1); K = 2; A_ = [a + q/r1 + (b - a - 2*q/r1)*k/K for k in range(K + 1)]; tapa = np.array([pt(r1, x, h) for x in A_] + [pt(r0, x, h) for x in A_[::-1]]); base = tapa*V(1, 0, 1) + V(0, -.09, 0); c = tapa.mean(0); m.loft([base, tapa - V(0, .012, 0), (tapa - c)*.985 + c], lambda u, k, cc, n_: mz(co, T.P0, .25*(n_[1] < .8)), 'Pelo', jit=.03, jit_p=.02)
    m.loft([ovalo((0, y, 0), X, Z, k, k, n=60, p=2.0) for y, k in ((-.70, 11.0), (-.10, 10.7), (-.065, 10.5), (-.066, 5.0))], lambda u, k, c, n: mz(T.D1, T.D2, .4), 'Pelo', jit=.05)
    m.pieza('Columnas', (0, 0, 0))
    for i in range(12): g = 2*math.pi*(i + .5)/12; T.columna(m, math.sin(g)*9.7, math.cos(g)*9.7, (5.6, 5.2, 2.6, 5.8, 5.0, 3.4)[i % 6], .42, i % 6 in (2, 5), i)
    for i in range(6): g = 2*math.pi*i/6; T.brasero(m, math.sin(g)*8.9, math.cos(g)*8.9, 1.05, ('Hielo', 'Hielo', 'HieloLuz'), i)
    m.hornear_luz(dirs=36, dist=.9, minimo=.40, suelo=-9, sin_mats=('Fuego', 'Chispa', 'Sol', 'Hielo', 'HieloLuz'), tinte=(.92, .88, 1.0)); m.pieza('Lejos', (0, 0, 0))
    for i in range(40): a0, a1 = 2*math.pi*i/40, 2*math.pi*(i + 1)/40; [m.cara(np.array([(math.sin(t)*r, -.75, math.cos(t)*r) for t, r in ((a0, ri), (a0, re), (a1, re), (a1, ri))]), Y, mz(T.D1, T.D2, .35 + .2*(ri > 30)), 'Pelo') for ri, re in ((3, 26), (26, 120))]
    for i in range(16): g = 2*math.pi*i/16 + az.uniform(-.1, .1); d = az.uniform(24, 46); T.duna(m, math.sin(g)*d, math.cos(g)*d, az.uniform(10, 19), az.uniform(6, 10), az.uniform(1.6, 5.2), i)
    for i in range(520): a, e = az.uniform(0, 360), 6 + 74*az.random()**1.1; d = V(math.sin(math.radians(a))*math.cos(math.radians(e)), math.sin(math.radians(e)), math.cos(math.radians(a))*math.cos(math.radians(e))); r = az.choice((.055, .07, .09, .13)); m.gema(d*80, -d, r, r*.4, V(1, 1, 1), 'Estrella', n=4)
    T.luna(m, (-26, 26, -58), 5.2); t = F.de_modelo(m); L = [t] + ([T.estatua(0, -17.5, 5.4, 0, -.7)] if os.path.exists(F.TMP + '/M/el-guardia-baston.npz') else []); np.savez(sal, *(np.concatenate(q) for q in zip(*L))); print('plaza', sum(len(q[0]) for q in L))
if __name__ == '__main__': arma(sys.argv[1] if len(sys.argv) > 1 else F.TMP + '/M/plaza.npz')
