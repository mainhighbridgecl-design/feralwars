"""Cómo se mueve el gato negro monje, él y ella: puños, palmas y patadas. El esqueleto es el del ladrón (negro_huesos.py) y lo que no cambia sale de sus clips, con esta guardia y este reposo.

    import monje_clips as K; K.animar(m, G, escala)          m: el modelo con la ropa del monje ya puesta (monje_vivo.agrega)

Los segundos son los del juego: el golpe normal entra a los 0,145 (la derecha, I) y a los 0,496 (la izquierda, D); las habilidades a los 0,20, la patada a los 0,45 y la explosión a los 0,40.
Los nombres salen con «_m» al final en el juego: ver monje_juego.py.
"""
import negro_clips as C, negro_pelea as P, negro_gestos as GE, negro_huesos as NH
from negro_gestos import *
E_ = C.E_; NH.hojas_de = lambda e, W, pos: []                                                                          # sin dagas, la capa no tiene que esquivarlas
Y, Z = V(0, 1, 0), V(0, 0, 1)
import negro_vivo as NV, esfinge2_ropa as R2
NV.choques_falda = lambda E: R2.choques(E, x=.012) + [NV.capsula(E.pos['Muslo' + l], E.pos['Canilla' + l], .185 if not S['ella'] else .168, .175 if not S['ella'] else .158) for l in 'DI']      # los bombachos abultan: la túnica va por fuera de ellos
# ------------------------------------------------------------------------------ manos: ('p', dónde, nudillos, pulgar) un puño; ('a', dónde, dedos, palma, cuánto cierra) la mano abierta. La x crece hacia su lado
def H(l, q, w='R', polo=None):
    q = list(q); po = q.pop() if isinstance(q[-1], dict) else {}; w = po.get('w', w); polo = po.get('polo', polo) or (1.0, -.6, -.4); k = V(1, 1, 1) if l == 'D' else V(-1, 1, 1); c = alc(l, np.array(q[1], float)*k); a, b = np.array(q[2], float)*k, np.array(q[3], float)*k
    if q[0] == 'p': return puño(l, c, b, a, w, polo)
    return palma(l, c, a, b, q[4] if len(q) > 4 else .10, w, polo, po.get('pu', .15))
def MA(D, I): return dict(manoD=H('D', D), manoI=H('I', I), inv=(0, 0), vai=(1, 1))
ca = lambda **k: k
CAE = ('a', (.505, .845, .150), (-.18, .10, .98), (-.10, -.98, .16), .30, ca(w='T', polo=(1.0, -.2, -.7)))
REZA = ('a', (.050, 1.170, .560), (.02, 1.0, .12), (-1.0, .02, .05), .02, ca(w='T', polo=(1.0, -.9, .1)))                # la mano de los monjes, parada delante del pecho
CAE = ('a', (.505, .860, .160), (.10, -.95, .30), (-1.0, -.10, .10), .30, ca(w='T', polo=(1.0, -.2, -.7)))
JD, JI = ('a', (.030, .960, .560), (-.72, -.50, .30), (-.10, -.35, -1.0), .20, ca(w='T', polo=(1.0, -.3, -.4))), ('p', (.050, .930, .490), (-.80, -.55, .10), (.0, .3, .95), ca(w='T', polo=(1.0, -.3, -.4)))
QD, QI = el(REZA, JD), el(CAE, JI)
BASE = dict(C.BASE, cadera=(0, -.035, 0), giro=el((0, -6, 0), (0, 6, 0)), torso=el((-1, 3, 0), (-1, -3, 0)), cabeza=el((-2, 3, 0), (-1, -3, 2.5)), parpadoD=.30, parpadoI=.30, cenoD=0, cenoI=0, sonrie=(.35, .35), pieD=pie(.050, 0, -.020, 0, 20), pieI=pie(-.050, 0, .030, 0, -20), manoD=SUELTA_D, manoI=SUELTA_I, inv=(0, 0), vai=(1, 1))
con, mas, claves = posturas(BASE, C.AT, arco=('manoD', 'manoI'))
_e = V(-1, 1, 1)

# ------------------------------------------------------------------------------ quieto y en guardia
T_IDLE = 6.0
def PO(**k): return con(**{**MA(QD, QI), **k})
def p_idle(t):
    """Respira hondo y con los ojos a medio cerrar. A mitad de camino algo le llama la atención con una oreja, después se suelta el cuello y vuelve a su calma."""
    T_ = T_IDLE; b = aire(t, T_/2); s = seno(t, T_); par = parpadeo(t, .9, 2.7, 5.1); p = PO(); k = tramo(t, 3.55, 4.75, .30, .35); gi = curva([(0, 0), (1.10, 0), (1.50, el(-20, 20)), (2.50, el(-20, 20)), (3.00, 0), (6.0, 0)], t)
    mas(p, cadera=(-.006*s, .012*b - .004, 0), torso=(-2.6*b + .8, gi*.12, -.6*s), cabeza=(-1.4*b + 3*k, gi, -1.0*s + 13*k*math.sin(TAU*(t - 3.55)/1.2)), respira=1.8*b - .3, mirada=(gi*.35, 0), parpadoD=.70*par - .12*tramo(t, 1.35, 2.6, .15, .2) + .5*k, parpadoI=.70*par - .12*tramo(t, 1.35, 2.6, .15, .2) + .5*k, sonrie=(.35*k, .35*k), manoD=mm(.002*s, .012*b, .006*b), manoI=mm(-.004*s, .010*b, .006*b),
        orejaI=(0, 0, 28*campana(t, .95, .22) + 12*campana(t, 5.2, .15)), orejaD=(0, 0, 26*campana(t, 1.18, .20)), cola=(2 + 3*b, -10*s - 4*math.sin(TAU*t/T_*2 + .7), -22*campana(t, 2.2, .34) + 22*campana(t, 4.4, .40)), nariz=-2.5*campana(t, 1.75, .2)); return p
T_GUA = 1.60
GD = ('a', (.110, 1.330, .770), (-.10, .86, .50), (-.55, -.40, .74), .12, ca(polo=(1.0, -.9, -.2)))                     # la de adelante, abierta, mide la distancia
GI = el(('p', (.250, 1.060, .420), (-.05, .18, 1.0), (.10, 1.0, -.1), ca(polo=(1.0, -.5, -.9))), ('a', (.200, 1.090, .500), (-.12, .20, 1.0), (.05, 1.0, .10), .22, ca(polo=(1.0, -.6, -.7))))          # él, el puño cargado al costado; ella, la palma hacia arriba
PD, PI = lambda x=.070, z=.290, y=0.0, a=6, *r: pie(x, y, z, 0, a, *r), lambda x=-.110, z=-.260, y=0.0, t=0, a=-58, *r: pie(x, y, z, t, a, *r)
def GU(**k):
    """El arco: la pierna de adelante doblada, la de atrás estirada, una mano que mide y la otra cargada."""
    return con(**{**dict(cadera=(.005, -.185, .010), giro=(5, -30, 0), torso=(5, -4, 0), cabeza=(0, 0, el(2, -3)), parpadoD=.26, parpadoI=.26, cenoD=9, cenoI=9, sonrie=(.10, .10), grune=(0, 0), pieD=PD(), pieI=PI(), colaF=(.35, 0, 0, .10), cola=(8, 0, 0), orejaD=(4, 2, 0), orejaI=(4, 2, 0), **MA(GD, GI)), **k})
def p_guardia(t):
    T_ = T_GUA; a = TAU*t/T_; b = .5 - .5*math.cos(a); w = math.sin(a); p = GU(); mas(p, cadera=(-.010*w, -.020*b, .008*w), giro=(0, -1.6*w, 0), torso=(1.0*b, 0, -.6*w), cabeza=(-.9*b, 1.2*w, -.6*w), manoD=mm(.022*w, .022*b, .020*math.cos(a) - .020), manoI=mm(.004*math.sin(a + .6), .010*b, .012*w), respira=1.4*b, cola=(3*b, -14*w, -14*math.sin(a + .8)), parpadoD=.55*campana(t, 1.10, .08), parpadoI=.55*campana(t, 1.10, .08)); return p
