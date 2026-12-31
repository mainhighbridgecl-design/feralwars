"""El Angora clérigo, él y ella, cuando no pelea: las emociones y lo que hace si lo dejan solo.

Cuando necesita las dos manos, el bastón queda parado solo a su lado, alumbrando. Los nombres y los segundos de las emociones son los de los otros gatos, para que el juego las dispare igual.
Lo suyo: se peina la cola como quien peina a un hijo, a él se le posa en la nariz la polilla de la lámpara, y ella da una vuelta para ver volar la falda. Duerme sentado, tapado con sus alas.
"""
from angora2_pelea import *
import angora2_clips as K, angora2_pelea as A
import esfinge_gestos as GE
from esfinge_gestos import corazones, cintura
_Q, _a = V(*PLANTADO['Q']), uni(V(*PLANTADO['eje'])); MISMO = (*(_Q + _a*TA), *_a, 0, 0, 1)                             # donde queda el bastón si la mano se abre
def FLO(x=-.800, y=TA, z=.260, eje=(-.05, 1, .02), k=1): return (k, x, y, z, *eje, 0, 0, 1)
def P1(**k): return con(P0(), **{**dict(basL=(0, *MISMO)), **k})
def LI(**k): return con(P0(), **{**dict(manoI=SUELTA, basL=FLO(), dosm=(0, .15, 0, 0, 1)), **k})                         # las dos manos libres, el bastón parado al lado
def gesto(K_, T, suma=None, entra=.26, sale=.30, **k):
    """Abre la mano, el bastón se queda parado, hace lo suyo y lo vuelve a tomar."""
    b = lambda **q: con(P0(), **{**dict(basL=(1, *MISMO)), **q}); return claves([(0, P1()), (entra*.35, b()), (entra, LI())] + K_ + [(T - sale, LI()), (T - sale*.35, b()), (T, P1())], suma=suma, **k)
for n_, v_ in dict(LI=LI, P1=P1, FLO=FLO, gesto=gesto).items(): setattr(GE, n_, v_)
def mece(p, t, t0, t1, a=10, hz=1.4): k = tramo(t, t0, t1, .12, .15); p['alita'][1] += a*k*math.sin(TAU*(t - t0)*hz); return k

# ------------------------------------------------------------------------------ emociones
T_SAL_ = 1.90
def _saludo():
    """Una inclinación de cabeza con la mano en el pecho, y después saluda con los dedos. Las alitas saludan también."""
    a = con(P0(), cadera=el((-.028, -.080, 0), (.038, -.080, 0)), giro=(6, 0, 0), torso=(14, 0, 0), cabeza=(15, 0, el(-4, 4)), manoD=palma('D', V(.080, 1.230, .400), (-.85, .45, .10), (0, .1, -1), .05, 'T', polo=(1.0, -.6, -.1)), **CIERRA, sonrie=(.9, .9), alas=(.45, -16, 0), alita=(24, 10)); s = con(P0(), giro=el((0, 4, 2), (0, 2, -3)), torso=el((-4, -4, -6), (-3, -2, 5)), cabeza=el((-6, 0, -9), (-5, 0, 10)), manoD=D_((.640, 1.520, .320), (.05, 1, .08), (0, 0, 1), .05, 'T', polo=(1.0, -.7, -.3)), sonrie=(1, 1), boca=7, cejaD=.18, cejaI=.18, feliz=1.0, colaF=(.6, 0, 0, 0), alita=(28, 24))
    def suma(p, t):
        k = tramo(t, .80, 1.55, .10, .14); w = math.sin(TAU*(t - .80)*3.0)*k; q = p['manoD']; q[9] += .40*max(0, w); R = rz(-math.radians(11*w)); q[3:6], q[6:9] = R @ q[3:6], R @ q[6:9]; p['cola'][1] += 12*math.sin(TAU*t*1.3)*k; p['alita'][1] += 14*w; p['llama'][0] += .3*k
    return claves([(0, P0()), (.24, a), (.54, a), (.80, s), (1.54, s), (T_SAL_, P0())], suma=suma)
def fx_saludo(t, W, pos): return plumas(t, .78, palma_c(W, pos, 'D', .05), 3, 0, .30, .28, .85, .85)
def _risa():
    f = GE._risa()
    def g(t): p = f(t); k = mece(p, t, .20, 1.85, 13, 5.6); p['alita'][0] += 18*k; p['cubo'][:] = (0, 1); return p
    return g
