"""El Bobtail samurái jugable, peleando: los tres cortes de la katana, los zarpazos cuando no la lleva, un gesto propio para cada una de sus quince habilidades, y lo que le pasa
cuando le pegan.

Los segundos salen del juego: cada golpe normal entra a los 0,32 s y las habilidades a los 0,20; las de varios golpes siguen cada .25 o .375. SALE dice cuándo y de dónde sale cada
una: lo leen los efectos, los sonidos y la película. Salen de Guardia y vuelven a Guardia.
"""
from bobtail_clips import *
import bobtail_clips as C

TG, G1 = .80, .32                                                                                                       # lo que dura un golpe normal y cuándo entra
_e = V(-1, 1, 1)
SALE = {}                                                                                                               # clip: (segundos en que pega, de dónde)
def I_(c, d=(.30, .30, .92), n=(0, -.6, .8), ci=.12, w='R', polo=(1.0, -.6, -.4), pu=.1): return palma('I', alc('I', np.array(c, float)*_e), np.array(d, float)*_e, np.array(n, float)*_e, ci, w, polo=polo, pulgar=pu)          # la derecha abierta, con la x hacia su lado
PI, PD = lambda x=-.070, z=.300, y=0.0, a=-8, *r: pie(x, y, z, 0, a, *r), lambda x=.110, z=-.230, y=0.0, t=20, a=46, *r: pie(x, y, z, t, a, *r)      # el pie derecho (I) adelante, el izquierdo (D) atrás
IRA = dict(grune=(1, 1), cenoD=14, cenoI=14, parpadoD=.26, parpadoI=.26)
def junto(*F):
    def suma(p, t): [f(p, t) for f in F if f]
    return suma
def tiembla(t0, t1, a=1.0, hz=17):
    def suma(p, t): k = tramo(t, t0, t1, .08, .06); mas(p, cabeza=(.7*a*k*math.sin(TAU*t*hz), .5*a*k*math.sin(TAU*t*(hz - 4)), 0), torso=(.5*a*k*math.sin(TAU*t*(hz - 2)), 0, 0), manoD=mm(0, .005*a*k*math.sin(TAU*t*(hz + 2)), 0), respira=.8*k)
    return suma
def golpe(n, T_, K, ts, suma=None, fx=None, fps=60, de='hoja', u=('G', 'G')):
    """Arma un gesto: K, las posturas; ts, cuándo pega."""
    SALE[n] = (ts if isinstance(ts, tuple) else (ts,), de); a, b = {'G': G0, 'I': P0}[u[0]], {'G': G0, 'I': P0}[u[1]]
    return (n, T_, claves([(0, a())] + K + [(T_, b())], suma=suma), fx, fps, u)
def giro_(t0, t1, n=1, ease=.10):
    """El cuerpo entero gira n vueltas entre t0 y t1."""
    def suma(p, t):
        u = min(1, max(0, (t - t0)/(t1 - t0))); p['raiz_g'][1] = 0 if u >= 1 else p['raiz_g'][1] + 360*n*(u - ease*math.sin(TAU*u))
    return suma
def brillo(W, pos, t, ts, x=.80, k=1.0, d=.16):
    """El destello que corre por el filo hasta la punta."""
    u = (t - ts)/d
    return {'FulgorI': (filo_(W, pos, mz(.25, x + .15, min(1, u*1.4))), rz(2*u), 1.6*k*nace(u, .25, .6))} if 0 < u < 1 else {}
def petalos(t, t0, c, n=6, dura=.9, r=.5, sube=.35, k=1.0, base=0, abre=1.0, hacia=(0, 0, 0)):
    """Pétalos que se sueltan de c, se abren y caen dando vueltas."""
    d = {}; h = np.array(hacia, float)
    for i in range(n):
        u = (t - t0 - .018*i)/(dura*(.75 + .1*(i % 4)))
        if 0 < u < 1: g = 2.4*(i + base); q = 1 - (1 - u)**2; d[f'PetaloX{(i + base) % 10}'] = (np.asarray(c, float) + V(math.cos(g)*r*q*abre, sube*4*u*(1 - u) - .55*u*u + .10*math.sin(g*3), math.sin(g)*r*q*abre) + h*q, giro(300*u + 60*i, 200*u + 40*i, 90*math.sin(4*u + i)), 1.5*k*nace(u, .12, .35))
    return d
def remolino(t, t0, t1, n=10, r0=.65, r1=1.15, vueltas=1.6, k=1.0):
    """Pétalos que giran alrededor suyo, a distintas alturas."""
    d = {}; q = tramo(t, t0, t1, .15, .30)
    if q > .01:
        for i in range(n): g = TAU*(vueltas*(t - t0) + i/n) + .4*i; r = mz(r0, r1, .5 + .5*math.sin(i*2.1 + t*2)); d[f'PetaloX{i}'] = (V(math.cos(g)*r, .35 + 1.75*((i*.37 + .30*(t - t0)) % 1.0), -math.sin(g)*r), giro(200*t + 50*i, -math.degrees(g), 40), 1.5*k*q)
    return d

# ------------------------------------------------------------------------------ los tres cortes
FIR = dict(grune=(.8, .8), cenoD=14, cenoI=14, parpadoD=.26, parpadoI=.26)
def _ataque1():
    """De arriba a la derecha hacia abajo a la izquierda, con todo el cuerpo detrás."""
    a = GU(cadera=(-.020, -.120, -.050), giro=(2, -20, 0), torso=(-2, -34, -3), cabeza=(2, 0, 0), **kat((.500, 1.400, .160), (.52, .66, -.54), (.10, .60, .78)))
    g = GU(cadera=(.010, -.190, .110), giro=(12, 10, 0), torso=(16, 6, 3), cabeza=(2, 0, 0), pieI=PI(-.080, .360), pieD=PD(.110, -.240, 0, 30), **FIR, boca=13, **kat((.060, 1.110, .640), (-.26, .02, .96), (-.55, -.83, -.10)))
    s = con(g, giro=(13, 20, 0), torso=(20, 24, 4), boca=5, **kat((-.150, .930, .560), (-.74, -.42, .52), (-.50, -.45, -.74)))
    return claves([(0, G0()), (.17, a), (.225, con(a, torso=(-3, -37, -3))), (G1, g), (.40, s), (.54, con(s, torso=(18, 22, 3), boca=1)), (TG, G0())])
def _ataque2():
    """Vuelve por donde vino: sube de la izquierda a la derecha y termina con la hoja arriba."""
    a = GU(cadera=(.020, -.230, -.010), giro=(12, 30, 0), torso=(18, 30, 3), cabeza=(-2, 0, 0), **kat((-.130, .950, .500), (-.80, -.34, .46), (-.30, .10, -.94)))
    g = GU(cadera=(-.010, -.130, .100), giro=(4, 8, 0), torso=(4, 4, -3), cabeza=(-3, 0, 0), pieI=PI(-.080, .350), **FIR, boca=13, **kat((.040, 1.130, .650), (-.10, .16, .98), (.62, .76, -.10)))
    s = con(g, cadera=(-.020, -.100, .070), giro=(0, -12, 0), torso=(-4, -28, -4), boca=5, **kat((.470, 1.400, .330), (.72, .66, .20), (.50, -.72, .48)))
    return claves([(0, G0()), (.17, a), (.225, con(a, torso=(20, 33, 3))), (G1, g), (.40, s), (.54, con(s, torso=(-4, -25, -3), boca=1)), (TG, G0())])
