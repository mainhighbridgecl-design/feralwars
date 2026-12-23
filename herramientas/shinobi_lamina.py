"""Láminas del Sapo ninja: el diseño con sus detalles, los ataques y las emociones.

Uso: python3 herramientas/shinobi_lamina.py diseno|ataques|emociones [salida.jpg] [modelo.glb]
"""
import multiprocessing as mp, os, sys
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI)
from lamina_personaje import *
RAIZ = os.path.dirname(AQUI); GLB = os.path.join(RAIZ, 'arte3d/pruebas/shinobi/Sapo_ninja.glb'); HOY = os.path.join(RAIZ, 'arte3d/monstruos/sapo/modelo.glb'); SAL = os.path.join(RAIZ, 'referencias/monstruos')
NOMBRE = 'SAPO NINJA'

def _foto(a): ruta, luz, w, h, clip, t, giro, alt, dist, foco, k = a; return Foto(ruta, luz, radio=k.pop('radio', 1.4))(w, h, clip, t, giro, alt, dist, foco, **k)
class Hoja:
    """Junta los paneles y los dibuja en paralelo."""
    def __init__(s, H, bajada, glb): s.L = Lamina(2400, H, nivel_de('sapo'), NOMBRE, bajada); s.glb, s.J, s.P = glb, [], []
    def panel(s, x, y, w, h, clip, t, giro, alt, dist, foco, tx=None, tam=30, borde=0, ruta=None, luz=LUZ_JUEGO, **k): s.J.append((ruta or s.glb, luz, w, h, clip, t, giro, alt, dist, foco, k)); s.P.append((x, y, w, h, tx, borde, tam))
    def guardar(s, ruta):
        with mp.get_context('fork').Pool(4) as p: I = p.map(_foto, s.J, 1)
        for im, (x, y, w, h, tx, b, tam) in zip(I, s.P): s.L.panel(x, y, w, h, im, tx, borde=b, tam=tam)
        s.L.guardar(ruta)

def diseno(salida, glb):
    H = Hoja(2052, 'nuevo diseño, hecho desde cero', glb); q = ('Idle_loop', 1.0)
    H.panel(20, 140, 1000, 1000, 'Te_vio', 1.38, -30, 4, 2.72, (.03, .50, .06)); H.panel(732, 854, 260, 260, None, 0, -30, 12, 3.0, (0, .42, 0), 'el de hoy', 22, 7, HOY, dict(ganancia=1.0, emision=.22), clave=30)
    x = [1040, 1493, 1946]; w = 434
    for i, (g, a, d, f, tx) in enumerate(((22, 5, 3.0, (0, .50, 0), 'de frente'), (-90, 4, 3.1, (0, .50, -.06), 'de perfil'), (162, 8, 3.0, (0, .50, -.05), 'por atrás'))): H.panel(x[i], 140, w, 490, *q, g, a, d, f, tx)
    for i, (g, a, d, f, tx) in enumerate(((-12, 6, .56, (0, .895, .06), 'su maestro: un grillo viejo'), (-10, 0, 1.36, (0, .68, .24), 'máscara cosida y placa'), (178, 4, 1.62, (.02, .42, -.25), 'la estrella gigante'))): H.panel(x[i], 650, w, 490, 'Idle_loop', 2.3, g, a, d, f, tx, clave=28 if g < 90 else -30)
    w = 575; x = [20, 615, 1210, 1805]
    for i, (g, a, d, f, tx, kl) in enumerate(((34, 4, .86, (.15, .27, .16), 'onigiri de mosca para el recreo', 28), (-104, 6, 1.02, (-.17, .30, -.02), 'bombas de humo con cara', -30), (-30, 4, .66, (-.03, .45, .25), 'dedos que se mueven uno por uno', 30), (100, 4, .98, (.18, .36, 0), 'guantelete, vendas y piel rayada', 30))): H.panel(x[i], 1160, w, 460, *q, g, a, d, f, tx, clave=kl)
    w = 376; E = [('Te_vio', 1.4, -16, 2, 1.85, (0, .66, .12), 'cuando te ve'), ('Espera_tentacion', 1.75, -14, 2, 1.90, (0, .70, .12), 'cuando huele a grillo'), ('Espera_regano', 3.7, -10, 2, 1.90, (0, .66, .12), 'cuando lo retan'), ('Espera_regano', 6.2, -8, 2, 1.80, (0, .74, .12), 'cuando lo perdonan'), ('Aturdido_loop', .5, -10, 3, 1.95, (0, .74, .10), 'mareado'), ('Muerte', .32, -20, 2, 1.90, (0, .66, .10), 'un golpe de más')]
    for i, (c, t, g, a, d, f, tx) in enumerate(E): H.panel(20 + i*(w + 21), 1640, w if i < 5 else 2380 - (20 + 5*(w + 21)), 392, c, t, g, a, d, f, tx, 28)
    H.guardar(salida)

