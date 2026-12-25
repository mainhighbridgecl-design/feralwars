"""Une el video del Maine Coon sin nada puesto con las mismas herramientas de monta.py.  python3 monta_sin.py salida.mp4"""
import os, sys
AQUI = os.path.dirname(os.path.abspath(__file__)); src = open(os.path.join(AQUI, 'monta.py')).read().replace('\nmain()\n', '\n').replace('if ie == 0 and i < 10', 'if ie == 0 and i < 0'); exec(src)      # sin fundido al empezar: el primer cuadro es la portada
P = 'CADA COSA SALE SOLO SI LA EQUIPA'
T = {'sin_titulo': [(.35, 2.3, 'SIN NADA PUESTO', 'solo el gato', '', 'centro', 72)],
     'sin_corre': [(.15, 3.6, 'Como lo ves al jugar', 'melena por el lomo, anillos y calcetines blancos', '')],
     'sin_garras': [(.15, 3.3, 'Sin arma equipada', 'pelea a zarpazos', '')],
     'sin_emo': [(.15, 2.5, 'Se lame', '', ''), (2.8, 4.5, 'Se ríe', '', ''), (4.8, 6.9, 'Se sienta', '', '')],
     'sin_viste': [(.1, 1.14, 'Sin nada', '', P), (1.26, 2.24, 'Espada', '', P), (2.36, 3.34, 'Zapatos', '', P), (3.46, 4.44, 'Pantalones', 'con cinto, bolsa y ovillo', P), (4.56, 5.54, 'Armadura', 'con hombreras, brazales y capa', P), (5.66, 6.95, 'Casco', 'con corona, argollas y cuentas', P)]}
ORDEN = list(T); MUSICA = [('titulo.ogg', 'sin_titulo', 0), ('puerto.ogg', 'sin_garras', 0)]
GAN = {'sin_titulo': 1.7, 'sin_corre': 1.15, 'sin_garras': .9, 'sin_emo': 1.7, 'sin_viste': 1.3}
main()
