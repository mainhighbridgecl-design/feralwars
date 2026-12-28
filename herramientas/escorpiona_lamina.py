"""Láminas de la Escorpiona sobreprotectora: el diseño (con el escorpión de «antes», detalles y caras), sus 16 ataques, sus acciones, la comparación con el
Ratón ladrón y el GIF. Las de ataques y acciones se sacan de las escenas del video, con el patio y los muñecos de práctica.

Uso: python3 herramientas/escorpiona_lamina.py diseno|ataques|acciones|raton|gif <salida>          (ESCORPIONA = el .glb)
"""
import math, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import estudio_piel
from lamina_personaje import *
from multiprocessing import get_context
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); GLB = os.environ.get('ESCORPIONA', os.path.join(RAIZ, 'arte3d/pruebas/escorpiona/Escorpiona_sobreprotectora.glb')); os.environ['ESCORPIONA'] = GLB; os.environ.setdefault('SALIDA', '/tmp/escorpiona_video'); ANTES = os.path.join(RAIZ, 'arte3d/monstruos/escorpion/modelo.glb'); RATON = os.path.join(RAIZ, 'arte3d/pruebas/raton/Raton_Ladron.glb')
NIVEL, TITULO = 'Nv 18', 'ESCORPIONA SOBREPROTECTORA'

_Lamina = Lamina
class Lamina(_Lamina):
    """La misma lámina, con el título un poco más chico y la bajada en el lugar que queda: este nombre es largo."""
    def __init__(s, W, H, marca, titulo, bajada):
        s.W, s.H = W, H; s.o = Image.new('RGB', (W, H), NOCHE); d = ImageDraw.Draw(s.o); f = letra(74, 900); x = 28 + d.textlength(marca, font=f) + 36; d.text((28, 24), marca, font=f, fill=ORO); d.text((x, 24), titulo, font=f, fill=CLARO); x += d.textlength(titulo, font=f) + 40; k = 42
        while d.textlength(bajada, font=letra(k, 500)) > W - 28 - x: k -= 1
        d.text((W - 28 - d.textlength(bajada, font=letra(k, 500)), 78 - k*.62), bajada, font=letra(k, 500), fill=(150, 156, 200))

class Taller:
    """Saca las fotos de la lámina de a varias a la vez: pide(...) las anota y revela() las devuelve en orden. foco: (x, y, z) o (pieza, dx, dy, dz)."""
    F = {}
    def __init__(s): s.J = []
    def pide(s, L, x, y, w, h, tx, ruta, clip, t, g, a, d, fo, borde=0, tam=30, **k): s.J.append((L, x, y, w, h, tx, borde, tam, (ruta, w, h, clip, t, g, a, d, fo, k)))
    @staticmethod
    def _una(j):
        ruta, w, h, clip, t, g, a, d, fo, k = j; k = dict(k); ra = k.pop('radio', 2.0); viejo = ruta == ANTES
        if ruta == 'patio': return _patio(w, h, clip, t, g, a, d, fo)
        if ruta not in Taller.F: Taller.F[ruta] = Foto(ruta, dict(ganancia=1.0, emision=.22), radio=1.5) if viejo else Foto(ruta, radio=ra)
        F = Taller.F[ruta]
        if isinstance(fo[0], str): e = F.e; ix = next(i for i, n in enumerate(e.nodos) if n['name'] == fo[0]); fo = tuple(e.pose(clip, t)[ix][:3, 3] + np.array(fo[1:]))
        return F(w, h, clip, t, g, a, d, fo, **dict(dict(centro=(0, .8, 0), clave=36), **k))
    def revela(s):
        with get_context('fork').Pool(4) as p: R = p.map(Taller._una, [j[-1] for j in s.J], chunksize=1)
        for (L, x, y, w, h, tx, borde, tam, _), im in zip(s.J, R): L.panel(x, y, w, h, im, tx, borde=borde, tam=tam)
