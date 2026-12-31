"""La vida de Nin: reposo, guardia, marchas, disciplina, reacciones y muerte. Los ataques están en pantera_ataques.py.

Cada animación es f(t) -> postura (ver pantera_actor.py). CLIPS = [(nombre, segundos, f)]. Atributos de cada función: previo = de qué bucle sale, vuelve = a cuál llega.
Quién es: no habla, saluda antes de pegar y no le pega al caído. Lo único que no controla es la sonrisa cuando alguien, por fin, le pega bien.

Se cierra en la muerte: le queda una sola chispa, la suelta y la mira subir. Muere de rodillas: ni muerto se cae.
"""
import math
from pantera_actor import *
from pantera_posturas import *
import pantera_fx as F
CLIPS = []; T_ID, T_GU, T_CA, T_CO = 4.0, 1.2, 1.2, .60
def clip(n, d, previo=None, vuelve=None):
    def deco(f): f.previo, f.vuelve = previo, vuelve; CLIPS.append((n, d, f)); return f
    return deco
S_ = lambda t, T, f=0.0: math.sin(TAU*(t/T + f)); sn = con
GU = con(GUARDIA, corona=None); RE = REPOSO; SERIO = dict(ceno=(9, 9), cejas=((-.002, 5), (-.002, 5)), parp=(.40, .40), bajo=(.66, .66), pup=(.42, 1.05)); FIERO = {k: v for k, v in BRAVA.items() if k != 'orejas'}
def parpadea(t, *C): return max([0.0] + [campana(t, c, .085) for c in C])
def ojos(p, k):
    """Cierra los ojos: k de 0 a 1."""
    q = np.asarray(p['parp'], float); return con(p, parp=tuple(q*(1 - k) + 1.0*k), bajo=tuple(np.asarray(p['bajo'], float)*(1 - .4*k)))
def meneo(P, t, T, a=.05, f=0.0, alto=.02):
    """La cola nunca está quieta: una onda que crece hacia la punta."""
    n = len(P); return [tuple(np.asarray(q, float) + np.array([a*((i + 1)/n)**1.4*S_(t, T, f - .13*i), alto*((i + 1)/n)**1.4*S_(t, T, f + .25 - .13*i), .4*a*((i + 1)/n)*S_(t, T, f + .4 - .13*i)])) for i, q in enumerate(P)]
def respira(p, t, T=2.0, k=1.0, f=0.0):
    b = S_(t, T, f); return con(suma(p, pecho=(-1.3*b*k, 0, 0), cab=(.9*b*k, 0, 0), cad=(0, .004*b*k, 0)), respira=.5 + .5*b*k, hombros=tuple(tuple(np.asarray(h, float) + np.array([0, .010*b*k, 0])) for h in p['hombros']))

# ============================================================================== bucles
@clip('Idle_loop', T_ID)
def idle(t):
    p = respira(RE, t); y = 7*S_(t, T_ID) + 2*S_(t, T_ID/2, .1); p = suma(p, cab=(1.2*S_(t, T_ID/2, .3), y, -.8*S_(t, T_ID)), cad=(.010*S_(t, T_ID, .1), 0, 0), cadg=(0, 0, .8*S_(t, T_ID, .1)), mira=(5*S_(t, T_ID, .08), 0)); k = campana(t, 2.55, .13) + campana(t, 2.78, .10)
    return ojos(con(p, cola=meneo(RE['cola'], t, T_ID/2, .085), orejas=((0, -14*k), (3*S_(t, T_ID), 0))), parpadea(t, 1.05, 3.40))
def guardia(t):
    """El ritmo del Muay Thai: el peso va y viene y el pie de adelante marca el compás."""
    u = (t/T_GU) % 1; b = abs(math.sin(TAU*u)); a = S_(t, T_GU); toca = campana(u, .30, .17); p = con(GU, piernas=dict(D=pie(.060, .055*toca, .200, talon=8 + 16*toca, giro=-4, punta=-10*toca), I=pie(-.080, 0, -.200, talon=26 + 5*b, giro=-34)))
    p = suma(p, cad=(-.022*toca + .008*a, .020*b - .004, -.012*toca), cadg=(0, 2.0*a, 1.6*toca), pecho=(1.2*a, -2.4*a, 0), cab=(-.8*b, .8*a, -1.0*toca)); h = lambda s, q, f: puno(s, tuple(np.asarray(q, float) + np.array([.008*S_(t, T_GU, f), .016*S_(t, T_GU, f + .2), .014*S_(t, T_GU, f + .45)])))
    return ojos(con(p, brazos=dict(D=h(1, (.330, 1.500, .600), 0.0), I=h(-1, (.300, 1.400, .520), .5)), respira=.5 + .5*S_(t, T_GU), cola=meneo(COLA_G, t, T_GU, .060)), 0.0)
clip('Guardia_loop', T_GU)(guardia)
def _pisa(u, L, alto, ap, x, s, giro_=8, tal=34, rod=(0, 0)):
    """Un pie en su ciclo: apoya de adelante hacia atrás, despega el talón y vuelve por el aire."""
    u = u % 1
    if u < ap: q = u/ap; z = L*(.5 - q); ta = -10*(1 - sube(q, 0, .16)) + tal*sube(q, .62, 1.0); return pie(s*x, 0, z, talon=ta, giro=s*giro_, rod=rod)
    q = (u - ap)/(1 - ap); w = q*q*(3 - 2*q); z = L*(-.5 + w); return pie(s*x, alto*math.sin(math.pi*q**.85), z, talon=tal*(1 - sube(q, 0, .62)) - 10*sube(q, .55, 1), giro=s*giro_, punta=14*campana(q, .25, .25), rod=rod)
