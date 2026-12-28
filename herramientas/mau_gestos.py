"""El Mau egipcio jugable, él y ella, cuando no pelea: las emociones y lo que hace si lo dejan solo.

Cuando necesita las dos manos clava el arco en el suelo, a su izquierda, y después lo recoge. Los nombres y los segundos de las emociones son los de los Maine Coon, para
que el juego las dispare igual. Lo suyo: afina la cuerda del arco de oído, juega con una pluma (él) o se le posa un escarabajo (ella), y se sienta como las estatuas.
"""
from mau_pelea import *
import mau_clips as C

PL = (*el((.690, .862, .395), (.645, .862, .395)), .06, 1, -.03, -.34, 0, .94)                                          # donde queda el arco clavado
def D_(c, d=(.30, .30, .92), n=(0, -.6, .8), ci=.12, w='R', polo=(1.0, -.6, -.4), pu=.1): return palma('D', alc('D', c), d, n, ci, w, polo=polo, pulgar=pu)
def P1(**k): return con(P0(), **{**dict(arcL=(0, *PL)), **k})
def _clava(**k): return con(P0(), **{**al_lado(PL[0] - AL_LADO['Q'][0], PL[1] - AL_LADO['Q'][1], PL[2] - AL_LADO['Q'][2]), 'arcL': (1, *PL), **k})
def LI(**k): return con(P0(), **{**dict(manoD=SUELTA_D, manoI=SUELTA_I, arcL=(1, *PL)), **k})                            # las dos manos libres, el arco clavado
def gesto(K, T, suma=None, entra=.28, sale=.32, **k): return claves([(0, P1()), (entra*.50, _clava(torso=(4, -2, 3))), (entra, LI())] + K + [(T - sale, LI()), (T - sale*.50, _clava(torso=(4, -2, 3))), (T, P1())], suma=suma, **k)
def corazones(t, t0, c, n=3, dura=1.0, e=1.0): return {f'Corazon{i}': (np.asarray(c, float) + V(.16*(i - 1) + .05*math.sin(6*u + i), .08 + .50*u, .05*i), ry(.6*math.sin(4*u + i)), e*nace(u, .15, .3)*(1.15 - .2*i)) for i in range(n) for u in ((t - t0 - .15*i)/dura,) if 0 < u < 1}
def cintura(): return palma('I', V(-.395, .985, .090), (.45, -.25, .85), (.88, .05, -.42), .60, 'T', polo=(1.0, .10, -.75))

# ------------------------------------------------------------------------------ emociones
T_SAL_ = 1.90
def _saludo():
    """Levanta la mano, saluda con los dedos abiertos y guiña un ojo."""
    s = con(P0(), cadera=el((.020, -.020, 0), (-.020, -.020, 0)), giro=el((0, -4, -2), (0, -2, 3)), torso=el((-4, 4, 7), (-3, 2, -6)), cabeza=el((-6, 0, 9), (-5, 0, -10)), manoI=I_((.660, 1.590, .270), (.10, 1, .05), (0, 0, 1), .05, 'T', polo=(1.0, -.7, -.3)), sonrie=(.7, 1), boca=8, parpB=(.5, .5), cejaI=.16, colaF=(.6, 0, 0, 0), orejaI=(0, 8, 0)); g = con(s, parpadoI=1, parpB=(.6, 1), cabeza=el((-4, 0, 13), (-4, 0, -14)), sonrie=(.8, 1), boca=5)
    def suma(p, t):
        k = tramo(t, .28, 1.50, .10, .14); w = math.sin(TAU*(t - .28)*2.6)*k; q = p['manoI']; R = rz(math.radians(24*w)); q[3:6], q[6:9] = R @ q[3:6], R @ q[6:9]; q[0] -= .070*w; p['cola'][1] += 12*math.sin(TAU*t*1.3)*k
    return claves([(0, P0()), (.26, s), (.70, s), (.80, g), (1.12, g), (1.24, s), (1.50, s), (T_SAL_, P0())], suma=suma)
T_RIS = 2.40
def _risa():
    """Se ríe con todo el cuerpo: la cabeza atrás y la mano en la panza. Ella primero se tapa la boca."""
    a = con(P0(), cadera=(0, -.060, 0), giro=(2, 0, 0), torso=(-9, 0, 2), cabeza=(-17, 0, -3), boca=30, sonrie=(1, 1), feliz=1.0, cejaD=.2, cejaI=.2, manoI=palma('I', V(-.080, 1.010, .400), (.95, .10, .15), (0, 0, -1), .15, 'T'), colaF=(.4, 0, 0, 0), orejaD=(-4, 10, 0), orejaI=(-4, 10, 0)); b = con(a, torso=(15, 0, -2), cabeza=(9, 0, 4), cadera=(0, -.110, 0)); c = con(P0(), torso=(2, 0, 3), cabeza=(4, -6, 6), feliz=1.0, sonrie=(1, 1), boca=6, manoI=palma('I', V(-.215, 1.660, .480), (.45, .85, -.2), (.3, 0, -1), .5, 'C', polo=(1.0, -.6, -.2)))
    d = con(P0(), torso=(-2, 0, -2), cabeza=(-2, 0, -3), boca=18, sonrie=(1, 1), feliz=1.0, manoI=palma('I', V(-.060, 1.560, .620), (.80, .58, .10), (0, .1, -1), .10, 'C', polo=(1.0, -.7, -.1)))
    def suma(p, t): k = tramo(t, .22, 1.78, .10, .20); w = math.sin(TAU*t*5.6); mas(p, boca=11*k*w, cadera=(0, .018*k*w, 0), torso=(2.4*k*math.sin(TAU*t*5.6 - .7), 0, 0), cabeza=(2.8*k*math.sin(TAU*t*5.6 - 1.1), 0, 0), respira=1.0*k*w, manoD=mm(0, .014*k*w, 0)); p['cola'][1] += 10*math.sin(TAU*t*2.2)*k
    return claves([(0, P0()), (.24, a), (.80, a), (1.10, b), (1.50, a), (1.78, a), (2.00, c), (2.16, con(c, cabeza=(4, -6, 8))), (T_RIS, P0())] if not ELLA else [(0, P0()), (.26, d), (.74, d), (.96, a), (1.40, a), (1.62, b), (1.80, b), (2.02, c), (2.16, con(c, cabeza=(4, -6, 8))), (T_RIS, P0())], suma=suma)
