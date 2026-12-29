"""El Mastín tibetano jugable, de Chamán: el tótem de las tres caras, la corona de ramas y el pajarito que le hizo nido en la cabeza (mastin_tibetano_clases.py). Las
habilidades son las del Golden retriever (juego/datos/habilidades.json); acá va cómo las hace él.

Quién es, así: el que escucha. No tiene apuro, habla con la montaña y le pide las cosas por favor. Camina derecho para no despertar al pajarito, que igual se despierta, y
cuando los dos miran para el mismo lado, es que va a pasar algo.

Los segundos salen del juego (golpe_arma.gd): las de tirar sueltan a los 0,20; Raíces, a los 0,50; Furia del roble, a los 0,60; Tormenta del espíritu y Bosque vivo, a los
0,80; Tótem, Semilla, Piel de roble y Gran espíritu, en el acto, y Toque sanador sale cuando termina de juntarlo (1 s).
El tótem va en el hueso de la maza, dado vuelta: la mano lo agarra con el pulgar para arriba, como se agarra un bastón. totem() lo pide por dónde va la mano, hacia dónde
queda lo alto y hacia dónde miran las caras. El pajarito tiene sus campos: paj (sube, gira, ladea, abre) y vuela (cuánto se fue del nido, dónde está, hacia dónde mira).
"""
from mastin_tibetano_clips import *
import mastin_tibetano_clips as C
from mastin_tibetano_clips import claves as _claves
from mastin_tibetano_pelea import rocas, copos, TG
import mastin_tibetano_pelea as PE

PIE_T, PUNTA_T = .835, 1.17                                                                                               # del puño al pie del tótem, y a la punta
def totem(Q, arriba=(0, 1, 0), caras=(0, 0, 1), d=None, ug=0.0, u2=None, d2=None, polo=(1.0, -.35, -.55), polo2=(1.0, -.35, -.55), w='R'):
    """El tótem en la mano derecha, que lo agarra en ug (0 = donde va el cordón). u2: dónde lo agarra la izquierda, si lo agarra."""
    e = E_['e']; Q, A = np.array(Q, float), uni(np.array(arriba, float)); D = CL._dedos('I', Q, A, d); RM = M_(A, cruz(D, A)) @ e.ma['I']['M'].T; f = np.array(caras, float); f = uni(f - A*np.dot(f, A)); r = dict(manoI=mano(Q - RM @ e.agarre['I'], A, D, 1.0, w, polo), desliza=ug, rueda=math.degrees(math.atan2(float(np.dot(f, cruz(A, D))), -float(np.dot(f, D)))), dosm=(0, -.115, 0, 0, 1), espL=SIN_MAZ)
    if u2 is not None: Q2 = Q + A*(u2 - ug); D2 = CL._dedos('D', Q2, A, d2); RM = M_(A, cruz(D2, A)) @ e.ma['D']['M'].T; r['manoD'] = mano(Q2 - RM @ e.agarre['D'], A, D2, 1.0, w, polo2)
    return r
def claves(K, **k):
    """Como siempre, pero el tótem gira por el lado corto."""
    ru = np.unwrap([float(p['rueda'][0]) for _, p in K], period=360); return _claves([(t, {**p, 'rueda': np.array([r])}) for (t, p), r in zip(K, ru)], **k)
def clavado(x, z, arriba=(0, 1, 0), caras=(.40, 0, .92), k=1): A = uni(np.array(arriba, float)); return (k, *(V(x, 0, z) + A*PIE_T), *(-A), *caras)                       # el tótem parado en el suelo, con el pie en (x, z)
def en_palo(l, T, u=0.0, d=(.62, -.10, .78), polo=(1.0, -.25, -.65)): A = -V(*T[4:7]); return puño(l, V(*T[1:4]) + A*u, A, (d[0]*(1 if l == 'I' else -1), d[1], d[2]), 'R', polo=polo)     # la mano l en el tótem clavado
SIN_P = dict(pta=SIN_PTA, asa=(0, 0, 0), arma=180.0)

# ------------------------------------------------------------------------------ los reposos
TOT = clavado(-.850, .400); PANZA = palma('D', (.240, .955, .545), (-.90, .16, .06), (-.10, -.10, -1), .22, polo=(1.0, -.30, -.30)) if E_ else None
def panza(**k): return palma('D', k.get('c', (.235, .930, .560)), (-.93, .16, .06), (-.10, -.14, -1), .20, polo=(1.0, -.35, -.25))
def QC(**k): return con(**{**dict(cadera=(.012, -.040, 0), giro=(0, 2, 1), torso=(-2, 0, 0), cabeza=(0, 0, 0), parpadoD=.36, parpadoI=.36, cenoD=-3, cenoI=-3, cejaD=.02, cejaI=.02, sonrie=(.30, .30), grune=(0, 0), pieD=pie(.100, 0, .060, 0, 20), pieI=pie(-.105, 0, -.030, 0, -24), espL=TOT, manoI=en_palo('I', TOT, .02), manoD=panza(), **SIN_P), **k})
T_QC = 6.0
def p_quieto(t):
    """Apoyado en su tótem, con una mano en la panza. El pajarito se asoma a mirar; él sube los ojos, sin mover la cabeza, y se le escapa la sonrisa."""
    T = T_QC; b = aire(t, T/2, .45); s = seno(t, T); par = parpadeo(t, .80, 4.95); k = tramo(t, 1.75, 4.25, .30, .40); p = QC(); gi = curva([(0, 0), (.9, 0), (1.5, -8), (2.4, -5), (3.6, 6), (4.6, 5), (5.4, 0), (T, 0)], t)
    mas(p, cadera=(.009*s, .012*b - .004, 0), giro=(0, 1.0*s, -.7*s), torso=(-2.4*b + .8, gi*.18, .8*s), cabeza=(-1.0*b - 3*k, gi, .9*s), respira=1.7*b - .25, mirada=(gi*.30, 13*k), parpadoD=.62*par - .22*k, parpadoI=.62*par - .22*k, cejaD=.07*k, cejaI=.07*k, sonrie=(.45*k, .45*k), manoD=mm(0, .010*b, .010*b), manoI=mm(0, .004*b, 0), gola=.03*b, cola=(2 + 3*b + 5*k, 6*s + 17*k*math.sin(TAU*(t - 1.75)*2.0), 0),
        orejaD=(6*campana(t, 1.55, .13), -9*campana(t, 1.55, .13), 0), orejaI=(6*campana(t, 5.2, .13), -9*campana(t, 5.2, .13), 0)); return p
GT = dict(Q=(-.640, 1.020, .440), arriba=(-.06, .90, .43), caras=(.35, -.42, .84))
ABIERTA = dict(c=(.420, 1.230, .800), d=(-.10, .86, .42), n=(-.05, -.42, .90))
def abierta(ci=.06, **k): q = {**ABIERTA, **k}; return palma('D', q['c'], q['d'], q['n'], ci, polo=q.get('polo', (1.0, -.45, -.35)))
def GC(**k):
    """En guardia: no amenaza, avisa. El tótem adelante y la palma abierta: hasta acá."""
    return con(**{**dict(cadera=(-.005, -.125, -.020), giro=(5, -14, 0), torso=(7, -4, 0), cabeza=(1, 3, -1), parpadoD=.30, parpadoI=.30, cenoD=7, cenoI=7, sonrie=(0, 0), grune=(.05, .12), pieD=pie(.085, 0, .190, 0, 14), pieI=pie(-.115, 0, -.170, 6, -36), gola=.10, cola=(6, 0, 0), orejaD=(6, -4, 0), orejaI=(6, -4, 0), manoD=abierta(), **SIN_P), **totem(**GT), **k})
T_GC = 1.80
def p_guardia_c(t): T = T_GC; a = TAU*t/T; b = .5 - .5*math.cos(a); w = math.sin(a); p = GC(); mas(p, cadera=(.012*w, -.022*b, .006*w), giro=(0, 1.8*w, 0), torso=(1.6*b, 0, .9*w), cabeza=(-1.4*b, -1.8*w, .8*w), respira=1.4*b, gola=.05*b, cola=(3*b, 9*w, 0), parpadoD=.55*campana(t, 1.15, .08), parpadoI=.55*campana(t, 1.15, .08), manoD=mm(.010*w, .020*b, .014*w), manoI=mm(-.008*w, .018*(1 - b), .010*w)); return p
def G0c(): return p_guardia_c(0.0)
def Q0c(): return p_quieto(0.0)

# ------------------------------------------------------------------------------ andar: el tótem es su bastón
def _camina_c(t):
    """Lo clava con el paso izquierdo y se apoya mientras lo pasa."""
    u = (t/T_CAM + .30) % 1.0; k = .52; v = u/k if u < k else 0
    if u < k: z = .800 - .640*v; y = 0.0; zq = .545 - .200*v
    else: q = (u - k)/(1 - k); z = .160 + .640*suave(q); y = .150*math.sin(math.pi*q)**.8; zq = .345 + .200*suave(q)
    F = V(-.885, y, z); dx, dz = -.815 - F[0], zq - z; h = math.sqrt(max(.3, PIE_T**2 - dx*dx - dz*dz)); A = V(dx, h, dz)/PIE_T; return {**totem(F + A*PIE_T, A, (.30, 0, .95), polo=(1.0, -.45, -.6)), 'manoD': _suelto(t, T_CAM)}
