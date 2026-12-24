"""El Maine Coon jugable, cuando no pelea: las emociones y lo que hace si lo dejan solo.

En público es un rey; cuando cree que nadie lo ve, se le sale el gatito. El juego decide cuál va (juego3d/jugador/personaje_vivo.gd). Para lo que pide las
dos manos, clava el mandoble a su derecha y lo recoge al terminar. Lo que flota (corazones, gotas, la nubecita) está para que se entienda también de espaldas.
"""
from maine_coon_clips import *
import maine_coon_clips as C

QC = (-.960, 1.290, .130); CL = dict(espL=(1, *QC, .05, -1, .04, .30, 0, 1))                                             # el mandoble clavado
def EN_MANGO(**k): return con(P0(), **{**espada(QC, (.05, -1, .04), (.30, 0, 1), d=(.45, .1, .85), polo=(1.0, -.5, -.4)), **k})
def gesto(K, T, suma=None, entra=.26, sale=.30, **k):
    """Clava el mandoble, hace lo suyo con las dos manos y lo vuelve a tomar."""
    q = {a: v for a, v in EN_MANGO().items()}; ini = con(q, cadera=(0, -.075, 0), torso=(8, -4, 0), cabeza=(2, 0, 0)); return claves([(0, P0()), (entra*.25, con(P0(), **espada((-.560, 1.380, .560), (-.72, .60, .10), (0, 0, 1), d=(.4, .3, .8), polo=(1.0, -.2, -.5)))), (entra*.55, con(P0(), **espada((-.760, 1.540, .420), (-.55, -.10, .82), (0, 0, 1), d=(.4, .3, .8), polo=(1.0, -.2, -.5)))), (entra, con(ini, **CL))] + K + [(T - sale, con(ini, torso=(5, -4, 0), **CL)), (T - sale + .02, ini), (T - sale*.62, con(P0(), **espada((-.760, 1.500, .420), (-.55, .10, .82), (0, 0, 1), d=(.4, .3, .8), polo=(1.0, -.2, -.5)))), (T - sale*.28, con(P0(), **espada((-.560, 1.330, .560), (-.72, .60, .10), (0, 0, 1), d=(.4, .3, .8), polo=(1.0, -.2, -.5)))), (T, P0())], suma=suma, **k)
def LI(**k): return con(P0(), **{**dict(manoI=SUELTA), **CL, **k})                                                      # las dos manos libres, el mandoble clavado
def corazones(t, t0, c, n=3, dura=1.0, e=1.0): return {f'Corazon{i}': (np.asarray(c, float) + V(.16*(i - 1) + .05*math.sin(6*u + i), .08 + .50*u, .05*i), ry(.6*math.sin(4*u + i)), e*nace(u, .15, .3)*(1.15 - .2*i)) for i in range(n) for u in ((t - t0 - .15*i)/dura,) if 0 < u < 1}
def notas(t, t0, t1, W, pos, T=.8, x=.40):
    d = {}
    for i in range(3):
        for k in range(int((t1 - t0)/T/1.5) + 2):
            s0 = t0 + T*.5*i + T*1.5*k; u = (t - s0)/(T*1.35)
            if 0 < u < 1 and s0 < t1: sg = 1 if (i + k) % 2 else -1; d[f'Nota{i}'] = (en_cab(W, pos, sg*x, .30, .12) + V(sg*.16*u + .05*math.sin(7*u), .42*u, 0), rz(-.30*math.sin(6*u)) , nace(u, .18, .35)*1.25)
    return d

# ------------------------------------------------------------------------------ emociones
T_SAL_ = 1.90
def _saludo():
    """Levanta la zarpa, saluda y te guiña un ojo."""
    s = con(P0(), cadera=(-.020, -.020, 0), giro=(0, 4, 2), torso=(-4, -4, -7), cabeza=(-6, 0, -9), manoD=palma('D', (.700, 1.640, .260), (.10, 1, .05), (0, 0, 1), .05, 'T', polo=(1.0, -.7, -.3)), sonrie=(1, .7), boca=8, parpB=(.5, .5), cejaD=.16, colaF=(.8, 0, 0, 0), orejaD=(0, 8, 0)); g = con(s, parpadoD=1, parpB=(1, .6), cabeza=(-4, 0, -13), sonrie=(1, .8), boca=5)
    def suma(p, t):
        k = tramo(t, .28, 1.50, .10, .14); w = math.sin(TAU*(t - .28)*2.6)*k; e = E_['e']; q = p['manoD']; R = rz(-math.radians(24*w)); q[3:6], q[6:9] = R @ q[3:6], R @ q[6:9]; q[0] += .075*w; p['cola'][1] += 12*math.sin(TAU*t*1.3)*k
    return claves([(0, P0()), (.26, s), (.70, s), (.80, g), (1.12, g), (1.24, s), (1.50, s), (T_SAL_, P0())], suma=suma)
