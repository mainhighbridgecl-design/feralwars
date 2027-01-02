"""Lo que siente el Husky siberiano y lo que hace cuando nadie lo mira. Los gestos los usan sus tres clases; «variantes» los rehace con el báculo plantado o con las dos hachas clavadas en
el hielo, y al juego va solo lo que cambia (dónde queda el arma): personaje_vivo.gd se lo pone encima al gesto de siempre.

Quién es: serio unos cuatro segundos seguidos. Reclama cantando, llora hielo, se ríe callado hasta que no puede más y para dormir se hace una rosca con la cola en la nariz, como
duermen los perros de trineo en la nieve. Cuando nadie lo mira, conversa con Don Tronco, borra sus huellas y le cuenta sus secretos a la luna, que está lejos y no los repite.
"""
from husky_siberiano_clips import *
import husky_siberiano_clips as C
from husky_siberiano_pelea import CALMA, OYE, ORGULLO, FUERZA, AULLIDO, SELLO, TRO, copitos, nieve, hielo, humitos, anillos, ronda_, PLANO, secreto
PARADO = dict(pieD=PZ(.060, .050, 18), pieI=PZ(-.060, -.020, -26))
def LI(modo='pie', **k): return QUI(**{**dict(manoD=SUELTA_D, manoI=SUELTA), **PARADO, **GUARDA(modo), **k})             # las dos manos libres
def dos(l): return dict(manoD=l, manoI=espejo_(l))                                                                       # lo mismo con las dos

T_SAL_ = 1.90
def _saludo():
    """La reverencia del clan, con el puño en la palma, muy serio. Y ahí se le olvida que es ninja: ¡hola, hola, hola!"""
    PU = dict(manoD=palma('D', (.020, 1.090, .500), (-.45, .80, .10), (-.85, -.40, -.1), .10, 'R', polo=(1.0, -.5, -.2)), manoI=puño('I', (-.055, 1.075, .500), (-.10, .95, .25), (.95, .10, 0), 'R', polo=(1.0, -.5, -.2))); L = GUARDA()
    r = LI(cadera=(0, -.050, -.040), giro=(12, 0, 0), torso=(14, 0, 0), cabeza=(8, 0, 0), **{**PU, **L, **SERIO, 'masc': 0, 'parpadoD': .98, 'parpadoI': .98}); a = con(r, cadera=(0, -.030, 0), giro=(0, 0, 0), torso=(0, 0, 0), cabeza=(0, 0, 0), parpadoD=.2, parpadoI=.2); m = QUI(**{**PARADO, 'cadera': (.040, -.020, 0), 'giro': (0, 0, 4), 'torso': (-3, 0, -7), 'cabeza': (-4, 0, 10)}, **{**L, 'manoD': palma('D', (.560, 1.480, .260), (.12, .98, .15), (-.1, -.1, 1), .02, 'T', polo=(1.0, -.6, -.3)), 'manoI': SUELTA}, **FELIZ)
    def suma(p, t): k = tramo(t, .92, 1.62, .10, .14); w = math.sin(TAU*(t - .92)*4.2); q = p['manoD']; R = rz(-.42*k*w); q[6:9] = R @ q[6:9]; q[3:6] = R @ q[3:6]; q[0] += .055*k*w; se_le_escapa(p, t, k, 3.6, 24)
    return claves([(0, P0()), (.24, a), (.46, r), (.70, r), (.92, m), (1.60, m), (T_SAL_, P0())], suma=suma)
T_RIS = 2.40
def _risa():
    """Un ninja se ríe callado, con la pata en la boca y los hombros saltando. Aguanta un segundo y medio, y después se ríe como husky."""
    TP = dict(manoD=palma('D', **TAPA_BOCA)); a = QUI(cadera=(0, -.060, -.010), giro=(4, 0, 0), torso=(9, 0, 0), cabeza=(8, 0, 6), feliz=1.0, boca=0, sonrie=(.8, .8), rubor=.5, dobla=(.6, .2), shu=0, **TP, **PARADO); b = QUI(cadera=(0, -.030, -.02), giro=(-4, 0, 0), torso=(-9, 0, 4), cabeza=(-20, 0, 8), feliz=1.0, boca=30, lengua=(.5, .2), sonrie=(1, 1), rubor=.5, gola=.2, shu=0, manoD=palma('D', (.190, .960, .400), (-.85, -.05, .30), (0, .1, -1), .2, 'T', polo=(1.0, -.4, 0)), **PARADO)
    def suma(p, t): k = tramo(t, .22, .98, .10, .05); w = abs(math.sin(TAU*t*4.2)); mas(p, hombroD=(9*k*w, 0), hombroI=(9*k*w, 0), torso=(1.5*k*w, 0, 0), cola=(0, 0, 12*k*math.sin(TAU*t*6))); k = tramo(t, 1.05, 2.05, .08, .25); w = math.sin(TAU*t*5.0); mas(p, cadera=(0, .010*k*w, 0), torso=(2.4*k*w, 0, 0), cabeza=(2.0*k*w, 0, 0), boca=4*k*w); se_le_escapa(p, t, k, 3.4, 20)
    return claves([(0, P0()), (.22, a), (.94, a), (1.08, b), (1.90, b), (2.14, QUI(cabeza=(-4, 0, 6), **FELIZ)), (T_RIS, P0())], suma=suma)
