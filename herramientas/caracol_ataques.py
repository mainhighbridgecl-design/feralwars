"""Los ataques del Caracol ermitaño: ocho físicos, ocho de magia y la rabieta. Cada uno sale de algo que ya lleva o hace, avisa en el piso y le hace algo al jugador.

RIVAL[clip](t) dice qué le pasa al jugador en ese segundo (lista de posturas de caracol_rival.py): la mitad de un ataque es ver cómo le llega.
Los números (daño, estados, esquiva) están en caracol_tabla.py. Los segundos de cada golpe, en GOLPES: los leen la animación, el rival, la cámara y el sonido.
"""
import functools
from caracol_clips import *
import caracol_rival as R
from caracol_rival import pose, GUARDIA as RG, SUSTO, GOLPE as RGO, TIRADO, MAREADO, en_guardia, mareado, camina, vuelo, se_para, claves
RIVAL, GOLPES = {}, {}
import json as _js
ARCOS = _js.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'caracol_arcos.json'))) if os.path.exists(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'caracol_arcos.json')) else {}
def arma(i, t, n, ancho=1.0, queda=.16, crece=1.0): return arco(i, t, ARCOS[n], ancho, queda, crece) if n in ARCOS else {}
_J = {}
def jugador():
    if 'j' not in _J: _J['j'] = R.Jugador()
    return _J['j']
def cabeza_de(P, q=(0, .30, 0)): return jugador().punto(P, 'cabeza', q)
def pelea(f):
    """Todo ataque sale de la guardia y vuelve a ella; Ratito también: su cabeza y su helecho entran y salen de a poco."""
    @functools.wraps(f)
    def g(t):
        p = f(t); D = next(d for _, d, q in CLIPS if q is g); w = sube(t, 0, .20)*(1 - sube(t, D - .30, D - .03))
        if w < 1: G0 = {**RT0_, **guardia(0.0)['ratito']}; R0 = {**RT0_, **p['ratito']}; p = con(p, ratito={**mezcla(G0, R0, w), 'en': R0['en'], 'tam': R0['tam']})
        return p
    g.previo = g.vuelve = (guardia, T_GU); return g
def base(t, p):
    """Lo que sigue vivo debajo de cualquier ataque: respira y la suela ondea."""
    w = TAU*t/T_GU; return con(p, respira=.5 + .5*math.sin(w))
def recibe(t, t0, P, z, dz=.30, fuerza=1.0, vuelve=.55):
    """Un golpe normal: se dobla hacia atrás, resbala y vuelve a la guardia."""
    k = pulso(t, t0, t0 + .06, t0 + .16, t0 + .16 + vuelve); return pose(R.mezcla(P, RGO, min(1, k*fuerza)), lugar=(0, 0, z + dz*(1 - (1 - lim((t - t0)/.32))**2.4)*(t >= t0)))
def g_(t, z=1.6, **k): return pose(en_guardia(t), lugar=(0, 0, z), **k)
def icono(n, t, t0, t1, P, s=1.0, dy=.52, x=0.0, gira=0.0):
    if not t0 < t < t1: return {}
    k = pulso(t, t0, t0 + .14, t1 - .16, t1); c = cabeza_de(P, (x, dy + .02*math.sin(t*4), 0)); return {n: dict(p=c + V(0, .05*(1 - k), 0), g=(0, -40 + gira*t, 0), s=max(.002, s*k))}

# ============================================================================== FÍSICOS
GOLPES['Farolazo'] = (.87,)
@pelea
def farolazo(t):
    h = .87; W1 = con(GUARDIA, cab=(.05, .03, -.07), cabg=(-14, -18, 0), parp=(.0, .0), baston=lug((.40, 1.16, .20), (-64, 0, -16)), temg=(-7, 0, 4), pie=dict(alza=2), bigotes=dict(I=br((-.42, .82, .98), (-.3, .3, .9), 9, rizo=26, sal=(1, .1, .5)))); H1 = con(GUARDIA, cab=(-.05, -.12, .32), cabg=(26, 14, 0), parp=(.30, .30), baston=lug((.12, 1.00, 1.00), (82, -15, 8)), temg=(14, 0, -4), pie=dict(alza=0, achata=.94), bigotes=dict(I=br((-.56, .80, .45), (-.8, .3, -.4), 9, rizo=26, sal=(1, .1, -.1)))); F1 = con(H1, baston=lug((.04, .72, 1.02), (106, -24, 10)), cabg=(32, 18, 0), cab=(-.07, -.17, .32), temg=(16, 0, -5))
    p = sec(t, (0, GUARDIA), (.42, W1, 'd'), (.70, W1), (h, H1, 'a'), (h + .13, F1, 'd'), (h + .32, F1), (1.75, GUARDIA)); return con(base(t, p), ratito=dict(helecho=.6*pulso(t, h - .06, h, h + .1, h + .5), cara='grito' if h - .1 < t < h + .5 else 'risa', yergue=.5*pulso(t, .3, .5, h, h + .4)), fatuo=1 + .5*campana(t, h, .2),
        fx=une(cuna(t, .15, h, 0, .30, 1.75), arma(1, t, 'Farolazo'), estalla(0, t, h, (-.04, 1.22, 1.38), .62)))
RIVAL['Farolazo'] = lambda t: [recibe(t, .87, en_guardia(t), 1.62, .42)]

GOLPES['Bigotazo'] = (.92, 1.36)
def _latigo(a, y, r=1.24, s=1): a = math.radians(a); return br((r*math.sin(a), y, .45 + r*math.cos(a)), (s*math.cos(a) + .5*math.sin(a), .05, -s*math.sin(a) + .5*math.cos(a)), NB - 1.0, en='cuerpo', sal=(.9, .10, .35), fija=.93, onda=.0)
@pelea
def bigotazo(t):
    a, b = GOLPES['Bigotazo']; an = ks(t, (0, -40), (.30, -60), (.62, -146, 'd'), (.72, -150), (a, 6, 'a'), (a + .13, 88, 'd'), (b - .16, 96), (b, -6, 'a'), (b + .14, -98, 'd'), (b + .4, -98)); y = ks(t, (0, .9), (.62, 1.42, 'd'), (.72, 1.42), (a, 1.12, 'a'), (a + .13, 1.05, 'd'), (b - .16, 1.32), (b, 1.05, 'a'), (b + .14, .95)); r = ks(t, (0, .7), (.62, .92), (.72, .92), (a, 1.30, 'a'), (a + .13, 1.15), (b - .16, .98), (b, 1.32, 'a'), (b + .14, 1.05)); w = pulso(t, .16, .42, b + .30, b + .80); sg = 1 if t < a + .2 else -1; L = _latigo(float(an), float(y), float(r), sg); q = float(an)/150
    p = con(GUARDIA, bigotes=dict(I=[(1 - w, GUARDIA['bigotes']['I']), (w, L)]), cabg=(8 + 6*w, 30*q*w, -12*q*w), cab=(.05*q*w, -.085, .165 + .08*campana(t, a, .2) + .10*campana(t, b, .2)), temg=(5, 0, 7*q*w), pie=dict(curva=14*q*w, colac=-12*q*w), parp=(.05, .05)); return con(base(t, p), ratito=dict(mira=(30*q*w, 4), yergue=.4*w),
        fx=une(cuna(t, .12, a, 0, .35, 1.80), arma(2, t, 'Bigotazo_1'), arma(0, t, 'Bigotazo_2'), estalla(0, t, a, (-.10, 1.18, 1.52), .42), estalla(1, t, b, (.10, 1.08, 1.60), .52)))
def _r_big(t):
    a, b = GOLPES['Bigotazo']; P = recibe(t, a, en_guardia(t), 1.68, .10, .8, .3); P = pose(P, cuerpo=(P['cuerpo'][0], P['cuerpo'][1] + 40*pulso(t, a, a + .06, a + .1, a + .4), P['cuerpo'][2]))
    if t < b: return [P]
    k = pulso(t, b, b + .05, b + .45, b + .95); q = 1 - (1 - lim((t - b)/.55))**2.2; return [pose(R.mezcla(en_guardia(t), pose(RGO, cuerpo=(18, -20, 0), cabeza=(-10, 0, 0), brazo_d=(-70, 0, 30), brazo_i=(-70, 0, -30), pierna_d=(-34, 0, 5), pierna_i=(-20, 0, -5), rod_d=10, rod_i=8), k), lugar=(0, 0, 1.78 + 1.35*q))]
RIVAL['Bigotazo'] = _r_big

GOLPES['Portazo'] = (1.55,)
@pelea
def portazo(t):
    """Se encierra. Te acercas a mirar. ¡BLAM!"""
    h = 1.55; hu = ks(t, (0, 0), (.06, 0), (.46, 1), (h + .22, 1), (h + .60, .58, 'd'), (h + 1.05, .58), (h + 1.60, 0)); pu = ks(t, (.24, 118), (.50, -5, 'a'), (.58, 3), (.66, 0), (h - .10, 0), (h - .02, -6), (h + .05, 134, 'a'), (h + .16, 108), (h + .28, 118)); ti = pulso(t, 1.05, 1.15, h - .05, h)*math.sin(t*70); E_ = ENTRA['baston']
    p = con(GUARDIA, hunde=hu, puertas=(pu, pu), baston=cadena(t, GUARDIA['baston'], (.05, .42, E_), (h + .95, h + 1.50, GUARDIA['baston'])), bigotes=dict(D=cadena(t, BIG_D, (.02, .26, BIG_I), (h + 1.05, h + 1.45, BIG_D)), I=cadena(t, GUARDIA['bigotes']['I'], (.02, .26, BIG_I), (h + 1.10, h + 1.55, GUARDIA['bigotes']['I']))), temg=(ks(t, (0, 5), (.5, 0), (h - .1, 0), (h - .02, -5), (h + .07, 12, 'a'), (h + .30, -4), (h + .55, 0), (h + 1.6, 5)) + 1.0*ti, 0, .8*ti), tem=(0, .05*campana(t, h + .12, .12), 0), ceno=(24, 24), parp=(.30, .30), mira=(0, 4), cejas=((-.004, 18), (-.004, 18)))
    return con(base(t, p), ratito=dict(helecho=pulso(t, h, h + .07, h + .3, h + .8), cara='grito' if h < t < h + .6 else ('muda' if t < h and t > .5 else 'risa'), yergue=.6*pulso(t, .7, .9, h, h + .5), mira=(0, -10*pulso(t, .7, .9, h - .1, h)), ojos='feliz' if t > h + .6 else 'abre'),
        fx=une(cuna(t, .55, h, 0, .10, 1.45), estalla(0, t, h, (0, .62, .92), .75), palabra('FxBlam', t, h, h + .75, (.0, 1.32, 1.05), .82, (0, -40, 0), .012), onda(0, t, h + .02, 0, .5, .9, .4, 'FxOla', alto=.4), onda(1, t, .50, 0, 0, .85, .4, 'FxOla', alto=.4), terrones(t, h, (0, .25, .8), 0, 9, .9, (0, .3, 1.9))))