T_RIS = 2.40
def _risa():
    """Se ríe con la panza: la cabeza atrás, una mano en la barriga y una lágrima que se seca al final."""
    a = con(P0(), cadera=(0, -.060, 0), giro=(2, 0, 0), torso=(-9, 0, -2), cabeza=(-17, 0, 3), boca=30, sonrie=(1, 1), feliz=1.0, cejaD=.2, cejaI=.2, manoD=palma('D', (.120, 1.010, .400), (-.95, .10, .15), (0, 0, -1), .15, 'T'), colaF=(.5, 0, 0, 0), orejaD=(-4, 10, 0), orejaI=(-4, 10, 0)); b = con(a, torso=(17, 0, 2), cabeza=(9, 0, -4), cadera=(0, -.110, 0)); c = con(P0(), torso=(2, 0, -3), cabeza=(4, 6, -6), feliz=1.0, sonrie=(1, 1), boca=6, manoD=palma('D', (.230, 1.660, .520), (-.45, .85, -.2), (-.3, 0, -1), .5, 'C', polo=(1.0, -.6, -.2)))
    def suma(p, t): k = tramo(t, .22, 1.78, .10, .20); w = math.sin(TAU*t*5.6); mas(p, boca=11*k*w, cadera=(0, .018*k*w, 0), torso=(2.4*k*math.sin(TAU*t*5.6 - .7), 0, 0), cabeza=(2.8*k*math.sin(TAU*t*5.6 - 1.1), 0, 0), respira=1.0*k*w, manoI=mm(0, .014*k*w, 0), gola=.06*k*max(0, w)); p['cola'][1] += 10*math.sin(TAU*t*2.2)*k
    return claves([(0, P0()), (.24, a), (.80, a), (1.10, b), (1.50, a), (1.78, a), (2.00, c), (2.16, con(c, cabeza=(4, 6, -8))), (T_RIS, P0())], suma=suma)
def fx_risa(t, W, pos):
    d = {}
    for i, (t0, sg) in enumerate(((.55, 1), (.95, -1), (1.40, 1))):
        u = (t - t0)/.55
        if 0 < u < 1: d[f'Gota{i}'] = (en_cab(W, pos, sg*.27, .10, .33) + V(sg*.42*u, .30*u - 1.05*u*u, .10*u), rz(-sg*(.9 - 1.9*u)), .80*nace(u, .12, .3))
    return d
T_ENO = 2.20
def _enojo():
    """Se pica: dos pisotones, la melena parada, la cola como látigo y el puño arriba."""
    b0 = dict(cenoD=17, cenoI=17, parpadoD=.30, parpadoI=.30, parpB=(.4, .4), grune=(1, 1), sonrie=(-.4, -.4), orejaD=(-12, 24, -18), orejaI=(-12, 24, -18)); P_ = lambda y=0.0, z=.40: puño('D', (.560, 1.420 + y, z), (-.25, .35, -.90), (.05, .92, .35), 'T', polo=(1.0, -.8, -.3))
    a = con(P0(), cadera=(0, -.055, 0), giro=(3, -4, 0), torso=(8, 0, 0), cabeza=(5, 0, 0), boca=10, gola=.55, manoD=P_(), **b0); p1 = con(a, pieD=pie(.090, .200, .130, 0, 24, -8), cadera=(-.060, -.040, 0), torso=(4, 0, -7), manoD=P_(.10)); p2 = con(a, cadera=(.010, -.125, 0), torso=(14, 0, 2), cabeza=(8, 0, 0), manoD=P_(-.16), boca=20, gola=.75); r = con(a, torso=(-4, 0, 0), cabeza=(-9, 0, 0), boca=30, gola=.85, manoD=P_(.04))
    def suma(p, t): k = tramo(t, .20, 1.90, .15, .2); p['cola'][1] += 34*math.sin(TAU*t*2.5)*k; p['cola'][2] += 18*math.sin(TAU*t*2.5 - .8)*k; q = tramo(t, 1.22, 1.78, .06, .1); mas(p, cabeza=(1.6*q*math.sin(TAU*t*15), 0, 1.4*q*math.sin(TAU*t*12)), boca=2*q*math.sin(TAU*t*17), manoD=mm(0, .03*q*math.sin(TAU*t*9), 0))
    return claves([(0, P0()), (.20, a), (.38, p1), (.50, p2), (.66, con(p2, cadera=(0, -.09, 0))), (.82, p1), (.94, p2), (1.10, con(p2, cadera=(0, -.10, 0))), (1.24, r), (1.74, r), (T_ENO, P0())], suma=suma)
def fx_enojo(t, W, pos):
    d = junta(polvo(t, .495, V(.24, .05, .16), 4, .70, .40, base=0, abre=.5), polvo(t, .935, V(.24, .05, .16), 4, .70, .40, base=4, abre=.5)); u = (t - .28)/1.62
    if 0 < u < 1: d['Vena'] = (en_cab(W, pos, .30, .50, .10), ry(.25), nace(u, .10, .10)*(1.55 + .28*math.sin(TAU*t*3.2)))
    return d