VEL = dict(Caminar_loop=.50/(.62*T_CA), Correr_loop=.84/(.38*T_CO))
@clip('Caminar_loop', T_CA)
def caminar(t):
    """Anda como pantera: hombros pesados que se turnan y la cabeza quieta, clavada en lo suyo."""
    u = t/T_CA; a = math.cos(TAU*u); b = math.cos(2*TAU*u); br = lambda s, f: codo((s*.50, -.86, .10 + .40*f), (s*.16, -.86, .46 + .34*f), n=(-s*.75, 0, .65), puno=.9)
    p = con(RE, cad=(-.034*S_(t, T_CA, .06), -.030 + .016*b, .02), cadg=(5, 9*a, 3.2*S_(t, T_CA, .06)), panza=(2, -6*a, -1.4*S_(t, T_CA, .06)), pecho=(4, -11*a, -2.6*S_(t, T_CA, .04)), cab=(7, 1.2*a, 0), piernas=dict(D=_pisa(u, .50, .085, .62, -.055, 1, 6), I=_pisa(u + .5, .50, .085, .62, -.055, -1, 6)), brazos=dict(D=br(1, -a), I=br(-1, a)),
            hombros=((0, .034*S_(t, T_CA, .20), .026*-a), (0, -.034*S_(t, T_CA, .20), .026*a)), respira=.5 + .5*S_(t, T_CA)); return con(p, cola=meneo([(-.02, .78, -.42), (-.05, .58, -.78), (-.06, .66, -1.16), (-.04, .98, -1.36), (-.02, 1.30, -1.36)], t, T_CA, .20, .1), orejas=((2, 3*b), (2, -3*b)))
@clip('Correr_loop', T_CO)
def correr(t):
    u = t/T_CO; a = math.cos(TAU*u); b = math.cos(2*TAU*u); br = lambda s, f: codo((s*.46, -.78 + .16*max(0, f), .12 + .80*f), (s*.02, .20 + .50*max(0, f), .86), n=(-s*1, 0, .2), puno=1.0)
    p = con(GU, cad=(0, -.050 - .034*math.cos(2*TAU*(u - .10)), .05), cadg=(17, 14*a, 0), panza=(5, -9*a, 0), pecho=(9, -17*a, 0), cab=(9, 0, 0), cabp=(0, 0, .02), piernas=dict(D=_pisa(u, .84, .26, .38, -.075, 1, 2, 58), I=_pisa(u + .5, .84, .26, .38, -.075, -1, 2, 58)), brazos=dict(D=br(1, -a), I=br(-1, a)), respira=.5 + .5*S_(t, T_CO), orejas=((26, 14), (26, 14)), viento=(0, 0, -3.4))
    return con(p, cola=meneo([(0, .90, -.46), (0, .92, -.88), (0, 1.00, -1.28), (0, 1.12, -1.62), (0, 1.26, -1.84)], t, T_CO, .10, 0, .07))

# ============================================================================== la pelea empieza y termina con respeto
CO_Y = 2.02          # alto del mongkhon puesto
_dos = lambda y, z, x=.330, **k: dict(D=mano((x, y, z), 'cuerpo', (-.55, .60, .20), (-1, -.1, 0), (1, -.5, .1), k.get('puno', .45), pulgar=.3), I=mano((-x, y, z), 'cuerpo', (.55, .60, .20), (1, -.1, 0), (-1, -.5, .1), k.get('puno', .45), pulgar=.3))
def _vuela_corona(t, a, b):
    """La tira para atrás sin mirar: da dos vueltas y cae en el poste."""
    u = lim((t - a)/(b - a)); p0, p1 = np.array([.42, 1.98, -.18]), np.array([2.95, 1.42, -3.28]); q = p0 + (p1 - p0)*u + np.array([0, 1.75*4*u*(1 - u), 0]); s = 1 + (.74 - 1)*sube(u, .5, 1); w = lim((t - b)/.45)
    return lugar('mundo', tuple(q + np.array([0, .10*(1 - w)*(t > b), 0])), (4 + 340*(1 - u) + 14*(1 - w)*math.sin(26*w)*(t > b), 60*u, 12 + 10*(1 - w)*math.cos(22*w)*(t > b)), s)
