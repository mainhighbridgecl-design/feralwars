"""Láminas del Bisonte Blindado: el diseño con sus detalles, los ataques con el estado que pone cada uno y las emociones.

Los números, los estados y cómo se esquiva salen de bisonte_tabla.py: si wAr cambia uno ahí, la lámina se vuelve a sacar y queda al día.
Uso: python3 herramientas/bisonte_lamina.py diseno|ataques|emociones [salida.jpg]
"""
import math, multiprocessing as mp, os, sys
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI)
import lamina_personaje as LP
RAIZ = os.path.dirname(AQUI)
if not os.path.exists(LP.MONT): LP.MONT = os.path.join(RAIZ, 'juego/fuentes/Montserrat.ttf')
from lamina_personaje import *
import bisonte_tabla as TB
GLB = os.environ.get('BISONTE', os.path.join(RAIZ, 'arte3d/pruebas/bisonte/Bisonte_blindado.glb')); SAL = os.path.join(RAIZ, 'referencias/monstruos'); NOMBRE = 'BISONTE BLINDADO'
MURO = ('Los de atrás reciben 60 % menos por 6 s', '#7fd0ff')
rgb = lambda c: tuple(int(c[j:j + 2], 16) for j in (1, 3, 5))
class Hoja_(Lamina):
    """Sin nivel ni rango: todavía no están decididos."""
    def __init__(s, W, H, bajada): super().__init__(W, H, '', '', bajada); ImageDraw.Draw(s.o).text((28, 18), NOMBRE, font=letra(84, 900), fill=CLARO)
    def ficha(s, x, y, tx, color, tam=26, tinta=(24, 32, 48)):
        """Pastilla de color de un estado. Devuelve dónde termina."""
        f = letra(tam, 750); w = int(ImageDraw.Draw(s.o).textlength(tx, font=f) + tam*1.7); h = int(tam*1.6); k = 3; ma = Image.new('L', (w*k, h*k), 0); ImageDraw.Draw(ma).rounded_rectangle((0, 0, w*k - 1, h*k - 1), h*k//2, fill=255); s.o.paste(rgb(color), (x, y), ma.resize((w, h), Image.LANCZOS)); d = ImageDraw.Draw(s.o); r = tam*.17; d.ellipse((x + tam*.62 - r, y + h/2 - r, x + tam*.62 + r, y + h/2 + r), fill=tinta); d.text((x + tam*1.08, y + h/2), tx, font=f, fill=tinta, anchor='lm'); return x + w
def _foto(a): ruta, luz, w, h, clip, t, giro, alt, dist, foco, k = a; return Foto(ruta, luz, radio=k.pop('radio', 2.2))(w, h, clip, t, giro, alt, dist, foco, **k)
def _cosa(a):
    """Un objeto suyo solo, puesto en el piso del taller."""
    ruta, w, h, nodos, giro, alt, dist, foco, g, esc = a; e = Escena(ruta); N = [q['name'] for q in e.nodos]; P = e.pose('Idle_loop', 0.0); cx, cy, cz = (math.radians(v) for v in g)
    R = np.array([[math.cos(cy), 0, math.sin(cy)], [0, 1, 0], [-math.sin(cy), 0, math.cos(cy)]]) @ np.array([[1, 0, 0], [0, math.cos(cx), -math.sin(cx)], [0, math.sin(cx), math.cos(cx)]]) @ np.array([[math.cos(cz), -math.sin(cz), 0], [math.sin(cz), math.cos(cz), 0], [0, 0, 1]])
    for n, p in nodos: M = np.eye(4); M[:3, :3] = R*esc; M[:3, 3] = p; P[N.index(n)] = M
    st = Estudio(w, h, ss=3, R=2048); T = st.sobre_piso(st.triangulos(e, P, ocultar=[n for n in N if n not in dict(nodos)], **LUZ_JUEGO)); return st.dibujar(T, camara(giro=math.radians(giro), altura=math.radians(alt), distancia=dist, foco=foco), fov=26, amb=taller(giro, 34, 46), centro=(0, .1, 0), radio=max(.6, dist*.45), vineta=.12)
class Hoja:
    """Junta los paneles y los dibuja en paralelo."""
    def __init__(s, H, bajada, glb): s.L = Hoja_(2400, H, bajada); s.glb, s.J, s.P = glb, [], []
    def panel(s, x, y, w, h, clip, t, giro, alt, dist, foco, tx=None, tam=30, borde=0, ruta=None, luz=LUZ_JUEGO, **k): s.J.append((ruta or s.glb, luz, w, h, clip, t, giro, alt, dist, foco, k)); s.P.append((x, y, w, h, tx, borde, tam))
    def dibuja(s, p):
        for im, (x, y, w, h, tx, b, tam) in zip(p.map(_foto, s.J, 1), s.P): s.L.panel(x, y, w, h, im, tx, borde=b, tam=tam)
# (nodos y dónde, nombre, para qué es, giro, altura, distancia, foco, giros de la pieza, tamaño)
COSAS = [([('Escudo', (0, .615, 0))], 'El escudo', 'cuarenta kilos, y dice FRÁGIL', 24, 8, 3.3, (0, .62, 0), (0, 0, 0), 1.0), ([('Escudo', (0, .615, 0))], 'El reverso', 'espejo y fotos del pelotón', 204, 8, 3.3, (0, .62, 0), (0, 0, 0), 1.0), ([('FundaD', (.07, .055, 0)), ('FundaI', (-.08, .055, .03))], 'Fundas', 'para no pinchar a nadie', 20, 18, .95, (0, .085, 0), (0, 0, 0), 1.0), ([('OvilloA', (-.05, .10, 0)), ('Palillo0', (.13, .035, .06)), ('Palillo1', (.13, .035, .01))], 'Su lana', 'sale de él mismo', 20, 20, 1.15, (0, .10, 0), (0, 70, 0), 1.0),
         ([('BufandaB', (0, .075, 0))], 'La de Bolita', 'tejida por él', 14, 22, .80, (0, .07, 0), (0, 0, 0), 1.35), ([('Mate', (0, .085, 0))], 'El mate', 'lo comparte', 24, 14, .70, (0, .10, 0), (0, 20, 0), 1.35), ([('BolaF', (0, .125, 0))], 'Bolita, cerrada', 'munición y comandante', 24, 14, .95, (0, .125, 0), (0, 20, 0), 1.0), ([('FlorP', (0, 0, 0))], 'La flor', 'la que no pisó', 10, 12, .62, (0, .09, 0), (0, 0, 0), 1.0)]
def diseno(salida, glb):
    SM = [f'Fx{q}{i}' for q in ('Marca', 'Lleno') for i in range(7)]; H = Hoja(2520, 'el tanque del pelotón, hecho desde cero', glb); q = ('Idle_loop', .3)
    H.panel(20, 140, 1000, 1000, 'Te_vio', 3.10, 38, 4, 5.0, (-.03, 1.03, .06), radio=2.6)
    x = [1040, 1493, 1946]; w = 434
    for i, (g, a, d, f, tx) in enumerate(((6, 5, 5.3, (-.05, 1.0, 0), 'de frente'), (90, 4, 5.3, (0, 1.0, 0), 'de perfil'), (200, 8, 5.3, (0, 1.0, 0), 'por atrás'))): H.panel(x[i], 140, w, 490, *q, g, a, d, f, tx)
    for i, (c, t, g, a, d, f, tx, kl) in enumerate((('Idle_loop', 1.0, 24, 8, 1.35, (.0, 1.72, -.12), 'Bolita, su comandante', 30), ('Idle_loop', .3, 30, 6, 1.75, (.02, 1.36, .42), 'faro, visor y fundas tejidas', 30), ('Idle_loop', .3, 16, 4, 2.15, (-.56, .58, .50), 'firmado por todo el pelotón', 30))): H.panel(x[i], 650, w, 490, c, t, g, a, d, f, tx, clave=kl)
    H.panel(20, 1160, 780, 560, 'Embestida', 1.62, 58, 5, 4.3, (0, .86, 1.62), 'si el faro se pone rojo, córrete', radio=3.0, sin=SM); H.panel(820, 1160, 760, 560, 'Bufanda_para_Bolita', 5.0, 30, 5, 2.7, (.05, 1.26, .20), 'le tejió una bufanda a Bolita'); H.panel(1600, 1160, 780, 560, 'La_foto_del_peloton', 2.3, 34, 20, 3.5, (.02, .62, .66), 'lleva al pelotón pegado por dentro', radio=2.6)
    w = 378; E = [('Idle_loop', 2.4, 'tranquilo', 32, 1.36, 2.5), ('Te_vio', .66, 'te vio', 30, 1.60, 3.1), ('Teje', 2.6, 'concentrado', 28, 1.00, 3.0), ('Casi_la_pisa', 1.4, 'casi pisa la flor', 34, 1.36, 2.9), ('Se_rasca', 2.4, 'rasquidos', 44, 1.34, 2.9), ('Aturdido_loop', .5, 'mareado', 30, 1.40, 3.1)]
    for i, (c, t, tx, g, y, di) in enumerate(E): H.panel(20 + i*(w + 18), 2160, w if i < 5 else 2380 - (20 + 5*(w + 18)), 340, c, t, g, 4, di, (.02, y, .24), tx, 24, sin=SM)
    with mp.get_context('fork').Pool(4) as p: H.dibuja(p); w = 277; G = p.map(_cosa, [(glb, w, 290, n, g, a, d, f, r, s) for n, _, _, g, a, d, f, r, s in COSAS], 1)
    L = H.L; d = ImageDraw.Draw(L.o); f, m = letra(30, 750), letra(20, 550)
    for i, (im, q) in enumerate(zip(G, COSAS)):
        x = 20 + i*(w + 20) + (i > 3)*3; L.panel(x, 1740, w, 290, im, None); d.text((x + w/2, 2058), q[1], font=f, fill=CLARO, anchor='mm'); tam = 21
        while d.textlength(q[2], font=letra(tam, 550)) > w + 6: tam -= 1
        d.text((x + w/2, 2098), q[2], font=letra(tam, 550), fill=LILA, anchor='mm')
    L.guardar(salida)

# Los ataques salen del video: con el recluta de trapo, el puesto y las partículas. (escena, segundo del aviso, segundo en que ya puso su estado)
ATAQUES = [('Escudazo', .50, .82), ('Cabezazo', .58, 1.10), ('Embestida', .90, 2.12), ('Cornada_al_cielo', .74, 1.62), ('Topadora', .80, 1.64), ('Barrido', .84, 1.36), ('Pisoton', .98, 1.34), ('Rompesuelo', .96, 1.62), ('Planchazo', 1.28, 1.72),
           ('Lazo_de_lana', .86, 2.36), ('Abrazo_blindado', .84, 2.02), ('Bola_Bolita', .84, 1.46), ('Resoplido', 1.02, 2.05), ('Bramido', 1.20, 2.20), ('Trineo', .90, 1.94), ('Muro', .66, 2.10), ('Devuelve_el_golpe', 1.00, 1.64), ('Estampida', 1.20, 5.34)]
def _escena(a):
    import bisonte_video as V, bisonte_sonido as S
    clip, t = a; G = V.guiones(V.tiempos())['ataques']; i = next(k for k, e in enumerate(G) if e['clip'] == clip); r = V.Rodaje('ataques', i); return r.cuadro(S.al_video(G[i])(t), False)
def ataques(salida, glb):
    C, w, h, b = 3, 778, 438, 182; f = (len(ATAQUES) + C - 1)//C; L = Hoja_(2400, 210 + f*(h + b + 24) + 6, '18 ataques: con el escudo, con los cuernos y con Bolita'); d = ImageDraw.Draw(L.o)
    d.text((32, 158), 'Números de propuesta, en veces su ataque (ATQ). En el recuadro, cómo avisa cada uno y cuánto tiempo te da.', font=letra(30, 500), fill=LILA, anchor='lm')
    with mp.get_context('fork').Pool(4) as p: I = p.map(_escena, [(c, t) for c, a, s in ATAQUES for t in (a, s)], 1)
    for i, (clip, *_r) in enumerate(ATAQUES):
        q = TB.DE[clip]; x, y = 20 + (i % C)*(w + 13), 196 + (i//C)*(h + b + 24); av, im = I[2*i], I[2*i + 1]; k = 3; ma = Image.new('L', (w*k, (h + b)*k), 0); ImageDraw.Draw(ma).rounded_rectangle((0, 0, w*k - 1, (h + b)*k - 1), 26*k, fill=255); L.o.paste((32, 42, 62), (x, y), ma.resize((w, h + b), Image.LANCZOS))
        L.panel(x, y, w, h, im); iw, ih = 238, 134; X0 = x + w - iw - 14; L.panel(X0, y + h - ih - 14, iw, ih, av, r=16, borde=4); L.pastilla(X0 + 5, y + h - 14 - 39, f"avisa {TB.num(q['aviso'])} s", 21)
        d.text((x + 24, y + h + 32), f'{i + 1}', font=letra(34, 850), fill=ORO, anchor='lm'); n = d.textlength(f'{i + 1}', font=letra(34, 850)); d.text((x + 24 + n + 14, y + h + 32), q['nombre'], font=letra(34, 800), fill=CLARO, anchor='lm')
        da = '' if not q['danio'] else (f"{q['golpes']} de " if q['golpes'] > 1 else '') + TB.num(q['danio']) + (f" + {TB.num(q['extra'])}" if q['extra'] and q['golpes'] == 1 else '') + ' × ATQ'; d.text((x + w - 24, y + h + 32), da, font=letra(30, 750), fill=(255, 214, 150), anchor='rm')
        F = [(TB.texto_estado(z), TB.color(z)) for z in q['estados']] or [MURO]; tam = 25
        while sum(d.textlength(t, font=letra(tam, 750)) + tam*1.7 + 8 for t, _ in F) > w - 44: tam -= 1
        xx = x + 22
        for t, c in F: xx = L.ficha(xx, y + h + 64 + (25 - tam), t, c, tam) + 8
        esq = 'Esquiva: ' + q['esquiva']; tam = 25
        while d.textlength(esq, font=letra(tam, 550)) > w - 48: tam -= 1
        d.text((x + 24, y + h + 128), esq, font=letra(tam, 550), fill=(222, 232, 244), anchor='lm'); pie = ([f"llega a {TB.num(q['alcance'])} bloques"] if q['alcance'] else []) + [f"cada {TB.num(q['espera'])} s"] + ([f"deja la grieta {TB.num(q['zona'])} s"] if q['zona'] and clip != 'Muro' else []) + ([f"queda abierto {TB.num(q['abre'])} s"] if q['abre'] else []) + (['con menos de 30 % de vida'] if q['vida'] < 1 else []); pie = '  ·  '.join(pie); tam = 21
        while d.textlength(pie, font=letra(tam, 550)) > w - 48: tam -= 1
        d.text((x + 24, y + h + 160), pie, font=letra(tam, 550), fill=LILA, anchor='lm')
    L.guardar(salida)

EMOCIONES = [('Idle_loop', 2.4, 34, 4, 4.3, (0, 1.14, .02), 'De guardia: por aquí no pasa nadie', 0), ('Te_vio', .64, 28, 3, 3.6, (0, 1.36, .10), 'Sorpresa: ¿quién anda ahí?', 0), ('Te_vio', 3.05, 44, 4, 4.4, (0, 1.10, .10), 'Se acabó la siesta', 0), ('Teje', 2.55, 28, 9, 3.5, (.02, .76, .22), 'Concentrado: un punto más', 196), ('Teje', 5.0, 28, 7, 4.2, (0, .90, .10), 'Orgullo: quedó chueca y es perfecta', 196),
             ('Bufanda_para_Bolita', 2.9, 32, 4, 3.1, (.08, 1.28, .20), 'Cuidado: con la punta de los dedos', 62), ('Bufanda_para_Bolita', 5.2, 30, 4, 3.2, (.06, 1.28, .18), 'Ternura', 62), ('Se_esconde', 2.2, 34, 7, 4.8, (0, .92, .20), 'Obediente: si Bolita dice, se esconde', 118), ('Se_esconde', 3.9, 32, 6, 4.0, (0, 1.0, .15), 'Vergüenza: sí, se notaba', 118), ('Casi_la_pisa', 1.05, 38, 7, 4.2, (.05, .90, .20), 'Susto: ¡una flor!', 304),
             ('Casi_la_pisa', 5.1, 36, 8, 3.6, (.12, .70, .32), 'Feliz: la flor también tenía frío', 304), ('Espejo', 3.3, 48, 4, 3.2, (0, 1.26, .20), 'Se revisa los dientes', 236), ('Espejo', 5.0, 46, 4, 3.3, (0, 1.24, .20), 'Coqueto', 236), ('Se_rasca', 2.45, 64, 5, 4.4, (.02, 1.16, -.15), 'Gusto total', 150), ('Se_rasca', 6.6, 40, 5, 4.4, (0, 1.10, .0), 'Disimula y silba', 150),
             ('La_foto_del_peloton', 4.15, 36, 15, 3.6, (.02, .70, .55), 'Nostalgia: los extraña', 40), ('La_foto_del_peloton', 6.3, 38, 14, 3.6, (.04, .70, .55), 'Acompañado', 40), ('Toma_mate', 2.2, 38, 5, 3.5, (.05, .96, .20), 'Paz: la hora del mate', 200), ('Levanta_tronco', 3.6, 42, 3, 5.4, (0, 1.16, .05), 'Fuerza', 330), ('Levanta_tronco', 5.45, 42, 6, 4.4, (.04, .98, .12), '¡Ay! El dedo chico', 330),
             ('La_mosca', 2.0, 32, 3, 3.3, (.02, 1.30, .15), 'Bizco: la tiene en la nariz', 90), ('Revolcon', 2.7, 64, 22, 4.3, (.10, .42, .02), 'Juguetón, si no mira nadie', 270), ('Se_estrella', 3.2, 50, 6, 4.8, (0, .84, 1.1), 'El poste no se movió', 0), ('Victoria', 4.9, 28, 4, 4.4, (0, 1.10, 0), 'Festeja con su comandante', 100), ('Muerte', 4.0, 46, 8, 4.4, (.30, .78, .40), 'Antes de caer: Bolita primero', 0)]
def _toma(a):
    import bisonte_video as V
    c, t, g, al, d, f, campo, w, h = a; r = V.Rodaje('vida', 1, dict(texto='', clip=c, dur=99.0, campo=campo, cam=(V.C(0, g, al, d, *f),))); im = r.cuadro(t, False); q = int(720*w/h); x = (1280 - q)//2; return im[:, x:x + q]
def emociones(salida, glb):
    L = Hoja_(2400, 140 + 5*477 + 10, 'lo que siente el más grande del pelotón'); Q = [(i, 468 if i % 5 == 4 else 456) for i in range(len(EMOCIONES))]
    with mp.get_context('fork').Pool(4) as p: I = p.map(_toma, [(*EMOCIONES[i][:6], EMOCIONES[i][7], w, 457) for i, w in Q], 1)
    for (i, w), im in zip(Q, I): L.panel(20 + (i % 5)*473, 140 + (i//5)*477, w, 457, im, EMOCIONES[i][6], tam=23)
    L.guardar(salida)

if __name__ == '__main__':
    a = sys.argv[1:] or ['diseno']; F = dict(diseno=(diseno, 'bisonte_blindado.jpg'), ataques=(ataques, 'bisonte_blindado_ataques.jpg'), emociones=(emociones, 'bisonte_blindado_emociones.jpg'))[a[0]]; F[0](a[1] if len(a) > 1 else os.path.join(SAL, F[1]), GLB)
