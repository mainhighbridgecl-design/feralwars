"""Animaciones de la Golden Retriever hembra jugable: lo de todo el rato (quieta, en guardia, caminar, correr, saltar, montar). El esqueleto está en
golden_retriever_hembra_huesos.py; los golpes y las habilidades de la Chamán, en golden_retriever_hembra_pelea.py; lo que siente y hace cuando nadie la mira, en
golden_retriever_hembra_gestos.py; lo de la Guardiana y lo de la Rastreadora, en golden_retriever_hembra_guardian.py y golden_retriever_hembra_rastreador.py.

Quién es: corazón de primavera. Entierra sus huesos, se le olvida dónde y de cada uno sale una flor. Tiene la paciencia de quien espera que algo brote: se para en una
cadera, con la mano en la cintura y la puntita de la lengua afuera, y se mece como si hubiera viento. Al caminar pone un pie delante del otro, como entre surcos; corre como
coneja, a brincos largos, con el abejorro persiguiéndola. Cuando pelea se planta: baja las caderas, clava las patas y mueve las cosas en círculos, como quien trabaja la tierra.

Cada clip sale de un reposo y vuelve a uno: 'I' = Idle (el bastón plantado), 'G' = Guardia, 'L' = Libre (sin arma), 'K' = Guardia_libre; y los de las otras clases, 'g' =
Guardia_g, 'i' = Idle_r, 'r' = Guardia_r y 'p' = Guardia_p. Los nombres sin apellido son los del juego; con «_g», «_r» y «_p» van los mismos con la lanza y el girasol, con la
escopeta y con las pistolas: el juego los pone en lugar de los de siempre (personaje_vivo.gd).
"""
import math, random
import numpy as np
from prismas import *
from bipedo import *
import golden_retriever_hembra_huesos as H
from golden_retriever_hembra_huesos import *
from golden_retriever_hembra_copias import copia, COPIAS
from raton_ladron_clips import pie_ciclo, aire, parpadeo, humo, polvo, estallido
GC = copia('golden_retriever_clips', golden_retriever_huesos=H, golden_retriever_copias=COPIAS); GC.H = H.HU; CL = GC.CL      # de los de él, solo el oficio: agarrar, poner el escudo, hornear
E_, _FI, mm, espada, dos, palma, puño, en_cab, en_hoja, palma_c, junta, fijo, nace, espejo_ = (getattr(CL, n) for n in ('E_', '_FI', 'mm', 'espada', 'dos', 'palma', 'puño', 'en_cab', 'en_hoja', 'palma_c', 'junta', 'fijo', 'nace', 'espejo_'))
def espada(Q, eje, filo=None, **k):
    """Como la de todos, pero el gancho mira justo hacia donde se le pide: un bastón de pastora no tiene dos filos."""
    r = CL.espada(Q, eje, None, **k)
    if filo is not None: a = uni(np.array(eje, float)); d1 = np.array(r['manoI'][6:9], float); f = np.array(filo, float); f = uni(f - a*np.dot(f, a)); r['rueda'] = math.degrees(math.atan2(np.dot(cruz(d1, f), a), np.dot(d1, f)))
    return r
escudo, plantada, en_escudo = GC.escudo, GC.plantada, GC.en_escudo; CL.HOM = {'D': V(.318, 1.212, 0), 'I': V(-.318, 1.212, 0)}
S_ = lambda t, T, f=0.0: math.sin(TAU*(t/T + f))

