"""Los ataques de Nin: ocho físicos, ocho de magia y la rabieta. Cada uno sale de su cuerpo, de lo que lleva o de su historia, avisa en rojo en el piso y le hace algo al jugador.

GOLPES[clip]: los segundos de cada golpe (múltiplos de 1/30); los leen la animación, el rival, las marcas, la cámara y el sonido.
MARCAS[clip]: cómo avisa en el piso: (forma, datos, desde, hasta). Formas: circulo (centro, radio), franja (desde, hacia, largo, medio ancho), rayos (centro, giro, desde, hasta, medio ancho),
              aro (centro, de, a), abanico (centro, hacia, radio, medio ángulo) y oro (centro, radio): la trampa del contragolpe y el escudo, que no son rojos.
RIVAL[clip](t): lo que le pasa al jugador (posturas de caracol_rival.py). La mitad de un ataque es ver cómo le llega.
Los números están en pantera_tabla.py.
"""
import functools
from pantera_clips import *
from pantera_clips import _pisa
import pantera_clips as V_
import caracol_rival as R
from muay_thai_lugar import planta
from caracol_rival import pose, GUARDIA as RG, QUIETO as RQ, SUSTO, GOLPE as RGO, VUELA, TIRADO, MAREADO, en_guardia, mareado, camina, vuelo, se_para, claves
CLIPS = []; RIVAL, GOLPES, MARCAS = {}, {}, {}; Q30 = lambda *n: tuple(k/30 for k in n)
def ataque(n, d):
    def deco(f): f.previo = f.vuelve = 'Guardia_loop'; CLIPS.append((n, d, f)); return f
    return deco
MEM = {}
def une(*D): o = {}; [o.update(d) for d in D]; return o
def destello(i, t, h, p, s=.36, dura=.17):
    """El golpe: una estrella de astillas que aparece grande y se apaga."""
    if not h - .001 <= t < h + dura: return {}
    return {f'FxGolpe{i}': dict(p=p, g=(0, 35*i, 25*i + 200*(t - h)), s=max(.002, s*float(ks(t - h, (0, .55), (.034, 1.0), (dura, .12)))))}
def estela(clave, t, h, que, c, p, trae, antes=.07, queda=.13):
    """El arco que deja el arma: sigue a la punta hasta el golpe y queda un instante."""
    if not h - antes <= t < h + queda: return {}
    if t <= h + .001 or clave not in MEM: MEM[clave] = (np.asarray(c, float), np.asarray(p, float))
    o = F.arco_en(que, *MEM[clave], trae); o[que]['s'] = o[que]['s']*np.array([1, 1, 1.0 if t <= h + .04 else max(.05, 1 - (t - h)/queda)]); return o
def recta(t, h, e, l, desde=0, L=.85):
    """Un golpe derecho no dibuja un arco: deja rayas que vienen detrás del puño."""
    if not h - .06 <= t < h + .12: return {}
    q = puno_(e, l); d = uni(hu(e, 'Brazo' + l) - q); S, N = marco(d, Y); k = pulso(t, h - .06, h, h + .03, h + .12); return F.rayas([(q + (S*math.cos(a) + N*math.sin(a))*r_ + d*c, d, max(.01, L*g*k), .062*w) for a, r_, c, g, w in ((.4, .15, .00, 1.0, 1.0), (2.3, .16, .05, .8, .8), (3.9, .15, .0, .95, .9), (5.4, .18, .08, .65, .7))], desde)
def llama(i, t, a, b, p, s=.45):
    """Una llama del piso: prende en a, se apaga en b."""
    if not a <= t < b: return {}
    k = pulso(t, a, a + .12, b - .30, b); return {f'FxLlama{i}': dict(p=p, g=(6*math.sin(13*t + i), 40*i + 25*math.sin(5*t + i), 6*math.cos(11*t + 2*i)), s=np.array([1, 1 + .22*math.sin(19*t + 1.7*i), 1])*max(.002, s*k))}
hu = lambda e, n, q=(0, 0, 0): e.pos[n] + e.W[n] @ np.asarray(q, float)
puno_ = lambda e, l: e.pos['Mano' + l] + e.W['Mano' + l] @ (np.asarray(e.br[l]['d'])*.20)
def pies(z=0.0, x=0.0, d=(.060, .200), i=(-.080, -.200), td=8, ti=26, gd=-4, gi=-34, dy=0.0, iy=0.0, pd=0, pi=0): return dict(D=pie(x + d[0], dy, z + d[1], talon=td, giro=gd, punta=pd), I=pie(x + i[0], iy, z + i[1], talon=ti, giro=gi, punta=pi))
def al(P, yaw, mira_=0.0, **k):
    """La misma postura girada hacia otro lado, con la cabeza puesta en el rival."""
    g = P['girar']; c = P['cab']; return con(P, girar=(g[0], yaw, g[2]), cab=(c[0], mira_ - yaw, c[2]), **k)
def espejada(P):
    """La misma postura con el otro lado."""
    m = lambda v: None if v is None else (-v[0], v[1], v[2]); g = lambda v: (v[0], -v[1], -v[2]); ot = dict(D='I', I='D'); L_ = lambda n: n[:-1] + ot[n[-1]] if n[-1] in 'DI' else n
    def lim_b(q): return [(w, lim_b(z)) for w, z in q] if isinstance(q, list) else {**q, **{k: m(q[k]) for k in ('p', 'd', 'n', 'codo', 'b', 'a', 'm', 'c', 'f') if k in q}, **({'giro': -q['giro']} if 'giro' in q else {}), **({'en': ot[q['en']]} if q.get('en') in ('D', 'I') else {})}
    return con(P, raiz=m(P['raiz']), girar=g(P['girar']), cad=m(P['cad']), cadg=g(P['cadg']), panza=g(P['panza']), pecho=g(P['pecho']), cab=g(P['cab']), cabp=m(P['cabp']), hombros=tuple(m(q) for q in P['hombros'][::-1]), piernas={ot[l]: lim_b(q) for l, q in P['piernas'].items()}, brazos={ot[l]: lim_b(q) for l, q in P['brazos'].items()}, cola=None if P['cola'] is None else [m(q) for q in P['cola']], luz={L_(n): v for n, v in P['luz'].items()})
SF = dict(corona=None, fx={}, viento=(0, 0, 0))          # lo que se le saca a una postura de la lámina para animarla
def g_(t, z=1.6, x=0.0, **k): return pose(en_guardia(t), lugar=(x, 0, z), **k)
def recibe(t, t0, P, z, dz=.30, fuerza=1.0, vuelve=.5, x=0.0, dx=0.0):
    """Un golpe normal: se dobla hacia atrás, resbala y vuelve a la guardia."""
    k = pulso(t, t0, t0 + .05, t0 + .14, t0 + .14 + vuelve)*(t >= t0); q = (1 - (1 - lim((t - t0)/.30))**2.4)*(t >= t0); return pose(R.mezcla(P, RGO, min(1, k*fuerza)), lugar=(x + dx*q, 0, z + dz*q))

# ============================================================================== FÍSICOS
GOLPES['Uno_dos'] = Q30(19, 27, 36)
def _jab(z=.22, y=1.32): return con(GU, raiz=(0, 0, z), girar=(0, -34, 0), cad=(0, -.080, .06), cadg=(6, 0, 0), pecho=(8, -10, 0), cab=(6, 36, 0), cabp=(0, -.02, -.02), brazos=dict(D=mano((.04, y, z + 1.22), 'mundo', (-.04, .02, 1), (-.4, -1, .05), (1, -.35, -.1), 1.0), I=puno(-1, (.30, 1.44, .46))), piernas=pies(z, d=(.03, .34), td=2, ti=38), luz=dict(PunoD=1, BrazoD=1))
def _cruz(z=.30, y=1.30): return con(GU, raiz=(0, 0, z), girar=(0, 30, 0), cad=(0, -.095, .08), cadg=(8, 0, 0), pecho=(8, 16, 0), cab=(6, -40, 0), cabp=(0, -.02, -.02), brazos=dict(I=mano((-.02, y, z + 1.24), 'mundo', (.04, .02, 1), (.4, -1, .05), (-1, -.35, -.1), 1.0), D=puno(1, (.32, 1.46, .46))), piernas=pies(z, d=(.05, .32), td=4, ti=48, gi=4), luz=dict(PunoI=1, BrazoI=1))
def _codo(z=.44, y=.14): return con(GU, raiz=(0, 0, z), girar=(0, -60, 0), cad=(0, -.100, .06), cadg=(6, 0, 0), pecho=(6, -8, 0), cab=(4, 64, 0), brazos=dict(D=codo((.90, y, .42), (-.80, -.10, .60), n=(-.2, -.9, -.2), puno=1.0, est=1.12), I=puno(-1, (.34, 1.40, .42))), piernas=pies(z, d=(.02, .30), td=10, ti=40, gd=-40), luz=dict(CodoD=1, BrazoD=1))
@ataque('Uno_dos', 2.0)
def uno_dos(t):
    a, b, c = GOLPES['Uno_dos']; W1 = con(GU, raiz=(0, 0, -.04), girar=(0, -8, 0), cad=(.02, -.13, -.09), cadg=(-3, 0, 0), pecho=(-3, 30, 0), cab=(11, -12, 0), brazos=dict(D=codo((.66, -.60, -.30), (-.26, .56, .78), puno=1.0), I=puno(-1, (.32, 1.42, .46))), luz=dict(PunoD=1, BrazoD=1)); p = sec(t, (0, GU), (.40, W1), (a - .10, W1), (a, _jab(), 'a'), (a + .06, _jab()), (b - .10, con(_cruz(.26), girar=(0, 6, 0), pecho=(6, -6, 0), brazos=dict(I=puno(-1, (.32, 1.36, .40)), D=puno(1, (.34, 1.40, .60))))), (b, _cruz(), 'a'), (b + .06, _cruz()), (c - .11, con(_codo(.36), girar=(0, 10, 0), cab=(6, -4, 0), brazos=dict(D=codo((.90, -.20, .10), (-.30, .30, .90), puno=1.0)))), (c, _codo(), 'a'), (c + .10, _codo(.46)), (2.0, GU), atraso=.35)
    return con(p, fx=lambda e: une(recta(t, a, e, 'D'), recta(t, b, e, 'I', 4, 1.05), estela('ud2', t, c, 'FxArco', hu(e, 'BrazoD', (0, 0, 0)), hu(e, 'CodoD', (.10, 0, .05)), (1, 0, .3)), destello(0, t, a, (.03, 1.34, 1.42), .28), destello(1, t, b, (-.02, 1.32, 1.52), .32), destello(2, t, c, (.0, 1.34, 1.50), .42)))
