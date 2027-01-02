"""El Rottweiler cuando no pelea: lo que siente y lo que hace si lo dejan solo.

Es el herrero de los perros. Serio, seco, de pocas palabras: no mueve la cola por cualquiera. Lo que siente no se le nota en la cara, se le nota en la fragua que lleva en el pecho:
se le aviva, se le apaga, se le abre la puerta sola. Y tiene un secreto: las noches de helada deja una brasa en la puerta del que no tiene leña, y se va antes de que despierten.
Para todo esto planta un hacha a cada lado, de cabeza en el suelo, donde ya las tenía.
"""
from rottweiler_clips import *
import rottweiler_clips as C
OD, OI = dict(hacL=(1, *PLANTA_D)), dict(espL=(1, *PLANTA_I))                                                              # las hachas plantadas a sus lados
BAST_I = dict(Q=PLANTA_I[:3], eje=PLANTA_I[3:6], filo=PLANTA_I[6:9], d=(.55, -.05, .85), polo=(1.0, -.3, -.6))
def UNA(**k): return QI(**{**OD, 'manoD': SUELTA_D, **k})                                                                   # el hacha al hombro y la otra mano libre
def LIB(**k): return QI(**{**OD, **OI, 'manoD': SUELTA_D, 'manoI': SUELTA, **k})                                            # las dos manos libres
def DEJA(**k): return QI(**{**HI(**BAST_I), **HD(**BASTON), **k})                                                           # las dos de bastón: el momento de soltarlas
TOMA = lambda **k: QI(**{**OD, **k})                                                                                        # la mano ya en el mango del hacha plantada: ahí la suelta y ahí la toma
TOMA2 = lambda **k: DEJA(**{**OD, **OI, **k})
PASA = lambda **k: QI(**{**HI((-.900, 1.040, .380), (-.62, .06, .78), (-.5, -.75, -.3), d=(.35, -.10, .93), polo=(1.0, -.3, -.5)), **k})          # del suelo al hombro el hacha pasa por afuera, no por el muslo
def bis(l): return dict(manoD=l, manoI=espejo_(l))
def horno(W, pos, s=.05): R = E_['R']; n = W['Puerta'] @ np.array(R.PUE['n'], float); c = pos['Puerta'] + W['Puerta'] @ (np.array(R.PUE['c'], float) - E_['e'].P['Puerta']); return c + n*s, n
def vaho(t, t0, W, pos, n=3, base=0, hacia=(0, .2, 1), dura=.8, k=1.0, nom='Humo'):
    """Una bocanada: sale de la boca y sube."""
    d = {}; h = uni(W['Cabeza'] @ np.array(hacia, float))
    for i in range(n):
        u = (t - t0 - .07*i)/dura
        if 0 < u < 1: d[f'{nom}{base + i}'] = (en_cab(W, pos, .02*(i - 1), -.17, .50) + h*.42*(1 - (1 - u)**2)*k + Y1*.30*u*u, ry(i*1.3 + u), k*(.35 + 1.0*u)*(1 - u)**.7*min(1, u*6))
    return d
def chimenea(t, t0, W, pos, n=4, base=0, dura=1.2, k=1.0, nom='Humo'):
    """Humo que le sale por el lomo, del fuelle: cuando se apaga."""
    d = {}
    for i in range(n):
        u = (t - t0 - .16*i)/dura
        if 0 < u < 1: d[f'{nom}{base + i}'] = (pos['Cuello'] + W['Cuello'] @ V(.10*math.sin(i*2.1), .16, -.26) + V(.05*math.sin(4*u + i), .62*u, -.10*u), ry(i + u), k*(.4 + .9*u)*(1 - u)**.8*min(1, u*5))
    return d
AGACHADAS = dict(orejaD=(9, 0, 0), orejaI=(9, 0, 0)); ATRAS = dict(orejaD=(-18, 0, 0), orejaI=(-18, 0, 0))

# ------------------------------------------------------------------------------ emociones
T_SAL_ = 1.90
def _saludo():
    """Saludo de herrero: dos puñetazos en la puerta del horno, clang, clang, y baja la cabeza una vez. Con eso basta."""
    a = UNA(cadera=(0, -.022, 0), torso=(-3, -5, 0), cabeza=(-5, -2, 0), manoD=puño('D', (.360, 1.250, .650), (.15, .95, .10), (-.70, .0, -.70), 'T', polo=(1.0, -.2, -.2)), **{**SERIO, 'cenoD': 8, 'cenoI': 8}); b = con(a, cadera=(0, -.030, 0), torso=(3, 5, 0), cabeza=(-1, -6, 0), manoD=puño('D', (.090, 1.205, .455), (.10, .95, .10), (-.55, 0, -.85), 'T', polo=(1.0, -.2, 0)), fuelle=.86, furia=.35)
    c = con(b, cabeza=(19, -2, 0), torso=(7, 3, 0), parpadoD=.92, parpadoI=.92, cenoD=2, cenoI=2, furia=.15); d = con(b, cabeza=(-7, -2, 3), torso=(-2, 2, 0), **{**TIBIO})
    return claves([(0, P0()), (0.06, TOMA()), (.24, a), (.33, b), (.45, a), (.54, b), (.76, con(b, cabeza=(-6, -2, 0))), (1.00, c), (1.20, c), (1.46, d), (1.74, TOMA()), (T_SAL_, P0())])
