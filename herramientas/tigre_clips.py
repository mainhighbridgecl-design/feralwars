"""La vida de Ocho: reposo, guardia, marchas, ritos, reacciones, victoria y muerte. Los ataques están en tigre_ataques.py y el desafío con la Pantera en desafio_clips.py.

Cada animación es f(t) -> postura (ver tigre_actor.py). CLIPS = [(nombre, segundos, f)]. Atributos de cada función: previo = de qué bucle sale, vuelve = a cuál llega.
Quién es: un peleador viejo. No se ríe, no se burla y no habla. Honra a su maestro, se amarra bien la soga y espera a que te pares. Siete lo tumbaron y siempre se levantó.
Corre en cuatro patas, como tigre, y pelea parado. Lo que va a pegar, arde. No invoca nada: el fuego sale de sus golpes.

Se cierra en la muerte: se le llena la raya que faltaba y, por primera vez, se queda en el suelo. Está tranquilo.
"""
import math
from tigre_actor import *
from tigre_posturas import *
import tigre_fx as F
CLIPS = []; T_ID, T_GU, T_CA, T_CO = 4.0, 1.2, 1.3, .56
def clip(n, d, previo=None, vuelve=None):
    def deco(f): f.previo, f.vuelve = previo, vuelve; CLIPS.append((n, d, f)); return f
    return deco
S_ = lambda t, T, f=0.0: math.sin(TAU*(t/T + f)); LIMPIO = dict(fx={}, viento=(0, 0, 0), luz=dict(todo=0.0)); SF = dict(fx={}, viento=(0, 0, 0))
GU = con(GUARDIA, **LIMPIO); RE = con(REPOSO, **LIMPIO); LZ = lambda *n: {k: 1.0 for k in n}; quita = lambda P, *no: {k: v for k, v in P.items() if k not in no}
def aire(t, T=2.0): return (2.0 + .9*S_(t, T) + .4*S_(t, T/2, .3), .35, -.25 + .3*S_(t, T, .4))          # la tormenta anda con él: lo que cuelga nunca está quieto
def parpadea(t, *C): return max([0.0] + [campana(t, c, .085) for c in C])
def ojos(p, k): q = np.asarray(p['parp'], float); return con(p, parp=tuple(q*(1 - k) + 1.0*k), bajo=tuple(np.asarray(p['bajo'], float)*(1 - .4*k)))
def meneo(P, t, T, a=.05, f=0.0, alto=.02):
    """La cola pesa: lleva un puño de soga en la punta. Una onda lenta que crece hacia allá."""
    n = len(P); return [tuple(np.asarray(q, float) + np.array([a*((i + 1)/n)**1.4*S_(t, T, f - .13*i), alto*((i + 1)/n)**1.4*S_(t, T, f + .25 - .13*i), .4*a*((i + 1)/n)*S_(t, T, f + .4 - .13*i)])) for i, q in enumerate(P)]
def respira(p, t, T=2.0, k=1.0, f=0.0):
    b = S_(t, T, f); return con(suma(p, pecho=(-1.5*b*k, 0, 0), cab=(1.0*b*k, 0, 0), cad=(0, .004*b*k, 0)), respira=.5 + .5*b*k, hombros=tuple(tuple(np.asarray(h, float) + np.array([0, .012*b*k, 0])) for h in p['hombros']))
def en_mundo(P, q=(0, 1.5, 0)):
    """Dónde queda en el mundo un punto del pecho en la postura P (sin la inercia)."""
    R = mat(P['girar']); ej = np.asarray(P['eje'], float); o = np.asarray(P['raiz'], float) + ej - R @ ej; W = R @ mat(P['cadg']); pos = o + R @ (B.CA + np.asarray(P['cad'], float)); W2 = W @ mat(P['panza']); pos2 = pos + W @ (B.PZ - B.CA); W3 = W2 @ mat(P['pecho']); pos3 = pos2 + W2 @ (B.PE - B.PZ); return tuple(pos3 + W3 @ (np.asarray(q, float) - B.PE))

# ============================================================================== el agua y el rayo
def une(*D): o = {}; [o.update(d) for d in D]; return o
def revienta(i, t, h, p, s=.42, dura=.20, d=(0, .1, 1)):
    """El golpe: el agua se abre de golpe, con el rayo en el medio, y se cae."""
    if not h - .001 <= t < h + dura: return {}
    u = t - h; o = F.golpe(i, p, max(.002, s*float(ks(u, (0, .50), (.034, 1.0), (.10, 1.10), (dura, .10)))), d); n = f'FxSalpica{i}'; o[n]['g'] = np.asarray(o[n]['g']) @ giro(z=47*i + 30*h); o[n]['p'] = np.asarray(p, float) + np.array([0, -.5*u*u*3, 0]); return o
def chorro(t, h, p, n=8, v=.8, desde=0, d=(0, .6, 1), r=.05, sem=0, dura=.55):
    """Gotas que salen de un golpe y caen."""
    if not h <= t < h + dura: return {}
    u = t - h; az = np.random.default_rng(int(h*97) + sem); P = []; d = uni(V(*d)); p = np.asarray(p, float)
    for i in range(n): q = uni(d + az.normal(0, .55, 3)); w = v*az.uniform(1.4, 4.2); x = p + q*w*(1 - math.exp(-2.6*u))/2.6*1.6 + np.array([0, -4.6*u*u, 0]); ve = q*w*math.exp(-2.6*u)*1.6 + np.array([0, -9.2*u, 0]); x[1] = max(.02, x[1]); P.append((x, tuple(ve), max(.002, r*az.uniform(.55, 1.25)*(1 - (u/dura)**2))))
    return F.gotas(P, desde)
def corona_(i, t, h, p, s=.8, dura=.42):
    """El agua que salta del piso donde cae algo pesado."""
    if not h <= t < h + dura: return {}
    u = (t - h)/dura; k = 1 - (1 - u)**2.2; return {f'FxCorona{i}': dict(p=(p[0], .01, p[-1]), g=(0, 57*i + 40, 0), s=(s*(.45 + .75*k), max(.004, s*1.15*math.sin(math.pi*min(1, u*.92 + .08))), s*(.45 + .75*k)))}
def _late(u, dura): return 1.0 if u < .07 else 0.0 if u < .10 else .85 if u < .17 else 0.0 if u < .185 else .55*(1 - (u - .185)/max(.01, dura - .185))          # un rayo no se apaga: tirita
def rayos_(t, h, P, dura=.24, i=0, gordo=1.0):
    """Rayos sueltos [(desde, hasta, grosor)] que tiritan desde el segundo h. Cambian de forma en cada cuadro."""
    if not h <= t < h + dura: return {}
    k = _late(t - h, dura); return {} if k <= .02 else F.truenos(P, (i + int(round((t - h)*30))) % 8, gordo*k)
def trueno(t, h, p, dura=.30, i=0, gordo=1.7, alto=7.5, corre=(.5, -.6), piso=True):
    """Un rayo del cielo que cae en p, con dos que corren por el piso."""
    p = np.asarray(p, float); a = h*7.3; P = [(p + V(corre[0], alto, corre[1]), p, 1.0)] + ([(p, p + V(math.sin(a + q)*.85, -p[1] + .03, math.cos(a + q)*.85), .55) for q in (0, 2.2, 4.3)] if piso else []); return rayos_(t, h, P, dura, i, gordo)
def chispa(t, h, p, L=.55, dura=.18, i=3, n=3, d=None, gordo=.9):
    """Los rayitos que saltan del arma que acaba de pegar."""
    p = np.asarray(p, float); rn = np.random.default_rng(int(h*300) + i); D = [uni(rn.normal(0, 1, 3) + (np.zeros(3) if d is None else uni(V(*d))*1.4)) for _ in range(n)]; return rayos_(t, h, [(p, p + q*L*rn.uniform(.7, 1.2)) for q in D], dura, i, gordo)