def _ataque3():
    """El de arriba, a dos manos: se estira, salta apenas y parte."""
    a = GU(raiz=(0, .080, .0), cadera=(0, -.010, -.030), giro=(-3, 6, 0), torso=(-11, 0, 0), cabeza=(-3, 0, 0), pieI=pie(-.070, .130, .280, -10, -6), pieD=pie(.110, .0, -.190, 26, 40), cenoD=12, cenoI=12, **kat((.050, 1.560, .560), (.06, .99, -.02), (0, .02, 1)))
    g = GU(cadera=(0, -.260, .140), giro=(18, 6, 0), torso=(24, 0, 0), cabeza=(-8, 0, 0), pieI=PI(-.080, .440), pieD=PD(.110, -.260, 0, 34), grune=(1, 1), cenoD=15, cenoI=15, boca=20, viento=.7, **kat((.020, 1.000, .740), (-.02, -.06, 1.0), (0, -1, -.06)))
    s = con(g, cadera=(0, -.290, .130), torso=(28, 0, 0), boca=8, **kat((.010, .840, .660), (-.02, -.40, .92), (0, -.92, -.40)))
    return claves([(0, G0()), (.17, a), (.235, con(a, raiz=(0, .095, .01))), (G1, g), (.385, s), (.55, con(s, boca=1, viento=0)), (TG, G0())])
def fx_ataque1(t, W, pos): return junta(brillo(W, pos, t, G1 - .05, k=.9), petalos(t, G1, pos['Mandoble'], 3, .55, .35, .15, .8))
def fx_ataque2(t, W, pos): return junta(brillo(W, pos, t, G1 - .05, k=.9), petalos(t, G1, pos['Mandoble'], 3, .55, .35, .25, .8, base=3))
def fx_ataque3(t, W, pos): return junta(brillo(W, pos, t, G1 - .05, k=1.4), petalos(t, G1, V(0, .5, .95), 5, .7, .55, .35, .9, base=5), polvo(t, G1 + .02, V(0, .05, .55), 6, .7, .40, base=0, abre=.55))
def _zarpazo(l):
    sg = 1 if l == 'D' else -1; o = 'I' if l == 'D' else 'D'; br = lambda q, c: HOM[q] + (np.array(c, float) - HOM[q])*KB; gd = {'mano' + o: palma(o, br(o, (-sg*.300, 1.130, .560)), (sg*.15, .80, .58), (sg*.3, -.5, .8), .45, 'T', polo=(1.0, -.9, -.2))}; pp = lambda c, d, n, ci=.38, po=(1.0, .1, -.4): {'mano' + l: palma(l, br(l, c), d, n, ci, 'R', polo=po, pulgar=.3)}
    a = GL(cadera=(sg*-.02, -.120, -.040), giro=(0, 10 + sg*20, 0), torso=(-2, sg*20, sg*-5), cabeza=(3, 0, 0), **pp((sg*.640, 1.560, .180), (sg*.10, .85, .50), (0, -.4, 1), po=(1.0, .1, -.5)), **gd, grune=(.4, .6)); g = GL(cadera=(sg*.03, -.165, .095), giro=(8, 10 - sg*14, 0), torso=(11, -sg*20, sg*4), cabeza=(5, 0, 0), pieI=pie(-.050, 0, .300, 0, -10), pieD=pie(.085, 0, -.220, 40, 32), **pp((sg*.020, 1.080, .820), (-sg*.45, -.35, .80), (-sg*.5, -.75, -.3), .50), **gd, grune=(1, 1), boca=13); s = con(g, torso=(11, -sg*24, sg*4), **pp((-sg*.240, .910, .680), (-sg*.80, -.45, .30), (-sg*.3, -.6, -.7), .45), boca=7)
    return a, g, s
def _zarpazos(orden): (a1, g1, s1) = _zarpazo(orden[0]); return claves([(0, GL0()), (.18, a1), (G1, g1), (.39, s1), (.52, con(s1, boca=1)), (TG, GL0())])


# ------------------------------------------------------------------------------ Katana
def tajo_del_cerezo():
    """Un corte ancho, de lado a lado, a la altura del pecho: la hoja dibuja medio cielo rosado."""
    a = GU(cadera=(-.030, -.200, -.030), giro=(6, -30, 0), torso=(8, -44, -3), cabeza=(2, 0, 0), **kat((.520, 1.130, .230), (.80, .20, -.56), (.50, -.30, .80)))
    g = GU(cadera=(.010, -.210, .090), giro=(10, 6, 0), torso=(12, 4, 0), pieI=PI(-.110, .360), pieD=PD(.140, -.230, 0, 26), **FIR, boca=15, viento=.8, **kat((.060, 1.090, .650), (.10, .02, 1.0), (-1, -.04, .10)))
    s = con(g, giro=(9, 26, 0), torso=(10, 42, 3), boca=6, **kat((-.300, 1.060, .420), (-.93, .06, .26), (-.26, -.10, -.95)))
    return golpe('Tajo_del_cerezo', .90, [(.10, a), (.20, g), (.29, s), (.48, con(s, boca=1, viento=0))], .20, fx=lambda t, W, pos: junta(brillo(W, pos, t, .15, k=1.2), petalos(t, .21, V(0, 1.05, .75), 10, 1.0, 1.0, .30, 1.1)))
def corte_en_cruz():
    """Dos diagonales seguidas que dejan una equis; al final se queda quieto detrás del filo."""
    b = dict(pieI=PI(-.080, .360), pieD=PD(.110, -.240, 0, 28))
    a = GU(cadera=(0, -.130, -.030), torso=(-2, -30, -3), **kat((.480, 1.400, .200), (.50, .68, -.53), (.10, .60, .78)))
    g = GU(cadera=(.010, -.200, .110), giro=(12, 10, 0), torso=(16, 8, 3), **b, **FIR, boca=13, **kat((.030, 1.080, .640), (-.30, -.02, .95), (-.60, -.78, -.18)))
    m_ = con(g, torso=(12, 24, 0), boca=6, **kat((-.180, 1.220, .480), (-.80, .42, .30), (.10, .55, -.80)))
    c = GU(cadera=(0, -.130, .030), torso=(-2, 26, 3), **b, **kat((-.140, 1.440, .420), (-.62, .74, -.10), (-.10, .10, .99)))
    h = GU(cadera=(-.010, -.210, .130), giro=(13, 0, 0), torso=(18, -6, -3), **b, **FIR, boca=17, **kat((.050, 1.080, .650), (.26, -.02, .96), (.62, -.76, -.18)))
    s = con(h, torso=(20, -26, -4), boca=6, **kat((.300, .880, .540), (.72, -.42, .55), (.50, -.45, -.74)))
    return golpe('Corte_en_cruz', 1.00, [(.09, a), (.20, g), (.27, m_), (.345, c), (.45, h), (.525, s), (.72, con(s, boca=1))], (.20, .45), fx=lambda t, W, pos: junta(brillo(W, pos, t, .15), brillo(W, pos, t, .40, k=1.4), petalos(t, .46, V(0, 1.1, .9), 6, .8, .6, .3)))
