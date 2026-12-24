"""Láminas del Pulpo vanidoso: el diseño (con el viejo de «antes», detalles y caras), sus 16 ataques, sus acciones, la comparación con el
Ratón ladrón y el GIF. Las de ataques y acciones se sacan de las escenas del video, con el teatro y los muñecos de práctica.

Uso: python3 herramientas/pulpo_lamina.py diseno|ataques|acciones|raton|gif <salida>          (PULPO = el .glb)
"""
import math, os, sys, tempfile
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lamina_personaje import *
from multiprocessing import get_context
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); GLB = os.environ.get('PULPO', os.path.join(RAIZ, 'arte3d/pruebas/pulpo/Pulpo_vanidoso.glb')); os.environ['PULPO'] = GLB; ANTES = os.path.join(RAIZ, 'arte3d/monstruos/pulpo/modelo.glb'); RATON = os.path.join(RAIZ, 'arte3d/pruebas/raton/Raton_Ladron.glb')
NIVEL, TITULO = 'Nv 17', 'PULPO VANIDOSO'

def posar():
    """Modelo con las caras de la lámina como clips de un instante."""
    import pulpo, pulpo_clips as A
    from pulpo_clips import q_, mu, ESP_Q
    al = lambda a: dict(mira=(10, 8), brazos=((40 + a, 20), (20 + a, 12)), corta=.5)
    P = dict(retrato=dict(cab=(-4, -2, 4), mira=(6, -2), parp=(.30, .22), cejas=((.020, -8), (.040, -12)), boca=3, respira=.6, camaron=al(30)),
             espejo=dict(cab=(-3, 22, 5), mira=(26, 2), parp=(.34, .34), cejas=((.024, -10), (.024, -10)), beso=.0, boca=4, camaron=al(20)),
             beso=dict(cab=(-6, 4, 6), mira=(4, 0), parp=(.36, .95), beso=1.0, cejas=((.034, -14), (.004, 4)), camaron=al(20)),
             furia=dict(cab=(-3, 0, 0), tono=dict(R=1.0), ceno=(26, 26), parp=(.06, .06), pup=.6, cejas=((-.014, 26), (-.014, 26)), boca=26, lengua=.8, bigote=(-12, 0), camaron=al(110)),
             horror=dict(cab=(-8, 0, 0), tono=dict(P=1.0), abre=1.12, parp=(-.16, -.16), pup=.45, cejas=((.060, -20), (.060, -20)), boca=34, bigote=(14, 6), camaron=al(120)),
             oro=dict(cab=(-10, 4, 5), tono=dict(G=1.0), parp=(.62, .62), cejas=((.040, -14), (.040, -14)), boca=12, bigote=(8, 0), camaron=al(90)),
             pepinos=dict(cab=(8, -4, -8), pepinos=1.0, parp=(1, 1), cejas=((.012, -8),)*2, boca=6, camaron=dict(mira=(0, -30), ladea=8, inclina=16, brazos=((4, 6), (4, 6)))),
             pelado=dict(cab=(-3, -14, 0), mira=(-22, 2), pup=.6, parp=(.04, .04), cejas=((.050, -16), (.050, -16)), boca=8, peluca=mu((0, -6, 0), (0, 0, 0)), bigote=(8, 0)))
    H = [(n, .1, lambda t, k=k: q_(**k)) for n, k in P.items()]; m = pulpo.construir(False) if 'con_clips' in pulpo.construir.__code__.co_varnames else pulpo.construir(); m.clips = []; A.animar(m, None, H); f = os.path.join(tempfile.gettempdir(), 'pulpo_lamina.glb'); m.escribir(f); return f

