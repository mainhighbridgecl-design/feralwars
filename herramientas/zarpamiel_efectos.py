"""Dibujos y formas de los golpes de Zarpamiel: dibujitos (los comunes de Cromante más los suyos: tajo, terrón, pasto, vena de enojo y mechón de pelo) y un .glb
con los terrones y el montículo de la excavada.

    python3 herramientas/zarpamiel_efectos.py [dibujitos formas]          (todo en juego3d/mascotas/zarpamiel/efectos)
"""
import math, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bastionte_efectos as BE
from bastionte_efectos import lienzo, borra, b8, nube, casco
from prismas import V, uni
from piel_suave import Suave
from PIL import Image

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); SAL = os.path.join(RAIZ, 'juego3d/mascotas/zarpamiel/efectos'); TAU = 2*math.pi
def plano(n): y, x = np.mgrid[-1:1:n*1j, -1:1:n*1j]; return x, -y

def dibujitos(n=256):
    """Parte de los dibujitos de Cromante y cambia los suyos: 6 = tajo de tres garras, 10 = terrón, 13 = pasto, 14 = vena de enojo, 15 = mechón."""
    im = np.asarray(Image.open(os.path.join(RAIZ, 'juego3d/mascotas/cromante/efectos/dibujitos.png')).convert('RGBA')).astype(float)/255; x, y = plano(n); un = np.ones_like(x); r = np.hypot(x, y); fin = np.clip((1 - r)/.08, 0, 1)
    def pone(k, lu, al): f, c = divmod(k, 4); im[f*n:(f + 1)*n, c*n:(c + 1)*n, :3] = np.clip(lu, 0, 1)[..., None]; im[f*n:(f + 1)*n, c*n:(c + 1)*n, 3] = np.clip(al, 0, 1)
    # tres garras en diagonal
    al = np.zeros_like(x); d = (x + y)/2**.5; e = (x - y)/2**.5
    for i, (o, L) in enumerate(((-.36, .66), (0, .88), (.36, .66))): u = np.clip((d + L)/(2*L), 0, 1); w = .115*np.sin(np.pi*u)**.7; al = np.maximum(al, np.clip((w - np.abs(e - o - .05*np.sin(u*3)))/.022, 0, 1)*(np.abs(d) < L))
    pone(6, un, np.maximum(al, borra(al, 8)*.45)*fin)
    # un terrón: facetas y migas
    az = np.random.RandomState(4); P = [(.72*az.uniform(.80, 1.05)*math.cos(TAU*(i + az.uniform(-.2, .2))/9), .66*az.uniform(.80, 1.05)*math.sin(TAU*(i + az.uniform(-.2, .2))/9)) for i in range(9)]
    def te(c): c.move_to(*P[0]); [c.line_to(*p) for p in P[1:]]; c.close_path(); c.fill()
    a = lienzo(n, te); pone(10, .50 + .36*(y*.6 - x*.35 + .3) + .26*(nube(n, 7, 7, 8) - .5) + .12*(nube(n, 21, 21, 9) - .5), a)
    # una hoja de pasto doblada
    yy = np.clip((y + .85)/1.7, 0, 1); cx = -.22 + .62*yy**2; w = .15*np.sqrt(np.clip(yy*6, 0, 1))*(1 - yy)**.75; q = np.clip(1 - np.abs(x - cx)/np.maximum(w, 1e-3), 0, 1); pone(13, .62 + .34*yy + .25*(x < cx) - .10, np.clip(q*5, 0, 1)*(np.abs(y) < .85))
    # la vena de enojo
    def ve(c):
        c.set_line_width(.17)
        for i in range(4): c.save(); c.rotate(i*TAU/4 + .12); c.move_to(.13, .74); c.curve_to(.16, .30, .30, .16, .74, .13); c.stroke(); c.restore()
    a = lienzo(n, ve); pone(14, un, np.maximum(a, borra(a, 6)*.4))
    # un mechón de pelo: cinco hebras que salen de un punto
    def me(c):
        for i, (o, L) in enumerate(((-.42, .62), (-.20, .86), (.02, .96), (.22, .80), (.44, .58))):
            X = o*1.15; Y = -.80 + L*1.55; c.move_to(-.10 + o*.12, -.80); c.curve_to(-.10 + o*.5, -.80 + L*.6, X - .05, Y - L*.4, X + .12, Y); c.curve_to(X + .02, Y - L*.5, o*.5 + .10, -.80 + L*.5, .10 + o*.12, -.80); c.close_path(); c.fill()
    a = lienzo(n, me); pone(15, .62 + .30*(y + .2) + .30*(nube(n, 30, 3, 5) - .5), a)
    Image.fromarray(b8(im)).save(os.path.join(SAL, 'dibujitos.png')); print('dibujitos', im.shape)

def formas():
    m = Suave('formas', 5); m.jit, m.jit_p = 0, 0; m.material('Piedra', (.52,)*3, alfa=.7); BE.plano(m, 'Mesa'); quedan = []
    def nueva(n): m.pieza(n, (0, 0, 0)); quedan.append(n); m.en(n)
    def tono(az, p, alto): return V(1, 1, 1)*np.clip(.86 + .16*alto + az.uniform(-.08, .08), 0, 1)
    for j in range(3):          # el color lo pone cada uno (café o verde): acá va solo la luz
        nueva(f'Terron_{j + 1}'); az = np.random.RandomState(90 + j); P = az.normal(0, 1, (12, 3)); P = P/np.linalg.norm(P, axis=1)[:, None]*az.uniform(.72, 1.05, (12, 1))*.5*(1, .80, .92)
        for t in casco(P): q = P[list(t)]; nn = uni(np.cross(q[1] - q[0], q[2] - q[0])); m.cara(q, nn, tono(az, q.mean(0), nn[1]), 'Piedra')
    nueva('Monticulo'); az = np.random.RandomState(12); k = 12; G = []          # la tierra que se levanta: una loma quebrada en placas
    ra = [az.uniform(.86, 1.12) for _ in range(k)]; an = [TAU*(i + az.uniform(-.25, .25))/k for i in range(k)]
    for y, f in ((-.10, 1.12), (.05, .92), (.19, .66), (.28, .34), (.31, .05)): G.append(np.array([(math.cos(a)*r_*f*.55, y + az.uniform(-.022, .022)*(f < 1), math.sin(a)*r_*f*.55) for a, r_ in zip(an, ra)]))
    for i in range(len(G) - 1):
        for a in range(k):
            b = (a + 1) % k; q = np.array([G[i][a], G[i][b], G[i + 1][b], G[i + 1][a]])
            for t in ((0, 2, 1), (0, 3, 2)): p = q[list(t)]; nn = uni(np.cross(p[1] - p[0], p[2] - p[0])); p = p if nn @ (p.mean(0)*(1, 0, 1) + V(0, .1, 0)) > 0 else p[::-1]; nn = nn if nn @ (p.mean(0)*(1, 0, 1) + V(0, .1, 0)) > 0 else -nn; m.cara(p, nn, tono(az, p.mean(0), nn[1]*.6), 'Piedra')
    BE.escribe(m, quedan, os.path.join(SAL, 'formas.glb'))

if __name__ == '__main__':
    os.makedirs(SAL, exist_ok=True)
    for q in sys.argv[1:] or ['dibujitos', 'formas']: globals()[q]()
