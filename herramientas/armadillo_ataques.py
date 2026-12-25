"""Los ataques del Armadillo caballero: ocho de acero, ocho de honor y uno desesperado. Cada uno sale de su cuerpo, de su equipo o de Miga, avisa en el piso y le hace algo al jugador.

RIVAL[clip](t) dice qué le pasa al jugador en ese segundo (lista de posturas de caracol_rival.py): la mitad de un ataque es ver cómo le llega.
Los números (daño, estados, esquiva) están en armadillo_tabla.py. Los segundos de cada golpe, en GOLPES: los leen la animación, el rival, la cámara y el sonido.
"""
import functools, json as _js
from armadillo_clips import *
from armadillo_clips import _lista, _entera
import caracol_rival as R
from caracol_rival import pose, GUARDIA as RG, SUSTO, GOLPE as RGO, TIRADO, MAREADO, VUELA as RVU, en_guardia, mareado, camina, vuelo, se_para, claves
RIVAL, GOLPES = {}, {}
_AR = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'armadillo_arcos.json'); ARCOS = _js.load(open(_AR)) if os.path.exists(_AR) else {}
def arma(i, t, n, ancho=1.0, queda=.16, crece=1.0): return arco(i, t, ARCOS[n], ancho, queda, crece) if n in ARCOS else {}
_J = {}
def jugador():
    if 'j' not in _J: _J['j'] = R.Jugador()
    return _J['j']
def cabeza_de(P, q=(0, .30, 0)): return jugador().punto(P, 'cabeza', q)
def pelea(f):
    """Todo ataque sale de la guardia y vuelve a ella (el empalme lo hace empalma(), en la lista del final)."""
    @functools.wraps(f)
    def g(t): return f(t)
    g.previo = g.vuelve = (guardia, T_GU); return g
def base(t, p): w = TAU*t/T_GU; return con(p, respira=.5 + .5*math.sin(w*2))
def viaja(p, t, *S, x0=(0, 0, 0)):
    """Se traslada: S = (desde, hasta, destino, alto). Los pies que pisan el mundo lo siguen."""
    x = V(*x0); y = 0.0
    for a, b, d, alto in S:
        if t >= b: x = V(*d); continue
        if t > a: u = (t - a)/(b - a); x = x*(1 - u) + V(*d)*u; y = 4*alto*u*(1 - u)
        break
    return corre_(p, x, y)
def corre_(p, x, y=0.0):
    """Todo él corrido x por el piso e y hacia arriba."""
    F_ = {**PIES0, **p['pies']}; return con(p, raiz=tuple(np.asarray(p['raiz'], float) + np.asarray(x, float) + V(0, y, 0)), pies={l: [(w, dict(q, en='suelo', p=tuple(np.asarray(q['p'], float) + V(0, y, 0))) if q['en'] == 'mundo' else (dict(q, p=tuple(np.asarray(q['p'], float) + V(0, y, 0))) if q['en'] == 'suelo' else q)) for w, q in _lista(F_[l])] for l in 'DI'})
def recibe(t, t0, P, z, dz=.30, fuerza=1.0, vuelve=.55):
    """Un golpe normal: se dobla hacia atrás, resbala y vuelve a la guardia."""
    k = pulso(t, t0, t0 + .06, t0 + .16, t0 + .16 + vuelve); return pose(R.mezcla(P, RGO, min(1, k*fuerza)), lugar=(0, 0, z + dz*(1 - (1 - lim((t - t0)/.32))**2.4)*(t >= t0)))
def g_(t, z=1.6, **k): return pose(en_guardia(t), lugar=(0, 0, z), **k)
def icono(n, t, t0, t1, P, s=1.0, dy=.52, x=0.0, gira=0.0, gy=-40):
    if not t0 < t < t1: return {}
    k = pulso(t, t0, t0 + .14, t1 - .16, t1); c = cabeza_de(P, (x, dy + .02*math.sin(t*4), 0)); return {n: dict(p=c + V(0, .05*(1 - k), 0), g=(0, gy + gira*t, 0), s=max(.002, s*k))}
def polvareda(i, t, t0, x, z, r=1.0): return une(onda(i, t, t0, x, z, r, .42, 'FxOla', alto=.7), terrones(t, t0, (x, .05, z), 0, 9, .75))
def girado(P, y): """Las patas de Miga cuando el rumbo cambia."""; return P
E_LISTO = lugar('mundo', (.98, .37, -.30), ejes((.0, 1, -.30), (.10, .3, 1)))          # el escudo, esperando contra la lanza plantada
L_PLANTA = lugar('mundo', (.86, .605, -.55), (0, 0, 0))         # la lanza plantada, atrás a su derecha: ahí no estorba
def suelta(t, a0, a1, b0, b1, li=L_PLANTA, es=E_LISTO):
    """Deja la lanza y el escudo parados mientras hace otra cosa, y después los vuelve a tomar."""
    return dict(lanza=cadena(t, GUARDIA['lanza'], (a0, a1, li), (b0, b1, GUARDIA['lanza'])), escudo=cadena(t, lugar('brazo'), (a0, a1, es), (b0, b1, lugar('brazo'))))

# === ATAQUES
# ============================================================================== ACERO
GOLPES['Lanzazo'] = (.90,)
@pelea
def lanzazo(t):
    """Una estocada derecha, con saludo y todo: levanta la punta, apunta y se estira entero."""
    h = .90; SA = con(GUARDIA, lanza=lan((.50, 1.12, .24), (-.05, 1.0, .75)), pecho=(-2, 8, 0), cab=(0, -4, 0)); W1 = con(GUARDIA, cad=(0, -.12, -.16), cadg=(4, -8, 0), panza=(0, -6, 0), pecho=(0, -14, 0), cab=(2, 22, 0), cabp=(0, 0, .02), lanza=lan((.56, 1.02, -.16), (-.20, .03, 1)), parp=(.05, .30), ceno=(20, 20), pies=dict(D=pie(.08, 0, -.30, talon=6, giro=30), I=pie(-.05, 0, .26, giro=-4)))
    H1 = con(GUARDIA, cad=(0, -.15, .12), cadg=(14, 16, 0), panza=(4, 12, 0), pecho=(8, 26, 0), cab=(4, -40, 0), cabp=(0, 0, .05), lanza=lan((.18, 1.10, .92), (-.03, .0, 1)), manos=dict(D=agarra('D', .0, 6, codo=(1, -.3, -.6)), I=mano((-.66, 1.00, -.04), 'cuerpo', (-.55, .10, .70), (.75, 0, .5), (-1, -.4, -.5), .8)), boca=14, pies=dict(D=pie(.04, 0, -.36, talon=40, giro=18), I=pie(-.04, 0, .44, giro=-4)), cola=(44, 0, 20, 0))
    p = sec(t, (0, GUARDIA), (.26, SA, 'd'), (.50, W1), (h - .10, W1), (h, H1, 'a'), (h + .16, H1), (1.40, con(GUARDIA, cad=(0, -.10, .02))), (1.90, GUARDIA)); p = viaja(p, t, (h - .10, h, (0, 0, .34), .03), (1.16, 1.48, (0, 0, 0), .04)); tip = V(.12, 1.10, .34 + .92 + 1.96)
    return con(base(t, p), fx=une(franja(t, .15, h, 0, .45, 2.95, .90), estalla(5, t, h, tip, .62), palabra('FxZas', t, h, h + .48, tip + V(-.12, .72, .0), .54, (0, -64, 0), .008), *[anillo(3 + i, t, h - .03 + .04*i, tip - Z*(.9 - .4*i), (.06, .26), .22, (0, 0, 0), 1.2) for i in range(2)]))
RIVAL['Lanzazo'] = lambda t: [recibe(t, .90, en_guardia(t), 3.10, .42)]

GOLPES['Escudazo'] = (1.02,)
@pelea
def escudazo(t):
    """Se esconde entero detrás del escudo, asoma los ojos, vuelve a esconderse... y embiste. Queda vibrando como una campana."""
    h = 1.02; TAPA = mano((-.20, 1.28, .60), 'cuerpo', (.92, .25, .10), (.02, .05, -1), (-1, -.5, .1), .85); ES = con(GUARDIA, cad=(0, -.20, -.04), cadg=(18, 0, 0), panza=(8, 0, 0), pecho=(12, 0, 0), cab=(10, 0, 0), cabp=(0, -.06, -.02), manos=dict(I=TAPA), orejas=((-10, 0), (-10, 0)), lanza=lan((.54, .92, .06), (-.10, .25, 1)))
    AS = con(ES, cad=(0, -.12, -.04), cab=(0, 0, 0), cabp=(0, .10, .02), parp=(.05, .05), cejas=((.012, 0), (.012, 0)), mira=(0, 2)); W1 = con(ES, cad=(0, -.24, -.16), cadg=(8, -10, 0), pecho=(6, -16, 0), cab=(12, 12, 0)); H1 = con(GUARDIA, cad=(0, -.10, .14), cadg=(22, 14, 0), panza=(6, 8, 0), pecho=(12, 12, 0), cab=(-16, -16, 0), aprieta=1.0, boca=10, manos=dict(I=mano((-.10, 1.12, .98), 'cuerpo', (.92, .15, .10), (0, 0, -1), (-1, -.3, .2), .9)), pies=dict(D=pie(.05, 0, -.26, talon=36, giro=18), I=pie(-.05, 0, .36, giro=-4)), cola=(48, 0, 24, 0))
    p = sec(t, (0, GUARDIA), (.24, ES, 'd'), (.38, ES), (.48, AS, 'r'), (.66, AS), (.76, W1), (h - .10, W1), (h, H1, 'a'), (h + .55, H1), (1.90, con(GUARDIA, cad=(0, -.10, 0))), (2.40, GUARDIA)); p = viaja(p, t, (h - .12, h, (0, 0, .62), .06), (1.62, 1.96, (0, 0, 0), .06)); v = math.exp(-3.2*(t - h))*pulso(t, h, h + .02, h + .75, h + .85) if t > h else 0; q = math.sin((t - h)*58)*v
    p = con(p, cab=tuple(np.asarray(p['cab'], float) + V(0, 7*q, 5*q)), pecho=tuple(np.asarray(p['pecho'], float) + V(0, 3*q, 3*q)), escudo=lugar('brazo', (.012*q, .010*q, 0), (6*q, 6*q, 0)), bigote=(12 + 26*q, 10 + 20*q), visera=.30*abs(q), mareo=0.0); c = V(-.10, 1.12, 1.78)
    return con(base(t, p), fx=une(cuna(t, .18, h, 0, .20, 1.85), estalla(6, t, h, c + Z*.14, .90), palabra('FxClang', t, h, h + .62, c + V(.0, .98, -.05), .56, (0, -64, 0), .012), *[anillo(i, t, h + .07*i, c, (.20, 1.05 - .1*i), .42, (0, 0, 0), .9) for i in range(3)]))
RIVAL['Escudazo'] = lambda t: [_empuja(t, 1.02, 1.95, 2.5)]
def _empuja(t, h, z, dz, dura=.62, vuelve=.45):
    """Sale resbalando de pie, haciendo fuerza con las patas."""
    if t < h: return g_(t, z)
    u = lim((t - h)/dura); q = 1 - (1 - u)**2.2; F_ = pose(RGO, cuerpo=(-20, 0, 0), pierna_d=(-26, 0, 6), rod_d=6, pierna_i=(8, 0, -6), rod_i=20, planta_i=-16); return R.mezcla(pose(F_, lugar=(0, 0, z + dz*q)), g_(t, z + dz), sube(t, h + dura*.8, h + dura + vuelve))

GOLPES['Colazo'] = (1.15,)
@pelea
def colazo(t):
    """Te da la espalda, muy digno. Mira por encima del hombro... y la cola hace el resto."""
    h = 1.15; y = float(ks(t, (0, 0), (.42, 128, 's'), (.60, 122), (h - .18, 108, 's'), (h + .03, 180, 'a'), (h + .22, 318, 'd'), (h + .42, 360, 's'), (99, 360))); fu = pulso(t, h - .14, h - .02, h + .10, h + .30); ES = con(GUARDIA, cad=(0, -.06, 0), cadg=(4, 0, 0), panza=(0, 0, 0), pecho=(0, 0, 0), cab=(-6, 62, 0), parp=(.46, .46), cejas=((.012, -4), (-.002, 8)), mira=(18, 0), lanza=lugar('cuerpo', (.56, 1.02, .30), ejes((.06, 1, .10), (-1, 0, .1))), manos=dict(D=agarra('D', .0, 20, codo=(1, -.4, -.5)), I=E_GU), cola=(44, 10, 24, 0), pies=dict(D=pie(.05, 0, .02, giro=14), I=pie(-.05, 0, .02, giro=-14)))
    CU = con(ES, cad=(0, -.15, .06), cadg=(18, 0, 0), pecho=(12, 0, 0), cab=(6, 40, 0), cola=(64, 30, -40, 0)); LA = con(ES, cad=(0, -.12, .02), cadg=(4, 0, 0), panza=(4, 0, 0), pecho=(14, 0, 0), cab=(-10, 20, 0), parp=(.05, .05), ceno=(20, 20), boca=12, cola=(58, -16, -78, 0), cejas=((-.004, 14), (-.004, 14))); FI = con(GUARDIA, cad=(.03, -.10, 0), cab=(6, 10, 6), parp=(.2, .2), cola=(40, -16, 10, 0))
    p = sec(t, (0, GUARDIA), (.42, ES), (.74, ES), (h - .16, CU), (h - .02, LA, 'a'), (h + .22, LA), (h + .46, FI), (1.95, con(GUARDIA, cab=(-6, -8, 0), parp=(.44, .44), pecho=(-4, 0, 0), bigote=(16, 14))), (2.60, GUARDIA)); L = {l: pasos_en(t, .04, .42, 3)[l] + pasos_en(t, h - .16, h + .36, 4, .06)[l] for l in 'DI'}; p = gira(p, y % 360 if y < 360 else 0, L); p = viaja(p, t, (h - .24, h, (0, 0, .74), .06), (h + .30, h + .66, (0, 0, 0), .06)); re = pulso(t, .60, .72, h - .06, h + .30)
    return con(base(t, p), miga=dict(alto=-.085*re, cab=(20*re - 2, 0, 0), brazos=dict(D=tuple(V(.05, .02, .12)*(1 - re) + V(.05, .13, .07)*re), I=tuple(V(-.05, .02, .12)*(1 - re) + V(-.05, .13, .07)*re))), fx=une(cuna(t, .15, h, 0, .20, 2.10), arma(0, t, 'Colazo', 1.3), estalla(0, t, h, (0, .98, 1.98), .85), palabra('FxPum', t, h, h + .52, (0, 1.95, 1.95), .54, (0, -64, 0), .010), icono('FxDebil', t, 1.55, 2.55, RIVAL['Colazo'](t)[0], 1.5, .60)))
