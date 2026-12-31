"""El Labrador brujo, él y ella, cuando no pelea: las emociones y lo que hace si lo dejan solo.

Cuando necesita las dos manos, el báculo queda parado solo a su lado, alumbrando. Los nombres y los segundos de las emociones son los de los gatos, para que el juego las dispare igual.
Lo suyo es de perro: se rasca hasta que le tiembla la pata, se sacude entero como si saliera del agua, y se estira con la cola para arriba. A él se le va la nariz al suelo y desentierra un hueso;
a ella se le posa en el dedo una polilla luna. Se sienta con las patas para adelante, y dormido corre en sueños.
"""
from labrador_pelea import *
import labrador_clips as K, labrador_pelea as A
import esfinge_gestos as GE
from esfinge_gestos import corazones, cintura
_Q, _a = V(*PLANTADO['Q']), uni(V(*PLANTADO['eje'])); MISMO = (*(_Q + _a*TA), *_a, 0, 0, 1)                             # donde queda el báculo si la mano se abre
def FLO(x=-.840, y=TA, z=.260, eje=(-.05, 1, .02), k=1): return (k, x, y, z, *eje, 0, 0, 1)
def P1(**k): return con(P0(), **{**dict(basL=(0, *MISMO)), **k})
def LI(**k): return con(P0(), **{**dict(manoI=SUELTA, basL=FLO(), dosm=(0, .15, 0, 0, 1)), **k})                         # las dos manos libres, el báculo parado al lado
def gesto(K_, T, suma=None, entra=.26, sale=.30, **k):
    """Abre la mano, el báculo se queda parado, hace lo suyo y lo vuelve a tomar."""
    b = lambda **q: con(P0(), **{**dict(basL=(1, *MISMO)), **q}); return claves([(0, P1()), (entra*.35, b()), (entra, LI())] + K_ + [(T - sale, LI()), (T - sale*.35, b()), (T, P1())], suma=suma, **k)
for n_, v_ in dict(LI=LI, P1=P1, FLO=FLO, gesto=gesto).items(): setattr(GE, n_, v_)
def nariz(W, pos, dz=0.0): return en_cab(W, pos, 0, -.020, .560 + dz)
def rapido(p, t, t0, t1, hz, **a):
    """Un temblor parejo entre t0 y t1. a: parámetro = amplitudes."""
    k = tramo(t, t0, t1, .06, .10); w = math.sin(TAU*(t - t0)*hz); mas(p, **{n: tuple(x*k*w for x in v) if isinstance(v, tuple) else v*k*w for n, v in a.items()}); return k, w

# ------------------------------------------------------------------------------ emociones
T_SAL_ = 1.90
def _saludo():
    """Levanta la pata, muy serio. La cola saluda por su cuenta y termina saludando todo él."""
    a = con(P0(), cadera=el((-.028, -.070, 0), (.038, -.070, 0)), giro=(5, 0, 0), torso=(11, 0, 0), cabeza=(8, 0, el(-4, 4)), manoD=D_((.420, 1.060, .460), (-.1, .7, .7), ci=.3), cenoD=6, cenoI=6, sonrie=(.2, .2)); s = con(P0(), giro=el((0, 4, 2), (0, 2, -3)), torso=el((-3, -4, -6), (-3, -2, 5)), cabeza=el((-6, 0, -11), (-5, 0, 12)), manoD=D_((.640, 1.540, .330), (.05, 1, .08), (0, 0, 1), .10, 'T', polo=(1.0, -.7, -.3)), sonrie=(1, 1), boca=9, lengua=(.5, .3), cejaD=.18, cejaI=.18, colaF=(.6, 0, 0, 0), colea=1.0, alita=(26, 16), antena=(6, -6), alas=(.25, 0, 0))
    def suma(p, t):
        k = tramo(t, .46, 1.60, .12, .16); w = math.sin(TAU*(t - .46)*2.5)*k; q = p['manoD']; R = rz(-math.radians(22*w)); q[3:6], q[6:9] = R @ q[3:6], R @ q[6:9]; q[0] += .055*w; mas(p, giro=(0, 7*w, 3.5*w), torso=(0, -9*w, -4*w), cadera=(.018*w, 0, 0)); p['alita'][1] += 9*w; p['llama'][0] += .3*k
    return claves([(0, P0()), (.22, a), (.40, a), (.60, s), (1.56, s), (T_SAL_, P0())], suma=suma)
def _risa():
    """La risa de brujo: ja, ja, JA, cada una más arriba, la mano en garra y la capa abierta. A la última se le escapa un ladrido y se tapa la boca."""
    R_ = lambda u, bo, **k: con(P0(), **{**dict(cadera=(0, -.060 + .05*u, 0), giro=(-1 - 2*u, 0, 0), torso=(2 - 15*u, 0, -2), cabeza=(2 - 17*u, 0, 3), boca=bo, sonrie=(1, 1), grune=(.5, .5), cenoD=11, cenoI=11, parpadoD=.55 + .3*u, parpadoI=.55 + .3*u, manoD=D_((.440 + .14*u, 1.180 + .46*u, .560 - .22*u), (.05, .85, .50), (-.1, .30, .95), .50, 'R', polo=(1.0, -.5, -.3), pu=.4), alas=(.35 + .65*u, -10 + 40*u, 0), alita=(18 + 14*u, 30*u), llama=1.3 + 1.2*u, colaF=(.5*u, 0, 0, 0)), **k})
    up = con(P0(), raiz=(0, .050, 0), cadera=(0, .010, 0), torso=(8, 0, 0), cabeza=(-4, 0, 0), boca=24, parpadoD=-.10, parpadoI=-.10, cejaD=.3, cejaI=.3, pieD=pie(.050, .050, .030, 0, 12, 16), pieI=pie(-.050, .040, -.030, 0, -12, 20), manoD=D_((.560, 1.340, .420), (.2, .8, .5), ci=.2), orejaD=(-14, 20, 0), orejaI=(-14, 20, 0), alas=(.6, 20, 0), alita=(30, 24), pupila=.2); ta = con(P0(), cadera=(0, -.090, 0), torso=(5, 0, 2), cabeza=(8, 14, 6), manoD=palma('D', V(.060, 1.560, .650), (-.80, .58, .10), (0, .1, -1), .10, 'C', polo=(1.0, -.7, -.1)), parpadoD=0, parpadoI=0, cejaD=.22, cejaI=.22, mirada=(12, -2), sonrie=(.4, .4), rubor=.9, colea=.7, orejaD=(8, 12, 0), orejaI=(8, 12, 0), alita=(4, -10))
    def suma(p, t):
        for t0, t1, a in ((.14, .42, .6), (.50, .80, .8), (.88, 1.36, 1.0)): k = tramo(t, t0, t1, .05, .08); w = math.sin(TAU*(t - t0)*6.4); mas(p, boca=8*a*k*w, torso=(1.8*a*k*w, 0, 0), cabeza=(2.4*a*k*math.sin(TAU*(t - t0)*6.4 - .7), 0, 0), cadera=(0, .012*a*k*w, 0), respira=.8*k*w); p['alas'][1] += 5*a*k*w
    return claves([(0, P0()), (.16, R_(.15, 8)), (.40, R_(.20, 10)), (.54, R_(.55, 14)), (.78, R_(.60, 16)), (.94, R_(1, 22)), (1.34, R_(1.05, 24)), (1.46, up), (1.54, up), (1.72, ta), (2.12, ta), (GE.T_RIS, P0())], suma=suma)