def recta(t, h, e, l, desde=0, L=.95):
    """Un golpe derecho no dibuja un arco: deja rayas de agua que vienen detrás del puño."""
    if not h - .085 <= t < h + .12: return {}
    u = t - h; p = e.pos['Mano' + l] + e.W['Mano' + l] @ (np.asarray(e.br[l]['d'])*.20); d = uni(e.W['Antebrazo' + l] @ (B.MUN - B.COD if l == 'D' else V(-1, 1, 1)*(B.MUN - B.COD))); k = lim((u + .085)/.07)*(1 - sube(u, .02, .12)); la = uni(np.cross(d, Y)); up = np.cross(la, d); return F.rayas([(p - d*(.10 + .10*i) + la*x + up*y, -d, max(.002, L*k*(1 - .16*i)), .095 - .014*i) for i, (x, y) in enumerate(((0, .02), (.13, .10), (-.13, -.08), (.06, -.15), (-.08, .16)))], desde)
MEM = {}
def estela(clave, t, h, que, c, p, trae, antes=.07, queda=.16, r=None):
    """La ola que deja el arma: sigue a la punta hasta el golpe y queda un instante, cayéndose."""
    if not h - antes <= t < h + queda: return {}
    if t <= h + .001 or clave not in MEM: MEM[clave] = (np.asarray(c, float), np.asarray(p, float))
    o = F.arco_en(que, *MEM[clave], trae, r); u = max(0.0, (t - h - .03)/(queda - .03)); o[que]['s'] = o[que]['s']*np.array([1 + .06*u, 1 + .06*u, max(.04, 1 - u)*(1 - .55*u)]); return o
hu = lambda e, n, q=(0, 0, 0): e.pos[n] + e.W[n] @ np.asarray(q, float)
puno_ = lambda e, l: e.pos['Mano' + l] + e.W['Mano' + l] @ (np.asarray(e.br[l]['d'])*.20)
def cani(e, l, t=.75, f=.10): a, b = e.pos['Canilla' + l], e.pos['Pie' + l]; return a + (b - a)*t + e.W['Canilla' + l] @ np.array([0, 0, f])
def cola_(e): return e.pos['Pincel'] + uni(e.pos['Pincel'] - e.pos['Cola10'])*.22

# ============================================================================== posturas de golpe (z = hacia dónde se fue el cuerpo). Las usan la sombra, los ataques y el duelo
def pies(z=0.0, x=0.0, d=(.080, .220), i=(-.090, -.220), td=8, ti=26, gd=-4, gi=-34, dy=0.0, iy=0.0, pd=0, pi=0, en='mundo'): return dict(D=pie(x + d[0], dy, z + d[1], talon=td, giro=gd, punta=pd, en=en), I=pie(x + i[0], iy, z + i[1], talon=ti, giro=gi, punta=pi, en=en))
def al(P, yaw, mira_=0.0, **k):
    """La misma postura girada hacia otro lado, con la cabeza puesta en el rival."""
    g = P['girar']; c = P['cab']; return con(P, girar=(g[0], yaw, g[2]), cab=(c[0], mira_ - yaw, c[2]), **k)
def espejada(P):
    """La misma postura con el otro lado."""
    m = lambda v: None if v is None else (-v[0], v[1], v[2]); g = lambda v: (v[0], -v[1], -v[2]); ot = dict(D='I', I='D'); L_ = lambda n: n[:-1] + ot[n[-1]] if n[-1] in 'DI' else n
    def lim_b(q): return [(w, lim_b(z)) for w, z in q] if isinstance(q, list) else {**q, **{k: m(q[k]) for k in ('p', 'd', 'n', 'codo', 'b', 'a', 'm', 'c', 'f') if k in q}, **({'giro': -q['giro']} if 'giro' in q else {}), **({'en': ot[q['en']]} if q.get('en') in ('D', 'I') else {})}
    return con(P, raiz=m(P['raiz']), girar=g(P['girar']), cad=m(P['cad']), cadg=g(P['cadg']), panza=g(P['panza']), pecho=g(P['pecho']), cab=g(P['cab']), cabp=m(P['cabp']), hombros=tuple(m(q) for q in P['hombros'][::-1]), piernas={ot[l]: lim_b(q) for l, q in P['piernas'].items()}, brazos={ot[l]: lim_b(q) for l, q in P['brazos'].items()}, cola=None if P['cola'] is None else [m(q) for q in P['cola']], luz={L_(n): v for n, v in P['luz'].items()})
def lleva_a(p, d, yaw=0.0):
    """Toda la postura en otra parte: pies y manos apoyados incluidos. d = (x, y, z)."""
    R_ = mat((0, yaw, 0)); d = np.asarray(d, float)
    def f(q):
        if isinstance(q, list): return [(w, f(z)) for w, z in q]
        if q.get('en') != 'mundo': return q
        q = dict(q, **{k: tuple(R_ @ np.asarray(q[k], float)) for k in ('d', 'n', 'codo', 'm', 'c', 'f') if q.get(k) is not None})
        if 'p' in q: q['p'] = tuple(R_ @ np.asarray(q['p'], float) + d)
        if 'giro' in q: q['giro'] = q['giro'] + yaw
        return q
    g = p['girar']; return con(p, raiz=tuple(R_ @ np.asarray(p['raiz'], float) + d), girar=(g[0], g[1] + yaw, g[2]), piernas={l: f(q) for l, q in p['piernas'].items()}, brazos={l: f(q) for l, q in p['brazos'].items()})
