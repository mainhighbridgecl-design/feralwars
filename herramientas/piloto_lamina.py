"""Láminas del Halcón Piloto: el diseño con sus detalles, los ataques y las emociones.

Uso: python3 herramientas/piloto_lamina.py diseno|ataques|emociones [salida.jpg]
"""
import multiprocessing as mp, os, sys
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI)
from lamina_personaje import *
RAIZ = os.path.dirname(AQUI); GLB = os.environ.get('HALCON', os.path.join(RAIZ, 'arte3d/pruebas/piloto/Halcon_piloto.glb')); SAL = os.path.join(RAIZ, 'referencias/monstruos'); LINCE = os.path.join(RAIZ, 'arte3d/pruebas/comando/Lince_comando.glb'); NOMBRE = 'HALCÓN PILOTO'
class Hoja_(Lamina):
    """Sin nivel ni rango: todavía no están decididos."""
    def __init__(s, W, H, bajada): super().__init__(W, H, '', '', bajada); ImageDraw.Draw(s.o).text((28, 18), NOMBRE, font=letra(84, 900), fill=CLARO)
def _foto(a): ruta, luz, w, h, clip, t, giro, alt, dist, foco, k = a; return Foto(ruta, luz, radio=k.pop('radio', 1.7))(w, h, clip, t, giro, alt, dist, foco, **k)
class Hoja:
    """Junta los paneles y los dibuja en paralelo."""
    def __init__(s, H, bajada, glb): s.L = Hoja_(2400, H, bajada); s.glb, s.J, s.P = glb, [], []
    def panel(s, x, y, w, h, clip, t, giro, alt, dist, foco, tx=None, tam=30, borde=0, ruta=None, luz=LUZ_JUEGO, **k): s.J.append((ruta or s.glb, luz, w, h, clip, t, giro, alt, dist, foco, k)); s.P.append((x, y, w, h, tx, borde, tam))
    def guardar(s, ruta):
        with mp.get_context('fork').Pool(4) as p: I = p.map(_foto, s.J, 1)
        for im, (x, y, w, h, tx, b, tam) in zip(I, s.P): s.L.panel(x, y, w, h, im, tx, borde=b, tam=tam)
        s.L.guardar(ruta)
def diseno(salida, glb):
    H = Hoja(2532, 'el as del campamento, hecho desde cero', glb); q = ('Idle_loop', .3)
    H.panel(20, 140, 1000, 1000, 'Te_vio', 2.05, -24, 4, 5.0, (-.24, .94, .0), radio=2.2)
    x = [1040, 1493, 1946]; w = 434
    for i, (g, a, d, f, tx) in enumerate(((20, 5, 3.7, (0, .74, 0), 'de frente'), (-90, 4, 3.7, (0, .74, -.02), 'de perfil'), (162, 8, 3.7, (0, .74, -.05), 'por atrás'))): H.panel(x[i], 140, w, 490, *q, g, a, d, f, tx)
    for i, (c, t, g, a, d, f, tx, kl) in enumerate((('Idle_loop', 2.25, 30, 10, .80, (.17, 1.31, .05), 'Hélice, su copiloto', 30), ('Te_vio', 1.9, -26, 2, 1.55, (0, 1.12, .16), 'visera abajo: hora de pelear', 28), ('Idle_loop', .3, -112, 10, 1.45, (-.02, 1.14, -.02), 'una marca por cada recluta vencido', 30))): H.panel(x[i], 650, w, 490, c, t, g, a, d, f, tx, clave=kl)
    H.panel(20, 1160, 1180, 560, 'Planeo_loop', 0, -30, 40, 3.4, (-.16, 1.60, .0), 'en el aire: alas de bloques con plumas que se abren una por una', radio=2.4); H.panel(1220, 1160, 578, 560, 'Picada_loop', .1, -62, 4, 3.9, (0, 1.95, .30), 'en picada', radio=2.4); H.panel(1820, 1160, 560, 560, 'Suspendido_loop', .14, -20, -4, 5.1, (.10, 1.60, .0), 'suspendido, garras listas', radio=2.4)
    w = 575; x = [20, 615, 1210, 1805]
    for i, (c, t, g, a, d, f, tx, kl) in enumerate((('Avioncito', 2.2, -10, 30, 2.0, (0, .92, .34), 'el avioncito que guarda desde polluelo', 28), ('Idle_loop', .3, 168, 8, 1.55, (0, .64, -.14), 'paracaídas, «por si acaso»', -30), ('Idle_loop', .3, -26, 4, 1.35, (0, .72, .16), 'chaqueta de cuero, parche del campamento y arnés', 30), ('Idle_loop', .3, 34, 10, 1.30, (.06, .26, .05), 'tabla de vuelo con un dibujo del Cabo', 30))): H.panel(x[i], 1740, w, 400, c, t, g, a, d, f, tx, clave=kl)
    w = 376; E = [('Lentes_de_aviador', 2.5, -18, 2, 2.0, (0, 1.10, .08), 'cuando se cree artista de cine'), ('Se_le_cayo_una_pluma', 2.85, -14, 2, 2.6, (0, 1.16, .08), 'cuando se le cae UNA pluma'), ('Se_le_cayo_una_pluma', 4.3, -12, 2, 2.2, (.04, .96, .12), 'cuando la entierra'), ('Avioncito', 6.75, -12, 2, 2.6, (0, 1.20, .08), 'cuando aterriza su avioncito'), ('Aturdido_loop', .5, -10, 3, 2.2, (0, 1.14, .08), 'mareado'), ('Leccion_de_vuelo', 8.9, -14, 3, 3.6, (0, 1.24, .05), 'cuando el Cabo vuela')]
    for i, (c, t, g, a, d, f, tx) in enumerate(E): H.panel(20 + i*(w + 21), 2160, w if i < 5 else 2380 - (20 + 5*(w + 21)), 352, c, t, g, a, d, f, tx, 24)
    H.guardar(salida)