def _suelto(t, T, k=.34): c = math.cos(TAU*t/T); return C._brazo(.5 - k*c, .03)
def _corre_c(t):
    """Como quien lleva una lanza: agarrado del medio, lo alto adelante."""
    c = math.cos(TAU*t/T_COR); w = math.sin(TAU*t/T_COR - .5); return {**totem((-.810, .960 + .030*w, .160 + .090*c), (-.10, .40 + .05*w, .90), (.10, .90, -.40), d=(0, -.80, -.10), polo=(1.0, -.2, -.8)), 'manoD': _suelto(t, T_COR, .50)}
def AIRE_C(): return {**totem((-.820, 1.420, .220), (-.24, .95, .10), (.35, 0, .94), polo=(1.0, 0, -.5)), 'manoD': palma('D', (.930, 1.480, .160), (.85, .42, .20), (.1, -.7, .5), .05, polo=(1.0, .1, -.4))}
FIJO_C = dict(espL=SIN_MAZ, **SIN_P)
def _con(f, brazos, **mas_):
    def g(t):
        p = f(t)
        for a, v in {**FIJO_C, **brazos(t)}.items(): p[a][:] = v
        if mas_: mas(p, **{a: (v(t) if callable(v) else v) for a, v in mas_.items()})
        return p
    return g
def _agacha(): return con(C.p_salto()(0.0), **SIN_P, **totem((-.780, .900, .420), (-.10, .97, .20)), manoD=palma('D', (.700, .800, .180), (.3, -.6, .7), (0, -.8, -.5), .2))
def p_salto_c(): return claves([(0, _agacha()), (.10, con(C.p_salto()(.12), **SIN_P, **AIRE_C())), (.20, con(C.p_salto()(.20), **SIN_P, **AIRE_C())), (T_SAL, con(p_aire(0.0), **SIN_P, **AIRE_C()))])
def _aterriza_c():
    g = QC(cadera=(.010, -.300, -.030), giro=(18, 0, 0), torso=(16, 0, 0), cabeza=(-6, 0, 0), parpadoD=.70, parpadoI=.70, sonrie=(-.2, -.2), pieD=pie(.110, 0, .080, 0, 24), pieI=pie(-.120, 0, -.050, 0, -28), manoI=en_palo('I', TOT, -.03), manoD=palma('D', (.720, .720, .300), (.45, -.35, .80), (0, -.9, -.2), .1)); return claves([(0, con(p_aire(0.0), **SIN_P, **AIRE_C())), (.045, con(p_aire(0.0), giro=(10, 0, 0), **SIN_P, **{**AIRE_C(), **totem((-.840, 1.010, .400), (-.02, 1, .02), (.40, 0, .92))})), (.090, g), (.160, g), (.32, QC(cadera=(.012, -.060, 0))), (T_ATE, Q0c())])
def _monta_c(t): s = seno(t, T_MON*2); return {**totem((-.700, .930, .400 + .008*s), (-.10, .99, .08), (.35, 0, .94), polo=(1.0, -.5, -.5)), 'manoD': puño('D', (.200, .960, .560), (-.88, .30, .10), (-.10, -.30, .95), 'T', polo=(1.0, -.6, -.3))}

# ------------------------------------------------------------------------------ golpes: el tótem, la palma y el pie del tótem
def _ataque1c():
    """Un latigazo con lo alto del tótem: el farol se va para adelante y con él la luz."""
    a = GC(cadera=(-.045, -.130, -.070), giro=(-1, -40, 0), torso=(-5, -18, 6), cabeza=(3, 8, -4), pieD=pie(.085, 0, .230, 0, 8), pieI=pie(-.115, 0, -.220, 0, -46), manoD=abierta(c=(.330, 1.220, .800)), **totem((-.740, 1.200, -.040), (-.30, .80, -.52), (.30, .45, .84), polo=(1.0, -.05, -.55)), grune=(.3, .4))
    b = GC(cadera=(-.005, -.150, .030), giro=(5, -14, 0), torso=(7, -4, 0), manoD=abierta(c=(.480, 1.150, .700)), **totem((-.600, 1.260, .360), (-.18, .97, .14), (.12, -.12, .98), polo=(1.0, -.05, -.5)), grune=(.6, .7), boca=8)
    g = GC(cadera=(.030, -.195, .090), giro=(10, 14, 0), torso=(15, 12, -3), cabeza=(-2, -2, 1), pieD=pie(.085, 0, .320, 0, 12), pieI=pie(-.115, 0, -.200, 40, -30), manoD=palma('D', (.720, 1.000, .330), (.45, .10, .88), (.2, -.8, .3), .15), **totem((-.420, 1.080, .640), (.10, .42, .90), (0, -.90, .42), polo=(1.0, -.25, -.45)), grune=(1, 1), boca=18, gola=.35)
    h = con(g, cadera=(.035, -.205, .100), torso=(18, 15, -4), **totem((-.360, 1.000, .640), (.17, .26, .95), (0, -.96, .26), polo=(1.0, -.25, -.45)), boca=10); r = GC(cadera=(.005, -.150, .015), giro=(6, -6, 0), **totem((-.560, 1.010, .540), (.02, .74, .67), (.25, -.62, .74)))
    return claves([(0, G0c()), (.155, a), (.250, b), (.325, g), (.400, h), (.500, con(h, boca=4, cadera=(.030, -.190, .090))), (.660, r), (TG, G0c())])
def _ataque2c():
    """La palma: junta el aire y lo empuja, como quien cierra una puerta con cuidado."""
    a = GC(cadera=(.010, -.150, -.060), giro=(2, 16, 0), torso=(0, 20, -3), cabeza=(2, -10, 2), manoD=palma('D', (.700, 1.130, .080), (.10, .80, .58), (-.2, -.5, .84), .30, polo=(1.0, -.4, -.7)), **totem((-.660, .960, .380), (-.08, .97, .24), (.35, -.2, .9)), parpadoD=.6, parpadoI=.6)
    g = GC(cadera=(.010, -.190, .110), giro=(10, -22, 0), torso=(12, -18, 0), cabeza=(-4, 6, -2), pieD=pie(.085, 0, .330, 0, 12), pieI=pie(-.115, 0, -.200, 36, -32), manoD=palma('D', (.170, 1.230, 1.020), (-.05, .97, .20), (0, -.20, .98), .0, polo=(1.0, -.2, -.35)), **totem((-.740, .960, .200), (-.16, .95, .22), (.35, -.2, .9)), boca=16, grune=(.7, .7), gola=.35)
    return claves([(0, G0c()), (.180, a), (.325, g), (.430, con(g, cadera=(.010, -.185, .100), boca=8)), (.620, GC(giro=(6, -18, 0), manoD=abierta(c=(.350, 1.230, .860)))), (TG, G0c())])
def _ataque3c():
    """TOC. Con las dos manos, el pie del tótem contra el suelo: las tres caras abren los ojos."""
    P = lambda y, z=.740: totem((-.120, .815 + y, z), (-.02, .955, .295), (0, -.30, .95), u2=.225, polo=(1.0, -.45, -.3), polo2=(1.0, -.35, -.3)); a = GC(raiz=(0, .020, 0), cadera=(0, -.020, -.030), giro=(-3, -4, 0), torso=(-9, 0, 0), cabeza=(-4, 0, 0), pieD=pie(.110, .0, .130, 12, 18), pieI=pie(-.120, 0, -.130, 18, -28), **P(.300, .620), boca=10, parpadoD=.5, parpadoI=.5)
    g = GC(cadera=(0, -.220, .020), giro=(9, 0, 0), torso=(9, 0, 0), cabeza=(-14, 0, 0), pieD=pie(.120, 0, .170, 0, 20), pieI=pie(-.125, 0, -.150, 6, -32), **P(0), boca=26, grune=(1, 1), gola=.8, parpadoD=.05, parpadoI=.05, orejaD=(20, 0, 0), orejaI=(20, 0, 0)); return claves([(0, G0c()), (.190, a), (.325, g), (.420, con(g, boca=14, cadera=(0, -.255, .040))), (.560, con(g, cadera=(0, -.210, .030), boca=4, gola=.3)), (TG, G0c())])
def fx_ataque3c(t, W, pos): return polvo(t, .325, V(-.10, .05, .70), 6, .9, .45, base=0, abre=.6)

