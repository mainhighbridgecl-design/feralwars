"""Láminas del Murciélago dramático: el diseño (con el viejo de «antes», detalles y caras), sus 16 ataques, sus acciones, la comparación con
el Ratón ladrón y el GIF. Las de ataques y acciones se sacan de las escenas del video, con la torre y los muñecos de práctica.

Uso: python3 herramientas/murcielago_lamina.py diseno|ataques|acciones|raton|gif <salida>          (MURCIELAGO = el .glb)
"""
import math, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import estudio_piel
from lamina_personaje import *
from multiprocessing import get_context
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); GLB = os.environ.get('MURCIELAGO', os.path.join(RAIZ, 'arte3d/pruebas/murcielago/Murcielago_dramatico.glb')); os.environ['MURCIELAGO'] = GLB; ANTES = os.path.join(RAIZ, 'arte3d/monstruos/murcielago/modelo.glb'); RATON = os.path.join(RAIZ, 'arte3d/pruebas/raton/Raton_Ladron.glb')
NIVEL, TITULO = 'Nv 19', 'MURCIÉLAGO DRAMÁTICO'

class Taller:
    """Saca las fotos de la lámina de a varias a la vez: pide(...) las anota y revela() las devuelve en orden. foco: (x, y, z) o (pieza, dx, dy, dz)."""
    F = {}
    def __init__(s): s.J = []
    def pide(s, L, x, y, w, h, tx, ruta, clip, t, g, a, d, fo, borde=0, tam=30, **k): s.J.append((L, x, y, w, h, tx, borde, tam, (ruta, w, h, clip, t, g, a, d, fo, k)))
    @staticmethod
    def _una(j):
        ruta, w, h, clip, t, g, a, d, fo, k = j; k = dict(k); ra = k.pop('radio', 1.5); viejo = ruta == ANTES
        if ruta == 'torre': return _torre(w, h, clip, t, g, a, d, fo)
        if ruta not in Taller.F: Taller.F[ruta] = Foto(ruta, dict(ganancia=1.0, emision=.22), radio=1.5) if viejo else Foto(ruta, radio=ra)
        F = Taller.F[ruta]
        if isinstance(fo[0], str): e = F.e; ix = next(i for i, n in enumerate(e.nodos) if n['name'] == fo[0]); fo = tuple(e.pose(clip, t)[ix][:3, 3] + np.array(fo[1:]))
        return F(w, h, clip, t, g, a, d, fo, **dict(dict(centro=(0, .6, 0), clave=36), **k))
    def revela(s):
        with get_context('fork').Pool(4) as p: R = p.map(Taller._una, [j[-1] for j in s.J], chunksize=1)
        for (L, x, y, w, h, tx, borde, tam, _), im in zip(s.J, R): L.panel(x, y, w, h, im, tx, borde=borde, tam=tam)
def _torre(w, h, clip, t, g, a, d, fo):
    """El retrato grande, en su torre."""
    import murcielago_video as V, murcielago_torre as MT
    e, c = Escena(GLB), Escena(os.path.join(os.environ['SALIDA'], 'torre.glb')); st = Estudio(w, h, ss=3, R=3072); L = [st.sobre_piso(st.triangulos(e, e.pose(clip, t), **LUZ_JUEGO)), st.triangulos(c, c.pose('Quieto', 0), **LUZ_JUEGO), V.cielo()]; st.sin_sombra = np.concatenate([np.full(len(L[0][0]), .6)] + [np.full(len(x[0]), -1.0) for x in L[1:]])
    return st.dibujar(L, camara(giro=math.radians(g), altura=math.radians(a), distancia=d, foco=fo), fov=30, amb=V.luces(g), luces=[(p, V.hx('ff8a3c'), 2.0, 2.4) for p in MT.BRASAS['torre']], centro=(0, .6, 0), radio=1.7, vineta=.2, glow=1.0)

