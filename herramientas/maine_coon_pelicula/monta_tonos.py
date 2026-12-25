"""Une el video de los colores del Maine Coon con las mismas herramientas de monta.py.  python3 monta_tonos.py salida.mp4"""
import os, sys
AQUI = os.path.dirname(os.path.abspath(__file__)); src = open(os.path.join(AQUI, 'monta.py')).read().replace('\nmain()\n', '\n').replace('if ie == 0 and i < 10', 'if ie == 0 and i < 0'); exec(src)      # sin fundido al empezar: el primer cuadro es la portada
T = {'tn_titulo': [(.25, 4.75, 'TU MAINE COON, A TU GUSTO', 'se elige al crear el personaje', '', 'centro', 62)],
     'tn_pantalla': [],
     'tn_grupo': [(.25, 5.1, 'Nueve modelos de rayas', 'cada uno con los colores que elija', '')],
     'tn_corre': [(.2, 3.55, 'Jugando', 'los demás lo ven igual que tú', '')],
     'tn_pelea': [(.25, 4.7, 'Con armadura también', 'la raza, la clase y las habilidades no cambian', '')]}
ORDEN = list(T); MUSICA = [('titulo.ogg', 'tn_titulo', 0), ('pueblo.ogg', 'tn_grupo', 0), ('jefe.ogg', 'tn_pelea', 0)]
GAN = {'tn_titulo': 1.3, 'tn_pantalla': 1.5, 'tn_grupo': 1.5, 'tn_corre': 1.2, 'tn_pelea': .7}
main()
