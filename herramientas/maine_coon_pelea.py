"""El Maine Coon jugable, peleando: la seguidilla de tres golpes, los zarpazos cuando no lleva arma, un gesto propio para cada una de sus quince habilidades,
y lo que le pasa cuando le pegan.

Los segundos salen del juego: el golpe normal entra a los 0,32 s; las habilidades de arma, a los 0,20 s (golpe_arma.gd, PREPARA), y las que son para él
mismo, en el acto. Los giros completos (tajo giratorio, torbellino) los da el juego: acá solo se pone la postura.
Todos salen de Guardia y vuelven a Guardia; el juego les corta la entrada con una mezcla corta.
"""
from maine_coon_clips import *
import maine_coon_clips as C

TG = .80                                                                                                                # lo que dura un golpe normal
def f_(x, y, z): return V(x, y, z)
def suelto_D(c, d=(.35, .30, .90), n=(0, -1, .2), cierra=.15, **k): return palma('D', c, d, n, cierra, 'R', polo=(1.0, -.35, -.55), **k)       # la izquierda suelta, haciendo contrapeso

# ------------------------------------------------------------------------------ la seguidilla
def _ataque1():
    """De arriba a la derecha hacia abajo a la izquierda, con todo el cuerpo detrás."""
    a = GU(cadera=(-.045, -.120, -.070), giro=(-2, -46, 0), torso=(-5, -24, 6), cabeza=(2, 6, -4), pieD=pie(.045, 0, .250, 0, 6), pieI=pie(-.090, 0, -.240, 0, -48), manoD=suelto_D((.330, 1.300, .600)), **espada((-.430, 1.500, .010), (-.28, .62, -.74), (-.5, .5, .7), d=(.30, .55, .60), polo=(1.0, .15, -.5)), grune=(.3, .5), parpadoD=.30, parpadoI=.30)
    b = GU(cadera=(.010, -.130, .030), giro=(6, -14, 0), torso=(10, -4, 0), cabeza=(2, 2, 0), pieD=pie(.050, 0, .300, 0, 10), pieI=pie(-.085, 0, -.210, 26, -36), manoD=suelto_D((.330, 1.180, .420), (.2, .3, .9)), **espada((-.260, 1.420, .440), (-.52, .66, .54), (.3, -.6, .8), d=(.45, .20, .85), polo=(1.0, .1, -.6)), grune=(.7, .9), boca=8)
    g = GU(cadera=(.035, -.170, .075), giro=(10, 16, 0), torso=(16, 14, -4), cabeza=(4, 0, 2), pieD=pie(.050, 0, .330, 0, 12), pieI=pie(-.080, 0, -.200, 46, -30), **dos((.030, 1.080, .600), (.02, -.03, 1), (.75, -.66, 0)), grune=(1, 1), boca=13)
    h = con(g, giro=(12, 24, 0), torso=(20, 26, -6), cadera=(.045, -.180, .080), **espada((.250, .900, .480), (.86, -.36, .38), (.3, -.8, -.4), d=(.55, -.35, .5), polo=(1.0, -.2, -.6)), manoD=suelto_D((.520, .960, -.100), (.3, -.6, -.5), (0, 0, -1)))
    s = con(h, giro=(9, 26, 0), torso=(15, 30, -5), cadera=(.035, -.150, .060), **espada((.330, .880, .300), (.80, -.28, -.52), (.3, -.8, -.4), d=(.60, -.35, .45), polo=(1.0, -.2, -.6)), grune=(.6, .8), boca=6)
    return claves([(0, G0()), (.15, a), (.245, b), (.325, g), (.385, h), (.50, s), (TG, G0())])
def _ataque2():
    """El revés: sube desde abajo a la izquierda hasta arriba a la derecha."""
    a = GU(cadera=(.030, -.170, .010), giro=(8, 20, 0), torso=(16, 28, -4), cabeza=(4, -2, 0), pieD=pie(.050, 0, .270, 0, 14), pieI=pie(-.085, 0, -.210, 14, -34), **espada((.310, .860, .300), (.72, -.30, -.62), (.3, -.8, -.4), d=(.60, -.35, .45), polo=(1.0, -.2, -.6)), manoD=suelto_D((.560, .980, -.080), (.3, -.6, -.5), (0, 0, -1)), grune=(.4, .6))
    b = con(a, cadera=(.020, -.150, .050), giro=(6, 6, 0), torso=(10, 10, 0), **dos((.140, .940, .560), (.76, -.16, .62), (-.6, .7, .3)), grune=(.8, .9), boca=8)
    g = GU(cadera=(-.010, -.110, .070), giro=(3, -12, 0), torso=(2, -10, 3), cabeza=(0, 0, -2), pieD=pie(.050, 0, .300, 0, 10), pieI=pie(-.085, 0, -.210, 30, -36), **dos((-.040, 1.120, .610), (.02, .10, 1), (-.75, .66, 0)), grune=(1, 1), boca=14)
    h = con(g, giro=(-1, -26, 0), torso=(-6, -20, 6), cadera=(-.030, -.080, .040), **espada((-.330, 1.400, .430), (-.74, .60, .30), (-.4, .4, .8), d=(.40, .40, .80), polo=(1.0, .1, -.5)), manoD=suelto_D((.420, 1.120, .420)))
    s = con(h, giro=(-2, -32, 0), torso=(-7, -22, 6), **espada((-.440, 1.480, .170), (-.66, .62, -.42), (-.5, .5, .7), d=(.35, .50, .70), polo=(1.0, .15, -.5)), grune=(.6, .8), boca=6)
    return claves([(0, G0()), (.13, a), (.245, b), (.325, g), (.390, h), (.50, s), (TG, G0())])
