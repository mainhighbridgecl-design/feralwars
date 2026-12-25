"""Qué hace el Caracol ermitaño cuando no pelea: reposos, gracias, marchas, reacciones y la despedida. Los ataques están en caracol_ataques.py.

El chiste que se repite: el letrero «DÍAS SIN RUIDO» nunca pasa de cero, porque Ratito siempre hace ruido. Se cierra en la muerte: por primera vez ella
se queda callada, y le pone el 1.

    python3 herramientas/caracol.py salida.glb Idle_loop,Te_vio      arma el modelo solo con esos clips
"""
from caracol_actor import *
from caracol_fx import *
import multiprocessing as mp, os, pickle, sys

LC_, LS_, LN_, LA_ = T.ref_letrero(); CARTA = LC_ + LS_*.100          # el letrero y la tablita del número
Yg = C.Y_AG; PB = tuple(C.BA + Y*Yg)
def lug(p, g=(0, 0, 0), en='cuerpo', s=1.0): return lugar(en, tuple(p), g, s)
BIG_D = toma('Baston', 0.0, 200); BIG_I = br((-.330, .405, .700), (-.55, -.10, .75), 9.0, rizo=33.0, eje=(-.35, 0, -1), fija=.30)
CARICIA = lambda y, x=-.030, fuera=0.0: br((x - .10*fuera, y, .760 - .10*(.80 - y) + .085*fuera), (.45, -.55, .15), 8.5, rizo=26.0, eje=(-.1, .2, -1), sal=(.70, .10, .75), fija=.60)          # se acaricia la barba
REPOSO = con(None, bigotes=dict(D=BIG_D, I=BIG_I), baston=lug(PB, (0, 0, -2)), ratito=dict(en=RT_CASA), parp=(.42, .42), mira=(0, -3), cejas=((0, -4), (0, -4)))
GUARDIA = con(REPOSO, cab=(0, -.085, .165), cabg=(10, 0, 0), parp=(.10, .10), bajo=(.35, .35), ceno=(17, 17), cejas=((-.008, 15), (-.008, 15)), mira=(0, 7), tallos=((17, -3, 1.05), (17, -3, 1.05)), temg=(5, 0, 0), pie=dict(alza=5), bigotes=dict(I=br((-.36, .84, .90), (-.10, .60, .75), 8.0, rizo=40.0, eje=(-1, 0, .2), sal=(1, .15, .45), fija=.40)), baston=lug((.375, .66, .70), (9, 0, -9)), ratito=dict(ojos='abre', cara='risa'))
T_ID, T_GU = 6.0, 2.4

def late(t, T_, p, b=1.0):
    """Respiración: pecho, cabeza que sube y baja, y el templo que cruje apenas."""
    w = TAU*t/T_; r = .5 + .5*math.sin(w); return con(p, respira=r*b, cab=tuple(np.asarray(p['cab'], float) + V(0, .010*math.sin(w - .5), .006*math.sin(w))*b), cabg=tuple(np.asarray(p['cabg'], float) + V(1.6*math.sin(w - .9), 0, .8*math.sin(w*.5))*b), temg=tuple(np.asarray(p['temg'], float) + V(.5*math.sin(w - .4), 0, .6*math.sin(w*.5 + 1))*b))
def guino(t, *K, c=.09, a=.16): return max([0.0] + [pulso(t, k - c, k, k + .03, k + .03 + a) for k in K])
def con_parp(p, k):
    """Parpadeo encima de lo que tengan los ojos."""
    a, b = p['parp']; return con(p, parp=(a + (1 - a)*k, b + (1 - b)*k))

def idle(t):
    """Medita... con un ojo puesto en Ratito, que saluda a todo el que pasa."""
    k = pulso(t, 3.15, 3.45, 4.60, 4.95); sus = pulso(t, 4.65, 4.95, 5.10, 5.70); ac = pulso(t, .10, .75, 2.35, 2.95); y = float(ks(t, (.66, .80), (1.36, .565, 's'), (1.74, .80, 's'), (2.42, .565, 's'))); fu = pulso(t, 1.30, 1.50, 1.58, 1.80)
    p = con(REPOSO, bigotes=dict(I=[(1 - ac, BIG_I), (ac, CARICIA(y, fuera=fu))]), parp=(.42 + .30*ac + .10*k, .42 + .30*ac - .52*k), mira=((-4*k, -3 - 6*ac), (-34*k, -3 - 6*ac - 12*k)), tallos=((0, 0, 1), (-4*k, 13*k, 1 + .06*k)), cejas=((.003*k, -4 + 8*k), (.012*k, -4 - 12*k)), cabg=(4*ac + 3*sus, -5*k, -3*k), cab=(0, -.018*sus, 0), cach=1 + .10*sus)
    sa = pulso(t, 3.0, 3.2, 4.5, 4.8); return late(t, 3.0, con_parp(p, guino(t, 2.70, 5.80) if t < 5.9 else 0), 1.0) | dict(ratito={**p['ratito'], 'yergue': .45*sa, 'mira': (14*math.sin(TAU*t*1.5/6*4)*sa, 6*sa), 'tallos': ((8*sa*math.sin(t*TAU*2), 6*sa), (-8*sa*math.sin(t*TAU*2), 6*sa)), 'ojos': 'feliz' if 3.3 < t < 4.4 else ('cierra' if 1.4 < t < 1.55 else 'abre'), 'arquea': .10*math.sin(TAU*t/3)})
def guardia(t):
    w = TAU*t/T_GU; p = con(GUARDIA, pie=dict(alza=5, onda=.10, fase=t/T_GU), cab=(.012*math.sin(w), -.085 + .012*math.sin(2*w), .165), bigotes=dict(I=br((-.36 + .025*math.sin(w), .84 + .025*math.sin(2*w + 1), .90), (-.10, .60, .75), 8.0, rizo=40.0 + 6*math.sin(w), eje=(-1, 0, .2), sal=(1, .15, .45), fija=.40)), ratito=dict(arquea=.35*max(0, math.sin(w*2)), mira=(10*math.sin(w), 0)))
    return late(t, T_GU, con_parp(p, guino(t, 1.75)), .8)

