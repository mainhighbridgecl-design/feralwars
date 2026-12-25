"""La Maine Coon jugable, cuando no pelea: las emociones y lo que hace si la dejan sola.

Él, cuando nadie lo ve, juega con un ovillo. Ella tiene otro secreto: las cajas. Lleva una plegada al cinto, con el FRÁGIL al revés, y cree que nadie lo sabe.
Todo lo demás lo hace con poco: el cariño es cerrar los ojos despacio, el enojo es darte la espalda. Para lo que pide las dos manos clava el mandoble a su derecha,
que para eso lo lleva al revés: es bajar el puño y ya está.
"""
from maine_coon_hembra_clips import *
import maine_coon_hembra_clips as CH
import maine_coon_hembra_vivo as GV

QC = (-.900, 1.290, .150); EJ_C = (.04, -1, .03)
def CLA(x=QC[0], y=QC[1], z=QC[2]): return dict(espL=(1, x, y, z, *EJ_C, .30, 0, 1))                                   # el mandoble clavado
CL_ = CLA()
def EN_MANGO(**k): return con(P0(), **{**reves(QC, EJ_C, (.42, .10, .90), (.30, 0, 1), polo=(1.0, -.45, -.45)), **k})
SUBE = lambda: con(P0(), **reves((-.720, 1.400, .160), (-.26, -.88, -.40), (.05, -.20, .97), (.2, 0, 1), polo=(1.0, -.20, -.60)))      # el puño arriba y la hoja colgando: de acá baja derecho al suelo
def gesto(K, T, suma=None, entra=.30, sale=.36, **k):
    """Clava el mandoble de un golpe corto, hace lo suyo con las dos manos y lo vuelve a guardar detrás de la pierna."""
    q = EN_MANGO(); ini = con(q, cadera=(-.010, -.085, 0), torso=(8, -4, 0), cabeza=(2, 0, 0))
    return claves([(0, P0()), (entra*.55, SUBE()), (entra, con(ini, **CL_))] + K + [(T - sale, con(ini, torso=(5, -4, 0), **CL_)), (T - sale + .02, ini), (T - sale*.55, SUBE()), (T, P0())], suma=suma, **k)
def LI(**k): return con(P0(), **{**dict(manoI=SUELTA, arma=0, desliza=0, rueda=0), **CL_, **k})                        # las dos manos libres
def corazones(t, t0, c, n=3, dura=1.0, e=1.0): return {f'Corazon{i}': (np.asarray(c, float) + V(.15*(i - 1) + .05*math.sin(6*u + i), .08 + .50*u, .05*i), ry(.6*math.sin(4*u + i)), e*nace(u, .15, .3)*(1.15 - .2*i)) for i in range(n) for u in ((t - t0 - .15*i)/dura,) if 0 < u < 1}
def notas(t, t0, t1, W, pos, T=.8, x=.40):
    d = {}
    for i in range(3):
        for k in range(int((t1 - t0)/T/1.5) + 2):
            s0 = t0 + T*.5*i + T*1.5*k; u = (t - s0)/(T*1.35)
            if 0 < u < 1 and s0 < t1: sg = 1 if (i + k) % 2 else -1; d[f'Nota{i}'] = (en_cab(W, pos, sg*x, .30, .12) + V(sg*.16*u + .05*math.sin(7*u), .42*u, 0), rz(-.30*math.sin(6*u)), nace(u, .18, .35)*1.25)
    return d
DOBLE = dict(giro=(4, 0, 0))

# ------------------------------------------------------------------------------ emociones
T_SAL_ = 1.90
def _saludo():
    """Una zarpa a la altura de la mejilla que se cierra dos veces, y un parpadeo lento: en gato, eso es un abrazo."""
    s = con(P0(), cadera=(.045, -.030, 0), giro=(0, 2, -4), torso=(-2, 4, 7), cabeza=(-2, 4, 9), manoD=palma('D', (.560, 1.560, .420), (-.10, 1, .10), (-.10, -.10, 1), .06, 'T', polo=(1.0, -.7, -.3)), sonrie=(1, .8), cejaD=.12, cejaI=.12, colaF=(.8, 0, 0, 0), orejaI=(0, 6, 8), parpB=(.3, .3)); g = con(s, parpadoD=1, parpadoI=1, cabeza=(4, 4, 11), sonrie=(1, 1))
    def suma(p, t): k = campana(t, .52, .085) + campana(t, .78, .085); q = p['manoD']; q[9] += .62*k; q[6:9] = rx(math.radians(16*k)) @ q[6:9]; q[3:6] = rx(math.radians(16*k)) @ q[3:6]; p['cola'][2] += 16*math.sin(TAU*t*1.1)*tramo(t, .28, 1.5, .1, .14)
    return claves([(0, P0()), (.28, s), (.92, s), (1.10, g), (1.36, g), (1.52, con(s, parpadoD=.3, parpadoI=.3)), (T_SAL_, P0())], suma=suma)
T_RIS = 2.40
def _risa():
    """Aguanta. Aguanta con una zarpa en la boca y los hombros temblando. No aguanta más."""
    tapa = palma('D', (.060, 1.440, .600), (-.62, .74, -.10), (0, -.10, -1), .22, 'C', polo=(1.0, -.7, -.1))
    a = con(P0(), cadera=(0, -.055, 0), giro=(3, -4, 0), torso=(10, -8, 0), cabeza=(12, -14, 6), manoD=tapa, feliz=.0, parpadoD=.35, parpadoI=.35, parpB=(.8, .8), sonrie=(1, 1), rubor=.8, cejaD=.2, cejaI=.2, cenoD=-12, cenoI=-12, orejaD=(-8, 14, 0), orejaI=(-8, 14, 0))
    b = con(P0(), cadera=(0, -.020, 0), giro=(-3, 0, 0), torso=(-13, 0, -2), cabeza=(-20, 0, 5), boca=33, sonrie=(1, 1), feliz=1.0, rubor=1.0, cejaD=.2, cejaI=.2, manoD=palma('D', (.230, 1.060, .420), (-.90, .20, .10), (0, 0, -1), .15, 'T'), colaF=(.6, 0, 0, 0), orejaD=(-4, 10, 0), orejaI=(-4, 10, 0), gola=.1)
    c = con(P0(), torso=(3, 0, 2), cabeza=(4, -4, 4), feliz=1.0, sonrie=(1, 1), boca=4, rubor=.6, manoD=palma('D', (.250, 1.640, .500), (-.45, .85, -.2), (-.3, 0, -1), .5, 'C', polo=(1.0, -.6, -.2)))
    def suma(p, t): k1 = tramo(t, .22, .86, .10, .06); w1 = math.sin(TAU*t*8); k = tramo(t, .98, 1.72, .06, .16); w = math.sin(TAU*t*5.6); mas(p, torso=(1.6*k1*w1 + 2.2*k*w, 0, 0), respira=1.0*k1*w1 + 1.0*k*w, cadera=(0, .010*k1*w1 + .016*k*w, 0), cabeza=(1.2*k1*w1 + 2.6*k*math.sin(TAU*t*5.6 - 1.1), 0, 0), boca=10*k*w, manoI=mm(0, .006*k1*w1 + .012*k*w, 0), cola=(0, 0, 24*k*math.sin(TAU*t*2.4)))
    return claves([(0, P0()), (.24, a), (.84, con(a, cabeza=(18, -18, 8), torso=(15, -10, 0))), (.99, b), (1.70, b), (1.96, c), (2.10, con(c, cabeza=(5, -4, 7))), (T_RIS, P0())], suma=suma)