def _r_col(t):
    h = 1.15; z = 2.05; k = lim((t - h)/.42); P = recibe(t, h, en_guardia(t), z, .75, 1.0, .80)
    if t < h: return [P]
    CA = pose(RG, cuerpo=(18, 0, 0), cabeza=(20, 0, 8), brazo_d=(-10, 0, 8), brazo_i=(-10, 0, -8), codo_d=(-16, 0, 0), codo_i=(-16, 0, 0), ojos=1, boca=3); return [pose(R.mezcla(P, CA, .8*sube(t, 1.62, 1.9)*(1 - sube(t, 2.3, 2.58))), lugar=(.34*k, 0, z + .75*(1 - (1 - k)**2)), mira=180 - 360*(1 - (1 - k)**1.6))]
RIVAL['Colazo'] = _r_col

def al_caballo(t, a, b, P0, P1=None):
    """Miga corre hasta quedar debajo y lo levanta entre a y b."""
    return sec(t, (a, P0), (b - .10, con(P1 or MONTADO, raiz=(0, .05, -.06))), (b, P1 or MONTADO, 'r'))
GOLPES['Justa'] = (2.05,)
@pelea
def justa(t):
    """Miga se le mete debajo y lo levanta. Se baja la visera, ella escarba el suelo... y a la carga, derecho. Al frenar, él sigue un poco más."""
    h, s0, fr = 2.05, 1.52, 2.36; zc = lambda t: float(ks(t, (s0, 0), (h, 1.50, 'a'), (fr, 2.86, 'l'), (fr + .16, 3.05, 'd'), (2.92, 3.05), (3.85, 0, 's'))); z = zc(t); ga = pulso(t, s0, s0 + .1, fr - .04, fr + .10); f = (t - s0)*3.6; y = .034*abs(math.sin(math.pi*f))*ga; es = math.sin((t - 1.02)*TAU*3.2)*pulso(t, 1.02, 1.08, 1.44, 1.50); vu = pulso(t, 2.92, 3.0, 3.75, 3.9); fv = (t - 2.92)*2.6
    BR = con(MONTADO, visera=1, pecho=(30, 0, 0), cab=(22, 0, 0), cadg=(20, 0, 0), raiz=(0, .145, .06)); MA = con(MONTADO, visera=1.0, pecho=(-10, 0, 0), cab=(-8, 0, 10), mareo=1.0)
    p = sec(t, (0, GUARDIA), (.18, GUARDIA), (.42, con(GUARDIA, cad=(0, .04, -.02), cab=(-12, 0, 0), parp=(-.2, -.2), pies=dict(D=pie(.04, .04, -.10, talon=40), I=pie(-.04, .04, .04, talon=30)))), (.64, MONTADO, 'r'), (.80, con(MONTADO, cab=(-6, 0, 0), lanza=lan((.52, 1.10, .16), (-.10, .8, .8)))), (1.00, con(MONTADO, cab=(4, 0, 0), lanza=lan((.52, 1.10, .16), (-.10, .8, .8)))), (1.30, con(MONTADO, visera=1)), (fr, con(MONTADO, visera=1, pecho=(16, 0, 0))), (fr + .12, BR, 'd'), (fr + .36, MA), (3.0, MA), (3.5, con(MONTADO, visera=1.0)), (3.94, con(GUARDIA, cad=(0, -.12, 0))), (4.20, GUARDIA)); v = clanc(t, (1.02, 3.62)); p = con(p, raiz=tuple(np.asarray(p['raiz'], float) + V(0, y, z)), visera=v, viento=(0, 0, -7*ga), pecho=tuple(np.asarray(p['pecho'], float) + V(-4*math.sin(TAU*f)*ga + 4*math.sin(TAU*fv)*vu, 0, 5*math.sin(math.pi*fv)*vu)))
    if z > .001: p = con(p, pies={l: [(w, dict(q, en='suelo') if q['en'] == 'mundo' else q) for w, q in _lista({**PIES0, **p['pies']}[l])] for l in 'DI'})
    X0 = ruta(t, (0, M1_), (.12, M1_), (.40, (0, .02, 0))); m_ = mezcla(dict(MI0, **dict(GUARDIA['miga'], **X0)), dict(MI0, **MONTADO['miga']), pulso(t, .38, .60, 3.72, 3.92)); xz = (0, y*.8, .10 + z)
    if .40 < t < 3.84: m_ = dict(m_, en=lugar('mundo', xz, (0, 0, 0)), patas=pasitos(f, .26, .090) if ga > .3 else (pasitos(-fv, .10, .045) if vu > .1 else {('D', 1): (0, .035*max(0, es), -.05*es)}), incl=(2 + 5*math.sin(TAU*f)*ga - 12*pulso(t, fr, fr + .06, fr + .20, fr + .5), 0, 0))
    elif t >= 3.84: u = suave((t - 3.84)/.30); m_ = dict(m_, en=lugar('mundo', (M1_[0]*u, 0, .10*(1 - u) + M1_[1]*u), (0, 0, 0)), patas=pasitos(t*4, .08*(1 - u), .04*(1 - u)))
    return con(base(t, p), miga=m_, fx=une(franja(t, .80, h, 0, .55, 5.6, 1.20), estalla(1, t, h, (0, 1.15, 3.62), 1.0), palabra('FxCarga', t, s0 - .06, h - .02, (0, 2.75, .9 + z*.6), .46, (0, -64, 0), .010), palabra('FxPaf', t, h, h + .46, (0, 2.05, 3.75), .62, (0, -64, 0), .010), polvareda(0, t, h, 0, 3.6, 1.1), onda(1, t, fr, 0, z + .5, .8, .35, 'FxOla', alto=.5)))
def _r_jus(t):
    h = 2.05; z = 3.62; f = lambda u: vuelo(u, h, .74, 1.15, z, 2.1, vueltas=1.0); return [R.mezcla(g_(t, z), pose(SUSTO, lugar=(0, 0, z)), sube(t, 1.60, 1.75))] if t < h else [f(t) if t < h + 1.25 else se_para(t, h + 1.25, f(h + 1.25), g_(t, z + 2.4))]
RIVAL['Justa'] = _r_jus

GOLPES['Rodada'] = (1.66, 2.62)
_ZB = 5.35          # dónde está la barrera
def _zr(t): h1, h2 = GOLPES['Rodada']; return float(ks(t, (1.26, 0), (h1, 1.98, 'a'), (2.12, _ZB, 'l'), (h2, 3.30, 'l'), (3.14, .10, 'd'), (3.30, 0)))
@pelea
def rodada(t):
    """Se cierra, patina en el lugar juntando vuelo, pasa de largo, rebota en la barrera y vuelve por el mismo lado."""
    h1, h2 = GOLPES['Rodada']; b = float(ks(t, (.34, 0), (.66, 1, 's'), (3.30, 1), (3.66, 0, 's'))); z = _zr(t); ro = float(ks(t, (.66, 0), (1.26, 360, 'a'))) if t < 1.26 else 360 + 240*(1 - math.exp(-6*(t - 1.26))) + 120*sube(t, 2.2, 3.1) + math.degrees(z/RC); w = sube(t, .40, .66)*(1 - sube(t, 3.32, 3.60)); y = 4*.12*lim((t - 2.12)/.22)*(1 - lim((t - 2.12)/.22)) + .04*campana(t, h1, .1); an = 0
    if t > 3.10: ro = ro - 180*sube(t, 3.10, 3.34)
    AG = con(GUARDIA, cad=(0, -.20, 0), cadg=(24, 0, 0), panza=(14, 0, 0), pecho=(20, 0, 0), cab=(24, 0, 0), manos=LIBRE); MA = con(GUARDIA, cad=(.04, -.10, 0), cab=(4, 0, 12), pecho=(4, 0, 6), cadg=(4, 0, 0), panza=(0, 0, 0), mareo=1.0, boca=10, lengua=.7, manos=LIBRE, bigote=(-20, 10)); MB = con(MA, cad=(-.04, -.10, 0), cab=(4, 0, -12), pecho=(4, 0, -6))
    p = sec(t, (0, GUARDIA), (.34, AG), (.70, AG), (3.34, AG), (3.66, MA), (3.92, MB), (4.16, MA), (4.60, GUARDIA)); p = con(p, **suelta(t, .10, .38, 4.10, 4.46)); re = float(ro) % 360
    p = con(p, bola=b, raiz=tuple(np.asarray(p['raiz'], float)*(1 - w) + V(0, (RC - CO[1])*w + y, z)), girar=(re*w if w > .99 else (re if re < 180 else re - 360)*w, 0, 0), eje=tuple(CO*w + V(0, .70, 0)*(1 - w)), pies={l: [(q_, dict(k, en='suelo') if k['en'] == 'mundo' else k) for q_, k in _lista({**PIES0, **p['pies']}[l])] for l in 'DI'}, viento=(0, 0, -3*pulso(t, 1.26, 1.4, 2.05, 2.12) + 3*pulso(t, 2.14, 2.3, 3.0, 3.1)))
    F1 = [(k, .95 + .62*k, 1) for k in range(3)]; fl = {}
    for k in range(6): zz = 1.0 + .66*(k % 3) + (0 if k < 3 else .33); a = pulso(t, .30 + .08*k, .42 + .08*k, (1.30 + .12*(k % 3)) if k < 3 else (2.20 + .10*(2 - k % 3)), (1.42 + .12*(k % 3)) if k < 3 else (2.34 + .10*(2 - k % 3))); fl[f'FxVa{k}'] = dict(p=((.34 if k < 3 else -.34), .004, zz + .4), g=(0, 0 if k < 3 else 180, 0), s=(.42*a, 1, .42*a)) if a > .02 else dict(s=.002)
    pa = pulso(t, .68, .80, 1.20, 1.30); return con(base(t, p), miga=dict(cab=(-2 - 6*pa, 0, 10*math.sin(t*20)*pa), parp=(.22 + .3*pulso(t, 3.6, 3.8, 4.1, 4.3),)*2), fx=une(franja(t, .26, h1, 0, .60, 4.70, 1.40), fl, estalla(2, t, h1, (.10, .80, 2.62), .85), estalla(3, t, h2, (.0, .80, 3.05), .75), palabra('FxPaf', t, h1, h1 + .40, (0, 1.85, 2.7), .56, (0, -64, 0), .010), palabra('FxBonc', t, 2.12, 2.52, (0, 1.65, _ZB - .1), .60, (0, -64, 0), .012), estalla(7, t, 2.12, (0, .75, _ZB + .55), .85), aparece('FxMareo', t, 3.62, 4.40, V(0, 2.42, .06), (0, 220*t, 0), 1.3)))
def _r_rod(t):
    h1, h2 = GOLPES['Rodada']; z = 2.75; a = lim((t - h1)/.46); b = lim((t - h2)/.50)
    if t < h1: return [R.mezcla(g_(t, z), pose(SUSTO, lugar=(0, 0, z)), sube(t, h1 - .30, h1 - .16))]
    y1 = 4*.55*a*(1 - a); P = pose(R.mezcla(RVU, RGO, a), lugar=(-.72*a, y1, z + .75*a), piso=False, girar=(0, 360*a, 0)) if a < 1 else pose(R.mezcla(RGO, pose(MAREADO), sube(t, h1 + .46, h1 + .62)), lugar=(-.72 + .72*sube(t, h1 + .60, h2 - .08), 0, z + .75), mira=180 + 0*b)
    if t < h2: return [P]
    CA = pose(RGO, cuerpo=(24, 0, 0), cabeza=(-24, 0, 0), brazo_d=(-110, 0, 20), brazo_i=(-110, 0, -20), ojos=5, boca=5); y2 = 4*.50*b*(1 - b); q = pose(R.mezcla(RVU, CA, b), lugar=(.60*b, y2, z + .75 - 1.10*b), piso=False, girar=(0, -360*b, 0)) if b < 1 else pose(CA, lugar=(.60, 0, z - .35)); return [R.mezcla(q, pose(en_guardia(t), lugar=(.60 - .60*sube(t, h2 + .9, h2 + 1.5), 0, z - .35 + .35*sube(t, h2 + .9, h2 + 1.5))), sube(t, h2 + .50, h2 + .85))]
RIVAL['Rodada'] = _r_rod

GOLPES['Topo'] = (2.42,)
_ZT = 2.75
def _huye_t(t):
    """Por dónde corre el jugador mientras la tierra lo sigue."""
    q = ks(t, (.95, (0, 2.55)), (1.24, (-.60, 2.95)), (1.52, (.46, 2.55)), (1.74, (0, _ZT))); return float(q[0]), float(q[1])
