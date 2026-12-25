"""Láminas de la Pulga luchadora: el diseño con sus detalles, los ataques con lo que le hacen al jugador, las emociones y su tamaño junto a otros.

Los números, los estados y cómo se esquiva salen de pulga_tabla.py: si cambia uno ahí, la lámina se vuelve a sacar y queda al día.
Uso: python3 herramientas/pulga_lamina.py diseno|ataques|emociones|tamano [salida.jpg] [--rapido]
"""
import math, multiprocessing as mp, os, sys
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI)
from lamina_personaje import *
import piloto_video          # acelera el dibujo
import blando, caracol_rapido          # leer esqueletos y dibujar más rápido
RAIZ = os.path.dirname(AQUI); GLB = os.environ.get('PULGA', os.path.join(RAIZ, 'arte3d/pruebas/pulga/Pulga_luchadora.glb')); SAL = os.path.join(RAIZ, 'referencias/monstruos'); NIVEL, NOMBRE = 'Nv 17', 'PULGA LUCHADORA'; ANTES = os.environ.get('ANTES', os.path.join(RAIZ, 'arte3d/monstruos/pulga_gigante/modelo.glb')); RAPIDO = '--rapido' in sys.argv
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
    import pulga_posturas          # posturas quietas, horneadas del mismo modelo
    glb = os.environ.get('POSTURAS') or '/tmp/pulga_posturas.glb'; pulga_posturas.hornea(glb) if not os.environ.get('POSTURAS') else None
    H = Hoja(2520, 'nuevo diseño, hecho desde cero', glb); R = 'Reposo'
    H.panel(20, 140, 1000, 1000, R, 0, -30, 5, 3.50, (-.09, .72, 0)); H.panel(48, 168, 270, 270, 'REPOSO', 0, -34, 8, 2.1, (0, .32, 0), 'antes', 28, borde=5, ruta=ANTES, luz=dict(ganancia=1.0, emision=.22))
    x = [1040, 1493, 1946]; w = 434
    for i, (c, g, a, d, f, tx) in enumerate((('Biceps', -4, 4, 3.85, (0, .76, 0), 'cuatro bíceps'), ('Guardia', -90, 4, 3.85, (0, .70, -.06), 'de perfil'), (R, 164, 9, 3.85, (0, .70, -.08), 'por atrás'))): H.panel(x[i], 140, w, 490, c, 0, g, a, d, f, tx)
    for i, (c, g, a, d, f, tx) in enumerate(((R, -40, 5, .95, (-.20, .97, .03), 'Roncha: espera el relevo hace años'), (R, 6, -2, .90, (0, .625, .10), 'campeona: ¿a quién le ganó?'), (R, -58, 2, 1.45, (.0, .24, .02), 'botas de lucha, patas de resorte'))): H.panel(x[i], 650, w, 490, c, 0, g, a, d, f, tx, 30)
    H.panel(20, 1160, 780, 560, 'Resortera', 0, -58, 8, 3.55, (0, .58, -.28), 'Roncha la tira de los tirantes... y sale volando'); H.panel(820, 1160, 760, 560, 'Patada', 0, -64, 3, 3.5, (0, .86, .02), 'la lucha es en el aire'); H.panel(1600, 1160, 780, 560, 'Duerme', 0, -40, 9, 2.85, (.02, .46, .04), 'su propia panza es el mejor sillón')
    w = 456; x = [20, 496, 972, 1448, 1924]
    for i, (c, g, a, d, f, tx, kl) in enumerate(((R, 178, 4, 1.10, (0, 1.12, -.10), 'nadie le ha visto la cara', 30), (R, -100, 5, 1.25, (0, 1.24, -.02), 'las cerdas del lomo, de cresta', 30), (R, -8, 3, 1.05, (.02, .74, .12), 'cuatro brazos, cuatro vendas', 30), ('Patada', -96, -2, 1.55, (0, .62, .12), 'panza a rayas, con púas', 30), (R, 180, 14, 1.45, (0, .72, -.28), 'su sello: una picazón', 30))): H.panel(x[i], 1740, w, 330, c, 0, g, a, d, f, tx, 27, clave=kl)
    w = 378
    for i, (c, tx) in enumerate((('Presume', 'la mejor del mundo'), ('Rabia', '¿quién dijo «bichito»?'), ('Feliz', 'le pidieron una firma'), ('Susto', '¡vio un peine!'), ('Pena', 'le contaron hasta dos'), ('Mareo', 'demasiadas vueltas'))): H.panel(20 + i*(w + 18), 2090, w if i < 5 else 2380 - (20 + 5*(w + 18)), 410, c, 0, -14, 3, 1.72, (-.035, 1.09, .05), tx, 27)
    with mp.get_context('fork').Pool(2) as p: H.dibuja(p)
    H.L.guardar(salida)