# ------------------------------------------------------------------------------ los reposos
Q_B, A_B = V(-.610, .888, .330), uni(V(-.030, 1, .035))                                                                 # el bastón plantado a su derecha: el hueso justo en el suelo
BAS = (1, *Q_B, *A_B, .42, 0, 1)
PTA = plantada((.975, .470, .060), (.40, .10, .90), (-.05, 1, -.10))                                                     # y el girasol, plantado a su izquierda (solo lo lleva la Guardiana)
def EN_BASTON(y=0.0, **k): return puño('I', tuple(Q_B + A_B*y), tuple(A_B), k.get('d', (.30, .05, .95)), 'R', polo=k.get('polo', (.9, -.60, -.45)))
CINTURA = mano((.392, .905, .030), (-.12, .55, .80), (-.62, -.62, .46), .55, 'T', polo=(1.0, .05, -.70))                 # la mano izquierda en la cadera
SUELTA_D, SUELTA = mano((.520, .745, .120), (-.30, .20, .93), (.16, -.98, .14), .30, 'T', polo=(1.0, -.2, -.7)), mano((-.520, .745, .120), (.30, .20, .93), (-.16, -.98, .14), .30, 'T', polo=(1.0, -.2, -.7))
BASE = dict(cadera=(.050, -.030, 0), giro=(0, -4, 5.0), torso=(-2, 3, -8.0), cabeza=(-2, 0, 4), boca=0, lengua=(0, 0), sonrie=(.70, .70), parpB=(.22, .22), parpadoD=.05, parpadoI=.05, cejaD=.02, cejaI=.02, cenoD=-4, cenoI=-4, pieD=pie(-.030, 0, -.030, 0, 10), pieI=pie(-.020, 0, .100, 0, -24), manoD=CINTURA, manoI=mano((-.58, .86, .18), (.18, .10, .98), (.10, -.98, .14), .9), espL=BAS, pta=PTA,
            **{k: v for k, v in PROPIO.items() if k not in ('sonrie', 'lengua', 'espL', 'pta', 'parpB')})
con_, mas, claves = posturas(BASE, AT, arco=('manoD', 'manoI'))
def suelta_(k):
    if 'dosm' not in k and ('manoD' in k or ('espL' in k and k['espL'][0] > .5)): k = {**k, 'dosm': (0, -.115, 0, 0, 1)}
    return k
def con(b=None, **k):
    """La postura con cambios. Si la mano izquierda se va a otra parte (o el bastón queda parado solo), ya no va prendida del mango: si no, el que busca choques se la vuelve a poner."""
    return con_(b, **suelta_(k))
CL.con, CL.mas, CL.claves = con, mas, claves
def QUI(p=None, **k):
    """La postura de reposo con la mano ya en el bastón (hace falta el esqueleto para calcularla)."""
    q = con(p); q['manoI'][:] = EN_BASTON(); return con(q, **k)
SIN_PTA, SIN_BAS = (0, *PTA[1:]), (0, *BAS[1:])
SERIO = dict(boca=0, punta=0, lengua=(0, 0), sonrie=(.10, .10), parpB=(.10, .10), cenoD=18, cenoI=18, cejaD=-.06, cejaI=-.06, parpadoD=.22, parpadoI=.22, interes=(.35, .35))      # cuando va en serio, las orejas atentas
FELIZ = dict(boca=17, lengua=(.45, .35), sonrie=(1, 1), parpB=(.55, .55), cejaD=.10, cejaI=.10, cenoD=-7, cenoI=-7)
DERECHA = dict(cadera=(0, -.022, 0), giro=(0, 0, 0), torso=(0, 0, 0), cabeza=(0, 0, 0))                                   # parada en los dos pies
def mece(p, t, T, k=1.0, fase=0.0):
    """La cola, que se balancea despacio como una rama con viento: la base primero y la punta después."""
    mas(p, cola=(2.5*k*S_(t, T, fase + .12), 11*k*S_(t, T, fase), 13*k*S_(t, T, fase - .16))); return p
def menea(p, t, k=1.0, hz=2.6, am=22, cuerpo=3.0):
    """Y cuando se alegra de verdad, menea, con las caderas y todo."""
    w = math.sin(TAU*t*hz); p['cola'][1] += am*k*w; p['cola'][2] += .6*am*k*math.sin(TAU*t*hz - 1.0); p['giro'][1] += cuerpo*k*math.sin(TAU*t*hz + .6); p['torso'][1] -= .7*cuerpo*k*math.sin(TAU*t*hz + .6); return p
def vuela(p, k, x, gi=0.0, bate=1.0, tam=1.0):
    """El abejorro: k = 0 posado, 1 en el punto x (contado desde el suelo entre las patas)."""
    p['abeja'][:] = (k, *x, gi, max(bate if k > .001 else 0, 0), tam); return p
def ruta(K, t):
    """Un camino en el aire por claves (segundo, punto), suave, con el temblor de quien bate las alas a todo lo que da."""
    x = np.array(curva([(a, V(*b)) for a, b in K], t), float); d = np.array(curva([(a, V(*b)) for a, b in K], t + .05), float) - x; g = math.degrees(math.atan2(d[0], d[2])) if math.hypot(d[0], d[2]) > .004 else 0.0; return x + V(.010*math.sin(17*t), .014*math.sin(13*t + 1), .010*math.sin(15*t + 2)), g

