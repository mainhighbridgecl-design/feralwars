"""Los ataques de Ocho: ocho cuerpo a cuerpo, ocho de fuego (con la ulti: un dragón) y la rabieta. Muay Thai de verdad: puños, codos, rodillas, canillas, clinch y su novena arma, la cola vendada. Lo que arde es lo que va a pegar.

GOLPES[clip]: los segundos de cada golpe (múltiplos de 1/30); los leen la animación, el rival, las marcas, la cámara y el sonido.
MARCAS[clip]: cómo avisa en el piso: (forma, datos, desde, hasta). Formas: circulo (centro, radio), franja (desde, hacia, largo, medio ancho), rayos (centro, giro, desde, hasta, medio ancho),
              aro (centro, de, a), abanico (centro, hacia, radio, medio ángulo) y oro (centro, radio): lo que no pega.
RIVAL[clip](t): lo que le pasa al jugador (posturas de caracol_rival.py). LISO[clip] = (desde, hasta): mientras tiene las rayas afuera del cuerpo.
El arma que va a pegar se le enciende antes: el jugador lo lee mirándolo a él, además de la marca roja. Los números están en tigre_tabla.py.
"""
from tigre_clips import *
from tigre_clips import _pisa, _galopa, _late
import caracol_rival as R
from muay_thai_lugar import planta
from caracol_rival import pose, GUARDIA as RG, QUIETO as RQ, SUSTO, GOLPE as RGO, VUELA, TIRADO, MAREADO, en_guardia, mareado, camina, vuelo, se_para, claves
CLIPS = []; RIVAL, GOLPES, MARCAS, LISO = {}, {}, {}, {}; Q30 = lambda *n: tuple(k/30 for k in n); O3 = np.zeros(3)
def ataque(n, d):
    def deco(f): f.previo = f.vuelve = 'Guardia_loop'; CLIPS.append((n, d, f)); return f
    return deco
def g_(t, z=1.6, x=0.0, **k): return pose(en_guardia(t), lugar=(x, 0, z), **k)
def recibe(t, t0, P, z, dz=.30, fuerza=1.0, vuelve=.5, x=0.0, dx=0.0):
    """Un golpe normal: se dobla hacia atrás, resbala y vuelve a la guardia."""
    k = pulso(t, t0, t0 + .05, t0 + .14, t0 + .14 + vuelve)*(t >= t0); q = (1 - (1 - lim((t - t0)/.30))**2.4)*(t >= t0); return pose(R.mezcla(P, RGO, min(1, k*fuerza)), lugar=(x + dx*q, 0, z + dz*q))
def fija(clave, t, h, p):
    """Un punto del cuerpo, que se queda donde estaba en el golpe."""
    if t <= h + .001 or clave not in MEM: MEM[clave] = np.asarray(p, float)
    return MEM[clave]
def pega(i, clave, t, h, p, s=.42, d=(0, .1, 1), n=6, v=.8, desde=0, gordo=.9, L=.5, tr=0):
    """El golpe completo: el agua que revienta, las gotas y los rayitos."""
    q = fija(clave, t, h, p); return une(revienta(i, t, h, q, s, .20, d), chorro(t, h, q, n, v, desde, d), chispa(t, h, q, L, .18, tr, 3, d, gordo))
G0 = con(GU, girar=(0, 0, 0), cab=(9, 0, 0)); GC = con(GU, piernas=pies(0, en='cuerpo'))          # de frente; y la guardia que se puede correr de lugar
CAE = con(G0, cad=(0, -.30, 0), pecho=(18, 0, 0), cab=(12, 0, 0), piernas=pies(0, d=(.16, .16), i=(-.16, -.14), td=2, ti=16, gd=20, gi=-20, en='cuerpo'), brazos=dict(D=codo((.70, -.62, .30), (-.06, -.30, .95), puno=1.0), I=codo((-.70, -.62, .30), (.06, -.30, .95), puno=1.0)))          # cae firme
RESP = con(G0, cad=(0, -.20, -.02), cadg=(10, 0, 0), panza=(6, 0, 0), pecho=(18, 0, 0), cab=(6, 0, 0), brazos=dict(D=codo((.62, -.74, .14), (-.10, -.60, .80), puno=1.0), I=codo((-.62, -.74, .14), (.10, -.60, .80), puno=1.0)), piernas=pies(0, d=(.14, .10), i=(-.14, -.06), td=0, ti=6, gd=20, gi=-20), **{**FIERO, 'boca': 5})          # el hueco: recupera el aire, sin bajar la vista
COLA_L = [(0, .82, -.66), (0, .90, -1.08), (0, .96, -1.50), (0, 1.00, -1.90), (0, 1.02, -2.26)]; COLAS = ('Cola0', 'Cola2', 'Cola4', 'Cola6', 'Cola8', 'Cola10')
def vuelta(p, yaw, mira_=0.0):
    """El cuerpo entero girado «yaw» grados (sirve para dar la vuelta completa); la cabeza busca al rival hasta donde le da el cuello."""
    r = ((mira_ - yaw + 180) % 360) - 180; return con(p, girar=(p['girar'][0], yaw, p['girar'][2]), cab=(p['cab'][0], lim(r, -74, 74), p['cab'][2]))
def gira_con_ella(t, p, a, b):
    """Entra y sale de la guardia de lado (26 grados) cuando la postura base está de frente."""
    q = 1 - sube(t, *a) + sube(t, *b); return con(p, girar=(p['girar'][0], p['girar'][1] - 26*q, p['girar'][2]), cab=(p['cab'][0], p['cab'][1] + 24*q, p['cab'][2]))

# ============================================================================== CUERPO A CUERPO
GOLPES['Volado'] = Q30(24, 32, 46)
VOL_D = lambda z=.40: espejada(VOLADO(z))
@ataque('Volado', 2.4)
def volado(t):
    """Uno, dos y volado: el tercero viene de arriba, con todo el cuerpo detrás."""
    a, b, c = GOLPES['Volado']; W1 = con(GU, raiz=(0, 0, -.05), girar=(0, -4, 0), cad=(.03, -.13, -.10), cadg=(-4, 0, 0), pecho=(-2, 28, 0), cab=(9, -18, 0), brazos=dict(D=codo((.66, -.56, -.36), (-.26, .56, .78), puno=1.0), I=puno(-1, (.34, 1.42, .50))), luz=LZ('PunoD', 'BrazoD', 'AntebrazoD')); V3 = lleva_a(VOL_D(.34), (0, 0, .24)); W3 = con(V3, girar=(0, 18, 0), cad=(.02, -.04, -.08), cadg=(-4, 0, 0), pecho=(-6, 28, 6), cab=(9, -34, 0), brazos=dict(D=codo((.72, .56, -.30), (-.42, .70, .40), puno=1.0, est=1.0), I=puno(-1, (.36, 1.48, .48)))); FI = con(GC, raiz=(0, 0, .56), cad=(0, -.20, .02), pecho=(16, 0, 0), cab=(10, 14, 0))
    p = sec(t, (0, GU), (.42, W1, 'd'), (a - .10, W1), (a, JAB(), 'a'), (a + .05, JAB()), (b - .10, con(GU, raiz=(0, 0, .20), girar=(0, -30, 0), piernas=pies(.24))), (b, CRUZ(), 'a'), (b + .07, CRUZ()), (c - .20, W3, 'd'), (c - .10, W3), (c, V3, 'a'), (c + .12, V3), (c + .36, FI, 'd'), (c + .46, FI), (2.4, GU), atraso=.35)
    return con(p, viento=aire(t, 1.2), fx=lambda e: une(recta(t, a, e, 'D', 0, .95), recta(t, b, e, 'I', 5, 1.1), estela('vo3', t, c, 'FxTajo', hu(e, 'BrazoD'), puno_(e, 'D'), (.3, 1, -.2), .10, .20), pega(0, 'v1', t, a, puno_(e, 'D'), .32, n=4), pega(1, 'v2', t, b, puno_(e, 'I'), .38, n=5, desde=4, tr=3), pega(2, 'v3', t, c, puno_(e, 'D'), .62, (0, -.35, 1), 9, 1.0, 0, 1.3, .8)))
def _r_vo(t):
    a, b, c = GOLPES['Volado']
    if t < b: return [recibe(t, a, en_guardia(t), 1.70, .10, .7, .3)]
    if t < c: P = recibe(t, b, en_guardia(t), 1.80, .10, .9, .3); k = pulso(t, b, b + .05, b + .12, b + .35); return [pose(P, cabeza=(P['cabeza'][0], P['cabeza'][1] + 50*k, 12*k))]
    P = vuelo(t, c, .42, .30, 1.90, 1.0, vueltas=0, desde=pose(RGO, cuerpo=(-10, 40, 20), cabeza=(20, 40, 20))); u = lim((t - c)/.42); return [pose(P, girar=(P['girar'][0], 0, 120*math.sin(math.pi*u)*.4))]
RIVAL['Volado'] = _r_vo; MARCAS['Volado'] = [('circulo', ((0, 0, 1.55), .95), .02, GOLPES['Volado'][0])]

GOLPES['Tres_canillas'] = Q30(44, 58, 76)
@ataque('Tres_canillas', 3.7)
def tres_canillas(t):
    """La canilla del Muay Thai, tres veces: al muslo, a las costillas y a la cabeza. Mide la distancia con la rodilla antes de empezar."""
    a, b, c = GOLPES['Tres_canillas']; MI = con(GU, girar=(0, -20, 0), cad=(-.06, .0, 0), cadg=(-4, 0, 3), pecho=(10, 4, 0), cab=(8, 18, 0), piernas=dict(I=pie(-.05, 0, -.02, talon=8, giro=-44), D=tijera((.20, .10, .97), (.02, -.98, .10), (.1, -.4, .9), 'cuerpo', punta=8)), luz=LZ('FiloD', 'CanillaD', 'RodillaD', 'MusloD')); K1 = PAT(0.0); K2 = lleva_a(con(espejada(PAT(.5)), raiz=(0, 0, .34)), (0, 0, .06)); K3 = con(PAT(1.0, -58, .46), raiz=(0, .10, .46), piernas=dict(I=pie(-.08, .06, .48, talon=46, giro=-130), D=PAT(1.0)['piernas']['D']))
    p = sec(t, (0, GU), (.38, MI, 'd'), (.72, MI), (a - .34, CARGA(), 's'), (a - .13, CARGA()), (a, K1, 'a'), (a + .06, K1), (b - .17, CARGA(.30, 'I'), 'd'), (b, K2, 'a'), (b + .06, K2), (c - .22, CARGA(.36), 'd'), (c - .11, CARGA(.40)), (c, K3, 'a'), (c + .10, K3), (c + .44, con(GC, raiz=(0, 0, .40), cad=(0, -.14, 0)), 'd'), (3.7, GU), atraso=.4)
    def fx(e):
        ar = lambda k, h, que, l, q=.18: estela(k, t, h, que, hu(e, 'Muslo' + l), cani(e, l, .85), (1 if l == 'D' else -1, -.2, -.3), .10, q)
        return une(ar('tc1', a, 'FxArco', 'D'), ar('tc2', b, 'FxGancho', 'I'), ar('tc3', c, 'FxTajo', 'D', .24), pega(0, 't1', t, a, cani(e, 'D', .7), .36, (-.7, .1, .6), 5), pega(1, 't2', t, b, cani(e, 'I', .7), .44, (.7, .1, .6), 6, .9, 5, tr=3), pega(2, 't3', t, c, cani(e, 'D', .75), .66, (-.6, .3, .8), 10, 1.1, 0, 1.4, .9))
    return con(p, viento=aire(t, 1.4), fx=fx)
def _r_tc(t):
    a, b, c = GOLPES['Tres_canillas']; z = 1.62
    if t < a: return [g_(t, z)]
    if t < b: k = pulso(t, a, a + .05, a + .30, a + .5); P = en_guardia(t); return [pose(P, lugar=(-.10*k, 0, z), pierna_i=(P['pierna_i'][0] + 40*k, 0, 26*k), rod_i=P['rod_i'] + 54*k, cuerpo=(P['cuerpo'][0] + 10*k, P['cuerpo'][1], -20*k), ojos=5 if k > .3 else 2, boca=5 if k > .3 else 2)]
    if t < c: k = pulso(t, b, b + .05, b + .26, b + .6); P = pose(en_guardia(t), pierna_i=(-10, 0, 8), rod_i=34); return [pose(P, lugar=(-.10 + .34*sube(t, b, b + .15), 0, z + .16*sube(t, b, b + .2)), cuerpo=(40*k, 0, 36*k), cabeza=(-10*k, 0, 20*k), brazo_d=(-70, 0, 30*k), brazo_i=(-70, 0, -30*k), ojos=5, boca=5 if k > .2 else 3)]
    P = vuelo(t, c, .72, .95, z + .16, 1.5, dx=-1.25, x0=.24, vueltas=0.0); u = lim((t - c)/.72); return [pose(P, girar=(P['girar'][0], 0, 340*(1 - (1 - u)**1.4) + 20*u))]
RIVAL['Tres_canillas'] = _r_tc; _AB = ((0, 0, .1), (0, 0, 1), 2.9, 58); MARCAS['Tres_canillas'] = [('abanico', _AB, .05, GOLPES['Tres_canillas'][0]), ('abanico', _AB, GOLPES['Tres_canillas'][0] + .13, GOLPES['Tres_canillas'][1]), ('abanico', _AB, GOLPES['Tres_canillas'][1] + .13, GOLPES['Tres_canillas'][2])]

