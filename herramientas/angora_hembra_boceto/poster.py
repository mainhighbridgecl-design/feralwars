"""poster.py escala: la foto del póster. Las tres sobre el plato de la caja: la Clériga en el aire, con la llave de luz abierta como alas de mariposa; adelante, la Arquera y la Maga."""
import math, os, pickle, subprocess, sys; os.environ.setdefault('OMP_NUM_THREADS', '2')
import numpy as np
import comun as CM, caja as K, poses as P; F = CM.F; S = lambda n: os.path.join(CM.TMP, "S", n + ".png"); CAPAS = os.path.join(CM.TMP, "poster.pkl")
from prismas import V
def capas():
    """Todo lo que sale en la foto. Se guarda aparte: con la gata armada en la memoria, a tamaño completo no alcanza."""
    g = lambda t, a, k, x: F.pon(t, a, k, x); arq, ma, cl = ((-1.20, 0, .95), 1.0, 10), ((1.26, 0, .95), 1.0, -4), ((0, 1.62, -.75), 1.10, 0)
    L = [dict(t=P.modelo(n), giro=a, esc=k, x=x, tono=1.04) for n, (x, k, a) in (('renace', cl), ('arquera', arq), ('maga_p', ma))]; ex = [g(P.fx_llave(k=1.0), cl[2], cl[1], cl[0])]
    ex += [g(P.fx_ala(1, k=.50, x0=.62, y0=1.40, z=-.12), ma[2], ma[1], ma[0]), g(P.fx_ala(-1, k=.31, x0=.52, y0=1.24, z=-.35, hielo=True), ma[2], ma[1], ma[0])]
    N = []                                                                                                            # la tonada: sube en espiral desde el plato
    for i in range(17): u = i/16; a = 1.2 + u*9.0; r = 1.95 - .55*u; N.append((math.sin(a)*r, .55 + 3.55*u, math.cos(a)*r*.75 - .55, .34 - .10*u, -14*math.sin(a), P.NOTA[i % 4], *((2,) if i % 3 == 0 else ())))
    N = [q for q in N if not (abs(q[0]) < .75 and q[2] > -.6)]; ex += [K.notas(N), K.chispas(150, ((-2.6, 2.6), (.2, 4.9), (-2.2, 1.6)), r=(.012, .034)), F.pon(K.plato(), 0, 1.78, (0, .0, .30))]; ex += [q for n, (x, k, a) in (('arquera', arq), ('maga_p', ma)) for f in P.extra(n) for q in (g(f, a, k, x),)]
    pu = [(V(0, 3.1, .3), 'ffd98a', 1.1, 2.6, True), (V(2.2, 1.9, 1.7), 'ff9a3a', 2.0, 2.0, True), (V(.35, 1.8, 1.9), '6ab8ff', 1.3, 1.5, True), (V(-2.2, 1.7, 1.8), 'ffe08a', 1.0, 1.5, True), (V(0, 2.6, -1.3), 'ffb0d0', 1.4, 3.0, False)]
    pickle.dump((L, ex, pu), open(CAPAS, 'wb'), 4)
def foto(e):
    subprocess.run([sys.executable, os.path.abspath(__file__), 'capas'], check=True); L, ex, pu = pickle.load(open(CAPAS, 'rb'))
    im = K.toma(L, dict(giro=0, alt=-1, dist=12.0, mira=(0, 2.62, 0), fov=32), round(1600*e), round(2240*e), espejo=0, base=False, l=K.luces(clave=-30, el=48, k=1.04, contra=1.20, cie=.62), radio=4.4, pared=.40, mundo_=.66, abre=3.0, extra=ex, puntos=pu, corre=0.0, refleja=False, baja=-.17); im.save(S('poster')); im.mascara.save(S('poster_mascara'))
if __name__ == '__main__': capas() if 'capas' in sys.argv else foto(float(sys.argv[1]) if len(sys.argv) > 1 else 1.0)