def _enojo():
    """Se infla entero: las alas arriba, la cola como escobillón y tres golpes de contera. Pero se le pasa rápido: un soplido, y se alisa la pechera."""
    b0 = dict(cenoD=17, cenoI=17, parpadoD=.28, parpadoI=.28, parpB=(.4, .4), sonrie=(-.6, -.6), pupila=.3, orejaD=(-10, 22, -16), orejaI=(-10, 22, -16), eriza=1.0, llama=1.6); PU = lambda y=0.0: puño('D', alc('D', (.560, 1.020 + y, .160)), (-.4, -.75, .3), (-.5, .2, .8), 'T', polo=(1.0, .0, -.7))
    a = con(P0(), cadera=(0, -.050, 0), giro=(3, 0, 0), torso=(7, 0, 0), cabeza=(5, 0, 0), manoD=PU(), alas=(.8, 34, 0), alita=(32, 30), **b0, **plantado(0, 0, 0)); p1 = con(a, cadera=(0, -.020, 0), torso=(0, 0, -4), **plantado(0, .03, .190), cabeza=(0, 0, 0), alas=(1, 44, 0)); p2 = con(a, cadera=(0, -.115, 0), torso=(12, 0, 2), cabeza=(8, 0, 0), boca=10, grune=(.5, .5), llama=2.2, alas=(1, 4, 0), alita=(32, 4), **plantado(0, .03, 0))
    so = con(P0(), cadera=(0, -.030, 0), torso=(-5, 0, 0), cabeza=(-8, 14, 0), **{**CIERRA, 'sonrie': (-.2, -.2)}, cenoD=4, cenoI=4, respira=2.2, manoD=PU(.05), alas=(.5, 10, 0), alita=(20, 10)); al_ = con(P0(), torso=(2, 0, 0), cabeza=(6, 10, 0), **CIERRA, sonrie=(.2, .2), boca=5, respira=-.8, manoD=palma('D', V(.060, 1.150, .430), (-.85, .10, .15), (0, 0, -1), .08, 'T', polo=(1.0, -.6, -.1)), alita=(4, -4))
    def suma(p, t): k = tramo(t, .18, 1.35, .12, .2); p['cola'][1] += 30*math.sin(TAU*t*2.5)*k; p['cola'][2] += 16*math.sin(TAU*t*2.5 - .8)*k; mas(p, cabeza=(1.2*k*math.sin(TAU*t*15), 0, 0)); q = tramo(t, 1.70, 2.02, .06, .08); p['manoD'][1] -= .16*q*(t - 1.70)/.3
    return claves([(0, P0()), (.18, a), (.34, p1), (.44, p2), (.60, p1), (.70, p2), (.88, p1), (.98, p2), (1.16, con(p2, cadera=(0, -.085, 0))), (1.42, so), (1.70, al_), (2.00, con(al_, cabeza=(4, -6, 0))), (GE.T_ENO, P0())], suma=suma)
def fx_enojo(t, W, pos):
    c = V(PLANTADO['Q'][0], .05, .36); d = junta(polvo(t, .435, c, 4, .65, .38, base=0, abre=.5), polvo(t, .975, c, 4, .65, .38, base=4, abre=.5)); u = (t - .24)/1.14
    if 0 < u < 1: d['Vena'] = (en_cab(W, pos, .30, .54, .10), ry(.25), nace(u, .10, .10)*(1.45 + .26*math.sin(TAU*t*3.2)))
    return junta(d, plumas(t, 1.46, V(0, 1.3, .1), 5, 0, .35, .5, .7, .9))
def _tristeza():
    f = GE._tristeza()
    def g(t): p = f(t); k = tramo(t, 0, GE.T_TRI, .45, .5); p['alita'][:] = (-4*k, -26*k); p['abraza'][0] = .75*k; p['cubo'][:] = (0, 1); p['llama'][0] = min(1.0, p['llama'][0]); return p
    return g
def fx_tristeza(t, W, pos): return {n: v for n, v in GE.fx_tristeza(t, W, pos).items() if not n.startswith('Polvo')}
def _sorpresa():
    f = GE._sorpresa()
    def g(t): p = f(t); p['cubo'][:] = (0, 1); k = tramo(t, .02, 1.0, .08, .22); p['alas'][:] = (k, 40 - 26*suave((t - .14)/.2), 0); p['alita'][:] = (32*k, 32*k); p['gira'][0] = 0; p['llama'][0] = 1 + .9*k; p['pupila'][0] = max(.002, p['pupila'][0]); return p
    return g
def fx_sorpresa(t, W, pos): return junta(GE.fx_sorpresa(t, W, pos), plumas(t, .10, V(0, 1.5, 0), 8, 0, .6, .9, 1.1, 1.1, 1.3))
T_CAR = GE.T_CAR
def _carino():
    """Un abrazo de alas: abre los brazos, los cierra sobre el pecho y se arrulla solo, con los ojos cerrados."""
    AB = lambda x, y, z: dict(manoD=palma('D', alc('D', (x, y, z)), (.75, .35, .55), (-.4, .3, .85), .02, 'T', polo=(1.0, -.5, -.4)), manoI=palma('I', alc('I', (-x, y, z)), (-.75, .35, .55), (.4, .3, .85), .02, 'T', polo=(1.0, -.5, -.4))); a = LI(torso=(-5, 0, 0), cabeza=(-6, 0, 6), **AB(.780, 1.260, .420), sonrie=(1, 1), boca=6, alas=(1, 26, 0), alita=(32, 26), colaF=(.8, 0, 0, 0)); b = LI(cadera=(0, -.080, 0), giro=(2, 0, 0), torso=(8, 0, 0), cabeza=(9, 0, 11), manoD=palma('D', V(-.130, 1.200, .420), (-.85, .48, -.05), (0, .1, -1), .10, 'T', polo=(1.0, -.6, .1)), manoI=palma('I', V(.120, 1.090, .470), (.85, .48, -.05), (0, .1, -1), .10, 'T', polo=(1.0, -.6, .1)), feliz=1.0, sonrie=(1, 1), rubor=1.0, abraza=1, alita=(2, -6), colaF=(0, 0, 1, 0), orejaD=(6, 12, 0), orejaI=(6, 12, 0)); fin = LI(cabeza=(-2, 0, -4), sonrie=(1, .8), rubor=.6, alas=(.4, 0, 0), alita=(20, 14))
    def suma(p, t): k = tramo(t, .85, 2.75, .20, .20); s = math.sin(TAU*(t - .85)*.72); mas(p, cadera=(.028*k*s, 0, 0), torso=(0, 5*k*s, -4*k*s), cabeza=(1.5*k*math.sin(TAU*t*1.44), 0, -7*k*s), respira=.9*k*math.sin(TAU*t*1.4), cola=(0, 6*k*s, 12*k*s))
    return gesto([(.48, a), (.86, b), (2.74, b), (2.98, fin)], T_CAR, suma=suma)