T_TRI = 3.60
def _tristeza():
    """Se le cae el mundo: el mandoble a la rastra, las orejas abajo, el labio que tiembla y su propia nubecita."""
    e_ = espada((-.560, .900, .200), (-.34, -.62, .70), (0, 0, 1), d=(.1, -.7, .7), polo=(1.0, -.2, -.5)); a = con(P0(), cadera=(0, -.110, -.030), giro=(6, 0, 0), torso=(17, 0, 0), cabeza=(20, 0, 5), parpadoD=.30, parpadoI=.30, cenoD=-17, cenoI=-17, cejaD=.16, cejaI=.16, pupila=1.15, sonrie=(-1, -1), orejaD=(14, 42, 0), orejaI=(14, 42, 0), manoD=mano((.500, .800, .160), (-.2, .1, .97), (.05, -.98, .1), .3, 'T', polo=(1.0, -.2, -.7)), **e_, colaF=(0, 1, 0, 0), cola=(0, 0, 0), gola=-.10, nariz=0); b = con(a, cabeza=(7, 4, 8), torso=(12, 0, 0), parpadoD=.16, parpadoI=.16); c = con(a, cabeza=(25, -4, -5), torso=(21, 0, 0), parpadoD=.85, parpadoI=.85)
    def suma(p, t): q = tramo(t, .75, 2.75, .2, .2); mas(p, boca=2.2*q*max(0, math.sin(TAU*t*6.5)), nariz=-4*q*campana(t, 2.05, .10)); h = tramo(t, 1.95, 2.15, .05, .08); mas(p, torso=(-5*h, 0, 0), respira=1.6*h)
    return claves([(0, P0()), (.42, a), (1.05, a), (1.40, b), (2.10, b), (2.45, c), (2.95, c), (T_TRI, P0())], suma=suma)
def fx_tristeza(t, W, pos):
    d = {}; k = tramo(t, .35, 3.05, .30, .25); c = en_cab(W, pos, 0, 0, 0)*V(1, 0, 1) + V(.0, 2.62 + .03*math.sin(TAU*t*.7), .02)
    if k > .01:
        d['Nube'] = (c, I3, 1.55*k)
        for i in range(6): u = (t*1.55 + i/6*1.0 + .37*i) % 1.0; d[f'Lluvia{i}'] = (c + V(-.24 + .096*i, -.10 - 1.25*u, .10*math.sin(i*2.4)), I3, 1.15*k*nace(u, .12, .18))
    for i, (t0, sg) in enumerate(((1.10, 1), (1.85, -1), (2.40, 1))):
        u = (t - t0)/.95; x0 = V(sg*.185, -.055, .330)
        if 0 < u < 1: d[f'Gota{i}'] = (en_cab(W, pos, x0[0], x0[1] - .16*min(1, u*1.7), x0[2] + .03*min(1, u*1.7)) - V(0, 1.7*max(0, u - .58)**2*3, 0), I3, .62*nace(u, .25, .12))
    return d
T_SOR = 1.60
def _sorpresa():
    """¡! Salta para atrás con todos los pelos parados y la cola de escobillón. Después se acuerda de que es un rey."""
    a = con(P0(), raiz=(0, .140, -.050), cadera=(0, .030, 0), giro=(-6, 0, 0), torso=(-9, 0, 0), cabeza=(-5, 0, 0), boca=26, parpadoD=-.14, parpadoI=-.14, cenoD=-9, cenoI=-9, cejaD=.32, cejaI=.32, sonrie=(-.3, -.3), pupila=.002, gola=.95, eriza=1.0, colaF=(1, 0, 0, 0), pieD=pie(.110, .100, .060, 0, 26, 24), pieI=pie(-.110, .070, -.020, 0, -26, 30), manoD=palma('D', (.780, 1.420, .260), (.45, .75, .35), (-.2, 0, 1), -.02, 'T'), orejaD=(-10, -6, 0), orejaI=(-10, -6, 0)); b = con(a, raiz=(0, 0, -.050), cadera=(0, -.130, -.030), torso=(2, 0, 0), pieD=pie(.110, 0, .060, 0, 26), pieI=pie(-.110, 0, -.060, 0, -26)); c = con(b, cadera=(0, -.075, -.030), torso=(-4, 0, 0), boca=16); d = con(P0(), torso=(5, 0, 0), cabeza=(8, 16, 0), parpadoD=.75, parpadoI=.75, boca=7, sonrie=(-.1, .2), gola=.15, manoD=palma('D', (.150, 1.200, .400), (-.95, .10, .1), (0, 0, -1), .1, 'T'))
    def suma(p, t): k = tramo(t, .22, .86, .05, .15); mas(p, cabeza=(0, 1.2*k*math.sin(TAU*t*17), 0), torso=(0, 1.0*k*math.sin(TAU*t*17 + 1), 0))
    return claves([(0, P0()), (.10, a), (.18, con(a, raiz=(0, .150, -.050))), (.29, b), (.40, c), (.84, c), (1.06, d), (1.26, d), (T_SOR, P0())], suma=suma)