@pelea
def topo(t):
    """Un armadillo cava. Se tira de cabeza, las losas se van levantando detrás de ti... y sale."""
    h, e0, s_ = 2.42, .86, 3.18; b = float(ks(t, (h - .10, .62), (h + .30, .62), (h + .56, 0, 's'), (99, 0))) if t > 1.2 else 0.0
    GA = dict(D=mano((.24, 1.86, .30), 'cuerpo', (-.15, 1, .1), (0, -.1, 1), (1, .1, -.1), .0), I=mano((-.24, 1.86, .30), 'cuerpo', (.15, 1, .1), (0, -.1, 1), (-1, .1, -.1), .0)); AG = con(GUARDIA, cad=(0, -.18, 0), cadg=(16, 0, 0), pecho=(12, 0, 0), cab=(20, 0, 0), manos=LIBRE); CL = con(None, cadg=(0, 0, 0), cab=(-20, 0, 0), cabp=(0, 0, .04), parp=(.2, .2), ceno=(18, 18), boca=8, manos=GA, orejas=((60, -10), (60, -10)), cola=(-10, 0, 10, 0), pies=dict(D=pata(-.06, -.16, -.10, talon=50, punta=10), I=pata(.06, -.16, -.10, talon=50, punta=10)))
    p = sec(t, (0, GUARDIA), (.28, AG), (.42, con(AG, cad=(0, -.24, 0))), (.56, CL, 'd'), (h + .34, CL), (h + .60, con(GUARDIA, manos=LIBRE, cad=(0, -.16, 0), cab=(6, 0, 0))), (s_, con(GUARDIA, manos=LIBRE, cad=(0, -.10, 0), cab=(-8, 0, 0), parp=(.4, .4))), (4.20, GUARDIA)); p = con(p, **suelta(t, .08, .34, 3.72, 4.06))
    if t < 1.2:          # el clavado: sube, se da vuelta y entra girando como taladro
        u = lim((t - .44)/(e0 - .44)); y = 4*.62*u*(1 - u) - .30*u; q = lim((t - e0)/.26); gx = 168*suave(lim((t - .50)/.30)); p = con(p, raiz=(0, y - 2.9*q*q, .62*u + .10*q), girar=(gx, 0, 0), eje=(0, 1.0, 0)) if t > .44 else p
    elif t < h - .08: p = con(p, raiz=(0, -6, _ZT))
    else:          # y la salida: para arriba, garras primero
        u = lim((t - h + .08)/.40); q = lim((t - h - .30)/.34); y = -2.3 + 2.95*(1 - (1 - u)**2.2) - .65*q*q if q < 1 else 0.0; zb = 0.0; r_ = lim((t - s_)/.42); z = _ZT*(1 - suave(r_)); y += 4*.42*r_*(1 - r_); p = corre_(con(p, girar=(-360*suave(r_) if r_ < 1 else 0, 0, 0), eje=tuple(CO)), (0, 0, z), y); p = con(p, bola=max(b if b > .0 and t < h + .6 else 0, pulso(t, s_ - .02, s_ + .12, s_ + .30, s_ + .44)*.9))
    mx, mz_ = _huye_t(max(.95, min(t, 1.86) - .12)); MO_ = [(1.02 + .13*k, *_huye_t(max(.95, 1.02 + .13*k - .10))) for k in range(6)]; mo = [monton(k, t, a, a + .62, x*lim((k + 1)/3), (.95 + (z_ - .95)*lim((k + 1)/4)), .32) for k, (a, x, z_) in enumerate(MO_)]
    te = pulso(t, 1.86, 2.0, h - .04, h)*math.sin(t*60)*.03; return con(base(t, p), miga=dict(cab=(20*pulso(t, .9, 1.1, 1.3, 1.5) - 2 - 14*pulso(t, h, h + .1, h + .6, h + .9), -18*pulso(t, 1.3, 1.6, h, h + .2), 0)), fx=une(hoyo(0, t, e0 - .04, 3.7, 0, .72, .62), polvareda(0, t, e0, 0, .72, .8), marca(0, t, 1.05, h, mx + te, mz_, 1.0), *mo, hoyo(1, t, h - .02, 3.95, 0, _ZT, .72), polvareda(1, t, h, 0, _ZT, 1.5), terrones(t, h, (0, .3, _ZT), 9, 7, 1.15, sem=3), estalla(2, t, h + .05, (0, 1.0, _ZT), 1.0), palabra('FxPum', t, h + .02, h + .56, (-.05, 2.6, _ZT), .62, (0, -64, 0), .012)))
def _r_top(t):
    h = 2.42; x, z = _huye_t(t)
    if t < h:
        v = V(*(np.array(_huye_t(t + .02)) - np.array(_huye_t(t - .02))), 0)/.04; vel = math.hypot(v[0], v[1]); mi = math.degrees(math.atan2(v[0], v[1])) if vel > .3 else 180; k = sube(t, 1.0, 1.1)*(1 - sube(t, 1.70, 1.82)); MI = pose(SUSTO, cabeza=(30, 0, 0), cuerpo=(6, 0, 0)); mi = mi if mi >= 0 else mi + 360
        return [pose(R.mezcla(g_(t), camina(t, 1.9, SUSTO), k) if t < 1.80 else R.mezcla(g_(t), MI, sube(t, 1.80, 1.98)), lugar=(x, 0, z), mira=180*(1 - k) + mi*k)]
    D = 1.02; f = lambda u: vuelo(u, h, D, 2.15, _ZT, 1.30, vueltas=1.0, desde=RVU); return [f(t) if t < h + D + .30 else se_para(t, h + D + .30, f(h + D + .30), g_(t, _ZT + 1.45), .50)]
RIVAL['Topo'] = _r_top

GOLPES['Catapulta'] = (2.36,)
_ZC = 3.45
@pelea
def catapulta(t):
    """Las hormigas cargan cincuenta veces su peso. Miga lo levanta hecho bola sobre la cabeza, toma vuelo... y lo tira."""
    h, su, la = 2.36, .74, 1.40; b = float(ks(t, (.26, 0), (.56, 1, 's'), (h + .34, 1), (h + .62, .0, 's'), (3.44, .0), (3.76, .95, 's'), (4.06, .95), (4.30, 0, 's'))); w = sube(t, .30, .54)*(1 - sube(t, 4.06, 4.26)); u = lim((t - la)/(h - la)); re = lim((t - h)/.34); vo = lim((t - 3.62)/(4.10 - 3.62)); al = .60 + .66*sube(t, su, .98); ec = pulso(t, 1.06, 1.26, 1.32, la)
    y = al if t < la else (al*(1 - u) + RC*u + 4*2.35*u*(1 - u) if t < h else RC + 4*.30*re*(1 - re)); zz = (.02 - .30*ec) if t < la else (_ZC*u + .02*(1 - u) if t < h else _ZC + .10*re) ; zz = zz if t < 3.62 else (_ZC + .10)*(1 - suave(vo)); y = y if t < h + .34 else RC; ro = 0 if t < la else (540*u if t < h else 540 - 262*suave(re)); ro = ro if t < h + .34 else 278 - 0; ro = ro if t < 3.62 else 278 + 82*sube(t, 3.62, 3.72) - 360*suave(vo)
    AG = con(GUARDIA, cad=(0, -.16, 0), cadg=(18, 0, 0), panza=(10, 0, 0), pecho=(16, 0, 0), cab=(20, 0, 0), manos=LIBRE); PT = con(PANZA, raiz=(0, 0, 0), girar=(0, 0, 0), cab=(34, 20*math.sin(t*5), 0), mareo=1.0, boca=10, lengua=.6, bigote=(-16, 14)); p = sec(t, (0, GUARDIA), (.30, AG), (.60, AG), (h + .30, PT), (3.42, PT), (3.80, AG), (4.16, con(GUARDIA, cad=(0, -.10, 0), manos=LIBRE)), (4.50, GUARDIA)); p = con(p, **suelta(t, .06, .30, 4.08, 4.38))
    p = con(p, bola=b, raiz=tuple(np.asarray(p['raiz'], float)*(1 - w) + V(0, y - CO[1], zz)*w), girar=(((ro + 180) % 360 - 180)*w, 0, 0), eje=tuple(CO*w + V(0, .70, 0)*(1 - w)), pies={l: [(q_, dict(k, en='suelo') if k['en'] == 'mundo' else k) for q_, k in _lista({**PIES0, **p['pies']}[l])] for l in 'DI'})
    X0 = ruta(t, (0, M1_), (.40, M1_), (.70, (0, .02, 0)), (1.78, (0, .02, 0)), (3.30, (0, .02, 0)), (3.56, M1_)); ca = pulso(t, su - .04, su + .10, la - .02, la + .10); ma = pulso(t, 1.62, 1.80, 2.7, 3.0); si = pulso(t, 3.40, 3.52, 3.66, 3.78)
    m_ = {**X0, 'alto': -.04*pulso(t, su - .06, su + .02, su + .04, .98) + .03*ca - .03*ec, 'incl': (-14*ec + 16*pulso(t, la - .06, la + .06, la + .16, la + .5), 0, 0), 'cab': (-2 + 8*ca - 16*pulso(t, 1.5, 1.7, 2.3, 2.5), 0, 0), 'parp': (.34 + .2*ma,)*2, 'brazos': dict(D=tuple(V(.05, .02, .12)*(1 - ca) + V(.10, .36 + .02*math.sin(t*50)*ca, -.02 - .16*ec)*ca), I=tuple(V(-.05, .02, .12)*(1 - ca) + V(-.10, .36, -.02 - .16*ec)*ca)), 'boca': 'habla' if si > .4 else 'seria'}
    if ma > .05 and t < 3.3: k = math.sin(t*16); m_['brazos'] = dict(D=tuple(V(.05, .02, .12)*(1 - ma) + V(.030 + .02*k, .0, .11)*ma), I=tuple(V(-.05, .02, .12)*(1 - ma) + V(-.030 - .02*k, .01, .11)*ma))          # se sacude las manos
    return con(base(t, p), miga=m_, fx=une(marca(0, t, 1.12, h, 0, _ZC, 1.30), polvareda(0, t, h, 0, _ZC, 1.6), grieta(0, t, h, 3.8, 0, _ZC, 1.0), onda(0, t, h, 0, _ZC, 1.5, .40), palabra('FxBonc', t, h, h + .55, (-.05, 2.0, _ZC), .72, (0, -64, 0), .012), palabra('FxFiu', t, la + .08, h - .10, (0, 2.9, .9 + 1.6*u), .50, (0, -64, 14 - 30*u), .004), aparece('FxMareo', t, h + .70, 3.50, V(0, 1.42, _ZC - .62), (0, 220*t, 0), 1.2)))
def _r_cat(t):
    h = 2.36; z = _ZC + .10; f = lambda u: vuelo(u, h, .60, .85, z, 1.55); return [R.mezcla(g_(t, z), pose(SUSTO, lugar=(0, 0, z), cabeza=(-30*sube(t, 1.6, 1.9)*(1 - sube(t, 2.1, 2.3)), 0, 0)), sube(t, 1.52, 1.68))] if t < h else [f(t) if t < h + 1.20 else se_para(t, h + 1.20, f(h + 1.20), g_(t, z + 1.75))]
RIVAL['Catapulta'] = _r_cat