# ------------------------------------------------------------------------------ marchas
def _planta(u, v, T_, z0=.25, apoya=.60, alto=.16):
    """Lugar del bastón en la marcha: clavado en el piso mientras el cuerpo avanza, y vuelve por el aire."""
    if u < apoya: q = u/apoya; return z0 - v*T_*apoya*q, 0.0, 9 - 20*q
    q = (u - apoya)/(1 - apoya); e = suave(q); return z0 - v*T_*apoya*(1 - e), alto*math.sin(math.pi*q)**.9, -11 + 20*e
T_CA, V_CA = 2.4, .42
def caminar(t):
    """La suela avanza con ondas, como en los caracoles de verdad; el bastón se clava y el templo cruje."""
    u = t/T_CA; w = TAU*u; z, y, g = _planta(u, V_CA, T_CA, .16); p = con(REPOSO, pie=dict(onda=.85, fase=3*u, estira=1 + .035*math.sin(2*w)), cab=(.010*math.sin(w), -.030 + .018*math.sin(2*w), .060 + .030*math.sin(2*w + .6)), cabg=(6 + 3*math.sin(2*w), 3*math.sin(w), 0), temg=(1.5*math.sin(2*w + .3), 0, 3.6*math.sin(w)), parp=(.36, .36), mira=(6*math.sin(w), -2), baston=lug((.425, Yg + y, .600 + z), (g, 0, -4)), bigotes=dict(D=toma('Baston', .02, 200)), ratito=dict(arquea=.55*(.5 - .5*math.cos(2*w)), mira=(16*math.sin(w + .6), 4), en=en_techo(.170, .34, 16 + 10*math.sin(w), s=1.32)))
    return con_parp(p, guino(t, 1.9)) | dict(respira=.5 + .5*math.sin(w))
T_DE, V_DE = 1.2, 2.3
def deslizar(t):
    """Sobre su propia baba el más lento es un rayo: todo se le va para atrás, y Ratito feliz."""
    w = TAU*t/T_DE; p = con(REPOSO, pie=dict(onda=.34, fase=2*t/T_DE, estira=1.13, achata=.82), cab=(.012*math.sin(w), -.300 + .012*math.sin(2*w), .330), cabg=(24 + 2*math.sin(2*w), 2*math.sin(w), 3*math.sin(w)), temg=(-9 + 1.4*math.sin(2*w), 0, 4*math.sin(w)), tallos=((-34 + 3*math.sin(3*w), 4, 1.08), (-34 + 3*math.sin(3*w + 1), 4, 1.08)), parp=(.05, .05), bajo=(.45, .45), ceno=(20, 20), cejas=((-.004, 16), (-.004, 16)), mira=(0, 24), viento=9.0,
        baston=lug((.36, .66 + .012*math.sin(2*w), .42), (66, 0, -12)), bigotes=dict(D=toma('Baston', .10, 190), I=br((-.42, .52 + .03*math.sin(2*w), .12), (-.25, -.05, -1), 10.0, rizo=14, onda=.05, hz=5/T_DE, sal=(1, .1, -.5), fija=.35)), ratito=dict(en=en_techo(.105, .40, 24, s=1.32), yergue=1.0, helecho=.95, cara='grito', ojos='feliz', mira=(0, 10), late=2.0))
    return p | dict(respira=.6)

# ------------------------------------------------------------------------------ te vio
def te_vio(t):
    """Escucha un ruido: sube un ojo de periscopio, después el otro. Suspira. «Shhh». Y recién ahí se pone en guardia. Ratito, encantada con la visita."""
    A = REPOSO; B = con(REPOSO, tallos=((0, 0, 1), (6, -4, 1.95)), parp=(.95, -.10), mira=((0, -3), (26, 0)), cabg=(-3, 4, 0), cejas=((0, -4), (.016, -16))); D_ = con(REPOSO, tallos=((8, -2, 1.75), (8, -2, 1.95)), parp=(-.12, -.12), mira=(0, 0), cabg=(-4, 0, 0), cejas=((.016, -14), (.016, -14)), pup=.80)
    S_ = con(REPOSO, cab=(0, -.060, .02), cabg=(12, 0, 0), parp=(.86, .86), cach=.94, cejas=((-.004, -10), (-.004, -10))); H_ = con(REPOSO, cab=(0, -.02, .10), cabg=(3, 0, 0), parp=(.30, .30), ceno=(10, 10), cejas=((0, 10), (0, 10)), mira=(0, 2), bigotes=dict(I=br((-.012, .895, .800), (.10, 1.0, -.10), 10.2, rizo=8, eje=(1, 0, 0), sal=(.9, -.6, .8), fija=.85)))
    G2 = con(GUARDIA, baston=lug((.385, Yg + .26, .70), (4, 0, -8)))
    p = sec(t, (0, A), (.08, A), (.36, B, 'r'), (.66, B), (.86, D_, 'r'), (1.18, D_), (1.50, S_), (1.66, H_), (2.14, H_), (2.40, G2, 'd'), (2.54, GUARDIA, 'a'), (2.90, GUARDIA))
    sa = pulso(t, .75, .90, 2.0, 2.2); p = con(p, ratito=dict(yergue=.95*sa, helecho=1.0*pulso(t, .80, .92, 1.25, 1.75), cara='grito' if .8 < t < 1.5 else 'risa', ojos='feliz' if 1.0 < t < 2.1 else 'abre', mira=(20*math.sin(t*14)*sa, 10*sa), en=en_techo(.170, .34, 16 + 30*sa, s=1.32)), fatuo=1 + .30*campana(t, 2.58, .16))
    return con(p, fx=une(palabra('FxShhh', t, 1.72, 2.36, (-.02, 1.52, .72), .78, tiembla=.003), {'FxExclama': dict(p=(0, 1.86, .52), s=1.0*pulso(t, .84, .92, 1.16, 1.30))} if .8 < t < 1.35 else {}, onda(0, t, 2.55, .385, .78, .40, .30, 'FxOla', alto=.25)), pie=dict(onda=.10*sube(t, 2.3, 2.9), alza=5*sube(t, 2.3, 2.7)))
te_vio.previo, te_vio.vuelve = (idle, T_ID), (guardia, T_GU)

