"""tomas.py escala [nombres]: las fotos de las láminas del Husky, todas en su claro del norte. Primero correr arma.py con las posturas (python3 tomas.py lista dice cuáles)."""
import math, os, sys; os.environ.setdefault('OMP_NUM_THREADS', '2')
import numpy as np
import norte as K; F = K.F; V = K.V
from concurrent.futures import ProcessPoolExecutor
C = lambda x, y, z, dist, fov=26, alt=2: dict(giro=0, alt=alt, dist=dist, mira=(x, y, z), fov=fov); q = lambda m='quieto', g=0, **k: dict(m=m, giro=g, **k); w3, w4, w5, w6 = (768, 960), (558, 558), (441, 520), (364, 430); ANCHA = (2304, 860)
HUSKY, GOLD, GATO = 2.05/2.198, 2.1/2.162, 1.22                         # bloques hasta la punta de las orejas: Husky 2,05, Golden 2,1, Maine Coon 2,3
T = dict(
 quieto=([q(g=8)], C(-.02, 1.06, 0, 7.8, 26, 2), w3), lado=([q('desarmado', -72)], C(-.04, 1.06, 0, 7.8, 26, 3), w3), espalda=([q(g=196)], C(.02, 1.04, 0, 7.8, 26, 9), w3),
 cara=([q('desarmado', 8)], C(.02, 1.60, 0, 3.7, 22, 1), w4), mascara=([q('heroe', -4)], C(.0, 1.47, 0, 3.7, 22, 1), w4), tronco=([q(g=166)], C(-.06, 1.24, 0, 3.3, 20, 6), w4), copo=([q(g=2)], C(.74, .76, .3, 2.0, 20, 2), w4),
 espada=([q(g=30)], C(-.30, 1.30, .4, 3.6, 21, 2), w4), sapo=([q('aguanta', -52)], C(.06, .77, .3, 2.0, 20, 4), w4), cascabel=([q('quieto', 140)], C(-.26, .72, .3, 2.2, 20, 4), w4), botas=([q(g=-14)], C(.04, .20, .2, 2.9, 20, 11), w4),
 f_calma=([q('desarmado', 6)], C(.0, 1.66, 0, 4.5, 22, 0), w5), f_contento=([q('contento', -6)], C(.0, 1.66, 0, 4.5, 22, 0), w5), f_aguantando=([q('aguantando', 6)], C(.0, 1.66, 0, 4.5, 22, 0), w5), f_curioso=([q('curioso', 6)], C(.0, 1.66, 0, 4.5, 22, 0), w5), f_decidido=([q('decidido', 10)], C(.0, 1.66, 0, 4.5, 22, 0), w5),
 **{'e_' + e: ([q(f'o_{e}', 6)], C(.0, 1.70, 0, 4.2, 15.4, 1), w6) for e in K.H.SEIS},
 secreto=([q('aulla', -58, x=(.62, 0, .20))], C(-.45, 1.16, 0, 7.4, 20.5, 0), ANCHA),
 solo=([q('solo', 12)], C(.0, 1.04, 0, 7.6, 26, 3), w3), solo_e=([q('solo', 200)], C(-.02, 1.03, 0, 7.6, 26, 8), w3), aguanta=([q('aguanta', 6)], C(.0, 1.12, 0, 7.0, 25, 2), w3),
 hoy=([q('hoy', 14, x=(-1.05, 0, 0), tono=.80, esc=2.198/1.708), q(g=-6, x=(1.05, 0, 0))], C(-.02, 1.16, 0, 8.4, 20.5, 2), ANCHA),
 trio=([q('el_quieto', 14, x=(-1.75, 0, -.05), esc=GOLD), q(g=2, x=(.0, 0, .05), esc=HUSKY), q('gato', -12, x=(1.72, 0, -.05), esc=GATO)], C(-.02, 1.20, 0, 8.6, 21, 2), ANCHA))
