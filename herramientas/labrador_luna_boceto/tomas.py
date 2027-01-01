"""tomas.py escala [nombres]: las fotos de las láminas del Labrador nuevo, todas en su cerro. Primero correr arma.py con las posturas (python3 tomas.py lista dice cuáles)."""
import math, os, sys; os.environ.setdefault('OMP_NUM_THREADS', '2')
import numpy as np
import cerro as K; F = K.F; V = K.V
from concurrent.futures import ProcessPoolExecutor
C = lambda x, y, z, dist, fov=26, alt=2: dict(giro=0, alt=alt, dist=dist, mira=(x, y, z), fov=fov); q = lambda m='brujo', g=0, **k: dict(m=m, giro=g, **k); w3, w4, w6 = (768, 960), (558, 558), (364, 430); ANCHA, wj, wa, w9 = (2304, 860), (1140, 720), (768, 940), (768, 940)
LAB, GOLD, HUSKY, HOY = 2.3/2.453, 2.1/2.162, 2.5/2.714, 1.2255                    # bloques: el nuevo 2,3 hasta la coronilla; Golden 2,1; Husky 2,5 hasta las orejas; el de hoy, con la escala del juego
JUEGO = lambda: dict(giro=0, alt=9, dist=3.0, mira=(.60, 1.35, 0), fov=62)                                              # la cámara con que se juega (juego3d/jugador/camara3d.gd): sobre el hombro derecho, a 3 bloques
T = dict(
 duo=([q('ant_hoy', 12, x=(-2.62, 0, .0), esc=HOY), q('solo', 6, x=(-.92, 0, .05), esc=LAB), q('el_quieto', -4, x=(.92, 0, .0), esc=GOLD), q('hu_quieto', -14, x=(2.72, 0, -.05), esc=HUSKY)], C(-.02, 1.27, 0, 9.9, 20.0, 2), (2304, 940)),
 trio=([q('ant_hoy', 12, x=(-2.70, 0, .0), esc=HOY), q('brujo', 6, x=(-.86, 0, .05), esc=LAB), q('el_quieto', -6, x=(1.06, 0, .0), esc=GOLD), q('hu_quieto', -14, x=(2.84, 0, -.05), esc=HUSKY)], C(-.02, 1.30, 0, 9.9, 20.8, 2), (2304, 980)),
 j_antes=([q('ant_hoy', 180, esc=HOY)], JUEGO(), wj), j_ahora=([q('brujo', 180, esc=LAB)], JUEGO(), wj),
 solo=([q('solo', 12)], C(.02, 1.25, 0, 8.6, 26, 1), w3), solo_l=([q('solo', -76)], C(.06, 1.25, 0, 8.6, 26, 2), w3), solo_e=([q('solo', 198)], C(-.06, 1.22, 0, 8.6, 26, 8), w3),
 cara=([q('f_calma', 14)], C(.04, 2.00, 0, 4.2, 21, 1), w4), oreja=([q('solo', -62)], C(-.18, 2.00, 0, 4.5, 21, 3), w4), pecho=([q('f_calma', -14)], C(.02, 1.40, .2, 4.2, 21, 2), w4), cola=([q('solo', 140)], C(-.10, 1.24, -.1, 4.9, 21, 6), w4),
 **{n: ([q(n, g)], C(.0, 2.00, 0, 5.3, 16.4, 0), w6) for n, g in (('f_calma', 6), ('f_contento', -6), ('f_hambre', 6), ('f_pena', 4), ('f_alerta', 6), ('f_bravo', 10))},
 pelajes=([q('solo', 8, x=(-2.35, 0, 0)), q('amarillo', 0, x=(0, 0, .05)), q('negro', -8, x=(2.35, 0, 0))], C(0, 1.27, 0, 10.2, 20.0, 1), (2304, 940)),
 secreto=([q('secreto', -14, x=(.35, 0, .15))], C(-.55, 1.12, .2, 8.6, 20.5, 2), ANCHA),
 c_br=([q('brujo', 8)], C(-.12, 1.42, 0, 9.5, 26, 1), w9), c_br_e=([q('brujo', 196)], C(.10, 1.40, 0, 9.5, 26, 8), w9), hechiza=([q('hechiza', 2)], C(.30, 1.52, 0, 10.6, 26, 1), w9),
 c_ch=([q('chaman', 10)], C(-.02, 1.46, 0, 9.8, 26, 1), w9), c_ch_e=([q('chaman', 194)], C(.0, 1.46, 0, 9.8, 26, 8), w9), raices=([q('raices', 2)], C(.02, 1.50, 0, 10.6, 26, 3), w9),
 c_ra=([q('rastreador', 10)], C(-.04, 1.34, 0, 9.3, 26, 1), w9), c_ra_e=([q('rastreador', 192)], C(.0, 1.34, 0, 9.3, 26, 8), w9), dispara=([q('dispara', 46, x=(-.45, 0, -.2))], C(.22, 1.36, 0, 10.2, 26, 2), w9),
 b_sombrero=([q('brujo', -4)], C(.10, 2.36, 0, 5.0, 21, 10), w4), b_baculo=([q('brujo', 6)], C(-.98, 2.10, .3, 4.0, 20, 2), w4), b_libro=([q('brujo', 24)], C(-.26, .94, .3, 3.5, 20, 4), w4), b_bota=([q('brujo', -14)], C(.10, .20, .2, 3.9, 20, 10), w4),
 h_mascara=([q('chaman', 4)], C(.03, 2.42, 0, 5.0, 21, 1), w4), h_raiz=([q('chaman', 8)], C(-.92, 1.80, .3, 4.2, 21, 2), w4), h_collar=([q('chaman', 0)], C(.02, 1.50, .4, 3.4, 20, 2), w4), h_tambor=([q('chaman', 186)], C(.03, 1.38, -.3, 4.4, 20, 6), w4),
 s_gorra=([q('rastreador', -6)], C(.04, 2.14, 0, 4.7, 21, 14), w4), s_trabuco=([q('rastreador', 64)], C(.06, 1.26, .6, 5.5, 21, 3), w4), s_lupa=([q('rastreador', -14)], C(.50, 1.50, .4, 3.9, 20, 2), w4), s_hueso=([q('rastreador', 184)], C(.0, 1.36, -.3, 4.8, 21, 8), w4))