def arco_y(t, a, b, alto): u = lim((t - a)/(b - a)); return alto*4*u*(1 - u) if a < t < b else 0.0
PEGA_ = quita(GOLPEA, 'boca')
def JAB(z=.24, y=1.30, L=1.16): return con(GU, raiz=(0, 0, z), girar=(0, -34, 0), cad=(0, -.095, .06), cadg=(6, 0, 0), pecho=(8, -10, 0), cab=(8, 36, 0), cabp=(0, -.02, -.02), brazos=dict(D=mano((.04, y, z + L), 'mundo', (-.04, .02, 1), (-.4, -1, .05), (1, -.35, -.1), 1.0), I=puno(-1, (.34, 1.46, .46))), piernas=pies(z, d=(.04, .34), td=2, ti=38), **GOLPEA, luz=LZ('PunoD', 'BrazoD', 'AntebrazoD'))
def CRUZ(z=.30, y=1.32, L=1.20): return con(GU, raiz=(0, 0, z), girar=(0, 34, 0), cad=(.02, -.105, .08), cadg=(8, 0, 0), pecho=(8, 18, 0), cab=(8, -44, 0), cabp=(0, -.02, -.02), brazos=dict(I=mano((-.02, y, z + L), 'mundo', (.04, .02, 1), (.4, -1, .05), (-1, -.35, -.1), 1.0), D=puno(1, (.36, 1.48, .46))), piernas=pies(z, d=(.05, .30), td=4, ti=52, gi=10), **GOLPEA, luz=LZ('PunoI', 'BrazoI', 'AntebrazoI'))
def VOLADO(z=.34): return con(GU, raiz=(0, 0, z), girar=(0, 46, 0), cad=(.03, -.120, .06), cadg=(8, 6, 0), pecho=(12, 20, -8), cab=(6, -54, 0), brazos=dict(I=codo((-.80, .16, .58), (.90, -.26, .44), n=(.1, -1, 0), puno=1.0, est=1.16), D=puno(1, (.40, 1.48, .50))), piernas=pies(z, d=(.05, .30), td=6, ti=54, gi=10), **GOLPEA, luz=LZ('PunoI', 'BrazoI', 'AntebrazoI'))
def CODO_(z=.40, baja=0.0): return con(GU, raiz=(0, 0, z), girar=(0, 56, 0), cad=(0, -.105, .06), cadg=(6, 0, 0), pecho=(10, 26, -4), cab=(6, -62, 0), brazos=dict(I=codo((-.36, .02 - .5*baja, .94), (.84, .20 + .5*baja, -.44), n=(.2, -.9, -.2), puno=1.0, est=1.14), D=puno(1, (.38, 1.46, .46))), piernas=pies(z, d=(.05, .30), td=6, ti=54, gi=14), **GOLPEA, luz=LZ('CodoI', 'BrazoI', 'AntebrazoI'))
def RODI(z=.30, alto=.24): return con(GU, raiz=(0, 0, z), girar=(0, 10, 0), cad=(.03, .02, .06), cadg=(-18, -8, 4), panza=(8, 0, 0), pecho=(12, 0, 0), cab=(6, -8, 0), brazos=dict(D=mano((.360, 1.480, .500), 'pecho', (-.20, .93, .10), (-.8, -.1, .5), (1, -.7, .1), 1.0), I=codo((-.60, -.70, -.40), (-.10, -.70, .60), puno=1.0)), piernas=dict(I=tijera((-.06, alto, .97), (.02, -.86, -.52), (.0, -.95, .10), 'cuerpo', punta=24, est=1.10), D=pie(.02, 0, z, talon=26, giro=24)), **GOLPEA, luz=LZ('RodillaI', 'MusloI'))
def PAT(alto, yaw=-46, z=.34):
    """La patada de canilla con la pierna D a una altura: abajo (.0), al medio (.5) y arriba (1.0)."""
    q = lambda a, b, c: tuple(np.interp(alto, (0, .5, 1), (a[i], b[i], c[i])) for i in range(len(a))); rol = float(np.interp(alto, (0, .5, 1), (10, 34, 54))); return con(GU, raiz=(0, 0, z), girar=(0, yaw, 0), cad=(-.20, .02, .02), cadg=(-6, -30, rol), panza=(0, 10, -4), pecho=(2, 22, -8), cab=(8, -yaw - 4, 8), piernas=dict(I=pie(-.10, 0, z + .02, talon=30, giro=yaw - 60), D=tijera(q((.72, -.62, .56), (.86, .02, .52), (.72, .56, .50)), q((.70, -.36, .62), (.86, .06, .52), (.68, .62, .44)), q((.8, -.1, .5), (.8, .4, .4), (.5, .8, .2)), 'cuerpo', punta=24, est=1.10)), brazos=dict(D=codo((.62, -.60, -.52), (.20, -.50, -.84), puno=1.0), I=puno(-1, (.30, 1.48, .48))), **GOLPEA, luz=LZ('FiloD', 'CanillaD', 'RodillaD', 'MusloD'))
def CARGA(z=.14, l='D'): P = con(GU, raiz=(0, 0, z), girar=(0, 16, 0), cad=(-.06, -.11, -.02), pecho=(6, 22, 0), cab=(9, -18, 0), piernas=dict(I=pie(-.10, 0, z, talon=16, giro=-70), D=pie(.10, 0, z - .28, talon=48, giro=10)), brazos=dict(D=codo((.72, -.30, .62), (-.10, .50, .86), puno=.9), I=puno(-1, (.36, 1.46, .48))), luz=LZ('FiloD', 'CanillaD', 'RodillaD', 'MusloD')); return P if l == 'D' else espejada(P)

# ============================================================================== bucles
@clip('Idle_loop', T_ID)
def idle(t):
    """Quieto bajo la lluvia. Respira hondo, aprieta un puño y después el otro, y no te quita los ojos de encima."""
    p = respira(RE, t, T_ID/2); p = suma(p, cab=(1.0*S_(t, T_ID/2, .3), 5*S_(t, T_ID), -1.0*S_(t, T_ID)), cad=(.012*S_(t, T_ID, .1), 0, 0), cadg=(0, 0, 1.0*S_(t, T_ID, .1)), pecho=(0, 0, -.9*S_(t, T_ID, .14)), mira=(-4*S_(t, T_ID), 0)); k = campana(t, 2.55, .13) + campana(t, 2.78, .10); a, b = 1.0 - .16*pulso(t, .3, .7, 1.0, 1.25), 1.0 - .16*pulso(t, 2.2, 2.6, 2.9, 3.15)
    return ojos(con(p, brazos={l: dict(p['brazos'][l], puno=q) for l, q in (('D', a), ('I', b))}, cola=meneo(RE['cola'], t, T_ID, .09, 0, .03), orejas=tuple((q[0], q[1] - s*14*k) for q, s in zip(RE['orejas'], (1, .3))), viento=aire(t)), parpadea(t, 1.05, 3.40))
def guardia(t):
    """El ritmo del Muay Thai: el peso atrás, el pie de adelante marca el compás y los puños giran despacio."""
    u = (t/T_GU) % 1; b = abs(math.sin(TAU*u)); a = S_(t, T_GU); toca = campana(u, .30, .17); p = con(GU, piernas=dict(D=pie(.080, .085*toca, .220, talon=8 + 18*toca, giro=-4, punta=-10*toca), I=pie(-.090, 0, -.220, talon=26 + 3*b, giro=-34)))
    p = suma(p, cad=(-.030*toca + .008*a, .016*b - .006, -.016*toca), cadg=(0, 2.2*a, 2.4*toca), pecho=(1.0*a, -3.0*a, 0), cab=(-.7*b, .8*a, -1.6*toca)); h = lambda s, q, f: puno(s, tuple(np.asarray(q, float) + np.array([.012*S_(t, T_GU, f), .024*S_(t, T_GU, f + .2), .022*S_(t, T_GU, f + .45)])))
    return con(p, brazos=dict(D=h(1, (.400, 1.480, .640), 0.0), I=h(-1, (.370, 1.400, .540), .5)), respira=.5 + .5*S_(t, T_GU), cola=meneo(COLA_G, t, T_GU, .07), viento=aire(t, T_GU))
clip('Guardia_loop', T_GU)(guardia)
def _pisa(u, L, alto, ap, x, s, giro_=8, tal=34, rod=(0, 0)):
    """Un pie en su ciclo: apoya de adelante hacia atrás, despega el talón y vuelve por el aire."""
    u = u % 1
    if u < ap: q = u/ap; z = L*(.5 - q); ta = -10*(1 - sube(q, 0, .16)) + tal*sube(q, .62, 1.0); return pie(s*x, 0, z, talon=ta, giro=s*giro_, rod=rod)
    q = (u - ap)/(1 - ap); w = q*q*(3 - 2*q); z = L*(-.5 + w); return pie(s*x, alto*math.sin(math.pi*q**.85), z, talon=tal*(1 - sube(q, 0, .62)) - 10*sube(q, .55, 1), giro=s*giro_, punta=14*campana(q, .25, .25), rod=rod)
