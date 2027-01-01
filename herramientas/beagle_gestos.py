"""El Beagle rastreador, él y ella, cuando no pelea: las emociones y lo que hace si lo dejan solo.

Cuando necesita las dos manos, el arma queda parada en su culata, al lado. Los nombres y los segundos de las emociones son los de los gatos, para que el juego las dispare igual.
Lo suyo son las orejas: con ellas saluda, se tapa los ojos para llorar y para dormir, baila y se abriga. Y la nariz: si lo dejan solo se va al suelo detrás de un rastro. Él se tira una galleta
y no le achunta a la primera; a ella se le cae un pétalo del sombrero y se le queda pegado en la nariz.
"""
from beagle_pelea import *
import beagle_clips as K, beagle_pelea as A
import esfinge_gestos as GE
from esfinge_gestos import corazones
SUE_I, SUE_D = SUELTA, SUELTA_D
FLO = suelta(el(-.800, -.760), .502, .280, (-.045, 1, .020), (.12, 0, -1))                                              # el arma parada en la culata
def P1(**k): return con(P0(), **{**dict(basL=(0, *FLO[1:])), **k})
def LI(**k): return con(P0(), **{**dict(manoI=SUE_I, manoD=SUE_D, basL=FLO, dosm=(0, X2, 0, 0, 1)), **k})
def BAJ(k_=1, **k): return con(P0(), **{**dict(cadera=(-.020, -.200, 0), giro=(6, 6, 0), torso=(13, 8, -6), cabeza=(6, -10, 0), basL=(k_, *FLO[1:]), **ar((el(-.800, -.760), .502, .280), (-.045, 1, .020), (.12, 0, -1))), **k})          # se agacha y la deja en el suelo
def gesto(K_, T, suma=None, entra=.30, sale=.34, **k): return claves([(0, P1()), (entra*.62, BAJ(0)), (entra*.66, BAJ(1)), (entra, LI())] + K_ + [(T - sale, LI()), (T - sale*.52, BAJ(1)), (T - sale*.48, BAJ(0)), (T, P1())], suma=suma, **k)
def rapido(p, t, t0, t1, hz, **a):
    k = tramo(t, t0, t1, .06, .10); w = math.sin(TAU*(t - t0)*hz); mas(p, **{n: tuple(x*k*w for x in v) if isinstance(v, tuple) else v*k*w for n, v in a.items()}); return k, w
def orejas(a, b=None): return dict(orejaD=a, orejaI=a if b is None else b)
TAPA = orejas((74, -34, -20))                                                                                           # las orejas sobre los ojos
PAL = lambda l, c, d, n, ci=.2, w='R', polo=(1.0, -.6, -.3), **k: palma(l, V((1 if l == 'D' else -1)*c[0], *c[1:]), V((1 if l == 'D' else -1)*d[0], *d[1:]), V((1 if l == 'D' else -1)*n[0], *n[1:]), ci, w, polo=polo, **k)          # lo mismo en las dos manos
AMBAS = lambda *a, **k: dict(manoD=PAL('D', *a, **k), manoI=PAL('I', *a, **k))

# ------------------------------------------------------------------------------ emociones
T_SAL_ = 1.90
def _saludo():
    """Saluda con la oreja: la toma de la punta, la levanta como quien se saca el sombrero y la agita."""
    O = lambda y=80, dz=0.0: dict(orejaD=(4, y, 0), manoD=palma('D', V(.700*KB, 1.800 + dz, .160), (-.25, .95, .10), (-.3, -.1, 1), .55, 'C', polo=(1.0, -.6, -.5)))
    a = con(P0(), cadera=(0, -.060, 0), torso=(7, 0, 0), cabeza=(6, 0, el(4, -4)), orejaD=(6, 10, 0), manoD=palma('D', V(.440*KB, 1.480, .260), (-.15, .95, .20), (-.3, -.1, 1), .55, 'C', polo=(1.0, -.6, -.5))); s = con(P0(), giro=(0, 4, 2), torso=(-4, -3, -5), cabeza=(-5, 0, -9), sonrie=(1, 1), boca=11, lengua=(.5, .3), cejaD=.18, cejaI=.18, cola=(24, 0, 0), colea=1.0, **O())
    def suma(p, t): k = tramo(t, .56, 1.52, .10, .14); w = math.sin(TAU*(t - .56)*2.7)*k; p['orejaD'][1] += 16*w; mas(p, manoD=mm(.030*w, .110*w, 0), giro=(0, 5*w, 0), torso=(0, -5*w, 0)); mas(p, boca=6*campana(t, .74, .09) + 6*campana(t, 1.10, .09), veleta=40*w)
    return claves([(0, P0()), (.26, a), (.50, s), (1.50, s), (T_SAL_, P0())], suma=suma)
def _risa():
    """Se ríe a aullidos: jau, jau, JAU, cada uno más arriba, hasta que se dobla y se pega en la rodilla. Le queda la lengua afuera."""
    R_ = lambda u, bo: con(P0(), cadera=(0, -.060 + .04*u, 0), giro=(-1 - 2*u, 0, 0), torso=(1 - 13*u, 0, -2), cabeza=(1 - 24*u, 0, 3), boca=bo, sonrie=(1, 1), feliz=min(1, .4 + u), cejaD=.2, cejaI=.2, manoD=palma('D', V(.120, 1.010, .400), (-.95, .10, .15), (0, 0, -1), .15, 'T'), **orejas((-4, 16 + 20*u, 0)), colea=.5*u)
    d = con(P0(), cadera=(0, -.190, -.040), giro=(12, 0, 0), torso=(28, 0, 0), cabeza=(12, 0, 0), boca=20, sonrie=(1, 1), feliz=1.0, manoD=palma('D', V(.230, .720, .360), (-.35, -.50, .75), (-.1, -1, -.1), .05, 'R'), **orejas((26, 6, 0)), cejaD=.2, cejaI=.2); f = con(P0(), torso=(-1, 0, 3), cabeza=(-3, 0, 7), boca=9, sonrie=(1, 1), lengua=(.9, .6), parpadoD=.35, parpadoI=.35, rubor=.7, colea=.8, **orejas((0, 4, 0)))
    def suma(p, t):
        for t0, t1, a in ((.14, .40, .6), (.46, .74, .8), (.80, 1.16, 1.0)): k = tramo(t, t0, t1, .05, .08); w = math.sin(TAU*(t - t0)*5.8); mas(p, boca=7*a*k*w, torso=(1.6*a*k*w, 0, 0), cabeza=(2.2*a*k*w, 0, 0), respira=.8*k*w)
        k = tramo(t, 1.26, 1.86, .06, .08); g = abs(math.sin(TAU*(t - 1.26)*2.6)); mas(p, manoD=mm(0, .15*k*g, .03*k*g), torso=(-3*k*g, 0, 0), boca=5*k*math.sin(TAU*t*6))
    return claves([(0, P0()), (.16, R_(.1, 9)), (.38, R_(.2, 11)), (.50, R_(.5, 15)), (.72, R_(.55, 17)), (.84, R_(1, 22)), (1.12, R_(1.05, 23)), (1.30, d), (1.84, d), (2.02, f), (2.16, f), (GE.T_RIS, P0())], suma=suma)