# ------------------------------------------------------------------------------ gracias
def brinco(t, a, b, A, B, alto=.30, hacia=(-.62, .62, .48)):
    """Ratito salta de un lugar del templo a otro por fuera de las tejas."""
    w = lim((t - a)/(b - a)); h = 4*w*(1 - w); q = suave(w); f = lambda L: (np.asarray(L['p'], float), mat(L['g']))
    if w <= 0: return A
    if w >= 1: return B
    (p0, g0), (p1, g1) = f(A), f(B); return lugar('templo', tuple(p0*(1 - w) + p1*w + np.asarray(hacia, float)*alto*h), mezcla_giro(g0, g1, q), A['s']*(1 - w) + B['s']*w)
def contador(t):
    """¡Por fin un día entero sin ruido! Cambia el 0 por el 1, cierra los ojos, disfruta... y Ratito toca la campana."""
    ce = tuple(CARTA + LA_*.055 + LN_*.055); mano = lambda y=0.0, a=.055: br(tuple(CARTA + LA_*a + LN_*(.030 + y)), tuple(-LA_*.85 - LN_*.55), 11.0, rizo=10, en='letrero', sal=(.9, .2, .2), eje=tuple(LS_), fija=.90)
    M = con(REPOSO, cab=(-.075, -.035, -.02), cabg=(8, -48, -5), parp=(.10, .10), mira=(-12, -14), cejas=((.006, -8), (.006, -8)), tallos=((6, 6, 1.05), (10, 16, 1.10))); M1 = con(M, bigotes=dict(I=mano())); M2 = con(M, bigotes=dict(I=mano(-.075, .070))); OR = con(REPOSO, cab=(0, .030, .01), cabg=(-7, 0, 0), parp=(.20, .20), cejas=((.010, -12), (.010, -12)), feliz=.0)
    PZ = con(REPOSO, cab=(0, .012, .02), cabg=(-4, 0, 3), paz=1.0, cejas=((.008, -12), (.008, -12)), cach=1.10); X_1 = con(REPOSO, cab=(0, .05, -.03), cabg=(-6, 0, 0), parp=(-.25, -.25), pup=.55, tallos=((0, -4, 1.35), (0, -4, 1.35)), cejas=((.022, -10), (.022, -10)), boca=9); PO = con(REPOSO, cab=(0, -.02, .02), cabg=(3, 0, 0), parp=(.58, .58), bajo=(.5, .5), mira=(0, 0), cejas=((-.004, 4), (-.004, 4)))
    CA = con(PO, cabg=(14, 0, 0), cab=(0, -.07, 0), paz=0, parp=(.98, .98)); to = 3.92
    p = sec(t, (0, REPOSO), (.45, M), (.80, M1), (1.02, M1), (1.30, M2, 'd'), (1.62, M2), (1.95, OR), (2.35, OR), (2.75, PZ), (to, PZ), (to + .10, X_1, 'd'), (to + .55, X_1), (to + .85, PO), (to + 1.35, PO), (to + 1.75, M1), (to + 2.00, M2, 'a'), (to + 2.15, M2), (to + 2.55, CA), (to + 2.95, CA), (to + 3.45, REPOSO))
    ci = (0, 1, sube(t, 1.02, 1.32)) if t < to + 1 else (1, 0, sube(t, to + 1.78, to + 2.04)); jal = 26*golpe_(t, to, 8.6, 1.5); R1, R2 = en_techo(.170, .34, 16, s=1.32), lugar('templo', tuple(T.en_eje(T.Y_CAMP + .026) + T.dirr(-1.95)*.118), np.column_stack([np.cross(T.EJE, T.dirr(-1.95)), T.EJE, T.dirr(-1.95)]) @ giro(y=20), 1.32)
    # Ratito sube la espiral mientras él no mira
    k = lim((t - 1.2)/(to - .45 - 1.2)); u = .17 + 2.05*k; en = R1 if t < 1.0 else (en_techo(u, .34 + .02*sube(t, 1.0, 1.3), 16 - 94*sube(t, 1.0, 1.3), s=1.32) if t < to - .45 else (cadena(t, en_techo(2.22, .36, -78, s=1.32), (to - .45, to - .22, R2)) if t < to + 1.62 else brinco(t, to + 1.62, to + 1.98, R2, R1)))
    p = con(p, cifra=ci, campana=jal, ratito=dict(en=en, arquea=1.1*(.5 - .5*math.cos(TAU*t*3.2))*(1.2 < t < to - .45), yergue=.8*pulso(t, to - .3, to - .1, to + 1.2, to + 1.5) - .5*pulso(t, to + 1.50, to + 1.62, to + 1.63, to + 1.75), cara='grito' if to - .05 < t < to + .9 else 'risa', ojos='feliz' if to < t < to + 1.4 else 'abre', helecho=pulso(t, to - .02, to + .06, to + .5, to + 1.1) + .8*pulso(t, to + 1.60, to + 1.68, to + 1.95, to + 2.25), mira=(0, 8)))
    return con(p, fx=une(palabra('FxTolon0', t, to, to + .95, (.0, 1.86, -.10), .80, tiembla=.010, g=(0, -22, 0)), campanada(t, to, 0)))
BELL = V(0, 1.31, -.345)          # dónde está la campana, en el mundo
def campanada(t, t0, i=0, r=.62, gy=-24):
    """Ondas de una campanada: dos aros que se abren mirando a la cámara."""
    return une(anillo(i % N_ANILLO, t, t0, BELL, (.10, r), .50, (0, gy, 0), .8), anillo((i + 1) % N_ANILLO, t, t0 + .15, BELL, (.10, r*.82), .46, (0, gy, 0), .6))
def golpe_(t, t0, f=8.0, am=2.0): return 0.0 if t < t0 else math.exp(-am*(t - t0))*math.sin(f*(t - t0))
contador.previo = contador.vuelve = (idle, T_ID)