def _r_por(t):
    h = 1.55; z = float(ks(t, (0, 1.80), (.55, 1.80), (1.08, 1.02))); CU = pose(R.QUIETO, cuerpo=(26, 0, 0), cabeza=(-14, 0, 12), brazo_d=(-10, 0, 14), brazo_i=(-88, 0, 6), codo_i=(-70, 0, 0), pierna_d=(-16, 0, 3), rod_d=22, pierna_i=(4, 0, -3), rod_i=10, ojos=1, boca=0)
    P = claves(t, (0, en_guardia(t)), (.45, en_guardia(t)), (.62, camina(t, 1.0, R.QUIETO)), (1.00, camina(t, 1.0, R.QUIETO)), (1.12, CU)); P = pose(P, lugar=(0, 0, z), cabeza=(P['cabeza'][0], 0, 12 + 4*math.sin(t*6)) if 1.12 < t < h else P['cabeza'])
    if t < h: return [P]
    v = vuelo(t, h, .78, 1.05, 1.02, 2.35, 0, 1); return [v if t < h + 1.35 else se_para(t, h + 1.35, vuelo(h + 1.35, h, .78, 1.05, 1.02, 2.35, 0, 1), g_(t, 3.4))]
RIVAL['Portazo'] = _r_por

GOLPES['Cuello_de_resorte'] = (1.36,)
@pelea
def cuello_de_resorte(t):
    """El más lento de todos junta paciencia... y dispara el cuello como un resorte."""
    h = 1.36; atras = lambda s: br((s*.26, .80, .02), (s*.25, .05, -1), NB - 2.0, en='cabeza', sal=(1, 0, -.6), rizo=10, onda=.03, hz=3, fija=.25); C1 = con(GUARDIA, cab=(0, -.23, -.10), cabg=(-7, 0, 0), onda_c=(.060, 0), paz=1.0, cejas=((.004, -4), (.004, -4)), tallos=((-6, 4, .80), (-6, 4, .80)), temg=(-4, 0, 0), baston=lug((.47, Yg, .56), (0, 0, -2)), bigotes=dict(D=BIG_I, I=GUARDIA['bigotes']['I'])); C2 = con(C1, cab=(0, -.30, -.17), onda_c=(.085, .1), paz=0.0, parp=(-.1, .85), ceno=(20, 20), cejas=((.006, 16), (-.004, 16)), pup=.8)
    D1 = con(GUARDIA, cab=(0, -.01, 1.66), cabg=(16, 0, 0), cabs=1.10, parp=(1, 1), tallos=((-62, 6, 1.0), (-62, 6, 1.0)), cach=.84, cejas=((-.006, 18), (-.006, 18)), temg=(9, 0, 0), pie=dict(alza=0), baston=C1['baston'], bigotes=dict(D=atras(1), I=atras(-1))); D2 = con(D1, cab=(0, .10, 1.30), cabg=(-14, 0, 0), parp=(.2, .2), tallos=((10, 6, 1.2), (10, 6, 1.2)))
    p = sec(t, (0, GUARDIA), (.40, C1), (.98, C1), (1.10, C2), (h - .10, C2), (h, D1, 'a'), (h + .09, D1), (h + .24, D2, 'd'), (h + .85, con(GUARDIA, cab=(0, -.04, .10), baston=C1['baston'], bigotes=dict(D=BIG_I)), 'r'), (h + 1.35, GUARDIA)); te = pulso(t, .55, .95, h - .12, h - .10); wob = math.exp(-3.6*max(0, t - h - .1))*(t > h + .1)
    p = con(p, cab=tuple(np.asarray(p['cab'], float) + V(.004*math.sin(t*88)*te, 0, .004*math.sin(t*71)*te)), onda_c=(p['onda_c'][0] + .13*wob*sube(t, h + .10, h + .22), t*3.2 if t > h else p['onda_c'][1])); return con(base(t, p), ratito=dict(helecho=.9*pulso(t, h - .02, h + .08, h + .3, h + .8), cara='grito' if h - .02 < t < h + .7 else 'risa', yergue=.7*pulso(t, 1.0, 1.15, h + .5, h + .9), ojos='feliz' if t > h + .5 else 'abre'),
        fx=une(franja(t, .42, h, 0, .55, 2.55, .72), estalla(0, t, h, (0, 1.02, 2.32), .72), palabra('FxTun', t, h, h + .70, (0, 1.95, 2.25), .85, (0, -50, 0), .010), icono('FxMareo', t, h + .35, h + 1.55, RIVAL['Cuello_de_resorte'](t)[0], 1.0, .60, 0, 260)))
def _r_cue(t):
    h = 1.36; z = 2.62; P = recibe(t, h, en_guardia(t), z, .55, 1.0, .9); return [P if t < h + .25 else pose(R.mezcla(P, mareado(t), pulso(t, h + .25, h + .5, h + 1.25, h + 1.55)), lugar=(0, 0, z + .55))]
RIVAL['Cuello_de_resorte'] = _r_cue

GOLPES['Concha_rodante'] = (1.56, 2.36)
_ALTO = (.446, .449, .453, .458, .461, .459, .451, .437, .418, .392, .360, .400, .496, .488, .486, .500, .456, .446)          # cuánto sobresale la concha acostada cada 20° de giro
def _rueda(t):
    """(z, giro acumulado, cuánto está acostada) de la concha."""
    z = float(ks(t, (1.16, 0), (1.86, 4.05, 'l'), (2.06, 4.05), (2.72, 0, 's'))); g = (z/.50 + 9.0*max(0, min(t, 1.16) - .66)**2*4)*57.3; ac = pulso(t, .46, .72, 2.78, 3.02); return z, g, ac
@pelea
def concha_rodante(t):
    """Se mete, se acuesta y rueda: va, vuelve... y sale mareadísimo. Ratito va arriba corriendo, como en el circo."""
    a, b = GOLPES['Concha_rodante']; z, g, ac = _rueda(t); hu = ks(t, (0, 0), (.05, 0), (.40, 1), (3.02, 1), (3.45, 0)); pu = ks(t, (.22, 118), (.42, -4, 'a'), (.50, 0), (3.00, 0), (3.20, 118)); su = None; ro = pulso(t, .44, .50, 2.98, 3.06)
    if .44 < t < 3.04: A = np.eye(3); B = rx(math.radians(g)) @ rz(math.radians(-90)); pa = V(0, .015, T.CEN[2]); pb = V(-.47, .52 + .025*abs(math.sin(g/57.3*2.5))*(z > .02), z); bo = 1.0*ac; su = lugar('mundo', tuple(pa*(1 - bo) + pb*bo + V(0, .22*math.sin(math.pi*bo)*(bo < 1), 0)), mezcla_giro(A, B, bo) if bo < 1 else B)
    ma = pulso(t, 3.30, 3.55, 4.45, 4.80); w = t*7.5; p = con(GUARDIA, hunde=hu, puertas=(pu, pu), suelto=su, baston=cadena(t, GUARDIA['baston'], (.04, .36, ENTRA['baston']), (3.75, 4.35, GUARDIA['baston'])), bigotes=dict(D=cadena(t, BIG_D, (.02, .24, BIG_I), (4.0, 4.5, BIG_D)), I=cadena(t, GUARDIA['bigotes']['I'], (.02, .24, dict(BIG_I)), (4.3, 4.85, GUARDIA['bigotes']['I']))))
    if ma > 0: p = mezcla(p, con(p, cab=(.09*math.sin(w), -.06, .05 + .06*math.cos(w)), cabg=(10 + 10*math.cos(w), 14*math.sin(w), 18*math.sin(w)), mareo=1.0, tallos=((16*math.cos(w + .6), 18*math.sin(w), 1), (16*math.cos(w + 1.6), -18*math.sin(w), 1)), boca=12, lengua=.9, temg=(6*math.cos(w*.6), 0, 9*math.sin(w*.6))), ma)
    al = float(np.interp((g % 360)/20, range(19), _ALTO + _ALTO[:1])) + (pb[1] if .44 < t < 3.04 else .52); ar = lugar('mundo', (0, al + .012*abs(math.sin(t*17)), z), ry(0), 1.32); R1 = RT_CASA; p = con(p, ratito=dict(en=cadena(t, R1, (.40, .72, lugar('mundo', (0, al + .03, 0), ry(0), 1.32)), (.721, .722, ar), (2.80, 3.10, dict(R1))), arquea=1.0*(math.sin(t*34) > 0)*(ac > .9), helecho=.95*pulso(t, .9, 1.2, 2.7, 3.1), yergue=.7*ac, cara='grito' if ac > .5 else 'risa', ojos='feliz' if ac > .5 else 'abre'))
    fx = une(franja(t, .45, 1.22, 0, .45, 3.95, 1.05), estalla(0, t, a, (0, .85, 2.05), .72), onda(0, t, .70, 0, 0, .9, .4, 'FxOla', alto=.45), terrones(t, a, (0, .3, 2.2), 0, 8, .9), {'FxMareo': dict(p=(p['cab'][0], 1.60, .52 + p['cab'][2]), g=(6, t*260, 0), s=max(.002, 1.05*ma))} if ma > .02 else {})
    for i in range(6): zi = .55 + .68*i; ti = 1.16 + .70*zi/4.05; fx.update(charco(i, t, ti, 4.6, .05*(-1)**i, zi, .46))
    if .66 < t < 1.16: fx.update(terrones(t, .72 + .22*int((t - .72)/.22), (0, .06, -.35), 9, 6, .8, (0, .7, -1.8), sem=int((t - .72)/.22)))
    return con(base(t, p), fx=fx)