def fx_risa(t, W, pos):
    d = {}
    for i, (t0, sg) in enumerate(((1.02, 1), (1.20, -1), (1.48, 1))):
        u = (t - t0)/.55
        if 0 < u < 1: d[f'Gota{i}'] = (en_cab(W, pos, sg*.27, .10, .33) + V(sg*.42*u, .30*u - 1.05*u*u, .10*u), rz(-sg*(.9 - 1.9*u)), .80*nace(u, .12, .3))
    return d
T_ENO = 2.20
def _enojo():
    """No grita. Baja las orejas, da un solo pisotón y te da vuelta la cara con el mentón en alto. La cola dice el resto."""
    b0 = dict(cenoD=15, cenoI=15, parpadoD=.34, parpadoI=.34, parpB=(.3, .3), sonrie=(-.6, -.6), orejaD=(-16, 26, -20), orejaI=(-16, 26, -20)); cr = palma('D', (.420, .930, .060), (-.20, -.30, .92), (-1, 0, -.1), .55, 'T', polo=(1.0, .10, -.75))
    a = con(P0(), cadera=(0, -.050, 0), giro=(3, -4, 0), torso=(8, 0, 0), cabeza=(6, 0, 0), grune=(.7, .7), gola=.35, manoD=cr, **b0); p1 = con(a, pieD=pie(.080, .170, .150, 0, 20, -10), cadera=(-.055, -.035, 0), torso=(4, 0, -6)); p2 = con(a, cadera=(.010, -.110, 0), torso=(12, 0, 2), cabeza=(9, 0, 0), gola=.6)
    v = con(P0(), cadera=(.020, -.020, 0), giro=(-2, -20, -2), torso=(-7, -26, 2), cabeza=(-15, -44, -5), manoD=cr, gola=.12, **{**b0, 'parpadoD': 1, 'parpadoI': 1, 'cenoD': 8, 'cenoI': 8}); w = con(v, cabeza=(-9, -26, -4), parpadoD=1, parpadoI=.28, mirada=(14, -2))          # espía con un ojo a ver si funcionó
    def suma(p, t): k = tramo(t, .16, 1.95, .12, .2); p['cola'][1] += 36*math.sin(TAU*t*2.1)*k; p['cola'][2] += 20*math.sin(TAU*t*2.1 - .8)*k
    return claves([(0, P0()), (.20, a), (.38, p1), (.50, p2), (.68, con(p2, cadera=(0, -.08, 0))), (.92, v), (1.30, v), (1.44, w), (1.66, w), (1.78, v), (T_ENO, P0())], suma=suma)
def fx_enojo(t, W, pos):
    d = polvo(t, .495, V(.24, .05, .18), 4, .70, .40, base=0, abre=.5); u = (t - .30)/1.45
    if 0 < u < 1: d['Vena'] = (en_cab(W, pos, .30, .50, .10), ry(.25), nace(u, .10, .10)*(1.45 + .25*math.sin(TAU*t*3.2)))
    return d
T_TRI = 3.60
TECHO = (.30, 1.860, .300)
def _tristeza():
    """Le cae encima su propia nubecita. No dice nada: saca el cartón del cinto y se tapa con él."""
    e_ = reves((-.540, .760, .100), (-.36, -.30, -.88), (-.28, -.86, .40), (0, 1, -.3)); a = con(P0(), cadera=(0, -.130, -.030), giro=(6, 0, 0), torso=(15, 0, 0), cabeza=(17, 0, 5), parpadoD=.34, parpadoI=.34, cenoD=-17, cenoI=-17, cejaD=.16, cejaI=.16, pupila=1.15, sonrie=(-.8, -.8), orejaD=(14, 42, 0), orejaI=(14, 42, 0), manoD=mano((.480, .800, .160), (-.2, .1, .97), (.05, -.98, .1), .3, 'T', polo=(1.0, -.2, -.7)), **e_, colaF=(0, .55, .45, 0), cola=(0, 0, 0), gola=-.10, trenza=(0, 0))
    sa = con(a, cabeza=(20, 12, 4), torso=(16, 10, -4), manoD=palma('D', (.420, .760, .160), (-.20, -.75, .55), (-1, 0, -.1), .5, 'R', polo=(1.0, 0, -.8)), parpadoD=.25, parpadoI=.25); al = palma('D', (.420, 2.140, .300), (-.45, .55, .70), (-.3, 1, -.2), .30, 'T', polo=(1.0, -.2, -.3))
    te = con(a, cadera=(0, -.120, -.020), torso=(8, 0, 2), cabeza=(6, 4, 6), manoD=al, parpadoD=.18, parpadoI=.18, cenoD=-15, cenoI=-15, sonrie=(-.4, -.4), carton=0); ar = con(te, cabeza=(-10, 6, 4), parpadoD=.04, parpadoI=.04, mirada=(0, 8)); ce = con(te, cabeza=(10, 0, 8), parpadoD=.9, parpadoI=.9)
    def suma(p, t): h = tramo(t, 2.62, 2.80, .05, .08); mas(p, torso=(-4*h, 0, 0), respira=1.6*h, nariz=-4*campana(t, 2.70, .10)); q = tramo(t, .55, 1.0, .1, .1); mas(p, boca=2*q*max(0, math.sin(TAU*t*6.5)))
    return claves([(0, P0()), (.42, a), (.92, a), (1.12, sa), (1.20, con(sa, carton=0)), (1.48, te), (1.90, ar), (2.30, ar), (2.55, ce), (2.95, ce), (3.20, con(sa, carton=0)), (3.26, sa), (T_TRI, P0())], suma=suma)
def carton_en(t, W, pos, t0, t1, plano=0.0):
    """El cartón en la mano izquierda. plano: 0 colgando de los dedos, 1 de techo."""
    if not t0 < t < t1: return {}
    k = suave((t - t0)/.05)*(1 - suave((t - t1 + .05)/.05)); Wm = W['ManoD']; c = palma_c(W, pos, 'D'); n = (Wm @ GVN())
    R0 = M_(uni(cruz(uni(n), Y1) + V(0, 0, 1e-4)), uni(n)); R1 = np.stack([X_, V(0, .20, .98), V(0, -.98, .20)], 1); R1 = rx(math.radians(-8)) @ R1; R = mezcla_giro(R0, R1, suave(plano)); return {'CajaP': (c + n*.030 + (V(-.14, .02, .06)*suave(plano) + V(0, -.10, 0)*(1 - suave(plano))), R, max(.002, k*1.25))}
def GVN(): e = E_['e']; return e.ma['D']['n']
def fx_tristeza(t, W, pos):
    d = {}; k = tramo(t, .35, 3.05, .30, .25); c = en_cab(W, pos, 0, 0, 0)*V(1, 0, 1) + V(.0, 2.86 + .03*math.sin(TAU*t*.7), .06); tapa = suave((t - 1.40)/.12)*(1 - suave((t - 3.02)/.1))
    if k > .01:
        d['Nube'] = (c, I3, 1.45*k); hasta = 1.25*(1 - tapa) + .52*tapa
        for i in range(6): u = (t*1.55*(1 + .8*tapa) + i/6*1.0 + .37*i) % 1.0; d[f'Lluvia{i}'] = (c + V(-.24 + .096*i, -.10 - hasta*u, .10*math.sin(i*2.4)), I3, 1.15*k*nace(u, .12, .18))
    for i, (t0, sg) in enumerate(((.62, 1),)):
        u = (t - t0)/.95; x0 = V(sg*.185, -.055, .330)
        if 0 < u < 1: d[f'Gota{i}'] = (en_cab(W, pos, x0[0], x0[1] - .16*min(1, u*1.7), x0[2] + .03*min(1, u*1.7)) - V(0, 1.7*max(0, u - .58)**2*3, 0), I3, .62*nace(u, .25, .12))
    return junta(d, carton_en(t, W, pos, 1.14, 3.24, suave((t - 1.22)/.22)*(1 - suave((t - 3.00)/.18))))
