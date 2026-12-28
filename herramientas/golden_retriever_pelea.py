"""El Golden Retriever jugable, peleando de Chamán: la seguidilla (coscorrón, revés y remate con la cabeza tallada del bastón), los manotazos cuando no lleva arma, una
animación para cada habilidad y lo que le pasa cuando le pegan.

Los segundos salen del juego (lanzador.gd, golpe_arma.gd): el golpe normal entra a los 0,32 s. La magia sale en el acto, así que el gesto tiene que llegar enseguida: la mayoría
a los 0,18; Raíces atrapantes a los 0,30; Furia del roble a los 0,40; Tormenta del espíritu y Bosque vivo a los 0,60. Canta es lo que hace mientras carga (Toque sanador).
Todos salen de Guardia y vuelven a Guardia. Pega sin maldad: con el bastón, en la cabeza y para adelante. Para curar se le ablanda la cara: el brillo de los ojos crece.
"""
from golden_retriever_clips import *
import golden_retriever_clips as C

TG = .80                                                                                                                # lo que dura un golpe normal
TIERNO = dict(boca=7, lengua=(0, 0), sonrie=(1, 1), parpB=(.55, .55), cejaD=.07, cejaI=.07, cenoD=-7, cenoI=-7, parpadoD=.08, parpadoI=.08, pupila=1.0)
FUERZA = dict(cenoD=17, cenoI=17, cejaD=-.03, cejaI=-.03, parpadoD=.24, parpadoI=.24, grune=(.55, .55), sonrie=(0, 0))

# ------------------------------------------------------------------------------ lo que suelta la magia: hojas, gotas, flores y huellas (de dos en dos, no se pisan)
def hojas(t, t0, c, n=6, r=1.0, dura=.80, base=0, sem=5, sube=.5):
    """Hojas que saltan girando y caen planeando."""
    d = {}; az = random.Random(sem)
    for i in range(n):
        g, v, y, dl = TAU*(i + az.uniform(-.3, .3))/n, az.uniform(.45, 1.0), az.uniform(.4, 1.0), az.uniform(0, .08); u = (t - t0 - dl)/dura
        if 0 < u < 1: q = 1 - (1 - u)**2; d[f'HojaF{base + i}'] = (np.asarray(c, float) + V(math.sin(g + 1.2*u)*v*r*q, (sube*y*u*2.6 - 1.9*sube*u*u)*r, math.cos(g + 1.2*u)*v*r*q), ry(g + 4*u) @ rx(3*u + i) @ rz(5*u + i), 1.9*nace(u, .10, .35))
    return d
def gotas(t, t0, c, n=10, r=1.0, dura=.55, sem=8, alto=1.0, hacia=(0, 0, 0)):
    """Agua que salta: cada gota apunta hacia donde va."""
    d = {}; az = random.Random(sem); h = np.asarray(hacia, float)
    for i in range(n):
        g, v, y, dl = TAU*(i + az.uniform(-.3, .3))/n, az.uniform(.30, .95), az.uniform(.55, 1.15), az.uniform(0, .06); u = (t - t0 - dl)/dura
        if 0 < u < 1: ve = V(math.sin(g)*v*r, (y*2.6 - 5.2*y*u)*r*alto, math.cos(g)*v*r) + h; d[f'Salpica{i}'] = (np.asarray(c, float) + V(math.sin(g)*v*r*u, max(.0, (y*2.6*u - 2.6*y*u*u)*r*alto), math.cos(g)*v*r*u) + h*u, lleva(Z_, uni(ve + V(1e-4, 0, 0))), 2.2*nace(u, .08, .35))
    return d
def ronda(t, a, b, c, n=6, r=.40, vel=1.3, alto=.0, base=0, e=1.7, nom='HojaF'):
    """Hojas que dan vueltas alrededor de algo entre los segundos a y b."""
    k = tramo(t, a, b, .12, .16)
    if k < .02: return {}
    return {f'{nom}{base + i}': (np.asarray(c, float) + V(math.cos(g)*r, alto*math.sin(2*g + i), math.sin(g)*r), ry(-g) @ rz(.6), e*k) for i in range(n) for g in (TAU*(t*vel + i/n),)}
def flores(t, t0, c, n=4, r=.22, dura=.9, base=0, alto=0.0):
    """Flores que se abren alrededor de algo."""
    d = {}
    for i in range(n):
        u = (t - t0 - .05*i)/dura; g = TAU*(i/n + .13)
        if 0 < u < 1: d[f'Flor{base + i}'] = (np.asarray(c, float) + V(math.cos(g)*r, alto*(i % 2) + .10*u, math.sin(g)*r), ry(-g + 1.4*u) @ rz(-.4), 1.9*nace(u, .16, .30)*(1 + .25*campana(u, .14, .10)))
    return d
def en_bas(W, pos, u=1.05, x=0.0): return en_hoja(W, pos, u, x)                                                         # la cabeza tallada del bastón
def al_suelo(x): return np.asarray(x, float)*V(1, 0, 1) + V(0, .04, 0)

# ------------------------------------------------------------------------------ la seguidilla
def _ataque1():
    """El coscorrón: la cabeza tallada baja de atrás del hombro."""
    a = GU(cadera=(-.045, -.120, -.070), giro=(-3, -42, 0), torso=(-7, -18, 7), cabeza=(2, 30, -4), pieD=pie(.045, 0, .215, 0, 6), pieI=pie(-.080, 0, -.215, 0, -48), manoD=palma('D', (.560, 1.120, .420), (.30, .60, .74), (-.5, -.2, .8), .3, 'T'), **espada((-.560, 1.420, -.110), (-.30, .80, -.52), (.3, .5, .8), d=(.20, .60, .60), polo=(1.0, .10, -.5)), grune=(.3, .3))
    b = GU(cadera=(-.010, -.130, .020), giro=(6, -16, 0), torso=(9, -6, 2), cabeza=(3, 12, 0), pieD=pie(.050, 0, .285, 0, 10), pieI=pie(-.080, 0, -.200, 24, -36), manoD=palma('D', (.640, 1.010, .260), (.50, .20, .84), (-.3, -.8, .3), .3, 'T'), **espada((-.420, 1.420, .350), (-.18, .86, .47), (.1, -.5, .9), d=(.45, .30, .85), polo=(1.0, .05, -.55)), grune=(.7, .7), boca=9)
    g = GU(cadera=(.030, -.180, .085), giro=(10, 14, 0), torso=(15, 15, -4), cabeza=(4, -10, 2), pieD=pie(.050, 0, .325, 0, 12), pieI=pie(-.075, 0, -.190, 46, -30), manoD=palma('D', (.700, .900, -.080), (.75, -.30, .30), (0, -.9, .3), .3, 'T'), **espada((-.180, 1.030, .610), (.10, -.02, .99), (.10, -1, 0), d=(.45, -.45, .30), polo=(1.0, -.30, -.45)), grune=(.8, .8), boca=18)
    h = con(g, cadera=(.038, -.205, .095), giro=(13, 20, 0), torso=(20, 20, -5), **espada((-.080, .890, .590), (.22, -.36, .90), (.1, -.9, -.4), d=(.55, -.45, .30), polo=(1.0, -.30, -.45)), boca=9)
    s = con(h, cadera=(.035, -.190, .080), torso=(18, 20, -5), boca=4, grune=(.2, .2)); r = GU(cadera=(.005, -.125, .010), giro=(6, -8, 0), torso=(10, 4, 0), **espada((-.360, 1.000, .500), (-.18, .66, .73), (.2, -.5, .8), d=(.40, -.1, .8), polo=(1.0, -.3, -.5)))
    return claves([(0, G0()), (.150, a), (.245, b), (.325, g), (.390, h), (.500, s), (.660, r), (TG, G0())])
def _ataque2():
    """El revés: el bastón cruza de izquierda a derecha, y él con todo el giro detrás."""
    a = GU(cadera=(.030, -.130, -.030), giro=(3, 26, 0), torso=(6, 30, -5), cabeza=(2, -36, 3), pieD=pie(.060, 0, .190, 0, 16), pieI=pie(-.080, 0, -.170, 0, -30), manoD=palma('D', (.700, .960, -.060), (.70, -.10, .50), (0, -.9, .3), .3, 'T'), **espada((.060, 1.020, .500), (.80, .42, -.10), (.2, 0, 1), d=(.60, .10, .50), polo=(1.0, -.2, -.3)), grune=(.3, .3))
    b = GU(cadera=(.010, -.150, .030), giro=(6, 4, 0), torso=(9, 6, -3), cabeza=(3, -8, 1), pieD=pie(.050, 0, .260, 0, 12), pieI=pie(-.075, 0, -.180, 20, -28), manoD=palma('D', (.720, 1.000, .100), (.75, .05, .55), (0, -.9, .3), .3, 'T'), **espada((-.040, 1.050, .620), (.62, .22, .75), (-.7, 0, .6), d=(.40, -.05, .85), polo=(1.0, -.25, -.4)), grune=(.7, .7), boca=9)
    g = GU(cadera=(-.030, -.165, .070), giro=(8, -20, 0), torso=(10, -20, 4), cabeza=(3, 20, -2), pieD=pie(.050, 0, .320, 0, 8), pieI=pie(-.080, 0, -.195, 42, -36), manoD=palma('D', (.640, 1.120, .300), (.55, .55, .60), (-.4, -.2, .8), .25, 'T'), **espada((-.350, 1.070, .620), (-.06, .08, .99), (-1, 0, 0), d=(.40, -.10, .85), polo=(1.0, -.25, -.45)), grune=(.8, .8), boca=18)
    h = con(g, giro=(6, -32, 0), torso=(8, -30, 5), cabeza=(3, 30, -3), **espada((-.560, 1.090, .380), (-.80, .16, .56), (-.6, 0, -.8), d=(-.05, -.05, 1), polo=(1.0, -.2, -.5)), boca=9)
    r = GU(cadera=(0, -.120, .010), giro=(5, -26, 0), torso=(8, -10, 0), cabeza=(1, 10, -2), **espada((-.560, 1.060, .420), (-.42, .82, .36), (.1, 0, 1), polo=(1.0, -.3, -.55)))
    return claves([(0, G0()), (.160, a), (.245, b), (.325, g), (.400, h), (.500, con(h, boca=4, grune=(.2, .2))), (.660, r), (TG, G0())])
