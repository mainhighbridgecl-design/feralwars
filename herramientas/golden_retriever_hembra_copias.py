"""Las herramientas del Golden macho y de los Maine Coon, en copias privadas con las medidas y los colores de ella.

Comparten el oficio (cómo se viste por ranuras, cómo se dobla una tela entre huesos, cómo se hornea un clip, cómo se despeja lo que se atraviesa), no el cuerpo, las poses ni
los efectos. Cada archivo de ellos se carga aparte, con otro nombre, y donde importa un módulo suyo recibe el de ella: así se le puede cambiar cualquier cosa sin que a él se le
mueva un pelo. Nada de esto queda en sys.modules con el nombre de él.

  G    golden_retriever.py          mechones, manos, cómo se dobla el cuerpo (la copia la hace golden_retriever_hembra.py)
  GV   maine_coon_vivo.py           viste, luz, desviste, los efectos que flotan
  RV   golden_retriever_vivo.py     el taller, las telas que se simulan, los pesos de las mangas
  HU   golden_retriever_huesos.py   el resolutor de posturas y la falda
"""
import types
import golden_retriever_hembra as H, golden_retriever_hembra_ropa as RO
copia, G = H.copia, H.G
GV = copia('maine_coon_vivo')
COPIAS = types.SimpleNamespace(GV=GV, copia=copia)                                                                      # lo que reciben los de él cuando piden sus propias copias
RV = copia('golden_retriever_vivo', golden_retriever=G, golden_retriever_ropa=RO.R0, golden_retriever_ojos=H.O, golden_retriever_copias=COPIAS)
HU = copia('golden_retriever_huesos', golden_retriever_copias=COPIAS)