def fx_saludo(t, W, pos): c, n = horno(W, pos); return junta(*(junta(chispitas(t, x, fijo(f'sa{i}', t, x + .004, c), n + Y1*.5, 7, 1.7, .42, 8*i, .9, .9, i + 2), destello(t, x, fijo(f'sb{i}', t, x + .004, c + n*.04), i, .34, .12, n)) for i, x in enumerate((.33, .54))))
T_RIS = 2.60
def _risa():
    """Se aguanta. Aprieta la boca, pero el fuelle lo delata: jo, jo, jo. Suelta una carcajada con humo y vuelve a ponerse serio, como si hubiera sido otro."""
    a = UNA(cadera=(0, -.030, 0), torso=(4, 0, 0), cabeza=(9, -10, 0), sonrie=(-.6, -.6), boca=0, parpadoD=.55, parpadoI=.55, cenoD=8, cenoI=8, parpB=(.5, .5), mirada=(10, 0), rubor=.6); b = UNA(cadera=(0, -.060, -.020), giro=(-5, 0, 0), torso=(-13, 0, 0), cabeza=(-19, 0, 5), manoD=palma('D', (.170, .960, .520), (-.92, .10, .12), (0, 0, -1), .15, 'T', polo=(1.0, -.3, -.3)), furia=.30, rubor=.6, **{**RIE, 'boca': 21}); c = con(b, cadera=(0, -.110, .010), giro=(8, 0, 0), torso=(14, 0, 0), cabeza=(4, 0, -5), boca=14)
    s = UNA(cadera=(0, -.018, 0), torso=(-2, 0, 0), cabeza=(-4, 16, 0), mirada=(-14, 0), **{**SERIO, 'cenoD': 17, 'cenoI': 17})
    def suma(p, t): k, g = tramo(t, .16, .66, .08, .05), tramo(t, .74, 1.72, .08, .16); w = math.sin(TAU*t*5.2); v = math.sin(TAU*t*4.6); mas(p, fuelle=.22*k*w + .30*g*v, torso=(1.2*k*w + 2.8*g*v, 0, 0), cadera=(0, .006*k*w + .016*g*v, 0), cabeza=(1.0*k*w + 2.6*g*math.sin(TAU*t*4.6 - .7), 0, 0), boca=6*g*v, respira=1.4*g*v, hombroD=(3*k*w + 4*g*max(0, v), 0), hombroI=(3*k*w + 4*g*max(0, v), 0), manoD=mm(0, .012*g*v, 0))
    return claves([(0, P0()), (0.05, TOMA()), (.18, a), (.64, a), (.80, b), (1.18, b), (1.40, c), (1.66, con(b, cabeza=(-14, 0, -3))), (1.98, s), (2.26, s), (2.46, TOMA()), (T_RIS, P0())], suma=suma)
def fx_risa(t, W, pos): return junta(vaho(t, .80, W, pos, 3, 0, (0, .5, 1), .7, .8), vaho(t, 1.22, W, pos, 3, 3, (0, .5, 1), .7, .8), chispitas(t, .80, en_cab(W, pos, 0, -.15, .52), W['Cabeza'] @ V(0, .7, 1), 7, 1.5, .5, 0, .6, .8), chispitas(t, 1.24, en_cab(W, pos, 0, -.15, .52), W['Cabeza'] @ V(0, .7, 1), 7, 1.5, .5, 8, .6, .8, 4))
T_ENO = 2.80; TRES = (.46, .90, 1.36)
def _enojo():
    """Avisa golpeando el piso con el hacha. Uno. Dos. Al tres ya estás tarde."""
    K = [(0, P0())]; up = lambda k: HD((.800, .900 + .16 + .10*k, .330 + .03*k), (.10, -1, .10), BASTON['filo'], d=BASTON['d'], polo=BASTON['polo']); dn = HD(**BASTON)
    for i, x in enumerate(TRES):
        k = (i + 1)/3; F = dict(furia=.30*k + .10, fuelle=1.0 + .14*k, **{**SERIO, 'grune': (.5*k + .2, .4*k + .1), 'cenoD': 18 + 9*k, 'cenoI': 18 + 9*k, 'parpadoD': .36 + .08*k, 'parpadoI': .36 + .08*k, 'gola': .30*k}); B = dict(cadera=(0, -.020 - .05*k, 0), giro=(3 + 3*k, 4, 0), torso=(2 + 4*k, 3, 0), cabeza=(4 + 2*k, -4, 0), **{'pieD': PZ(.100 + .02*k, .070, 22), 'pieI': PZ(-.100 - .02*k, -.040, -30)}); K += [(x - .16, QI(**{**B, 'cadera': (0, -.006, 0), **F, **up(k)})), (x, QI(**{**B, **F, **dn}))]
        if i < 2: K.append((x + .14, QI(**{**B, **F, **dn})))
    r = QI(cadera=(0, -.110, .050), giro=(9, 0, 0), torso=(8, 0, 0), cabeza=(-16, 0, 0), asoma=(.040, 0), pieD=PZ(.130, .080, 24), pieI=PZ(-.130, -.060, -32), furia=1.0, llama=.9, rojo=(.8, 1.0), fuelle=1.5, **{**RUGE, 'boca': 25, 'gola': .9}, **dn); q = lambda t: tramo(t, 1.48, 2.12, .05, .12)
    return claves(K + [(1.50, r), (2.10, r), (2.36, QI(furia=.4, fuelle=1.2, **{**AVISA}, **dn)), (T_ENO, P0())], suma=lambda p, t: mas(p, boca=2.5*q(t)*math.sin(TAU*t*9), cabeza=(0, .9*q(t)*math.sin(TAU*t*7), 1.4*q(t)*math.sin(TAU*t*15)), fuelle=.10*q(t)*math.sin(TAU*t*8)))
def fx_enojo(t, W, pos):
    f = lambda i: fijo(f'en{i}', t, TRES[i] + .004, en_hacha2(W, pos, .80))*V(1, 0, 1) + V(0, .03, 0); return junta(*(junta(chispitas(t, x, f(i), (0, 1, .4), 5 + 2*i, 1.6 + .5*i, .40, 8*i, .9, .8 + .15*i, i), polvareda(t, x, f(i), 3, .5 + .15*i, .45, 3*i, .4)) for i, x in enumerate(TRES)), grietas(t, 1.36, f(2), .9, .9), piedras(t, 1.36, f(2), 6, 1.9), bufido(t, 2.22, en_cab(W, pos, 0, -.10, .54), W['Cabeza'] @ Z_, 0, 2))
