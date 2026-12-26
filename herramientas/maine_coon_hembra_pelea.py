"""La Maine Coon jugable, peleando: la seguidilla, los zarpazos, un gesto suyo para cada una de las quince habilidades y lo que le pasa cuando le pegan.

Él pelea de frente, a dos manos y gritando. Ella pelea bajo: primero mide con la zarpa, después llega la hoja, y muchas veces la hoja llega al revés. No lucha con
su peso: lo aprovecha. Y cuando termina ya está quieta.

Los segundos son los del juego, iguales a los de maine_coon_pelea.py: el golpe normal entra a los 0,32 s y las habilidades de arma a los 0,20 s. Los giros completos
(tajo giratorio, torbellino) y los traslados (embestida, salto aplastante) los da el juego. Todos salen de Guardia y vuelven a Guardia.
"""
from maine_coon_hembra_clips import *
import maine_coon_hembra_clips as CH

TG = .80
def zar(c, d=(-.10, .20, .97), n=(-.10, -.95, .25), ci=.14, **k): return ZARPA(c, d, n, ci, **k)
def gar(c, d, n, ci=.42, l='D', po=(1.0, .1, -.4)): return palma(l, c, d, n, ci, 'R', polo=po, pulgar=.3)            # la zarpa con las uñas afuera, rasgando
def dos_r(Q, eje, d, filo=None, d2=None, u2=.205, polo2=(.95, -.50, -.40), **k):
    """A dos manos con la hoja al revés, para clavarla: la derecha pegada a la guarda y la izquierda más arriba, cerca del pomo."""
    e = E_['e']; r = reves(Q, eje, d, filo, **k); a = uni(r['manoI'][3:6]); Q2 = np.array(Q, float) + a*u2; dd = C._dedos('D', Q2, a, d2); RM = M_(a, cruz(dd, a)) @ e.ma['D']['M'].T; r['manoD'] = mano(Q2 - RM @ e.agarre['D'], a, dd, 1.0, k.get('w', 'R'), polo2); r['dosm'] = (1, u2, *dd); return r

# ------------------------------------------------------------------------------ la seguidilla: barrido, zarpa y hoja, y el clavado
def _ataque1():
    """El barrido: la cadera gira primero y la hoja viene de atrás, a ras de las rodillas, cruzando todo hacia su izquierda."""
    a = GU(cadera=(-.040, -.210, -.085), giro=(7, -46, 0), torso=(17, -20, 4), cabeza=(-1, 8, -4), pieD=pie(.050, 0, .250, 0, 8), pieI=pie(-.095, 0, -.270, 6, -52), manoD=zar((.170, 1.120, .680)), **espada((-.560, 1.010, -.180), (-.62, .10, -.78), (0, 0, 1), d=(-.1, -.4, .8), polo=(1.0, -.05, -.7)), parpadoD=.24, parpadoI=.24)
    b = GU(cadera=(.000, -.235, .010), giro=(10, -18, 0), torso=(19, -10, 2), cabeza=(0, 4, -2), pieD=pie(.052, .030, .330, 0, 12, -10), pieI=pie(-.095, 0, -.240, 24, -44), manoD=zar((.260, 1.080, .560)), **espada((-.560, .930, .240), (-.96, -.10, .25), (0, 0, 1), d=(.3, -.35, .85), polo=(1.0, -.1, -.6)), grune=(.3, .3), boca=3)
    g = GU(cadera=(.030, -.255, .085), giro=(11, 12, 0), torso=(20, 10, -2), cabeza=(1, 0, 0), pieD=pie(.055, 0, .400, 0, 14), pieI=pie(-.090, 0, -.220, 44, -32), manoD=zar((.480, .980, .120), (.3, -.1, .9)), **espada((-.120, .870, .800), (-.10, -.14, .98), (1, 0, .1), d=(.65, -.30, .20), polo=(.95, -.45, -.45)), grune=(.7, .7), boca=9)
    h = con(g, cadera=(.045, -.260, .090), giro=(11, 24, 0), torso=(19, 26, -5), manoD=zar((.600, .960, -.160), (.4, -.4, -.4), (.1, -.3, -.9)), **espada((.215, .880, .640), (.92, .02, .38), (0, 0, 1), d=(.60, -.35, .45), polo=(1.0, -.25, -.55)))
    s = con(h, cadera=(.035, -.230, .070), giro=(10, 28, 0), torso=(17, 32, -5), cabeza=(0, 4, 2), **espada((.300, .930, .540), (.90, .32, -.20), (0, 0, 1), d=(.55, -.30, .55), polo=(1.0, -.2, -.55)), grune=(.3, .3), boca=2)
    r = GU(cadera=(.010, -.200, .010), giro=(9, 2, 0), torso=(17, 10, 0), manoD=zar((.440, 1.060, .360)), **espada((-.090, 1.020, .720), (.10, .72, .68), (.3, -.5, .8), d=(.50, -.15, .55), polo=(1.0, -.3, -.55)))      # la hoja vuelve por delante, parada
    return claves([(0, G0()), (.15, a), (.245, b), (.325, g), (.385, h), (.48, s), (.62, r), (TG, G0())])
def _ataque2():
    """Zarpa y hoja: la izquierda engancha y tira hacia adentro, y por el hueco entra la punta."""
    a = GU(cadera=(.010, -.205, -.020), giro=(9, 6, 0), torso=(16, 24, -3), cabeza=(0, 0, 0), manoD=gar((.560, 1.420, .260), (.20, .80, .55), (-.3, -.3, .9), .30), **espada((-.520, 1.000, .060), (-.42, .30, -.85), (0, 1, 0), d=(.1, -.5, .8), polo=(1.0, -.1, -.65)), grune=(.4, .4))
    z = GU(cadera=(.010, -.215, .050), giro=(10, -10, 0), torso=(19, -12, 2), cabeza=(0, 0, 0), pieD=pie(.050, .030, .330, 0, 12, -10), manoD=gar((.060, 1.140, .860), (-.55, -.30, .78), (-.5, -.75, -.3), .50), **espada((-.560, .960, .020), (.05, .06, .99), (0, 1, 0), d=(-.1, -.6, .3), polo=(1.0, .05, -.75)), grune=(.7, .7), boca=7)
    g = GU(cadera=(.000, -.235, .125), giro=(11, 8, 0), torso=(19, 20, 0), cabeza=(1, 0, 0), pieD=pie(.052, 0, .430, 0, 12), pieI=pie(-.090, 0, -.220, 46, -30), manoD=gar((.300, .940, .420), (-.30, -.70, .50), (-.3, -.5, -.8), .55), **espada((-.120, 1.090, .880), (.05, .10, .99), (0, 1, 0), d=(.15, -.75, .15), polo=(1.0, -.30, -.5)), grune=(1, 1), boca=12)
    h = con(g, cadera=(.000, -.230, .135), torso=(18, 22, 0), **espada((-.100, 1.110, .905), (.05, .16, .98), (.3, 1, 0), d=(.15, -.75, .15), polo=(1.0, -.30, -.5)))
    s = GU(cadera=(-.010, -.190, .040), giro=(7, -14, 0), torso=(12, -10, 2), manoD=zar((.360, 1.080, .500)), **espada((-.400, 1.280, .480), (-.62, .72, .30), (-.3, .2, .9), d=(.35, .10, .85), polo=(1.0, 0, -.5)), grune=(.3, .3), boca=2)      # y sale cortando hacia arriba y afuera
    return claves([(0, G0()), (.090, a), (.190, z), (.325, g), (.395, h), (.54, s), (TG, G0())])
