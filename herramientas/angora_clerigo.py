"""El Angora Clérigo: sus quince milagros. Nada más lo que hace él; la luz que sale de ahí la dibuja angora_milagros.py.

Cada uno suelta lo suyo en el segundo que dice el juego: los que no se cargan, a los 0,20; Luz curativa, a los 0,80, y Oración, al 1,50 (cuando termina la carga). El martillo cae a los
0,60, la estrella llega al 1,00 y el juicio baja a los 0,70: el gesto termina justo ahí. Salen de Guardia y vuelven a Guardia.

Cura con cuidado y pega pidiendo perdón. Y sigue siendo un gato: el agua bendita le da asco, y a las plumas de la bendición casi se les tira encima.
"""
from angora_pelea import *
from angora_pelea import _e
from angora_gestos import CALMA, CONTENTO, ASOMBRO, PENA

SANTO = dict(sereno=1.0, sonrie=(.30, .30), grune=(0, 0), cejaD=.06, cejaI=.06)
SOLEMNE = dict(cenoD=6, cenoI=6, parpadoD=.20, parpadoI=.20, cejaD=.0, cejaI=.0, sonrie=(-.1, -.1), grune=(0, 0), pupila=.0)
def B1(c, eje, u=0.0, fr=(.90, 0, .45), **k): return B_(c, eje, u, fr, **{**dict(polo=(1.0, -.45, -.45)), **k})
def ALTO(x=.30, y=1.62, z=.30, eje=(.02, .99, .10), **k): return B1((x, y, z), eje, 0, polo=(1.0, -.05, -.40), **k)              # el cayado arriba
def SUELO(x=.36, z=.46, y=0.0, eje=(.02, 1, .04), ug=.10, **k): e_ = uni(np.array(eje, float)); return B1((x + e_[0]*(TA + ug), y + e_[1]*(TA + ug), z + e_[2]*(TA + ug)), eje, ug, **k)          # parado en el suelo, con la contera en (x, z)

# ------------------------------------------------------------------------------ sanación
def _luz_curativa():
    """Junta la luz de la estrella en la zarpa, como quien protege una vela del viento, y se la regala al que la necesita."""
    a = GU(cadera=(.010, -.095, -.010), giro=(3, -12, 0), torso=(6, -10, 0), cabeza=(9, -8, 5), **B1((.350, 1.000, .420), (-.24, .93, .28)), manoD=D_((-.010, 1.610, .720), (-.70, .35, .60), (.05, .90, -.30), .34), llama=1.5, **{**CONTENTO, 'parpB': (.2, .2)}); a2 = con(a, cabeza=(11, -8, 7), manoD=D_((-.020, 1.640, .710), (-.70, .35, .60), (.05, .90, -.30), .42), llama=2.0, **SANTO)
    g = GU(cadera=(.020, -.120, .060), giro=(4, -26, 0), torso=(4, -20, 0), cabeza=(-3, 10, -4), pieD=PD(.050, .300), pieI=PI_(t=30, a=-40), manoD=D_((.160, 1.440, .960), (.02, .72, .68), (0, -.30, .95), .03), **B1((.600, 1.080, .330), (-.03, .97, .18)), llama=1.3, alas=(30, .20), **{**TIERNO, 'parpB': (.4, .4)}); s = con(g, manoD=D_((.170, 1.400, .930), (.02, .50, .86), (0, .10, 1), .06), llama=1.0)
    return claves([(0, G0()), (.26, a), (.44, a2), (.64, a2), (.80, g), (1.02, s), (1.40, G0())], suma=tiembla(.34, .74, .6, 13))