def _r_rue(t):
    a = GOLPES['Concha_rodante'][0]; z = 2.25
    if t < a: return [R.mezcla(g_(t, z), pose(SUSTO, lugar=(0, 0, z)), sube(t, 1.10, 1.30))]
    f = lambda u: vuelo(u, a, .92, 1.45, z, .75, 1.25, 2); return [f(t) if t < 3.6 else se_para(t, 3.6, f(3.6), pose(en_guardia(t), lugar=(1.38, 0, 3.08), mira=205))]
RIVAL['Concha_rodante'] = _r_rue

GOLPES['Templazo'] = (1.46,)
@pelea
def templazo(t):
    """Levanta la casa con el lomo, tiembla entero... y la suelta. Ratito sale volando y baja en su helecho."""
    h = 1.46; U1 = con(GUARDIA, tem=(0, .43, 0), temg=(0, 0, 0), pie=dict(achata=2.55, estira=.68, alza=0, onda=.05), cab=(0, .15, -.06), cabg=(-8, 0, 0), parp=(1, 1), ceno=(14, 14), cach=1.34, cejas=((.004, 18), (.004, 18)), tallos=((8, 8, .82), (8, 8, .82)), baston=lug((.44, Yg + .02, .62), (0, 0, 0))); B1 = con(GUARDIA, tem=(0, -.05, 0), temg=(3, 0, 0), pie=dict(achata=.62, estira=1.16, alza=0, onda=.0), cab=(0, -.20, .10), cabg=(16, 0, 0), parp=(1, 1), boca=16, tallos=((20, 20, .9), (20, 20, .9)), cach=.95, cejas=((.012, -8), (.012, -8)))
    p = sec(t, (0, GUARDIA), (.18, con(GUARDIA, tem=(0, -.03, 0), pie=dict(achata=.86))), (.86, U1, 's'), (h - .10, U1), (h, B1, 'a'), (h + .16, B1), (h + .42, con(GUARDIA, tem=(0, .03, 0), pie=dict(achata=1.10))), (h + .95, GUARDIA)); te = pulso(t, .75, 1.0, h - .10, h - .05); p = con(p, tem=tuple(np.asarray(p['tem'], float) + V(.007*math.sin(t*83), .005*math.sin(t*67), 0)*te), cabg=tuple(np.asarray(p['cabg'], float) + V(0, 0, 1.8*math.sin(t*75))*te))
    u = lim((t - h)/1.75); al = lugar('mundo', (-.42 - .30*math.sin(u*5), .72 + 5.6*u*(1 - u)**1.0*(1.0 if u < .30 else 1) if u < .30 else .72 + 1.176*(1 - (u - .30)/.70), -.05 + .1*math.sin(u*7)), ry(math.radians(200*u)) @ rz(math.radians(16*math.sin(u*14))), 1.32); en = RT_CASA if t < h else cadena(t, al, (h + 1.45, h + 1.72, dict(RT_CASA)))
    return con(base(t, p), luces=(1, 1, 1, 1) if not h < t < h + .4 else ((1.0 if math.sin(t*90) > 0 else .3),)*3 + (1,), ratito=dict(en=en, helecho=1.0*pulso(t, h, h + .12, h + 1.4, h + 1.7), cara='grito' if .6 < t < h + .7 else 'risa', ojos='feliz' if t > h + .7 else 'abre', yergue=.5*sube(t, .5, .8)*(1 - sube(t, h, h + .1)), mira=(0, 10)),
        fx=une(marca(0, t, .24, h, 0, 0, 2.2), onda(0, t, h, 0, 0, 2.35, .60, 'FxOla', alto=1.25), onda(1, t, h + .10, 0, 0, 1.75, .55, 'FxOla', alto=.8), terrones(t, h, (0, .05, .55), 0, 9, 1.0, abre=1.5), terrones(t, h, (0, .05, -.55), 9, 8, 1.0, abre=1.5, sem=1), palabra('FxTun', t, h, h + .70, (-.1, 1.95, .55), .95, (0, -34, 0), .014)))
def _r_tem(t):
    h = 1.46; z = 1.78
    if t < h + .05: return [R.mezcla(g_(t, z), pose(SUSTO, lugar=(0, 0, z), cabeza=(-14, 0, 0)), pulso(t, .6, .8, h, h + .1))]
    f = lambda u: vuelo(u, h + .05, 1.02, 1.75, z, .55, 0, 1); return [f(t) if t < h + 1.55 else se_para(t, h + 1.55, f(h + 1.55), g_(t, z + .6))]
RIVAL['Templazo'] = _r_tem

GOLPES['Campanazo'] = (1.98,)
def _campana_al_aire(t, nido=(.054, 1.331, -.249)):
    """Lugar de la campana suelta, desde dónde la tira el bigote, y su tamaño."""
    h = 1.98; ce = V(-.02, 1.66, .30); nido = V(*nido); an = 180 + 900*lim((t - .62)/1.02)**1.55; r = .98; ci = ce + V(r*math.sin(math.radians(an)), .02 + .10*math.sin(math.radians(an*2)), r*math.cos(math.radians(an))); pi = V(0, .80, 2.00)          # pi: queda sentada encima del gato aplastado
    if t < .62: b = nido*(1 - sube(t, .44, .62)) + ci*sube(t, .44, .62) + V(0, .55*campana(t, .53, .10), 0)
    elif t < 1.64: b = ci
    elif t < h: u = ((t - 1.64)/(h - 1.64)); a0 = ce + V(r*math.sin(math.radians(1080)), 0, r*math.cos(math.radians(1080))); q = u*u; b = ce + (V(0, .95*math.sin(math.pi*min(1, u*1.05)), 0)) + (a0 - ce)*(1 - q) + (pi - ce)*q
    elif t < 2.40: b = pi + V(0, .10*campana(t, h + .13, .13), 0)
    else: u = sube(t, 2.40, 3.05); b = pi*(1 - u) + nido*u + V(0, 1.1*math.sin(math.pi*u), 0)          # el gato se infla de golpe y la manda de vuelta a su torre
    s = 1 + 1.75*pulso(t, .46, .75, 2.50, 3.0); return b, ce, s
@pelea
def campanazo(t):
    """Arranca la campana de su torre y la revolea de la cuerda, como una bola con cadena."""
    h = 1.98; b, ce, s = _campana_al_aire(t); fuera = .45 < t < 3.10; ti = ce + V(.05*math.sin(t*12), 0, .05*math.cos(t*12)); baja = sube(t, 1.75, h); mano = br(tuple(ti*(1 - baja) + V(-.05, 1.02, 1.05)*baja), (0, .9*(1 - baja) - .2, .3 + .7*baja), NB - 1.5, en='mundo', sal=(.9, .55, .2), fija=.9, rizo=20); w = pulso(t, .10, .42, 2.85, 3.25); q = math.radians(180 + 900*lim((t - .62)/1.02)**1.55); gi = pulso(t, .62, .80, 1.55, 1.75)
    p = con(GUARDIA, bigotes=dict(I=[(1 - w, GUARDIA['bigotes']['I']), (w, mano)]), cabg=(ks(t, (0, 10), (.40, -20), (1.60, -16), (h, 26, 'a'), (2.4, 20), (3.1, 10)) + 5*gi*math.cos(q), -10*sube(t, .1, .4)*(1 - sube(t, .6, .8)) + 5*gi*math.sin(q), 6*gi*math.sin(q)), cab=(.03*gi*math.sin(q), ks(t, (0, -.085), (.5, .02), (1.6, .02), (h, -.16, 'a'), (2.5, -.14), (3.2, -.085)), ks(t, (0, .165), (.5, .06), (1.6, .02), (h, .30, 'a'), (2.5, .26), (3.2, .165))), temg=(ks(t, (0, 5), (.5, -4), (1.6, -5), (h, 12, 'a'), (2.6, 6), (3.2, 5)), 0, -4*gi*math.sin(q)), parp=(.05, .05), mira=(0, 20*(1 - sube(t, 1.7, h))), pie=dict(alza=5*(1 - sube(t, 1.8, h))))
    def final(e, o):
        if not fuera: return
        R0, x0 = e.W['Templo'], e.pos['Templo']; q0 = o.get('Campana', {}); r0 = q0.get('r', np.eye(3)); b = _campana_al_aire(t, x0 + R0 @ (e.m.lugar0('Campana') + np.asarray(q0.get('t', (0, 0, 0)), float)))[0]; casa = 1 - sube(t, .45, .58)*(1 - sube(t, 2.82, 3.05))
        d = uni((e.punta('I', NB - 1.0) if t < 2.55 else e.pos['Templo'] + V(0, 1.6, 0)) - b); up = mezcla_giro(np.eye(3), e._arco(Y, d), 1.0 if t < h else 1 - sube(t, h, h + .12)*.75); up = mezcla_giro(up, R0 @ r0, casa); o['Campana'] = dict(r=R0.T @ up, t=R0.T @ (b + up @ V(0, .118*s*0, 0) - x0) - e.m.lugar0('Campana'), s=s); o['Badajo'] = dict(o['Badajo'], r=giro(x=24*math.sin(t*21)*math.exp(-2.5*max(0, t - h))))
    fx = lambda e: une(marca(0, t, .70, h, 0, 2.0, 1.0), soga(e.punta('I', NB - 1.0), b, 12, .02 + .10*sube(t, h, h + .2)) if .47 < t < 2.60 else {}, palabra('FxTolon0', t, h, h + .85, (0, 1.55, 2.0), .82, (0, -46, 0), .012), onda(0, t, h, 0, 2.0, 1.15, .45, 'FxOla', alto=.7), terrones(t, h, (0, .05, 2.0), 0, 11, .9, abre=1.2), *[anillo(i, t, h + .10*i, (0, .40, 2.0), (.2, 1.3 - .2*i), .5, (0, -46, 0), .8) for i in range(3)], icono('FxMira', t, h + .55, 3.75, RIVAL['Campanazo'](t)[0], 1.15, .62))
    return con(base(t, p), fx=fx, final=final, ratito=dict(helecho=.8*pulso(t, .45, .55, .9, 1.3), cara='grito' if .42 < t < 2.5 else 'risa', yergue=.6*pulso(t, .4, .55, 2.3, 2.8), mira=(30*gi*math.sin(q), 16), ojos='feliz' if t > h else 'abre'))
