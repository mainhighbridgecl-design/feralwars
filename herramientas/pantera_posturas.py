"""Las posturas quietas de la lámina de diseño de la Pantera Muay Thai: cómo se para, cómo pega, cómo saluda y las caras.

python3 herramientas/pantera_posturas.py salida.glb [--luz]     hornea cada postura con lo que cuelga ya calmado (--luz: con la sombra de los rincones pintada, como va al juego)
"""
import os, sys
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI)
from pantera_actor import *
import pantera as C, pantera_fx as F

DURA = dict(ceno=(9, 9), cejas=((-.002, 5), (-.002, 5)), parp=(.40, .40), bajo=(.66, .66), pup=(.42, 1.05))
BRAVA = dict(ceno=(17, 17), cejas=((-.007, 13), (-.007, 13)), parp=(.36, .36), bajo=(.74, .74), pup=(.30, 1.08), orejas=((22, 12), (22, 12)), gruno=(1.0, 1.0))
POSTE = lugar('mundo', (2.95, 1.42, -3.28), (4, 0, 12), .74)          # el mongkhon, colgado del poste mientras pelea
puno = lambda s, p, en='pecho', adentro=.8: mano((s*p[0], p[1], p[2]), en, (-s*.10, .95, .28), (-s*adentro, -.1, -.42), (s*.85, -1, .08), 1.0)
en_ = lambda e, n, q=(0, 0, 0): e.pos[n] + e.W[n] @ np.asarray(q, float)          # un punto medido en los ejes de un hueso
canilla_ = lambda e, l, t=.55, h=.10: (lambda K_, A: K_ + (A - K_)*t + (lambda f: uni(f - uni(A - K_)*np.dot(f, uni(A - K_))))(e.W['Canilla' + l] @ Z)*h)(e.pos['Canilla' + l], e.pos['Pie' + l])          # el filo de la canilla
COLA_G = [(-.05, .80, -.42), (-.32, .62, -.72), (-.66, .70, -.86), (-.88, 1.00, -.78), (-.88, 1.32, -.62)]; COLA_L = [(-.05, .76, -.42), (-.38, .52, -.64), (-.80, .50, -.64), (-1.12, .74, -.50), (-1.20, 1.06, -.36)]
# ------------------------------------------------------------------------------ de pie
REPOSO = con(cad=(0, -.010, 0), pecho=(-3, 0, 0), cab=(5, 0, 0), **DURA, piernas=dict(D=pie(.050, 0, .050, giro=20), I=pie(-.050, 0, -.020, giro=-20)), brazos=dict(D=codo((.52, -.84, .04), (.16, -.92, .36), n=(-.75, 0, .65), puno=1.0), I=codo((-.52, -.84, .04), (-.16, -.92, .36), n=(.75, 0, .65), puno=1.0)),
             cola=[(-.05, .76, -.42), (-.38, .52, -.62), (-.78, .54, -.60), (-1.06, .80, -.46), (-1.12, 1.12, -.34)])
GUARDIA = con(girar=(0, -26, 0), cad=(0, -.070, 0), cadg=(4, 0, 0), panza=(6, 4, 0), pecho=(8, 6, 0), cab=(9, 24, 0), cabp=(0, -.010, .010), **BRAVA, corona=None, piernas=dict(D=pie(.060, 0, .200, talon=8, giro=-4), I=pie(-.080, 0, -.200, talon=26, giro=-34)), brazos=dict(D=puno(1, (.330, 1.500, .600)), I=puno(-1, (.300, 1.400, .520))), cola=COLA_G)
# el retrato: la guardia de siempre, con la rodilla arriba y los dos puños listos
RAM = con(girar=(0, -10, 0), cad=(-.090, .000, 0), cadg=(-4, 6, 7), panza=(-2, -4, -5), pecho=(-2, -4, -8), cab=(10, 8, 5), cabp=(-.01, 0, .01), **{**BRAVA, 'parp': (.46, .46), 'orejas': ((4, -2), (4, -2))}, mira=(2, 7), piernas=dict(I=pie(-.030, 0, .0, talon=10, giro=-24), D=tijera((.58, .34, .78), (-.20, -.97, .06), (.12, -.62, .78), punta=14)),
          brazos=dict(D=mano((.480, 1.300, .690), 'pecho', (-.12, .62, .77), (-.66, -.58, .36), (.85, -1, -.10), 1.0), I=mano((-.480, 1.455, .520), 'pecho', (.10, .82, .56), (.74, -.42, .10), (-1, -.95, -.10), 1.0)), cola=[(-.06, .78, -.40), (-.44, .56, -.54), (-.90, .60, -.44), (-1.22, .88, -.28), (-1.30, 1.22, -.18)], luz=dict(todo=1.0), viento=(-1.2, 0, -.5))