def _ataque3():
    """El remate: un saltito, el mandoble por encima del hombro y de lleno contra el suelo."""
    a = GU(raiz=(0, .050, 0), cadera=(-.030, .030, -.050), giro=(-8, -30, 0), torso=(-12, -20, 6), cabeza=(6, 4, -2), pieD=pie(.050, .110, .180, 0, 10, 10), pieI=pie(-.080, .020, -.200, 30, -36), manoD=suelto_D((.300, 1.480, .540), (.2, .5, .8)), **espada((-.500, 1.700, .060), (-.20, .52, -.83), (.2, .8, .5), d=(.20, .80, .45), polo=(1.0, .25, -.3)), grune=(.6, .7), boca=10, gola=.25, parpadoD=.18, parpadoI=.18)
    a2 = con(a, raiz=(0, .110, .020), torso=(-15, -22, 6), pieI=pie(-.080, .100, -.180, 0, -36, 30))
    b = GU(raiz=(0, .070, .060), cadera=(0, -.040, .030), giro=(8, -8, 0), torso=(12, -6, 0), cabeza=(6, 2, 0), pieD=pie(.050, .030, .330, 0, 10, -8), pieI=pie(-.085, 0, -.180, 30, -34), manoD=suelto_D((.260, 1.260, .600), (0, .1, 1)), **espada((-.260, 1.560, .420), (-.20, .82, .52), (.1, -.5, .85), d=(.30, .30, .90), polo=(1.0, .1, -.5)), grune=(1, 1), boca=18, gola=.3)
    g = GU(raiz=(0, 0, .080), cadera=(.010, -.240, .070), giro=(18, 2, 0), torso=(28, 4, 0), cabeza=(8, 0, 0), pieD=pie(.055, 0, .360, 0, 12), pieI=pie(-.085, 0, -.200, 44, -30), **dos((-.010, .900, .640), (.02, -.10, 1), (0, -1, -.1)), grune=(1, 1), boca=22, gola=.3)
    h = con(g, cadera=(.010, -.290, .070), giro=(21, 3, 0), torso=(33, 4, 0), cabeza=(6, 0, 0), **dos((-.005, .720, .600), (.02, -.335, .94), (0, -1, -.3)), boca=16)
    s = con(h, cadera=(.010, -.270, .060), torso=(30, 4, 0), **dos((-.005, .735, .600), (.02, -.330, .94), (0, -1, -.3)), boca=6, grune=(.6, .8))
    return claves([(0, G0()), (.13, a), (.18, a2), (.255, b), (.325, g), (.370, h), (.52, s), (TG, G0())])
def fx_ataque3(t, W, pos): c = fijo('a3', t, .372, en_hoja(W, pos, 1.70)*V(1, 0, 1) + V(0, .05, 0)); return polvo(t, .355, c, 6, .75, .42, base=0, abre=.55)
# ---- sin arma: dos zarpazos, uno con cada mano (entran a los 0,18 y a los 0,62 de la animación)
def _zarpazo(l, primero=True):
    sg = 1 if l == 'D' else -1; o = 'I' if l == 'D' else 'D'; G = GL0(); gd = {'mano' + o: puño(o, (-sg*.300, 1.130, .420), (sg*.25, .55, -.80), (sg*.20, .80, .52))}; pp = lambda c, d, n, ci=.42: {'mano' + l: palma(l, c, d, n, ci, 'R', polo=(1.0, .1, -.5), pulgar=.3)}
    a = GL(cadera=(sg*-.02, -.130, -.040), giro=(0, -10 + sg*24, 0), torso=(-2, sg*26, sg*-5), cabeza=(3, 0, 0), **pp((sg*.640, 1.640, .120), (sg*.10, .85, .50), (0, -.4, 1)), **gd, grune=(.4, .6)); g = GL(cadera=(sg*.03, -.180, .100), giro=(12, -10 - sg*16, 0), torso=(16, -sg*26, sg*4), cabeza=(5, 0, 0), pieD=pie(.050, 0, .300, 0, 10), pieI=pie(-.085, 0, -.200, 40, -32), **pp((-sg*.060, 1.080, .760), (-sg*.45, -.35, .80), (-sg*.5, -.75, -.3), .55), **gd, grune=(1, 1), boca=14); s = con(g, torso=(17, -sg*32, sg*4), **pp((-sg*.330, .860, .560), (-sg*.80, -.45, .30), (-sg*.3, -.6, -.7), .5), boca=8)
    return a, g, s
def _zarpazos(orden):
    """orden: qué mano pega primero."""
    (a1, g1, s1), (a2, g2, s2) = _zarpazo(orden[0]), _zarpazo(orden[1]); a12 = con(a2, **{'mano' + orden[0]: s1['mano' + orden[0]]}); return claves([(0, GL0()), (.075, a1), (.150, g1), (.215, s1), (.385, a12), (.500, g2), (.565, s2), (TG, GL0())])

# ------------------------------------------------------------------------------ habilidades de arma: el golpe a los 0,20 s
T_GIR = .72
def _giratorio():
    """El juego lo hace girar entero a partir de los 0,20: él se agacha y estira el mandoble a lo ancho."""
    a = GU(cadera=(-.020, -.200, 0), giro=(4, -34, 0), torso=(10, -40, 0), cabeza=(4, 0, 0), **espada((-.480, 1.020, .060), (-.80, -.05, -.60), (0, 0, 1), d=(.2, -.1, 1), polo=(1.0, -.2, -.5)), manoD=suelto_D((.200, 1.160, .620)), grune=(.7, .9)); g = GU(cadera=(0, -.260, 0), giro=(6, 0, 0), torso=(12, 20, 0), cabeza=(2, 0, 0), pieD=pie(.120, 0, .080, 0, 30), pieI=pie(-.120, 0, -.080, 20, -30), **espada((-.520, 1.000, .400), (-.93, .02, .36), (0, 0, 1), d=(.35, -.1, .9), polo=(1.0, -.2, -.4)), manoD=palma('D', (.820, 1.060, -.180), (.95, .05, -.30), (0, -1, 0), .1, polo=(1.0, -.4, -.5)), grune=(1, 1), boca=16, gola=.3, colaF=(0, 0, 0, .9), tela=(.6, 70)); s = con(g, cadera=(0, -.230, 0), torso=(12, 34, 0), boca=8, grune=(.6, .8))
    return claves([(0, G0()), (.14, a), (.215, g), (.50, s), (T_GIR, G0())])
T_TOR, V_TOR = 2.05, .30
def _torbellino():
    """Cinco vueltas seguidas: los pies van y vienen, la hoja sube y baja, y termina mareado."""
    g = GU(cadera=(0, -.200, 0), giro=(5, 0, 0), torso=(10, 14, 0), cabeza=(0, 0, 0), pieD=pie(.110, 0, .070, 0, 30), pieI=pie(-.110, 0, -.070, 20, -30), **espada((-.520, 1.060, .380), (-.95, .06, .30), (0, 0, 1), d=(.35, -.1, .9), polo=(1.0, -.2, -.4)), manoD=palma('D', (.840, 1.120, -.140), (.95, .15, -.25), (0, -1, 0), .1, polo=(1.0, -.4, -.5)), grune=(1, 1), boca=18, gola=.4, colaF=(0, 0, 0, .9), tela=(.7, 78)); m1 = con(g, cadera=(0, -.260, 0), **espada((-.520, .960, .380), (-.95, -.10, .30), (0, 0, 1), d=(.35, -.1, .9), polo=(1.0, -.2, -.4))); m2 = con(g, cadera=(0, -.150, 0), **espada((-.520, 1.160, .380), (-.93, .22, .30), (0, 0, 1), d=(.35, -.1, .9), polo=(1.0, -.2, -.4)))
    ma = GU(cadera=(.050, -.090, .020), giro=(4, -10, 7), torso=(8, -4, -9), cabeza=(4, 8, 12), parpadoD=.42, parpadoI=.16, cenoD=-6, cenoI=-10, grune=(0, 0), sonrie=(-.2, .4), boca=8, lengua=(.7, .5), gola=.1, manoD=suelto_D((.620, 1.080, .300), (.8, .2, .5)), **espada((-.360, .990, .430), (-.55, -.62, .56), (0, 0, 1), polo=(1.0, -.3, -.5))); mb = con(ma, cadera=(-.040, -.080, .010), giro=(2, -20, -5), torso=(6, -8, 8), cabeza=(4, -8, -10), mirada=(8, 6))
    def suma(p, t):
        k = tramo(t, .16, 1.66, .08, .10); a = TAU*(t - .20)/V_TOR
        p['pieD'][1] += .075*k*max(0, math.sin(a)); p['pieI'][1] += .075*k*max(0, -math.sin(a)); p['pieD'][2] += .10*k*math.cos(a); p['pieI'][2] -= .10*k*math.cos(a)
        q = tramo(t, 1.62, 2.0, .06, .06); mas(p, mirada=(12*q*math.sin(TAU*t*4), 9*q*math.cos(TAU*t*4)))
    return claves([(0, G0()), (.15, con(g, torso=(10, -36, 0))), (.22, g), (.60, m1), (1.00, m2), (1.40, m1), (1.64, g), (1.78, ma), (1.92, mb), (T_TOR, G0())], suma=suma)
