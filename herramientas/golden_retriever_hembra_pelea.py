"""La Golden Retriever hembra jugable, peleando de Chamán: la seguidilla (azadonazo, guadaña y molinete), los rasguños de excavar cuando no lleva arma, una animación para cada
habilidad y lo que le pasa cuando le pegan.

Los segundos salen del juego (lanzador.gd, golpe_arma.gd), los mismos para todos: el golpe normal entra a los 0,32 s; la magia, a los 0,18 o 0,20; Raíces atrapantes a los
0,50 (0,20 y 0,30); Furia del roble a los 0,60; Tormenta del espíritu y Bosque vivo a los 0,80. Canta es lo que hace mientras carga (Toque sanador). Todos salen de Guardia y
vuelven a Guardia.

Cómo pelea: con herramientas de huerta. El bastón le sirve de azadón, de guadaña, de manguera y, tomado del gancho, de mazo: abajo tiene un hueso. Se planta, gira y lo que
toca florece. Para curar no toca: sopla, riega y siembra al voleo.
"""
from golden_retriever_hembra_clips import *
import golden_retriever_hembra_clips as C

TG = .80                                                                                                                # lo que dura un golpe normal
TIERNA = dict(boca=5, punta=0, lengua=(0, 0), sonrie=(1, 1), parpB=(.60, .60), cejaD=.08, cejaI=.08, cenoD=-9, cenoI=-9, parpadoD=.10, parpadoI=.10, pupila=1.0, rubor=.5, interes=(.2, .2))
FUERZA = dict(punta=0, cenoD=17, cenoI=17, cejaD=-.03, cejaI=-.03, parpadoD=.22, parpadoI=.22, grune=(.45, .45), sonrie=(0, 0), interes=(.4, .4))
RISA_ = dict(boca=20, punta=0, lengua=(.35, .2), sonrie=(1, 1), parpB=(.7, .7), cejaD=.10, cejaI=.10, cenoD=-6, cenoI=-6, parpadoD=.12, parpadoI=.12)

# ------------------------------------------------------------------------------ lo que suelta: pétalos, hojas, tierra, gotas, flores y anillos de polen
def _salta(nom, N, t, t0, c, n, r, dura, base, sem, sube, e, cae=1.9, demora=.08):
    d = {}; az = random.Random(sem)
    for i in range(n):
        g, v, y, dl = TAU*(i + az.uniform(-.3, .3))/n, az.uniform(.45, 1.0), az.uniform(.4, 1.0), az.uniform(0, demora); u = (t - t0 - dl)/dura
        if 0 < u < 1: q = 1 - (1 - u)**2; d[f'{nom}{(base + i) % N}'] = (np.asarray(c, float) + V(math.sin(g + 1.2*u)*v*r*q, (sube*y*u*2.6 - cae*sube*u*u)*r, math.cos(g + 1.2*u)*v*r*q), ry(g + 4*u) @ rx(3*u + i) @ rz(5*u + i), e*nace(u, .10, .35))
    return d
def petalos(t, t0, c, n=8, r=1.0, dura=.95, base=0, sem=5, sube=.5): return _salta('PetF', 10, t, t0, c, n, r, dura, base, sem, sube, 1.9)
def hojas(t, t0, c, n=6, r=1.0, dura=.80, base=0, sem=6, sube=.5): return _salta('HojaF', 6, t, t0, c, n, r, dura, base, sem, sube, 1.7)
def tierra(t, t0, c, n=8, r=.7, dura=.55, base=0, sem=7, sube=1.0): return _salta('Tierra', 12, t, t0, c, n, r, dura, base, sem, sube, 1.6, 2.6, .03)
def gotas(t, t0, c, n=10, r=1.0, dura=.55, sem=8, alto=1.0, hacia=(0, 0, 0)):
    """Agua que salta: cada gota apunta hacia donde va."""
    d = {}; az = random.Random(sem); h = np.asarray(hacia, float)
    for i in range(n):
        g, v, y, dl = TAU*(i + az.uniform(-.3, .3))/n, az.uniform(.30, .95), az.uniform(.55, 1.15), az.uniform(0, .06); u = (t - t0 - dl)/dura
        if 0 < u < 1: ve = V(math.sin(g)*v*r, (y*2.6 - 5.2*y*u)*r*alto, math.cos(g)*v*r) + h; d[f'Rocio{i}'] = (np.asarray(c, float) + V(math.sin(g)*v*r*u, max(.0, (y*2.6*u - 2.6*y*u*u)*r*alto), math.cos(g)*v*r*u) + h*u, lleva(Y1, -uni(ve + V(1e-4, 0, 0))), 2.0*nace(u, .08, .35))
    return d
def ronda(t, a, b, c, n=6, r=.40, vel=1.3, alto=.0, base=0, e=1.6, nom='PetF'):
    """Pétalos que dan vueltas alrededor de algo entre los segundos a y b."""
    k = tramo(t, a, b, .12, .16)
    if k < .02: return {}
    return {f'{nom}{base + i}': (np.asarray(c, float) + V(math.cos(g)*r, alto*math.sin(2*g + i), math.sin(g)*r), ry(-g) @ rz(.6), e*k) for i in range(n) for g in (TAU*(t*vel + i/n),)}
def florece(t, t0, c, n=6, r=.45, dura=1.0, base=0, fase=.0, cada=.035, e=1.9):
    """Flores que se abren en el suelo, en rueda, una después de la otra."""
    d = {}
    for i in range(n):
        u = (t - t0 - cada*i)/dura; g = TAU*(i/n) + fase
        if 0 < u < 1: d[f'Florcita{(base + i) % 6}'] = (np.asarray(c, float) + V(math.cos(g)*r, .02 + .03*nace(u, .1, .3), math.sin(g)*r), ry(-g + .8*u), e*nace(u, .16, .26)*(1 + .30*campana(u, .15, .10)))
    return d
def ondas(t, t0, c, n=1, R_=I3, r0=.5, r1=4.0, dura=.55, cada=.12, base=0):
    d = {}
    for i in range(n):
        u = (t - t0 - cada*i)/dura
        if 0 < u < 1: d[f'Onda{base + i}'] = (np.asarray(c, float), R_, (r0 + (r1 - r0)*(1 - (1 - u)**2))*min(1, (1 - u)*3))
    return d
def en_bas(W, pos, u=1.05, x=0.0): return en_hoja(W, pos, u, x)                                                         # el gancho del bastón
def en_boca(W, pos): return en_cab(W, pos, 0, -.170, .500)
def al_suelo(x): return np.asarray(x, float)*V(1, 0, 1) + V(0, .04, 0)

# ------------------------------------------------------------------------------ la seguidilla
def _ataque1():
    """El azadonazo: el gancho sube por atrás del hombro, muerde adelante y tira para acá, como quien abre un surco."""
    a = GU(cadera=(-.040, -.105, -.080), giro=(-2, -44, 0), torso=(-8, -16, 6), cabeza=(2, 34, -4), pieD=pie(.015, .020, .190, 0, 4), pieI=pie(-.105, 0, -.225, 0, -52), manoD=palma('D', (.420, 1.060, .420), (.10, .62, .78), (-.6, -.2, .7), .25, 'T'), **espada((-.505, 1.330, -.060), (-.26, .84, -.46), (.15, .45, .85), d=(.10, .55, .70), polo=(1.0, .10, -.5)), interes=(.6, .6))
    b = GU(cadera=(-.005, -.120, .015), giro=(6, -20, 0), torso=(8, -4, 2), cabeza=(3, 14, 0), pieD=pie(.015, .010, .290, 0, 8), pieI=pie(-.105, 0, -.210, 20, -42), manoD=palma('D', (.460, .960, .300), (.20, .30, .90), (-.5, -.7, .3), .25, 'T'), **espada((-.400, 1.300, .330), (-.12, .84, .53), (.05, -.50, .86), d=(.30, .20, .90), polo=(1.0, .05, -.55)), **{**FUERZA, 'boca': 8})
    g = GU(cadera=(.030, -.185, .085), giro=(11, 6, 0), torso=(17, 12, -3), cabeza=(2, -8, 2), pieD=pie(.015, 0, .330, 0, 8), pieI=pie(-.105, 0, -.200, 44, -36), **espada((-.215, .955, .560), (.05, .08, .99), (0, -1, 0), u2=-.30, d=(.35, -.55, .30), d2=(-.3, -.6, .4), polo=(1.0, -.30, -.45)), **{**FUERZA, 'grune': (.8, .8), 'boca': 17})
    h = con(g, cadera=(.032, -.215, .090), giro=(14, 8, 0), torso=(22, 14, -3), **espada((-.200, .840, .540), (.05, -.26, .96), (0, -1, -.3), u2=-.30, d=(.35, -.55, .30), d2=(-.3, -.6, .4), polo=(1.0, -.30, -.45)), boca=9)
    s = con(h, cadera=(.000, -.180, -.040), giro=(4, -14, 0), torso=(6, 2, 0), cabeza=(2, 10, 0), pieI=pie(-.105, 0, -.200, 4, -44), **espada((-.300, .880, .190), (.10, -.24, .96), (0, -1, -.3), u2=-.20, d=(.20, -.65, .30), d2=(-.1, -.7, .4), polo=(1.0, -.25, -.8)), boca=3, grune=(.2, .2))
    r = GU(cadera=(0, -.125, -.030), torso=(9, -4, 0)); return claves([(0, G0()), (.150, a), (.245, b), (.325, g), (.385, h), (.540, s), (.690, r), (TG, G0())])
def fx_ataque1(t, W, pos): c = fijo('a1', t, .345, al_suelo(en_bas(W, pos))); return junta(tierra(t, .335, c, 6, .55, .42), petalos(t, .330, c, 4, .55, .42, sube=.8))
def _ataque2():
    """La guadaña: siega de derecha a izquierda a ras del pasto, con toda la cintura."""
    D2 = dict(u2=.30); a = GU(cadera=(-.050, -.150, -.040), giro=(5, -50, 0), torso=(10, -34, 5), cabeza=(2, 66, -4), pieD=pie(.015, 0, .200, 0, 4), pieI=pie(-.115, 0, -.200, 0, -54), **espada((-.440, .870, .000), (-.93, -.04, .10), (.20, .30, -.95), d=(.05, -.70, .70), d2=(-.2, -.5, .8), polo=(1.0, -.2, -.6), polo2=(1.0, -.5, -.1), **D2), interes=(.6, .6))
    b = GU(cadera=(-.020, -.175, .030), giro=(7, -22, 0), torso=(11, -14, 2), cabeza=(3, 30, 0), pieD=pie(.020, 0, .260, 0, 8), pieI=pie(-.105, 0, -.200, 16, -44), **espada((-.330, .850, .340), (-.70, -.06, .72), (.72, .10, .70), d=(.10, -.70, .70), d2=(-.4, -.5, .7), polo=(1.0, -.2, -.6), polo2=(1.0, -.5, -.1), **D2), **{**FUERZA, 'boca': 8})
    g = GU(cadera=(.030, -.185, .075), giro=(8, 14, 0), torso=(12, 14, -3), cabeza=(3, -16, 2), pieD=pie(.020, 0, .310, 0, 14), pieI=pie(-.105, 0, -.195, 40, -32), **espada((-.110, .870, .560), (.05, -.05, 1), (1, .05, 0), d=(.40, -.50, .60), d2=(-.4, -.5, .7), polo=(1.0, -.25, -.45), polo2=(1.0, -.4, -.2), **D2), **{**FUERZA, 'grune': (.8, .8), 'boca': 17})
    h = con(g, cadera=(.045, -.170, .050), giro=(6, 34, 0), torso=(9, 32, -5), cabeza=(2, -46, 3), **espada((.130, .930, .470), (.86, .06, .40), (.45, .1, -.85), d=(.55, -.30, .55), d2=(.2, -.5, .8), polo=(1.0, -.25, -.3), polo2=(1.0, -.2, -.5), u2=.16), boca=9)
    s = con(h, cadera=(.042, -.155, .030), giro=(5, 38, 0), **espada((.140, .980, .420), (.90, .20, .05), (.1, .1, -1), d=(.50, -.20, .60), d2=(.3, -.4, .8), polo=(1.0, -.25, -.3), polo2=(1.0, -.2, -.5), u2=.16), boca=4, grune=(.2, .2)); r = GU(cadera=(.005, -.120, .0), giro=(5, -14, 0), torso=(9, 2, 0), cabeza=(2, 6, 0), **espada((-.180, .930, .330), (.52, .36, .78), (-.1, 1, -.2), u2=.30, d2=(.2, -.8, .4), polo=(1.0, -.3, -.8), polo2=(1.0, -.6, -.3)))
    return claves([(0, G0()), (.160, a), (.245, b), (.325, g), (.400, h), (.500, s), (.660, r), (TG, G0())])
