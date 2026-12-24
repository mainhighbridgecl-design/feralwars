"""Láminas del Oso forzudo: el diseño (con el oso de bloques de «antes», detalles y caras), sus 16 ataques, sus acciones, la comparación con el
Ratón ladrón y el GIF. Las de ataques y acciones se sacan de las escenas del video, con el ring y los muñecos de práctica.

Uso: python3 herramientas/oso_lamina.py diseno|ataques|acciones|raton|gif <salida>          (OSO = el .glb)
"""
import math, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import estudio_piel
from lamina_personaje import *
from multiprocessing import get_context
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); GLB = os.environ.get('OSO', os.path.join(RAIZ, 'arte3d/pruebas/oso/Oso_forzudo.glb')); os.environ['OSO'] = GLB; os.environ.setdefault('SALIDA', '/tmp/oso_video'); ANTES = os.path.join(RAIZ, 'arte3d/monstruos/oso_nieves/modelo.glb'); RATON = os.path.join(RAIZ, 'arte3d/pruebas/raton/Raton_Ladron.glb')
NIVEL, TITULO = 'Nv 19', 'OSO FORZUDO'

class Taller:
    """Saca las fotos de la lámina de a varias a la vez: pide(...) las anota y revela() las devuelve en orden. foco: (x, y, z) o (pieza, dx, dy, dz)."""
    F = {}
    def __init__(s): s.J = []
    def pide(s, L, x, y, w, h, tx, ruta, clip, t, g, a, d, fo, borde=0, tam=30, **k): s.J.append((L, x, y, w, h, tx, borde, tam, (ruta, w, h, clip, t, g, a, d, fo, k)))
    @staticmethod
    def _una(j):
        ruta, w, h, clip, t, g, a, d, fo, k = j; k = dict(k); ra = k.pop('radio', 2.0); viejo = ruta == ANTES
        if ruta == 'ring': return _ring(w, h, clip, t, g, a, d, fo)
        if ruta not in Taller.F: Taller.F[ruta] = Foto(ruta, dict(ganancia=1.0, emision=.22), radio=1.5) if viejo else Foto(ruta, radio=ra)
        F = Taller.F[ruta]
        if isinstance(fo[0], str): e = F.e; ix = next(i for i, n in enumerate(e.nodos) if n['name'] == fo[0]); fo = tuple(e.pose(clip, t)[ix][:3, 3] + np.array(fo[1:]))
        return F(w, h, clip, t, g, a, d, fo, **dict(dict(centro=(0, .8, 0), clave=36), **k))
    def revela(s):
        with get_context('fork').Pool(4) as p: R = p.map(Taller._una, [j[-1] for j in s.J], chunksize=1)
        for (L, x, y, w, h, tx, borde, tam, _), im in zip(s.J, R): L.panel(x, y, w, h, im, tx, borde=borde, tam=tam)
def _ring(w, h, clip, t, g, a, d, fo):
    """El retrato grande, en su ring y con su público."""
    import oso_video as V
    r = V.Rodaje(0); e = Escena(GLB); st = Estudio(w, h, ss=3, R=3072); L = [st.sobre_piso(st.triangulos(e, e.pose(clip, t), **LUZ_JUEGO)), r.casa, r.gente(.0), V.cielo(0)]; st.sin_sombra = np.concatenate([np.full(len(L[0][0]), .6)] + [np.full(len(x[0]), -1.0) for x in L[1:]])
    return st.dibujar(L, camara(giro=math.radians(g), altura=math.radians(a), distancia=d, foco=fo), fov=30, amb=V.luces(g), luces=[(p, V.hx('ff9a4c'), 1.0, 2.2) for p in V.MT.FAROLES['cumbre']], centro=(0, .8, 0), radio=2.1, vineta=.2, glow=1.0)