@clip('Te_vio', 3.2, 'Idle_loop', 'Guardia_loop')
def te_vio(t):
    A = con(RE, cab=(-4, 0, 0), **{**SERIO, 'parp': (.18, .18), 'pup': (.26, 1.10)}, orejas=((-8, -6), (-8, -6)), pecho=(-6, 0, 0)); B_ = con(RE, cab=(14, 0, 0), brazos=_dos(2.02, .06), **SERIO, corona='nin'); C_1 = con(RE, cab=(4, 0, 0), brazos=_dos(2.20, .20), **SERIO, corona=lugar('cuerpo', (0, 2.24, .18), (-14, 0, 0))); D_ = con(RE, cad=(0, -.03, 0), pecho=(14, 0, 0), cab=(34, 0, 0), brazos=_dos(1.46, .66), **{**SERIO, 'parp': (.92, .92)}, corona=lugar('cuerpo', (0, 1.50, .70), (56, 0, 0)))
    tira = con(RE, girar=(0, -10, 0), pecho=(-4, 26, 0), cab=(6, -8, 0), brazos=dict(D=mano((.52, 2.02, -.22), 'cuerpo', (.1, .8, -.6), (0, .4, -1), (1, 0, .4), .1), I=codo((-.50, -.84, .1), (.16, .10, .95), puno=1.0)), **SERIO, corona=None); carga = con(tira, pecho=(4, -20, 0), brazos=dict(D=mano((.24, 1.42, .56), 'cuerpo', (-.4, .5, .7), (-.3, .3, -1), (1, -.6, 0), .4)))
    p = sec(t, (0, RE), (.16, A, 'd'), (.46, A), (.82, B_), (1.06, C_1), (1.40, D_, 'd'), (1.72, D_), (1.96, carga), (2.16, tira, 'a'), (2.34, tira), (2.74, GU, 'd'), (3.2, GU)); k = sube(t, 2.40, 2.75)
    if t < .84: p = con(p, corona='nin')
    elif t < 1.72: p = con(p, corona=cadena_c(t, lugar('cabeza', PC()), (.84, 1.06, C_1['corona']), (1.06, 1.40, D_['corona'])))
    elif t < 2.14: p = con(p, corona=cadena_c(t, D_['corona'], (1.72, 1.94, lugar('D', (0, .10, .22), (70, 0, 0), .94))))
    else: p = con(p, corona=_vuela_corona(t, 2.14, 2.76))
    return con(p, gruno=(k, k), **({} if t < 2.4 else {'cola': meneo(COLA_G, t - 3.2, T_GU, .060*k)}))
def PC():
    """Dónde va el mongkhon cuando está puesto: el pivote de la pieza, ya agrandada la cabeza."""
    import pantera_ropa as R; from pantera import KCAB; c = K.HC + V(0, -.15, -.05); return tuple(c + (np.asarray(R.CM) - c)*KCAB)
def cadena_c(t, A, *pasos):
    for a, b, B_ in reversed(pasos):
        if t >= b: return B_
        if t > a: i = [q[2] is B_ for q in pasos].index(True); w = sube(t, a, b); return [(1 - w, pasos[i - 1][2] if i else A), (w, B_)]
    return A
@clip('Se_calma', 2.6, 'Guardia_loop', 'Idle_loop')
def se_calma(t):
    baja = con(RE, pecho=(6, 0, 0), cab=(16, 0, 0), brazos=dict(D=codo((.50, -.84, .10), (-.05, -.60, .78), puno=.7), I=codo((-.50, -.84, .10), (.05, -.60, .78), puno=.7)), **{**SERIO, 'parp': (.8, .8)}, corona=None); saca = con(RE, pecho=(2, 16, 0), cab=(6, 0, 0), brazos=dict(D=mano((.46, 1.00, -.30), 'cuerpo', (.1, -.6, -.7), (-.6, 0, -.6), (1, 0, -.6), .5), I=codo((-.50, -.84, .04), (-.10, -.92, .36), puno=.8)), **SERIO, corona=lugar('cuerpo', (.40, .92, -.40), (80, 0, 10), .9)); trae = con(RE, cab=(12, 0, 0), brazos=_dos(1.70, .62), **SERIO, corona=lugar('cuerpo', (0, 1.74, .60), (40, 0, 0))); pone = con(RE, cab=(16, 0, 0), brazos=_dos(2.04, .10), **{**SERIO, 'parp': (.9, .9)}, corona='nin'); reza = con(RE, pecho=(6, 0, 0), cab=(20, 0, 0), brazos=REZA(1.17, .54), **{**SERIO, 'parp': (.95, .95)})
    p = sec(t, (0, GU), (.40, baja, 'd'), (.72, saca), (1.06, trae), (1.36, pone), (1.52, pone), (1.80, reza, 'd'), (2.10, reza), (2.6, RE)); co = None if t < .66 else cadena_c(t, saca['corona'], (.76, 1.06, trae['corona']), (1.06, 1.36, lugar('cabeza', PC()))) if t < 1.36 else 'nin'; return con(p, corona=co)
@clip('Saluda', 2.8, 'Idle_loop', 'Idle_loop')
def saluda(t):
    a = con(RE, pecho=(-3, 0, 0), brazos=REZA(1.16, .54), **SERIO); b = con(a, cadg=(16, 0, 0), panza=(6, 0, 0), pecho=(12, 0, 0), cad=(0, -.03, -.06), cab=(40, 0, 0), brazos=REZA(1.26, .52), **{**SERIO, 'parp': (1, 1)}); return sec(t, (0, RE), (.55, a, 'd'), (.80, a), (1.25, b), (1.75, b), (2.25, a), (2.8, RE))

