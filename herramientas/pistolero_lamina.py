"""Láminas del Escorpión pistolero: el diseño (con el escorpión del desierto de «antes», detalles y caras), sus 16 ataques, sus acciones, la comparación con
el Ratón ladrón y con la Escorpiona, y el GIF. Las de ataques y acciones se sacan de las escenas del video, con el pueblo y los muñecos de práctica.

Uso: python3 herramientas/pistolero_lamina.py diseno|ataques|acciones|familia|gif <salida>          (PISTOLERO = el .glb, ESCORPIONA = el de ella)
"""
import math, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import estudio_piel
from lamina_personaje import *
from multiprocessing import get_context
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); GLB = os.environ.get('PISTOLERO', os.path.join(RAIZ, 'arte3d/pruebas/pistolero/Escorpion_pistolero.glb')); os.environ['PISTOLERO'] = GLB; os.environ.setdefault('SALIDA', '/tmp/pistolero_video'); ANTES = os.path.join(RAIZ, 'arte3d/monstruos/escorpion/modelo.glb'); RATON = os.path.join(RAIZ, 'arte3d/pruebas/raton/Raton_Ladron.glb'); ELLA = os.environ.get('ESCORPIONA', os.path.join(RAIZ, 'arte3d/pruebas/escorpiona/Escorpiona_sobreprotectora.glb'))
NIVEL, TITULO = 'Nv 38', 'ESCORPIÓN PISTOLERO'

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
        if ruta == 'pueblo': return _pueblo(w, h, clip, t, g, a, d, fo)
        if ruta not in Taller.F: Taller.F[ruta] = Foto(ruta, dict(ganancia=1.0, emision=.22, tinte=np.array([1.25, 1.10, .70])), radio=1.5) if viejo else Foto(ruta, radio=ra)
        F = Taller.F[ruta]
        if isinstance(fo[0], str): e = F.e; ix = next(i for i, n in enumerate(e.nodos) if n['name'] == fo[0]); fo = tuple(e.pose(clip, t)[ix][:3, 3] + np.array(fo[1:]))
        return F(w, h, clip, t, g, a, d, fo, **dict(dict(centro=(0, .8, 0), clave=36), **k))
    def revela(s):
        with get_context('fork').Pool(4) as p: R = p.map(Taller._una, [j[-1] for j in s.J], chunksize=1)
        for (L, x, y, w, h, tx, borde, tam, _), im in zip(s.J, R): L.panel(x, y, w, h, im, tx, borde=borde, tam=tam)
def _pueblo(w, h, clip, t, g, a, d, fo):
    """El retrato grande, en la calle de Dos Ánimas."""
    import pistolero_video as V
    r = V.Rodaje(0); e = Escena(GLB); st = Estudio(w, h, ss=3, R=3072); L = [st.sobre_piso(st.triangulos(e, e.pose(clip, t), **LUZ_JUEGO)), r.casa, r.cuelga(.4), V.cielo(0)]; st.sin_sombra = np.concatenate([np.full(len(L[0][0]), .6)] + [np.full(len(x[0]), -1.0) for x in L[1:]])
    return st.dibujar(L, camara(giro=math.radians(g), altura=math.radians(a), distancia=d, foco=fo), fov=30, amb=V.luces(g), luces=[], centro=(0, .8, 0), radio=2.6, vineta=.2, glow=1.0)

def diseno(salida, glb=GLB):
    f = glb; L = Lamina(2400, 2052, NIVEL, TITULO, 'nuevo diseño, hecho desde cero'); T = Taller(); I = 'Idle_loop'
    T.pide(L, 20, 140, 1000, 1000, None, 'pueblo', I, .35, -27, 4, 5.3, (.05, 1.06, -.10))
    T.pide(L, 716, 838, 276, 276, None, ANTES, None, 0, -34, 14, 4.4, (0, .72, 0), borde=7, clave=30)
    x = [1040, 1493, 1946]; w = 434
    for i, (c, t, g, a, d, fo, tx) in enumerate(((I, .35, 0, 5, 6.3, (0, 1.02, 0), 'de frente'), (I, .35, -88, 6, 6.6, (0, 1.02, -.20), 'de perfil'), (I, .35, 156, 12, 6.4, (0, 1.02, 0), 'Rulo, de alforja'))): T.pide(L, x[i], 140, w, 490, tx, f, c, t, g, a, d, fo)
    for i, (c, t, g, a, d, fo, tx) in enumerate((('Te_vio', 2.3, -30, 5, 6.1, (.02, 1.02, .10), 'poncho al hombro: va en serio'), ('Correr_loop', .22, -56, 7, 6.6, (0, .98, .05), 'corre con las ocho'), ('Retrato', 2.4, -44, 18, 3.3, (-.04, 1.00, .30), 'el retrato de ella'))): T.pide(L, x[i], 650, w, 490, tx, f, c, t, g, a, d, fo, clave=30, tam=24)
    w = 575; x = [20, 615, 1210, 1805]
    for i, (c, t, g, a, d, fo, tx) in enumerate((('Guardia_loop', .3, -74, 8, 2.3, ('Arma', 0, .02, .04), '«La Señora», su revólver'), (I, .35, -36, 4, 1.55, ('Aguijon', 0, .02, .04), 'la cola es el séptimo tiro'), (I, .35, -36, 24, 3.0, (0, .10, .12), 'siete botas y una pantufla'), ('Muerte', 9.3, -24, 12, 4.2, (.05, .62, .30), 'y al final, una flor'))): T.pide(L, x[i], 1160, w, 460, tx, f, c, t, g, a, d, fo, clave=30, tam=28)
    w = 280
    for i, (c, t, g, d, fo, tx) in enumerate((('Malabares', 2.5, -22, 3.0, (0, 1.16, .10), 'disimula'), ('Armonica', 2.2, -40, 2.9, (0, 1.14, .16), 'milonga'), ('Cartel', 5.7, -26, 2.8, (0, 1.20, .10), '«así está mejor»'), ('Aliento_de_aji', 1.0, -30, 2.9, (0, 1.12, .12), '¡pica!'), ('Burla', 2.0, -28, 2.9, (.02, 1.18, .10), '«¿eso es todo?»'), ('Rabieta', .62, -24, 2.9, (0, 1.12, .14), '¡mi sombrero!'), ('Celebra', 3.3, -32, 4.0, (.04, 1.16, .10), '¡ta-dá!'))): T.pide(L, 20 + i*(w + 20), 1640, w if i < 6 else 2380 - (20 + 6*(w + 20)), 392, tx, f, c, t, g, 4, d, fo, tam=26)
    T.revela(); L.pastilla(730, 850, 'antes', 28); L.guardar(salida)

