"""El Angora jugable, cuando no pelea: lo que siente y lo que hace si lo dejan solo.

Todos lo ven sereno, y él se lo toma en serio. Pero le pasa una pluma por delante y se le olvida todo: de recién nacido era tan blanco que nadie lo encontraba en la nieve, hasta que una
pluma dorada le cayó en la nariz, estornudó y lo encontraron. Por eso cada emoción empieza o termina con él haciéndose el digno.

Las emociones y las gracias son de los tres (clip de 'todos'); además cada clase tiene la suya: el Clérigo reza y se le apaga una vela, el Mago dibuja un pez que se le escapa y el Arquero
recibe a su halcón. Cuando necesita las dos manos, el arma se queda parada sola justo donde estaba (QUIETA). Lo que flota (corazones, gotas, la nubecita) es para que se entienda de espaldas.
"""
from angora_pelea import *
from angora_pelea import _e
import angora_clips as C

T_ = 'todos'
CALMA = dict(sereno=1.0, sonrie=(.35, .35), grune=(0, 0), cejaD=.06, cejaI=.06)                                          # la cara que pone en público
CONTENTO = dict(sonrie=(1, .9), parpB=(.5, .5), cejaD=.12, cejaI=.12, parpadoD=.12, parpadoI=.12)
PENA = dict(cenoD=-74, cenoI=-74, parpadoD=.45, parpadoI=.45, cejaD=.03, cejaI=.03, pupila=.9, sonrie=(-1, -1), grune=(0, 0))                             # los párpados caídos hacia afuera
ASOMBRO = dict(parpadoD=-.04, parpadoI=-.04, parpB=(0, 0), cenoD=-16, cenoI=-16, cejaD=.20, cejaI=.20, pupila=1.0, sonrie=(.2, .2), grune=(0, 0))          # la que le sale con una pluma
SOLTADAS = dict(dosm=(0, .15, 0, 0, 1), desliza=0, rueda=0, tensa=0, fle=(0, 1, 0))
def LI(**k): return con(**{**SOLTADAS, **dict(manoD=SUELTA_D, manoI=C.SUELTA), **QUIETA(), **k})                          # las dos manos libres y el arma parada sola a su lado
def gesto(K, T, suma=None, entra=.05, sale=.07, **k):
    """Suelta el arma ahí donde está, hace lo suyo con las dos manos y la vuelve a tomar."""
    p = P0(); a, b = con(p, **QUIETA(k=0.0)), con(p, **QUIETA()); return claves([(0, a), (entra, b)] + K + [(T - sale, b), (T, a)], suma=suma, **k)
def H_D(c, d=(.06, 1, .05), n=(0, .05, 1), ci=.10, w='T', polo=(1.0, -.75, -.30), pu=.1): return palma('D', c, d, n, ci, w, polo=polo, pulgar=pu)
def H_I(c, d=(.06, 1, .05), n=(0, .05, 1), ci=.10, w='T', polo=(1.0, -.75, -.30), pu=.1): return palma('I', np.array(c, float)*_e, np.array(d, float)*_e, np.array(n, float)*_e, ci, w, polo=polo, pulgar=pu)          # la derecha, con la x hacia su lado

def corazones(t, t0, c, n=3, dura=1.0, e=1.0): return {f'Corazon{i}': (np.asarray(c, float) + V(.17*(i - 1) + .05*math.sin(6*u + i), .08 + .52*u, .05*i), ry(.6*math.sin(4*u + i)), e*nace(u, .15, .3)*(1.15 - .2*i)) for i in range(n) for u in ((t - t0 - .15*i)/dura,) if 0 < u < 1}
def en_mano(W, pos, l='D', u=0.0, y=.0, gira=0.0):
    """Una pluma tomada como lápiz: sigue la línea del pulgar. u: cuánto asoma hacia arriba. -> (lugar, giro)"""
    e = E_['e']; q = e.ma[l]; Wm = W['Mano' + l]; a, n = Wm @ q['a'], Wm @ q['n']; d = eje_giro(Wm @ q['d'], math.radians(gira)) @ a; R_ = np.column_stack([cruz(n, d), n, d]); return palma_c(W, pos, l, y) + d*u, R_
def planea(u, a=.30, vueltas=2.5, fase=0.0):
    """El vaivén de una pluma que cae: (corrida al lado, cuánto sube en cada punta, ladeo en grados)."""
    w = TAU*vueltas*u + fase; return a*math.sin(w), .20*a*math.cos(2*w), 34*math.cos(w)
def R_pluma(ladea=0.0, rumbo=0.0, cabecea=0.0): return ry(math.radians(rumbo)) @ rz(math.radians(ladea)) @ rx(math.radians(cabecea))

# ------------------------------------------------------------------------------ emociones
T_SAL_ = 2.0
def _saludo():
    """Parte muy solemne, con la bendición de siempre. Le dura medio segundo: enseguida está moviendo la zarpa como un gatito."""
    a = con(cadera=(.005, -.034, 0), torso=(4, 0, 0), cabeza=(9, 0, 3), manoD=H_D((.390, 1.480, .400), ci=.40, pu=.5), orejaD=(3, 4, 0), **CALMA)
    s = con(cadera=(-.022, -.012, 0), giro=(0, 4, 2), torso=(-4, -4, -7), cabeza=(-7, 0, -11), manoD=H_D((.600, 1.640, .270), (.12, 1, .05), ci=.04), boca=9, colaF=(.85, 0, 0, 0), orejaD=(-4, 8, 0), orejaI=(-2, 16, -8), **{**CONTENTO, 'pupila': .6}); g = con(s, parpadoI=1, parpB=(.7, 1), cabeza=(-4, 0, -14), boca=5)
    def suma(p, t):
        k = tramo(t, .74, 1.68, .12, .16); w = math.sin(TAU*(t - .74)*2.7)*k; q = p['manoD']; R_ = rz(-math.radians(25*w)); q[3:6], q[6:9] = R_ @ q[3:6], R_ @ q[6:9]; q[0] += .075*w; mas(p, cola=(0, 14*math.sin(TAU*t*1.35)*k, 0), aro=(0, 5*w, .006*k), gorro=(0, -7*w))
    return claves([(0, P0()), (.24, a), (.56, con(a, cabeza=(11, 0, 3))), (.80, s), (1.04, s), (1.14, g), (1.42, g), (1.54, s), (1.70, s), (T_SAL_, P0())], suma=suma)
T_RIS = 2.70
def _risa():
    """Trata de aguantarse con la zarpa en la boca, porque no corresponde. No aguanta: se ríe hasta las lágrimas y le salta la aureola."""
    a = con(cadera=(0, -.048, 0), torso=(9, 0, 3), cabeza=(12, -6, 6), feliz=1.0, cejaD=.18, cejaI=.18, sonrie=(1, 1), rubor=.6, manoD=H_D((.075, 1.600, .600), (-.80, .50, -.12), (0, .05, -1), .28, 'C', (1.0, -.85, -.10), .2), orejaD=(-4, 12, 0), orejaI=(-2, 26, -10))
    b = con(cadera=(0, -.062, -.020), giro=(-3, 0, 0), torso=(-11, 0, -2), cabeza=(-21, 0, 4), boca=32, lengua=(.25, .1), feliz=1.0, sonrie=(1, 1), rubor=.6, cejaD=.2, cejaI=.2, manoD=H_D((.110, .985, .400), (-.95, .10, .15), (0, 0, -1), .15, pu=.2), colaF=(.6, 0, 0, 0), gola=.15, gorro=(-26, 0), orejaD=(-4, 12, 0), orejaI=(-2, 26, -10))
    c = con(b, torso=(16, 0, 2), cabeza=(9, 0, -4), cadera=(0, -.110, 0), gorro=(16, 0)); d = con(torso=(3, 0, -3), cabeza=(6, 7, -7), feliz=1.0, sonrie=(1, 1), rubor=.4, boca=5, manoD=H_D((.215, 1.735, .510), (-.45, .85, -.2), (-.3, 0, -1), .5, 'C', (1.0, -.6, -.2)))
    def suma(p, t):
        q = tramo(t, .18, .70, .08, .06); w = math.sin(TAU*t*9.5); mas(p, torso=(1.5*q*w, 0, 0), cabeza=(1.2*q*math.sin(TAU*t*9.5 - .8), 0, 0), cadera=(0, .006*q*w, 0), respira=.7*q*w)
        k = tramo(t, .78, 1.98, .08, .20); w = math.sin(TAU*t*5.6); mas(p, boca=11*k*w, cadera=(0, .018*k*w, 0), torso=(2.4*k*math.sin(TAU*t*5.6 - .7), 0, 0), cabeza=(2.8*k*math.sin(TAU*t*5.6 - 1.1), 0, 0), respira=1.0*k*w, manoI=mm(0, .010*k*w, 0), gola=.06*k*max(0, w), cola=(0, 10*math.sin(TAU*t*2.2)*k, 0), aro=(4*k*w, 6*k*math.sin(TAU*t*2.8), .035*k*abs(w)), gorro=(8*k*w, 0))
    return claves([(0, P0()), (.18, a), (.64, con(a, cabeza=(15, -8, 9), torso=(13, 0, 3))), (.82, b), (1.16, b), (1.44, c), (1.72, b), (1.96, b), (2.16, d), (2.38, con(d, cabeza=(6, 7, -10))), (T_RIS, P0())], suma=suma)
def fx_risa(t, W, pos):
    d = {}
    for i, (t0, sg) in enumerate(((1.02, 1), (1.36, -1), (1.74, 1))):
        u = (t - t0)/.55
        if 0 < u < 1: d[f'Gota{i}'] = (en_cab(W, pos, sg*.22, .04, .34) + V(sg*.42*u, .30*u - 1.05*u*u, .10*u), rz(-sg*(.9 - 1.9*u)), .72*nace(u, .12, .3))
    return d