def _ataque3():
    """El clavado: salta, da vuelta el mandoble en el aire y cae con todo el cuerpo encima de la punta. Por un instante queda agachada sobre la hoja, mirándote."""
    a = GU(cadera=(0, -.300, -.060), giro=(20, -20, 0), torso=(20, -4, 0), cabeza=(-6, 2, 0), manoD=zar((.280, .820, .560), (-.1, -.3, .9)), **espada((-.560, .950, .060), (-.62, .40, -.66), (0, 0, 1), d=(.1, -.5, .8), polo=(1.0, -.1, -.65)), parpadoD=.10, parpadoI=.10)
    b = GU(raiz=(0, .260, .050), cadera=(0, .040, 0), giro=(-6, -24, 0), torso=(-8, -16, 4), cabeza=(10, 8, -3), pieD=pie(.050, .170, .150, 0, 10, 26, 0, 1), pieI=pie(-.070, .090, -.180, 0, -12, 60, 0, 1), manoD=palma('D', (.420, 1.520, .520), (.05, .80, .60), (0, -.6, .8), .10, polo=(1.0, -.3, -.4)), **reves((-.560, 1.700, -.020), (-.36, -.20, -.90), (-.10, .75, .60), polo=(1.0, .1, -.5)), colaF=(.5, 0, 0, .3), grune=(.7, .7), boca=10)
    c = con(b, raiz=(0, .230, .090), giro=(12, -4, 0), torso=(14, -2, 0), cabeza=(2, 2, 0), manoD=palma('D', (.340, 1.120, .800), (0, -.20, .98), (0, -.98, -.2), .08, polo=(1.0, -.2, -.4)), **reves((-.500, 1.540, .520), (.05, -.78, .30), (.10, .30, .95), polo=(1.0, 0, -.5)), boca=16)
    g = GU(raiz=(0, 0, .110), cadera=(0, -.360, .060), giro=(26, 4, 0), torso=(26, 8, 0), cabeza=(-16, 2, 0), pieD=pie(.110, 0, .330, 0, 20), pieI=pie(-.120, 0, -.180, 46, -28), manoD=palma('D', (.340, .070, .640), (.05, -.1, .99), (0, -1, 0), .04, 'R', polo=(1.0, .5, -.3)), **reves((-.430, .860, .820), (.20, -.62, .62), (.25, -.05, .95), polo=(1.0, -.1, -.5)), grune=(1, 1), boca=18, colaF=(.55, 0, 0, 0), cola=(10, 0, 0), gola=.15)
    h = con(g, cadera=(0, -.390, .065), boca=4, grune=(.5, .5), cabeza=(-20, 0, 5), parpadoD=.04, parpadoI=.04)
    r = GU(cadera=(-.010, -.230, .010), giro=(11, -14, 0), torso=(16, -2, 0), manoD=zar((.330, 1.080, .560)), **reves((-.420, 1.180, .520), (-.62, -.50, .55), (.25, .05, .95), polo=(1.0, -.1, -.5)))
    r2 = GU(cadera=(-.015, -.200, -.030), giro=(9, -22, 0), **{**espada((-.653, 1.107, .267), (-.929, .218, .299), (0, 0, 1), d=(.1, -.2, .95), polo=(.59, -.72, -.93)), 'arma': 60.0})
    return claves([(0, G0()), (.095, a), (.185, b), (.250, c), (.325, g), (.370, h), (.52, h), (.63, r), (.71, r2), (TG, G0())])
def fx_ataque3(t, W, pos): c = fijo('h3', t, .325, en_hoja(W, pos, 1.45)*V(1, 0, 1) + V(0, .05, 0)); return polvo(t, .315, c, 6, .65, .40, base=0, abre=.45)

def _zarpazo(l):
    """De arriba hacia adentro, con las uñas; el otro lado queda cargado atrás."""
    sg = 1 if l == 'D' else -1; o = 'I' if l == 'D' else 'D'; at = lambda c: {'mano' + o: palma(o, (-sg*c[0], c[1], c[2]), (sg*.18, .52, .84), (sg*.35, -.80, .50), .22, 'T', polo=(1.0, -.6, -.4), pulgar=.25)}
    a = GL(cadera=(sg*-.025, -.210, -.040), giro=(8, -8 + sg*22, 0), torso=(12, sg*24, sg*-6), cabeza=(0, 0, 0), **{'mano' + l: gar((sg*.600, 1.480, .200), (sg*.20, .85, .48), (0, -.4, 1), .26, l)}, **at((.300, 1.080, .420)), grune=(.4, .4))
    g = GL(cadera=(sg*.030, -.250, .095), giro=(12, -8 - sg*16, 0), torso=(20, -sg*24, sg*5), cabeza=(0, 0, 0), pieD=pie(.050, 0, .330, 0, 12), pieI=pie(-.095, 0, -.230, 42, -34), **{'mano' + l: gar((-sg*.020, 1.010, .850), (-sg*.45, -.40, .80), (-sg*.5, -.75, -.3), .58, l)}, **at((.360, 1.090, .240)), grune=(1, 1), boca=11)
    s = con(g, torso=(19, -sg*30, sg*5), **{'mano' + l: gar((-sg*.300, .840, .680), (-sg*.80, -.45, .30), (-sg*.3, -.6, -.7), .5, l)}, boca=5); return a, g, s
def _zarpazos(orden):
    (a1, g1, s1), (a2, g2, s2) = _zarpazo(orden[0]), _zarpazo(orden[1]); return claves([(0, GL0()), (.075, a1), (.150, g1), (.215, s1), (.385, a2), (.500, g2), (.565, s2), (TG, GL0())])

# ------------------------------------------------------------------------------ habilidades de arma: el golpe a los 0,20 s
T_GIR = .72
def _giratorio():
    """El compás: la zarpa se planta en el suelo como la punta y la hoja dibuja el círculo, a la altura de los tobillos."""
    pl = palma('D', (.300, .070, .420), (.10, -.10, .99), (0, -1, 0), .04, 'R', polo=(1.0, .5, -.3)); a = GU(cadera=(0, -.330, -.030), giro=(24, -30, 0), torso=(26, -24, 0), cabeza=(-10, 6, 0), manoD=con(manoD=pl)['manoD'] + mm(0, .30, .06), **espada((-.661, .906, .158), (-.78, .029, -.626), (0, 0, 1), d=(.1, -.5, .8), polo=(1.26, -.24, -.31)), grune=(.5, .5))
    g = GU(cadera=(0, -.440, -.020), giro=(34, 0, 0), torso=(34, 12, 0), cabeza=(-30, 0, 0), pieD=pie(.080, 0, .160, 0, 26), pieI=pie(-.300, 0, -.330, 24, -52), manoD=pl, **espada((-.600, .515, .290), (-.978, -.075, .197), (0, 0, 1), d=(.3, -.5, .8), polo=(.43, -.46, -.83)), grune=(1, 1), boca=12, colaF=(0, 0, 0, .9), tela=(.6, 74), gola=.12); s = con(g, torso=(33, 18, 0), cadera=(0, -.430, -.020), boca=5, grune=(.5, .5))
    r = GU(cadera=(-.010, -.280, -.040), giro=(16, -20, 0), torso=(20, -4, 0), manoD=zar((.260, .760, .620)), **espada((-.589, .920, .094), (-.859, .231, -.457), (0, 0, 1), d=(.1, -.45, .85), polo=(.78, -.15, -.80)))
    return claves([(0, G0()), (.13, a), (.21, g), (.50, s), (.62, r), (T_GIR, G0())])
T_TOR, V_TOR = 2.05, .30
def _torbellino():
    """Cinco vueltas en puntas de pie, la hoja subiendo y bajando como una cinta. Él termina mareado; ella termina en equilibrio, y lo único que sigue girando es el pelo."""
    pl = palma('D', (.560, 1.420, .260), (.62, .62, .48), (.1, -.6, .8), .08, polo=(1.0, -.2, -.5))
    g = GU(cadera=(0, -.060, 0), giro=(2, 0, 0), torso=(4, 12, 0), cabeza=(0, 0, 0), pieD=pie(.020, 0, .060, 34, 16), pieI=pie(-.020, 0, -.060, 34, -16), manoD=pl, **espada((-.560, 1.080, .240), (-.96, .16, .22), (0, 0, 1), d=(.25, -.2, .9), polo=(1.0, -.2, -.45), ug=-.13, uq=-.13), grune=(.4, .4), boca=4, colaF=(0, 0, 0, .9), tela=(.7, 78), gola=.10)
    ba = con(g, cadera=(0, -.330, 0), giro=(10, 0, 0), torso=(18, 12, 0), pieD=pie(.120, 0, .110, 0, 24), pieI=pie(-.120, 0, -.130, 22, -30), manoD=palma('D', (.620, .820, .280), (.70, -.1, .6), (0, -1, 0), .08, polo=(1.0, -.1, -.5)), **espada((-.560, .700, .280), (-.97, -.12, .20), (0, 0, 1), d=(.3, -.4, .85), polo=(1.0, 0, -.45), ug=-.13, uq=-.13), boca=9, grune=(.9, .9)); al = con(g, cadera=(0, -.020, 0), **espada((-.500, 1.420, .220), (-.90, .40, .16), (0, 0, 1), d=(.25, .2, .9), polo=(1.0, 0, -.4), ug=-.13, uq=-.13))
    q = GU(cadera=(0, -.040, 0), giro=(0, -8, 0), torso=(2, -2, 0), cabeza=(-4, 0, 0), pieD=pie(.020, 0, .060, 26, 18), pieI=pie(-.020, 0, -.060, 26, -18), manoD=palma('D', (.430, 1.120, .420), (.2, .5, .84), (-.2, -.9, .3), .12, polo=(1.0, -.4, -.4)), **reves((-.520, .900, .030), (-.40, -.34, -.85), (-.28, -.80, .42), (0, 1, -.3)), parpadoD=.95, parpadoI=.95, sonrie=(.3, .3), gola=0)
    def suma(p, t): k = tramo(t, .16, 1.60, .08, .10); a = TAU*(t - .20)/V_TOR; p['pieD'][1] += .070*k*max(0, math.sin(a)); p['pieI'][1] += .070*k*max(0, -math.sin(a)); p['pieD'][2] += .07*k*math.cos(a); p['pieI'][2] -= .07*k*math.cos(a)
    return claves([(0, G0()), (.13, con(g, cadera=(0, -.260, -.02), giro=(8, -24, 0), torso=(16, -30, 0))), (.22, ba), (.56, al), (.90, ba), (1.26, al), (1.58, g), (1.72, q), (1.84, q), (T_TOR, G0())], suma=suma)
