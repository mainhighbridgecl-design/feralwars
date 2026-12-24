"""Láminas del Lince Comando: el diseño con sus detalles, los ataques y las emociones.

Uso: python3 herramientas/comando_lamina.py diseno|ataques|emociones [salida.jpg]
"""
import multiprocessing as mp, os, sys
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI)
from lamina_personaje import *
RAIZ = os.path.dirname(AQUI); GLB = os.environ.get('LINCE', os.path.join(RAIZ, 'arte3d/pruebas/comando/Lince_comando.glb')); HOY = os.path.join(RAIZ, 'arte3d/monstruos/lince_salvaje/modelo.glb'); SAL = os.path.join(RAIZ, 'referencias/monstruos')
NOMBRE, ID = 'LINCE COMANDO', 'lince_salvaje'

def _foto(a): ruta, luz, w, h, clip, t, giro, alt, dist, foco, k = a; return Foto(ruta, luz, radio=k.pop('radio', 1.7))(w, h, clip, t, giro, alt, dist, foco, **k)
class Hoja:
    """Junta los paneles y los dibuja en paralelo."""
    def __init__(s, H, bajada, glb): s.L = Lamina(2400, H, nivel_de(ID), NOMBRE, bajada); s.glb, s.J, s.P = glb, [], []
    def panel(s, x, y, w, h, clip, t, giro, alt, dist, foco, tx=None, tam=30, borde=0, ruta=None, luz=LUZ_JUEGO, **k): s.J.append((ruta or s.glb, luz, w, h, clip, t, giro, alt, dist, foco, k)); s.P.append((x, y, w, h, tx, borde, tam))
    def guardar(s, ruta):
        with mp.get_context('fork').Pool(4) as p: I = p.map(_foto, s.J, 1)
        for im, (x, y, w, h, tx, b, tam) in zip(I, s.P): s.L.panel(x, y, w, h, im, tx, borde=b, tam=tam)
        s.L.guardar(ruta)

def diseno(salida, glb):
    H = Hoja(2052, 'nuevo diseño, hecho desde cero', glb); q = ('Idle_loop', .3)
    H.panel(20, 140, 1000, 1000, 'Te_vio', .99, -30, 4, 3.85, (.05, .88, .06)); H.panel(732, 854, 260, 260, None, 0, -38, 12, 5.6, (0, .62, 0), 'el de hoy', 22, 7, HOY, dict(ganancia=1.0, emision=.22), clave=30, radio=2.4)
    x = [1040, 1493, 1946]; w = 434
    for i, (g, a, d, f, tx) in enumerate(((20, 5, 4.0, (0, .80, 0), 'de frente'), (-90, 4, 4.0, (0, .80, -.02), 'de perfil'), (162, 8, 4.0, (0, .80, -.05), 'por atrás'))): H.panel(x[i], 140, w, 490, *q, g, a, d, f, tx)
    for i, (g, a, d, f, tx) in enumerate(((-24, 3, .80, (-.125, .905, .20), 'el Cabo Cascarón, su mano derecha'), (-34, 2, 1.55, (-.03, 1.22, .20), 'la cicatriz y el ojo que perdió color'), (-44, 4, 1.05, (-.27, .92, .08), 'un tatuaje de soldado rudo'))): H.panel(x[i], 650, w, 490, 'Mariposa' if i == 2 else 'Idle_loop', 4.2 if i == 2 else 2.3 if i else 1.0, g, a, d, f, tx, clave=28)
    w = 575; x = [20, 615, 1210, 1805]
    for i, (c, t, g, a, d, f, tx, kl) in enumerate((('Carta_de_mama', 2.0, -10, 14, 1.35, (0, .98, .30), 'la carta que lleva a todas partes', 28), ('Idle_loop', .3, 168, 10, 1.45, (0, .62, -.16), 'su mantita, siempre a mano', -30), ('Guardia_loop', .3, -40, 6, 1.35, (0, 1.0, .34), 'manos vendadas, garras cortas', 30), ('Idle_loop', .3, -30, 8, 1.55, (0, .24, .05), 'rodilleras con parche y botas gastadas', 30))): H.panel(x[i], 1160, w, 460, c, t, g, a, d, f, tx, clave=kl)
    w = 376; E = [('Te_vio', 1.2, -18, 2, 2.35, (0, 1.16, .12), 'cuando te ve'), ('Carta_de_mama', 3.3, -14, 2, 2.35, (0, 1.10, .14), 'cuando lee «te extraño, hijo»'), ('Carta_de_mama', 5.95, -14, 2, 2.35, (0, 1.08, .10), 'cuando nadie lo ve'), ('Mariposa', 4.3, -20, 2, 2.35, (0, 1.16, .12), 'cuando ve una mariposa'), ('Aturdido_loop', .5, -10, 3, 2.5, (0, 1.20, .10), 'mareado'), ('Curita', 4.05, -22, 2, 2.95, (.02, 1.27, .10), 'cuando le sacan una astilla')]
    for i, (c, t, g, a, d, f, tx) in enumerate(E): H.panel(20 + i*(w + 21), 1640, w if i < 5 else 2380 - (20 + 5*(w + 21)), 392, c, t, g, a, d, f, tx, 24)
    H.guardar(salida)