def fx_carino(t, W, pos): c = en_cab(W, pos, 0, .50, .10); return junta({}, *[corazones(t, t0, c + V(dx, 0, 0), 3, 1.0, .95) for t0, dx in ((.95, .10), (1.95, -.10))])
T_ORG = GE.T_ORG
def _orgullo():
    """La pose de los retratos: el bastón plantado, una mano en la cintura y las alas abiertas de par en par, despacio, para que se vean todas las plumas."""
    a = con(P0(), cadera=el((-.040, -.010, 0), (.050, -.010, 0)), giro=el((-2, 10, 3), (-2, 12, -4)), torso=el((-9, 6, -5), (-8, 6, 6)), cabeza=el((-8, 20, 3), (-7, 20, -4)), pieD=pie(.110, 0, .200, 0, 26), pieI=pie(-.060, 0, -.060, 0, -22), manoD=cintura(), **plantado(-.040, 0, 0, ug=.06), sonrie=(.8, .8), parpadoD=.30, parpadoI=.30, cejaD=.12, cejaI=.12, colaF=(.6, 0, 0, 0), llama=1.6, alas=(1, 30, 0), alita=(32, 28)); b = con(a, cabeza=el((-8, -10, -3), (-7, -10, 4)), sonrie=(1, 1), boca=2, parpadoD=.9, parpadoI=.12, alas=(1, 40, 0)); a0 = con(a, alas=(.5, -30, 10), alita=(8, -6))
    def suma(p, t): k = tramo(t, .35, 2.45, .35, .30); p['viento'][0] += .8*k; mas(p, respira=1.5*k, cola=(0, 8*k*math.sin(TAU*t*.7), 10*k*math.sin(TAU*t*.7 + 1))); p['gira'][0] += 2*ps(t, .4, 2.4); q = tramo(t, .8, 2.3, .2, .2); p['alas'][1] += 7*q*math.sin(TAU*t*1.1); p['alita'][1] += 6*q*math.sin(TAU*t*1.1 + .5)
    return claves([(0, P0()), (.26, a0), (.72, a), (1.35, a), (1.60, b), (2.35, b), (T_ORG, P0())], suma=suma)
def fx_orgullo(t, W, pos): u = (t - 1.62)/.62; d = {'Destello0': (en_cab(W, pos, -.30, .02, .40), rz(1.6*u), 1.35*nace(u, .30, .55))} if 0 < u < 1 else {}; return junta(d, plumas(t, .46, V(0, 1.6, -.1), 6, 0, .4, 1.2, 1.5, 1.1, 1.2))
T_BAI, T_PLA, T_REC = GE.T_BAI, GE.T_PLA, GE.T_REC
def p_baile(t):
    """Cuatro tiempos: hombro, hombro, y las alas que se abren y se cierran como un abanico. Los brazos hacen olas."""
    T = T_BAI; f = t/T*4; b = abs(math.sin(math.pi*f)); g = TAU*t/T; w = math.sin(g); al = .5 - .5*math.cos(2*g); Br = lambda l, u: palma(l, alc(l, ((1 if l == 'D' else -1)*(.700 + .04*math.cos(u)), 1.270 + .20*math.sin(u), .330 + .06*math.cos(u))), ((1 if l == 'D' else -1)*.86, .25 + .42*math.cos(u), .40), (0, -.95, .30 + .2*math.sin(u)), .06, 'T', polo=(1.0, -.6 - .2*math.sin(u), -.4))
    p = LI(cadera=(.060*w, -.085 + .050*b, 0), giro=(2, 10*w, 6*w), torso=(-2, -12*w, -11*w), cabeza=(-4 + 6*(1 - b), 8*w, -9*w), feliz=float(.25 < t/T < .75), parpadoD=.06, parpadoI=.06, sonrie=(1, 1), boca=7 + 7*b, manoD=Br('D', 2*g), manoI=Br('I', 2*g + 2.4), pieD=pie(.110, 0, .050, 26*max(0, -w), 26), pieI=pie(-.110, 0, -.010, 26*max(0, w), -26), colaF=(.75, 0, 0, 0), cola=(0, 22*w, 24*math.sin(g - .8)), orejaD=(-6*b, 0, 0), orejaI=(-6*b, 0, 0), llama=1.1 + .7*b, alas=(.30 + .70*al, -14 + 44*al, 0), alita=(8 + 24*al, 4 + 24*al)); return p