def fx_risa(t, W, pos): return {f'Nota{i}': (en_cab(W, pos, (.34 if i % 2 else -.34)*(1 + .5*u), .14 + .50*u, .28), rz(.4*math.sin(8*u + i)), 1.1*nace(u, .2, .4)) for i in range(3) for u in ((t - 1.08 - .30*i)/.75,) if 0 < u < 1}
T_ENO = 2.90
def _enojo():
    """El reclamo del husky: no ladra, canta. Auú, uáu, uáuuu. Con la pata, con las cejas y con la cabeza para todos lados. Termina de espaldas, ofendido, mirando de reojo."""
    A_ = lambda x, y, z, dx: palma('D', (x, y, z), (dx, .55, .80), (-.3, .8, -.2), .15, 'T', polo=(1.0, -.5, -.3)); RE = dict(masc=0, sonrie=(-.3, -.3), parpB=(0, 0), cenoD=18, cenoI=18, cejaD=.02, cejaI=.02, parpadoD=.12, parpadoI=.12, shu=0, gola=.35); a = QUI(cadera=(0, -.020, .020), giro=(2, 0, 0), torso=(-4, 0, 0), cabeza=(-14, 0, 8), boca=22, manoD=A_(.420, 1.120, .520, .2), **RE, **PARADO); b = con(a, cabeza=(-8, 14, -10), torso=(0, 8, 0), boca=12, manoD=A_(.330, 1.240, .560, -.1)); c = con(a, cabeza=(-18, -12, 10), torso=(-6, -8, 0), boca=26, manoD=A_(.560, 1.080, .400, .5))
    d = QUI(raiz_g=(0, 0, 0), cadera=(-.020, -.020, 0), giro=(0, 34, 0), torso=(-5, 26, 0), cabeza=(-14, 22, 0), boca=0, mirada=(-14, 0), manoD=palma('D', (-.100, 1.080, .470), (-.95, .15, .1), (0, -.1, -1), .20, 'R', polo=(1.0, -.5, -.1)), **{**RE, 'parpadoD': .45, 'parpadoI': .45, 'sonrie': (-.8, -.8)}, **PARADO)
    def suma(p, t): k = tramo(t, .16, 1.62, .06, .06); w = math.sin(TAU*t*4.0); mas(p, boca=8*k*w, cabeza=(3*k*math.sin(TAU*t*4.0 + .5), 0, 0), respira=k*w, orejaD=(-8*k*max(0, w), 0, 0), orejaI=(-8*k*max(0, w), 0, 0)); k = campana(t, 2.18, .06) + campana(t, 2.44, .06); mas(p, gola=.10*k, cabeza=(-3*k, 0, 0))
    return claves([(0, P0()), (.18, a), (.50, b), (.80, c), (1.10, b), (1.44, c), (1.62, c), (1.86, d), (2.60, d), (T_ENO, P0())], suma=suma)
def fx_enojo(t, W, pos): k = tramo(t, 1.86, 2.60, .12, .12); d = {'Vena': (en_cab(W, pos, .24, .30, .12), ry(.4), (1 + .12*math.sin(TAU*t*3))*k)} if k > .02 else {}; return junta(d, {f'Nota{i % 3}': (en_cab(W, pos, (.30, -.32, .20, -.24)[i]*(1 + .6*u), .02 + .45*u, .50), rz(.5*math.sin(7*u + i)), 1.0*nace(u, .2, .4)) for i in range(4) for u in ((t - .20 - .36*i)/.55,) if 0 < u < 1})
T_TRI = 3.00
def _tristeza():
    """Se sienta en los talones, con las orejas dobladas. La lágrima se le congela a mitad de camino y cae al suelo: tin. La mira. Se pone más triste."""
    a = QUI(cadera=(0, -.330, -.030), giro=(8, 0, 0), torso=(16, 0, 0), cabeza=(18, 0, 6), masc=0, sonrie=(-1, -1), parpB=(0, 0), cenoD=-20, cenoI=-20, cejaD=.12, cejaI=.12, parpadoD=.40, parpadoI=.40, pupila=1.0, dobla=(1, 1), orejaD=(0, 16, 0), orejaI=(0, 16, 0), colaF=(0, 1, 0, 0, 0), shu=0, manoD=palma('D', (.160, .760, .420), (-.60, -.20, .75), (-.2, .9, .1), .25, 'T', polo=(1.0, -.4, -.3)), pieD=PZ(.090, .130, 20, talon=16), pieI=PZ(-.090, -.060, -24, talon=26)); b = con(a, cabeza=(28, 12, 8), mirada=(6, -10)); c = con(b, cabeza=(20, 0, -6), parpadoD=.85, parpadoI=.85, torso=(19, 0, 0))
    def suma(p, t): k = tramo(t, .40, 2.55, .2, .2); mas(p, torso=(1.0*k*math.sin(TAU*t*1.1), 0, 0), hombroD=(5*(campana(t, .80, .06) + campana(t, 1.00, .06) + campana(t, 2.25, .07)), 0), hombroI=(5*(campana(t, .80, .06) + campana(t, 1.00, .06) + campana(t, 2.25, .07)), 0))
    return claves([(0, P0()), (.40, a), (1.30, a), (1.62, b), (2.05, b), (2.30, c), (2.55, c), (T_TRI, P0())], suma=suma)
def fx_tristeza(t, W, pos):
    d = {}; e = fijo('lg', t, .95, en_cab(W, pos, .135, -.09, .36))
    if .70 < t < 1.42:
        u = (t - .95)/.47; x = en_cab(W, pos, .135, -.09 - .02*min(1, (t - .70)/.25), .37) if u <= 0 else e + V(.02*u, -(e[1] - .06)*u*u, .10*u); hz = suave(max(0, u)*4); d['Gota0'] = (x, I3, .80*min(1, (t - .70)/.15)*(1 - hz) + .002); d['Esquirla2'] = (x, rz(3*max(0, u)), .85*hz + .002)
    elif 1.42 <= t < 2.75: u = min(1, (t - 1.42)/.16); d['Esquirla2'] = (V(e[0] + .02 + .05*u, .035 + .10*math.sin(math.pi*u), e[2] + .10 + .05*u), rz(math.pi/2*u) @ rx(.2), .85*(1 - suave((t - 2.6)/.15)))
    k = tramo(t, .35, 2.70, .25, .15)
    if k > .02: c = en_cab(W, pos, 0, .60, .0); d['Nube'] = (c, ry(.15*math.sin(t*2)), 1.25*k); d.update({f'Copito{i}': (c + V(-.20 + .10*i, -.10 - .55*u, .03 - .05*(i % 2)), ry(3*u + i), .85*nace(u, .2, .2)*k) for i in range(5) for u in ((t*.9 + i*.37) % 1.0,)})
    return d
