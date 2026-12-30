"""El Bobtail samurái jugable, él y ella, cuando no pelea: las emociones y lo que hace si lo dejan solo.

Con la katana en la vaina tiene las manos libres. Los nombres y los segundos de las emociones son los de los Maine Coon, para que el juego las dispare igual. Lo suyo: llama a la
fortuna con la zarpa en alto, como el gato de las tiendas; tira su moneda a la suerte; limpia la hoja y la guarda sin mirar; parte en dos un pétalo que cae (él) y se toma un té (ella).
"""
from bobtail_pelea import *
import bobtail_clips as C

def D_(c, d=(.30, .30, .92), n=(0, -.6, .8), ci=.12, w='R', polo=(1.0, -.6, -.4), pu=.1): return palma('D', alc('D', c), d, n, ci, w, polo=polo, pulgar=pu)
def MI(**k): return pega(con(P0(), **{**dict(manoI=SUELTA_I, manoD=EN_VAINA()['manoD']), **k}), 'D')                    # la derecha libre, la izquierda en la vaina
def LI(**k): return con(P0(), **{**dict(manoD=SUELTA_D, manoI=SUELTA_I), **k})                                          # las dos manos libres, la katana guardada
def EV_(fuera=0.0, **k): return pega(con(P0(), **{**EN_VAINA(fuera), **k}))                                             # las dos en la vaina, la hoja salida un poco
def gesto(K, T, suma=None, **k): return claves([(0, P0())] + K + [(T, P0())], suma=suma, **k)
media = gesto
def corazones(t, t0, c, n=3, dura=1.0, e=1.0): return {f'Corazon{i}': (np.asarray(c, float) + V(.16*(i - 1) + .05*math.sin(6*u + i), .08 + .50*u, .05*i), ry(.6*math.sin(4*u + i)), e*nace(u, .15, .3)*(1.15 - .2*i)) for i in range(n) for u in ((t - t0 - .15*i)/dura,) if 0 < u < 1}

# ------------------------------------------------------------------------------ emociones
T_SAL_ = 1.90
def _saludo():
    """Una reverencia cortita y la zarpa en alto que llama a la fortuna, como el gato de las tiendas: tres veces, con guiño."""
    H = lambda ci=.15, y=1.860: palma('I', alc('I', V(-.560, y, .330)), (.05, .97, .22), (.10, -.22, .97), ci, 'T', polo=(1.0, -.5, -.2))
    r = MI(giro=(8, 6, 0), torso=(12, 4, 0), cabeza=(14, 0, 0), parpadoD=.8, parpadoI=.8, manoI=palma('I', V(-.360, .860, .400), (0, -.7, .7), (0, -.6, -.7), .1)); s = MI(cadera=el((.020, -.030, 0), (-.030, -.030, 0)), torso=el((-3, 4, 5), (-3, 2, -5)), cabeza=el((-5, 0, 7), (-5, 0, -8)), sonrie=(1, .8), boca=5, colaF=(.7, 0, 0, 0), orejaD=(0, 8, 0), manoI=H()); g = con(s, parpadoD=1, parpB=(1, .6), sonrie=(1, 1), boca=3, cabeza=el((-3, 0, 12), (-3, 0, -13)))
    def suma(p, t): k = tramo(t, .56, 1.50, .08, .10); w = .5 - .5*math.cos(TAU*(t - .56)*3.1); p['manoI'][9] += .85*k*w; mas(p, manoI=mm(0, -.030*k*w, .020*k*w)); p['cola'][1] += 14*math.sin(TAU*t*1.6)*k
    return claves([(0, P0()), (.22, r), (.32, r), (.54, s), (.96, s), (1.10, g), (1.42, g), (T_SAL_, P0())], suma=suma)
T_RIS = 2.40
def _risa():
    """Se ríe con todo el cuerpo, con las dos zarpas en la panza. Ella primero se tapa la boca."""
    pz = lambda y=0.0: dict(manoI=palma('I', V(-.170, 1.010 + y, .420), (.90, .05, .30), (.1, 0, -1), .15, 'T', polo=(1.0, -.3, -.3)), manoD=palma('D', V(.150, .950 + y, .430), (-.90, .05, .30), (-.1, 0, -1), .15, 'T', polo=(1.0, -.3, -.3))); a = LI(cadera=(0, -.060, 0), giro=(2, 0, 0), torso=(-9, 0, 2), cabeza=(-17, 0, -3), boca=30, sonrie=(1, 1), feliz=1.0, cejaD=.2, cejaI=.2, colaF=(.4, 0, 0, 0), orejaD=(-4, 10, 0), orejaI=(-4, 10, 0), **pz()); b = con(a, torso=(15, 0, -2), cabeza=(9, 0, 4), cadera=(0, -.110, 0))
    c = MI(torso=(2, 4, 3), cabeza=(4, -6, 6), feliz=1.0, sonrie=(1, 1), boca=6, manoI=palma('I', V(-.330, 1.640, .500), (.55, .80, .1), (.3, .1, -.9), .35, 'T', polo=(1.0, -.5, -.2))); d = MI(torso=(-2, 4, -2), cabeza=(-2, 0, -3), boca=14, sonrie=(1, 1), feliz=1.0, manoI=palma('I', V(-.110, 1.500, .620), (.75, .62, .15), (.1, .05, -1), .10, 'T', polo=(1.0, -.6, -.1)))
    def suma(p, t): k = tramo(t, .22, 1.78, .10, .20); w = math.sin(TAU*t*5.6); mas(p, boca=11*k*w, cadera=(0, .018*k*w, 0), torso=(2.4*k*math.sin(TAU*t*5.6 - .7), 0, 0), cabeza=(2.8*k*math.sin(TAU*t*5.6 - 1.1), 0, 0), respira=1.0*k*w); p['cola'][1] += 14*math.sin(TAU*t*4.4)*k
    return claves([(0, P0()), (.24, a), (.80, a), (1.10, b), (1.50, a), (1.78, a), (2.00, c), (2.16, con(c, cabeza=(4, -6, 8))), (T_RIS, P0())] if not ELLA else [(0, P0()), (.26, d), (.74, d), (.96, a), (1.40, a), (1.62, b), (1.80, b), (2.02, c), (2.16, con(c, cabeza=(4, -6, 8))), (T_RIS, P0())], suma=suma)
