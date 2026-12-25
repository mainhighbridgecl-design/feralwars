"""Une el video del Maine Coon sin armadura con las mismas herramientas de monta.py.  python3 monta_sin.py salida.mp4"""
import os, sys
AQUI = os.path.dirname(os.path.abspath(__file__)); src = open(os.path.join(AQUI, 'monta.py')).read().replace('\nmain()\n', '\n').replace('if ie == 0 and i < 10', 'if ie == 0 and i < 0'); exec(src)      # sin fundido al empezar: el primer cuadro es la portada
P = 'CADA PIEZA REEMPLAZA A UNA DE LAS SUYAS'
T = {'sin_titulo': [(.35, 2.35, 'SIN ARMADURA', 'Lo que hay debajo del rey', '', 'centro', 78)],
     'sin_corre': [(.15, 4.1, 'Como lo ves al jugar', 'patas blancas, piernas con anillos y su mantita', '')],
     'sin_pelea': [(.2, 6.0, 'Jugando', 'los mismos ataques, con la cámara del juego', '', 'izq', 44)],
     'sin_garras': [(.15, 3.3, 'Sin espada', 'pelea a zarpazos', '')],
     'sin_emo': [(.15, 4.2, 'Juega con su ovillo', 'el que lleva colgado del cinto', ''), (4.5, 6.45, 'Se ríe', '', ''), (6.7, 8.95, 'Se sienta', 'y se le ven las almohadillas', '')],
     'sin_viste': [(.1, 1.24, 'Sin nada', '', P), (1.36, 2.44, 'Zapatos', '', P), (2.56, 3.64, 'Pantalones', '', P), (3.76, 4.84, 'Armadura', '', P), (4.96, 6.3, 'Casco', 'y se guarda la corona de papel', P)]}
ORDEN = list(T); MUSICA = [('titulo.ogg', 'sin_titulo', 0), ('jefe.ogg', 'sin_pelea', 0), ('puerto.ogg', 'sin_emo', 0)]
GAN = {'sin_titulo': 1.7, 'sin_corre': 1.15, 'sin_pelea': .62, 'sin_garras': .9, 'sin_emo': 1.7, 'sin_viste': 1.3}
main()