def _r_cam(t):
    h = 1.98; z = 2.0; P = R.mezcla(g_(t, z), pose(SUSTO, lugar=(0, 0, z), cabeza=(-22, 0, 0)), pulso(t, 1.55, 1.75, h, h + .02))
    if t < h: return [P]
    k = float(ks(t, (h, .26), (h + .42, .26), (h + .52, 1.22, 'd'), (h + .66, .92), (h + .80, 1.0))); a = 1 + (1 - k)*.45 if k < 1 else 1 - (k - 1)*.3; Q = R.mezcla(pose(RGO, cuerpo=(0, 0, 0), cabeza=(0, 0, 0), pierna_d=(0, 0, 4), pierna_i=(0, 0, -4), rod_d=0, rod_i=0), mareado(t), sube(t, h + .45, h + .7)); Q = R.mezcla(Q, g_(t, z), sube(t, h + 1.2, h + 1.6)); return [pose(Q, lugar=(0, .12*campana(t, h + .56, .12), z), s=(a, k, a))]
RIVAL['Campanazo'] = _r_cam

GOLPES['Coletazo'] = (1.12,)
@pelea
def coletazo(t):
    """Moja la cola en el barro y da una vuelta entera: barre todo lo que tenga alrededor y te deja la cara embarrada."""
    h = 1.12; gy = float(ks(t, (0, 0), (.30, 0), (.78, 34, 'd'), (.88, 36), (1.34, -360, 's'), (1.6, -360))); q = pulso(t, .84, .96, 1.24, 1.42); p = con(GUARDIA, eje=(0, .3, -.20), girar=(0, gy, 0), pie=dict(cola=(ks(t, (.2, 0), (.6, 20), (.78, 6), (.95, 16), (1.4, 12), (1.8, 0)), ks(t, (.2, 0), (.78, -38, 'd'), (.88, -40), (1.05, 34), (1.35, 26), (1.8, 0))), colac=ks(t, (.2, 0), (.78, -30), (1.0, 34), (1.4, 0)), alza=5*(1 - q), onda=.1), cabg=(10, -22*pulso(t, .3, .7, .85, 1.0) + 24*q, -8*q), cab=(0, -.10, .165 - .10*q), temg=(5 - 3*q, 0, 12*q), parp=(.05, .05), baston=lug((.375, .66 + .24*pulso(t, .7, .85, 1.35, 1.7), .70), (9, 0, -9 - 20*q)), bigotes=dict(I=[(1 - q, GUARDIA['bigotes']['I']), (q, br((-.62, .92, .30), (-.8, .2, -.7), 10, rizo=8))]), tallos=((17, -3 + 22*q, 1.05), (17, -3 - 22*q, 1.05)))
    P = RIVAL['Coletazo'](t)[0]; fx = une(marca(0, t, .01, h, 0, -.20, 1.9), onda(0, t, h - .10, 0, -.2, 1.9, .42, 'FxOla', alto=.8), arma(0, t, 'Coletazo', 1.0, .16, 2.2), estalla(0, t, h, (0, .55, 1.28), .55), terrones(t, h - .04, (0, .25, 1.05), 0, 8, .9, (.2, .9, 1.9), 1.0), charco(0, t, .55, 2.6, .10, -1.02, .34))
    if t > h + .04:
        k = 1 - sube(t, 2.35, 2.75)
        for i, (x, y, s) in enumerate(((-.10, .22, 1.7), (.09, .30, 1.5), (.02, .14, 1.9), (-.02, .38, 1.2), (.14, .16, 1.1))): fx[f'FxBarro{13 + i}'] = dict(p=cabeza_de(P, (x, y, .27 + .01*i)), g=(20*i, 30*i, 0), s=max(.002, s*k*min(1, (t - h)/.06)))
        for i in range(3): fx.update(icono(f'FxCiego{i}', t, h + .30 + .08*i, 2.75, P, .95, .62 + .05*(i == 1), -.20 + .20*i))
    return con(base(t, p), fx=fx, ratito=dict(helecho=.95*q, cara='grito' if .8 < t < 1.7 else 'risa', yergue=.6*q, ojos='feliz' if t > 1.6 else 'abre'))
def _r_col(t):
    h = 1.12; P = recibe(t, h, en_guardia(t), 1.58, .75, 1.0, .5)
    if t < h + .3: return [P]
    LI = pose(MAREADO, brazo_d=(-138, 0, 16), codo_d=(-74, 0, 0), brazo_i=(-132 + 14*math.sin(t*16), 0, -16), codo_i=(-78, 0, 0), cabeza=(6, 14*math.sin(t*7), 0), cuerpo=(8, 12*math.sin(t*3.5), 0)); return [pose(R.mezcla(P, LI, pulso(t, h + .3, h + .6, 2.45, 2.75)), lugar=(0, 0, 1.58 + .75))]
RIVAL['Coletazo'] = _r_col

# ============================================================================== MAGIA
GOLPES['Rastro_de_baba'] = (2.95,)
_RB, _ZB = 1.75, 1.75
def _vuelta(t): return TAU*float(ks(t, (1.0, 0), (2.62, 1, 's')))
@pelea
def rastro_de_baba(t):
    """Sobre su propia baba, el más lento es un rayo: da una vuelta entera alrededor tuyo y te deja encerrado en un anillo pegajoso."""
    f = _vuelta(t); x, z = _RB*math.sin(f), _ZB - _RB*math.cos(f); k = pulso(t, .92, 1.10, 2.52, 2.72); yw = 90*sube(t, .80, 1.02)*(t < 1.4) + (90 + math.degrees(f))*(t >= 1.4) if t < 2.60 else float(ks(t, (2.60, 450), (2.90, 360, 'd'))); yw = 90 + math.degrees(f) if 1.02 <= t < 2.60 else (90*sube(t, .72, 1.02) if t < 1.02 else yw); D_ = deslizar(t); C1 = con(GUARDIA, cab=(0, -.26, .20), cabg=(30, 0, 0), parp=(.4, .4), pie=dict(alza=0, achata=.88, onda=.5, fase=t), boca=14, lengua=1.0, temg=(8, 0, 0))
    p = sec(t, (0, GUARDIA), (.34, C1), (.66, C1), (.92, con(GUARDIA, cab=(0, -.05, .0), cabg=(-6, 0, 0), parp=(-.1, -.1), ceno=(22, 22), cejas=((0, 18), (0, 18)))), (2.9, GUARDIA)); p = mezcla(p, con(D_, viento=0.0, fx={}), k) if k > 0 else p; p = con(p, raiz=(x, 0, z), girar=(0, yw, 12*k), eje=(0, .3, -.1), temg=tuple(np.asarray(p['temg'], float) + V(0, 0, -10*k)))
    fx = moco(t, .30, 3.6, 0, .58, .42); P = RIVAL['Rastro_de_baba'](t)[0]; uu = np.linspace(1.0, 2.62, 80); vv = [_vuelta(u) for u in uu]
    for i in range(9): fx.update(baba(i, t, float(np.interp(TAU*(i + .5)/9, vv, uu)) - .04, 3.98, 0, _ZB, _RB, 180 - 360*(i + .5)/9))
    return con(base(t, p), fx=une(fx, marca(0, t, .35, 1.05, 0, _ZB, _RB), icono('FxLento', t, 3.0, 3.98, P, 1.6, .60)), ratito=dict(en=mezcla(RT_CASA, en_techo(.105, .40, 24, s=1.32), pulso(t, .90, 1.16, 2.46, 2.76)), helecho=.95*k, yergue=k, cara='grito' if k > .3 else 'risa', ojos='feliz' if k > .3 else 'abre'))
def _r_bab(t):
    f = math.degrees(_vuelta(t)); MI = pose(en_guardia(t), lugar=(0, 0, _ZB), mira=180 + min(f, 300)*.9 if t < 2.4 else 180 + 270 - 90*sube(t, 2.4, 2.7), ojos=1 if 1.0 < t < 2.6 else 2)          # lo mira dar la vuelta entera y arranca para el otro lado
    if t < 2.70: return [MI]
    z = _ZB + 1.35*min(1, (t - 2.70)/.36) + .26*lim((t - 3.06)/1.0); PE = pose(camina(t, .38), cuerpo=(30, 0, 6*math.sin(t*5)), cabeza=(-16, 0, 0), brazo_d=(-96, 0, 20), brazo_i=(-90, 0, -20), ojos=5, boca=5); return [pose(R.mezcla(camina(t, 1.6), PE, sube(t, 3.02, 3.16)), lugar=(0, 0, z), mira=0)]
RIVAL['Rastro_de_baba'] = _r_bab

