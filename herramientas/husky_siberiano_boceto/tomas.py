"""tomas.py escala [nombres]: las fotos de las láminas del Husky, todas en su claro del norte. Primero correr arma.py con las posturas (python3 tomas.py lista dice cuáles)."""
import math, os, sys; os.environ.setdefault('OMP_NUM_THREADS', '2')
import numpy as np
import norte as K; F = K.F; V = K.V
from concurrent.futures import ProcessPoolExecutor
C = lambda x, y, z, dist, fov=26, alt=2: dict(giro=0, alt=alt, dist=dist, mira=(x, y, z), fov=fov); q = lambda m='quieto', g=0, **k: dict(m=m, giro=g, **k); w3, w4, w5, w6 = (768, 960), (558, 558), (441, 520), (364, 430); ANCHA = (2304, 860); wj = (1140, 720)
HUSKY, GOLD, GATO, ANTES = 2.5/2.714, 2.1/2.162, 1.22, 2.05/2.198        # bloques hasta la punta de las orejas: Husky 2,5 (el primero, 2,05), Golden 2,1, Maine Coon 2,3
JUEGO = lambda: dict(giro=0, alt=9, dist=3.0, mira=(.60, 1.35, 0), fov=62)                                              # la cámara con que se juega (juego3d/jugador/camara3d.gd): sobre el hombro derecho, a 3 bloques
T = dict(
 quieto=([q(g=10)], C(-.02, 1.33, 0, 9.0, 26, 1), w3), lado=([q('desarmado', -72)], C(-.06, 1.33, 0, 9.0, 26, 2), w3), espalda=([q(g=192)], C(.04, 1.30, 0, 9.0, 26, 8), w3),
 solo=([q('solo', 14)], C(.02, 1.33, 0, 8.8, 26, 1), w3), solo_l=([q('solo', -78)], C(.04, 1.33, 0, 8.8, 26, 2), w3), solo_e=([q('solo', 200)], C(-.06, 1.30, 0, 8.8, 26, 8), w3),
 cara=([q('desarmado', 8)], C(.04, 2.10, 0, 4.3, 22, 1), w4), mascara=([q('decidido', 8)], C(.04, 2.04, 0, 4.5, 22, 1), w4), tronco=([q(g=150)], C(.17, 1.10, .3, 3.1, 20, 4), w4), espada=([q(g=30)], C(-.40, 1.70, .4, 4.6, 21, 2), w4),
 pecho=([q('desarmado', -16)], C(.02, 1.53, .2, 3.3, 21, 2), w4), brazo=([q('desarmado', -66)], C(.24, 1.62, 0, 3.6, 21, 3), w4), sapo=([q('aguanta', -52)], C(.09, 1.06, .3, 2.6, 20, 4), w4), botas=([q(g=-14)], C(.04, .30, .2, 3.6, 20, 9), w4),
 f_calma=([q('desarmado', 6)], C(.02, 2.12, 0, 5.2, 22, 0), w5), f_contento=([q('contento', -6)], C(.0, 2.12, 0, 5.2, 22, 0), w5), f_aguantando=([q('aguantando', 6)], C(.02, 2.12, 0, 5.2, 22, 0), w5), f_curioso=([q('curioso', 6)], C(.0, 2.12, 0, 5.2, 22, 0), w5), f_decidido=([q('decidido', 10)], C(.02, 2.12, 0, 5.2, 22, 0), w5),
 **{'e_' + e: ([q(f'o_{e}', 6)], C(.02, 2.18, 0, 4.5, 15.4, 1), w6) for e in K.H.SEIS},
 secreto=([q('aulla', -58, x=(.62, 0, .20))], C(-.45, 1.42, 0, 8.9, 20.5, 0), ANCHA),
 j_antes=([q('ant_quieto', 180, esc=ANTES)], JUEGO(), wj), j_ahora=([q('quieto', 180, esc=HUSKY)], JUEGO(), wj),
 trio=([q('el_quieto', 14, x=(-2.75, 0, -.05), esc=GOLD), q('ant_quieto', 8, x=(-.98, 0, .0), esc=ANTES), q(g=2, x=(.86, 0, .05), esc=HUSKY), q('gato', -12, x=(2.72, 0, -.05), esc=GATO)], C(-.02, 1.25, 0, 9.9, 19.6, 2), (2304, 940)))