T_ENO = 2.90
def _enojo():
    """Un pisotón y se le para todo el pelo: queda como un diente de león. Se da cuenta, se aplasta la melena con la zarpa y vuelve a la calma... pero la vena sigue ahí."""
    b0 = dict(cenoD=17, cenoI=17, parpadoD=.34, parpadoI=.34, parpB=(.4, .4), grune=(1, 1), sonrie=(-.4, -.4), orejaD=(-12, 26, -18), orejaI=(-12, 38, -24)); P_ = lambda y=0.0, z=.42: puño('D', (.520, 1.120 + y, z), (-.30, .90, .25), (-.15, -.15, 1), 'T', polo=(1.0, -.5, -.6))
    a = con(cadera=(0, -.055, 0), giro=(3, -4, 0), torso=(9, 0, 0), cabeza=(6, 0, 0), boca=6, gola=.35, manoD=P_(), colaF=(.5, 0, 0, 0), **b0); p1 = con(a, pieD=pie(.060, .195, .150, 0, 18, -8), cadera=(-.055, -.036, 0), torso=(3, 0, -7), manoD=P_(.13)); p2 = con(a, cadera=(.010, -.130, 0), torso=(14, 0, 2), cabeza=(9, 0, 0), manoD=P_(-.14), boca=16, gola=.9, eriza=.8, aro=(0, 0, .09))
    r = con(a, cadera=(0, -.050, 0), torso=(-5, 0, 0), cabeza=(-8, 0, 0), boca=27, gola=1.0, eriza=1.0, manoD=P_(.04, .44), gorro=(-22, 0), viento=-.6)
    v = con(cadera=(0, -.040, 0), torso=(4, 0, 0), cabeza=(19, 9, 4), gola=.95, eriza=1.0, **{**ASOMBRO, 'pupila': .4, 'sonrie': (-.2, -.2)}, boca=5, manoD=H_D((.470, 1.130, .420), (.35, .30, .90), (-.3, .85, .2), .1), colaF=(.5, 0, 0, 0)); s1 = con(cadera=(0, -.014, 0), torso=(-3, 0, 0), cabeza=(-6, 4, 3), gola=.85, eriza=.7, manoD=H_D((.150, 1.390, .500), (-.85, .30, -.10), (0, -.15, -1), .15, pu=.2), **CALMA); s2 = con(s1, gola=.05, eriza=.0, manoD=H_D((.115, 1.130, .470), (-.90, .10, -.10), (0, -.10, -1), .15, pu=.2), cabeza=(-8, 2, 2))
    def suma(p, t):
        k = tramo(t, .20, 1.46, .15, .10); mas(p, cola=(0, 32*math.sin(TAU*t*2.5)*k, 18*math.sin(TAU*t*2.5 - .8)*k)); q = tramo(t, .72, 1.42, .06, .1); mas(p, cabeza=(1.6*q*math.sin(TAU*t*15), 0, 1.4*q*math.sin(TAU*t*12)), boca=2*q*math.sin(TAU*t*17), manoD=mm(0, .022*q*math.sin(TAU*t*9), 0))
        for c in (2.34, 2.56): z = campana(t, c, .09); mas(p, sonrie=(-.9*z, 0), orejaD=(0, 0, 30*z), cenoD=10*z, grune=(.7*z, 0))                 # el tic
    return claves([(0, P0()), (.18, a), (.34, p1), (.46, p2), (.64, con(p2, cadera=(0, -.09, 0))), (.80, r), (1.36, r), (1.52, v), (1.78, v), (1.98, s1), (2.38, s2), (2.60, con(s2, cabeza=(-7, 2, 2))), (T_ENO, P0())], suma=suma)
def fx_enojo(t, W, pos):
    d = polvo(t, .455, V(.24, .05, .16), 5, .80, .44, base=0, abre=.55); u = (t - .26)/2.44
    if 0 < u < 1: k = mz(1.0, .46, suave((t - 1.50)/.45)); d['Vena'] = (en_cab(W, pos, .345, .235, .33), W['Cabeza'] @ ry(.55), nace(u, .07, .07)*k*(1.40 + .26*math.sin(TAU*t*3.2)))
    return d
T_TRI = 3.80
def _tristeza():
    """Se apaga entero: las velas chiquitas, la aureola caída, las orejas abajo. Y le nieva a él solo, como la noche en que nació."""
    a = con(cadera=(0, -.110, -.030), giro=(6, 0, 0), torso=(15, 0, 0), cabeza=(15, 0, 6), **PENA, orejaD=(14, 42, 0), orejaI=(14, 50, -14), manoD=mano((.500, .800, .160), (-.2, .1, .97), (.05, -.98, .1), .3, 'T', polo=(1.0, -.2, -.7)), colaF=(0, 1, 0, 0), cola=(0, 0, 0), gola=-.12, llama=.30, aro=(13, -9, -.020), gorro=(30, 10), viento=0)
    b = con(a, cabeza=(-3, 6, 10), torso=(9, 0, 0), parpadoD=.32, parpadoI=.32, pupila=1.0, mirada=(0, 4)); c = con(a, cabeza=(21, -4, -5), torso=(19, 0, 0), parpadoD=.88, parpadoI=.88, manoD=H_D((.215, 1.735, .505), (-.55, .82, -.10), (-.2, 0, -1), .65, 'C', (1.0, -.7, -.1)))
    def suma(p, t): q = tramo(t, .75, 3.0, .2, .2); mas(p, boca=2.4*q*max(0, math.sin(TAU*t*6.5)), nariz=-4*q*campana(t, 2.05, .10)); h = tramo(t, 1.95, 2.15, .05, .08); mas(p, torso=(-5*h, 0, 0), respira=1.6*h); f = tramo(t, 2.52, 3.02, .08, .08); mas(p, manoD=(.030*f*math.sin(TAU*t*3.2), .012*f*math.cos(TAU*t*3.2), *[0]*15))
    return claves([(0, P0()), (.44, a), (1.05, a), (1.42, b), (2.12, b), (2.50, c), (3.04, c), (3.36, a), (T_TRI, P0())], suma=suma)
def fx_tristeza(t, W, pos):
    d = {}; k = tramo(t, .35, 3.45, .30, .25); c = en_cab(W, pos, 0, 0, 0)*V(1, 0, 1) + V(0, 2.86 + .03*math.sin(TAU*t*.7), .02)
    if k > .01:
        d['Nube'] = (c, I3, 1.75*k)
        for i in range(6): u = (t*.55 + i/6*1.0 + .37*i) % 1.0; d[f'Copo{i}'] = (c + V(-.30 + .12*i + .07*math.sin(5*u + i), -.10 - 1.30*u, .16*math.sin(i*2.4) + .06*math.cos(4*u + i)), ry(2.2*u + i) @ rz(3*u), .95*k*nace(u, .10, .18))
    for i, (t0, sg) in enumerate(((1.10, 1), (1.85, -1), (2.30, 1))):
        u = (t - t0)/.95; x0 = V(sg*.150, -.035, .335)
        if 0 < u < 1: d[f'Gota{i}'] = (en_cab(W, pos, x0[0], x0[1] - .16*min(1, u*1.7), x0[2] + .03*min(1, u*1.7)) - V(0, 1.7*max(0, u - .58)**2*3, 0), I3, .56*nace(u, .25, .12))
    return d
T_SOR = 1.80
def _sorpresa():
    """¡! Salta para atrás con todos los pelos parados y la aureola más arriba que las orejas. Mira si alguien lo vio y se la endereza."""
    a = con(raiz=(0, .140, -.050), cadera=(0, .030, 0), giro=(-6, 0, 0), torso=(-9, 0, 0), cabeza=(-5, 0, 0), **{**ASOMBRO, 'pupila': .02}, boca=26, gola=.95, eriza=1.0, colaF=(1, 0, 0, 0), pieD=pie(.080, .100, .060, 0, 26, 24), pieI=pie(-.080, .070, -.020, 0, -26, 30), manoD=H_D((.740, 1.420, .260), (.45, .75, .35), (-.2, 0, 1), -.02), orejaD=(-10, -6, 0), orejaI=(-10, 0, 0), aro=(-6, 0, .30), gorro=(-50, 0), llama=1.7)
    b = con(a, raiz=(0, 0, -.050), cadera=(0, -.130, -.030), torso=(2, 0, 0), pieD=pie(.080, 0, .060, 0, 26), pieI=pie(-.080, 0, -.060, 0, -26), aro=(4, 6, .02), gorro=(20, 0)); c = con(b, cadera=(0, -.075, -.030), torso=(-4, 0, 0), boca=0, bocao=1.0, sonrie=(0, 0), aro=(8, -10, 0), gorro=(8, 8), gola=.7)
    m1 = con(cadera=(0, -.045, -.015), torso=(3, 0, 0), cabeza=(4, 30, 0), mirada=(9, 0), parpadoD=.0, parpadoI=.0, cejaD=.16, cejaI=.16, gola=.35, eriza=.4, sonrie=(-.1, -.1), aro=(8, -12, 0), gorro=(8, 10), manoD=H_D((.400, 1.350, .420), (-.2, .9, .3), (0, -.2, -1), .3)); m2 = con(m1, cabeza=(4, -28, 0), mirada=(-9, 0), gola=.2, eriza=.2, manoD=H_D((.400, 1.900, .240), (-.55, .80, -.1), (-.8, 0, -.2), .35, 'C', (1.0, -.5, -.1))); f = con(cadera=(0, -.010, 0), torso=(-2, 0, 0), cabeza=(-4, 0, 2), aro=(0, 0, .012), manoD=H_D((.400, 1.960, .220), (-.55, .80, -.1), (-.8, 0, -.2), .35, 'C', (1.0, -.5, -.1)), **CALMA)
    def suma(p, t): k = tramo(t, .22, .74, .05, .15); mas(p, cabeza=(0, 1.2*k*math.sin(TAU*t*17), 0), torso=(0, 1.0*k*math.sin(TAU*t*17 + 1), 0))
    return claves([(0, P0()), (.10, a), (.18, con(a, raiz=(0, .150, -.050))), (.29, b), (.40, c), (.72, c), (.92, m1), (1.04, m1), (1.20, m2), (1.32, m2), (1.48, f), (T_SOR, P0())], suma=suma)
def fx_sorpresa(t, W, pos): u = (t - .07)/.95; return {'Admira': (en_cab(W, pos, 0, .78 + .10*math.sin(math.pi*min(1, u*3)), .05), rz(-.10), nace(u, .10, .2)*(1.45 + .55*campana(u, .10, .10)))} if 0 < u < 1 else {}
T_CAR = 3.80
ABRAZO = dict(abraza=1.0, colaF=(0, 0, 0, 0), cola=(0, 0, 0))
def MIMO(**k): return LI(**{**dict(cadera=(.045, -.055, 0), giro=(2, 0, 0), torso=(3, -3, 1), cabeza=(7, -8, 11), manoD=H_D((.215, .945, .640), (-.80, .52, .20), (-.10, .20, -1), .40, 'T', (1.0, -.75, -.25), .2), manoI=H_I((.330, 1.060, .640), (-.62, .74, .20), (-.35, .15, -1), .40, 'T', (1.0, -.75, -.25), .2)), **ABRAZO, **k})          # abrazado a su propia cola
def _carino():
    """Se abraza la cola como si fuera un peluche, le frota el cachete y la amasa. Ronronea tan fuerte que tiembla."""
    ca = dict(feliz=1.0, sonrie=(1, 1), rubor=1.0, orejaD=(4, 14, 0), orejaI=(4, 28, -12)); a = MIMO(**ca); b = MIMO(**{**ca, 'cabeza': (11, -10, 14)}); fin = MIMO(cabeza=(2, 6, 6), **{**CONTENTO, 'pupila': .8, 'rubor': .8}); mira = LI(cabeza=(0, 14, 2), torso=(0, 2, 0), **CONTENTO, rubor=.6)
    def suma(p, t):
        k = tramo(t, .60, 2.95, .25, .25); a_ = TAU*(t - .60)*1.30; s = math.sin(a_); mas(p, cabeza=(3*k*math.cos(a_), 0, 4*k*s), torso=(0, 2*k*s, 1.8*k*s), cadera=(.012*k*s, .008*k*abs(s), 0), manoD=(0, -.020*k*s, .018*k*s, *[0]*6, .30*k*s, *[0]*7), manoI=(0, .020*k*s, -.018*k*s, *[0]*6, -.30*k*s, *[0]*7), respira=1.0*k*math.sin(TAU*t*9), gola=.05*k*math.sin(TAU*t*9))
    return gesto([(.55, a), (1.20, b), (1.85, a), (2.50, b), (2.95, a), (3.12, fin), (3.32, fin), (3.56, mira)], T_CAR, suma=suma)