def fx_risa(t, W, pos): u = (t - 1.45)/.45; return junta(fuegos(t, .88, V(0, .1, 0), 8, 0, .85, 1.5, .8, 1.0), {'Admira': (en_cab(W, pos, .02, .78, .05), rz(-.10), nace(u, .15, .3)*1.2)} if 0 < u < 1 else {})
def _enojo():
    """Primero el gruñido, bajito y agachado, con todo el pelo parado. Después dos ladridos que lo mueven entero, y el báculo que golpea."""
    b0 = dict(cenoD=17, cenoI=17, parpadoD=.30, parpadoI=.30, parpB=(.4, .4), grune=(1, 1), sonrie=(-.3, -.3), pupila=.3, orejaD=(-14, 20, -10), orejaI=(-14, 20, -10), eriza=1.0, llama=1.8, antena=(-6, 26)); PU = lambda y=0.0, z=.300: puño('D', alc('D', (.560, 1.020 + y, z)), (-.4, -.75, .3), (-.5, .2, .8), 'T', polo=(1.0, .0, -.7))
    a = con(P0(), cadera=(0, -.170, -.020), giro=(10, 0, 0), torso=(20, 0, 0), cabeza=(-6, 0, 0), boca=5, manoD=PU(), alas=(.5, -30, 0), alita=(26, -10), **b0, **plantado(0, .02, 0)); la = lambda y, bo: con(a, raiz=(0, .02 + y, .05), cadera=(0, -.090, .030), giro=(4, 0, 0), torso=(8, 0, 0), cabeza=(-14, 0, 0), boca=bo, manoD=PU(.05, .220), alas=(.9, 26, 0), alita=(32, 26), orejaD=(10, 0, 0), orejaI=(10, 0, 0), llama=2.6, **plantado(0, .03, .120)); f = con(a, cadera=(0, -.190, 0), torso=(22, 0, 0), boca=6, **plantado(0, .02, 0)); so = con(P0(), cadera=(0, -.050, 0), torso=(3, 0, 0), cabeza=(4, el(16, -16), 0), cenoD=9, cenoI=9, sonrie=(-.4, -.4), parpadoD=.5, parpadoI=.5, manoD=PU(-.05, .16), respira=1.6, eriza=.3, nariz=-3)
    def suma(p, t): k = tramo(t, .18, 1.02, .12, .10); mas(p, cabeza=(.9*k*math.sin(TAU*t*21), .5*k*math.sin(TAU*t*17), 0), boca=1.6*k*math.sin(TAU*t*19), respira=.5*k); q = tramo(t, .18, 1.70, .12, .2); p['cola'][1] += 9*math.sin(TAU*t*1.5)*q
    return claves([(0, P0()), (.24, a), (.96, con(a, cadera=(0, -.200, -.030))), (1.05, la(.07, 28)), (1.16, f), (1.28, con(f, cadera=(0, -.205, 0))), (1.36, la(.09, 32)), (1.47, f), (1.66, f), (1.88, so), (GE.T_ENO, P0())], suma=suma)
def fx_enojo(t, W, pos):
    c = V(PLANTADO['Q'][0], .05, .36); d = junta(polvo(t, 1.12, c, 4, .65, .38, base=0, abre=.5), polvo(t, 1.43, c, 4, .65, .38, base=4, abre=.5)); u = (t - .24)/1.44
    if 0 < u < 1: d['Vena'] = (en_cab(W, pos, .30, .50, .12), ry(.25), nace(u, .10, .10)*(1.45 + .26*math.sin(TAU*t*3.2)))
    return junta(d, fuegos(t, 1.36, V(0, .2, .2), 6, 0, .7, .9, .6, 1.0))
def _tristeza():
    """Las orejas al suelo y la cola escondida. Le sale un aullido chiquito, de los que parten el alma, y la luna del báculo se le apaga."""
    a = con(P0(), cadera=(0, -.110, -.030), giro=(6, 0, 0), torso=(17, 0, 0), cabeza=(20, 0, 5), parpadoD=.30, parpadoI=.30, cenoD=-17, cenoI=-17, cejaD=.16, cejaI=.16, pupila=1.15, sonrie=(-1, -1), orejaD=(16, -4, 0), orejaI=(16, -4, 0), manoD=mano(alc('D', (.535, .800, .170)), (-.2, .1, .97), (.05, -.98, .1), .3, 'T', polo=(1.0, -.2, -.7)), colaF=(0, 1, 0, 0), llama=.6, alita=(-4, -28), antena=(22, 6), alas=(0, 0, 0), abraza=.45, **plantado(-.030, .060, 0)); h = con(a, cadera=(0, -.090, -.020), torso=(4, 0, 0), cabeza=(-24, 0, 5), parpadoD=1, parpadoI=1, boca=11, respira=1.2, orejaD=(-8, -4, 0), orejaI=(-8, -4, 0), llama=.4); c = con(a, cabeza=(26, -4, -5), torso=(21, 0, 0), parpadoD=.85, parpadoI=.85, llama=.3)
    def suma(p, t): k = tramo(t, 1.36, 2.12, .10, .16); w = math.sin(TAU*t*5.2); mas(p, boca=1.4*k*w, cabeza=(1.0*k*w, 0, 0)); q = tramo(t, 2.30, 3.0, .1, .1); mas(p, nariz=-4*q*campana(t, 2.55, .10), torso=(-3*campana(t, 2.55, .12), 0, 0)); p['cubo'][:] = (0, 1)
    return claves([(0, P0()), (.42, a), (1.05, a), (1.40, h), (2.08, h), (2.42, c), (2.95, c), (GE.T_TRI, P0())], suma=suma)
def fx_tristeza(t, W, pos): return {n: v for n, v in GE.fx_tristeza(t, W, pos).items() if not n.startswith('Polvo')}
def _sorpresa():
    f = GE._sorpresa()
    def g(t): p = f(t); p['cubo'][:] = (0, 1); k = tramo(t, .02, 1.0, .08, .22); p['alas'][:] = (k, 38 - 26*suave((t - .14)/.2), 0); p['alita'][:] = (32*k, 30*k); p['gira'][0] = 0; p['llama'][0] = 1 + .9*k; p['pupila'][0] = max(.002, p['pupila'][0]); p['orejaD'][:] = p['orejaI'][:] = (-16*k, 30*k, 0); p['antena'][:] = (16*k, -16*k); return p
    return g