T_TRI = 3.40
def _tristeza():
    """Se le apaga el horno. Abre la puerta, mira: queda una brasa. La sopla. No prende. La cierra despacio."""
    m_ = lambda x, y, z: palma('D', (x, y, z), (-.70, .62, -.25), (-.35, 0, -1), .25, 'T', polo=(1.0, -.4, -.3)); a = UNA(cadera=(0, -.050, 0), giro=(5, 0, 0), torso=(12, 0, 0), cabeza=(29, -4, 4), furia=0, fuelle=.80, gola=-.08, puerta=.9, manoD=m_(.330, 1.140, .600), colaF=(0, .9, 0, 0), **AGACHADAS, **{**DUELE, 'boca': 0, 'parpadoD': .30, 'parpadoI': .30, 'sonrie': (-.7, -.7), 'pupila': .9})
    s = con(a, cabeza=(33, -4, 4), torso=(15, 0, 0), boca=5, sonrie=(-.2, -.2), fuelle=.55, asoma=(.020, -.010)); b = con(a, cabeza=(25, 6, -5), fuelle=.60, parpadoD=.95, parpadoI=.95); c = UNA(cadera=(-.010, -.075, 0), giro=(6, 0, -1), torso=(16, 0, -2), cabeza=(24, 10, -8), furia=0, fuelle=.55, gola=-.10, puerta=0, manoD=m_(.130, 1.150, .490), colaF=(0, .9, 0, 0), **AGACHADAS, **{**DUELE, 'boca': 0, 'parpadoD': .62, 'parpadoI': .62, 'sonrie': (-1, -1), 'pupila': .9})
    def suma(p, t): h = tramo(t, 1.86, 2.20, .12, .25); mas(p, respira=2.0*h, fuelle=.30*h, hombroD=(7*h, 0), hombroI=(7*h, 0))
    return claves([(0, P0()), (0.08, TOMA()), (.40, a), (.86, a), (1.04, con(a, cabeza=(27, -4, 4), fuelle=1.0)), (1.20, s), (1.56, s), (1.84, b), (2.16, b), (2.50, c), (2.96, c), (3.24, TOMA()), (T_TRI, P0())], suma=suma)
def fx_tristeza(t, W, pos):
    c, n = horno(W, pos, -.02); k = tramo(t, .34, 2.40, .08, .10)*(.55 + 1.05*tramo(t, 1.20, 1.54, .10, .20) + .08*math.sin(TAU*t*1.7)); return junta({'Tizon1': (c, I3, 1.25*k)} if k > .02 else {}, chispitas(t, 1.24, c, n + Y1, 4, .9, .6, 0, .7, .7), chimenea(t, 1.70, W, pos, 4, 0, 1.3, .85), vaho(t, 1.22, W, pos, 2, 4, (0, -.5, 1), .5, .5))
T_SOR = 1.70
def _sorpresa():
    """Del susto se le abre sola la puerta del horno. La cierra de un manotazo y mira para el lado: aquí no pasó nada."""
    a = QI(raiz=(0, .060, -.020), cadera=(0, .020, -.040), giro=(-5, 0, 0), torso=(-9, 0, 0), cabeza=(-7, 0, 0), puerta=1.0, fuelle=1.55, furia=.9, llama=.4, pieD=PZ(.110, .070, 22, .050, 16), pieI=PZ(-.110, -.050, -28, .040, 18), **ATRAS, **{**DUELE, 'boca': 16, 'sonrie': (-.4, -.4), 'parpadoD': -.10, 'parpadoI': -.10, 'cejaD': .12, 'cejaI': .12, 'pupila': .30, 'gola': .8}); b = con(a, raiz=(0, 0, 0), cadera=(0, -.110, -.040), torso=(2, 0, 0), cabeza=(2, 0, 0), llama=.2, pieD=PZ(.120, .070, 22), pieI=PZ(-.120, -.050, -30))
    c = UNA(cadera=(0, -.090, -.010), torso=(4, 0, 0), cabeza=(12, 0, 0), puerta=.9, furia=.6, fuelle=1.1, manoD=palma('D', (.520, 1.240, .620), (-.30, .90, .10), (-.75, 0, -.6), .1, 'T', polo=(1.0, -.2, -.2)), **{**DUELE, 'boca': 4, 'pupila': .4, 'parpadoD': 0, 'parpadoI': 0}); d = con(c, puerta=0, torso=(-2, 4, 0), cabeza=(4, 0, 0), furia=.25, manoD=palma('D', (.110, 1.205, .475), (-.25, .95, .05), (-.4, 0, -1), .0, 'T', polo=(1.0, -.2, 0)), **{**SERIO, 'parpadoD': .20, 'parpadoI': .20}); e = con(d, torso=(-3, -4, 0), cabeza=(-7, -26, 0), mirada=(12, 5), furia=.05, fuelle=1.0, **{**SERIO, 'cenoD': 6, 'cenoI': 6, 'cejaD': .05})
    return claves([(0, P0()), (.10, a), (.18, con(a, raiz=(0, .070, -.020))), (.28, b), (.46, b), (.62, c), (.72, d), (.86, d), (1.06, e), (1.34, e), (1.56, TOMA()), (T_SOR, P0())])