def _ataque3():
    """El remate: salta, y la cabeza tallada muerde el suelo a dos manos."""
    D2 = dict(u2=-.330, ug=.020)
    a = GU(raiz=(0, .060, 0), cadera=(-.020, .010, -.050), giro=(-9, -24, 0), torso=(-14, -12, 5), cabeza=(8, 16, -2), pieD=pie(.045, .110, .170, 0, 10, 10), pieI=pie(-.080, .030, -.180, 26, -40), **espada((-.330, 1.640, .060), (-.12, .74, -.66), (.1, .6, .8), polo=(1.0, .25, -.35), polo2=(1.0, .2, -.2), d=(.15, .80, .50), d2=(-.2, .8, .5), **D2), grune=(.6, .6), boca=12, gola=.2, orejaD=(0, 12, 0), orejaI=(0, 12, 0))
    b = GU(raiz=(0, .075, .045), cadera=(0, -.040, .040), giro=(8, -8, 0), torso=(12, -4, 0), cabeza=(6, 4, 0), pieD=pie(.050, .040, .310, 0, 10, -8), pieI=pie(-.080, .010, -.180, 30, -34), **espada((-.220, 1.500, .420), (-.06, .80, .60), (0, -.6, .8), polo=(1.0, .10, -.4), polo2=(1.0, .1, -.3), d=(.25, .35, .90), d2=(-.3, .3, .9), **D2), grune=(.9, .9), boca=20, gola=.25)
    g = GU(raiz=(0, 0, .060), cadera=(.005, -.235, .070), giro=(17, 4, 0), torso=(26, 4, 0), cabeza=(6, 0, 0), pieD=pie(.055, 0, .350, 0, 12), pieI=pie(-.080, 0, -.190, 46, -30), **espada((-.120, .840, .660), (.06, -.44, .90), (0, -.9, -.42), polo=(1.0, -.25, -.45), polo2=(1.0, -.4, -.3), d=(.30, -.40, .60), d2=(-.3, -.4, .6), **D2), grune=(1, 1), boca=26, gola=.35, orejaD=(0, -40, 0), orejaI=(0, -40, 0))
    h = con(g, cadera=(.005, -.270, .080), giro=(21, 4, 0), torso=(31, 4, 0), **espada((-.110, .760, .640), (.06, -.58, .81), (0, -.8, -.58), polo=(1.0, -.25, -.45), polo2=(1.0, -.4, -.3), d=(.30, -.45, .55), d2=(-.3, -.4, .6), **D2), boca=14, orejaD=(0, 6, 0), orejaI=(0, 6, 0)); s = con(h, cadera=(.005, -.255, .070), torso=(29, 4, 0), boca=5, grune=(.3, .3)); r = GU(cadera=(0, -.140, .020), giro=(9, -8, 0), torso=(14, 0, 0), **espada((-.330, .980, .520), (-.16, .60, .78), (.1, -.6, .8), d=(.40, -.1, .8), polo=(1.0, -.3, -.5)))
    return claves([(0, G0()), (.150, a), (.255, b), (.325, g), (.375, h), (.500, s), (.660, r), (TG, G0())])
def fx_ataque3(t, W, pos): c = fijo('a3', t, .350, al_suelo(en_bas(W, pos))); return junta(polvo(t, .345, c, 6, .8, .42, base=0, abre=.5), hojas(t, .335, c, 6, .8, .60))
def _manotazo(l):
    """Un manotazo de cachorro que juega, con la palma abierta."""
    sg = 1 if l == 'D' else -1; o = 'I' if l == 'D' else 'D'; gd = {'mano' + o: puño(o, (-sg*.250, 1.160, .540), (sg*.25, .55, -.80), (sg*.20, .80, .52), 'T', polo=(1.0, -.7, -.2))}; pp = lambda c, d, n, ci=.30, po=(1.0, .1, -.4): {'mano' + l: palma(l, c, d, n, ci, 'R', polo=po, pulgar=.3)}
    a = GL(cadera=(sg*-.020, -.120, -.040), giro=(0, -10 + sg*22, 0), torso=(-3, sg*22, sg*-6), cabeza=(3, -sg*20, 0), **pp((sg*.660, 1.500, .140), (sg*.10, .85, .50), (0, -.4, 1), po=(1.0, .1, -.5)), **gd, grune=(.3, .3)); g = GL(cadera=(sg*.030, -.175, .090), giro=(10, -10 - sg*14, 0), torso=(14, -sg*22, sg*4), cabeza=(5, sg*14, 0), pieD=pie(.050, 0, .280, 0, 10), pieI=pie(-.080, 0, -.190, 40, -32), **pp((sg*.030, 1.040, .760), (-sg*.35, -.30, .88), (-sg*.5, -.75, -.3), .40), **gd, grune=(.8, .8), boca=16); s = con(g, torso=(15, -sg*26, sg*4), **pp((-sg*.220, .860, .640), (-sg*.75, -.45, .40), (-sg*.3, -.6, -.7), .4), boca=8); return a, g, s
def _manotazos(orden): (a1, g1, s1), (a2, g2, s2) = _manotazo(orden[0]), _manotazo(orden[1]); return claves([(0, GL0()), (.085, a1), (.165, g1), (.230, s1), (.400, a2), (.520, g2), (.585, s2), (TG, GL0())])

# ------------------------------------------------------------------------------ cargar una habilidad
T_CAN = 1.20
def CAN(**k): return GU(**{**dict(cadera=(0, -.060, 0), giro=(2, -6, 0), torso=(0, 0, 0), cabeza=(8, 0, 0), parpadoD=.90, parpadoI=.90, cenoD=-3, cenoI=-3, cejaD=.03, cejaI=.03, boca=0, sonrie=(.5, .5), pieD=pie(.055, 0, .090, 0, 18), pieI=pie(-.060, 0, -.090, 0, -26), viento=.6, cola=(8, 0, 0), manoD=palma('D', (.185, 1.120, .580), (-.30, .72, .62), (-.55, .45, -.70), .34, 'T', polo=(1.0, -.8, -.2)), **espada((-.560, 1.020, .400), (-.03, 1, .03), (.4, 0, 1), polo=(1.0, -.35, -.55))), **k})
def p_canta(t):
    """Cierra los ojos y junta la magia en la palma: hojas y agua le dan vueltas."""
    T = T_CAN; a = TAU*t/T; w = math.sin(a); p = CAN(); mas(p, cadera=(0, .010*w, 0), torso=(-1.4*w, 0, .8*math.cos(a)), cabeza=(1.4*w, 0, 2.0*math.cos(a)), respira=.8*w, manoD=mm(.008*math.cos(a), .022*w, .006*w), manoI=mm(0, .006*w, 0), gola=.10 + .05*w, cola=(3*w, 11*math.cos(a), 0), orejaD=(0, -8 - 6*w, 0), orejaI=(0, -8 + 6*w, 0)); return p
def fx_canta(t, W, pos): c = palma_c(W, pos, 'D') + V(-.02, .14, .06); return {**{f'HojaF{i}': (c + V(math.cos(g)*.21, .05*math.sin(2*g), math.sin(g)*.21), ry(-g) @ rz(.6), 1.5) for i in range(3) for g in (TAU*(t/T_CAN + i/3),)}, **{f'Salpica{i}': (c + V(math.cos(g)*.13, .10*math.sin(g), math.sin(g)*.13), lleva(Z_, uni(V(-math.sin(g), .5*math.cos(g), math.cos(g)))), 1.7) for i in range(4) for g in (-TAU*(t/T_CAN + i/4),)}}

