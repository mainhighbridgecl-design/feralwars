"""Lo que siente la Golden Retriever hembra y lo que hace cuando nadie la mira. Los usan sus tres clases: por eso el bastón (o la lanza) queda plantado, y el girasol también.

Sentimientos: saluda con una reverencia, se ríe tapándose la boca, se enoja con un pisotón, llora y donde cae la lágrima sale un brote, se asusta con las puntas de las orejas
paradas, regala una flor, se echa la oreja al hombro y baila cueca con pañuelo.
Gracias: entierra un hueso y se le olvida dónde; riega un brote hasta que florece; el abejorro se le para en la nariz y estornuda; deshoja una margarita; se estira; y salta
en un charco. Se sienta de lado, con la enagua abierta como un copihue, y duerme hecha un ovillo mientras le crece una flor en la oreja.
"""
from golden_retriever_hembra_pelea import *
import golden_retriever_hembra_pelea as PE
from golden_retriever_hembra_pelea import _TUMBADA
from golden_retriever_hembra_clips import _FI

BASL = (1, -.720, .884, .260, -.04, 1, .02, .4, 0, 1)                                                                   # el bastón plantado un poco más allá, para tener lugar
def GE(**k): return con(P0(), **{**dict(espL=BASL, abeja=(0, .30, 2.10, .40, 0, 0, 1)), **k})
def dosm_(c, d, n, ci=.10, w='T', po=(1.0, -.5, -.2)):
    """Las dos manos en espejo."""
    m = lambda v: tuple(V(*v)*V(-1, 1, 1)); return dict(manoD=palma('D', c, d, n, ci, w, polo=po), manoI=palma('I', m(c), m(d), m(n), ci, w, polo=po))
PIES = dict(cadera=(0, -.025, 0), giro=(0, 0, 0), torso=(0, 0, 0), cabeza=(0, 0, 0), pieD=pie(.010, 0, .040, 0, 12), pieI=pie(-.020, 0, .010, 0, -16))      # parada en los dos pies
def esta(p, W, pos, x): return pos['Torso'] + W['Torso'] @ (np.asarray(x, float) - E_['e'].P['Torso'])

# ------------------------------------------------------------------------------ lo que siente
T_SAL_ = 1.80
def _saludo():
    """Una reverencia, tomada de la enagua, y después la manito: hola, hola."""
    r = GE(**{**PIES, **dict(cadera=(0, -.165, -.030), giro=(9, 0, 0), torso=(11, 0, 0), cabeza=(11, 0, 5), pieD=pie(-.020, 0, .130, 0, 8), pieI=pie(.030, 0, -.190, 34, -20))}, **dosm_((.455, .690, .120), (.35, -.80, .30), (-.6, -.2, .7), .75, 'T', (1.0, -.1, -.6)), **{**TIERNA, 'parpadoD': .85, 'parpadoI': .85, 'boca': 3}); m = GE(**{**PIES, 'cadera': (.040, -.020, 0), 'giro': (0, 0, 4), 'torso': (-3, 0, -7), 'cabeza': (-4, 0, 10)}, manoD=palma('D', (.520, 1.400, .330), (.12, .98, .15), (-.1, -.1, 1), .02, 'T', polo=(1.0, -.6, -.3)), **FELIZ, interes=(.5, .5)); m['manoI'][:] = SUELTA
    def suma(p, t): k = tramo(t, .82, 1.52, .10, .14); w = math.sin(TAU*(t - .82)*3.4); q = p['manoD']; R = rz(-.42*k*w); q[6:9] = R @ q[6:9]; q[3:6] = R @ q[3:6]; q[0] += .045*k*w; menea(p, t, k, 2.6, 20, 2)
    return claves([(0, P0()), (.20, con(r, cadera=(0, -.030, 0), torso=(-2, 0, 0), giro=(0, 0, 0), cabeza=(-2, 0, 0), parpadoD=.05, parpadoI=.05)), (.44, r), (.62, r), (.84, m), (1.48, m), (T_SAL_, P0())], suma=suma)
T_RIS = 2.30
def _risa():
    """Se ríe tapándose la boca con la pata, y le sale por los lados: se dobla entera, y una patita golpea el suelo."""
    c = lambda **k: GE(**{**PIES, **k.pop('_', {})}, manoD=palma('D', (.075, 1.350, .690), (-.62, .70, .10), (0, -.15, -1), .30, 'C', polo=(1.0, -.8, .0)), manoI=palma('I', (-.170, .930, .410), (.90, -.05, .25), (0, .1, -1), .25, 'T', polo=(1.0, -.4, .0)), **{**dict(feliz=1.0, boca=17, sonrie=(1, 1), punta=0, rubor=.6, cejaD=.10, cejaI=.10), **k}); a = c(_=dict(cadera=(0, -.030, -.010), torso=(-5, 0, 0), cabeza=(-4, 0, 6))); b = c(_=dict(cadera=(0, -.150, -.030), giro=(9, 0, 0), torso=(18, 0, 3), cabeza=(8, 0, -8)), boca=22)
    def suma(p, t): k = tramo(t, .22, 1.92, .12, .30); w = math.sin(TAU*t*5.2); mas(p, cadera=(0, .010*k*w, 0), torso=(1.8*k*w, 0, 0), cabeza=(1.3*k*w, 0, 0), boca=3*k*w, respira=1.2*k*w); p['homb'][1] += .012*k*w; p['homb'][4] += .012*k*w; q = tramo(t, .80, 1.50, .08, .10); p['pieI'][1] += .055*q*max(0, math.sin(TAU*t*3.4)); menea(p, t, k*.8, 3.0, 20, 1)
    return claves([(0, P0()), (.22, a), (.62, b), (1.30, con(b, cabeza=(6, 0, 9))), (1.62, a), (1.92, GE(**{**PIES, 'cabeza': (-3, 0, 5)}, manoD=palma('D', (.230, 1.440, .560), (-.40, .85, .20), (-.3, 0, -1), .5, 'C', polo=(1.0, -.6, -.1)), **{**FELIZ, 'parpadoD': .8, 'boca': 9})), (T_RIS, P0())], suma=suma)
def fx_risa(t, W, pos): return {f'Nota{i}': (en_cab(W, pos, (.34 if i % 2 else -.34)*(1 + .5*u), .10 + .50*u, .28), rz(.4*math.sin(8*u + i)), 1.1*nace(u, .2, .4)) for i in range(3) for u in ((t - .35 - .42*i)/.80,) if 0 < u < 1}
T_ENO = 2.60
def _enojo():
    """Un pisotón, los brazos cruzados y la cara para otro lado. Infla los cachetes. Al rato espía a ver si ya le pidieron perdón."""
    X_ = dict(manoD=palma('D', (-.150, 1.030, .400), (-.95, .20, -.10), (0, -.3, -1), .4, 'T', polo=(1.0, -.45, .15)), manoI=palma('I', (.150, .955, .430), (.95, .20, -.10), (0, -.3, -1), .4, 'T', polo=(1.0, -.45, .15))); F = dict(punta=0, boca=0, sonrie=(-.8, -.8), cenoD=24, cenoI=24, cejaD=-.09, cejaI=-.09, parpadoD=.28, parpadoI=.28, parpB=(.3, .3), interes=(-.2, -.2))
    a = GE(**{**PIES, 'cadera': (-.030, -.010, 0), 'torso': (-5, 0, 5), 'cabeza': (2, 0, -3), 'pieD': pie(.000, .200, .130, 0, 10, 10)}, **dosm_((.430, .760, .220), (.1, -.9, .3), (-.8, 0, .4), .95, 'T', (1.0, -.1, -.6)), **{**F, 'grune': (.5, .5)}, gola=.35); z = con(a, cadera=(.010, -.070, .010), torso=(8, 0, 0), cabeza=(5, 0, 0), pieD=pie(.010, 0, .140, 0, 12), gola=.5); c = GE(**{**PIES, 'cadera': (.040, -.030, 0), 'giro': (0, -10, 5), 'torso': (-4, -8, -5), 'cabeza': (-9, -46, -4), 'pieD': pie(.010, 0, .120, 0, 12)}, **X_, **{**F, 'parpadoD': .95, 'parpadoI': .95}, gola=.25); e = con(c, cabeza=(-2, -30, -2), parpadoD=.30, parpadoI=.95, mirada=(22, 0), cejaD=.06, cenoD=6); f = con(c, cabeza=(-11, -52, -6))
    def suma(p, t): k = tramo(t, .70, 2.20, .12, .2); p['homb'][1] += .014*k*max(0, math.sin(TAU*t*1.1)); q = tramo(t, .85, 1.95, .08, .10); p['pieD'][6] += -26*q*max(0, math.sin(TAU*t*3.0)); p['cola'][1] += 20*k*math.sin(TAU*t*1.9); p['rubor'][0] += .8*k; mas(p, sonrie=(-.1*k, -.1*k))
    return claves([(0, P0()), (.13, con(P0(), espL=BASL, **F)), (.24, a), (.36, z), (.52, z), (.80, c), (1.42, c), (1.58, e), (1.86, e), (1.98, f), (2.22, f), (T_ENO, P0())], suma=suma)