def fx_carino(t, W, pos): c = en_cab(W, pos, .58, .10, .18); return junta({}, *[corazones(t, t0, c + V(dx, 0, 0), 3, 1.0, .95) for t0, dx in ((.90, .06), (2.15, -.06))])
T_ORG = 3.10
def _orgullo():
    """La pose del vitral: el arma al lado como un báculo, la zarpa ofreciendo la bendición, la cara al cielo y los ojos cerrados. Abre uno para ver si lo están mirando."""
    a = con(cadera=(-.030, -.006, 0), giro=(-2, 10, 2), torso=(-9, 4, -3), cabeza=(-13, -6, 3), pieD=pie(.060, 0, .190, 0, 26), pieI=pie(-.030, 0, -.070, 0, -22), manoD=H_D((.600, 1.270, .420), (.55, .55, .62), (-.25, .70, .66), .12, 'T', (1.0, -.75, -.45), .2), colaF=(.70, 0, 0, 0), alas=(36, .30), llama=1.7, aro=(-6, 7, .030), gorro=(-24, 0), gola=.12, **plantado(-.030, .060, .10 if not ARCO else .06, eje=(-.03, 1, .02)), **CALMA)
    b = con(a, sereno=0.0, parpadoD=.06, parpadoI=1.0, cejaD=.24, cejaI=-.02, cabeza=(-9, 9, -4), mirada=(4, -2), sonrie=(1, .4), parpB=(.2, .8)); c = con(a, sonrie=(1, 1), cabeza=(-16, -4, 3))
    def suma(p, t): k = tramo(t, .35, 2.65, .35, .30); p['viento'][0] += 1.35*k*(1 + .35*math.sin(TAU*t*1.1)); mas(p, respira=1.5*k, gola=.04*k*math.sin(TAU*t*1.7), cola=(0, 8*k*math.sin(TAU*t*.7), 10*k*math.sin(TAU*t*.7 + 1)), manoD=mm(0, .012*k*math.sin(TAU*t*.8), 0))
    return claves([(0, P0()), (.40, a), (1.20, a), (1.38, b), (1.92, b), (2.10, c), (2.62, c), (T_ORG, P0())], suma=suma)
def fx_orgullo(t, W, pos): d = {}; u = (t - 1.46)/.62; d.update({'Destello0': (en_cab(W, pos, .13, .02, .46), rz(1.6*u), 1.25*nace(u, .30, .55))} if 0 < u < 1 else {}); u = (t - .46)/.70; d.update({'Destello1': (en_cab(W, pos, -.10, .46, .30), rz(-1.2*u), 1.8*nace(u, .30, .55))} if 0 < u < 1 else {}); return d
T_BAI = 2.40
def FIJA(x=0.0, z=0.0):
    """El arma parada en el mundo: aunque él gire entero, ella se queda."""
    q = QUIETA()['espL']; P = np.array(q[1:4]); P = P + ancho(P) + V(x, 0, z); return dict(espL=(1, *P, *q[4:]), mundo=1.0)
def p_baile(t):
    """Ocho tiempos: cuatro meneando las caderas con una zarpa arriba y la otra abajo, y una vuelta entera en puntas de pie, con la ropa abierta como campana."""
    f = t/T_BAI*8; b = abs(math.sin(math.pi*f)); q = ps(f, -.4, .6)*(1 - ps(f, 3.5, 4.3)) + ps(f, 7.6, 8.6); w = math.sin(math.pi*f*.5)*q; g = suave((f - 4.0)/3.6); v = tramo(f, 3.7, 7.9, .8, 1.0); u = .5 + .5*w
    A = lambda h, k: h(mz(V(.360, .990, .470), V(.640, 1.700, .240), k), mz(V(-.30, .50, .80), V(.26, .95, .10), k), (0, -.1, 1), .30 - .25*k, 'T', (1.0, -.7, -.3)); AB = lambda h, y: h((.700, 1.700 + y, .080), (.62, .78, .08), (-.25, .1, 1), .05, 'T', (1.0, -.5, -.4))
    p = LI(**{**FIJA(-.12), **dict(cadera=(.060*w, -.105 + .060*b + .05*v, 0), giro=(2, 13*w, 7*w), torso=(-2 - 3*v, -17*w, -11*w), cabeza=(-5 + 6*(1 - b)*(1 - v) - 4*v, 9*w, -8*w - 5*v), feliz=1.0, sonrie=(1, 1), rubor=.4, boca=9 + 8*b, manoD=mezcla_mano(A(H_D, u), AB(H_D, .04*b), v), manoI=mezcla_mano(A(H_I, 1 - u), AB(H_I, .04*b), v), colaF=(.80, 0, 0, 0), cola=(4, 24*w - 26*v, 20*math.sin(math.pi*f*.5 - .8)*q),
           orejaD=(-5*b, 4, 0), orejaI=(-5*b, 18, -10), gola=.06*b + .10*v, tela=(.30, 80), aro=(0, 6*w, .010*b + .03*v), gorro=(-14*v, 10*w), raiz=(.17 + .13*v, .040*v*abs(math.sin(math.pi*f)), 0), raiz_g=(0, 360*g, 0))}); sal = lambda s_: .055*b*(1 - v)*max(0.0, s_*w) + .045*v*max(0.0, math.sin(math.pi*f + (0 if s_ > 0 else math.pi)))
    p['pieD'][:] = pie(.055 - .030*v, sal(-1), .030 - .02*v, 26*max(0, -w) + 30*v, 22 - 12*v); p['pieI'][:] = pie(-.055 + .030*v, sal(1), -.010 + .01*v, 26*max(0, w) + 30*v, -22 + 12*v); return p
def fx_baile(t, W, pos):
    d = {}
    for i in range(3): u = (t/T_BAI + i/3) % 1.0; sg = 1 if i % 2 else -1; d[f'Nota{i}'] = (V(.24 + sg*(.62 + .14*u) + .05*math.sin(TAU*u*1.5), 1.80 + .72*u, .10), rz(-.32*math.sin(TAU*u*1.5)), 1.35*nace(u, .16, .30))
    return d

# ------------------------------------------------------------------------------ cuando cree que nadie lo ve
T_LAM = 4.00
def _lamer():
    """Se lame la zarpa y se la pasa por la oreja, muy concentrado. Se queda pensando en otra cosa, con la lengua afuera. Cuando se da cuenta, la guarda como si nada."""
    a = con(torso=(6, 6, 0), cabeza=(17, 10, 4), parpadoD=.55, parpadoI=.55, boca=10, sonrie=(.3, .3), manoD=H_D((.080, 1.520, .650), (-.45, .80, .30), (0, .25, -1), .30, 'C', (1.0, -.9, .1))); b = con(a, cabeza=(14, -8, 13), manoD=H_D((.330, 1.980, .260), (-.50, .75, -.35), (-.25, -.35, -.9), .30, 'C', (1.0, -.4, .2)), boca=0, parpadoD=.85, parpadoI=.60); b2 = con(b, cabeza=(18, -4, 17), manoD=H_D((.300, 1.760, .440), (-.55, .70, -.35), (-.25, -.35, -.9), .30, 'C', (1.0, -.5, .2)), orejaD=(28, 12, 0))
    z = con(cabeza=(-3, 14, 7), mirada=(5, 5), torso=(1, 2, 0), parpadoD=.18, parpadoI=.26, pupila=.8, boca=5, lengua=(1.0, .5), sonrie=(.1, .1), manoD=H_D((.330, 1.280, .480), (-.35, .85, .30), (-.1, .1, -1), .35, 'T', (1.0, -.9, -.2))); m_ = con(cabeza=(0, 0, 0), parpadoD=-.04, parpadoI=-.04, cejaD=.18, cejaI=.18, pupila=.2, boca=5, lengua=(1.0, .5), sonrie=(0, 0)); f = con(cabeza=(-4, -8, 3), boca=0, **CALMA)
    def suma(p, t):
        for c in (.60, .95, 1.30): k = campana(t, c, .17); p['lengua'][0] += 1.3*k; p['lengua'][1] += .5*k; mas(p, cabeza=(-9*campana(t, c + .05, .17), 0, 0), boca=8*k)
        p['lengua'][0] *= 1 - suave((t - 3.30)/.07); p['boca'][0] *= 1 - suave((t - 3.34)/.07)
    return claves([(0, P0()), (.42, a), (1.48, a), (1.70, b), (1.92, b2), (2.12, b), (2.34, b2), (2.52, b), (2.76, z), (3.10, z), (3.20, m_), (3.34, m_), (3.52, f), (T_LAM, P0())], suma=suma)

