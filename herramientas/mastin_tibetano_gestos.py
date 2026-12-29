"""El Mastín tibetano jugable, cuando no pelea: las emociones y lo que hace si lo dejan solo.

En público es una montaña: cara de piedra. La cola lo delata siempre. Cuando cree que nadie lo ve, roe su hueso, juega a esconderse detrás de su puerta y de noche duerme
abrazado al farol. Como quieto ya tiene la puerta plantada y la maza parada, para todo esto le basta con soltarlas.
"""
from mastin_tibetano_clips import *
import mastin_tibetano_clips as C
from mastin_tibetano_pelea import copos, nevada

def corazones(t, t0, c, n=3, dura=1.0, e=1.0): return {f'Corazon{i}': (np.asarray(c, float) + V(.18*(i - 1) + .05*math.sin(6*u + i), .08 + .50*u, .05*i), ry(.6*math.sin(4*u + i)), e*nace(u, .15, .3)*(1.3 - .2*i)) for i in range(n) for u in ((t - t0 - .15*i)/dura,) if 0 < u < 1}
def menea(p, t, k=1.0, hz=3.2, am=30, cuerpo=4.0):
    """La cola a todo lo que da: primero ella, y si está muy contento, le mueve hasta las caderas."""
    w = math.sin(TAU*t*hz); p['cola'][1] += am*k*w; p['giro'][1] += cuerpo*k*math.sin(TAU*t*hz + .6); p['cadera'][0] += .006*cuerpo*k*w; p['torso'][1] -= .8*cuerpo*k*math.sin(TAU*t*hz + .6)
RELAJA_D, RELAJA_I = SUELTA_D, SUELTA
def LI(**k): return con(P0(), **{**dict(manoD=RELAJA_D, manoI=RELAJA_I), **k})                                          # las dos manos libres; la puerta y la maza, plantadas

# ------------------------------------------------------------------------------ emociones
T_SAL_ = 1.90
def _saludo():
    """Levanta la manaza, se le ven las almohadillas, y la saluda despacio. La cola, nada despacio."""
    s = con(P0(), cadera=(-.010, -.020, 0), torso=(-4, -4, -6), cabeza=(-6, 0, -8), manoD=palma('D', (.860, 1.700, .300), (.10, 1, .05), (0, 0, 1), .04, 'T', polo=(1.0, -.6, -.3)), sonrie=(.9, .9), boca=13, lengua=(.35, .2), parpB=(.5, .5), cejaD=.08, cejaI=.08, cenoD=0, cenoI=0, orejaD=(0, -10, 0), orejaI=(0, -10, 0)); g = con(s, feliz=1.0, cabeza=(-8, 0, -13), boca=19, lengua=(.6, .5), sonrie=(1, 1))
    def suma(p, t): k = tramo(t, .28, 1.52, .10, .14); w = math.sin(TAU*(t - .28)*2.2)*k; q = p['manoD']; R = rz(-math.radians(22*w)); q[3:6], q[6:9] = R @ q[3:6], R @ q[6:9]; q[0] += .085*w; menea(p, t, k, 3.0, 26, 3)
    return claves([(0, P0()), (.27, s), (.72, s), (.84, g), (1.20, g), (1.32, s), (1.52, s), (T_SAL_, P0())], suma=suma)
T_RIS = 2.40
def _risa():
    """Una risa de caverna: la cabeza atrás, la panza que le salta y la mano que le pega a la puerta."""
    a = con(P0(), cadera=(.02, -.060, 0), giro=(0, 0, 0), torso=(-11, 0, -2), cabeza=(-20, 0, 3), boca=32, sonrie=(1, 1), feliz=1.0, cejaD=.10, cejaI=.10, cenoD=0, cenoI=0, manoI=palma('I', (-.160, .960, .520), (.95, .10, .15), (0, 0, -1), .15, 'T'), orejaD=(8, -8, 0), orejaI=(8, -8, 0), lengua=(.15, 0)); b = con(a, torso=(17, 0, 2), cabeza=(9, 0, -4), cadera=(.02, -.120, 0), boca=26); c = con(P0(), torso=(2, 0, -3), cabeza=(4, -6, -6), feliz=1.0, sonrie=(1, 1), boca=8, manoI=palma('I', (-.270, 1.600, .720), (.45, .85, -.2), (.3, 0, -1), .5, 'C', polo=(1.0, -.6, -.2)))
    def suma(p, t):
        k = tramo(t, .22, 1.78, .10, .20); w = math.sin(TAU*t*4.6); mas(p, boca=10*k*w, cadera=(0, .022*k*w, 0), torso=(3.0*k*math.sin(TAU*t*4.6 - .7), 0, 0), cabeza=(3.2*k*math.sin(TAU*t*4.6 - 1.1), 0, 0), respira=1.6*k*w, gola=.06*k*max(0, w)); menea(p, t, .7*k, 2.3, 18, 0)
        for c_ in (.62, .84, 1.06): p['manoD'][1] += .15*campana(t, c_ - .09, .10); p['toca'][0] += 14*campana(t, c_ + .03, .07)
    return claves([(0, P0()), (.24, a), (.80, a), (1.10, b), (1.50, a), (1.78, a), (2.00, c), (2.16, con(c, cabeza=(4, -6, -8))), (T_RIS, P0())], suma=suma)
