"""Qué hace el Armadillo caballero cuando no pelea: reposos, gracias, marchas, reacciones y la despedida. Los ataques están en armadillo_ataques.py.

Los chistes que se repiten: la visera se le cierra sola (¡CLANC!); la lengua se le va hacia Miga y ella le muestra el juramento; es un caballero sin caballo, así que lo lleva ella.
Se cierran en la muerte: la lengua llega hasta Miga... y él mismo se cierra la visera. Cumplió su palabra hasta el final.

    python3 herramientas/armadillo.py salida.glb Idle_loop,Te_vio      arma el modelo solo con esos clips
"""
from armadillo_actor import *
from armadillo_actor import _entera, _lista
from armadillo_fx import *
import multiprocessing as mp, os, pickle, sys

HC = C.HC
# ------------------------------------------------------------------------------ posturas de base
T_ID, T_GU = 6.0, 1.6
PARADA = lugar('mundo', (.800, .605, .360), (0, 0, 0))          # la lanza, apoyada en el piso a su derecha
def lan(p, d, f=(-1, 0, 0), en='cuerpo'): return lugar(en, p, ejes(d, f))          # la lanza acostada: empuñadura en p, punta hacia d; el pendón cuelga
def mi(x, z, gy=0.0, y=0.0, **k): return dict(en=lugar('mundo', (x, y, z), (0, gy, 0)), **k)
E_BAJO = mano((-.640, .800, .400), 'cuerpo', (.52, -.10, .72), (.72, 0, -.60), (-1, -.4, -.3), .75)          # el escudo, en descanso
E_GU = mano((-.36, 1.02, .56), 'cuerpo', (.90, .12, .25), (.20, 0, -1), (-1, -.5, .1), .8)                    # adelante, cubriéndose
E_ALTO = mano((-.60, 1.50, .32), 'cuerpo', (.30, .80, .50), (.55, 0, -.80), (-1, -.3, -.2), .8)               # arriba
PEGO = agarra('D', .02, 24, codo=(1, -.1, -.6))                 # la mano en la lanza parada
COUCH = agarra('D', .0, 6, codo=(1, -.5, -.9))                  # la mano en la lanza acostada, bajo el brazo
M0_ = (-.94, .70, 14)                                           # el puesto de Miga en reposo
REPOSO = con(None, cab=(-3, -6, 0), pecho=(-3, 0, 0), parp=(.24, .28), cejas=((.004, 2), (.008, -4)), bigote=(4, 6), lanza=PARADA, manos=dict(D=PEGO, I=E_BAJO), miga=mi(*M0_, cab=(-4, -8, 0), brazos=dict(D=(.02, -.10, .06), I=(-.02, -.10, .06))))
M1_ = (-1.02, .02, 0)                                           # y en guardia
GUARDIA = con(None, cad=(0, -.07, -.02), cadg=(10, 0, 0), panza=(4, 8, 0), pecho=(6, 10, 0), cab=(4, -2, 0), cabp=(0, 0, .03), parp=(.10, .10), bajo=(.40, .40), ceno=(18, 18), cejas=((-.004, 14), (-.004, 14)), bigote=(12, 10), pies=dict(D=pie(.06, 0, -.22, talon=14, giro=26), I=pie(-.05, 0, .22, giro=-6)), cola=(24, 0, 18, 0),
              lanza=lan((.47, .98, .26), (.05, .40, 1)), manos=dict(D=COUCH, I=E_GU), miga=mi(*M1_, parp=(.22, .22), cejas=(-.004, 12), cab=(-2, 0, 0), brazos=dict(D=(.05, .02, .12), I=(-.05, .02, .12))))
MONTADO = con(None, raiz=(0, .145, -.06), falda=88.0, cadg=(4, 0, 0), panza=(8, 0, 0), pecho=(12, 0, 0), cab=(2, 0, 0), cabp=(0, 0, .04), parp=(.10, .10), bajo=(.40, .40), ceno=(16, 16), cejas=((-.004, 12), (-.004, 12)), cola=(44, 0, 34, 0), pies=dict(D=pata(.02, .275, -.36, talon=74, punta=-30, rod=(.5, .2)), I=pata(-.02, .245, -.40, talon=78, punta=-30, rod=(.5, .2))),
              lanza=lan((.47, 1.00, .20), (-.16, -.03, 1)), manos=dict(D=agarra('D', .0, 6, codo=(1, -.4, -1)), I=mano((-.50, 1.06, .50), 'cuerpo', (.86, .12, .35), (.30, 0, -1), (-1, -.5, .1), .8)),
              miga=mi(0, .10, 0, alto=.045, incl=(2, 0, 0), cab=(-2, 0, 0), parp=(.34, .34), cejas=(-.003, 14), antenas=((44, 20), (44, 20)), brazos=dict(D=(.095, .350, -.08), I=(-.095, .350, -.08))))
E_SOLO = lugar('mundo', (1.06, .37, .26), ejes((.0, 1, -.30), (.10, .3, 1)))          # el escudo, apoyado contra la lanza
LIBRE = dict(D=mano((.60, .78, .26), 'cuerpo', (.05, -.95, .30), None, (1, 0, -.5), .15), I=mano((-.60, .78, .26), 'cuerpo', (-.05, -.95, .30), None, (-1, 0, -.5), .15))          # brazos colgando
def late(t, T_, p, b=1.0, n=2):
    """Respiración: la barriga se llena, el pecho sube, la cabeza acompaña."""
    w = TAU*n*t/T_; return con(p, respira=.5 + .5*math.sin(w), cad=tuple(np.asarray(p['cad'], float) + V(0, .008*math.sin(w - .4)*b, 0)), pecho=tuple(np.asarray(p['pecho'], float) + V(-1.6*math.sin(w)*b, 0, 0)), cab=tuple(np.asarray(p['cab'], float) + V(1.2*math.sin(w - .8)*b, 0, .6*math.sin(w/n)*b)))
def guino(t, *K, c=.07, a=.13): return max([0.0] + [pulso(t, k - c, k, k + .03, k + .03 + a) for k in K])
def con_parp(p, k): a, b = p['parp']; return con(p, parp=(a + (1 - a)*k, b + (1 - b)*k))
def mano_de(p, *K):
    """Reemplaza algunas manos con peso: mano_de(p, ('D', w, mano(...)), ...)."""
    M = dict(p['manos'])
    for i, w, h in K: M[i] = mezcla(M[i], h, lim(w))
    return con(p, manos=M)
def con_miga(p, **k): return con(p, miga=k)
def ruta(t, *K):
    """Miga caminando de un puesto a otro: K = (segundo, (x, z, rumbo)). Devuelve su lugar y las patas al trote mientras se mueve."""
    if t <= K[0][0]: x = K[0][1]; v = 0.0
    elif t >= K[-1][0]: x = K[-1][1]; v = 0.0
    else:
        i = 0
        while K[i + 1][0] <= t: i += 1
        u = suave((t - K[i][0])/(K[i + 1][0] - K[i][0])); a, b = K[i][1], K[i + 1][1]; x = tuple(p*(1 - u) + q*u for p, q in zip(a, b)); v = min(1.0, math.hypot(b[0] - a[0], b[1] - a[1])/max(.05, K[i + 1][0] - K[i][0])/1.2)*min(1, 4*u*(1 - u)*2.2)
    P = pasitos(t*4.2, .085*v, .050*v) if v > .03 else {}; return dict(en=lugar('mundo', (x[0], 0, x[1]), (0, x[2], 0)), patas=P)
def clanc(t, *K):
    """La visera cae sola: baja acelerando, rebota y queda. K = segundos en que choca; abre=[(desde, hasta)] la vuelve a subir."""
    v = 0.0
    for t0, t1 in K: v = max(v, float(ks(t, (t0 - .10, 0), (t0, 1, 'a'), (t0 + .06, .86, 'd'), (t0 + .13, 1, 'a'), (t1, 1), (t1 + .16, -.05, 'd'), (t1 + .30, 0)))) if t < t1 + .32 else v
    return v
def tiembla(t, a=1.0, f=23.0): return a*math.sin(TAU*f*t*.5)
def pasos_en(t, t0, t1, n=4, alto=.05):
    """Pisoteo para girar en el lugar: cuánto levanta cada pie."""
    if not t0 < t < t1: return dict(D=0.0, I=0.0)
    f = (t - t0)/(t1 - t0)*n; k = f % 1; s = int(f) % 2; return dict(D=alto*math.sin(math.pi*k)*(s == 0), I=alto*math.sin(math.pi*k)*(s == 1))
def gira(p, y, L=None):
    """Todo él, con los pies, gira en el lugar (rumbo y); L = lo que levanta cada pie."""
    F_ = {**PIES0, **p['pies']}; L = L or dict(D=0, I=0); return con(p, girar=(p['girar'][0], p['girar'][1] + y, p['girar'][2]), eje=(0, .70, 0), pies={l: [(w, dict(q, en='suelo' if q['en'] == 'mundo' else q['en'], p=tuple(np.asarray(q['p'], float) + V(0, L[l], 0)))) for w, q in _lista(F_[l])] for l in 'DI'})

def idle(t):
    """La visera se le va bajando de a poquito; la levanta de un soplido y hace como si nada. Miga ya ni mira."""
    v = float(ks(t, (1.15, 0), (1.22, .17, 'a'), (1.85, .17), (1.92, .36, 'a'), (2.55, .36), (2.62, .60, 'a'), (3.24, .60), (3.36, -.10, 'd'), (3.62, 0))); so = pulso(t, 3.16, 3.29, 3.42, 3.62); su = pulso(t, 1.25, 1.5, 3.1, 3.5); as_ = pulso(t, 2.80, 3.08, 3.14, 3.30); di = pulso(t, 3.70, 3.95, 5.2, 5.7)
    p = con(REPOSO, visera=v, cab=(-3 - 5*as_ - 3*di + 2*so, -6 + 5*di, 0), mira=(4*di, 24*su), cejas=((.004 + .014*su, 2 - 10*su), (.008 + .014*su - .004*di, -4 - 6*su + 6*di)), parp=(.24 - .10*su + .22*di, .28 - .10*su + .22*di), boca=7*so, bigote=(4 + 34*so + 6*di + 5*math.sin(t*60)*so, 6 + 20*so + 8*di), pecho=(-3 - 5*as_ + 3*so, 0, 0), nariz=(0, 6*so), orejas=((-8*su, 6*so), (-8*su, 6*so)), hombros=(.4*as_, .4*as_))
    k = pulso(t, 2.05, 2.35, 3.0, 3.35); to = [pulso(t, a, a + .06, a + .09, a + .16) for a in (4.35, 4.62, 4.89)]; sus = pulso(t, 3.35, 3.6, 3.8, 4.2); p = con_miga(p, cab=(-4 - 20*k + 8*sus, -8 + 34*k, 4*k), parp=(.40 + .12*k + .25*sus,)*2, mira=(10*k, 12*k), alto=-.012*sus, patas={('D', 1): (0, .020*max(to), .014*max(to))}, antenas=((-12*sus, 6*sus), (-12*sus, 6*sus)))
    return late(t, T_ID, con_parp(p, guino(t, .70, 4.05, 5.45)), n=2)