def _patio(w, h, clip, t, g, a, d, fo):
    """El retrato grande, en su patio «a prueba de niños»."""
    import escorpiona_video as V
    r = V.Rodaje(0); e = Escena(GLB); st = Estudio(w, h, ss=3, R=3072); f = np.array(fo); L = [st.sobre_piso(st.triangulos(e, e.pose(clip, t), **LUZ_JUEGO)), r.casa, r.cuelga(.4), V.cielo(0)]; st.sin_sombra = np.concatenate([np.full(len(L[0][0]), .6)] + [np.full(len(x[0]), -1.0) for x in L[1:]])
    return st.dibujar(L, camara(giro=math.radians(g), altura=math.radians(a), distancia=d, foco=fo), fov=30, amb=V.luces(g), luces=[(p, V.hx('ff9a4c'), 1.0, 2.2) for p in V.MT.FAROLES['patio']], centro=(0, .8, 0), radio=2.4, vineta=.2, glow=1.0)

def diseno(salida, glb=GLB):
    f = glb; L = Lamina(2400, 2052, NIVEL, TITULO, 'nuevo diseño, hecho desde cero'); T = Taller()
    T.pide(L, 20, 140, 1000, 1000, None, 'patio', 'Idle_loop', .35, -28, 5, 4.55, (.07, .94, -.10))
    T.pide(L, 716, 838, 276, 276, None, ANTES, None, 0, -34, 14, 4.4, (0, .72, 0), borde=7, clave=30)
    x = [1040, 1493, 1946]; w = 434
    for i, (c, t, g, a, d, fo, tx) in enumerate((('Idle_loop', .35, 0, 5, 5.6, (0, .96, 0), 'de frente'), ('Idle_loop', .35, -86, 6, 5.6, (0, .96, -.15), 'de perfil'), ('Idle_loop', .35, 158, 12, 5.6, (0, .94, 0), 'ojos en la nuca'))): T.pide(L, x[i], 140, w, 490, tx, f, c, t, g, a, d, fo)
    for i, (c, t, g, a, d, fo, tx) in enumerate((('Brillo_de_luna', 1.0, -26, 2, 6.9, (.12, 1.42, 0), 'brilla con la luna'), ('Te_vio', 1.24, -24, 5, 4.9, (0, 1.10, .05), 'sin corcho: va en serio'), ('Correr_loop', .22, -50, 7, 5.4, (0, .84, 0), 'corre con todos encima'))): T.pide(L, x[i], 650, w, 490, tx, f, c, t, g, a, d, fo, clave=30, tam=26)
    w = 575; x = [20, 615, 1210, 1805]
    for i, (c, t, g, a, d, fo, tx) in enumerate((('Idle_loop', .35, 118, 26, 2.0, ('Cuna', 0, .16, 0), 'la cuna: un escudo, y sus siete hijos'), ('Idle_loop', .35, -30, 4, 1.65, ('Aguijon', .02, -.06, .02), 'el aguijón, con corcho y móvil'), ('Idle_loop', .35, -42, 26, 2.75, (0, .06, .10), 'ocho pantuflas de lana'), ('Muerte', 7.6, -8, 12, 3.4, (.36, .34, .45), 'al final, la cuidan a ella'))): T.pide(L, x[i], 1160, w, 460, tx, f, c, t, g, a, d, fo, clave=30, tam=28)
    w = 280
    for i, (c, t, g, d, fo, tx) in enumerate((('Arrulla', 1.6, 44, 2.1, (.02, 1.10, .06), 'canta'), ('Cuenta', 3.0, -14, 2.0, (0, 1.18, .08), '¿¡y Siete!?'), ('Limpia', 1.9, 16, 2.5, (.05, 1.08, .20), 'una manchita'), ('Teje', 1.2, -16, 2.2, (.02, 1.02, .16), 'teje'), ('Burla', 1.5, -18, 2.3, (0, 1.10, .10), '¡no y no!'), ('Rabieta', 2.2, -20, 2.4, (0, 1.12, .10), 'la rabieta'), ('Celebra', 2.0, -34, 3.0, (.02, .86, .40), 'y si gana, te arropa'))): T.pide(L, 20 + i*(w + 20), 1640, w if i < 6 else 2380 - (20 + 6*(w + 20)), 392, tx, f, c, t, g, 4, d, fo, tam=26)
    T.revela(); L.pastilla(730, 850, 'antes', 28); L.guardar(salida)