# ------------------------------------------------------------------------------ tótem: curar y proteger
T_TOT = 1.15
def _totem():
    """Llama a la tierra: levanta el bastón a dos manos y lo clava. ¡Toc! El suelo contesta."""
    D2 = dict(u2=-.300, ug=.040); a = GU(raiz=(0, .035, 0), cadera=(0, .000, -.020), giro=(-4, -8, 0), torso=(-10, 0, 0), cabeza=(-8, 0, 0), pieD=pie(.070, .060, .120, 0, 18, 10), pieI=pie(-.075, .020, -.110, 16, -28), **espada((-.130, 1.420, .420), (-.02, 1, .02), (.2, 0, 1), polo=(1.0, -.1, -.4), polo2=(1.0, -.1, -.3), **D2), boca=10, sonrie=(.5, .5))
    g = GU(cadera=(0, -.175, .010), giro=(9, -4, 0), torso=(12, 0, 0), cabeza=(-4, 0, 0), pieD=pie(.080, 0, .140, 0, 20), pieI=pie(-.085, 0, -.100, 0, -28), **espada((-.120, .945, .560), (0, 1, .02), (.1, 0, 1), polo=(1.0, -.4, -.5), polo2=(1.0, -.4, -.4), **D2), boca=22, sonrie=(.8, .8), gola=.25, orejaD=(0, 12, 0), orejaI=(0, 12, 0), **{k: v for k, v in TIERNO.items() if k not in ('boca', 'sonrie')})
    up = con(g, cadera=(0, -.060, 0), giro=(2, -6, 0), torso=(-4, 0, 0), cabeza=(-9, 0, 5), boca=16, lengua=(.5, .4), sonrie=(1, 1), gola=.05, orejaD=(0, 0, 0), orejaI=(0, 0, 0)); return claves([(0, G0()), (.095, a), (.185, g), (.300, con(g, cadera=(0, -.150, .005), torso=(9, 0, 0))), (.520, up), (.800, con(up, cabeza=(-9, 0, -4))), (T_TOT, G0())])
def fx_totem(t, W, pos): c = V(-.12, .04, .56); return junta(polvo(t, .180, c, 6, .8, .45, base=0, abre=.5), hojas(t, .185, c, 6, .95, .85, sube=.7), flores(t, .24, c + V(0, .05, 0), 5, .26, .80))
T_TOQ = 1.05
def _toque():
    """Alarga la patita y la apoya en el aire, donde está el amigo. La cara, toda ternura."""
    a = GU(cadera=(-.010, -.090, -.035), giro=(2, -22, 0), torso=(-2, -8, 0), cabeza=(2, 18, -6), manoD=palma('D', (.360, 1.120, .420), (-.05, .80, .60), (-.3, .1, .95), .3, 'T', polo=(1.0, -.6, -.3)), **TIERNO); g = GU(cadera=(.010, -.110, .070), giro=(7, -12, 0), torso=(8, -14, 0), cabeza=(-2, 18, 9), pieD=pie(.055, 0, .290, 0, 12), pieI=pie(-.075, 0, -.185, 30, -30), manoD=palma('D', (.300, 1.260, .860), (.05, .72, .69), (0, -.25, .97), .02, 'R', polo=(1.0, -.5, -.2)), **espada((-.560, 1.040, .360), (-.30, .92, .24), (.3, 0, 1), polo=(1.0, -.3, -.55)), **TIERNO)
    def suma(p, t): k = tramo(t, .18, .80, .06, .15); mas(p, manoD=mm(0, .010*k*math.sin(TAU*t*2.4), .012*k*math.sin(TAU*t*2.4 + 1))); menea(p, t, .8*k, 2.8, 26, 2)
    return claves([(0, G0()), (.085, a), (.185, g), (.62, con(g, feliz=1.0, cabeza=(-3, 14, 12))), (.76, g), (T_TOQ, G0())], suma=suma)
def fx_toque(t, W, pos): c = palma_c(W, pos, 'D') + V(0, .02, .10); u = (t - .17)/.75; return junta(ronda(t, .16, .90, c, 6, .24, 1.5, .06, e=1.5), {f'HuellaL{i}': (c + V(0, .05*i, .10 + .24*i*u), rx(math.pi/2), (1.5 + .7*u)*nace(u - .10*i, .12, .4)) for i in range(2) if 0 < u - .10*i < 1})
T_SEM = 1.10
def _semilla():
    """Guarda la semilla entre las manos, le dice algo y la lanza por abajo, para que sea fácil de atajar."""
    a = GU(cadera=(0, -.130, -.050), giro=(6, -18, 0), torso=(12, -12, 0), cabeza=(12, 12, 0), manoD=palma('D', (.480, .720, -.060), (.10, -.55, -.83), (.1, .85, -.5), .5, 'R', polo=(1.0, .0, -.8)), **TIERNO); g = GU(cadera=(.010, -.070, .060), giro=(1, -6, 0), torso=(-3, -10, 0), cabeza=(-8, 12, 5), pieD=pie(.055, 0, .260, 0, 12), pieI=pie(-.075, 0, -.185, 30, -30), manoD=palma('D', (.330, 1.320, .720), (.02, .78, .62), (0, .55, -.8), .0, 'R', polo=(1.0, -.6, -.3)), **espada((-.560, 1.040, .360), (-.30, .92, .24), (.3, 0, 1), polo=(1.0, -.3, -.55)), **{**TIERNO, 'boca': 16})
    def suma(p, t): menea(p, t, tramo(t, .2, .9, .1, .15), 2.8, 26, 2)
    return claves([(0, G0()), (.095, a), (.190, g), (.330, con(g, manoD=palma('D', (.380, 1.440, .620), (.05, .95, .30), (0, .3, -.95), .0, 'R', polo=(1.0, -.6, -.3)))), (.66, con(g, cabeza=(-9, 12, -4), lengua=(.6, .4))), (T_SEM, G0())], suma=suma)
def fx_semilla(t, W, pos): return hojas(t, .17, V(.33, 1.36, .78), 4, .45, .60, sube=.4)
T_CIR = 1.45
def _circulo():
    """Dibuja el círculo: da una vuelta entera con la punta del bastón rozando el suelo, y cierra con un golpecito."""
    B = lambda ex, ez, q: espada(q, (-ex, .62, -ez), (.3, 0, 1), d=(0, -.8, .5), polo=(1.0, -.2, -.6)); a = GU(cadera=(0, -.150, 0), giro=(6, 0, 0), torso=(9, -16, 0), cabeza=(4, 12, 0), pieD=pie(.080, 0, .080, 0, 24), pieI=pie(-.090, 0, -.060, 0, -28), manoD=palma('D', (.760, 1.180, .120), (.92, .35, .10), (0, -.4, .9), .05, 'T', polo=(1.0, -.3, -.4)), **B(-.62, .48, (-.560, 1.000, .300)), **{**TIERNO, 'boca': 10})
    g = con(a, raiz_g=(0, 180, 0), pieD=pie(.080, .060, .060, 20, 24), pieI=pie(-.090, 0, -.060, 26, -28)); g2 = con(a, raiz_g=(0, 360, 0)); f = GU(raiz_g=(0, 360, 0), cadera=(0, -.050, 0), giro=(0, -6, 0), torso=(-6, 0, 0), cabeza=(-8, 0, 6), manoD=palma('D', (.620, 1.420, .380), (.35, .90, .25), (0, -.3, .95), .05, 'T'), **espada((-.600, 1.030, .330), (-.06, 1, .02), (.3, 0, 1), polo=(1.0, -.3, -.55)), **{**TIERNO, 'boca': 18, 'lengua': (.6, .4)})
    return claves([(0, G0()), (.090, a), (.330, g), (.560, g2), (.760, f), (1.05, f), (T_CIR, GU_360())])
def GU_360(): p = G0(); p['raiz_g'][1] = 360; return p
def fx_circulo(t, W, pos):
    d = {}
    for i in range(6): g = TAU*(i/6) + .4; u = (t - .10 - .078*i)/(1.20 - .078*i); d.update({f'HuellaL{i}': (V(math.sin(g)*.92, .03, math.cos(g)*.92), ry(g), 1.7*nace(u, .10, .25))} if 0 < u < 1 else {})
    return junta(d, hojas(t, .56, V(0, .1, 0), 6, 1.2, .8, sube=.8))
T_ESP = 2.00
def _espiritu():
    """La grande: planta el bastón, echa la cabeza atrás y aúlla con todo el corazón. Allá arriba, alguien contesta."""
    a = GU(cadera=(0, -.190, 0), giro=(12, 0, 0), torso=(18, 0, 0), cabeza=(16, 0, 0), pieD=pie(.080, 0, .100, 0, 20), pieI=pie(-.085, 0, -.090, 0, -28), manoD=palma('D', (.240, 1.000, .480), (-.5, .5, .7), (-.7, .2, -.6), .4, 'T', polo=(1.0, -.6, -.2)), **espada((-.480, .960, .380), (-.02, 1, .02), (.4, 0, 1), polo=(1.0, -.4, -.5)), parpadoD=1, parpadoI=1)
    g = GU(cadera=(0, -.020, .030), giro=(-3, 0, 0), torso=(-13, 0, 0), cabeza=(-34, 0, 0), pieD=pie(.080, 0, .100, 12, 20), pieI=pie(-.085, 0, -.090, 12, -28), manoD=palma('D', (.800, 1.480, .260), (.60, .78, .15), (-.1, .3, .95), .0, 'T', polo=(1.0, -.2, -.3)), **espada((-.560, 1.420, .300), (-.16, .98, .06), (.4, 0, 1), polo=(1.0, -.1, -.4)), asoma=(.030, .035), boca=26, sonrie=(-.5, -.5), parpadoD=.95, parpadoI=.95, cenoD=-12, cenoI=-12, cejaD=.08, cejaI=.08, grune=(0, 0), orejaD=(24, 4, 0), orejaI=(24, 4, 0), gola=.35, viento=1.0, colaF=(.8, 0, 0, 0))
    def suma(p, t): k = tramo(t, .24, 1.48, .06, .20); mas(p, cabeza=(1.0*k*math.sin(TAU*t*7), 2.5*k*math.sin(TAU*t*.9), 0), boca=1.8*k*math.sin(TAU*t*7), respira=1.2*k, gola=.05*k*math.sin(TAU*t*8), cola=(0, 14*k*math.sin(TAU*t*1.6), 0))
    return claves([(0, G0()), (.095, a), (.215, g), (1.46, con(g, cabeza=(-38, 0, 0))), (1.70, GU(torso=(0, 0, 0), cabeza=(-6, 0, 5), **{**TIERNO, 'boca': 14, 'lengua': (.5, .4)})), (T_ESP, G0())], suma=suma)