def _circulo_de_luz():
    """Un golpecito con la contera y la zarpa que dibuja el borde: aquí adentro no te pasa nada."""
    a = GU(cadera=(0, -.050, -.010), torso=(-2, 0, 0), cabeza=(-3, 0, 0), **SUELO(.34, .42, .150), manoD=D_((.180, 1.220, .620), (-.35, .30, .88), (0, -.95, .2), .12)); g = GU(cadera=(0, -.165, .010), giro=(6, 0, 0), torso=(9, 6, 0), cabeza=(4, 0, 0), **SUELO(.34, .44), manoD=D_((.300, 1.020, .700), (-.1, .10, .98), (0, -1, .1), .04), llama=1.7, viento=-.6, **SANTO); h = con(g, cadera=(0, -.120, 0), torso=(4, 16, 0), cabeza=(-2, 12, 0), manoD=D_((.690, 1.080, .330), (.75, .10, .60), (0, -1, .1), .04), llama=1.4)
    return claves([(0, G0()), (.115, a), (.20, g), (.30, con(g, manoD=D_((.420, 1.030, .640), (.20, .10, .95), (0, -1, .1), .04))), (.54, h), (.68, h), (.95, G0())])
def fx_golpecito(t, W, pos): return polvo(t, .195, V(-.36, .04, .46), 3, .5, .34, base=0, abre=.35)
def _bendicion():
    """Saca un puñado de plumas de la capa y las tira al aire. Una le pasa por delante de los ojos... no. No. Está trabajando."""
    a = GU(cadera=(0, -.130, -.010), giro=(6, 10, 0), torso=(9, 14, 0), cabeza=(9, 6, 0), manoD=D_((.330, 1.080, .260), (.2, -.5, .8), (-.8, 0, .3), .55, 'T'), **B1((.540, 1.060, .330), (.10, .96, .22))); g = GU(cadera=(.010, .010, .010), giro=(-3, -4, 0), torso=(-9, -10, -3), cabeza=(-17, 6, 0), manoD=D_((.420, 1.900, .360), (.15, .97, .12), (0, .0, 1), .0, 'T', (1.0, -.2, -.4)), alas=(58, .55), llama=1.7, boca=6, pieD=pie(.045, 0, .150, 18, 12), **B1((.580, 1.090, .280), (.16, .96, .16)), **{**CONTENTO, 'feliz': 1.0})
    m_ = GU(cadera=(0, -.090, .010), torso=(2, 4, 0), cabeza=(-8, 16, -4), manoD=D_((.500, 1.330, .500), (.05, .70, .70), (0, -.2, .95), .30, 'T'), alas=(34, .30), **ASOMBRO); m2 = con(m_, cabeza=(4, 9, 0), manoD=D_((.430, 1.400, .560), (-.1, .60, .78), (0, -.6, .7), .45, 'T')); f = GU(torso=(3, 0, 0), cabeza=(-4, -4, 0), manoD=D_((.330, 1.180, .520), (-.1, .8, .55), (0, -.4, .9), .25, 'T'), **SANTO)
    return claves([(0, G0()), (.115, a), (.20, g), (.36, con(g, manoD=D_((.600, 1.760, .380), (.45, .85, .25), (0, -.3, .9), .02, 'T', (1.0, -.2, -.4)))), (.60, m_), (.84, m2), (1.00, f), (1.30, G0())])