def fx_risa(t, W, pos):
    d = {}
    for i, (t0, sg) in enumerate(((.55, 1), (.95, -1), (1.40, 1))):
        u = (t - t0)/.55
        if 0 < u < 1: d[f'Gota{i}'] = (en_cab(W, pos, sg*.27, .10, .33) + V(sg*.42*u, .30*u - 1.05*u*u, .10*u), rz(-sg*(.9 - 1.9*u)), .80*nace(u, .12, .3))
    return d
T_ENO = 2.20
def _enojo():
    """Se pica: dos pisotones, la cola como látigo, los pelos parados y el puño arriba."""
    b0 = dict(cenoD=17, cenoI=17, parpadoD=.30, parpadoI=.30, parpB=(.4, .4), grune=(1, 1), sonrie=(-.4, -.4), orejaD=(-12, 24, -18), orejaI=(-12, 24, -18), eriza=1.0); P_ = lambda y=0.0, z=.40: puño('I', alc('I', (-.540, 1.400 + y, z)), (.25, .35, -.90), (-.05, .92, .35), 'T', polo=(1.0, -.8, -.3))
    a = con(P0(), cadera=(0, -.055, 0), giro=(3, 4, 0), torso=(8, 0, 0), cabeza=(5, 0, 0), boca=10, manoI=P_(), **b0); p1 = con(a, cadera=(.030, -.030, 0), torso=(3, 0, 5), manoI=P_(.08), pieI=pie(-.060, .170, .110, 0, -20, -8), cabeza=(0, 0, 0)); p2 = con(a, cadera=(-.020, -.125, 0), torso=(13, 0, -2), cabeza=(8, 0, 0), manoI=P_(-.14), boca=20); r = con(a, torso=(-4, 0, 0), cabeza=(-9, 0, 0), boca=30, manoI=P_(.04))
    def suma(p, t): k = tramo(t, .20, 1.90, .15, .2); p['cola'][1] += 34*math.sin(TAU*t*2.5)*k; p['cola'][2] += 18*math.sin(TAU*t*2.5 - .8)*k; q = tramo(t, 1.22, 1.78, .06, .1); mas(p, cabeza=(1.6*q*math.sin(TAU*t*15), 0, 1.4*q*math.sin(TAU*t*12)), boca=2*q*math.sin(TAU*t*17), manoI=mm(0, .03*q*math.sin(TAU*t*9), 0))
    return claves([(0, P0()), (.20, a), (.38, p1), (.50, p2), (.66, con(p2, cadera=(0, -.09, 0))), (.82, p1), (.94, p2), (1.10, con(p2, cadera=(0, -.10, 0))), (1.24, r), (1.74, r), (T_ENO, P0())], suma=suma)
def fx_enojo(t, W, pos):
    c = V(-.26, .05, .20); d = junta(polvo(t, .495, c, 4, .70, .40, base=0, abre=.5), polvo(t, .935, c, 4, .70, .40, base=4, abre=.5)); u = (t - .28)/1.62
    if 0 < u < 1: d['Vena'] = (en_cab(W, pos, -.30, .50, .10), ry(-.25), nace(u, .10, .10)*(1.55 + .28*math.sin(TAU*t*3.2)))
    return d
T_TRI = 3.60
def _tristeza():
    """Se le cae el mundo: las orejas abajo, el labio que tiembla, y su nubecita encima."""
    a = con(P0(), cadera=(0, -.110, -.030), giro=(6, 0, 0), torso=(17, 0, 0), cabeza=(20, 0, -5), parpadoD=.30, parpadoI=.30, cenoD=-17, cenoI=-17, cejaD=.16, cejaI=.16, pupila=1.15, sonrie=(-1, -1), orejaD=(14, 42, 0), orejaI=(14, 42, 0), manoI=mano(alc('I', (-.535, .800, .170)), (.2, .1, .97), (-.05, -.98, .1), .3, 'T', polo=(1.0, -.2, -.7)), colaF=(0, 1, 0, 0), cola=(0, 0, 0), **al_lado(0, -.06, .02, alto=(.16, 1, .06))); b = con(a, cabeza=(7, -4, -8), torso=(12, 0, 0), parpadoD=.16, parpadoI=.16); c = con(a, cabeza=(25, 4, 5), torso=(21, 0, 0), parpadoD=.85, parpadoI=.85)
    def suma(p, t): q = tramo(t, .75, 2.75, .2, .2); mas(p, boca=2.2*q*max(0, math.sin(TAU*t*6.5)), nariz=-4*q*campana(t, 2.05, .10)); h = tramo(t, 1.95, 2.15, .05, .08); mas(p, torso=(-5*h, 0, 0), respira=1.6*h)
    return claves([(0, P0()), (.42, a), (1.05, a), (1.40, b), (2.10, b), (2.45, c), (2.95, c), (T_TRI, P0())], suma=suma)
