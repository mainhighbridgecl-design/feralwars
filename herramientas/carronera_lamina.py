"""Láminas de la Hiena Carroñera: el diseño con sus detalles, los ataques con el estado que pone cada uno y las emociones.

Los números, los estados y cómo se esquiva salen de carronera_tabla.py: si wAr cambia uno ahí, la lámina se vuelve a sacar y queda al día.
Uso: python3 herramientas/carronera_lamina.py diseno|ataques|emociones [salida.jpg]
"""
import math, multiprocessing as mp, os, sys
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI)
import lamina_personaje as LP
LP.MONT = LP.MONT if os.path.exists(LP.MONT) else os.path.join(os.path.dirname(AQUI), 'juego/fuentes/Montserrat.ttf')
from lamina_personaje import *
import carronera_tabla as TB
RAIZ = os.path.dirname(AQUI); GLB = os.environ.get('CARRONERA', os.path.join(RAIZ, 'arte3d/pruebas/carronera/Hiena_carronera.glb')); SAL = os.path.join(RAIZ, 'referencias/monstruos'); NOMBRE = 'HIENA CARROÑERA'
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
    NF = [q['name'] for q in Escena(glb).nodos if q['name'].startswith('Fx')]; H = Hoja(2790, 'la caudilla de una horda de mil. Bueno, de tres. Hecha desde cero', glb); q = ('Guardia_loop', .4); z = ('Idle_loop', .3)
    H.panel(20, 140, 1000, 1000, *q, -26, 4, 5.5, (.10, 1.12, .02), radio=2.6, sin=NF)
    x = [1040, 1493, 1946]; w = 434
    for i, (g, a, d, f, tx) in enumerate(((14, 5, 5.6, (0, 1.14, 0), 'de frente'), (-90, 4, 5.6, (0, 1.14, 0), 'de perfil'), (164, 8, 5.6, (0, 1.14, -.04), 'por atrás'))): H.panel(x[i], 140, w, 490, *z, g, a, d, f, tx, sin=NF)
    for i, (c, t, g, a, d, f, tx, kl) in enumerate(((*z, 8, 2, 1.30, (-.24, 1.68, .16), 'Tizón se cree dragón', 330), (*z, 172, 14, 2.2, (.04, 1.46, -.40), 'su tambor avisa cada golpe', 185), (*z, -16, 0, 1.55, (.0, 1.30, .30), 'la llave que lleva en la nariz', 20))): H.panel(x[i], 650, w, 490, c, t, g, a, d, f, tx, 27, clave=kl, sin=NF)
    H.panel(20, 1160, 780, 560, 'Pasa_lista', 3.3, -6, 7, 5.2, (-.45, .98, .5), 'todas las mañanas les pasa lista', radio=2.8, sin=NF); H.panel(820, 1160, 760, 560, 'Sopa', 3.0, -14, 10, 4.6, (0, .78, .35), 'sopa para su ejército de chatarra', radio=2.6, sin=NF); CH = _toma(('Fuego_de_Tizon', 4.50, -26, 7, 4.3, (.02, 1.0, .8), 12, 780, 560))          # con el fuego de verdad: sale del video
    w = 456; x = [20, 496, 972, 1448, 1924]
    for i, (c, t, g, a, d, f, tx, kl) in enumerate(((*z, 24, 10, 1.75, (.02, 1.50, .22), 'casco: una olla remendada', 30), (*z, -44, 6, 1.35, (-.42, 1.26, .20), 'hombrera de calavera', 320), ('Afila', 5.2, -10, 4, 2.1, (.05, 1.02, .50), 'Herrumbre era una puerta', 20), (*z, 6, 2, 1.35, (0, .62, .20), 'trofeos en el cinturón', 10), ('Idle_loop', 3.0, 20, 6, 1.7, (.33, 2.05, .0), 'el estandarte de los mil', 25))): H.panel(x[i], 1740, w, 410, c, t, g, a, d, f, tx, 27, clave=kl, sin=NF)
    ImageDraw.Draw(H.L.o).text((30, 2196), 'Donde otros ven chatarra, ella ve un soldado. A Balde, Colador y Escoba nunca les pega.', font=letra(34, 700), fill=LILA, anchor='lm')
    w = 378; E = [('Te_vio', 1.62, 'te vio', 8, 1.36, 3.0, 0), ('Fuego_de_Tizon', 5.45, '¡a Tizón le salió!', -6, 1.12, 3.4, 0), ('Nadie_se_queda_atras', 5.4, 'aguanta el grito', 24, 1.28, 3.0, .05), ('Afila', 8.5, 'se mira en la hoja', -20, 1.06, 3.0, .04), ('Victoria', 9.5, 'aúlla con los suyos', 4, 1.42, 3.3, 0), ('Aturdido_loop', .5, 'mareada', 0, 1.36, 3.1, 0)]
    for i, (c, t, tx, g, y, di, fx) in enumerate(E): H.panel(20 + i*(w + 18), 2230, w if i < 5 else 2380 - (20 + 5*(w + 18)), 540, c, t, g, 3, di, (fx, y, .12), tx, 26, sin=NF)
    with mp.get_context('fork').Pool(4) as p: H.dibuja(p)
    H.L.panel(1600, 1160, 780, 560, CH, 'le enciende el fuego a escondidas', tam=30); H.L.guardar(salida)

