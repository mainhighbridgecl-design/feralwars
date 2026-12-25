"""Láminas del Cuervo Agorero: el diseño (con detalles y expresiones) y sus acciones.

Uso: python3 herramientas/agorero_lamina.py diseno|acciones [salida.jpg] [agorero.glb]
"""
import os, sys, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lamina_personaje import *
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); GLB = os.path.join(RAIZ, 'arte3d/pruebas/agorero/Cuervo_agorero.glb'); ANTES = os.path.join(RAIZ, 'arte3d/monstruos/cuervo/modelo.glb')
TITULO = ('Nv 5', 'CUERVO AGORERO')

def posar():
    """Modelo con las caras de la lámina como clips de un instante."""
    import agorero, agorero_clips as A
    con = A.con; ala = A.ala
    H = [('Idle_loop', A.T_IDLE, A.p_idle)]
    P = dict(retrato=dict(cabeza=(4, -14, 8), cuello=(-2, -6, 0), parp=(.18, .26), ceja=(16, 6), pico=4),
             burlon=dict(cabeza=(-8, 8, 10), parp=(.55, .55), ceja=(-6, -6), pico=22, barba=.5),
             sospecha=dict(cabeza=(6, -18, -14), ojos=(0, 16), parp=(.48, .54), ceja=(26, 22)),
             enojado=dict(cabeza=(10, 0, 0), parp=(.24, .24), ceja=(34, 34), pico=16, barba=.8),
             susto=dict(cabeza=(-8, 0, 0), parp=(-.28, -.28), ceja=(-24, -24), pico=26, barba=1.0, alas=dict(D=ala(abre=.3, alza=35), I=ala(abre=.3, alza=35)), sombrero=(0, 0, 0, .04)),
             mareado=dict(cabeza=(8, 8, 22), parp=(.9, .6), ceja=(-16, 6), pico=14),
             alas=dict(cabeza=(0, 30, 0), alas=dict(D=ala(abre=1, alza=18), I=ala(abre=1, alza=18)), ceja=(20, 20), pico=10),
             nocaut=dict(cabeza=(-6, -6, -14), parp=(1, 1), ceja=(-18, -18), pico=20, llama=.02))
    for n, k in P.items(): H.append((n, .1, lambda t, k=k: con(**k)))
    m = agorero.construir(False); A.animar(m, None, H); f = os.path.join(tempfile.gettempdir(), 'agorero_lamina.glb'); m.escribir(f); return f

def diseno(salida):
    F = Foto(posar()); V = Foto(ANTES, dict(ganancia=1.0, emision=.22)); L = Lamina(2400, 2052, *TITULO, 'nuevo diseño, hecho desde cero'); c = 'retrato'
    L.panel(20, 140, 1000, 1000, F(1000, 1000, c, 0, -27, 5, 3.6, (.02, .62, 0)))
    L.panel(716, 838, 276, 276, V(276, 276, None, 0, -30, 10, 3.0, (0, .47, 0), clave=30), borde=7); L.pastilla(730, 850, 'antes', 28)
    x = [1040, 1493, 1946]; w = 434
    for i, (g, a, d, fo, tx) in enumerate(((24, 6, 4.0, (0, .60, 0), 'de frente'), (-90, 4, 4.1, (0, .60, -.02), 'de perfil'), (160, 10, 4.1, (0, .62, -.04), 'por atrás'))): L.panel(x[i], 140, w, 490, F(w, 490, c, 0, g, a, d, fo), tx)
    for i, (g, a, d, fo, tx) in enumerate(((22, 10, .95, (-.03, .95, .10), 'vela de mal agüero'), (-10, 4, .70, (0, .50, .18), 'collar con un ojo que vigila'), (60, 18, .52, (-.03, 1.08, .04), 'la polilla vive en el sombrero'))): L.panel(x[i], 650, w, 490, F(w, 490, c, 0, g, a, d, fo, clave=30), tx)
    w = 575; x = [20, 615, 1210, 1805]
    for i, (g, a, d, fo, tx, kl) in enumerate(((-58, 6, .90, (-.15, .33, .08), 'morral de cartas de tarot', -30), (180, 6, 1.6, (0, .55, -.10), 'manto roto con forro rojo', 25), (165, 8, 2.5, (0, .55, 0), 'alas de verdad, no brazos', 30), (-30, 6, .70, (0, .06, .05), 'patas de cuervo, sin cola', 34))): L.panel(x[i], 1160, w, 460, F(w, 460, 'alas' if i == 2 else c, 0, g, a, d, fo, clave=kl), tx)
    w = 376; ca = ('burlon', 'sospecha', 'enojado', 'susto', 'mareado', 'nocaut')
    for i, n in enumerate(ca): L.panel(20 + i*(w + 21), 1640, w if i < 5 else 2380 - (20 + 5*(w + 21)), 392, F(w, 392, n, .05, -14, 2, 1.9, (.01, .82, .08)), ('se ríe de ti', 'sospecha de ti', 'enojado', '¡mal agüero!', 'mareado', 'fuera de combate')[i], tam=28)
    L.guardar(salida)