def P0(): return p_idle(0.0)
def G0(): return p_guardia(0.0)
def LI(**k): return con(P0(), **{**dict(manoD=SUELTA_D, manoI=SUELTA_I, inv=(1, 1), vai=(1, 1)), **k})
_AR = C.AR
def AR(D, I): return dict(_AR(D, I), vai=(1, 1))
def nada(*a, **k): return []
def nada_f(*a, **k): return {}
for M_x in (C, P, GE):                                                                                                  # las funciones que se aprovechan del ladrón salen de esta guardia y de este reposo
    for n_, v_ in dict(con=con, mas=mas, claves=claves, p_idle=p_idle, p_guardia=p_guardia, P0=P0, G0=G0, GU=GU, LI=LI, MI=LI, AR=AR, guarda=nada, saca=nada, brillo=nada_f, gira=lambda *a, **k: None, BASE=BASE).items():
        if hasattr(M_x, n_): setattr(M_x, n_, v_)
GE._env = lambda v=0, f=.1, **k: LI(**k)
def _media(K, T, suma=None, entra=.30, sale=.34, **k): return claves([(0, P0())] + K + [(T, P0())], suma=suma, **k)
GE.media = _media

T_CAM = C.T_CAM
def p_caminar(t):
    """Camina derecho y sin apuro, como quien barre el patio del templo: él con una mano delante del pecho, ella con los brazos sueltos."""
    p = C.p_caminar(t); u = t/T_CAM; a = TAU*u; c = math.cos(a); h = .5 + .5*math.cos(2*(a - TAU*.30)); p['cadera'][1] += .040; p['giro'][0] -= 3; p['torso'][0] -= 4; p['cabeza'][0] += 1; p['parpadoD'][0] += .06; p['parpadoI'][0] += .06; p['sonrie'][:] = (.35, .35); br = lambda k: C._brazo(k); p['inv'][:] = 0; p['vai'][:] = 1
    p['manoI'][:] = br(.5 + .36*c); p['manoD'][:] = H('D', REZA) if not ELLA else espejo_(br(.5 - .36*c)); mas(p, manoD=mm(0, .014*h, 0)) if not ELLA else None; return p
def p_correr(t):
    """Corre liviano: el tronco derecho, los puños que acompañan y la túnica al viento."""
    p = C.p_correr_libre(t); p['inv'][:] = 0; p['vai'][:] = 1; p['sonrie'][:] = (.2, .2); p['cenoD'][0] = p['cenoI'][0] = 4; return p
T_MON = C.T_MON
def MO(**k): return con(**{**dict(cadera=(0, -.575, -.060), giro=(-8, 0, 0), torso=(8, 0, 0), cabeza=(-2, 0, 0), pieD=pie(.330, .030, .430, 0, 40, -58), pieI=pie(-.330, .030, .430, 0, -40, -58), colaF=(0, 0, 0, .60), cola=(10, 0, 0), manoI=puño('I', (-.170, .950, .520), (.55, .60, .45), (.35, -.25, .90), 'T', polo=(1.0, -.4, -.5)), manoD=H('D', REZA)), **k})
C.MO = MO

# ------------------------------------------------------------------------------ golpes
TG, G1, G2, SALE = P.TG, P.G1, P.G2, P.SALE
IRA = dict(grune=(.7, .7), cenoD=13, cenoI=13, parpadoD=.24, parpadoI=.24)
pz = lambda W, pos, l, z=.09: palma_c(W, pos, l, .02, z)
def destello(W, pos, t, ts, l='D', k=1.0, d=.17, z=.12):
    """El fogonazo de los nudillos cuando el golpe entra."""
    u = (t - ts)/d; return {'Fulgor' + l: (pz(W, pos, l, z), rz(1.5*u), 1.9*k*nace(u, .18, .6))} if 0 < u < 1 else {}
def hojas(t, t0, c, n=6, dura=.8, r=.5, y=.7, k=1.0, base=0, v=1.0):
    """Hojitas que se levantan en remolino."""
    d = {}
    for i in range(n):
        u = (t - t0 - .02*i)/(dura*(.8 + .08*(i % 4)))
        if 0 < u < 1: g = 2.4*i + base + 5*v*u; d[f'Hoja{(i + base) % 6}'] = (np.asarray(c, float) + V(math.cos(g)*r*(.6 + .6*u), y*u*(.6 + .2*(i % 3)), math.sin(g)*r*(.6 + .6*u)), ry(-g) @ rx(6*u + i), V(1, 1, 1)*1.5*k*nace(u, .15, .5))
    return d
punch = lambda x=.030, y=1.200, z=1.020, w='R': ('p', (x, y, z), (0, 0, 1), (-1, .15, 0), ca(w=w, polo=(1.0, -.5, -.2)))      # el directo: el puño gira y el pulgar queda para adentro
carga = lambda y=1.060, z=.200, x=.330: ('p', (x, y, z), (-.05, .10, 1), (.35, .93, 0), ca(polo=(.8, -.3, -1.0)))
AV = dict(pieD=PD(.060, .400), pieI=PI(-.110, -.270, 0, 24, -40))                                                       # el paso adelante
def _ataque1():
    """Directo de derecha y directo de izquierda, con toda la cadera."""
    a = GU(cadera=(-.010, -.170, -.020), giro=(3, -42, 0), torso=(2, -12, 0), **MA(GD, carga(1.090, .160)))
    g = GU(cadera=(.020, -.190, .080), giro=(9, 10, 0), torso=(10, 20, 0), boca=8, **IRA, **MA(carga(1.120, .300, .270), punch(.020, 1.230, .980))); s = con(g, torso=(9, 23, 0), boca=3)
    b = GU(cadera=(.010, -.195, .030), giro=(7, 16, 0), torso=(7, 24, 0), **MA(carga(1.080, .150), ('p', (.110, 1.220, .760), (0, .1, 1), (-.8, .5, 0))))
    e = GU(cadera=(0, -.225, .160), giro=(12, -14, 0), torso=(14, -28, 0), cabeza=(2, 0, 0), **AV, **IRA, boca=15, **MA(punch(.020, 1.190, 1.020), carga(1.090, .240, .280))); f = con(e, cadera=(0, -.220, .150), torso=(13, -25, 0), boca=5)
    return claves([(0, G0()), (.065, a), (G1, g), (.215, s), (.385, b), (G2, e), (.585, f), (TG, G0())])
def _ataque2():
    """Gancho de abajo con la derecha y, desde ahí, la palma de la izquierda al mentón."""
    a = GU(cadera=(-.020, -.270, -.010), giro=(12, -36, 0), torso=(16, -14, 5), **MA(GD, ('p', (.340, .790, .160), (-.1, .1, 1), (.4, .9, 0), ca(polo=(1.0, -.1, -.9)))))
    g = GU(cadera=(.020, -.110, .070), giro=(1, 8, 0), torso=(-2, 22, 4), cabeza=(-4, 0, 0), boca=9, **IRA, **MA(carga(1.120, .320, .260), ('p', (.040, 1.420, .720), (.02, .92, .35), (.55, -.20, .75), ca(polo=(1.0, -1.0, .1))))); s = con(g, cadera=(.02, -.09, .07), torso=(-5, 26, 6), boca=3, **MA(carga(1.100, .280, .280), ('p', (.000, 1.560, .640), (.02, .95, .20), (.55, -.10, .80), ca(polo=(1.0, -1.0, .1)))))
    b = GU(cadera=(.010, -.230, .010), giro=(10, 14, 0), torso=(12, 22, 0), **MA(('a', (.330, 1.000, .200), (.2, .55, .8), (0, -.2, 1), .15, ca(polo=(1.0, -.1, -1.0))), ('p', (.220, 1.220, .640), (0, .6, .8), (-.6, .5, 0))))
    e = GU(cadera=(0, -.190, .160), giro=(8, -12, 0), torso=(8, -28, 0), cabeza=(-2, 0, 0), **AV, **IRA, boca=15, **MA(('a', (.020, 1.330, .980), (.10, .97, .15), (0, -.05, 1), .0, ca(polo=(1.0, -.7, -.2))), carga(1.080, .220, .300))); f = con(e, boca=5, torso=(7, -25, 0))
    return claves([(0, G0()), (.065, a), (G1, g), (.215, s), (.385, b), (G2, e), (.585, f), (TG, G0())])