# Los ataques salen del video: con el recluta de trapo, el campo y las partículas. (escena, segundo del clip, corrimiento del recorte, rótulo)
ATAQUES = [('Combo_de_combate', .655, 0, 'Combo: uno, dos...'), ('Combo_de_combate', .915, 0, '...codo...'), ('Combo_de_combate', 1.30, 0, '...¡y gancho!'), ('Patada_frontal', .74, 0, 'Patada frontal'),
           ('Defensa_360', 1.37, 0, 'Defensa 360: bloquea y pega a la vez'), ('Rodillazos', 1.32, 0, 'Lo toma de la nuca: rodillazo'), ('Codo_giratorio', .84, 0, 'Codo giratorio'), ('Patada_baja_y_alta', .64, 0, 'Patada baja...'),
           ('Patada_baja_y_alta', 1.24, 0, '...patada alta'), ('Barrida_y_hachazo', .84, 0, 'Barrida al piso...'), ('Barrida_y_hachazo', 1.38, 0, '...y hachazo con el talón'), ('Guadana', 1.10, 0, 'Guadaña: le siega la pierna...'),
           ('Guadana', 1.82, 0, '...y remata en el piso'), ('Lanzamiento_de_cadera', .98, -.4, 'Lanzamiento: entra la cadera...'), ('Lanzamiento_de_cadera', 1.25, -.4, '...y lo pasa por encima'), ('Tacle', 1.02, .3, 'Tacle: lo levanta...'),
           ('Tacle', 1.88, .5, '...lo monta y no para'), ('Llave_de_brazo', 2.05, 0, 'Llave de brazo: el rival se rinde'), ('Escape_abrazo', 2.44, -.3, 'Lo abrazan por la espalda: ¡fuera!'), ('Escape_ahorcamiento', 1.26, 0, 'Lo ahorcan: arranca y contraataca'),
           ('Desarme', 2.16, 0, 'Desarme: le quita el palo y lo parte...'), ('Desarme', 3.60, 0, '...y lo tumba con un dedo'), ('Emboscada', 2.36, 0, 'Emboscada desde el arbusto'), ('Rodeado', 1.36, 0, 'Rodeado: cae uno por uno'),
           ('Salto_de_lince', .74, 0, 'Salto de lince: desaparece...'), ('Salto_de_lince', 2.10, .3, '...¡y cae encima!'), ('Furia_de_lince', 1.60, 0, 'Furia: once golpes seguidos...'), ('Furia_de_lince', 2.93, 0, '...y el zarpazo final')]
def _escena(a):
    import comando_video as V, comando_sonido as S
    clip, t, dx = a; G = V.guiones(V.tiempos())['ataques']; i = next(k for k, e in enumerate(G) if e['clip'] == clip); r = V.Rodaje('ataques', i); r.R = r.R.copy(); r.R[..., 3] = 0; im = r.cuadro(S.al_video(G[i])(t)); w = int(720*1.5); x = int((1280 - w)*(.5 + .5*dx)); return im[:, x:x + w]