# ============================================================================== la disciplina
@clip('Espera', 3.6, 'Guardia_loop', 'Guardia_loop')
def espera(t):
    """No le pega al caído: se cruza de brazos y espera, con la punta de la cola contando."""
    E = con(ESPERA, corona=None); k = pulso(t, .5, .8, 3.0, 3.2); p = sec(t, (0, GU), (.55, E, 'd'), (3.0, E), (3.6, GU)); p = respira(p, t, 1.8, k); q = abs(S_(t, 1.2)); c = [(-.05, .76, -.42), (-.38, .46, -.62), (-.78, .24, -.62), (-1.08, .22 + .20*q, -.46), (-1.20, .16 + .46*q, -.30)]
    return ojos(con(p, cola=[tuple(np.asarray(a)*(1 - k) + np.asarray(b)*k) for a, b in zip(p['cola'], c)], cejas=((-.002, 5), (-.002 + .010*pulso(t, 1.4, 1.6, 2.5, 2.8), 5 - 12*pulso(t, 1.4, 1.6, 2.5, 2.8)))), parpadea(t, 1.15, 2.7)*k)
@clip('Te_invita', 2.3, 'Guardia_loop', 'Guardia_loop')
def te_invita(t):
    """La mano adelante, la palma arriba y dos dedos: ven."""
    d = lambda pu, dy=0: con(GU, girar=(0, -30, 0), cad=(0, -.04, -.02), pecho=(-6, 14, 0), cab=(-6, 20, 5), piernas=dict(D=pie(.06, 0, .24, giro=0), I=pie(-.08, 0, -.18, talon=10, giro=-34)), brazos=dict(D=mano((.36, 1.32 + dy, .98), 'cuerpo', (-.05, .10 + .4*pu, 1), (.05, 1, -.10), (.9, -1, 0), pu, pulgar=.1), I=codo((-.62, -.70, -.20), (.30, -.42, .62), puno=.9)), **{**SERIO, 'parp': (.52, .52), 'gruno': (0, .9)})
    return sec(t, (0, GU), (.45, d(.05), 'd'), (.70, d(.02)), (.86, d(.85, .03)), (1.04, d(.05)), (1.20, d(.88, .03)), (1.40, d(.10)), (1.72, d(.10)), (2.3, GU))
@clip('Se_venda', 3.4, 'Idle_loop', 'Idle_loop')
def se_venda(t):
    """Aprieta la soga con los dientes."""
    m = lambda x, y, z, tx=0, ty=0, b=0, **k: con(RE, pecho=(6, -10, 0), cab=(16 + ty, 8 + tx, -6), boca=b, **{**SERIO, 'parp': (.56, .56), **k}, brazos=dict(D=mano((x, y, z), 'cuerpo', (-.92, .30, .16), (0, -.3, -1), (1, -.5, .2), 1.0), I=codo((-.52, -.80, .20), (.36, -.10, .92), puno=.6))); a = m(.02, 1.36, .70); b = m(.05, 1.46, .66, b=14, gruno=(1, 1)); c = m(.05, 1.47, .66, b=2, gruno=(1, 1)); d = m(.10, 1.34, .70, 22, -10, 2, gruno=(1, 1), aprieta=0.0); mira_ = con(RE, pecho=(0, -6, 0), cab=(20, 14, 0), brazos=dict(D=mano((.30, 1.34, .66), 'cuerpo', (-.10, .95, .30), (-.2, .3, -1), (1, -1, 0), 1.0), I=codo((-.52, -.84, .04), (-.16, -.92, .36), puno=1.0)), **SERIO); ab = con(mira_, brazos=dict(D=mano((.30, 1.34, .66), 'cuerpo', (-.10, .95, .30), (-.2, .3, -1), (1, -1, 0), .05)))
    q = pulso(t, 2.42, 2.52, 2.85, 3.1); return con(sec(t, (0, RE), (.55, a, 'd'), (.80, b), (.95, c, 'a'), (1.22, d, 'd'), (1.36, c), (1.62, d, 'd'), (1.82, d), (2.12, ab, 'd'), (2.30, ab), (2.46, mira_, 'a'), (2.86, mira_), (3.4, RE)), luz=dict(PunoD=q, BrazoD=q))
@clip('Cruje', 2.8, 'Idle_loop', 'Guardia_loop')
def cruje(t):
    """El cuello a un lado, al otro y los nudillos."""
    n = lambda z, **k: con(RE, pecho=(-4, 0, -z*.14), cab=(4, z*.25, z), hombros=((0, .02 + .03*(z > 0), 0), (0, .02 + .03*(z < 0), 0)), corona=None, **{**SERIO, **k}); f = lambda z, b=1.0: con(RE, pecho=(4, 0, 0), cab=(12, 0, 0), brazos=dict(D=mano((.150 + .05*z, 1.36, .58), 'pecho', (-1, .12, .16), (.05, .3, -1), (1, .25, .1), b), I=mano((-.150 - .05*z, 1.36, .58), 'pecho', (1, .12, .16), (-.05, .3, -1), (-1, .25, .1), b)), hombros=((0, .05, .02), (0, .05, .02)), corona=None, **{**FIERO, 'gruno': (.4, .4)})
    p = sec(t, (0, con(RE, corona='nin')), (.45, n(-26, parp=(.7, .7))), (.60, n(-31), 'a'), (.80, n(-28)), (1.12, n(26, parp=(.7, .7))), (1.26, n(31), 'a'), (1.42, n(28)), (1.82, f(1)), (1.94, f(0), 'a'), (2.20, f(.15)), (2.8, GU), atraso=.4); return con(p, corona='nin' if t < .02 else None)