def _oracion():
    """Una rodilla en el suelo y la frente contra el cayado. Cuando termina de pedirlo, abre los brazos y se lo mandan."""
    kn = dict(pieD=pie(.045, 0, .230, 0, 14), pieI=pie(-.030, 0, -.250, 56, -10)); a = GU(cadera=(0, -.320, -.020), giro=(5, 0, 0), torso=(9, 0, 0), cabeza=(15, 0, 5), **kn, **B2((.130, 1.050, .470), (.02, 1, .03), .085, -.125, (.96, 0, .28)), llama=1.2, alas=(12, .10), **SANTO)
    g = GU(cadera=(0, -.030, .020), giro=(-3, 0, 0), torso=(-9, 0, 0), cabeza=(-23, 0, 0), manoD=D_((.640, 1.760, .200), (.40, .90, .10), (-.2, .2, .95), .02, 'T', (1.0, -.3, -.4)), **ALTO(.560, 1.500, .160, (.24, .96, .06)), pieD=pie(.050, 0, .160, 12, 12), llama=2.3, alas=(54, .55), alaz=(.55, 0), boca=5, viento=-.8, **{**TIERNO, 'parpB': (0, 0)}); s = con(g, cadera=(0, -.060, .010), torso=(-6, 0, 0), cabeza=(-14, 0, 4), llama=1.4, alaz=(.35, 8), **SANTO)
    def suma(p, t):
        k = tramo(t, .40, 1.34, .12, .10); mas(p, boca=2.6*k*abs(math.sin(TAU*t*3.4)), sonrie=(.12*k*math.sin(TAU*t*3.4), .12*k*math.sin(TAU*t*3.4)), respira=.8*k); p['llama'][0] += .9*suave((t - .35)/1.05)*(t < 1.5)
    return claves([(0, G0()), (.36, a), (1.32, a), (1.50, g), (1.74, s), (1.90, s), (2.25, G0())], suma=suma)
def _renacer():
    """Se cruza de brazos, y al abrirlos se le abren también las alas: por un momento es lo que todos creen que es."""
    a = GU(cadera=(0, -.170, -.010), giro=(8, 0, 0), torso=(14, 0, 0), cabeza=(14, 0, 0), manoD=D_((-.060, 1.260, .500), (-.75, .60, .10), (.2, 0, -1), .25, 'T'), **B1((-.020, 1.120, .500), (.16, .96, .20), 0, d=(-.3, .2, .9)), **SANTO); g = GU(raiz=(0, .110, 0), cadera=(0, .030, 0), giro=(-4, 0, 0), torso=(-11, 0, 0), cabeza=(-15, 0, 0), manoD=D_((.830, 1.480, .200), (.88, .40, .25), (.0, .55, .85), .02, 'T', (.8, -.7, -.4)), **B1((.800, 1.360, .180), (.30, .94, .12), 0, polo=(.9, -.6, -.5), w='T'), pieD=pie(.020, .060, .050, 0, 12, 34, 0, .7), pieI=pie(-.020, .040, -.040, 0, -12, 40, 0, .7), alaz=(1, 14), alas=(64, .75), llama=2.4, colaF=(.6, 0, 0, 0), viento=-1.2, boca=5, **SANTO)
    h = con(g, alaz=(1, -10), raiz=(0, .135, 0)); k_ = con(g, alaz=(1, 12), raiz=(0, .120, 0), boca=0); f = GU(cadera=(0, -.130, 0), giro=(6, 0, 0), torso=(8, 0, 0), cabeza=(6, 0, 0), alaz=(.55, -26), alas=(26, .30), manoD=D_((.420, 1.120, .480), (.1, .5, .85), (0, -.4, .9), .15), **{**TIERNO, 'parpB': (.3, .3)})
    return claves([(0, G0()), (.115, a), (.20, con(g, raiz=(0, .050, 0))), (.36, g), (.62, h), (.90, k_), (1.10, h), (1.32, f), (1.44, f), (1.80, G0())])

# ------------------------------------------------------------------------------ protección
def _escudo_de_luz():
    """Se encoge detrás del cayado y se estira de golpe: la burbuja se infla con él adentro."""
    a = GU(cadera=(0, -.190, -.030), giro=(8, 0, 0), torso=(13, 0, 0), cabeza=(9, 0, 0), manoD=D_((.050, 1.130, .520), (-.5, .7, .5), (-.1, -.2, -1), .55), **B1((.160, 1.060, .480), (-.04, .99, .08)), parpadoD=.75, parpadoI=.75); g = GU(cadera=(0, -.045, .010), giro=(-1, 0, 0), torso=(-6, -4, 0), cabeza=(-4, 0, 0), manoD=D_((.640, 1.420, .560), (.40, .75, .52), (.2, -.2, .95), .02), **B1((.600, 1.180, .360), (.14, .97, .16)), llama=1.9, gola=.25, alas=(38, .35), viento=-.8, **{**CONTENTO, 'parpB': (.2, .2)}); s = con(g, cadera=(0, -.075, 0), torso=(-1, -4, 0), manoD=D_((.560, 1.340, .600), (.30, .75, .58), (.1, -.2, .95), .08), llama=1.2, gola=.05, cabeza=(-6, 12, -5))
    return claves([(0, G0()), (.115, a), (.20, g), (.34, g), (.56, s), (.92, G0())])
