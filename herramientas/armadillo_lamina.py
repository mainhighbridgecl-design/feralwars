"""Láminas del Armadillo caballero: el diseño con sus detalles, los ataques con lo que le hacen al jugador, las emociones y su tamaño junto a otros.

Los números, los estados y cómo se esquiva salen de armadillo_tabla.py: si cambia uno ahí, la lámina se vuelve a sacar y queda al día.
Uso: python3 herramientas/armadillo_lamina.py diseno|ataques|emociones|tamano [salida.jpg] [--rapido]
"""
import math, multiprocessing as mp, os, sys
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI)
from lamina_personaje import *
import piloto_video          # acelera el dibujo
import blando, caracol_rapido          # leer esqueletos y dibujar más rápido
RAIZ = os.path.dirname(AQUI); GLB = os.environ.get('ARMADILLO', os.path.join(RAIZ, 'arte3d/pruebas/armadillo/Armadillo_caballero.glb')); SAL = os.path.join(RAIZ, 'referencias/monstruos'); NIVEL, NOMBRE = 'Nv 20', 'ARMADILLO CABALLERO'; ANTES = os.environ.get('ANTES', os.path.join(RAIZ, 'arte3d/monstruos/armadillo_acorazado/modelo.glb')); RAPIDO = '--rapido' in sys.argv
rgb_ = lambda c: tuple(int(c[j:j + 2], 16) for j in (1, 3, 5))
class Hoja_(Lamina):
    def __init__(s, W, H, bajada): super().__init__(W, H, NIVEL, NOMBRE, bajada)
    def ficha(s, x, y, tx, color, tam=26, tinta=(30, 22, 46)):
        """Pastilla de color de un estado. Devuelve dónde termina."""
        f = letra(tam, 750); w = int(ImageDraw.Draw(s.o).textlength(tx, font=f) + tam*1.7); h = int(tam*1.6); k = 3; ma = Image.new('L', (w*k, h*k), 0); ImageDraw.Draw(ma).rounded_rectangle((0, 0, w*k - 1, h*k - 1), h*k//2, fill=255); s.o.paste(rgb_(color), (x, y), ma.resize((w, h), Image.LANCZOS)); d = ImageDraw.Draw(s.o); r = tam*.17; d.ellipse((x + tam*.62 - r, y + h/2 - r, x + tam*.62 + r, y + h/2 + r), fill=tinta); d.text((x + tam*1.08, y + h/2), tx, font=f, fill=tinta, anchor='lm'); return x + w
_ES = {}
def _foto(a):
    ruta, luz, w, h, clip, t, giro, alt, dist, foco, k = a; e = _ES.get(ruta) or _ES.setdefault(ruta, Escena(ruta)); k = dict(k); clip = clip if clip in e.anims else next(iter(e.anims), None); return Foto(e, luz, radio=k.pop('radio', 1.6), ss=1 if RAPIDO else 3)(w, h, clip, t, giro, alt, dist, foco, **k)
class Hoja:
    """Junta los paneles y los dibuja en paralelo."""
    def __init__(s, H, bajada, glb): s.L = Hoja_(2400, H, bajada); s.glb, s.J, s.P = glb, [], []
    def panel(s, x, y, w, h, clip, t, giro, alt, dist, foco, tx=None, tam=30, borde=0, ruta=None, luz=LUZ_JUEGO, **k): s.J.append((ruta or s.glb, luz, w, h, clip, t, giro, alt, dist, foco, k)); s.P.append((x, y, w, h, tx, borde, tam))
    def dibuja(s, p):
        for im, (x, y, w, h, tx, b, tam) in zip(p.map(_foto, s.J, 1), s.P): s.L.panel(x, y, w, h, im, tx, borde=b, tam=tam)
def diseno(salida, glb):
    import armadillo_posturas          # posturas quietas, horneadas del mismo modelo
    glb = os.environ.get('POSTURAS') or '/tmp/armadillo_posturas.glb'; armadillo_posturas.hornea(glb) if not os.environ.get('POSTURAS') else None
    H = Hoja(2520, 'minijefe · hecho desde cero', glb); R = 'Reposo'
    H.panel(20, 140, 1000, 1000, R, 0, -27, 4, 6.7, (-.02, 1.20, .1)); H.panel(48, 168, 270, 270, 'REPOSO', 0, -34, 10, 4.3, (0, .42, 0), 'antes', 28, borde=5, ruta=ANTES, luz=dict(ganancia=1.0, emision=.22))
    x = [1040, 1493, 1946]; w = 434
    for i, (c, g, a, d, f, tx) in enumerate((('Clanc', -14, 3, 3.15, (-.02, 1.72, .1), 'la visera: ¡CLANC!'), ('Guardia', -88, 4, 7.4, (0, 1.02, .10), 'de perfil'), (R, 168, 9, 6.9, (0, 1.14, -.2), 'por atrás'))): H.panel(x[i], 140, w, 490, c, 0, g, a, d, f, tx)
    for i, (c, g, a, d, f, tx) in enumerate(((R, -16, 6, 1.45, (-.94, .29, .72), 'Miga, su escudera: lo carga todo'), (R, -30, 2, 2.05, (-.72, .86, .55), 'su escudo: para no olvidar'), (R, -8, 2, 1.85, (.02, .93, .3), 'su sello: él mismo, de bola'))): H.panel(x[i], 650, w, 490, c, 0, g, a, d, f, tx, 30)
    H.panel(20, 1160, 780, 560, 'Montado', 0, -44, 4, 5.9, (.16, 1.08, .20), 'caballero sin caballo: lo lleva una hormiga'); H.panel(820, 1160, 760, 560, 'Bola', 0, -30, 8, 4.7, (.12, .90, 0), 'se cierra en una bola perfecta'); H.panel(1600, 1160, 780, 560, 'Lengua', 0, -58, 7, 5.35, (.02, .84, .60), 'juró no comérsela... su lengua no juró nada')
    w = 456; x = [20, 496, 972, 1448, 1924]
    for i, (c, g, a, d, f, tx, kl) in enumerate(((R, -30, 3, 1.9, (.86, 2.12, .36), 'lanza de torneo, con corona', 30), (R, -40, 10, 1.75, (.04, .30, .16), 'la armadura no le cubre las garras', 30), (R, 180, 6, 2.05, (0, .40, -.95), 'la cola: una maza de púas', 30), ('Lengua', -42, 2, 1.30, (-.31, .53, .28), 'un salero, «por si acaso»', 30), ('Duerme', -52, 9, 5.0, (.02, .78, -.12), 'duerme 16 horas al día', 30))): H.panel(x[i], 1740, w, 330, c, 0, g, a, d, f, tx, 27, clave=kl)
    w = 378
    for i, (c, tx) in enumerate(((R, 'a sus órdenes'), ('Rabia', '«¿lata, dijiste?»'), ('Feliz', 'le dijeron «sir»'), ('Susto', '¡el bigote!'), ('Pena', 'nadie quiere justar'), ('Mareo', 'rodó cuesta abajo'))): H.panel(20 + i*(w + 18), 2090, w if i < 5 else 2380 - (20 + 5*(w + 18)), 410, c, 0, -14, 3, 2.95, (-.02, 1.74, .12), tx, 27)
    with mp.get_context('fork').Pool(2) as p: H.dibuja(p)
    H.L.guardar(salida)
# Los ataques salen del video: con el gato del juego, la liza y las partículas. (escena, segundo del aviso, segundo en que ya le hizo lo suyo)
ATAQUES = [('Lanzazo', .62, .93), ('Escudazo', .74, 1.07), ('Colazo', .88, 1.19), ('Justa', 1.40, 2.13), ('Rodada', 1.12, 1.73), ('Topo', 1.92, 2.62), ('Catapulta', 1.88, 2.46), ('Molinete', 1.20, 1.60), ('Guantazo', 1.20, 1.52),
           ('Titulos', 1.52, 2.14), ('Lenguazo', 1.04, 1.62), ('Colonia', 1.36, 2.36), ('Lluvia', 1.30, 2.28), ('Estandarte', 1.30, 2.14), ('Muralla', 1.24, 2.02), ('Caballo', 3.02, 4.28), ('Montura', 1.92, 2.62)]
_ROD = {}
def _escena(a):
    import armadillo_video as V
    v, clip, t, extra = a; G = V.guiones()[v]; i = next(k for k, e in enumerate(G) if e['clip'] == clip)
    if (v, clip) not in _ROD: _ROD.clear(); _ROD[v, clip] = V.Rodaje(v, i, dict(G[i], **extra) if extra else None)
    r = _ROD[v, clip]; return r.cuadro(V.al_video_(G[i])(t), False)
def _escena1(a): _ROD.clear(); return _escena(a)
def ataques(salida, glb):
    import armadillo_tabla as TB
    from armadillo_liza import Liza
    Liza(); C, w, h, b = 3, 778, 438, 182; f = 6; L = Hoja_(2400, 210 + f*(h + b + 24) + 6, '17 ataques, y cómo esquivarlos'); d = ImageDraw.Draw(L.o)
    d.text((32, 158), 'Ocho de acero, cinco de honor, tres de hormigas y uno de lengua. Números de propuesta, en veces su ataque (ATQ). En el recuadro, cómo avisa y cuánto tiempo te da.', font=letra(28, 500), fill=LILA, anchor='lm')
    with mp.get_context('fork').Pool(2) as p: I = p.map(_escena, [('ataques', c, t, dict(sin=CALLA[c]) if c in CALLA else None) for c, a, s in ATAQUES for t in (a, s)], 2)
    for i in range(18):
        x, y = 20 + (i % C)*(w + 13), 196 + (i//C)*(h + b + 24); k = 3; ma = Image.new('L', (w*k, (h + b)*k), 0); ImageDraw.Draw(ma).rounded_rectangle((0, 0, w*k - 1, (h + b)*k - 1), 26*k, fill=255); L.o.paste((40, 34, 64), (x, y), ma.resize((w, h + b), Image.LANCZOS)); d = ImageDraw.Draw(L.o)
        if i == 17: _leyenda(L, d, x, y, w, h + b); continue
        clip = ATAQUES[i][0]; q = TB.DE[clip]; av, im = I[2*i], I[2*i + 1]; L.panel(x, y, w, h, im); iw, ih = 238, 134; xi, yi = (x + w - iw - 14 if clip in RINCON else x + 14), y + 14; L.panel(xi, yi, iw, ih, av, r=16, borde=4); L.pastilla(xi + 5, yi + ih - 39, f"avisa {TB.num(q['aviso'])} s", 21); d = ImageDraw.Draw(L.o)
        d.text((x + 24, y + h + 32), f'{i + 1}', font=letra(34, 850), fill=ORO, anchor='lm'); n = d.textlength(f'{i + 1}', font=letra(34, 850)); d.text((x + 24 + n + 14, y + h + 32), q['nombre'], font=letra(34, 800), fill=CLARO, anchor='lm')
        da = '' if not q['danio'] else (f"{q['golpes']} de " if q['golpes'] > 1 else '') + TB.num(q['danio']) + ' × ATQ'; d.text((x + w - 24, y + h + 32), da, font=letra(30, 750), fill=(255, 214, 150), anchor='rm')
        F = [(TB.texto_estado(z), TB.color(z)) for z in q['estados']] or [('Solo daño', '#cfc8dc')]; tam = 25
        while sum(d.textlength(t, font=letra(tam, 750)) + tam*1.7 + 8 for t, _ in F) > w - 44: tam -= 1
        xx = x + 22
        for t, c in F: xx = L.ficha(xx, y + h + 64 + (25 - tam), t, c, tam) + 8
        d = ImageDraw.Draw(L.o); esq = 'Esquiva: ' + q['esquiva']; tam = 25
        while d.textlength(esq, font=letra(tam, 550)) > w - 48: tam -= 1
        d.text((x + 24, y + h + 128), esq, font=letra(tam, 550), fill=(226, 218, 240), anchor='lm'); pie = ([f"llega a {TB.num(q['alcance'])} bloques"] if q.get('alcance') else []) + [f"cada {TB.num(q['espera'])} s"] + ([f"zona {TB.num(q['zona'])} s"] if q.get('zona') else []) + ([f"queda abierto {TB.num(q['abre'])} s"] if q.get('abre') else []) + ([f"con {int(q['vida']*100)} % de vida"] if q.get('vida', 1) < 1 else []); tp = 21
        while d.textlength('  ·  '.join(pie), font=letra(tp, 550)) > w - 48: tp -= 1
        d.text((x + 24, y + h + 160), '  ·  '.join(pie), font=letra(tp, 550), fill=LILA, anchor='lm')
    L.guardar(salida)
RINCON = ('Topo', 'Lluvia', 'Guantazo', 'Titulos', 'Lenguazo', 'Colonia'); CALLA = dict(Guantazo=('FxPaf',), Estandarte=('FxHonor',), Lluvia=('FxPum',))          # el recuadro del aviso va a la derecha: a la izquierda taparía lo que pasa
def _leyenda(L, d, x, y, w, h):
    d.text((x + 40, y + 58), 'Cómo leerlo', font=letra(44, 850), fill=ORO, anchor='lm'); yy = y + 128
    for c, a, t in (('#e8ecff', 'Chispa blanca = acero', 'lanza, escudo, cola o su propio caparazón'), ('#ffc24a', 'Dorado = honor', 'su magia: escudos, lanzas y campos de luz'), ('#ff5a45', 'Rojo en el piso = aviso', 'cuando lo de adentro toca el borde, pega'), ('#f3efe6', 'Mareado o de espaldas = pégale', 'después de lo grande queda abierto'), ('#e0452f', 'Hormigas = colonia', 'cuando Miga silba, mira tus pies')):
        d.ellipse((x + 40, yy - 17, x + 74, yy + 17), fill=rgb_(c)); d.text((x + 94, yy - 14), a, font=letra(29, 750), fill=CLARO, anchor='lm'); d.text((x + 94, yy + 20), t, font=letra(25, 500), fill=(214, 206, 232), anchor='lm'); yy += 82
    for t in ('Es un caballero: todo lo anuncia y todo va', 'derecho. El que se corre al costado, gana.'): d.text((x + 40, yy + 8), t, font=letra(26, 550), fill=LILA, anchor='lm'); yy += 36
SM = tuple([f'Fx{q}{i}' for q in ('Marca', 'Lleno') for i in range(6)] + ['FxCuna', 'FxCunaL', 'FxFranja'])
EMOCIONES = [('vida', 'Idle_loop', 4.60, -18, 3, 3.3, (.02, 1.62, .10), 'Listo para el torneo'), ('ataques', 'Te_vio', .44, -24, 3, 3.5, (.02, 1.72, .10), '¡Un rival! ¡Uno de verdad!'), ('ataques', 'Te_vio', .98, -30, 3, 3.7, (.10, 1.58, .20), '¡ALTO AHÍ!'), ('vida', 'Reverencia', 2.06, -34, 6, 2.9, (-.45, .62, .62), 'Miga y la pluma: ¡aachís!'), ('vida', 'La_lengua', 2.45, -46, 5, 3.5, (.02, 1.10, .50), 'Una probadita no es comérsela'),
             ('vida', 'La_lengua', 3.44, -36, 4, 3.3, (.0, 1.48, .30), '¡La lengua! ¡Otra vez!'), ('vida', 'La_lengua', 4.68, -22, 3, 3.1, (.0, 1.62, .15), 'Aquí no ha pasado nada'), ('vida', 'Pule', 3.52, -28, 4, 3.1, (.05, 1.52, .30), 'Pero qué elegancia'), ('vida', 'Aceite', 1.95, 2, 4, 3.5, (.20, 1.52, .15), 'Miga... el codo...'), ('vida', 'Aceite', 3.34, 0, 4, 3.6, (.20, 1.52, .15), '¡Como nuevo!'),
             ('vida', 'Susto', 1.42, -16, 3, 2.9, (.02, 1.60, .20), 'Que nadie se mueva...'), ('vida', 'Susto', 1.76, -20, 3, 3.6, (.02, 1.58, .15), '¡¡UNA HOJA!!'), ('vida', 'Nombra_a_Miga', 4.08, -146, 5, 1.75, (-.02, .42, 1.62), 'Miga: su única sonrisa'), ('vida', 'Nombra_a_Miga', 4.20, -18, 3, 3.2, (.0, 1.55, .15), 'Le entró una basurita al ojo'), ('vida', 'Ensalada', 2.02, -48, 4, 3.4, (.02, 1.48, .35), 'Lechuga. Qué... rico.'),
             ('ataques', 'Caballo', 2.42, -36, 4, 4.3, (.0, 2.95, .35), 'Por fin: ¡un caballo!'), ('ataques', 'Caballo', 7.26, -46, 9, 4.6, (-.05, .86, 6.95), 'Se le desarmó el caballo'), ('ataques', 'Titulos', 3.36, -34, 3, 3.6, (.10, 1.55, .30), 'Ni él llega al último título'), ('vida', 'Duerme_loop', 2.0, -40, 9, 3.9, (.0, .92, .05), 'Dieciséis horas al día'), ('vida', 'Muerte', 5.52, -14, 9, 4.0, (-.62, .72, -.10), 'Su lengua solo se despedía')]
def emociones(salida, glb):
    from armadillo_liza import Liza
    import armadillo_video as V
    Liza(); L = Hoja_(2400, 140 + 4*477 + 10, 'todo lo que siente un caballero'); Q = [(i, 468 if i % 5 == 4 else 456) for i in range(len(EMOCIONES))]
    J = [(v, c, t, dict(tomas=[[V.C(0, g, al, dd, *f)]], tiembla=(), vel=0, z0=0, extra=(), rival=False, sin=SM)) for v, c, t, g, al, dd, f, _ in EMOCIONES]
    with mp.get_context('fork').Pool(2) as p: I = p.map(_escena1, J, 1)
    for (i, w), im in zip(Q, I): q = int(720*w/457); x = (1280 - q)//2; L.panel(20 + (i % 5)*473, 140 + (i//5)*477, w, 457, im[:, x:x + q], EMOCIONES[i][7], tam=26)
    L.guardar(salida)
HOY = 1.75          # la escala con que sale el de hoy en juego/datos/monstruos.json
def tamano(salida, glb):
    """Parados en la misma línea, con una regla en gatos."""
    from caracol_rival import Jugador, pose, QUIETO
    W, H = 2400, 1190; ss = 1 if RAPIDO else 2; st = Estudio(W, H - 130, ss=ss, R=4096); st.sin_sombra = .6; g = Jugador(); alto = 1.83; T = []; D = 11.6; xs = dict(gato=-3.60, armadillo=-1.72, antes=.64, caracol=2.40, pulga=3.74)
    T.append(g.tris(st, pose(QUIETO, lugar=(xs['gato'], 0, 0), mira=-14))); e = Escena(glb); M = e.pose('Idle_loop', .35); q = st.triangulos(e, M, **LUZ_JUEGO); a = math.radians(-20); R_ = np.array([[math.cos(a), 0, math.sin(a)], [0, 1, 0], [-math.sin(a), 0, math.cos(a)]]).T; T.append((q[0] @ R_.T + np.array([xs['armadillo'], 0, 0]), *q[1:]))
    import armadillo; m_ = armadillo.construir(con_clips=False).piezas['Yelmo']; i = [n.get('name') for n in e.nodos].index('Yelmo'); v = np.concatenate([np.asarray(c[0], float) for c in m_['caras']]) - m_['pivote']; real = float((v @ M[i][:3, :3].T + M[i][:3, 3])[:, 1].max())          # hasta la punta del yelmo: la pluma y la lanza no cuentan
    e2 = Escena(ANTES); c2 = 'Idle_loop' if 'Idle_loop' in e2.anims else next(iter(e2.anims), None); q = st.triangulos(e2, e2.pose(c2, .2), ganancia=1.0, emision=.22); T.append(((q[0]*HOY) @ R_.T + np.array([xs['antes'], 0, 0]), *q[1:])); viejo = float(q[0][:, :, 1].max())*HOY; hay = []
    for n, ruta in (('caracol', os.environ.get('CARACOL', os.path.join(RAIZ, 'arte3d/pruebas/caracol/Caracol_ermitano.glb'))), ('pulga', os.environ.get('PULGA', os.path.join(RAIZ, 'arte3d/pruebas/pulga/Pulga_luchadora.glb')))):
        if os.path.exists(ruta): e3 = Escena(ruta); q = st.triangulos(e3, e3.pose('Idle_loop', .35), **LUZ_JUEGO); T.append((q[0] @ R_.T + np.array([xs[n], 0, 0]), *q[1:])); hay.append(n)
    tr = []
    for y in (alto/2, alto):          # la regla va atrás, como una cinta en la pared
        for x in np.arange(-4.9, 4.9, .13): a_, b_, c_, d_ = (np.array([x + u, y + v, -1.0]) for u, v in ((0, -.005), (.07, -.005), (.07, .005), (0, .005))); tr += [[a_, b_, c_], [a_, c_, d_]]
    tr = np.array(tr); T.append((tr, np.zeros((len(tr), 3)), np.tile([.80, .76, .95], (len(tr), 1)), np.zeros(len(tr)))); st_ = st.sobre_piso(tuple(np.concatenate(x) for x in zip(*T))); cam = camara(giro=0, altura=math.radians(4), distancia=D, foco=(0, 1.24, 0)); im = st.dibujar(st_, cam, fov=20, amb=taller(0, 34, 48), centro=(0, .8, 0), radio=4.6, vineta=.10)
    L = Hoja_(W, H, 'el tamaño lo decides tú'); L.o.paste(Image.fromarray(im), (0, 130)); d = ImageDraw.Draw(L.o); pos, r, u, f = cam; foc = ((H - 130)/2)/math.tan(math.radians(20)/2)
    def pt(x, y, z=0.0): v = np.array([x, y, z]) - pos; k = float(v @ f); return W/2 + float(v @ r)/k*foc, 130 + (H - 130)/2 - float(v @ u)/k*foc
    for y, tx in ((alto/2, '½ gato'), (alto, '1 gato')): a = pt(-5.0, y, -1.0); L.pastilla(max(14, int(a[0])), int(a[1]) - 52, tx, 24)
    d = ImageDraw.Draw(L.o)
    for n, tx, k in (('gato', 'Maine Coon', None), ('armadillo', 'Armadillo caballero', real/alto), ('antes', 'el de hoy', viejo/alto), ('caracol', 'Caracol ermitaño', None), ('pulga', 'Pulga luchadora', None)):
        if n in ('caracol', 'pulga') and n not in hay: continue
        x, y = pt(xs[n], 0, .75); t = tx + (f': {k:.2f} gatos'.replace('.', ',') if k else ''); w = d.textlength(t, font=letra(28, 600)) + 36; L.pastilla(int(x - w/2), int(y) + 14, t, 28); d = ImageDraw.Draw(L.o)
    L.guardar(salida); print('alto', round(real, 2), 'gatos', round(real/alto, 2), 'el de hoy', round(viejo, 2))
if __name__ == '__main__':
    a = [q for q in sys.argv[1:] if not q.startswith('--')] or ['diseno']; F = dict(diseno=(diseno, 'armadillo_caballero.jpg'), ataques=(ataques, 'armadillo_caballero_ataques.jpg'), emociones=(emociones, 'armadillo_caballero_emociones.jpg'), tamano=(tamano, 'armadillo_caballero_tamano.jpg'))[a[0]]; F[0](a[1] if len(a) > 1 else os.path.join(SAL, F[1]), GLB)