def fx_sorpresa(t, W, pos): u = (t - .07)/.95; return {'Admira': (en_cab(W, pos, 0, .60 + .10*math.sin(math.pi*min(1, u*3)), .05), rz(-.10), nace(u, .10, .2)*(1.45 + .55*campana(u, .10, .10)))} if 0 < u < 1 else {}
T_CAR = 3.40
def _carino():
    """Amasa el aire con las dos zarpas, ronronea y se le sale todo el gatito."""
    A = lambda l, y, z, ci: palma(l, ((1 if l == 'D' else -1)*.170, 1.080 + y, .560 + z), (0, .35, .94), (0, -1, .35), ci, 'T', polo=(1.0, -.6, -.4)); a = LI(cadera=(0, -.070, 0), giro=(2, 0, 0), torso=(5, 0, 0), cabeza=(-3, 0, 8), feliz=1.0, sonrie=(1, 1), rubor=1.0, manoD=A('D', 0, 0, .3), manoI=A('I', 0, 0, .3), colaF=(1, 0, 0, 0), orejaD=(4, 12, 0), orejaI=(4, 12, 0)); fin = LI(cabeza=(-2, 0, -4), sonrie=(1, .6), rubor=.6)
    def suma(p, t):
        k = tramo(t, .50, 2.86, .20, .20); a_ = TAU*(t - .50)*1.45; s = math.sin(a_)
        for l, w in (('D', s), ('I', -s)): mas(p, **{'mano' + l: (0, -.075*k*w, .035*k*w, *[0]*6, .34*k*w, *[0]*6, .2*k*w)})
        mas(p, cadera=(.022*k*s, .010*k*abs(s), 0), torso=(0, 4*k*s, -3.0*k*s), cabeza=(1.5*k*math.cos(2*a_), 0, 6*k*math.sin(a_*.5)), cola=(0, 10*k*math.sin(a_*.5), 22*k*math.sin(a_*.5 + .6)), respira=.9*k*math.sin(TAU*t*9), gola=.05*k*math.sin(TAU*t*9))
    return gesto([(.52, a), (2.80, con(a, cabeza=(-6, 0, -7))), (2.96, fin)], T_CAR, suma=suma)
def fx_carino(t, W, pos): c = en_cab(W, pos, 0, .36, .10); return junta({}, *[corazones(t, t0, c + V(dx, 0, 0), 3, 1.0, .95) for t0, dx in ((.75, .10), (2.00, -.10))])
T_ORG = 2.90
def _orgullo():
    """La pose que ensaya frente al espejo: el mandoble clavado, el pecho afuera, la melena al viento y el brillo en el colmillo."""
    a = con(P0(), cadera=(-.040, -.010, 0), giro=(-2, 10, 3), torso=(-10, 4, -5), cabeza=(-9, 22, 3), pieD=pie(.110, 0, .200, 0, 26), pieI=pie(-.060, 0, -.060, 0, -22), manoD=CINTURA, **espada((-.690, 1.430, .420), (.02, -1, .06), (1, 0, 0), uq=-.23, d=(.45, .1, .85), polo=(1.0, -.2, -.6)), sonrie=(1, .35), parpadoD=.26, parpadoI=.32, cejaD=.14, gola=.12, colaF=(.55, 0, 0, 0)); b = con(a, cabeza=(-8, -10, -3), sonrie=(1, .8), boca=3, grune=(.55, 0), parpadoD=.20, parpadoI=.34)
    def suma(p, t): k = tramo(t, .35, 2.45, .35, .30); p['viento'][0] += 1.35*k*(1 + .35*math.sin(TAU*t*1.1)); mas(p, respira=1.5*k, gola=.05*k*math.sin(TAU*t*1.7), cola=(0, 8*k*math.sin(TAU*t*.7), 10*k*math.sin(TAU*t*.7 + 1)))
    baja = lambda y: con(P0(), **espada((-.640, y, .400), (-.55, -.10, .82), (0, 0, 1), d=(.4, .3, .8), polo=(1.0, -.2, -.5)))          # del hombro al suelo, por afuera
    return claves([(0, P0()), (.17, baja(1.560)), (.36, a), (1.25, a), (1.50, b), (2.35, b), (2.62, baja(1.500)), (T_ORG, P0())], suma=suma)
def fx_orgullo(t, W, pos): u = (t - 1.58)/.62; return {'Destello0': (en_cab(W, pos, .066, -.215, .470), rz(1.6*u), 1.55*nace(u, .30, .55))} if 0 < u < 1 else {}
T_BAI, T_PLA, T_REC = 2.00, .40, .46
def _planta(): a = p_baile(0.0); q = con(EN_MANGO(), cadera=(0, -.075, 0), torso=(8, -4, 0), cabeza=(2, 0, 0)); return claves([(0, P0()), (.065, con(P0(), **espada((-.560, 1.380, .560), (-.72, .60, .10), (0, 0, 1), d=(.4, .3, .8), polo=(1.0, -.2, -.5)))), (.145, con(P0(), **espada((-.760, 1.540, .420), (-.55, -.10, .82), (0, 0, 1), d=(.4, .3, .8), polo=(1.0, -.2, -.5)))), (.26, con(q, **CL)), (T_PLA, a)])
def _recoge(): q = con(EN_MANGO(), cadera=(0, -.075, 0), torso=(5, -4, 0), cabeza=(2, 0, 0)); return claves([(0, p_baile(0.0)), (.14, con(q, **CL)), (.16, q), (.27, con(P0(), **espada((-.760, 1.500, .420), (-.55, .10, .82), (0, 0, 1), d=(.4, .3, .8), polo=(1.0, -.2, -.5)))), (.36, con(P0(), **espada((-.560, 1.330, .560), (-.72, .60, .10), (0, 0, 1), d=(.4, .3, .8), polo=(1.0, -.2, -.5)))), (T_REC, P0())])
def p_baile(t):
    """Cuatro tiempos: rebota, menea la cintura y saca una zarpa para cada lado. La cola lleva el ritmo."""
    T = T_BAI; f = t/T*4; b = abs(math.sin(math.pi*f)); s = math.sin(math.pi*f/1.0 + math.pi/2); w = math.sin(TAU*t/T); q = math.sin(TAU*t/T*2); k = .5 + .5*math.sin(TAU*t/T + .3); k = suave(suave(k))
    A = lambda l, u: palma(l, mz(V((1 if l == 'D' else -1)*.420, 1.020, .420), V((1 if l == 'D' else -1)*.760, 1.700, .200), u), mz(V((1 if l == 'D' else -1)*-.30, .50, .80), V((1 if l == 'D' else -1)*.35, .92, .10), u), (0, -.1, 1), .30 - .25*u, 'T', polo=(1.0, -.7, -.3))
    p = LI(cadera=(.055*w, -.105 + .060*b, 0), giro=(2, 13*w, 7*w), torso=(-2, -17*w, -11*w), cabeza=(-5 + 7*(1 - b), 9*w, -8*w), feliz=float(.25 < t/T < .75), parpadoD=.10, parpadoI=.10, sonrie=(1, 1), boca=9 + 9*b, manoD=A('D', k), manoI=A('I', 1 - k), pieD=pie(.110, 0, .050, 26*max(0, -w), 26), pieI=pie(-.110, 0, -.010, 26*max(0, w), -26), colaF=(.75, 0, 0, 0), cola=(0, 24*w, 26*math.sin(TAU*t/T - .8)), orejaD=(-6*b, 0, 0), orejaI=(-6*b, 0, 0), gola=.06*b); return p