def fx_risa(t, W, pos):
    d = {}
    for i, (t0, sg) in enumerate(((.60, 1), (.95, -1), (1.40, 1), (1.66, -1))):
        u = (t - t0)/.55
        if 0 < u < 1: d[f'Gota{i % 3}'] = (en_cab(W, pos, sg*.27, .10, .33) + V(sg*.42*u, .30*u - 1.05*u*u, .10*u), rz(-sg*(.9 - 1.9*u)), .80*nace(u, .12, .3))
    return d
def _enojo():
    """Gruñe bajito, con el pelo parado. Después ladra dos veces con todo el cuerpo y golpea el suelo con la culata."""
    b0 = dict(cenoD=17, cenoI=17, parpadoD=.28, parpadoI=.28, parpB=(.4, .4), grune=(1, 1), sonrie=(-.3, -.3), pupila=.3, eriza=1.0, cola=(30, 0, 0)); PU = lambda y=0.0, z=.300: puño('D', alc('D', (.560, 1.000 + y, z)), (-.4, -.75, .3), (-.5, .2, .8), 'T', polo=(1.0, .0, -.7)); G_ = lambda y, z=0.0: ar((el(-.700, -.650), .505 + y, .330 + z), (-.05, 1, .04), (.12, 0, -1), polo=(1.0, -.3, -.5))
    a = con(P0(), cadera=(0, -.200, -.010), giro=(10, 0, 0), torso=(22, 4, -4), cabeza=(-10, 0, 0), boca=5, manoD=PU(), **orejas((-8, 14, 0)), **b0, **G_(.03)); la = lambda y, bo: con(a, raiz=(0, .03 + y, .05), cadera=(0, -.100, .030), giro=(4, 0, 0), torso=(8, 0, -3), cabeza=(-16, 0, 0), boca=bo, manoD=PU(.06, .210), **orejas((-20, 46, 0)), **G_(.24, .04)); f = con(a, cadera=(0, -.215, 0), torso=(23, 4, -4), boca=6, **G_(0)); so = con(P0(), cadera=(0, -.050, 0), torso=(3, 0, 0), cabeza=(4, el(16, -16), 0), cenoD=9, cenoI=9, sonrie=(-.4, -.4), parpadoD=.5, parpadoI=.5, manoD=PU(-.05, .16), respira=1.6, eriza=.3, nariz=-3)
    def suma(p, t): k = tramo(t, .18, 1.02, .12, .10); mas(p, cabeza=(.9*k*math.sin(TAU*t*21), .5*k*math.sin(TAU*t*17), 0), boca=1.6*k*math.sin(TAU*t*19), respira=.5*k)
    return claves([(0, P0()), (.24, a), (.96, con(a, cadera=(0, -.215, -.020))), (1.05, la(.07, 28)), (1.16, f), (1.28, con(f, cadera=(0, -.225, 0))), (1.36, la(.09, 32)), (1.47, f), (1.66, f), (1.88, so), (GE.T_ENO, P0())], suma=suma)
def fx_enojo(t, W, pos):
    c = V(el(-.700, -.650), .05, .33); d = junta(polvo(t, 1.12, c, 4, .65, .38, base=0, abre=.5), polvo(t, 1.43, c, 4, .65, .38, base=4, abre=.5)); u = (t - .24)/1.44
    if 0 < u < 1: d['Vena'] = (en_cab(W, pos, .30, .50, .12), ry(.25), nace(u, .10, .10)*(1.45 + .26*math.sin(TAU*t*3.2)))
    return d
def _tristeza():
    """Se tapa los ojos con sus propias orejas y llora debajo. Asoma uno, por si alguien miró."""
    Mo = lambda y=0.0: AMBAS((.150, 1.760 + y, .520), (-.35, .90, .0), (.1, .1, -1), .30, 'C', polo=(1.0, -.9, .1)); tr = dict(cenoD=-17, cenoI=-17, cejaD=.18, cejaI=.18, sonrie=(-1, -1), pupila=1.1, colaF=(0, 1, 0, 0), cola=(0, 0, 0))
    a = LI(cadera=(0, -.090, -.020), giro=(5, 0, 0), torso=(13, 0, 0), cabeza=(15, 0, 4), parpadoD=.34, parpadoI=.34, **orejas((10, -4, 0)), **tr); b = con(a, cadera=(0, -.140, -.030), torso=(20, 0, 0), cabeza=(22, 0, -4), **CIERRA, **TAPA, **Mo()); c = con(b, orejaD=(30, 8, 0), parpadoD=.10, cabeza=(16, 0, 7), cejaD=.25, **{'manoD': palma('D', V(.310, 1.700, .520), (-.20, .95, .0), (-.1, .1, -1), .30, 'C', polo=(1.0, -.9, .1))})
    def suma(p, t): k = tramo(t, .78, 2.10, .12, .16); w = math.sin(TAU*(t - .78)*3.4); mas(p, torso=(-2.6*k*max(0, w), 0, 0), cabeza=(-2.0*k*w, 0, 0), respira=.9*k*w, hombroD=(0, 5*k*max(0, w)), hombroI=(0, 5*k*max(0, w)), boca=3*k*max(0, w)); mas(p, mirada=(14*tramo(t, 2.36, 2.80, .08, .08)*math.sin(TAU*(t - 2.36)*1.1), 0))
    return gesto([(.46, a), (.74, b), (2.08, b), (2.30, c), (2.84, c), (3.02, con(a, cabeza=(10, 0, 0)))], GE.T_TRI, suma=suma)
def fx_tristeza(t, W, pos):
    d = {}; k = tramo(t, .55, 3.05, .30, .25); c = en_cab(W, pos, 0, 0, 0)*V(1, 0, 1) + V(-.06, el(2.98, 3.05) + .03*math.sin(TAU*t*.7), .02)
    if k > .01:
        d['Nube'] = (c, I3, 1.65*k)
        for i in range(6): u = (t*1.55 + i/6*1.0 + .37*i) % 1.0; d[f'Lluvia{i}'] = (c + V(-.27 + .108*i, -.10 - .62*u, .10*math.sin(i*2.4)), I3, 1.10*k*nace(u, .12, .18))
    for i, (t0, sg) in enumerate(((.95, 1), (1.35, -1), (1.75, 1))):
        u = (t - t0)/.75; x0 = V(sg*.170, -.160, .330)
        if 0 < u < 1: d[f'Gota{i}'] = (en_cab(W, pos, *x0) - V(0, 1.25*u*u, -.06*u), I3, .74*nace(u, .25, .12))
    return d