T_IDLE = 6.0
def _abejeo(p, t):
    """El abejorro sale de la flor, le hace cosquillas en la nariz y se vuelve a posar. Ella lo sigue bizqueando, se le paran las orejas y arruga la trufa."""
    k = tramo(t, 1.45, 5.30, .30, .34)
    if k > 0:
        x, g = ruta([(1.40, (.26, 2.06, .34)), (1.85, (.46, 2.02, .66)), (2.35, (.20, 1.70, .96)), (2.80, (.02, 1.60, .90)), (3.30, (-.04, 1.62, .92)), (3.80, (-.34, 1.82, .86)), (4.35, (-.16, 2.18, .74)), (4.85, (.20, 2.14, .46)), (5.35, (.26, 2.06, .34))], t); g = mz(g, 180.0, tramo(t, 2.35, 3.55, .25, .2)) if 2.0 < t < 3.9 else g; vuela(p, k, x, g)
    return tramo(t, 1.75, 4.55, .30, .45)
def p_idle(t):
    """Se mece en una cadera, con la puntita de la lengua afuera, y sigue al abejorro con los ojos."""
    T = T_IDLE; b = aire(t, T/2, .45); s = S_(t, T); s2 = S_(t, T/2, .1); p = QUI(); a = _abejeo(p, t); par = parpadeo(t, .70, 3.62, 5.55)
    gi = curva([(0, 0), (1.5, 1), (2.0, 13), (2.6, 3), (3.4, -1), (3.95, -13), (4.5, -5), (5.2, 6), (6.0, 0)], t); ca = curva([(0, 0), (1.6, 0), (2.0, -5), (2.6, 2), (3.4, 3), (3.95, -3), (4.45, -11), (5.1, -3), (6.0, 0)], t); ml = curva([(0, 0), (1.6, 0), (1.95, 11), (2.5, 3), (3.4, 0), (3.9, -10), (4.5, -2), (5.1, 6), (6.0, 0)], t); mv = curva([(0, 0), (1.6, 0), (1.95, 6), (2.6, -9), (3.4, -9), (3.95, 1), (4.5, 10), (5.2, 4), (6.0, 0)], t); cq = campana(t, 3.05, .55)
    mas(p, cadera=(.012*s, .010*b - .004, .004*s2), giro=(0, 1.2*s, 1.1*s), torso=(-1.8*b + .8, gi*.12 - 1.0*s, -1.4*s), cabeza=(ca - .8*b, gi, 2.2*s + 5*a*math.sin(1.7*t) + 4*cq), respira=1.2*b - .2, mirada=(ml, mv), parpadoD=.95*par - .03*a, parpadoI=.95*par - .03*a, cejaD=.09*a, cejaI=.09*a, interes=(.80*a, .80*a), nariz=-3.5*cq*math.sin(TAU*3*t), sonrie=(.25*a, .25*a), parpB=(.20*a, .20*a),
        manoD=mm(.004*s, .006*b, 0), manoI=mm(0, .004*b, 0), gola=.03*b, orejaD=(0, -4*a, 0), orejaI=(0, -4*a, 0), ala=(.22 + .22*s2, 0)); mece(p, t, T/2, .85); return p

T_GUA = 1.60
G_BAS = dict(Q=(-.270, .900, .130), eje=(.36, .24, .90), filo=(-.10, 1, -.2), u2=.38, d2=(.30, -.80, .30), polo=(.8, -.35, -1.0), polo2=(1.0, -.75, -.2))
VUELO_G = (.44, 1.96, .20)                                                                                              # el abejorro también se pone en guardia: al lado de su cabeza
def GU(**k):
    """En guardia: plantada, un pie bien atrás, y el bastón tomado con las dos manos como un azadón, el gancho adelante. La campana avisa."""
    return con(**{**dict(cadera=(0, -.115, -.030), giro=(5, -30, 0), torso=(9, -8, 0), cabeza=(2, 2, -3), pieD=pie(.015, 0, .215, 0, 8), pieI=pie(-.105, 0, -.200, 5, -48), gola=.08, cola=(6, 0, 0), espL=SIN_BAS, pta=SIN_PTA, abeja=(1, *VUELO_G, 0, 1, 1), **SERIO), **espada(**G_BAS), **suelta_(k)})