def guardia(t):
    """Los pies firmes, la punta de la lanza dibujando un ochito. Miga, puños arriba."""
    w = TAU*t/T_GU; s, c = math.sin(w), math.cos(w); b = lambda k: .030*math.sin(w*2 + k); return con(GUARDIA, cad=(0, -.075 + .018*s, -.02 + .012*c), pecho=(6 + 1.5*c, 10 + 1.5*s, 0), cab=(4 - 1.2*c, -2 - 1.5*s, 0), respira=.5 + .5*s, lanza=lan((.47, .98 + .012*s, .26 + .012*c), (.05 + .030*math.sin(w), .40 + .022*math.sin(2*w), 1)), manos=dict(I=dict(E_GU, p=(-.36, 1.02 + .014*c, .56))), miga=dict(alto=.010*math.sin(w*2), brazos=dict(D=(.05, .02 + b(0), .12), I=(-.05, .02 + b(math.pi), .12)), antenas=((6*s, 0), (6*s, 0))))
guardia_f = guardia
PELEA = (guardia, T_GU); QUIETO_ = (idle, T_ID)
def desde(pre, fin):
    def f(g): g.previo, g.vuelve = pre, fin; return g
    return f

def caminar(t):
    """Marcha de desfile: rodillas arriba, lanza al hombro. Miga da cuatro pasitos por cada uno suyo."""
    f = t/1.2; w = TAU*f
    def pi(fa):
        u = (f + fa) % 1
        if u < .56: k = u/.56; return (0, .23 - .46*k), 0.0, (-10*(1 - k/.12) if k < .12 else (46*((k - .62)/.38)**1.4 if k > .62 else 0))
        k = (u - .56)/.44; return (0, -.23 + .46*suave(k)), .17*math.sin(math.pi*k)**.9, 46*(1 - k)**1.5 - 10*suave(lim((k - .7)/.3))
    F_ = {}
    for l, fa in (('D', 0.0), ('I', .5)): (x, z), y, ta = pi(fa); F_[l] = pie(0, y, z, talon=ta, giro=8*LAD[l], punta=0 if ta < 6 else -ta*.5, rod=(.1, .2*(y > .02)))
    b = abs(math.sin(w - .5)); s = math.sin(w); return con(None, cad=(.022*math.cos(w), -.035 + .040*b, 0), cadg=(2, -9*s, 3*math.cos(w)), panza=(0, 6*s, -2*math.cos(w)), pecho=(-6, 9*s, 0), cab=(-4 + 2*math.cos(2*w), 0, 2*math.cos(w)), parp=(.42, .42), cejas=((.006, 0), (.006, 0)), bigote=(10, 8), pies=F_, cola=(8, 9*math.sin(w + .6), 6, 0),
        lanza=lugar('pecho', (.40, 1.10, .36), ejes((.12, .95, -.62), (1, 0, 0))), manos=dict(D=agarra('D', .0, -60, codo=(1, -.9, -.2)), I=mano((-.62, .86 + .02*b, .34 + .10*s), 'cuerpo', (.30, -.35, .85), (.90, 0, -.35), (-1, -.4, -.3), .75)), miga=mi(-.98, .52, 0, alto=.010*abs(math.sin(w*4)), cab=(-4, 0, 3*math.sin(w*4)), patas=pasitos(f*4, .10, .045), antenas=((8*math.sin(w*4), 4), (-8*math.sin(w*4), 4)), brazos=dict(D=(.045, -.06 + .02*math.sin(w*4), .06), I=(-.045, -.06 - .02*math.sin(w*4), .06))))
def correr(t):
    """Él no corre: un caballero cabalga."""
    f = t/.70; w = TAU*f*2; s, c = math.sin(w), math.cos(w); y = .032*abs(math.sin(w*.5 + .4))**.8; return con(MONTADO, raiz=(0, .150 + y, -.06), cadg=(4 + 3*c, 0, 0), pecho=(12 - 4*s, 0, 0), cab=(2 + 3*s, 0, 0), lanza=lan((.47, 1.00 + .5*y, .20), (-.16, .02 + .035*c, 1)), viento=(0, 0, -5.5), orejas=((30 + 6*s, 0), (30 - 6*s, 0)), bigote=(-8 + 6*s, -6), cola=(44 + 5*c, 3*math.sin(w*.5), 34, 0), miga=dict(en=lugar('mundo', (0, y*.8, .10), (0, 0, 0)), incl=(2 + 3*c, 0, 0), patas=pasitos(f*2, .24, .085), cab=(-2 - 3*c, 0, 0)))

@desde(QUIETO_, PELEA)
def te_vio(t):
    """«¡Alto ahí!»... ¡CLANC! Se le cierra la visera, reta a una columna, y Miga lo gira hasta que apunte bien."""
    c1, c2 = 1.04, 2.98; v = clanc(t, (c1, c2)); y = float(ks(t, (1.18, 0), (1.62, -74, 's'), (2.10, -74), (2.34, -40, 'd'), (2.52, -40), (2.80, 0, 'd'), (9, 0))); L = {l: pasos_en(t, 1.18, 1.62, 3)[l] + pasos_en(t, 2.10, 2.36, 2, .035)[l] + pasos_en(t, 2.52, 2.82, 2, .035)[l] for l in 'DI'}
    OJO = con(REPOSO, cab=(-8, 0, 0), parp=(-.25, -.25), pup=.75, cejas=((.024, -6), (.024, -6)), orejas=((-14, 0), (-14, 0)), bigote=(22, 14), cad=(0, .02, -.02), pecho=(-6, 0, 0))
    ALTO = con(REPOSO, cad=(0, -.01, .04), cadg=(4, 14, 0), panza=(0, 10, 0), pecho=(-6, 18, 0), cab=(-6, -20, 0), boca=17, parp=(.12, .12), ceno=(14, 14), cejas=((.004, 10), (.004, 10)), bigote=(16, 12), pies=dict(D=pie(.03, 0, .24, giro=8), I=pie(-.05, 0, -.12, giro=-24)), lanza=lan((.36, 1.20, .52), (-.12, .16, 1)), manos=dict(D=agarra('D', .0, 0, codo=(1, -.4, -.4)), I=mano((-.62, .96, .16), 'cuerpo', (.10, .10, 1), (.95, 0, .1), (-1, -.4, -.4), .75)), cola=(18, 0, 10, 0))
    CIE = con(ALTO, cab=(2, -8, 0), boca=4, cad=(0, -.03, .02), pecho=(2, 14, 0))
    p = sec(t, (0, REPOSO), (.16, REPOSO), (.30, OJO, 'd'), (.50, OJO), (.72, con(ALTO, lanza=lan((.36, 1.34, .30), (-.05, .55, 1)), boca=6)), (.90, ALTO, 'r'), (c1 + .02, ALTO), (c1 + .14, CIE, 'd'), (1.62, con(ALTO, boca=6)), (1.72, con(ALTO, boca=18)), (2.06, con(ALTO, boca=14)), (2.36, CIE), (2.82, con(CIE, boca=0)), (3.10, con(GUARDIA, cab=(-4, -4, 0), parp=(.02, .02))), (3.60, GUARDIA)); p = gira(p, y, L); k = pulso(t, 1.90, 2.06, 2.66, 2.86)
    e1, e2 = pulso(t, 2.06, 2.16, 2.30, 2.40), pulso(t, 2.48, 2.58, 2.74, 2.86); R_ = ruta(t, (.0, M0_), (1.35, M0_), (1.95, (-.66, -.36, 40)), (2.30, (-.62, -.30, 32)), (2.55, (-.70, -.20, 20)), (2.86, (-.66, -.12, 10)), (3.35, M1_)); sus = pulso(t, 1.12, 1.24, 1.42, 1.60)
    no = math.sin(TAU*(t - 3.0)/.30)*pulso(t, 2.92, 3.0, 3.2, 3.3); m_ = {**R_, 'cab': (-4 - 14*sus + 6*k, -8 + 26*sus + 6*no, 0), 'parp': (.40 + .45*sus,)*2, 'cejas': (-.003*k, 12*k), 'incl': (10*(e1 + e2), 0, 0), 'brazos': dict(D=tuple(V(.02, -.10, .06)*(1 - k) + V(.030, .14, .15 + .05*(e1 + e2))*k), I=tuple(V(-.02, -.10, .06)*(1 - k) + V(-.030, .14, .15 + .05*(e1 + e2))*k))}
    if t > 3.1: q = sube(t, 3.1, 3.5); m_['brazos'] = dict(D=tuple(V(.02, -.10, .06)*(1 - q) + V(.05, .02, .12)*q), I=tuple(V(-.02, -.10, .06)*(1 - q) + V(-.05, .02, .12)*q)); m_['parp'] = (.40 - .18*q,)*2
    return con(p, visera=v, bigote=tuple(np.asarray(p['bigote'], float) + V(1, .6, 0)[:2]*14*campana(t, c1 + .05, .12)), cab=tuple(np.asarray(p['cab'], float) + V(7*campana(t, c1 + .03, .10), 0, 0)), miga=m_, fx=une(aparece('FxExclama', t, .22, .62, _sobre_cabeza(p, y, .62), (0, -38, 0), 1.0), palabra('FxClanc', t, c1, c1 + .55, _delante(0, (-.42, 2.05, .62)), .62, (0, -36, 0), .008), aparece('FxPregunta', t, 1.78, 2.20, _sobre_cabeza(p, y, .62), (0, -38, 0), 1.0)))
def _sobre_cabeza(p, y=0.0, h=.55, x=0.0): R_ = ry(math.radians(y)); return tuple(np.asarray(p['raiz'], float) + R_ @ (HC + V(x, h, -.02)))
def _delante(y, q): return tuple(ry(math.radians(y)) @ V(*q))