T_PLU = 7.20
PLU = dict(baja=1.50, zas1=2.08, zas2=2.62, nariz=3.78, achis=4.80, palma=5.86, guarda=6.52)                         # los segundos de su secreto
def NAR(W, pos): return en_cab(W, pos, 0, -.028, .425)
def p_acecha(k=1.0, **q): return LI(**{**dict(cadera=(0, -.165*k, -.050*k), giro=(12*k, 0, 0), torso=(9*k, 0, 0), manoD=H_D((.215, 1.170, .560), (-.12, .45, .88), (.0, -.95, .30), .50), manoI=H_I((.215, 1.140, .560), (-.12, .45, .88), (.0, -.95, .30), .50), pieD=pie(.060, 0, .040, 10*k, 22), pieI=pie(-.060, 0, -.040, 10*k, -22), colaF=(0, .75, 0, .1), cola=(10, 0, 0), orejaD=(8, -4, 0), orejaI=(8, 10, -6)), **ASOMBRO, **q})
def _pluma():
    """Su secreto. Pasa una pluma y se le acaba lo sereno: la acecha, le tira dos zarpazos, la pierde de vista y ella se le posa en la nariz, como la primera vez. Estornuda.
    Cuando vuelve a bajar la recibe en la palma, la abraza y la guarda. Nadie vio nada."""
    N_ = lambda x, y, **k: con(cabeza=(x, y, 0), **k); a = con(P0(), cabeza=(-15, 12, -3), torso=(-3, 4, 0), cejaD=.16, cejaI=.16, parpadoD=.05, parpadoI=.05, pupila=.6, orejaD=(-6, 0, 20), sonrie=(.1, .1), **QUIETA(k=0.0)); a2 = con(a, **QUIETA()); b = LI(cabeza=(-14, 10, -5), torso=(-3, 3, 0), **ASOMBRO, manoD=H_D((.330, 1.180, .470), (-.1, .75, .60), (0, -.7, .7), .35)); c = p_acecha(1.0, cabeza=(-14, 9, 0))
    zp = lambda h, x, y, z, ci=.30: h((x, y, z), (-.55, .60, .45), (-.45, -.35, .80), ci, 'R', (1.0, .1, -.4)); D0 = p_acecha(.5, cabeza=(-13, 10, 0)); D0['manoD'][:] = zp(H_D, .640, 1.560, .300, .1); D1 = LI(cadera=(.010, .020, .060), giro=(-3, -10, 0), torso=(-6, -16, 3), cabeza=(-14, 0, 0), **ASOMBRO, boca=8, manoD=zp(H_D, .080, 1.880, .760), manoI=H_I((.300, 1.100, .420), (-.1, .7, .6), (0, -.7, .7), .5), pieD=pie(.060, 0, .140, 24, 16), pieI=pie(-.060, 0, -.080, 40, -22), colaF=(.8, 0, 0, 0)); D2 = con(D1, cadera=(0, -.090, .040), torso=(4, -24, 3), cabeza=(-10, -16, 0), manoD=zp(H_D, -.220, 1.430, .660, .5))
    I0 = LI(cadera=(0, -.110, 0), giro=(4, 6, 0), torso=(2, 12, 0), cabeza=(-15, -14, 0), **ASOMBRO, manoI=zp(H_I, .640, 1.600, .300, .1), manoD=H_D((.300, 1.100, .420), (-.1, .7, .6), (0, -.7, .7), .5), colaF=(.5, .2, 0, 0)); I1 = LI(cadera=(-.010, .045, .060), giro=(-4, 12, 0), torso=(-8, 16, -3), cabeza=(-20, -6, 0), **ASOMBRO, boca=9, manoI=zp(H_I, .100, 1.960, .740), manoD=H_D((.300, 1.100, .420), (-.1, .7, .6), (0, -.7, .7), .5), pieD=pie(.060, 0, -.040, 40, 20), pieI=pie(-.060, 0, .100, 30, -18), colaF=(.8, 0, 0, 0)); I2 = con(I1, cadera=(0, -.085, .030), torso=(4, 22, -3), cabeza=(-4, 10, 0), manoI=zp(H_I, -.200, 1.450, .660, .5), boca=2)
    va = LI(cadera=(0, -.050, 0), torso=(6, 0, 0), cabeza=(23, 0, 0), **ASOMBRO, manoD=H_D((.150, 1.190, .520), (-.35, .35, .87), (-.2, .90, -.3), .15), manoI=H_I((.150, 1.190, .520), (-.35, .35, .87), (-.2, .90, -.3), .15), colaF=(.3, .3, 0, 0)); m1 = LI(cadera=(0, -.030, 0), cabeza=(2, -34, 0), mirada=(-7, 0), **ASOMBRO, manoD=H_D((.300, 1.050, .450), (0, .5, .85), (0, .8, -.4), .2), manoI=H_I((.300, 1.050, .450), (0, .5, .85), (0, .8, -.4), .2)); m2 = con(m1, cabeza=(2, 30, 0), mirada=(7, 0)); q_ = con(m1, cabeza=(-3, 0, 0), mirada=(0, 2))
    n = con(q_, bizco=17, mirada=(0, -5), cabeza=(-2, 0, 0), orejaD=(8, -6, 0), orejaI=(8, 6, -6), bocao=.7, sonrie=(0, 0)); n2 = con(n, bocao=0, boca=4, nariz=-4, parpadoD=.45, parpadoI=.40, cenoD=-24, cenoI=-24, cabeza=(-9, 0, 0), torso=(-3, 0, 0), bizco=12); n3 = con(n2, cabeza=(-3, 0, 0), boca=1, torso=(0, 0, 0), parpadoD=.2, parpadoI=.15, bizco=16); A_ = con(n2, cabeza=(-25, 0, 0), torso=(-10, 0, 0), boca=25, nariz=-7, parpadoD=.92, parpadoI=.92, bizco=0, manoD=H_D((.420, 1.250, .400), (-.2, .8, .5), (-.2, -.3, .9), .2), manoI=H_I((.420, 1.250, .400), (-.2, .8, .5), (-.2, -.3, .9), .2), orejaD=(-14, 10, 0), orejaI=(-14, 24, -10), aro=(-8, 0, .02), gorro=(-20, 0))
    Z_ = LI(cadera=(0, -.150, -.070), giro=(10, 0, 0), torso=(20, 0, 0), cabeza=(31, 0, 0), boca=15, parpadoD=1, parpadoI=1, cenoD=4, cenoI=4, grune=(.4, .4), manoD=H_D((.520, .900, .150), (.2, -.5, .85), (-.6, 0, .2), .7), manoI=H_I((.520, .900, .150), (.2, -.5, .85), (-.6, 0, .2), .7), orejaD=(20, 34, 0), orejaI=(20, 40, -10), gola=.85, eriza=.9, aro=(10, 0, .16), gorro=(40, 0), colaF=(.6, 0, 0, .3), pieD=pie(.050, 0, .020, 0, 20), pieI=pie(-.050, 0, -.050, 0, -22))
    z2 = LI(cadera=(0, -.060, -.020), torso=(4, 0, 0), cabeza=(8, 0, 4), parpadoD=.70, parpadoI=.55, cejaD=.1, cejaI=.1, boca=3, gola=.35, eriza=.4, aro=(4, -6, .0)); mira = LI(cabeza=(-15, 6, -2), torso=(-3, 3, 0), **ASOMBRO, manoD=H_D((.300, 1.200, .630), (-.10, .10, .97), (0, .90, .42), .12, 'T', (1.0, -.8, -.4), .05), gola=.1, colaF=(.5, 0, 0, 0)); toma = LI(cadera=(0, -.030, 0), torso=(4, 4, 0), cabeza=(17, 14, 6), manoD=H_D((.250, 1.180, .640), (-.10, .10, .97), (0, .90, .42), .22, 'T', (1.0, -.8, -.4), .3), manoI=H_I((.030, 1.060, .600), (-.75, .15, .62), (0, 1, .10), .20, 'T', (1.0, -.8, -.4), .2), colaF=(.8, 0, 0, 0), **{**TIERNO, 'parpB': (.5, .5), 'pupila': 1.0})
    ab = LI(cadera=(0, -.022, 0), torso=(4, 0, 0), cabeza=(13, 0, 10), feliz=1.0, sonrie=(1, 1), rubor=.8, manoD=H_D((.085, 1.200, .490), (-.85, .45, -.10), (0, 0, -1), .55), manoI=H_I((.060, 1.120, .500), (-.85, .45, -.10), (0, 0, -1), .45), colaF=(.8, 0, 0, 0)); f = LI(torso=(-2, 0, 0), cabeza=(-6, 0, 0), manoD=H_D((.150, 1.170, .470), (-.70, .60, .0), (0, 0, -1), .7), **CALMA)
    def suma(p, t):
        k = tramo(t, 1.26, 1.98, .10, .12); w = math.sin(TAU*t*3.3); mas(p, giro=(0, 7*k*w, 4.5*k*w), cadera=(.026*k*w, 0, 0), torso=(0, -6*k*w, -3.5*k*w), cola=(0, 0, 26*k*math.sin(TAU*t*3.3 - 1)))                                                         # menea el traste antes de saltar
        k = tramo(t, 3.84, 4.28, .08, .08); mas(p, orejaD=(0, 0, 10*k*math.sin(TAU*t*7))); z = tramo(t, 5.96, 6.30, .15, .15); mas(p, respira=.8*z)
        k = campana(t, .42, .16); mas(p, orejaD=(0, 0, 30*k))
    X = PLU; return claves([(0, con(P0(), **QUIETA(k=0.0))), (.58, a), (.66, a2), (1.02, b), (1.36, c), (1.86, c), (1.98, D0), (X['zas1'], D1), (2.22, D2), (2.48, I0), (X['zas2'], I1), (2.78, I2), (2.96, va), (3.10, va), (3.28, m1), (3.40, m1), (3.58, m2), (3.68, m2), (3.80, q_), (3.92, n), (4.12, n), (4.32, n2), (4.46, n3), (4.68, A_), (4.75, A_), (4.83, Z_), (4.92, Z_), (5.14, z2), (5.36, mira), (5.72, mira), (5.92, toma), (6.26, toma), (6.46, ab), (6.74, ab), (6.92, f), (T_PLU - .07, con(P0(), **QUIETA())), (T_PLU, con(P0(), **QUIETA(k=0.0)))], suma=suma)
def fx_pluma(t, W, pos):
    X = PLU; d = {}; na, pa_ = NAR(W, pos), palma_c(W, pos, 'D', .035, .03); QN = W['Cabeza'] @ rx(math.radians(50)) @ ry(math.radians(90)); Mn = W['ManoD']; q = E_['e'].ma['D']; QP = np.column_stack([cruz(Mn @ q['n'], Mn @ q['a']), Mn @ q['n'], Mn @ q['a']])
    QF = lambda la: rz(math.radians(la)) @ rx(math.radians(52)) @ ry(math.radians(90)); esc = 1.0
    if t < X['zas1'] - .02: u = t/(X['zas1'] - .02); x, y, la = planea(u, .30*(1 - .45*u), 2.0, .4); c = curva([(0, V(.62, 3.15, .50)), (.34, V(.44, 2.62, .62)), (.72, V(.34, 2.02, .78)), (1, V(.26, 1.86, .84))], u) + V(x, y, 0); R_ = QF(la)
    elif t < X['nariz']: u = t; c = curva([(X['zas1'] - .02, V(.26, 1.90, .84)), (2.22, V(-.06, 2.22, .92)), (2.46, V(-.34, 2.10, .86)), (X['zas2'], V(-.20, 2.02, .82)), (2.80, V(.02, 2.66, .86)), (3.06, V(.10, 2.74, .80)), (3.36, V(-.12, 2.34, .74)), (3.60, V(.09, 2.00, .66)), (X['nariz'], na)], u); la = 150*math.sin(TAU*(u - 2.06)*1.5)*(1 - suave((u - 2.9)/.4)) + 30*math.sin(TAU*u*1.6)*(1 - suave((u - 3.5)/.28)); R_ = mezcla_giro(QF(la), QN, suave((t - 3.52)/.26))
    elif t < X['achis']: k = suave((t - 4.2)/.5); c = na + W['Cabeza'] @ V(0, .006*k*math.sin(TAU*t*11), .004); R_ = QN @ rz(math.radians(7*math.sin(TAU*t*1.3) + 5*k*math.sin(TAU*t*11)))
    elif t < X['palma']: u = t; n0 = fijo('na', t, X['achis'], na); c = curva([(X['achis'], n0), (4.92, V(.10, 1.86, 1.30)), (5.10, V(.30, 2.30, 1.36)), (5.34, V(.22, 2.20, 1.10)), (5.62, V(.44, 1.74, .86)), (X['palma'], pa_)], u); la = 200*math.sin(TAU*(u - 4.8)*1.6)*(1 - suave((u - 5.0)/.35)) + 26*math.sin(TAU*u*1.8)*(1 - suave((u - 5.60)/.26)); R_ = mezcla_giro(QF(la), QP, suave((t - 5.56)/.28))
    else: c, R_ = pa_, QP; esc = 1 - suave((t - 6.40)/.20)
    if esc > .01: d['PlumaO'] = (c, R_, 1.20*esc*min(1, t/.12))
    u = (t - X['achis'])/.42                                                                                            # el estornudo
    if 0 < u < 1:
        for i in range(3): g = (-.5, .05, .55)[i]; d[f'Gota{i}'] = (fijo(f'g{i}', t, X['achis'] + .012, en_cab(W, pos, 0, -.12, .48)) + V(g*.9*u, .10*u - .50*u*u + .06*(i == 1), .85*u), rz(-g) @ rx(-1.3), .42*nace(u, .15, .4))
    for i, t0 in enumerate((5.96, 6.10, 6.24)):                                                                       # brilla en su palma
        u = (t - t0)/.60
        if 0 < u < 1: g = 2.1*i; d[f'Destello{i}'] = (pa_ + V(.15*math.cos(g), .10 + .20*u, .10*math.sin(g)), rz(1.4*u + i), .72*nace(u, .25, .45))
    return d