def p_guardia(t):
    """Respira hondo por la panza, y el gancho dibuja círculos chicos: así se afina un azadón."""
    T = T_GUA; a = TAU*t/T; w, c = math.sin(a), math.cos(a); b = .5 - .5*c; q = {**G_BAS, 'Q': tuple(V(*G_BAS['Q']) + V(.006*w, .010*c, .004*w)), 'eje': (.36 + .040*w, .24 + .045*c, .90)}; p = GU(**espada(**q)); mas(p, cadera=(.010*w, -.016*b, .006*w), giro=(0, 1.4*w, .8*w), torso=(1.6*b, .8*w, 0), cabeza=(-1.2*b, -1.4*w, 1.0*w), respira=1.3*b, gola=.05*b, parpadoD=.75*campana(t, 1.10, .08), parpadoI=.75*campana(t, 1.10, .08), ala=(.5 + .2*w, .1)); mece(p, t, T, .8); p['abeja'][1:4] += (.03*c, .035*math.sin(2*a), .03*w); return p
def P0(): return p_idle(0.0)
def G0(): return p_guardia(0.0)

# ------------------------------------------------------------------------------ sin arma: los mismos reposos con las manos libres
NADA_ = dict(espL=SIN_BAS, pta=SIN_PTA, desliza=0, rueda=0, asa=(0, 0, 0), dosm=(0, -.115, 0, 0, 1), esco=1.0, pis=(1, 1))      # no lleva nada
def _peina(): return dict(manoD=palma('D', (.452, 1.385, .335), (-.16, .92, .10), (-.55, -.05, -.80), .42, 'C', polo=(1.0, -.75, -.1)), manoI=palma('I', (.115, .985, .395), (.95, .10, .05), (.05, .05, -1), .30, 'T', polo=(1.0, -.7, .1)))
def LIB(**k): return con(**{**NADA_, **_peina(), **k})
def _libre(p, **k):
    for a, v in {**NADA_, **k}.items(): p[a][:] = v
    return p
def p_libre(t):
    """Con las manos vacías se peina la oreja: la izquierda, que siempre amanece con pasto."""
    p = p_idle(t); b = aire(t, T_IDLE/2, .45); s = S_(t, T_IDLE); u = (t/1.5) % 1.0; y = .055*math.cos(TAU*u); _libre(p, **_peina()); mas(p, manoD=mm(.006*math.sin(TAU*u), y, .022*math.sin(TAU*u)), manoI=mm(.003*s, .008*b, .003*s), orejaD=(0, -3*math.cos(TAU*u), 0), cabeza=(0, 0, 3)); return p
def GL(**k):
    """En guardia sin arma: agachada, con las palmas abiertas y las garras de excavar a la vista."""
    return con(GU(), **{**NADA_, **dict(manoD=palma('D', (.330, 1.080, .560), (-.18, .70, .55), (-.10, -.35, .90), .38, 'R', polo=(1.0, -.8, -.2)), manoI=palma('I', (-.400, .985, .330), (.15, .66, .60), (.10, -.35, .90), .38, 'R', polo=(1.0, -.8, -.2))), **k})
def p_guardia_libre(t):
    T = T_GUA; a = TAU*t/T; b = .5 - .5*math.cos(a); w = math.sin(a); q = p_guardia(t); p = GL()
    for k in p:
        if k not in ('manoD', 'manoI', *NADA_): p[k] = q[k]
    mas(p, manoD=mm(.018*w, .018*math.cos(a), .012*w), manoI=mm(-.018*w, .018*math.sin(a), -.012*w)); return p
def L0(): return p_libre(0.0)
def GL0(): return p_guardia_libre(0.0)

# ------------------------------------------------------------------------------ caminar y correr
T_CAM, A_CAM = .84, .320                                                                                                # la misma velocidad que todos: 1,0 bloque por segundo, sin contar su porte
T_COR, A_COR = .54, .358                                                                                                # y 3,0
def _pasos(p, u, A, alto, apoyo, talon, puntas, x, gi, lanza): p['pieD'][:] = pie_ciclo(u, A, alto, apoyo, talon, puntas, x, gi, lanza); p['pieI'][:] = pie_ciclo(u + .5, A, alto, apoyo, talon, puntas, -x, -gi, lanza)
def camina(t, **k):
    """Un pie delante del otro, como entre surcos; las caderas van y vienen, los hombros casi quietos y la cola al revés de la cadera."""
    T = T_CAM; u = t/T; a = TAU*u; c = math.cos(a); h = .5 + .5*math.cos(2*(a - TAU*.30)); st = math.sin(a + .45); p = con(**{**dict(cadera=(0, -.034, 0), giro=(1, 0, 0), torso=(-1, 0, 0), cabeza=(-2, 0, 0), espL=SIN_BAS, pta=SIN_PTA), **k}); _pasos(p, u, A_CAM, .105, .62, 30, 5, -.075, 4, 16)
    mas(p, cadera=(.036*st, .022*h, 0), giro=(0, -9*c, 7.5*st), torso=(.8*h, 12*c, -9.0*st), cabeza=(-1.0*h, 0, 2.6*st), respira=.6*h, gola=.02*h, cola=(3*h, -9*math.sin(a + .1), -11*math.sin(a - .7)), viento=.4, orejaD=(0, -4*h, 0), orejaI=(0, -4*h, 0), parpadoD=.8*campana(t, .50, .07), parpadoI=.8*campana(t, .50, .07), ala=(.35 + .15*c, .05)); return p, u, c, h, st