def _sorpresa():
    """Salta con las orejas paradas de punta, como dos signos de exclamación. Después hace como que nada."""
    a = con(P0(), raiz=(0, .150, -.050), cadera=(0, .030, 0), giro=(-6, 0, 0), torso=(-9, 0, 0), cabeza=(-6, 0, 0), boca=26, parpadoD=-.14, parpadoI=-.14, cenoD=-9, cenoI=-9, cejaD=.32, cejaI=.32, sonrie=(-.2, -.2), pupila=.25, eriza=1.0, cola=(40, 0, 0), pieD=pie(.120, .110, .060, 0, 26, 24), pieI=pie(-.120, .080, -.020, 0, -26, 30), **orejas((-6, 128, 0)), alas=(.7, 24, 0), lupa=.35, veleta=540, **ar((-.620*KB, 1.160, .240), (-.34, .93, .10), (.1, .1, -1), w='T'), manoD=D_((.740, 1.400, .260), (.45, .75, .35), (-.2, 0, 1), -.02, 'T')); b = con(a, raiz=(0, 0, -.050), cadera=(0, -.140, -.030), torso=(8, 0, 0), cabeza=(-2, 0, 0), pieD=pie(.120, 0, .060, 0, 26), pieI=pie(-.120, 0, -.050, 0, -26), **orejas((6, 84, 0)), alas=(.3, -10, 0), veleta=700); c = con(b, cadera=(0, -.060, -.020), torso=(-2, 0, 0), cabeza=(-4, 0, 0), boca=12, **orejas((-4, 104, 0)), veleta=720); d = con(P0(), cabeza=(-4, el(-26, 26), 0), mirada=(el(-8, 8), -4), sonrie=(.1, .1), boca=4, parpadoD=.35, parpadoI=.35, **orejas((0, 6, 0)), veleta=720); fi = con(P0(), veleta=720)
    def suma(p, t): k = tramo(t, .22, .86, .05, .15); mas(p, cabeza=(0, 1.2*k*math.sin(TAU*t*17), 0), torso=(0, 1.0*k*math.sin(TAU*t*17 + 1), 0), orejaD=(0, 5*k*math.sin(TAU*t*15), 0), orejaI=(0, 5*k*math.sin(TAU*t*15 + 1), 0))
    return claves([(0, P0()), (.10, a), (.18, con(a, raiz=(0, .160, -.050))), (.29, b), (.40, c), (.84, c), (1.06, d), (1.26, d), (GE.T_SOR, fi)], suma=suma)
def fx_sorpresa(t, W, pos): u = (t - .07)/.95; return junta({'Admira': (en_cab(W, pos, .02, el(.86, .98) + .10*math.sin(math.pi*min(1, u*3)), .05), rz(-.10), nace(u, .10, .2)*(1.45 + .55*campana(u, .10, .10)))} if 0 < u < 1 else {}, lluvia(t, .10, en_cab(W, pos, 0, .45, 0), 5, .9, .35, 1.25, .9, sem=9))
T_CAR = GE.T_CAR
def _carino():
    """Los ojitos: junta las manos, ladea la cabeza para un lado y para el otro, las cejas arriba. Nadie le ha dicho nunca que no. Después se abraza con sus orejas."""
    J = lambda y=0.0: AMBAS((.060, 1.130 + y, .470), (-.15, .92, .36), (-1, 0, .1), .15, 'T', polo=(1.0, -.9, -.1)); oj = dict(pupila=1.35, cejaD=.30, cejaI=.30, cenoD=-13, cenoI=-13, parpadoD=-.04, parpadoI=-.04, sonrie=(.25, .25), rubor=.8, boca=0); a = LI(cadera=(0, -.090, 0), giro=(4, 0, 0), torso=(8, 0, 0), cabeza=(6, 0, 19), **orejas((4, 4, 0), (4, 12, 0)), **oj, **J(), colea=.6); b = con(a, cabeza=(6, 0, -19), **orejas((4, 12, 0), (4, 4, 0))); ab = LI(cadera=(0, -.060, 0), torso=(3, 0, 5), cabeza=(9, 0, 9), feliz=1.0, sonrie=(1, 1), rubor=1.0, colea=1.0, **orejas((30, -22, 0)), **AMBAS((.060, 1.380, .440), (-.90, .36, -.10), (0, .1, -1), .25, 'T', polo=(1.0, -.9, .0)))
    def suma(p, t): k = tramo(t, .70, 1.84, .10, .10); mas(p, manoD=mm(0, .018*k*math.sin(TAU*t*2.2), 0), manoI=mm(0, .018*k*math.sin(TAU*t*2.2), 0)); q = tramo(t, 2.10, 2.92, .15, .15); w = math.sin(TAU*(t - 2.1)*1.4); mas(p, torso=(0, 5*q*w, 3*q*w), cabeza=(0, 0, -7*q*w), respira=.7*q*w)
    return gesto([(.56, a), (1.10, a), (1.28, b), (1.82, b), (2.12, ab), (2.90, ab)], T_CAR, suma=suma)
def fx_carino(t, W, pos): return junta(*[corazones(t, t0, en_cab(W, pos, 0, .30, .30) + V(dx, 0, 0), 3, 1.0, .95) for t0, dx in ((.85, .50), (2.10, -.45))])
T_ORG = GE.T_ORG
def _orgullo():
    """La foto de la portada: el arma al hombro, una pata adelante, la capa al viento. Él se baja la lupa y se la sube de un soplido; a ella se le acomoda la veleta hacia donde mira."""
    AH_ = lambda: ar((-.400*KB, 1.130, .340), (-.42, .84, -.34), (-.30, .30, .90), polo=(1.0, -.5, -.3)); a = con(P0(), cadera=el((-.040, -.010, 0), (.050, -.010, 0)), giro=el((-2, 10, 3), (-2, 12, -4)), torso=el((-9, 6, -5), (-8, 6, 6)), cabeza=el((-9, 24, 3), (-8, 24, -4)), pieD=pie(.120, 0, .230, 0, 28), pieI=pie(-.070, 0, -.060, 0, -24), manoD=CINTURA(), **AH_(), sonrie=(.7, .7), parpadoD=.30, parpadoI=.30, cenoD=5, cenoI=5, cejaD=.06, cejaI=.06, cola=(34, 0, 0), alas=(.75, 10, 0), veleta=180, **orejas((-14, 14, 0))); b = con(a, cabeza=el((-7, -12, -3), (-6, -12, 4)), sonrie=(1, 1), boca=2, parpadoD=.10, parpadoI=el(.10, .95), lupa=1.0, alas=(.85, 20, 0), veleta=0); a0 = con(a, alas=(.3, -30, 10))
    def suma(p, t): k = tramo(t, .35, 2.45, .35, .30); p['viento'][0] += 1.0*k; mas(p, respira=1.5*k); q = tramo(t, .8, 2.3, .2, .2); p['alas'][1] += 6*q*math.sin(TAU*t*1.1); mas(p, orejaD=(-4*q*math.sin(TAU*t*1.3), 5*q*math.sin(TAU*t*1.3), 0), orejaI=(-4*q*math.sin(TAU*t*1.3 + .6), 5*q*math.sin(TAU*t*1.3 + .6), 0)); p['colea'][0] += .7*tramo(t, 1.75, 2.45, .15, .2)
    return claves([(0, P0()), (.26, a0), (.72, a), (1.35, a), (1.60, b), (2.30, b), (T_ORG, P0())], suma=suma)
