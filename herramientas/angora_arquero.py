"""El Angora Arquero: las quince habilidades de arco del juego, a su manera. Las flechas y lo que hacen las dibuja mau_disparos.py, las mismas del Mau; aquí está lo que hace él.

Todas sueltan a los 0,20 s, menos el Disparo cargado (tira de la cuerda hasta 1,42, se queda en «Cargado» lo que el jugador aguante y suelta a 1,50) y la Tormenta de flechas, que son cinco:
0,20, 0,50, 0,80, 1,10 y 1,40.

No hace ruido ni gestos de más. Respira, suelta y ya sabe que acertó. Se le escapa lo otro: las explosiones lo asustan, los bichos le dan un repelús y despide a cada flecha como si fuera
un pájaro.
"""
from angora_pelea import *
from angora_pelea import _e
from angora_gestos import CALMA, CONTENTO, ASOMBRO, PENA, SOLTADAS

CAZA = dict(parpadoD=.28, parpadoI=.10, cenoD=4, cenoI=4, pupila=.0, sonrie=(.1, .1), grune=(0, 0)); SEGURO = dict(parpadoD=.55, parpadoI=.55, sonrie=(.4, .2), grune=(0, 0), cenoD=-10, cenoI=-10)
def RAP(g, s, T=.74, a=.09, ts=.20, tq=.42, tn=.60, extra=(), previo=None, tens=.47, fin=None, c=None):
    """La seguidilla de un tiro rápido: sube el arco, tira, suelta, saca otra flecha y vuelve a la guardia."""
    return [(a, previo or con(g, tensa=.22, cadera=g['cadera']*.6)), (ts - .035, g), (ts, con(g, tensa=tens)), (ts + .075, s)] + list(extra) + [(tq + .02, c or CARCAJ()), (tn, fin or GU())]
def flecha(n, T, K, ts=.20, tq=.42, tn=.60, **k): return disparo(n, T, K, ts, tq, tn, **k)

# ------------------------------------------------------------------------------ puntería
T_CAR_, T_LLENA, T_CGD = 2.15, 1.42, 1.20
def LLENO(t=.56, **k): return TIRO(t, **{**dict(Q=(.150, 1.215, .800), cadera=(-.010, -.150, -.010), giro=(2, 54, 0), torso=(-2, 25, 3), cabeza=(-2, -2, -6), pieI=pie(-.030, 0, .370, 0, -4), pieD=pie(.110, 0, -.280, 0, 60), llama=1.0, **CAZA), **k})
def _disparo_cargado():
    """Tira de a poco, sin apuro. Cuando ya no da más, deja de respirar. El mundo se calla. Suelta."""
    a = TIRO(.10, Q=(.070, 1.160, .740), giro=(3, 42, 0), torso=(2, 14, 0), cadera=(0, -.080, 0), **SEGURO); b = LLENO(.34, cadera=(0, -.110, 0), torso=(0, 20, 1)); g = LLENO(); g2 = con(g, tensa=.575, cadera=(-.012, -.160, -.018)); s = SUELTA(TIRO(0, Q=(.155, 1.225, .860), alto=(.64, .76, .12), cadera=(.0, -.175, .050), giro=(3, 56, 0), torso=(-4, 28, 4), pieI=pie(-.030, 0, .370, 0, -4), pieD=pie(.110, 0, -.280, 10, 60)), z=-.14, boca=5, viento=2.2, parpadoD=.75, parpadoI=.75); e_ = con(s, cadera=(0, -.120, .020), viento=.2, boca=0, cabeza=(-3, -2, -4), **SEGURO)
    def suma(p, t): k = tramo(t, .80, 1.49, .30, .01); mas(p, manoI=mm(.004*k*math.sin(TAU*t*11), .004*k*math.sin(TAU*t*9 + 1), 0), torso=(.3*k*math.sin(TAU*t*10), 0, 0)); mas(p, respira=1.6*campana(t, .62, .42) - .5*k); p['fle'][2] = .95*suave((t - .20)/1.20) if t < 1.50 else p['fle'][2]
    return disparo('Disparo_cargado', T_CAR_, [(.20, a), (.62, b), (T_LLENA, g), (1.47, g2), (1.50, con(g2, tensa=.575)), (1.58, s), (1.76, e_), (1.90, CARCAJ()), (2.03, GU())], 1.50, 1.88, 2.03, suma=suma)
