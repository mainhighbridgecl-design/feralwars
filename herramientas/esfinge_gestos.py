"""El Esfinge jugable, él y ella, cuando no pelea: las emociones y lo que hace si lo dejan solo.

Cuando necesita las dos manos, suelta el bastón y el bastón se queda flotando a su lado. Los nombres y los segundos de las emociones son los de los Maine Coon, para
que el juego las dispare igual. Lo suyo: estudia en un libro de luz, juega con una chispa (él) o abre un loto de luz (ella), y se sienta y duerme en el aire.
"""
from esfinge_pelea import *
import esfinge_clips as C

_Q, _a = V(*PLANTADO['Q']), uni(V(*PLANTADO['eje'])); MISMO = (*(_Q + _a*TA), *_a, 0, 0, 1)                             # donde queda el bastón si la mano se abre
def FLO(x=-.830, y=1.120, z=.190, eje=(-.05, 1, .02), k=1): return (k, x, y, z, *eje, 0, 0, 1)
def P1(**k): return con(P0(), **{**dict(basL=(0, *MISMO)), **k})                                                        # el reposo, listo para soltar o para volver a tomar el bastón
def LI(**k): return con(P0(), **{**dict(manoI=SUELTA, basL=FLO(), dosm=(0, .15, 0, 0, 1)), **k})                         # las dos manos libres, el bastón flotando
def gesto(K, T, suma=None, entra=.26, sale=.30, **k):
    """Abre la mano, el bastón se queda en el aire, hace lo suyo y lo vuelve a tomar."""
    b = lambda **q: con(P0(), **{**dict(basL=(1, *MISMO)), **q})
    def su(p, t): k_ = float(p['basL'][0]); p['basL'][2] += .022*k_*math.sin(TAU*t*.62) if .3 < t < T - .3 else 0; suma and suma(p, t)
    return claves([(0, P1()), (entra*.35, b()), (entra, LI())] + K + [(T - sale, LI()), (T - sale*.35, b()), (T, P1())], suma=su, **k)
def corazones(t, t0, c, n=3, dura=1.0, e=1.0): return {f'Corazon{i}': (np.asarray(c, float) + V(.16*(i - 1) + .05*math.sin(6*u + i), .08 + .50*u, .05*i), ry(.6*math.sin(4*u + i)), e*nace(u, .15, .3)*(1.15 - .2*i)) for i in range(n) for u in ((t - t0 - .15*i)/dura,) if 0 < u < 1}
def motas(t, F, base=0): return {f'Mota{(base + i) % 6}': (x, ry(3*t + i) @ rx(2*t), e*nace(u, .15, .5)) for i, (x, u, e) in enumerate(F) if 0 < u < 1}
def cintura(): return palma('D', V(.395, .985, .090), (-.45, -.25, .85), (-.88, .05, -.42), .60, 'T', polo=(1.0, .10, -.75))

# ------------------------------------------------------------------------------ emociones
T_SAL_ = 1.90
def _saludo():
    """Levanta la mano, saluda y guiña un ojo. De los dedos le quedan chispitas en el aire."""
    s = con(P0(), cadera=el((-.020, -.020, 0), (.020, -.020, 0)), giro=el((0, 4, 2), (0, 2, -3)), torso=el((-4, -4, -7), (-3, -2, 6)), cabeza=el((-6, 0, -9), (-5, 0, 10)), manoD=D_((.660, 1.590, .270), (.10, 1, .05), (0, 0, 1), .05, 'T', polo=(1.0, -.7, -.3)), sonrie=(1, .7), boca=8, parpB=(.5, .5), cejaD=.16, colaF=(.6, 0, 0, 0), orejaD=(0, 8, 0)); g = con(s, parpadoD=1, parpB=(1, .6), cabeza=el((-4, 0, -13), (-4, 0, 14)), sonrie=(1, .8), boca=5)
    def suma(p, t):
        k = tramo(t, .28, 1.50, .10, .14); w = math.sin(TAU*(t - .28)*2.6)*k; q = p['manoD']; R = rz(-math.radians(24*w)); q[3:6], q[6:9] = R @ q[3:6], R @ q[6:9]; q[0] += .070*w; p['cola'][1] += 12*math.sin(TAU*t*1.3)*k; p['llama'][0] += .3*k
    return claves([(0, P0()), (.26, s), (.70, s), (.80, g), (1.12, g), (1.24, s), (1.50, s), (T_SAL_, P0())], suma=suma)
_RAS = {}
def fx_saludo(t, W, pos):
    """La punta de los dedos deja motas donde estaba."""
    x = palma_c(W, pos, 'D', .02, .14); L = []
    for i in range(6): t0 = .34 + .19*i; c = fijo(f'sal{i}', t, t0, x); L.append((c + V(0, .10*max(0, t - t0), .02), (t - t0)/.62, 1.25))
    return motas(t, L)
T_RIS = 2.40
def _risa():
    """Se ríe con la panza: la cabeza atrás, una mano en la barriga y el cubo que rebota de risa dentro de los aros."""
    a = con(P0(), cadera=(0, -.060, 0), giro=(2, 0, 0), torso=(-9, 0, -2), cabeza=(-17, 0, 3), boca=30, sonrie=(1, 1), feliz=1.0, cejaD=.2, cejaI=.2, manoD=palma('D', V(.080, 1.010, .400), (-.95, .10, .15), (0, 0, -1), .15, 'T'), colaF=(.4, 0, 0, 0), orejaD=(-4, 10, 0), orejaI=(-4, 10, 0)); b = con(a, torso=(15, 0, 2), cabeza=(9, 0, -4), cadera=(0, -.110, 0)); c = con(P0(), torso=(2, 0, -3), cabeza=(4, 6, -6), feliz=1.0, sonrie=(1, 1), boca=6, manoD=palma('D', V(.215, 1.660, .480), (-.45, .85, -.2), (-.3, 0, -1), .5, 'C', polo=(1.0, -.6, -.2)))
    d = con(P0(), torso=(-2, 0, 2), cabeza=(-2, 0, 3), boca=18, sonrie=(1, 1), feliz=1.0, manoD=palma('D', V(.060, 1.560, .620), (-.80, .58, .10), (0, .1, -1), .10, 'C', polo=(1.0, -.7, -.1)))          # ella se tapa la boca
    def suma(p, t): k = tramo(t, .22, 1.78, .10, .20); w = math.sin(TAU*t*5.6); mas(p, boca=11*k*w, cadera=(0, .018*k*w, 0), torso=(2.4*k*math.sin(TAU*t*5.6 - .7), 0, 0), cabeza=(2.8*k*math.sin(TAU*t*5.6 - 1.1), 0, 0), respira=1.0*k*w, manoI=mm(0, .014*k*w, 0), llama=.35*k*w, cubo=(.05*k*abs(w), .08*k*w)); p['cola'][1] += 10*math.sin(TAU*t*2.2)*k
    return claves([(0, P0()), (.24, a), (.80, a), (1.10, b), (1.50, a), (1.78, a), (2.00, c), (2.16, con(c, cabeza=(4, 6, -8))), (T_RIS, P0())] if not ELLA else [(0, P0()), (.26, d), (.74, d), (.96, a), (1.40, a), (1.62, b), (1.80, b), (2.02, c), (2.16, con(c, cabeza=(4, 6, -8))), (T_RIS, P0())], suma=suma)