def diseno(salida, glb=GLB):
    f = glb; L = Lamina(2400, 2052, NIVEL, TITULO, 'nuevo diseño, hecho desde cero'); T = Taller()
    T.pide(L, 20, 140, 1000, 1000, None, 'torre', 'Guardia_loop', .3, -22, 4, 2.62, (.05, .63, 0))
    T.pide(L, 716, 838, 276, 276, None, ANTES, None, 0, -34, 14, 2.75, (0, .46, 0), borde=7, clave=30)
    x = [1040, 1493, 1946]; w = 434
    for i, (c, t, g, a, d, fo, tx) in enumerate((('Idle_loop', .30, 0, 5, 3.25, (0, .58, 0), 'de frente'), ('Idle_loop', .30, -84, 5, 3.25, (0, .58, .0), 'de perfil'), ('Idle_loop', .30, 172, 10, 3.25, (0, .56, 0), 'de espaldas'))): T.pide(L, x[i], 140, w, 490, tx, f, c, t, g, a, d, fo)
    for i, (c, t, g, a, d, fo, tx) in enumerate((('Un_tres', 2.86, -14, 3, 4.5, (0, .86, 0), 'su capa es su ala'), ('Duerme_loop', 1.4, 26, 5, 3.7, (-.07, .64, 0), 'duerme en su ataúd'), ('Guardia_loop', .3, -52, 6, 1.55, ('Espada', -.02, .06, .10), 'espada: un fierro de asar'))): T.pide(L, x[i], 650, w, 490, tx, f, c, t, g, a, d, fo, clave=30, tam=26)
    w = 575; x = [20, 615, 1210, 1805]
    for i, (c, t, g, a, d, fo, tx) in enumerate((('Idle_loop', 4.05, -44, 4, .78, ('Arana', .02, .01, 0), 'Crescendo, su araña violinista'), ('Idle_loop', .30, -26, 12, .78, ('Copa', .03, .03, 0), '«sangre»: jugo de frutilla'), ('Guardia_loop', .3, -12, 2, 1.12, ('Chorrera', 0, -.03, .02), 'chaleco, faja y reloj en las 12'), ('Finge', 3.2, -40, 4, 1.35, (-.02, .92, .0), 'la araña le pone nota a todo'))): T.pide(L, x[i], 1160, w, 460, tx, f, c, t, g, a, d, fo, clave=30, tam=30, sin=tuple(f'FxNota{q}' for q in range(8)))
    w = 280
    for i, (c, t, g, d, fo, tx) in enumerate((('Capotazo', 2.9, -10, 1.62, (0, .86, .05), '¡olé!'), ('Un_tres', 2.3, -16, 1.62, (0, .86, .05), '¿¡un TRES!?'), ('Sangre', 1.62, -8, 1.62, (0, .84, .05), '¿sangre?'), ('Te_vio', .46, -14, 1.62, (0, .86, .05), '¡susto!'), ('Lagrimas', 1.14, -20, 1.75, (0, .70, .05), 'llora a mares'), ('Abrazo', 2.26, -14, 1.62, (0, .84, .05), '¡puaj!'), ('Finge', 1.35, -34, 1.62, (-.06, .56, -.06), 'se muere (mentira)'))): T.pide(L, 20 + i*(w + 20), 1640, w if i < 6 else 2380 - (20 + 6*(w + 20)), 392, tx, f, c, t, g, 4, d, fo, tam=26)
    T.revela(); L.pastilla(730, 850, 'antes', 28); L.guardar(salida)