# ------------------------------------------------------------------------------ árbol de la vida
T_TOTV = 1.35
def _totem_vida():
    """Golpea el suelo con el tótem, y con la palma llama al que duerme abajo. Le lleva el compás con la cabeza hasta que asoma."""
    P = clavado(-.700, .620, (-.02, 1, .03), (.35, 0, .94)); a = GC(cadera=(0, -.070, -.020), torso=(-3, 0, 0), **totem((-.700, 1.090, .600), (-.02, 1, .03), (.35, 0, .94)), manoD=abierta(c=(.400, 1.300, .720)))
    g = GC(cadera=(0, -.190, .030), giro=(9, -8, 0), torso=(13, 0, 0), cabeza=(4, 0, 0), espL=P, manoI=en_palo('I', P), manoD=palma('D', (.300, .800, .980), (-.10, -.20, .97), (0, -.97, -.2), .0, polo=(1.0, -.3, -.4)), boca=8, sonrie=(.4, .4)); u = con(g, cadera=(0, -.110, .010), torso=(4, 0, 0), giro=(4, -8, 0), manoD=palma('D', (.360, 1.300, .900), (-.05, .30, .95), (0, .95, -.3), .10, polo=(1.0, -.5, -.3)), sonrie=(.9, .9), parpadoD=.55, parpadoI=.55)
    def suma(p, t): k = tramo(t, .30, 1.10, .1, .15); mas(p, cabeza=(7*k*max(0, math.sin(TAU*(t - .30)/.36)), 0, 5*k*math.sin(TAU*(t - .30)/.72)), cadera=(0, -.022*k*max(0, math.sin(TAU*(t - .30)/.36)), 0), cola=(0, 16*k*math.sin(TAU*t*2.6), 0))
    return claves([(0, G0c()), (.070, a), (.150, g), (.300, g), (.560, u), (1.060, u), (T_TOTV, G0c())], suma=suma)
def fx_totem_vida(t, W, pos): return polvo(t, .145, V(-.70, .05, .62), 5, .8, .45, base=0, abre=.5)
T_TOQ = 1.15
def _toque():
    """Se lleva la palma al corazón y se la da al que la necesita."""
    c = GC(cadera=(0, -.110, -.020), giro=(3, -4, 0), torso=(6, 0, 0), cabeza=(8, -4, 4), manoD=palma('D', (.100, 1.130, .580), (-.88, .35, 0), (0, 0, -1), .20, polo=(1.0, -.5, -.2)), parpadoD=1, parpadoI=1, cenoD=-8, cenoI=-8, sonrie=(.5, .5)); g = GC(cadera=(.010, -.150, .110), giro=(9, -18, 0), torso=(10, -14, 0), cabeza=(-2, 8, 6), pieD=pie(.085, 0, .300, 0, 12), pieI=pie(-.115, 0, -.190, 24, -34), manoD=palma('D', (.170, 1.140, 1.060), (-.05, .10, .99), (0, .98, -.10), .10, polo=(1.0, -.6, -.3)), sonrie=(1, 1), parpadoD=.45, parpadoI=.45, cenoD=-8, cenoI=-8, cejaD=.05, cejaI=.05, cola=(12, 0, 0))
    def suma(p, t): p['cola'][1] += 18*tramo(t, .25, 1.0, .1, .2)*math.sin(TAU*t*2.6)
    return claves([(0, G0c()), (.130, c), (.200, c), (.380, g), (.780, g), (T_TOQ, G0c())], suma=suma)
T_SEM = 1.20
def _semilla():
    """Abre la palma, mira la semilla, le sopla despacito y la mira irse."""
    m_ = lambda y=0, z=0: palma('D', (.060, 1.440 + y, .800 + z), (-.70, .10, .70), (0, .98, .12), .30, polo=(1.0, -.7, -.2)); a = GC(cadera=(0, -.100, -.040), torso=(-4, -6, 0), cabeza=(6, 0, 0), manoD=m_(-.04, -.06), parpadoD=.55, parpadoI=.55, respira=3.2, boca=4, sonrie=(.4, .4), cenoD=-6, cenoI=-6); g = GC(cadera=(0, -.140, .050), giro=(8, -8, 0), torso=(10, -8, 0), cabeza=(2, 0, 0), manoD=m_(-.06, .06), parpadoD=.75, parpadoI=.75, respira=-.6, boca=11, sonrie=(-.8, -.8), asoma=(.05, 0), cenoD=-6, cenoI=-6)
    v = GC(cadera=(0, -.110, .010), torso=(2, -6, 0), cabeza=(-10, 0, 5), manoD=palma('D', (.260, 1.330, .900), (-.20, .55, .80), (0, .80, -.55), .15, polo=(1.0, -.5, -.3)), sonrie=(1, 1), parpadoD=.10, parpadoI=.10, cenoD=-8, cenoI=-8, cejaD=.08, cejaI=.08, pupila=.85); return claves([(0, G0c()), (.120, a), (.230, g), (.420, g), (.620, v), (.900, v), (T_SEM, G0c())])
T_CIR = 1.30
def _circulo():
    """Da una vuelta entera con el pie del tótem rozando el suelo: por donde pasa, la tierra escribe."""
    K = lambda gr, **k: GC(**{**dict(raiz_g=(0, gr, 0), cadera=(-.030, -.200, 0), giro=(8, -6, -3), torso=(11, -8, -4), cabeza=(6, -14, 0), pieD=pie(.120, 0, .080, 0, 26), pieI=pie(-.130, 0, -.050, 14, -30), manoD=palma('D', (.860, 1.180, .260), (.85, .20, .45), (0, .98, .1), .05, polo=(1.0, 0, -.5)), parpadoD=.6, parpadoI=.6, sonrie=(.3, .3), **totem((-.860, .800, .230), (-.10, .90, -.42), (-.6, .3, .7), polo=(1.0, -.3, -.6))), **k})
    def suma(p, t): k = tramo(t, .16, .92, .05, .10); a = TAU*(t - .14)/.38; p['pieD'][1] += .080*k*max(0, math.sin(a)); p['pieI'][1] += .080*k*max(0, -math.sin(a))
    z = GC(raiz_g=(0, -360, 0), cadera=(0, -.080, 0), torso=(-3, 0, 0), cabeza=(-4, 0, 0), **totem((-.700, .990, .500), (-.03, 1, .05), (.35, 0, .94)), manoD=abierta(c=(.480, 1.120, .820), d=(-.05, .20, .97), n=(0, .97, -.2)), sonrie=(.8, .8)); return claves([(0, G0c()), (.120, K(25)), (.200, K(-25)), (.500, K(-180)), (.820, K(-330)), (.960, z), (1.080, z), (T_CIR, con(G0c(), raiz_g=(0, -360, 0)))], suma=suma)
def fx_circulo(t, W, pos): return junta(*[polvo(t, .20 + .15*i, V(math.sin(a)*.95, .05, math.cos(a)*.95), 2, .7, .40, base=2*i, abre=.5) for i in range(4) for a in (-.6 - TAU*(i + .3)/4.4,)])
T_GRA = 2.40
def _gran_espiritu():
    """Su definitiva: cierra los ojos, levanta el tótem y aúlla para arriba. El pajarito sale volando. Algo enorme le contesta."""
    P = lambda y: totem((-.120, .815 + y, .760), (-.02, .955, .295), (0, -.30, .95), u2=.225, polo=(1.0, -.45, -.3), polo2=(1.0, -.35, -.3)); a = GC(cadera=(0, -.260, -.040), giro=(9, 0, 0), torso=(10, 0, 0), cabeza=(4, 0, 0), pieD=pie(.130, 0, .100, 0, 24), pieI=pie(-.135, 0, -.080, 0, -30), **P(0), parpadoD=1, parpadoI=1, cenoD=-4, cenoI=-4)
    g = GC(raiz=(0, .010, 0), cadera=(0, -.030, .020), giro=(-4, 0, 0), torso=(-15, 0, 0), cabeza=(-34, 0, 0), pieD=pie(.140, 0, .100, 0, 26), pieI=pie(-.145, 0, -.080, 0, -32), manoD=palma('D', (.900, 1.700, .260), (.55, .82, .12), (-.2, .3, .9), .0, polo=(1.0, 0, -.4)), **totem((-.640, 1.640, .260), (-.14, .98, .10), (.30, 0, .95), polo=(1.0, 0, -.4)), parpadoD=.95, parpadoI=.95, cenoD=-10, cenoI=-10, cejaD=.08, cejaI=.08, sonrie=(-.6, -.6), boca=26, gola=1.0, colaF=(.8, 0, 0, 0), viento=.8, orejaD=(20, -14, 6), orejaI=(20, -14, 6))
    e = GC(cadera=(0, -.070, 0), giro=(0, 0, 0), torso=(-6, 0, 0), cabeza=(-5, 0, 4), manoD=palma('D', (.820, 1.240, .420), (.55, .30, .78), (0, .95, -.2), .05, polo=(1.0, -.3, -.5)), **totem((-.690, 1.100, .420), (-.05, .99, .10), (.30, 0, .95)), sonrie=(.9, .9), parpadoD=.05, parpadoI=.05, pupila=.9, cejaD=.10, cejaI=.10, cenoD=-8, cenoI=-8, boca=5)
    def suma(p, t): k = tramo(t, .34, 1.42, .08, .22); mas(p, cabeza=(1.0*k*math.sin(TAU*t*7), 4*k*math.sin(TAU*t*.8), 0), boca=1.8*k*math.sin(TAU*t*7), respira=1.4*k, gola=.06*k*math.sin(TAU*t*8))
    return claves([(0, G0c()), (.150, a), (.250, a), (.400, g), (1.400, con(g, cabeza=(-38, 0, 0), boca=22)), (1.640, e), (2.000, e), (T_GRA, G0c())], suma=suma)