VEL = dict(Caminar_loop=.52/(.62*T_CA), Correr_loop=1.30/(.42*T_CO)); ARRASTRA = [(-.02, .62, -.52), (-.10, .24, -.90), (-.14, .09, -1.30), (-.06, .08, -1.70), (.04, .08, -2.05)]
def camina_(t, T=T_CA):
    u = t/T; a = math.cos(TAU*u); b = math.cos(2*TAU*u); br = lambda s, f: codo((s*.60, -.78, .02 + .34*f), (s*.10, -.90, .40 + .28*f), n=(-s*.80, 0, .60), puno=1.0)
    return con(RE, cad=(-.040*S_(t, T, .06), -.052 + .018*b, .02), cadg=(5, 9*a, 4.0*S_(t, T, .06)), panza=(3, -6*a, -2.0*S_(t, T, .06)), pecho=(8, -11*a, -3.6*S_(t, T, .04)), cab=(9, 0, 1.0*S_(t, T)), cabp=(0, -.02, .05), piernas=dict(D=_pisa(u, .52, .085, .62, -.030, 1, 12), I=_pisa(u + .5, .52, .085, .62, -.030, -1, 12)), brazos=dict(D=br(1, -a), I=br(-1, a)), hombros=((0, .040*S_(t, T, .20), .032*-a), (0, -.040*S_(t, T, .20), .032*a)), respira=.5 + .5*S_(t, T), cola=meneo(ARRASTRA, t, T, .16, .1, .0), viento=aire(t, T))
@clip('Caminar_loop', T_CA)
def caminar(t):
    """Viene de frente, la cabeza baja y quieta, y la cola de soga arrastrando por el agua."""
    return camina_(t)
def _galopa(u, L, alto, ap):
    """Una pata en el galope: (adelante, alto, apoyo de 0 a 1)."""
    u = u % 1
    if u < ap: q = u/ap; return L*(.5 - q), 0.0, q
    q = (u - ap)/(1 - ap); w = q*q*(3 - 2*q); return L*(-.5 + w), alto*math.sin(math.pi*q**.9), -1.0
def cuatro(u, L=1.30, k=1.0, baja=0.0, gira=0.0):
    """En cuatro patas, de galope: el lomo se arquea y se estira; las manos y los pies pisan de a pares, un poco corridos."""
    e = math.cos(TAU*(u - .06)); a = math.sin(TAU*(u - .06)); ma = {}; pa = {}
    for l, s, f in (('D', 1, .00), ('I', -1, .09)):
        z, y, q = _galopa(u + f, L*.98, .30*k, .40); v = (u + f) % 1; an = math.radians(float(ks(v, (0, -10), (.10, -4), (.26, -14), (.40, -58), (.56, -122), (.80, -40), (.92, 8), (1, -10)))); ap = float(ks(v, (0, .13), (.24, .13), (.40, .25), (.50, .16), (1, .13)))
        ma[l] = mano((s*.27, ap + y, .97 + z*.80), 'mundo', (s*.05, math.sin(an), math.cos(an)), (0, -math.cos(an), math.sin(an)), (s*.55, -.2, -1), float(ks(v, (0, .08), (.30, .08), (.56, .55), (.90, .10), (1, .08))), pulgar=.1)
        z, y, q = _galopa(u + .50 + f, L*.98, .26*k, .40); v = (u + .50 + f) % 1; pa[l] = pie(s*.02, y, -.46 + z*.78, talon=float(ks(v, (0, 6), (.14, 12), (.40, 56), (.56, 74), (.84, 22), (1, 6))), giro=s*4, rod=(.10, 0))
    return con(GU, raiz=(0, .035*math.cos(2*TAU*(u - .46))*k, 0), girar=(0, gira, 0), cad=(0, -.130 + .060*a*k - baja, -.42), cadg=(50 - 15*e*k, 0, 0), panza=(12 + 15*e*k, 0, 0), pecho=(10 + 14*e*k, 0, 0), cab=(6 - 3*e*k, 0, 0), cabp=(0, .03, .06), hombros=((0, 0, .06*e), (0, 0, .06*e)), **{**GOLPEA, 'boca': 7}, piernas=pa, brazos=ma, viento=(.6, 0, -4.2*k), cola=[(0, .98, -.92), (0, 1.02 + .06*a, -1.38), (0, 1.12 + .10*a, -1.80), (0, 1.28 + .14*a, -2.16), (0, 1.50 + .16*a, -2.42)])
@clip('Correr_loop', T_CO)
def correr(t):
    """En cuatro patas: ahí se le nota el tigre. Cada pata levanta agua."""
    u = t/T_CO; P = []
    for k, (x, z0, f) in enumerate(((.27, .60, .36), (-.27, .60, .27), (.14, -.90, .86), (-.14, -.90, .77))):
        for i in range(3): v = (u - f - .05*i) % 1; w = v/.55; P.append(((x + .10*(i - 1), .03 + 1.5*w*(1 - w)*(.30 + .10*i), z0 - 1.0*w - .10*i), (0, .9 - 1.8*w, -1.2), max(.002, .042*(1 - w)*min(1, w*9)) if w < 1 else .002))
    return con(cuatro(u), fx=F.gotas(P))

# ============================================================================== la pelea empieza y termina
@clip('Te_vio', 3.0, 'Idle_loop', 'Guardia_loop')
def te_vio(t):
    """Baja la cabeza. Se le encienden las rayas desde los pies hacia arriba, levanta un puño y le cae el rayo encima. Recién ahí te mira."""
    h = 52/30; A = con(RE, cab=(24, 0, 0), pecho=(4, 0, 0), cabp=(0, -.02, .05), **{**SERIO, 'parp': (.95, .95)}); B_ = con(RE, girar=(0, -10, 0), cad=(0, -.07, 0), cab=(20, 6, 0), pecho=(10, 0, 0), **{**FIERO, 'parp': (.60, .60)}); AL = con(RE, girar=(0, -14, 0), cad=(-.02, .0, 0), pecho=(-12, -6, 6), cab=(6, 14, 0), hombros=((.0, .08, .02), (0, 0, 0)), **FIERO, brazos=dict(D=codo((.30, .94, .10), (-.06, .99, .06), (0, 1, .04), (-.3, 0, -1), puno=1.0, est=1.06), I=codo((-.66, -.70, .10), (-.16, -.80, .52), n=(.80, 0, .60), puno=1.0)), piernas=dict(D=pie(.120, 0, .100, giro=18), I=pie(-.120, 0, -.080, giro=-26))); GO = con(AL, cad=(-.02, -.05, 0), pecho=(-7, -6, 6), cab=(9, 14, 0), **{**GOLPEA, 'boca': 14}); C_ = con(GU, cad=(0, -.16, .02), pecho=(14, 4, 0), cab=(9, 24, 0), **{**GOLPEA, 'boca': 8})
    p = sec(t, (0, RE), (.40, A, 'd'), (.80, A), (1.12, B_), (1.30, B_), (h - .08, AL, 'd'), (h, AL), (h + .07, GO, 'a'), (h + .42, GO), (h + .72, C_, 'a'), (h + .84, C_), (3.0, GU), atraso=.8); O = (('CanillaD', 'CanillaI', 'FiloD', 'FiloI'), ('RodillaD', 'RodillaI', 'MusloD', 'MusloI'), ('Panza',), ('Pecho', 'BrazoD', 'BrazoI', 'CodoD', 'CodoI'), ('AntebrazoD', 'AntebrazoI', 'PunoD', 'PunoI', 'Cara')); L_ = {'todo': 0.0}; [L_.update(LZ(*q)) for i, q in enumerate(O) if .80 + .15*i <= t < 2.72]
    return con(p, luz=L_, cola=meneo(p['cola'], t, 1.5, .06), viento=np.asarray(aire(t, 1.5)) + np.array([0, 5.0*pulso(t, h, h + .05, h + .25, h + .6), 0]), fx=lambda e: une(trueno(t, h, puno_(e, 'D'), .34, 0, 2.0, 6.0, piso=False), rayos_(t, h + .02, [(puno_(e, 'D'), hu(e, 'CodoD'), .8), (hu(e, 'CodoD'), hu(e, 'Pecho'), .8), (hu(e, 'Cadera'), V(.35, .02, .35), .8)], .26, 4), corona_(0, t, h + .03, (0, 0, 0), 1.25), chorro(t, h + .72, (0, .9, .7), 8, .9, 0)))