def fx_tristeza(t, W, pos):
    d = {}; k = tramo(t, .35, 3.05, .30, .25); c = en_cab(W, pos, 0, 0, 0)*V(1, 0, 1) + V(.06, 2.74 + .03*math.sin(TAU*t*.7), .02)
    if k > .01:
        d['Nube'] = (c, I3, 1.65*k)
        for i in range(6): u = (t*1.55 + i/6*1.0 + .37*i) % 1.0; d[f'Lluvia{i}'] = (c + V(-.27 + .108*i, -.10 - 1.25*u, .10*math.sin(i*2.4)), I3, 1.15*k*nace(u, .12, .18))
    for i, (t0, sg) in enumerate(((1.10, 1), (1.85, -1), (2.40, 1))):
        u = (t - t0)/.95; x0 = V(sg*.185, -.055, .330)
        if 0 < u < 1: d[f'Gota{i}'] = (en_cab(W, pos, x0[0], x0[1] - .16*min(1, u*1.7), x0[2] + .03*min(1, u*1.7)) - V(0, 1.7*max(0, u - .58)**2*3, 0), I3, .62*nace(u, .25, .12))
    return d
T_SOR = 1.60
def _sorpresa():
    """¡! Salta para atrás con la cola hecha un escobillón. Después hace como que no pasó nada."""
    a = con(P0(), raiz=(0, .140, -.050), cadera=(0, .030, 0), giro=(-6, 0, 0), torso=(-9, 0, 0), cabeza=(-5, 0, 0), boca=26, parpadoD=-.14, parpadoI=-.14, cenoD=-9, cenoI=-9, cejaD=.32, cejaI=.32, sonrie=(-.3, -.3), pupila=.002, eriza=1.0, colaF=(1, 0, 0, 0), pieD=pie(.110, .070, -.020, 0, 26, 30), pieI=pie(-.110, .100, .060, 0, -26, 24), manoI=I_((.740, 1.400, .260), (.45, .75, .35), (-.2, 0, 1), -.02, 'T'), orejaD=(-10, -6, 0), orejaI=(-10, -6, 0), **B_((.660, 1.240, .240), (.3, 0, .95), (.34, .93, .05), w='T')); b = con(a, raiz=(0, 0, -.050), cadera=(0, -.130, -.030), torso=(2, 0, 0), pieD=pie(.110, 0, -.060, 0, 26), pieI=pie(-.110, 0, .060, 0, -26)); c = con(b, cadera=(0, -.075, -.030), torso=(-4, 0, 0), boca=16); d = con(P0(), torso=(5, 0, 0), cabeza=(8, -16, 0), parpadoD=.75, parpadoI=.75, boca=7, sonrie=(.2, -.1), manoI=palma('I', V(-.110, 1.200, .400), (.95, .10, .1), (0, 0, -1), .1, 'T'))
    def suma(p, t): k = tramo(t, .22, .86, .05, .15); mas(p, cabeza=(0, 1.2*k*math.sin(TAU*t*17), 0), torso=(0, 1.0*k*math.sin(TAU*t*17 + 1), 0))
    return claves([(0, P0()), (.10, a), (.18, con(a, raiz=(0, .150, -.050))), (.29, b), (.40, c), (.84, c), (1.06, d), (1.26, d), (T_SOR, P0())], suma=suma)
def fx_sorpresa(t, W, pos): u = (t - .07)/.95; return {'Admira': (en_cab(W, pos, -.02, .74 + .10*math.sin(math.pi*min(1, u*3)), .05), rz(.10), nace(u, .10, .2)*(1.45 + .55*campana(u, .10, .10)))} if 0 < u < 1 else {}
T_CAR = 3.40
def _carino():
    """Clava el arco, amasa el aire con las dos zarpas y ronronea."""
    A = lambda l, y, z, ci: palma(l, V((1 if l == 'D' else -1)*.170, 1.080 + y, .560*KB + z), (0, .35, .94), (0, -1, .35), ci, 'T', polo=(1.0, -.6, -.4)); a = LI(cadera=(0, -.070, 0), giro=(2, 0, 0), torso=(5, 0, 0), cabeza=(-3, 0, -8), feliz=1.0, sonrie=(1, 1), rubor=1.0, manoD=A('D', 0, 0, .3), manoI=A('I', 0, 0, .3), colaF=(1, 0, 0, 0), orejaD=(4, 12, 0), orejaI=(4, 12, 0)); fin = LI(cabeza=(-2, 0, 4), sonrie=(.6, 1), rubor=.6)
    def suma(p, t):
        k = tramo(t, .50, 2.86, .20, .20); a_ = TAU*(t - .50)*1.45; s = math.sin(a_)
        for l, w in (('D', s), ('I', -s)): mas(p, **{'mano' + l: (0, -.075*k*w, .035*k*w, *[0]*6, .34*k*w, *[0]*6, .2*k*w)})
        mas(p, cadera=(.022*k*s, .010*k*abs(s), 0), torso=(0, 4*k*s, -3.0*k*s), cabeza=(1.5*k*math.cos(2*a_), 0, 6*k*math.sin(a_*.5)), cola=(0, 10*k*math.sin(a_*.5), 22*k*math.sin(a_*.5 + .6)), respira=.9*k*math.sin(TAU*t*9))
    return gesto([(.54, a), (2.78, con(a, cabeza=(-6, 0, 7))), (2.94, fin)], T_CAR, suma=suma)