def fx_espiritu(t, W, pos):
    d = {}
    for i in range(6): u = (t - .22 - .10*i)/1.05; g = TAU*(i*.381) + 3.6*max(0, u); d.update({f'HojaF{i}': (V(math.sin(g)*(.95 - .35*u), .20 + 2.5*u, math.cos(g)*(.95 - .35*u)), ry(g) @ rz(.6), 2.2*nace(u, .12, .35))} if 0 < u < 1 else {})
    for i in range(3): u = (t - .28 - .36*i)/.80; d.update({f'HuellaL{i}': (V(0, .03, .05), ry(.5*i), (3.0 + 7.0*u)*nace(u, .10, .55))} if 0 < u < 1 else {})
    return d

# ------------------------------------------------------------------------------ río: agua que empuja y agua que cura
T_PEZ = .95
def _pez():
    """Como quien lanza la caña: el bastón va atrás y vuelve, y de la punta sale el río."""
    a = GU(cadera=(-.030, -.120, -.060), giro=(-2, -36, 0), torso=(-6, -14, 5), cabeza=(2, 26, 0), manoD=palma('D', (.480, 1.180, .520), (.05, .75, .66), (0, -.2, 1), .1, 'T'), **espada((-.500, 1.430, .000), (-.20, .72, -.66), (.2, .6, .8), d=(.2, .6, .7), polo=(1.0, .1, -.4)), **FUERZA); g = GU(cadera=(.020, -.150, .090), giro=(9, 8, 0), torso=(12, 10, 0), cabeza=(-2, -4, 0), pieD=pie(.050, 0, .320, 0, 10), pieI=pie(-.080, 0, -.190, 44, -30), manoD=palma('D', (.700, 1.000, .040), (.80, .10, .40), (0, -.8, .4), .1, 'T'), **espada((-.250, 1.150, .620), (.05, .16, .98), (0, -1, .1), d=(.35, .10, .8), polo=(1.0, -.2, -.45)), **{**FUERZA, 'grune': (.8, .8)}, boca=20, gola=.25)
    return claves([(0, G0()), (.090, a), (.175, g), (.330, con(g, boca=8, cadera=(.020, -.140, .080))), (.600, GU(cadera=(0, -.110, .020), torso=(9, 0, 0))), (T_PEZ, G0())])
def fx_pez(t, W, pos): c = fijo('pez', t, .165, en_bas(W, pos)); return junta(gotas(t, .165, c, 10, .55, .50, alto=.45, hacia=(0, 0, .7)), {f'Cresta{i}': (c + V(0, 0, .15 + .9*u), rz(TAU*i/3 + 3*u), (2.0 + 2*u)*nace(u, .12, .45)) for i in range(3) for u in ((t - .165)/.42,) if 0 < u < 1})
T_LLU = 1.45
def _lluvia():
    """Revuelve el cielo con el bastón, como una olla, y abre la mano para sentir la primera gota."""
    g = GU(cadera=(0, -.020, 0), giro=(-2, -8, 0), torso=(-9, 0, 0), cabeza=(-20, 6, 0), pieD=pie(.065, 0, .110, 8, 18), pieI=pie(-.070, 0, -.100, 8, -28), manoD=palma('D', (.720, 1.230, .420), (.60, .10, .80), (0, 1, 0), .12, 'T', polo=(1.0, -.6, -.3)), **espada((-.430, 1.580, .180), (.10, .98, .05), (.3, 0, 1), d=(.1, .6, .8), polo=(1.0, .1, -.3)), **{**TIERNO, 'boca': 14, 'sonrie': (1, 1)})
    def suma(p, t):
        k = tramo(t, .08, 1.00, .08, .16); f = TAU*(t - .08)*2.4; q = p['manoI']; R = rx(.34*k*math.sin(f)) @ rz(.34*k*math.cos(f)); q[3:6], q[6:9] = R @ q[3:6], R @ q[6:9]; q[0] += .07*k*math.cos(f); q[2] += .07*k*math.sin(f); mas(p, cadera=(.014*k*math.cos(f), 0, 0), torso=(0, 0, -3*k*math.cos(f))); menea(p, t, .8*k, 2.6, 24, 1)
    l = con(g, cabeza=(-26, 10, 6), boca=12, lengua=(.95, .2), feliz=1.0); return claves([(0, G0()), (.140, g), (.72, g), (.86, l), (1.08, l), (T_LLU, G0())], suma=suma)
def fx_lluvia(t, W, pos): c = en_bas(W, pos, 1.25); return junta({f'Salpica{i}': (c + V(math.cos(g)*.34, .06*math.sin(3*g), math.sin(g)*.34), lleva(Z_, uni(V(-math.sin(g), .1, math.cos(g)))), 2.2*k) for k in (tramo(t, .12, 1.05, .10, .16),) if k > .02 for i in range(10) for g in (TAU*(t*2.0 + i/10),)})
T_MAR = 1.05
def _marea():
    """La ola: junta el agua con los dos brazos desde atrás y la empuja con el cuerpo entero."""
    a = GU(cadera=(.050, -.170, -.050), giro=(6, 34, 0), torso=(10, 34, -5), cabeza=(2, -44, 0), pieD=pie(.075, 0, .150, 0, 26), pieI=pie(-.080, 0, -.130, 0, -20), manoD=palma('D', (.700, .800, -.220), (.45, -.45, -.60), (-.3, -.3, .9), .1, 'R', polo=(1.0, 0, -.7)), **espada((.080, .880, .440), (.86, -.10, -.36), (0, 0, 1), d=(.5, -.2, .6), polo=(1.0, -.3, -.3)), **FUERZA)
    g = GU(cadera=(-.020, -.140, .100), giro=(9, -20, 0), torso=(10, -24, 3), cabeza=(-2, 22, 0), pieD=pie(.055, 0, .330, 0, 6), pieI=pie(-.080, 0, -.190, 46, -34), manoD=palma('D', (.240, 1.180, .760), (-.30, .50, .80), (-.35, -.10, .93), .05, 'R', polo=(1.0, -.4, -.2)), **espada((-.480, 1.120, .580), (-.52, .20, .83), (-.4, 0, 1), d=(.10, .05, 1), polo=(1.0, -.2, -.5)), **{**FUERZA, 'grune': (.7, .7)}, boca=22, gola=.3)
    return claves([(0, G0()), (.085, a), (.185, g), (.340, con(g, giro=(8, -28, 0), torso=(9, -28, 3), boca=9)), (.66, GU(cadera=(0, -.110, .020))), (T_MAR, G0())])
def fx_marea(t, W, pos):
    d = gotas(t, .150, V(0, .25, .75), 10, .95, .55, alto=.8, hacia=(0, 0, .8))
    for i in range(3): u = (t - .13 - .03*i)/.50; x = (i - 1)*.50; d.update({f'Cresta{i}': (V(x, .20 + .35*math.sin(math.pi*u), .55 + 1.0*u), ry(-.5*(i - 1)), (3.4 + 1.6*u)*nace(u, .14, .45))} if 0 < u < 1 else {})
    return d
T_TOR = 1.30
def _torrente():
    """Bastón al frente, patas firmes, y que salga el río: el chorro lo empuja para atrás y él aguanta."""
    D2 = dict(u2=-.360, ug=.020); a = GU(cadera=(-.020, -.150, -.070), giro=(6, -24, 0), torso=(9, -10, 0), cabeza=(4, 22, 0), pieD=pie(.060, 0, .220, 0, 10), pieI=pie(-.085, 0, -.220, 0, -44), **espada((-.330, 1.020, .260), (.10, .10, .99), (0, 1, 0), d=(.1, -.7, .6), d2=(-.5, -.3, .7), polo=(1.0, -.2, -.7), polo2=(1.0, -.4, -.3), **D2), **FUERZA); g = GU(cadera=(0, -.190, .040), giro=(9, -24, 0), torso=(12, -8, 0), cabeza=(-2, 22, 0), pieD=pie(.065, 0, .330, 0, 8), pieI=pie(-.090, 0, -.260, 20, -44), **espada((-.260, 1.060, .560), (.06, .05, 1), (0, 1, 0), d=(.2, -.6, .7), d2=(-.6, -.2, .7), polo=(1.0, -.3, -.6), polo2=(1.0, -.5, -.2), **D2), **{**FUERZA, 'grune': (.9, .9), 'parpadoD': .40, 'parpadoI': .40}, boca=16, gola=.35, viento=1.8, orejaD=(20, -30, 0), orejaI=(20, -30, 0))
    def suma(p, t): k = tramo(t, .18, .84, .04, .12); w = math.sin(TAU*t*17); mas(p, cadera=(.004*k*w, 0, -.050*k*suave((t - .18)/.6)), manoI=mm(.006*k*w, .006*k*math.sin(TAU*t*21), 0), cabeza=(.8*k*w, 0, 0)); p['pieD'][2] -= .03*k*suave((t - .18)/.6)
    return claves([(0, G0()), (.090, a), (.180, g), (.82, g), (.98, GU(cadera=(0, -.110, 0), boca=4)), (T_TOR, G0())], suma=suma)
