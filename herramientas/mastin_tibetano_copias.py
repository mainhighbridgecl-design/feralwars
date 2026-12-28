"""Las herramientas del Maine Coon, en copias privadas para el mastín.

Los dos comparten el oficio (cómo se viste por ranuras, cómo se hornea un clip, cómo se despeja lo que se atraviesa), no el cuerpo ni las poses. Cada archivo del
gato se carga aparte, con otro nombre, y donde importa un módulo suyo recibe el del mastín: así se le puede cambiar cualquier cosa sin que al gato se le mueva
un pelo. (Lo mismo que hizo maine_coon_hembra_copias.py para ella.)

  GV   maine_coon_vivo.py      viste, luz, desviste, los efectos que flotan
"""
import importlib.util, os, sys
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI)

def copia(archivo, **en_lugar_de):
    """Una copia de <archivo>.py. en_lugar_de: qué módulo recibe cuando importa cada nombre."""
    n = archivo + '_del_mastin'; sp = importlib.util.spec_from_file_location(n, os.path.join(AQUI, archivo + '.py')); q = importlib.util.module_from_spec(sp); antes = {k: sys.modules.get(k) for k in en_lugar_de}; sys.modules.update(en_lugar_de); sys.modules[n] = q
    try: sp.loader.exec_module(q)
    finally:
        for k, v in antes.items():
            if v is None: sys.modules.pop(k, None)
            else: sys.modules[k] = v
    return q

GV = copia('maine_coon_vivo')