T_SOR = 1.55
def _sorpresa():
    """Salta para atrás con todo el pelo parado y cae en pose de pelea, de lado, con la pata equivocada adelante."""
    a = QUI(raiz=(0, .260, -.060), cadera=(0, .010, 0), giro=(-8, 0, 0), torso=(-8, 0, 0), cabeza=(-2, 0, 0), pieD=pie(.030, .220, .110, 0, 26, 0, 0, 1), pieI=pie(-.030, .220, .060, 0, -26, 0, 0, 1), manoD=palma('D', (.560, 1.420, .280), (.35, .85, .30), (-.2, -.3, .95), .0, 'T', polo=(1.0, -.2, -.3)), shu=0, gola=1.0, falda=.5, colaF=(0, 0, 0, .5, 0), cola=(-20, 0, 0), **{**OYE, 'boca': 20, 'parpadoD': -.12, 'parpadoI': -.12, 'cejaD': .16, 'cejaI': .16, 'pupila': .30}); b = GU(cadera=(0, -.260, -.020), giro=(4, 26, 0), torso=(4, 10, 0), cabeza=(2, -30, 0), pieD=PZ(.130, .080, 40), pieI=PZ(-.110, .060, -10), shu=0, manoD=palma('D', (.300, 1.240, .520), (-.20, .95, .15), (-.95, -.2, .1), .15, 'R', polo=(1.0, -.6, -.2)), gola=.6, **{**SERIO, 'masc': .0, 'parpadoD': -.08, 'parpadoI': -.08, 'cejaD': .10, 'cejaI': .10}); c = con(b, cadera=(0, -.200, 0), gola=.2, parpadoD=.10, parpadoI=.10, mirada=(10, 0)); r = QUI(cadera=(0, -.030, 0), torso=(3, 0, 0), cabeza=(4, 0, 6), sonrie=(.3, -.2), dobla=(.7, 0), mirada=(-8, 0))
    def suma(p, t): mas(p, cabeza=(0, 1.2*tramo(t, .36, .70, .04, .1)*math.sin(TAU*t*16), 0))
    return claves([(0, P0()), (.05, con(P0(), parpadoD=-.05, parpadoI=-.05)), (.16, a), (.34, b), (.66, b), (.92, c), (1.22, r), (T_SOR, P0())], suma=suma)
def fx_sorpresa(t, W, pos): k = tramo(t, .10, .70, .08, .10); return junta({'Admira': (en_cab(W, pos, .02, .52, .05), I3, 1.35*k)} if k > .02 else {}, nieve(t, .32, V(0, .05, 0), 8, .7, .45))
T_CAR = 2.70
def _carino():
    """Le regala un copo que no se derrite, con las dos patas y mirando para otro lado. Bueno, mira. Bueno, menea la cola."""
    L = GUARDA(); DA = lambda z, y=1.060: dict(manoD=palma('D', (.085, y, z), (-.45, .15, .85), (-.35, .92, .10), .20, 'R', polo=(1.0, -.5, -.3)), manoI=palma('I', (-.085, y, z), (.45, .15, .85), (.35, .92, .10), .20, 'R', polo=(1.0, -.5, -.3))); T_ = dict(boca=0, sonrie=(.9, .9), parpB=(.5, .5), cenoD=-9, cenoI=-9, cejaD=.10, cejaI=.10, parpadoD=.16, parpadoI=.16, pupila=1.0, rubor=.7)
    a = QUI(**{**PARADO, 'cadera': (0, -.050, -.010), 'torso': (8, 0, 0), 'cabeza': (16, 0, 0)}, **{**L, **DA(.380, 1.000)}, **T_); b = QUI(**{**PARADO, 'cadera': (0, -.040, .020), 'giro': (4, 0, 0), 'torso': (4, 0, 0), 'cabeza': (2, 34, 4)}, **{**L, **DA(.660, 1.120)}, **{**T_, 'mirada': (8, 4)}); c = con(b, cabeza=(-2, 0, 12), mirada=(0, 0), feliz=0, boca=10, lengua=(.2, 0), dobla=(.5, 0))
    def suma(p, t): se_le_escapa(p, t, tramo(t, 1.32, 2.40, .15, .2), 3.2, 22)
    return claves([(0, P0()), (.34, a), (.66, a), (.94, b), (1.26, b), (1.44, c), (2.32, c), (T_CAR, P0())], suma=suma)
def fx_carino(t, W, pos):
    d = {}; k = tramo(t, .26, 2.45, .18, .12); c = (palma_c(W, pos, 'D') + palma_c(W, pos, 'I'))/2 + V(0, .13, .02)
    if k > .02: d['Copito2'] = (c + Y1*.012*math.sin(TAU*t), ry(1.6*t) @ I3, 2.6*k)
    for i in range(3):
        u = (t - 1.40 - .24*i)/.95
        if 0 < u < 1: d[f'Corazon{i}'] = (c + V((i - 1)*.16 + .05*math.sin(6*u + i), .10 + .62*u, .02), rz(.25*math.sin(7*u + i)), (.8 + .25*(i % 2))*nace(u, .18, .3))
    return d
T_ORG = 2.60
def _orgullo():
    """Los brazos cruzados, el hocico al viento y la bufanda flameando. No hay viento: la mueve él con la cola. Un ojo se abre a ver si lo están mirando."""
    CR = dict(manoD=palma('D', (-.150, 1.120, .485), (-.92, .22, -.10), (0, -.05, -1), .20, 'R', polo=(1.0, -.5, -.1)), manoI=palma('I', (.120, 1.000, .490), (.92, .10, -.10), (0, -.05, -1), .20, 'R', polo=(1.0, -.5, -.1))); a = QUI(**{**PARADO, 'cadera': (0, .004, 0), 'giro': (-2, 0, 0), 'torso': (-8, -4, 0), 'cabeza': (-16, 10, 0), 'pieD': PZ(.110, .050, 26), 'pieI': PZ(-.110, -.020, -30)}, **{**GUARDA(), **CR}, **{**ORGULLO, 'parpadoD': .98, 'parpadoI': .98}); b = con(a, cabeza=(-13, 2, 4), parpadoI=.20, mirada=(-10, 0), cejaI=.10); c = con(a, cabeza=(-19, 14, 0), sonrie=(1, 1))
    def suma(p, t): k = tramo(t, .36, 2.30, .15, .15); p['viento'][0] += 2.6*k; mas(p, cola=(6*k, 24*k*math.sin(TAU*t*2.6), 12*k*math.sin(TAU*t*2.6 - 1)), gola=.10*k)
    return claves([(0, P0()), (.36, a), (.98, a), (1.12, b), (1.52, b), (1.66, c), (2.30, c), (T_ORG, P0())], suma=suma)