@desde(QUIETO_, QUIETO_)
def reverencia(t):
    """Una reverencia de libro. En lo más hondo, ¡CLANC! Y la pluma le hace cosquillas a Miga."""
    c1, c2 = 1.22, 3.05; v = clanc(t, (c1, c2)); ac = campana(t, 2.02, .16)
    TOMA = con(REPOSO, cab=(-12, 0, 0), pecho=(-10, 0, 0), cad=(0, .02, 0), parp=(.40, .40), bigote=(14, 10), manos=dict(I=mano((-.70, 1.12, .20), 'cuerpo', (-.10, .70, .60), (.90, 0, -.2), (-1, -.4, -.3), .75)))
    HONDO = con(REPOSO, cad=(0, -.13, -.20), cadg=(30, 0, 0), panza=(12, 0, 0), pecho=(18, 0, 0), cab=(46, 10, 0), cabp=(0, 0, .05), parp=(.95, .95), cejas=((.006, -6), (.006, -6)), bigote=(2, 4), cola=(56, 0, 14, 0), pies=dict(D=pie(.02, 0, .26, giro=6), I=pie(-.04, 0, -.26, talon=26, giro=-20)), lanza=lugar('mundo', (.900, .605, .360), (0, 0, -4)), manos=dict(D=agarra('D', .26, 24, codo=(1, -.1, -.6)), I=mano((-.86, .70, .10), 'mundo', (-.75, -.10, .55), (.45, .1, -.8), (-1, .2, -.5), .6)))
    p = sec(t, (0, REPOSO), (.42, TOMA, 'd'), (.56, TOMA), (1.12, HONDO), (c1 + .03, con(HONDO, cab=(52, 10, 0))), (c1 + .20, HONDO), (1.92, HONDO), (2.06, con(HONDO, cad=(0, -.05, -.16), cab=(20, 6, 0), orejas=((-16, 0), (-16, 0)), bigote=(34, 20)), 'd'), (2.30, con(HONDO, cad=(0, -.10, -.18), cab=(34, 8, 0))), (2.42, HONDO), (2.95, con(REPOSO, cab=(-2, 0, 0), manos=dict(D=mano((.18, 1.86, .60), 'cuerpo', (-.20, .80, -.45), (-.2, -.4, -1), (1, -.6, .2), .35, 0.0)))), (3.06, con(REPOSO, cab=(-6, 0, 0), manos=dict(D=mano((.16, 1.98, .54), 'cuerpo', (-.15, .85, -.5), (-.2, -.4, -1), (1, -.6, .2), .35, 0.0)))), (3.30, con(REPOSO, cab=(-5, -4, 0), parp=(.36, .36), manos=dict(D=mano((.24, 1.56, .72), 'cuerpo', (-.55, .55, .15), (-.7, 0, -.7), (1, -.6, .1), .5, .2)))), (3.62, con(REPOSO, cab=(-5, -4, 0), bigote=(20, 34), parp=(.36, .36), manos=dict(D=mano((.27, 1.64, .70), 'cuerpo', (-.45, .75, .15), (-.7, 0, -.7), (1, -.6, .1), .6, .3)))), (4.20, REPOSO))
    co = pulso(t, 1.40, 1.55, 1.95, 2.0); m_ = dict(cab=(-4 + 6*co - 26*sube(t, 1.75, 1.95)*(1 - sube(t, 1.97, 2.01)) + 34*ac, -8 - 10*co, 5*math.sin(t*26)*co), parp=(.40 + .30*co + .6*sube(t, 1.8, 1.95)*(1 - sube(t, 2.05, 2.15)),)*2, cejas=(.008*co, -8*co), boca='grito' if 1.99 < t < 2.14 else ('habla' if 1.78 < t < 1.99 else 'seria'), ojos='cierra' if 1.86 < t < 2.12 else 'abre', antenas=((-20*co + 40*ac, 0), (-20*co + 40*ac, 0)), incl=(12*ac, 0, 0), en=lugar('mundo', (-.94, .10*campana(t, 2.08, .10), .70 - .05*sube(t, 2.0, 2.06) + .05*sube(t, 2.5, 2.9)), (0, 14, 0)))
    return con(p, visera=v, miga=m_, cab=tuple(np.asarray(p['cab'], float) + V(6*campana(t, c1 + .03, .10), 0, 0)), pluma=10*pulso(t, .8, 1.1, 1.95, 2.02) - 14*campana(t, 2.08, .14), fx=une(palabra('FxClanc', t, c1, c1 + .55, (-.30, 1.30, 1.30), .62, (0, -30, 0), .008), *[aparece(f'FxBrillo{i}', t, 3.66 + .10*i, 3.96 + .10*i, V(.10 - .06*i, 1.60 + .05*i, .86), (0, -20, 40*t), .5) for i in range(2)]))

@desde(QUIETO_, QUIETO_)
def la_lengua(t):
    """Huele algo rico. La lengua se le va sola hasta Miga; ella, sin darse vuelta, abre el juramento. Él la recoge a dos manos y sonríe."""
    A_ = (-.10, 1.30, -20); R_ = ruta(t, (0, M0_), (.10, M0_), (.80, A_), (4.35, A_), (5.02, M0_)); k = float(ks(t, (1.50, 0), (1.95, .34, 's'), (2.08, .28, 's'), (2.55, .72, 's'), (2.66, .66), (2.96, 1.0, 's'), (3.40, 1.0), (3.62, .78, 'd'), (3.72, .78), (3.90, .52, 'd'), (4.00, .52), (4.18, .24, 'd'), (4.26, .24), (4.42, .0, 'd'))); ju = float(ks(t, (3.06, 0), (3.24, 1, 'r'), (4.36, 1), (4.52, 0)))
    MIRA = con(REPOSO, cab=(20, -4, 0), cabp=(0, 0, .03), mira=(-2, -16), parp=(.10, .10), ceno=(-6, -6), cejas=((.014, -10), (.014, -10)), pecho=(4, 0, 0), bigote=(6, 8)); HUELE = con(MIRA, cab=(24, -4, 0), cabp=(0, 0, .09), parp=(.62, .62), nariz=(0, 10)); BABA = con(MIRA, cab=(17, -4, 0), cabp=(0, 0, .05), pup=1.28, boca=15, parp=(.02, .02), cejas=((.022, -14), (.022, -14)))
    HORR = con(REPOSO, cab=(10, -4, 0), cad=(0, -.02, -.08), pecho=(-6, 0, 0), parp=(-.35, -.35), pup=.55, abre=1.12, boca=22, cejas=((.028, -18), (.028, -18)), bigote=(34, 22), orejas=((-12, 20), (-12, 20)), mira=(-2, -14)); GR = lambda l, s: agarra(l, s, 90 if l == 'D' else -90, en='lengua', al_reves=True, r=.02, codo=(LAD[l], -.3, -.3))
    TIRA = lambda q: con(HORR, cab=(8 - 10*q, -4 + 6*q, 6*q), boca=16, aprieta=.9, manos=dict(D=GR('D', .06 - .10*q), I=GR('I', -.04 + .10*q)), pecho=(-6 - 6*q, 6*q, 0)); SON = con(REPOSO, cab=(2, -2, 0), feliz=1.0, boca=5, cejas=((.016, -14), (.016, -14)), bigote=(16, 20), hombros=(.9, .9), orejas=((14, 18), (14, 18)))
    AZ = lugar('mundo', (.86, .37, .54), ejes((.0, 1, -.30), (.10, .3, 1))); p = sec(t, (0, REPOSO), (.60, REPOSO), (.86, MIRA), (1.05, HUELE), (1.16, con(HUELE, cabp=(0, 0, .06))), (1.30, HUELE), (1.52, BABA), (2.96, con(BABA, cab=(20, -4, 0), cabp=(0, 0, .09))), (3.20, con(BABA, cab=(20, -4, 0), cabp=(0, 0, .09))), (3.32, HORR, 'd'), (3.46, HORR), (3.56, TIRA(0.0)), (3.66, TIRA(1.0)), (3.76, TIRA(0.0)), (3.92, TIRA(1.0)), (4.02, TIRA(0.0)), (4.20, TIRA(1.0)), (4.30, con(TIRA(0.0), boca=8)), (4.52, SON, 'r'), (4.90, SON), (5.40, REPOSO)); su = pulso(t, 3.34, 3.50, 4.40, 4.72)
    p = con(p, escudo=cadena(t, lugar('brazo'), (3.30, 3.52, AZ), (4.42, 4.70, lugar('brazo')))); ta = campana(t, 2.98, .10)
    m_ = {**R_, 'cab': (-4 + 10*ta, 0 - 10*pulso(t, 3.0, 3.12, 4.2, 4.4), 0), 'parp': (.40 + .20*pulso(t, 3.0, 3.1, 4.2, 4.4),)*2, 'cejas': (-.004*sube(t, 3.0, 3.1)*(1 - sube(t, 4.3, 4.6)), 14*sube(t, 3.0, 3.1)*(1 - sube(t, 4.3, 4.6))), 'brazos': dict(D=tuple(V(.02, -.10, .06)), I=tuple(V(-.02, -.10, .06)))}
    if .02 < ju: m_['brazos'] = dict(D=[(1 - min(1, ju*1.5), (.02, -.10, .06)), (min(1, ju*1.5), lugar('jura', (-.20, .0, 0)))], I=[(1 - min(1, ju*1.5), (-.02, -.10, .06)), (min(1, ju*1.5), lugar('jura', (.20, .0, 0)))])
    return con(p, lame=dict(a=lugar('micabeza', (.015, .150, -.075)), k=k, sube=.06, onda=.10*pulso(t, 1.5, 1.8, 2.8, 2.95), mano=1) if k > .02 else None, lengua=.5*pulso(t, 1.40, 1.52, 1.54, 1.60), jura=dict(en=lugar('miga', (0, .86, -.12), (12, 180, 0), .84), abre=ju) if ju > .01 else None, miga=m_, nariz=(6*math.sin(t*30)*pulso(t, .95, 1.0, 1.35, 1.42), p['nariz'][1]),
        fx=une(*[aparece(f'FxGotita{i}', t, 3.36 + .1*i, 3.86 + .1*i, V((-.34, .36, -.40)[i], 1.92 + .10*i, .20), (0, 0, (24, -24, 40)[i]), 1.4) for i in range(3)], *[aparece(f'FxCorazon{i}', t, 1.60 + .35*i, 2.45 + .35*i, V(-.16 + .30*i, 2.06 + .30*lim((t - 1.6 - .35*i)/.8), .34), (0, -20, 10*math.sin(t*5 + i)), .8) for i in range(2)]))