@clip('Se_calma', 2.4, 'Guardia_loop', 'Idle_loop')
def se_calma(t):
    """Baja los puños, inclina la cabeza y te deja ir."""
    A = con(RE, cab=(6, 0, 0), pecho=(-2, 0, 0)); B_ = con(RE, cadg=(6, 0, 0), panza=(6, 0, 0), pecho=(8, 0, 0), cab=(26, 0, 0), **{**SERIO, 'parp': (.92, .92), 'ceno': (6, 6)}); return con(sec(t, (0, GU), (.60, A, 'd'), (.86, A), (1.24, B_), (1.56, B_), (2.4, RE)), viento=aire(t, 1.2))
MANOS = lambda y, z: dict(D=mano((.045, y, z), 'pecho', (-.05, .97, .20), (-1, 0, 0), (1, -.55, .1), .0, pulgar=-.2), I=mano((-.045, y, z), 'pecho', (.05, .97, .20), (1, 0, 0), (-1, -.55, .1), .0, pulgar=-.2))
@clip('Saludo', 2.8, 'Idle_loop', 'Idle_loop')
def saludo(t):
    """El wai: las palmas juntas a la altura de la cara. Al que va a pelear con él, primero lo respeta."""
    a = con(RE, pecho=(-2, 0, 0), brazos=MANOS(1.16, .52)); b = con(a, cadg=(14, 0, 0), panza=(8, 0, 0), pecho=(12, 0, 0), cad=(0, -.03, -.08), cab=(30, 0, 0), brazos=MANOS(1.26, .50), **{**QUIETO, 'parp': (1.0, 1.0)}); return con(sec(t, (0, RE), (.55, a, 'd'), (.75, a), (1.20, b), (1.75, b), (2.15, a), (2.8, RE)), viento=aire(t, 1.4))
@clip('Wai_khru', 6.0, 'Idle_loop', 'Idle_loop')
def wai_khru(t):
    """Antes de pelear honra a su maestro: una rodilla, la otra, y tres reverencias. La lluvia no lo apura."""
    W0 = con(WAI, **SF, luz=dict(todo=0.0), cab=(10, 0, 0), brazos=MANOS(1.20, .52)); W1 = con(W0, cadg=(26, 0, 0), panza=(20, 0, 0), pecho=(18, 0, 0), cab=(58, 0, 0), cabp=(0, -.02, .02), brazos=MANOS(1.36, .46)); K1 = con(RE, cad=(0, -.44, -.02), cadg=(6, 0, 0), pecho=(8, 0, 0), cab=(16, 0, 0), piernas=dict(D=pie(.14, 0, .40, giro=6, rod=(.10, 0)), I=tijera((-.16, -.92, .04), (-.04, -.22, -.97), (-.02, -.94, -.10), 'cuerpo', punta=-20)), brazos=dict(D=mano((.20, .86, .44), 'cuerpo', (-.30, -.30, .90), (0, -1, 0), (1, -.4, -.2), .5), I=codo((-.50, -.84, .04), (-.10, -.90, .40), n=(.80, 0, .60), puno=1.0)))
    F_ = con(K1, cad=(0, -.36, .02), pecho=(12, 0, 0), cab=(8, 0, 0), brazos=dict(D=mano((-.06, 1.26, .46), 'pecho', (-.86, .34, .10), (-.10, -.10, -1), (1, -.7, .1), 1.0), I=K1['brazos']['I'])); C_ = [(0, RE), (.62, K1, 'd'), (.80, K1), (1.20, W0), (1.42, W0)]
    for i in range(3): a = 1.42 + .86*i; C_ += [(a + .36, W1), (a + .50, W1), (a + .86, W0)]
    return con(sec(t, *C_, (4.12, W0), (4.62, F_, 'd'), (5.05, F_), (6.0, RE)), viento=aire(t, 2.0), luz=dict(todo=1.0 if 4.70 < t < 5.02 else 0.0))
@clip('Sombra', 4.0, 'Guardia_loop', 'Guardia_loop')
def sombra(t):
    """Pelea contra la lluvia: uno, dos, codo, rodilla y canilla. Cada golpe la parte."""
    a, b, c, d, h = .20, .48, .90, 1.40, 2.10; K = con(PAT(.92, -40, .10), raiz=(0, .02, .10)); p = sec(t, (0, GU), (a, JAB(.06, L=1.10), 'a'), (a + .06, JAB(.06, L=1.10)), (b - .10, GU, 'd'), (b, CRUZ(.08, L=1.12), 'a'), (b + .07, CRUZ(.08, L=1.12)), (c - .16, con(GU, girar=(0, 0, 0), cab=(7, 0, 0)), 'd'), (c, CODO_(.10), 'a'), (c + .08, CODO_(.10)), (d - .18, GU, 'd'), (d, RODI(.06), 'a'), (d + .10, RODI(.06)), (h - .26, CARGA(.0), 'd'), (h - .16, CARGA(.0)), (h, K, 'a'), (h + .10, K), (h + .48, con(GU, cad=(0, -.14, 0)), 'd'), (4.0, GU), atraso=.45)
    return con(p, viento=aire(t, 2.0), fx=lambda e: une(recta(t, a, e, 'D', 0), recta(t, b, e, 'I', 5), estela('so3', t, c, 'FxTajo', hu(e, 'BrazoI'), hu(e, 'CodoI'), (-1, .2, -.3), .08, .18), estela('so4', t, d, 'FxGancho', hu(e, 'MusloI'), hu(e, 'RodillaI', (0, 0, .12)), (0, -1, -.2), .08, .18), estela('so5', t, h, 'FxArco', hu(e, 'MusloD'), cani(e, 'D', .9), (1, -.5, -.2), .10, .22), chorro(t, h, cani(e, 'D', .9), 8, .9, 0, (-1, .3, .4)), chispa(t, h, cani(e, 'D', .9), .5, .18, 0)))
FRENTE_ = ((.300, 2.150, .470), 'cabeza', (-.93, .30, .16), (.10, -.10, -1), (1, -.50, .15), 1.0)          # el puño contra la frente, donde falta la raya
@clip('Cuenta_rayas', 5.0, 'Idle_loop', 'Idle_loop')
def cuenta_rayas(t):
    """Se mira las siete rayas de oro, una por una: cada una es una vez que cayó. Después se toca la frente, y ahí no se prende nada."""
    O = ('BrazoD', 'BrazoI', 'PechoD', 'PechoI', 'MusloD', 'MusloI', 'CanillaD'); H = [.60 + .30*i for i in range(7)]; M = [(20, 26, 0), (20, -26, 0), (34, 10, 0), (34, -10, 0), (38, 14, 0), (38, -14, 0), (40, 12, 0)]; F_ = con(RE, cad=(-.01, -.010, 0), pecho=(-4, 4, 0), cab=(6, 2, 0), cabp=(0, .01, .03), hombros=((0, .03, .02), (0, 0, 0)), brazos=dict(D=mano(*FRENTE_), I=RE['brazos']['I'])); A = con(RE, pecho=(4, 0, 0), brazos=dict(D=codo((.62, -.70, .24), (.20, -.30, .92), n=(-.60, .60, .40), puno=.35), I=codo((-.62, -.70, .24), (-.20, -.30, .92), n=(.60, .60, .40), puno=.35)))
    C_ = [(0, RE), (.40, con(A, cab=M[0]), 'd')] + [(h + .10, con(A, cab=m, pecho=(4 + 8*(i > 3), 6*(-1)**i, 0))) for i, (h, m) in enumerate(zip(H, M))]; p = sec(t, *C_, (3.00, con(A, cab=(10, 0, 0), brazos=dict(D=codo((.60, -.60, .40), (.10, .40, .90), puno=1.0), I=RE['brazos']['I']))), (3.36, con(F_, brazos=dict(D=mano((.42, 2.10, .56), *FRENTE_[1:]), I=RE['brazos']['I'])), 'd'), (3.52, F_, 'a'), (3.70, con(F_, brazos=dict(D=mano((.40, 2.11, .55), *FRENTE_[1:]), I=RE['brazos']['I']))), (3.86, F_, 'a'), (4.30, F_), (5.0, RE)); n = sum(t >= h for h in H); L_ = {'todo': 0.0}
    if 0 < n and t < 2.90: L_.update({q[:-1] if q.startswith('Pecho') else q: 1.0 for q in O[:n]})
    return ojos(con(p, luz=L_, viento=aire(t, 2.5)), parpadea(t, .3, 2.75))
