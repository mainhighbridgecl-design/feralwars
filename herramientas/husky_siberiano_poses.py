"""husky_siberiano_poses.py: las posturas del boceto del Husky siberiano y sus efectos."""
from husky_siberiano import *
import husky_siberiano as H, husky_siberiano_ropa as R
from husky_siberiano_ropa import *
PZ = lambda x, z, g=0, y=0.0, talon=0, inc=0: pie(x, y, z, talon, g, inc)
PLANTADO = dict(pieD=PZ(.060, .050, 18), pieI=PZ(-.060, -.020, -26))

def en_mano(l, k=.105, n=None):
    """El shuriken, entre los dedos y el pulgar."""
    def f(E): Q, t, d = E.agarre(l); return Q + d*k, (uni(t) if n is None else uni(n))
    return f
def quieto():
    """Parado como en el juego: la espada al hombro y un shuriken entre los dedos. Se hace el que no le importa."""
    a = uni(V(-.20, .74, -.60)); Q = V(-.500, 1.010, .330); return dict(traje='ninja', gorguera=False, p=con(giro=(1, 6, 0), torso=(0, 4, -2), cabeza=(-2, 0, 4), manoI=ase(-1, Q, a, (.55, .10, .80), .95, polo=(1.0, -.5, -.5)), manoD=man((.600, .905, .260), (-.35, .75, .55), (.35, -.10, .93), .62, 'R', polo=(1.0, -.5, -.6)), **PLANTADO), viento=V(-.06, .02, -.06), arma=a, mira=V(-.9, -.3, .2), shuriken=en_mano('D', .135, V(.30, .10, 1)))
def desarmado(): d = quieto(); d['p'] = con(d['p'], manoI=BASE['manoI'], manoD=BASE['manoD']); d.pop('arma'); d.pop('shuriken'); return d
def llama(l='D', k=1.0, alto=.13):
    """Un secreto que se le escapa: una llamita de aurora sobre la palma."""
    def f(m, E):
        Q, t, d = E.agarre(l); c = Q + Y*alto; m.pieza('Secreto', (0, 0, 0)); az = random.Random(31)
        for q, mt in enumerate(AM): P = [c + V(math.cos(t_*5.2 + q*1.57)*(.050 + .020*math.sin(t_*7))*(1 - t_*.75), .30*t_ - .03 + .02*q, math.sin(t_*5.2 + q*1.57)*.050*(1 - t_*.75))*k for t_ in np.linspace(0, 1, 15)]; m.tubo(P, [(.030*math.sin(math.pi*min(1, .12 + u))**.7*(1 - .8*u) + .002)*k for u in np.linspace(0, 1, 15)], V(1, 1, 1), mt, n=6, aplana=1.6, jit=0)
        for i in range(12): a_ = az.uniform(0, 6.28); r = az.uniform(.06, .17); m.gema(c + V(math.cos(a_)*r, az.uniform(-.02, .38), math.sin(a_)*r)*k, Y, .0090*k, .018*k, V(1, 1, 1), 'Brillo' if i % 3 else AM[i % 4], n=4)
    return f
def brujo():
    """Con el patín plantado al lado y un secreto en la palma, a punto de contártelo."""
    Q, a = baston_en(-.640, .270, (-.04, .03)); return dict(traje='brujo', gorguera=False, p=con(giro=(1, -4, 0), torso=(1, 0, 0), cabeza=(-1, 3, -4), manoI=ase(-1, Q, a, (.35, .05, .95), .95, polo=(1.0, -.5, -.5)), manoD=man((.560, 1.010, .330), (.86, .16, -.20), (.30, .12, 1), .18, 'R', polo=(1.0, -.6, -.5)), **PLANTADO), viento=V(.05, 0, -.10), arma=a, mira=V(-.97, 0, .25), gesto=dict(sonrisa=1.15), extra=[llama()])
def berserker():
    """Un hacha al hombro y la otra colgando. La lengua afuera: para él esto es un paseo."""
    a = uni(V(-.34, .62, -.70)); Q = V(-.520, 1.020, .310); b = uni(V(.10, -.30, .95)); Q2 = V(.660, .760, .180)
    return dict(traje='berserker', gorguera=.8, p=con(giro=(3, 5, 0), torso=(2, 4, -2), cabeza=(0, -4, 3), manoI=ase(-1, Q, a, (.55, .10, .80), .95, polo=(1.0, -.5, -.5)), manoD=ase(1, Q2, b, (.10, -.95, -.3), .95, polo=(1.0, -.4, -.8)), pieD=PZ(.090, .070, 22), pieI=PZ(-.090, -.030, -30)), viento=V(.04, 0, -.08), arma=a, mira=V(-.86, -.30, .30), arma2=b, mira2=V(.15, -1, -.2), gesto=dict(boca='abierta', lengua=1.0, sonrisa=1.2))
POSES = dict(quieto=quieto, desarmado=desarmado, brujo=brujo, berserker=berserker)