def fx_ataque2(t, W, pos): c = fijo('a2', t, .325, en_bas(W, pos)*V(1, .4, 1)); return hojas(t, .300, c, 6, .75, .45, sube=.5)
def G_360(n=1): p = G0(); p['raiz_g'][1] = 360*n; return p
def _ataque3():
    """El molinete: se da la vuelta entera con la enagua inflada y el bastón de cola, y remata con un campanazo de arriba."""
    a = GU(raiz_g=(0, 34, 0), cadera=(.030, -.150, -.010), giro=(7, 0, 0), torso=(10, 26, 0), cabeza=(3, -40, 0), pieD=pie(.020, 0, .160, 0, 40), pieI=pie(-.080, .040, -.120, 20, 10), manoD=palma('D', (.520, 1.080, .220), (.85, .25, .30), (0, -.9, .3), .1, 'T'), **espada((-.360, 1.000, .400), (-.55, .55, .55), (.5, -.3, .7), d=(.20, .00, .95), polo=(1.0, -.2, -.5)), falda=.2, **{**RISA_, 'boca': 8})
    b = GU(raiz=(0, .090, .020), raiz_g=(0, 200, 0), cadera=(0, -.030, 0), giro=(2, 0, 0), torso=(0, 14, 0), cabeza=(-2, 30, 0), pieD=pie(-.020, .050, .060, 24, 10), pieI=pie(.010, .100, -.060, 0, -10, 40, 0, .7), manoD=palma('D', (.660, 1.260, .080), (.92, .36, .05), (0, -.6, .8), .05, 'T'), **espada((-.560, 1.260, .140), (-.80, .55, .10), (.1, .2, 1), d=(-.10, .30, .95), polo=(1.0, .1, -.5)), falda=.35, colaF=(.3, 0, 0, .3, 0), **RISA_)
    g = GU(raiz=(0, 0, .050), raiz_g=(0, 350, 0), cadera=(.010, -.220, .060), giro=(14, 4, 0), torso=(22, 6, 0), cabeza=(3, 2, 0), pieD=pie(.030, 0, .320, 0, 14), pieI=pie(-.095, 0, -.190, 44, -34), **espada((-.190, .930, .590), (.10, -.10, .99), (0, -1, -.1), u2=-.26, d=(.35, -.50, .40), d2=(-.3, -.6, .5), polo=(1.0, -.25, -.45)), falda=.1, **{**FUERZA, 'grune': (1, 1), 'boca': 24}, orejaD=(0, -40, 0), orejaI=(0, -40, 0))
    h = con(g, raiz_g=(0, 360, 0), cadera=(.010, -.255, .070), giro=(18, 4, 0), torso=(28, 6, 0), **espada((-.180, .790, .580), (.08, -.42, .90), (0, -.9, -.4), u2=-.26, d=(.35, -.50, .40), d2=(-.3, -.6, .5), polo=(1.0, -.25, -.45)), boca=12, falda=0, orejaD=(0, 6, 0), orejaI=(0, 6, 0)); s = con(h, cadera=(.010, -.240, .060), torso=(26, 6, 0), boca=4, grune=(.2, .2)); r = GU(raiz_g=(0, 360, 0), cadera=(0, -.140, .000), torso=(12, -2, 0))
    return claves([(0, G0()), (.090, a), (.210, b), (.325, g), (.380, h), (.500, s), (.680, r), (TG, G_360())])
def fx_ataque3(t, W, pos): c = fijo('a3', t, .350, al_suelo(en_bas(W, pos))); return junta(polvo(t, .345, c, 5, .8, .42, base=0, abre=.5), petalos(t, .335, c, 10, 1.0, .46, sube=.8), ondas(t, .330, c + V(0, .05, 0), 1, rx(math.pi/2), .5, 4.5, .38))
def _rasguño():
    """Sin bastón, excava: una mano, la otra, y tierra para todos lados."""
    pp = lambda l, c, d, n, ci=.42, po=(1.0, .1, -.4): {'mano' + l: palma(l, c, d, n, ci, 'R', polo=po, pulgar=.3)}
    a = GL(cadera=(-.010, -.135, -.040), giro=(2, -36, 0), torso=(0, 18, 0), cabeza=(4, 16, 0), **pp('D', (.400, 1.300, .420), (-.05, .70, .70), (0, -.6, .8)), **pp('I', (-.360, .980, .240), (.10, .50, .85), (0, -.6, .8))); b = GL(cadera=(.010, -.180, .060), giro=(10, -10, 0), torso=(16, -18, 0), cabeza=(6, 22, 0), pieD=pie(.015, 0, .270, 0, 8), pieI=pie(-.105, 0, -.200, 20, -44), **pp('D', (.200, .860, .620), (-.10, -.60, .80), (0, -.8, -.6), .5), **pp('I', (-.330, 1.300, .360), (.05, .70, .70), (0, -.6, .8)), **{**FUERZA, 'boca': 12})
    g = con(b, cadera=(.020, -.205, .080), giro=(12, 8, 0), torso=(20, 14, 0), cabeza=(6, -14, 0), pieD=pie(.015, 0, .300, 0, 8), pieI=pie(-.105, 0, -.195, 40, -38), **pp('D', (.360, .740, .200), (.05, -.80, -.30), (0, -.4, -.9), .5, (1.0, 0, -.8)), **pp('I', (-.150, .860, .680), (.10, -.60, .80), (0, -.8, -.6), .5), boca=18, grune=(.8, .8)); s = con(g, **pp('I', (-.300, .690, .260), (-.05, -.85, -.30), (0, -.4, -.9), .5, (1.0, 0, -.8)), **pp('D', (.390, .860, .300), (0, .20, .95), (0, -.9, .2)), torso=(20, 8, 0), boca=8)
    return claves([(0, GL0()), (.110, a), (.215, b), (.325, g), (.410, s), (.560, con(s, cadera=(.010, -.160, .030), torso=(13, 0, 0), boca=2)), (TG, GL0())])
def fx_rasguño(t, W, pos): return junta(tierra(t, .215, V(.18, .70, .75), 5, .45, .40, 0, 3), tierra(t, .325, V(-.14, .70, .80), 6, .50, .42, 5, 4))
def _palada():
    """Y con las dos manos a la vez saca un montón de tierra y se lo tira en la cara."""
    pp = lambda c, d, n, ci=.42, po=(1.0, .1, -.4): dict(manoD=palma('D', c, d, n, ci, 'R', polo=po, pulgar=.3), manoI=palma('I', V(*c)*V(-1, 1, 1), V(*d)*V(-1, 1, 1), V(*n)*V(-1, 1, 1), ci, 'R', polo=po, pulgar=.3))
    a = GL(cadera=(0, -.300, .000), giro=(18, -8, 0), torso=(26, 0, 0), cabeza=(-10, 4, 0), pieD=pie(.060, 0, .180, 0, 18), pieI=pie(-.090, 0, -.150, 10, -34), **pp((.170, .420, .440), (0, -.75, .65), (0, .65, .75), .5), interes=(.6, .6)); g = GL(cadera=(0, -.130, .070), giro=(0, -6, 0), torso=(-2, 0, 0), cabeza=(-6, 4, 0), pieD=pie(.060, 0, .270, 0, 14), pieI=pie(-.095, 0, -.170, 36, -34), **pp((.210, 1.080, .660), (0, .55, .85), (0, .85, -.5), .25), **{**FUERZA, 'grune': (.8, .8), 'boca': 20}, orejaD=(0, 14, 0), orejaI=(0, 14, 0)); h = con(g, torso=(-8, 0, 0), **pp((.330, 1.330, .480), (.15, .90, .40), (0, .4, -.9), .10), boca=12)
    return claves([(0, GL0()), (.170, a), (.225, con(a, cadera=(0, -.310, .010))), (.325, g), (.400, h), (.560, con(h, torso=(-3, 0, 0), boca=6)), (TG, GL0())])
def fx_palada(t, W, pos): return junta(tierra(t, .290, V(0, .85, .75), 12, .85, .48, sube=.9, sem=9), polvo(t, .170, V(0, .05, .55), 4, .5, .35, abre=.4))

# ------------------------------------------------------------------------------ cargar una habilidad
T_CAN = 1.20
B_CAN = dict(Q=(-.520, .960, .300), eje=(-.04, 1, .04), filo=(.4, 0, 1), polo=(1.0, -.35, -.55))
def CAN(**k): return GU(**{**dict(cadera=(.020, -.050, 0), giro=(1, -8, 3), torso=(4, 4, -5), cabeza=(17, 4, 6), parpadoD=.50, parpadoI=.50, cenoD=-8, cenoI=-8, cejaD=.06, cejaI=.06, boca=5, sonrie=(-.15, -.15), pupila=.9, interes=(.2, .2), pieD=pie(.000, 0, .050, 0, 14), pieI=pie(-.040, 0, .000, 0, -26), viento=.4, manoD=palma('D', (.130, 1.000, .560), (-.45, .20, .85), (0, 1, -.1), .22, 'T', polo=(1.0, -.8, -.2)), **espada(**B_CAN), abeja=(1, .30, 1.42, .86, -150, 1, 1)), **k})
def p_canta(t):
    """Tiene un brote en la palma y le canta bajito, para que crezca."""
    T = T_CAN; a = TAU*t/T; w = math.sin(a); c = math.cos(a); p = CAN(); mas(p, cadera=(.010*c, .008*w, 0), torso=(-1.2*w, 0, 1.6*c), cabeza=(1.4*w, 0, 3.0*c), respira=.8*w, boca=2.5*w, manoD=mm(.006*c, .014*w, .004*w), manoI=mm(0, .006*w, 0), gola=.04 + .03*w); mece(p, t, T, .9); p['abeja'][1:4] += (.12*c, .05*math.sin(2*a), .10*w); return p
