"""Láminas del Zorrillo Granadero: el diseño con sus detalles, los ataques con el estado que pone cada uno y las emociones.

Los números, los estados y cómo se esquiva salen de zorrillo_tabla.py: si wAr cambia uno ahí, la lámina se vuelve a sacar y queda al día.
Uso: python3 herramientas/zorrillo_lamina.py diseno|ataques|emociones [salida.jpg]
"""
import math, multiprocessing as mp, os, sys
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI)
from lamina_personaje import *
import zorrillo_tabla as TB
RAIZ = os.path.dirname(AQUI); GLB = os.environ.get('ZORRILLO', os.path.join(RAIZ, 'arte3d/pruebas/zorrillo/Zorrillo_granadero.glb')); SAL = os.path.join(RAIZ, 'referencias/monstruos'); NOMBRE = 'ZORRILLO GRANADERO'
rgb = lambda c: tuple(int(c[j:j + 2], 16) for j in (1, 3, 5))
class Hoja_(Lamina):
    """Sin nivel ni rango: todavía no están decididos."""
    def __init__(s, W, H, bajada): super().__init__(W, H, '', '', bajada); ImageDraw.Draw(s.o).text((28, 18), NOMBRE, font=letra(84, 900), fill=CLARO)
    def ficha(s, x, y, tx, color, tam=26, tinta=(30, 22, 46)):
        """Pastilla de color de un estado. Devuelve dónde termina."""
        f = letra(tam, 750); w = int(ImageDraw.Draw(s.o).textlength(tx, font=f) + tam*1.7); h = int(tam*1.6); k = 3; ma = Image.new('L', (w*k, h*k), 0); ImageDraw.Draw(ma).rounded_rectangle((0, 0, w*k - 1, h*k - 1), h*k//2, fill=255); s.o.paste(rgb(color), (x, y), ma.resize((w, h), Image.LANCZOS)); d = ImageDraw.Draw(s.o); r = tam*.17; d.ellipse((x + tam*.62 - r, y + h/2 - r, x + tam*.62 + r, y + h/2 + r), fill=tinta); d.text((x + tam*1.08, y + h/2), tx, font=f, fill=tinta, anchor='lm'); return x + w
def _foto(a): ruta, luz, w, h, clip, t, giro, alt, dist, foco, k = a; return Foto(ruta, luz, radio=k.pop('radio', 1.8))(w, h, clip, t, giro, alt, dist, foco, **k)
def _cosa(a):
    """Una granada sola, puesta en el piso del taller."""
    ruta, w, h, nodos, giro, alt, dist, foco, g, esc = a; e = Escena(ruta); N = [q['name'] for q in e.nodos]; P = e.pose('Idle_loop', 0.0); cx, cy, cz = (math.radians(v) for v in g)
    R = np.array([[math.cos(cy), 0, math.sin(cy)], [0, 1, 0], [-math.sin(cy), 0, math.cos(cy)]]) @ np.array([[1, 0, 0], [0, math.cos(cx), -math.sin(cx)], [0, math.sin(cx), math.cos(cx)]]) @ np.array([[math.cos(cz), -math.sin(cz), 0], [math.sin(cz), math.cos(cz), 0], [0, 0, 1]])
    P0 = {k: np.array(m) for k, m in P.items()}
    for n, p in nodos:
        if p is None: P[N.index(n)] = P[N.index(nodos[0][0])] @ np.linalg.inv(P0[N.index(nodos[0][0])]) @ P0[N.index(n)]; continue          # va pegada a la primera
        M = np.eye(4); M[:3, :3] = R*esc; M[:3, 3] = p; P[N.index(n)] = M
    st = Estudio(w, h, ss=3, R=2048); T = st.sobre_piso(st.triangulos(e, P, ocultar=[n for n in N if n not in dict(nodos)], **LUZ_JUEGO)); return st.dibujar(T, camara(giro=math.radians(giro), altura=math.radians(alt), distancia=dist, foco=foco), fov=26, amb=taller(giro, 34, 46), centro=(0, .1, 0), radio=max(.6, dist*.45), vineta=.12)
class Hoja:
    """Junta los paneles y los dibuja en paralelo."""
    def __init__(s, H, bajada, glb): s.L = Hoja_(2400, H, bajada); s.glb, s.J, s.P = glb, [], []
    def panel(s, x, y, w, h, clip, t, giro, alt, dist, foco, tx=None, tam=30, borde=0, ruta=None, luz=LUZ_JUEGO, **k): s.J.append((ruta or s.glb, luz, w, h, clip, t, giro, alt, dist, foco, k)); s.P.append((x, y, w, h, tx, borde, tam))
    def dibuja(s, p):
        for im, (x, y, w, h, tx, b, tam) in zip(p.map(_foto, s.J, 1), s.P): s.L.panel(x, y, w, h, im, tx, borde=b, tam=tam)
# (nodos y dónde, nombre, estado, giro, altura, distancia, foco, giros de la pieza, tamaño)
GRANADAS = [([('FxNar0', (0, .062, 0))], 'Naranja', None, -24, 16, .50, (0, .066, 0), (0, 0, 0), 1.0), ([('FxTufo', (0, .062, 0))], 'Tufo', 'veneno', -24, 16, .50, (0, .066, 0), (0, 0, 0), 1.0), ([('FxCeb', (0, .062, 0))], 'Cebolla', 'cegado', -24, 16, .50, (0, .066, 0), (0, 0, 0), 1.0), ([('FxHuevo', (0, .062, 0))], 'Huevo podrido', 'frenado', -24, 16, .50, (0, .066, 0), (0, 0, 0), 1.0),
            ([('FxAji', (0, .062, 0))], 'Ají', 'quemado', -24, 16, .50, (0, .066, 0), (0, 0, 0), 1.0), ([('FxMina', (0, .034, 0)), ('FxLuzM', (0, .070, 0))], 'Mina', 'elevado', -24, 30, .60, (0, .03, 0), (0, 0, 0), 1.0), ([('FxBola0', (.085, .055, .02)), ('FxBola1', (-.085, .055, -.01))], 'Boleadoras', 'enredado', -18, 20, .66, (0, .06, 0), (0, 20, 0), 1.0), ([('Calce', (0, .10, 0))], 'El calcetín', 'debilitado', -30, 10, .62, (0, .095, 0), (0, -20, 0), 1.2)]
def diseno(salida, glb):
    SM = [f'Fx{q}{i}' for q in ('Marca', 'Lleno') for i in range(6)] + ['FxCuna', 'FxFranja', 'FxFlop', 'FxAlerta', 'FxCorazon0', 'FxCorazon1', 'FxCorazon2', 'FxCorazon3']; H = Hoja(2790, 'el granadero del pelotón, hecho desde cero', glb); q = ('Idle_loop', .3)
    H.panel(20, 140, 1000, 1000, 'Te_vio', 2.30, -26, 4, 4.15, (.0, .80, -.06), radio=2.2)
    x = [1040, 1493, 1946]; w = 434
    for i, (g, a, d, f, tx) in enumerate(((20, 5, 4.0, (0, .80, 0), 'de frente'), (-90, 4, 4.0, (0, .80, -.14), 'de perfil'), (162, 8, 4.0, (0, .80, -.10), 'por atrás'))): H.panel(x[i], 140, w, 490, *q, g, a, d, f, tx)
    for i, (c, t, g, a, d, f, tx, kl) in enumerate((('Idle_loop', 2.25, 16, 12, .95, (.02, 1.32, .03), 'Mechita, su chinche ayudante', 30), ('Idle_loop', .3, 6, 6, 1.45, (.02, .66, .2), 'una granada de cada color', 28), ('Idle_loop', .3, 172, 8, 1.55, (0, .50, -.25), 'le colgaron el letrero sin avisarle', 30))): H.panel(x[i], 650, w, 490, c, t, g, a, d, f, tx, clave=kl)
    H.panel(20, 1160, 780, 560, 'Cola_en_alto', 2.45, -36, 4, 6.2, (.10, 1.02, -.1), 'si se para de manos, corre', radio=2.6, sin=SM); H.panel(820, 1160, 760, 560, 'Limpia_a_Margarita', 1.35, 22, 8, 1.75, (.06, .60, .30), 'Margarita, su lanzagranadas de tambor'); H.panel(1600, 1160, 780, 560, 'Puesto_guardado', 3.30, 12, 12, 3.7, (.04, .46, .26), 'en el rancho siempre guarda un puesto', radio=2.4)
    w = 456; x = [20, 496, 972, 1448, 1924]
    for i, (c, t, g, a, d, f, tx, kl) in enumerate((('Idle_loop', .3, -84, 6, .95, (.14, .345, .04), 'su máscara de gas...', 30), ('Idle_loop', .3, 92, 8, .85, (-.14, .345, .03), '...y otra para un amigo', -30), ('Colonia', 1.0, -10, 4, 1.65, (.06, .80, .15), 'colonia, tres veces al día', 28), ('Idle_loop', .3, -22, 4, 1.35, (0, .16, .08), 'polainas y rodillera zurcida', 30))): H.panel(x[i], 2110, w, 300, c, t, g, a, d, f, tx, 27, clave=kl)
    w = 378; E = [('Idle_loop', .3, 'su margarita: contento', -10, 1.06, 1.95), ('Colonia', 4.0, 'se le escapó el olor: se marchita', -10, 1.06, 1.95), ('Puesto_guardado', 9.75, 'alguien se sentó con él', 14, .72, 2.5), ('Te_vio', .62, 'te vio', -10, 1.10, 2.0), ('Aturdido_loop', .5, 'mareado', -10, 1.06, 2.1), ('Limpia_a_Margarita', 4.7, 'enamorado de su arma', -4, 1.04, 1.95)]
    for i, (c, t, tx, g, y, di) in enumerate(E): H.panel(20 + i*(w + 18), 2430, w if i < 5 else 2380 - (20 + 5*(w + 18)), 340, c, t, g, 3, di, (.0 if g < 0 else .10, y, .06), tx, 23, sin=SM)
    with mp.get_context('fork').Pool(4) as p:
        H.dibuja(p); w = 277; G = p.map(_cosa, [(glb, w, 250, n, g, a, d, f, r, s) for n, _, _, g, a, d, f, r, s in GRANADAS] + [(glb, 456, 300, [('Arma', (0, .16, 0)), ('Tambor', None)], 0, 10, 1.12, (-.04, .12, 0), (0, 90, 0), 1.0)], 1)
    L = H.L; L.panel(1924, 2110, 456, 300, G[-1], 'Margarita, de cerca', tam=27); d = ImageDraw.Draw(L.o); f = letra(28, 700)
    for i, (im, q) in enumerate(zip(G, GRANADAS)):
        x = 20 + i*(w + 20) + (i > 3)*3; L.panel(x, 1740, w, 250, im, None); d.text((x + w/2, 2014), q[1], font=f, fill=CLARO, anchor='mm'); n, c = (('Solo daño', '#cfc8dc') if not q[2] else TB.ESTADOS[q[2]]); m = letra(24, 750); a = int(d.textlength(n, font=m) + 24*1.7); L.ficha(int(x + (w - a)/2), 2040, n, c, 24)
    L.guardar(salida)

# Los ataques salen del video: con el recluta de trapo, el polígono y las partículas. (escena, segundo del aviso, segundo en que ya puso su estado, corrimiento)
ATAQUES = [('Granadazo', .55, 2.20, 0), ('Bomba_de_tufo', 1.60, 3.20, 0), ('Chispazo', 1.40, 1.98, 0), ('Bomba_de_cebolla', 1.45, 3.10, 0), ('Huevo_podrido', 1.15, 3.00, 0), ('Aji_picante', .75, 2.90, 0),
           ('Rafaga_del_tambor', .60, 1.42, 0), ('Mortero', 1.70, 4.30, 0), ('Mina', 2.35, 3.45, 0), ('Patada_a_la_granada', .78, 1.62, 0), ('Boleadoras', 1.20, 2.45, 0), ('El_calcetin', 1.20, 3.40, 0),
           ('Culatazo', .60, 1.60, 0), ('Coletazo', .84, 1.20, 0), ('Salto_cohete', .84, 2.30, 0), ('Trinchera', .95, 2.52, 0), ('Cola_en_alto', 1.95, 3.60, 0), ('Todo_el_cinturon', .92, 2.95, 0)]
def _escena(a):
    import zorrillo_video as V, zorrillo_sonido as S
    clip, t = a; G = V.guiones(V.tiempos())['ataques']; i = next(k for k, e in enumerate(G) if e['clip'] == clip); r = V.Rodaje('ataques', i); return r.cuadro(S.al_video(G[i])(t), False)
def ataques(salida, glb):
    C, w, h, b = 3, 778, 438, 182; f = (len(ATAQUES) + C - 1)//C; L = Hoja_(2400, 210 + f*(h + b + 24) + 6, '18 ataques: el color de cada granada dice qué te hace'); d = ImageDraw.Draw(L.o)
    d.text((32, 158), 'Números de propuesta, en veces su ataque (ATQ). En el recuadro, cómo avisa cada uno y cuánto tiempo te da.', font=letra(30, 500), fill=LILA, anchor='lm')
    with mp.get_context('fork').Pool(4) as p: I = p.map(_escena, [(c, t) for c, a, s, _ in ATAQUES for t in (a, s)], 1)
    for i, (clip, *_r) in enumerate(ATAQUES):
        q = TB.DE[clip]; x, y = 20 + (i % C)*(w + 13), 196 + (i//C)*(h + b + 24); av, im = I[2*i], I[2*i + 1]; k = 3; ma = Image.new('L', (w*k, (h + b)*k), 0); ImageDraw.Draw(ma).rounded_rectangle((0, 0, w*k - 1, (h + b)*k - 1), 26*k, fill=255); L.o.paste((40, 34, 64), (x, y), ma.resize((w, h + b), Image.LANCZOS))
        L.panel(x, y, w, h, im); iw, ih = 238, 134; L.panel(x + 14, y + h - ih - 14, iw, ih, av, r=16, borde=4); t = f"avisa {TB.num(q['aviso'])} s"; m = letra(21, 700); a = int(d.textlength(t, font=m) + 25); L.pastilla(x + 14 + 5, y + h - 14 - 39, t, 21)
        d.text((x + 24, y + h + 32), f'{i + 1}', font=letra(34, 850), fill=ORO, anchor='lm'); n = d.textlength(f'{i + 1}', font=letra(34, 850)); d.text((x + 24 + n + 14, y + h + 32), q['nombre'], font=letra(34, 800), fill=CLARO, anchor='lm')
        da = '' if not q['danio'] else (f"{q['golpes']} de " if q['golpes'] > 1 else '') + TB.num(q['danio']) + (f" + {TB.num(q['extra'])}" if q['extra'] and q['golpes'] == 1 else '') + ' × ATQ'; d.text((x + w - 24, y + h + 32), da, font=letra(30, 750), fill=(255, 214, 150), anchor='rm')
        F = [(TB.texto_estado(z), TB.color(z)) for z in q['estados']] or [('Se cubre 60 % por 5 s', '#cdbb8a') if clip == 'Trinchera' else ('Solo daño', '#cfc8dc')]; tam = 25
        while sum(d.textlength(t, font=letra(tam, 750)) + tam*1.7 + 8 for t, _ in F) > w - 44: tam -= 1
        xx = x + 22
        for t, c in F: xx = L.ficha(xx, y + h + 64 + (25 - tam), t, c, tam) + 8
        esq = 'Esquiva: ' + q['esquiva']; tam = 25
        while d.textlength(esq, font=letra(tam, 550)) > w - 48: tam -= 1
        d.text((x + 24, y + h + 128), esq, font=letra(tam, 550), fill=(226, 218, 240), anchor='lm'); pie = ([f"llega a {TB.num(q['alcance'])} bloques"] if q['alcance'] else []) + [f"cada {TB.num(q['espera'])} s"] + ([f"deja la zona {TB.num(q['zona'])} s"] if q['zona'] and clip != 'Trinchera' else []) + ([f"queda abierto {TB.num(q['abre'])} s"] if q['abre'] else []); d.text((x + 24, y + h + 160), '  ·  '.join(pie), font=letra(21, 550), fill=LILA, anchor='lm')
    L.guardar(salida)

EMOCIONES = [('Idle_loop', 1.4, -16, 4, 2.7, (0, .92, .02), 'De guardia: lo escucha todo', 0), ('Idle_loop', 3.2, -10, 4, 2.4, (0, .98, .02), 'Se huele, por si acaso', 0), ('Se_bana', 1.2, 14, 4, 3.8, (.05, .92, .05), 'Feliz: canta en la ducha', 62), ('Se_bana', 3.98, 6, 4, 3.5, (.12, 1.0, .05), 'Asco: sigue igual', 62), ('Se_bana', 6.9, 12, 4, 3.4, (.06, .84, .05), 'Resignado: bueno, así soy', 62),
             ('Colonia', 1.05, 10, 4, 2.6, (.04, .94, .05), 'Coqueto', 196), ('Colonia', 2.80, 8, 4, 2.5, (0, .98, .05), 'Orgullo: huele a flores', 196), ('Colonia', 4.02, 10, 4, 2.8, (0, 1.06, .05), 'Traicionado por su margarita', 196), ('Colonia', 5.0, 12, 4, 2.5, (0, .98, .05), 'Vergüenza', 196), ('Puesto_guardado', 2.0, 14, 9, 3.6, (.06, .50, .28), 'Ilusión: guarda el puesto', 118),
             ('Puesto_guardado', 5.4, 4, 7, 3.6, (0, .62, .18), 'Soledad: no vino nadie', 118), ('Puesto_guardado', 7.35, 8, 8, 3.2, (.08, .56, .25), 'No lo puede creer', 118), ('Puesto_guardado', 9.0, 8, 8, 3.5, (.05, .58, .22), 'Llora, pero de alegría', 118), ('La_foto', 4.55, 2, 4, 1.8, (.02, .80, .22), 'Tímido: él es el de la esquina', 304), ('La_foto', 6.75, 8, 4, 2.9, (0, 1.02, .08), 'Querido: Mechita lo abraza', 304),
             ('Limpia_a_Margarita', 4.75, 12, 3, 2.8, (.02, 1.04, .08), 'Enamorado de su arma', 236), ('Malabares', 1.8, 10, 4, 3.5, (0, .92, .05), 'Travieso', 150), ('Malabares', 4.02, 12, 10, 3.9, (.05, .54, .20), 'Asco: era la podrida', 150), ('El_calcetin_formado', 3.0, 8, 10, 3.7, (.10, .50, .25), 'Disciplina: saluda a su calcetín', 40), ('Estornudo', 1.45, 14, 4, 2.6, (0, .98, .05), 'Ay, ay, ay... se viene', 330),
             ('Estornudo', 3.35, 10, 3, 2.5, (0, 1.04, .05), '¿Yo? Fue Mechita', 330), ('Cuerpo_a_tierra', 2.30, 0, 2, 2.5, (0, .30, .95), 'Miedo: ¿ya explotó?', 20), ('Victoria', 5.4, 8, 3, 2.7, (0, 1.10, .06), 'Gana y le dan un abrazo', 100), ('Duerme_loop', 1.4, -4, 8, 3.0, (.04, .54, 0), 'Duerme abrazado a su cola', 270), ('Muerte', 2.25, -34, 4, 3.0, (0, .74, .02), 'Me quiere, no me quiere...', 0)]
def _toma(a):
    import zorrillo_video as V
    c, t, g, al, d, f, campo, w, h = a; r = V.Rodaje('vida', 1, dict(texto='', clip=c, dur=99.0, campo=campo, cam=(V.C(0, g, al, d, *f),))); im = r.cuadro(t, False); q = int(720*w/h); x = (1280 - q)//2; return im[:, x:x + q]
def emociones(salida, glb):
    L = Hoja_(2400, 140 + 5*477 + 10, 'lo que siente el soldado más solo del pelotón'); Q = [(i, 468 if i % 5 == 4 else 456) for i in range(len(EMOCIONES))]
    with mp.get_context('fork').Pool(4) as p: I = p.map(_toma, [(*EMOCIONES[i][:6], EMOCIONES[i][7], w, 457) for i, w in Q], 1)
    for (i, w), im in zip(Q, I): L.panel(20 + (i % 5)*473, 140 + (i//5)*477, w, 457, im, EMOCIONES[i][6], tam=26)
    L.guardar(salida)

if __name__ == '__main__':
    a = sys.argv[1:] or ['diseno']; F = dict(diseno=(diseno, 'zorrillo_granadero.jpg'), ataques=(ataques, 'zorrillo_granadero_ataques.jpg'), emociones=(emociones, 'zorrillo_granadero_emociones.jpg'))[a[0]]; F[0](a[1] if len(a) > 1 else os.path.join(SAL, F[1]), GLB)