T_EMB = .74
def _embestida():
    """El zarpazo largo: se tira hacia adelante estirada, casi en el aire, con la zarpa por delante y la hoja volando atrás. El juego la lleva cinco bloques en 0,4 s."""
    e_ = dict(espada((-.617, .970, -.268), (-.327, .251, -.911), (0, 0, 1), d=(-.1, -.7, .5), polo=(1.39, -.2, -.82)))
    a = GU(cadera=(0, -.380, -.140), giro=(30, -8, 0), torso=(26, -8, 0), cabeza=(-14, 0, 0), pieD=pie(.060, 0, .160, 0, 10), pieI=pie(-.090, 0, -.260, 40, -30), manoD=zar((.260, .620, .560), (0, -.3, .95)), **e_, tela=(.45, 50))
    c1 = GU(raiz=(0, .080, 0), cadera=(0, -.140, .040), giro=(48, -14, 0), torso=(16, -12, 0), cabeza=(-22, 4, 0), pieD=pie(.060, .220, .240, 0, 8, 10, 0, 1), pieI=pie(-.070, .200, -.520, 0, -12, 74, 20, 1), manoD=gar((.130, 1.120, 1.020), (-.05, .20, .98), (-.1, -.95, .2), .06, po=(1.0, -.2, -.4)), **e_, tela=(.45, 50), grune=(.8, .8), boca=10, colaF=(0, 0, 0, 1), cola=(-34, 14, 0), orejaD=(-26, 8, 0), orejaI=(-26, 8, 0), viento=2.2); c2 = con(c1, pieD=pie(.060, .150, -.300, 0, 8, 62, 0, 1), pieI=pie(-.070, .180, .160, 0, -12, 10, 0, 1), raiz=(0, .050, 0))
    g = GU(cadera=(0, -.280, .150), giro=(22, -28, 0), torso=(22, -30, 0), cabeza=(-8, 0, 0), pieD=pie(.060, 0, .420, 0, 10), pieI=pie(-.090, 0, -.200, 40, -34), manoD=gar((-.060, .900, .960), (-.50, -.45, .74), (-.5, -.75, -.3), .55, po=(1.0, -.1, -.4)), **e_, tela=(.45, 50), grune=(1, 1), boca=15, gola=.2)
    return claves([(0, G0()), (.060, a), (.14, c1), (.25, c2), (.34, c1), (.41, g), (.50, g), (T_EMB, G0())])
T_EST = .78
def _estocada():
    """Baja hasta el suelo y estira todo en una línea, desde la punta de la hoja hasta la punta de la cola."""
    a = GU(cadera=(-.020, -.260, -.150), giro=(12, -40, 0), torso=(16, -14, 0), cabeza=(-2, 8, 0), pieD=pie(.050, 0, .200, 0, 4), pieI=pie(-.095, 0, -.280, 0, -56), **espada((-.560, .960, -.080), (.10, .04, .99), (0, 1, 0), d=(-.2, -.6, .1), polo=(1.0, .10, -.79)), manoD=zar((.200, 1.060, .700)), parpadoD=.30, parpadoI=.30, cenoD=13, cenoI=13)
    g = GU(cadera=(.010, -.390, .200), giro=(26, 8, 0), torso=(22, 26, 0), cabeza=(-10, 0, 0), pieD=pie(.055, 0, .600, 0, 6), pieI=pie(-.095, 0, -.360, 58, -22), **espada((-.125, 1.015, 1.025), (.03, .05, 1), (0, 1, 0), d=(.1, -.8, .1), polo=(.98, -.69, -.63)), manoD=palma('D', (.520, 1.060, -.460), (.25, .30, -.92), (0, -.6, -.7), .06), grune=(1, 1), boca=12, colaF=(0, 0, 0, 1), cola=(-6, -14, 0), orejaD=(-20, 0, 0), orejaI=(-20, 0, 0)); g2 = con(g, cadera=(.010, -.400, .215), **espada((-.121, 1.020, 1.052), (.03, .04, 1), (0, 1, 0), d=(.1, -.8, .1), polo=(.98, -.69, -.63)), boca=4)
    r = GU(cadera=(0, -.260, .050), giro=(12, -10, 0), torso=(16, 4, 0), manoD=zar((.420, 1.020, .420)), **espada((-.360, 1.000, .620), (-.40, .30, .87), (0, .6, .8), d=(.25, -.5, .7), polo=(1.0, -.2, -.55)))
    return claves([(0, G0()), (.110, a), (.205, g), (.40, g2), (.58, r), (T_EST, G0())])
T_PAR = 1.10
JUNTO = dict(manoD=0, manoI=0, dosm=0, cadera=.022, giro=.018, torso=.018, cabeza=.012, raiz=.010)                             # en los golpes de arriba abajo las manos pasan primero y el cuerpo cae detrás: si no, la cabeza se come el mango
def _partidor():
    """Se cuelga del mandoble y baja con él a dos manos. La hoja queda hundida, pero ella no tironea: le pone un pie, la suelta con un giro de muñeca y sigue."""
    a = GU(raiz=(0, .120, 0), cadera=(-.010, .040, -.040), giro=(-14, -10, 0), torso=(-16, -8, 0), cabeza=(12, 2, 0), pieD=pie(.050, .150, .190, 0, 10, 22, 0, .6), pieI=pie(-.080, .070, -.190, 0, -24, 56, 0, .6), manoD=palma('D', (.330, 1.560, .480), (.1, .75, .65), (0, -.6, .8), .10, polo=(1.0, -.3, -.4)), **espada((-.520, 1.740, .020), (-.14, .40, -.90), (.2, .9, .3), d=(.20, .85, .35), polo=(1.0, .25, -.35)), grune=(.7, .7), boca=9, gola=.2, parpadoD=.08, parpadoI=.08, colaF=(.4, 0, 0, .3))
    b = con(a, raiz=(0, .120, .060), cadera=(0, -.010, .020), giro=(6, -4, 0), torso=(8, -2, 0), cabeza=(4, 0, 0), manoD=palma('D', (.300, 1.200, .820), (0, .1, 1), (0, -1, 0), .15, polo=(1.0, -.3, -.4)), **espada((-.310, 1.560, .520), (-.10, .74, .66), (.1, -.6, .8), d=(.30, .30, .90), polo=(1.0, .1, -.5)), boca=15); b2 = con(b, raiz=(0, .050, .070), torso=(14, 0, 0), giro=(10, 0, 0), pieD=pie(.110, .040, .300, 0, 18, 8), pieI=pie(-.105, .010, -.200, 40, -28), **dos((-.060, 1.120, 1.000), (0, .16, .98), (0, -1, 0)))
    g = GU(raiz=(0, 0, .080), cadera=(0, -.400, .050), giro=(28, 0, 0), torso=(28, 0, 0), cabeza=(-8, 0, 0), pieD=pie(.120, 0, .340, 0, 20), pieI=pie(-.110, 0, -.200, 46, -28), **dos((-.040, .560, .940), (.02, -.36, .93), (0, -1, -.4)), grune=(1, 1), boca=18, gola=.25, colaF=(.5, 0, 0, 0)); g2 = con(g, cadera=(0, -.385, .040), boca=2, grune=(.2, .2), gola=.05, cabeza=(-10, 0, 0))
    t1 = con(g2, cadera=(.020, -.300, .010), giro=(16, -6, 0), torso=(20, -6, 0), cabeza=(-2, 6, 6), parpadoD=.30, parpadoI=.30, pieD=pie(.060, .130, .470, 0, 8, -26), pieI=pie(-.110, 0, -.150, 0, -34), manoD=zar((.480, 1.020, .420)), **espada((-.080, .760, .860), (.02, -.36, .93), (0, -1, -.4), d=(.55, -.45, .35)))      # la patita sobre la hoja
    t2 = GU(cadera=(0, -.220, .000), giro=(10, -8, 0), torso=(12, -4, 0), manoD=zar((.440, 1.060, .420)), **espada((-.270, 1.120, .700), (-.52, .62, .58), (1, 0, 0), d=(.45, -.20, .70), polo=(1.0, -.2, -.5)))
    return claves([(0, G0()), (.095, a), (.150, b), (.186, b2), (.222, g), (.40, g2), (.60, g2), (.72, t1), (.84, t1), (.95, t2), (T_PAR, G0())], atraso_=JUNTO)