def fx_risa(t, W, pos):
    d = {}
    for i, (t0, sg) in enumerate(((.55, 1), (.95, -1), (1.40, 1))):
        u = (t - t0)/.55
        if 0 < u < 1: d[f'Gota{i}'] = (en_cab(W, pos, sg*.27, .10, .33) + V(sg*.42*u, .30*u - 1.05*u*u, .10*u), rz(-sg*(.9 - 1.9*u)), .80*nace(u, .12, .3))
    return d
T_ENO = 2.20
def _enojo():
    """Se pica: dos pisotones y la hoja que asoma un palmo de la vaina. Al final la vuelve a guardar de un golpe: ¡clac!"""
    b0 = dict(cenoD=17, cenoI=17, parpadoD=.30, parpadoI=.30, parpB=(.4, .4), grune=(1, 1), sonrie=(-.4, -.4), orejaD=(-12, 24, -18), orejaI=(-12, 24, -18), eriza=1.0)
    a = EV_(0.0, cadera=(0, -.055, 0), giro=(3, 12, 0), torso=(8, 8, 0), cabeza=(5, 0, 0), boca=10, **b0); p1 = EV_(.16, cadera=(.030, -.030, 0), giro=(3, 12, 0), torso=(3, 8, 5), pieI=pie(-.060, .170, .110, 0, -20, -8), cabeza=(0, 0, 0), boca=10, **b0); p2 = EV_(.22, cadera=(-.020, -.125, 0), giro=(3, 12, 0), torso=(13, 8, -2), cabeza=(8, 0, 0), boca=20, **b0); r = EV_(.26, cadera=(0, -.055, 0), giro=(3, 12, 0), torso=(-4, 8, 0), cabeza=(-9, 0, 0), boca=30, **b0); z = EV_(0.0, cadera=(0, -.12, 0), giro=(3, 12, 0), torso=(12, 8, 0), cabeza=(6, 0, 0), boca=0, **{**b0, 'eriza': .5})
    def suma(p, t): k = tramo(t, .20, 1.90, .15, .2); p['cola'][1] += 34*math.sin(TAU*t*2.5)*k; q = tramo(t, 1.22, 1.68, .06, .1); mas(p, cabeza=(1.6*q*math.sin(TAU*t*15), 0, 1.4*q*math.sin(TAU*t*12)), boca=2*q*math.sin(TAU*t*17))
    return claves([(0, P0()), (.20, a), (.38, p1), (.50, p2), (.66, p2), (.82, p1), (.94, p2), (1.10, p2), (1.24, r), (1.70, r), (1.80, z), (1.90, z), (T_ENO, P0())], suma=suma)
def fx_enojo(t, W, pos):
    c = V(-.26, .05, .20); d = junta(polvo(t, .495, c, 4, .70, .40, base=0, abre=.5), polvo(t, .935, c, 4, .70, .40, base=4, abre=.5)); u = (t - .28)/1.62
    if 0 < u < 1: d['Vena'] = (en_cab(W, pos, -.30, .50, .10), ry(-.25), nace(u, .10, .10)*(1.55 + .28*math.sin(TAU*t*3.2)))
    return d
T_TRI = 3.60
def _tristeza():
    """Se le cae el mundo: las orejas abajo, el labio que tiembla, las manos juntas adelante y su nubecita encima."""
    m2 = dict(manoI=palma('I', V(-.080, .900, .430), (.35, -.85, .35), (.2, -.3, -.9), .30, 'T', polo=(1.0, -.2, -.6)), manoD=palma('D', V(.080, .880, .450), (-.35, -.85, .35), (-.2, -.3, -.9), .30, 'T', polo=(1.0, -.2, -.6)))
    a = LI(cadera=(0, -.110, -.030), giro=(6, 0, 0), torso=(17, 0, 0), cabeza=(20, 0, -5), parpadoD=.30, parpadoI=.30, cenoD=-17, cenoI=-17, cejaD=.16, cejaI=.16, pupila=1.15, sonrie=(-1, -1), orejaD=(14, 42, 0), orejaI=(14, 42, 0), colaF=(0, 1, 0, 0), cola=(0, 0, 0), **m2); b = con(a, cabeza=(7, -4, -8), torso=(12, 0, 0), parpadoD=.16, parpadoI=.16); c = con(a, cabeza=(25, 4, 5), torso=(21, 0, 0), parpadoD=.85, parpadoI=.85)
    def suma(p, t): q = tramo(t, .75, 2.75, .2, .2); mas(p, boca=2.2*q*max(0, math.sin(TAU*t*6.5)), nariz=-4*q*campana(t, 2.05, .10)); h = tramo(t, 1.95, 2.15, .05, .08); mas(p, torso=(-5*h, 0, 0), respira=1.6*h)
    return claves([(0, P0()), (.42, a), (1.05, a), (1.40, b), (2.10, b), (2.45, c), (2.95, c), (T_TRI, P0())], suma=suma)
def fx_tristeza(t, W, pos):
    d = {}; k = tramo(t, .35, 3.05, .30, .25); c = en_cab(W, pos, 0, 0, 0)*V(1, 0, 1) + V(.06, 2.98 + .03*math.sin(TAU*t*.7), .02)
    if k > .01:
        d['Nube'] = (c, I3, 1.65*k)
        for i in range(6): u = (t*1.55 + i/6*1.0 + .37*i) % 1.0; d[f'Lluvia{i}'] = (c + V(-.27 + .108*i, -.10 - 1.25*u, .10*math.sin(i*2.4)), I3, 1.15*k*nace(u, .12, .18))
    for i, (t0, sg) in enumerate(((1.10, 1), (1.85, -1), (2.40, 1))):
        u = (t - t0)/.95; x0 = V(sg*.185, -.055, .330)
        if 0 < u < 1: d[f'Gota{i}'] = (en_cab(W, pos, x0[0], x0[1] - .16*min(1, u*1.7), x0[2] + .03*min(1, u*1.7)) - V(0, 1.7*max(0, u - .58)**2*3, 0), I3, .62*nace(u, .25, .12))
    return d
