"""Posturas del Cangrejo boxeador para las láminas (y de ahí, a los clips)."""
import math
from prismas import *
from cangrejo_actor import *

def T(p, g=(0, 0, 0), s=1.0): return dict(p=p, g=g, s=s)
#          muñeca                 eje del guante        hacia dónde mira
D0, I0 = golpe((.455, .432, .462), (.10, .93, .30), (.02, 0, 1), 'cuerpo'), golpe((-.408, .418, .392), (-.14, .95, .20), (.05, 0, 1), 'cuerpo')
GUARDIA = dict(girar=(-2, 0, 0), brazos=dict(D=D0, I=I0), mira=(0, 0), parp=(.30, .06), ceno=(12, 14), bajo=(.35, .20), cejas=((-.004, 18), (.004, 16)), tallos=((4, 0), (2, 2)), boca=3, caras='AA')
RETRATO = con(GUARDIA, raiz=(.01, .008, .015), girar=(-3, -9, 3), brazos=dict(D=golpe((.500, .456, .520), (.16, .92, .28), (-.22, 0, 1), 'cuerpo'), I=golpe((-.430, .398, .372), (-.24, .94, .14), (-.18, 0, 1), 'cuerpo')), mira=(-13, 1), parp=(.30, -.02), ceno=(14, 13), cejas=((-.006, 20), (.010, 10)), tallos=((6, 2), (0, 8)), boca=5,
              pies={'D0': pie(x=.02, z=.05, giro_=6), 'I0': pie(x=-.01, z=-.01)}, cam=dict(gira=(4, -14, 0), cab=(-4, -10, 6)))
FRENTE = con(GUARDIA)

CARAS = dict(
    contento=con(GUARDIA, girar=(-5, 0, 4), feliz=(1, 1), boca=15, cejas=((.016, -8), (.016, -8)), tallos=((-4, 6), (-4, 6)), caras='DD', cam=dict(cab=(-8, 0, -10))),
    estudia=con(GUARDIA, girar=(5, -8, -4), mira=(14, 1), parp=(.52, .22), ceno=(6, 14), bajo=(.7, .8), cejas=((-.010, 6), (.018, -4)), tallos=((14, -10), (-2, 6)), boca=-5, caras='AA', cam=dict(cab=(6, 18, 0))),
    furioso=con(GUARDIA, girar=(9, 0, 0), ceno=(28, 28), parp=(.20, .16), bajo=(.35, .35), pup=.80, cejas=((-.020, 30), (-.020, 30)), tallos=((16, 3), (16, 3)), boca=-4, caras='AB', cam=dict(cab=(-10, 0, 0))),
    sorpresa=con(GUARDIA, girar=(-9, 0, 0), abre=(1.16, 1.16), parp=(-.28, -.28), pup=.50, cejas=((.034, -16), (.034, -16)), tallos=((-10, 10), (-10, 10)), boca=18, caras='BB', cam=dict(cab=(-12, 0, 8), sube=(0, .02, 0))),
    mareado=con(GUARDIA, girar=(2, 0, 9), brazos=dict(D=golpe((.520, .345, .400), (.30, .92, .20), (0, 0, 1), 'cuerpo'), I=golpe((-.520, .335, .390), (-.30, .92, .20), (0, 0, 1), 'cuerpo')), mareo=1.0, parp=(-.05, -.05), boca=11, lengua=1.0, cejas=((.012, -16), (.004, 12)), tallos=((4, -20), (8, 24)), caras='CC', cam=dict(gira=(0, 0, 14), cab=(8, 0, 18))),
    nocaut=con(GUARDIA, girar=(-8, 5, -10), brazos=dict(D=golpe((.520, .345, .400), (.30, .92, .20), (0, 0, 1), 'cuerpo'), I=golpe((-.520, .335, .390), (-.30, .92, .20), (0, 0, 1), 'cuerpo')), parp=(1, 1), equis=1.0, boca=14, lengua=1.0, cejas=((.012, -18), (.012, -18)), tallos=((10, 34), (6, 30)), caras='CC', cam=dict(gira=(-6, 0, 0), cab=(14, 0, 0))))