GOLPES['Paso_del_tigre'] = Q30(41); ZPT = (1.00, 2.95)
@ataque('Paso_del_tigre', 3.1)
def paso_del_tigre(t):
    """Se agacha, da dos trancos en cuatro patas y sale volando con la rodilla."""
    h, = GOLPES['Paso_del_tigre']; Z0, Z1 = ZPT; AG = con(GU, girar=(0, 0, 0), cad=(0, -.36, -.30), cadg=(46, 0, 0), panza=(12, 0, 0), pecho=(10, 0, 0), cab=(6, 0, 0), brazos=dict(D=mano((.27, .15, .58), 'mundo', (.05, -.10, 1), (0, -1, -.1), (1, .1, -.6), .15), I=mano((-.27, .15, .58), 'mundo', (-.05, -.10, 1), (0, -1, -.1), (-1, .1, -.6), .15)), piernas=dict(D=pie(.05, 0, .10, talon=40, giro=8), I=pie(-.05, 0, -.42, talon=56, giro=-6)), **FIERO, cola=[(0, .92, -.86), (0, 1.02, -1.28), (.05, 1.30, -1.60), (.05, 1.66, -1.66), (0, 1.96, -1.50)], luz=LZ('RodillaI', 'MusloI', 'CanillaI')); AG2 = con(AG, cad=(0, -.28, -.44), cadg=(54, 0, 0))
    vu = con(VOLADOR, raiz=(0, 0, 0), girar=(-4, 0, 0), cadg=(-26, -6, 0), panza=(12, 0, 0), pecho=(16, 0, 0), cab=(6, 0, 0), brazos=dict(D=codo((.72, -.30, -.62), (.30, .60, .74), puno=1.0), I=codo((-.62, -.20, .76), (.20, .80, .56), puno=1.0)), piernas=dict(I=tijera((-.02, .20, .98), (.02, -.80, -.60), (.0, -.95, .10), 'cuerpo', punta=24, est=1.18), D=tijera((.12, -.90, -.42), (.06, -.40, -.92), (0, -.8, -.6), 'cuerpo', punta=20)), fx={}, viento=(0, 0, 0), luz=dict(todo=0.0, FiloI=0.0, RodillaI=1.0, MusloI=1.0, CanillaI=1.0)); ca = con(CAE, girar=(0, -10, 0), brazos=dict(D=mano((.42, .34, .62), 'cuerpo', (0, -.3, 1), (0, -1, -.3), (1, .2, -.4), .3), I=codo((-.80, -.30, -.40), (-.40, .30, .60), puno=1.0))); sa = con(GU, girar=(0, 0, 0), piernas=dict(D=tijera((.10, -.70, .70), (0, -.80, -.55), en='cuerpo', punta=16), I=tijera((-.10, -.90, .30), (0, -.75, -.60), en='cuerpo', punta=16)))
    z = float(ks(t, (0, 0), (.62, 0), (.76, -.06), (1.08, Z0, 'a'), (h, Z1 - .02, 'l'), (h + .22, Z1 + .30, 'd'), (2.05, Z1 + .30), (2.50, 1.4, 's'), (2.86, 0, 's'))); y = arco_y(t, 1.06, h + .22, .72) + arco_y(t, 2.10, 2.60, .55); u = (t - .76)/.36; g4 = con(cuatro(.42 + u), luz=LZ('RodillaI', 'MusloI', 'CanillaI'))
    p = sec(t, (0, GU), (.30, AG, 'd'), (.62, AG2), (.72, AG2), (.80, g4, 'a'), (1.04, g4), (1.16, vu, 'd'), (h + .06, vu), (h + .24, ca, 'a'), (1.80, ca), (2.04, GC), (2.12, con(ca, cad=(0, -.14, 0), brazos=GU['brazos'])), (2.24, sa), (2.46, sa), (2.66, con(GC, cad=(0, -.14, 0))), (2.86, GC), (3.1, GU), atraso=.3); p = con(p, raiz=(0, y, z), viento=(0, 0, -5.0*pulso(t, .76, .9, h, h + .3)) if t < 2 else aire(t))
    return con(p, fx=lambda e: une(corona_(1, t, .76, (0, 0, -.42), .55), corona_(0, t, 1.07, (0, 0, Z0 - .10), .70), pega(2, 'pt', t, h, hu(e, 'RodillaI', (0, 0, .20)), .66, (0, .3, 1), 10, 1.0, 0, 1.4, .9), estela('pt2', t, h, 'FxTajo', hu(e, 'Cadera', (0, .3, -.4)), hu(e, 'RodillaI', (0, 0, .14)), (0, -1, -.2), .12, .20), corona_(0, t, h + .22, (0, 0, Z1 + .3), .70), {} if not 1.08 < t < h + .08 else F.rayas([(V(x, y + dy, z - .34), (0, -.10, -1), L*lim((t - 1.06)/.16), g) for x, dy, L, g in ((-.44, 1.5, 1.3, .10), (.40, 1.2, 1.5, .12), (-.30, .6, 1.1, .08), (.26, .4, .9, .07))]), {} if not .78 < t < 1.06 else F.gotas([((.20*(-1)**i, .05 + .9*((t*3 + i*.31) % 1)*(1 - (t*3 + i*.31) % 1), z - .3 - .5*((t*3 + i*.31) % 1)), (0, .4, -1), .05*(1 - (t*3 + i*.31) % 1)) for i in range(8)])))
def _r_pt(t):
    h, = GOLPES['Paso_del_tigre']; z = 3.70
    if t < h: k = sube(t, .85, 1.05); return [pose(R.mezcla(en_guardia(t), SUSTO, k), lugar=(0, 0, z))]
    return [vuelo(t, h, .70, 1.10, z, 2.1, vueltas=1.0)]
RIVAL['Paso_del_tigre'] = _r_pt; MARCAS['Paso_del_tigre'] = [('franja', ((0, 0, .3), (0, 0, 1), 4.3, .75), .06, GOLPES['Paso_del_tigre'][0])]

GOLPES['Codo_en_picada'] = Q30(34, 53)
@ataque('Codo_en_picada', 3.4)
def codo_en_picada(t):
    """Te pisa el muslo como si fuera un escalón, sube y baja el codo desde arriba."""
    a, h = GOLPES['Codo_en_picada']; AG = con(GC, girar=(0, -14, 0), cad=(0, -.24, -.06), cadg=(8, 0, 0), pecho=(18, 6, 0), cab=(6, 12, 0), luz=LZ('CodoI', 'BrazoI', 'AntebrazoI')); C0 = con(CODO, raiz=(0, 0, 0), fx={}, viento=(0, 0, 0), luz=dict(todo=0.0, CodoI=1.0, BrazoI=1.0, AntebrazoI=1.0))
    PI = con(C0, girar=(6, 10, 0), cadg=(-6, 0, 0), panza=(4, 0, 0), pecho=(-2, -16, 0), cab=(12, -6, 0), cabp=(0, 0, .02), hombros=((0, 0, 0), (0, .06, 0)), piernas=dict(D=tijera((.06, .06, .99), (.02, -.92, .16), (0, -.30, .95), 'cuerpo', punta=0), I=tijera((-.10, -.92, -.36), (-.04, -.62, -.76), (0, -.80, -.55), 'cuerpo', punta=26)), brazos=dict(I=codo((-.62, .52, -.36), (.30, .46, .80), puno=1.0), D=puno(1, (.44, 1.50, .46)))); UP = con(C0, girar=(-4, 20, 0), cadg=(-8, 0, 0), panza=(-6, 0, 0), pecho=(-14, 6, 6), cab=(18, -20, 0), cabp=(0, 0, .03), hombros=((0, 0, 0), (0, .10, .02)), piernas=dict(D=tijera((.14, -.40, .90), (.04, -.80, -.55), (0, -.8, .5), 'cuerpo', punta=16), I=tijera((-.14, -.70, -.66), (-.04, -.20, -.97), (0, -.6, -.7), 'cuerpo', punta=22)), brazos=dict(I=codo((-.26, .92, .28), (.34, .10, -.92), (.3, .2, -.9), puno=1.0, est=1.10), D=puno(1, (.46, 1.52, .44)))); DN = con(C0, girar=(20, 48, -2), piernas=dict(D=tijera((.20, .02, .96), (.04, -.88, -.44), (.02, -.80, .59), 'cuerpo', punta=16), I=C0['piernas']['I'])); FI = con(CAE, girar=(0, 8, 0), cad=(0, -.36, 0), pecho=(24, 0, 0), cab=(12, -8, 0))
    z = float(ks(t, (0, 0), (.62, -.06), (a, .66, 's'), (a + .26, .92, 'd'), (h, .98), (h + .22, .92), (2.30, .92), (2.72, .30), (3.1, 0))); y = float(ks(t, (0, 0), (.74, 0), (a, .26, 'l'), (h - .17, 1.12, 'd'), (h, .36, 'a'), (h + .13, 0, 'l'), (4, 0))) + arco_y(t, 2.32, 2.74, .22)
    p = sec(t, (0, GU), (.46, AG, 'd'), (.72, AG), (a, PI, 'a'), (a + .05, PI), (a + .26, UP, 'd'), (h - .08, UP), (h, DN, 'a'), (h + .07, DN), (h + .20, FI, 'a'), (h + .56, FI), (2.34, GC), (2.72, GC), (3.1, GC), (3.4, GU), atraso=.3); p = con(p, raiz=(0, y, z))
    return con(p, viento=np.asarray(aire(t, 1.2)) + np.array([0, -4*pulso(t, a, a + .1, a + .3, a + .4) + 6*pulso(t, h - .1, h, h + .1, h + .3), 0]), fx=lambda e: une(corona_(1, t, .78, (0, 0, .1), .5), chorro(t, a, (.05, .46, 1.50), 5, .6, 0), estela('cp', t, h, 'FxTajo', hu(e, 'BrazoI'), hu(e, 'CodoI', (0, -.05, .06)), (0, 1, -.1), .10, .22), pega(2, 'cp1', t, h, hu(e, 'CodoI', (0, -.06, .08)), .74, (0, -.2, 1), 10, 1.1, 0, 1.5, .9), rayos_(t, h, [(fija('cp1', t, h, hu(e, 'CodoI')) + V(.4, 5.5, -.4), fija('cp1', t, h, hu(e, 'CodoI')), 1.5)], .26, 6), corona_(0, t, h + .13, (0, 0, 1.0), .9)))
def _r_cp(t):
    a, h = GOLPES['Codo_en_picada']; z = 1.80; PI = pose(RG, cuerpo=(26, 0, 0), cabeza=(-28, 0, 0), brazo_d=(-40, 0, 24), brazo_i=(-40, 0, -24), pierna_i=(-62, 0, -5), rod_i=74, pierna_d=(14, 0, 5), rod_d=30, ojos=1, boca=5)
    if t < a: return [g_(t, z)]
    if t < h: k = sube(t, a, a + .07); return [pose(R.mezcla(en_guardia(t), PI, k), lugar=(0, 0, z + .06*k))]
    P = vuelo(t, h, .24, .06, z + .06, .42, vueltas=0, desde=pose(PI, cuerpo=(50, 0, 0), cabeza=(40, 0, 0))); return [P]
RIVAL['Codo_en_picada'] = _r_cp; MARCAS['Codo_en_picada'] = [('circulo', ((0, 0, 1.70), 1.05), .06, GOLPES['Codo_en_picada'][0]), ('circulo', ((0, 0, 1.85), 1.25), GOLPES['Codo_en_picada'][0] + .10, GOLPES['Codo_en_picada'][1])]

GOLPES['La_novena'] = Q30(40, 53)
@ataque('La_novena', 3.0)
def la_novena(t):
    """Su novena arma: gira dos veces con la cola vendada. La primera te barre los pies; la segunda, el pecho."""
    a, h = GOLPES['La_novena']; yaw = float(ks(t, (0, -26), (.44, 40, 's'), (a - .22, 52), (a, -180, 'a'), (h, -540, 'l'), (h + .30, -704, 'd'), (h + .60, -746, 's'))); PV = dict(D=pie(.05, 0, .10, talon=34, en='cuerpo'), I=pie(-.05, 0, -.14, talon=30, en='cuerpo')); BA_ = [(0, .60, -.70), (0, .44, -1.14), (0, .34, -1.58), (0, .30, -1.98), (0, .30, -2.34)]; AL_ = [(0, .92, -.70), (0, 1.02, -1.14), (0, 1.12, -1.58), (0, 1.20, -1.98), (0, 1.26, -2.34)]
    CA = con(G0, cad=(0, -.20, .04), cadg=(8, 0, 0), pecho=(12, 26, 0), cab=(8, 0, 0), piernas=pies(0, d=(.12, .18), i=(-.12, -.16), en='cuerpo'), cola=[(.10, .74, -.52), (.56, .60, -.70), (1.06, .66, -.52), (1.36, .84, -.10), (1.40, 1.00, .34)], luz=LZ(*COLAS)); V1 = con(CA, cad=(0, -.26, 0), cadg=(4, 0, 0), pecho=(10, -10, 0), piernas=PV, cola=BA_, brazos=dict(D=codo((.80, -.44, .30), (-.10, .10, .98), puno=1.0), I=codo((-.80, -.44, .30), (.10, .10, .98), puno=1.0)), **GOLPEA); V2 = con(V1, cad=(0, -.02, 0), pecho=(4, -10, 0), cola=AL_); FI = con(GC, girar=(0, 0, 0), cab=(9, 0, 0), cad=(0, -.18, 0), pecho=(12, 0, 0), cola=[(-.10, .72, -.46), (-.44, .50, -.80), (-.90, .56, -.92), (-1.20, .90, -.80), (-1.24, 1.32, -.60)]); G1 = con(GC, girar=(0, 0, 0), cab=(9, 0, 0))
    p = sec(t, (0, G1), (.44, CA, 'd'), (a - .22, CA), (a - .04, V1, 'd'), (a + .10, V1), (h - .08, V2), (h + .16, V2), (h + .46, FI, 'd'), (h + .72, FI), (3.0, G1), atraso=.25); y = arco_y(t, a + .10, h + .26, .22); q = yaw if t < h + .55 else -26.0; p = vuelta(con(p, raiz=(0, y, 0)), q)
    def fx(e):
        P_ = cola_(e); o = {}
        for k, (t0, t1, y0, R1) in enumerate(((a - .16, a + .34, .34, 2.10), (h - .20, h + .42, 1.16, 2.30))):
            if t0 <= t < t1 and not (k == 0 and t >= h - .20): u = lim((t - t0)/.26); w = 1 - sube(t, t1 - .22, t1); o['FxEnso'] = dict(p=(0, y0, 0), g=giro(y=yaw + 180 + 40) @ giro(x=90), s=np.array([1, 1, .80])*max(.002, R1*(1 + .10*u)*min(1, u*1.4)*w))
        return une(o, pega(0, 'n1', t, a, (0, .34, 1.75), .46, (.8, .2, .5), 6, .9, 0, tr=0), pega(1, 'n2', t, h, (0, 1.20, 1.85), .70, (.7, .3, .8), 10, 1.1, 0, 1.5, .9, 3), corona_(0, t, a, (0, 0, 1.75), .6), {} if not a - .16 < t < h + .30 else rayos_(t, a - .16 + .10*int((t - a + .16)/.10), [(P_, P_ + V(*(np.random.default_rng(int(t*30)).normal(0, .32, 3)))) for _ in range(2)], .10, 6, .9))
    return con(p, viento=aire(t, 1.3), fx=fx)
def _r_ln(t):
    a, h = GOLPES['La_novena']; z = 1.95
    if t < a: return [g_(t, z)]
    if t < h: u = lim((t - a)/.20); P = pose(VUELA, lugar=(.10*u, .34*math.sin(math.pi*min(1, u*.75)), z), girar=(0, 0, -70*u), pierna_d=(-40, 0, 20), pierna_i=(-30, 0, 10), brazo_d=(-100, 0, 60), brazo_i=(-100, 0, -60), ojos=1, boca=5, piso=False); return [P]
    P = vuelo(t, h, .62, .80, z, 1.9, dx=.9, x0=.10, vueltas=0); u = lim((t - h)/.62); return [pose(P, girar=(P['girar'][0], 0, -70 - 290*(1 - (1 - u)**1.5)))]
RIVAL['La_novena'] = _r_ln; MARCAS['La_novena'] = [('circulo', ((0, 0, 0), 2.4), .02, GOLPES['La_novena'][0]), ('circulo', ((0, 0, 0), 2.6), GOLPES['La_novena'][0] + .10, GOLPES['La_novena'][1])]