def toma_te(t):
    """Se sirve un té para él solo. Ratito se lo toma entero."""
    tz = lambda x, y, z, g=(0, 0, 0): dict(FxTaza=dict(p=(x, y, z), g=g)); W1 = con(REPOSO, cabg=(5, -8, 0), mira=(-10, -16), parp=(.35, .35), bigotes=dict(I=br((-.290, .640, .800), (-.2, .2, 1), 9.0, rizo=44, eje=(0, 1, 0), fija=.85))); W2 = con(REPOSO, cabg=(10, 0, 0), cab=(0, -.02, .02), mira=(0, -20), parp=(.40, .40), cach=1.22, bigotes=dict(I=br((-.105, .800, .845), (.4, .1, .6), 9.0, rizo=44, eje=(0, 1, 0), fija=.90)))
    W3 = con(W2, paz=1.0, cabg=(6, 0, 0), cach=1.0, cejas=((.006, -10), (.006, -10))); W4 = con(W2, parp=(.05, .05), cabg=(14, 0, 0), cach=.95, mira=(0, -30), cejas=((.012, -12), (.012, -12)), pup=.85); W5 = con(REPOSO, cabg=(0, -30, -6), cab=(-.03, 0, 0), parp=(.60, .60), mira=(-26, 2), cejas=((-.004, 6), (.004, 6)), bigotes=dict(I=br((-.300, .640, .760), (-.2, .2, 1), 9.0, rizo=44, eje=(0, 1, 0), fija=.80)))
    p = sec(t, (0, REPOSO), (.55, W1), (1.0, W1), (1.35, W2), (2.05, W2), (2.35, W3), (3.35, W3), (3.65, W4), (4.25, W4), (4.60, W5), (5.30, W5), (5.80, REPOSO))
    R1 = en_techo(.170, .34, 16, s=1.32); ca = lugar('cabeza', tuple(C.HC + V(-.145, .062, .150)), (30, -14, 26), 1.25); k = pulso(t, 1.75, 2.30, 3.40, 3.90); p = con(p, ratito=dict(en=[(1 - k, R1), (k, ca)], arquea=.6*(.5 - .5*math.cos((t - 1.72)*TAU*3.4))*(1.72 < t < 2.31), mira=(0, -26*pulso(t, 2.35, 2.5, 3.3, 3.45)), yergue=-.5*pulso(t, 2.35, 2.5, 3.3, 3.45) + .5*pulso(t, 3.9, 4.1, 5.2, 5.6), ojos='feliz' if 2.4 < t < 5.2 else 'abre', cara='risa', helecho=.5*campana(t, 4.35, .3)))
    def fx(e):
        a = sube(t, .15, .5)*(1 - sube(t, 5.25, 5.55)); q = e.punta('I', 10.0) + V(0, .028, 0) if t > .1 else V(0, -1, 0); inc = 26*pulso(t, 2.6, 2.8, 3.2, 3.4) - 118*pulso(t, 3.95, 4.1, 4.35, 4.5); return {'FxTaza': dict(p=q, g=(inc*.6, 0, inc*.3), s=1.18*a)} if a > .02 else {}
    return con(p, fx=fx)
toma_te.previo = toma_te.vuelve = (idle, T_ID)

ENTRA = con(REPOSO, hunde=1.0, puertas=(0, 0), baston=lug((.47, Yg + .02, .47), (-9, 0, -7)), parp=(.9, .9), bigotes=dict(D=BIG_I, I=BIG_I))
def buenas_noches(t):
    """Se encierra a dormir. Afuera Ratito tirita. Se abre la puerta, sale un bigote, la tapa con una hoja, le hace cariño... y le deja la luz prendida."""
    h = ks(t, (0, 0), (.25, 0), (1.55, 1, 's'), (3.05, 1), (3.40, .84), (6.35, .84), (6.80, 1), (8.35, 1), (9.4, 0)); pu = ks(t, (1.25, 118), (1.62, -4, 'a'), (1.75, 0), (3.05, 0), (3.40, 58, 'd'), (6.35, 58), (6.85, 0, 'a'), (8.10, 0), (8.45, 118)); RP = V(-.300, .0, .455); pis = lugar('mundo', tuple(RP), np.array(ry(math.radians(28))), 1.55); R1 = en_techo(.170, .34, 16, s=1.32)
    ti = lim((t - 2.0)/.2)*(1 - sube(t, 4.4, 4.7)); po = lambda x, y, z, d, **k: br((RP[0] + x, y, RP[2] + z), d, 11.0, en='mundo', sal=(-.2, -.1, 1), fija=.85, **k); toca = .045*abs(math.sin(TAU*1.35*(t - 4.75)))*(4.75 < t < 5.9)
    b1 = po(.12, .50, .10, (-.5, -.5, .1), rizo=16); b2 = po(.02, .215, .02, (-.6, -.7, 0), rizo=10); b3 = po(.05, .245 + toca, .02, (-.7, -.6, .1), rizo=14); de = br((0, .34, .42), (0, 0, 1), 11, en='mundo', sal=(-.2, 0, 1), largo=.4)
    I_ = cadena(t, BIG_I, (.2, 1.0, de), (3.35, 3.85, b1), (3.95, 4.35, b2), (4.5, 4.8, b3), (5.95, 6.45, de), (8.5, 9.3, BIG_I))
    p = con(REPOSO, hunde=h, puertas=(pu, pu), baston=cadena(t, REPOSO['baston'], (.5, 1.3, ENTRA['baston']), (8.4, 9.2, REPOSO['baston'])), bigotes=dict(D=cadena(t, BIG_D, (.35, .9, BIG_I), (8.6, 9.3, BIG_D)), I=I_), asoma=(0, pulso(t, 3.25, 3.50, 6.20, 6.50)), parp=(.55, .55), mira=(-14, -10), luces=(1 - sube(t, 1.75, 1.85)*(1 - sube(t, 8.2, 8.3)), 1 - sube(t, 1.95, 2.05)*(1 - sube(t, 8.3, 8.4)), 1 - sube(t, 2.15, 2.25)*(1 - sube(t, 8.4, 8.5)), 1), fatuo=1.0,
        ratito=dict(en=cadena(t, R1, (.75, 1.35, pis), (8.45, 9.2, R1)), cara='muda' if 1.7 < t < 4.3 else 'risa', ojos='cierra' if 4.9 < t < 8.0 else ('abre' if not 2.2 < t < 3.3 else 'cierra'), onda=1 + 0*ti, mira=(9*math.sin(t*46)*ti, -8*ti + 14*pulso(t, 3.4, 3.7, 4.1, 4.3) - 14*pulso(t, 4.9, 5.2, 7.9, 8.2)), arquea=.12*math.sin(t*52)*ti, yergue=-.5*pulso(t, 4.9, 5.2, 7.9, 8.2), tallos=(0, -10*ti)))
    def fx(e):
        a = sube(t, 3.40, 3.62)*(1 - sube(t, 8.1, 8.4)); q = e.punta('I', 10.6); w = sube(t, 4.18, 4.42); x = (q - V(0, .22, 0))*(1 - w) + (RP + V(-.02, .012, -.05))*w; o = {'FxManta': dict(p=x, g=np.array(ry(math.radians(28))) @ giro(x=16*(1 - w), z=14*(1 - w)*math.sin(t*5)), s=1.50*a)} if a > .02 else {}
        for i in range(2): u = (t - 5.0 - .42*i)/1.15; o.update({f'FxCorazon{i}': dict(p=RP + V(.05 - .10*i + .02*math.sin(u*7), .34 + .30*u, .04), g=(0, -14, 0), s=.62*math.sin(math.pi*lim(u))**.6)} if 0 < u < 1 else {})
        for i in range(3): u = (t - 6.95 - .34*i)/1.2; o.update({f'FxZeta{i}': dict(p=RP + V(.06 + .05*u + .03*i, .30 + .32*u, .05), g=(0, -14, 12*math.sin(u*5)), s=.80*math.sin(math.pi*lim(u))**.7)} if 0 < u < 1 else {})
        return o
    return con(p, fx=fx)
