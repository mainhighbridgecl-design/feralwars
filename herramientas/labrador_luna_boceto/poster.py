"""poster.py [escala]: la foto del póster. La luna está justo detrás de él, con el mordisco que le dio."""
import sys; import cerro as K; F = K.F; V = K.V
e = float(sys.argv[1]) if len(sys.argv) > 1 else 1.0
c = [(K.fondo(True), 0), (K.aire(200, caja_=((-3.4, 3.4), (.15, 4.6), (-3.0, -.5))), 0), (F.pon(F.abre(F.TMP + '/M/heroe.npz'), 4), 1)]
im = F.foto(c, dict(giro=0, alt=-4, dist=8.0, mira=(.02, 1.66, 0), fov=31), int(1600*e), int(2240*e), K.luces(contra=1.20, k=1.05), ss=2, fondo=K.cielo((2.5, 10.6, 8.9), ang=30), abre=1.7, centro=(0, 1.45, 0), radio=3.8, niebla=K.NIEBLA, glow=.60, satura=1.09, contraste=1.06, puntos=[K.FAROL, (V(.95, 1.55, 1.1), 'b488ff', .8, 1.3, True), (V(-1.05, 2.2, .8), 'd8ffa0', .6, 1.4, True), (V(.1, 2.0, 1.9), 'fff0e4', .95, 1.9, True)]); im.save(F.TMP + '/S/poster.png'); print(im.size)
