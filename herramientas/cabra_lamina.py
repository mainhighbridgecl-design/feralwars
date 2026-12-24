"""Láminas de la Cabra montañista: el diseño (con detalles y expresiones), sus acciones, la comparación con el Ratón ladrón y el GIF.

Uso: python3 herramientas/cabra_lamina.py diseno|acciones|raton|gif [salida] [cabra.glb]
"""
import math, os, sys, tempfile
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lamina_personaje import *
from prismas import giro, ry
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); GLB = os.path.join(RAIZ, 'arte3d/pruebas/cabra/Cabra_montanista.glb'); ANTES = os.path.join(RAIZ, 'arte3d/monstruos/cabra_montes/modelo.glb')
RATON = os.path.join(RAIZ, 'arte3d/pruebas/raton/Raton_Ladron.glb')
NIVEL, TITULO = 'Nv 17', 'CABRA MONTAÑISTA'

def posar():
    """Modelo con las caras de la lámina como clips de un instante."""
    import cabra, cabra_clips as A
    from cabra_actor import con, lugar, mano
    q = A.QUIETA; H = [('Idle_loop', A.T_IDLE, A.p_idle)]
    pk = dict(asoma=1.0, mira=(-30, 4))
    P = dict(retrato=dict(cab=(0, -10, 6), mira=(8, 2), ceno=(6, 6), parp=(.02, .10), cejas=((.006, 4), (-.002, 12)), boca=6, bajo=(.06, .16), pika=dict(asoma=1.0, mira=(-36, 6), ladea=6), orejas=((10, 4), (8, 6))),
             contenta=dict(cab=(-8, 4, 8), feliz=(1, 1), boca=22, cejas=((.012, -8), (.012, -8)), orejas=((16, 0), (16, 0)), pika=dict(asoma=1.0, saluda=1.0, mira=(-30, 4))),
             sospecha=dict(cab=(4, -14, -14), mira=(18, 2), parp=(.46, .52), ceno=(10, 10), bajo=(.6, .6), cejas=((-.006, 10), (.012, -4)), boca=2, orejas=((-6, 12), (6, 4)), pika=dict(asoma=.8, mira=(10, 0), ladea=-14)),
             enojada=dict(cab=(10, 0, 0), ceno=(28, 28), parp=(.16, .16), cejas=((-.012, 28), (-.012, 28)), boca=16, bajo=(.3, .3), orejas=((-14, 24), (-14, 24)), pika=dict(asoma=.3)),
             cumbre=dict(cab=(-14, -4, 0), boca=34, feliz=(.5, .5), cejas=((.012, -8),)*2, manos=dict(D=mano((.080, .640, .270), 'pecho', None, codo=(1, -.2, -.3)), I=mano((-.080, .640, .270), 'pecho', None, codo=(1, -.2, -.3))), orejas=((14, 0), (14, 0)), pika=dict(asoma=1.0, saluda=1.0, mira=(-30, 6))),
             susto=dict(cab=(-6, 0, 0), abre=1.12, parp=(-.25, -.25), pup=.52, cejas=((.026, -14), (.026, -14)), boca=24, estira=.04, orejas=((30, -6), (30, -6)), pika=dict(asoma=1.0, susto=1.0, salta=.4)),
             mareada=dict(cab=(4, 6, 16), mareo=1.0, parp=(-.05, -.05), boca=16, lengua=1.0, cejas=((.014, -14), (.002, 10)), orejas=((-20, 10), (-10, 10)), pika=dict(asoma=.8, ladea=20)),
             nocaut=dict(cab=(-4, -4, -12), parp=(1, 1), equis=1.0, boca=18, lengua=1.0, cejas=((.01, -16), (.01, -16)), orejas=((-26, 10), (-26, 10)), pika=dict(asoma=.6, ladea=-20)),
             pika=dict(cab=(0, -24, 6), mira=(-14, 2), boca=6, orejas=((10, 4), (8, 6)), pika=dict(asoma=1.0, mira=(64, 8), ladea=-6, saluda=.0)),
             gafas=dict(cab=(6, -10, 4), gafas=1.0, boca=8, ceno=(20, 20), cejas=((-.008, 20),)*2, orejas=((-8, 22), (-8, 22)), pika=dict(asoma=.0)))
    for n, k in P.items(): H.append((n, .1, lambda t, k=k: con(q, **k)))
    m = cabra.construir(False); m.clips = []; A.animar(m, None, H); f = os.path.join(tempfile.gettempdir(), 'cabra_lamina.glb'); m.escribir(f); return f