def _golpe_s(b, **k): return con(GU, **{'girar': (0, -18, 0), 'cad': (-.01, -.080, .02), **k}, brazos=b)
@clip('Sombra', 3.6, 'Guardia_loop', 'Guardia_loop')
def sombra(t):
    """Boxea con su sombra: uno, dos, gancho, codo, rodilla y canilla."""
    jab = con(PUNO, corona=None, luz={}, viento=(0, 0, 0)); rec = _golpe_s(dict(D=puno(1, (.34, 1.44, .52)), I=codo((-.40, -.10, .92), (.34, .16, .92), n=(.3, -1, .1), puno=1.0, est=1.06)), girar=(0, 10, 0), pecho=(6, 32, 0), cab=(6, -12, 0), piernas=dict(I=pie(-.05, 0, -.14, talon=36, giro=6))); gan = _golpe_s(dict(D=codo((.92, -.06, .40), (-.62, .10, .80), n=(-.8, 0, -.6), puno=1.0), I=puno(-1, (.30, 1.46, .48))), girar=(0, -26, 0), pecho=(6, -30, 4), cab=(6, 26, 0)); cod = _golpe_s(dict(I=codo((-.80, .26, .60), (.60, -.24, .74), n=(.2, -.9, -.2), puno=1.0), D=puno(1, (.36, 1.40, .46))), girar=(0, 14, 0), pecho=(4, 28, -4), cab=(4, -20, 0)); rod = con(VOLADOR, raiz=(0, 0, .06), girar=(0, 6, 0), eje=(0, .9, 0), cad=(0, .02, .04), corona=None, luz=dict(RodillaI=1, MusloI=1), fx={}, viento=(0, 0, 0), piernas=dict(I=tijera((-.10, .24, .97), (.04, -.80, -.60), (0, -.95, .10), 'cuerpo', punta=24), D=pie(0, 0, .05, talon=22, giro=16)), pecho=(4, 6, 0), cab=(6, 0, 0)); can = con(CANILLAZO, corona=None, fx={}, luz=dict(FiloD=1, CanillaD=1), raiz=(.04, 0, 0))
    return con(sec(t, (0, GU), (.18, jab, 'a'), (.30, GU, 'd'), (.46, rec, 'a'), (.62, GU, 'd'), (.82, gan, 'a'), (.98, GU, 'd'), (1.16, cod, 'a'), (1.34, GU, 'd'), (1.62, rod, 'a'), (1.76, rod), (2.02, GU, 'd'), (2.20, con(GU, girar=(0, -52, 0), cad=(0, -.09, 0))), (2.42, can, 'a'), (2.56, can), (2.92, GU, 'd'), (3.6, GU), atraso=.55), corona=None)
LOTO = con(cad=(0, -.640, -.02), pecho=(-1, 0, 0), cab=(6, 0, 0), paz=1.0, cejas=((0, 3), (0, 3)), piernas=dict(D=tijera((.86, .08, .50), (-.86, -.20, .46), (-.9, .1, .3), 'cuerpo'), I=tijera((-.86, .08, .50), (.90, -.02, .40), (.9, .3, .2), 'cuerpo')), brazos=dict(D=codo((.46, -.80, .30), (.06, -.20, .96), n=(0, 1, .1), puno=.30, pulgar=.5), I=codo((-.46, -.80, .30), (-.06, -.20, .96), n=(0, 1, .1), puno=.30, pulgar=.5)), cola=[(-.10, .20, -.40), (-.50, .10, -.50), (-.90, .10, -.22), (-1.02, .10, .22), (-.80, .14, .58)])
@clip('Medita', 6.0, 'Idle_loop', 'Idle_loop')
def medita(t):
    """Medita con la corriente caminándole por el cuerpo. Abre la mano, la junta en la palma, la mira con un ojo y la apaga cerrando el puño."""
    pal = lambda y, z, pu, **k: con(LOTO, brazos=dict(D=mano((.36, y, z), 'mundo', (-.18, .10, .98), (-.10, 1, -.05), (1, -.8, 0), pu, pulgar=pu*.8)), **k); A = pal(.80, .62, .12, cab=(10, 0, 0)); ve = con(pal(.84, .64, .10, cab=(18, 10, 4), mira=(6, -10)), paz=0.0, **{**SERIO, 'parp': (.42, 1.0), 'bajo': (.66, .9)}); ci = con(pal(.84, .64, 1.0, cab=(12, 6, 2)), paz=0.0, **{**SERIO, 'parp': (.44, .60), 'bajo': (.66, .8)})
    p = sec(t, (0, RE), (.80, LOTO, 'd'), (2.40, LOTO), (2.90, A, 'd'), (3.20, A), (3.45, ve, 'd'), (4.02, ve), (4.12, ci, 'a'), (4.45, ci), (4.95, LOTO), (5.25, con(LOTO, paz=0.0)), (6.0, RE), atraso=.5); return con(respira(p, t, 2.6, pulso(t, .8, 1.0, 5.0, 5.4)), orejas=((0, -10*campana(t, 1.5, .1)), (0, -10*campana(t, 2.05, .1))))