def fx_orgullo(t, W, pos): u = (t - 1.66)/.62; return junta({'Destello0': (en_cab(W, pos, el(.150, -.075), el(.030, -.135), el(.460, .520)), rz(1.6*u), 1.25*nace(u, .30, .55))} if 0 < u < 1 else {}, lluvia(t, .55, V(0, 1.4, -.5), 7, 1.3, .9, 1.9, .95, sem=12))
T_BAI, T_PLA, T_REC = GE.T_BAI, GE.T_PLA, GE.T_REC
def p_baile(t):
    """Cuatro tiempos: una oreja, la otra oreja, las dos, y la cadera. Las manos las siguen."""
    T = T_BAI; f = t/T*4; b = abs(math.sin(math.pi*f)); g = TAU*t/T; w = math.sin(g); w2 = math.sin(2*g); u1, u2 = max(0, math.sin(2*g)), max(0, -math.sin(2*g))
    Br = lambda l, u, k: palma(l, alc(l, ((1 if l == 'D' else -1)*(.440 + .22*k), 1.160 + .46*k, .440 - .14*k)), ((1 if l == 'D' else -1)*(.10 + .2*k), .45 + .5*k, .75 - .6*k), ((1 if l == 'D' else -1)*-.2, -.5, .8), .25, 'R', polo=(1.0, -.45, -.5))
    p = LI(cadera=(.075*w, -.100 + .060*b, 0), giro=(2, 14*w, 8*w), torso=(1, -17*w, -13*w), cabeza=(-4 + 6*(1 - b), 9*w, -10*w), feliz=float(.25 < t/T < .75), parpadoD=.04, parpadoI=.04, sonrie=(1, 1), boca=8 + 7*b, lengua=(.5, .3 + .4*b), manoD=Br('D', 0, u1), manoI=Br('I', 0, u2), pieD=pie(.120, 0, .050, 26*max(0, -w), 26), pieI=pie(-.120, 0, -.010, 26*max(0, w), -26), cola=(26, 34*w2, 30*math.sin(2*g - .9)), orejaD=(0, 6 + 92*u1, 0), orejaI=(0, 6 + 92*u2, 0), alas=(.20 + .2*b, -14 + 20*b, 0), veleta=360*t/T); return p
fx_baile = GE.fx_baile
def _planta(): return claves([(0, P1()), (.13, BAJ(0)), (.145, BAJ(1)), (.26, LI(cadera=(0, -.075, 0), torso=(5, 0, 0))), (T_PLA, p_baile(0.0))])
def _recoge(): return claves([(0, p_baile(0.0)), (.16, LI(cadera=(0, -.120, 0), torso=(8, 0, 0))), (.27, BAJ(1)), (.285, BAJ(0)), (T_REC, P1())])

# ------------------------------------------------------------------------------ cuando lo dejan solo
T_RAS = 3.80
def _rasca():
    """Se rasca detrás de la oreja. Cada vez más rico: se le cierran los ojos, se le va la lengua y la pata empieza a golpear el suelo sola."""
    r = con(P0(), cadera=(.030, -.060, 0), giro=(2, 6, 2), torso=(5, 8, -9), cabeza=(6, 12, -19), manoD=palma('D', V(.400*KB, 1.720, .150), (-.72, .60, -.30), (-.6, -.5, -.5), .55, 'C', polo=(1.0, -.3, -.2)), parpadoD=.75, parpadoI=.50, sonrie=(.8, .8), boca=2, orejaD=(0, 56, 0)); r2 = con(r, cabeza=(4, 14, -25), parpadoD=1, parpadoI=1, feliz=1.0, boca=9, lengua=(.9, .6), sonrie=(1, 1), colea=.6); q_ = con(P0(), cabeza=(-4, 8, 4), sonrie=(1, 1), boca=6, lengua=(.5, .3), cejaD=.16, cejaI=.16, colea=.7, manoD=D_((.520, .900, .240), (.1, -.7, .7), (-.8, 0, .2), .3))
    def suma(p, t): k = tramo(t, .36, 2.45, .10, .10); w = math.sin(TAU*(t - .36)*7.5); q = tramo(t, .90, 2.45, .5, .08); mas(p, manoD=mm(.012*k*w, .034*k*w, .010*k*w), cabeza=(0, 0, 1.8*k*w), orejaD=(5*k*w, 12*k*w, 0)); z = max(0, math.sin(TAU*(t - .90)*7.5))*q; p['pieI'][1] += .065*z; p['pieI'][3] += 10*z; mas(p, cadera=(0, .008*q*w, 0)); s = tramo(t, 2.70, 3.30, .05, .10); mas(p, cabeza=(0, 15*s*math.sin(TAU*(t - 2.7)*4.5), 0), orejaD=(0, 26*s, 0), orejaI=(0, 26*s, 0))
    return claves([(0, P0()), (.36, r), (.90, r), (1.35, r2), (2.46, r2), (2.72, q_), (3.34, q_), (T_RAS, P0())], suma=suma)
def fx_rasca(t, W, pos): c = V(pos['PieI'][0], .04, pos['PieI'][2] + .10); return junta(polvo(t, 1.05, c, 3, .5, .28, base=0, abre=.3), polvo(t, 1.70, c, 3, .5, .28, base=3, abre=.3)) if .9 < t < 2.5 else {}
T_SAC = 2.80
def _sacude():
    """Se sacude como si saliera del agua: las orejas como hélices, después el cuerpo, al final la punta de la cola. Vuelan hojas (en ella, pétalos). Queda despeinado y un poco mareado."""
    a = con(P0(), cadera=(0, -.130, -.010), giro=(6, 0, 0), torso=(14, 0, 0), cabeza=(10, 0, 0), pieD=pie(.170, 0, .100, 0, 28), pieI=pie(-.150, 0, -.060, 0, -28), manoD=D_((.560, .860, .260), (.2, -.4, .9), ci=.2), **CIERRA, sonrie=(-.2, -.2), **ar((-.560*KB, .880, .330), (-.16, .95, .24), (.10, .2, -.97))); f = con(P0(), cadera=(0, -.050, 0), torso=(3, 0, 0), cabeza=(3, 0, 0), pieD=pie(.120, 0, .060, 0, 24), pieI=pie(-.100, 0, -.040, 0, -24), parpadoD=.30, parpadoI=.10, eriza=1.0, sonrie=(1, .7), boca=8, lengua=(.8, .5), pupila=.5, manoD=D_((.560, .980, .200), (.3, -.2, .9), ci=.2), orejaI=(0, 96, 0)); g = con(P0(), torso=(-2, 0, 0), cabeza=(-4, 0, 0), feliz=1.0, sonrie=(1, 1), colea=.7, orejaI=(0, 20, 0))
    def suma(p, t):
        hz = 6.5; o = lambda c, d_=.0: tramo(t, c, c + .78, .12, .20)*math.sin(TAU*(t - .30)*hz - d_); h, to, ca, co = o(.30), o(.42, .9), o(.54, 1.7), o(.70, 2.6); kh = tramo(t, .30, 1.08, .12, .20); mas(p, cabeza=(0, 28*h, 13*h), torso=(0, 17*to, 6*to), giro=(0, 13*ca, 5*ca), cadera=(.016*ca, 0, 0), orejaD=(0, 62*kh + 34*h, 0), orejaI=(0, 62*kh - 34*h, 0), manoD=mm(.05*to, .03*to, 0), veleta=90*h); p['cola'][1] += 46*co; p['cola'][2] += 40*co; k = tramo(t, .34, 1.25, .1, .2); p['alas'][0] = max(p['alas'][0], .40*k); p['alas'][1] += 26*to; p['eriza'][0] = max(p['eriza'][0], suave((t - .55)/.5)*(1 - suave((t - 1.95)/.4))); p['tela'][:] = (.3, 84) if k > .2 else p['tela']
        q = tramo(t, 1.46, 2.06, .12, .20); u = TAU*(t - 1.46)*1.6; mas(p, cabeza=(4*q*math.cos(u), 0, 8*q*math.sin(u)), mirada=(9*q*math.cos(2*u), 7*q*math.sin(2*u)), torso=(0, 0, -3*q*math.sin(u)))
    return claves([(0, P0()), (.28, a), (1.22, a), (1.46, f), (2.02, f), (2.26, g), (2.48, g), (T_SAC, P0())], suma=suma)