def fx_risa(t, W, pos):
    d = {}
    for i, (t0, sg) in enumerate(((.55, 1), (.95, -1), (1.40, 1))):
        u = (t - t0)/.55
        if 0 < u < 1: d[f'Gota{i}'] = (en_cab(W, pos, sg*.27, .10, .33) + V(sg*.42*u, .30*u - 1.05*u*u, .10*u), rz(-sg*(.9 - 1.9*u)), .80*nace(u, .12, .3))
    return d
T_ENO = 2.20
def _enojo():
    """Se pica: golpea el suelo con la contera, el cubo arde el doble, la cola como látigo y el puño arriba."""
    b0 = dict(cenoD=17, cenoI=17, parpadoD=.30, parpadoI=.30, parpB=(.4, .4), grune=(1, 1), sonrie=(-.4, -.4), orejaD=(-12, 24, -18), orejaI=(-12, 24, -18), eriza=1.0, llama=2.0); P_ = lambda y=0.0, z=.40: puño('D', alc('D', (.540, 1.400 + y, z)), (-.25, .35, -.90), (.05, .92, .35), 'T', polo=(1.0, -.8, -.3))
    a = con(P0(), cadera=(0, -.055, 0), giro=(3, -4, 0), torso=(8, 0, 0), cabeza=(5, 0, 0), boca=10, manoD=P_(), **b0, **plantado(0, 0, 0)); p1 = con(a, cadera=(-.030, -.030, 0), torso=(3, 0, -5), manoD=P_(.08), **plantado(0, .03, .200), cabeza=(0, 0, 0)); p2 = con(a, cadera=(.010, -.125, 0), torso=(13, 0, 2), cabeza=(8, 0, 0), manoD=P_(-.14), boca=20, llama=2.6, **plantado(0, .03, 0)); r = con(a, torso=(-4, 0, 0), cabeza=(-9, 0, 0), boca=30, manoD=P_(.04), llama=2.7, cubo=(.10, 1.2))
    def suma(p, t): k = tramo(t, .20, 1.90, .15, .2); p['cola'][1] += 34*math.sin(TAU*t*2.5)*k; p['cola'][2] += 18*math.sin(TAU*t*2.5 - .8)*k; q = tramo(t, 1.22, 1.78, .06, .1); mas(p, cabeza=(1.6*q*math.sin(TAU*t*15), 0, 1.4*q*math.sin(TAU*t*12)), boca=2*q*math.sin(TAU*t*17), manoD=mm(0, .03*q*math.sin(TAU*t*9), 0), llama=.35*k*math.sin(TAU*t*8)); p['tinta'][0] += .8*k; p['gira'][0] += 3*ps(t, .2, 1.95)
    return claves([(0, P0()), (.20, a), (.38, p1), (.50, p2), (.66, con(p2, cadera=(0, -.09, 0))), (.82, p1), (.94, p2), (1.10, con(p2, cadera=(0, -.10, 0))), (1.24, r), (1.74, r), (T_ENO, P0())], suma=suma)
def fx_enojo(t, W, pos):
    c = V(PLANTADO['Q'][0], .05, .36); d = junta(polvo(t, .495, c, 4, .70, .40, base=0, abre=.5), polvo(t, .935, c, 4, .70, .40, base=4, abre=.5)); u = (t - .28)/1.62
    if 0 < u < 1: d['Vena'] = (en_cab(W, pos, .30, .50, .10), ry(.25), nace(u, .10, .10)*(1.55 + .28*math.sin(TAU*t*3.2)))
    return d
T_TRI = 3.60
def _tristeza():
    """Se le cae el mundo: las orejas abajo, el labio que tiembla, y su nubecita le apaga hasta la llama del bastón."""
    a = con(P0(), cadera=(0, -.110, -.030), giro=(6, 0, 0), torso=(17, 0, 0), cabeza=(20, 0, 5), parpadoD=.30, parpadoI=.30, cenoD=-17, cenoI=-17, cejaD=.16, cejaI=.16, pupila=1.15, sonrie=(-1, -1), orejaD=(14, 42, 0), orejaI=(14, 42, 0), manoD=mano(alc('D', (.535, .800, .170)), (-.2, .1, .97), (.05, -.98, .1), .3, 'T', polo=(1.0, -.2, -.7)), colaF=(0, 1, 0, 0), cola=(0, 0, 0), llama=.35, cubo=(-.02, .86), sello=.4, **plantado(-.030, .060, 0)); b = con(a, cabeza=(7, 4, 8), torso=(12, 0, 0), parpadoD=.16, parpadoI=.16, llama=.06); c = con(a, cabeza=(25, -4, -5), torso=(21, 0, 0), parpadoD=.85, parpadoI=.85, llama=.004)
    def suma(p, t): q = tramo(t, .75, 2.75, .2, .2); mas(p, boca=2.2*q*max(0, math.sin(TAU*t*6.5)), nariz=-4*q*campana(t, 2.05, .10)); h = tramo(t, 1.95, 2.15, .05, .08); mas(p, torso=(-5*h, 0, 0), respira=1.6*h); k = tramo(t, .5, 1.5, .1, .1); p['llama'][0] = max(.004, p['llama'][0]*(1 - .5*k*max(0, math.sin(TAU*t*6))))
    return claves([(0, P0()), (.42, a), (1.05, a), (1.40, b), (2.10, b), (2.45, c), (2.95, c), (T_TRI, P0())], suma=suma)
def fx_tristeza(t, W, pos):
    d = {}; k = tramo(t, .35, 3.05, .30, .25); c = en_cab(W, pos, 0, 0, 0)*V(1, 0, 1) + V(-.06, 2.74 + .03*math.sin(TAU*t*.7), .02)
    if k > .01:
        d['Nube'] = (c, I3, 1.65*k)
        for i in range(6): u = (t*1.55 + i/6*1.0 + .37*i) % 1.0; d[f'Lluvia{i}'] = (c + V(-.27 + .108*i, -.10 - 1.25*u, .10*math.sin(i*2.4)), I3, 1.15*k*nace(u, .12, .18))
    for i, (t0, sg) in enumerate(((1.10, 1), (1.85, -1), (2.40, 1))):
        u = (t - t0)/.95; x0 = V(sg*.185, -.055, .330)
        if 0 < u < 1: d[f'Gota{i}'] = (en_cab(W, pos, x0[0], x0[1] - .16*min(1, u*1.7), x0[2] + .03*min(1, u*1.7)) - V(0, 1.7*max(0, u - .58)**2*3, 0), I3, .62*nace(u, .25, .12))
    return junta(d, {k_: v for k_, v in polvo(t, 1.95, foco(W, pos) + V(0, .10, 0), 3, .35, .70, base=0, abre=.12).items()})