@desde(QUIETO_, QUIETO_)
def pule(t):
    """El escudo de espejo: una ceja, la otra, el bigote... y se guiña un ojo a sí mismo. Miga le lustra la rodillera y se mira en ella."""
    ESP = lugar('cuerpo', (-.40, 1.02, .92), ejes((-.10, .70, .72), (.30, .66, -.62))); ma = lambda p, d, n, pu=.2, c=(1, -.6, .1): mano(p, 'cuerpo', d, n, c, pu, .1)
    VE = con(REPOSO, cad=(0, -.02, .02), cab=(16, -14, 0), cabp=(0, 0, .02), mira=(-6, -12), parp=(.16, .16), escudo=ESP, manos=dict(D=PEGO, I=mano((-.16, .02, -.13), 'escudo', (.75, .5, .1), (0, 0, 1), (-1, -.6, -.2), .8)))
    C1 = con(VE, cab=(14, -6, 6), cejas=((.022, -10), (-.004, 10)), manos=dict(D=ma((.36, 1.72, .56), (-.75, .55, -.1), (-.4, 0, -1)))); C2 = con(VE, cab=(14, -26, -6), cejas=((-.004, 10), (.022, -10)), manos=dict(D=ma((.30, 1.70, .62), (-.85, .45, -.1), (-.4, 0, -1))))
    BI = lambda k: con(VE, cab=(8, -14, -4*k), bigote=(12 + 10*k, 14 + 34*k), parp=(.34, .34), manos=dict(D=ma((.27 + .03*k, 1.52 + .05*k, .78), (-.62, .60 + .2*k, .10), (-.7, 0, -.6), .55)), cejas=((.010, -4), (.010, -4)))
    GU_ = con(VE, cab=(6, -18, 9), parp=(1.0, .10), cejas=((-.002, 10), (.018, -6)), boca=7, bigote=(18, 30), manos=dict(D=ma((.40, 1.36, .74), (-.35, .85, .1), (-.5, 0, -.8), .8, (1, -.7, -.1))))
    p = sec(t, (0, REPOSO), (.50, VE), (.80, VE), (1.02, C1, 'd'), (1.42, C1), (1.62, C2, 'd'), (2.00, C2), (2.20, BI(0)), (2.42, BI(1), 'r'), (2.58, BI(0)), (2.80, BI(1), 'r'), (3.06, BI(.6)), (3.24, GU_, 'r'), (3.78, GU_), (4.20, con(REPOSO, cab=(-8, -8, 0), pecho=(-8, 0, 0), parp=(.4, .4), bigote=(14, 18))), (4.80, REPOSO)); fr = pulso(t, .70, .95, 2.9, 3.1)
    p = con(p, escudo=cadena(t, lugar('brazo'), (.10, .50, ESP), (3.86, 4.20, lugar('brazo')))); R_ = ruta(t, (0, M0_), (.10, M0_), (.62, (-.42, .72, 160)), (3.92, (-.42, .72, 160)), (4.55, M0_)); w = t*17; mi_ = pulso(t, 3.10, 3.25, 3.75, 3.90)
    fro = V(.02 + .035*math.sin(w), .175 + .030*math.cos(w), .130); m_ = {**R_, 'cab': (-16*fr + 0*mi_ - 10*mi_, -8 + 8*fr + 14*mi_*math.sin(t*9), 3*math.sin(w)*fr + 8*mi_), 'parp': (.40 + .05*fr - .15*mi_,)*2, 'brazos': dict(D=tuple((V(.02, -.10, .06)*(1 - fr) + fro*fr)*(1 - mi_) + V(.055, .19, .015)*mi_), I=tuple(V(-.02, -.10, .06)*(1 - fr) + V(-.02, .05, .12)*fr)), 'cejas': (.006*mi_, -4*mi_)}
    tr = lugar('miga', (0, 0, 0))
    def fx(a):
        o = {}
        if fr > .05 or mi_ > .02:
            W, x = a.W['MiManoD'], a.pos['MiManoD']; o['FxTrapo'] = dict(p=x + V(0, .045, 0), g=ry(math.radians(160)) @ rz(.4*math.sin(w)), s=max(.002, .62*max(fr, mi_)))
        for i in range(2): o.update(aparece(f'FxBrillo{i}', t, 3.30 + .14*i, 3.68 + .14*i, a.pos['Bigote' + 'DI'[i] + '1'] + V(0, .05, .06), (0, -20, 60*t), .55))
        o.update(aparece('FxBrillo2', t, 3.12, 3.48, a.pos['RodillaI'] + V(-.05, .10, .10), (0, -30, 60*t), .5)); return o
    return con(p, miga=m_, fx=fx)

@desde(QUIETO_, QUIETO_)
def aceite(t):
    """Quiere lucirse con un gran saludo y se le traba el codo a la mitad. Una gota de aceite, y el brazo da dos vueltas solo."""
    tr, go, su_ = .62, 2.62, 2.74; MED = con(REPOSO, cab=(-10, 8, 0), pecho=(-8, 0, 0), parp=(.30, .30), bigote=(14, 10), boca=8, manos=dict(D=mano((.86, 1.62, .34), 'cuerpo', (.45, .75, .45), (-.6, .3, .5), (.7, -.2, -.8), .1)))
    te = tiembla(t, 1.0)*pulso(t, tr + .30, tr + .5, go - .1, go) + tiembla(t, 1.6)*campana(t, tr + .06, .14); TRA = con(MED, cab=(-6, 4, 0), parp=(-.10, -.10), pup=.72, boca=0, cejas=((.020, -14), (.020, -14)), bigote=(8, 6), mira=(20, 8)); AY = con(TRA, mira=(-22, -20), cab=(-2, 0, 3), boca=5, cejas=((.024, -20), (.024, -20)))
    AL = con(REPOSO, cab=(-8, 0, 6), feliz=1.0, boca=12, cejas=((.014, -10), (.014, -10)), bigote=(12, 16), pecho=(-6, 0, 0)); an = float(ks(t, (su_, 0), (su_ + .62, 720, 'd'), (su_ + .86, 720))); a0 = math.radians(55 - an); H_ = V(.46, 1.24, .12); Lr = .54; gi = H_ + V(.18, Lr*math.sin(a0), Lr*math.cos(a0)*.9 + .08)
    MOL = mano(tuple(gi), 'cuerpo', tuple(uni(gi - H_)), (-1, 0, .1), (1, 0, 0), .1)
    p = sec(t, (0, REPOSO), (.30, con(REPOSO, cab=(-4, 2, 0), pecho=(-4, 0, 0))), (tr, MED, 'l'), (tr + .06, con(MED, pecho=(-12, 6, 4), cab=(-14, 10, 4)), 'd'), (tr + .22, TRA), (1.40, TRA), (1.62, AY), (go, AY), (go + .10, con(AY, mira=(20, 8), parp=(-.2, -.2))), (su_ + .02, con(TRA, boca=10)), (su_ + .22, AL), (3.95, AL), (4.60, REPOSO)); q = pulso(t, su_ - .02, su_ + .02, su_ + .66, su_ + .92)
    p = mano_de(p, ('D', q, MOL)); p = con(p, cab=tuple(np.asarray(p['cab'], float) + V(0, 0, .5*te)), pecho=tuple(np.asarray(p['pecho'], float) + V(0, .8*te, .4*te)))
    if te: M = dict(p['manos']); M['D'] = mano_mueve(M['D'], (.010*te, .008*te, 0)); p = con(p, manos=M)
    A_ = (.94, .98, -165); R_ = ruta(t, (0, M0_), (1.02, M0_), (1.62, (-.10, 1.16, 90)), (2.12, A_), (3.02, A_), (3.55, (-.10, 1.16, -90)), (4.25, M0_)); al = pulso(t, 2.08, 2.26, 2.72, 2.96); lle = pulso(t, 1.05, 1.2, 3.6, 3.9)
    m_ = {**R_, 'cab': (-4 - 30*al, 0, 0), 'parp': (.42,)*2, 'brazos': dict(D=tuple(V(.030, -.03, .13)*(1 - al) + V(.030, .23, .10)*al), I=tuple(V(-.030, -.03, .13)*(1 - al) + V(-.030, .23, .10)*al)) if lle > .05 else dict(D=(.02, -.10, .06), I=(-.02, -.10, .06)), 'alto': .02*al}
    def fx(a):
        o = {}; x = (a.pos['MiManoD'] + a.pos['MiManoI'])/2; Rm = a.F['miga'][0]
        if lle > .02: o['FxAceitera'] = dict(p=x + V(0, .035, 0), g=Rm @ rx(math.radians(-16*al + 22*campana(t, 2.36, .14))), s=lle*.95)
        c = a.pos['AntebrazoD']; b = x + Rm @ V(0, .11, .10); u = (t - 2.36)/(go - 2.36)
        if 0 <= u < 1: o['FxAceite'] = dict(p=salto_(b, c, u, .35), g=(0, 0, 0), s=1.3)
        o.update(estalla(5, t, go, c, .28, .20)); o.update(aparece('FxNic', t, tr, tr + .60, c + V(.74, .30, .16), (0, -6, 8), 1.0)); [o.update(aparece(f'FxGotita{i}', t, 1.0 + .5*i, 1.55 + .5*i, a.pos['Cabeza'] + V((-.30, .30)[i % 2], .42 - .08*lim((t - 1.0 - .5*i)*2), .20), (0, 0, (24, -24)[i % 2]), 1.3)) for i in range(3)]; return o
    return con(p, miga=m_, fx=fx)
def mano_mueve(M, d): return [(w, dict(q, p=tuple(np.asarray(q['p'], float) + np.asarray(d, float)))) for w, q in _lista(M)]