def p_cargado(t):
    """Aguanta: el arco cruje, la punta arde y a él no se le mueve ni un bigote. Bueno, uno."""
    a = TAU*t/T_CGD; p = LLENO(); w = lambda k, f=0: math.sin(k*a + f); mas(p, manoI=mm(.0035*w(9), .0035*w(7, 1), 0), torso=(.35*w(8), 0, .2*w(5)), tensa=.006*w(6), respira=-.45, bigoteD=(0, 0, 7*max(0, w(3))**6), orejaD=(0, 3*w(2), 0), cola=(0, 5*w(1), 9*w(1, .8))); p['fle'][2] = .95 + .10*w(4); return p
def _flecha_perforante():
    """Estira el paso, baja y suelta a fondo: que atraviese lo que haya."""
    b = dict(cadera=(0, -.225, .070), giro=(4, 54, 0), torso=(2, 24, 0), cabeza=(2, 0, -6), pieI=pie(-.030, 0, .450, 0, -4), pieD=pie(.110, 0, -.310, 24, 58)); g = TIRO(.50, Q=(.160, 1.150, .820), alto=(.72, .69, .05), **{**b, **CAZA}); s = SUELTA(TIRO(0, Q=(.160, 1.160, .850), alto=(.66, .74, .14), **b), z=-.08, viento=1.8, boca=5, parpadoD=.6, parpadoI=.6)
    return flecha('Flecha_perforante', .84, RAP(g, s, previo=TIRO(.24, Q=(.080, 1.130, .740), cadera=(0, -.070, -.020), giro=(3, 42, 0), torso=(2, 16, 0), pieI=pie(-.030, .110, .240, 0, -4, 14)), extra=[(.38, con(s, viento=.2, boca=0))], tq=.50, tn=.70), tq=.50, tn=.70)
def _tiro_rapido():
    """Desde la cadera y mirando para otro lado."""
    g = TIRO(.32, Q=(.020, 1.080, .840), fr=(0, .03, 1), alto=(.90, .42, .10), giro=(4, 42, 0), torso=(4, 16, 0), cabeza=(-4, -30, 6), cadera=(-.010, -.110, .010), **SEGURO); s = SUELTA(TIRO(0, Q=(.020, 1.080, .820), alto=(.90, .42, .16), giro=(4, 42, 0), torso=(2, 18, 0), cabeza=(-6, -34, 8)), manoD=D_((.470, 1.160, .160), (.40, .50, -.76), (0, .5, .85), .06), parpadoD=1.0, parpadoI=.15, sonrie=(1, .5))
    return flecha('Tiro_rapido', .66, RAP(g, s, tq=.36, tn=.52, a=.08, tens=.33), tq=.36, tn=.52)
