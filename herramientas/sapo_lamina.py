"""Láminas del Sapo barquero: el diseño (con detalles y expresiones) y sus acciones.

Uso: python3 herramientas/sapo_lamina.py diseno|acciones [salida.jpg] [sapo.glb]
"""
import os, sys, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lamina_personaje import *
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); GLB = os.path.join(RAIZ, 'arte3d/pruebas/sapo/Sapo_barquero.glb'); ANTES = os.path.join(RAIZ, 'arte3d/monstruos/sapo/modelo.glb')
TITULO = ('Nv 15', 'SAPO BARQUERO')

def posar():
    """Modelo con las caras de la lámina como clips de un instante."""
    import sapo, sapo_clips as A
    con = A.con
    H = [('Idle_loop', A.T_IDLE, A.p_idle)]
    P = dict(retrato=dict(cabeza=(2, -14, 6), cuello=(0, -6, 0), parp=(.14, .22), ceja=(16, 6), boca=0, buche=1.15),
             feliz=dict(cabeza=(-8, 10, 8), parp=(.95, .95), ceja=(-12, -12), boca=8, buche=1.4),
             sospecha=dict(cabeza=(6, -18, -12), ojos=(14, 6), parp=(.55, .15), ceja=(26, 0), boca=0),
             enojado=dict(cabeza=(6, 0, 0), parp=(.20, .20), ceja=(34, 34), boca=24, buche=2.2),
             susto=dict(cabeza=(-8, 0, 0), parp=(-.30, -.30), ceja=(-24, -24), boca=30, sombrero=(0, 0, 0, .04)),
             mareado=dict(cabeza=(8, 8, 22), parp=(.9, .3), ceja=(-16, 6), boca=22, ojos=(22, 10)),
             nocaut=dict(cabeza=(-6, -6, -14), parp=(1.05, 1.05), ceja=(-18, -18), boca=26, buche=.7))
    for n, k in P.items(): H.append((n, .1, lambda t, k=k: con(**k)))
    m = sapo.construir(False); A.animar(m, None, H); f = os.path.join(tempfile.gettempdir(), 'sapo_lamina.glb'); m.escribir(f); return f

def diseno(salida):
    F = Foto(posar()); V = Foto(ANTES, dict(ganancia=1.0, emision=.22)); L = Lamina(2400, 2052, *TITULO, 'nuevo diseño, hecho desde cero'); c = 'retrato'
    L.panel(20, 140, 1000, 1000, F(1000, 1000, c, 0, -24, 6, 2.15, (.03, .42, 0)))
    L.panel(716, 838, 276, 276, V(276, 276, None, 0, -30, 10, 2.4, (0, .30, 0), clave=30), borde=7); L.pastilla(730, 850, 'antes', 28)
    x = [1040, 1493, 1946]; w = 434
    for i, (g, a, d, fo, tx) in enumerate(((24, 6, 2.35, (0, .42, 0), 'de frente'), (-90, 4, 2.4, (0, .40, -.02), 'de perfil'), (160, 12, 2.4, (0, .42, -.05), 'por atrás'))): L.panel(x[i], 140, w, 490, F(w, 490, c, 0, g, a, d, fo), tx)
    for i, (g, a, d, fo, tx) in enumerate(((-48, 2, .62, (-.06, .48, .16), 'un anzuelo clavado en el labio'), (62, 6, .75, (.15, .48, .14), 'pipa de caña y pañuelo de lunares'), (-30, 32, .70, (.02, .70, -.04), 'nenúfar con flor... y su mosca'))): L.panel(x[i], 650, w, 490, F(w, 490, c, 0, g, a, d, fo, clave=30), tx)
    w = 575; x = [20, 615, 1210, 1805]
    for i, (g, a, d, fo, tx, kl) in enumerate(((16, 4, .72, (.24, .18, .16), 'remo con ojo rojo y marcas', 25), (-70, 6, .85, (-.16, .22, .05), 'red de pesca, boya y anzuelo', 30),
                                               (110, 6, .85, (.16, .14, -.06), 'frasco de moscas y caracol', 34), (170, 12, 1.25, (0, .32, -.10), 'impermeable remendado', -30))): L.panel(x[i], 1160, w, 460, F(w, 460, c, 0, g, a, d, fo, clave=kl), tx)
    w = 376; ca = ('feliz', 'sospecha', 'enojado', 'susto', 'mareado', 'nocaut')
    for i, n in enumerate(ca): L.panel(20 + i*(w + 21), 1640, w if i < 5 else 2380 - (20 + 5*(w + 21)), 392, F(w, 392, n, .05, -14, 4, 1.05, (.01, .56, .08)), ('cobró el peaje', 'no te cree nada', 'se infla de rabia', '¡un gato!', 'mareado', 'fuera de combate')[i], tam=28)
    L.guardar(salida)