T_SOR = 1.60
def _sorpresa():
    """Sube derecho para arriba, arqueada como un puente y con la cola hecha un escobillón. Cae, y enseguida se mira las uñas: acá no pasó nada."""
    a = con(P0(), raiz=(0, .270, -.030), cadera=(0, .020, 0), giro=(22, 0, 0), torso=(26, 0, 0), cabeza=(-28, 0, 0), boca=18, parpadoD=-.14, parpadoI=-.14, cenoD=-9, cenoI=-9, cejaD=.30, cejaI=.30, sonrie=(-.3, -.3), pupila=1.3, gola=.8, eriza=1.0, colaF=(1, 0, 0, 0), pieD=pie(.080, .230, .060, 0, 20, 40), pieI=pie(-.080, .210, -.020, 0, -20, 44), manoD=palma('D', (.420, .900, .420), (.25, -.75, .50), (0, -.5, -.8), -.02, 'T', polo=(1.0, 0, -.4)), **reves((-.560, 1.020, .100), (-.52, -.30, -.80), (-.20, -.80, .45), (0, 1, -.3)), orejaD=(-10, -6, 0), orejaI=(-10, -6, 0))
    b = con(a, raiz=(0, 0, -.030), cadera=(0, -.250, -.030), giro=(12, 0, 0), torso=(20, 0, 0), cabeza=(-18, 0, 0), pieD=pie(.110, 0, .100, 0, 24), pieI=pie(-.110, 0, -.080, 0, -24), manoD=palma('D', (.420, .760, .420), (.25, -.35, .85), (0, -.9, -.3), -.02, 'T', polo=(1.0, 0, -.4))); c = con(b, cadera=(0, -.190, -.020), boca=9, gola=.6)
    d = con(P0(), torso=(3, 0, 2), cabeza=(12, 12, 3), parpadoD=.62, parpadoI=.62, sonrie=(-.1, .1), gola=.05, manoD=palma('D', (.300, 1.330, .500), (-.15, .85, .45), (.10, .4, -1), .30, 'T', polo=(1.0, -.6, -.3)), mirada=(0, -4)); e = con(d, cabeza=(9, -6, 3), mirada=(-10, 2), parpadoD=.35, parpadoI=.35)
    def suma(p, t): k = tramo(t, .24, .80, .05, .15); mas(p, cabeza=(0, 1.2*k*math.sin(TAU*t*17), 0)); p['manoD'][9] += .30*(campana(t, 1.06, .06) + campana(t, 1.20, .06))
    return claves([(0, P0()), (.09, a), (.19, con(a, raiz=(0, .300, -.030))), (.32, b), (.42, c), (.76, c), (1.00, d), (1.18, d), (1.32, e), (T_SOR, P0())], suma=suma)
def fx_sorpresa(t, W, pos): u = (t - .07)/.85; return {'Admira': (en_cab(W, pos, 0, .60 + .10*math.sin(math.pi*min(1, u*3)), .05), rz(-.10), nace(u, .10, .2)*(1.35 + .5*campana(u, .10, .10)))} if 0 < u < 1 else {}
T_CAR = 3.40
def _carino():
    """Un cabezazo: se frota la mejilla contra el aire donde estarías tú, de un lado y del otro, amasa con las zarpas y ronronea."""
    A = lambda l, y=0, z=0, ci=.3: palma(l, ((1 if l == 'D' else -1)*.180, 1.040 + y, .580 + z), (0, .30, .95), (0, -1, .30), ci, 'T', polo=(1.0, -.6, -.4)); b_ = dict(feliz=1.0, sonrie=(1, 1), rubor=1.0, manoD=A('D'), manoI=A('I'), colaF=(1, 0, 0, 0), orejaD=(6, 14, 0), orejaI=(6, 14, 0))
    a = LI(cadera=(.050, -.080, .030), giro=(8, 6, -3), torso=(12, 10, 6), cabeza=(8, 8, 24), **b_); b = LI(cadera=(-.050, -.080, .030), giro=(8, -6, 3), torso=(12, -10, -6), cabeza=(8, -8, -24), **b_); fin = LI(cabeza=(0, 0, 6), sonrie=(1, .8), rubor=.6, parpadoD=.9, parpadoI=.9)
    def suma(p, t):
        k = tramo(t, .50, 2.80, .20, .20); s = math.sin(TAU*(t - .50)*1.45)
        for l, w in (('D', s), ('I', -s)): mas(p, **{'mano' + l: (0, -.065*k*w, .035*k*w, *[0]*6, .34*k*w, *[0]*6, .2*k*w)})
        mas(p, cola=(0, 10*k*math.sin(TAU*t*.75), 22*k*math.sin(TAU*t*.75 + .6)), respira=.9*k*math.sin(TAU*t*9), gola=.05*k*math.sin(TAU*t*9), cabeza=(3*k*math.sin(TAU*t*1.45), 0, 0))
    return gesto([(.58, a), (1.00, con(a, cabeza=(2, 14, 28))), (1.48, b), (1.90, con(b, cabeza=(2, -14, -28))), (2.36, a), (2.72, con(a, cabeza=(2, 10, 20))), (2.94, fin)], T_CAR, suma=suma)
def fx_carino(t, W, pos): c = en_cab(W, pos, 0, .36, .10); return junta({}, *[corazones(t, t0, c + V(dx, 0, 0), 3, 1.0, .95) for t0, dx in ((.75, .14), (2.00, -.14))])
T_ORG = 2.90
def _orgullo():
    """Abre la cortina como un ala, para que se le vean las tres costuras de oro. La leona del broche abre los ojos y brilla."""
    ala_ = palma('D', (.820, 1.300, .100), (.86, .10, .30), (.20, -.95, .10), .55, 'T', polo=(1.0, .10, -.5)); a = con(P0(), cadera=(.045, -.012, 0), giro=(-2, 14, -4), torso=(-6, 8, 5), cabeza=(-8, 24, 4), pieD=pie(.060, 0, .200, 0, 26), pieI=pie(-.070, 0, -.090, 8, -28), manoD=ala_, leona=1.0, sonrie=(1, .4), parpadoD=.30, parpadoI=.34, cejaD=.12, cejaI=.12, gola=.10, colaF=(.75, 0, 0, 0)); b = con(a, cabeza=(-9, -8, -4), sonrie=(1, .8), parpadoD=.38, parpadoI=.24)
    j = con(P0(), cadera=(.020, -.060, 0), torso=(8, -10, 0), cabeza=(6, 6, 0), manoD=palma('D', (.200, 1.080, .480), (-.45, .20, .85), (-.6, -.6, .4), .5, 'T', polo=(1.0, -.4, -.4)))
    def suma(p, t): k = tramo(t, .45, 2.45, .30, .30); p['viento'][0] += 1.45*k*(1 + .35*math.sin(TAU*t*1.1)); mas(p, respira=1.2*k, cola=(0, 8*k*math.sin(TAU*t*.7), 10*k*math.sin(TAU*t*.7 + 1)), manoD=mm(0, .02*k*math.sin(TAU*t*1.1), 0))
    return claves([(0, P0()), (.22, j), (.50, a), (1.28, a), (1.55, b), (2.40, b), (T_ORG, P0())], suma=suma)