def fx_orgullo(t, W, pos): c = en_cab(W, pos, .10, -.24, .52); return {'Destello0': (c, rz(2*t), 1.1*campana(t, 1.86, .13))} if 1.5 < t < 2.3 else {}
T_BAI = 2.00
def p_baile(t):
    """El baile del trineo: en cuclillas, con los brazos cruzados, una pata y la otra. Lo aprendió mirando al musher. ¡Hop, hop, hop, hop!"""
    a = TAU*t/T_BAI; u = (t/T_BAI*4) % 1.0; n = int(t/T_BAI*4) % 4; L = 1 if n % 2 == 0 else -1; k = math.sin(math.pi*u); s = suave(min(1, u*2.4))*suave(min(1, (1 - u)*2.4)); w = math.sin(2*a)
    CR = dict(manoD=palma('D', (-.130, 1.130, .490), (-.92, .22, -.05), (0, -.05, -1), .20, 'R', polo=(1.0, -.2, .1)), manoI=palma('I', (.110, 1.020, .495), (.92, .10, -.05), (0, -.05, -1), .20, 'R', polo=(1.0, -.2, .1))); p = QUI(cadera=(-.035*L*s, -.260 + .070*k, -.040), giro=(-4, 0, 2.5*L*s), torso=(4, -7*L*s, -4*L*s), cabeza=(-4, 6*L*s, 5*L*s), **{**GUARDA(), **CR}, **{**FELIZ, 'boca': 12 + 6*k})
    al = pie(.060, .200, .430, 0, 6, -44, 0, 1); q = PZ(.070, -.020 + .02*s, 20, talon=14*s); p['pieD'][:] = np.array(q, float)*(1 - s) + np.array(al, float)*s if L > 0 else PZ(.050, .010, 18, talon=8*s); m_ = lambda z: np.array(z, float)*np.array([-1, 1, 1, 1, -1, 1, 1, 1][:len(z)], float); p['pieI'][:] = m_(q)*(1 - s) + m_(al)*s if L < 0 else m_(PZ(.050, .010, 18, talon=8*s))
    mas(p, cola=(4*k, 20*math.sin(2*a + .6), 14*math.sin(2*a - .4)), orejaD=(-8*k, 0, 0), orejaI=(-8*k, 0, 0), falda=.12*k, gola=.06*k, manoD=mm(0, .012*k, 0), manoI=mm(0, .012*k, 0)); return p
def fx_baile(t, W, pos):
    d = {}
    for i in range(4): t0 = T_BAI*(i + .30)/4; L = 1 if i % 2 == 0 else -1; d.update(nieve((t - t0) % T_BAI, 0, V(.10*L, .05, .42), 3, .40, .40, 3*i, i))
    for i in range(3): u = (t/T_BAI + i/3) % 1.0; d[f'Nota{i}'] = (en_cab(W, pos, (.38, -.40, .30)[i], .10 + .50*u, .10), rz(.4*math.sin(6*u + i)), 1.05*nace(u, .2, .3))
    return d

# ------------------------------------------------------------------------------ cuando nadie lo mira
T_SEC = 4.20
def _secreto_g():
    """Sabe algo. Mira para un lado, mira para el otro, junta aire… se tapa la boca con las dos patas y tirita. Le sale igual, pero por las orejas."""
    L = GUARDA(); TP2 = dict(manoD=palma('D', (.055, 1.500, .640), (-.95, .25, .10), (0, .05, -1), .15, 'C', polo=(1.0, -.75, .05)), manoI=palma('I', (-.060, 1.470, .665), (.95, .28, .10), (0, .05, -1), .15, 'C', polo=(1.0, -.75, .05))); EJ = dict(masc=0, boca=0, sonrie=(.6, .5), cejaD=.10, cejaI=.06, parpadoD=.02, parpadoI=.05)
    a = LI(cadera=(0, -.060, 0), torso=(6, 0, 0), cabeza=(4, 40, 0), mirada=(10, 0), **EJ); b = con(a, cabeza=(4, -42, 0), torso=(6, -6, 0), mirada=(-10, 0)); c = LI(cadera=(0, .006, 0), torso=(-9, 0, 0), cabeza=(-8, 0, 0), respira=2.6, gola=.25, **{**EJ, 'boca': 9}); d = LI(cadera=(0, -.130, 0), giro=(6, 0, 0), torso=(12, 0, 0), cabeza=(4, 0, 0), **{**L, **TP2}, **{**EJ, 'cejaD': .14, 'cejaI': .14, 'cenoD': -12, 'cenoI': -12}); e = con(d, cadera=(0, -.020, 0), giro=(0, 0, 0), torso=(-2, 0, 0), cabeza=(-6, 0, 0), dobla=(0, 0), orejaD=(-18, 0, 0), orejaI=(-18, 0, 0), feliz=1.0); f = LI(cadera=(0, -.050, 0), torso=(6, 0, 0), cabeza=(6, 0, 8), masc=0, boca=8, sonrie=(1, .6), parpadoD=.6, parpadoI=.6)
    def suma(p, t): secreto(p, t, tramo(t, 1.70, 2.88, .14, .06))
    return claves([(0, P0()), (.40, a), (.66, a), (.92, b), (1.16, b), (1.44, c), (1.64, d), (2.84, con(d, cadera=(0, -.170, 0))), (3.00, e), (3.36, e), (3.66, f), (3.90, f), (T_SEC, P0())], suma=suma)