def fx_partidor(t, W, pos): c = fijo('hpar', t, .222, en_hoja(W, pos, 1.55)*V(1, 0, 1) + V(0, .05, 0)); return polvo(t, .205, c, 8, 1.05, .55, base=0, abre=.70)
T_REY = 1.05
def _reina():
    """El corte del rey, a su manera: ancho, parejo y sin apuro. Termina de espaldas al golpe, con la hoja ya guardada detrás de la pierna, y recién ahí mira."""
    a = GU(cadera=(-.040, -.220, -.080), giro=(6, -50, 0), torso=(12, -28, 4), cabeza=(0, 10, -3), **espada((-.560, 1.090, -.180), (-.44, .16, -.88), (-.8, 0, .5), d=(-.1, -.4, .9), polo=(1.0, 0, -.7)), manoD=zar((.120, 1.140, .690)), gola=.15)
    g = GU(cadera=(.010, -.230, .070), giro=(9, -4, 0), torso=(14, -4, 0), cabeza=(0, 0, 0), pieD=pie(.055, 0, .340, 0, 14), pieI=pie(-.090, 0, -.220, 34, -34), manoD=zar((.470, 1.080, .330), (.4, .1, .8)), **espada((-.130, 1.040, .800), (-.36, .02, .93), (.93, 0, .36), d=(.605, -.19, .30), polo=(1.0, -.5, -.45)), grune=(.7, .7), boca=9)
    h = con(g, cadera=(.045, -.200, .060), giro=(8, 30, 0), torso=(10, 38, -3), cabeza=(0, 6, 0), **espada((.290, 1.060, .640), (.90, .09, .43), (0, 0, 1), d=(.68, .04, .38), polo=(.98, 0, -.5)), manoD=palma('D', (.700, 1.080, -.260), (.9, 0, -.4), (0, -1, 0), .1), boca=3, grune=(.3, .3))
    s0 = GU(cadera=(.030, -.110, .030), giro=(2, 10, 0), torso=(4, 8, 0), cabeza=(-4, 0, 0), manoD=zar((.440, .960, .260), (-.2, -.5, .8)), **espada((-.230, 1.100, .680), (-.10, .92, .36), (1, 0, 0), d=(.5, -.1, .7), polo=(1.0, -.3, -.5)), parpadoD=.5, parpadoI=.5, pupila=0)
    s = QU(cadera=(.030, -.050, .020), giro=(0, 26, -3), torso=(-2, 10, 3), cabeza=(-7, -40, 5), pieD=pie(.055, 0, .300, 0, 18), pieI=pie(-.085, 0, -.180, 10, -26), parpadoD=.42, parpadoI=.42, sonrie=(.6, .3), cenoD=-6, cenoI=-6)
    return claves([(0, G0()), (.13, a), (.215, g), (.34, h), (.47, s0), (.60, s), (.82, s), (T_REY, G0())])
T_DOB = .82
def _tajo_doble():
    """Ida y vuelta: baja en diagonal, la hoja se da vuelta en la mano y sube al revés por el mismo camino."""
    a = GU(cadera=(-.030, -.200, -.050), giro=(2, -40, 0), torso=(8, -18, 5), cabeza=(0, 6, 0), manoD=zar((.250, 1.180, .640)), **espada((-.500, 1.460, -.040), (-.34, .55, -.76), (0, .6, .8), d=(.2, .5, .7), polo=(1.0, .1, -.55)), grune=(.4, .4)); g = GU(cadera=(.025, -.240, .070), giro=(11, 12, 0), torso=(18, 14, -3), cabeza=(0, 0, 0), pieD=pie(.052, 0, .360, 0, 12), pieI=pie(-.090, 0, -.220, 40, -32), manoD=zar((.540, 1.000, .080), (.3, -.2, .8)), **espada((-.080, .980, .840), (.05, -.14, .99), (.75, -.66, 0), d=(.70, -.31, .14), polo=(.95, -.5, -.45)), grune=(1, 1), boca=11)
    h = con(g, giro=(12, 26, 0), torso=(20, 28, -6), **espada((.200, .800, .660), (.80, -.42, .42), (.3, -.8, -.4), d=(.55, -.35, .5), polo=(1.0, -.2, -.6)), boca=5)
    v = GU(cadera=(.030, -.250, .060), giro=(12, 24, 0), torso=(20, 24, -5), manoD=zar((.560, .980, -.040), (.3, -.4, .6)), **reves((.160, .820, .680), (.86, -.42, .20), (.45, -.55, .55), polo=(1.0, -.2, -.55))); g2 = GU(cadera=(0, -.190, .070), giro=(6, -8, 0), torso=(8, -10, 3), cabeza=(-2, 0, 0), pieD=pie(.052, 0, .360, 0, 12), pieI=pie(-.090, 0, -.220, 34, -34), manoD=zar((.500, 1.040, .260), (.3, 0, .9)), **reves((-.200, 1.260, .800), (.30, .20, .93), (.75, .50, -.10), polo=(1.0, 0, -.5)), grune=(1, 1), boca=12)
    s = con(g2, cadera=(-.020, -.160, .040), giro=(2, -26, 0), torso=(3, -22, 5), **reves((-.500, 1.500, .400), (-.55, .62, .56), (.10, .80, .55), polo=(1.0, .15, -.5)), boca=4, grune=(.4, .4)); r = GU(cadera=(-.015, -.180, -.020), giro=(7, -26, 0), **{**espada((-.570, 1.403, .163), (-.936, .32, .144), (0, 0, 1), d=(.1, .1, .95), polo=(1.08, -.25, -.58)), 'arma': 60.0})
    return claves([(0, G0()), (.10, a), (.20, g), (.265, h), (.335, v), (.42, g2), (.485, s), (.60, s), (.70, r), (T_DOB, G0())])
T_POM = .72
def _pomo():
    """La hoja se da vuelta contra el antebrazo y lo que llega es la argolla, en un gancho corto desde abajo."""
    a = GU(cadera=(-.020, -.280, -.040), giro=(14, -34, 0), torso=(18, -14, 3), cabeza=(-2, 6, 0), manoD=zar((.230, 1.080, .660)), **reves((-.540, .820, .160), (-.50, -.10, -.86), (-.10, -.60, .75), polo=(1.0, 0, -.65)), grune=(.4, .4)); g = GU(cadera=(.020, -.150, .150), giro=(4, 10, 0), torso=(2, 16, -3), cabeza=(-4, 0, 0), pieD=pie(.050, 0, .420, 0, 10), pieI=pie(-.090, 0, -.180, 48, -28), manoD=zar((.480, 1.000, .040), (.4, -.1, .8)), **reves((-.200, 1.300, .860), (-.48, -.62, -.62), (.40, .70, .45), polo=(1.0, -.5, -.3)), grune=(1, 1), boca=12); g2 = con(g, cadera=(.020, -.140, .155), **reves((-.190, 1.350, .860), (-.46, -.66, -.60), (.40, .70, .45), polo=(1.0, -.5, -.3)))
    r = GU(cadera=(-.010, -.180, -.010), giro=(8, -20, 0), **{**espada((-.591, 1.066, .272), (-.966, .111, .232), (0, 0, 1), d=(.1, -.2, .95), polo=(.60, -.60, -.39)), 'arma': 80.0}); m = con(g2, cadera=(.010, -.160, .080), giro=(6, -4, 0), torso=(8, 2, 0), boca=5, grune=(.5, .5), **reves((-.440, 1.160, .740), (-.843, -.527, -.105), (.20, .45, .85), (.4, .5, .6), polo=(1.0, -.4, -.4)))
    return claves([(0, G0()), (.110, a), (.205, g), (.31, g2), (.42, m), (.53, r), (T_POM, G0())])