def fx_orgullo(t, W, pos):
    u = (t - 1.58)/.62; B = E_['e'].P['Broche']; c = pos['Broche'] + W['Broche'] @ V(0, 0, .06); return {'Destello0': (c, rz(1.6*u), 1.45*nace(u, .30, .55))} if 0 < u < 1 else {}

# ------------------------------------------------------------------------------ el baile
T_BAI, T_PLA, T_REC = 2.00, .40, .46
def _planta(): a = p_baile(0.0); q = con(EN_MANGO(), cadera=(-.010, -.085, 0), torso=(8, -4, 0), cabeza=(2, 0, 0)); return claves([(0, P0()), (.14, SUBE()), (.25, con(q, **CL_)), (T_PLA, a)])
def _recoge(): q = con(EN_MANGO(), cadera=(-.010, -.085, 0), torso=(5, -4, 0), cabeza=(2, 0, 0)); return claves([(0, p_baile(0.0)), (.14, con(q, **CL_)), (.16, q), (.29, SUBE()), (T_REC, P0())])
def p_baile(t):
    """Tres tiempos de cadera, con las zarpas dibujando olas, y en el cuarto una vuelta entera en puntas: la trenza, la cola y la falda llegan después."""
    T = T_BAI; f = t/T*4; w = math.sin(TAU*t/T*1.0*1.0); hip = math.sin(math.pi*f); b = abs(math.sin(math.pi*f)); v = suave(suave(min(1, max(0, (f - 2.70)/1.10)))); g = tramo(f, 2.75, 3.75, .22, .25); q = 1 - g
    ola = lambda l, u: palma(l, mz(V((1 if l == 'D' else -1)*.520, 1.080, .400), V((1 if l == 'D' else -1)*.640, 1.780, .240), u), mz(V((1 if l == 'D' else -1)*.55, -.10, .80), V((1 if l == 'D' else -1)*-.25, .92, .25), u), mz(V(0, -1, .2), V((1 if l == 'D' else -1)*-.3, .1, 1), u), .14, 'T', polo=(1.0, -.4, -.3))
    aro = lambda l: palma(l, V((1 if l == 'D' else -1)*.420, 2.080, .230), V((1 if l == 'D' else -1)*-.75, .60, .20), V(0, .2, 1), .10, 'T', polo=(1.0, .1, -.3))
    k = .5 + .5*math.sin(TAU*t/T*1.5 + .4) if False else .5 + .5*math.sin(math.pi*f - .5); p = LI(mundo=1.0, cadera=(.075*hip*q, -.070 + .040*b*q - .010*g + .050*g, 0), giro=(1, 7*hip*q, -8*hip*q), torso=(-1 - 5*g, -10*hip*q, 11*hip*q), cabeza=(-3 - 4*g, 7*hip*q, 7*hip*q), feliz=float(g > .5), parpadoD=.30, parpadoI=.30, sonrie=(1, .9), boca=5*b*q + 9*g, colaF=(.55*q + .95*g, 0, 0, 0), cola=(8*g, -22*hip*q, 26*math.sin(math.pi*f - .9)*q), pieD=pie(.050*(1 - g), 0, .050*(1 - g) + .02*g, 24*max(0, hip)*q + 34*g, 22), pieI=pie(-.050*(1 - g), 0, -.040*(1 - g) - .02*g, 24*max(0, -hip)*q + 34*g, -22), raiz_g=(0, 360*v, 0))
    s = suave(g)
    for l, u in (('D', k), ('I', 1 - k)):
        A, B = ola(l, suave(u)), aro(l); A = np.array(A, float); B = np.array(B, float); m = A*(1 - s) + B*s; m[3:6] = uni(m[3:6]); m[6:9] = uni(m[6:9]); p['mano' + l][:] = m
    return p
def fx_baile(t, W, pos):
    d = {}
    for i in range(3): u = (t/T_BAI + i/3) % 1.0; sg = 1 if i % 2 else -1; d[f'Nota{i}'] = (V(0, 0, .05) + V(sg*(.52 + .14*u) + .05*math.sin(TAU*u*1.5), 1.95 + .62*u, .05), rz(-.32*math.sin(TAU*u*1.5)), 1.35*nace(u, .16, .30))
    return d

# ------------------------------------------------------------------------------ cuando cree que nadie la ve
T_LAM = 3.60
def _lamer():
    """Una lamida larga a la zarpa y después la mejilla, la oreja y el mechón. Cada pelo a su lugar."""
    a = con(P0(), torso=(5, 6, 0), cabeza=(15, 10, 6), parpadoD=.72, parpadoI=.72, boca=9, sonrie=(.4, .4), manoD=palma('D', (.070, 1.440, .600), (-.45, .82, .28), (0, .25, -1), .30, 'C', polo=(1.0, -.9, .1))); b = con(a, cabeza=(14, -6, 14), manoD=palma('D', (.350, 1.800, .330), (-.45, .85, -.20), (-.60, -.10, -.75), .30, 'C', polo=(1.0, -.5, .1)), boca=0, parpadoD=.95, parpadoI=.80); b2 = con(b, cabeza=(20, -2, 20), manoD=palma('D', (.310, 1.560, .480), (-.50, .80, -.20), (-.45, -.10, -.85), .30, 'C', polo=(1.0, -.6, .1)), orejaD=(26, 10, 0))
    m_ = con(P0(), cabeza=(-3, 4, 4), parpadoD=.95, parpadoI=.95, sonrie=(.8, .8), cejaD=.1, cejaI=.1)
    def suma(p, t):
        for c in (.62, .98, 1.34): k = campana(t, c, .18); p['lengua'][0] += 1.2*k; p['lengua'][1] += .5*k; mas(p, cabeza=(-9*campana(t, c + .05, .18), 0, 0), boca=7*k)
    return claves([(0, P0()), (.42, a), (1.50, a), (1.76, b), (2.00, b2), (2.24, b), (2.48, b2), (2.68, b), (2.98, m_), (3.22, m_), (T_LAM, P0())], suma=suma)