def _r_ud(t):
    a, b, c = GOLPES['Uno_dos']
    if t < b: return [recibe(t, a, en_guardia(t), 1.66, .10, .7, .3)]
    if t < c: P = recibe(t, b, en_guardia(t), 1.76, .12, .85, .3); return [pose(P, cabeza=(P['cabeza'][0], P['cabeza'][1] - 40*pulso(t, b, b + .05, b + .12, b + .35), 0))]
    P = recibe(t, c, en_guardia(t), 1.88, .52, 1.0, .7); return [pose(P, cuerpo=(P['cuerpo'][0], P['cuerpo'][1] + 50*pulso(t, c, c + .06, c + .2, c + .6), P['cuerpo'][2]))]
RIVAL['Uno_dos'] = _r_ud; MARCAS['Uno_dos'] = [('abanico', ((0, 0, .1), (0, 0, 1), 1.75, 34), .10, GOLPES['Uno_dos'][0])]

GOLPES['Canillazo'] = Q30(28)
KICK = al(con(CANILLAZO, **SF), -51, 0, raiz=(0, 0, .42), piernas=dict(I=pie(-.10, 0, .44, talon=30, giro=-128), D=CANILLAZO['piernas']['D']))
CARGA_K = con(GU, raiz=(0, 0, .16), girar=(0, 12, 0), cad=(-.06, -.09, -.02), pecho=(6, 22, 0), cab=(8, -14, 0), piernas=dict(I=pie(-.10, 0, .16, talon=16, giro=-78), D=pie(.10, 0, -.10, talon=44, giro=10)), brazos=dict(D=codo((.72, -.30, .62), (-.10, .50, .86), puno=.9), I=puno(-1, (.34, 1.42, .46))))
ALZA_K = con(KICK, girar=(0, -22, 0), cab=(6, 24, 4), raiz=(0, 0, .32), piernas=dict(I=pie(-.10, 0, .36, talon=26, giro=-104), D=tijera((.62, .10, .78), (.30, -.62, -.72), (.3, -.7, .2), 'cuerpo', punta=26)), luz=dict(FiloD=1, CanillaD=1, RodillaD=1, MusloD=1))
SIGUE_K = con(al(KICK, -96, 0), raiz=(0, 0, .42), piernas=dict(I=pie(-.10, 0, .44, talon=30, giro=-160), D=tijera((.86, .26, .40), (.88, .16, .40), (.86, .2, .5), 'cuerpo', punta=26, est=1.08)))
@ataque('Canillazo', 2.2)
def canillazo(t):
    h, = GOLPES['Canillazo']; p = sec(t, (0, GU), (.42, CARGA_K, 'd'), (.62, CARGA_K), (h - .12, ALZA_K, 'a'), (h, KICK, 'a'), (h + .07, KICK), (h + .24, SIGUE_K, 'd'), (h + .62, con(GU, raiz=(0, 0, .22), piernas=pies(.22)), 'd'), (2.2, GU), atraso=.4)
    return con(p, fx=lambda e: une(estela('ca', t, h, 'FxArco', hu(e, 'Cadera', (0, .05, 0)), canilla_(e, 'D', .75, .10), (1, -.35, -.1), .10, .17), destello(0, t, h, (.10, 1.22, 1.42), .44)))
def _r_ca(t):
    h, = GOLPES['Canillazo']; P = recibe(t, h, en_guardia(t), 1.60, .22, 1.0, .5, 0, -.42); k = pulso(t, h, h + .05, h + .28, h + .7)*(t >= h); P = pose(P, cuerpo=(P['cuerpo'][0] + 26*k, P['cuerpo'][1], 34*k), cabeza=(0, 0, 18*k)); w = sube(t, h + .6, h + .9)
    return [pose(P, pierna_d=(P['pierna_d'][0]*(1 - w) - 34*w, 0, 4), rod_d=P['rod_d']*(1 - w) + 62*w, cad=(0, .03*abs(math.sin(9*t))*w, 0), brazo_d=(P['brazo_d'][0]*(1 - .5*w), 0, 10), cuerpo=(P['cuerpo'][0], P['cuerpo'][1], P['cuerpo'][2] + 7*w*math.sin(9*t)))]
RIVAL['Canillazo'] = _r_ca; MARCAS['Canillazo'] = [('abanico', ((0, 0, .1), (.25, 0, 1), 1.95, 62), .16, GOLPES['Canillazo'][0])]

GOLPES['Teep'] = Q30(24)
_teep = lambda z, est, up=.24, zc=0.0: con(TEEP, **SF, raiz=(0, 0, z), girar=(0, -10, 0), cab=(12, 10, 0), cad=(-.03, .02, .04), piernas=dict(I=pie(-.05, 0, z - .03, talon=20, giro=-44), D=tijera((.06, up, .97), (.03, .12, .99), (.02, .98, .12), 'cuerpo', punta=-14, est=est)), brazos=dict(D=codo((.62, -.60, -.52), (.16, .20, .96), puno=1.0), I=mano((-.42, 1.36, .52), 'pecho', (.12, .84, .50), (.75, -.35, -.10), (-1, -1, 0), 1.0)), luz=dict(FiloD=1, CanillaD=1, RodillaD=1))
@ataque('Teep', 1.9)
def teep(t):
    h, = GOLPES['Teep']; K_ = con(_teep(.18, 1.0), cadg=(-6, 0, 0), pecho=(10, 0, 0), piernas=dict(I=pie(-.05, 0, .16, talon=6, giro=-34), D=tijera((.06, .62, .78), (0, -.86, .10), (0, -.10, 1), 'cuerpo', punta=-8))); E = _teep(.38, 1.22)
    return con(sec(t, (0, GU), (.46, K_, 'd'), (h - .10, K_), (h, E, 'a'), (h + .14, E), (h + .34, K_, 'd'), (1.9, GU), atraso=.4), fx=lambda e: une(destello(0, t, h, (.03, 1.12, 1.50), .42), {} if not h <= t < h + .24 else {'FxAnillo0': dict(p=(.03, 1.12, 1.46 + .3*(t - h)), g=(0, 0, 0), s=np.array([1, 1, .5])*(.12 + 2.9*(t - h)))}))
def _r_te(t):
    h, = GOLPES['Teep']
    if t < h: return [g_(t, 1.68)]
    P = pose(RGO, cuerpo=(34, 0, 0), cabeza=(20, 0, 0), brazo_d=(-104, 0, 16), brazo_i=(-104, 0, -16), pierna_d=(-52, 0, 6), pierna_i=(-46, 0, -6), rod_d=12, rod_i=10, piso=False); u = lim((t - h)/.55); y = .42*4*u*(1 - u)*.6 + .02; sen = pose(TIRADO, cuerpo=(-10, 0, 0), cabeza=(6, 10, 0), brazo_d=(24, 0, 24), brazo_i=(24, 0, -24), pierna_d=(-86, 0, 12), pierna_i=(-86, 0, -12), rod_d=8, rod_i=8, ojos=5, boca=5, piso=False)
    w = sube(t, h + .42, h + .60); return [pose(R.mezcla(R.mezcla(en_guardia(t), P, lim((t - h)/.05)), sen, w), lugar=(0, y*(1 - w) - .34*w, 1.72 + 2.35*(1 - (1 - lim((t - h)/.80))**2.2)), piso=False)]
RIVAL['Teep'] = _r_te; MARCAS['Teep'] = [('franja', ((0, 0, .25), (0, 0, 1), 2.1, .45), .10, GOLPES['Teep'][0])]

GOLPES['Rodillazo_volador'] = Q30(35)
@ataque('Rodillazo_volador', 2.8)
def rodillazo(t):
    h, = GOLPES['Rodillazo_volador']; z = float(ks(t, (0, 0), (.46, -.10), (.72, .42, 'a'), (h, 2.98, 'l'), (1.40, 3.20, 'd'), (1.95, 3.20), (2.30, 1.50, 's'), (2.62, 0, 's'))); y = .60*max(0.0, 1 - ((t - .98)/.40)**2) + .46*max(0.0, 1 - ((t - 2.30)/.22)**2); w = lambda P, **k: con(P, **{**SF, **k})
    ag = con(GU, cad=(0, -.24, -.08), pecho=(18, 0, 0), cab=(20, 6, 0), brazos=dict(D=codo((.56, -.60, -.56), (.20, -.40, .80), puno=1.0), I=codo((-.56, -.60, -.56), (-.20, -.40, .80), puno=1.0))); co = w(CORRE_V, cad=(0, -.04, .06)); vu = w(VOLADOR, raiz=(0, 0, 0), girar=(-4, 0, 0), cadg=(-26, -6, 0), panza=(12, 0, 0), pecho=(18, 0, 0), cab=(6, 0, 0), piernas=dict(I=tijera((-.02, .20, .98), (.02, -.80, -.60), (.0, -.95, .10), 'cuerpo', punta=24, est=1.20), D=VOLADOR['piernas']['D']), luz=dict(RodillaI=1, MusloI=1, CanillaI=1, FiloI=1)); ca = con(GU, cad=(0, -.26, 0), pecho=(18, 0, 0), cab=(18, 0, 0), piernas=pies(0, d=(.10, .20), i=(-.10, -.20), td=4, ti=36)); at = w(GU, piernas=dict(D=tijera((.10, -.70, .70), (0, -.80, -.55), en='cuerpo', punta=16), I=tijera((-.10, -.90, .30), (0, -.75, -.60), en='cuerpo', punta=16)))
    p = sec(t, (0, GU), (.44, ag, 'd'), (.56, ag), (.72, co, 'a'), (.93, vu, 'd'), (1.27, vu), (1.42, ca, 'a'), (1.82, con(GU)), (2.06, con(ca, cad=(0, -.12, 0))), (2.18, at), (2.42, at), (2.60, con(GU, cad=(0, -.12, 0))), (2.8, GU), atraso=.35); en_ = .44 < t < 1.40 or 2.08 < t < 2.54
    p = con(p, raiz=(0, y, z)); fu = dict(p['piernas'])
    for l in 'DI':
        if not isinstance(p['piernas'][l], list) or True: fu[l] = [(q, dict(f, p=(f['p'][0], f['p'][1] + (y if en_ else 0), f['p'][2] + z)) if f.get('en') == 'mundo' and 'p' in f else f) for q, f in (p['piernas'][l] if isinstance(p['piernas'][l], list) else [(1.0, p['piernas'].get(l))])]
    return con(p, piernas=fu, fx=lambda e: une(destello(0, t, h, (0, 1.36, 3.50), .52), {} if not .82 < t < h + .10 else F.rayas([(V(x, y + dy, z - .30), (0, -.05, -1), L*lim((t - .80)/.2), g) for x, dy, L, g in ((-.42, 1.7, 1.3, .030), (.40, 1.4, 1.5, .036), (-.30, .8, 1.1, .024), (.28, .5, .9, .020), (.05, 2.2, 1.2, .024))])))