def fx_sorpresa(t, W, pos): return junta(GE.fx_sorpresa(t, W, pos), lanzados(t, .08, V(0, 1.4, 0), 'Huesito', 5, 0, (.7, 1.3), (1.8, 2.8), .9, 1.0))
T_CAR = GE.T_CAR
def _cacho(t):
    """Por dónde anda el cachorro fantasma: sale por la derecha, da la vuelta por atrás y se le mete en el hueco del brazo."""
    G_ = ((.30, (-.70, 1.10, .60)), (.62, (-.20, 1.50, .95)), (.92, (.50, 1.62, .70)), (1.16, (.62, 1.76, .10)), (1.42, (.50, 1.60, .50)), (2.70, (.50, 1.60, .50)), (3.05, (.30, 1.95, .75)), (3.4, (-.40, 2.30, .50))); return curva([(a, V(*b)) for a, b in G_], min(3.4, max(.3, t)))
def _carino():
    """De la luna del báculo sale el cachorro de la manada, le da una vuelta y se le acurruca en el cuello. Le hace cariño, con los ojos cerrados, y la cola no para."""
    a = LI(torso=(-3, 6, 0), cabeza=(-6, 14, 6), sonrie=(1, 1), boca=7, cejaD=.2, cejaI=.2, manoD=palma('D', alc('D', (.700, 1.240, .420)), (.45, .45, .75), (-.3, .8, .4), .10, 'R', polo=(1.0, -.5, -.4)), colaF=(.7, 0, 0, 0), colea=.8, alas=(.3, 0, 0), alita=(24, 14)); b = LI(cadera=(0, -.080, 0), giro=(2, 4, 0), torso=(4, 0, -4), cabeza=(6, 6, -17), manoD=palma('D', V(.600*KB, 1.500, .520), (-.62, .55, -.10), (-.55, -.2, -.75), .22, 'C', polo=(1.0, -.7, -.2)), manoI=palma('I', V(.060, 1.150, .500), (.85, .48, -.05), (0, .1, -1), .15, 'T', polo=(1.0, -.6, .1)), feliz=1.0, sonrie=(1, 1), rubor=1.0, colaF=(.7, 0, 0, 0), colea=1.0, orejaD=(4, 10, 0), orejaI=(4, 0, 0), alita=(10, 4)); fin = LI(cabeza=(-8, 4, 5), sonrie=(1, 1), rubor=.6, boca=5, colea=.6, manoD=D_((.560, 1.500, .420), (.1, .9, .3), ci=.1))
    def suma(p, t): k = tramo(t, 1.50, 2.70, .15, .15); s = math.sin(TAU*(t - 1.5)*1.7); mas(p, manoD=mm(.010*k*s, .040*k*s, 0), cabeza=(0, 0, -2.5*k*s), torso=(0, 2*k*s, 0), respira=.7*k*math.sin(TAU*t*1.4)); q = tramo(t, .45, 1.30, .15, .15); x = _cacho(t); mas(p, cabeza=(0, 14*q*x[0], 0), mirada=(10*q*x[0], 0))
    return gesto([(.50, a), (1.10, a), (1.44, b), (2.74, b), (3.02, fin)], T_CAR, suma=suma)
def fx_carino(t, W, pos):
    x = _cacho(t); lu = pos['LuzB'] if 'LuzB' in pos else pos['Cubo']; x = mz(lu, x, suave((t - .20)/.30)); x = mz(x, lu, suave((t - 3.02)/.28)); k = suave((t - .18)/.18)*(1 - suave((t - 3.20)/.12)); d = {}; ac_ = suave((t - 1.30)/.20)*(1 - suave((t - 2.72)/.2))
    if k > .01:
        v = _cacho(t + .03) - _cacho(t - .03); y = .55*max(-1.4, min(1.4, math.atan2(v[0], abs(v[2]) + 1e-6))) if np.linalg.norm(v) > .004 else 0.0; w = math.sin(TAU*t*3.2); y = mz(y, -.30 + .10*w, ac_); x = x + V(0, .015*w, 0); R = ry(y) @ rx(-.10 + .12*ac_) @ rz((.22 + .10*w)*ac_); d['Lobito'] = (x, R, 1.18*k); d['LobitoC'] = (x + R @ V(0, -.02, -.09)*1.18*k, R @ ry(.75*math.sin(TAU*t*4.4)), k*1.18); [d.__setitem__('Lobito' + l, (x + R @ V(sg*.092, .112, -.010)*1.18*k, R @ rz(sg*(.18 + .16*w)), 1.18*k)) for l, sg in (('D', 1), ('I', -1))]
    return junta(d, *[corazones(t, t0, en_cab(W, pos, 0, .40, .20) + V(dx, 0, 0), 3, 1.0, .95) for t0, dx in ((1.55, .56), (2.25, -.50))])
T_ORG = GE.T_ORG
def _orgullo():
    """La pose de los retratos: el báculo plantado, la capa abierta de par en par, la luna encendida y el perfil que él cree que es el bueno."""
    a = con(P0(), cadera=el((-.040, -.010, 0), (.050, -.010, 0)), giro=el((-2, 10, 3), (-2, 12, -4)), torso=el((-9, 6, -5), (-8, 6, 6)), cabeza=el((-9, 24, 3), (-8, 24, -4)), pieD=pie(.120, 0, .210, 0, 28), pieI=pie(-.070, 0, -.060, 0, -24), manoD=cintura(), **plantado(-.040, 0, 0, ug=.06), sonrie=(.7, .7), parpadoD=.34, parpadoI=.34, cenoD=5, cenoI=5, cejaD=.06, cejaI=.06, colaF=(.6, 0, 0, 0), llama=2.0, alas=(1, 26, 0), alita=(32, 24), antena=(8, -6)); b = con(a, cabeza=el((-7, -12, -3), (-6, -12, 4)), sonrie=(1, 1), grune=(.5, 0), boca=2, parpadoD=.20, parpadoI=.95, alas=(1, 38, 0)); a0 = con(a, alas=(.5, -30, 10), alita=(8, -6))
    def suma(p, t): k = tramo(t, .35, 2.45, .35, .30); p['viento'][0] += .8*k; mas(p, respira=1.5*k, cola=(0, 8*k*math.sin(TAU*t*.7), 10*k*math.sin(TAU*t*.7 + 1))); p['gira'][0] += 1*ps(t, .4, 2.4); q = tramo(t, .8, 2.3, .2, .2); p['alas'][1] += 6*q*math.sin(TAU*t*1.1); p['alita'][1] += 6*q*math.sin(TAU*t*1.1 + .5); c = tramo(t, 1.75, 2.45, .15, .2); p['colea'][0] += .7*c
    return claves([(0, P0()), (.26, a0), (.72, a), (1.35, a), (1.60, b), (2.35, b), (T_ORG, P0())], suma=suma)