def fx_risa(t, W, pos): return {f'Gota{i}': (en_cab(W, pos, sg*.30, .10, .36) + V(sg*.46*u, .30*u - 1.05*u*u, .10*u), rz(-sg*(.9 - 1.9*u)), .95*nace(u, .12, .3)) for i, (t0, sg) in enumerate(((.55, 1), (.95, -1), (1.40, 1))) for u in ((t - t0)/.55,) if 0 < u < 1}
T_ENO = 2.30
def _enojo():
    """Se le para la melena, muestra los dientes y golpea el suelo con la maza: tum… tum. Después, un ladrido que mueve la puerta."""
    b0 = dict(cenoD=17, cenoI=17, parpadoD=.30, parpadoI=.30, parpB=(.4, .4), grune=(1, 1), sonrie=(-.3, -.3), orejaD=(14, 4, -4), orejaI=(14, 4, -4)); M = lambda y: (1, MAZ[1], MAZ[2] + y, *MAZ[3:]); B = lambda y: EN_BASTON(.805 + y)
    a = con(P0(), cadera=(.02, -.080, 0), giro=(4, 0, 0), torso=(10, 0, 0), cabeza=(8, 0, 0), boca=5, gola=.50, manoI=B(0), **b0); u = con(a, cadera=(.02, -.040, 0), torso=(3, 0, 5), manoI=B(.300), espL=M(.300), boca=9); d = con(a, cadera=(.02, -.135, 0), torso=(16, 0, -2), cabeza=(11, 0, 0), manoI=B(-.004), espL=M(-.004), gola=.75, boca=12); r = con(a, torso=(-3, 0, 0), cabeza=(-9, 0, 0), boca=36, gola=.95, asoma=(.050, .010), manoI=B(0), orejaD=(10, -36, 6), orejaI=(10, -36, 6), lengua=(.2, 0))
    def suma(p, t):
        q = tramo(t, 1.20, 1.86, .05, .1); mas(p, cabeza=(1.6*q*math.sin(TAU*t*15), 0, 1.4*q*math.sin(TAU*t*12)), boca=3*q*math.sin(TAU*t*17)); k = tramo(t, .1, 1.1, .1, .1); mas(p, cabeza=(0, 1.2*k*math.sin(TAU*t*13), 0), cola=(6*k, 0, 0))
        for c_ in (.52, .96): p['toca'][0] += 22*campana(t, c_ + .03, .07)
        for c_ in (1.30, 1.62): mas(p, boca=9*campana(t, c_, .10), torso=(-6*campana(t, c_, .10), 0, 0), cabeza=(-5*campana(t, c_, .10), 0, 0))
    return claves([(0, P0()), (.20, a), (.38, u), (.50, d), (.66, a), (.82, u), (.94, d), (1.12, a), (1.26, r), (1.80, r), (T_ENO, P0())], suma=suma)
def fx_enojo(t, W, pos):
    d = junta(polvo(t, .495, V(-.82, .05, .34), 4, .75, .40, base=0, abre=.5), polvo(t, .935, V(-.82, .05, .34), 4, .75, .40, base=4, abre=.5)); u = (t - .28)/1.70
    if 0 < u < 1: d['Vena'] = (en_cab(W, pos, .40, .52, .10), ry(.25), nace(u, .10, .10)*(1.8 + .3*math.sin(TAU*t*3.2)))
    return d
T_TRI = 3.60
def _tristeza():
    """Las orejas, la cola y las cejas se le vienen abajo. Se apoya en su puerta y le nieva encima, solo a él."""
    a = con(P0(), cadera=(.050, -.130, -.010), giro=(6, 6, 3), torso=(16, 8, 6), cabeza=(17, 10, 9), parpadoD=.36, parpadoI=.36, cenoD=-20, cenoI=-20, cejaD=.09, cejaI=.09, pupila=.86, sonrie=(-1, -1), orejaD=(14, 6, 0), orejaI=(14, 6, 0), manoI=mano((-.620, .800, .160), (.2, .1, .97), (-.05, -.98, .1), .3, 'T', polo=(1.0, -.2, -.7)), manoD=mano(tuple(en_puerta(PTA, -.150, .800, -.140)), (-.92, .10, .08), (.06, -.40, .92), .45, 'R', polo=(.9, .1, -.7)), colaF=(0, 1, 0, 0), gola=-.10); b = con(a, cabeza=(4, 4, 10), torso=(11, 6, 6), parpadoD=.18, parpadoI=.18); c = con(a, cabeza=(23, 14, 6), torso=(20, 8, 6), parpadoD=.88, parpadoI=.88)
    def suma(p, t): q = tramo(t, .75, 2.75, .2, .2); mas(p, boca=2.4*q*max(0, math.sin(TAU*t*6.0)), nariz=-4*q*campana(t, 2.05, .10)); h = tramo(t, 1.95, 2.18, .05, .08); mas(p, torso=(-5*h, 0, 0), respira=1.8*h); p['cola'][1] += 9*campana(t, 1.6, .25)
    return claves([(0, P0()), (.45, a), (1.05, a), (1.42, b), (2.12, b), (2.48, c), (2.98, c), (T_TRI, P0())], suma=suma)
def fx_tristeza(t, W, pos):
    d = {}; k = tramo(t, .35, 3.05, .30, .25); c = en_cab(W, pos, 0, 0, -.05)*V(1, 0, 1) + V(0, 3.02 + .03*math.sin(TAU*t*.7), 0)
    if k > .01:
        d['Nube'] = (c, I3, 2.0*k)
        for i in range(8): u = (t*.62 + .37*i) % 1.0; d[f'Copo{i}'] = (c + V(-.32 + .092*i + .06*math.sin(TAU*u*1.3 + i), -.14 - 1.55*u, .20*math.sin(i*2.4)), ry(2*u + i) @ rz(3*u), 1.35*k*nace(u, .12, .18))
    for i, (t0, sg) in enumerate(((1.10, 1), (1.85, -1), (2.40, 1))):
        u = (t - t0)/.95
        if 0 < u < 1: d[f'Gota{i}'] = (en_cab(W, pos, sg*.20, -.050 - .16*min(1, u*1.7), .355 + .03*min(1, u*1.7)) - V(0, 1.7*max(0, u - .58)**2*3, 0), I3, .75*nace(u, .25, .12))
    return d