def fx_sorpresa(t, W, pos): c, n = horno(W, pos); k = tramo(t, .06, .60, .05, .12); return junta({'Admira': (en_cab(W, pos, 0, .62, .05), I3, 1.5*k)} if k > .02 else {}, chispitas(t, .09, c, n + Y1*.6, 14, 2.6, .6, 0, .8, 1.1), {f'Tizon{i}': (c + n*(.10 + .9*u) + V(.16*(i - 1)*u, .55*u - 1.5*u*u, 0), eje_giro(X_, 9*u + i), 1.0*nace(u, .1, .3)) for i in range(3) for u in ((t - .10 - .04*i)/.55,) if 0 < u < 1}, destello(t, .72, fijo('so', t, .724, c), 1, .4, .12, n))
T_CAR = 3.00
def _carino():
    """No sabe decir te quiero. Abre la puerta del horno y te hace un lugar al lado: acércate, que está helando."""
    a = UNA(cadera=(0, -.110, 0), giro=(4, 0, 0), torso=(7, 0, 0), cabeza=(8, 0, 8), puerta=1.0, furia=.45, fuelle=1.1, manoD=palma('D', (.420, 1.150, .600), (-.55, .55, .30), (-.55, 0, -.8), .15, 'T', polo=(1.0, -.4, -.3)), **{**TIBIO, 'cenoD': -2, 'cenoI': -2}); b = con(a, cadera=(-.020, -.120, 0), torso=(5, 8, -5), cabeza=(5, -2, 11), manoD=palma('D', (.900, 1.080, .420), (.62, .20, .75), (-.65, .65, .35), .08, 'T', polo=(1.0, -.5, -.4)), boca=6, sonrie=(1.25, 1.10), parpB=(.6, .6), parpadoD=.42, parpadoI=.42)
    def suma(p, t): k = tramo(t, .96, 2.20, .2, .2); mas(p, manoD=mm(-.020*k*math.sin(TAU*t*1.5), .020*k*math.sin(TAU*t*1.5), 0), torso=(0, 0, 1.0*k*math.sin(TAU*t*.8)), fuelle=.10*k*math.sin(TAU*t*.9), furia=.10*k*math.sin(TAU*t*.9), cola=(4*k, 12*k*math.sin(TAU*t*1.9), 8*k*math.sin(TAU*t*1.9 - .8)))
    return claves([(0, P0()), (0.08, TOMA()), (.42, a), (.70, a), (1.04, b), (2.20, b), (2.56, con(a, puerta=0, manoD=palma('D', (.130, 1.150, .490), (-.70, .62, -.25), (-.35, 0, -1), .2, 'T', polo=(1.0, -.4, -.3)))), (2.86, TOMA()), (T_CAR, P0())], suma=suma)
def fx_carino(t, W, pos): c, n = horno(W, pos); d = {f'Cora{i}': (c + n*(.12 + .16*u) + V((.62 + .10*i)*suave(u*1.7) + .05*math.sin(6*u + i), .06 + .92*u, 0), ry(.5*math.sin(3*u + i)), (1.5 - .15*i)*nace(u, .18, .30)) for i in range(3) for u in ((t - .72 - .42*i)/1.35,) if 0 < u < 1}; return junta(d, *(chispitas(t, .60 + .38*i, c, n*.5 + Y1, 5, 1.0, .9, 6*i, .7, .8, i + 3) for i in range(4)))
T_ORG = 2.80
def _orgullo():
    """Mira el filo a contraluz, le saca una mota de un soplido y se lo vuelve a poner al hombro. La hizo él."""
    a = QI(cadera=(0, -.030, 0), torso=(-2, 10, 0), cabeza=(4, 32, 3), **HI((-.680, 1.270, .430), (-.06, .95, .30), (.45, -.25, .86), d=(.10, .15, .95), polo=(1.0, -.2, -.4)), **{**SERIO, 'parpadoD': .55, 'parpadoI': .12, 'cenoD': 14, 'cenoI': 4, 'mirada': (-6, 8)}); b = con(a, cabeza=(-2, 34, -2), boca=6, sonrie=(-.2, -.2), fuelle=.70, mirada=(-4, 10)); c = con(a, cabeza=(-6, 28, 3), **{**TIBIO, 'boca': 5, 'sonrie': (1.2, .9)}, **HI((-.700, 1.340, .400), (-.10, .98, .16), (.70, -.10, .65), d=(.10, .20, .94), polo=(1.0, -.2, -.4))); s = QI(cadera=(0, .006, 0), torso=(-9, 0, 0), cabeza=(-13, 0, 0), gola=.10, fuelle=1.3, furia=.2, **{**TIBIO, 'boca': 4, 'sonrie': (1.1, .8), 'parpadoD': .5, 'parpadoI': .5})
    return claves([(0, P0()), (.40, a), (.86, con(a, cabeza=(5, 28, 5))), (1.00, con(a, fuelle=1.25)), (1.10, b), (1.34, b), (1.58, c), (1.86, c), (2.16, s), (2.50, s), (T_ORG, P0())])
