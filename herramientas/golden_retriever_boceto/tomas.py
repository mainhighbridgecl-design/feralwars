"""tomas.py escala [nombres]: las fotos de las láminas, todas en la orilla del lago. Primero correr arma.py con las posturas."""
import math, os, sys; os.environ.setdefault('OMP_NUM_THREADS', '2')
import numpy as np
import orilla as K; F = K.F; V = K.V
from concurrent.futures import ProcessPoolExecutor
C = lambda x, y, z, dist, fov=26, alt=2: dict(giro=0, alt=alt, dist=dist, mira=(x, y, z), fov=fov); q = lambda m='quieto', g=0, **k: dict(m=m, giro=g, **k); w3, w4, w5 = (768, 960), (558, 558), (441, 520); ANCHA = (2304, 860)
GOLD, GATO = 2.1/2.162, 1.22                                    # el tamaño propuesto: 2,1 bloques hasta el copete; el Maine Coon del juego mide 2,3
T = dict(
 quieto=([q(g=12)], C(-.02, 1.06, 0, 7.8, 26, 2), w3), lado=([q('desarmado', -78)], C(-.06, 1.06, 0, 7.8, 26, 3), w3), espalda=([q(g=192)], C(-.02, 1.04, 0, 7.8, 26, 9), w3),
 cara=([q(g=10)], C(.02, 1.66, 0, 4.6, 22, 2), w4), corona=([q(g=-20)], C(.0, 2.08, 0, 3.3, 22, 6), w4), baston=([q(g=24)], C(-.52, 1.86, .4, 3.1, 20, 2), w4), bolsa=([q(g=-26)], C(.05, .70, .30, 2.9, 20, 8), w4),
 capa=([q(g=186)], C(-.02, 1.04, 0, 4.3, 20, 8), w4), calabaza=([q(g=44)], C(-.02, .72, .30, 2.6, 20, 6), w4), patas=([q('solo', -14)], C(.20, -.03, .2, 2.4, 20, 28), w4), cola=([q('solo', 172)], C(-.34, .74, -.3, 4.6, 20, 8), w4),
 f_calma=([q(g=6)], C(.0, 1.72, 0, 4.7, 22, 0), w5), f_contento=([q('contento', -6)], C(.0, 1.68, 0, 4.7, 22, 0), w5), f_curioso=([q('curioso', 6)], C(.0, 1.72, 0, 4.7, 22, 0), w5), f_preocupado=([q('preocupado', 8)], C(.0, 1.70, 0, 4.7, 22, 0), w5), f_decidido=([q('decidido', 12)], C(.0, 1.70, 0, 4.7, 22, 0), w5),
 **{'e_' + e: ([q(f'o_{e}_quieto', 8)], C(.0, 1.745, 0, 4.2, 15.5, 1), w5) for e in ('grande', 'chiquito', 'ovalado', 'sol', 'clasico')},
 secreto=([q('secreto', -8, x=(.90, 0, .15))], C(-.42, .80, 0, 7.2, 18.5, 4), ANCHA),
 solo=([q('solo', 12)], C(.0, .96, 0, 7.4, 26, 3), w3), solo_e=([q('solo', 200)], C(-.02, .95, 0, 7.4, 26, 8), w3), juega=([q('juega', 34)], C(.04, .74, .1, 7.0, 24, 5), w3),
 hoy=([q('hoy', 14, x=(-1.10, 0, 0), tono=.80, esc=1.40), q(g=-6, x=(1.05, 0, 0))], C(-.02, 1.16, 0, 8.4, 20.5, 2), ANCHA),
 pareja=([q('gato', 14, x=(-1.05, 0, 0), esc=GATO), q(g=-6, x=(1.02, 0, .05), esc=GOLD)], C(-.02, 1.16, 0, 8.4, 20.5, 2), ANCHA))
