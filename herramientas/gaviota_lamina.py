"""Láminas de la Gaviota chillona: el diseño (con detalles y expresiones) y sus acciones.

Uso: python3 herramientas/gaviota_lamina.py diseno|acciones [salida.jpg] [gaviota.glb]
"""
import os, sys, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lamina_personaje import *
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); GLB = os.path.join(RAIZ, 'arte3d/pruebas/gaviota/Gaviota_chillona.glb'); ANTES = os.path.join(RAIZ, 'arte3d/monstruos/gaviota/modelo.glb')
NIVEL, TITULO = 'Nv 15', 'GAVIOTA CHILLONA'

def posar():
    """Modelo con las caras de la lámina como clips de un instante."""
    import gaviota, gaviota_clips as A
    from gaviota_actor import con, lugar
    q = A.QUIETA; H = [('Idle_loop', A.T_IDLE, A.p_idle)]
    P = dict(retrato=dict(cab=(0, -12, 8), mira=(10, 2), ceno=(10, 10), parp=(.06, .14), cejas=((.004, 6), (-.002, 12)), boca=10, bajo=(.10, .20), cang=dict(mira=(-30, 6), gira=-14)),
             contenta=dict(cab=(-8, 4, 8), feliz=(1, 1), boca=22, cejas=((.012, -8), (.012, -8)), cang=dict(pinza=.6, gira=10)),
             sospecha=dict(cab=(4, -14, -14), mira=(18, 2), parp=(.46, .52), ceno=(10, 10), bajo=(.6, .6), cejas=((-.006, 10), (.012, -4)), boca=2, cang=dict(mira=(30, 0), ladea=-14)),
             enojada=dict(cab=(6, 0, 0), ceno=(28, 28), parp=(.16, .16), cejas=((-.012, 28), (-.012, 28)), boca=18, bajo=(.3, .3), buche=.3, cang=dict(pinza=1.0, susto=.2)),
             grito=dict(cab=(-10, 0, 0), estira=.04, boca=46, abre=1.08, pup=.68, ceno=(26, 26), cejas=((-.010, 26),)*2, buche=.6, gorro=(0, .02, 0), cang=dict(tapa=1.0, susto=.8), manos=dict(D=A.M_GRITA, I=A.M_PLEGADA), alas=A.SOSTIENE, mega=A.MEGA_BOCA),
             susto=dict(cab=(-6, 0, 0), abre=1.12, parp=(-.25, -.25), pup=.52, cejas=((.026, -14), (.026, -14)), boca=24, estira=.04, cang=dict(susto=1.0, salta=.3)),
             mareada=dict(cab=(4, 6, 16), mareo=1.0, parp=(-.05, -.05), boca=16, lengua=1.0, cejas=((.014, -14), (.002, 10)), cang=dict(ladea=20, gira=30)),
             nocaut=dict(cab=(-4, -4, -12), parp=(1, 1), equis=1.0, boca=18, lengua=1.0, cejas=((.01, -16), (.01, -16)), cang=dict(ladea=-20)))
    for n, k in P.items(): H.append((n, .1, lambda t, k=k: con(q, **k)))
    m = gaviota.construir(False); m.clips = []; A.animar(m, None, H); f = os.path.join(tempfile.gettempdir(), 'gaviota_lamina.glb'); m.escribir(f); return f

def diseno(salida, glb=None):
    F = Foto(glb or posar()); V = Foto(ANTES, dict(ganancia=1.0, emision=.22)); L = Lamina(2400, 2052, NIVEL, TITULO, 'nuevo diseño, hecho desde cero'); c = 'retrato'
    L.panel(20, 140, 1000, 1000, F(1000, 1000, c, 0, -27, 6, 3.10, (.02, .52, 0)))
    L.panel(716, 838, 276, 276, V(276, 276, None, 0, -30, 10, 3.0, (0, .42, 0), clave=30), borde=7); L.pastilla(730, 850, 'antes', 28)
    x = [1040, 1493, 1946]; w = 434
    for i, (g, a, d, fo, tx) in enumerate(((24, 6, 3.4, (.0, .52, -.05), 'de frente'), (-90, 4, 3.5, (0, .52, -.10), 'de perfil'), (160, 10, 3.5, (0, .54, -.12), 'por atrás'))): L.panel(x[i], 140, w, 490, F(w, 490, c, 0, g, a, d, fo), tx)
    for i, (g, a, d, fo, tx) in enumerate(((-26, 14, .70, (.036, .985, -.01), 'el capitán, con orejeras'), (-50, 10, .95, (.240, .245, .150), 'cucurucho de pescado frito'), (-12, 8, .66, (.006, .450, .120), 'pañuelo y pito de contramaestre'))): L.panel(x[i], 650, w, 490, F(w, 490, c, 0, g, a, d, fo, clave=30), tx)
    w = 575; x = [20, 615, 1210, 1805]
    for i, (g, a, d, fo, tx, kl) in enumerate(((-6, 24, .78, (-.016, .860, .02), 'gorro: barquito de papel', 30), (-34, 14, 1.0, (0, .230, .10), 'salvavidas de cinturón', 34), (-66, 8, .62, (-.086, .095, .029), 'anillada una vez, de medalla', 30), (-52, 6, 1.45, (0, .66, .30), '¡a todo pulmón!', 34))):
        L.panel(x[i], 1160, w, 460, F(w, 460, 'grito' if i == 3 else c, 0, g, a, d, fo, clave=kl), tx)
    w = 376; ca = ('contenta', 'sospecha', 'enojada', 'susto', 'mareada', 'nocaut')
    for i, n in enumerate(ca): L.panel(20 + i*(w + 21), 1640, w if i < 5 else 2380 - (20 + 5*(w + 21)), 392, F(w, 392, n, .05, -14, 2, 1.80, (.01, .66, .05)), ('contenta', 'sospecha de ti', 'enojada', '¡susto!', 'mareada', 'fuera de combate')[i], tam=28)
    L.guardar(salida)

