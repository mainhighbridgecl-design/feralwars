"""Cómo se mueve el Siamés monje, él y ella: el muay boran de los templos viejos. Guardia alta, codos, rodillas, saltos de Hanuman y trompazos de elefante; y habla, habla todo el día.

    import siames_clips as K; K.animar(m, G, escala)          G: siames_vivo

El esqueleto y lo que no cambia salen del gato negro (negro_*.py) y las ayudas de sus manos, de monje_clips.py; la guardia, el reposo, los golpes, las habilidades y los gestos son suyos.
Los segundos son los del juego: el golpe normal entra a los 0,145 (la derecha, I) y a los 0,496 (la izquierda, D); las habilidades a los 0,20, la patada a los 0,45 y la explosión a los 0,60.
"""
import monje_clips as MK
from monje_clips import *
import siames_vivo as SV, negro_vivo as NV, esfinge2_ropa as R2
C, P, GE, NH = MK.C, MK.P, MK.GE, MK.NH
SV.choques_falda = NV.choques_falda = lambda E: R2.choques(E, x=.012) + [NV.capsula(E.pos['Muslo' + l], E.pos['Canilla' + l], .185 if not S['ella'] else .168, .175 if not S['ella'] else .158) for l in 'DI']
# ------------------------------------------------------------------------------ manos
JAR = lambda y=.985: ('p', (.450, y, .150), (-.55, -.30, .55), (-.35, .30, .90), ca(w='T', polo=(1.0, .12, -.70)))         # el puño en la cintura
SUE = ('p', (.555, .860, .150), (.05, -.95, .25), (-.55, -.05, .85), ca(w='T', polo=(1.0, -.2, -.6)))                      # el brazo suelto, el puño vendado a medio cerrar
FLOR = ('a', (.620, 1.180, .400), (.72, .34, .55), (-.25, .95, .05), .06, ca(w='T', polo=(1.0, -.5, -.4)))                 # ella: la palma hacia arriba, los dedos doblados para afuera como las bailarinas
QD, QI = el(SUE, FLOR), JAR()
WAI = lambda y=1.330, z=.520: ('a', (.022, y, z), (0, 1, .16), (-1, 0, 0), .0, ca(w='T', polo=(1.0, -.7, -.1)))             # las palmas juntas
ALTA = lambda y=1.450, z=.560, x=.235: ('p', (x, y, z), (-.10, .86, .42), (.10, .42, -.88), ca(polo=(.75, -1.0, .1)))       # el puño a la altura de la mejilla, el codo tapando las costillas
CODO = lambda x=-.040, y=1.310, z=.560: ('p', (x, y, z), (-1.0, .10, .05), (.0, .15, -1), ca(polo=(.40, .12, 1.0)))          # el codo de punta, para adelante
CARR = lambda x=.400, y=.980, z=-.130: ('p', (x, y, z), (.15, -.70, -.35), (-.5, .1, .8), ca(polo=(1.0, .1, -.6)))         # el brazo que se tira atrás para que la pierna salga
BASE = dict(C.BASE, cadera=el((-.022, -.030, 0), (.034, -.030, 0)), giro=el((0, -7, 1.5), (0, 8, -2.5)), torso=el((-3, 5, -1.5), (-2, -5, 3)), cabeza=el((-3, 3, 2), (-3, -4, -4)), parpadoD=.20, parpadoI=.20, cenoD=2, cenoI=2, sonrie=(.35, .55), pieD=el(pie(.075, 0, .030, 0, 24), pie(.040, 0, .060, 0, 16)), pieI=el(pie(-.060, 0, -.020, 0, -22), pie(-.055, 0, -.030, 0, -26)), manoD=SUELTA_D, manoI=SUELTA_I, inv=(0, 0), vai=(1, 1))
con, mas, claves = posturas(BASE, C.AT, arco=('manoD', 'manoI'))

# ------------------------------------------------------------------------------ quieto y en guardia
T_IDLE = 6.0
def PO(**k): return con(**{**MA(QD, QI), **k})
def habla(p, t, t0, t1, k=1.0, hz=2.7):
    """Parlotea: la boca que abre y cierra a sílabas disparejas, y la cabeza que las acompaña."""
    q = tramo(t, t0, t1, .10, .12)*k; w = max(0, math.sin(TAU*(t - t0)*hz))*(.65 + .35*math.sin(TAU*(t - t0)*.9 + .4)); mas(p, boca=17*q*w, cabeza=(-4*q*w, 0, 3.0*q*math.sin(TAU*(t - t0)*hz*.5)), cejaD=.10*q*w, cejaI=.10*q*w); return q*w
def p_idle(t):
    """Con el puño en la cintura, dueño del templo. A mitad de camino le cuenta algo a alguien, con mano y todo, y espera la respuesta con una ceja arriba."""
    T_ = T_IDLE; b = aire(t, T_/2); s = seno(t, T_); par = parpadeo(t, .8, 2.3, 5.4); p = PO(); g = tramo(t, 2.55, 4.15, .25, .30); gi = curva([(0, 0), (1.9, 0), (2.4, el(18, -18)), (4.5, el(18, -18)), (5.1, 0), (6.0, 0)], t); e = tramo(t, 4.20, 4.95, .10, .22)
    mas(p, cadera=(.012*s, .010*b - .004, 0), torso=(-2.2*b + .6, gi*.14, -.8*s), cabeza=(-1.2*b, gi, -1.2*s + 7*e*el(1, -1)), respira=1.5*b - .2, mirada=(gi*.3, 0), parpadoD=.75*par - .10*e, parpadoI=.75*par + .16*e, cejaD=.15*e, sonrie=(.2*g, .3*e),
        manoD=mm(.05*g*0 + .002*s, el(.30, .10)*g + .010*b + .035*g*math.sin(TAU*(t - 2.55)*1.35), el(.24, .10)*g), orejaI=(0, 0, 24*campana(t, 1.35, .20)), orejaD=(0, 0, 24*campana(t, 5.2, .18)), cola=(3 + 3*b, -12*s - 5*math.sin(TAU*t/T_*2 + .7), -20*campana(t, 1.6, .34) + 24*campana(t, 4.6, .40)))
    habla(p, t, 2.60, 4.10); return p
T_GUA = 1.60
PD, PI = lambda x=.085, z=.215, y=0.0, a=8, *r: pie(x, y, z, 0, a, *r), lambda x=-.105, z=-.200, y=0.0, t=10, a=-40, *r: pie(x, y, z, t, a, *r)
GD = el(ALTA(1.420, .700, .200), ('a', (.180, 1.400, .760), (.05, .96, .26), (-.30, -.10, .95), .04, ca(polo=(.8, -1.0, .0))))
GI = ALTA(1.470, .500, .215)
def GU(**k):
    """Derecho y alto, los dos puños arriba, el talón de atrás en el aire: listo para tirar la rodilla."""
    return con(**{**dict(cadera=(.005, -.110, .005), giro=(2, -22, 0), torso=(5, -2, 0), cabeza=(5, 0, el(2, -3)), parpadoD=.18, parpadoI=.18, cenoD=9, cenoI=9, sonrie=(.15, .30), grune=(0, 0), pieD=PD(), pieI=PI(), colaF=(.45, 0, 0, .05), cola=(6, 0, 0), orejaD=(3, 2, 0), orejaI=(3, 2, 0), **MA(GD, GI)), **k})
def p_guardia(t):
    """El compás del yang sam khum: el peso atrás y la pata de adelante que marca el tambor, dos veces por vuelta."""
    T_ = T_GUA; a = TAU*t/T_; b = .5 - .5*math.cos(2*a); w = math.sin(a); p = GU(); mas(p, cadera=(.012*w, -.016*b, -.010*b), giro=(0, 1.6*w, 0), torso=(1.2*b, 0, 1.0*w), cabeza=(-1.0*b, 1.2*w, -.9*w), manoD=mm(.012*w, .020*b, .020*b), manoI=mm(-.010*w, .020*(1 - b) - .020, .006*w), respira=1.2*b, cola=(3*b, -16*w, -16*math.sin(a + .8)), parpadoD=.6*campana(t, 1.15, .08), parpadoI=.6*campana(t, 1.15, .08))
    p['pieD'][:] = pie(.085, .052*b, .215 + .010*b, 0, 8, -10*b, 0, 0); return p
def P0(): return p_idle(0.0)
def G0(): return p_guardia(0.0)
def LI(**k): return con(P0(), **{**dict(manoD=SUELTA_D, manoI=SUELTA_I, inv=(1, 1), vai=(1, 1)), **k})
for M_x in (C, P, GE, MK):
    for n_, v_ in dict(con=con, mas=mas, claves=claves, p_idle=p_idle, p_guardia=p_guardia, P0=P0, G0=G0, GU=GU, LI=LI, MI=LI, BASE=BASE, PO=PO).items():
        if hasattr(M_x, n_): setattr(M_x, n_, v_)
GE._env = lambda v=0, f=.1, **k: LI(**k)
T_CAM = C.T_CAM
def p_caminar(t):
    """Camina con el pecho afuera y los puños colgando; ella, con la cadera que va y viene y una mano de bailarina."""
    p = C.p_caminar(t); u = t/T_CAM; a = TAU*u; c = math.cos(a); h = .5 + .5*math.cos(2*(a - TAU*.30)); p['cadera'][1] += .045; p['giro'][0] -= 4; p['torso'][0] -= 6; p['cabeza'][0] += 2; p['sonrie'][:] = (.35, .5); p['inv'][:] = 0; p['vai'][:] = 1
    B_ = lambda l, k: H(l, ('p', (.560, .870 + .05*abs(k), .110 + .250*k), (.05, -.90, .30 + .5*k), (-.6, .0, .8), ca(w='R', polo=(1.0, -.1, -.6)))); p['manoI'][:] = B_('I', c); p['manoD'][:] = B_('D', -c) if not ELLA else H('D', FLOR); mas(p, torso=(0, 0, el(1.5, 3.0)*math.sin(a))); 
    if ELLA: mas(p, manoD=mm(0, .018*h, .02*c)); p['cadera'][0] += .012*math.sin(a)
    return p