def fx_carino(t, W, pos): c = en_cab(W, pos, 0, .46, .10); return junta({}, *[corazones(t, t0, c + V(dx, 0, 0), 3, 1.0, .95) for t0, dx in ((.75, .10), (2.00, -.10))])
T_ORG = 2.90
def _orgullo():
    """La pose de los retratos: el arco por delante, una mano en la cintura y la capa al viento."""
    a = con(P0(), cadera=el((.040, -.010, 0), (-.050, -.010, 0)), giro=el((-2, -12, -3), (-2, -14, 4)), torso=el((-10, -6, 5), (-9, -6, -6)), cabeza=el((-9, -20, -3), (-8, -20, 4)), pieD=pie(.060, 0, -.060, 0, 22), pieI=pie(-.110, 0, .200, 0, -26), manoI=cintura(), **al_lado(.030, .06, .06, alto=(.20, .97, 0)), sonrie=(.35, 1), parpadoD=.32, parpadoI=.26, cejaI=.14, colaF=(.3, 0, 0, 0)); b = con(a, cabeza=el((-8, 10, 3), (-7, 10, -4)), sonrie=(.8, 1), boca=3, grune=(0, .55), parpadoD=.34, parpadoI=.20)
    def suma(p, t): k = tramo(t, .35, 2.45, .35, .30); p['viento'][0] += 1.35*k*(1 + .35*math.sin(TAU*t*1.1)); mas(p, respira=1.5*k, cola=(0, 8*k*math.sin(TAU*t*.7), 10*k*math.sin(TAU*t*.7 + 1)))
    return claves([(0, P0()), (.36, a), (1.25, a), (1.50, b), (2.35, b), (T_ORG, P0())], suma=suma)
def fx_orgullo(t, W, pos): u = (t - 1.58)/.62; return {'Destello0': (en_cab(W, pos, -.066, -.205, .455), rz(1.6*u), 1.45*nace(u, .30, .55))} if 0 < u < 1 else {}
T_BAI, T_PLA, T_REC = 2.00, .40, .46
def _planta(): return claves([(0, P1()), (.14, _clava(torso=(6, -2, 3))), (.28, LI(cadera=(0, -.075, 0), torso=(5, 0, 0))), (T_PLA, p_baile(0.0))])
def _recoge(): return claves([(0, p_baile(0.0)), (.16, LI(cadera=(0, -.075, 0), torso=(4, 0, 0))), (.32, _clava(torso=(6, -2, 3))), (T_REC, P1())])
def p_baile(t):
    """Baila como en las pinturas de las pirámides: una palma adelante, la otra atrás, las rodillas dobladas y la cabeza que va y viene. A la mitad se da vuelta para el otro lado."""
    T_ = T_BAI; f = t/T_*4; b = abs(math.sin(math.pi*f)); g = TAU*t/T_; w = suave(suave(.5 + .5*math.sin(g + .25))); s = 2*w - 1; q = math.sin(2*g*2 + .4); sg = {'D': 1, 'I': -1}
    def A(l):
        u = w if l == 'D' else 1 - w; ad, at = V(sg[l]*.480, 1.560, .420), V(sg[l]*.640, .990, -.020); c = mz(at, ad, u); d = mz(V(sg[l]*.95, .05, -.25), V(sg[l]*.55, .30, .80), u); n = mz(V(0, -1, 0), V(sg[l]*.3, .95, -.1), u) if u > .5 else mz(V(0, -1, 0), V(sg[l]*.9, .35, 0), 2*u); return palma(l, alc(l, c), d, n, .02, 'T', polo=mz(V(1.0, -.2, -.5), V(1.0, -.9, 0), u), pulgar=.6)
    p = LI(cadera=(.050*s, -.120 + .055*b, 0), giro=(2, 24*s, 3*s), torso=(-2, 10*s, -5*s), cabeza=(-2 + 3*(1 - b), 40*s, 0), feliz=float(.30 < t/T_ < .70), parpadoD=.18, parpadoI=.18, sonrie=(1, 1), boca=5 + 7*b, manoD=A('D'), manoI=A('I'), pieD=pie(.110, 0, .060*s, 24*max(0, s)*b, 26), pieI=pie(-.110, 0, -.060*s, 24*max(0, -s)*b, -26), colaF=(.75, 0, 0, 0), cola=(0, 24*s, 26*math.sin(g - .8)), orejaD=(-6*b, 0, 0), orejaI=(-6*b, 0, 0), asoma=(.045*q, 0)); return p
def fx_baile(t, W, pos):
    d = {}
    for i in range(3): u = (t/T_BAI + i/3) % 1.0; sg = 1 if i % 2 else -1; d[f'Nota{i}'] = (en_cab(W, pos, 0, 0, 0)*V(1, 0, 1) + V(sg*(.50 + .14*u) + .05*math.sin(TAU*u*1.5), 2.05 + .62*u, .05), rz(-.32*math.sin(TAU*u*1.5)), 1.35*nace(u, .16, .30))
    return d

# ------------------------------------------------------------------------------ cuando lo dejan solo
T_LAM = 3.60
def _lamer():
    """Se lame la zarpa y se la pasa por la oreja, como todo gato limpio."""
    a = con(P0(), torso=(6, -6, 0), cabeza=(17, -10, -4), parpadoD=.62, parpadoI=.62, boca=10, sonrie=(.3, .3), manoI=palma('I', V(-.080, 1.480, .610), (.45, .80, .30), (0, .25, -1), .30, 'C', polo=(1.0, -.9, .1))); b = con(a, cabeza=(16, 8, -15), manoI=palma('I', V(-.350, 1.900, .300), (.50, .75, -.35), (.25, -.35, -.9), .30, 'C', polo=(1.0, -.4, .2)), boca=0, parpadoI=.95, parpadoD=.70); b2 = con(b, cabeza=(20, 4, -19), manoI=palma('I', V(-.300, 1.690, .440), (.55, .70, -.35), (.25, -.35, -.9), .30, 'C', polo=(1.0, -.5, .2)), orejaI=(28, 10, 0)); f = con(P0(), torso=(-2, 0, 0), cabeza=(-4, 0, -5), sonrie=(.7, .9), parpadoD=.45, parpadoI=.45, manoI=I_((.420, 1.120, .440), (.1, .7, .6), (0, -.5, .8), .3))
    def suma(p, t):
        for c in (.60, .95, 1.30): k = campana(t, c, .17); p['lengua'][0] += 1.3*k; p['lengua'][1] += .5*k; mas(p, cabeza=(-9*campana(t, c + .05, .17), 0, 0), boca=8*k)
        k = tramo(t, 2.80, 3.10, .06, .10); mas(p, cabeza=(0, 7*k*math.sin(TAU*t*8), 0))
    return claves([(0, P0()), (.42, a), (1.48, a), (1.72, b), (1.95, b2), (2.18, b), (2.42, b2), (2.70, f), (3.16, f), (T_LAM, P0())], suma=suma)