def diseno(salida, glb=GLB):
    f = glb; L = Lamina(2400, 2052, NIVEL, TITULO, 'nuevo diseño, hecho desde cero'); T = Taller()
    T.pide(L, 20, 140, 1000, 1000, None, 'ring', 'Idle_loop', 2.45, -24, 5, 4.05, (-.02, .96, 0))
    T.pide(L, 716, 838, 276, 276, None, ANTES, None, 0, -34, 14, 4.4, (0, .72, 0), borde=7, clave=30)
    x = [1040, 1493, 1946]; w = 434
    for i, (c, t, g, a, d, fo, tx) in enumerate((('Idle_loop', 2.45, 0, 5, 5.1, (0, .90, 0), 'de frente'), ('Idle_loop', 2.45, -86, 5, 5.1, (0, .90, -.10), 'de perfil'), ('Idle_loop', 2.45, 168, 10, 5.1, (0, .90, 0), 'de espaldas'))): T.pide(L, x[i], 140, w, 490, tx, f, c, t, g, a, d, fo)
    for i, (c, t, g, a, d, fo, tx) in enumerate((('Montanazo', 1.55, -20, 4, 6.1, (0, 1.30, 0), 'su montaña es su pesa'), ('Aurora', 1.36, -16, 4, 4.9, (0, 1.05, 0), 'y tiene ocho brazos de aurora'), ('Correr_loop', .22, -46, 7, 5.3, (0, .70, .12), 'carga en cuatro patas'))): T.pide(L, x[i], 650, w, 490, tx, f, c, t, g, a, d, fo, clave=30, tam=26)
    w = 575; x = [20, 615, 1210, 1805]
    for i, (c, t, g, a, d, fo, tx) in enumerate((('Guardia_loop', .3, -14, 6, .95, ('Gramo', 0, .10, 0), 'Gramo: 30 gramos, y es el entrenador'), ('Guardia_loop', .3, -6, 4, 1.35, ('Delantal', 0, -.17, 0), 'delantal de campeón, soga y papeles'), ('Idle_loop', 2.45, 146, 14, 3.0, ('Montana', 0, .24, 0), 'la montaña, con pino y nubecita'), ('Muerte', 9.3, -22, 4, 2.9, (.02, .40, 0), 'y al final, Gramo lo levanta'))): T.pide(L, x[i], 1160, w, 460, tx, f, c, t, g, a, d, fo, clave=30, tam=28)
    w = 280
    for i, (c, t, g, d, fo, tx) in enumerate((('Trampolin', 1.0, -14, 2.0, (0, 1.24, .10), '¡jo, jo, jo!'), ('Te', 2.18, -16, 2.0, (.02, 1.20, .10), 'su tecito'), ('Te', 3.20, -10, 2.0, (0, 1.20, .10), '...ups'), ('Ventisca', 1.12, -20, 3.0, (.02, .98, .20), 'come nieve'), ('Ventisca', 2.42, -10, 2.4, (0, 1.24, .10), 'cerebro congelado'), ('Rabieta', 2.30, -16, 2.1, (0, 1.26, .10), '¡con Gramo NO!'), ('Rabieta', .92, -16, 2.3, (.10, .98, .16), '«¿estás bien?»'))): T.pide(L, 20 + i*(w + 20), 1640, w if i < 6 else 2380 - (20 + 6*(w + 20)), 392, tx, f, c, t, g, 4, d, fo, tam=26)
    T.revela(); L.pastilla(730, 850, 'antes', 28); L.guardar(salida)

