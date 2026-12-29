"""El segundo video del Chamán nuevo: las siete habilidades que faltaban y las tres pasivas (escenas_previa_b.py). Usa el montaje de monta_previa.py; cambia los carteles y la última pantalla.

    python3 monta_previa_b.py salida.mp4 [crf]   ·   --foto=q_raton:4.2,q_cuervo:3.4 salida.jpg   ·   --resumen (el título y la última pantalla, en /tmp/peli/resumen.jpg)
Antes: escenas_previa_b.py, filmar, e iconos_previa.py."""
import math, sys
import cv2, numpy as np
from PIL import Image, ImageDraw
import monta_previa as M
from monta_previa import letra, lienzo, chico, con_sombra, simbolo, icono, texto, np4, poner, suave, mano, W, H, ORO, BLANCO, CREMA, NOCHE, COL
COL.update(vida=(96, 224, 110), pasiva=(150, 164, 206))
RAMA = dict(totem=('TÓTEM', (206, 122, 44)), espiritu=('ESPÍRITU', (40, 138, 226)), maldicion=('MALDICIÓN', (188, 48, 164)), pasiva=('PASIVA', (92, 108, 156)))
def redondo(im): k = Image.new('L', (im.width*4, im.height*4)); ImageDraw.Draw(k).ellipse((8, 8, im.width*4 - 9, im.height*4 - 9), fill=255); k = k.resize(im.size, Image.LANCZOS); a = np.array(im); a[..., 3] = np.minimum(a[..., 3], np.array(k)); return Image.fromarray(a)
def boton(ic, el, prendido, r=54, borde=None):
    """Como el de monta_previa, y además los que llenan el redondel (la lechuza, el Gran espíritu) y el hexágono de las pasivas."""
    L = r*2 + 28; im, d = lienzo(L, L); c = COL[el]; s = L*2; m = 26; q = {'lechuza': 1.80, 'gran': 1.80, 'totem': 1.55, 'sombra': 1.50, 'raton': 1.46, 'cuervo': 1.50}.get(ic, 1.38)
    fo = (*([int(x*.45 + 20) for x in c] if prendido else NOCHE), 235); bo = (*(c if not prendido else (255, 255, 255)), 255)
    if el == 'pasiva': P = [(s/2 + (s/2 - m)*math.cos(math.radians(60*i - 90)), s/2 + (s/2 - m)*math.sin(math.radians(60*i - 90))) for i in range(6)]; d.polygon(P, fill=fo); d.line(P + P[:2], fill=bo, width=11, joint='curve')
    else: d.ellipse((m, m, s - m, s - m), fill=fo, outline=bo, width=11)
    im = chico(im); q = int(r*q); I = icono(ic, q) if not ic.startswith('p_') else dibujo(ic, q)
    if ic in ('lechuza', 'gran'): I = redondo(I)
    im.alpha_composite(I, ((L - q)//2, (L - q)//2))
    if ic in ('lechuza', 'gran'): im2, d2 = lienzo(L, L); d2.ellipse((m, m, s - m, s - m), outline=bo, width=11); im.alpha_composite(chico(im2))
    if ic == 'totem': im.alpha_composite(simbolo(el, int(r*.74)), (L - int(r*.93), L - int(r*.96)))
    if borde: im2, d2 = lienzo(L, L); d2.ellipse((m - 12, m - 12, s - m + 12, s - m + 12), outline=(*borde, 255), width=8); im.alpha_composite(chico(im2))
    return con_sombra(im, 6, .6)
def dibujo(n, L):
    """Los signos de las tres pasivas."""
    im, d = lienzo(L, L); s = L*2; k = lambda P: [(s*x, s*y) for x, y in P]
    if n == 'p_vuelve':                                                                    # un corazón con la flecha hacia arriba
        c = (255, 92, 110, 255); d.ellipse((s*.20, s*.30, s*.52, s*.62), fill=c); d.ellipse((s*.48, s*.30, s*.80, s*.62), fill=c); d.polygon(k([(.225, .53), (.775, .53), (.50, .86)]), fill=c); d.polygon(k([(.50, .10), (.70, .36), (.575, .36), (.575, .64), (.425, .64), (.425, .36), (.30, .36)]), fill=(255, 255, 255, 255), outline=(60, 20, 50, 255), width=5)
    if n == 'p_luz':                                                                       # una huella de luz con la estela
        c = (120, 230, 255, 255); d.ellipse((s*.42, s*.48, s*.78, s*.80), fill=c)
        for x, y in ((.40, .38), (.55, .28), (.71, .32), (.83, .44)): d.ellipse((s*(x - .075), s*(y - .095), s*(x + .075), s*(y + .095)), fill=c)
        for i, y in enumerate((.46, .60, .74)): d.line(k([(.10 + .04*(i % 2), y), (.34, y)]), fill=(255, 255, 255, 230), width=9)
    if n == 'p_mas':                                                                       # tres calaveritas, cada una más grande
        for x, y, r in ((.22, .66, .11), (.45, .58, .145), (.735, .47, .19)):
            d.ellipse((s*(x - r), s*(y - r), s*(x + r), s*(y + r*.80)), fill=(255, 190, 250, 255)); d.rounded_rectangle((s*(x - r*.55), s*(y + r*.40), s*(x + r*.55), s*(y + r*1.18)), s*r*.22, fill=(255, 190, 250, 255))
            for sg in (1, -1): d.ellipse((s*(x + sg*r*.42 - r*.26), s*(y - r*.12 - r*.28), s*(x + sg*r*.42 + r*.26), s*(y - r*.12 + r*.30)), fill=(80, 10, 80, 255))
    return chico(im)
def pastilla(t, c, tinta=(255, 255, 255)):
    f = letra(36, 900); an = int(f.getlength(t)) + 44; im = Image.new('RGBA', (an, 58)); d = ImageDraw.Draw(im); d.rounded_rectangle((2, 2, an - 3, 55), 26, fill=(*c, 255), outline=(26, 18, 40, 255), width=5); d.text((an/2, 28), t, font=f, fill=(*tinta, 255), anchor='mm'); return con_sombra(im.resize((an*2//4, 58*2//4), Image.LANCZOS), 4, .5)
def renglones(t):
    L = [texto(q, 28, CREMA, 700) for q in t.split('\n')]; im = Image.new('RGBA', (max(q.width for q in L), 36*(len(L) - 1) + L[0].height))
    for i, q in enumerate(L): im.alpha_composite(q, (0, 36*i))
    return im
def titular(rama, definitiva, t):
    """De qué rama es, si es la definitiva, y su nombre."""
    n, c = RAMA[rama]; A = pastilla(n, c); B = pastilla('DEFINITIVA', ORO, (60, 34, 10)) if definitiva else None; T = texto(t, 44, BLANCO, 900); im = Image.new('RGBA', (max(T.width, A.width + (B.width + 8 if B else 0)) + 10, 110)); im.alpha_composite(A, (12, 2))
    if B: im.alpha_composite(B, (12 + A.width + 8, 2))
    im.alpha_composite(T, (0, 26)); return im

# ------------------------------------------------------------------ el guion de los textos: escena: desde, hasta, botones, titular, [(desde, hasta, qué hace)]
TO, YA = ('totem', 'rayo', 'Tótem de tormenta'), ('yak', 'tierra', 'Yak')
G = {'q_tormenta': (.27, 6.4, [TO], ('totem', False, 'Tótem de tormenta'), [(.35, 4.15, 'Les tira rayos a los que están cerca'), (4.25, 6.4, 'Al recogerlo, los deja aturdidos')]),
     'q_gran': (.42, 6.6, [('gran', 'vida', 'Gran espíritu')], ('totem', True, 'Gran espíritu'), [(.5, 2.95, 'Levanta a los compañeros caídos'), (3.05, 6.6, 'Por unos segundos, nadie de su grupo puede caer')]),
     'q_ballena': (.27, 4.5, [('ballena', 'agua', 'Ballena')], ('espiritu', False, 'Ballena'), [(.35, 4.5, 'Cae encima de los enemigos y cura a los compañeros')]),
     'q_cuervo': (.27, 6.7, [('cuervo', 'sombra', 'Cuervo')], ('maldicion', False, 'Cuervo en la cabeza'), [(.35, 2.55, 'Se le para encima al enemigo…'), (2.65, 6.7, '…y lo pica cada vez que ataca')]),
     'q_raton': (.27, 6.2, [('raton', 'sombra', 'Ratón'), YA], ('maldicion', False, 'Vuélvete ratón'), [(.35, 3.15, 'Por 3 segundos no puede atacar'), (3.25, 6.2, 'Si el yak lo choca, sale volando como pelota')]),
     'q_sombra': (.27, 6.3, [('sombra', 'sombra', 'Sombra clavada')], ('maldicion', False, 'Sombra clavada'), [(.35, 2.25, 'Le clava la sombra al suelo…'), (2.35, 6.3, '…y no puede irse de ahí')]),
     'q_lechuza': (1.45, 6.0, [('lechuza', 'sombra', 'Ojos de la lechuza')], ('maldicion', True, 'Ojos de la lechuza'), [(1.52, 3.75, 'Revienta todas las maldiciones de una vez'), (3.85, 6.0, 'Con más maldiciones encima, más le duele')]),
     'q_vuelve': (.27, 5.7, [('p_vuelve', 'pasiva', 'Funciona sola')], ('pasiva', False, 'Vuelta del otro lado'), [(.35, 5.7, 'Si cae, se levanta solo')]),
     'q_luz': (.42, 5.0, [('p_luz', 'pasiva', 'Funciona sola')], ('pasiva', False, 'Paso de espíritu'), [(.5, 5.0, 'Con poca vida se vuelve luz y corre más rápido')]),
     'q_mas': (1.35, 6.7, [('p_mas', 'pasiva', 'Funciona sola')], ('pasiva', False, 'Maldición sobre maldición'), [(1.42, 6.7, 'Cada maldición distinta hace\nque las otras duelan más')])}
A_LA_DERECHA = ('q_sombra', 'q_lechuza')                                                                          # donde el cartel taparía una cabeza
CORRE = {'q_lechuza': -330, 'q_mas': -340}                                                                          # y donde el botón taparía la sombra
CUANDO = {'q_vuelve': [3.90], 'q_luz': [1.75], 'q_mas': [2.18, 4.03, 5.73]}                                              # en qué segundo se enciende la pasiva
class Capa(M.Capa):
    def __init__(s, n):
        s.desde, s.hasta, B, T, S = G[n]; s.toques = M.e(n)['botones']; s.B = [(np4(boton(i, c, False)), np4(boton(i, c, True)), np4(texto(t, 21, BLANCO, 800))) for i, c, t in B]; s.col = [COL[c] for _, c, _ in B]; s.T = np4(titular(*T)); s.S = [(a, b, np4(renglones(t))) for a, b, t in S]; s.solas = CUANDO.get(n, []); s.corre = CORRE.get(n, 0); ancho = max([s.T.shape[1]] + [q[2].shape[1] for q in s.S]); s.x = lambda w: W - 22 - ancho if n in A_LA_DERECHA else 30
        if not hasattr(Capa, 'mano'): Capa.mano = np4(mano())
    def pinta(s, cu, t):
        nb = len(s.B); X = [W/2 + s.corre + (i - (nb - 1)/2)*190 for i in range(nb)]; Y = H - 74; luces = s.toques + [(q, 0) for q in s.solas]
        for i, (ap, pr, tx) in enumerate(s.B):
            k = 1.0; hun = 0.0
            for tt, q in luces:
                if q == i and -.02 <= t - tt < .7: hun = 1 - (t - tt)/.7; k = 1 - .12*math.exp(-(t - tt)*14) + .12*suave((t - tt)/.12)*(1 - suave((t - tt - .12)/.5))
            poner(cu, ap, X[i], Y, 1, k); poner(cu, pr, X[i], Y, min(1, hun*1.6), k)
            for tt, q in luces:
                if q == i and 0 <= t - tt < .45: u = (t - tt)/.45; cv2.circle(cu, (int(X[i]), int(Y)), int(54 + 34*suave(u)), tuple(int(c) for c in s.col[i]), max(1, int(7*(1 - u))), cv2.LINE_AA)
            poner(cu, tx, X[i], Y - 74, .98)
        for tt, q in s.toques:
            d = t - tt
            if -.55 < d < .55: u = suave((d + .55)/.45) if d < 0 else 1 - suave((d - .12)/.40); poner(cu, Capa.mano, X[q] + 26 + 46*(1 - u), Y + 42 + 60*(1 - u) - (7 if -.03 < d < .10 else 0), min(1, u*1.5))
        u = suave((t - s.desde - .06)/.24); poner(cu, s.T, s.x(s.T.shape[1]) + s.T.shape[1]/2 - 26*(1 - u), 22 + s.T.shape[0]/2, u)
        for a, b, im in s.S:
            if a <= t <= b + .2: u = suave((t - a)/.22)*suave((b + .16 - t)/.15); poner(cu, im, s.x(s.T.shape[1]) + im.shape[1]/2 - 18*(1 - suave((t - a)/.22)), 120 + im.shape[0]/2, u)
        return cu
TODAS = [('Tótems', 'totem', [('totem', 'agua', 'Tótem de agua'), ('totem', 'fuego', 'Tótem de fuego'), ('totem', 'tierra', 'Tótem de tierra'), ('totem', 'rayo', 'Tótem de tormenta'), ('gran', 'vida', 'Gran espíritu')]),
         ('Espíritus', 'espiritu', [('zorro', 'fuego', 'Zorro de fuego'), ('yak', 'tierra', 'Yak de tierra'), ('ballena', 'agua', 'Ballena'), ('aguila', 'rayo', 'Águila del trueno'), ('ballena', 'sombra', 'Estampida')]),
         ('Maldiciones', 'maldicion', [('cuervo', 'sombra', 'Cuervo en la cabeza'), ('raton', 'sombra', 'Vuélvete ratón'), ('sombra', 'sombra', 'Sombra clavada'), ('hilo', 'sombra', 'Hilo maldito'), ('lechuza', 'sombra', 'Ojos de la lechuza')])]
def titulo():
    a, b = texto('El Chamán: lo que faltaba', 66, ORO, 900, borde=4), texto('7 habilidades y 3 pasivas', 34, BLANCO, 700); im = Image.new('RGBA', (max(a.width, b.width), 200)); im.alpha_composite(a, ((im.width - a.width)//2, 0)); im.alpha_composite(b, ((im.width - b.width)//2, 122)); return np4(im)
def estampida(L):
    """Los cuatro animales en un solo botón."""
    im = Image.new('RGBA', (L, L)); q = int(L*.52)
    for n, x, y in (('aguila', .5, .24), ('zorro', .24, .52), ('ballena', .76, .50), ('yak', .5, .76)): im.alpha_composite(icono(n, q), (int(L*x - q/2) if 0 <= L*x - q/2 <= L - q else max(0, min(L - q, int(L*x - q/2))), max(0, min(L - q, int(L*y - q/2)))))
    return im
def resumen():
    """La última pantalla: las quince, por rama, con la definitiva abajo, y las tres pasivas."""
    im = Image.new('RGBA', (W, H), (*NOCHE, 255)); d = ImageDraw.Draw(im)
    for y in range(H): d.line((0, y, W, y), fill=(int(20 + 22*y/H), int(26 + 20*y/H), int(52 + 30*y/H), 255))
    T = texto('Las 15 habilidades del Chamán', 44, ORO, 900); im.alpha_composite(T, ((W - T.width)//2, 8))
    for k, (n, rama, L) in enumerate(TODAS):
        x = 34 + 409*k; c = RAMA[rama][1]; lz, dd = lienzo(394, 502); dd.rounded_rectangle((0, 0, 787, 1003), 44, fill=(255, 255, 255, 18), outline=(*c, 255), width=5); im.alpha_composite(chico(lz), (x, 84)); q = texto(n, 30, tuple(min(255, int(v*.55 + 125)) for v in c), 900); im.alpha_composite(q, (x + (394 - q.width)//2, 88))
        for i, (ic, el, nom) in enumerate(L):
            y = 146 + 86*i
            if nom == 'Estampida': b = boton('hilo', el, False, 33); b2, d2 = lienzo(b.width, b.height); s = b.width*2; d2.ellipse((30, 30, s - 30, s - 30), fill=(*NOCHE, 255)); b.alpha_composite(chico(b2)); b.alpha_composite(estampida(56), ((b.width - 56)//2, (b.height - 56)//2))
            else: b = boton(ic, el, False, 33)
            im.alpha_composite(b, (x + 12, y - 4)); t = texto(nom, 25, ORO if i == 4 else BLANCO, 800); im.alpha_composite(t, (x + 104, y + (4 if i == 4 else 16)))
            if i == 4: p = pastilla('DEFINITIVA', ORO, (60, 34, 10)); im.alpha_composite(p.resize((int(p.width*.82), int(p.height*.82)), Image.LANCZOS), (x + 118, y + 50))
    for k, (ic, t) in enumerate((('p_vuelve', 'Si cae, se levanta solo'), ('p_luz', 'Con poca vida se vuelve luz'), ('p_mas', 'Las maldiciones se suman'))): x = 34 + 409*k; im.alpha_composite(boton(ic, 'pasiva', False, 27), (x + 4, 604)); q = texto(t, 20, CREMA, 700); im.alpha_composite(q, (x + 80, 624))
    Q = texto('En la barra caben 4 habilidades y 2 pasivas', 20, BLANCO, 700); im.alpha_composite(Q, ((W - Q.width)//2, 676)); return np.array(im.convert('RGB'))
M.G = {n: (q[0], q[1], None, None, None, None) for n, q in G.items()}; M.ORDEN = list(G); M.MUSICA = [('bosque.ogg', ''), ('jefe.ogg', 'q_cuervo'), ('montana.ogg', 'q_vuelve')]; M.Capa, M.titulo, M.resumen, M.N_RES = Capa, titulo, resumen, 240
if __name__ == '__main__':
    if '--resumen' in sys.argv: c = np.full((H, W, 3), (70, 90, 60), np.uint8); poner(c, titulo(), W/2, H/2 - 10); cv2.imwrite('/tmp/peli/resumen.jpg', cv2.cvtColor(np.vstack([c, resumen()]), cv2.COLOR_RGB2BGR)); sys.exit()
    fo = [a[7:] for a in sys.argv if a.startswith('--foto=')]; ar = [a for a in sys.argv[1:] if not a.startswith('--')]
    if fo: M.fotos(fo[0], ar[0])
    else: M.main(ar[0], ar[1] if len(ar) > 1 else '22')
