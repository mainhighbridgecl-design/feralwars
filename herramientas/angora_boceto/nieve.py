"""nieve.py escala: su historia. Un gatito blanco hundido en la nieve, en la cumbre del Mastín: lo único que se le ve son los ojos… y la pluma que le cayó en la nariz."""
import math, os, random, sys
import numpy as np
import comun as CM; F = CM.F; sys.path.insert(0, CM.HERR + '/mastin_tibetano_boceto')
import cumbre as K; from prismas import *; from raton_ladron import bola
X, Y, Z = V(1, 0, 0), V(0, 1, 0), V(0, 0, 1)
def monton(x0, z0, y0, r=.34, esc=1.0, cab=None):
    """La nieve apretada alrededor del cuello, y la que se le juntó en la cabeza."""
    m = Modelo('Monton', 4); az = random.Random(8); m.material('Nieve', (.66, .68, .73), rug=.6); m.pieza('N', (0, 0, 0)); co = lambda u, k, c, n: mz(K.NIEVE[2], K.NIEVE[0], min(1, max(0, .42 + .65*n[1])))
    for j, (rr, n, s, h) in enumerate(((1.0, 17, .085, .030), (1.35, 20, .10, .010), (1.8, 22, .11, -.015))):
        for i in range(n): a = 2*math.pi*(i + .5*(j % 2))/n + az.uniform(-.1, .1); q = r*rr*az.uniform(.92, 1.10); t = s*az.uniform(.7, 1.3); bola(m, V(x0 + math.cos(a)*q, y0 + h + az.uniform(-.012, .012), z0 + math.sin(a)*q*.92), (t*1.25, t*.62, t*1.05), co, 'Nieve', n=9, eje=uni(V(az.uniform(-.2, .2), 1, az.uniform(-.2, .2))), giro_=az.random(), jit=.03)
    for p, t in cab or (): m.gema(V(*p), uni(V(az.uniform(-.2, .2), 1, az.uniform(-.1, .2))), t*1.3, t*.62, co, 'Nieve', n=8, h2=t*.2)
    return F.de_modelo(m)
def toma(e=1.0, W=2304, H=860, x=(.92, 0, .55), esc=.62):
    y = -.548; ca = V(x[0], y + 1.147*esc, x[2]); P = V(*x); fo = K.fondo(False, casa=None, pies=False); cab = [((ca[0] + a, ca[1] + b, ca[2] + c), t) for a, b, c, t in ((-.050, .238, .060, .050), (.030, .250, .010, .046), (-.110, .215, .050, .040), (.120, .205, .020, .030), (-.02, .250, -.05, .046))]
    c = [(fo, 0), (monton(P[0], P[2] - .01, .018, .245, cab=cab), 1), (F.pon(F.abre(CM.M('gatito')), -8, esc, (x[0], y, x[2]), 1.22), 1), (K.copos(330, ((-3.2, 3.2), (.02, 2.6), (-3.0, 2.6)), V(-1, -.35, -.2), (.004, .011), luz=.80), 0)]
    L = K.luces(False, clave=-36, el=40, k=.98); return F.foto(c, dict(giro=0, alt=5, dist=4.6, mira=(.22, .385, 0), fov=17.5), round(W*e), round(H*e), L, ss=2, fondo=K.cielo(False), abre=3.2, centro=(0, .6, 0), radio=2.6, niebla=('bfdcf5', 7.0, 40.0, .55), glow=.6, satura=1.10, contraste=1.06, puntos=[(ca + V(0, .05, .45), 'ffd070', .50, .5, True)])
if __name__ == '__main__': toma(float(sys.argv[1])).save(CM.S('gatito'))