def p_caminar(t):
    """El bastón va plantando: un hoyito cada dos pasos, y adelante."""
    p, u, c, h, st = camina(t); v = (u + .02) % 1.0; ap = .54
    if v < ap: z, y = mz(A_CAM*.74, -A_CAM*.74, v/ap), 0.0
    else: q = (v - ap)/(1 - ap); z, y = mz(-A_CAM*.74, A_CAM*.74, suave(q)), .115*math.sin(math.pi*q)
    L = .884; pu = V(-.650, .010 + y, .300 + z); ma = V(-.585, 0, .285 + z*.36); ej = uni(V(ma[0] - pu[0], math.sqrt(max(.01, L**2 - (ma[0] - pu[0])**2 - (ma[2] - pu[2])**2)), ma[2] - pu[2])); Q = pu + ej*L; m_ = espada(tuple(Q), tuple(ej), (.35, 0, 1), d=(.30, -.10, .95), polo=(1.0, -.45, -.75))
    for a, x in m_.items(): p[a][:] = x
    p['manoD'][:] = _brazo(.5 - .40*c); return p
def _brazo(k, abre=0.0):
    """El brazo izquierdo que acompaña el paso, con la mano liviana, como apartando espigas: k = 0 atrás, 1 adelante."""
    c = mz(V(.560 + abre, .800, -.170), V(.430, .905, .395), k); a = mz(V(-.35, .30, .88), V(-.55, .55, .55), k); d = mz(V(.42, -.80, -.10), V(.30, -.30, .88), k); return palma('D', c, d, cruz(d, a) if False else mz(V(-.70, -.45, .30), V(-.35, -.90, -.10), k), .16, 'T', polo=(.90, -.30, -1.0))
def p_caminar_libre(t): p, u, c, h, st = camina(t); return _libre(p, manoD=_brazo(.5 - .40*c), manoI=espejo_(_brazo(.5 + .40*c)))
def corre(t, **k):
    """A brincos largos, como coneja: junta las patas, se estira entera y cae blandito. La boca abierta de la risa, las orejas al viento y el abejorro atrás, que no la alcanza."""
    T = T_COR; u = t/T; a = TAU*u; c = math.cos(a); h = math.cos(2*TAU*(u - .435)); st = math.sin(a + .55); p = con(**{**dict(cadera=(0, -.060, -.010), giro=(13, 0, 0), torso=(4, 0, 0), cabeza=(-2, 0, 0), espL=SIN_BAS, pta=SIN_PTA, **FELIZ), **k}); _pasos(p, u, A_COR, .27, .33, 42, 8, -.045, 3, 36)
    mas(p, cadera=(.014*st, .070*h, 0), giro=(3.0*h, -9*c, 5.0*st), torso=(-5.0*h, 15*c, -6.0*st), cabeza=(2.4*h, 0, 1.8*st), respira=.5 + .5*h, boca=3*h, lengua=(.05*h, .22*h), gola=.05 + .05*h, colaF=(0, 0, 0, .74, 0), cola=(5*math.sin(2*a + 2.2), 6*math.sin(a + 1.0), 10*math.sin(a - .4)), viento=.55, tela=(.22, 30), orejaI=(8 + 8*h, -20 - 12*h, 0), orejaD=(8 + 8*h, -20 - 12*h, 0), interes=(-.25 - .2*h, -.25 - .2*h), nariz=1.0*h, falda=.10 + .10*h, ala=(.6 + .4*h, .3*h)); vuela(p, 1, (.10 + .10*math.sin(a), 2.02 + .07*math.sin(2*a + .6), -.44 + .06*c), 0); return p, u, c, h, st