def p_correr(t):
    """Corre con el tronco derecho y los puños a la altura del pecho."""
    p = C.p_correr_libre(t); p['inv'][:] = 0; p['vai'][:] = 1; p['sonrie'][:] = (.3, .4); p['cenoD'][0] = p['cenoI'][0] = 5; return p
MO = lambda **k: con(**{**dict(cadera=(0, -.575, -.060), giro=(-8, 0, 0), torso=(8, 0, 0), cabeza=(-2, 0, 0), pieD=pie(.330, .030, .430, 0, 40, -58), pieI=pie(-.330, .030, .430, 0, -40, -58), colaF=(0, 0, 0, .60), cola=(10, 0, 0), manoI=puño('I', (-.170, .950, .520), (.55, .60, .45), (.35, -.25, .90), 'T', polo=(1.0, -.4, -.5)), manoD=H('D', JAR(1.02))), **k})
C.MO = MO

# ------------------------------------------------------------------------------ golpes
AV = dict(pieD=PD(.070, .360), pieI=PI(-.105, -.260, 0, 24, -36))
rod = lambda l='I', y=.640, z=.560: pie((-.045 if l == 'I' else .045), y, z - .30, 0, 0, 58, 0, 1)                         # la rodilla arriba, el pie recogido abajo
def _ataque1():
    """Codo cruzado de derecha, metiéndose adentro, y directo de izquierda."""
    a = GU(cadera=(-.010, -.150, -.010), giro=(3, -40, 0), torso=(3, -14, -4), **MA(GD, ('p', (.300, 1.400, .250), (-.5, .7, .3), (.2, .4, -.8), ca(polo=(1.0, .15, -.2)))))
    g = GU(cadera=(.015, -.165, .120), giro=(7, 22, 0), torso=(8, 30, 4), cabeza=(2, -8, 0), pieI=PI(-.090, -.120, 0, 30, -20), boca=9, **IRA, **MA(ALTA(1.440, .430, .250), CODO())); s = con(g, torso=(8, 35, 5), boca=3)
    b = GU(cadera=(.010, -.160, .050), giro=(5, 24, 0), torso=(5, 28, 0), **MA(ALTA(1.330, .300, .300), ALTA(1.430, .480, .150)))
    e = GU(cadera=(0, -.185, .170), giro=(10, -14, 0), torso=(12, -28, 0), cabeza=(3, 0, 0), **AV, **IRA, boca=16, **MA(punch(.010, 1.300, 1.020), ALTA(1.420, .420, .240))); f = con(e, cadera=(0, -.180, .160), torso=(11, -25, 0), boca=5)
    return claves([(0, G0()), (.065, a), (G1, g), (.215, s), (.385, b), (G2, e), (.585, f), (TG, G0())])
def _ataque2():
    """Lo agarra de la nuca, rodillazo de derecha, y el codo de izquierda que sube al mentón."""
    n_ = lambda y, z: ('a', (.120, y, z), (-.35, .55, .75), (-.45, -.85, .1), .55, ca(polo=(1.0, -.5, .1)))
    a = GU(cadera=(0, -.090, .020), giro=(2, -20, 0), torso=(-2, 0, 0), **MA(n_(1.500, .900), n_(1.500, .900)))
    g = GU(raiz=(0, .030, .050), cadera=(.020, .000, .120), giro=(-20, 6, 0), torso=(17, 4, 0), cabeza=(8, 0, 0), pieD=PD(.050, .060, 0, 18, ) if False else pie(.050, 0, .080, 26, 14), pieI=rod('I', .700, .760), **IRA, boca=12, viento=.4, **MA(n_(1.130, .640), n_(1.130, .640))); s = con(g, boca=4)
    b = GU(cadera=(.010, -.210, .060), giro=(9, 22, 0), torso=(12, 26, 0), **MA(('p', (.250, 1.120, .300), (-.2, .5, .8), (.3, .8, -.3), ca(polo=(1.0, -.4, -.5))), ALTA(1.400, .460, .200)))
    e = GU(cadera=(0, -.090, .160), giro=(0, -18, 0), torso=(-4, -30, -4), cabeza=(-4, 8, 0), pieD=PD(.070, .340), pieI=PI(-.105, -.240, 0, 34, -30), **IRA, boca=16, **MA(('p', (.150, 1.640, .190), (-.25, .55, -.80), (-.90, .10, .1), ca(polo=(.10, .75, 1.0))), ALTA(1.380, .420, .240))); f = con(e, boca=5, torso=(-3, -26, -3))
    return claves([(0, G0()), (.065, a), (G1, g), (.215, s), (.385, b), (G2, e), (.585, f), (TG, G0())])
def _ataque3():
    """El remate: patada de empuje al pecho y, de un salto, los dos puños de elefante que caen juntos."""
    a = GU(cadera=(0, -.110, -.020), giro=(-4, -10, 0), torso=(4, 0, 0), pieI=rod('I', .620, .560))
    g = GU(cadera=(.020, -.030, .040), giro=(-24, 12, 0), torso=(14, 0, 0), cabeza=(10, -6, 0), pieD=pie(.045, 0, .040, 10, 22), pieI=pie(-.030, .980, .920, 0, -4, -66, 0, 1), boca=10, **IRA, viento=.5, **MA(ALTA(1.420, .520, .240), CARR()))
    v = GU(raiz=(0, .330, .040), cadera=(0, .010, .020), giro=(-10, 0, 0), torso=(-14, 0, 0), cabeza=(-4, 0, 0), pieD=pie(.080, .300, -.140, 0, 14, 56, 0, 1), pieI=pie(-.080, .360, -.060, 0, -14, 50, 0, 1), boca=8, viento=.7, **MA(('p', (.095, 1.900, .160), (0, .5, -.85), (-.9, 0, 0), ca(polo=(1.0, .3, .3))), ('p', (.095, 1.900, .160), (0, .5, -.85), (-.9, 0, 0), ca(polo=(1.0, .3, .3)))))
    e = GU(raiz=(0, 0, .120), cadera=(0, -.260, .130), giro=(18, 0, 0), torso=(24, 0, 0), cabeza=(-10, 0, 0), pieD=PD(.120, .280, 0, 20), pieI=PI(-.120, -.160, 0, 20, -30), **IRA, boca=22, viento=.5, **MA(('p', (.095, 1.080, .900), (0, -.25, 1), (-.9, .1, 0)), ('p', (.095, 1.080, .900), (0, -.25, 1), (-.9, .1, 0)))); f = con(e, raiz=(0, 0, .11), boca=8, cadera=(0, -.275, .12))
    r = GU(raiz=(0, 0, .03), cadera=(0, -.170, .040), torso=(9, 0, 0), boca=3)
    return claves([(0, G0()), (.070, a), (G1, g), (.215, con(g, boca=4)), (.375, v), (G2, e), (.590, f), (.70, r), (TG, G0())])
codo_ = lambda W, pos, l: pos['Antebrazo' + l] + V(0, 0, .06)
def chisp(x, t, ts, l='D', k=1.0, d=.18): u = (t - ts)/d; return {'Fulgor' + l: (np.asarray(x, float), rz(1.5*u), 1.9*k*nace(u, .18, .6))} if 0 < u < 1 else {}
rodi = lambda W, pos, l='I': pos['Canilla' + l] + V(0, .02, .16)
suela = lambda W, pos, l='I': pos['Pie' + l] + W['Pie' + l] @ V(0, -.06, .10)
def fx_a1(t, W, pos): return junta(chisp(codo_(W, pos, 'I'), t, G1 - .02, 'I', .9), destello(W, pos, t, G2 - .02, 'D'))
def fx_a2(t, W, pos): return junta(chisp(rodi(W, pos), t, G1 - .02, 'I', .9), chisp(codo_(W, pos, 'D'), t, G2 - .02, 'D', 1.1))
def fx_a3(t, W, pos): return junta(chisp(suela(W, pos), t, G1 - .02, 'I', 1.0), chisp((pz(W, pos, 'D') + pz(W, pos, 'I'))/2 + V(0, 0, .05), t, G2 - .02, 'D', 1.6, .24), polvo(t, G2, V(0, .05, .20), 6, .7, .34, base=0, abre=.6))