T_SOR = 1.70
def _sorpresa():
    """¡! Salta, se le van las orejas para arriba y se esconde detrás de su puerta. Asoma un ojo. Hace como que no pasó nada."""
    a = con(P0(), raiz=(0, .150, -.040), cadera=(.02, .030, 0), giro=(-6, 0, 0), torso=(-9, 0, 0), cabeza=(-5, 0, 0), boca=24, parpadoD=-.14, parpadoI=-.14, cenoD=-14, cenoI=-14, cejaD=.14, cejaI=.14, sonrie=(-.3, -.3), pupila=.30, gola=.95, colaF=(1, 0, 0, 0), pieD=pie(.120, .100, .060, 0, 26, 24), pieI=pie(-.130, .070, -.020, 0, -26, 30), manoD=palma('D', (.880, 1.560, .200), (.45, .75, .35), (-.2, 0, 1), -.02, 'T'), manoI=palma('I', (-.880, 1.520, .260), (-.45, .75, .35), (.2, 0, 1), -.02, 'T'), orejaD=(4, -52, 10), orejaI=(4, -52, 10)); b = con(a, raiz=(0, 0, 0), cadera=(.02, -.150, -.030), torso=(2, 0, 0), pieD=pie(.120, 0, .060, 0, 26), pieI=pie(-.130, 0, -.060, 0, -26), orejaD=(18, 0, 0), orejaI=(18, 0, 0))
    e = con(P0(), cadera=(.210, -.430, -.160), giro=(8, 6, 0), torso=(16, 6, 4), cabeza=(4, -10, 10), parpadoD=-.10, parpadoI=-.10, cenoD=-12, cenoI=-12, cejaD=.10, cejaI=.10, pupila=.36, gola=.45, manoD=palma('D', tuple(en_puerta(PTA, -.10, .56, -.17)), (-.3, .9, .1), (0, 0, 1), .15, 'R', polo=(1.0, -.2, -.6)), manoI=palma('I', tuple(en_puerta(PTA, -.42, .30, -.13)), (.1, .95, .1), (0, 0, 1), .25, 'R', polo=(1.0, -.5, -.2)), pieD=pie(.120, 0, -.020, 0, 26), pieI=pie(-.020, 0, -.060, 0, -26), orejaD=(4, 0, 0), orejaI=(4, 0, 0), colaF=(0, .7, 0, 0)); f = con(P0(), torso=(-3, 0, 0), cabeza=(-9, -14, 0), parpadoD=.70, parpadoI=.70, sonrie=(-.1, -.1), gola=.12)
    def suma(p, t): k = tramo(t, .22, 1.10, .05, .15); mas(p, cabeza=(0, 1.2*k*math.sin(TAU*t*17), 0), torso=(0, 1.0*k*math.sin(TAU*t*17 + 1), 0))
    return claves([(0, P0()), (.10, a), (.18, con(a, raiz=(0, .160, -.040))), (.29, b), (.40, b), (.62, e), (1.04, e), (1.26, f), (1.42, f), (T_SOR, P0())], suma=suma)
def fx_sorpresa(t, W, pos): u = (t - .07)/.95; return {'Admira': (en_cab(W, pos, 0, .98 + .10*math.sin(math.pi*min(1, u*3)), .05), rz(-.10), nace(u, .10, .2)*(1.75 + .55*campana(u, .10, .10)))} if 0 < u < 1 else {}
T_CAR = 3.40
def _carino():
    """Abre los brazos, junta todo el aire en un abrazo de oso y lo aprieta. La cola le mueve el cuerpo entero."""
    ab = LI(cadera=(.02, -.040, 0), torso=(-6, 0, 0), cabeza=(-6, 0, -5), sonrie=(1, 1), boca=18, lengua=(.5, .4), cenoD=-6, cenoI=-6, cejaD=.08, cejaI=.08, pupila=.95, parpB=(.4, .4), manoD=palma('D', (.980, 1.240, .420), (.70, .25, .65), (-.6, .1, .7), .08, 'T'), manoI=palma('I', (-.980, 1.240, .420), (-.70, .25, .65), (.6, .1, .7), .08, 'T'), orejaD=(0, -14, 0), orejaI=(0, -14, 0)); a = LI(cadera=(.02, -.070, 0), giro=(3, 0, 0), torso=(5, 0, 0), cabeza=(2, 0, 9), feliz=1.0, sonrie=(1, 1), rubor=1.0, boca=6, manoD=palma('D', (-.080, 1.150, .580), (-.95, .20, .10), (0, 0, -1), .20, 'T', polo=(1.0, -.4, .1)), manoI=palma('I', (.080, 1.010, .600), (.95, .20, .10), (0, 0, -1), .20, 'T', polo=(1.0, -.4, .1)), orejaD=(8, 0, 0), orejaI=(8, 0, 0))
    def suma(p, t): k = tramo(t, .25, 3.10, .20, .25); q = tramo(t, .95, 2.70, .15, .2); a_ = TAU*(t - .9)*.85; mas(p, torso=(0, 0, 6*q*math.sin(a_)), cadera=(.030*q*math.sin(a_), 0, 0), cabeza=(0, 0, 7*q*math.sin(a_ - .4)), respira=.8*q); menea(p, t, k, 3.4, 34, 5)
    return claves([(0, P0()), (.45, ab), (.70, ab), (.95, a), (2.55, a), (2.85, con(ab, manoD=palma('D', (.780, 1.180, .420), (.50, .45, .65), (-.6, .1, .7), .1, 'T'), manoI=palma('I', (-.780, 1.180, .420), (-.50, .45, .65), (.6, .1, .7), .1, 'T'))), (T_CAR, P0())], suma=suma)
def fx_carino(t, W, pos): c = en_cab(W, pos, 0, .52, .20); return junta({}, *[corazones(t, t0, c + V(dx, 0, 0), 3, 1.0, 1.15) for t0, dx in ((1.00, .10), (2.05, -.10))])
T_ORG = 2.90
def _orgullo():
    """La cumbre: apoya la pata en la cabeza de la maza, saca el pecho y mira lejos, con todo el viento de la montaña encima."""
    a = con(P0(), cadera=(-.060, .000, .040), giro=(-3, -6, -2), torso=(-12, -4, -3), cabeza=(-9, -20, 0), pieD=pie(.060, 0, -.020, 0, 20), pieI=pie(-.430, .345, .215, 0, -14, 0), manoI=mano((-.545, .945, .130), (-.10, .55, -.80), (.80, -.42, .40), .92, 'T', polo=(1.0, .05, -.55)), sonrie=(.75, .75), parpadoD=.40, parpadoI=.40, cenoD=5, cenoI=5, gola=.12, colaF=(.8, 0, 0, 0)); b = con(a, cabeza=(-11, 12, -3), sonrie=(1, 1), parpadoD=.34, parpadoI=.34, grune=(.45, 0))
    def suma(p, t): k = tramo(t, .35, 2.45, .35, .30); p['viento'][0] += 1.5*k*(1 + .35*math.sin(TAU*t*1.1)); mas(p, respira=1.7*k, gola=.05*k*math.sin(TAU*t*1.7), cola=(0, 9*k*math.sin(TAU*t*.7), 0))
    m1 = con(P0(), cadera=(.070, -.030, 0), pieI=pie(-.300, .400, .100, 0, -20, 10), torso=(-4, 0, -4)); return claves([(0, P0()), (.24, m1), (.46, a), (1.25, a), (1.55, b), (2.30, b), (2.58, m1), (T_ORG, P0())], suma=suma)