def fx_orgullo(t, W, pos): u = (t - 1.62)/.62; d = {'Destello0': (en_cab(W, pos, -.075, -.135, .520), rz(1.6*u), 1.25*nace(u, .30, .55))} if 0 < u < 1 else {}; return junta(d, fuegos(t, .60, V(0, .1, -.2), 8, 0, .9, 1.7, 1.2, 1.1))
T_BAI, T_PLA, T_REC = GE.T_BAI, GE.T_PLA, GE.T_REC
def p_baile(t):
    """Cuatro tiempos con las patas delanteras colgando, como un perro parado en dos patas: la cola lleva el compás y todo lo demás la sigue."""
    T = T_BAI; f = t/T*4; b = abs(math.sin(math.pi*f)); g = TAU*t/T; w = math.sin(g); w2 = math.sin(2*g); al = .5 - .5*math.cos(2*g)
    Br = lambda l, u: palma(l, alc(l, ((1 if l == 'D' else -1)*(.300 + .06*math.cos(u)), 1.240 + .11*math.sin(u), .600)), ((1 if l == 'D' else -1)*.15, -.35 + .35*math.sin(u), .90), (0, -.95, -.30), .30, 'R', polo=(1.0, -.35, -.5))
    p = LI(cadera=(.075*w, -.100 + .060*b, 0), giro=(2, 14*w, 8*w), torso=(1, -17*w, -13*w), cabeza=(-6 + 7*(1 - b), 9*w, -10*w), feliz=float(.25 < t/T < .75), parpadoD=.06, parpadoI=.06, sonrie=(1, 1), boca=8 + 7*b, lengua=(.7, .3 + .4*b), manoD=Br('D', 2*g), manoI=Br('I', 2*g + math.pi), pieD=pie(.120, 0, .050, 26*max(0, -w), 26), pieI=pie(-.120, 0, -.010, 26*max(0, w), -26), colaF=(.75, 0, 0, 0), cola=(4, 34*w2, 30*math.sin(2*g - .9)), orejaD=(-12*b, 14*b, 0), orejaI=(-12*b, 14*b, 0), llama=1.1 + .8*b, alas=(.20 + .45*al, -14 + 34*al, 0), alita=(10 + 20*al, 20*w2), antena=(6*w2, 10*b)); return p
fx_baile = GE.fx_baile
def _planta(): b = dict(basL=(1, *MISMO)); return claves([(0, P1()), (.10, con(P0(), **b)), (.26, LI(cadera=(0, -.075, 0), torso=(5, 0, 0))), (T_PLA, p_baile(0.0))])
def _recoge(): return claves([(0, p_baile(0.0)), (.16, LI(cadera=(0, -.075, 0), torso=(4, 0, 0))), (.33, con(P0(), basL=(1, *MISMO))), (T_REC, P1())])

# ------------------------------------------------------------------------------ cuando lo dejan solo
T_RAS = 3.80
def _rasca():
    """Se rasca detrás de la oreja. Cada vez más rico: se le cierran los ojos, se le va la lengua y la pata empieza a golpear el suelo sola. Saca los dedos, encuentra una pulga y la sopla."""
    r = con(P0(), **plantado(-.060, .020, 0), cadera=(.030, -.060, 0), giro=(2, 6, 2), torso=(5, 8, -9), cabeza=(6, 12, -19), manoD=palma('D', V(.430*KB, 1.640, .150), (-.72, .60, -.30), (-.6, -.5, -.5), .55, 'C', polo=(1.0, -.3, -.2)), parpadoD=.75, parpadoI=.50, sonrie=(.8, .8), boca=2, orejaD=(0, 26, 0), colaF=(.4, 0, 0, 0)); r2 = con(r, cabeza=(4, 14, -23), parpadoD=1, parpadoI=1, feliz=1.0, boca=8, lengua=(.9, .5), sonrie=(1, 1), colea=.6); m_ = con(P0(), **plantado(-.040, .020, 0), torso=(5, 4, 0), cabeza=(12, 9, 5), manoD=palma('D', V(.250, 1.360, .660), (-.40, .80, .30), (-.3, .3, -.9), .55, 'C', polo=(1.0, -.7, .0), pulgar=.9), parpadoD=.05, parpadoI=.05, cejaD=.24, cejaI=.18, pupila=.4, sonrie=(-.1, -.1)); so = con(m_, cabeza=(15, 9, 3), boca=6, sonrie=(-.7, -.7), manoD=palma('D', V(.250, 1.390, .660), (-.30, .75, .55), (-.2, .75, -.6), .05, 'C', polo=(1.0, -.7, .0)), parpadoD=.6, parpadoI=.6, respira=-.8)
    def suma(p, t):
        k = tramo(t, .36, 1.95, .10, .10); w = math.sin(TAU*(t - .36)*7.5); q = tramo(t, .80, 1.95, .5, .08); mas(p, manoD=mm(.012*k*w, .034*k*w, .010*k*w), cabeza=(0, 0, 1.6*k*w), orejaD=(4*k*w, 10*k*w, 0)); z = max(0, math.sin(TAU*(t - .80)*7.5))*q; p['pieI'][1] += .060*z; p['pieI'][3] += 10*z; mas(p, cadera=(0, .008*q*w, 0)); s = tramo(t, 3.02, 3.36, .05, .05); mas(p, mirada=(6*s, -8*s), cabeza=(-6*s, 6*s, 0))
    return claves([(0, P0()), (.36, r), (.90, r), (1.30, r2), (1.96, r2), (2.26, m_), (2.62, m_), (2.70, con(m_, respira=2.2, boca=0)), (2.86, so), (2.98, so), (3.16, con(P0(), cabeza=(-6, 20, 0), sonrie=(1, .8), cejaD=.16, colea=.5)), (3.42, con(P0(), cabeza=(-3, 10, 0), sonrie=(1, .8), colea=.5)), (T_RAS, P0())], suma=suma)
def fx_rasca(t, W, pos):
    d = {}; q = tramo(t, .85, 1.95, .1, .05)
    if q > .01: d.update(polvo(t, .95, V(pos['PieI'][0], .04, pos['PieI'][2] + .10), 3, .5, .28, base=0, abre=.3)); d.update(polvo(t, 1.45, V(pos['PieI'][0], .04, pos['PieI'][2] + .10), 3, .5, .28, base=3, abre=.3))
    x = palma_c(W, pos, 'D', .04, .13); k = suave((t - 2.10)/.15)
    if t < 2.86 and k > .01: d['Pulguita0'] = (x + V(0, .012*abs(math.sin(TAU*t*3)), 0), ry(.6*math.sin(5*t)), 1.25*k)
    c = fijo('pul', t, 2.86, x); w = t - 2.86
    if 0 <= w < .75: d['Pulguita0'] = (c + V(.75*w, 1.7*w - 3.2*w*w, 1.1*w), rx(12*w) @ ry(9*w), 1.25*(1 - suave((w - .5)/.25))); d.update({f'Pulguita{i}': (c + V(.75*(w - .05*i), 1.7*(w - .05*i) - 3.2*(w - .05*i)**2, 1.1*(w - .05*i)), I3, .35*(1 - w/.75)) for i in (1, 2, 3) if w > .05*i})
    return d