def fx_canta(t, W, pos): c = palma_c(W, pos, 'D') + V(0, .035, .01); a = TAU*t/T_CAN; return {'BrotG': (c, rz(.10*math.sin(a)) @ ry(.25*math.cos(a)), 1.55 + .10*math.sin(a)), **{f'PetF{i}': (c + V(math.cos(g)*.24, .10 + .06*math.sin(2*g), math.sin(g)*.24), ry(-g) @ rz(.6), 1.5) for i in range(5) for g in (a + TAU*i/5,)}, **{'Nota0': (en_boca(W, pos) + V(-.10 - .22*u, .02 + .42*u, .06), rz(.3*math.sin(6*u)), 1.3*nace(u, .2, .4)) for u in (t/T_CAN,)}}

# ------------------------------------------------------------------------------ tótem: curar y proteger
T_TOT = 1.15
def _totem():
    """Planta: levanta el bastón y lo hunde como quien entierra un bulbo. Después aprieta la tierra con la patita, tap, tap."""
    D2 = dict(u2=.22); a = GU(cadera=(0, .000, -.010), giro=(-2, -8, 0), torso=(-9, 0, 0), cabeza=(-6, 4, 0), pieD=pie(.040, .030, .120, 0, 14, 8), pieI=pie(-.060, 0, -.090, 14, -28), **espada((-.200, 1.120, .500), (-.02, 1, -.04), (.2, 0, 1), polo=(1.0, -.1, -.4), polo2=(1.0, -.2, -.2), d2=(-.4, .1, .9), **D2), **{**TIERNA, 'boca': 9})
    g = GU(cadera=(0, -.215, .010), giro=(11, -4, 0), torso=(15, 0, 0), cabeza=(6, 2, 0), pieD=pie(.050, 0, .130, 0, 16), pieI=pie(-.065, 0, -.080, 0, -28), **espada((-.180, .845, .560), (0, 1, -.04), (.1, 0, 1), polo=(1.0, -.4, -.5), polo2=(1.0, -.4, -.2), d2=(-.4, .0, .9), **D2), **{**TIERNA, 'boca': 15}, gola=.15)
    up = con(g, cadera=(-.020, -.060, 0), giro=(1, -6, -2), torso=(0, 0, 3), cabeza=(8, 2, 8), pieD=pie(.020, .090, .240, 0, 10, -14), sonrie=(1, 1), boca=11, lengua=(.25, .2), gola=.0); ap = con(up, pieD=pie(.020, 0, .300, 0, 10), cadera=(-.005, -.075, .010), cabeza=(10, 2, -5)); return claves([(0, G0()), (.090, a), (.185, g), (.290, con(g, cadera=(0, -.190, .005), torso=(12, 0, 0))), (.460, up), (.560, ap), (.660, up), (.760, ap), (.900, con(ap, cadera=(0, -.090, 0), boca=6)), (T_TOT, G0())])
def fx_totem(t, W, pos): c = V(-.18, .02, .56); return junta(tierra(t, .175, c, 9, .65, .50), polvo(t, .180, c, 4, .7, .42, abre=.45), florece(t, .240, c, 6, .42, .88), petalos(t, .185, c, 8, .9, .85, sube=.8))
T_TOQ = 1.05
def _toque():
    """No toca: sopla. Lleva los pétalos en la palma, infla los cachetes y se los manda al amigo."""
    B = espada((-.500, .960, .300), (-.16, .97, .10), (.35, 0, 1), polo=(1.0, -.3, -.55)); a = GU(cadera=(-.010, -.085, -.040), giro=(0, -18, 0), torso=(-5, -4, 0), cabeza=(-5, 14, -4), manoD=palma('D', (.080, 1.130, .660), (-.55, .10, .80), (0, 1, .1), .10, 'R', polo=(1.0, -.6, -.2)), **B, **{**TIERNA, 'boca': 13, 'sonrie': (.4, .4)}, gola=.12); g = GU(cadera=(.010, -.095, .070), giro=(5, -8, 0), torso=(8, -6, 0), cabeza=(4, 8, 5), asoma=(.045, -.010), pieD=pie(.015, 0, .270, 0, 8), pieI=pie(-.100, 0, -.190, 26, -40), manoD=palma('D', (.110, 1.120, .830), (-.10, .10, 1), (0, 1, -.1), .02, 'R', polo=(1.0, -.6, -.2)), **B, **{**TIERNA, 'boca': 6, 'sonrie': (-.55, -.55), 'parpadoD': .55, 'parpadoI': .55}); f = con(g, asoma=(0, 0), cabeza=(-4, 8, 9), manoD=palma('D', (.300, 1.240, .740), (.10, .80, .58), (0, -.4, .9), .05, 'R', polo=(1.0, -.6, -.2)), feliz=1.0, sonrie=(1, 1), boca=11)
    def suma(p, t): menea(p, t, tramo(t, .34, .95, .1, .15), 2.6, 18, 2)
    return claves([(0, G0()), (.085, a), (.170, g), (.340, con(g, boca=5)), (.480, f), (.780, con(f, cabeza=(-4, 8, 3))), (T_TOQ, G0())], suma=suma)
def fx_toque(t, W, pos):
    d = {}; c = fijo('toq', t, .165, en_boca(W, pos) + V(.02, .02, .10)); az = random.Random(3)
    for i in range(10): u = (t - .155 - .020*i)/.62; g = i*2.4; r = .06 + .30*u; d.update({f'PetF{i}': (c + V(math.cos(g + 2*u)*r, math.sin(g + 2*u)*r*.7 + .10*math.sin(math.pi*u), .05 + 1.25*u), ry(g + 3*u) @ rx(4*u), 1.8*nace(u, .10, .35))} if 0 < u < 1 else {})
    for i in range(2): u = (t - .20 - .13*i)/.60; d.update({f'Corazon{i}': (c + V((.12 - .24*i)*u, .10 + .30*u, .2 + .8*u), rz(.2*math.sin(5*u + i)), 1.2*nace(u, .2, .35))} if 0 < u < 1 else {})
    return d
T_SEM = 1.10
def _semilla():
    """Siembra al voleo: mete la mano en la bolsita, y con un arco grande del brazo reparte."""
    B = espada((-.500, .960, .300), (-.16, .97, .10), (.35, 0, 1), polo=(1.0, -.3, -.55)); a = GU(cadera=(.010, -.110, -.040), giro=(4, -34, 0), torso=(9, -14, -3), cabeza=(14, 30, 4), manoD=palma('D', (.215, .830, .330), (-.30, -.70, .55), (-.2, .4, -.9), .55, 'T', polo=(1.0, .0, -.5)), **B, **TIERNA); g = GU(cadera=(-.010, -.085, .060), giro=(2, 4, 0), torso=(-1, 14, 3), cabeza=(-3, -10, 4), pieD=pie(.015, 0, .270, 0, 12), pieI=pie(-.100, 0, -.185, 30, -38), manoD=palma('D', (.520, 1.200, .480), (.55, .35, .75), (0, .9, -.35), .05, 'R', polo=(1.0, -.5, -.3)), **B, **{**TIERNA, 'boca': 14}); f = con(g, giro=(0, 14, 0), torso=(-4, 24, 4), cabeza=(-4, -26, 4), manoD=palma('D', (.720, 1.330, .110), (.90, .40, .10), (0, .7, .6), .0, 'R', polo=(1.0, -.3, -.4)), boca=9)
    def suma(p, t): menea(p, t, tramo(t, .3, .95, .1, .15), 2.6, 18, 2)
    return claves([(0, G0()), (.090, a), (.190, g), (.300, f), (.640, con(f, cabeza=(-4, -22, -5), manoD=palma('D', (.640, 1.240, .220), (.85, .30, .35), (0, .8, .5), .1, 'R', polo=(1.0, -.4, -.4)))), (T_SEM, G0())], suma=suma)
def fx_semilla(t, W, pos):
    d = {}; c = fijo('sem', t, .185, palma_c(W, pos, 'D') + V(0, .05, .05))
    for i in range(6): u = (t - .185 - .012*i)/.55; g = -.55 + .22*i; d.update({f'Tierra{i}': (c + V(math.sin(g)*1.0*u, .75*u - 1.6*u*u, math.cos(g)*1.0*u), ry(4*u), .9*nace(u, .06, .2))} if 0 < u < 1 else {})
    return junta(d, petalos(t, .190, c, 5, .45, .60, sube=.4))
T_CIR = 1.45
def _circulo():
    """Toca a reunión: el bastón arriba y tres campanadas, tan, tan, tan. Donde llega el sonido, florece."""
    a = GU(cadera=(0, -.150, -.010), giro=(8, -10, 0), torso=(11, 0, 0), cabeza=(6, 4, 0), pieD=pie(.030, 0, .120, 0, 16), pieI=pie(-.050, 0, -.080, 0, -28), **espada((-.330, .930, .420), (-.10, .97, .10), (.3, 0, 1), u2=.20, d2=(-.4, 0, .9), polo=(1.0, -.2, -.5), polo2=(1.0, -.5, -.1)), **{**TIERNA, 'boca': 8})
    g = GU(cadera=(0, .010, 0), giro=(-1, -4, 0), torso=(-7, 0, 0), cabeza=(-12, 4, 0), pieD=pie(.030, 0, .100, 20, 16), pieI=pie(-.050, 0, -.060, 20, -28), manoD=palma('D', (.600, 1.330, .260), (.65, .72, .22), (0, -.4, .9), .05, 'T', polo=(1.0, -.3, -.4)), **espada((-.470, 1.500, .240), (-.06, 1, .03), (.3, 0, 1), d=(.1, .5, .85), polo=(1.0, .0, -.4)), **{**TIERNA, 'boca': 18}, gola=.1)
    def suma(p, t):
        k = tramo(t, .16, 1.12, .06, .14); w = math.sin(TAU*(t - .17)*1.6); q = p['manoI']; R = rz(-.30*k*w); q[3:6], q[6:9] = R @ q[3:6], R @ q[6:9]; q[0] += .055*k*w; mas(p, cadera=(.045*k*w, .012*k*abs(w), 0), giro=(0, 0, -5*k*w), torso=(0, 0, 9*k*w), cabeza=(0, 0, -11*k*w), cola=(0, 16*k*w, 14*k*math.sin(TAU*(t - .25)*1.6))); p['pieD'][3] += 10*k*max(0, -w); p['pieI'][3] += 10*k*max(0, w)
    return claves([(0, G0()), (.085, a), (.180, g), (1.05, g), (1.20, GU(cadera=(0, -.090, 0), torso=(4, 0, 0), **{**TIERNA, 'boca': 6})), (T_CIR, G0())], suma=suma)