fx_baile = GE.fx_baile
def _planta(): b = dict(basL=(1, *MISMO)); return claves([(0, P1()), (.10, con(P0(), **b)), (.26, LI(cadera=(0, -.075, 0), torso=(5, 0, 0))), (T_PLA, p_baile(0.0))])
def _recoge(): return claves([(0, p_baile(0.0)), (.16, LI(cadera=(0, -.075, 0), torso=(4, 0, 0))), (.33, con(P0(), basL=(1, *MISMO))), (T_REC, P1())])

# ------------------------------------------------------------------------------ cuando lo dejan solo
T_LAM = GE.T_LAM
def _lamer():
    """Se lame la zarpa, se la pasa por la oreja dos veces y revisa si quedó blanca."""
    a = con(P0(), **plantado(-.095, .030, 0), torso=(6, 6, 0), cabeza=(17, 10, 4), parpadoD=.62, parpadoI=.62, boca=10, manoD=palma('D', V(.080, 1.480, .640), (-.45, .80, .30), (0, .25, -1), .30, 'C', polo=(1.0, -.9, .1))); b = con(a, cabeza=(16, -8, 15), manoD=palma('D', V(.370, 1.900, .320), (-.50, .75, -.35), (-.25, -.35, -.9), .30, 'C', polo=(1.0, -.4, .2)), boca=0, parpadoD=.95, parpadoI=.70); b2 = con(b, cabeza=(20, -4, 19), manoD=palma('D', V(.320, 1.690, .470), (-.55, .70, -.35), (-.25, -.35, -.9), .30, 'C', polo=(1.0, -.5, .2)), orejaD=(28, 10, 0)); m_ = con(P0(), **plantado(-.095, .030, 0), torso=(4, 4, 0), cabeza=(12, 12, -6), parpadoD=.05, parpadoI=.05, cejaD=.2, manoD=palma('D', V(.300, 1.330, .640), (-.30, .90, .20), (-.2, .1, -1), .05, 'C', polo=(1.0, -.8, .0)), sonrie=(.8, .8), alita=(16, 10))
    def suma(p, t):
        for c in (.60, .95, 1.30): k = campana(t, c, .17); p['lengua'][0] += 1.3*k; p['lengua'][1] += .5*k; mas(p, cabeza=(-9*campana(t, c + .05, .17), 0, 0), boca=8*k)
        q = p['manoD']; k = tramo(t, 2.72, 3.20, .08, .1); R = ry(math.radians(50*k*math.sin(TAU*(t - 2.72)*2.1))); q[3:6], q[6:9] = R @ q[3:6], R @ q[6:9]
    return claves([(0, P0()), (.42, a), (1.48, a), (1.72, b), (1.95, b2), (2.18, b), (2.42, b2), (2.74, m_), (3.20, m_), (T_LAM, P0())], suma=suma)
T_PEI = 5.00
def _peina():
    """Se trae la cola por delante, la abraza y se la peina de arriba abajo: tres pasadas largas, un soplido a la pelusa y una palmadita."""
    TI = lambda y=.840, x=-.130, z=.660: palma('I', V(x, y, z), (.72, .02, .69), (.05, .98, .10), .22, 'T', polo=(1.0, -.7, -.3)); PE = lambda u: palma('D', mz(V(.060, 1.240, .800), V(.590, 1.030, .760), u), mz(V(-.78, .10, .60), V(-.40, -.05, .90), u), mz(V(-.05, -.90, -.40), V(-.25, -.90, -.30), u), .16, 'T', polo=(1.0, -.2, -.5)); c_ = dict(colaF=(0, 0, 1, 0), regazo=1.0)
    a = LI(cadera=(-.020, -.050, 0), giro=(1, 6, 0), torso=(4, 8, 0), cabeza=(17, 14, -5), manoD=PE(0), manoI=TI(), parpadoD=.40, parpadoI=.40, sonrie=(.7, .7), **c_); b = con(a, manoD=PE(1), cabeza=(20, 22, -3), torso=(6, 12, 0)); m1 = con(a, manoD=con(a, manoD=PE(.5))['manoD'] + np.array([.04, .14, .06] + [0]*14)); so = con(a, cabeza=(10, 14, 5), torso=(2, 6, 0), boca=9, sonrie=(-.6, -.6), parpadoD=.8, parpadoI=.8, manoD=PE(.35), respira=-.8); pa = con(a, cabeza=(13, 16, 10), feliz=1.0, sonrie=(1, 1), manoD=PE(.18), rubor=.5, alita=(20, 16))
    def suma(p, t): k = tramo(t, 3.62, 4.10, .06, .06); p['manoD'][2] += .035*k*math.sin(TAU*(t - 3.62)*4.2); p['manoD'][1] += .02*k*math.sin(TAU*(t - 3.62)*4.2); p['alita'][1] += 8*k*math.sin(TAU*t*4.2)
    return gesto([(.62, a), (1.12, b), (1.34, m1), (1.52, a), (2.02, b), (2.24, m1), (2.42, a), (2.90, b), (3.12, con(so, respira=2.2, boca=0)), (3.30, so), (3.46, so), (3.62, pa), (4.12, pa), (4.40, LI(colaF=(0, 0, .5, 0), regazo=.4))], T_PEI, suma=suma, entra=.24, sale=.28)