CORRE_V = V_.correr(.05)
def _r_rv(t):
    h, = GOLPES['Rodillazo_volador']
    if t < h: k = sube(t, .75, .95); return [pose(R.mezcla(en_guardia(t), SUSTO, k), lugar=(0, 0, 3.75))]
    return [vuelo(t, h, .66, 1.05, 3.80, 2.2, vueltas=1.0)]
RIVAL['Rodillazo_volador'] = _r_rv; MARCAS['Rodillazo_volador'] = [('circulo', ((0, 0, 3.75), .95), .10, GOLPES['Rodillazo_volador'][0])]

GOLPES['Codo_giratorio'] = Q30(29)
def _gira_p(P, yaw): r = ((0 - yaw + 180) % 360) - 180; return con(P, girar=(0, yaw, 0), cab=(P['cab'][0], lim(r, -74, 74), P['cab'][2]))
@ataque('Codo_giratorio', 2.1)
def codo_giratorio(t):
    h, = GOLPES['Codo_giratorio']; pc = lambda a, b, lift=0: dict(D=pie(*a, talon=30, en='cuerpo'), I=pie(*b, talon=36, en='cuerpo')); S1 = con(GU, raiz=(0, 0, .34), cad=(0, -.10, 0), pecho=(6, 0, 0), brazos=dict(I=codo((-.96, .10, -.12), (.80, -.10, .58), n=(.2, -.9, -.2), puno=1.0, est=1.14), D=puno(1, (.32, 1.44, .46))), piernas=pc((.02, 0, .10), (-.04, 0, -.14)), luz=dict(CodoI=1, BrazoI=1)); S0_ = con(S1, raiz=(0, 0, .16), brazos=dict(I=codo((-.60, -.40, .64), (.60, .30, .70), puno=1.0), D=puno(1, (.32, 1.42, .50))), luz=dict(CodoI=1))
    yaw = float(ks(t, (0, 0), (.36, 26), (.58, -40, 'a'), (h - .10, -196, 'l'), (h, -270, 'l'), (h + .18, -322, 'd'), (h + .42, -360, 'd'))); G0 = con(GU, girar=(0, 0, 0), cab=(9, 0, 0)); p = sec(t, (0, G0), (.36, con(G0, cad=(0, -.09, 0), raiz=(0, 0, .06))), (.64, S0_), (h - .06, S1), (h + .12, S1), (h + .46, con(G0, raiz=(0, 0, .30), piernas=pies(.30)), 'd'), (2.1, G0), atraso=.3)
    p = _gira_p(p, yaw if t < h + .42 else 0.0); q = sube(t, 0, .2)*(1 - sube(t, h + .42, 2.05)); p = con(p, girar=(0, p['girar'][1] - 26*(1 - q), 0), cab=(p['cab'][0], p['cab'][1] + 24*(1 - q), p['cab'][2]))
    return con(p, fx=lambda e: une(estela('cg', t, h, 'FxArco', hu(e, 'Pecho', (0, .2, 0)), hu(e, 'CodoI', (-.14, 0, 0)), (-1, 0, -.2), .12, .17), destello(0, t, h, (.0, 1.38, 1.46), .42)))
def _r_cg(t):
    h, = GOLPES['Codo_giratorio']; P = recibe(t, h, pose(RG if t < .5 else en_guardia(t), brazo_d=(-20, 0, 8), brazo_i=(-20, 0, -8)) if .5 < t < h else en_guardia(t), 1.56, .55, 1.0, .5, 0, .30); k = pulso(t, h, h + .05, h + .3, h + .8)*(t >= h); w = sube(t, h + .5, h + .8); T_ = pose(MAREADO, brazo_d=(-150, 0, 6), codo_d=(-60, 0, 0), cuerpo=(12, 10*math.sin(5*t), 6), cabeza=(16, 0, 10*math.sin(4*t)), lugar=P['lugar']); P = pose(P, cuerpo=(P['cuerpo'][0], P['cuerpo'][1] - 80*k, -14*k)); return [R.mezcla(P, T_, w)]
RIVAL['Codo_giratorio'] = _r_cg; MARCAS['Codo_giratorio'] = [('circulo', ((0, 0, .25), 1.45), .12, GOLPES['Codo_giratorio'][0])]

GOLPES['Clinch'] = Q30(24, 37, 48, 59, 71)          # agarra, tres rodillazos, lo suelta
def _cl(z=.36, y=1.22, zz=.98, **k): return con(GU, **{**dict(raiz=(0, 0, z), girar=(0, 0, 0), cad=(0, -.05, .02), cadg=(4, 0, 0), pecho=(8, 0, 0), cab=(16, 0, 0), brazos=dict(D=mano((.16, y, zz), 'mundo', (-.60, -.10, .78), (-.8, -.30, -.6), (1, -.3, 0), .55, pulgar=.2), I=mano((-.16, y, zz), 'mundo', (.60, -.10, .78), (.8, -.30, -.6), (-1, -.3, 0), .55, pulgar=.2)), piernas=pies(z, d=(.0, .06), i=(-.02, -.26), gd=6, gi=-20)), **k})
def _rod(l, z=.36):
    P = _cl(z, 1.10, .90, cad=(0, .04, .10), cadg=(-20, 0, 0), panza=(10, 0, 0), pecho=(16, 0, 0), cab=(18, 0, 0)); s = 1 if l == 'D' else -1; o = 'I' if l == 'D' else 'D'; return con(P, piernas={l: tijera((s*.0, .40, .92), (s*.02, -.90, -.42), (0, -.95, .10), 'cuerpo', punta=24, est=1.08), o: pie(-s*.06, 0, z + .02, talon=34, giro=-s*20)}, luz={'Rodilla' + l: 1, 'Muslo' + l: 1})
@ataque('Clinch', 3.2)
def clinch(t):
    a, k1, k2, k3, s_ = GOLPES['Clinch']; AB = con(GU, raiz=(0, 0, .10), girar=(0, 0, 0), cad=(0, -.08, 0), pecho=(4, 0, 0), cab=(12, 0, 0), brazos=dict(D=codo((.84, .02, .54), (.02, .30, .95), n=(-1, -.2, .1), puno=.10), I=codo((-.84, .02, .54), (-.02, .30, .95), n=(1, -.2, .1), puno=.10)), boca=10); TI = con(_cl(.30, 1.30, 1.02), girar=(0, 40, 0), pecho=(4, 30, 0), cab=(8, -50, 0), brazos=dict(D=mano((.86, 1.16, .86), 'mundo', (.7, -.1, .7), (.3, 0, .9), (0, -1, 0), .1), I=mano((.40, 1.20, 1.06), 'mundo', (.8, 0, .6), (.6, 0, .8), (-.6, -1, 0), .1)))
    p = sec(t, (0, GU), (.42, AB, 'd'), (a - .10, AB), (a, _cl(.30, 1.34, 1.30), 'a'), (a + .16, _cl(), 'd'), (k1 - .13, _cl(cad=(0, -.10, -.04))), (k1, _rod('D'), 'a'), (k1 + .05, _rod('D')), (k2 - .13, _cl(cad=(0, -.10, -.04))), (k2, _rod('I'), 'a'), (k2 + .05, _rod('I')), (k3 - .13, _cl(cad=(0, -.12, -.06))), (k3, _rod('D'), 'a'), (k3 + .08, _rod('D')), (s_ - .10, _cl(.34, 1.24, .96)), (s_, TI, 'a'), (s_ + .14, TI), (3.2, GU), atraso=.3)
    return con(p, fx=lambda e: une(*[destello(i, t, k, (0, 1.00, 1.12), .34) for i, k in enumerate((k1, k2, k3))]))
def _r_cl(t):
    a, k1, k2, k3, s_ = GOLPES['Clinch']; A = pose(SUSTO, cuerpo=(50, 0, 0), cabeza=(26, 0, 0), brazo_d=(-30, 0, 14), brazo_i=(-30, 0, -14), codo_d=(-40, 0, 0), codo_i=(-40, 0, 0), pierna_d=(20, 0, 4), pierna_i=(6, 0, -4), rod_d=14, rod_i=20, ojos=5, boca=5)
    if t < a: return [g_(t, 1.72)]
    if t < s_: k = sube(t, a, a + .16); q = max(campana(t, x + .04, .13) for x in (k1, k2, k3)); P = R.mezcla(en_guardia(t), A, k); return [pose(P, lugar=(0, .17*q, 1.72 - .28*k + .05*q), cuerpo=(P['cuerpo'][0] + 16*q, 0, 0), pierna_d=(P['pierna_d'][0] - 40*q, 0, 4), pierna_i=(P['pierna_i'][0] - 34*q, 0, -4), piso=q < .02)]
    P = vuelo(t, s_, .50, .35, 1.44, .55, dx=1.55, vueltas=0, desde=A); return [P]
RIVAL['Clinch'] = _r_cl; MARCAS['Clinch'] = [('franja', ((0, 0, .2), (0, 0, 1), 1.75, .50), .10, GOLPES['Clinch'][0])]

GOLPES['Barrida'] = Q30(34)
@ataque('Barrida', 2.3)
def barrida(t):
    h, = GOLPES['Barrida']; B0 = con(GU, girar=(0, 0, 0), cab=(9, 0, 0)); L_ = lambda e: con(B0, cad=(-.06, -.40, 0), cadg=(18, 0, -12), pecho=(16, 0, -6), cab=(14, 0, 6), piernas=dict(I=pie(.16, 0, .12, talon=52, giro=-40, en='cuerpo'), D=tijera((.90, -.30, .30), (.95, -.30, .06), (.8, .30, .50), 'cuerpo', punta=10, est=e)), brazos=dict(I=mano((-.42, .10, .36), 'cuerpo', (-.4, -.35, .8), (0, -1, 0), (-1, .2, 0), .05), D=codo((.70, .10, -.60), (.40, .50, .70), puno=.9)), luz=dict(FiloD=1, CanillaD=1)); yaw = float(ks(t, (0, 0), (.52, 44, 'd'), (.80, 52), (h, -88, 'a'), (h + .16, -214, 'l'), (h + .42, -360, 'd')))
    p = sec(t, (0, B0), (.56, con(L_(.9), piernas=dict(I=pie(.10, 0, .10, talon=44, giro=-30, en='cuerpo'), D=pie(.20, 0, -.16, talon=50, giro=20, en='cuerpo'))), 'd'), (.80, L_(.98)), (h, L_(1.16)), (h + .28, L_(1.08)), (h + .52, con(B0, cad=(0, -.22, 0)), 'd'), (2.3, B0), atraso=.3); p = _gira_p(p, yaw if t < h + .42 else 0.0); q = sube(t, 0, .2)*(1 - sube(t, h + .5, 2.25)); p = con(p, girar=(0, p['girar'][1] - 26*(1 - q), 0), cab=(p['cab'][0], p['cab'][1] + 24*(1 - q), p['cab'][2]))
    return con(p, fx=lambda e: une(estela('ba', t, h, 'FxArco', hu(e, 'MusloD'), hu(e, 'PieD', (0, .04, .12)), (1, -.02, -.3), .16, .30), destello(0, t, h, (.0, .20, 1.36), .34)))