GOLPES['Clinch'] = Q30(30, 48, 64, 94)          # agarra, dos rodillas, derribo
def _cl(z=.36, y=1.24, zz=.98, **k): return con(GU, **{**dict(raiz=(0, 0, z), girar=(0, 0, 0), cad=(0, -.05, .02), cadg=(4, 0, 0), pecho=(8, 0, 0), cab=(16, 0, 0), brazos=dict(D=mano((.17, y, zz), 'mundo', (-.60, -.10, .78), (-.8, -.30, -.6), (1, -.3, 0), .45, pulgar=.2), I=mano((-.17, y, zz), 'mundo', (.60, -.10, .78), (.8, -.30, -.6), (-1, -.3, 0), .45, pulgar=.2)), piernas=pies(z, d=(.0, .06), i=(-.02, -.26), gd=6, gi=-20)), **k})
def _rod(l, z=.36):
    P = _cl(z, 1.10, .90, cad=(0, .04, .10), cadg=(-20, 0, 0), panza=(10, 0, 0), pecho=(16, 0, 0), cab=(18, 0, 0), **GOLPEA); s = 1 if l == 'D' else -1; o = 'I' if l == 'D' else 'D'; return con(P, piernas={l: tijera((s*.0, .40, .92), (s*.02, -.90, -.42), (0, -.95, .10), 'cuerpo', punta=24, est=1.08), o: pie(-s*.06, 0, z + .02, talon=34, giro=-s*20)}, luz={'Rodilla' + l: 1.0, 'Muslo' + l: 1.0})
@ataque('Clinch', 4.2)
def clinch(t):
    """La especialidad del Muay Thai: te toma la nuca, dos rodillas, y te cruza la cadera para tirarte al agua."""
    a, k1, k2, s_ = GOLPES['Clinch']; AB = con(GU, raiz=(0, 0, .06), girar=(0, 0, 0), cad=(0, -.12, 0), pecho=(8, 0, 0), cab=(9, 0, 0), brazos=dict(D=codo((.84, -.06, .54), (.02, .30, .95), n=(-1, -.2, .1), puno=.10), I=codo((-.84, -.06, .54), (-.02, .30, .95), n=(1, -.2, .1), puno=.10)), luz=LZ('AntebrazoD', 'AntebrazoI', 'PunoD', 'PunoI')); C1 = _cl(cad=(0, -.10, -.04)); GI = con(_cl(.30, 1.20, .94), girar=(0, -58, 0), cad=(-.04, -.20, 0), pecho=(18, -10, -8), cab=(14, 40, 0), piernas=dict(D=pie(.20, 0, .66, talon=10, giro=-50), I=pie(-.10, 0, .16, talon=20, giro=-70)), brazos=dict(D=mano((.10, 1.06, .92), 'mundo', (-.6, -.2, .7), (-.7, -.3, -.6), (1, -.3, 0), .7), I=mano((-.18, .96, .84), 'mundo', (.3, -.6, .7), (.8, -.2, -.5), (-1, -.3, 0), .7)), luz=dict(todo=0.0)); TI = con(GI, girar=(0, 52, 0), cad=(.04, -.30, .06), cadg=(16, 0, 0), panza=(10, 0, 0), pecho=(26, 24, 8), cab=(18, -46, 0), piernas=dict(D=pie(.20, 0, .66, talon=26, giro=20), I=pie(-.10, 0, .16, talon=40, giro=30)), brazos=dict(D=mano((.62, .66, 1.00), 'mundo', (.5, -.6, .6), (.3, -.5, -.8), (.6, .5, -.5), .4), I=mano((.26, .60, 1.12), 'mundo', (.6, -.5, .6), (.3, -.5, -.8), (-.8, .3, .1), .4)), **GOLPEA, luz=dict(todo=1.0)); FI = con(TI, girar=(0, 30, 0), cad=(0, -.24, 0), cab=(20, -12, 0), pecho=(22, 6, 0), luz=dict(todo=0.0), brazos=dict(D=codo((.62, -.66, .30), (-.06, -.40, .90), puno=1.0), I=codo((-.62, -.66, .30), (.06, -.40, .90), puno=1.0)), **SERIO)
    p = sec(t, (0, GU), (.46, AB, 'd'), (a - .12, AB), (a, _cl(.30, 1.36, 1.30), 'a'), (a + .16, _cl(), 'd'), (k1 - .15, C1), (k1, _rod('D'), 'a'), (k1 + .07, _rod('D')), (k2 - .15, C1), (k2, _rod('I'), 'a'), (k2 + .09, _rod('I')), (s_ - .52, _cl(.32, 1.24, .96)), (s_ - .24, GI, 'd'), (s_ - .16, GI), (s_, TI, 'a'), (s_ + .22, TI), (s_ + .60, FI, 'd'), (s_ + .80, FI), (4.2, GU), atraso=.3)
    return con(p, viento=aire(t, 1.6), fx=lambda e: une(chorro(t, a, (0, 1.35, 1.45), 5, .4, 0), pega(0, 'c1', t, k1, hu(e, 'RodillaD', (0, .02, .16)), .44, (0, .6, 1), 7, .8, 0), pega(1, 'c2', t, k2, hu(e, 'RodillaI', (0, .02, .16)), .56, (0, .6, 1), 8, .9, 0, 1.2, .7, 3), corona_(0, t, s_ + .20, (.95, 0, 1.35), 1.15, .5), corona_(1, t, s_ + .25, (.95, 0, 1.35), 1.7, .5), trueno(t, s_ + .20, (.95, .05, 1.35), .30, 0, 1.7, 6.0), chorro(t, s_ + .20, (.95, .1, 1.35), 12, 1.2, 0, (0, 1, .1), r=.06)))
def _r_cl(t):
    a, k1, k2, s_ = GOLPES['Clinch']; A = pose(SUSTO, cuerpo=(50, 0, 0), cabeza=(26, 0, 0), brazo_d=(-30, 0, 14), brazo_i=(-30, 0, -14), codo_d=(-40, 0, 0), codo_i=(-40, 0, 0), pierna_d=(20, 0, 4), pierna_i=(6, 0, -4), rod_d=14, rod_i=20, ojos=5, boca=5)
    if t < a: return [g_(t, 1.72)]
    if t < s_ - .20: k = sube(t, a, a + .16); q = max(campana(t, x + .05, .15) for x in (k1, k2)); P = R.mezcla(en_guardia(t), A, k); return [pose(P, lugar=(0, .20*q, 1.72 - .28*k + .05*q), cuerpo=(P['cuerpo'][0] + 16*q, 0, 0), pierna_d=(P['pierna_d'][0] - 40*q, 0, 4), pierna_i=(P['pierna_i'][0] - 34*q, 0, -4), piso=q < .02)]
    u = lim((t - s_ + .20)/.40); q = u*u*(3 - 2*u)          # pasa por encima de la cadera, de cabeza, y cae de espaldas
    if u < 1: return [pose(R.mezcla(A, VUELA, sube(u, 0, .4)), lugar=(1.05*q, 1.05*math.sin(math.pi*u)**.8, 1.44 - .10*math.sin(math.pi*u)), girar=(0, 0, 0), mira=180 + 40*q, eje=(0, .55, 0), cuerpo=(50*(1 - q), 0, 0), piso=False) | dict(girar=(275*q, 0, 30*math.sin(math.pi*u)))]
    P = vuelo(t, s_ + .20, .16, .10, 1.44, .12, vueltas=0, desde=TIRADO); return [pose(P, lugar=(1.05, P['lugar'][1], 1.50), mira=220)]
RIVAL['Clinch'] = _r_cl; MARCAS['Clinch'] = [('franja', ((0, 0, .15), (0, 0, 1), 1.95, .5), .05, GOLPES['Clinch'][0])]

GOLPES['Codos_que_suben'] = Q30(35, 44)
def CU(l='I', z=0.0):
    """El codo que sube: el brazo doblado, el puño junto a la oreja y la punta del codo hacia el cielo."""
    P = con(G0, raiz=(0, 0, z), girar=(-4, 34, 0), cad=(0, 0, .02), cadg=(-6, 0, 0), panza=(-4, 6, 0), pecho=(-14, 18, 8), cab=(2, -44, 0), hombros=((0, 0, 0), (0, .10, .02)), brazos=dict(I=codo((-.06, .80, .60), (.10, .04, -1.0), (.1, .2, -1), puno=1.0, est=1.12), D=puno(1, (.44, 1.44, .44))), piernas=dict(D=tijera((.14, -.30, .95), (.02, -.94, -.20), (0, -.6, .8), 'cuerpo', punta=14), I=tijera((-.10, -.98, -.14), (-.02, -.96, -.28), (0, -.95, .2), 'cuerpo', punta=22)), **GOLPEA, luz=LZ('CodoI', 'BrazoI', 'AntebrazoI')); return P if l == 'I' else espejada(P)
@ataque('Codos_que_suben', 3.2)
def codos_que_suben(t):
    """Se hunde y sube con los dos codos, uno detrás del otro, y el agua del piso sube con él. Cae firme."""
    a, h = GOLPES['Codos_que_suben']; AG = con(G0, cad=(0, -.44, 0), cadg=(20, 0, 0), panza=(8, 0, 0), pecho=(20, -26, 8), cab=(2, 22, 0), brazos=dict(I=codo((-.50, -.80, .20), (.10, -.10, .98), puno=1.0), D=codo((.56, -.76, .10), (-.10, -.10, .98), puno=1.0)), piernas=pies(0, d=(.16, .16), i=(-.16, -.18), td=16, ti=40, en='cuerpo'), luz=LZ('CodoI', 'BrazoI', 'AntebrazoI', 'CodoD', 'BrazoD', 'AntebrazoD')); G1 = con(GC, girar=(0, 0, 0), cab=(9, 0, 0)); U1 = CU('I'); U2 = con(CU('D'), cad=(0, 0, 0)); ap, ba = h + .34, h + .80
    y = 0.0 if t < a - .05 or t >= ba else float(ks(t, (a - .05, 0), (a, .16, 'd'), (h - .06, .22), (h, .46, 'a'), (ap, 1.42, 'd'), (ba, 0, 'a'))); yaw = float(ks(t, (a, 0), (h - .04, 0), (h, 0), (ap, 250, 'd'), (ba, 360, 's')))
    p = sec(t, (0, G1), (.46, AG, 'd'), (a - .14, con(AG, cad=(0, -.50, 0))), (a, U1, 'a'), (a + .08, U1), (h, U2, 'a'), (ap, U2), (ba - .14, con(U2, brazos=GC['brazos'], pecho=(6, 0, 0), cab=(12, 0, 0))), (ba, CAE, 'a'), (ba + .30, CAE), (ba + .62, G1), (3.2, G1), atraso=.3); g = p['girar']; p = con(p, raiz=(0, y, 0), girar=(g[0], g[1] + (yaw if h < t < ba else 0), g[2])); p = gira_con_ella(t, p, (0, .30), (2.75, 3.2))
    def fx(e):
        o = {}; k = float(ks(t, (.60, .0), (a - .06, .26, 's'), (h, .55, 'a'), (ap, 1.0, 'd'), (ba, .90), (ba + .30, 0.0, 'a')))
        if .60 < t < ba + .30: gi = -700*(t - .6) if t < h else -700*(h - .6) - 1300*(t - h); o['FxRemolino'] = dict(p=(0, .01, 0), g=(0, gi % 360, 0), s=(max(.004, .34 + 1.06*k), max(.004, 3.10*k), max(.004, .34 + 1.06*k)))
        if .55 < t < h + .3: w = max(.004, 1.0*sube(t, .55, 1.0)*(1 - sube(t, h, h + .3))); o['FxCharco'] = dict(p=(0, .012, 0), g=(0, 40, 0), s=(w, 1, w))
        return une(o, estela('cs1', t, a, 'FxGancho', hu(e, 'Pecho', (0, -.1, .1)), hu(e, 'CodoI'), (0, -1, .3), .09, .16), pega(0, 'q1', t, a, hu(e, 'CodoI', (0, .0, .10)), .44, (0, .7, 1), 6, .8, 0), estela('cs2', t, h, 'FxGancho', hu(e, 'Pecho', (0, -.1, .1)), hu(e, 'CodoD'), (0, -1, .3), .09, .20), pega(1, 'q2', t, h, hu(e, 'CodoD', (0, .0, .10)), .62, (0, 1, .7), 6, 1.1, 6, 1.4, .8, 3), rayos_(t, h, [(V(0, .02, .1), V(.05, 3.4, .1), 1.5), (V(.2, .02, .3), V(-.3, 2.9, -.2), 1.0)], .34, 6), corona_(0, t, h - .02, (0, 0, 0), 1.2, .5), corona_(1, t, ba, (0, 0, 0), .95))
    return con(p, viento=np.asarray(aire(t, 1.3)) - np.array([0, 5*pulso(t, h, h + .1, ap, ba), 0]), fx=fx)
def _r_cs(t):
    a, h = GOLPES['Codos_que_suben']; z = 1.50
    if t < a: return [g_(t, z)]
    if t < h: P = recibe(t, a, en_guardia(t), z, .04, 1.0, .5); return [pose(P, cabeza=(-46*sube(t, a, a + .06), 0, 0), lugar=(0, .10*sube(t, a, a + .1), P['lugar'][2]), piso=False)]
    u = lim((t - h)/1.0); an = 5.6*u; r = z*(1 - .45*math.sin(math.pi*u)); y = 2.15*4*u*(1 - u)*.94 + .10*(1 - u); x0, z0 = -r*math.sin(an)*(1 - u**3), z*(u**2) + r*math.cos(an)*(1 - u**2) + .60*u**3          # sube dando vueltas en la columna de agua
    if u < 1: return [pose(VUELA, lugar=(x0, y, z0), girar=(-330*u, 200*u, 0), cuerpo=(-10, 0, 10), piso=False)]
    return [vuelo(t, h, 1.0, 0, 2.10, 0.0, vueltas=0)]
RIVAL['Codos_que_suben'] = _r_cs; MARCAS['Codos_que_suben'] = [('circulo', ((0, 0, .6), 2.0), .05, GOLPES['Codos_que_suben'][0])]