T_SOR = 1.60
def _sorpresa():
    """¡! Salta para atrás con el pompón hecho un erizo y la hoja medio afuera. Era una hoja. La guarda y se arregla el casco."""
    b0 = dict(boca=26, parpadoD=-.14, parpadoI=-.14, cenoD=-9, cenoI=-9, cejaD=.32, cejaI=.32, sonrie=(-.3, -.3), pupila=.002, eriza=1.0, colaF=(1, 0, 0, 0), orejaD=(-10, -6, 0), orejaI=(-10, -6, 0)); a = EV_(.24, raiz=(0, .140, -.050), cadera=(0, .030, 0), giro=(-6, 10, 0), torso=(-9, 9, 0), cabeza=(-5, 0, 0), pieD=pie(.110, .070, -.020, 0, 26, 30), pieI=pie(-.110, .100, .060, 0, -26, 24), **b0); b = EV_(.24, raiz=(0, 0, -.050), cadera=(0, -.130, -.030), torso=(2, 9, 0), pieD=pie(.110, 0, -.060, 0, 26), pieI=pie(-.110, 0, .060, 0, -26), **b0); c = EV_(.22, raiz=(0, 0, -.050), cadera=(0, -.075, -.030), torso=(-4, 9, 0), pieD=pie(.110, 0, -.060, 0, 26), pieI=pie(-.110, 0, .060, 0, -26), **{**b0, 'boca': 16}); d = MI(torso=(3, 6, 0), cabeza=(6, 14, -4), parpadoD=.55, parpadoI=.60, sonrie=(.2, -.1), manoI=palma('I', alc('I', V(-.470, 1.960, .420)), (.60, .70, .30), (.75, -.4, -.4), .35, 'T', polo=(1.0, -.4, -.2)))
    def suma(p, t): k = tramo(t, .22, .86, .05, .15); mas(p, cabeza=(0, 1.2*k*math.sin(TAU*t*17), 0), torso=(0, 1.0*k*math.sin(TAU*t*17 + 1), 0))
    return claves([(0, P0()), (.10, a), (.18, con(a, raiz=(0, .150, -.050))), (.29, b), (.40, c), (.84, c), (.96, EV_(0.0, cadera=(0, -.09, -.02), torso=(4, 9, 0), boca=2)), (1.18, d), (1.32, d), (T_SOR, P0())], suma=suma)
def fx_sorpresa(t, W, pos): u = (t - .07)/.95; return {'Admira': (en_cab(W, pos, -.02, .74 + .10*math.sin(math.pi*min(1, u*3)), .05), rz(.10), nace(u, .10, .2)*(1.45 + .55*campana(u, .10, .10)))} if 0 < u < 1 else {}
T_CAR = 3.40
def _carino():
    """Se lleva las dos zarpas a las mejillas, coloradas, y se mece ronroneando."""
    A = lambda l: palma(l, V((1 if l == 'D' else -1)*.330, 1.600, .470), ((-.25 if l == 'D' else .25), .92, .05), ((-1 if l == 'D' else 1), 0, -.35), .12, 'C', polo=(1.0, -.7, -.1)); a = LI(cadera=(0, -.060, 0), giro=(2, 0, 0), torso=(4, 0, 0), cabeza=(-3, 0, -8), feliz=1.0, sonrie=(1, 1), rubor=1.0, manoD=A('D'), manoI=A('I'), colaF=(1, 0, 0, 0), orejaD=(4, 12, 0), orejaI=(4, 12, 0)); fin = MI(cabeza=(-2, 0, 4), sonrie=(1, .6), rubor=.6, manoI=I_((.300, 1.130, .480), (.2, .8, .5), (0, -.4, .9), .1))
    def suma(p, t):
        k = tramo(t, .50, 2.80, .20, .20); a_ = TAU*(t - .50)*.90; s = math.sin(a_); mas(p, cadera=(.034*k*s, .010*k*abs(s), 0), torso=(0, 4*k*s, -5.0*k*s), cabeza=(1.5*k*math.cos(2*a_), 0, 9*k*s), cola=(0, 26*k*math.sin(a_*2), 0), respira=.9*k*math.sin(TAU*t*9))
    return gesto([(.50, a), (2.72, con(a, cabeza=(-6, 0, 7))), (3.00, fin)], T_CAR, suma=suma)