def _flecha_explosiva():
    """Le sopla la punta para que prenda, la suelta y se tapa la oreja: ya sabe cómo suena."""
    g = TIRO(.46, Q=(.130, 1.250, .780), fr=(0, .10, 1), giro=(0, 50, 0), torso=(-3, 22, 0), cabeza=(-3, 0, -5), bocao=.7, **{**CAZA, 'sonrie': (0, 0)}); s = SUELTA(TIRO(0, Q=(.130, 1.260, .810), fr=(0, .10, 1), alto=(.64, .76, .12), giro=(0, 50, 0), torso=(-4, 24, 0)), parpadoD=.5, parpadoI=.5); u = GU(cadera=(0, -.190, -.040), giro=(7, 26, 0), torso=(12, 8, 5), cabeza=(12, 10, 9), parpadoD=1, parpadoI=1, sonrie=(-.7, -.7), grune=(.4, .4), cenoD=-60, cenoI=-60, orejaD=(10, 46, 0), orejaI=(10, 50, -10), gola=.45, eriza=.7, manoD=D_((.330, 1.980, .100), (-.65, .70, -.2), (-.8, -.3, .1), .15, 'C', (1.0, .1, -.3)), fle=(0, 1, 0), dosm=(0, .15, 0, 0, 1), tensa=0)
    return flecha('Flecha_explosiva', 1.10, [(.09, TIRO(.22, Q=(.080, 1.180, .750), bocao=1.0, sonrie=(0, 0)))] + RAP(g, s, tq=.80, tn=.96)[1:4] + [(.44, u), (.66, con(u, cabeza=(6, 14, 5), parpadoI=.15, cadera=(0, -.16, -.03))), (.82, CARCAJ()), (.96, GU())], tq=.80, tn=.96, luz=.6)
def _ojo_del_halcon():
    """La zarpa de visera, las pupilas como agujas, y la cabeza quieta como la de su halcón mientras el cuerpo se mueve abajo."""
    a = GU(cadera=(0, -.130, 0), giro=(5, 20, 0), torso=(7, 6, 0), cabeza=(6, 0, 0), manoD=D_((.330, 1.500, .420), (-.6, .7, .3), (0, 0, -1), .3), parpadoD=.7, parpadoI=.7, **SOLTADAS_()); g = GU(cadera=(0, -.040, .040), giro=(2, 14, 0), torso=(5, 4, 0), cabeza=(-4, 0, 0), manoD=D_((.120, 1.900, .500), (-.95, .22, .20), (-.05, -.85, .5), .12, 'C', (1.0, -.25, -.10)), parpadoD=-.04, parpadoI=-.04, pupila=.0, cenoD=2, cenoI=2, cejaD=.04, cejaI=.04, sonrie=(.2, .2), grune=(0, 0), gola=.2, orejaD=(8, -6, 10), orejaI=(8, 10, -4), asoma=(.03, .0), **SOLTADAS_())
    return ('Ojo_del_halcon', 1.20, claves([(0, G0()), (.115, a), (.20, g), (.40, con(g, cabeza=(-3, -26, 0), cadera=(.040, -.060, .040))), (.62, con(g, cabeza=(-3, 28, 0), cadera=(-.040, -.055, .040))), (.78, con(g, cabeza=(0, 0, 0))), (.92, con(CARCAJ(), **SEGURO)), (1.06, GU()), (1.20, G0())], suma=cuerda_(.0, .92, 1.05, 1.20)), None, 60, ('G', 'G'), CL)
def SOLTADAS_(): return dict(dosm=(0, .15, 0, 0, 1), tensa=0, fle=(0, 1, 0))

# ------------------------------------------------------------------------------ lluvia
def _flecha_multiple():
    """El arco acostado, cinco flechas entre los dedos, y las suelta en abanico girando la cintura."""
    q = dict(Q=(.070, 1.130, .860), alto=(.99, .08, .08)); g = TIRO(.38, **q, giro=(5, 44, 0), torso=(7, 16, 0), cabeza=(2, 0, -3), cadera=(-.010, -.150, .010), **CAZA); s = SUELTA(TIRO(0, Q=(.050, 1.120, .820), alto=(.99, .08, .14), giro=(5, 38, 0), torso=(7, 8, 0), cabeza=(0, 0, -3), cadera=(0, -.140, .020)), manoD=D_((.560, 1.220, .060), (.72, .25, -.55), (0, .6, .8), .0), sonrie=(.6, .4), parpadoD=.4, parpadoI=.4)
    return flecha('Flecha_multiple', .84, RAP(g, s, tq=.46, tn=.66, tens=.40, extra=[(.36, con(s, cadera=(0, -.12, .01)))]), tq=.46, tn=.66)