def fx_peina(t, W, pos):
    d = {}; c = fijo('pelu', t, 3.28, pos['Cola7'] + V(0, .16, .16)); u = (t - 3.28)/1.0
    if 0 < u < 1: d['Polvo0'] = (c + V(.25*u + .05*math.sin(7*u), .10 + .55*u, .25*u), ry(3*u), .55*nace(u, .1, .5))
    if .62 < t < 3.0: k = tramo(t, .62, 3.0, .2, .2); [d.__setitem__(f'Destello{i}', (pos[f'Cola{5 + i}'] + V(.02, .20, .10), rz(2*t + i), .55*k*max(0, math.sin(TAU*(t*.9 + i/3)))**2)) for i in range(3)]
    return d
T_POL = 5.20
def _vuela(t):
    """Por dónde anda la polilla: sale de la lámpara, le da una vuelta, y se le posa en la nariz."""
    G_ = [(.30, (-.70, 1.70, .62)), (.75, (-.30, 2.05, .86)), (1.15, (.42, 1.88, .92)), (1.55, (.10, 1.62, 1.08)), (1.95, (-.34, 1.84, .90)), (2.35, (.0, 1.86, .86))]; T_ = [q[0] for q in G_]; X_ = np.array([q[1] for q in G_])
    from scipy.interpolate import PchipInterpolator as PI
    global _VU
    if _VU is None: _VU = PI(T_, X_)
    return _VU(min(2.35, max(.30, t))) + V(.02*math.sin(TAU*t*3.1), .035*math.sin(TAU*t*4.3), 0)*(1 - suave((t - 2.0)/.35))
_VU = None
def nariz(W, pos): return en_cab(W, pos, 0, -.030, .520)
def _polilla():
    """Una polilla de luz sale de la lámpara y él la sigue con toda la cara. Se le posa en la nariz: se pone bizco, no respira… y estornuda. La polilla se vuelve a la lámpara."""
    q = con(P0(), cadera=(-.020, -.045, .010), torso=(2, 0, 0), cabeza=(0, 0, 0), sonrie=(.9, .9), cejaD=.22, cejaI=.22, boca=3, orejaD=(-8, -2, 0), orejaI=(-8, -2, 0), manoD=palma('D', V(.360, 1.060, .420), (-.05, .55, .83), (-.2, -.5, .85), .15, 'T')); n = con(P0(), cadera=(-.020, -.060, 0), torso=(-2, 0, 0), cabeza=(-3, 0, 3), sonrie=(.6, .6), cejaD=.26, cejaI=.26, cenoD=-10, cenoI=-10, pupila=.6, manoD=palma('D', V(.400, 1.080, .400), (.10, .75, .65), (0, -.3, .95), .0, 'T')); e1 = con(n, torso=(-8, 0, 0), cabeza=(-15, 0, 0), boca=16, parpadoD=.75, parpadoI=.75, cenoD=-16, cenoI=-16, respira=2.4, alas=(.5, 30, 0), alita=(30, 28), orejaD=(8, 14, 0), orejaI=(8, 14, 0)); e2 = con(P0(), cadera=(0, -.150, .030), giro=(6, 0, 0), torso=(20, 0, 0), cabeza=(24, 0, 0), boca=24, **CIERRA, grune=(.3, .3), respira=-1.0, alas=(.8, -30, -10), alita=(20, -20), eriza=1.0, orejaD=(-16, 0, 0), orejaI=(-16, 0, 0), llama=1.5); f = con(P0(), cadera=(0, -.040, 0), torso=(2, 0, 0), cabeza=(-4, el(-22, 22), 5), sonrie=(.9, .5), parpadoD=0, parpadoI=0, cejaD=.24, manoD=palma('D', V(.130, 1.560, .610), (-.60, .75, -.10), (-.3, 0, -1), .30, 'C', polo=(1.0, -.7, .0)))
    def suma(p, t):
        k = tramo(t, .40, 2.45, .15, .15); x = _vuela(t) - V(0, 1.80, 0); ya = math.degrees(math.atan2(x[0], x[2])); al = math.degrees(math.atan2(x[1], x[2])); mas(p, cabeza=(-.65*al*k, .70*ya*k, -.10*ya*k), mirada=(.35*ya*k, .4*al*k), torso=(0, .25*ya*k, 0)); j = tramo(t, 2.40, 3.42, .10, .10); p['bizco'] = j                                                                              # los ojos, a la nariz
        mas(p, cabeza=(0, 0, .8*j*math.sin(TAU*t*9)), nariz=-3.0*j*max(0, math.sin(TAU*(t - 2.75)*5)) if t > 2.75 else 0)
    f_ = claves([(0, P0()), (.40, q), (2.20, q), (2.44, n), (3.00, n), (3.40, e1), (3.58, e1), (3.68, e2), (3.86, e2), (4.16, f), (4.70, f), (T_POL, P0())], suma=suma)
    def g(t): p = f_(t); j = p.pop('bizco', 0); p['mirada'][1] -= 6*j; p['pupila'][0] += .3*j; return p
    return g