def fx_sacude(t, W, pos): return junta(lluvia(t, .46, V(0, 1.5, 0), 8, 1.5, .35, 1.3, 1.0, sem=7), polvo(t, .60, V(0, .9, 0), 5, .8, .55, base=0, abre=.9), {f'Estrella{i}': (en_cab(W, pos, 0, .62, .02) + V(.44*math.cos(TAU*(.8*t + i/3)), .03*math.sin(TAU*(t + i/3)), .44*math.sin(TAU*(.8*t + i/3))), ry(3*t), .9*tramo(t, 1.46, 2.10, .1, .15)) for i in range(3) if 1.46 < t < 2.10})
T_RST = 5.60
PISTAS = (V(.30, .012, .62), V(.06, .012, .78), V(-.16, .012, .62), V(-.36, .012, .80), V(-.58, .012, .66))           # el rastro que solo ve su nariz
def _rastrea():
    """La nariz se va al suelo y él detrás: olfatea de un lado a otro y las huellas se encienden a su paso. Él mira la última con la lupa; a ella la veleta le da la razón. Se levanta de un salto: ¡por ahí!"""
    b0 = dict(cadera=(0, -.400, -.120), giro=(22, 0, 0), pieD=pie(.200, 0, .060, 6, 30), pieI=pie(-.200, 0, -.080, 14, -30), cola=(44, 0, 0), sonrie=(.5, .5), parpadoD=.18, parpadoI=.18); M = lambda l, x, z: palma(l, V(x, .065, z), ((1 if l == 'D' else -1)*.12, 0, .99), (0, -1, 0), .12, 'R', polo=(1.0, .1, -.5)); n = lambda g, y=0: LI(**b0, torso=(52, g*.30, 0), cabeza=(34 + y, g, -g*.12), manoD=M('D', .330 + .004*g, .560), manoI=M('I', -.330 + .004*g, .540), **orejas((18, 0, 0))); lo_ = con(n(-26, -6), lupa=1.0, parpadoD=-.05, parpadoI=.55, cejaD=.2, cejaI=.05, cabeza=(28, -28, 8), pupila=1.2, boca=1); ve = con(n(-22, -20), cabeza=(6, -18, 0), parpadoD=0, parpadoI=0, cejaD=.2, cejaI=.2, veleta=-60)
    sa = LI(raiz=(0, .080, 0), cadera=(0, .010, 0), giro=(0, -14, 0), torso=(-5, -10, 0), cabeza=(-6, -16, 0), pieD=pie(.110, .080, .060, 0, 24, 20), pieI=pie(-.110, .060, -.040, 0, -24, 24), sonrie=(1, 1), boca=18, cejaD=.2, cejaI=.2, manoI=D_I((.560, 1.420, .600), (-.55, .10, .83)), manoD=D_((.540, 1.060, .300), (.3, .5, .8), ci=.4), **orejas((-6, 70, 0)), cola=(30, 0, 0), veleta=-60); pu = con(sa, raiz=(0, 0, 0), cadera=(0, -.050, .020), pieD=pie(.060, 0, .060, 0, 20), pieI=pie(-.110, 0, .120, 0, -30), boca=7, lengua=(.5, .4), colea=1.0, **orejas((-4, 8, 0)))
    def suma(p, t): olfa(p, t, .72, 3.30, 4.5, 5.5); k = tramo(t, .72, 3.2, .2, .2); mas(p, cola=(4*math.sin(TAU*t*5.5)*k, 12*math.sin(TAU*t*2.2)*k, 0), torso=(-1.5*k*max(0, math.sin(TAU*t*5.5)), 0, 0)); p['veleta'][0] += el(0, 1)*26*k*math.sin(TAU*t*.8)
    return gesto([(.68, n(24)), (1.05, n(22)), (1.45, n(6)), (1.90, n(-10)), (2.35, n(-20)), (2.75, n(-27)), (3.05, el(lo_, ve)), (3.80, el(lo_, ve)), (4.02, con(n(0, -10), cadera=(0, -.440, -.100))), (4.20, sa), (4.38, pu), (4.98, pu)], T_RST, suma=suma)
def D_I(c, d, ci=.15): return palma('I', alc('I', (-c[0], *c[1:])), d, (.2, -1, 0), ci, 'R', polo=(1.0, -.5, -.3))
def fx_rastrea(t, W, pos):
    d = {}
    for i, c in enumerate(PISTAS):
        u = (t - .92 - .44*i)/(3.4 - .28*i)
        if 0 < u < 1: d[f'Pista{i}'] = (c, ry(rad(-62 + 14*(-1)**i)), (1 + .5*campana(u, .05, .05) + .07*math.sin(TAU*t*1.5 + i))*nace(u, .05, .12))
    return junta(d, polvo(t, 4.06, V(0, .04, 0), 5, .6, .4, base=0, abre=.5))
T_GAL = 5.00
def _vuelo_g(t, mano_, na):
    """Por dónde anda la galleta: de la mano al aire, rebota en la nariz, y a la segunda, adentro."""
    S_ = lambda a, b, u, h: mz(np.asarray(a, float), np.asarray(b, float), u) + V(0, 4*h*u*(1 - u), 0)
    if t < 1.62: return mano_
    if t < 2.22: return S_(mano_, na + V(0, .05, .05), (t - 1.62)/.60, .62)
    return S_(na + V(0, .05, .05), na + V(0, -.07, -.06), min(1, (t - 2.22)/.52), .46)