def corte_ascendente():
    """Desde el suelo hasta el cielo: se estira entero y los pies casi se despegan."""
    a = GU(cadera=(.010, -.320, -.010), giro=(18, 24, 0), torso=(26, 20, 0), cabeza=(-14, 0, 0), **kat((.040, .720, .500), (-.34, -.44, .20), (.0, .40, .90)))
    g = GU(cadera=(0, -.120, .100), giro=(2, 6, 0), torso=(0, 0, 0), cabeza=(-6, 0, 0), pieI=PI(-.080, .340), **FIR, boca=16, viento=.6, **kat((.050, 1.120, .680), (-.02, .10, .99), (.10, .99, -.10)))
    s = con(g, raiz=(0, .050, 0), cadera=(0, .010, .060), torso=(-14, -10, 0), cabeza=(-14, 0, 0), boca=8, pieD=PD(.110, -.180, 0, 40), **kat((.180, 1.560, .520), (.20, .96, .18), (.0, -.18, -.98)))
    return golpe('Corte_ascendente', .90, [(.10, a), (.20, g), (.28, s), (.46, con(s, raiz=(0, 0, 0), pieD=PD(.11, -.18, 0, 20), boca=2, viento=0))], .20, fx=lambda t, W, pos: junta(brillo(W, pos, t, .15, k=1.2), petalos(t, .20, V(0, .8, .80), 9, 1.1, .50, 1.1, 1.1)))
def hoja_de_luna():
    """Como si desenvainara: la hoja escondida atrás, medio paso, un solo corte recto y todo queda en silencio."""
    a = GU(cadera=(0, -.290, -.040), giro=(16, 34, 0), torso=(18, 38, 0), cabeza=(-4, 0, 0), parpadoD=.95, parpadoI=.95, pieI=PI(-.090, .340), pieD=PD(.120, -.260, 0, 26), **kat((-.180, .980, .400), (-.92, -.12, -.10), (-.10, .10, .99), 0), manoD=palma('D', (.330*KB, 1.010, .180), (-.6, 0, .8), (-.6, -.1, -.7), .8, 'T', polo=(1.0, .1, -.9)))
    g = GU(cadera=(0, -.240, .180), giro=(12, -8, 0), torso=(12, -22, 0), pieI=PI(-.090, .500), pieD=PD(.120, -.300, 0, 40), parpadoD=.08, parpadoI=.08, grune=(1, 1), cenoD=14, cenoI=14, boca=18, viento=1.0, **kat((.380, 1.180, .720), (.34, .04, .94), (.94, -.04, -.34), 0), manoD=palma('D', (.560*KB, 1.080, -.120), (.55, -.1, -.8), (.2, -.9, 0), .3, 'T', polo=(1.0, 0, -.6)))
    s = con(g, torso=(9, -42, 0), boca=5, **kat((.680, 1.240, .380), (.96, .10, .10), (.10, -.10, -.98), 0))
    return golpe('Hoja_de_luna', 1.10, [(.11, a), (.20, g), (.27, s), (.62, con(s, boca=0, parpadoD=.6, parpadoI=.6, viento=.1))], .20, fx=lambda t, W, pos: junta(brillo(W, pos, t, .16, k=1.8, d=.26), petalos(t, .24, V(0, 1.0, .7), 7, 1.1, .8, .25, 1.0, hacia=(0, 0, .8))))
TORM = tuple(round(.20 + .375*i, 3) for i in range(8)); CLAC = 3.30; T_TOR = 4.10
def tormenta_de_cerezos():
    """La definitiva: tres segundos de cortes sin dejar de girar, en medio de los pétalos. Después se para de espaldas al ruido, guarda la hoja despacio y… ¡clac!"""
    H_ = dict(**FIR, viento=1.0, tela=(.5, 84)); up = dict(pieD=pie(.080, .050, .050, 16, 14, 20, 0, .6), pieI=pie(-.080, .070, -.030, 16, -14, 24, 0, .6))
    A = [dict(cadera=(0, -.190, .060), giro=(8, 0, 0), torso=(10, 0, 0), **kat((.060, 1.100, .660), (-.20, .02, .98), (-.80, -.55, -.10))),
         dict(cadera=(0, -.110, .030), giro=(2, 0, 0), torso=(-2, -20, 0), **kat((.480, 1.350, .400), (.80, .48, .30), (.40, -.10, -.90))),
         dict(raiz=(0, .150, 0), cadera=(0, -.030, 0), giro=(0, 0, 0), torso=(-4, 20, 0), **up, **kat((-.120, 1.260, .600), (-.92, .16, .34), (-.34, -.10, -.93))),
         dict(cadera=(0, -.310, .030), giro=(16, 0, 0), torso=(22, 0, 0), cabeza=(-8, 0, 0), **kat((.050, .860, .660), (.30, -.34, .90), (.90, -.10, -.40)))]
    K = []
    for i, t in enumerate(TORM): p = GU(**{**H_, 'boca': 6 + 5*(i % 3)}, **A[i % 4]); K += [(t, p), (t + .11, con(p, boca=2))]
    z = pega(con(GU(cadera=(0, -.110, 0), giro=(4, 16, 0), torso=(6, 14, 0), cabeza=(8, -8, 0), parpadoD=.92, parpadoI=.92, viento=.2), **EN_VAINA(.34))); z1 = pega(con(z, **EN_VAINA(.05))); z2 = pega(con(z, **EN_VAINA(0.0), cadera=(0, -.150, 0), torso=(10, 14, 0), cabeza=(12, -8, 0))); z3 = pega(con(z, **EN_VAINA(0.0), cadera=(0, -.10, 0), cabeza=(-3, -6, 0), parpadoD=.12, parpadoI=.12, sonrie=(.4, .4)))
    def suma(p, t):
        for j in range(4): u = min(1, max(0, (t - (.24 + .75*j))/.50)); p['raiz_g'][1] += -360*suave(u) if u < 1 else 0
    return golpe('Tormenta_de_cerezos', T_TOR, [(.09, GU(cadera=(0, -.25, 0), giro=(10, -24, 0), torso=(14, -26, 0), **kat((.500, 1.130, .230), (.80, .20, -.56), (.50, -.30, .80))))] + K + [(3.02, z), (3.22, z1), (CLAC, z2), (3.42, z2), (3.60, z3), (3.86, z3)], TORM + (CLAC,), suma=suma, fx=lambda t, W, pos: junta(remolino(t, .15, 3.25, vueltas=1.5), brillo(W, pos, t, CLAC - .02, x=.02, k=2.0, d=.3), *[brillo(W, pos, t, x - .05) for x in TORM if abs(t - x) < .2]))