def fx_secreto_g(t, W, pos):
    d = {}
    for i in range(6):
        s = 1 if i % 2 == 0 else -1; u = (t - 2.92 - .07*i)/.95
        if 0 < u < 1: c = fijo(f'se{i}', t, 2.93 + .07*i, en_cab(W, pos, s*.21, .44, -.02)); d[f'Secreto{i}'] = (c + V(s*(.10 + .42*u) + .06*math.sin(9*u + i), .75*suave(u), .10*math.sin(6*u + i)), rz(-s*.5 + .3*math.sin(8*u)), 1.05*nace(u, .16, .30))
    return junta(d, humitos(t, 2.90, en_cab(W, pos, .21, .44, -.02), 3, .3, .45, 0, 3, .4, .55), humitos(t, 2.90, en_cab(W, pos, -.21, .44, -.02), 3, .3, .45, 3, 5, .4, .55))
T_AUL = 3.60
def _aulla():
    """Se sienta en los talones, busca la luna y se lo cuenta. Ella está lejos y no repite nada."""
    a = QUI(**{**PARADO, 'cadera': (0, -.090, 0), 'torso': (8, 0, 0), 'cabeza': (6, 0, 0), 'pieD': PZ(.090, .080, 24), 'pieI': PZ(-.090, -.040, -28)}, shu=0, manoD=palma('D', (.080, 1.130, .480), (-.80, .35, .10), (0, .1, -1), .15, 'T', polo=(1.0, -.6, -.2)), masc=0, boca=0, parpadoD=.98, parpadoI=.98); b = con(a, cadera=(0, -.050, -.010), giro=(-4, 0, 0), torso=(-14, 0, 0), cabeza=(-40, 0, 0), gola=.35, **AULLIDO); f = QUI(cadera=(0, -.020, 0), torso=(-2, 0, 0), cabeza=(-14, 0, 6), sonrie=(.8, .8), pupila=1.0, orejaI=(0, -14, 10), mirada=(0, 8))
    def suma(p, t): k = tramo(t, .72, 2.60, .20, .30); mas(p, boca=-9*k*(.5 + .5*math.cos(TAU*(t - .72)/.94)), cabeza=(2.5*k*math.sin(TAU*t*.8), 0, 3*k*math.sin(TAU*t*.5)), respira=1.5*k, cola=(6*k, 8*k*math.sin(TAU*t*.7), 0))
    return claves([(0, P0()), (.40, a), (.72, b), (2.52, b), (2.86, f), (3.26, f), (T_AUL, P0())], suma=suma)
def fx_aulla(t, W, pos):
    d = {}; b = en_cab(W, pos, 0, -.16, .50)
    for i in range(3):
        u = (t - .78 - .58*i)/.85
        if 0 < u < 1: c = fijo(f'au{i}', t, .79 + .58*i, b); d[f'Anillo{i}'] = (c + V(0, .62*u, .26*u), rx(-1.15), (.7 + 2.3*u)*min(1, (1 - u)*3))
    return junta(d, {f'Copito{i}': (V(math.sin(i*2.4)*.75, 2.25 - 1.9*u, math.cos(i*2.4)*.55), ry(3*u + i), 1.1*nace(u, .12, .15)*tramo(t, .6, 3.3, .3, .3)) for i in range(8) for u in ((t*.32 + i*.131) % 1.0,)})
T_DTR = 5.20
def _don_tronco():
    """Conversa con Don Tronco. Lo pone al frente, le cuenta algo al oído, espera la respuesta… ¿Cómo que no? Se indigna. Lo piensa mejor. Lo abraza."""
    AB = lambda y=.985, z=.600, x=0.0: dict(manoD=palma('D', (.165 + x, y, z), (-.35, .10, .90), (-.95, 0, -.20), .16, 'R', polo=(1.0, -.4, -.4)), manoI=palma('I', (-.165 + x, y - .06, z), (.35, .10, .90), (.95, 0, -.20), .16, 'R', polo=(1.0, -.4, -.4))); L = dict(enfu=1.0, shu=0); T_ = lambda x=0, y=.985, z=.680, mira=(-.10, .06, -1), ar=(0, 1, 0): TRO(1, (x, y, z), mira, ar)
    a = QUI(**{**PARADO, 'cadera': (0, -.040, 0), 'torso': (4, 14, 0), 'cabeza': (2, -10, 0)}, manoD=palma('D', (.420, 1.260, -.200), (-.5, .1, -.8), (-.6, 0, .6), .2, 'T', polo=(1.0, .3, -.6)), tro=TRO(.6, (.50, 1.24, -.05), (.4, 0, -.9)), **L); b = QUI(**{**PARADO, 'cadera': (0, -.050, -.020), 'giro': (3, 0, 0), 'torso': (5, 0, 0), 'cabeza': (12, 0, 4)}, tro=T_(), **AB(), **L, sonrie=(.8, .3)); c = con(b, cadera=(.030, -.090, .010), torso=(12, 0, -6), cabeza=(12, 16, -18), tro=T_(-.05, 1.040, .640, (.55, .05, -.80), (-.10, 1, 0)), **AB(1.040, .560, -.05), parpadoD=.45, parpadoI=.45, boca=4)
    e = con(b, cabeza=(8, 0, 14), torso=(3, 0, 0), dobla=(.6, 0), orejaI=(0, -16, 12), parpadoD=0, parpadoI=0, cejaD=.12, cejaI=.02, boca=0); g = con(b, cadera=(0, -.020, -.020), torso=(-4, 0, 0), cabeza=(-8, 0, 0), gola=.35, **AB(1.080, .660), tro=T_(0, 1.080, .740), **{'cenoD': 18, 'cenoI': 18, 'cejaD': 0, 'cejaI': 0, 'boca': 20, 'sonrie': (-.3, -.3), 'parpB': (0, 0)}); h = QUI(**{**PARADO, 'cadera': (0, -.040, 0), 'torso': (6, 0, 0), 'cabeza': (10, 6, 16)}, tro=TRO(1, (.020, 1.130, .440), (0, 0, 1), (.12, 1, 0)), manoD=palma('D', (-.080, 1.060, .590), (-.95, .15, .10), (0, 0, -1), .15, 'R', polo=(1.0, -.3, .2)), manoI=palma('I', (.110, 1.150, .590), (.95, .15, .10), (0, 0, -1), .15, 'R', polo=(1.0, -.3, .2)), **L, feliz=1.0, boca=0, sonrie=(1, 1), rubor=.6)
    def suma(p, t): k = tramo(t, .98, 1.72, .06, .08); mas(p, boca=5*k*abs(math.sin(TAU*t*4.5)), cabeza=(0, 0, 2*k*math.sin(TAU*t*3))); k = tramo(t, 2.62, 3.30, .06, .08); w = math.sin(TAU*t*3.6); mas(p, boca=8*k*w, cabeza=(4*k*w, 0, 0)); p['tro'][2] += .030*k*w; mas(p, manoD=mm(0, .030*k*w, 0), manoI=mm(0, .030*k*w, 0)); se_le_escapa(p, t, tramo(t, 3.72, 4.62, .15, .2), 3.2, 20)
    return claves([(0, P0()), (.34, a), (.66, b), (.96, c), (1.74, c), (1.98, e), (2.44, e), (2.60, g), (3.30, g), (3.50, con(b, cabeza=(10, 0, 0), parpadoD=.6, parpadoI=.6, cejaD=.08, cejaI=.08)), (3.78, h), (4.62, h), (4.88, a), (T_DTR, P0())], suma=suma)