buenas_noches.previo = buenas_noches.vuelve = (idle, T_ID)

T_DU = 4.0
def duerme(t):
    """Ronca parado, apoyado en el bastón; Ratito duerme entre sus ojos."""
    w = TAU*t/T_DU; r = .5 - .5*math.cos(w); p = con(REPOSO, cab=(.02, -.115 - .018*(1 - r), .055), cabg=(30 - 5*r, 6, 9), paz=1.0, tallos=((26 - 4*r, 16, .92), (30 - 4*r, 10, .92)), cejas=((-.004, -8), (-.004, -8)), boca=9*r, cach=1 + .12*r, respira=r*1.6, temg=(4 - 1.5*r, 0, 1.5), baston=lug((.360, Yg, .640), (4, 0, 4)), luces=(1, 0, 0, 1), fatuo=.86 + .06*r, ratito=dict(en=lugar('cabeza', tuple(C.HC + V(.0, .152, .030)), (-6, -40, 0), 1.15), ojos='cierra', arquea=.12*r, yergue=-.4, mira=(0, -16), onda=.2))
    fx = {}
    for i in range(3): u = (t/T_DU + i/3) % 1.0; fx[f'FxZeta{i}'] = dict(p=(.20 + .16*u + .03*math.sin(u*9), 1.20 + .55*u, .66), g=(0, -10, 14*math.sin(u*6)), s=1.15*math.sin(math.pi*u)**.7)
    return con(p, fx=fx)

def baila(t):
    """Ganó. Silencio total. Mira a un lado, mira al otro... y cuando cree que nadie lo ve, baila con la campana de Ratito. Hasta que te ve a ti."""
    B_ = .50; t0, t1 = 1.55, 5.05; k = pulso(t, t0, t0 + .25, t1, t1 + .06); w = TAU*(t - t0)/(2*B_); s_ = math.sin(w); c2 = math.cos(2*w); cu = campana(((t - t0) % B_), 0, .20) + campana(((t - t0) % B_), B_, .20)
    a = sec(t, (0, REPOSO), (.30, con(REPOSO, cabg=(0, -34, 0), mira=(-20, 0), parp=(.15, .15))), (.62, con(REPOSO, cabg=(0, -34, 0), mira=(-20, 0), parp=(.15, .15))), (.95, con(REPOSO, cabg=(0, 34, 0), mira=(20, 0), parp=(.15, .15))), (1.25, con(REPOSO, cabg=(0, 34, 0), mira=(20, 0), parp=(.15, .15))), (1.50, REPOSO), (t1, REPOSO), (t1 + .10, con(REPOSO, cab=(0, .06, -.03), cabg=(-6, 0, 0), parp=(-.3, -.3), pup=.60, tallos=((0, -4, 1.4), (0, -4, 1.4)), cejas=((.022, -10), (.022, -10)))), (t1 + .70, con(REPOSO, cab=(0, .05, -.03), cabg=(-5, 0, 0), parp=(-.2, -.2), pup=.70, tallos=((0, -4, 1.3), (0, -4, 1.3)), cejas=((.020, -10), (.020, -10)))), (t1 + 1.05, con(REPOSO, cabg=(-4, 12, 0), mira=(24, 14), parp=(.45, .45), cach=1.16)), (t1 + 1.55, con(REPOSO, cabg=(-4, 12, 0), mira=(24, 14), parp=(.45, .45), cach=1.16)), (t1 + 1.95, REPOSO))
    if k > 0:
        b = con(REPOSO, tem=(.050*s_, .012*c2, 0), temg=(2*c2, 7*s_, -11*s_), pie=dict(curva=20*s_, colac=-18*s_, onda=.3, fase=t*.8, cola=(10 + 10*c2, 26*s_)), cab=(-.085*s_, -.03 + .030*c2, .02), cabg=(6*c2, 16*s_, 13*s_), onda_c=(.030*k, t*1.0), tallos=((6*c2, 12*s_, 1.02), (6*c2, -12*s_, 1.02)), feliz=1.0, cejas=((.012 + .006*c2, -8), (.012 + .006*c2, -8)), boca=7 + 5*c2, baston=lug((.44, Yg + .10 + .10*cu, .62), (10*s_, 0, -16*s_ - 4)), bigotes=dict(I=br((-.40 - .05*s_, .90 + .13*s_, .62), (-.35, .9, .2), 9.0, rizo=30 + 12*s_, eje=(0, 0, -1), sal=(1, .3, .1), fija=.55)), respira=.6)
        a = mezcla(a, b, k)
    q = lugar('templo', tuple(T.en_eje(T.Y_CAMP + .026) + T.dirr(-.55)*.122), np.column_stack([np.cross(T.EJE, T.dirr(-.55)), T.EJE, T.dirr(-.55)]), 1.32); fx = {}
    n = int((t - t0)/B_); fx = une(*[anillo((n - i) % N_ANILLO, t, t0 + B_*(n - i), BELL + V(.05*s_, 0, 0), (.08, .40), .46, (0, -24, 0), .5) for i in range(2) if 0 <= n - i < 7]) if t > t0 else {}
    return con(a, fx=fx, campana=30*math.sin(TAU*(t - t0)/(2*B_))*k, ratito=dict(en=cadena(t, RT_CASA, (.9, 1.45, q), (t1 + 1.0, t1 + 1.6, RT_CASA)), arquea=.9*(.5 - .5*c2)*k, yergue=.8*k, helecho=.5*(1 + s_)*k, cara='grito' if k > .5 else 'risa', ojos='feliz' if k > .3 else 'abre', mira=(18*s_*k, 6*k)))