GOLPES['Molinete'] = (1.52, 1.97, 2.42)
@pelea
def molinete(t):
    """Toma la lanza por el pomo y gira y gira. Miga, que ya sabe, se acuesta. Al parar, el que sigue girando es él."""
    h1, h2, h3 = GOLPES['Molinete']; y = float(ks(t, (0, 0), (.60, 62, 's'), (.98, 74, 's'), (h1, 0, 'a'), (h3, -720, 'l'), (h3 + .34, -900, 'd'), (h3 + .62, -1080, 'd'), (99, -1080))); gi = pulso(t, .98, h1, h3 + .1, h3 + .5)
    PR = con(GUARDIA, cad=(0, -.10, 0), cadg=(4, 0, 0), panza=(0, 0, 0), pecho=(-4, 0, 0), cab=(0, -30, 0), parp=(.05, .30), lanza=lan((.52, 1.02, .50), (.0, .10, 1)), manos=dict(D=agarra('D', .0, 6, codo=(1, -.2, -.2)), I=mano((-.64, 1.05, .26), 'cuerpo', (-.20, .10, 1), (.95, 0, .1), (-1, -.4, -.3), .8)), pies=dict(D=pie(.08, 0, .02, giro=20), I=pie(-.08, 0, .02, giro=-20)))
    GI = con(PR, cad=(0, -.12, 0), cadg=(-6, 0, 0), pecho=(-6, 0, 0), cab=(6, 0, 0), aprieta=.0, boca=14, parp=(.05, .05), lanza=lan((.26, 1.02, .86), (-.02, .02, 1)), manos=dict(D=agarra('D', -.20, 6, codo=(1, -.2, -.2)), I=mano((-.86, 1.10, .0), 'cuerpo', (-1, .1, 0), (0, 0, 1), (-1, -.4, -.3), .8)), cola=(48, 16, 10, 0), bigote=(-10, 20), orejas=((10, 40), (10, 40)))
    k = (t - h3 - .5)*TAU/.62; MA = con(GUARDIA, cad=(.06*math.sin(k), -.08, .03*math.cos(k)), cadg=(4*math.cos(k), 0, 6*math.sin(k)), pecho=(4*math.cos(k), 0, -6*math.sin(k)), panza=(0, 0, 0), cab=(6*math.cos(k), 0, 14*math.sin(k)), mareo=1.0, boca=12, lengua=.8, parp=(-.1, -.1), bigote=(-20, 14), lanza=lugar('mundo', (.74, .605, .44), (6*math.cos(k), 0, 4*math.sin(k))), manos=dict(D=agarra('D', .42, 24, codo=(1, -.2, -.6)), I=mano((-.62, .78, .30), 'cuerpo', (.30, -.60, .6), (.85, 0, -.4), (-1, -.3, -.4), .5)), pies=dict(D=pie(.08, 0, .04, giro=20), I=pie(-.08, 0, -.04, giro=-20)))
    p = sec(t, (0, GUARDIA), (.52, PR), (.94, con(PR, cad=(0, -.16, -.02), pecho=(-4, 14, 0))), (h1 - .06, GI, 'a'), (h3 + .30, GI), (h3 + .62, MA), (3.45, MA), (3.90, GUARDIA)); L = pasos_en(t, .10, .55, 2); f = (t - h1 + .3)*4.4
    if gi > .02: s = math.sin(math.pi*f); p = con(p, pies=mezcla(p['pies'], dict(D=pie(-.10, .05*max(0, s), 0, talon=26, giro=6), I=pie(.10, .05*max(0, -s), 0, talon=26, giro=-6)), gi))
    p = gira(p, y if y > -1079 else 0, L if t < .6 else dict(D=0, I=0)); ac = pulso(t, 1.02, 1.24, h3 + .30, h3 + .60)
    gol = [une(estalla(5 + i, t, a, (-.10 + .1*i, 1.10, 2.05), .60), palabra('FxZas', t, a, a + .30, (-.1, 1.95, 2.05), .5, (0, -64, 0), .008) if i != 1 else {}) for i, a in enumerate((h1, h2, h3))]
    return con(base(t, p), viento=tuple(ry(math.radians(y)) @ V(3.0*gi, 0, -1.0*gi)), miga=dict(alto=-.115*ac, cab=(16*ac - 2, 0, 0), incl=(4*ac, 0, 0), patas={(l, k_): (LAD[l]*.07*ac, 0, (.05 if k_ == 1 else -.06)*ac) for l in 'DI' for k_ in (1, 2)}, brazos=dict(D=tuple(V(.05, .02, .12)*(1 - ac) + V(.055, .115, .06)*ac), I=tuple(V(-.05, .02, .12)*(1 - ac) + V(-.055, .115, .06)*ac)), antenas=((-60*ac, 20*ac),)*2, ojos='cierra' if ac > .7 else 'abre'), fx=une(marca(0, t, .10, h1, 0, 0, 2.80), arma(0, t, 'Molinete', .9), arma(1, t, 'Molinete_b', .9), arma(3, t, 'Molinete_c', .9), *gol))
def _r_mol(t):
    h1, h2, h3 = GOLPES['Molinete']; z = 2.10; k = [pulso(t, a, a + .05, a + .12, a + .40) for a in (h1, h2)]; P = R.mezcla(g_(t, z), pose(RGO, lugar=(0, 0, z + .10)), max(k)); return [P if t < h3 else _empuja(t, h3, z, 1.6, .55)]
RIVAL['Molinete'] = _r_mol

# ============================================================================== HONOR
GOLPES['Guantazo'] = (1.42,)
@pelea
def guantazo(t):
    """El reto, como manda el libro: se saca un guante, lo muestra, y te lo pega en la cara."""
    h, so, la = 1.42, .56, 1.14; zr = 3.60; SAC = con(GUARDIA, cad=(0, 0, -.02), cadg=(0, 0, 0), panza=(0, 0, 0), pecho=(-6, 0, 0), cab=(6, -8, 0), parp=(.44, .44), manos=dict(D=mano((.10, 1.16, .60), 'cuerpo', (-.60, .55, .55), (-.4, .2, -1), (1, -.5, 0), .1), I=mano((-.12, 1.12, .60), 'cuerpo', (.75, .25, .35), (.2, .1, -1), (-1, -.5, 0), .75))); MU = con(SAC, cab=(-14, -4, 0), pecho=(-10, -8, 0), parp=(.52, .52), cejas=((.012, -4), (.002, 8)), manos=dict(D=mano((.52, 1.62, .46), 'cuerpo', (-.10, .95, .25), (-.7, 0, -.6), (1, -.4, -.3), .75), I=E_GU))
    W1 = con(MU, cad=(0, -.05, -.08), pecho=(-6, -26, 0), cab=(0, 24, 0), manos=dict(D=mano((.80, 1.56, -.06), 'cuerpo', (.35, .75, -.55), (0, .3, 1), (1, -.2, -.6), .7))); TI = con(GUARDIA, cad=(0, -.06, .06), cadg=(10, 10, 0), pecho=(8, 24, 0), cab=(0, -30, 0), boca=14, manos=dict(D=mano((.24, 1.36, .86), 'cuerpo', (-.20, .10, 1), (-.3, -1, 0), (1, -.2, -.2), .0))); SE = con(GUARDIA, cad=(0, -.02, 0), cadg=(0, 4, 0), pecho=(-8, 10, 0), cab=(-8, -14, 0), boca=12, parp=(.24, .24), bigote=(20, 16), manos=dict(D=mano((.22, 1.30, .84), 'cuerpo', (-.05, .02, 1), (-1, -.1, 0), (1, -.4, -.2), .55, .9), I=mano((-.50, 1.00, .30), 'cuerpo', (.60, .0, .55), (.70, 0, -.6), (-1, -.4, -.3), .8)))
    p = sec(t, (0, GUARDIA), (.34, SAC), (so, con(SAC, pecho=(-6, 6, 0))), (so + .12, MU, 'd'), (.94, MU), (la - .08, W1), (la, TI, 'a'), (la + .20, TI), (1.76, SE, 'r'), (1.94, con(SE, boca=4)), (2.06, con(SE, boca=14)), (2.34, SE), (3.0, GUARDIA)); p = con(p, lanza=cadena(t, GUARDIA['lanza'], (.02, .30, lugar('mundo', (.86, .605, .10), (0, 0, 0))), (2.52, 2.84, GUARDIA['lanza'])))
    P = RIVAL['Guantazo'](t)[0]; c = cabeza_de(P, (0, .20, .30))
    def fx(a):
        o = {}; M, Rm = a.F['D'][1], a.F['D'][0]
        if so - .06 < t < la: k = sube(t, so - .06, so + .04); o['FxGuante'] = dict(p=M + Rm @ V(0, .10, .10), g=Rm @ rx(math.radians(-70 + 20*math.sin(t*9))) @ ry(math.radians(180)), s=1.35*k)
        elif la <= t < h + .75: u = lim((t - la)/(h - la)); u2 = lim((t - h)/.60); q0 = a.F['D'][1]; x = salto_(V(.26, 1.42, 1.02), c, u, .22) if t < h else salto_(c, V(-.34, .10, zr - .10), u2, .30); o['FxGuante'] = dict(p=x, g=(360*2.2*u + 80*u2, 0, 60*u + 160*u2), s=1.35*(1 - sube(t, h + .60, h + .74)) + .002)
        return une(o, franja(t, .30, h, 0, .60, 3.35, .90), estalla(1, t, h, c, .60), palabra('FxPaf', t, h, h + .46, c + V(-.05, .72, 0), .52, (0, -64, 0), .010), icono('FxReto', t, 1.66, 2.95, P, 1.05, .66))
    return con(base(t, p), fx=fx)
RIVAL['Guantazo'] = lambda t: [pose(recibe(t, 1.42, en_guardia(t), 3.60, .18, .8), cabeza=(recibe(t, 1.42, en_guardia(t), 3.6, .18, .8)['cabeza'][0], recibe(t, 1.42, en_guardia(t), 3.6, .18, .8)['cabeza'][1] + 52*pulso(t, 1.42, 1.47, 1.56, 1.95), 0), ojos=1 if 1.95 < t < 2.5 else recibe(t, 1.42, en_guardia(t), 3.6, .18, .8)['ojos'])]

GOLPES['Titulos'] = (2.02,)
@pelea
def titulos(t):
    """«Don Rodela, caballero sin caballo, señor de...» El pergamino rueda y rueda. Se duerme Miga, se duerme el jugador... y se duerme él. ¡CLANC!"""
    h, a0 = 2.02, .52; zr = 3.10; cl = 3.62; LE = con(GUARDIA, cad=(0, 0, -.02), cadg=(0, 0, 0), panza=(0, 0, 0), pecho=(-8, 0, 0), cab=(6, 6, 0), mira=(6, -8), parp=(.46, .46), cejas=((.016, -6), (.016, -6)), bigote=(12, 12), manos=dict(D=mano((.20, 1.42, .66), 'cuerpo', (-.20, .80, .40), (-.3, .2, -1), (1, -.5, -.1), .6), I=mano((-.62, .92, .30), 'cuerpo', (.40, .0, .75), (.85, 0, -.45), (-1, -.4, -.3), .75)), pies=dict(D=pie(.03, 0, .02, giro=14), I=pie(-.03, 0, .02, giro=-14)))
    ha = abs(math.sin(t*15))*pulso(t, a0, a0 + .1, 2.55, 2.75); DO = con(LE, cab=(26, 6, 10), paz=1.0, cad=(0, -.05, 0), pecho=(6, 0, 0), boca=5, manos=dict(D=mano((.30, 1.02, .62), 'cuerpo', (-.20, .30, .80), (-.3, .2, -1), (1, -.5, -.1), .4))); DE_ = con(LE, cab=(-10, 0, 0), parp=(-.35, -.35), pup=.55, cejas=((.026, -10), (.026, -10)), bigote=(40, 24), orejas=((-14, 0), (-14, 0)))
    p = sec(t, (0, GUARDIA), (.40, LE), (.52, con(LE, pecho=(-14, 0, 0), cab=(-6, 6, 0))), (.66, LE), (1.3, con(LE, cab=(8, -8, 0))), (1.9, con(LE, cab=(6, 10, 0))), (2.50, con(LE, parp=(.62, .62))), (3.10, DO), (cl - .02, con(DO, cab=(34, 6, 12))), (cl + .12, DE_, 'd'), (4.10, con(DE_, parp=(0, 0))), (4.90, GUARDIA)); p = con(p, boca=p['boca'] + 13*ha, lengua=0, lanza=cadena(t, GUARDIA['lanza'], (.02, .32, lugar('mundo', (.86, .605, .10), (0, 0, 0))), (4.24, 4.62, GUARDIA['lanza']))); v = clanc(t, (cl, 4.30))
    n = 7; un = float(ks(t, (a0, 0), (h - .06, 1, 's'))); re = sube(t, 4.04, 4.42); L_ = un*3.42*(1 - re); fx = {}
    for i in range(n):
        q = lim((L_ - .5*i)/.5)
        if q > .02: fx[f'FxTira{i}'] = dict(p=(.0, .004, .62 + .5*i), g=(0, 0, 0), s=(1.0, 1, q))
    if .02 < L_: fx['FxRodillo'] = dict(p=(0, .078, .62 + L_), g=(math.degrees(L_/.078) % 360, 0, 0), s=1)
    zzz = lambda i, t0, P0: aparece(f'FxZeta{i}', t, t0, t0 + .9, np.asarray(P0) + V(.18*(t - t0), .45*(t - t0), 0), (0, -64, 12), 1.5, .2, .3); P = RIVAL['Titulos'](t)[0]; c = cabeza_de(P, (0, .45, 0)); mi_ = pulso(t, 1.35, 1.7, cl, cl + .1); su = campana(t, cl + .06, .12)
    def fx_(a):
        o = dict(fx); hj = pulso(t, .30, .44, 4.02, 4.20)
        if hj > .02: Rm = a.F['D'][0]; o['FxHoja0'] = dict(p=a.F['D'][1] + V(-.10, .06, .02), g=ry(math.radians(180)) @ rx(math.radians(12)), s=.95*hj)
        return une(o, marca(0, t, .56, h, 0, zr, 1.30), zzz(0, h + .10, c), zzz(1, h + .45, c), zzz(2, 1.75, a.pos['MiCabeza'] + V(0, .25, 0)), palabra('FxClanc', t, cl, cl + .50, (-.10, 2.45, .5), .55, (0, -64, 0), .010))
    return con(base(t, p), visera=v, miga=dict(cab=(24*mi_ - 2 - 14*su, 8*mi_, 10*mi_), ojos='cierra' if .6 < mi_ else 'abre', parp=(.24 + .6*mi_,)*2, incl=(3*mi_*math.sin(t*2), 0, 3*mi_*math.sin(t*2.6)), brazos=dict(D=tuple(V(.05, .02, .12)*(1 - mi_) + V(.04, -.11, .04)*mi_), I=tuple(V(-.05, .02, .12)*(1 - mi_) + V(-.04, -.11, .04)*mi_)), alto=.03*su, antenas=((-24*mi_, 14*mi_),)*2), fx=fx_)
def _r_tit(t):
    h = 2.02; z = 3.10; so = sube(t, 1.0, 1.9); BO = pose(RG, cuerpo=(2, 6, 0), cabeza=(8 + 8*abs(math.sin(t*2.4)), 0, 6*math.sin(t*2.0)), brazo_d=(-20, 0, 8), brazo_i=(-16, 0, -8), codo_d=(-30, 0, 0), codo_i=(-26, 0, 0), ojos=3, boca=3); DU = pose(BO, cuerpo=(16, 0, 4*math.sin(t*2.2)), cabeza=(38, 0, 10), brazo_d=(-6, 0, 6), brazo_i=(-6, 0, -6), codo_d=(-8, 0, 0), codo_i=(-8, 0, 0), ojos=5, boca=0); P = R.mezcla(R.mezcla(en_guardia(t), BO, so), DU, sube(t, h - .05, h + .15)); return [pose(R.mezcla(R.mezcla(P, pose(SUSTO), pulso(t, 3.60, 3.68, 3.80, 4.0)), en_guardia(t), sube(t, 3.74, 4.05)), lugar=(0, 0, z))]