T_AFI = 4.20
AF = dict(Q=(.200, 1.130, .660), fr=(.70, .10, .70), alto=(-.18, .96, .20))
def _afina():
    """Levanta el arco, le pega la oreja a la cuerda y la hace sonar con un dedo. Una vez suena mal: aprieta la punta. La otra suena bien."""
    q = arco(V(*AF['Q'])*V(KB, 1, KB), AF['fr'], AF['alto'], 0.0); N = nudo(V(*AF['Q'])*V(KB, 1, KB), AF['fr'], AF['alto'], .02); f = uni(V(*AF['fr'])); to = lambda x=0.0: palma('I', N + V(-.055 - x, -.10, .02), (.55, .55, .55), (.55, -.35, .5), .45, 'R', polo=(1.0, -.7, -.2), pulgar=.2)
    a = con(P0(), cadera=(0, -.030, 0), torso=(4, 6, 0), cabeza=(6, 14, -16), parpadoD=.55, parpadoI=.55, orejaD=(-4, -10, 18), sonrie=(.1, .1), **{**q, 'manoI': to(.03)}); m_ = con(a, cabeza=(0, 4, 10), parpadoD=.30, parpadoI=.05, cejaD=-.02, cejaI=.20, sonrie=(-.6, .1), nariz=-3); ap = con(a, cabeza=(10, 22, -6), torso=(6, 12, 0), parpadoD=.40, parpadoI=.40, lengua=(.45, .1), boca=4, manoI=puño('I', V(.050, .690, .600)*V(1, 1, KB), (.2, .9, .2), (.9, 0, .4), 'R', polo=(1.0, -.4, -.3))); ok = con(a, cabeza=(-2, 6, -12), feliz=1.0, sonrie=(1, 1), rubor=.4)
    PU = (.78, 1.02, 2.42, 2.62, 2.82)
    def suma(p, t):
        for c in PU:
            u = t - c; k = campana(t, c - .04, .10); p['manoI'][0] -= .035*k; p['tensa'][0] += .030*k*(u < 0)
            if u >= 0: p['tensa'][0] += .020*math.sin(TAU*u*17)*math.exp(-u*6)
            p['orejaD'][2] += 16*campana(t, c + .08, .10)
        k = tramo(t, 1.62, 2.10, .08, .08); p['manoI'][1] += .02*k*math.sin(TAU*t*3.2); R = eje_giro(uni(V(-.18, .96, .20)), .5*k*math.sin(TAU*t*3.2)); q_ = p['manoI']; q_[3:6], q_[6:9] = R @ q_[3:6], R @ q_[6:9]
    return claves([(0, P0()), (.50, a), (1.12, a), (1.28, m_), (1.48, m_), (1.68, ap), (2.10, ap), (2.32, a), (2.90, a), (3.08, ok), (3.62, ok), (T_AFI, P0())], suma=suma)
def fx_afina(t, W, pos):
    d = {}; x = pos['CuerdaA']*.35 + pos['CuerdaB']*.65
    for i, (t0, sg) in enumerate(((2.44, 1), (2.64, -1), (2.84, 1))):
        u = (t - t0)/.95
        if 0 < u < 1: d[f'Nota{i}'] = (fijo(f'no{i}', t, t0, x) + V(sg*.12*u + .05*math.sin(TAU*u), .20 + .75*u, .10), rz(-.3*math.sin(TAU*u)), 1.15*nace(u, .16, .30))
    return d
T_PLU = 3.80
def _vuelo(t):
    """Por dónde cae la pluma: se mece de lado a lado, y con cada soplido vuelve a subir."""
    if t < 1.50: u = (t - .50)/1.0; y = 2.42 - .78*suave(min(1, max(0, u)))
    elif t < 2.45: u = (t - 1.50)/.95; y = 1.64 + 1.55*u - .85*u*u - .70*u**3 + .0
    else: u = min(1, (t - 2.45)/.55); y = 1.64 - .22*u
    k = 1 - suave((t - 2.45)/.5); x = .20*math.sin(TAU*(t - .5)*.78)*k; z = .66 + .05*math.cos(TAU*(t - .5)*.78)*k; return V(x, y, z), .9*math.cos(TAU*(t - .5)*.78)*k