@clip('Aprieta_soga', 3.2, 'Idle_loop', 'Idle_loop')
def aprieta_soga(t):
    """Se amarra el puño: muerde la punta de la soga, tira con la cabeza y prueba el nudo contra la palma."""
    A = con(RE, cad=(0, -.03, 0), pecho=(6, -10, 0), cab=(14, 16, 6), brazos=dict(D=mano((.170, 1.520, .520), 'pecho', (-.74, .36, .10), (.10, .10, -1), (1, -.5, .1), 1.0), I=mano((-.10, 1.360, .580), 'pecho', (.80, .50, .10), (0, -.2, -1), (-1, -.6, .1), .5)), **{**SERIO, 'gruno': (.9, .9)}, boca=7); B_ = con(A, cab=(6, -14, -12), pecho=(2, -4, 0), brazos=dict(D=mano((.235, 1.440, .560), 'pecho', (-.74, .36, .10), (.10, .10, -1), (1, -.5, .1), 1.0), I=A['brazos']['I']), boca=2); C0 = con(RE, cad=(0, -.05, 0), pecho=(4, 10, 0), cab=(12, -4, 0), brazos=dict(D=codo((.70, -.30, .30), (-.30, .10, .94), puno=1.0), I=mano((-.06, 1.24, .62), 'pecho', (.60, .70, .10), (.70, -.30, -.40), (-1, -.7, .1), .05, pulgar=-.2))); C1_ = con(C0, pecho=(8, -8, 0), brazos=dict(D=mano((.030, 1.250, .660), 'pecho', (-.95, .06, .10), (0, -.2, -1), (1, -.4, -.1), 1.0), I=C0['brazos']['I'])); h = 2.10
    p = sec(t, (0, RE), (.50, A, 'd'), (.66, A), (.90, B_, 'a'), (1.06, B_), (1.20, A), (1.42, B_, 'a'), (1.58, B_), (1.92, C0, 'd'), (h, C1_, 'a'), (h + .30, C1_), (3.2, RE), atraso=.6); return con(p, viento=aire(t, 1.6), luz=LZ('PunoD', 'AntebrazoD') if h <= t < h + .45 else dict(todo=0.0), fx=lambda e: une(revienta(0, t, h, puno_(e, 'D') + V(-.08, 0, .04), .26, .17), chorro(t, h, puno_(e, 'D'), 7, .6, 0, (0, .6, .8), r=.035)))
@clip('Respira_brasas', 5.0, 'Idle_loop', 'Idle_loop')
def respira_brasas(t):
    """Levanta la cara, cierra los ojos y toma aire. Cuando lo suelta, salen brasas, y las rayas se le encienden solas."""
    A = con(RE, cad=(0, .0, 0), pecho=(-14, 0, 0), cab=(-26, 4, 3), cabp=(0, .02, -.03), brazos=dict(D=codo((.72, -.66, .16), (.36, -.76, .50), n=(-.50, .70, .40), puno=.12), I=codo((-.72, -.66, .16), (-.36, -.76, .50), n=(.50, .70, .40), puno=.12)), paz=1.0, **QUIETO); B_ = con(A, paz=0.0, cab=(-10, 0, 0), pecho=(-6, 0, 0), **SERIO); h = 2.60
    p = sec(t, (0, RE), (1.0, A), (3.20, A), (3.62, B_), (3.90, con(RE, cab=(-2, 0, 0))), (5.0, RE)); b = S_(t, 1.6); return con(suma(p, pecho=(-1.6*b, 0, 0), cab=(1.2*b, 0, 0)), respira=.5 + .5*b, viento=aire(t, 2.5), luz=dict(todo=1.0 if h <= t < h + .07 or h + .13 <= t < h + .30 or h + .40 <= t < h + .46 else 0.0))
@clip('Pega_tu', 2.6, 'Guardia_loop', 'Guardia_loop')
def pega_tu(t):
    """Baja la guardia, se golpea el pecho dos veces y espera. Pega tú primero."""
    A = con(RE, cad=(0, -.02, .02), pecho=(-10, 0, 0), cab=(-2, 0, 0), cabp=(0, .01, .04)); B0 = con(A, pecho=(-6, -8, 0), brazos=dict(D=codo((.78, -.34, .40), (-.36, .20, .90), puno=1.0), I=RE['brazos']['I'])); B1 = con(A, pecho=(-13, 2, 0), brazos=dict(D=mano((.02, 1.36, .43), 'pecho', (-.92, .26, .02), (0, -.1, -1), (1, -.4, .1), 1.0), I=RE['brazos']['I'])); a, b = .84, 1.16; p = sec(t, (0, GU), (.44, A, 'd'), (a - .14, B0), (a, B1, 'a'), (a + .06, B1), (b - .12, B0), (b, B1, 'a'), (b + .10, B1), (b + .46, con(A, brazos=dict(D=codo((.74, -.62, .20), (.30, -.50, .80), n=(-.40, .80, .40), puno=.15), I=codo((-.74, -.62, .20), (-.30, -.50, .80), n=(.40, .80, .40), puno=.15))), 'd'), (1.98, A), (2.6, GU), atraso=.6)
    return con(p, viento=aire(t, 1.3), luz=dict(todo=0.0, Pecho=1.0 if a <= t < a + .16 or b <= t < b + .28 else 0.0), fx=lambda e: une(chorro(t, a, e.en('pecho')[1](np.array([0, 1.36, .40])), 5, .5, 0, (0, .4, 1), r=.032), chorro(t, b, e.en('pecho')[1](np.array([0, 1.36, .40])), 6, .6, 6, (0, .4, 1), r=.036)))
@clip('Parate', 3.8, 'Guardia_loop', 'Guardia_loop')
def parate(t):
    """No le pega al caído. Da un paso atrás, baja los puños y le dice con la mano que se pare."""
    z = -.42; A = con(RE, raiz=(0, 0, z), cab=(16, 0, 0), mira=(0, -10), piernas=dict(D=pie(.060, 0, z + .08, giro=20), I=pie(-.060, 0, z - .06, giro=-22))); U = lambda y, zz, r: con(A, pecho=(2, -6, 0), brazos=dict(D=mano((.24, y, zz), 'cuerpo', (-.10, .10 + .5*r, .95), (0, 1, -.3), (1, -.6, -.2), .10, pulgar=-.2), I=RE['brazos']['I'])); L0, L1 = U(.96, .84, 0), U(1.36, .92, 1); p = sec(t, (0, GU), (.50, A, 'd'), (.90, L0), (1.02, L0), (1.32, L1), (1.50, L1), (1.78, L0), (2.08, L1), (2.60, L1), (3.00, A), (3.8, GU)); return ojos(con(p, viento=aire(t, 1.9)), parpadea(t, 2.7))