# ------------------------------------------------------------------------------ Guardia
def guardia_de_acero():
    """La katana de lado delante de la cara, la otra palma en el lomo: por aquí no pasa nada."""
    b = dict(manoD=palma('D', (.330*KB, 1.330, .690), (.10, .70, .70), (-.05, -.10, .99), .10, 'R', polo=(1.0, -.7, -.3)))
    a = GU(cadera=(0, -.200, .010), torso=(10, 0, 0), **kat((.300, 1.180, .520), (-.90, .30, .30), (.1, .3, .95), 0), manoD=palma('D', (.420*KB, 1.180, .480), (.10, .70, .70), (-.05, -.10, .99), .2, 'R', polo=(1.0, -.7, -.3)))
    g = GU(cadera=(0, -.230, .030), giro=(6, 10, 0), torso=(8, 2, 0), cabeza=(3, 0, 0), parpadoD=.20, parpadoI=.20, cenoD=14, cenoI=14, grune=(.6, .6), pieI=PI(-.130, .280), pieD=PD(.160, -.220, 0, 16), **kat((.340, 1.350, .640), (-1.0, .02, .06), (.02, .30, .95), 0), **b)
    return golpe('Guardia_de_acero', .95, [(.07, a), (.15, g), (.22, con(g, cadera=(0, -.250, .02))), (.64, g)], .02, de='aro', suma=tiembla(.18, .60, .5), fx=lambda t, W, pos: brillo(W, pos, t, .14, k=1.6, d=.3))
def kiai():
    """Toma aire por la nariz, planta el pie y grita con todo el cuerpo."""
    a = GU(cadera=(0, -.150, -.030), giro=(0, 4, 0), torso=(-6, 0, 0), cabeza=(4, 0, 0), parpadoD=.9, parpadoI=.9, respira=2.0, pieI=pie(-.120, .160, .220, 0, -14), **kat((.140, 1.040, .400), (.10, .94, .30), (0, -.30, .95)))
    g = GU(cadera=(0, -.270, .050), giro=(12, 4, 0), torso=(16, 0, 0), cabeza=(-14, 0, 0), parpadoD=-.05, parpadoI=-.05, pupila=.002, cenoD=17, cenoI=17, grune=(1, 1), boca=40, lengua=(.2, -.2), eriza=.8, viento=1.4, tela=(.3, 88), colaF=(.9, 0, 0, 0), orejaD=(-10, 18, -14), orejaI=(-10, 18, -14), pieI=pie(-.160, 0, .200, 0, -24), pieD=pie(.170, 0, -.140, 0, 34), **kat((.380, .960, .420), (.66, .62, .40), (.30, -.70, .64), 0), manoD=puño('D', alc('D', (.480, .960, .440)), (-.20, .90, .30), (-.4, -.2, .9), polo=(1.0, -.2, -.5)))
    return golpe('Kiai', 1.10, [(.11, a), (.20, g), (.62, con(g, boca=36)), (.78, con(g, boca=8, viento=.3))], .20, de='boca', suma=tiembla(.20, .68, 1.6, 15), fx=lambda t, W, pos: polvo(t, .20, V(0, .05, .05), 7, .9, .46, base=0, abre=.8))
def contragolpe():
    """Desvía con el lomo hacia un lado y en el mismo gesto entra a fondo."""
    a = GU(cadera=(.030, -.180, -.090), giro=(4, 26, 0), torso=(2, 24, 6), cabeza=(2, 0, 0), **kat((-.100, 1.200, .640), (-.42, .72, .56), (.90, .20, .30))); m_ = GU(cadera=(.012, -.225, .080), giro=(10, 12, 0), torso=(10, 4, 3), cenoD=10, cenoI=10, **kat((-.010, 1.120, .720), (-.22, .30, .93), (.62, -.55, .20)))
    g = GU(cadera=(0, -.250, .190), giro=(14, 2, 0), torso=(16, -12, 0), pieI=PI(-.080, .520), pieD=PD(.110, -.310, 0, 42), grune=(1, 1), cenoD=15, cenoI=15, parpadoD=.18, parpadoI=.18, boca=18, viento=.8, **kat((.080, 1.120, .760), (-.03, .04, 1.0), (.30, -.95, .02)))
    return golpe('Contragolpe', .85, [(.09, a), (.145, m_), (.20, g), (.27, con(g, cadera=(0, -.250, .210))), (.46, con(g, boca=2, viento=0))], .20, fx=lambda t, W, pos: junta(brillo(W, pos, t, .06, x=.4, k=1.4, d=.12), brillo(W, pos, t, .18, k=1.6)))
def postura_de_la_grulla():
    """En un pie, los brazos como alas y la hoja en alto. No se le mueve ni un bigote."""
    a = GU(cadera=(0, -.200, 0), torso=(12, 0, 0), manoD=palma('D', (.300*KB, .980, .500), (.4, -.2, .9), (0, -1, 0), .2), **kat((.300, .960, .460), (.40, -.10, .90), (.1, -.9, -.1), 0))
    g = GU(cadera=(.075, .010, 0), giro=(0, 0, -3), torso=(-3, 0, 2), cabeza=(-3, 0, 0), parpadoD=.45, parpadoI=.45, grune=(0, 0), sonrie=(.2, .2), cenoD=4, cenoI=4, pieD=pie(-.090, 0, -.020, 0, 12), pieI=pie(.040, .430, .190, 0, -6, 46, 0, .9), colaF=(.9, 0, 0, 0), manoD=palma('D', (.800*KB, 1.500, .040), (.92, .32, .10), (.1, -.95, .2), .12, 'T', polo=(1.0, -.2, -.4), pulgar=.3), **kat((.720, 1.560, .080), (.10, .97, -.20), (.30, .10, .95), 0, w='T', polo=(1.0, -.2, -.4)))
    def suma(p, t): k = tramo(t, .32, 1.10, .12, .16); w = math.sin(TAU*(t - .32)/.78); mas(p, manoD=mm(.02*k*w, -.10*k*w, 0), manoI=mm(-.02*k*w, -.08*k*w, 0), torso=(0, 0, 1.0*k*w))
    return golpe('Postura_de_la_grulla', 1.50, [(.10, a), (.30, g), (1.12, g), (1.28, con(g, cadera=(.03, -.08, 0), pieI=pie(-.02, .15, .24, 0, -6, 20, 0, .4)))], .02, de='aura', suma=suma, fx=lambda t, W, pos: petalos(t, .24, V(0, 1.7, .1), 5, 1.2, .9, .2, .9))