# Los ataques salen del video: con el recluta de trapo, la pista y las partículas. (escena, segundo del clip, corrimiento del recorte, rótulo)
ATAQUES = [('Picada_supersonica', 2.38, .1, 'Picada supersónica: cierra las alas...'), ('Picada_supersonica', 2.95, 0, '...y las garras llegan primero'), ('Pasada_rasante', 2.10, 0, 'Pasada rasante'), ('Rafaga_de_plumas', 1.40, .2, 'Ráfaga de plumas'),
           ('Garras', .84, 0, 'Garras: zarpazos en el aire'), ('Pluma_teledirigida', 2.08, .2, 'Pluma teledirigida: la esquiva...'), ('Pluma_teledirigida', 3.86, .2, '...y vuelve por él'), ('Picoteo', 1.54, 0, 'Picoteo: se le para encima'),
           ('Tonel_y_aletazo', 1.08, 0, 'Tonel...'), ('Tonel_y_aletazo', 1.60, 0, '...y aletazo'), ('Rizo_y_patada', .87, 0, 'Rizo y patada'), ('Agarra_y_suelta', 2.4, 0, 'Lo agarra, lo sube...'),
           ('Agarra_y_suelta', 3.92, 0, '...y lo suelta'), ('Frenada', 1.66, 0, 'Freno de aire'), ('Vendaval', 1.74, .2, 'Vendaval'), ('Aletazos', 1.60, 0, 'Aletazos'),
           ('Tirabuzon', 1.40, 0, 'Tirabuzón'), ('Cabezazo_de_casco', 1.16, 0, 'Cabezazo con casco'), ('Cortina_de_humo', 1.30, 0, 'Cortina de humo...'), ('Cortina_de_humo', 3.02, .2, '...¡estaba atrás!'),
           ('Desde_el_sol', 1.85, -.3, 'Se esconde en el sol...'), ('Desde_el_sol', 2.80, 0, '...y cae sin que lo vean'), ('Eyeccion', 1.30, 0, 'Eyección: sale disparado...'), ('Eyeccion', 4.42, 0, '...y cae con todo'),
           ('Barrera_del_sonido', 3.42, 0, 'Barrera del sonido: tres pasadas...'), ('Barrera_del_sonido', 6.12, 0, '...sube, cae como un rayo...'), ('Barrera_del_sonido', 6.27, 0, '...¡BUM!'), ('Barrera_del_sonido', 6.50, 0, 'No queda nadie de pie')]
def _escena(a):
    import piloto_video as V, piloto_sonido as S
    clip, t, dx = a; G = V.guiones(V.tiempos())['ataques']; i = next(k for k, e in enumerate(G) if e['clip'] == clip); r = V.Rodaje('ataques', i); im = r.cuadro(S.al_video(G[i])(t), False); w = int(720*1.5); x = int((1280 - w)*(.5 + .5*dx)); return im[:, x:x + w]