def fx_orgullo(t, W, pos): u = (t - 1.62)/.62; return junta({'Destello0': (en_cab(W, pos, .090, -.270, .520), rz(1.6*u), 1.9*nace(u, .30, .55))} if 0 < u < 1 else {}, {f'Copo{i}': (V(-1.3 + 2.6*q, 1.2 + .5*math.sin(3.1*i) + .12*math.sin(TAU*q), .3*math.cos(2.3*i)), ry(4*q + i) @ rz(5*q), 1.2*nace(q, .15, .2)*tramo(t, .4, 2.6, .3, .3)) for i in range(8) for q in ((t*.55 + .37*i) % 1.0,)})
T_BAI = 2.00
def p_baile(t):
    """Cuatro tiempos, de pata a pata, con las caderas y las orejas al compás. Se le olvidó que era una montaña."""
    T = T_BAI; f = t/T*4; b = abs(math.sin(math.pi*f)); w = math.sin(TAU*t/T); k = .5 + .5*math.sin(TAU*t/T + .3); k = suave(suave(k)); A = lambda l, u: palma(l, mz(V((1 if l == 'D' else -1)*.500, 1.020, .520), V((1 if l == 'D' else -1)*.900, 1.720, .220), u), mz(V((1 if l == 'D' else -1)*-.30, .50, .80), V((1 if l == 'D' else -1)*.35, .92, .10), u), (0, -.1, 1), .30 - .25*u, 'T', polo=(1.0, -.6, -.3))
    p = LI(cadera=(.020 + .070*w, -.125 + .070*b, 0), giro=(2, 13*w, 8*w), torso=(-2, -17*w, -12*w), cabeza=(-6 + 8*(1 - b), 9*w, -9*w), feliz=float(.25 < t/T < .75), parpadoD=.10, parpadoI=.10, cenoD=0, cenoI=0, sonrie=(1, 1), boca=12 + 10*b, lengua=(.5, .4), manoD=A('D', k), manoI=A('I', 1 - k), pieD=pie(.110, 0, .050, 26*max(0, -w), 26), pieI=pie(-.120, 0, -.010, 26*max(0, w), -26), colaF=(.5, 0, 0, 0), orejaD=(6 - 10*b, -14*b, 0), orejaI=(6 - 10*b, -14*b, 0), gola=.06*b); menea(p, t, 1.0, 3.0, 30, 0); return p
def fx_baile(t, W, pos):
    d = {}
    for i in range(3): u = (t/T_BAI + i/3) % 1.0; sg = 1 if i % 2 else -1; d[f'Nota{i}'] = (en_cab(W, pos, 0, 0, 0)*V(1, 0, 1) + V(sg*(.70 + .14*u) + .05*math.sin(TAU*u*1.5), 2.05 + .62*u, .05), rz(-.32*math.sin(TAU*u*1.5)), 1.6*nace(u, .16, .30))
    return d

# ------------------------------------------------------------------------------ cuando cree que nadie lo ve
T_SAC = 3.20
def _sacude():
    """Se mira el hombro: nieve. Se sacude como todo perro, del hocico a la cola, y queda despeinado y conforme."""
    mira = con(P0(), cabeza=(8, 26, 6), torso=(2, 6, 0), parpadoD=.30, parpadoI=.30, cejaD=.06); a = LI(cadera=(.02, -.170, 0), giro=(10, 0, 0), torso=(15, 0, 0), cabeza=(8, 0, 0), pieD=pie(.130, 0, .080, 0, 24), pieI=pie(-.150, 0, -.040, 0, -28), manoD=mano((.780, .800, .240), (-.24, .10, .96), (.20, -.94, .24), .30, 'T', polo=(1.0, -.1, -.7)), manoI=mano((-.780, .800, .240), (.24, .10, .96), (-.20, -.94, .24), .30, 'T', polo=(1.0, -.1, -.7)), parpadoD=1, parpadoI=1, cenoD=0, cenoI=0, sonrie=(.4, .4)); f = LI(cadera=(.02, -.040, 0), torso=(-7, 0, 0), cabeza=(-9, 0, 4), gola=.55, sonrie=(.9, .9), boca=12, lengua=(.5, .4), parpadoD=.12, parpadoI=.12, orejaD=(0, -8, 0), orejaI=(0, -8, 0))
    def suma(p, t):
        k = tramo(t, .72, 2.02, .12, .30); w = lambda d: math.sin(TAU*(t - d)*5.2); mas(p, cabeza=(0, 30*k*w(0), 17*k*w(.02)), torso=(0, 14*k*w(.035), 7*k*w(.035)), giro=(0, 8*k*w(.07), 5*k*w(.07)), cola=(0, 32*k*w(.10), 20*k*w(.13)), gola=.35*k, orejaD=(0, -34*k*abs(w(.03)), 0), orejaI=(0, -34*k*abs(w(.03)), 0), boca=6*k*max(0, w(.05)), lengua=(.5*k*max(0, w(.05)), 0))
        for l, sg in (('D', 1), ('I', -1)): p['mano' + l][0] += sg*.06*k*abs(w(.05)); p['mano' + l][1] += .05*k*w(.06)*sg
    return claves([(0, P0()), (.30, mira), (.52, mira), (.72, a), (1.96, a), (2.28, f), (2.70, f), (T_SAC, P0())], suma=suma)