# ------------------------------------------------------------------------------ río
T_RIO = 1.00
def _rio():
    """Hunde lo alto del tótem en un río que no se ve, y lo saca de un cucharazo."""
    a = GC(cadera=(-.050, -.230, -.060), giro=(8, -46, 0), torso=(10, -22, 6), cabeza=(-2, 14, -4), pieD=pie(.090, 0, .240, 0, 8), pieI=pie(-.120, 0, -.210, 0, -50), manoD=abierta(c=(.400, 1.150, .720)), **totem((-.780, .960, -.020), (-.58, -.16, -.80), (.2, -.95, .1), polo=(1.0, -.05, -.6)), grune=(.2, .3))
    b = GC(cadera=(-.010, -.230, .030), giro=(9, -10, 0), torso=(12, -4, 0), manoD=abierta(c=(.560, 1.080, .620)), **totem((-.720, .950, .400), (-.62, -.22, .75), (.5, -.70, .4), polo=(1.0, -.10, -.5)), boca=10); g = GC(cadera=(.030, -.170, .100), giro=(5, 14, 0), torso=(5, 14, -3), cabeza=(-6, -4, 2), pieD=pie(.090, 0, .330, 0, 12), pieI=pie(-.115, 0, -.200, 40, -30), manoD=palma('D', (.800, 1.050, .260), (.70, .10, .70), (0, -.9, .2), .1), **totem((-.420, 1.190, .620), (.04, .34, .94), (0, .94, -.34), polo=(1.0, -.15, -.45)), boca=24, sonrie=(.4, .4), gola=.35)
    h = con(g, cadera=(.040, -.130, .080), torso=(-2, 18, -4), **totem((-.350, 1.330, .520), (.22, .84, .50), (-.1, .50, -.86), polo=(1.0, -.05, -.45)), boca=10); return claves([(0, G0c()), (.105, a), (.155, b), (.205, g), (.300, h), (.450, con(h, boca=2)), (.680, GC(cadera=(0, -.130, .010))), (T_RIO, G0c())])
T_LLU = 1.75
def _lluvia():
    """Revuelve las nubes con la punta del tótem y pone la palma a ver si ya llueve. La primera gota le cae en la nariz."""
    g = GC(cadera=(0, -.050, 0), giro=(-3, -4, 0), torso=(-9, 0, 0), cabeza=(-24, 4, 0), pieD=pie(.110, 0, .130, 0, 20), pieI=pie(-.120, 0, -.110, 0, -30), manoD=palma('D', (.700, 1.200, .560), (.30, .20, .93), (0, .97, -.2), .10, polo=(1.0, -.4, -.4)), **totem((-.560, 1.660, .260), (.02, 1, .06), (.30, 0, .95), polo=(1.0, 0, -.4)), boca=12, sonrie=(.5, .5), parpadoD=.15, parpadoI=.15, cejaD=.06, cejaI=.06, cenoD=-6, cenoI=-6)
    z = con(g, cabeza=(-6, 0, 0), torso=(-3, 0, 0), parpadoD=1, parpadoI=1, boca=0, sonrie=(-.3, -.3), cenoD=8, cenoI=8, **totem((-.640, 1.250, .380), (-.03, 1, .08), (.30, 0, .95))); f = GC(cadera=(0, -.100, 0), cabeza=(-4, 0, 0), sonrie=(1, 1), parpadoD=.5, parpadoI=.5, boca=6, manoD=palma('D', (.640, 1.080, .640), (.25, .10, .96), (0, .97, -.1), .10, polo=(1.0, -.4, -.4)), **totem((-.660, 1.060, .420), (-.04, .98, .20), (.30, 0, .95)))
    def suma(p, t):
        k = tramo(t, .14, .86, .08, .16); f_ = TAU*(t - .14)*1.9; q = p['manoI']; R = rx(.26*k*math.sin(f_)) @ rz(.26*k*math.cos(f_)); q[3:6], q[6:9] = R @ q[3:6], R @ q[6:9]; q[0] += .06*k*math.cos(f_); q[2] += .06*k*math.sin(f_)
        k = tramo(t, 1.06, 1.38, .05, .10); p['cabeza'][1] += 20*k*math.sin(TAU*(t - 1.06)*6.5); p['cabeza'][2] += 9*k*math.sin(TAU*(t - 1.06)*6.5 + 1); p['gola'][0] += .3*k
    return claves([(0, G0c()), (.120, con(g, cadera=(0, -.090, 0))), (.205, g), (.860, g), (.980, z), (1.340, z), (1.480, f), (T_LLU, G0c())], suma=suma)
T_OLA = 1.05
def _ola():
    """Con el brazo entero, de la cadera para adelante: así se empuja el agua."""
    a = GC(cadera=(.060, -.210, -.070), giro=(6, 36, 0), torso=(8, 30, -5), cabeza=(-2, -16, 3), pieD=pie(.110, 0, .110, 0, 34), pieI=pie(-.120, 0, -.150, 0, -16), manoD=palma('D', (.860, .860, -.060), (.55, -.35, .75), (.55, -.10, .82), .15, polo=(1.0, -.2, -.8)), **totem((-.560, 1.000, .600), (-.10, .97, .20), (.35, -.2, .9)), parpadoD=.5, parpadoI=.5)
    b = GC(cadera=(.030, -.220, .040), giro=(9, 0, 0), torso=(12, 2, 0), manoD=palma('D', (.780, .900, .620), (.40, .30, .86), (-.30, -.10, .95), .05, polo=(1.0, -.2, -.5)), **totem((-.660, .980, .430), (-.12, .96, .24), (.35, -.2, .9)), boca=12); g = GC(cadera=(-.010, -.190, .120), giro=(9, -26, 0), torso=(9, -24, 2), cabeza=(-6, 10, 0), pieD=pie(.090, 0, .350, 0, 10), pieI=pie(-.115, 0, -.200, 40, -34), manoD=palma('D', (.100, 1.200, 1.020), (-.42, .85, .30), (-.10, -.25, .96), .0, polo=(1.0, -.1, -.35)), **totem((-.780, 1.010, .110), (-.22, .95, .20), (.35, -.2, .9)), boca=28, sonrie=(.3, .3), gola=.5)
    h = con(g, cadera=(-.030, -.170, .110), torso=(5, -32, 3), manoD=palma('D', (-.150, 1.330, .880), (-.70, .70, .10), (-.35, -.15, .92), .05, polo=(1.0, 0, -.35)), boca=12); return claves([(0, G0c()), (.105, a), (.155, b), (.205, g), (.310, h), (.480, con(h, boca=3)), (.720, GC(giro=(6, -18, 0))), (T_OLA, G0c())])
T_TOR = 1.30
def _torrente():
    """El tótem bajo el brazo, como una manguera de bombero: el chorro lo empuja para atrás y él clava los talones. Al final, la última gota."""
    L_ = lambda z=0.0, y=0.0, x=.07: totem((-.640, 1.030 + y, .330 + z), (x, .05, .99), (0, .99, -.05), d=(.30, -.60, .20), polo=(1.0, .10, -.7)); a = GC(cadera=(-.030, -.180, -.080), giro=(3, -26, 0), torso=(3, -8, 3), cabeza=(-1, 6, 0), manoD=abierta(c=(.440, 1.120, .700)), **L_(-.22), respira=3.0, boca=6)
    g = GC(cadera=(.010, -.230, .120), giro=(11, -18, 0), torso=(9, -6, 0), cabeza=(-8, 6, -4), pieD=pie(.095, 0, .400, 0, 12), pieI=pie(-.120, 0, -.260, 30, -40), manoD=palma('D', (.560, 1.180, .880), (.10, .45, .88), (.10, .87, -.45), .15, polo=(1.0, -.2, -.5)), **L_(.10, .02), boca=26, parpadoD=.55, parpadoI=.55, cenoD=12, cenoI=12, grune=(.6, .6), gola=.5, viento=1.0); s = con(g, cadera=(0, -.250, -.010), giro=(7, -18, 0), torso=(12, -6, 0), **L_(-.03, .0), boca=18)
    z = GC(cadera=(0, -.110, .0), giro=(4, -10, 0), torso=(8, 0, 0), cabeza=(8, -14, -10), manoD=abierta(c=(.520, 1.050, .700)), **totem((-.560, 1.090, .520), (.02, .32, .95), (0, .95, -.32), polo=(1.0, 0, -.6)), sonrie=(-.3, .5), parpadoD=.0, parpadoI=.45, cejaD=.10, cenoD=0, cenoI=0)
    def suma(p, t): k = tramo(t, .22, .74, .05, .10); mas(p, manoI=(.008*k*math.sin(TAU*t*17), .010*k*math.sin(TAU*t*21), 0, *[0]*14), cabeza=(1.0*k*math.sin(TAU*t*19), 0, 1.2*k*math.sin(TAU*t*15)), gola=.10*k*math.sin(TAU*t*12)); q = campana(t, .985, .05); p['manoI'][2] += .05*q; p['manoI'][1] -= .02*q
    return claves([(0, G0c()), (.115, a), (.205, g), (.420, s), (.700, s), (.880, z), (1.060, z), (T_TOR, G0c())], suma=suma)