RIVAL['Titulos'] = _r_tit

GOLPES['Lenguazo'] = (1.30, 1.98)
@pelea
def lenguazo(t):
    """Se tapa la boca. No sirve de nada. Mientras la lengua te arrastra, él pide mil disculpas."""
    h, tr = GOLPES['Lenguazo']; zr = 4.00; re = pulso(t, .34, .46, h - .16, h - .10); q = math.sin(t*70)*re; TA = con(GUARDIA, cad=(0, -.04, -.04), cadg=(4, 0, 0), pecho=(4, 0, 0), cab=(6, 0, 0), parp=(-.30, -.30), pup=.70, cejas=((.026, -18), (.026, -18)), bigote=(6, 6), orejas=((-10, 20), (-10, 20)), manos=dict(D=mano((.05, 1.42, .86), 'cuerpo', (-.55, .60, -.25), (-.2, -.1, -1), (1, -.5, .1), .15), I=mano((-.10, 1.36, .84), 'cuerpo', (.60, .55, -.25), (.2, -.1, -1), (-1, -.5, .1), .15)))
    SU = con(TA, cad=(0, -.04, .04), cadg=(12, 0, 0), pecho=(10, 0, 0), cab=(-6, 0, 0), cabp=(0, 0, .06), boca=26, manos=dict(D=mano((.62, 1.44, .56), 'cuerpo', (.55, .55, .5), (-.3, .3, -.9), (1, -.3, -.3), .0), I=mano((-.62, 1.40, .56), 'cuerpo', (-.55, .55, .5), (.3, .3, -.9), (-1, -.3, -.3), .0))); TI = con(SU, cad=(0, -.12, -.16), cadg=(-8, 0, 0), pecho=(-8, 0, 0), cab=(4, 0, 0)); PE = con(GUARDIA, cad=(0, -.06, -.06), cadg=(16, 0, 0), panza=(4, 0, 0), pecho=(12, 0, 0), cab=(10, 0, 0), parp=(.22, .22), ceno=(-12, -12), cejas=((.022, -20), (.022, -20)), boca=8, bigote=(-14, -10), manos=dict(D=mano((.09, 1.18, .74), 'cuerpo', (-.10, .85, .45), (-1, 0, 0), (1, -.6, -.1), .0), I=mano((-.09, 1.18, .74), 'cuerpo', (.10, .85, .45), (1, 0, 0), (-1, -.6, -.1), .0)))
    k = float(ks(t, (h - .14, .03), (h, 1, 'a'), (tr, 1), (tr + .30, .0, 'd'))) if t > h - .14 else 0; p = sec(t, (0, GUARDIA), (.32, TA, 'd'), (h - .18, con(TA, cab=(12, 0, 0), cad=(0, -.08, -.08))), (h - .06, SU, 'a'), (h + .12, SU), (tr - .10, TI), (tr + .10, TI), (tr + .36, PE), (2.90, PE), (3.40, GUARDIA)); re_ = pulso(t, tr + .4, tr + .5, 2.80, 2.95); p = con(p, cab=tuple(np.asarray(p['cab'], float) + V(3*q + 8*abs(math.sin(t*7))*re_, 2*q, 0)), pecho=tuple(np.asarray(p['pecho'], float) + V(1.5*q + 5*abs(math.sin(t*7))*re_, 0, 0)), boca=p['boca'] + 8*re_*abs(math.sin(t*13)))
    li = lugar('mundo', (.86, .605, .10), (0, 0, 0)); p = con(p, lanza=cadena(t, GUARDIA['lanza'], (.0, .24, li), (2.90, 3.24, GUARDIA['lanza'])), escudo=cadena(t, lugar('brazo'), (.0, .26, lugar('mundo', (.98, .37, .36), ejes((.0, 1, -.30), (.10, .3, 1)))), (2.90, 3.24, lugar('brazo')))); P = RIVAL['Lenguazo'](t)[0]; pe = jugador().punto(P, 'cuerpo', (0, .36, .26))
    fac = pulso(t, h - .02, h + .14, 2.5, 2.8); return con(base(t, p), lame=dict(a=lugar('mundo', tuple(pe)), k=k, sube=.10*(1 - lim((t - h)/.2)), onda=.12*pulso(t, h, h + .06, h + .2, h + .4), mano=1, g=1.9) if k > .02 else None, miga=dict(cab=(10*fac - 2, 0, 0), brazos=dict(D=tuple(V(.05, .02, .12)*(1 - fac) + V(.012, .135, .150)*fac), I=(-.05, .02 - .10*fac, .12 - .06*fac)), ojos='cierra' if fac > .7 else 'abre'), fx=une(franja(t, .36, h, 0, .60, 3.75, .90), estalla(6, t, h, pe + V(0, 0, -.05), .55), palabra('FxPerdon', t, h + .22, h + 1.30, (0, 2.62, .55), .74, (0, -64, 0), .006), icono('FxLento', t, tr + .10, 3.35, P, 1.3, .60), *[aparece(f'FxGotita{i}', t, .42 + .28*i, .84 + .28*i, V((-.30, .30, -.26)[i], 1.98, .30), (0, 0, (24, -24, 30)[i]), 1.4) for i in range(3)]))
def _r_len(t):
    h, tr = GOLPES['Lenguazo']; z = 4.0; k = float(ks(t, (h + .16, 0), (tr, 1, 's'))); zz = z - 2.35*k; AR = pose(RGO, cuerpo=(20, 0, 0), cabeza=(-24, 0, 0), brazo_d=(-104, 0, 26), brazo_i=(-104, 0, -26), pierna_d=(-34, 0, 6), pierna_i=(-20, 0, -6), rod_d=6, rod_i=10, planta_d=30, planta_i=22, ojos=1, boca=5); P = R.mezcla(en_guardia(t), RGO, pulso(t, h, h + .05, h + .10, h + .26)); P = R.mezcla(P, AR, pulso(t, h + .12, h + .26, tr, tr + .20)); MO = pose(RG, cuerpo=(14, 8*math.sin(t*3), 0), cabeza=(16, 0, 6), brazo_d=(-24, 0, 26), brazo_i=(-24, 0, -26), codo_d=(-20, 0, 0), codo_i=(-20, 0, 0), ojos=3, boca=3); return [pose(R.mezcla(P, MO, pulso(t, tr + .10, tr + .30, 2.95, 3.30)), lugar=(0, .10*campana(t, tr - .1, .12), zz))]
RIVAL['Lenguazo'] = _r_len

def corre_hor(i, t, a, b, A, B_, arco_=0.0, tam=.24, ritmo=26.0):
    """La hormiga i corre de A a B_ entre a y b. Devuelve (punto, giro, tamaño)."""
    A, B_ = np.asarray(A, float), np.asarray(B_, float); u = lim((t - a)/(b - a)); d = B_ - A; p = A + d*u + V(d[2], 0, -d[0])*arco_*math.sin(math.pi*u); v = d + V(d[2], 0, -d[0])*arco_*math.pi*math.cos(math.pi*u); g = math.degrees(math.atan2(v[0], v[2])); w = ritmo*t + i*1.7
    return p + V(0, .020*abs(math.sin(w)), 0), ry(math.radians(g + 8*math.sin(w))) @ rz(math.radians(6*math.sin(w))), tam*min(1, u*9 + .02)
def pone_hor(o, i, q): o[f'FxHor{i}'] = dict(p=q[0], g=q[1], s=max(.002, q[2]))
def silba(t, a, b, p0, q0):
    """Miga silba: las dos manos a la boca. Devuelve sus brazos y la boca."""
    k = pulso(t, a, a + .12, b - .06, b + .08); return dict(brazos=dict(D=tuple(V(*p0)*(1 - k) + V(-.022, .105, .165)*k), I=tuple(V(*q0)*(1 - k) + V(.022, .105, .165)*k)), boca='habla' if k > .7 else 'seria', alto=.018*k)
BM = dict(D=(.05, .02, .12), I=(-.05, .02, .12))

GOLPES['Colonia'] = (1.62, 2.86)
_NC, _ZL = 40, 4.10
def _zc_col(t): return float(ks(t, (1.80, _ZL), (2.74, 1.62, 's')))
@pelea
def colonia(t):
    """Miga silba. De dos hoyos sale la familia entera, se te mete debajo y te lleva en andas hasta él, que te estaba esperando."""
    h, h2 = GOLPES['Colonia']; HO = (V(-.72, 0, 1.12), V(.74, 0, 1.02)); ESP = con(GUARDIA, cad=(0, 0, -.02), cadg=(0, 0, 0), panza=(0, 0, 0), pecho=(-6, 0, 0), cab=(-6, 0, 0), parp=(.44, .44), cejas=((.010, 0), (.010, 0)), bigote=(16, 20), lanza=lugar('mundo', (.86, .605, .10), (0, 0, 0)), manos=dict(D=agarra('D', .16, 24, codo=(1, -.1, -.6)), I=E_BAJO)); AL = con(ESP, pecho=(-10, -10, 0), cab=(16, 6, 0), manos=dict(I=mano((-.36, 1.62, .46), 'cuerpo', (.45, .75, .25), (.35, .2, -.9), (-1, -.3, -.2), .85))); BO = con(ESP, cad=(0, -.05, .04), cadg=(8, 0, 0), pecho=(12, 8, 0), cab=(18, -4, 0), boca=8, manos=dict(I=mano((-.12, 1.18, .86), 'cuerpo', (.85, .10, .45), (.25, .55, -.8), (-1, -.3, -.1), .85)))
    p = sec(t, (0, GUARDIA), (.36, ESP), (2.40, ESP), (2.66, AL, 'd'), (h2, BO, 'a'), (h2 + .18, BO), (3.36, con(ESP, bigote=(20, 24))), (4.10, GUARDIA)); p = con(p, lanza=cadena(t, GUARDIA['lanza'], (.02, .34, lugar('mundo', (.86, .605, .10), (0, 0, 0))), (3.56, 3.92, GUARDIA['lanza'])))
    X0 = ruta(t, (0, M1_), (.02, M1_), (.30, (-.98, .46, 10)), (3.40, (-.98, .46, 10)), (3.80, M1_)); si = silba(t, .26, .62, BM['D'], BM['I']); se = pulso(t, 1.0, 1.15, 2.6, 2.8); m_ = {**X0, **si, 'cab': (-2 - 10*pulso(t, .3, .4, .6, .7), 8*se, 0), 'parp': (.22 + .12*se,)*2}
    if se > .02: m_['brazos'] = dict(D=tuple(V(*BM['D'])*(1 - se) + V(.04, .03 + .05*math.sin(t*11), .15)*se), I=tuple(V(*BM['I'])*(1 - se) + V(-.055, -.09, .02)*se))          # dirige con la mano, como un capataz
    o = {}; zc = _zc_col(t)
    for i in range(_NC):
        ho = HO[i % 2]; r = .92*math.sqrt((i + .5)/_NC); a = 2.399*i; s_ = V(r*math.sin(a)*.62, 0, r*math.cos(a)); t0 = .52 + .017*i; t1 = 1.18 + .011*i; b0 = 2.96 + .008*(_NC - i); b1 = b0 + .52
        if t < t0: continue
        if t < t1: q = corre_hor(i, t, t0, t1, ho + V(.1*math.sin(i), 0, .1*math.cos(i)), V(0, 0, _ZL) + s_, .16*math.sin(i*2.1))
        elif t < b0: w = 26*t + i*1.7; mv = pulso(t, 1.78, 1.9, 2.64, 2.76); q = (V(0, .02*abs(math.sin(w))*(.3 + .7*mv), zc) + s_, ry(math.radians((180 if mv > .1 else math.degrees(a)*0 + 180) + 10*math.sin(w))) @ rz(math.radians(6*math.sin(w))), .24)
        elif t < b1: q = corre_hor(i, t, b0, b1, V(0, 0, zc) + s_, ho, .10*math.sin(i*1.3)); q = (q[0], q[1], .24*(1 - sube(t, b1 - .08, b1)))
        else: continue
        pone_hor(o, i, q)
    P = RIVAL['Colonia'](t)[0]; c = cabeza_de(P, (0, .28, .1)); return con(base(t, p), miga=m_, fx=une(marca(0, t, .46, h, 0, _ZL, 1.10), hoyo(0, t, .42, 3.86, *HO[0][[0, 2]], .34), hoyo(1, t, .46, 3.86, *HO[1][[0, 2]], .34), terrones(t, .44, (-.72, .05, 1.12), 0, 5, .5), terrones(t, .48, (.74, .05, 1.02), 5, 5, .5, sem=2), o, estalla(0, t, h2, c, .60), palabra('FxPaf', t, h2, h2 + .46, c + V(-.05, .85, 0), .50, (0, -64, 0), .010)))
def _r_col2(t):
    h, h2 = GOLPES['Colonia']; zc = _zc_col(t); w = lim((t - h)/.24); LL = pose(TIRADO, cabeza=(20 + 8*math.sin(t*14), 16*math.sin(t*9), 0), brazo_d=(-40 + 30*math.sin(t*15), 0, 70), brazo_i=(-40 - 30*math.sin(t*15), 0, -70), pierna_d=(-30 + 24*math.sin(t*16), 0, 8), pierna_i=(-30 - 24*math.sin(t*16), 0, -8), ojos=1, boca=5)
    if t < h: return [R.mezcla(g_(t, _ZL), pose(SUSTO, lugar=(0, 0, _ZL), cabeza=(26, 0, 0)), sube(t, 1.10, 1.28))]
    L = pose(R.mezcla(RGO, LL, w), lugar=(0, .16*w + .10*4*w*(1 - w) + .018*math.sin(t*26) - .27*w + .18*w, zc + .10*w), girar=(-88*w, 0, 0), piso=False)
    if t < h2: return [L]
    u = lim((t - h2)/.40); T0 = pose(TIRADO, lugar=(0, .16*(1 - u) + 4*.16*u*(1 - u) - .09*(1 - u) - .27*u*1.0, zc + .10 + .30*u), girar=(-88, 0, 0), piso=False); T0 = pose(T0, lugar=(0, max(T0['lugar'][1], -.27), T0['lugar'][2])); return [T0 if t < h2 + .55 else se_para(t, h2 + .55, T0, g_(t, zc + .45), .60)]