T_SOR = 1.60
def _sorpresa():
    """¡! Salta para atrás, la cola se le vuelve escobillón y el cubo se le escapa de los aros. Después hace como que no pasó nada."""
    a = con(P0(), raiz=(0, .140, -.050), cadera=(0, .030, 0), giro=(-6, 0, 0), torso=(-9, 0, 0), cabeza=(-5, 0, 0), boca=26, parpadoD=-.14, parpadoI=-.14, cenoD=-9, cenoI=-9, cejaD=.32, cejaI=.32, sonrie=(-.3, -.3), pupila=.002, eriza=1.0, colaF=(1, 0, 0, 0), pieD=pie(.110, .100, .060, 0, 26, 24), pieI=pie(-.110, .070, -.020, 0, -26, 30), manoD=D_((.740, 1.400, .260), (.45, .75, .35), (-.2, 0, 1), -.02, 'T'), orejaD=(-10, -6, 0), orejaI=(-10, -6, 0), **B_((-.640, 1.240, .240), (-.30, .94, .10), w='T'), cubo=(.50, .9), llama=2.2); b = con(a, raiz=(0, 0, -.050), cadera=(0, -.130, -.030), torso=(2, 0, 0), pieD=pie(.110, 0, .060, 0, 26), pieI=pie(-.110, 0, -.060, 0, -26), cubo=(.62, .85)); c = con(b, cadera=(0, -.075, -.030), torso=(-4, 0, 0), boca=16, cubo=(.30, .9)); d = con(P0(), torso=(5, 0, 0), cabeza=(8, 16, 0), parpadoD=.75, parpadoI=.75, boca=7, sonrie=(-.1, .2), manoD=palma('D', V(.110, 1.200, .400), (-.95, .10, .1), (0, 0, -1), .1, 'T'), cubo=(0, 1))
    def suma(p, t): k = tramo(t, .22, .86, .05, .15); mas(p, cabeza=(0, 1.2*k*math.sin(TAU*t*17), 0), torso=(0, 1.0*k*math.sin(TAU*t*17 + 1), 0)); p['gira'][0] += 4*ps(t, .05, 1.0)
    return claves([(0, P0()), (.10, a), (.18, con(a, raiz=(0, .150, -.050))), (.29, b), (.40, c), (.84, c), (1.06, d), (1.26, d), (T_SOR, P0())], suma=suma)
def fx_sorpresa(t, W, pos): u = (t - .07)/.95; return {'Admira': (en_cab(W, pos, .02, .74 + .10*math.sin(math.pi*min(1, u*3)), .05), rz(-.10), nace(u, .10, .2)*(1.45 + .55*campana(u, .10, .10)))} if 0 < u < 1 else {}
T_CAR = 3.40
def _carino():
    """Amasa el aire con las dos zarpas y ronronea. El bastón, flotando, se mece con él."""
    A = lambda l, y, z, ci: palma(l, V((1 if l == 'D' else -1)*.170, 1.080 + y, .560*KB + z), (0, .35, .94), (0, -1, .35), ci, 'T', polo=(1.0, -.6, -.4)); a = LI(cadera=(0, -.070, 0), giro=(2, 0, 0), torso=(5, 0, 0), cabeza=(-3, 0, 8), feliz=1.0, sonrie=(1, 1), rubor=1.0, manoD=A('D', 0, 0, .3), manoI=A('I', 0, 0, .3), colaF=(1, 0, 0, 0), orejaD=(4, 12, 0), orejaI=(4, 12, 0)); fin = LI(cabeza=(-2, 0, -4), sonrie=(1, .6), rubor=.6)
    def suma(p, t):
        k = tramo(t, .50, 2.86, .20, .20); a_ = TAU*(t - .50)*1.45; s = math.sin(a_)
        for l, w in (('D', s), ('I', -s)): mas(p, **{'mano' + l: (0, -.075*k*w, .035*k*w, *[0]*6, .34*k*w, *[0]*6, .2*k*w)})
        mas(p, cadera=(.022*k*s, .010*k*abs(s), 0), torso=(0, 4*k*s, -3.0*k*s), cabeza=(1.5*k*math.cos(2*a_), 0, 6*k*math.sin(a_*.5)), cola=(0, 10*k*math.sin(a_*.5), 22*k*math.sin(a_*.5 + .6)), respira=.9*k*math.sin(TAU*t*9)); p['basL'][4] += .10*k*math.sin(a_*.5); p['basL'][1] += .02*k*math.sin(a_*.5)
    return gesto([(.52, a), (2.80, con(a, cabeza=(-6, 0, -7))), (2.96, fin)], T_CAR, suma=suma)
def fx_carino(t, W, pos): c = en_cab(W, pos, 0, .46, .10); return junta({}, *[corazones(t, t0, c + V(dx, 0, 0), 3, 1.0, .95) for t0, dx in ((.75, .10), (2.00, -.10))])
T_ORG = 2.90
def _orgullo():
    """La pose de los retratos: el bastón plantado, una mano en la cintura, la capa al viento y los tres colores de la tinta que se le pasean por la piel."""
    a = con(P0(), cadera=el((-.040, -.010, 0), (.050, -.010, 0)), giro=el((-2, 12, 3), (-2, 14, -4)), torso=el((-10, 6, -5), (-9, 6, 6)), cabeza=el((-9, 20, 3), (-8, 20, -4)), pieD=pie(.110, 0, .200, 0, 26), pieI=pie(-.060, 0, -.060, 0, -22), manoD=cintura(), **plantado(-.040, 0, 0, ug=.06), sonrie=(1, .35), parpadoD=.26, parpadoI=.32, cejaD=.14, colaF=(.3, 0, 0, 0), llama=1.6); b = con(a, cabeza=el((-8, -10, -3), (-7, -10, 4)), sonrie=(1, .8), boca=3, grune=(.55, 0), parpadoD=.20, parpadoI=.34)
    def suma(p, t): k = tramo(t, .35, 2.45, .35, .30); p['viento'][0] += 1.35*k*(1 + .35*math.sin(TAU*t*1.1)); mas(p, respira=1.5*k, cola=(0, 8*k*math.sin(TAU*t*.7), 10*k*math.sin(TAU*t*.7 + 1))); p['tinta'] += np.array([campana(t, .95 + .45*i, .42) for i in range(3)])*1.1; p['gira'][0] += 2*ps(t, .4, 2.4); p['sello'][0] += .35*k
    return claves([(0, P0()), (.36, a), (1.25, a), (1.50, b), (2.35, b), (T_ORG, P0())], suma=suma)
