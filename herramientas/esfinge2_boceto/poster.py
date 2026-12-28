"""poster.py escala: los dos juntos frente a la Gran Esfinge, cada uno con su magia."""
import sys, os; A = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(A), 'esfinge_boceto')]
from escena import *
M2 = F.TMP + '/M2/'; q = float(sys.argv[1]) if len(sys.argv) > 1 else 1.0; os.makedirs(F.TMP + '/S2', exist_ok=True)
im = toma([dict(m='rayos'), dict(m=M2 + 'el-magia', giro=22, x=(-.92, 0, .25)), dict(m=M2 + 'ella-magia', giro=-8, x=(1.10, 0, -.12), esc=.97)], dict(giro=0, alt=-2, dist=10.0, mira=(-.05, 2.26, 0), fov=36), int(1600*q), int(2240*q), 'templo_cartel', l=luces(clave=-30, el=40, k=.80, bajo=.46, contra=1.30), radio=3.4, centro=(0, 1.3, 0), abre=2.0,
          puntos=[((-.10, 1.62, 1.10), 'ff8a2a', 1.4, 2.0, True), ((1.74, 2.6, .35), '6fd0ff', 1.3, 1.9, True), ((-2.4, 1.2, -1.4), '6fd8ff', 1.0, 2.6, False), ((2.4, 1.2, -1.4), '6fd8ff', 1.0, 2.6, False), ((-.95, .35, 1.3), 'ff9a3a', .9, 2.0, False), ((1.1, .35, 1.0), '6fd0ff', .9, 2.0, False)])
im.save(F.TMP + '/S2/poster.png')