class Taller:
    """Saca las fotos de la lámina de a varias a la vez: pide(...) las anota y revela() las devuelve en orden."""
    F = {}
    def __init__(s): s.J = []
    def pide(s, L, x, y, w, h, tx, ruta, clip, t, g, a, d, fo, borde=0, tam=30, **k): s.J.append((L, x, y, w, h, tx, borde, tam, (ruta, w, h, clip, t, g, a, d, fo, k)))
    @staticmethod
    def _una(j):
        ruta, w, h, clip, t, g, a, d, fo, k = j; k = dict(k); ra = k.pop('radio', 2.6); viejo = ruta == ANTES
        if ruta not in Taller.F: Taller.F[ruta] = Foto(ruta, dict(ganancia=1.0, emision=.22), radio=3.0) if viejo else Foto(ruta, radio=ra)
        return Taller.F[ruta](w, h, clip, t, g, a, d, fo, **dict(dict(centro=(0, .9, k.pop('cz', 0)), clave=36), **k))
    def revela(s):
        with get_context('fork').Pool(4) as p: R = p.map(Taller._una, [j[-1] for j in s.J], chunksize=1)
        for (L, x, y, w, h, tx, borde, tam, _), im in zip(s.J, R): L.panel(x, y, w, h, im, tx, borde=borde, tam=tam)

def diseno(salida, glb=None):
    f = glb or posar(); L = Lamina(2400, 2052, NIVEL, TITULO, 'nuevo diseño, hecho desde cero'); T = Taller(); c = 'retrato'
    T.pide(L, 20, 140, 1000, 1000, None, f, c, 0, -20, 6, 7.5, (.14, 1.30, 0))
    T.pide(L, 716, 838, 276, 276, None, ANTES, None, 0, -34, 14, 7.6, (0, .72, 0), borde=7, clave=30)
    x = [1040, 1493, 1946]; w = 434
    for i, (g, a, d, fo, tx) in enumerate(((0, 5, 8.0, (.0, 1.36, 0), 'de frente'), (-84, 5, 8.0, (0, 1.36, .15), 'de perfil'), (172, 10, 8.0, (0, 1.32, 0), 'de espaldas'))): T.pide(L, x[i], 140, w, 490, tx, f, c, 0, g, a, d, fo)
    for i, (p, g, a, d, fo, tx) in enumerate((('espejo', 20, 8, 2.1, (-.14, 2.52, -.06), 'un velero en la peluca'), ('espejo', -4, 4, 2.0, (.93, 1.66, .62), 'su espejo: siempre se ve lindo'), (c, -30, 4, 2.0, (-.86, 1.42, .28), 'abanico de navajas y pez perfume'))): T.pide(L, x[i], 650, w, 490, tx, f, p, 0, g, a, d, fo, clave=30, tam=26)
    w = 575; x = [20, 615, 1210, 1805]
    for i, (p, g, a, d, fo, tx) in enumerate((('espejo', -8, 5, 1.15, (-.16, 2.62, -.08), 'el camarón, su peluquero'), (c, -10, -9, 1.35, (.05, 1.00, .42), 'camafeo con su propio perfil'), (c, -24, 20, 2.3, (.10, .30, .85), 'tobilleras de encaje y perlas'), ('pelado', -14, 10, 2.2, (0, 1.74, .1), 'su secreto: tres pelos y un percebe'))): T.pide(L, x[i], 1160, w, 460, tx, f, p, 0, g, a, d, fo, clave=30, tam=30)
    w = 280
    for i, (n, tx) in enumerate((('espejo', '¡qué lindo soy!'), ('beso', 'beso'), ('furia', '¡furioso!'), ('horror', '¡horror!'), ('oro', 'aplaudido'), ('pepinos', 'dormido'), ('pelado', '¿alguien vio?'))): T.pide(L, 20 + i*(w + 20), 1640, w if i < 6 else 2380 - (20 + 6*(w + 20)), 392, tx, f, n, .05, -12, 4, 4.3, (.0, 1.72, .15), tam=26)
    T.revela(); L.pastilla(730, 850, 'antes', 28); L.guardar(salida)