def _salto_atras():
    """Salta para atrás encogido, suelta en el aire y cae sin hacer ruido."""
    ai = dict(pieD=pie(.060, .170, .130, 0, 14, 30, 0, .8), pieI=pie(-.060, .090, .170, 0, -10, 24, 0, .8)); a = GU(cadera=(0, -.185, .010), giro=(15, 24, 0), torso=(13, 6, 0), cabeza=(-6, 0, 0), **CAZA); g = TIRO(.42, Q=(.110, 1.170, .800), raiz=(0, .21, 0), cadera=(0, .0, -.050), giro=(-14, 46, 0), torso=(-8, 20, 0), cabeza=(6, 0, -4), **{**ai, **CAZA}); s = SUELTA(TIRO(0, Q=(.110, 1.190, .820), alto=(.66, .74, .12), raiz=(0, .42, 0), cadera=(0, .0, -.050), giro=(-18, 46, 0), torso=(-8, 22, 0), cabeza=(9, 0, -4), **ai), viento=-2.0)
    c = GU(raiz=(0, 0, 0), cadera=(0, -.265, -.040), giro=(17, 26, 0), torso=(15, 8, 0), cabeza=(-9, 4, 0), pieD=pie(.120, 0, -.200, 10, 50), pieI=pie(-.070, 0, .210, 0, -8), manoD=D_((.560, .740, .180), (.3, -.5, .8), (0, -1, 0), .1), orejaD=(8, 14, 0), **{**SEGURO, 'sonrie': (.7, .4)}, **SOLTADAS_())
    return ('Salto_atras', 1.10, claves([(0, G0()), (.065, a), (.185, g), (.20, con(g, tensa=.43, raiz=(0, .26, 0))), (.30, s), (.42, con(s, raiz=(0, .27, 0), giro=(-6, 40, 0), viento=-1.0)), (.52, c), (.66, c), (.84, CARCAJ(cadera=(0, -.12, 0))), (.98, GU()), (1.10, G0())], suma=cuerda_(.20, .84, .97, 1.10)), lambda t, W, pos: junta(polvo(t, .06, V(0, .04, .10), 3, .6, .34, base=0, abre=.45), polvo(t, .51, V(0, .04, -.05), 4, .6, .36, base=3, abre=.5)), 60, ('G', 'G'), CL)
def _disparo_de_retirada():
    """Se deja caer sobre una rodilla, patinando, y tira al ras."""
    b = dict(cadera=(-.010, -.300, -.050), giro=(6, 46, 0), torso=(8, 18, 4), cabeza=(3, 0, -5), pieI=pie(-.040, 0, .390, 0, -6), pieD=pie(.110, 0, -.270, 58, 40)); g = TIRO(.44, Q=(.090, .980, .820), alto=(.93, .35, .12), **{**b, **CAZA}); s = SUELTA(TIRO(0, Q=(.090, .990, .840), alto=(.93, .35, .18), **b), manoD=D_((.560, 1.150, -.040), (.55, .30, -.78), (0, .4, .9), .04), viento=-1.6, parpadoD=.5, parpadoI=.5)
    return flecha('Disparo_de_retirada', .90, RAP(g, s, tq=.50, tn=.70, extra=[(.38, con(s, viento=-.2))], c=CARCAJ(cadera=(0, -.200, 0), pieI=pie(-.045, 0, .310, 0, -6), pieD=pie(.100, 0, -.230, 30, 44))), tq=.50, tn=.70, fx=lambda t, W, pos: polvo(t, .12, V(-.05, .04, .34), 5, .7, .46, base=0, abre=.55))