def fx_orgullo(t, W, pos): return junta(vaho(t, 1.12, W, pos, 3, 0, (0, .2, 1), .5, .55, 'Bufido'), chispitas(t, 1.18, filoI(W, pos), (.3, .5, 1), 5, 1.2, .4, 0, .6), {'Destello0': (en_hoja(W, pos, .74, .30), rz(2.2*t), 1.0*campana(t, 1.70, .16))} if 1.5 < t < 1.9 else {})
T_BAI = 2.00
def p_baile(t):
    """Danza de guerra de los herreros: el piso es el tambor y las hachas, el yunque. Muy serio. Con la lengua afuera."""
    T = T_BAI; b = .5; q = lambda c, w=.10: sum(campana(t, c + T*k, w) for k in (-1, 0, 1)); a = TAU*t/T; bo = abs(math.sin(math.pi*t/b)); L = q(1.5, .26)
    def pisa_(c): u = ((t - c + .30) % T)/.30; return math.sin(math.pi*u)**1.2 if u < 1 else 0.0                       # levanta la pata y la baja justo en el pulso c
    r, l = pisa_(0.0) + pisa_(1.0), pisa_(.5) + pisa_(1.5); ch = q(.25, .15) + q(1.25, .15); ab = q(.75, .22) + q(1.75, .22); Mi = lambda A, B, k: {n: mz(np.array(A[n], float), np.array(B[n], float), k) for n in ('Q', 'eje', 'filo', 'd', 'polo')}
    base = dict(Q=(-.690, 1.120, .360), eje=(-.42, .80, .42), filo=(-.6, -.2, .7), d=(.05, .10, .95), polo=(1.0, -.1, -.5)); choca = dict(Q=(-.300, 1.180, .600), eje=(.36, .90, .24), filo=(-.35, 0, .94), d=(.40, .05, .90), polo=(1.0, -.2, -.4)); abre = dict(Q=(-.880, 1.260, .180), eje=(-.72, .68, .10), filo=(-.5, -.3, .8), d=(-.15, .10, .95), polo=(1.0, -.1, -.4)); K_ = Mi(Mi(base, choca, ch), abre, ab)
    p = con(cadera=(.050*math.sin(a*2 + .3), -.165 + .045*bo, 0), giro=(8, 6*math.sin(a), 0), torso=(8 - 4*ab, 9*math.sin(a), -4*math.sin(a*2 + .3)), cabeza=(2 - 9*L - 5*q(0.0, .09) - 5*q(1.0, .09) + 4*bo, -9*math.sin(a), 7*math.sin(a*2)*(1 - L)), pieD=PZ(.185, .060, 32, .150*r, 6*r), pieI=PZ(-.185, .000, -36, .150*l, 6*l), furia=.45 + .25*ch + .3*L, rojo=(.6, .6), fuelle=1.15 + .22*(1 - bo), llama=.5*L, cola=(8, 14*math.sin(a*2), 10*math.sin(a*2 - .8)), **{**DOS(**K_), **{**APRIETA, 'boca': 4 + 20*L, 'lengua': (1.0*L, .55*L), 'parpadoD': .42 - .50*L, 'parpadoI': .42 - .50*L, 'cejaD': .08*L, 'cejaI': .08*L}}); return p
def fx_baile(t, W, pos): c = (en_hoja(W, pos, .60, .0) + en_hacha2(W, pos, .60, .0))/2; f = lambda s: V(.27*s, .02, .12); return junta(*(junta(chispitas(t, x, fijo(f'ba{i}', t, x + .004, c), (0, 1, .5), 8, 2.2, .42, 8*i, 1.0, 1, i), destello(t, x, fijo(f'ba{i}', t, x + .004, c), i, .5, .12)) for i, x in enumerate((.25, 1.25))), *(polvareda(t, x, f(s), 3, .55, .40, 3*i, .4) for i, (x, s) in enumerate(((.0, 1), (.5, -1), (1.0, 1), (1.5, -1)))))

# ------------------------------------------------------------------------------ cuando lo dejan solo
T_AFI = 4.00; MART = (.86, 1.28, 1.70)
def _afila():
    """Se arregla el filo sin sentarse: apoya un hacha en el yunque de su hombro y le da con el martillo de la otra. Tic. Tic. Tac. Lo mira. Falta poco."""
    Y_ = HD((.480, 1.060, .560), (.32, .90, .30), (.80, -.30, .30), d=(-.45, .15, .85), polo=(1.0, -.4, -.4)); B = dict(cadera=(0, -.060, 0), giro=(3, 6, 0), torso=(3, 8, 0), cabeza=(9, 20, -4), **{**SERIO, 'parpadoD': .40, 'parpadoI': .40, 'mirada': (8, -4), 'cenoD': 11, 'cenoI': 11}); up = lambda k: HI((-.060, 1.560 + .10*k, .520), (.42, .86, .20), (-.86, .42, .0), d=(.55, .20, .80), polo=(1.0, .3, -.1)); dn = HI((.130, 1.400, .520), (.80, .50, .10), (-.45, .85, .0), d=(.65, -.10, .75), polo=(1.0, .1, .0)); K = [(0, P0()), (.50, QI(**B, **Y_, **up(.4), rojo=(0, .5)))]
    for i, x in enumerate(MART): K += [(x - .15, QI(**B, **Y_, **up(1.0), rojo=(0, .5 + .2*i), fuelle=1.15)), (x, QI(**{**B, 'torso': (6, 10, 0)}, **Y_, **dn, rojo=(0, .7 + .2*i), fuelle=.85, furia=.15 + .1*i)), (x + .10, QI(**B, **Y_, **up(.35), rojo=(0, .7 + .2*i)))]
    m_ = QI(cadera=(0, -.030, 0), torso=(-2, -8, 0), cabeza=(2, -22, -3), rojo=(0, .9), **HD((.420, 1.290, .540), (-.06, .95, .28), (-.55, -.25, .80), d=(-.35, .10, .92), polo=(1.0, -.2, -.4)), **{**SERIO, 'parpadoI': .55, 'parpadoD': .12, 'cenoI': 14, 'cenoD': 4, 'mirada': (6, 8)}); f = con(m_, cabeza=(-3, -23, 2), boca=6, fuelle=.70, rojo=(0, .5)); return claves(K + [(2.20, m_), (2.62, con(m_, cabeza=(3, -18, -5))), (2.80, f), (3.05, f), (3.30, con(m_, rojo=(0, 0), **{**TIBIO, 'sonrie': (.6, .4)})), (T_AFI, P0())])
