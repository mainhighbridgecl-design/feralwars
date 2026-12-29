"""Láminas del Águila valkiria: el diseño (con el águila de «antes», detalles y caras), sus 16 ataques, sus acciones, la comparación con el Ratón ladrón y el GIF.
Las de ataques y acciones se sacan de las escenas del video, con la cumbre y los muñecos de práctica.

Uso: python3 herramientas/valkiria_lamina.py diseno|ataques|acciones|familia|gif <salida>          (VALKIRIA = el .glb)
"""
import math, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import estudio_piel
from lamina_personaje import *
from multiprocessing import get_context
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); GLB = os.environ.get('VALKIRIA', os.path.join(RAIZ, 'arte3d/pruebas/aguila/Aguila_valkiria.glb')); os.environ['VALKIRIA'] = GLB; os.environ.setdefault('SALIDA', '/tmp/valkiria_video'); ANTES = os.path.join(RAIZ, 'arte3d/monstruos/aguila_cumbres/modelo.glb'); RATON = os.path.join(RAIZ, 'arte3d/pruebas/raton/Raton_Ladron.glb')
NIVEL, TITULO = 'Nv 20', 'ÁGUILA VALKIRIA'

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
        if ruta == 'cumbre': return _cumbre(w, h, clip, t, g, a, d, fo)
        if ruta not in Taller.F: Taller.F[ruta] = Foto(ruta, dict(ganancia=1.0, emision=.22, tinte=np.array([1.25, 1.10, .70])), radio=1.5) if viejo else Foto(ruta, radio=ra)
        F = Taller.F[ruta]
        if isinstance(fo[0], str): e = F.e; ix = next(i for i, n in enumerate(e.nodos) if n['name'] == fo[0]); fo = tuple(e.pose(clip, t)[ix][:3, 3] + np.array(fo[1:]))
        return F(w, h, clip, t, g, a, d, fo, **dict(dict(centro=(0, .8, 0), clave=36), **k))
    def revela(s):
        with get_context('fork').Pool(4) as p: R = p.map(Taller._una, [j[-1] for j in s.J], chunksize=1)
        for (L, x, y, w, h, tx, borde, tam, _), im in zip(s.J, R): L.panel(x, y, w, h, im, tx, borde=borde, tam=tam)
def _cumbre(w, h, clip, t, g, a, d, fo):
    """El retrato grande, en la cumbre."""
    import valkiria_video as V
    r = V.Rodaje(0); e = Escena(GLB); st = Estudio(w, h, ss=3, R=3072); L = [st.sobre_piso(st.triangulos(e, e.pose(clip, t), **LUZ_JUEGO)), r.casa, r.cuelga(.4), V.cielo(0)]; st.sin_sombra = np.concatenate([np.full(len(L[0][0]), .6)] + [np.full(len(x[0]), -1.0) for x in L[1:]])
    return st.dibujar(L, camara(giro=math.radians(g), altura=math.radians(a), distancia=d, foco=fo), fov=30, amb=V.luces(g), luces=[], centro=(0, .9, 0), radio=3.0, vineta=.2, glow=1.0)