T_EMB = .74
def _embestida():
    """El hombro del león por delante, la cabeza detrás y el mandoble volando a la espalda. El juego lo lleva cinco bloques en 0,4 s."""
    e_ = dict(espada((-.560, .960, -.260), (-.42, .34, -.84), (0, 0, 1), d=(-.1, -.8, .5), polo=(1.0, -.1, -.6)))
    a = GU(cadera=(0, -.190, -.050), giro=(20, -48, 0), torso=(16, -22, 0), cabeza=(6, 0, 0), pieD=pie(.050, 0, .200, 0, 10), pieI=pie(-.085, 0, -.260, 30, -36), manoD=puño('D', (.100, 1.200, .560), (-.3, .9, .2), (-.8, -.2, .5)), **e_, grune=(1, 1), boca=12)
    c1 = GU(cadera=(0, -.170, .060), giro=(30, -56, 0), torso=(14, -20, 0), cabeza=(8, 0, 4), pieD=pie(.050, .060, .420, 0, 10, -14), pieI=pie(-.080, .130, -.420, 0, -20, 56), manoD=puño('D', (.060, 1.150, .560), (-.3, .9, .2), (-.8, -.2, .5)), **e_, grune=(1, 1), boca=20, gola=.2, colaF=(0, 0, 0, 1), orejaD=(-26, 10, 0), orejaI=(-26, 10, 0), viento=2.2); c2 = con(c1, cadera=(0, -.130, .060), pieD=pie(.050, .150, -.380, 0, 10, 60), pieI=pie(-.080, .050, .400, 0, -20, -14))
    g = GU(cadera=(0, -.160, .150), giro=(14, -44, 0), torso=(4, -34, 0), cabeza=(0, 0, 0), pieD=pie(.060, 0, .400, 0, 10), pieI=pie(-.085, 0, -.160, 30, -36), manoD=puño('D', (.120, 1.250, .660), (-.3, .9, .2), (-.8, -.2, .5)), **e_, grune=(1, 1), boca=22, gola=.4)
    return claves([(0, G0()), (.055, a), (.14, c1), (.25, c2), (.34, con(c1, pieD=pie(.055, .03, .420, 0, 10, -8))), (.41, g), (.50, g), (T_EMB, G0())])
T_EST = .78
def _estocada():
    """Se recoge entero y clava la punta derecho, con el brazo y la pierna hasta el final."""
    a = GU(cadera=(-.030, -.140, -.120), giro=(0, -54, 0), torso=(2, -22, 0), cabeza=(2, 8, 0), pieD=pie(.045, 0, .200, 0, 4), pieI=pie(-.090, 0, -.260, 0, -56), **espada((-.420, 1.240, -.060), (.18, .02, 1), (0, 1, 0), d=(-.2, -.6, .1), polo=(1.0, .2, -.8)), manoD=suelto_D((.260, 1.260, .640), (0, .2, 1)), grune=(.5, .7), parpadoD=.42, parpadoI=.42, cenoD=13, cenoI=13)
    g = GU(cadera=(.010, -.255, .200), giro=(12, 6, 0), torso=(15, 22, 0), cabeza=(6, 0, 0), pieD=pie(.050, 0, .560, 0, 6), pieI=pie(-.085, 0, -.260, 52, -26), **espada((-.120, 1.180, .860), (.03, -.015, 1), (0, 1, 0), d=(.1, -.8, .1), polo=(1.0, -.2, -.5)), manoD=palma('D', (.560, 1.180, -.420), (.3, .4, -.85), (0, 0, -1), .1), grune=(1, 1), boca=20, colaF=(0, 0, 0, 1)); g2 = con(g, cadera=(.010, -.262, .212), **espada((-.110, 1.175, .885), (.03, -.015, 1), (0, 1, 0), d=(.1, -.8, .1), polo=(1.0, -.2, -.5)))
    return claves([(0, G0()), (.115, a), (.205, g), (.40, g2), (T_EST, G0())])
T_PAR = 1.10
def _partidor():
    """Desde lo más alto, y la hoja queda clavada en el suelo: tiene que tironear para sacarla."""
    a = GU(raiz=(0, .060, 0), cadera=(-.030, .050, -.060), giro=(-10, -26, 0), torso=(-18, -20, 6), cabeza=(8, 4, 0), pieD=pie(.050, .080, .160, 0, 10, 10), pieI=pie(-.080, .030, -.200, 30, -36), manoD=suelto_D((.280, 1.520, .520), (.1, .6, .8)), **espada((-.500, 1.740, .020), (-.12, .42, -.90), (.2, .9, .3), d=(.20, .85, .35), polo=(1.0, .25, -.3)), grune=(.8, .9), boca=16, gola=.4, parpadoD=.12, parpadoI=.12)
    b = GU(raiz=(0, .080, .060), cadera=(0, -.030, .030), giro=(8, -6, 0), torso=(14, -4, 0), cabeza=(8, 0, 0), pieD=pie(.050, .040, .320, 0, 10, -8), pieI=pie(-.085, .020, -.180, 10, -34), manoD=suelto_D((.220, 1.280, .620), (0, .1, 1)), **espada((-.220, 1.560, .460), (-.10, .74, .66), (.1, -.6, .8), d=(.30, .30, .90), polo=(1.0, .1, -.5)), grune=(1, 1), boca=26, gola=.5)
    g = GU(raiz=(0, 0, .080), cadera=(.010, -.330, .080), giro=(24, 2, 0), torso=(34, 4, 0), cabeza=(8, 0, 0), pieD=pie(.060, 0, .380, 0, 12), pieI=pie(-.090, 0, -.200, 46, -30), **dos((-.005, .680, .620), (.02, -.42, .90), (0, -1, -.4)), grune=(1, 1), boca=26, gola=.5); g2 = con(g, cadera=(.010, -.310, .060), torso=(32, 4, 0), boca=8, gola=.2)
    t1 = con(g2, cadera=(0, -.300, -.020), giro=(12, 2, 0), torso=(20, 4, 0), cabeza=(14, 0, 0), sonrie=(-.3, -.3), grune=(.6, .8), parpadoD=.60, parpadoI=.60, **dos((-.005, .720, .560), (.02, -.42, .90), (0, -1, -.4)))
    return claves([(0, G0()), (.10, a), (.165, b), (.215, g), (.40, g2), (.58, t1), (.66, g2), (.76, t1), (.88, con(G0(), cadera=(-.01, -.09, -.10), torso=(-4, -8, 0), cabeza=(-4, 2, 0))), (T_PAR, G0())])