def fx_orgullo(t, W, pos): u = (t - 1.58)/.62; return {'Destello0': (en_cab(W, pos, .066, -.205, .455), rz(1.6*u), 1.45*nace(u, .30, .55))} if 0 < u < 1 else {}
T_BAI, T_PLA, T_REC = 2.00, .40, .46
def _planta(): b = dict(basL=(1, *MISMO)); return claves([(0, P1()), (.10, con(P0(), **b)), (.26, LI(cadera=(0, -.075, 0), torso=(5, 0, 0))), (T_PLA, p_baile(0.0))])
def _recoge(): return claves([(0, p_baile(0.0)), (.16, LI(cadera=(0, -.075, 0), torso=(4, 0, 0))), (.33, con(P0(), basL=(1, *MISMO))), (T_REC, P1())])
def p_baile(t):
    """Cuatro tiempos: rebota, menea la cintura y saca una zarpa para cada lado. El bastón baila con él, dando vueltas en el aire."""
    T = T_BAI; f = t/T*4; b = abs(math.sin(math.pi*f)); w = math.sin(TAU*t/T); k = .5 + .5*math.sin(TAU*t/T + .3); k = suave(suave(k)); sg = lambda l: 1 if l == 'D' else -1
    A = lambda l, u: palma(l, alc(l, mz(V(sg(l)*.420, 1.020, .420), V(sg(l)*.740, 1.660, .200), u)), mz(V(sg(l)*-.30, .50, .80), V(sg(l)*.35, .92, .10), u), (0, -.1, 1), .30 - .25*u, 'T', polo=(1.0, -.7, -.3)); g = TAU*t/T
    p = LI(cadera=(.055*w, -.105 + .060*b, 0), giro=(2, 13*w, 7*w), torso=(-2, -17*w, -11*w), cabeza=(-5 + 7*(1 - b), 9*w, -8*w), feliz=float(.25 < t/T < .75), parpadoD=.10, parpadoI=.10, sonrie=(1, 1), boca=9 + 9*b, manoD=A('D', k), manoI=A('I', 1 - k), pieD=pie(.110, 0, .050, 26*max(0, -w), 26), pieI=pie(-.110, 0, -.010, 26*max(0, w), -26), colaF=(.75, 0, 0, 0), cola=(0, 24*w, 26*math.sin(g - .8)), orejaD=(-6*b, 0, 0), orejaI=(-6*b, 0, 0), llama=1.2 + .7*b, cubo=(.10*b, 1 + .12*b), basL=(1, -1.210, 1.130 + .070*b, .060, .22*math.sin(g + .5), 1, .02, math.sin(2*g), 0, math.cos(2*g)))
    p['tinta'][:] = [max(0, math.sin(g + TAU*i/3)) for i in range(3)]; return p
def fx_baile(t, W, pos):
    d = {}
    for i in range(3): u = (t/T_BAI + i/3) % 1.0; sg = 1 if i % 2 else -1; d[f'Nota{i}'] = (en_cab(W, pos, 0, 0, 0)*V(1, 0, 1) + V(sg*(.50 + .14*u) + .05*math.sin(TAU*u*1.5), 2.05 + .62*u, .05), rz(-.32*math.sin(TAU*u*1.5)), 1.35*nace(u, .16, .30))
    return d

# ------------------------------------------------------------------------------ cuando lo dejan solo
T_LAM = 3.60
def _lamer():
    """Se lame la zarpa, se la pasa por la oreja y, como no tiene pelo, le da un escalofrío."""
    a = con(P0(), **plantado(-.095, .030, 0), torso=(6, 6, 0), cabeza=(17, 10, 4), parpadoD=.62, parpadoI=.62, boca=10, sonrie=(.3, .3), manoD=palma('D', V(.080, 1.480, .610), (-.45, .80, .30), (0, .25, -1), .30, 'C', polo=(1.0, -.9, .1))); b = con(a, cabeza=(16, -8, 15), manoD=palma('D', V(.350, 1.900, .300), (-.50, .75, -.35), (-.25, -.35, -.9), .30, 'C', polo=(1.0, -.4, .2)), boca=0, parpadoD=.95, parpadoI=.70); b2 = con(b, cabeza=(20, -4, 19), manoD=palma('D', V(.300, 1.690, .440), (-.55, .70, -.35), (-.25, -.35, -.9), .30, 'C', polo=(1.0, -.5, .2)), orejaD=(28, 10, 0)); f = con(P0(), **plantado(-.095, .030, 0), cadera=(0, -.050, 0), torso=(7, 0, 0), cabeza=(5, 0, 0), parpadoD=1, parpadoI=1, sonrie=(-.3, -.3), grune=(.5, .5), boca=4, manoD=palma('D', V(-.060, 1.180, .400), (-.90, .35, .20), (0, 0, -1), .25, 'T', polo=(1.0, -.6, .1)), orejaD=(10, 26, 0), orejaI=(10, 26, 0), eriza=1.0)
    def suma(p, t):
        for c in (.60, .95, 1.30): k = campana(t, c, .17); p['lengua'][0] += 1.3*k; p['lengua'][1] += .5*k; mas(p, cabeza=(-9*campana(t, c + .05, .17), 0, 0), boca=8*k)
        k = tramo(t, 2.74, 3.16, .06, .10); w = math.sin(TAU*t*13); mas(p, cadera=(.006*k*w, 0, 0), torso=(0, 1.6*k*w, 1.2*k*math.sin(TAU*t*13 + 1)), cabeza=(0, 2.0*k*math.sin(TAU*t*13 + 2), 1.2*k*w), manoI=mm(.004*k*w, 0, 0))
    return claves([(0, P0()), (.42, a), (1.48, a), (1.72, b), (1.95, b2), (2.18, b), (2.42, b2), (2.70, f), (3.18, f), (T_LAM, P0())], suma=suma)