baila.previo = baila.vuelve = (idle, T_ID)

# ------------------------------------------------------------------------------ reacciones
def golpe(t):
    H_ = con(GUARDIA, cab=(.02, .02, -.13), cabg=(-24, 14, 8), parp=(1, .9), tallos=((-26, 10, .80), (-30, 12, .80)), temg=(-7, 0, 3), boca=14, cejas=((.010, -14), (.010, -14)), cach=.9); p = sec(t, (0, GUARDIA), (.07, H_, 'd'), (.17, H_), (.62, GUARDIA)); return con(p, ratito=dict(helecho=.9*pulso(t, .02, .08, .2, .5), cara='grito' if t < .45 else 'risa'), fx=estalla(0, t, .02, (-.05, .98, .72), .55))
golpe.previo = golpe.vuelve = (guardia, T_GU)
def golpe_fuerte(t):
    """El templo se va para atrás, casi se cae; Ratito queda colgando de la cola."""
    H1 = con(GUARDIA, cab=(.06, .05, -.26), cabg=(-40, 26, 16), parp=(1, 1), tallos=((-50, 20, .7), (-54, 22, .7)), temg=(-24, 4, 6), tem=(0, .03, -.06), boca=24, lengua=.6, pie=dict(alza=30, onda=0), cejas=((.018, -20), (.018, -20)), baston=lug((.46, .82, .46), (-34, 0, -22)), bigotes=dict(I=br((-.42, 1.05, .30), (-.4, .5, -.6), 10, rizo=20))); H2 = con(GUARDIA, cab=(0, -.12, .20), cabg=(24, -6, -4), parp=(.7, .7), temg=(11, 0, -3), tem=(0, -.015, .02), pie=dict(alza=0, achata=.88, onda=0)); p = sec(t, (0, GUARDIA), (.13, H1, 'd'), (.34, H1), (.62, H2, 'a'), (.80, H2), (1.30, GUARDIA)); r = pulso(t, .02, .10, .55, .9)
    return con(p, ratito=dict(helecho=r, cara='grito' if t < .9 else 'muda', yergue=.8*r, mira=(0, 14*r)), fx=une(estalla(0, t, .02, (-.05, 1.0, .72), .80), onda(0, t, .62, 0, .1, 1.0, .4, 'FxOla', alto=.5), terrones(t, .62, (0, .05, .1), 0, 7, .55)))
golpe_fuerte.previo = golpe_fuerte.vuelve = (guardia, T_GU)
T_AT = 1.8
def aturdido(t):
    w = TAU*t/T_AT; p = con(REPOSO, cab=(.055*math.sin(w), -.08 + .015*math.cos(2*w), .03 + .04*math.cos(w)), cabg=(12 + 8*math.cos(w), 10*math.sin(w), 14*math.sin(w)), parp=(-.1, -.1), mareo=1.0, tallos=((14*math.cos(w + .6), 16*math.sin(w), 1.0), (14*math.cos(w + 1.6), -16*math.sin(w + .8), 1.0)), boca=12, lengua=.8, temg=(4*math.cos(w), 0, 6*math.sin(w)), cejas=((.012, -16), (.012, -16)), baston=lug((.44, Yg, .58), (4*math.cos(w), 0, -6 + 5*math.sin(w))), ratito=dict(mira=(24*math.sin(w), 10*math.cos(w)), cara='muda', tallos=((14*math.sin(w), 0), (-14*math.sin(w), 0)))); return con(p, fx={'FxMareo': dict(p=(.055*math.sin(w), 1.54, .54), g=(6, 360*t/T_AT, 0), s=1.0)})
T_ES = 2.0
def escondido(t):
    """Adentro de la concha, con la puerta cerrada. A ratos la entreabre y se ven dos ojos."""
    w = TAU*t/T_ES; e = pulso(t, .55, .72, 1.30, 1.50); return con(ENTRA, hunde=.93 if e > .02 else 1.0, puertas=(26*e, 26*e), parp=(.25, .25), mira=(22*math.sin((t - .9)*7)*e, 0), temg=(.8*math.sin(2*w), 0, .8*math.sin(w)), luces=(1, .35, .35, 1), ratito=dict(en=en_techo(.170, .34, 16, s=1.32), arquea=.3*math.sin(w), cara='muda'))
def espia(t):
    """Entreabre la puerta, saca la cabeza, mira para un lado, para el otro... te ve. ¡Pum! Cierra de un portazo."""
    pu = lambda g: ks(t, (0, 0), (.40, 0), (.85, g, 's'), (2.42, g), (2.62, -5, 'a'), (2.70, 3), (2.78, 0)); e = ks(t, (.62, 0), (1.02, 1, 'd'), (2.38, 1), (2.56, 0, 'a')); mi = ks(t, (.9, 0), (1.12, -26), (1.42, -26), (1.62, 28), (1.90, 28), (2.06, 0)); ve = pulso(t, 2.10, 2.16, 2.40, 2.50); ti = campana(t, 2.68, .10)
    return con(ENTRA, hunde=1.0, espia=e, puertas=(pu(96), pu(58)), cabg=(4 - 10*ve, .55*mi, 0), mira=(mi*.75, 2), parp=(.30 - .62*ve, .30 - .62*ve), pup=1 - .42*ve, cejas=((.004 + .016*ve, 8 - 14*ve),)*2, tallos=((2, -4, 1.0 + .22*ve), (2, -4, 1.0 + .22*ve)), temg=(2.4*ti, 0, 1.4*math.sin(t*40)*ti), luces=(1, .35, .35, 1), fx=une(terrones(t, 2.64, (0, .03, .25), 0, 5, .5), estalla(1, t, 2.63, (0, .30, .42), .30)), ratito=dict(en=en_techo(.170, .34, 16, s=1.32), mira=(0, -12*pulso(t, .7, 1.0, 2.3, 2.5)), yergue=.5*pulso(t, .7, 1.0, 2.6, 3.0), arquea=.8*(.5 - .5*math.cos(TAU*t*5))*(2.85 < t < 3.4), helecho=.6*pulso(t, 2.62, 2.70, 2.85, 3.1), cara='muda' if t < 2.62 else ('grito' if t < 2.85 else 'risa'), ojos='feliz' if t > 2.9 else 'abre'))