def fx_enojo(t, W, pos): return junta(polvo(t, .345, V(.21, .04, .20), 5, .7, .42, abre=.5), {'Vena': (en_cab(W, pos, -.27, .36, .20), rz(.12*math.sin(TAU*t*4)), 1.35*nace((t - .34)/1.0, .10, .2)*(1 + .16*math.sin(TAU*t*4)))} if .34 < t < 1.34 else {})
T_TRI = 3.40
def _tristeza():
    """Se le caen las orejas y se abraza un codo. La lágrima cae al suelo… y ahí sale un brote. No se lo esperaba."""
    TR = dict(punta=0, boca=0, sonrie=(-1, -1), cenoD=-22, cenoI=-22, cejaD=.12, cejaI=.12, parpadoD=.34, parpadoI=.34, parpB=(.25, .25), pupila=.95, interes=(-.8, -.8), colaF=(0, 1, 0, 0, 0), orejaD=(3, 4, 0), orejaI=(3, 4, 0)); a = GE(**{**PIES, 'cadera': (0, -.075, -.010), 'giro': (5, 0, 0), 'torso': (13, 0, 0), 'cabeza': (20, 0, 6), 'pieD': pie(-.020, 0, .040, 0, -6), 'pieI': pie(.010, 0, .020, 0, 8)}, manoD=palma('D', (-.110, .960, .400), (-.92, -.10, .10), (0, 0, -1), .4, 'T', polo=(1.0, -.5, .1)), manoI=palma('I', (-.350, .780, .210), (-.10, -1, .15), (.8, 0, -.3), .35, 'T', polo=(1.0, -.2, -.6)), **TR); b = con(a, cabeza=(24, 0, -7), parpadoD=.95, parpadoI=.95); m = con(a, cadera=(0, -.150, .010), giro=(9, 0, 0), torso=(20, 0, 0), cabeza=(24, 8, 6), parpadoD=.05, parpadoI=.05, interes=(.6, .6), cejaD=.12, cejaI=.12, cenoD=-10, cenoI=-10, sonrie=(-.2, -.2), pupila=1.0, colaF=(0, .5, 0, 0, 0)); s = con(m, sonrie=(.9, .9), parpB=(.6, .6), boca=4, cabeza=(20, 8, 12), colaF=(0, 0, 0, 0, 0))
    def suma(p, t): k = tramo(t, .50, 1.70, .1, .2); q = max(0, math.sin(TAU*(t - .50)*1.7))**3; mas(p, torso=(-3*k*q, 0, 0), cabeza=(-3*k*q, 0, 0), respira=1.2*k*q); p['homb'][1] += .014*k*q; p['homb'][4] += .014*k*q; menea(p, t, tramo(t, 2.55, 3.2, .15, .15)*.7, 2.4, 18, 1)
    return claves([(0, P0()), (.45, a), (1.00, b), (1.30, a), (1.72, a), (1.98, m), (2.40, m), (2.62, s), (2.96, s), (T_TRI, P0())], suma=suma)
def fx_tristeza(t, W, pos):
    d = {}; x = V(.13, .02, .62)
    for i, (t0, sg) in enumerate(((.72, -1), (1.16, 1))):
        u = (t - t0)/.62
        if 0 < u < 1: c = en_cab(W, pos, sg*.17, -.10, .33); d[f'Gota{i}'] = (c + V(.02*sg, -.05 - 1.15*u*u, .05), I3, 1.35*nace(u, .25, .08))
    u = (t - 1.80)/1.40
    if 0 < u < 1: d['BrotG'] = (x, ry(.4) @ rz(.10*math.sin(9*u)), 1.45*suave(min(1, u/.22))*(1 + .22*campana(u, .22, .10))*(1 - suave((u - .90)/.10)))
    return junta(d, tierra(t, 1.79, x, 4, .25, .40, sem=6))
T_SOR = 1.60
def _sorpresa():
    """¡Ay! Un salto, las manos en los cachetes y las puntas de las orejas derechas para arriba. El abejorro se cae del susto."""
    H_ = dosm_((.215, 1.420, .520), (-.10, .95, .15), (-1, 0, .1), .12, 'C', (1.0, -.8, -.1)); S = dict(punta=0, boca=15, sonrie=(-.3, -.3), cenoD=-14, cenoI=-14, cejaD=.18, cejaI=.18, parpadoD=-.14, parpadoI=-.14, pupila=.30, interes=(1, 1)); a = GE(raiz=(0, .110, -.030), **{**PIES, 'cadera': (0, .020, 0), 'torso': (-9, 0, 0), 'cabeza': (-7, 0, 0), 'pieD': pie(-.040, .060, -.020, 0, -8, 44, 0, .7), 'pieI': pie(.030, .080, .030, 0, 8, 36, 0, .7)}, **H_, **S, gola=.6, orejaD=(0, -34, 0), orejaI=(0, -34, 0), colaF=(.9, 0, 0, 0, 0), falda=.3, abeja=(1, .30, 2.32, .34, 0, 1, 1)); b = con(a, raiz=(0, 0, -.045), cadera=(0, -.110, -.020), torso=(4, 0, 0), cabeza=(-2, 0, 0), pieD=pie(-.040, 0, -.010, 0, -8), pieI=pie(.030, 0, -.020, 0, 8), falda=0, orejaD=(0, -8, 0), orejaI=(0, -8, 0), abeja=(1, .55, .85, .62, 160, 1, 1)); c = GE(**{**PIES, 'cadera': (0, -.045, -.020), 'torso': (3, 0, 0), 'cabeza': (4, 0, 6)}, raiz=(0, 0, -.030), manoD=palma('D', (.110, 1.110, .370), (-.80, .50, .10), (0, 0, -1), .15, 'T', polo=(1.0, -.5, .1)), manoI=palma('I', (-.350, .800, .230), (-.05, -1, .15), (.8, 0, -.3), .3, 'T', polo=(1.0, -.2, -.6)), punta=0, boca=8, sonrie=(.4, .4), parpadoD=.9, parpadoI=.9, cejaD=.08, cejaI=.08, cenoD=-8, cenoI=-8, interes=(.1, .1), abeja=(1, .50, 1.80, .66, -140, 1, 1))
    def suma(p, t): k = tramo(t, .30, .80, .05, .15); mas(p, cabeza=(0, 1.3*k*math.sin(TAU*t*13), 0), torso=(0, .8*k*math.sin(TAU*t*13), 0))
    return claves([(0, P0()), (.110, a), (.240, b), (.80, b), (1.06, c), (1.28, c), (T_SOR, P0())], suma=suma)
def fx_sorpresa(t, W, pos): return junta({'Admira': (en_cab(W, pos, 0, .62, .14), rz(.10*math.sin(TAU*t*5)), 1.5*nace((t - .06)/.80, .12, .2))} if .06 < t < .86 else {}, petalos(t, .10, en_cab(W, pos, .1, .35, .1), 5, .55, .8, sube=.3))
T_CAR = 3.20
def _carino():
    """Se saca una flor de la corona, la huele y la regala con las dos manos, colorada hasta las orejas."""
    a = GE(**{**PIES, 'cadera': (.030, -.020, 0), 'giro': (0, 0, 4), 'torso': (-3, 0, -6), 'cabeza': (2, -8, -10)}, manoD=palma('D', (.300, 1.720, .300), (-.35, .90, .10), (-.8, 0, -.5), .5, 'C', polo=(1.0, -.3, -.2)), **TIERNA); a['manoI'][:] = SUELTA; hu = GE(**{**PIES, 'cadera': (.020, -.030, 0), 'torso': (2, 0, -3), 'cabeza': (6, 0, 5)}, manoD=palma('D', (.095, 1.215, .640), (-.55, .75, .20), (-.4, .2, -.9), .6, 'T', polo=(1.0, -.7, -.1)), **{**TIERNA, 'parpadoD': 1, 'parpadoI': 1, 'boca': 0}); hu['manoI'][:] = SUELTA; of = GE(**{**PIES, 'cadera': (0, -.080, .030), 'giro': (6, 0, 0), 'torso': (10, 0, 0), 'cabeza': (6, -4, 10), 'pieD': pie(-.040, 0, .060, 0, -8), 'pieI': pie(.020, 0, .010, 0, 10)}, **dosm_((.060, 1.030, .760), (-.25, .45, .85), (-.6, .7, -.3), .45, 'R', (1.0, -.6, -.1)), **{**TIERNA, 'rubor': 1.0, 'boca': 7}); fe = con(of, feliz=1.0, cabeza=(-3, 4, -9), torso=(4, 0, 0), cadera=(0, -.050, .020), boca=13)
    def suma(p, t): k = tramo(t, 1.50, 2.75, .15, .2); w = math.sin(TAU*t*1.25); mas(p, giro=(0, 7*k*w, 0), torso=(0, -3*k*w, 0), cadera=(.012*k*w, 0, 0)); menea(p, t, k*.8, 2.6, 20, 0); q = tramo(t, .82, 1.24, .1, .1); mas(p, nariz=-3*q*math.sin(TAU*t*4), respira=1.4*q)
    return claves([(0, P0()), (.36, a), (.52, a), (.84, hu), (1.24, hu), (1.56, of), (2.02, of), (2.24, fe), (2.72, fe), (T_CAR, P0())], suma=suma)
