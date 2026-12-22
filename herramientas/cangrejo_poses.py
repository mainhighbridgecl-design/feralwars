"""Posturas del Cangrejo boxeador para las láminas: guardia ortodoxa y técnica de boxeo de verdad (y de ahí, a los clips)."""
import math
from prismas import *
from cangrejo_actor import *

def T(p, g=(0, 0, 0), s=1.0): return dict(p=p, g=g, s=s)
# ---- la guardia: de perfil, pie izquierdo adelante, talón de atrás levantado, codos cerrados y mentón protegido
PIES = dict(D=pie(x=-.015, z=.170, giro_=-16), I=pie(x=-.020, z=-.150, talon=22, giro_=-22))
JAB_G = golpe((.255, .765, .450), do=(.80, .45, .10), codo=(.02, -1, .05)); DER_G = golpe((-.262, .800, .215), do=(-.80, .10, .60), codo=(.05, -1, .15))
GUARDIA = con(pies=PIES, cad=(0, -.045, 0), cadg=(3, -22, 0), torso=(7, -5, 0), brazos=dict(D=JAB_G, I=DER_G), parp=(.34, .14), ceno=(13, 15), bajo=(.35, .22), cejas=((-.002, 12), (.002, 12)), tallos=((6, 0), (4, 2)), boca=1)
def g_(**k): return con(GUARDIA, **k)
RETRATO = g_(cadg=(2, -20, 0), torso=(4, -3, 2), brazos=dict(D=golpe((.330, .740, .470), do=(.72, .50, .25), codo=(.05, -1, -.1)), I=golpe((-.392, .690, .235), do=(-.62, .10, .80), codo=(.05, -1, .15))), ve=(-1.2, 1.3, 3.0), parp=(.36, .02), ceno=(14, 12), cejas=((-.004, 14), (.006, 4)), tallos=((6, 2), (0, 6)), boca=3)

# ---- para las caras, los guantes van abajo y a los lados
def c_(**k): return con(RETRATO, brazos=dict(D=golpe((.430, .655, .400), do=(.72, .50, .25), codo=(.25, -1, -.1)), I=golpe((-.470, .640, .235), do=(-.62, .10, .80), codo=(.15, -1, .15))), **{'ve': (0, 1.05, 3.0), **k})
CARAS = dict(
    contento=c_(feliz=(1, 1), boca=16, cejas=((.012, -8), (.012, -8)), tallos=((-4, 6), (-4, 6)), torso=(0, -3, 5)),
    estudia=c_(parp=(.55, .24), ceno=(6, 14), bajo=(.7, .8), cejas=((-.004, 4), (.012, -4)), tallos=((16, -8), (0, 6)), boca=-3, torso=(7, -7, -5)),
    furioso=c_(ceno=(27, 27), parp=(.24, .20), bajo=(.35, .35), pup=.80, cejas=((-.010, 24), (-.010, 24)), tallos=((16, 3), (16, 3)), boca=-4, torso=(12, -2, 0)),
    sorpresa=c_(abre=(1.15, 1.15), parp=(-.28, -.28), ceno=(0, 0), pup=.50, cejas=((.024, -14), (.024, -14)), tallos=((-10, 10), (-10, 10)), boca=20, torso=(-7, -2, 0)),
    mareado=c_(mareo=1.0, parp=(-.05, -.05), ceno=(0, 0), boca=12, lengua=1.0, cejas=((.008, -14), (.004, 10)), tallos=((4, -18), (8, 22)), torso=(2, -2, 9)),
    nocaut=c_(parp=(1, 1), equis=1.0, ceno=(0, 0), boca=15, lengua=1.0, cejas=((.008, -16), (.008, -16)), tallos=((10, 30), (6, 28)), torso=(-6, 2, -11)))