def fx_partidor(t, W, pos): c = fijo('par', t, .222, en_hoja(W, pos, 1.55)*V(1, 0, 1) + V(0, .05, 0)); return junta(polvo(t, .205, c, 8, 1.05, .55, base=0, abre=.70))
T_REY = 1.05
def _rey():
    """El corte del rey: ancho, lento de cargar y con el pecho afuera. Al terminar queda posando un instante."""
    a = GU(cadera=(-.040, -.150, -.060), giro=(0, -48, 0), torso=(0, -42, 0), cabeza=(0, 6, 0), **espada((-.480, 1.180, -.180), (-.50, .10, -.86), (-.8, 0, .5), d=(-.1, -.2, 1), polo=(1.0, .1, -.6)), manoD=suelto_D((.200, 1.240, .640), (-.1, .2, 1)), grune=(.4, .6), gola=.4)
    g = GU(cadera=(.010, -.190, .070), giro=(6, -6, 0), torso=(8, -6, 0), cabeza=(2, 0, 0), pieD=pie(.055, 0, .310, 0, 14), pieI=pie(-.085, 0, -.200, 34, -34), **dos((-.090, 1.120, .610), (-.36, .02, .93), (.93, 0, .36)), grune=(1, 1), boca=20, gola=.5)
    h = con(g, cadera=(.050, -.170, .060), giro=(6, 26, 0), torso=(6, 34, 0), cabeza=(0, 4, 0), **espada((.330, 1.150, .430), (.95, .06, .30), (0, 0, 1), d=(.65, .1, .4), polo=(1.0, -.2, -.5)), manoD=palma('D', (.780, 1.180, -.260), (.9, .2, -.4), (0, -1, 0), .1), boca=12)
    s = con(P0(), cadera=(.020, -.020, .020), giro=(-2, 20, 0), torso=(-8, 22, 0), cabeza=(-9, 6, 0), pieD=pie(.055, 0, .310, 0, 14), pieI=pie(-.085, 0, -.200, 20, -34), **espada((.120, 1.300, .560), (.72, .62, .32), (0, 0, 1), d=(.5, .1, .6), polo=(1.0, -.2, -.5)), manoD=palma('D', (.820, 1.060, -.160), (.95, .1, -.3), (0, -1, 0), .1), sonrie=(1, .6), parpadoD=.34, parpadoI=.38, gola=.3, colaF=(.4, 0, 0, .2))
    return claves([(0, G0()), (.13, a), (.215, g), (.34, h), (.56, s), (.80, s), (T_REY, G0())])
T_DOB = .82
def _tajo_doble():
    """Dos medias lunas cruzadas: baja y, sin parar, sube del otro lado."""
    A1, A2 = _ataque1(), _ataque2(); return claves([(0, G0()), (.10, con(A1(.15), cadera=(-.03, -.12, -.03))), (.20, A1(.325)), (.265, A1(.385)), (.33, A2(.14)), (.42, A2(.325)), (.485, A2(.39)), (.58, A2(.50)), (T_DOB, G0())])
T_POM = .72
def _pomo():
    """Corto y feo: la hoja atrás y el pomo derecho a la cara."""
    a = GU(cadera=(-.030, -.130, -.050), giro=(2, -40, 0), torso=(2, -26, 0), cabeza=(2, 4, 0), **dos((-.340, 1.290, .200), (-.30, .52, -.80), (0, 1, .5), d=(.5, .3, .5)), grune=(.7, .9)); g = GU(cadera=(.030, -.160, .160), giro=(12, 8, 0), torso=(16, 22, 0), cabeza=(6, 0, 0), pieD=pie(.050, 0, .420, 0, 10), pieI=pie(-.085, 0, -.180, 44, -30), **dos((-.060, 1.260, .640), (-.22, .40, -.89), (0, 1, .5), d=(.6, .3, .3)), grune=(1, 1), boca=14); g2 = con(g, cadera=(.030, -.155, .150))
    return claves([(0, G0()), (.115, a), (.205, g), (.32, g2), (T_POM, G0())])
T_APL = 1.00
def _aplastante():
    """El juego lo lleva dos bloques por el aire y cae a los 0,50: arriba se arquea con el mandoble detrás de la nuca, y aterriza con la hoja por delante."""
    a = GU(cadera=(0, -.260, -.040), giro=(20, -10, 0), torso=(22, -6, 0), cabeza=(-8, 0, 0), manoD=suelto_D((.560, .860, -.240), (.2, -.6, -.6), (0, 0, -1)), **espada((-.480, .940, -.060), (-.4, .3, -.85), (0, 0, 1), d=(0, -.8, .5), polo=(1.0, 0, -.6)), grune=(.5, .7)); b = GU(cadera=(0, .020, 0), giro=(-14, -16, 0), torso=(-20, -14, 0), cabeza=(14, 6, 0), pieD=pie(.050, .240, .160, 0, 10, 30, 0, 1), pieI=pie(-.070, .170, -.200, 0, -14, 60, 0, 1), manoD=suelto_D((.330, 1.600, .420), (.2, .8, .5)), **espada((-.480, 1.760, -.020), (-.08, .30, -.95), (.2, .9, .3), d=(.20, .85, .30), polo=(1.0, .25, -.3)), grune=(1, 1), boca=26, gola=.5, colaF=(.6, 0, 0, .3)); g = GU(cadera=(.010, -.340, .060), giro=(26, 2, 0), torso=(34, 4, 0), cabeza=(6, 0, 0), pieD=pie(.120, 0, .300, 0, 26), pieI=pie(-.120, 0, -.160, 30, -34), **dos((-.005, .660, .620), (.02, -.40, .91), (0, -1, -.4)), grune=(1, 1), boca=26, gola=.5, tela=(.5, 78)); s = con(g, cadera=(.010, -.310, .050), torso=(31, 4, 0), boca=8, gola=.2)
    return claves([(0, G0()), (.07, a), (.20, b), (.36, b), (.43, con(b, giro=(4, -6, 0), torso=(6, -4, 0), **espada((-.220, 1.560, .460), (-.10, .74, .66), (.1, -.6, .8), d=(.30, .30, .90), polo=(1.0, .1, -.5)))), (.505, g), (.70, s), (T_APL, G0())])