def fx_carino(t, W, pos): c = en_cab(W, pos, 0, .46, .10); return junta({}, *[corazones(t, t0, c + V(dx, 0, 0), 3, 1.0, .95) for t0, dx in ((.75, .10), (2.00, -.10))])
T_ORG = 2.90
def _orgullo():
    """La pose del cuadro: la katana plantada adelante, el puño en la cadera, la barbilla arriba y la capa al viento."""
    Y0 = T.LARGO() + T.GUARDA - .10; q = dict(sue=(1, -.300, Y0, .470, .02, -1, .02, 0, 0, 1), vai=0.0, dosm=(0, U2, 0, 0, 1), manoI=palma('I', V(-.300, Y0 + .315, .480), (.35, -.10, .93), (0, -1, 0), .35, 'R', polo=(1.0, -.3, -.4)))
    a = con(P0(), cadera=el((.040, -.010, 0), (-.050, -.010, 0)), giro=el((-2, 10, -3), (-2, 14, 4)), torso=el((-8, 4, 5), (-8, 6, -6)), cabeza=el((-9, 18, -3), (-8, 20, 4)), pieD=pie(.070, 0, -.060, 0, 26), pieI=pie(-.100, 0, .120, 0, -22), sonrie=(.8, .35), parpadoD=.26, parpadoI=.32, cejaD=.14, colaF=(.6, 0, 0, 0), manoD=puño('D', alc('D', (.420, 1.010, .120)), (-.25, .35, -.90), (-.75, -.65, .1), 'T', polo=(1.0, .1, -.9)), **q); b = con(a, cabeza=el((-8, -10, 3), (-7, -10, -4)), sonrie=(1, .8), boca=3, parpadoD=.20, parpadoI=.34)
    m_ = con(P0(), cadera=(0, -.05, 0), manoD=palma('D', alc('D', (.500, 1.000, .300)), (.3, .2, .9), (0, -.9, .2), .3, 'T'), **kat((.420, 1.120, .620), (.46, .22, .86), (.5, -.7, .2), 0)); n_ = con(m_, **kat((.300, 1.080, .680), (.10, -.12, .99), (.3, -.9, -.1), 0))
    def suma(p, t): k = tramo(t, .40, 2.35, .35, .30); p['viento'][0] += 1.35*k*(1 + .35*math.sin(TAU*t*1.1)); mas(p, respira=1.5*k, cola=(0, 12*k*math.sin(TAU*t*1.4), 0))
    return claves([(0, P0()), (.16, m_), (.27, n_), (.42, a), (1.25, a), (1.50, b), (2.25, b), (2.38, n_), (2.50, m_), (2.68, EV_(.30, cadera=(0, -.05, 0))), (2.78, P0()), (T_ORG, P0())], suma=suma)
def fx_orgullo(t, W, pos): u = (t - 1.58)/.62; return {'Destello0': (en_cab(W, pos, -.066, -.205, .455), rz(1.6*u), 1.45*nace(u, .30, .55))} if 0 < u < 1 else {}
T_BAI, T_PLA, T_REC = 2.00, .40, .46
def _planta(): return claves([(0, P0()), (T_PLA, p_baile(0.0))])
def _recoge(): return claves([(0, p_baile(0.0)), (.32, P0()), (T_REC, P0())])
def p_baile(t):
    """Baile de festival de verano: dos palmas para un lado, dos para el otro, un pasito y el pompón que no para."""
    T_ = T_BAI; f = t/T_*4; b = abs(math.sin(math.pi*f)); g = TAU*t/T_; s = suave(suave(.5 + .5*math.sin(g + .2)))*2 - 1; ab = .5 + .5*math.cos(TAU*t/T_*4); sg = {'D': 1, 'I': -1}
    def A(l): c = V(.300*s + sg[l]*(.090 + .16*ab), 1.480 + .10*b - .10*ab, .560); return palma(l, alc(l, c), (sg[l]*-.10 + .30*s, .86, .42), (-sg[l]*.95, -.05, .25), .10, 'T', polo=(1.0, -.4, -.3), pulgar=.2)
    return LI(cadera=(-.055*s, -.110 + .055*b, 0), giro=(4, 16*s, -4*s), torso=(5, 14*s, 7*s), cabeza=(-4 + 3*(1 - b), -10*s, -7*s), parpadoD=.22, parpadoI=.22, feliz=float(.28 < t/T_ < .72), sonrie=(1, 1), boca=4 + 6*b, manoD=A('D'), manoI=A('I'), pieD=pie(.090, .11*max(0, -s)*b, .060*s, 26*max(0, -s)*b + 8*b, 22), pieI=pie(-.090, .11*max(0, s)*b, -.060*s, 26*max(0, s)*b + 8*b, -22), colaF=(.8, 0, 0, 0), cola=(0, 30*math.sin(2*g), 0), orejaD=(-6*b, 0, 0), orejaI=(-6*b, 0, 0))
def fx_baile(t, W, pos):
    d = {}
    for i in range(3): u = (t/T_BAI + i/3) % 1.0; sg = 1 if i % 2 else -1; d[f'Nota{i}'] = (en_cab(W, pos, 0, 0, 0)*V(1, 0, 1) + V(sg*(.50 + .14*u) + .05*math.sin(TAU*u*1.5), 2.25 + .62*u, .05), rz(-.32*math.sin(TAU*u*1.5)), 1.35*nace(u, .16, .30))
    return d

# ------------------------------------------------------------------------------ cuando lo dejan solo
T_LAM = 3.60
def _lamer():
    """Se lame la zarpa y se la pasa por la mejilla, como todo gato limpio."""
    a = MI(torso=(6, -6, 0), cabeza=(17, -10, -4), parpadoD=.62, parpadoI=.62, boca=10, sonrie=(.3, .3), manoI=palma('I', V(-.080, 1.480, .610), (.45, .80, .30), (0, .25, -1), .30, 'C', polo=(1.0, -.9, .1))); b = con(a, cabeza=(16, 8, -15), manoI=palma('I', V(-.370, 1.760, .440), (.50, .75, -.35), (.25, -.35, -.9), .30, 'C', polo=(1.0, -.4, .2)), boca=0, parpadoI=.95, parpadoD=.70); b2 = con(b, cabeza=(20, 4, -19), manoI=palma('I', V(-.310, 1.620, .500), (.55, .70, -.35), (.25, -.35, -.9), .30, 'C', polo=(1.0, -.5, .2)), orejaI=(28, 10, 0)); f = MI(torso=(-2, 0, 0), cabeza=(-4, 0, -5), sonrie=(.7, .9), parpadoD=.45, parpadoI=.45, manoI=I_((.420, 1.120, .440), (.1, .7, .6), (0, -.5, .8), .3))
    def suma(p, t):
        for c in (.60, .95, 1.30): k = campana(t, c, .17); p['lengua'][0] += 1.3*k; p['lengua'][1] += .5*k; mas(p, cabeza=(-9*campana(t, c + .05, .17), 0, 0), boca=8*k)
        k = tramo(t, 2.80, 3.10, .06, .10); mas(p, cabeza=(0, 7*k*math.sin(TAU*t*8), 0))
    return media([(.46, a), (1.48, a), (1.72, b), (1.95, b2), (2.18, b), (2.42, b2), (2.70, f), (3.14, f)], T_LAM, suma=suma)