T_SAC = 2.80
def _sacude():
    """Se sacude como si saliera del agua: empieza por la cabeza, baja por el cuerpo y termina en la punta de la cola. Queda despeinado y un poco mareado."""
    a = con(P0(), **plantado(-.090, .050, 0, ug=.05), cadera=(0, -.130, -.010), giro=(6, 0, 0), torso=(14, 0, 0), cabeza=(10, 0, 0), pieD=pie(.170, 0, .100, 0, 28), pieI=pie(-.150, 0, -.060, 0, -28), manoD=D_((.560, .860, .260), (.2, -.4, .9), ci=.2), **CIERRA, sonrie=(-.2, -.2), grune=(.2, .2)); f = con(P0(), **plantado(-.060, .030, 0), cadera=(0, -.050, 0), torso=(3, 0, 0), cabeza=(3, 0, 0), pieD=pie(.120, 0, .060, 0, 24), pieI=pie(-.100, 0, -.040, 0, -24), parpadoD=.30, parpadoI=.10, eriza=1.0, sonrie=(1, .7), boca=6, lengua=(.7, .5), pupila=.5, manoD=D_((.560, .980, .200), (.3, -.2, .9), ci=.2)); g = con(P0(), torso=(-2, 0, 0), cabeza=(-4, 0, 0), manoD=palma('D', V(.300, 1.980, .300), (-.55, .75, -.15), (-.5, -.4, -.6), .20, 'C', polo=(1.0, -.2, -.1)), feliz=1.0, sonrie=(1, 1), colea=.7)
    def suma(p, t):
        hz = 6.5; o = lambda c, d_=.0: tramo(t, c, c + .78, .12, .20)*math.sin(TAU*(t - .30)*hz - d_); h, to, ca, co = o(.30), o(.42, .9), o(.54, 1.7), o(.70, 2.6); mas(p, cabeza=(0, 26*h, 13*h), torso=(0, 17*to, 6*to), giro=(0, 13*ca, 5*ca), cadera=(.016*ca, 0, 0), orejaD=(6*h, 40*h, 0), orejaI=(6*h, -40*h, 0), manoD=mm(.05*to, .03*to, 0), antena=(18*h, 0)); p['cola'][1] += 46*co; p['cola'][2] += 40*co; k = tramo(t, .34, 1.25, .1, .2); p['alas'][0] = max(p['alas'][0], .40*k); p['alas'][1] += 26*to; p['alita'][1] += 24*to; p['eriza'][0] = max(p['eriza'][0], suave((t - .55)/.5)*(1 - suave((t - 1.95)/.4))); p['tela'][:] = (.3, 84) if k > .2 else p['tela']
        q = tramo(t, 1.46, 2.06, .12, .20); u = TAU*(t - 1.46)*1.6; mas(p, cabeza=(4*q*math.cos(u), 0, 8*q*math.sin(u)), mirada=(9*q*math.cos(2*u), 7*q*math.sin(2*u)), torso=(0, 0, -3*q*math.sin(u)))
    return claves([(0, P0()), (.28, a), (1.22, a), (1.46, f), (2.02, f), (2.26, g), (2.48, g), (T_SAC, P0())], suma=suma)
def fx_sacude(t, W, pos): return junta(lanzados(t, .44, V(0, 1.7, .1), 'Huesito', 6, 0, (1.0, 2.0), (1.2, 2.4), .8, .8), lanzados(t, .62, V(0, 1.2, .1), 'Pulguita', 6, 0, (1.2, 2.4), (1.4, 2.8), .8, 1.3), polvo(t, .60, V(0, .9, 0), 5, .8, .55, base=0, abre=.9), {f'Estrella{i}': (en_cab(W, pos, 0, .50, .02) + V(.34*math.cos(TAU*(.8*t + i/3)), .03*math.sin(TAU*(t + i/3)), .34*math.sin(TAU*(.8*t + i/3))), ry(3*t), .9*tramo(t, 1.46, 2.10, .1, .15)) for i in range(3) if 1.46 < t < 2.10})
T_ESC = 5.60
HOY = V(0, .02, .72)                                                                                                    # el hoyo: ahí escarba y de ahí sale
def _escarba():
    """Algo huele. Baja la nariz al suelo, escarba con las dos manos, la tierra vuela por entre las piernas… ¡un hueso! Lo levanta como un trofeo, lo olfatea y se lo guarda en la capa, mirando que nadie lo vea."""
    ol = LI(cadera=(0, -.260, -.060), giro=(16, 0, 0), torso=(34, 0, 0), cabeza=(26, 0, 0), pieD=pie(.150, 0, .080, 0, 24), pieI=pie(-.150, 0, -.060, 0, -24), manoD=palma('D', V(.440, .640, .420), (.1, -.5, .85), (0, -1, 0), .2, 'R'), manoI=palma('I', V(-.440, .640, .420), (-.1, -.5, .85), (0, -1, 0), .2, 'R'), cola=(26, 0, 0), colaF=(.7, 0, 0, 0), colea=.4, parpadoD=.4, parpadoI=.4)
    M = lambda l, y, z: palma(l, V((1 if l == 'D' else -1)*.130, y, z), (0, -.62, .78), (0, -.75, -.60), .45, 'R', polo=(1.0, .15, -.5), pulgar=.4); b0 = dict(cadera=(0, -.440, -.080), giro=(20, 0, 0), cabeza=(-4, 0, 0), pieD=pie(.210, 0, .100, 0, 30), pieI=pie(-.210, 0, -.060, 12, -30), cola=(30, 0, 0), colaF=(.8, 0, 0, 0), colea=.9, sonrie=(.8, .8), boca=5, lengua=(.7, .3), parpadoD=.2, parpadoI=.2, orejaD=(8, 0, 0), orejaI=(8, 0, 0)); e1 = LI(**b0, torso=(38, 7, 0), manoD=M('D', .250, .760), manoI=M('I', .170, .330)); e2 = LI(**b0, torso=(38, -7, 0), manoD=M('D', .170, .330), manoI=M('I', .250, .760))
    H = lambda x, y, z, ci=.75, **k: LI(**{**dict(manoD=palma('D', V(x, y, z), (-.30, .45, .80), (-.85, -.2, .3), ci, 'R', polo=(1.0, -.4, -.4), pulgar=.8), manoI=palma('I', V(-x, y, z), (.30, .45, .80), (.85, -.2, .3), ci, 'R', polo=(1.0, -.4, -.4), pulgar=.8)), **k}); sa = H(.250, .300, .700, cadera=(0, -.420, -.060), giro=(18, 0, 0), torso=(36, 0, 0), cabeza=(2, 0, 0), pieD=pie(.210, 0, .100, 0, 30), pieI=pie(-.210, 0, -.060, 12, -30), parpadoD=-.12, parpadoI=-.12, cejaD=.3, cejaI=.3, boca=12, cola=(30, 0, 0), colaF=(.8, 0, 0, 0))
    up = LI(manoD=puño('D', alc('D', (.690, 1.900, .260)), (.45, .88, .05), (-.2, .1, .95), 'T', polo=(1.0, -.1, -.3)), manoI=puño('I', alc('I', (-.560, 1.240, .440)), (.7, .3, .2), (-.1, .6, .75), 'T', polo=(1.0, -.5, -.3)), raiz=(0, .070, 0), cadera=(0, .020, 0), giro=(-4, 0, 0), torso=(-9, 0, 0), cabeza=(-18, 0, 0), pieD=pie(.100, .070, .060, 0, 24, 18), pieI=pie(-.100, .050, -.030, 0, -24, 22), feliz=1.0, sonrie=(1, 1), boca=16, colaF=(1, 0, 0, 0), colea=1.0, alas=(.8, 26, 0), alita=(30, 24)); hu = H(.230, 1.400, .760, cadera=(0, -.060, 0), torso=(5, 0, 0), cabeza=(8, 0, 6), parpadoD=.6, parpadoI=.6, sonrie=(1, 1), colaF=(.8, 0, 0, 0), colea=.8); mi = lambda y: H(.200, 1.020, .420, cadera=(0, -.110, 0), giro=(4, 0, 0), torso=(12, 0, 0), cabeza=(-2, y, 0), parpadoD=.42, parpadoI=.42, cenoD=6, cenoI=6, mirada=(y*.25, 0), sonrie=(.6, .6), orejaD=(-6, 8, 0), orejaI=(-6, 8, 0), abraza=.75, colaF=(.4, 0, 0, 0), colea=.5)
    def suma(p, t): olfa(p, t, .52, 1.14, 4, 6.0); x = tramo(t, .52, 1.14, .1, .1); mas(p, cabeza=(0, 13*x*math.sin(TAU*(t - .52)*1.6), 0)); olfa(p, t, 3.52, 3.92, 4, 6.5); q = tramo(t, 2.72, 3.34, .08, .10); mas(p, giro=(0, 9*q*math.sin(TAU*t*2.5), 0), torso=(0, -11*q*math.sin(TAU*t*2.5), 0))
    K_ = [(.48, ol), (1.14, ol)] + [(1.32 + .13*i, (e1, e2)[i % 2]) for i in range(8)] + [(2.40, sa), (2.52, sa), (2.74, up), (3.32, up), (3.54, hu), (3.94, hu), (4.18, mi(-34)), (4.42, mi(-34)), (4.62, mi(32)), (4.86, mi(32)), (5.06, LI(cabeza=(-4, 0, 0), sonrie=(1, 1), feliz=1.0, colea=.8))]
    return gesto(K_, T_ESC, suma=suma, entra=.24, sale=.28)