def fx_aplastante(t, W, pos): return junta(polvo(t, .495, V(0, .05, .5), 8, 1.2, .55, base=0, abre=.85))

# ------------------------------------------------------------------------------ habilidades para él mismo: en el acto
def ARRIBA(**k): return con(**{**dict(cadera=(0, -.060, 0), giro=(-6, 0, 0), torso=(-14, 0, 0), cabeza=(-24, 0, 0), pieD=pie(.110, 0, .110, 0, 28), pieI=pie(-.110, 0, -.110, 0, -28), sonrie=(0, 0), **espada((-.620, 1.640, .240), (-.20, 1, .10), (1, 0, 0), d=(-.2, .1, 1), polo=(1.0, .1, -.4)), manoD=puño('D', (.720, 1.180, .280), (.15, .75, -.60), (.10, .60, .80), polo=(1.0, -.8, -.2))), **k})
T_GRI = 1.20
def _grito():
    """¡A mí! Levanta el mandoble al cielo y ruge."""
    a = ARRIBA(cadera=(0, -.130, 0), torso=(6, 0, 0), cabeza=(4, 0, 0), grune=(.6, .6), **espada((-.560, 1.260, .300), (-.25, .90, .20), (1, 0, 0), d=(.1, .1, 1))); g = ARRIBA(boca=44, grune=(1, 1), gola=.8, parpadoD=.36, parpadoI=.36, cenoD=15, cenoI=15, parpB=(.5, .5), orejaD=(-14, 20, -16), orejaI=(-14, 20, -16), lengua=(.25, 0), colaF=(.6, 0, 0, 0))
    def suma(p, t): k = tramo(t, .10, .92, .06, .16); mas(p, cabeza=(1.0*k*math.sin(TAU*t*17), 1.0*k*math.sin(TAU*t*13), 0), boca=2.0*k*math.sin(TAU*t*19), respira=1.2*k, gola=.05*k*math.sin(TAU*t*11))
    return claves([(0, G0()), (.055, a), (.13, g), (.90, con(g, cabeza=(-27, 0, 0))), (T_GRI, G0())], suma=suma)
T_RUG = 1.25
def _rugido():
    """Un rugido de león de verdad: agachado, la cabeza adelante y la melena entera parada."""
    a = GU(cadera=(0, -.060, -.060), giro=(-4, -16, 0), torso=(-8, -6, 0), cabeza=(-16, 2, 0), grune=(.6, .8), gola=.3, **espada((-.560, 1.020, -.060), (-.62, -.30, -.70), (0, 0, 1), d=(-.2, -.7, .6), polo=(1.0, -.1, -.6)), manoD=palma('D', (.560, 1.140, .180), (.4, .3, .85), (0, -1, 0), .3)); g = GU(cadera=(0, -.190, .060), giro=(14, -12, 0), torso=(20, -4, 0), cabeza=(-6, 0, 0), asoma=(.060, -.010), boca=48, grune=(1, 1), gola=1.0, parpadoD=.34, parpadoI=.34, cenoD=17, cenoI=17, parpB=(.6, .6), orejaD=(-16, 22, -18), orejaI=(-16, 22, -18), lengua=(.3, 0), **espada((-.620, .960, -.140), (-.66, -.24, -.71), (0, 0, 1), d=(-.2, -.7, .6), polo=(1.0, -.1, -.6)), manoD=palma('D', (.720, 1.000, .420), (.45, .10, .90), (-.2, -.9, .2), .45), colaF=(.5, 0, 0, .3), eriza=.55)
    def suma(p, t): k = tramo(t, .12, .98, .05, .16); mas(p, cabeza=(1.4*k*math.sin(TAU*t*16), 7*k*math.sin(TAU*t*1.15 + .4), 1.0*k*math.sin(TAU*t*12)), boca=2.5*k*math.sin(TAU*t*18), gola=.06*k*math.sin(TAU*t*10), respira=1.0*k, torso=(.8*k*math.sin(TAU*t*16), 0, 0))
    return claves([(0, G0()), (.07, a), (.15, g), (.96, g), (T_RUG, G0())], suma=suma)
T_MUR = 1.05
def _muro():
    """Clava el mandoble de punta delante de él y se planta detrás: de ahí no lo mueve nadie."""
    a = GU(cadera=(0, -.060, -.020), giro=(0, 0, 0), torso=(-4, 0, 0), cabeza=(0, 0, 0), **dos((-.040, 1.500, .560), (.05, -1, .06), (1, 0, 0), d=(.4, .3, .8), d2=(-.4, .3, .8)), grune=(.4, .5)); g = GU(cadera=(0, -.175, -.030), giro=(8, 0, 0), torso=(10, 0, 0), cabeza=(2, 0, 0), pieD=pie(.120, 0, .180, 0, 22), pieI=pie(-.120, 0, -.140, 8, -28), **dos((-.020, 1.330, .620), (.03, -1, .05), (1, 0, 0), d=(.4, .3, .8), d2=(-.4, .3, .8)), grune=(1, 1), parpadoD=.40, parpadoI=.40, cenoD=15, cenoI=15, gola=.35)
    return claves([(0, G0()), (.075, a), (.135, g), (.80, con(g, cadera=(0, -.185, -.020), gola=.15)), (T_MUR, G0())])
def fx_muro(t, W, pos): return polvo(t, .125, V(-.02, .05, .66), 5, .7, .40, base=0, abre=.45)
T_FOR = 1.25
def _fortaleza():
    """Dos golpes en el pecho y un pisotón: acá estoy."""
    e_ = espada((-.660, .980, .080), (-.70, -.40, .58), (0, 0, 1), d=(.1, -.8, .6), polo=(1.0, -.1, -.6)); a = GU(cadera=(0, -.050, 0), giro=(-2, 0, 0), torso=(-8, 8, 0), cabeza=(-8, 0, 0), manoD=puño('D', (.560, 1.330, .420), (-.25, .92, .2), (-.8, 0, .5), 'T'), **e_, grune=(.5, .5), pieD=pie(.120, 0, .100, 0, 26), pieI=pie(-.120, 0, -.080, 0, -26)); g = con(a, torso=(-3, -4, 0), manoD=puño('D', (.150, 1.180, .390), (-.10, .95, -.2), (-1, 0, .1), 'T'), boca=10, grune=(1, 1), gola=.25); p1 = con(a, pieD=pie(.120, .240, .150, 0, 26, -10), cadera=(-.060, -.040, 0), torso=(-10, 0, -8), manoD=puño('D', (.700, 1.420, .200), (.1, .9, .3), (0, .3, .9), 'T')); p2 = con(a, cadera=(0, -.190, 0), giro=(6, 0, 0), torso=(8, 0, 0), cabeza=(-6, 0, 0), manoD=puño('D', (.760, 1.020, .220), (.2, .3, .9), (.2, -.9, .3), 'T'), boca=22, grune=(1, 1), gola=.5)
    return claves([(0, G0()), (.08, a), (.15, g), (.27, a), (.345, g), (.52, p1), (.62, p2), (.95, con(p2, cadera=(0, -.150, 0), boca=4, gola=.2, grune=(.6, .7))), (T_FOR, G0())])