OLAS = (.20, .50, .80, 1.10, 1.40)
CIELO = dict(fr=(0, .82, .57), alto=(.62, -.35, .70))
def _tormenta_de_flechas():
    """Cinco al cielo, una detrás de otra, y ni una mirada al carcaj. A la quinta ya le faltan dedos."""
    K, T = [], 2.05
    def TI(t, i, **k): return TIRO(t, Q=(.020 + .05*(i - 2)*.3, 1.530, .690), fr=(.06*(i - 2), .80, .60), alto=(.60, -.36, .72), **{**dict(cadera=(.012*(i - 2), -.080, -.040), giro=(-4, 40 - 5*i, 0), torso=(-11, 18, 0), cabeza=(-24, 2 - 3*i, -5), parpadoD=.2, parpadoI=.05, cenoD=4, cenoI=4, grune=(0, 0), pieI=pie(-.020, 0, .270, 0, -4), pieD=pie(.090, 0, -.220, 0, 58)), **k})
    MA = lambda i, z=0.0: D_((.430, 1.480, .120 + z), (.30, .70, -.60), (0, .5, .85), .25); K.append((.09, TI(.20, 0)))
    for i, t in enumerate(OLAS):
        if i: K.append((t - .105, TI(.12, i)))
        K += [(t - .030, TI(.37, i)), (t, TI(.38, i)), (t + .060, con(TI(0, i), manoD=MA(i), dosm=(0, 0, 0, 0, 1), cabeza=(-22, 2 - 3*i, -4)))]
        if i < 4: K.append((t + .125, con(TI(0, i), manoD=palma('D', (.300, 1.640, -.120), (-.35, -.20, -.80), (-.55, .60, .10), .55, 'T', polo=(1.0, .80, .10), pulgar=.5), dosm=(0, 0, 0, 0, 1))))
    f = GU(cadera=(0, -.120, 0), torso=(4, 8, 0), cabeza=(-12, 0, 5), manoD=D_((.470, 1.230, .420), (.1, .8, .55), (-.2, .3, -.9), .05), boca=5, lengua=(.3, .2), respira=1.4, parpadoD=.45, parpadoI=.45, sonrie=(.6, .4), grune=(0, 0), **SOLTADAS_()); K += [(1.60, f), (1.72, f), (1.86, CARCAJ()), (1.97, GU())]
    def suma(p, t):
        i = max([j for j, q in enumerate(OLAS) if t >= q], default=-1)
        if i < 0: return
        u = t - OLAS[i]; sig = OLAS[i + 1] if i < 4 else None; w = suave((t - sig + .125)/.045) if sig else 0.0; ve = suave((t - sig + .19)/.04) if sig else (suave((t - 1.86)/.05) if t > 1.5 else 0.0)
        if sig is None and t > 1.86: w = suave((t - 1.90)/.07); p['tensa'][0] = mz(0, GUARDIA['t'], suave((t - 1.96)/.08))
        else: p['tensa'][0] = p['tensa'][0]*w if sig else 0.0; p['tensa'][0] += .024*math.sin(TAU*u*21)*math.exp(-u*14)*(1 - w)
        p['dosm'][0] = w; p['fle'][:] = (ve, w, 0)
    SALE['Tormenta_de_flechas'] = (OLAS, 'flecha'); return ('Tormenta_de_flechas', T, claves([(0, G0())] + K + [(T, G0())], suma=suma), None, 60, ('G', 'G'), CL)
