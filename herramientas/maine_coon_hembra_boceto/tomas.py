"""tomas.py escala [nombres]: las fotos de la lámina."""
import os, sys; os.environ['OMP_NUM_THREADS'] = '2'
from escena import *
from concurrent.futures import ProcessPoolExecutor
PR = [(-2.9, -.2, .7, 120, .95, .4), (2.9, -.3, .7, 120, .95, -.4), (-1.7, -2.0, .8, 130, .95, .2), (1.7, -2.1, .8, 130, .95, -.2), (0, -2.6, .8, 100, .8, 0), (-3.9, .9, .6, 90, 1.0, .4), (3.9, .9, .6, 90, 1.0, -.4)]
L0 = dict(clave=-36, el=44, az_sol=170, bajo=.42); C = lambda x, y, z, dist, fov=26, alt=2: dict(giro=0, alt=alt, dist=dist, mira=(x, y, z), fov=fov); q = lambda g=0, m='quieta', **k: dict(m=m, giro=g, **k); w3, w4 = (768, 960), (558, 558); ANCHA = (2304, 860)
T = dict(
 quieto=([q(14)], C(.02, .98, 0, 6.9, 26, 3), w3), espalda=([q(192)], C(-.10, .98, 0, 7.2, 26, 12), w3), salto=([q(16, 'salto')], C(-.20, 1.98, 0, 7.9, 26, -4), w3),
 cara=([q(10)], C(.0, 1.74, 0, 4.1, 22, 0), w4), trenza=([q(132, 'quieta-arma')], C(-.02, 1.04, 0, 4.4, 20, 6), w4), cortina=([q(165)], C(-.28, .92, 0, 4.4, 20, 6), w4), broche=([q(26)], C(.36, 1.33, .2, 2.1, 15, 4), w4),
 mandoble=([q(-10, 'cartel')], C(-.98, 1.56, 0, 4.4, 21, 0), w4), juguete=([q(20)], C(-.30, .60, .3, 2.6, 17, 4), w4), carton=([q(150, 'quieta-arma')], C(.26, .70, 0, 2.6, 17, 6), w4), cola=([q(-30, 'cartel')], C(.98, 1.40, 0, 4.7, 21, 0), w4),
 acecho=([q(38, 'acecho')], C(-.10, .98, 0, 7.0, 27, 1), w3), sola=([q(10, 'sola')], C(.04, .98, 0, 6.9, 26, 3), w3), sola_e=([q(192, 'sola')], C(-.10, .98, 0, 7.2, 26, 8), w3),
 caja=([q(18, 'caja', x=(.95, 0, .25))], C(-.45, .93, 0, 6.9, 19, 6), ANCHA),
 hoy=([q(20, 'hoy', x=(-.95, 0, 0), tono=.74, esc=1.285), q(-4, x=(.95, 0, 0))], C(.02, 1.13, 0, 8.4, 20, 2), ANCHA),
 pareja=([q(16, 'macho_quieto', x=(-.95, 0, 0)), q(-10, x=(.98, 0, .10), esc=.886)], C(.02, 1.13, 0, 8.3, 20, 2), ANCHA))
def saca(a):
    n, e = a; mo, cam, (W, H) = T[n]; sol = dict(salto=(4, 13, -52), caja=(-9.0, 7.6, -52), pareja=(0.6, 8.4, -52)).get(n, (6.4, 9.8, -52)); im = toma(mo, cam, round(W*e), round(H*e), PR, 'cerro_prado', sol=sol, l=luces(**L0), radio=3.4 if len(mo) > 1 or n == 'caja' else 2.8, abre=2.2); im.save(F.TMP + f'/S/{n}.png'); return n
if __name__ == '__main__':
    e = float(sys.argv[1]); N = sys.argv[2:] or list(T); cerro_('cerro_prado', PR, (6.4, 9.8, -52))
    with ProcessPoolExecutor(3) as ex: [None for _ in ex.map(saca, [(n, e) for n in N])]
    from PIL import Image
    if e < 1:
        x = y = h = 0; o = Image.new('RGB', (1560, 2400))
        for n in N:
            i = Image.open(F.TMP + f'/S/{n}.png'); 
            if x + i.width > 1560: x = 0; y += h; h = 0
            o.paste(i, (x, y)); x += i.width; h = max(h, i.height)
        o.crop((0, 0, 1560, y + h)).save(F.TMP + '/tira.jpg', quality=90)
