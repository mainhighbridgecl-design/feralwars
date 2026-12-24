"""Láminas de la Hiena Punk: el diseño con sus detalles, los ataques con el estado que pone cada uno y las emociones.

Los números, los estados y cómo se esquiva salen de punk_tabla.py: si wAr cambia uno ahí, la lámina se vuelve a sacar y queda al día.
Uso: python3 herramientas/punk_lamina.py diseno|ataques|emociones [salida.jpg]
"""
import math, multiprocessing as mp, os, sys
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI)
import lamina_personaje as LP
LP.MONT = LP.MONT if os.path.exists(LP.MONT) else os.path.join(os.path.dirname(AQUI), 'juego/fuentes/Montserrat.ttf')
from lamina_personaje import *
import punk_tabla as TB
RAIZ = os.path.dirname(AQUI); GLB = os.environ.get('PUNK', os.path.join(RAIZ, 'arte3d/pruebas/punk/Hiena_punk.glb')); SAL = os.path.join(RAIZ, 'referencias/monstruos'); NOMBRE = 'HIENA PUNK'
rgb = lambda c: tuple(int(c[j:j + 2], 16) for j in (1, 3, 5))
class Hoja_(Lamina):
    """Sin nivel ni rango: eso lo decide wAr."""
    def __init__(s, W, H, bajada): super().__init__(W, H, '', '', bajada); ImageDraw.Draw(s.o).text((28, 18), NOMBRE, font=letra(84, 900), fill=CLARO)
    def ficha(s, x, y, tx, color, tam=26, tinta=(40, 18, 36)):
        """Pastilla de color de un estado. Devuelve dónde termina."""
        f = letra(tam, 750); w = int(ImageDraw.Draw(s.o).textlength(tx, font=f) + tam*1.7); h = int(tam*1.6); k = 3; ma = Image.new('L', (w*k, h*k), 0); ImageDraw.Draw(ma).rounded_rectangle((0, 0, w*k - 1, h*k - 1), h*k//2, fill=255); s.o.paste(rgb(color), (x, y), ma.resize((w, h), Image.LANCZOS)); d = ImageDraw.Draw(s.o); r = tam*.17; d.ellipse((x + tam*.62 - r, y + h/2 - r, x + tam*.62 + r, y + h/2 + r), fill=tinta); d.text((x + tam*1.08, y + h/2), tx, font=f, fill=tinta, anchor='lm'); return x + w
def _foto(a): ruta, luz, w, h, clip, t, giro, alt, dist, foco, k = a; return Foto(ruta, luz, radio=k.pop('radio', 1.9))(w, h, clip, t, giro, alt, dist, foco, **k)
class Hoja:
    """Junta los paneles y los dibuja en paralelo."""
    def __init__(s, H, bajada, glb): s.L = Hoja_(2400, H, bajada); s.glb, s.J, s.P = glb, [], []
    def panel(s, x, y, w, h, clip, t, giro, alt, dist, foco, tx=None, tam=30, borde=0, ruta=None, luz=LUZ_JUEGO, **k): s.J.append((ruta or s.glb, luz, w, h, clip, t, giro, alt, dist, foco, k)); s.P.append((x, y, w, h, tx, borde, tam))
    def dibuja(s, p):
        for im, (x, y, w, h, tx, b, tam) in zip(p.map(_foto, s.J, 1), s.P): s.L.panel(x, y, w, h, im, tx, borde=b, tam=tam)
def diseno(salida, glb):
    NF = [q['name'] for q in Escena(glb).nodos if q['name'].startswith('Fx')]; H = Hoja(2790, 'la más rebelde de la fortaleza, y la más educada. Hecha desde cero', glb); q = ('Idle_loop', .3)
    H.panel(20, 140, 1000, 1000, 'Guardia_loop', .4, -24, 4, 4.7, (.02, .94, .02), radio=2.4, sin=NF)
    x = [1040, 1493, 1946]; w = 434
    for i, (g, a, d, f, tx) in enumerate(((14, 5, 5.0, (0, .97, 0), 'de frente'), (-90, 4, 5.0, (0, .97, -.04), 'de perfil'), (164, 8, 5.0, (0, .97, -.08), 'por atrás'))): H.panel(x[i], 140, w, 490, *q, g, a, d, f, tx, sin=NF)
    for i, (c, t, g, a, d, f, tx, kl) in enumerate((('Idle_loop', .3, -20, 2, 1.12, (-.20, 1.33, .05), 'Pelusa, el buitre calvo', 330), ('Idle_loop', .3, 176, 4, 1.75, (0, .98, -.28), 'su patineta era un cartel', 185), ('Idle_loop', .3, 14, -2, 1.35, (.0, 1.36, .16), 'frenillos hechos con clips', 25))): H.panel(x[i], 650, w, 490, c, t, g, a, d, f, tx, 28, clave=kl, sin=NF)
    H.panel(20, 1160, 780, 560, 'Firma_el_muro', 6.9, -14, 7, 4.6, (-.42, .92, .0), 'firma los muros, y abajo pide perdón', radio=2.6, sin=[n for n in NF if 'Muro' not in n and 'Pared' not in n]); H.panel(820, 1160, 760, 560, 'Cresta_de_Pelusa', 5.9, -10, 6, 2.9, (0, .78, .30), 'le hace una cresta a su mejor amigo', radio=2.2, sin=NF); H.panel(1600, 1160, 780, 560, 'Victoria', 4.3, 10, 4, 4.4, (0, 1.42, .05), 'gana, y el premio es para Pelusa', radio=2.6, sin=NF)
    w = 456; x = [20, 496, 972, 1448, 1924]
    for i, (c, t, g, a, d, f, tx, kl) in enumerate((('Idle_loop', .3, 40, 14, 1.15, (.22, 1.22, .04), 'hombrera de conos', 30), ('Idle_loop', .3, 14, 8, .95, (.36, .17, .06), 'el candado también se ríe', 30), ('Victoria', 7.6, -40, 8, .95, (-.17, .70, .08), 'la tapa dice qué pintura es', 320), ('Bloqueo', 1.5, 0, 6, 1.05, (0, 1.0, .40), 'todo se devuelve el lunes', 10), ('Idle_loop', .3, 4, 6, 1.5, (0, .30, .06), 'dos zapatillas, dos dueños', 25))): H.panel(x[i], 1740, w, 410, c, t, g, a, d, f, tx, 27, clave=kl, sin=NF)
    ImageDraw.Draw(H.L.o).text((30, 2196), 'Las puntas de su cresta avisan: amarillo te frena, rojo te quema, morado te ciega', font=letra(34, 700), fill=LILA, anchor='lm')
    w = 378; E = [('Te_vio', 1.2, 'te vio', 6, 1.40, 2.6, 0), ('Truco', 4.95, '¡le salió!', 30, 1.44, 2.9, 0), ('Cruce', 5.0, 'ternura', 0, 1.12, 2.8, -.06), ('Risa_triste', 4.2, 'llora de risa', 4, 1.36, 2.5, 0), ('Truco', 6.5, '¿un siete?', 16, 1.52, 3.1, -.05), ('Aturdido_loop', .5, 'mareada', 0, 1.36, 2.7, 0)]
    for i, (c, t, tx, g, y, di, fx) in enumerate(E): H.panel(20 + i*(w + 18), 2230, w if i < 5 else 2380 - (20 + 5*(w + 18)), 540, c, t, g, 3, di, (fx, y, .08), tx, 26, sin=NF)
    with mp.get_context('fork').Pool(4) as p: H.dibuja(p)
    H.L.guardar(salida)

# Los ataques salen del video: con el recluta de trapo, el patio y las partículas. (clip, segundo del aviso, segundo en que ya puso su estado)
ATAQUES = [('Candadazo', 1.10, 1.42), ('Vaiven', 1.10, 2.05), ('Rompehuesos', 1.10, 1.44), ('Pintura_en_la_cara', .90, 1.75), ('Firma_pegajosa', .85, 2.60), ('Raya_caliente', 1.00, 1.60), ('Paseo', 1.05, 2.40), ('Candado_al_tobillo', 1.05, 1.75), ('Palanca', 1.05, 1.80),
           ('Patineta_suelta', 1.05, 1.70), ('Derrape', 1.00, 1.50), ('Hoyo_pintado', 1.10, 2.80), ('Carcajada', 2.00, 3.40), ('Bombardeo', 1.10, 2.80), ('Remolino', 1.05, 1.75), ('Globo_de_chicle', 1.90, 2.80), ('Pogo', 1.30, 2.90), ('Obra_maestra', 4.90, 5.60)]
def _escena(a):
    import punk_video as V
    clip, t = a; G = V.guiones(V.tiempos())['ataques']; i = next(k for k, e in enumerate(G) if e['clip'] == clip); return V.Rodaje('ataques', i).cuadro(t, False)
def ataques(salida, glb):
    C, w, h, b = 3, 778, 438, 182; f = (len(ATAQUES) + C - 1)//C; L = Hoja_(2400, 210 + f*(h + b + 24) + 6, '18 ataques: mira el color de la pintura, y mira el piso'); d = ImageDraw.Draw(L.o)
    d.text((32, 158), 'Números de propuesta, en veces su ataque (ATQ). En el recuadro, cómo avisa cada uno y cuánto tiempo te da. Cada color es un estado.', font=letra(30, 500), fill=LILA, anchor='lm')
    with mp.get_context('fork').Pool(4) as p: I = p.map(_escena, [(c, t) for c, a, s in ATAQUES for t in (a, s)], 1)
    for i, (clip, *_r) in enumerate(ATAQUES):
        q = TB.DE[clip]; x, y = 20 + (i % C)*(w + 13), 196 + (i//C)*(h + b + 24); av, im = I[2*i], I[2*i + 1]; k = 3; ma = Image.new('L', (w*k, (h + b)*k), 0); ImageDraw.Draw(ma).rounded_rectangle((0, 0, w*k - 1, (h + b)*k - 1), 26*k, fill=255); L.o.paste((52, 30, 52), (x, y), ma.resize((w, h + b), Image.LANCZOS))
        L.panel(x, y, w, h, im); iw, ih = 238, 134; L.panel(x + 14, y + h - ih - 14, iw, ih, av, r=16, borde=4); L.pastilla(x + 14 + 5, y + h - 14 - 39, f"avisa {TB.num(q['aviso'])} s", 21)
        d.text((x + 24, y + h + 32), f'{i + 1}', font=letra(34, 850), fill=ORO, anchor='lm'); n = d.textlength(f'{i + 1}', font=letra(34, 850)); d.text((x + 24 + n + 14, y + h + 32), q['nombre'], font=letra(34, 800), fill=CLARO, anchor='lm')
        da = 'se acelera sola' if clip == 'Pogo' else (f"{q['golpes']} de " if q['golpes'] > 1 else '') + TB.num(q['danio']) + (f" + {TB.num(q['extra'])}" if q.get('extra') and q['golpes'] == 1 else '') + ' × ATQ'; d.text((x + w - 24, y + h + 32), da, font=letra(30, 750), fill=(255, 210, 160), anchor='rm')
        F = [(TB.texto_estado(z), TB.color(z)) for z in q['estados']] or [('Solo daño', '#cfc8dc')]; tam = 25; xx = x + 22
        for t, c in F: xx = L.ficha(xx, y + h + 64, t, c, tam) + 8
        esq = 'Esquiva: ' + q['esquiva']; tam = 25
        while d.textlength(esq, font=letra(tam, 550)) > w - 48: tam -= 1
        d.text((x + 24, y + h + 128), esq, font=letra(tam, 550), fill=(240, 222, 232), anchor='lm'); pie = ([f"llega a {TB.num(q['alcance'])} bloques"] if q['alcance'] else []) + [f"cada {TB.num(q['espera'])} s"] + ([f"deja la zona {TB.num(q['zona'])} s"] if q.get('zona') else []) + ([f"queda abierta {TB.num(q['abre'])} s"] if q.get('abre') else []); d.text((x + 24, y + h + 160), '  ·  '.join(pie), font=letra(21, 550), fill=LILA, anchor='lm')
    L.guardar(salida)

EMOCIONES = [('Idle_loop', 1.0, -12, 4, 3.0, (0, 1.24, .04), 'Actitud: nada le importa', 0), ('Te_vio', 1.15, 6, 4, 3.5, (0, 1.50, .02), 'Sorpresa: ¿y tú quién eres?', 0), ('Te_vio', 3.75, -10, 4, 3.0, (0, 1.20, .02), 'Ya sabe qué color te toca', 0), ('Firma_el_muro', 4.3, -8, 5, 3.6, (.30, 1.16, .1), 'Orgullo de artista', 0), ('Firma_el_muro', 7.2, -14, 8, 4.4, (-.02, .90, .0), 'Culpa: «perdón»', 0),
             ('Truco', 2.40, 30, 8, 3.0, (0, .74, .1), 'Dolor: se cayó', 60), ('Truco', 4.95, 34, 4, 3.6, (0, 1.36, 0), '¡Le salió!', 60), ('Truco', 6.5, 18, 4, 3.0, (-.06, 1.46, .05), 'Indignada: ¿un siete?', 60), ('Globo', 3.2, -58, 4, 4.8, (0, 1.62, .25), 'Se le pasó la mano', 180), ('Globo', 6.0, -20, 6, 3.0, (0, .92, .2), 'Vergüenza', 180),
             ('Cruce', 3.2, 16, 12, 4.9, (.10, .80, .3), 'Responsable: hay familia cruzando', 0), ('Cruce', 5.4, 10, 5, 3.0, (-.04, 1.06, -.2), 'Ternura', 0), ('Recicla', 4.7, 0, 7, 4.4, (.18, .92, .1), 'Tranquila: todo en su lugar', 180), ('Baila_loop', .9, -20, 4, 3.4, (0, 1.12, .05), 'Feliz: baila con las rodillas', 180), ('Cresta_de_Pelusa', 3.6, -10, 8, 2.8, (0, .70, .30), 'Concentrada: está peinando', 0),
             ('Cresta_de_Pelusa', 6.2, -6, 8, 2.8, (0, .68, .30), 'A Pelusa le encantó', 0), ('Risa_triste', 2.0, 4, 4, 2.8, (0, 1.20, .1), 'Se le rompió el hueso', 60), ('Risa_triste', 4.4, 4, 4, 2.6, (0, 1.26, .1), 'Pena: la risa le sale sola', 60), ('Risa_triste', 8.2, 0, 4, 2.8, (0, 1.22, .1), 'Un abrazo de Pelusa', 60), ('Bloqueo', 1.9, -6, 4, 2.8, (0, 1.20, .15), 'Alivio: no se rayó', 0),
             ('Golpe_fuerte', 2.5, 10, 6, 3.2, (0, .90, .1), 'Le pegan y le da risa', 180), ('Aturdido_loop', .5, 0, 4, 3.0, (0, 1.22, .05), 'Mareada', 0), ('Victoria', 4.6, 6, 3, 4.0, (0, 1.46, .05), 'El premio es de los dos', 0), ('Duerme_loop', 1.8, 40, 16, 3.4, (0, .34, 0), 'Duerme en su patineta', 180), ('Muerte', 7.0, 10, 12, 3.7, (.22, .40, -.1), '«Vuelvo el lunes»', 0)]
def _toma(a):
    import punk_video as V
    c, t, g, al, d, f, campo, w, h = a; r = V.Rodaje('vida', 1, dict(texto='', clip=c, dur=99.0, campo=campo, cam=(V.C(0, g, al, d, *f),))); im = r.cuadro(t, False); q = int(720*w/h); x = (1280 - q)//2; return im[:, x:x + q]
def emociones(salida, glb):
    L = Hoja_(2400, 140 + 5*477 + 10, 'lo que siente la rebelde más educada de la fortaleza'); Q = [(i, 468 if i % 5 == 4 else 456) for i in range(len(EMOCIONES))]
    with mp.get_context('fork').Pool(4) as p: I = p.map(_toma, [(*EMOCIONES[i][:6], EMOCIONES[i][7], w, 457) for i, w in Q], 1)
    for (i, w), im in zip(Q, I): L.panel(20 + (i % 5)*473, 140 + (i//5)*477, w, 457, im, EMOCIONES[i][6], tam=26)
    L.guardar(salida)

if __name__ == '__main__':
    a = sys.argv[1:] or ['diseno']; F = dict(diseno=(diseno, 'hiena_punk.jpg'), ataques=(ataques, 'hiena_punk_ataques.jpg'), emociones=(emociones, 'hiena_punk_emociones.jpg'))[a[0]]; F[0](a[1] if len(a) > 1 else os.path.join(SAL, F[1]), GLB)
