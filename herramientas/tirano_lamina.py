"""Láminas del Cocodrilo tirano: el diseño (con detalles y expresiones), sus acciones, la comparación con el Ratón ladrón y el GIF.

Uso: python3 herramientas/tirano_lamina.py diseno|acciones|ataques|raton|gif|gif_ataques [salida] [cocodrilo.glb]
"""
import math, os, sys, tempfile
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lamina_personaje import *
from multiprocessing import get_context
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); GLB = os.path.join(RAIZ, 'arte3d/pruebas/cocodrilo/Cocodrilo_tirano.glb'); ANTES = os.path.join(RAIZ, 'arte3d/monstruos/cocodrilo/modelo.glb')
RATON = os.path.join(RAIZ, 'arte3d/pruebas/raton/Raton_Ladron.glb')
NIVEL, TITULO = 'Nv 19', 'COCODRILO TIRANO'

def posar():
    """Modelo con las caras de la lámina como clips de un instante."""
    import tirano, tirano_clips as A
    from tirano_clips import q_, paje, mano, palma, toma, PUNO, PANZA_I
    P = dict(retrato=dict(cab=(-5, -4, 0), mira=(4, -8), boca=3, cejas=((.004, 8), (.018, -2)), respira=.6, papada=.1),
             orgullo=dict(cab=(-7, 4, 5), pecho=(-9, 4, 0), feliz=(.92, .92), boca=11, cejas=((.014, -6), (.014, -6)), papada=.4),
             sospecha=dict(cab=(6, -16, -8), mira=(24, 4), parp=(.50, .36), ceno=(12, 6), cejas=((-.008, 16), (.022, -10)), boca=2),
             furia=dict(cab=(-7, 0, 0), ceno=(28, 28), parp=(.10, .10), pup=.55, cejas=((-.016, 28), (-.016, 28)), boca=22, lengua=.3, papada=.5, pecho=(0, 4, 0)),
             risa=dict(cab=(-15, 6, 4), feliz=(.95, .95), boca=23, cejas=((.018, -10),)*2, papada=.8, lengua=.5),
             susto=dict(cab=(-12, 0, 0), abre=1.14, parp=(-.18, -.18), pup=.45, cejas=((.030, -16), (.030, -16)), boca=19, coronap=(0, .13, 0), coronag=(-8, 0, 14)),
             nocaut=dict(cab=(0, -4, -12), parp=(-.02, -.02), equis=1.0, ceno=(0, 0), boca=11, lengua=2.4, cejas=((.012, -14), (.004, 6)), coronag=(16, 0, 14), coronap=(-.02, -.03, .06)),
             sapos=dict(cab=(-5, -4, 0), pajes=dict(A=paje(mira=(30, 4), boca=6, ladea=4), B=paje(mira=(34, 2), ladea=-4, temblor=.4))),
             diente=dict(cab=(-6, -26, 0), boca=16, mira=(20, 0), feliz=(.3, .3)))
    H = [(n, .1, lambda t, k=k: q_(**k)) for n, k in P.items()]
    m = tirano.construir(False); m.clips = []; A.animar(m, None, H); f = os.path.join(tempfile.gettempdir(), 'tirano_lamina.glb'); m.escribir(f); return f