T_AFI = 3.20
def _afila():
    """Clava el mandoble delante suyo y se afila las uñas en el canto, estirada y con la cola en alto: para algo tenía que servir una hoja tan ancha."""
    Q = V(-.02, 1.290, .860); cl = dict(espL=(1, *Q, .02, -1, .05, 0, 0, 1)); y0 = lambda l, y: palma(l, ((1 if l == 'D' else -1)*.085, y, .800 - .02), ((1 if l == 'D' else -1)*-.10, .75, .62), (0, -.35, .94), .34, 'R', polo=(1.0, -.3, -.4))
    ll = con(P0(), cadera=(0, -.070, .010), torso=(6, 6, 0), cabeza=(2, 0, 0), **reves((-.300, 1.420, .720), (-.10, -.98, .05), (.55, .10, .82), (0, 0, 1), polo=(1.0, -.2, -.5))); pl = con(P0(), cadera=(0, -.110, .010), torso=(12, 8, 0), cabeza=(3, 0, 0), **reves(Q, (.02, -1, .05), (.62, .05, .78), (0, 0, 1), polo=(1.0, -.3, -.5)))
    def A(k): return con(P0(), arma=0, desliza=0, rueda=0, cadera=(0, -.190, -.250), giro=(24, 0, 0), torso=(17, 7*(k - .5), 0), cabeza=(-24, 0, 9*(k - .5)), manoD=y0('D', .930 - .30*k), manoI=y0('I', .630 + .30*k), feliz=1.0, sonrie=(1, 1), colaF=(1, 0, 0, 0), pieD=pie(.080, 0, -.080, 0, 18), pieI=pie(-.080, 0, -.130, 0, -18), **cl)
    fin = con(P0(), cadera=(0, -.060, 0), torso=(4, 0, 0), cabeza=(8, 8, 2), arma=0, desliza=0, rueda=0, manoI=SUELTA, manoD=palma('D', (.260, 1.340, .500), (-.15, .85, .45), (.10, .4, -1), -.02, 'T', polo=(1.0, -.6, -.3)), sonrie=(1, .5), parpadoD=.3, parpadoI=.3, **cl)
    def suma(p, t): k = tramo(t, .80, 1.95, .1, .1); mas(p, cola=(0, 12*k*math.sin(TAU*t*1.6), 22*k*math.sin(TAU*t*1.6 + .7)))
    K = [(0, P0()), (.20, ll), (.36, pl), (.38, con(pl, **cl)), (.66, A(0))]; K += [(.66 + .165*i, A(i % 2)) for i in range(1, 9)]
    return claves(K + [(2.28, fin), (2.56, fin), (2.72, con(pl, **cl)), (2.74, pl), (2.92, ll), (T_AFI, P0())], suma=suma)
def fx_afila(t, W, pos):
    d = {}
    for i in range(8):
        t0 = .74 + .165*i; u = (t - t0)/.24; l = 'I' if i % 2 else 'D'
        if 0 < u < 1: c = palma_c(W, pos, l) + V(0, .06, .06); d[f'Destello{i % 3}'] = (c + V(.03*math.sin(i*3), -.10*u, .02), rz(2.2*u + i), .75*nace(u, .2, .6))
    u = (t - 2.32)/.42
    if 0 < u < 1: d['Destello0'] = (palma_c(W, pos, 'D') + V(-.04, .16, .04), rz(1.5*u), 1.2*nace(u, .3, .5))
    return d
T_ESTI = 3.20
def _estira():
    """El estirón de gata: las dos zarpas al suelo bien adelante, el pecho abajo, la cola arriba y un bostezo hasta la última muela."""
    pl = lambda l, z: palma(l, ((1 if l == 'D' else -1)*.230, .070, z), (0, -.1, .99), (0, -1, 0), .04, 'R', polo=(1.0, .4, -.3)); a = LI(cadera=(0, -.260, -.120), giro=(34, 0, 0), torso=(28, 0, 0), cabeza=(-22, 0, 0), manoD=pl('D', .660), manoI=pl('I', .660), parpadoD=.6, parpadoI=.6, pieD=pie(.110, 0, .020, 0, 16), pieI=pie(-.110, 0, -.040, 0, -16), colaF=(.6, 0, 0, 0), cola=(10, 0, 0))
    g = con(a, cadera=(0, -.150, -.330), giro=(58, 0, 0), torso=(20, 0, 0), cabeza=(-46, 0, 5), manoD=pl('D', .780), manoI=pl('I', .780), parpadoD=1, parpadoI=1, boca=44, lengua=(.5, -.4), gola=.2, orejaD=(-8, 28, 0), orejaI=(-8, 28, 0), colaF=(1, 0, 0, 0), cola=(20, 0, 16)); g2 = con(g, cadera=(0, -.140, -.350), cabeza=(-50, 0, -4), boca=36)
    r = LI(cadera=(0, -.040, 0), torso=(-4, 0, 0), cabeza=(-4, 0, -4), parpadoD=.55, parpadoI=.60, sonrie=(.6, .6), manoD=mano((.470, .840, .140), (-.2, .1, .97), (.05, -.98, .1), .3, 'T', polo=(1.0, -.2, -.7)))
    def suma(p, t): k = tramo(t, .95, 1.75, .10, .10); w = math.sin(TAU*t*13); mas(p, cabeza=(0, 0, 1.0*k*w), torso=(0, 0, .6*k*w)); p['manoD'][9] += .3*k*max(0, math.sin(TAU*t*3)); p['manoI'][9] += .3*k*max(0, -math.sin(TAU*t*3)); q = tramo(t, 2.20, 2.62, .08, .08); mas(p, boca=6*q*max(0, math.sin(TAU*t*3.6)), lengua=(.4*q*max(0, math.sin(TAU*t*3.6)), 0))
    return gesto([(.62, a), (.98, g), (1.70, g2), (2.00, a), (2.32, r), (2.60, r)], T_ESTI, suma=suma)
T_POL = 5.20
def polilla_en(t, W=None, pos=None):
    """Por dónde anda la polilla: entra por la izquierda, le da una vuelta, se le escapa entre las zarpas y se le posa en la nariz."""
    aire_ = curva3([(.15, (1.25, 1.95, .55)), (.60, (.80, 1.72, .85)), (1.10, (.55, 1.86, .95)), (1.60, (.62, 1.66, .98)), (2.10, (.42, 1.78, .98)), (2.42, (.36, 1.84, .95)), (2.62, (.30, 2.45, .80)), (3.00, (.05, 2.62, .75)), (3.36, (.0, 2.05, .95))], t); u = suave((t - 3.14)/.26)*(1 - suave((t - 4.04)/.10))
    if W is not None and u > 0: aire_ = mz(aire_, en_cab(W, pos, 0, -.045, .60), u)
    if t > 4.04: v = (t - 4.04)/.80; aire_ = (en_cab(W, pos, 0, -.045, .60) if W is not None else V(0, 1.75, .9)) + V(-.9*v*v, .35*v + .8*v*v, .35*v)
    return aire_ + (V(.03*math.sin(TAU*t*2.3), .04*math.sin(TAU*t*3.1), 0) if u < .5 else 0)
