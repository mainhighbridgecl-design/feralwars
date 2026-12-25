"""Las posturas quietas de la lámina de diseño de la Pulga luchadora (reposo, guardia, bíceps, patada, resortera, dormida y seis caras).

python3 herramientas/pulga_posturas.py salida.glb      hornea cada postura con su capa ya asentada (veinte segundos)
"""
import os, sys
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI)
from pulga_actor import *
import pulga as C
def pata(x, y, z=0.0, talon=-30, punta=-5, rod=(0, 0), giro=0, en='cuerpo'): return dict(p=(x, y, z), talon=talon, giro=giro, en=en, punta=punta, rod=rod)
AB = {'1D': mano((.40, 1.02, -.04), 'cuerpo', (.75, .65, .1), (0, 0, 1), (.4, 0, -1), 0), '1I': mano((-.40, 1.02, -.04), 'cuerpo', (-.75, .65, .1), (0, 0, 1), (-.4, 0, -1), 0), '2D': mano((.345, .66, -.01), 'cuerpo', (1, -.1, .1), (0, 0, 1), (.3, 0, -1), 0), '2I': mano((-.345, .66, -.01), 'cuerpo', (-1, -.1, .1), (0, 0, 1), (-.3, 0, -1), 0)}
cr = lugar('cabeza', C.HC + V(-.02, .235, -.185))
PA_ = con(raiz=(0, .42, 0), girar=(-80, 0, 0), cadg=(-6, 0, 0), panza=(6, 0, 0), pecho=(8, 0, 0), cab=(64, 0, 0), cabp=(0, 0, .02), parp=(.05, .05), ceno=(20, 20), cejas=((-.004, 16), (-.004, 16)), boca=15, pies=dict(D=pata(-.125, -.135, -.10), I=pata(.125, -.135, -.10)), manos=AB, gaster=(28, 0), viento=(0, 0, -9), roncha=dict(en=lugar('cabeza', C.HC + V(-.03, .19, -.46), ejes((0, .12, 1), (-.85, -.45, .1)), 1.25), brazos=dict(D=cr, I=cr), cara='grito'))
RES = con(cad=(0, -.07, .16), cadg=(34, 0, 0), panza=(6, 0, 0), pecho=(4, 0, 0), cab=(2, 0, 0), parp=(.05, .05), ceno=(20, 20), cejas=((-.004, 16), (-.004, 16)), boca=4, pies=dict(D=pie(.06, 0, .10, giro=10, talon=-8), I=pie(-.06, 0, -.05, talon=0, giro=-10)),
    manos={'1D': mano((.30, .58, .50), 'mundo', (0, -.2, 1), None, None, 1), '1I': mano((-.30, .80, .56), 'mundo', (0, .3, 1), None, None, 1), '2D': mano((.24, .50, .36), 'mundo', (0, .1, 1), None, None, 1), '2I': mano((-.22, .60, .44), 'mundo', (0, .2, 1), None, None, 1)},
    tirante=lugar('mundo', (0, .28, -.92), (30, 0, 0)), roncha=dict(en=lugar('mundo', (-.02, .02, -1.12), (-30, 0, 0), 1.45), brazos=dict(D=lugar('Tirante', B.TIR + V(.030, 0, -.02)), I=lugar('Tirante', B.TIR + V(-.030, 0, -.02))), cara='puchero', ojos='cierra', patas=(-24, -24)), gaster=(26, 0), viento=(.6, .4, -4.5))
DU = con(cad=(0, -.255, -.06), cadg=(-40, 0, 0), panza=(6, 0, 0), pecho=(4, 0, 0), cab=(-14, -10, 14), cabp=(0, 0, .01), paz=1.0, cejas=((.004, -8), (.004, -8)), boca=6, pies=dict(D=pie(.05, 0, .44, giro=16, talon=-38), I=pie(-.02, 0, .30, giro=-22, talon=-6)), gaster=(30, 0), panzon=1.10,
    manos={'1D': mano((.150, 1.10, -.150), 'cuerpo', (-.7, .5, -.3), None, (1, .5, .1), .1), '1I': mano((-.150, .740, .165), 'cuerpo', (.9, -.15, .1), (0, 0, -1), None, .15), '2D': mano((.100, .670, .160), 'cuerpo', (-.9, .1, .1), (0, 0, -1), None, .15), '2I': mano((-.330, .30, .02), 'mundo', (-.4, -.8, .5), None, None, .1)}, roncha=dict(en=lugar('pecho', (.02, .800, .135), ejes((0, .55, .85), (-.35, -.6, .75)), 1.2), ojos='cierra', cara='muda', brazos=dict(D=(.05, -.03, .02), I=(-.05, -.03, .02))))
