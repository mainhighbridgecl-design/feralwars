"""Los ataques de la Pulga luchadora: ocho de lucha, ocho de picazón y la rabieta. Cada uno sale de su cuerpo o de lo que lleva puesto, avisa en el piso y le hace algo al jugador.

RIVAL[clip](t) dice qué le pasa al jugador en ese segundo (lista de posturas de caracol_rival.py): la mitad de un ataque es ver cómo le llega.
Los números (daño, estados, esquiva) están en pulga_tabla.py. Los segundos de cada golpe, en GOLPES: los leen la animación, el rival, la cámara y el sonido.
"""
import functools, json as _js
from pulga_clips import *
from pulga_clips import _lista, _mas
from pulga_actor import _entera
import caracol_rival as R
from caracol_rival import pose, GUARDIA as RG, SUSTO, GOLPE as RGO, TIRADO, MAREADO, VUELA as RVU, en_guardia, mareado, camina, vuelo, se_para, claves
RIVAL, GOLPES = {}, {}
_AR = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'pulga_arcos.json'); ARCOS = _js.load(open(_AR)) if os.path.exists(_AR) else {}
def arma(i, t, n, ancho=1.0, queda=.16, crece=1.0): return arco(i, t, ARCOS[n], ancho, queda, crece) if n in ARCOS else {}
_J = {}
def jugador():
    if 'j' not in _J: _J['j'] = R.Jugador()
    return _J['j']
def cabeza_de(P, q=(0, .30, 0)): return jugador().punto(P, 'cabeza', q)
def pelea(f):
    """Todo ataque sale de la guardia y vuelve a ella (el empalme lo hace empalma(), en la lista del final)."""
    @functools.wraps(f)
    def g(t):
        return f(t)
    g.previo = g.vuelve = (guardia, T_GU); return g
def base(t, p): w = TAU*t/T_GU; return con(p, respira=.5 + .5*math.sin(w*2))
def viaja(p, t, *S, x0=(0, 0, 0)):
    """Se traslada a saltos: S = (desde, hasta, destino, alto). Los pies que pisan el mundo la siguen."""
    x = V(*x0); y = 0.0
    for a, b, d, alto in S:
        if t >= b: x = V(*d); continue
        if t > a: u = (t - a)/(b - a); x = x*(1 - u) + V(*d)*u; y = 4*alto*u*(1 - u)
        break
    F_ = {**PIES0, **p['pies']}; return con(p, raiz=tuple(np.asarray(p['raiz'], float) + x + V(0, y, 0)), pies={l: [(w, dict(q, en='suelo', p=tuple(np.asarray(q['p'], float) + V(0, y, 0))) if q['en'] == 'mundo' else q) for w, q in _lista(F_[l])] for l in 'DI'})
def recibe(t, t0, P, z, dz=.30, fuerza=1.0, vuelve=.55):
    """Un golpe normal: se dobla hacia atrás, resbala y vuelve a la guardia."""
    k = pulso(t, t0, t0 + .06, t0 + .16, t0 + .16 + vuelve); return pose(R.mezcla(P, RGO, min(1, k*fuerza)), lugar=(0, 0, z + dz*(1 - (1 - lim((t - t0)/.32))**2.4)*(t >= t0)))
def g_(t, z=1.6, **k): return pose(en_guardia(t), lugar=(0, 0, z), **k)
def icono(n, t, t0, t1, P, s=1.0, dy=.52, x=0.0, gira=0.0, gy=-40):
    if not t0 < t < t1: return {}
    k = pulso(t, t0, t0 + .14, t1 - .16, t1); c = cabeza_de(P, (x, dy + .02*math.sin(t*4), 0)); return {n: dict(p=c + V(0, .05*(1 - k), 0), g=(0, gy + gira*t, 0), s=max(.002, s*k))}
def pegado(n, t, t0, t1, P, q, s=1.0, parte='cabeza'):
    """Algo que le queda pegado en la cara al rival."""
    if not t0 < t < t1: return {}
    Rm, x, _ = jugador().marcos(P)[0][parte]; k = pulso(t, t0, t0 + .06, t1 - .20, t1); return {n: dict(p=x + Rm @ V(*q), g=Rm, s=max(.002, s*k*(1 + .5*campana(t, t0 + .06, .08))))}
def cae_de(t, t0, dura, p0, z1, vueltas=0.0, desde=0.0, final=-88, cae=TIRADO, mira=180, mira0=None):
    """Sale despedido desde un lugar alto p0 = (x, y, z) y cae acostado en z1."""
    u = lim((t - t0)/dura); y = p0[1]*(1 - u) + 4*.42*u*(1 - u); b1 = lim((t - t0 - dura)/.26); y = y if u < 1 else .30*b1*(1 - b1); an = desde + (final - 360*vueltas - desde)*u; al = abs(math.sin(math.radians(an))); m0 = mira if mira0 is None else mira0
    P = R.mezcla(RVU, cae, sube(t, t0 + dura*.8, t0 + dura + .08)); return pose(P, lugar=(p0[0]*(1 - u), y - .27*al*sube(t, t0 + dura*.6, t0 + dura), p0[2]*(1 - u) + z1*u + .22*b1), girar=(an, 0, 0), piso=False, mira=m0*(1 - sube(t, t0, t0 + dura*.7)) + mira*sube(t, t0, t0 + dura*.7))
def polvareda(i, t, t0, x, z, r=1.0): return une(onda(i, t, t0, x, z, r, .42, 'FxOla', alto=.7), terrones(t, t0, (x, .05, z), 0, 9, .75))

# === ATAQUES
# ============================================================================== LUCHA
GOLPES['Manazo'] = (.87,)
@pelea
def manazo(t):
    """Una palma abierta con todo el cuerpo detrás."""
    h = .87; W1 = con(GUARDIA, cad=(.02, -.115, -.05), cadg=(4, -16, 0), panza=(0, -10, 0), pecho=(-4, -30, 6), cab=(-4, 6, 0), parp=(.0, .0), manos={**GARRA, '1I': mano((-.44, 1.02, -.26), 'cuerpo', (-.35, .80, -.45), (0, .2, 1), (-1, .1, -.5), .0), '1D': mano((.20, .86, .36), 'cuerpo', (0, .3, 1), (0, -.3, 1), (1, -.5, -.1), .0)}, boca=4); H1 = con(GUARDIA, cad=(0, -.02, .06), cadg=(12, 16, 0), panza=(4, 12, 0), pecho=(8, 34, -4), cab=(2, -6, 0), manos={**GARRA, '1I': mano((-.02, 1.13, .60), 'cuerpo', (.10, .80, .55), (.45, 0, 1), (-1, .1, -.1), .0), '1D': mano((.34, .80, -.14), 'cuerpo', (.4, -.2, -.6), None, (1, -.2, -.6), .8)}, boca=16, pies=dict(D=pata(.02, .06, .18, 6), I=pata(-.04, .04, -.22, 58))); F1 = con(H1, cadg=(16, 26, 0), pecho=(14, 52, -6), manos={**H1['manos'], '1I': mano((.30, .92, .46), 'cuerpo', (.75, .1, .5), (.3, -.2, 1), (-1, .2, .2), .1)}); L1 = con(GUARDIA, cad=(0, -.15, .02), cadg=(20, 10, 0), pecho=(8, 24, 0), manos={**GARRA, '1I': mano((.22, .72, .34), 'cuerpo', (.6, -.4, .5), (.2, -.6, .6), (-1, .1, .1), .2)})
    p = sec(t, (0, GUARDIA), (.40, W1, 'd'), (.68, W1), (h, H1, 'a'), (h + .11, F1, 'd'), (1.08, L1), (1.24, L1), (1.80, GUARDIA)); p = viaja(p, t, (.68, 1.06, (0, 0, .66), .24), (1.30, 1.62, (0, 0, 0), .14)); return con(base(t, p), fx=une(cuna(t, .15, h, 0, .25, 1.65), arma(0, t, 'Manazo'), estalla(0, t, h, (-.03, 1.30, 1.34), .66), palabra('FxPaf', t, h, h + .50, (-.10, 1.98, 1.30), .58, (0, -62, 0), .008)), roncha=dict(en=R_HOMBRO, cara='grito' if .7 < t < 1.3 else 'risa', brazos=dict(I=(-.045, .055, .050), D=(.050, .030, .060)), mira=(12, 4)))
RIVAL['Manazo'] = lambda t: [pose(recibe(t, .87, en_guardia(t), 1.62, .40), cabeza=(recibe(t, .87, en_guardia(t), 1.62)['cabeza'][0], recibe(t, .87, en_guardia(t), 1.62)['cabeza'][1] + 44*pulso(t, .87, .92, .98, 1.4), 0))]

PATADA = con(None, cadg=(-6, 0, 0), panza=(6, 0, 0), pecho=(8, 0, 0), cab=(62, 0, 0), cabp=(0, 0, .02), parp=(.05, .05), ceno=(20, 20), cejas=((-.004, 16), (-.004, 16)), boca=15, pies=dict(D=pata(-.125, -.130, .10, -30), I=pata(.125, -.130, .10, -30)), manos=ABRE, gaster=(28, 0))
GOLPES['Patadas'] = (1.15,)
@pelea
def patadas(t):
    """Con los dos pies al pecho. Cae sentada en su propia panza, que rebota, y queda de pie."""
    h, c = 1.15, 1.72; REC = con(PATADA, cadg=(16, 0, 0), panza=(12, 0, 0), pecho=(14, 0, 0), pies=dict(D=pata(-.08, .22, .10, 0), I=pata(.08, .22, .10, 0)), boca=6); SE = con(SILLON, parp=(.1, .1), boca=8, manos=ABRE, cab=(-4, 0, 0)); ch = ks(t, (0, 0), (.80, 0), (h - .10, -80, 's'), (h + .05, -80), (c - .06, -8, 's'), (c, 0), (9, 0))
    p = sec(t, (0, GUARDIA), (.42, AGACHA), (.76, con(AGACHA, cad=(0, -.27, -.05), aplasta=.90)), (.84, VUELO, 'd'), (h - .14, REC), (h - .02, PATADA, 'a'), (h + .10, PATADA), (h + .30, REC), (c - .03, SE), (c + .06, con(SE, cad=(0, -.33, -.06), aplasta=.88, panzon=1.28)), (c + .22, con(VUELO, manos=FLEX, boca=8), 'd'), (2.16, con(AGACHA, manos=GARRA)), (2.60, GUARDIA)); pos = V(*ks(t, (.80, (0, 0, 0)), (h, (0, .30, .92), 'd'), (h + .06, (0, .30, .92)), (c, (0, 0, .34), 'l'), (c + .16, (0, 0, .34)), (2.10, (0, 0, 0), 'l'))); y = 4*.34*lim((t - h - .06)/(c - h - .06))*(1 - lim((t - h - .06)/(c - h - .06))) + 4*.20*lim((t - c - .14)/(2.08 - c - .14))*(1 - lim((t - c - .14)/(2.08 - c - .14)))
    p = con(viaja(p, t), girar=(float(ch), 0, 0)); p = con(p, raiz=tuple(np.asarray(p['raiz'], float) + pos + V(0, y, 0)), pies={l: [(w, _mas_y(q, y + pos[1])) for w, q in _lista(p['pies'][l])] for l in 'DI'}); w = pulso(t, .80, .90, c - .1, c + .05)
    return con(base(t, p), viento=(0, 0, -3.5*pulso(t, .82, .95, h, h + .1)), fx=une(marca(0, t, .20, h, 0, 1.85, .60), estalla(0, t, h, (0, .98, 1.66), .85), palabra('FxPum', t, h, h + .55, (-.05, 1.95, 1.70), .56, (0, -64, 0), .010), polvareda(0, t, c, 0, .10, .8), *[anillo(i, t, h + .05*i, (0, .98, 1.70), (.15, .75 - .2*i), .30, (0, 0, 0), .9) for i in range(2)]), roncha=mezcla({**RO0, 'en': R_HOMBRO, 'cara': 'grito'}, {**RO0, **colgado((0, .12, 1), (-.85, -.45, .1), .24, 1.25)}, w))
def _mas_y(q, y): return dict(q, p=tuple(np.asarray(q['p'], float) + V(0, y, 0))) if q['en'] in ('suelo',) else q
def _r_pat(t):
    h = 1.15; z = 1.85; f = lambda u: vuelo(u, h, .66, .95, z, 2.5, desde=RGO); D = 1.95; return [R.mezcla(g_(t, z), pose(SUSTO, lugar=(0, 0, z)), pulso(t, .82, .98, h, h + .02))] if t < h else [f(t) if t < h + D - .45 else se_para(t, h + D - .45, f(h + D - .45), g_(t, z + 2.75))]
RIVAL['Patadas'] = _r_pat