FIRME = con(b=RAM, luz=dict(todo=0.0))          # lo mismo, con los tatuajes apagados
AVISO = con(b=RAM, luz=dict(todo=0, RodillaD=1, MusloD=1, FiloD=1, CanillaD=1))          # se enciende solo lo que va a pegar
# guardia larga: la mano de adelante mide la distancia; la de atrás espera
PUNO = con(girar=(0, -22, 0), cad=(-.02, -.110, .02), cadg=(6, 8, 0), panza=(5, 8, 2), pecho=(6, 14, 4), cab=(8, 12, -6), cabp=(-.01, -.01, .01), **BRAVA, mira=(0, 5), piernas=dict(D=pie(.09, 0, .32, giro=8), I=pie(-.12, 0, -.24, talon=18, giro=-40)),
           brazos=dict(D=mano((.470, 1.300, .860), 'cuerpo', (-.06, .10, .99), (-.55, -.82, .08), (1, -.5, -.2), 1.0), I=codo((-.80, -.30, .50), (.16, .94, .30), (.18, .95, .22), (.74, .1, -.66), puno=1.0)), cola=COLA_L, luz=dict(todo=1.0), viento=(-1.8, 0, -.8), corona='nin')
# ------------------------------------------------------------------------------ los golpes
CANILLAZO = con(raiz=(0, 0, 0), girar=(0, 26, 0), cad=(-.16, .040, .02), cadg=(-6, -36, 36), panza=(0, 12, -4), pecho=(-4, 26, -4), cab=(4, -16, 10), cabp=(-.02, 0, .01), **BRAVA, boca=20, corona=POSTE,
                piernas=dict(I=pie(-.10, 0, .02, talon=30, giro=-62), D=tijera((.86, .44, .25), (.90, .40, .18), (.86, .30, .42), 'cuerpo', punta=30, est=1.26)),
                brazos=dict(D=codo((.52, -.62, -.58), (.36, -.74, -.56), puno=1.0), I=mano((-.640, 1.150, .430), 'pecho', (.06, .86, .50), (.75, -.35, -.10), (-1, -1, .1), 1.0)), cola=[(-.10, .80, -.38), (-.46, .56, -.48), (-.88, .54, -.30), (-1.18, .76, -.06), (-1.26, 1.06, .12)],
                luz=dict(FiloD=1, CanillaD=1, RodillaD=1, MusloD=1), viento=(-3, 0, -1), fx=lambda e: (lambda p, c: {**F.arco_en('FxArco', c, p, (-.25, -.80, -.55)), **F.golpe(0, p + V(-.02, .06, .20), .34)})(canilla_(e, 'D', .62, .10), e.pos['Cadera'] + V(0, .02, .02)))
VOLADOR = con(raiz=(0, .62, 0), girar=(-6, 56, -4), cad=(0, 0, .05), cadg=(-22, -10, 4), panza=(8, 4, 0), pecho=(14, 6, 0), cab=(8, -30, 3), cabp=(0, 0, .01), **BRAVA, boca=20, corona=POSTE,
              piernas=dict(I=tijera((-.10, .22, .97), (.04, -.70, -.71), (.0, -.95, .10), 'cuerpo', punta=24), D=tijera((.10, -.74, -.66), (.0, -.34, -.94), (.0, -.35, -.93), 'cuerpo', punta=22)),
              brazos=dict(I=codo((-.60, -.56, -.56), (-.16, -.78, .60), puno=1.0), D=mano((.330, 1.420, .600), 'pecho', (-.10, .95, .25), (-.75, -.1, -.45), (1, -1, .10), 1.0)), cola=[(-.02, .86, -.48), (.0, .78, -.92), (-.02, .94, -1.32), (-.04, 1.18, -1.60), (-.04, 1.36, -1.78)],
              luz=dict(RodillaI=1, MusloI=1, CanillaI=1, FiloI=1), viento=(-5, 0, -3), fx=lambda e: {**F.golpe(0, en_(e, 'RodillaI', (0, .03, .16)), .36),
                  **F.rayas([(V(*q), (-1, -.08, -.55), l, w) for q, l, w in (((-.62, 2.86, -.36), 1.1, .024), ((-.74, 2.50, -.24), 1.5, .038), ((-.72, 2.05, -.24), 1.6, .042), ((-.82, 1.36, -.52), 1.4, .032), ((-.50, 1.00, -.36), 1.2, .022), ((.05, 3.02, -.36), 1.0, .018))])})