def _pluma():
    """Se le suelta una pluma del gorro. La sopla para que no caiga, la caza con dos dedos y se la guarda."""
    a = LI(cadera=(0, -.050, -.010), torso=(-6, 0, 0), cabeza=(-24, 0, 0), parpadoD=-.05, parpadoI=-.05, pupila=1.1, cejaD=.14, cejaI=.14, boca=5, sonrie=(.4, .4), manoI=I_((.480, 1.180, .420), (.2, .7, .6), (0, -.4, .9), .2), manoD=D_((.480, 1.180, .420), (.2, .7, .6), (0, -.4, .9), .2), colaF=(1, 0, 0, 0)); s0 = con(a, cabeza=(-8, 0, 0), torso=(-9, 0, 0), respira=2.6, boca=6); s1 = con(a, cadera=(0, -.110, .020), torso=(8, 0, 0), cabeza=(-13, 0, 0), respira=-.8, boca=9, sonrie=(-.9, -.9), rubor=.5, parpadoD=.35, parpadoI=.35); c = con(a, cadera=(0, -.080, .030), torso=(4, 0, 0), cabeza=(-2, 0, 4), manoI=palma('I', V(-.060, 1.360, .690*KB), (.10, .92, .35), (.75, .1, .6), .55, 'R', polo=(1.0, -.5, -.2), pulgar=.75), parpadoD=.10, parpadoI=.10, boca=2); m_ = con(c, manoI=palma('I', V(-.110, 1.240, .590*KB), (.10, .92, .35), (.75, .1, .6), .55, 'R', polo=(1.0, -.5, -.2), pulgar=.75), cabeza=(10, 0, 10), feliz=1.0, sonrie=(1, 1))
    def suma(p, t): k = tramo(t, .55, 1.40, .15, .10) + tramo(t, 1.66, 2.40, .12, .10); x, _ = _vuelo(t); mas(p, cabeza=(-34*k*(x[1] - 1.95) + 0, 60*k*x[0], 0), mirada=(20*k*x[0], 6*k))
    return gesto([(.50, a), (1.22, a), (1.40, s0), (1.54, s1), (1.72, s1), (1.90, a), (2.36, a), (2.52, c), (2.86, m_), (3.30, m_)], T_PLU, suma=suma)
def fx_pluma(t, W, pos):
    if t < .34 or t > 3.42: return {}
    e = E_['e']
    if t < 2.52: x, g = _vuelo(max(.5, t)); k = suave((t - .34)/.16); return {'PlumaS': (x, rz(g) @ rx(1.0 + .30*math.sin(t*4)) @ rz(.5*math.sin(t*3)), k)}
    x = palma_c(W, pos, 'I', .05, .10); d = uni(W['ManoI'] @ e.ma['I']['d']); return {'PlumaS': (x + d*.12, lleva(Z_, uni(d + V(0, .5, 0))) @ rz(2.6), 1 - suave((t - 3.24)/.16))}
T_ESC = 3.80
def _bicho():
    """Se le posa un escarabajo en la nariz: lo mira hasta ponerse bizca, lo recibe en un dedo y lo deja ir."""
    a = LI(torso=(-2, 0, 0), cabeza=(-8, 0, 0), parpadoD=-.03, parpadoI=-.03, sonrie=(.2, .2), cejaD=.12, cejaI=.12, colaF=(.7, 0, 0, 0)); b = con(a, cabeza=(7, 0, 0), pupila=.9, boca=3, parpadoD=.02, parpadoI=.02, nariz=2, orejaD=(-8, 0, 14), orejaI=(-8, 0, 14)); H_ = lambda y, z: palma('I', V(-.050, y, z*KB), (.35, .30, .88), (0, .95, -.25), .35, 'R', polo=(1.0, -.8, -.2), pulgar=.2); c = con(b, manoI=H_(1.440, .720), cabeza=(5, 0, -4)); d = con(a, manoI=H_(1.290, .660), cabeza=(12, 0, -8), feliz=0.0, sonrie=(1, 1), rubor=.8, parpadoD=.35, parpadoI=.35); f = con(a, manoI=H_(1.420, .700), cabeza=(-12, 8, 5), torso=(-5, 0, 0), sonrie=(1, 1), boca=5)
    def suma(p, t): k = tramo(t, .92, 1.70, .10, .12); p['mirada'][1] += -7*k; mas(p, cabeza=(0, 1.4*k*math.sin(TAU*t*2.4), 0)); p['nariz'][0] += -3*(campana(t, 1.22, .07) + campana(t, 1.44, .07)); q = tramo(t, .34, .86, .1, .1); x = _ronda(t); mas(p, cabeza=(-18*q*(x[1] - 1.85), 36*q*x[0], 0))
    return gesto([(.46, a), (.86, a), (.98, b), (1.60, b), (1.84, c), (2.02, c), (2.24, d), (2.70, d), (2.92, f), (3.30, f)], T_ESC, suma=suma)
def _ronda(t): u = min(1, max(0, (t - .30)/.62)); g = TAU*(1.1*(1 - u)); return V(.42*(1 - u)*math.cos(g) + .0, 2.02 - .30*u, .62 + .24*(1 - u)*math.sin(g))
def fx_bicho(t, W, pos):
    if t < .28 or t > 3.66: return {}
    na = en_cab(W, pos, 0, .055, .500); de = palma_c(W, pos, 'I', .085, .12); ab = 1.0; e = 1.0
    if t < .94: x = mz(_ronda(t), na, suave((t - .74)/.18)); R = ry(6*t) @ rx(-.5); e = suave((t - .28)/.14)
    elif t < 1.90: x = na; ab = 0.0; R = W['Cabeza'] @ rx(-.9)
    elif t < 2.84: k = suave((t - 1.90)/.16); x = mz(na, de, k) + V(0, .06*math.sin(math.pi*k), 0); ab = 1 - k if k < 1 else 0.0; ab = max(ab, math.sin(math.pi*k)); R = ry(.6*k + .25*math.sin(3*t)) @ rx(-.35)
    else: u = (t - 2.84)/.82; x0 = fijo('bi', t, 2.85, de); x = x0 + V(.18*math.sin(TAU*u*1.2), .12*u + 1.05*u*u, .30*u); R = ry(2 + 5*u) @ rx(-.6); e = 1 - suave((u - .75)/.25)
    al = ab*(.55 + .45*math.sin(TAU*t*21)); E0 = 1.9; d = {'Bicho': (x, R, E0*e)}
    for l, sg in (('D', 1), ('I', -1)): d['Elitro' + l] = (x + R @ V(sg*.004, .018, .010)*E0*e, R @ rz(sg*(.75*al - .20*(1 - ab))) @ ry(sg*(-.55*(1 - ab))), E0*e*max(.02, ab))
    return d