def diseno(salida, glb=GLB):
    f = glb; L = Lamina(2400, 2052, NIVEL, TITULO, 'Brunilda, nuevo diseño, hecho desde cero'); T = Taller(); I = 'Idle_loop'
    T.pide(L, 20, 140, 1000, 1000, None, 'cumbre', I, .35, -27, 4, 5.0, (.08, .96, -.10))
    T.pide(L, 716, 838, 276, 276, None, ANTES, None, 0, -34, 14, 5.4, (0, .80, 0), borde=7, clave=30)
    x = [1040, 1493, 1946]; w = 434
    for i, (c, t, g, a, d, fo, tx) in enumerate(((I, .35, 0, 5, 5.4, (0, .93, 0), 'de frente'), (I, .35, -88, 6, 5.6, (0, .93, .02), 'de perfil'), (I, .35, 162, 9, 5.4, (0, .93, 0), 'las alas son su capa'))): T.pide(L, x[i], 140, w, 490, tx, f, c, t, g, a, d, fo)
    w2 = 662
    for i, (c, t, g, a, d, fo, tx) in enumerate((('Canto', 1.9, -16, 3, 6.4, (0, 1.16, 0), 'por dentro llevan la aurora'), ('Volar_loop', .30, 152, 14, 6.2, (0, 1.52, 0), 'por fuera, águila real'))): T.pide(L, 1040 + i*(w2 + 16), 650, w2, 490, tx, f, c, t, g, a, d, fo, clave=30, tam=26)
    w = 575; x = [20, 615, 1210, 1805]
    for i, (c, t, g, a, d, fo, tx) in enumerate((('Lista', 2.0, -45, 5, 1.1, ('Chisme', .07, .04, 0), 'Chisme, la ardilla que le lleva cuentos'), ('Lustra', 1.2, 22, 8, 2.1, (.06, .86, .20), 'lo que no sabe de su escudo'), (I, .35, -20, 5, 1.9, ('Lanza', -.10, .76, 0), 'la lanza pararrayos'), ('Muerte', 3.5, 6, 40, 1.35, (-.02, .02, 1.24), 'el único nombre sin tachar'))): T.pide(L, x[i], 1160, w, 460, tx, f, c, t, g, a, d, fo, clave=30, tam=28)
    w = 280
    for i, (c, t, g, d, fo, tx) in enumerate((('Lista', 3.8, -20, 2.5, (0, 1.14, .10), 'te examina'), ('Burla', 1.1, -18, 2.7, (.10, 1.08, .12), '«¡no digno!»'), ('Cuento', 3.25, -16, 3.0, (0, 1.12, .06), '«¿¡gallina!?»'), ('Golpe_fuerte', .40, -16, 2.6, (0, 1.14, -.12), '«¡coc!»'), ('Aturdida_loop', .6, -14, 2.9, (0, 1.18, 0), 've gallinas'), ('Celebra', 3.62, -22, 2.9, (.06, 1.02, .16), 'salió un huevo'), ('Duerme_loop', 1.0, 16, 3.5, (0, 1.0, .04), 'duerme en una pata'))): T.pide(L, 20 + i*(w + 20), 1640, w if i < 6 else 2380 - (20 + 6*(w + 20)), 392, tx, f, c, t, g, 4, d, fo, tam=26)
    T.revela(); L.pastilla(730, 850, 'antes', 28); L.guardar(salida)

