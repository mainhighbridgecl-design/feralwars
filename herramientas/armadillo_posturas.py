"""Las posturas quietas de la lámina de diseño del Armadillo caballero (reposo, guardia, montado, bola, la lengua, dormido y las caras).

python3 herramientas/armadillo_posturas.py salida.glb      hornea cada postura con lo que cuelga ya calmado
"""
import os, sys
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI)
from armadillo_actor import *
import armadillo as C
AD = lambda dy=0.0, dx=0.0: ejes((dx, dy, 1), (1, 0, 0))          # un palo acostado que apunta hacia adelante (el pendón queda para arriba)
R = con(cab=(-3, -8, 0), pecho=(-3, 0, 0), parp=(.24, .30), cejas=((.004, 2), (.012, -8)), mira=(-6, 0), bigote=(4, 6), lanza=lugar('mundo', (.800, .605, .360), ejes(Y, (.15, 0, 1))),
        manos=dict(I=mano((-.640, .800, .400), 'cuerpo', (.52, -.10, .72), (.72, 0, -.60), (-1, -.4, -.3), .75)), miga=dict(en=lugar('mundo', (-.94, 0, .70), (0, 14, 0)), cab=(-4, -8, 0), brazos=dict(D=(.02, -.10, .06), I=(-.02, -.10, .06))))
GU = con(cad=(0, -.07, -.02), cadg=(10, 0, 0), panza=(4, 10, 0), pecho=(6, 14, 0), cab=(4, -4, 0), cabp=(0, 0, .03), visera=.0, parp=(.10, .10), bajo=(.40, .40), ceno=(18, 18), cejas=((-.004, 14), (-.004, 14)), bigote=(12, 10), pies=dict(D=pie(.06, 0, -.22, talon=14, giro=26), I=pie(-.05, 0, .22, giro=-6)), cola=(26, 0, 20, 0),
         lanza=lugar('cuerpo', (.44, 1.02, .34), ejes((-.22, .02, 1), (-1, 0, 0))), manos=dict(D=agarra('D', .0, 6, codo=(1, -.5, -.9)), I=mano((-.36, 1.02, .56), 'cuerpo', (.90, .12, .25), (.20, 0, -1), (-1, -.5, .1), .8)), miga=dict(en=lugar('mundo', (-1.02, 0, -.05), (0, 0, 0)), parp=(.2, .2), cejas=(-.004, 12), brazos=dict(D=(.05, .02, .12), I=(-.05, .02, .12))))
MO = con(raiz=(0, .145, -.06), cadg=(4, 0, 0), panza=(8, 0, 0), pecho=(12, 0, 0), cab=(2, 0, 0), cabp=(0, 0, .04), visera=1.0, cola=(44, 0, 34, 0), bigote=(-14, -10), orejas=((40, 0), (40, 0)), viento=(0, 0, -7),
         pies=dict(D=pata(.02, .275, -.36, talon=74, punta=-30, rod=(.5, .2)), I=pata(-.02, .245, -.40, talon=78, punta=-30, rod=(.5, .2))), lanza=lugar('cuerpo', (.47, 1.00, .20), ejes((-.16, -.03, 1), (-1, 0, 0))), manos=dict(D=agarra('D', .0, 6, codo=(1, -.4, -1)), I=mano((-.50, 1.06, .50), 'cuerpo', (.86, .12, .35), (.30, 0, -1), (-1, -.5, .1), .8)),
         miga=dict(en=lugar('mundo', (0, 0, .10), (0, 0, 0)), alto=.045, incl=(2, 0, 0), cab=(-2, 0, 0), parp=(.34, .34), cejas=(-.003, 14), boca='seria', antenas=((64, 26), (64, 26)), brazos=dict(D=(.095, .350, -.08), I=(-.095, .350, -.08)), patas=pasitos(.12, .20, .06)))
BO = con(bola=1.0, **rodar(0, 0, 18), pluma=-2, viento=(0, 0, -3), lanza=lugar('mundo', (1.30, .605, -.30)), escudo=lugar('mundo', (1.02, .36, -.20), ejes((.10, 1, -.32), (.2, .3, 1))), miga=dict(en=lugar('mundo', (0, 1.205, -.02), (0, 0, 0)), alto=.01, cab=(6, 0, 0), parp=(.30, .30), antenas=((20, 16), (20, 16)), brazos=dict(D=(.15, .03, .02), I=(-.15, .05, .02)), patas={('D', 1): (.0, -.035, .0), ('I', 1): (0, -.035, 0), ('D', 2): (0, -.030, 0), ('I', 2): (0, -.030, 0)}))
LE = con(cad=(0, -.03, -.10), cadg=(-8, 0, 0), panza=(-4, 0, 0), pecho=(-8, 0, 0), cab=(10, -12, 0), cabp=(0, 0, -.03), parp=(-.35, -.35), bajo=(-.1, -.1), ceno=(-14, -14), pup=.62, abre=1.12, cejas=((.026, -18), (.026, -18)), mira=(-14, -14), boca=22, bigote=(-20, -14), orejas=((-14, 26), (-14, 26)), pies=dict(D=pie(.03, 0, .02, giro=16), I=pie(-.03, 0, .02, giro=-16)),
         lame=dict(a=lugar('micabeza', (.0, .115, .050)), k=1.0, sube=.05, mano=1), lanza=lugar('mundo', (1.02, .605, -.10)), escudo=lugar('mundo', (.98, .37, .22), ejes((.0, 1, -.30), (.3, .3, 1))), manos=dict(D=agarra('D', .0, 90, en='lengua', al_reves=True, r=.02, codo=(1, -.3, -.3)), I=mano((-.74, 1.30, .30), 'cuerpo', (-.45, .85, .25), (.45, 0, .9), (-1, -.7, -.2), .02)),
         jura=dict(en=lugar('miga', (-.40, .62, .10), (-4, 10, 0), .95), abre=1.0), miga=dict(en=lugar('mundo', (-.16, 0, 1.44), (0, -22, 0), 1.0), parp=(.52, .52), cab=(-2, 0, 0), cejas=(-.004, 14), brazos=dict(D=lugar('jura', (.21, .0, .0)), I=lugar('jura', (-.21, .0, .0)))))
