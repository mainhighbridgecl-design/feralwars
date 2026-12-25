"""Láminas del Caracol ermitaño: el diseño con sus detalles, los ataques con lo que le hacen al jugador, las emociones y su tamaño junto a otros.

Los números, los estados y cómo se esquiva salen de caracol_tabla.py: si cambia uno ahí, la lámina se vuelve a sacar y queda al día.
Uso: python3 herramientas/caracol_lamina.py diseno|ataques|emociones|tamano [salida.jpg] [--rapido]
"""
import math, multiprocessing as mp, os, sys
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI)
from lamina_personaje import *
import piloto_video          # acelera el dibujo
import blando, caracol_rapido          # leer esqueletos y dibujar más rápido
RAIZ = os.path.dirname(AQUI); GLB = os.environ.get('CARACOL', os.path.join(RAIZ, 'arte3d/pruebas/caracol/Caracol_ermitano.glb')); SAL = os.path.join(RAIZ, 'referencias/monstruos'); NIVEL, NOMBRE = 'Nv 18', 'CARACOL ERMITAÑO'; ANTES = os.path.join(RAIZ, 'arte3d/monstruos/caracol_barro/modelo.glb'); RAPIDO = '--rapido' in sys.argv
rgb_ = lambda c: tuple(int(c[j:j + 2], 16) for j in (1, 3, 5))
class Hoja_(Lamina):
    def __init__(s, W, H, bajada): super().__init__(W, H, NIVEL, NOMBRE, bajada)
    def ficha(s, x, y, tx, color, tam=26, tinta=(30, 22, 46)):
        """Pastilla de color de un estado. Devuelve dónde termina."""
        f = letra(tam, 750); w = int(ImageDraw.Draw(s.o).textlength(tx, font=f) + tam*1.7); h = int(tam*1.6); k = 3; ma = Image.new('L', (w*k, h*k), 0); ImageDraw.Draw(ma).rounded_rectangle((0, 0, w*k - 1, h*k - 1), h*k//2, fill=255); s.o.paste(rgb_(color), (x, y), ma.resize((w, h), Image.LANCZOS)); d = ImageDraw.Draw(s.o); r = tam*.17; d.ellipse((x + tam*.62 - r, y + h/2 - r, x + tam*.62 + r, y + h/2 + r), fill=tinta); d.text((x + tam*1.08, y + h/2), tx, font=f, fill=tinta, anchor='lm'); return x + w
_ES = {}
def _foto(a):
    ruta, luz, w, h, clip, t, giro, alt, dist, foco, k = a; e = _ES.get(ruta) or _ES.setdefault(ruta, Escena(ruta)); k = dict(k); clip = clip if clip in e.anims else next(iter(e.anims), None); return Foto(e, luz, radio=k.pop('radio', 1.8), ss=1 if RAPIDO else 3)(w, h, clip, t, giro, alt, dist, foco, **k)
class Hoja:
    """Junta los paneles y los dibuja en paralelo."""
    def __init__(s, H, bajada, glb): s.L = Hoja_(2400, H, bajada); s.glb, s.J, s.P = glb, [], []
    def panel(s, x, y, w, h, clip, t, giro, alt, dist, foco, tx=None, tam=30, borde=0, ruta=None, luz=LUZ_JUEGO, **k): s.J.append((ruta or s.glb, luz, w, h, clip, t, giro, alt, dist, foco, k)); s.P.append((x, y, w, h, tx, borde, tam))
    def dibuja(s, p):
        for im, (x, y, w, h, tx, b, tam) in zip(p.map(_foto, s.J, 1), s.P): s.L.panel(x, y, w, h, im, tx, borde=b, tam=tam)
SA = tuple(f'FxAnillo{i}' for i in range(6))
SM = tuple([f'Fx{q}{i}' for q in ('Marca', 'Lleno') for i in range(9)] + ['FxCuna', 'FxCunaL', 'FxFranja'])
def diseno(salida, glb):
    H = Hoja(2790, 'nuevo diseño, hecho desde cero', glb); q = ('Idle_loop', .35)
    H.panel(20, 140, 1000, 1000, 'Guardia_loop', .3, -30, 5, 4.40, (.085, .84, .06), radio=1.9)
    H.panel(48, 168, 270, 270, 'REPOSO', 0, -34, 8, 3.1, (0, .40, 0), 'antes', 28, borde=5, ruta=ANTES, luz=dict(ganancia=1.0, emision=.22))
    x = [1040, 1493, 1946]; w = 434
    for i, (g, a, d, f, tx) in enumerate(((8, 5, 4.5, (.04, .86, 0), 'de frente'), (-90, 5, 4.5, (0, .86, .02), 'de perfil'), (166, 8, 4.5, (.02, .86, -.10), 'por atrás'))): H.panel(x[i], 140, w, 490, *q, g, a, d, f, tx)
    for i, (c, t, g, a, d, f, tx, kl) in enumerate((('Idle_loop', .35, -66, 6, 1.35, (-.42, .46, -.02), 'todos los días vuelve a cero', 30), ('Idle_loop', 1.3, -42, 6, 1.05, (-.36, .84, -.02), 'Ratito: vino por un ratito', 30), ('Idle_loop', .35, 176, 7, 1.70, (.03, .50, -.40), 'y puso su casa atrás', 30))): H.panel(x[i], 650, w, 490, c, t, g, a, d, f, tx, clave=kl)
    H.panel(20, 1160, 780, 560, 'Toma_te', 2.6, -14, 5, 2.5, (.10, .92, .25), 'los bigotes son sus manos'); H.panel(820, 1160, 760, 560, 'Escondido_loop', .3, -24, 7, 3.2, (.10, .66, .0), 'si no quiere visitas, cierra la puerta'); H.panel(1600, 1160, 780, 560, 'Buenas_noches', 5.0, -14, 8, 2.35, (.06, .34, .30), '...pero igual la abriga', sin=())
    w = 456; x = [20, 496, 972, 1448, 1924]
    for i, (c, t, g, a, d, f, tx, kl) in enumerate((('Idle_loop', .35, 14, 4, .78, (.42, 1.10, .60), 'duerme un fuego fatuo', -30), ('Idle_loop', .35, -20, 24, .95, (0, 1.10, .40), 'hongos de tanto estar quieto', 30), ('Idle_loop', .35, -30, 3, 1.35, (0, .72, .52), 'barba de viejo, la de los árboles', 30), ('Idle_loop', .35, -40, 10, 1.15, (-.02, 1.36, -.33), 'el campanario', 30), ('Concha_rodante', 1.0, -80, 6, 2.6, (-.05, .54, .10), 'encerrado: su pie es la tapa', 30))): H.panel(x[i], 1740, w, 330, c, t, g, a, d, f, tx, 27, clave=kl, sin=SM)
    w = 378; E = [('Duerme_loop', 1.0, 'en paz, por fin', -8, 1.0, 2.0), ('Te_vio', .62, '¿qué fue ese ruido?', -8, 1.04, 2.35), ('Te_vio', 1.75, 'shhh...', -8, 1.0, 2.0), ('Silencio', 1.45, 'aguanta, aguanta...', -8, .92, 1.95), ('Silencio', 2.10, '¡SILENCIO!', -20, 1.10, 2.95), ('Silencio', 4.9, 'perdón', -8, .96, 2.0)]
    for i, (c, t, tx, g, y, di) in enumerate(E): H.panel(20 + i*(w + 18), 2090, w if i < 5 else 2380 - (20 + 5*(w + 18)), 400, c, t, g, 4, di, (.0, y, .40), tx, 26, sin=SM + SA + ('FxSilencio',))
    with mp.get_context('fork').Pool(2) as p: H.dibuja(p)
    H.L.o = H.L.o.crop((0, 0, 2400, 2510)); H.L.guardar(salida)
# Los ataques salen del video: con el gato del juego, el pantano y las partículas. (escena, segundo del aviso, segundo en que ya le hizo lo suyo)
ATAQUES = [('Farolazo', .66, .93), ('Bigotazo', .62, 1.44), ('Portazo', 1.30, 1.83), ('Cuello_de_resorte', 1.12, 1.41), ('Concha_rodante', 1.02, 1.74), ('Templazo', 1.28, 1.84), ('Campanazo', 1.32, 2.09), ('Coletazo', .84, 1.70), ('Rastro_de_baba', 2.30, 3.45),
           ('Shhh', 1.02, 2.05), ('Fuegos_fatuos', 1.40, 2.50), ('Burbujas_de_pantano', 1.36, 2.24), ('Lluvia_de_un_siglo', 1.42, 2.62), ('Espiral_de_barro', 1.22, 2.92), ('Meditacion', 1.75, 3.95), ('La_hora_del_silencio', 2.95, 3.93), ('Silencio', 1.46, 2.22)]
_ROD = {}
def _escena(a):
    import caracol_video as V
    v, clip, t, extra = a; G = V.guiones()[v]; i = next(k for k, e in enumerate(G) if e['clip'] == clip)
    if (v, clip) not in _ROD: _ROD.clear(); _ROD[v, clip] = V.Rodaje(v, i, dict(G[i], **extra) if extra else None)
    r = _ROD[v, clip]; return r.cuadro(V.al_video_(G[i])(t), False)
def ataques(salida, glb):
    import caracol_tabla as TB
    from caracol_pantano import Pantano
    Pantano(); C, w, h, b = 3, 778, 438, 182; f = 6; L = Hoja_(2400, 210 + f*(h + b + 24) + 6, '17 ataques, y cómo esquivarlos'); d = ImageDraw.Draw(L.o)
    d.text((32, 158), 'Ocho a golpes, ocho de magia y una rabieta. Números de propuesta, en veces su ataque (ATQ). En el recuadro, cómo avisa y cuánto tiempo te da.', font=letra(30, 500), fill=LILA, anchor='lm')
    with mp.get_context('fork').Pool(2) as p: I = p.map(_escena, [('ataques', c, t, None) for c, a, s in ATAQUES for t in (a, s)], 2)
    for i in range(18):
        x, y = 20 + (i % C)*(w + 13), 196 + (i//C)*(h + b + 24); k = 3; ma = Image.new('L', (w*k, (h + b)*k), 0); ImageDraw.Draw(ma).rounded_rectangle((0, 0, w*k - 1, (h + b)*k - 1), 26*k, fill=255); L.o.paste((40, 34, 64), (x, y), ma.resize((w, h + b), Image.LANCZOS)); d = ImageDraw.Draw(L.o)
        if i == 17: _leyenda(L, d, x, y, w, h + b); continue
        clip = ATAQUES[i][0]; q = TB.DE[clip]; av, im = I[2*i], I[2*i + 1]; L.panel(x, y, w, h, im); iw, ih = 238, 134; xi, yi = (x + w - iw - 14 if clip == 'Silencio' else x + 14), y + 14; L.panel(xi, yi, iw, ih, av, r=16, borde=4); t = f"avisa {TB.num(q['aviso'])} s" if q['aviso'] else 'se cura'; L.pastilla(xi + 5, yi + ih - 39, t, 21); d = ImageDraw.Draw(L.o)
        d.text((x + 24, y + h + 32), f'{i + 1}', font=letra(34, 850), fill=ORO, anchor='lm'); n = d.textlength(f'{i + 1}', font=letra(34, 850)); d.text((x + 24 + n + 14, y + h + 32), q['nombre'], font=letra(34, 800), fill=CLARO, anchor='lm')
        da = '' if not q['danio'] else (f"{q['golpes']} de " if q['golpes'] > 1 else '') + TB.num(q['danio']) + ' × ATQ'; d.text((x + w - 24, y + h + 32), da, font=letra(30, 750), fill=(255, 214, 150), anchor='rm')
        F = [(TB.texto_estado(z), TB.color(z)) for z in q['estados']] or [('Se cura', '#8fe36a') if clip == 'Meditacion' else ('Solo daño', '#cfc8dc')]; tam = 25
        while sum(d.textlength(t, font=letra(tam, 750)) + tam*1.7 + 8 for t, _ in F) > w - 44: tam -= 1
        xx = x + 22
        for t, c in F: xx = L.ficha(xx, y + h + 64 + (25 - tam), t, c, tam) + 8
        d = ImageDraw.Draw(L.o); esq = 'Esquiva: ' + q['esquiva'] if clip != 'Meditacion' else 'Córtalo: ' + q['esquiva']; tam = 25
        while d.textlength(esq, font=letra(tam, 550)) > w - 48: tam -= 1
        d.text((x + 24, y + h + 128), esq, font=letra(tam, 550), fill=(226, 218, 240), anchor='lm'); pie = ([f"llega a {TB.num(q['alcance'])} bloques"] if q['alcance'] else []) + [f"cada {TB.num(q['espera'])} s"] + ([f"zona {TB.num(q['zona'])} s"] if q['zona'] else []) + ([f"queda abierto {TB.num(q['abre'])} s"] if q['abre'] else []) + ([f"con {int(q['vida']*100)} % de vida"] if q['vida'] < 1 else []); tp = 21
        while d.textlength('  ·  '.join(pie), font=letra(tp, 550)) > w - 48: tp -= 1
        d.text((x + 24, y + h + 160), '  ·  '.join(pie), font=letra(tp, 550), fill=LILA, anchor='lm')
    L.guardar(salida)
def _leyenda(L, d, x, y, w, h):
    d.text((x + 40, y + 58), 'Cómo leerlo', font=letra(44, 850), fill=ORO, anchor='lm'); yy = y + 128
    for c, a, t in (('#b98352', 'Café = barro', 'golpea, ensucia y frena'), ('#ffc93c', 'Oro = campana y golpes', 'te aturde o te deja sonando'), ('#4fe3cf', 'Verde agua = fuego fatuo', 'lo que despierta con el farol'), ('#a98bff', 'Violeta = silencio', 'te quita la voz y la fuerza'), ('#ff5a45', 'Rojo en el piso = aviso', 'cuando lo de adentro toca el borde, pega')):
        d.ellipse((x + 40, yy - 17, x + 74, yy + 17), fill=rgb_(c)); d.text((x + 94, yy - 14), a, font=letra(29, 750), fill=CLARO, anchor='lm'); d.text((x + 94, yy + 20), t, font=letra(25, 500), fill=(214, 206, 232), anchor='lm'); yy += 82
    for t in ('Es el más lento del pantano: nunca te persigue,', 'hace que tú te equivoques.'): d.text((x + 40, yy + 8), t, font=letra(26, 550), fill=LILA, anchor='lm'); yy += 36
EMOCIONES = [('vida', 'Idle_loop', 1.35, -14, 4, 2.7, (.02, .96, .20), 'Medio dormido, como siempre'), ('ataques', 'Te_vio', .66, -12, 3, 2.9, (.0, 1.08, .20), '¿Quién anda ahí?'), ('ataques', 'Te_vio', 1.80, -12, 3, 2.5, (0, .98, .30), 'Shhh...'), ('vida', 'Contador', 2.95, -26, 4, 2.9, (-.02, 1.0, .10), 'Un día entero sin ruido: qué paz'), ('vida', 'Contador', 4.18, -26, 4, 3.4, (-.04, 1.12, .05), '¡TOLÓN! Se acabó la paz'),
             ('vida', 'Contador', 6.75, -34, 5, 3.0, (-.05, .92, .08), 'De vuelta a cero, resignado'), ('vida', 'Toma_te', 2.55, -12, 4, 2.4, (.04, .94, .30), 'Feliz: es la hora del té'), ('vida', 'Baila', 3.05, -20, 4, 3.6, (.02, .92, .05), 'Baila si nadie lo mira'), ('vida', 'Baila', 5.22, -12, 3, 2.6, (.02, 1.08, .20), 'Lo pillaron'), ('vida', 'Baila', 6.28, -12, 4, 2.6, (.02, .98, .20), 'Ejem. Aquí no pasó nada'),
             ('vida', 'Espia', 1.22, -16, 3, 1.75, (.03, .42, .25), 'Curioso, pero a escondidas'), ('vida', 'Espia', 2.26, -14, 3, 1.75, (.03, .44, .25), 'Lo viste. Te vio'), ('vida', 'Buenas_noches', 5.1, -12, 8, 2.2, (.0, .36, .32), 'Ternura (que nadie se entere)'), ('vida', 'Duerme_loop', 1.0, -12, 5, 2.6, (.04, .96, .25), 'Duerme parado, con ella encima'), ('vida', 'Aturdido_loop', .8, -12, 4, 2.9, (.02, 1.04, .15), 'Mareado'),
             ('ataques', 'Silencio', 1.47, -14, 3, 2.7, (0, 1.0, .20), 'Aguanta, aguanta...'), ('ataques', 'Silencio', 2.14, -24, 4, 3.5, (.02, 1.12, .20), '¡SILENCIO!'), ('ataques', 'Silencio', 3.10, -10, 3, 2.6, (0, 1.08, .15), '¿Yo grité?'), ('ataques', 'Silencio', 4.95, -10, 3, 2.7, (0, 1.02, .15), 'Perdón...'), ('vida', 'Muerte', 8.95, -24, 8, 2.7, (.02, .42, .25), 'Y al final, la deja entrar')]
def emociones(salida, glb):
    from caracol_pantano import Pantano
    import caracol_video as V
    Pantano(); L = Hoja_(2400, 140 + 4*477 + 10, 'lo que siente el viejo más gruñón del pantano'); Q = [(i, 468 if i % 5 == 4 else 456) for i in range(len(EMOCIONES))]
    J = [(v, c, t, dict(tomas=[[V.C(0, g, al, dd, *f)]], tiembla=(), vel=0, z0=0, extra=(), rival=False, sin=SM + SA + ('FxShhh', 'FxSilencio', 'FxPerdon'))) for v, c, t, g, al, dd, f, _ in EMOCIONES]
    with mp.get_context('fork').Pool(2) as p: I = p.map(_escena1, J, 1)
    for (i, w), im in zip(Q, I): q = int(720*w/457); x = (1280 - q)//2; L.panel(20 + (i % 5)*473, 140 + (i//5)*477, w, 457, im[:, x:x + q], EMOCIONES[i][7], tam=26)
    L.guardar(salida)
def _escena1(a): _ROD.clear(); return _escena(a)
def tamano(salida, glb):
    """Parados en la misma línea, con una regla en gatos."""
    from caracol_rival import Jugador, pose, QUIETO
    W, H = 2400, 1130; ss = 1 if RAPIDO else 2; st = Estudio(W, H - 130, ss=ss, R=4096); st.sin_sombra = .6; g = Jugador(); alto = 1.83; T = []; D = 9.0; xs = dict(gato=-2.25, caracol=-.35, mapache=1.25, raton=2.35)
    T.append(g.tris(st, pose(QUIETO, lugar=(xs['gato'], 0, 0), mira=-14))); e = Escena(glb); q = st.triangulos(e, e.pose('Idle_loop', .35), **LUZ_JUEGO); a = math.radians(-24); R_ = np.array([[math.cos(a), 0, math.sin(a)], [0, 1, 0], [-math.sin(a), 0, math.cos(a)]]).T; T.append((q[0] @ R_.T + np.array([xs['caracol'], 0, 0]), *q[1:])); real = float(T[1][0][:, :, 1].max())
    for n, c in (('mapache', 'mapache'), ('raton', 'raton_ladron')): e2 = Escena(os.path.join(RAIZ, f'arte3d/monstruos/{c}/modelo.glb')); q = st.triangulos(e2, e2.pose('Idle_loop', .2), **LUZ_JUEGO); T.append((q[0] + np.array([xs[n], 0, 0]), *q[1:]))
    tr = []
    for y in (alto/2, alto):          # la regla va atrás, como una cinta en la pared
        for x in np.arange(-3.75, 3.75, .13): a_, b_, c_, d_ = (np.array([x + u, y + v, -1.0]) for u, v in ((0, -.005), (.07, -.005), (.07, .005), (0, .005))); tr += [[a_, b_, c_], [a_, c_, d_]]
    tr = np.array(tr); T.append((tr, np.zeros((len(tr), 3)), np.tile([.80, .76, .95], (len(tr), 1)), np.zeros(len(tr)))); st_ = st.sobre_piso(tuple(np.concatenate(x) for x in zip(*T))); cam = camara(giro=0, altura=math.radians(4), distancia=D, foco=(0, .86, 0)); im = st.dibujar(st_, cam, fov=20, amb=taller(0, 34, 48), centro=(0, .8, 0), radio=3.4, vineta=.10)
    L = Hoja_(W, H, 'su tamaño lo decides tú: esto es una propuesta'); L.o.paste(Image.fromarray(im), (0, 130)); d = ImageDraw.Draw(L.o); pos, r, u, f = cam; foc = ((H - 130)/2)/math.tan(math.radians(20)/2)
    def pt(x, y, z=0.0): v = np.array([x, y, z]) - pos; k = float(v @ f); return W/2 + float(v @ r)/k*foc, 130 + (H - 130)/2 - float(v @ u)/k*foc
    for y, tx in ((alto/2, '½ gato'), (alto, '1 gato')): a = pt(-3.42, y, -1.0); L.pastilla(max(16, int(a[0])), int(a[1]) - 52, tx, 26)
    d = ImageDraw.Draw(L.o)
    for n, tx, k in (('gato', 'Maine Coon', None), ('caracol', 'Caracol ermitaño', real/alto), ('mapache', 'Mapache chatarrero', None), ('raton', 'Ratón ladrón', None)): x, y = pt(xs[n], 0, .75); t = tx + (f': {k:.1f} gatos'.replace('.', ',') if k else ''); w = d.textlength(t, font=letra(30, 600)) + 36; L.pastilla(int(x - w/2), int(y) + 14, t, 30); d = ImageDraw.Draw(L.o)
    L.guardar(salida); print('alto', round(real, 2), 'gatos', round(real/alto, 2))
if __name__ == '__main__':
    a = [q for q in sys.argv[1:] if not q.startswith('--')] or ['diseno']; F = dict(diseno=(diseno, 'caracol_ermitano.jpg'), ataques=(ataques, 'caracol_ermitano_ataques.jpg'), emociones=(emociones, 'caracol_ermitano_emociones.jpg'), tamano=(tamano, 'caracol_ermitano_tamano.jpg'))[a[0]]; F[0](a[1] if len(a) > 1 else os.path.join(SAL, F[1]), GLB)