def fx_circulo(t, W, pos): c = pos['Campana'] - V(0, .12, 0) if 'Campana' in pos else en_bas(W, pos); return junta(ondas(t, .180, c, 3, I3, .4, 3.4, .50, .31), florece(t, .190, V(0, .02, 0), 6, .95, 1.10, fase=.4, cada=.045, e=2.3), petalos(t, .19, c, 8, .7, .95, sube=.3))
T_ESP = 2.00
def _espiritu():
    """La grande: se arrodilla, apoya la frente en el bastón y pide permiso. La tierra le contesta, y ella abre los brazos para que salga todo lo que ha enterrado."""
    B = dict(Q=(-.180, .900, .600), eje=(-.03, 1, -.02), filo=(.1, 0, 1), u2=-.14, d2=(-.5, .1, .8), polo=(1.0, -.4, -.4), polo2=(1.0, -.6, -.2)); a = GU(cadera=(0, -.330, -.050), giro=(12, 0, 0), torso=(16, 0, 0), cabeza=(24, 0, 0), pieD=pie(.020, 0, .180, 0, 10), pieI=pie(-.040, 0, -.300, 62, -10), **espada(**B), **{**TIERNA, 'parpadoD': 1, 'parpadoI': 1, 'boca': 0, 'sonrie': (.5, .5)})
    g = QUI(cadera=(0, .010, .020), giro=(-3, 0, 0), torso=(-13, 0, 0), cabeza=(-20, 0, 0), pieD=pie(.050, 0, .100, 18, 16), pieI=pie(-.060, 0, -.080, 18, -26), manoD=palma('D', (.720, 1.420, .200), (.70, .70, .10), (0, .4, .9), .0, 'T', polo=(1.0, -.2, -.3)), espL=(1, -.720, .884, .260, -.04, 1, .02, .4, 0, 1), feliz=1.0, **{**TIERNA, 'boca': 22, 'sonrie': (1, 1)}, gola=.25, viento=.8, colaF=(.8, 0, 0, 0, 0), falda=.5, orejaD=(0, -20, 0), orejaI=(0, -20, 0), abeja=(1, .30, 2.30, .30, 40, 1, 1)); g['manoI'][:] = palma('I', (-.720, 1.420, .200), (-.70, .70, .10), (0, .4, .9), .0, 'T', polo=(1.0, -.2, -.3))
    def suma(p, t): k = tramo(t, .50, 1.55, .15, .25); w = math.sin(TAU*t*1.5); mas(p, cadera=(.03*k*w, 0, 0), torso=(0, 0, -4*k*w), cabeza=(0, 0, 6*k*w), manoD=mm(0, .04*k*w, 0), manoI=mm(0, -.04*k*w, 0), cola=(0, 12*k*w, 0), respira=.8*k)
    return claves([(0, G0()), (.170, a), (.340, con(a, cadera=(0, -.340, -.050))), (.560, g), (1.42, g), (1.57, con(g, giro=(2, 0, 0), torso=(-2, 0, 0), cabeza=(-6, 0, 3), espL=(0, *g['espL'][1:]), feliz=0, **espada((-.480, .960, .430), (-.12, .42, .90), (.2, -1, .3), polo=(1.0, -.4, -.4)), manoD=palma('D', (.460, 1.060, .460), (.10, .60, .70), (-.6, .2, .6), .3, 'R', polo=(1.0, -.4, -.2)))), (1.76, GU(cadera=(0, -.060, 0), torso=(0, 0, 0), cabeza=(-4, 0, 5), espL=(.0, *BAS[1:]), **{**TIERNA, 'boca': 12})), (T_ESP, G0())], suma=suma)
def fx_espiritu(t, W, pos):
    d = {}
    for i in range(10): u = (t - .30 - .07*i)/1.05; g = TAU*(i*.381) + 3.6*max(0, u); d.update({f'PetF{i}': (V(math.sin(g)*(1.0 - .35*u), .10 + 2.6*u, math.cos(g)*(1.0 - .35*u)), ry(g) @ rz(.6), 2.2*nace(u, .12, .35))} if 0 < u < 1 else {})
    return junta(d, florece(t, .30, V(0, .02, 0), 6, .85, 1.35, cada=.06, e=2.4), ondas(t, .22, V(0, .05, .1), 3, rx(math.pi/2), .5, 8.0, .75, .28))

# ------------------------------------------------------------------------------ río: agua que empuja y agua que cura
T_PEZ = .95
def _pez():
    """El río se saca de abajo: mete el gancho en el agua y lo levanta de un tirón, con el salmón arriba."""
    a = GU(cadera=(-.030, -.205, -.040), giro=(12, -34, 0), torso=(18, -10, 3), cabeza=(-4, 30, 0), **espada((-.300, .760, .270), (.20, -.62, .72), (0, .8, .6), u2=-.30, d=(.1, -.5, .8), d2=(-.3, -.5, .7), polo=(1.0, -.2, -.6)), **FUERZA); g = GU(cadera=(.015, -.110, .080), giro=(2, 0, 0), torso=(0, 6, 0), cabeza=(-6, 0, 0), pieD=pie(.015, 0, .300, 0, 8), pieI=pie(-.105, 0, -.190, 40, -36), **espada((-.250, 1.080, .520), (.06, .52, .85), (0, .85, -.5), u2=-.30, d=(.25, .30, .80), d2=(-.4, -.2, .8), polo=(1.0, -.2, -.5)), **{**FUERZA, 'grune': (.8, .8), 'boca': 20}, gola=.2); h = con(g, torso=(-6, 4, 0), **espada((-.330, 1.230, .430), (-.02, .82, .56), (0, .6, -.8), u2=-.30, d=(.25, .40, .80), d2=(-.4, -.1, .8), polo=(1.0, -.1, -.5)), boca=8)
    return claves([(0, G0()), (.085, a), (.170, g), (.250, h), (.420, con(h, torso=(-3, 2, 0), boca=3)), (.640, GU(cadera=(0, -.115, .0), torso=(7, 0, 0))), (T_PEZ, G0())])
def fx_pez(t, W, pos): c = fijo('pez', t, .150, V(.05, .30, 1.05)); return junta(gotas(t, .140, c, 10, .60, .50, alto=.95, hacia=(0, .2, .5)), petalos(t, .160, c, 4, .5, .5, sube=.9))
T_LLU = 1.45
def _lluvia():
    """La lluvia sale de una regadera, ¿de dónde más? La levanta bien alto y riega a todos los suyos."""
    B = espada((-.500, .930, .300), (-.06, 1, .04), (.4, 0, 1), polo=(1.0, -.4, -.55)); g = GU(cadera=(-.030, .000, 0), giro=(0, -6, -3), torso=(-8, 4, 5), cabeza=(-14, 16, 6), pieD=pie(.030, 0, .110, 14, 14), pieI=pie(-.050, 0, -.070, 0, -28), manoD=puño('D', (.560, 1.560, .260), (0, .25, 1), (.30, .90, -.2), 'T', polo=(1.0, -.2, -.3)), **B, **{**TIERNA, 'boca': 13})
    def suma(p, t):
        k = tramo(t, .14, 1.08, .06, .16); f = TAU*(t - .14)*1.1; mas(p, manoD=(.10*k*math.sin(f), .02*k*math.cos(2*f), .05*k*math.cos(f), *[0]*14), torso=(0, 5*k*math.sin(f), 0), cabeza=(0, 7*k*math.sin(f), 0)); q = p['manoD']; R = rx(math.radians(48*k)); q[3:6], q[6:9] = R @ q[3:6], R @ q[6:9]; menea(p, t, .6*k, 2.2, 18, 1)
    return claves([(0, G0()), (.130, g), (.70, con(g, feliz=1.0, cabeza=(-16, 12, -4))), (1.05, con(g, cabeza=(-14, 18, 8))), (T_LLU, G0())], suma=suma)
def fx_lluvia(t, W, pos):
    k = nace((t - .02)/1.24, .10, .10)
    if k < .02: return {}
    p = palma_c(W, pos, 'D'); M = W['ManoD']; a = uni(M @ E_['e'].ma['D']['a']); d = uni(cruz(cruz(Y1, a), Y1)); inc = math.asin(max(-1, min(1, -a[1]))); R_ = lleva(Z_, d) @ rx(inc); o = p + R_ @ V(0, -.115, .090)*1.6; pico = o + R_ @ V(0, .095, .255)*1.6; D = {'RegaderaG': (o, R_, 1.6*k)}; z = tramo(t, .17, 1.10, .05, .12)
    if z > .02:
        for i in range(10): u = (t*2.2 + i/10) % 1.0; g = i*2.4; D[f'Rocio{i}'] = (pico + d*(.05 + .75*u) + cruz(Y1, d)*(.16*math.sin(g))*(.3 + u) + V(0, .30*u - 2.0*u*u, 0), lleva(Y1, -uni(d*.75 + V(0, .30 - 4.0*u, 0))), 2.3*z*nace(u, .06, .2))
    return D
T_MAR = 1.05
def _marea():
    """La ola: barre el suelo con el bastón y empuja con las caderas, como quien saca el agua de la cocina."""
    a = GU(cadera=(-.040, -.190, -.050), giro=(9, -40, 0), torso=(14, -20, 4), cabeza=(2, 46, 0), pieD=pie(.015, 0, .170, 0, 4), pieI=pie(-.115, 0, -.200, 0, -50), **espada((-.430, .780, .100), (-.60, -.42, .55), (.5, -.2, .8), u2=-.30, d=(.05, -.70, .60), d2=(-.2, -.5, .8), polo=(1.0, -.1, -.6)), **FUERZA)
    g = GU(cadera=(.030, -.170, .100), giro=(9, 4, 0), torso=(12, 10, -3), cabeza=(0, -8, 0), pieD=pie(.020, 0, .330, 0, 12), pieI=pie(-.105, 0, -.190, 46, -34), **espada((-.150, .850, .580), (.10, -.34, .93), (1, 0, 0), u2=-.30, d=(.35, -.50, .60), d2=(-.4, -.4, .7), polo=(1.0, -.25, -.45)), **{**FUERZA, 'grune': (.7, .7), 'boca': 20}, gola=.25)
    h = con(g, cadera=(.050, -.150, .090), giro=(6, 26, 0), torso=(6, 20, -4), cabeza=(0, -34, 2), **espada((.040, .960, .560), (.55, .10, .82), (.6, .6, -.4), u2=-.26, d=(.45, -.30, .60), d2=(0, -.5, .8), polo=(1.0, -.25, -.4)), boca=9)
    return claves([(0, G0()), (.085, a), (.185, g), (.300, h), (.440, con(h, boca=4)), (.700, GU(cadera=(0, -.115, .010))), (T_MAR, G0())])
def fx_marea(t, W, pos): return junta(gotas(t, .150, V(0, .20, .80), 10, 1.0, .55, alto=.8, hacia=(0, 0, .8)), petalos(t, .17, V(0, .3, .9), 6, .9, .6, sube=.6), ondas(t, .15, V(0, .06, .6), 2, rx(math.pi/2), .5, 6.0, .5, .10))
T_TOR = 1.30
def _torrente():
    """El bastón es la manguera, y viene con demasiada presión: el chorro se le escapa para todos lados y ella se muere de la risa."""
    D2 = dict(u2=-.34); a = GU(cadera=(-.010, -.160, -.060), giro=(6, -28, 0), torso=(8, -8, 0), cabeza=(4, 24, 0), pieD=pie(.020, 0, .220, 0, 8), pieI=pie(-.110, 0, -.230, 0, -48), **espada((-.260, .900, .260), (.10, .06, .99), (0, -1, 0), d=(.1, -.7, .6), d2=(-.5, -.5, .6), polo=(1.0, -.2, -.7), polo2=(1.0, -.4, -.3), **D2), **FUERZA); g = GU(cadera=(0, -.205, .040), giro=(6, -22, 0), torso=(4, -8, 0), cabeza=(-3, 20, 0), pieD=pie(.025, 0, .330, 0, 8), pieI=pie(-.110, 0, -.270, 16, -48), **espada((-.200, .930, .540), (.06, .06, 1), (0, -1, 0), d=(.2, -.6, .7), d2=(-.6, -.4, .6), polo=(1.0, -.3, -.6), polo2=(1.0, -.5, -.2), **D2), **{**RISA_, 'parpadoD': .35, 'parpadoI': .35}, gola=.2, viento=1.4, orejaD=(10, -24, 0), orejaI=(10, -24, 0))
    def suma(p, t):
        k = tramo(t, .18, .84, .04, .12); f = TAU*(t - .18)*3.0; w, c = math.sin(f), math.sin(f*1.62 + 1); q = p['manoI']; R = ry(.13*k*w) @ rx(-.12*k*c); q[3:6], q[6:9] = R @ q[3:6], R @ q[6:9]; mas(p, manoI=mm(.030*k*w, .035*k*c, 0), cadera=(.022*k*w, .010*k*c, -.060*k*suave((t - .18)/.6)), torso=(3*k*c, 5*k*w, 3*k*w), cabeza=(2*k*c, -4*k*w, 5*k*c)); p['pieD'][2] -= .05*k*suave((t - .18)/.6)
        L = np.array(p['manoD']); L[:3] += (.030*k*w, .010*k*c, 0); p['manoD'] = L
    return claves([(0, G0()), (.090, a), (.180, g), (.82, g), (.98, GU(cadera=(0, -.110, 0), **{**RISA_, 'boca': 10})), (T_TOR, G0())], suma=suma)