@clip('Prueba_la_chispa', 4.4, 'Idle_loop', 'Idle_loop')
def prueba_la_chispa(t):
    """Choca los nudillos, separa los puños y mira lo que queda entre los dos. Después te mira a ti."""
    pu = lambda x, y, z: dict(D=mano((x, y, z), 'cuerpo', (-1, .02, .06), (0, -1, 0), (1, -.5, -.1), 1.0), I=mano((-x, y, z), 'cuerpo', (1, .02, .06), (0, -1, 0), (-1, -.5, -.1), 1.0)); AB = con(RE, pecho=(-4, 0, 0), cab=(12, 0, 0), brazos=pu(.52, 1.16, .52), **SERIO); CH = con(AB, pecho=(8, 0, 0), brazos=pu(.215, 1.18, .60)); SE_ = con(AB, pecho=(2, 0, 0), cab=(20, 0, 0), brazos=pu(.42, 1.22, .60)); BA = con(RE, cab=(8, 0, 0), brazos=dict(D=codo((.60, -.76, .10), (.02, -.80, .60), n=(-.80, 0, .60), puno=1.0), I=codo((-.60, -.76, .10), (-.02, -.80, .60), n=(.80, 0, .60), puno=1.0)), **SERIO); TU = con(BA, cab=(6, 0, 4), gruno=(0, .8), parp=(.52, .52))
    p = sec(t, (0, RE), (.55, AB, 'd'), (.62, AB), (.75, CH, 'a'), (.95, CH), (1.70, SE_, 'd'), (2.65, SE_), (2.84, con(CH, cab=(14, 0, 0)), 'a'), (2.96, BA, 'a'), (3.25, TU, 'd'), (3.85, TU), (4.4, RE), atraso=.5); j = pulso(t, .95, 1.1, 2.6, 2.75); return suma(p, cad=(.004*math.sin(70*t)*j, 0, 0))
@clip('Victoria', 5.6, 'Guardia_loop', 'Idle_loop')
def victoria(t):
    """Saluda al que perdió. Y recién después levanta un puño: la corriente que le quedó adentro se le va al cielo."""
    SA = con(RE, corona=None, cadg=(10, 0, 0), pecho=(12, 0, 0), cab=(30, 0, 0), brazos=REZA(1.27, .52), parp=(.9, .9)); S0 = con(SA, cadg=(2, 0, 0), pecho=(2, 0, 0), cab=(10, 0, 0), brazos=REZA(1.17, .54), **SERIO); BJ = con(RE, corona=None, cad=(0, -.16, 0), cadg=(12, 0, 0), pecho=(14, 0, 0), cab=(16, 0, 0), brazos=dict(D=codo((.56, -.80, .20), (-.04, -.50, .86), puno=1.0), I=codo((-.62, -.76, .10), (-.02, -.70, .70), puno=1.0)), **FIERO, luz=dict(todo=1.0)); AL = con(RE, corona=None, girar=(0, -12, 0), cad=(-.02, .01, 0), pecho=(-13, -6, 7), cab=(-18, 12, 0), hombros=((0, .08, .02), (0, 0, 0)), brazos=dict(D=codo((.28, .95, .12), (-.04, .99, .04), (0, 1, .02), (-.3, 0, -1), puno=1.0, est=1.05), I=codo((-.66, -.70, .10), (-.10, -.80, .56), n=(.80, 0, .60), puno=1.0)), boca=30, **FIERO, luz=dict(todo=1.0))
    p = sec(t, (0, GU), (.42, S0, 'd'), (.62, S0), (.95, SA), (1.25, SA), (1.55, S0), (1.88, BJ, 'd'), (2.02, AL, 'a'), (3.20, AL), (3.75, con(RE, corona=None, luz=dict(todo=0.0)), 'd'), (4.25, con(RE, corona='nin', cab=(14, 0, 0), **{**SERIO, 'parp': (.95, .95)})), (5.6, RE), atraso=.4); j = pulso(t, 2.02, 2.06, 3.05, 3.2); return con(suma(p, cab=(0, 0, 1.6*math.sin(72*t)*j)), corona=None if t < 4.05 else 'nin')

# ============================================================================== cuando le pegan
@clip('Golpe', .70, 'Guardia_loop', 'Guardia_loop')
def golpe_(t):
    G = con(GU, cad=(0, -.05, -.05), pecho=(-12, -10, 0), cab=(-10, 8, 8), **{**FIERO, 'parp': (.95, .95)}, aprieta=0.0, boca=8, orejas=((34, 20), (34, 20))); return sec(t, (0, GU), (.07, G, 'a'), (.18, G), (.70, GU, 'd'))