DU = con(DU, manos={'1D': mano((.170, 1.04, -.130), 'pecho', (-.75, .5, -.2), None, (1, .5, .1), .1), '1I': mano((-.110, .745, .160), 'pecho', (.95, -.10, .1), (0, 0, -1), (-1, -.4, .3), .15), '2D': mano((.110, .665, .155), 'pecho', (-.95, .1, .1), (0, 0, -1), (1, -.4, .3), .15), '2I': mano((-.40, .14, .10), 'mundo', (-.5, -.7, .5), None, None, .1)})
GU = con(cad=(0, -.085, -.01), cadg=(16, 0, 0), panza=(6, 6, 0), pecho=(6, 12, 0), cab=(4, 0, 0), cabp=(0, 0, .03), parp=(.10, .10), bajo=(.35, .35), ceno=(16, 16), cejas=((-.004, 14), (-.004, 14)), mira=(0, 4), pies=dict(D=pie(.05, 0, .16, giro=14), I=pie(-.07, 0, -.14, talon=16, giro=-24)),
    manos={'1D': mano((.270, .830, .290), 'cuerpo', (.05, .62, .78), (-.55, .1, .75), (1, -.6, -.2), .12), '1I': mano((-.360, .900, .180), 'cuerpo', (-.10, .75, .60), (.5, .1, .75), (-1, -.6, -.2), .12), '2D': mano((.190, .640, .250), 'cuerpo', (-.25, .35, .9), (-.8, .2, .1), (1, -.5, -.3), .9), '2I': mano((-.200, .640, .200), 'cuerpo', (.25, .35, .9), (.8, .2, .1), (-1, -.5, -.3), .9)}, gaster=(10, 0))
BI = con(cad=(0, .03, 0), cadg=(-6, 0, 0), pecho=(-12, 0, 0), cab=(-4, -16, 0), parp=(.45, .45), cejas=((.006, 4), (.012, -6)), mira=(-10, 0), pies=dict(D=pie(.05, 0, .02, giro=20), I=pie(-.05, 0, .02, giro=-20)),
    manos={'1D': mano((.285, 1.02, .02), 'cuerpo', (-.45, .75, .1), (-.8, -.4, 0), (1, .1, 0), 1.0), '1I': mano((-.285, 1.02, .02), 'cuerpo', (.45, .75, .1), (.8, -.4, 0), (-1, .1, 0), 1.0), '2D': mano((.205, .800, .175), 'cuerpo', (-.35, .85, .1), (-.8, -.4, 0), (1, -.2, .1), 1.0), '2I': mano((-.205, .800, .175), 'cuerpo', (.35, .85, .1), (.8, -.4, 0), (-1, -.2, .1), 1.0)}, gaster=(16, 0), viento=(0, .3, -1.2), roncha=dict(cara='grito', ojos='feliz', brazos=dict(D=(.03, .06, .01), I=(-.03, .06, .01))))
R = con(pecho=(-5, 0, 0))
POSES = {
 'Reposo': (con(R, cab=(-3, -4, 0), cejas=((0, 6), (.010, -6)), parp=(.28, .22), mira=(-4, 0)), [(-30, 5, 4.2, 0, .75, 0)]), 'Guardia': (GU, [(-34, 5, 4.2, 0, .72, 0)]), 'Biceps': (BI, [(-20, 5, 4.2, 0, .75, 0)]), 'Patada': (PA_, [(-62, 4, 4.4, 0, .85, 0)]), 'Resortera': (RES, [(-52, 8, 4.4, 0, .55, -.35)]), 'Duerme': (DU, [(-40, 10, 3.6, 0, .45, 0), (-88, 5, 3.6, 0, .45, 0)]),
 'Rabia': (con(R, parp=(.12, .12), bajo=(.6, .6), ceno=(26, 26), cejas=((-.010, 22), (-.010, 22)), boca=5, cab=(8, 0, 0), pup=.8, cresta=1.35, antenas=((-20, -20), (-20, -20)), roncha=dict(cejas=(0, -18), cara='puchero')), []),
 'Feliz': (con(R, feliz=1.0, boca=12, cejas=((.012, -8), (.012, -8)), roncha=dict(ojos='feliz', cara='grito')), []),
 'Susto': (con(R, parp=(-.35, -.35), bajo=(-.2, -.2), ceno=(0, 0), pup=.45, abre=1.16, cejas=((.030, -10), (.030, -10)), boca=20, antenas=((10, 26), (10, 26)), cresta=1.5, roncha=dict(cara='grito', cejas=(.010, -10))), []),
 'Pena': (con(R, parp=(.34, .34), bajo=(.1, .1), ceno=(-18, -18), cejas=((.010, -22), (.010, -22)), agua=1.0, pup=1.15, antenas=((-46, -20), (-46, -20)), cab=(8, 0, 6), roncha=dict(cara='puchero', agua=1.0, cejas=(.006, -16))), []),
 'Mareo': (con(R, mareo=1.0, parp=(-.3, -.3), boca=14, lengua=.9, cab=(4, 0, 14), antenas=((20, 20), (-20, 10)), roncha=dict(cara='muda')), []),
 'Presume': (con(R, cab=(-6, -10, 0), parp=(.45, .50), cejas=((.002, 2), (.016, -10)), mira=(-12, 4), ceno=(4, -4)), [])}

def hornea(ruta, tiempo=1.6):
    """Un .glb con cada postura quieta: deja correr la tela y lo que cuelga hasta que se calman."""
    import pulga_actor as A
    m = C.construir(con_clips=False, fx=False); m.clips.clear(); a = A.Actor(m); a.T = 4.0; r = A.Resortes(a)
    for n, (q, _) in POSES.items():
        r.reinicia()
        for i in range(int(tiempo*120)): o = r.paso(q, 0.0, 1/120)
        m.clip(n, .1, lambda t, o=o: o, 30)
    return C.guardar(m, ruta)
if __name__ == '__main__': print(hornea(os.path.abspath(sys.argv[1])))