def aletea_polilla(t, hz=9.0, quieta=0.0): a = math.sin(TAU*t*hz)*.85 + .35; return mz(a, -.22 + .16*math.sin(TAU*t*.9), quieta)
def fx_polilla(t, W, pos):
    d = {}; lam = pos['LuzB'].copy(); nz = nariz(W, pos); u0 = suave((t - .18)/.30); u1 = suave((t - 2.10)/.32); u2 = suave((t - 3.66)/.10); x = mz(mz(lam, _vuela(t), u0), nz, u1); R = ry(.6*math.sin(2.2*t)) @ rx(-.35)
    if t > 2.42: R = W['Cabeza'] @ rx(-.35) @ np.array([[-1.0, 0, 0], [0, 0, 1], [0, 1, 0]])                             # posada de frente, con las alas abiertas
    if t > 3.66: c = fijo('sal', t, 3.67, nz); v = (t - 3.66)/1.05; x = mz(c + V(.25*math.sin(5*v), .55*math.sin(math.pi*min(1, v)), .75*math.sin(math.pi*min(1, v*.9))), lam, suave((v - .35)/.65)); R = ry(9*v) @ rx(.4*math.sin(12*v))
    k = suave((t - .16)/.14)*(1 - suave((t - 4.62)/.12))
    if k > .01:
        q = suave((t - 2.40)/.15)*(1 - suave((t - 3.60)/.05)); a = aletea_polilla(t, 9.0, 0) if q < .01 else mz(aletea_polilla(t, 9.0, 0), .62 + .42*math.sin(TAU*t*1.3), q); k *= mz(1.25, .66, q); d['Polilla'] = (x, R, k); [d.__setitem__('Polilla' + l, (x, R @ rz(sg*a), k)) for l, sg in (('D', 1), ('I', -1))]          # posada es chica: no le tapa los ojos
    return junta(d, plumas(t, 3.67, V(0, 1.55, .15), 8, 0, .5, .9, 1.2, 1.1, 1.2), polvo(t, 3.67, nz + V(0, -.02, .10), 4, .7, .45, base=0, abre=.35))
T_VUE = 4.20
def _vueltas():
    """Toma impulso y da dos vueltas en puntas de pie para ver volar la falda. Al parar, el mundo sigue girando un poco: se ríe y se acomoda la corona."""
    BR = lambda y=1.180: dict(manoD=palma('D', alc('D', (.800, y, .180)), (.90, .30, .25), (.1, -.9, .4), .05, 'T', polo=(1.0, -.5, -.3)), manoI=palma('I', alc('I', (-.800, y, .180)), (-.90, .30, .25), (-.1, -.9, .4), .05, 'T', polo=(1.0, -.5, -.3))); a = LI(cadera=(0, -.140, 0), giro=(3, 0, 0), torso=(5, 26, 0), cabeza=(2, -14, 6), **BR(1.020), sonrie=(.9, .9), cejaD=.16, cejaI=.16); v = LI(raiz=(0, .060, 0), cadera=(0, .010, 0), torso=(-5, 0, 0), cabeza=(-8, 0, 5), pieD=pie(.030, .050, .050, 26, 14), pieI=pie(-.030, .050, -.030, 26, -14), **BR(1.300), feliz=1.0, sonrie=(1, 1), boca=9, tela=(.4, 88), alas=(.75, 6, 0), alita=(30, 22), colaF=(0, 0, 0, .9)); m_ = LI(cadera=(0, -.100, 0), torso=(4, 0, 0), cabeza=(4, 0, 0), pieD=PD(.110, .060, 0, 26), pieI=PI_(-.110, -.040, t=0, a=-26), **BR(1.060), parpadoD=.30, parpadoI=.12, sonrie=(1, .8), boca=6, lengua=(.5, .3), pupila=.5); r = LI(cadera=(.020, -.030, 0), torso=(0, 0, 3), cabeza=(2, 0, 8), feliz=1.0, sonrie=(1, 1), rubor=.7, manoD=palma('D', V(.240, 2.060, .330), (-.55, .75, -.15), (-.5, -.4, -.6), .20, 'C', polo=(1.0, -.2, -.1)), manoI=palma('I', V(-.110, 1.560, .610), (.80, .55, .05), (0, .1, -1), .10, 'C', polo=(1.0, -.7, -.1)), alita=(18, 12))
    def suma(p, t):
        p['raiz_g'][1] += -720*suave((t - .56)/1.30) if t < 1.90 else 0; k = tramo(t, 1.84, 2.85, .10, .3); a_ = TAU*(t - 1.84)*1.25; mas(p, cadera=(.050*k*math.sin(a_), 0, 0), torso=(0, 0, -6*k*math.sin(a_ - .4)), cabeza=(5*k*math.cos(a_), 8*k*math.sin(a_ - .5), 9*k*math.sin(a_ - .7)), mirada=(10*k*math.cos(2*a_), 7*k*math.sin(2*a_)))
    return gesto([(.56, a), (.86, v), (1.56, v), (1.86, m_), (2.70, m_), (3.02, r), (3.72, r)], T_VUE, suma=suma, entra=.24, sale=.30)