GOLPES['Puno_meteoro'] = Q30(57); ZCR = 3.2; T_RAYO_CR = 1.10
@ataque('Puno_meteoro', 3.5)
def caida_del_rayo(t):
    """Salta hasta donde está la tormenta, el rayo le cae en el codo y baja con él."""
    h, = GOLPES['Puno_meteoro']; tr = T_RAYO_CR; AG = con(GC, girar=(0, 0, 0), cad=(0, -.44, -.04), cadg=(26, 0, 0), panza=(8, 0, 0), pecho=(18, 0, 0), cab=(-16, 0, 0), brazos=dict(D=codo((.52, -.70, -.50), (.10, -.80, -.40), puno=1.0), I=codo((-.52, -.70, -.50), (-.10, -.80, -.40), puno=1.0)), luz=LZ('CodoD', 'BrazoD', 'AntebrazoD')); SB = con(G0, raiz=(0, 0, 0), girar=(-6, 0, 0), cadg=(-6, 0, 0), pecho=(-14, -10, 6), cab=(6, 0, 0), brazos=dict(D=codo((.24, .95, .16), (-.04, .99, .04), puno=1.0, est=1.08), I=codo((-.72, -.60, .10), (-.10, -.50, .84), puno=1.0)), piernas=dict(D=tijera((.12, -.60, .78), (.0, -.86, -.50), (0, -.8, .5), 'cuerpo', punta=18), I=tijera((-.12, -.97, -.10), (-.02, -.86, -.50), (0, -.95, .1), 'cuerpo', punta=24)), luz=LZ('CodoD', 'BrazoD', 'AntebrazoD')); CG = con(SB, girar=(10, 24, 0), pecho=(-10, 22, 4), cab=(26, -20, 0), brazos=dict(D=codo((.36, .88, -.26), (-.30, .10, .94), puno=1.0), I=codo((-.60, -.10, .78), (.10, .60, .78), puno=1.0)), luz=dict(todo=1.0)); BA_ = con(CG, girar=(30, -10, 0), pecho=(20, -22, 0), cab=(-6, 18, 0), brazos=dict(D=codo((.12, -.20, .97), (-.30, .72, -.62), puno=1.0, est=1.14), I=codo((-.80, -.20, -.30), (-.40, .30, .70), puno=1.0)), **GOLPEA)
    PO = con(G0, girar=(0, -16, 0), cad=(0, -.53, .06), cadg=(26, 0, 0), panza=(16, 0, 0), pecho=(26, -10, 0), cab=(-4, 14, 0), piernas=dict(D=tijera((.28, -.30, .90), (.10, -.94, -.28), (.1, -.2, .97), 'cuerpo'), I=tijera((-.16, -.86, .10), (-.04, -.22, -.97), (-.02, -.94, -.10), 'cuerpo', punta=-20)), brazos=dict(D=codo((.10, -.80, .60), (-.10, .90, .40), puno=1.0, est=1.08), I=codo((-.80, -.30, -.30), (-.50, -.40, .60), puno=1.0)), **GOLPEA, luz=dict(todo=1.0))
    z = float(ks(t, (0, 0), (.66, 0), (tr, 1.7, 'd'), (h - .22, 2.2), (h, ZCR - .55, 'a'), (2.62, ZCR - .55), (3.06, .9), (3.36, 0, 's'))); y = float(ks(t, (0, 0), (.66, 0), (tr, 3.05, 'd'), (h - .26, 3.10), (h, 0, 'a'), (9, 0))) + arco_y(t, 2.64, 3.08, .60)
    p = sec(t, (0, GU), (.44, AG, 'd'), (.62, con(AG, cad=(0, -.50, -.04))), (.74, SB, 'a'), (tr, SB), (tr + .22, CG, 'd'), (h - .22, CG), (h - .06, BA_, 'a'), (h, PO, 'a'), (h + .50, PO), (2.62, con(GC, cad=(0, -.20, 0))), (2.76, SB | dict(brazos=GC['brazos'], pecho=(6, 0, 0))), (3.02, con(GC, cad=(0, -.16, 0))), (3.36, GC), (3.5, GU), atraso=.25); p = con(p, raiz=(0, y, z))
    if tr <= t < h + .55: p = con(p, luz=dict(todo=1.0))
    return con(p, viento=np.asarray(aire(t, 1.2)) + np.array([0, -7*pulso(t, .66, .75, tr - .1, tr) + 9*pulso(t, h - .24, h - .1, h, h + .2), 0]), fx=lambda e: une(corona_(1, t, .67, (0, 0, 0), .95), chorro(t, .67, (0, .1, 0), 10, .9, 0, (0, 1, 0)), rayos_(t, tr, [(puno_(e, 'D') + V(.5, 5.5, -.6), puno_(e, 'D'), 1.8), (puno_(e, 'D'), hu(e, 'CodoD'), .8), (hu(e, 'CodoD'), hu(e, 'Pecho'), .8)], .34, 0), {} if not h - .24 < t < h + .02 else F.rayas([(hu(e, 'Pecho', (x, dy, -.2)), (0, 1, -.35), 1.9*lim((t - h + .24)/.14), .12) for x, dy in ((-.30, .1), (.30, .0), (0, .4), (-.12, -.5))]), trueno(t, h, (0, .06, ZCR), .36, 0, 2.6, 7.0), corona_(0, t, h, (0, 0, ZCR), 1.6, .5), corona_(1, t, h + .06, (0, 0, ZCR), 2.5, .55), revienta(2, t, h, (0, .35, ZCR), 1.0, .28, (0, 1, .2)), chorro(t, h, (0, .15, ZCR), 12, 1.7, 0, (0, 1, .1), r=.075, dura=.7)))
def _r_cr(t):
    h, = GOLPES['Puno_meteoro']; z = 3.55
    if t < h: k = sube(t, .75, 1.0); return [pose(R.mezcla(en_guardia(t), SUSTO, k), lugar=(0, 0, z + .20*sube(t, 1.2, h)), cabeza=(-34*k, 0, 0))]
    return [vuelo(t, h, .85, 1.5, z + .20, 1.7, dx=.7, vueltas=1.0)]
RIVAL['Puno_meteoro'] = _r_cr; MARCAS['Puno_meteoro'] = [('circulo', ((0, 0, ZCR), 2.2), .30, GOLPES['Puno_meteoro'][0])]

# ============================================================================== LA TORMENTA
V_OLA = 15.0
def _ola(t, h, y0, ancho, alto, inclina, z0=1.15, hasta=9.0):
    """La hoja de agua que sale de la patada y sigue derecho, con su rayo adentro."""
    if t < h: return {}
    z = z0 + V_OLA*(t - h); k = min(1.0, .35 + 5.5*(t - h))*(1 - sube(z, hasta - 1.6, hasta))
    if z >= hasta or k <= .02: return {}
    o = F.raya_viva((0, y0, z), ancho*k, alto*k, inclina); rn = np.random.default_rng(int(z*7)); return une(o, F.gotas([((rn.uniform(-.9, .9)*ancho*k, max(.04, y0 + rn.uniform(-.14, .14)), z - rn.uniform(.5, 1.5)), (0, .1, 1), .030 + .04*rn.random()) for _ in range(6)], 6))
def _llega(clip, i, z): h = GOLPES[clip][i]; return round((h + (z - .55 - 1.15)/V_OLA)*30)/30
GOLPES['Dos_llamaradas'] = Q30(36, 70)
@ataque('Dos_llamaradas', 3.6)
def dos_olas(t):
    """Una patada alta y una a ras de piso, y las dos salen volando: a la primera te agachas, a la segunda la saltas."""
    a, h = GOLPES['Dos_llamaradas']; C1 = con(CARGA(.0), girar=(0, 30, 0), pecho=(4, 26, 0), cab=(8, -34, 0), cad=(-.08, -.14, -.06)); KA = con(PAT(.90, -46, .12), raiz=(0, .03, .12)); SI = con(al(KA, -92, 0), raiz=(0, 0, .12)); C2 = con(GU, girar=(0, 60, 0), cad=(0, -.44, -.04), cadg=(20, 0, 0), panza=(6, 0, 0), pecho=(16, 24, 0), cab=(8, -62, 0), piernas=dict(I=pie(-.04, 0, .06, talon=44, giro=40), D=tijera((.62, -.30, .10), (.96, -.30, -.10), (.2, .5, .9), 'cuerpo', punta=6)), brazos=dict(I=mano((-.36, .16, .34), 'mundo', (-.4, -.1, .9), (0, -1, 0), (-1, .3, -.2), .1), D=codo((.80, .10, -.30), (.30, .60, .60), puno=1.0)), luz=LZ('FiloD', 'CanillaD', 'RodillaD', 'MusloD')); BA_ = con(C2, girar=(0, -30, 0), cad=(0, -.48, .04), pecho=(14, 0, -6), cab=(6, 28, 0), piernas=dict(I=pie(-.10, 0, .02, talon=50, giro=-40), D=tijera((.50, -.36, .78), (.40, -.10, .92), (.3, .9, .2), 'cuerpo', punta=10, est=1.14)), brazos=dict(I=mano((-.52, .16, -.10), 'mundo', (-.8, -.1, .5), (0, -1, 0), (-1, .3, -.2), .1), D=codo((.86, .20, -.40), (.60, .50, .20), puno=1.0)), **GOLPEA); S2 = al(BA_, -110, 0)
    p = sec(t, (0, GU), (.42, C1, 'd'), (a - .16, C1), (a, KA, 'a'), (a + .09, KA), (a + .28, SI, 'd'), (a + .48, con(GC, raiz=(0, 0, .10), cad=(0, -.14, 0)), 'd'), (h - .42, C2, 'd'), (h - .17, C2), (h, BA_, 'a'), (h + .06, BA_), (h + .28, S2, 'd'), (h + .48, S2), (h + .82, GU), (3.6, GU), atraso=.4)
    return con(p, viento=aire(t, 1.3), fx=lambda e: une(estela('do1', t, a, 'FxArco', hu(e, 'MusloD'), cani(e, 'D', .9), (1, -.35, -.1), .10, .17), _ola(t, a, 1.62, 1.25, 1.9, -12), chispa(t, a, cani(e, 'D', .9), .6, .18, 0), estela('do2', t, h, 'FxArco', e.pos['Cadera']*np.array([1, .35, 1]), cani(e, 'D', 1.0, .1), (1, 0, -.4), .12, .18), _ola(t, h, .20, 1.50, 1.9, 0), chispa(t, h, cani(e, 'D', 1.0, .1), .6, .18, 3), corona_(0, t, h, (.2, 0, .95), .5), chorro(t, h, (.3, .15, 1.0), 6, .8, 0)))
ZDO = 3.7
def _r_do(t):
    a, h = GOLPES['Dos_llamaradas']; b1, b2 = _llega('Dos_llamaradas', 0, ZDO), _llega('Dos_llamaradas', 1, ZDO); AGA = pose(RG, cuerpo=(58, 0, 0), cabeza=(-30, 0, 0), pierna_d=(-96, 0, 10), rod_d=128, planta_d=-20, pierna_i=(-84, 0, -10), rod_i=122, planta_i=-24, brazo_d=(-120, 0, 20), codo_d=(-80, 0, 0), brazo_i=(-120, 0, -20), codo_i=(-80, 0, 0), ojos=3, boca=2)
    if t < b2: k = pulso(t, a - .02, b1 - .03, b1 + .20, b1 + .46); P = R.mezcla(en_guardia(t), AGA, k); return [pose(P, lugar=(0, 0, ZDO), ojos=3 if k > .6 else 2)]
    P = vuelo(t, b2, .46, .62, ZDO, .55, vueltas=0, final=-88, desde=pose(RG, cuerpo=(20, 0, 0), pierna_d=(-70, 0, 6), pierna_i=(-60, 0, -6), ojos=5, boca=5)); return [P]
RIVAL['Dos_llamaradas'] = _r_do; MARCAS['Dos_llamaradas'] = [('franja', ((0, 0, .4), (0, 0, 1), 8.0, .95), .02, GOLPES['Dos_llamaradas'][0]), ('franja', ((0, 0, .4), (0, 0, 1), 8.0, 1.15), GOLPES['Dos_llamaradas'][0] + .14, GOLPES['Dos_llamaradas'][1])]

GOLPES['Zarpazo_de_fuego'] = Q30(55); T_ZAR = .20
@ataque('Zarpazo_de_fuego', 3.6)
def garra_de_tormenta(t):
    """Levanta la mano abierta y la lluvia le sigue el brazo hasta que es una garra más grande que él. Entonces la baja."""
    h, = GOLPES['Zarpazo_de_fuego']; te = .010*S_(t, .075)*sube(t, .9, h - .2); CG = con(GU, raiz=(0, 0, -.10), girar=(0, 34, 0), cad=(.02 + te, -.18, -.12), cadg=(-6, 0, 0), panza=(-4, 0, 0), pecho=(-10, 30, 10), cab=(4, -46, -4), piernas=pies(-.10, d=(.12, .28), i=(-.14, -.24), td=4, ti=12, gd=10, gi=-46), brazos=dict(D=codo((.72, .62, -.42), (.22, .92, -.30), n=(-.4, .2, .9), puno=-.05, est=1.06), I=codo((-.50, -.30, .84), (.20, .40, .90), n=(0, -1, 0), puno=1.0)), luz=LZ('PunoD', 'BrazoD', 'CodoD', 'AntebrazoD')); BA_ = con(ZARPAZO, raiz=(0, 0, .22), girar=(0, -22, 0), cab=(4, 26, 0), piernas=pies(.24, d=(.14, .34), i=(-.14, -.34), td=2, ti=44), fx={}, viento=(0, 0, 0), brazos=dict(D=codo((.36, -.30, .92), (-.10, -.66, .76), n=(-.2, -.9, -.3), puno=0, est=1.08), I=codo((-.80, -.20, -.40), (-.50, .30, .80), puno=1.0)), luz=LZ('PunoD', 'BrazoD', 'CodoD', 'AntebrazoD')); SI = con(BA_, girar=(0, -62, 0), cab=(6, 62, 0), pecho=(18, -22, -6), brazos=dict(D=codo((-.10, -.40, .92), (-.80, -.50, .40), n=(-.2, -.9, -.3), puno=.2), I=BA_['brazos']['I']))
    p = sec(t, (0, GU), (.55, CG, 'd'), (h - .22, con(CG, cad=(.02 + te, -.24, -.14))), (h - .02, BA_, 'a'), (h + T_ZAR, SI, 'd'), (h + .75, SI), (h + 1.2, GU), (3.6, GU), atraso=.35)
    def fx(e):
        m = e.pos['ManoD'] + e.W['ManoD'] @ (np.asarray(e.br['D']['d'])*.10); o = {}; k = float(ks(t, (.45, .0), (1.1, .55, 's'), (h - .20, .98, 's'), (h, 1.0), (h + .42, 1.0), (h + .85, .0, 'a')))
        if .45 < t < h + .85:
            u = float(ks(t, (h - .20, 0), (h, .52, 'a'), (h + T_ZAR, 1.0, 'd'))); a0 = 62 - 120*u; el = math.radians(82*(1 - min(1, u/.52))**1.3 - 7); a = math.radians(a0 if t > h - .2 else 34); d = V(math.sin(a)*math.cos(el), math.sin(el), math.cos(a)*math.cos(el)) if t > h - .20 else V(math.sin(math.radians(30))*.16, .985, math.cos(math.radians(30))*.10*S_(t, 2.2)); L_ = 3.25*k; o['FxZarpa'] = dict(p=m, g=F._hacia(d, V(0, 1, 0) if abs(d[1]) < .9 else V(0, 0, -1)), s=np.array([max(.002, L_*(.55 + .45*k)), max(.002, L_*(.55 + .45*k)), max(.002, L_)]))
            if t < h - .1: o.update(F.gotas([(m + d*L_*.7*((i*.21 + .3*t) % 1) + np.array([.2*math.sin(3*i + t), -.55*((t*1.4 + i*.17) % 1)**2, .2*math.cos(2*i)]), (0, -1, 0), .045*k*(1 - ((t*1.4 + i*.17) % 1))) for i in range(6)], 0)); o.update(rayos_(t, .9 + .22*int((t - .9)/.22), [(m + d*L_*.15, m + d*L_*.95 + V(.2*math.sin(9*t), .1, .1), .9)], .13, int(t*5) % 8) if t > .9 else {})
        for i, an in enumerate((22, 0, -26)): tt = h + .035*i; pt = (3.0*math.sin(math.radians(an)), 0, 3.0*math.cos(math.radians(an))); o.update(corona_(i % 2, t, tt, pt, 1.25) if i < 2 else {}); o.update(chorro(t, tt, (pt[0], .2, pt[2]), 6, 1.2, 6*(i % 2), (0, 1, .3), r=.07))
        return une(o, revienta(2, t, h, (0, 1.0, 2.95), .85, .28, (-.4, .4, 1)), rayos_(t, h, [(V(0, .05, 2.95), V(1.6*math.sin(a), .03, 2.95 + 1.6*math.cos(a)), 1.1) for a in (.3, 1.7, 2.9, 4.2, 5.4)], .30, 0))
    return con(p, viento=aire(t, 1.2), fx=fx)