def fx_don_tronco(t, W, pos): d = {}; u = (t - 3.86)/.9; c = V(.05, 1.42, .62); return {'Corazon0': (c + V(.05*math.sin(6*u), .45*u, 0), rz(.2*math.sin(7*u)), .95*nace(u, .18, .3))} if 0 < u < 1 else d
T_HUE = 4.00
def _huellas():
    """Mira para atrás: dejó huellas. ¡Huellas! Las barre con la cola, prolijo, moviendo las caderas. Mira de nuevo: ahora hay una marca enorme de cola. Se va silbando."""
    a = QUI(**{**PARADO, 'cadera': (0, -.030, 0), 'giro': (0, 20, 0), 'torso': (4, 30, 0), 'cabeza': (14, 40, 0)}, shu=0, manoD=SUELTA_D, **{**OYE, 'boca': 6, 'parpadoD': -.05, 'parpadoI': -.05}); b = QUI(cadera=(0, -.170, .020), giro=(16, 0, 0), torso=(10, 0, 0), cabeza=(-18, 0, 0), pieD=PZ(.110, .100, 26), pieI=PZ(-.110, .020, -28), colaF=(0, 0, 0, 0, 1), shu=0, manoD=palma('D', (.250, .720, .330), (-.1, -.75, .60), (0, -.6, -.7), .2, 'T', polo=(1.0, .1, -.6)), masc=1, boca=0, parpadoD=.40, parpadoI=.40); c = con(a, giro=(0, -18, 0), torso=(4, -30, 0), cabeza=(16, -42, 0), masc=0, dobla=(.8, .8), boca=0); d = QUI(cadera=(0, .002, 0), torso=(-5, 0, 0), cabeza=(-14, 12, 6), masc=0, boca=5, sonrie=(-.3, -.3), parpadoD=.35, parpadoI=.35, mirada=(9, 6), shu=0, manoD=palma('D', (.300, .900, -.300), (-.8, -.4, -.2), (0, .2, -1), .2, 'T', polo=(1.0, .1, -1)))
    def suma(p, t): k = tramo(t, 1.02, 2.30, .10, .10); w = math.sin(TAU*(t - 1.02)*2.35); mas(p, cola=(0, 40*k*w, 18*k*math.sin(TAU*(t - 1.02)*2.35 - .9)), cadera=(.050*k*w, 0, 0), giro=(0, -10*k*w, -5*k*w), torso=(0, 10*k*w, 5*k*w), cabeza=(0, 2*k*w, 0)); k = tramo(t, 3.14, 3.70, .1, .1); mas(p, cabeza=(0, 0, 3*k*math.sin(TAU*t*3)))
    return claves([(0, P0()), (.36, a), (.74, a), (1.02, b), (2.30, b), (2.60, c), (2.94, c), (3.16, d), (3.70, d), (T_HUE, P0())], suma=suma)
def fx_huellas(t, W, pos):
    d = {}; k = tramo(t, 1.05, 2.30, .06, .06)
    if k > .02 and 'Cola8' in pos: q = pos['Cola8']; d.update({f'Nieve{i}': (V(q[0], .05, q[2]) + V(.22*math.sin(i*2.1 + t*9), .16*u*(1 - u)*4, .22*math.cos(i*1.7 + t*7)), I3, 1.5*nace(u, .2, .4)*k) for i in range(8) for u in ((t*2.2 + i/8) % 1.0,)})
    return junta(d, {f'Nota{i}': (en_cab(W, pos, .10 + .10*i, -.12 + .42*u, .58), rz(.4*math.sin(6*u + i)), .9*nace(u, .2, .4)) for i in range(2) for u in ((t - 3.18 - .26*i)/.50,) if 0 < u < 1})
T_ESTI = 3.00
def _estira():
    """El saludo al sol, versión trineo: las patas adelante, la cola arriba, un bostezo que termina cantando."""
    a = LI('suelo', cadera=(0, -.030, -.150), giro=(44, 0, 0), torso=(20, 0, 0), cabeza=(-42, 0, 0), pieD=PZ(.090, .060, 16), pieI=PZ(-.090, .040, -18), manoD=palma('D', (.250, .640, .760), (.05, -.10, 1), (0, -1, -.1), .0, 'R', polo=(1.0, .2, -.2)), manoI=palma('I', (-.250, .640, .760), (-.05, -.10, 1), (0, -1, -.1), .0, 'R', polo=(1.0, .2, -.2)), parpadoD=.9, parpadoI=.9, colaF=(.7, 0, 0, 0, 0), cola=(16, 0, 0)); b = LI('suelo', cadera=(0, .010, 0), giro=(-4, 0, 0), torso=(-14, 0, 0), cabeza=(-26, 0, 6), pieD=PZ(.060, .040, 18, talon=22), pieI=PZ(-.060, -.010, -24, talon=22), manoD=palma('D', (.420, 1.680, .060), (.20, .95, -.10), (0, .1, 1), .5, 'T', polo=(1.0, .2, -.2)), manoI=palma('I', (-.420, 1.680, .060), (-.20, .95, -.10), (0, .1, 1), .5, 'T', polo=(1.0, .2, -.2)), **{**AULLIDO, 'boca': 36, 'lengua': (.4, -.5)}); c = LI('suelo', cadera=(.030, -.030, 0), torso=(2, 0, -8), cabeza=(6, 0, 10), masc=0, boca=6, parpadoD=.5, parpadoI=.6, sonrie=(.8, .6))
    def suma(p, t): k = tramo(t, .50, .92, .1, .1); mas(p, giro=(0, 0, 1.0*k*math.sin(TAU*t*12)), cola=(0, 10*k*math.sin(TAU*t*3), 0)); k = tramo(t, 1.40, 2.00, .1, .1); mas(p, torso=(0, 0, .8*k*math.sin(TAU*t*11)))
    return claves([(0, P0()), (.46, a), (.94, a), (1.36, b), (2.00, b), (2.30, c), (2.60, con(c, torso=(2, 0, 6), cadera=(-.030, -.030, 0), cabeza=(6, 0, -6))), (T_ESTI, P0())], suma=suma)

