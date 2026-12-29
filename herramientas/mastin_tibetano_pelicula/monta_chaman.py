"""El video del Chamán del Mastín tibetano ya en el juego: las escenas de escenas_chaman.py con los botones de verdad (arte/hud/habilidad_ch_*.png) y qué hace cada uno. Usa el montaje de
monta_previa.py.
    python3 monta_chaman.py salida.mp4 [crf]   ·   --foto=h_agua:3.2,h_ojos:4.9 salida.jpg   ·   --resumen (el título y la última pantalla, en /tmp/peli/resumen.jpg)
Antes: escenas_chaman.py y filmar."""
import math, sys
import cv2, numpy as np
from PIL import Image, ImageDraw
import monta_previa as M
from monta_previa import letra, lienzo, chico, con_sombra, simbolo, texto, np4, poner, suave, mano, W, H, ORO, BLANCO, CREMA, NOCHE, RAIZ
from monta_previa_b import pastilla, RAMA
def dibujo(n, L, pasiva=False): im = Image.open(f"{RAIZ}/arte/hud/{'pasiva' if pasiva else 'habilidad'}_ch_{n}.png").convert('RGBA'); return im.resize((L, int(L*im.height/im.width)), Image.LANCZOS)
def cara(n, L, on=True):
    im = Image.open(f'{RAIZ}/arte/hud/cara_{n}.png').convert('RGBA').resize((L, L), Image.LANCZOS); a = np.array(im).astype(np.float32); a[..., :3] *= 1.1 if on else .34; return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
def boton(n, prendido, pasiva=False, L=104):
    d = dibujo(n, L, pasiva); im = Image.new('RGBA', (L + 36, d.height + 36))
    if prendido: al = np.zeros((im.height, im.width), np.float32); al[18:18 + d.height, 18:18 + L] = np.array(d.split()[3]); al = np.clip(cv2.GaussianBlur(al, (0, 0), 9)*1.7, 0, 255).astype(np.uint8); fo = Image.new('RGBA', im.size, (255, 246, 190, 255)); fo.putalpha(Image.fromarray(al)); im.alpha_composite(fo)
    im.alpha_composite(d, (18, 18)); return im if prendido else con_sombra(im, 5, .6)
TOT = ('totem_agua', 'totem_fuego', 'totem_tierra', 'totem_tormenta'); NB = {'totem_agua': 'Tótem de agua', 'totem_fuego': 'Tótem de fuego', 'totem_tierra': 'Tótem de tierra', 'totem_tormenta': 'Tótem de tormenta', 'aguila': 'Águila', 'yak': 'Yak', 'zorro': 'Zorro', 'ballena': 'Ballena', 'estampida': 'Estampida',
      'gran_espiritu': 'Gran espíritu', 'cuervo': 'Cuervo', 'raton': 'Ratón', 'sombra': 'Sombra clavada', 'hilo': 'Hilo maldito', 'lechuza': 'Lechuza'}