@desde(QUIETO_, QUIETO_)
def susto(t):
    """Una hoja se le posa en la nariz. Los armadillos de verdad, cuando se asustan, saltan derecho para arriba; él además se cierra en el aire. ¡BONC!"""
    ho, sa, ca, r2 = .95, 1.86, 2.52, 2.86; n_ = HC + V(0, -.10, .54)
    BIZ = con(REPOSO, cab=(2, -4, 0), mira=((-26, -10), (26, -10)), parp=(-.05, -.05), cejas=((.020, -12), (.020, -12)), bigote=(6, 6)); GRI = con(BIZ, mira=(0, 0), pup=.45, abre=1.14, boca=22, parp=(-.35, -.35), cejas=((.030, -14), (.030, -14)), bigote=(48, 30), orejas=((-16, 6), (-16, 6)), cad=(0, .03, 0))
    AG = con(GRI, cad=(0, -.20, -.02), cadg=(14, 0, 0), pecho=(6, 0, 0), aplasta=.92); VU = con(GRI, cad=(0, .05, 0), aplasta=1.06, pies=dict(D=pata(-.04, -.10, .02, 44, 10), I=pata(.04, -.10, .02, 44, 10)), manos=dict(D=mano((.70, 1.60, .20), 'cuerpo', (.6, .8, .1), None, (1, 0, -.4), .0), I=mano((-.70, 1.60, .20), 'cuerpo', (-.6, .8, .1), None, (-1, 0, -.4), .0)))
    p = sec(t, (0, REPOSO), (.86, REPOSO), (ho + .05, con(BIZ, cab=(5, -4, 0)), 'd'), (1.62, BIZ), (1.70, con(GRI, manos=dict(D=mano((.74, 1.10, .34), 'cuerpo', (.5, .3, .6), None, (1, -.2, -.4), .1))), 'd'), (1.78, con(AG, manos=dict(D=mano((.76, 1.20, .30), 'cuerpo', (.5, .5, .5), None, (1, -.1, -.4), .1)))), (sa + .04, VU, 'd'), (2.10, con(VU, cadg=(20, 0, 0), panza=(16, 0, 0), pecho=(22, 0, 0))), (3.10, con(REPOSO, cad=(0, -.10, 0), cab=(12, -20, 0), parp=(-.1, -.1), pup=.7, cejas=((.018, -14), (.018, -14)), manos=LIBRE)), (3.42, con(REPOSO, cab=(6, -24, 0), parp=(.1, .1), cejas=((.012, -12), (.012, -12)), manos=LIBRE)), (3.80, con(REPOSO, cab=(-8, 0, 0), parp=(.42, .42), bigote=(12, 10))), (4.30, REPOSO))
    b = float(ks(t, (sa + .10, 0), (2.18, 1, 's'), (r2 + .04, 1), (3.12, 0, 's'))); u = lim((t - sa)/(ca - sa)); u2 = lim((t - ca)/(r2 - ca)); y = 4*1.15*u*(1 - u) + 4*.17*u2*(1 - u2); w = sube(t, 2.0, 2.2)*(1 - sube(t, 2.90, 3.12)); bam = 9*math.sin((t - r2)*13)*math.exp(-3*(t - r2)) if t > r2 else 0
    p = con(p, bola=b, raiz=(0, y - (CO[1] - RC)*w, 0), girar=(-20*u*w + bam*w + 20*u*w*u2, 0, 0), eje=tuple(CO), escudo=cadena(t, lugar('brazo'), (1.72, 1.94, E_SOLO), (3.42, 3.76, lugar('brazo'))))
    M = con_miga(p, cab=(-4 - 26*pulso(t, 1.80, 1.98, 2.36, 2.52), -8 + 40*pulso(t, 1.0, 1.3, 1.6, 1.7), 0), parp=(.40 - .30*pulso(t, 1.8, 1.9, 2.4, 2.7),)*2, **ruta(t, (0, M0_), (2.90, M0_), (3.18, (-.56, .86, 60)), (3.86, (-.56, .86, 60)), (4.24, M0_)))
    mu = pulso(t, 3.10, 3.24, 3.62, 3.80); M = con_miga(M, brazos=dict(D=tuple(V(.02, -.10, .06)*(1 - mu) + V(.020, .24, .11)*mu), I=(-.02, -.10, .06)), cab=tuple(np.asarray(M['miga']['cab'], float) + V(-24*mu, 0, 0)))
    def fx(a):
        o = {}
        if t < 1.70: q = lim(t/ho); x = V(.30*math.sin(q*7.5)*(1 - q), 1.0*(1 - q)**.9, .12*math.cos(q*6)*(1 - q)); o['FxHoja'] = dict(p=a.pos['Nariz'] + V(0, .038, .012) + x, g=(20*math.sin(q*9)*(1 - q), 120*q, 34*math.sin(q*7.5 + 1)*(1 - q)), s=1.25)
        elif t < 3.86: x0 = V(-.02, 1.60, .70); q = lim((t - 1.70)/1.22); x = V(-.30*q + .12*math.sin(q*9), 1.58*(1 - q) + .02, .70 + .20*q); k = sube(t, 3.12, 3.22); xm = a.pos['MiManoD'] + V(0, .035, 0); o['FxHoja'] = dict(p=x*(1 - k) + xm*k, g=(24*math.sin(q*8)*(1 - q), 120 + 160*q, 30*math.sin(q*9)*(1 - q)), s=1.25*(1 - sube(t, 3.66, 3.84)) + .002)
        o.update(aparece('FxExclama', t, 1.70, 2.0, a.pos['Cabeza'] + V(0, .95, 0), (0, -30, 0), 1.1)); o.update(onda(0, t, ca, 0, 0, 1.0, .40, 'FxOla', alto=.6)); o.update(terrones(t, ca, (0, .05, 0), 0, 8, .7)); o.update(palabra('FxBonc', t, ca, ca + .5, (-.35, 1.55, .5), .56, (0, -30, 0), .010)); return o
    return con(M, fx=fx)

@desde(QUIETO_, QUIETO_)
def nombra_a_miga(t):
    """La arma caballera, con toda la ceremonia. La lanza pesa seis veces lo que ella. (Es la única vez que sonríe, y dura poco.)"""
    A_ = (0.0, 1.62, 180); R_ = ruta(t, (0, M0_), (.10, M0_), (.85, A_), (4.62, A_), (5.42, M0_)); T1, T2 = 1.62, 2.46
    def LZ(x, y, z): b = V(.40, 1.30, .22); d = uni(V(x, y, z) - b); return lan(tuple(V(x, y, z) - d*2.02), tuple(d))          # la punta queda en (x, y, z)
    SOL = con(REPOSO, cab=(-2, 0, 0), pecho=(-8, 0, 0), parp=(.46, .46), cejas=((.010, 0), (.010, 0)), bigote=(12, 10), lanza=LZ(.0, 1.35, 1.80), manos=dict(D=agarra('D', .0, 0, codo=(1, -.4, -.5)), I=mano((-.60, .90, .36), 'cuerpo', (.55, .0, .70), (.70, 0, -.60), (-1, -.4, -.3), .75))); h = lambda x, y, **k: con(SOL, lanza=LZ(x, y, 1.70), cab=(12, 0, 0), mira=(0, -10), pecho=(-2, 0, 0), **k)
    OR = con(REPOSO, cab=(8, 0, 6), pecho=(-12, 0, 0), parp=(.30, .30), agua=1.0, cejas=((.020, -18), (.020, -18)), bigote=(16, 14), boca=4, manos=dict(D=PEGO, I=mano((-.20, 1.10, .46), 'cuerpo', (.85, .30, -.05), (.2, 0, -1), (-1, -.6, .1), .1)))
    p = sec(t, (0, REPOSO), (.55, con(SOL, lanza=LZ(.30, 2.6, 1.10))), (1.10, SOL), (T1 - .30, h(.12, .98)), (T1, h(.10, .47), 'a'), (T1 + .30, h(.10, .43)), (2.02, h(.0, 1.02)), (T2 - .22, h(-.10, .92)), (T2, h(-.10, .43), 'a'), (T2 + .40, h(-.10, .36)), (3.10, con(SOL, lanza=LZ(.30, 2.3, 1.2))), (3.52, con(REPOSO, cab=(8, 0, 0))), (3.78, OR), (4.70, OR), (5.00, con(REPOSO, cab=(-6, 0, 0), parp=(.3, .3))), (5.60, REPOSO))
    hu = .055*pulso(t, T1 - .01, T1 + .05, 1.80, 1.98) + .150*pulso(t, T2 - .01, T2 + .06, 2.86, 2.98); re = .06*campana(t, 3.06, .12); ar = pulso(t, .95, 1.15, 2.95, 3.05); ale = pulso(t, 3.62, 3.74, 4.30, 4.42); me = sube(t, 3.10, 3.22)
    ab = min(1, hu/.15); m_ = {**R_, 'alto': -.045*ar - hu*.75 + re, 'cab': (18*ar + 14*me*(1 - ale)*(1 - sube(t, 4.5, 4.6)) - 14*ale, 0, 0), 'parp': (.55*ar + .40*(1 - ar) - .1*ab,)*2, 'ojos': 'feliz' if ale > .5 else ('cierra' if ab > .6 else 'abre'), 'boca': 'risa' if ale > .5 else 'seria', 'antenas': ((50*ab - 20*re/.06, 30*ab),)*2, 'cejas': (-.004*ab, 10*ab)}
    if ar > .02 and 'patas' in m_ and not m_['patas']: m_['patas'] = {(l, k): (LAD[l]*(.05*ab), 0, (.03 if k == 1 else -.03)*ab) for l in 'DI' for k in (1, 2)}
    m_['brazos'] = dict(D=(.045, -.10 + .03*ale, .05 - .02*ar), I=(-.045, -.10 + .03*ale, .05 - .02*ar))
    def fx(a):
        R, o, e = a.F['miga']; Wc, pc = a.W['MiCuerpo'], a.pos['MiCuerpo']; q = {}
        if me > .02: q['FxMedalla'] = dict(p=pc + Wc @ V(0, .012, .094), g=Wc, s=.95*FORMA['r'](me)*(1 - sube(t, 4.9, 5.1)) + .002)
        q.update(aparece('FxCorazon0', t, 3.74, 4.40, o + V(0, .66 + .10*lim((t - 3.74)/.6), 0), (0, -20, 8*math.sin(t*6)), .9)); [q.update(aparece(f'FxBrillo{i}', t, 3.18 + .12*i, 3.56 + .12*i, pc + V((-.12, .10, .0)[i], (.10, .16, -.02)[i], -.16), (0, -20, 70*t), .5)) for i in range(3)]
        q.update(estalla(0, t, T1, o + V(.10, .45, 0), .22)); q.update(estalla(1, t, T2, o + V(-.10, .40, 0), .34)); q.update(onda(0, t, T2, o[0], o[2], .45, .35, 'FxOla', alto=.35)); return q
    return con(p, miga=m_, fx=fx)