# Los ataques salen del video: con el rival de práctica y las partículas. (escena, segundo del clip, corrimiento del recorte, rótulo)
ATAQUES = [('Triple_corte', .64, 0, 'Triple corte: uno...'), ('Triple_corte', .98, 0, '...dos...'), ('Triple_corte', 1.475, 0, '...¡y tres, girando en el aire!'), ('Corte_fantasma', .56, 0, 'Corte fantasma: carga agachado...'),
           ('Corte_fantasma', .82, 0, '...cruza de un solo tajo...'), ('Corte_fantasma', 1.60, 0, '...y el corte llega después'), ('Caida_del_cielo', .50, 0, 'Salta y se hace humo...'), ('Caida_del_cielo', 1.55, 0, '...te marca en el suelo...'),
           ('Caida_del_cielo', 1.93, 0, '...¡y te cae encima!'), ('Estrella_bumeran', 1.06, 0, 'Estrella bumerán: pega al ir...'), ('Estrella_bumeran', 1.76, 0, '...y al volver'), ('Rueda_de_cuchillas', .92, .5, 'Rueda de cuchillas'),
           ('Torbellino', 1.04, 0, 'Torbellino: barre a los tres'), ('Lluvia_de_shurikens', .90, 0, 'Lluvia de shurikens'), ('Kunai_explosivo', 1.86, 0, 'Kunai explosivo, sin mirar atrás'), ('Emboscada', 1.29, 0, 'Emboscada por la espalda'),
           ('Clones_de_sombra', 1.20, 0, 'Clones de sombra...'), ('Clones_de_sombra', 1.69, 0, '...pegan uno tras otro'), ('Sustitucion', 1.13, 0, 'Sustitución: era un tronco'), ('Patada_giratoria', .875, 0, 'Doble patada giratoria'),
           ('Bloqueo_estrella', .60, 0, 'La estrella también es escudo'), ('Lenguetazo', .72, 0, 'Lengüetazo: te trae y cabezazo'), ('Niebla_venenosa', 1.85, 0, 'Niebla venenosa'), ('Croac_sonico', 1.32, 0, '¡CROAC sónico!'), 
           ('Invocacion', 1.93, 0, 'Invocación: algo cae del cielo...'), ('Invocacion', 2.06, 0, '...el pie del Gran Ancestro'), ('Te_vio', 1.36, 0, 'Así te avisa que te vio'), ('Victoria', 1.45, 0, 'Y así celebra')]
def _escena(a):
    import shinobi_video as V, shinobi_sonido as S
    glb, clip, t, dx = a; V.GLB = glb; G = V.guiones(V.tiempos())['ataques']; i = next(k for k, e in enumerate(G) if e['clip'] == clip); r = V.Rodaje('ataques', i); r.R = r.R.copy(); r.R[..., 3] = 0; im = r.cuadro(S.al_video(G[i])(t)); w = int(720*1.5); x = int((1280 - w)*(.5 + .5*dx)); return im[:, x:x + w]