T_ESTI = 3.60
def _estira():
    """Un bostezo enorme y un estirón hasta la punta de los dedos. Después se sacude entero, queda hecho un pompón y se va desinflando con toda dignidad."""
    P_ = lambda h, c, a, d, po=(1.0, -.5, -.3): h(c, d, a, 1.0, 'T', po); a = LI(cadera=(0, -.050, 0), torso=(7, 0, 0), cabeza=(8, 0, 0), manoD=puño('D', (.330, 1.330, .400), (-.2, .4, -.9), (-.1, .9, .2), 'T'), manoI=puño('I', (-.330, 1.330, .400), (.2, .4, -.9), (.1, .9, .2), 'T'), parpadoD=.7, parpadoI=.7, boca=10, cejaD=.1, cejaI=.1)
    g = LI(cadera=(0, .030, .040), giro=(-6, 0, 0), torso=(-19, 0, 0), cabeza=(-23, 0, 6), pieD=pie(.040, 0, .050, 24, 22), pieI=pie(-.040, 0, -.030, 24, -20), manoD=puño('D', (.600, 1.840, -.040), (-.2, .1, -.95), (.12, .97, .1), 'T', polo=(1.0, -.1, -.3)), manoI=puño('I', (-.640, 1.790, -.070), (.2, .1, -.95), (-.12, .97, .1), 'T', polo=(1.0, -.1, -.3)), parpadoD=1, parpadoI=1, boca=46, lengua=(.5, -.4), sonrie=(0, 0), gola=.22, orejaD=(-6, 30, 0), orejaI=(-6, 36, -8), colaF=(.25, 0, 0, .45), cola=(6, 0, 20), gorro=(-34, 0), aro=(-8, 0, .03))
    r = LI(cadera=(0, -.070, 0), torso=(8, 0, 0), cabeza=(10, 0, -4), parpadoD=.55, parpadoI=.65, sonrie=(.5, .5), boca=2); s1 = LI(cadera=(0, -.095, 0), torso=(12, 0, 0), cabeza=(12, 0, 0), parpadoD=1, parpadoI=1, gola=.7, eriza=.8, manoD=H_D((.480, .900, .230), (.1, -.7, .7), (-.7, 0, .3), .3), manoI=H_I((.480, .900, .230), (.1, -.7, .7), (-.7, 0, .3), .3)); s2 = LI(cadera=(0, -.030, 0), torso=(-2, 0, 0), cabeza=(-2, 0, 0), gola=1.0, eriza=1.0, bocao=.6, **{**ASOMBRO, 'pupila': .4, 'sonrie': (-.1, -.1)})
    f = LI(cadera=(0, -.010, 0), torso=(-2, 0, 0), cabeza=(-6, 0, 3), gola=.35, eriza=.2, **CALMA)
    def suma(p, t):
        k = tramo(t, 1.00, 1.78, .10, .10); w = math.sin(TAU*t*13); mas(p, manoD=mm(0, .010*k*w, 0), manoI=mm(0, -.010*k*w, 0), cabeza=(0, 0, 1.2*k*w), torso=(0, 0, .8*k*w)); q = tramo(t, 2.30, 2.84, .07, .10); w = math.sin(TAU*(t - 2.30)*6.6); w2 = math.sin(TAU*(t - 2.30)*6.6 - 1.1)
        mas(p, cabeza=(0, 26*q*w, 9*q*w2), torso=(0, 17*q*w2, 4*q*w), giro=(0, -9*q*w2, 0), cadera=(.016*q*w, 0, 0), cola=(0, 34*q*w2, 26*q*w), orejaD=(0, 16*q*abs(w), 14*q*w), orejaI=(0, 12*q*abs(w), -14*q*w), manoD=mm(.03*q*w, 0, .03*q*w2), manoI=mm(.03*q*w, 0, -.03*q*w2), aro=(5*q*w, 9*q*w2, .02*q), gorro=(9*q*w, 22*q*w2), bigoteD=(0, 10*q*w, 0), bigoteI=(0, -10*q*w, 0))
    return gesto([(.46, a), (.94, g), (1.80, con(g, cabeza=(-25, 0, -5))), (2.12, r), (2.28, s1), (2.80, s1), (2.92, s2), (3.10, s2), (3.32, f)], T_ESTI, suma=suma)

# ------------------------------------------------------------------------------ sentarse y dormir
T_SEN, T_SENL, T_PAR_, T_DUE, T_DOR, T_DES = 1.20, 5.0, 1.0, 2.80, 4.0, 1.30
BAJA = -.455                                                                                                            # cuánto baja la cadera al arrodillarse
def SEN(**k):
    """De rodillas, sentado en los talones, con las zarpas en la falda y la cola abrigándole las rodillas."""
    return LI(**{**dict(cadera=(0, BAJA, -.030), giro=(3, 0, 0), torso=(1, 0, 0), cabeza=(2, 0, 3), pieD=pie(-.030, 0, -.250, 80, 10), pieI=pie(.030, 0, -.250, 80, -10), manoD=H_D((.150, .930, .350), (-.45, -.20, .86), (0, -1, -.1), .22, 'T', (1.0, -.35, -.55), .2), manoI=H_I((.150, .930, .350), (-.45, -.20, .86), (0, -1, -.1), .22, 'T', (1.0, -.35, -.55), .2), sonrie=(.5, .3), colaF=(0, 0, 1, 0), tela=(.2, 86)), **k})
def _sienta():
    """Se apoya, baja una rodilla primero y la otra después, y se acomoda."""
    a = LI(cadera=(-.020, -.190, .010), giro=(9, 0, 0), torso=(12, 0, 0), cabeza=(6, 0, 0), pieD=pie(.030, 0, .080, 0, 16), pieI=pie(-.020, 0, -.200, 46, -12), manoD=H_D((.330, .960, .330), (-.1, -.4, .9), (0, -1, 0), .15), manoI=H_I((.420, .960, .300), (-.1, -.4, .9), (0, -1, 0), .15), colaF=(0, .4, .4, 0)); b = SEN(cadera=(0, BAJA + .070, -.010), giro=(8, 0, 0), torso=(8, 0, 0), cabeza=(8, 0, 0), pieD=pie(-.020, 0, -.120, 60, 12)); c = SEN(cadera=(0, BAJA - .022, -.030), torso=(5, 0, 0), cabeza=(6, 0, 2), parpadoD=.6, parpadoI=.6)
    return claves([(0, con(P0(), **QUIETA(k=0.0))), (.05, con(P0(), **QUIETA())), (.38, a), (.66, b), (.86, c), (1.02, SEN(cadera=(0, BAJA + .008, -.030))), (T_SEN, p_sentado(0.0))])
def fx_sienta(t, W, pos): return polvo(t, .84, V(0, .05, .10), 4, .55, .32, base=0, abre=.7)
def p_sentado(t):
    """Medita. Se le mueve la punta de la cola delante de las rodillas, la mira de reojo, le pone la zarpa encima, se le escapa, y vuelve a meditar como si no hubiera pasado nada."""
    T = T_SENL; b = aire(t, T/2); s = seno(t, T); p = SEN(); q = tramo(t, 1.30, 3.50, .35, .40); h = tramo(t, 2.05, 3.05, .26, .30); m1 = tramo(t, 2.30, 2.62, .05, .06)
    mas(p, torso=(-2.0*b + 8*q, 5*q, .8*s), cabeza=(-1.0*b + 17*q, 24*q - 6*campana(t, 3.80, .35), 2*s), respira=1.2*b, mirada=(3*q, -3*q), pupila=.95*q, parpadoD=.75*parpadeo(t, .75, 4.55) - .08*q, parpadoI=.75*parpadeo(t, .75, 4.55) - .08*q, cejaD=.12*q, cejaI=.12*q, cola=(0, 0, 24*math.sin(TAU*(t - 1.0)*1.6)*tramo(t, 1.0, 2.24, .1, .06) + 34*campana(t, 2.74, .22) + 14*campana(t, 4.2, .35)), orejaD=(0, 0, 24*campana(t, 1.22, .15)))
    p['manoD'][:] = mezcla_mano(p['manoD'], H_D((.380, .860 - .060*m1, .600), (.05, -.35 - .2*m1, .90), (.05, -1, .1), .18, 'T', (1.0, -.3, -.5), .1), h)
    r = tramo(t, 3.40, 4.90, .25, .35); p['sereno'][0] = r; mas(p, sonrie=(.1*r, .15*r), cabeza=(-5*r, 0, 0)); return p
def _para():
    a = SEN(cadera=(0, -.330, .020), giro=(14, 0, 0), torso=(20, 0, 0), cabeza=(0, 0, 0), pieD=pie(.030, 0, .110, 0, 20), pieI=pie(0, 0, -.200, 60, -10), manoD=H_D((.300, .940, .360), (-.2, -.5, .8), (0, -1, 0), .15), colaF=(0, .2, .4, 0)); b = LI(cadera=(0, -.110, .010), giro=(8, 0, 0), torso=(12, 0, 0), pieI=pie(-.02, 0, -.060, 10, -18), manoI=H_I((.560, 1.000, .250), (0, .2, .95), (-1, 0, 0), .5)); c = con(P0(), cadera=(0, .010, 0), torso=(-4, 0, -2), **QUIETA())
    return claves([(0, p_sentado(0.0)), (.28, a), (.54, b), (.76, c), (.92, con(P0(), **QUIETA())), (T_PAR_, con(P0(), **QUIETA(k=0.0)))])
def DOR(**k): return SEN(**{**dict(torso=(15, -3, 4), cabeza=(19, -13, 21), sereno=1.0, sonrie=(.5, .5), rubor=.5, boca=1, manoD=H_D((.200, .950, .620), (-.80, .52, .20), (-.10, .20, -1), .45, 'T', (1.0, -.75, -.25), .2), manoI=H_I((.310, 1.070, .620), (-.62, .74, .20), (-.35, .15, -1), .45, 'T', (1.0, -.75, -.25), .2), orejaD=(6, 14, 0), orejaI=(6, 30, -12), llama=.28, aro=(8, 10, -.01), gorro=(16, 12)), **ABRAZO, **k})
def _duerme():
    """Bosteza, cabecea, se despabila de golpe y no hay caso: se abraza a la cola y se duerme."""
    a = SEN(cabeza=(-14, 0, 4), torso=(-6, 0, 0), boca=38, lengua=(.4, -.3), parpadoD=1, parpadoI=1, orejaD=(-4, 28, 0), orejaI=(-4, 36, -8), manoD=H_D((.150, 1.560, .560), (-.75, .60, .1), (0, 0, 1), .15, 'C', (1.0, -.8, -.2))); b = SEN(cabeza=(20, -4, 9), torso=(9, 0, 3), parpadoD=.92, parpadoI=.94); c = SEN(cabeza=(1, 4, 2), parpadoD=.02, parpadoI=.02, cejaD=.12, cejaI=.12, pupila=.4); d = SEN(cabeza=(12, 10, 4), torso=(5, 6, 0), parpadoD=.66, parpadoI=.74, manoD=H_D((.420, .880, .420), (-.2, -.1, .95), (-.8, .4, 0), .2), **{**ABRAZO, 'abraza': .35}); e_ = DOR(sereno=0.0, parpadoD=.85, parpadoI=.90, cabeza=(8, -10, 14), torso=(8, -3, 3))
    return claves([(0, p_sentado(0.0)), (.42, a), (.78, a), (1.14, b), (1.30, c), (1.48, c), (1.80, d), (2.24, e_), (T_DUE, p_dormido(0.0))])
