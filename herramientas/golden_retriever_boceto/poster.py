"""poster.py [escala]: la foto del póster. Planta el bastón en la orilla y el río le salta a la mano convertido en pez."""
import sys; from tomas import *
e = float(sys.argv[1]) if len(sys.argv) > 1 else 1.0
c = [(K.fondo(True), 0), (K.aire(330), 0), (F.pon(F.abre(F.TMP + '/M/heroe.npz'), 14), 1)]
im = F.foto(c, dict(giro=0, alt=-1, dist=8.0, mira=(.06, 1.56, 0), fov=31.5), int(1600*e), int(2240*e), K.luces(contra=1.1, k=1.03), ss=2, fondo=K.cielo(), abre=2.0, centro=(0, 1.2, 0), radio=3.4, niebla=K.NIEBLA, glow=.6, satura=1.10, contraste=1.07, puntos=[(V(-.95, 2.05, .75), '6dffa0', .8, 1.2, True), (V(.95, 1.75, .9), '9fe4ff', .7, 1.5, True), (V(.0, 1.35, 2.0), 'fff0dc', .6, 2.4, True)]); im.save(F.TMP + '/S/poster.png')