def voluntad_inquebrantable():
    """Clava la katana delante, apoya las dos manos y levanta la cabeza: de aquí no se cae."""
    q = lambda y, z=.62: dict(sue=(1, 0, y, z, 0, -1, .0, 0, 0, 1), dosm=(0, U2, 0, 0, 1), vai=0.0, manoI=puño('I', (-.012, y, z), (0, -1, 0), (.40, 0, .92), 'R', polo=(1.0, -.45, -.35)), manoD=puño('D', (.012, y + .150, z), (0, -1, 0), (-.40, 0, .92), 'R', polo=(1.0, -.45, -.35)))
    a = GU(cadera=(0, -.060, 0), torso=(-6, 0, 0), cabeza=(6, 0, 0), parpadoD=.9, parpadoI=.9, **q(1.36)); Y0 = T.LARGO() + T.GUARDA - .16
    g = GU(cadera=(0, -.260, .010), giro=(8, 0, 0), torso=(18, 0, 0), cabeza=(8, 0, 0), parpadoD=.95, parpadoI=.95, grune=(.8, .8), pieI=pie(-.130, 0, .110, 0, -24), pieD=pie(.130, 0, .030, 0, 24), viento=.5, **q(Y0)); h = con(g, cadera=(0, -.090, 0), giro=(0, 0, 0), torso=(-6, 0, 0), cabeza=(-12, 0, 0), parpadoD=.02, parpadoI=.02, pupila=.002, grune=(1, 1), boca=26, eriza=.7, viento=1.6, tela=(.3, 88), colaF=(.9, 0, 0, 0))
    return golpe('Voluntad_inquebrantable', 1.60, [(.10, a), (.20, g), (.34, g), (.52, h), (1.10, h), (1.30, con(h, boca=2, viento=.3))], .20, de='suelo', suma=tiembla(.50, 1.08, 1.1), fx=lambda t, W, pos: junta(polvo(t, .20, V(0, .05, .62), 6, .8, .40, base=0, abre=.5), brillo(W, pos, t, .46, x=.1, k=1.8, d=.4)))

# ------------------------------------------------------------------------------ Ki
def paso_fugaz():
    """Se agacha con la mano en el mango, un parpadeo y ya está adelante, con la hoja a medio sacar."""
    a = pega(con(GU(cadera=(0, -.310, -.060), giro=(22, 14, 0), torso=(22, 12, 0), cabeza=(-16, 0, 0), pieI=PI(-.080, .300), pieD=PD(.120, -.330, 0, 44), viento=.4), **EN_VAINA()))
    g = pega(con(a, raiz=(0, .060, 0), cadera=(0, -.200, .120), giro=(38, 10, 0), torso=(20, 10, 0), cabeza=(-22, 0, 0), pieI=pie(-.070, .200, .420, -10, -6, 0, 0, .3), pieD=pie(.080, .240, -.460, 50, 10, 0, 0, .3), viento=2.4, tela=(.25, 50), grune=(.8, .8), boca=6, colaF=(0, 0, 0, 1), **EN_VAINA(.10)))
    h = pega(con(a, cadera=(0, -.340, .060), giro=(14, 10, 0), torso=(20, 10, 0), cabeza=(-12, 0, 0), pieI=PI(-.090, .420), pieD=PD(.120, -.260, 0, 30), viento=.6, **EN_VAINA(.13)))
    return golpe('Paso_fugaz', .75, [(.045, a), (.13, g), (.26, g), (.35, h), (.48, con(h, viento=0)), (.60, GU(cadera=(0, -.200, .030), giro=(8, 4, 0), torso=(8, -2, 0), manoD=palma('D', alc('D', (.480, 1.000, .300)), (.3, .2, .9), (0, -.9, .2), .3, 'T'), **kat((.200, 1.100, .660), (-.80, .12, .58), (.55, -.20, .78), 0)))], .02, de='pies', fx=lambda t, W, pos: junta(petalos(t, .05, V(0, .9, -.2), 10, .8, .6, .25, 1.1, hacia=(0, 0, -1.1)), polvo(t, .33, V(0, .05, .25), 5, .7, .40, base=0, abre=.6)))
def onda_de_filo():
    """Junta el ki con la hoja al costado, brilla, y lo suelta de un tajo de abajo arriba. Pega a los 0,45."""
    a = GU(cadera=(-.030, -.290, -.050), giro=(12, -26, 0), torso=(14, -34, 0), cabeza=(0, 0, 0), parpadoD=.5, parpadoI=.5, **kat((.420, .860, .120), (.36, -.20, -.90), (.20, -.96, .10)))
    g = GU(cadera=(0, -.190, .150), giro=(8, 6, 0), torso=(8, 6, 0), pieI=PI(-.080, .440), pieD=PD(.110, -.280, 0, 34), **FIR, boca=18, viento=1.1, **kat((.030, 1.120, .720), (-.06, .16, .98), (-.30, .94, -.16)))
    s = con(g, torso=(-2, 26, 3), boca=6, **kat((-.180, 1.330, .600), (-.66, .72, .20), (-.30, -.10, -.94))); v = GU(cadera=(0, -.160, .060), torso=(6, 12, 0), **kat((-.070, 1.060, .640), (-.34, .52, .78), (.10, -.80, .58)))
    return golpe('Onda_de_filo', 1.05, [(.13, a), (.33, con(a, cadera=(-.03, -.31, -.06), torso=(15, -38, 0))), (.45, g), (.53, s), (.70, con(s, boca=1, viento=0)), (.84, v)], .45, suma=tiembla(.14, .36, .7), fx=lambda t, W, pos: junta(brillo(W, pos, t, .12, k=1.3, d=.28), petalos(t, .45, V(0, 1.1, .9), 7, .9, .5, .3, 1.0, hacia=(0, 0, 1.0))))
def filo_de_viento():
    """Un latigazo con una sola mano y el cuerpo de costado: el viento sale de la punta."""
    a = GU(cadera=(.020, -.180, -.030), giro=(6, 34, 0), torso=(6, 40, 4), manoD=palma('D', (.420*KB, 1.050, .420), (.1, .5, .85), (0, -.7, .7), .3, 'T'), **kat((-.200, 1.300, .440), (-.86, .30, -.10), (-.05, .20, -.98), 0))
    g = GU(cadera=(0, -.180, .120), giro=(6, -10, 0), torso=(6, -22, -3), pieI=PI(-.080, .400), **FIR, boca=13, viento=.8, manoD=palma('D', (.620*KB, 1.100, -.100), (.5, 0, -.8), (.2, -.9, 0), .3, 'T', polo=(1.0, 0, -.6)), **kat((.400, 1.220, .720), (.26, .06, .96), (.95, -.10, -.26), 0))
    s = con(g, torso=(5, -40, -4), boca=5, **kat((.700, 1.300, .340), (.94, .24, -.05), (.0, -.10, -.98), 0))
    return golpe('Filo_de_viento', .80, [(.10, a), (.20, g), (.27, s), (.44, con(s, boca=1, viento=0))], .20, fx=lambda t, W, pos: junta(brillo(W, pos, t, .15, k=1.2), petalos(t, .20, V(-.2, 1.2, .9), 5, .8, .4, .2, .9, hacia=(0, 0, .9))))