def p_dormido(t): T = T_DOR; b = aire(t, T/2, .45); p = DOR(); mas(p, torso=(-3.5*b, 0, 0), cabeza=(-2.2*b, 0, 1.2*b), respira=2.4*b, boca=3*b, orejaD=(0, 0, 24*campana(t, 2.6, .14)), cola=(0, 0, 12*campana(t, 3.2, .3)), gola=.03*b, manoD=mm(0, .010*b, .012*b), manoI=mm(0, .010*b, .012*b), llama=.05*b); return p
def fx_dormido(t, W, pos): return {f'Zeta{i}': (en_cab(W, pos, .36, .24, .24) + V(.30*u + .07*math.sin(TAU*u), .85*u, .08), rz(-.35*math.sin(TAU*u)), nace(u, .2, .4)*(1.1 + 1.4*u)) for i in range(3) for u in ((t/T_DOR*2 + i/3) % 1.0,)}
def _despierta():
    """Lo despiertan: se le para todo el pelo y la aureola pega un salto. En un segundo está otra vez meditando, como si hubiera estado despierto todo el rato."""
    z = SEN(raiz=(0, .045, 0), cadera=(0, BAJA + .06, -.030), torso=(-5, 0, 0), cabeza=(-9, 10, 0), **{**ASOMBRO, 'pupila': .02}, gola=.85, eriza=1.0, boca=16, orejaD=(-10, -4, 0), orejaI=(-10, 0, 0), aro=(-6, 0, .20), gorro=(-40, 0), llama=1.8, colaF=(.3, 0, .7, 0), manoD=H_D((.480, 1.250, .380), (.3, .75, .5), (0, -.2, 1), .0), manoI=H_I((.480, 1.250, .380), (.3, .75, .5), (0, -.2, 1), .0)); y = con(z, raiz=(0, 0, 0), cadera=(0, BAJA, -.030), aro=(5, 8, .0), gorro=(16, 0), cabeza=(-4, -14, 0), boca=5, gola=.6)
    return claves([(0, p_dormido(0.0)), (.10, z), (.18, z), (.32, y), (.52, y), (.86, SEN(cabeza=(-7, 0, 2), gola=.1, **CALMA)), (1.08, SEN(cabeza=(-6, 0, 2), **CALMA)), (T_DES, p_sentado(0.0))])

# ------------------------------------------------------------------------------ la de cada clase
T_REZ = 5.80
REZ = dict(apaga=1.35, prende=2.78, sopla=3.42, llega=3.92)
def VELA(W, pos): return en_cab(W, pos, -.035, .445, .366)                                                                 # el pabilo de la vela de adelante
def _reza():
    """Reza, y se le apaga una vela. Abre un ojo. Suspira, le pide un poco de luz a la estrella del cayado, la sopla desde la zarpa y la llamita vuelve sola a su lugar. Sigue rezando."""
    RZ = lambda y=0.0: H_D((.050, 1.345 + y, .500), (-.06, 1, .06), (-1, 0, -.05), .04, 'T', (1.0, -.75, -.20), .1); a = con(cadera=(0, -.030, 0), torso=(5, 0, 0), cabeza=(11, 0, 0), manoD=RZ(), orejaD=(4, 6, 0), **CALMA)
    b = con(a, sereno=0.0, parpadoD=1.0, parpadoI=.02, cejaI=.22, mirada=(0, 7), cabeza=(6, 0, -3), sonrie=(0, 0)); c = con(a, sereno=0.0, parpadoD=.06, parpadoI=.02, cejaD=.18, cejaI=.18, pupila=.3, mirada=(0, 6), cabeza=(-15, 0, -2), torso=(-3, 0, 0), sonrie=(-.2, -.2), boca=2); d = con(c, parpadoD=.58, parpadoI=.58, cejaD=0, cejaI=0, cabeza=(3, -8, 5), torso=(7, -4, 0), mirada=(0, 0), sonrie=(-.5, -.5), orejaD=(10, 16, 0), manoD=H_D((.260, 1.180, .470), (-.3, .6, .7), (-.5, -.5, .3), .3))
    e_ = con(cadera=(0, -.040, 0), giro=(2, -6, 0), torso=(5, -10, 0), cabeza=(3, -14, 4), parpadoD=.22, parpadoI=.22, manoD=H_D((.045, 1.560, .700), (-.62, .62, .45), (-.45, -.20, -.85), .30, 'T', (1.0, -.65, -.30), .2), **B_((.470, .985, .340), (-.30, .94, .20), 0, (.85, 0, .5)), sonrie=(.1, .1), llama=1.3)
    g = con(cadera=(0, -.030, 0), torso=(5, 4, 0), cabeza=(15, 8, 4), manoD=H_D((.150, 1.300, .620), (-.25, .15, .95), (0, .97, .20), .18, 'T', (1.0, -.8, -.4), .1), parpadoD=.06, parpadoI=.06, cenoD=-36, cenoI=-36, cejaD=.08, cejaI=.08, pupila=.9, sonrie=(.7, .7)); h = con(g, torso=(-5, 4, 0), cabeza=(-4, 6, 0), boca=3, respira=1.6, parpadoD=.5, parpadoI=.5); s_ = con(g, torso=(11, 2, 0), cabeza=(8, 4, 0), bocao=1.0, sonrie=(0, 0), respira=-.4, parpadoD=.62, parpadoI=.62, bigoteD=(0, 14, 0), bigoteI=(0, 14, 0))
    m_ = con(g, torso=(-3, 0, 0), cabeza=(-17, 0, 0), bizco=8, mirada=(0, 9), parpadoD=-.02, parpadoI=-.02, cejaD=.2, cejaI=.2, pupila=1.0, sonrie=(.3, .3), manoD=H_D((.230, 1.220, .560), (-.25, .15, .95), (0, .97, .20), .18, 'T', (1.0, -.8, -.4), .1)); o_ = con(m_, bizco=0, mirada=(0, 0), cabeza=(-8, 0, -6), sonrie=(1, .8), parpB=(.6, .6), parpadoD=.15, parpadoI=.15); y = con(o_, cabeza=(9, 14, 4), torso=(4, 4, 0), sonrie=(-.6, -.6), grune=(.5, .5), cenoD=-62, cenoI=-62, parpadoD=.42, parpadoI=.42, cejaD=.03, cejaI=.03, parpB=(.5, .5), manoD=H_D((.350, 1.260, .500), (-.1, .75, .65), (-.2, .3, -.9), .1))
    def suma(p, t):
        for a0, b0 in ((.50, 1.34), (4.98, 5.44)): k = tramo(t, a0, b0, .08, .08); mas(p, boca=2.6*k*abs(math.sin(TAU*t*3.1)), sonrie=(.15*k*math.sin(TAU*t*3.1), .15*k*math.sin(TAU*t*3.1)))                                  # murmura
        p['apaga'][0] = ps(t, REZ['apaga'], REZ['apaga'] + .06)*(1 - ps(t, REZ['llega'], REZ['llega'] + .10)); k = campana(t, 2.30, .30); mas(p, respira=2.0*k, torso=(-4*k, 0, 0)); k = tramo(t, 4.34, 4.76, .06, .08); w = math.sin(TAU*t*9); mas(p, manoD=(.040*k*w, .012*k*w, 0, *[0]*14), boca=4*k)          # ¡ay!, quemaba
        p['llama'][0] += .8*campana(t, REZ['prende'], .22)
    return claves([(0, P0()), (.44, a), (1.40, a), (1.60, b), (1.86, b), (2.04, c), (2.22, c), (2.42, d), (2.72, e_), (2.84, e_), (3.10, g), (3.24, h), (3.40, h), (3.50, s_), (3.64, s_), (3.80, m_), (3.98, m_), (4.14, o_), (4.28, o_), (4.42, y), (4.70, y), (4.96, a), (5.44, a), (T_REZ, P0())], suma=suma)
def fx_reza(t, W, pos):
    X = REZ; d = {}; v = VELA(W, pos)
    for i in range(3):                                                                                                  # el hilito de humo de la vela apagada
        u = (t - X['apaga'] - .05 - .24*i)/.95
        if 0 < u < 1: d[f'Polvo{i}'] = (v + V(.035*math.sin(7*u + 2*i), .02 + .34*u, .02*math.cos(6*u + i)), eje_giro(V(.3, 1, .2), 3*u + i), (.26 + .46*u)*nace(u, .12, .55))
    if X['prende'] - .10 < t < X['llega'] + .04:
        pa_ = palma_c(W, pos, 'D', .030, .05); es = foco(W, pos); k = ps(t, X['prende'] - .04, X['prende'] + .10)
        if t < X['sopla'] + .06: x = mz(es, pa_, k); e_ = .55*ps(t, X['prende'] - .10, X['prende'] + .06)*(1 + .10*math.sin(TAU*t*7))
        else: u = (t - X['sopla'] - .06)/(X['llega'] - X['sopla'] - .06); x0 = fijo('ll', t, X['sopla'] + .075, pa_); x = curva([(0, x0), (.34, x0 + V(.02, .10, .34)), (.70, V(-.02, 2.42, .72)), (1, v)], suave(u)*.35 + u*.65); e_ = .62*(1 + .12*math.sin(TAU*t*8)) if u < 1 else .62
        d['Llamita'] = (x, I3 if t < X['sopla'] + .06 else lleva(Y1, uni(V(0, 1, 0) + V(0, 0, -.5)*math.sin(math.pi*min(1, u)))), max(.002, e_*(1 - ps(t, X['llega'], X['llega'] + .04))))
    for i, (t0, c) in enumerate(((X['prende'] - .02, foco(W, pos)), (X['llega'], v + V(0, .06, 0)))):
        u = (t - t0)/.44
        if 0 < u < 1: d[f'Destello{i}'] = (c, rz(1.5*u + i), 1.3*nace(u, .22, .55))
    return d

T_PEZ = 6.90
PEZ = dict(toma=.40, dibuja=1.02, fin=2.42, ojo=2.62, vive=3.00, frente=4.72, come=5.22, hipo=5.98, guarda=6.46)
F0, KF = V(.500, 1.480, .800), 1.25                                                                                       # dónde lo dibuja y de qué porte
PLUMON = V(0, .87, -.49)                                                                                                  # hacia dónde sale el plumero mientras escribe
def ESCRIBE(tip, **k): c = np.array(tip, float) + PLUMON*.105; return dict(manoD=palma('D', c, (-.25, .45, .86), (-.97, -.12, -.22), .78, 'R', polo=(1.0, -.65, -.35), pulgar=.8))
def _nada(t):
    """El pez ya vivo: (centro, hacia dónde va). Da una vuelta por detrás del sombrero y vuelve a pasarle por delante de la nariz."""
    X = PEZ; P = [(X['vive'], F0), (3.18, F0 + V(.10, .03, .0)), (3.50, V(.92, 1.72, .36)), (3.84, V(.70, 2.02, -.60)), (4.12, V(-.20, 2.34, -.86)), (4.40, V(-.95, 2.44, .02)), (4.62, V(-.62, 2.04, .92)), (X['frente'] + .06, V(-.10, 1.66, 1.12)), (X['come'], V(.02, 1.600, 1.060))]; c = curva(P, t); g = curva(P, t + .03) - curva(P, t - .03); return c, g