def fx_baile(t, W, pos):
    d = {}
    for i in range(3): u = (t/T_BAI + i/3) % 1.0; sg = 1 if i % 2 else -1; d[f'Nota{i}'] = (en_cab(W, pos, 0, 0, 0)*V(1, 0, 1) + V(sg*(.46 + .14*u) + .05*math.sin(TAU*u*1.5), 1.95 + .62*u, .05), rz(-.32*math.sin(TAU*u*1.5)), 1.35*nace(u, .16, .30))
    return d

# ------------------------------------------------------------------------------ cuando cree que nadie lo ve
T_LAM = 3.60
def _lamer():
    """Se lame la zarpa y se la pasa por la oreja, muy concentrado."""
    a = con(P0(), torso=(6, 6, 0), cabeza=(17, 10, 4), parpadoD=.62, parpadoI=.62, boca=10, sonrie=(.3, .3), manoD=palma('D', (.080, 1.480, .640), (-.45, .80, .30), (0, .25, -1), .30, 'C', polo=(1.0, -.9, .1))); b = con(a, cabeza=(16, -8, 15), manoD=palma('D', (.330, 1.960, .260), (-.50, .75, -.35), (-.25, -.35, -.9), .30, 'C', polo=(1.0, -.4, .2)), boca=0, parpadoD=.95, parpadoI=.70); b2 = con(b, cabeza=(20, -4, 19), manoD=palma('D', (.290, 1.720, .440), (-.55, .70, -.35), (-.25, -.35, -.9), .30, 'C', polo=(1.0, -.5, .2)), orejaD=(28, 10, 0)); m_ = con(P0(), cabeza=(0, -14, 0), mirada=(-6, 0), parpadoD=.05, parpadoI=.05, cejaD=.18, cejaI=.18, sonrie=(-.1, -.1))
    def suma(p, t):
        for c in (.60, .95, 1.30): k = campana(t, c, .17); p['lengua'][0] += 1.3*k; p['lengua'][1] += .5*k; mas(p, cabeza=(-9*campana(t, c + .05, .17), 0, 0), boca=8*k)
    return claves([(0, P0()), (.42, a), (1.48, a), (1.72, b), (1.95, b2), (2.18, b), (2.42, b2), (2.62, b), (2.88, m_), (3.16, m_), (T_LAM, P0())], suma=suma)
T_OVI = 5.00
def _ovillo():
    """Saca el ovillo del cinturón y juega: lo hace saltar de una zarpa a la otra. De pronto se da cuenta de que lo miran, lo esconde y silba."""
    P_ = lambda l, x, y, z=.56: palma(l, (x, y, z), ((-.35 if l == 'D' else .35), .30, .85), (0, 1, .1), .22, 'R', polo=(1.0, -.6, -.4)); sg = (.60, .20, .60, 1, .6); a = LI(cadera=(0, -.080, 0), giro=(2, 0, 0), torso=(8, 0, 0), cabeza=(14, 4, 4), manoD=P_('D', .230, 1.060), manoI=P_('I', -.230, 1.060), sonrie=(1, 1), pupila=1.1, parpadoD=-.02, parpadoI=-.02, cenoD=-8, cenoI=-8, colaF=(1, 0, 0, 0)); toma = LI(torso=(6, 14, -6), cabeza=(16, 26, 0), manoD=palma('D', (.360, .820, .200), (-.2, -.7, .6), (-1, 0, 0), .4, 'R')); z = LI(cadera=(0, -.030, 0), torso=(-4, 0, 0), cabeza=(-2, -20, 0), parpadoD=-.14, parpadoI=-.14, cejaD=.30, cejaI=.30, pupila=.002, sonrie=(-.2, -.2), boca=3, manoD=palma('D', (.300, .960, -.330), (-.8, -.3, -.2), (0, 0, 1), .5, 'T', polo=(1.0, 0, -1.0)), manoI=palma('I', (-.420, .960, .200), (.1, -.9, .4), (1, 0, 0), .3, 'T')); si = con(z, cabeza=(-13, 24, 5), mirada=(0, 9), parpadoD=.18, parpadoI=.18, boca=4)
    def suma(p, t):
        k = tramo(t, .86, 3.10, .15, .10); f = (t - .86)/.56; w = math.sin(math.pi*f); mas(p, cabeza=(-9*k*abs(w), 13*k*math.cos(math.pi*f), 4*k*math.cos(math.pi*f)), torso=(0, 5*k*math.cos(math.pi*f), 0))
        for l, q in (('D', max(0, math.cos(math.pi*f))), ('I', max(0, -math.cos(math.pi*f)))): p['mano' + l][1] += k*(.13*campana((f + (0 if l == 'D' else 1)) % 2, 0.06, .30) + .13*campana((f + (0 if l == 'D' else 1)) % 2, 2.0, .22) - .03)
    return gesto([(.56, toma), (.80, a), (3.12, a), (3.26, z), (3.66, z), (3.86, si), (4.52, si)], T_OVI, suma=suma)