def _r_ba(t):
    h, = GOLPES['Barrida']
    if t < h: return [g_(t, 1.50)]
    P = vuelo(t, h, .44, .42, 1.50, .55, vueltas=0, final=-88); return [pose(P, brazo_d=(-150, 0, 30), brazo_i=(-150, 0, -30)) if t < h + .3 else P]
RIVAL['Barrida'] = _r_ba; MARCAS['Barrida'] = [('circulo', ((0, 0, 0), 1.90), .12, GOLPES['Barrida'][0])]

GOLPES['Contragolpe'] = Q30(42); T_TRAMPA = Q30(36)[0]          # cuándo le pegan y cuándo contesta
@ataque('Contragolpe', 2.8)
def contragolpe(t):
    h, = GOLPES['Contragolpe']; b = T_TRAMPA; QT = con(RE, corona=None, cab=(2, 0, 0), pecho=(-4, 0, 0), paz=1.0, brazos=dict(D=codo((.46, -.86, .06), (.14, -.86, .46), n=(-.75, 0, .65), puno=.35), I=codo((-.46, -.86, .06), (-.14, -.86, .46), n=(.75, 0, .65), puno=.35))); ES = con(QT, raiz=(-.16, 0, .06), cad=(-.12, -.16, 0), cadg=(4, -10, 14), pecho=(8, -20, 16), cab=(6, 26, 4), paz=0.0, piernas=pies(.06, x=-.10, d=(.10, .16), i=(-.14, -.14)), **{**FIERO, 'parp': (.20, .20), 'pup': (.22, 1.1)}); CO = con(_codo(.40, .42), raiz=(-.10, .04, .40), cadg=(0, 0, 0), cab=(-4, 62, 0), brazos=dict(D=codo((.82, .52, .42), (-.62, .10, .78), n=(-.2, -.9, -.2), puno=1.0, est=1.18)), boca=14); p = sec(t, (0, GU), (.45, QT, 'd'), (b - .07, QT), (b + .02, ES, 'a'), (h - .10, ES), (h, CO, 'a'), (h + .16, CO), (h + .55, con(GU, raiz=(0, 0, .16), piernas=pies(.16)), 'd'), (2.8, GU), atraso=.25)
    return con(respira(p, t, 1.8, pulso(t, .4, .6, 1.0, 1.1)), fx=lambda e: une(estela('ct', t, h, 'FxArco', hu(e, 'BrazoD'), hu(e, 'CodoD', (.10, .05, .05)), (.6, -1, 0), .09, .18), destello(0, t, h, (.02, 1.34, 1.14), .50)))
def _r_ct(t):
    h, = GOLPES['Contragolpe']; b = T_TRAMPA; PU = pose(RG, cuerpo=(26, 34, 0), cabeza=(-8, -30, 0), brazo_i=(-96, 0, 4), codo_i=(-4, 0, 0), brazo_d=(-30, 0, 12), pierna_i=(-40, 0, -4), rod_i=30, ojos=2, boca=2); FE = pose(RG, ojos=4, boca=1)
    if t < b - .20: k = sube(t, .55, .75); return [pose(R.mezcla(en_guardia(t), FE, k), lugar=(0, 0, 1.95 - .10*sube(t, .7, .95)))]
    if t < h: return [pose(claves(t, (b - .20, pose(FE, cuerpo=(-6, -34, 0), brazo_i=(20, 0, -20), codo_i=(-90, 0, 0))), (b, PU, 'a'), (h, pose(PU, ojos=1, boca=5))), lugar=(0, 0, float(ks(t, (b - .20, 1.85), (b, 1.46, 'a')))))]
    P = recibe(t, h, PU, 1.46, .50, 1.0, .4, 0, .10); P = pose(P, cabeza=(-40*pulso(t, h, h + .05, h + .25, h + .6), 0, 0), cuerpo=(P['cuerpo'][0]*(1 - .45*pulso(t, h, h + .05, h + .3, h + .7)), 0, 0)); w = sube(t, h + .45, h + .8); return [R.mezcla(P, pose(mareado(t), lugar=P['lugar'], ojos=5, boca=3), w)]
RIVAL['Contragolpe'] = _r_ct; MARCAS['Contragolpe'] = [('oro', ((0, 0, 0), 1.05), .45, T_TRAMPA)]

# ============================================================================== MÁGICOS
def _ola(t, a, dt=.07, orden=('Panza', 'Pecho', 'BrazoD', 'BrazoI', 'CodoD', 'CodoI', 'PunoD', 'PunoI', 'Cara', 'MusloD', 'MusloI', 'Cola')):
    """Los tatuajes se encienden de a poco, desde la panza hacia afuera."""
    return {n: 1.0 if t >= a + dt*i else 0.0 for i, n in enumerate(orden)}
INH = con(GU, girar=(0, -30, 0), cad=(0, -.15, -.08), cadg=(4, -8, 0), pecho=(-12, -24, 0), cab=(-4, 58, 0), brazos=dict(D=mano((.30, .98, -.02), 'cuerpo', (.1, -.2, 1), (-1, .2, 0), (1, .2, -.6), .15, pulgar=.1), I=mano((.02, 1.00, .30), 'cuerpo', (.6, -.1, -.2), (.3, .2, -1), (-1, -.4, .3), .15, pulgar=.1)), piernas=pies(0, d=(.05, .24), i=(-.08, -.26), td=2, ti=22), boca=4)
RUG_ = al(con(RUGIDO, **SF), 0, 0, piernas=pies(0, d=(.05, .36), i=(-.07, -.34), td=0, ti=32), cad=(0, -.13, .10)); RUGB = al(con(RUGIDO_BAJO, **SF), 0, 0, piernas=dict(D=pie(.10, 0, .400, giro=6, rod=(.34, 0)), I=pie(-.08, 0, -.380, talon=54, giro=-22, rod=(.40, 0))))
GOLPES['Rayo_alto'] = Q30(28, 39); V_RA = 9.0
def _cabeza_luz(t, h, z0, v, y, s, fin, dy=0.0, late=0.0):
    if not h <= t < fin: return {}
    u = t - h; k = float(ks(u, (0, .25), (.10, 1.0, 'd')))*(1 - sube(t, fin - .12, fin)); return dict(FxRugido=dict(p=(0, y + dy*u, z0 + v*u), g=(3*math.sin(20*u), 4*math.sin(16*u), 6*math.sin(24*u)), s=max(.002, s*k*(1 + .05*math.sin(40*u)))))
def _motas(t, a, b, c, r=.8, n=8, s=.07):
    """Trazos de sus tatuajes que se juntan en la boca antes de rugir."""
    if not a < t < b: return {}
    u = (t - a)/(b - a); return F.rosas([((c[0] + r*(1 - u)*math.cos(2.4*i + 5*u), c[1] + r*(1 - u)*math.sin(2.4*i + 5*u)*.8, c[2] + .25*math.sin(i)*(1 - u)), max(.002, s*(.4 + .6*u)*math.sin(math.pi*min(1, u*1.05)))) for i in range(n)], (0, 0))
@ataque('Rayo_alto', 2.4)
def rugido_alto(t):
    h, _ = GOLPES['Rayo_alto']; p = sec(t, (0, GU), (.46, INH, 'd'), (h - .10, con(INH, cad=(0, -.18, -.12), pecho=(-16, -26, 0))), (h, RUG_, 'a'), (h + .42, RUG_), (h + .62, con(RUG_, boca=8, pecho=(2, 0, 0))), (2.4, GU), atraso=.4); k = pulso(t, h, h + .03, h + .36, h + .5)
    p = suma(p, raiz=(0, 0, -.10*k), cab=(0, 0, 2.4*math.sin(70*t)*k)); return con(p, luz={**_ola(t, .24, .05), **({} if t < h + .75 else {'todo': 0.0, **{n: 0.0 for n in _ola(0, 9)}})}, fx=une(_cabeza_luz(t, h, 1.05, V_RA, 1.26, .46, h + .72), _motas(t, .30, h, (0, 1.30, .72))))
def _r_ra(t):
    h, b = GOLPES['Rayo_alto']
    if t < b: k = sube(t, h - .1, h + .1); return [pose(R.mezcla(en_guardia(t), SUSTO, k), lugar=(0, 0, 4.35))]
    P = vuelo(t, b, .55, .55, 4.35, .90, vueltas=0); q = sube(t, b, b + .1); return [pose(P, tinte=(1 - .62*q, 1 - .66*q, 1 - .68*q))]
RIVAL['Rayo_alto'] = _r_ra; MARCAS['Rayo_alto'] = [('franja', ((0, 0, .4), (0, 0, 1), 8.6, .45), .10, GOLPES['Rayo_alto'][0])]

GOLPES['Rayo_bajo'] = Q30(30, 53); V_RB = 7.0
@ataque('Rayo_bajo', 2.7)
def rugido_bajo(t):
    h = GOLPES['Rayo_bajo'][0]; IB = con(INH, cad=(0, -.32, -.06), pecho=(4, -24, 0), cab=(2, 56, 0)); p = sec(t, (0, GU), (.52, IB, 'd'), (h - .10, IB), (h, RUGB, 'a'), (h + .50, RUGB), (h + .72, con(RUGB, boca=8)), (2.7, GU), atraso=.4); k = pulso(t, h, h + .03, h + .42, h + .6); p = suma(p, raiz=(0, 0, -.08*k), cab=(0, 0, 2.4*math.sin(70*t)*k))
    return con(p, luz={**_ola(t, .28, .05), **({} if t < h + .85 else {'todo': 0.0, **{n: 0.0 for n in _ola(0, 9)}})}, fx=une(_cabeza_luz(t, h, 1.20, V_RB, .52, .44, h + .95), _motas(t, .34, h, (0, .92, .86)), *[llama(i, t, h + (.50 + .62*i)/V_RB, 2.62, ((.20, -.16, .06)[i % 3]*(1 if i % 2 else -1), 0, 1.70 + .62*i), .40 + .06*(i % 3)) for i in range(9)]))