T_TOE, CAE_T = 1.70, .80
def _tormenta():
    """Revuelve el agua sobre la cabeza, cada vez más ancho, y cuando la tiene toda junta la deja caer."""
    g0 = GC(cadera=(0, -.080, 0), giro=(-3, -6, 0), torso=(-8, 0, 0), cabeza=(-16, 0, 0), pieD=pie(.135, 0, .130, 0, 24), pieI=pie(-.140, 0, -.110, 0, -32), manoD=palma('D', (.840, 1.460, .300), (.55, .70, .45), (-.3, .3, .9), .05, polo=(1.0, -.1, -.4)), **totem((-.520, 1.660, .240), (0, 1, .02), (.30, 0, .95), polo=(1.0, .05, -.4)), boca=14, gola=.5, viento=.6, grune=(.4, .4)); u = con(g0, raiz=(0, .030, 0), cadera=(0, .010, -.050), torso=(-15, 0, 0), pieD=pie(.135, 0, .130, 16, 24), pieI=pie(-.140, 0, -.110, 22, -32), **totem((-.460, 1.780, .100), (.05, .85, -.52), (0, .52, .85), polo=(1.0, .1, -.4)), manoD=palma('D', (.700, 1.720, .160), (.20, .95, .10), (-.1, 0, .99), .05, polo=(1.0, 0, -.4)), boca=20)
    g = GC(raiz=(0, 0, .040), cadera=(0, -.330, .110), giro=(20, 0, 0), torso=(27, 0, 0), cabeza=(-14, 0, 0), pieD=pie(.120, 0, .360, 0, 18), pieI=pie(-.130, 0, -.200, 44, -30), manoD=palma('D', (.360, .800, 1.020), (-.05, -.30, .95), (0, -.95, -.3), .0, polo=(1.0, -.1, -.4)), **totem((-.320, .930, .820), (.06, -.10, .99), (0, -.99, -.1), polo=(1.0, -.15, -.45)), boca=38, grune=(.8, .8), gola=1.0, orejaD=(26, 0, 0), orejaI=(26, 0, 0))
    def suma(p, t):
        k = tramo(t, .14, .64, .20, .08)*(.5 + .8*min(1, t/.6)); f_ = TAU*(t - .14)*3.0; q = p['manoI']; R = rx(.40*k*math.sin(f_)) @ rz(.40*k*math.cos(f_)); q[3:6], q[6:9] = R @ q[3:6], R @ q[6:9]; q[0] += .07*k*math.cos(f_); q[2] += .07*k*math.sin(f_); mas(p, cadera=(-.035*k*math.cos(f_), 0, -.030*k*math.sin(f_)), torso=(0, 0, 4*k*math.cos(f_)))
    return claves([(0, G0c()), (.130, g0), (.620, g0), (.710, u), (CAE_T, g), (.940, con(g, boca=16, cadera=(0, -.345, .110))), (1.200, con(g, cadera=(0, -.250, .080), giro=(13, 0, 0), torso=(18, 0, 0), boca=6, gola=.4)), (T_TOE, G0c())], suma=suma)
def fx_tormenta(t, W, pos): return polvo(t, CAE_T + .01, V(0, .05, 1.35), 8, 1.3, .6, base=0, abre=.9)

# ------------------------------------------------------------------------------ bosque
T_RAI = 1.55
def _raices():
    """Se agacha, apoya la palma en la tierra y escucha. Le pide permiso, y la tierra agarra."""
    P = clavado(-.720, .560, (-.03, 1, .02), (.40, 0, .92)); a = GC(cadera=(0, -.460, -.060), giro=(24, -4, 0), torso=(34, -6, 0), cabeza=(8, 10, 10), pieD=pie(.150, 0, .180, 0, 28), pieI=pie(-.150, 0, -.240, 46, -26), espL=P, manoI=en_palo('I', P, -.12, polo=(1.0, .1, -.6)), manoD=palma('D', (.340, .075, .920), (-.10, -.12, .98), (0, -.99, -.12), .0, polo=(1.0, .15, -.4)), parpadoD=1, parpadoI=1, cenoD=-4, cenoI=-4, sonrie=(.1, .1))
    g = con(a, cadera=(0, -.500, -.030), torso=(38, -6, 0), cabeza=(-14, 0, 0), parpadoD=.02, parpadoI=.02, cenoD=14, cenoI=14, grune=(1, 1), boca=22, gola=.9, sonrie=(0, 0), orejaD=(20, 0, 0), orejaI=(20, 0, 0)); z = GC(cadera=(0, -.200, 0), giro=(9, -8, 0), torso=(14, 0, 0), espL=P, manoI=en_palo('I', P, -.02), manoD=palma('D', (.480, .860, .700), (.10, -.10, .99), (0, -.95, 0), .15))
    return claves([(0, G0c()), (.200, a), (.400, a), (.500, g), (.760, con(g, boca=8, gola=.4)), (.960, con(a, parpadoD=.4, parpadoI=.4, cabeza=(-6, 4, 0))), (1.200, z), (T_RAI, G0c())])
def fx_raices(t, W, pos): return junta(polvo(t, .19, V(.34, .05, .92), 3, .6, .40, base=0, abre=.4), rocas(t, .50, V(.20, .04, 1.15), 5, 1.0, .55), polvo(t, .50, V(.20, .05, 1.15), 5, 1.1, .5, base=3, abre=.7))
T_PIE = 1.45
def _piel_roble():
    """Se golpea el pecho con los nudillos, como quien prueba una puerta: toc, toc. Madera."""
    N = lambda k: puño('D', (.150 + .04*k, 1.170 - .01*k, .560 + .17*k), (-.30, .85, .40), (-.55, -.10, -.83), polo=(1.0, -.4, -.2)); B = dict(cadera=(0, -.100, .0), giro=(2, -4, 0), torso=(1, 0, 0), cabeza=(9, -6, 0), pieD=pie(.140, 0, .100, 0, 26), pieI=pie(-.145, 0, -.070, 0, -32), **totem((-.690, .960, .420), (-.05, .98, .17), (.35, 0, .94)), cejaD=.08, cenoD=-2, cenoI=6, parpadoD=.10, parpadoI=.40)
    a, h = GC(**B, manoD=N(1)), GC(**{**B, 'cabeza': (12, -6, 0)}, manoD=N(0)); g = GC(cadera=(0, -.030, 0), giro=(-3, 0, 0), torso=(-11, 0, 0), cabeza=(-9, 0, 4), pieD=B['pieD'], pieI=B['pieI'], **totem((-.760, 1.060, .330), (-.10, .98, .12), (.35, 0, .94)), manoD=puño('D', (.800, 1.060, .200), (-.30, .10, .95), (.10, -.98, .1), polo=(1.0, 0, -.6)), sonrie=(1, 1), parpadoD=.5, parpadoI=.5, gola=.7, respira=3.0, cola=(16, 0, 0))
    def suma(p, t): p['cola'][1] += 18*tramo(t, .60, 1.2, .1, .2)*math.sin(TAU*t*2.8)
    return claves([(0, G0c()), (.090, a), (.150, h), (.230, a), (.300, h), (.420, con(h, parpadoD=.0, parpadoI=.0, cabeza=(10, -2, 0))), (.640, g), (1.080, g), (T_PIE, G0c())], suma=suma)
T_ESP = 1.05
def _espinas():
    """Clava el pie del tótem adelante y lo retuerce, como quien apaga algo."""
    F = lambda y, z, gi=0.0: totem((-.480, .860 + y, .700 + z), (-.06, .90, -.42), (.35 + gi, .42, .85 - gi), polo=(1.0, -.15, -.5)); a = GC(raiz=(0, .010, 0), cadera=(-.030, -.050, -.050), giro=(-3, -30, 0), torso=(-9, -14, 4), cabeza=(4, 8, 0), pieD=pie(.090, .080, .260, 0, 10, 14), pieI=pie(-.115, 0, -.180, 10, -44), manoD=abierta(c=(.360, 1.220, .800)), **F(.46, -.22), grune=(.6, .6), boca=8)
    g = GC(cadera=(.010, -.260, .120), giro=(15, 4, 0), torso=(22, 6, 0), cabeza=(-10, 0, 0), pieD=pie(.090, 0, .380, 0, 14), pieI=pie(-.120, 0, -.200, 42, -30), manoD=palma('D', (.820, .980, .220), (.70, .10, .60), (0, -.9, .2), .1), **F(-.05, .10), grune=(1, 1), boca=24, gola=.6); t1 = con(g, cadera=(.010, -.275, .120), torso=(24, 10, 0), **F(-.06, .10, -.45), boca=12); return claves([(0, G0c()), (.115, a), (.200, g), (.330, t1), (.480, con(t1, boca=4)), (.720, GC(cadera=(0, -.150, .020), giro=(8, -8, 0))), (T_ESP, G0c())])