def _ataque3():
    """El remate: revés con el dorso, media vuelta y patada giratoria a la altura de la cara."""
    a = GU(cadera=(-.010, -.180, -.020), giro=(4, -46, 0), torso=(4, -20, 0), **MA(GD, ('p', (-.050, 1.200, .440), (-.9, .2, .2), (0, 1, 0), ca(polo=(1.0, -.2, .1)))))
    g = GU(cadera=(.020, -.170, .060), giro=(6, 10, 0), torso=(6, 18, 0), boca=9, **IRA, **MA(carga(1.120, .300, .280), ('p', (.200, 1.330, .880), (.40, .10, .90), (.0, 1, 0))))
    v = GU(raiz=(0, .060, .020), cadera=(0, -.070, 0), giro=(-6, 0, 0), torso=(-4, -10, 0), pieD=pie(.060, .0, .050, 26, 10), pieI=pie(-.090, .420, .180, 0, -10, 20, 0, 1), viento=.7, **MA(('p', (.270, 1.230, .420), (-.2, .6, .7), (-.4, .6, 0)), ('p', (.300, 1.180, .380), (-.2, .6, .7), (-.4, .6, 0))))
    e = GU(raiz=(0, .050, .040), cadera=(-.030, .000, .050), giro=(-34, 24, 8), torso=(8, -16, -6), cabeza=(14, -10, 0), pieD=pie(.040, .0, .060, 24, 46), pieI=pie(.060, 1.180, .980, 0, -30, -62, 0, 1), **IRA, boca=20, viento=.7, **MA(('p', (.300, 1.180, .380), (-.2, .5, .8), (-.4, .6, 0)), ('p', (.560, .960, -.120), (.4, -.2, .5), (.0, 1, .2)))); f = con(e, boca=8, cadera=(-.03, -.01, .04))
    r = GU(cadera=(0, -.230, .040), giro=(10, -10, 0), torso=(12, -8, 0), pieI=pie(-.060, .200, .420, 0, -14, 10, 0, .8), boca=3)
    return claves([(0, G0()), (.060, a), (G1, g), (.30, v), (G2, e), (.580, f), (.68, r), (TG, G0())], suma=giro_(.17, .47, 1, .05))
def fx_a12(t, W, pos): return junta(destello(W, pos, t, G1 - .02, 'I', .8), destello(W, pos, t, G2 - .02, 'D'))
def fx_a3(t, W, pos):
    d = destello(W, pos, t, G1 - .02, 'I', .8); u = (t - G2 + .02)/.2
    if 0 < u < 1: d['FulgorD'] = (pos['PieI'] + W['PieI'] @ V(0, -.06, .12), rz(1.5*u), 2.5*nace(u, .18, .6))
    return junta(d, polvo(t, .30, V(.05, .05, .05), 5, .6, .32, base=0, abre=.5))

def golpe(n, T_, K, ts, suma=None, fx=None, fps=60, de='puno', u=('G', 'G')): return P.golpe(n, T_, K, ts, suma, fx, fps, de, u)
def rafaga(ts, y=1.22, pal=False, alto=None):
    """Las posturas de una seguidilla: en cada tiempo entra una mano y la otra vuelve."""
    K = []
    for i, t in enumerate(ts):
        s = 1 if i % 2 else -1; yy = y + .10*((i*2) % 3 - 1) + (alto(i) if alto else 0); x = .02 + .05*((i % 3) - 1); g = punch(x, yy, 1.000) if not pal else ('a', (x + .02, yy + .03, .960), (.10, .97, .15), (0, -.05, 1), .0, ca(polo=(1.0, -.7, -.2))); c = carga(1.120, .260, .280); K.append((t, GU(cadera=(0, -.205, .110), giro=(8, -6 - 6*s, 0), torso=(9, -s*20, s*2), cabeza=(2, 0, 0), **AV, **IRA, boca=6 + 5*(i % 3), viento=.35, **(MA(g, c) if s > 0 else MA(c, g)))))
    return K
RAF = tuple(round(.20 + .10*i, 2) for i in range(5)); CIEN = tuple(round(.20 + .12*i, 2) for i in range(8)); PAL = tuple(round(.20 + .25*i, 2) for i in range(6))
def chispas(ts, l0=1): return lambda t, W, pos: junta({}, *[destello(W, pos, t, x - .02, 'D' if i % 2 else 'I', 1.0, .11) for i, x in enumerate(ts)])

# ------------------------------------------------------------------------------ Puños
def rafaga_de_punos():
    """Cinco directos que casi no se ven, y sopla los nudillos."""
    a = GU(cadera=(0, -.230, -.010), giro=(6, -30, 0), torso=(4, -10, 0), **MA(carga(1.10, .22, .30), carga(1.10, .14)))
    return golpe('Rafaga_de_punos', 1.05, [(.10, a)] + rafaga(RAF) + [(.68, con(rafaga(RAF)[-1][1], boca=2)), (.84, GU(cadera=(0, -.16, 0), cabeza=(4, 0, 0)))], RAF, fx=chispas(RAF))
def patada_voladora():
    """Agacha, salta y vuela con una pierna adelante. Pega a los 0,45."""
    a = GU(cadera=(0, -.330, -.040), giro=(18, 0, 0), torso=(22, 0, 0), cabeza=(-12, 0, 0), **MA(carga(.960, -.100, .420), carga(.960, -.100, .420)))
    v = GU(raiz=(0, .100, 0), cadera=(0, .020, 0), giro=(-10, 10, 0), torso=(14, 0, 0), cabeza=(-2, 0, 0), pieD=pie(.050, .480, .060, 0, 10, 60, 0, 1), pieI=pie(-.050, .560, .330, 0, -8, 10, 0, 1), viento=1.0, **MA(('p', (.300, 1.200, .380), (-.2, .6, .7), (-.4, .6, 0)), ('p', (.420, 1.060, .260), (-.1, .5, .8), (-.2, .9, 0))))
    g = GU(raiz=(0, .160, .040), cadera=(0, .010, .040), giro=(-32, 14, 0), torso=(16, 6, 0), cabeza=(12, -10, 0), pieD=pie(.050, .420, .010, 0, 10, 66, 0, 1), pieI=pie(-.020, .800, 1.000, 0, -6, -78, 0, 1), **IRA, boca=20, viento=1.2, **MA(('p', (.280, 1.240, .460), (-.1, .6, .8), (-.4, .6, 0)), ('p', (.620, .980, -.180), (.4, -.2, .4), (.0, 1, .2)))); h = con(g, raiz=(0, .140, .060), boca=10)          # lo que sube en el aire (1,6 bloques) lo pone el juego (lanzador.gd, _dash)
    c = GU(cadera=(0, -.320, .030), giro=(16, 0, 0), torso=(20, 0, 0), cabeza=(-12, 0, 0), pieD=PD(.120, -.080, 0, 22), pieI=PI(-.090, .290, 0, 0, -14), viento=.3, **MA(('a', (.560, .960, .260), (.6, .1, .7), (0, -1, .1), .1), ('p', (.300, 1.060, .420), (0, .2, 1), (.1, 1, 0))))
    def fx(t, W, pos):
        u = (t - .43)/.22; d = {} if not 0 < u < 1 else {'FulgorI': (pos['PieI'] + W['PieI'] @ V(0, -.06, .14), rz(1.5*u), 3.0*nace(u, .18, .6))}; return junta(d, polvo(t, .09, V(0, .05, -.10), 4, .6, .34, base=0, abre=.45), polvo(t, .60, V(0, .05, .05), 4, .7, .38, base=4, abre=.55))
    return golpe('Patada_voladora', 1.00, [(.085, a), (.24, v), (.40, g), (.47, h), (.60, c), (.72, con(c, boca=0))], .45, de='pie', fx=fx)