GOLPES['Shhh'] = (1.42,)
@pelea
def shhh(t):
    """El bigote en los labios y un soplido: te quita hasta la voz, y tus golpes pierden fuerza."""
    s0, h = 1.02, 1.42; H1 = con(GUARDIA, cab=(0, .01, .06), cabg=(-6, 0, 0), parp=(.35, .35), ceno=(8, 8), cach=1.30, cejas=((.006, 4), (.006, 4)), bigotes=dict(I=br((-.012, .895, .800), (.10, 1.0, -.10), 10.2, rizo=8, eje=(1, 0, 0), sal=(.9, -.6, .8), fija=.88))); H2 = con(H1, cab=(0, -.05, .24), cabg=(12, 0, 0), cach=.86, parp=(.15, .15), boca=6, ceno=(16, 16), cejas=((-.006, 14), (-.006, 14)))
    p = sec(t, (0, GUARDIA), (.36, H1), (s0 - .10, H1), (s0 + .05, H2, 'a'), (1.55, H2), (2.15, GUARDIA)); P = RIVAL['Shhh'](t)[0]; vi = V(0, .16, 2.10); return con(base(t, p), viento=-2.0*pulso(t, s0, s0 + .05, 1.4, 1.6), ratito=dict(cara='muda', yergue=.4*pulso(t, .3, .5, 1.8, 2.1)), fx=une(cuna(t, .20, s0 + .1, 0, .55, 2.9), palabra('FxShhh', t, .45, 1.75, (-.05, 1.72, .72), .80, (0, -30, 0), .003), *[anillo(i, t, s0 + .075*i, (0, .90, .82), (.06, .78), .50, (0, 0, 0), .9, vi, 'FxCallo') for i in range(5)], icono('FxDebil', t, h + .15, 2.68, P, 1.55, .60)))
def _r_shh(t):
    h = 1.42; GR = pose(en_guardia(t), cabeza=(-10, 0, 0), brazo_d=(-130, 0, 22), brazo_i=(-126, 0, -22), codo_d=(-34, 0, 0), codo_i=(-34, 0, 0), ojos=2, boca=5); hab = math.sin(t*15) > 0; MU = pose(MAREADO, cuerpo=(2, 0, 0), cabeza=(-9 + 4*math.sin(t*15), 16*math.sin(t*3.4), 0), brazo_d=(-112, 0, -24), codo_d=(-104, 0, 0), brazo_i=(-34 - 16*math.sin(t*7), 0, -26), codo_i=(-46, 0, 0), ojos=1, boca=5 if hab else 0); return [pose(claves(t, (0, g_(t, 2.75)), (.45, g_(t, 2.75)), (.70, GR), (h - .02, GR), (h + .07, RGO, 'd'), (h + .28, MU), (2.5, MU)), lugar=(0, 0, 2.75 + .18*sube(t, h, h + .2)))]
RIVAL['Shhh'] = _r_shh

GOLPES['Fuegos_fatuos'] = (1.62, 1.86, 2.10, 2.34)
@pelea
def fuegos_fatuos(t):
    """Despierta al que duerme en el farol, y trae a los primos."""
    H_ = GOLPES['Fuegos_fatuos']; L1 = con(GUARDIA, cab=(.03, .03, .02), cabg=(-10, 10, 0), parp=(.0, .0), mira=(10, 16), baston=lug((.33, 1.00, .78), (4, 0, -5)), temg=(-2, 0, 0)); L2 = con(GUARDIA, cab=(0, -.09, .24), cabg=(16, 0, 0), ceno=(20, 20), baston=lug((.26, .96, 1.00), (34, 0, -6)))
    p = sec(t, (0, GUARDIA), (.42, L1), (1.12, L1), (1.32, L2, 'a'), (2.35, L2), (2.95, GUARDIA)); fx = une(marca(0, t, .60, 1.55, 0, 2.75, .8)); P = RIVAL['Fuegos_fatuos'](t)[0]
    for i, h in enumerate(H_):
        n0 = .50 + .09*i; s0 = h - .40; ce = V(.34, 1.42, .92); a = TAU*(i/4 + .95*(t - n0)); orb = V(.62*math.sin(a), 1.62 + .10*math.sin(t*5 + i), .30 + .62*math.cos(a)); ob = V((-1)**i*.07, 1.02 + .10*(i % 3), 2.52)
        if n0 < t < h:
            if t < s0: q = suave((t - n0)/.28); x = ce*(1 - q) + orb*q; g = (0, 0, 10*math.sin(t*9 + i))
            else: u = (t - s0)/(h - s0); a0 = TAU*(i/4 + .95*(s0 - n0)); o0 = V(.62*math.sin(a0), 1.62 + .10*math.sin(s0*5 + i), .30 + .62*math.cos(a0)); q = u**1.7; x = o0*(1 - q) + ob*q + V((-1)**i*.55*math.sin(math.pi*u), .30*math.sin(math.pi*u), 0); g = (55*u, 0, 0)
            fx[f'FxFat{i}'] = dict(p=x, g=g, s=1.12*min(1, (t - n0)/.14)*(1 + .06*math.sin(t*17 + i)))
        fx.update(estalla(i, t, h, tuple(ob), .40, .20))
    return con(base(t, p), fx=fx, fatuo=float(ks(t, (0, 1), (.40, 1.35), (.52, .25, 'a'), (2.5, .25), (2.9, 1))), ratito=dict(mira=(20, 14*pulso(t, .5, .8, 1.4, 1.7)), yergue=.7*pulso(t, .5, .8, 2.4, 2.8), ojos='abre', cara='grito' if .55 < t < 1.3 else 'risa'))
def _r_fat(t):
    P = g_(t, 2.80)
    for h in GOLPES['Fuegos_fatuos']: k = pulso(t, h, h + .05, h + .08, h + .26); P = R.mezcla(P, pose(RGO, cuerpo=(-12, 16*(-1)**int(h*9), 0)), .75*k)
    if t > 2.40: w = math.sin(t*21); P = R.mezcla(P, pose(SUSTO, pierna_d=(-40*max(0, w), 0, 0), rod_d=44*max(0, w), pierna_i=(-40*max(0, -w), 0, 0), rod_i=44*max(0, -w), planta_d=0, planta_i=0, cuerpo=(4, 24*math.sin(t*5), 0), ojos=5), sube(t, 2.40, 2.55)*(1 - sube(t, 3.4, 3.7)))
    return [pose(P, lugar=(0, .05*abs(math.sin(t*21))*sube(t, 2.4, 2.55)*(1 - sube(t, 3.4, 3.7)), 2.80 + .18*sube(t, 1.62, 2.4)))]
RIVAL['Fuegos_fatuos'] = _r_fat

GOLPES['Burbujas_de_pantano'] = (1.46, 1.62, 1.78, 1.94, 2.14)
_BUR = ((-.62, 2.05, .24), (.60, 2.10, .22), (.52, 2.85, .25), (-.56, 2.80, .22), (.0, 2.42, .42))
@pelea
def burbujas(t):
    """Tres golpes de bastón en el piso y el pantano se pone a hervir debajo tuyo."""
    to = (.34, .62, .90); y = sum(.24*campana(t, a - .11, .11) for a in to); g = sum(campana(t, a, .10) for a in to); p = sec(t, (0, GUARDIA), (.22, con(GUARDIA, cab=(0, -.03, .10), cabg=(4, 0, 0))), (1.05, con(GUARDIA, cab=(0, -.03, .10), cabg=(4, 0, 0))), (1.30, con(GUARDIA, cabg=(-4, 0, 0), cab=(0, 0, .06), ceno=(8, 8), cejas=((.006, 6), (.006, 6)))), (2.2, con(GUARDIA, cabg=(-4, 0, 0), cab=(0, 0, .06), ceno=(8, 8), cejas=((.006, 6), (.006, 6)))), (2.7, GUARDIA)); p = con(p, baston=cadena(t, GUARDIA['baston'], (0, .20, lug((.40, Yg + .02 + y, .72), (3, 0, -4))), (2.30, 2.75, GUARDIA['baston'])), cab=tuple(np.asarray(p['cab'], float) + V(0, .10*y - .03*g, 0)), temg=(5 + 2*g, 0, 0), mira=(0, 0)); fx = une(marca(0, t, .30, 1.46, 0, 2.42, 1.35), *[onda(i, t, a, .40, .72, .55, .32, 'FxOla', alto=.35) for i, a in enumerate(to)])
    for i, ((x, z, r), h) in enumerate(zip(_BUR, GOLPES['Burbujas_de_pantano'])):
        n0 = .42 + .12*i; u = (t - n0)/(h - n0)
        fx.update(charco(i, t, n0 - .1, 3.1, x, z, r*1.65)) if i < 5 else None
        if 0 < u < 1: e = r*(u**.55)*(1 + .06*math.sin(t*16 + i*2)); fx[f'FxPompa{i}'] = dict(p=(x, e*.42, z), g=(0, -40, 0), s=(e*(1 + .06*math.sin(t*13 + i)), e*(1 - .05*math.sin(t*13 + i)), e))
        fx.update(corona(i % 3, t, h, x, z, r*1.5, .55 if i < 4 else .95, .5)); fx.update(estalla(i, t, h, (x, r*.8, z), .16 + .3*r, .16))
    fx.update(terrones(t, 2.14, (0, .1, 2.42), 0, 10, .8)); return con(base(t, p), fx=fx, ratito=dict(yergue=.5*pulso(t, .3, .5, 2.3, 2.7), arquea=.5*g, ojos='feliz' if t > 1.5 else 'abre'))
def _r_bur(t):
    H_ = GOLPES['Burbujas_de_pantano']; P = g_(t, 2.55); k = sum(pulso(t, h, h + .05, h + .07, h + .24) for h in H_[:4]); P = R.mezcla(P, SUSTO, min(1, k)); y = .16*min(1, k)
    if t > H_[4]: u = t - H_[4]; TO = pose(MAREADO, cuerpo=(17 + 7*math.sin(t*15), 0, 0), cabeza=(-6, 8*math.sin(t*3), 7*math.sin(t*2.2)), brazo_d=(-40, 0, -26), codo_d=(-104, 0, 0), brazo_i=(-20, 0, 12), codo_i=(-40, 0, 0), ojos=5, boca=3); P = claves(t, (H_[4], SUSTO), (H_[4] + .22, SUSTO), (H_[4] + .50, TO), (3.6, TO)); y = .62*4*lim(u/.42)*(1 - lim(u/.42))
    v = sube(t, 1.7, 2.3)*(1 - .5*sube(t, 3.0, 3.5)); return [pose(P, lugar=(0, y, 2.55), tinte=(1 - .30*v, 1 + .10*v, 1 - .34*v))]
