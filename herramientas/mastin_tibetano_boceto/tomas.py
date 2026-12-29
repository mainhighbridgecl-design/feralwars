"""tomas.py escala [nombres]: las fotos de la lámina, todas en la cornisa nevada. Primero correr arma.py con las posturas."""
import math, os, sys; os.environ.setdefault('OMP_NUM_THREADS', '2')
import numpy as np
import cumbre as K; F = K.F; V = K.V
from concurrent.futures import ProcessPoolExecutor
C = lambda x, y, z, dist, fov=26, alt=2: dict(giro=0, alt=alt, dist=dist, mira=(x, y, z), fov=fov); q = lambda m='quieto', g=0, **k: dict(m=m, giro=g, **k); w3, w4, w5 = (768, 960), (558, 558), (441, 520); ANCHA = (2304, 860)
MANE = 1.095                                                    # el tamaño propuesto: 2,3 bloques hasta la punta del pelo, como el Maine Coon hasta los pinceles
T = dict(
 quieto=([q(g=12)], C(.10, 1.13, 0, 7.8, 26, 2), w3), espalda=([q(g=190)], C(-.08, 1.10, 0, 7.8, 26, 10), w3), portazo=([q('portazo', 34)], C(-.02, 1.04, 0, 9.0, 26, 0), w3),
 cara=([q(g=6)], C(.0, 1.64, 0, 4.7, 22, 0), w4), casco=([q('heroe', 22)], C(.03, 2.10, 0, 4.0, 22, 3), w4), puerta=([q(g=-44)], C(.50, .62, .4, 5.8, 22, 4), w4), dentro=([q('dentro', 162)], C(.0, .56, 0, 5.7, 22, 5), w4),
 capa=([q(g=184)], C(-.02, .98, 0, 4.4, 20, 8), w4), maza=([q('portazo', 34)], C(-1.12, 1.62, 0, 4.4, 22, 0), w4), collar=([q('quieto', -104)], C(.02, 1.44, 0, 3.7, 22, 10), w4), cinto=([q(g=14)], C(.02, .62, .2, 3.4, 20, 4), w4),
 f_calma=([q(g=4)], C(.0, 1.74, 0, 4.7, 22, 0), w5), f_contento=([q('contento', -8)], C(.0, 1.72, 0, 4.7, 22, 0), w5), f_enojo=([q('gruñe', 10)], C(.0, 1.70, 0, 4.7, 22, 0), w5), f_ladra=([q('ladra', 24)], C(.02, 1.74, 0, 4.9, 22, 0), w5), f_miedo=([q('asustado', -6)], C(.0, 1.70, 0, 4.7, 22, 0), w5),
 mirilla=([q('mirilla', 0)], C(.10, .92, 0, 7.2, 25, 1), w3), solo=([q('solo', 12)], C(.0, 1.00, 0, 7.4, 26, 3), w3), solo_e=([q('solo', 192)], C(-.04, .99, 0, 7.4, 26, 8), w3),
 noche=([q('noche', 8, x=(.95, 0, .15))], C(-.40, 1.08, 0, 7.4, 20, 2), ANCHA),
 hoy=([q('hoy', 14, x=(-1.15, 0, 0), tono=.80, esc=1.40), q(g=-4, x=(1.05, 0, 0))], C(-.02, 1.28, 0, 8.4, 21, 2), ANCHA),
 pareja=([q('gato', 14, x=(-1.20, 0, 0)), q(g=-4, x=(1.10, 0, .05), esc=MANE)], C(-.02, 1.38, 0, 8.6, 22, 2), ANCHA))
w6, w7, w8 = (558, 800), (1140, 1010), (752, 752)               # las láminas sin armadura: vueltas, poses y detalles
T.update(
 d_par=([q('gato_solo', 14, x=(-1.16, 0, 0)), q('firme', -4, x=(1.12, 0, .05), esc=MANE)], C(-.02, 1.25, 0, 8.6, 21.4, 2), (2304, 1200)),
 d_frente=([q('solo', 0)], C(.0, .99, 0, 7.4, 23.5, 3), w6), d_34=([q('solo', -40)], C(.0, .99, 0, 7.4, 23.5, 3), w6), d_lado=([q('solo', -90)], C(-.10, .99, 0, 7.4, 23.5, 3), w6), d_atras=([q('solo', 190)], C(.06, .99, 0, 7.4, 23.5, 8), w6),
 d_sentado=([q('sentado', -10)], C(.02, .78, .1, 7.0, 20, 4), w7), d_ladra=([q('ladrido', -24)], C(.02, .93, .1, 7.8, 22, 2), w7),
 x_cara=([q('solo', -26)], C(.0, 1.70, .05, 4.2, 20, 3), w8), x_oreja=([q('solo', 40)], C(-.10, 1.78, .2, 3.3, 20, 4), w8), x_blanco=([q('solo', -118)], C(.02, 1.74, -.05, 4.0, 20, 16), w8),
 x_mano=([q('sentado', -8)], C(.70, .72, .35, 2.8, 20, 3), w8), x_pata=([q('solo', -50)], C(.16, .16, .15, 3.0, 20, 14), w8), x_cola=([q('solo', 176)], C(.40, .70, -.4, 4.4, 20, 8), w8))