# escena: desde, hasta, botones [(segundo, cuál)], (rama, ¿definitiva?, nombre), [(desde, hasta, qué hace)], mezcla (desde, a, b)
G = {
 'h_jugando': (.30, 13.3, [], (None, False, ''), [(.45, 2.5, 'Así se juega, con los botones de verdad'), (2.95, 4.7, 'Cada mezcla enciende una cara del tótem'), (9.3, 10.6, 'Con las tres, la definitiva está lista'), (10.9, 13.2, '¡Estampida!')], None),
 'h_agua': (.30, 5.4, [(.55, 'totem_agua'), (3.65, 'totem_agua')], ('totem', False, 'Tótem de agua'), [(.4, 3.5, 'Moja a los enemigos y cura al que esté peor'), (3.65, 5.4, 'Tócalo de nuevo: vuelve, y cura más')], None),
 'h_fuego': (.30, 5.9, [(.55, 'totem_fuego'), (3.65, 'totem_fuego')], ('totem', False, 'Tótem de fuego'), [(.4, 3.5, 'Los golpes de tu grupo queman'), (3.65, 5.9, 'Al volver deja un camino de fuego')], None),
 'h_tierra': (.30, 5.1, [(.55, 'totem_tierra'), (3.15, 'totem_tierra')], ('totem', False, 'Tótem de tierra'), [(.4, 3.0, 'Le pone un escudo de piedra a tu grupo'), (3.15, 5.1, 'Al volver los trae arrastrando')], None),
 'h_tormenta': (.30, 5.5, [(.55, 'totem_tormenta'), (4.15, 'totem_tormenta')], ('totem', False, 'Tótem de tormenta'), [(.4, 4.0, 'Les tira un rayo cada segundo'), (4.15, 5.5, 'Al volver los aturde')], None),
 'h_gran': (.42, 5.4, [(.65, 'gran_espiritu')], ('totem', True, 'Gran espíritu'), [(.5, 2.5, 'Levanta a los compañeros caídos'), (2.6, 5.4, 'Por 4 segundos nadie de tu grupo puede caer')], None),
 'h_corriente': (.10, 3.5, [(.30, 'aguila')], (None, False, ''), [], (1.18, 'agua', 'rayo', 'CORRIENTE', 'les pega a todos los mojados')),
 'h_estallido': (.10, 3.4, [(.30, 'aguila')], (None, False, ''), [], (1.18, 'fuego', 'rayo', 'ESTALLIDO', 'salen volando')),
 'h_iman': (.10, 3.4, [(.30, 'aguila')], (None, False, ''), [], (1.18, 'tierra', 'rayo', 'IMÁN', 'los junta en el medio')),
 'h_barro': (.10, 3.2, [(.30, 'yak')], (None, False, ''), [], (.95, 'agua', 'tierra', 'BARRO', 'quedan pegados al suelo')),
 'h_lava': (.10, 3.5, [(.30, 'yak')], (None, False, ''), [], (.95, 'fuego', 'tierra', 'LAVA', 'el suelo los quema')),
 'h_vapor': (.10, 3.3, [(.30, 'zorro')], (None, False, ''), [], (.90, 'agua', 'fuego', 'VAPOR', 'no le aciertan a nadie')),
 'h_gigante': (.10, 3.2, [(.40, 'yak')], (None, False, ''), [], (.90, 'tierra', 'tierra', '¡GIGANTE!', 'el mismo elemento dos veces')),
 'h_zorro': (.30, 3.1, [(.45, 'zorro')], ('espiritu', False, 'Zorro de fuego'), [(.4, 3.1, 'Salta de uno a otro, hasta tres')], None),
 'h_yak': (.30, 2.9, [(.45, 'yak')], ('espiritu', False, 'Yak de tierra'), [(.4, 2.9, 'Embiste derecho y se los lleva')], None),
 'h_ballena': (.30, 3.9, [(.45, 'ballena')], ('espiritu', False, 'Ballena'), [(.4, 3.9, 'Les cae encima, y cura a tu grupo')], None),
 'h_aguila': (.30, 2.9, [(.45, 'aguila')], ('espiritu', False, 'Águila del trueno'), [(.4, 2.9, 'La que más pega. Los aturde')], None),
 'h_estampida': (.70, 4.7, [(1.15, 'estampida')], ('espiritu', True, 'Estampida'), [(.8, 4.7, 'Pasan los cuatro animales juntos')], None),
 'h_cuervo': (.30, 6.0, [(.45, 'cuervo')], ('maldicion', False, 'Cuervo en la cabeza'), [(.4, 6.0, 'Lo pica cada vez que ataca')], None),
 'h_raton': (.30, 4.7, [(.45, 'raton'), (2.15, 'yak')], ('maldicion', False, 'Vuélvete ratón'), [(.4, 2.1, 'Por 3 segundos no puede atacar'), (2.2, 4.7, 'Y si lo choca el yak…')], None),
 'h_sombra': (.30, 6.0, [(.45, 'sombra')], ('maldicion', False, 'Sombra clavada'), [(.4, 6.0, 'Te quiere seguir, y su sombra no lo deja')], None),
 'h_hilo': (.30, 5.8, [(.45, 'hilo'), (2.35, 'totem_agua'), (3.55, 'aguila')], ('maldicion', False, 'Hilo maldito'), [(.4, 2.9, 'Ata a cuatro enemigos'), (3.0, 5.8, 'Lo que le pasa a uno, les pasa a todos')], None),
 'h_ojos': (2.65, 7.0, [(3.55, 'lechuza')], ('maldicion', True, 'Ojos de la lechuza'), [(2.75, 7.0, 'Revienta todas las maldiciones juntas')], None),
 'h_vuelta': (.30, 4.5, [(.70, '*vuelta')], ('pasiva', False, 'Vuelta del otro lado'), [(.4, 4.5, 'Si caes, te levantas solo')], None),
 'h_luz': (.42, 4.4, [(1.30, '*paso')], ('pasiva', False, 'Paso de espíritu'), [(.5, 4.4, 'Con poca vida te vuelves luz y corres más')], None),
 'h_malditos': (.40, 8.7, [], (None, False, ''), [(.5, 4.9, 'Dos maldiciones en el mismo enemigo\ntambién encienden una cara'), (5.6, 8.6, 'Y la lechuza las revienta')], None)}