# ============================================================================== le pegan
GP = con(GU, cad=(0, -.05, -.05), pecho=(-13, -10, 0), cab=(-10, 8, 9), **{**FIERO, 'parp': (.92, .92), 'gruno': (1, 1)}, boca=5)
@clip('Impacto', .7, 'Guardia_loop', 'Guardia_loop')
def impacto(t):
    """Lo tocaste. La cabeza se va para atrás y vuelve sola."""
    return con(sec(t, (0, GU), (.05, GP, 'a'), (.13, GP), (.7, GU, 'd'), atraso=.4), viento=aire(t, .7), fx=lambda e: chorro(t, .03, hu(e, 'Cabeza', (0, .2, .3)), 6, .6, 0, (0, .5, -.4), r=.034))
@clip('Impacto_fuerte', 2.0, 'Guardia_loop', 'Guardia_loop')
def impacto_fuerte(t):
    """Le pegaste bien. Resbala por el agua, se queda mirando el piso, se pasa la soga por la boca y te mira distinto."""
    z = float(ks(t, (0, 0), (.30, -.62, 'd'), (1.25, -.62), (1.85, 0, 's'))); G = con(GU, piernas=pies(0, en='cuerpo')); A = con(G, cad=(0, -.24, -.04), cadg=(12, 0, 0), panza=(12, 0, 0), pecho=(16, -14, 0), cab=(34, 26, 10), brazos=dict(D=codo((.62, -.66, .20), (.10, -.60, .80), puno=1.0), I=mano((-.10, .98, .46), 'cuerpo', (.70, -.30, .20), (0, -.2, -1), (-1, -.4, .1), .8)), **{**SERIO, 'parp': (.90, .90)}); C_ = con(G, cad=(0, -.14, -.02), pecho=(10, -14, 0), cab=(12, 18, -4), brazos=dict(D=codo((.62, -.66, .20), (.10, -.60, .80), puno=1.0), I=mano((-.02, 1.660, .560), 'pecho', (.90, .10, .10), (0, -.2, -1), (-1, -.6, .1), 1.0)), **{**FIERO, 'parp': (.60, .60)}); D_ = con(C_, brazos=dict(D=C_['brazos']['D'], I=mano((-.30, 1.600, .540), 'pecho', (.60, .50, .10), (.5, -.2, -.8), (-1, -.6, .1), 1.0)), cab=(8, 24, 2))
    p = sec(t, (0, GU), (.06, con(GP, piernas=G['piernas'], cab=(-20, 14, 14)), 'a'), (.34, A, 'd'), (.62, A), (.86, C_), (1.06, D_), (1.28, con(G, **FIERO)), (2.0, G), atraso=.45); q = sube(t, 1.75, 2.0); return con(p, raiz=(0, 0, z), viento=(0, .3, 3.0*pulso(t, 0, .05, .2, .4)), fx=lambda e: une(chorro(t, .02, (0, 1.9, .4 + z), 8, .9, 0, (0, .5, -.6), r=.045), F.rayas([(V(x, .03, z + .50), (0, 0, 1), .9*pulso(t, .04, .12, .26, .44), .07) for x in (.10, -.12) if pulso(t, .04, .12, .26, .44) > .01], 0)))
AT = con(dict(LEVANTA, luz={}), **SF, luz=dict(todo=0.0), girar=(0, -18, 0), cad=(.02, -.530, .02), pecho=(20, 6, 0), cab=(40, 10, 6), mira=(0, 0), **{**SERIO, 'parp': (.90, .90), 'ceno': (8, 8)})
@clip('Aturdido_loop', 2.0)
def aturdido(t):
    """Una rodilla y un puño en el piso. No está vencido: está contando."""
    b = S_(t, 2.0); return con(suma(AT, pecho=(3.0*b, 0, 0), cab=(-2.0*b, 0, 3*S_(t, 2.0, .3)), cad=(0, .012*b, 0)), respira=.5 + .5*b, boca=5 + 3*b, viento=aire(t), cola=meneo(AT['cola'], t, 2.0, .04, 0, 0))
@clip('Se_levanta', 2.8, 'Aturdido_loop', 'Guardia_loop')
def se_levanta(t):
    """Siempre se levanta. El puño empuja el piso, las rayas se encienden y sube mirándote."""
    A = con(AT, cab=(4, 14, 4), **FIERO, luz=dict(todo=1.0)); M = con(GU, girar=(0, -20, 0), cad=(0, -.30, .02), cadg=(18, 0, 0), panza=(12, 0, 0), pecho=(16, 0, 0), cab=(4, 18, 0), brazos=dict(D=codo((.56, -.70, .30), (-.10, -.50, .84), puno=1.0), I=codo((-.60, -.74, .10), (-.10, -.80, .56), puno=1.0)), luz=dict(todo=1.0), **FIERO); T_ = con(GU, girar=(0, -16, 0), cad=(0, .0, 0), pecho=(-6, 0, 0), cab=(6, 14, 0), brazos=dict(D=codo((.66, -.70, .10), (.06, -.80, .56), n=(-.8, 0, .6), puno=1.0), I=codo((-.66, -.70, .10), (-.06, -.80, .56), n=(.8, 0, .6), puno=1.0)), luz=dict(todo=1.0), **{**GOLPEA, 'boca': 10}); h = .62
    p = sec(t, (0, AT), (.36, con(A, cad=(.02, -.550, .02))), (h, A, 'a'), (1.20, M), (1.80, T_, 'd'), (2.10, T_), (2.8, GU), atraso=.6); return con(p, luz=dict(todo=1.0 if .36 < t < 2.50 else 0.0), viento=np.asarray(aire(t, 1.4)) + np.array([0, 4*pulso(t, h, h + .1, h + .4, h + .8), 0]), fx=lambda e: une(corona_(0, t, h, (-.50, 0, .60), .9), rayos_(t, h, [(V(-.50, .03, .60), V(-.50 + 1.1*math.sin(a), .02, .60 + 1.1*math.cos(a))) for a in (.4, 1.9, 3.5, 5.0)], .30, 0), chorro(t, h, (-.5, .1, .6), 8, .8, 0, (0, 1, .2))))
@clip('Victoria', 5.6, 'Guardia_loop', 'Idle_loop')
def victoria(t):
    """No celebra. Saluda al que cayó, levanta el brazo y el rayo le deja una raya nueva. La mira, cierra el puño y sigue."""
    h = 86/30; a = con(RE, brazos=MANOS(1.16, .52), cab=(10, 0, 0)); b = con(a, cadg=(14, 0, 0), panza=(8, 0, 0), pecho=(12, 0, 0), cad=(0, -.03, -.08), cab=(32, 0, 0), brazos=MANOS(1.26, .50), **{**QUIETO, 'parp': (1.0, 1.0)}); AL = con(RE, girar=(0, -12, 0), pecho=(-12, -4, 5), cab=(-12, 12, 0), hombros=((0, .08, .02), (0, 0, 0)), brazos=dict(D=codo((.36, .92, .10), (.02, .99, .06), (0, 1, .04), (-.3, 0, -1), puno=.10, est=1.06), I=RE['brazos']['I'])); GO = con(AL, cad=(0, -.10, 0), pecho=(-2, -4, 5), cab=(14, 12, 0), brazos=dict(D=dict(AL['brazos']['D'], puno=1.0), I=RE['brazos']['I']), **{**GOLPEA, 'boca': 6}); MI = con(RE, pecho=(4, -6, 0), cab=(24, 20, 0), brazos=dict(D=codo((.62, -.42, .56), (-.44, .56, .66), n=(-.30, .20, -.90), puno=.30), I=RE['brazos']['I'])); M2 = con(MI, cab=(14, 14, 0), brazos=dict(D=dict(MI['brazos']['D'], puno=1.0), I=RE['brazos']['I']))
    p = sec(t, (0, GU), (.55, RE, 'd'), (.90, a), (1.24, b), (1.66, b), (1.96, a), (2.46, AL, 'd'), (h, AL), (h + .06, GO, 'a'), (h + .40, GO), (h + .90, MI), (4.42, MI), (4.58, M2, 'a'), (4.90, M2), (5.6, RE)); L_ = dict(todo=1.0) if h <= t < h + .30 else LZ('BrazoD', 'AntebrazoD', 'CodoD') if t < h + 1.6 and t > h else dict(todo=0.0)
    return con(p, luz=L_, viento=np.asarray(aire(t, 2.8)) + np.array([0, 4*pulso(t, h, h + .05, h + .3, h + .6), 0]), fx=lambda e: une(trueno(t, h, puno_(e, 'D'), .34, 0, 2.0, 6.0, piso=False), rayos_(t, h + .02, [(puno_(e, 'D'), hu(e, 'CodoD'), .8), (hu(e, 'CodoD'), hu(e, 'BrazoD'), .8)], .26, 4), corona_(0, t, h + .03, (0, 0, 0), 1.0)))