T_EST_ = 5.00
def _estudia():
    """Hace aparecer un libro de luz, lo hojea y una runa se le sale de la página: le revienta en la nariz. Lo cierra como si nada."""
    P_ = lambda l, x, y=.950, z=.520: palma(l, V(x, y, z*KB + .02), ((-.25 if l == 'D' else .25), .10, .95), (0, 1, .05), .15, 'R', polo=(1.0, -.6, -.5)); a = LI(cadera=(0, -.060, 0), giro=(2, 0, 0), torso=(7, 0, 0), cabeza=(17, 0, 3), manoD=P_('D', .250), manoI=P_('I', -.250), parpadoD=.42, parpadoI=.42, cejaD=.06, cejaI=.06, sonrie=(.4, .3), colaF=(.6, 0, 0, 0)); o_ = con(a, cabeza=(14, 0, -2), torso=(5, 0, 0), manoD=P_('D', .180, 0.990, .57), manoI=P_('I', -.180, 0.990, .57)); pa = con(a, manoD=palma('D', V(.060, 1.060, .580*KB), (-.75, .15, .64), (-.3, .5, -.8), .30, 'R', polo=(1.0, -.4, -.4)), cabeza=(15, -6, 1)); m_ = con(a, cabeza=(5, 0, -4), parpadoD=-.06, parpadoI=-.06, cejaD=.24, cejaI=.24, pupila=1.1, boca=4); b = LI(raiz=(0, .02, -.02), cadera=(0, -.050, -.040), giro=(-4, 0, 0), torso=(-9, 0, 0), cabeza=(-14, 0, 6), manoD=P_('D', .300, 0.980, .47), manoI=P_('I', -.300, 0.980, .47), parpadoD=1, parpadoI=1, boca=14, orejaD=(12, 24, 0), orejaI=(12, 24, 0), eriza=1.0, colaF=(1, 0, 0, 0)); n = LI(cabeza=(0, 12, 0), torso=(-2, 0, 0), manoD=P_('D', .110, 0.960, .51), manoI=P_('I', -.110, 0.960, .51), parpadoD=.30, parpadoI=.30, mirada=(9, 0), sonrie=(-.2, .3), cejaD=.16, cejaI=.04)
    def suma(p, t):
        k = tramo(t, .95, 3.05, .15, .10); u = (t - .95)*.95; f = u % 1; mas(p, cabeza=(0, k*(-8 + 16*min(1, f/.82) if f < .82 else 8 - 16*(f - .82)/.18), 0), mirada=(k*(-5 + 10*min(1, f/.82) if f < .82 else 5 - 10*(f - .82)/.18), 4*k)); q = tramo(t, 3.52, 3.80, .04, .08); mas(p, cabeza=(0, 14*q*math.sin(TAU*(t - 3.52)*7), 0), nariz=-3*q)
    return gesto([(.54, o_), (.80, a), (1.95, a), (2.10, pa), (2.26, a), (2.95, a), (3.10, m_), (3.30, m_), (3.40, b), (3.80, b), (4.02, n), (4.52, n)], T_EST_, suma=suma)
def fx_estudia(t, W, pos):
    d = {}; k = suave((t - .42)/.18)*(1 - suave((t - 4.34)/.14))
    if k > .01:
        c = (palma_c(W, pos, 'D', .10) + palma_c(W, pos, 'I', .10))*.5 if not (1.95 < t < 2.28) else fijo('lib', t, 1.97, (palma_c(W, pos, 'D', .10) + palma_c(W, pos, 'I', .10))*.5); c = c + V(0, .055 + .012*math.sin(TAU*t*.7), .05); ab = ps(t, .56, .84)*(1 - ps(t, 3.84, 4.00)); R = rx(-.92); d['Libro'] = (c, R, k*1.12); an = mz(1.52, .20, ab)
        for l, sg in (('D', 1), ('I', -1)): d['Tapa' + l] = (c, R @ ry(-sg*an), k*1.12)
        for t0 in (1.18, 2.08, 2.72):
            u = (t - t0)/.30
            if 0 < u < 1: d['Pagina'] = (c, R @ ry(mz(-.20, math.pi + .20, suave(u))) , k*1.12)
        for i in range(4):
            if i == 0:
                u = (t - 2.86)/.50
                if 0 < u < 1: x = en_cab(W, pos, 0, -.02, .62); q = mz(c + V(0, .10, 0), x, suave(u)) + V(.10*math.sin(TAU*u*1.5), .10*math.sin(math.pi*u), 0); d['Runa0'] = (q, ry(TAU*u), (1.1 + 1.5*u)*suave(u*6))
            else:
                u = ((t - .95)/1.25 + i/3) % 1.0
                if .95 < t < 3.2: d[f'Runa{i}'] = (c + V(.13*math.cos(TAU*(u*.8 + i/3)), .10 + .42*u, .10*math.sin(TAU*(u*.8 + i/3))), ry(TAU*u*.8), 1.15*nace(u, .2, .4))
    c2 = fijo('poof', t, 3.36, en_cab(W, pos, 0, -.02, .60)); u = (t - 3.36)/.34
    if 0 < u < 1: d['Destello0'] = (c2, rz(1.2*u), 3.2*nace(u, .15, .6))
    d.update(polvo(t, 3.38, c2, 7, .85, .80, base=0, abre=.30)); d.update(motas(t, [(c2 + V(.42*math.cos(1.05*i + .4), .36*math.sin(1.05*i + .4), .12)*(1 - (1 - min(1, max(0, (t - 3.36)/.5)))**2) - V(0, .5*max(0, t - 3.36)**2, 0), (t - 3.36)/.70, 1.4) for i in range(6)])); return d
T_CHI = 3.20
def _chispita():
    """Se le escapa una chispa y la caza como si fuera un bicho: la sigue con los ojos, le tira zarpazos y la aplasta entre las manos."""
    P_ = lambda l, x, y, z, ci=.3: palma(l, alc(l, (x, y, z)), ((-.25 if l == 'D' else .25), .70, .66), (0, -.65, .76), ci, 'R', polo=(1.0, -.6, -.3)); a = LI(cadera=(0, -.110, 0), giro=(4, 0, 0), torso=(8, 0, 0), cabeza=(2, 0, 0), manoD=P_('D', .345, 1.040, .490), manoI=P_('I', -.345, 1.040, .490), pupila=1.2, parpadoD=-.05, parpadoI=-.05, cenoD=-6, cenoI=-6, orejaD=(-10, 0, 0), orejaI=(-10, 0, 0), sonrie=(.5, .5), colaF=(1, 0, 0, 0), boca=3); z1 = con(a, manoD=P_('D', .160, 1.420, .740, .5), torso=(9, -12, 0), cabeza=(-4, -4, 0)); z2 = con(a, manoI=P_('I', -.140, 1.330, .760, .5), torso=(9, 12, 0), cabeza=(-2, 6, 0)); j = con(a, raiz=(0, .02, .02), torso=(12, 0, 0), cabeza=(6, 0, 0), manoD=palma('D', V(.055, 1.080, .700*KB), (0, .60, .80), (-1, 0, 0), .10, 'R', polo=(1.0, -.5, -.3)), manoI=palma('I', V(-.055, 1.080, .700*KB), (0, .60, .80), (1, 0, 0), .10, 'R', polo=(1.0, -.5, -.3)), parpadoD=1, parpadoI=1, grune=(.5, .5)); m_ = con(j, torso=(9, 0, 0), cabeza=(15, 0, 6), parpadoD=.30, parpadoI=.05, grune=(0, 0), sonrie=(.8, .8)); ab = con(m_, manoD=palma('D', V(.120, 1.030, .640*KB), (-.05, .35, .93), (-.45, .88, 0), .10, 'R', polo=(1.0, -.5, -.3)), manoI=palma('I', V(-.120, 1.030, .640*KB), (.05, .35, .93), (.45, .88, 0), .10, 'R', polo=(1.0, -.5, -.3)), feliz=1.0, sonrie=(1, 1), boca=8)
    def suma(p, t):
        k = tramo(t, .40, 1.86, .10, .06); x, y = _vuela(t)[:2]; mas(p, cabeza=(-28*k*(y - 1.45), 42*k*x, 0), mirada=(8*k*x*2, 0)); q = tramo(t, 1.52, 1.82, .1, .03); mas(p, cadera=(.018*q*math.sin(TAU*t*6), -.02*q, 0))
    return gesto([(.40, a), (.80, a), (.94, z1), (1.08, a), (1.28, z2), (1.42, a), (1.82, a), (1.92, j), (2.12, j), (2.34, m_), (2.52, ab), (2.80, ab)], T_CHI, suma=suma)