def _pez():
    """Toma la pluma del sombrero, le chupa la punta y dibuja un pez en el aire. Le queda tan bien que se va nadando. Lo sigue con los ojos, menea el traste y... ¡ñam! Le da hipo de luz."""
    X = PEZ; Q0 = dict(QUIETA(k=0.0)); a = con(P0(), torso=(-2, 6, 0), cabeza=(2, 10, 4), manoD=H_D((.350, 2.030, .080), (-.35, .85, -.30), (-.7, 0, .3), .40, 'C', (1.0, -.2, -.3), .5), sonrie=(.6, .6), mirada=(6, 6)); a2 = con(a, manoD=H_D((.350, 2.020, .080), (-.35, .85, -.30), (-.7, 0, .3), .85, 'C', (1.0, -.2, -.3), .8))
    l = con(torso=(3, 2, 0), cabeza=(8, 6, 3), boca=7, lengua=(.75, -.1), parpadoD=.55, parpadoI=.45, bizco=9, manoD=palma('D', (.130, 1.690, .640), (-.45, .35, .80), (-.80, -.30, -.20), .80, 'C', polo=(1.0, -.85, -.1), pulgar=.8), sonrie=(.4, .4)); MI = dict(cadera=(.010, -.030, .010), giro=(1, 8, 0), torso=(5, 9, -3), cabeza=(3, 22, 5), pupila=.7, sonrie=(.8, .4), parpadoD=.12, parpadoI=.20, cejaD=.10, lengua=(.45, .3), boca=2)
    w0 = con(**MI, **ESCRIBE(F0 + _pez_(0.0)*KF + V(0, .05, -.06))); w1 = con(**MI, **ESCRIBE(F0 + _pez_(1.0)*KF)); o_ = con(**{**MI, 'cabeza': (1, 24, 6), 'lengua': (0, 0), 'boca': 0}, **ESCRIBE(F0 + V(.135, .040, 0)*KF)); o0 = con(o_, **ESCRIBE(F0 + V(.135, .040, -.12)*KF)); BAJO = H_D((.440, 1.000, .400), (-.2, .3, .9), (-.9, 0, .2), .80, 'T', (1.0, -.6, -.5), .8)
    ad = con(cadera=(-.012, -.010, -.020), torso=(-5, 6, 2), cabeza=(-4, 20, -9), manoD=BAJO, **{**CONTENTO, 'pupila': .8}); vi = con(cadera=(0, -.020, -.030), torso=(-6, 6, 0), cabeza=(-6, 26, 0), manoD=BAJO, **ASOMBRO, boca=5); s1 = con(vi, cabeza=(-9, 62, 0), torso=(-3, 22, 0), giro=(0, 8, 0)); s2 = con(vi, cabeza=(-22, 12, 0), torso=(-9, 6, 0)); s3 = con(vi, cabeza=(-20, -52, 0), torso=(-5, -16, 0), giro=(0, -6, 0)); s4 = con(vi, cabeza=(-6, -26, 0), torso=(0, -8, 0))
    ag = con(cadera=(0, -.170, -.050), giro=(12, 0, 0), torso=(12, 0, 0), cabeza=(-1, -4, 0), manoD=BAJO, bizco=6, **ASOMBRO, pieD=pie(.060, 0, .060, 8, 22), pieI=pie(-.060, 0, -.050, 8, -22), colaF=(0, .75, 0, .1), orejaD=(8, 14, 6), orejaI=(8, 30, -12)); ab = con(ag, cadera=(0, -.090, .050), giro=(8, 0, 0), torso=(8, 0, 0), cabeza=(-14, 0, 0), boca=34, asoma=(.050, .010), parpadoD=.05, parpadoI=.05, bizco=10); na = con(ag, cadera=(0, -.110, .070), torso=(16, 0, 0), cabeza=(6, 0, 0), boca=0, asoma=(.070, 0), parpadoD=1, parpadoI=1, parpB=(.6, .6), sonrie=(1, 1), bizco=0)
    ma = con(cadera=(0, -.020, 0), torso=(-1, 0, 0), cabeza=(-3, 0, 6), feliz=1.0, sonrie=(1, 1), rubor=.6, manoD=BAJO, colaF=(.7, 0, 0, 0)); hi = con(ma, feliz=0.0, rubor=.9, cabeza=(-9, 0, 0), torso=(-6, 0, 0), **{**ASOMBRO, 'pupila': .1}, bocao=.8, orejaD=(-8, 14, 0), orejaI=(-8, 26, -8)); gu = con(torso=(-2, 6, 0), cabeza=(2, 10, 4), manoD=H_D((.350, 2.020, .080), (-.35, .85, -.30), (-.7, 0, .3), .85, 'C', (1.0, -.2, -.3), .8), **CALMA); g2 = con(gu, manoD=H_D((.390, 1.960, .120), (-.35, .85, -.30), (-.7, 0, .3), .2, 'C', (1.0, -.2, -.3), .2))
    def suma(p, t):
        p['pluma'][0] = ps(t, X['toma'], X['toma'] + .02)*(1 - ps(t, X['guarda'], X['guarda'] + .02))
        if X['dibuja'] <= t <= X['fin']: u = (t - X['dibuja'])/(X['fin'] - X['dibuja']); p['manoD'][:] = np.array(ESCRIBE(F0 + _pez_(u)*KF)['manoD'], float); q = _pez_(u); mas(p, cabeza=(-8*q[1]/.12*.5, 5*q[0]/.3, 0), torso=(0, 2.5*q[0]/.3, 0))
        k = tramo(t, 4.78, 5.10, .06, .06); w = math.sin(TAU*t*3.6); mas(p, giro=(0, 7*k*w, 4*k*w), cadera=(.024*k*w, 0, 0), torso=(0, -6*k*w, -3*k*w)); k = tramo(t, 5.38, 5.86, .06, .06); mas(p, boca=5*k*abs(math.sin(TAU*t*2.6)), cabeza=(2.4*k*math.sin(TAU*t*5.2), 0, 0), bigoteD=(0, 0, 9*k*math.sin(TAU*t*5.2)), bigoteI=(0, 0, 9*k*math.sin(TAU*t*5.2)))                                        # mastica
        k = campana(t, X['hipo'] + .02, .10); mas(p, cadera=(0, .030*k, 0), gola=.4*k, gorro=(-20*k, 0), llama=.9*k)
    return claves([(0, P0()), (.32, a), (.42, a2), (.72, l), (.86, l), (1.00, w0), (X['dibuja'] + .04, w0), (X['fin'], w1), (2.54, o0), (X['ojo'], o_), (2.68, o_), (2.84, ad), (2.98, ad), (3.10, vi), (3.24, vi), (3.60, s1), (3.98, s2), (4.36, s3), (4.60, s4), (4.76, ag), (5.06, ag), (5.17, ab), (5.24, na), (5.36, na), (5.50, ma), (5.90, ma), (6.00, hi), (6.16, hi), (6.42, gu), (6.50, gu), (6.60, g2), (T_PEZ, P0())], suma=suma)
def _pez_(u): return G.pez(u)
def fx_pez(t, W, pos):
    X = PEZ; d = {}; N = G.PEZ_N
    if X['toma'] < t < X['guarda']:
        c, R_ = en_mano(W, pos, 'D', .215, .0); d['PlumaO'] = (c, R_, 1.55)
    if t < X['come'] + .02:
        vivo = suave((t - X['vive'])/.25); c, g = _nada(max(t, X['vive'])); R_ = I3
        if vivo > 0:
            h = uni(V(g[0], .75*g[1], g[2])) if np.linalg.norm(g) > 1e-4 else V(1, 0, 0); Rv = np.column_stack([h, uni(Y1 - h*h[1]), cruz(h, uni(Y1 - h*h[1]))]); fr = suave((t - X['frente'] + .14)/.20); Rv = mezcla_giro(Rv, ry(math.radians(-24)), fr); R_ = mezcla_giro(I3, Rv, vivo)
        ul = (t - X['dibuja'])/(X['fin'] - X['dibuja'])*N; tam = KF*(1 - .10*vivo)*(1 - ps(t, X['come'] - .03, X['come'] + .015)); te = math.sin(TAU*t*9)*.012*tramo(t, X['ojo'], X['vive'] + .1, .05, .1)
        def onda(q): a = vivo*.085*max(0.0, .26 - q[0])*math.sin(9*q[0] + TAU*t*3.4)/.56; return V(q[0], q[1], q[2] + a*1.9)
        for i in range(N):
            k = min(1.0, max(0.0, (ul - i - .15)/.6))
            if k <= 0: continue
            q, q0, q1 = _pez_((i + .5)/N), _pez_((i + .05)/N), _pez_((i + .95)/N); d[f'Trazo{i}'] = (c + R_ @ (onda(q)*tam) + V(te, 0, 0), R_ @ lleva(uni(q1 - q0), uni(onda(q1) - onda(q0))), max(.002, tam*suave(k)))
        k = ps(t, X['ojo'] - .01, X['ojo'] + .05)
        if k > 0: d['TrazoO'] = (c + R_ @ (onda(V(.135, .035, 0))*tam) + V(te, 0, 0), R_, max(.002, tam*k*(1 + .9*campana(t, X['ojo'] + .05, .08))*(1 - .85*campana(t, 3.42, .05) - .85*campana(t, 4.92, .05))))
    b = en_cab(W, pos, 0, -.10, .47)
    for i in range(6):                                                                                                  # ¡ñam!
        u = (t - X['come'])/.55; g = TAU*i/6 + .4
        if 0 < u < 1: q = 1 - (1 - u)**2; d[f'Estrella{i}'] = (fijo(f'ny{i}', t, X['come'] + .02, b) + V(.42*math.cos(g)*q, .34*math.sin(g)*q + .05, .14*q), rz(2*u + g), .62*nace(u, .15, .5))
    for i in range(2):                                                                                                  # el hipo
        u = (t - X['hipo'] - .13*i)/.60
        if 0 < u < 1: d[f'Destello{i}'] = (fijo(f'hi{i}', t, X['hipo'] + .13*i + .02, b) + V(.10*(i*2 - 1)*u, .42*u, .10 + .08*u), rz(1.6*u + i), (1.0 - .3*i)*nace(u, .20, .5))
    u = (t - X['ojo'])/.34
    if 0 < u < 1: d['Destello2'] = (F0 + V(.135, .040, .03)*KF, rz(1.2*u), .9*nace(u, .2, .6))
    return d