DU = con(raiz=(0, -.445, 0), girar=(-80, 0, 0), eje=tuple(CO), cadg=(8, 0, 0), panza=(6, 0, 0), pecho=(6, 0, 0), cab=(44, -10, 0), cabp=(0, 0, .02), paz=1.0, boca=9, lengua=.6, cejas=((.006, -10), (.006, -10)), bigote=(-6, 6), orejas=((-6, 20), (10, 6)), cola=(-50, 26, -10, 0), pies=dict(D=pata(.04, .30, .30, talon=20, punta=8, rod=(.4, 0)), I=pata(-.06, .22, .34, talon=28, punta=8, rod=(.5, 0))),
         lanza=lugar('mundo', (1.12, .055, -.30), ejes((.10, 0, 1), (1, 0, 0))), escudo=lugar('mundo', (.94, .36, -.85), ejes((-.1, 1, -.35), (-.25, .3, 1))), manos=dict(D=mano((.300, .960, .470), 'cuerpo', (-.92, .10, .05), (.05, 0, -1), (1, -.4, .4), .1), I=mano((-.62, .74, .20), 'cuerpo', (-.35, -.80, .30), None, (-1, 0, 0), .15)),
         miga=dict(en=lugar('cuerpo', (.0, .800, .455), ejes((0, .10, 1), (0, 1, -.1))), alto=-.060, incl=(0, 0, 0), cab=(16, 10, 6), ojos='cierra', antenas=((-20, 20), (-10, 26)), brazos=dict(D=(.06, -.11, .06), I=(-.06, -.11, .06)), patas={('D', 1): (.02, .02, .02), ('I', 1): (-.02, .02, .02), ('D', 2): (.02, .02, 0), ('I', 2): (-.02, .02, 0)}))
VISTAS = [(-14, 3, 2.7, -.02, 1.72, .12)]
VR, VP = (-30, 5, 6.0, -.06, 1.10, .10), (-14, 3, 2.7, -.02, 1.72, .12)
POSES = {
 'Reposo': (R, [VR, (30, 6, 1.9, .75, .72, .35), (-40, 3, 1.5, -.3, .56, .3), (-14, 4, 2.0, 0, .95, .3)]), 'Guardia': (GU, [(-88, 4, 6.2, 0, 1.05, .30)]), 'Montado': (MO, [(-46, 4, 6.4, 0, 1.05, .15), (-88, 3, 6.6, 0, 1.05, .15), (20, 3, 3.0, .75, .75, .4)]), 'Bola': (BO, [(-34, 8, 4.8, .10, .85, 0)]), 'Lengua': (LE, [(-62, 6, 5.6, -.05, 1.0, .55)]), 'Duerme': (DU, [(-52, 10, 5.2, 0, .72, -.15)]),
 'Clanc': (con(R, visera=1.0, cab=(2, -6, 0), bigote=(-10, -6), miga=dict(cejas=(.012, -6))), []),
 'Rabia': (con(R, parp=(.12, .12), bajo=(.6, .6), ceno=(26, 26), cejas=((-.010, 20), (-.010, 20)), boca=6, cab=(8, 0, 0), pup=.8, bigote=(24, 16), orejas=((38, -6), (38, -6))), []),
 'Feliz': (con(R, feliz=1.0, boca=13, cejas=((.012, -8), (.012, -8)), bigote=(14, 16), orejas=((-8, 10), (-8, 10))), []),
 'Susto': (con(R, parp=(-.35, -.35), bajo=(-.2, -.2), ceno=(0, 0), pup=.45, abre=1.14, cejas=((.030, -12), (.030, -12)), boca=20, bigote=(46, 30), orejas=((-16, 4), (-16, 4))), []),
 'Pena': (con(R, parp=(.34, .34), bajo=(.1, .1), ceno=(-18, -18), cejas=((.012, -24), (.012, -24)), agua=1.0, pup=1.15, bigote=(-34, -40), orejas=((30, 60), (30, 60)), cab=(12, 0, 6), pluma=-8), []),
 'Mareo': (con(R, mareo=1.0, parp=(-.3, -.3), boca=14, lengua=.9, cab=(4, 0, 14), bigote=(-20, 20), orejas=((10, 50), (40, -10))), [])}

def hornea(ruta, tiempo=1.6):
    """Un .glb con cada postura quieta: deja correr lo que cuelga hasta que se calma."""
    import armadillo_actor as A
    m = C.construir(con_clips=False, fx=False); m.clips.clear(); a = A.Actor(m); a.T = 4.0; r = A.Resortes(a)
    for n, (q, _) in POSES.items():
        r.reinicia()
        for i in range(int(tiempo*120)): o = r.paso(q, 0.0, 1/120)
        m.clip(n, .1, lambda t, o=o: o, 30)
    return C.guardar(m, ruta)
if __name__ == '__main__': print(hornea(os.path.abspath(sys.argv[1])))