def _vuela(t):
    """Por dónde anda la chispa: cambia de rumbo cada vez que le tiran un zarpazo."""
    K = [(.34, V(.10, 1.20, .62)), (.62, V(-.22, 1.62, .74)), (.90, V(.13, 1.44, .84)), (.98, V(.30, 1.76, .72)), (1.24, V(-.10, 1.36, .84)), (1.32, V(-.36, 1.66, .70)), (1.60, V(.12, 1.58, .84)), (1.92, V(0, 1.13, .70*KB + .06)), (2.6, V(0, 1.13, .70*KB + .06)), (3.2, V(0, 1.13, .70*KB + .06))]; T_ = [q[0] for q in K]; X = np.array([q[1] for q in K])
    from scipy.interpolate import PchipInterpolator as PI
    global _VU
    if _VU is None: _VU = PI(T_, X)
    return _VU(min(3.2, max(.34, t)))
_VU = None
def fx_chispita(t, W, pos):
    d = {}; k = suave((t - .30)/.10)*(1 - suave((t - 1.90)/.05)) + suave((t - 2.40)/.12)*(1 - suave((t - 2.84)/.16))
    if t < 2.2: x = _vuela(t) + V(.018*math.sin(TAU*t*5.3), .018*math.sin(TAU*t*4.1 + 1), 0)
    else: x = (palma_c(W, pos, 'D', .06) + palma_c(W, pos, 'I', .06))*.5 + V(0, .10 + .02*math.sin(TAU*t*2), 0)
    if k > .01: d['Chispita'] = (x, ry(9*t) @ rz(6*t), 1.25*k*(1 + .22*math.sin(TAU*t*11)))
    d.update(motas(t, [(_vuela(max(.34, t - .055*(i + 1))) - V(0, .04*i, 0), .30 if .45 < t < 1.92 else 0, .9 - .11*i) for i in range(6)])); c = fijo('atr', t, 1.93, (palma_c(W, pos, 'D') + palma_c(W, pos, 'I'))*.5); u = (t - 1.92)/.30
    if 0 < u < 1: d['Destello0'] = (c + V(0, .02, .02), rz(u), 1.7*nace(u, .2, .6))
    return d
T_LOT = 3.40
def _loto():
    """Junta las manos, las abre, y le nace un loto de luz que se abre pétalo por pétalo. Lo huele y lo sopla."""
    H = lambda l, x, y, z, n, d=(0, .30, .95), ci=.18: palma(l, V((1 if l == 'D' else -1)*x, y, z*KB), ((1 if l == 'D' else -1)*d[0], d[1], d[2]), ((1 if l == 'D' else -1)*n[0], n[1], n[2]), ci, 'R', polo=(1.0, -.6, -.4)); a = LI(cadera=(0, -.060, 0), torso=(5, 0, 0), cabeza=(14, 0, 4), parpadoD=.85, parpadoI=.85, sonrie=(.4, .4), manoD=H('D', .040, 1.050, .610, (-1, 0, 0), (0, .75, .65), .05), manoI=H('I', .040, 1.050, .610, (-1, 0, 0), (0, .75, .65), .05), colaF=(.5, 0, 0, 0)); b = con(a, manoD=H('D', .110, 1.020, .600, (-.35, .93, 0), (-.25, .10, .95)), manoI=H('I', .110, 1.020, .600, (-.35, .93, 0), (-.25, .10, .95)), cabeza=(13, 0, -5), parpadoD=.30, parpadoI=.30, sonrie=(.9, .9), cejaD=.12, cejaI=.12, pupila=1.1); h = con(b, manoD=H('D', .110, 1.150, .600, (-.35, .93, 0), (-.25, .10, .95)), manoI=H('I', .110, 1.150, .600, (-.35, .93, 0), (-.25, .10, .95)), cabeza=(15, 0, 6), parpadoD=1, parpadoI=1, feliz=1.0, rubor=.8, sonrie=(1, 1)); s = con(b, torso=(-3, 0, 0), cabeza=(-3, 0, 0), manoD=H('D', .110, 1.160, .690, (-.35, .93, 0), (-.25, .10, .95)), manoI=H('I', .110, 1.160, .690, (-.35, .93, 0), (-.25, .10, .95)), respira=2.6, parpadoD=.5, parpadoI=.5); s2 = con(s, torso=(7, 0, 0), cabeza=(5, 0, 0), respira=-.6, boca=9, sonrie=(-.6, -.6), parpadoD=.45, parpadoI=.45, viento=.4); f = LI(cabeza=(-14, 6, 5), torso=(-3, 0, 0), sonrie=(1, .8), parpadoD=.06, parpadoI=.06, manoD=H('D', .230, 1.000, .530, (-.2, .95, 0), (.1, .15, .95), .1), manoI=H('I', .230, 1.000, .530, (-.2, .95, 0), (.1, .15, .95), .1))
    def suma(p, t): p['nariz'][0] += -2.5*(campana(t, 1.62, .10) + campana(t, 1.84, .10)); p['respira'][0] += 1.4*tramo(t, 1.5, 1.95, .2, .1)
    return gesto([(.42, a), (.60, a), (1.00, b), (1.36, b), (1.58, h), (1.98, h), (2.18, s), (2.34, s2), (2.58, s2), (2.80, f), (3.04, f)], T_LOT, suma=suma)