def codazo():
    """Un paso adentro y el codo de punta. Seco."""
    a = GU(cadera=(-.010, -.190, -.050), giro=(4, -46, 0), torso=(4, -20, 0), **MA(GD, ('p', (.250, 1.230, .250), (-.7, .1, .7), (.0, 1, 0), ca(polo=(1.0, .0, -.4)))))
    g = GU(raiz=(0, 0, .10), cadera=(.010, -.240, .160), giro=(8, 34, 0), torso=(8, 38, 0), cabeza=(0, -10, 0), pieI=pie(-.020, 0, .420, 0, 10), pieD=pie(.110, 0, -.200, 20, 46), **IRA, boca=16, viento=.5, **MA(('a', (-.030, 1.200, .420), (-.6, .5, .5), (-.4, .2, .9), .1, ca(polo=(1.0, -.6, .0))), ('p', (-.080, 1.260, .400), (-1.0, .05, .05), (.0, .2, -1), ca(polo=(.35, .10, 1.0))))); s = con(g, boca=6, cadera=(.01, -.235, .15))
    def fx(t, W, pos): u = (t - .18)/.22; return {'FulgorI': (pos['AntebrazoI'] + V(0, 0, .16), rz(1.5*u), 2.8*nace(u, .18, .6))} if 0 < u < 1 else {}
    return golpe('Codazo', .85, [(.10, a), (.20, g), (.34, s), (.46, con(s, boca=2, viento=0))], .20, de='codo', fx=fx)
def cien_golpes():
    """Ocho en menos de un segundo; el último, con las dos manos."""
    K = rafaga(CIEN[:-1], 1.24); a = GU(cadera=(0, -.250, -.020), giro=(8, -10, 0), torso=(8, 0, 0), cabeza=(4, 0, 0), **MA(carga(1.12, .10, .34), carga(1.12, .10, .34)))
    f = GU(cadera=(0, -.230, .170), giro=(12, 0, 0), torso=(15, 0, 0), cabeza=(-4, 0, 0), pieD=PD(.080, .420), pieI=PI(-.110, -.300, 0, 26, -34), **IRA, boca=24, viento=.7, **MA(punch(.110, 1.210, .960), punch(.110, 1.210, .960)))
    return golpe('Cien_golpes', 1.50, [(.10, a)] + K + [(CIEN[-1], f), (1.20, con(f, boca=8)), (1.32, GU(cadera=(0, -.15, 0), boca=0))], CIEN, fx=lambda t, W, pos: junta(chispas(CIEN[:-1])(t, W, pos), destello(W, pos, t, CIEN[-1] - .02, 'D', 1.5, .25), destello(W, pos, t, CIEN[-1] - .02, 'I', 1.5, .25)))
def puno_del_dragon():
    """La definitiva: baja el puño hasta la cadera, y lo que sale de ahí es un dragón. Aguanta el brazo firme mientras pasa."""
    a = GU(raiz=(0, 0, -.06), cadera=(-.020, -.300, -.080), giro=(4, -58, 0), torso=(2, -26, 0), cabeza=(2, 8, 0), **IRA, viento=.6, **MA(('a', (-.020, 1.200, .760), (-.2, .8, .55), (-.2, -.1, 1), .1), ('p', (.360, .960, -.080), (-.05, .10, 1), (.3, 1, 0), ca(polo=(.8, -.1, -1.0)))))
    g = GU(raiz=(0, 0, .04), cadera=(.010, -.310, .190), giro=(12, 20, 0), torso=(14, 26, 0), cabeza=(-4, -4, 0), pieD=PD(.080, .480), pieI=PI(-.130, -.340, 0, 20, -44), grune=(1, 1), cenoD=17, cenoI=17, parpadoD=.18, parpadoI=.18, boca=32, viento=2.0, tela=(.3, 88), eriza=.5, colaF=(.5, 0, 0, .3), **MA(('p', (.420, 1.060, -.060), (-.05, .1, 1), (.3, 1, 0), ca(polo=(.8, -.2, -1.0))), punch(.000, 1.250, 1.040))); h = con(g, boca=26); r = GU(cadera=(0, -.220, .080), torso=(7, 0, 0), boca=5, viento=.4)
    return golpe('Puno_del_dragon', 1.70, [(.12, a), (.20, g), (.42, h), (1.02, con(h, boca=20, viento=1.2)), (1.28, r)], .20, suma=tiembla(.22, 1.05, 1.0), fx=lambda t, W, pos: junta(destello(W, pos, t, .18, 'I', 2.6, .4), polvo(t, .21, V(0, .05, .2), 8, .8, .42, base=0, abre=.7)))

# ------------------------------------------------------------------------------ Viento
TOR = (.20, .70, 1.20, 1.70); REM = (.20, .60, 1.00, 1.40)
AS = lambda y=1.30, z=.05, x=.800, ny=-.3: ('a', (x, y, z), (.95, .10, .25), (0, ny, 1), .0, ca(polo=(1.0, -.3, -.6)))              # el brazo abierto, la palma que corta el aire
def torbellino():
    """Gira y gira con los brazos abiertos, la túnica hecha una campana. Todo se le viene encima."""
    B_ = dict(cadera=(0, -.110, 0), giro=(0, 0, 0), torso=(0, 0, 0), cabeza=(-4, 0, 0), pieD=pie(.050, .020, .050, 22, 16), pieI=pie(-.060, .230, -.030, 0, -26, 34, 0, .9), feliz=0, parpadoD=.72, parpadoI=.72, cenoD=0, cenoI=0, sonrie=(.4, .4), viento=1.6, tela=(.5, 88)); q = lambda y1, y2: GU(**{**B_, **MA(AS(y1), AS(y2))})
    a = GU(cadera=(0, -.270, 0), giro=(8, -24, 0), torso=(10, -26, 0), **MA(('a', (-.080, 1.150, .520), (-.8, .2, .5), (-.4, -.3, .8), .1), ('a', (.420, 1.000, .260), (.5, .1, .7), (-.6, -.6, .3), .1)))
    c = GU(cadera=(0, -.260, 0), giro=(6, 0, 0), torso=(8, 0, 0), viento=.5, **MA(('a', (.560, 1.060, .320), (.6, .2, .7), (0, -1, .1), .1), ('a', (.560, 1.060, .320), (.6, .2, .7), (0, -1, .1), .1)))
    return golpe('Torbellino', 2.40, [(.10, a), (.22, q(1.30, 1.30)), (.70, q(1.56, 1.06)), (1.20, q(1.10, 1.56)), (1.75, q(1.40, 1.40)), (2.02, c), (2.18, con(c, viento=0))], TOR, de='cuerpo', suma=giro_(.10, 1.98, 7, .010), fx=lambda t, W, pos: junta(hojas(t, .20, V(0, .25, 0), 6, 1.7, .95, 1.4, 1.2, 0, 2.6), polvo(t, 1.95, V(0, .05, 0), 5, .8, .4, base=0, abre=.7)))
def paso_del_viento():
    """Se inclina, se borra y aparece seis bloques más allá, sin una hoja movida."""
    a = GU(cadera=(0, -.300, .020), giro=(24, 0, 0), torso=(20, 0, 0), cabeza=(-14, 0, 0), **MA(('a', (.520, .900, -.200), (.2, -.5, -.8), (0, .3, -1), .1), ('a', (.520, .900, -.200), (.2, -.5, -.8), (0, .3, -1), .1)))
    g = GU(cadera=(0, -.230, .100), giro=(40, 0, 0), torso=(26, 0, 0), cabeza=(-24, 0, 0), pieD=pie(.060, .330, .360, 0, 4, -10, 0, .9), pieI=pie(-.060, .470, -.560, 0, -6, 60, 0, 1), viento=2.4, tela=(.2, 60), colaF=(0, 0, 0, 1), parpadoD=.45, parpadoI=.45, orejaD=(-18, 6, 0), orejaI=(-18, 6, 0), **MA(('a', (.420, 1.240, -.660), (.1, .1, -1), (0, 1, .1), .05, ca(polo=(1.0, .4, -.4))), ('a', (.420, 1.240, -.660), (.1, .1, -1), (0, 1, .1), .05, ca(polo=(1.0, .4, -.4))))); g2 = con(g, pieD=pie(.060, .470, -.560, 0, 6, 60, 0, 1), pieI=pie(-.060, .330, .360, 0, -4, -10, 0, .9))
    c = GU(cadera=(0, -.280, -.040), giro=(-2, -20, 0), torso=(4, 0, 0), pieD=PD(.080, .380), viento=.8, **MA(('a', (.060, 1.260, .700), (0, 1, .1), (-1, 0, .1), .0), ('a', (.600, 1.000, -.200), (.6, -.1, -.7), (0, -1, 0), .05)))
    return golpe('Paso_del_viento', .90, [(.06, a), (.17, g), (.30, g2), (.43, g), (.58, c), (.72, con(c, viento=.2))], .05, de='cuerpo', fx=lambda t, W, pos: junta(hojas(t, .05, V(0, .3, -.3), 6, .7, .4, .8, 1.1, 0, 1.0), polvo(t, .54, V(0, .05, .25), 4, .7, .36, base=0, abre=.5)))