def _r_rb(t):
    h, b = GOLPES['Rayo_bajo']; j0, j1 = h + .26, h + .72; AG = pose(RG, cuerpo=(22, 0, 0), pierna_d=(-64, 0, 6), pierna_i=(-60, 0, -6), rod_d=96, rod_i=92, planta_d=-30, planta_i=-30, brazo_d=(20, 0, 20), brazo_i=(20, 0, -20), ojos=1, boca=4); SA = pose(RG, cuerpo=(12, 0, 0), pierna_d=(-86, 0, 10), pierna_i=(-80, 0, -10), rod_d=104, rod_i=100, brazo_d=(-140, 0, 30), brazo_i=(-140, 0, -30), ojos=4, boca=1, piso=False); z = 4.1
    if t < j0: return [pose(claves(t, (0, en_guardia(t)), (h - .05, en_guardia(t)), (j0 - .06, AG)), lugar=(0, 0, z))]
    if t < j1: u = (t - j0)/(j1 - j0); return [pose(claves(t, (j0, AG), (j0 + .10, SA), (j1, pose(SA, pierna_d=(-20, 0, 6), pierna_i=(-20, 0, -6), rod_d=20, rod_i=20))), lugar=(0, 1.30*4*u*(1 - u), z), piso=False)]
    s = abs(math.sin(10.5*(t - j1))); l = math.sin(10.5*(t - j1)) > 0; w = sube(t, 2.35, 2.65); P = pose(SUSTO, cuerpo=(4, 12*math.sin(5*t), 0), pierna_d=(-70 if l else -4, 0, 6), rod_d=100 if l else 6, pierna_i=(-4 if l else -70, 0, -6), rod_i=6 if l else 100, brazo_d=(-150, 0, 26 + 20*s), brazo_i=(-150, 0, -26 - 20*s), ojos=1, boca=5, piso=False); return [pose(R.mezcla(P, en_guardia(t), w), lugar=(.10*math.sin(3*(t - j1)), .15*s*(1 - w), z + .30*(t - j1)), piso=False if w < .5 else True)]
RIVAL['Rayo_bajo'] = _r_rb; MARCAS['Rayo_bajo'] = [('franja', ((0, 0, .4), (0, 0, 1), 8.6, .60), .10, GOLPES['Rayo_bajo'][0])]

GOLPES['Gancho_de_trueno'] = Q30(27)
@ataque('Gancho_de_trueno', 2.6)
def gancho_de_luna(t):
    h, = GOLPES['Gancho_de_trueno']; AG = con(GU, raiz=(0, 0, .16), girar=(0, -46, 0), cad=(0, -.36, 0), cadg=(16, 0, 0), pecho=(14, -26, 10), cab=(8, 66, 0), brazos=dict(D=mano((.52, .52, .10), 'cuerpo', (.1, -.7, .7), (-.6, .2, .3), (1, .2, -.5), 1.0), I=puno(-1, (.32, 1.36, .44))), piernas=pies(.16, d=(.08, .20), i=(-.10, -.22), td=20, ti=46), luz=dict(PunoD=1, BrazoD=1, CodoD=1)); SU = con(al(con(GANCHO, **SF), -18, 0), raiz=(0, 0, 0), cab=(-14, 16, 2), luz=dict(PunoD=1, BrazoD=1, CodoD=1, Pecho=1, Panza=1)); CO = con(SU, cad=(0, -.02, .04), pecho=(-2, 0, 6), brazos=dict(D=mano((.02, .88, .88), 'cuerpo', (0, .90, .35), (0, .2, -1), (1, -.4, 0), 1.0))); CA = con(GU, cad=(0, -.24, 0), pecho=(16, 0, 0), cab=(16, 20, 0))
    y = .86*max(0.0, 1 - ((t - 1.24)/.40)**2) if t > .84 else 0.0; z = float(ks(t, (0, 0), (.45, .16), (h, .38, 'a'), (1.30, .56), (1.70, .50), (2.4, 0))); p = sec(t, (0, GU), (.48, AG, 'd'), (h - .11, AG), (h, CO, 'a'), (h + .15, SU, 'd'), (1.46, SU), (1.66, CA, 'a'), (1.84, CA), (2.6, GU), atraso=.35); p = con(p, raiz=(0, y, z)); fu = {l: [(q, dict(f, p=(f['p'][0], f['p'][1] + y, f['p'][2] + z)) if f.get('en') == 'mundo' and 'p' in f and t > h + .15 else f) for q, f in (p['piernas'][l] if isinstance(p['piernas'][l], list) else [(1.0, p['piernas'][l])])] for l in 'DI'}
    def fx(e):
        o = destello(0, t, h, (.02, 1.14, 1.24), .50); q = puno_(e, 'D')
        if h - .05 <= t < 1.62:
            if t <= h + .24: MEM['gl'] = q
            q = MEM.get('gl', q); u = sube(t, h - .05, h + .12); c = np.array([.0, 1.62, .44]); a = F.arco_en('FxLuna', c, q, (0, -.2, 1)); a['FxLuna']['s'] = max(.002, a['FxLuna']['s']*(1 - sube(t, 1.44, 1.62))*u); o.update(a)
        return o
    return con(p, piernas=fu, fx=fx)
def _r_gl(t):
    h, = GOLPES['Gancho_de_trueno']; return [g_(t, 1.52)] if t < h else [vuelo(t, h, .98, 1.75, 1.55, 1.15, vueltas=1.0)]
RIVAL['Gancho_de_trueno'] = _r_gl; MARCAS['Gancho_de_trueno'] = [('circulo', ((0, 0, .95), 1.10), .10, GOLPES['Gancho_de_trueno'][0])]

GOLPES['Ocho_armas'] = Q30(24, 50)
_ram = con(RAM, **SF, luz=dict(todo=1.0)); _ram = con(_ram, cab=(10, 10, 5), girar=(0, -10, 0)); _pisa_ = con(GU, girar=(0, -10, 0), cad=(0, -.24, .02), cadg=(10, 0, 0), pecho=(16, 0, 0), cab=(12, 8, 0), brazos=dict(D=codo((.62, -.74, .24), (-.10, -.78, .62), puno=1.0), I=codo((-.62, -.74, .24), (.10, -.78, .62), puno=1.0)), piernas=pies(0, d=(.10, .22), i=(-.12, -.14), td=0, ti=20), boca=14, luz=dict(todo=1.0))
@ataque('Ocho_armas', 2.8)
def ocho_armas(t):
    a, b = GOLPES['Ocho_armas']; M_ = espejada(_ram); p = sec(t, (0, GU), (.40, _ram, 'd'), (a - .10, con(_ram, cad=(-.09, .05, 0))), (a, _pisa_, 'a'), (a + .16, _pisa_), (b - .36, M_, 'd'), (b - .10, con(M_, cad=(.09, .05, 0))), (b, espejada(_pisa_), 'a'), (b + .22, espejada(_pisa_)), (2.8, GU), atraso=.35); o = {}
    for h, g0 in ((a, 0.0), (b, 22.5)):
        if h <= t < h + .46:
            u = t - h; k = float(ks(u, (0, .15), (.05, 1.12, 'd'), (.12, 1.0), (.26, 1.0), (.46, .0, 'a')))
            for j in range(8): g = 45*j + g0; r = math.radians(g); o[f'FxLanza{j}'] = dict(p=(.52*math.sin(r), -.02, .52*math.cos(r)), g=(0, g, 0), s=(max(.002, 1.5*k), max(.002, 1.7*k), 3.05*max(.05, min(1, u/.05))))
    return con(p, fx=o)
def _r_oa(t):
    a, b = GOLPES['Ocho_armas']; g = math.radians(22.5); L_ = (2.2*math.sin(g), 0, 2.2*math.cos(g))
    if t < b: k = pulso(t, a, a + .06, a + .25, a + .4)*(t >= a); w = pulso(t, a + .4, a + .55, b - .25, b - .1); return [pose(R.mezcla(R.mezcla(en_guardia(t), SUSTO, k), pose(RQ, brazo_d=(-100, 0, 8), codo_d=(-70, 0, 0), cabeza=(6, 0, 0), ojos=4, boca=1), w), lugar=L_, mira=180 + 22.5)]
    P = vuelo(t, b, .70, 1.05, L_[2], .85, dx=.35, x0=L_[0], vueltas=0); return [pose(P, mira=180 + 22.5)]
RIVAL['Ocho_armas'] = _r_oa; MARCAS['Ocho_armas'] = [('rayos', ((0, 0, 0), 0.0, .45, 3.6, .26), .08, GOLPES['Ocho_armas'][0]), ('rayos', ((0, 0, 0), 22.5, .45, 3.6, .26), GOLPES['Ocho_armas'][0] + .12, GOLPES['Ocho_armas'][1])]

GOLPES['Cien_patadas'] = tuple((41 + 5*i)/30 for i in range(8)) + Q30(98)
_CP = [(-.24, 1.06), (.22, 1.44), (.02, .70), (.34, 1.14), (-.28, 1.48), (.06, 1.26), (.30, .78), (-.10, 1.12)]          # adónde va cada una: de lado a lado y de abajo arriba, sin orden
@ataque('Cien_patadas', 4.3)
def cien_patadas(t):
    """Sube una rodilla y no la baja más: ocho patadas en poco más de un segundo, a donde caigan. La novena la carga, y te saca volando."""
    G = GOLPES['Cien_patadas']; cu = lambda v: uni(np.array(v, float)); YW = -26; lo = lambda v: tuple(np.array([[math.cos(math.radians(-YW)), 0, math.sin(math.radians(-YW))], [0, 1, 0], [-math.sin(math.radians(-YW)), 0, math.cos(math.radians(-YW))]]) @ np.asarray(v, float)); B0 = con(_teep(.10, 1.0), girar=(0, YW, 0), cab=(8, 26, 0), piernas=dict(I=pie(-.06, 0, .04, giro=-62, talon=10), D=tijera(lo((.06, .42, .90)), lo((.10, -.62, -.62)), lo((.02, .30, .95)), 'cuerpo', punta=-10)), brazos=dict(D=codo((.62, -.70, -.30), (.0, -.10, .98), puno=1.0), I=puno(-1, (.30, 1.46, .44))), luz=dict(CanillaD=1, FiloD=1, RodillaD=1, MusloD=1))
    def pat(i):
        x, y = _CP[i]; d = cu((x - .06, y - .98, 1.10)); return con(B0, cadg=(-18 - 8*(y > 1.3), 0, 5*(-1)**i), pecho=(4 + 6*(y < .9), -10 + 8*(i % 2), 4*(-1)**i), piernas=dict(I=pie(-.06, 0, .04, giro=-62, talon=10 + 14*(i % 2)), D=tijera(lo(d), lo(cu(d + (0, .03, 0))), lo((.02, .97, .24)), 'cuerpo', punta=-14, est=1.12)))
    K_ = [(0, GU), (.46, CARGA_K, 'd'), (.80, CARGA_K), (G[0] - .20, B0, 'd')]
    for i, h in enumerate(G[:8]): K_ += [(h - .067, B0), (h, pat(i), 'a'), (h + .034, pat(i))]
    h = G[8]; p = sec(t, *K_, (G[7] + .14, B0), (G[7] + .34, CARGA_K, 'd'), (h - .24, con(CARGA_K, cad=(-.05, -.24, -.06))), (h - .12, ALZA_K, 'a'), (h, KICK, 'a'), (h + .09, KICK), (h + .26, SIGUE_K, 'd'), (h + .62, con(GU, raiz=(0, 0, .22), piernas=pies(.22)), 'd'), (4.3, GU), atraso=.25); j = pulso(t, G[0] - .1, G[0], G[7], G[7] + .1); return suma(p, cad=(.010*math.sin(74*t)*j, .012*math.sin(61*t)*j, 0))