T_MU = 11.0; T_LLENA = 6.9
TEND = con(RE, raiz=(0, -.630, .30), girar=(-88, 0, 0), cad=(0, 0, 0), cadg=(0, 0, 0), panza=(2, 0, 0), pecho=(0, 0, 0), cab=(25, 12, 4), paz=1.0, **{**QUIETO, 'ceno': (0, 0), 'cejas': ((.006, -5), (.006, -5))}, llena=1.0, piernas=dict(D=tijera((.20, -.97, -.12), (.05, -.97, -.20), (.42, .02, .90), 'cuerpo'), I=tijera((-.26, -.90, .30), (-.05, -.86, -.50), (-.40, .30, .86), 'cuerpo')), brazos=dict(D=mano((.08, 1.30, .43), 'pecho', (-.90, .10, .10), (0, -.1, -1), (1, -.6, .1), .25), I=codo((-.84, -.44, -.30), (-.62, -.78, -.02), n=(.10, .30, .94), puno=.12)), cola=[(.34, .74, -.26), (.82, .62, -.28), (1.24, .76, -.30), (1.46, 1.14, -.30), (1.38, 1.58, -.30)])
@clip('Muerte', T_MU, 'Guardia_loop', None)
def muerte(t):
    """Cae en una rodilla. Se levanta. Vuelve a caer y ya no quiere. Te mira, te saluda, y el rayo le llena la raya que faltaba. Entonces se acuesta, por primera vez."""
    K1 = con(AT, cab=(26, 14, 6)); M = con(GU, girar=(0, -20, 0), cad=(0, -.24, .02), cadg=(16, 0, 0), panza=(12, 0, 0), pecho=(18, 0, 4), cab=(16, 18, 6), brazos=dict(D=codo((.56, -.76, .20), (-.10, -.80, .56), puno=.9), I=mano((-.20, .72, .40), 'cuerpo', (.10, -.70, .60), (0, -.8, -.6), (-1, -.2, .2), .3)), **{**SERIO, 'gruno': (1, 1)}); K2 = con(AT, cad=(.02, -.545, .02), pecho=(26, 6, 0), cab=(46, 10, 0), **{**SERIO, 'parp': (.95, .95)})
    S0 = con(WAI, **SF, luz=dict(todo=0.0), paz=0.0, cadg=(2, 0, 0), panza=(2, 0, 0), pecho=(6, 0, 0), cab=(20, 0, 0), brazos=dict(D=mano((.26, .74, .50), 'cuerpo', (-.10, -.40, .90), (0, -1, 0), (1, -.4, -.2), .35), I=mano((-.26, .74, .50), 'cuerpo', (.10, -.40, .90), (0, -1, 0), (-1, -.4, -.2), .35)), **{**SERIO, 'parp': (.70, .70), 'ceno': (5, 5), 'cejas': ((.002, 0), (.002, 0))}); S1 = con(S0, cab=(-2, 0, 0), pecho=(-2, 0, 0), **{**SERIO, 'parp': (.40, .40), 'ceno': (2, 2), 'cejas': ((.004, -2), (.004, -2))}); W0 = con(S1, brazos=MANOS(1.20, .52)); W1 = con(W0, cadg=(14, 0, 0), panza=(12, 0, 0), pecho=(14, 0, 0), cab=(44, 0, 0), brazos=MANOS(1.32, .48), parp=(1.0, 1.0)); L0 = con(S1, pecho=(-10, 0, 0), cab=(-24, 0, 0), brazos=dict(D=codo((.52, -.80, .20), (.20, -.70, .66), n=(-.40, .80, .40), puno=.10), I=codo((-.52, -.80, .20), (-.20, -.70, .66), n=(.40, .80, .40), puno=.10))); Z0 = con(L0, girar=(-34, 0, 0), raiz=(0, -.10, -.02), pecho=(6, 0, 0), cab=(-30, 0, 0), brazos=dict(D=L0['brazos']['D'], I=codo((-.60, -.60, -.50), (-.30, -.80, -.30), n=(.4, .2, .8), puno=.12)), piernas=dict(D=tijera((.24, .10, .96), (.06, -.80, -.55), (.10, -.30, .90), 'cuerpo'), I=tijera((-.24, .16, .95), (-.06, -.84, -.50), (-.10, -.30, .90), 'cuerpo')), llena=1.0)
    p = sec(t, (0, GU), (.07, GP, 'a'), (.20, GP), (.70, K1, 'a'), (1.35, K1), (2.05, M), (2.35, M), (2.80, K2, 'a'), (3.50, K2), (4.10, S0), (4.50, S0), (4.90, S1), (5.20, S1), (5.55, W0), (5.95, W1), (6.30, W1), (6.65, W0), (T_LLENA, L0, 'd'), (7.90, L0), (8.60, Z0, 's'), (9.50, TEND, 's'), (T_MU, TEND), atraso=.9); k = sube(t, T_LLENA, T_LLENA + .10); L_ = 1.0 if .70 <= t < .80 or .90 <= t < 1.02 or 1.40 < t < 2.50 or T_LLENA <= t < 7.70 else 0.0
    return con(p, llena=k, paz=p['paz'] if t > 7.6 else 0.0, luz=dict(todo=L_), respira=.5 + .5*S_(t, 2.4)*(t > 4), viento=np.asarray(aire(t, 2.2))*(1 - sube(t, 6.6, 7.6)*.85), fx=lambda e: une(corona_(0, t, .70, (-.4, 0, .5), .8), chorro(t, .70, (-.5, .1, .6), 6, .6, 0, (0, 1, .2)), corona_(1, t, 2.80, (-.4, 0, .5), 1.0), chorro(t, 2.80, (-.5, .1, .6), 8, .7, 0, (0, 1, .2)), trueno(t, T_LLENA, hu(e, 'Cabeza', (0, .36, .36)), .40, 0, 1.6, 6.0, piso=False), corona_(0, t, T_LLENA + .03, (0, 0, 0), 1.3, .6), corona_(1, t, 9.42, (0, 0, -.6), 1.1, .6), chorro(t, 9.42, (0, .1, -.6), 10, .7, 0, (0, 1, 0))))
@clip('Derrotado_loop', 4.0)
def derrotado(t):
    """En el suelo, de cara al cielo, con la mano en el pecho. Duerme."""
    b = S_(t, 4.0); return con(suma(TEND, pecho=(-1.2*b, 0, 0)), llena=1.0, respira=.5 + .5*b, viento=(.3, 0, 0))