def _r_ga(t):
    h, = GOLPES['Zarpazo_de_fuego']; z = 2.95
    if t < h: k = sube(t, .8, 1.1); return [pose(R.mezcla(en_guardia(t), SUSTO, k), lugar=(0, 0, z + .25*sube(t, 1.2, h)), cabeza=(-30*k, 0, 0))]
    P = vuelo(t, h, .85, 1.15, z + .25, 1.6, dx=-2.4, vueltas=0); u = lim((t - h)/.85); return [pose(P, girar=(P['girar'][0], 0, 400*(1 - (1 - u)**1.5) - 40*u))]
RIVAL['Zarpazo_de_fuego'] = _r_ga; MARCAS['Zarpazo_de_fuego'] = [('abanico', ((0, 0, .0), (0, 0, 1), 4.0, 64), .02, GOLPES['Zarpazo_de_fuego'][0])]

GOLPES['Siete_punos'] = tuple((50 + 9*i)/30 for i in range(7)); C_SP = np.array([0, 0, 3.3]); P_SP = [C_SP + 1.95*np.array([math.sin(math.radians(a)), 0, math.cos(math.radians(a))]) for a in (90, 210, 330, 150, 30, 270)] + [C_SP]; VUELA_P = .20          # cuánto tarda el fuego en llegar a su marca
RAYAS7 = (('BrazoD', 'CodoD', 'AntebrazoD', 'PunoD'), ('BrazoI', 'CodoI', 'AntebrazoI', 'PunoI'), ('Pecho',), ('MusloD', 'RodillaD'), ('MusloI', 'RodillaI'), ('CanillaD', 'FiloD'), ('CanillaI', 'FiloI'))
@ataque('Siete_punos', 4.8)
def siete_punos(t):
    """Enciende sus siete rayas y las gasta a puñetazos: cada una es una llama que cruza el patio y revienta en su marca. La última la tira con todo el cuerpo."""
    G = GOLPES['Siete_punos']; JU = con(G0, cad=(0, -.24, -.02), pecho=(12, 0, 0), cab=(10, 0, 0), brazos=dict(D=codo((.56, -.60, .56), (-.70, .30, .64), puno=1.0), I=codo((-.56, -.60, .56), (.70, .30, .64), puno=1.0)), piernas=pies(0, d=(.14, .16), i=(-.14, -.16), td=0, ti=12, gd=14, gi=-24)); AB = con(JU, cad=(0, -.10, -.04), pecho=(-12, 0, 0), cab=(2, 0, 0), brazos=dict(D=codo((.74, -.52, -.42), (.10, -.10, .99), puno=1.0), I=codo((-.74, -.52, -.42), (-.10, -.10, .99), puno=1.0)), **GOLPEA)
    pd, pi = con(JAB(.0, 1.32, 1.22), luz=dict(todo=0.0)), con(CRUZ(.0, 1.32, 1.24), luz=dict(todo=0.0)); ca = lambda P, l: con(P, girar=(0, 0, 0), pecho=(4, 0, 0), cab=(8, 0, 0), brazos={l: codo(((.70 if l == 'D' else -.70), -.56, -.40), (0, -.05, 1), puno=1.0), ('I' if l == 'D' else 'D'): puno(-1 if l == 'D' else 1, (.32, 1.46, .46))}); yw = [math.degrees(math.atan2(q[0], q[2])) for q in P_SP]
    K_ = [(0, GU), (.40, JU, 'd'), (1.02, con(JU, cad=(0, -.30, -.02))), (1.22, AB, 'd'), (G[0] - VUELA_P - .10, ca(pd, 'D'))]
    for i, h in enumerate(G[:6]): r = h - VUELA_P; P, l = (pd, 'D') if i % 2 == 0 else (pi, 'I'); K_ += [(r, P, 'a'), (r + .067, P)] + ([(r + .20, ca(*((pi, 'I') if i % 2 == 0 else (pd, 'D'))))] if i < 5 else [])
    r = G[6] - VUELA_P; VO = con(CRUZ(.26, 1.30, 1.30), cad=(.02, -.24, .16), cadg=(16, 0, 0), pecho=(18, 26, 0), piernas=pies(.26, d=(.10, .44), i=(-.12, -.44), td=0, ti=56, gi=4), luz=dict(todo=0.0)); K_ += [(r - .11, con(ca(pi, 'I'), cad=(-.04, -.20, -.16), pecho=(-4, -30, 0), girar=(0, -26, 0), cab=(6, 40, 0))), (r, VO, 'a'), (r + .42, VO)]
    p = sec(t, *K_, (4.30, GU), (4.8, GU), atraso=.25); g = float(ks(t, (1.05, 0), (G[0] - VUELA_P - .06, yw[0], 'd'), *[q for i, h in enumerate(G) for q in ((h - VUELA_P + .06, yw[i]), (h - VUELA_P + .22, yw[min(6, i + 1)], 's'))])); L_ = {'todo': 0.0}; [L_.update(LZ(*q)) for i, q in enumerate(RAYAS7) if .44 + .10*i <= t < G[i] - VUELA_P]
    return con(p, luz=L_, viento=np.asarray(aire(t, 1.2)) + np.array([0, 3.0*sube(t, 1.0, 1.3)*(1 - sube(t, G[6], G[6] + .3)), 0]), final=planta(0, 0, g) if abs(g) > .05 else None)
def _r_sp(t):
    G = GOLPES['Siete_punos']; a, b = P_SP[6], P_SP[0]; s0, s1 = G[0] + .06, G[0] + .46; k = sube(t, .9, 1.2)
    if t < s0: return [pose(R.mezcla(en_guardia(t), SUSTO, k), lugar=(a[0], 0, a[2]), cabeza=(-4*k, 26*math.sin(5*t)*k, 0))]
    if t < s1: u = lim((t - s0)/(s1 - s0)); return [pose(camina(t, 2.2, SUSTO), lugar=tuple(a + (b - a)*u), mira=90, cuerpo=(16, 0, 0), ojos=1, boca=5)]          # corre a donde ya cayó
    n = sum(t >= h for h in G); ENC = pose(SUSTO, cuerpo=(20, 0, 0), brazo_d=(-150, 0, -10), codo_d=(-90, 0, 0), brazo_i=(-150, 0, 10), codo_i=(-90, 0, 0), pierna_d=(-50, 0, 6), rod_d=80, pierna_i=(-40, 0, -6), rod_i=72, ojos=3, boca=2); s = max([0.0] + [math.exp(-9*(t - h)) for h in G if t >= h]); q = sube(t, G[6] + .45, G[6] + .8); P = R.mezcla(pose(ENC, cad=(.03*math.sin(70*t)*s, .05*s, 0)), en_guardia(t), q); return [pose(P, lugar=(b[0], 0, b[2]), mira=90 + 90*sube(t, s1, s1 + .2) if q <= 0 else 180, ojos=3 if q < .5 else 1, boca=2 if q < .5 else 4)]
RIVAL['Siete_punos'] = _r_sp; MARCAS['Siete_punos'] = [('circulo', (tuple(q), 1.02), .50, h) for q, h in zip(P_SP, GOLPES['Siete_punos'])]

GOLPES['Molino_de_fuego'] = tuple((46 + 8*i)/30 for i in range(7)); LISO['Molino_de_fuego'] = (3.34, 4.80); T_MO = GOLPES['Molino_de_fuego'][0]; R_MO = 1.55
def AVANZA(clip, t):
    """Cuánto camina mientras pega (x, z). En el juego no está en el modelo: ahí va detrás del jugador (sigue)."""
    if clip != 'Molino_de_fuego': return 0.0, 0.0
    return float(ks(t, (1.2, 0), (2.0, .34), (2.7, -.30), (3.3, .05), (4.8, .05), (5.5, 0))), float(ks(t, (1.2, 0), (3.3, 2.15, 's'), (4.8, 2.15), (5.5, 0)))
@ataque('Molino_de_fuego', 5.6)
def molino_de_fuego(t):
    """Gira pateando con una pierna y con la otra, fuego en los talones, y va detrás de ti. Pero tanta vuelta marea: después queda viendo doble."""
    G = GOLPES['Molino_de_fuego']; f0 = T_MO - .40; A = con(PAT(.60, -46, .0), raiz=(0, 0, 0), girar=(0, 0, 0), cab=(6, 30, 0), piernas=dict(I=pie(-.03, 0, .02, talon=42, giro=-60), D=PAT(.60)['piernas']['D']), luz=LZ('CanillaD', 'FiloD', 'CanillaI', 'FiloI')); B_ = con(G0, girar=(0, 0, 0), cad=(.02, -.03, .06), cadg=(42, 0, 0), panza=(6, 0, 0), pecho=(4, -16, 0), cab=(20, -50, 0), piernas=dict(D=pie(.03, 0, .02, talon=38, giro=30), I=tijera((-.10, .22, -.97), (-.06, .16, -.98), (0, .97, .14), 'cuerpo', punta=-14, est=1.10)), brazos=dict(D=codo((.62, -.50, .50), (-.40, .50, .76), puno=1.0), I=codo((-.70, -.30, .40), (.20, .60, .76), puno=1.0)), **GOLPEA, luz=LZ('CanillaD', 'FiloD', 'CanillaI', 'FiloI'))
    CA = con(CARGA(.0), piernas=dict(I=pie(-.10, 0, .02, talon=16, giro=-70), D=pie(.12, 0, -.26, talon=48, giro=10))); CX = con(CA, cad=(-.06, -.24, -.04), girar=(0, 40, 0), cab=(9, -42, 0)); K_ = [(0, GU), (.46, CA, 'd'), (.80, CX, 'd'), (f0, CX)]
    for i, h in enumerate(G): K_ += [(h - .03, (A, B_)[i % 2], 's'), (h + .03, (A, B_)[i % 2])]
    fin = G[6] + .14; w = lambda a: dict(cad=(.07*math.sin(4.6*a), -.10, .05*math.cos(3.8*a)), cadg=(4 + 5*math.sin(3.8*a), 0, 7*math.sin(4.6*a)), pecho=(12 + 6*math.sin(3.8*a + 1), 0, -8*math.sin(4.6*a)), cab=(14 + 8*math.cos(4.2*a), 0, 15*math.sin(4.2*a))); u = max(0.0, t - fin); MA = con(G0, **w(u), brazos=dict(D=codo((.66, -.70, .20 + .16*math.sin(4.6*u)), (.10, -.50, .80), puno=.4), I=codo((-.66, -.70, .20 - .16*math.sin(4.6*u)), (-.10, -.50, .80), puno=.4)), piernas=pies(0, d=(.17, .06 + .05*math.sin(4.6*u)), i=(-.17, -.04), td=0, ti=8, gd=24, gi=-24), mareo=1.0, boca=9, orejas=((30, 24), (30, 24)), ceno=(-2, -2), cejas=((.003, -6), (.003, -6)), luz=dict(todo=0.0)); SAC = con(G0, cad=(0, -.06, 0), cab=(12, 26*math.sin(26*(t - 4.8)), 0), luz=dict(todo=0.0), **FIERO)
    p = sec(t, *K_, (fin + .22, MA, 'd'), (4.72, MA), (4.92, SAC, 'd'), (5.12, SAC), (5.6, GU), atraso=.12); g = float(ks(t, (f0, 0), (T_MO, -46, 'a'), (G[6], -46 - 180*6, 'l'), (G[6] + .34, -46 - 180*6 - 134 - 180, 'd')))
    return con(p, viento=np.asarray(aire(t, 1.2)) + np.array([0, 4.0*pulso(t, f0, T_MO, G[6], G[6] + .3), 0]), final=planta(0, 0, g) if f0 < t < G[6] + .34 else None)
def _r_mo(t):
    G = GOLPES['Molino_de_fuego']; x, z = AVANZA('Molino_de_fuego', t); zz = max(2.9, z + 1.62) if t < G[6] + .5 else 2.15 + 1.62 + .6*sube(t, G[6] + .4, G[6] + .9); xx = x*.8 if t < 3.3 else 0.0; P = R.mezcla(en_guardia(t), SUSTO, sube(t, .9, 1.1)*(1 - sube(t, 3.5, 3.9)))
    if t > 1.2 and t < G[0]: P = pose(camina(t, -1.6, SUSTO))
    for i, h in enumerate(G):
        if h <= t < h + .30: k = pulso(t, h, h + .035, h + .10, h + .28); s = (-1)**i; P = pose(R.mezcla(P, pose(RGO, cuerpo=(-18, 50, 18), cabeza=(-14, 44, 12)), max(k, .30))); xx += .10*k*s
    if t > 3.9: P = pose(en_guardia(t), ojos=4 if t < 4.8 else 1)
    return [pose(P, lugar=(xx, 0, zz))]
RIVAL['Molino_de_fuego'] = _r_mo; MARCAS['Molino_de_fuego'] = [('circulo', ((0, 0, 0), R_MO), .10, GOLPES['Molino_de_fuego'][0]), ('circulo', ((0, 0, 0), R_MO), GOLPES['Molino_de_fuego'][0] + .13, GOLPES['Molino_de_fuego'][6])]