@desde(QUIETO_, QUIETO_)
def ensalada(t):
    """Desde el juramento, lechuga. Le pone sal... y la mano se le va, se le va, hasta que está salando a Miga."""
    A_ = (-.12, 1.06, 180); R_ = ruta(t, (0, M0_), (.05, M0_), (.62, A_), (5.02, A_), (5.62, M0_)); PL = V(-.12, .86, .98); AZ = lugar('mundo', (.86, .37, .54), ejes((.0, 1, -.30), (.10, .3, 1)))
    G = lambda p, d=(-.35, -.75, .55), pu=.45: mano(p, 'cuerpo', d, (-.8, 0, -.5), (1, -.5, -.3), pu, .5); S_ = lambda p, d=(.55, -.25, .75), pu=.75: mano(p, 'cuerpo', d, (.6, 0, -.8), (-1, -.4, -.2), pu)
    BA = con(REPOSO, cad=(0, -.03, -.02), cab=(18, 2, 0), mira=(0, -14), parp=(.30, .30), cejas=((.010, -10), (.010, -10)), bigote=(-6, -4), manos=dict(D=PEGO, I=S_((-.46, .92, .56)))); TO = con(BA, manos=dict(D=G((.12, 1.02, .90)))); LL = con(BA, cab=(6, 6, 0), boca=16, manos=dict(D=G((.16, 1.36, .86), (-.7, .1, .5), .5)))
    MA = con(BA, cab=(8, 4, 0), parp=(.52, .52), mira=(8, 4), cejas=((.014, -20), (.014, -20)), bigote=(-14, -10), manos=dict(D=G((.30, 1.08, .74), (-.5, .2, .6), .3))); SA = lambda x, k=0.0, **q: con(BA, cab=(16, -4, 0), manos=dict(D=PEGO, I=S_((x, 1.24 + .05*k, .80), (.45, -.35, .8))), **q)
    PI_ = con(SA(-.20), cab=(6, -8, 0), feliz=1.0, boca=5, cejas=((.018, -16), (.018, -16)), bigote=(14, 18), hombros=(.9, .9))
    p = sec(t, (0, REPOSO), (.62, BA), (.92, TO), (1.02, TO), (1.32, LL), (1.42, con(LL, boca=2)), (1.62, MA), (2.42, MA), (2.58, con(MA, mira=(-14, -18), parp=(.2, .2), cab=(16, -4, 0), cejas=((.018, -8), (-.002, 6)))), (2.80, con(MA, mira=(-14, -18), parp=(.2, .2), cab=(16, -4, 0), cejas=((.018, -8), (-.002, 6)))), (3.10, SA(-.24)), (3.62, SA(-.22)), (3.90, SA(-.12, mira=(-4, -20), parp=(.1, .1), cejas=((.020, -8), (.020, -8)))), (4.42, SA(-.10, mira=(-4, -20), parp=(.05, .05), boca=8, cejas=((.022, -8), (.022, -8)))), (4.52, con(SA(-.10), parp=(-.3, -.3), pup=.6, cab=(14, -4, 0))), (4.74, PI_, 'r'), (5.14, PI_), (5.60, REPOSO))
    ma = 5*math.sin(t*16)*pulso(t, 1.44, 1.50, 2.36, 2.46); sh = pulso(t, 3.08, 3.14, 3.56, 3.62) + pulso(t, 3.92, 3.98, 4.38, 4.42); k = math.sin(t*30)*sh; p = con(p, boca=p['boca'] + 6*abs(ma)/5 if 1.44 < t < 2.46 else p['boca'], nariz=(ma*.5, 0), escudo=cadena(t, lugar('brazo'), (.10, .45, AZ), (5.10, 5.45, lugar('brazo'))))
    if sh > .02: M = dict(p['manos']); M['I'] = mano_mueve(M['I'], (0, .040*k, .010*k)); p = con(p, manos=M)
    w = sube(t, 2.70, 2.98)*(1 - sube(t, 5.02, 5.30)); p = con(p, salero=[(1 - w, lugar('Cinto', B.PSAL, (0, 0, 0))), (w, lugar('I', (0, -.29, .02), (0, -150, 180), 1.35))] if .001 < w else None)
    mi_ = pulso(t, 4.30, 4.42, 4.95, 5.05); su = pulso(t, .60, .80, 5.0, 5.15); m_ = {**R_, 'cab': (-10*su - 22*mi_, 0, 0), 'parp': (.40 + .16*mi_,)*2, 'mira': (0, 18*mi_), 'cejas': (-.003*mi_, 14*mi_), 'brazos': dict(D=[(1 - su + .001, (.02, -.10, .06)), (su + .001, (.085, .245, .10))], I=[(1 - su + .001, (-.02, -.10, .06)), (su + .001, (-.085, .245, .10))])}
    def fx(a):
        q = {}; x = (a.pos['MiManoD'] + a.pos['MiManoI'])/2; R = a.F['miga'][0]; c = x + V(0, .055, 0)
        if su > .02: q['FxPlato'] = dict(p=c, g=R, s=.80*su); n = 0 if t < 1.0 else 1; q[f'FxLechuga{n}'] = dict(p=c + V(0, .005, 0), g=(0, 40, 0), s=.95*su)
        if 1.0 <= t < 1.46: q['FxLechuga2'] = dict(p=a.F['D'][1] + V(0, .02, .05), g=(-30, 0, 20), s=.8*(1 - sube(t, 1.36, 1.46)) + .002)
        if t > 3.95: g_ = .9*sube(t, 3.95, 4.4)*(1 - sube(t, 5.05, 5.12)); W, y = a.W['MiCabeza'], a.pos['MiCabeza']; q['FxSal'] = dict(p=y + W @ V(0, .245, .0), g=W, s=max(.002, g_))
        q.update(aparece('FxGotita0', t, 4.50, 5.0, a.pos['Cabeza'] + V(-.30, .40, .20), (0, 0, 24), 1.4)); return q
    return con(p, miga=m_, fx=fx)

# ------------------------------------------------------------------------------ de espaldas, como una tortuga
def volcado(g=-82.0, z=0.0, x=0.0, r=0.0): return dict(raiz=(x, RC - CO[1], z), girar=(g, r, 0), eje=tuple(CO))          # apoyado en el caparazón: g = cuánto se inclina (se hamaca)
PANZA = con(None, **volcado(), cadg=(8, 0, 0), panza=(6, 0, 0), pecho=(6, 0, 0), cab=(40, 0, 0), cabp=(0, 0, .02), cola=(-50, 20, -10, 0), pies=dict(D=pata(.04, .30, .30, talon=20, punta=8, rod=(.4, 0)), I=pata(-.06, .24, .34, talon=28, punta=8, rod=(.5, 0))),
            manos=dict(D=mano((.62, 1.10, .46), 'cuerpo', (.40, .30, .85), None, (1, -.4, .2), .15), I=mano((-.62, 1.10, .46), 'cuerpo', (-.40, .30, .85), None, (-1, -.4, .2), .15)))
def duerme(t):
    """Dieciséis horas al día. De espaldas en su propio caparazón, que hace de hamaca, con Miga arriba subiendo y bajando."""
    w = TAU*t/3.0; s = math.sin(w); in_ = .5 + .5*s; ex = .5 - .5*math.sin(w + .5); ha = 2.4*math.sin(TAU*t/6.0)
    p = con(PANZA, **volcado(-80 + ha), cab=(44 - 3*s, -10, 0), paz=1.0, boca=5 + 7*ex, lengua=.75*ex, cejas=((.006 + .006*in_, -10), (.006 + .006*in_, -10)), bigote=(-6 + 16*ex*math.sin(t*34)*.30 + 10*ex, 6 + 10*ex), orejas=((-6, 20), (10, 6 + 12*campana(t, 4.2, .16))), cola=(-50, 26 + 4*s, -10, 0), respira=in_*1.6, panza=(6 - 2*in_, 0, 0), pluma=3,
            lanza=lugar('mundo', (1.12, .055, -.30), ejes((.10, 0, 1), (1, 0, 0))), escudo=lugar('mundo', (.94, .36, -.85), ejes((-.1, 1, -.35), (-.25, .3, 1))), manos=dict(D=mano((.300, .960, .470 + .012*in_), 'cuerpo', (-.92, .10, .05), (.05, 0, -1), (1, -.4, .4), .1), I=mano((-.62, .74, .20), 'cuerpo', (-.35, -.80, .30), None, (-1, 0, 0), .15)),
            miga=dict(en=lugar('cuerpo', (.0, .800, .462 + .016*in_), ejes((0, .10, 1), (0, 1, -.1))), alto=-.060, cab=(16 + 3*s, 10, 6), ojos='cierra', antenas=((-20 + 4*s, 20), (-10, 26)), brazos=dict(D=(.06, -.11, .06), I=(-.06, -.11, .06)), patas={('D', 1): (.02, .02, .02), ('I', 1): (-.02, .02, .02), ('D', 2): (.02, .02, 0), ('I', 2): (-.02, .02, 0)}))
    def fx(a):
        o = {}; b = a.pos['Nariz']
        for i in range(3): u = ((t/3.0 + i/3 + .55) % 1); e = math.sin(math.pi*min(1, u*1.05))*(.55 + .75*u); o[f'FxZeta{i}'] = dict(p=b + V(.10 + .30*u, .16 + .62*u, .05) + V(.05*math.sin(u*9), 0, 0), g=(0, -30, 14*math.sin(u*7)), s=max(.002, e))
        return o
    return con(p, fx=fx)

ENCAB = con(MONTADO, raiz=(0, .215, -.10), girar=(-14, 0, 0), eje=(0, 0, 0), pecho=(-4, 0, 0), cab=(6, 0, 0), parp=(.24, .24), lanza=lan((.62, 1.52, .30), (.10, 1, .42), (-1, 0, .1)), manos=dict(D=agarra('D', .0, 20, codo=(1, -.2, -.5))), miga=dict(en=lugar('mundo', (0, .02, .10), (-22, 0, 0)), cab=(14, 0, 0), alto=.060))
@desde(QUIETO_, QUIETO_)
def victoria(t):
    """Una estatua ecuestre, con todo. Miga la sostiene. ¡CLANC!"""
    c1, c2 = 3.18, 4.34; v = clanc(t, (c1, c2)); SU = con(REPOSO, cad=(0, -.14, -.02), cadg=(12, 0, 0), pecho=(10, 0, 0), cab=(10, 0, 0), parp=(.5, .5), lanza=lan((.62, .92, .30), (.05, .9, .3), (-1, 0, .1)), manos=dict(D=agarra('D', 0, 20, codo=(1, -.3, -.6))))
    AR = con(REPOSO, cad=(0, .04, 0), pecho=(-14, 0, 0), cab=(-16, 0, 0), boca=20, parp=(.10, .10), ceno=(10, 10), cejas=((.006, 8), (.006, 8)), bigote=(22, 18), lanza=lan((.58, 1.72, .22), (.06, 1, .10), (-1, 0, .1)), manos=dict(D=agarra('D', 0, 20, codo=(1, -.2, -.4)), I=E_ALTO), orejas=((-10, 0), (-10, 0)))
    p = sec(t, (0, REPOSO), (.32, SU), (.56, AR, 'r'), (1.10, con(AR, boca=15)), (1.34, con(AR, boca=2, cad=(0, -.03, 0), cab=(-6, 0, 0))), (1.72, con(MONTADO, visera=0), 'r'), (1.92, con(MONTADO, visera=0, raiz=(0, .10, -.06))), (2.30, ENCAB, 'd'), (c1, ENCAB), (3.95, ENCAB), (4.24, con(MONTADO, parp=(.3, .3))), (4.52, con(REPOSO, cad=(0, -.10, 0), manos=dict(D=agarra('D', .3, 24, codo=(1, -.1, -.6))))), (5.20, REPOSO))
    R_ = ruta(t, (0, M0_), (.80, M0_), (1.30, (0, .10, 0)), (4.36, (0, .10, 0)), (5.00, M0_)); su = pulso(t, 1.36, 1.62, 4.26, 4.44); en = pulso(t, 2.02, 2.32, 3.96, 4.20); pa = math.sin(t*13)
    m_ = dict(mezcla(dict(MI0, **dict(REPOSO['miga'], **R_)), dict(MI0, **MONTADO['miga']), su)); m_ = mezcla(m_, dict(MI0, **dict(MONTADO['miga'], en=lugar('mundo', (0, .02, .10), (-22, 0, 0)), cab=(16, 0, 0), alto=.060, patas={('D', 1): (0, .10 + .035*pa, .05), ('I', 1): (0, .10 - .035*pa, .05), ('D', 2): (0, -.055, .03), ('I', 2): (0, -.055, .03)})), en); m_['cab'] = tuple(np.asarray(m_['cab'], float) + V(-16*pulso(t, c1 + .10, c1 + .28, 3.7, 3.9), 0, 0))
    return con(p, visera=v, miga=m_, boca=p['boca'], cab=tuple(np.asarray(p['cab'], float) + V(6*campana(t, c1 + .03, .10), 0, 0)), viento=(0, .2, -2.0*en), fx=une(palabra('FxHonor', t, .58, 1.42, (-.10, 2.75, .30), .58, (0, -24, 0), .008), palabra('FxClanc', t, c1, c1 + .55, (-.42, 2.42, .70), .62, (0, -30, 0), .008), *[aparece(f'FxBrillo{i}', t, 2.34 + .22*i, 2.78 + .22*i, V((.95, -.55, .30)[i], (3.1, 2.2, 2.7)[i], .2), (0, -20, 60*t), .8) for i in range(3)], *[anillo(i, t, 2.30 + .14*i, (0, 1.9, -.4), (.3, 1.15), .7, (0, -20, 0), .45) for i in range(2)]))