# ------------------------------------------------------------------------------ lo que sale del video
def _escena(j):
    i, t, dx, w, h = j; import murcielago_video as V
    if i not in _escena.R: _escena.R[i] = V.Rodaje(i); _escena.R[i].limpio = True
    U = _escena.R[i].cuadro(round(t*30)/30); a = min(1280, int(720*w/h)); b = int(a*h/w); x = min(1280 - a, max(0, (1280 - a)//2 + dx)); return np.array(Image.fromarray(U[(720 - b)//2:(720 - b)//2 + b, x:x + a]).resize((w, h), Image.LANCZOS))
_escena.R = {}
#          escena: (segundo, corrido) del aviso y del golpe
ATAQUES = {9: ((.72, 0), (1.36, 40)), 10: ((.78, 0), (1.18, 0)), 11: ((1.16, 30), (1.78, 0)), 12: ((.52, 0), (1.22, 0)), 13: ((.86, 0), (1.14, 40)), 14: ((1.78, 30), (2.94, 20)), 15: ((1.76, 40), (2.15, 40)), 16: ((.40, 0), (.84, 40)),
           17: ((1.86, 0), (2.84, 20)), 18: ((.40, 0), (1.52, 40)), 19: ((1.40, 60), (2.72, 60)), 20: ((.56, 0), (1.72, 40)), 21: ((.62, -40), (2.76, 40)), 22: ((.90, 0), (1.80, 40)), 23: ((1.32, 0), (2.22, 40)), 24: ((1.20, 0), (2.50, 40)), 25: ((1.30, 0), (4.38, 0))}
def ataques(salida, glb=None):
    """Los 16 ataques y la rabieta: a la izquierda el aviso y a la derecha el golpe."""
    import murcielago_video as V
    w, h, a = 580, 400, 66; n = len(ATAQUES); fi = (n + 1)//2; L = Lamina(2400, 140 + fi*(h + a) + 20, NIVEL, TITULO, '16 ataques y una rabieta: aviso y golpe'); J = [(i, t, dx, w, h) for i in ATAQUES for t, dx in ATAQUES[i]]
    with get_context('fork').Pool(4) as p: R = p.map(_escena, J, chunksize=2)
    orden = [i for i in ATAQUES if i != 17] + [17]; ix = list(ATAQUES)
    for k, i in enumerate(orden):
        x, y = 20 + (k % 2)*1190, 140 + (k//2)*(h + a) + a - 12; x += 595*(k == n - 1 and n % 2)
        for q in (0, 1): L.panel(x + q*(w + 10), y, w, h, R[2*ix.index(i) + q], None)
        rot = Image.fromarray(V.rotulo(V.ESCENAS[i])); L.o.paste(rot, (x, y - 58), rot)
    L.guardar(salida)

#            escena  t    corrido  rótulo
ACCIONES = [(0, 3.0, 40, 'Se tapa y sube las cejas'), (1, 1.6, 0, 'Una luciérnaga: ¡el SOL!'), (1, 3.75, 0, 'Espía qué nota le pusieron'), (2, 1.7, 0, '¿Eso es sangre?'), (2, 3.6, 0, 'La araña la prueba: es jugo'), (3, 1.12, 0, 'Su famosa vuelta de capa'), (3, 2.1, 0, '...se pisa el ruedo'), (4, 2.6, 0, 'Duerme con su peluche'), (5, 1.1, 0, 'Al acecho, en puntas de pie'), (6, 1.2, 0, 'Corre: primero la copa'), (7, 1.5, 0, 'Vuela'), ('Retrocede_loop', .3, 0, 'Se retira con dignidad'),
            (8, .50, 0, 'Te ve y escupe el jugo'), (8, 1.96, 0, 'Desenvaina con violín'), ('Golpe', .06, 0, '«¡Bárbaro!»'), (26, .92, 0, 'Golpe fuerte: se desmaya'), ('Mareado_loop', .5, 0, 'Mareado de verdad'), (27, .85, 0, 'Si gana, saluda'), (27, 2.85, 0, '¿Un nueve?'), (27, 3.55, 0, '¡NUEVE!'), (28, 1.8, 0, 'Esta vez no actúa'), (28, 4.6, 0, 'Un 3, como siempre'), (28, 6.7, 0, 'No se levanta... le toca'), (28, 9.1, 0, 'Por fin, su 10'), (28, 10.3, 0, 'Y ahí sí')]
def _extras(V):
    """Escenas que el video no usa, para la lámina."""
    C, E = V.C, V.E; X = {}
    for n, c in (('Retrocede_loop', C(0, -34, 5, 3.2, 0, .62, 0)), ('Golpe', C(0, -28, 5, 2.9, 0, .66, .05)), ('Mareado_loop', C(0, -24, 5, 3.1, 0, .66, 0))): V.ESCENAS.append(dict(V.E(n, n, 2.0, c, tipo=None), corte=True, num=None)); X[n] = len(V.ESCENAS) - 1
    return X
def acciones(salida, glb=None):
    import murcielago_video as V, murcielago_ataques as A
    X = _extras(V); n = len(ACCIONES); fi = (n + 4)//5; w, h = 456, 400; L = Lamina(2400, 140 + fi*(h + 20) + 10, NIVEL, TITULO, f'así se mueve ({len(A.TODOS)} animaciones)'); J = [(X.get(i, i), t, dx, 468 if k % 5 == 4 else w, h) for k, (i, t, dx, _) in enumerate(ACCIONES)]
    with get_context('fork').Pool(4) as p: R = p.map(_escena, J, chunksize=2)
    for k, ((i, t, dx, tx), im) in enumerate(zip(ACCIONES, R)): L.panel(20 + (k % 5)*473, 140 + (k//5)*(h + 20), J[k][3], h, im, tx, tam=25)
    L.guardar(salida)

def _par(j):
    w, h, g, glb = j; from estudio import Estudio, Escena, camara
    A, R = Escena(glb), Escena(RATON); st = Estudio(w, h, ss=3, R=3072); st.sin_sombra = .6; e = np.array([math.cos(math.radians(g)), 0, -math.sin(math.radians(g))]); M1 = np.eye(4); M1[:3, 3] = -e*.42; M2 = np.eye(4); M2[:3, 3] = e*.46
    Ta = st.sobre_piso(st.triangulos(A, {k: M1 @ v for k, v in A.pose('Idle_loop', .30).items()}, **LUZ_JUEGO)); Tb = st.sobre_piso(st.triangulos(R, {k: M2 @ v for k, v in R.pose('Idle_loop', 1.0).items()}, **LUZ_JUEGO))
    return st.dibujar([Ta, Tb], camara(giro=math.radians(g), altura=math.radians(6), distancia=3.2, foco=(0, .56, 0)), fov=26, amb=taller(g, 38, 46), centro=(0, .5, 0), radio=1.7, vineta=.12)
def raton(salida, glb=GLB):
    """El Conde junto al Ratón ladrón (el estilo de referencia), de frente, tres cuartos, de lado y de espaldas."""
    L = Lamina(2400, 1688, NIVEL, TITULO, 'junto al Ratón ladrón, el mismo estilo'); w, h = 1170, 744; V_ = ((0, 'de frente'), (-30, 'tres cuartos'), (-90, 'de lado'), (180, 'de espaldas'))
    with get_context('fork').Pool(4) as p: R = p.map(_par, [(w, h, g, glb) for g, _ in V_], chunksize=1)
    for i, ((g, tx), im) in enumerate(zip(V_, R)): L.panel(20 + (i % 2)*(w + 20), 140 + (i//2)*(h + 20), w, h, im, tx)
    L.guardar(salida)

def gif(salida, glb=None):
    """GIF: se tapa con la capa, torea, se hace el muerto y sube la luna de sangre."""
    J = [(i, a + k/12, dx, 480, 360) for i, a, b, dx in ((0, 2.5, 4.0, 40), (10, .5, 2.9, 0), (15, .6, 2.9, 20), (24, .4, 3.7, 0)) for k in range(int((b - a)*12))]
    with get_context('fork').Pool(4) as p: R = p.map(_escena, J, chunksize=3)
    ims = [Image.fromarray(c).convert('P', palette=Image.ADAPTIVE, colors=250, dither=Image.Dither.NONE) for c in R]; ims[0].save(salida, save_all=True, append_images=ims[1:], duration=83, loop=0, optimize=True); print(salida, len(ims))

if __name__ == '__main__':
    a = sys.argv[1:]; que = a[0] if a else 'diseno'; out = a[1] if len(a) > 1 else f'/tmp/murcielago_{que}.' + ('gif' if que == 'gif' else 'jpg'); globals()[que](out, a[2] if len(a) > 2 else GLB)