#          clip            t    giro alt dist  foco                 rótulo
ACCIONES = [('Idle_loop', 1.0, -20, 4, 3.6, (0, .62, 0), 'Vigila con un ojo rojo'), ('Acicala', 1.3, -40, 6, 3.4, (0, .60, 0), 'Se acicala las plumas'), ('Sacude', 1.0, -20, 4, 3.6, (0, .62, 0), 'Se sacude como perro mojado'),
            ('Carta', 1.3, -30, 6, 3.0, (-.05, .55, .05), 'Saca una carta del morral...'), ('Carta', 2.6, -14, 3, 2.6, (0, .70, .10), '...y te la muestra'),
            ('Carta', 3.9, -20, 3, 3.0, (0, .66, 0), 'Se ríe: te tocó la muerte'), ('Carta_mala', 2.4, -20, 3, 3.0, (0, .66, 0), '¡Le salió la mala a él!'), ('Carta_mala', 3.15, -30, 6, 4.0, (-.1, .55, .1), 'La tira y la carta arde'), ('Grazna', .95, -20, 3, 3.4, (0, .66, 0), 'Grazna y se le alza el sombrero'), ('Ladea', 1.8, -14, 2, 3.0, (0, .70, 0), 'Te mira con un solo ojo'),
            ('Polilla', 2.0, -40, 3, 2.4, (0, .70, .15), 'La polilla en el pico'), ('Polilla', 2.92, -40, 3, 2.4, (0, .70, .15), 'Muerde... el aire'), ('Vela', .95, -20, 3, 3.4, (0, .70, 0), 'Se le apaga la vela'), ('Vela', 2.3, -20, 4, 3.8, (0, .62, 0), 'Aletea y la vuelve a prender'), ('Duerme_loop', 1.0, -30, 8, 3.2, (0, .55, 0), 'Duerme parado'),
            ('Caminar_loop', .2, -60, 5, 3.6, (0, .58, 0), 'Camina sacando pecho'), ('Vuelo_loop', .15, -40, 2, 4.4, (0, .95, 0), 'Vuela'), ('Te_vio', .9, -14, 2, 4.0, (0, .80, 0), '¡Te vio!'), ('Picotazo', .66, -60, 6, 3.6, (0, .55, .2), 'Picotazo'), ('Aletazo', .85, -40, 6, 4.4, (0, .55, .3), 'Aletazo con ráfaga'),
            ('Cartas', 1.2, -20, 5, 4.6, (0, .60, .4), 'Lanza tres cartas'), ('Maleficio', 1.4, -14, 6, 4.8, (0, .80, .3), 'Maleficio: cartas que giran'), ('Maleficio', 2.2, -40, 14, 4.8, (0, .40, .5), '...y caen en el sello rojo'), ('Picada', 1.34, -60, 8, 4.4, (0, .40, .4), 'Picada desde el cielo'), ('Graznido', .85, -50, 5, 4.4, (0, .66, .4), 'Graznido maldito'),
            ('Golpe_fuerte', .9, -24, 4, 3.6, (0, .62, -.1), 'El sombrero le tapa los ojos'), ('Aturdido_loop', .5, -14, 4, 3.4, (0, .75, 0), 'Ve estrellas y la polilla'), ('Festeja', 2.45, -40, 5, 3.8, (0, .55, 0), 'Reverencia cuando gana'), ('Muerte', 1.0, -30, 4, 4.4, (0, .70, 0), 'Muere: el sombrero vuela...'), ('Derrotado_loop', 1.0, -50, 14, 3.4, (0, .20, -.1), '...y queda patas arriba')]
def acciones(salida, glb):
    F = Foto(glb, radio=1.7); L = Lamina(2400, 140 + 6*477 + 20, *TITULO, f'así se mueve ({26} animaciones)')
    for i, (c, t, g, a, d, fo, tx) in enumerate(ACCIONES): L.panel(20 + (i % 5)*473, 140 + (i//5)*477, 468 if i % 5 == 4 else 456, 457, F(468 if i % 5 == 4 else 456, 457, c, t, g, a, d, fo, clave=30 if g > 0 else 38), tx, tam=27)
    L.guardar(salida)

if __name__ == '__main__':
    a = sys.argv[1:]; que = a[0] if a else 'diseno'
    if que == 'acciones': acciones(a[1] if len(a) > 1 else os.path.join(RAIZ, 'referencias/monstruos/cuervo_agorero_acciones.jpg'), a[2] if len(a) > 2 else GLB)
    else: diseno(a[1] if len(a) > 1 else os.path.join(RAIZ, 'referencias/monstruos/cuervo_agorero.jpg'))