# ------------------------------------------------------------------------------ sentarse y dormir
T_SEN, T_SENL, T_PAR_ = .80, 6.0, .75
def SENT(**k):
    """Sentado con las piernas cruzadas, como en el dojo, y la cola dándole la vuelta."""
    return QUI(**{**dict(cadera=(0, -.560, -.060), giro=(-2, 0, 0), torso=(4, 0, 0), cabeza=(-2, 0, 0), pieD=pie(-.020, .060, .400, 0, -62, 0, -58), pieI=pie(.020, .050, .300, 0, 62, 0, 58), manoD=palma('D', (.330, .560, .380), (.10, -.10, .98), (0, -.95, -.2), .25, 'T', polo=(1.0, .1, -.5)), manoI=palma('I', (-.330, .560, .380), (-.10, -.10, .98), (0, -.95, -.2), .25, 'T', polo=(1.0, .1, -.5)), colaF=(0, 0, 1, 0, 0), cola=(0, 0, 0), tela=(.2, 70)), **GUARDA('suelo'), **k})
def _sienta(): m1 = QUI(cadera=(0, -.260, -.060), giro=(12, 0, 0), torso=(16, 0, 0), cabeza=(6, 0, 0), manoD=palma('D', (.320, .620, .340), (.1, -.7, .7), (0, -.7, -.7), .2, 'T'), manoI=palma('I', (-.320, .620, .340), (-.1, -.7, .7), (0, -.7, -.7), .2, 'T'), colaF=(0, 0, .45, 0, 0), **GUARDA('suelo')); return claves([(0, P0()), (.30, m1), (.54, SENT(cadera=(0, -.585, -.060), torso=(8, 0, 0))), (T_SEN, p_sentado(0))])
def fx_sienta(t, W, pos): return nieve(t, .50, V(0, .05, .05), 8, .7, .28)
def p_sentado(t):
    """Medita. Muy en serio. Se le abre un ojo. Lo cierra. Se le mueve la punta de la cola."""
    T = T_SENL; b = aire(t, T/2, .45); k = tramo(t, 2.20, 3.10, .05, .06); p = SENT(parpadoD=.98, parpadoI=.98, sonrie=(.3, 0)); mas(p, cadera=(0, .004*b, 0), torso=(-2*b, 0, 0), cabeza=(-1.2*b + 3*campana(t, 4.60, .22), 0, 2*S_(t, T)), respira=1.5*b, parpadoI=-.80*k, mirada=(-10*k, 0), cejaI=.09*k, cola=(1.2*b, 4*S_(t, T/2), 14*tramo(t, 3.4, 5.2, .2, .2)*math.sin(TAU*t*1.6)), orejaI=(0, -14*campana(t, 1.2, .12), 0)); return p
def _para(): m1 = QUI(cadera=(0, -.260, -.020), giro=(16, 0, 0), torso=(18, 0, 0), cabeza=(2, 0, 0), manoD=palma('D', (.320, .600, .360), (.1, -.7, .7), (0, -.7, -.7), .2, 'T'), manoI=palma('I', (-.320, .600, .360), (-.1, -.7, .7), (0, -.7, -.7), .2, 'T'), colaF=(0, 0, .45, 0, 0), **GUARDA('suelo')); return claves([(0, p_sentado(0)), (.14, SENT(torso=(12, 0, 0), parpadoD=.2, parpadoI=.2)), (.42, m1), (T_PAR_, P0())])
T_DUE, T_DOR, T_DES = 1.90, 5.0, 1.60
def ROSCA(**k):
    """La rosca del perro de trineo: de lado, las rodillas al pecho y la cola tapándole la nariz."""
    return QUI(**{**dict(cadera=(.170, -.455, -.040), giro=(4, 0, 84), torso=(26, 0, 6), cabeza=(34, 0, 62), masc=0, parpadoD=1, parpadoI=1, sonrie=(.6, .6), parpB=(0, 0), duerme=1.0, dobla=(.3, .5), pieD=pie(-.060, .240, .330, 0, 4, 10, 0, 1), pieI=pie(.060, .100, .360, 0, -4, 16, 0, 1), manoD=palma('D', (.360, .900, .420), (-.75, .20, .55), (0, -.8, -.5), .45, 'T', polo=(1.0, -.6, .2)), manoI=palma('I', (-.300, 1.060, .420), (.50, .60, .50), (.6, -.5, 0), .35, 'T', polo=(.8, -.8, .3)), colaF=(0, 0, 1, 0, 0), cola=(-16, 26, 0), tela=(.2, 70)), **GUARDA('suelo'), **k})
def _duerme():
    """Bostezo, da una vuelta sobre sí mismo, como en la nieve, y se enrosca."""
    a = SENT(torso=(-6, 0, 0), cabeza=(-24, 0, 0), boca=32, lengua=(.3, -.4), parpadoD=.95, parpadoI=.95, manoD=palma('D', (.140, 1.260, .620), (-.70, .60, .10), (0, 0, -1), .2, 'C', polo=(1.0, -.4, -.1))); b = SENT(torso=(10, 0, 8), cabeza=(16, 0, 12), boca=0, parpadoD=.75, parpadoI=.80); c = con(ROSCA(), cadera=(.100, -.500, -.060), giro=(4, 0, 44), torso=(18, 0, 6), cabeza=(26, 0, 30), duerme=0, parpadoD=.9, parpadoI=.9, pieD=pie(-.040, .160, .360, 0, -20, 6, -20, .6), pieI=pie(.040, .080, .340, 0, 20, 8, 20, .6)); return claves([(0, p_sentado(0)), (.42, a), (.78, a), (1.08, b), (1.46, c), (T_DUE, p_dormido(0))])
