"""poster.py [escala]: la foto del póster. La aurora se dobla en un corazón justo detrás de él; Don Tronco mira desde el trineo."""
import sys; import norte as K; F = K.F; V = K.V; import numpy as np, math
e = float(sys.argv[1]) if len(sys.argv) > 1 else 1.0
K.R.pal('superior', 'ninja'); m = K.Modelo('Tronco', 5); K.H.materiales(m); K.R.materiales_ropa(m); K.R.don_tronco(m, V(1.03, .300, -.30), V(-.05, 1, -.04), V(-.30, .12, 1), 1.42); m.hornear_luz(dirs=30)
c = [(K.fondo(True), 0), (K.aire(260), 0), (F.pon(F.abre(F.TMP + '/M/heroe.npz'), 6), 1), (F.de_modelo(m), 1)]
im = F.foto(c, dict(giro=0, alt=-2, dist=6.75, mira=(.06, 1.36, 0), fov=30.5), int(1600*e), int(2240*e), K.luces(contra=1.15, k=1.0), ss=2, fondo=K.cielo((.3, 8.6, 6.9), 1.05), abre=1.7, centro=(0, 1.2, 0), radio=3.4, niebla=K.NIEBLA, glow=.62, satura=1.09, contraste=1.06, puntos=[K.FAROL, (V(.0, 1.35, 2.0), 'fff0e4', .5, 2.4, True)]); im.save(F.TMP + '/S/poster.png'); print(im.size)