# Los ataques salen del video: con el gato del juego, el ring del pantano y las partículas. (escena, segundo del aviso, segundo en que ya le hizo lo suyo)
ATAQUES = [('Manazo', .56, .93), ('Patadas', .80, 1.24), ('Resortera', 1.10, 1.58), ('Plancha', 1.36, 2.12), ('Avion', .86, 1.75), ('Cuenta_de_tres', .96, 2.18), ('Capazo', 1.04, 1.68), ('Cinturonazo', .90, 1.22), ('Pica_pica', .96, 2.45),
           ('Ronchas', 1.56, 2.24), ('Roncha_mayor', .86, 3.10), ('Destello', .96, 1.33), ('Ola_de_picazon', 1.02, 1.84), ('Cuatro_esquinas', 1.34, 1.97), ('Invasion', 1.22, 2.36), ('Caida_del_siglo', 2.98, 3.93), ('Relevo', 1.98, 2.62)]
_ROD = {}
def _escena(a):
    import pulga_video as V
    v, clip, t, extra = a; G = V.guiones()[v]; i = next(k for k, e in enumerate(G) if e['clip'] == clip)
    if (v, clip) not in _ROD: _ROD.clear(); _ROD[v, clip] = V.Rodaje(v, i, dict(G[i], **extra) if extra else None)
    r = _ROD[v, clip]; return r.cuadro(V.al_video_(G[i])(t), False)
def _escena1(a): _ROD.clear(); return _escena(a)
def ataques(salida, glb):
    import pulga_tabla as TB
    from pulga_pantano import Pantano
    Pantano(); C, w, h, b = 3, 778, 438, 182; f = 6; L = Hoja_(2400, 210 + f*(h + b + 24) + 6, '17 ataques, y cómo esquivarlos'); d = ImageDraw.Draw(L.o)
    d.text((32, 158), 'Ocho de lucha, ocho de picazón y un relevo. Números de propuesta, en veces su ataque (ATQ). En el recuadro, cómo avisa y cuánto tiempo te da.', font=letra(30, 500), fill=LILA, anchor='lm')
    with mp.get_context('fork').Pool(2) as p: I = p.map(_escena, [('ataques', c, t, dict(sin=('FxBoing',)) if c == 'Resortera' else None) for c, a, s in ATAQUES for t in (a, s)], 2)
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
        d.text((x + 24, y + h + 128), esq, font=letra(tam, 550), fill=(226, 218, 240), anchor='lm'); pie = ([f"llega a {TB.num(q['alcance'])} bloques"] if q.get('alcance') else []) + [f"cada {TB.num(q['espera'])} s"] + ([f"zona {TB.num(q['zona'])} s"] if q.get('zona') else []) + ([f"queda abierta {TB.num(q['abre'])} s"] if q.get('abre') else []) + ([f"con {int(q['vida']*100)} % de vida"] if q.get('vida', 1) < 1 else []); tp = 21
        while d.textlength('  ·  '.join(pie), font=letra(tp, 550)) > w - 48: tp -= 1
        d.text((x + 24, y + h + 160), '  ·  '.join(pie), font=letra(tp, 550), fill=LILA, anchor='lm')
    L.guardar(salida)
RINCON = ('Capazo', 'Avion')          # el recuadro del aviso va a la derecha: a la izquierda taparía lo que pasa
def _leyenda(L, d, x, y, w, h):
    d.text((x + 40, y + 58), 'Cómo leerlo', font=letra(44, 850), fill=ORO, anchor='lm'); yy = y + 128
    for c, a, t in (('#ffe04a', 'Amarillo = golpe de lucha', 'pega con el cuerpo, la capa o el cinturón'), ('#ff63c8', 'Rosado = picazón', 'te frena, te distrae o te revienta encima'), ('#ff5a45', 'Rojo en el piso = aviso', 'cuando lo de adentro toca el borde, pega'), ('#f3efe6', 'En el suelo = pégale', 'después de cada salto grande queda abierta'), ('#4f8dff', 'Azul y amarillo = Roncha', 'si lo infla, corre para el costado')):
        d.ellipse((x + 40, yy - 17, x + 74, yy + 17), fill=rgb_(c)); d.text((x + 94, yy - 14), a, font=letra(29, 750), fill=CLARO, anchor='lm'); d.text((x + 94, yy + 20), t, font=letra(25, 500), fill=(214, 206, 232), anchor='lm'); yy += 82
    for t in ('Pelea en el aire: si le ves la sombra,', 'ya sabes dónde va a caer.'): d.text((x + 40, yy + 8), t, font=letra(26, 550), fill=LILA, anchor='lm'); yy += 36