def _purificar():
    """Moja la zarpa en el frasquito y salpica agua bendita. Es agua: le da un asco tremendo, y se sacude la zarpa con toda la discreción que puede."""
    a = GU(cadera=(0, -.130, 0), giro=(4, 12, 0), torso=(8, 14, 0), cabeza=(12, 8, 0), manoD=D_((.300, .900, .360), (-.3, -.8, .4), (-.7, 0, .3), .45, 'T')); g = GU(cadera=(.010, -.080, .030), giro=(4, -14, 0), torso=(1, -12, 0), cabeza=(-4, 6, 0), manoD=D_((.370, 1.510, .780), (.05, .55, .84), (0, -.85, .5), .0), llama=1.4, **{**CONTENTO, 'parpB': (.2, .2)}); s = con(g, manoD=D_((.460, 1.270, .820), (.15, -.15, .98), (0, -1, -.1), .04))
    y = GU(cadera=(0, -.080, -.020), torso=(-3, 6, 3), cabeza=(-4, -12, 8), manoD=D_((.640, 1.270, .520), (.15, .55, .80), (.3, -.7, .5), .08), sonrie=(-.8, -.8), grune=(.6, .5), parpadoD=.50, parpadoI=.60, cenoD=-50, cenoI=-50, orejaD=(-8, 24, 0), orejaI=(-6, 40, -16), nariz=-5)
    def suma(p, t): k = tramo(t, .50, .92, .05, .08); w = math.sin(TAU*(t - .50)*10); R_ = eje_giro(V(0, .3, 1), math.radians(26*w*k)); q = p['manoD']; q[3:6], q[6:9] = R_ @ q[3:6], R_ @ q[6:9]; mas(p, manoD=mm(.022*w*k, .014*k*math.cos(TAU*(t - .5)*10), 0), cabeza=(0, 0, 1.2*k*w))
    return claves([(0, G0()), (.115, a), (.20, g), (.30, s), (.48, y), (.90, y), (1.20, G0())], suma=suma)
def _luz_cegadora():
    """Levanta la estrella, se tapa los ojos con el brazo y ¡flash! Después mira por debajo de la manga a ver cómo quedaron."""
    a = GU(cadera=(0, -.165, -.020), giro=(6, -8, 0), torso=(10, -8, 0), cabeza=(8, 0, 0), **B1((.480, .960, .360), (.06, .96, .26)), manoD=D_((.300, 1.360, .560), (-.4, .8, .4), (0, 0, -1), .3)); g = GU(cadera=(0, .000, .010), giro=(-2, 0, 0), torso=(-6, 10, 0), cabeza=(12, 20, -4), **ALTO(.330, 1.640, .300, (-.02, .99, .12)), manoD=D_((.010, 1.800, .560), (-.92, .34, .05), (-.10, -.15, -1), .30, 'C', (1.0, -.35, -.10)), parpadoD=1, parpadoI=1, llama=2.8, viento=-1.4, gola=.35, orejaD=(-10, 8, 0), orejaI=(-10, 26, -8)); s = con(g, cadera=(0, -.050, 0), llama=1.5, viento=0, gola=.1)
    m_ = GU(cadera=(0, -.090, 0), torso=(1, 8, 0), cabeza=(2, 12, -7), **B1((.460, 1.240, .380), (.06, .98, .18)), manoD=D_((.080, 1.900, .500), (-.80, .58, .05), (-.05, -.10, -1), .30, 'C', (1.0, -.35, -.10)), parpadoD=1.0, parpadoI=.10, cejaI=.2, sonrie=(.7, .3))
    return claves([(0, G0()), (.115, a), (.20, g), (.32, g), (.48, s), (.64, m_), (.80, m_), (1.08, G0())])