ACCIONES = dict(
    jab=con(GUARDIA, raiz=(-.02, -.012, .13), girar=(6, -24, -2), brazos=dict(D=golpe((.300, .455, .985), (-.04, .34, .94), (.10, .94, -.30)), I=golpe((-.345, .425, .345), (-.05, .97, .15), (.1, 0, 1), 'cuerpo')), mira=(4, 0), parp=(.24, .12), ceno=(24, 24), cejas=((-.014, 26), (-.010, 24)), tallos=((14, 0), (12, 2)), boca=12, caras='BA',
            guantes=dict(D=(1.10, .98)), corona=dict(D=.62), peina=dict(D=(0, .10, -.40)), pies={'D0': pie(z=.10, x=.01), 'I0': pie(z=.05), 'D3': pie(z=.03, talon=26), 'I3': pie(z=.04, talon=30), 'I2': pie(z=.03, talon=14)}, cam=dict(gira=(14, 0, 0), cab=(-10, 0, 0), antD=(-20, 0, 0), antI=(-20, 0, 0)), fx=dict(FxEstrella0=T((.280, .560, 1.375), (0, 0, 14), 1.0))),
    gancho=con(GUARDIA, raiz=(.02, .085, .05), girar=(-17, 26, 5), brazos=dict(I=golpe((-.165, .800, .470), (.06, .98, .12), (.10, 0, 1)), D=golpe((.470, .340, .300), (.30, .92, .20), (0, 0, 1), 'cuerpo')), mira=(0, 16), parp=(.10, .02), ceno=(22, 20), cejas=((-.004, 24), (.0, 20)), tallos=((-8, 4), (-8, 10)), boca=16, caras='AB',
               guantes=dict(I=(1.12, .94)), corona=dict(I=1.05), peina=dict(I=(.10, -.75, 0)), pies={'D0': pie(y=.09, z=.02, talon=34), 'I0': pie(y=.13, z=.03, talon=42), 'D1': pie(talon=14), 'I1': pie(talon=16, y=.01), 'I2': pie(talon=12)}, cam=dict(gira=(-16, 0, 0), cab=(-14, 0, 0))),
    cubre=con(GUARDIA, raiz=(0, -.045, -.03), girar=(8, 0, 0), brazos=dict(D=golpe((.178, .300, .580), (-.05, .99, .02), (.02, 0, 1)), I=golpe((-.178, .292, .570), (.05, .99, .02), (-.02, 0, 1))), mira=(0, 0), parp=(.46, -.10), ceno=(4, -8), bajo=(.5, .1), abre=(.95, 1.06), pup=.72, cejas=((-.006, -6), (.022, -14)), tallos=((14, 10), (-10, 4)), boca=-4, caras='AB', cam=dict(gira=(18, 0, 0), cab=(6, 0, 0), sube=(0, -.03, 0))),
    esquina=con(GUARDIA, raiz=(0, .012, -.02), girar=(-13, 0, -5), brazos=dict(D=golpe((.640, .205, .220), (.62, -.70, .30), (.2, .3, 1), codo=(1, .2, -.5)), I=golpe((-.640, .200, .230), (-.60, -.72, .30), (-.2, .3, 1), codo=(1, .2, -.5))), mira=(0, -6), parp=(.70, .62), ceno=(-8, -8), bajo=(.6, .6), cejas=((.004, -14), (.004, -14)), tallos=((-6, 12), (2, 14)), boca=17, lengua=1.0, caras='DD',
                pies={'D0': pie(x=.06, z=.14, talon=-46, giro_=8), 'I0': pie(x=-.06, z=.16, talon=-50, giro_=-8), 'D1': pie(x=.10, z=.06, talon=-38), 'I1': pie(x=-.10, z=.05, talon=-34), 'D2': pie(x=.09, talon=-28), 'I2': pie(x=-.09, talon=-30), 'D3': pie(x=.04, z=-.02, talon=-18), 'I3': pie(x=-.04, z=-.02, talon=-16)}, cam=dict(gira=(10, 20, 0), cab=(12, 10, 0)),
                fx=dict(FxBanquito=T((0, .012, -.055)), FxBalde=T((.30, 0, .60), (0, 30, 0), 1.10), FxGota0=T((.30, .80, .30), (0, 0, -20), .9), FxGota1=T((-.36, .74, .26), (0, 0, 24), .75))),
    salta=con(GUARDIA, raiz=(0, .115, 0), girar=(-4, 0, 0), brazos=dict(D=golpe((.640, .500, .240), (.66, .66, .20), (0, 0, 1)), I=golpe((-.640, .500, .240), (-.66, .66, .20), (0, 0, 1))), feliz=(1, 1), cejas=((.014, -8), (.014, -8)), tallos=((-4, 6), (-4, 6)), boca=11, caras='DD', peina=dict(D=(0, .5, 0), I=(0, .5, 0)),
              pies={n: pie(y=.095 + .02*((i*3) % 4)/3, talon=30, x=(-.03 if n[0] == 'D' else .03)) for i, n in enumerate(PATAS)}, cam=dict(gira=(0, 0, 0), cab=(-10, 0, 0), sube=(0, .02, 0)), piezas=dict(Cuerda=dict(s=.002)), fx=dict(FxSoga=T((0, .690, .230), (-8, 0, 0), 1.16))),
    # patas arriba: el caparazón contra el piso, los botines al aire y el entrenador parado en la panza
    toalla=con(GUARDIA, raiz=(0, -.232, -.02), girar=(-27, 0, 172), eje=None, brazos=dict(D=golpe((-.700, .115, .330), (-.80, .10, .45), (0, .95, .30), codo=(1, -.2, .3)), I=golpe((.690, .115, .360), (.80, .10, .50), (0, .95, .30), codo=(1, -.2, .3))), parp=(1, 1), equis=1.0, boca=16, lengua=1.0, cejas=((.012, -18), (.012, -18)), tallos=((92, 10), (84, 16)), ojog=((-62, 0, 10), (-70, 0, -14)), caras='CC',
               pies={f'{l}{i}': pie(x=(-1 if l == 'D' else 1)*(.05, .13, .13, .07)[i], y=(.09, .15, .11, .13)[(i + (l == 'I')) % 4], z=(-.10, -.02, .02, .10)[i], talon=(28, 34, 22, 30)[i], en='cuerpo') for l in 'DI' for i in range(4)},
               cam=dict(mundo=((-.02, .520, -.03), (4, -10, 0)), cab=(-8, 0, 0), brazoI=(-128, 0, 10)), piezas=dict(Toalla=dict(s=.002), Calzon=dict(), FaldaF=dict(r=giro(x=62)), Cuerda=dict(s=.002)), fx=dict(FxToalla=T((-.32, .93, .30), (26, 24, -18), 1.05), FxEstrella1=T((.36, .30, .56), (0, 0, 10), .40), FxEstrella2=T((-.10, .34, .60), (0, 0, 30), .32))))
TODAS = dict(retrato=RETRATO, frente=FRENTE, **CARAS, **ACCIONES)

def poner(m):
    """Graba cada postura como un clip de un instante."""
    a = Actor(m)
    for n, p in TODAS.items(): o = a.resolver(p); m.clip(n, .1, lambda t, o=o: o, 10)