def fx_sacude(t, W, pos):
    d = {}
    for i in range(8):
        for q in range(4):
            t0 = .76 + .07*i + .30*q; u = (t - t0)/.62; g = TAU*(i*.381 + q*.27)
            if 0 < u < 1 and t0 < 1.95: d[f'Nevada{i}' if q % 2 else f'Copo{i}'] = (V(math.sin(g)*(.35 + .95*u), 1.30 + .45*math.sin(3*i) + .40*u - 1.1*u*u, math.cos(g)*(.30 + .80*u)), ry(g + 5*u) @ rz(6*u), 1.6*nace(u, .12, .4))
    k = tramo(t, .02, .74, .10, .10)
    if k > .01: d['Nevada7'] = (pos['HombreraD'] + V(.02, .28, 0), I3, 1.5*k)
    return d
T_HUE = 5.20
def _hueso():
    """Mira a un lado, mira al otro, saca el hueso de la bolsa y lo roe con toda la cara. De pronto se da cuenta de que lo miran: lo esconde atrás y silba. La cola no sabe disimular."""
    m1 = con(P0(), cabeza=(0, -24, 0), mirada=(-7, 0)); m2 = con(P0(), cabeza=(0, 24, 0), mirada=(7, 0), manoI=palma('I', (-.520, .860, .300), (.3, -.75, .4), (.9, 0, 0), .4, 'R')); toma = LI(torso=(6, -10, 4), cabeza=(14, -20, 0), manoI=palma('I', (-.400, .960, .420), (.4, -.4, .8), (.9, .1, 0), .7, 'R'))
    a = LI(cadera=(.02, -.080, 0), giro=(3, 0, 0), torso=(8, 0, 0), cabeza=(9, 0, 6), manoD=puño('D', (.170, 1.470, .860), (.30, .30, .90), (-.62, .62, -.30), 'C', polo=(1.0, -.6, .1)), manoI=puño('I', (-.170, 1.470, .860), (-.30, .30, .90), (.62, .62, -.30), 'C', polo=(1.0, -.6, .1)), parpadoD=.55, parpadoI=.55, sonrie=(1, 1), boca=14, cenoD=0, cenoI=0)
    z = LI(cadera=(.02, -.030, 0), torso=(-4, 0, 0), cabeza=(-2, -16, 0), parpadoD=-.12, parpadoI=-.12, cejaD=.12, cejaI=.12, pupila=.34, boca=2, orejaD=(0, -20, 0), orejaI=(0, -20, 0), manoD=palma('D', (.420, .900, -.420), (-.8, -.3, -.2), (0, 0, 1), .5, 'T', polo=(1.0, 0, -1.0)), manoI=palma('I', (-.420, .880, -.420), (.8, -.3, -.2), (0, 0, 1), .8, 'T', polo=(1.0, 0, -1.0))); si = con(z, cabeza=(-15, 18, 5), mirada=(0, 9), parpadoD=.18, parpadoI=.18, boca=5, orejaD=(0, 0, 0), orejaI=(0, 0, 0))
    def suma(p, t):
        k = tramo(t, 1.62, 3.40, .15, .10); w = math.sin(TAU*t*3.3); mas(p, boca=9*k*w, cabeza=(3*k*math.sin(TAU*t*3.3 - .6), 5*k*math.sin(TAU*t*.9), 9*k*math.sin(TAU*t*.55)), manoD=mm(0, .012*k*w, 0), manoI=mm(0, .012*k*w, 0), orejaD=(5*k*w, 0, 0), orejaI=(5*k*w, 0, 0)); menea(p, t, .55*k, 2.8, 24, 2); menea(p, t, tramo(t, 3.62, 4.9, .10, .2), 3.6, 30, 3)
    return claves([(0, P0()), (.34, m1), (.52, m1), (.80, m2), (.96, m2), (1.22, toma), (1.58, a), (3.42, a), (3.56, z), (3.92, z), (4.12, si), (4.78, si), (T_HUE, P0())], suma=suma)
def fx_hueso(t, W, pos):
    d = {}
    if 1.20 < t < 4.98:
        xi, xd = palma_c(W, pos, 'I'), palma_c(W, pos, 'D'); s = suave((t - 1.20)/.10)*(1 - suave((t - 4.86)/.10)); k = suave((t - 1.40)/.18)*(1 - suave((t - 3.44)/.10)); e = mz(uni(W['ManoI'] @ E_['e'].ma['I']['a']), uni(xd - xi + V(1e-3, 0, 0)), k); x = mz(xi, (xi + xd)/2 + V(0, .02, .02), k); d['HuesoG'] = (x, lleva(X_, uni(e)), 1.75*s); d['HuesoB'] = (pos['HuesoB'], W['HuesoB'], .002)
    u = (t - 3.52)/.42
    if 0 < u < 1: d['Admira'] = (en_cab(W, pos, 0, .98, .05), rz(-.10), 1.5*nace(u, .15, .2))
    for i in range(2):
        u = (t - 4.16 - .30*i)/.60
        if 0 < u < 1: d[f'Nota{i}'] = (en_cab(W, pos, .12, .02, .66) + V(.22*u, .46*u, .05), rz(-.30*math.sin(6*u)), 1.25*nace(u, .18, .35))
    return d