def fx_torrente(t, W, pos):
    c = en_bas(W, pos, 1.20); d = {}; k = tramo(t, .17, .86, .05, .12)
    if k > .02:
        for i in range(10): u = (t*3.4 + i/10) % 1.0; g = i*2.4; d[f'Salpica{i}'] = (c + V(math.cos(g)*(.06 + .30*u), math.sin(g)*(.06 + .26*u) - .25*u*u, .10 + 1.1*u), lleva(Z_, uni(V(math.cos(g)*.4, math.sin(g)*.4 - .4*u, 1))), 2.4*k*nace(u, .10, .4))
        for i in range(3): u = (t*3.0 + i/3) % 1.0; d[f'Cresta{i}'] = (c + V(0, 0, .10 + .6*u), rz(TAU*(t*1.6 + i/3)), (1.6 + 1.8*u)*k*nace(u, .15, .4))
    return d
T_TOE = 1.75
def _tormenta():
    """Levanta el agua entera, con los brazos y con las cejas. A los 0,80 la suelta (0,20 del lanzamiento y 0,60 de retraso)."""
    a = GU(cadera=(0, -.250, 0), giro=(16, 0, 0), torso=(20, 0, 0), cabeza=(-4, 0, 0), pieD=pie(.085, 0, .130, 0, 22), pieI=pie(-.090, 0, -.110, 0, -30), manoD=palma('D', (.480, .560, .420), (.10, -.50, .85), (0, .90, .4), .2, 'R', polo=(1.0, -.1, -.5)), **espada((-.480, .640, .440), (-.30, .52, .80), (0, 1, 0), d=(.1, -.6, .8), polo=(1.0, -.1, -.6)), **FUERZA)
    u_ = GU(cadera=(0, .030, 0), giro=(-6, 0, 0), torso=(-15, 0, 0), cabeza=(-14, 0, 0), pieD=pie(.085, 0, .130, 24, 22), pieI=pie(-.090, 0, -.110, 24, -30), manoD=palma('D', (.560, 1.680, .200), (.15, .95, .20), (0, .2, .97), .05, 'T', polo=(1.0, 0, -.3)), **espada((-.480, 1.620, .180), (-.10, .98, -.10), (.2, 0, 1), d=(.1, .7, .7), polo=(1.0, .1, -.3)), **{**FUERZA, 'cejaD': .08, 'cejaI': .08}, boca=14, gola=.5, viento=1.2, orejaD=(0, -36, 0), orejaI=(0, -36, 0))
    g = GU(cadera=(0, -.240, .070), giro=(18, 0, 0), torso=(24, 0, 0), cabeza=(-6, 0, 0), pieD=pie(.080, 0, .300, 0, 16), pieI=pie(-.085, 0, -.180, 40, -30), manoD=palma('D', (.420, .800, .700), (.10, -.30, .95), (0, -.95, -.3), .0, 'R', polo=(1.0, -.3, -.3)), **espada((-.350, .840, .640), (-.08, -.20, .97), (0, -1, -.2), d=(.3, -.4, .7), polo=(1.0, -.2, -.5)), **{**FUERZA, 'grune': (1, 1)}, boca=28, gola=.5, orejaD=(0, 10, 0), orejaI=(0, 10, 0))
    def suma(p, t): k = tramo(t, .34, .70, .08, .05); mas(p, manoD=mm(0, .008*k*math.sin(TAU*t*18), 0), manoI=mm(0, .008*k*math.sin(TAU*t*16), 0))
    return claves([(0, G0()), (.140, a), (.480, u_), (.700, con(u_, torso=(-18, 0, 0), cadera=(0, .045, -.010))), (.800, g), (1.10, con(g, boca=8, cadera=(0, -.225, .065), gola=.2)), (T_TOE, G0())], suma=suma)
def fx_tormenta(t, W, pos):
    d = {}; k = tramo(t, .12, .80, .12, .06)
    if k > .02:
        for i in range(10): g = TAU*(t*1.7 + i/10); y = .15 + 1.7*suave((t - .10)/.55); d[f'Salpica{i}'] = (V(math.cos(g)*(.62 + .12*(i % 2)), y*(.75 + .05*(i % 5)), .20 + math.sin(g)*(.50 + .10*(i % 2))), lleva(Z_, uni(V(-math.sin(g), .7, math.cos(g)))), 2.3*k)
        for i in range(3): g = TAU*(t*1.3 + i/3); d[f'Cresta{i}'] = (V(math.cos(g)*.60, .15 + 1.5*suave((t - .10)/.55), .20 + math.sin(g)*.55), ry(-g - math.pi/2), 3.0*k)
        return d
    return gotas(t, .800, V(0, .05, .95), 10, 1.3, .60)

# ------------------------------------------------------------------------------ bosque: raíces, corteza y ramas
T_RAI = 1.35
def _raices():
    """Hunde la garra en la tierra y tira para arriba: lo que sale, sale lejos, a los pies del otro."""
    B = espada((-.560, .900, .180), (-.50, .82, -.10), (.2, 0, 1), polo=(1.0, -.1, -.6)); a = GU(cadera=(.030, -.400, .020), giro=(20, 10, 0), torso=(26, 14, 0), cabeza=(-10, -10, 0), pieD=pie(.100, 0, .260, 0, 26), pieI=pie(-.085, 0, -.200, 44, -30), manoD=palma('D', (.330, .110, .560), (.05, -.80, .60), (0, -.55, -.8), .45, 'R', polo=(1.0, .1, -.4)), **B, **FUERZA); u_ = GU(cadera=(.010, -.150, .030), giro=(4, -10, 0), torso=(-2, -8, 0), cabeza=(-4, 12, 0), pieD=pie(.080, 0, .260, 0, 20), pieI=pie(-.085, 0, -.190, 26, -32), manoD=puño('D', (.420, 1.260, .640), (-.75, .20, -.10), (.05, .85, .52), 'R', polo=(1.0, -.4, -.3)), **B, **{**FUERZA, 'grune': (.8, .8)}, boca=16, gola=.25)
    def suma(p, t): k = tramo(t, .12, .44, .04, .04); mas(p, manoD=mm(.008*k*math.sin(TAU*t*19), 0, .008*k*math.sin(TAU*t*23))); q = tramo(t, .53, .94, .06, .12); mas(p, manoD=mm(0, .008*q*math.sin(TAU*t*13), 0))
    return claves([(0, G0()), (.125, a), (.400, con(a, cadera=(.030, -.425, .020), torso=(29, 15, 0))), (.500, u_), (.92, u_), (T_RAI, G0())], suma=suma)
def fx_raices(t, W, pos): c = V(.33, .04, .58); return junta(polvo(t, .110, c, 4, .7, .42, base=0, abre=.40), polvo(t, .450, c, 4, .7, .42, base=4, abre=.45), hojas(t, .460, c, 6, .7, .70, sube=.6))
T_ROB = 1.35
def _roble():
    """Abraza el bastón, se encoge como una bellota y sale hecho un roble."""
    a = GU(cadera=(0, -.260, .000), giro=(14, 0, 0), torso=(20, 0, 0), cabeza=(16, 0, 0), pieD=pie(.070, 0, .110, 0, 18), pieI=pie(-.075, 0, -.090, 0, -26), manoD=palma('D', (-.080, 1.030, .520), (-.92, .30, .15), (0, 0, -1), .3, 'T', polo=(1.0, -.5, .0)), **espada((-.150, 1.000, .600), (.10, .98, .10), (.2, 0, 1), d=(.9, .1, .3), polo=(1.0, -.6, -.1)), parpadoD=1, parpadoI=1); g = GU(cadera=(0, .000, 0), giro=(-3, 0, 0), torso=(-13, 0, 0), cabeza=(-8, 0, 0), pieD=pie(.110, 0, .100, 0, 24), pieI=pie(-.115, 0, -.080, 0, -30), manoD=puño('D', (.720, 1.180, .340), (-.35, .30, -.88), (.10, .90, .30), 'T', polo=(1.0, -.4, -.4)), **espada((-.640, 1.060, .330), (-.10, .99, .02), (.3, 0, 1), polo=(1.0, -.2, -.5)), **{**FUERZA, 'sonrie': (.6, .6), 'grune': (.2, .2)}, gola=.45, boca=6, viento=.4)
    def suma(p, t): k = tramo(t, .20, .95, .05, .25); mas(p, respira=1.8*k); p['homb'][1] += .010*k; p['homb'][4] += .010*k
    return claves([(0, G0()), (.110, a), (.215, g), (.92, con(g, cabeza=(-8, 6, 3))), (T_ROB, G0())], suma=suma)