T_ESTI = 3.20
def _estira():
    """Un bostezo gigante con estirón: se le ve hasta la última muela."""
    a = LI(cadera=(0, -.050, 0), torso=(6, 0, 0), cabeza=(6, 0, 0), manoD=puño('D', V(.340, 1.300, .280), (-.2, .4, -.9), (-.1, .9, .2), 'T'), manoI=puño('I', V(-.340, 1.300, .280), (.2, .4, -.9), (.1, .9, .2), 'T'), parpadoD=.7, parpadoI=.7, boca=10); g = LI(cadera=(0, .030, .040), giro=(-6, 0, 0), torso=(-18, 0, 0), cabeza=(-20, 0, -6), pieD=pie(.050, 0, -.030, 22, 20), pieI=pie(-.070, 0, .060, 22, -22), manoD=puño('D', alc('D', (.600, 1.750, -.100)), (-.2, .1, -.95), (.1, .97, .1), 'T', polo=(1.0, -.1, -.3)), manoI=puño('I', alc('I', (-.560, 1.820, -.060)), (.2, .1, -.95), (-.1, .97, .1), 'T', polo=(1.0, -.1, -.3)), parpadoD=1, parpadoI=1, boca=44, lengua=(.5, -.4), sonrie=(0, 0), orejaD=(-6, 30, 0), orejaI=(-6, 30, 0), colaF=(.25, 0, 0, .35), cola=(6, 0, -20)); r = LI(cadera=(0, -.060, 0), torso=(8, 0, 0), cabeza=(10, 0, 4), parpadoD=.70, parpadoI=.60, sonrie=(.5, .5))
    def suma(p, t): k = tramo(t, .95, 1.80, .10, .10); w = math.sin(TAU*t*13); mas(p, manoD=mm(0, .010*k*w, 0), manoI=mm(0, -.010*k*w, 0), cabeza=(0, 0, 1.2*k*w), torso=(0, 0, .8*k*w)); q = tramo(t, 2.15, 2.62, .08, .08); mas(p, boca=7*q*max(0, math.sin(TAU*t*3.6)), lengua=(.5*q*max(0, math.sin(TAU*t*3.6)), 0))
    return gesto([(.48, a), (.92, g), (1.82, con(g, cabeza=(-22, 0, 5))), (2.14, r), (2.66, r)], T_ESTI, suma=suma)

# ------------------------------------------------------------------------------ sentarse como las estatuas y dormir
def SEN(**k):
    """Sentado como los gatos de las tumbas: la espalda derecha, las manos juntas adelante y la cola alrededor de los pies."""
    pa = lambda l: palma(l, V((1 if l == 'D' else -1)*.095, .075, el(.470, .455)), ((.10 if l == 'D' else -.10), -.12, .99), (0, -1, -.12), .05, 'R', polo=(1.0, .1, -.5), pulgar=.1)
    return LI(**{**dict(cadera=(0, -.560, -.130), giro=(-6, 0, 0), torso=(10, 0, 0), cabeza=(-2, 0, 0), pieD=pie(.120, 0, .200, 0, 26), pieI=pie(-.120, 0, .200, 0, -26), manoD=pa('D'), manoI=pa('I'), colaF=(0, 0, 1, 0), sonrie=(.4, .4), parpadoD=.18, parpadoI=.18, tela=(.2, 88)), **k})
T_SEN, T_SENL, T_PAR_ = 1.10, 5.0, .95
AG = lambda **k: LI(**{**dict(cadera=(0, -.260, -.060), giro=(10, 0, 0), torso=(20, 0, 0), cabeza=(2, 0, 0), pieD=pie(.110, 0, .110, 0, 24), pieI=pie(-.110, 0, .110, 0, -24), manoD=palma('D', V(.330, .640, .420), (.1, -.5, .85), (0, -1, 0), .1), manoI=palma('I', V(-.330, .640, .420), (-.1, -.5, .85), (0, -1, 0), .1), colaF=(.3, 0, .5, 0)), **k})
def _sienta(): return claves([(0, P1()), (.14, _clava(torso=(6, -2, 3))), (.36, AG()), (.66, SEN(cadera=(0, -.585, -.130), torso=(17, 0, 0), cabeza=(5, 0, 0))), (.86, SEN(torso=(8, 0, 0))), (T_SEN, p_sentado(0.0))])
def p_sentado(t):
    """Quieto como una estatua, salvo las orejas, la punta de la cola y un pestañeo lento."""
    T_ = T_SENL; b = aire(t, T_/2); s = seno(t, T_); gi = curva([(0, 0), (.7, -18), (1.9, -20), (2.6, 16), (3.9, 18), (5.0, 0)], t); p = SEN(); le = tramo(t, 2.75, 3.75, .30, .35); mas(p, torso=(-1.8*b, gi*.10, .5*s), cabeza=(-1.0*b, gi, 1.5*s), respira=1.2*b, mirada=(gi*.25, 0), parpadoD=.85*parpadeo(t, 1.1, 4.6) + .62*le, parpadoI=.85*parpadeo(t, 1.1, 4.6) + .62*le, sonrie=(.4*le, .4*le), cola=(0, 0, 14*campana(t, 1.5, .4) + 12*campana(t, 3.6, .4)), orejaI=(0, 0, 22*campana(t, 2.3, .15)), orejaD=(0, 0, 20*campana(t, .5, .15))); return p
