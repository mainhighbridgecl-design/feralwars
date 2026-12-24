"""Láminas del Jabalí Rockero: el diseño con sus detalles, los ataques con el estado que pone cada uno y las emociones.

Los números, los estados y cómo se esquiva salen de rockero_tabla.py: si wAr cambia uno ahí, la lámina se vuelve a sacar y queda al día.
Uso: python3 herramientas/rockero_lamina.py diseno|ataques|emociones [salida.jpg]
"""
import math, multiprocessing as mp, os, sys
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI)
import lamina_personaje as LP
LP.MONT = LP.MONT if os.path.exists(LP.MONT) else os.path.join(os.path.dirname(AQUI), 'juego/fuentes/Montserrat.ttf')
from lamina_personaje import *
import rockero_tabla as TB
RAIZ = os.path.dirname(AQUI); GLB = os.environ.get('ROCKERO', os.path.join(RAIZ, 'arte3d/pruebas/rockero/Jabali_rockero.glb')); SAL = os.path.join(RAIZ, 'referencias/monstruos'); NOMBRE = 'JABALÍ ROCKERO'
rgb = lambda c: tuple(int(c[j:j + 2], 16) for j in (1, 3, 5))
class Hoja_(Lamina):
    """Sin nivel ni rango: eso lo decide wAr."""
    def __init__(s, W, H, bajada): super().__init__(W, H, '', '', bajada); ImageDraw.Draw(s.o).text((28, 18), NOMBRE, font=letra(84, 900), fill=CLARO)
    def ficha(s, x, y, tx, color, tam=26, tinta=(40, 18, 36)):
        """Pastilla de color de un estado. Devuelve dónde termina."""
        f = letra(tam, 750); w = int(ImageDraw.Draw(s.o).textlength(tx, font=f) + tam*1.7); h = int(tam*1.6); k = 3; ma = Image.new('L', (w*k, h*k), 0); ImageDraw.Draw(ma).rounded_rectangle((0, 0, w*k - 1, h*k - 1), h*k//2, fill=255); s.o.paste(rgb(color), (x, y), ma.resize((w, h), Image.LANCZOS)); d = ImageDraw.Draw(s.o); r = tam*.17; d.ellipse((x + tam*.62 - r, y + h/2 - r, x + tam*.62 + r, y + h/2 + r), fill=tinta); d.text((x + tam*1.08, y + h/2), tx, font=f, fill=tinta, anchor='lm'); return x + w
def _foto(a): ruta, luz, w, h, clip, t, giro, alt, dist, foco, k = a; return Foto(ruta, luz, radio=k.pop('radio', 1.8))(w, h, clip, t, giro, alt, dist, foco, **k)
class Hoja:
    """Junta los paneles y los dibuja en paralelo."""
    def __init__(s, H, bajada, glb): s.L = Hoja_(2400, H, bajada); s.glb, s.J, s.P = glb, [], []
    def panel(s, x, y, w, h, clip, t, giro, alt, dist, foco, tx=None, tam=30, borde=0, ruta=None, luz=LUZ_JUEGO, **k): s.J.append((ruta or s.glb, luz, w, h, clip, t, giro, alt, dist, foco, k)); s.P.append((x, y, w, h, tx, borde, tam))
    def dibuja(s, p):
        for im, (x, y, w, h, tx, b, tam) in zip(p.map(_foto, s.J, 1), s.P): s.L.panel(x, y, w, h, im, tx, borde=b, tam=tam)
def diseno(salida, glb):
    NF = [q['name'] for q in Escena(glb).nodos if q['name'].startswith('Fx')]; H = Hoja(2790, 'guitarra, voz y corazón de la banda Barro Pesado, hecho desde cero', glb); q = ('Idle_loop', .3)
    H.panel(20, 140, 1000, 1000, 'Guardia_loop', .4, -24, 4, 4.25, (.02, .86, .02), radio=2.3, sin=NF)
    x = [1040, 1493, 1946]; w = 434
    for i, (g, a, d, f, tx) in enumerate(((14, 5, 4.6, (0, .88, 0), 'de frente'), (-90, 4, 4.6, (0, .88, -.04), 'de perfil'), (164, 8, 4.6, (0, .88, -.08), 'por atrás'))): H.panel(x[i], 140, w, 490, *q, g, a, d, f, tx, sin=NF)
    for i, (c, t, g, a, d, f, tx, kl) in enumerate((('Idle_loop', .3, 8, 10, 1.05, (0, 1.60, .06), 'Fusa, la pulga baterista', 30), ('Idle_loop', .3, 172, 6, 1.45, (0, .82, -.28), 'el volumen llega hasta «vecinos»', 28), ('Idle_loop', .3, 22, 2, 1.45, (.02, 1.16, .20), 'colmillo de oro, argolla y delineador', 30))): H.panel(x[i], 650, w, 490, c, t, g, a, d, f, tx, 27, clave=kl, sin=NF)
    H.panel(20, 1160, 780, 560, 'Afina', 6.2, -10, 5, 2.3, (.06, .84, .30), 'Tronadora: guitarra por dentro, hacha por fuera', sin=NF); H.panel(820, 1160, 760, 560, 'Solo_final', 2.95, -26, 4, 4.6, (0, .82, .0), 'el solo, de rodillas', radio=2.4, sin=NF); H.panel(1600, 1160, 780, 560, 'Victoria', 8.35, -14, 6, 4.4, (-.25, .72, .30), 'su único fan pide OTRA', radio=2.6, sin=NF)
    w = 456; x = [20, 496, 972, 1448, 1924]
    for i, (c, t, g, a, d, f, tx, kl) in enumerate((('La_carta', .6, 18, 4, 1.35, (.02, .92, .20), 'una púa por concierto: van cuatro', 30), ('La_carta', 2.0, -20, 8, .82, (-.31, 1.03, .12), 'se tatuó a su mejor amiga', 30), ('La_carta', 2.0, 0, 14, 1.35, (0, .92, .40), 'la única carta de un fan', 28), ('Idle_loop', .3, -96, 4, 1.05, (-.28, .94, -.36), 'la gira: todos dijeron que no', 28), ('Muerte', 5.2, 62, 20, 1.6, (.02, .78, -.45), 'Fusa, en las malas también', 30))): H.panel(x[i], 1740, w, 410, c, t, g, a, d, f, tx, 26, clave=kl, sin=NF)
    ImageDraw.Draw(H.L.o).text((30, 2196), 'Su cresta es su ánimo: se para cuando está arriba y se le cae cuando está triste', font=letra(34, 700), fill=LILA, anchor='lm')
    w = 378; E = [('Se_peina', 4.9, 'recién peinado', 6, 1.24, 2.35, .02), ('Te_vio', .95, 'te vio', 6, 1.24, 2.45, 0), ('Miedo_escenico', 5.75, '¡rock!', -8, 1.20, 2.6, 0), ('Se_peina', 7.7, 'se le cayó', 4, 1.22, 2.35, .02), ('Victoria', 7.1, 'nadie aplaude', 4, 1.18, 2.35, 0), ('Aturdido_loop', .5, 'mareado', 0, 1.22, 2.5, 0)]
    for i, (c, t, tx, g, y, di, fx) in enumerate(E): H.panel(20 + i*(w + 18), 2230, w if i < 5 else 2380 - (20 + 5*(w + 18)), 540, c, t, g, 3, di, (fx, y, .08), tx, 26, sin=NF)
    with mp.get_context('fork').Pool(4) as p: H.dibuja(p)
    H.L.guardar(salida)

# Los ataques salen del video: con el recluta de trapo, el escenario y las partículas. (clip, segundo del aviso, segundo en que ya puso su estado)
ATAQUES = [('Hachazo', 1.25, 1.66), ('Riff_de_hachazos', 1.30, 2.46), ('Acorde_de_poder', 1.25, 1.80), ('Puas_de_regalo', 1.20, 1.84), ('Mosh', .95, 1.68), ('Colmillazo', 1.10, 1.98),
           ('Acople', 1.15, 2.00), ('Bombo', 1.10, 2.10), ('Cuerda_suelta', 1.30, 1.80), ('Platillazo', 1.30, 2.06), ('Parlante_plantado', 1.10, 2.56), ('Salto_del_escenario', .90, 1.72),
           ('Molinete', 1.10, 1.70), ('Grito_gutural', 1.10, 1.95), ('Balada_triste', 1.30, 2.60), ('Barro_en_primera_fila', 1.30, 2.10), ('Derrape_de_rodillas', 1.10, 1.95), ('Solo_final', 3.60, 4.98)]
def _escena(a):
    import rockero_video as V
    clip, t = a; G = V.guiones(V.tiempos())['ataques']; i = next(k for k, e in enumerate(G) if e['clip'] == clip); return V.Rodaje('ataques', i).cuadro(t, False)
def ataques(salida, glb):
    C, w, h, b = 3, 778, 438, 182; f = (len(ATAQUES) + C - 1)//C; L = Hoja_(2400, 210 + f*(h + b + 24) + 6, '18 ataques: Fusa cuenta y el golpe cae a ritmo'); d = ImageDraw.Draw(L.o)
    d.text((32, 158), 'Números de propuesta, en veces su ataque (ATQ). En el recuadro, cómo avisa cada uno y cuánto tiempo te da. Cada color es un estado.', font=letra(30, 500), fill=LILA, anchor='lm')
    with mp.get_context('fork').Pool(4) as p: I = p.map(_escena, [(c, t) for c, a, s in ATAQUES for t in (a, s)], 1)
    for i, (clip, *_r) in enumerate(ATAQUES):
        q = TB.DE[clip]; x, y = 20 + (i % C)*(w + 13), 196 + (i//C)*(h + b + 24); av, im = I[2*i], I[2*i + 1]; k = 3; ma = Image.new('L', (w*k, (h + b)*k), 0); ImageDraw.Draw(ma).rounded_rectangle((0, 0, w*k - 1, (h + b)*k - 1), 26*k, fill=255); L.o.paste((52, 30, 52), (x, y), ma.resize((w, h + b), Image.LANCZOS))
        L.panel(x, y, w, h, im); iw, ih = 238, 134; L.panel(x + 14, y + h - ih - 14, iw, ih, av, r=16, borde=4); L.pastilla(x + 14 + 5, y + h - 14 - 39, f"avisa {TB.num(q['aviso'])} s", 21)
        d.text((x + 24, y + h + 32), f'{i + 1}', font=letra(34, 850), fill=ORO, anchor='lm'); n = d.textlength(f'{i + 1}', font=letra(34, 850)); d.text((x + 24 + n + 14, y + h + 32), q['nombre'], font=letra(34, 800), fill=CLARO, anchor='lm')
        da = 'se cura 6 %' if clip == 'Balada_triste' else (f"{q['golpes']} de " if q['golpes'] > 1 else '') + TB.num(q['danio']) + (f" + {TB.num(q['extra'])}" if q.get('extra') and q['golpes'] == 1 else '') + ' × ATQ'; d.text((x + w - 24, y + h + 32), da, font=letra(30, 750), fill=(255, 210, 160), anchor='rm')
        F = [(TB.texto_estado(z), TB.color(z)) for z in q['estados']] or [('Solo daño', '#cfc8dc')]; tam = 25; xx = x + 22
        for t, c in F: xx = L.ficha(xx, y + h + 64, t, c, tam) + 8
        esq = 'Esquiva: ' + q['esquiva']; tam = 25
        while d.textlength(esq, font=letra(tam, 550)) > w - 48: tam -= 1
        d.text((x + 24, y + h + 128), esq, font=letra(tam, 550), fill=(240, 222, 232), anchor='lm'); pie = ([f"llega a {TB.num(q['alcance'])} bloques"] if q['alcance'] else []) + [f"cada {TB.num(q['espera'])} s"] + ([f"deja la zona {TB.num(q['zona'])} s"] if q.get('zona') else []) + ([f"queda abierto {TB.num(q['abre'])} s"] if q.get('abre') else []); d.text((x + 24, y + h + 160), '  ·  '.join(pie), font=letra(21, 550), fill=LILA, anchor='lm')
    L.guardar(salida)

EMOCIONES = [('Idle_loop', 5.4, -12, 4, 3.0, (0, 1.10, .04), 'Concentrado: es su momento', -14), ('Te_vio', .95, 6, 4, 2.9, (0, 1.16, .02), 'Sorpresa: ¿vino alguien?', 0), ('Te_vio', 2.45, -10, 4, 3.5, (0, 1.0, .05), 'Se luce para ti', 0), ('Prueba_de_sonido', 1.2, 30, 4, 2.9, (0, 1.08, .2), 'Profesional: uno, dos, probando', 30), ('Prueba_de_sonido', 3.2, 14, 4, 3.4, (0, 1.06, .1), 'Dolor de oído', 30),
             ('Miedo_escenico', 1.2, 10, 4, 3.5, (.10, 1.02, .2), 'Pánico: hay gente', 0), ('Miedo_escenico', 3.45, 6, 4, 2.9, (.10, 1.10, .2), 'Me quiero ir a mi casa', 0), ('Miedo_escenico', 4.14, 4, 4, 2.8, (.12, 1.14, .2), 'Fusa lo despierta', 0), ('Miedo_escenico', 5.75, 0, 4, 3.6, (0, 1.12, .1), '¡Rock!', 0), ('Headbang_loop', .52, -10, 4, 3.4, (0, 1.04, .05), 'Éxtasis: sacude la cresta', 0),
             ('Afina', 2.95, -26, 5, 2.8, (.05, 1.04, .15), 'Esfuerzo: un poquito más...', 330), ('Afina', 4.2, -6, 4, 2.8, (0, 1.12, .08), 'Le ganó la cuerda', 330), ('Se_peina', 4.9, 6, 3, 2.8, (0, 1.20, .02), 'Orgullo: recién peinado', 20), ('Se_peina', 5.9, 4, 3, 3.0, (.04, 1.16, .02), 'Decepción: se le cayó', 20), ('Se_peina', 7.7, -2, 3, 2.8, (0, 1.16, .02), 'Vergüenza', 20),
             ('Firma_autografos', 3.6, -10, 4, 2.9, (0, 1.0, .2), 'Ilusión: ¿quién quiere uno?', 0), ('Firma_autografos', 5.7, -16, 6, 3.9, (-.24, .64, .35), 'Alguien lo quiso', 0), ('La_carta', 3.0, 4, 4, 2.6, (0, 1.10, .2), 'Lee su única carta', 345), ('La_carta', 5.9, 0, 4, 2.6, (0, 1.10, .12), 'Llora de alegría', 345), ('Cancion_de_cuna', 5.9, 0, 4, 2.8, (0, 1.16, .08), 'Ternura: Fusa se durmió', 340),
             ('Cancion_de_cuna', 7.5, -4, 3, 2.9, (0, 1.10, .08), '¡Tú no viste nada!', 340), ('Bloqueo', 1.9, -8, 4, 2.8, (0, 1.06, .15), 'Alivio: no se rayó', 25), ('Victoria', 7.0, 2, 3, 2.9, (0, 1.10, .02), 'Silencio: nadie aplaude', 0), ('Victoria', 8.6, -14, 5, 4.2, (-.24, .72, .25), 'Su fan pide otra', 0), ('Duerme_loop', 1.2, 60, 18, 3.2, (.10, .40, -.40), 'Duerme sin soltarla', 300)]
def _toma(a):
    import rockero_video as V
    c, t, g, al, d, f, campo, w, h = a; r = V.Rodaje('vida', 1, dict(texto='', clip=c, dur=99.0, campo=campo, cam=(V.C(0, g, al, d, *f),))); im = r.cuadro(t, False); q = int(720*w/h); x = (1280 - q)//2; return im[:, x:x + q]
def emociones(salida, glb):
    L = Hoja_(2400, 140 + 5*477 + 10, 'lo que siente el rockero más tierno del pantano'); Q = [(i, 468 if i % 5 == 4 else 456) for i in range(len(EMOCIONES))]
    with mp.get_context('fork').Pool(4) as p: I = p.map(_toma, [(*EMOCIONES[i][:6], EMOCIONES[i][7], w, 457) for i, w in Q], 1)
    for (i, w), im in zip(Q, I): L.panel(20 + (i % 5)*473, 140 + (i//5)*477, w, 457, im, EMOCIONES[i][6], tam=26)
    L.guardar(salida)

if __name__ == '__main__':
    a = sys.argv[1:] or ['diseno']; F = dict(diseno=(diseno, 'jabali_rockero.jpg'), ataques=(ataques, 'jabali_rockero_ataques.jpg'), emociones=(emociones, 'jabali_rockero_emociones.jpg'))[a[0]]; F[0](a[1] if len(a) > 1 else os.path.join(SAL, F[1]), GLB)
