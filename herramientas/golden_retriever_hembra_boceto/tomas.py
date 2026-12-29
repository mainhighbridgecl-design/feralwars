"""tomas.py escala [nombres]: las fotos de las láminas de la hembra, todas en su jardín. Primero correr arma.py con las posturas (python3 tomas.py lista dice cuáles)."""
import math, os, sys; os.environ.setdefault('OMP_NUM_THREADS', '2')
import numpy as np
import jardin as K; F = K.F; V = K.V
from concurrent.futures import ProcessPoolExecutor
C = lambda x, y, z, dist, fov=26, alt=2: dict(giro=0, alt=alt, dist=dist, mira=(x, y, z), fov=fov); q = lambda m='quieta', g=0, **k: dict(m=m, giro=g, **k); w3, w4, w5, w6 = (768, 960), (558, 558), (441, 520), (364, 430); ANCHA = (2304, 860)
ELLA, EL, GATO = 2.0/2.035, 2.1/2.162, 1.22                      # bloques hasta el copete: ella 2,0 y él 2,1; el Maine Coon del juego mide 2,3
T = dict(
 quieta=([q(g=10)], C(-.02, 1.04, 0, 7.8, 26, 2), w3), lado=([q('desarmada', -78)], C(-.04, 1.04, 0, 7.8, 26, 3), w3), espalda=([q(g=190)], C(.02, 1.02, 0, 7.8, 26, 9), w3),
 cara=([q(g=8)], C(.02, 1.54, 0, 4.5, 22, 2), w4), corona=([q(g=-34)], C(.08, 1.74, 0, 3.4, 22, 5), w4), baston=([q(g=20)], C(-.70, 1.60, .3, 3.3, 21, 2), w4), semillas=([q(g=-36)], C(.10, .62, .30, 2.7, 20, 8), w4),
 capa=([q(g=172)], C(.0, 1.10, 0, 4.0, 20, 8), w4), pie_baston=([q(g=26)], C(-.46, .14, .30, 2.6, 20, 7), w4), patas=([q(g=-14)], C(.08, .12, .2, 2.7, 20, 12), w4), cola=([q('sola', 190)], C(-.20, .82, -.3, 5.2, 20, 8), w4),
 f_calma=([q(g=6)], C(.0, 1.54, 0, 4.6, 22, 0), w5), f_contenta=([q('contenta', -6)], C(.0, 1.54, 0, 4.6, 22, 0), w5), f_curiosa=([q('curiosa', 6)], C(.0, 1.54, 0, 4.6, 22, 0), w5), f_preocupada=([q('preocupada', 8)], C(.0, 1.54, 0, 4.6, 22, 0), w5), f_decidida=([q('decidida', 10)], C(.0, 1.54, 0, 4.6, 22, 0), w5),
 **{'e_' + e: ([q(f'o_{e}', 8)], C(.0, 1.60, 0, 4.2, 15.4, 1), w6) for e in ('sol', 'cachorro', 'luna', 'eclipse', 'clasico', 'grande')},
 secreto=([q('secreto', -10, x=(.95, 0, .15))], C(-.42, .86, 0, 7.2, 18.5, 4), ANCHA),
 sola=([q('sola', 12)], C(.0, .98, 0, 7.4, 26, 3), w3), sola_e=([q('sola', 200)], C(-.02, .97, 0, 7.4, 26, 8), w3), cava=([q('cava', 46)], C(-.04, .74, -.1, 7.6, 24, 6), w3),
 hoy=([q('hoy', 14, x=(-1.05, 0, 0), tono=.80, esc=1.40), q(g=-6, x=(1.05, 0, 0))], C(-.02, 1.16, 0, 8.4, 20.5, 2), ANCHA),
 pareja=([q('el_quieto', 14, x=(-1.10, 0, 0), esc=EL), q(g=-10, x=(1.10, 0, .05), esc=ELLA)], C(-.02, 1.16, 0, 8.4, 20.5, 2), ANCHA))
