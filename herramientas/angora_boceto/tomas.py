"""tomas.py escala [nombres]: las fotos de la lámina. Primero arma.py con las posturas (todas: python3 arma.py 90 todas)."""
import math, os, sys; os.environ.setdefault('OMP_NUM_THREADS', '2')
import numpy as np
import capilla as K; F = K.F; V = K.V; import comun as CM
from concurrent.futures import ProcessPoolExecutor
C = lambda x, y, z, dist, fov=26, alt=2: dict(giro=0, alt=alt, dist=dist, mira=(x, y, z), fov=fov); q = lambda m, g=0, **k: dict(m=m, giro=g, **k); w3, w4, w5 = (768, 960), (558, 558), (441, 520); ANCHA = (2304, 860); cl, ma, ar = 0, 1, -1
T = dict(
 clerigo=([q('clerigo', 6)], C(.02, 1.20, 0, 7.8), w3, cl), mago=([q('mago', 6)], C(.02, 1.30, 0, 8.3), w3, ma), arquero=([q('arquero', 4)], C(.02, 1.20, 0, 7.8), w3, ar),
 clerigo_e=([q('clerigo', 188)], C(-.12, 1.20, 0, 7.8, 26, 7), w3, cl), mago_e=([q('mago', 188)], C(-.12, 1.30, 0, 8.3, 26, 7), w3, ma), arquero_e=([q('arquero', 188)], C(-.12, 1.20, 0, 7.8, 26, 7), w3, ar),
 renace=([q('renace')], C(.0, 1.62, 0, 10.6, 26, -1), w3, cl), elementos=([q('elementos', -4)], C(.02, 1.62, 0, 9.6, 26, 0), w3, ma), dispara=([q('dispara', 4)], C(-.18, 1.50, 0, 9.0, 26, 0), w3, ar),
 d_corona=([q('clerigo', 12)], C(.0, 2.02, .1, 4.4, 20, 4), w4, cl), d_capa=([q('clerigo', 160)], C(.06, .98, 0, 5.3, 20, 6), w4, cl), d_cayado=([q('clerigo', 4)], C(-.64, 1.93, .2, 3.2, 20, 0), w4, cl), d_cinto=([q('renace_poster', -24)], C(.10, 1.22, .3, 3.0, 20, 2), w4, cl),
 d_sombrero=([q('mago', -28)], C(.02, 2.26, 0, 5.0, 20, 2), w4, ma), d_tunica=([q('mago', 0)], C(.0, .50, .2, 4.0, 20, 5), w4, ma), d_baston=([q('mago', 6)], C(-.62, 1.80, .2, 3.2, 20, 0), w4, ma), d_emblema=([q('mago', 174)], C(-.03, .98, -.3, 3.7, 20, 6), w4, ma),
 d_halcon=([q('arquero', -10)], C(.48, 1.46, .4, 3.2, 20, 2), w4, ar), d_arco=([q('dispara', 0)], C(-.62, 1.52, .3, 5.0, 20, 0), w4, ar), d_carcaj=([q('arquero', 206)], C(.20, 1.36, -.3, 4.0, 20, 10), w4, ar), d_hojas=([q('arquero', -8)], C(.02, .30, .2, 3.9, 20, 9), w4, ar),
 secreto=([q('secreto', 4, x=(.95, 0, .10))], C(-.35, 1.12, 0, 7.4, 19, 3), ANCHA, cl),
 solo=([q('solo', 8)], C(.10, 1.14, 0, 7.6), w3, ma), solo_e=([q('solo', 186)], C(-.12, 1.14, 0, 7.6, 26, 7), w3, ma), solo_r=([q('solo', 0)], C(.0, 1.70, 0, 4.7, 24, 0), w3, ma),
 c_sereno=([q('c_sereno', 4)], C(.0, 1.84, 0, 3.9, 22, 0), w5, ma), c_contento=([q('c_contento', -4)], C(.0, 1.84, 0, 3.9, 22, 0), w5, ma), c_curioso=([q('c_curioso', 4)], C(.0, 1.84, 0, 3.9, 22, 0), w5, ma), c_pluma=([q('c_pluma', 0)], C(.0, 1.84, 0, 3.9, 22, 0), w5, ma), c_enojo=([q('c_enojo', 6)], C(.0, 1.84, 0, 3.9, 22, 0), w5, ma),
 hoy=([q('hoy', 16, x=(-4.15, 0, 0), tono=.80, esc=1.172), q('clerigo', 4, x=(-2.60, 0, 0)), q('hoy_mago', 16, x=(-.92, 0, 0), tono=.80, esc=1.172), q('mago', 4, x=(.66, 0, 0)), q('hoy_arquero', 16, x=(2.32, 0, 0), tono=.80, esc=1.172), q('arquero', 4, x=(3.84, 0, 0))], C(.0, 1.28, 0, 12.6, 17.0, 2), ANCHA, cl),
 pelaje=([q('gato_solo', 14, x=(-2.80, 0, 0)), q('solo', -4, x=(-1.05, 0, 0), esc=CM.ESC), q('gato_solo', 194, x=(.98, 0, 0)), q('solo', 184, x=(2.86, 0, 0), esc=CM.ESC)], C(.06, 1.20, 0, 9.4, 19.0, 3), ANCHA, cl),
 pareja=([q('gato_vestido', 12, x=(-2.60, 0, 0)), q('clerigo', 6, x=(-.70, 0, 0), esc=CM.ESC), q('mago', 0, x=(1.05, 0, 0), esc=CM.ESC), q('arquero', -4, x=(2.75, 0, 0), esc=CM.ESC)], C(.12, 1.26, 0, 9.4, 19.0, 2), ANCHA, cl))