# ------------------------------------------------------------------------------ Puños
def _p(i, D_=None, I_=None, **k): return GU(**{**dict(cadera=(0, -.170, .110), **AV, **IRA, viento=.35), **MA(D_ or ALTA(1.420, .420, .240), I_ or ALTA(1.420, .420, .240)), **k})
gancho = lambda y=1.330: ('p', (-.030, y, .800), (-.92, .05, .40), (.0, 1, 0), ca(polo=(1.0, .25, .1)))
sube = lambda y=1.460: ('p', (.030, y, .700), (.02, .92, .35), (.55, -.20, .75), ca(polo=(1.0, -1.0, .1)))
def rafaga_de_punos():
    """Directo, codo, gancho, codo y de abajo para arriba: cinco golpes, ninguno igual. Termina soplándose las vendas."""
    a = GU(cadera=(0, -.160, -.030), giro=(3, -34, 0), torso=(3, -10, 0), **MA(GD, ALTA(1.40, .300, .300)))
    K = [_p(0, None, punch(.02, 1.28, 1.0), giro=(8, 10, 0), torso=(9, 22, 0), boca=8), _p(1, CODO(-.06, 1.30), None, giro=(7, -20, 0), torso=(9, -34, -3), cadera=(0, -.17, .14), boca=5), _p(2, None, gancho(), giro=(6, 16, 0), torso=(8, 26, 3), boca=12), _p(3, CODO(-.03, 1.40, .57), None, giro=(5, -22, 0), torso=(6, -34, -5), cadera=(0, -.15, .15), boca=6), _p(4, None, sube(), giro=(-1, 8, 0), torso=(-4, 22, 4), cadera=(0, -.05, .13), cabeza=(-4, 0, 0), boca=20)]
    s = GU(cadera=(0, -.10, 0), torso=(2, 0, 0), cabeza=(12, -6, 0), boca=5, sonrie=(.6, .9), cenoD=0, cenoI=0, grune=(0, 0), **MA(GD, ('p', (.090, 1.480, .560), (.1, .95, .2), (.2, .3, -.9), ca(polo=(1.0, -.9, .1)))))
    fx = lambda t, W, pos: junta({}, *[destello(W, pos, t, RAF[i] - .02, 'I', 1.0, .11) for i in (0, 2, 4)], *[chisp(codo_(W, pos, 'D'), t, RAF[i] - .02, 'D', .9, .11) for i in (1, 3)])
    return golpe('Rafaga_de_punos', 1.15, [(.10, a)] + list(zip(RAF, K)) + [(.68, con(K[-1], boca=4)), (.84, s), (1.00, con(s, boca=0))], RAF, fx=fx)
def patada_voladora():
    """El salto de Hanuman: despega con la rodilla y en el aire se pone de costado y estira la pierna entera. Pega a los 0,45."""
    a = GU(cadera=(0, -.310, -.020), giro=(16, -10, 0), torso=(18, 0, 0), cabeza=(-10, 0, 0), **MA(CARR(.44, .92, -.22), CARR(.44, .92, -.22)))
    v = GU(raiz=(0, .100, 0), cadera=(0, .020, 0), giro=(-6, 10, 0), torso=(6, 0, 0), pieD=pie(.050, .300, -.280, 0, 8, 60, 0, 1), pieI=rod('I', .760, .640), viento=1.0, boca=10, **MA(ALTA(1.52, .56, .22), ALTA(1.62, .42, .26)))
    g = GU(raiz=(0, .170, .020), cadera=(0, .020, .020), giro=(-10, 74, 30), torso=(4, 10, 14), cabeza=(0, -62, -16), pieD=pie(.020, .420, -.060, 0, 20, 50, 0, 1), pieI=pie(-.820, .930, .100, 0, -90, -70, 0, 1), **IRA, boca=22, viento=1.3, tela=(.2, 60), **MA(('p', (.420, 1.420, -.260), (.4, .6, -.4), (0, .4, .8), ca(polo=(1.0, .1, -.2))), ALTA(1.36, .420, .180))); h = con(g, raiz=(0, .150, .040), boca=10)
    c = GU(cadera=(0, -.330, .030), giro=(14, 0, 0), torso=(18, 0, 0), cabeza=(-12, 0, 0), pieD=PD(.120, -.080, 0, 22), pieI=PI(-.090, .270, 0, 0, -14), viento=.3, **MA(('a', (.560, .940, .280), (.6, .1, .7), (0, -1, .1), .1), ALTA(1.34, .46, .22)))
    return golpe('Patada_voladora', 1.00, [(.085, a), (.22, v), (.40, g), (.47, h), (.60, c), (.72, con(c, boca=0))], .45, de='pie', fx=lambda t, W, pos: junta(chisp(suela(W, pos), t, .43, 'I', 1.6, .22), polvo(t, .09, V(0, .05, -.10), 4, .6, .34, base=0, abre=.45), polvo(t, .60, V(0, .05, .05), 4, .7, .38, base=4, abre=.55)))
def codazo():
    """Se trepa de un saltito y el codo cae de arriba, como quien parte un coco."""
    a = GU(raiz=(0, .130, .050), cadera=(0, .010, .020), giro=(-6, 10, 0), torso=(-12, 6, 0), cabeza=(6, 0, 0), pieD=pie(.060, .240, -.080, 0, 10, 50, 0, 1), pieI=pie(-.050, .400, .240, 0, -8, 40, 0, 1), boca=6, **MA(('p', (.110, 1.980, .040), (-.1, .8, -.5), (-.9, 0, 0), ca(polo=(1.0, .5, .5))), ALTA(1.40, .50, .22)))
    g = GU(raiz=(0, 0, .130), cadera=(0, -.270, .150), giro=(16, -14, 0), torso=(26, -22, 0), cabeza=(-12, 10, 0), pieD=PD(.090, .400), pieI=PI(-.110, -.200, 0, 26, -30), **IRA, boca=20, viento=.5, **MA(('p', (.080, 1.420, .420), (-.15, .93, -.25), (-.90, .10, .1), ca(polo=(.10, -1.0, 1.0))), ('a', (.300, 1.060, .640), (-.5, .5, .7), (-.3, .8, .3), .15, ca(polo=(1.0, -.3, -.4))))); s = con(g, boca=6, cadera=(0, -.255, .14))
    return golpe('Codazo', .85, [(.10, a), (.20, g), (.34, s), (.46, con(s, boca=2, viento=0))], .20, de='codo', fx=lambda t, W, pos: junta(chisp(codo_(W, pos, 'D'), t, .18, 'D', 1.6, .24), polvo(t, .20, V(0, .05, .15), 5, .6, .32, base=0, abre=.5)))
def cien_golpes():
    """Rodilla, puño, codo, rodilla... ocho en menos de un segundo, y el último con los dos elefantes de frente."""
    a = GU(cadera=(0, -.190, -.030), giro=(4, -20, 0), torso=(6, 0, 0), cabeza=(4, 0, 0), **MA(ALTA(1.36, .34, .28), ALTA(1.36, .34, .28)))
    K = [_p(0, None, punch(.0, 1.30, 1.0), giro=(8, 10, 0), torso=(9, 22, 0), boca=6), _p(1, punch(.04, 1.18, 1.0), None, giro=(8, -14, 0), torso=(9, -24, 0), boca=10), _p(2, ALTA(1.36, .56, .20), ALTA(1.36, .56, .20), cadera=(.02, -.01, .12), giro=(-16, 6, 0), torso=(12, 6, 0), pieD=pie(.050, 0, .100, 26, 12), pieI=rod('I', .680, .740), boca=7), _p(3, CODO(-.06, 1.32), None, giro=(6, -20, 0), torso=(8, -34, 0), boca=12), _p(4, None, gancho(1.38), giro=(6, 16, 0), torso=(8, 26, 3), boca=7), _p(5, ALTA(1.36, .56, .20), ALTA(1.36, .56, .20), cadera=(-.02, -.01, .12), giro=(-16, -10, 0), torso=(12, -6, 0), pieI=pie(-.050, 0, .060, 26, -14), pieD=pie(.045, .680, .440, 0, 0, 58, 0, 1), boca=12), _p(6, None, sube(), giro=(0, 8, 0), torso=(-3, 22, 4), cadera=(0, -.06, .12), boca=8)]
    f = GU(cadera=(0, -.235, .180), giro=(13, 0, 0), torso=(16, 0, 0), cabeza=(-4, 0, 0), pieD=PD(.080, .420), pieI=PI(-.110, -.290, 0, 26, -34), **IRA, boca=24, viento=.7, **MA(punch(.100, 1.240, .980), punch(.100, 1.240, .980)))
    fx = lambda t, W, pos: junta({}, *[destello(W, pos, t, CIEN[i] - .02, l, 1.0, .11) for i, l in ((0, 'I'), (1, 'D'), (4, 'I'), (6, 'I'))], chisp(codo_(W, pos, 'D'), t, CIEN[3] - .02, 'D', 1.0, .11), chisp(rodi(W, pos), t, CIEN[2] - .02, 'I', 1.1, .11), chisp(rodi(W, pos, 'D'), t, CIEN[5] - .02, 'D', 1.1, .11), destello(W, pos, t, CIEN[-1] - .02, 'D', 1.6, .25), destello(W, pos, t, CIEN[-1] - .02, 'I', 1.6, .25))
    return golpe('Cien_golpes', 1.50, [(.10, a)] + list(zip(CIEN[:-1], K)) + [(CIEN[-1], f), (1.20, con(f, boca=8)), (1.32, GU(cadera=(0, -.13, 0), boca=0))], CIEN, fx=fx)