def fx_carino(t, W, pos):
    d = {}
    if .40 < t < 2.92: c = palma_c(W, pos, 'D'); k = suave((t - 1.40)/.18); up = uni(mz(V(-.2, 1, .2), V(0, .75, .65), k)); d['MargaG'] = (c + V(-.02 - .05*k, .16, .03 + .03*k), lleva(Y1, up), 1.0*nace((t - .40)/2.52, .06, .06)); d.update({f'PetM{i}': (d['MargaG'][0] + lleva(Y1, up) @ (V(math.sin(g), .04, math.cos(g))*.060), lleva(Y1, up) @ ry(g), d['MargaG'][2]) for i in range(8) for g in (TAU*i/8,)})
    for i in range(3): u = (t - 1.95 - .26*i)/.95; d.update({f'Corazon{i}': (en_cab(W, pos, (.30, -.32, .04)[i], .26, .30) + V(.06*math.sin(6*u + i), .60*u, .10), rz(.2*math.sin(5*u + i)), 1.25*nace(u, .2, .35))} if 0 < u < 1 else {})
    return d
T_ORG = 2.90
def _orgullo():
    """Manos a la cintura, pecho al frente y la oreja al hombro, así, con un solo golpe de cabeza. Clin."""
    C_ = dict(manoD=CINTURA, manoI=espejo_(CINTURA)); S = dict(punta=0, boca=3, sonrie=(.95, .45), cejaD=.12, cejaI=.03, cenoD=-6, cenoI=3, parpadoD=.30, parpadoI=.42); a = GE(**{**PIES, 'cadera': (0, .005, .010), 'giro': (-3, 0, 0), 'torso': (-11, 0, 0), 'cabeza': (-9, 0, 0), 'pieD': pie(.060, 0, .060, 0, 22), 'pieI': pie(-.070, 0, -.010, 0, -26)}, **C_, **S, gola=.25, colaF=(.5, 0, 0, 0, 0)); m = con(a, manoD=palma('D', (.400, 1.340, .300), (.10, .85, -.30), (.6, 0, -.8), .15, 'C', polo=(1.0, -.6, -.2)), cabeza=(-4, -10, -12)); f = con(a, manoD=palma('D', (.640, 1.560, .020), (.60, .70, -.35), (.4, .2, .9), .0, 'T', polo=(1.0, -.3, -.4)), cabeza=(-13, 22, 12), torso=(-12, 8, 0), orejaD=(0, -50, 0), parpadoD=.98, parpadoI=.98); g = con(a, cabeza=(-10, 12, 8), parpadoD=.98, parpadoI=.10, boca=8, sonrie=(1, .7), pupila=.9)
    def suma(p, t): mas(p, respira=1.2*tramo(t, .35, 2.4, .2, .3)); mece(p, t, 1.45, tramo(t, .4, 2.5, .2, .2))
    return claves([(0, P0()), (.36, a), (.70, a), (.98, m), (1.18, f), (1.36, con(f, orejaD=(0, -14, 0))), (1.66, g), (2.30, g), (T_ORG, P0())], suma=suma)
def fx_orgullo(t, W, pos): return junta({f'Destello{i}': (en_cab(W, pos, *x), rz(1.8*(t - t0)), 1.5*nace((t - t0)/.60, .25, .5)) for i, (t0, x) in enumerate(((1.20, (.52, .10, .20)), (1.70, (-.30, .22, .34)), (1.36, (.60, .42, .05)))) if t0 < t < t0 + .60}, petalos(t, 1.16, en_cab(W, pos, .45, .0, .1), 5, .5, .85, sube=.4))
T_BAI = 1.92
def p_baile(t):
    """Una cueca: el pañuelo en alto, la otra mano en la cintura, y el zapateo que no levanta los pies del suelo."""
    T = T_BAI; a = TAU*t/T; w, c = math.sin(a), math.cos(a); z = TAU*t/T*4; h = abs(math.sin(z/2)); p = GE(**{**PIES, 'cadera': (.055*w, -.075 + .030*h, .035*c), 'giro': (2, 26*w, 5*math.sin(a + .4)), 'torso': (-2, -10*w, -9*math.sin(a + .4)), 'cabeza': (-4 + 2*h, 14*math.sin(a + .5), 10*c)}, manoD=palma('D', (.620 + .10*math.sin(a + .3), 1.640 + .05*math.sin(2*a), .200 + .10*c), (.25*c, .90, .30), (-.3, -.2, .9), .75, 'T', polo=(1.0, -.4, -.3)), manoI=espejo_(CINTURA), **{**FELIZ, 'boca': 12 + 4*h, 'rubor': .4}, falda=.12, abeja=(1, .62*math.cos(a), 2.18 + .08*math.sin(2*a), .55*math.sin(a), math.degrees(-a), 1, 1))
    for l, f, sg in (('D', 0.0, 1), ('I', math.pi, -1)): q = max(0, math.sin(z/1 + f)); p['pie' + l][:] = pie(sg*.015 + .045*w, .050*q, .050*sg*c + .03, 0, sg*10 + 24*w, -10*q)
    p['manoI'][0:3] += (0, 0, 0); menea(p, t, .7, 2/T, 20, 0); return p
def fx_baile(t, W, pos): a = TAU*t/T_BAI; c = palma_c(W, pos, 'D') + V(0, .055, .02); return {'PanoG': (c + V(0, .02, 0), rz(1.15*math.sin(2*a + .6)) @ rx(-.55 + .45*math.cos(2*a)) @ ry(a), 1.35), **{f'Nota{i}': (V((.75 if i % 2 else -.78) + .10*math.sin(5*u), 1.05 + .85*u, .25), rz(.35*math.sin(7*u + i)), 1.3*nace(u, .2, .35)) for i in range(3) for u in ((t/T_BAI + i/3) % 1.0,)}}