def diseno(salida, glb=None):
    F = Foto(glb or posar()); Vv = Foto(ANTES, dict(ganancia=1.0, emision=.22)); L = Lamina(2400, 2052, NIVEL, TITULO, 'nuevo diseño, hecho desde cero'); c = 'retrato'
    L.panel(20, 140, 1000, 1000, F(1000, 1000, c, 0, -27, 6, 3.40, (.02, .58, 0)))
    L.panel(716, 838, 276, 276, Vv(276, 276, None, 0, -30, 10, 3.6, (0, .55, 0), clave=30), borde=7); L.pastilla(730, 850, 'antes', 28)
    x = [1040, 1493, 1946]; w = 434
    for i, (g, a, d, fo, tx) in enumerate(((24, 6, 3.7, (.0, .58, -.05), 'de frente'), (-90, 4, 3.8, (0, .58, -.10), 'de perfil'), (160, 10, 3.8, (0, .58, -.12), 'por atrás'))): L.panel(x[i], 140, w, 490, F(w, 490, c, 0, g, a, d, fo), tx)
    for i, (g, a, d, fo, tx) in enumerate(((96, 12, .95, (.100, .650, -.150), 'la pica, su compañera de cordada'), (-74, 8, 1.15, (-.080, .940, -.030), 'el piolet, donde se quebró el cuerno'), (-16, 10, .70, (0, .820, .150), 'gafas de glaciar'))):
        L.panel(x[i], 650, w, 490, F(w, 490, 'pika' if i == 0 else c, 0, g, a, d, fo, clave=30), tx)
    w = 575; x = [20, 615, 1210, 1805]
    for i, (pose, g, a, d, fo, tx, kl) in enumerate((('retrato', -12, 8, .95, (0, .420, .150), 'cuerda, mosquetón y brújula', 30), ('retrato', 150, 16, 1.55, (0, .520, -.200), 'mochila con su banderita de cumbre', 34),
                                                    ('retrato', -54, 8, .70, (.180, .340, .140), 'mitones (uno remendado)', 30), ('gafas', -36, 6, 1.6, (0, .72, .20), '¡gafas abajo: va a saltar!', 34))):
        L.panel(x[i], 1160, w, 460, F(w, 460, pose, 0, g, a, d, fo, clave=kl), tx)
    w = 376; ca = ('contenta', 'sospecha', 'enojada', 'cumbre', 'susto', 'nocaut')
    for i, n in enumerate(ca): L.panel(20 + i*(w + 21), 1640, w if i < 5 else 2380 - (20 + 5*(w + 21)), 392, F(w, 392, n, .05, -14, 2, 2.0, (.01, .74, .05)), ('contenta', 'sospecha de ti', 'enojada', '¡cumbre! (canta)', '¡susto!', 'fuera de combate')[i], tam=28)
    L.guardar(salida)

#          clip              t    giro alt dist  foco                 rótulo
ACCIONES = [('Idle_loop', 1.6, -24, 4, 3.3, (0, .62, 0), 'Rumia y mira lejos'), ('Catalejo', 2.0, 24, 4, 2.9, (.03, .74, .08), 'Mira con el catalejo'), ('Catalejo', 2.85, -30, 4, 3.0, (0, .70, .05), '¡vio algo!'), ('Cumbre', 1.34, -34, 8, 3.4, (-.06, .58, .10), 'Clava la banderita...'),
            ('Cumbre', 2.6, -14, 4, 3.2, (-.04, .70, .08), '...y canta: ¡cumbre!'), ('Frio', 1.0, -20, 4, 3.0, (0, .64, .05), 'Se frota los mitones'), ('Frio', 2.0, -16, 4, 2.8, (0, .70, .05), 'Sopla adentro: vaho'), ('Brujula', 1.2, -14, 12, 2.6, (0, .62, .10), 'Le da golpecitos a la brújula'),
            ('Brujula', 3.0, -40, 4, 3.4, (.10, .64, .10), '...y apunta para allá'), ('Duerme_loop', 1.0, -30, 8, 3.2, (0, .62, 0), 'Duerme con las gafas de antifaz'), ('Caminar_loop', .3, -60, 5, 3.4, (0, .58, -.05), 'Camina con paso firme'), ('Correr_loop', .1, -66, 6, 3.8, (0, .56, -.05), 'Corre cerro abajo'),
            ('Te_vio', .32, -20, 3, 3.6, (0, .76, 0), '¡Te vio! (la pica se esconde)'), ('Cabezazo', .30, -64, 4, 3.6, (0, .58, .15), 'Toma impulso...'), ('Cabezazo', .50, -64, 4, 3.6, (0, .52, .30), '...y cabezazo'), ('Gancho', .56, -30, 6, 3.6, (0, .66, .15), 'Gancho de piolet'),
            ('Garfio', .50, -40, 8, 4.0, (0, .82, .05), 'Hace girar el garfio...'), ('Garfio', 1.50, -64, 10, 5.4, (0, .60, .90), '...lo lanza y te trae de un tirón'), ('Salto_cumbre', .42, -50, 5, 3.4, (0, .62, .10), 'Se baja las gafas: ¡cuidado!'), ('Salto_cumbre', .95, -66, 8, 5.4, (0, 1.05, .80), 'Salta altísimo...'),
            ('Salto_cumbre', 1.44, -60, 12, 5.0, (0, .50, 1.20), '...y cae: nieve y piedras'), ('Golpe_fuerte', .20, -30, 6, 3.4, (0, .58, -.05), 'Le pegan fuerte'), ('Aturdida_loop', .40, -14, 4, 3.4, (0, .74, 0), 'Ve estrellitas'), ('Baila', 1.2, -14, 4, 3.4, (0, .68, 0), 'Canta a la tirolesa cuando gana'),
            ('Derrotada_loop', 1.0, 40, 16, 3.2, (-.04, .44, .40), 'La pica le clava la banderita')]