def palmada_de_aire():
    """Junta el aire en el pecho y lo empuja con las dos palmas."""
    a = GU(cadera=(0, -.200, -.080), giro=(0, 0, 0), torso=(-6, 0, 0), respira=2.6, **MA(('a', (.200, 1.180, .360), (.2, .8, .5), (-.1, -.2, 1), .15, ca(polo=(1.0, -.2, -.5))), ('a', (.200, 1.180, .360), (.2, .8, .5), (-.1, -.2, 1), .15, ca(polo=(1.0, -.2, -.5)))))
    g = GU(cadera=(0, -.260, .170), giro=(10, 0, 0), torso=(12, 0, 0), cabeza=(-4, 0, 0), pieD=PD(.080, .420), pieI=PI(-.110, -.300, 0, 26, -34), **IRA, boca=22, viento=1.4, respira=-1.0, **MA(('a', (.110, 1.240, .930), (.15, .97, .10), (0, -.05, 1), .0), ('a', (.110, 1.240, .930), (.15, .97, .10), (0, -.05, 1), .0))); h = con(g, boca=10, viento=.7)
    return golpe('Palmada_de_aire', .95, [(.11, a), (.20, g), (.42, h), (.60, con(h, boca=2, viento=0))], .20, de='palmas', suma=tiembla(.20, .40, .6), fx=lambda t, W, pos: hojas(t, .18, V(0, .9, .9), 6, .6, .35, .4, 1.1, 0, 1.2))
def remolino():
    """Barre el piso con la pierna, dos vueltas a ras de suelo, y se levanta girando con el viento detrás."""
    b = GU(cadera=(-.020, -.500, 0), giro=(20, 0, 0), torso=(24, 0, 0), cabeza=(-22, 0, 0), pieD=pie(.080, 0, .040, 24, 30), pieI=pie(-.820, .250, .120, 0, -80, 0, 0, .7), viento=1.2, tela=(.5, 80), **IRA, **MA(('a', (.520, .420, .420), (.4, -.1, .9), (0, -1, 0), .05), ('a', (.700, 1.060, .050), (.95, .2, .2), (0, -.4, .9), .05)))
    d = GU(cadera=(0, -.150, 0), giro=(2, 0, 0), torso=(-2, 0, 0), cabeza=(-6, 0, 0), pieD=pie(.080, .0, .080, 20, 16), pieI=pie(-.080, .0, -.080, 20, -16), viento=1.6, tela=(.5, 88), **MA(('a', (.560, 1.560, .200), (.4, .85, .3), (-.3, -.1, 1), .05), ('a', (.660, 1.060, .150), (.9, .1, .4), (0, -.4, .9), .05))); d2 = con(d, **MA(('a', (.360, 1.800, .150), (.1, 1, .1), (-.3, 0, 1), .05), ('a', (.360, 1.800, .150), (.1, 1, .1), (-.3, 0, 1), .05)))
    c = GU(cadera=(0, -.230, 0), torso=(6, 0, 0), viento=.4, **MA(('a', (.180, 1.020, .620), (-.1, .1, 1), (0, -1, 0), .1), ('a', (.180, 1.020, .620), (-.1, .1, 1), (0, -1, 0), .1)))
    return golpe('Remolino', 2.05, [(.12, con(b, cadera=(0, -.40, 0))), (.22, b), (.78, b), (1.00, d), (1.42, d2), (1.66, c), (1.86, con(c, viento=0))], REM, de='cuerpo', suma=giro_(.10, 1.60, 4, .02), fx=lambda t, W, pos: junta(polvo(t, .20, V(0, .05, 0), 8, .9, .42, base=0, abre=.9), hojas(t, .55, V(0, .2, 0), 6, 1.2, .8, 1.3, 1.2, 0, 2.2)))
def tornado():
    """La definitiva: recoge el viento del suelo dando una vuelta entera y lo manda parado para adelante."""
    a = GU(cadera=(0, -.360, 0), giro=(14, -40, 0), torso=(18, -30, 0), cabeza=(-6, 20, 0), viento=1.0, **IRA, **MA(('a', (.100, .640, .520), (-.6, .2, .7), (0, -.3, 1), .05), ('a', (.640, .800, -.120), (.7, .1, -.5), (0, -.5, .9), .05)))
    g = GU(cadera=(.010, -.150, .120), giro=(-2, 10, 0), torso=(-6, 12, 0), cabeza=(-6, 0, 0), pieD=PD(.080, .380), pieI=PI(-.110, -.260, 0, 26, -34), grune=(1, 1), cenoD=15, cenoI=15, boca=30, viento=2.2, tela=(.4, 90), eriza=.4, colaF=(.6, 0, 0, .2), **MA(('a', (.260, 1.480, .820), (.15, .95, .2), (0, .0, 1), .0), ('a', (.200, 1.300, .900), (.15, .95, .2), (0, .0, 1), .0)))
    h = con(g, boca=20, **MA(('a', (.360, 1.720, .620), (.3, .95, .1), (0, .1, 1), .0), ('a', (.360, 1.680, .640), (.3, .95, .1), (0, .1, 1), .0))); r = GU(cadera=(0, -.220, .02), torso=(6, 0, 0), viento=.4, boca=3)
    return golpe('Tornado', 1.60, [(.10, a), (.21, g), (.46, h), (.98, h), (1.24, r)], .20, de='palmas', suma=junto(giro_(.03, .20, 1, .04), tiembla(.24, .98, .8)), fx=lambda t, W, pos: junta(hojas(t, .12, V(0, .2, .2), 6, 1.2, .7, 1.6, 1.3, 0, 2.4), polvo(t, .21, V(0, .05, .3), 8, .9, .42, base=0, abre=.8)))

# ------------------------------------------------------------------------------ Chi
T_MED = 2.60
def LOTO_(**k):
    """Sentado en el aire con las piernas cruzadas."""
    return con(P0(), **{**dict(raiz=(0, .460, 0), cadera=(0, -.540, 0), giro=(0, 0, 0), torso=(0, 0, 0), cabeza=(2, 0, 0), pieD=pie(-.210, .530, .300, 0, -64, 0, 0, 1), pieI=pie(.210, .560, .400, 0, 64, 0, 0, 1), parpadoD=1, parpadoI=1, cenoD=0, cenoI=0, sonrie=(.6, .6), colaF=(0, 0, .7, 0), viento=.7, tela=(.3, 80), **MA(('a', (.450, .800, .340), (.35, -.10, .93), (0, 1, .1), .22, ca(w='T', polo=(1.0, .0, -.6))), ('a', (.450, .800, .340), (.35, -.10, .93), (0, 1, .1), .22, ca(w='T', polo=(1.0, .0, -.6))))), **k})
