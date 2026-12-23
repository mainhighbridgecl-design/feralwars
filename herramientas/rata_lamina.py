"""Láminas de la Rata de granero: el diseño (con detalles y expresiones) y sus acciones.

Uso: python3 herramientas/rata_lamina.py diseno|acciones [salida.jpg] [rata.glb]
"""
import os, sys, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lamina_personaje import *
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); GLB = os.path.join(RAIZ, 'arte3d/pruebas/rata/Rata_granero.glb'); ANTES = os.path.join(RAIZ, 'arte3d/monstruos/rata_granero/modelo.glb')
TITULO = ('Nv 8', 'RATA DE GRANERO')

def posar():
    """Modelo con las caras de la lámina como clips de un instante."""
    import rata, rata_clips as A
    con, br, cola = A.con, A.brazo, A.colita
    H = [('Idle_loop', A.T_IDLE, A.p_idle)]
    P = dict(retrato=dict(cabeza=(4, -16, 8), cuello=(-2, -6, 0), parp=(.20, .28), ceja=(16, 8), boca=6, nariz=.6),
             burlona=dict(cabeza=(-8, 10, 10), parp=(.55, .55), ceja=(-8, -8), boca=24, orejas=((0, 10), (0, 10))),
             sospecha=dict(cabeza=(6, -18, -14), ojos=(0, 16), parp=(.50, .56), ceja=(26, 20), nariz=1.0, orejas=((-10, 0), (-10, 0))),
             enojada=dict(cabeza=(8, 0, 0), parp=(.20, .20), ceja=(34, 34), boca=36, orejas=((-35, 10), (-35, 10))),
             susto=dict(cabeza=(-8, 0, 0), parp=(-.28, -.28), ceja=(-24, -24), boca=28, orejas=((15, -10), (15, -10)), sombrero=(0, 0, 0, .04)),
             mareada=dict(cabeza=(8, 8, 22), parp=(.9, .6), ceja=(-16, 6), boca=18, orejas=((10, 30), (10, 30))),
             nocaut=dict(cabeza=(-6, -6, -14), parp=(1, 1), ceja=(-18, -18), boca=24, orejas=((20, 40), (20, 40))),
             cola=dict(cola=cola(lado=100, enrosca=40, alza=30, onda=0), cabeza=(10, -30, 0), parp=(.3, .3)))
    for n, k in P.items(): H.append((n, .1, lambda t, k=k: con(**k)))
    m = rata.construir(False); A.animar(m, None, H); f = os.path.join(tempfile.gettempdir(), 'rata_lamina.glb'); m.escribir(f); return f

def diseno(salida):
    F = Foto(posar()); V = Foto(ANTES, dict(ganancia=1.0, emision=.22)); L = Lamina(2400, 2052, *TITULO, 'nuevo diseño, hecho desde cero'); c = 'retrato'
    L.panel(20, 140, 1000, 1000, F(1000, 1000, c, 0, -27, 5, 3.9, (.04, .58, 0)))
    L.panel(716, 838, 276, 276, V(276, 276, None, 0, -30, 10, 3.0, (0, .40, 0), clave=30), borde=7); L.pastilla(730, 850, 'antes', 28)
    x = [1040, 1493, 1946]; w = 434
    for i, (g, a, d, fo, tx) in enumerate(((24, 6, 4.2, (0, .56, -.05), 'de frente'), (-90, 4, 4.4, (0, .50, -.15), 'de perfil'), (160, 10, 4.4, (0, .52, -.15), 'por atrás'))): L.panel(x[i], 140, w, 490, F(w, 490, c, 0, g, a, d, fo), tx)
    for i, (g, a, d, fo, tx) in enumerate(((-38, 6, .80, (-.03, .66, .17), 'cicatriz cosida y diente partido'), (-12, -2, 1.0, (0, .50, .22), 'el collar del gato, de trofeo'), (-60, 24, .60, (-.12, .76, .12), 'una pulga vive en el sombrero'))): L.panel(x[i], 650, w, 490, F(w, 490, c, 0, g, a, d, fo, clave=30), tx)
    w = 575; x = [20, 615, 1210, 1805]
    for i, (g, a, d, fo, tx, kl, cl) in enumerate(((150, 30, .90, (.20, .03, -.55), 'una ratonera trabada en la cola', 25, c), (30, 6, 1.05, (.14, 1.00, .16), 'tridente con cráneo de gato', 30, c),
                                               (-50, 4, 1.0, (-.10, .26, .15), 'soga, hoz y bolsa de grano', 34, c), (170, 12, 1.25, (0, .40, -.12), 'capa de costal con su sello', -30, c))): L.panel(x[i], 1160, w, 460, F(w, 460, cl, 0, g, a, d, fo, clave=kl), tx)
    w = 376; ca = ('burlona', 'sospecha', 'enojada', 'susto', 'mareada', 'nocaut')
    for i, n in enumerate(ca): L.panel(20 + i*(w + 21), 1640, w if i < 5 else 2380 - (20 + 5*(w + 21)), 392, F(w, 392, n, .05, -14, 2, 2.0, (.01, .70, .12)), ('se ríe de ti', 'sospecha de ti', 'te sisea', '¡un gato!', 'mareada', 'fuera de combate')[i], tam=28)
    L.guardar(salida)