def _barrera_sagrada():
    """Dibuja el círculo entero con la estrella del cayado, sin apuro, y lo cierra con la palma."""
    P_ = lambda g, **k: GU(cadera=(.012*math.cos(math.radians(g)), -.090, .010), giro=(3, -6 + 5*math.cos(math.radians(g)), 0), torso=(3, -6 + 8*math.cos(math.radians(g)), 0), cabeza=(-4 + 5*math.sin(math.radians(g)), -6*math.cos(math.radians(g)), 0), **B1((.250 + .20*math.cos(math.radians(g)), 1.110 + .16*math.sin(math.radians(g)), .560), (.42*math.cos(math.radians(g)), .62 + .34*math.sin(math.radians(g)), .62), -.42), manoD=D_((.360, 1.130, .520), (-.1, .72, .68), (0, -.5, .85), .15), llama=1.8, **k)
    f = GU(cadera=(0, -.110, .020), giro=(4, -10, 0), torso=(5, -10, 0), cabeza=(0, 4, 0), **SUELO(.42, .40), manoD=D_((.120, 1.400, .780), (-.05, .92, .38), (0, -.2, .98), .0), llama=1.6, alas=(26, .20), **SANTO)
    return claves([(0, G0()), (.10, P_(-50)), (.20, P_(60, boca=4)), (.31, P_(160)), (.42, P_(255)), (.58, f), (.74, f), (1.02, G0())])
def _santuario():
    """Clava el cayado con las dos manos y el lugar entero pasa a ser suyo. Se levanta despacio, con las alas a medio abrir."""
    a = GU(cadera=(0, .010, -.010), giro=(-3, 0, 0), torso=(-9, 0, 0), cabeza=(-13, 0, 0), **B2((.160, 1.420, .420), (.02, 1, .02), .10, -.14, (.96, 0, .28), polo=(1.0, -.2, -.4), polo2=(1.0, -.2, -.4)), parpadoD=.05, parpadoI=.05); g = GU(cadera=(0, -.270, .030), giro=(10, 0, 0), torso=(17, 0, 0), cabeza=(3, 0, 0), pieD=PD(.080, .230, 0, 16), pieI=PI_(-.080, -.200, 0, 26, -30), **B2((.160, .985, .470), (.0, 1, .03), .02, -.22, (.98, 0, .20)), llama=2.6, alas=(60, .70), alaz=(.6, -20), viento=-1.6, gola=.3, **SANTO)
    h = GU(cadera=(0, -.020, 0), giro=(-3, 0, 0), torso=(-9, 0, 0), cabeza=(-17, 0, 0), manoD=D_((.740, 1.560, .260), (.62, .75, .25), (-.1, .5, .85), .02, 'T', (.9, -.6, -.4)), **SUELO(.42, .36), llama=2.0, alas=(48, .50), alaz=(.85, 6), viento=-.5, **SANTO); f = GU(cadera=(0, -.090, 0), torso=(2, 0, 0), cabeza=(-4, 0, 4), manoD=D_((.500, 1.260, .480), (.2, .7, .7), (0, -.2, .95), .12), alaz=(.3, -14), alas=(20, .15), llama=1.3, **SANTO)
    return claves([(0, G0()), (.125, a), (.20, g), (.42, con(g, cadera=(0, -.255, .025), alaz=(.6, -8))), (.80, h), (1.14, con(h, alaz=(.85, -6))), (1.38, f), (1.75, G0())])