TORPEDO = con(None, cadg=(-4, 0, 0), panza=(0, 0, 0), pecho=(-4, 0, 0), cab=(-50, 0, 0), parp=(.05, .05), ceno=(22, 22), cejas=((-.006, 18), (-.006, 18)), boca=10, manos=ATRAS, pies=dict(D=pata(-.12, -.33, -.02, 62, 26), I=pata(.12, -.33, -.02, 62, 26)), gaster=(12, 0))
GOLPES['Resortera'] = (1.52,)
_TI = lambda z, y=.30: lugar('mundo', (0, y, z), (24, 0, 0))
@pelea
def resortera(t):
    """Roncha la estira de los tirantes hasta que no da más... y la suelta."""
    r, h, c = 1.30, 1.52, 2.36; v = math.sin(t*62)*pulso(t, .75, 1.15, r - .02, r); u = lim((t - .26)/(r - .30)); zt = -.42 - .80*suave(u)**.9 - .012*v; RE = con(GUARDIA, cad=(0, -.05 - .05*u, .05 + .13*u), cadg=(18 + 20*u, 0, 0), panza=(6, 0, 0), pecho=(4 + 4*u, 0, 0), cab=(-2, 0, 0), parp=(.02, .02), ceno=(20, 20), cejas=((-.005, 16), (-.005, 16)), boca=3 + 3*u, pies=dict(D=pie(.06, 0, .12, giro=10, talon=-8*u), I=pie(-.06, 0, -.10, talon=6, giro=-12)), manos={'1D': mano((.30, .60, .34 + .10*u), 'mundo', (0, -.2, 1), None, None, 1), '1I': mano((-.32, .84, .40 + .12*u), 'mundo', (0, .3, 1), None, None, 1), '2D': mano((.24, .52, .24 + .08*u), 'mundo', (0, .1, 1), None, None, 1), '2I': mano((-.24, .62, .30 + .08*u), 'mundo', (0, .2, 1), None, None, 1)}, gaster=(22, 0))
    p = sec(t, (0, GUARDIA), (.30, RE), (r, RE), (r + .06, TORPEDO, 'd'), (h + .02, TORPEDO), (h + .16, OVILLO), (c - .18, OVILLO), (c - .03, VUELO), (c + .06, AGACHA, 'a'), (c + .30, con(GUARDIA, manos=FLEX, cad=(0, -.02, 0), boca=10)), (c + .55, con(GUARDIA, manos=FLEX, cad=(0, -.02, 0), boca=10)), (3.12, GUARDIA)); gx = ks(t, (r, 0), (r + .07, 82, 's'), (h + .03, 82), (c - .02, -360, 's'), (9, -360)); gz = 0.0; q = lim((t - h - .02)/(c - h - .02)); pos = V(*ks(t, (r, (0, 0, 0)), (h, (0, .25, 2.28), 'l'), (h + .02, (0, .25, 2.28)), (c, (0, 0, 0), 'l'))); y = 4*.95*q*(1 - q)
    if t >= r: p = viaja(p, t)
    p = con(p, girar=(float(gx) % 360 if t > c else float(gx), 0, gz), raiz=tuple(np.asarray(p['raiz'], float) + pos + V(0, y, 0)), pies={l: [(w, _mas_y(k, y + pos[1])) for w, k in _lista({**PIES0, **p['pies']}[l])] for l in 'DI'})
    T0 = lugar('Pecho', tuple(TIR)); ti = cadena(t, T0, (.20, .30, _TI(-.42)), (.30, .32, _TI(zt))) if t < r else cadena(t, _TI(-1.22), (r, r + .07, T0)); ti = [(1.0, _TI(zt))] if .32 <= t < r else ti
    A = rlug(.0, -.72, 0); en = brinca(t, .02, .22, R_HOMBRO, A, .25) if t < .30 else (rlug(-.01, zt - .30, 0, .02, 1.45, -30) if t < r else None)
    if en is None:          # al soltarla se va de espaldas, rueda, se para y vuelve corriendo
        w = lim((t - r)/.45); z1 = -1.52 - .62*(1 - (1 - w)**2); en = rlug(-.01, z1, 0, .02*(1 - w) + .26*math.sin(math.pi*w), 1.45, -30 - 330*suave(w)) if t < r + .45 else (rlug(-.01, z1, 0) if t < 2.12 else (brinca(t, 2.12, 2.36, rlug(-.01, z1, 0), rlug(-.20, -1.35, 0), .14) if t < 2.36 else (brinca(t, 2.36, 2.60, rlug(-.20, -1.35, 0), rlug(-.30, -.62, 0), .14) if t < 2.60 else brinca(t, 2.62, 2.92, rlug(-.30, -.62, 0), R_HOMBRO, .30))))
    ag = pulso(t, .20, .27, r - .01, r + .02); BR_ = {l: ([(1 - ag, lugar('roncha', tuple(O.O_ + V(g*.055, .06, .055)))), (ag, lugar('Tirante', tuple(TIR + V(g*.030, 0, -.02))))]) for l, g in (('D', 1), ('I', -1))}
    return con(base(t, p), tirante=ti if .18 < t < r + .10 else None, viento=(0, 0, -5*pulso(t, r, r + .06, h, h + .1) - 1.5*pulso(t, .3, .6, r, r + .02)), fx=une(franja(t, .25, r, 0, .45, 3.0, 1.0), estalla(0, t, h, (0, .92, 2.92), .95), palabra('FxBoing', t, r, r + .55, (-.02, 1.62, -.10), .72, (0, -58, 0), .010), *[anillo(i, t, h + .06*i, (0, .95, 2.92), (.15, .85 - .2*i), .32, (0, 0, 0), .9) for i in range(2)], onda(0, t, c, 0, 0, .8, .35, alto=.6)),
        roncha=dict(en=en, brazos=BR_, cara='puchero' if .26 < t < r else 'grito', ojos='cierra' if .40 < t < r or r + .05 < t < r + .55 else 'feliz' if t > 2.0 else 'abre', patas=(-24*ag, -24*ag), cejas=(0, 12*ag), aplasta=1 + .05*v))
def _r_res(t):
    h = 1.52; z = 3.1; f = lambda u: vuelo(u, h + .03, .55, .42, z + .05, 1.25, desde=pose(RGO, cuerpo=(34, 0, 0), cabeza=(20, 0, 0), brazo_d=(-96, 0, 14), brazo_i=(-96, 0, -14), pierna_d=(-38, 0, 5), pierna_i=(-32, 0, -5), rod_d=6, rod_i=6, ojos=5, boca=5)); DO = f(h + .03)
    if t < h: return [R.mezcla(g_(t, z), pose(SUSTO, lugar=(0, 0, z)), sube(t, 1.30, 1.42))]
    return [claves(t, (h, pose(DO, lugar=(0, 0, z))), (h + .03, pose(DO, lugar=(0, 0, z + .05)))) if t < h + .03 else (f(t) if t < h + 1.0 else se_para(t, h + 1.0, f(h + 1.0), g_(t, z + 1.45), .55))]
RIVAL['Resortera'] = _r_res

PANZAZO = con(None, girar=(78, 0, 0), cadg=(-8, 0, 0), panza=(-6, 0, 0), pecho=(-10, 0, 0), cab=(-62, 0, 0), boca=18, ceno=(16, 16), parp=(0, 0), pies=dict(D=pata(.13, -.30, -.10, 52, 20), I=pata(-.13, -.30, -.10, 52, 20)), manos=ABRE, gaster=(-30, 0))
GOLPES['Plancha'] = (2.05,)
_PZ = 2.30
def _huye(t):
    """Por dónde corre el jugador mientras la marca lo sigue."""
    q = ks(t, (.45, (0, 2.55)), (.72, (-.62, 2.95)), (.98, (.42, 2.62)), (1.18, (0, _PZ))); return float(q[0]), float(q[1])
@pelea
def plancha(t):
    """Sube hasta que no se ve. La marca te persigue... se detiene... y cae."""
    h, s0, e = 2.05, .46, 3.10; b = 3.66; q = lim((t - e)/(b - e)); y = float(ks(t, (s0, 0), (s0 + .42, 7.5, 'd'), (h - .30, 7.5), (h, -.26, 'a'), (h + .08, -.20), (h + .16, -.28), (e, -.28), (b, 0, 'l'))) + 4*.72*q*(1 - q); z = float(ks(t, (s0 + .42, 0), (s0 + .5, _PZ), (e, _PZ), (b, 0, 'l'))); gx = ks(t, (s0, 0), (s0 + .3, 0), (h - .34, 60), (h, 78), (e, 78), (b - .03, 0 - 0, 's'), (9, 0)); gx = gx if t < e else 78 - 438*FORMA['s'](lim((t - e)/(b - e - .03)))
    FL = con(PANZAZO, cab=(-34, 0, 0), aprieta=1.0, boca=6); FE = con(PANZAZO, cab=(-46, -26, 0), feliz=1.0, boca=14, manos={**ABRE, '1I': mano((-.42, 1.02, .24), 'cuerpo', (-.35, .2, .8), None, None, .9, -.3)}); p = sec(t, (0, GUARDIA), (.30, AGACHA), (s0 - .03, con(AGACHA, cad=(0, -.27, -.05), aplasta=.90)), (s0 + .06, VUELO, 'd'), (h - .32, VUELO), (h - .22, con(PANZAZO, girar=(0, 0, 0)), 'd'), (h, con(PANZAZO, girar=(0, 0, 0))), (h + .05, con(FL, girar=(0, 0, 0)), 'a'), (h + .42, con(FL, girar=(0, 0, 0))), (h + .62, con(FE, girar=(0, 0, 0))), (e - .10, con(FE, girar=(0, 0, 0))), (e + .10, OVILLO), (b - .14, OVILLO), (b + .04, AGACHA, 'a'), (4.02, GUARDIA)); p = viaja(p, t); p = con(p, girar=(float(gx) if t < b else 0, 0, 0), raiz=tuple(np.asarray(p['raiz'], float) + V(0, y, z)), pies={l: [(w, _mas_y(k, y)) for w, k in _lista({**PIES0, **p['pies']}[l])] for l in 'DI'}); m = 1.18; mx, mz_ = _huye(max(.45, min(t, m) - .10)) if t < m else (0.0, _PZ); w = pulso(t, s0 - .02, s0 + .1, h - .02, h + .02); w2 = pulso(t, h, h + .30, e, e + .10)
    LO = lugar('pecho', (0, .77, -.18), ejes((0, .05, -1), (-.8, .5, .1)), 1.4); R0 = {**RO0, 'en': R_HOMBRO, 'cara': 'grito'}; R1 = {**RO0, **colgado((0, .8 if t > 1.2 else -1, .2), (-.8, 0, .5), .24, 1.2)}; R2 = {**RO0, 'en': [(1.0, dict(LO, p=(0, .77, -.18 - .9*campana(t, h + .20, .22))))], 'cara': 'grito', 'ojos': 'feliz', 'brazos': dict(D=(.045, .085, .010), I=(-.045, .085, .010))}
    return con(base(t, p), viento=(0, 4.5*pulso(t, h - .40, h - .25, h - .02, h + .02) - 4.0*pulso(t, s0, s0 + .05, s0 + .3, s0 + .4), 0), fx=une(marca(0, t, .60, h, mx, mz_, 1.30), grieta(0, t, h, e + .7, 0, _PZ, 1.05), polvareda(0, t, h, 0, _PZ, 1.7), onda(0, t, h, 0, _PZ, 1.5, .40), palabra('FxPaf', t, h, h + .30, (-.05, 1.55, _PZ), .85, (0, -62, 0), .012), icono('FxDebil', t, 3.45, 4.0, RIVAL['Plancha'](t)[0], 1.5, .60)), roncha=mezcla(mezcla(R0, R1, w), R2, w2) if t < e + .1 else mezcla(R2, R0, sube(t, e + .1, b)))
def _r_pla(t):
    h = 2.05; x, z = _huye(t); e = 3.10
    if t < h:
        v = V(*(np.array(_huye(t + .02)) - np.array(_huye(t - .02))), 0)/.04; vel = math.hypot(v[0], v[1]); mi = math.degrees(math.atan2(v[0], v[1])) if vel > .3 else 180; k = sube(t, .50, .60)*(1 - sube(t, 1.12, 1.24)); MI = pose(SUSTO, cabeza=(-34*sube(t, h - .5, h - .3), 0, 0)); return [pose(R.mezcla(R.mezcla(g_(t), pose(en_guardia(t), cabeza=(-26, 0, 0), ojos=1), sube(t, .42, .5)*(1 - k)), camina(t, 1.9, SUSTO), k) if t < 1.24 else R.mezcla(g_(t), MI, sube(t, 1.24, 1.45)), lugar=(x, 0, z), mira=180*(1 - k) + mi*k if mi >= 0 else 180*(1 - k) + (mi + 360)*k)]
    PL = pose(TIRADO, cuerpo=(0, 0, 0), cabeza=(0, 0, 0), brazo_d=(0, 0, 92), brazo_i=(0, 0, -92), pierna_d=(0, 0, 14), pierna_i=(0, 0, -14), rod_d=0, rod_i=0, codo_d=(0, 0, 0), codo_i=(0, 0, 0), cola=(80, 0, 0), ojos=5, boca=5, piso=False); k = float(ks(t, (h, .30), (e + .02, .30), (e + .14, 1.30, 'd'), (e + .28, 1.0))); T0 = pose(PL, lugar=(0, -.458 + .188*k, _PZ - .12), girar=(-90, 0, 0), s=(1 + .35*(1 - k), 1 + .10*(1 - k), k))
    return [T0 if t < e + .35 else se_para(t, e + .35, T0, pose(MAREADO, lugar=(0, 0, _PZ + .10)), .55)]
RIVAL['Plancha'] = _r_pla

GOLPES['Avion'] = (1.10, 2.42)
_ZA = 1.38
def _gira_av(t): return 720*float(ks(t, (1.36, 0), (2.40, 1, 's')))
@pelea
def avion(t):
    """Abre los cuatro brazos. No es un abrazo: te levanta, te da dos vueltas y te suelta."""
    c, s0 = GOLPES['Avion']; AB1 = con(GUARDIA, cad=(0, -.03, 0), cadg=(2, 0, 0), pecho=(-8, 0, 0), cab=(0, 0, 0), manos={'1D': mano((.46, .94, .16), 'cuerpo', (.45, .6, .65), (-.6, 0, .8), (.6, -.5, -.6), 0), '1I': mano((-.46, .94, .16), 'cuerpo', (-.45, .6, .65), (.6, 0, .8), (-.6, -.5, -.6), 0), '2D': mano((.38, .66, .16), 'cuerpo', (.45, .2, .85), (-.6, 0, .8), (.6, -.5, -.6), 0), '2I': mano((-.38, .66, .16), 'cuerpo', (-.45, .2, .85), (.6, 0, .8), (-.6, -.5, -.6), 0)}, feliz=0.0, boca=14, cejas=((.004, 8), (.004, 8)), pies=dict(D=pie(.06, 0, .10, giro=14), I=pie(-.06, 0, -.02, giro=-14))); AG1 = con(AB1, cad=(0, -.16, .04), cadg=(20, 0, 0), pecho=(10, 0, 0), cab=(-10, 0, 0), manos={'1D': mano((.24, .70, .52), 'cuerpo', (-.5, .1, .85), (-.85, 0, -.4), (1, -.2, .1), .3), '1I': mano((-.24, .70, .52), 'cuerpo', (.5, .1, .85), (.85, 0, -.4), (-1, -.2, .1), .3), '2D': mano((.20, .52, .46), 'cuerpo', (-.5, .1, .85), (-.85, 0, -.4), (1, -.2, .1), .3), '2I': mano((-.20, .52, .46), 'cuerpo', (.5, .1, .85), (.85, 0, -.4), (-1, -.2, .1), .3)})
    su = lambda s, y=1.44: mano((s*.27, y, .0), 'cuerpo', (-s*.25, 1, 0), (0, 1, 0), (s*1, .1, -.2), -.1); LV1 = con(GUARDIA, cad=(0, -.05, 0), cadg=(0, 0, 0), panza=(0, 0, 0), pecho=(-4, 0, 0), cab=(0, 0, 0), cresta=.32, estira=2.0, manos={'1D': su(1), '1I': su(-1), '2D': mano((.32, 1.02, .12), 'cuerpo', (.1, 1, .1), None, (1, -.2, 0), -.1), '2I': mano((-.32, 1.02, .12), 'cuerpo', (-.1, 1, .1), None, (-1, -.2, 0), -.1)}, boca=16, parp=(.0, .0), pies=dict(D=pie(-.05, 0, .02, giro=10), I=pie(.05, 0, -.02, giro=-10)), antenas=((-34, 30), (-34, 30))); TI1 = con(LV1, cadg=(24, 0, 0), pecho=(14, 0, 0), cab=(-10, 0, 0), manos={'1D': mano((.22, .98, .62), 'cuerpo', (0, .3, 1), None, (1, 0, -.1), 0), '1I': mano((-.22, .98, .62), 'cuerpo', (0, .3, 1), None, (-1, 0, -.1), 0), '2D': mano((.20, .72, .46), 'cuerpo', (0, .3, 1), None, (1, 0, -.1), 0), '2I': mano((-.20, .72, .46), 'cuerpo', (0, .3, 1), None, (-1, 0, -.1), 0)}, cresta=1.1)
    w_ = TAU*(t - s0 - .35)/.7; MA = con(REPOSO, cad=(.05*math.sin(w_), -.05, 0), cab=(6*math.cos(w_), 0, 14*math.sin(w_)), pecho=(4, 0, 8*math.sin(w_)), mareo=1.0, boca=12, lengua=.7, parp=(-.1, -.1), manos={i: mano(tuple(np.asarray(ABRE[i]['p'], float) + V(0, .06*math.sin(w_)*LAD[i[1]], 0)), 'cuerpo', ABRE[i]['d'], (0, 0, 1), ABRE[i]['codo'], 0) for i in BR}, estira=1.42)
    p = sec(t, (0, GUARDIA), (.34, AB1, 'r'), (.84, AB1), (c, AG1, 'a'), (c + .06, AG1), (c + .30, LV1), (s0 - .10, LV1), (s0, TI1, 'a'), (s0 + .14, TI1), (s0 + .42, MA), (s0 + 1.0, MA), (3.92, GUARDIA)); p = viaja(p, t, (.84, c, (0, 0, .58), .10), (c + .08, c + .34, (0, 0, .50), .0), (3.40, 3.72, (0, 0, 0), .16)); y = _gira_av(t); gi = pulso(t, 1.40, 1.60, 2.20, 2.42); p = con(p, girar=(0, y % 360, 0), eje=(0, .6, 0))
    if gi > 0: k = math.sin(math.radians(y*3)); p = con(p, pies=mezcla(p['pies'], dict(D=pie(-.10, 0, .0, talon=30, en='suelo'), I=pie(.06, .06 + .05*k, .06, talon=36, en='suelo')), gi))
    P = RIVAL['Avion'](t)[0]; Re = lugar('cabeza', HC + V(-.02, .215, -.02), (0, -14, 0), 1.14); en = R_HOMBRO
    return con(base(t, p), fx=une(marca(0, t, .15, c, 0, _ZA, .90), estalla(0, t, c, (0, .72, 1.12), .45), *[tajo(j % 5, t, 1.46 + .22*j, (0, 1.52, .50), 1.15, .30, (0, _gira_av(1.46 + .22*j) + 150*(j % 2), 0), 120) for j in range(4)], polvareda(0, t, 3.02, 0, 3.75, .9), icono('FxMareo', t, 9, 9.5, P), {'FxMareo': dict(p=(0, 1.40, .50), g=(6, 420*t, 0), s=.95*pulso(t, s0 + .30, s0 + .45, s0 + .95, s0 + 1.10))} if s0 + .30 < t < s0 + 1.10 else {}), roncha=dict(en=en, cara='grito' if t < s0 + .6 else 'muda', brazos=dict(I=(-.045, .055, .050), D=(.050, .050, .050)), mira=(20*math.sin(t*9)*gi, 10*gi), ojos='cierra' if gi > .5 else 'abre'))
