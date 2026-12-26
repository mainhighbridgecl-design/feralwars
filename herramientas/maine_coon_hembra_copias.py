"""Las herramientas del Maine Coon macho, en copias privadas con las medidas y los colores de ella.

El macho y la hembra comparten el oficio (cómo se arma una cara que gesticula, cómo se pide una mano en el mango, cómo se hornea un clip), no el cuerpo ni las
poses. Cada archivo de él se carga aparte, con otro nombre, y donde dice `import maine_coon` recibe los de ella: así se le puede cambiar cualquier cosa sin que
al macho se le mueva un pelo. Nada de esto queda en sys.modules con el nombre de él.

  E    maine_coon.py            colores, medidas y piezas sueltas (la copia la hace maine_coon_hembra.py)
  PJ   maine_coon_pelaje.py     el cuerpo sin nada puesto
  V    maine_coon_vivo.py       cara viva, adornos, efectos, luz
"""
import importlib.util, os, sys
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI)

def copia(archivo, **en_lugar_de):
    """Una copia de <archivo>.py. en_lugar_de: qué módulo recibe cuando importa cada nombre."""
    n = archivo + '_de_ella'; sp = importlib.util.spec_from_file_location(n, os.path.join(AQUI, archivo + '.py')); q = importlib.util.module_from_spec(sp); antes = {k: sys.modules.get(k) for k in en_lugar_de}; sys.modules.update(en_lugar_de); sys.modules[n] = q
    try: sp.loader.exec_module(q)
    finally:
        for k, v in antes.items():
            if v is None: sys.modules.pop(k, None)
            else: sys.modules[k] = v
    return q

import maine_coon_hembra as H
E = H.E
PJ = copia('maine_coon_pelaje', maine_coon=E)
V_ = copia('maine_coon_vivo', maine_coon=E, maine_coon_pelaje=PJ)
HU = copia('maine_coon_huesos')