def meditacion():
    """Se eleva en loto, junta las palmas y respira. Dos segundos en que nada lo apura."""
    r_ = MA(('a', (.022, 1.190, .520), (0, 1, .10), (-1, 0, 0), .0, ca(w='T', polo=(1.0, -.6, -.1))), ('a', (.022, 1.190, .520), (0, 1, .10), (-1, 0, 0), .0, ca(w='T', polo=(1.0, -.6, -.1)))); a = GU(cadera=(0, -.260, 0), giro=(4, 0, 0), torso=(8, 0, 0), cabeza=(8, 0, 0), parpadoD=.8, parpadoI=.8, pieD=pie(.080, 0, .040, 0, 24), pieI=pie(-.080, 0, .040, 0, -24), **r_)
    def suma(p, t): k = tramo(t, .30, 2.20, .25, .25); w = math.sin(TAU*(t - .3)/1.9); mas(p, raiz=(0, .045*k*w, 0), respira=2.0*k*max(0, math.sin(TAU*(t - .3)/.95)), torso=(-2*k*w, 0, 0), cola=(0, 14*k*w, 16*k*math.sin(TAU*(t - .3)/1.9 - .8)))
    L = LOTO_(); return golpe('Meditacion', T_MED, [(.14, a), (.44, con(L, **r_)), (.90, con(L, **r_)), (1.25, L), (2.06, L), (2.28, con(L, raiz=(0, .14, 0), cadera=(0, -.24, 0), pieD=pie(.060, .100, .080, 0, 16, 20, 0, 1), pieI=pie(-.060, .160, .080, 0, -16, 20, 0, 1), parpadoD=.6, parpadoI=.6)), (2.42, GU(cadera=(0, -.24, 0), torso=(6, 0, 0)))], .20, de='cuerpo', suma=suma)
def palma_interior():
    """Una sola palma, despacio en la cara y de golpe en la cadera: pasa de largo la armadura."""
    a = GU(cadera=(-.010, -.230, -.090), giro=(2, -50, 0), torso=(2, -22, 0), cabeza=(0, 10, 0), parpadoD=.5, parpadoI=.5, respira=2.4, **MA(('a', (.060, 1.240, .640), (-.1, .8, .6), (-.7, -.2, .7), .1), ('a', (.360, 1.120, -.060), (.1, .7, .7), (0, -.3, 1), .1, ca(polo=(.8, -.1, -1.0)))))
    g = GU(cadera=(.010, -.290, .200), giro=(10, 26, 0), torso=(10, 26, 0), cabeza=(-2, -4, 0), pieD=PD(.080, .460), pieI=PI(-.120, -.320, 0, 22, -40), parpadoD=.2, parpadoI=.2, cenoD=12, cenoI=12, boca=10, viento=.8, respira=-1.2, **MA(('a', (.060, 1.150, .420), (0, 1, .1), (-1, 0, 0), .0, ca(polo=(1.0, -.8, .0))), ('a', (.000, 1.230, 1.020), (.12, .98, .10), (0, -.05, 1), .0, ca(polo=(1.0, -.6, -.2))))); h = con(g, boca=4, viento=.3)
    return golpe('Palma_interior', 1.05, [(.12, a), (.20, g), (.48, h), (.72, con(h, boca=0, viento=0))], .20, de='palma', fx=lambda t, W, pos: destello(W, pos, t, .18, 'I', 1.6, .3, .06))
def toque_vital():
    """Dos dedos en el punto justo del compañero y una reverencia chiquita."""
    a = GU(cadera=(0, -.110, -.020), giro=(0, -24, 0), torso=(0, -8, 0), cabeza=(2, 0, 4), sonrie=(.6, .6), cenoD=0, cenoI=0, **MA(REZA, ('a', (.260, 1.340, .400), (-.1, .8, .5), (-.6, -.2, .7), .4))); g = GU(cadera=(.010, -.150, .110), giro=(4, 14, 0), torso=(6, 18, 0), cabeza=(-2, 0, 6), pieD=PD(.070, .340), sonrie=(.9, .9), cenoD=0, cenoI=0, parpadoD=.4, parpadoI=.4, viento=.4, **MA(REZA, ('a', (.010, 1.330, .960), (-.05, .15, 1), (0, -1, .1), .45, ca(polo=(1.0, -.6, -.3), pu=.8)))); r = con(P0(), torso=(13, 0, 0), cabeza=(12, 0, 0), feliz=1.0, sonrie=(1, 1), **MA(('a', (.022, 1.190, .520), (0, 1, .10), (-1, 0, 0), .0), ('a', (.022, 1.190, .520), (0, 1, .10), (-1, 0, 0), .0)))
    return golpe('Toque_vital', 1.35, [(.11, a), (.20, g), (.46, g), (.74, r), (1.02, r)], .20, de='dedos', fx=lambda t, W, pos: destello(W, pos, t, .18, 'I', 1.5, .4, .14))
def explosion_de_chi():
    """Se cierra como un puño entero y a los 0,60 se abre (en el juego: 0,2 de PREPARA y 0,4 de retraso): brazos, piernas, bigotes y cola."""
    x_ = MA(('p', (-.060, 1.180, .520), (-.5, .8, .1), (.0, .0, -1), ca(polo=(1.0, -.4, .2))), ('p', (-.060, 1.130, .600), (-.5, .8, .1), (.0, .0, -1), ca(polo=(1.0, -.4, .2)))); a = GU(cadera=(0, -.360, .010), giro=(16, 0, 0), torso=(28, 0, 0), cabeza=(14, 0, 0), pieD=pie(.110, 0, .060, 0, 24), pieI=pie(-.110, 0, .020, 0, -24), parpadoD=1, parpadoI=1, respira=2.8, **x_)
    g = GU(raiz=(0, .260, 0), cadera=(0, .020, 0), giro=(-6, 0, 0), torso=(-14, 0, 0), cabeza=(-14, 0, 0), pieD=pie(.330, .200, -.040, 0, 30, 30, 0, 1), pieI=pie(-.330, .220, -.060, 0, -30, 30, 0, 1), **{**IRA, 'parpadoD': 0, 'parpadoI': 0}, boca=34, viento=1.8, tela=(.4, 90), eriza=.8, colaF=(1, 0, 0, 0), respira=-1.5, **MA(('a', (.760, 1.560, .200), (.75, .65, .1), (.3, -.2, .95), .0), ('a', (.760, 1.560, .200), (.75, .65, .1), (.3, -.2, .95), .0))); c = GU(cadera=(0, -.270, 0), giro=(10, 0, 0), torso=(12, 0, 0), cabeza=(-8, 0, 0), viento=.4, boca=5, pieD=PD(.130, .120, 0, 26), pieI=PI(-.130, -.080, 0, 0, -26), **MA(('a', (.560, .960, .320), (.5, .0, .85), (0, -1, 0), .05), ('a', (.560, .960, .320), (.5, .0, .85), (0, -1, 0), .05)))
    return golpe('Explosion_de_chi', 1.45, [(.18, a), (.53, con(a, cadera=(0, -.385, .01))), (.61, g), (.80, con(g, raiz=(0, .240, 0), boca=22)), (1.00, c), (1.16, con(c, viento=0, boca=0))], .60, de='cuerpo', suma=tiembla(.12, .56, 1.4), fx=lambda t, W, pos: polvo(t, .60, V(0, .05, 0), 8, 1.0, .46, base=0, abre=1.0))
def mil_palmas():
    """La definitiva: seis palmas para seis lados sin mover los pies, y al final las junta."""
    dirs = ((.02, 1.24, 1.00, (0, 0, 1)), (.02, 1.20, 1.00, (0, 0, 1)), (.36, 1.42, .860, (.35, .2, .9)), (.36, 1.42, .860, (.35, .2, .9)), (.02, 1.66, .820, (0, .45, .9)), (.02, 1.10, 1.02, (0, -.1, 1))); K = []
    for i, (t, (x, y, z, n)) in enumerate(zip(PAL, dirs)):
        s = 1 if i % 2 else -1; pa_ = ('a', (x, y, z), (.12, .97, -.10), n, .0, ca(polo=(1.0, -.6, -.2))); c = ('a', (.330, 1.100, .220), (.1, .7, .7), (0, -.2, 1), .1, ca(polo=(1.0, -.2, -.9))); g = GU(cadera=(0, -.240, .080), giro=(6, -4 - 8*s, 0), torso=(6, -s*24, 0), cabeza=(-2, 0, 0), pieD=PD(.120, .260, 0, 14), pieI=PI(-.130, -.240, 0, 0, -44), parpadoD=.42, parpadoI=.42, cenoD=8, cenoI=8, boca=5 + 4*(i % 2), viento=1.3, tela=(.4, 86), **(MA(pa_, c) if s > 0 else MA(c, pa_))); K += [(t, g), (t + .10, con(g, boca=2))]
    r = con(P0(), cadera=(0, -.110, 0), torso=(4, 0, 0), cabeza=(6, 0, 0), parpadoD=1, parpadoI=1, viento=.5, **MA(('a', (.022, 1.190, .520), (0, 1, .10), (-1, 0, 0), .0), ('a', (.022, 1.190, .520), (0, 1, .10), (-1, 0, 0), .0)))
    a = GU(cadera=(0, -.200, -.020), torso=(0, 0, 0), **MA(('a', (.060, 1.300, .520), (0, 1, .1), (-1, 0, 0), .0), ('a', (.330, 1.100, .220), (.1, .7, .7), (0, -.2, 1), .1, ca(polo=(1.0, -.2, -.9)))))
    return golpe('Mil_palmas', 2.30, [(.10, a)] + K + [(1.80, r), (2.04, r)], PAL, de='palmas', fx=lambda t, W, pos: junta({}, *[destello(W, pos, t, x - .02, 'D' if i % 2 else 'I', 1.3, .16, .04) for i, x in enumerate(PAL)]))