# ------------------------------------------------------------------------------ lo que hace sola
T_ENT = 7.40
def _entierra():
    """Entierra un hueso, lo tapa, le da tres palmaditas y se sacude las manos. Listo. ¿Y dónde era que lo enterré? Ahí le sale la flor."""
    J = lambda y, z, ci=.4, d=(-.30, -.55, .75), n=(-.6, .3, .7): dosm_((.150, y, z), d, n, ci, 'R', (1.0, .1, -.4)); AG = dict(giro=(17, 0, 0), torso=(29, 0, 0), cabeza=(12, 0, 0), pieD=pie(.060, 0, .060, 0, 24), pieI=pie(-.060, 0, -.060, 26, -26)); hu = GE(**{**PIES, 'cadera': (0, -.040, 0), 'cabeza': (10, 0, 6)}, **dosm_((.130, 1.000, .560), (-.35, .25, .90), (-.4, .9, 0), .55, 'T', (1.0, -.6, -.2)), **{**TIERNA, 'boca': 8, 'punta': 0})
    ca = lambda k: GE(**{**PIES, **AG, 'cadera': (.012*k, -.300, -.010), 'torso': (29, 6*k, 0)}, manoD=palma('D', (.150, .260 - .10*k, .520 - .10*k), (-.10, -.75, .55 - .5*k), (0, -.6, -.8), .5, 'R', polo=(1.0, .1, -.4)), manoI=palma('I', (-.150, .260 + .10*k, .520 + .10*k), (.10, -.75, .55 + .5*k), (0, -.6, -.8), .5, 'R', polo=(1.0, .1, -.4)), punta=1, boca=0, interes=(.6, .6), sonrie=(.6, .6)); me = GE(**{**PIES, **AG, 'cadera': (0, -.320, .000)}, **J(.240, .560), punta=1, boca=0, sonrie=(.8, .8)); ta = GE(**{**PIES, **AG, 'cadera': (0, -.310, .000)}, **dosm_((.110, .200, .600), (-.10, -.20, .95), (0, -1, -.2), .05, 'R', (1.0, .1, -.4)), punta=1, boca=0, sonrie=(.8, .8))
    sa = GE(**{**PIES, 'cadera': (.030, -.025, 0), 'giro': (0, 0, 4), 'torso': (-3, 0, -6), 'cabeza': (2, 0, 6)}, **dosm_((.050, 1.060, .480), (-.10, .75, .65), (-1, 0, 0), .05, 'T', (1.0, -.5, -.1)), **{**FELIZ, 'feliz': 1.0, 'boca': 6}); br = lambda y, r=0: GE(**{**PIES, 'cadera': (.030, -.020, 0), 'giro': (0, y*.25, 4), 'torso': (-2, y*.3, -6), 'cabeza': (-4 + r, y, 4)}, punta=1, boca=0, sonrie=(.2, .2), interes=(.7, .7), cejaD=.12, cejaI=-.02, cenoD=-8, cenoI=6, mirada=(y*.3, 0), colaF=(0, 0, 0, 0, 1)); ra = con(br(-8, 6), manoD=palma('D', (.330, 1.800, .150), (-.70, .60, -.10), (-.6, -.7, 0), .45, 'C', polo=(1.0, -.1, -.2)), cejaI=.10, cenoI=-6); ve = GE(**{**PIES, 'cadera': (0, -.120, -.010), 'giro': (7, 0, 0), 'torso': (13, 0, 0), 'cabeza': (22, 0, 8)}, **dosm_((.250, .900, .400), (-.2, .6, .75), (-.7, -.3, .6), .1, 'T'), **{**TIERNA, 'boca': 14, 'interes': (1, 1), 'pupila': 1.0}, colaF=(.5, 0, 0, 0, 0)); fi = con(ve, cadera=(0, -.040, 0), torso=(2, 0, 0), cabeza=(4, 0, -8), feliz=1.0, **dosm_((.100, 1.120, .470), (-.35, .80, .45), (-.8, 0, .5), .1, 'T', (1.0, -.6, -.1)))
    def suma(p, t):
        k = tramo(t, .85, 1.95, .05, .08); w = math.sin(TAU*(t - .85)*3.6); mas(p, manoD=(0, -.075*k*w, -.105*k*w, *[0]*14), manoI=(0, .075*k*w, .105*k*w, *[0]*14), torso=(0, 5*k*w, 0), cadera=(.012*k*w, 0, 0), cola=(0, 16*k*w, 0)); q = tramo(t, 2.72, 3.42, .05, .05); h = abs(math.sin(TAU*(t - 2.72)*2.15)); mas(p, manoD=mm(0, .085*q*h, 0), manoI=mm(0, .085*q*h, 0), torso=(-2*q*h, 0, 0)); r = tramo(t, 3.72, 4.30, .05, .08); v = math.sin(TAU*(t - 3.72)*3.2); mas(p, manoD=mm(.010*r, .045*r*v, 0), manoI=mm(-.010*r, -.045*r*v, 0)); u = tramo(t, 5.10, 5.72, .08, .08); p['manoD'][1] += .028*u*math.sin(TAU*t*4.5); menea(p, t, tramo(t, 6.15, 7.1, .15, .15), 2.8, 22, 2)
    return claves([(0, P0()), (.36, hu), (.62, hu), (.84, ca(0)), (1.94, ca(0)), (2.16, me), (2.40, me), (2.60, ta), (3.42, ta), (3.70, sa), (4.30, sa), (4.52, br(30)), (4.80, br(34)), (5.00, br(-30)), (5.10, ra), (5.72, ra), (5.98, ve), (6.40, ve), (6.62, fi), (6.98, fi), (T_ENT, P0())], suma=suma)
HOYO = V(0, .0, .640)
def fx_entierra(t, W, pos):
    d = {}; m = .5*(palma_c(W, pos, 'D') + palma_c(W, pos, 'I'))
    if .16 < t < .80: d['HuesoG'] = (m + V(0, .035, .02), rz(.12*math.sin(5*t)), 1.0*nace((t - .16)/.64, .22, .04))
    elif .80 <= t < 2.05: d['HuesoG'] = (V(-.52, .055, .50), ry(.5), 1.0)
    elif 2.05 <= t < 2.62: k = suave((t - 2.05)/.16); q = suave((t - 2.36)/.18); d['HuesoG'] = (mz(mz(V(-.52, .055, .50), m + V(0, .02, .02), k), HOYO + V(0, .015, 0), q), ry(.5*(1 - k)), 1.0)
    h = suave((t - .95)/.80)*(1 - suave((t - 2.60)/.12)); mo = suave((t - 2.56)/.16)*(1 - suave((t - 7.15)/.15))
    if h > .02: d['HoyoG'] = (HOYO, I3, 1.05*h)
    if mo > .02: d['MontonG'] = (HOYO, I3, V(1, 1 - .30*tramo(t, 2.72, 7.3, .5, .05), 1)*mo)
    u = (t - 5.62)/1.60
    if 0 < u < 1: s = suave(min(1, u/.26)); d['FlorG0'] = (HOYO + V(0, .06, 0), rz(.09*math.sin(8*u)) @ ry(-.2), 1.15*s*(1 + .16*campana(u, .26, .10))*(1 - suave((u - .94)/.06)))
    for i in range(12):
        t0 = .98 + .085*i; v = (t - t0)/.55
        if 0 < v < 1: sg = 1 if i % 2 else -1; d[f'Tierra{i}'] = (HOYO + V(sg*(.10 + .30*v), .10 + 1.15*v - 1.45*v*v, -.15 - .85*v), rx(7*v + i) @ rz(5*v), 1.5*nace(v, .1, .2))
    if 5.05 < t < 5.85: d['Admira'] = (en_cab(W, pos, .05, .62, .10), rz(.2), .0021)
    return d
T_RIE = 4.60
def _riega():
    """Riega un brote y lo mira crecer. Crece, crece… ¡plop! Le aplaude."""
    a = GE(**{**PIES, 'cadera': (.030, -.035, 0), 'giro': (0, -10, 4), 'torso': (4, -6, -5), 'cabeza': (15, -4, 6)}, manoD=puño('D', (.330, 1.010, .520), (-.15, .25, .95), (.30, .85, -.2), 'T', polo=(1.0, -.6, -.3)), punta=1, boca=0, sonrie=(.9, .9), parpB=(.5, .5), interes=(.3, .3)); a['manoI'][:] = palma('I', (-.340, .800, .230), (-.05, -1, .15), (.8, 0, -.3), .3, 'T', polo=(1.0, -.2, -.6)); r = con(a, cabeza=(18, -4, 10)); v = GE(**{**PIES, 'cadera': (0, -.260, -.010), 'giro': (11, 0, 0), 'torso': (18, 0, 0), 'cabeza': (17, -3, -7), 'pieD': pie(.010, 0, .100, 0, 12), 'pieI': pie(-.030, 0, -.110, 34, -16)}, **dosm_((.215, .720, .330), (-.35, .30, .85), (0, -1, .2), .1, 'T', (1.0, -.1, -.6)), punta=1, boca=0, sonrie=(.7, .7), interes=(.8, .8), pupila=.95); pl = con(v, cadera=(0, -.090, -.030), giro=(2, 0, 0), torso=(0, 0, 0), cabeza=(8, 0, 6), pieI=pie(-.030, 0, -.060, 6, -16), **dosm_((.070, 1.160, .500), (-.12, .75, .65), (-1, 0, 0), .0, 'T', (1.0, -.5, -.1)), **{**FELIZ, 'boca': 15, 'interes': (1, 1), 'punta': 0}, orejaD=(0, -18, 0), orejaI=(0, -18, 0))
    def suma(p, t):
        k = tramo(t, .62, 2.00, .14, .14); q = p['manoD']; R = rx(math.radians(46*k)); q[3:6], q[6:9] = R @ q[3:6], R @ q[6:9]; q[1] += .05*k; mas(p, manoD=(.014*k*math.sin(TAU*t*1.5), 0, .010*k*math.cos(TAU*t*1.5), *[0]*14)); c = tramo(t, 3.12, 4.05, .06, .1); w = abs(math.sin(TAU*(t - 3.12)*2.2)); mas(p, manoD=mm(.11*c*w, 0, 0), manoI=mm(-.11*c*w, 0, 0)); menea(p, t, c, 2.8, 22, 2)
    return claves([(0, P0()), (.42, a), (.70, r), (1.95, r), (2.20, a), (2.46, v), (2.92, con(v, cabeza=(13, -3, 6))), (3.12, pl), (4.05, pl), (T_RIE, P0())], suma=suma)