T_MIR = 5.40
M_PTA = plantada((-.140, .764, 1.080), (0, .02, 1), (.015, 1, -.02))
def _mirilla():
    """¿Quién es? Planta la puerta adelante, se agacha detrás y espía por la mirilla. Asoma los ojos por arriba, se esconde de nuevo. Cree que no se le ve nada."""
    P1_ = (1, .420, 1.000, .900, .12, .02, .99, -.02, 1, -.02); ag = lambda **k: con(P0(), **{**dict(cadera=(0, -.515, -.200), giro=(17, 0, 0), torso=(20, 0, 0), cabeza=(6, 0, 0), parpadoD=.03, parpadoI=.0, cejaD=.08, cejaI=.09, cenoD=-4, cenoI=-4, pupila=.52, orejaD=(0, 0, 10), orejaI=(0, 0, 10), pieD=pie(.120, 0, .040, 0, 26), pieI=pie(-.120, 0, .040, 0, -26), pta=M_PTA, manoD=mano(tuple(en_puerta(M_PTA, .565, .230, -.135)), (.05, .99, -.05), (.02, .05, 1), .42, 'R', polo=(1.0, -.4, -.3)), manoI=mano((-.700, .620, .260), (.3, .3, .9), (-.12, -.98, .15), .35, 'R', polo=(1.0, -.2, -.5))), **k})
    lev = con(P0(), cadera=(.02, -.060, .02), torso=(4, 4, 0), pta=P1_, manoD=mano((.780, 1.080, .640), (-.1, .9, .3), (-.3, -.1, .95), .8, 'R', polo=(1.0, -.2, -.5)), manoI=mano((-.120, 1.060, .660), (.1, .9, .3), (.3, -.1, .95), .8, 'R', polo=(1.0, -.4, -.4)), cabeza=(-4, 0, 0)); e = ag(); e1 = ag(cabeza=(6, -9, 0), mirada=(-10, 2)); e2 = ag(cabeza=(6, 9, 0), mirada=(10, 2)); so = ag(cadera=(.02, -.150, -.130), giro=(6, 0, 0), torso=(4, 0, 0), cabeza=(12, 0, 0), parpadoD=-.06, parpadoI=-.06, orejaD=(0, -14, 0), orejaI=(0, -14, 0)); sob = con(so, cabeza=(12, 16, 0), mirada=(8, 0)); soc = con(so, cabeza=(12, -16, 0), mirada=(-8, 0))
    def suma(p, t): menea(p, t, tramo(t, 1.2, 4.5, .3, .2)*.6, 3.2, 24, 2)
    return claves([(0, P0()), (.30, lev), (.62, con(lev, pta=(1, -.060, .980, 1.060, .02, .02, 1, 0, 1, -.02))), (.86, con(e, cadera=(0, -.200, -.120), torso=(10, 0, 0))), (1.12, e), (1.40, e1), (1.72, e1), (1.96, e2), (2.30, e2), (2.62, so), (2.78, sob), (3.08, sob), (3.26, soc), (3.56, soc), (3.74, e), (4.24, e), (4.50, con(P0(), cadera=(.02, -.100, 0), torso=(6, 0, 0), pta=(1, .020, .860, 1.040, .03, .02, 1, 0, 1, -.02), manoD=lev['manoD'], manoI=lev['manoI'])), (4.86, lev), (T_MIR, P0())], suma=suma)
def fx_mirilla(t, W, pos): return junta(polvo(t, .85, V(-.12, .05, 1.10), 4, .8, .4, base=0, abre=.5), polvo(t, 5.26, V(.88, .05, .36), 4, .7, .36, base=4, abre=.45))
T_RAS = 3.00
def _rasca():
    """Le pica justo ahí, detrás de la oreja. Cierra los ojos, y la pata de atrás le marca el ritmo sola."""
    a = con(P0(), cadera=(-.040, -.070, 0), giro=(2, 0, -2), torso=(4, 4, -7), cabeza=(8, 8, -22), parpadoD=1, parpadoI=1, feliz=1.0, sonrie=(.8, .8), boca=9, lengua=(.4, .3), cenoD=0, cenoI=0, manoD=palma('D', (.420, 1.880, .060), (-.45, .80, -.30), (-.75, .1, -.4), .55, 'C', polo=(1.0, -.2, -.2)), pieD=pie(.070, .015, .040, 14, 20)); f = con(P0(), cabeza=(-6, 0, 6), torso=(-5, 0, 0), sonrie=(.9, .9), boca=8, parpadoD=.10, parpadoI=.10, orejaD=(0, -10, 0))
    def suma(p, t): k = tramo(t, .46, 2.10, .12, .15); w = math.sin(TAU*t*5.4); q = p['manoD']; q[1] += .055*k*w; q[2] += .035*k*math.sin(TAU*t*5.4 + .8); mas(p, orejaD=(10*k*w, -8*k*w, 0), cabeza=(0, 0, 2.0*k*w), pieD=(0, .045*k*max(0, w), 0, 22*k*max(0, w), 0, 0, 0, 0), boca=3*k*w, gola=.05*k*w); menea(p, t, .5*tramo(t, .4, 2.7, .3, .2), 2.7, 24, 1)
    return claves([(0, P0()), (.42, a), (2.14, a), (2.44, f), (2.66, f), (T_RAS, P0())], suma=suma)
T_ESTI = 3.40
def _estira():
    """Un bostezo de caverna, con los brazos al cielo. Se le ve hasta la campanilla."""
    a = LI(cadera=(.02, -.050, 0), torso=(6, 0, 0), cabeza=(6, 0, 0), manoD=puño('D', (.460, 1.330, .420), (-.2, .4, -.9), (-.1, .9, .2), 'T'), manoI=puño('I', (-.460, 1.330, .420), (.2, .4, -.9), (.1, .9, .2), 'T'), parpadoD=.7, parpadoI=.7, boca=10, cenoD=0, cenoI=0); g = LI(cadera=(.02, .030, .040), giro=(-6, 0, 0), torso=(-19, 0, 0), cabeza=(-22, 0, 6), pieD=pie(.085, 0, .070, 22, 22), pieI=pie(-.100, 0, -.030, 22, -24), manoD=puño('D', (.760, 1.860, -.040), (-.2, .1, -.95), (.1, .97, .1), 'T', polo=(1.0, -.1, -.3)), manoI=puño('I', (-.780, 1.800, -.080), (.2, .1, -.95), (-.1, .97, .1), 'T', polo=(1.0, -.1, -.3)), parpadoD=1, parpadoI=1, cenoD=0, cenoI=0, boca=46, lengua=(.45, -.3), gola=.25, orejaD=(20, 0, 0), orejaI=(20, 0, 0), colaF=(0, 0, 0, .7), cola=(14, 0, 10)); r = LI(cadera=(.02, -.060, 0), torso=(8, 0, 0), cabeza=(10, 0, -4), parpadoD=.60, parpadoI=.70, sonrie=(.5, .5), cenoD=0, cenoI=0)
    def suma(p, t): k = tramo(t, .95, 1.90, .10, .10); w = math.sin(TAU*t*13); mas(p, manoD=mm(0, .010*k*w, 0), manoI=mm(0, -.010*k*w, 0), cabeza=(0, 0, 1.2*k*w), torso=(0, 0, .8*k*w)); q = tramo(t, 2.25, 2.76, .08, .08); mas(p, boca=8*q*max(0, math.sin(TAU*t*3.4)), lengua=(.6*q*max(0, math.sin(TAU*t*3.4)), 0))
    return claves([(0, P0()), (.50, a), (.94, g), (1.92, con(g, cabeza=(-24, 0, -5))), (2.24, r), (2.78, r), (T_ESTI, P0())], suma=suma)