def fx_fortaleza(t, W, pos): return polvo(t, .612, V(.27, .05, .20), 6, .8, .45, base=0, abre=.55)
T_ALI = 1.35
def _aliento():
    """El segundo aliento: se inclina a tomar aire, se infla entero, y lo suelta con una sonrisa."""
    e_ = espada((-.600, .960, .100), (-.60, -.55, .58), (0, 0, 1), d=(.1, -.8, .6), polo=(1.0, -.1, -.6)); a = con(P0(), cadera=(0, -.150, -.010), giro=(12, 0, 0), torso=(20, 0, 0), cabeza=(22, 0, 0), parpadoD=.75, parpadoI=.75, manoD=palma('D', (.160, 1.120, .420), (-.9, .2, .2), (0, 0, -1), .1, 'T'), **e_, boca=8, sonrie=(-.2, -.2)); b = con(P0(), cadera=(0, .010, 0), giro=(-3, 0, 0), torso=(-15, 0, 0), cabeza=(-22, 0, 0), parpadoD=1, parpadoI=1, feliz=1.0, sonrie=(1, 1), manoD=palma('D', (.800, 1.240, .240), (.8, .5, .3), (0, .3, 1), .05, 'T'), **e_, respira=3.6, gola=.35, colaF=(.6, 0, 0, 0)); c = con(P0(), torso=(-4, 0, -3), cabeza=(-6, 0, 0), sonrie=(1, .7), boca=9, parpadoD=.05, parpadoI=.10, **e_)
    return claves([(0, G0()), (.16, a), (.26, a), (.62, b), (.86, b), (1.04, c), (T_ALI, G0())])
T_FUR = 1.70
def _furia():
    """Su definitiva: se encoge temblando y revienta. Desde ahí la melena, el filo y las hojas los sigue poniendo el juego diez segundos."""
    a = GU(cadera=(0, -.300, -.020), giro=(24, 0, 0), torso=(34, 0, 0), cabeza=(28, 0, 0), manoD=puño('D', (.160, .960, .420), (-.3, .8, .5), (-.8, -.2, .5), 'T'), **espada((-.360, .960, .420), (-.52, -.62, .58), (0, 0, 1), d=(.5, -.5, .6), polo=(1.0, -.2, -.5)), parpadoD=.95, parpadoI=.95, grune=(1, 1), gola=.0, pieD=pie(.100, 0, .100, 0, 24), pieI=pie(-.100, 0, -.100, 0, -24)); g = ARRIBA(cadera=(0, -.020, 0), torso=(-18, 0, 0), cabeza=(-27, 0, 0), boca=48, grune=(1, 1), gola=1.0, eriza=.6, parpadoD=.30, parpadoI=.30, cenoD=17, cenoI=17, parpB=(.5, .5), lengua=(.3, 0), manoD=palma('D', (.860, 1.360, .160), (.75, .55, .30), (0, .2, 1), .35), orejaD=(-14, 20, -16), orejaI=(-14, 20, -16), colaF=(.8, 0, 0, 0)); h = GU(cadera=(0, -.150, .020), torso=(14, -6, 0), grune=(1, 1), gola=.7, boca=14, cenoD=17, cenoI=17)
    def suma(p, t): q = tramo(t, .06, .30, .05, .03); k = tramo(t, .36, 1.22, .05, .20); mas(p, cadera=(.010*q*math.sin(TAU*t*23), 0, 0), cabeza=(1.4*k*math.sin(TAU*t*16), 1.2*k*math.sin(TAU*t*13), 0), boca=2.5*k*math.sin(TAU*t*18), gola=.06*k*math.sin(TAU*t*10), respira=1.4*k)
    return claves([(0, G0()), (.10, a), (.30, a), (.39, g), (1.18, g), (1.44, h), (T_FUR, G0())], suma=suma)

# ------------------------------------------------------------------------------ cuando le pegan
T_IMP, T_IMF = .42, .72
def _impacto():
    g = GU(cadera=(0, -.130, -.090), giro=(-6, -18, 0), torso=(-14, 8, 6), cabeza=(-15, 16, 12), parpadoD=.80, parpadoI=.60, cenoD=6, cenoI=6, grune=(1, .5), boca=12, gola=.35, orejaD=(-22, 14, 0), orejaI=(-22, 14, 0), pieI=pie(-.090, 0, -.270, 8, -40)); return claves([(0, G0()), (.055, g), (.13, con(g, cabeza=(-9, 12, 8), torso=(-9, 6, 4))), (T_IMP, G0())])
def _impacto_fuerte():
    """Uno de los que duelen: se dobla entero, retrocede dos pasos y sacude la cabeza."""
    g = GU(cadera=(0, -.190, -.150), giro=(10, -14, 0), torso=(24, 6, 0), cabeza=(-6, 10, 10), parpadoD=-.08, parpadoI=.05, cenoD=-8, cenoI=-8, cejaD=.2, cejaI=.2, grune=(.6, .6), boca=26, lengua=(.5, .2), gola=.6, orejaD=(-26, 16, 0), orejaI=(-26, 16, 0), pieD=pie(.050, .040, .160, 0, 10), pieI=pie(-.090, 0, -.300, 10, -40), pupila=0, manoD=palma('D', (.300, 1.020, .500), (-.6, .5, .5), (0, 0, -1), .2), **espada((-.560, 1.000, .180), (-.75, .10, .60), (0, 0, 1), d=(.2, -.6, .7), polo=(1.0, -.2, -.5))); b = GU(cadera=(0, -.130, -.110), torso=(2, -6, 0), cabeza=(8, 0, 0), parpadoD=1, parpadoI=1, grune=(1, 1), pieD=pie(.050, 0, .170, 0, 10), pieI=pie(-.090, 0, -.300, 6, -40))
    def suma(p, t): k = tramo(t, .30, .58, .05, .08); p['cabeza'][1] += 20*k*math.sin(TAU*(t - .30)*7.2); p['cabeza'][2] += 6*k*math.sin(TAU*(t - .30)*7.2 + 1)
    return claves([(0, G0()), (.06, g), (.17, con(g, torso=(20, 4, 0), cadera=(0, -.18, -.17))), (.32, b), (.56, b), (T_IMF, G0())], suma=suma)