@clip('Golpe_fuerte', 1.7, 'Guardia_loop', 'Guardia_loop')
def golpe_fuerte(t):
    """Le pegaste bien. Resbala, se pasa la mano por la boca... y le gustó."""
    A = con(GU, raiz=(0, 0, -.02), cad=(0, -.03, -.10), cadg=(-6, 0, 0), panza=(-6, 0, 0), pecho=(-20, 18, 6), cab=(-26, -26, -12), brazos=dict(D=codo((.80, -.30, .30), (.30, .60, .60), puno=.5), I=codo((-.80, -.40, .20), (-.30, .50, .70), puno=.5)), **{**FIERO, 'parp': (1, 1)}, boca=22, bigotes=12, orejas=((38, 24), (38, 24))); B_ = con(GU, raiz=(0, 0, -.42), cad=(0, -.16, 0), pecho=(20, 0, 0), cab=(22, 0, 0), brazos=dict(D=codo((.62, -.72, .30), (.0, -.30, .92), puno=.8), I=codo((-.62, -.72, .30), (.0, -.30, .92), puno=.8)), piernas=dict(D=pie(.12, 0, -.16, giro=10), I=pie(-.12, 0, -.62, talon=30, giro=-34)), **FIERO); C_1 = con(B_, cad=(0, -.08, 0), pecho=(2, -8, 0), cab=(4, 6, 6), brazos=dict(D=mano((.10, 1.52, .62), 'cuerpo', (-.96, .16, .10), (0, .1, -1), (1, -.4, .1), .85), I=B_['brazos']['I']), **{**SERIO, 'parp': (.46, .46)}, sonrie=(0, 1.0)); D_ = con(C_1, brazos=dict(D=mano((.44, 1.40, .66), 'cuerpo', (-.70, .50, .40), (.2, .1, -1), (1, -.5, .1), .85), I=B_['brazos']['I']))
    p = sec(t, (0, GU), (.08, A, 'a'), (.20, A), (.46, B_, 'd'), (.72, B_), (.98, C_1, 'd'), (1.16, D_), (1.30, D_), (1.7, con(GU, raiz=(0, 0, 0)))); return con(p, raiz=(0, 0, float(ks(t, (0, 0), (.08, -.06, 'a'), (.50, -.42, 'd'), (1.25, -.42), (1.62, 0)))))
@clip('Mareado_loop', 1.8)
def mareado_(t):
    c, s = math.cos(TAU*t/1.8), S_(t, 1.8); p = con(RE, corona=None, cad=(.05*s, -.10, .02*c), cadg=(6 + 3*c, 0, 4*s), panza=(6, 0, -3*s), pecho=(12 + 3*c, 0, -3*s), cab=(20 + 7*c, 0, 12*s), mareo=1.0, boca=8 + 3*s, orejas=((30, 26), (30, 26)), ceno=(-6, -6), cejas=((.004, -10), (.004, -10)), piernas=dict(D=pie(.10, 0, .10, giro=18), I=pie(-.10, 0, -.08, giro=-18)), brazos=dict(D=codo((.42, -.90, .06 + .08*c), (.05, -.96, .20 + .1*s), puno=.35), I=codo((-.42, -.90, .06 - .08*c), (-.05, -.96, .20 - .1*s), puno=.35)), respira=.5 + .5*s); return con(p, cola=meneo([(-.02, .74, -.40), (-.10, .40, -.60), (-.30, .14, -.80), (-.66, .10, -.86), (-1.0, .12, -.80)], t, 1.8, .06))