def _lluvia_de_flechas():
    """Una sola, derecho para arriba. La mira subir, calcula... y se pone la capucha."""
    g = TIRO(.40, Q=(.0, 1.600, .640), **CIELO, cadera=(0, -.030, -.040), giro=(-5, 34, 0), torso=(-13, 16, 0), cabeza=(-28, 0, -4), pieI=pie(-.020, 0, .240, 0, -4), pieD=pie(.080, 0, -.200, 8, 54), **CAZA); s = SUELTA(TIRO(0, Q=(.0, 1.620, .640), **CIELO, cadera=(0, .0, -.040), giro=(-6, 34, 0), torso=(-14, 18, 0), cabeza=(-30, 0, -2)), manoD=D_((.500, 1.420, .060), (.4, .6, -.7), (0, .5, .85), .06), pupila=.4, parpadoD=.1, parpadoI=.1); m_ = con(GU(cadera=(0, -.070, 0), torso=(-6, 6, 0), cabeza=(-24, 0, 3), manoD=D_((.420, 1.250, .440), (0, .8, .6), (-.2, .2, -.9), .15), parpadoD=.05, parpadoI=.05, pupila=.6, sonrie=(.3, .3), grune=(0, 0)), **SOLTADAS_()); c = con(GU(cadera=(0, -.170, 0), giro=(5, 16, 0), torso=(11, 4, 0), cabeza=(9, 0, 5), manoD=D_((.200, 2.050, .300), (-.7, .6, -.25), (-.3, -.85, -.2), .5, 'C', (1.0, -.1, -.2)), parpadoD=.35, parpadoI=.35, sonrie=(.7, .5), grune=(0, 0), gorro=(8, 0), orejaD=(6, 30, 0), orejaI=(6, 40, -10)), **SOLTADAS_())
    return flecha('Lluvia_de_flechas', 1.40, [(.09, con(g, tensa=.24)), (.17, g), (.20, con(g, tensa=.42)), (.29, s), (.50, m_), (.64, m_), (.80, c), (.98, c), (1.14, CARCAJ()), (1.28, GU())], tq=1.13, tn=1.28)

# ------------------------------------------------------------------------------ naturaleza
def _flecha_de_enredadera():
    """Apunta a los pies: no le quiere hacer nada, quiere que se quede quieto."""
    g = TIRO(.44, Q=(.100, 1.060, .790), fr=(0, -.24, .97), alto=(.72, .66, .20), cadera=(-.010, -.190, .010), giro=(9, 46, 0), torso=(10, 18, 0), cabeza=(9, 0, -5), **CAZA); s = SUELTA(TIRO(0, Q=(.100, 1.070, .810), fr=(0, -.24, .97), alto=(.68, .70, .26), cadera=(-.010, -.180, .010), giro=(9, 46, 0), torso=(9, 20, 0), cabeza=(7, 0, -5)), **SEGURO); n = con(GU(cabeza=(4, 0, 0), torso=(5, 10, 0), manoD=D_((.300, 1.330, .600), (-.1, .9, .4), (-.1, -.2, .95), .1), **SEGURO), **SOLTADAS_())
    return flecha('Flecha_de_enredadera', .98, RAP(g, s, tq=.64, tn=.82, extra=[(.42, n), (.54, n)]), tq=.64, tn=.82)
def _trampa_de_espinas():
    """Entierra la semilla, le da dos palmaditas y se lleva la garra a los labios: ni una palabra."""
    b = dict(pieI=pie(-.040, 0, .230, 0, -6), pieD=pie(.080, 0, -.250, 60, 24)); g = con(GU(cadera=(.010, -.360, .060), giro=(17, -8, 0), torso=(33, -14, 0), cabeza=(6, 6, 0), manoD=D_((.120, .330, .800), (-.05, -.70, .70), (0, -1, -.2), .35, 'R', (1.0, .3, -.4)), **{**b, **CAZA}), **SOLTADAS_()); p1 = con(g, manoD=D_((.120, .420, .790), (-.05, -.20, .97), (0, -1, 0), .05, 'R', (1.0, .3, -.4)), sonrie=(.5, .5)); p2 = con(p1, manoD=D_((.120, .330, .800), (-.05, -.20, .97), (0, -1, 0), .05, 'R', (1.0, .3, -.4))); sh = con(GU(cadera=(0, -.230, .0), giro=(8, 0, 0), torso=(10, 0, 0), cabeza=(4, 14, 5), manoD=D_((.060, 1.640, .620), (-.12, .97, .20), (-.9, 0, -.3), .60, 'C', (1.0, -.8, -.1), .1), parpadoD=.35, parpadoI=1.0, sonrie=(.7, .7), grune=(0, 0), **b), **SOLTADAS_())
    return ('Trampa_de_espinas', 1.30, claves([(0, G0()), (.10, con(g, cadera=(.005, -.22, .02), torso=(20, -8, 0), manoD=D_((.240, .820, .620), (-.1, -.6, .8), (0, -1, -.2), .8))), (.20, g), (.32, p1), (.40, p2), (.48, p1), (.56, p2), (.74, sh), (.92, sh), (1.08, CARCAJ(cadera=(0, -.12, 0))), (1.19, GU()), (1.30, G0())], suma=cuerda_(.0, 1.08, 1.19, 1.30)), lambda t, W, pos: polvo(t, .20, V(.12, .05, .84), 3, .5, .36, base=0, abre=.3), 60, ('G', 'G'), CL)