def fx_torrente(t, W, pos):
    c = en_bas(W, pos, 1.10); ax = uni(W['Mandoble'] @ E_['e'].ma['I']['a']); s, n = marco(ax, Y1); d = {}; k = tramo(t, .17, .86, .05, .12)
    if k > .02:
        for i in range(10): u = (t*3.4 + i/10) % 1.0; g = i*2.4; d[f'Rocio{i}'] = (c + ax*(.10 + 1.15*u) + (s*math.cos(g) + n*math.sin(g))*(.05 + .22*u) - V(0, .25*u*u, 0), lleva(Y1, -uni(ax + (s*math.cos(g) + n*math.sin(g))*.35 - V(0, .4*u, 0))), 2.5*k*nace(u, .10, .4))
        for i in range(3): u = (t*2.0 + i/3) % 1.0; d[f'PetF{i}'] = (c + ax*(.10 + 1.2*u) + (s*math.cos(i*2 + 5*u) + n*math.sin(i*2 + 5*u))*.18, ry(9*u + i) @ rx(7*u), 1.7*k*nace(u, .12, .35))
    return d
T_TOE = 1.75
def _tormenta():
    """Tormenta de primavera: gira, gira y gira con el bastón al viento, cada vez más rápido, y a los 0,80 la suelta (0,20 del lanzamiento y 0,60 de retraso)."""
    a = GU(raiz_g=(0, -30, 0), cadera=(0, -.190, 0), giro=(9, 0, 0), torso=(12, -26, 0), cabeza=(2, 40, 0), pieD=pie(.030, 0, .110, 0, 20), pieI=pie(-.060, 0, -.090, 0, -26), manoD=palma('D', (.560, .880, .240), (.85, -.10, .40), (0, -.9, .3), .1, 'T'), **espada((-.480, .900, .200), (-.80, .42, .20), (0, -.4, 1), d=(0, -.2, 1), polo=(1.0, -.2, -.5)), **{**RISA_, 'boca': 8})
    b = GU(raiz_g=(0, 200, 0), cadera=(0, .010, 0), giro=(0, 0, 0), torso=(-5, 10, 0), cabeza=(-10, 0, 0), pieD=pie(-.030, 0, .040, 34, 8), pieI=pie(.010, .060, -.040, 20, -10), manoD=palma('D', (.700, 1.420, .060), (.85, .50, .05), (0, -.4, .9), .0, 'T'), **espada((-.560, 1.380, .080), (-.78, .60, .05), (0, .1, 1), d=(-.2, .5, .85), polo=(1.0, .1, -.4)), falda=.40, colaF=(.2, 0, 0, .4, 0), viento=0, ala=(.9, .7), orejaD=(0, -36, 0), orejaI=(0, -36, 0), **RISA_)
    c_ = con(b, raiz=(0, .10, 0), raiz_g=(0, 640, 0), cabeza=(-14, 0, 0)); g = GU(raiz_g=(0, 720, 0), cadera=(0, -.255, .060), giro=(17, 0, 0), torso=(24, 0, 0), cabeza=(-6, 0, 0), pieD=pie(.050, 0, .290, 0, 14), pieI=pie(-.085, 0, -.170, 40, -30), manoD=palma('D', (.400, .760, .620), (.25, -.30, .92), (0, -.95, -.3), .0, 'R', polo=(1.0, -.3, -.3)), **espada((-.300, .860, .580), (-.05, -.12, .99), (0, -1, -.1), d=(.3, -.5, .7), polo=(1.0, -.2, -.5)), **{**FUERZA, 'grune': (1, 1), 'boca': 26}, gola=.4)
    return claves([(0, G0()), (.130, a), (.400, b), (.700, c_), (.800, g), (1.08, con(g, boca=8, cadera=(0, -.235, .055), gola=.15)), (1.40, GU(raiz_g=(0, 720, 0), cadera=(.030, -.115, 0), torso=(8, 0, 6), cabeza=(6, 0, -10), **{**RISA_, 'boca': 12})), (T_TOE, G_360(2))])
def fx_tormenta(t, W, pos):
    d = {}; k = tramo(t, .12, .82, .12, .06)
    if k > .02:
        y = suave((t - .10)/.60)
        for i in range(10): g = TAU*(1.4*t + 1.2*t*t + i/10); d[f'PetF{i}'] = (V(math.cos(g)*(.55 + .35*(i % 3)/2), .20 + (.4 + 1.8*y)*((i*.37) % 1), math.sin(g)*(.55 + .35*(i % 3)/2)), ry(-g) @ rz(.6), 2.1*k)
        for i in range(10): g = TAU*(1.8*t + 1.2*t*t + i/10 + .05); d[f'Rocio{i}'] = (V(math.cos(g)*.80, .15 + (.3 + 1.7*y)*((i*.62) % 1), math.sin(g)*.80), lleva(Y1, -uni(V(-math.sin(g), .5, math.cos(g)))), 2.2*k)
        return d
    return junta(gotas(t, .800, V(0, .05, .95), 10, 1.3, .60), petalos(t, .800, V(0, .1, .95), 10, 1.5, .85, sube=.7), ondas(t, .800, V(0, .05, .9), 2, rx(math.pi/2), .6, 8.0, .55, .10))

# ------------------------------------------------------------------------------ bosque: raíces, corteza y ramas
T_RAI = 1.35
def _raices():
    """Engancha una raíz con el bastón y tira: no sale, no sale… ¡salió! A los 0,50 aparecen a los pies del otro."""
    D2 = dict(u2=-.30, polo2=(1.0, -.4, -.3)); a = GU(cadera=(.010, -.250, .070), giro=(16, -10, 0), torso=(25, 0, 0), cabeza=(-8, 6, 0), pieD=pie(.020, 0, .310, 0, 10), pieI=pie(-.105, 0, -.190, 30, -38), **espada((-.200, .800, .560), (.04, -.52, .85), (0, -.85, -.5), d=(.3, -.5, .5), d2=(-.3, -.6, .5), polo=(1.0, -.2, -.5), **D2), **FUERZA)
    t1 = con(a, cadera=(0, -.235, -.060), giro=(2, -18, 0), torso=(4, -4, 0), cabeza=(4, 14, 0), pieI=pie(-.105, 0, -.240, 0, -48), **espada((-.260, .860, .300), (.06, -.42, .90), (0, -.9, -.4), d=(.2, -.6, .5), d2=(-.2, -.7, .5), polo=(1.0, -.2, -.8), **D2), grune=(.9, .9), boca=8); t2 = con(t1, cadera=(0, -.250, -.110), torso=(-2, -4, 0), cabeza=(8, 14, 0), parpadoD=.7, parpadoI=.7)
    u_ = GU(cadera=(-.010, -.150, -.080), giro=(-6, -28, 0), torso=(-14, -6, 0), cabeza=(-4, 24, 0), pieD=pie(.020, .050, .250, 0, 8, -20), pieI=pie(-.110, 0, -.280, 0, -50), **espada((-.330, 1.120, .330), (.04, .70, .71), (0, .7, -.7), d=(.2, .3, .8), d2=(-.3, 0, .9), polo=(1.0, -.1, -.6), **D2), **{**FUERZA, 'grune': (.3, .3), 'sonrie': (.8, .8)}, boca=22, gola=.2, orejaD=(0, 12, 0), orejaI=(0, 12, 0))
    def suma(p, t): k = tramo(t, .20, .46, .04, .03); mas(p, cadera=(.006*k*math.sin(TAU*t*13), 0, .012*k*math.sin(TAU*t*8)), manoI=mm(.006*k*math.sin(TAU*t*17), 0, .010*k*math.sin(TAU*t*8)))
    return claves([(0, G0()), (.120, a), (.240, t1), (.440, t2), (.500, u_), (.62, con(u_, cadera=(0, -.120, -.090), torso=(-17, -6, 0))), (.92, GU(cadera=(0, -.110, -.040), torso=(4, -8, 0), **{**RISA_, 'boca': 14})), (T_RAI, G0())], suma=suma)
def fx_raices(t, W, pos): c = V(.03, .04, 1.05); return junta(tierra(t, .115, c, 5, .5, .40, 0), polvo(t, .115, c, 3, .6, .40, base=0, abre=.40), tierra(t, .480, c, 7, .95, .60, 5, 12), polvo(t, .480, c, 4, .8, .42, base=4, abre=.45), hojas(t, .490, c, 6, .8, .75, sube=.8))
T_ROB = 1.35
def _roble():
    """Hace el árbol, como en las clases de estirarse: un pie en la rodilla, las palmas juntas… y le salen ramas."""
    P_ = dict(espL=(1, -.720, .884, .260, -.04, 1, .02, .4, 0, 1)); J = lambda y: dict(manoD=palma('D', (.045, y, .480), (-.05, .98, .18), (-1, 0, 0), .0, 'T', polo=(1.0, -.5, .1)), manoI=palma('I', (-.045, y, .480), (.05, .98, .18), (1, 0, 0), .0, 'T', polo=(1.0, -.5, .1))); a = GU(cadera=(0, -.190, 0), giro=(9, 0, 0), torso=(14, 0, 0), cabeza=(14, 0, 0), pieD=pie(.000, 0, .030, 0, 10), pieI=pie(-.020, 0, .010, 0, -12), **J(.960), **P_, **{**TIERNA, 'parpadoD': 1, 'parpadoI': 1, 'boca': 0, 'sonrie': (.6, .6)})
    g = GU(cadera=(.100, .005, 0), giro=(0, 0, 2), torso=(-4, 0, -2), cabeza=(-5, 0, 0), pieD=pie(-.060, 0, .000, 0, 8), pieI=pie(.090, .330, .080, 0, -62, 20, 0, 0), **J(1.080), **P_, **{**TIERNA, 'parpadoD': 1, 'parpadoI': 1, 'boca': 0}, gola=.2)
    r = con(g, torso=(-7, 0, -2), cabeza=(-7, 0, 5), manoD=palma('D', (.740, 1.460, .080), (.66, .75, .05), (0, .3, .95), .12, 'T', polo=(1.0, -.3, -.4)), manoI=palma('I', (-.740, 1.460, .080), (-.66, .75, .05), (0, .3, .95), .12, 'T', polo=(1.0, -.3, -.4)), parpadoD=.0, parpadoI=.12, boca=9, sonrie=(1, 1), colaF=(.7, 0, 0, 0, 0))
    def suma(p, t): k = tramo(t, .30, 1.08, .10, .14); w = math.sin(TAU*t*1.35); mas(p, cadera=(.022*k*w, 0, 0), giro=(0, 0, 3*k*w), torso=(0, 0, -7*k*w), cabeza=(0, 0, 9*k*w), manoD=mm(0, .06*k*w, 0), manoI=mm(0, -.06*k*w, 0))
    return claves([(0, G0()), (.100, a), (.215, g), (.420, r), (1.00, r), (1.14, GU(cadera=(0, -.080, 0), torso=(2, 0, 0), espL=(0, *BAS[1:]))), (T_ROB, G0())], suma=suma)