RIVAL['Burbujas_de_pantano'] = _r_bur

GOLPES['Lluvia_de_un_siglo'] = tuple(1.62 + .20*i for i in range(9))
_GOT = ((-.95, 1.75), (.90, 2.95), (.10, 1.65), (-.80, 3.10), (1.05, 1.95), (.15, 3.45), (-1.15, 2.45), (.35, 2.45), (-.30, 2.55))
@pelea
def lluvia(t):
    """Para él la lluvia cae despacio: nueve gotas enormes quedan colgando sobre tu cabeza... y se sueltan de a una."""
    U1 = con(GUARDIA, cab=(0, .07, -.05), cabg=(-24, 0, 0), parp=(.1, .1), mira=(0, 20), cejas=((.012, -6), (.012, -6)), baston=lug((.34, 1.14, .60), (-4, 0, -6)), tallos=((-10, 4, 1.2), (-10, 4, 1.2)), bigotes=dict(I=br((-.42, 1.30, .60), (-.2, 1, .1), 9, rizo=30, sal=(1, .6, .2)))); U2 = con(GUARDIA, cab=(0, -.05, .14), cabg=(6, 0, 0), baston=lug((.38, .74, .72), (10, 0, -8)), parp=(.4, .4)); p = sec(t, (0, GUARDIA), (.48, U1), (1.40, U1), (1.62, U2, 'a'), (3.3, U2), (3.8, GUARDIA)); fx = {}
    for i, ((x, z), h) in enumerate(zip(_GOT, GOLPES['Lluvia_de_un_siglo'])):
        n0 = .46 + .055*i; ca = h - .20; y0 = 2.75 + .18*math.sin(i*2.4)
        if n0 < t < h: v = lim((t - ca)/.20); y = (y0 - .16*(min(t, ca) - n0))*(1 - v*v) + .12*v*v; fx[f'FxGota{i}'] = dict(p=(x + .02*math.sin(t*2.2 + i), y, z), g=(0, -40, 0), s=(1.75*suave((t - n0)/.4)*(1 - .25*v)*(1 + .05*math.sin(t*4 + i)), 1.75*suave((t - n0)/.4)*(1 + .75*v), 1.75*suave((t - n0)/.4)*(1 - .25*v)))
        fx.update(marca(i, t, n0 + .12, h, x, z, .46)); fx.update(corona(i % 4, t, h, x, z, .62, .80, .42, 'FxSalta'))
    return con(base(t, p), fx=fx, ratito=dict(mira=(0, 26*pulso(t, .5, .8, 1.5, 1.8)), helecho=.35*pulso(t, 1.6, 1.8, 3.2, 3.6), ojos='feliz' if t > 1.6 else 'abre', yergue=.5*pulso(t, .5, .8, 3.2, 3.6)))
def _r_llu(t):
    h = GOLPES['Lluvia_de_un_siglo'][8]; X_K = ks(t, (1.50, (0, 2.45)), (1.86, (-.45, 2.30)), (2.10, (.05, 2.62)), (2.42, (.62, 2.70)), (2.74, (.60, 2.62)), (3.04, (-.30, 2.55))); x, z = float(X_K[0]), float(X_K[1]); MIRA = pose(en_guardia(t), cabeza=(-30, 0, 0), ojos=1, boca=0); P = claves(t, (0, en_guardia(t)), (.55, en_guardia(t)), (.80, MIRA), (1.50, MIRA), (1.62, camina(t, 1.6, SUSTO)), (3.0, camina(t, 1.6, SUSTO)))
    if t < h: return [pose(P, lugar=(x, 0, z))]
    k = float(ks(t, (h, .55), (h + .10, .62), (h + .24, 1.10, 'd'), (h + .36, 1.0))); a = 1 + (1 - k)*.4; SA = pose(R.QUIETO, cabeza=(12, 34*math.sin(t*30)*pulso(t, h + .35, h + .45, h + .85, h + .95), 0), brazo_d=(-6, 0, 22), brazo_i=(-6, 0, -22), ojos=3, boca=4); return [pose(R.mezcla(RGO, SA, sube(t, h + .15, h + .32)), lugar=(-.30, 0, 2.55), s=(a, k, a), tinte=(.72, .84, 1.10))]
RIVAL['Lluvia_de_un_siglo'] = _r_llu

GOLPES['Espiral_de_barro'] = (1.40, 2.45)
@pelea
def espiral_de_barro(t):
    """Dibuja una espiral en el aire y la misma espiral aparece en el piso: te arrastra al centro y se cierra."""
    a, b = GOLPES['Espiral_de_barro']; u = lim((t - .28)/.95); an = TAU*2.0*u; r = .06 + .20*u; w = pulso(t, .10, .30, 1.35, 1.75); di = br((-.10 + r*math.sin(an), 1.02 + r*math.cos(an), 1.05), (.1, .1, 1), NB - 1.0, sal=(1, .1, .5), fija=.93); C1 = con(GUARDIA, cab=(0, -.02, .08), cabg=(0, 0, 0), parp=(.25, .25), mira=(0, 0)); C2 = con(GUARDIA, cab=(0, -.14, .26), cabg=(20, 0, 0), ceno=(22, 22), baston=lug((.36, .72, .86), (22, 0, -8)))
    p = sec(t, (0, GUARDIA), (.30, C1), (1.22, C1), (a, C2, 'a'), (b - .15, C2), (b, con(C2, cab=(0, -.20, .26), cabg=(28, 0, 0)), 'a'), (b + .25, con(C2, cab=(0, -.20, .26), cabg=(28, 0, 0))), (b + .85, GUARDIA)); p = con(p, bigotes=dict(I=[(1 - w, p['bigotes']['I']) if isinstance(p['bigotes']['I'], dict) else (1 - w, GUARDIA['bigotes']['I']), (w, di)]), cabg=tuple(np.asarray(p['cabg'], float) + V(5*math.cos(an), 5*math.sin(an), 0)*w))
    c = (0, 2.55); k = sube(t, .30, 1.20)*(1 - sube(t, a - .02, a + .10)); m_ = sube(t, a - .04, a + .16)*(1 - sube(t, b - .06, b + .10)); gi = -300*max(0, t - a) - 40*t; ci = 1 - .45*sube(t, b - .35, b)
    fx = une({'FxTrazo': dict(p=(c[0], .004, c[1]), g=(0, 60*t, 0), s=(1.9*k, 1, 1.9*k))} if k > .02 else {}, {'FxRemolino': dict(p=(c[0], .0, c[1]), g=(0, -gi, 0), s=(1.9*ci, 1.0 + 1.9*m_*(.8 + .2*math.sin(t*30)), 1.9*ci))} if m_ > .03 else {}, marca(0, t, .28, a, c[0], c[1], 1.95), charco(0, t, b - .05, 3.9, c[0], c[1], .82), corona(0, t, b, c[0], c[1], .95, 1.35, .60), corona(1, t, b + .06, c[0], c[1], .60, 1.0, .55), terrones(t, b, (c[0], .15, c[1]), 0, 12, 1.0, abre=1.1)); return con(base(t, p), fx=fx, ratito=dict(mira=(20*math.sin(an)*w, 8), tallos=(0, 12*w), yergue=.6*pulso(t, .3, .5, 2.6, 3.0), ojos='feliz' if t > b else 'abre'))
def _r_esp(t):
    a, b = GOLPES['Espiral_de_barro']; z0, zc = 3.55, 2.55; u = lim((t - a)/(b - a)); q = u**1.25; r = (z0 - zc)*(1 - q); f = TAU*1.25*q; x, z = r*math.sin(f), zc + r*math.cos(f); COR = camina(t, 2.4, pose(SUSTO, cuerpo=(-22, 0, 0)))
    if t < a: return [g_(t, z0)]
    if t < b: return [pose(R.mezcla(g_(t, z0), COR, sube(t, a, a + .15)), lugar=(x, 0, z), mira=180 - math.degrees(f)*.4, cuerpo=(-20 + 6*math.sin(t*20), 10*math.sin(t*9), 0))]
    hu = float(ks(t, (b, 0), (b + .16, -.62, 'a'), (3.25, -.55), (3.42, .10, 'd'), (3.56, 0))); FOR = pose(MAREADO, cuerpo=(14*math.sin(t*9), 22*math.sin(t*7), 0), cabeza=(-8, 0, 8*math.sin(t*9)), brazo_d=(-58 + 26*math.sin(t*9), 0, 38), brazo_i=(-58 - 26*math.sin(t*9), 0, -38), codo_d=(-20, 0, 0), codo_i=(-20, 0, 0), pierna_d=(0, 0, 0), pierna_i=(0, 0, 0), rod_d=0, rod_i=0, ojos=5 if t < 2.9 else 2, boca=5 if t < 2.9 else 2, piso=False); return [pose(R.mezcla(FOR, g_(t, zc), sube(t, 3.35, 3.60)), lugar=(0, hu, zc), mira=180 - 180*(1 - sube(t, b, b + .3)), piso=t > 3.45)]
RIVAL['Espiral_de_barro'] = _r_esp