def acciones(salida, glb):
    import cabra_clips; N = len(cabra_clips.CLIPS); F = Foto(glb, radio=1.9); n = len(ACCIONES); filas = (n + 4)//5; L = Lamina(2400, 140 + filas*477 + 20, NIVEL, TITULO, f'así se mueve ({N} animaciones)')
    for i, (c, t, g, a, d, fo, tx) in enumerate(ACCIONES): L.panel(20 + (i % 5)*473, 140 + (i//5)*477, 468 if i % 5 == 4 else 456, 457, F(468 if i % 5 == 4 else 456, 457, c, t, g, a, d, fo, clave=30 if g > 0 else 38), tx, tam=27)
    L.guardar(salida)

def raton(salida, glb):
    """La cabra junto al Ratón ladrón (el estilo de referencia), de frente, tres cuartos, de lado y de espaldas."""
    from estudio import Estudio, Escena, camara
    A, R = Escena(glb), Escena(RATON); L = Lamina(2400, 1688, NIVEL, TITULO, 'junto al Ratón ladrón, el mismo estilo')
    def foto(w, h, g):
        st = Estudio(w, h, ss=3, R=3072); st.sin_sombra = .6; o = np.array([math.cos(math.radians(g)), 0, -math.sin(math.radians(g))])*.42; M1 = np.eye(4); M1[:3, 3] = -o; M2 = np.eye(4); M2[:3, 3] = o
        Ta = st.sobre_piso(st.triangulos(A, {k: M1 @ v for k, v in A.pose('Idle_loop', 1.0).items()}, **LUZ_JUEGO)); Tb = st.sobre_piso(st.triangulos(R, {k: M2 @ v for k, v in R.pose('Idle_loop', 1.0).items()}, **LUZ_JUEGO))
        return st.dibujar([Ta, Tb], camara(giro=math.radians(g), altura=math.radians(6), distancia=4.6, foco=(0, .55, 0)), fov=26, amb=taller(g, 38, 46), centro=(0, .5, 0), radio=1.9, vineta=.12)
    w, h = 1170, 744
    for i, (g, tx) in enumerate(((0, 'de frente'), (-36, 'tres cuartos'), (-90, 'de lado'), (180, 'de espaldas'))): L.panel(20 + (i % 2)*(w + 20), 140 + (i//2)*(h + 20), w, h, foto(w, h, g), tx)
    L.guardar(salida)

def gif(salida, glb):
    """GIF: quieta (con la pica asomándose) y el salto de cumbre."""
    from PIL import Image
    F = Foto(glb, radio=2.2, ss=2); cuadros = []
    for k in range(int(4.8*12)): t = k/12; cuadros.append(F(480, 480, 'Idle_loop', t, -26, 6, 3.3, (0, .62, 0)))
    for k in range(int(2.8*12)): t = k/12; z = .78*min(1, max(0, (t - .5)/.9)) if t < 1.8 else .78*(1 - min(1, (t - 1.8)/.8)); cuadros.append(F(480, 480, 'Salto_cumbre', t, -58, 8, 5.2, (0, .70, .10 + z)))
    ims = [Image.fromarray(c).convert('P', palette=Image.ADAPTIVE, colors=200) for c in cuadros]; ims[0].save(salida, save_all=True, append_images=ims[1:], duration=83, loop=0, optimize=True); print(salida, len(ims))

if __name__ == '__main__':
    a = sys.argv[1:]; que = a[0] if a else 'diseno'; out = a[1] if len(a) > 1 else None; g = a[2] if len(a) > 2 else GLB
    if que == 'acciones': acciones(out or os.path.join(RAIZ, 'referencias/monstruos/cabra_montanista_acciones.jpg'), g)
    elif que == 'raton': raton(out or os.path.join(RAIZ, 'referencias/monstruos/cabra_junto_al_raton.jpg'), g)
    elif que == 'gif': gif(out or '/tmp/cabra.gif', g)
    else: diseno(out or os.path.join(RAIZ, 'referencias/monstruos/cabra_montanista.jpg'), a[2] if len(a) > 2 else None)
