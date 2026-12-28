"""poster.py escala: la foto del póster. Los tres en la capilla: el clérigo flota con las alas encendidas delante de su vitral."""
import sys; import capilla as K; import comun as CM; from prismas import V
e = float(sys.argv[1]) if len(sys.argv) > 1 else 1.0
M = [dict(m='renace_poster', giro=0, x=(0, 1.38, -.70), esc=1.12), dict(m='dispara_poster', giro=8, x=(-1.16, 0, .95), esc=1.06), dict(m='elementos_poster', giro=-12, x=(1.20, 0, .95), esc=1.06)]
im = K.toma(M, dict(giro=0, alt=-2, dist=12.0, mira=(0, 2.66, 0), fov=32), round(1600*e), round(2240*e), vent=0, tar=False, radio=4.4, l=K.luces(clave=-30, el=50, k=1.0, contra=1.20, cie=.46), piedra=.52, vidrio=.56, abre=3.4,
            puntos=[(V(2.2, 2.2, 1.5), 'ff9a3a', 2.4, 2.6, True), (V(.45, 1.7, 1.7), '6ab8ff', 1.2, 1.5, True), (V(0, 2.9, -.1), 'dfe8ff', .8, 2.4, True), (V(-2.1, 1.5, 1.7), '8dff6a', 1.0, 1.6, True)]); im.save(CM.S('poster')); im.mascara.save(CM.S('poster_mascara'))