GOLPES['Meditacion'] = (2.52, 2.88, 3.24)
@pelea
def meditacion(t):
    """Flota y se cura... mientras haya silencio. Tres golpes seguidos y se cae sentado."""
    H_ = GOLPES['Meditacion']; fin = H_[2]; w = math.sin(t*3.2); su = float(ks(t, (.25, 0), (.95, 1, 'd'), (fin, 1), (fin + .22, 0, 'a'))); flo = lambda s: br((s*.10, .60 + .012*w, .86), (-s*.8, .1, .3), 9.5, rizo=36, eje=(0, s, .2), sal=(1, -.4, .3), fija=.75); M1 = con(REPOSO, cab=(0, .02, .0), cabg=(-3, 0, 0), paz=1.0, cejas=((.008, -10), (.008, -10)), pie=dict(estira=.72, achata=1.15, onda=.05, cola=(26, 0), alza=16), temg=(0, 0, 0), bigotes=dict(D=flo(1), I=flo(-1)), baston=lug((.58, Yg + .10, .30), (0, 0, -3)), respira=.8)
    ca = con(REPOSO, cab=(0, .04, -.10), cabg=(-18, 0, 10), parp=(-.2, -.2), pup=.6, boca=16, cejas=((.018, -14), (.018, -14)), pie=dict(achata=.70), temg=(-10, 0, 6), bigotes=dict(D=BIG_I, I=BIG_I), baston=lug((.60, Yg - .1, .30), (0, 0, -20))); p = sec(t, (0, GUARDIA), (.30, con(REPOSO, paz=1.0)), (.95, M1), (fin, M1), (fin + .22, ca, 'a'), (fin + .45, con(ca, cabg=(12, 0, -8), cab=(0, -.10, .02))), (4.75, con(ca, cabg=(12, 0, -8), cab=(0, -.10, .02))), (5.25, GUARDIA)); ma = pulso(t, fin + .30, fin + .55, 4.65, 4.95); q = t*7; sac = sum(pulso(t, h, h + .04, h + .06, h + .24) for h in H_)
    p = con(p, raiz=(0, .34*su + .018*w*su, 0), mareo=ma, cab=tuple(np.asarray(p['cab'], float) + V(.07*math.sin(q)*ma, .0, .05*math.cos(q)*ma - .06*sac)), cabg=tuple(np.asarray(p['cabg'], float) + V(8*math.cos(q)*ma - 14*sac, 0, 14*math.sin(q)*ma)), campana=0.0, paz=p['paz']*(1 - .0*sac), temg=tuple(np.asarray(p['temg'], float) + V(-5*sac, 0, 0)))
    k = sube(t, .45, .95)*(1 - sube(t, fin, fin + .15)); fx = une({'FxMandala': dict(p=(0, .004, -.05), g=(0, 40*t, 0), s=(1.35*k, 1, 1.35*k))} if k > .02 else {}, *[estalla(i, t, h, ((-1)**i*.10, 1.02 + .06*i, .82), .46) for i, h in enumerate(H_)], onda(0, t, fin + .22, 0, 0, 1.1, .45, 'FxOla', alto=.6), terrones(t, fin + .22, (0, .05, 0), 0, 8, .7), {'FxMareo': dict(p=(p['cab'][0], 1.60, .50), g=(6, t*260, 0), s=1.05*ma)} if ma > .02 else {})
    for i in range(6):
        u = ((t - .7)/1.3 + i/6) % 1.0; a = TAU*(i*.37 + int((t - .7)/1.3 + i/6)*.29); e = math.sin(math.pi*u)*k*(t > .75 + .1*i)
        if e > .03: fx[f'FxMas{i}'] = dict(p=(.72*math.sin(a), .25 + 1.35*u, .10 + .72*math.cos(a)), g=(0, -40, 0), s=1.25*e)
    return con(base(t, p), fx=fx, luces=(1, 1, 1, 1), fatuo=1 + .25*k*math.sin(t*5), ratito=dict(yergue=.7*pulso(t, 2.3, 2.45, 4.4, 4.8), cara='muda' if .4 < t < H_[0] else ('grito' if t < 4.0 else 'risa'), ojos='cierra' if .9 < t < 2.3 else 'abre', helecho=.8*pulso(t, fin + .15, fin + .25, fin + .6, fin + 1.0)))
def _r_med(t):
    H_ = GOLPES['Meditacion']; z = float(ks(t, (0, 2.9), (1.45, 2.9), (2.25, 1.30), (3.60, 1.30), (4.1, 1.85))); P = claves(t, (0, en_guardia(t)), (1.40, en_guardia(t)), (1.55, camina(t, 1.4)), (2.20, camina(t, 1.4)), (2.32, en_guardia(t)))
    for i, h in enumerate(H_):
        s = 'd' if i % 2 == 0 else 'i'; o = 'i' if s == 'd' else 'd'; PU = pose(RG, cuerpo=(18, -26 if s == 'd' else 30, 0), cabeza=(-8, 14 if s == 'd' else -16, 0), **{f'brazo_{s}': (-96, 0, 0), f'codo_{s}': (0, 0, 0), f'brazo_{o}': (-30, 0, 14 if o == 'd' else -14), f'codo_{o}': (-100, 0, 0)}); CA = pose(RG, cuerpo=(2, 28 if s == 'd' else -28, 0), **{f'brazo_{s}': (10, 0, 0), f'codo_{s}': (-100, 0, 0)}); P = R.mezcla(P, CA, pulso(t, h - .24, h - .12, h - .10, h - .02)); P = R.mezcla(P, PU, pulso(t, h - .08, h, h + .07, h + .20))
    if t > 3.7: P = R.mezcla(P, pose(R.QUIETO, brazo_d=(-150, 0, 20), brazo_i=(-150, 0, -20), ojos=5, boca=1), sube(t, 3.7, 4.0)*(1 - sube(t, 4.9, 5.2)))
    return [pose(P, lugar=(0, .10*abs(math.sin(t*9))*(4.0 < t < 4.9), z))]
RIVAL['Meditacion'] = _r_med

GOLPES['La_hora_del_silencio'] = (.95, 1.75, 2.55, 3.72)
@pelea
def hora_del_silencio(t):
    """El letrero cuenta al revés: 3, 2, 1, 0. Con cada campanada se apaga un piso del templo. En el cero no se oye nada... y revienta el silencio."""
    c1, c2, c3, h = GOLPES['La_hora_del_silencio']; O1 = con(REPOSO, cab=(0, .04, -.04), cabg=(-8, 0, 0), parp=(.0, .0), ceno=(16, 16), cejas=((-.002, 16), (-.002, 16)), mira=(0, 4), tallos=((0, 0, 1.12), (0, 0, 1.12)), baston=lug((.42, Yg + .06, .60), (0, 0, -2)), bigotes=dict(I=br((-.40, 1.36, .30), (.1, 1, -.4), 10, rizo=30, sal=(1, .7, .0)))); O2 = con(O1, cab=(0, .12, -.08), cabg=(-14, 0, 0), paz=1.0, cejas=((.010, -6), (.010, -6)), tallos=((0, 0, 1.2), (0, 0, 1.2)))
    G1 = con(REPOSO, cab=(0, -.16, .28), cabg=(18, 0, 0), parp=(-.35, -.35), pup=.55, ceno=(26, 26), cejas=((-.002, 22), (-.002, 22)), tallos=((24, 0, 1.25), (24, 0, 1.25)), temg=(12, 0, 0), baston=lug((.40, Yg, .84), (6, 0, -4)), bigotes=dict(I=br((-.70, .95, 1.00), (-.6, .3, .9), 10, rizo=16, sal=(1, .2, .4)))); Z1 = con(REPOSO, cab=(0, -.15, .06), cabg=(30, 0, 6), parp=(.96, .96), cejas=((-.004, -12), (-.004, -12)), temg=(4, 0, 0), boca=6, cach=1.06)
    p = sec(t, (0, GUARDIA), (.45, O1), (c3 + .25, O1), (c3 + .55, O2), (h - .12, O2), (h, G1, 'a'), (h + .50, G1), (h + 1.10, Z1), (h + 2.75, Z1), (h + 3.35, GUARDIA)); gol = sum(math.exp(-3.2*(t - c))*math.sin(9*(t - c)) for c in (c1, c2, c3) if t > c); em = sum(campana(t, c, .16) for c in (c1, c2, c3)); p = con(p, campana=30*gol, cab=tuple(np.asarray(p['cab'], float) + V(0, -.05*em, .02*em)), temg=tuple(np.asarray(p['temg'], float) + V(0, 0, 2.2*gol)))
    n = 0 if t < .30 else 3; ci = 0 if t < .28 else ((0, 3, sube(t, .28, .52)) if t < c1 else ((3, 2, sube(t, c1, c1 + .22)) if t < c2 else ((2, 1, sube(t, c2, c2 + .22)) if t < c3 else (1, 0, sube(t, c3, c3 + .22))))); vu = sube(t, h + 2.3, h + 2.7); lu = (1 - sube(t, c3, c3 + .05)*(1 - vu), 1 - sube(t, c2, c2 + .05)*(1 - vu), 1 - sube(t, c1, c1 + .05)*(1 - vu), 1 - sube(t, c3 + .3, c3 + .4)*(1 - vu)); os_ = sube(t, c3 + .2, c3 + .4)*(1 - sube(t, h, h + .05))
    fx = une(marca(0, t, .40, h, 0, 0, 3.4), *[campanada(t, c, 2*i, .80, -40) for i, c in enumerate((c1, c2, c3))], *[palabra(f'FxTolon{i}', t, c, c + .60, (-.12, 1.98, -.20), .72, (0, -38, 0), .010) for i, c in enumerate((c1, c2, c3))], onda(0, t, h, 0, 0, 3.5, .70, 'FxOla', alto=1.5), *[anillo(i, t, h + .08*i, (0, .10 + .22*i, 0), (.2, 3.7 - .35*i), .70, (90, 0, 0), .9, (0, .25*i, 0), 'FxCallo') for i in range(5)], {f'FxZeta{i}': dict(p=(.22 + .16*u + .03*math.sin(u*9), 1.18 + .55*u, .66), g=(0, -30, 14*math.sin(u*6)), s=1.1*math.sin(math.pi*u)**.7) for i in range(3) for u in [((t - h - 1.2)/1.3 + i/3) % 1.0] if h + 1.25 < t < h + 2.8}, icono('FxMareo', t, h + .55, h + 1.75, RIVAL['La_hora_del_silencio'](t)[0], 1.0, .62, 0, 260) if t < h + 1.75 else {})
    return con(base(t, p), cifra=ci, luces=lu, fatuo=(1 - .8*os_)*(1 + 1.2*campana(t, h, .15)), fx=fx, ratito=dict(cara='grito' if t < c3 else 'muda', arquea=.9*em, helecho=.6*em + pulso(t, h, h + .06, h + .5, h + 1.0), yergue=.6*em, ojos='feliz' if t < c3 else ('abre' if t < h + .8 else 'cierra')))