def golpe(t):
    """Suena a lata: se dobla, las láminas castañetean y la visera salta."""
    k = pulso(t, 0, .07, .13, .55); r = math.exp(-5*t)*math.sin(t*44); return con(mezcla(REPOSO, con(REPOSO, cad=(0, -.05, -.10), cadg=(-8, 0, 0), pecho=(-14, 10, 4), cab=(-14, 8, 4), aprieta=1.0, boca=9, cejas=((-.004, 12), (-.004, 12)), bigote=(26, 14), orejas=((30, 10), (30, 10)), manos=dict(I=mano((-.62, 1.06, .44), 'cuerpo', (.60, .30, .55), (.60, 0, -.80), (-1, -.4, -.3), .8))), k), cabp=(0, .010*r, 0), visera=.34*pulso(t, .03, .10, .16, .44), pies=dict(D=PIES0['D'], I=pie(0, 0, -.10*k, talon=8*k, giro=-10)), miga=dict(REPOSO['miga'], cab=(-4 - 10*k, -8 + 26*k, 0), parp=(.40 - .3*k,)*2))
golpe.previo = golpe.vuelve = QUIETO_
def golpe_fuerte(t):
    """De espaldas. Patalea como tortuga hasta que Miga, con una sola pata, lo da vuelta."""
    c, l_, q = .46, 1.50, 2.04; g = float(ks(t, (0, 0), (.12, -14, 'd'), (c, -92, 'a'), (c + .22, -66, 'd'), (c + .46, -90, 's'), (c + .70, -74, 's'), (l_, -82), (l_ + .10, -92, 'd'), (q, 6, 's'), (q + .16, 0))); w = pulso(t, .16, c, l_ + .04, q - .02); y = .26*4*lim((t - .06)/(c - .06))*(1 - lim((t - .06)/(c - .06))) + .22*campana(t, 1.80, .22); f = t*17
    DOL = con(REPOSO, cad=(0, 0, -.08), pecho=(-16, 0, 0), cab=(-18, 0, 0), aprieta=1.0, boca=18, bigote=(36, 22), orejas=((34, 20), (34, 20)), manos=LIBRE, pies=dict(D=pie(0, 0, .02), I=pie(0, 0, -.06)))
    PAT = con(PANZA, girar=(0, 0, 0), raiz=(0, 0, 0), cab=(30, 14*math.sin(t*9), 0), parp=(-.2, -.2), pup=.7, cejas=((.022, -16), (.022, -16)), boca=8, bigote=(10, 6), pies=dict(D=pata(.04, .28 + .07*math.sin(f), .28 + .09*math.cos(f), talon=20, punta=8, rod=(.4, 0)), I=pata(-.06, .28 - .07*math.sin(f), .28 - .09*math.cos(f), talon=20, punta=8, rod=(.5, 0))), manos=dict(D=mano((.66 + .06*math.cos(f), 1.14 + .10*math.sin(f), .42), 'cuerpo', (.40, .40, .8), None, (1, -.4, .2), .1), I=mano((-.66 + .06*math.cos(f), 1.14 - .10*math.sin(f), .42), 'cuerpo', (-.40, .40, .8), None, (-1, -.4, .2), .1)))
    p = sec(t, (0, REPOSO), (.10, DOL, 'd'), (.34, DOL), (c + .04, con(PAT, aprieta=1.0)), (c + .20, con(PAT, aprieta=.3)), (c + .30, PAT), (l_ + .04, PAT), (q, con(REPOSO, cad=(0, -.12, 0), cab=(8, 0, 0), manos=LIBRE, parp=(.0, .0))), (2.50, REPOSO)); R_ = ruta(t, (0, M0_), (.62, M0_), (1.16, (-.30, -.60, 0)), (2.05, (-.30, -.60, 0)), (2.50, M0_)); em = pulso(t, 1.28, 1.44, 1.78, 1.98)
    p = con(p, raiz=tuple(np.asarray(p['raiz'], float) + V(0, y - (CO[1] - RC)*w, -.10*w)), girar=(g, 0, 0), eje=tuple(CO*w + V(0, .70, 0)*(1 - w)), escudo=cadena(t, lugar('brazo'), (.08, .40, lugar('mundo', (.92, .36, .66), ejes((.0, 1, -.34), (-.2, .3, 1)))), (2.02, 2.36, lugar('brazo'))))
    return con(p, visera=.5*campana(t, .16, .14), miga={**R_, 'cab': (-4 - 14*em, -8*(1 - em), 0), 'parp': (.44,)*2, 'brazos': dict(D=tuple(V(.02, -.10, .06)*(1 - em) + V(.02, .26 + .16*lim((t - l_)/.4), .10)*em), I=(-.03, -.09, .02))}, fx=une(onda(0, t, c, 0, -.12, .95, .42, 'FxOla', alto=.6), terrones(t, c, (0, .05, -.1), 0, 7, .65), palabra('FxBonc', t, c, c + .5, (-.40, 1.45, .4), .55, (0, -30, 0), .010)))
golpe_fuerte.previo = golpe_fuerte.vuelve = QUIETO_
def aturdido(t):
    """Da vueltas con la visera a medio cerrar. Miga le sostiene la rodilla."""
    w = TAU*t/1.8; s, c = math.sin(w), math.cos(w); return con(None, cad=(.045*s, -.05, .035*c), cadg=(4*c, 0, 5*s), pecho=(6*c, 5*s, -5*s), cab=(8*c, 8*s, 11*math.sin(w - .7)), mareo=1.0, parp=(-.3, -.3), cejas=((.012, -14), (.012, -14)), boca=11, lengua=.9, visera=.20 + .10*math.sin(w*2), bigote=(-24 + 6*s, 20), orejas=((20 + 14*s, 40), (20 - 14*s, 10)), pluma=4*c, pies=dict(D=pie(.05, 0, .06, giro=22), I=pie(-.05, 0, -.04, giro=-22)), lanza=lugar('mundo', (.86, .605, .30), (4*c, 0, -5 + 4*s)), manos=dict(D=agarra('D', .36, 24, codo=(1, -.2, -.6)), I=mano((-.62, .74 + .03*s, .28), 'cuerpo', (.30, -.70, .55), (.85, 0, -.4), (-1, -.3, -.4), .6)), cola=(6, 14*s, 4, 0),
        miga=mi(-.52, .42, 28, incl=(0, 0, 3*s), cab=(-16, 0, 0), parp=(.46, .46), cejas=(-.002, 8), brazos=dict(D=(.05 + .012*s, .11, .13), I=(-.045 + .012*s, .13, .13))), fx=lambda a: {'FxMareo': dict(p=a.pos['Yelmo'] + a.W['Yelmo'] @ V(0, .40, 0), g=a.W['Yelmo'] @ ry(w), s=1.45)})