# ------------------------------------------------------------------------------ sentarse y dormir, al reparo de su puerta
GANCHO_ = tuple(en_puerta(PTA, .250, .380, -.128))                                                                      # de dónde cuelga el farol con la puerta plantada
EN_BRAZOS = (.010, 1.000, .600)                                                                                         # y dónde lo tiene cuando duerme con él
def SEN(**k):
    """Sentado en el suelo detrás de la puerta, apoyado en una mano, con la cola abrigándole las patas."""
    return con(P0(), **{**dict(cadera=(-.060, -.555, -.120), giro=(-10, 0, 0), torso=(11, 0, -2), cabeza=(2, 0, 2), pieD=pie(.020, .045, .430, 0, 16, -62), pieI=pie(-.090, .045, .430, 0, -24, -62), manoD=palma('D', (.260, .470, .420), (-.35, -.35, .85), (0, -1, 0), .25, 'R', polo=(1.0, .1, -.5)), manoI=palma('I', (-.800, .070, -.220), (-.45, 0, .85), (0, -1, 0), .02, 'R', polo=(1.0, .3, -.5)), sonrie=(.4, .4), cenoD=0, cenoI=0, colaF=(0, 0, 1, 0), tela=(.2, 86), far=(0, *GANCHO_)), **k})
T_SEN, T_SENL, T_PAR_ = 1.20, 5.0, 1.05
def _sienta():
    a = con(P0(), cadera=(-.02, -.200, -.060), giro=(12, 0, 0), torso=(16, 0, 0), manoI=palma('I', (-.780, .820, .120), (-.2, -.5, .8), (0, -1, 0), .2, 'R'), manoD=mano(tuple(en_puerta(PTA, -.230, .800, -.180)), (-.90, .16, .12), (.10, -.30, .95), .34, 'R', polo=(.9, .2, -.8))); b = SEN(cadera=(-.050, -.410, -.160), giro=(4, 0, 0), torso=(22, 0, 0), pieD=pie(.030, 0, .200, 0, 16, 0), pieI=pie(-.130, 0, .200, 0, -28, 0), manoI=palma('I', (-.780, .240, -.200), (-.45, -.3, .8), (0, -1, 0), .1, 'R'), manoD=mano(tuple(en_puerta(PTA, -.300, .640, -.180)), (-.80, .30, .12), (.10, -.10, .95), .34, 'R', polo=(.9, .1, -.8)), colaF=(0, .4, .5, 0)); return claves([(0, P0()), (.30, a), (.62, b), (.88, SEN(cadera=(-.060, -.578, -.120), torso=(17, 0, -2), cabeza=(8, 0, 2), parpadoD=.6, parpadoI=.6)), (T_SEN, p_sentado(0.0))])
def fx_sienta(t, W, pos): return polvo(t, .80, V(-.06, .05, -.35), 4, .8, .4, base=0, abre=.6)
def p_sentado(t):
    T = T_SENL; b = aire(t, T/2); s = seno(t, T); gi = curva([(0, 0), (.7, -18), (1.9, -20), (2.6, 16), (3.9, 18), (5.0, 0)], t); p = SEN(); mas(p, torso=(-2.4*b, gi*.10, .8*s), cabeza=(-1.0*b, gi, 2*s), respira=1.4*b, mirada=(gi*.25, 0), parpadoD=.70*parpadeo(t, 1.1, 3.3, 4.6), parpadoI=.70*parpadeo(t, 1.1, 3.3, 4.6), cola=(0, 10*campana(t, 1.5, .5) - 8*campana(t, 3.6, .5), 16*campana(t, 1.5, .4) + 14*campana(t, 3.6, .4)), pieD=(0, 0, 0, 0, 0, 7*math.sin(TAU*t/T*3), 0, 0), pieI=(0, 0, 0, 0, 0, -6*math.sin(TAU*t/T*3 + .6), 0, 0), orejaI=(5*campana(t, 2.3, .15), -9*campana(t, 2.3, .15), 0)); return p
T_DUE, T_DOR, T_DES = 3.20, 4.0, 1.10
ABRAZA = dict(manoD=mano((.250, .670, .470), (.05, .80, .55), (-.80, .10, .55), .46, 'R', polo=(1.0, -.4, -.4)), manoI=mano((-.250, .670, .470), (-.05, .80, .55), (.80, .10, .55), .46, 'R', polo=(1.0, -.4, -.4)), far=(1, *EN_BRAZOS))
def DOR(**k): return SEN(**{**dict(cadera=(-.030, -.555, -.100), giro=(-7, 0, 1), torso=(15, 0, 2), cabeza=(22, 12, 15), parpadoD=1, parpadoI=1, duerme=1.0, sonrie=(.7, .7), boca=1, orejaD=(4, 0, 0), orejaI=(4, 0, 0)), **ABRAZA, **k})
def _duerme():
    """Se le cierran los ojos. Mira para los dos lados, descuelga el farol y se lo lleva al pecho. Ahora sí."""
    a = SEN(cabeza=(12, -4, 6), parpadoD=.76, parpadoI=.80); b = SEN(cabeza=(4, 26, 0), torso=(8, 14, 0), parpadoD=.36, parpadoI=.36, manoD=palma('D', (GANCHO_[0] - .10, GANCHO_[1] - .12, GANCHO_[2] - .10), (.6, .55, .55), (.55, 0, .8), .35, 'R', polo=(1.0, -.2, -.5))); c = SEN(cabeza=(8, 14, 2), torso=(11, 8, 0), parpadoD=.40, parpadoI=.40, sonrie=(.6, .6), far=(1, .560, 1.080, .400), manoD=palma('D', (.500, .960, .330), (.2, .75, .60), (.6, 0, .8), .40, 'R', polo=(1.0, -.3, -.5)))
    return claves([(0, p_sentado(0.0)), (.50, a), (.74, SEN(cabeza=(25, -5, 10), parpadoD=.98, parpadoI=.98, torso=(17, 0, 2))), (.92, SEN(cabeza=(2, 10, 2), parpadoD=.14, parpadoI=.14, cejaD=.06, cejaI=.06)), (1.30, b), (1.46, con(b, far=(.0, *b['far'][1:]))), (1.52, con(b, far=(1, *b['far'][1:]))), (1.92, c), (2.36, con(DOR(), duerme=0.0, parpadoD=.55, parpadoI=.55, cabeza=(14, 4, 6))), (2.76, con(DOR(), duerme=0.0, parpadoD=.80, parpadoI=.80, cabeza=(18, 8, 10))), (T_DUE, p_dormido(0.0))])