def ataques(salida, glb):
    n = len(ATAQUES); f = (n + 3)//4; L = Hoja_(2400, 140 + f*404 + 7, '18 ataques desde el aire')
    with mp.get_context('fork').Pool(4) as p: I = p.map(_escena, [(c, t, dx) for c, t, dx, _ in ATAQUES], 1)
    for i, (im, q) in enumerate(zip(I, ATAQUES)): L.panel(20 + (i % 4)*594, 140 + (i//4)*404, 578, 385, im, q[3], tam=30)
    L.guardar(salida)

EMOCIONES = [('Idle_loop', .4, -18, 4, 2.6, (0, 1.02, .02), 'Orgullo: es su cara de siempre'), ('Lentes_de_aviador', 2.45, -16, 3, 3.0, (0, .94, .04), 'Vanidad: posa para nadie'), ('Lentes_de_aviador', 3.62, -8, 3, 2.4, (0, 1.06, .06), 'Sorpresa'), ('Lentes_de_aviador', 4.62, -14, 3, 2.5, (.06, 1.04, .06), 'Astuto'), ('Te_vio', .58, -16, 3, 3.0, (0, 1.22, .05), 'Alerta: algo se movió'),
             ('Te_vio', 1.55, -26, 4, 4.6, (0, 1.04, .05), 'Furia: visera abajo'), ('Se_le_cayo_una_pluma', 1.0, -24, 4, 3.4, (.05, .86, .06), 'Tranquilo... todavía no la ve'), ('Se_le_cayo_una_pluma', 2.80, -18, 5, 3.2, (.04, 1.14, .06), 'Pánico: ¡una pluma!'), ('Se_le_cayo_una_pluma', 4.25, -20, 5, 3.6, (.06, 1.06, .16), 'Tragedia: llora a mares'), ('Se_le_cayo_una_pluma', 7.75, -18, 4, 4.3, (0, 1.02, .02), 'Como nuevo'),
             ('Avioncito', 2.15, -8, 24, 2.9, (0, .92, .20), 'Ternura: su avioncito'), ('Avioncito', 4.0, 48, 3, 4.6, (.10, 1.20, .20), 'Ilusión: ¡vuela!'), ('Avioncito', 5.70, -12, 3, 3.6, (0, 1.10, .06), 'Susto: buen aterrizaje'), ('Avioncito', 7.70, -14, 12, 2.9, (0, 1.10, .08), 'Lo abraza cuando nadie mira'), ('Leccion_de_vuelo', 2.5, -50, 7, 4.3, (0, .66, .40), 'Profesor exigente'),
             ('Leccion_de_vuelo', 3.62, -50, 8, 4.0, (0, .62, .40), 'No quiere ni mirar'), ('Leccion_de_vuelo', 4.92, -52, 8, 3.7, (0, .56, .52), 'Cariño: arriba, soldado'), ('Leccion_de_vuelo', 8.95, -16, 4, 4.6, (0, 1.12, .05), 'Orgullo de maestro'), ('Se_peina', 5.40, -4, 4, 2.6, (.02, 1.12, .04), 'Ese copete no obedece'), ('Se_peina', 6.25, -8, 4, 3.0, (.06, 1.0, .04), 'Resignado'),
             ('Plan_de_vuelo', 5.55, -24, 14, 4.2, (0, .66, .32), 'Vergüenza: el mapa al revés'), ('Duerme_loop', 1.0, -20, 4, 3.8, (.04, .92, 0), 'Sueño: en una pata'), ('Aturdido_loop', .6, -10, 4, 2.9, (0, 1.06, 0), 'Mareo: ve avioncitos'), ('Victoria', 5.3, 0, 2, 6.0, (0, 1.62, 0), 'Alegría: le escribe al cielo'), ('Muerte', 2.55, -26, 4, 2.9, (0, 1.0, 0), 'Drama hasta el final')]
def _toma(a):
    import piloto_video as V
    c, t, g, al, d, f, w, h = a; r = V.Rodaje('vida', 1, dict(texto='', clip=c, dur=99.0, cam=(V.C(0, g, al, d, *f),))); im = r.cuadro(t, False); q = int(720*w/h); x = (1280 - q)//2; return im[:, x:x + q]
def emociones(salida, glb):
    L = Hoja_(2400, 140 + 5*477 + 10, 'lo que siente cuando nadie lo mira'); Q = [(i, 468 if i % 5 == 4 else 456) for i in range(len(EMOCIONES))]
    with mp.get_context('fork').Pool(4) as p: I = p.map(_toma, [(*EMOCIONES[i][:6], w, 457) for i, w in Q], 1)
    for (i, w), im in zip(Q, I): L.panel(20 + (i % 5)*473, 140 + (i//5)*477, w, 457, im, EMOCIONES[i][6], tam=26)
    L.guardar(salida)

if __name__ == '__main__':
    a = sys.argv[1:] or ['diseno']; F = dict(diseno=(diseno, 'halcon_piloto.jpg'), ataques=(ataques, 'halcon_piloto_ataques.jpg'), emociones=(emociones, 'halcon_piloto_emociones.jpg'))[a[0]]; F[0](a[1] if len(a) > 1 else os.path.join(SAL, F[1]), GLB)