#          clip            t    giro alt dist  foco                 rótulo
ACCIONES = [('Idle_loop', 1.0, -20, 4, 2.3, (0, .42, 0), 'Cuida el cruce del pantano'), ('Caza_mosca', 1.34, -55, 6, 2.2, (0, .50, .3), 'Lengüetazo a la mosca... falla'), ('Fuma_pipa', 1.4, -30, 4, 1.8, (0, .52, .05), 'Chupa la pipa'),
            ('Peaje', 2.0, -30, 4, 1.8, (0, .50, .05), 'Muerde la moneda del peaje'), ('Se_moja', 1.7, 25, 6, 2.2, (0, .52, 0), 'Se moja con el nenúfar'),
            ('Croa', .6, -25, 4, 2.0, (0, .45, .05), 'Croa porque sí'), ('Duerme_loop', 2.0, -25, 8, 2.0, (0, .38, 0), 'Duerme con burbuja'), ('Saltar_loop', .2, -70, 6, 2.4, (0, .45, 0), 'Corre a saltos'),
            ('Remazo', .6, -70, 6, 2.6, (0, .55, .3), 'Remazo: lo echa atrás...'), ('Remazo', .84, -70, 6, 2.6, (0, .40, .4), '...y lo baja con todo'),
            ('Bichero', .66, -70, 6, 2.8, (0, .45, .5), 'Bichero: engancha...'), ('Bichero', 1.2, -70, 6, 2.6, (0, .45, .4), '...y tira hacia él'), ('Lenguetazo', .5, -60, 6, 2.6, (0, .45, .5), 'Lengüetazo'),
            ('Lengua_y_remazo', .9, -70, 6, 2.8, (0, .45, .5), 'Lo trae con la lengua...'), ('Lengua_y_remazo', 1.62, -70, 6, 2.6, (0, .45, .4), '...y lo recibe a remazos'),
            ('Paletada_de_barro', .6, -70, 6, 2.6, (0, .40, .3), 'Carga barro en la pala...'), ('Paletada_de_barro', 1.2, -60, 8, 3.4, (0, .45, .8), '...y lo lanza en arco'),
            ('Salto_con_pertiga', .8, -80, 6, 3.2, (0, .55, .6), 'Salta con el remo...'), ('Salto_con_pertiga', 1.42, -80, 6, 3.0, (0, .45, .9), '...y patea con los dos pies'),
            ('Panzazo', 1.2, -70, 10, 4.0, (0, .9, .6), 'Salta altísimo...'), ('Panzazo', 1.86, -70, 8, 3.0, (0, .30, 1.1), '...y cae de guata'), ('Croar', 1.15, -40, 4, 2.2, (0, .48, .2), 'Se infla el buche...'),
            ('Croar', 1.6, -60, 6, 3.0, (0, .45, .6), '...¡CROOOAC!'), ('Escupitajo', 1.0, -70, 6, 3.2, (0, .45, .7), 'Escupitajo venenoso'), ('Escupitajo', 2.0, -55, 10, 3.0, (0, .20, 1.1), 'Charco de veneno'),
            ('Humo_de_pipa', 1.8, -60, 6, 3.0, (0, .50, .6), 'Nube de humo de pipa'), ('Te_vio', .8, -20, 2, 2.3, (0, .50, 0), '¡Te vio!'), ('Golpe_fuerte', .8, -40, 4, 2.4, (0, .38, -.1), 'Ataja la pipa en el aire'),
            ('Festeja', 1.0, -20, 4, 2.6, (0, .55, 0), 'Gana: llueve el peaje'), ('Derrotado_loop', 1.0, -60, 14, 2.4, (0, .15, -.4), '...patas arriba, con la mosca')]
def acciones(salida, glb):
    F = Foto(glb, radio=1.7); L = Lamina(2400, 140 + 6*477 + 20, *TITULO, 'así se mueve (27 animaciones, 10 ataques)')
    for i, (c, t, g, a, d, fo, tx) in enumerate(ACCIONES): L.panel(20 + (i % 5)*473, 140 + (i//5)*477, 468 if i % 5 == 4 else 456, 457, F(468 if i % 5 == 4 else 456, 457, c, t, g, a, d, fo, clave=30 if g > 0 else 38), tx, tam=27)
    L.guardar(salida)

if __name__ == '__main__':
    a = sys.argv[1:]; que = a[0] if a else 'diseno'
    if que == 'acciones': acciones(a[1] if len(a) > 1 else os.path.join(RAIZ, 'referencias/monstruos/sapo_barquero_acciones.jpg'), a[2] if len(a) > 2 else GLB)
    else: diseno(a[1] if len(a) > 1 else os.path.join(RAIZ, 'referencias/monstruos/sapo_barquero.jpg'))