espia.previo = espia.vuelve = (escondido, T_ES)
def se_esconde(t): p = con(GUARDIA, hunde=ks(t, (0, 0), (.06, 0), (.40, 1, 's')), puertas=(ks(t, (.26, 118), (.44, -5, 'a'), (.52, 3), (.60, 0)),)*2, baston=cadena(t, GUARDIA['baston'], (.05, .40, ENTRA['baston'])), bigotes=dict(D=cadena(t, BIG_D, (.02, .25, BIG_I))), temg=(float(ks(t, (0, 5), (.12, 5), (.50, 0, 's'))), 0, 0), ratito=dict(helecho=pulso(t, .3, .42, .50, .76), cara='risa' if t < .3 else ('grito' if t < .7 else 'muda'))); return con(p, fx=une(onda(0, t, .40, 0, 0, .9, .4, 'FxOla', alto=.5), terrones(t, .40, (0, .03, .1), 0, 6, .5)))
se_esconde.previo, se_esconde.vuelve = (guardia, T_GU), (escondido, T_ES)
def sale(t): p = con(GUARDIA, hunde=ks(t, (0, 1), (.10, 1), (.62, 0, 'd')), puertas=(ks(t, (0, 0), (.14, 124, 'd'), (.25, 114), (.34, 118)),)*2, baston=cadena(t, ENTRA['baston'], (.35, .75, GUARDIA['baston'])), bigotes=dict(D=cadena(t, BIG_I, (.40, .72, BIG_D))), temg=(float(ks(t, (0, 0), (.15, 0), (.60, 5, 's'))), 0, 0)); return p
sale.previo, sale.vuelve = (escondido, T_ES), (guardia, T_GU)

# ------------------------------------------------------------------------------ despedida
def muerte(t):
    """Se rinde, suspira y se encierra para siempre. Se apagan las ventanas. Ratito toca la puerta; nadie contesta. Y por primera vez en doce años se queda callada:
    le cambia el 0 por el 1. Entonces la puerta se abre apenas, sale un bigote y la hace pasar."""
    H1 = con(GUARDIA, cab=(.03, .03, -.20), cabg=(-30, 14, 10), parp=(1, 1), tallos=((-40, 14, .75), (-44, 16, .75)), temg=(-15, 0, 4), boca=20, cejas=((.014, -18), (.014, -18)), pie=dict(alza=12, onda=0)); H2 = con(REPOSO, cab=(0, -.10, .05), cabg=(22, 0, 5), parp=(.80, .80), bajo=(.4, .4), tallos=((22, 14, .86), (26, 16, .82)), cejas=((-.002, -22), (-.002, -22)), mira=(0, -8), temg=(4, 0, 2), baston=lug((.42, Yg, .60), (0, 0, 2))); H3 = con(H2, cab=(0, -.045, .03), cabg=(6, -16, 0), parp=(.45, .45), mira=(-22, 0), cejas=((.006, -20), (.006, -20)))
    p = sec(t, (0, GUARDIA), (.12, H1, 'd'), (.30, H1), (.75, H2), (1.15, H2), (1.45, H3), (1.95, H3), (2.2, H2))
    h = ks(t, (0, 0), (2.10, 0), (3.25, 1, 's'), (8.05, 1), (8.30, .86), (9.6, .86), (9.95, 1)); pu = ks(t, (2.95, 118), (3.35, -5, 'a'), (3.46, 3), (3.58, 0), (7.95, 0), (8.30, 50, 'd'), (9.65, 50), (10.05, -3, 'a'), (10.15, 0)); ba = cadena(t, p['baston'], (2.5, 2.95, lug((.47, Yg + .02, .47), (-9, 0, -7))), (3.35, 3.75, lug((.66, .10, .40), (-20, 0, -84))))
    R1 = en_techo(.170, .34, 16, s=1.32); LE = lugar('mundo', tuple(V(*(LC_ + LN_*.10)) * V(1, 0, 1)), np.column_stack([np.cross(Y, uni(-LN_*V(1, 0, 1))), Y, uni(-LN_*V(1, 0, 1))]), 1.45); PU = lugar('mundo', (-.02, 0, .46), ry(math.radians(182)), 1.45); PU2 = lugar('mundo', (-.02, 0, .66), ry(math.radians(196)), 1.45)
    to = lambda a: 1.0*campana(t, a, .10); toc = max(to(4.55), to(4.85)); I_ = cadena(t, p['bigotes']['I'], (2.1, 2.7, br((0, .34, .42), (0, 0, 1), 11, en='mundo', sal=(-.2, 0, 1), largo=.4)), (8.25, 8.65, br((-.100, .36 + .05*math.sin((t - 8.6)*9)*(8.6 < t < 9.3), .60), (-.25, .3, .9), 9.5, en='mundo', rizo=20 + 22*math.sin((t - 8.6)*9)*(8.6 < t < 9.3), eje=(1, 0, 0), sal=(-.2, .2, 1), fija=.9)), (9.35, 9.75, br((0, .30, .30), (0, 0, 1), 11, en='mundo', sal=(-.2, 0, 1), largo=.4)))
    rt = cadena(t, R1, (3.55, 4.25, PU2), (4.30, 4.50, PU), (5.05, 5.35, PU2), (5.75, 6.35, LE), (7.25, 7.85, PU2), (9.25, 9.80, lugar('mundo', (0, .07, -.02), ry(math.radians(180)), .85)))
    tri = 3.6 < t < 8.35; p = con(p, hunde=h, puertas=(pu, pu), baston=ba, bigotes=dict(I=I_, D=cadena(t, p['bigotes']['D'], (2.2, 2.7, BIG_I))), cifra=(0, 1, sube(t, 6.62, 7.02)), asoma=(0, pulso(t, 8.20, 8.45, 9.50, 9.80)), luces=(1 - sube(t, 3.55, 3.65)*(1 - sube(t, 9.95, 10.05)), 1 - sube(t, 3.85, 3.95), 1 - sube(t, 4.10, 4.20), 1), fatuo=1 - .75*sube(t, 3.4, 4.2), suelto=None,
        ratito=dict(en=rt, mira=(0, (18 if 4.3 < t < 5.4 else 4) - 20*pulso(t, 5.0, 5.3, 5.7, 6.0) + 16*pulso(t, 6.3, 6.5, 7.1, 7.3) + 20*pulso(t, 8.3, 8.6, 9.2, 9.4)), yergue=.85*toc + .95*pulso(t, 6.35, 6.6, 7.05, 7.3) + .5*pulso(t, 8.3, 8.6, 9.2, 9.4) - .35*pulso(t, 5.1, 5.4, 5.7, 6.0), arquea=.9*(.5 - .5*math.cos(TAU*t*2.6))*((3.55 < t < 4.3) or (5.75 < t < 6.35) or (7.25 < t < 7.85) or (9.25 < t < 9.8)), cara='grito' if t < .5 else ('muda' if tri else 'risa'), ojos='feliz' if t > 8.45 else 'abre', onda=.35 if tri else 1.0, tam=1 - sube(t, 9.70, 9.80), helecho=pulso(t, .02, .1, .3, .8) + .9*pulso(t, 8.38, 8.5, 8.9, 9.3), tallos=(10*pulso(t, 3.7, 4.0, 8.2, 8.4), 10*pulso(t, 3.7, 4.0, 8.2, 8.4))))
    fx = une(estalla(0, t, .02, (-.05, 1.0, .72), .80), onda(0, t, 3.12, 0, -.1, 1.05, .5, 'FxOla', alto=.5), terrones(t, 3.12, (0, .03, -.05), 0, 8, .55)); s_ = lambda a, b: {f'FxGotita{0}': dict(p=(0, 0, 0), s=.002)}
    for i in range(2): u = (t - 8.55 - .35*i)/1.1; fx.update({f'FxCorazon{i}': dict(p=V(-.02 + .07*(1 - 2*i), .42 + .34*u, .58), g=(0, -20, 0), s=.70*math.sin(math.pi*lim(u))**.6)} if 0 < u < 1 else {})
    return con(p, fx=fx)