def fx_loto(t, W, pos):
    d = {}; c = (palma_c(W, pos, 'D', .05) + palma_c(W, pos, 'I', .05))*.5 + V(0, .05, .02); c = fijo('lot', t, 2.32, c); va = t - 2.32; k0 = suave((t - .56)/.16); L = [(j, i, n_) for j, n_ in enumerate((7, 6)) for i in range(n_)]
    for m_, (j, i, n_) in enumerate(L):
        g = TAU*(i + .5*j)/n_ + .5*t; ab = ps(t, .74 + .045*(m_ % 7) + .10*(1 - j), 1.20 + .045*(m_ % 7)); el_ = math.radians(mz(82, (18, 48)[j], ab)); di = V(math.cos(g)*math.cos(el_), math.sin(el_), math.sin(g)*math.cos(el_)); up = V(-math.cos(g)*math.sin(el_), math.cos(el_), -math.sin(g)*math.sin(el_))
        if t < 2.34: d[f'Flor{j}_{i}'] = (c + di*.012, M_(cruz(up, di), up) if False else np.column_stack([cruz(up, di), up, di]), 1.0*k0)
        else:
            u = (va - .012*m_)/.95
            if u < 1: u = max(0, u); q = c + V(math.cos(g)*(.05 + .30*u) + .05*math.sin(7*u + m_), .10*u + .52*u*u + .04*math.sin(9*u + m_), .10 + 1.05*u + .10*math.sin(g)*u); R = ry(5*u + m_) @ rx(4*u + g); d[f'Flor{j}_{i}'] = (q, R @ np.column_stack([cruz(up, di), up, di]), (1 - suave((u - .55)/.45)))
    if t < 2.5: d['FlorC'] = (c + V(0, .03, 0), ry(t), k0*(1 + .25*math.sin(TAU*t*1.7))*(1 - suave((t - 2.36)/.12)))
    d.update(motas(t, [(c + V(.16*math.cos(TAU*(t*.35 + i/6)), .06 + .34*((t*.7 + i/6) % 1.0), .16*math.sin(TAU*(t*.35 + i/6))), ((t*.7 + i/6) % 1.0) if .95 < t < 2.35 else 0, 1.0) for i in range(6)])); return d
T_ESTI = 3.20
def _estira():
    """Un bostezo gigante con estirón: se le ve hasta la última muela. El bastón también se estira, y los aros le dan la vuelta."""
    a = LI(cadera=(0, -.050, 0), torso=(6, 0, 0), cabeza=(6, 0, 0), manoD=puño('D', V(.340, 1.300, .280), (-.2, .4, -.9), (-.1, .9, .2), 'T'), manoI=puño('I', V(-.340, 1.300, .280), (.2, .4, -.9), (.1, .9, .2), 'T'), parpadoD=.7, parpadoI=.7, boca=10); g = LI(cadera=(0, .030, .040), giro=(-6, 0, 0), torso=(-18, 0, 0), cabeza=(-20, 0, 6), pieD=pie(.070, 0, .060, 22, 22), pieI=pie(-.050, 0, -.030, 22, -20), manoD=puño('D', alc('D', (.560, 1.820, -.060)), (-.2, .1, -.95), (.1, .97, .1), 'T', polo=(1.0, -.1, -.3)), manoI=puño('I', alc('I', (-.600, 1.750, -.100)), (.2, .1, -.95), (-.1, .97, .1), 'T', polo=(1.0, -.1, -.3)), parpadoD=1, parpadoI=1, boca=44, lengua=(.5, -.4), sonrie=(0, 0), orejaD=(-6, 30, 0), orejaI=(-6, 30, 0), colaF=(.25, 0, 0, .35), cola=(6, 0, 20), basL=FLO(-.980, 1.300, .100, (-.12, 1, .02)), cubo=(.20, 1.1)); r = LI(cadera=(0, -.060, 0), torso=(8, 0, 0), cabeza=(10, 0, -4), parpadoD=.60, parpadoI=.70, manoD=SUELTA_D, sonrie=(.5, .5))
    def suma(p, t): k = tramo(t, .95, 1.80, .10, .10); w = math.sin(TAU*t*13); mas(p, manoD=mm(0, .010*k*w, 0), manoI=mm(0, -.010*k*w, 0), cabeza=(0, 0, 1.2*k*w), torso=(0, 0, .8*k*w)); q = tramo(t, 2.15, 2.62, .08, .08); mas(p, boca=7*q*max(0, math.sin(TAU*t*3.6)), lengua=(.5*q*max(0, math.sin(TAU*t*3.6)), 0)); p['gira'][0] += 2*ps(t, .7, 2.1)
    return gesto([(.48, a), (.92, g), (1.82, con(g, cabeza=(-22, 0, -5))), (2.14, r), (2.66, r)], T_ESTI, suma=suma)

# ------------------------------------------------------------------------------ sentarse y dormir en el aire
def SEN(**k): return LOTO(**{**dict(y=.30, manoD=palma('D', V(.300*KB + .02, .690, .360*KB), (.10, -.15, .98), (0, 1, .10), .25, 'T', polo=(1.0, -.2, -.6)), manoI=palma('I', V(-.300*KB - .02, .690, .360*KB), (-.10, -.15, .98), (0, 1, .10), .25, 'T', polo=(1.0, -.2, -.6)), sonrie=(.5, .3), cabeza=(2, 0, 2), torso=(3, 0, -1), colaF=(0, .55, 0, 0), llama=.9), **k})
T_SEN, T_SENL, T_PAR_ = 1.10, 5.0, .95
def _sienta(): return claves([(0, P1()), (.09, con(P0(), basL=(1, *MISMO), cadera=(0, -.05, 0))), (.32, LI(cadera=(0, -.200, 0), giro=(8, 0, 0), torso=(14, 0, 0), cabeza=(6, 0, 0), manoD=palma('D', V(.460, .800, .240), (.3, -.3, .9), (0, -1, 0), .05, 'T'), manoI=palma('I', V(-.460, .800, .240), (-.3, -.3, .9), (0, -1, 0), .05, 'T'))), (.62, SEN(y=.44, torso=(-3, 0, 0), cabeza=(-4, 0, 0), sonrie=(.8, .6))), (.84, SEN(y=.25)), (T_SEN, p_sentado(0.0))])
def p_sentado(t):
    """Flota sentado con las piernas cruzadas; sube y baja con la respiración, y el bastón le hace compañía."""
    T = T_SENL; b = aire(t, T/2); s = seno(t, T); gi = curva([(0, 0), (.7, -18), (1.9, -20), (2.6, 16), (3.9, 18), (5.0, 0)], t); p = SEN(); mas(p, raiz=(0, .030*math.sin(TAU*t/T*2 - .6), 0), torso=(-2.2*b, gi*.10, .8*s), cabeza=(-1.0*b, gi, 2*s), respira=1.2*b, mirada=(gi*.25, 0), parpadoD=.85*parpadeo(t, 1.1, 3.3, 4.6), parpadoI=.85*parpadeo(t, 1.1, 3.3, 4.6), cola=(0, 8*s, 16*campana(t, 1.5, .4) + 14*campana(t, 3.6, .4)), orejaI=(0, 0, 22*campana(t, 2.3, .15))); p['basL'][2] += .035*math.sin(TAU*t/T*2 + .7); p['basL'][4] += .03*s; return p