def p_dormido(t):
    """Sueña que corre: le patalean los pies. Un día sí y otro también, habla dormido."""
    T = T_DOR; b = aire(t, T/2, .42); p = ROSCA(); k = tramo(t, 2.70, 3.70, .12, .15); w = math.sin(TAU*t*5.0); mas(p, respira=2.4*b, torso=(-1.6*b, 0, 0), cola=(2.4*b, 0, 0), boca=5*k*abs(math.sin(TAU*t*2.4)), orejaI=(0, -16*campana(t, 2.75, .12), 0)); p['pieD'][2] += .040*k*w; p['pieI'][2] -= .040*k*w; p['pieD'][1] += .02*k*abs(w); return p
def fx_dormido(t, W, pos): return {f'Zeta{i}': (en_cab(W, pos, .18 + .12*u, .10 + .10*i*0, .20) + V(.10*math.sin(5*u + i), .20 + .75*u, .05), rz(.2*math.sin(4*u)), (.6 + .7*u)*nace(u, .15, .25)) for i in range(3) for u in ((t/T_DOR*2 + i/3) % 1.0,)}
def _despierta():
    """Despierta de un salto: ¿quién habló? ¿Fui yo? ¿Qué dije?"""
    a = SENT(cadera=(0, -.500, -.060), torso=(-6, 0, 0), cabeza=(-4, 0, 0), gola=.8, **{**OYE, 'boca': 14, 'parpadoD': -.08, 'parpadoI': -.08, 'pupila': .34}); b = SENT(cabeza=(0, 38, 0), dobla=(.7, .7), masc=0, parpadoD=.02, parpadoI=.02, cejaD=.12, cejaI=.12, mirada=(8, 0)); c = SENT(cabeza=(0, -38, 0), dobla=(.7, .7), masc=0, parpadoD=.02, parpadoI=.02, cejaD=.12, cejaI=.12, mirada=(-8, 0)); return claves([(0, p_dormido(0)), (.30, a), (.52, a), (.78, b), (1.10, c), (1.34, SENT(cabeza=(6, 0, 0), parpadoD=.6, parpadoI=.6)), (T_DES, p_sentado(0))])
def fx_despierta(t, W, pos): k = tramo(t, .22, .62, .06, .10); return {'Admira': (en_cab(W, pos, .02, .52, .05), I3, 1.2*k)} if k > .02 else {}

def _todos():
    II = ('I', 'I'); return [('Saludo', T_SAL_, _saludo(), None, 30, II), ('Risa', T_RIS, _risa(), fx_risa, 30, II), ('Enojo', T_ENO, _enojo(), fx_enojo, 30, II), ('Tristeza', T_TRI, _tristeza(), fx_tristeza, 30, II), ('Sorpresa', T_SOR, _sorpresa(), fx_sorpresa, 60, II), ('Carino', T_CAR, _carino(), fx_carino, 30, II), ('Orgullo', T_ORG, _orgullo(), fx_orgullo, 30, II), ('Baile_loop', T_BAI, p_baile, fx_baile, 30, '-'),
        ('Secreto', T_SEC, _secreto_g(), fx_secreto_g, 30, II), ('Aulla', T_AUL, _aulla(), fx_aulla, 30, II), ('Huellas', T_HUE, _huellas(), fx_huellas, 30, II), ('Se_estira', T_ESTI, _estira(), None, 30, II),
        ('Se_sienta', T_SEN, _sienta(), fx_sienta, 30, ('I', '-')), ('Sentado_loop', T_SENL, p_sentado, None, 30, '-'), ('Se_para', T_PAR_, _para(), None, 30, ('-', 'I')), ('Se_duerme', T_DUE, _duerme(), None, 30, '-'), ('Dormido_loop', T_DOR, p_dormido, fx_dormido, 30, '-'), ('Despierta', T_DES, _despierta(), fx_despierta, 30, '-')]
def clips(): return _todos() + [('Don_tronco', T_DTR, _don_tronco(), fx_don_tronco, 30, ('I', 'I'))]

# ------------------------------------------------------------------------------ los mismos gestos con el arma de las otras dos clases
SUELTAN = ('Saludo', 'Carino', 'Orgullo', 'Baile_loop', 'Secreto', 'Se_estira', 'Se_sienta', 'Sentado_loop', 'Se_para', 'Se_duerme', 'Dormido_loop', 'Despierta', 'Victoria', 'Cae', 'Caido_loop', 'Levanta')
def variantes(clase, ap):
    """Los que cambian: con el báculo, los que sueltan el arma; con las hachas, todos, porque la otra mano también lleva una y se le quedaría en la cara."""
    import husky_siberiano_pelea as PE; antes = CLASE[0]; CLASE[0] = clase
    try: L = _todos() + [q for q in PE.clips() if q[0] in SUELTAN + ('Aturdido_loop', 'Herido_loop')]
    finally: CLASE[0] = antes
    sal = []
    for n, T, f, fx, fps, u in L:
        if clase == 'brujo' and n not in SUELTAN: continue
        def g(t, f=f, T=T, n=n):
            a = CLASE[0]; CLASE[0] = clase
            try: p = f(t)
            finally: CLASE[0] = a
            if clase == 'berserker' and p['hacL'][0] == 0: k = 1.0 if n.endswith('_loop') else suave(min(1, t/.24))*suave(min(1, (T - t)/.24)); p['hacL'][:] = HACHAS_P['hacL']; p['hacL'][0] = k
            return p
        sal.append((n.replace('_loop', '') + ap + ('_loop' if n.endswith('_loop') else ''), T, g, None, 30, '-'))
    return sal