T_MOD = 3.80
def _moneda():
    """Tira su moneda a la suerte: la lanza con el pulgar, la caza, la tapa y espía. ¡Salió!"""
    H_ = lambda y=1.200, z=.600, n=(0, .95, -.25), ci=.45: palma('I', alc('I', V(-.180, y, z)), (.45, .25, .85), n, ci, 'R', polo=(1.0, -.8, -.2), pulgar=.6); TP = lambda y=0.0: dict(manoI=palma('I', V(-.050, 1.270, .620), (.55, .35, .75), (0, .97, -.2), .25, 'R', polo=(1.0, -.7, -.2)), manoD=palma('D', V(.030, 1.355 + y, .640), (-.55, .30 + y*2, .75), (0, -.97, .2), .15, 'R', polo=(1.0, -.6, -.2)))
    a = MI(cabeza=(9, -6, -4), torso=(3, 2, 0), manoI=H_(), parpadoD=.35, parpadoI=.35, sonrie=(.7, .3)); u = MI(cabeza=(-24, -4, 0), torso=(-4, 2, 0), manoI=H_(1.320), boca=4, parpadoD=0, parpadoI=0, sonrie=(.6, .4)); c = LI(cabeza=(12, 0, 0), torso=(5, 0, 0), parpadoD=.2, parpadoI=.2, orejaD=(-8, 0, 8), orejaI=(-8, 0, 8), **TP()); e = LI(cabeza=(14, 0, 6), torso=(7, 0, 0), parpadoD=.55, parpadoI=.05, cejaI=.2, **TP(.07)); f = LI(cabeza=(-6, 0, -5), torso=(-6, 0, 0), sonrie=(1, 1), feliz=1.0, boca=16, colaF=(1, 0, 0, 0), manoI=palma('I', alc('I', V(-.300, 1.560, .560)), (.10, .95, .25), (.1, -.2, 1), .45, 'T', polo=(1.0, -.6, -.2), pulgar=.8), manoD=puño('D', alc('D', (.480, 1.340, .400)), (-.3, .9, .2), (0, -.2, .95), 'T', polo=(1.0, -.6, -.3)))
    def suma(p, t): k = campana(t, .80, .07); mas(p, manoI=mm(0, .05*k, 0)); q = tramo(t, 2.72, 3.30, .08, .1); mas(p, cadera=(0, .030*q*abs(math.sin(TAU*t*2.4)), 0), cola=(0, 26*q*math.sin(TAU*t*4), 0))
    return gesto([(.40, a), (.74, con(a, manoI=H_(1.140))), (.84, u), (1.30, u), (1.42, c), (1.86, c), (2.06, e), (2.46, e), (2.68, f), (3.36, f)], T_MOD, suma=suma)
def fx_moneda(t, W, pos):
    m_ = lambda y=.045, z=.09: palma_c(W, pos, 'I', y, z)
    if .24 < t < .82: return {'Moneda': (m_(), W['ManoI'] @ rx(1.5), .72*suave((t - .24)/.10))}
    if .82 <= t < 1.40: u = (t - .82)/.58; return {'Moneda': (mz(fijo('mo', t, .82, m_()), m_(), u) + V(0, 1.55*4*u*(1 - u), 0), rx(TAU*5*u), .72)}
    if 1.40 <= t < 3.62: return {'Moneda': (m_(.05, .10), W['ManoI'] @ rx(1.5) if t < 2.5 else ry(.5*math.sin(6*t)), .72*(1 - suave((t - 3.44)/.14)))}
    return {}
T_PUL = 4.60
def _pule():
    """Saca la katana, le pasa el paño de punta a punta, se mira en la hoja, y la guarda sin mirar: ¡clac!"""
    k_ = kat((.300, 1.080, .480), (-.86, .34, .38), (.30, .92, -.20), 0); P_ = lambda u: dict(manoD=palma('D', (0, 0, 0), (0, 1, .3), (0, 0, -1), .55, 'R', polo=(1.0, -.6, -.3)))
    s0 = EV_(.32, torso=(3, 10, 0)); e = E_['e']; c0 = alc('I', V(-.300, 1.080, .480)); a_ = uni(V(.86, .34, .38)); f_ = V(-.30, .92, -.20); f_ = uni(f_ - a_*np.dot(f_, a_)); s_ = cruz(a_, f_)
    PT = lambda x: dict(manoD=palma('D', c0 + a_*x - f_*T.curva_hoja((x - T.GUARDA)/T.LARGO()) + V(0, -.020, .050), (-.35, .80, .30), (0, .10, -1), .45, 'R', polo=(1.0, -.6, -.2)))
    a = con(P0(), torso=(6, 0, 0), cabeza=(12, 10, 0), parpadoD=.45, parpadoI=.45, **k_); a = con(a, **PT(.24)); b = con(a, cabeza=(8, 22, 0), torso=(5, 8, 0), **PT(.84)); mi = con(P0(), torso=(-2, 0, 0), cabeza=(0, -4, 7), parpadoD=.2, parpadoI=.35, sonrie=(1, .6), manoD=EN_VAINA()['manoD'], **kat((.210, 1.300, .640), (-.10, .97, .20), (.80, 0, .60), 0)); pega(mi, 'D')
    def suma(p, t): k = tramo(t, 2.50, 3.20, .10, .10); mas(p, cabeza=(0, 0, 4*k*math.sin(TAU*(t - 2.5)*1.4)))
    return claves([(0, P0()), (.22, s0), (.52, a), (1.10, b), (1.34, a), (1.92, b), (2.10, con(b, cabeza=(8, 18, 4))), (2.48, mi), (3.20, mi), (3.42, con(P0(), torso=(4, -4, 0), manoD=EN_VAINA()['manoD'], **kat((.240, 1.180, .680), (-.80, .14, .58), (.55, -.20, .78), 0))), (3.64, EV_(.32, torso=(2, 10, 0), cabeza=(-4, -16, 0))), (3.98, EV_(.05, torso=(3, 10, 0), cabeza=(-4, -18, 0))), (4.06, EV_(0.0, cadera=(0, -.07, 0), torso=(5, 10, 0), cabeza=(-2, -18, 0))), (4.22, EV_(0.0, sonrie=(.9, .5), cabeza=(-4, -10, 0))), (T_PUL, P0())], suma=suma)