def _flecha_de_savia():
    """Esta no es para pegar: la suelta por arriba, suavecito, y la despide como a un pájaro."""
    g = TIRO(.38, Q=(.100, 1.330, .770), fr=(0, .30, .95), alto=(.68, .72, -.14), cadera=(0, -.070, 0), giro=(0, 46, 0), torso=(-4, 20, 0), cabeza=(-9, 0, -7), **{**TIERNO, 'pupila': .6}); s = SUELTA(TIRO(0, Q=(.100, 1.340, .790), fr=(0, .30, .95), alto=(.66, .74, -.10), cadera=(0, -.060, .010), giro=(0, 46, 0), torso=(-5, 22, 0), cabeza=(-11, 0, -7)), manoD=D_((.420, 1.560, .160), (.35, .85, .10), (.1, .1, .98), .0, polo=(1.0, .1, -.6)), **{**CONTENTO, 'feliz': 1.0}); f = con(GU(cadera=(0, -.065, 0), torso=(-1, 6, 0), cabeza=(-9, 4, -7), manoD=D_((.500, 1.500, .430), (.15, .92, .30), (0, .0, 1), .02), **CONTENTO), **SOLTADAS_())
    return flecha('Flecha_de_savia', 1.10, RAP(g, s, tq=.76, tn=.94, extra=[(.42, f), (.64, con(f, manoD=D_((.520, 1.480, .430), (.35, .88, .25), (0, .0, 1), .10)))], tens=.39), tq=.76, tn=.94)
def _enjambre():
    """Destapa el frasco, los suelta... y le quedó uno caminando por el guante. ¡Puaj, puaj, puaj!"""
    a = con(GU(cadera=(0, -.130, -.010), giro=(5, 6, 0), torso=(8, 16, 0), cabeza=(9, 6, 0), manoD=D_((.360, 1.000, .300), (0, -.4, .9), (-.7, .1, .3), .6, 'T'), sonrie=(-.4, -.4), parpadoD=.4, parpadoI=.4, grune=(0, 0)), **SOLTADAS_()); g = con(GU(cadera=(.010, -.120, .040), giro=(5, 0, 0), torso=(7, -12, 0), cabeza=(-2, 8, 5), manoD=D_((.200, 1.260, .900), (0, .25, .97), (0, .9, .3), .0), parpadoD=1.0, parpadoI=.55, sonrie=(-.6, -.6), grune=(.3, .3), nariz=-4), **SOLTADAS_())
    y = con(GU(cadera=(0, -.050, -.040), torso=(-6, 8, 4), cabeza=(-5, -16, 8), manoD=D_((.660, 1.420, .420), (.3, .8, .5), (.2, -.3, .9), .0), gola=.8, eriza=1.0, boca=9, sonrie=(-.9, -.9), grune=(.7, .7), parpadoD=.30, parpadoI=.35, cenoD=-60, cenoI=-60, orejaD=(-10, 20, 0), orejaI=(-8, 34, -10), pieI=pie(-.050, .060, .160, 0, -6, 12)), **SOLTADAS_())
    def su(p, t): k = tramo(t, .46, .92, .05, .07); w = math.sin(TAU*(t - .46)*9); q = p['manoD']; R_ = eje_giro(V(0, .3, 1), math.radians(24*w*k)); q[3:6], q[6:9] = R_ @ q[3:6], R_ @ q[6:9]; mas(p, manoD=mm(.035*w*k, .020*k*math.cos(TAU*(t - .46)*9), 0), torso=(0, 2.5*k*w, 0), cabeza=(0, 3*k*w, 0), cadera=(.008*k*w, 0, 0))
    return ('Enjambre', 1.34, claves([(0, G0()), (.11, a), (.20, g), (.34, g), (.46, y), (.90, y), (1.10, CARCAJ()), (1.22, GU()), (1.34, G0())], suma=junto(su, cuerda_(.0, 1.10, 1.22, 1.34))), None, 60, ('G', 'G'), CL)
