"""poster.py [escala]: la foto del póster. Atrás, la misma montaña, el mismo sol y la misma casita que lleva bordados en la capa."""
import sys; from tomas import *
e = float(sys.argv[1]) if len(sys.argv) > 1 else 1.0
K.fondo(False, casa=K.CASA, pies=True); l = K.luces(False, clave=-30, el=38, k=1.10, contra=1.15)
fo = K.fondo(False, casa=K.CASA, pies=True); r = F.TMP + '/M/heroe.npz'; o = gira(np.load(F.TMP + '/M/heroe_luz.npz')['luz'], 22); ve = V(-1, -.35, -.2)
c = [(fo, 0), (K.copos(520, ((-3.6, 3.6), (.05, 4.6), (-3.4, 2.4)), ve, (.004, .013), luz=.75), 0), (F.pon(F.abre(r), 22), 1)]
im = F.foto(c, dict(giro=0, alt=-3, dist=7.6, mira=(.10, 1.47, 0), fov=31.4), int(1600*e), int(2240*e), l, ss=2, fondo=K.cielo(False), abre=2.0, centro=(0, 1.2, 0), radio=3.4, niebla=('bfdcf5', 9.0, 40.0, .50), glow=.6, satura=1.10, contraste=1.07, puntos=[(o, 'ffa54a', 1.6, 1.1, True), (V(.0, 1.35, 1.9), 'fff0dc', .75, 2.3, True)]); im.save(F.TMP + '/S/poster.png')