def _galleta():
    """Saca una galleta, la mira con amor, la tira al aire… y le rebota en la nariz. A la segunda la caza. Mastica con los ojos cerrados y busca las migas."""
    bo = con(P0(), torso=(6, 8, 0), cabeza=(14, 16, 0), manoD=palma('D', V(.250, .860, .330), (-.5, -.6, .5), (-.5, 0, -.9), .6, 'R', polo=(1.0, -.3, -.5))); mi = con(P0(), torso=(1, 4, 0), cabeza=(2, 10, -9), manoD=palma('D', V(.300*KB, 1.380, .660), (-.30, .80, .50), (-.35, -.2, .9), .75, 'R', polo=(1.0, -.8, -.1)), pupila=1.3, cejaD=.24, cejaI=.24, sonrie=(1, 1), boca=5, lengua=(.5, .3), colea=.9); ol = con(mi, cabeza=(10, 8, -4), **CIERRA, boca=0, lengua=(0, 0)); ba = con(mi, cadera=(0, -.110, 0), torso=(8, 0, 0), cabeza=(4, 0, 0), boca=4, lengua=(0, 0), manoD=palma('D', V(.300*KB, 1.080, .600), (-.10, .20, .97), (0, 1, .1), .25, 'R', polo=(1.0, -.6, -.4))); ti = con(ba, cadera=(0, -.020, 0), torso=(-6, 0, 0), cabeza=(-30, 0, 0), boca=17, manoD=palma('D', V(.320*KB, 1.560, .560), (-.05, .90, .40), (0, .3, -1), .05, 'R', polo=(1.0, -.8, -.2))); es = con(ti, cabeza=(-34, 0, 0), boca=20, lengua=(.3, .1), manoD=D_((.560, 1.060, .320), (.3, .2, .9), ci=.2))
    au = con(es, cabeza=(-22, 0, 0), boca=3, parpadoD=1, parpadoI=1, torso=(2, 0, 0), cadera=(0, -.060, 0), cejaD=.1, cejaI=.1); oj = con(es, cabeza=(-38, 0, 0), boca=27, parpadoD=-.08, parpadoI=-.08, cadera=(0, .010, .020), raiz=(0, .05, 0), pieD=pie(.060, .05, .060, 0, 20, 12), pieI=pie(-.050, .05, -.030, 0, -20, 12)); gu = con(P0(), cadera=(0, -.070, 0), torso=(6, 0, 0), cabeza=(2, 0, 0), boca=0, **CIERRA, sonrie=(1, 1), feliz=1.0, colea=1.0, manoD=D_((.540, .960, .300), (.3, .0, .9), ci=.3)); bu = con(P0(), torso=(12, 0, 0), cabeza=(26, -6, 0), mirada=(0, 8), sonrie=(.4, .4), parpadoD=.1, parpadoI=.1, boca=2); fi = con(P0(), cabeza=(-4, 6, 6), sonrie=(1, 1), boca=7, lengua=(.9, .2), colea=.6)
    def suma(p, t): olfa(p, t, 1.00, 1.34, 4, 6.0); k = tramo(t, 2.84, 3.66, .06, .10); w = math.sin(TAU*(t - 2.84)*4.2); mas(p, boca=5*k*max(0, w), cabeza=(2.5*k*w, 0, 2*k*math.sin(TAU*(t - 2.84)*2.1)), sonrie=(0, 0)); mas(p, **orejas((0, 30*campana(t, 2.24, .08), 0))); olfa(p, t, 3.92, 4.28, 4, 6.0)
    return claves([(0, P0()), (.34, bo), (.50, bo), (.78, mi), (1.00, mi), (1.14, ol), (1.32, ol), (1.48, ba), (1.62, ti), (1.90, es), (2.20, es), (2.27, au), (2.42, es), (2.62, oj), (2.74, oj), (2.80, gu), (3.66, gu), (3.92, bu), (4.28, bu), (4.50, fi), (4.72, fi), (T_GAL, P0())], suma=suma)
def nariz(W, pos, y=0.0, z=0.0): return en_cab(W, pos, 0, -.010 + y, .560 + z)
def fx_galleta(t, W, pos):
    d = {}; k = suave((t - .44)/.10)*(1 - suave((t - 2.74)/.04)); m_ = palma_c(W, pos, 'D', .035, .100); na = nariz(W, pos)
    if k > .01: m0 = fijo('gal', t, 1.62, m_); d['GalletaG'] = (_vuelo_g(t, m_ if t < 1.62 else m0, na if t < 2.22 else fijo('nar', t, 2.23, na)), ry(.4) @ rz(.35 if t < 1.62 else 9*(t - 1.62)), 1.15*k)
    if 2.22 < t < 2.50: d['Destello0'] = (fijo('nar', t, 2.23, na), rz(3*t), 1.0*nace((t - 2.22)/.28, .25, .5))
    for i in range(4):
        u = (t - 2.92 - .17*i)/.55
        if 0 < u < 1: d[f'Migaja{i}'] = (en_cab(W, pos, .05*(-1)**i, -.13, .50) + V(.16*(-1)**i*u, .22*u - 1.5*u*u, .12*u), I3, nace(u, .1, .2))
    return d
T_PET = 5.00
def _cae_petalo(t):
    """El pétalo baja hamacándose desde el ala del sombrero hasta la punta de la nariz."""
    u = min(1, max(0, (t - .45)/1.45)); return V(.34*math.sin(4.6*u + .4)*(1 - u), 2.52 - .78*u**1.1, .62 + .18*math.sin(math.pi*u)), u
def _petalo():
    """Se le cae un pétalo del sombrero. Lo sigue con los ojos hasta que se le posa en la nariz: se pone bizca. Aguanta, aguanta… ¡achís! Vuela el pétalo y se ríe sola."""
    q = con(P0(), cabeza=(-14, 0, 0), sonrie=(.4, .4), cejaD=.2, cejaI=.2, parpadoD=-.02, parpadoI=-.02, boca=3); bi = con(P0(), cabeza=(8, 0, 0), torso=(2, 0, 0), mirada=(0, 9), parpadoD=.05, parpadoI=.05, cejaD=.24, cejaI=.24, pupila=.75, boca=0, sonrie=(-.1, -.1)); in_ = con(bi, torso=(-10, 0, 0), cabeza=(-20, 0, 4), boca=14, **CIERRA, cejaD=.3, cejaI=.3, respira=4.0, nariz=-8, **orejas((-10, 12, 0))); ac_ = con(P0(), cadera=(0, -.160, -.020), giro=(8, 0, 0), torso=(28, 0, 0), cabeza=(24, 0, 0), boca=22, **CIERRA, grune=(.5, .5), **orejas((62, 40, 0)), eriza=1.0, manoD=D_((.420, .900, .480), (.2, -.2, .9), ci=.6)); ve = con(P0(), cabeza=(-4, 0, 6), parpadoD=-.05, parpadoI=-.05, cejaD=.26, cejaI=.26, boca=4, sonrie=(.1, .1), veleta=900); ri = con(P0(), torso=(3, 0, -3), cabeza=(5, 6, -7), feliz=1.0, sonrie=(1, 1), rubor=.8, boca=6, colea=.8, manoD=palma('D', V(.080, 1.580, .620), (-.80, .58, .10), (0, .1, -1), .10, 'C', polo=(1.0, -.7, -.1)), veleta=1080); fi = con(P0(), veleta=1080)
    def suma(p, t): x, u = _cae_petalo(t); k = tramo(t, .50, 1.95, .15, .20); mas(p, cabeza=(-22*k*(1 - u), 34*k*x[0], 0), mirada=(16*k*x[0], -6*k*(1 - u))); z = tramo(t, 2.15, 2.72, .08, .08); mas(p, nariz=-5*z*max(0, math.sin(TAU*t*6)), cabeza=(0, 1.6*z*math.sin(TAU*t*6), 0)); r = tramo(t, 3.96, 4.50, .08, .10); mas(p, boca=4*r*math.sin(TAU*t*6), torso=(1.5*r*math.sin(TAU*t*6), 0, 0))
    return claves([(0, P0()), (.45, q), (1.50, q), (1.95, bi), (2.70, bi), (3.00, in_), (3.12, in_), (3.20, ac_), (3.34, ac_), (3.60, ve), (3.78, ve), (3.96, ri), (4.50, ri), (T_PET, fi)], suma=suma)