def puno_del_dragon():
    """La definitiva: hinca una rodilla, el brazo ondula como la naga del templo y del puño sale el dragón de oro."""
    a = GU(raiz=(0, 0, -.04), cadera=(-.010, -.220, -.080), giro=(0, -52, 0), torso=(-6, -24, 0), cabeza=(0, 10, 0), **IRA, viento=.7, **MA(('a', (-.040, 1.360, .740), (-.2, .9, .35), (-.2, -.1, 1), .06), ('p', (.420, 1.560, -.120), (-.05, .35, 1), (.3, 1, 0), ca(polo=(.9, .3, -1.0)))))
    g = GU(raiz=(0, 0, .04), cadera=(.010, -.480, .120), giro=(6, 16, 0), torso=(12, 26, 0), cabeza=(-6, -6, 0), pieD=pie(.110, 0, .430, 0, 10), pieI=pie(-.120, .060, -.420, 62, -8), grune=(1, 1), cenoD=17, cenoI=17, parpadoD=.14, parpadoI=.14, boca=32, viento=2.0, tela=(.3, 88), eriza=.5, colaF=(1, 0, 0, 0), **MA(('a', (.380, 1.560, -.320), (.25, .85, -.45), (.2, .4, .9), .10, ca(polo=(1.0, .5, -.6))), punch(-.010, 1.260, 1.040))); h = con(g, boca=25)
    r = GU(cadera=(0, -.220, .060), torso=(7, 0, 0), boca=5, viento=.4)
    def ondula(p, t): k = tramo(t, .30, 1.10, .15, .2); mas(p, manoD=mm(.03*k*math.sin(TAU*t*2), .05*k*math.sin(TAU*t*2 + 1), 0), cola=(0, 20*k*math.sin(TAU*t*2), 20*k*math.sin(TAU*t*2 - .8)))
    return golpe('Puno_del_dragon', 1.70, [(.12, a), (.20, g), (.42, h), (1.02, con(h, boca=18, viento=1.2)), (1.28, r)], .20, suma=junto(tiembla(.22, 1.05, 1.0), ondula), fx=lambda t, W, pos: junta(destello(W, pos, t, .18, 'I', 2.6, .4), polvo(t, .21, V(0, .05, .2), 8, .8, .42, base=0, abre=.7)))

# ------------------------------------------------------------------------------ Viento
def torbellino():
    """Un trompo con la pierna estirada: cada vuelta es una patada, y el viento se lleva todo para adentro."""
    q = lambda y=.86, ma=1.56: GU(cadera=(.02, -.040, 0), giro=(-4, 0, 14), torso=(4, 0, -12), cabeza=(0, 0, -4), pieD=pie(.020, 0, .010, 30, 10), pieI=pie(-.900, y, .180, 0, -72, 0, 0, 1), cenoD=6, cenoI=6, boca=8, sonrie=(.6, .8), viento=1.7, tela=(.5, 86), **MA(('a', (.460, ma, .220), (.35, .90, .1), (-.3, .1, 1), .04, ca(polo=(1.0, .3, -.3))), ('a', (.150, 1.300, .560), (-.4, .8, .4), (0, -.3, 1), .06)))
    a = GU(cadera=(0, -.260, 0), giro=(8, -34, 0), torso=(10, -30, 0), **MA(('a', (-.100, 1.180, .520), (-.8, .2, .5), (-.4, -.3, .8), .1), ('a', (.420, 1.000, .200), (.5, .1, .6), (-.6, -.6, .3), .1))); c = GU(cadera=(0, -.270, 0), giro=(6, 0, 0), torso=(8, 0, 0), viento=.5, boca=4, **MA(ALTA(1.38, .60, .26), ('a', (.560, 1.000, .240), (.6, .1, .7), (0, -1, .1), .1)))
    return golpe('Torbellino', 2.40, [(.10, a), (.20, q()), (.70, q(1.02, 1.70)), (1.20, q(.72, 1.50)), (1.70, q(1.10, 1.72)), (1.98, c), (2.16, con(c, viento=0, boca=0))], TOR, de='pie', suma=giro_(.10, 1.95, 6, .010), fx=lambda t, W, pos: junta(hojas(t, .20, V(0, .25, 0), 6, 1.7, .95, 1.4, 1.2, 0, 2.6), polvo(t, 1.95, V(0, .05, 0), 5, .8, .4, base=0, abre=.7)))
def paso_del_viento():
    """Se sube a la ráfaga y la surfea de costado, muerto de la risa. Frena raspando con el talón."""
    a = GU(raiz=(0, .080, 0), cadera=(0, -.160, 0), giro=(10, 30, 0), torso=(8, 0, 0), pieD=pie(.08, .10, .10, 0, 20, 20, 0, 1), pieI=pie(-.08, .14, -.08, 0, -10, 30, 0, 1), **MA(CARR(.46, 1.05, -.10), CARR(.46, 1.05, -.10)))
    g = GU(raiz=(0, .170, 0), cadera=(0, -.300, -.030), giro=(4, 78, 0), torso=(12, -6, -10), cabeza=(-4, -64, 8), pieD=pie(.260, .010, .000, 0, 26, 0, 0, 1), pieI=pie(-.270, .050, .040, 0, -30, 0, 0, 1), feliz=1.0, sonrie=(1, 1), boca=16, viento=2.4, tela=(.2, 60), colaF=(.5, 0, 0, .5), orejaD=(-16, 6, 0), orejaI=(-16, 6, 0), **MA(('a', (.500, 1.500, -.400), (.5, .4, -.75), (0, -.8, -.4), .05, ca(polo=(1.0, .4, -.2))), ('a', (.150, 1.180, .720), (.0, .15, 1), (0, -1, .1), .05, ca(polo=(1.0, .3, .0))))); g2 = con(g, cadera=(0, -.25, -.01), torso=(8, -2, -4), manoD=H('D', ('a', (.540, 1.340, -.420), (.6, .1, -.75), (0, -.8, -.4), .05, ca(polo=(1.0, .4, -.2)))))
    c = GU(cadera=(0, -.290, -.090), giro=(-10, 20, 0), torso=(4, 0, 0), pieD=PD(.080, .380, 0, 8, -20), sonrie=(.6, .9), viento=.8, **MA(ALTA(1.32, .62, .22), ('a', (.560, 1.100, -.200), (.7, .2, -.6), (0, -1, 0), .05)))
    return golpe('Paso_del_viento', .90, [(.05, a), (.15, g), (.30, g2), (.44, g), (.58, c), (.72, con(c, viento=.2, boca=0))], .05, de='cuerpo', fx=lambda t, W, pos: junta(hojas(t, .05, V(0, .3, -.3), 6, .7, .4, .8, 1.1, 0, 1.0), polvo(t, .54, V(0, .05, .25), 4, .7, .36, base=0, abre=.5)))
def palmada_de_aire():
    """Una palmada, literal: abre los brazos hasta atrás y aplaude una sola vez. El aire hace el resto."""
    ab = ('a', (.640, 1.360, -.060), (.75, .30, .15), (.10, .0, 1), .0, ca(polo=(1.0, .1, -.6))); a = GU(cadera=(0, -.110, -.060), giro=(-4, 0, 0), torso=(-13, 0, 0), cabeza=(2, 0, 0), respira=2.8, boca=10, **MA(ab, ab))
    pa = ('a', (.024, 1.270, .860), (0, .55, .85), (-1, 0, 0), .0, ca(polo=(1.0, -.2, .1))); g = GU(cadera=(0, -.230, .170), giro=(10, 0, 0), torso=(16, 0, 0), cabeza=(-6, 0, 0), pieD=PD(.080, .420), pieI=PI(-.110, -.280, 0, 26, -34), **IRA, boca=20, viento=1.6, respira=-1.2, **MA(pa, pa)); h = con(g, boca=8, viento=.7); r = con(h, boca=0, viento=0, grune=(0, 0), sonrie=(.6, .9), cenoD=3, cenoI=3, manoD=H('D', ('a', (.110, 1.270, .840), (.1, .6, .8), (-1, 0, .1), .05)), manoI=H('I', ('a', (.110, 1.270, .840), (.1, .6, .8), (-1, 0, .1), .05)))
    return golpe('Palmada_de_aire', .95, [(.12, a), (.20, g), (.40, h), (.60, r)], .20, de='palmas', suma=tiembla(.20, .40, .8), fx=lambda t, W, pos: junta(chisp((pz(W, pos, 'D') + pz(W, pos, 'I'))/2, t, .18, 'D', 1.8, .22), hojas(t, .18, V(0, .9, .9), 6, .6, .35, .4, 1.1, 0, 1.2)))
def remolino():
    """Baila una vuelta por cada golpe, en un pie, con las manos en flor: las cintas dibujan el remolino."""
    F1 = ('a', (.300, 1.800, .260), (.45, .75, .2), (-.2, .9, .3), .05, ca(polo=(1.0, .3, -.2))); F2 = ('a', (.560, 1.080, .420), (.75, .2, .5), (-.1, .2, 1), .05, ca(polo=(1.0, -.2, -.5))); B_ = dict(cadera=(.01, -.130, 0), giro=(0, 0, 0), torso=(-4, 0, 0), cabeza=(-3, 0, 0), parpadoD=.55, parpadoI=.55, cenoD=0, cenoI=0, sonrie=(.7, .8), viento=1.4, tela=(.5, 84))
    A = GU(**{**B_, **dict(pieD=pie(.030, 0, .020, 26, 12), pieI=pie(-.130, .430, .060, 0, -46, 40, 0, 1)), **MA(F1, F2)}); B2 = GU(**{**B_, **dict(torso=(-2, 0, 6), pieI=pie(-.030, 0, .000, 26, -12), pieD=pie(.130, .430, .040, 0, 46, 40, 0, 1)), **MA(F2, F1)}); a = GU(cadera=(0, -.250, 0), giro=(8, 30, 0), torso=(10, 20, 0), **MA(('a', (.500, .960, .200), (.5, -.1, .6), (-.6, -.6, .3), .1), ('a', (-.080, 1.180, .540), (-.8, .2, .5), (-.4, -.3, .8), .1)))
    c = GU(cadera=(0, -.210, 0), torso=(6, 0, 0), viento=.4, **MA(F2, F2))
    def suma(p, t):
        n = sum(suave((t - x + .06)/.26) for x in REM); p['raiz_g'][1] = 0 if t > 1.65 else p['raiz_g'][1] - 360*n
    return golpe('Remolino', 2.05, [(.12, a), (.24, A), (.50, A), (.66, B2), (.92, B2), (1.06, A), (1.30, A), (1.46, B2), (1.68, c), (1.86, con(c, viento=0))], REM, de='cuerpo', suma=suma, fx=lambda t, W, pos: junta(polvo(t, .20, V(0, .05, 0), 5, .7, .42, base=0, abre=.7), hojas(t, .25, V(0, .2, 0), 6, 1.5, .85, 1.4, 1.2, 0, 2.0)))