def _halcon_companero():
    """El guante de abajo hacia el cielo, y el halcón sale de ahí. Le silba, y lo mira irse con orgullo de papá."""
    G_ = lambda c, a_, d, w='R': PU_D(c, a_, d, w, (1.0, -.6, -.3)); a = con(GU(cadera=(.010, -.215, -.010), giro=(9, 8, 0), torso=(15, 10, -3), cabeza=(-4, 14, 0), manoD=G_((.500, .960, .500), (-.1, .95, .2), (-.4, .1, .9)), **CAZA), **SOLTADAS_()); g = con(GU(cadera=(.010, .020, .030), giro=(-3, -10, 0), torso=(-11, -12, -4), cabeza=(-22, 8, 0), manoD=G_((.420, 1.960, .520), (-.1, .80, .55), (-.4, -.5, .75)), boca=8, sonrie=(.8, .8), parpadoD=.1, parpadoI=.1, grune=(0, 0), pieD=pie(.080, 0, -.140, 30, 40), pieI=pie(-.050, 0, .200, 16, -6)), **SOLTADAS_())
    si = con(g, cadera=(0, -.040, .010), torso=(-8, -4, -3), cabeza=(-21, 4, 3), bocao=1.0, sonrie=(0, 0), boca=0, parpadoD=.5, parpadoI=.5, manoD=D_((.520, 1.640, .400), (.10, .92, .30), (0, .1, 1), .1)); f = con(GU(cadera=(0, -.055, 0), torso=(-3, 6, 0), cabeza=(-17, 0, 5), manoD=D_((.300, 1.180, .480), (-.4, .8, .4), (-.2, 0, -1), .5), **{**CONTENTO, 'pupila': .5}), **SOLTADAS_())
    return ('Halcon_companero', 1.50, claves([(0, G0()), (.115, a), (.20, g), (.30, con(g, manoD=G_((.450, 1.990, .480), (-.1, .85, .45), (-.4, -.4, .8)))), (.46, si), (.66, si), (.84, f), (1.08, f), (1.26, CARCAJ()), (1.39, GU()), (1.50, G0())], suma=cuerda_(.0, 1.26, 1.39, 1.50)), None, 60, ('G', 'G'), CL)
def clips():
    return [f() for f in (_disparo_cargado, _flecha_perforante, _tiro_rapido, _flecha_explosiva, _ojo_del_halcon, _flecha_multiple, _salto_atras, _disparo_de_retirada, _tormenta_de_flechas, _lluvia_de_flechas, _flecha_de_enredadera, _trampa_de_espinas, _flecha_de_savia, _enjambre, _halcon_companero)] + [('Cargado_loop', T_CGD, p_cargado, None, 30, '-', CL)]