RIVAL['Colonia'] = _r_col2

GOLPES['Lluvia'] = (1.55, 1.77, 1.99, 2.21, 2.43)
_PL = ((0, 3.0), (-.78, 3.50), (.62, 3.62), (.10, 2.62), (-.72, 2.55))          # dónde cae cada una
def _anda_ll(t):
    q = ks(t, (1.10, (0, 3.0)), (1.46, (-.74, 3.44)), (1.52, (-.74, 3.44)), (1.72, (.52, 3.60)), (1.76, (.52, 3.60)), (1.95, (.18, 2.74)), (2.24, (.12, 2.64))); return float(q[0]), float(q[1])
@pelea
def lluvia(t):
    """Levanta la lanza y el honor responde: cinco lanzas de luz, una detrás de otra."""
    G = GOLPES['Lluvia']; AL = con(GUARDIA, cad=(0, -.10, -.02), cadg=(4, 0, 0), panza=(0, 0, 0), pecho=(-4, 0, 0), cab=(-10, 0, 0), lanza=lan((.34, 1.10, .52), (-.02, 1, .12), (-1, 0, .1)), manos=dict(D=agarra('D', .0, 20, codo=(1, -.4, -.4)), I=E_GU)); AR = con(AL, cad=(0, .03, 0), pecho=(-14, 0, 0), cab=(-26, 0, 0), boca=14, lanza=lan((.36, 1.80, .30), (-.02, 1, .04), (-1, 0, .1)), manos=dict(I=mano((-.62, 1.48, .22), 'cuerpo', (-.10, .85, .4), (.9, 0, -.2), (-1, -.2, -.3), .8)), orejas=((-10, 0), (-10, 0)))
    p = sec(t, (0, GUARDIA), (.40, AL), (.62, con(AL, cad=(0, -.16, -.02))), (.84, AR, 'r'), (2.50, AR), (2.90, AL), (3.70, GUARDIA)); te = math.sin(t*60)*pulso(t, .84, .95, 2.45, 2.6); p = con(p, viento=(0, 2.2*pulso(t, .7, .9, 2.4, 2.7), 0))
    def fx(a):
        R_, o, _ = a.F['lanza']; tip = o + R_ @ V(0, 1.96, 0); q = {}; ca = pulso(t, .46, .82, 2.40, 2.62)
        q.update(estalla(4, t, .84, tip, .9, .30)); [q.update(anillo(i, t, .84 + .16*i, tip, (.10, .75), .5, (90, 0, 0), .8)) for i in range(3)]
        if ca > .02:
            for i in range(6): u = (t*1.6 + i/6) % 1; q[f'FxRayo{i}'] = dict(p=o + R_ @ V(.10*math.sin(i*1.05 + t*7), -.4 + 2.1*u, .10*math.cos(i*1.05 + t*7)), g=R_, s=(1.0, max(.02, .34*ca*math.sin(math.pi*u)), 1.0))
        for i, (h, (x, z)) in enumerate(zip(G, _PL)):
            q.update(marca(i, t, h - 1.10, h, x, z, .62)); q.update(estalla(i if i < 4 else 5, t, h, (x, .25, z), .62)); q.update(onda(i % 4, t, h, x, z, .75, .32)) if i % 2 == 0 or t > h + .33 else None
            if h - .26 < t < h + .85: u = lim((t - h + .26)/.26); vi = math.exp(-7*(t - h))*math.sin((t - h)*60)*5 if t > h else 0; k = 1 - sube(t, h + .60, h + .84); q[f'FxLanzaL{i}'] = dict(p=(x + .10, 6.2*(1 - u*u) - .16*(u >= 1), z), g=(4 + vi, 0, -3 + vi*.6), s=(max(.02, k), 1, max(.02, k)))
        q.update(terrones(t, G[3], (.10, .05, 2.62), 0, 6, .6)); return q
    return con(base(t, p), miga=dict(cab=(-2 - 20*pulso(t, .9, 1.1, 2.3, 2.6), 0, 0), antenas=((-10*pulso(t, .9, 1.1, 2.3, 2.6), 0),)*2), fx=fx)
def _r_llu(t):
    G = GOLPES['Lluvia']; x, z = _anda_ll(t); h = G[3]; v = V(*(np.array(_anda_ll(t + .02)) - np.array(_anda_ll(t - .02))), 0)/.04; vel = math.hypot(v[0], v[1]); k = min(1, vel/1.2)*(t < h); mi = math.degrees(math.atan2(v[0], v[1])) if vel > .3 else 180; mi = mi if mi >= 0 else mi + 360; P = pose(R.mezcla(g_(t), camina(t, 1.9, SUSTO), k), mira=180*(1 - k) + mi*k)
    if t < h: return [pose(P, lugar=(x, 0, z), cabeza=(P['cabeza'][0] - 24*pulso(t, .7, .9, 1.1, 1.3), P['cabeza'][1], 0))]
    q = recibe(t, h, en_guardia(t), z, .45, 1.0, .7); return [pose(q, lugar=(x*(1 - sube(t, 2.9, 3.4)), 0, z + (q['lugar'][2] - z) + .30*sube(t, 2.9, 3.4)))]
RIVAL['Lluvia'] = _r_llu

GOLPES['Estandarte'] = (1.52,)
_ZE, _RE = 1.30, 2.20
@pelea
def estandarte(t):
    """Clava la lanza y declara el campo de honor. Adentro nadie corre: se pelea caminando, como corresponde."""
    h = 1.52; CL = lugar('mundo', (.12, .605, _ZE), (0, 0, 0)); UP = con(GUARDIA, cad=(0, .02, -.02), cadg=(0, 0, 0), panza=(0, 0, 0), pecho=(-14, 0, 0), cab=(-14, 0, 0), parp=(.10, .10), lanza=lugar('mundo', (.12, 1.42, .62), ejes((-.02, 1, -.12), (-1, 0, .1))), manos=dict(D=agarra('D', .30, 40, codo=(1, -.4, -.2)), I=agarra('I', -.10, -40, codo=(-1, -.4, -.2)))); DO = con(UP, cad=(0, -.24, .16), cadg=(24, 0, 0), pecho=(18, 0, 0), panza=(6, 0, 0), cab=(6, 0, 0), boca=14, aprieta=.0, lanza=CL, manos=dict(D=agarra('D', .30, 40, codo=(1, -.3, -.2)), I=agarra('I', .02, -40, codo=(-1, -.3, -.2))), pies=dict(D=pie(.06, 0, .20, giro=14), I=pie(-.06, 0, -.10, talon=16, giro=-14)))
    OR = con(GUARDIA, cad=(0, .01, .0), cadg=(0, 0, 0), panza=(0, 0, 0), pecho=(-12, 0, 0), cab=(-12, 0, 0), boca=0, parp=(.42, .42), bigote=(18, 18), lanza=CL, manos=dict(D=mano((.10, 1.10, .52), 'cuerpo', (-.85, .30, .10), (-.2, 0, -1), (1, -.6, .1), .1), I=E_BAJO)); ES2 = lugar('mundo', (-.86, .37, -.34), ejes((.0, 1, -.30), (-.3, .3, 1)))
    p = sec(t, (0, GUARDIA), (.42, con(UP, lanza=lugar('mundo', (.30, 1.00, .62), ejes((-.05, 1, .15), (-1, 0, .1))))), (.86, UP, 'd'), (h - .14, con(UP, cad=(0, .06, -.04), pecho=(-18, 0, 0))), (h, DO, 'a'), (h + .34, DO), (h + .62, con(OR, boca=16)), (h + 1.0, con(OR, boca=12)), (h + 1.2, OR), (3.00, OR), (3.60, GUARDIA)); p = con(p, escudo=cadena(t, lugar('brazo'), (.02, .30, ES2), (h + .30, h + .60, lugar('brazo'))), viento=(0, 3.0*pulso(t, h, h + .1, 2.8, 3.1), 0)); f = pulso(t, h, h + .24, 2.88, 3.22); sa = pulso(t, h + .5, h + .66, 2.7, 2.9); fx = {}
    if f > .02:
        fx['FxCampo'] = dict(p=(.12, .012, _ZE), g=(0, 26*t, 0), s=(_RE*f, 1, _RE*f))
        for i in range(6): a = TAU*(i/6) + t*.45; u = (t*.8 + i*.37) % 1; fx[f'FxRayo{i}'] = dict(p=(.12 + _RE*.97*math.sin(a), .02 + .25*u, _ZE + _RE*.97*math.cos(a)), g=(0, 0, 0), s=(1.0, max(.02, .75*f*math.sin(math.pi*u)), 1.0))
    P = RIVAL['Estandarte'](t)[0]; return con(base(t, p), miga=dict(brazos=dict(D=tuple(V(.05, .02, .12)*(1 - sa) + V(.075, .155, .085)*sa), I=tuple(V(-.05, .02, .12)*(1 - sa) + V(-.05, -.11, .02)*sa)), cab=(-2 - 6*sa, 0, 0)), fx=une(marca(0, t, .20, h, .12, _ZE, _RE), fx, onda(1, t, h, .12, _ZE, _RE*1.05, .42), polvareda(0, t, h, .12, _ZE, .8), estalla(4, t, h, (.12, .12, _ZE), .8), palabra('FxHonor', t, h + .42, h + 1.32, (0, 2.85, .55), .50, (0, -64, 0), .006), icono('FxLento', t, h + .20, 3.50, P, 1.3, .60)))
def _r_est(t):
    h = 1.52; z = 2.75; k = pulso(t, h + .10, h + .30, 3.05, 3.35); a = math.sin(TAU*(t - h)*.75); PE = pose(RG, cuerpo=(22, 5*a, 0), cabeza=(-8, 0, 4*a), brazo_d=(-30 - 18*a, 0, 12), codo_d=(-40, 0, 0), brazo_i=(-30 + 18*a, 0, -12), codo_i=(-40, 0, 0), pierna_d=(-30*a, 0, 3), rod_d=10 + 40*max(0, -math.cos(TAU*(t - h)*.75)), pierna_i=(30*a, 0, -3), rod_i=10 + 40*max(0, math.cos(TAU*(t - h)*.75)), planta_d=0, planta_i=0, ojos=4, boca=2); m0 = pulso(t, h + .10, h + .4, 3.05, 3.35); P = R.mezcla(g_(t), pose(RGO), pulso(t, h, h + .06, h + .12, h + .3)*.7); return [pose(R.mezcla(P, PE, k), lugar=(0, 0, z + .52*lim((t - h - .3)/1.3)), mira=180*(1 - m0) + 20*m0)]
RIVAL['Estandarte'] = _r_est

GOLPES['Muralla'] = (1.36, 1.98)
_SL = [k for k in range(12) if k not in (2, 6, 10)]          # doce lugares en la ronda y tres huecos
def _ra(t): return float(ks(t, (1.10, .95), (1.36, .95), (2.62, 5.2, 'l')))
@pelea
def muralla(t):
    """Tres golpes en el escudo, como quien llama a misa, y salen nueve de luz en ronda. Hay tres huecos."""
    h, h2 = GOLPES['Muralla']; B3 = (.50, .80, 1.10); LE = con(GUARDIA, cad=(0, -.03, -.02), cadg=(2, 0, 0), panza=(0, 0, 0), pecho=(-4, 6, 0), cab=(2, 6, 0), parp=(.30, .30), manos=dict(D=agarra('D', .0, 0, codo=(1, -.4, -.4)), I=mano((-.20, 1.20, .66), 'cuerpo', (.90, .20, .20), (.10, 0, -1), (-1, -.5, .1), .85)), lanza=lan((.62, 1.18, .66), (-.55, .75, .30), (-1, 0, .1))); GO = con(LE, pecho=(0, 14, 0), lanza=lan((.36, 1.18, .82), (-.60, .72, .35), (-1, 0, .1))); AB = con(GUARDIA, cad=(0, -.12, 0), cadg=(4, 0, 0), panza=(0, 0, 0), pecho=(-12, 0, 0), cab=(-8, 0, 0), boca=16, lanza=lan((.80, 1.30, .20), (.45, .85, .15), (-1, 0, .1)), manos=dict(D=agarra('D', .0, 0, codo=(1, -.3, -.4)), I=mano((-.82, 1.24, .22), 'cuerpo', (-.45, .50, .60), (.80, .1, -.45), (-1, -.2, -.3), .85)))
    K = [(0, GUARDIA), (.34, LE)]
    for b in B3: K += [(b - .09, con(LE, pecho=(-6, -2, 0))), (b, GO, 'a'), (b + .10, LE, 'd')]
    p = sec(t, *K, (h - .06, con(LE, cad=(0, -.10, 0), cab=(10, 0, 0))), (h + .06, AB, 'd'), (2.30, AB), (3.30, GUARDIA)); r = _ra(t); q = {}; v = sum(math.exp(-9*(t - b))*math.sin((t - b)*80) for b in B3 if t > b); p = con(p, escudo=lugar('brazo', (0, 0, 0), (3*v, 3*v, 0)))
    for i, k in enumerate(_SL):
        a = math.radians(30*k); n0 = i//3; en = sube(t, B3[n0] + .02, B3[n0] + .20); k_ = en*(1 - sube(t, 2.42, 2.62)); y = .50 + .03*math.sin(t*7 + i)
        if t < h: q[f'FxEscudoL{i}'] = dict(p=(math.sin(a)*r, y, math.cos(a)*r), g=(0, 30*k, 0), s=max(.002, .30*k_))
        elif t < 2.62: q[f'FxEscudoL{i}'] = dict(p=(math.sin(a)*r, y + .02, math.cos(a)*r), g=(-6, 30*k, 0), s=max(.002, k_*(.30 + .30*sube(t, h, h + .5))))
    fl = {}
    for j, k in enumerate((1, 0, 11, 3, 9, 6)):
        if k in (6,): continue
        a = math.radians(30*k); s_ = pulso(t, .30 + .05*j, .42 + .05*j, h, h + .12); d = 1.75 + .16*math.sin(t*9); fl[f'FxVa{j}'] = dict(p=(math.sin(a)*d, .004, math.cos(a)*d), g=(0, 30*k, 0), s=(.36*s_, 1, .36*s_)) if s_ > .02 else dict(s=.002)
    c = V(-.12, 1.20, .92); return con(base(t, p), miga=dict(alto=-.05*pulso(t, h - .1, h, h + .3, h + .6), brazos=dict(D=tuple(V(.05, .02, .12)*(1 - pulso(t, .4, .5, 1.2, 1.4)) + V(.085, .115, .06)*pulso(t, .4, .5, 1.2, 1.4)), I=tuple(V(-.05, .02, .12)*(1 - pulso(t, .4, .5, 1.2, 1.4)) + V(-.085, .115, .06)*pulso(t, .4, .5, 1.2, 1.4)))), fx=une(q, fl, marca(0, t, .16, h, 0, 0, 1.25), *[estalla(5 + i, t, b, c, .42) for i, b in enumerate(B3)], *[anillo(i, t, b, c, (.12, .60), .34, (0, 0, 0), .8) for i, b in enumerate(B3)], onda(1, t, h, 0, 0, 1.6, .40), estalla(0, t, h2, (0, .9, 2.72), .75), palabra('FxClang', t, h2, h2 + .48, (0, 2.10, 2.85), .52, (0, -64, 0), .010)))