T_APL = 1.00
def _aplastante():
    """El salto de caza: el juego la lleva dos bloques por el aire. Va extendida, con la zarpa buscando el suelo, y cae encima con todo: zarpa y hoja juntas, a los 0,50."""
    a = GU(cadera=(0, -.400, -.110), giro=(30, -6, 0), torso=(24, -4, 0), cabeza=(-14, 0, 0), manoD=zar((.260, .520, .520), (0, -.4, .9)), **espada((-.660, .860, -.080), (-.50, .32, -.80), (0, 0, 1), d=(0, -.7, .5), polo=(1.0, 0, -.65)), cola=(24, 0, 0)); b = GU(cadera=(0, .040, 0), giro=(14, -10, 4), torso=(6, -12, 4), cabeza=(2, 6, -3), pieD=pie(.080, .330, .260, 0, 14, 12, 10, 1), pieI=pie(-.090, .120, -.380, 0, -14, 62, 24, 1), manoD=gar((.420, 1.560, .620), (.02, .62, .78), (0, -.78, .62), .04, po=(1.0, -.5, -.3)), **espada((-.612, 1.645, -.163), (-.457, .499, -.737), (0, .6, .8), d=(-.3, .3, .8), polo=(1.09, -.07, -.83)), grune=(1, 1), boca=24, lengua=(.15, 0), colaF=(.45, 0, 0, .5), gola=.2, orejaD=(-18, 12, -8), orejaI=(-18, 12, -8), viento=.8)
    c = con(b, giro=(24, 0, 2), torso=(20, 0, 0), cabeza=(-6, 0, 0), manoD=gar((.300, 1.240, .860), (-.05, -.20, .97), (0, -.98, -.2), .10, po=(1.0, -.2, -.4)), **espada((-.330, 1.500, .440), (-.30, .72, .62), (0, -.6, .8), d=(.2, .4, .9), polo=(1.0, .1, -.5))); b2 = con(c, cadera=(0, -.140, .040), pieD=pie(.110, .070, .320, 0, 20, 4), pieI=pie(-.115, .060, -.180, 30, -28), manoD=gar((.300, .620, .820), (-.05, -.30, .95), (0, -.95, -.3), .08, po=(1.0, 0, -.4)), **espada((-.300, 1.060, .880), (-.10, .10, 1), (0, -1, 0), d=(.55, -.5, .3)))
    g = GU(cadera=(0, -.430, .050), giro=(34, 0, 0), torso=(30, 0, 0), cabeza=(-24, 0, 0), pieD=pie(.140, 0, .260, 0, 24), pieI=pie(-.130, 0, -.200, 40, -30), manoD=palma('D', (.300, .080, .780), (0, -.12, .99), (0, -1, 0), .03, 'R', polo=(1.0, .5, -.3)), **espada((-.250, .640, .900), (-.06, -.40, .91), (0, -1, -.4), d=(.55, -.60, .3), polo=(1.0, -.1, -.5)), grune=(1, 1), boca=20, gola=.35, colaF=(.55, 0, 0, 0), cola=(12, 0, 0)); s = con(g, cadera=(0, -.440, .045), boca=2, grune=(.3, .3), gola=.05, parpadoD=.05, parpadoI=.05)
    r = GU(cadera=(-.010, -.260, 0), giro=(14, -14, 0), torso=(18, -2, 0), manoD=zar((.280, .860, .640)), **espada((-.380, 1.020, .560), (-.70, .40, .58), (.3, 0, .8), d=(.35, -.35, .8), polo=(1.0, -.1, -.55)))
    return claves([(0, G0()), (.07, a), (.20, b), (.36, b), (.42, c), (.465, b2), (.505, g), (.70, s), (.85, r), (T_APL, G0())], atraso_=JUNTO)
def fx_aplastante(t, W, pos): return polvo(t, .495, V(.05, .05, .62), 8, 1.1, .55, base=0, abre=.80)

# ------------------------------------------------------------------------------ habilidades para ella misma: en el acto
T_GRI = 1.20
def _grito():
    """El llamado: no grita, llama. El mentón arriba, la hoja apoyada en el suelo y un maullido largo que se oye de una isla a la otra."""
    a = GU(cadera=(0, -.120, -.010), giro=(2, -12, 0), torso=(12, 0, 0), cabeza=(14, 0, 0), manoD=zar((.260, 1.000, .420), (-.4, .2, .8)), **reves((-.540, .820, .080), (-.46, -.36, -.80), (-.28, -.80, .42)), parpadoD=.8, parpadoI=.8)
    g = con(cadera=(0, -.030, .010), giro=(-4, -6, 0), torso=(-10, 0, 0), cabeza=(-34, 0, 0), pieD=pie(.060, 0, .170, 0, 20), pieI=pie(-.060, 0, -.130, 10, -26), manoD=palma('D', (.560, .900, -.140), (.45, -.55, -.70), (0, -.6, -.8), .10, polo=(1.0, -.1, -.7)), **reves((-.580, .860, -.080), (-.62, -.34, -.70), (-.30, -.80, .30)), boca=36, sonrie=(-.3, -.3), parpadoD=.92, parpadoI=.92, cenoD=-16, cenoI=-16, gola=.25, orejaD=(-14, 4, 6), orejaI=(-14, 4, 6), lengua=(.15, .1), colaF=(.9, 0, 0, 0), respira=1.6)
    def suma(p, t): k = tramo(t, .10, .92, .06, .16); mas(p, cabeza=(1.0*k*math.sin(TAU*t*5.5), 5*k*math.sin(TAU*(t - .1)*.9), 0), boca=(4*math.sin(TAU*t*5.5))*k, cola=(0, 6*k*math.sin(TAU*t*1.6), 16*k*math.sin(TAU*t*2.2)))
    return claves([(0, G0()), (.055, a), (.13, g), (.90, con(g, cabeza=(-38, 0, 0), boca=30)), (T_GRI, G0())], suma=suma)
T_RUG = 1.25
def _rugido():
    """El bufido: el lomo arqueado, de costado para verse más grande, la cola de escobillón y todos los dientes. La leona del broche abre los ojos con ella."""
    a = GU(cadera=(0, -.110, -.080), giro=(4, -30, 0), torso=(10, -10, 0), cabeza=(-6, 8, 0), manoD=zar((.360, 1.020, .420)), leona=.0, eriza=.3, gola=.2)
    g = GU(cadera=(-.020, -.040, -.060), giro=(26, -58, 0), torso=(34, -10, 4), cabeza=(-6, 34, -6), pieD=pie(.020, 0, .180, 24, -14), pieI=pie(-.060, 0, -.130, 24, -50), asoma=(.040, -.010), manoD=gar((.300, 1.240, .640), (-.10, .72, .68), (-.2, -.65, .72), .34, po=(1.0, -.4, -.35)), **espada((-.773, 1.109, -.040), (-.745, .575, -.338), (0, 0, 1), d=(.1, -.3, .9), polo=(.94, .07, -.77)), boca=42, grune=(1, 1), gola=1.0, eriza=1.0, leona=1.0, parpadoD=.26, parpadoI=.26, cenoD=17, cenoI=17, parpB=(.45, .45), pupila=.0, orejaD=(-34, 30, -26), orejaI=(-34, 30, -26), lengua=(.10, 0), colaF=(.85, 0, 0, 0), cola=(-6, 0, 0))
    def suma(p, t): k = tramo(t, .12, .98, .05, .16); mas(p, cabeza=(1.0*k*math.sin(TAU*t*19), 4*k*math.sin(TAU*t*1.15 + .4), .8*k*math.sin(TAU*t*15)), boca=2.0*k*math.sin(TAU*t*21), gola=.05*k*math.sin(TAU*t*12), respira=1.0*k, torso=(.7*k*math.sin(TAU*t*19), 0, 0), cadera=(.03*k*math.sin(TAU*t*1.6), 0, 0))
    return claves([(0, G0()), (.07, a), (.15, g), (.96, con(g, cadera=(.020, -.050, -.050))), (T_RUG, G0())], suma=suma)
T_MUR = 1.05
def _muro():
    """La hoja como espejo: colgando de la mano derecha, de plano y clavada, con el brazo izquierdo sosteniéndola por atrás. Asoma un solo ojo por el costado."""
    e_ = dict(reves((-.184, 1.460, .810), (.04, -1, .027), (.30, .45, .84), (1, 0, 0), polo=(.90, -.63, -.34))); tr = palma('D', (.050, 1.060, .680), (-.55, .60, .58), (.10, -.05, 1), .06, 'R', polo=(1.0, -.7, -.3))
    a = GU(cadera=(0, -.130, -.030), giro=(4, -8, 0), torso=(4, 0, 0), manoD=zar((.200, 1.120, .580), (-.3, .6, .7)), **reves((-.330, 1.520, .640), (-.16, -.94, .20), (.20, .50, .84), (1, 0, 0), polo=(1.0, -.1, -.45))); g = GU(cadera=(.020, -.220, -.050), giro=(5, -4, 0), torso=(7, 0, 4), cabeza=(0, 0, 11), pieD=pie(.110, 0, .180, 0, 20), pieI=pie(-.110, 0, -.180, 14, -32), manoD=tr, **e_, parpadoD=.06, parpadoI=.30, cenoD=12, cenoI=12, gola=.15)
    r = GU(cadera=(-.010, -.190, -.010), giro=(7, -16, 0), manoD=zar((.260, 1.120, .600)), **reves((-.568, 1.381, .593), (-.63, -.755, .181), (.10, .35, .93), polo=(1.03, -.26, -.46))); r2 = GU(giro=(8, -22, 0), **{**espada((-.521, 1.353, .203), (-.987, .104, .12), (0, 0, 1), d=(.1, 0, .95), polo=(.98, .03, -.39)), 'arma': 60.0})
    return claves([(0, G0()), (.070, a), (.135, g), (.76, con(g, cadera=(.025, -.230, -.045), gola=.05)), (.86, r), (.94, r2), (T_MUR, G0())])