def tornado():
    """La definitiva: baja los dos elefantes hasta el suelo y levanta la trompa. Barrita, y el tornado sale caminando."""
    a = GU(cadera=(0, -.400, .010), giro=(22, 0, 0), torso=(30, 0, 0), cabeza=(-16, 0, 0), viento=.8, **IRA, pieD=PD(.140, .120, 0, 24), pieI=PI(-.140, -.060, 0, 0, -28), **MA(('p', (.100, .520, .640), (0, -.9, .4), (-.9, 0, 0)), ('p', (.100, .520, .640), (0, -.9, .4), (-.9, 0, 0))))
    g = GU(raiz=(0, .040, .02), cadera=(0, -.020, .060), giro=(-10, 0, 0), torso=(-16, 0, 0), cabeza=(-16, 0, 0), pieD=pie(.110, .0, .180, 26, 18), pieI=pie(-.110, .0, -.080, 28, -26), grune=(1, 1), cenoD=13, cenoI=13, boca=36, viento=2.2, tela=(.4, 90), eriza=.4, colaF=(1, 0, 0, 0), **MA(('p', (.170, 1.980, .420), (.15, .85, .5), (-.8, 0, -.3), ca(polo=(1.0, .1, .2))), ('p', (.060, 1.860, .560), (.05, .75, .65), (-.8, 0, -.3), ca(polo=(1.0, .0, .2)))))
    h = con(g, boca=30, cadera=(0, -.05, .06)); r = GU(cadera=(0, -.200, .02), torso=(6, 0, 0), viento=.4, boca=3)
    def suma(p, t): k = tramo(t, .28, 1.0, .1, .15); mas(p, manoD=mm(.05*k*math.sin(TAU*t*2.5), .05*k*math.cos(TAU*t*2.5), 0), manoI=mm(-.05*k*math.sin(TAU*t*2.5), .05*k*math.cos(TAU*t*2.5), 0), torso=(0, 5*k*math.sin(TAU*t*2.5), 0))
    return golpe('Tornado', 1.60, [(.11, a), (.21, g), (.46, h), (.98, h), (1.24, r)], .20, de='puno', suma=junto(suma, tiembla(.24, .98, .8)), fx=lambda t, W, pos: junta(hojas(t, .12, V(0, .2, .2), 6, 1.2, .7, 1.6, 1.3, 0, 2.4), polvo(t, .21, V(0, .05, .3), 8, .9, .42, base=0, abre=.8)))

# ------------------------------------------------------------------------------ Chi
CU = ('a', (.050, 1.010, .560), (-.75, -.02, .45), (.0, 1, .05), .30, ca(w='T', polo=(1.0, -.4, -.5)))                       # la palma que sostiene el cuenco
cuenco_c = lambda W, pos: palma_c(W, pos, 'I', .062, .090)
def meditacion():
    """Se sienta en el aire con el cuenco del templo en la mano y le da vueltas al borde hasta que canta."""
    b_ = ('a', (-.030, 1.200, .620), (-.25, -.80, .45), (-.2, -.5, -.8), .55, ca(w='T', polo=(1.0, .1, -.2))); L = LOTO_(sonrie=(.7, .7), **MA(b_, CU)); a = GU(cadera=(0, -.240, 0), giro=(4, 0, 0), torso=(6, 0, 0), cabeza=(8, 0, 0), parpadoD=.6, parpadoI=.6, cenoD=0, cenoI=0, pieD=pie(.080, 0, .040, 0, 24), pieI=pie(-.080, 0, .040, 0, -24), **MA(b_, CU))
    def suma(p, t): k = tramo(t, .34, 2.10, .2, .2); w = math.sin(TAU*(t - .3)/1.9); g = TAU*(t - .34)*1.25; mas(p, raiz=(0, .045*k*w, 0), manoD=mm(.055*k*math.cos(g), 0, .055*k*math.sin(g)), respira=2.0*k*max(0, math.sin(TAU*(t - .3)/.95)), cabeza=(0, 0, 5*k*math.sin(g*.5)), cola=(0, 14*k*w, 16*k*math.sin(TAU*(t - .3)/1.9 - .8)))
    fx = lambda t, W, pos: {'Cuenco': (cuenco_c(W, pos), I3, 1.12*suave((t - .10)/.12)*(1 - suave((t - 2.24)/.12)))} if .10 < t < 2.36 else {}
    return golpe('Meditacion', T_MED, [(.14, a), (.44, L), (2.10, L), (2.28, con(L, raiz=(0, .14, 0), cadera=(0, -.24, 0), pieD=pie(.060, .100, .080, 0, 16, 20, 0, 1), pieI=pie(-.060, .160, .080, 0, -16, 20, 0, 1), parpadoD=.6, parpadoI=.6)), (2.42, GU(cadera=(0, -.24, 0), torso=(6, 0, 0)))], .20, de='cuerpo', suma=suma, fx=fx)
MK.LOTO_.__globals__['P0'] = P0
def palma_interior():
    """Las dos muñecas juntas, los dedos abiertos como la boca de la naga: toca la armadura y el golpe aparece del otro lado."""
    a = GU(cadera=(-.010, -.200, -.080), giro=(0, -48, 0), torso=(0, -24, 0), cabeza=(0, 12, 0), parpadoD=.5, parpadoI=.5, respira=2.4, **MA(('a', (-.080, 1.100, .520), (-.2, .9, .4), (-.6, -.2, .7), .1), ('a', (.400, 1.030, .120), (.1, -.5, .8), (0, -.3, 1), .1, ca(polo=(.8, -.1, -1.0)))))
    g = GU(cadera=(.010, -.290, .200), giro=(10, 10, 0), torso=(12, 6, 0), cabeza=(-2, -4, 0), pieD=PD(.080, .460), pieI=PI(-.120, -.320, 0, 22, -40), parpadoD=.2, parpadoI=.2, cenoD=12, cenoI=12, boca=10, viento=.8, respira=-1.2, **MA(('a', (.035, 1.300, .960), (.15, .98, .05), (0, .1, 1), .0, ca(polo=(1.0, .2, -.2))), ('a', (.035, 1.130, .960), (.15, -.98, .05), (0, -.1, 1), .0, ca(polo=(1.0, -.6, -.2))))); h = con(g, boca=4, viento=.3)
    return golpe('Palma_interior', 1.05, [(.12, a), (.20, g), (.48, h), (.62, con(h, boca=0, viento=0, **MA(('a', (.160, 1.280, .900), (.1, .95, .3), (0, -.1, 1), .1), ('a', (.180, 1.180, .900), (.6, .5, .6), (0, -.1, 1), .1)))), (.78, GU(cadera=(0, -.18, .10), **MA(ALTA(1.38, .84, .26), ALTA(1.36, .84, .28))))], .20, de='palmas', fx=lambda t, W, pos: chisp((pz(W, pos, 'D') + pz(W, pos, 'I'))/2 + V(0, 0, .04), t, .18, 'I', 1.8, .3))
def toque_vital():
    """Un toquecito en la nariz del compañero, ¡bup!, y las palmas juntas para agradecerle."""
    a = GU(cadera=(0, -.100, -.020), giro=(0, -20, 0), torso=(-3, -8, 0), cabeza=(2, 0, 6), sonrie=(.7, .9), cenoD=0, cenoI=0, **MA(JAR(), ('a', (.180, 1.440, .420), (-.1, .9, .3), (-.6, -.2, .7), .55))); g = GU(cadera=(.010, -.090, .110), giro=(6, 14, 0), torso=(9, 18, 0), cabeza=(-2, 0, 9), pieD=PD(.070, .300), pieI=pie(-.070, .200, -.330, 0, -20, 50, 0, 1), sonrie=(1, 1), cenoD=0, cenoI=0, feliz=1.0, boca=8, viento=.4, **MA(JAR(), ('a', (.010, 1.480, .960), (-.05, .15, 1), (0, -1, .1), .45, ca(polo=(1.0, -.6, -.3), pu=.8)))); r = con(P0(), torso=(13, 0, 0), cabeza=(12, 0, 0), feliz=1.0, sonrie=(1, 1), **MA(WAI(), WAI()))
    return golpe('Toque_vital', 1.35, [(.11, a), (.20, g), (.46, g), (.74, r), (1.02, r)], .20, de='dedos', fx=lambda t, W, pos: destello(W, pos, t, .18, 'I', 1.5, .4, .14))