w9, wr = (768, 900), (2304, 760)                                # la lámina de las tres clases
T.update(
 c_ch=([q(g=-24)], C(-.02, 1.08, 0, 7.8, 25, 3), w9), c_ch_e=([q(g=160)], C(.0, 1.06, 0, 7.8, 25, 9), w9), sana=([q('sana', 10)], C(.0, 1.14, 0, 8.4, 26, 7), w9),
 c_gu=([q('guardiana', -4)], C(.02, 1.10, 0, 7.8, 25, 2), w9), c_gu_e=([q('guardiana', 176)], C(.0, 1.08, 0, 7.8, 25, 9), w9), protege=([q('protege', 36)], C(.0, 1.02, 0, 7.8, 25, 1), w9),
 c_ra=([q('rastreadora', 10)], C(.0, 1.00, 0, 7.8, 25, 2), w9), c_ra_e=([q('rastreadora', 172)], C(.0, 1.00, 0, 7.8, 25, 8), w9), apunta=([q('apunta', 48)], C(.36, .96, 0, 8.2, 25, 2), w9),
 g_casco=([q('guardiana', -24)], C(.02, 1.72, 0, 4.4, 22, 5), w4), g_escudo=([q('guardiana', -30)], C(.30, .78, .5, 4.7, 21, 3), w4), g_maceta=([q('guardiana', -78)], C(.02, 1.20, .3, 3.0, 21, 12), w4), g_reja=([q('guardiana', 160)], C(.0, .98, 0, 3.8, 21, 6), w4),
 r_cara=([q('rastreadora', 6)], C(.0, 1.62, 0, 4.6, 22, 1), w4), r_escopeta=([q('rastreadora', 8)], C(.12, .94, .4, 3.1, 21, 3), w4), r_mapa=([q('rastreadora', 166)], C(.02, .98, 0, 4.0, 20, 6), w4), r_botas=([q('rastreadora', -20)], C(.02, .18, .1, 3.0, 21, 10), w4),
 **{'z_' + c: ([q(f'{c}_normal', 8, x=(-2.92, 0, 0)), q(m, 5, x=(-.98, 0, .05)), q(f'{c}_epico', -2, x=(.98, 0, .05)), q(f'{c}_legendario', -6, x=(2.92, 0, 0))], C(0, y, 0, 11.4, 15.6, 2), wr) for c, m, y in (('ch', 'quieta', 1.12), ('gu', 'guardiana', 1.14), ('ra', 'rastreadora', 1.06))})
def toma(modelos, cam, W, H, ss=2, abre=2.0, radio=3.4, petalos=110, puntos=(), l=None, pies=None, **k):
    """modelos: dict(m, giro, x, esc, tono). Devuelve la foto con el jardín, los campos y los pétalos en el aire."""
    sola = len(modelos) < 2 and not modelos[0].get('x') and modelos[0]['m'] not in ('secreto', 'cava', 'protege', 'apunta'); c = [(K.fondo(sola if pies is None else pies), 0)]
    if petalos: c.append((K.aire(petalos), 0))
    P = list(puntos)
    for z in modelos: c.append((F.pon(F.abre(F.TMP + f'/M/{z["m"]}.npz'), z.get('giro', 0), z.get('esc', 1), z.get('x', (0, 0, 0)), z.get('tono', 1.0)), 1))
    if modelos[0]['m'] == 'sana': P += [(V(.85, 1.62, .7), '7dff8a', .8, 1.5, True), (V(0, .10, .8), '7dff8a', .7, 1.8, False)]
    return F.foto(c, cam, W, H, l or K.luces(), ss=ss, fondo=K.cielo(), abre=abre, centro=(0, 1.2, 0), radio=radio, niebla=K.NIEBLA, glow=.55, satura=1.07, contraste=1.05, puntos=P, **k)
def saca(a):
    n, e = a; mo, cam, (W, H) = T[n]; im = toma(mo, cam, round(W*e), round(H*e), petalos=0 if n[:2] in ('g_', 'r_') or (W, H) == w4 else 40 if n[:2] in ('f_', 'e_') else 110, radio=3.4 if n[:2] != 'z_' else 4.2); im.save(F.TMP + f'/S/{n}.png'); return n
if __name__ == '__main__':
    if sys.argv[1] == 'lista': print(*sorted({z['m'] for t in T.values() for z in t[0]} | {'heroina'})); sys.exit()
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