def fx_petalo(t, W, pos):
    x, u = _cae_petalo(t); na = nariz(W, pos, .045, .020); d = {}; k = suave((t - .38)/.12)
    if t < 3.20: x = mz(x, na, suave((t - 1.45)/.45)); R = ry(.5*math.sin(5*t)*(1 - u)) @ rx(-1.0 + .5*math.sin(6*t)*(1 - u)); d['PetaloG'] = (x, R, 1.0*k) if k > .01 else d.get('PetaloG', (x, R, .002))
    else:
        c = fijo('ach', t, 3.21, na); w = t - 3.20; z = (t - 3.20)/1.5
        if z < 1: d['PetaloG'] = (c + V(.30*math.sin(4*z), .55*math.sin(2.2*z) - .9*z*z, 1.5*(1 - math.exp(-2.5*w))), ry(5*w) @ rx(6*w), 1.0*(1 - suave((z - .8)/.2)))
    return junta(d, humo(t, 3.20, nariz(W, pos, -.06, .04), 4, .5, .35, .45, .5, 31, 0, 'Polvo') if 3.18 < t < 3.9 else {})
def _estira():
    """La reverencia: las manos lejos en el suelo, la cola bien arriba, y un bostezo con la lengua enrollada que termina en un aullidito."""
    T = GE.T_ESTI; M = lambda l, z=.900, y=.085: palma(l, V((1 if l == 'D' else -1)*.250, y, z), (0, -.10, .99), (0, -1, -.05), .02, 'R', polo=(1.0, .25, -.3)); ba = dict(cadera=(0, -.190, -.330), giro=(34, 0, 0), torso=(62, 0, 0), pieD=pie(.150, 0, -.020, 0, 20), pieI=pie(-.150, 0, -.060, 0, -20), cola=(44, 0, 0), tela=(.4, 82)); a = LI(**ba, cabeza=(-20, 0, 0), manoD=M('D', .800), manoI=M('I', .800), parpadoD=.4, parpadoI=.4, **orejas((20, 4, 0))); b = LI(**{**ba, 'torso': (68, 0, 0), 'cadera': (0, -.170, -.360)}, cabeza=(-36, 0, 0), manoD=M('D'), manoI=M('I'), **CIERRA, boca=30, lengua=(.9, 1.0), sonrie=(.2, .2), **orejas((-10, 10, 0)), colea=.5, respira=2.0); u = LI(cadera=(0, .010, 0), giro=(-3, 0, 0), torso=(-8, 0, 0), cabeza=(-10, 0, 6), **AMBAS((.700*KB, 1.100, .060), (.6, -.4, .5), (0, -1, 0), .05, 'T'), feliz=1.0, sonrie=(1, 1), boca=3, colea=.8)
    def suma(p, t): k = tramo(t, .98, 1.72, .10, .12); w = math.sin(TAU*t*12); mas(p, torso=(.7*k*w, 0, 0), cabeza=(0, 0, 1.0*k*w), cadera=(0, .004*k*w, 0))
    return gesto([(.62, a), (.98, b), (1.74, b), (2.02, a), (2.46, u), (2.76, u)], T, suma=suma, entra=.26, sale=.30)

# ------------------------------------------------------------------------------ sentarse y dormir
def SEN(**k): return LI(**{**dict(cadera=(0, -.545, -.060), giro=(-2, 0, 0), torso=(7, 0, 0), cabeza=(-2, 0, 0), pieD=pie(.170, .040, .430, 0, 30, -54), pieI=pie(-.170, .040, .430, 0, -30, -54), **AMBAS((.105, .420, .390), (-.20, -.35, .90), (-.3, -.9, -.2), .30, 'R', polo=(1.0, -.2, -.6)), colaF=(0, 0, .75, 0), cola=(0, 0, 0), tela=(.2, 88), sonrie=(.6, .6)), **k})
T_SEN, T_SENL, T_PAR_ = 1.10, 5.0, .95
def _sienta(): return claves([(0, P1()), (.16, BAJ(0)), (.175, BAJ(1)), (.38, LI(cadera=(0, -.300, -.060), giro=(14, 0, 0), torso=(20, 0, 0), cabeza=(2, 0, 0), manoD=palma('D', V(.460, .640, .300), (.3, -.6, .7), (0, -1, 0), .05, 'T'), manoI=palma('I', V(-.460, .640, .300), (-.3, -.6, .7), (0, -1, 0), .05, 'T'), pieD=pie(.120, 0, .160, 0, 26), pieI=pie(-.120, 0, .100, 0, -26), **orejas((0, 20, 0)))), (.64, SEN(cadera=(0, -.555, -.070), torso=(12, 0, 0), cabeza=(4, 0, 0), parpadoD=.8, parpadoI=.8, **orejas((0, 40, 0)))), (.84, SEN(cadera=(0, -.535, -.060), torso=(4, 0, 0), sonrie=(1, 1), colea=.4)), (T_SEN, p_sentado(0.0))])
def p_sentado(t):
    """Sentado con las patas para adelante. Olfatea el aire, oye algo: se le levanta una oreja, después la otra. Ladea la cabeza. La cola barre el suelo."""
    T = T_SENL; b = aire(t, T/2); s = seno(t, T); gi = curva([(0, 0), (.6, -20), (1.7, -22), (2.3, 18), (2.9, 18), (3.4, 0), (5.0, 0)], t); la = 18*tramo(t, 3.40, 4.40, .16, .24); p = SEN(ritmo=2.6); par = parpadeo(t, 1.0, 2.0, 4.6); mas(p, torso=(-2.4*b, gi*.10, .8*s), cabeza=(-1.0*b, gi, 1.5*s + la), respira=1.3*b, mirada=(gi*.25, 0), parpadoD=.85*par, parpadoI=.85*par, cejaD=.12*(la > 6), sonrie=(.2*b, .2*b), cola=(0, 5*s, 0), colea=.55*tramo(t, 3.2, 4.7, .3, .3), orejaI=(0, 34*tramo(t, .70, 1.50, .10, .2), 0), orejaD=(0, 34*tramo(t, 2.10, 2.90, .10, .2), 0), veleta=gi*1.5); olfa(p, t, .85, 1.45, 3, 5.0); return p