def explosion_de_chi():
    """Junta las palmas en la frente, salta y cae con los dos puños al suelo: a los 0,60 revienta el loto."""
    a = GU(cadera=(0, -.200, 0), giro=(4, 0, 0), torso=(8, 0, 0), cabeza=(14, 0, 0), pieD=pie(.110, 0, .060, 0, 24), pieI=pie(-.110, 0, .020, 0, -24), parpadoD=1, parpadoI=1, cenoD=4, cenoI=4, respira=2.8, **MA(WAI(1.560, .560), WAI(1.560, .560)))
    v = GU(raiz=(0, .440, 0), cadera=(0, .010, 0), giro=(-8, 0, 0), torso=(-16, 0, 0), cabeza=(-6, 0, 0), pieD=pie(.160, .420, -.120, 0, 24, 54, 0, 1), pieI=pie(-.160, .420, -.120, 0, -24, 54, 0, 1), **IRA, boca=16, viento=1.0, **MA(('p', (.300, 1.960, .060), (.1, .8, -.5), (-.9, 0, 0), ca(polo=(1.0, .3, .2))), ('p', (.300, 1.960, .060), (.1, .8, -.5), (-.9, 0, 0), ca(polo=(1.0, .3, .2)))))
    g = GU(cadera=(0, -.500, .020), giro=(26, 0, 0), torso=(34, 0, 0), cabeza=(-30, 0, 0), pieD=pie(.240, 0, .060, 0, 36), pieI=pie(-.240, 0, .020, 0, -36), **{**IRA, 'parpadoD': 0, 'parpadoI': 0}, boca=34, viento=1.8, tela=(.4, 90), eriza=.8, colaF=(1, 0, 0, 0), respira=-1.5, **MA(('p', (.200, .300, .620), (0, -1, .1), (-.9, 0, .1), ca(polo=(1.0, .2, -.2))), ('p', (.200, .300, .620), (0, -1, .1), (-.9, 0, .1), ca(polo=(1.0, .2, -.2)))))
    c = GU(cadera=(0, -.270, 0), giro=(10, 0, 0), torso=(12, 0, 0), cabeza=(-8, 0, 0), viento=.4, boca=5, pieD=PD(.150, .120, 0, 26), pieI=PI(-.150, -.060, 0, 0, -26), **MA(ALTA(1.30, .56, .28), ALTA(1.30, .56, .28)))
    return golpe('Explosion_de_chi', 1.45, [(.14, a), (.34, a), (.50, v), (.60, g), (.84, con(g, boca=20)), (1.06, c), (1.18, con(c, viento=0, boca=0))], .60, de='cuerpo', suma=tiembla(.12, .40, 1.2), fx=lambda t, W, pos: polvo(t, .60, V(0, .05, .1), 8, 1.0, .46, base=0, abre=1.0))
def mil_palmas():
    """La definitiva: en un pie, como la estatua de los mil brazos. Seis palmas a seis lados, y al final junta las manos y hace la reverencia."""
    D6 = ((.04, 1.30, 1.00), (.04, 1.24, 1.00), (.42, 1.62, .760), (.42, 1.62, .760), (.22, 1.84, .740), (.04, 1.16, 1.02)); N6 = ((0, 0, 1), (0, 0, 1), (.45, .3, .85), (.45, .3, .85), (0, .5, .85), (0, -.1, 1)); K = []; alt = ('a', (.440, 1.620, -.020), (.45, .85, 0), (.1, .1, 1), .06, ca(polo=(1.0, .2, -.4)))
    for i, t in enumerate(PAL):
        s = 1 if i % 2 else -1; pa_ = ('a', D6[i], (.12, .97, -.10), N6[i], .0, ca(polo=(1.0, -.4, -.2))); un = i % 2 == 0; g = GU(cadera=(.02, -.060, .040), giro=(0, -6*s, 0), torso=(3, -s*20, 0), cabeza=(-1, 0, 0), pieD=pie(.020, 0, .040, 14, 12), pieI=pie(-.150, .420 + .10*un, .180, 0, -40, 44, 0, 1), parpadoD=.42, parpadoI=.42, cenoD=6, cenoI=6, boca=5 + 5*(i % 2), viento=1.4, tela=(.4, 86), colaF=(1, 0, 0, 0), **(MA(pa_, alt) if s > 0 else MA(alt, pa_))); K += [(t, g), (t + .10, con(g, boca=2))]
    r = con(P0(), cadera=(0, -.090, 0), torso=(12, 0, 0), cabeza=(14, 0, 0), parpadoD=1, parpadoI=1, sonrie=(.6, .6), viento=.5, **MA(WAI(1.42, .55), WAI(1.42, .55))); a = GU(cadera=(0, -.160, -.020), torso=(0, 0, 0), **MA(WAI(), WAI()))
    return golpe('Mil_palmas', 2.30, [(.10, a)] + K + [(1.80, r), (2.04, r)], PAL, de='palmas', fx=lambda t, W, pos: junta({}, *[destello(W, pos, t, x - .02, 'D' if i % 2 else 'I', 1.3, .16, .04) for i, x in enumerate(PAL)]))

# ------------------------------------------------------------------------------ lo que hace cuando no pelea
def _victoria():
    """Subió de nivel: trompa arriba, tres rodillazos bailados y el saludo con las palmas."""
    a = con(P0(), cadera=(0, -.240, 0), giro=(10, 0, 0), torso=(16, 0, 0), sonrie=(1, 1), **MA(ALTA(1.2, .5, .25), ALTA(1.2, .5, .25))); U = ('p', (.330, 1.960, .200), (.1, .9, .3), (-.8, 0, -.3), ca(polo=(1.0, .2, .1)))
    g = con(P0(), raiz=(0, .400, 0), cadera=(0, .030, 0), giro=(-8, 0, 0), torso=(-10, 0, 0), cabeza=(-14, 0, 0), boca=32, feliz=1.0, sonrie=(1, 1), pieD=pie(.110, .420, -.160, 0, 14, 60, 0, 1), pieI=rod('I', .780, .560), viento=.9, colaF=(1, 0, 0, 0), **MA(U, U))
    k1 = con(P0(), cadera=(.03, -.05, 0), torso=(-2, 0, 6), sonrie=(1, 1), boca=12, feliz=1.0, pieI=pie(-.120, .500, .220, 0, -20, 40, 0, 1), **MA(U, JAR())); k2 = con(P0(), cadera=(-.03, -.05, 0), torso=(-2, 0, -6), sonrie=(1, 1), boca=12, feliz=1.0, pieD=pie(.120, .500, .220, 0, 20, 40, 0, 1), **MA(JAR(), U)); w = con(P0(), torso=(12, 0, 0), cabeza=(10, 0, 0), sonrie=(1, 1), feliz=1.0, **MA(WAI(1.40), WAI(1.40)))
    return claves([(0, P0()), (.18, a), (.40, g), (.54, con(g, raiz=(0, .340, 0))), (.70, con(a, feliz=1.0)), (.92, k1), (1.16, k2), (1.44, w), (1.68, w), (2.0, P0())])
def _saludo():
    """El wai: las palmas juntas a la nariz, una reverencia, y al subir un guiño."""
    s = con(P0(), cadera=(0, -.03, 0), giro=(0, 0, 0), torso=(-2, 0, 0), cabeza=(2, 0, 0), sonrie=(.8, .8), **MA(WAI(), WAI())); r = con(s, giro=(8, 0, 0), torso=(17, 0, 0), cabeza=(20, 0, 0), feliz=1.0, orejaD=(10, 10, 0), orejaI=(10, 10, 0), **MA(WAI(1.460, .560), WAI(1.460, .560))); g = con(s, parpadoI=1, cabeza=(-3, 0, el(8, -9)), sonrie=(1, 1), boca=9)
    return claves([(0, P0()), (.30, s), (.42, s), (.72, r), (1.04, r), (1.28, g), (1.54, g), (1.90, P0())])
def _orgullo():
    """Él muestra los brazos, primero uno y después los dos; ella se pone de costado y abre el pavo real."""
    B_ = ('p', (.560, 1.620, .060), (-.55, .80, .0), (-.2, .0, -.95), ca(polo=(1.0, -.15, .0)))
    if not ELLA: a = con(P0(), cadera=(.03, -.05, 0), giro=(-2, 12, 0), torso=(-6, 10, 3), cabeza=(-5, 14, 4), pieD=pie(.150, 0, .040, 0, 30), pieI=pie(-.130, 0, -.020, 0, -28), sonrie=(.6, 1), parpadoI=.6, **MA(B_, JAR())); b = con(a, giro=(-2, 0, 0), torso=(-9, 0, 0), cabeza=(-9, 0, 0), sonrie=(1, 1), grune=(.4, .4), boca=6, parpadoD=.35, parpadoI=.35, **MA(B_, B_))
    else: F1 = ('a', (.480, 1.720, .100), (.60, .70, -.1), (.1, .2, 1), .02, ca(polo=(1.0, .2, -.3))); F2 = ('a', (.620, 1.020, .180), (.90, .10, .2), (0, .3, 1), .02, ca(polo=(1.0, -.2, -.5))); a = con(P0(), cadera=(.045, -.05, 0), giro=(0, -26, -4), torso=(-7, -8, 8), cabeza=(-8, 30, -4), pieD=pie(.060, 0, .020, 0, 18), pieI=pie(-.060, 0, .200, 26, -10), sonrie=(.7, 1), parpadoD=.45, parpadoI=.45, **MA(F1, F2)); b = con(a, giro=(0, 20, 4), torso=(-7, 8, -8), cabeza=(-8, -24, 4), feliz=1.0, sonrie=(1, 1), cadera=(-.045, -.05, 0), **MA(F2, F1))
    def suma(p, t): k = tramo(t, .40, 2.40, .30, .30); w = math.sin(TAU*t*1.4); p['viento'][0] += 1.2*k*(1 + .3*w); mas(p, respira=2.0*k, manoD=mm(0, .022*k*w, 0), manoI=mm(0, .022*k*w*(t > 1.4), 0), cola=(0, 14*k*math.sin(TAU*t*.7), 14*k*math.sin(TAU*t*.7 + 1)))
    return claves([(0, P0()), (.22, con(P0(), cadera=(.02, -.12, 0), torso=(5, 0, 0))), (.50, a), (1.25, a), (1.52, b), (2.35, b), (GE.T_ORG, P0())], suma=suma)