def fx_espinas(t, W, pos): return junta(polvo(t, .195, V(-.42, .05, 1.10), 5, .9, .45, base=0, abre=.55), rocas(t, .195, V(-.42, .04, 1.10), 4, .85, .5))
T_FUR, CAE_F = 1.45, .60
def _furia_roble():
    """Los brazos para arriba, como ramas. Cruje, se va de a poco para atrás… y se viene abajo entero, como se vienen abajo los robles."""
    R_ = lambda y=0, z=0, a=0: dict(manoD=palma('D', (.820, 1.740 + y, .080 + z), (.45, .88, .10), (-.3, 0, .95), .0, polo=(1.0, .1, -.4)), **totem((-.640, 1.700 + y, .100 + z), (-.16, .97, -.14 + a), (.25, .1, .96), polo=(1.0, .1, -.4))); g1 = GC(cadera=(0, -.020, 0), giro=(-3, 0, 0), torso=(-9, 0, 0), cabeza=(-10, 0, 0), pieD=pie(.150, 0, .100, 0, 28), pieI=pie(-.155, 0, -.080, 0, -34), **R_(), parpadoD=.7, parpadoI=.7, boca=6, gola=.5, viento=.5); g2 = con(g1, raiz=(0, .020, -.040), cadera=(0, .010, -.070), torso=(-17, 0, 0), giro=(-7, 0, 0), pieD=pie(.150, .030, .100, -14, 28), pieI=pie(-.155, .030, -.080, -14, -34), **R_(.04, -.12, -.20), boca=14, parpadoD=.15, parpadoI=.15, grune=(.6, .6))
    g = GC(raiz=(0, 0, .060), cadera=(0, -.440, .140), giro=(28, 0, 0), torso=(36, 0, 0), cabeza=(-18, 0, 0), pieD=pie(.150, 0, .340, 0, 24), pieI=pie(-.160, 0, -.180, 48, -32), manoD=palma('D', (.420, .110, 1.060), (.05, -.10, .99), (0, -.99, -.1), .0, polo=(1.0, .2, -.3)), **totem((-.380, .520, .960), (.05, -.12, .99), (0, -.99, -.12), polo=(1.0, .1, -.4)), boca=40, grune=(1, 1), gola=1.1, orejaD=(30, 0, 0), orejaI=(30, 0, 0))
    def suma(p, t): k = tramo(t, .20, .50, .10, .05); mas(p, torso=(0, 0, 3.0*k*math.sin(TAU*t*4.5)), manoD=mm(.03*k*math.sin(TAU*t*4.5), .02*k*math.sin(TAU*t*6), 0), manoI=mm(.03*k*math.sin(TAU*t*4.5), .02*k*math.sin(TAU*t*5), 0))
    return claves([(0, G0c()), (.180, g1), (.440, g1), (.520, g2), (CAE_F, g), (.740, con(g, boca=16, cadera=(0, -.455, .140))), (.980, con(g, cadera=(0, -.360, .100), torso=(28, 0, 0), giro=(20, 0, 0), manoD=palma('D', (.480, .420, .980), (.05, -.20, .97), (0, -.97, -.2), .1), **totem((-.460, .720, .800), (-.05, .35, .93), (.1, -.93, .35)), boca=6, gola=.5)), (T_FUR, G0c())], suma=suma)
def fx_furia(t, W, pos): c = V(0, .05, 1.15); return junta(polvo(t, CAE_F - .005, c, 8, 1.4, .60, base=0, abre=.9), rocas(t, CAE_F, c, 6, 1.4, .62))
T_BOS, BRO = 2.00, .80
def _bosque():
    """Saca un puñado de semillas de la bolsa, las tira en arco y las llama con los brazos. Crecen porque se lo pide él."""
    a = GC(cadera=(.020, -.150, 0), giro=(5, 6, 0), torso=(9, 8, -3), cabeza=(14, 12, 4), manoD=puño('D', (.560, .830, .300), (-.70, .10, .60), (-.20, -.95, .1), polo=(1.0, .1, -.7)), sonrie=(.3, .3)); b = GC(cadera=(.020, -.130, -.040), giro=(0, 26, 0), torso=(-2, 22, -4), cabeza=(0, -10, 0), manoD=puño('D', (.820, 1.160, -.020), (0, .75, .60), (.60, .30, -.50), polo=(1.0, -.1, -.7)), sonrie=(.4, .4))
    c = GC(cadera=(-.010, -.170, .080), giro=(8, -20, 0), torso=(8, -20, 0), cabeza=(-4, 8, 0), pieD=pie(.090, 0, .310, 0, 12), pieI=pie(-.115, 0, -.190, 26, -34), manoD=palma('D', (.300, 1.150, .980), (-.30, .10, .94), (.1, .85, .40), .10, polo=(1.0, -.2, -.4)), boca=8, sonrie=(.6, .6)); d = GC(cadera=(0, -.290, .030), giro=(13, -4, 0), torso=(20, 0, 0), cabeza=(-6, 0, 0), pieD=pie(.130, 0, .210, 0, 22), pieI=pie(-.135, 0, -.130, 6, -32), manoD=palma('D', (.580, .620, .820), (.10, -.10, .99), (0, .98, .1), .15, polo=(1.0, -.1, -.6)), **totem((-.640, .860, .560), (-.05, .97, .22), (.30, -.2, .93)), parpadoD=.9, parpadoI=.9)
    g = GC(raiz=(0, .010, 0), cadera=(0, -.030, .010), giro=(-3, 0, 0), torso=(-11, 0, 0), cabeza=(-14, 0, 0), pieD=pie(.140, 0, .150, 0, 24), pieI=pie(-.145, 0, -.110, 0, -32), manoD=palma('D', (.800, 1.640, .420), (.35, .55, .75), (-.1, .80, -.55), .10, polo=(1.0, -.1, -.4)), **totem((-.700, 1.500, .340), (-.12, .97, .16), (.30, -.1, .94), polo=(1.0, -.05, -.4)), boca=26, sonrie=(.9, .9), gola=.9, parpadoD=.1, parpadoI=.1, cejaD=.08, cejaI=.08, cenoD=-4, cenoI=-4, colaF=(.6, 0, 0, 0)); z = GC(cadera=(0, -.080, 0), torso=(-3, 0, 0), cabeza=(-6, 0, 6), manoD=abierta(c=(.620, 1.130, .700), d=(.10, .30, .94), n=(0, .94, -.3)), sonrie=(1, 1), feliz=0.0, parpadoD=.6, parpadoI=.6, **totem((-.690, 1.030, .430), (-.05, .97, .20), (.30, -.1, .94)))
    def suma(p, t): k = tramo(t, .84, 1.36, .05, .15); mas(p, manoD=mm(.012*k*math.sin(TAU*t*8), .012*k*math.sin(TAU*t*11), 0), gola=.08*k*math.sin(TAU*t*9), cola=(0, 14*k*math.sin(TAU*t*2.6), 0))
    return claves([(0, G0c()), (.150, a), (.300, b), (.430, c), (.620, d), (BRO, g), (1.320, con(g, boca=10, gola=.5)), (1.600, z), (T_BOS, G0c())], suma=suma)

# ------------------------------------------------------------------------------ cuando le pegan
def _entra_y_sale(f, T, brazos):
    def g(t): p = _con(f, brazos)(t); k = suave(min(1, t/.09))*suave(min(1, (T - t)/.16)); q = p_guardia_c(0.0); return {a: q[a]*(1 - k) + p[a]*k for a in p}
    return g
def _herido(t):
    """Colgado del tótem, con la otra mano en la panza."""
    p = PE.p_herido(t); b = aire(t, PE.T_HER/2); T_ = clavado(-.600, .640, (-.05, .985, .16), (.30, 0, .95))
    for a, v in dict(espL=T_, **SIN_P, manoI=en_palo('I', T_, .04 - .01*b), manoD=palma('D', (.300, .800 - .012*b, .600), (-.90, .05, .10), (-.10, .10, -1), .30, polo=(1.0, -.2, -.3))).items(): p[a][:] = v
    mas(p, giro=(0, -4, 0), torso=(-2, -6, 0), cabeza=(0, 14, 3)); return p
def _cae_c():
    f = PE._cae(); A = lambda Q, u: con(None, **SIN_P, **totem(Q, u, (.3, 0, .9))); k_ = claves([(0, con(None, **SIN_P, **totem(**GT))), (.12, A((-.760, 1.250, .200), (-.40, .90, .10))), (.32, A((-.880, .820, .300), (-.55, .75, .35))), (.50, A((-.930, .560, .300), (-.75, .45, .45)))])
    def g(t):
        p = f(t); q = k_(t); k = 1 - suave((t - .30)/.18); p['pta'][:] = SIN_PTA; p['espL'][4:7] = p['espL'][4:7]*V(1, 1, -1)
        if k > 0:
            for a in ('manoI', 'rueda', 'desliza'): p[a] = q[a]*k + p[a]*(1 - k)
            g0 = p_guardia_c(0.0)['manoD']; w = suave(min(1, t/.12)); p['manoD'] = g0*(1 - w) + p['manoD']*w if t < .12 else p['manoD']
        return p
    return g