MILF = tuple(round(.20 + .25*i, 2) for i in range(5))
def mil_filos():
    """Casi no se mueve: cinco golpes de muñeca, cada uno más corto que el otro, y lejos caen los cortes."""
    b = dict(cadera=(0, -.200, .040), giro=(6, 8, 0), pieI=PI(-.090, .330), pieD=PD(.120, -.230, 0, 22), parpadoD=.55, parpadoI=.55, cenoD=12, cenoI=12, viento=.7)
    A = [kat((.120, 1.240, .640), (-.62, .34, .70), (-.60, -.78, -.15)), kat((.060, 1.140, .660), (.60, .30, .74), (.72, -.60, -.35)), kat((.060, 1.040, .660), (-.70, -.08, .70), (-.68, .10, -.70)), kat((.080, 1.260, .640), (.56, .56, .60), (.62, .10, -.76)), kat((.040, .960, .700), (0, -.28, .96), (0, -.96, -.28))]
    K = []
    for i, t in enumerate(MILF): p = GU(**b, torso=(6 + 2*i, (16, -16, 18, -14, 0)[i], 0), grune=(.5, .5), boca=(4, 7, 5, 8, 16)[i], **A[i]); K += [(t, p), (t + .10, con(p, boca=2))]
    return golpe('Mil_filos', 1.75, [(.08, GU(**{**b, 'cadera': (0, -.23, 0)}, torso=(6, -18, 0), **kat((.340, 1.360, .420), (.46, .82, .10), (-.1, -.1, .98))))] + K + [(1.42, con(p, boca=0, parpadoD=.9, parpadoI=.9, viento=.1))], MILF, fx=lambda t, W, pos: junta(*[brillo(W, pos, t, x - .05, k=1.1) for x in MILF if abs(t - x) < .2], petalos(t, .3, V(0, 1.2, .8), 6, 1.3, .8, .3, .9)))
def duelo_de_honor():
    """Saluda con una reverencia corta y apunta con la hoja al que eligió."""
    r = GU(cadera=(0, -.040, -.030), giro=(16, 0, 0), torso=(22, 0, 0), cabeza=(24, 0, 0), grune=(0, 0), cenoD=2, cenoI=2, parpadoD=.95, parpadoI=.95, pieI=pie(-.050, 0, .030, 0, -20), pieD=pie(.050, 0, -.010, 0, 20), manoD=palma('D', (.300*KB, .780, .420), (0, -.85, .5), (0, -.5, -.85), .05, 'R'), **kat((.420, .800, .240), (.20, -.52, .83), (.1, -.8, -.55), 0))
    a = GU(cadera=(0, -.090, 0), giro=(0, 20, 0), torso=(-3, 14, 0), cabeza=(-2, 0, 0), parpadoD=.3, parpadoI=.3, manoD=puño('D', alc('D', (.460, 1.000, .180)), (-.2, .3, -.9), (-.6, -.7, .1), 'T', polo=(1.0, .1, -.8)), **kat((.420, 1.440, .420), (.30, .88, .36), (.0, -.36, .92), 0))
    g = con(a, cadera=(0, -.150, .060), giro=(4, 10, 0), torso=(4, -10, 0), cabeza=(0, 0, 0), grune=(.4, .8), sonrie=(0, .4), boca=9, pieI=PI(-.090, .330), viento=.6, **kat((.280, 1.340, .800), (-.05, .06, 1.0), (-.05, -.99, .06), 0))
    return golpe('Duelo_de_honor', 1.50, [(.20, r), (.42, r), (.62, a), (.76, g), (.84, con(g, cadera=(0, -.16, .08))), (1.18, con(g, boca=0))], .20, de='duelo', fx=lambda t, W, pos: brillo(W, pos, t, .76, k=1.9, d=.35))

# ------------------------------------------------------------------------------ cuando le pegan
T_IMP, T_IMF = .42, .72
def _impacto(): g = GU(cadera=(0, -.190, -.090), giro=(-6, 12, 0), torso=(-12, 4, 6), cabeza=(-15, 16, 12), parpadoD=.80, parpadoI=.60, cenoD=6, cenoI=6, grune=(1, .5), boca=12, orejaD=(-22, 14, 0), orejaI=(-22, 14, 0), pieD=pie(.110, 0, -.290, 10, 48), **kat((.120, 1.060, .420), (.10, .74, .66), (0, -.66, .74))); return claves([(0, G0()), (.055, g), (.13, con(g, cabeza=(-9, 12, 8), torso=(-7, 0, 4))), (T_IMP, G0())])
def _impacto_fuerte():
    """De los que duelen: se dobla entero, se apoya en la katana y sacude la cabeza."""
    g = GU(cadera=(0, -.220, -.150), giro=(12, 6, 0), torso=(26, 6, 0), cabeza=(-6, 10, 10), parpadoD=-.08, parpadoI=.05, cenoD=-8, cenoI=-8, cejaD=.2, cejaI=.2, grune=(.6, .6), boca=26, lengua=(.5, .2), orejaD=(-26, 16, 0), orejaI=(-26, 16, 0), pieI=pie(-.050, .040, .160, 0, -10), pieD=pie(.110, 0, -.300, 10, 48), eriza=.8, manoD=puño('D', (.080, .980, .400), (-.90, .10, .40), (-.3, 0, .95), 'T', polo=(1.0, -.3, -.3)), **kat((.640, 1.020, .240), (.62, .20, .75), (.1, -.8, .2), 0))
    b = con(g, cadera=(0, -.180, -.110), torso=(6, -6, 0), cabeza=(8, 0, 0), parpadoD=1, parpadoI=1, grune=(1, 1), boca=0, lengua=(0, 0), pieI=PI(-.070, .190, 0, -10), cenoD=11, cenoI=11, cejaD=0, cejaI=0, eriza=.2)
    def suma(p, t): k = tramo(t, .30, .58, .05, .08); p['cabeza'][1] += 20*k*math.sin(TAU*(t - .30)*7.2); p['cabeza'][2] += 6*k*math.sin(TAU*(t - .30)*7.2 + 1)
    return claves([(0, G0()), (.075, g), (.17, con(g, torso=(20, 4, 0), cadera=(0, -.18, -.17))), (.34, b), (.56, b), (T_IMF, G0())], suma=suma)
T_ATU = 1.60
def p_aturdido(t):
    """Mareado: las rodillas flojas, la katana dibujando circulitos en el aire y las estrellas encima."""
    T_ = T_ATU; a = TAU*t/T_; s, c = math.sin(a), math.cos(a); p = GU(cadera=(0, -.150, 0), giro=(4, 6, 0), torso=(12, 0, 0), cabeza=(10, 0, 0), parpadoD=.44, parpadoI=.20, cenoD=-6, cenoI=-12, grune=(0, 0), sonrie=(-.3, .3), boca=11, lengua=(.9, .6), orejaD=(8, 30, 0), orejaI=(6, 20, 0), pieI=pie(-.100, 0, .100, 0, -20), pieD=pie(.100, 0, -.090, 0, 24), colaF=(0, .7, 0, 0), cola=(0, 0, 0), manoD=palma('D', (.640*KB, .900, .200), (.6, -.6, .5), (0, -.7, -.7), .35, 'T'), **kat((.600, .880, .240), (.45 + .14*s, -.42 + .10*c, .78), (.1, -.9, -.4), 0, w='T'))
    mas(p, cadera=(.055*s, .012*c, .020*c), giro=(2*c, 6*s, 4*s), torso=(3*c, 5*s, -7*math.sin(a - .4)), cabeza=(6*math.cos(a - .6), 10*math.sin(a - .5), 11*math.sin(a - .7)), mirada=(11*math.cos(2*a), 8*math.sin(2*a)), manoI=mm(.05*math.sin(a - .8), .02*c, .04*c), manoD=mm(.05*math.sin(a - .6), -.02*c, .04*s)); return p