GANCHO = con(raiz=(0, .54, 0), girar=(-6, 16, 18), cad=(0, 0, 0), cadg=(-4, -10, -6), panza=(-5, 12, 6), pecho=(-10, 16, 8), cab=(-6, 2, 2), cabp=(-.05, -.01, 0), hombros=((.010, .080, .02), (0, -.02, 0)), **BRAVA, boca=24, mira=(6, 8), corona=POSTE,
             piernas=dict(D=tijera((.30, .46, .84), (-.06, -.95, -.30), (.0, -.86, .50), 'cuerpo', punta=20), I=tijera((-.10, -.97, -.16), (.04, -.92, -.38), (0, -.98, .10), 'cuerpo', punta=20)),
             brazos=dict(D=codo((.46, .86, .20), (-.02, .99, .10), (-.02, 1, .02), (-.3, 0, -1), puno=1.0, est=1.24), I=codo((-.76, -.58, -.28), (-.24, -.60, .76), puno=1.0)), cola=[(-.02, .72, -.38), (-.18, .38, -.54), (-.48, .16, -.48), (-.84, .26, -.30), (-1.06, .54, -.14)],
             luz=dict(PunoD=1, BrazoD=1, CodoD=1, Pecho=1, Panza=1), viento=(0, -5, 0), fx=lambda e: (lambda p: {**F.arco_en('FxLuna', V(p[0] + .34, p[1] - 1.24, p[2] + .10), p, (1, .10, .28)), **F.golpe(0, p, .32)})(en_(e, 'ManoD', np.asarray(e.br['D']['d'])*.24)))
CODAZO = con(girar=(0, 14, -2), cad=(.04, -.080, .04), cadg=(4, 6, -2), panza=(4, -8, 2), pecho=(4, -22, 5), cab=(6, 26, -3), cabp=(-.05, -.01, .0), mira=(10, 0), **BRAVA, boca=16, corona=POSTE, piernas=dict(D=pie(.17, 0, .18, talon=4, giro=34), I=pie(-.18, 0, -.11, talon=32, giro=8)),
             brazos=dict(D=codo((.93, .20, .30), (-.66, -.36, .66), (-.80, -.10, .58), (-.2, -.9, -.2), puno=1.0, est=1.10), I=mano((-.480, 1.290, .500), 'pecho', (.14, .94, .28), (.8, 0, -.5), (-.9, -1, 0), 1.0)), cola=[(-.06, .78, -.40), (-.44, .58, -.54), (-.88, .60, -.46), (-1.16, .88, -.32), (-1.24, 1.20, -.22)], luz=dict(CodoD=1, BrazoD=1), viento=(-3, 0, -1),
             fx=lambda e: (lambda p: {**F.arco_en('FxArco', p + V(-.78, .06, -.30), p, (-.20, -1, -.10)), **F.golpe(0, p, .32)})(e.pos['CodoD'] + V(.17, .03, .03)))
RUG = lambda y, z, ab: dict(D=mano((.125, y - ab, z), 'pecho', (.10, .30, .94), (.0, .80, .60), (1, -.7, -.2), .12, pulgar=-.2), I=mano((-.125, y + ab, z), 'pecho', (.10, -.35, .94), (.0, -.80, .60), (-1, .2, -.2), .12, pulgar=-.2))
RUGIDO = con(girar=(0, 56, 0), cad=(0, -.130, .10), cadg=(8, 0, 0), panza=(6, 0, 0), pecho=(6, -4, 0), cab=(6, -20, 0), cabp=(0, 0, .02), **BRAVA, boca=33, corona=POSTE, piernas=dict(D=pie(.06, 0, .380, giro=-4), I=pie(-.06, 0, -.340, talon=32, giro=-28)), brazos=RUG(1.250, .640, .150),
             cola=[(-.02, .78, -.48), (.02, .68, -.90), (.02, .90, -1.24), (.0, 1.28, -1.32), (0, 1.62, -1.20)], luz=dict(todo=1.0), viento=(-4, 0, 0),
             fx={**dict(FxRugido=dict(p=(2.02, 1.18, .66), g=(0, 70, 0), s=.48)), **F.rosas([((1.02, 1.30, .76), .095), ((1.16, .80, .58), .085), ((1.16, 1.60, .46), .080), ((.84, .82, .84), .066), ((1.38, .56, .76), .062), ((1.40, 1.86, .60), .066), ((1.76, .50, .66), .056), ((1.92, 1.96, .54), .062), ((.98, 1.76, .36), .054)], (0, 12))})