def fx_vueltas(t, W, pos):
    d = {}
    for i in range(8):
        t0 = .80 + .05*i; u = (t - t0)/2.1; g = TAU*(i/8) - TAU*1.5*suave(min(1, u*1.5)); r = .55 + .55*suave(min(1, u*2)) + .06*math.sin(5*u + i)
        if 0 < u < 1: d[f'Hojita{i}'] = (V(math.cos(g)*r, .35 + 1.55*suave(min(1, u*1.8))*(.6 + .4*((i*3) % 8)/8) - 1.5*max(0, u - .55)**1.3, math.sin(g)*r), ry(-g + 4*u) @ rz(3*u + i) @ rx(1 + 2*u), 1.35*nace(u, .10, .30))
    return d
def _estira():
    f = GE._estira()
    def g(t): p = f(t); p['cubo'][:] = (0, 1); k = tramo(t, .50, 2.10, .35, .3); p['alas'][:] = (k, 44*suave((t - .6)/.4) - 10, 0); p['alita'][:] = (32*k, 32*k); q = tramo(t, .95, 1.80, .10, .10); p['alas'][1] += 2.5*q*math.sin(TAU*t*13); return p
    return g

# ------------------------------------------------------------------------------ sentarse y dormir
MI_ = lambda x=.250, y=.640, z=.420: dict(manoD=palma('D', V(x*KB, y, z*KB), (-.55, .02, .83), (0, 1, .12), .28, 'T', polo=(1.0, -.3, -.5)), manoI=palma('I', V(-x*KB, y, z*KB), (.55, .02, .83), (0, 1, .12), .28, 'T', polo=(1.0, -.3, -.5)))
def SEN(**k): return LI(**{**dict(cadera=(0, -.520, -.020), giro=(-2, 0, 0), torso=(4, 0, 0), cabeza=(1, 0, 0), pieD=pie(-.290, .070, .330, 0, -62, 6, 0, 0), pieI=pie(.290, .050, .320, 0, 62, 6, 0, 0), **MI_(), colaF=(0, 0, 1, 0), tela=(.2, 88), sonrie=(.6, .6), alita=(10, 4)), **k})
T_SEN, T_SENL, T_PAR_ = 1.10, 5.0, .95
def _sienta(): return claves([(0, P1()), (.09, con(P0(), basL=(1, *MISMO), cadera=(0, -.05, 0))), (.34, LI(cadera=(0, -.260, -.020), giro=(12, 0, 0), torso=(16, 0, 0), cabeza=(4, 0, 0), manoD=palma('D', V(.520, .760, .220), (.3, -.5, .8), (0, -1, 0), .05, 'T'), manoI=palma('I', V(-.520, .760, .220), (-.3, -.5, .8), (0, -1, 0), .05, 'T'), alas=(.6, 20, 0), alita=(26, 20))), (.66, SEN(cadera=(0, -.490, -.020), torso=(10, 0, 0), cabeza=(6, 0, 0), alas=(.3, -10, 0), alita=(16, 6))), (.84, SEN(cadera=(0, -.535, -.020), torso=(1, 0, 0), sonrie=(1, 1), feliz=1.0)), (T_SEN, p_sentado(0.0))])
def p_sentado(t):
    """Sentado en el suelo con las piernas cruzadas y las palmas para arriba, mira pasar la tarde. De a ratos cierra los ojos y sonríe."""
    T = T_SENL; b = aire(t, T/2); s = seno(t, T); gi = curva([(0, 0), (.7, -16), (1.9, -18), (2.6, 14), (3.0, 14), (3.5, 0), (5.0, 0)], t); m_ = tramo(t, 3.45, 4.75, .25, .25); p = SEN(); mas(p, torso=(-2.4*b, gi*.10, .8*s), cabeza=(-1.0*b - 4*m_, gi, 2*s + 4*m_), respira=1.3*b, mirada=(gi*.25, 0), parpadoD=min(1, .85*parpadeo(t, 1.1, 2.4) + m_), parpadoI=min(1, .85*parpadeo(t, 1.1, 2.4) + m_), sonrie=(.4*m_, .4*m_), cola=(0, 5*s, 16*campana(t, 1.5, .4) + 14*campana(t, 4.0, .4)), orejaI=(0, 0, 22*campana(t, 2.3, .15)), alita=(4*b, 5*b), llama=.12*m_); return p