# ------------------------------------------------------------------------------ lo que le pasa
def _levanta():
    """Recoge las piernas y se para de un salto, sin las manos."""
    d = P._TUMBADO(); a = con(d, giro=(-104, 0, 0), cadera=(0, -.400, -.120), cabeza=(-30, 0, 0), torso=(26, 0, 0), pieD=pie(.110, 1.020, .060, 0, 10, -70, 0, 1), pieI=pie(-.110, 1.020, .060, 0, -10, -70, 0, 1), parpadoD=.2, parpadoI=.2, lengua=(0, 0), boca=2, sonrie=(.2, .2), manoD=palma('D', (.420, .200, -.600), (.2, -.2, -.9), (0, -1, 0), .1, polo=(1.0, .3, 0)), manoI=palma('I', (-.420, .200, -.600), (-.2, -.2, -.9), (0, -1, 0), .1, polo=(1.0, .3, 0)))
    s = con(P0(), raiz=(0, .230, .060), cadera=(0, -.030, .080), giro=(-34, 0, 0), torso=(-16, 0, 0), cabeza=(10, 0, 0), pieD=pie(.100, .060, .260, 0, 12, 10, 0, 1), pieI=pie(-.100, .060, .260, 0, -12, 10, 0, 1), viento=.6, manoD=palma('D', alc('D', V(.620, 1.300, -.200)), (.8, .3, -.4), (0, -.4, .9), .1), manoI=palma('I', alc('I', V(-.620, 1.300, -.200)), (-.8, .3, -.4), (0, -.4, .9), .1))
    c = GU(cadera=(0, -.300, .020), giro=(14, 0, 0), torso=(14, 0, 0), cabeza=(-6, 0, 0)); g = GU(); return claves([(0, d), (.26, a), (.36, a), (.52, s), (.66, c), (.84, g), (1.10, P0())])
PF = lambda: MA(('a', (.010, 1.200, .640), (-.55, .80, .15), (-.70, -.45, -.30), .10, ca(w='T', polo=(1.0, -.3, .0))), ('p', (.055, 1.190, .590), (-.85, .20, .45), (.1, .95, -.1), ca(w='T', polo=(1.0, -.3, .0))))             # el saludo: el puño en la palma
def _victoria():
    """Subió de nivel: salta con una patada al cielo, cae plantado y saluda con el puño en la palma."""
    a = con(P0(), cadera=(0, -.260, 0), giro=(12, 0, 0), torso=(18, 0, 0), sonrie=(1, 1), **MA(carga(.96, .0, .40), carga(.96, .0, .40)))
    g = con(P0(), raiz=(0, .420, 0), cadera=(0, .030, 0), giro=(-16, 0, 0), torso=(6, 0, 0), cabeza=(-6, 0, 0), boca=26, sonrie=(1, 1), parpadoD=0, parpadoI=0, pieD=pie(.050, .420, -.020, 0, 10, 60, 0, 1), pieI=pie(-.040, 1.200, .720, 0, -8, -40, 0, 1), viento=.9, colaF=(1, 0, 0, 0), **MA(('p', (.420, 1.740, .120), (.1, 1, .1), (-.9, 0, .2)), ('p', (.500, .980, -.100), (.3, -.3, .5), (0, 1, .2))))
    c = con(P0(), cadera=(0, -.250, 0), giro=(8, 0, 0), torso=(12, 0, 0), sonrie=(1, 1), **MA(('a', (.560, 1.000, .300), (.6, .1, .8), (0, -1, 0), .1), ('p', (.540, 1.020, .420), (0, .2, 1), (.2, 1, 0)))); s = con(P0(), torso=(-3, 0, 0), cabeza=(-4, 0, 0), sonrie=(1, 1), feliz=1.0, boca=6, **PF()); r = con(s, torso=(17, 0, 0), cabeza=(8, 0, 0), boca=0)
    return claves([(0, P0()), (.18, a), (.40, g), (.54, con(g, raiz=(0, .360, 0))), (.72, c), (.98, s), (1.16, s), (1.38, r), (1.60, r), (2.0, P0())], suma=giro_(.20, .66, 1, .06))
# ------------------------------------------------------------------------------ emociones propias y lo que hace solo
def _saludo():
    """El puño en la palma y una reverencia con los ojos cerrados; al volver, un guiño."""
    s = con(P0(), torso=(-3, 0, 0), cabeza=(-3, 0, 0), sonrie=(.8, .8), **PF()); r = con(s, giro=(8, 0, 0), torso=(20, 0, 0), cabeza=(12, 0, 0), feliz=1.0, orejaD=(10, 10, 0), orejaI=(10, 10, 0)); g = con(s, parpadoI=1, cabeza=(-3, 0, el(8, -8)), sonrie=(1, 1), boca=3)
    return claves([(0, P0()), (.30, s), (.46, s), (.76, r), (1.06, r), (1.30, g), (1.52, g), (1.90, P0())])
def _orgullo():
    """La grulla: una rodilla arriba, los brazos como alas y la túnica al viento, sin que se le mueva un bigote."""
    A = lambda y=1.560: ('a', (.780, y, .060), (.55, -.80, .10), (.75, .55, -.1), .30, ca(w='T', polo=(1.0, .7, -.3))); a = con(P0(), cadera=(.040, -.030, 0), giro=(-2, 0, 0), torso=(-5, 0, 0), cabeza=(-7, 0, 0), pieD=pie(.010, 0, .010, 0, 14), pieI=pie(-.060, .560, .260, 0, -8, 46, 0, 1), sonrie=(.7, .7), parpadoD=.4, parpadoI=.4, colaF=(.3, 0, 0, 0), **MA(A(), A())); b = con(a, cabeza=(-6, el(-20, 20), 0), sonrie=(1, 1), parpadoD=.25, parpadoI=.25)
    def suma(p, t): k = tramo(t, .40, 2.40, .35, .30); w = math.sin(TAU*t*.9); p['viento'][0] += 1.4*k*(1 + .3*w); mas(p, respira=1.6*k, manoD=mm(0, .030*k*w, 0), manoI=mm(0, .030*k*w, 0), cola=(0, 10*k*math.sin(TAU*t*.7), 12*k*math.sin(TAU*t*.7 + 1)))
    return claves([(0, P0()), (.22, con(P0(), cadera=(.02, -.12, 0), torso=(5, 0, 0))), (.50, a), (1.30, a), (1.55, b), (2.35, b), (2.60, con(P0(), cadera=(0, -.07, 0))), (2.90, P0())], suma=suma)