def fx_roble(t, W, pos): return junta(hojas(t, .195, V(0, 1.1, .1), 6, 1.2, .9, sube=.6), polvo(t, .200, V(0, .05, .05), 6, 1.0, .5, abre=.55))
T_ESN = 1.05
def _espinas():
    """Clava la punta del bastón en la tierra, adelante, y le da media vuelta, como una llave."""
    a = GU(cadera=(-.010, -.060, -.050), giro=(-2, -24, 0), torso=(-8, -10, 3), cabeza=(6, 20, 0), pieD=pie(.050, .060, .200, 0, 10, 10), manoD=palma('D', (.600, 1.180, .420), (.35, .75, .55), (-.2, -.2, .95), .1, 'T'), **espada((-.420, 1.420, .330), (-.10, .92, -.38), (.2, 0, 1), d=(.3, .4, .8), polo=(1.0, .0, -.45)), **FUERZA); g = GU(cadera=(.010, -.220, .080), giro=(14, 0, 0), torso=(20, 4, 0), cabeza=(-4, 0, 0), pieD=pie(.060, 0, .330, 0, 10), pieI=pie(-.085, 0, -.190, 44, -30), manoD=palma('D', (.640, .860, .200), (.70, -.10, .60), (0, -.9, .3), .1, 'T'), **espada((-.260, .840, .720), (-.10, .97, -.24), (.9, 0, .3), d=(.4, -.4, .8), polo=(1.0, -.2, -.5)), **{**FUERZA, 'grune': (.9, .9)}, boca=18, gola=.3)
    def suma(p, t): p['rueda'][0] += 75*suave((t - .19)/.12)*(1 - suave((t - .60)/.30))
    return claves([(0, G0()), (.090, a), (.180, g), (.52, con(g, boca=5, cadera=(.010, -.205, .075))), (T_ESN, G0())], suma=suma)
def fx_espinas(t, W, pos): c = V(-.20, .04, .84); return junta(polvo(t, .175, c, 5, .75, .42, abre=.45), hojas(t, .180, c, 4, .7, .65, sube=.6), {f'Brote{i}': (c + V(.26*math.cos(g), 0, .26*math.sin(g)), ry(-g), 1.8*nace(u, .16, .25)) for i in range(3) for g in (TAU*i/3 + .5,) for u in ((t - .20 - .05*i)/.62,) if 0 < u < 1})
T_FRO = 1.40
def _furia_roble():
    """Se vuelve árbol: sube con el bastón en alto, y a los 0,60 cae con todo su tronco (0,20 del lanzamiento y 0,40 de retraso)."""
    D2 = dict(u2=-.330, ug=.020); a = GU(cadera=(0, -.240, -.040), giro=(18, -6, 0), torso=(20, -4, 0), cabeza=(-6, 0, 0), **espada((-.260, .820, .420), (-.35, -.25, .90), (0, 1, 0), polo=(1.0, -.2, -.6), polo2=(1.0, -.3, -.3), d=(.2, -.6, .7), d2=(-.4, -.5, .7), **D2), **FUERZA); b = aire_(raiz=(0, .270, .010), cadera=(0, .020, 0), giro=(-12, -4, 0), torso=(-18, -4, 0), cabeza=(8, 0, 0), pieD=pie(.055, .200, .130, 0, 14, 26, 0, 1), pieI=pie(-.060, .150, -.160, 0, -16, 56, 0, 1), falda=.8, lengua=(0, 0), **espada((-.220, 1.680, -.020), (-.06, .60, -.80), (0, .8, .6), polo=(1.0, .25, -.3), polo2=(1.0, .2, -.2), d=(.15, .85, .40), d2=(-.2, .8, .4), **D2), **{**FUERZA, 'grune': (.8, .8)}, boca=16, gola=.4)
    c_ = con(b, raiz=(0, .150, .030), giro=(6, -2, 0), torso=(10, 0, 0), **espada((-.160, 1.480, .440), (-.04, .72, .69), (0, -.7, .7), polo=(1.0, .1, -.4), polo2=(1.0, .1, -.3), d=(.25, .35, .9), d2=(-.3, .3, .9), **D2)); g = GU(cadera=(0, -.330, .050), giro=(24, 0, 0), torso=(31, 0, 0), cabeza=(2, 0, 0), pieD=pie(.110, 0, .260, 0, 26), pieI=pie(-.110, 0, -.120, 20, -34), **espada((-.110, .730, .640), (.02, -.52, .85), (0, -.85, -.52), polo=(1.0, -.25, -.45), polo2=(1.0, -.4, -.3), d=(.30, -.45, .55), d2=(-.3, -.4, .6), **D2), **{**FUERZA, 'grune': (1, 1)}, boca=28, gola=.5, orejaD=(0, 12, 0), orejaI=(0, 12, 0))
    return claves([(0, G0()), (.120, a), (.320, b), (.480, con(b, raiz=(0, .310, .010))), (.545, c_), (.600, g), (.86, con(g, cadera=(0, -.310, .040), boca=7, gola=.2)), (1.10, GU(cadera=(0, -.140, .010), torso=(12, 0, 0))), (T_FRO, G0())])
def fx_furia_roble(t, W, pos): return junta(polvo(t, .595, V(0, .05, .40), 8, 1.3, .60, abre=.80), hojas(t, .595, V(0, .10, .45), 6, 1.5, .85, sube=.7))
T_BOS = 1.95
def _bosque():
    """Siembra: acaricia la tierra con las dos manos y las va subiendo. A los 0,80 está todo el bosque de pie (0,20 del lanzamiento y 0,60 de retraso)."""
    P_ = dict(espL=BAS); a = GU(cadera=(0, -.420, .020), giro=(20, 0, 0), torso=(27, 0, 0), cabeza=(-4, 0, 0), pieD=pie(.100, 0, .180, 0, 26), pieI=pie(-.105, 0, -.120, 26, -32), manoD=palma('D', (.360, .200, .560), (.10, -.25, .95), (0, -1, -.2), .05, 'R', polo=(1.0, .2, -.4)), manoI=palma('I', (-.360, .200, .560), (-.10, -.25, .95), (0, -1, -.2), .05, 'R', polo=(1.0, .2, -.4)), **P_, **{**TIERNO, 'boca': 4})
    g = GU(cadera=(0, .010, .010), giro=(-4, 0, 0), torso=(-14, 0, 0), cabeza=(-14, 0, 0), pieD=pie(.100, 0, .180, 16, 26), pieI=pie(-.105, 0, -.120, 16, -32), manoD=palma('D', (.700, 1.580, .280), (.45, .85, .25), (0, .4, .9), .0, 'T', polo=(1.0, -.2, -.3)), manoI=palma('I', (-.700, 1.580, .280), (-.45, .85, .25), (0, .4, .9), .0, 'T', polo=(1.0, -.2, -.3)), **P_, **{**FUERZA, 'grune': (0, 0), 'sonrie': (.9, .9)}, boca=20, gola=.4, orejaD=(0, -22, 0), orejaI=(0, -22, 0))
    def suma(p, t): k = tramo(t, .22, 1.45, .1, .2); w = math.sin(TAU*t*1.7); mas(p, manoD=mm(.03*k*w, 0, 0), manoI=mm(.03*k*w, 0, 0), torso=(0, 0, -3*k*w), cola=(0, 12*k*w, 0))
    return claves([(0, G0()), (.180, a), (.360, a), (.790, g), (1.42, g), (1.64, GU(cadera=(0, -.060, 0), torso=(0, 0, 0), espL=(.0, *BAS[1:]), **{**TIERNO, 'boca': 14, 'lengua': (.5, .4)})), (T_BOS, G0())], suma=suma)
def fx_bosque(t, W, pos):
    d = hojas(t, .76, V(0, .5, .35), 6, 1.5, 1.0, sube=.9)
    for i in range(3): u = (t - .20 - .07*i)/1.35; g = -.9 + .9*i; d.update({f'Brote{i}': (V(math.sin(g)*.80, .02, .10 + math.cos(g)*.72), ry(g), (1.2 + 2.8*suave((t - .36)/.45))*nace(u, .10, .20))} if 0 < u < 1 else {})
    return d

# ------------------------------------------------------------------------------ cuando le pegan
T_IMP, T_IMF = .44, .80
OYE = dict(boca=12, lengua=(.2, 0), cenoD=-11, cenoI=-11, cejaD=.09, cejaI=.09, sonrie=(-.4, -.4), grune=(0, 0))
def impacto(G, G0_):
    """¡Kai! Encoge un hombro, cierra un ojo y vuelve. G: la guardia de la clase que sea."""
    g = G(cadera=(0, -.125, -.060), giro=(-4, -16, 0), torso=(-9, 8, 6), cabeza=(-9, 14, 14), parpadoD=.98, parpadoI=.55, gola=.30, orejaD=(0, -36, 0), orejaI=(0, -28, 0), pieI=pie(-.085, 0, -.235, 8, -40), **OYE); return claves([(0, G0_()), (.055, g), (.14, con(g, cabeza=(-6, 10, 9), torso=(-5, 6, 4))), (T_IMP, G0_())])