GOLPES['Juramento'] = Q30(46, 68, 108)
@ataque('Juramento', 5.0)
def juramento(t):
    """Se amarra otra vuelta de soga en el puño, tirando con los dientes. Tres golpes lo cortan. Si aprieta el nudo, pelea más rápido."""
    a, b, h = GOLPES['Juramento']; A = con(RE, girar=(0, -12, 0), cad=(0, -.06, 0), pecho=(6, -10, 0), cab=(14, 22, 6), brazos=dict(D=mano((.170, 1.520, .520), 'pecho', (-.74, .36, .10), (.10, .10, -1), (1, -.5, .1), 1.0), I=mano((-.10, 1.360, .580), 'pecho', (.80, .50, .10), (0, -.2, -1), (-1, -.6, .1), .5)), **{**FIERO, 'gruno': (.9, .9), 'boca': 7}); B_ = con(A, cab=(4, -10, -12), pecho=(0, -4, 0), brazos=dict(D=mano((.255, 1.430, .580), 'pecho', (-.74, .36, .10), (.10, .10, -1), (1, -.5, .1), 1.0), I=A['brazos']['I']), boca=2); GO = con(A, cad=(0, -.10, -.04), pecho=(-4, -16, 4), cab=(4, 28, 8), parp=(.7, .7))
    C0 = con(RE, girar=(0, -8, 0), cad=(0, -.12, 0), pecho=(8, 16, 0), cab=(12, -4, 0), brazos=dict(D=codo((.74, -.20, .10), (-.30, .20, .94), puno=1.0), I=mano((-.06, 1.24, .62), 'pecho', (.60, .70, .10), (.70, -.30, -.40), (-1, -.7, .1), .05, pulgar=-.2)), **FIERO); C1_ = con(C0, cad=(0, -.20, .02), pecho=(14, -10, 0), cab=(6, 10, 0), brazos=dict(D=mano((.030, 1.250, .660), 'pecho', (-.95, .06, .10), (0, -.2, -1), (1, -.4, -.1), 1.0), I=C0['brazos']['I']), **{**GOLPEA, 'boca': 12}, luz=dict(todo=1.0))
    p = sec(t, (0, GU), (.46, A, 'd'), (.70, A), (.96, B_, 'a'), (1.16, B_), (1.40, A), (a, A), (a + .05, GO, 'a'), (a + .24, A), (1.96, B_, 'a'), (2.10, B_), (b, A), (b + .05, GO, 'a'), (b + .24, A), (2.72, B_, 'a'), (3.02, B_), (3.24, C0, 'd'), (h - .06, C0), (h, C1_, 'a'), (h + .62, C1_), (h + 1.0, con(G0, luz=dict(todo=1.0))), (5.0, GU), atraso=.5); q = pulso(t, h, h + .05, h + .5, h + .7); p = suma(p, cab=(1.2*math.sin(61*t)*q, 0, 2.0*math.sin(70*t)*q)); u = sum((t - x) > 0 for x in (.96, 1.96, 2.72)); PU_ = LZ('PunoD', 'AntebrazoD', 'CodoD') if .96 <= t < 1.10 or 1.96 <= t < 2.10 or 2.72 <= t < h else dict(todo=0.0)
    return con(p, luz=dict(todo=1.0) if h <= t < 4.75 else PU_, viento=np.asarray(aire(t, 1.4)) + np.array([0, 7*pulso(t, h, h + .05, h + .4, h + .8), 0]), fx=lambda e: une(chorro(t, a, (.0, 1.24, .66), 5, .6, 0), chorro(t, b, (.0, 1.24, .66), 5, .6, 5), *[chispa(t, x, puno_(e, 'D'), .30, .14, 3*i, 2) for i, x in enumerate((.96, 1.96, 2.72))], revienta(2, t, h, puno_(e, 'D') + V(-.10, 0, .10), .60, .24, (0, .1, 1)), rayos_(t, h, [(puno_(e, 'D') + V(0, 0, .1), puno_(e, 'D') + V(1.3*math.sin(x), .5 + 1.0*math.cos(x), .5)) for x in (-1.9, -1.0, 0, 1.0, 1.9)], .32, 0), corona_(0, t, h + .02, (0, 0, 0), 1.35, .45), corona_(1, t, h + .09, (0, 0, 0), 2.1, .5), chorro(t, h, (0, 1.3, .6), 12, 1.5, 0, (0, .6, 1), r=.06)))
def _r_ju(t):
    a, b, h = GOLPES['Juramento']; PU = pose(RG, cuerpo=(26, 34, 0), cabeza=(-8, -30, 0), brazo_i=(-96, 0, 4), codo_i=(-4, 0, 0), pierna_i=(-40, 0, -4), rod_i=30, ojos=2, boca=2); C_ = pose(RG, cuerpo=(-6, -34, 0), brazo_i=(20, 0, -20), codo_i=(-90, 0, 0)); PD = pose(RG, cuerpo=(26, -34, 0), cabeza=(-8, 30, 0), brazo_d=(-96, 0, -4), codo_d=(-4, 0, 0), pierna_i=(-40, 0, -4), rod_i=30, ojos=2, boca=2); CD = pose(RG, cuerpo=(-6, 34, 0), brazo_d=(20, 0, 20), codo_d=(-90, 0, 0)); z = float(ks(t, (0, 2.2), (.90, 2.2), (a, 1.52, 'a'), (h, 1.62)))
    if t < h: return [pose(claves(t, (0, en_guardia(t)), (1.0, en_guardia(t)), (a - .12, C_), (a, PU, 'a'), (a + .12, PU), (a + .32, en_guardia(t)), (b - .16, CD), (b, PD, 'a'), (b + .12, PD), (b + .32, en_guardia(t)), (h - .5, en_guardia(t)), (h - .2, SUSTO)), lugar=(0, 0, z))]
    P = vuelo(t, h, .60, .60, z, 1.9, vueltas=0); return [P]
RIVAL['Juramento'] = _r_ju; MARCAS['Juramento'] = [('oro', ((0, 0, 0), 1.10), .30, GOLPES['Juramento'][2])]

T_CUENTA = tuple((12 + 8*i)/30 for i in range(8)); GOLPES['Dragon_de_fuego'] = T_CUENTA + Q30(104, 170)          # muestra las ocho armas, sale el dragón, y cae
ORDEN8 = (('PunoD', 'BrazoD', 'AntebrazoD'), ('PunoI', 'BrazoI', 'AntebrazoI'), ('CodoD',), ('CodoI',), ('RodillaD', 'MusloD'), ('RodillaI', 'MusloI'), ('CanillaD', 'FiloD'), ('CanillaI', 'FiloI'))
@ataque('Dragon_de_fuego', 6.8)
def dragon_de_fuego(t):
    """LA ULTI. Muestra sus ocho armas, una por una: puños, codos, rodillas y canillas. Cada una queda ardiendo. Después junta todo el fuego en un puño y lo suelta de un solo directo: sale un dragón de fuego que barre el camino, sube y cae."""
    h, b = GOLPES['Dragon_de_fuego'][8:10]; T8 = [con(JAB(0, 1.32, .98), girar=(0, -30, 0), cab=(9, 30, 0), luz=dict(todo=0.0))]; T8.append(espejada(T8[0])); T8.append(con(espejada(CODO_(0)), luz=dict(todo=0.0))); T8.append(con(CODO_(0), luz=dict(todo=0.0))); T8.append(con(espejada(RODI(0)), luz=dict(todo=0.0))); T8.append(con(RODI(0), luz=dict(todo=0.0))); T8.append(con(PAT(.62, -50, .06), luz=dict(todo=0.0))); T8.append(espejada(T8[6]))
    CO = con(GU, girar=(0, -58, 0), cad=(-.04, -.40, -.16), cadg=(10, -10, 0), panza=(4, -12, 0), pecho=(6, -20, 4), cab=(6, 74, 0), brazos=dict(D=mano((.36, 1.28, .84), 'cuerpo', (.05, .96, .20), (.0, -.15, .98), (1, -.6, -.1), 1.0), I=codo((-.52, -.50, -.72), (.06, -.10, .99), puno=1.0)), piernas=pies(0, d=(.14, .36), i=(-.16, -.44), td=0, ti=10, gd=4, gi=-64), **{**FIERO, 'boca': 8}, luz=dict(todo=1.0)); CP = con(CO, cad=(-.05, -.46, -.24), pecho=(4, -30, 6), brazos=dict(D=mano((.36, 1.32, .90), 'cuerpo', (.05, .96, .20), (.0, -.15, .98), (1, -.6, -.1), 1.0), I=codo((-.56, -.36, -.88), (.10, -.06, .99), puno=1.0)))
    PU = con(CRUZ(), raiz=(0, 0, .18), girar=(0, 30, 0), cad=(.02, -.36, .26), cadg=(12, 10, 0), panza=(6, 10, 0), pecho=(8, 22, -4), cab=(4, -44, 0), brazos=dict(I=codo((-.52, .05, .85), (-.50, .02, .866), puno=1.0, est=1.26, en='cuerpo'), D=codo((.62, -.66, -.42), (-.10, .30, .95), puno=1.0)), piernas=pies(.18, d=(.14, .62), i=(-.14, -.62), td=0, ti=46, gd=6, gi=-14), **{**GOLPEA, 'boca': 26}, luz=dict(todo=1.0)); PH = con(PU, cad=(.02, -.30, .16), pecho=(4, 16, -4))
    LV = con(G0, girar=(0, 0, 0), cad=(0, -.02, -.02), pecho=(-12, 0, 0), cab=(-8, 0, 0), brazos=dict(I=codo((-.42, .80, .42), (.06, .98, .16), puno=1.0), D=codo((.62, -.70, .10), (.10, -.40, .90), puno=1.0)), piernas=pies(.18, d=(.16, .20), i=(-.16, -.14), td=0, ti=8, gd=18, gi=-18), **{**FIERO, 'boca': 10}, luz=dict(todo=1.0)); BA = con(G0, girar=(0, 6, 0), cad=(0, -.44, .06), cadg=(20, 0, 0), panza=(10, 0, 0), pecho=(24, 0, 0), cab=(-6, 0, 0), brazos=dict(I=codo((-.30, -.62, .72), (.10, -.94, .30), puno=1.0), D=codo((.66, -.50, -.40), (.10, -.50, .80), puno=1.0)), piernas=pies(.18, d=(.24, .22), i=(-.20, -.26), td=0, ti=30, gd=28, gi=-20), **{**GOLPEA, 'boca': 26}, luz=dict(todo=1.0))
    K_ = [(0, GU), (.20, G0, 'd')]
    for i, c in enumerate(T_CUENTA): K_ += [(c, T8[i], 'a'), (c + .10, T8[i])]
    p = sec(t, *K_, (h - .62, CO, 'd'), (h - .40, CO), (h - .10, CP, 'd'), (h, PU, 'a'), (h + .16, PU), (h + .60, PH, 'd'), (h + 1.12, PH), (h + 1.40, LV, 'd'), (b - .15, LV), (b + .02, BA, 'a'), (b + .36, BA), (b + .66, con(RESP, luz=dict(todo=0.0)), 'd'), (6.2, con(RESP, luz=dict(todo=0.0))), (6.8, GU), atraso=.20)
    j = pulso(t, h - .55, h - .2, h - .08, h - .02) + pulso(t, h, h + .04, h + 1.05, h + 1.3); p = suma(p, cad=(.011*S_(t, .062)*j, 0, 0), cab=(0, 0, 1.8*S_(t, .075)*j), raiz=(0, 0, -.30*float(ks(t, (h, 0), (h + .9, 1, 'd'), (5.6, 1), (6.4, 0))))); q = pulso(t, b + .66, b + .8, 6.05, 6.25); p = suma(p, pecho=(3*S_(t, .80)*q, 0, 0), cab=(-2*S_(t, .80, .1)*q, 0, 0), hombros=((0, .018*S_(t, .80)*q, 0),)*2)
    if t < h - .62: L_ = {'todo': 0.0}; [L_.update({n: 1.0 for n in ORDEN8[i]}) for i, c in enumerate(T_CUENTA) if t >= c]; p = con(p, luz=L_)
    return con(p, viento=np.asarray(aire(t, 1.3)) + np.array([0, 5*pulso(t, h - .5, h - .1, h + .1, h + .4), -7*pulso(t, h, h + .06, h + 1.0, h + 1.4)]))
Z_DF = 6.7          # dónde cae el dragón
def _r_df(t):
    """Lo muerde de paso, lo sube con él y lo baja de cabeza: se ve por qué no hay que quedarse en la franja."""
    import muay_thai_ulti as U
    h, b = GOLPES['Dragon_de_fuego'][8:10]; z = 4.3; k = sube(t, 1.0, 1.3)
    if t < h + U.LLEGA(z): return [pose(R.mezcla(en_guardia(t), SUSTO, k*.8), lugar=(0, 0, z))]
    return U.en_la_boca(t, h, b, z, 'fuego', (0, 1.22, 1.50), Z_DF)
RIVAL['Dragon_de_fuego'] = _r_df; MARCAS['Dragon_de_fuego'] = [('franja', ((0, 0, .5), (0, 0, 1), 10.5, 1.30), .30, GOLPES['Dragon_de_fuego'][8]), ('circulo', ((0, 0, Z_DF), 2.4), GOLPES['Dragon_de_fuego'][8] + .95, GOLPES['Dragon_de_fuego'][9])]