#          clip            t    giro alt dist  foco                 rótulo
ACCIONES = [('Idle_loop', 1.7, -20, 4, 3.0, (0, .55, 0), 'Te mira con un ojo'), ('Anuncia', 2.9, -46, 6, 4.2, (0, .62, .35), 'Anuncia al muelle'), ('Acicala', 1.5, -60, 6, 3.0, (0, .52, 0), 'Se acicala'), ('Pisotea', 2.35, -30, 6, 3.0, (0, .52, .05), 'Zapatea y saca un gusano'),
            ('Ladea', .8, -10, 3, 2.6, (0, .62, 0), 'Mira de cerca'), ('Rie', 1.0, -30, 4, 3.0, (0, .62, 0), 'Se ríe de ti: ja ja ja'), ('Duerme_loop', 1.0, -30, 8, 3.0, (0, .58, 0), 'Duerme en una pata'), ('Caminar_loop', .3, -58, 5, 3.2, (0, .50, -.05), 'Camina como pato'),
            ('Correr_loop', .2, -66, 6, 3.6, (0, .50, -.05), 'Corre con las alas abiertas'), ('Volar_loop', .05, -24, 8, 3.8, (0, .96, 0), 'Vuela'), ('Te_vio', .40, -20, 3, 3.4, (0, .70, 0), '¡Te vio!'), ('Picotazo', .29, -60, 4, 3.4, (0, .55, .15), 'Toma impulso...'),
            ('Picotazo', .52, -60, 4, 3.4, (0, .50, .25), '...y picotazo'), ('Aletazo', .55, -30, 6, 3.6, (0, .50, .15), 'Aletazo'), ('Grito', .80, -40, 6, 3.2, (0, .58, 0), 'Toma aire: ¡cuidado!'), ('Grito', 1.35, -30, 8, 4.8, (0, .62, .55), 'EL GRITO'),
            ('Bandada', .70, -30, 6, 4.2, (0, .80, .2), 'Llama a la bandada...'), ('Bandada', 1.95, -36, 14, 5.2, (0, .50, .90), '...y la bandada baja en picada'), ('Picada', .70, -60, 6, 4.0, (0, .95, 0), 'Sube...'), ('Picada', 1.20, -64, 8, 4.0, (0, .45, .55), '...y cae en picada'),
            ('Golpe_fuerte', .20, -30, 6, 3.2, (0, .52, -.05), 'Le pegan fuerte'), ('Aturdida_loop', .40, -14, 4, 3.2, (0, .64, 0), 'Ve estrellitas'), ('Baila', 1.0, -14, 4, 3.2, (0, .62, 0), 'Baila cuando gana'), ('Muerte', 1.0, -50, 10, 3.4, (0, .30, -.25), 'Se va de espaldas'), ('Derrotada_loop', 1.0, -40, 14, 3.0, (-.05, .25, -.30), 'El capitán la saluda')]
def acciones(salida, glb):
    import gaviota_clips; N_CLIPS = len(gaviota_clips.CLIPS); F = Foto(glb, radio=1.7); n = len(ACCIONES); filas = (n + 4)//5; L = Lamina(2400, 140 + filas*477 + 20, NIVEL, TITULO, f'así se mueve ({N_CLIPS} animaciones)')
    for i, (c, t, g, a, d, fo, tx) in enumerate(ACCIONES): L.panel(20 + (i % 5)*473, 140 + (i//5)*477, 468 if i % 5 == 4 else 456, 457, F(468 if i % 5 == 4 else 456, 457, c, t, g, a, d, fo, clave=30 if g > 0 else 38), tx, tam=27)
    L.guardar(salida)

if __name__ == '__main__':
    a = sys.argv[1:]; que = a[0] if a else 'diseno'
    if que == 'acciones': acciones(a[1] if len(a) > 1 else os.path.join(RAIZ, 'referencias/monstruos/gaviota_chillona_acciones.jpg'), a[2] if len(a) > 2 else GLB)
    else: diseno(a[1] if len(a) > 1 else os.path.join(RAIZ, 'referencias/monstruos/gaviota_chillona.jpg'), a[2] if len(a) > 2 else None)