def fx_muro(t, W, pos): return polvo(t, .125, V(-.05, .05, .74), 4, .6, .36, base=0, abre=.40)
T_FOR = 1.25
def _fortaleza():
    """La zarpa sobre la leona del broche, los ojos cerrados un segundo. Cuando los abre, planta los pies y ya no hay quien la mueva."""
    ma = palma('D', (.150, 1.180, .400), (-.62, .72, -.10), (0, -.10, -1), .12, 'T', polo=(1.0, -.9, -.2)); a = QU(cadera=(0, -.040, 0), giro=(0, -6, 0), torso=(2, 0, 0), cabeza=(14, 4, 0), pieD=pie(.050, 0, .120, 0, 20), pieI=pie(-.060, 0, -.080, 0, -24), manoD=ma, parpadoD=1, parpadoI=1, cenoD=-10, cenoI=-10)
    s = con(a, pieD=pie(.110, .160, .190, 0, 24, -8), cadera=(-.040, -.050, 0), torso=(-2, 0, -5), cabeza=(4, 0, 2), parpadoD=.8, parpadoI=.8); g = QU(cadera=(0, -.230, .010), giro=(8, -10, 0), torso=(12, 0, 0), cabeza=(-4, 0, 0), pieD=pie(.150, 0, .230, 0, 26), pieI=pie(-.130, 0, -.160, 10, -32), manoD=zar((.330, 1.040, .520), (.1, .4, .9), ci=.40), **reves((-.600, .900, -.020), (-.60, -.20, -.76), (-.25, -.75, .45)), parpadoD=.12, parpadoI=.12, cenoD=13, cenoI=13, grune=(.7, .7), gola=.45, leona=1.0, boca=2, colaF=(.5, 0, 0, 0))
    return claves([(0, G0()), (.12, a), (.36, a), (.50, s), (.61, g), (.96, con(g, cadera=(0, -.215, .010), gola=.2, grune=(.3, .3), leona=.0)), (T_FOR, G0())])
def fx_fortaleza(t, W, pos): return polvo(t, .602, V(.27, .05, .22), 6, .7, .42, base=0, abre=.50)
T_ALI = 1.35
def _aliento():
    """Se lame la herida: una lamida corta en la zarpa, una sacudida de la cabeza a la cola, y queda como nueva."""
    e_ = dict(reves(**{**REPOSO_ARMA, 'w': 'R'})); la = palma('D', (.040, 1.420, .520), (-.30, .88, .36), (0, -.38, -.92), .45, 'C', polo=(1.0, -.8, -.2)); a = con(cadera=(0, -.070, 0), giro=(3, 0, 0), torso=(9, 6, 0), cabeza=(14, 8, 8), manoD=la, **e_, parpadoD=.92, parpadoI=.92, boca=9, lengua=(.95, .3)); a2 = con(a, cabeza=(6, 6, 4), lengua=(.95, -.2), manoD=np.array(la) + mm(0, -.05, .01), boca=10)
    s = con(cadera=(0, -.110, 0), giro=(5, 0, 0), torso=(12, 0, 0), cabeza=(10, 0, 0), manoD=zar((.470, .860, .280), (.1, -.5, .8), ci=.3), **e_, parpadoD=1, parpadoI=1, gola=.5); c = QU(cadera=(0, .010, 0), torso=(-6, 2, 0), cabeza=(-12, 0, 0), parpadoD=.55, parpadoI=.55, sonrie=(.7, .7), respira=3.2, colaF=(.7, 0, 0, 0))
    def suma(p, t): k = tramo(t, .56, .92, .06, .08); f = TAU*(t - .56)*7.5; mas(p, cabeza=(0, 4*k*math.sin(f), 17*k*math.sin(f)), torso=(0, 9*k*math.sin(f - .7), 3*k*math.sin(f - .7)), giro=(0, 5*k*math.sin(f - 1.3), 0), cola=(0, 22*k*math.sin(f - 2.2), 20*k*math.sin(f - 3)), eriza=.25*k)
    return claves([(0, G0()), (.15, a), (.27, a2), (.40, a), (.54, s), (.92, s), (1.08, c), (T_ALI, G0())], suma=suma)
T_FUR = 1.70
def _furia():
    """Su definitiva: se hace un ovillo en el suelo con la hoja cruzada en la espalda, se le para todo el pelo, y salta hacia afuera de sí misma con las uñas y la cola en llamas."""
    a = GU(cadera=(0, -.470, -.060), giro=(34, 0, 0), torso=(40, 0, 0), cabeza=(30, 0, 0), manoD=palma('D', (.260, .080, .520), (0, -.1, .99), (0, -1, 0), .30, 'R', polo=(1.0, .5, -.3)), **espada((-.686, .867, -.066), (-.354, .412, -.839), (0, 0, 1), d=(.1, -.5, .8), polo=(1.14, .59, -.65), ug=-.12, uq=-.12), parpadoD=1, parpadoI=1, eriza=.4, gola=.2, pieD=pie(.110, 0, .120, 10, 24), pieI=pie(-.110, 0, -.120, 24, -24), pupila=0)
    g = GU(raiz=(0, .130, 0), cadera=(0, .030, 0), giro=(-8, -14, 0), torso=(-16, -8, 0), cabeza=(-18, 4, 0), pieD=pie(.130, .090, .130, 0, 22, 34, 0, .3), pieI=pie(-.130, .040, -.180, 0, -26, 50, 0, .3), manoD=gar((.660, 1.560, .280), (.45, .80, .40), (-.1, -.4, .9), .30, po=(1.0, -.1, -.4)), **espada((-.640, 1.500, -.060), (-.62, .74, -.26), (0, 0, 1), d=(-.2, .5, .8), polo=(1.0, .1, -.5), ug=-.12, uq=-.12), boca=44, grune=(1, 1), gola=1.0, eriza=1.0, leona=1.0, parpadoD=.18, parpadoI=.18, cenoD=17, cenoI=17, parpB=(.4, .4), pupila=0, lengua=(.12, 0), orejaD=(-28, 24, -20), orejaI=(-28, 24, -20), colaF=(1, 0, 0, 0)); g2 = con(g, raiz=(0, 0, 0), cadera=(0, -.090, 0), pieD=pie(.140, 0, .170, 0, 24), pieI=pie(-.130, 0, -.170, 14, -30))
    h = GU(**espada((-.560, 1.167, -.065), (-.735, .344, -.584), (.4, .1, -.9), d=(.10, -.42, .80), polo=(.93, -.19, -.85)), cadera=(0, -.330, .010), giro=(22, -20, 0), torso=(24, -4, 0), cabeza=(-14, 4, -4), manoD=gar((.260, .640, .680), (0, -.30, .95), (0, -.95, -.3), .30), boca=8, grune=(1, 1), gola=.6, eriza=.6, leona=1.0, pupila=0, parpadoD=.12, parpadoI=.12, cenoD=16, cenoI=16, colaF=(.7, 0, 0, 0))
    def suma(p, t): q = tramo(t, .08, .32, .05, .03); k = tramo(t, .36, 1.20, .05, .20); mas(p, cadera=(.010*q*math.sin(TAU*t*25), 0, 0), cabeza=(1.4*k*math.sin(TAU*t*18), 1.2*k*math.sin(TAU*t*14), 0), boca=2.5*k*math.sin(TAU*t*20), gola=.06*k*math.sin(TAU*t*11), respira=1.4*k)
    return claves([(0, G0()), (.10, a), (.31, a), (.40, g), (.52, g2), (1.14, g2), (1.40, h), (T_FUR, G0())], suma=suma)

# ------------------------------------------------------------------------------ cuando le pegan
T_IMP, T_IMF = .42, .72
def _impacto():
    """Se va con el golpe, como el agua."""
    g = GU(cadera=(.050, -.210, -.110), giro=(4, -36, 5), torso=(6, -16, 12), cabeza=(-4, -18, 16), parpadoD=.90, parpadoI=.75, grune=(.7, .4), boca=7, gola=.25, orejaD=(-24, 12, 0), orejaI=(-24, 12, 0), pieI=pie(-.060, 0, -.300, 14, -46), manoD=zar((.360, 1.000, .400), (.1, .2, .9))); return claves([(0, G0()), (.055, g), (.14, con(g, cabeza=(-2, -8, 10), torso=(9, -10, 7), parpadoD=.3, parpadoI=.3)), (T_IMP, G0())])