EN_PISO = (1, -1.020, .165, .300, -.10, .02, -.99, 0, 1, 0)                                                               # el tótem, tirado al lado, con las caras para arriba
def _caido_c(t): p = PE.p_caido(t); p['espL'][:] = EN_PISO; p['pta'][:] = SIN_PTA; return p
def _levanta_c():
    """Se sienta, agarra el tótem y se para agarrado de él."""
    f = PE._levanta(); T_ = PE.T_LEV
    def g(t):
        p = f(t); k = suave((t - .30)/.34); q = np.array(EN_PISO)*(1 - k) + np.array(TOT)*k; q[4:7] = uni(q[4:7]) if np.linalg.norm(q[4:7]) > .1 else V(0, -1, 0); q[2] = max(q[2], .165 + .67*k, .030 - PIE_T*q[5]); p['espL'][:] = q; p['pta'][:] = SIN_PTA; w = suave((t - .46)/.24); A = en_palo('I', TOT, .02); p['manoI'] = p['manoI']*(1 - w) + np.array(A)*w; w2 = suave((t - .62)/.5); p['manoD'] = p['manoD']*(1 - w2) + np.array(panza())*w2; r = suave((t - T_ + .30)/.30)
        if r > 0: z = p_quieto(0.0); p = {a: p[a]*(1 - r) + z[a]*r for a in p}
        return p
    return g
def _victoria_c():
    """Levanta el tótem, y el pajarito da una vuelta al ruedo."""
    f = PE._victoria(); T_ = PE.T_VIC
    def g(t):
        p = f(t); k = suave((t - .10)/.28)*suave((1.86 - t)/.30); q = QC(); y = float(p['manoD'][1]); B = totem((-.660, min(1.66, y), .220), (-.14, .98, .06), (.3, 0, .95), polo=(1.0, 0, -.4))
        for a in ('espL', 'manoI', 'rueda', 'desliza'): p[a] = np.atleast_1d(np.array(q[a], float))*(1 - k) + np.atleast_1d(np.array(B[a], float))*k
        p['pta'][:] = SIN_PTA; p['manoD'] = q['manoD']*(1 - k) + p['manoD']*k; r = suave((t - T_ + .30)/.30) + 1 - suave(t/.16); z = p_quieto(0.0); return {a: p[a]*(1 - r) + z[a]*r for a in p}
    return g

T_ORG_C = 2.90
def _orgullo_c():
    """Se para derecho al lado de su tótem, con la mano en el corazón, y mira lejos. Arriba, el pajarito infla el pecho igual que él; lo siente, sube los ojos y se le escapa la sonrisa."""
    co = lambda y, z: palma('D', (.200, y, z), (-.86, .42, .05), (-.10, -.16, -1), .14, polo=(1.0, -.35, -.20))
    m = QC(cadera=(.012, -.080, 0), torso=(5, 0, 0), cabeza=(8, 4, 0), parpadoD=.85, parpadoI=.85, manoD=co(1.000, .640)); a = QC(cadera=(.010, .000, .010), giro=(-2, -4, 0), torso=(-9, -4, -2), cabeza=(-9, -18, 0), parpadoD=.22, parpadoI=.22, cenoD=4, cenoI=4, cejaD=.05, cejaI=.05, sonrie=(.15, .15), gola=.50, manoD=co(1.085, .590), cola=(8, 0, 0)); b = con(a, cabeza=(-6, -4, 3), mirada=(0, 14), cenoD=-5, cenoI=-5, cejaD=.09, cejaI=.09, parpadoD=.05, parpadoI=.05, sonrie=(1, 1))
    def suma(p, t): k = tramo(t, .35, 2.50, .30, .30); p['viento'][0] += 1.4*k*(1 + .35*math.sin(TAU*t*1.1)); mas(p, respira=1.6*k, gola=.05*k*math.sin(TAU*t*1.7), cola=(0, (6 + 12*tramo(t, 1.6, 2.6, .2, .2))*k*math.sin(TAU*t*1.4), 0))
    return claves([(0, Q0c()), (.22, m), (.50, a), (1.40, a), (1.68, b), (2.40, b), (T_ORG_C, Q0c())], suma=suma)
def paj_orgullo(t): k = tramo(t, .42, 2.60, .16, .25); return ((.10 + .95*k, -20*k*(1 - suave((t - 1.5)/.2)), 0, .34*tramo(t, .42, 1.05, .10, .25)), EN_NIDO)

# ------------------------------------------------------------------------------ el pajarito: (sube, gira, ladea, abre las alas) y (fuera del nido, x, y, z, hacia dónde mira)
EN_NIDO = (0, 0, 2.4, 0, 0)
def _saltitos(t, T, sem, cada=.42, amp=62):
    """La cabeza de un pájaro no gira: salta de un lado a otro y se queda."""
    n = max(2, int(round(T/cada))); az = random.Random(sem); L = [az.uniform(-amp, amp) for _ in range(n)]; x = (t/T % 1.0)*n; i = int(x); k = suave(min(1, (x - i)/.18)); return L[i - 1]*(1 - k) + L[i % n]*k
def paj_tranquilo(T, sem=1, sube=.10, amp=55): return lambda t: ((sube + .10*math.sin(TAU*t/T*max(1, round(T/1.6))), _saltitos(t, T, sem, amp=amp), .22*_saltitos(t, T, sem + 7), 0), EN_NIDO)
def paj_agarrado(f=None, hondo=-.9):
    """Se agarra del nido y baja la cabeza: su perro está peleando."""
    return lambda t: ((hondo + .15*math.sin(TAU*t*3), 6*math.sin(TAU*t*2), 0, 0), EN_NIDO)
def paj_idle(t):
    k = tramo(t, 1.55, 4.15, .16, .22); p = campana(t, 2.05, .06) + campana(t, 2.30, .06) + campana(t, 3.30, .06); return (.05 + .95*k + .35*p, _saltitos(t, T_QC, 3, .43)*(.45 + .55*k), .25*_saltitos(t, T_QC, 5), .20*p + .55*campana(t, 1.62, .10)), EN_NIDO
def paj_vuela(t0, t1, vueltas=2, r=1.05, y=(2.35, 2.75), antes=.9):
    """Sale del nido, da sus vueltas alrededor y vuelve."""
    def f(t):
        k = suave((t - t0)/.22)*suave((t1 - t)/.26); u = min(1, max(0, (t - t0)/(t1 - t0))); a = -.9 + TAU*vueltas*(u - .10*math.sin(TAU*u)); x, z = math.sin(a)*r, math.cos(a)*r*.9 + .05; h = y[0] + (y[1] - y[0])*math.sin(math.pi*u) + .06*math.sin(TAU*u*5); return ((antes*(1 - k) - (0 if t < t0 + .3 else 1.2*(1 - k)), 0, 0, 1.0 if t0 - .05 < t < t1 + .05 else 0), (k, x, h, z, math.degrees(a) + 90))
    return f
def paj_moja(t):
    k = tramo(t, .92, 1.55, .08, .2); s = tramo(t, 1.10, 1.45, .04, .1); return (.7*(1 - k)*tramo(t, .05, .95, .1, .1) - .7*k, 26*s*math.sin(TAU*t*13), 10*s*math.sin(TAU*t*13 + 1), .35*s*abs(math.sin(TAU*t*9))), EN_NIDO
def paj_salta(t0, sem=3): return lambda t: ((-.5 + 1.6*tramo(t, t0, t0 + .7, .08, .2), 40*math.sin(TAU*t*1.6), 0, .8*campana(t, t0 + .06, .10)), EN_NIDO)
def paj_mareo(t): a = TAU*t/PE.T_ATU*2; return (0, 0, 0, 1.0), (1, .52*math.sin(a), 2.62 + .05*math.sin(2*a), .10 + .52*math.cos(a), math.degrees(a) + 90)
EN_PANZA = (1, .02, .762, -.115, 165)                                                                                   # parado en su pecho, mirándole la cara
def paj_cae(t): k = suave((t - .14)/.16); q = suave((t - .55)/.40); a = V(.35, 2.55, .20)*(1 - q) + V(*EN_PANZA[1:4])*q; return (0, 0, 0, 1.0 if .12 < t < .97 else 0), (k, *a, EN_PANZA[4]*q)
def paj_caido(t): p = campana(t, .9, .07) + campana(t, 1.15, .07) + campana(t, 2.4, .07); b = aire(t, PE.T_CAI/2); return (.2 + .5*p, _saltitos(t, PE.T_CAI, 9), .3*_saltitos(t, PE.T_CAI, 4), .25*p), (1, EN_PANZA[1], EN_PANZA[2] + .018*b, EN_PANZA[3], EN_PANZA[4])
def paj_levanta(t): k = 1 - suave((t - .92)/.24); q = suave(t/.34); a = V(*EN_PANZA[1:4])*(1 - q) + V(.55*math.cos(3*t), 2.45, .30 + .45*math.sin(3*t))*q; return (.4*(1 - k), 0, 0, 1.0 if .02 < t < 1.14 else 0), (k, *a, 160 + 200*t)