def _r_cp(t):
    G = GOLPES['Cien_patadas']; z, x = 1.62, 0.0; P = R.mezcla(en_guardia(t), SUSTO, sube(t, .9, 1.1))
    for i, h in enumerate(G[:8]):
        if t >= h: k = pulso(t, h, h + .034, h + .07, h + .20); s = -1 if _CP[i][0] < .05 else 1; P = pose(R.mezcla(MAREADO, RGO, .35 + .65*k), cuerpo=(-14 - 14*k*(_CP[i][1] > 1.2) + 26*k*(_CP[i][1] < .9), 26*s*k, 12*s*k), cabeza=(-16*k, 22*s*k, 10*s*k)); x = .07*s*k; z = 1.62 + .012*(i + 1)
    if t < G[8]: return [pose(P, lugar=(x, 0, z))]
    return [vuelo(t, G[8], .78, 1.15, z, 2.7, dx=-.7, vueltas=1.0)]
RIVAL['Cien_patadas'] = _r_cp; MARCAS['Cien_patadas'] = [('abanico', ((0, 0, 0), (0, 0, 1), 2.7, 42), 0.0, GOLPES['Cien_patadas'][0]), ('abanico', ((0, 0, 0), (0, 0, 1), 2.7, 42), GOLPES['Cien_patadas'][7] + .10, GOLPES['Cien_patadas'][8])]

GOLPES['Paso_del_rayo'] = tuple((39 + 9*i)/30 for i in range(4)) + Q30(81); C_PR = np.array([0, 0, 2.9])
_PR = (((0, 0, 1.46), 0), ((0, 0, 3.98), 180), ((-1.36, 0, 2.9), 90), ((1.42, 0, 2.9), -90), ((0, 0, 1.96), 0))          # dónde aparece y hacia dónde mira: adelante, atrás, a un lado, al otro, y desde arriba
@ataque('Paso_del_rayo', 3.9)
def paso_del_rayo(t):
    """Se agacha, y ya no está. Aparece adelante, atrás, a un lado y al otro, un arma distinta cada vez; la última te cae de rodilla desde arriba."""
    G = GOLPES['Paso_del_rayo']; AG_ = con(GU, girar=(0, -20, 0), cad=(0, -.34, .04), cadg=(22, 0, 0), panza=(8, 0, 0), pecho=(18, -8, 0), cab=(-8, 30, 0), brazos=dict(D=codo((.50, -.66, -.52), (.10, -.50, .86), puno=1.0), I=mano((-.12, .62, .72), 'cuerpo', (.2, -.5, .8), (0, -1, 0), (-1, .1, -.2), .55)), piernas=pies(0, d=(.12, .30), i=(-.14, -.34), td=6, ti=44), luz=dict(todo=1.0)); w = lambda P, z=0.0, **k: con(P, **{**SF, 'raiz': (0, 0, z), 'luz': dict(todo=1.0), **k})
    tp = con(_teep(.10, 1.12), luz=dict(todo=1.0)); cae = w(VOLADOR, girar=(16, 0, 0), cadg=(-26, -6, 0), panza=(12, 0, 0), pecho=(22, 0, 0), cab=(20, 0, 0), brazos=dict(D=codo((.50, .60, .50), (.10, .40, .90), puno=1.0), I=codo((-.50, .60, .50), (-.10, .40, .90), puno=1.0)), piernas=dict(I=tijera((-.02, .20, .98), (.02, -.80, -.60), (.0, -.95, .10), 'cuerpo', punta=24, est=1.15), D=VOLADOR['piernas']['D'])); pi = con(GU, cad=(0, -.30, .02), cadg=(16, 0, 0), pecho=(16, 0, 0), cab=(-4, 0, 0), piernas=pies(0, d=(.14, .20), i=(-.14, -.20), td=2, ti=30), luz=dict(todo=1.0), boca=10)
    POS = (con(_cruz(.0), luz=dict(todo=1.0)), con(_codo(.0), luz=dict(todo=1.0)), con(KICK, raiz=(0, 0, .02), piernas=dict(I=pie(-.10, 0, .04, talon=30, giro=-128), D=KICK['piernas']['D']), luz=dict(todo=1.0)), tp, cae); a0 = G[0] - .24
    if t < a0: p = sec(t, (0, GU), (.50, AG_, 'd'), (a0 - .04, con(AG_, cad=(0, -.39, .02)))); return suma(p, cad=(.012*math.sin(80*t)*sube(t, .5, .9), 0, 0))
    for k, h in enumerate(G):
        a, b = h - (.10 if k < 4 else .24), h + (.14 if k < 4 else .52)
        if a <= t < b:
            (x, _, z), g = _PR[k]; P = POS[k]; IN = con(mezcla(con(GU, luz=dict(todo=1.0)), P, .35), luz=dict(todo=1.0))
            if k < 4: return con(sec(t, (a, IN), (h - .01, P, 'a'), (b, P), atraso=.0), final=planta(x, z, g))
            return con(sec(t, (a, cae), (h, cae), (h + .10, pi, 'd'), (b, pi), atraso=.0), final=planta(x, z + .16*sube(t, h, h + .1), g, y=float(ks(t, (a, 2.55), (h, .42, 'a'), (h + .10, 0, 'l'))), cabeceo=float(ks(t, (a, 26), (h, 8), (h + .1, 0)))))
    e = G[4] + .60
    if t < e: k = next((i for i in range(4) if G[i] + .14 <= t < G[i + 1]), None); (x, _, z), g = _PR[4 if t > G[4] else 0 if k is None else k]; return con(GU, final=planta(x, z, g, s=.004), luz=dict(todo=1.0))          # entre un golpe y otro no está
    return sec(t, (e, con(pi, luz=dict(todo=1.0))), (e + .20, con(pi, luz=dict(todo=1.0))), (3.9, GU), atraso=.3)
def _r_pr(t):
    G = GOLPES['Paso_del_rayo']; x, z = 0.0, C_PR[2]; P = en_guardia(t); D_ = ((0, .22), (0, -.20), (.24, 0), (-.26, 0)); GI = (0, 170, -80, 75)
    if t < G[0]: k = sube(t, 1.02, 1.12); return [pose(R.mezcla(P, SUSTO, k), lugar=(0, 0, z), cabeza=(0, 50*math.sin(9*(t - 1.0))*k, 0))]
    for i, h in enumerate(G[:4]):
        if t >= h: q = 1 - (1 - lim((t - h)/.20))**2; x += D_[i][0]*q; z += D_[i][1]*q; k = pulso(t, h, h + .034, h + .12, h + .28); a = math.radians(180 - math.degrees(math.atan2(D_[i][0], D_[i][1]))); P = pose(R.mezcla(MAREADO, RGO, max(.25, k)), cuerpo=(-22*math.cos(a)*-1*k, 40*(-1)**i*k, 24*math.sin(a)*k), cabeza=(-12*k, 30*(-1)**i*k, 16*math.sin(a)*k))
    if t < G[4]: k = sube(t, G[4] - .24, G[4] - .1); return [pose(R.mezcla(P, SUSTO, k), lugar=(x, 0, z), cabeza=(-40*k, 0, 0))]
    h = G[4]; u = lim((t - h)/.10); P = R.mezcla(RGO, TIRADO, sube(t, h, h + .10)); r = max(0.0, t - h - .10); y = .16*4*lim(r/.30)*(1 - lim(r/.30)); return [pose(P, lugar=(x, y, z + .55*(1 - (1 - lim((t - h)/.5))**2)), girar=(-88*u, 0, 0), piso=False)]
RIVAL['Paso_del_rayo'] = _r_pr; MARCAS['Paso_del_rayo'] = [('circulo', (tuple(C_PR), 1.35), .20, GOLPES['Paso_del_rayo'][0]), ('circulo', (tuple(C_PR), 1.35), GOLPES['Paso_del_rayo'][0] + .10, GOLPES['Paso_del_rayo'][4])]

GOLPES['Wai_khru'] = Q30(42, 81)          # el jugador le pega al escudo; se levanta encendido
@ataque('Wai_khru', 3.7)
def wai_khru(t):
    b, h = GOLPES['Wai_khru']; W0 = con(RODI, pecho=(4, 0, 0), cab=(16, 0, 0), brazos=REZA(1.17, .54), paz=1.0); W1 = con(W0, cadg=(24, 0, 0), panza=(10, 0, 0), pecho=(22, 0, 0), cab=(58, 0, 0), brazos=REZA(1.28, .50)); LE = con(RE, corona=None, cad=(0, .02, 0), pecho=(-16, 0, 0), cab=(-8, 0, 0), brazos=dict(D=codo((.80, .10, .30), (.30, .80, .30), puno=1.0), I=codo((-.80, .10, .30), (-.30, .80, .30), puno=1.0)), **FIERO, boca=26, luz=dict(todo=1.0)); p = sec(t, (0, GU), (.50, W0, 'd'), (.86, W1), (1.10, W0), (1.44, W1), (1.68, W0), (2.02, W1), (2.32, W0), (h - .10, con(W0, cad=(0, -.40, 0), paz=0.0, **SERIO)), (h, LE, 'a'), (h + .32, LE), (3.7, GU), atraso=.4); w = pulso(t, .55, .85, h - .06, h + .02); L_ = _ola(t, .9, .14); L_ = {**L_, **({'todo': 1.0} if t >= h else {})}; o = {}
    if w > .02: o = F.rosas([((.98*math.sin(TAU*i/8 + 1.5*t), .28 + .22*(i % 2) + .62*sube(t, .6, 2.6) + .05*math.sin(3*t + i), .98*math.cos(TAU*i/8 + 1.5*t)), .21*w*(1 + .5*campana(t, b + .05, .12))) for i in range(8)], (0, 0)); [o.update({f'FxAnillo{k}': dict(p=(0, y_, 0), g=(90 + 14*math.sin(1.7*t + 2*k), 0, 14*math.cos(1.7*t + 2*k)), s=np.array([1, 1, .55])*max(.002, 1.02*w))}) for k, y_ in ((0, .62), (2, 1.02))]; [o[f'FxRos{i}'].update(g=(0, math.degrees(TAU*i/8 + 1.5*t), 0)) for i in range(8)]
    if h <= t < h + .40: u = (t - h)/.40; o['FxAnillo1'] = dict(p=(0, .10 + .5*u, 0), g=(90, 0, 0), s=np.array([1, 1, .6*(1 - u) + .02])*(.4 + 2.4*(1 - (1 - u)**2)))
    o.update(destello(0, t, b, (.05, 1.16, 1.02), .30)); return con(p, luz=L_, fx=o)