T_ATU = 1.60
def p_aturdido(t):
    """Mareado: se bambolea con los ojos en espiral, la lengua afuera y las estrellas dándole vueltas."""
    T = T_ATU; a = TAU*t/T; s, c = math.sin(a), math.cos(a); p = GU(cadera=(0, -.110, 0), giro=(4, -10, 0), torso=(12, 0, 0), cabeza=(10, 0, 0), parpadoD=.44, parpadoI=.20, cenoD=-6, cenoI=-12, grune=(0, 0), sonrie=(-.3, .3), boca=11, lengua=(.9, .6), gola=0, orejaD=(8, 30, 0), orejaI=(6, 20, 0), pieD=pie(.090, 0, .100, 0, 20), pieI=pie(-.090, 0, -.090, 0, -24), manoD=palma('D', (.560, .860, .220), (.1, -.9, .4), (-1, 0, 0), .3), **espada((-.560, .880, .200), (-.30, -.66, .69), (0, 0, 1), d=(.1, -.7, .7), polo=(1.0, -.2, -.5)), colaF=(0, .7, 0, 0), cola=(0, 0, 0))
    mas(p, cadera=(.055*s, .012*c, .020*c), giro=(2*c, 6*s, 4*s), torso=(3*c, 5*s, -7*math.sin(a - .4)), cabeza=(6*math.cos(a - .6), 10*math.sin(a - .5), 11*math.sin(a - .7)), mirada=(11*math.cos(2*a), 8*math.sin(2*a)), manoD=mm(.05*math.sin(a - .8), 0, .04*c), manoI=mm(.04*math.sin(a - .8), 0, .03*c)); return p
def fx_aturdido(t, W, pos):
    c = en_cab(W, pos, 0, .50, -.02); return {f'Estrella{i}': (c + V(.42*math.cos(g), .045*math.sin(3*g), .42*math.sin(g)), ry(-g*2) @ rx(.2), .95 + .15*math.sin(2*g)) for i in range(5) for g in (TAU*(t/T_ATU + i/5),)}
T_CAE, T_CAI, T_LEV = 1.05, 3.2, 1.10
def _TUMBADO(**k):
    """De espaldas, los brazos abiertos, la lengua a un lado y el mandoble en el suelo."""
    return con(**{**dict(raiz=(0, 0, 0), raiz_g=(0, 0, 0), cadera=(0, -.600, -.050), giro=(-84, 0, 0), torso=(-2, 0, 4), cabeza=(-68, 16, 0), parpadoD=1, parpadoI=1, sonrie=(-.4, .2), boca=14, lengua=(1.0, 1.0), pieD=pie(.150, .040, .560, 0, 34, -78), pieI=pie(-.130, .020, .600, 0, -30, -84), manoD=palma('D', (.860, .080, -.420), (.92, 0, -.35), (0, 1, 0), .30, polo=(.6, 1, 0)), manoI=palma('I', (-.780, .080, -.640), (-.80, 0, -.60), (0, 1, 0), .35, polo=(.6, 1, 0)), espL=(1, -.900, .060, .080, .30, .02, .95, 1, 0, 0), orejaD=(0, 26, 0), orejaI=(0, 26, 0), colaF=(0, 0, 1, 0), tela=(.2, 88)), **k})
def _cae():
    """Le fallan las piernas: una rodilla, busca apoyo y se va de espaldas. El mandoble rebota al lado."""
    a = GU(cadera=(0, -.190, -.110), giro=(-10, -10, 0), torso=(-20, 6, 8), cabeza=(-22, 12, 14), parpadoD=-.05, parpadoI=-.05, cenoD=-10, cenoI=-10, cejaD=.2, cejaI=.2, boca=24, grune=(.4, .4), gola=.5, manoD=palma('D', (.780, 1.360, .180), (.7, .6, .3), (0, 0, 1), .1), **espada((-.640, 1.180, .220), (-.85, .40, .34), (0, 0, 1), d=(.2, .2, .9))); b = con(_TUMBADO(), cadera=(0, -.380, -.160), giro=(-44, 0, 6), torso=(8, 0, 4), cabeza=(-14, 6, 6), parpadoD=.30, parpadoI=.30, cenoD=-14, cenoI=-14, boca=18, lengua=(.2, 0), pieD=pie(.110, 0, .380, 0, 26, -20), pieI=pie(-.110, 0, .300, 0, -26, -10), manoD=palma('D', (.860, .760, .200), (.9, .2, .3), (0, -1, 0), .1), manoI=palma('I', (-.860, .700, .060), (-.9, .2, .3), (0, -1, 0), .2), espL=(1, -.860, .420, .240, -.10, -.30, .95, 1, 0, 0)); d = _TUMBADO(); r = con(d, cadera=(0, -.555, -.050), giro=(-78, 0, 0), cabeza=(-52, 16, 0), pieD=pie(.150, .140, .540, 0, 34, -60), pieI=pie(-.130, .110, .580, 0, -30, -66))
    return claves([(0, G0()), (.10, a), (.26, con(a, cadera=(.04, -.300, -.120), torso=(-14, 0, -4), cabeza=(-6, -6, -8), **{'boca': 12})), (.42, b), (.58, con(d, cabeza=(-74, 16, 0))), (.70, r), (.84, d), (T_CAE, d)])
def fx_cae(t, W, pos): return junta(polvo(t, .56, V(.30, .05, -.60), 4, .9, .5, base=0, abre=.6), polvo(t, .56, V(-.30, .05, -.60), 4, .9, .5, base=4, abre=.6))
def p_caido(t):
    T = T_CAI; b = aire(t, T/2); p = _TUMBADO(); mas(p, respira=1.6*b, torso=(-1.2*b, 0, 0), cola=(0, 3*seno(t, T), 14*campana(t, 1.9, .3))); return p
def fx_caido(t, W, pos):
    c = en_cab(W, pos, 0, .10, .40) + V(0, .34, .10); return {f'Estrella{i}': (c + V(.30*math.cos(g), .035*math.sin(3*g), .30*math.sin(g)), ry(-g*2), .80 + .12*math.sin(2*g)) for i in range(4) for g in (TAU*(t/T_CAI + i/4),)}
def _levanta():
    """Se incorpora de un tirón, sacude la melena y vuelve a ponerse el mandoble al hombro como si nada."""
    d = _TUMBADO(); a = con(d, cadera=(0, -.540, -.060), giro=(-30, 0, 0), torso=(22, 0, 0), cabeza=(8, 0, 0), parpadoD=.60, parpadoI=.50, boca=4, lengua=(0, 0), sonrie=(-.3, -.3), manoD=palma('D', (.560, .120, -.300), (.6, 0, .6), (0, -1, 0), .1), manoI=palma('I', (-.560, .120, -.300), (-.6, 0, .6), (0, -1, 0), .1), pieD=pie(.110, 0, .420, 0, 26, -30), pieI=pie(-.110, 0, .180, 0, -26)); b = con(P0(), cadera=(0, -.330, 0), giro=(20, 0, 0), torso=(24, 0, 0), cabeza=(6, 0, 0), manoI=palma('I', (-.560, .420, .300), (-.2, -.7, .6), (.9, 0, 0), .5), manoD=puño('D', (.420, .700, .340), (-.4, .6, .6), (-.3, -.7, .6)), espL=d['espL'], parpadoD=1, parpadoI=1); c = con(P0(), cadera=(0, -.020, 0), torso=(-4, 0, 0), cabeza=(-2, 0, 0), parpadoD=1, parpadoI=1, manoI=palma('I', (-.600, .900, .260), (-.2, -.5, .8), (.9, 0, 0), .5), espL=(1, -.560, .900, .260, -.30, .20, .93, 1, 0, 0))
    def suma(p, t): k = tramo(t, .58, .92, .07, .10); p['cabeza'][1] += 24*k*math.sin(TAU*(t - .58)*6.2); p['cabeza'][2] += 7*k*math.sin(TAU*(t - .58)*6.2 + 1); p['gola'][0] += .35*k
    return claves([(0, d), (.20, a), (.42, b), (.62, c), (.90, con(P0(), cabeza=(-3, 0, 0))), (T_LEV, P0())], suma=suma)
