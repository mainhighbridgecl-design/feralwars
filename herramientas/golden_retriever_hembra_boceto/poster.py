"""poster.py [escala]: la foto del póster. Planta el bastón y del hueso que enterró salen dos enredaderas que se juntan en un corazón."""
import sys; from tomas import *
e = float(sys.argv[1]) if len(sys.argv) > 1 else 1.0
c = [(K.fondo(True), 0), (K.aire(240), 0), (F.pon(F.abre(F.TMP + '/M/heroina.npz'), 10), 1)]
im = F.foto(c, dict(giro=0, alt=-1, dist=7.7, mira=(.04, 1.50, 0), fov=31.5), int(1600*e), int(2240*e), K.luces(contra=1.1, k=1.03), ss=2, fondo=K.cielo(arco=(.02, -.03, 13.6)), abre=2.0, centro=(0, 1.2, 0), radio=3.4, niebla=K.NIEBLA, glow=.6, satura=1.09, contraste=1.06, puntos=[(V(.85, 1.45, .95), 'ffe08a', .7, 1.2, True), (V(-.85, 1.95, .8), '6dffa0', .5, 1.0, True), (V(.0, 1.35, 2.0), 'fff0e4', .6, 2.4, True)]); im.save(F.TMP + '/S/poster.png')