def fx_ovillo(t, W, pos):
    d = {'Ovillo': (pos['Ovillo'], W['Ovillo'], .002)} if oculta_ovillo(t) else {}
    if .60 < t < 3.42:
        f = (t - .86)/.56; i = math.floor(f); u = f - i; xd, xi = palma_c(W, pos, 'D') + V(0, .135, .02), palma_c(W, pos, 'I') + V(0, .135, .02)
        if t < .86: x = palma_c(W, pos, 'D') + V(0, .135, .02)*suave((t - .60)/.2)
        elif t < 3.10: A, B = (xd, xi) if i % 2 == 0 else (xi, xd); x = mz(A, B, u) + V(0, .62*4*u*(1 - u)*.5, 0)
        else: x = palma_c(W, pos, 'D') + V(0, .12, -.02)
        s = suave((t - .60)/.10)*(1 - suave((t - 3.30)/.10)); d['OvilloG'] = (x, rz(-3.2*t) @ rx(2.1*t), 1.15*s); c = pos['Cinto'] + W['Cinto'] @ V(.250, -.02, .120); n = 10; X = [mz(c, x, k/n) - V(0, .30*4*(k/n)*(1 - k/n), 0) + V(.02*math.sin(k*1.3 + 5*t), 0, 0) for k in range(n + 1)]
        for k in range(n): v = X[k + 1] - X[k]; L = np.linalg.norm(v); d[f'Hebra{k}'] = ((X[k] + X[k + 1])/2, lleva(Z_, v/L), min(1.6, L/.150)*s)
    u = (t - 3.20)/.42
    if 0 < u < 1: d['Admira'] = (en_cab(W, pos, 0, .62, .05), rz(-.10), 1.25*nace(u, .15, .2))
    return junta(d, notas(t, 3.92, 4.45, W, pos, .42, .34))
def oculta_ovillo(t): return .60 < t < 3.36                                                                            # el del cinturón no está mientras juega con él
T_PEI = 3.20
def _peina():
    """Se peina la melena con las garras, de un lado y del otro, y queda conforme."""
    H = lambda l, y, z, x=.36: palma(l, ((1 if l == 'D' else -1)*x, 1.700 + y, .100 + z), ((-.25 if l == 'D' else .25), .70, -.65), ((-1 if l == 'D' else 1), 0, -.2), .45, 'C', polo=(1.0, -.4, -.2)); a = con(P0(), cabeza=(-4, -16, 13), torso=(-2, -4, -3), parpadoD=.60, parpadoI=.60, sonrie=(.8, .5), manoD=H('D', .170, .02)); b = con(a, cabeza=(-6, -20, 9), manoD=H('D', -.180, .10, .43)); f = con(P0(), cabeza=(-8, 14, -4), torso=(-6, 6, -3), sonrie=(1, .6), parpadoD=.24, parpadoI=.38, cejaD=.18, gola=.16, manoD=CINTURA)
    def suma(p, t): p['gola'][0] += .10*tramo(t, .4, 1.9, .1, .1)*(.5 + .5*math.sin(TAU*t*1.7))
    return claves([(0, P0()), (.40, a), (.72, b), (.98, a), (1.30, b), (1.56, a), (1.88, b), (2.20, f), (2.75, f), (T_PEI, P0())], suma=suma)