class Taller:
    """Saca las fotos de la lámina de a varias a la vez: pide(...) las anota y revela() las devuelve en orden."""
    F = {}
    def __init__(s): s.J = []
    def pide(s, L, x, y, w, h, tx, ruta, clip, t, g, a, d, fo, borde=0, tam=30, **k): s.J.append((L, x, y, w, h, tx, borde, tam, (ruta, w, h, clip, t, g, a, d, fo, k)))
    @staticmethod
    def _una(j):
        ruta, w, h, clip, t, g, a, d, fo, k = j; k = dict(k); ra = k.pop('radio', 2.8); viejo = ruta == ANTES
        if ruta not in Taller.F: Taller.F[ruta] = Foto(ruta, dict(ganancia=1.0, emision=.22), radio=3.0) if viejo else Foto(ruta, radio=ra)
        q = dict(centro=(0, .9, k.pop('cz', -.3)), **k); F = Taller.F[ruta]
        if clip not in ('Burbuja', 'Corona_pesada'): return F(w, h, clip, t, g, a, d, fo, **q)
        from tirano_efectos import VELOS          # lo transparente se mezcla: una foto sin la burbuja y otra con ella
        x, y = (F(w, h, clip, t, g, a, d, fo, sin=v, **q).astype(float) for v in (tuple(VELOS), ())); return (x*.66 + y*.34 + .5).astype(np.uint8)
    def revela(s):
        with get_context('fork').Pool(4) as p: R = p.map(Taller._una, [j[-1] for j in s.J], chunksize=1)
        for (L, x, y, w, h, tx, borde, tam, _), im in zip(s.J, R): L.panel(x, y, w, h, im, tx, borde=borde, tam=tam)

def diseno(salida, glb=None):
    f = glb or posar(); L = Lamina(2400, 2052, NIVEL, TITULO, 'nuevo diseño, hecho desde cero'); T = Taller(); c = 'retrato'
    T.pide(L, 20, 140, 1000, 1000, None, f, c, 0, -27, 6, 6.6, (.10, 1.17, 0))
    T.pide(L, 716, 838, 276, 276, None, ANTES, None, 0, -34, 14, 7.4, (.10, .55, 0), borde=7, clave=30)
    x = [1040, 1493, 1946]; w = 434
    for i, (g, a, d, fo, tx) in enumerate(((22, 5, 6.7, (.0, 1.18, 0), 'de frente'), (-90, 5, 8.2, (0, 1.05, -.62), 'de perfil, con su corte'), (158, 14, 7.6, (0, 1.0, -.55), 'la capa de lirios gigantes'))): T.pide(L, x[i], 140, w, 490, tx, f, c, 0, g, a, d, fo)
    for i, (p, g, a, d, fo, tx) in enumerate(((c, -20, 12, 2.0, (0, 2.12, .05), 'corona de lata con chapitas'), ('sapos', 78, 8, 3.1, (.05, .42, -1.72), 'los sapos que le llevan la cola'), (c, -4, 6, 2.5, (.84, 1.62, .42), 'un remo mordido de cetro'))): T.pide(L, x[i], 650, w, 490, tx, f, p, 0, g, a, d, fo, clave=30)
    w = 575; x = [20, 615, 1210, 1805]
    for i, (p, g, a, d, fo, tx) in enumerate(((c, -8, 1, 2.0, (.04, 1.13, .30), 'medalla de tapita y piel de totora'), (c, -46, 6, 1.75, (-.44, .90, .36), 'trofeos: un collar de gato y uno de perro'), (c, 6, 6, 1.35, (.86, 1.26, .46), 'luciérnagas presas de farol'), ('diente', 34, 4, 2.1, (.08, 1.56, .60), 'un diente de oro y un anzuelo'))): T.pide(L, x[i], 1160, w, 460, tx, f, p, 0, g, a, d, fo, clave=30)
    w = 376
    for i, (n, tx) in enumerate((('orgullo', 'orgulloso'), ('sospecha', 'sospecha de ti'), ('furia', '¡furioso!'), ('risa', '«¡jo, jo, jo!»'), ('susto', '¡susto!'), ('nocaut', 'fuera de combate'))): T.pide(L, 20 + i*(w + 21), 1640, w if i < 5 else 2380 - (20 + 5*(w + 21)), 392, tx, f, n, .05, -15, 3, 3.9, (.02, 1.66, .15), tam=28)
    T.revela(); L.pastilla(730, 850, 'antes', 28); L.guardar(salida)