def _enojo():
    """Un reto de siamés: el dedo que apunta, la pata que zapatea y un sermón a los gritos."""
    I_ = dict(cenoD=17, cenoI=17, parpadoD=.18, parpadoI=.18, sonrie=(-.4, -.4), grune=(.6, .6), orejaD=(-12, 24, -18), orejaI=(-12, 24, -18), eriza=.8); D1 = lambda y: ('a', (.200, y, .800), (-.05, .35, .95), (-.6, -.5, .2), .75, ca(polo=(1.0, -.6, -.2), pu=.9)); a = con(P0(), cadera=(0, -.05, .02), giro=(4, -8, 0), torso=(9, -8, 0), cabeza=(-2, 6, 0), **I_, **MA(D1(1.42), JAR())); r = con(a, torso=(-4, 0, 0), cabeza=(-14, 0, 0), boca=34, eriza=1.0, **MA(CARR(.52, .92, .02), CARR(.52, .92, .02)))
    def suma(p, t): k = tramo(t, .22, 1.24, .08, .10); w = abs(math.sin(TAU*t*1.9)); mas(p, manoD=mm(0, .10*k*w, .04*k*w)); habla(p, t, .24, 1.24, 1.3, 3.8); z = tramo(t, .22, 1.24, .05, .05)*abs(math.sin(TAU*t*1.9)); p['pieI'][:] = pie(-.060, .060*z, .02 + .040*z, 0, -22, -12*z) if k > .5 else p['pieI']; p['cola'][1] += 30*math.sin(TAU*t*2.4)*tramo(t, .2, 1.9, .15, .2); q = tramo(t, 1.34, 1.80, .06, .1); mas(p, cabeza=(1.6*q*math.sin(TAU*t*15), 0, 1.4*q*math.sin(TAU*t*12)))
    return claves([(0, P0()), (.22, a), (1.22, a), (1.36, r), (1.80, r), (GE.T_ENO, P0())], suma=suma)
def p_baile(t):
    """El baile en ronda del templo: rebota en las rodillas y las manos en flor suben una y baja la otra, girando la muñeca."""
    T_ = GE.T_BAI; g = TAU*t/T_; b = abs(math.sin(2*g)); s = math.sin(g); u = .5 + .5*math.sin(g + .2)
    def A(l, u): z = math.sin(2*g + (0 if l == 'D' else math.pi)); return H(l, ('a', (mz(.440, .560, u), mz(1.060, 1.700, u), mz(.440, .240, u)), (mz(.75, .45, u), mz(.20, .75, u) + .15*z, .45), (.15*z, mz(.95, .15, u), mz(.1, 1.0, u)), .05, ca(w='T', polo=(1.0, mz(-.4, .3, u), -.3))))
    return con(P0(), cadera=(.055*s, -.105 + .055*b, 0), giro=(2, 14*s, 3*s), torso=(-2, 8*s, -7*s), cabeza=(-3, -16*s, 8*s), feliz=float(.25 < t/T_ < .75), sonrie=(.9, 1), boca=4 + 5*b, manoD=A('D', u), manoI=A('I', 1 - u), pieD=pie(.080, .16*max(0, -s)*b, .060, 0, 22, 14*max(0, -s)*b), pieI=pie(-.080, .16*max(0, s)*b, .030, 0, -22, 14*max(0, s)*b), colaF=(1, 0, 0, 0), cola=(0, 24*s, 28*math.sin(g - .8)), orejaD=(-6*b, 0, 0), orejaI=(-6*b, 0, 0))
GE.p_baile = p_baile
T_COC, T_WAI, T_HAB = 4.40, 4.60, 4.00
COCO0 = 1.62                                                                                                              # cuándo parte el coco
def _coco():
    """Saca un coco, lo hace girar en un dedo, lo tira para arriba, lo parte de un codazo y se toma el agua de una mitad."""
    M_ = ('a', (.120, 1.250, .600), (-.30, .15, .92), (0, 1, .1), .25, ca(w='T', polo=(1.0, -.6, -.4))); a = con(P0(), cabeza=(6, -6, 0), torso=(3, -4, 0), sonrie=(.6, .9), **MA(JAR(), M_)); u = con(a, cabeza=(-24, 0, 0), cadera=(0, -.03, 0), torso=(-6, 0, 0), boca=6, **MA(('p', (.320, 1.420, .200), (-.6, .6, .3), (.2, .3, -.9), ca(polo=(1.0, .5, .2))), ('a', (.120, 1.360, .600), (-.2, .3, .92), (0, 1, .1), .1, ca(w='T', polo=(1.0, -.6, -.4)))))
    g = con(P0(), cadera=(0, -.130, .05), giro=(4, -16, 0), torso=(9, -28, 0), cabeza=(2, 8, 0), boca=18, **IRA, **MA(CODO(-.03, 1.33, .58), ('a', (.180, 1.180, .420), (-.2, .3, .92), (0, 1, .1), .2))); k = con(P0(), torso=(2, 0, 0), cabeza=(8, 0, 0), sonrie=(1, 1), boca=8, cejaD=.2, cejaI=.2, **MA(M_, M_)); d = con(k, cabeza=(-26, 0, 0), torso=(-8, 0, 0), feliz=1.0, boca=8, manoI=H('I', ('a', (.060, 1.560, .520), (-.45, .60, -.55), (.0, .4, .9), .35, ca(w='C', polo=(1.0, -.5, .1))))); f = con(k, cabeza=(-4, 0, 7), feliz=1.0, lengua=(.8, 0), boca=5)
    return claves([(0, P0()), (.30, a), (1.02, a), (1.20, u), (1.44, u), (COCO0, g), (1.82, con(g, boca=6)), (2.12, k), (2.42, k), (2.72, d), (3.36, d), (3.62, f), (3.98, f), (T_COC, P0())])
def fx_coco(t, W, pos):
    mI, mD = palma_c(W, pos, 'I', .105, .085), palma_c(W, pos, 'D', .085, .085); d = {}
    if .16 < t < 1.18: d['Coco'] = (mI + V(0, .02*suave((t - .16)/.2), 0), ry(9*max(0, t - .3)), 1.05*suave((t - .16)/.14))
    elif 1.18 <= t < COCO0: u = (t - 1.18)/(COCO0 - 1.18); d['Coco'] = (mz(fijo('coco', t, 1.18, mI), V(-.02, 1.36, .66), u) + V(0, 2.6*u*(1 - u), 0), rx(9*u), 1.05)
    elif t < 4.2:
        u = suave((t - COCO0)/.44); k = 1.05*(1 - suave((t - 4.04)/.12)); R = lambda sg: mezcla_giro(sg, u)
        for l, sg, m_ in (('A', 1, mD), ('B', -1, mI)): d['Coco' + l] = (mz(V(-.02, 1.36, .66), m_, u) + V(sg*.10*math.sin(math.pi*u), .34*math.sin(math.pi*u) + .062*u, .010), R(sg) if l == 'A' else (rx(-.9*suave((t - 2.45)/.25)*(1 - suave((t - 3.40)/.2))) @ R(sg)), k)
        q = (t - COCO0)/.5
        if 0 < q < 1:
            for i in range(3): s = (i - 1); d[f'Gota{i}'] = (V(-.02 + .55*s*q, 1.40 + .9*q - 1.7*q*q + .1*(i == 1), .66 + .2*q), rz(-s*1.2), .8*nace(q, .1, .3))
        d.update(chisp(V(-.02, 1.36, .70), t, COCO0 - .02, 'D', 1.4, .2))
    return d
def mezcla_giro(sg, u): return rz(-sg*math.pi/2*u)                                       # la cara blanca queda mirando arriba
def _wai_kru():
    """El baile de antes de la pelea: en una rodilla, tres remadas de brazos, un giro de muñecas y el saludo a su maestro."""
    R_ = lambda s, **k: con(P0(), **{**dict(cadera=(0, -.470, .02), giro=(0, 10*s, 0), torso=(3, 12*s, -5*s), cabeza=(-2, -8*s, 3*s), pieD=pie(.120, 0, .330, 0, 14), pieI=pie(-.110, .060, -.420, 62, -8), parpadoD=.6, parpadoI=.6, sonrie=(.5, .5)), **k}); A = ('a', (.620, 1.420, .180), (.85, .40, .1), (0, .1, 1), .03, ca(w='T', polo=(1.0, .2, -.3))); B_ = ('a', (.360, .980, .560), (.35, -.2, .9), (0, -1, 0), .05, ca(w='T', polo=(1.0, -.2, -.5))); w = R_(0, giro=(4, 0, 0), torso=(12, 0, 0), cabeza=(14, 0, 0), parpadoD=1, parpadoI=1, **MA(WAI(1.36), WAI(1.36)))
    fly = con(P0(), cadera=(.02, -.05, .02), giro=(18, 0, 0), torso=(10, 0, 0), cabeza=(-16, 0, 0), pieD=pie(.020, 0, .040, 0, 14), pieI=pie(-.080, .620, -.420, 0, -10, 70, 0, 1), sonrie=(.8, .8), parpadoD=.4, parpadoI=.4, viento=.6, **MA(A, A))
    return claves([(0, P0()), (.42, w), (.86, w), (1.28, R_(1, **MA(A, B_))), (1.76, R_(-1, **MA(B_, A))), (2.24, R_(1, **MA(A, B_))), (2.56, R_(0, **MA(B_, B_))), (3.00, fly), (3.60, con(fly, cabeza=(-14, 8, 4))), (3.90, con(P0(), cadera=(0, -.10, 0), torso=(10, 0, 0), cabeza=(8, 0, 0), feliz=1.0, sonrie=(1, 1), **MA(WAI(), WAI()))), (4.16, con(P0(), cadera=(0, -.05, 0), torso=(12, 0, 0), cabeza=(12, 0, 0), feliz=1.0, sonrie=(1, 1), **MA(WAI(), WAI()))), (T_WAI, P0())])