def _r_avi(t):
    c, s0 = GOLPES['Avion']; P0 = R.mezcla(g_(t, _ZA), pose(SUSTO, lugar=(0, 0, _ZA), brazo_d=(-30, 0, 50), brazo_i=(-30, 0, -50)), pulso(t, .45, .62, c, c + .1))
    if t < c: return [P0]
    AI = pose(RVU, cuerpo=(-6, 0, 0), cabeza=(-10, 0, 0), brazo_d=(-150 + 26*math.sin(t*19), 0, 30), brazo_i=(-150 - 26*math.sin(t*19), 0, -30), pierna_d=(-10 + 24*math.sin(t*17), 0, 8), pierna_i=(-10 - 24*math.sin(t*17), 0, -8), rod_d=20, rod_i=20, ojos=5, boca=5, piso=False); u = sube(t, c, c + .30); y = _gira_av(t)
    if t < s0:
        mi = 180 - 90*u + y; an = -90*u; q = V(0, .458*(1 - u) + 1.60*u + .10*math.sin(math.pi*u), _ZA*(1 - u) + .52*u); D = ry(math.radians(mi)) @ rx(math.radians(an)) @ V(0, 1, 0); q = q - D*.30*u; return [pose(R.mezcla(P0, AI, u), lugar=tuple(q - V(0, .458, 0)), girar=(an, 0, 0), mira=mi, piso=False)]
    D0 = ry(math.radians(90)) @ rx(math.radians(-90)) @ V(0, 1, 0); p0 = V(0, 1.60, .52) - D0*.30 - V(0, .458, 0); f = lambda v: cae_de(v, s0, .60, tuple(p0), 3.55, 0, -90, -88, mira0=90); return [f(t) if t < s0 + 1.02 else se_para(t, s0 + 1.02, f(s0 + 1.02), g_(t, 3.78), .55)]
RIVAL['Avion'] = _r_avi

GOLPES['Cuenta_de_tres'] = (1.12, 1.58, 2.10)
_ZC = 2.10
@pelea
def cuenta_de_tres(t):
    """Uno, dos y tres: rebota en tu cabeza. La última, sentada."""
    H_ = GOLPES['Cuenta_de_tres']; h1, h2, h3 = H_; s0, fin = .64, 2.72; YC = 1.42; A = con(AGACHA, cad=(0, -.20, 0), pecho=(4, 0, 0), manos=ABRE, boca=8, cab=(14, 0, 0), mira=(0, -16)); SE = con(SILLON, cad=(0, -.30, -.04), manos=FLEX, panzon=1.22, cab=(4, 0, 0), aprieta=1.0, boca=16, pies=dict(D=pata(.06, .22, .40, -20), I=pata(-.04, .22, .34, -20))); V1 = con(VUELO, manos=FLEX, cab=(16, 0, 0), mira=(0, -18)); V3 = con(OVILLO, cab=(10, 0, 0), parp=(0, 0))
    p = sec(t, (0, GUARDIA), (.34, AGACHA), (s0 - .03, con(AGACHA, cad=(0, -.27, -.05), aplasta=.90)), (s0 + .07, VUELO, 'd'), (h1 - .10, VUELO), (h1 + .03, A, 'a'), (h1 + .12, V1, 'd'), (h2 - .10, V1), (h2 + .03, A, 'a'), (h2 + .12, V1, 'd'), (h3 - .24, V1), (h3 - .08, con(SE, aprieta=0, boca=10)), (h3 + .02, SE), (h3 + .10, SE), (h3 + .24, V3), (fin - .16, V3), (fin + .04, AGACHA, 'a'), (fin + .24, con(GUARDIA, manos=FLEX, cad=(0, -.02, 0), boca=10)), (fin + .62, con(GUARDIA, manos=FLEX, cad=(0, -.02, 0), boca=10)), (3.72, GUARDIA))
    ar = lambda a, b, y0, y1, al: (lambda u: y0*(1 - u) + y1*u + 4*al*u*(1 - u))(lim((t - a)/(b - a))); y = ar(s0, h1, 0, YC, .75) if t < h1 else ar(h1, h2, YC, YC, .62) if t < h2 else ar(h2, h3, YC, YC, .92) if t < h3 else (YC if t < h3 + .08 else ar(h3 + .08, fin, YC, 0, .62)); z = _ZC*lim((t - s0)/(h1 - s0)) if t < h3 + .08 else _ZC*(1 - lim((t - h3 - .08)/(fin - h3 - .08))); gx = -360*FORMA['s'](lim((t - h3 - .12)/(fin - h3 - .18))) if t < fin else 0
    p = viaja(p, t); p = con(p, girar=(gx, 0, 0), raiz=tuple(np.asarray(p['raiz'], float) + V(0, y, z)), pies={l: [(w, _mas_y(k, y)) for w, k in _lista({**PIES0, **p['pies']}[l])] for l in 'DI'}); w = pulso(t, s0, s0 + .1, fin - .06, fin + .08); n = 0 if t < h1 else 1 if t < h2 else 2 if t < h3 else 3; P = RIVAL['Cuenta_de_tres'](t)[0]
    R1 = {**RO0, 'en': lugar('cabeza', HC + V(-.02, .215, -.03), (0, -14, 0), 1.2), 'cara': 'grito', 'ojos': 'feliz' if n == 3 else 'abre', 'brazos': dict(I=(-.030, .10 if n else .04, .020), D=(.030, .10 if n > 1 else -.02, .020))}
    return con(base(t, p), fx=une(marca(0, t, .20, h1, 0, _ZC, .55), *[palabra(f'FxN{i + 1}', t, h - .02, h + (.42 if i < 2 else .75), (-.44, 1.95 + .22*i, _ZC - .10), .85 + .25*i, (0, -64, 0), .006) for i, h in enumerate(H_)], *[estalla(i, t, h, (0, 1.72, _ZC - .06), .48 + .16*i) for i, h in enumerate(H_)], *[onda(i, t, h, 0, _ZC, .55 + .20*i, .34, 'FxOnda' if i < 2 else 'FxOla', alto=.5) for i, h in enumerate(H_)], icono('FxMareo', t, h3 + .40, 3.70, P, 1.15, .56, gira=300)), roncha=mezcla({**RO0, 'en': R_HOMBRO, 'cara': 'grito'}, R1, w))
def _r_cue(t):
    H_ = GOLPES['Cuenta_de_tres']; P = R.mezcla(g_(t, _ZC), pose(SUSTO, lugar=(0, 0, _ZC), cabeza=(-24, 0, 0)), pulso(t, .72, .92, H_[0], H_[0] + .1)); k = 1.0
    for i, h in enumerate(H_):
        if t >= h: k = float(ks(t, (h, .74 - .08*i), (h + .10, .70 - .10*i), (h + .22, 1.12, 'd'), (h + .32, 1.0))); P = R.mezcla(pose(SUSTO, brazo_d=(-20, 0, 60), brazo_i=(-20, 0, -60), cabeza=(6, 0, 0), ojos=5), pose(SUSTO, cabeza=(-20, 0, 0)), sube(t, h + .15, h + .3))
    if t > H_[2] + .3: P = R.mezcla(pose(mareado(t)), g_(t, _ZC), sube(t, 3.45, 3.70))
    a = 1 + (1 - k)*.55; return [pose(P, lugar=(0, 0, _ZC), s=(a, k, a))]
RIVAL['Cuenta_de_tres'] = _r_cue

GOLPES['Capazo'] = (1.26, 1.62)
def _gira_ca(t): return float(ks(t, (.28, 0), (.92, -74, 's'), (1.04, -78), (1.16, 0, 'a'), (1.86, 1080, 'l'), (2.12, 1440, 'd')))
@pelea
def capazo(t):
    """Se enrosca, y suelta tres vueltas con la capa abierta. Roncha, agarrado de una punta, pega con las botas."""
    gy = _gira_ca(t); k = pulso(t, 1.06, 1.20, 1.86, 2.10); W1 = con(GUARDIA, cad=(0, -.14, 0), cadg=(8, 0, 0), panza=(0, -10, 0), pecho=(4, -14, 0), cab=(0, 40, 0), pies=dict(D=pie(-.10, 0, .02, giro=0, talon=10), I=pie(.0, 0, -.12, talon=34)), manos={**GARRA, '1I': mano((-.20, .86, .30), 'cuerpo', (.6, .4, .5), None, (-1, -.3, .2), .6), '1D': mano((.30, .78, -.20), 'cuerpo', (.2, -.3, -.8), None, (1, 0, -.5), .8)}); T1 = con(GUARDIA, cad=(0, .02, 0), cadg=(-2, 0, 0), panza=(0, 0, 0), pecho=(-4, 0, 0), cab=(-2, 0, 0), manos=ABRE, pies=dict(D=pie(-.206, 0, -.03, talon=42), I=pata(-.10, .06, -.22, 50)), boca=14, parp=(.05, .05), aplasta=1.03, gaster=(-24, 0)); D1 = con(GUARDIA, cad=(.04*math.sin(t*9), -.08, 0), cab=(6, 0, 10*math.sin(t*9)), pecho=(6, 0, 6*math.sin(t*9)))
    p = sec(t, (0, GUARDIA), (.50, W1), (1.02, W1), (1.16, T1, 'a'), (1.94, T1), (2.14, D1), (2.36, D1), (2.72, GUARDIA)); p = con(viaja(p, t), girar=(0, gy % 360 if t < 2.12 else 0, 5*k), eje=(0, 0, 0)); fx = une(marca(0, t, .14, 1.20, 0, 0, 1.6), *[tajo(j, t, 1.12 + .24*j, (0, .82, 0), 1.45, .34, (0, _gira_ca(1.12 + .24*j) - 60, 0), 300) for j in range(3)], estalla(0, t, GOLPES['Capazo'][0], (.04, .95, 1.22), .45), estalla(1, t, GOLPES['Capazo'][1], (-.04, 1.0, 1.30), .62))
    q = pulso(t, 1.10, 1.22, 1.95, 2.10); CO = lugar('capa_punta', (0, -.22, 0), (0, 0, 0), 1.35); R1 = {**RO0, 'en': CO, 'cara': 'grito', 'ojos': 'feliz' if t > 1.3 else 'abre', 'brazos': dict(D=lugar('capa_punta', (.02, 0, 0)), I=lugar('capa_punta', (-.02, 0, 0))), 'patas': (-40, -40)}
    return con(base(t, p), capa=dict(libre=True) if .3 < t < 2.2 else {}, viento=(0, 0, 0), fx=fx, roncha=mezcla({**RO0, 'en': R_HOMBRO, 'cara': 'grito' if t < 1.2 else 'muda', 'mira': (18*math.sin(t*9)*(t > 2.1), 0)}, R1, q))
def _r_cap(t):
    a, b = GOLPES['Capazo']; z = 1.50; P = R.mezcla(g_(t, z), pose(SUSTO, lugar=(0, 0, z)), pulso(t, .95, 1.08, a, a + .05)); P = pose(R.mezcla(P, pose(RGO, cuerpo=(-14, 34, 0)), pulso(t, a, a + .05, a + .12, a + .30)), lugar=(0, 0, z + .06*sube(t, a, a + .1)))
    if t < b: return [P]
    k = pulso(t, b, b + .05, b + .45, b + .95); q = 1 - (1 - lim((t - b)/.55))**2.2; return [pose(R.mezcla(en_guardia(t), pose(RGO, cuerpo=(18, -20, 0), cabeza=(-10, 0, 0), brazo_d=(-70, 0, 30), brazo_i=(-70, 0, -30), pierna_d=(-34, 0, 5), pierna_i=(-20, 0, -5), rod_d=10, rod_i=8), k), lugar=(0, 0, 1.56 + 1.50*q))]
RIVAL['Capazo'] = _r_cap