def fx_peina(t, W, pos): return {f'Destello{i}': (en_cab(W, pos, *x), rz(1.5*u), e*nace(u, .3, .5)) for i, (t0, x, e) in enumerate(((2.26, (.36, .22, .12), 1.3), (2.44, (-.34, .04, .20), 1.0), (2.60, (.10, .42, .12), 1.1))) for u in ((t - t0)/.5,) if 0 < u < 1}
T_ESTI = 3.20
def _estira():
    """Un bostezo gigante con estirón: se le ve hasta la última muela."""
    a = LI(cadera=(0, -.050, 0), torso=(6, 0, 0), cabeza=(6, 0, 0), manoD=puño('D', (.360, 1.330, .300), (-.2, .4, -.9), (-.1, .9, .2), 'T'), manoI=puño('I', (-.360, 1.330, .300), (.2, .4, -.9), (.1, .9, .2), 'T'), parpadoD=.7, parpadoI=.7, boca=10); g = LI(cadera=(0, .030, .040), giro=(-6, 0, 0), torso=(-20, 0, 0), cabeza=(-22, 0, 6), pieD=pie(.070, 0, .060, 22, 22), pieI=pie(-.050, 0, -.030, 22, -20), manoD=puño('D', (.560, 1.860, -.060), (-.2, .1, -.95), (.1, .97, .1), 'T', polo=(1.0, -.1, -.3)), manoI=puño('I', (-.620, 1.780, -.100), (.2, .1, -.95), (-.1, .97, .1), 'T', polo=(1.0, -.1, -.3)), parpadoD=1, parpadoI=1, boca=46, lengua=(.5, -.4), sonrie=(0, 0), gola=.25, orejaD=(-6, 30, 0), orejaI=(-6, 30, 0), colaF=(.25, 0, 0, .35), cola=(6, 0, 20)); r = LI(cadera=(0, -.060, 0), torso=(8, 0, 0), cabeza=(10, 0, -4), parpadoD=.60, parpadoI=.70, manoD=mano((.500, .830, .120), (-.2, .1, .97), (.05, -.98, .1), .3, 'T', polo=(1.0, -.2, -.7)), sonrie=(.5, .5))
    def suma(p, t): k = tramo(t, .95, 1.80, .10, .10); w = math.sin(TAU*t*13); mas(p, manoD=mm(0, .010*k*w, 0), manoI=mm(0, -.010*k*w, 0), cabeza=(0, 0, 1.2*k*w), torso=(0, 0, .8*k*w)); q = tramo(t, 2.15, 2.62, .08, .08); mas(p, boca=7*q*max(0, math.sin(TAU*t*3.6)), lengua=(.5*q*max(0, math.sin(TAU*t*3.6)), 0))
    return gesto([(.48, a), (.92, g), (1.82, con(g, cabeza=(-24, 0, -5))), (2.14, r), (2.66, r)], T_ESTI, suma=suma)
def SEN(**k):
    """Sentado en el suelo, con las piernas adelante, apoyado hacia atrás en una mano y la cola abrigándole los pies."""
    return con(**{**dict(cadera=(0, -.575, -.040), giro=(-12, 0, 0), torso=(12, 0, -2), cabeza=(2, 0, 2), pieD=pie(.100, .045, .440, 0, 30, -64), pieI=pie(-.100, .045, .440, 0, -30, -64), manoD=palma('D', (.300, .420, .420), (-.35, -.35, .85), (0, -1, 0), .25, 'R', polo=(1.0, .1, -.5)), manoI=palma('I', (-.620, .060, -.140), (-.45, 0, .85), (0, -1, 0), .02, 'R', polo=(1.0, .3, -.5)), espL=(1, -.940, 1.050, .000, .03, -1, .02, .30, 0, 1), sonrie=(.6, .3), colaF=(0, 0, 1, 0), tela=(.2, 86)), **k})
T_SEN, T_SENL, T_PAR_ = 1.10, 5.0, .95
def _sienta(): m_ = con(EN_MANGO(), cadera=(0, -.075, 0), torso=(8, -4, 0)); return claves([(0, P0()), (.075, con(P0(), **espada((-.560, 1.380, .560), (-.72, .60, .10), (0, 0, 1), d=(.4, .3, .8), polo=(1.0, -.2, -.5)))), (.17, con(P0(), **espada((-.760, 1.540, .420), (-.55, -.10, .82), (0, 0, 1), d=(.4, .3, .8), polo=(1.0, -.2, -.5)))), (.32, con(m_, **{**espada((-.930, 1.120, .060), (.05, -1, .04), (.30, 0, 1), d=(.45, .1, .85), polo=(1.0, -.5, -.4)), 'espL': (1, -.940, 1.050, .000, .03, -1, .02, .30, 0, 1)}, cadera=(0, -.200, -.040), giro=(12, 0, 0), torso=(16, 0, 0))), (.62, SEN(cola=(10, 42, 0), cadera=(0, -.430, -.080), giro=(4, 0, 0), torso=(22, 0, 0), pieD=pie(.090, 0, .200, 0, 26, 0), pieI=pie(-.090, 0, .200, 0, -26, 0), manoD=palma('D', (.420, .600, .240), (0, -.4, .9), (0, -1, 0), .1, 'R'), colaF=(0, .4, .5, 0))), (.84, SEN(cola=(5, 20, 0), cadera=(0, -.595, -.040), torso=(17, 0, -2), cabeza=(8, 0, 2), parpadoD=.55, parpadoI=.55)), (T_SEN, p_sentado(0.0))])
def p_sentado(t):
    T = T_SENL; b = aire(t, T/2); s = seno(t, T); gi = curva([(0, 0), (.7, -18), (1.9, -20), (2.6, 16), (3.9, 18), (5.0, 0)], t); p = SEN(); mas(p, torso=(-2.2*b, gi*.10, .8*s), cabeza=(-1.0*b, gi, 2*s), respira=1.2*b, mirada=(gi*.25, 0), parpadoD=.85*parpadeo(t, 1.1, 3.3, 4.6), parpadoI=.85*parpadeo(t, 1.1, 3.3, 4.6), cola=(0, 0, 16*campana(t, 1.5, .4) + 14*campana(t, 3.6, .4)), pieD=(0, 0, 0, 0, 0, 7*math.sin(TAU*t/T*3), 0, 0), pieI=(0, 0, 0, 0, 0, -6*math.sin(TAU*t/T*3 + .6), 0, 0), orejaI=(0, 0, 22*campana(t, 2.3, .15))); return p