#          clip              t    giro alt dist  foco                 rótulo
ACCIONES = [('Idle_loop', 2.0, -24, 5, 6.6, (0, 1.16, 0), 'Pasa revista sin bajar la nariz'), ('Corona', 1.55, -18, 4, 4.8, (0, 1.58, .1), 'Se endereza la corona...'), ('Corona', 2.75, -24, 4, 4.8, (0, 1.58, .1), '...y luce el diente de oro'), ('Trono', .55, -30, 5, 6.4, (-.08, 1.12, .1), 'Chasquea los dedos: «¡trono!»'), ('Trono', 2.7, -16, 5, 5.6, (0, .90, .15), 'El sapo gordo es el trono'),
            ('Se_les_cae', 2.1, 70, 9, 6.6, (.15, 1.02, -.78), 'Se les cae la cola. Silencio'), ('Dentista', 2.45, -28, 5, 4.8, (0, 1.34, .45), 'Un sapo le lustra los colmillos'), ('Dentista', 4.5, -18, 4, 4.5, (0, 1.38, .45), '¡Se le está cerrando la boca!'), ('Duerme_loop', 1.15, -30, 6, 6.2, (0, 1.36, .1), 'Duerme parado, con burbuja'),
            ('Caminar_loop', .30, -66, 6, 7.8, (0, 1.04, -.45), 'Pasea a su corte'), ('Correr_loop', .30, -76, 7, 8.8, (0, 1.04, -.30), 'Carga (los sapos se agarran)'), ('Te_vio', 1.25, -10, 3, 6.4, (-.05, 1.16, .1), '«¡Tú!» (y suena la fanfarria)'), ('Remazo', .82, -52, 8, 9.2, (0, 1.05, .75), 'Remazo con salto'), ('Mordida', .95, -60, 6, 8.0, (0, 1.05, .95), 'Mordida triple'),
            ('Coletazo', .85, -20, 16, 11.2, (0, .80, .1), 'Coletazo de barro'), ('Tunda', 1.57, -40, 10, 10.4, (0, 1.05, .6), 'Tunda real'), ('Sapazo', 1.90, -40, 9, 9.4, (-.35, 1.0, .3), 'Sapazo de golf'), ('Giro_muerte', 1.52, -42, 10, 9.8, (-.15, 1.0, .75), 'Giro de la muerte'), ('Panzazo', 1.86, -47, 6, 11.6, (0, 1.75, 1.2), 'Panzazo desde el sapo'),
            ('Ira', 2.10, -44, 7, 10.6, (0, 1.20, 1.2), 'Rabieta real'), ('Fauces', 2.03, -56, 11, 11.8, (0, 1.10, 1.5), 'Fauces de barro'), ('Luciernagas', 1.50, -26, 5, 9.6, (0, 1.62, .2), 'La corte de luz'), ('Burbuja', 2.95, -52, 7, 11.6, (0, 1.20, 1.35), 'Burbuja calabozo'), ('Marea', 2.35, 54, 10, 11.8, (0, .98, 1.5), 'Marea real'),
            ('Lluvia_sapos', 3.50, -18, 5, 7.6, (0, 1.55, .1), 'Lluvia de sapos (uno le toca a él)'), ('Corona_pesada', 2.24, -52, 11, 12.0, (0, 1.05, 1.4), 'Corona pesada'), ('Golpe_fuerte', .85, -14, 4, 5.2, (0, 1.44, .1), 'La corona le tapa los ojos'), ('Aturdido_loop', .45, -18, 6, 6.8, (0, 1.24, 0), 'Ve estrellitas'), ('Celebra', 2.30, -10, 4, 5.0, (-.16, 1.38, .2), 'Te ganó: pulgar abajo'), ('Derrotado_loop', .52, -22, 9, 7.0, (0, 1.06, .25), '¡Viva el nuevo rey!')]