GOLPES['Cinturonazo'] = (1.16,)
@pelea
def cinturonazo(t):
    """Se saca el cinturón de campeona, lo revolea y te timbra la frente."""
    h = 1.16; an = 360*2.0*lim((t - .46)/.58)**1.25 - 90; r = .30; o = V(-.16, 1.40, .02); g_m = o + V(r*.55*math.sin(math.radians(an)), 0, r*.55*math.cos(math.radians(an))); gi = pulso(t, .40, .54, .98, 1.08)
    T1 = con(GUARDIA, cab=(18, 0, 0), mira=(0, -14), manos={**GARRA, '1I': mano((-.10, .60, .20), 'cadera', (.6, 0, .5), None, (-1, -.1, 0), .9)}); G1 = con(GUARDIA, cad=(0, -.02, 0), cadg=(2, 0, 0), pecho=(-6, -10, 0), cab=(-4, 0, 0), manos={**GARRA, '1I': mano(tuple(g_m), 'cuerpo', (0, 1, .1), None, (-1, .1, -.1), 1.0)}, boca=6); W1 = con(G1, cadg=(-4, -10, 0), pecho=(-14, -26, 0), manos={**G1['manos'], '1I': mano((-.36, 1.24, -.20), 'cuerpo', (-.2, .9, -.4), None, (-1, .2, -.4), 1.0)}); H1 = con(GUARDIA, cad=(0, -.04, .06), cadg=(18, 14, 0), panza=(6, 10, 0), pecho=(12, 26, 0), cab=(-4, -6, 0), manos={**GARRA, '1I': mano((-.02, 1.12, .52), 'cuerpo', (.1, .2, 1), None, (-1, .1, 0), 1.0)}, boca=16); F1 = con(H1, cadg=(24, 18, 0), pecho=(18, 34, 0), manos={**GARRA, '1I': mano((.10, .74, .52), 'cuerpo', (.2, -.6, .8), None, (-1, .1, 0), 1.0)}); PO = con(REPOSO, cad=(0, -.02, .05), cadg=(-12, 0, 0), pecho=(-4, 0, 0), cab=(6, 0, 0), manos={**GARRA, '1I': mano((-.13, .605, .11), 'cadera', (.5, 0, .6), None, (-1, -.1, -.2), .8), '1D': mano((.13, .605, .11), 'cadera', (-.5, 0, .6), None, (1, -.1, -.2), .8)})
    p = sec(t, (0, GUARDIA), (.24, T1), (.34, T1), (.52, G1), (.98, G1), (1.04, W1), (h, H1, 'a'), (h + .12, F1, 'd'), (1.46, F1), (1.76, PO), (1.96, PO), (2.45, GUARDIA)); p = viaja(p, t, (.98, h, (0, 0, .46), .16), (1.44, 1.70, (0, 0, 0), .12)); fz = .46*lim((t - .98)/(h - .98))
    def cin(e_t=t):          # el lugar del cinturón, enganchado a la mano que lo lleva
        S_ = 1.75; d = {'giro': V(math.sin(math.radians(an)), .04, math.cos(math.radians(an)))}['giro']; up = Y
        if t > .98: q = lim((t - .98)/(h - .98)); a = math.radians(-150 + 210*q**1.5) if t < h else math.radians(60 + 60*lim((t - h)/.12)); d = V(.05, math.cos(a), math.sin(a)) if t < h + .3 else V(.05, math.cos(math.radians(120)), math.sin(math.radians(120))); up = uni(np.cross(X, d))
        z_ = uni(d); y_ = uni(up - z_*np.dot(up, z_)); M_ = np.column_stack([np.cross(y_, z_), y_, z_]); return lugar('mano_cin', tuple(z_*.155*S_/1.0), M_, S_)
    P0 = lugar('cadera', (0, .603, 0)); C1 = cin(); ci = cadena(t, P0, (.30, .44, C1), (1.52, 1.74, P0)) if .28 < t < 1.76 else None
    fx = une(cuna(t, .14, h, 0, .30, 1.95), arma(3, t, 'Cinturonazo'), estalla(0, t, h, (0, 1.42, 1.46), .75), palabra('FxPaf', t, h, h + .26, (-.05, 1.96, 1.40), .58, (0, -64, 0), .008), pegado('FxHuella', t, h + .02, 9, RIVAL['Cinturonazo'](t)[0], (0, .470, .262), 1.25)); return con(base(t, p), cinturon=ci, fx=fx, roncha=dict(en=R_HOMBRO, cara='grito' if .4 < t < 1.7 else 'risa', brazos=dict(I=(-.040, .075, .02), D=(.045, .075, .02)) if .4 < t < 1.7 else dict(I=(-.045, .010, .060), D=(.050, .010, .060)), aplasta=1 - .12*pulso(t, .52, .60, .95, 1.0), mira=(24*math.sin(math.radians(an))*gi, 16*gi), ojos='cierra' if h - .06 < t < h + .1 else 'abre'))
def _r_cin(t):
    h = 1.16; z = 1.74; P = recibe(t, h, R.mezcla(en_guardia(t), pose(SUSTO, cabeza=(-14, 0, 0)), pulso(t, .70, .85, h, h + .02)), z, .32, 1.0, .5)
    if t < h + .55: return [P]
    TO = pose(MAREADO, brazo_d=(-150, 0, 10), codo_d=(-86, 0, 0), cabeza=(8, 10*math.sin(t*5), 0), cuerpo=(4, 0, 0), ojos=3, boca=4); return [pose(R.mezcla(P, TO, pulso(t, h + .55, h + .75, 2.20, 2.45)), lugar=(0, 0, z + .32))]
RIVAL['Cinturonazo'] = _r_cin

# ============================================================================== PICAZÓN
GOLPES['Pica_pica'] = (1.48,)
_ZP = 2.40
@pelea
def pica_pica(t):
    """Junta polvos en la palma, toma aire y te los sopla. Te rascas en vez de pegar."""
    s0, h = 1.16, 1.48; q = math.sin(TAU*4.0*t); FR = con(GUARDIA, cad=(0, -.05, 0), cadg=(6, 0, 0), pecho=(4, 0, 0), cab=(12, -4, 0), mira=(-4, -14), parp=(.30, .20), cejas=((-.002, 10), (.012, -6)), manos={**CINT_2, '1I': mano((-.070 + .030*q, .860, .330), 'cuerpo', (.85, .1, .3), (0, -1, .1), (-1, -.4, .1), .05), '1D': mano((.080 - .030*q, .805, .325), 'cuerpo', (-.85, .05, .3), (0, 1, -.1), (1, -.4, .1), .05)}); IN = con(FR, cad=(0, .01, -.04), cadg=(-6, 0, 0), pecho=(-16, 0, 0), cab=(-14, 0, 0), parp=(.05, .05), boca=2, ceno=(4, 4), cejas=((.010, 0), (.010, 0)), cresta=1.12, manos={**CINT_2, '1I': mano((-.330, .74, .12), 'cuerpo', (-.3, -.4, .8), None, (-1, 0, -.4), .1), '1D': mano((.045, .930, .360), 'cuerpo', (-.30, .10, .95), (0, 1, -.1), (1, -.6, .1), -.1)}); SO = con(FR, cad=(0, -.09, .08), cadg=(18, 0, 0), pecho=(16, 0, 0), cab=(2, 0, 0), cabp=(0, 0, .03), parp=(.35, .35), boca=9, ceno=(12, 12), cejas=((-.004, 12), (-.004, 12)), manos={**CINT_2, '1I': mano((-.340, .80, -.10), 'cuerpo', (-.3, -.2, -.8), None, (-1, 0, -.4), .1), '1D': mano((.045, .960, .440), 'cuerpo', (-.10, .05, 1), (0, 1, -.1), (1, -.6, .1), -.1)}); LI = con(REPOSO, cab=(-4, -14, 6), feliz=1.0, boca=10, manos={**CINT_2, '1I': mano((-.115, .79, .29), 'cuerpo', (.6, .5, .3), (.8, 0, -.4), (-1, -.4, 0), .1), '1D': mano((.115, .79, .29), 'cuerpo', (-.6, .5, .3), (-.8, 0, -.4), (1, -.4, 0), .1)})
    p = sec(t, (0, GUARDIA), (.26, FR), (.74, FR), (1.00, IN), (s0 - .06, IN), (s0 + .05, SO, 'a'), (1.66, SO), (1.92, LI), (2.62, LI), (3.45, GUARDIA)); P = RIVAL['Pica_pica'](t)[0]; fx = une(cuna(t, .14, s0 + .08, 0, .35, 3.0), *[anillo(3 + i, t, s0 + .05 + .08*i, (0, .98, .62), (.05, .75), .48, (0, 0, 0), .7, (0, .06, 1.9)) for i in range(3)])
    for i in range(3):          # vienen en el polvo y se quedan a vivir un rato
        n0 = s0 + .06*i; pi = h + .05*i
        if n0 < t < pi: u = (t - n0)/(pi - n0); fx[f'FxPulguita{i}'] = dict(p=salto_((.02*i, 1.0, .55), tuple(cabeza_de(P, (-.10 + .10*i, .46, .05))), u, .25), g=(360*u, 0, 0), s=1.2)
        elif pi <= t < 3.34: u = ((t - pi)*2.6 + .33*i) % 1; k = int((t - pi)*2.6 + .33*i); A_ = [(-.14, .50, .02), (.12, .50, .06), (0, .52, -.12), (.02, .50, .15)]; a, b = A_[(k + i) % 4], A_[(k + i + 1) % 4]; e = 1 - sube(t, 3.18, 3.32); fx[f'FxPulguita{i}'] = dict(p=salto_(cabeza_de(P, a), cabeza_de(P, b), u, .22), g=(0, 200 + 120*i, 0), s=max(.002, 1.35*e))
    return con(base(t, p), fx=fx, viento=(0, 0, 0), roncha=dict(en=R_HOMBRO, cara='muda' if t < 1.1 else ('grito' if t < 1.7 else 'risa'), ojos='feliz' if t > 1.8 else ('cierra' if 1.05 < t < 1.16 else 'abre'), mira=(18, -4*(t < 1)), aplasta=1 + .10*pulso(t, .85, 1.05, s0, s0 + .06), brazos=dict(I=(-.045, .010, .055), D=(.045, .010, .060))))
CINT_2 = {'2D': mano((.205, .600, .090), 'cadera', (-.55, -.35, .75), (-.85, -.3, -.5), (1, .1, -.35), .72), '2I': mano((-.205, .600, .090), 'cadera', (.55, -.35, .75), (.85, -.3, -.5), (-1, .1, -.35), .72)}          # las de abajo en la cintura
def _rasca(t, f=7.0):
    a = math.sin(TAU*f*t); b = math.sin(TAU*f*t + 1.4); s = math.sin(t*4.2); return pose(MAREADO, cuerpo=(10 + 4*s, 12*s, 8*s), cabeza=(12, 10*math.sin(t*6), 18*s), brazo_d=(-150 + 10*a, 0, 14), codo_d=(-92 + 22*a, 0, 0), brazo_i=(-22 + 8*b, 0, 16), codo_i=(-104 + 26*b, 0, 0), pierna_d=(-14*max(0, s), 0, 6), rod_d=26*max(0, s), pierna_i=(6, 0, -6), rod_i=12, ojos=3, boca=4)
def _r_pic(t):
    h = 1.48; P = R.mezcla(g_(t, _ZP), pose(RGO, cuerpo=(-14, 0, 0), brazo_d=(-110, 0, -10), codo_d=(-80, 0, 0), brazo_i=(-110, 0, 10), codo_i=(-80, 0, 0)), pulso(t, h - .10, h, h + .16, h + .34)); return [pose(R.mezcla(P, _rasca(t), pulso(t, h + .20, h + .42, 3.05, 3.30)), lugar=(0, 0, _ZP + .12*sube(t, h, h + .2)))]
RIVAL['Pica_pica'] = _r_pic

GOLPES['Ronchas'] = (1.84, 2.02, 2.20, 2.38, 2.64)
_RO = ((-.62, 1.45, .46), (.58, 2.00, .46), (-.50, 2.60, .46), (.62, 3.15, .46), (0, 2.66, .62))
@pelea
def ronchas(t):
    """Se rasca los brazos, le pega cuatro palmadas al piso, y al piso le salen ronchas."""
    to = (.70, .82, .94, 1.06); q = math.sin(TAU*7*t); RA = con(GUARDIA, cad=(0, -.06, 0), cab=(10, 0, 8*q), parp=(.1, .1), aprieta=1.0, boca=8, manos={'1D': mano((-.200, .800 + .05*q, .150), 'pecho', (-.6, -.5, .3), (-.4, 0, -1), (1, -.5, .4), .5), '1I': mano((.200, .760 - .05*q, .165), 'pecho', (.6, -.5, .3), (.4, 0, -1), (-1, -.5, .4), .5), '2D': mano((-.130, .640 + .04*q, .165), 'pecho', (-.8, -.3, .2), (0, 0, -1), (1, -.4, .3), .5), '2I': mano((.130, .610 - .04*q, .170), 'pecho', (.8, -.3, .2), (0, 0, -1), (-1, -.4, .3), .5)}); LE = con(GUARDIA, cad=(0, -.02, -.02), cadg=(-6, 0, 0), pecho=(-14, 0, 0), cab=(0, 0, 0), manos={'1D': mano((.26, 1.18, .12), 'cuerpo', (.1, 1, .2), (0, 0, 1), (1, .1, -.2), 0), '1I': mano((-.26, 1.18, .12), 'cuerpo', (-.1, 1, .2), (0, 0, 1), (-1, .1, -.2), 0), '2D': mano((.32, .90, .14), 'cuerpo', (.2, 1, .3), (0, 0, 1), (1, -.1, -.2), 0), '2I': mano((-.32, .90, .14), 'cuerpo', (-.2, 1, .3), (0, 0, 1), (-1, -.1, -.2), 0)}, boca=14)
    g = [campana(t, a, .08) for a in to]; up = [pulso(t, a - .16, a - .06, a - .05, a) for a in to]; mm = lambda s, x, z, i: mano((s*x, .055 + .30*up[i], z), 'mundo', (s*.2, -.15, 1), (0, -1, 0), (s*1, .5, .1), 0); PA_ = con(GUARDIA, cad=(0, -.27, .02), cadg=(44, 0, 0), panza=(8, 0, 0), pecho=(12, 0, 0), cab=(-6, 0, 0), ceno=(20, 20), boca=6 + 8*max(g), pies=dict(D=pie(.10, 0, .02, giro=20), I=pie(-.10, 0, -.02, giro=-20)), manos={'1D': mm(1, .26, .50, 0), '1I': mm(-1, .26, .50, 1), '2D': mm(1, .20, .34, 2), '2I': mm(-1, .20, .34, 3)}, gaster=(-20, 0)); MI = con(GUARDIA, cad=(0, -.10, 0), cab=(-2, 0, 0), boca=10, feliz=1.0)
    p = sec(t, (0, GUARDIA), (.20, RA), (.40, RA), (.56, LE), (to[0] - .02, PA_, 'a'), (1.28, PA_), (1.62, MI), (2.80, MI), (3.55, GUARDIA)); fx = {}
    for i, a in enumerate(to): fx.update(onda(i, t, a, (1, -1, 1, -1)[i]*(.26, .26, .20, .20)[i], (.52, .52, .36, .36)[i], .42, .30, alto=.4))
    for i, ((x, z, r), h) in enumerate(zip(_RO, GOLPES['Ronchas'])): n0 = .74 + .11*i; fx.update(marca(i, t, n0, h, x, z, r)); fx.update(bulto(i, t, n0 + .04, h, x, z, r*.62)); fx.update(corona(i % 4, t, h, x, z, r*1.05, .75 + .35*(i == 4), .42)); fx.update(estalla(5 + i, t, h, (x, r*.55, z), .30 + .30*(i == 4), .18))
    fx.update(palabra('FxPlop', t, GOLPES['Ronchas'][4], 3.2, (-.05, 1.75, 2.66), .66, (0, -62, 0), .008)); return con(base(t, p), fx=fx, roncha=dict(en=R_HOMBRO, cara='grito' if t > .5 else 'risa', ojos='feliz' if t > 1.8 else 'abre', brazos=dict(I=(-.045, .010 + .07*max(up), .055), D=(.050, .010 + .07*max(up), .055)), mira=(8, -6)))