def curva3(K, t): return V(*[curva([(q[0], q[1][i]) for q in K], t) for i in range(3)])
def _acecha():
    """Una polilla de luz. Primero las orejas, después las pupilas; se agacha, menea las ancas, salta… y la polilla se le posa en la nariz."""
    v_ = con(P0(), cabeza=(-4, 26, 0), torso=(0, 6, 0), pupila=1.0, orejaD=(-8, -4, 6), orejaI=(-8, -4, 6), parpadoD=-.02, parpadoI=-.02, cejaD=.12, cejaI=.12, sonrie=(0, 0)); ag = GU(cadera=(0, -.300, -.110), giro=(20, -4, 0), torso=(20, 6, 0), cabeza=(-24, 12, 0), manoD=ZARPA((.260, .900, .600), (.05, .30, .95)), **{**reves(**{**REPOSO_ARMA, 'Q': (-.555, .880, .020)}), 'w': None} if False else {}, pupila=1.35, parpadoD=.05, parpadoI=.05, cenoD=2, cenoI=2, orejaD=(-10, -6, 0), orejaI=(-10, -6, 0), cola=(6, 0, 0), colaF=(0, 0, 0, .7))
    r_ = reves((-.560, .900, .020), (-.44, -.22, -.87), (-.28, -.82, .40), (0, 1, -.3)); ag = con(ag, **r_); sal = con(ag, raiz=(0, .160, .040), cadera=(0, .010, 0), giro=(0, 0, 0), torso=(-6, 6, 0), cabeza=(-8, 6, 0), manoD=gar_((.330, 1.860, .800), (-.05, .80, .60)), boca=10, pieD=pie(.050, .120, .130, 0, 14, 24), pieI=pie(-.060, .090, -.060, 0, -16, 40), parpadoD=0, parpadoI=0)
    ca = con(ag, raiz=(0, 0, .040), cadera=(0, -.200, 0), giro=(8, 0, 0), torso=(12, 0, 0), cabeza=(-4, 0, 0), manoD=palma('D', (.120, 1.140, .640), (-.35, .30, .88), (-.3, -.9, .1), .55, 'R', polo=(1.0, -.5, -.3))); mi = con(ca, cadera=(0, -.110, 0), giro=(3, 0, 0), torso=(5, 0, 0), cabeza=(8, 0, 0)); ar = con(ca, cadera=(0, -.090, 0), giro=(0, 0, 0), torso=(-2, 0, 0), cabeza=(-20, 0, 0), manoD=ZARPA((.260, 1.060, .560), (0, .4, .9)))
    na = con(P0(), cadera=(0, -.060, 0), torso=(2, 0, 0), cabeza=(0, 0, 0), mirada=(0, -14), pupila=1.2, parpadoD=.04, parpadoI=.04, cenoD=-8, cenoI=-8, cejaD=.24, cejaI=.24, sonrie=(-.1, -.1), manoD=ZARPA((.330, 1.040, .480), (0, .5, .85))); es0 = con(na, cabeza=(-18, 0, 0), torso=(-6, 0, 0), parpadoD=.75, parpadoI=.75, boca=16, nariz=-6, orejaD=(-10, 14, 0), orejaI=(-10, 14, 0)); es = con(na, cabeza=(24, 0, 0), torso=(16, 0, 0), cadera=(0, -.13, 0), parpadoD=1, parpadoI=1, boca=8, gola=.5, eriza=.5)
    di = con(P0(), cabeza=(-6, -18, -3), parpadoD=.45, parpadoI=.45, sonrie=(0, .3), mirada=(8, 0))
    def suma(p, t): k = tramo(t, 1.42, 2.20, .08, .06); w = math.sin(TAU*t*4.6); mas(p, cadera=(.035*k*w, 0, 0), giro=(0, 0, -5*k*w), torso=(0, 0, 5*k*w), cola=(0, 14*k*math.sin(TAU*t*2.3), 26*k*math.sin(TAU*t*2.3 + .6)))
    return claves([(0, P0()), (.42, v_), (.80, con(v_, cabeza=(-2, 20, 4))), (1.20, ag), (2.24, con(ag, cadera=(0, -.330, -.130))), (2.44, sal), (2.52, sal), (2.72, ca), (2.96, mi), (3.20, ar), (3.42, na), (3.78, na), (3.96, es0), (4.05, es), (4.18, es), (4.42, di), (4.82, di), (T_POL, P0())], suma=suma)
def gar_(c, d): return palma('D', c, d, (0, -.60, .80), .10, 'R', polo=(1.0, -.4, -.3), pulgar=.3)
def fx_acecha(t, W, pos):
    if not .15 < t < 4.86: return {}
    x = polilla_en(t, W, pos); y = polilla_en(t + .03, W, pos); v = y - x; k = nace((t - .15)/4.71, .04, .06); posada = suave((t - 3.36)/.06)*(1 - suave((t - 4.02)/.05)); g = math.atan2(v[0], v[2]) if np.linalg.norm(v*V(1, 0, 1)) > .004 and posada < .5 else 0.0; R = ry(g + math.pi*posada) @ rx(-.5 - .4*posada); f = (.5 + .5*math.sin(TAU*t*13))*(1 - posada) + posada*(.80 + .18*math.sin(TAU*t*1.6)); a = math.radians(-35 + 100*f)
    return {'Polilla': (x, R, 1.35*k), 'PolillaD': (x, R @ rz(a), 1.35*k), 'PolillaI': (x, R @ rz(-a), 1.35*k)}

# ------------------------------------------------------------------------------ la caja
T_CAJ = 6.60; T_POP, T_DEN, T_FUE = 1.52, 1.74, 5.42
CAJA_Z = -.02
def _caja():
    """Mira para los dos lados. Saca el cartón del cinto, lo abre de un golpe y se mete. Adentro cierra los ojos y amasa. De golpe se acuerda de quién es."""
    H_ = lambda l, x, y, z=.50: palma(l, ((1 if l == 'D' else -1)*x, y, z), ((-.25 if l == 'D' else .25), .55, .78), ((-1 if l == 'D' else 1), 0, .1), .40, 'T', polo=(1.0, -.6, -.4))
    sa = LI(cadera=(0, -.060, 0), torso=(8, 14, -4), cabeza=(14, 22, 0), manoD=palma('D', (.400, .800, .180), (-.20, -.75, .55), (-1, 0, -.1), .5, 'R', polo=(1.0, 0, -.8))); m1 = LI(cadera=(0, -.050, 0), torso=(5, 0, 0), cabeza=(4, 32, 0), manoD=H_('D', .230, 1.080), manoI=H_('I', .230, 1.080), mirada=(8, 0), parpadoD=.05, parpadoI=.05, orejaD=(0, 10, 0), orejaI=(0, 10, 0), pupila=.5, carton=0, cejaD=.1, cejaI=.1); m2 = con(m1, cabeza=(4, -32, 0), mirada=(-8, 0))
    co = con(m1, cabeza=(2, 0, 4), mirada=(0, 0), feliz=0.0, sonrie=(1, 1), pupila=1.2, cenoD=-10, cenoI=-10, cejaD=.2, cejaI=.2, cadera=(0, -.17, 0), torso=(12, 0, 0), manoD=H_('D', .230, .900, .54), manoI=H_('I', .230, .900, .54)); up = con(co, raiz=(0, .560, 0), cadera=(0, .020, 0), giro=(4, 0, 0), torso=(2, 0, 0), cabeza=(10, 0, 0), pieD=pie(.080, .560, .160, 0, 10, 10), pieI=pie(-.080, .540, .100, 0, -10, 16), manoD=palma('D', (.520, 1.460, .360), (.35, .80, .40), (0, -.4, .9), .05, 'T', polo=(1.0, -.5, -.3)), manoI=palma('I', (-.520, 1.460, .360), (-.35, .80, .40), (0, -.4, .9), .05, 'T', polo=(1.0, -.5, -.3)), boca=12, pliega=.6, tela=(.0, 84))
    DEN = lambda **k: LI(**{**dict(carton=0, pliega=1.0, cadera=(0, -.575, -.070), giro=(-4, 0, 0), torso=(12, 0, 0), cabeza=(0, 0, 0), pieD=pie(.0, .045, .020, 0, 10, 0), pieI=pie(.0, .045, .020, 0, -10, 0), manoD=borde('D'), manoI=borde('I'), colaF=(.85, 0, 0, 0), cola=(10, 0, 0), sonrie=(1, 1), feliz=1.0, tela=(.10, 80)), **k})
    borde = lambda l, y=.430, ci=.55: palma(l, ((1 if l == 'D' else -1)*.250, y, .380), ((1 if l == 'D' else -1)*-.05, -.15, .98), (0, -1, 0), ci, 'R', polo=(1.0, -.1, -.5))
    ca = DEN(cadera=(0, -.610, -.070), torso=(18, 0, 0), cabeza=(8, 0, 0), boca=6); a = DEN(); ba = DEN(cadera=(0, -.640, -.080), torso=(26, 0, 0), cabeza=(6, 0, 10), rubor=1.0); sus = DEN(feliz=0.0, cabeza=(-6, 0, 0), torso=(6, 0, 0), pupila=.05, parpadoD=-.10, parpadoI=-.10, cejaD=.3, cejaI=.3, sonrie=(-.1, -.1), orejaD=(-10, -6, 0), orejaI=(-10, -6, 0), gola=.4, eriza=.5); mir = con(sus, cabeza=(-4, 30, 0), mirada=(10, 0), gola=.1, eriza=0); mir2 = con(mir, cabeza=(-4, -30, 0), mirada=(-10, 0))
    af = con(up, raiz=(0, .500, 0), boca=0, sonrie=(0, 0), feliz=0.0, cabeza=(0, 0, 0), pupila=.6); cae = LI(carton=0, cadera=(0, -.170, 0), torso=(12, 0, 0), cabeza=(-4, 0, 0), manoD=H_('D', .230, .930, .50), manoI=H_('I', .230, .930, .50)); gd = con(sa, carton=0, cabeza=(6, 10, 0)); se = LI(cabeza=(-10, 0, 0), torso=(-5, 0, 0), parpadoD=.55, parpadoI=.55, sonrie=(0, 0), respira=1.0, manoD=mano((.470, .840, .140), (-.2, .1, .97), (.05, -.98, .1), .34, 'T', polo=(1.0, -.2, -.7)))
    def suma(p, t):
        k = tramo(t, 2.05, 4.05, .2, .2); s = math.sin(TAU*(t - 2.05)*1.45)
        for l, w in (('D', s), ('I', -s)): p['mano' + l][1] += .030*k*max(0, w); p['mano' + l][9] += .35*k*w
        mas(p, cabeza=(2*k*math.sin(TAU*t*1.45), 0, 7*k*math.sin(TAU*(t - 2.05)*.72)), torso=(0, 0, -3*k*math.sin(TAU*(t - 2.05)*.72)), respira=.8*k*math.sin(TAU*t*9), cola=(0, 14*k*math.sin(TAU*t*.7), 24*k*math.sin(TAU*t*.7 + .8)))
    return gesto([(.62, sa), (.68, con(sa, carton=0)), (.86, m1), (1.04, m1), (1.22, m2), (1.36, co), (T_POP - .02, up), (T_POP + .06, up), (T_DEN, ca), (1.96, a), (2.80, ba), (3.50, ba), (4.05, a), (4.18, sus), (4.44, sus), (4.58, mir), (4.80, mir), (4.96, mir2), (5.12, mir2), (5.24, ca), (T_FUE - .06, af), (T_FUE + .02, af), (5.62, cae), (5.80, gd), (5.86, con(gd, carton=1)), (6.04, se), (6.20, se)], T_CAJ, suma=suma)