def muerte(t):
    """La lengua, por fin, llega hasta Miga. Y él, que juró por su honor, se cierra la visera. Ella lo carga, como siempre."""
    ca, clz = 2.24, 6.40; g = float(ks(t, (1.42, 0), (ca, -96, 'a'), (ca + .26, -64, 'd'), (ca + .56, -92, 's'), (ca + .84, -74, 's'), (3.4, -82), (99, -82))); w = sube(t, 1.60, ca)
    H1 = con(REPOSO, cad=(0, -.03, -.12), pecho=(-14, 12, 4), cab=(-14, 8, 6), aprieta=1.0, boca=14, bigote=(26, 14), orejas=((30, 16), (30, 16)), pies=dict(D=pie(0, 0, .02), I=pie(-.02, 0, -.16, giro=-20)), manos=dict(D=agarra('D', .20, 24, codo=(1, -.2, -.6)), I=mano((-.66, .92, .30), 'cuerpo', (.40, .10, .8), (.8, 0, -.5), (-1, -.4, -.3), .7)))
    TA = lambda s: con(REPOSO, cad=(.07*s, -.06, .03), cadg=(6, 0, 6*s), pecho=(12, 4*s, -8*s), cab=(16, 6*s, 12*s), parp=(.58, .58), cejas=((.012, -18), (.012, -18)), boca=8, bigote=(-14, -10), orejas=((26, 40), (26, 40)), pies=dict(D=pie(.05, 0, .10*s, giro=18), I=pie(-.05, 0, -.10*s, giro=-18)), lanza=lugar('mundo', (.80, .605, .42), (5, 0, 6*s)), manos=dict(D=agarra('D', .50, 24, codo=(1, -.2, -.6)), I=mano((-.62, .78, .32), 'cuerpo', (.30, -.50, .7), (.85, 0, -.4), (-1, -.3, -.4), .5)))
    SA = con(TA(0), cad=(0, -.15, .02), cadg=(4, 0, 0), pecho=(-8, 0, 0), cab=(-22, 0, 0), parp=(.4, .4), boca=16, manos=dict(D=mano((.66, 1.30, .40), 'cuerpo', (.35, .6, .7), None, (1, -.3, -.3), .0), I=mano((-.70, 1.24, .34), 'cuerpo', (-.35, .6, .7), None, (-1, -.3, -.3), .0)))
    CAI = mano((-.70, .74, -.04), 'cuerpo', (-.50, -.62, -.35), None, (-1, 0, 0), .1); LA_ = con(PANZA, raiz=(0, 0, 0), girar=(0, 0, 0), cab=(42, -12, -8), parp=(.60, .60), ceno=(-12, -12), cejas=((.014, -22), (.014, -22)), bigote=(-22, -20), orejas=((24, 40), (24, 40)), pluma=-8, manos=dict(D=mano((.66, .78, .10), 'cuerpo', (.55, -.40, -.5), None, (1, 0, 0), .1), I=CAI), pies=dict(D=pata(.10, .20, .22, talon=20, punta=8, rod=(.7, 0)), I=pata(-.12, .16, .26, talon=28, punta=8, rod=(.8, 0))))
    VE = con(LA_, cab=(12, -72, -8), cabp=(-.03, 0, .06), mira=(4, -14), parp=(.30, .30)); TE = con(VE, parp=(.50, .50), boca=10, cejas=((.016, -18), (.016, -18)), bigote=(4, 10)); hv = lambda y, z, d, n: mano(tuple(HC + V(-.13, y, z)), 'cabeza', d, n, (-1, .5, .2), .3, 0.0)
    ARR = con(VE, parp=(.52, .52), bigote=(6, 12), boca=0, manos=dict(I=hv(.345, .30, (.35, .30, -.9), (.1, -.9, -.4)))); ABA = con(ARR, manos=dict(I=hv(.10, .46, (.35, .55, -.75), (.1, -.7, -.7)))); FI = con(LA_, cab=(20, -46, -8), parp=(1.0, 1.0), pluma=-16, bigote=(-26, -22), orejas=((30, 56), (30, 56)))
    p = sec(t, (0, REPOSO), (.09, H1, 'd'), (.34, H1), (.66, TA(1)), (.98, TA(-1)), (1.28, TA(.7)), (1.52, con(TA(0), cab=(24, 0, 0), cad=(0, -.10, .04))), (1.74, SA), (ca + .06, con(LA_, aprieta=1.0, boca=16)), (ca + .30, con(LA_, aprieta=.0, boca=9)), (3.45, con(LA_, boca=4)), (3.95, VE), (4.40, con(VE, boca=13)), (5.30, TE), (5.66, con(TE, boca=6)), (6.06, ARR), (6.24, ARR), (clz, ABA, 'a'), (6.66, ABA), (6.98, FI, 'a'), (99, FI))
    k = float(ks(t, (4.26, 0), (4.72, .42, 's'), (4.88, .36), (5.38, 1.0, 's'), (5.76, 1.0), (6.04, .0, 's'))); vi = clanc(t, (clz, 99)) if t > clz - .2 else .44*campana(t, .10, .12)
    # se lo lleva: lo levanta sobre la cabeza y se va paso a paso
    lv = sube(t, 8.02, 8.40); an = max(0.0, t - 8.46); dz = -1.05*an; y = .50*lv + .018*abs(math.sin(an*11))*min(1, an*4)
    p = con(p, raiz=tuple(np.asarray(p['raiz'], float)*(1 - w) + (V(0, RC - CO[1], -.16) + V(-.05*lv, y, 0) + V(0, 0, dz))*w), girar=(g + 6*lv, 0, 2.5*math.sin(an*11)*min(1, an*4)), eje=tuple(CO*w + V(0, .70, 0)*(1 - w)), visera=vi)
    ES_P = lugar('cuerpo', (0, .80, .62), ejes((0, 1, .10), (0, -.06, 1))); LA_P = lugar('cuerpo', (.30, .62, .76), ejes((-.30, 1, .02), (.2, 0, 1))); SU_E = lugar('mundo', (-1.00, .055, .98), ejes((.3, .10, 1), (-.05, 1, -.1))); SU_L = lugar('mundo', (1.05, .055, .46), ejes((.36, .0, 1), (1, .1, -.3)))
    cae_l = float(ks(t, (1.60, 0), (2.52, 1, 'a'), (2.62, .955, 'd'), (2.74, 1, 'a'))); an_l = math.radians(88*cae_l); li = lugar('mundo', (.80 + .25*cae_l, .605*(1 - cae_l) + .055, .42), ejes((math.sin(an_l)*.36, math.cos(an_l), math.sin(an_l)*.93), (1, .1, -.3)))
    if t > 1.60: p = con(p, lanza=li if t < 7.44 else cadena(t, SU_L, (7.46, 7.90, LA_P)), escudo=cadena(t, lugar('brazo'), (1.62, 2.0, lugar('mundo', (-1.10, .50, .62), ejes((0, 1, 0), (-1, 0, .3)))), (2.0, 2.44, SU_E), (7.16, 7.58, ES_P)))
    LAD_ = (-1.10, .06, 78); R_ = ruta(t, (0, M0_), (.60, M0_), (1.0, (-1.06, .52, 20)), (2.30, (-1.06, .52, 20)), (2.62, (-1.34, .40, 60)), (3.10, (-1.34, .40, 60)), (3.62, LAD_), (6.95, LAD_), (7.22, (-.98, .06, 86)), (7.70, (-.98, -.04, 90)), (8.00, (-.05, -.20, 180))); an2 = min(1, an*4)
    ti = pulso(t, 4.60, 4.9, 5.38, 5.44); tq = campana(t, 5.42, .12); pe = sube(t, 5.6, 6.0); car = sube(t, 7.84, 8.04); up_ = pulso(t, 3.5, 3.8, 6.9, 7.1)
    m_ = {**R_, 'cab': (-4 - 14*up_ + 8*ti + 8*tq + 10*pe*(1 - car), 0, 7*tq), 'parp': (.40 + .12*ti - .10*pe,)*2, 'cejas': (.004*ti + .012*pe, -8*ti - 20*pe), 'agua': pe, 'antenas': ((-10 - 30*pe, 10 + 16*pe),)*2, 'ojos': 'cierra' if 5.36 < t < 5.92 or 6.40 < t < 6.62 else 'abre', 'pup': 1 + .1*pe}
    em, sc = pulso(t, 7.14, 7.3, 7.54, 7.64), pulso(t, 6.50, 6.66, 6.96, 7.10); m_['brazos'] = dict(D=tuple(V(.02, -.10, .06)*(1 - car)*(1 - em - sc) + V(.03, .22, .12)*(em + sc)*(1 - car) + V(.10, .36, .0)*car), I=tuple(V(-.02, -.10, .06)*(1 - car)*(1 - em - sc) + V(-.03, .22, .12)*(em + sc)*(1 - car) + V(-.10, .36, .0)*car))
    if t > 7.99: m_['en'] = lugar('mundo', (-.05, 0, -.20 + dz), (0, 180, 0)); m_['patas'] = pasitos(an*2.6, .12*an2, .05*an2); m_['alto'] = -.045*pulso(t, 7.88, 8.04, 8.06, 8.40) + .03*lv; m_['incl'] = (4*lv, 0, 0)
    LE_ = dict(a=lugar('micabeza', (.060, .110, .095)), k=k, sube=.10, mano=2) if k > .02 else None
    JU = dict(en=cadena(t, lugar('miga', (0, .52, .18), (0, 0, 0), .9), (6.80, 7.06, lugar('cuerpo', (-.06, 1.24, .46), ejes((0, .4, 1), (0, -1, .4)), 1.1))), abre=0.0) if t > 6.48 else None          # el juramento, cumplido, se lo deja en el pecho
    return con(p, lame=LE_, miga=m_, jura=JU, fx=une(onda(0, t, ca, 0, -.16, 1.05, .44, 'FxOla', alto=.65), terrones(t, ca, (0, .05, -.1), 0, 8, .7), aparece('FxCorazon0', t, 5.46, 6.26, V(-1.10, .78 + .14*lim((t - 5.46)/.8), .06), (0, -40, 8*math.sin(t*5)), .80)))
muerte.previo = QUIETO_

# ------------------------------------------------------------------------------ lista
LISTA = [('Idle_loop', T_ID, 'idle'), ('Guardia_loop', T_GU, 'guardia'), ('Caminar_loop', 1.2, 'caminar'), ('Correr_loop', .70, 'correr'), ('Te_vio', 3.6, 'te_vio'), ('Reverencia', 4.2, 'reverencia'), ('La_lengua', 5.4, 'la_lengua'), ('Pule', 4.8, 'pule'), ('Aceite', 4.6, 'aceite'), ('Susto', 4.3, 'susto'), ('Nombra_a_Miga', 5.6, 'nombra_a_miga'), ('Ensalada', 5.6, 'ensalada'), ('Duerme_loop', 6.0, 'duerme'), ('Victoria', 5.2, 'victoria'),
         ('Golpe', .60, 'golpe'), ('Golpe_fuerte', 2.50, 'golpe_fuerte'), ('Aturdido_loop', 1.8, 'aturdido'), ('Muerte', 10.6, 'muerte')]
CLIPS = [(n, d, globals()[f] if n.endswith('_loop') else empalma(globals()[f], d, *((.05,) if n.startswith(('Golpe', 'Muerte')) else ()))) for n, d, f in LISTA if f in globals()]
_G = {}
def todos():
    try: import armadillo_ataques as AT; return CLIPS + AT.CLIPS
    except ImportError: return CLIPS
def _llave(n):
    """Archivo donde queda guardado un clip ya horneado: cambia si cambia su función, las posturas, el actor, los efectos o el modelo."""
    import hashlib, inspect, tempfile
    aqui = os.path.dirname(os.path.abspath(__file__)); h = hashlib.md5(); f = next(q[2] for q in todos() if q[0] == n); fuente = lambda g: inspect.getsource(inspect.unwrap(g)); h.update(fuente(f).encode()); h.update(repr(next(q[1] for q in todos() if q[0] == n)).encode())
    for a in ('previo', 'vuelve'): q = getattr(f, a, None); h.update((fuente(q[0]) + repr(q[1])).encode() if q else b'-')
    AT = sys.modules.get('armadillo_ataques'); src = open(os.path.join(aqui, 'armadillo_clips.py'), encoding='utf-8').read(); h.update(src[:src.index('def idle(t)')].encode()); h.update(repr(sorted(AT.GOLPES.items())).encode() if AT and f in [q[2] for q in AT.CLIPS] else b'')
    if AT and f in [q[2] for q in AT.CLIPS]: h.update(open(os.path.join(aqui, 'armadillo_ataques.py'), encoding='utf-8').read().split('# === ATAQUES')[0].encode()); h.update(inspect.getsource(AT.RIVAL[n]).encode() if n in AT.RIVAL else b'')
    for a in ('armadillo_actor.py', 'armadillo.py', 'armadillo_cuerpo.py', 'armadillo_formas.py', 'armadillo_equipo.py', 'armadillo_miga.py', 'armadillo_fx.py', 'blando.py', 'armadillo_arcos.json'): r = os.path.join(aqui, a); h.update(open(r, 'rb').read() if os.path.exists(r) else b'')
    return os.path.join(tempfile.gettempdir(), 'armadillo_horneado', f'{n}_{h.hexdigest()[:12]}.pkl')
def _uno(n):
    m, res = _G['m'], _G['res']; nom, T_, f = next(q for q in todos() if q[0] == n); return hornear(m, res, nom, T_, f)
def animar(m, solo=None, procesos=2):
    a = Actor(m); _G['m'], _G['res'] = m, Resortes(a); L = [q[0] for q in sorted([q for q in todos() if solo is None or q[0] in solo], key=lambda q: -q[1])]; R, faltan = [], []
    for n in L: f_ = _llave(n); (R.append(pickle.load(open(f_, 'rb'))) if os.path.exists(f_) else faltan.append(n))          # lo que no cambió no se vuelve a hornear
    if len(faltan) > 2: preparar(_G['res'], (idle, T_ID), (guardia, T_GU))
    if procesos > 1 and len(faltan) > 1:
        with mp.get_context('fork').Pool(procesos) as p: N_ = p.map(_uno, faltan, 1)
    else: N_ = [_uno(n) for n in faltan]
    for r in N_: f_ = _llave(r[0]); os.makedirs(os.path.dirname(f_), exist_ok=True); pickle.dump(r, open(f_ + '.tmp', 'wb')); os.replace(f_ + '.tmp', f_)
    R += N_; o = [q[0] for q in todos()]; [guardar_clip(m, r) for r in sorted(R, key=lambda r: o.index(r[0]))]