def p_correr(t):
    """El bastón va acostado a su derecha, con el gancho para atrás, y la campana cantando."""
    p, u, c, h, st = corre(t); m_ = espada((-.560, .830 + .030*h, -.020 - .070*c), (-.16, .20 + .08*math.sin(TAU*u - .3), -.96), (.1, 1, 0), d=(.05, -.95, .10), polo=(1.0, -.25, -.80))
    for a, x in m_.items(): p[a][:] = x
    p['manoD'][:] = _bracea(.5 - .56*c); return p
def _bracea(k):
    """Corriendo, el puño que va y viene pegado al cuerpo."""
    c = mz(V(.500, .860, -.210), V(.330, 1.060, .470), k); a = mz(V(-.20, .60, .78), V(-.30, .70, -.62), k); d = mz(V(-.10, -.72, .68), V(-.30, .60, .74), k); return puño('D', c, a, d, 'T', polo=(.85, -.30, -1.0))
def p_correr_libre(t): p, u, c, h, st = corre(t); return _libre(p, manoD=_bracea(.5 - .60*c), manoI=espejo_(_bracea(.5 + .60*c)))

# ------------------------------------------------------------------------------ saltar y montar
T_SAL, T_AIR, T_ATE = .34, .80, .44
def aire_(**k):
    """En el aire: las rodillas juntas y dobladas para un lado, la enagua inflada como paracaídas y las orejas de par en par."""
    return con(**{**dict(cadera=(0, .030, 0), giro=(3, 0, -4), torso=(-3, 0, 5), cabeza=(1, 0, -3), parpadoD=-.05, parpadoI=-.05, pieD=pie(-.070, .240, -.030, 0, 6, 46, 0, 1), pieI=pie(.060, .170, .120, 0, -6, 20, 0, 1), gola=.10, colaF=(.55, 0, 0, 0, 0), cola=(4, 0, 0), orejaD=(0, -30, 0), orejaI=(0, -30, 0), interes=(.5, .5), falda=.9, espL=SIN_BAS, pta=SIN_PTA, ala=(.8, .7), abeja=(1, .40, 2.10, .05, 0, 1, 1), **FELIZ), **k})
A_BAS = dict(Q=(-.560, 1.230, .230), eje=(-.40, .88, .26), filo=(.6, 0, .8))
def AIRE(**k): return aire_(**{**dict(manoD=palma('D', (.700, 1.300, .150), (.84, .48, .20), (.10, -.70, .70), .10, 'T', polo=(1.0, -.4, -.3))), **espada(**A_BAS, polo=(1.0, -.3, -.4)), **k})
AGACHA = dict(cadera=(0, -.160, -.020), giro=(15, 0, 0), torso=(12, 0, 0), cabeza=(-8, 0, 0), orejaD=(0, 0, 0), orejaI=(0, 0, 0), falda=0, pieD=pie(.020, 0, .070, 0, 12), pieI=pie(-.020, 0, -.050, 0, -14), colaF=(0, 0, 0, 0, 0))
ESTIRA = dict(cadera=(0, .060, .020), giro=(2, 0, 0), torso=(-8, 0, 0), cabeza=(-10, 0, 0), falda=.2, pieD=pie(-.030, .060, -.020, 0, 8, 52, 0, .6), pieI=pie(.030, .030, -.110, 0, -8, 58, 0, .6), cola=(-8, 0, 0), orejaD=(0, 10, 0), orejaI=(0, 10, 0))
def salta(A):
    """El juego ya la está subiendo: se estira entera y enseguida junta las rodillas. A: cómo va en el aire con lo que lleva."""
    return claves([(0, A(**AGACHA)), (.09, A(**ESTIRA)), (.20, A(**ESTIRA)), (T_SAL, A())])
def p_salto(): return salta(AIRE)
def flota(A, t):
    a = TAU*t/T_AIR; w = math.sin(a); c = math.cos(a); p = A(); mas(p, giro=(1.5*w, 0, 2*c), torso=(0, 3*w, -1.5*c), pieD=(0, .012*w, .030*w, *[0]*5), pieI=(0, -.012*w, -.030*w, *[0]*5), cola=(5*w, 12*c, 0), orejaD=(0, 8*math.cos(2*a), 0), orejaI=(0, 8*math.cos(2*a), 0), falda=.12*math.sin(2*a), ala=(.2*math.cos(2*a), .3*math.sin(2*a))); p['abeja'][1:4] += (.05*c, .05*math.sin(2*a), .05*w); return p