SM = tuple([f'Fx{q}{i}' for q in ('Marca', 'Lleno') for i in range(6)] + ['FxCuna', 'FxCunaL', 'FxFranja', 'FxCruz'])
EMOCIONES = [('vida', 'Idle_loop', 1.35, -14, 3, 2.2, (-.03, 1.02, .05), 'Campeona mundial (según ella)'), ('ataques', 'Te_vio', .66, -16, 3, 2.95, (-.02, 1.24, .05), '¡Un rival! ¡Por fin!'), ('ataques', 'Te_vio', 2.16, -22, 3, 2.3, (0, .98, .15), 'Tú. Sí, tú'), ('vida', 'Posa', 1.64, -14, 3, 2.3, (0, 1.0, .05), 'Un beso por cada bíceps'), ('vida', 'Posa', 4.26, -14, 3, 2.1, (-.03, 1.04, .05), 'La sonrisa de la tele'),
             ('vida', 'Relevo_sola', 1.24, -24, 4, 1.8, (-.14, 1.0, .05), 'Roncha: ¿ahora sí me toca?'), ('vida', 'Relevo_sola', 3.05, -24, 4, 1.9, (-.10, 1.0, .05), 'Roncha: otra vez será...'), ('vida', 'Se_rasca', 1.62, -26, 5, 2.4, (0, .72, .05), 'Ahí... justo ahí...'), ('vida', 'Se_rasca', 3.34, -20, 8, 2.75, (.02, .66, .20), 'Resultó ser una admiradora'), ('vida', 'Peine', 1.76, -16, 4, 3.1, (-.05, 1.20, .08), '¡¡UN PEINE!!'),
             ('vida', 'Lava_la_mascara', .66, -14, 3, 2.3, (0, 1.02, .05), '¿Alguien mira?'), ('vida', 'Lava_la_mascara', 3.30, -12, 3, 2.8, (0, 1.06, .08), 'La cara no se la muestra a nadie'), ('vida', 'Entrena', 2.60, -40, 6, 2.9, (0, .66, .10), 'Uno, dos... uno, dos...'), ('vida', 'Firma', 2.98, -12, 3, 2.0, (0, .98, .15), 'Un autógrafo para ti'), ('vida', 'Victoria', 1.56, -18, 3, 3.0, (0, 1.16, .02), '¡Campeona otra vez!'),
             ('ataques', 'Ola_de_picazon', .86, -26, 3, 2.3, (0, .94, .10), 'Aguanta la picazón... aguanta...'), ('vida', 'Aturdido_loop', .9, -14, 4, 2.7, (0, 1.06, .05), 'Mareada'), ('vida', 'Duerme_loop', 2.0, -28, 6, 2.3, (0, .74, .05), 'Duerme abrazada a Roncha'), ('ataques', 'Caida_del_siglo', 5.30, -32, 8, 2.9, (-.04, .48, .05), 'Todo calculado'), ('vida', 'Muerte', 9.05, -20, 10, 2.4, (-.02, .40, .05), 'Perdió... pero Roncha dice que no')]
def emociones(salida, glb):
    from pulga_pantano import Pantano
    import pulga_video as V
    Pantano(); L = Hoja_(2400, 140 + 4*477 + 10, 'todo lo que siente una campeona'); Q = [(i, 468 if i % 5 == 4 else 456) for i in range(len(EMOCIONES))]
    J = [(v, c, t, dict(tomas=[[V.C(0, g, al, dd, *f)]], tiembla=(), vel=0, z0=0, extra=(), rival=False, sin=SM)) for v, c, t, g, al, dd, f, _ in EMOCIONES]
    with mp.get_context('fork').Pool(2) as p: I = p.map(_escena1, J, 1)
    for (i, w), im in zip(Q, I): q = int(720*w/457); x = (1280 - q)//2; L.panel(20 + (i % 5)*473, 140 + (i//5)*477, w, 457, im[:, x:x + q], EMOCIONES[i][7], tam=26)
    L.guardar(salida)