RIVAL['Muralla'] = lambda t: [R.mezcla(_empuja(t, 1.98, 3.0, 2.0), pose(SUSTO, lugar=(0, 0, 3.0)), pulso(t, 1.42, 1.55, 1.95, 1.98))]

GOLPES['Caballo'] = (4.22, 5.36)
_ZQ, _YL = 4.52, LOMO[1] - .515 + .02          # dónde está el jugador, y cuánto sube él al quedar montado
JINETE = con(MONTADO, raiz=(0, 0, 0), cadg=(-2, 0, 0), panza=(4, 0, 0), pecho=(4, 0, 0), falda=60.0, pies=dict(D=pata(.24, .06, .16, talon=-14, punta=4, rod=(1.6, .3)), I=pata(-.24, .06, .16, talon=-14, punta=4, rod=(1.6, .3))), lanza=lan((.50, 1.00, .22), (-.10, .0, 1)))
def _z_cab(t): return float(ks(t, (3.40, 0), (4.22, 2.10, 'a'), (4.92, 6.30, 'l'), (5.36, 7.35, 'd'), (7.52, 7.35), (8.30, 0, 's')))
def _hoyos_cab(): return (V(-1.55, 0, -.55), V(1.45, 0, -.75), V(-1.25, 0, 1.15))
@pelea
def caballo_(t):
    """Sueña con un caballo desde chico. La colonia se lo arma debajo, hormiga por hormiga. Galopa, embiste... y se desarma. Él sigue de largo un momento más."""
    h, ca = GOLPES['Caballo']; z = _z_cab(t); HO = _hoyos_cab(); en = pulso(t, 2.62, 2.92, 3.02, 3.34); ga = pulso(t, 3.38, 3.6, 4.85, 5.0); f = (t - 3.40)*2.35 if t > 3.4 else 0.0; de = 4.62          # empieza a desarmarse
    su = float(ks(t, (.95, 0), (2.36, 1, 's'))); y_c = _YL*su; rp = -24*en; bo = (.10*math.sin(TAU*f) + .02)*KCAB*ga
    ca_ = lim((t - 5.12)/(ca - 5.12)); y = y_c + bo + .55*en if t < 5.12 else (_YL + .06)*(1 - ca_**2.0); ti = t >= ca; aw = sube(t, 5.10, ca)*(1 - sube(t, 8.02, 8.30))
    ASO = con(GUARDIA, cad=(0, -.04, 0), cadg=(4, 0, 0), panza=(0, 0, 0), pecho=(6, 0, 0), cab=(24, 0, 0), parp=(-.30, -.30), pup=.75, cejas=((.024, -10), (.024, -10)), bigote=(20, 14), boca=6, orejas=((-12, 0), (-12, 0)), manos=dict(D=agarra('D', .0, 6, codo=(1, -.4, -.6)), I=mano((-.78, 1.10, .26), 'cuerpo', (-.55, .20, .7), (.8, .2, .3), (-1, -.3, -.3), .8)), lanza=lan((.62, 1.16, .24), (.10, 1, .30), (-1, 0, .1)))
    FEL = con(JINETE, feliz=1.0, boca=16, cejas=((.016, -8), (.016, -8)), bigote=(20, 24), cab=(-4, 0, 0), lanza=lan((.62, 1.16, .24), (.10, 1, .30), (-1, 0, .1)), manos=dict(D=agarra('D', .0, 20, codo=(1, -.3, -.5)))); ENC = con(JINETE, pecho=(14, 0, 0), cab=(8, 0, 0), boca=20, lanza=lan((.60, 1.62, .24), (.06, 1, .20), (-1, 0, .1)), manos=dict(D=agarra('D', .0, 20, codo=(1, -.2, -.4)))); CAR = con(JINETE, cadg=(8, 0, 0), pecho=(14, 0, 0), cab=(-4, 0, 0), lanza=lan((.50, 1.00, .22), (-.13, -.22, 1))); COL = con(JINETE, cab=(30, 0, 0), parp=(-.35, -.35), pup=.55, cejas=((.030, -16), (.030, -16)), bigote=(40, 26), boca=10, pecho=(2, 0, 0), manos=dict(I=mano((-.86, 1.30, .20), 'cuerpo', (-.7, .5, .3), (.3, .3, .8), (-1, -.2, -.3), .1)))
    PT = con(PANZA, raiz=(0, 0, 0), girar=(0, 0, 0), cab=(34, 22*math.sin(t*4.4), 0), mareo=1.0, boca=10, lengua=.6, bigote=(-16, 14)); TRI = con(PANZA, raiz=(0, 0, 0), girar=(0, 0, 0), cab=(30, -30, -6), parp=(.40, .40), cejas=((.014, -20), (.014, -20)), agua=1.0, bigote=(-22, -16), orejas=((20, 40), (20, 40)))
    p = sec(t, (0, GUARDIA), (.30, con(GUARDIA, cad=(0, .02, 0), pecho=(-12, 0, 0), cab=(-12, 0, 0), boca=16, lanza=lan((.58, 1.60, .22), (.06, 1, .10), (-1, 0, .1)), manos=dict(D=agarra('D', 0, 20, codo=(1, -.2, -.4))))), (.80, con(GUARDIA, pecho=(-6, 0, 0), cab=(-6, 0, 0), lanza=lan((.58, 1.40, .22), (.06, 1, .10), (-1, 0, .1)), manos=dict(D=agarra('D', 0, 20, codo=(1, -.2, -.4))))), (1.12, ASO), (1.90, con(ASO, cab=(16, -30, 0))), (2.30, FEL), (2.60, FEL), (2.90, ENC), (3.06, ENC), (3.36, con(CAR, visera=1)), (4.92, CAR), (5.02, COL, 'd'), (5.14, COL), (ca + .04, con(PT, aprieta=1.0)), (ca + .30, PT), (6.70, PT), (7.05, TRI), (7.50, TRI), (8.10, TRI), (8.30, con(GUARDIA, cad=(0, -.10, 0), manos=LIBRE)), (8.60, GUARDIA))
    pi_ = pulso(t, 1.0, 1.9, 5.1, 5.2); ep = (0, .70 + 0, 0); g_x = rp + 6*math.cos(TAU*f)*ga; ro_ = -82 + 10*math.sin((t - ca)*7)*math.exp(-1.8*max(0, t - ca)) + 0; g_t = g_x*(1 - aw) + ro_*aw; ej = tuple(V(0, .52, 0)*(1 - aw) + CO*aw); rz_ = V(0, y, z)*(1 - aw) + V(0, y + (RC - CO[1])*lim(ca_*1.2) + .20*sube(t, 7.40, 7.56)*(1 - sube(t, 8.02, 8.2)), z)*aw
    p = con(p, raiz=tuple(np.asarray(p['raiz'], float) + rz_), girar=(g_t, 0, 0), eje=ej, visera=clanc(t, (3.30, 6.30)), viento=(0, 0, -7*ga), pies={l: [(w, dict(q, en='cuerpo' if su > .02 and t < 8.05 else q['en'])) for w, q in _lista({**PIES0, **p['pies']}[l])] for l in 'DI'} if t < 8.05 else {l: [(w, dict(q, en='suelo') if q['en'] == 'mundo' else q) for w, q in _lista({**PIES0, **p['pies']}[l])] for l in 'DI'})
    LC = lugar('mundo', (.95, .055, 7.55), ejes((.45, .0, 1), (1, .1, -.45))); EC = lugar('mundo', (-1.05, .055, 7.95), ejes((.3, .10, 1), (-.05, 1, -.1))); p = con(p, lanza=p['lanza'] if t < 5.16 else cadena(t, lan((.50, 1.00, .22), (-.10, .0, 1)), (5.16, 5.52, LC), (7.44, 7.70, lugar('cuerpo', (.30, .62, .76), ejes((-.30, 1, .02), (.2, 0, 1)))), (8.16, 8.44, GUARDIA['lanza'])), escudo=lugar('brazo') if t < 5.16 else cadena(t, lugar('brazo'), (5.16, 5.56, EC), (7.40, 7.66, lugar('cuerpo', (0, .80, .62), ejes((0, 1, .10), (0, -.06, 1)))), (8.16, 8.44, lugar('brazo'))))
    # ---- las 72: salen, trepan a su puesto, galopan, se caen y se lo llevan de vuelta
    HT = .48; S_ = caballo(f, ga, en); Ro = rx(math.radians(rp)); pv = V(0, .10, -.62*KCAB); o = {}; or_ = sorted(range(N_HOR), key=lambda i: S_[i][0][1] + .25*math.sin(i*3.1)) if 0 else None; S0 = caballo(0, 0, 0); ran = {i: r for r, i in enumerate(sorted(range(N_HOR), key=lambda i: S0[i][0][1]))}
    for i in range(N_HOR):
        r = ran[i]; ho = HO[i % 3] + V(.12*math.sin(i*2.1), 0, .12*math.cos(i*2.1)); pt, gt = S_[i]; pt = pv + Ro @ (pt - pv) if en > 0 else pt; q = pt + V(0, 0, z); gq = Ro @ gt if en > 0 else gt; t0 = .62 + .0185*r; t1 = t0 + .42; t2 = t1 + .12 + .20*(S0[i][0][1]/2.2); tf = de + .008*(N_HOR - r)*.0 + .0055*((i*37) % N_HOR); pie_ = V(S0[i][0][0]*1.15, 0, S0[i][0][2])
        if t < t0: continue
        if t < t1: pone_hor(o, i, corre_hor(i, t, t0, t1, ho, pie_, .12*math.sin(i*1.9), .30)); continue
        if t < t2: u = suave((t - t1)/(t2 - t1)); pone_hor(o, i, (pie_*(1 - u) + S0[i][0]*u, mezcla_giro(rx(-math.pi/2), S0[i][1], u), .30 + (HT - .30)*u)); continue
        if t < tf: pone_hor(o, i, (q, gq, HT)); continue
        p0 = V(0, 0, _z_cab(tf)) + caballo((tf - 3.40)*2.35, 1.0, 0)[i][0]; tc = t - tf; fl_ = math.sqrt(2*max(.02, p0[1])/9.0)
        a = i*2.399; d = V(math.sin(a), 0, math.cos(a)); vz = 4.4
        if tc < fl_: pone_hor(o, i, (p0 + V(d[0]*.9, 0, d[2]*.9 + vz*.75)*tc - Y*4.5*tc*tc, giro(420*tc, 200*tc + i*40, 160*tc), HT - (HT - .30)*min(1, tc/.30))); continue
        p1 = p0*V(1, 0, 1) + V(d[0]*.9, 0, d[2]*.9 + vz*.75)*fl_; ju = V(math.sin(a)*.62*math.sqrt((i + .5)/N_HOR), 0, 7.20 + .74*math.cos(a)*math.sqrt((i + .5)/N_HOR)); ta = tf + fl_ + .25; tb = 7.30 - .004*i
        if t < ta: pone_hor(o, i, (p1 + V(0, .02, 0), ry(a + t*3), .30)); continue
        if t < tb: q2 = corre_hor(i, t, ta, max(ta + .9, 6.4 + .004*i), p1, p1 + V(d[0], 0, d[2])*.55, .3, .28); pone_hor(o, i, (q2[0], q2[1], .28)); p_ = q2; continue
        q2 = corre_hor(i, t, tb, 7.50, p1 + V(d[0], 0, d[2])*.55, ju, .0, .28); w = 26*t + i*1.7; co_ = V(0, 0, z - 7.35)
        if t < 7.52: pone_hor(o, i, (q2[0], q2[1], .28)); continue
        k = 1 - sube(t, 8.20 + .003*i, 8.36 + .003*i); pone_hor(o, i, (ju + co_ + V(0, .02*abs(math.sin(w)), 0), ry(math.pi + .15*math.sin(w)), .28*k + .002))
    # ---- Miga: silba, dirige la obra, va en la cabeza del caballo y al final lo viene a buscar
    X0 = ruta(t, (0, M1_), (.10, M1_), (.36, (-1.10, .55, 60)), (1.9, (-1.10, .55, 60)), (2.16, (-.62, 1.02, 60))); si = silba(t, .34, .74, BM['D'], BM['I']); m_ = {**X0, **si, 'cab': (-2, 0, 0)}; di = pulso(t, .9, 1.05, 1.8, 1.95); hd = S_[30][0]
    if di > .02: m_['brazos'] = dict(D=tuple(V(*BM['D'])*(1 - di) + V(.05, .10 + .07*math.sin(t*12), .13)*di), I=tuple(V(*BM['I'])*(1 - di) + V(-.05, .10 - .07*math.sin(t*12), .13)*di)); m_['cab'] = (-20*di, 14*math.sin(t*5)*di, 0)
    ZF = 7.35 - .72; CR = pv + Ro @ (V(0, 1.10 + .74 - .06, 1.02)*KCAB + V(0, (.10*math.sin(TAU*f))*KCAB*ga - .02*math.cos(TAU*f), 0) - pv) + V(0, .10, z)
    if 2.12 < t < 5.08: u = suave(lim((t - 2.12)/.34)); m_.update(en=lugar('mundo', tuple(V(-.62, 0, 1.02)*(1 - u) + CR*u + V(0, 4*.30*u*(1 - u), 0)), (rp*.6, 60*(1 - u), 0)), patas={}, cab=(-2 + 10*en, 0, 0), parp=(.30, .30), brazos=BM, antenas=((44*ga, 10),)*2)
    elif t >= 5.08: u = lim((t - 5.08)/.42); xz = V(CR[0], 0, CR[2] - 0)*(1 - 0); y0 = 2.1; A_ = V(-.95, 0, 8.0); q = V(0, y0, _z_cab(5.08) + 1.25)*(1 - u) + A_*u + V(0, 4*.35*u*(1 - u), 0); R3 = ruta(t, (6.3, (-.95, 8.0, 230)), (7.0, (-1.00, 6.90, 78)), (7.36, (-1.00, 6.90, 78)), (7.56, (-.95, 6.6, 180))); m_ = dict(en=lugar('mundo', tuple(q), (0, 230*u, 0)), alto=-.05*campana(t, 5.52, .10), patas={}) if t < 6.3 else {**R3}; m_['cab'] = (-2 - 12*pulso(t, 6.9, 7.1, 7.3, 7.45) + 14*pulso(t, 5.7, 5.9, 6.2, 6.4), 0, 0); m_['brazos'] = BM; m_['parp'] = (.34, .34)
    if t > 7.50: u = z/7.35; m_['en'] = lugar('mundo', (-.95*u + M1_[0]*(1 - u), 0, .02 + z*.90), (0, 180 if t < 8.22 else 180*(1 - sube(t, 8.22, 8.4)), 0)); m_['patas'] = pasitos(t*5, .16, .06) if t < 8.24 else {}
    pr = une(palabra('FxCarga', t, 2.74, 3.62, (0, 4.05, .7), .62, (0, -64, 0), .010), estalla(1, t, h, (0, 1.35, _ZQ), 1.3), estalla(6, t, h, (0, 1.35, _ZQ), .9), palabra('FxPum', t, h, h + .52, (0, 2.6, _ZQ + .1), .80, (0, -64, 0), .014), palabra('FxBonc', t, ca, ca + .55, (0, 2.0, 7.35), .66, (0, -64, 0), .012), polvareda(0, t, ca, 0, 7.35, 1.5), grieta(0, t, ca, 7.4, 0, 7.35, .95), aparece('FxMareo', t, ca + .40, 6.80, V(0, 1.42, 6.75), (0, 220*t, 0), 1.2))
    return con(base(t, p), miga=m_, fx=une(o, franja(t, 1.02, h, 0, .9, 8.6, 1.90), *[hoyo(k, t, .50 + .06*k, 2.5, *HO[k][[0, 2]], .36) for k in range(2)], pr))