def fx_afila(t, W, pos): return junta(*(junta(chispitas(t, x, fijo(f'af{i}', t, x + .004, en_hacha2(W, pos, .52, .20)), (-.3, 1, .7), 8, 2.1 + .3*i, .45, 8*i, .9, .95, i + 5), destello(t, x, fijo(f'af{i}', t, x + .004, en_hacha2(W, pos, .52, .20)), i % 2, .40 + .08*i, .12)) for i, x in enumerate(MART)), vaho(t, 2.82, W, pos, 3, 0, (0, .1, 1), .6, .55, 'Bufido'))
T_SEC = 5.60
def _secreto():
    """Mira que no lo vea nadie. Saca una brasa del horno con la mano, la deja en el suelo para el que tenga frío y se va. Si lo pillaste, él no fue."""
    N = palma('D', (.420, 1.150, .600), (-.55, .55, .30), (-.55, 0, -.8), .15, 'T', polo=(1.0, -.4, -.3)); l1 = QI(cabeza=(2, 34, 0), torso=(3, 8, 0), mirada=(-10, 0), parpadoD=.46, parpadoI=.46); l2 = UNA(cabeza=(2, -34, 0), torso=(3, -8, 0), mirada=(10, 0), parpadoD=.46, parpadoI=.46); a = UNA(cadera=(0, -.050, 0), torso=(9, 0, 0), cabeza=(24, 0, 2), puerta=1.0, furia=.30, manoD=N, cenoD=6, cenoI=6); b = con(a, manoD=palma('D', (.050, 1.200, .560), (-.35, .05, -.94), (-.2, .95, 0), .30, 'T', polo=(1.0, -.2, .1)), fuelle=1.2)
    c = con(a, cabeza=(20, -6, 3), manoD=palma('D', (.300, 1.220, .720), (-.50, .05, .85), (0, 1, .1), .42, 'T', polo=(1.0, -.4, -.2)), **{**TIBIO, 'cenoD': 0, 'cenoI': 0}); d = UNA(cadera=(0, -.360, .000), giro=(26, 0, 0), torso=(30, 0, 0), cabeza=(2, 0, 4), puerta=.9, furia=.2, pieD=PZ(.150, .220, 26), pieI=PZ(-.150, -.200, -36, talon=34), manoD=palma('D', (.340, .150, 1.000), (-.14, -.25, .95), (0, 1, .25), .35, 'T', polo=(1.0, .3, -.1)), **{**TIBIO, 'cenoD': -4, 'cenoI': -4}); e = con(d, manoD=palma('D', (.360, .330, .940), (-.20, .10, .97), (0, -1, .1), .05, 'T', polo=(1.0, .3, -.1)), cabeza=(-4, 0, 7), sonrie=(.7, .5), parpB=(.5, .5)); g = UNA(cadera=(0, -.020, -.020), torso=(-5, -4, 0), cabeza=(-9, -24, 0), mirada=(14, 6), manoD=SUELTA_D, **{**SERIO, 'cejaD': .04})
    return claves([(0, P0()), (.36, l1), (.62, l1), (.72, TOMA(cabeza=(2, 20, 0), parpadoD=.46, parpadoI=.46)), (1.00, l2), (1.30, l2), (1.64, a), (1.86, b), (2.02, b), (2.34, c), (2.66, c), (3.10, d), (3.26, d), (3.46, e), (4.02, e), (4.44, UNA(cadera=(0, -.060, 0), cabeza=(4, 0, 0), puerta=0, manoD=palma('D', (.110, 1.180, .480), (-.45, .85, .05), (-.4, 0, -1), .1, 'T', polo=(1.0, -.2, 0)))), (4.70, g), (5.10, g), (5.46, TOMA()), (T_SEC, P0())])
def fx_secreto(t, W, pos):
    """Un puñado de carbones encendidos: van del horno a su palma, y de la palma al suelo. Ahí se quedan alumbrando."""
    c, n = horno(W, pos, -.01); m_ = palma_c(W, pos, 'D'); d = {}; piso = V(.330, .060, 1.030)
    if 1.92 < t < T_SEC - .02:
        k = suave((t - 1.92)/.10)*(1 - suave((t - 5.20)/.35)); s = m_ + Y1*.105; x = mz(c, s, suave((t - 1.98)/.16)); u = suave((t - 3.14)/.14); x = mz(x, piso, u)
        for i, (nom, dx, dy, dz, r) in enumerate((('Tizon1', 0, .055, .01, 3.7), ('Tizon3', .098, .012, .02, 2.9), ('Tizon5', -.085, .010, .05, 2.7), ('Tizon0', .02, .0, .105, 2.6), ('Tizon2', -.03, .0, -.085, 2.6))): d[nom] = (x + V(dx, dy, dz)*(.72 + .28*u), ry(1.3*i), k*r*(1 + (.05*math.sin(TAU*t*2.3 + i) if i < 3 else 0)))
    return junta(d, chispitas(t, 1.96, c, n + Y1, 6, 1.2, .6, 0, .8, .9), *(chispitas(t, 3.32 + .30*i, piso + Y1*.10, (0, 1, 0), 5, 1.1, .9, 6 + 5*(i % 4), .5, .9, i + 9) for i in range(5)))
T_ESTI = 3.20
def _estira():
    """Truena el cuello para un lado, para el otro, y abre el pecho hasta que el fuelle no da más. Le sale humo hasta por las orejas."""
    a = LIB(cadera=(0, -.030, 0), torso=(4, 0, -5), cabeza=(4, 0, 27), manoD=palma('D', (.310, 1.640, .260), (-.55, .80, -.1), (-1, -.2, 0), .15, 'T', polo=(1.0, .3, -.1)), parpadoD=.9, parpadoI=.9, sonrie=(-.6, -.6)); b = LIB(cadera=(0, -.030, 0), torso=(4, 0, 5), cabeza=(4, 0, -27), manoI=palma('I', (-.310, 1.640, .260), (.55, .80, -.1), (1, -.2, 0), .15, 'T', polo=(1.0, .3, -.1)), parpadoD=.9, parpadoI=.9, sonrie=(-.6, -.6))
    c = LIB(cadera=(0, .020, .030), giro=(-6, 0, 0), torso=(-19, 0, 0), cabeza=(-24, 0, 0), fuelle=1.65, furia=.4, pieD=PZ(.090, .060, 22, talon=20), pieI=PZ(-.090, -.010, -26, talon=20), **{**bis(puño('D', (.920, 1.560, -.080), (-.60, .50, .60), (.80, .55, .10), 'T', polo=(1.0, .0, -.6)))}, **{**DUELE, 'boca': 27, 'sonrie': (0, 0), 'parpadoD': .96, 'parpadoI': .96, 'lengua': (.4, -.3)})
    return claves([(0, P0()), (.16, PASA()), (.32, DEJA(cadera=(0, -.040, 0))), (.38, TOMA2(cadera=(0, -.040, 0))), (.62, a), (.86, con(a, cabeza=(4, 0, 32))), (1.12, b), (1.40, con(b, cabeza=(4, 0, -32))), (1.80, c), (2.36, c), (2.62, LIB(cadera=(0, -.060, 0), torso=(6, 0, 0), cabeza=(6, 0, 0), parpadoD=.6, parpadoI=.6)), (2.80, TOMA2(cadera=(0, -.040, 0))), (2.86, DEJA(cadera=(0, -.040, 0))), (3.03, PASA()), (T_ESTI, P0())], suma=lambda p, t: mas(p, torso=(0, 0, .9*tramo(t, 1.80, 2.34, .1, .1)*math.sin(TAU*t*12)), cabeza=(0, 0, 5*campana(t, .86, .04) - 5*campana(t, 1.40, .04))))