T_DUE, T_DOR, T_DES = 2.20, 4.0, .90
def DOR(**k): return SEN(**{**dict(cadera=(0, -.535, -.020), giro=(4, 0, 0), torso=(16, 0, 5), cabeza=(28, -5, 12), **CIERRA, sonrie=(.7, .7), boca=1, orejaD=(6, 14, 0), orejaI=(6, 14, 0), llama=.9, abraza=1.0, alita=(0, -14), **MI_(.170, .700, .440)), **k})
def _duerme(): a = SEN(cabeza=(12, -4, 6), parpadoD=.72, parpadoI=.78, abraza=.45); return claves([(0, p_sentado(0.0)), (.55, a), (.95, SEN(cabeza=(27, -5, 10), parpadoD=.96, parpadoI=.96, torso=(13, 0, 3), abraza=.6)), (1.12, SEN(cabeza=(4, 4, 2), parpadoD=.10, parpadoI=.10, cejaD=.24, cejaI=.24, abraza=.35, alita=(20, 16))), (1.50, a), (T_DUE, p_dormido(0.0))])
def p_dormido(t): T = T_DOR; b = aire(t, T/2, .45); p = DOR(); mas(p, torso=(-4.5*b, 0, 0), cabeza=(-3.0*b, 0, 1.5*b), respira=2.4*b, boca=4*b, orejaD=(0, 0, 24*campana(t, 2.6, .14)), cola=(0, 0, 8*campana(t, 3.2, .3)), alita=(2*b, 5*b)); return p
def fx_dormido(t, W, pos): return {f'Zeta{i}': (en_cab(W, pos, .34, .34, .30) + V(.30*u + .07*math.sin(TAU*u), .85*u, .08), rz(-.35*math.sin(TAU*u)), nace(u, .2, .4)*(1.1 + 1.4*u)) for i in range(3) for u in ((t/T_DOR*2 + i/3) % 1.0,)}
def _despierta():
    """Se despierta de golpe y las alas se le abren solas. Mira para los dos lados, y las cierra como si nada."""
    z = SEN(cadera=(0, -.480, 0), torso=(-4, 0, 0), cabeza=(-8, 8, 0), parpadoD=-.12, parpadoI=-.12, cejaD=.3, cejaI=.3, eriza=1.0, pupila=.10, boca=12, orejaD=(-10, -4, 0), orejaI=(-10, -4, 0), llama=1.7, alas=(1, 30, 0), alita=(32, 30)); return claves([(0, p_dormido(0.0)), (.13, z), (.34, con(z, cadera=(0, -.520, 0), cabeza=(-4, -10, 0), boca=5, alas=(.9, 10, 0))), (.62, SEN(cabeza=(-4, 0, 0), alas=(.25, -10, 0), sonrie=(.9, .6))), (T_DES, p_sentado(0.0))])
def fx_despierta(t, W, pos): return plumas(t, .08, V(0, 1.1, 0), 6, 0, .5, .8, .8, 1.0, 1.1)
def _para(): return claves([(0, p_sentado(0.0)), (.18, SEN(torso=(14, 0, 0), cabeza=(4, 0, 0), alas=(.6, 34, 0), alita=(28, 26))), (.42, LI(cadera=(0, -.230, 0), giro=(12, 0, 0), torso=(14, 0, 0), cabeza=(2, 0, 0), manoD=palma('D', V(.600, .880, .160), (.3, -.3, .9), (0, -1, 0), .05, 'T'), manoI=palma('I', V(-.600, .880, .160), (-.3, -.3, .9), (0, -1, 0), .05, 'T'), alas=(.8, -26, 0), alita=(26, -6))), (.70, con(P0(), basL=(1, *MISMO), cadera=(0, .010, 0), torso=(-4, 0, -3), alas=(.2, -10, 0), alita=(14, 8))), (T_PAR_, P1())])

def clips():
    II = ('I', 'I')
    return [('Saludo', T_SAL_, _saludo(), fx_saludo, 30, II), ('Risa', GE.T_RIS, _risa(), GE.fx_risa, 30, II), ('Enojo', GE.T_ENO, _enojo(), fx_enojo, 30, II), ('Tristeza', GE.T_TRI, _tristeza(), fx_tristeza, 30, II), ('Sorpresa', GE.T_SOR, _sorpresa(), fx_sorpresa, 60, II), ('Carino', T_CAR, _carino(), fx_carino, 30, II), ('Orgullo', T_ORG, _orgullo(), fx_orgullo, 30, II), ('Baile_loop', T_BAI, p_baile, fx_baile, 30, '-'), ('Planta', T_PLA, _planta(), None, 30, ('I', '-')), ('Recoge', T_REC, _recoge(), None, 30, ('-', 'I')),
            ('Se_lame', T_LAM, _lamer(), None, 30, II), ('Se_peina', T_PEI, _peina(), fx_peina, 30, II), ('Vueltas', T_VUE, _vueltas(), fx_vueltas, 30, II) if ELLA else ('Polilla', T_POL, _polilla(), fx_polilla, 30, II), ('Se_estira', GE.T_ESTI, _estira(), None, 30, II), ('Se_sienta', T_SEN, _sienta(), None, 30, ('I', '-')), ('Sentado_loop', T_SENL, p_sentado, None, 30, '-'), ('Se_para', T_PAR_, _para(), None, 30, ('-', 'I')), ('Se_duerme', T_DUE, _duerme(), None, 30, '-'), ('Dormido_loop', T_DOR, p_dormido, fx_dormido, 30, '-'), ('Despierta', T_DES, _despierta(), fx_despierta, 30, '-')]
