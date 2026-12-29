"""golden_retriever_hembra_poses.py: las posturas del boceto de la Golden Retriever hembra, sus caras y sus efectos (la enredadera del póster, el hoyo, las flores que salen)."""
import golden_retriever_hembra as H
from golden_retriever_hembra import *
from golden_retriever_hembra import G
import golden_retriever_hembra_ropa as R
PZ = lambda x, z, g=0, y=0.0, talon=0, inc=0: pie(x, y, z, talon, g, inc)

# ============================================================================== posturas de pie, una por clase
def quieta():
    """Parada como en el juego, con el bastón plantado al lado y la cadera a un costado."""
    Q, a = baston_en(-.620, .285, (-.05, .02), .86); return dict(traje='chaman', p=con(**QUIETA, manoI=ase(-1, Q, a, (.35, .05, .95), .95, polo=(.9, -.6, -.5)), manoD=man((.545, .790, .190), (-.45, .30, .84), (.30, -.92, .25), .16)), viento=V(.05, 0, -.08), arma=1)
def guardiana():
    Q, a = baston_en(-.625, .255, (-.04, .02), .86); return dict(gorguera=.80, traje='guardian', p=con(**QUIETA, manoI=ase(-1, Q, a, (.35, .05, .95), .95, polo=(.9, -.6, -.5)), manoD=ase(1, V(.520, .905, .330), (0, .05, 1), (0, -1, .05), .95, polo=(1.0, -.3, -.6))), viento=V(.05, 0, -.10), arma=1)
def rastreadora():
    Q, u = V(-.250, .800, .400), uni(V(.70, .60, .20)); return dict(gorguera=.60, traje='rastreador', p=con(**QUIETA, manoI=ase(-1, Q, u, (.42, -.60, .62), .95, polo=(1.0, -.2, -.7)), manoD=ase(1, Q + u*.430, u, (-.55, .62, .55), .80, polo=(1.0, -.9, .1))), viento=V(.05, 0, -.10), arma=(Q, u))
POSES = dict(quieta=quieta, guardiana=guardiana, rastreadora=rastreadora)