PUNTOS = dict(elementos=[(V(.95, 2.0, .7), 'ff9a3a', 2.0, 2.4, True), (V(-.95, 2.1, .7), '6ab8ff', 1.8, 2.2, True)], renace=[(V(0, 2.2, -.7), 'dfe8ff', 1.4, 2.6, True), (V(0, .1, .6), 'ffd070', 1.1, 1.5, True)], dispara=[(V(-1.0, 1.5, .9), '8dff6a', 1.2, 1.5, True)])
def saca(a):
    n, e = a; mo, cam, (W, H), v = T[n]; ancha = W > 2000; L = K.luces(clave=-36, el=46, k=1.05, contra=1.05); ti = n not in ('hoy', 'pareja', 'pelaje', 'secreto')
    for z in mo:                                                                                                       # el Maine Coon del juego lo arma mastin_tibetano_boceto/arma.py
        if z['m'][:5] == 'gato_' and not os.path.exists(CM.M(z['m'])): import shutil; shutil.copy(f"/tmp/mastin_boceto/M/{z['m']}.npz", CM.M(z['m']))
    im = K.toma(mo, cam, round(W*e), round(H*e), vent=v, l=L, tar=ti, radio=5.6 if n in ('hoy', 'pareja', 'pelaje') else 3.2, piedra=.78, vidrio=.40 if n in ('d_corona', 'd_cayado', 'd_baston') or n[:2] == 'c_' else .62, abre=4.6 if n[:2] in ('d_', 'c_') or n == 'solo_r' else 3.4, puntos=PUNTOS.get(n, ())); im.save(CM.S(n)); return n
if __name__ == '__main__':
    e = float(sys.argv[1]); N = sys.argv[2:] or list(T); K.capilla(); [None for _ in ()]
    with ProcessPoolExecutor(2) as ex: [None for _ in ex.map(saca, [(n, e) for n in N])]
    if e < 1:
        from PIL import Image
        x = y = h = 0; o = Image.new('RGB', (1600, 6000))
        for n in N:
            i = Image.open(CM.S(n))
            if x + i.width > 1600: x = 0; y += h; h = 0
            o.paste(i, (x, y)); x += i.width; h = max(h, i.height)
        o.crop((0, 0, 1600, y + h)).save(CM.TMP + '/tira.jpg', quality=90)