def _r_wk(t):
    b, h = GOLPES['Wai_khru']; PU = pose(RG, cuerpo=(26, 34, 0), cabeza=(-8, -30, 0), brazo_i=(-96, 0, 4), codo_i=(-4, 0, 0), pierna_i=(-40, 0, -4), rod_i=30, ojos=2, boca=2)
    if t < b - .22: return [g_(t, 1.95)]
    if t < b: return [pose(claves(t, (b - .22, pose(RG, cuerpo=(-6, -34, 0), brazo_i=(20, 0, -20), codo_i=(-90, 0, 0))), (b, PU, 'a')), lugar=(0, 0, float(ks(t, (b - .22, 1.95), (b, 1.66, 'a')))))]
    if t < h: P = recibe(t, b, en_guardia(t), 1.66, .40, 1.0, .4); k = pulso(t, b + .35, b + .5, h - .3, h - .1); return [pose(P, brazo_i=(P['brazo_i'][0]*(1 - k) - 60*k, 0, -10 - 30*k + 26*k*math.sin(30*t)), ojos=1 if k > .5 else P['ojos'], boca=5 if .3 < k else P['boca'])]
    return [pose(recibe(t, h, SUSTO, 2.06, 1.7, 1.0, .5), ojos=5 if t < h + .6 else 0, boca=5 if t < h + .6 else 3)]
RIVAL['Wai_khru'] = _r_wk; MARCAS['Wai_khru'] = [('oro', ((0, 0, 0), 1.10), .50, GOLPES['Wai_khru'][1])]

T_CUENTA = tuple((12 + 9*i)/30 for i in range(8)); GOLPES['Dragon_de_rayo'] = T_CUENTA + Q30(104, 170)          # se encienden las ocho armas, sale el dragón, y cae
ORDEN8 = (('PunoI', 'BrazoI'), ('PunoD', 'BrazoD'), ('CodoI',), ('CodoD',), ('RodillaI', 'MusloI'), ('RodillaD', 'MusloD'), ('CanillaI', 'FiloI'), ('CanillaD', 'FiloD'))
@ataque('Dragon_de_rayo', 6.8)
def dragon_de_rayo(t):
    """LA ULTI. Enciende sus ocho armas una por una, junta toda la corriente al costado y la suelta con las dos palmas: sale un dragón de rayo que barre el camino, sube y cae."""
    h = GOLPES['Dragon_de_rayo'][8]; PL = con(GU, girar=(0, 0, 0), cad=(0, -.12, 0), pecho=(2, 0, 0), cab=(10, 0, 0), piernas=pies(0, d=(.16, .12), i=(-.16, -.08), td=0, ti=4, gd=20, gi=-20)); br = lambda a, b: dict(D=codo((.62, -.62 + .4*a, .30), (.02, -.10 + .9*a, .92), puno=1.0), I=codo((-.62, -.62 + .4*b, .30), (-.02, -.10 + .9*b, .92), puno=1.0)); K_ = [(0, GU), (.30, con(PL, brazos=br(0, 0)), 'd')]
    for i, c in enumerate(T_CUENTA): s = -1 if i % 2 == 0 else 1; K_ += [(c, con(PL, cad=(s*.03, -.12 - .012*i, 0), cadg=(0, 0, s*2.5), pecho=(2 - 1.4*i, s*9, 0), cab=(10 - .8*i, s*4, 0), brazos=br(*((.9, .1) if s > 0 else (.1, .9)))), 'd')]
    AB = con(PL, cad=(0, -.04, -.06), cadg=(-6, 0, 0), panza=(-6, 0, 0), pecho=(-18, 0, 0), cab=(-8, 0, 0), brazos=dict(D=codo((.94, .10, -.20), (.62, .70, .30), puno=.05), I=codo((-.94, .10, -.20), (-.62, .70, .30), puno=.05)), hombros=((0, .05, 0), (0, .05, 0)), boca=12, respira=1.0)
    CO = con(PL, girar=(0, -34, 0), cad=(-.05, -.42, -.10), cadg=(14, -8, 0), panza=(8, -12, 0), pecho=(12, -18, -4), cab=(4, 62, 4), brazos=dict(D=mano((.44, .92, -.06), 'pecho', (.10, .25, .95), (-.15, .95, .10), (.9, -.2, -.9), .15, pulgar=-.1), I=mano((.34, 1.20, .10), 'pecho', (.42, -.20, .88), (-.05, -.96, .10), (-.7, -.5, .5), .15, pulgar=-.1)), piernas=pies(0, d=(.16, .30), i=(-.16, -.38), td=2, ti=20, gd=14, gi=-46), boca=6)
    RU = con(RUG_, girar=(0, 0, 0), raiz=(0, 0, 0), cad=(0, -.34, .24), cadg=(18, 0, 0), panza=(4, 0, 0), pecho=(6, 0, 0), cab=(-2, 0, 0), boca=36, brazos=dict(D=mano((.15, 1.02, .92), 'pecho', (.10, .55, .83), (.0, .75, .66), (1, -.6, -.2), .05, pulgar=-.3), I=mano((-.15, 1.46, .92), 'pecho', (.10, -.55, .83), (.0, -.75, .66), (-1, .2, -.2), .05, pulgar=-.3)), piernas=pies(0, d=(.14, .56), i=(-.12, -.52), td=0, ti=40, gd=6, gi=-30)); RA = con(RU, cad=(0, -.26, .10), cadg=(12, 0, 0), pecho=(-6, 0, 0), brazos=dict(D=mano((.24, .96, .84), 'pecho', (.20, .20, .96), (.0, .90, .45), (1, -.6, -.2), .0, pulgar=-.3), I=mano((-.24, 1.60, .84), 'pecho', (-.10, -.10, .98), (.0, -.90, .45), (-1, .2, -.2), .0, pulgar=-.3)))
    LV = con(PL, cad=(0, -.02, -.04), pecho=(-14, 0, 0), cab=(-10, 0, 0), brazos=dict(D=codo((.60, .56, .57), (-.05, .92, .36), puno=.05), I=codo((-.60, .56, .57), (.05, .92, .36), puno=.05)), boca=10); BA = con(PL, cad=(0, -.30, .04), cadg=(18, 0, 0), panza=(8, 0, 0), pecho=(18, 0, 0), cab=(4, 0, 0), brazos=dict(D=codo((.50, -.30, .80), (.10, -.80, .60), puno=1.0), I=codo((-.50, -.30, .80), (-.10, -.80, .60), puno=1.0)), piernas=pies(0, d=(.20, .16), i=(-.20, -.14), td=0, ti=12, gd=24, gi=-24), boca=30)
    JA = con(GU, girar=(0, 0, 0), cad=(0, -.26, -.04), cadg=(14, 0, 0), pecho=(26, 0, 0), cab=(20, 0, 0), brazos=dict(D=codo((.40, -.80, .42), (.04, -.72, .69), puno=.6), I=codo((-.40, -.80, .42), (-.04, -.72, .69), puno=.6)), piernas=pies(0, d=(.16, .12), i=(-.16, -.08), td=0, ti=4, gd=22, gi=-22), boca=14, lengua=.4, parp=(.62, .62)); b = GOLPES['Dragon_de_rayo'][9]
    p = sec(t, *K_, (h - .62, AB, 'd'), (h - .30, CO, 's'), (h - .09, con(CO, cad=(-.05, -.47, -.15))), (h + .02, RU, 'a'), (h + .26, RA, 'd'), (h + 1.12, RA), (h + 1.36, LV, 'd'), (b - .16, LV), (b + .02, BA, 'a'), (b + .34, BA), (b + .62, JA, 'd'), (6.25, JA), (6.8, GU), atraso=.30); k = pulso(t, h, h + .04, h + 1.05, h + 1.3); j = pulso(t, h - .50, h - .20, h - .08, h - .02); p = suma(p, raiz=(0, 0, -.42*float(ks(t, (h, 0), (h + .9, 1, 'd'), (5.6, 1), (6.4, 0)))), cab=(1.5*math.sin(61*t)*k, 0, 2.6*math.sin(70*t)*k), cad=((.012*k + .008*j)*math.sin(83*t), 0, 0)); q = pulso(t, b + .62, b + .8, 6.1, 6.3); p = suma(p, pecho=(4*S_(t, .62)*q, 0, 0), cab=(-3*S_(t, .62, .1)*q, 0, 0), hombros=((0, .02*S_(t, .62)*q, 0),)*2)
    L_ = {'todo': 0.0}; [L_.update({n: 1.0 for n in ORDEN8[i]}) for i, c in enumerate(T_CUENTA) if t >= c]; L_ = {'todo': 1.0} if T_CUENTA[7] + .15 <= t < b + .4 else L_ if t < h else {'todo': 0.0}
    return con(p, luz=L_)
Z_DR = 5.9          # dónde cae el dragón: un poco antes que el del Tigre, para que quepa en su ring
def _r_dr(t):
    """Lo muerde de paso, lo sube con él y lo baja de cabeza: se ve por qué no hay que quedarse en la franja."""
    import muay_thai_ulti as U
    h, b = GOLPES['Dragon_de_rayo'][8:10]; z = 4.3; k = sube(t, 1.2, 1.5)
    if t < h + U.LLEGA(z): return [pose(R.mezcla(en_guardia(t), SUSTO, k), lugar=(0, 0, z), cabeza=(-4, 0, 6*k*math.sin(20*t)))]
    return U.en_la_boca(t, h, b, z, 'rayo', (0, 1.12, 1.30), Z_DR)
RIVAL['Dragon_de_rayo'] = _r_dr; MARCAS['Dragon_de_rayo'] = [('franja', ((0, 0, .5), (0, 0, 1), 10.5, 1.30), .30, GOLPES['Dragon_de_rayo'][8]), ('circulo', ((0, 0, Z_DR), 2.4), GOLPES['Dragon_de_rayo'][8] + .95, GOLPES['Dragon_de_rayo'][9])]