def _r_ron(t):
    H_ = GOLPES['Ronchas']; h = H_[4]; K_ = ks(t, (1.62, (0, 2.55)), (1.86, (.30, 1.75)), (2.02, (-.05, 1.72)), (2.24, (.42, 2.55)), (2.42, (-.10, 3.05)), (h, (0, 2.68))); x, z = float(K_[0]), float(K_[1]); sa = sum(pulso(t, q - .02, q + .08, q + .10, q + .22) for q in H_[:4]); MIR = pose(en_guardia(t), cabeza=(18, 24*math.sin(t*6), 0), ojos=1); P = claves(t, (0, en_guardia(t)), (.95, en_guardia(t)), (1.15, MIR), (1.62, MIR), (1.72, camina(t, 2.0, SUSTO)), (h - .02, camina(t, 2.0, SUSTO)))
    if t < h: return [pose(R.mezcla(P, SUSTO, min(1, sa)), lugar=(x, .22*min(1, sa), z))]
    u = t - h; y = 4*.78*lim(u/.52)*(1 - lim(u/.52)); AG = pose(MAREADO, cuerpo=(-10, 0, 0), brazo_d=(26, 0, 22), codo_d=(-54, 0, 0), brazo_i=(26, 0, -22), codo_i=(-54, 0, 0), ojos=5, boca=5); SO_ = pose(AG, cuerpo=(14, 14*math.sin(t*11), 0), cabeza=(-6, 0, 8*math.sin(t*9)), brazo_d=(34 + 8*math.sin(t*18), 0, 8), codo_d=(-40, 0, 0), brazo_i=(34 - 8*math.sin(t*18), 0, -8), codo_i=(-40, 0, 0), ojos=3, boca=4); return [pose(claves(t, (h, SUSTO), (h + .10, AG), (h + .48, AG), (h + .66, SO_), (3.30, SO_), (3.55, g_(t))), lugar=(0, y, 2.68 + .35*lim(u/.52)))]
RIVAL['Ronchas'] = _r_ron

GOLPES['Roncha_mayor'] = (1.42, 3.42)
@pelea
def roncha_mayor(t):
    """Saca una chispa del sello de su frente y te la tira. Se te hincha en la cabeza... y revienta."""
    s0 = 1.02; a, h = GOLPES['Roncha_mayor']; TO_ = con(GUARDIA, cad=(0, -.03, 0), cadg=(4, 0, 0), pecho=(-4, 14, 0), cab=(8, 4, 0), parp=(.55, .55), cejas=((.004, 0), (.004, 0)), manos={**CINT_2, '1I': mano((-.085, 1.200, .295), 'cuerpo', (.35, .75, -.35), (.2, .2, -1), (-1, .1, .1), .45), '1D': GARRA['1D']}); LL = con(TO_, pecho=(-10, -20, 0), cab=(-4, 6, 0), parp=(.0, .0), manos={**CINT_2, '1I': mano((-.40, 1.10, -.06), 'cuerpo', (-.2, .9, -.3), None, (-1, .1, -.4), .35), '1D': mano((.10, .92, .42), 'cuerpo', (0, .2, 1), (-.6, -.6, 0), (1, -.4, 0), .1)}); TI_ = con(GUARDIA, cad=(0, -.10, .06), cadg=(18, 10, 0), pecho=(10, 30, 0), cab=(-2, -10, 0), boca=12, manos={**CINT_2, '1I': mano((-.06, .98, .56), 'cuerpo', (.05, .1, 1), (0, -.6, .3), (-1, .1, 0), .0), '1D': mano((.33, .74, -.14), 'cuerpo', (.3, -.2, -.8), None, (1, 0, -.4), .7)}); TA = con(GUARDIA, cad=(0, -.14, -.02), cadg=(8, 0, 0), cab=(4, 0, 0), aprieta=1.0, boca=6, manos={'1D': mano((.205, 1.05, .10), 'cabeza', (-.4, .8, 0), (-1, 0, 0), (1, .1, 0), .0), '1I': mano((-.205, 1.05, .10), 'cabeza', (.4, .8, 0), (1, 0, 0), (-1, .1, 0), .0), **CINT_2}); ES = con(GUARDIA, cad=(0, -.04, 0), cab=(-2, -6, 4), parp=(.35, .25), manos={**CINT, **CRUZ}, boca=5)
    p = sec(t, (0, GUARDIA), (.34, TO_), (.62, TO_), (.86, LL), (s0 - .06, LL), (s0 + .06, TI_, 'a'), (1.40, TI_), (1.85, ES), (h - .62, ES), (h - .36, TA), (h + .10, TA), (h + .45, con(REPOSO, feliz=1.0, boca=14)), (h + .75, con(REPOSO, feliz=1.0, boca=14)), (4.38, GUARDIA)); P = RIVAL['Roncha_mayor'](t)[0]
    def fx(e):
        o = {}; W_, x = e.W['Mano1I'], e.pos['Mano1I']; d = x + W_ @ (B.ZP['mano1I']['d']*.085); vi = 1 + .10*math.sin(t*34)
        if .40 < t < s0: k = .62*sube(t, .40, .85)*vi; o['FxPicada'] = dict(p=d + V(0, .015, .02), g=(0, 0, 200*t), s=max(.002, k))
        elif s0 <= t < a: u = (t - s0)/(a - s0); q = cabeza_de(P, (0, .34, .22)); x0 = V(-.06, 1.0, .72); o['FxPicada'] = dict(p=x0*(1 - u) + q*u + V(.10*math.sin(u*9)*(1 - u), .10*math.sin(math.pi*u), 0), g=(0, 0, 500*t), s=1.0*vi)
        if a <= t < h: u = (t - a)/(h - a); r = .10 + .34*FORMA['s'](u) + .02*u*math.sin(TAU*(2 + 6*u)*(t - a)); Rm, xx, _ = jugador().marcos(P)[0]['cabeza']; o['FxBulto0'] = dict(p=xx + Rm @ V(0, .40, .02), g=Rm, s=(r, r*(1.05 + .10*u), r)); o.update(marca(0, t, a + .1, h, P['lugar'][0], P['lugar'][2], 1.5))
        c = cabeza_de(P, (0, .70, 0)); return une(o, estalla(5, t, a, tuple(cabeza_de(P, (0, .40, .2))), .40), estalla(6, t, h, tuple(c), 1.35, .30), corona(0, t, h, c[0], c[2], .8, .9, .45), palabra('FxPlop', t, h, h + .60, (c[0] - .05, 2.25, c[2]), .95, (0, -60, 0), .012), *[anillo(3 + i, t, h + .05*i, tuple(c), (.2, 1.4 - .25*i), .38, (0, -50 + 40*i, 0), 1.0) for i in range(3)], onda(2, t, h, c[0], c[2], 1.5, .42, alto=.8), icono('FxMareo', t, 9, 9, P))
    return con(base(t, p), fx=fx, roncha=dict(en=R_HOMBRO, cara='grito' if .9 < t < 1.6 or t > h else ('muda' if h - .5 < t else 'risa'), ojos='cierra' if h - .34 < t < h + .08 else ('feliz' if t > h + .1 else 'abre'), brazos=dict(I=(-.030, .060, .045), D=(.030, .060, .045)) if h - .4 < t < h + .1 else dict(I=(-.045, .010, .060), D=(.050, .010, .060)), mira=(14, 6)))
def _r_may(t):
    a, h = GOLPES['Roncha_mayor']; z0 = 2.75
    if t < a: return [g_(t, z0)]
    if t < a + .45: return [recibe(t, a, en_guardia(t), z0, .10, .6, .3)]
    if t < h:
        w0 = a + .62; u = lim((t - w0)/(h - .36 - w0)); f = TAU*1.5*suave(u)**.95; r = .62*pulso(t, w0, w0 + .35, h - .60, h - .30); x, z = r*math.sin(f), z0 + .10 + .4*(1 - math.cos(f))*(r/.62)*.5; k = pulso(t, w0, w0 + .12, h - .42, h - .28); vx, vz = math.cos(f), .33*math.sin(f); mi = math.degrees(math.atan2(vx, vz)); MIR = pose(SUSTO, cabeza=(-20, 0, 0), brazo_d=(-150, 0, 26), brazo_i=(-150, 0, -26), codo_d=(-60, 0, 0), codo_i=(-60, 0, 0)); te = 3.0*math.sin(t*50)*sube(t, h - .5, h - .1); return [pose(R.mezcla(MIR, camina(t, 2.1, pose(SUSTO, brazo_d=(-150, 0, 26), brazo_i=(-150, 0, -26))), k), lugar=(x, 0, z), mira=180*(1 - k) + (mi % 360)*k, girar=(0, 0, te))]
    k = float(ks(t, (h, .50), (h + .10, .55), (h + .24, 1.12, 'd'), (h + .36, 1.0))); s_ = 1 + (1 - k)*.4; return [pose(R.mezcla(pose(RGO, cabeza=(10, 0, 0)), mareado(t), sube(t, h + .15, h + .35)), lugar=(0, 0, z0 + .10), s=(s_, k, s_), tinte=(1, .86, .90))]
RIVAL['Roncha_mayor'] = _r_may

GOLPES['Destello'] = (1.24,)
@pelea
def destello(t):
    """Lustra el cinturón con el codo, lo pone al sol y te lo refleja en los ojos."""
    h = 1.24; q = math.sin(TAU*5*t); LU = con(REPOSO, cad=(0, -.03, 0), cadg=(-6, 0, 0), cab=(24, 0, 0), mira=(0, -20), parp=(.25, .25), manos={'1D': GARRA['1D'], '1I': mano((-.02 + .035*q, .600, .215), 'cadera', (.85, 0, .2), (0, 0, -1), (-1, .1, 0), .2), **CRUZ}, boca=4, lengua=.4); LU = con(LU, manos={**LU['manos'], '1D': mano((.250, .575, .110), 'cadera', (-.55, -.30, .78), (-.85, -.3, -.5), (1, .1, -.35), .72)}); BR = con(REPOSO, cad=(0, .02, .09), cadg=(-18, 0, 0), panza=(-6, 0, 0), pecho=(6, 0, 0), cab=(-2, 0, 0), parp=(.35, .35), cejas=((.012, -8), (.012, -8)), boca=12, pies=dict(D=pie(.06, 0, .06, giro=20), I=pie(-.06, 0, .06, giro=-20)), manos={'1D': mano((.44, .92, -.02), 'cuerpo', (.7, .6, .1), (0, 0, 1), (.6, -.4, -.8), 0), '1I': mano((-.44, .92, -.02), 'cuerpo', (-.7, .6, .1), (0, 0, 1), (-.6, -.4, -.8), 0), '2D': mano((.36, .66, .02), 'cuerpo', (.9, .1, .1), (0, 0, 1), (.6, -.4, -.8), 0), '2I': mano((-.36, .66, .02), 'cuerpo', (-.9, .1, .1), (0, 0, 1), (-.6, -.4, -.8), 0)})
    p = sec(t, (0, GUARDIA), (.24, LU), (.92, LU), (h - .02, BR, 'r'), (1.95, BR), (2.35, con(REPOSO, feliz=1.0, boca=10)), (2.72, con(REPOSO, feliz=1.0, boca=10)), (3.25, GUARDIA)); P = RIVAL['Destello'](t)[0]
    def fx(e):
        R_, f = e.en('Cinturon'); c = f((0, .600, .150)); k = pulso(t, h - .10, h, h + .30, h + .62); br = .35*pulso(t, .50, .60, .66, .78) + .40*pulso(t, .80, .88, .94, 1.04); o = une(cuna(t, .14, h, 0, .30, 3.4))
        if max(k, br) > .02: o['FxDestello'] = dict(p=c + V(0, 0, .03), g=(0, -30*0, 60*t), s=max(1.10*k, br))
        if k > .02: o['FxHaz'] = dict(p=c, g=(-14, 3*math.sin(t*20), 0), s=(2.9*k**1.6, 1.8*k**1.6, 3.1*(.35 + .65*k)))
        o.update(estalla(0, t, h, tuple(cabeza_de(P, (0, .30, .28))), .50))
        for i in range(3): o.update(icono(f'FxCiego{i}', t, h + .40 + .08*i, 3.05, P, 1.30, .90 + .07*(i == 1), -.26 + .26*i))
        return o
    return con(base(t, p), fx=fx, roncha=dict(en=R_HOMBRO, cara='grito' if t > 1.0 else 'risa', ojos='cierra' if h - .06 < t < h + .7 else 'abre', brazos=dict(I=(-.030, .062, .050), D=(.030, .062, .050)) if h - .1 < t < h + .7 else dict(I=(-.045, .010, .060), D=(.050, .010, .060)), mira=(18, -16*(t < 1.0)), cejas=(0, 8)))
def _r_des(t):
    h = 1.24; z = 2.70; CU = pose(SUSTO, cuerpo=(-10, 0, 0), cabeza=(-6, 0, 0), brazo_d=(-128, 0, -20), codo_d=(-88, 0, 0), brazo_i=(-128, 0, 20), codo_i=(-88, 0, 0), ojos=5, boca=5); s = math.sin(t*3.3); TA = pose(MAREADO, cuerpo=(8, 26*s, 0), cabeza=(-4, 20*s, 0), brazo_d=(-84 + 14*math.sin(t*6), 0, 16), codo_d=(-14, 0, 0), brazo_i=(-84 - 14*math.sin(t*6), 0, -16), codo_i=(-14, 0, 0), ojos=5, boca=3)
    return [pose(claves(t, (0, g_(t)), (h - .02, g_(t)), (h + .07, CU, 'd'), (h + .42, CU), (h + .72, TA), (2.85, TA), (3.25, g_(t))), lugar=(.16*math.sin(max(0, t - h - .6)*2.4)*(t < 3.0), 0, z + .22*sube(t, h, h + .3)))]
