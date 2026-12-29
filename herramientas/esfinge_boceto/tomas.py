"""tomas.py escala [nombres]: las fotos de las láminas."""
import os, sys; os.environ['OMP_NUM_THREADS'] = '2'
from escena import *
from concurrent.futures import ProcessPoolExecutor
C = lambda x, y, z, dist, fov=26, alt=3: dict(giro=0, alt=alt, dist=dist, mira=(x, y, z), fov=fov); q = lambda m, g=0, **k: dict(m=m, giro=g, **k); w3, w4, w2, W4L = (768, 960), (558, 558), (1140, 760), (558, 860); ANCHA = (2304, 900)
fuego = lambda x, y, z: [((x, y, z), 'ff8a2a', 1.4, 2.0, True), ((x, .5, z + .2), 'ff8a2a', .8, 2.2, False)]; hielo = lambda x, y, z: [((x, y, z), '6fd0ff', 1.2, 1.8, True)]
MC = '/tmp/mc_hembra/M/'
T = dict(
 el=([q('el-guardia', 12)], C(-.06, 1.10, 0, 7.0), w3), el_e=([q('el-guardia', 192)], C(.04, 1.10, 0, 7.3, 26, 11), w3), el_m=([q('el-magia', 16)], C(.0, 1.18, 0, 7.4, 27, -2), w3, fuego(.85, 1.42, .85)),
 ella=([q('ella-guardia', -10)], C(.02, 1.10, 0, 7.0), w3), ella_e=([q('ella-guardia', 170)], C(-.02, 1.10, 0, 7.3, 26, 11), w3), ella_m=([q('ella-magia', -8)], C(.02, 1.32, 0, 7.9, 27, -2), w3, hielo(.75, 2.4, .5)),
 cara=([q('el-guardia', 16)], C(.0, 1.84, 0, 4.0, 22, 0), w4), baston=([q('el-guardia', 12)], C(-.68, 1.98, 0, 3.0, 18, 0), w4), signos=([q('el-guardia', 4)], C(.0, 1.02, 0, 3.3, 18, 4), w4), manga=([q('el-magia', 4)], C(.62, 1.12, .3, 3.6, 21, 2), w4, fuego(.80, 1.42, .75)),
 ella_cara=([q('ella-guardia', -14)], C(.0, 1.84, 0, 4.0, 22, 0), w4), vara=([q('ella-guardia', -10)], C(.70, 1.72, 0, 3.0, 18, 6), w4), petalos=([q('ella-guardia', -4)], C(.0, 1.02, 0, 3.3, 18, 4), w4), velo=([q('ella-guardia', 158)], C(.0, 1.48, 0, 4.2, 22, 8), w4),
 el_s=([q('el-quieto', 12)], C(0, .93, 0, 7.9, 23, 3), W4L), el_se=([q('el-quieto', 196)], C(.0, .93, 0, 7.9, 23, 8), W4L), ella_s=([q('ella-quieto', -10)], C(0, .93, 0, 7.9, 23, 3), W4L), ella_se=([q('ella-quieto', 166)], C(.0, .93, 0, 7.9, 23, 8), W4L),
 el_sc=([q('el-quieto', 20)], C(.0, 1.80, 0, 4.6, 22, 0), w2), ella_sc=([q('ella-quieto', -20)], C(.0, 1.80, 0, 4.6, 22, 0), w2),
 porte=([q(MC + 'macho_quieto', 14, x=(-2.10, 0, 0)), q(MC + 'quieta', 6, x=(-.62, 0, 0), esc=.930), q('el-guardia', -4, x=(.82, 0, 0), esc=.874), q('ella-guardia', -14, x=(2.10, 0, 0), esc=.824)], C(.02, 1.20, 0, 10.2, 18, 2), ANCHA),
 hoy=([q('hoy_el', 16, x=(-2.10, 0, 0), esc=1.048), q('el-guardia', 8, x=(-.68, 0, 0), esc=.874), q('hoy_ella', 8, x=(.78, 0, 0), esc=1.048), q('ella-guardia', -10, x=(2.02, 0, 0), esc=.824)], C(.0, 1.10, 0, 9.6, 18, 2), ANCHA))
def saca(a):
    n, e = a; mo, cam, (W, H), *pu = T[n]; an = cam['fov'] < 19 and W > 2000
    im = toma(mo, cam, round(W*e), round(H*e), 'templo', l=luces(k=.84 if '_s' in n else .95, bajo=.46 if not an else .40, contra=1.15), radio=3.6 if an else 2.6, puntos=pu[0] if pu else (), abre=1.8); im.save(F.TMP + f'/S/{n}.png'); return n
if __name__ == '__main__':
    e = float(sys.argv[1]); N = sys.argv[2:] or list(T)
    with ProcessPoolExecutor(3) as ex: [None for _ in ex.map(saca, [(n, e) for n in N])]
    if e < 1:
        from PIL import Image
        x = y = h = 0; o = Image.new('RGB', (1560, 4000))
        for n in N:
            i = Image.open(F.TMP + f'/S/{n}.png')
            if x + i.width > 1560: x = 0; y += h; h = 0
            o.paste(i, (x, y)); x += i.width; h = max(h, i.height)
        o.crop((0, 0, 1560, y + h)).save(F.TMP + '/tira.jpg', quality=90)
