"""labrador_luna_poses.py: las posturas del boceto del Labrador nuevo y sus efectos."""
from labrador_luna import *
import labrador_luna as L, labrador_luna_ropa as R
PZ = lambda x, z, g=0, y=0.0, talon=0, inc=0: pie(x, y, z, talon, g, inc)
PLANTADO = dict(pieD=PZ(.060, .060, 20), pieI=PZ(-.060, -.010, -26))
def palma(l='D', alto=.20, k=.05):
    def f(E): Q, t, d = E.agarre(l); return Q + Y*alto + Z*k
    return f
def brujo():
    """Con el báculo plantado y una sombra en la palma. Se relame: ya le dio hambre."""
    Q, a = baston_en(-.845, .330, (-.03, .02), 1.08); return dict(traje='brujo', p=con(giro=(1, -4, 0), torso=(0, 0, 0), cabeza=(-2, 4, -4), manoI=ase(-1, Q, a, (.35, .05, .95), .95, polo=(1.0, -.5, -.5)), manoD=man((.760, 1.120, .380), (.86, .16, -.20), (.30, .12, 1), .18, 'R', polo=(1.0, -.6, -.5)), **PLANTADO), viento=V(.05, 0, -.10), arma=a, extra=[R.orbe(palma())], gesto=dict(relame=1.0, sonrisa=1.15))
def chaman():
    """El tambor a la espalda, la raíz plantada y el sonajero en alto."""
    Q, a = baston_en(-.845, .330, (-.03, .02), 1.08); b = uni(V(.22, 1, .10)); return dict(traje='chaman', p=con(giro=(1, -4, 0), torso=(0, 0, 0), cabeza=(-1, 3, 4), boca=13, manoI=ase(-1, Q, a, (.35, .05, .95), .95, polo=(1.0, -.5, -.5)), manoD=ase(1, V(.800, 1.360, .420), b, (-.35, .05, .95), .95, polo=(1.0, -.7, -.4)), **PLANTADO), viento=V(.05, 0, -.10), arma=a, arma2=b, gesto=dict(boca='abierta', sonrisa=1.1))
def rastreador():
    """El trabuco al hombro y la lupa lista: algo huele bien."""
    Q, u = V(-.700, 1.300, .330), uni(V(-.20, .90, -.42)); b = uni(V(.10, 1, .12)); return dict(traje='rastreador', p=con(giro=(1, -4, 0), torso=(0, 0, 0), cabeza=(2, 6, -3), manoI=ase(-1, Q, u, (.35, .10, .95), .95, polo=(1.0, -.7, -.3)), manoD=ase(1, V(.740, 1.260, .470), b, (-.35, .05, .95), .95, polo=(1.0, -.6, -.5)), **PLANTADO), viento=V(.05, 0, -.10), arma=u, arma2=b, gesto=dict(relame=1.0))
POSES = dict(solo=solo, brujo=brujo, chaman=chaman, rastreador=rastreador)