CORRE = {'h_ojos': 330, 'h_gran': 0}
def cartel(rama, definitiva, t):
    n, c = RAMA[rama]; A = pastilla(n, c); B = pastilla('DEFINITIVA', ORO, (60, 34, 10)) if definitiva else None; T = texto(t, 44, BLANCO, 900); im = Image.new('RGBA', (max(T.width, A.width + (B.width if B else 0) + 40), 150)); im.alpha_composite(A, (12, 2))
    if B: im.alpha_composite(B, (12 + A.width + 8, 2))
    im.alpha_composite(T, (0, 52)); return im
def renglones(t, tam=28):
    L = [texto(q, tam, CREMA, 700) for q in t.split('\n')]; im = Image.new('RGBA', (max(q.width for q in L), 36*(len(L) - 1) + L[0].height))
    for i, q in enumerate(L): im.alpha_composite(q, (0, 36*i))
    return im
class Capa:
    def __init__(s, n):
        s.desde, s.hasta, s.toques, T, S, mz = G[n]; s.n = n; v = []
        for _, q in s.toques:
            if q not in v: v.append(q)
        s.v = v; s.B = [(np4(boton(q.strip('*'), False, q[0] == '*')), np4(boton(q.strip('*'), True, q[0] == '*')), np4(texto('Funciona sola' if q[0] == '*' else NB[q], 21, BLANCO, 800))) for q in v]
        s.T = np4(cartel(*T)) if T[0] else None; s.S = [(a, b, np4(renglones(t, 28 if T[0] else 34))) for a, b, t in S]; s.mz = (mz[0], np4(M.suma(*mz[1:]))) if mz else None
        if not hasattr(Capa, 'mano'): Capa.mano = np4(mano())
    def pinta(s, cu, t):
        nb = len(s.B); X = [W/2 + CORRE.get(s.n, 0) + (i - (nb - 1)/2)*196 for i in range(nb)]; Y = H - 74
        for i, (ap, pr, tx) in enumerate(s.B):
            k = 1.0; hun = 0.0
            for tt, q in s.toques:
                if q == s.v[i] and -.02 <= t - tt < .7: hun = 1 - (t - tt)/.7; k = 1 - .12*math.exp(-(t - tt)*14) + .12*suave((t - tt)/.12)*(1 - suave((t - tt - .12)/.5))
            poner(cu, ap, X[i], Y, 1, k); poner(cu, pr, X[i], Y, min(1, hun*1.6), k)
            for tt, q in s.toques:
                if q == s.v[i] and 0 <= t - tt < .45: u = (t - tt)/.45; cv2.circle(cu, (int(X[i]), int(Y - 2)), int(50 + 36*suave(u)), (255, 226, 130), max(1, int(7*(1 - u))), cv2.LINE_AA)
            poner(cu, tx, X[i], Y - 74, .98)
        for tt, q in s.toques:
            d = t - tt
            if -.55 < d < .55 and q[0] != '*': u = suave((d + .55)/.45) if d < 0 else 1 - suave((d - .12)/.40); x = X[s.v.index(q)]; poner(cu, Capa.mano, x + 26 + 46*(1 - u), Y + 42 + 60*(1 - u) - (7 if -.03 < d < .10 else 0), min(1, u*1.5))
        y = 26
        if s.T is not None: u = suave((t - s.desde - .06)/.24); poner(cu, s.T, 34 + s.T.shape[1]/2 - 26*(1 - u), 22 + s.T.shape[0]/2, u); y = 124
        for a, b, im in s.S:
            if a <= t <= b + .2:
                u = suave((t - a)/.22)*suave((b + .16 - t)/.15)
                if s.T is None: poner(cu, im, W/2, 60 + im.shape[0]/2, u)                 # con la pantalla de juego puesta: al medio, arriba, que ahí no tapa nada
                else: poner(cu, im, 38 + im.shape[1]/2 - 18*(1 - suave((t - a)/.22)), y + im.shape[0]/2, u)
        if s.mz and t >= s.mz[0]: u = min(1, (t - s.mz[0])/.10); poner(cu, s.mz[1], W/2, 106, u, 1 + .32*math.exp(-(t - s.mz[0])*13))
        return cu