def fx_escarba(t, W, pos):
    d = junta(*[lanzados(t, 1.36 + .13*i, HOY + V(.08*(-1)**i, .04, -.10), 'Terron', 2, (2*i) % 6, (2.0, 3.2), (2.4, 3.6), .62, 1.25, math.pi, sem=11 + i) for i in range(7)], polvo(t, 1.40, HOY, 4, .6, .4, base=0, abre=.4), polvo(t, 1.95, HOY, 4, .7, .45, base=4, abre=.45))
    g = suave((t - 1.45)/.6)*(1 - suave((t - 4.9)/.3))
    al = suave((t - 2.54)/.16)*(1 - suave((t - 3.34)/.16)); c = mz((palma_c(W, pos, 'D', .05) + palma_c(W, pos, 'I', .05))*.5, palma_c(W, pos, 'D', .03), al); k = suave((t - 2.24)/.10)*(1 - suave((t - 4.86)/.12)); x = mz(HOY + V(0, .05, 0), c, suave((t - 2.36)/.14))
    if k > .01: d['HuesoG'] = (x, rz(1.05*al + .10*math.sin(TAU*t*2.5)*al) @ rx(.3*(t - 2.2)), 1.30*k)
    u = (t - 2.72)/.55
    if 0 < u < 1: d['Destello0'] = (c + V(.20, .30, .10), rz(1.6*u), 2.0*nace(u, .25, .5))
    return d
T_POL = 5.40
def _vuela(t):
    """Por dónde anda la polilla luna: sale de la luna del báculo, la ronda y baja hasta el dedo."""
    G_ = ((.30, (.55, 1.95, .60)), (.75, (.20, 2.18, .95)), (1.15, (-.45, 1.88, .92)), (1.55, (-.05, 1.62, 1.12)), (1.95, (.44, 1.86, .92)), (2.35, (.46, 1.66, .86))); return curva([(a, V(*b)) for a, b in G_], min(2.35, max(.30, t))) + V(.02*math.sin(TAU*t*3.1), .035*math.sin(TAU*t*4.3), 0)*(1 - suave((t - 2.0)/.35))
def _polilla():
    """Una polilla luna la ronda y se le posa en el dedo. Se miran de cerca. La polilla abre las alas; ella abre las suyas. Otra vez. Después cada una sigue en lo suyo."""
    DE = lambda y=1.440, x=.430, z=.740: palma('D', V(x, y, z), (-.55, .62, .55), (.10, -.65, .75), .40, 'R', polo=(1.0, -.7, -.2), pulgar=.5); q = con(P0(), torso=(0, 0, 0), cabeza=(-4, 0, 0), sonrie=(.8, .8), cejaD=.22, cejaI=.22, boca=3, antena=(10, -8), parpadoD=0, parpadoI=0); o = con(q, manoD=DE(1.370, .450, .770), cabeza=(0, 8, -4), torso=(2, 4, 0)); n = con(P0(), cadera=(.038, -.050, 0), torso=(3, 5, 2), cabeza=(5, 17, -8), manoD=DE(), sonrie=(1, 1), boca=1, parpadoD=.22, parpadoI=.22, rubor=.6, cejaD=.16, cejaI=.16, colaF=(.4, 0, 0, 0), alas=(.10, -30, 0), alita=(0, -30), antena=(4, 4)); ab = con(n, alas=(.95, 12, 0), alita=(30, 12), antena=(16, -10), boca=5, cabeza=(2, 16, -11), feliz=1.0); ad = con(P0(), torso=(-4, 0, -2), cabeza=(-14, -14, 5), manoD=D_((.520, 1.640, .460), (.10, .95, .25), (0, 0, 1), .1), sonrie=(1, 1), boca=5, colea=.8, alas=(.3, 0, 0), alita=(20, 10))
    def suma(p, t): k = tramo(t, .40, 2.20, .15, .15); x = _vuela(t) - V(0, 1.80, 0); ya = math.degrees(math.atan2(x[0], x[2])); al = math.degrees(math.atan2(x[1], x[2])); mas(p, cabeza=(-.60*al*k, .62*ya*k, -.08*ya*k), mirada=(.30*ya*k, .35*al*k), torso=(0, .20*ya*k, 0))
    return claves([(0, P0()), (.40, q), (1.60, q), (2.05, o), (2.45, n), (2.80, n), (3.05, ab), (3.30, ab), (3.52, n), (3.76, ab), (4.00, ab), (4.22, n), (4.42, ad), (4.90, ad), (T_POL, P0())], suma=suma)