T.update(c_atras=([q('solo', 196)], C(.03, 1.00, 0, 7.0, 22.5, 8), w7), c_lado=([q('solo', 96)], C(-.10, 1.00, 0, 7.0, 22.5, 5), w7), c_capa=([q('quieto', 186)], C(.0, 1.10, 0, 7.8, 23.5, 8), w7), c_tajo=([q('quieto', 208)], C(.10, .98, -.2, 4.2, 22, 14), w7))      # la cola, sola
def gira(p, g): a = math.radians(g); return np.array([p[0]*math.cos(a) + p[2]*math.sin(a), p[1], -p[0]*math.sin(a) + p[2]*math.cos(a)])
def toma(modelos, cam, W, H, noche=False, casa=None, ss=2, abre=2.0, radio=3.4, copos=260, puntos=(), l=None, **k):
    """modelos: dict(m, giro, x, esc, tono). Devuelve la foto con la cordillera, la nevazón y la bruma."""
    fo = K.fondo(noche, casa=casa, pies=len(modelos) < 2 and not modelos[0].get('x') and modelos[0]['m'] not in ('dentro', 'mirilla', 'portazo')); c = [(fo, 0)]; ve = V(-1, -.35, -.2)
    if copos: c.append((K.copos(copos, ((-3.6, 3.6), (.05, 4.4), (-3.4, 1.9)), ve, (.005, .014), luz=.70 if not noche else .34), 0))
    P = list(puntos) + [(V(-.12, 1.14, 1.02), 'ffd9a0', 2.6, .62, True)]*(modelos[0]['m'] == 'mirilla')                                  # un poco de luz en el ojo que espía
    for z in modelos:
        r = F.TMP + f'/M/{z["m"]}.npz'; c.append((F.pon(F.abre(r), z.get('giro', 0), z.get('esc', 1), z.get('x', (0, 0, 0)), z.get('tono', 1.0)), 1)); r = r[:-4] + '_luz.npz'
        if os.path.exists(r):                                                                                           # la luz del farol, donde quedó
            o = np.load(r)['luz']
            if o[1] > -9: o = gira(o, z.get('giro', 0))*z.get('esc', 1) + np.array(z.get('x', (0, 0, 0))); P += [(o + V(0, .02, .02), 'ffa54a', 3.4, 3.0, False), (o + V(0, .10, .35), 'ffb868', 1.9, 2.4, True), (o, 'ff8a34', .8, 6.5, False)] if noche else [(o, 'ffa54a', 1.5, .95, True)]
    ni = ('bfdcf5', 9.0, 40.0, .50) if not noche else ('16234a', 9.0, 40.0, .60)
    return F.foto(c, cam, W, H, l or K.luces(noche), ss=ss, fondo=K.cielo(noche), abre=abre, centro=(0, 1.2, 0), radio=radio, niebla=ni, glow=.55 if not noche else .9, satura=1.08 if not noche else 1.10, contraste=1.06, puntos=P, expone=1.0 if not noche else 1.25, **k)
def saca(a):
    n, e = a; mo, cam, (W, H) = T[n]; im = toma(mo, cam, round(W*e), round(H*e), noche=n == 'noche', casa=K.CASA if n in ('noche', 'portazo') else None, copos=0 if n == 'noche' or n[:2] == 'x_' else 200 if n[:2] != 'f_' else 60, l=None if n == 'noche' else K.luces(False, clave=-36, el=40, k=1.0 if len(mo) < 2 else 1.05)); im.save(F.TMP + f'/S/{n}.png'); return n
if __name__ == '__main__':
    e = float(sys.argv[1]); N = sys.argv[2:] or list(T); [K.fondo(a, casa=b, pies=c) for a, b, c in ((False, None, True), (False, None, False), (False, K.CASA, False), (True, K.CASA, False))]
    with ProcessPoolExecutor(2) as ex: [None for _ in ex.map(saca, [(n, e) for n in N])]
    from PIL import Image
    if e < 1:
        x = y = h = 0; o = Image.new('RGB', (1900, 4000))
        for n in N:
            i = Image.open(F.TMP + f'/S/{n}.png')
            if x + i.width > 1900: x = 0; y += h; h = 0
            o.paste(i, (x, y)); x += i.width; h = max(h, i.height)
        o.crop((0, 0, 1900, y + h)).save(F.TMP + '/tira.jpg', quality=90)