def _habla():
    """Te cuenta un drama larguísimo, con manos y todo, se queda esperando y, como nadie contesta, suspira."""
    a = con(P0(), cadera=(.02, -.03, 0), torso=(4, 6, 2), cabeza=(-6, 6, 4), cejaD=.1, cejaI=.1, sonrie=(.4, .4), **MA(('a', (.400, 1.260, .560), (.25, .45, .8), (-.2, .85, .2), .15), JAR())); b = con(a, torso=(6, -8, -3), cabeza=(-4, -8, -5), **MA(('a', (.500, 1.150, .480), (.5, .1, .85), (-.1, .95, .1), .1), ('a', (.420, 1.300, .540), (.25, .45, .8), (-.2, .85, .2), .15))); c = con(a, torso=(-6, 0, 0), cabeza=(-20, 0, 0), parpadoD=.9, parpadoI=.9, **MA(('a', (.180, 1.840, .420), (-.75, .45, -.3), (.1, -.2, -.95), .1, ca(w='C', polo=(1.0, .2, .2))), JAR())); w = con(P0(), cabeza=(4, 0, 12), torso=(6, 0, 0), cejaD=.3, cejaI=.05, parpadoD=-.05, parpadoI=.1, orejaD=(-8, -4, 0), orejaI=(-8, -4, 0)); z = con(P0(), cabeza=(10, 0, -4), torso=(8, 0, 0), cadera=(0, -.06, 0), parpadoD=.6, parpadoI=.6, sonrie=(-.4, -.4), boca=5, orejaD=(8, 26, 0), orejaI=(8, 26, 0), respira=-1.0)
    def suma(p, t): habla(p, t, .30, 1.42, 1.3, 3.1); habla(p, t, 1.60, 2.30, 1.6, 1.4); k = tramo(t, .3, 1.4, .1, .1); mas(p, manoD=mm(0, .05*k*math.sin(TAU*t*2.6), 0), manoI=mm(0, .05*k*math.sin(TAU*t*2.6 + 2)*(.8 < t < 1.5), 0))
    return claves([(0, P0()), (.30, a), (.80, a), (1.02, b), (1.44, b), (1.66, c), (2.28, c), (2.52, w), (3.02, w), (3.28, z), (3.64, z), (T_HAB, P0())], suma=suma)
def SEN(**k):
    """Sentado de costado como en el templo, las piernas dobladas y las manos en la falda."""
    m_ = ('a', (.130, .520, .420), (-.75, -.35, .55), (0, -.95, .2), .15, ca(polo=(1.0, .0, -.6))); return LI(**{**dict(cadera=(0, -.560, -.060), giro=(0, 0, 0), torso=(2, 0, 0), cabeza=(-1, 0, 0), pieD=pie(-.210, .555, .300, 0, -64, 0, 0, 1), pieI=pie(.210, .580, .400, 0, 64, 0, 0, 1), colaF=(0, 0, 1, 0), sonrie=(.5, .7), parpadoD=.20, parpadoI=.20, tela=(.2, 88), **MA(m_, ('a', (.450, .420, .320), (.30, -.20, .93), (0, -1, .1), .15, ca(polo=(1.0, .0, -.6))))), **k})
GE.SEN = SEN

HABILIDADES = (rafaga_de_punos, patada_voladora, codazo, cien_golpes, puno_del_dragon, torbellino, paso_del_viento, palmada_de_aire, remolino, tornado, meditacion, palma_interior, toque_vital, explosion_de_chi, mil_palmas)
CORTAS = tuple(f.__name__ for f in HABILIDADES)
def abre(f, d=.07, y=0.0, z=.05):
    """Los puños de elefante abultan más que las dagas: en los gestos que vienen del ladrón los brazos van un poco más abiertos."""
    def g(t):
        p = f(t); k = lambda n: 1.0
        for l, sg in (('D', 1), ('I', -1)): p['mano' + l][0] += sg*d; p['mano' + l][1] += y; p['mano' + l][2] += z
        return p
    return g
def alza(f, y):
    """Los bombachos son gordos: arrodillado o muy agachado, la cadera va un poco más arriba para que la tela no se hunda en el piso."""
    def g(t): p = f(t); p['cadera'] = tuple(np.array(p['cadera'], float) + np.array((0, y, 0))); return p
    return g
SUBE = dict(Puno_del_dragon=.07)
ABRE = dict(Aturdido_loop=(.16, 0, .17), Herido_loop=(.12, 0, .16), Tristeza=(.16, 0, .24), Risa=(.08, 0, .17), Impacto_fuerte=(.12, 0, .15), Cae=(.10, .20, .04), Caido_loop=(.10, .24, 0), Levanta=(.17, .14, .13), Coco=(.0, .0, .03), Ataque1=(.04, 0, .05), Ataque3=(.06, 0, .06), Rafaga_de_punos=(.04, 0, .05), Cien_golpes=(.05, 0, .06), Paso_del_viento=(.08, 0, .07), Palma_interior=(.08, -.08, .07), Palmada_de_aire=(.05, -.07, .05), Remolino=(.07, 0, .04), Patada_voladora=(.06, 0, .05), Explosion_de_chi=(.05, 0, .06), Mil_palmas=(.04, 0, .05), Orgullo=(.04, 0, .05))
MK._victoria, MK._saludo, MK._orgullo = _victoria, _saludo, _orgullo
def lista():
    MK.HABILIDADES = HABILIDADES; MK.p_idle, MK.p_guardia, MK.p_caminar, MK.p_correr = p_idle, p_guardia, p_caminar, p_correr; MK.T_IDLE, MK.T_GUA = T_IDLE, T_GUA; MK._ataque1, MK._ataque2, MK._ataque3 = _ataque1, _ataque2, _ataque3; FX = dict(Ataque1=fx_a1, Ataque2=fx_a2, Ataque3=fx_a3, Coco=None)
    L = []
    for q in MK.lista():
        q = list(q)
        if q[0] in ('Taichi', 'Practica'): continue
        if q[0] in FX: q[3] = FX[q[0]]
        if q[0] == 'Enojo': q[2], q[3] = _enojo(), lambda t, W, pos: {n: v for n, v in GE.fx_enojo(t, W, pos).items() if n == 'Vena'}
        if q[0] == 'Baile_loop': q[2] = p_baile
        if q[0] in ABRE and q[0] in ('Aturdido_loop', 'Caido_loop', 'Herido_loop'): q[2] = abre(q[2], *ABRE[q[0]])
        elif q[0] in ABRE: q[2] = (lambda f, T, a, e0, e1: (lambda t: abre(f, *[x*min(suave(t/.15) if e0 else 1, suave((T - t)/.15) if e1 else 1) for x in a])(t)))(q[2], q[1], ABRE[q[0]], True, q[0] != 'Cae')
        if q[0] == 'Levanta': q[2] = (lambda f0, f: (lambda t: abre(f0, *[x*(1 - suave(t/.15)) for x in ABRE['Caido_loop']])(t)))(q[2], None)
        if q[0] in SUBE: q[2] = (lambda f, T, y: (lambda t: alza(f, y*min(suave(t/.2), suave((T - t)/.2)))(t)))(q[2], q[1], SUBE[q[0]])
        L.append(tuple(q))
    II = ('I', 'I'); return L + [('Coco', T_COC, _coco(), fx_coco, 30, II), ('Wai_kru', T_WAI, (lambda f: (lambda t: alza(f, .07*min(suave(t/.4), suave((T_WAI - t)/.4)))(t)))(_wai_kru()), None, 30, II), ('Habla', T_HAB, _habla(), None, 30, II)]
def clips(e, R): MK.lista, vieja = lista_, MK.lista; r = MK.clips(e, R); MK.lista = vieja; return r
def lista_(): MK.lista = _VIEJA; return lista()
_VIEJA = MK.lista
C.clips = clips
def parpadea(p):
    """El párpado, al bajar, se levanta un poquito (hasta 3,5 %) para pasar por encima de la pupila y su brillo: con ojos tan grandes se asomaban. La pupila no se achica: al entrar en el ojo dejaba un cuadro con los ojos en blanco."""
    for l in 'DI':
        if 'Parpado' + l not in p or 'Pupila' + l not in p: continue
        a = math.degrees(math.acos(max(-1, min(1, (np.trace(np.asarray(p['Parpado' + l]['r'], float)) - 1)/2)))); k = suave((a - 15)/25)
        p['Parpado' + l]['s'] = np.ones(3)*(1 + .035*k); p['Pupila' + l]['s'] = np.asarray(p['Ojo' + l].get('s', 1.0), float)*np.ones(3)
    return p
def animar(m, *a, **k):
    r = C.animar(m, *a, **k); m.clips[:] = [(c[0], c[1], (lambda g: (lambda t: parpadea(g(t))))(c[2]), *c[3:]) for c in m.clips]; return r
preparar = C.preparar