T_HER = 2.2
def p_herido(t):
    """Con poca vida: encorvado, apoyado en el mandoble, respirando con la boca abierta."""
    T = T_HER; b = aire(t, T/2); s = seno(t, T); p = con(cadera=(.020, -.150, -.020), giro=(12, 6, 0), torso=(20, -4, 3), cabeza=(8, 0, 5), parpadoD=.42, parpadoI=.34, cenoD=-9, cenoI=-7, sonrie=(-.6, -.5), boca=9, lengua=(.35, .25), orejaD=(12, 26, 0), orejaI=(12, 26, 0), pieD=pie(.080, 0, .110, 0, 24), pieI=pie(-.080, 0, -.100, 0, -24), manoD=palma('D', (.220, .980, .440), (-.85, .1, .4), (-.2, 0, -1), .15, 'R', polo=(1.0, -.4, -.4)), **espada((-.560, 1.560, .400), (-.02, -1, .10), (0, 0, 1), uq=-.30, d=(.35, -.1, .9), polo=(1.0, -.6, -.4)), colaF=(0, .85, 0, 0))
    mas(p, cadera=(0, -.022*b, 0), torso=(-5.5*b, 0, .8*s), cabeza=(-4*b, 1.5*s, 1.2*s), boca=5*b, respira=2.6*b, cola=(0, 4*s, 0), manoD=mm(0, .016*b, .010*b), parpadoD=.6*parpadeo(t, 1.7), parpadoI=.6*parpadeo(t, 1.7)); return p
T_VIC = 2.0
def _victoria():
    """Subió de nivel: el mandoble al cielo, un puño que tira hacia abajo y la sonrisa entera."""
    a = con(P0(), cadera=(0, -.200, 0), giro=(10, 0, 0), torso=(16, 0, 0), cabeza=(6, 0, 0), **espada((-.480, .980, .260), (-.40, .60, .69), (1, 0, 0)), manoD=puño('D', (.460, .980, .380), (-.2, .8, .5), (-.2, .4, .9)), sonrie=(1, 1), parpadoD=.5, parpadoI=.5); g = ARRIBA(raiz=(0, .100, 0), cadera=(0, .040, 0), torso=(-12, 0, 0), cabeza=(-20, 0, 0), boca=34, sonrie=(1, 1), feliz=1.0, gola=.5, manoD=puño('D', (.700, 1.660, .200), (.1, .3, -.9), (.1, .95, .3)), pieD=pie(.090, .080, .060, 0, 24, 30), pieI=pie(-.090, .040, -.060, 0, -24, 40), colaF=(1, 0, 0, 0)); h = con(g, raiz=(0, 0, 0), cadera=(0, -.090, 0), pieD=pie(.090, 0, .060, 0, 24), pieI=pie(-.090, 0, -.060, 0, -24), manoD=puño('D', (.520, 1.120, .460), (-.1, .7, -.6), (0, .7, .7)), cabeza=(-14, 0, 6), boca=22); k = con(h, cadera=(0, -.030, 0), cabeza=(-14, 0, -6), manoD=puño('D', (.560, 1.340, .420), (-.1, .6, -.7), (0, .8, .6)))
    return claves([(0, P0()), (.20, a), (.38, g), (.58, h), (.76, k), (.92, h), (1.10, k), (1.30, h), (1.62, con(P0(), sonrie=(1, .8), cabeza=(-6, 0, 4))), (T_VIC, P0())])
def fx_victoria(t, W, pos):
    d = {}; az = random.Random(9)
    for i in range(6):
        g, r = TAU*i/6 + .3, az.uniform(.75, 1.05); u = (t - .40 - .03*i)/1.05
        if 0 < u < 1: q = 1 - (1 - min(1, u*2.2))**2; d[f'Estrella{i}'] = (V(math.cos(g)*r*q, 1.55 + .75*q + .35*math.sin(g) - .55*u*u, math.sin(g)*r*q), ry(3*u + g), 1.5*nace(u, .12, .35))
    return d

def clips():
    GG, KK, II = ('G', 'G'), ('K', 'K'), ('I', 'I')
    return [('Ataque1', TG, _ataque1(), None, 60, GG), ('Ataque2', TG, _ataque2(), None, 60, GG), ('Ataque3', TG, _ataque3(), fx_ataque3, 60, GG), ('Zarpazo1', TG, _zarpazos('ID'), None, 60, KK), ('Zarpazo2', TG, _zarpazos('DI'), None, 60, KK),
            ('Tajo_giratorio', T_GIR, _giratorio(), None, 60, GG), ('Torbellino', T_TOR, _torbellino(), None, 60, GG), ('Embestida', T_EMB, _embestida(), None, 60, GG), ('Estocada', T_EST, _estocada(), None, 60, GG), ('Partidor', T_PAR, _partidor(), fx_partidor, 60, GG), ('Corte_del_rey', T_REY, _rey(), None, 60, GG), ('Tajo_doble', T_DOB, _tajo_doble(), None, 60, GG), ('Pomo', T_POM, _pomo(), None, 60, GG), ('Aplastante', T_APL, _aplastante(), fx_aplastante, 60, GG),
            ('Grito', T_GRI, _grito(), None, 60, GG), ('Rugido', T_RUG, _rugido(), None, 60, GG), ('Muro', T_MUR, _muro(), fx_muro, 60, GG), ('Fortaleza', T_FOR, _fortaleza(), fx_fortaleza, 60, GG), ('Aliento', T_ALI, _aliento(), None, 30, GG), ('Furia', T_FUR, _furia(), None, 60, GG),
            ('Impacto', T_IMP, _impacto(), None, 60, GG), ('Impacto_fuerte', T_IMF, _impacto_fuerte(), None, 60, GG), ('Aturdido_loop', T_ATU, p_aturdido, fx_aturdido, 30, '-'), ('Cae', T_CAE, _cae(), fx_cae, 60, ('G', '-')), ('Caido_loop', T_CAI, p_caido, fx_caido, 30, '-'), ('Levanta', T_LEV, _levanta(), None, 30, ('-', 'I')), ('Herido_loop', T_HER, p_herido, None, 30, '-'), ('Victoria', T_VIC, _victoria(), fx_victoria, 30, II)]