def p_dormido(t): T = T_DOR; b = aire(t, T/2, .45); p = DOR(); mas(p, torso=(-4.0*b, 0, 0), cabeza=(-2.4*b, 0, 1.5*b), respira=2.6*b, boca=5*b, orejaD=(6*campana(t, 2.6, .14), -9*campana(t, 2.6, .14), 0), cola=(0, 0, 10*campana(t, 3.2, .3)), far=(0, 0, .012*b, .010*b), manoD=mm(0, .010*b, .010*b), manoI=mm(0, .010*b, .010*b), gola=.03*b); return p
def fx_dormido(t, W, pos): return {f'Zeta{i}': (en_cab(W, pos, -.36, .24, .36) + V(-.30*u + .07*math.sin(TAU*u), .85*u, .08), rz(.35*math.sin(TAU*u)), nace(u, .2, .4)*(1.3 + 1.6*u)) for i in range(3) for u in ((t/T_DOR*2 + i/3) % 1.0,)}
def _despierta(): z = DOR(cadera=(-.030, -.520, -.100), torso=(0, 0, 0), cabeza=(-6, 8, 0), parpadoD=-.12, parpadoI=-.12, duerme=0.0, cejaD=.12, cejaI=.12, gola=.7, pupila=.34, boca=16, orejaD=(4, -46, 6), orejaI=(4, -46, 6), sonrie=(0, 0)); m_ = SEN(far=(1, .620, 1.080, .380), manoD=palma('D', (.540, .960, .320), (.2, .75, .60), (.6, 0, .8), .40, 'R', polo=(1.0, -.3, -.5)), torso=(8, 10, 0), cabeza=(2, 12, 0)); return claves([(0, p_dormido(0.0)), (.09, z), (.28, z), (.56, m_), (.78, SEN(far=(1, *GANCHO_), torso=(8, 14, 0), manoD=palma('D', (GANCHO_[0] - .10, GANCHO_[1] - .12, GANCHO_[2] - .10), (.6, .55, .55), (.55, 0, .8), .30, 'R', polo=(1.0, -.2, -.5)))), (.80, SEN(far=(0, *GANCHO_), torso=(8, 14, 0), manoD=palma('D', (GANCHO_[0] - .12, GANCHO_[1] - .12, GANCHO_[2] - .12), (.6, .55, .55), (.55, 0, .8), .20, 'R', polo=(1.0, -.2, -.5)))), (T_DES, p_sentado(0.0))])
def _para():
    a = SEN(cadera=(-.040, -.480, .000), giro=(16, 0, 0), torso=(28, 0, 0), cabeza=(0, 0, 0), pieD=pie(.050, 0, .180, 0, 18), pieI=pie(-.120, 0, .060, 0, -28), manoI=palma('I', (-.780, .420, .040), (-.2, -.2, .95), (0, -1, 0), .1, 'R'), manoD=mano(tuple(en_puerta(PTA, -.300, .640, -.180)), (-.80, .30, .12), (.10, -.10, .95), .34, 'R', polo=(.9, .1, -.8)), colaF=(0, .3, .4, 0)); b = QUI(cadera=(.02, -.250, .010), giro=(14, 0, 0), torso=(20, 0, 0)); b['manoI'][:] = EN_BASTON(.86); c = QUI(cadera=(.02, .000, 0), torso=(-8, 0, 0)); return claves([(0, p_sentado(0.0)), (.30, a), (.56, b), (.82, c), (T_PAR_, P0())])

def corre_puerta(f, T, dx=.105):
    """Con el brazo que vuelve, aparta la puerta plantada un paso: así tiene lugar para los codos."""
    def g(t): p = f(t); p['pta'][1] += dx*tramo(t, .16, T - .10, .20, .22); return p
    return g

def clips():
    II = ('I', 'I')
    return [('Saludo', T_SAL_, _saludo(), None, 30, II), ('Risa', T_RIS, _risa(), fx_risa, 30, II), ('Enojo', T_ENO, _enojo(), fx_enojo, 30, II), ('Tristeza', T_TRI, _tristeza(), fx_tristeza, 30, II), ('Sorpresa', T_SOR, _sorpresa(), fx_sorpresa, 60, II), ('Carino', T_CAR, corre_puerta(_carino(), T_CAR), fx_carino, 30, II), ('Orgullo', T_ORG, _orgullo(), fx_orgullo, 30, II), ('Baile_loop', T_BAI, p_baile, fx_baile, 30, '-'),
            ('Se_sacude', T_SAC, corre_puerta(_sacude(), T_SAC, .13), fx_sacude, 30, II), ('Hueso', T_HUE, corre_puerta(_hueso(), T_HUE), fx_hueso, 30, II), ('Mirilla', T_MIR, _mirilla(), fx_mirilla, 30, II), ('Se_rasca', T_RAS, _rasca(), None, 30, II), ('Se_estira', T_ESTI, _estira(), None, 30, II), ('Se_sienta', T_SEN, _sienta(), fx_sienta, 30, ('I', '-')), ('Sentado_loop', T_SENL, p_sentado, None, 30, '-'), ('Se_para', T_PAR_, _para(), None, 30, ('-', 'I')), ('Se_duerme', T_DUE, _duerme(), None, 30, '-'), ('Dormido_loop', T_DOR, p_dormido, fx_dormido, 30, '-'), ('Despierta', T_DES, _despierta(), None, 30, '-')]