w9, wr = (768, 940), (2304, 800)                                # la lámina de las tres clases
T.update(
 c_ni=([q(g=-26)], C(-.02, 1.33, 0, 9.1, 25, 1), w9), c_ni_e=([q(g=158)], C(.0, 1.32, 0, 9.1, 25, 8), w9), tajo=([q('tajo', 6)], C(.16, 1.33, 0, 9.4, 25, 1), w9),
 c_br=([q('brujo', 8)], C(-.12, 1.38, 0, 9.6, 25, 1), w9), c_br_e=([q('brujo', 212)], C(.04, 1.36, 0, 9.6, 25, 8), w9), hechiza=([q('hechiza', 4)], C(.02, 1.62, 0, 11.0, 25, 1), w9),
 c_be=([q('berserker', 8)], C(.0, 1.33, 0, 9.3, 25, 1), w9), c_be_e=([q('berserker', 206)], C(.0, 1.33, 0, 9.3, 25, 8), w9), golpea=([q('golpea', 14)], C(.0, 1.78, 0, 10.9, 25, -1), w9),
 b_frasco=([q('brujo', 6)], C(-1.24, 1.88, .3, 3.9, 20, 2), w4), b_libro=([q('brujo', 12)], C(.0, 1.06, .3, 3.6, 20, 3), w4), b_capa=([q('brujo', 226)], C(.12, 1.78, 0, 5.0, 20, 8), w4), b_ruedo=([q('brujo', -10)], C(.02, .36, .2, 4.0, 20, 10), w4),
 z_casco=([q('berserker', -28)], C(.04, 2.26, 0, 4.3, 21, 6), w4), z_hacha=([q('berserker', 10)], C(-1.06, 1.72, .2, 3.6, 21, 2), w4), z_arnes=([q('berserker', 0)], C(.0, 1.52, .3, 4.0, 20, 2), w4), z_grampon=([q('berserker', -16)], C(.06, .22, .2, 3.6, 20, 9), w4),
 **{'r_' + c: ([q(f'{c}_normal', 8, x=(-3.36, .06, 0)), q(m, 5, x=(-1.13, 0, .05)), q(f'{c}_epico', -2, x=(1.13, 0, .05)), q(f'{c}_legendario', -6, x=(3.36, .07, 0))], C(0, y, 0, 13.2, 15.6, 1), wr) for c, m, y in (('ni', 'quieto', 1.40), ('br', 'brujo', 1.44), ('be', 'berserker', 1.42))})
JUNTOS = ('trio', 'r_ni', 'r_br', 'r_be')
def toma(modelos, cam, W, H, ss=2, abre=2.0, radio=3.7, copos=110, puntos=(), l=None, pies=None, sin=(), **k):
    """modelos: dict(m, giro, x, esc, tono). Devuelve la foto con el claro, la aurora y los copos en el aire."""
    sola = len(modelos) < 2 and not modelos[0].get('x') and modelos[0]['m'] not in ('aulla', 'golpea', 'tajo', 'hechiza'); c = [(K.fondo(sola if pies is None else pies, sin), 0)]
    if copos: c.append((K.aire(copos), 0))
    P = list(puntos) + ([] if sin else [K.FAROL]); a = modelos[0]['m']
    for z in modelos: c.append((F.pon(F.abre(F.TMP + f'/M/{z["m"]}.npz'), z.get('giro', 0), z.get('esc', 1), z.get('x', (0, 0, 0)), z.get('tono', 1.0)), 1))
    if a == 'hechiza': P += [(V(1.05, 2.3, .9), '7dffd0', .9, 1.7, True), (V(-.3, 3.0, .8), 'd08cff', .6, 1.6, True)]
    if a == 'brujo': P += [(V(-1.25, 1.75, .75), '6dffe0', .5, 1.1, True), (V(1.0, 1.75, .75), '6dffc0', .5, 1.0, True)]
    if a == 'aulla': P += [(V(-.2, 1.9, .5), '7dffd0', .7, 1.6, True)]
    return F.foto(c, cam, W, H, l or K.luces(), ss=ss, fondo=k.pop('cielo', None) or K.cielo(None, 1.25 if a == 'aulla' else 1.0, 14 if a == 'aulla' else 0, 9.5 if a == 'aulla' else 8 if W > 1.8*H else 5), abre=abre, centro=(0, 1.45, 0), radio=radio, niebla=K.NIEBLA, glow=.58, satura=1.07, contraste=1.05, puntos=P, **k)
def saca(a):
    n, e = a; mo, cam, (W, H) = T[n]; ju = n in JUNTOS; im = toma(mo, cam, round(W*e), round(H*e), copos=0 if (W, H) == w4 or n[:2] == 'j_' else 40 if n[:2] in ('f_', 'e_') else 110, radio=4.9 if n[:2] == 'r_' or n == 'trio' else 3.7, sin=('trineo', 'farol', 'piedras') if ju else ()); im.save(F.TMP + f'/S/{n}.png'); return n
if __name__ == '__main__':
    if sys.argv[1] == 'lista': print(*sorted({z['m'] for t in T.values() for z in t[0] if z['m'][:4] != 'ant_'} | {'heroe'})); sys.exit()
    e = float(sys.argv[1]); N = sys.argv[2:] or list(T); [K.fondo(*p) for p in ((True,), (False,), (False, ('trineo', 'farol', 'piedras')))]
    with ProcessPoolExecutor(3) as ex: [None for _ in ex.map(saca, [(n, e) for n in N])]
    from PIL import Image
    if e < 1:
        x = y = h = 0; o = Image.new('RGB', (1900, 4000))
        for n in N:
            i = Image.open(F.TMP + f'/S/{n}.png')
            if x + i.width > 1900: x = 0; y += h; h = 0
            o.paste(i, (x, y)); x += i.width; h = max(h, i.height)
        o.crop((0, 0, 1900, y + h)).save(F.TMP + '/tira.jpg', quality=90)