def fx_caja(t, W, pos):
    d = {}
    # plegada en las manos
    if .60 < t < T_POP - .04 or T_FUE + .06 < t < 5.88:
        k = suave((t - .60)/.06) if t < 3 else suave((t - T_FUE - .06)/.05)*(1 - suave((t - 5.80)/.07)); dos_ = tramo(t, .80, 1.44, .10, .02) if t < 3 else 1 - suave((t - 5.64)/.12); cD, cI = palma_c(W, pos, 'D'), palma_c(W, pos, 'I'); c = mz(cD + V(-.02, -.02, .02), (cD + cI)/2 + V(0, .03, .02), dos_); T_ = W['Torso']; d['CajaP'] = (c, T_ @ rx(math.radians(-14)), max(.002, 1.35*k))
    # abierta en el suelo
    u = suave((t - T_POP + .05)/.10)*(1 - suave((t - T_FUE)/.08))
    if u > .002:
        x = V(0, .012, CAJA_Z); gol = 1 + .10*campana(t, T_POP + .10, .08) - .06*campana(t, T_DEN + .02, .06); lat = .012*tramo(t, 2.05, 4.05, .2, .2)*math.sin(TAU*(t - 2.05)*1.45); ap = lambda i: 118 - 118*suave((t - T_POP - .02 - .03*i)/.16) + 14*campana(t, T_DEN + .03, .10) + 9*campana(t, 4.16, .07); R = rz(math.radians(lat*70)); d['CajaG'] = (x, R, np.array([u, max(.02, u*gol), u])); w, dd, h = GV.CAJA['w'], GV.CAJA['d'], GV.CAJA['h']
        for i, (S, D_, p_) in enumerate(((V(1, 0, 0), V(0, 0, 1), dd), (V(1, 0, 0), V(0, 0, -1), dd), (V(0, 0, 1), V(1, 0, 0), w), (V(0, 0, 1), V(-1, 0, 0), w))): o = (D_*(p_ + .022)*u + V(0, h*u*gol, 0)); an = 32 - (118 - ap(i)) if False else 32 - ap(i); d[f'CajaS{i}'] = (x + R @ o, R @ eje_giro(cruz(D_, V(0, 1, 0)), math.radians(-an)), max(.002, u))
    d.update(polvo(t, T_POP + .02, V(0, .05, .05), 5, .8, .40, base=0, abre=.7)); d.update(corazones(t, 2.70, en_cab(W, pos, 0, .36, .10), 3, 1.0, .85)); u = (t - 4.10)/.42
    if 0 < u < 1: d['Admira'] = (en_cab(W, pos, 0, .62, .05), rz(-.10), 1.25*nace(u, .15, .2))
    return d

# ------------------------------------------------------------------------------ sentarse y dormir
CLS = (-.860, 1.080, .020)
def SEN(**k):
    """Sentada como se sientan las gatas: el lomo derecho, las dos zarpas juntas delante y la cola alrededor de los pies."""
    return con(P0(), **{**dict(arma=0, desliza=0, rueda=0, cadera=(0, -.560, -.120), giro=(2, 0, 0), torso=(8, 0, 0), cabeza=(-4, 0, 2), pieD=pie(.145, 0, .100, 0, 24), pieI=pie(-.145, 0, .100, 0, -24), manoD=palma('D', (.095, .065, .470), (-.05, -.08, .99), (0, -1, 0), .04, 'R', polo=(1.0, .1, -.6)), manoI=palma('I', (-.095, .065, .455), (.05, -.08, .99), (0, -1, 0), .04, 'R', polo=(1.0, .1, -.6)), espL=(1, *CLS, *EJ_C, .30, 0, 1), sonrie=(.5, .5), parpadoD=.22, parpadoI=.22, colaF=(0, 0, 1, 0), cola=(-3, 9, 0), tela=(.15, 84)), **k})