T_DUE, T_DOR, T_DES = 2.20, 4.0, .90
def DOR(**k): return SEN(**{**dict(giro=(-8, 0, 0), torso=(22, 0, 5), cabeza=(33, -6, 13), parpadoD=1, parpadoI=1, sonrie=(.5, .5), boca=2, manoD=palma('D', (.120, .620, .400), (-.85, -.1, .4), (0, -1, 0), .3, 'R', polo=(1.0, .1, -.5)), manoI=palma('I', (-.130, .560, .400), (.85, -.1, .4), (0, -1, 0), .3, 'R', polo=(1.0, .1, -.5)), orejaD=(6, 14, 0), orejaI=(6, 14, 0)), **k})
def _duerme(): a = SEN(cabeza=(12, -4, 6), parpadoD=.72, parpadoI=.78); return claves([(0, p_sentado(0.0)), (.55, a), (.95, SEN(cabeza=(27, -5, 10), parpadoD=.96, parpadoI=.96, torso=(17, 0, 2))), (1.12, SEN(cabeza=(4, 4, 2), parpadoD=.10, parpadoI=.10, cejaD=.1, cejaI=.1)), (1.45, a), (T_DUE, p_dormido(0.0))])
def p_dormido(t): T = T_DOR; b = aire(t, T/2, .45); p = DOR(); mas(p, torso=(-4.5*b, 0, 0), cabeza=(-3.0*b, 0, 1.5*b), respira=2.4*b, boca=5*b, orejaD=(0, 0, 24*campana(t, 2.6, .14)), cola=(0, 0, 10*campana(t, 3.2, .3)), gola=.03*b); return p
def fx_dormido(t, W, pos): return {f'Zeta{i}': (en_cab(W, pos, .30, .22, .30) + V(.30*u + .07*math.sin(TAU*u), .85*u, .08), rz(-.35*math.sin(TAU*u)), nace(u, .2, .4)*(1.1 + 1.4*u)) for i in range(3) for u in ((t/T_DOR*2 + i/3) % 1.0 if True else 0,)}
def _despierta(): z = SEN(cadera=(0, -.540, -.040), torso=(-2, 0, 0), cabeza=(-8, 8, 0), parpadoD=-.12, parpadoI=-.12, cejaD=.3, cejaI=.3, gola=.7, eriza=.8, pupila=.002, boca=16, orejaD=(-10, -4, 0), orejaI=(-10, -4, 0)); return claves([(0, p_dormido(0.0)), (.09, z), (.26, z), (T_DES, p_sentado(0.0))])
def _para():
    a = SEN(cadera=(0, -.500, .020), giro=(16, 0, 0), torso=(30, 0, 0), cabeza=(0, 0, 0), pieD=pie(.100, 0, .180, 0, 28), pieI=pie(-.100, 0, .060, 0, -28), manoI=palma('I', (-.660, .460, .080), (-.2, -.2, .95), (0, -1, 0), .1, 'R'), manoD=palma('D', (.560, .520, .160), (.1, -.3, .95), (0, -1, 0), .2, 'R', polo=(1.0, .1, -.5))); b = con(P0(), cadera=(0, -.250, .010), giro=(14, 0, 0), torso=(20, 0, 0), **{**espada((-.940, 1.050, .000), (.03, -1, .02), (.30, 0, 1), d=(.45, .1, .85), polo=(1.0, -.5, -.4)), 'espL': SEN()['espL']}); c = con(P0(), cadera=(0, .010, 0), torso=(-5, 0, -3), **espada((-.720, 1.440, .440), (-.60, .30, .70), (0, 0, 1), d=(.4, .3, .8), polo=(1.0, -.2, -.5))); return claves([(0, p_sentado(0.0)), (.26, a), (.48, b), (.52, con(b, espL=(0, *SEN()['espL'][1:]))), (.72, c), (T_PAR_, P0())])

def clips():
    II = ('I', 'I')
    return [('Saludo', T_SAL_, _saludo(), None, 30, II), ('Risa', T_RIS, _risa(), fx_risa, 30, II), ('Enojo', T_ENO, _enojo(), fx_enojo, 30, II), ('Tristeza', T_TRI, _tristeza(), fx_tristeza, 30, II), ('Sorpresa', T_SOR, _sorpresa(), fx_sorpresa, 60, II), ('Carino', T_CAR, _carino(), fx_carino, 30, II), ('Orgullo', T_ORG, _orgullo(), fx_orgullo, 30, II), ('Baile_loop', T_BAI, p_baile, fx_baile, 30, '-'), ('Planta', T_PLA, _planta(), None, 30, ('I', '-')), ('Recoge', T_REC, _recoge(), None, 30, ('-', 'I')),
            ('Se_lame', T_LAM, _lamer(), None, 30, II), ('Ovillo', T_OVI, _ovillo(), fx_ovillo, 30, II), ('Se_peina', T_PEI, _peina(), fx_peina, 30, II), ('Se_estira', T_ESTI, _estira(), None, 30, II), ('Se_sienta', T_SEN, _sienta(), None, 30, ('I', '-')), ('Sentado_loop', T_SENL, p_sentado, None, 30, '-'), ('Se_para', T_PAR_, _para(), None, 30, ('-', 'I')), ('Se_duerme', T_DUE, _duerme(), None, 30, '-'), ('Dormido_loop', T_DOR, p_dormido, fx_dormido, 30, '-'), ('Despierta', T_DES, _despierta(), None, 30, '-')]