def fx_roble(t, W, pos): return junta(hojas(t, .200, V(0, .95, .1), 6, 1.1, .95, sube=.7), ondas(t, .195, V(0, .05, 0), 2, rx(math.pi/2), .4, 5.0, .55, .14), {f'HojaF{i}': (palma_c(W, pos, 'D' if i % 2 else 'I') + V((.05 if i % 2 else -.05)*(i//2), .07 + .05*(i//2), 0), rz((-.5 if i % 2 else .5)*(1 + i//2)*.7), 1.7*nace((t - .48)/.62, .12, .15)) for i in range(4)} if t > .49 else {})
T_ESN = 1.05
def _espinas():
    """La rosa también pincha: se abraza sola, chiquita, y se abre de golpe con todas las puntas para afuera."""
    P_ = dict(espL=(1, -.720, .884, .260, -.04, 1, .02, .4, 0, 1)); a = GU(cadera=(0, -.235, -.020), giro=(12, 0, 0), torso=(20, 0, 0), cabeza=(18, 0, 0), pieD=pie(.010, 0, .080, 0, 10), pieI=pie(-.030, 0, -.060, 0, -18), manoD=palma('D', (-.200, 1.060, .350), (-.90, .30, -.20), (0, 0, -1), .2, 'T', polo=(1.0, -.5, .3)), manoI=palma('I', (.180, .950, .380), (.90, .30, -.20), (0, 0, -1), .2, 'T', polo=(1.0, -.5, .3)), **P_, **{**FUERZA, 'parpadoD': .9, 'parpadoI': .9}, gola=-.05)
    g = GU(cadera=(0, -.090, .040), giro=(-2, 0, 0), torso=(-9, 0, 0), cabeza=(2, 0, 0), pieD=pie(.080, 0, .140, 0, 22), pieI=pie(-.100, 0, -.080, 0, -32), manoD=palma('D', (.740, 1.180, .240), (.90, .25, .35), (0, -.5, .85), .45, 'T', polo=(1.0, -.4, -.4)), manoI=palma('I', (-.740, 1.180, .240), (-.90, .25, .35), (0, -.5, .85), .45, 'T', polo=(1.0, -.4, -.4)), **P_, **{**FUERZA, 'grune': (1, 1)}, boca=22, gola=.75, colaF=(.5, 0, 0, 0, 0), orejaD=(0, -30, 0), orejaI=(0, -30, 0), falda=.5)
    def suma(p, t): k = tramo(t, .19, .60, .03, .2); mas(p, cabeza=(0, 1.6*k*math.sin(TAU*t*15), 0), manoD=mm(0, .006*k*math.sin(TAU*t*16), 0), manoI=mm(0, .006*k*math.sin(TAU*t*16), 0))
    return claves([(0, G0()), (.090, a), (.180, g), (.480, con(g, boca=7, gola=.45, cadera=(0, -.105, .035))), (.76, GU(cadera=(0, -.110, 0), espL=(0, *BAS[1:]))), (T_ESN, G0())], suma=suma)
def fx_espinas(t, W, pos): c = V(0, .85, .15); return junta(petalos(t, .175, c, 10, 1.2, .60, sube=.4), hojas(t, .180, c, 6, 1.1, .55, sube=.4), ondas(t, .175, c, 1, I3, .5, 6.0, .35))
T_FRO = 1.40
def _furia_roble():
    """Lo da vuelta: el bastón tomado del gancho y el hueso de mazo. Uno, dos revoleos, salta, y a los 0,60 cae (0,20 del lanzamiento y 0,40 de retraso)."""
    M = lambda Q, e_, d=(.2, 0, .9), **k: espada(Q, tuple(-V(*e_)), (0, 0, 1), ug=.62, d=d, **{**dict(polo=(1.0, -.1, -.5)), **k})      # e_: hacia dónde queda el hueso
    a = GU(cadera=(-.030, -.190, -.040), giro=(9, -34, 0), torso=(13, -14, 0), cabeza=(2, 34, 0), manoD=palma('D', (.480, 1.000, .360), (.30, .30, .90), (-.4, -.6, .6), .2, 'T'), **M((-.480, .930, .060), (-.30, -.25, -.90)), **FUERZA)
    b = aire_(raiz=(0, .260, .010), cadera=(0, .010, 0), giro=(-10, -8, 0), torso=(-16, -4, 0), cabeza=(6, 6, 0), pieD=pie(-.020, .200, .080, 0, 10, 30, 0, 1), pieI=pie(.010, .160, -.120, 0, -12, 54, 0, 1), falda=.25, manoD=palma('D', (.420, 1.320, .420), (.25, .70, .65), (-.4, -.2, .9), .2, 'T'), **M((-.500, 1.460, .060), (-.10, .72, -.66), d=(.1, .7, .6)), **{**FUERZA, 'lengua': (0, 0), 'parpB': (0, 0), 'boca': 14}, gola=.3)
    c_ = con(b, raiz=(0, .170, .030), giro=(6, -2, 0), torso=(10, 0, 0), **M((-.380, 1.360, .400), (-.02, .74, .67), d=(.2, .4, .9))); g = GU(cadera=(0, -.300, .060), giro=(21, 0, 0), torso=(28, 4, 0), cabeza=(2, 0, 0), pieD=pie(.060, 0, .260, 0, 22), pieI=pie(-.090, 0, -.120, 24, -32), manoD=palma('D', (.560, .760, .160), (.80, -.30, .20), (0, -.9, .3), .1, 'T'), **M((-.200, .760, .600), (.06, -.34, .94), d=(.4, -.5, .5), polo=(1.0, -.25, -.45)), **{**FUERZA, 'grune': (1, 1)}, boca=26, gola=.45, orejaD=(0, 12, 0), orejaI=(0, 12, 0))
    return claves([(0, G0()), (.140, a), (.340, b), (.490, con(b, raiz=(0, .300, .010))), (.548, c_), (.600, g), (.84, con(g, cadera=(0, -.285, .050), boca=6, gola=.15)), (1.10, GU(cadera=(0, -.140, .000), torso=(12, 0, 0), manoD=palma('D', (.480, .900, .360), (.2, .3, .9), (-.4, -.7, .5), .2, 'T'), **M((-.420, .960, .300), (-.40, -.50, .76)))), (T_FRO, G0())])
def fx_furia_roble(t, W, pos): c = V(.02, .05, 1.15); return junta(polvo(t, .595, c, 8, 1.2, .60, abre=.80), tierra(t, .590, c, 12, 1.15, .60, sem=21), hojas(t, .595, c, 6, 1.4, .80, sube=.8), ondas(t, .590, c, 2, rx(math.pi/2), .6, 8.0, .5, .10))
T_BOS = 1.95
def _bosque():
    """Siembra para un lado, siembra para el otro, y una palmada: a los 0,80 está todo el bosque de pie (0,20 del lanzamiento y 0,60 de retraso)."""
    P_ = dict(espL=(1, -.720, .884, .260, -.04, 1, .02, .4, 0, 1)); s1 = GU(cadera=(.040, -.170, .010), giro=(7, 24, 0), torso=(11, 22, -4), cabeza=(8, -24, 0), pieD=pie(.050, 0, .140, 0, 22), pieI=pie(-.070, 0, -.090, 10, -24), manoD=palma('D', (.700, .900, .200), (.80, -.20, .50), (0, .8, .5), .1, 'R', polo=(1.0, -.2, -.5)), manoI=palma('I', (-.020, .920, .520), (.70, .10, .60), (0, .9, -.4), .3, 'R', polo=(1.0, -.6, .0)), **P_, **{**TIERNA, 'boca': 8})
    s2 = GU(cadera=(-.040, -.170, .010), giro=(7, -30, 0), torso=(11, -24, 4), cabeza=(8, 30, 0), pieD=pie(.050, 0, .140, 10, 22), pieI=pie(-.070, 0, -.090, 0, -24), manoI=palma('I', (-.640, .900, .230), (-.80, -.20, .50), (0, .8, .5), .1, 'R', polo=(1.0, -.2, -.5)), manoD=palma('D', (.080, .920, .500), (-.70, .10, .60), (0, .9, -.4), .3, 'R', polo=(1.0, -.6, .0)), **P_, **{**TIERNA, 'boca': 8})
    ap = GU(cadera=(0, .020, .010), giro=(-2, 0, 0), torso=(-8, 0, 0), cabeza=(-8, 0, 0), pieD=pie(.050, 0, .110, 24, 18), pieI=pie(-.070, 0, -.060, 24, -26), manoD=palma('D', (.030, 1.180, .620), (-.05, .70, .70), (-1, 0, 0), .0, 'R', polo=(1.0, -.4, -.1)), manoI=palma('I', (-.030, 1.180, .620), (.05, .70, .70), (1, 0, 0), .0, 'R', polo=(1.0, -.4, -.1)), **P_, **{**TIERNA, 'boca': 20}, gola=.2); ab = con(ap, torso=(-13, 0, 0), cabeza=(-13, 0, 0), manoD=palma('D', (.720, 1.430, .160), (.55, .80, .20), (0, .4, .9), .0, 'T', polo=(1.0, -.2, -.3)), manoI=palma('I', (-.720, 1.430, .160), (-.55, .80, .20), (0, .4, .9), .0, 'T', polo=(1.0, -.2, -.3)), feliz=1.0, boca=22, falda=.4, colaF=(.6, 0, 0, 0, 0), orejaD=(0, -18, 0), orejaI=(0, -18, 0))
    ab0 = con(ap, manoD=palma('D', (.420, 1.250, .480), (.10, .75, .65), (-.8, 0, .4), .0, 'R', polo=(1.0, -.4, -.1)), manoI=palma('I', (-.420, 1.250, .480), (-.10, .75, .65), (.8, 0, .4), .0, 'R', polo=(1.0, -.4, -.1)))
    def suma(p, t): k = tramo(t, 1.00, 1.50, .1, .2); w = math.sin(TAU*t*1.7); mas(p, manoD=mm(.03*k*w, 0, 0), manoI=mm(.03*k*w, 0, 0), torso=(0, 0, -3*k*w), cola=(0, 12*k*w, 0))
    return claves([(0, G0()), (.180, s1), (.300, con(s1, manoD=palma('D', (.740, 1.080, .040), (.90, .25, .20), (0, .8, .5), .0, 'R', polo=(1.0, -.2, -.5)))), (.460, s2), (.560, con(s2, manoI=palma('I', (-.700, 1.080, .060), (-.90, .25, .20), (0, .8, .5), .0, 'R', polo=(1.0, -.2, -.5)))), (.690, ab0), (.780, ap), (.830, ap), (1.02, ab), (1.40, ab), (1.55, con(ab, torso=(-3, 0, 0), cabeza=(-5, 0, 2), feliz=.2, boca=14, espL=(0, *ab['espL'][1:]), **espada((-.480, .960, .430), (-.12, .42, .90), (.2, -1, .3), polo=(1.0, -.4, -.4)), manoD=palma('D', (.500, 1.080, .440), (.20, .60, .70), (-.6, .2, .6), .3, 'R', polo=(1.0, -.4, -.2)))), (1.72, GU(cadera=(0, -.060, 0), torso=(0, 0, 0), espL=(.0, *BAS[1:]), **{**TIERNA, 'boca': 11})), (T_BOS, G0())], suma=suma)
def fx_bosque(t, W, pos):
    d = junta(petalos(t, .785, V(0, 1.1, .6), 10, 1.4, 1.0, sube=.6), hojas(t, .79, V(0, .5, .35), 6, 1.5, 1.0, sube=.9), ondas(t, .78, V(0, .05, .2), 3, rx(math.pi/2), .6, 11.0, .75, .12), tierra(t, .185, V(.75, .9, .3), 5, .5, .5, 0, 3, .3), tierra(t, .465, V(-.75, .9, .3), 5, .5, .5, 6, 4, .3))
    for i, n in enumerate(('FlorG0', 'FlorG1', 'FlorG2')): u = (t - .80 - .05*i)/1.0; g = -.95 + .95*i; d.update({n: (V(math.sin(g)*.85, .0, .08 + math.cos(g)*.72), ry(g) @ rz(.08*math.sin(6*t + i)), 1.6*nace(u, .16, .16)*(1 + .18*campana(u, .16, .1)))} if 0 < u < 1 else {})
    return d

# ------------------------------------------------------------------------------ cuando le pegan
T_IMP, T_IMF = .44, .80
OYE = dict(boca=11, punta=0, lengua=(0, 0), cenoD=-13, cenoI=-13, cejaD=.10, cejaI=.10, sonrie=(-.4, -.4), grune=(0, 0), interes=(-.3, -.3))
def impacto(G, G0_):
    """¡Ay! Se echa para atrás de la cintura, cierra los ojos y vuelve a plantarse. G: la guardia de la clase que sea."""
    g = G(cadera=(.020, -.130, -.075), giro=(-6, -34, 3), torso=(-10, 6, -7), cabeza=(-8, 14, -15), parpadoD=.55, parpadoI=.98, gola=.30, orejaD=(0, -26, 0), orejaI=(0, -34, 0), pieI=pie(-.110, 0, -.250, 8, -50), **OYE); return claves([(0, G0_()), (.055, g), (.14, con(g, cabeza=(-5, 10, -8), torso=(-5, 4, -4))), (T_IMP, G0_())])
def impacto_fuerte(G, G0_, **lleva_):
    """Uno de los que duelen: se dobla para un lado, el pelo se le viene a la cara y se lo saca con una sacudida."""
    g = G(cadera=(.045, -.185, -.110), giro=(6, -36, 7), torso=(15, 10, -15), cabeza=(6, 16, -20), parpadoD=-.05, parpadoI=.05, gola=.5, pupila=.36, orejaD=(0, -40, 0), orejaI=(0, -40, 0), pieD=pie(.030, 0, .150, 0, 10), pieI=pie(-.110, .030, -.270, 10, -48), **{**OYE, 'boca': 22}, **lleva_); s = G(cadera=(0, -.130, -.040), torso=(10, 0, 0), cabeza=(6, 0, 0), parpadoD=1, parpadoI=1, cenoD=0, cenoI=0)
    def suma(p, t): k = tramo(t, .32, .66, .06, .10); w = math.sin(TAU*(t - .32)*6.0); p['cabeza'][1] += 24*k*w; p['cabeza'][2] += 9*k*math.sin(TAU*(t - .32)*6.0 + 1); p['gola'][0] += .3*k; mas(p, orejaD=(0, -28*k*abs(w), 0), orejaI=(0, -28*k*abs(w), 0))
    return claves([(0, G0_()), (.060, g), (.16, con(g, cadera=(.050, -.170, -.130), torso=(13, 8, -12))), (.36, s), (.60, s), (T_IMF, G0_())], suma=suma)
def _impacto_fuerte(): return impacto_fuerte(GU, G0, manoD=palma('D', (.560, 1.120, .260), (.75, .55, .30), (0, -.5, .85), .05), **espada((-.480, .900, .120), (-.30, .50, .80), (0, 1, 0), polo=(1.0, -.2, -.6)))
T_ATU, T_CAE, T_CAI, T_LEV = 2.4, 1.00, 3.6, 1.45
def p_aturdido(t):
    """Mareada: ve florcitas. Se cuelga del bastón con las dos manos y las rodillas se le juntan solas; al abejorro también le dan vueltas."""
    T = T_ATU; a = TAU*t/T; w, c = math.sin(a), math.cos(a); p = QUI(cadera=(-.060 + .040*w, -.150 - .02*math.cos(2*a), .020*c), giro=(5 + 4*c, -4, 6*w), torso=(9 + 3*c, 0, 6 - 8*math.sin(a - .4)), cabeza=(6 + 9*math.cos(a - .8), 0, -4 + 14*math.sin(a - .8)), parpadoD=.16, parpadoI=.42, cenoD=-8, cenoI=-12, cejaD=.11, cejaI=.08, sonrie=(.3, -.4), boca=12, punta=0, lengua=(.6, .7), pupila=.42, mirada=(10*math.cos(a*2), 8*math.sin(a*2)), gola=.05, orejaD=(0, -8 + 8*w, 0), orejaI=(0, -8 - 8*w, 0), interes=(-.3, -.3), cola=(-14, 12*w, 10*c), colaF=(0, .55, 0, 0, 0), pieD=pie(-.020, 0, .080, 0, -16), pieI=pie(.010, 0, -.030, 0, 14), abeja=(1, -.05 + .46*math.cos(-2*a), 2.26 + .06*math.sin(4*a), .10 + .46*math.sin(-2*a), math.degrees(2*a) + 180, 1, 1))
    p['manoI'][:] = EN_BASTON(.18 + .012*c); q = Q_B + A_B*(.04 + .012*c); p['manoD'][:] = puño('D', tuple(q), tuple(A_B), (-.75, .05, .60), 'R', polo=(1.0, -.7, -.1)); return p
def fx_aturdido(t, W, pos): c = en_cab(W, pos, 0, .42, .02); return {f'Florcita{i}': (c + V(.40*math.cos(g), .05*math.sin(2*g), .40*math.sin(g)), ry(-g*2) @ rx(.5), 1.55 + .15*math.sin(3*g)) for i in range(5) for g in (TAU*(t/T_ATU*2 + i/5),)}
MC_ = (1, .560, .070, .560, .55, .010, -.83, 0, 1, 0)                                                                   # el bastón, tirado en el suelo
PC = dict(c=(.700, .115, .700), N=(.06, 1, .04), U=(.60, 0, -.80))                                                       # y el girasol, boca arriba
def _TUMBADA(**k):
    """De lado, hecha un ovillo, como cuando duerme: una mano bajo la mejilla y la cola encima. Pero no duerme."""
    return con(**{**dict(cadera=(.190, -.455, -.020), giro=(4, 0, 84), torso=(12, -4, 4), cabeza=(14, 0, 74), parpadoD=1, parpadoI=1, cenoD=-8, cenoI=-8, sonrie=(-.1, -.1), boca=5, punta=1, pieD=pie(-.100, .200, .200, 0, 4, 6, 0, 1), pieI=pie(.040, .080, .250, 0, -4, 16, 0, 1), manoD=palma('D', (.260, .920, .520), (-.70, .30, .60), (0, -.8, -.5), .35, 'T', polo=(1.0, -.6, .2)), manoI=palma('I', (-.400, 1.190, .400), (.40, .80, .10), (.7, -.3, 0), .20, 'T', polo=(.8, -.8, .3)), pta=plantada(**PC), espL=MC_, colaF=(0, 0, .55, 0, 0), cola=(-20, 30, 0), tela=(.2, 70), orejaD=(0, 6, 0), interes=(-.5, -.5), abeja=(1, .34, .035, .84, -120, 0, 1)), **k})
def _cae():
    """Como una flor sin agua: se le doblan las rodillas, se sienta sobre las patas y se va de lado."""
    a = QUI(cadera=(.010, -.130, -.080), giro=(-6, -8, 0), torso=(-13, 4, -8), cabeza=(-14, 6, -14), parpadoD=-.05, parpadoI=-.05, pupila=.36, gola=.4, manoD=palma('D', (.560, 1.240, .220), (.60, .75, .25), (0, -.3, .95), .05), abeja=(1, .30, 2.15, .55, -140, 1, 1), **{**OYE, 'boca': 20}); b = con(a, cadera=(.020, -.330, -.060), giro=(8, 0, 6), torso=(12, 0, -4), cabeza=(14, 0, 10), parpadoD=.55, parpadoI=.55, boca=8, gola=.1, pieD=pie(.020, 0, .080, 30, 10), pieI=pie(-.040, 0, -.100, 46, -14), manoD=palma('D', (.420, .700, .380), (.20, -.60, .75), (0, -.8, -.5), .2), espL=(1, -.300, .880, .460, .20, .97, .12, 0, 0, 1))
    c = con(_TUMBADA(), cadera=(.120, -.420, -.030), giro=(6, 0, 40), torso=(16, 0, 18), cabeza=(16, 0, 40), parpadoD=.80, parpadoI=.80, pieD=pie(.060, 0, .180, 10, 6, 0, 0, .3), pieI=pie(-.020, .040, .020, 20, -6, 0, 0, .3), manoD=palma('D', (.560, .640, .420), (.30, -.70, .60), (0, -.8, -.5), .15), espL=(1, .200, .560, .600, .60, .70, -.30, 0, 1, 0), abeja=(1, .50, .90, .95, -140, 1, 1)); d = _TUMBADA(); r = con(d, giro=(4, 0, 80), cadera=(.185, -.435, -.020), cabeza=(14, 0, 66))
    return claves([(0, G0()), (.13, a), (.40, b), (.58, c), (.70, con(d, cabeza=(14, 0, 82))), (.79, r), (.90, d), (T_CAE, d)])
def fx_cae(t, W, pos): return junta(polvo(t, .680, V(.45, .05, -.10), 4, .8, .5, base=0, abre=.5), polvo(t, .700, V(.95, .05, .10), 4, .8, .5, base=4, abre=.5), petalos(t, .690, V(.7, .2, .1), 8, .8, .28, sube=.4))
def p_caido(t):
    """Donde cayó ya está saliendo una flor. El abejorro la cuida."""
    T = T_CAI; b = aire(t, T/2); p = _TUMBADA(); mas(p, respira=1.9*b, torso=(-1.0*b, 0, 0), cola=(2*b, 0, 14*campana(t, 1.9, .35))); return p
def fx_caido(t, W, pos): a = TAU*t/T_CAI; return {'FlorG0': (V(.62, .0, .62), rz(.06*math.sin(a)) @ ry(.5), .92 + .02*math.sin(2*a)), 'Florcita1': (V(.30, .02, .70), ry(.4), 1.6), 'Florcita3': (V(.95, .02, .58), ry(1.4), 1.5)}
def _levanta():
    """Se apoya en un codo, se sienta, se sacude el pasto de la enagua y recoge el bastón. Ya va, ya va."""
    d = _TUMBADA(); a = con(d, cadera=(.130, -.430, -.030), giro=(4, 0, 44), torso=(10, 0, -4), cabeza=(6, 0, 18), parpadoD=.55, parpadoI=.40, sonrie=(-.2, -.2), manoD=palma('D', (.640, .230, .300), (.30, -.30, .90), (0, -1, 0), .05, 'R', polo=(1.0, .3, -.5)), manoI=palma('I', (-.180, .740, .420), (.2, -.5, .8), (0, -.8, -.5), .2, 'T'), abeja=(1, .55, 1.10, .85, -140, 1, 1)); b = con(P0(), cadera=(.010, -.335, -.030), giro=(10, 0, 4), torso=(14, 0, -4), cabeza=(8, 0, 4), parpadoD=1, parpadoI=1, pieD=pie(.030, 0, .080, 20, 12), pieI=pie(-.040, 0, -.060, 40, -14), manoD=palma('D', (.440, .560, .400), (.10, -.80, .50), (0, -.5, -.85), .15, 'R'), manoI=palma('I', (-.440, .560, .400), (-.10, -.80, .50), (0, -.5, -.85), .15, 'R'), espL=(1, -.300, .400, .560, -.30, .60, .70, 0, .8, -.5), pta=(1, *plantada((.830, .330, .420), (.2, .75, .60), (-.05, .6, -.75))[1:]), abeja=(1, .42, 2.05, .40, -120, 1, 1))
    c = QUI(cadera=(.020, -.120, 0), giro=(9, 0, 0), torso=(15, 0, 0), cabeza=(14, 0, 0), parpadoD=.35, parpadoI=.35, manoD=palma('D', (.330, .800, .340), (0, -.95, .15), (-.3, 0, -1), .05, 'T', polo=(1.0, 0, -.5)), abeja=(1, .42, 2.10, .30, 0, 1, 1)); l = QUI(cadera=(.040, -.010, 0), torso=(-6, 3, -7), cabeza=(-7, 0, 6), **FELIZ)
    def suma(p, t): k = tramo(t, .66, 1.05, .06, .10); w = math.sin(TAU*(t - .66)*5.0); mas(p, manoD=mm(.03*k*abs(w), -.05*k*w, .02*k*w), cadera=(.016*k*w, 0, 0), giro=(0, 4*k*w, 4*k*w), cola=(0, 18*k*math.sin(TAU*(t - .72)*5.0), 0)); p['falda'][0] += .2*k
    return claves([(0, d), (.24, a), (.50, b), (.70, c), (1.00, c), (1.20, l), (T_LEV, P0())], suma=suma)
def fx_levanta(t, W, pos): return junta(petalos(t, .74, V(0, .60, .25), 8, .7, .60, sube=.35), hojas(t, .80, V(0, .60, .25), 4, .7, .55, sube=.35))
T_HER = 2.2
def p_herido(t):
    """Con poca vida: abrazada al bastón con las dos manos, las rodillas juntas y las orejas caídas. Pero de pie."""
    T = T_HER; b = aire(t, T/2); s = S_(t, T); p = QUI(cadera=(-.090, -.175, .030), giro=(10, -6, -5), torso=(17, -10, 5), cabeza=(12, 0, -8), parpadoD=.45, parpadoI=.55, cenoD=-17, cenoI=-17, cejaD=.09, cejaI=.09, sonrie=(-.5, -.5), parpB=(0, 0), boca=12, punta=0, lengua=(.45, .6), orejaD=(4, 4, 0), orejaI=(4, 4, 0), interes=(-.6, -.6), pieD=pie(-.050, 0, .060, 0, -10), pieI=pie(-.010, 0, -.010, 0, 4), colaF=(0, .8, 0, 0, 0), abeja=(1, .34, 1.62, .66, -150, 1, 1)); p['manoI'][:] = EN_BASTON(.20); p['manoD'][:] = puño('D', tuple(Q_B + A_B*.05), tuple(A_B), (-.75, .05, .60), 'R', polo=(1.0, -.7, -.1))
    mas(p, cadera=(0, -.020*b, 0), torso=(-5.0*b, 0, .8*s), cabeza=(-4*b, 1.5*s, 1.2*s), boca=5*b, respira=2.8*b, lengua=(0, .12*b), cola=(0, 5*S_(t, T, .1), 0), parpadoD=.5*parpadeo(t, 1.7), parpadoI=.5*parpadeo(t, 1.7)); p['abeja'][1:4] += (.03*s, .04*S_(t, T/2), 0); return p
T_VIC = 2.2
def _victoria():
    """Subió de nivel: junta un puñado de pétalos, da la vuelta con la enagua al viento y los tira para arriba. Que caigan."""
    J = dict(manoD=palma('D', (.075, .880, .520), (-.55, .10, .80), (0, 1, -.1), .35, 'T', polo=(1.0, -.6, -.1)), manoI=palma('I', (-.075, .880, .520), (.55, .10, .80), (0, 1, -.1), .35, 'T', polo=(1.0, -.6, -.1))); U_ = lambda y=0: dict(manoD=palma('D', (.560, 1.640 + y, .200), (.35, .92, .10), (0, .2, 1), .0, 'T', polo=(1.0, -.1, -.3)), manoI=palma('I', (-.560, 1.640 + y, .200), (-.35, .92, .10), (0, .2, 1), .0, 'T', polo=(1.0, -.1, -.3))); LJ = dict(espL=(1, -.760, .884, .280, -.04, 1, .02, .4, 0, 1))
    a = QUI(cadera=(0, -.230, 0), giro=(12, 0, 0), torso=(17, 0, 0), cabeza=(12, 0, 0), pieD=pie(.010, 0, .060, 0, 12), pieI=pie(-.030, 0, -.020, 0, -16), **{**J, **LJ, **FELIZ, 'boca': 8}); b = QUI(raiz=(0, .060, 0), raiz_g=(0, 190, 0), cadera=(0, .010, 0), torso=(-3, 0, 0), cabeza=(-4, 0, 0), pieD=pie(-.020, 0, .020, 36, 8), pieI=pie(.010, .110, -.050, 0, -10, 40, 0, .6), falda=.5, manoD=palma('D', (.700, 1.160, .100), (.90, .30, .10), (0, .8, .5), .1, 'T'), manoI=palma('I', (-.700, 1.160, .100), (-.90, .30, .10), (0, .8, .5), .1, 'T'), **{**LJ, **FELIZ}); b2 = con(b, raiz=(0, 0, 0), raiz_g=(0, 360, 0), cadera=(0, -.190, 0), torso=(12, 0, 0), cabeza=(2, 0, 0), falda=.3, pieD=pie(.010, 0, .060, 0, 12), pieI=pie(-.030, 0, -.020, 0, -16), **J)
    g = con(b, raiz=(0, .200, 0), raiz_g=(0, 360, 0), cadera=(0, .030, 0), torso=(-13, 0, 0), cabeza=(-16, 0, 0), feliz=1.0, gola=.25, **U_(.02), pieD=pie(-.050, .200, -.020, 0, 6, 60, 0, .8), pieI=pie(.040, .090, .040, 0, -6, 24, 0, .8), colaF=(.8, 0, 0, 0, 0), orejaD=(0, -34, 0), orejaI=(0, -34, 0), boca=24); h = con(g, raiz=(0, 0, 0), cadera=(0, -.110, 0), pieD=pie(.010, 0, .060, 0, 12), pieI=pie(-.030, 0, -.020, 0, -16), falda=.4, torso=(-6, 0, 0), orejaD=(0, 6, 0), orejaI=(0, 6, 0)); z = QUI(raiz_g=(0, 360, 0), cadera=(.040, -.015, 0), torso=(-9, 0, -6), cabeza=(-15, 0, 9), feliz=1.0, manoD=palma('D', (.460, 1.300, .420), (.20, .30, .93), (0, 1, -.2), .05, 'T'), manoI=palma('I', (-.460, 1.300, .420), (-.20, .30, .93), (0, 1, -.2), .05, 'T'), **{**LJ, **FELIZ}); f = P0(); f['raiz_g'][1] = 360
    def suma(p, t): menea(p, t, tramo(t, .80, 2.0, .15, .25), 2.8, 24, 3); k = tramo(t, 1.20, 1.90, .15, .2); w = math.sin(TAU*t*1.6); mas(p, cabeza=(0, 0, 8*k*w), torso=(0, 0, -4*k*w))
    return claves([(0, P0()), (.22, a), (.42, b), (.64, b2), (.86, g), (1.06, h), (1.26, z), (1.82, z), (T_VIC, f)], suma=suma)
def fx_victoria(t, W, pos):
    d = {}; az = random.Random(9)
    for i in range(10):
        g, r, y = TAU*i/10 + .3, az.uniform(.45, 1.15), az.uniform(.7, 1.1); u = (t - .82 - .015*i)/1.18
        if 0 < u < 1: q = 1 - (1 - min(1, u*2.0))**2; d[f'PetF{i}'] = (V(math.cos(g + u)*r*q, 1.55 + y*q - 1.9*max(0, u - .28), .10 + math.sin(g + u)*r*q), ry(3*u + g) @ rx(4*u + i) @ rz(.5), 2.2*nace(u, .06, .25))
    return junta(d, florece(t, .90, V(0, .02, 0), 6, .80, 1.15, cada=.05, e=2.2), polvo(t, 1.06, V(0, .05, .05), 5, .8, .4, abre=.5))

def clips():
    GG, KK, II = ('G', 'G'), ('K', 'K'), ('I', 'I')
    return [('Ataque1', TG, _ataque1(), fx_ataque1, 60, GG), ('Ataque2', TG, _ataque2(), fx_ataque2, 60, GG), ('Ataque3', TG, _ataque3(), fx_ataque3, 60, GG), ('Zarpazo1', TG, _rasguño(), fx_rasguño, 60, KK), ('Zarpazo2', TG, _palada(), fx_palada, 60, KK), ('Canta_loop', T_CAN, p_canta, fx_canta, 30, '-'),
            ('Totem', T_TOT, _totem(), fx_totem, 60, GG), ('Toque', T_TOQ, _toque(), fx_toque, 60, GG), ('Semilla', T_SEM, _semilla(), fx_semilla, 60, GG), ('Circulo', T_CIR, _circulo(), fx_circulo, 60, GG), ('Espiritu', T_ESP, _espiritu(), fx_espiritu, 30, GG),
            ('Pez', T_PEZ, _pez(), fx_pez, 60, GG), ('Lluvia', T_LLU, _lluvia(), fx_lluvia, 30, GG), ('Marea', T_MAR, _marea(), fx_marea, 60, GG), ('Torrente', T_TOR, _torrente(), fx_torrente, 60, GG), ('Tormenta', T_TOE, _tormenta(), fx_tormenta, 60, GG),
            ('Raices', T_RAI, _raices(), fx_raices, 60, GG), ('Roble', T_ROB, _roble(), fx_roble, 60, GG), ('Espinas', T_ESN, _espinas(), fx_espinas, 60, GG), ('Furia_roble', T_FRO, _furia_roble(), fx_furia_roble, 60, GG), ('Bosque', T_BOS, _bosque(), fx_bosque, 60, GG),
            ('Impacto', T_IMP, impacto(GU, G0), None, 60, GG), ('Impacto_fuerte', T_IMF, _impacto_fuerte(), None, 60, GG), ('Aturdido_loop', T_ATU, p_aturdido, fx_aturdido, 30, '-'), ('Cae', T_CAE, _cae(), fx_cae, 60, ('G', '-')), ('Caido_loop', T_CAI, p_caido, fx_caido, 30, '-'), ('Levanta', T_LEV, _levanta(), fx_levanta, 60, ('-', 'I')), ('Herido_loop', T_HER, p_herido, None, 30, '-'), ('Victoria', T_VIC, _victoria(), fx_victoria, 30, II)]