def fx_pule(t, W, pos):
    k = suave((t - .40)/.12)*(1 - suave((t - 2.14)/.12)); d = brillo(W, pos, t, 2.62, k=2.0, d=.45); d.update(brillo(W, pos, t, 4.05, x=-.05, k=1.6, d=.3))
    if k > .01: d['Pano'] = (palma_c(W, pos, 'D', .050, .06), W['ManoD'] @ rx(1.2), 1.0*k)
    return d
T_PET = 3.80
def _petalo():
    """Él: cae un pétalo grande. Lo mira venir, cierra los ojos, un solo corte, guarda la hoja… y recién al ¡clac! se parte en dos."""
    a = EV_(0.0, cabeza=(-14, 0, 0), torso=(0, 10, 0), parpadoD=.05, parpadoI=.05, sonrie=(.4, .4)); b = EV_(0.0, cadera=(0, -.170, 0), giro=(8, 14, 0), torso=(10, 12, 0), cabeza=(0, 0, 0), parpadoD=.98, parpadoI=.98, pieI=pie(-.080, 0, .230, 0, -8)); b1 = EV_(.32, cadera=(0, -.170, .02), giro=(8, 10, 0), torso=(8, 6, 0), parpadoD=.3, parpadoI=.3, cenoD=10, cenoI=10, pieI=pie(-.080, 0, .230, 0, -8))
    g = con(P0(), cadera=(0, -.160, .060), giro=(5, 0, 0), torso=(4, -16, 0), cabeza=(0, 0, 0), parpadoD=.1, parpadoI=.1, cenoD=10, cenoI=10, pieI=pie(-.080, 0, .230, 0, -8), manoD=palma('D', alc('D', (.540, 1.020, -.020)), (.5, -.1, -.8), (.2, -.9, 0), .3, 'T'), **kat((.420, 1.440, .640), (.42, .20, .88), (.86, .20, -.46), 0)); s = con(g, torso=(2, -30, 0), **kat((.660, 1.500, .300), (.94, .30, .05), (.2, -.2, -.95), 0))
    z = EV_(.30, cadera=(0, -.10, 0), torso=(4, 10, 0), parpadoD=.9, parpadoI=.9); z1 = EV_(.04, cadera=(0, -.10, 0), torso=(4, 10, 0), parpadoD=.9, parpadoI=.9); z2 = EV_(0.0, cadera=(0, -.12, 0), torso=(6, 10, 0), parpadoD=.9, parpadoI=.9); f = EV_(0.0, cabeza=(-2, 0, 5), sonrie=(1, .7), parpadoD=.2, parpadoI=.3)
    return claves([(0, P0()), (.34, a), (1.00, a), (1.26, b), (1.50, b), (1.58, b1), (1.66, g), (1.74, s), (2.04, s), (2.24, con(P0(), cadera=(0, -.10, 0), torso=(4, -4, 0), parpadoD=.6, parpadoI=.6, manoD=EN_VAINA()['manoD'], **kat((.240, 1.180, .680), (-.80, .14, .58), (.55, -.20, .78), 0))), (2.44, z), (2.78, z1), (2.86, z2), (3.00, z2), (3.22, f), (3.56, f), (T_PET, P0())])
def fx_petalo(t, W, pos):
    if not .15 < t < 3.75: return {}
    c = lambda t: V(.10 + .16*math.sin(t*2.6 + .6), 3.05 - .92*(t - .15) if t < 1.66 else 1.66 - .30*(t - 1.66), .98); k = suave((t - .15)/.2)*(1 - suave((t - 3.50)/.22)); R = giro(20*math.sin(t*2.6), 0, 26*math.cos(t*2.6))
    if t < 2.86: return junta({'PetaloG': (c(t), R, 1.6*k)}, brillo(W, pos, t, 1.60, k=1.5), brillo(W, pos, t, 2.84, x=-.05, k=1.7, d=.3))
    u = t - 2.86; x = c(2.86); return junta({'PetaloM' + l: (x + V(sg*(.34*u + .02*math.sin(7*u)), -.52*u - .20*u*u, 0), giro(0, 120*u*sg, -sg*70*u) @ R, 1.6*k) for l, sg in (('D', 1), ('I', -1))}, brillo(W, pos, t, 2.84, x=-.05, k=1.7, d=.3))
T_TE = 4.40
def _te():
    """Ella: un té con las dos zarpas. Lo sopla, toma un sorbo, y se le van los ojos para arriba de lo rico."""
    A = lambda y=1.180, z=.560, x=0.0: dict(manoD=palma('D', V(.118 + x, y - .02, z), (-.20, .45, .87), (-1, .05, 0), .25, 'R', polo=(1.0, -.7, -.3)), manoI=palma('I', V(-.118 + x, y - .02, z), (.20, .45, .87), (1, .05, 0), .25, 'R', polo=(1.0, -.7, -.3)))
    a = LI(cabeza=(10, 0, 0), torso=(3, 0, 0), parpadoD=.35, parpadoI=.35, sonrie=(.5, .5), **A()); b = con(a, cabeza=(12, 0, -4), boca=5, sonrie=(-.6, -.6), **A(1.300, .600)); s = LI(cabeza=(-6, 0, 0), torso=(-3, 0, 0), parpadoD=1, parpadoI=1, boca=6, **A(1.500, .650)); f = LI(cabeza=(-6, 0, 8), torso=(-2, 0, -2), feliz=1.0, rubor=.9, sonrie=(1, 1), boca=5, colaF=(1, 0, 0, 0), **A(1.160, .540))
    def suma(p, t): k = tramo(t, 1.02, 1.56, .08, .08); mas(p, nariz=3*k*math.sin(TAU*t*9), respira=1.3*k); q = tramo(t, 2.84, 3.70, .1, .1); mas(p, cabeza=(0, 0, 6*q*math.sin(TAU*(t - 2.84)*1.2)), cola=(0, 26*q*math.sin(TAU*t*2.6), 0))
    return gesto([(.42, a), (.86, a), (1.04, b), (1.56, b), (1.86, s), (2.50, s), (2.80, f), (3.76, f)], T_TE, suma=suma)