# ------------------------------------------------------------------------------ lo que sale del video
def _escena(j):
    i, t, dx, w, h = j; import pistolero_video as V
    if i not in _escena.R: _escena.R[i] = V.Rodaje(i); _escena.R[i].limpio = True
    U = _escena.R[i].cuadro(round(t*30)/30); a = min(1280, int(720*w/h)); b = int(a*h/w); x = min(1280 - a, max(0, (1280 - a)//2 + dx)); return np.array(Image.fromarray(U[(720 - b)//2:(720 - b)//2 + b, x:x + a]).resize((w, h), Image.LANCZOS))
_escena.R = {}
#          escena: (segundo, corrido) del aviso y del golpe
ATAQUES = {10: ((.72, 0), (2.10, 0)), 11: ((.50, 0), (1.80, 0)), 12: ((1.12, 0), (2.10, 0)), 13: ((.64, 0), (1.12, 0)), 14: ((.94, 20), (1.88, 0)), 15: ((1.10, 0), (1.46, 0)), 16: ((.94, 0), (1.56, 20)), 17: ((2.38, 0), (3.30, 0)),
           18: ((2.38, 0), (2.80, 0)), 19: ((1.25, 0), (1.90, 0)), 20: ((1.55, 0), (1.95, 0)), 21: ((1.30, 0), (1.66, 0)), 22: ((1.62, 0), (2.40, 0)), 23: ((1.40, 0), (1.95, 0)), 24: ((2.45, 0), (2.80, 0)), 25: ((2.0, 20), (3.62, 0)), 26: ((.62, 0), (4.50, 0))}
def ataques(salida, glb=None):
    """Los 16 ataques y la rabieta: a la izquierda el aviso y a la derecha el golpe."""
    import pistolero_video as V
    w, h, a = 580, 400, 66; n = len(ATAQUES); fi = (n + 1)//2; L = Lamina(2400, 140 + fi*(h + a) + 20, NIVEL, TITULO, '16 ataques y una rabieta'); J = [(i, t, dx, w, h) for i in ATAQUES for t, dx in ATAQUES[i]]
    with get_context('fork').Pool(4) as p: R = p.map(_escena, J, chunksize=2)
    orden = list(ATAQUES); ix = list(ATAQUES)
    for k, i in enumerate(orden):
        x, y = 20 + (k % 2)*1190, 140 + (k//2)*(h + a) + a - 12; x += 595*(k == n - 1 and n % 2)
        for q in (0, 1): L.panel(x + q*(w + 10), y, w, h, R[2*ix.index(i) + q], None)
        rot = Image.fromarray(V.rotulo(V.ESCENAS[i])); L.o.paste(rot, (x, y - 58), rot)
    L.guardar(salida)

#            escena  t    corrido  rótulo
ACCIONES = [(0, 3.4, 0, 'En Dos Ánimas'), (1, .90, 0, 'Practica su truco'), (1, 3.9, 80, 'Rulo se lo trae'), (2, 1.9, 60, '«¿¡Un peso!?»'), (2, 4.45, 60, 'Así está mejor'), (3, 2.4, 0, 'Extraña a alguien'), (3, 4.9, 0, '«¿Qué mira?»'), (4, 3.4, 0, 'Milonga a dos voces'), (5, .8, 60, 'Duerme él...'), (5, 3.0, 40, '...la cola, no'), (6, 1.5, 0, 'Camina sin apuro'), (7, .7, 0, 'Corre'),
            ('Acecha_loop', .3, 0, 'Al acecho'), ('Retrocede_loop', .3, 0, 'Retrocede apuntando'), (8, .62, 0, '¡Te vio!'), (8, 2.2, 0, '«Desenfunde»'), (9, 2.0, 0, '«¿Eso es todo?»'), ('Golpe', .10, 0, 'Golpe'), (27, .50, 0, 'Bajo el sombrero, otro'), ('Mareado_loop', .5, 0, 'Mareado'), (28, 3.2, 0, '¡Ta-dá!'), (29, 1.2, 0, 'Se calma'), (30, 2.6, 0, '«Díganle a mi vieja...»'), (30, 6.5, 0, 'Rulo no entiende'), (30, 9.2, 0, 'El último tiro')]
def _extras(V):
    """Escenas que el video no usa, para la lámina."""
    C, E = V.C, V.E; X = {}
    for n, c in (('Acecha_loop', C(0, -44, 8, 5.6, 0, .96, 0)), ('Retrocede_loop', C(0, -44, 8, 5.6, 0, 1.0, -.05)), ('Golpe', C(0, -32, 7, 5.0, 0, 1.08, 0)), ('Mareado_loop', C(0, -28, 6, 5.0, 0, 1.10, 0))): V.ESCENAS.append(dict(V.E(n, n, 2.0, c, tipo=V.RI, num=None))); X[n] = len(V.ESCENAS) - 1
    return X
def acciones(salida, glb=None):
    import pistolero_video as V, pistolero_ataques as A
    X = _extras(V); n = len(ACCIONES); fi = (n + 4)//5; w, h = 456, 400; L = Lamina(2400, 140 + fi*(h + 20) + 10, NIVEL, TITULO, f'{len(A.CLIPS)} animaciones'); J = [(X.get(i, i), t, dx, 468 if k % 5 == 4 else w, h) for k, (i, t, dx, _) in enumerate(ACCIONES)]
    with get_context('fork').Pool(4) as p: R = p.map(_escena, J, chunksize=2)
    for k, ((i, t, dx, tx), im) in enumerate(zip(ACCIONES, R)): L.panel(20 + (k % 5)*473, 140 + (k//5)*(h + 20), J[k][3], h, im, tx, tam=25)
    L.guardar(salida)

def _par(j):
    w, h, g, glb = j; from estudio import Estudio, Escena, camara
    st = Estudio(w, h, ss=3, R=3072); st.sin_sombra = .6; e = np.array([math.cos(math.radians(g)), 0, -math.sin(math.radians(g))]); L = []
    for ruta, t, x in ((RATON, 1.0, -1.62), (glb, .35, -.12), (ELLA, .35, 1.60)):
        A = Escena(ruta); M = np.eye(4); M[:3, 3] = e*x; L.append(st.sobre_piso(st.triangulos(A, {k: M @ v for k, v in A.pose('Idle_loop', t).items()}, **LUZ_JUEGO)))
    return st.dibujar(L, camara(giro=math.radians(g), altura=math.radians(6), distancia=6.7, foco=(0, .98, 0)), fov=26, amb=taller(g, 38, 46), centro=(0, .8, 0), radio=5.0, vineta=.12)
def familia(salida, glb=GLB):
    """El pistolero entre el Ratón ladrón (el estilo de referencia) y la Escorpiona, de frente, tres cuartos, de lado y de espaldas."""
    L = Lamina(2400, 1688, NIVEL, TITULO, 'entre el Ratón ladrón y la Escorpiona'); w, h = 1170, 744; V_ = ((0, 'de frente'), (-30, 'tres cuartos'), (-90, 'de lado'), (180, 'de espaldas'))
    with get_context('fork').Pool(4) as p: R = p.map(_par, [(w, h, g, glb) for g, _ in V_], chunksize=1)
    for i, ((g, tx), im) in enumerate(zip(V_, R)): L.panel(20 + (i % 2)*(w + 20), 140 + (i//2)*(h + 20), w, h, im, tx)
    L.guardar(salida)

def gif(salida, glb=None):
    """GIF: el truco, el baile, el rodeo y el séptimo tiro."""
    J = [(i, a + k/12, dx, 480, 360) for i, a, b, dx in ((8, .8, 2.3, 0), (13, .5, 2.0, 0), (14, 1.3, 3.0, 0), (25, 2.9, 4.2, 0)) for k in range(int((b - a)*12))]
    with get_context('fork').Pool(4) as p: R = p.map(_escena, J, chunksize=3)
    ims = [Image.fromarray(c).convert('P', palette=Image.ADAPTIVE, colors=250, dither=Image.Dither.NONE) for c in R]; ims[0].save(salida, save_all=True, append_images=ims[1:], duration=83, loop=0, optimize=True); print(salida, len(ims))

if __name__ == '__main__':
    a = sys.argv[1:]; que = a[0] if a else 'diseno'; out = a[1] if len(a) > 1 else f'/tmp/pistolero_{que}.' + ('gif' if que == 'gif' else 'jpg'); globals()[que](out, a[2] if len(a) > 2 else GLB)