GOLPES['Cola_que_corta'] = Q30(37, 68); L_CC = (1.5, 7.2)
@ataque('Cola_que_corta', 3.6)
def cola_que_corta(t):
    """Da una vuelta en el aire y baja la cola como un hacha. El piso queda rajado; un rato después, por la raja sube el rayo."""
    a, b = GOLPES['Cola_que_corta']; AG = con(GC, girar=(0, 0, 0), cad=(0, -.42, -.04), cadg=(24, 0, 0), panza=(8, 0, 0), pecho=(16, 0, 0), cab=(0, 0, 0), brazos=dict(D=codo((.52, -.60, -.60), (.10, -.80, -.40), puno=1.0), I=codo((-.52, -.60, -.60), (-.10, -.80, -.40), puno=1.0)), cola=[(0, .92, -.66), (.0, 1.16, -1.00), (0, 1.50, -1.16), (0, 1.86, -1.10), (0, 2.14, -.88)], luz=LZ(*COLAS)); BO = con(G0, girar=(0, 0, 0), cad=(0, .04, 0), cadg=(24, 0, 0), panza=(26, 0, 0), pecho=(30, 0, 0), cab=(56, 0, 0), brazos=dict(D=codo((.44, -.50, .74), (-.30, -.20, .93), puno=1.0), I=codo((-.44, -.50, .74), (.30, -.20, .93), puno=1.0)), piernas=dict(D=tijera((.16, .10, .98), (.04, -.80, -.60), (0, -.7, .7), 'cuerpo', punta=20), I=tijera((-.16, .16, .97), (-.04, -.80, -.60), (0, -.7, .7), 'cuerpo', punta=20)), cola=[(0, .86, -.66), (0, 1.02, -1.08), (0, 1.12, -1.52), (0, 1.16, -1.94), (0, 1.16, -2.34)], **GOLPEA, luz=LZ(*COLAS)); CA = con(CAE, cad=(0, -.42, 0), pecho=(26, 0, 0), cab=(4, 0, 0), cola=[(-.04, .70, -.46), (-.30, .36, -.80), (-.70, .20, -1.04), (-1.10, .20, -1.00), (-1.40, .30, -.76)], luz=dict(todo=0.0))
    an = float(ks(t, (.62, 0), (.74, 24, 'a'), (a, 214, 'l'), (a + .10, 268, 'd'), (a + .30, 360, 's'))); y = float(ks(t, (0, 0), (.62, 0), (.98, 1.30, 'd'), (a, .74, 'a'), (a + .28, 0, 's'), (9, 0))); z = float(ks(t, (0, 0), (.62, 0), (a, .55, 'l'), (a + .28, .95, 'd'), (2.55, .95), (2.95, .30), (3.25, 0))) ; vue = .62 < t < a + .30
    p = sec(t, (0, GU), (.42, AG, 'd'), (.60, con(AG, cad=(0, -.48, -.04))), (.76, BO, 'a'), (a + .06, BO), (a + .28, CA, 'd'), (a + .74, CA), (b + .10, con(GC, girar=(0, 0, 0), cab=(9, 0, 0), cad=(0, -.12, 0))), (3.25, con(GC, girar=(0, 0, 0), cab=(9, 0, 0))), (3.6, GU), atraso=.22); g = p['girar']; p = con(p, raiz=(0, y, z), girar=(an if vue else g[0], g[1], g[2])); p = con(p, raiz=(0, y + arco_y(t, 2.55, 2.95, .20), z))
    def fx(e):
        P_ = cola_(e); o = {}
        if a <= t < b + .60:          # la raja: agua quieta con un rayo durmiendo adentro
            u = 1 - (1 - lim((t - a)/.16))**2; k = 1 - sube(t, b + .35, b + .60); tr = (L_CC[1] - L_CC[0])/2
            for j in range(2): w = lim(u*2 - j); o[f'FxOcho{j}'] = dict(p=(0, .014, L_CC[0] + tr*j - .15*j), g=(0, 0, 4*(-1)**j), s=(max(.002, 2.0*k), max(.002, 1.2*k), max(.002, (tr + .4)*w))) if w > .01 else dict(p=(0, 0, 0), g=(0, 0, 0), s=.002)
            if t < b and u >= 1: rn = np.random.default_rng(int(t*30)//2); z0 = rn.uniform(L_CC[0], L_CC[1] - 1.6); o.update(F.truenos([(V(.10, .05, z0), V(-.10, .10, z0 + 1.5), .5 + .5*lim((t - a)/(b - a)))], int(t*30) % 8) if int(t*30) % 4 < 2 else {})
        if b <= t < b + .50:          # la pared de agua que sube por la raja, con los rayos parados
            u = (t - b)/.50; k = math.sin(math.pi*min(1, u*.80 + .16))
            rn = np.random.default_rng(9); o.update(F.rayas([(V(rn.uniform(-.16, .16), -.10, L_CC[0] - .1 + .60*i), (rn.uniform(-.16, .16), 1, rn.uniform(-.10, .22)), max(.002, rn.uniform(1.7, 2.9)*(k if (i + int(t*30)) % 5 else k*.8)), .62*k + .02) for i in range(10)]))
            o.update(rayos_(t, b, [(V(.4*(-1)**i, 6.5, L_CC[0] + .5 + 1.25*i), V(0, .02, L_CC[0] + .35 + 1.25*i), 1.5) for i in range(5)], .34, 0))
        return une(o, estela('cc', t, a, 'FxGancho', hu(e, 'Cadera'), P_, (0, 1, .2), .16, .18), revienta(2, t, a, fija('cc0', t, a, P_)*V(1, 0, 1) + V(0, .12, 0), .70, .24, (0, 1, .3)), corona_(0, t, a, (0, 0, L_CC[0] + .35), 1.0), chorro(t, a, (0, .1, 1.9), 10, 1.1, 0, (0, 1, .4), r=.06), corona_(1, t, b, (0, 0, 3.4), 1.3, .5), chorro(t, b, (0, .3, 3.6), 12, 1.6, 0, (0, 1, 0), r=.07))
    return con(gira_con_ella(t, p, (0, .30), (3.2, 3.6)), viento=aire(t, 1.2), fx=fx)
def _r_cc(t):
    a, b = GOLPES['Cola_que_corta']; z = 3.6
    if t < a + .10: k = sube(t, .7, .9); return [pose(R.mezcla(en_guardia(t), SUSTO, k), lugar=(0, 0, z), cabeza=(-24*k, 0, 0))]
    if t < b: k = pulso(t, a + .10, a + .18, a + .5, a + .8); w = sube(t, a + .7, a + .9)*(1 - sube(t, b - .15, b)); P = pose(R.mezcla(en_guardia(t), SUSTO, max(k, .8*sube(t, b - .25, b - .05))), cabeza=(30*w - 10*k, 0, 0)); return [pose(P, lugar=(.0, .10*k, z), piso=k < .05)]          # mira la raja que le quedó entre los pies
    P = vuelo(t, b, .95, 2.0, z, .9, dx=-1.0, vueltas=1.0); return [P]
RIVAL['Cola_que_corta'] = _r_cc; MARCAS['Cola_que_corta'] = [('franja', ((0, 0, .9), (0, 0, 1), 6.4, .45), .05, GOLPES['Cola_que_corta'][0]), ('franja', ((0, 0, .9), (0, 0, 1), 6.4, .80), GOLPES['Cola_que_corta'][0] + .12, GOLPES['Cola_que_corta'][1])]

GOLPES['Dos_palmas'] = Q30(35, 69); Z_TG = 4.6
def _ruta(s, u):
    """Por dónde corre cada tigre de agua: se abre, da la curva y se junta con el otro. (posición, hacia dónde mira)"""
    P = [np.array(q, float) for q in ((s*.55, 0, .7), (s*2.9, 0, 1.3), (s*2.9, 0, 3.9), (s*.35, 0, Z_TG))]; f = lambda v: P[0]*(1 - v)**3 + 3*P[1]*v*(1 - v)**2 + 3*P[2]*v*v*(1 - v) + P[3]*v**3; a, b = f(max(0, u - .02)), f(min(1, u + .02)); d = b - a; return f(u), math.degrees(math.atan2(d[0], d[2]))
@ataque('Dos_palmas', 3.8)
def tigres_gemelos(t):
    """Junta el agua entre las manos, la parte en dos y salen corriendo dos tigres, uno por cada lado. Se juntan justo donde estás; por el medio se puede pasar."""
    s0, h = GOLPES['Dos_palmas']; CG = con(G0, cad=(0, -.30, -.06), cadg=(8, 0, 0), panza=(6, 0, 0), pecho=(16, 0, 0), cab=(6, 0, 0), brazos=dict(D=mano((.24, 1.10, .56), 'pecho', (-.20, .60, .76), (-1, 0, .1), (1, -.6, -.2), .30, pulgar=-.1), I=mano((-.24, 1.10, .56), 'pecho', (.20, .60, .76), (1, 0, .1), (-1, -.6, -.2), .30, pulgar=-.1)), piernas=pies(0, d=(.16, .12), i=(-.16, -.08), td=4, ti=10, gd=22, gi=-22), luz=LZ('AntebrazoD', 'AntebrazoI', 'BrazoD', 'BrazoI', 'Pecho')); AB = con(CG, cad=(0, -.34, .08), cadg=(12, 0, 0), pecho=(16, 0, 0), cab=(2, 0, 0), brazos=dict(D=codo((.72, -.16, .67), (.66, .10, .74), n=(.2, -.6, .8), puno=.05, est=1.10), I=codo((-.72, -.16, .67), (-.66, .10, .74), n=(-.2, -.6, .8), puno=.05, est=1.10)), **{**GOLPEA, 'boca': 14}); JU = con(AB, cad=(0, -.24, .04), pecho=(8, 0, 0), brazos=dict(D=mano((.10, 1.22, .74), 'pecho', (-.60, .60, .40), (-.9, -.1, -.2), (1, -.5, -.1), .9), I=mano((-.10, 1.22, .74), 'pecho', (.60, .60, .40), (.9, -.1, -.2), (-1, -.5, -.1), .9)))
    p = sec(t, (0, GU), (.46, CG, 'd'), (s0 - .10, con(CG, cad=(0, -.36, -.08))), (s0, AB, 'a'), (h - .16, AB), (h, JU, 'a'), (h + .40, JU), (h + .85, con(GC, girar=(0, 0, 0), cab=(9, 0, 0))), (3.8, GU), atraso=.35); te = .010*S_(t, .07)*pulso(t, .5, .8, s0 - .1, s0); p = suma(p, cad=(te, 0, 0))
    def fx(e):
        o = {}; c = (hu(e, 'ManoD') + hu(e, 'ManoI'))/2 + V(0, .04, .10)
        if .50 < t < s0: k = sube(t, .5, s0 - .1); o['FxSalpica3'] = dict(p=c, g=giro(z=500*t), s=max(.002, .14 + .26*k)); o.update(rayos_(t, .7 + .15*int((t - .7)/.15), [(c, c + V(.5*math.sin(7*t), .45, .3), .8), (c, c + V(-.5, .4*math.cos(9*t), .3), .8)], .10, int(t*9) % 7) if t > .7 else {}); o.update(F.gotas([(c + V(.7*(1 - ((t*1.6 + i/8) % 1))*math.sin(i*2.4), .6*(1 - ((t*1.6 + i/8) % 1))*math.cos(i*1.9), .1), (-math.sin(i*2.4), -math.cos(i*1.9), 0), .04*k*((t*1.6 + i/8) % 1)) for i in range(8)], 0))
        if s0 <= t < h + .06:
            u = lim((t - s0)/(h - s0)); u = .10*u + .90*u**1.15
            for i, s in enumerate((1, -1)):
                q, ya = _ruta(s, u); q2, y2 = _ruta(s, max(0, u - .06)); la = lim((ya - y2)*s*-.9, -18, 18); k = min(1.0, .35 + (t - s0)/.16); o.update(F.felino_en(i, q, ya, (t - s0)/.34 + .18*i, 1.85*k, la*s, 0.0)); d = V(math.sin(math.radians(ya)), 0, math.cos(math.radians(ya)))
                rn = np.random.default_rng(int(t*30)*2 + i); o.update(F.gotas([(q - d*rn.uniform(.2, 1.3) + V(rn.uniform(-.3, .3), rn.uniform(.03, .5), 0), tuple(d*-1 + V(0, .5, 0)), rn.uniform(.025, .06)) for _ in range(6)], 6*i))
        return une(o, corona_(0, t, s0, (0, 0, .5), 1.0), revienta(2, t, h, (0, .9, Z_TG), 1.15, .30, (0, .3, -1)), revienta(1, t, h, (0, 1.3, Z_TG + .1), .85, .28, (0, 1, 0)), corona_(1, t, h, (0, 0, Z_TG), 1.8, .5), trueno(t, h, (0, .05, Z_TG), .32, 3, 1.9, 6.5), chorro(t, h, (0, .8, Z_TG), 12, 1.7, 0, (0, 1, 0), r=.075, dura=.7))
    return con(gira_con_ella(t, p, (0, .30), (3.35, 3.8)), viento=aire(t, 1.3), fx=fx)
def _r_tg(t):
    s0, h = GOLPES['Dos_palmas']
    if t < h: k = sube(t, .9, s0); w = sube(t, s0 + .1, s0 + .4); return [pose(R.mezcla(en_guardia(t), SUSTO, k), lugar=(0, 0, Z_TG), cabeza=(0, 60*math.sin(8*t)*w, 0))]
    return [vuelo(t, h, .90, 1.9, Z_TG, .6, dx=.5, vueltas=2.0)]
RIVAL['Dos_palmas'] = _r_tg; _FR = lambda s: [('franja', ((s*.6, 0, .9), (s*.72, 0, .69), 2.2, .42)), ('franja', ((s*2.12, 0, 2.35), (-s*.66, 0, .75), 3.0, .42))]; MARCAS['Dos_palmas'] = [('circulo', ((0, 0, Z_TG), 1.55), .05, GOLPES['Dos_palmas'][1])] + [(*q, .05, GOLPES['Dos_palmas'][1]) for s in (1, -1) for q in _FR(s)]

# ============================================================================== LA RABIETA
T_SIETE = tuple(.80 + .20*i for i in range(7)); T_OCTAVO = 2.40; GOLPES['La_octava'] = Q30(116, 130, 144, 158, 172, 232); C_LO = np.array([0, 0, 2.6]); R_LO = 1.80
_PF = [C_LO + R_LO*np.array([math.sin(math.radians(180 + 144*k)), 0, math.cos(math.radians(180 + 144*k))]) for k in range(6)]          # cruza por una estrella de cinco puntas: siempre a través de ti
_VU = lambda P, **k: con(P, raiz=(0, 0, 0), fx={}, viento=(0, 0, 0), luz=dict(todo=1.0), **k)
def _cruza():
    """Con qué pega en cada cruce: puño, codo, rodilla, canilla y la novena."""
    pu = _VU(con(GU, girar=(26, 0, 0), cad=(0, .02, .06), cadg=(-6, 14, 0), pecho=(10, 26, 0), cab=(-16, 0, 0), brazos=dict(D=codo((.10, .10, .99), (-.02, .06, 1), puno=1.0, est=1.16), I=codo((-.70, -.50, -.50), (.10, .30, .95), puno=1.0)), piernas=dict(D=tijera((.12, -.30, .95), (.04, -.80, -.60), (0, -.8, .5), 'cuerpo', punta=18), I=tijera((-.12, -.70, -.70), (-.04, -.24, -.97), (0, -.6, -.8), 'cuerpo', punta=26)), **GOLPEA)); co = _VU(con(CODO, girar=(12, 40, -2), cab=(2, -36, 2))); ro = _VU(con(VOLADOR, girar=(-4, 0, 0), cadg=(-26, -6, 0), panza=(12, 0, 0), pecho=(16, 0, 0), cab=(6, 0, 0))); ca = _VU(con(GU, girar=(0, -40, 0), cadg=(-6, -24, 30), pecho=(4, 14, -6), cab=(6, 36, 6), piernas=dict(D=tijera((.80, .10, .58), (.80, .10, .58), (.7, .5, .3), 'cuerpo', punta=24, est=1.14), I=tijera((-.20, -.20, .60), (.10, -.80, -.55), (0, -.8, .5), 'cuerpo', punta=16)), brazos=dict(D=codo((.62, -.60, -.52), (.20, -.50, -.84), puno=1.0), I=puno(-1, (.30, 1.48, .48))), **GOLPEA)); no = _VU(con(GU, girar=(0, 0, 0), cadg=(10, 0, 0), pecho=(16, 0, 0), cab=(6, 0, 0), brazos=dict(D=codo((.80, -.44, .30), (-.10, .10, .98), puno=1.0), I=codo((-.80, -.44, .30), (.10, .10, .98), puno=1.0)), piernas=dict(D=tijera((.16, .0, .98), (.04, -.80, -.60), (0, -.7, .7), 'cuerpo', punta=20), I=tijera((-.16, .06, .97), (-.04, -.80, -.60), (0, -.7, .7), 'cuerpo', punta=20)), cola=COLA_L, **GOLPEA)); return pu, co, ro, ca, no
_CRU = []
@ataque('La_octava', 10.6)
def la_octava(t):
    """Lo tumbaron otra vez. En el piso se cuentan siete. A la octava se prende entero, se levanta y te cruza cinco veces, un arma por vez. Al final junta todo en los dos puños, revienta el patio, y queda en una rodilla."""
    if not _CRU: _CRU.extend(_cruza())
    G = GOLPES['La_octava']; h6 = G[5]; K1 = con(AT, girar=(0, 0, 0), cab=(44, 0, 6), cad=(.02, -.540, .02), pecho=(24, 0, 0)); K2 = con(K1, cab=(14, 0, 0), pecho=(18, 0, 0), **FIERO); LE = con(G0, cad=(0, -.34, 0), cadg=(18, 0, 0), panza=(12, 0, 0), pecho=(16, 0, 0), cab=(0, 0, 0), brazos=dict(D=codo((.60, -.70, .30), (.10, -.60, .80), puno=1.0), I=codo((-.60, -.70, .30), (-.10, -.60, .80), puno=1.0)), **GOLPEA, luz=dict(todo=1.0)); RU = con(TORMENTA, fx={}, viento=(0, 0, 0), luz=dict(todo=1.0)); CU4 = con(cuatro(.42), luz=dict(todo=1.0)); AG = con(CU4, cad=(0, -.30, -.50))
    def cruce(t):
        for k in range(5):
            h = G[k]; a, b = h - .17, h + .17; nx = G[k + 1] - .17 if k < 4 else h + .60; A, B_ = _PF[k], _PF[k + 1]; ya = math.degrees(math.atan2(B_[0] - A[0], B_[2] - A[2]))
            if t < a: return con(AG, raiz=tuple(A), girar=(0, ya, 0)) if k else None
            if t < b:
                u = (t - a)/(b - a); P = _CRU[k]; gi = P['girar']; w = min(1, u/.18, (1 - u)/.14); q = A + (B_ - A)*u; P = con(mezcla(con(cuatro(.55), luz=dict(todo=1.0)), con(P, girar=(0, 0, 0)), lim(w))); yk = ya + gi[1]*lim(w) + (540*u if k == 4 else 0); return con(P, raiz=(q[0], .30*math.sin(math.pi*u), q[2]), girar=(gi[0]*lim(w), yk, gi[2]*lim(w)))
            if t < nx: C2 = _PF[k + 2] if k < 4 else np.array([0, 0, 9.0]); yb = math.degrees(math.atan2(C2[0] - B_[0], C2[2] - B_[2])); d = ((yb - ya + 180) % 360) - 180; w = lim((t - b)/(nx - b)); w = w*w*(3 - 2*w); return con(cuatro(.42 + .5*w), raiz=(B_[0], .10*math.sin(math.pi*w), B_[2]), girar=(0, ya + d*w, 14*math.sin(math.pi*w)*(1 if d < 0 else -1)), luz=dict(todo=1.0))
        return None
    c = cruce(t) if t > G[0] - .30 else None; e5 = G[4] + .60; PA = con(GC, girar=(0, 0, 0), cab=(8, 0, 0), luz=dict(todo=1.0)); LL = con(RU, cad=(0, -.10, -.06), pecho=(-22, 0, 0), cab=(-10, 0, 0), brazos=dict(D=codo((.80, .56, -.10), (.44, .86, -.10), n=(-.4, .2, .9), puno=.20), I=codo((-.80, .56, -.10), (-.44, .86, -.10), n=(.4, .2, .9), puno=.20)), boca=34, piernas=dict(D=pie(.18, 0, .08, giro=24, en='cuerpo'), I=pie(-.18, 0, .0, giro=-24, en='cuerpo'))); BJ = con(PA, cad=(0, -.28, .10), cadg=(14, 0, 0), pecho=(30, 0, 0), cab=(-4, 0, 0), **{**GOLPEA, 'boca': 16}, brazos=dict(D=codo((.50, -.20, .84), (-.10, -.60, .80), n=(0, -1, 0), puno=1.0), I=codo((-.50, -.20, .84), (.10, -.60, .80), n=(0, -1, 0), puno=1.0))); RO = con(AT, girar=(0, -10, 0), cab=(16, 6, 0), pecho=(18, 4, 0), **{**FIERO, 'boca': 7}, luz=dict(todo=0.0))
    if c is not None: p = c
    elif t < G[0]: p = sec(t, (0, GU), (.07, con(GP, cab=(-20, 14, 12)), 'a'), (.18, GP), (.52, K1, 'a'), (1.90, K1), (2.16, K2), (T_OCTAVO, K2), (2.74, LE, 'd'), (2.96, RU, 'a'), (3.36, RU), (G[0] - .30, AG, 'd'), atraso=.35); z = float(ks(t, (3.38, 0), (G[0] - .30, _PF[0][2], 'd'))); p = con(p, raiz=(0, arco_y(t, 3.36, G[0] - .30, .14), z))
    else: p = sec(t, (e5, con(cuatro(.92), raiz=(0, 0, 0), luz=dict(todo=1.0))), (e5 + .16, con(PA, cad=(0, -.20, 0), pecho=(18, 0, 0)), 'd'), (6.62, LL, 'd'), (h6 - .16, LL), (h6, BJ, 'a'), (h6 + .45, BJ), (h6 + .95, RO, 'd'), (9.85, RO), (10.6, GU), atraso=.25); p = con(p, raiz=(0, arco_y(t, e5, e5 + .30, .30), _PF[0][2]*(1 - sube(t, e5, e5 + .34))))
    j = pulso(t, h6 + 1.0, h6 + 1.2, 9.6, 9.9); p = suma(p, pecho=(4*S_(t, .72)*j, 0, 0), cab=(-3*S_(t, .72, .1)*j, 0, 0), hombros=((0, .02*S_(t, .72)*j, 0),)*2); q = pulso(t, 6.66, 6.76, h6 - .2, h6 - .1) + pulso(t, 2.96, 3.0, 3.26, 3.36); p = suma(p, cab=(0, 0, 1.8*math.sin(75*t)*q))
    if t < G[0] - .3: p = con(p, luz=dict(todo=0.0 if t < T_OCTAVO else 1.0))
    if t > h6 + .3: p = con(p, luz=dict(todo=0.0))
    def fx(e):
        o = {}
        for i, a in enumerate(T_SIETE + (T_OCTAVO,)):          # la cuenta: siete surcos alrededor, y el octavo con el rayo
            g = 45*i + 22.5; r = math.radians(g)
            if a <= t < 3.10: k = float(ks(t, (a, 0), (a + .10, 1.0, 'd'), (T_OCTAVO, 1.0), (T_OCTAVO + .14, 3.6, 'd'), (3.10, 3.6))); an = float(ks(t, (a, 1.3), (T_OCTAVO, 1.3), (T_OCTAVO + .08, 3.0, 'd'), (T_OCTAVO + .30, 2.4), (3.10, 0, 'a'))); o[f'FxOcho{i}'] = dict(p=(.72*math.sin(r), .012, .72*math.cos(r)), g=(0, g, 0), s=(max(.002, an), max(.002, min(1.8, an)), max(.002, k)))
            if i < 7: o.update(rayos_(t, a, [(V(.74*math.sin(r), .04, .74*math.cos(r)), V(1.7*math.sin(r), .04, 1.7*math.cos(r)), .7)], .14, i))
        if T_OCTAVO <= t < T_OCTAVO + .6: o.update(trueno(t, T_OCTAVO, hu(e, 'Pecho', (0, .2, -.1)), .42, 0, 2.6, 7.0, piso=False)); o.update(rayos_(t, T_OCTAVO, [(V(.4*math.sin(r), .05, .4*math.cos(r)), V(4.0*math.sin(r), .05, 4.0*math.cos(r)), 1.1) for r in (.39, 1.57, 2.75, 3.93, 5.1)], .30, 3))
        if 2.80 < t < 3.62: k = pulso(t, 2.80, 2.98, 3.30, 3.62); o.update(F.mordida((0, 3.20, -2.4), max(.002, 1.95*k), 34 + 2*math.sin(40*t)))
        for k in range(5):          # cada cruce deja su tajo en el aire
            h = G[k]; A, B_ = _PF[k], _PF[k + 1]; a_, u = h - .16, lim((t - h + .16)/.34)
            if a_ < t < 6.55: d = uni(B_ - A); L_ = 2*R_LO*math.sin(math.radians(72))*1.10; k_ = 1 - sube(t, 6.20, 6.53); q = A - d*.10 + np.array([0, .52 + .33*k, 0]); la = uni(np.cross(Y, d)); up = uni(Y*.86 + la*.5*(-1)**k); R_ = np.column_stack([up, np.cross(d, up), d]); o[f'FxOcho{k}'] = dict(p=q, g=R_, s=(max(.002, 1.55*k_), max(.002, 1.5*k_), max(.002, L_*u)))
            RP = _r_lo8(h)[0]['lugar']; dg = tuple(uni(B_ - A) + np.array([0, .2, 0])); o.update(revienta(k % 4, t, h, (RP[0], 1.0 + .1*k, RP[2]), .50 + .04*k, .20, dg)); o.update(chorro(t, h, (RP[0], 1.0, RP[2]), 6, 1.0, 6*(k % 2))); o.update(chispa(t, h, (RP[0], 1.0 + .1*k, RP[2]), .8, .16, (3*k + 5) % 8, 3, dg, 1.2))
        if 6.20 < t < h6 + .30:          # el tigre de la tormenta
            z = float(ks(t, (6.20, -6.3), (6.80, -2.5, 'd'), (h6 - .40, -2.0), (h6 - .10, 1.05, 'a'), (h6, 1.60, 'l'), (h6 + .30, 1.75, 'd'))); y = float(ks(t, (6.20, 5.00), (6.80, 3.35, 'd'), (h6 - .40, 3.70), (h6 - .08, 1.95, 'a'), (h6, 1.16), (h6 + .30, 1.0))); s = float(ks(t, (6.20, 2.6), (6.80, 1.95, 'd'), (h6 - .40, 2.05), (h6, 1.62), (h6 + .30, 1.76))); ab = float(ks(t, (6.20, 0), (6.70, 16), (h6 - .42, 38, 's'), (h6 - .12, 78, 'd'), (h6, 2, 'a'), (h6 + .3, 0))) + 3*math.sin(31*t)*pulso(t, 6.7, 6.8, h6 - .3, h6 - .2); k = sube(t, 6.20, 6.42)*(1 - sube(t, h6 + .10, h6 + .30)); o.update(F.mordida((0, y, z), max(.002, s*k), ab, (float(ks(t, (6.75, 0), (h6 - .30, -8), (h6, 14, 'a'))), 0, 0)))
        if t >= h6: k = sube(t, h6, h6 + .14)*(1 - sube(t, 9.4, 10.0)); o.update({} if k < .01 else {'FxCharco': dict(p=(0, .012, 2.75), g=(0, 70, 0), s=(1.75*k, 1, 1.75*k))})
        ce = np.array([0, .9, 2.75]); return une(o, corona_(0, t, T_OCTAVO, (0, 0, 0), 1.5, .5), corona_(1, t, .52, (-.4, 0, .5), .9), corona_(0, t, h6, (0, 0, 2.75), 1.9, .55), corona_(1, t, h6 + .06, (0, 0, 2.75), 2.9, .6), revienta(0, t, h6, ce + np.array([0, .3, .5]), 1.25, .34, (0, .1, 1)), revienta(1, t, h6, ce + np.array([-.5, .1, .1]), 1.05, .30, (-1, .2, .1)), revienta(2, t, h6 + .02, ce + np.array([.5, .3, .1]), 1.05, .32, (1, .3, .1)), rayos_(t, h6, [(V(0, .1, 2.75), V(2.6*math.sin(r), .05, 2.75 + 2.6*math.cos(r)), 1.4) for r in (.2, 1.0, 1.9, 2.8, 3.6, 4.5, 5.4)], .40, 0), chorro(t, h6, ce, 12, 2.4, 0, (0, .9, .2), r=.10, dura=.8))
    return con(p, viento=np.asarray(aire(t, 1.1)) + np.array([0, 9*pulso(t, T_OCTAVO, T_OCTAVO + .06, 3.2, 3.5), 0]), fx=fx)
def _r_lo8(t):
    G = GOLPES['La_octava']; z0 = 2.6; PU = pose(RG, cuerpo=(26, 34, 0), cabeza=(-8, -30, 0), brazo_i=(-96, 0, 4), codo_i=(-4, 0, 0), pierna_i=(-40, 0, -4), rod_i=30, ojos=2, boca=2); s = lambda a, b: 1 - (1 - lim((t - a)/(b - a)))**2
    if t < G[0]:          # cree que ganó y festeja, hasta que cae el rayo
        FE = pose(QUIETO_, brazo_d=(-168, 0, 14 + 10*math.sin(11*t)), brazo_i=(-168, 0, -14 + 10*math.sin(11*t)), codo_d=(-14, 0, 0), codo_i=(-14, 0, 0), cuerpo=(-8, 0, 0), cabeza=(-10, 0, 0), ojos=4, boca=1); f = sube(t, .95, 1.2)*(1 - sube(t, T_OCTAVO, T_OCTAVO + .10)); P = R.mezcla(PU, en_guardia(t), sube(t, .10, .5)); P = R.mezcla(P, FE, f); P = R.mezcla(P, SUSTO, sube(t, T_OCTAVO, T_OCTAVO + .12)); return [pose(P, lugar=(0, .11*abs(math.sin(5.5*(t - .95)))*f, 1.55 + 1.05*sube(t, .12, .75)), piso=f < .02)]
    x, z = 0.0, z0; P = None; Q_ = [(0, z0)] + [(.22*math.sin(math.radians(180 + 144*k + 162)), z0 + .22*math.cos(math.radians(180 + 144*k + 162))) for k in range(5)]
    for k, h in enumerate(G[:5]):
        if t >= h: q = s(h, h + .2); a, b = Q_[k], Q_[k + 1]; x, z = a[0] + (b[0] - a[0])*q, a[1] + (b[1] - a[1])*q; w = pulso(t, h, h + .04, h + .16, h + .40); P = pose(R.mezcla(mareado(t), RGO, max(w, .15)), girar=(0, (200 + 200*(k % 2))*(-1)**k*s(h, h + .40), 0))
    if t < G[5]: k = sube(t, 6.75, 7.0); P = R.mezcla(P, SUSTO, k*.9); return [pose(P, lugar=(x*(1 - k), 0, z*(1 - k) + 2.75*k), girar=(0, P['girar'][1]*(1 - k), 0), cabeza=(P['cabeza'][0]*(1 - k) - 34*k, 0, P['cabeza'][2]*(1 - k)), ojos=5 if k < .5 else 1, boca=5)]
    P = vuelo(t, G[5] + .10, 1.05, 2.1, 2.75, 1.7, vueltas=1.0, dx=-.9); return [P] if t > G[5] + .07 else []
QUIETO_ = RQ; RIVAL['La_octava'] = _r_lo8; MARCAS['La_octava'] = [('circulo', (tuple(C_LO), 1.3), 2.60, GOLPES['La_octava'][0]), ('circulo', (tuple(C_LO), 1.3), GOLPES['La_octava'][0] + .13, GOLPES['La_octava'][4]), ('circulo', ((0, 0, 2.75), 1.7), GOLPES['La_octava'][4] + .16, GOLPES['La_octava'][5])]

# ============================================================================== el piso
ORO_P = (1.05, .60, .12)
def piso_en(clip, t, x=0.0, z=0.0):
    """Las marcas del piso en ese segundo, para pantera_luz (con el mob en x, z y mirando a +z)."""
    import pantera_luz as L
    o = []; mv = lambda p: (p[0] + x, 0, p[-1] + z)
    for f, d, a, b in MARCAS.get(clip, ()):
        if not a - .001 <= t < b + .12: continue
        u = lim((t - a)/max(.01, b - a)); k = sube(t, a, a + .12)*(1 - sube(t, b, b + .12))
        if f == 'circulo': o.append(L.circulo(mv(d[0]), d[1], u, k))
        elif f == 'franja': o.append(L.franja(mv(d[0]), d[1], d[2], d[3], u, k))
        elif f == 'rayos': o.append(L.rayos8(mv(d[0]), *d[1:], u, k))
        elif f == 'aro': o.append(L.aro_piso(mv(d[0]), d[1], d[2], u, k))
        elif f == 'abanico': o.append(L.abanico(mv(d[0]), d[1], d[2], d[3], u, k))
        elif f == 'oro': o.append(L.aro_piso(mv(d[0]), d[1] - .09, d[1], 1.0, k*(.75 + .25*math.sin(9*t)), ORO_P))
    return o
def _avisos():
    """Cada marca empieza justo cuando dice la tabla."""
    import tigre_tabla as T
    for n, a in T.DE.items():
        if n not in MARCAS or n == 'Siete_punos': continue
        f, d, _, b = MARCAS[n][0]; t0 = max(0.0, round(b - a['aviso'], 3)); MARCAS[n][0] = (f, d, t0, b)
        if n == 'Dos_palmas': MARCAS[n][1:] = [(f, d, t0, b) for f, d, _, b in MARCAS[n][1:]]
_avisos()