def ataques(salida, glb):
    n = len(ATAQUES); f = (n + 3)//4; L = Lamina(2400, 140 + f*404 + 7, nivel_de(ID), NOMBRE, '18 ataques cuerpo a cuerpo, con técnicas de Krav Maga')
    with mp.get_context('fork').Pool(4) as p: I = p.map(_escena, [(c, t, dx) for c, t, dx, _ in ATAQUES], 1)
    for i, (im, q) in enumerate(zip(I, ATAQUES)): L.panel(20 + (i % 4)*594, 140 + (i//4)*404, 578, 385, im, q[3], tam=30)
    L.guardar(salida)

EMOCIONES = [('Carta_de_mama', 2.0, -20, 4, 2.7, (0, 1.02, .06), 'Cariño: carta de la mamá'), ('Carta_de_mama', 4.45, -16, 4, 2.9, (0, 1.12, .06), 'Llora a mares'), ('Carta_de_mama', 5.95, -14, 4, 2.7, (0, 1.06, .06), 'La abraza'), ('Carta_de_mama', 6.70, -20, 4, 3.6, (0, 1.16, .02), '¡Lo pillaron!'), ('Carta_de_mama', 7.45, -22, 4, 2.9, (0, 1.05, .02), 'Aquí no ha pasado nada'),
             ('Pasa_revista', 3.40, -48, 7, 3.9, (0, .66, .02), 'Exigente con su recluta'), ('Pasa_revista', 4.75, -52, 7, 4.3, (0, .72, .02), 'Ternura: el Cabo lo saluda'), ('Armonica', 3.3, -14, 6, 3.4, (-.02, .62, .08), 'Nostalgia'), ('Armonica', 6.45, -12, 5, 2.7, (0, .84, .08), 'Extraña su casa'), ('Flexiones', 2.98, -74, 6, 3.6, (0, .50, .10), 'Orgullo: con una mano'),
             ('Flexiones', 4.15, -52, 8, 3.2, (0, .46, .20), 'Esfuerzo: con dos dedos'), ('Flexiones', 5.75, -46, 10, 3.0, (0, .30, .30), 'Agotado'), ('Mariposa', 1.74, -40, 4, 3.6, (0, .86, .20), 'Instinto de cazador'), ('Mariposa', 4.35, -22, 3, 2.5, (0, 1.14, .12), 'Enamorado de una mariposa'), ('Curita', 1.60, -34, 5, 3.0, (0, 1.02, .15), 'Miedo a una astilla'),
             ('Curita', 4.06, -30, 5, 3.7, (.02, 1.18, .15), 'Ni un quejido, dijo'), ('Curita', 5.80, -44, 7, 4.2, (.04, .76, .30), 'Gratitud'), ('Mantita', 2.30, -46, 9, 3.4, (0, .52, .2), 'Prepara su siesta'), ('Mantita', 7.20, -46, 12, 3.9, (.04, .46, .22), 'Duerme como un bebé'), ('Te_vio', .52, -18, 3, 3.5, (0, 1.18, .05), 'Sorpresa'),
             ('Te_vio', 1.40, -26, 3, 2.9, (0, 1.05, .08), 'Enojo: se truena los dedos'), ('Aturdido_loop', .6, -10, 4, 3.0, (0, 1.08, 0), 'Mareo'), ('Victoria', 1.28, -32, 4, 4.1, (0, 1.12, .15), 'Alegría: lanza al Cabo'), ('Victoria', 3.40, -26, 3, 2.7, (0, 1.06, .1), 'Orgullo de su equipo'), ('Muerte', 5.90, -50, 14, 3.4, (0, .52, -.35), 'Y el Cabo no se mueve de su lado')]
def _toma(a):
    import comando_video as V
    c, t, g, al, d, f, w, h = a; r = V.Rodaje('vida', 1, dict(texto='', clip=c, dur=99.0, cam=(V.C(0, g, al, d, *f),))); r.R = r.R.copy(); r.R[..., 3] = 0; im = r.cuadro(t); q = int(720*w/h); x = (1280 - q)//2; return im[:, x:x + q]
def emociones(salida, glb):
    L = Lamina(2400, 140 + 5*477 + 10, nivel_de(ID), NOMBRE, 'lo que siente cuando nadie lo mira'); Q = [(i, 468 if i % 5 == 4 else 456) for i in range(len(EMOCIONES))]
    with mp.get_context('fork').Pool(4) as p: I = p.map(_toma, [(*EMOCIONES[i][:6], w, 457) for i, w in Q], 1)
    for (i, w), im in zip(Q, I): L.panel(20 + (i % 5)*473, 140 + (i//5)*477, w, 457, im, EMOCIONES[i][6], tam=26)
    L.guardar(salida)

if __name__ == '__main__':
    a = sys.argv[1:] or ['diseno']; F = dict(diseno=(diseno, 'lince_comando.jpg'), ataques=(ataques, 'lince_comando_ataques.jpg'), emociones=(emociones, 'lince_comando_emociones.jpg'))[a[0]]; F[0](a[1] if len(a) > 1 else os.path.join(SAL, F[1]), GLB)