# en los gestos de siempre (mastin_tibetano_gestos.py), qué hace él mientras tanto
PAJ_GESTO = {
    'Se_sacude': lambda T: paj_vuela(.55, T - .30, 1, .95, (2.45, 2.65), .5), 'Sorpresa': lambda T: (lambda t: ((.9*tramo(t, .05, .9, .04, .3), 0, 0, tramo(t, .05, .60, .03, .15)), EN_NIDO)), 'Baile': lambda T: (lambda t: ((.35 + .45*abs(math.sin(TAU*t/T*2)), 24*math.sin(TAU*t/T*2), 14*math.sin(TAU*t/T*2 + .6), .25*abs(math.sin(TAU*t/T*4))), EN_NIDO)),
    'Risa': lambda T: (lambda t: ((.5*tramo(t, .3, T - .3, .1, .2) + .3*abs(math.sin(TAU*t*3))*tramo(t, .4, T - .5, .1, .2), 12*math.sin(TAU*t), 0, .30*abs(math.sin(TAU*t*6))*tramo(t, .4, T - .5, .1, .2)), EN_NIDO)), 'Dormido': lambda T: (lambda t: ((-.55 + .06*math.sin(TAU*t/T*2), 34, 16, 0), EN_NIDO)),
    'Se_duerme': lambda T: (lambda t: ((.35 - .90*suave((t - T + 1.1)/1.0), _saltitos(t, T, 21)*(1 - suave((t - T + 1.2)/.8)) + 34*suave((t - T + 1.1)/1.0), 16*suave((t - T + 1.1)/1.0), 0), EN_NIDO)), 'Despierta': lambda T: (lambda t: ((-.55 + 1.45*tramo(t, .06, .75, .04, .3) + .65*suave((t - .8)/.3), 34*(1 - suave(t/.12)), 16*(1 - suave(t/.12)), tramo(t, .05, .50, .03, .12)), EN_NIDO)),
    'Victoria': lambda T: paj_vuela(.42, T - .3, 2)}
def extras_chaman(e, base):
    """Lo que tiene él y nadie más: el farol que cuelga del tótem, y el inquilino."""
    G_, a = E_['R'], None; _, a_, f_, _ = G_._ejes_arma(); ar = -a_; P = e.P
    def f(e_, p, poner, o, W, pos):
        base(e_, p, poner, o, W, pos); R0, r0 = W[e.raiz], pos[e.raiz]; poner('FarolT', lleva(ar, uni(W['Mandoble'].T @ (R0 @ Y1)))); q_ = p['far']; kf = suave(min(1.0, float(q_[0])))*suave((1.10 - float(q_[2]))/.09)
        if kf > .001: e.suelto('FarolT', mz(pos['FarolT'], r0 + R0 @ q_[1:4], kf), mezcla_giro(W['FarolT'], R0 @ lleva(ar, Y1), kf), o, W, pos)                    # dormido, se lo lleva al pecho
        s, g, l, al = (float(x) for x in p.get('paj', (0, 0, 0, 0))); v = [float(x) for x in p.get('pajv', EN_NIDO)]
        poner('Pajaro', giro(x=-10*max(0, s) + 8*max(0, -s)), (0, .046*s, 0)); k = v[0]
        if k > .001: e.suelto('Pajaro', mz(pos['Pajaro'], r0 + R0 @ V(*v[1:4]), k), mezcla_giro(W['Pajaro'], R0 @ ry(math.radians(v[4])), k), o, W, pos)
        poner('PajaroC', giro(x=0, y=g, z=l), (0, .010*max(0, s), 0)); fl = 46*math.sin(TAU*max(4, round(9*e.dura))/e.dura*e.tic)*al
        for q, sg in (('D', 1), ('I', -1)): poner('Pajaro' + q, rz(sg*math.radians(fl + 10*al)) @ ry(-sg*math.radians(82*al)))
    return f

def clips():
    GG, n_ = ('G', 'G'), paj_tranquilo; ag = paj_agarrado(); im = lambda t: {**totem((-.760, 1.050, .260), (-.20, .93, .30), (.35, -.3, .9)), 'manoD': palma('D', (.700, 1.080, .520), (.35, .55, .75), (.1, -.6, .8), .2)}; at = lambda t: {**totem((-.760 + .03*math.sin(TAU*t/PE.T_ATU), .930, .330), (-.12, .97, .20), (.35, 0, .94)), 'manoD': SUELTA_D}
    return [('Idle_loop', T_QC, p_quieto, None, 30, '-', paj_idle), ('Guardia_loop', T_GC, p_guardia_c, None, 30, '-', n_(T_GC, 4, -.25)), ('Caminar_loop', T_CAM, _con(p_caminar, _camina_c, torso=(1, 0, 0), sonrie=(.2, .2)), None, 30, '-', n_(T_CAM, 6, .15)), ('Correr_loop', T_COR, _con(p_correr, _corre_c), None, 30, '-', lambda t: ((-.75 + .22*math.sin(TAU*t/T_COR*2), 0, 0, 0), EN_NIDO)),
            ('Salto', T_SAL, p_salto_c(), None, 30, '-', lambda t: ((-.3 + .9*suave(t/.2), 0, 0, .9*suave(t/.15)), EN_NIDO)), ('Aire_loop', T_AIR, _con(p_aire, lambda t: AIRE_C()), None, 30, '-', lambda t: ((.6, 0, 0, .9), EN_NIDO)), ('Aterriza', T_ATE, _aterriza_c(), C.fx_aterriza, 60, ('-', 'I'), lambda t: ((.6 - 1.7*campana(t, .16, .07) - .55*suave(t/.3), 0, 0, .9*(1 - suave(t/.2))), EN_NIDO)), ('Monta_loop', T_MON*2, _con(p_monta, _monta_c), None, 30, '-', n_(T_MON*2, 8, .4)), ('Monta_corre_loop', .56, _con(p_monta_corre, _monta_c), None, 30, '-', lambda t: ((-.6 + .3*math.sin(TAU*t/.56), 0, 0, .15), EN_NIDO)),
            ('Ataque1', TG, _ataque1c(), None, 60, GG, ag), ('Ataque2', TG, _ataque2c(), None, 60, GG, ag), ('Ataque3', TG, _ataque3c(), fx_ataque3c, 60, GG, paj_salta(.33)),
            ('Totem_vida', T_TOTV, _totem_vida(), fx_totem_vida, 60, GG, paj_salta(.16)), ('Toque', T_TOQ, _toque(), None, 60, GG, n_(T_TOQ, 11, .6)), ('Semilla', T_SEM, _semilla(), None, 60, GG, n_(T_SEM, 12, .7)), ('Circulo', T_CIR, _circulo(), fx_circulo, 60, GG, ag), ('Gran_espiritu', T_GRA, _gran_espiritu(), None, 60, GG, paj_vuela(.36, 1.92, 2)),
            ('Rio', T_RIO, _rio(), None, 60, GG, ag), ('Lluvia', T_LLU, _lluvia(), None, 60, GG, paj_moja), ('Ola', T_OLA, _ola(), None, 60, GG, ag), ('Torrente', T_TOR, _torrente(), None, 60, GG, ag), ('Tormenta', T_TOE, _tormenta(), fx_tormenta, 60, GG, ag),
            ('Raices', T_RAI, _raices(), fx_raices, 60, GG, n_(T_RAI, 13, .5)), ('Piel_roble', T_PIE, _piel_roble(), None, 60, GG, n_(T_PIE, 14, .5)), ('Espinas', T_ESP, _espinas(), fx_espinas, 60, GG, ag), ('Furia_roble', T_FUR, _furia_roble(), fx_furia, 60, GG, paj_vuela(.40, 1.28, 1, .8, (2.3, 2.5), .3)), ('Bosque', T_BOS, _bosque(), None, 60, GG, paj_vuela(.78, 1.78, 1, 1.0, (2.3, 2.6), .8)),
            ('Impacto', PE.T_IMP, _entra_y_sale(PE._impacto(), PE.T_IMP, im), None, 60, GG, lambda t: ((-.25 + 1.2*campana(t, .10, .07), 0, 0, .9*campana(t, .10, .07)), EN_NIDO)), ('Impacto_fuerte', PE.T_IMF, _entra_y_sale(PE._impacto_fuerte(), PE.T_IMF, im), None, 60, GG, lambda t: ((-.25 + 1.4*campana(t, .14, .10), 0, 0, campana(t, .14, .10)), EN_NIDO)),
            ('Aturdido_loop', PE.T_ATU, _con(PE.p_aturdido, at), PE.fx_aturdido, 30, '-', paj_mareo), ('Herido_loop', PE.T_HER, _herido, None, 30, '-', n_(PE.T_HER, 15, .5)), ('Cae', PE.T_CAE, _cae_c(), PE.fx_cae, 60, ('G', '-'), paj_cae), ('Caido_loop', PE.T_CAI, _caido_c, PE.fx_caido, 30, '-', paj_caido), ('Levanta', PE.T_LEV, _levanta_c(), None, 60, ('-', 'I'), paj_levanta), ('Victoria', PE.T_VIC, _victoria_c(), PE.fx_victoria, 30, ('I', 'I'), paj_vuela(.42, 1.90, 2)), ('Orgullo', T_ORG_C, _orgullo_c(), None, 30, ('I', 'I'), paj_orgullo)]