def acciones(salida, glb):
    import tirano_ataques; N = len(tirano_ataques.CLIPS); n = len(ACCIONES); filas = (n + 4)//5; L = Lamina(2400, 140 + filas*477 + 20, NIVEL, TITULO, f'así se mueve ({N} animaciones)'); T = Taller()
    for i, (c, t, g, a, d, fo, tx) in enumerate(ACCIONES): T.pide(L, 20 + (i % 5)*473, 140 + (i//5)*477, 468 if i % 5 == 4 else 456, 457, tx, glb, c, t, g, a, d, fo, tam=27, clave=30 if g > 0 else 38, radio=4.0, cz=.9 if c in tirano_ataques.GOLPES or c == 'Ira' else -.3)
    T.revela(); L.guardar(salida)

#          escena: (segundo, corrido) del aviso y del golpe
ATAQUES = {1: ((.50, 0), (.82, 90)), 2: ((.82, 0), (1.0, 60)), 3: ((.42, 0), (.90, 0)), 4: ((1.58, 40), (1.93, 80)), 5: ((1.60, 110), (2.16, 60)), 6: ((.56, 40), (1.50, 40)), 7: ((1.72, 40), (2.20, 40)), 8: ((1.45, 0), (2.20, 90)), 9: ((1.90, 50), (2.20, 90)), 10: ((1.45, 0), (2.60, 60)), 11: ((1.45, 60), (3.00, 70)), 12: ((1.30, -40), (2.40, -60)), 13: ((2.02, 70), (3.60, 0)), 14: ((1.60, 80), (2.24, 90))}
def _escena(j):
    i, t, dx, w, h = j; import tirano_ataques_video as V
    if i not in _escena.R: _escena.R[i] = V.Rodaje(i); _escena.R[i].limpio = True
    U = _escena.R[i].cuadro(round(t*30)/30); a = int(720*w/h); x = min(1280 - a, max(0, (1280 - a)//2 + dx)); return np.array(Image.fromarray(U[:, x:x + a]).resize((w, h), Image.LANCZOS))
_escena.R = {}
def ataques(salida, glb=None):
    """Los 14 ataques: a la izquierda el aviso y a la derecha el golpe, con los muñecos de práctica."""
    import tirano_ataques_video as V
    w, h, a = 580, 400, 66; L = Lamina(2400, 140 + 7*(h + a) + 20, NIVEL, TITULO, 'sus 14 ataques: el aviso y el golpe'); J = [(i, t, dx, w, h) for i in ATAQUES for t, dx in ATAQUES[i]]
    with get_context('fork').Pool(4) as p: R = p.map(_escena, J, chunksize=2)
    for k, i in enumerate(ATAQUES):
        x, y = 20 + (k % 2)*1190, 140 + (k//2)*(h + a) + a - 12
        for q in (0, 1): L.panel(x + q*(w + 10), y, w, h, R[2*k + q], None)
        rot = Image.fromarray(V.rotulo(V.ESCENAS[i])); L.o.paste(rot, (x, y - 58), rot)
    L.guardar(salida)

def _par(j):
    w, h, g, glb = j; from estudio import Estudio, Escena, camara
    A, R = Escena(glb), Escena(RATON); st = Estudio(w, h, ss=3, R=3072); st.sin_sombra = .6; e = np.array([math.cos(math.radians(g)), 0, -math.sin(math.radians(g))]); M1 = np.eye(4); M1[:3, 3] = -e*.62; M2 = np.eye(4); M2[:3, 3] = e*1.42
    Ta = st.sobre_piso(st.triangulos(A, {k: M1 @ v for k, v in A.pose('Idle_loop', 1.0).items()}, **LUZ_JUEGO)); Tb = st.sobre_piso(st.triangulos(R, {k: M2 @ v for k, v in R.pose('Idle_loop', 1.0).items()}, **LUZ_JUEGO))
    return st.dibujar([Ta, Tb], camara(giro=math.radians(g), altura=math.radians(6), distancia=7.5, foco=(0, 1.08, 0)), fov=26, amb=taller(g, 38, 46), centro=(0, .9, 0), radio=3.8, vineta=.12)
def raton(salida, glb):
    """El tirano junto al Ratón ladrón (el estilo de referencia), de frente, tres cuartos, de lado y de espaldas."""
    L = Lamina(2400, 1688, NIVEL, TITULO, 'junto al Ratón ladrón, el mismo estilo'); w, h = 1170, 744; V_ = ((0, 'de frente'), (-36, 'tres cuartos'), (-90, 'de lado'), (180, 'de espaldas'))
    with get_context('fork').Pool(4) as p: R = p.map(_par, [(w, h, g, glb) for g, _ in V_], chunksize=1)
    for i, ((g, tx), im) in enumerate(zip(V_, R)): L.panel(20 + (i % 2)*(w + 20), 140 + (i//2)*(h + 20), w, h, im, tx)
    L.guardar(salida)

def _gif(j): return Taller._una(j)
def gif(salida, glb):
    """GIF: quieto (pasa revista) y el ataque grande, las fauces de barro."""
    J = [(glb, 480, 480, 'Idle_loop', k/12, -26, 6, 6.8, (0, 1.16, 0), dict(radio=4.0)) for k in range(int(5.6*12))]
    for k in range(int(4.0*12)): t = k/12; u = min(1, max(0, (t - .5)/.7)); v = 1 - min(1, max(0, (t - 3.1)/.6)); q = u*u*(3 - 2*u)*v*v*(3 - 2*v); J.append((glb, 480, 480, 'Fauces', t, -30 - 26*q, 6 + 9*q, 6.8 + 2.8*q, (0, 1.16 - .22*q, 1.35*q), dict(radio=4.0, cz=.2)))
    with get_context('fork').Pool(4) as p: cuadros = p.map(_gif, J, chunksize=2)
    ims = [Image.fromarray(c).convert('P', palette=Image.ADAPTIVE, colors=200) for c in cuadros]; ims[0].save(salida, save_all=True, append_images=ims[1:], duration=83, loop=0, optimize=True); print(salida, len(ims))

def gif_ataques(salida, glb=None):
    """GIF de tres ataques nuevos seguidos: golf con el sapo, el panzazo y la corona pesada."""
    J = [(i, a + k/12, dx, 480, 360) for i, a, b, dx in ((5, 1.30, 3.0, 30), (7, .75, 3.0, 40), (14, .55, 3.75, 60)) for k in range(int((b - a)*12))]
    with get_context('fork').Pool(4) as p: R = p.map(_escena, J, chunksize=3)
    ims = [Image.fromarray(c).convert('P', palette=Image.ADAPTIVE, colors=160) for c in R]; ims[0].save(salida, save_all=True, append_images=ims[1:], duration=83, loop=0, optimize=True); print(salida, len(ims))

if __name__ == '__main__':
    a = sys.argv[1:]; que = a[0] if a else 'diseno'; out = a[1] if len(a) > 1 else None; g = a[2] if len(a) > 2 else GLB
    if que == 'acciones': acciones(out or os.path.join(RAIZ, 'referencias/monstruos/cocodrilo_tirano_acciones.jpg'), g)
    elif que == 'ataques': ataques(out or os.path.join(RAIZ, 'referencias/monstruos/cocodrilo_tirano_ataques.jpg'))
    elif que == 'gif_ataques': gif_ataques(out or '/tmp/cocodrilo_ataques.gif')
    elif que == 'raton': raton(out or os.path.join(RAIZ, 'referencias/monstruos/cocodrilo_junto_al_raton.jpg'), g)
    elif que == 'gif': gif(out or '/tmp/cocodrilo.gif', g)
    else: diseno(out or os.path.join(RAIZ, 'referencias/monstruos/cocodrilo_tirano.jpg'), a[2] if len(a) > 2 else None)