T_HAL = 7.00
HAL = dict(silba=.52, viene=.80, posa=2.10, mimo=3.05, lanza=4.36, suelta=4.92, atrapa=5.92)
BRAZO = lambda y=0.0, x=0.0, z=0.0: puño('D', (.560 + x, 1.330 + y, .420 + z), (-.10, .97, .15), (-.55, .10, .82), 'R', polo=(1.0, -.75, -.30))                                                     # el guante en alto, para que se pose
def PERCHA(W, pos): e = E_['e']; return palma_c(W, pos, 'D', 0, 0) + V(0, .100, .0)
def _halcon():
    """Levanta el guante y silba. Su halcón llega de atrás, frena a aletazos y se posa; se saludan frente con frente. Lo lanza de vuelta al cielo, y de paso se le cae una pluma... que él no agarró."""
    X = HAL; a = con(torso=(-3, 5, 0), cabeza=(-6, 12, 0), manoD=BRAZO(-.02), parpadoD=.16, parpadoI=.16); si = con(a, torso=(-6, 5, 0), cabeza=(-11, 16, 0), bocao=1.0, sonrie=(0, 0), respira=-.3, parpadoD=.48, parpadoI=.48, bigoteD=(0, 14, 0), bigoteI=(0, 14, 0)); si0 = con(a, torso=(-8, 4, 0), cabeza=(-6, 12, 0), respira=1.7, boca=3); m1 = con(a, cabeza=(-17, 34, 0), mirada=(6, 4), pupila=.5, cejaD=.1, cejaI=.1, orejaD=(-4, 0, 14)); m2 = con(m1, cabeza=(-13, 44, 0), sonrie=(.6, .6))
    po = con(cadera=(.022, -.062, 0), giro=(0, 4, -2), torso=(3, 8, -5), cabeza=(0, 32, -5), manoD=BRAZO(-.120), parpadoD=.55, parpadoI=.55, sonrie=(.6, .6)); q = con(cadera=(.012, -.022, 0), torso=(-1, 8, -2), cabeza=(-5, 36, -4), manoD=BRAZO(-.010), **{**CONTENTO, 'pupila': .7}); mi = con(cadera=(.018, -.030, 0), torso=(4, 14, -4), cabeza=(5, 40, -13), manoD=BRAZO(.050, -.120, -.030), feliz=1.0, sonrie=(1, 1), rubor=.7, orejaD=(4, 18, 0), orejaI=(4, 24, -10))
    ca = con(cadera=(.010, -.130, 0), giro=(5, 4, 0), torso=(9, 6, -3), cabeza=(-4, 28, -2), manoD=BRAZO(-.300, .02, .02), parpadoD=.2, parpadoI=.2, sonrie=(.6, .4)); la = con(cadera=(.010, .030, .010), giro=(-3, 0, 0), torso=(-9, 0, -4), cabeza=(-24, 8, 0), manoD=BRAZO(.420, .04, .06), boca=6, sonrie=(.8, .8), cejaD=.1, cejaI=.1, pieD=pie(.02, 0, .02, 20, 18), pieI=pie(-.02, 0, -.02, 20, -18)); mr = con(la, cadera=(0, -.010, 0), torso=(-5, 0, 0), cabeza=(-27, -12, 0), manoD=H_D((.520, 1.560, .260), (.20, .97, .1), (0, .1, 1), .15), boca=0, pieD=pie(.020, 0, .060, 0, 18), pieI=pie(-.012, 0, -.030, 0, -20))
    v = con(cadera=(0, -.015, 0), torso=(-4, 2, 0), cabeza=(-19, 6, 0), manoD=H_D((.480, 1.280, .380), (-.05, .85, .50), (-.2, .3, -.9), .2), **ASOMBRO); at0 = con(v, cadera=(0, -.070, 0), torso=(3, 6, 0), cabeza=(-11, 6, 0), manoD=H_D((.480, 1.120, .400), (-.1, .7, .7), (-.3, 0, .9), .05)); at = con(v, cadera=(0, .010, 0), torso=(-4, -2, 0), cabeza=(-6, 6, 0), manoD=H_D((.190, 1.560, .640), (-.45, .80, .35), (-.5, -.3, -.8), .95)); es = con(cadera=(0, -.020, 0), torso=(3, -8, 0), cabeza=(2, -26, 0), mirada=(-7, 0), pupila=.2, cejaD=.12, cejaI=.12, parpadoD=.02, parpadoI=.02, sonrie=(.1, .1), manoD=H_D((.300, .980, -.260), (-.75, .1, -.4), (0, .1, 1), .85, 'T', (1.0, -.1, -.9))); es2 = con(es, cabeza=(0, 20, 0), mirada=(6, 0)); f = con(es, cabeza=(-5, 0, 2), torso=(-2, 0, 0), mirada=(0, 0), **CALMA)
    def suma(p, t):
        k = tramo(t, 2.12, 2.62, .02, .30); w = math.sin(TAU*(t - 2.12)*3.0)*k; mas(p, manoD=mm(0, .022*w, 0)); k = tramo(t, X['mimo'] - .10, 3.70, .15, .15); mas(p, cabeza=(0, 0, 3.0*k*math.sin(TAU*t*1.5)), respira=.8*k*math.sin(TAU*t*9)); k = campana(t, .62, .34); mas(p, orejaD=(0, 0, 10*k))
        if t > X['atrapa']: p['orejaI'][2] += 14*campana(t, 6.30, .14)
    return claves([(0, P0()), (.30, a), (.46, si0), (.58, si), (.96, si), (1.12, m1), (1.60, m1), (1.94, m2), (X['posa'] + .07, po), (2.42, q), (2.84, q), (X['mimo'], mi), (3.64, mi), (3.90, q), (4.02, q), (4.22, ca), (X['lanza'], la), (4.58, mr), (4.92, mr), (5.16, v), (5.62, v), (5.78, at0), (X['atrapa'], at), (5.99, at), (6.20, es), (6.34, es), (6.50, es2), (6.66, f), (T_HAL, P0())], suma=suma)
def _ave(t, W, pos):
    """El halcón: (lugar, giro, aleteo en grados, qué modelo)."""
    X = HAL; pe = PERCHA(W, pos); mira = uni(V(-.35, 0, .94))
    if t < X['posa']:
        P = [(X['viene'], V(3.60, 4.70, -4.20)), (1.20, V(2.30, 3.20, -1.70)), (1.52, V(1.52, 2.20, .10)), (1.76, V(1.14, 1.72, .62)), (1.94, V(.84, 1.80, .56)), (X['posa'], pe + V(0, .16, 0))]; c, g = curva(P, t), curva(P, min(X['posa'], t + .02)) - curva(P, t - .02); fr = suave((t - 1.66)/.34); d = uni(mz(uni(g), uni(mira + V(0, .55, 0)), fr)); al = mz(20*math.sin(TAU*t*3.4) if t < 1.36 else 6, 0, 0) if t < 1.62 else 48*math.sin(TAU*(t - 1.62)*6.2) + 14; la_ = -26*(1 - fr)*campana(t, 1.50, .45); return c, d, la_, al, 'Vuela'
    if t < X['lanza'] - .02: k = tramo(t, X['mimo'] - .12, 3.68, .18, .18); g = 24*tramo(t, 2.50, 2.86, .06, .06) - 62*k; return pe, eje_giro(Y1, math.radians(g)) @ mira, -13*k + 7*campana(t, X['posa'] + .10, .12), 0.0, 'Posado'
    P = [(X['lanza'] - .02, fijo('ha', t, X['lanza'], pe + V(0, .16, 0))), (4.62, V(.70, 2.55, .95)), (4.92, V(.10, 3.30, .85)), (5.30, V(-1.30, 4.60, -.40)), (5.90, V(-3.20, 7.00, -3.60)), (6.30, V(-4.6, 9.0, -6.6))]; c, g = curva(P, t), curva(P, t + .02) - curva(P, max(X['lanza'] - .02, t - .02)); d = uni(mz(uni(mira + V(0, .8, 0)), uni(g), suave((t - X['lanza'])/.18))); return c, d, 24*campana(t, 5.0, .4), 46*math.sin(TAU*(t - X['lanza'])*5.0) + 8 if t < 5.2 else 22*math.sin(TAU*(t - X['lanza'])*4.0) + 6, 'Vuela'
def fx_halcon(t, W, pos):
    X = HAL; d = {}
    if X['viene'] < t < 6.28:
        c, di, la_, al, mo = _ave(t, W, pos); up = uni(Y1 - di*di[1]) if abs(di[1]) < .96 else V(0, 0, -1); R_ = np.column_stack([cruz(up, di), up, di]) @ rz(math.radians(la_)); k = ps(t, X['viene'], X['viene'] + .1)*(1 - ps(t, 6.1, 6.27))
        if mo == 'Posado': d['Posado'] = (c, R_, k)
        else:
            d['Vuela'] = (c, R_, k)
            for l, sg in (('D', 1), ('I', -1)): d['Vuela' + l] = (c + R_ @ (V(sg*.066, .022, .055)*k), R_ @ rz(math.radians(sg*al)), k)
    for i in range(2):                                                                                                  # el silbido
        u = (t - .56 - .20*i)/.62
        if 0 < u < 1: d[f'Nota{i}'] = (en_cab(W, pos, .10, -.06, .52) + V(.34*u, .30*u + .04*math.sin(9*u), .16*u), rz(-.3*math.sin(6*u)), .85*nace(u, .2, .4))
    d.update(corazones(t, X['mimo'] + .12, en_cab(W, pos, .30, .42, .12), 2, .95, .80))
    if X['suelta'] < t < 6.24:                                                                                          # la pluma que se le cae
        pa_ = palma_c(W, pos, 'D', .035, .03); T0, T1 = X['suelta'], X['atrapa']; u = (t - T0)/(T1 - T0); fi = en_mano(W, pos, 'D', .03)
        if u < 1: x, y, la_ = planea(u, .26*(1 - .4*u), 1.6, 0.0); c = curva([(0, V(.10, 3.24, .82)), (.4, V(.26, 2.56, .78)), (.8, V(.20, 1.86, .74)), (1, pa_)], u) + V(x, y, 0)*(1 - suave((u - .8)/.2)); R_ = mezcla_giro(rz(math.radians(la_)) @ rx(math.radians(52)) @ ry(math.radians(90)), fi[1], suave((u - .86)/.14))
        else: c, R_ = fi
        d['PlumaO'] = (c, R_, 1.15*min(1, (t - T0)/.08)*(1 - ps(t, 6.12, 6.23)))
    return d

def clips():
    II, T = ('I', 'I'), 'todos'
    SUYO = [de(('Reza', T_REZ, _reza, fx_reza, 30, II, CL), ('Pez', T_PEZ, _pez, fx_pez, 30, II, CL), ('Halcon', T_HAL, _halcon, fx_halcon, 30, II, CL))]; SUYO = [(suyo(n), T_, f(), *q) for n, T_, f, *q in SUYO]
    if CL != 'clerigo': return SUYO
    return SUYO + [('Saludo', T_SAL_, _saludo(), None, 30, II, T), ('Risa', T_RIS, _risa(), fx_risa, 30, II, T), ('Enojo', T_ENO, _enojo(), fx_enojo, 30, II, T), ('Tristeza', T_TRI, _tristeza(), fx_tristeza, 30, II, T), ('Sorpresa', T_SOR, _sorpresa(), fx_sorpresa, 60, II, T), ('Carino', T_CAR, _carino(), fx_carino, 30, II, T), ('Orgullo', T_ORG, _orgullo(), fx_orgullo, 30, II, T), ('Baile_loop', T_BAI, p_baile, fx_baile, 30, '-', T),
            ('Se_lame', T_LAM, _lamer(), None, 30, II, T), ('Pluma', T_PLU, _pluma(), fx_pluma, 30, II, T), ('Se_estira', T_ESTI, _estira(), None, 30, II, T),
            ('Se_sienta', T_SEN, _sienta(), fx_sienta, 30, ('I', '-'), T), ('Sentado_loop', T_SENL, p_sentado, None, 30, '-', T), ('Se_para', T_PAR_, _para(), None, 30, ('-', 'I'), T), ('Se_duerme', T_DUE, _duerme(), None, 30, '-', T), ('Dormido_loop', T_DOR, p_dormido, fx_dormido, 30, '-', T), ('Despierta', T_DES, _despierta(), None, 30, '-', T)]