# ------------------------------------------------------------------------------ lo que sale del video
def _escena(j):
    i, t, dx, w, h = j; import escorpiona_video as V
    if i not in _escena.R: _escena.R[i] = V.Rodaje(i); _escena.R[i].limpio = True
    U = _escena.R[i].cuadro(round(t*30)/30); a = min(1280, int(720*w/h)); b = int(a*h/w); x = min(1280 - a, max(0, (1280 - a)//2 + dx)); return np.array(Image.fromarray(U[(720 - b)//2:(720 - b)//2 + b, x:x + a]).resize((w, h), Image.LANCZOS))
_escena.R = {}
#          escena: (segundo, corrido) del aviso y del golpe
ATAQUES = {10: ((.77, 20), (1.56, 60)), 11: ((.97, 20), (1.60, 40)), 12: ((.50, 20), (1.40, 0)), 13: ((.62, 0), (1.00, 40)), 14: ((.50, 0), (1.06, 60)), 15: ((.50, 0), (.90, 40)), 16: ((.80, 60), (1.53, 40)), 17: ((1.24, 40), (1.84, 40)),
           18: ((.76, 0), (1.76, 40)), 19: ((.66, 0), (1.60, 20)), 20: ((.90, 0), (1.24, 40)), 21: ((.70, 0), (1.24, 60)), 22: ((.76, 20), (1.74, 40)), 23: ((1.10, 20), (1.76, 40)), 24: ((.60, 0), (1.22, 20)), 25: ((1.62, 0), (2.42, 0)), 26: ((.70, 0), (2.60, 40))}
def ataques(salida, glb=None):
    """Los 16 ataques y la rabieta: a la izquierda el aviso y a la derecha el golpe."""
    import escorpiona_video as V
    w, h, a = 580, 400, 66; n = len(ATAQUES); fi = (n + 1)//2; L = Lamina(2400, 140 + fi*(h + a) + 20, NIVEL, TITULO, '16 ataques y una rabieta'); J = [(i, t, dx, w, h) for i in ATAQUES for t, dx in ATAQUES[i]]
    with get_context('fork').Pool(4) as p: R = p.map(_escena, J, chunksize=2)
    orden = list(ATAQUES); ix = list(ATAQUES)
    for k, i in enumerate(orden):
        x, y = 20 + (k % 2)*1190, 140 + (k//2)*(h + a) + a - 12; x += 595*(k == n - 1 and n % 2)
        for q in (0, 1): L.panel(x + q*(w + 10), y, w, h, R[2*ix.index(i) + q], None)
        rot = Image.fromarray(V.rotulo(V.ESCENAS[i])); L.o.paste(rot, (x, y - 58), rot)
    L.guardar(salida)

#            escena  t    corrido  rótulo
ACCIONES = [(0, 4.2, 150, 'En casa, con todos encima'), (1, 1.6, 0, 'Uno, dos, tres...'), (1, 3.0, 0, '¿¡Y SIETE!?'), (1, 4.4, 0, 'Estaba en el moño'), (2, 1.3, 0, 'Teje un chaleco'), (2, 3.7, 0, 'A Siete le pica'), (3, 1.9, 0, 'Una manchita'), (4, 2.0, 0, 'Canción de cuna'), (5, 1.0, 0, 'Duerme...'), (5, 3.0, 0, '...pero la nuca vigila'), (6, .5, 0, 'De paseo'), (7, .4, 0, 'Corre'),
            ('Acecha_loop', .3, 0, 'Al acecho'), ('Retrocede_loop', .3, 0, 'Retrocede, tapándolos'), (8, .5, 0, '«¡Niños, atrás!»'), (8, 1.24, 0, '¡Pop! Sin corcho'), (9, 1.4, 0, '«¡No, no y no!»'), ('Golpe', .10, 0, 'Golpe'), (27, .30, 0, 'Golpe fuerte: tapa la cuna'), ('Mareado_loop', .5, 0, 'Mareada'), (28, 2.2, 0, 'Si gana, te arropa'), (29, .95, 0, 'Vuelve el corcho'), (30, 1.4, 0, '«Pórtense bien...»'), (30, 4.0, 0, 'Los siete la tapan'), (30, 6.6, 0, '«Buenas noches, mamá»')]
def _extras(V):
    """Escenas que el video no usa, para la lámina."""
    C, E = V.C, V.E; X = {}
    for n, c in (('Acecha_loop', C(0, -40, 8, 4.8, 0, .84, 0)), ('Retrocede_loop', C(0, -40, 8, 4.8, 0, .94, -.05)), ('Golpe', C(0, -32, 7, 4.6, 0, 1.0, 0)), ('Mareado_loop', C(0, -28, 6, 4.4, 0, 1.02, 0))): V.ESCENAS.append(dict(V.E(n, n, 2.0, c, tipo=V.RI, num=None))); X[n] = len(V.ESCENAS) - 1
    return X
def acciones(salida, glb=None):
    import escorpiona_video as V, escorpiona_ataques as A
    X = _extras(V); n = len(ACCIONES); fi = (n + 4)//5; w, h = 456, 400; L = Lamina(2400, 140 + fi*(h + 20) + 10, NIVEL, TITULO, f'{len(A.CLIPS)} animaciones'); J = [(X.get(i, i), t, dx, 468 if k % 5 == 4 else w, h) for k, (i, t, dx, _) in enumerate(ACCIONES)]
    with get_context('fork').Pool(4) as p: R = p.map(_escena, J, chunksize=2)
    for k, ((i, t, dx, tx), im) in enumerate(zip(ACCIONES, R)): L.panel(20 + (k % 5)*473, 140 + (k//5)*(h + 20), J[k][3], h, im, tx, tam=25)
    L.guardar(salida)

def _par(j):
    w, h, g, glb = j; from estudio import Estudio, Escena, camara
    A, R = Escena(glb), Escena(RATON); st = Estudio(w, h, ss=3, R=3072); st.sin_sombra = .6; e = np.array([math.cos(math.radians(g)), 0, -math.sin(math.radians(g))]); M1 = np.eye(4); M1[:3, 3] = -e*.56; M2 = np.eye(4); M2[:3, 3] = e*.94
    Ta = st.sobre_piso(st.triangulos(A, {k: M1 @ v for k, v in A.pose('Idle_loop', .35).items()}, **LUZ_JUEGO)); Tb = st.sobre_piso(st.triangulos(R, {k: M2 @ v for k, v in R.pose('Idle_loop', 1.0).items()}, **LUZ_JUEGO))
    return st.dibujar([Ta, Tb], camara(giro=math.radians(g), altura=math.radians(6), distancia=5.1, foco=(0, .90, 0)), fov=26, amb=taller(g, 38, 46), centro=(0, .8, 0), radio=4.2, vineta=.12)
def raton(salida, glb=GLB):
    """Doña Ponzoña junto al Ratón ladrón (el estilo de referencia), de frente, tres cuartos, de lado y de espaldas."""
    L = Lamina(2400, 1688, NIVEL, TITULO, 'junto al Ratón ladrón'); w, h = 1170, 744; V_ = ((0, 'de frente'), (-30, 'tres cuartos'), (-90, 'de lado'), (180, 'de espaldas'))
    with get_context('fork').Pool(4) as p: R = p.map(_par, [(w, h, g, glb) for g, _ in V_], chunksize=1)
    for i, ((g, tx), im) in enumerate(zip(V_, R)): L.panel(20 + (i % 2)*(w + 20), 140 + (i//2)*(h + 20), w, h, im, tx)
    L.guardar(salida)

def gif(salida, glb=None):
    """GIF: cuenta a los niños, la chancla, el agarrón y «hasta tres»."""
    J = [(i, a + k/12, dx, 480, 360) for i, a, b, dx in ((1, 2.0, 3.6, 0), (13, .4, 1.9, 40), (12, .4, 1.9, 10), (25, 1.3, 3.0, 0)) for k in range(int((b - a)*12))]
    with get_context('fork').Pool(4) as p: R = p.map(_escena, J, chunksize=3)
    ims = [Image.fromarray(c).convert('P', palette=Image.ADAPTIVE, colors=250, dither=Image.Dither.NONE) for c in R]; ims[0].save(salida, save_all=True, append_images=ims[1:], duration=83, loop=0, optimize=True); print(salida, len(ims))

if __name__ == '__main__':
    a = sys.argv[1:]; que = a[0] if a else 'diseno'; out = a[1] if len(a) > 1 else f'/tmp/escorpiona_{que}.' + ('gif' if que == 'gif' else 'jpg'); globals()[que](out, a[2] if len(a) > 2 else GLB)