def _impacto_fuerte():
    """Uno de los que duelen: resbala hacia atrás, clava la zarpa en el suelo para frenar y levanta la cara con los ojos encendidos."""
    e_ = espada((-.700, 1.005, .022), (-.884, .275, -.375), (0, 0, 1), d=(.2, -.5, .8), polo=(.90, -.40, -.72)); g = GU(cadera=(0, -.240, -.190), giro=(18, -12, 0), torso=(30, 6, 0), cabeza=(6, 12, 10), parpadoD=-.06, parpadoI=.04, cenoD=-10, cenoI=-10, cejaD=.2, cejaI=.2, boca=22, gola=.6, eriza=.4, pupila=.9, orejaD=(-26, 14, 0), orejaI=(-26, 14, 0), pieD=pie(.050, .030, .180, 0, 10), pieI=pie(-.095, 0, -.320, 14, -42), manoD=palma('D', (.320, .620, .520), (0, -.55, .83), (0, -.8, -.5), .15), **e_); b = GU(cadera=(0, -.400, -.170), giro=(30, -8, 0), torso=(28, 0, 0), cabeza=(24, 0, 0), manoD=palma('D', (.300, .080, .480), (0, -.1, .99), (0, -1, 0), .30, 'R', polo=(1.0, .5, -.3)), **e_, parpadoD=1, parpadoI=1, grune=(.6, .6), gola=.2, pieD=pie(.080, 0, .190, 0, 16), pieI=pie(-.100, 0, -.300, 24, -40))
    u = con(b, cabeza=(-22, 0, -4), parpadoD=.06, parpadoI=.06, cenoD=15, cenoI=15, boca=3); return claves([(0, G0()), (.055, g), (.16, con(g, cadera=(0, -.27, -.20))), (.30, b), (.40, b), (.52, u), (T_IMF, G0())])
T_ATU = 1.60
def p_aturdido(t):
    """Mareada: sentada en los talones, las pupilas enormes, y la cabeza que sigue a unas estrellas que nadie más ve."""
    T = T_ATU; a = TAU*t/T; s, c = math.sin(a), math.cos(a); p = GU(cadera=(0, -.300, -.060), giro=(10, -6, 0), torso=(14, 0, 0), cabeza=(-4, 0, 0), parpadoD=.02, parpadoI=.02, cenoD=-12, cenoI=-12, cejaD=.12, cejaI=.12, pupila=1.0, sonrie=(-.2, -.2), boca=5, orejaD=(4, 24, 0), orejaI=(4, 24, 0), pieD=pie(.120, 0, .170, 0, 26), pieI=pie(-.110, 0, -.110, 20, -28), manoD=palma('D', (.330, .560, .420), (-.05, -.55, .83), (0, -.8, -.5), .25, polo=(1.0, 0, -.5)), **espada((-.640, .800, .160), (-.86, -.22, -.38), (0, 0, 1), d=(.1, -.7, .7), polo=(1.0, -.1, -.6)), colaF=(0, .45, 0, 0), cola=(6, 0, 0))
    mas(p, cadera=(.040*s, .010*c, .015*c), giro=(2*c, 5*s, 4*s), torso=(3*c, 4*s, -6*math.sin(a - .4)), cabeza=(8*math.cos(a - .6), 16*math.sin(a - .3), 9*math.sin(a - .7)), mirada=(12*math.sin(a), 8*math.cos(a)), manoD=mm(.04*math.sin(a - .8), 0, .03*c), manoI=mm(.03*math.sin(a - .8), 0, .02*c)); return p
def fx_aturdido(t, W, pos): c = en_cab(W, pos, 0, .56, -.02); return {f'Estrella{i}': (c + V(.40*math.cos(g), .045*math.sin(3*g), .40*math.sin(g)), ry(-g*2) @ rx(.2), .90 + .15*math.sin(2*g)) for i in range(5) for g in (TAU*(t/T_ATU + i/5),)}
T_CAE, T_CAI, T_LEV = 1.05, 3.2, 1.10
def _TUMBADA(**k):
    """De costado, encogida sobre su izquierda, con la cola encima. El mandoble queda delante, al alcance de la mano."""
    return con(**{**dict(raiz_g=(0, 0, -82), raiz=(.500, -.495, 0), cadera=(0, -.120, -.020), giro=(12, 0, 0), torso=(30, 6, -10), cabeza=(26, 6, -10), parpadoD=1, parpadoI=1, sonrie=(-.3, -.3), boca=3, pieD=pie(-.020, .300, .330, 0, 6, -10, 0, 1), pieI=pie(.050, .330, .220, 0, -4, 16, 0, 1), mundo=1.0, manoD=palma('D', (.135, 1.080, .600), (-.10, .60, .78), (-.6, -.6, .3), .35, 'T', polo=(1.0, -.6, .2)), manoI=palma('I', (-.120, .960, .560), (.30, -.50, .80), (.5, -.8, 0), .35, 'T', polo=(1.0, -.6, .2)), espL=(1, .30, .060, .95, -.94, .02, .34, 0, 0, 1), orejaD=(0, 20, 0), orejaI=(0, 20, 0), colaF=(0, 0, 0, .3), cola=(0, 0, 0), tela=(.2, 84)), **k})
def _cae():
    """Se le doblan las piernas despacio: apoya la zarpa, después el codo, y se acuesta de costado como quien se rinde al sueño."""
    a = GU(cadera=(0, -.260, -.120), giro=(6, -10, 0), torso=(10, 6, 8), cabeza=(-16, 10, 12), parpadoD=-.05, parpadoI=-.05, cenoD=-12, cenoI=-12, cejaD=.2, cejaI=.2, boca=16, gola=.35, pupila=1.0, manoD=palma('D', (.560, 1.020, .300), (.5, .2, .8), (0, -1, 0), .1), **espada((-.660, .980, .240), (-.88, .10, .30), (0, 0, 1), d=(.2, -.3, .9), polo=(1.0, 0, -.6))); d = _TUMBADA()
    b = GU(raiz_g=(0, 0, -14), raiz=(.060, .050, 0), cadera=(.060, -.480, -.080), giro=(16, 0, 0), torso=(26, 0, -8), cabeza=(6, 0, -10), parpadoD=.55, parpadoI=.55, cenoD=-12, cenoI=-12, boca=6, pupila=.6, manoD=palma('D', (.480, .110, .330), (.3, -.2, .9), (0, -1, 0), .1, 'R', polo=(1.0, .5, 0)), **espada((-.420, .520, .480), (-.60, -.24, .76), (0, 1, 0), d=(.3, -.5, .8), polo=(1.0, 0, -.5)), pieD=pie(.100, 0, .220, 0, 20), pieI=pie(-.090, 0, -.060, 26, -20))
    c = con(d, raiz_g=(0, 0, -52), raiz=(.300, -.235, 0), cabeza=(14, 0, -6), parpadoD=.8, parpadoI=.8, espL=(1, .10, .20, .85, -.92, .02, .38, 0, 0, 1)); return claves([(0, G0()), (.10, a), (.30, con(a, cadera=(.03, -.36, -.12), cabeza=(-4, 2, 2), boca=6)), (.48, b), (.62, c), (.74, con(d, cabeza=(30, 6, -14))), (.86, con(d, cabeza=(23, 6, -8))), (T_CAE, d)])
def fx_cae(t, W, pos): return polvo(t, .70, V(.55, .05, .05), 5, .8, .45, base=0, abre=.6)
def p_caido(t): T = T_CAI; b = aire(t, T/2); p = _TUMBADA(); mas(p, respira=1.5*b, torso=(-1.4*b, 0, 0), cola=(0, 3*seno(t, T), 14*campana(t, 1.9, .3)), orejaI=(0, 0, 18*campana(t, 2.4, .12))); return p
def fx_caido(t, W, pos): c = en_cab(W, pos, 0, 0, 0) + V(0, .42, .05); return {f'Estrella{i}': (c + V(.28*math.cos(g), .035*math.sin(3*g), .28*math.sin(g)), ry(-g*2), .78 + .12*math.sin(2*g)) for i in range(4) for g in (TAU*(t/T_CAI + i/4),)}
def _levanta():
    """Se despierta de un parpadeo, rueda hasta quedar en cuatro apoyos, se estira como si hubiera dormido la siesta y se levanta."""
    d = _TUMBADA(); a = con(d, raiz_g=(0, 0, -58), raiz=(.340, -.250, 0), cabeza=(-6, 0, 10), parpadoD=.30, parpadoI=.30, boca=0, sonrie=(0, 0), manoD=palma('D', (.240, .900, .480), (.2, -.8, .5), (.5, -.6, 0), .1, 'T', polo=(1.0, .2, .3))); pl = palma('D', (.250, .070, .700), (0, -.1, .99), (0, -1, 0), .04, 'R', polo=(1.0, .4, -.3)); pi_ = palma('I', (-.250, .070, .700), (0, -.1, .99), (0, -1, 0), .04, 'R', polo=(1.0, .4, -.3))
    b = con(P0(), mundo=1.0, cadera=(0, -.360, -.200), giro=(46, 0, 0), torso=(30, 0, 0), cabeza=(-40, 0, 0), manoD=pl, manoI=pi_, arma=0, desliza=0, rueda=0, pieD=pie(.110, 0, .080, 0, 16), pieI=pie(-.110, 0, -.060, 0, -16), parpadoD=.9, parpadoI=.9, boca=12, espL=d['espL'], colaF=(.9, 0, 0, 0), cola=(16, 0, 0)); g_ = C.puño('I', (.060, .200, .820), (-.94, .02, .34), (0, -.8, .5), polo=(1.0, .3, -.3)); c = con(b, cadera=(0, -.420, -.040), giro=(34, 10, 0), torso=(34, 10, 0), cabeza=(-10, 0, 0), parpadoD=.2, parpadoI=.2, boca=0, manoI=g_, manoD=palma('D', (.330, .420, .520), (0, -.5, .8), (0, -.8, -.5), .2))
    s0 = espada((.060, .200, .860), (-.94, .02, .34), (0, 0, 1), d=(0, -.8, .5), polo=(1.0, .3, -.3)); c2 = con(c, **s0, espL=(0, *d['espL'][1:])); l = con(P0(), cadera=(0, -.160, 0), giro=(10, 0, 0), torso=(12, 0, 0), cabeza=(-4, 0, 0), manoD=zar((.360, 1.000, .440)), **espada((-.430, .960, .560), (-.88, .20, .40), (0, 0, 1), d=(.3, -.4, .8), polo=(1.0, -.1, -.5))); m_ = con(b, raiz_g=(0, 0, -30), raiz=(.170, .110, 0), cabeza=(-24, 0, 4), parpadoD=.6, parpadoI=.6, boca=4, pieD=pie(.090, .200, .200, 0, 10, 0, 0, .7), pieI=pie(-.060, .200, .080, 0, -10, 10, 0, .7), manoD=palma('D', (.260, .200, .640), (.05, -.3, .95), (0, -1, 0), .06, 'R', polo=(1.0, .3, -.2)), manoI=palma('I', (-.200, .420, .660), (0, -.4, .9), (0, -1, 0), .1, 'R', polo=(1.0, .3, -.2)))
    return claves([(0, d), (.15, a), (.26, m_), (.37, b), (.52, con(b, cadera=(0, -.330, -.230), cabeza=(-46, 0, 0))), (.66, c), (.68, c2), (.84, l), (T_LEV, P0())])