# ------------------------------------------------------------------------------ lo que sale del video
def _escena(j):
    i, t, dx, w, h = j; import oso_video as V
    if i not in _escena.R: _escena.R[i] = V.Rodaje(i); _escena.R[i].limpio = True
    U = _escena.R[i].cuadro(round(t*30)/30); a = min(1280, int(720*w/h)); b = int(a*h/w); x = min(1280 - a, max(0, (1280 - a)//2 + dx)); return np.array(Image.fromarray(U[(720 - b)//2:(720 - b)//2 + b, x:x + a]).resize((w, h), Image.LANCZOS))
_escena.R = {}
#          escena: (segundo, corrido) del aviso y del golpe
ATAQUES = {10: ((.36, 0), (1.84, 20)), 11: ((1.06, 20), (1.54, 20)), 12: ((1.10, 0), (1.42, 20)), 13: ((.62, 0), (.94, 20)), 14: ((.62, 0), (2.06, 20)), 15: ((.86, 0), (1.30, 20)), 16: ((1.40, 0), (2.36, 40)), 17: ((1.60, 0), (2.10, 40)),
           18: ((.92, 0), (3.76, 0)), 19: ((.86, 0), (1.72, 40)), 20: ((1.04, 40), (1.66, 60)), 21: ((1.10, 0), (2.10, 20)), 22: ((1.10, 0), (1.96, 20)), 23: ((1.02, 0), (3.36, 40)), 24: ((.70, 0), (2.30, 20)), 25: ((1.30, 0), (3.00, 40)), 26: ((2.60, 0), (3.50, 40))}
def ataques(salida, glb=None):
    """Los 16 ataques y la rabieta: a la izquierda el aviso y a la derecha el golpe."""
    import oso_video as V
    w, h, a = 580, 400, 66; n = len(ATAQUES); fi = (n + 1)//2; L = Lamina(2400, 140 + fi*(h + a) + 20, NIVEL, TITULO, '16 ataques y una rabieta: aviso y golpe'); J = [(i, t, dx, w, h) for i in ATAQUES for t, dx in ATAQUES[i]]
    with get_context('fork').Pool(4) as p: R = p.map(_escena, J, chunksize=2)
    orden = [i for i in ATAQUES if i != 18] + [18]; ix = list(ATAQUES)
    for k, i in enumerate(orden):
        x, y = 20 + (k % 2)*1190, 140 + (k//2)*(h + a) + a - 12; x += 595*(k == n - 1 and n % 2)
        for q in (0, 1): L.panel(x + q*(w + 10), y, w, h, R[2*ix.index(i) + q], None)
        rot = Image.fromarray(V.rotulo(V.ESCENAS[i])); L.o.paste(rot, (x, y - 58), rot)
    L.guardar(salida)

#            escena  t    corrido  rótulo
ACCIONES = [(0, 3.5, 150, 'Se acomoda la montaña'), (1, 1.3, -40, 'Hace pesas'), (1, 4.5, -60, 'Gramo cree que pudo'), (2, 2.2, 0, 'Su tecito'), (2, 3.3, 0, 'Crac. No fue él'), (3, 2.5, 0, 'Pierna arriba...'), (3, 4.4, 0, '...y nieve para la suerte'), (4, 1.6, 0, 'La panza es cama elástica'), (5, 1.3, 0, 'Siesta con respaldo'), (6, .5, 0, 'Pasea con todo encima'), (7, .4, 0, 'A la carga'), ('Acecha_loop', .3, 0, 'Al acecho'),
            ('Retrocede_loop', .3, 0, 'Retrocede'), (8, .3, 0, '¡Te vio!'), (8, 2.1, 0, 'Suelta el peso: se hunde'), (9, 1.6, 0, '«Ven, ven»'), ('Golpe', .06, 0, 'Golpe: ni lo mueve'), (27, .9, 0, 'Golpe fuerte: sentado'), ('Mareado_loop', .5, 0, 'Mareado'), (29, 2.0, 0, 'Desentierra su montaña'), (28, 3.0, 0, 'Si gana, el campeón es Gramo'), (30, 1.8, 0, 'Cae como un árbol'), (30, 3.8, -60, 'Uno, dos... no puede'), (30, 5.5, 0, 'Lo intenta'), (30, 9.0, 0, '¡Y lo levanta!')]
def _extras(V):
    """Escenas que el video no usa, para la lámina."""
    C, E = V.C, V.E; X = {}
    for n, c in (('Acecha_loop', C(0, -34, 5, 5.2, 0, .86, .1)), ('Retrocede_loop', C(0, -34, 5, 5.2, 0, .90, 0)), ('Golpe', C(0, -26, 5, 4.8, 0, 1.0, 0)), ('Mareado_loop', C(0, -24, 5, 4.6, 0, 1.06, 0))): V.ESCENAS.append(dict(V.E(n, n, 2.0, c, tipo=None), corte=True, num=None)); X[n] = len(V.ESCENAS) - 1
    return X
def acciones(salida, glb=None):
    import oso_video as V, oso_ataques as A
    X = _extras(V); n = len(ACCIONES); fi = (n + 4)//5; w, h = 456, 400; L = Lamina(2400, 140 + fi*(h + 20) + 10, NIVEL, TITULO, f'así se mueve ({len(A.TODOS)} animaciones)'); J = [(X.get(i, i), t, dx, 468 if k % 5 == 4 else w, h) for k, (i, t, dx, _) in enumerate(ACCIONES)]
    with get_context('fork').Pool(4) as p: R = p.map(_escena, J, chunksize=2)
    for k, ((i, t, dx, tx), im) in enumerate(zip(ACCIONES, R)): L.panel(20 + (k % 5)*473, 140 + (k//5)*(h + 20), J[k][3], h, im, tx, tam=25)
    L.guardar(salida)

def _par(j):
    w, h, g, glb = j; from estudio import Estudio, Escena, camara
    A, R = Escena(glb), Escena(RATON); st = Estudio(w, h, ss=3, R=3072); st.sin_sombra = .6; e = np.array([math.cos(math.radians(g)), 0, -math.sin(math.radians(g))]); M1 = np.eye(4); M1[:3, 3] = -e*.50; M2 = np.eye(4); M2[:3, 3] = e*.86
    Ta = st.sobre_piso(st.triangulos(A, {k: M1 @ v for k, v in A.pose('Idle_loop', 2.45).items()}, **LUZ_JUEGO)); Tb = st.sobre_piso(st.triangulos(R, {k: M2 @ v for k, v in R.pose('Idle_loop', 1.0).items()}, **LUZ_JUEGO))
    return st.dibujar([Ta, Tb], camara(giro=math.radians(g), altura=math.radians(6), distancia=5.0, foco=(0, .86, 0)), fov=26, amb=taller(g, 38, 46), centro=(0, .8, 0), radio=2.3, vineta=.12)
def raton(salida, glb=GLB):
    """Tonelada junto al Ratón ladrón (el estilo de referencia), de frente, tres cuartos, de lado y de espaldas."""
    L = Lamina(2400, 1688, NIVEL, TITULO, 'junto al Ratón ladrón, el mismo estilo'); w, h = 1170, 744; V_ = ((0, 'de frente'), (-30, 'tres cuartos'), (-90, 'de lado'), (180, 'de espaldas'))
    with get_context('fork').Pool(4) as p: R = p.map(_par, [(w, h, g, glb) for g, _ in V_], chunksize=1)
    for i, ((g, tx), im) in enumerate(zip(V_, R)): L.panel(20 + (i % 2)*(w + 20), 140 + (i//2)*(h + 20), w, h, im, tx)
    L.guardar(salida)

def gif(salida, glb=None):
    """GIF: hace pesas, el montañazo, el cerebro congelado y los ocho brazos."""
    J = [(i, a + k/12, dx, 480, 360) for i, a, b, dx in ((1, .9, 2.1, -40), (17, 1.0, 2.9, 20), (23, .7, 3.4, 20), (25, 1.3, 3.2, 20)) for k in range(int((b - a)*12))]
    with get_context('fork').Pool(4) as p: R = p.map(_escena, J, chunksize=3)
    ims = [Image.fromarray(c).convert('P', palette=Image.ADAPTIVE, colors=250, dither=Image.Dither.NONE) for c in R]; ims[0].save(salida, save_all=True, append_images=ims[1:], duration=83, loop=0, optimize=True); print(salida, len(ims))

if __name__ == '__main__':
    a = sys.argv[1:]; que = a[0] if a else 'diseno'; out = a[1] if len(a) > 1 else f'/tmp/oso_{que}.' + ('gif' if que == 'gif' else 'jpg'); globals()[que](out, a[2] if len(a) > 2 else GLB)