# ------------------------------------------------------------------------------ lo que sale del video
def _escena(j):
    i, t, dx, w, h = j; import valkiria_video as V
    if i not in _escena.R: _escena.R[i] = V.Rodaje(i); _escena.R[i].limpio = True
    U = _escena.R[i].cuadro(round(t*30)/30); a = min(1280, int(720*w/h)); b = int(a*h/w); x = min(1280 - a, max(0, (1280 - a)//2 + dx)); return np.array(Image.fromarray(U[(720 - b)//2:(720 - b)//2 + b, x:x + a]).resize((w, h), Image.LANCZOS))
_escena.R = {}
#          escena: (segundo, corrido) del aviso y del golpe
ATAQUES = {11: ((.55, 0), (1.70, 0)), 12: ((.70, 0), (1.66, 0)), 13: ((.94, 0), (1.34, 0)), 14: ((1.40, 0), (2.10, 0)), 15: ((.85, 0), (1.95, 0)), 16: ((.76, 0), (1.62, 0)), 17: ((.60, 0), (1.26, 0)), 18: ((.78, 0), (1.06, 0)),
           19: ((1.12, 0), (1.94, 0)), 20: ((1.45, 0), (2.12, 0)), 21: ((1.45, 0), (1.90, 0)), 22: ((1.45, 0), (1.92, 0)), 23: ((1.40, 0), (2.74, 0)), 24: ((2.60, 0), (3.14, 0)), 25: ((2.12, 0), (3.10, 0)), 26: ((2.30, 0), (3.12, 0)), 27: ((2.86, 0), (3.36, 0))}
def ataques(salida, glb=None):
    """Los 16 ataques y la rabieta: a la izquierda el aviso y a la derecha el golpe."""
    import valkiria_video as V
    w, h, a = 580, 400, 66; n = len(ATAQUES); fi = (n + 1)//2; L = Lamina(2400, 140 + fi*(h + a) + 20, NIVEL, TITULO, '16 ataques y una rabieta'); J = [(i, t, dx, w, h) for i in ATAQUES for t, dx in ATAQUES[i]]
    with get_context('fork').Pool(4) as p: R = p.map(_escena, J, chunksize=2)
    for k, i in enumerate(ATAQUES):
        x, y = 20 + (k % 2)*1190, 140 + (k//2)*(h + a) + a - 12; x += 595*(k == n - 1 and n % 2)
        for q in (0, 1): L.panel(x + q*(w + 10), y, w, h, R[2*k + q], None)
        rot = Image.fromarray(V.rotulo(V.ESCENAS[i])); L.o.paste(rot, (x, y - 58), rot)
    L.guardar(salida)

#            escena  t    corrido  rótulo
ACCIONES = [(0, 3.4, 0, 'En su cumbre'), (1, 1.3, 0, 'Lustra su escudo'), (1, 3.75, 0, '¿Y ese dibujo?'), (2, 1.5, 0, 'Chisme le cuenta...'), (2, 3.3, 0, '«¿¡Gallina!?»'), (3, 1.9, 0, 'Saca la lista'), (3, 5.6, 0, 'Otro reprobado'), (4, 2.0, 0, '«¡Hojotohó!»'), (4, 4.6, 0, 'El eco contesta'), (5, 2.8, 0, 'Duerme en una pata'), (6, 1.2, 0, 'Desfila'), (7, .8, 0, 'Corre'), (8, 1.5, 0, 'Vuela'),
            ('Acecha_loop', .3, 0, 'Al acecho'), ('Retrocede_loop', .3, 0, 'Retrocede en guardia'), ('Despegar', .66, 0, 'Despega'), ('Aterrizar', .60, 0, 'Aterriza'), (9, .9, 0, '«¿Eres digno?»'), (9, 2.2, 0, 'Empieza el examen'), (10, 1.1, 0, '«¡No digno!»'), ('Golpe', .10, 0, 'Golpe'), (28, .62, 0, '«¡Coc!»'), (29, .9, 0, 'Mareada ve gallinas'), (30, 2.4, 0, 'Fanfarria'), (30, 3.4, 0, '...y un huevo'), (30, 5.4, 0, 'Nadie vio nada'), ('Se_calma', 1.0, 0, 'Se calma'), (31, 1.3, 0, 'Cae de rodillas'), (32, 1.0, 0, 'Quedaba un nombre'), (33, 2.3, 0, 'Era digna')]
def _extras(V):
    """Escenas que el video no usa, para la lámina."""
    C, E = V.C, V.E; X = {}
    for n, c in (('Acecha_loop', C(0, -40, 8, 5.4, 0, .90, 0)), ('Retrocede_loop', C(0, -40, 8, 5.4, 0, .92, -.05)), ('Despegar', C(0, -36, 5, 6.4, 0, 1.24, 0)), ('Aterrizar', C(0, -36, 6, 6.2, 0, 1.12, 0)), ('Golpe', C(0, -28, 6, 4.6, 0, 1.00, 0)), ('Se_calma', C(0, -28, 6, 4.8, 0, 1.0, 0))): V.ESCENAS.append(dict(V.E(n, n, 2.0, c, tipo=V.RI, num=None))); X[n] = len(V.ESCENAS) - 1
    return X
def acciones(salida, glb=None):
    import valkiria_video as V, valkiria_ataques as A
    X = _extras(V); n = len(ACCIONES); fi = (n + 4)//5; w, h = 456, 400; L = Lamina(2400, 140 + fi*(h + 20) + 10, NIVEL, TITULO, f'{len(A.CLIPS)} animaciones'); J = [(X.get(i, i), t, dx, 468 if k % 5 == 4 else w, h) for k, (i, t, dx, _) in enumerate(ACCIONES)]
    with get_context('fork').Pool(4) as p: R = p.map(_escena, J, chunksize=2)
    for k, ((i, t, dx, tx), im) in enumerate(zip(ACCIONES, R)): L.panel(20 + (k % 5)*473, 140 + (k//5)*(h + 20), J[k][3], h, im, tx, tam=25)
    L.guardar(salida)

def _par(j):
    w, h, g, glb = j; from estudio import Estudio, Escena, camara
    st = Estudio(w, h, ss=3, R=3072); st.sin_sombra = .6; e = np.array([math.cos(math.radians(g)), 0, -math.sin(math.radians(g))]); L = []
    for ruta, t, x, k in ((RATON, 1.0, -1.05, 1.0), (glb, .35, .75, 1.7)):          # 1,7 es la escala del águila en el juego: 2,55 bloques
        A = Escena(ruta); M = np.diag([k, k, k, 1.0]); M[:3, 3] = e*x; L.append(st.sobre_piso(st.triangulos(A, {q: M @ v for q, v in A.pose('Idle_loop', t).items()}, **LUZ_JUEGO)))
    return st.dibujar(L, camara(giro=math.radians(g), altura=math.radians(6), distancia=9.2, foco=(0, 1.42, 0)), fov=26, amb=taller(g, 38, 46), centro=(0, 1.2, 0), radio=5.0, vineta=.12)
def familia(salida, glb=GLB):
    """El águila junto al Ratón ladrón (el estilo de referencia), los dos al tamaño que tienen en el juego: de frente, tres cuartos, de lado y de espaldas."""
    L = Lamina(2400, 1688, NIVEL, TITULO, 'con el Ratón ladrón, a su tamaño del juego'); w, h = 1170, 744; V_ = ((0, 'de frente'), (-30, 'tres cuartos'), (-90, 'de lado'), (180, 'de espaldas'))
    with get_context('fork').Pool(4) as p: R = p.map(_par, [(w, h, g, glb) for g, _ in V_], chunksize=1)
    for i, ((g, tx), im) in enumerate(zip(V_, R)): L.panel(20 + (i % 2)*(w + 20), 140 + (i//2)*(h + 20), w, h, im, tx)
    L.guardar(salida)

def gif(salida, glb=None):
    """GIF: la reprueba, el trineo, la picada y el huevo de la fanfarria."""
    J = [(i, a + k/12, dx, 480, 360) for i, a, b, dx in ((10, .4, 1.5, 0), (13, .6, 2.7, 0), (14, 1.5, 2.7, 0), (30, 2.2, 4.0, 0)) for k in range(int((b - a)*12))]
    with get_context('fork').Pool(4) as p: R = p.map(_escena, J, chunksize=3)
    ims = [Image.fromarray(c).convert('P', palette=Image.ADAPTIVE, colors=250, dither=Image.Dither.NONE) for c in R]; ims[0].save(salida, save_all=True, append_images=ims[1:], duration=83, loop=0, optimize=True); print(salida, len(ims))

if __name__ == '__main__':
    a = sys.argv[1:]; que = a[0] if a else 'diseno'; out = a[1] if len(a) > 1 else f'/tmp/valkiria_{que}.' + ('gif' if que == 'gif' else 'jpg'); globals()[que](out, a[2] if len(a) > 2 else GLB)