def fx_clava(t, W, pos): return polvo(t, .195, V(-.18, .05, .48), 5, .8, .44, base=0, abre=.55)

# ------------------------------------------------------------------------------ castigo
def _rayo_sagrado():
    """El cayado como una lanza, y el rayo que sale de la estrella. Lo echa para atrás a él también."""
    a = GU(cadera=(-.030, -.130, -.050), giro=(3, -36, 0), torso=(5, -20, 4), cabeza=(2, 30, -3), pieI=PI_(t=0, a=-46), manoD=D_((.330, 1.280, .640), (.05, .75, .65), (0, -.4, .9), .1), **B1((.500, 1.100, .020), (-.10, .08, .99), -.05, (0, 1, 0), d=(-.1, -.4, .9), polo=(1.0, -.3, -.7))); g = GU(cadera=(.030, -.160, .085), giro=(7, 12, 0), torso=(9, 12, -3), cabeza=(3, -6, 3), pieD=PD(.050, .340, 0, 12), pieI=PI_(t=44, a=-30), manoD=D_((.640, 1.040, -.040), (.7, .1, .5), (0, -.8, .4), .12), **B1((.230, 1.180, .660), (-.05, .06, 1), -.28, (0, 1, 0), d=(.3, -.7, .5), polo=(.95, -.55, -.45)), llama=2.6, sereno=1, cejaD=.08, cejaI=.08, boca=6)
    s = con(g, cadera=(.020, -.150, .040), torso=(4, 10, -3), **B1((.250, 1.210, .590), (-.05, .13, .99), -.28, (0, 1, 0), d=(.3, -.7, .5), polo=(.95, -.55, -.45)), llama=1.8, boca=3); r = GU(cadera=(0, -.110, 0), giro=(4, -8, 0), torso=(5, 0, 0), parpadoD=.75, parpadoI=.05, cejaI=.12, **B1((.480, 1.060, .540), (.04, .82, .58), -.10))
    return claves([(0, G0()), (.115, a), (.20, g), (.30, s), (.44, con(s, cadera=(.018, -.150, .045))), (.60, r), (.86, G0())], suma=tiembla(.21, .44, .8, 21))
def _martillo_de_luz():
    """Levanta el cayado con las dos manos: arriba, muy arriba, el martillo. Lo baja con todo el cuerpo y los dos caen a la vez. Perdón."""
    a = GU(cadera=(0, .010, -.030), giro=(-6, 0, 0), torso=(-15, 0, 0), cabeza=(-14, 0, 0), **B2((.110, 1.720, .180), (.04, .86, -.50), .05, -.22, (0, .3, 1), polo=(1.0, .1, -.3), polo2=(1.0, .1, -.3)), pieD=PD(.050, .170, 0, 10), pieI=PI_(-.070, -.170, 0, 14, -30), parpadoD=.0, parpadoI=.0, cejaD=.1, cejaI=.1, boca=6, llama=1.8, alas=(40, .30)); a2 = con(a, cadera=(0, .030, -.045), torso=(-18, 0, 0), llama=2.2)
    g = GU(cadera=(0, -.265, .080), giro=(14, 0, 0), torso=(25, 0, 0), cabeza=(-4, 0, 0), pieD=PD(.080, .330, 0, 16), pieI=PI_(-.080, -.230, 0, 40, -30), **B2((.075, .860, .930), (0, -.36, .93), -.02, -.24, (0, .9, .4)), llama=2.8, alas=(56, .50), viento=-1.6, boca=9, sereno=1, cejaD=.08, cejaI=.08); r = GU(cadera=(0, -.150, .020), giro=(7, -8, 0), torso=(10, 0, 0), cabeza=(0, 4, 0), **B1((.420, .990, .540), (.06, .80, .60), -.05), parpadoD=.80, parpadoI=.05, cejaI=.12)
    return claves([(0, G0()), (.20, a), (.40, a2), (.52, con(g, cadera=(0, -.10, .02), giro=(4, 0, 0), torso=(4, 0, 0), **B2((.090, 1.420, .620), (.02, .62, .78), .02, -.26, (0, .6, .8)))), (.60, g), (.78, con(g, viento=0, llama=1.5, boca=3, cadera=(0, -.255, .075))), (.96, r), (1.25, G0())])