def ataques(salida, glb):
    n = len(ATAQUES); f = (n + 3)//4; L = Lamina(2400, 140 + f*404 + 7, nivel_de('sapo'), NOMBRE, '17 ataques, casi todos con sus armas')
    with mp.get_context('fork').Pool(4) as p: I = p.map(_escena, [(glb, c, t, dx) for c, t, dx, _ in ATAQUES], 1)
    for i, (im, q) in enumerate(zip(I, ATAQUES)): L.panel(20 + (i % 4)*594, 140 + (i//4)*404, 578, 385, im, q[3], tam=30)
    L.guardar(salida)
def _cuadros(H, Q):
    for i, (c, t, g, a, d, f, tx) in enumerate(Q): w = 468 if i % 5 == 4 else 456; H.panel(20 + (i % 5)*473, 140 + (i//5)*477, w, 457, c, t, g, a, d, f, tx, 27, radio=1.7 if d < 4.7 else 2.6)

EMOCIONES = [('Idle_loop', 2.2, -20, 4, 3.0, (0, .58, 0), 'Alerta: respira y vigila'), ('Espera_tentacion', 1.85, -16, 3, 2.5, (0, .64, .05), 'Tentación: se le cae la baba...'), ('Espera_tentacion', 3.0, -26, 4, 2.4, (0, .74, .10), '...y la lengua se le va sola'), ('Espera_tentacion', 3.42, -18, 4, 2.6, (0, .72, .05), '¡TOC! El maestro no se distrae'), ('Espera_tentacion', 5.0, -18, 3, 2.6, (0, .62, 0), 'Disimula silbando'),
             ('Espera_croac', .95, -18, 3, 2.8, (0, .54, .05), 'Shhh, sigilo total...'), ('Espera_croac', 2.12, -16, 3, 2.6, (0, .54, .08), '...se le infla el buche...'), ('Espera_croac', 2.32, -14, 3, 3.6, (0, .74, .05), '¡CROAC!'), ('Espera_croac', 3.15, -12, 3, 2.7, (0, .54, .05), 'Vergüenza'), ('Espera_medita', 1.6, -14, 3, 3.8, (0, .84, 0), 'Paz interior, flotando'),
             ('Espera_medita', 3.95, -10, 3, 2.4, (0, .92, .05), 'Una mosca le corta la paz'), ('Espera_se_luce', 1.74, -16, 3, 3.0, (.02, .58, .05), 'Presume...'), ('Espera_se_luce', 2.66, -18, 5, 3.3, (.10, .42, .12), '...y casi pierde un dedo'), ('Espera_almuerzo', 2.4, -10, 3, 2.3, (0, .70, .05), 'Felicidad es un onigiri'), ('Espera_camuflaje', 2.05, -14, 4, 3.0, (0, .56, .08), 'Camuflaje «perfecto»'),
             ('Espera_jutsu_fallido', 2.5, -12, 4, 1.25, (0, .93, .06), 'Invisible (casi)'), ('Siesta_loop', 1.4, -14, 3, 2.6, (0, .64, .03), 'Duerme con ojos falsos'), ('Espera_regano', 1.62, -24, 3, 2.3, (0, .70, .08), 'Miedo al reto del maestro'), ('Espera_regano', 3.70, -10, 3, 2.15, (0, .68, .08), 'Llora a mares'), ('Espera_regano', 6.3, -10, 3, 2.7, (0, .70, .03), 'Lo perdonan: puro amor'),
             ('Te_vio', .50, -16, 2, 3.7, (0, .80, 0), 'Sorpresa'), ('Te_vio', 1.42, -24, 3, 2.7, (0, .56, .06), 'Furia: le arden los ojos'), ('Rueda_de_cuchillas', 2.6, -14, 3, 2.7, (0, .68, 0), 'Mareo'), ('Derrotado_loop', 1.4, -24, 6, 3.3, (0, .70, 0), 'Derrota, con nube propia'), ('Muerte', 4.7, -52, 17, 3.0, (0, .26, -.25), 'Y el maestro le deja una flor')]
def emociones(salida, glb): H = Hoja(140 + 5*477 + 10, 'lo que siente y lo que hace cuando nadie lo mira', glb); _cuadros(H, EMOCIONES); H.guardar(salida)

if __name__ == '__main__':
    a = sys.argv[1:] or ['diseno']; F = dict(diseno=(diseno, 'sapo_shinobi.jpg'), ataques=(ataques, 'sapo_shinobi_ataques.jpg'), emociones=(emociones, 'sapo_shinobi_emociones.jpg'))[a[0]]; F[0](a[1] if len(a) > 1 else os.path.join(SAL, F[1]), a[2] if len(a) > 2 else GLB)