#          clip            t    giro alt dist  foco                 rótulo
ACCIONES = [('Idle_loop', 1.0, -20, 4, 4.0, (0, .58, 0), 'Vigila su granero'), ('Mazorca', 2.0, -30, 4, 3.2, (0, .62, .1), 'Roe su mazorca'), ('Ratonera', 2.4, -40, 8, 3.8, (-.1, .45, 0), 'La ratonera le aprieta los dedos'),
            ('Pulga', 2.3, -20, 3, 2.8, (0, .68, .12), 'Se pega ella sola'), ('Cascabel', 1.5, -20, 3, 3.2, (0, .60, .05), 'Te suena el cascabel del gato'),
            ('Tres_estocadas', .58, -60, 6, 4.4, (0, .50, .45), 'Tres estocadas: 1'), ('Tres_estocadas', 1.08, -60, 6, 4.4, (0, .50, .55), '2'), ('Tres_estocadas', 1.62, -60, 6, 4.6, (0, .50, .65), '3, con todo'),
            ('Embestida', .7, -40, 6, 4.0, (0, .45, 0), 'Rasca el suelo como toro...'), ('Embestida', 1.2, -75, 6, 5.0, (0, .45, 1.0), '...y se lanza con el tridente'),
            ('Caida_del_cielo', .62, -40, 10, 5.0, (0, .9, .3), 'Salta altísimo...'), ('Caida_del_cielo', 1.3, -40, 14, 5.0, (0, .3, 1.0), '...desaparece y marca el suelo'), ('Caida_del_cielo', 1.86, -50, 10, 5.0, (0, .6, 1.2), '...y cae con el tridente'),
            ('Caida_del_cielo', 1.97, -40, 10, 4.4, (0, .45, 1.2), '¡clavado en el centro!'), ('Remolino', 1.0, -20, 4, 4.0, (0, .58, .2), 'Remolino de tridente'),
            ('Remolino', 1.62, -60, 6, 4.4, (0, .45, .4), '...y lo baja de golpe'), ('Lanzamiento', .85, -60, 5, 4.4, (0, .55, .2), 'Lo echa atrás como jabalina'), ('Lanzamiento', 1.5, -70, 6, 5.2, (0, .5, .8), 'Se clava, atado con soga'),
            ('Lanzamiento', 1.95, -70, 6, 5.0, (0, .6, .5), 'Tira de la soga y vuelve'), ('Horcazo', .72, -60, 6, 4.4, (0, .50, .35), 'Horcazo'), ('Barrido', .9, -40, 10, 4.6, (0, .40, 0), 'Barrido en círculo'),
            ('Mordisco', .58, -60, 6, 4.0, (0, .50, .25), 'Mordisco'), ('Ratonerazo', .88, -30, 10, 4.4, (0, .35, .2), 'Latigazo de ratonera'), ('Peste', 1.6, -50, 6, 4.8, (0, .50, .5), 'Estornudo de peste'),
            ('Llamada', 1.8, -30, 12, 5.2, (0, .30, .6), 'Llama a las ratas del granero'), ('Granos', 1.15, -50, 5, 4.6, (0, .55, .4), 'Metralla de maíz'), ('Te_vio', .9, -20, 2, 4.2, (0, .70, 0), '¡Te vio! y sisea'),
            ('Golpe_fuerte', .9, -24, 4, 3.8, (0, .58, -.1), 'El sombrero le tapa los ojos'), ('Muerte', 1.2, -30, 6, 4.6, (0, .55, 0), 'Muere: suelta el tridente...'), ('Derrotado_loop', 1.0, -50, 14, 3.6, (0, .20, -.15), '...y por fin se abre la ratonera')]
def acciones(salida, glb):
    F = Foto(glb, radio=1.7); L = Lamina(2400, 140 + 6*477 + 20, *TITULO, 'así se mueve (30 animaciones, 12 ataques)')
    for i, (c, t, g, a, d, fo, tx) in enumerate(ACCIONES): L.panel(20 + (i % 5)*473, 140 + (i//5)*477, 468 if i % 5 == 4 else 456, 457, F(468 if i % 5 == 4 else 456, 457, c, t, g, a, d, fo, clave=30 if g > 0 else 38), tx, tam=27)
    L.guardar(salida)

if __name__ == '__main__':
    a = sys.argv[1:]; que = a[0] if a else 'diseno'
    if que == 'acciones': acciones(a[1] if len(a) > 1 else os.path.join(RAIZ, 'referencias/monstruos/rata_granero_acciones.jpg'), a[2] if len(a) > 2 else GLB)
    else: diseno(a[1] if len(a) > 1 else os.path.join(RAIZ, 'referencias/monstruos/rata_granero.jpg'))