MA = el('Fuego', 'Hielo')
def fx_flota(t, W, pos, k=1.0, T=T_SENL): c = pos['Cadera']*V(1, 0, 1) + V(0, .02, .08); return {'Piso' + MA: (c, ry(TAU/6*round(T/2.5)*t/T), .62*k*(1 + .04*math.sin(TAU*t/T*2)))}
def fx_sienta(t, W, pos): return fx_flota(0, W, pos, max(.004, suave((t - .34)/.30)))
def fx_para(t, W, pos): return fx_flota(0, W, pos, max(.004, 1 - suave(t/.26)))
T_DUE, T_DOR, T_DES = 2.20, 4.0, .90
def DOR(**k): return SEN(**{**dict(y=.20, giro=(4, 0, 0), torso=(17, 0, 6), cabeza=(30, -6, 14), parpadoD=1, parpadoI=1, sonrie=(.5, .5), boca=2, orejaD=(6, 14, 0), orejaI=(6, 14, 0), llama=.22, cubo=(-.01, .88), sello=.3, basL=(1, -.880, 1.075, .080, -.10, 1, -.04, 0, 0, 1)), **k})
def _duerme(): a = SEN(y=.27, cabeza=(12, -4, 6), parpadoD=.72, parpadoI=.78); return claves([(0, p_sentado(0.0)), (.55, a), (.95, SEN(y=.20, cabeza=(27, -5, 10), parpadoD=.96, parpadoI=.96, torso=(14, 0, 3))), (1.12, SEN(y=.31, cabeza=(4, 4, 2), parpadoD=.10, parpadoI=.10, cejaD=.1, cejaI=.1)), (1.45, a), (T_DUE, p_dormido(0.0))])
def p_dormido(t): T = T_DOR; b = aire(t, T/2, .45); p = DOR(); mas(p, raiz=(0, .045*b, 0), torso=(-4.5*b, 0, 0), cabeza=(-3.0*b, 0, 1.5*b), respira=2.4*b, boca=5*b, orejaD=(0, 0, 24*campana(t, 2.6, .14)), cola=(0, 0, 10*campana(t, 3.2, .3)), llama=.10*b); return p
def fx_dormido(t, W, pos): return junta(fx_flota(t, W, pos, .8, T_DOR), {f'Zeta{i}': (en_cab(W, pos, .34, .30, .30) + V(.30*u + .07*math.sin(TAU*u), .85*u, .08), rz(-.35*math.sin(TAU*u)), nace(u, .2, .4)*(1.1 + 1.4*u)) for i in range(3) for u in ((t/T_DOR*2 + i/3) % 1.0,)})
def _despierta():
    """Se despierta de golpe, se le corta el hechizo y cae sentado. Se vuelve a elevar con toda la dignidad que le queda."""
    z = SEN(y=.004, cadera=(0, -.545, 0), torso=(-2, 0, 0), cabeza=(-8, 8, 0), parpadoD=-.12, parpadoI=-.12, cejaD=.3, cejaI=.3, eriza=1.0, pupila=.002, boca=16, orejaD=(-10, -4, 0), orejaI=(-10, -4, 0), llama=2.0, cubo=(.25, 1)); return claves([(0, p_dormido(0.0)), (.11, z), (.30, con(z, cabeza=(-4, -8, 0), boca=8)), (.62, SEN(y=.33, cabeza=(-6, 0, 0))), (T_DES, p_sentado(0.0))])
def fx_despierta(t, W, pos): return junta(fx_flota(0, W, pos, max(.004, 1 - suave(t/.06) + suave((t - .36)/.24))), polvo(t, .10, V(0, .05, .02), 6, .8, .40, base=0, abre=.6))
def _para(): return claves([(0, p_sentado(0.0)), (.20, SEN(y=.38, torso=(4, 0, 0))), (.44, LI(raiz=(0, .02, 0), cadera=(0, -.190, 0), giro=(8, 0, 0), torso=(12, 0, 0), cabeza=(4, 0, 0), manoD=palma('D', V(.560, .860, .160), (.3, -.3, .9), (0, -1, 0), .05, 'T'), manoI=palma('I', V(-.560, .860, .160), (-.3, -.3, .9), (0, -1, 0), .05, 'T'))), (.72, con(P0(), basL=(1, *MISMO), cadera=(0, .010, 0), torso=(-4, 0, -3))), (T_PAR_, P1())])

def clips():
    II = ('I', 'I')
    return [('Saludo', T_SAL_, _saludo(), fx_saludo, 30, II), ('Risa', T_RIS, _risa(), fx_risa, 30, II), ('Enojo', T_ENO, _enojo(), fx_enojo, 30, II), ('Tristeza', T_TRI, _tristeza(), fx_tristeza, 30, II), ('Sorpresa', T_SOR, _sorpresa(), fx_sorpresa, 60, II), ('Carino', T_CAR, _carino(), fx_carino, 30, II), ('Orgullo', T_ORG, _orgullo(), fx_orgullo, 30, II), ('Baile_loop', T_BAI, p_baile, fx_baile, 30, '-'), ('Planta', T_PLA, _planta(), None, 30, ('I', '-')), ('Recoge', T_REC, _recoge(), None, 30, ('-', 'I')),
            ('Se_lame', T_LAM, _lamer(), None, 30, II), ('Estudia', T_EST_, _estudia(), fx_estudia, 30, II), ('Loto', T_LOT, _loto(), fx_loto, 30, II) if ELLA else ('Chispita', T_CHI, _chispita(), fx_chispita, 30, II), ('Se_estira', T_ESTI, _estira(), None, 30, II), ('Se_sienta', T_SEN, _sienta(), fx_sienta, 30, ('I', '-')), ('Sentado_loop', T_SENL, p_sentado, fx_flota, 30, '-'), ('Se_para', T_PAR_, _para(), fx_para, 30, ('-', 'I')), ('Se_duerme', T_DUE, _duerme(), lambda t, W, pos: fx_flota(0, W, pos, 1 - .2*suave(t/T_DUE)), 30, '-'), ('Dormido_loop', T_DOR, p_dormido, fx_dormido, 30, '-'), ('Despierta', T_DES, _despierta(), fx_despierta, 30, '-')]