T_SEN, T_SENL, T_PAR_ = 1.10, 5.0, .95
def _sienta():
    q = con(P0(), cadera=(0, -.200, -.030), giro=(8, 0, 0), torso=(12, -4, 0), **{**reves(CLS, EJ_C, (.42, -.05, .90), (.30, 0, 1), polo=(1.0, -.45, -.45)), 'espL': (1, *CLS, *EJ_C, .30, 0, 1)}); m_ = SEN(cadera=(0, -.440, -.150), giro=(18, 0, 0), torso=(26, 0, 0), cabeza=(-6, 0, 0), manoD=palma('D', (.170, .260, .520), (0, -.5, .85), (0, -.9, -.4), .1, 'R', polo=(1.0, .1, -.6)), manoI=palma('I', (-.300, .420, .460), (0, -.5, .85), (0, -.9, -.4), .1, 'R', polo=(1.0, .1, -.6)), colaF=(0, .4, .4, 0))
    return claves([(0, P0()), (.17, SUBE()), (.34, q), (.62, m_), (.84, SEN(cadera=(0, -.580, -.115), torso=(12, 0, 0), cabeza=(2, 0, 2), parpadoD=.6, parpadoI=.6)), (T_SEN, p_sentado(0.0))])
def p_sentado(t):
    T = T_SENL; b = aire(t, T/2); s = seno(t, T); gi = curva([(0, 0), (.9, 20), (2.0, 22), (2.7, -14), (3.9, -16), (5.0, 0)], t); p = SEN(); mas(p, torso=(-1.8*b, 0, .6*s), cabeza=(-1.0*b, gi, 2*s), respira=1.2*b, mirada=(gi*.25, 0), parpadoD=.85*parpadeo(t, 1.3, 4.5) + .75*campana(t, 3.2, .40), parpadoI=.85*parpadeo(t, 1.3, 4.5) + .75*campana(t, 3.2, .40), cola=(0, 0, 18*campana(t, 1.6, .4) + 16*campana(t, 3.7, .4)), orejaI=(0, 0, 22*campana(t, 2.4, .15))); return p
T_DUE, T_DOR, T_DES = 2.20, 4.0, .90
def DOR(**k):
    """Hecha un pan: la panza en el suelo, las zarpas adentro, el mentón encima y la cola tapándole la nariz."""
    return SEN(**{**dict(cadera=(0, -.600, -.160), giro=(44, 0, 0), torso=(30, 0, 0), cabeza=(-33, -4, 12), homb=(.02, -.03, -.02, -.02, -.03, -.02), parpadoD=1, parpadoI=1, sonrie=(.6, .6), boca=1, manoD=palma('D', (.060, .100, .500), (-.85, 0, .45), (0, -1, 0), .30, 'R', polo=(1.0, .3, -.3)), manoI=palma('I', (-.060, .100, .600), (.85, 0, .45), (0, -1, 0), .30, 'R', polo=(1.0, .3, -.3)), pieD=pie(.190, 0, .100, 0, 30), pieI=pie(-.190, 0, .100, 0, -30), orejaD=(6, 12, 0), orejaI=(6, 12, 0)), **k})
def _duerme(): a = SEN(cabeza=(8, -4, 6), parpadoD=.72, parpadoI=.78); return claves([(0, p_sentado(0.0)), (.50, a), (.85, SEN(cabeza=(20, -5, 8), parpadoD=.96, parpadoI=.96, torso=(13, 0, 2))), (1.02, SEN(cabeza=(-2, 4, 2), parpadoD=.10, parpadoI=.10, cejaD=.1, cejaI=.1)), (1.30, a), (1.80, DOR(cadera=(0, -.580, -.150), giro=(26, 0, 0), torso=(26, 0, 0), cabeza=(-20, 0, 6), parpadoD=.9, parpadoI=.9)), (T_DUE, p_dormido(0.0))])
def p_dormido(t): T = T_DOR; b = aire(t, T/2, .45); p = DOR(); mas(p, cadera=(0, .010*b, 0), torso=(-2.0*b, 0, 0), cabeza=(1.0*b, 0, 1.0*b), respira=2.2*b, orejaD=(0, 0, 24*campana(t, 2.6, .14)), cola=(0, 0, 10*campana(t, 3.2, .3)), gola=.03*b); return p
def fx_dormido(t, W, pos): return {f'Zeta{i}': (en_cab(W, pos, .30, .22, .20) + V(.30*u + .07*math.sin(TAU*u), .85*u, .08), rz(-.35*math.sin(TAU*u)), nace(u, .2, .4)*(1.1 + 1.4*u)) for i in range(3) for u in ((t/T_DOR*2 + i/3) % 1.0,)}
def _despierta(): z = SEN(cadera=(0, -.520, -.120), giro=(0, 0, 0), torso=(2, 0, 0), cabeza=(-8, 0, 0), parpadoD=-.12, parpadoI=-.12, cejaD=.3, cejaI=.3, gola=.7, eriza=.8, pupila=1.2, boca=8, orejaD=(-10, -4, 0), orejaI=(-10, -4, 0)); return claves([(0, p_dormido(0.0)), (.12, z), (.30, z), (T_DES, p_sentado(0.0))])
def _para():
    a = SEN(cadera=(0, -.440, -.060), giro=(22, 0, 0), torso=(28, 0, 0), cabeza=(-8, 0, 0), manoD=palma('D', (.200, .200, .520), (0, -.4, .9), (0, -.9, -.4), .1, 'R', polo=(1.0, .1, -.6)), manoI=palma('I', (-.520, .640, .320), (-.2, .3, .9), (-.2, -.9, .2), .3, 'R', polo=(1.0, -.1, -.6)), colaF=(.3, 0, .4, 0)); q = {**reves(CLS, EJ_C, (.42, -.05, .90), (.30, 0, 1), polo=(1.0, -.45, -.45)), 'espL': (1, *CLS, *EJ_C, .30, 0, 1)}; b = con(P0(), cadera=(0, -.200, -.010), giro=(10, 0, 0), torso=(14, 0, 0), **q)
    return claves([(0, p_sentado(0.0)), (.26, a), (.48, b), (.52, con(b, espL=(0, *q['espL'][1:]))), (.72, SUBE()), (T_PAR_, P0())])

def clips():
    II = ('I', 'I')
    return [('Saludo', T_SAL_, _saludo(), None, 30, II), ('Risa', T_RIS, _risa(), fx_risa, 30, II), ('Enojo', T_ENO, _enojo(), fx_enojo, 30, II), ('Tristeza', T_TRI, _tristeza(), fx_tristeza, 30, II), ('Sorpresa', T_SOR, _sorpresa(), fx_sorpresa, 60, II), ('Carino', T_CAR, _carino(), fx_carino, 30, II), ('Orgullo', T_ORG, _orgullo(), fx_orgullo, 30, II), ('Baile_loop', T_BAI, p_baile, fx_baile, 30, '-'), ('Planta', T_PLA, _planta(), None, 30, ('I', '-')), ('Recoge', T_REC, _recoge(), None, 30, ('-', 'I')),
            ('Se_lame', T_LAM, _lamer(), None, 30, II), ('Se_afila', T_AFI, _afila(), fx_afila, 30, II), ('Se_estira', T_ESTI, _estira(), None, 30, II), ('Acecha', T_POL, _acecha(), fx_acecha, 30, II), ('Caja', T_CAJ, _caja(), fx_caja, 30, II),
            ('Se_sienta', T_SEN, _sienta(), None, 30, ('I', '-')), ('Sentado_loop', T_SENL, p_sentado, None, 30, '-'), ('Se_para', T_PAR_, _para(), None, 30, ('-', 'I')), ('Se_duerme', T_DUE, _duerme(), None, 30, '-'), ('Dormido_loop', T_DOR, p_dormido, fx_dormido, 30, '-'), ('Despierta', T_DES, _despierta(), None, 30, '-')]