def p_aire(t): return flota(AIRE, t)
def cae_(A, g, m1, fin):
    """Toca con las puntas, dobla hondo y rebota apenas."""
    return claves([(0, A()), (.045, m1), (.085, g), (.140, g), (.30, fin(cadera=(.030, .012, 0), torso=(-5, 2, -4))), (T_ATE, fin())])
HONDO = dict(cadera=(.010, -.235, -.040), giro=(17, 0, 2), torso=(15, 0, -2), cabeza=(-6, 0, 0), pieD=pie(.030, 0, .060, 0, 16), pieI=pie(-.030, 0, -.040, 0, -22), parpadoD=.55, parpadoI=.55, boca=8, sonrie=(1, 1), parpB=(.6, .6), cola=(12, 0, 0), orejaD=(0, 12, 0), orejaI=(0, 12, 0), falda=.5)
def p_aterriza():
    """Cae blandito, planta el bastón y se sujeta la enagua."""
    g = QUI(**HONDO, manoD=palma('D', (.360, .640, .240), (.10, -.80, .55), (-.60, -.30, .70), .2, 'T', polo=(1.0, 0, -.5))); g['manoI'][:] = EN_BASTON(.02); m1 = con(AIRE(), cadera=(0, -.03, 0), giro=(9, 0, 0), falda=.7, **espada((-.600, .980, .340), (-.14, .97, .10), (.35, 0, 1), polo=(1.0, -.3, -.5))); return cae_(AIRE, g, m1, lambda **k: QUI(P0(), **k) if k else P0())
def fx_aterriza(t, W, pos): return junta(polvo(t, .070, V(.20, .04, .14), 3, .50, .32, base=0, abre=.42), polvo(t, .070, V(-.20, .04, -.04), 3, .50, .32, base=3, abre=.42))
T_MON = 1.2
def monta_(**k):
    """El cuerpo montado: las patas en V. El suelo del modelo (y = 0) es la silla."""
    return con(**{**dict(cadera=(0, -.495, -.050), giro=(-6, 0, 0), torso=(5, 0, 0), cabeza=(-2, 0, 2), pieD=pie(.270, .030, .380, 0, 34, -56), pieI=pie(-.270, .030, .380, 0, -34, -56), cola=(2, 0, 0), espL=SIN_BAS, pta=SIN_PTA), **k})
def MO(**k): return monta_(**{**dict(manoD=puño('D', (.140, .860, .470), (-.55, .60, .45), (-.35, -.25, .90), 'T', polo=(1.0, -.4, -.5))), **espada((-.480, .880, .380), (-.22, .95, .08), (.6, 0, .8), w='T', polo=(1.0, -.6, -.5)), **k})
def trota(M, t): T = T_MON*2; b = aire(t, T/2, .45); s = S_(t, T); p = M(); mas(p, torso=(-2*b, 0, 2.0*s), cabeza=(-1.0*b, 6*s, 2.4*s), respira=1.0*b, parpadoD=.9*parpadeo(t, 1.5), parpadoI=.9*parpadeo(t, 1.5), ala=(.3 + .2*s, 0)); mece(p, t, T/2, .8); return p
def p_monta(t): return trota(MO, t)
def galopa(M, t):
    T = .56; a = TAU*t/T; h = math.sin(a); p = M(giro=(7, 0, 0), torso=(12, 0, 0), cabeza=(-2, 0, 0), viento=3.0, **FELIZ); mas(p, cadera=(0, .035*h, .010*math.cos(a)), torso=(-5*math.sin(a - .5), 0, 0), cabeza=(2.5*math.sin(a - .9), 0, 0), manoD=mm(0, .018*h, 0), manoI=(0, .02*h, 0, 0, .05*h, .05*h, *[0]*11), gola=.08 + .05*h, colaF=(0, 0, 0, .55, 0), cola=(9*math.sin(a + 1), 8*h, 0), lengua=(0, .16*h), orejaD=(6, -22 - 10*h, 0), orejaI=(6, -22 - 10*h, 0), interes=(-.2 - .2*h, -.2 - .2*h), ala=(.6 + .3*h, .2)); vuela(p, 1, (.16 + .05*math.cos(a), 1.62 + .05*h, -.40), 0); return p
def p_monta_corre(t): return galopa(MO, t)