RIVAL['Destello'] = _r_des

GOLPES['Ola_de_picazon'] = (1.30, 1.86)
_ZO = 2.55
@pelea
def ola_de_picazon(t):
    """Le pica todo. Aguanta... aguanta... y suelta la comezón de un pisotón."""
    s0, h = GOLPES['Ola_de_picazon']; u = sube(t, .15, .95); te = math.sin(TAU*13*t)*u*(t < .98); AG1 = con(GUARDIA, cad=(.012*te, -.12 - .05*u, 0), cadg=(14, 0, 4*te), pecho=(14 + 4*u, 0, 5*te), cab=(10, 0, 9*te), aprieta=1.0, boca=2, aplasta=.95, cejas=((-.008, 18), (-.008, 18)), cresta=1 + .5*u + .1*te, antenas=((-20, 10*te), (-20, -10*te)), pies=dict(D=pie(-.10, 0, .0, giro=-16), I=pie(.10, 0, .0, giro=16)), manos={'1D': mano((-.130, .800 + .02*te, .185), 'pecho', (-.75, .5, .1), (0, 0, -1), (1, -.6, .4), .3), '1I': mano((.130, .765 - .02*te, .195), 'pecho', (.75, .5, .1), (0, 0, -1), (-1, -.6, .4), .3), '2D': mano((-.085, .650 - .02*te, .180), 'pecho', (-.9, .1, .1), (0, 0, -1), (1, -.6, .3), .3), '2I': mano((.085, .630 + .02*te, .185), 'pecho', (.9, .1, .1), (0, 0, -1), (-1, -.6, .3), .3)}, gaster=(20*math.sin(t*30)*u*.3, 0)); UP = con(VUELO, cadg=(4, 0, 0), pecho=(-16, 0, 0), cab=(-20, 0, 0), aprieta=1.0, boca=20, cresta=1.6, pies=dict(D=pata(-.02, .10, .10, 10), I=pata(.02, .10, .10, 10))); PI_ = con(CAE, cad=(0, -.22, 0), pies=dict(D=pie(.08, 0, .10, giro=22), I=pie(-.08, 0, .06, giro=-22)), manos=ABRE, boca=18, cab=(-6, 0, 0), aplasta=.92, cresta=1.3); AL = con(REPOSO, cad=(0, -.05, 0), pecho=(6, 0, 0), cab=(10, 0, 6), paz=1.0, boca=7, manos={i: CUELGA[i] for i in BR})
    p = sec(t, (0, GUARDIA), (.18, AG1), (.92, AG1), (1.04, UP, 'd'), (s0 - .08, UP), (s0, PI_, 'a'), (s0 + .22, PI_), (s0 + .60, AL), (s0 + 1.05, AL), (3.05, GUARDIA)); p = viaja(p, t, (.94, s0, (0, 0, 0), .62)); P = RIVAL['Ola_de_picazon'](t)[0]; fx = une(marca(0, t, .14, s0, 0, 0, 1.0))
    for i in range(3):          # tres filas de dientes, una detrás de otra: llegan a 4,4
        w = (t - s0 - .09*i)/1.0
        if 0 < w < 1: r = .35 + 4.05*w; k = math.sin(math.pi*min(1, .12 + .88*w)); fx[f'FxOlaR{i}'] = dict(p=(0, 0, 0), g=(0, 40*w + 25*i, 0), s=(r, max(.02, (1.5 - .35*i)*k), r))
    for i in range(3):
        for a, b in ((.30, .60), (.62, .92)):
            v = (t - a - .06*i)/(b - a)
            if 0 < v < 1: fx[f'FxRas{i}'] = dict(p=V(-.30 + .30*i, 1.25 + .35*v, .05), g=(0, -30, 20*i - 20), s=.85*math.sin(math.pi*v))
    fx.update(grieta(0, t, s0, 2.6, 0, .02, .55)); fx.update(terrones(t, s0, (0, .05, .05), 0, 8, .7)); fx.update(estalla(5, t, h, (0, .35, _ZO - .25), .55)); fx.update(icono('FxLento', t, h + .30, 3.05, P, 1.15, .62)); w = pulso(t, .96, 1.06, s0 - .02, s0 + .05); return con(base(t, p), fx=fx, roncha=mezcla({**RO0, 'en': R_HOMBRO, 'cara': 'muda' if t < 1 else 'grito', 'mira': (20, 8), 'brazos': dict(I=(-.030, .060, .045), D=(.030, .060, .045)) if t < 1 else dict(I=(-.045, .010, .060), D=(.050, .010, .060)), 'aplasta': 1 + .05*te}, {**RO0, **colgado((0, -.9, .3), (-.8, .2, .6), .22, 1.2)}, w))
def _r_ola(t):
    h = 1.86; P = g_(t, _ZO); y = 0.0
    if t < h: return [R.mezcla(P, pose(SUSTO, lugar=(0, 0, _ZO), cabeza=(20, 0, 0)), pulso(t, 1.32, 1.50, h, h + .1))]
    u = lim((t - h)/.40); y = 4*.26*u*(1 - u); TR = pose(SUSTO, pierna_d=(-52, 0, 8), rod_d=60, pierna_i=(-30, 0, -8), rod_i=50, ojos=5); PE = pose(camina(t, .42), cuerpo=(24, 0, 6*math.sin(t*5)), cabeza=(-10, 0, 0), brazo_d=(-20 + 14*math.sin(t*22), 0, 14), codo_d=(-92, 0, 0), brazo_i=(-20 - 14*math.sin(t*22), 0, -14), codo_i=(-92, 0, 0), ojos=3, boca=4); return [pose(claves(t, (h, SUSTO), (h + .10, TR), (h + .34, TR), (h + .55, PE), (2.90, PE), (3.10, g_(t))), lugar=(0, y, _ZO + .20*u))]
RIVAL['Ola_de_picazon'] = _r_ola

GOLPES['Cuatro_esquinas'] = (1.92,)
_CE = V(0, 0, 2.45); _ES = (V(-1.45, 0, 1.0), V(1.45, 0, 1.0), V(-1.45, 0, 3.9), V(1.45, 0, 3.9))          # la primera es la de verdad
@pelea
def cuatro_esquinas(t):
    """Se divide en cuatro: tres son pura picazón. Cada una a su esquina, y todas al centro."""
    h = 1.92; s0, s1, j, f = .42, .86, 1.64, 2.20; A0 = _ES[0]; Z1_ = _CE*2 - A0; TW = con(GUARDIA, cad=(0, -.10, 0), manos={**GARRA, '1D': mano((.13, .93, .27), 'cuerpo', (-.75, .6, .1), (0, 0, -1), (1, -.3, .2), .9), '1I': mano((-.13, .90, .28), 'cuerpo', (.75, .6, .1), (0, 0, -1), (-1, -.3, .2), .9)}); BU = lambda k: con(GUARDIA, cad=(0, -.10 - .05*k, 0), boca=8*k)
    p = sec(t, (0, GUARDIA), (.18, TW), (s0 - .04, con(TW, cad=(0, -.24, 0), aplasta=.92)), (s0 + .08, VUELO, 'd'), (s1 - .08, VUELO), (s1 + .05, con(GUARDIA, cad=(0, -.20, 0), aplasta=.94), 'a'), (s1 + .26, GUARDIA), (1.30, BU(1)), (j - .04, AGACHA), (j + .06, TORPEDO, 'd'), (h + .10, TORPEDO), (f - .04, VUELO), (f + .05, AGACHA, 'a'), (2.46, AGACHA), (2.54, VUELO, 'd'), (2.66, OVILLO), (2.92, OVILLO), (3.02, VUELO), (3.12, AGACHA, 'a'), (3.55, GUARDIA)); gx = float(ks(t, (j, 0), (j + .08, 74), (h + .06, 78), (f, 0, 's'), (9, 0))) - (360*FORMA['s'](lim((t - 2.52)/.50)) if 2.52 < t < 3.02 else 0); gy = float(ks(t, (.10, 0), (s0, -300, 'a'), (s1, -315 + 0, 'd'), (2.50, -315), (3.02, -360, 's'))) % 360
    q = lambda a, b, P0, P1, al: salto_(P0, P1, lim((t - a)/(b - a)), al); pos = q(s0, s1, V(0, 0, 0), A0, .55) if t < j else (q(j, f, A0, Z1_, .20) + V(0, .28*pulso(t, j, j + .08, f - .14, f - .02), 0) if t < 2.5 else q(2.50, 3.04, Z1_, V(0, 0, 0), 1.15)); p = con(viaja(p, t), girar=(gx, gy, 0)); p = con(p, raiz=tuple(np.asarray(p['raiz'], float) + pos), pies={l: [(w, _mas_y(k, pos[1])) for w, k in _lista(p['pies'][l])] for l in 'DI'}); P = RIVAL['Cuatro_esquinas'](t)[0]
    fx = une(cruz(t, .56, h, 0, _CE[2], 1.75), estalla(5, t, .34, (0, .80, .05), 1.3, .26), estalla(0, t, h, (0, .98, _CE[2]), 1.15, .28), palabra('FxPum', t, h, h + .60, (-.05, 2.05, _CE[2]), .72, (0, -62, 0), .012), *[anillo(3 + i, t, h + .05*i, (0, .95, _CE[2]), (.2, 1.3 - .25*i), .36, (0, -50 + 50*i, 0), 1.0) for i in range(3)])
    for i in range(3):
        c0 = _ES[i + 1]; c1 = _CE*2 - c0; yw = math.degrees(math.atan2(_CE[0] - c0[0], _CE[2] - c0[2]))
        if .34 < t < j + .02: x = salto_(V(0, 0, 0), c0, lim((t - .36)/(s1 + .04*i - .36)), .55 + .2*i); on = t > s1 + .04*i; b = 1 + .05*math.sin(t*9 + i*2)*on - .16*pulso(t, 1.36, 1.56, j - .02, j + .02); w = sube(t, .34, .46); fx[f'FxCopiaA{i}'] = dict(p=x, g=(0, yw*lim((t - .36)/.4), 0), s=(w/b**.5, w*b, w/b**.5))
        elif j + .02 <= t < f: u = lim((t - j)/(f - j)); x = salto_(c0, c1, u, .20) + V(0, .28*pulso(t, j, j + .08, f - .14, f - .02) + .58, 0); fx[f'FxCopiaB{i}'] = dict(p=x, g=(14 - 28*(1 - u), yw, 0), s=1.0)
        fx.update(estalla(6 + i, t, f - .01, tuple(c1 + V(0, .7, 0)), .95, .26))
    w = pulso(t, j - .02, j + .08, 2.98, 3.10); return con(base(t, p), fx=fx, viento=(0, 0, 0), roncha=mezcla({**RO0, 'en': R_HOMBRO, 'cara': 'grito', 'brazos': dict(I=(-.045, .055, .050), D=(.050, .050, .050))}, {**RO0, **colgado((0, .15, 1), (-.8, .3, .3), .24, 1.2)}, w))
def _r_esq(t):
    h = 1.92; z = _CE[2]; m = 44*math.sin((t - .5)*7.5)*pulso(t, .55, .75, 1.45, 1.6); P = pose(R.mezcla(en_guardia(t), pose(SUSTO, cabeza=(0, 0, 0)), pulso(t, 1.40, 1.60, h, h + .1)), cabeza=(0, m, 0), lugar=(0, 0, z), mira=180 + m)
    if t < h: return [P]
    gi = 1080*(1 - (1 - lim((t - h)/.85))**2.2); y = 4*.24*lim((t - h)/.40)*(1 - lim((t - h)/.40)); TR = pose(RVU, cuerpo=(0, 0, 0), cabeza=(-10, 0, 0), brazo_d=(-20, 0, 84), brazo_i=(-20, 0, -84), codo_d=(0, 0, 0), codo_i=(0, 0, 0), pierna_d=(-8, 0, 4), pierna_i=(8, 0, -4), rod_d=10, rod_i=10, piso=True); return [pose(claves(t, (h, TR), (h + .70, TR), (h + .95, pose(mareado(t))), (3.15, pose(mareado(t))), (3.50, g_(t))), lugar=(0, y, z), mira=180 + gi)]
RIVAL['Cuatro_esquinas'] = _r_esq

GOLPES['Invasion'] = (1.76,)
_ZI = 2.55; _PEGA = (('pierna_d', .10, -.05, .14), ('pierna_i', -.10, -.10, .14), ('pie_d', .12, -.05, .10), ('pie_i', -.12, -.02, .10), ('cuerpo', .18, .10, .16), ('cuerpo', -.17, .22, .16), ('brazo_i', -.08, -.10, .10), ('brazo_d', .08, -.16, .10), ('cuerpo', .02, .02, .19), ('pierna_i', -.02, -.18, .16), ('cabeza', .10, .52, .02), ('cuerpo', -.05, .36, .17))
def _hincha(i, t):
    """Una pulguita de la hinchada: sale de la capa, llega a brincos, se cuelga y vuelve."""
    n0 = .46 + .035*i; g = 2.4*i; P0 = V(-.18 + .03*(i % 12), .80, -.22); S0 = V(1.05*math.sin(g)*.8, 0, .30 + .30*math.cos(g)); lle = 1.56 + .035*((i*5) % 12); sal = 2.86 + .02*((i*7) % 12); vue = 3.46 + .03*((i*5) % 12); e = 1.95
    if t < n0 or t > vue: return None
    parte, dx, dy, dz = _PEGA[i]; PG = lambda q: (lambda Rm, x, _: (x + Rm @ V(dx, dy, dz), Rm))(*jugador().marcos(RIVAL['Invasion'](q)[0])[0][parte])
    if t < n0 + .36: u = (t - n0)/.36; return salto_(P0, S0, u, .55), (360*u, 0, 0), e*min(1, u*6)
    if t < lle:
        u = (t - n0 - .36)/(lle - n0 - .36); k = int(min(2.999, u*3)); v = u*3 - k; E_ = PG(lle)[0]; pt = lambda w: S0*(1 - w) + V(E_[0]*1.3, 0, _ZI - .30)*w; a, b = pt(k/3), (pt((k + 1)/3) if k < 2 else E_); return salto_(a, b, v, .30 + .10*(i % 3)), (-20 + 40*v, math.degrees(math.atan2((b - a)[0], (b - a)[2])), 0), e
    if t < sal: x, Rm = PG(t); return x + V(0, .015*math.sin(t*40 + i), 0), Rm @ ry(math.radians(0)) @ rx(math.radians(18*math.sin(t*34 + i*2))), e
    u = (t - sal)/(vue - sal); k = int(min(2.999, u*3)); v = u*3 - k; x0 = PG(sal)[0]; F_ = V(-.10 + .02*i, .80, -.20); M1 = V(.9*math.sin(g + 1), 0, 1.7 + .3*math.cos(g)); M2 = V(.5*math.sin(g + 2), 0, .55); Q = (x0, M1, M2, F_); a, b = Q[k], Q[k + 1]; return salto_(a, b, v, .35), (360*v*(k == 0), math.degrees(math.atan2((b - a)[0], (b - a)[2])), 0), e*(1 - sube(t, vue - .05, vue))