def fx_martillo(t, W, pos): return polvo(t, .595, V(0, .05, 1.10), 5, .9, .46, base=0, abre=.6)
def _chispas_santas():
    """Le da un zarpazo a la estrella como a una campanita. La chispa sale saltando de uno en uno; a él se le van los ojos detrás."""
    a = GU(cadera=(0, -.105, -.020), giro=(3, -8, 0), torso=(3, 10, 0), cabeza=(-6, -12, 3), **B1((.330, .980, .430), (-.20, .93, .30)), manoD=D_((.420, 1.800, .420), (-.1, .9, .4), (-.6, -.2, .8), .3, polo=(1.0, .0, -.4)), pupila=1.0, parpadoD=.0, parpadoI=.0); g = GU(cadera=(.010, -.120, .040), giro=(5, -16, 0), torso=(7, -16, 0), cabeza=(0, 4, 0), **B1((.360, 1.000, .400), (-.02, .95, .30)), manoD=D_((-.060, 1.760, .780), (-.55, .25, .80), (-.80, -.40, .20), .45, polo=(1.0, -.2, -.4)), llama=2.2, boca=7, **{**CONTENTO, 'pupila': 1.0}); s = con(g, manoD=D_((-.120, 1.440, .760), (-.65, -.20, .70), (-.5, -.8, 0), .40), torso=(8, -20, 0), cabeza=(2, -14, 0), llama=1.3); m_ = GU(cadera=(0, -.090, .010), cabeza=(-2, 16, -5), torso=(3, 4, 0), **{**CONTENTO, 'pupila': 1.0})
    return claves([(0, G0()), (.115, a), (.20, g), (.30, s), (.48, m_), (.58, m_), (.82, G0())])
def _estrella_fugaz():
    """Apunta al cielo, la ve venir y pide un deseo con los ojos cerrados. Después la baja con el cayado justo donde quería."""
    a = GU(cadera=(0, -.130, 0), giro=(5, -6, 0), torso=(6, 0, 0), cabeza=(-6, 0, 0), **B1((.560, 1.020, .420), (-.02, .90, .42))); g = GU(cadera=(0, .010, -.010), giro=(-3, -6, 0), torso=(-9, 0, 0), cabeza=(-27, 0, 0), **ALTO(.520, 1.600, .260, (.03, .98, .14)), manoD=D_((.330, 1.250, .480), (-.1, .8, .55), (0, -.3, .9), .25, 'T'), llama=1.8, pieD=pie(.045, 0, .150, 14, 12), **{**ASOMBRO, 'sonrie': (.8, .8)}); d = con(g, cabeza=(-20, 0, 4), manoD=D_((.120, 1.290, .500), (-.45, .85, .10), (-.2, 0, -1), .5, 'T'), sonrie=(1, 1), **{**{k: v for k, v in SANTO.items() if k != 'sonrie'}})
    b = GU(cadera=(.010, -.170, .060), giro=(6, 6, 0), torso=(10, 8, 0), cabeza=(-2, 0, 0), pieD=PD(.050, .320, 0, 10), pieI=PI_(t=34, a=-32), **B1((.250, 1.130, .660), (-.04, .16, .99), -.24, (0, 1, 0), d=(.3, -.6, .6), polo=(.95, -.55, -.45)), manoD=D_((.600, 1.080, .060), (.6, .2, .7), (0, -.8, .4), .12), llama=2.4, boca=9, alas=(30, .2), **{**CONTENTO, 'parpB': (.2, .2)})
    return claves([(0, G0()), (.10, a), (.20, g), (.36, g), (.50, d), (.72, d), (.86, con(g, cabeza=(-20, 0, 0)))  , (1.00, b), (1.18, con(b, llama=1.3, boca=3)), (1.50, G0())])