def fx_te(t, W, pos):
    k = suave((t - .30)/.14)*(1 - suave((t - 3.92)/.14))
    if k < .01: return {}
    x = (palma_c(W, pos, 'D', .035, .05) + palma_c(W, pos, 'I', .035, .05))/2 + V(0, .045, .03); an = 34*tramo(t, 1.86, 2.50, .16, .16); d = {'Te': (x, giro(-an, 0, 0), 1.75*k)}
    for i in range(3): u = (t*.8 + i/3) % 1.0; d[f'Vapor{i}'] = (x + V(.035*math.sin(TAU*u + 2*i), (.13 + .32*u), .02), I3, 1.2*k*nace(u, .3, .5)*(1 - .9*tramo(t, 1.8, 2.6, .1, .1)))
    return d
T_ESTI = 3.20
def _estira():
    """Un bostezo gigante con estirón: se le ve hasta la última muela."""
    a = LI(cadera=(0, -.050, 0), torso=(6, 0, 0), cabeza=(6, 0, 0), manoD=puño('D', V(.340, 1.300, .280), (-.2, .4, -.9), (-.1, .9, .2), 'T'), manoI=puño('I', V(-.340, 1.300, .280), (.2, .4, -.9), (.1, .9, .2), 'T'), parpadoD=.7, parpadoI=.7, boca=10); g = LI(cadera=(0, .030, .040), giro=(-6, 0, 0), torso=(-18, 0, 0), cabeza=(-20, 0, -6), pieD=pie(.050, 0, -.030, 22, 20), pieI=pie(-.070, 0, .060, 22, -22), manoD=puño('D', alc('D', (.720, 1.560, -.080)), (-.2, .1, -.95), (.1, .97, .1), 'T', polo=(1.0, -.1, -.3)), manoI=puño('I', alc('I', (-.720, 1.600, -.060)), (.2, .1, -.95), (-.1, .97, .1), 'T', polo=(1.0, -.1, -.3)), parpadoD=1, parpadoI=1, boca=44, lengua=(.5, -.4), sonrie=(0, 0), orejaD=(-6, 30, 0), orejaI=(-6, 30, 0), colaF=(.25, 0, 0, .35), cola=(6, 0, -20)); r = LI(cadera=(0, -.060, 0), torso=(8, 0, 0), cabeza=(10, 0, 4), parpadoD=.70, parpadoI=.60, sonrie=(.5, .5))
    def suma(p, t): k = tramo(t, .95, 1.80, .10, .10); w = math.sin(TAU*t*13); mas(p, manoD=mm(0, .010*k*w, 0), manoI=mm(0, -.010*k*w, 0), cabeza=(0, 0, 1.2*k*w), torso=(0, 0, .8*k*w)); q = tramo(t, 2.15, 2.62, .08, .08); mas(p, boca=7*q*max(0, math.sin(TAU*t*3.6)), lengua=(.5*q*max(0, math.sin(TAU*t*3.6)), 0))
    return gesto([(.48, a), (.92, g), (1.82, con(g, cabeza=(-22, 0, 5))), (2.14, r), (2.66, r)], T_ESTI, suma=suma)

# ------------------------------------------------------------------------------ sentarse y dormir
def SEN(**k):
    """Sentado derecho, como en el dojo: las manos sobre los muslos, la vaina a un lado y el rabito asomado."""
    pa = lambda l: palma(l, V((1 if l == 'D' else -1)*.170, .400, .300), ((-.25 if l == 'D' else .25), -.20, .95), (0, -1, -.10), .10, 'R', polo=(1.0, .1, -.4), pulgar=.1)
    return LI(**{**dict(cadera=(0, -.560, -.130), giro=(-4, 0, 0), torso=(4, 0, 0), cabeza=(-1, 0, 0), pieD=pie(.120, 0, .200, 0, 26), pieI=pie(-.120, 0, .200, 0, -26), manoD=pa('D'), manoI=pa('I'), colaF=(.5, 0, 0, 0), sonrie=(.4, .4), parpadoD=.18, parpadoI=.18, tela=(.2, 88)), **k})
T_SEN, T_SENL, T_PAR_ = 1.10, 5.0, .95
AG = lambda **k: LI(**{**dict(cadera=(0, -.260, -.060), giro=(10, 0, 0), torso=(20, 0, 0), cabeza=(2, 0, 0), pieD=pie(.110, 0, .110, 0, 24), pieI=pie(-.110, 0, .110, 0, -24), manoD=palma('D', V(.330, .640, .420), (.1, -.5, .85), (0, -1, 0), .1), manoI=palma('I', V(-.330, .640, .420), (-.1, -.5, .85), (0, -1, 0), .1), colaF=(.6, 0, 0, 0)), **k})
def _sienta(): return claves([(0, P0()), (.36, AG()), (.68, SEN(cadera=(0, -.585, -.130), torso=(11, 0, 0), cabeza=(5, 0, 0))), (.88, SEN(torso=(3, 0, 0))), (T_SEN, p_sentado(0.0))])
def p_sentado(t):
    """Medita. Un ojo se abre a ver si alguien lo mira, y se vuelve a cerrar."""
    T_ = T_SENL; b = aire(t, T_/2); s = seno(t, T_); p = SEN(parpadoD=.97, parpadoI=.97); o = tramo(t, 2.55, 3.65, .16, .20); mas(p, torso=(-1.8*b, 0, .5*s), cabeza=(-1.0*b, 7*o, 1.5*s + 3*o), respira=1.5*b, parpadoI=-.80*o, mirada=(9*o, 0), sonrie=(.1*o, .5*o), cejaI=.12*o, cola=(0, 14*campana(t, 1.5, .3) + 14*campana(t, 4.2, .3), 0), orejaI=(0, 0, 22*campana(t, 2.35, .15)), orejaD=(0, 0, 20*campana(t, .5, .15))); return p