# ============================================================================== la muerte
RODI = con(cad=(0, -.455, -.02), cadg=(2, 0, 0), pecho=(8, 0, 0), cab=(20, 0, 0), corona=None, piernas=dict(D=tijera((.24, -.96, .10), (.02, -.03, -1), (.02, -.25, -.97), 'cuerpo'), I=tijera((-.24, -.96, .10), (-.02, -.03, -1), (-.02, -.25, -.97), 'cuerpo')), brazos=dict(D=codo((.40, -.90, .16), (-.16, -.52, .84), puno=.5), I=codo((-.40, -.90, .16), (.16, -.52, .84), puno=.5)), cola=[(-.04, .36, -.52), (-.24, .12, -.80), (-.60, .09, -.90), (-.98, .09, -.74), (-1.22, .09, -.42)], ceno=(2, 2), cejas=((0, 0), (0, 0)), parp=(.50, .50), bajo=(.60, .60), pup=(.42, 1.05))
SENT = con(RODI, cad=(0, -.590, -.14), cadg=(-4, 0, 0), pecho=(2, 0, 0), cab=(-10, 0, 5), piernas=dict(D=tijera((.30, -.60, .74), (.0, -.05, -1), (.02, -.15, -.98), 'cuerpo'), I=tijera((-.30, -.60, .74), (.0, -.05, -1), (-.02, -.15, -.98), 'cuerpo')), brazos=dict(D=codo((.36, -.90, .22), (-.10, -.36, .92), n=(0, -1, 0), puno=.15), I=codo((-.36, -.90, .22), (.10, -.36, .92), n=(0, -1, 0), puno=.15)), feliz=1.0, sonrie=(1.0, 1.0))          # se va mirando su última chispa, y sonriendo
T_MU = 10.4
@clip('Muerte', T_MU, 'Guardia_loop', None)
def muerte(t):
    """Se le apagan los tatuajes, cae en una rodilla y saluda al que lo venció. Le queda una sola chispa en las manos: la mira, la suelta, y la ve subir. Muere de rodillas, sonriendo."""
    A = con(GU, cad=(0, -.04, -.10), pecho=(-22, 14, 6), cab=(-28, -20, -10), brazos=dict(D=codo((.80, -.30, .30), (.40, .40, .70), puno=.3), I=codo((-.80, -.40, .20), (-.30, .30, .80), puno=.3)), boca=24, bigotes=12, orejas=((38, 24), (38, 24)), **{**FIERO, 'parp': (1, 1)}); B_ = con(GU, cad=(.05, -.14, .05), pecho=(16, 0, 4), cab=(20, 0, 8), brazos=dict(D=codo((.50, -.84, .10), (.10, -.80, .50), puno=.4), I=mano((-.10, 1.12, .40), 'cuerpo', (.8, .2, -.2), (.2, 0, -1), (-1, 0, .2), .3)), piernas=dict(D=pie(.10, 0, .10, giro=14), I=pie(-.10, 0, -.16, talon=30, giro=-20)), mareo=0.0, parp=(.62, .62), bajo=(.6, .6))
    una = con(RODI, cad=(0, -.40, 0), piernas=dict(D=pie(.10, 0, .34, giro=8), I=tijera((-.16, -.97, .10), (-.02, -.05, -1), (-.02, -.25, -.97), 'cuerpo')), pecho=(18, 0, 0), cab=(26, 0, 0), brazos=dict(D=mano((.26, .84, .52), 'mundo', (-.2, -.6, .7), (0, -1, -.2), (1, 0, 0), .9), I=codo((-.44, -.88, .16), (.05, -.80, .60), puno=.5))); ve = con(RODI, pecho=(0, 0, 0), cab=(0, 0, 0), parp=(.44, .44), sonrie=(0, 1.0)); rez = con(RODI, pecho=(6, 0, 0), cab=(10, 0, 0), brazos=REZA(1.17, .54), parp=(.6, .6)); rez2 = con(rez, cadg=(12, 0, 0), pecho=(18, 0, 0), cab=(44, 0, 0), brazos=REZA(1.27, .52), parp=(1, 1)); de = con(RODI, pecho=(8, 10, -4), cab=(28, -24, 0), brazos=dict(I=mano((-.44, .98 - .455, .16), 'mundo', (0, -.95, .30), (.6, -.2, -.6), (-1, .2, -.4), .55))); F_ = lambda y, z, pd=.10: con(RODI, pecho=(6, 0, 0), cab=(24, 0, 0), brazos=dict(D=mano((.235, y, z), 'mundo', (-.30, .60, .74), (-1, .15, -.1), (1, -.6, 0), pd, pulgar=.1), I=mano((-.10, y - .10, z), 'mundo', (.30, .20, .94), (.2, .96, 0), (-1, -.6, 0), .10, pulgar=.1)))
    sos = F_(.92, .60); lej = con(sos, brazos=dict(D=mano((.44, .98, .56), 'mundo', (-.30, .60, .74), (-1, .15, -.1), (1, -.6, 0), .02, pulgar=.0))); mar = con(sos, brazos=dict(D=mano((.185, .93, .62), 'mundo', (-.10, .72, .68), (-1, .10, -.1), (1, -.6, 0), .0, pulgar=.0))); alza = con(RODI, pecho=(-8, 0, 0), cab=(-14, 0, 0), brazos=dict(D=mano((.215, 1.42, .56), 'mundo', (-.30, .50, .82), (-.55, .80, 0), (1, -.6, 0), .08, pulgar=.1), I=mano((-.215, 1.42, .56), 'mundo', (.30, .50, .82), (.55, .80, 0), (-1, -.6, 0), .08, pulgar=.1)), parp=(.46, .46), mira=(0, 10)); sigue = con(RODI, pecho=(-10, 0, 0), cab=(-26, 0, 0), brazos=dict(D=codo((.50, -.62, .60), (.0, .10, .98), n=(0, 1, 0), puno=.12), I=codo((-.50, -.62, .60), (.0, .10, .98), n=(0, 1, 0), puno=.12)), parp=(.50, .50), mira=(0, 12), gruno=(0, .35))
    p = sec(t, (0, GU), (.09, A, 'a'), (.26, A), (.70, B_, 'd'), (1.10, B_), (1.42, una, 'a'), (1.90, una), (2.30, con(RODI, cab=(22, 0, 0))), (2.70, ve), (3.00, ve), (3.35, rez, 'd'), (3.75, rez2), (4.15, rez2), (4.55, rez), (5.05, sos), (6.50, sos), (7.00, alza, 'd'), (7.25, alza), (7.60, sigue, 'd'), (8.60, sigue), (9.35, con(SENT, cab=(-22, 0, 3), sonrie=(0, 0), feliz=0.0, parp=(.62, .62))), (9.60, con(SENT, cab=(-20, 0, 3), sonrie=(.15, .15), feliz=.5, parp=(.8, .8))), (10.15, SENT, 'd'), (T_MU, SENT)); L_ = {}
    for i, n in enumerate(('CanillaD', 'FiloD', 'CanillaI', 'FiloI', 'MusloD', 'RodillaD', 'MusloI', 'RodillaI', 'CodoD', 'CodoI', 'BrazoD', 'BrazoI', 'PunoD', 'PunoI', 'Cola', 'Panza', 'Pecho', 'Cara')): a = .30 + .085*i; L_[n] = 1.0 if t < a and (t*18 + i*.37) % 1 > .25 else 0.0
    return con(p, luz=L_, corona=None, respira=.5 + .5*S_(t, 1.6)*(1 - sube(t, 8.6, 9.6)))
@clip('Derrotado_loop', 4.0)
def derrotado(t): return con(SENT, corona=None, cola=meneo(SENT['cola'], t, 4.0, .006), respira=.5)