def fx_polilla(t, W, pos):
    lam = pos['LuzB'].copy() if 'LuzB' in pos else pos['Cubo'].copy(); de = palma_c(W, pos, 'D', .035, .150); x = mz(mz(lam, _vuela(t), suave((t - .18)/.30)), de + V(0, .035, 0), suave((t - 2.05)/.38)); R = ry(.6*math.sin(2.2*t)) @ rx(-.35); po = suave((t - 2.32)/.15)*(1 - suave((t - 4.28)/.06)); ho = math.sin(TAU*t*8.5)*.85 + .30
    if po > .01: R = ry(-2.6) @ rx(-.75)
    if t > 4.28: c = fijo('pol', t, 4.29, de); v = (t - 4.28)/.85; x = mz(c + V(.20*math.sin(5*v), .75*math.sin(math.pi*min(1, v)), .55*math.sin(math.pi*min(1, v*.9))), lam, suave((v - .35)/.65)); R = ry(9*v) @ rx(.4*math.sin(12*v))
    ab = tramo(t, 3.00, 3.36, .14, .16) + tramo(t, 3.72, 4.06, .14, .16); a = mz(ho, mz(1.15, .08, ab), po); k = suave((t - .16)/.14)*(1 - suave((t - 5.02)/.10))*mz(1.10, .82, po); d = {}
    if k > .01: d['Polilla'] = (x, R, k); [d.__setitem__('Polilla' + l, (x, R @ rz(sg*a), k)) for l, sg in (('D', 1), ('I', -1))]
    return junta(d, *[{f'Destello{i % 3}': (x + V(.16*math.cos(2.4*i), .12, .10*math.sin(2.4*i)), rz(2*t + i), .5*max(0, ab)*max(0, math.sin(TAU*(t*1.6 + i/3))))} for i in range(3) if ab > .02])
def _estira():
    """Se estira como los perros: las manos lejos en el suelo, la cola bien arriba, y un bostezo con la lengua enrollada."""
    T = GE.T_ESTI; M = lambda l, z=.900, y=.085: palma(l, V((1 if l == 'D' else -1)*.250, y, z), (0, -.10, .99), (0, -1, -.05), .02, 'R', polo=(1.0, .25, -.3)); ba = dict(cadera=(0, -.190, -.330), giro=(34, 0, 0), torso=(62, 0, 0), pieD=pie(.150, 0, -.020, 0, 20), pieI=pie(-.150, 0, -.060, 0, -20), cola=(34, 0, 0), colaF=(1, 0, 0, 0), tela=(.4, 82)); a = LI(**ba, cabeza=(-20, 0, 0), manoD=M('D', .800), manoI=M('I', .800), parpadoD=.4, parpadoI=.4); b = LI(**{**ba, 'torso': (68, 0, 0), 'cadera': (0, -.170, -.360)}, cabeza=(-34, 0, 0), manoD=M('D'), manoI=M('I'), **CIERRA, boca=30, lengua=(.9, 1.0), sonrie=(.2, .2), orejaD=(-10, 0, 0), orejaI=(-10, 0, 0), colea=.5, alas=(.25, 10, 0), alita=(26, 20), respira=2.0); u = LI(cadera=(0, .010, 0), giro=(-3, 0, 0), torso=(-8, 0, 0), cabeza=(-10, 0, 6), manoD=palma('D', alc('D', (.700, 1.100, .060)), (.6, -.4, .5), (0, -1, 0), .05, 'T'), manoI=palma('I', alc('I', (-.700, 1.100, .060)), (-.6, -.4, .5), (0, -1, 0), .05, 'T'), feliz=1.0, sonrie=(1, 1), boca=3, colea=.8)
    def suma(p, t): k = tramo(t, .98, 1.72, .10, .12); w = math.sin(TAU*t*12); mas(p, torso=(.7*k*w, 0, 0), cabeza=(0, 0, 1.0*k*w), cadera=(0, .004*k*w, 0))
    return gesto([(.62, a), (.98, b), (1.74, b), (2.02, a), (2.46, u), (2.80, u)], T, suma=suma, entra=.24, sale=.28)

# ------------------------------------------------------------------------------ sentarse y dormir
MI_ = lambda x=.105, y=.250, z=.500: dict(manoD=palma('D', V(x*KB, y, z), (.05, -.55, .82), (0, -.8, -.55), .25, 'R', polo=(1.0, -.1, -.5)), manoI=palma('I', V(-x*KB, y, z), (-.05, -.55, .82), (0, -.8, -.55), .25, 'R', polo=(1.0, -.1, -.5)))
def SEN(**k): return LI(**{**dict(cadera=(0, -.545, -.060), giro=(-2, 0, 0), torso=(7, 0, 0), cabeza=(-2, 0, 0), pieD=pie(.170, .040, .430, 0, 30, -54), pieI=pie(-.170, .040, .430, 0, -30, -54), **MI_(), colaF=(0, 0, .75, 0), tela=(.2, 88), sonrie=(.6, .6), alita=(10, 4)), **k})
T_SEN, T_SENL, T_PAR_ = 1.10, 5.0, .95
def _sienta(): return claves([(0, P1()), (.09, con(P0(), basL=(1, *MISMO), cadera=(0, -.05, 0))), (.34, LI(cadera=(0, -.280, -.060), giro=(14, 0, 0), torso=(20, 0, 0), cabeza=(2, 0, 0), manoD=palma('D', V(.460, .640, .300), (.3, -.6, .7), (0, -1, 0), .05, 'T'), manoI=palma('I', V(-.460, .640, .300), (-.3, -.6, .7), (0, -1, 0), .05, 'T'), pieD=pie(.120, 0, .160, 0, 26), pieI=pie(-.120, 0, .100, 0, -26), alas=(.5, 20, 0), alita=(26, 20))), (.64, SEN(cadera=(0, -.555, -.070), torso=(12, 0, 0), cabeza=(4, 0, 0), alas=(.25, -10, 0), alita=(16, 6), parpadoD=.8, parpadoI=.8)), (.84, SEN(cadera=(0, -.535, -.060), torso=(4, 0, 0), sonrie=(1, 1), colea=.4)), (T_SEN, p_sentado(0.0))])
def p_sentado(t):
    """Sentado con las patas para adelante y las manos entremedio. Mira para un lado, para el otro, ladea la cabeza; la cola le barre el suelo."""
    T = T_SENL; b = aire(t, T/2); s = seno(t, T); gi = curva([(0, 0), (.6, -20), (1.7, -22), (2.3, 18), (2.9, 18), (3.4, 0), (5.0, 0)], t); la = 16*tramo(t, 3.40, 4.40, .16, .24); p = SEN(ritmo=2.6); par = parpadeo(t, 1.0, 2.0, 4.6); mas(p, torso=(-2.4*b, gi*.10, .8*s), cabeza=(-1.0*b, gi, 1.5*s + la), respira=1.3*b, mirada=(gi*.25, 0), parpadoD=.85*par, parpadoI=.85*par, cejaD=.12*(la > 6), sonrie=(.2*b, .2*b), cola=(0, 5*s, 0), colea=.55*tramo(t, 3.2, 4.7, .3, .3), orejaI=(0, 0, 12*campana(t, 2.3, .15)), orejaD=(0, .6*la, 0), alita=(4*b, 5*b), antena=(3*b, 4*b), llama=.10*b); olfa(p, t, .85, 1.45, 3, 5.0); return p