w9, wr = (768, 900), (2304, 760)                                # la lámina de las tres clases
T.update(
 c_ch=([q(g=-28)], C(.02, 1.10, 0, 7.8, 25, 3), w9), c_ch_e=([q(g=158)], C(.02, 1.08, 0, 7.8, 25, 9), w9), sana=([q('sana', 12)], C(.02, 1.06, 0, 8.6, 26, 5), w9),
 c_gu=([q('guardian', -16)], C(.04, 1.06, 0, 7.8, 25, 2), w9), c_gu_e=([q('guardian', 196)], C(-.06, 1.04, 0, 7.8, 25, 9), w9), aguanta=([q('aguanta', 38)], C(-.06, 1.00, 0, 7.8, 25, 1), w9),
 c_ra=([q('rastreador', 12)], C(.02, .98, 0, 7.8, 25, 2), w9), c_ra_e=([q('rastreador', 190)], C(-.04, .96, 0, 7.8, 25, 8), w9), apunta=([q('apunta', 28)], C(.12, .96, 0, 7.8, 25, 1), w9),
 g_casco=([q('guardian', -34)], C(.02, 1.86, 0, 4.0, 22, 4), w4), g_escudo=([q('guardian', -52)], C(.42, .68, .5, 5.7, 21, 3), w4), g_lanza=([q('guardian', 14)], C(-.62, 1.64, .2, 3.7, 21, 2), w4), g_toalla=([q('guardian', 26)], C(-.36, 1.24, .1, 2.7, 20, 6), w4),
 r_cara=([q('rastreador', 6)], C(.0, 1.62, 0, 4.4, 22, 1), w4), r_pato=([q('rastreador', -58)], C(.02, .74, .3, 2.7, 20, 4), w4), r_escopeta=([q('apunta', 56)], C(.18, .92, .3, 3.9, 21, 2), w4), r_mochila=([q('rastreador', 172)], C(.0, 1.10, 0, 3.8, 20, 6), w4),
 **{'z_' + c: ([q(f'{c}_normal', 8, x=(-2.92, 0, 0)), q(m, 5, x=(-.98, 0, .05)), q(f'{c}_epico', -2, x=(.98, 0, .05)), q(f'{c}_legendario', -6, x=(2.92, 0, 0))], C(0, y, 0, 11.4, 15.6, 2), wr) for c, m, y in (('ch', 'quieto', 1.12), ('gu', 'guardian', 1.06), ('ra', 'rastreador', 1.02))})
def toma(modelos, cam, W, H, ss=2, abre=2.0, radio=3.4, pelusas=150, puntos=(), l=None, pies=None, **k):
    """modelos: dict(m, giro, x, esc, tono). Devuelve la foto con el lago, los cerros y las pelusas en el aire."""
    sola = len(modelos) < 2 and not modelos[0].get('x') and modelos[0]['m'] not in ('secreto', 'juega', 'aguanta', 'apunta'); c = [(K.fondo(sola if pies is None else pies), 0)]
    if pelusas: c.append((K.aire(pelusas), 0))
    P = list(puntos)
    for z in modelos: c.append((F.pon(F.abre(F.TMP + f'/M/{z["m"]}.npz'), z.get('giro', 0), z.get('esc', 1), z.get('x', (0, 0, 0)), z.get('tono', 1.0)), 1))
    if modelos[0]['m'] == 'sana': P += [(V(.85, 1.62, .7), '7dff8a', 1.0, 1.6, True), (V(0, .10, .8), '7dff8a', .9, 1.9, False)]
    return F.foto(c, cam, W, H, l or K.luces(), ss=ss, fondo=K.cielo(), abre=abre, centro=(0, 1.2, 0), radio=radio, niebla=K.NIEBLA, glow=.55, satura=1.08, contraste=1.06, puntos=P, **k)
def saca(a):
    n, e = a; mo, cam, (W, H) = T[n]; im = toma(mo, cam, round(W*e), round(H*e), pelusas=0 if n[:2] in ('g_', 'r_') or (W, H) == w4 else 60 if n[:2] in ('f_', 'e_') else 150, radio=3.4 if n[:2] != 'z_' else 4.2); im.save(F.TMP + f'/S/{n}.png'); return n
if __name__ == '__main__':
    e = float(sys.argv[1]); N = sys.argv[2:] or list(T); [K.fondo(p) for p in (True, False)]
    with ProcessPoolExecutor(3) as ex: [None for _ in ex.map(saca, [(n, e) for n in N])]
    from PIL import Image
    if e < 1:
        x = y = h = 0; o = Image.new('RGB', (1900, 4000))
        for n in N:
            i = Image.open(F.TMP + f'/S/{n}.png')
            if x + i.width > 1900: x = 0; y += h; h = 0
            o.paste(i, (x, y)); x += i.width; h = max(h, i.height)
        o.crop((0, 0, 1900, y + h)).save(F.TMP + '/tira.jpg', quality=90)