def _r_cab(t):
    h = 4.22; z = _ZQ; f = lambda u: vuelo(u, h, .95, 2.5, z + .1, .45, dx=1.75, vueltas=1.0); mir = pose(SUSTO, lugar=(0, 0, z), cabeza=(-18, 0, 0), ojos=1); return [R.mezcla(g_(t, z), mir, sube(t, 2.2, 2.6))] if t < h else [f(t) if t < h + 1.75 else se_para(t, h + 1.75, f(h + 1.75), pose(g_(t, z + .6), lugar=(1.85 - .5*sube(t, 7.2, 8.2), 0, z + .6), mira=180), .8)]
RIVAL['Caballo'] = _r_cab

GOLPES['Montura'] = (2.56, 3.02)
_ZM = 3.55
def _zmo(t): return float(ks(t, (1.62, 0), (2.56, 1.90, 'a'), (3.02, _ZB, 'l'), (4.10, 0, 's')))
def _xmo(t): return float(ks(t, (1.62, 0), (1.92, .42, 's'), (2.30, -.10, 's'), (2.56, 0, 's')))
@pelea
def montura(t):
    """Ya no da más. Miga suspira, le hace una seña, él se cierra... y la jinete es ella."""
    h, re = GOLPES['Montura']; b = float(ks(t, (.62, 0), (.94, 1, 's'), (4.16, 1), (4.50, 0, 's'))); w = sube(t, .68, .92)*(1 - sube(t, 4.18, 4.44)); z, x = _zmo(t), _xmo(t); y = .30*4*lim((t - re)/.30)*(1 - lim((t - re)/.30)); ro = float(ks(t, (1.12, 0), (1.62, 300, 'a'))) if t < 1.62 else 300 + 240*(1 - math.exp(-6*(t - 1.62))) + 180*sube(t, 3.1, 4.0) + math.degrees(z/RC); ro = ro - 180*sube(t, 4.0, 4.2)
    CA_ = con(GUARDIA, cad=(0, -.16, 0), cadg=(26, 0, 0), panza=(8, 0, 0), pecho=(18 + 4*math.sin(t*11), 0, 0), cab=(14, 0, 0), parp=(.58, .58), cejas=((.014, -20), (.014, -20)), boca=12 + 5*math.sin(t*11), lengua=.8, bigote=(-20, -14), orejas=((20, 44), (20, 44)), pluma=-8, lanza=lugar('mundo', (.62, .605, .55), (0, 0, 0)), manos=dict(D=agarra('D', .52, 24, codo=(1, -.2, -.6)), I=mano((-.60, .66, .30), 'cuerpo', (.20, -.8, .5), (.85, 0, -.4), (-1, -.3, -.4), .5))); AG = con(CA_, cadg=(24, 0, 0), panza=(14, 0, 0), pecho=(20, 0, 0), cab=(24, 0, 0), manos=LIBRE, boca=0, lengua=0)
    k_ = (t - 4.4)*TAU/.7; MA = con(GUARDIA, cad=(.06*math.sin(k_), -.10, .03*math.cos(k_)), cadg=(4*math.cos(k_), 0, 6*math.sin(k_)), pecho=(4*math.cos(k_), 0, -6*math.sin(k_)), panza=(0, 0, 0), cab=(6*math.cos(k_), 0, 14*math.sin(k_)), mareo=1.0, boca=12, lengua=.8, parp=(-.1, -.1), bigote=(-20, 14), manos=LIBRE, pluma=-6); p = sec(t, (0, GUARDIA), (.30, CA_), (.58, CA_), (.80, AG), (4.16, AG), (4.50, MA), (5.30, MA), (5.90, GUARDIA))
    p = con(p, bola=b, raiz=tuple(np.asarray(p['raiz'], float)*(1 - w) + V(x, (RC - CO[1])*w + y, z)), girar=(((ro + 180) % 360 - 180)*w, 0, 0), eje=tuple(CO*w + V(0, .70, 0)*(1 - w)), pies={l: [(q_, dict(q, en='suelo') if q['en'] == 'mundo' else q) for q_, q in _lista({**PIES0, **p['pies']}[l])] for l in 'DI'})
    # ---- Miga arriba, con la lanza bajo el brazo
    Pp = (-.84, .52, 0); R0 = ruta(t, (0, M1_), (.10, M1_), (.36, Pp), (9, Pp)); on = lim((t - .94)/.26); of = lim((t - 4.08)/.34); top = V(x, 2*RC - .015 + y + .55*campana(t, re + .20, .20), z); en_ = V(Pp[0], 0, Pp[1])*(1 - on) + top*on + V(0, 4*.42*on*(1 - on), 0) if of <= 0 else top*(1 - of) + V(-.98, 0, .30)*of + V(0, 4*.34*of*(1 - of), 0)
    ve = pulso(t, 1.12, 1.4, 3.8, 4.05); sg_ = -1 if t < re + .1 else 1; m_ = {**R0, 'cab': (-2 - 14*pulso(t, .12, .24, .50, .60), 34*pulso(t, .12, .26, .52, .62), 0), 'parp': (.42 - .16*on + .1*of,)*2, 'cejas': (-.004*on, 14*on)}
    if on > 0: m_['en'] = lugar('mundo', tuple(en_), (0, 0, 0)); m_['patas'] = pasitos(sg_*t*4.6, .15*ve, .05*ve) if ve > .05 else {}; m_['incl'] = (10*pulso(t, 1.6, 1.8, 2.9, 3.0) - 12*pulso(t, 3.05, 3.2, 3.6, 3.9), 0, 0)
    ga_ = pulso(t, 1.02, 1.24, 4.02, 4.14); sz = pulso(t, .16, .26, .46, .56); m_['brazos'] = dict(D=[(1 - ga_ + .001, tuple(V(*BM['D'])*(1 - sz) + V(.05, .12 + .03*math.sin(t*20), .10)*sz)), (ga_ + .001, lugar('lanza', (.03, .10, 0)))], I=[(1 - ga_ + .001, BM['I']), (ga_ + .001, lugar('lanza', (-.03, -.12, 0)))])
    LM = lugar('miga', (.13, .30, .14), ejes((-.05, -.06 - .10*0, 1), (-1, 0, 0))); LS = lugar('mundo', (.62, .605, .55), (0, 0, 0)); p = con(p, lanza=p['lanza'] if t < .98 else cadena(t, LS, (.98, 1.26, LM), (4.06, 4.40, lugar('mundo', (.86, .605, -.10), (0, 0, 0))), (5.36, 5.76, GUARDIA['lanza'])), escudo=cadena(t, lugar('brazo'), (.52, .74, lugar('mundo', (.98, .37, -.10), ejes((.0, 1, -.30), (.10, .3, 1)))), (5.36, 5.76, lugar('brazo')))); tip = V(x, 1.42, _ZM - .20)
    return con(base(t, p), miga=m_, fx=une(franja(t, 1.02, h, 0, .55, 5.0, 1.40), estalla(2, t, h, tip, 1.0), palabra('FxPum', t, h, h + .46, (0, 2.45, _ZM), .66, (0, -64, 0), .012), palabra('FxBonc', t, re, re + .44, (0, 1.9, _ZB - .1), .60, (0, -64, 0), .012), estalla(7, t, re, (0, .75, _ZB + .55), .85), polvareda(0, t, re, 0, _ZB, .9), aparece('FxMareo', t, 4.46, 5.50, V(0, 2.42, .06), (0, 220*t, 0), 1.3), *[aparece(f'FxGotita{i}', t, .10 + .16*i, .52 + .16*i, V((-.32, .32, -.28)[i], 1.86, .36), (0, 0, (24, -24, 30)[i]), 1.4) for i in range(3)]))
def _r_mon(t):
    h = 2.56; z = _ZM; f = lambda u: vuelo(u, h, .66, 1.35, z, 1.62, dx=1.35, cae=MAREADO, vueltas=1.0, final=0, desde=RGO); D = .66; return [R.mezcla(g_(t, z), pose(SUSTO, lugar=(0, 0, z)), sube(t, 2.0, 2.15))] if t < h else [f(t) if t < h + D else R.mezcla(pose(MAREADO, lugar=(1.35, 0, z + 1.62)), pose(g_(t, z + 1.62), lugar=(1.35 - .95*sube(t, 4.6, 5.4), 0, z + 1.62 - .5*sube(t, 4.6, 5.4))), sube(t, h + D + .7, h + D + 1.3))]
RIVAL['Montura'] = _r_mon

# ------------------------------------------------------------------------------ lista
LISTA_A = [('Lanzazo', 1.90, 'lanzazo'), ('Escudazo', 2.40, 'escudazo'), ('Colazo', 2.60, 'colazo'), ('Justa', 4.20, 'justa'), ('Rodada', 4.60, 'rodada'), ('Topo', 4.20, 'topo'), ('Catapulta', 4.50, 'catapulta'), ('Molinete', 3.90, 'molinete'),
           ('Guantazo', 3.00, 'guantazo'), ('Titulos', 4.90, 'titulos'), ('Lenguazo', 3.40, 'lenguazo'), ('Colonia', 4.10, 'colonia'), ('Lluvia', 3.70, 'lluvia'), ('Estandarte', 3.60, 'estandarte'), ('Muralla', 3.30, 'muralla'), ('Caballo', 8.60, 'caballo_'), ('Montura', 5.90, 'montura')]
CLIPS = [(n, d, empalma(globals()[f], d)) for n, d, f in LISTA_A if f in globals()]