def fx_aturdido(t, W, pos): c = en_cab(W, pos, 0, .62, -.02); return {f'Estrella{i}': (c + V(.52*math.cos(g), .045*math.sin(3*g), .52*math.sin(g)), ry(-g*2) @ rx(.2), .95 + .15*math.sin(2*g)) for i in range(5) for g in (TAU*(t/T_ATU + i/5),)}
T_CAE, T_CAI, T_LEV = 1.05, 3.2, 1.10
PISO = (1, -1.060, .050, .300, -.35, .015, -.94, 0, 0, 0); PISO = (*PISO[:7], -.94, 0, .35)                              # acostada sobre su cara plana, al lado derecho
TUM = [-.470, 14]
def _TUMBADO(**k): return con(**{**dict(raiz=(0, 0, 0), raiz_g=(0, 0, 0), cadera=(0, TUM[0], -.050), giro=(-80, 0, TUM[1]), torso=(8, -14, -4), cabeza=(-66, 14, 0), parpadoD=1, parpadoI=1, sonrie=(-.4, .2), boca=14, lengua=(1.0, 1.0), pieD=pie(.130, .020, .600, 0, 30, -84), pieI=pie(-.150, .040, .560, 0, -34, -78), manoI=palma('I', (-.820, .080, -.420), (-.92, 0, -.35), (0, 1, 0), .30, polo=(.6, 1, 0)), manoD=palma('D', (.700, .080, -.640), (.70, 0, -.70), (0, 1, 0), .35, polo=(.6, 1, 0)), sue=PISO, vai=0.0, dosm=(0, U2, 0, 0, 1), orejaD=(0, 26, 0), orejaI=(0, 26, 0), colaF=(0, 1, 0, 0), tela=(.2, 88)), **k})
def _cae():
    """Le fallan las piernas, la katana se le escapa de las manos y cae de espaldas."""
    a = GU(cadera=(0, -.210, -.110), giro=(-10, 6, 0), torso=(-20, 6, 8), cabeza=(-22, 12, 14), parpadoD=-.05, parpadoI=-.05, cenoD=-10, cenoI=-10, cejaD=.2, cejaI=.2, boca=24, grune=(.4, .4), manoD=palma('D', (.720*KB, 1.360, .240), (.7, .5, .4), (0, -.6, .8), .2), **kat((.740, 1.300, .240), (.50, .70, .50), (.1, -.6, .75), 0))
    b = con(_TUMBADO(), cadera=(0, -.380, -.160), giro=(-44, 0, -6), torso=(8, 0, -4), cabeza=(-14, -6, -6), parpadoD=.30, parpadoI=.30, cenoD=-14, cenoI=-14, boca=18, lengua=(.2, 0), pieD=pie(.110, 0, .300, 0, 26, -10), pieI=pie(-.110, 0, .380, 0, -26, -20), manoI=palma('I', (-.840, .760, .200), (-.9, .2, .3), (0, -1, 0), .1), manoD=palma('D', (.840, .740, .060), (.9, .2, .3), (0, -1, 0), .2), sue=(1, -1.080, 1.060, .360, -.35, .75, -.55, -.9, 0, .4)); b2 = con(b, cadera=(0, -.430, -.120), giro=(-62, 0, 4), sue=(1, -1.090, .420, .330, -.35, .30, -.88, -.94, .1, .35)); d = _TUMBADO(); r = con(d, cadera=(0, -.500, -.050), giro=(-76, 0, 6), cabeza=(-52, 14, 0), pieD=pie(.130, .110, .580, 0, 30, -66), pieI=pie(-.150, .140, .540, 0, -34, -60), sue=(1, -1.060, .120, .310, -.35, .10, -.93, -.94, 0, .35))
    return claves([(0, G0()), (.10, a), (.26, con(a, cadera=(-.04, -.300, -.120), torso=(-14, 0, -4), cabeza=(-6, -6, -8), boca=12)), (.40, b), (.50, b2), (.58, con(d, cabeza=(-72, 14, 0))), (.70, r), (.84, d), (T_CAE, d)])
def fx_cae(t, W, pos): return junta(polvo(t, .56, V(.30, .05, -.60), 4, .9, .5, base=0, abre=.6), polvo(t, .56, V(-.70, .05, .10), 4, .9, .5, base=4, abre=.6), petalos(t, .60, V(0, 1.5, .1), 3, .45, .6, .1, .9))
def p_caido(t): T_ = T_CAI; b = aire(t, T_/2); p = _TUMBADO(); mas(p, respira=1.6*b, torso=(-1.2*b, 0, 0), cola=(0, -3*seno(t, T_), 0)); return p
def fx_caido(t, W, pos): c = en_cab(W, pos, 0, .10, .40) + V(0, .34, .10); return {f'Estrella{i}': (c + V(.34*math.cos(g), .035*math.sin(3*g), .34*math.sin(g)), ry(-g*2), .80 + .12*math.sin(2*g)) for i in range(4) for g in (TAU*(t/T_CAI + i/4),)}
def _levanta():
    """Se sienta, busca la katana a tientas, se apoya en ella para pararse y la guarda."""
    d = _TUMBADO(); a = con(d, cadera=(0, -.540, -.060), giro=(-30, 0, 0), torso=(22, 0, 0), cabeza=(8, 10, 0), parpadoD=.50, parpadoI=.60, boca=4, lengua=(0, 0), sonrie=(-.3, -.3), manoI=palma('I', (-.900, .130, .240), (-.5, -.3, .7), (0, -1, 0), .5, polo=(1.0, -.1, -.3)), manoD=palma('D', (.880, .160, .080), (.5, -.3, .7), (0, -1, 0), .3, polo=(1.0, -.1, -.3)), pieD=pie(.110, 0, .180, 0, 26), pieI=pie(-.110, 0, .420, 0, -26, -30))
    b = con(P0(), cadera=(0, -.340, 0), giro=(18, 0, 0), torso=(20, 0, 0), cabeza=(4, 0, 0), parpadoD=1, parpadoI=1, pieD=pie(.090, 0, -.060, 0, 24), pieI=pie(-.090, 0, .220, 0, -24), manoD=palma('D', (.400*KB, .600, .400), (.2, -.6, .8), (0, -.8, -.5), .2), **kat((.640, .720, .260), (.50, -.30, .80), (.1, -.9, -.2), 0)); c = pega(con(P0(), cadera=(0, -.060, 0), torso=(5, 9, 0), parpadoD=1, parpadoI=1, **EN_VAINA(.34)))
    def suma(p, t): k = tramo(t, .50, .74, .07, .10); p['cabeza'][1] += 22*k*math.sin(TAU*(t - .50)*6.2); p['cabeza'][2] += 7*k*math.sin(TAU*(t - .50)*6.2 + 1)
    return claves([(0, d), (.24, a), (.44, b), (.72, c), (.86, P0()), (T_LEV, P0())], suma=suma)