w9, wr = (768, 900), (2304, 760)                                # la lámina de las tres clases
T.update(
 c_ni=([q(g=-26)], C(-.02, 1.08, 0, 7.8, 25, 3), w9), c_ni_e=([q(g=158)], C(.0, 1.06, 0, 7.8, 25, 9), w9), tajo=([q('tajo', 6)], C(.04, 1.08, 0, 7.9, 25, 1), w9),
 c_br=([q('brujo', 8)], C(-.06, 1.10, 0, 7.9, 25, 2), w9), c_br_e=([q('brujo', 212)], C(.0, 1.08, 0, 7.9, 25, 9), w9), hechiza=([q('hechiza', 4)], C(.06, 1.24, 0, 8.8, 25, 2), w9),
 c_be=([q('berserker', 8)], C(.0, 1.08, 0, 7.9, 25, 2), w9), c_be_e=([q('berserker', 206)], C(.0, 1.08, 0, 7.9, 25, 9), w9), golpea=([q('golpea', 14)], C(.0, 1.34, 0, 9.0, 25, 0), w9),
 b_frasco=([q('brujo', 6)], C(-.94, 1.42, .3, 3.0, 20, 2), w4), b_libro=([q('brujo', 12)], C(.0, .80, .3, 3.0, 20, 3), w4), b_capa=([q('brujo', 226)], C(.10, 1.36, 0, 4.0, 20, 8), w4), b_ruedo=([q('brujo', -10)], C(.02, .16, .2, 2.9, 20, 14), w4),
 z_casco=([q('berserker', -28)], C(.02, 1.76, 0, 3.7, 21, 8), w4), z_hacha=([q('berserker', 10)], C(-.84, 1.30, .2, 2.7, 21, 2), w4), z_arnes=([q('berserker', 0)], C(.0, 1.14, .3, 3.3, 20, 2), w4), z_grampon=([q('berserker', -16)], C(.06, .16, .2, 3.0, 20, 10), w4),
 **{'r_' + c: ([q(f'{c}_normal', 8, x=(-2.92, .075, 0)), q(m, 5, x=(-.98, 0, .05)), q(f'{c}_epico', -2, x=(.98, 0, .05)), q(f'{c}_legendario', -6, x=(2.92, .085, 0))], C(0, y, 0, 11.4, 15.6, 2), wr) for c, m, y in (('ni', 'quieto', 1.14), ('br', 'brujo', 1.16), ('be', 'berserker', 1.16))})
JUNTOS = ('hoy', 'trio', 'r_ni', 'r_br', 'r_be')
def toma(modelos, cam, W, H, ss=2, abre=2.0, radio=3.4, copos=110, puntos=(), l=None, pies=None, sin=(), **k):
    """modelos: dict(m, giro, x, esc, tono). Devuelve la foto con el claro, la aurora y los copos en el aire."""
    sola = len(modelos) < 2 and not modelos[0].get('x') and modelos[0]['m'] not in ('aulla', 'golpea', 'tajo', 'hechiza'); c = [(K.fondo(sola if pies is None else pies, sin), 0)]
    if copos: c.append((K.aire(copos), 0))
    P = list(puntos) + ([] if sin else [K.FAROL]); a = modelos[0]['m']
    for z in modelos: c.append((F.pon(F.abre(F.TMP + f'/M/{z["m"]}.npz'), z.get('giro', 0), z.get('esc', 1), z.get('x', (0, 0, 0)), z.get('tono', 1.0)), 1))
    if a == 'hechiza': P += [(V(.75, 1.9, .9), '7dffd0', .9, 1.6, True), (V(-.3, 2.3, .8), 'd08cff', .7, 1.5, True)]
    if a == 'brujo': P += [(V(-.95, 1.35, .75), '6dffe0', .5, 1.0, True), (V(.75, 1.35, .75), '6dffc0', .5, .9, True)]
    if a == 'aulla': P += [(V(-.2, 1.5, .5), '7dffd0', .7, 1.6, True)]
    return F.foto(c, cam, W, H, l or K.luces(), ss=ss, fondo=k.pop('cielo', None) or K.cielo(None, 1.25 if a == 'aulla' else 1.0, 14 if a == 'aulla' else 0, 9.5 if a == 'aulla' else 8 if W > 1.8*H else 5), abre=abre, centro=(0, 1.2, 0), radio=radio, niebla=K.NIEBLA, glow=.58, satura=1.07, contraste=1.05, puntos=P, **k)
def saca(a):
    n, e = a; mo, cam, (W, H) = T[n]; ju = n in JUNTOS; im = toma(mo, cam, round(W*e), round(H*e), copos=0 if (W, H) == w4 else 40 if n[:2] in ('f_', 'e_') else 110, radio=4.2 if n[:2] == 'r_' else 3.4, sin=('trineo', 'farol', 'piedras') if ju else ()); im.save(F.TMP + f'/S/{n}.png'); return n
if __name__ == '__main__':
    if sys.argv[1] == 'lista': print(*sorted({z['m'] for t in T.values() for z in t[0]} | {'heroe'})); sys.exit()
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