JUNTOS = ('trio', 'duo', 'pelajes')
def toma(modelos, cam, W, H, ss=2, abre=2.0, radio=3.7, migas=90, puntos=(), l=None, pies=None, sin=(), **k):
    """modelos: dict(m, giro, x, esc, tono). Devuelve la foto con el cerro, la noche y las migas de luna en el aire."""
    a = modelos[0]['m']; sola = len(modelos) < 2 and not modelos[0].get('x') and a not in ('hechiza', 'raices', 'dispara', 'secreto'); c = [(K.fondo(sola if pies is None else pies, sin), 0)]
    if migas: c.append((K.aire(migas), 0))
    P = list(puntos) + ([] if sin else [K.FAROL])
    for z in modelos: c.append((F.pon(F.abre(F.TMP + f'/M/{z["m"]}.npz'), z.get('giro', 0), z.get('esc', 1), z.get('x', (0, 0, 0)), z.get('tono', 1.0)), 1))
    if a == 'hechiza': P += [(V(1.35, 1.8, .9), 'b488ff', .9, 1.5, True)]
    if a == 'secreto': P += [(V(1.35, 1.1, 1.1), 'd8ffa0', .8, 1.5, True), (V(1.9, 1.2, .9), '9fe4ff', .5, 1.4, True)]
    if a == 'dispara': P += [(V(.9, 1.35, 1.0), 'ffd27a', .9, 1.5, True)]
    lu = (10.0, 5.2, 7.4) if a == 'secreto' else None
    return F.foto(c, cam, W, H, l or K.luces(), ss=ss, fondo=k.pop('cielo', None) or K.cielo(lu), abre=abre, centro=(0, 1.4, 0), radio=radio, niebla=K.NIEBLA, glow=.55, satura=1.07, contraste=1.05, puntos=P, **k)
def saca(a):
    n, e = a; mo, cam, (W, H) = T[n]; ju = n in JUNTOS; im = toma(mo, cam, round(W*e), round(H*e), migas=0 if (W, H) == w4 or n[:2] == 'j_' else 30 if n[:2] == 'f_' else 90, radio=4.9 if ju else 3.7, sin=('cosas',) if ju else ()); im.save(F.TMP + f'/S/{n}.png'); return n
if __name__ == '__main__':
    if sys.argv[1] == 'lista': print(*sorted({z['m'] for t in T.values() for z in t[0]} | {'heroe'})); sys.exit()
    e = float(sys.argv[1]); N = sys.argv[2:] or list(T); [K.fondo(*p) for p in ((True,), (False,), (False, ('cosas',)))]
    with ProcessPoolExecutor(4) as ex: [None for _ in ex.map(saca, [(n, e) for n in N])]
    from PIL import Image
    if e < 1:
        x = y = h = 0; o = Image.new('RGB', (1900, 5000))
        for n in N:
            i = Image.open(F.TMP + f'/S/{n}.png')
            if x + i.width > 1900: x = 0; y += h; h = 0
            o.paste(i, (x, y)); x += i.width; h = max(h, i.height)
        o.crop((0, 0, 1900, y + h)).save(F.TMP + '/tira.jpg', quality=90)