@pelea
def invasion(t):
    """¡Vengan todos! Saltan los hinchas desde su capa y se te cuelgan de las piernas."""
    h = 1.76; q = math.sin(TAU*2.4*t); LL = con(REPOSO, cad=(0, -.02, 0), cadg=(-4, 0, 0), pecho=(-14, 0, 0), cab=(-14, 0, 0), boca=22, manos={'1D': mano((.36, 1.14, .02), 'cuerpo', (.3, 1, .1), (0, 0, 1), (1, 0, -.3), 0), '1I': mano((-.36, 1.14, .02), 'cuerpo', (-.3, 1, .1), (0, 0, 1), (-1, 0, -.3), 0), **CINT_2}, cresta=1.2); VA = con(GUARDIA, cad=(0, -.08, .03), cadg=(12, 0, 0), pecho=(6, 0, 0), cab=(-4, 0, 0), boca=16, manos={**CINT_2, '1D': mano((.16, .92, .42), 'cuerpo', (0, .1, 1), (0, -1, 0), (1, -.3, 0), 0), '1I': mano((-.38, 1.06, -.02), 'cuerpo', (-.3, .9, -.1), (0, 0, 1), (-1, 0, -.4), .9)}); DI = con(REPOSO, cad=(.02*q, -.02, 0), cab=(-4, 8*q, 5*q), pecho=(-6, 0, 5*q), feliz=1.0, boca=12, manos={**CINT_2, '1D': mano((.32, .98 + .10*q, .22), 'cuerpo', (.1, .7, .6), (-.4, 0, 1), (1, -.4, -.1), .1), '1I': mano((-.32, .98 - .10*q, .22), 'cuerpo', (-.1, .7, .6), (.4, 0, 1), (-1, -.4, -.1), .1)}); RE = con(REPOSO, cadg=(16, 0, 0), pecho=(12, 0, 0), cab=(6, 0, 0), paz=1.0, manos={'1D': mano((.38, .86, .14), 'cuerpo', (.7, .1, .6), (0, .6, 1), (1, -.3, -.3), 0), '1I': mano((-.38, .86, .14), 'cuerpo', (-.7, .1, .6), (0, .6, 1), (-1, -.3, -.3), 0), **CRUZ})
    p = sec(t, (0, GUARDIA), (.30, LL), (.90, LL), (1.10, VA, 'a'), (1.50, VA), (1.80, DI), (2.80, DI), (3.15, LL), (3.55, LL), (3.75, RE), (3.95, RE), (4.28, GUARDIA)); fx = une(marca(0, t, .46, h, 0, _ZI, 1.2), estalla(5, t, h, (0, .60, _ZI - .25), .60)); vi = pulso(t, .40, .50, .92, 1.05)
    for i in range(N_PULGA):
        s = _hincha(i, t)
        if s: fx[f'FxPulguita{i}'] = dict(p=s[0], g=s[1], s=max(.002, s[2]))
    return con(base(t, p), fx=fx, viento=(0, 2.2*vi, -2.6*vi), roncha=dict(en=R_HOMBRO, cara='grito', ojos='feliz' if t > 1.7 else 'abre', brazos=dict(I=(-.040, .060 + .02*q, .030), D=(.045, .060 - .02*q, .030)), mira=(10, 0), aplasta=1 + .06*q*(1.7 < t < 2.9)))
def _r_inv(t):
    h = 1.76; f = 2.92; MI = pose(SUSTO, cabeza=(24, 18*math.sin(t*9), 0), brazo_d=(-60, 0, 40), brazo_i=(-60, 0, -40), ojos=1, boca=5); w = math.sin(t*13); AT = pose(MAREADO, cuerpo=(6 + 8*math.sin(t*7), 14*math.sin(t*5), 10*w*.6), cabeza=(-8, 16*math.sin(t*8), 8*w), brazo_d=(-96 + 40*math.sin(t*12), 0, 44), codo_d=(-20, 0, 0), brazo_i=(-96 - 40*math.sin(t*12), 0, -44), codo_i=(-20, 0, 0), pierna_d=(-4, 0, 2), pierna_i=(4, 0, -2), rod_d=10, rod_i=10, ojos=5, boca=5); SU = pose(R.QUIETO, cuerpo=(12, 0, 0), cabeza=(16, 0, 0), brazo_d=(-30, 0, 4), codo_d=(-30, 0, 0), brazo_i=(-30, 0, -4), codo_i=(-30, 0, 0), pierna_d=(-20, 0, 4), rod_d=18, pierna_i=(-10, 0, -4), rod_i=14, ojos=3, boca=4)
    return [pose(claves(t, (0, g_(t)), (.80, g_(t)), (1.05, MI), (h - .05, MI), (h + .08, AT), (f, AT), (f + .25, SU), (3.85, SU), (4.25, g_(t))), lugar=(.04*w*(h < t < f), 0, _ZI + .10*sube(t, h, h + .15)))]
RIVAL['Invasion'] = _r_inv

GOLPES['Caida_del_siglo'] = (3.75,)
CLAVADA = con(None, cadg=(0, 0, 0), pecho=(4, 0, 0), cab=(0, 0, 0), aprieta=1.0, manos={'1D': mano((.40, .86, .20), 'cuerpo', (.6, .8, .1), (0, 1, 0), (1, 0, -.2), 0), '1I': mano((-.40, .86, .20), 'cuerpo', (-.6, .8, .1), (0, 1, 0), (-1, 0, -.2), 0), '2D': mano((.30, .84, -.16), 'cuerpo', (.6, .8, -.1), (0, 1, 0), (1, 0, .2), 0), '2I': mano((-.30, .84, -.16), 'cuerpo', (-.6, .8, -.1), (0, 1, 0), (-1, 0, .2), 0)}, gaster=(-30, 0))
@pelea
def caida_del_siglo(t):
    """Salta a la luna. Roncha cuenta: tres... dos... uno. Cae como un meteoro, y queda clavada de cabeza hasta que él la saca."""
    s0, h, po, c = .98, 3.75, 6.08, 6.58; AP = con(REPOSO, cab=(-22, 0, 0), pecho=(-10, 0, 0), boca=14, manos={**CINT_2, '1D': mano((.20, 1.24, .06), 'cuerpo', (-.05, 1, .05), (-1, 0, 0), (1, .1, -.1), .5), '1I': MANOS0['1I']}); PI2 = con(VUELO, manos={'1D': mano((.10, 1.30, .02), 'cuerpo', (0, 1, 0), None, (1, .2, 0), 1.0), '1I': mano((-.10, 1.30, .02), 'cuerpo', (0, 1, 0), None, (-1, .2, 0), 1.0), '2D': ATRAS['2D'], '2I': ATRAS['2I']}, cab=(-10, 0, 0), aplasta=1.10); k1 = math.sin(t*17); k2 = math.sin(t*17 + 1.9); an = pulso(t, h + .25, h + .45, po - .60, po - .45); CL = con(CLAVADA, pies=dict(D=pata(-.04, .02 + .10*k1*an, .12 + .22*k2*an, 20 + 24*k1*an), I=pata(.04, .02 - .10*k1*an, .02 - .22*k2*an, 20 - 24*k1*an)), gaster=(-30 + 16*k1*an, 10*k2*an)); TE = con(CLAVADA, aplasta=1 + .20*sube(t, po - .45, po - .05), pies=dict(D=pata(-.04, .10, .05, 40), I=pata(.10, -.12, .02, 60)))
    p = sec(t, (0, GUARDIA), (.26, AP), (.58, AP), (.80, AGACHA), (s0 - .03, con(AGACHA, cad=(0, -.29, -.05), aplasta=.88)), (s0 + .05, PI2, 'd'), (h - .60, PI2), (h - .50, con(TORPEDO, manos=ATRAS, cab=(0, 0, 0))), (h, con(TORPEDO, manos=ATRAS, cab=(0, 0, 0))), (h + .04, CL), (po - .46, CL), (po - .30, TE), (po - .01, TE), (po + .06, OVILLO), (c - .10, OVILLO), (c, con(SILLON, mareo=1.0, boca=10)), (c + .06, con(SILLON, cad=(0, -.33, -.06), panzon=1.26, mareo=1.0, boca=12)), (c + .34, con(SILLON, mareo=1.0, boca=10, cab=(0, 0, 10*math.sin(t*8)))), (c + .52, con(REPOSO, manos=FLEX, feliz=1.0, boca=14), 'r'), (c + .74, con(REPOSO, manos=FLEX, feliz=1.0, boca=14)), (7.58, GUARDIA))
    y = float(ks(t, (s0, 0), (s0 + .55, 16, 'd'), (h - .46, 16), (h, -.36, 'a'), (po, -.36), (po + .001, -.30))) if t < po else 4*.95*lim((t - po)/(c - po))*(1 - lim((t - po)/(c - po))) - .30*(1 - lim((t - po)/(c - po))); gx = 0.0 if t < s0 + .6 else (180 if t < po else float(ks(t, (po, 180), (c - .02, 360, 's')))); p = viaja(p, t); vb = .012*math.sin(t*70)*pulso(t, po - .5, po - .3, po - .02, po); p = con(p, girar=(gx % 360, 0, 0), raiz=tuple(np.asarray(p['raiz'], float) + V(vb, y, 0)), pies={l: [(w, _mas_y(k, y)) for w, k in _lista({**PIES0, **p['pies']}[l])] for l in 'DI'})
    # ---- Roncha: baja, cuenta con los dedos, mira para arriba, sale volando y vuelve en paracaídas a sacarla
    A0 = rlug(-.10, .62, -14, s=1.7); n = [1.36, 2.12, 2.88]; k = max(pulso(t, q - .14, q, q + .16, q + .30) for q in n); AL_ = rlug(-.62, -.30, 60, s=1.6); LE = rlug(-.44, .10, 62, s=1.5); vo = lim((t - h)/.42); ca = lim((t - h - .42)/1.10); PA_ = V(-.95, 1.9, -.35); caP = V(-.44 + .10*math.sin(t*3.2)*(1 - ca), 1.9*(1 - ca), .10 - .45*(1 - ca)); en = brinca(t, .50, .90, R_HOMBRO, A0, .35) if t < 3.2 else (brinca(t, 3.24, 3.52, A0, AL_, .25) if t < h else (lugar('mundo', tuple(np.array([-.62, 0, -.30])*(1 - vo) + PA_*(1 - (1 - vo)**2)*1.0 + np.array([-.62, 0, -.30])*0 + (PA_*0)), ry(math.radians(60)) @ rx(math.radians(-720*vo)), 1.6) if vo < 1 else (lugar('mundo', tuple(caP + (PA_ - V(-.44, 1.9, -.35))*(1 - ca)**2), ry(math.radians(20 + 42*ca)) @ rz(math.radians(16*math.sin(t*3.2)*(1 - ca))), 1.55) if ca < 1 else (LE if t < po + .05 else (lugar('mundo', (-.44 - .42*suave(lim((t - po - .05)/.35)), .02 + .20*math.sin(math.pi*lim((t - po - .05)/.35)), .10 - .10*suave(lim((t - po - .05)/.35))), ry(math.radians(62)) @ rx(math.radians(-360*suave(lim((t - po - .05)/.35)))), 1.5) if t < c + .30 else brinca(t, c + .32, c + .66, rlug(-.86, 0, 62, s=1.5), R_HOMBRO, .40))))))
    ti = pulso(t, 5.42, 5.60, po - .01, po + .04); br_ = dict(I=[(1 - ti, lugar('roncha', tuple(O.O_ + V(-.075, .06 + .05*k, .05)))), (ti, lugar('PieI', tuple(B.V(-.196, .15, -.09))))], D=[(1 - ti, lugar('roncha', tuple(O.O_ + V(.075, .06, .05)))), (ti, lugar('PieI', tuple(B.V(-.196, .12, -.06))))]) if t > 5.3 else (dict(I=(-.045, .100*k - .020, .045), D=(.046, .100*k*(t > 2.0) - .020, .045)) if t < 3.2 else dict(I=(-.055, .085, .0), D=(.055, .085, .0)))
    if t > po + .1: br_ = dict(I=(-.045, .070, .02), D=(.045, .070, .02))
    P = RIVAL['Caida_del_siglo'](t)[0]; me = pulso(t, h - .46, h - .36, h - .02, h + .01)
    fx = une(marca(0, t, .45, h, 0, 0, 3.4), marca(1, t, 2.3, h, 0, 0, 1.6), *[palabra(f'FxN{3 - i}', t, q - .02, q + .62, (.0, 1.55, .30), 2.3 + .25*i, (0, -50, 0), .004) for i, q in enumerate(n)], {'FxMeteoro': dict(p=(0, y + .10, 0), g=(0, 700*t, 0), s=1.05*me)} if me > .02 else {}, estalla(0, t, h, (0, .35, 0), 2.6, .30), estalla(5, t, h + .04, (0, .60, 0), 2.0, .34), *[onda(i, t, h + .07*i, 0, 0, 3.7 - .5*i, .62, alto=1.8) for i in range(3)], onda(0, t, h, 0, 0, 3.4, .60, 'FxOla', alto=1.6), onda(1, t, h + .08, 0, 0, 2.4, .60, 'FxOla', alto=1.5), corona(0, t, h, 0, 0, 1.5, 1.9, .55), grieta(0, t, h, 7.2, 0, 0, 1.55), grieta(1, t, h, 6.9, 0, 0, .95), terrones(t, h, (0, .2, 0), 0, 14, 1.5, abre=1.5, tam=1.6), palabra('FxPum', t, h + .02, h + .74, (0, 1.95, .2), 1.15, (0, -40, 0), .016), palabra('FxPlop', t, po, po + .55, (-.05, 1.35, .10), .62, (0, -30, 0), .006), terrones(t, po, (0, .05, 0), 0, 8, .8), {'FxMareo': dict(p=(0, 1.12, .02), g=(6, 420*t, 0), s=.95*pulso(t, c + .05, c + .15, c + .36, c + .48))} if c + .05 < t < c + .48 else {})
    return con(base(t, p), fx=fx, viento=(0, (6.0 if t > h - .5 else -5.0)*pulso(t, s0, s0 + .05, s0 + .5, s0 + .6) + 7.0*me*1.0, 0) if t < h else (0, 0, 0), roncha=dict(en=en, brazos=br_, cara='grito' if k > .3 or 3.1 < t < h + .5 or t > po else ('muda' if t < h else ('puchero' if ti > .3 else 'risa')), ojos='feliz' if t > po + .1 or (vo >= 1 and ca < 1) else ('cierra' if ti > .5 else 'abre'), mira=(0, 10 + 34*pulso(t, 3.02, 3.16, 3.6, h)), patas=(-24*ti, -24*ti), aplasta=1 - .06*k, cejas=(.006*pulso(t, 3.0, 3.1, h, h + .5), 0)))