T_DUE, T_DOR, T_DES = 2.20, 4.0, .90
def DOR(**k): return SEN(**{**dict(cadera=(0, -.550, -.060), giro=(4, 0, 0), torso=(20, 0, 5), cabeza=(28, -5, 12), **CIERRA, sonrie=(.6, .6), boca=1, **orejas((66, -32, -18))), **k})
def _duerme():
    """Se le cierran los ojos, cabecea, se despierta solo… y se acomoda las orejas sobre los ojos, como antifaz."""
    a = SEN(cabeza=(12, -4, 6), parpadoD=.72, parpadoI=.78, torso=(12, 0, 0)); o = SEN(cabeza=(8, 0, 0), torso=(8, 0, 0), parpadoD=.6, parpadoI=.6, **orejas((52, -20, -10)), **AMBAS((.170, 1.240, .560), (-.25, .92, .1), (.1, .1, -1), .4, 'R', polo=(1.0, -.8, .0)))
    return claves([(0, p_sentado(0.0)), (.45, a), (.80, SEN(cabeza=(30, -5, 10), parpadoD=.96, parpadoI=.96, torso=(18, 0, 3))), (.96, SEN(cabeza=(2, 4, 2), parpadoD=.10, parpadoI=.10, cejaD=.24, cejaI=.24, **orejas((-4, 30, 0)))), (1.22, a), (1.52, o), (1.68, con(o, **TAPA)), (T_DUE, p_dormido(0.0))])
def p_dormido(t):
    """Duerme con las orejas de antifaz. En sueños persigue algo: los pies le pedalean, la nariz le trabaja y se le escapa un ladrido chiquito."""
    T = T_DOR; b = aire(t, T/2, .45); p = DOR(); k = tramo(t, 2.35, 3.45, .15, .20); w = math.sin(TAU*t*4.5); mas(p, torso=(-4.5*b, 0, 0), cabeza=(-3.0*b - 1.5*k*max(0, w), 0, 1.5*b), respira=2.4*b, boca=4*b + 4*k*max(0, math.sin(TAU*t*3)), nariz=-2.5*k*max(0, w), cola=(0, 0, 12*k*math.sin(TAU*t*3)), orejaD=(3*k*w, 0, 0), orejaI=(-3*k*w, 0, 0)); p['pieD'][5] += 14*k*w; p['pieI'][5] -= 14*k*w; p['pieD'][2] += .020*k*w; p['pieI'][2] -= .020*k*w; return p
def fx_dormido(t, W, pos): return {f'Zeta{i}': (en_cab(W, pos, .40, .42, .30) + V(.30*u + .07*math.sin(TAU*u), .85*u, .08), rz(-.35*math.sin(TAU*u)), nace(u, .2, .4)*(1.1 + 1.4*u)) for i in range(3) for u in ((t/T_DOR*2 + i/3) % 1.0,)}
def _despierta():
    """Un ruido: las orejas saltan para arriba, ladra una vez por si acaso y mira para los dos lados."""
    z = SEN(cadera=(0, -.500, -.040), torso=(-2, 0, 0), cabeza=(-12, 8, 0), parpadoD=-.12, parpadoI=-.12, cejaD=.3, cejaI=.3, eriza=1.0, pupila=.35, boca=22, **orejas((-6, 112, 0))); return claves([(0, p_dormido(0.0)), (.13, z), (.22, con(z, cabeza=(-6, 8, 0), boca=3)), (.40, con(z, cadera=(0, -.535, -.050), cabeza=(-4, -14, 0), boca=3, eriza=.5, **orejas((-2, 60, 0)))), (.64, SEN(cabeza=(-4, 4, 0), sonrie=(.9, .6), colea=.4, **orejas((0, 10, 0)))), (T_DES, p_sentado(0.0))])
def _para(): return claves([(0, p_sentado(0.0)), (.18, SEN(torso=(20, 0, 0), cabeza=(2, 0, 0))), (.40, LI(cadera=(0, -.280, -.020), giro=(14, 0, 0), torso=(20, 0, 0), cabeza=(0, 0, 0), manoD=palma('D', V(.520, .720, .260), (.3, -.5, .8), (0, -1, 0), .05, 'T'), manoI=palma('I', V(-.620, .620, .260), (-.3, -.5, .8), (0, -1, 0), .3, 'T'), pieD=pie(.120, 0, .160, 0, 26), pieI=pie(-.120, 0, .080, 0, -26), **orejas((0, 16, 0)))), (.58, BAJ(1)), (.60, BAJ(0)), (.78, con(P0(), cadera=(0, .010, 0), torso=(-4, 0, -3), colea=.4)), (T_PAR_, P1())])

def clips():
    II = ('I', 'I')
    return [('Saludo', T_SAL_, _saludo(), None, 30, II), ('Risa', GE.T_RIS, _risa(), fx_risa, 30, II), ('Enojo', GE.T_ENO, _enojo(), fx_enojo, 30, II), ('Tristeza', GE.T_TRI, _tristeza(), fx_tristeza, 30, II), ('Sorpresa', GE.T_SOR, _sorpresa(), fx_sorpresa, 60, II), ('Carino', T_CAR, _carino(), fx_carino, 30, II), ('Orgullo', T_ORG, _orgullo(), fx_orgullo, 30, II), ('Baile_loop', T_BAI, p_baile, fx_baile, 30, '-'), ('Planta', T_PLA, _planta(), None, 60, ('I', '-')), ('Recoge', T_REC, _recoge(), None, 60, ('-', 'I')),
            ('Se_rasca', T_RAS, _rasca(), fx_rasca, 30, II), ('Se_sacude', T_SAC, _sacude(), fx_sacude, 60, II), ('Rastrea', T_RST, _rastrea(), fx_rastrea, 30, II), ('Petalo', T_PET, _petalo(), fx_petalo, 30, II) if ELLA else ('Galleta', T_GAL, _galleta(), fx_galleta, 30, II), ('Se_estira', GE.T_ESTI, _estira(), None, 30, II), ('Se_sienta', T_SEN, _sienta(), None, 30, ('I', '-')), ('Sentado_loop', T_SENL, p_sentado, None, 30, '-'), ('Se_para', T_PAR_, _para(), None, 30, ('-', 'I')), ('Se_duerme', T_DUE, _duerme(), None, 30, '-'), ('Dormido_loop', T_DOR, p_dormido, fx_dormido, 30, '-'), ('Despierta', T_DES, _despierta(), None, 30, '-')]