T_HER = 2.2
def p_herido(t):
    """Con poca vida: encorvado, la katana baja y la izquierda apretando las costillas. Pero de pie."""
    T_ = T_HER; b = aire(t, T_/2); s = seno(t, T_); p = con(cadera=(-.010, -.180, -.020), giro=(12, 6, 0), torso=(21, 4, -3), cabeza=(6, 0, -5), parpadoD=.34, parpadoI=.42, cenoD=6, cenoI=2, sonrie=(-.5, -.6), boca=9, lengua=(.35, .25), orejaD=(12, 26, 0), orejaI=(12, 26, 0), pieD=pie(.090, 0, -.120, 0, 24), pieI=pie(-.090, 0, .090, 0, -20), colaF=(0, .85, 0, 0), manoD=puño('D', (.100, .985, .400), (-.90, -.05, .42), (0, .1, .95), 'T', polo=(1.0, -.3, -.4)), **kat((.600, .830, .260), (.34, -.46, .82), (.1, -.86, -.5), 0, w='T'))
    mas(p, cadera=(0, -.022*b, 0), torso=(-5.5*b, 0, .8*s), cabeza=(-4*b, 1.5*s, 1.2*s), boca=5*b, respira=2.6*b, cola=(0, 4*s, 0), manoI=mm(-.01*s, .02*b, .015*s), parpadoD=.6*parpadeo(t, 1.7), parpadoI=.6*parpadeo(t, 1.7)); return p
T_VIC = 2.0
def _victoria():
    """Subió de nivel: la levanta al cielo, da una vuelta de muñeca y la guarda con una sonrisa enorme."""
    a = pega(con(P0(), cadera=(0, -.220, 0), giro=(10, 10, 0), torso=(16, 8, 0), cabeza=(6, 0, 0), sonrie=(1, 1), parpadoD=.5, parpadoI=.5, **EN_VAINA(.03)))
    m_ = con(P0(), cadera=(0, -.100, 0), torso=(0, -10, 0), manoD=palma('D', (.560*KB, 1.050, .300), (.5, .5, .7), (0, -.7, .7), .3), **kat((.500, 1.180, .520), (.50, .20, .84), (.8, -.2, -.3), 0, w='T'))
    g = con(P0(), raiz=(0, .110, 0), cadera=(0, .040, 0), giro=(-4, 0, 0), torso=(-9, 0, 0), cabeza=(-14, 0, 0), boca=30, sonrie=(1, 1), feliz=1.0, pieD=pie(.090, .040, -.060, 0, 24, 40), pieI=pie(-.090, .080, .060, 0, -24, 30), colaF=(1, 0, 0, 0), manoD=puño('D', alc('D', (.560, 1.620, .260)), (-.2, .4, -.9), (.2, .95, .1), 'T', polo=(1.0, -.2, -.2)), **kat((.620, 1.700, .220), (.16, .98, .06), (0, -.06, .99), 0, w='T', polo=(1.0, -.2, -.2)))
    h = con(g, raiz=(0, 0, 0), cadera=(0, -.050, 0), pieD=pie(.100, 0, -.060, 0, 24), pieI=pie(-.100, 0, .070, 0, -24), boca=22); z = pega(con(P0(), sonrie=(1, 1), cabeza=(6, 0, 5), torso=(5, 9, 0), **EN_VAINA(.34)))
    def suma(p, t): k = tramo(t, .46, 1.10, .08, .10); mas(p, cabeza=(0, 0, 6*k*math.sin(TAU*(t - .46)*2.6)), cadera=(0, .02*k*math.sin(TAU*t*5), 0)); u = (t - 1.04)/.34; p['gir'][0] += -360*suave(u) if 0 < u < 1 else 0
    return claves([(0, P0()), (.16, a), (.27, m_), (.38, g), (.54, h), (1.06, h), (1.36, con(h, torso=(-2, 0, 0), **kat((.620, 1.300, .420), (.60, .30, .74), (.5, -.6, .2), 0, w='T'))), (1.58, z), (1.72, con(P0(), sonrie=(1, 1), cadera=(0, -.08, 0), feliz=1.0)), (T_VIC, P0())], suma=suma)
def fx_victoria(t, W, pos):
    d = petalos(t, .40, V(0, 2.5, .1), 10, 1.5, 1.2, .35, 1.2); az = random.Random(9)
    for i in range(6):
        g, r = TAU*i/6 + .3, az.uniform(.75, 1.05); u = (t - .40 - .03*i)/1.05
        if 0 < u < 1: q = 1 - (1 - min(1, u*2.2))**2; d[f'Estrella{i}'] = (V(math.cos(g)*r*q, 1.55 + .75*q + .35*math.sin(g) - .55*u*u, math.sin(g)*r*q), ry(3*u + g), 1.5*nace(u, .12, .35))
    return d

HABILIDADES = (tajo_del_cerezo, corte_en_cruz, corte_ascendente, hoja_de_luna, tormenta_de_cerezos, guardia_de_acero, kiai, contragolpe, postura_de_la_grulla, voluntad_inquebrantable, paso_fugaz, onda_de_filo, filo_de_viento, mil_filos, duelo_de_honor)
for _n in ('Ataque1', 'Ataque2', 'Ataque3'): SALE[_n] = ((G1,), 'hoja')
def clips():
    GG, KK, II = ('G', 'G'), ('K', 'K'), ('I', 'I')
    return [('Ataque1', TG, _ataque1(), fx_ataque1, 60, GG), ('Ataque2', TG, _ataque2(), fx_ataque2, 60, GG), ('Ataque3', TG, _ataque3(), fx_ataque3, 60, GG), ('Zarpazo1', TG, _zarpazos('ID'), None, 60, KK), ('Zarpazo2', TG, _zarpazos('DI'), None, 60, KK)] + [f() for f in HABILIDADES] + [
            ('Impacto', T_IMP, _impacto(), None, 60, GG), ('Impacto_fuerte', T_IMF, _impacto_fuerte(), None, 60, GG), ('Aturdido_loop', T_ATU, p_aturdido, fx_aturdido, 30, '-'), ('Cae', T_CAE, _cae(), fx_cae, 60, ('G', '-')), ('Caido_loop', T_CAI, p_caido, fx_caido, 30, '-'), ('Levanta', T_LEV, _levanta(), None, 30, ('-', 'I')), ('Herido_loop', T_HER, p_herido, None, 30, '-'), ('Victoria', T_VIC, _victoria(), fx_victoria, 30, II)]