MATA = V(.12, .0, .900)
def fx_riega(t, W, pos):
    d = {}; k = nace((t - .12)/2.20, .14, .12)
    if k > .02:
        p = palma_c(W, pos, 'D'); a = uni(W['ManoD'] @ E_['e'].ma['D']['a']); h = uni(V(MATA[0] - p[0], 0, MATA[2] - p[2])); inc = math.asin(max(-1, min(1, -a[1]))); R_ = lleva(Z_, h) @ rx(inc); o = p + R_ @ V(0, -.115, .090)*1.25; pico = o + R_ @ V(0, .095, .255)*1.25; d['RegaderaG'] = (o, R_, 1.25*k); z = tramo(t, .84, 1.96, .06, .10)
        if z > .02:
            for i in range(10): u = (t*2.4 + i/10) % 1.0; g = i*2.4; y = pico[1]*(1 - u*u) + .15*u*(1 - u); x = pico + (MATA - pico)*V(1, 0, 1)*(.25 + .75*u) + V(.05*math.cos(g), 0, .05*math.sin(g))*(.4 + u); d[f'Rocio{i}'] = (V(x[0], max(.03, y), x[2]), lleva(Y1, uni(V(0, 1, 0) - h*.35*(1 - u))), 1.9*z*nace(u, .06, .12))
    b = suave((t - .10)/.25)*(1 - suave((t - 3.05)/.06)); cr = 1 + .60*suave((t - 1.10)/1.75)
    if b > .02: d['BrotG'] = (MATA, ry(.3) @ rz(.10*math.sin(TAU*t*1.1)*(1 + 2*tramo(t, 2.75, 3.10, .1, .02)*math.sin(TAU*t*7))), 1.15*b*cr)
    u = (t - 3.04)/1.42
    if 0 < u < 1: d['FlorG1'] = (MATA, ry(-.25) @ rz(.08*math.sin(9*u)), 1.25*suave(min(1, u/.10))*(1 + .28*campana(u, .11, .08))*(1 - suave((u - .92)/.08)))
    return junta(d, petalos(t, 3.05, MATA + V(0, .5, 0), 6, .5, .9, sube=.5))
T_ABE = 4.90
def _abejorro():
    """El abejorro se le para en la nariz. Ella se queda tiesa, bizca, aguantando… aguantando… ¡ACHÍS! Perdón, perdón."""
    q = lambda **k: GE(**{**PIES, **{x: k.pop(x) for x in list(k) if x in PIES}}, **k); mir = q(cabeza=(-8, 10, 0), torso=(-3, 0, 0), punta=1, boca=0, interes=(1, 1), mirada=(8, 8), cejaD=.10, cejaI=.10, sonrie=(.7, .7)); tie = q(cabeza=(-6, 0, 0), torso=(-5, 0, 0), cadera=(0, -.010, -.010), **dosm_((.480, .860, .200), (.75, -.20, .55), (0, -1, 0), .0, 'T', (1.0, -.2, -.6)), punta=0, boca=0, interes=(1, 1), mirada=(0, -13), cejaD=.16, cejaI=.16, parpadoD=-.08, parpadoI=-.08, pupila=.45, sonrie=(-.1, -.1)); as_ = con(tie, cabeza=(-24, 0, 0), torso=(-13, 0, 0), cadera=(0, .000, -.030), boca=17, parpadoD=.85, parpadoI=.85, cenoD=-16, cenoI=-16, gola=.4, mirada=(0, 0)); ac = q(cadera=(0, -.190, -.070), giro=(16, 0, 0), torso=(30, 0, 0), cabeza=(26, 0, 0), **dosm_((.420, .800, -.080), (.55, -.40, -.60), (0, -.6, -.8), .2, 'T', (1.0, .1, -.7)), punta=0, boca=24, parpadoD=1, parpadoI=1, cenoD=14, cenoI=14, gola=.7, orejaD=(0, -40, 0), orejaI=(0, -40, 0), pieD=pie(.010, 0, .080, 0, 12), pieI=pie(-.030, 0, -.110, 24, -18)); bu = q(cadera=(0, -.035, 0), cabeza=(-6, 20, 4), torso=(0, 5, 0), **dosm_((.230, 1.330, .560), (-.15, .90, .30), (-.9, 0, .3), .1, 'C', (1.0, -.7, -.1)), punta=0, boca=9, sonrie=(-.3, -.3), interes=(.8, .8), cejaD=.14, cejaI=.14, cenoD=-14, cenoI=-14, mirada=(8, 6)); pe = q(cadera=(.03, -.030, 0), cabeza=(3, 4, 10), torso=(3, 0, -4), **dosm_((.045, 1.110, .460), (-.05, .85, .50), (-1, 0, 0), .0, 'T', (1.0, -.5, -.1)), feliz=1.0, boca=10, sonrie=(1, 1), rubor=.8, punta=0)
    B = lambda K, t: ruta(K, t)
    def f(t):
        p = K_(t); k = tramo(t, .30, 4.70, .25, .20); n = V(0, 1.690, .700)
        if t < 1.10: x, g = B([(.25, (.28, 2.06, .36)), (.60, (.50, 2.10, .70)), (.90, (.12, 1.90, .92)), (1.12, tuple(n + V(0, .02, 0)))], t); vuela(p, k, x, g, 1 - .9*suave((t - 1.02)/.08))
        elif t < 2.66: vuela(p, k, n + V(0, .012, -.010*suave((t - 2.05)/.3)) + V(0, .10*suave((t - 2.12)/.28), -.16*suave((t - 2.12)/.28)), 180, .10 + .9*campana(t, 1.62, .10))
        elif t < 3.30: u = (t - 2.66)/.64; q = 1 - (1 - u)**2; vuela(p, k, n + V(.10, .10, -.17) + V(.30*q, .35*math.sin(math.pi*u) - .10*u, 1.10*q), 180 + 1080*q, 1.0)
        else: x, g = B([(3.25, (.42, 1.68, 1.66)), (3.70, (.60, 1.86, 1.10)), (4.15, (.40, 2.12, .60)), (4.62, (.28, 2.06, .36))], t); vuela(p, k, x, g)
        j = tramo(t, 1.40, 2.10, .1, .1); mas(p, nariz=-7*j*math.sin(TAU*t*4), cabeza=(0, 0, 1.2*j*math.sin(TAU*t*9))); r = tramo(t, 3.62, 4.25, .06, .1); mas(p, manoD=mm(0, .02*r*math.sin(TAU*t*3), .02*r*math.sin(TAU*t*3)), manoI=mm(0, .02*r*math.sin(TAU*t*3), .02*r*math.sin(TAU*t*3)), torso=(3*r*abs(math.sin(TAU*t*1.5)), 0, 0)); return p
    K_ = claves([(0, P0()), (.42, mir), (.92, con(mir, cabeza=(-6, 2, 0), mirada=(1, 3))), (1.16, tie), (2.06, tie), (2.44, as_), (2.58, con(as_, cabeza=(-27, 0, 0))), (2.68, ac), (2.90, ac), (3.14, bu), (3.42, bu), (3.64, pe), (4.24, pe), (T_ABE, P0())]); return f
def fx_abejorro(t, W, pos):
    c = en_cab(W, pos, 0, -.10, .58); d = gotas(t, 2.665, c, 8, .30, .38, alto=.3, hacia=V(0, -.10, .65)); u = (t - 2.665)/.40
    if 0 < u < 1: d['Nube'] = (c + V(0, -.05, .10 + .50*u), ry(3*u), (.7 + 1.6*u)*nace(u, .1, .6))
    return junta(d, petalos(t, 2.68, en_cab(W, pos, 0, .30, .10), 8, .8, 1.0, sube=.5), {'Admira': (en_cab(W, pos, .30, .55, .10), rz(-.15), 1.1*nace((t - 1.18)/.55, .15, .25))} if 1.18 < t < 1.73 else {})