def impacto_fuerte(G, G0_, **lleva_):
    """Uno de los que duelen: se dobla, se le van las orejas y sacude la cabeza, plaf, plaf."""
    g = G(cadera=(0, -.190, -.130), giro=(10, -14, 0), torso=(22, 6, 0), cabeza=(-8, 10, 10), parpadoD=-.05, parpadoI=.05, gola=.5, pupila=.36, orejaD=(0, -46, 0), orejaI=(0, -46, 0), pieD=pie(.050, .040, .140, 0, 10), pieI=pie(-.085, 0, -.270, 10, -40), **{**OYE, 'boca': 26, 'lengua': (.4, .2)}, **lleva_); s = G(cadera=(0, -.130, -.030), torso=(12, 0, 0), cabeza=(8, 0, 0), parpadoD=1, parpadoI=1, cenoD=0, cenoI=0)
    def suma(p, t): k = tramo(t, .32, .66, .06, .10); w = math.sin(TAU*(t - .32)*6.0); p['cabeza'][1] += 24*k*w; p['cabeza'][2] += 8*k*math.sin(TAU*(t - .32)*6.0 + 1); p['gola'][0] += .3*k; mas(p, orejaD=(0, -30*k*abs(w), 0), orejaI=(0, -30*k*abs(w), 0))
    return claves([(0, G0_()), (.060, g), (.16, con(g, cadera=(0, -.175, -.150), torso=(20, 4, 0))), (.36, s), (.60, s), (T_IMF, G0_())], suma=suma)
def _impacto_fuerte(): return impacto_fuerte(GU, G0, manoD=palma('D', (.640, 1.180, .260), (.75, .55, .30), (0, -.5, .85), .05), **espada((-.660, .980, .200), (-.60, .60, .53), (0, 0, 1), polo=(1.0, -.2, -.6)))
T_ATU, T_CAE, T_CAI, T_LEV = 2.4, 1.00, 3.6, 1.45
def p_aturdido(t):
    """Mareado: la cabeza da vueltas sola, la lengua afuera y los ojos cada uno para su lado. Se sujeta del bastón."""
    T = T_ATU; a = TAU*t/T; p = QUI(cadera=(.045*math.sin(a), -.130 - .02*math.cos(2*a), .030*math.cos(a)), giro=(6 + 4*math.cos(a), -6, 6*math.sin(a)), torso=(8 + 3*math.cos(a), 0, -8*math.sin(a - .4)), cabeza=(6 + 9*math.cos(a - .8), 0, 14*math.sin(a - .8)), parpadoD=.42, parpadoI=.16, cenoD=-11, cenoI=-6, cejaD=.08, cejaI=.11, sonrie=(-.4, .3), boca=14, lengua=(.95, .9), pupila=.42, mirada=(10*math.cos(a*2), 8*math.sin(a*2)), gola=.05, orejaD=(0, -8 + 8*math.sin(a), 0), orejaI=(0, -8 - 8*math.sin(a), 0), cola=(-10, 12*math.sin(a), 0), colaF=(0, .6, 0, 0), pieD=pie(.085, 0, .130, 0, 22), pieI=pie(-.095, 0, -.090, 0, -32), manoD=palma('D', (.700 + .04*math.sin(a), 1.000 + .04*math.cos(a), .240), (.70, .10, .60), (0, -.8, .3), .2, 'T')); p['manoI'][:] = EN_BASTON(.10 + .012*math.cos(a)); return p
def fx_aturdido(t, W, pos): c = en_cab(W, pos, 0, .46, .02); return {f'Estrella{i}': (c + V(.38*math.cos(g), .05*math.sin(2*g), .38*math.sin(g)), ry(-g*2), 1.05 + .12*math.sin(3*g)) for i in range(5) for g in (TAU*(t/T_ATU*2 + i/5),)}
MC_ = (1, -.930, .085, .230, -.10, .015, .99, 0, 1, 0)                                                                   # el bastón, tirado en el suelo
PC = dict(c=(1.030, .070, .420), N=(.03, 1, .02), U=(.20, 0, -.98))                                                      # y el escudo, boca arriba
def _TUMBADO(**k):
    """De espaldas, con las patas para arriba y la lengua a un lado: parece que juega, pero no."""
    return con(**{**dict(cadera=(0, -.500, -.050), giro=(-82, 0, 0), torso=(-2, 0, 4), cabeza=(-62, 18, 0), parpadoD=1, parpadoI=1, cenoD=-4, cenoI=-4, sonrie=(-.3, .3), boca=13, lengua=(1.0, 1.0), pieD=pie(.140, .050, .470, 0, 32, -78), pieI=pie(-.120, .030, .510, 0, -28, -84), manoD=palma('D', (.820, .100, -.380), (.90, 0, -.38), (0, 1, 0), .30, polo=(.6, 1, 0)), manoI=palma('I', (-.780, .100, -.560), (-.78, 0, -.62), (0, 1, 0), .35, polo=(.6, 1, 0)), pta=plantada(**PC), espL=MC_, orejaD=(0, -30, 0), orejaI=(0, -30, 0), colaF=(0, 0, 1, 0), tela=(.2, 88)), **k})
def _cae():
    """Se tambalea, busca el bastón, no lo encuentra, y cae sentado antes de caer del todo."""
    a = QUI(cadera=(0, -.150, -.090), giro=(-8, -8, 0), torso=(-16, 6, 8), cabeza=(-18, 12, 14), parpadoD=-.05, parpadoI=-.05, pupila=.36, gola=.5, manoD=palma('D', (.720, 1.360, .180), (.60, .75, .25), (0, -.3, .95), .05), **{**OYE, 'boca': 24}); a2 = con(a, cadera=(.03, -.270, -.110), torso=(-9, 0, -5), cabeza=(-6, -8, -8), boca=12, manoD=palma('D', (.820, .900, .240), (.85, -.10, .45), (0, -1, .1), .05), manoI=palma('I', (-.800, 1.000, .300), (-.75, .10, .60), (0, -1, .1), .2), espL=(1, -.900, .780, .330, -.55, .80, .20, 0, 0, 1))
    b = con(_TUMBADO(), cadera=(0, -.350, -.160), giro=(-42, 0, 6), torso=(8, 0, 4), cabeza=(-10, 6, 6), parpadoD=.30, parpadoI=.30, cenoD=-14, cenoI=-14, boca=18, lengua=(.3, 0), pieD=pie(.110, 0, .330, 0, 26, -20), pieI=pie(-.110, 0, .260, 0, -26, -10), manoD=palma('D', (.840, .680, .180), (.9, .2, .3), (0, -1, 0), .1), manoI=palma('I', (-.840, .620, .050), (-.9, .2, .3), (0, -1, 0), .2), espL=(1, -.960, .330, .280, -.45, .28, .84, 0, 1, 0)); d = _TUMBADO(); r = con(d, cadera=(0, -.470, -.050), giro=(-77, 0, 0), cabeza=(-50, 18, 0), pieD=pie(.140, .130, .450, 0, 32, -62), pieI=pie(-.120, .110, .490, 0, -28, -68))
    return claves([(0, G0()), (.12, a), (.32, a2), (.50, b), (.66, con(d, cabeza=(-70, 18, 0))), (.76, r), (.90, d), (T_CAE, d)])
def fx_cae(t, W, pos): return junta(polvo(t, .640, V(.30, .05, -.55), 4, 1.0, .5, base=0, abre=.6), polvo(t, .640, V(-.30, .05, -.55), 4, 1.0, .5, base=4, abre=.6))
def p_caido(t): T = T_CAI; b = aire(t, T/2); p = _TUMBADO(); mas(p, respira=1.9*b, torso=(-1.4*b, 0, 0), cola=(0, 3*seno(t, T), 12*campana(t, 1.9, .3)), lengua=(0, .10*b), pieD=(0, .016*campana(t, 2.6, .12), 0, 0, 0, 8*campana(t, 2.6, .12), 0, 0)); return p
def fx_caido(t, W, pos): c = en_cab(W, pos, 0, .10, .40) + V(0, .40, .10); return {f'Estrella{i}': (c + V(.34*math.cos(g), .035*math.sin(3*g), .34*math.sin(g)), ry(-g*2), .95 + .12*math.sin(2*g)) for i in range(4) for g in (TAU*(t/T_CAI + i/4),)}
def _levanta():
    """Se da vuelta, empuja el suelo, recoge su bastón y se sacude. Ya está, ya está, a seguir."""
    d = _TUMBADO(); a = con(d, cadera=(0, -.460, -.060), giro=(-28, 0, 0), torso=(22, 0, 0), cabeza=(8, 0, 0), parpadoD=.60, parpadoI=.50, boca=4, lengua=(0, 0), sonrie=(-.3, -.3), manoD=palma('D', (.580, .110, -.250), (.6, 0, .6), (0, -1, 0), .1), manoI=palma('I', (-.580, .110, -.250), (-.6, 0, .6), (0, -1, 0), .1), pieD=pie(.110, 0, .360, 0, 26, -30), pieI=pie(-.110, 0, .150, 0, -26))
    b = con(P0(), cadera=(0, -.290, 0), giro=(20, 0, 0), torso=(24, 0, 0), cabeza=(6, 0, 0), manoI=palma('I', (-.720, .330, .270), (-.2, -.7, .6), (.9, 0, 0), .5), manoD=palma('D', (.560, .560, .360), (.35, -.35, .85), (0, -.8, -.3), .3), espL=(1, -.880, .280, .250, -.20, .50, .84, 0, .8, -.5), parpadoD=1, parpadoI=1, boca=4, lengua=(0, 0)); c = QUI(cadera=(.008, -.110, 0), giro=(6, 0, 0), torso=(8, 0, 0), cabeza=(2, 0, 0), parpadoD=1, parpadoI=1, boca=6, lengua=(.3, .3)); l = QUI(cadera=(.008, -.005, 0), torso=(-6, 0, 0), cabeza=(-6, 0, 0), **FELIZ)
    def suma(p, t): k = tramo(t, .74, 1.12, .07, .12); w = math.sin(TAU*(t - .74)*5.6); p['cabeza'][1] += 26*k*w; p['cabeza'][2] += 9*k*math.sin(TAU*(t - .74)*5.6 + 1); p['torso'][1] += 8*k*math.sin(TAU*(t - .78)*5.6); p['gola'][0] += .35*k; mas(p, orejaD=(0, -34*k*abs(w), 0), orejaI=(0, -34*k*abs(w), 0), cola=(0, 24*k*math.sin(TAU*(t - .82)*5.6), 0))
    return claves([(0, d), (.24, a), (.50, b), (.70, c), (.96, c), (1.18, l), (T_LEV, P0())], suma=suma)