def tamano(salida, glb):
    """Parados en la misma línea, con una regla en gatos."""
    from caracol_rival import Jugador, pose, QUIETO
    W, H = 2400, 1130; ss = 1 if RAPIDO else 2; st = Estudio(W, H - 130, ss=ss, R=4096); st.sin_sombra = .6; g = Jugador(); alto = 1.83; T = []; D = 9.0; xs = dict(gato=-2.35, pulga=-.98, antes=.48, caracol=2.05); CAR = os.environ.get('CARACOL', os.path.join(RAIZ, 'arte3d/pruebas/caracol/Caracol_ermitano.glb'))
    T.append(g.tris(st, pose(QUIETO, lugar=(xs['gato'], 0, 0), mira=-14))); e = Escena(glb); q = st.triangulos(e, e.pose('Idle_loop', .35), **LUZ_JUEGO); a = math.radians(-24); R_ = np.array([[math.cos(a), 0, math.sin(a)], [0, 1, 0], [-math.sin(a), 0, math.cos(a)]]).T; T.append((q[0] @ R_.T + np.array([xs['pulga'], 0, 0]), *q[1:])); real = float(T[1][0][:, :, 1].max())
    e2 = Escena(ANTES); c2 = 'Idle_loop' if 'Idle_loop' in e2.anims else next(iter(e2.anims), None); q = st.triangulos(e2, e2.pose(c2, .2), ganancia=1.0, emision=.22); T.append((q[0] @ R_.T + np.array([xs['antes'], 0, 0]), *q[1:])); viejo = float(q[0][:, :, 1].max())
    if os.path.exists(CAR): e3 = Escena(CAR); q = st.triangulos(e3, e3.pose('Idle_loop', .35), **LUZ_JUEGO); T.append((q[0] @ R_.T + np.array([xs['caracol'], 0, 0]), *q[1:]))
    tr = []
    for y in (alto/2, alto):          # la regla va atrás, como una cinta en la pared
        for x in np.arange(-3.75, 3.75, .13): a_, b_, c_, d_ = (np.array([x + u, y + v, -1.0]) for u, v in ((0, -.005), (.07, -.005), (.07, .005), (0, .005))); tr += [[a_, b_, c_], [a_, c_, d_]]
    tr = np.array(tr); T.append((tr, np.zeros((len(tr), 3)), np.tile([.80, .76, .95], (len(tr), 1)), np.zeros(len(tr)))); st_ = st.sobre_piso(tuple(np.concatenate(x) for x in zip(*T))); cam = camara(giro=0, altura=math.radians(4), distancia=D, foco=(0, .86, 0)); im = st.dibujar(st_, cam, fov=20, amb=taller(0, 34, 48), centro=(0, .8, 0), radio=3.4, vineta=.10)
    L = Hoja_(W, H, 'su tamaño lo decides tú: esto es una propuesta'); L.o.paste(Image.fromarray(im), (0, 130)); d = ImageDraw.Draw(L.o); pos, r, u, f = cam; foc = ((H - 130)/2)/math.tan(math.radians(20)/2)
    def pt(x, y, z=0.0): v = np.array([x, y, z]) - pos; k = float(v @ f); return W/2 + float(v @ r)/k*foc, 130 + (H - 130)/2 - float(v @ u)/k*foc
    for y, tx in ((alto/2, '½ gato'), (alto, '1 gato')): a = pt(-3.42, y, -1.0); L.pastilla(max(16, int(a[0])), int(a[1]) - 52, tx, 26)
    d = ImageDraw.Draw(L.o)
    for n, tx, k in (('gato', 'Maine Coon', None), ('pulga', 'Pulga luchadora', real/alto), ('antes', 'la de hoy', viejo/alto), ('caracol', 'Caracol ermitaño', None)): x, y = pt(xs[n], 0, .75); t = tx + (f': {k:.2f} gatos'.replace('.', ',') if k else ''); w = d.textlength(t, font=letra(30, 600)) + 36; L.pastilla(int(x - w/2), int(y) + 14, t, 30); d = ImageDraw.Draw(L.o)
    L.guardar(salida); print('alto', round(real, 2), 'gatos', round(real/alto, 2), 'la de hoy', round(viejo, 2))
if __name__ == '__main__':
    a = [q for q in sys.argv[1:] if not q.startswith('--')] or ['diseno']; F = dict(diseno=(diseno, 'pulga_luchadora.jpg'), ataques=(ataques, 'pulga_luchadora_ataques.jpg'), emociones=(emociones, 'pulga_luchadora_emociones.jpg'), tamano=(tamano, 'pulga_luchadora_tamano.jpg'))[a[0]]; F[0](a[1] if len(a) > 1 else os.path.join(SAL, F[1]), GLB)
