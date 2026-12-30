"""Las herramientas de los Golden y de los Maine Coon, en copias privadas con las medidas y los colores del Husky.

Se comparte el oficio (cómo se viste por ranuras, cómo se dobla una tela entre huesos, cómo se hornea un clip, cómo se despeja lo que se atraviesa), no el cuerpo, las poses ni
los efectos. Cada archivo se carga aparte, con otro nombre, y donde importa un módulo suyo recibe el del Husky: a los otros no se les mueve un pelo.

  G    golden_retriever.py          mechones, manos, cómo se dobla el cuerpo (la copia la hace husky_siberiano.py)
  GV   maine_coon_vivo.py           viste, luz, desviste, los efectos que flotan
  RV   golden_retriever_vivo.py     el taller, las telas que se simulan, los pesos de las mangas
  HU   golden_retriever_huesos.py   el resolutor de posturas y la falda
"""
import types
import husky_siberiano as H, husky_siberiano_ropa as RO
copia, G = H.copia, H.G
GV = copia('maine_coon_vivo')
COPIAS = types.SimpleNamespace(GV=GV, copia=copia)                                                                      # lo que reciben los del Golden cuando piden sus propias copias
RV = copia('golden_retriever_vivo', golden_retriever=G, golden_retriever_ropa=RO.GR, golden_retriever_ojos=H.O, golden_retriever_copias=COPIAS)
HU = copia('golden_retriever_huesos', golden_retriever_copias=COPIAS)