T_DUE, T_DOR, T_DES = 2.20, 4.0, .90
def DOR(**k):
    """Hecho un pan: el pecho sobre las patas y la cabeza en los brazos."""
    br = lambda l: palma(l, V((1 if l == 'D' else -1)*.200, .080, el(.610, .590)), ((-.55 if l == 'D' else .55), 0, .83), (0, -1, 0), .25, 'R', polo=(1.0, .3, -.3)); return SEN(**{**dict(cadera=(0, -.600, -.140), giro=(8, 0, 0), torso=(52, 0, 0), cabeza=(17, 14, 15), pieD=pie(.170, 0, .160, 0, 34), pieI=pie(-.170, 0, .160, 0, -34), manoD=br('D'), manoI=br('I'), parpadoD=1, parpadoI=1, sonrie=(.5, .5), boca=2, orejaD=(6, 14, 0), orejaI=(6, 14, 0)), **k})
def _duerme(): a = SEN(cabeza=(12, 4, -6), parpadoD=.78, parpadoI=.72); return claves([(0, p_sentado(0.0)), (.50, a), (.85, SEN(cabeza=(24, 5, -10), parpadoD=.96, parpadoI=.96, torso=(18, 0, -3))), (1.00, SEN(cabeza=(2, -4, -2), parpadoD=.10, parpadoI=.10, cejaD=.1, cejaI=.1)), (1.28, a), (1.75, DOR(torso=(40, 0, 0), cabeza=(14, 8, 8), parpadoD=.9, parpadoI=.9)), (T_DUE, p_dormido(0.0))])
def p_dormido(t): T_ = T_DOR; b = aire(t, T_/2, .45); p = DOR(); mas(p, torso=(-2.6*b, 0, 0), cabeza=(-1.0*b, 0, 1.0*b), respira=2.4*b, boca=4*b, orejaD=(0, 0, 24*campana(t, 2.6, .14)), cola=(0, 0, 10*campana(t, 3.2, .3))); return p
def fx_dormido(t, W, pos): return {f'Zeta{i}': (en_cab(W, pos, .34, .30, .30) + V(.30*u + .07*math.sin(TAU*u), .85*u, .08), rz(-.35*math.sin(TAU*u)), nace(u, .2, .4)*(1.1 + 1.4*u)) for i in range(3) for u in ((t/T_DOR*2 + i/3) % 1.0,)}
def _despierta():
    """Se despierta de un salto, mira para los dos lados y se vuelve a sentar con toda la dignidad que le queda."""
    z = SEN(raiz=(0, .100, 0), torso=(-2, 0, 0), cabeza=(-8, -8, 0), parpadoD=-.12, parpadoI=-.12, cejaD=.3, cejaI=.3, eriza=1.0, pupila=.002, boca=16, orejaD=(-10, -4, 0), orejaI=(-10, -4, 0), colaF=(.4, 0, .6, 0)); y = con(z, raiz=(0, 0, 0)); return claves([(0, p_dormido(0.0)), (.13, z), (.24, con(y, cabeza=(-4, 18, 0), boca=8)), (.46, con(y, cabeza=(-4, -18, 0), boca=6)), (.68, SEN(cabeza=(-6, 0, 0), parpadoD=.5, parpadoI=.5)), (T_DES, p_sentado(0.0))])
def fx_despierta(t, W, pos): return polvo(t, .20, V(0, .05, .02), 6, .8, .40, base=0, abre=.6)
def _para(): return claves([(0, p_sentado(0.0)), (.24, SEN(torso=(20, 0, 0), cadera=(0, -.520, -.080))), (.48, AG()), (.72, _clava(cadera=(0, .010, 0), torso=(-2, 0, 3))), (T_PAR_, P1())])

def clips():
    II = ('I', 'I')
    return [('Saludo', T_SAL_, _saludo(), None, 30, II), ('Risa', T_RIS, _risa(), fx_risa, 30, II), ('Enojo', T_ENO, _enojo(), fx_enojo, 30, II), ('Tristeza', T_TRI, _tristeza(), fx_tristeza, 30, II), ('Sorpresa', T_SOR, _sorpresa(), fx_sorpresa, 60, II), ('Carino', T_CAR, _carino(), fx_carino, 30, II), ('Orgullo', T_ORG, _orgullo(), fx_orgullo, 30, II), ('Baile_loop', T_BAI, p_baile, fx_baile, 30, '-'), ('Planta', T_PLA, _planta(), None, 30, ('I', '-')), ('Recoge', T_REC, _recoge(), None, 30, ('-', 'I')),
            ('Se_lame', T_LAM, _lamer(), None, 30, II), ('Afina', T_AFI, _afina(), fx_afina, 30, II), ('Escarabajo', T_ESC, _bicho(), fx_bicho, 30, II) if ELLA else ('Pluma', T_PLU, _pluma(), fx_pluma, 30, II), ('Se_estira', T_ESTI, _estira(), None, 30, II), ('Se_sienta', T_SEN, _sienta(), None, 30, ('I', '-')), ('Sentado_loop', T_SENL, p_sentado, None, 30, '-'), ('Se_para', T_PAR_, _para(), None, 30, ('-', 'I')), ('Se_duerme', T_DUE, _duerme(), None, 30, '-'), ('Dormido_loop', T_DOR, p_dormido, fx_dormido, 30, '-'), ('Despierta', T_DES, _despierta(), fx_despierta, 30, '-')]