T_DEH = 5.40
def _deshoja():
    """Me quiere, no me quiere, me quiere mucho… Los ojos van con cada pétalo. ¡Me quiere!"""
    a = GE(**{**PIES, 'cadera': (.040, -.030, 0), 'giro': (0, 0, 5), 'torso': (2, 0, -7), 'cabeza': (13, 0, 7), 'pieI': pie(-.020, 0, .100, 0, -24)}, manoD=palma('D', (.110, 1.030, .520), (-.55, .55, .55), (-.4, .5, -.7), .65, 'T', polo=(1.0, -.6, -.1)), manoI=palma('I', (-.130, 1.120, .560), (.65, .30, .60), (.3, -.5, -.8), .45, 'T', polo=(1.0, -.6, -.1)), punta=1, boca=0, sonrie=(.6, .6), interes=(.2, .2), pupila=.85); fin = GE(raiz=(0, .080, 0), **{**PIES, 'cadera': (0, .015, 0), 'torso': (-8, 0, 0), 'cabeza': (-8, 0, 6), 'pieD': pie(-.040, .050, -.020, 0, 6, 46, 0, .7), 'pieI': pie(.030, .030, .020, 0, -6, 30, 0, .7)}, manoD=puño('D', (.480, 1.480, .260), (.10, 1, .05), (.2, -.1, 1), 'T', polo=(1.0, -.3, -.3)), manoI=puño('I', (-.300, 1.080, .400), (.10, 1, .05), (-.2, -.1, 1), 'T', polo=(1.0, -.5, -.2)), **{**FELIZ, 'boca': 20, 'interes': (1, 1), 'punta': 0}, feliz=1.0, falda=.3, orejaD=(0, -32, 0), orejaI=(0, -32, 0)); ab = GE(**{**PIES, 'cadera': (.020, -.035, 0), 'torso': (0, 0, 0), 'cabeza': (6, 0, 10)}, manoD=palma('D', (-.040, 1.120, .400), (-.80, .50, .10), (0, 0, -1), .4, 'T', polo=(1.0, -.5, .1)), manoI=palma('I', (.040, 1.050, .420), (.80, .50, .10), (0, 0, -1), .4, 'T', polo=(1.0, -.5, .1)), feliz=1.0, boca=6, sonrie=(1, 1), rubor=1.0, punta=0)
    def suma(p, t):
        k = tramo(t, .62, 3.60, .1, .1)
        if k > 0:
            for i in range(8):
                t0 = .72 + .36*i; u = (t - t0)/.36
                if 0 <= u < 1: s = math.sin(math.pi*min(1, u*1.25))**2; mas(p, manoI=(-.13*s, .05*s, .04*s, *[0]*14)); si = 1 if i % 2 else -1; e = suave(min(1, u*3))*(1 - suave((u - .8)/.2)); mas(p, cabeza=(0, 3*si*e, 7*si*e), cejaD=.07*e*(si > 0), cejaI=.07*e*(si > 0), cenoD=8*e*(si < 0), cenoI=8*e*(si < 0), sonrie=(.5*si*e, .5*si*e))
        w = tramo(t, 4.10, 5.0, .15, .15); mas(p, giro=(0, 9*w*math.sin(TAU*t*1.3), 0)); menea(p, t, tramo(t, 3.7, 5.0, .1, .15), 2.8, 24, 1)
    return claves([(0, P0()), (.50, a), (3.58, a), (3.74, con(fin, raiz=(0, 0, 0), cadera=(0, -.130, 0), torso=(8, 0, 0), falda=0, orejaD=(0, 0, 0), orejaI=(0, 0, 0), pieD=pie(.010, 0, .040, 0, 12), pieI=pie(-.020, 0, .010, 0, -16))), (3.88, fin), (4.04, con(fin, raiz=(0, 0, 0), cadera=(0, -.060, 0), falda=0, pieD=pie(.010, 0, .040, 0, 12), pieI=pie(-.020, 0, .010, 0, -16))), (4.28, ab), (4.92, ab), (T_DEH, P0())], suma=suma)
def fx_deshoja(t, W, pos):
    d = {}; k = nace((t - .22)/4.95, .05, .05)
    if k < .02: return {}
    c = palma_c(W, pos, 'D'); up = uni(mz(V(-.10, .85, .45), V(0, 1, .1), suave((t - 3.7)/.2))); R_ = lleva(Y1, up); o = c + up*.175 + V(0, 0, .03); d['MargaG'] = (o, R_, 1.15*k); I_ = palma_c(W, pos, 'I')
    for i in range(8):
        t0 = .72 + .36*i + .07; g = TAU*i/8 + .6; q = o + R_ @ (V(math.sin(g), .035, math.cos(g))*.068)
        if t < t0: d[f'PetM{i}'] = (q, R_ @ ry(g), 1.15*k)
        else:
            u = (t - t0)/1.15; h = suave(min(1, (t - t0)/.10)); x = mz(q, I_ + V(.03, .04, .03), h) if t < t0 + .12 else None
            if x is not None: _FI[f'pm{i}'] = x.copy()
            x = _FI.get(f'pm{i}', I_)
            if t >= t0 + .12: v = (t - t0 - .12)/1.05; x = x + V(-.16*v + .07*math.sin(6*v + i), -1.02*v*v - .05*v, .10*v)
            if u < 1: d[f'PetM{i}'] = (x, R_ @ ry(g + 5*u) @ rx(4*u), 1.15*nace(u, .001, .12))
    for i in range(3): u = (t - 3.92 - .22*i)/.95; d.update({f'Corazon{i}': (en_cab(W, pos, (.32, -.34, .04)[i], .30, .28) + V(.06*math.sin(6*u + i), .62*u, .08), rz(.2*math.sin(5*u + i)), 1.35*nace(u, .2, .35))} if 0 < u < 1 else {})
    return d
T_ESTI = 3.20
def _estira():
    """Como si recién saliera el sol: en puntas de pie, los brazos hasta donde lleguen, un bostezo enorme y la cadera, crac, a su lugar."""
    A = lambda y, x=.33, d=.15: dosm_((x, y, .240), (-d, .97, .10), (0, .2, 1), .05, 'T', (1.0, -.1, -.3)); a = GE(**{**PIES, 'cadera': (0, -.070, 0), 'giro': (6, 0, 0), 'torso': (10, 0, 0), 'cabeza': (10, 0, 0)}, **dosm_((.180, .900, .420), (-.7, .1, .6), (0, .3, -.9), .8, 'T'), parpadoD=.6, parpadoI=.6, punta=1); s = GE(**{**PIES, 'cadera': (0, .055, 0), 'giro': (-2, 0, 0), 'torso': (-14, 0, 0), 'cabeza': (-24, 0, 0), 'pieD': pie(.010, 0, .040, 42, 12), 'pieI': pie(-.020, 0, .010, 42, -16)}, **A(1.660), punta=0, boca=30, lengua=(.45, -.5), parpadoD=1, parpadoI=1, cenoD=-12, cenoI=-12, cejaD=.08, cejaI=.08, sonrie=(.1, .1), orejaD=(16, 4, 0), orejaI=(16, 4, 0), interes=(-.4, -.4), gola=.2, colaF=(.8, 0, 0, 0, 0)); l = con(s, cadera=(.050, .040, 0), torso=(-9, 0, -17), cabeza=(-14, 0, -12), boca=16); l2 = con(s, cadera=(-.050, .040, 0), torso=(-9, 0, 17), cabeza=(-14, 0, 12), boca=9); f = GE(**{**PIES, 'cadera': (.060, -.030, 0), 'giro': (0, 0, 9), 'torso': (-2, 0, -11), 'cabeza': (-4, 0, 6)}, manoD=CINTURA, **{**FELIZ, 'boca': 9, 'feliz': 1.0}); f['manoI'][:] = SUELTA
    def suma(p, t): k = tramo(t, .75, 1.45, .1, .15); w = math.sin(TAU*t*13); mas(p, manoD=mm(.006*k*w, .006*k, 0), manoI=mm(-.006*k*w, .006*k, 0), interes=(.25*k*w, -.25*k*w), cabeza=(.6*k*w, 0, 0))
    return claves([(0, P0()), (.34, a), (.76, s), (1.38, con(s, boca=26)), (1.72, l), (2.08, l2), (2.36, con(l2, cadera=(-.060, -.050, 0), giro=(0, 0, -8), torso=(0, 0, 6), cabeza=(-4, 0, 6), **A(1.05, .46, -.5), boca=6, parpadoD=.5, parpadoI=.5, pieD=pie(.010, 0, .040, 0, 12), pieI=pie(-.020, 0, .010, 0, -16))), (2.50, f), (2.82, f), (T_ESTI, P0())], suma=suma)