def _taichi():
    """Solo y sin apuro: empuja una pelota de aire de un lado al otro, la redondea y la guarda en la panza."""
    W_ = lambda s, **k: con(P0(), **{**dict(cadera=(.075*s, -.200, 0), giro=(2, 26*s, 0), torso=(2, 16*s, 0), cabeza=(2, -8*s, 0), pieD=pie(.170, 0, .020, 0, 30), pieI=pie(-.170, 0, .020, 0, -30), parpadoD=.55, parpadoI=.55, sonrie=(.6, .6), viento=.3), **k}); ar = ('a', (.120, 1.330, .620), (-.7, .1, .7), (0, -1, .1), .1, ca(w='T')); ab = ('a', (.120, .930, .600), (-.7, .1, .7), (0, 1, .1), .1, ca(w='T')); em = ('a', (.120, 1.250, .860), (.1, .95, .3), (0, -.1, 1), .05, ca(w='T')); at = ('a', (.420, 1.050, .200), (.2, -.2, .9), (0, -1, 0), .1, ca(w='T'))
    f = con(P0(), cadera=(0, -.090, 0), parpadoD=1, parpadoI=1, sonrie=(.8, .8), respira=2.0, pieD=pie(.170, 0, .020, 0, 30), pieI=pie(-.170, 0, .020, 0, -30), **MA(('a', (.100, 1.060, .560), (-.6, -.4, .5), (0, -.4, -1), .1, ca(w='T')), ('a', (.100, .980, .560), (-.6, -.4, .5), (0, -.4, -1), .1, ca(w='T')))); g = con(f, cadera=(0, -.05, 0), respira=0, **MA(('a', (.160, .880, .520), (-.4, -.6, .6), (0, -1, -.1), .1, ca(w='T')), ('a', (.160, .880, .520), (-.4, -.6, .6), (0, -1, -.1), .1, ca(w='T'))))
    return claves([(0, P0()), (.60, W_(1, **MA(ar, ab))), (1.10, W_(1, **MA(em, at))), (1.35, W_(.9, **MA(em, at))), (2.00, W_(-1, **MA(ab, ar))), (2.50, W_(-1, **MA(at, em))), (2.75, W_(-.9, **MA(at, em))), (3.40, f), (3.80, f), (4.10, g), (4.60, P0())])
def _practica():
    """Repasa una serie: directo, directo, patada alta, y se le escapa un estornudo de gato."""
    a = con(GU(), sonrie=(.4, .4)); p1 = GU(cadera=(.02, -.19, .08), giro=(9, 10, 0), torso=(10, 20, 0), boca=6, **MA(carga(1.12, .30, .27), punch(.02, 1.23, .98))); p2 = GU(cadera=(0, -.21, .12), giro=(10, -12, 0), torso=(12, -26, 0), boca=6, **MA(punch(.02, 1.20, 1.0), carga(1.09, .24, .28))); k = GU(cadera=(.030, .000, .020), giro=(-28, 0, 0), torso=(20, 0, 0), cabeza=(6, 0, 0), pieD=pie(.050, 0, .040, 12, 20), pieI=pie(-.030, 1.240, .700, 0, -8, -46, 0, 1), boca=12, viento=.4, **MA(('p', (.300, 1.220, .420), (-.2, .6, .7), (-.4, .6, 0)), ('p', (.520, .980, -.100), (.3, -.2, .5), (0, 1, .2)))); q = con(P0(), cabeza=(-14, 0, 0), torso=(-5, 0, 0), parpadoD=.7, parpadoI=.7, boca=14, nariz=-6, orejaD=(-6, 14, 0), orejaI=(-6, 14, 0)); s = con(P0(), cadera=(0, -.07, 0), cabeza=(20, 0, 0), torso=(13, 0, 0), parpadoD=1, parpadoI=1, boca=8, orejaD=(20, 0, 0), orejaI=(20, 0, 0), eriza=.5); z = con(P0(), cabeza=(2, el(18, -18), 5), sonrie=(-.1, .3), parpadoD=.1, parpadoI=.1, cejaD=.1, cejaI=.1, rubor=.7)
    return claves([(0, P0()), (.34, a), (.60, p1), (.78, p1), (.96, p2), (1.14, p2), (1.46, k), (1.62, k), (1.92, a), (2.24, P0()), (2.62, q), (2.76, s), (2.92, s), (3.16, z), (3.64, z), (4.0, P0())])
_SEN = GE.SEN
def SEN(**k):
    """Sentado en loto, las manos en las rodillas."""
    return LI(**{**dict(cadera=(0, -.560, -.060), giro=(0, 0, 0), torso=(2, 0, 0), cabeza=(0, 0, 0), pieD=pie(-.210, .555, .300, 0, -64, 0, 0, 1), pieI=pie(.210, .580, .400, 0, 64, 0, 0, 1), colaF=(0, 0, 1, 0), sonrie=(.5, .5), parpadoD=.40, parpadoI=.40, tela=(.2, 88), **MA(('a', (.430, .400, .330), (.30, -.10, .93), (0, 1, .1), .22, ca(polo=(1.0, .0, -.6))), ('a', (.430, .400, .330), (.30, -.10, .93), (0, 1, .1), .22, ca(polo=(1.0, .0, -.6))))), **k})
GE.SEN = SEN

HABILIDADES = (rafaga_de_punos, patada_voladora, codazo, cien_golpes, puno_del_dragon, torbellino, paso_del_viento, palmada_de_aire, remolino, tornado, meditacion, palma_interior, toque_vital, explosion_de_chi, mil_palmas)
CORTAS = tuple(f.__name__ for f in HABILIDADES)
def lista():
    GG, II = ('G', 'G'), ('I', 'I'); SALE.clear()
    for n in ('Ataque1', 'Ataque2', 'Ataque3'): SALE[n] = ((G1, G2), 'puno')
    L = [('Idle_loop', T_IDLE, p_idle, None, 30, '-'), ('Guardia_loop', T_GUA, p_guardia, None, 30, '-'), ('Libre_loop', T_IDLE, p_idle, None, 30, '-'), ('Guardia_libre_loop', T_GUA, p_guardia, None, 30, '-'), ('Caminar_loop', T_CAM, p_caminar, None, 30, '-'), ('Correr_loop', C.T_COR, p_correr, None, 30, '-'), ('Salto', C.T_SAL, C.p_salto(), None, 30, '-'), ('Aire_loop', C.T_AIR, C.p_aire, None, 30, '-'), ('Aterriza', C.T_ATE, C.p_aterriza(), C.fx_aterriza, 30, ('-', 'I')), ('Monta_loop', C.T_MON*2, C.p_monta, None, 30, '-'), ('Monta_corre_loop', .56, C.p_monta_corre, None, 30, '-'),
         ('Ataque1', TG, _ataque1(), fx_a12, 60, GG), ('Ataque2', TG, _ataque2(), fx_a12, 60, GG), ('Ataque3', TG, _ataque3(), fx_a3, 60, GG)] + [f() for f in HABILIDADES] + [
         ('Impacto', P.T_IMP, P._impacto(), None, 60, GG), ('Impacto_fuerte', P.T_IMF, P._impacto_fuerte(), None, 60, GG), ('Aturdido_loop', P.T_ATU, P.p_aturdido, P.fx_aturdido, 30, '-'), ('Cae', P.T_CAE, P._cae(), P.fx_cae, 60, ('G', '-')), ('Caido_loop', P.T_CAI, P.p_caido, P.fx_caido, 30, '-'), ('Levanta', P.T_LEV, _levanta(), None, 60, ('-', 'I')), ('Herido_loop', P.T_HER, P.p_herido, None, 30, '-'), ('Victoria', P.T_VIC, _victoria(), P.fx_victoria, 30, II)]
    propias = {'Saludo': (1.90, _saludo(), None), 'Orgullo': (GE.T_ORG, _orgullo(), None)}
    for q in GE.clips():
        n = q[0]
        if n in ('Malabar', 'Cascabel', 'Moneda'): continue
        if n in propias: T, f, fx = propias[n]; q = (n, T, f, fx, q[4], q[5])
        L.append(q)
    return L + [('Taichi', 4.60, _taichi(), None, 30, II), ('Practica', 4.0, _practica(), None, 30, II)]
def clips(e, R):
    def T_(f, T):
        def g(t): e.tic, e.largo = t, T; return f(t)
        g.sola = f; return g
    def corta(f, T, si):
        if f is None or not si: return f
        def g(t, W, pos): d = f(t, W, pos); k = 1 - suave((t - T + .20)/.15); return d if k >= 1 else {n: (x, G_, np.asarray(s, float)*k) for n, (x, G_, s) in d.items()}
        return g
    return [(n, T, T_(f, T), corta(fx, T, not n.endswith('_loop') and n not in C.SIGUE), fps, u) for n, T, f, fx, fps, u in lista()]
C.clips = clips
animar, preparar = C.animar, C.preparar