# ============================================================================== LA RABIETA
GOLPES['Por_fin'] = Q30(48, 54, 61, 68, 77, 86, 96, 106, 126)
@ataque('Por_fin', 7.8)
def por_fin(t):
    """Le aguantaron. Se toca la cicatriz, sonríe por primera vez y suelta las ocho armas seguidas."""
    G = GOLPES['Por_fin']; TO = con(GU, girar=(0, -10, 0), cad=(0, -.10, -.02), pecho=(16, 6, 0), cab=(36, 0, 0), brazos=dict(I=mano((-.13, 1.03, .40), 'cuerpo', (.70, .20, -.10), (.1, 0, -1), (-1, -.3, .2), .2), D=codo((.54, -.82, .10), (.10, -.84, .50), puno=.8)), **{**SERIO, 'parp': (.75, .75)}); SO = con(GU, girar=(0, 0, 0), cad=(0, -.02, 0), pecho=(-10, 0, 0), cab=(6, 0, 0), brazos=dict(D=codo((.72, -.50, .30), (.16, .50, .84), puno=1.0), I=codo((-.72, -.50, .30), (-.16, .50, .84), puno=1.0)), **{**FIERO, 'parp': (.34, .30), 'bajo': (.88, .84), 'gruno': (1.0, 1.0), 'ceno': (15, 11), 'cejas': ((-.004, 10), (.006, 0))}, boca=8, feliz=0.0, piernas=pies(0, d=(.12, .12), i=(-.12, -.10), td=0, ti=4, gd=16, gi=-18), luz=dict(todo=1.0)); G_ = con(GU, girar=(0, 0, 0))
    Z_ = [.30, .42, .58, .72, .88, 1.04, 1.16, 1.28, 1.42]; T1 = dict(luz=dict(todo=1.0)); f = lambda P: con(P, **T1); kI = lambda z: f(con(espejada(KICK), raiz=(0, 0, z), piernas=dict(D=pie(.10, 0, z + .02, talon=30, giro=128), I=espejada(KICK)['piernas']['I']))); kD = lambda z: f(con(KICK, raiz=(0, 0, z), piernas=dict(I=pie(-.10, 0, z + .02, talon=30, giro=-128), D=KICK['piernas']['D']))); ro = lambda l, z: f(con(_rod(l, z), raiz=(0, 0, z), brazos=dict(D=puno(1, (.40, 1.36, .40)), I=puno(-1, (.40, 1.36, .40))))); cI = lambda z: f(con(espejada(_codo(0.0)), raiz=(0, 0, z), piernas=pies(z, d=(.05, .10), i=(-.02, .30), ti=10, gi=40)))
    AG = con(GU, raiz=(0, 0, Z_[8] - .16), girar=(0, -46, 0), cad=(0, -.34, 0), cadg=(16, 0, 0), pecho=(14, -26, 10), cab=(8, 66, 0), brazos=dict(D=mano((.52, .52, .10), 'cuerpo', (.1, -.7, .7), (-.6, .2, .3), (1, .2, -.5), 1.0)), piernas=pies(Z_[8] - .16, d=(.08, .20), i=(-.10, -.22), td=20, ti=46), **T1); SU = con(al(con(GANCHO, **SF), -18, 0), cab=(-14, 16, 2), **T1); JA = con(GU, girar=(0, 0, 0), cad=(0, -.28, -.04), cadg=(14, 0, 0), pecho=(28, 0, 0), cab=(20, 0, 0), boca=16, lengua=.5, parp=(.66, .66), ceno=(2, 2), gruno=(.0, .7), brazos=dict(D=mano((.24, .64, .40), 'cuerpo', (.1, -.8, .5), (-.3, 0, -1), (1, .3, -.3), .3), I=mano((-.24, .64, .40), 'cuerpo', (-.1, -.8, .5), (.3, 0, -1), (-1, .3, -.3), .3)), piernas=pies(0, d=(.12, .16), i=(-.12, -.10), td=0, ti=6, gd=16, gi=-18), orejas=((10, 20), (10, 20))); GP = con(GU, cad=(0, -.05, -.08), pecho=(-14, -10, 0), cab=(-14, 8, 8), **{**FIERO, 'parp': (.95, .95)}, boca=10)
    r = lambda z: con(G_, raiz=(0, 0, z), piernas=pies(z), **T1); y = .86*max(0.0, 1 - ((t - G[8] - .34)/.40)**2) if t > G[8] - .06 else 0.0
    p = sec(t, (0, GU), (.07, GP, 'a'), (.18, GP), (.52, TO, 'd'), (.88, TO), (1.10, SO, 'd'), (1.42, SO), (G[0], f(con(_cruz(Z_[0]))), 'a'), (G[0] + .04, f(_cruz(Z_[0]))), (G[1], f(_jab(Z_[1])), 'a'), (G[1] + .04, f(_jab(Z_[1]))), (G[2], cI(Z_[2]), 'a'), (G[2] + .05, cI(Z_[2])), (G[3], f(_codo(Z_[3])), 'a'), (G[3] + .06, f(_codo(Z_[3]))), (G[4], ro('I', Z_[4]), 'a'), (G[4] + .06, ro('I', Z_[4])), (G[5], ro('D', Z_[5]), 'a'), (G[5] + .06, ro('D', Z_[5])), (G[6] - .12, r(Z_[6])), (G[6], kI(Z_[6]), 'a'), (G[6] + .07, kI(Z_[6])), (G[7] - .12, r(Z_[7])), (G[7], kD(Z_[7]), 'a'), (G[7] + .08, kD(Z_[7])), (G[8] - .30, AG, 'd'), (G[8] - .12, AG), (G[8] + .02, SU, 'a'), (G[8] + .52, SU), (G[8] + .74, con(GU, cad=(0, -.26, 0), pecho=(16, 0, 0), cab=(16, 20, 0)), 'a'), (G[8] + .95, con(GU)), (5.55, JA, 'd'), (7.0, JA), (7.8, GU), atraso=.22)
    if t > G[8]: z = float(ks(t, (G[8], Z_[8]), (G[8] + .74, Z_[8] + .1), (G[8] + .90, Z_[8] + .1), (5.35, 0))); y2 = .22*max(0.0, 1 - ((t - 5.20)/.18)**2); p = con(p, raiz=(0, y + y2, z)); p = con(p, piernas={l: [(q, dict(f_, p=(f_['p'][0], f_['p'][1] + y + y2, f_['p'][2] + z)) if f_.get('en') == 'mundo' and 'p' in f_ and f_['p'][2] < .5 else f_) for q, f_ in (p['piernas'][l] if isinstance(p['piernas'][l], list) else [(1.0, p['piernas'][l])])] for l in 'DI'})
    j = pulso(t, 5.4, 5.7, 6.9, 7.3); p = suma(p, pecho=(4*S_(t, .62)*j, 0, 0), cab=(-3*S_(t, .62, .1)*j, 0, 0), hombros=((0, .02*S_(t, .62)*j, 0),)*2); k = pulso(t, 1.0, 1.15, 1.40, 1.55); p = suma(p, cab=(0, 0, 1.6*math.sin(75*t)*k)); L_ = _ola(t, .72, .05); L_ = {'todo': 1.0} if 1.34 < t < G[8] + .9 else L_ if t <= 1.34 else {'todo': 0.0}
    q = pulso(t, .98, 1.14, G[8] + .85, G[8] + 1.10); p = con(p, sonrie=(q, q))          # por fin sonríe, y no se le quita en toda la rabieta
    def fx(e):
        P = [(e, 'BrazoI', puno_(e, 'I'), (-1, -.1, -.4)), (e, 'BrazoD', puno_(e, 'D'), (1, -.1, -.4)), (e, 'BrazoI', hu(e, 'CodoI', (-.10, 0, .05)), (-1, 0, .3)), (e, 'BrazoD', hu(e, 'CodoD', (.10, 0, .05)), (1, 0, .3)), (e, 'MusloI', hu(e, 'RodillaI', (0, .03, .10)), (0, -1, .3)), (e, 'MusloD', hu(e, 'RodillaD', (0, .03, .10)), (0, -1, .3)), (e, 'Cadera', canilla_(e, 'I', .75, .10), (-1, -.35, -.1)), (e, 'Cadera', canilla_(e, 'D', .75, .10), (1, -.35, -.1))]
        o = une(*[une(recta(t, G[i], e, 'ID'[i], 4*i, .95) if i < 2 else estela(f'pf{i}', t, G[i], 'FxArco', hu(e, P[i][1]), P[i][2], P[i][3], .06, .11), destello(i % 3, t, G[i], (0, (1.32, 1.34, 1.36, 1.36, 1.02, 1.06, 1.22, 1.26)[i], Z_[i] + 1.10), .34 + .02*i, .15)) for i in range(8)]); h = G[8]; o.update(destello(2, t, h, (.02, 1.18, Z_[8] + .88), .56)); q = puno_(e, 'D')
        if h - .05 <= t < h + .72:
            if t <= h + .24: MEM['pfl'] = q
            q = MEM.get('pfl', q); a = F.arco_en('FxLuna', np.array([0, 1.62, Z_[8] + .06]), q, (0, -.2, 1)); a['FxLuna']['s'] = max(.002, a['FxLuna']['s']*(1 - sube(t, h + .54, h + .72))*sube(t, h - .05, h + .12)); o.update(a)
        if .95 < t < 1.6: u = (t - .95)/.65; o.update(F.rosas([((1.05*(1 - .2*u)*math.cos(2.4*i + 3*u), .3 + 2.0*((i*.37 + u) % 1), 1.05*(1 - .2*u)*math.sin(2.4*i + 3*u)), .10*math.sin(math.pi*min(1, u))) for i in range(12)], (0, 0)))
        return o
    return con(p, luz=L_, fx=fx)
def _r_pf(t):
    G = GOLPES['Por_fin']; Z_ = [1.72, 1.80, 1.92, 2.04, 2.18, 2.32, 2.46, 2.60, 2.72]; z = 1.72; PU = pose(RG, cuerpo=(26, 34, 0), cabeza=(-8, -30, 0), brazo_i=(-96, 0, 4), codo_i=(-4, 0, 0), pierna_i=(-40, 0, -4), rod_i=30, ojos=2, boca=2)
    if t < G[0]: k = sube(t, 1.05, 1.2); P = R.mezcla(PU, en_guardia(t), sube(t, .10, .5)); return [pose(R.mezcla(P, SUSTO, k), lugar=(0, 0, 1.50 + .22*sube(t, .1, .5)))]
    for i, h in enumerate(G[:8]):
        if t >= h: z0 = Z_[i - 1] if i else 1.72; q = 1 - (1 - lim((t - h)/.16))**2; z = z0 + (Z_[i] - z0)*q; k = pulso(t, h, h + .035, h + .10, h + .26); s = (-1)**i; P = pose(R.mezcla(en_guardia(t), pose(RGO, cuerpo=((26, 0, 0) if i in (4, 5) else (-20, 44*s, 14*s if i < 4 else 34*s)), cabeza=(-22, 30*s, 10*s)), max(k, .45)), lugar=(-.10*s*q*(i > 5), .10*k*(i in (4, 5)), z), piso=not (i in (4, 5) and k > .05))
    if t < G[8]: return [P]
    return [vuelo(t, G[8], 1.02, 1.95, Z_[7], 1.5, vueltas=1.0)]
RIVAL['Por_fin'] = _r_pf; MARCAS['Por_fin'] = [('abanico', ((0, 0, .1), (0, 0, 1), 2.6, 40), .95, GOLPES['Por_fin'][0]), ('circulo', ((0, 0, 2.7), 1.0), GOLPES['Por_fin'][7] + .06, GOLPES['Por_fin'][8])]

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
    import pantera_tabla as T
    for n, a in T.DE.items():
        if n not in MARCAS or n in ('Wai_khru', 'Contragolpe'): continue
        f, d, _, b = MARCAS[n][0]; MARCAS[n][0] = (f, d, max(0.0, round(b - a['aviso'], 3)), b)
_avisos()