# Los ataques salen del video: con el recluta de trapo, el patio y las partículas. (clip, segundo del aviso, segundo en que ya puso su estado)
ATAQUES = [('Tajo', 1.40, 2.10), ('Tres_tajos', 1.35, 3.05), ('Reves', 1.45, 2.10), ('Cabezazo', 1.45, 2.10), ('Desentierro', 1.35, 2.35), ('Aplaston', 1.10, 2.10), ('Bocado', 1.10, 2.08), ('Cuchilla', 1.40, 2.10), ('Red', 1.30, 2.45),
           ('Tambor', 1.60, 3.08), ('Cuerno', 1.60, 2.55), ('Estandarte', 1.30, 2.25), ('Aliento', 1.40, 2.60), ('Estofado', 1.40, 2.12), ('Soldado', 1.05, 2.10), ('Ariete', 1.35, 2.10), ('Mil_voces', 1.30, 2.15), ('Horda', 3.60, 6.25)]
def _escena(a):
    import carronera_video as V
    clip, t = a; G = V.guiones(V.tiempos())['ataques']; i = next(k for k, e in enumerate(G) if e['clip'] == clip); return V.Rodaje('ataques', i).cuadro(t, False)
def ataques(salida, glb):
    C, w, h, b = 3, 778, 438, 182; f = (len(ATAQUES) + C - 1)//C; L = Hoja_(2400, 210 + f*(h + b + 24) + 6, '18 ataques: escucha el tambor y mira el piso'); d = ImageDraw.Draw(L.o)
    d.text((32, 158), 'Números de propuesta, en veces su ataque (ATQ). En el recuadro, cómo avisa cada uno y cuánto tiempo te da. Cada color es un estado.', font=letra(30, 500), fill=LILA, anchor='lm')
    with mp.get_context('fork').Pool(4) as p: I = p.map(_escena, [(c, t) for c, a, s in ATAQUES for t in (a, s)], 1)
    for i, (clip, *_r) in enumerate(ATAQUES):
        q = TB.DE[clip]; x, y = 20 + (i % C)*(w + 13), 196 + (i//C)*(h + b + 24); av, im = I[2*i], I[2*i + 1]; k = 3; ma = Image.new('L', (w*k, (h + b)*k), 0); ImageDraw.Draw(ma).rounded_rectangle((0, 0, w*k - 1, (h + b)*k - 1), 26*k, fill=255); L.o.paste((52, 36, 34), (x, y), ma.resize((w, h + b), Image.LANCZOS))
        L.panel(x, y, w, h, im); iw, ih = 238, 134; L.panel(x + 14, y + h - ih - 14, iw, ih, av, r=16, borde=4); L.pastilla(x + 14 + 5, y + h - 14 - 39, f"avisa {TB.num(q['aviso'])} s", 21)
        d.text((x + 24, y + h + 32), f'{i + 1}', font=letra(34, 850), fill=ORO, anchor='lm'); n = d.textlength(f'{i + 1}', font=letra(34, 850)); d.text((x + 24 + n + 14, y + h + 32), q['nombre'], font=letra(34, 800), fill=CLARO, anchor='lm')
        da = 'se enfurece ella' if clip == 'Estandarte' else (f"{q['golpes']} de " if q['golpes'] > 1 else '') + TB.num(q['danio']) + (f" + {TB.num(q['extra'])}" if q.get('extra') and q['golpes'] == 1 else '') + ' × ATQ'; d.text((x + w - 24, y + h + 32), da, font=letra(30, 750), fill=(255, 210, 160), anchor='rm')
        F = [(TB.texto_estado(z), TB.color(z)) for z in q['estados']] or [('Solo daño', '#cfc8dc')]; tam = 25; xx = x + 22
        for t, c in F: xx = L.ficha(xx, y + h + 64, t, c, tam) + 8
        esq = 'Esquiva: ' + q['esquiva']; tam = 25
        while d.textlength(esq, font=letra(tam, 550)) > w - 48: tam -= 1
        d.text((x + 24, y + h + 128), esq, font=letra(tam, 550), fill=(240, 222, 232), anchor='lm'); pie = ([f"llega a {TB.num(q['alcance'])} bloques"] if q['alcance'] else []) + [f"cada {TB.num(q['espera'])} s"] + ([f"deja la zona {TB.num(q['zona'])} s"] if q.get('zona') else []) + ([f"queda abierta {TB.num(q['abre'])} s"] if q.get('abre') else []); d.text((x + 24, y + h + 160), '  ·  '.join(pie), font=letra(21, 550), fill=LILA, anchor='lm')
    L.guardar(salida)

EMOCIONES = [('Idle_loop', 1.4, -12, 4, 3.2, (0, 1.36, .04), 'De guardia: nadie pasa', 0), ('Te_vio', 1.62, 6, 4, 3.4, (0, 1.42, .02), 'Alerta: ¿quién anda ahí?', 0), ('Te_vio', 2.12, -4, 4, 5.3, (.06, 1.62, .1), '¡Horda!', 0), ('Te_vio', 5.6, -4, 4, 3.2, (0, 1.30, .1), 'Vergüenza: nadie se movió', 0), ('Pasa_lista', 2.5, -10, 6, 4.4, (-1.30, 1.10, .5), 'Orgullo: Balde, presente', 0),
             ('Pasa_lista', 8.9, 14, 7, 4.0, (1.25, .56, .55), 'Ternura: hay uno chiquitito', 0), ('Sopa', 1.7, -20, 10, 4.2, (0, .84, .3), 'Ilusión: huele bien', 200), ('Sopa', 5.4, -10, 8, 4.4, (0, .84, .3), '¿Está rica?', 200), ('Sopa', 9.62, -6, 6, 4.9, (0, 1.06, .2), 'Provecho', 200), ('Nadie_se_queda_atras', 1.40, 30, 6, 4.8, (.34, 1.02, .25), 'Susto: se quebró Escoba', 180),
             ('Nadie_se_queda_atras', 5.2, 28, 4, 3.2, (.06, 1.24, .15), 'Dolor: aguanta el grito', 180), ('Nadie_se_queda_atras', 9.4, 72, 6, 3.7, (.35, 1.0, .3), 'Alivio: nadie se queda atrás', 180), ('Fuego_de_Tizon', 2.45, -18, 7, 3.4, (-.14, .80, .5), 'Pena: a Tizón no le sale', 12), ('Fuego_de_Tizon', 6.0, -10, 5, 4.2, (0, 1.12, .4), '¡Le salió! ¡Le salió!', 12), ('Fuego_de_Tizon', 8.6, -4, 3, 3.6, (0, 1.52, .15), 'El dragón más feroz', 12),
             ('Afila', 5.9, -30, 5, 3.2, (.04, 1.04, .2), 'Coqueta: se mira en la hoja', 200), ('Baila_loop', .8, -14, 5, 5.2, (0, 1.16, -.1), 'Danza de guerra', 0), ('Bloqueo', 2.3, -8, 3, 3.2, (.04, 1.38, .15), 'Curiosa: mira quién toca', 180), ('Golpe_fuerte', 2.9, -20, 5, 3.6, (0, .98, -.35), '¿Quién apagó la luz?', 0), ('Aturdido_loop', .5, 0, 4, 3.3, (0, 1.38, .05), 'Mareada', 10),
             ('Mil', 4.16, 20, 5, 4.2, (0, 1.34, .1), 'Miedo: hay una sombra de más', 0), ('Duerme_loop', 1.8, 28, 27, 4.4, (0, .42, -.58), 'Duerme con su ejército', 0), ('Victoria', 7.3, 8, 4, 3.9, (0, 1.14, .2), 'Cariño: abrazo de grupo', 0), ('Muerte', 2.6, -24, 5, 4.2, (.05, 1.16, .1), 'Honor: un último saludo', 180), ('Muerte', 8.6, 62, 20, 4.3, (0, .52, -.15), 'Tizón la tapa con la manta', 180)]
def _toma(a):
    import carronera_video as V
    c, t, g, al, d, f, campo, w, h = a; c = dict(Mil='Mil_voces').get(c, c); r = V.Rodaje('vida', 1, dict(texto='', clip=c, dur=99.0, campo=campo, cam=(V.C(0, g, al, d, *f),))); im = r.cuadro(t, False); q = int(720*w/h); x = (1280 - q)//2; return im[:, x:x + q]
def emociones(salida, glb):
    L = Hoja_(2400, 140 + 5*477 + 10, 'lo que siente la jefa de los soldados de chatarra'); Q = [(i, 468 if i % 5 == 4 else 456) for i in range(len(EMOCIONES))]
    with mp.get_context('fork').Pool(4) as p: I = p.map(_toma, [(*EMOCIONES[i][:6], EMOCIONES[i][7], w, 457) for i, w in Q], 1)
    for (i, w), im in zip(Q, I): L.panel(20 + (i % 5)*473, 140 + (i//5)*477, w, 457, im, EMOCIONES[i][6], tam=26)
    L.guardar(salida)

if __name__ == '__main__':
    a = sys.argv[1:] or ['diseno']; F = dict(diseno=(diseno, 'hiena_carronera.jpg'), ataques=(ataques, 'hiena_carronera_ataques.jpg'), emociones=(emociones, 'hiena_carronera_emociones.jpg'))[a[0]]; F[0](a[1] if len(a) > 1 else os.path.join(SAL, F[1]), GLB)