muerte.previo = (guardia, T_GU)

CLIPS = [('Idle_loop', T_ID, idle), ('Guardia_loop', T_GU, guardia), ('Caminar_loop', T_CA, caminar), ('Deslizar_loop', T_DE, deslizar), ('Te_vio', 2.90, te_vio), ('Contador', 7.55, contador), ('Toma_te', 6.0, toma_te), ('Buenas_noches', 9.6, buenas_noches), ('Duerme_loop', T_DU, duerme), ('Baila', 7.2, baila),
         ('Golpe', .70, golpe), ('Golpe_fuerte', 1.40, golpe_fuerte), ('Aturdido_loop', T_AT, aturdido), ('Se_esconde', .80, se_esconde), ('Escondido_loop', T_ES, escondido), ('Espia', 3.5, espia), ('Sale', .90, sale), ('Muerte', 10.6, muerte)]
_G = {}
def todos():
    try: import caracol_ataques as AT; return CLIPS + AT.CLIPS
    except ImportError: return CLIPS
def _llave(n):
    """Archivo donde queda guardado un clip ya horneado: cambia si cambia su función, el actor, los efectos o el modelo."""
    import hashlib, inspect, tempfile
    aqui = os.path.dirname(os.path.abspath(__file__)); h = hashlib.md5(); f = next(q[2] for q in todos() if q[0] == n); h.update(inspect.getsource(f).encode()); h.update(inspect.getsource(sys.modules['caracol_ataques'].pelea).encode() if 'caracol_ataques' in sys.modules else b''); h.update(repr([getattr(f, a, None) and getattr(f, a)[1] for a in ('previo', 'vuelve')]).encode())
    for a in ('caracol_actor.py', 'caracol.py', 'caracol_formas.py', 'caracol_templo.py', 'caracol_fx.py', 'blando.py', 'caracol_arcos.json'): h.update(open(os.path.join(aqui, a), 'rb').read())
    return os.path.join(tempfile.gettempdir(), 'caracol_horneado', f'{n}_{h.hexdigest()[:12]}.pkl')
def _uno(n):
    m, res = _G['m'], _G['res']; nom, T_, f = next(q for q in todos() if q[0] == n); return hornear(m, res, nom, T_, f)
def animar(m, solo=None, procesos=2):
    a = Actor(m); _G['m'], _G['res'] = m, Resortes(a); L = sorted([q for q in todos() if solo is None or q[0] in solo], key=lambda q: -q[1]); L = [q[0] for q in L]
    R, faltan = [], []
    for n in L:          # lo que no cambió no se vuelve a hornear (borrar la carpeta caracol_horneado del temporal si se tocó una función compartida)
        f_ = _llave(n); (R.append(pickle.load(open(f_, 'rb'))) if os.path.exists(f_) else faltan.append(n))
    if procesos > 1 and len(faltan) > 1:
        with mp.get_context('fork').Pool(procesos) as p: N_ = p.map(_uno, faltan, 1)
    else: N_ = [_uno(n) for n in faltan]
    for r in N_: f_ = _llave(r[0]); os.makedirs(os.path.dirname(f_), exist_ok=True); pickle.dump(r, open(f_ + '.tmp', 'wb')); os.replace(f_ + '.tmp', f_)
    R += N_
    o = [q[0] for q in todos()]; [guardar_clip(m, r) for r in sorted(R, key=lambda r: o.index(r[0]))]