T_DUE, T_DOR, T_DES = 2.20, 4.0, .90
def DOR(**k):
    """Hecho un pan: el pecho sobre las patas y la cabeza en los brazos."""
    br = lambda l: palma(l, V((1 if l == 'D' else -1)*.200, .080, el(.610, .590)), ((-.55 if l == 'D' else .55), 0, .83), (0, -1, 0), .25, 'R', polo=(1.0, .3, -.3)); return SEN(**{**dict(cadera=(0, -.600, -.140), giro=(8, 0, 0), torso=(52, 0, 0), cabeza=(17, 14, 15), pieD=pie(.170, 0, .160, 0, 34), pieI=pie(-.170, 0, .160, 0, -34), manoD=br('D'), manoI=br('I'), parpadoD=1, parpadoI=1, sonrie=(.5, .5), boca=2, orejaD=(6, 14, 0), orejaI=(6, 14, 0)), **k})
def _duerme(): a = SEN(cabeza=(12, 4, -6), parpadoD=.78, parpadoI=.72); return claves([(0, p_sentado(0.0)), (.50, a), (.85, SEN(cabeza=(24, 5, -10), parpadoD=.96, parpadoI=.96, torso=(18, 0, -3))), (1.00, SEN(cabeza=(2, -4, -2), parpadoD=.10, parpadoI=.10, cejaD=.1, cejaI=.1)), (1.28, a), (1.75, DOR(torso=(40, 0, 0), cabeza=(14, 8, 8), parpadoD=.9, parpadoI=.9)), (T_DUE, p_dormido(0.0))])
def p_dormido(t): T_ = T_DOR; b = aire(t, T_/2, .45); p = DOR(); mas(p, torso=(-2.6*b, 0, 0), cabeza=(-1.0*b, 0, 1.0*b), respira=2.4*b, boca=4*b, orejaD=(0, 0, 24*campana(t, 2.6, .14)), cola=(0, 0, 10*campana(t, 3.2, .3))); return p
def fx_dormido(t, W, pos): return {f'Zeta{i}': (en_cab(W, pos, .34, .30, .30) + V(.30*u + .07*math.sin(TAU*u), .85*u, .08), rz(-.35*math.sin(TAU*u)), nace(u, .2, .4)*(1.1 + 1.4*u)) for i in range(3) for u in ((t/T_DOR*2 + i/3) % 1.0,)}
def _despierta():
    """Se despierta de un salto, mira para los dos lados y se vuelve a sentar con toda la dignidad que le queda."""
    z = SEN(raiz=(0, .100, 0), torso=(-2, 0, 0), cabeza=(-8, -8, 0), parpadoD=-.12, parpadoI=-.12, cejaD=.3, cejaI=.3, eriza=1.0, pupila=.002, boca=16, orejaD=(-10, -4, 0), orejaI=(-10, -4, 0), colaF=(1, 0, 0, 0)); y = con(z, raiz=(0, 0, 0)); return claves([(0, p_dormido(0.0)), (.13, z), (.24, con(y, cabeza=(-4, 18, 0), boca=8)), (.46, con(y, cabeza=(-4, -18, 0), boca=6)), (.68, SEN(cabeza=(-6, 0, 0), parpadoD=.5, parpadoI=.5)), (T_DES, p_sentado(0.0))])
def fx_despierta(t, W, pos): return polvo(t, .20, V(0, .05, .02), 6, .8, .40, base=0, abre=.6)
def _para(): return claves([(0, p_sentado(0.0)), (.22, SEN(torso=(20, 0, 0), cadera=(0, -.520, -.080))), (.44, AG()), (.74, P0()), (T_PAR_, P0())])

def clips():
    II = ('I', 'I')
    return [('Saludo', T_SAL_, _saludo(), None, 30, II), ('Risa', T_RIS, _risa(), fx_risa, 30, II), ('Enojo', T_ENO, _enojo(), fx_enojo, 30, II), ('Tristeza', T_TRI, _tristeza(), fx_tristeza, 30, II), ('Sorpresa', T_SOR, _sorpresa(), fx_sorpresa, 60, II), ('Carino', T_CAR, _carino(), fx_carino, 30, II), ('Orgullo', T_ORG, _orgullo(), fx_orgullo, 30, II), ('Baile_loop', T_BAI, p_baile, fx_baile, 30, '-'), ('Planta', T_PLA, _planta(), None, 30, ('I', '-')), ('Recoge', T_REC, _recoge(), None, 30, ('-', 'I')),
            ('Se_lame', T_LAM, _lamer(), None, 30, II), ('Moneda', T_MOD, _moneda(), fx_moneda, 30, II), ('Pule', T_PUL, _pule(), fx_pule, 30, II), ('Te', T_TE, _te(), fx_te, 30, II) if ELLA else ('Petalo', T_PET, _petalo(), fx_petalo, 60, II), ('Se_estira', T_ESTI, _estira(), None, 30, II), ('Se_sienta', T_SEN, _sienta(), None, 30, ('I', '-')), ('Sentado_loop', T_SENL, p_sentado, None, 30, '-'), ('Se_para', T_PAR_, _para(), None, 30, ('-', 'I')), ('Se_duerme', T_DUE, _duerme(), None, 30, '-'), ('Dormido_loop', T_DOR, p_dormido, fx_dormido, 30, '-'), ('Despierta', T_DES, _despierta(), fx_despierta, 30, '-')]