def fx_estira(t, W, pos): return junta(vaho(t, 1.92, W, pos, 4, 0, (0, .9, .6), .9, 1.0), chimenea(t, 1.86, W, pos, 4, 4, .9, .9), {f'Bufido{i}': (en_cab(W, pos, sg*(.42 + .35*u), .08 + .22*u, -.02), ry(i), .9*nace(u, .15, .5)) for i in range(4) for sg, u in ((1 if i % 2 else -1, (t - 1.90 - .10*(i//2))/.55),) if 0 < u < 1})
T_SEN, T_SENL, T_PAR_ = 1.10, 6.0, 1.15
def SENT(**k):
    """Sentado en el suelo con las piernas estiradas, una hacha a cada lado, la puerta abierta: se calienta las manos en su propio pecho."""
    m_ = palma('D', (.215, .735, .700), (-.45, .85, -.15), (-.20, 0, -1), .06, 'T', polo=(1.0, -.5, -.1)); return LIB(**{**dict(cadera=(0, -.545, -.060), giro=(-10, 0, 0), torso=(12, 0, 0), cabeza=(12, 0, 0), puerta=1.0, furia=.30, fuelle=.95, pieD=PZ(.130, .550, 26, .050, inc=-60), pieI=PZ(-.130, .530, -26, .050, inc=-60), colaF=(0, 0, 1, 0), **bis(m_)), **{**SERIO, 'cenoD': 5, 'cenoI': 5, 'parpadoD': .46, 'parpadoI': .46}, **k})
MEDIO = lambda **k: LIB(**{**dict(cadera=(0, -.330, -.110), giro=(22, 0, 0), torso=(20, 0, 0), cabeza=(-6, 0, 0), pieD=PZ(.130, .230, 24), pieI=PZ(-.130, .190, -26), colaF=(0, 0, .5, 0), **bis(palma('D', (.420, .560, .480), (.10, -.55, .82), (0, -.82, -.55), .25, 'T', polo=(1.0, 0, -.4)))), **k})
def _sienta(): return claves([(0, P0()), (.13, PASA()), (.27, DEJA(cadera=(0, -.080, 0), giro=(8, 0, 0))), (.32, TOMA2(cadera=(0, -.100, 0), giro=(9, 0, 0))), (.54, MEDIO()), (.74, SENT(cadera=(0, -.570, -.060), torso=(16, 0, 0), puerta=0, cabeza=(4, 0, 0))), (T_SEN, p_sentado(0))])
def fx_sienta(t, W, pos): return junta(polvareda(t, .70, V(0, .02, -.10), 8, .9, .55, 0, .55), bufido(t, .84, en_cab(W, pos, 0, -.10, .54), W['Cabeza'] @ Z_, 0, 2))
def p_sentado(t):
    """Se frota las manos frente al horno. Mira a un lado. Vuelve al fuego. Se le cierran los ojos un momento."""
    T = T_SENL; b = aire(t, T/2, .45); g = curva([(0, 0), (1.5, 0), (1.95, 20), (2.9, 21), (3.4, 0), (6.0, 0)], t); f = tramo(t, .40, 1.40, .1, .1) + tramo(t, 4.6, 5.5, .1, .1); w = math.sin(TAU*t*2.0); ci = tramo(t, 3.7, 4.5, .15, .15); p = SENT(); mas(p, cadera=(0, .004*b, 0), torso=(-2.4*b, .10*g, 0), cabeza=(-1.5*b - .45*g + 5*ci, g, 0), mirada=(.35*g, 0), respira=1.6*b, fuelle=.22*b, furia=.14*b + .04*math.sin(TAU*t/T*5), parpadoD=.50*ci + .5*parpadeo(t, 2.4), parpadoI=.50*ci + .5*parpadeo(t, 2.4), manoD=mm(-.035*f, .040*f*w, .012*f), manoI=mm(.035*f, -.040*f*w, .012*f), cola=(1.2*b, 0, 9*campana(t, 5.1, .3) + 9*campana(t, 5.6, .25))); return p
def fx_sentado(t, W, pos): c, n = horno(W, pos); return junta(*(chispitas(t, .3 + 1.0*i, c, n*.6 + Y1, 3, .9, .9, 4*i, .7, .7, i + 11) for i in range(6)), {'Tizon1': (c - n*.05, I3, 1.5), 'Tizon3': (c - n*.05 + V(.05, -.03, 0), I3, 1.2)})
def _para(): return claves([(0, p_sentado(0)), (.18, SENT(puerta=0, torso=(20, 0, 0), cabeza=(-6, 0, 0))), (.46, MEDIO()), (.70, TOMA2(cadera=(0, -.100, 0), giro=(9, 0, 0), torso=(8, 0, 0))), (.76, DEJA(cadera=(0, -.080, 0), giro=(8, 0, 0), torso=(8, 0, 0))), (.95, PASA()), (T_PAR_, P0())])
def fx_para(t, W, pos): c, n = horno(W, pos); k = 1 - suave(t/.14); return {'Tizon1': (c - n*.05, I3, 1.5*k), 'Tizon3': (c - n*.05 + V(.05, -.03, 0), I3, 1.2*k)} if k > .02 else {}
T_DUE, T_DOR, T_DES = 2.20, 5.0, 1.80
def ECHADO(**k):
    """Sentado y vencido por el sueño, con un brazo sobre la guata y el otro en el suelo. La fragua queda a fuego lento."""
    return LIB(**{**dict(cadera=(0, -.545, -.060), giro=(-14, 0, 0), torso=(5, 0, 4), cabeza=(17, -8, 15), puerta=1.0, furia=.35, fuelle=.70, duerme=1.0, pieD=PZ(.150, .560, 32, .050, inc=-62), pieI=PZ(-.130, .500, -28, .050, inc=-58), manoD=palma('D', (.170, .560, .480), (-.95, .10, .10), (0, -.25, -.95), .30, 'T', polo=(1.0, .1, -.2)), manoI=palma('I', (-.660, .070, .260), (-.15, -.10, .98), (0, -1, 0), .30, 'T', polo=(.9, .3, -.5)), colaF=(0, 0, 1, 0), **AGACHADAS), **{**TIBIO, 'parpadoD': 1.0, 'parpadoI': 1.0, 'cenoD': 0, 'cenoI': 0, 'parpB': (0, 0), 'sonrie': (.5, .4)}, **k})
def _duerme():
    """Cabecea una vez. Se endereza: no estaba durmiendo. Cabecea otra vez, y ya no."""
    a = SENT(cabeza=(30, 0, 5), torso=(17, 0, 0), parpadoD=.95, parpadoI=.95); b = SENT(cabeza=(-6, 0, 0), torso=(5, 0, 0), parpadoD=.08, parpadoI=.08, cejaD=.05, cejaI=.05); c = con(ECHADO(), duerme=0, cabeza=(20, -4, 9), parpadoD=.92, parpadoI=.92); return claves([(0, p_sentado(0)), (.50, a), (.66, a), (.80, b), (1.10, con(b, parpadoD=.6, parpadoI=.6)), (1.62, c), (T_DUE, p_dormido(0))])
def p_dormido(t):
    """Ronca con el fuelle. Las brasas suben y bajan con él: por eso, donde duerme, no hace frío."""
    T = T_DOR; b = aire(t, T/2, .44); p = ECHADO(); mas(p, respira=2.6*b, torso=(-3.0*b, 0, 0), cabeza=(-2.0*b, 0, 0), fuelle=.55*b, furia=.30*b, boca=3.0*b, orejaI=(-12*campana(t, 3.3, .13), 0, 0), cola=(0, 0, 8*campana(t, 1.9, .3))); return p
def fx_dormido(t, W, pos): c, n = horno(W, pos); return junta({f'Zeta{i}': (en_cab(W, pos, -.10 - .10*u, .30, .20) + V(.09*math.sin(5*u + i), .16 + .66*u, .05), rz(.2*math.sin(4*u)), (.7 + .8*u)*nace(u, .15, .25)) for i in range(3) for u in ((t/T_DOR*2 + i/3) % 1.0,)}, *(chispitas(t, .35 + .9*i, c, n*.4 + Y1, 3, .8, 1.0, 4*i, .6, .7, i + 11) for i in range(4)), {'Tizon1': (c - n*.05, I3, 1.5), 'Tizon3': (c - n*.05 + V(.05, -.03, 0), I3, 1.2)})
def _despierta():
    """Abre un ojo. Después el otro. ¿Dormido yo? Se aviva el horno de un fuellazo."""
    a = con(ECHADO(), duerme=0, parpadoD=.25, parpadoI=1.0, cenoD=16, cenoI=10, sonrie=(-.2, -.2), cabeza=(12, -6, 10), mirada=(8, 4)); b = SENT(cabeza=(-4, 0, 0), torso=(4, 0, 0), fuelle=1.45, furia=.8, parpadoD=.16, parpadoI=.16, cenoD=12, cenoI=12, gola=.35); return claves([(0, p_dormido(0)), (.26, a), (.62, a), (.90, b), (1.16, con(b, fuelle=.8, furia=.4)), (T_DES, p_sentado(0))])
def fx_despierta(t, W, pos): c, n = horno(W, pos); return junta(chispitas(t, .90, c, n + Y1, 12, 1.9, .6, 0, .9), chimenea(t, .92, W, pos, 3, 0, .7, .7), {'Tizon1': (c - n*.05, I3, 1.5), 'Tizon3': (c - n*.05 + V(.05, -.03, 0), I3, 1.2)})
def clips():
    II = ('I', 'I'); return [('Saludo', T_SAL_, _saludo(), fx_saludo, 30, II), ('Risa', T_RIS, _risa(), fx_risa, 30, II), ('Enojo', T_ENO, _enojo(), fx_enojo, 30, II), ('Tristeza', T_TRI, _tristeza(), fx_tristeza, 30, II), ('Sorpresa', T_SOR, _sorpresa(), fx_sorpresa, 60, II), ('Carino', T_CAR, _carino(), fx_carino, 30, II), ('Orgullo', T_ORG, _orgullo(), fx_orgullo, 30, II), ('Baile_loop', T_BAI, p_baile, fx_baile, 30, '-'),
        ('Afila', T_AFI, _afila(), fx_afila, 30, II), ('Secreto', T_SEC, _secreto(), fx_secreto, 30, II), ('Se_estira', T_ESTI, _estira(), fx_estira, 30, II),
        ('Se_sienta', T_SEN, _sienta(), fx_sienta, 30, ('I', '-')), ('Sentado_loop', T_SENL, p_sentado, fx_sentado, 30, '-'), ('Se_para', T_PAR_, _para(), fx_para, 30, ('-', 'I')), ('Se_duerme', T_DUE, _duerme(), None, 30, '-'), ('Dormido_loop', T_DOR, p_dormido, fx_dormido, 30, '-'), ('Despierta', T_DES, _despierta(), fx_despierta, 30, '-')]