def _juicio():
    """Serio por una vez. Junta toda la luz en la palma, allá arriba, y la baja como un juez. La columna cae con ella."""
    a = GU(cadera=(0, -.030, -.020), giro=(-3, -8, 0), torso=(-9, -6, 0), cabeza=(-13, 4, 0), manoD=D_((.330, 1.960, .200), (-.05, .98, .12), (0, .1, 1), .05, 'T', (1.0, -.1, -.3)), **SUELO(.46, .36), alaz=(.55, 10), alas=(44, .40), llama=2.0, **SOLEMNE); a2 = con(a, alaz=(.95, -6), alas=(56, .60), llama=2.8, manoD=D_((.330, 2.010, .160), (-.05, .98, -.05), (0, -.1, 1), .55, 'T', (1.0, -.1, -.3)), viento=-.8)
    g = GU(cadera=(.010, -.200, .060), giro=(8, -14, 0), torso=(12, -14, 0), cabeza=(-4, 8, 0), pieD=PD(.060, .310, 0, 12), pieI=PI_(-.080, -.210, 0, 30, -34), manoD=D_((.170, 1.010, .860), (0, -.05, 1), (0, -1, .05), .0), **SUELO(.48, .34), alaz=(1, -34), alas=(66, .75), llama=3.0, viento=-1.8, gola=.3, boca=8, **SOLEMNE); s = con(g, cadera=(.008, -.185, .050), alaz=(1, -16), boca=2, viento=-.4, llama=1.9); f = GU(cadera=(0, -.110, 0), torso=(4, 0, 0), cabeza=(3, 0, 5), manoD=D_((.250, 1.130, .500), (-.3, .75, .55), (-.2, -.2, -.9), .3), alaz=(.35, -30), alas=(20, .15), **SANTO)
    return claves([(0, G0()), (.20, a), (.52, a2), (.70, g), (.98, s), (1.16, con(s, alaz=(1, -26))), (1.40, f), (1.80, G0())], suma=tiembla(.72, 1.10, .7, 19))

MILAGROS = {                                                                                                             # habilidad: (animación, segundos que dura, cuándo suelta, de dónde)
    'luz_curativa': ('Luz_curativa', 1.40, .80, 'palma'), 'circulo_de_luz': ('Circulo_de_luz', .95, .20, 'pies'), 'bendicion': ('Bendicion', 1.30, .20, 'palma'), 'oracion': ('Oracion', 2.25, 1.50, 'cielo'), 'renacer': ('Renacer', 1.80, .20, 'cuerpo'),
    'escudo_de_luz': ('Escudo_de_luz', .92, .20, 'cuerpo'), 'purificar': ('Purificar', 1.20, .20, 'palma'), 'luz_cegadora': ('Luz_cegadora', 1.08, .20, 'estrella'), 'barrera_sagrada': ('Barrera_sagrada', 1.02, .20, 'cuerpo'), 'santuario': ('Santuario', 1.75, .20, 'pies'),
    'rayo_sagrado': ('Rayo_sagrado', .86, .20, 'estrella'), 'martillo_de_luz': ('Martillo_de_luz', 1.25, .60, 'cielo'), 'chispas_santas': ('Chispas_santas', .82, .20, 'estrella'), 'estrella_fugaz': ('Estrella_fugaz', 1.50, 1.00, 'cielo'), 'juicio': ('Juicio', 1.80, .70, 'cielo')}
FX = {'circulo_de_luz': fx_golpecito, 'santuario': fx_clava, 'martillo_de_luz': fx_martillo}
def clips(): return [(n, T, globals()['_' + h](), FX.get(h), 60, ('G', 'G'), CL) for h, (n, T, ts, de_) in MILAGROS.items()]