def fx_estira(t, W, pos): return {f'Destello{i}': (V(.40, .74 + .10*i, .16), rz(2*(t - 2.44)), .9*nace((t - 2.44 - .05*i)/.40, .25, .5)) for i in range(2) if 2.44 + .05*i < t < 2.84 + .05*i}
T_CHA = 3.60
def _charco():
    """Ve un charco. No debería. Mira para un lado, mira para el otro… ¡PLAF! con los dos pies, y la enagua en las manos para no mojarla."""
    F = lambda y=.700: dosm_((.440, y, .160), (.30, -.80, .35), (-.6, -.2, .7), .8, 'T', (1.0, -.1, -.6)); v = GE(**{**PIES, 'cadera': (0, -.040, 0), 'cabeza': (18, 0, 7), 'torso': (6, 0, 0)}, punta=1, boca=0, sonrie=(.8, .8), interes=(1, 1), pupila=.95); v['manoI'][:] = SUELTA; m1 = con(v, cabeza=(-2, 38, 0), torso=(0, 8, 0), mirada=(10, 0), sonrie=(.4, .4), interes=(.6, .6), cejaD=.08, cejaI=-.03); m2 = con(m1, cabeza=(-2, -38, 0), torso=(0, -8, 0), mirada=(-10, 0), cejaD=-.03, cejaI=.08); ag = GE(**{**PIES, 'cadera': (0, -.190, -.040), 'giro': (13, 0, 0), 'torso': (17, 0, 0), 'cabeza': (6, 0, 0)}, **F(.560), **{**RISA_, 'boca': 10}); ai = GE(raiz=(0, .340, .260), **{**PIES, 'cadera': (0, .020, 0), 'torso': (-6, 0, 0), 'cabeza': (-2, 0, 0), 'pieD': pie(-.040, .220, .120, 0, 10, 6, 0, 1), 'pieI': pie(.030, .240, .100, 0, -10, 6, 0, 1)}, **F(.780), **{**FELIZ, 'boca': 22, 'punta': 0}, falda=.35, orejaD=(0, -44, 0), orejaI=(0, -44, 0), interes=(.5, .5), colaF=(.7, 0, 0, 0, 0)); pl = GE(raiz=(0, 0, .480), **{**PIES, 'cadera': (0, -.170, 0), 'giro': (10, 0, 0), 'torso': (11, 0, 0), 'cabeza': (4, 0, 0), 'pieD': pie(-.030, 0, .040, 0, 14), 'pieI': pie(.020, 0, .020, 0, -14)}, **F(.760), **{**FELIZ, 'boca': 26, 'punta': 0}, feliz=1.0, orejaD=(0, 12, 0), orejaI=(0, 12, 0)); h = con(pl, raiz=(0, .090, .480), cadera=(0, .000, 0), torso=(-3, 0, 0), pieD=pie(-.030, .080, .040, 0, 14, 20), pieI=pie(.020, .060, .020, 0, -14, 20)); fi = GE(raiz=(0, 0, 0), **{**PIES, 'cadera': (0, -.040, 0), 'cabeza': (4, 0, -9)}, manoD=palma('D', (.080, 1.340, .680), (-.62, .70, .10), (0, -.15, -1), .30, 'C', polo=(1.0, -.8, .0)), feliz=1.0, boca=8, rubor=.6, punta=0); fi['manoI'][:] = SUELTA; paso_ = GE(raiz=(0, .060, .220), **{**PIES, 'cadera': (0, -.050, 0), 'cabeza': (2, 0, 4), 'pieD': pie(.010, .100, .040, 0, 12), 'pieI': pie(-.020, .02, .010, 0, -16)}, **F(.720), **FELIZ)
    return claves([(0, P0()), (.36, v), (.66, v), (.88, m1), (1.10, m1), (1.30, m2), (1.52, m2), (1.74, ag), (1.92, ai), (2.10, pl), (2.24, con(pl, cadera=(0, -.150, 0))), (2.38, h), (2.52, pl), (2.78, con(pl, cadera=(0, -.110, 0))), (2.96, paso_), (3.14, fi), (3.36, fi), (T_CHA, P0())])
def fx_charco(t, W, pos):
    c = V(0, .006, .70); k = suave((t - .08)/.25)*(1 - suave((t - 3.10)/.30)); d = {'CharcoG': (c, I3, V(1.25, 1, 1.25)*k)} if k > .02 else {}
    return junta(d, gotas(t, 2.09, c, 10, 1.15, .60, alto=1.0), {f'Onda{i}': (c + V(0, .02, 0), rx(math.pi/2), (.6 + 2.6*u)*min(1, (1 - u)*3)) for i in range(2) for u in ((t - 2.09 - .43*i)/.50,) if 0 < u < 1}) if t < 2.50 else junta(d, gotas(t, 2.51, c, 10, .95, .55, sem=13, alto=.8))

# ------------------------------------------------------------------------------ sentarse y dormir
T_SEN, T_SENL, T_PAR_ = 1.10, 5.0, 1.00
def SEN(**k):
    """Sentada de lado, las patas a su derecha y la enagua abierta en el suelo, como un copihue."""
    return con(**{**dict(cadera=(.040, -.468, -.040), giro=(-3, 14, 5), torso=(2, -8, -9), cabeza=(-2, -4, 6), boca=0, punta=1, sonrie=(.8, .8), parpB=(.35, .35), pieD=pie(-.330, .020, .330, 0, -66, -40), pieI=pie(-.330, .020, .060, 0, -86, -40), manoD=palma('D', (.520, .075, -.030), (.55, -.15, .80), (0, -1, 0), .05, 'R', polo=(1.0, .2, -.5)), manoI=palma('I', (-.190, .560, .340), (.55, -.35, .75), (0, -1, -.1), .15, 'T', polo=(1.0, -.2, -.5)), espL=BASL, pta=PTA, colaF=(0, 0, .55, 0, 0), cola=(8, 0, 0), falda=.15), **k})
def _sienta():
    a = GE(**{**PIES, 'cadera': (0, -.180, -.020), 'giro': (12, 0, 0), 'torso': (14, 0, 0), 'cabeza': (10, 8, 0)}, **dosm_((.420, .640, .120), (.25, -.85, .30), (-.6, -.2, .7), .7, 'T', (1.0, -.1, -.6)), punta=1); b = con(SEN(), cadera=(.030, -.330, -.040), giro=(6, 8, 3), torso=(12, -4, -4), cabeza=(6, 0, 0), falda=.8, pieD=pie(-.120, 0, .200, 10, -30), pieI=pie(-.120, 0, -.020, 30, -40)); c = con(SEN(), cadera=(.040, -.480, -.040), torso=(-3, -8, -9), cabeza=(-6, -4, 8), falda=.5, **{k: v for k, v in FELIZ.items() if k != 'lengua'}); return claves([(0, P0()), (.34, a), (.64, b), (.80, c), (T_SEN, p_sentado(0.0))])
def fx_sienta(t, W, pos): return petalos(t, .74, V(.05, .10, .10), 8, .85, .85, sube=.35)
def p_sentado(t):
    """Se alisa la enagua, mira pasar las nubes y mueve una patita. El abejorro da una vuelta y vuelve."""
    T = T_SENL; b = aire(t, T/2, .45); s = S_(t, T); p = SEN(); k = tramo(t, 1.2, 2.7, .25, .3); ab = tramo(t, 2.9, 4.6, .25, .3); mas(p, torso=(-2.0*b, 0, .8*s), cabeza=(-1.0*b - 9*ab, 5*s + 14*ab*math.sin(TAU*(t - 2.9)/1.7), 2*s), respira=1.2*b, manoI=(.10*k*math.sin(TAU*t*.9), .008*b, .05*k*math.cos(TAU*t*.9), *[0]*14), parpadoD=.95*parpadeo(t, 1.1, 3.3), parpadoI=.95*parpadeo(t, 1.1, 3.3), interes=(.7*ab, .7*ab), mirada=(9*ab*math.sin(TAU*(t - 2.9)/1.7), 7*ab)); p['pieD'][6] += -14*max(0, math.sin(TAU*t*1.2))*tramo(t, .2, 1.4, .2, .2); mece(p, t, T, .6)
    if ab > 0: g = TAU*(t - 2.9)/1.7; vuela(p, ab, (.26 + .42*math.sin(g), 1.66 + .12*math.sin(2*g), .34 + .30*(1 - math.cos(g))), math.degrees(g) + 90)
    return p