def fx_levanta(t, W, pos): return polvo(t, .80, V(0, 1.35, .1), 6, .85, .5, base=0, abre=.6)
T_HER = 2.2
def p_herido(t):
    """Con poca vida: encorvado, colgado del bastón, y aun así la cola se le mueve un poquito."""
    T = T_HER; b = aire(t, T/2); s = seno(t, T); p = QUI(cadera=(-.040, -.150, .040), giro=(12, -4, -2), torso=(18, -4, -4), cabeza=(8, 0, -6), parpadoD=.50, parpadoI=.42, cenoD=-15, cenoI=-13, cejaD=.08, cejaI=.08, sonrie=(-.5, -.5), boca=14, lengua=(.70, .8), orejaD=(4, 0, 0), orejaI=(4, 0, 0), manoD=palma('D', (.190, .900, .420), (-.80, .20, .50), (-.1, 0, -1), .3, 'T', polo=(1.0, -.2, -.3)), colaF=(0, .9, 0, 0)); p['manoI'][:] = EN_BASTON(.16); mas(p, cadera=(0, -.022*b, 0), torso=(-5.5*b, 0, .8*s), cabeza=(-4*b, 1.5*s, 1.2*s), boca=5*b, respira=2.8*b, lengua=(0, .12*b), cola=(0, 6*math.sin(TAU*t/T*2), 0), parpadoD=.5*parpadeo(t, 1.7), parpadoI=.5*parpadeo(t, 1.7)); return p
T_VIC = 2.2
def _victoria():
    """Subió de nivel: salta con los dos brazos arriba, da una vuelta entera persiguiéndose la cola y cae con la lengua afuera."""
    U_ = lambda y=0: dict(manoD=palma('D', (.740, 1.740 + y, .140), (.30, .95, .05), (0, .1, 1), .0, 'T', polo=(1.0, -.1, -.3)), manoI=palma('I', (-.740, 1.740 + y, .140), (-.30, .95, .05), (0, .1, 1), .0, 'T', polo=(1.0, -.1, -.3))); a = QUI(cadera=(.008, -.220, 0), giro=(12, 0, 0), torso=(16, 0, 0), cabeza=(4, 0, 0), manoD=palma('D', (.560, .760, .340), (.2, -.5, .85), (0, -1, .1), .2), manoI=palma('I', (-.560, .760, .340), (-.2, -.5, .85), (0, -1, .1), .2), **FELIZ)
    g = QUI(raiz=(0, .230, 0), cadera=(0, .030, 0), torso=(-11, 0, 0), cabeza=(-12, 0, 0), feliz=1.0, gola=.35, falda=.8, **U_(.02), pieD=pie(.080, .100, .060, 0, 24, 30), pieI=pie(-.080, .060, -.040, 0, -24, 40), colaF=(.8, 0, 0, 0), orejaD=(0, -56, 0), orejaI=(0, -56, 0), **{**FELIZ, 'boca': 28}); h = con(g, raiz=(0, 0, 0), raiz_g=(0, 180, 0), cadera=(0, -.150, 0), torso=(-2, 0, 0), falda=0, pieD=pie(.080, 0, .060, 0, 24), pieI=pie(-.080, .070, -.040, 0, -24), **U_(-.12), orejaD=(0, 8, 0), orejaI=(0, 8, 0)); k = con(h, raiz_g=(0, 360, 0), cadera=(0, -.030, 0), pieI=pie(-.080, 0, -.040, 0, -24), pieD=pie(.080, .060, .060, 0, 24), cabeza=(-14, 0, -8), orejaD=(0, -30, 0), orejaI=(0, -30, 0)); z = QUI(raiz_g=(0, 360, 0), cabeza=(-7, 0, 9), cadera=(.008, -.02, 0), manoD=palma('D', (.420, 1.440, .420), (.10, .95, .25), (0, -.2, 1), .0, 'T'), **FELIZ); f = P0(); f['raiz_g'][1] = 360
    def suma(p, t): menea(p, t, tramo(t, .30, 2.0, .15, .25), 3.4, 32, 4)
    return claves([(0, P0()), (.22, a), (.42, g), (.64, h), (.88, k), (1.06, con(k, cadera=(0, -.140, 0), pieD=pie(.080, 0, .060, 0, 24))), (1.24, con(k, cabeza=(-14, 0, 8))), (1.62, z), (1.84, z), (T_VIC, f)], suma=suma)
def fx_victoria(t, W, pos):
    d = {}; az = random.Random(9)
    for i in range(6):
        g, r = TAU*i/6 + .3, az.uniform(.80, 1.10); u = (t - .42 - .03*i)/1.05
        if 0 < u < 1: q = 1 - (1 - min(1, u*2.2))**2; d[f'Estrella{i}'] = (V(math.cos(g)*r*q, 1.55 + .75*q + .35*math.sin(g) - .55*u*u, math.sin(g)*r*q), ry(3*u + g), 1.6*nace(u, .12, .35))
    return junta(d, flores(t, .50, V(0, 1.9, .1), 5, .80, 1.1, alto=.25), polvo(t, .625, V(0, .05, .05), 6, .9, .45, abre=.6))

def clips():
    GG, KK, II = ('G', 'G'), ('K', 'K'), ('I', 'I')
    return [('Ataque1', TG, _ataque1(), None, 60, GG), ('Ataque2', TG, _ataque2(), None, 60, GG), ('Ataque3', TG, _ataque3(), fx_ataque3, 60, GG), ('Zarpazo1', TG, _manotazos('ID'), None, 60, KK), ('Zarpazo2', TG, _manotazos('DI'), None, 60, KK), ('Canta_loop', T_CAN, p_canta, fx_canta, 30, '-'),
            ('Totem', T_TOT, _totem(), fx_totem, 60, GG), ('Toque', T_TOQ, _toque(), fx_toque, 60, GG), ('Semilla', T_SEM, _semilla(), fx_semilla, 60, GG), ('Circulo', T_CIR, _circulo(), fx_circulo, 60, GG), ('Espiritu', T_ESP, _espiritu(), fx_espiritu, 30, GG),
            ('Pez', T_PEZ, _pez(), fx_pez, 60, GG), ('Lluvia', T_LLU, _lluvia(), fx_lluvia, 30, GG), ('Marea', T_MAR, _marea(), fx_marea, 60, GG), ('Torrente', T_TOR, _torrente(), fx_torrente, 60, GG), ('Tormenta', T_TOE, _tormenta(), fx_tormenta, 60, GG),
            ('Raices', T_RAI, _raices(), fx_raices, 60, GG), ('Roble', T_ROB, _roble(), fx_roble, 60, GG), ('Espinas', T_ESN, _espinas(), fx_espinas, 60, GG), ('Furia_roble', T_FRO, _furia_roble(), fx_furia_roble, 60, GG), ('Bosque', T_BOS, _bosque(), fx_bosque, 60, GG),
            ('Impacto', T_IMP, impacto(GU, G0), None, 60, GG), ('Impacto_fuerte', T_IMF, _impacto_fuerte(), None, 60, GG), ('Aturdido_loop', T_ATU, p_aturdido, fx_aturdido, 30, '-'), ('Cae', T_CAE, _cae(), fx_cae, 60, ('G', '-')), ('Caido_loop', T_CAI, p_caido, fx_caido, 30, '-'), ('Levanta', T_LEV, _levanta(), fx_levanta, 60, ('-', 'I')), ('Herido_loop', T_HER, p_herido, None, 30, '-'), ('Victoria', T_VIC, _victoria(), fx_victoria, 30, II)]