def nudillos(e, l, d=.30): return e.pos['Guante' + l] + e.W['Guante' + l] @ V(0, d*C.GK, -.02)          # dónde pega el guante
def rayas(l, k=1.0, n=0): return lambda e: {f'FxRecta{n}': dict(p=e.pos['Guante' + l] - e.W['Guante' + l] @ V(0, .10, 0), g=np.column_stack([X_, np.cross(uni(e.W['Guante' + l][:, 1]), X_), uni(e.W['Guante' + l][:, 1])]), s=k)}
def choque(l, n=0, k=1.0, g=(0, 0, 14)): return lambda e: {f'FxEstrella{n}': dict(p=nudillos(e, l, .36), g=g, s=k)}
def suma(*F): return lambda e: {a: b for f in F for a, b in f(e).items()}
GOLPES = dict(
    # jab: paso corto, hombro que tapa el mentón, puño que gira con la palma hacia abajo
    jab=g_(pies=dict(D=pie(x=-.02, z=.285, giro_=-12), I=pie(x=-.02, z=-.110, talon=34, giro_=-20)), cad=(.015, -.050, .075), cadg=(3, -34, 0), torso=(7, -17, -2), hombros=dict(D=(.045, .030, .030)), brazos=dict(D=golpe((.075, .885, .900), do=(.10, 1, 0), codo=(.55, -.60, -1), fijo=1), I=golpe((-.150, .815, .280), do=(-.85, .10, .35), codo=(.40, -1, -.1))), ceno=(24, 24), cejas=((-.008, 20), (-.006, 20)), parp=(.26, .18), boca=5, fx=suma(rayas('D'), choque('D', 0, .85, (0, 60, 14)))),
    # directo: gira la cadera, el talón de atrás sale para afuera y todo el peso va adelante
    directo=g_(pies=dict(D=pie(x=-.02, z=.235, giro_=-10), I=pie(x=.010, z=-.120, talon=52, giro_=22)), cad=(.020, -.060, .085), cadg=(4, 20, 0), torso=(12, 20, 3), hombros=dict(I=(-.030, .025, .055)), brazos=dict(I=golpe((-.030, .870, .930), do=(-.10, 1, 0), codo=(.55, -.55, -1), fijo=1), D=golpe((.190, .800, .300), do=(.85, .15, .30), codo=(.45, -1, -.1))), ceno=(26, 26), cejas=((-.010, 22), (-.010, 22)), parp=(.24, .18), boca=8, fx=suma(rayas('I', 1.15), choque('I', 0, 1.15, (0, -60, 14)))),
    # gancho de izquierda: codo a la altura del hombro, antebrazo paralelo al piso; giran juntos la punta de adelante, la cadera y el hombro
    gancho=g_(pies=dict(D=pie(x=.0, z=.190, talon=38, giro_=-66), I=pie(x=-.02, z=-.150, talon=8, giro_=-24)), cad=(-.020, -.055, .030), cadg=(3, -44, 0), torso=(8, -20, -4), hombros=dict(D=(.020, .045, .030)), brazos=dict(D=golpe((.030, .905, .600), do=(0, .85, .50), codo=(1, .10, .25), fijo=1), I=golpe((-.262, .810, .180), do=(-.80, .10, .60), codo=(.05, -1, .15))), ceno=(24, 26), cejas=((-.008, 20), (-.008, 20)), boca=9, fx=lambda e: dict(FxLuna0=dict(p=(.02, 1.02, .08), g=giro(x=26) @ giro(x=90) @ giro(z=48), s=.70))),
    # uppercut: baja, junta fuerza en las piernas y sube pegado al cuerpo
    uppercut=g_(pies=dict(D=pie(x=-.01, z=.180, giro_=-12, talon=14), I=pie(x=.0, z=-.110, talon=50, giro_=14)), cad=(.010, .010, .055), cadg=(-4, 20, 0), torso=(-9, 20, 4), hombros=dict(I=(0, .055, .030)), brazos=dict(I=golpe((-.070, .985, .500), do=(0, .10, 1), codo=(.30, -1, .15)), D=golpe((.225, .790, .260), do=(.88, .10, .35), codo=(.50, -1, -.1))), ve=(0, 1.35, 1.8), ceno=(20, 22), cejas=((-.002, 18), (-.002, 18)), boca=13, tallos=((-8, 4), (-8, 6)), fx=lambda e: dict(FxLuna0=dict(p=(-.02, 1.02, .16), g=giro(y=-90) @ giro(z=-28), s=.60))),
    # gancho al hígado: se agacha hacia ese lado y pega de abajo, con las piernas
    higado=g_(pies=dict(D=pie(x=.050, z=.215, giro_=-52, talon=26), I=pie(x=-.03, z=-.140, talon=24, giro_=-24)), cad=(.035, -.125, .065), cadg=(6, -34, -3), torso=(19, -16, -12), hombros=dict(D=(.015, -.020, .040)), brazos=dict(D=golpe((.190, .600, .680), do=(.15, .75, .60), codo=(1, -.20, -.30), fijo=1), I=golpe((-.235, .830, .220), do=(-.80, .10, .60), codo=(.05, -1, .15))), ve=(0, .70, 1.8), ceno=(26, 24), cejas=((-.010, 20), (-.008, 20)), boca=8, fx=suma(choque('D', 0, .95, (0, 30, 14)))),
    # esquiva: el golpe pasa por encima del hombro; las manos no bajan
    esquiva=g_(pies=dict(D=pie(x=-.01, z=.175, giro_=-16), I=pie(x=-.05, z=-.140, talon=16, giro_=-24)), cad=(-.085, -.085, -.005), cadg=(3, -8, 6), torso=(10, 2, 20), brazos=dict(D=golpe((.120, .800, .400), do=(.85, .30, .20), codo=(.40, -1, -.1)), I=golpe((-.270, .770, .290), do=(-.88, .10, .35), codo=(.45, -1, -.1))), parp=(.05, .05), abre=(1.04, 1.04), ceno=(12, 12), tallos=((4, -6), (4, 14)), boca=3),
    # péndulo: dobla las rodillas y pasa por debajo
    pendulo=g_(pies=dict(D=pie(x=.06, z=.150, giro_=0), I=pie(x=-.07, z=-.110, talon=30, giro_=-16)), cad=(.100, -.170, .030), cadg=(10, -8, -6), torso=(24, -2, -14), brazos=dict(D=golpe((.250, .830, .420), do=(.88, .20, .25), codo=(.45, -1, -.1)), I=golpe((-.090, .850, .380), do=(-.88, .10, .35), codo=(.40, -1, -.1))), ve=(0, 1.15, 2.0), ceno=(14, 14), parp=(.12, .06), tallos=((-10, 8), (-10, 4)), boca=2),
    # guardia cerrada: los guantes tapan toda la cara y los ojos asoman por arriba
    cerrada=g_(cad=(0, -.075, -.020), cadg=(3, -8, 0), torso=(13, 0, 0), brazos=dict(D=golpe((.150, .775, .430), do=(.90, .10, .45), codo=(.05, -1, .1)), I=golpe((-.150, .755, .415), do=(-.90, .10, .45), codo=(.05, -1, .1))), hombros=dict(D=(-.02, .035, .02), I=(.02, .035, .02)), parp=(.26, .10), ceno=(8, 8), pup=.85, tallos=((2, 2), (2, 2)), boca=-3))
ABIERTO = g_(cadg=(0, 0, 0), torso=(-4, 0, 0), pies=dict(D=pie(x=.06, z=.03), I=pie(x=-.06, z=.0)), cad=(0, -.010, 0), brazos=dict(D=golpe((.640, .760, .250), do=(.2, .55, -1), codo=(.5, -1, -.3)), I=golpe((-.640, .760, .250), do=(-.2, .55, -1), codo=(.5, -1, -.3))), parp=(.30, .05), boca=9, cejas=((-.002, 10), (.008, 2)))
TODAS = dict(guardia=GUARDIA, abierto=ABIERTO, retrato=RETRATO, **CARAS, **GOLPES)

def poner(m, cuales=None):
    """Graba cada postura como un clip de un instante, con lo que cuelga ya quieto en su lugar."""
    a = Actor(m); r = Cuelga(a)
    for n, p in TODAS.items():
        if cuales and n not in cuales: continue
        r.reinicia(); o = None
        for _ in range(90): o = r.paso(p, 0.0, 1/60)
        m.clip(n, .1, lambda t, o=o: o, 10)