def _r_cai(t):
    h = 3.75; z = 2.70; UP = pose(en_guardia(t), cabeza=(-32, 0, 0), ojos=1, boca=0)
    if t < 2.95: return [pose(claves(t, (0, g_(t)), (1.0, g_(t)), (1.25, UP), (2.95, UP)), lugar=(0, 0, z), cabeza=(-32*sube(t, 1.0, 1.25), 14*math.sin(t*2.2)*sube(t, 1.0, 1.4), 0))]
    if t < h: u = (t - 2.95)/(h - 2.95); k = sube(t, 3.12, 3.24); return [pose(R.mezcla(pose(SUSTO, cabeza=(-30, 0, 0)), camina(t, 2.0, SUSTO), k), lugar=(0, 0, z + .55*lim((t - 3.14)/.6)), mira=180*(1 - k))]
    f = lambda q: vuelo(q, h + .04, .95, 1.75, z + .55, 2.35, 0, 1, desde=RGO); return [pose(RGO, lugar=(0, 0, z + .55))] if t < h + .04 else [f(t) if t < h + 1.9 else se_para(t, h + 1.9, f(h + 1.9), pose(MAREADO, lugar=(0, 0, 5.85)), .8)]
RIVAL['Caida_del_siglo'] = _r_cai

GOLPES['Relevo'] = (.80, 2.54)
_RB, _IN = 1.45, 6.4          # tamaño de Roncha en el piso y cuánto se infla
def _bola(x, y, z, ang, inf, gy=0.0, gz=0.0, s=_RB):
    """Roncha inflado, girando sobre su propio centro (x, y, z = el centro)."""
    r0 = (.088 + .072*(inf - 1))*s; G = ry(math.radians(gy)) @ rx(math.radians(ang)) @ rz(math.radians(gz)); c = V(x, y, z) - G @ V(0, r0, 0); return lugar('mundo', tuple(c), G, s), r0
@pelea
def relevo(t):
    """No da más. Roncha, por si acaso, tiene la mano estirada. ¡ZAS! Llevaba años esperando."""
    a, h = GOLPES['Relevo']; r, fin, lle = 2.26, 2.98, 4.42; w_ = math.sin(TAU*2.2*t); CA = con(REPOSO, cad=(0, -.13 + .02*w_, .02), cadg=(26, 0, 0), panza=(8, 0, 0), pecho=(16 + 5*w_, 0, 0), cab=(2, -6, 0), parp=(.50, .50), bajo=(.5, .5), ceno=(-8, -8), cejas=((.004, -16), (.004, -16)), boca=12 + 5*w_, lengua=.6, antenas=((-44, -10), (-44, -10)), cresta=.85, manos={'1D': mano((.20, .49, .25), 'cuerpo', (.0, -.9, .3), (0, -.3, -1), (1, .1, .1), .2), '1I': mano((-.20, .49, .25), 'cuerpo', (.0, -.9, .3), (0, -.3, -1), (-1, .1, .1), .2), '2D': mano((.17, .45, .19), 'cuerpo', (.0, -.9, .3), (0, -.3, -1), (1, .1, .1), .2), '2I': mano((-.17, .45, .19), 'cuerpo', (.0, -.9, .3), (0, -.3, -1), (-1, .1, .1), .2)}); MI = con(CA, cab=(6, -48, -4), mira=(-16, 6), parp=(.25, .25), cejas=((.012, -10), (.012, -10)), boca=6, lengua=0); CH = con(REPOSO, cad=(0, -.04, 0), cab=(0, -40, 0), pecho=(-4, -16, 0), parp=(.05, .05), boca=14, cejas=((.012, 0), (.012, 0)), manos={**CINT_2, '1D': GARRA['1D'], '1I': mano((-.395, .985, .130), 'cuerpo', (-.2, .85, .2), (.4, .2, .5), (-1, -.6, -.1), .0)}); CH0 = con(CH, manos={**CH['manos'], '1I': mano((-.50, 1.10, -.14), 'cuerpo', (-.4, .85, -.2), (.6, 0, .6), (-1, -.2, -.5), .0)}); q3 = math.sin(TAU*3*t); SE = con(SILLON, cab=(-4, 0, 0), parp=(.25, .25), boca=10, manos={**ABRE, '1D': mano((.28, .98 + .02*q3, .20), 'pecho', (-.5, .8, .2), (-1, .2*q3, -.2), (1, -.3, 0), .0), '1I': mano((-.36, .13, -.18), 'mundo', (-.6, -.5, -.3), (0, -1, 0), (-1, .2, -.3), 0), **CRUZ}); OJ = con(SE, parp=(-.2, -.2), pup=.7, boca=16, cejas=((.024, -12), (.024, -12))); AG = con(REPOSO, cad=(0, .02, 0), cab=(-26, 0, 0), pecho=(-10, 0, 0), boca=10, manos={**CINT_2, '1D': mano((.17, 1.20, .16), 'cuerpo', (-.2, 1, .2), (0, 0, 1), (1, 0, -.1), 0), '1I': mano((-.17, 1.20, .16), 'cuerpo', (.2, 1, .2), (0, 0, 1), (-1, 0, -.1), 0)}, estira=1.6); AB_ = con(REPOSO, cab=(8, 0, 0), feliz=1.0, boca=12, manos={**CINT_2, '1D': mano((.095, .850, .270), 'pecho', (-.8, .4, .1), (0, 0, -1), (1, -.5, .2), .1), '1I': mano((-.095, .820, .275), 'pecho', (.8, .4, .1), (0, 0, -1), (-1, -.5, .2), .1)}); FE = con(REPOSO, manos={**FLEX, **CINT_2}, feliz=1.0, boca=14, cab=(-6, 0, 0), pecho=(-10, 0, 0))
    p = sec(t, (0, GUARDIA), (.20, CA), (.36, CA), (.50, MI), (.62, CH0), (a, CH, 'a'), (a + .14, CH), (1.24, SE), (2.10, OJ), (2.60, OJ), (h + .30, con(SE, feliz=1.0, boca=16, manos={**SE['manos'], '1I': mano((-.36, 1.02, .02), 'cuerpo', (-.3, .9, .1), None, (-1, 0, -.3), 1.0)})), (fin + .10, con(SE, parp=(0, 0), mira=(20*math.sin(t*7), 10*math.sin(t*5)), cab=(-10, 24*math.sin(t*7), 0))), (lle - .40, con(SE, parp=(0, 0), mira=(20*math.sin(t*7), 10*math.sin(t*5)), cab=(-10, 24*math.sin(t*7), 0))), (lle - .06, AG), (lle + .14, con(AG, cad=(0, -.06, 0))), (lle + .42, AB_), (lle + .84, AB_), (lle + 1.02, FE), (lle + 1.22, FE), (5.86, GUARDIA))
    # ---- Roncha
    PU = V(0, 0, .85); s1 = 1.14; pide = pulso(t, .02, .16, a, a + .02); inh = [pulso(t, q, q + .12, q + .14, q + .24) for q in (1.42, 1.66, 1.90)]; inf = float(ks(t, (1.40, 1.0), (1.56, 2.3, 'r'), (1.66, 2.1), (1.80, 4.2, 'r'), (1.90, 3.9), (2.06, _IN, 'r'), (fin, _IN), (lle - .12, 1.0, 'l'))); bz = {}
    if t < .92: en = R_HOMBRO
    elif t < 1.26: q = lim((t - .92)/.34); L0 = brinca(t, .92, 1.26, R_HOMBRO, rlug(0, PU[2], 0, s=_RB), .50); en = [(w, dict(l, g=mat(l['g']) @ rx(math.radians(360*q)))) for w, l in _lista(L0)]
    elif t < r - .16: en = rlug(0, PU[2], -52*pulso(t, 1.30, 1.46, r - .40, r - .18), s=_RB)          # se infla mirando a la cámara
    elif t < fin:          # toma impulso para atrás y rueda
        zz = float(ks(t, (r - .16, PU[2]), (r, PU[2] - .22, 's'), (h, 2.40, 'a'), (fin, 4.60, 'l'))); ra = (.088 + .072*(inf - 1))*_RB; en, _ = _bola(0, ra + .06*math.sin(math.pi*lim((t - h)/.30)), zz, math.degrees((zz - PU[2])/ra), inf)
    elif t < lle:          # se desinfla y sale como globo suelto
        u = lim((t - fin)/(lle - fin)); q = 1 - u; f = TAU*2.3*u; ra = (.088 + .072*(inf - 1))*_RB; X0 = lambda v: V((1.55*(1 - v) + .10)*math.sin(TAU*2.3*v)*(1 - v**6), .72 + 1.05*math.sin(math.pi*min(1, v*1.15))*(1 - .25*math.cos(TAU*3.1*v)) + (1.34 - .72)*v**3, 4.60*(1 - v)**1.1 + .16*v + .8*math.sin(TAU*1.7*v)*(1 - v)*v); x = X0(u); d = uni(X0(min(1, u + .01)) - X0(max(0, u - .01)) + V(0, 0, 1e-5)); en, _ = _bola(*x, -70, inf, math.degrees(math.atan2(-d[0], -d[2])), 1500*u); k = sube(u, .90, 1.0); en = [(1 - k, en), (k, lugar('mundo', (0, 1.335, .19), (0, -10, 0), _RB))]
    else: en = cadena(t, lugar('mundo', (0, 1.335 - .04*campana(t, lle + .06, .08), .19), (0, -10, 0), _RB), (lle + .16, lle + .42, lugar('pecho', (0, .815, .185), (0, -14, 0), 1.35)), (lle + .82, lle + 1.10, R_HOMBRO))
    ro = pulso(t, r - .1, r, fin, fin + .1); ab = max(inh); fl = pulso(t, fin, fin + .05, lle - .1, lle); al = pulso(t, lle + .02, lle + .16, lle + .30, lle + .42) + pulso(t, lle + .95, lle + 1.10, 9, 10); br_ = dict(I=tuple(V(-.052, .072, .078)*pide + V(-.045, .095, .02)*al + V(-.060, -.005, .030)*(1 - min(1, pide + al))), D=tuple(V(.046, .085, .02)*al + V(.055, -.015, .035)*(1 - min(1, al)))); P = RIVAL['Relevo'](t)[0]; ab_ = pulso(t, lle + .40, lle + .50, lle + .80, lle + .90)
    fx = une(estalla(0, t, a, (-.37, 1.06, .16), .60), estalla(5, t, a + .03, (-.37, 1.06, .16), .45), palabra('FxRelevo', t, a, a + 1.0, (-.05, 1.80, .10), .66, (0, -28, 0), .010), franja(t, .92, r, 0, 1.45, 3.6, 1.5), onda(0, t, 1.26, 0, PU[2], .6, .3, alto=.5), estalla(1, t, h, (0, .92, 2.72), 1.0), palabra('FxPum', t, h, h + .55, (-.05, 2.10, 2.80), .75, (0, -62, 0), .012), polvareda(0, t, h + .74, 0, 5.6, .9), *[corazon(i, t, lle + .44 + .14*i, (-.16 + .14*i, 1.12, .24), .50, .95) for i in range(3)])
    for i in range(3):
        v = ((t*1.6 + i/3) % 1); fx.update({f'FxGotita{i}': dict(p=(-.20 + .20*i, 1.24 - .25*v + .10*math.sin(math.pi*v), .10 + .16*v), g=(0, 0, 30*(i - 1)), s=1.3*math.sin(math.pi*v)*pulso(t, .10, .2, .5, .62))} if t < .62 else {})
    return con(base(t, p), fx=fx, roncha=dict(en=en, infla=inf*(1 + .10*0), brazos=br_, cara='grito' if .25 < t < 1.3 or ab > .2 or t > r - .1 and t < lle + 1.3 else ('muda' if t < r else 'risa'), ojos='feliz' if lle < t or .84 < t < 1.2 else ('cierra' if ab > .4 else 'abre'), pup=1 + .20*pide, mira=(-10*pide, 14*pide - 14*ab), cejas=(.006*pide + .004*ab, -10*pide + 14*ro), aplasta=1 + .05*math.sin(t*24)*pide - .14*pulso(t, 1.24, 1.30, 1.31, 1.42) - .10*pulso(t, r - .16, r - .02, r, r + .08) + .10*fl*math.sin(t*50), patas=(40*fl*math.sin(t*44), -40*fl*math.sin(t*44)), agua=pulso(t, a + .02, a + .06, a + .10, a + .16) + ab_, late=1 + 1.0*fl))
def _r_rel(t):
    h = 2.54; z = 3.0; P = pose(claves(t, (0, g_(t)), (1.45, g_(t)), (2.05, pose(SUSTO, cabeza=(-18, 0, 0), ojos=1)), (h - .02, pose(SUSTO, cabeza=(-18, 0, 0)))), lugar=(0, 0, z)); f = lambda q: vuelo(q, h + .03, .74, 1.15, z, 3.0, 0, 1)
    if t < h: return [P]
    return [pose(RGO, lugar=(0, 0, z), s=(1.15, 1.05, .62)) if t < h + .03 else (f(t) if t < h + 1.65 else se_para(t, h + 1.65, f(h + 1.65), pose(MAREADO, lugar=(0, 0, 6.25)), .75))]
RIVAL['Relevo'] = _r_rel

# ------------------------------------------------------------------------------ lista
LISTA_A = [('Manazo', 1.80, 'manazo'), ('Patadas', 2.60, 'patadas'), ('Resortera', 3.12, 'resortera'), ('Plancha', 4.02, 'plancha'), ('Avion', 3.92, 'avion'), ('Cuenta_de_tres', 3.72, 'cuenta_de_tres'), ('Capazo', 2.72, 'capazo'), ('Cinturonazo', 2.45, 'cinturonazo'),
           ('Pica_pica', 3.50, 'pica_pica'), ('Ronchas', 3.60, 'ronchas'), ('Roncha_mayor', 4.40, 'roncha_mayor'), ('Destello', 3.30, 'destello'), ('Ola_de_picazon', 3.10, 'ola_de_picazon'), ('Cuatro_esquinas', 3.60, 'cuatro_esquinas'), ('Invasion', 4.30, 'invasion'), ('Caida_del_siglo', 7.60, 'caida_del_siglo'), ('Relevo', 5.90, 'relevo')]
CLIPS = [(n, d, empalma(globals()[f], d)) for n, d, f in LISTA_A if f in globals()]
