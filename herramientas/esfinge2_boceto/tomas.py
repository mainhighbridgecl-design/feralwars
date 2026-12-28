"""tomas.py escala [nombres]: las fotos de las láminas del segundo diseño y de la comparación."""
import os, sys; os.environ['OMP_NUM_THREADS'] = '2'; A = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(A), 'esfinge_boceto')]
from escena import *
from concurrent.futures import ProcessPoolExecutor
SAL = F.TMP + '/S2/'; N1, N2, MC = F.TMP + '/M/', F.TMP + '/M2/', '/tmp/mc_hembra/M/'; E2 = dict(el=2.0/.9516/2.4300, ella=1.9/.9516/2.4714)
C = lambda x, y, z, dist, fov=26, alt=3: dict(giro=0, alt=alt, dist=dist, mira=(x, y, z), fov=fov); q = lambda m, g=0, x=0.0, esc=1: dict(m=m if m.startswith('/') else N2 + m, giro=g, x=(x, 0, 0), esc=esc)
w3, w4, w2, W4L, ANCHA, TIRA = (768, 960), (558, 558), (1140, 760), (558, 860), (2304, 900), (2304, 820)
fuego = [((.62, 1.60, 1.05), 'ff8a2a', 1.3, 2.0, True), ((0, .35, 1.2), 'ff9a3a', .8, 2.2, False)]; hielo = [((.75, 2.6, .5), '6fd0ff', 1.2, 1.8, True), ((0, .35, 1.1), '6fd0ff', .8, 2.0, False)]
def fila(L, atras=False): return [q(m, g + (180 if atras else 0), x - .30, e) for m, g, x, e in L]
CON = ((MC + 'macho_quieto', 14, -2.80, 1), (MC + 'quieta', 6, -1.42, .93), (N1 + 'el-guardia', 6, -.20, .874), (N1 + 'ella-guardia', -6, .95, .824), ('el-guardia', 2, 2.18, E2['el']), ('ella-guardia', -12, 3.50, E2['ella']))
SIN = ((MC + 'macho_sin', 14, -2.80, 1), (MC + 'sola', 6, -1.42, .93), (N1 + 'el-quieto', 10, -.20, .874), (N1 + 'ella-quieto', -8, .95, .824), ('el-quieto', 10, 2.18, E2['el']), ('ella-quieto', -10, 3.42, E2['ella']))
T = dict(
 el=([q('el-guardia', 10)], C(-.04, 1.02, 0, 7.8), w3), el_e=([q('el-guardia', 196)], C(.0, 1.00, 0, 7.9, 26, 11), w3), el_m=([q('el-magia', 14)], C(.0, 1.06, 0, 8.4, 27, 4), w3, fuego),
 ella=([q('ella-guardia', -10)], C(.06, 1.02, 0, 7.8), w3), ella_e=([q('ella-guardia', 164)], C(-.02, .99, 0, 8.0, 26, 11), w3), ella_m=([q('ella-magia', -6)], C(.0, 1.32, 0, 9.0, 27, 3), w3, hielo),
 cara=([q('el-guardia', 14)], C(.02, 1.74, 0, 4.4, 23, 1), w4), baston=([q('el-guardia', 12)], C(-.66, 1.90, 0, 3.6, 19, 1), w4), astro=([q('el-guardia', 150)], C(-.10, 1.52, 0, 4.7, 22, 8), w4), cinto=([q('el-guardia', 6)], C(.02, .78, 0, 4.0, 21, 4), w4),
 ella_cara=([q('ella-guardia', -20)], C(.02, 1.74, 0, 4.4, 23, 1), w4), vara=([q('ella-guardia', -10)], C(.72, 1.92, 0, 3.6, 19, 4), w4), loto=([q('ella-guardia', 150)], C(.02, 1.26, 0, 4.7, 23, 8), w4), petalos=([q('ella-guardia', -4)], C(.02, .80, 0, 4.2, 21, 4), w4),
 el_s=([q('el-quieto', 14)], C(0, .95, 0, 8.2, 23, 3), W4L), el_se=([q('el-quieto', 198)], C(.0, .95, 0, 8.2, 23, 8), W4L), ella_s=([q('ella-quieto', -12)], C(0, .95, 0, 8.2, 23, 3), W4L), ella_se=([q('ella-quieto', 166)], C(.0, .95, 0, 8.2, 23, 8), W4L),
 el_sc=([q('el-quieto', 24)], C(.0, 1.76, 0, 4.7, 22, 0), w2), ella_sc=([q('ella-quieto', -24)], C(.0, 1.76, 0, 4.7, 22, 0), w2), piel=([q('el-quieto', 206)], C(.04, 1.10, 0, 4.7, 22, 6), w2), pincel=([q('ella-quieto', 150)], C(.26, 1.02, 0, 4.9, 22, 6), w2),
 porte=([q(MC + 'macho_quieto', 14, -2.20), q(MC + 'quieta', 6, -.70, .930), q('el-guardia', -4, .80, E2['el']), q('ella-guardia', -14, 2.26, E2['ella'])], C(.02, 1.20, 0, 10.2, 18, 2), ANCHA),
 c_con=(fila(CON), C(.10, 1.16, 0, 11.0, 18, 2), TIRA), c_con_e=(fila(CON, True), C(.10, 1.16, 0, 11.0, 18, 8), TIRA), c_sin=(fila(SIN), C(.10, 1.16, 0, 11.0, 18, 2), TIRA), c_sin_e=(fila(SIN, True), C(.10, 1.16, 0, 11.0, 18, 8), TIRA))
def saca(a):
    n, e = a; mo, cam, (W, H), *pu = T[n]; an = W > 2000; de = n in ('el_s', 'el_se', 'ella_s', 'ella_se', 'el_sc', 'ella_sc', 'piel', 'pincel', 'c_sin', 'c_sin_e'); tr = n.endswith('_e') or n.endswith('_se') or n in ('piel', 'pincel', 'astro', 'loto')
    im = toma(mo, cam, round(W*e), round(H*e), 'templo', l=luces(clave=-34 if not tr else -46, el=42 if not tr else 36, k=.76 if de else .86, bajo=.40 if de else .48, contra=1.05 if de else 1.15), radio=4.4 if n[:2] == 'c_' else 3.6 if an else 2.6, puntos=pu[0] if pu else (), abre=1.8); im.save(SAL + n + '.png'); return n
if __name__ == '__main__':
    os.makedirs(SAL, exist_ok=True); e = float(sys.argv[1]); N = sys.argv[2:] or list(T)
    with ProcessPoolExecutor(3) as ex: [None for _ in ex.map(saca, [(n, e) for n in N])]
    if e < 1:
        from PIL import Image
        x = y = h = 0; o = Image.new('RGB', (1600, 5000))
        for n in N:
            i = Image.open(SAL + n + '.png')
            if x + i.width > 1600: x = 0; y += h; h = 0
            o.paste(i, (x, y)); x += i.width; h = max(h, i.height)
        o.crop((0, 0, 1600, y + h)).save(F.TMP + '/tira2.jpg', quality=90)