def _r_hor(t):
    c1, c2, c3, h = GOLPES['La_hora_del_silencio']; z = 2.55 + .10*sum(sube(t, c, c + .12) for c in (c1, c2, c3)); P = R.mezcla(g_(t, z), pose(SUSTO, lugar=(0, 0, z), brazo_d=(-150, 0, -14), codo_d=(-110, 0, 0), brazo_i=(-150, 0, 14), codo_i=(-110, 0, 0), cuerpo=(14, 0, 0), ojos=5, boca=4), sum(pulso(t, c, c + .08, c + .25, c + .5) for c in (c1, c2, c3))); P = R.mezcla(P, pose(R.QUIETO, cabeza=(0, 34*math.sin((t - c3)*6), 0), ojos=1, boca=0), pulso(t, c3 + .45, c3 + .65, h - .02, h))
    if t < h + .08: return [pose(P, lugar=(0, 0, z))]
    f = lambda u: vuelo(u, h + .08, .70, .85, z, 1.7, 0, 0, final=-88); LE = se_para(t, h + 1.75, f(h + 1.75), g_(t, z + 1.75)); return [f(t) if t < h + 1.75 else pose(LE, lugar=(0, LE['lugar'][1], LE['lugar'][2] + float(ks(t, (h + 2.35, 0), (h + 3.3, -1.1)))))]
RIVAL['La_hora_del_silencio'] = _r_hor

# ============================================================================== RABIETA
GOLPES['Silencio'] = (1.62,)
@pelea
def rabieta(t):
    """Ratito no para de tocar la campana. Él aguanta, aguanta... y grita «¡SILENCIO!» más fuerte que nadie en todo el pantano. Después se da cuenta."""
    h = 1.62; fin = 2.62; tol = [.22, .55, .88, 1.16]; A1 = con(GUARDIA, cab=(0, -.03, .04), cabg=(6, 0, 0), parp=(.5, .5), cejas=((-.004, 10), (-.004, 10))); A2 = con(A1, cab=(0, -.18, -.06), cabg=(14, 0, 0), parp=(1, 1), ceno=(24, 24), cach=1.45, cejas=((-.008, 24), (-.008, 24)), tallos=((14, -10, .72), (14, -10, .72)), temg=(-3, 0, 0), onda_c=(.03, .2))
    G1 = con(GUARDIA, cab=(0, .10, .42), cabg=(-10, 0, 0), cabs=1.26, parp=(-.35, -.35), pup=.42, ceno=(30, 30), cejas=((.004, 28), (.004, 28)), boca=44, lengua=1.6, cach=.86, tallos=((22, 6, 1.35), (22, 6, 1.35)), temg=(-8, 0, 0), pie=dict(alza=16), viento=0, bigotes=dict(D=toma('Baston', .10, 200), I=br((-.72, 1.12, .20), (-.7, .4, -.8), 10, rizo=12, onda=.03, hz=4, sal=(1, .4, -.4))))
    PA = con(REPOSO, cab=(0, .05, -.02), cabg=(-4, 0, 0), parp=(-.25, -.25), pup=.62, tallos=((0, -4, 1.3), (0, -4, 1.3)), cejas=((.022, -12), (.022, -12))); L1 = con(PA, cabg=(0, -30, 0), mira=(-24, 0)); L2 = con(PA, cabg=(0, 30, 0), mira=(24, 0)); VE = con(REPOSO, cab=(0, -.10, .02), cabg=(16, -10, 4), parp=(.45, .45), mira=(14, 10), cejas=((.012, -20), (.012, -20)), cach=1.18, bigotes=dict(I=br((-.02, .850, .820), (.5, .35, .2), 10.0, rizo=14, eje=(0, 1, 0), sal=(.9, -.5, .8), fija=.85)))
    p = sec(t, (0, GUARDIA), (.25, A1), (.80, A1), (1.12, A2), (h - .10, A2), (h, G1, 'a'), (fin, G1), (fin + .16, PA, 'd'), (fin + .55, PA), (fin + .75, L1), (fin + 1.0, L1), (fin + 1.22, L2), (fin + 1.45, L2), (fin + 1.85, VE), (fin + 3.0, VE), (fin + 3.5, GUARDIA)); te = pulso(t, .85, 1.25, h - .08, h - .04); gr = pulso(t, h - .02, h + .04, fin - .10, fin); to_ = sum(campana(t, c, .10) for c in tol)
    p = con(p, cab=tuple(np.asarray(p['cab'], float) + V(.008*math.sin(t*80), .006*math.sin(t*67), 0)*te + V(.012*math.sin(t*95), .010*math.sin(t*83), 0)*gr), cabg=tuple(np.asarray(p['cabg'], float) + V(2.5*math.sin(t*61), 0, 3*math.sin(t*74))*gr), campana=26*sum(math.exp(-3*(t - c))*math.sin(11*(t - c)) for c in tol if t > c), viento=0.0)
    if h - .02 < t < fin: p = con(p, boca=float(ks(t - h, (0, 9), (.07, 9), (.10, 24), (.17, 24), (.21, 13), (.25, 35), (.37, 35), (.42, 12), (.48, 9), (.53, 22), (.61, 47), (.98, 45), (1.0, 40))))          # la boca dice SI-LEN-CIO, con las mismas sílabas del sonido
    elif fin + 1.95 < t < fin + 2.62: p = con(p, boca=float(ks(t - fin - 1.95, (0, 0), (.04, 0), (.07, 14), (.14, 14), (.19, 7), (.24, 5), (.28, 17), (.44, 17), (.50, 3), (.66, 0))))          # y PER-DÓN, bajito
    q = lugar('templo', tuple(T.en_eje(T.Y_CAMP + .026) + T.dirr(-1.35)*.122), np.column_stack([np.cross(T.EJE, T.dirr(-1.35)), T.EJE, T.dirr(-1.35)]), 1.32); lu = 1.0 if not h < t < fin else (1.0 if math.sin(t*70) > -.2 else .3); fx = une(cuna(t, .55, h, 0, .50, 4.2), *[anillo(i, t, c, BELL, (.08, .40), .42, (0, -34, 0), .5) for i, c in enumerate(tol)], palabra('FxSilencio', t, h, fin + .05, (-.02, 2.22, 1.0), 1.62, (0, -48, 0), .024), *[anillo((k % 6), t, h + .11*k, (0, .92, 1.05), (.10, 1.55), .55, (0, 0, 0), 1.1, (0, .12, 3.0)) for k in range(int(max(0, (t - h)/.11)) - 5, int(max(0, (t - h)/.11)) + 1) if 0 <= k < 9 and t > h], palabra('FxPerdon', t, fin + 1.90, fin + 3.0, (-.05, 1.72, .55), .92, (0, -30, 0)), {f'FxGotita{0}': dict(p=(-.21, 1.10 - .10*sube(t, fin + 1.0, fin + 1.7), .60), s=1.2*pulso(t, fin + .7, fin + .8, fin + 1.6, fin + 1.75))} if fin + .7 < t < fin + 1.75 else {})
    return con(base(t, p), fx=fx, luces=(lu, lu, lu, 1), fatuo=1 + .5*gr, ratito=dict(en=cadena(t, RT_CASA, (.02, .20, q), (fin + 1.6, fin + 2.2, dict(RT_CASA))), arquea=.9*to_, yergue=.7*to_ + .8*gr, cara='grito' if t < h else ('muda' if t < fin + 1.7 else 'risa'), ojos='feliz' if t < 1.2 else ('cierra' if gr > .3 else 'abre'), helecho=.3*to_ + 1.0*gr, mira=(12*to_, 8 - 14*gr)))
def _r_rab(t):
    h, fin = 1.62, 2.62; z = 2.05 + float(ks(t, (h, 0), (fin, 3.0, 'l'), (fin + .3, 3.15, 'd'))); EM = pose(SUSTO, cuerpo=(34, 0, 0), cabeza=(10, 0, 0), brazo_d=(-104, 0, 16), codo_d=(-82, 0, 0), brazo_i=(-104, 0, -16), codo_i=(-82, 0, 0), pierna_d=(-44, 0, 5), rod_d=12, pierna_i=(-24, 0, -5), rod_i=8, planta_d=20, planta_i=8, ojos=5, boca=5); P = claves(t, (0, en_guardia(t)), (h, en_guardia(t)), (h + .10, EM), (fin, EM), (fin + .35, pose(R.QUIETO, ojos=1, boca=0, brazo_d=(-8, 0, 8), brazo_i=(-8, 0, -8))), (fin + 2.0, pose(R.QUIETO, ojos=1, boca=0)), (fin + 2.3, camina(t, 1.4)))
    if t > fin + 2.2: z = 5.2 - 1.6*lim((t - fin - 2.2)/1.2)
    return [pose(P, lugar=(.03*math.sin(t*50)*(h < t < fin), 0, z))]
RIVAL['Silencio'] = _r_rab

CLIPS = [('Farolazo', 1.95, farolazo), ('Bigotazo', 2.45, bigotazo), ('Portazo', 3.45, portazo), ('Cuello_de_resorte', 2.95, cuello_de_resorte), ('Concha_rodante', 5.0, concha_rodante), ('Templazo', 3.35, templazo), ('Campanazo', 3.85, campanazo), ('Coletazo', 2.85, coletazo),
         ('Rastro_de_baba', 4.05, rastro_de_baba), ('Shhh', 2.75, shhh), ('Fuegos_fatuos', 3.75, fuegos_fatuos), ('Burbujas_de_pantano', 3.65, burbujas), ('Lluvia_de_un_siglo', 4.55, lluvia), ('Espiral_de_barro', 4.0, espiral_de_barro), ('Meditacion', 5.35, meditacion), ('La_hora_del_silencio', 7.25, hora_del_silencio), ('Silencio', 6.25, rabieta)]