RUGIDO_BAJO = con(b=RUGIDO, cad=(0, -.330, .06), cadg=(26, 0, 0), panza=(14, 0, 0), pecho=(14, -4, 0), cab=(2, -22, 0), piernas=dict(D=pie(.10, 0, .400, giro=6, rod=(.34, 0)), I=pie(-.08, 0, -.380, talon=54, giro=-22, rod=(.40, 0))),
                  brazos=dict(D=mano((.125, .260, .980), 'cuerpo', (.10, .30, .94), (.0, .80, .60), (1, -.3, -.4), .12, pulgar=-.2), I=mano((-.125, .560, .980), 'cuerpo', (.10, -.35, .94), (.0, -.80, .60), (-1, .5, -.2), .12, pulgar=-.2)),
                  fx={**dict(FxRugido=dict(p=(2.02, .54, .66), g=(4, 70, 0), s=.44)), **F.rosas([((1.14, .64, .76), .090), ((1.26, .28, .64), .072), ((1.32, 1.00, .52), .072), ((.98, .20, .84), .056), ((1.62, 1.12, .66), .062), ((1.52, .13, .88), .056), ((2.00, 1.24, .56), .056)], (0, 12))})
# ------------------------------------------------------------------------------ la disciplina
REZA = lambda y, z: dict(D=mano((.046, y, z), 'pecho', (-.08, .98, .12), (-1, 0, 0), (1, -.75, .1), .0, pulgar=.4), I=mano((-.046, y, z), 'pecho', (.08, .98, .12), (1, 0, 0), (-1, -.75, .1), .0, pulgar=.4))
WAI_KHRU = con(cad=(0, -.395, -.04), pecho=(8, 0, 0), cab=(18, 0, 0), paz=1.0, cejas=((0, 4), (0, 4)), piernas=dict(D=tijera((.20, -.97, .16), (.02, -.03, -1), (.02, -.25, -.97), 'cuerpo'), I=tijera((-.20, -.97, .16), (-.02, -.03, -1), (-.02, -.25, -.97), 'cuerpo')),
               brazos=REZA(1.190, .560), cola=[(-.08, .84, -.48), (-.46, .56, -.76), (-.96, .50, -.58), (-1.22, .50, -.12), (-1.10, .52, .26)])
ESPERA = con(cad=(0, -.010, 0), pecho=(0, 0, 0), cab=(24, 0, 4), cabp=(0, .0, .02), **{**DURA, 'parp': (.44, .44), 'ceno': (12, 12)}, mira=(0, -3), corona=POSTE, piernas=dict(D=pie(.070, 0, .040, giro=22), I=pie(-.070, 0, -.020, giro=-22)),
             brazos=dict(D=mano((-.170, 1.190, .430), 'pecho', (-.97, .16, -.10), (0, .1, -1), (1, -.75, .35), .55), I=mano((.170, 1.270, .490), 'pecho', (.97, .16, -.10), (0, .1, -1), (-1, -.75, .35), .55)), cola=REPOSO['cola'])
SUELTA = con(girar=(0, -30, 0), cad=(0, -.010, 0), pecho=(-12, 0, 0), cab=(-16, 8, 0), **{**DURA, 'parp': (.46, .46)}, mira=(0, 10), corona='nin', piernas=dict(D=pie(.050, 0, .100, giro=12), I=pie(-.055, 0, -.080, giro=-24)),
             brazos=dict(D=codo((.60, .56, .57), (-.18, .92, .36), (-.12, .96, .25), (-.65, .3, .70), puno=.05, pulgar=0), I=codo((-.60, .56, .57), (.18, .92, .36), (.12, .96, .25), (.65, .3, .70), puno=.05, pulgar=0)), cola=[(-.04, .76, -.42), (.02, .48, -.72), (.16, .34, -1.10), (.42, .42, -1.42), (.64, .68, -1.48)], hombros=((0, .05, .02), (0, .05, .02)), final=lambda e, o: o['FarolB'].update(s=np.ones(3)*.002))          # el del cinturón ya no está: es el que sube