TODAS = [('Tótems', 'totem', [('totem_agua', 'Tótem de agua'), ('totem_fuego', 'Tótem de fuego'), ('totem_tierra', 'Tótem de tierra'), ('totem_tormenta', 'Tótem de tormenta'), ('gran_espiritu', 'Gran espíritu')], ('vuelta', 'Vuelta del otro lado')),
         ('Espíritus', 'espiritu', [('zorro', 'Zorro de fuego'), ('yak', 'Yak de tierra'), ('ballena', 'Ballena'), ('aguila', 'Águila del trueno'), ('estampida', 'Estampida')], ('paso', 'Paso de espíritu')),
         ('Maldiciones', 'maldicion', [('cuervo', 'Cuervo en la cabeza'), ('raton', 'Vuélvete ratón'), ('sombra', 'Sombra clavada'), ('hilo', 'Hilo maldito'), ('lechuza', 'Ojos de la lechuza')], ('mas', 'Maldición sobre maldición'))]
def titulo():
    a, b = texto('El Chamán, ya en el juego', 68, ORO, 900, borde=4), texto('Mastín tibetano  ·  15 habilidades y 3 pasivas', 33, BLANCO, 700); im = Image.new('RGBA', (max(a.width, b.width), 200)); im.alpha_composite(a, ((im.width - a.width)//2, 0)); im.alpha_composite(b, ((im.width - b.width)//2, 124)); return np4(im)
def resumen(w=W, h=H):
    """La última pantalla: las quince con su ícono, y las tres pasivas."""
    im = Image.new('RGBA', (W, H), (*NOCHE, 255)); d = ImageDraw.Draw(im)
    for y in range(H): d.line((0, y, W, y), fill=(int(20 + 22*y/H), int(26 + 20*y/H), int(52 + 30*y/H), 255))
    T = texto('Sus 15 habilidades y sus 3 pasivas', 42, ORO, 900); im.alpha_composite(T, ((W - T.width)//2, 6))
    for k, (n, rama, L, P) in enumerate(TODAS):
        x = 34 + 409*k; c = RAMA[rama][1]; lz, dd = lienzo(394, 616); dd.rounded_rectangle((0, 0, 787, 1231), 44, fill=(255, 255, 255, 18), outline=(*c, 255), width=5); im.alpha_composite(chico(lz), (x, 82)); q = texto(n, 30, tuple(min(255, int(v*.55 + 125)) for v in c), 900); im.alpha_composite(q, (x + (394 - q.width)//2, 84))
        for i, (ic, nom) in enumerate(L):
            y = 140 + 88*i; im.alpha_composite(boton(ic, False, False, 74), (x + 8, y - 12)); t = texto(nom, 25 if k < 2 else 23, ORO if i == 4 else BLANCO, 800); im.alpha_composite(t, (x + (108 if k < 2 else 102), y + (4 if i == 4 else 16)))
            if i == 4: p = pastilla('DEFINITIVA', ORO, (60, 34, 10)); im.alpha_composite(p.resize((int(p.width*.82), int(p.height*.82)), Image.LANCZOS), (x + 122, y + 50))
        im.alpha_composite(boton(P[0], False, True, 62), (x + 14, 594)); t = texto(P[1], 19 if k == 2 else 23, CREMA, 700); im.alpha_composite(t, (x + (100 if k < 2 else 92), 624 if k < 2 else 627))
    return np.array(im.convert('RGB'))
ORDEN = ['h_jugando', 'h_agua', 'h_fuego', 'h_tierra', 'h_tormenta', 'h_zorro', 'h_yak', 'h_ballena', 'h_aguila', 'h_corriente', 'h_estallido', 'h_iman', 'h_barro', 'h_lava', 'h_vapor', 'h_gigante', 'h_cuervo', 'h_raton', 'h_sombra', 'h_hilo', 'h_gran', 'h_estampida', 'h_ojos', 'h_vuelta', 'h_luz', 'h_malditos']
M.G = {n: (G[n][0], G[n][1], None, None, None, None) for n in ORDEN}; M.ORDEN = ORDEN; M.MUSICA = [('jefe.ogg', ''), ('bosque.ogg', 'h_agua'), ('montana.ogg', 'h_corriente'), ('bosque.ogg', 'h_cuervo'), ('jefe.ogg', 'h_gran')]; M.Capa, M.titulo, M.resumen, M.N_RES = Capa, titulo, resumen, 210
if __name__ == '__main__':
    if '--resumen' in sys.argv: c = np.full((H, W, 3), (70, 90, 60), np.uint8); poner(c, titulo(), W/2, H/2 - 10); cv2.imwrite('/tmp/peli/resumen.jpg', cv2.cvtColor(np.vstack([c, resumen()]), cv2.COLOR_RGB2BGR)); sys.exit()
    fo = [a[7:] for a in sys.argv if a.startswith('--foto=')]; ar = [a for a in sys.argv[1:] if not a.startswith('--')]
    if fo: M.fotos(fo[0], ar[0])
    else: M.main(ar[0], ar[1] if len(ar) > 1 else '22')