T_DUE, T_DOR, T_DES = 2.20, 4.0, .90
def DOR(**k): return SEN(**{**dict(cadera=(0, -.550, -.060), giro=(4, 0, 0), torso=(20, 0, 5), cabeza=(30, -5, 12), **CIERRA, sonrie=(.6, .6), boca=1, orejaD=(6, -6, 0), orejaI=(6, 6, 0), llama=.9, abraza=1.0, alita=(0, -26), antena=(14, 14)), **k})
def _duerme(): a = SEN(cabeza=(12, -4, 6), parpadoD=.72, parpadoI=.78, abraza=.45, torso=(12, 0, 0)); return claves([(0, p_sentado(0.0)), (.55, a), (.95, SEN(cabeza=(30, -5, 10), parpadoD=.96, parpadoI=.96, torso=(18, 0, 3), abraza=.6)), (1.12, SEN(cabeza=(2, 4, 2), parpadoD=.10, parpadoI=.10, cejaD=.24, cejaI=.24, abraza=.35, alita=(20, 16), orejaD=(-8, 10, 0), orejaI=(-8, 10, 0))), (1.50, a), (T_DUE, p_dormido(0.0))])
def p_dormido(t):
    """Duerme con la cabeza colgando. En sueños corre: los pies le pedalean, se le escapa un ladrido chiquito y la nariz le trabaja."""
    T = T_DOR; b = aire(t, T/2, .45); p = DOR(); k = tramo(t, 2.35, 3.45, .15, .20); w = math.sin(TAU*t*4.5); mas(p, torso=(-4.5*b, 0, 0), cabeza=(-3.0*b - 1.5*k*max(0, w), 0, 1.5*b), respira=2.4*b, boca=4*b + 4*k*max(0, math.sin(TAU*t*3)), nariz=-2.5*k*max(0, w), cola=(0, 0, 12*k*math.sin(TAU*t*3)), alita=(2*b, 5*b), orejaD=(3*k*w, 0, 0), orejaI=(-3*k*w, 0, 0)); p['pieD'][5] += 14*k*w; p['pieI'][5] -= 14*k*w; p['pieD'][2] += .020*k*w; p['pieI'][2] -= .020*k*w; return p
def fx_dormido(t, W, pos): return {f'Zeta{i}': (en_cab(W, pos, .34, .42, .30) + V(.30*u + .07*math.sin(TAU*u), .85*u, .08), rz(-.35*math.sin(TAU*u)), nace(u, .2, .4)*(1.1 + 1.4*u)) for i in range(3) for u in ((t/T_DOR*2 + i/3) % 1.0,)}
def _despierta():
    """Un ruido: se despierta de golpe, ladra una vez por si acaso y mira para los dos lados."""
    z = SEN(cadera=(0, -.500, -.040), torso=(-2, 0, 0), cabeza=(-12, 8, 0), parpadoD=-.12, parpadoI=-.12, cejaD=.3, cejaI=.3, eriza=1.0, pupila=.10, boca=22, orejaD=(-10, 24, 0), orejaI=(-10, 24, 0), llama=1.7, alas=(.8, 28, 0), alita=(32, 28), antena=(14, -12)); return claves([(0, p_dormido(0.0)), (.13, z), (.22, con(z, cabeza=(-6, 8, 0), boca=3)), (.40, con(z, cadera=(0, -.535, -.050), cabeza=(-4, -14, 0), boca=3, alas=(.6, 10, 0), eriza=.5)), (.64, SEN(cabeza=(-4, 4, 0), alas=(.2, -10, 0), sonrie=(.9, .6), colea=.4)), (T_DES, p_sentado(0.0))])
def _para(): return claves([(0, p_sentado(0.0)), (.18, SEN(torso=(20, 0, 0), cabeza=(2, 0, 0), alas=(.5, 30, 0), alita=(28, 26))), (.42, LI(cadera=(0, -.260, -.020), giro=(14, 0, 0), torso=(20, 0, 0), cabeza=(0, 0, 0), manoD=palma('D', V(.520, .720, .260), (.3, -.5, .8), (0, -1, 0), .05, 'T'), manoI=palma('I', V(-.520, .720, .260), (-.3, -.5, .8), (0, -1, 0), .05, 'T'), pieD=pie(.120, 0, .160, 0, 26), pieI=pie(-.120, 0, .080, 0, -26), alas=(.7, -26, 0), alita=(26, -6))), (.70, con(P0(), basL=(1, *MISMO), cadera=(0, .010, 0), torso=(-4, 0, -3), alas=(.2, -10, 0), alita=(14, 8), colea=.4)), (T_PAR_, P1())])

def clips():
    II = ('I', 'I')
    return [('Saludo', T_SAL_, _saludo(), None, 30, II), ('Risa', GE.T_RIS, _risa(), fx_risa, 30, II), ('Enojo', GE.T_ENO, _enojo(), fx_enojo, 30, II), ('Tristeza', GE.T_TRI, _tristeza(), fx_tristeza, 30, II), ('Sorpresa', GE.T_SOR, _sorpresa(), fx_sorpresa, 60, II), ('Carino', T_CAR, _carino(), fx_carino, 30, II), ('Orgullo', T_ORG, _orgullo(), fx_orgullo, 30, II), ('Baile_loop', T_BAI, p_baile, fx_baile, 30, '-'), ('Planta', T_PLA, _planta(), None, 30, ('I', '-')), ('Recoge', T_REC, _recoge(), None, 30, ('-', 'I')),
            ('Se_rasca', T_RAS, _rasca(), fx_rasca, 30, II), ('Se_sacude', T_SAC, _sacude(), fx_sacude, 60, II), ('Polilla', T_POL, _polilla(), fx_polilla, 30, II) if ELLA else ('Escarba', T_ESC, _escarba(), fx_escarba, 30, II), ('Se_estira', GE.T_ESTI, _estira(), None, 30, II), ('Se_sienta', T_SEN, _sienta(), None, 30, ('I', '-')), ('Sentado_loop', T_SENL, p_sentado, None, 30, '-'), ('Se_para', T_PAR_, _para(), None, 30, ('-', 'I')), ('Se_duerme', T_DUE, _duerme(), None, 30, '-'), ('Dormido_loop', T_DOR, p_dormido, fx_dormido, 30, '-'), ('Despierta', T_DES, _despierta(), None, 30, '-')]
