"""poster.py escala: los dos juntos frente a la Gran Esfinge, cada uno con su magia."""
from escena import *; import sys
q = float(sys.argv[1]) if len(sys.argv) > 1 else 1.0
im = toma([dict(m='rayos'), dict(m='el-magia', giro=19, x=(-.93, 0, .20)), dict(m='ella-magia', giro=-10, x=(1.05, 0, -.10))], dict(giro=0, alt=-2, dist=9.2, mira=(-.01, 2.14, 0), fov=36), int(1600*q), int(2240*q), 'templo_cartel', l=luces(clave=-30, el=40, contra=1.25), radio=3.2, centro=(0, 1.3, 0), abre=2.0,
          puntos=[((-.16, 1.42, 1.00), 'ff8a2a', 1.5, 2.1, True), ((1.74, 2.45, .35), '6fd0ff', 1.3, 1.9, True), ((-2.4, 1.2, -1.4), '6fd8ff', 1.0, 2.6, False), ((2.4, 1.2, -1.4), '6fd8ff', 1.0, 2.6, False), ((-.05, .5, 1.1), 'ff8a2a', .8, 2.2, False)])
im.save(F.TMP + '/S/poster.png')