T_DUE, T_DOR, T_DES = 2.60, 4.0, 1.20
def DOR(**k): return _TUMBADA(**{**dict(espL=BASL, pta=PTA, duerme=1.0, parpadoD=1, parpadoI=1, boca=0, punta=1, sonrie=(.6, .6), cabeza=(16, 0, 78), manoD=palma('D', (.060, 1.120, .500), (-.60, .70, .20), (.2, -.3, -.9), .30, 'T', polo=(1.0, -.6, .2)), manoI=palma('I', (-.330, 1.250, .420), (.45, .80, .10), (.6, .2, -.6), .15, 'T', polo=(.8, -.8, .3)), colaF=(0, 0, .85, 0, 0), cola=(-6, 18, 0), orejaD=(0, 4, 0), interes=(-.5, -.5), pieD=pie(-.130, .240, .230, 0, 4, -6, 0, 1), pieI=pie(.060, .200, .300, 0, -4, -6, 0, 1), abeja=(0, .30, 1.0, .60, 0, 0, 1)), **k})
def _duerme():
    """Un bostezo chiquito, se frota un ojo, da una vuelta para acomodarse y se hace un ovillo."""
    a = SEN(cabeza=(-15, 0, 4), torso=(-6, -8, -6), boca=24, lengua=(.3, -.3), parpadoD=1, parpadoI=1, punta=0, cenoD=-12, cenoI=-12, orejaD=(12, 4, 0), orejaI=(12, 4, 0), manoI=palma('I', (.030, .830, .560), (.55, .75, .20), (0, 0, -1), .3, 'T', polo=(1.0, -.6, -.1))); f = SEN(cabeza=(6, 0, 10), parpadoD=.9, parpadoI=.9, manoI=palma('I', (-.170, 1.480, .520), (.40, .85, .10), (.2, 0, -1), .6, 'C', polo=(1.0, -.5, -.1))); m1 = SEN(cabeza=(12, 0, 16), parpadoD=.7, parpadoI=.7, torso=(10, -4, 4), giro=(2, 10, 24), cadera=(.110, -.455, -.030)); m2 = con(DOR(), duerme=0.0, parpadoD=.85, parpadoI=.85, giro=(6, 0, 56), cadera=(.150, -.440, -.020), torso=(14, 0, 10), cabeza=(16, 0, 50), pieD=pie(-.060, .030, .300, 0, -20, -20, 0, .5), pieI=pie(-.120, .060, .120, 0, -20, 0, 0, .5))
    def suma(p, t): k = tramo(t, .92, 1.34, .06, .08); p['manoI'][0] += .022*k*math.sin(TAU*t*4); mas(p, cabeza=(0, 0, 2*k*math.sin(TAU*t*4)))
    return claves([(0, p_sentado(0.0)), (.40, a), (.66, a), (.92, f), (1.34, f), (1.70, m1), (2.12, m2), (T_DUE, p_dormido(0.0))], suma=suma)
def p_dormido(t):
    """Respira hondo y la cola le tapa la nariz. A veces se ríe dormida. El abejorro también duerme."""
    T = T_DOR; b = aire(t, T/2, .45); k = tramo(t, 1.5, 2.6, .15, .25); p = DOR(); mas(p, torso=(-1.6*b, 0, 0), respira=2.2*b, sonrie=(.35*k, .35*k), nariz=-2.5*k*math.sin(TAU*t*2), cola=(1.5*b, 0, 16*campana(t, 2.9, .4)), orejaD=(0, -9*campana(t, 1.2, .12) - 7*campana(t, 1.42, .10), 0), gola=.03*b); return p
def fx_dormido(t, W, pos):
    d = {f'Zeta{i}': (en_cab(W, pos, 0, .10, .30) + V(-.18*u + .07*math.sin(TAU*u), .35 + .80*u, .20), rz(.35*math.sin(TAU*u)), nace(u, .2, .4)*(1.2 + 1.5*u)) for i in range(3) for u in ((t/T_DOR*2 + i/3) % 1.0,)}; x = en_cab(W, pos, .330, .120, .060); d['Florcita1'] = (x, W['Cabeza'] @ rz(-math.pi/2) @ ry(.2*math.sin(TAU*t/T_DOR)), 1.5 + .12*math.sin(TAU*t/T_DOR*2)); return d
def _despierta():
    """Se sienta de golpe, con el pelo parado y una flor en la oreja. ¿Quién la puso ahí?"""
    z = con(DOR(), duerme=0.0, giro=(6, 0, 40), cadera=(.120, -.440, -.030), torso=(6, 0, -4), cabeza=(-4, 0, 14), parpadoD=-.10, parpadoI=.55, interes=(1, .2), gola=.4, pupila=.40, boca=5, punta=0, manoD=palma('D', (.560, .180, .260), (.30, -.30, .90), (0, -1, 0), .05, 'R', polo=(1.0, .3, -.5)), pieD=pie(-.120, .030, .300, 0, -30, -20, 0, .3), pieI=pie(-.200, .040, .100, 0, -40, -10, 0, .3)); q = SEN(cabeza=(4, 20, 14), mirada=(16, 8), parpadoD=.0, parpadoI=.0, interes=(1, .5), sonrie=(.3, .3), punta=0); return claves([(0, p_dormido(0.0)), (.16, z), (.34, z), (.66, q), (.90, q), (T_DES, p_sentado(0.0))])
def fx_despierta(t, W, pos): u = t/.95; return {'Florcita1': (en_cab(W, pos, .330, .120, .060) + V(.10*max(0, u - .7), -1.6*max(0, u - .7)**2, .10*max(0, u - .7)), W['Cabeza'] @ rz(-math.pi/2), 1.5*(1 - suave((u - .86)/.14)))} if u < 1 else {}
def _para():
    a = SEN(cadera=(.020, -.360, .000), giro=(16, 4, 0), torso=(22, 0, 0), cabeza=(-4, 0, 0), pieD=pie(-.060, 0, .120, 16, 0), pieI=pie(-.060, 0, -.040, 40, -30), manoD=palma('D', (.360, .420, .300), (.10, -.60, .75), (-.2, -.8, -.4), .10, 'R'), manoI=palma('I', (-.330, .420, .300), (-.10, -.60, .75), (.2, -.8, -.4), .10, 'R'), colaF=(0, 0, .2, 0, 0), falda=.2); b = GE(**{**PIES, 'cadera': (0, -.120, 0), 'giro': (8, 0, 0), 'torso': (13, 0, 0), 'cabeza': (8, 0, 0)}, **dosm_((.350, .740, .260), (0, -.95, .15), (-.4, 0, -1), .05, 'T', (1.0, 0, -.5))); c = GE(cadera=(.050, -.010, 0), torso=(-6, 3, -8), cabeza=(-6, 0, 5), **FELIZ)
    def suma(p, t): k = tramo(t, .42, .70, .04, .06); w = math.sin(TAU*(t - .42)*7); mas(p, manoD=mm(.02*k*abs(w), -.05*k*w, 0), manoI=mm(-.02*k*abs(w), .05*k*w, 0), giro=(0, 0, 3*k*w))
    return claves([(0, p_sentado(0.0)), (.26, a), (.46, b), (.68, b), (.82, c), (T_PAR_, P0())], suma=suma)

def clips():
    II = ('I', 'I')
    return [('Saludo', T_SAL_, _saludo(), None, 30, II), ('Risa', T_RIS, _risa(), fx_risa, 30, II), ('Enojo', T_ENO, _enojo(), fx_enojo, 30, II), ('Tristeza', T_TRI, _tristeza(), fx_tristeza, 30, II), ('Sorpresa', T_SOR, _sorpresa(), fx_sorpresa, 60, II), ('Carino', T_CAR, _carino(), fx_carino, 30, II), ('Orgullo', T_ORG, _orgullo(), fx_orgullo, 30, II), ('Baile_loop', T_BAI, p_baile, fx_baile, 30, '-'),
            ('Entierra', T_ENT, _entierra(), fx_entierra, 30, II), ('Riega', T_RIE, _riega(), fx_riega, 30, II), ('Abejorro', T_ABE, _abejorro(), fx_abejorro, 30, II), ('Deshoja', T_DEH, _deshoja(), fx_deshoja, 30, II), ('Se_estira', T_ESTI, _estira(), fx_estira, 30, II), ('Charco', T_CHA, _charco(), fx_charco, 30, II),
            ('Se_sienta', T_SEN, _sienta(), fx_sienta, 30, ('I', '-')), ('Sentado_loop', T_SENL, p_sentado, None, 30, '-'), ('Se_para', T_PAR_, _para(), None, 30, ('-', 'I')), ('Se_duerme', T_DUE, _duerme(), None, 30, '-'), ('Dormido_loop', T_DOR, p_dormido, fx_dormido, 30, '-'), ('Despierta', T_DES, _despierta(), fx_despierta, 30, '-')]