# ------------------------------------------------------------------------------ armarlo todo
OTROS = ('golden_retriever_hembra_pelea', 'golden_retriever_hembra_gestos', 'golden_retriever_hembra_guardian', 'golden_retriever_hembra_rastreador')
def clips(e, R):
    """(nombre, duración, postura(t), efectos, cuadros por segundo, de dónde sale y a dónde vuelve)."""
    L = [('Idle_loop', T_IDLE, p_idle, None, 30, '-'), ('Guardia_loop', T_GUA, p_guardia, None, 30, '-'), ('Libre_loop', T_IDLE, p_libre, None, 30, '-'), ('Guardia_libre_loop', T_GUA, p_guardia_libre, None, 30, '-'), ('Caminar_loop', T_CAM, p_caminar, None, 30, '-'), ('Caminar_libre_loop', T_CAM, p_caminar_libre, None, 30, '-'), ('Correr_loop', T_COR, p_correr, None, 30, '-'), ('Correr_libre_loop', T_COR, p_correr_libre, None, 30, '-'),
         ('Salto', T_SAL, p_salto(), None, 30, '-'), ('Aire_loop', T_AIR, p_aire, None, 30, '-'), ('Aterriza', T_ATE, p_aterriza(), fx_aterriza, 60, ('-', 'I')), ('Monta_loop', T_MON*2, p_monta, None, 30, '-'), ('Monta_corre_loop', .56, p_monta_corre, None, 30, '-')]
    for n in OTROS:
        try: L += __import__(n).clips()
        except ModuleNotFoundError as q:
            if n not in str(q): raise
    try: import golden_retriever_hembra_despeja as DES
    except ModuleNotFoundError: DES = None
    def T_(n, f, T):
        def g(t):
            e.tic, e.dura = t, T; p = f(t); return p if DES is None or DES.APAGADO() else DES.aplica(p, DES.en(n, t), e)
        g.sola = f; return g
    def corta(f, T, si):
        """Los efectos se apagan antes de que termine la animación: nada queda en el aire."""
        if f is None or not si: return f
        def g(t, W, pos):
            d = f(t, W, pos); k = 1 - suave((t - T + .20)/.15); return d if k >= 1 else {n: (x, g_, np.asarray(s, float)*k) for n, (x, g_, s) in d.items()}
        return g
    return [(n, T, T_(n, f, T), corta(fx, T, not n.endswith('_loop') and n not in SIGUE), fps, u) for n, T, f, fx, fps, u in L]
SIGUE = CL.SIGUE; REPOSO = CL.REPOSO; REPOSO.update({'g': 'Guardia_g_loop', 'i': 'Idle_r_loop', 'r': 'Guardia_r_loop', 'p': 'Guardia_p_loop'}); CL.clips = clips; posar, preparar = CL.posar, CL.preparar
def animar(m, R, escala, solo=None, procesos=4):
    """Lo mismo que hace el de todos, repartido en más procesos. solo: nada más que esos clips (y los reposos, de donde salen todos)."""
    from multiprocessing import get_context
    g = CL._G; e = CL.esqueleto(m, R); E_.update(e=e, R=R, m=m); todos = [(q[0], q[1]) for q in clips(e, R)]; BA = list(REPOSO.values()); falta = [(n, T) for n, T in todos if solo is None or n.replace('_loop', '') in solo or n in BA]; g.update(m=m, R=R, escala=escala, base={}, faltan={n for n, _ in falta})
    def reparte(L):
        with get_context('fork').Pool(procesos) as po: return {n: (T, z, fps) for h in po.imap_unordered(CL._hornea, [[n] for n, T in sorted(L, key=lambda q: -q[1])]) for n, T, z, fps in h}
    R0 = reparte([q for q in falta if q[0] in BA]); ine = CL.inercia(m, e, R)
    for a, n in REPOSO.items(): g['base'][a] = {k: {**q, **({'t': q['t']/escala} if 't' in q else {})} for k, q in R0[n][1][0].items() if k in ine.sueltas}
    m.clips.clear(); H_ = reparte([(n, T) for n, T in falta if n not in BA and not (n in SIGUE.values() and next(k for k, v in SIGUE.items() if v == n) in g['faltan'])]); H_.update(R0)
    for n, T in falta: T, z, fps = H_[n]; k = len(z) - 1; m.clip(n, T, (lambda t, z=z, k=k, T=T: z[min(k, int(round(t/T*k)))]), fps)
    return e