# ------------------------------------------------------------------------------ lo que sale del video
def _escena(j):
    i, t, dx, w, h = j; import pulpo_video as V
    if i not in _escena.R: _escena.R[i] = V.Rodaje(i); _escena.R[i].limpio = True
    U = _escena.R[i].cuadro(round(t*30)/30); a = min(1280, int(720*w/h)); b = int(a*h/w); x = min(1280 - a, max(0, (1280 - a)//2 + dx)); return np.array(Image.fromarray(U[(720 - b)//2:(720 - b)//2 + b, x:x + a]).resize((w, h), Image.LANCZOS))
_escena.R = {}
#          escena: (segundo, corrido) del aviso y del golpe
ATAQUES = {8: ((.30, 30), (1.38, 60)), 9: ((.62, 30), (2.29, 60)), 10: ((.52, 0), (1.02, 0)), 11: ((.86, 30), (1.24, 60)), 12: ((1.75, 60), (3.10, 60)), 13: ((.92, 20), (1.36, 40)), 14: ((.52, 20), (.84, 50)), 15: ((.48, 20), (.82, 40)), 16: ((1.05, 0), (3.06, 0)),
           17: ((.80, 40), (2.36, 50)), 18: ((1.10, 40), (2.10, 40)), 19: ((.96, 60), (1.68, 60)), 20: ((1.45, 40), (3.12, 60)), 21: ((1.20, 40), (2.24, 60)), 22: ((2.10, 30), (2.96, 40)), 23: ((1.50, 40), (2.95, 40)), 24: ((.85, 20), (2.20, 60))}
def ataques(salida, glb=None):
    """Los 16 ataques y el berrinche: a la izquierda el aviso y a la derecha el golpe."""
    import pulpo_video as V
    w, h, a = 580, 400, 66; n = len(ATAQUES); fi = (n + 1)//2; L = Lamina(2400, 140 + fi*(h + a) + 20, NIVEL, TITULO, 'sus 16 ataques y el berrinche: el aviso y el golpe'); J = [(i, t, dx, w, h) for i in ATAQUES for t, dx in ATAQUES[i]]
    with get_context('fork').Pool(4) as p: R = p.map(_escena, J, chunksize=2)
    orden = [i for i in ATAQUES if i != 16] + [16]; ix = list(ATAQUES)
    for k, i in enumerate(orden):
        x, y = 20 + (k % 2)*1190, 140 + (k//2)*(h + a) + a - 12; x += 595*(k == n - 1 and n % 2)
        for q in (0, 1): L.panel(x + q*(w + 10), y, w, h, R[2*ix.index(i) + q], None)
        rot = Image.fromarray(V.rotulo(V.ESCENAS[i])); L.o.paste(rot, (x, y - 58), rot)
    L.guardar(salida)

#            escena  t    corrido  rótulo
ACCIONES = [(0, 1.0, 0, 'Se admira sin parar'), (1, .75, 0, '¡Un brillo en la nariz!'), (1, 2.1, 0, 'El camarón lo empolva'), (2, 1.0, 0, 'Se prueba el rojo: no'), (2, 2.3, 0, 'Blanco: ¡horror!'), (2, 3.7, 0, 'Oro: ¡obvio!'), (3, 2.12, 30, '¡Achís!'), (3, 2.95, 30, '¿Alguien vio?'), (6, 1.0, 0, 'Duerme con pepinos'), (4, .62, 0, 'Pasarela'), (5, .55, 0, 'Corre sin soltar la peluca'), ('Retrocede_loop', .3, 0, 'Retrocede sin mirar'),
            (7, .62, 0, 'Te ve por el espejo'), (7, 2.3, 0, 'En guardia, con pose'), ('Golpe', .06, 0, '«¡En la cara no!»'), (25, .85, 0, 'La peluca le tapa los ojos'), ('Aturdido_loop', .5, 0, 'Ve estrellas de mar'), (26, 1.0, 0, 'Si gana, se vuelve de oro'), (27, .75, 0, 'Muere... (primera vez)'), (27, 2.8, 0, '«...una cosa más»'), (27, 5.6, 0, 'El último beso es para él'), (27, 8.15, 0, 'El camarón le tapa la pelada'), (16, 3.05, 40, 'Berrinche por la peluca'), (22, 1.9, 0, 'Firma el piso'), (24, 1.1, 0, 'Canta y le tiran rosas')]
def _extras(V):
    """Escenas que el video no usa, para la lámina."""
    C, E = V.C, V.E; X = {}
    for n, c in (('Retrocede_loop', C(0, -30, 6, 7.8, 0, 1.36, 0)), ('Golpe', C(0, -24, 5, 7.0, 0, 1.42, .1)), ('Aturdido_loop', C(0, -22, 5, 7.4, 0, 1.45, 0))): V.ESCENAS.append(dict(V.E(n, n, 2.0, c, tipo=None), corte=True, num=None)); X[n] = len(V.ESCENAS) - 1
    return X
def acciones(salida, glb=None):
    import pulpo_video as V, pulpo_ataques as A
    X = _extras(V); n = len(ACCIONES); fi = (n + 4)//5; w, h = 456, 400; L = Lamina(2400, 140 + fi*(h + 20) + 10, NIVEL, TITULO, f'así se mueve ({len(A.TODOS)} animaciones)'); J = [(X.get(i, i), t, dx, 468 if k % 5 == 4 else w, h) for k, (i, t, dx, _) in enumerate(ACCIONES)]
    with get_context('fork').Pool(4) as p: R = p.map(_escena, J, chunksize=2)
    for k, ((i, t, dx, tx), im) in enumerate(zip(ACCIONES, R)): L.panel(20 + (k % 5)*473, 140 + (k//5)*(h + 20), J[k][3], h, im, tx, tam=25)
    L.guardar(salida)

def _par(j):
    w, h, g, glb = j; from estudio import Estudio, Escena, camara
    A, R = Escena(glb), Escena(RATON); st = Estudio(w, h, ss=3, R=3072); st.sin_sombra = .6; e = np.array([math.cos(math.radians(g)), 0, -math.sin(math.radians(g))]); M1 = np.eye(4); M1[:3, 3] = -e*.62; M2 = np.eye(4); M2[:3, 3] = e*1.50
    Ta = st.sobre_piso(st.triangulos(A, {k: M1 @ v for k, v in A.pose('Idle_loop', 1.0).items()}, **LUZ_JUEGO)); Tb = st.sobre_piso(st.triangulos(R, {k: M2 @ v for k, v in R.pose('Idle_loop', 1.0).items()}, **LUZ_JUEGO))
    return st.dibujar([Ta, Tb], camara(giro=math.radians(g), altura=math.radians(6), distancia=7.9, foco=(0, 1.36, 0)), fov=26, amb=taller(g, 38, 46), centro=(0, .9, 0), radio=3.8, vineta=.12)
def raton(salida, glb):
    """El Pulpo junto al Ratón ladrón (el estilo de referencia), de frente, tres cuartos, de lado y de espaldas."""
    L = Lamina(2400, 1688, NIVEL, TITULO, 'junto al Ratón ladrón, el mismo estilo'); w, h = 1170, 744; V_ = ((0, 'de frente'), (-30, 'tres cuartos'), (-90, 'de lado'), (180, 'de espaldas'))
    with get_context('fork').Pool(4) as p: R = p.map(_par, [(w, h, g, glb) for g, _ in V_], chunksize=1)
    for i, ((g, tx), im) in enumerate(zip(V_, R)): L.panel(20 + (i % 2)*(w + 20), 140 + (i//2)*(h + 20), w, h, im, tx)
    L.guardar(salida)

def gif(salida, glb=None):
    """GIF: se admira, da las ocho cachetadas, se come al rival con la falda y encierra a otro en el salón de espejos."""
    J = [(i, a + k/12, dx, 480, 360) for i, a, b, dx in ((0, .2, 1.8, 0), (9, .3, 2.9, 40), (13, .35, 3.3, 20), (18, .4, 3.0, 40)) for k in range(int((b - a)*12))]
    with get_context('fork').Pool(4) as p: R = p.map(_escena, J, chunksize=3)
    ims = [Image.fromarray(c).convert('P', palette=Image.ADAPTIVE, colors=128) for c in R]; ims[0].save(salida, save_all=True, append_images=ims[1:], duration=83, loop=0, optimize=True); print(salida, len(ims))

if __name__ == '__main__':
    a = sys.argv[1:]; que = a[0] if a else 'diseno'; out = a[1] if len(a) > 1 else f'/tmp/pulpo_{que}.' + ('gif' if que == 'gif' else 'jpg'); globals()[que](out, a[2] if len(a) > 2 else (None if que == 'diseno' else GLB))