T_HER = 2.2
def p_herido(t):
    """Con poca vida: agachada, una zarpa en el costado, la hoja de bastón, y los ojos que no se apagan."""
    T = T_HER; b = aire(t, T/2); s = seno(t, T); p = con(cadera=(.030, -.250, -.040), giro=(14, 6, 2), torso=(24, -4, 5), cabeza=(-4, 0, 6), parpadoD=.30, parpadoI=.30, cenoD=2, cenoI=2, sonrie=(-.4, -.4), boca=6, orejaD=(10, 18, 0), orejaI=(10, 18, 0), pieD=pie(.090, 0, .150, 0, 22), pieI=pie(-.090, 0, -.150, 14, -28), manoD=palma('D', (.130, .930, .420), (-.80, -.25, .30), (-.1, .1, -1), .15, 'R', polo=(1.0, -.5, -.3)), **reves((-.450, 1.420, .420), (-.08, -.99, .06), (.25, .45, .85), polo=(1.0, 0, -.45)), colaF=(0, .75, 0, 0))
    mas(p, cadera=(0, -.018*b, 0), torso=(-5.0*b, 0, .8*s), cabeza=(-2*b, 1.5*s, 1.2*s), boca=4*b, respira=2.4*b, cola=(0, 4*s, 10*s), manoD=mm(0, .014*b, .010*b), parpadoD=.6*parpadeo(t, 1.7), parpadoI=.6*parpadeo(t, 1.7)); return p
T_VIC = 2.0
def _victoria():
    """Subió de nivel: tira el mandoble al aire sin mirarlo, lo ataja al revés, lo guarda detrás de la pierna y te cierra los ojos despacio, que es como sonríe un gato."""
    a = con(P0(), cadera=(0, -.190, 0), giro=(8, 0, 0), torso=(12, 0, 0), cabeza=(2, 0, 0), **espada((-.560, .880, .360), (-.30, .30, .90), (1, 0, 0), d=(.2, -.6, .8), polo=(1.0, -.1, -.6)), manoD=zar((.380, .960, .420)), sonrie=(.6, .6)); m0 = V(-.560, 1.700, .240); ma = C.palma('I', (-.560, 1.660, .260), (0, .90, .42), (.1, -.4, .9), .18, polo=(1.0, 0, -.4)); T1_, T2_ = .34, .98; y_ = lambda t: 1.62 + 4.05*(t - T1_)*(T2_ - t)/((T2_ - T1_)**2/4)*.34
    r = con(P0(), cadera=(0, .010, 0), torso=(-6, 0, 0), cabeza=(-6, 0, 0), manoI=ma, sonrie=(.9, .9), colaF=(.9, 0, 0, 0)); q = con(P0(), cadera=(0, -.050, 0), torso=(0, 0, 0), cabeza=(2, 0, 4), sonrie=(1, 1), feliz=1.0, colaF=(.9, 0, 0, 0), manoD=palma('D', (.420, 1.060, .360), (-.1, .7, .7), (-.2, -.7, .7), .3, polo=(1.0, -.6, -.3)))
    f = claves([(0, P0()), (.20, a), (T1_, con(r, **espada(m0, (-.05, 1, .05), (1, 0, 0), d=(0, .8, .5), polo=(1.0, 0, -.4)))), (.36, r), (.92, con(r, cabeza=(-2, 6, 6), parpadoD=.2, parpadoI=.2)), (T2_, con(r, manoI=reves(m0, (-.10, -1, -.15), (0, .75, .65), polo=(1.0, 0, -.4))['manoI'], arma=VUELTA)), (1.20, con(q, feliz=0.0, parpadoD=.9, parpadoI=.9)), (1.30, q), (1.72, q), (T_VIC, P0())])
    def g(t):
        p = f(t)
        if T1_ - .012 <= t <= T2_ + .012: u = (t - T1_)/(T2_ - T1_); an = math.radians(90 - 540*max(0, min(1, u))); p['espL'][:] = (1, -.565 - .02*u, y_(min(T2_, max(T1_, t))), .250, -.10, math.sin(an), math.cos(an), 1, 0, 0)
        return p
    g.claves_ = getattr(f, 'claves_', None); return g
def fx_victoria(t, W, pos):
    d = {}; az = random.Random(9)
    for i in range(6):
        g, r = TAU*i/6 + .3, az.uniform(.75, 1.05); u = (t - .40 - .03*i)/1.05
        if 0 < u < 1: q = 1 - (1 - min(1, u*2.2))**2; d[f'Estrella{i}'] = (V(math.cos(g)*r*q, 1.55 + .75*q + .35*math.sin(g) - .55*u*u, math.sin(g)*r*q), ry(3*u + g), 1.5*nace(u, .12, .35))
    return d

def clips():
    GG, KK, II = ('G', 'G'), ('K', 'K'), ('I', 'I')
    return [('Ataque1', TG, _ataque1(), None, 60, GG), ('Ataque2', TG, _ataque2(), None, 60, GG), ('Ataque3', TG, _ataque3(), fx_ataque3, 60, GG), ('Zarpazo1', TG, _zarpazos('ID'), None, 60, KK), ('Zarpazo2', TG, _zarpazos('DI'), None, 60, KK),
            ('Tajo_giratorio', T_GIR, _giratorio(), None, 60, GG), ('Torbellino', T_TOR, _torbellino(), None, 60, GG), ('Embestida', T_EMB, _embestida(), None, 60, GG), ('Estocada', T_EST, _estocada(), None, 60, GG), ('Partidor', T_PAR, _partidor(), fx_partidor, 60, GG), ('Corte_del_rey', T_REY, _reina(), None, 60, GG), ('Tajo_doble', T_DOB, _tajo_doble(), None, 60, GG), ('Pomo', T_POM, _pomo(), None, 60, GG), ('Aplastante', T_APL, _aplastante(), fx_aplastante, 60, GG),
            ('Grito', T_GRI, _grito(), None, 60, GG), ('Rugido', T_RUG, _rugido(), None, 60, GG), ('Muro', T_MUR, _muro(), fx_muro, 60, GG), ('Fortaleza', T_FOR, _fortaleza(), fx_fortaleza, 60, GG), ('Aliento', T_ALI, _aliento(), None, 60, GG), ('Furia', T_FUR, _furia(), None, 60, GG),
            ('Impacto', T_IMP, _impacto(), None, 60, GG), ('Impacto_fuerte', T_IMF, _impacto_fuerte(), None, 60, GG), ('Aturdido_loop', T_ATU, p_aturdido, fx_aturdido, 30, '-'), ('Cae', T_CAE, _cae(), fx_cae, 60, ('G', '-')), ('Caido_loop', T_CAI, p_caido, fx_caido, 30, '-'), ('Levanta', T_LEV, _levanta(), None, 30, ('-', 'I')), ('Herido_loop', T_HER, p_herido, None, 30, '-'), ('Victoria', T_VIC, _victoria(), fx_victoria, 30, II)]