TEEP = con(girar=(0, 52, 0), cad=(-.03, .02, -.05), cadg=(-22, 0, 0), panza=(-2, 0, 0), pecho=(6, -6, 0), cab=(12, -20, 0), **BRAVA, corona=POSTE, piernas=dict(I=pie(-.05, 0, -.05, giro=-38), D=tijera((.02, .24, .97), (.02, .16, .98), (.02, .98, .10), 'cuerpo', punta=-14)), brazos=dict(D=codo((.55, -.72, -.20), (.10, .10, .95), puno=1.0), I=mano((-.500, 1.300, .500), 'pecho', (.12, .84, .50), (.75, -.35, -.10), (-1, -1, 0), 1.0)),
           cola=[(-.02, .74, -.40), (0, .56, -.74), (.0, .74, -1.08), (.0, 1.12, -1.18), (0, 1.46, -1.10)], luz=dict(FiloD=1, CanillaD=1))
JAB = con(girar=(0, -14, 0), cad=(0, -.04, .03), cadg=(4, 0, 0), panza=(4, 4, 0), pecho=(6, 14, 0), cab=(6, 12, -4), cabp=(-.02, 0, 0), **BRAVA, corona=None, piernas=dict(D=pie(.04, 0, .16, giro=-4), I=pie(-.05, 0, -.18, talon=22, giro=-32)),
          brazos=dict(D=mano((.330, 1.420, .980), 'cuerpo', (-.02, .02, 1), (-.25, -1, .05), (1, -.4, -.2), 1.0), I=puno(-1, (.330, 1.400, .500))), cola=COLA_G)
# ------------------------------------------------------------------------------ las caras: poca cosa y se entiende todo
BU = dict(cad=REPOSO['cad'], pecho=REPOSO['pecho'], piernas=REPOSO['piernas'], cola=REPOSO['cola']); BG = dict(D=puno(1, (.400, 1.440, .560)), I=puno(-1, (.400, 1.380, .540)))
CARAS = {
 'Calma': con(**{**BU, **DURA}, cab=(4, 0, 0)),
 'Mide': con(**{**BU, **DURA, 'parp': (.56, .56), 'bajo': (.86, .86), 'ceno': (13, 13)}, cab=(8, -24, -5), mira=(26, 2)),
 'Furia': con(**{**BU, **BRAVA}, brazos=BG, cab=(-3, 0, 0), boca=34, bigotes=10, luz=dict(Cara=1, Pecho=1), corona=None),
 'Le_gusto': con(**{**BU, **DURA, 'parp': (.50, .36), 'cejas': ((-.004, 8), (.008, -5)), 'bajo': (.80, .72), 'gruno': (0, 1.0)}, cab=(8, 8, 8), corona=None),
 'Ni_pestanea': con(**{**BU, **DURA, 'parp': (.40, .40)}, brazos=BG, cab=(8, 32, 10), cabp=(.03, 0, 0), mira=(-30, 0), corona=None),
 'Al_limite': con(**{**BU, **DURA, 'parp': (.42, .84), 'bajo': (.70, .95), 'ceno': (13, 17), 'cejas': ((-.004, 10), (-.008, 14)), 'orejas': ((30, 26), (30, 26)), 'gruno': (.8, 0)}, brazos=BG, cab=(14, 0, -7), boca=15, corona=None),
 'Respeto': con(**{**BU, **DURA, 'parp': (.70, .70)}, brazos=REZA(1.170, .540), cab=(14, 0, 0), mira=(0, 2))}

POSES = dict(Reposo=REPOSO, Ram=RAM, Firme=FIRME, Aviso=AVISO, Puno=PUNO, Guardia=GUARDIA, Canillazo=CANILLAZO, Volador=VOLADOR, Gancho=GANCHO, Codazo=CODAZO, Rugido=RUGIDO, Rugido_bajo=RUGIDO_BAJO, Wai_khru=WAI_KHRU, Espera=ESPERA, Suelta=SUELTA, Teep=TEEP, Jab=JAB, **CARAS)
def hornea(ruta, nombres=None, tiempo=1.3, m=None, luz=False):
    """Un .glb con cada postura quieta: deja correr lo que cuelga hasta que se calma."""
    m = m or C.construir(luz); m.clips.clear(); a = Actor(m); r = Resortes(a)
    for n, q in POSES.items():
        if nombres and n not in nombres: continue
        r.reinicia()
        for i in range(int(tiempo*60)): o = r.paso(q, 0.0, 1/60)
        m.clip(n, .1, lambda t, o=o: o, 30)
    return C.guardar(m, ruta)
if __name__ == '__main__': print(hornea(os.path.abspath(sys.argv[1]), luz='--luz' in sys.argv))
