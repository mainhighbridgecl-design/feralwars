"""Lo que hace el Murciélago dramático cuando no está atacando: sus gracias, sus marchas, los golpes que recibe y la muerte (motor: murcielago_actor.py).

Todo sale del adjetivo. Se cree un conde vampiro de seiscientos años, y cada cosa que pasa es una tragedia con desmayo: una luciérnaga es el
sol, una gota de jugo es sangre. Siempre se desmaya igual (mano en la frente, un ojo abierto para ver quién mira) y siempre lo ataja la araña,
que después le pone puntaje. Nunca le puso un diez. La copa no se le derrama jamás, ni desmayado. El día que se muere de verdad no actúa.
"""
import math
import numpy as np
import actor
from prismas import *
from murcielago_actor import *
from actor import polvo, estrella, _lista, vuela, cae
X, Y, Z = X_, Y_, Z_

# ------------------------------------------------------------------------------ dónde va cada cosa
def pe(p=(0, 0, 0), g=(0, 0, 0), s=1.0): return lugar('pecho', tuple(p), g, s)
def cu(p=(0, 0, 0), g=(0, 0, 0), s=1.0): return lugar('cuerpo', tuple(p), g, s)
def mu(p=(0, 0, 0), g=(0, 0, 0), s=1.0): return lugar('mundo', tuple(p), g, s)
COPA_Q = pe((-.205, .500, .245), (0, 20, 6)); COPA_B = lugar('cadera', (.118, .292, .004), (172, 0, 12)); COPA_S = pe((-.012, .690, .262), (-46, 0, 0))
T_COPA = toma('Copa', 'I', -.040, yaw=-40); T_ESP = toma('Espada', 'D', 0)
ESP_G = pe((.240, .505, .262), (62, 22, 0))
D_CAD = mano((.205, .350, .078), codo=(1.3, -.1, -.7)); I_CAD = mano((-.205, .350, .078), codo=(1.3, -.1, -.7)); D_BAJA = mano((.198, .325, .040), codo=(1, -.3, -.9)); I_BAJA = mano((-.198, .325, .040), codo=(1, -.3, -.9))
I_ALTA = mano((-.262, .640, -.050), codo=(1, -.3, -1), gl=(0, 0, 0))
D_TAPA = mano((-.050, .728, .252), codo=(1.3, 1.25, .30), g=palma(1, (-1, .12, .05), (0, -.1, -1))); I_TAPA = mano((.050, .728, .252), codo=(1.3, 1.25, .30), g=palma(-1, (1, .12, .05), (0, -.1, -1)))
D_FRENTE = mano((.075, .925, .165), 'cabeza', g=palma(1, (-1, .10, .10), (.05, .25, 1)), codo=(1.4, .5, .2)); I_FRENTE = mano((-.075, .925, .165), 'cabeza', g=palma(-1, (1, .10, .10), (-.05, .25, 1)), codo=(1.4, .5, .2))
I_CUELGA = mano((-.190, .405, -.215), codo=(1, -.2, -1)); D_CUELGA = mano((.190, .405, -.215), codo=(1, -.2, -1))
D_PECHO = mano((.045, .520, .205), g=palma(1, (-1, .15, .05), (0, 0, -1)), codo=(1.2, -.4, .2)); I_PECHO = mano((-.045, .500, .205), g=palma(-1, (1, .15, .05), (0, 0, -1)), codo=(1.2, -.4, .2))
P_Q = dict(D=pie(giro_=12), I=pie(giro_=-12)); P_G = dict(D=pie(x=-.006, z=.105, giro_=8), I=pie(x=-.020, z=-.105, giro_=-52))
QUIETA = con(manos=dict(D=D_CAD, I=T_COPA), copa=COPA_Q, pies=P_Q, cab=(-5, -6, 5), parp=(.34, .34), mira=(-4, -2), cejas=((.020, -8), (.008, -4)), cuello=.05, alas=dict(D=ala(cierra=.22), I=ala(cierra=.34)), viento=(.12, 0, -.15))
QG = con(manos=dict(D=T_ESP, I=I_ALTA), espada=ESP_G, copa=COPA_B, lleno=.0, frutilla=.0, raiz=(0, -.028, 0), girar=(0, -24, 0), cadg=(2, 0, 0), pies=P_G, cab=(-3, 14, 0), parp=(.17, .17), ceno=(13, 13), cejas=((.004, 12), (.012, 8)), cuello=.35, alas=dict(D=ala(cierra=.12), I=ala(cierra=.12)), arana=dict(mira=(10, 0)), viento=(.2, 0, -.3))
def q_(b=None, **k): return con(QUIETA if b is None else b, **k)
def g_(**k): return con(QG, **k)
def mv(t, A, *pasos): return cadena(t, A, *[(a, b, dict(B) if isinstance(B, dict) else B) for a, b, B in pasos])
def resp(t, T=2.8, f=0.0): return .5 - .5*math.cos(TAU*(t/T + f))
def parpadea(t, *cuando): return max([campana(t, c, .10) for c in cuando] + [0.0])
def temb(t, f=17, a=1.0): return a*math.sin(TAU*f*t)
def K(t, *k): return float(ks(t, *k))
def KV(t, *k): return tuple(float(x) for x in ks(t, *k))
def junta(*F):
    def f(e):
        o = {}
        for x in F: o.update(x(e) if callable(x) else x)
        return o
    return f
def en_pza(e, n, p): return e.pos[n] + e.W[n] @ (float(np.max(e.S.get(n, 1.0)))*(np.asarray(p, float) - e.P[n]))
def en_cab(e, p): return en_pza(e, 'Cabeza', p)
def en_esp(e, h=.470): return e.pos['Espada'] + e.W['Espada'] @ V(0, h, 0)
def en_copa(e, y=.066): return e.pos['Copa'] + e.W['Copa'] @ V(0, y, 0)
def en_ara(e, p=(0, 0, 0)): return e.pos['Arana'] + e.W['Arana'] @ np.asarray(p, float)
def recuerda(e, clave, t, t0, fn):
    """Mide algo una sola vez, en el momento t0 (de dónde salió el tiro, por ejemplo), y lo sigue contestando después."""
    M = e.__dict__.setdefault('mem', {})
    if t < t0: M.pop(clave, None); return fn()
    if clave not in M: M[clave] = fn()
    return M[clave]

# ------------------------------------------------------------------------------ efectos
def lleva_a(d): return lleva(Z, uni(np.asarray(d, float)))
def aviso(t, t0, c=(0, 1.36, .06), dura=.8, tam=1.0):
    u = (t - t0)/dura
    if not 0 <= u <= 1: return {}
    return {'FxAviso': dict(p=V(*c) + V(0, .03*math.sin(u*TAU*2), 0), g=(0, 0, 10*math.sin(u*TAU*3)), s=tam*K(u, (0, .2), (.12, 1.25, 'r'), (.25, 1.0), (.8, 1.0), (1, .002)))}
def zetas(t, T, c=(.12, 1.10, .20)):
    out = {}
    for i in range(3): u = (t/T + i/3) % 1.0; out[f'FxZeta{i}'] = dict(p=V(*c) + V(.14*u + .03*math.sin(u*TAU), .36*u, 0), g=(0, -20, 14*math.sin(u*TAU)), s=(.6 + .8*u)*lim(u*6)*lim((1 - u)*4))
    return out
def notas(t, t0, n, c, d=(-.10, .30, .06), cada=.16, n0=0, tam=.62, dura=.75):
    """Las notas del violín; c puede ser una función de e."""
    def f(e):
        o = {}; p0 = c(e) if callable(c) else np.asarray(c, float)
        for i in range(n):
            u = (t - t0 - i*cada)/dura
            if 0 <= u <= 1: o[f'FxNota{(n0 + i) % 8}'] = dict(p=p0 + V(*d)*u + V(.05*math.sin(u*5 + i*2), 0, 0), g=(0, -14 + 20*(i % 2), 12*math.sin(u*9)), s=max(.002, tam*K(u, (0, .2), (.15, 1.15, 'r'), (.7, 1.0), (1, .002))))
        return o
    return f
VIO = lambda e: en_ara(e, (-.03, .06, .06))
def brillos(t, t0, c, n=3, n0=0, R=.26, dura=.5, cada=.08, tam=1.0):
    out = {}
    for i in range(n):
        u = (t - t0 - i*cada)/dura
        if 0 <= u <= 1: a = 2.4*i + .7; out[f'FxBrillo{(n0 + i) % 5}'] = dict(p=np.asarray(c, float) + V(math.sin(a)*R, math.cos(a)*R*.8, .08), g=(0, -20, 90*u), s=max(.002, tam*(1 - .22*(i % 3))*math.sin(math.pi*u)**.7))
    return out
def ting(t, t0, donde, tam=1.0, i=0, dura=.45):
    u = (t - t0)/dura
    if not 0 <= u <= 1: return {}
    return lambda e: {f'FxBrillo{i}': dict(p=donde(e), g=(0, -20, 90*u), s=max(.002, tam*math.sin(math.pi*u)**.7))}
def onda(t, t0, c, R=1.0, dura=.5, alto=1.0):
    u = (t - t0)/dura
    if not 0 <= u <= 1: return {}
    r = R*(.20 + .80*(1 - (1 - u)**2.4)); return {'FxOnda': dict(p=V(*c), g=(0, 30*u, 0), s=np.array([r, max(.05, alto*(1 - u*u)), r]))}
def marca(t, t0, t1, c, s=1.0):
    u = lim((t - t0)/.25)*(1 - lim((t - t1)/.16)); return {'FxMarca': dict(p=V(*c), g=(0, 14*math.sin(t*3), 0), s=max(.002, s*u*(1 + .05*math.sin(t*20))))} if u > 0 else {}
def chispas(t, t0, c, n=8, n0=0, fuerza=2.0, dura=.6, tam=1.0, sub=.9):
    out = {}; u = (t - t0)/dura
    if not 0 <= u <= 1: return out
    for i in range(n): a = TAU*i/n + .4*(i % 2); r = fuerza*dura*(1 - (1 - u)**2.2)*(.7 + .3*(i % 3))*.6; out[f'FxChispa{(n0 + i) % 10}'] = dict(p=np.asarray(c, float) + V(math.sin(a)*r, sub*(.3 + .4*(i % 3))*(1 - (1 - u)**2) - .5*u*u, math.cos(a)*r), g=(0, 160*u, 40*i), s=tam*math.sin(math.pi*min(1, u + .12))**.6)
    return out
def saltan(pieza, total, t, t0, c, n=10, n0=0, fuerza=2.0, dura=.8, abre=.8, tam=1.0, semi=0, g=8.0, dire=(0, 0, 0)):
    """Gotas (de jugo o de llanto) que saltan en ronda y caen con la punta para atrás."""
    out = {}; u = t - t0
    if not 0 <= u <= dura: return out
    for i in range(n):
        a = TAU*(i/n + .11*semi) + .3*math.sin(i*5.1); f = fuerza*(.75 + .5*((i*37 + semi*13) % 10)/10); v = V(math.sin(a)*abre*(.7 + .5*(i % 2)), f, math.cos(a)*abre*(.7 + .5*(i % 2))) + V(*dire); p = np.asarray(c, float) + v*u - V(0, .5*g*u*u, 0); w = v - V(0, g*u, 0)
        if p[1] < .02: continue
        out[f'{pieza}{(n0 + i) % total}'] = dict(p=p, g=lleva(Y, -uni(w)), s=tam*(.8 + .3*(i % 3))*lim((dura - u)*8)*lim(u*30 + .3))
    return out
def jugos(t, t0, c, n=10, **k): return saltan('FxGota', 10, t, t0, c, n, **k)
def llantos(t, t0, c, n=8, **k): return saltan('FxLagrima', 16, t, t0, c, n, **k)
def tajov(t, a, b, p, s=1.0, ladea=0.0, sube_=0.0, k=0):
    """Tajo parado, de abajo hacia arriba, en el plano que va de él al rival."""
    if not a < t < b: return {}
    return {f'FxTajo{k}': dict(p=V(*p), g=ry(rad(ladea)) @ rx(rad(-sube_)) @ rz(math.pi/2), s=s*lim((t - a)*26)*lim((b - t)*9))}
def tajo(t, a, b, yaw, s=1.0, y=.5, z=0.0, izq=False, e=0.0, k=0, x=0.0):
    if not a < t < b: return {}
    return {f'FxTajo{k}': dict(p=V(x, y, z), g=ry(rad(yaw)) @ rx(rad(-e)) @ (rz(math.pi) if izq else np.eye(3)), s=s*lim((t - a)*26)*lim((b - t)*9))}
def humos(t, t0, c, n=4, n0=0, tam=.6, dura=1.0, sube_=.35, cada=.10, abre=.10):
    out = {}
    for i in range(n):
        u = (t - t0 - i*cada)/dura
        if 0 <= u <= 1: out[f'FxHumo{(n0 + i) % 6}'] = dict(p=np.asarray(c, float) + V(abre*math.sin(i*2.4 + 3*u), sube_*u, abre*.5*math.cos(i*2.4)), g=(0, 60*u + 40*i, 30*u), s=max(.002, tam*(.5 + .8*u)*lim(u*8)*lim((1 - u)*3)))
    return out
def puff(t, t0, c, n0=0, n=5, tam=.8, abre=.22): return polvo(t, t0, np.asarray(c, float), n0, n, abre, tam, .55, .10)
def murcis(e, L): return {f'FxMurci{i}': dict(p=p, g=g, s=np.array([s, s*(.12 + .80*abs(math.sin(a))), s])) for i, p, g, s, a in L if s > .003}
def ronda(t, n, c, R, y, vel=1.0, n0=0, tam=.5, alza=.05, f=9.0):
    """Murcielaguitos dando vueltas (cuántas por segundo = vel)."""
    L = []
    for i in range(n): a = TAU*(vel*t + i/n); L.append((n0 + i, np.asarray(c, float) + V(math.sin(a)*R, y + alza*math.sin(TAU*(vel*t*2 + i*.37)), math.cos(a)*R), (0, math.degrees(a) + (90 if vel > 0 else -90), -18 if vel > 0 else 18), tam, TAU*f*t*.5 + i*1.3))
    return L
def puntaje(t, a, b, num, **k):
    """La araña saca el cartel con la nota, lo sostiene y lo guarda."""
    c = K(t, (a, 0), (a + .16, 1.35, 'd'), (a + .26, 1.18), (b, 1.18), (b + .14, 0, 'a')); return dict(cartel=c, num=num if c > .01 else None, brazos=((10, 0), (66*min(1, c), 0)), **k)


# ------------------------------------------------------------------------------ el desmayo: siempre el mismo, ensayado mil veces
ATAJA = dict(techo=3.2, x=0.0, z=.0)
def desmayo(f, sw=0.0, espia=0.0, frente='D', caidas=54.0):
    """Lo que cambia al desmayarse. f = cuánto (0 a 1), sw = hamaqueo del hilo, espia = abre un ojo para ver quién lo mira."""
    pp = lim(f*1.15); a, b = (0, 1) if frente == 'D' else (1, 0); q = [.0, .0]; q[a] = q[b] = .34 + .60*pp; q[1] -= .72*espia*pp
    return dict(girar=(-caidas*f + 2.2*sw, 5*sw, 3.0*sw), eje=(0, .03, -.035), cad=(0, -.012*f, 0), cadg=(-6*f, 0, 0), pecho=(-8*f, 0, 0), cab=(-5 + 34*f, -6 - 12*espia*f, 5 - 13*f + 3*sw), parp=tuple(q), mira=(-4 - 14*espia*f, -2 + 4*f), boca=(5 + 8*math.sin(sw*2))*f, cejas=((.020 + .034*f, -8 - 18*f),)*2, pies=dict(D=pie(x=.006, z=.03*f, talon=-14*f, giro_=12), I=pie(x=-.006, z=-.01*f, talon=-4*f, giro_=-16)), cuello=.05 - .5*f, orejas=((26*f, 10*f), (22*f, 16*f)), ataja=ATAJA if f > .42 else None)
COPA_NIVEL = lambda sw=0.0: mu((-.300 + .01*sw, .385, -.200), (0, 20, 0))          # la copa, siempre derecha, aunque él se caiga

T_IDLE = 6.0
def p_idle(t):
    """Revuelve su «sangre», le da un sorbito con el meñique parado y, cuando cree que alguien lo mira, se tapa con la capa y sube las cejas.
    La araña le pone música."""
    b = resp(t, 3.0); s = seno(t, 6); so = pulso(t, 1.10, 1.50, 2.05, 2.45); tr = pulso(t, 1.45, 1.60, 1.95, 2.10); dr = pulso(t, 2.95, 3.35, 5.05, 5.55); lad = K(t, (3.35, 0), (3.60, 1), (4.05, 1), (4.30, -1), (4.80, -1), (5.10, 0)); ce = max(0, math.sin(TAU*2.6*(t - 3.4)))*pulso(t, 3.40, 3.5, 4.8, 4.9); re = 1 - lim(so + dr); w = TAU*t/1.0
    COP = dict(COPA_Q, p=(COPA_Q['p'][0] + .011*math.sin(w)*re, COPA_Q['p'][1] + .006*b, COPA_Q['p'][2] + .011*math.cos(w)*re), g=(7*math.cos(w)*re, 20, 6 - 7*math.sin(w)*re)); vio = pulso(t, 3.30, 3.42, 4.55, 4.75)
    return q_(respira=b, raiz=(.008*s, -.006*b - .012*dr, 0), cadg=(0, 2*s, 1.5*s), pecho=(-2*b*0 + 3*dr, 8*dr, 0), cab=(-5 - 10*tr + 9*dr, -6 + 8*so + 16*lad*dr - 2*s, 5 - 5*so - 6*dr + 1.5*s), copa=mv(t, COP, (1.10, 1.45, COPA_S), (2.10, 2.50, COP), (3.0, 3.35, pe((-.245, .455, .170), (0, 20, 10))), (5.1, 5.55, COP)), manos=dict(D=mv(t, D_CAD, (2.90, 3.28, D_TAPA), (5.05, 5.50, D_CAD)), I=T_COPA),
              parp=tuple(.34 + .52*tr - .16*dr + parpadea(t, .7, 3.32, 5.3) for _ in 'DI'), mira=(-4 + 6*so + 24*lad*dr, -2 + 3*dr), cejas=((.020 + .036*ce - .010*dr + .02*tr, -8 + 20*dr), (.008 + .036*ce - .004*dr + .02*tr, -4 + 20*dr)), ceno=(8*dr, 8*dr), boca=7*so*(1 - tr) + 2*tr, cuello=.05 + .55*dr, lleno=1.0, orejas=((3*s - 10*dr, 0), (2*s - 8*dr, 0)),
              alas=dict(D=ala(cierra=.22 + .62*dr, vuelo=1 - .10*dr), I=ala(cierra=.34 + .10*dr)), arana=dict(mira=(14*seno(t, 3) + 20*so, 4), violin=lim(vio*3), arco=6*(t - 3.3)*(vio > 0)*1.0, brazos=((14*vio, 10), (20*vio, 14)), patas=t/2), fx=notas(t, 3.45, 4, VIO, cada=.26))

# ------------------------------------------------------------------------------ gracias
T_LUC = 5.6
def p_luciernaga(t):
    """Una luciérnaga. Para él, el SOL. Se tapa, chilla, le sale humo de las orejas y se desmaya. La luciérnaga se le para en la nariz, la
    araña le pone un 6 y él abre un ojo para ver la nota."""
    ve = pulso(t, .55, .75, 1.15, 1.30); ho = pulso(t, 1.05, 1.18, 2.05, 2.20); f = K(t, (2.05, 0), (2.62, 1.06, 'a'), (2.80, .96), (3.0, 1.0), (4.45, 1.0), (4.95, 0)); sw = math.sin(TAU*.75*(t - 2.62))*math.exp(-.55*max(0, t - 2.62))*(t > 2.62)*(1 - sube(t, 4.4, 4.8)); es = pulso(t, 3.55, 3.68, 4.25, 4.40); th = temb(t, 13)*ho
    F_ = KV(t, (0, (.85, 1.02, .50)), (.55, (.36, .92, .52)), (.9, (.24, .98, .50)), (1.3, (.32, .90, .54)), (1.7, (.16, 1.00, .56)), (2.05, (.30, .88, .52)), (2.7, (.16, .95, .40)))
    D = desmayo(f, sw, es); m = lambda a, b, w=lim(f*2): a*(1 - w) + b*w
    def fx(e):
        n = en_cab(e, (0, .800, .235)); w = sube(t, 2.75, 3.15)*(1 - sube(t, 4.42, 4.55)); q = np.array(F_) + V(.03*math.sin(t*5), .025*math.sin(t*7), .02*math.cos(t*4)); fu = sube(t, 4.45, 5.4); q = q*(1 - w) + n*w if t < 4.5 else n*(1 - fu) + V(-.75, 1.35, .35)*fu + V(0, .06*math.sin(t*9), 0); s = 1.15*lim(t*5)*lim((5.42 - t)*8)
        o = {'FxLuciernaga': dict(p=q, g=(0, 200 + 40*math.sin(t*2), 8*math.sin(t*40)), s=max(.002, s*(1 + .10*math.sin(t*11))))}
        for i, l in enumerate('DI'):
            for j in range(2):
                u = (t - 1.25 - .28*j - .10*i)/.75
                if 0 <= u <= 1: c = en_pza(e, 'Oreja' + l, e.m.oreja_punta[l]); o[f'FxHumo{2*i + j}'] = dict(p=c + V(.03*math.sin(u*6), .22*u, 0), g=(0, 70*u, 0), s=max(.002, .42*(.5 + u)*lim(u*8)*lim((1 - u)*3)))
        return o
    q = q_(**{**D, 'girar': (D['girar'][0] - 6*ho, D['girar'][1] - 14*ho, D['girar'][2] + 1.2*th), 'cab': (D['cab'][0] + 6*ve + 6*ho, D['cab'][1] + 24*ve - 10*ho, D['cab'][2]), 'parp': tuple(lim(x - .34*ve - .10*ho) for x in D['parp']), 'mira': (D['mira'][0] + 26*ve + 14*ho, D['mira'][1] + 4*ve), 'boca': D['boca'] + 12*ve + 30*ho, 'cejas': ((D['cejas'][0][0] + .04*ve + .03*ho, D['cejas'][0][1] - 16*ho),)*2, 'cuello': D['cuello'] + .9*ho, 'orejas': ((D['orejas'][0][0] + 34*ho, -8*ho), (D['orejas'][1][0] + 34*ho, -8*ho))},
            manos=dict(D=mv(t, D_CAD, (1.02, 1.16, D_TAPA), (2.05, 2.35, D_FRENTE), (4.5, 4.95, D_CAD)), I=T_COPA), copa=mv(t, COPA_Q, (1.05, 1.2, pe((-.27, .47, .13), (0, 20, 0))), (2.05, 2.55, COPA_NIVEL(sw)), (4.45, 4.95, COPA_Q)), pup=1 - .5*lim(ve + ho), lengua=1.0*ho, alas=dict(D=ala(cierra=.22 + .75*ho - .1*f), I=ala(cierra=.34)), aplasta=1 + .05*campana(t, .66, .12) - .05*campana(t, 1.16, .12),
            arana=dict(puntaje(t, 3.15, 4.20, '6', mira=(-10*lim(f), 6 - 10*lim(f))), patas=t/1.4), viento=(.15, 0, -.2), fx=junta(fx, aviso(t, .60, (.02, 1.34, .06), .6, .8)))
    return q

T_SAN = 5.4
def p_sangre(t):
    """Sorbo, gotita en la chorrera. La mira. ¿SANGRE? Se pone bizco, se le aflojan las patas y se desmaya. La araña baja, la prueba,
    pone cara de «es frutilla» y le clava un 2."""
    so = pulso(t, .10, .40, .85, 1.10); tr = pulso(t, .38, .5, .78, .9); mi = pulso(t, 1.20, 1.45, 2.30, 2.45); f = K(t, (2.30, 0), (2.90, 1.05, 'a'), (3.08, .97), (3.25, 1.0), (4.50, 1.0), (4.95, 0)); sw = math.sin(TAU*.75*(t - 2.9))*math.exp(-.6*max(0, t - 2.9))*(t > 2.9)*(1 - sube(t, 4.4, 4.8)); es = pulso(t, 4.02, 4.12, 4.38, 4.48); tb = pulso(t, 1.65, 1.85, 2.30, 2.50); wob = math.sin(TAU*1.6*t)*tb
    D = desmayo(f, sw, es); ba = pulso(t, 3.05, 3.45, 4.15, 4.55)
    PCH = V(.012, .545, .150)
    def fx(e):
        o = {}
        if .93 < t < 4.6: u = lim((t - .93)/.20); a = recuerda(e, 'gota', t, .93, lambda: en_cab(e, (.012, .715, .185))); b = en_pza(e, 'Chorrera', PCH); o['FxGotita'] = dict(p=mz(a, b, u*u) if u < 1 else b, g=e.W['Chorrera'], s=1.0*lim((t - .93)*20)*lim((4.55 - t)*8)*(1 - .55*sube(t, 3.62, 3.75)))
        return o
    AR = [(1 - ba, dict(en='mundo', p=(0, 0, 0), g=(0, 0, 0), s=1.0))]
    return q_(**{**D, 'cab': (D['cab'][0] - 9*tr + 19*mi, D['cab'][1] + 8*so + 4*mi, D['cab'][2] - 5*so + 3*wob), 'girar': (D['girar'][0] + 2*mi, D['girar'][1], D['girar'][2] + 4*wob), 'parp': tuple(lim(x + .5*tr - .30*mi) for x in D['parp']), 'mira': (D['mira'][0]*(1 - mi) + 0*mi, D['mira'][1] - 22*mi), 'boca': D['boca'] + 7*so*(1 - tr) + 9*mi + 8*tb, 'cejas': ((D['cejas'][0][0] + .045*mi, D['cejas'][0][1] - 16*mi),)*2, 'cad': (.02*wob, D['cad'][1] - .02*tb, 0)},
              pup=1 - .55*mi, copa=mv(t, COPA_Q, (.10, .40, COPA_S), (.90, 1.20, COPA_Q), (2.35, 2.85, COPA_NIVEL(sw)), (4.5, 4.95, COPA_Q)), manos=dict(D=mv(t, D_CAD, (2.35, 2.75, D_FRENTE), (4.5, 4.95, D_CAD)), I=T_COPA), alas=dict(D=ala(cierra=.22), I=ala(cierra=.34)),
              arana=dict(puntaje(t, 3.86, 4.42, '2', mira=(0, -18*ba)), lugar=lugar('Chorrera', tuple(PCH + V(-.135, -.015, .095)), (50, 55, 0)) if ba > 0 else None, w=ba, techo=3.2 if ba > .5 else None, patas=2*t*ba, inclina=22*pulso(t, 3.5, 3.6, 3.75, 3.85), hilo=1.0), fx=junta(fx, aviso(t, 1.68, (.0, 1.34, .06), .6, .8), humos(t, 1.9, (0, 1.1, 0), 0)))

T_CAP = 4.2
def p_capa(t):
    """Ensaya la vuelta de capa: gira, la capa vuela... y se pisa el ruedo. Salta en un pie, no derrama ni una gota y termina como si todo
    hubiera sido a propósito."""
    pr = pulso(t, .10, .45, .62, .80); g = K(t, (.62, 0), (.72, -8), (1.42, 368, 's'), (1.55, 360, 'd')); vu = pulso(t, .72, .95, 1.35, 1.75); tro = pulso(t, 1.55, 1.68, 1.95, 2.15); sal = [campana(t, a, .13) for a in (1.86, 2.12, 2.36)]; pi = pulso(t, 1.66, 1.80, 2.42, 2.55); po = pulso(t, 2.62, 2.85, 3.70, 4.05); br_ = math.sin(TAU*2.2*(t - 1.66))*pi
    giro_ = g if t < 1.56 else 0.0
    return q_(girar=(26*tro + 6*pi - 5*po, giro_ - 12*po, 9*br_ + 3*po), raiz=(.05*br_*.4, .055*sum(sal) - .02*pr, .10*tro + .06*pi), eje=(0, .10, 0), aplasta=1 - .06*pr + .04*vu - .05*campana(t, 2.55, .10), cadg=(4*tro, 0, 0), pecho=(-6*vu - 8*po, 12*po, 0), cab=(-5 - 6*vu + 10*tro - 18*tro*0 - 8*po, -6 + 20*po, 5 - 6*po - 6*br_), pies=dict(D=pie(x=.0, y=.075*vu*0 + .12*pi, z=.0 + .09*pi - .02*po, talon=30*pi, giro_=12 + giro_) if t >= 1.56 else pie(giro_=12 + giro_, x=-.056 + .056*math.cos(rad(giro_)) - 0, z=-.056*math.sin(rad(giro_)), talon=22*vu), I=pie(giro_=-12, y=.055*sum(sal), z=.05*pi) if t >= 1.56 else pie(giro_=-12 + giro_, x=.056 - .056*math.cos(rad(giro_)), z=.056*math.sin(rad(giro_)), talon=22*vu)),
              manos=dict(D=mv(t, D_CAD, (.10, .45, D_TAPA), (.66, .90, mano((.375, .600, .02), codo=(1, .1, -1))), (1.60, 1.75, mano((.33, .66, .12), codo=(1, .1, -1))), (2.50, 2.80, mano((.330, .640, .060), codo=(1, -.2, -.8), g=palma(1, (.7, .6, .4), (0, .5, 1)))), (3.7, 4.15, D_CAD)), I=T_COPA), copa=mv(t, COPA_Q, (.62, .9, pe((-.300, .560, .130), (0, 20, 0))), (1.58, 1.74, mu((-.30, .62, .16), (0, 20, 0))), (2.5, 2.9, pe((-.24, .56, .22), (0, 20, 6))), (3.7, 4.15, COPA_Q)),
              alas=dict(D=ala(cierra=.22 + .6*pr - .22*vu, vuelo=1 + .75*vu, abre=.0), I=ala(cierra=.34 - .3*vu, vuelo=1 + .75*vu)), parp=tuple(.34 - .30*lim(tro + pi) + .22*po + parpadea(t, .5, 2.6) for _ in 'DI'), pup=1 - .45*lim(tro + pi), mira=(-4 + 10*po, -2), boca=8*vu + 26*lim(tro + pi) + 5*po, cejas=((.020 + .045*lim(tro + pi) + .02*po, -8 - 14*lim(tro + pi)), (.008 + .045*lim(tro + pi) + .03*po, -4 - 14*lim(tro + pi))), feliz=(0, 0), cuello=.05 + .5*vu + .3*po, orejas=((20*lim(tro + pi), 0),)*2,
              arana=dict(puntaje(t, 2.90, 3.72, '5', mira=(0, 0)), patas=t), viento=(.12, 0, -.15), fx=junta(ting(t, 1.05, lambda e: V(.30, .95, .35), 1.0), aviso(t, 1.64, (.0, 1.36, .10), .5, .8), *[puff(t, a, (-.06, .02, .08), 3*i, 3, .5, .16) for i, a in enumerate((1.99, 2.25, 2.49))], ting(t, 3.0, lambda e: en_cab(e, (.036, .695, .19)), .7, 1)))

T_DOR = 4.8
ATD = V(0, 0, -.02)
def p_duerme(t):
    """Duerme parado en su ataúd, envuelto en las alas y abrazado a su frutilla de peluche. La araña, en la punta del hilo, ronca más que él."""
    b = resp(t, 4.8); s = seno(t, 4.8)
    return q_(raiz=(0, .035, -.035), girar=(-3, 0, 0), respira=1.6*b, cab=(9 - 5*b, -4, -10 + 1.5*s), parp=(1, 1), feliz=(0, 0), boca=3 + 8*b, cejas=((.012 + .006*b, -10),)*2, cuello=-.3, orejas=((8*b, 14), (30, 20 + 4*b)), manos=dict(D=mano((.045, .470, .205), codo=(1.1, -.6, -.1), g=palma(1, (-1, .25, .15), (0, 0, -1))), I=mano((-.045, .445, .215), codo=(1.1, -.6, -.1), g=palma(-1, (1, .25, .15), (0, 0, -1)))), copa=mu((.47, .074, .16), (0, 0, 0)), pies=dict(D=pie(y=.035, z=-.035, giro_=6), I=pie(y=.035, z=-.035, giro_=-6)),
              alas=dict(D=ala(cierra=.95, vuelo=.52, hem=.09), I=ala(cierra=.95, vuelo=.52, hem=.09)), arana=dict(lugar=mu((.392, .80 + .012*b, .20), (0, -16, 0)), w=1.0, techo=1.27, mira=(8*s, -22 + 10*b), ladea=8*s, inclina=8, brazos=((-10, 0), (-10, 0)), patas=0), viento=0.0,
              fx=lambda e: {**ataud(ATD, abre=138), 'FxPeluche': dict(p=en_pza(e, 'Pecho', V(0, .470 + .004*b, .232)), g=e.W['Pecho'] @ giro(-6, 0, 10 + 3*s), s=1.0), **zetas(t, 4.8, (.10, 1.18, .16))})
def ataud(p, g=np.eye(3), s=1.0, abre=0.0, tapa=True, bis=-1):
    """El ataúd y su tapa: abre = grados de la bisagra (0 cerrado), que está en su canto -x (bis = 1: en el otro)."""
    p = np.asarray(p, float); g = mat(g); h = V(-.27, 0, .160)
    if bis > 0: H = V(.27, 0, .160); G = ry(rad(abre)); return {'FxAtaud': dict(p=p, g=g, s=max(.002, s)), 'FxTapa': dict(p=p + g @ ((H + G @ (h - H))*s), g=g @ G, s=max(.002, s if tapa else .002))}
    return {'FxAtaud': dict(p=p, g=g, s=max(.002, s)), 'FxTapa': dict(p=p + g @ (h*s), g=g @ ry(rad(-abre)), s=max(.002, s if tapa else .002))}


# ------------------------------------------------------------------------------ marchas (en el sitio; avance por segundo en AVANCE)
AVANCE = dict(Caminar_loop=.62, Correr_loop=1.55, Volar_loop=2.1, Retrocede_loop=-.55)
def paso(u, x, v, T, ap=.60, alto=.055, giro_=0.0, talon=(18, 34), z0=0.0):
    """Un pie que da el paso: apoyado se queda clavado mientras el cuerpo avanza."""
    u = u % 1.0; L = v*T*ap; s = 1 if v > 0 else -1
    if u < ap: w = u/ap; return pie(x=x, y=0, z=z0 + L/2 - L*w, talon=K(w, (0, -talon[0]*s if s > 0 else talon[1]*.5), (.18, 0), (.62, 0), (1, talon[1] if s > 0 else -talon[0]*.6)), giro_=giro_)
    w = (u - ap)/(1 - ap); return pie(x=x, y=alto*math.sin(math.pi*w)**.9, z=z0 - L/2 + L*suave(w), talon=K(w, (0, talon[1] if s > 0 else -talon[0]*.6), (.4, talon[1]*.5), (1, -talon[0] if s > 0 else talon[1]*.5)), giro_=giro_)
T_CAM = 1.2
def p_caminar(t):
    """Al acecho: en puntas de pie, con la capa tapándole media cara, mirando a un lado y al otro. Discretísimo: la araña le toca cada paso."""
    f = t/T_CAM; s, c = math.sin(TAU*f), math.cos(TAU*f); b2 = abs(math.sin(TAU*f + .4)); v = AVANCE['Caminar_loop']; l = seno(t, T_CAM)
    return q_(raiz=(.018*s, .006 + .026*b2, .0), girar=(7, 4*c, -3.5*s), pecho=(5, 10 - 4*c, 0), cab=(-3, -6 + 11*l, 2.5*s), parp=(.20, .20), mira=(22*l, 0), ceno=(9, 9), cejas=((.006 + .02*max(0, s), 11), (.006 + .02*max(0, -s), 11)), cuello=.75, manos=dict(D=dict(D_TAPA), I=T_COPA), copa=pe((-.250, .470 + .010*b2, .180), (-5, 20, 6)), alas=dict(D=ala(cierra=.85, vuelo=.95), I=ala(cierra=.30)), orejas=((8*s, 0), (-8*s, 0)),
              pies=dict(D=paso(f, -.012, v, T_CAM, .60, .075, 6, (4, 44)), I=paso(f + .5, .012, v, T_CAM, .60, .075, -6, (4, 44))), arana=dict(violin=1.0, arco=2*f, brazos=((14, 10), (20, 14)), mira=(10*s, 0), patas=f), viento=(0, 0, -.7), fx={})
T_CRR = .56
def p_correr(t):
    """Corre inclinado con la capa volando atrás y la copa bien derecha adelante: primero la copa, después él."""
    f = t/T_CRR; s, c = math.sin(TAU*f), math.cos(TAU*f); b2 = math.sin(TAU*2*f); v = AVANCE['Correr_loop']
    return q_(raiz=(.012*s, .020 + .032*b2, 0), girar=(20 + 2*b2, 6*c, -4*s), pecho=(4, -10*c, 0), cab=(-19 - 2*b2, -3*c, 3*s), parp=(.02, .02), pup=.85, mira=(0, 2), boca=16 + 6*b2, cejas=((.034, -14),)*2, cuello=.5, aplasta=1 + .03*b2, respira=.8, manos=dict(D=mano((.30, .47 + .05*c, -.13 - .05*c), codo=(1, -.1, -1)), I=T_COPA), copa=cu((-.210, .560 + .012*b2, .330), (0, 20, 0)), alas=dict(D=ala(cierra=.05, vuelo=1.12, atras=8), I=ala(cierra=.10, vuelo=1.12)), orejas=((38 + 6*b2, 4), (34 - 6*b2, 4)),
              pies=dict(D=paso(f, 0, v, T_CRR, .40, .12, 0, (16, 58)), I=paso(f + .5, 0, v, T_CRR, .40, .12, 0, (16, 58))), arana=dict(mira=(0, 10), brazos=((70 + 10*b2, 20), (70 - 10*b2, 20)), patas=2*f), viento=(0, .8, -5.5), fx={})
T_VOL = .60
def bate(f, a=1.0, grande=1.35):
    """Un aletazo: baja con fuerza y sube recogido. Devuelve manos (en medidas del pecho) y alas."""
    s = math.sin(TAU*f); c = math.cos(TAU*f); y = .600 + .165*s*a; x = .375 - .035*max(0, c); z = .01 + .05*c
    M = lambda g: mano((g*x, y, z), codo=(1, .25 + .3*s, -.9)); A = lambda: ala(abre=1, grande=grande*(1 - .12*max(0, c)), atras=-14*c*a, fan=6*c, hoja=1 + .8*c); return dict(D=M(1), I=M(-1)), dict(D=A(), I=A())
def p_volar(t):
    """Vuela a aletazos, tendido, con los zapatos juntos atrás."""
    f = t/T_VOL; s, c = math.sin(TAU*f), math.cos(TAU*f); M, A = bate(f)
    return q_(raiz=(0, .42 - .045*s, 0), girar=(38 + 4*c, 0, 0), pecho=(4 - 4*c, 0, 0), cab=(-34 - 4*c, 0, 0), parp=(.12, .12), mira=(0, 2), cejas=((.02, 2),)*2, boca=6, cuello=.2, manos=M, alas=A, copa=COPA_B, lleno=0, frutilla=0, orejas=((24 + 8*c, -4),)*2, cadg=(14 + 4*c, 0, 0), pies=dict(D=pie(y=.06 + .03*c, z=-.10, talon=52, en='cuerpo'), I=pie(y=.05 + .03*c, z=-.12, talon=56, en='cuerpo')), arana=dict(mira=(0, 8), brazos=((60, 20), (60, 20)), patas=f), viento=(0, 0, -1.6), fx={})
T_RTR = 1.0
def p_retrocede(t):
    """Se retira de espaldas, tapado con la capa y la espada adelante: no huye, «hace una salida»."""
    f = t/T_RTR; s, c = math.sin(TAU*f), math.cos(TAU*f); b2 = abs(s); v = AVANCE['Retrocede_loop']
    return g_(raiz=(.014*s, -.020 + .016*b2, 0), girar=(-6, -14 + 4*c, -3*s), cab=(4, 10 - 4*c, 2*s), manos=dict(D=T_ESP, I=dict(I_TAPA)), espada=pe((.255, .47, .25), (66 + 4*s, 14, 0)), alas=dict(D=ala(cierra=.1), I=ala(cierra=.85)), parp=(.22, .22), mira=(8*c, 0), pies=dict(D=paso(f, .0, v, T_RTR, .60, .05, 4), I=paso(f + .5, .0, v, T_RTR, .60, .05, -14)), cuello=.8, arana=dict(mira=(0, 0), patas=f), viento=(0, 0, .8), fx={})


# ------------------------------------------------------------------------------ pelea
T_VIO = 2.5
def p_te_vio(t):
    """Está tomando y te ve: escupe el jugo del susto. Se recompone: se lo toma de un trago, frutilla incluida, cuelga la copa del cinto,
    abre la capa y desenvaina con un acorde de violín."""
    so = 1 - sube(t, .22, .30); es = pulso(t, .26, .32, .62, .78); tr = pulso(t, .84, .96, 1.20, 1.32); cu_ = sube(t, 1.34, 1.52); de = pulso(t, 1.56, 1.72, 1.82, 1.98); ab = pulso(t, 1.74, 1.92, 2.12, 2.40); no = pulso(t, 1.84, 1.90, 2.30, 2.42)
    ESC = pe((-.185, .535, .285), (0, 20, 0))
    SAC = pe((.02, .60, .30), (20, 0, -52)); ALT = pe((.300, .640, .120), (8, 0, -14))
    copa = mv(t, COPA_S, (.24, .34, ESC), (.84, .98, COPA_S), (1.24, 1.50, COPA_B)); gi = sube(t, 1.55, 1.95)
    return q_(raiz=(0, -.028*gi + .03*es, -.05*es*0), girar=(-9*es, -24*gi, 0), cadg=(2*gi, 0, 0), pecho=(-6*es - 9*ab, 0, 0), cab=(-5*(1 - gi) - 3*gi - 9*so - 22*tr + 4*es, -6 + 20*gi + 6*es, 5*(1 - gi)), parp=(.34*(1 - gi) + .17*gi + .5*so*1.0 - .32*es + .5*tr + parpadea(t, .80),)*2, pup=1 - .55*es, mira=(-4 + 4*gi, -2 + 2*gi), boca=32*es + 9*tr + 26*ab, ceno=(13*gi, 13*gi), cejas=((.020 - .016*gi + .055*es, -8 + 20*gi - 16*es), (.008 + .004*gi + .055*es, -4 + 12*gi - 16*es)), cuello=.05 + .30*gi + .65*ab + .5*es, orejas=((-14*es - 8*ab, 0),)*2, aplasta=1 + .06*es + .03*ab,
              copa=copa, lleno=1 - sube(t, .92, 1.18), frutilla=1 - sube(t, 1.10, 1.16), espada=mv(t, dict(ENV_()), (1.60, 1.76, SAC), (1.76, 1.90, ALT), (2.08, 2.36, ESP_G)), manos=dict(D=mv(t, D_CAD, (1.36, 1.56, T_ESP)), I=mv(t, T_COPA, (1.52, 1.86, mano((-.350, .600, .0), codo=(1, .1, -1))), (2.10, 2.42, I_ALTA))), alas=dict(D=ala(cierra=.22 - .10*gi, vuelo=1 + .30*ab), I=ala(cierra=.34 - .22*gi, vuelo=1 + .5*ab)), pies=dict(D=mezp(P_Q['D'], P_G['D'], sube(t, 1.60, 1.84), .04), I=mezp(P_Q['I'], P_G['I'], sube(t, 1.72, 1.96), .04)),
              arana=dict(mira=(20*es + 10*gi, 0), salta=.03*es, violin=lim(no*3), arco=5*(t - 1.84)*(no > 0), brazos=((14*no + 60*es, 10), (20*no + 60*es, 14)), patas=2*t), viento=(.15, 0, -.2 - 1.2*ab), fx=junta(aviso(t, .28, (.02, 1.36, .06), .6), lambda e: jugos(t, .29, en_cab(e, (0, .73, .20)), 9, fuerza=.9, abre=.35, dura=.55, dire=(0, .2, 1.9), tam=.75), ting(t, 1.88, en_esp, 1.5), ting(t, 1.17, lambda e: en_cab(e, (.02, .73, .20)), .6, 1), notas(t, 1.88, 3, VIO, cada=.08, n0=4, tam=.8)))
def ENV_(): return OFF['env']          # la espada en su vaina (lo anota animar)
def mezp(a, b, w, alza=0.0): q = {k: (a[k]*(1 - w) + b[k]*w if k != 'en' else a[k]) for k in a}; q['y'] += alza*math.sin(math.pi*w); return q
T_GUA = 2.0
def p_guardia(t):
    """En guardia de esgrima, con la mano de atrás en alto: la capa le cuelga del brazo. Tantea con la punta y muestra los colmillos."""
    b = resp(t, 1.0); s = seno(t, 2.0); c = math.cos(TAU*t); p = parpadea(t, 1.3)
    return g_(respira=.4 + .4*b, raiz=(0, -.028 - .012*b, .010*s), cadg=(2, 2*s, 0), pecho=(-1 + 2*b, -2*s, 0), cab=(-3 - 2*b, 14 + 3*s, 1.5*s), espada=pe((.240 + .010*s, .505 + .010*c, .262), (62 + 3*c, 22 + 4*s, 0)), manos=dict(D=T_ESP, I=mano((-.262, .640 + .012*b, -.050 + .01*s), codo=(1, -.3, -1))), parp=(.17 + p, .17 + p), boca=3 + 2*b, orejas=((-4 - 3*b, 0), (-2 - 3*b, 0)), arana=dict(mira=(10 + 8*s, 0), brazos=((34 + 10*c, 14), (34 - 10*c, 14)), patas=t/2), alas=dict(D=ala(cierra=.12), I=ala(cierra=.12 + .05*s)), viento=(.2, 0, -.3))
T_GOL = .60
def p_golpe(t):
    h = K(t, (0, 0), (.06, 1, 'd'), (.18, .55), (.60, 0)); v = math.sin(TAU*9*t)*math.exp(-9*t)
    return g_(raiz=(0, -.028 + .01*h, -.05*h), girar=(-13*h, -24 + 8*h, 5*v), cab=(-3 - 10*h, 14 - 6*h, 10*h + 6*v), parp=(.17 + .7*h, .17 + .7*h), boca=24*h, cejas=((.004 + .04*h, 12 - 30*h), (.012 + .04*h, 8 - 30*h)), ceno=(13*(1 - h), 13*(1 - h)), cuello=.35 + .5*h, orejas=((22*h, 8*h),)*2, espada=pe((.260, .47 - .05*h, .22 - .05*h), (62 - 30*h, 22, -14*h)), manos=dict(D=T_ESP, I=mano((-.262, .640 + .03*h, -.050), codo=(1, -.3, -1))), aplasta=1 - .04*h, arana=dict(mira=(10, 0), salta=.02*h, brazos=((50 + 40*h, 20),)*2), fx=junta(estrella(t, .0, V(.04, .62, .36), 0, .85, .24)))
T_FUE = 2.3
def p_golpe_fuerte(t):
    """El golpe fuerte es su gran momento: gira herido de muerte, mano en la frente, se desmaya... y como ve que nadie aplaude, se levanta."""
    h = K(t, (0, 0), (.06, 1, 'd'), (.30, 0)); g = K(t, (.05, 0), (.62, 360, 's')); f = K(t, (.50, 0), (.98, 1.04, 'a'), (1.14, .97), (1.28, 1), (1.70, 1), (2.06, 0)); sw = math.sin(TAU*.8*(t - .98))*math.exp(-.8*max(0, t - .98))*(t > .98)*(1 - sube(t, 1.65, 1.95)); es = pulso(t, 1.30, 1.40, 1.66, 1.78); D = desmayo(f, sw, es); gi = 1 - lim(f*1.5); g = 0 if t > .62 else g
    pd = lambda b_, s_: pie(x=(-s_*.056 + s_*.056*math.cos(rad(g))), z=-s_*.056*math.sin(rad(g)), giro_=b_ + g, talon=20*math.sin(math.pi*lim(t/.6)))
    return g_(**{**D, 'girar': (D['girar'][0] - 12*h, D['girar'][1] - 24*gi + g, D['girar'][2] + 8*h), 'raiz': (0, -.028*gi, -.06*h), 'cab': (D['cab'][0] - 10*h, D['cab'][1] + 20*gi, D['cab'][2] - 5*gi + 12*h), 'boca': D['boca'] + 34*pulso(t, 0, .06, .5, .8), 'pies': D['pies'] if t > .62 else dict(D=pd(12, 1), I=pd(-16, -1)), 'cuello': D['cuello'] + .4*gi, 'parp': tuple(lim(x - .15*gi + .5*h) for x in D['parp'])},
              ceno=(0, 0), espada=mv(t, ESP_G, (.03, .24, ENV_()), (1.90, 2.20, ESP_G)), manos=dict(D=mv(t, T_ESP, (.22, .48, D_FRENTE), (1.66, 1.90, T_ESP)), I=mv(t, I_ALTA, (.10, .5, I_BAJA), (.80, 1.1, I_CUELGA), (1.75, 2.15, I_ALTA))), alas=dict(D=ala(cierra=.12, vuelo=1 + .6*pulso(t, .1, .3, .6, .9)), I=ala(cierra=.12, vuelo=1 + .6*pulso(t, .1, .3, .6, .9))), arana=dict(puntaje(t, 1.22, 1.62, '3', mira=(0, 0)), patas=t), fx=junta(estrella(t, .0, V(.04, .62, .36), 0, 1.3, .28), chispas(t, .02, V(.04, .62, .36), 6, 0, 1.6, .5, .9)))
T_MAR = 2.4
def p_mareado(t):
    """Mareado de verdad: tres murcielaguitos le dan vueltas y la araña los cuenta."""
    f = t/T_MAR; s, c = math.sin(TAU*f), math.cos(TAU*f); b = math.sin(TAU*2*f)
    return g_(raiz=(.03*s, -.035 - .015*b, .02*c), girar=(5*c, -10 + 8*s, 7*s), cadg=(3*c, 0, -4*s), pecho=(4, 0, 5*c), cab=(8 + 6*c, 8*s, 12*math.sin(TAU*f + .8)), parp=(.12, .12), mareo=1.0, boca=11 + 4*b, lengua=1.0, cejas=((.03, -14), (.018, -8)), ceno=(0, 0), cuello=-.3, orejas=((20 + 8*s, 20), (20 - 8*s, 20)), espada=pe((.24, .34, .10), (128 + 6*s, 20, 0)), manos=dict(D=T_ESP, I=mano((-.245, .40 + .02*b, .06), codo=(1, -.3, -.8))), pies=dict(D=pie(x=.01, z=.05, giro_=14), I=pie(x=-.015, z=-.05, giro_=-30)), arana=dict(mira=(30*c, 14), ladea=10*s, patas=f), alas=dict(D=ala(cierra=.2), I=ala(cierra=.2)), viento=(.1, 0, -.1), fx=lambda e: murcis(e, ronda(t, 3, en_cab(e, (0, .80, .0))*V(1, 0, 1), .235, float(en_cab(e, (0, 1.06, 0))[1]), 2/T_MAR, 0, .50, .015, 10/T_MAR*1.0)))
T_CEL = 4.6
def p_celebra(t):
    """Ganó: saluda con la capa, lanza un beso y mira a la araña esperando el diez. Un 9. ¡¿NUEVE?! Pataleta. La araña ni se inmuta."""
    re = pulso(t, .15, .50, 1.05, 1.40); ar = pulso(t, 1.35, 1.65, 2.35, 2.55); mi = pulso(t, 2.35, 2.55, 3.05, 3.15); ra = pulso(t, 3.0, 3.12, 4.15, 4.40); pat = math.sin(TAU*3.4*(t - 3.1))*pulso(t, 3.1, 3.2, 4.05, 4.2); ps = [3.17 + i/6.8 for i in range(6)]
    ALTA_D = mano((.315, .720, .02), codo=(1, -.1, -.8), g=palma(1, (.4, 1, .2), (0, .2, 1)))
    return g_(girar=(30*re - 5*ar, -24*(1 - lim(re + ar + mi + ra)) - 10*mi, 0), eje=(0, .30, 0), raiz=(0, -.028 - .03*re + .018*abs(pat)*ra, -.03*re), pecho=(10*re - 8*ar, 0, 0), cab=(14*re - 12*ar + 4*ra, 14*(1 - lim(re + ar + mi + ra)) - 26*mi - 16*ra, 6*ar + 8*pat*.6), parp=(.17 + .6*re + .16*ar - .08*mi - .1*ra + parpadea(t, 2.5),)*2, feliz=(.9*ar, .9*ar), mira=(-24*mi - 14*ra, 0), boca=16*ar + 6*mi + (24 + 8*abs(pat))*ra, ceno=(13*(1 - lim(re + ar + mi)) + 6*ra, 13*(1 - lim(re + ar + mi)) + 6*ra), cejas=((.02 + .02*ar + .04*mi, -8*ar - 12*mi + 18*ra),)*2, cuello=.35 + .4*ar + .6*ra - .2*re, orejas=((-10*ar + 20*ra, 0),)*2,
              espada=mv(t, ESP_G, (.12, .45, pe((.34, .43, .05), (100, 70, 0))), (1.32, 1.62, pe((.30, .70, .06), (-6, 0, -10))), (2.35, 2.6, pe((.27, .42, .12), (120, 30, 0))), (4.1, 4.5, ESP_G)), manos=dict(D=T_ESP, I=mv(t, I_ALTA, (.12, .45, I_PECHO), (1.32, 1.62, mano((-.315, .720, .02), codo=(1, -.1, -.8), g=palma(-1, (-.4, 1, .2), (0, .2, 1)))), (2.40, 2.62, mano((-.24, .52, .20), codo=(1, -.4, -.4), g=palma(-1, (-.3, .5, 1), (0, 1, 0)))), (3.0, 3.12, mano((-.25, .40 + .05*pat, .10), codo=(1, -.2, -.8))), (4.15, 4.5, I_ALTA))),
              pies=dict(D=pie(x=.0, z=.05*re + .02, y=.075*max(0, pat), giro_=10), I=pie(x=-.01, z=-.10*re - .02, y=.075*max(0, -pat), giro_=-20)) if .2 < t < 4.2 else {n: mezp(P_G[n], dict(D=pie(x=.0, z=.02, giro_=10), I=pie(x=-.01, z=-.02, giro_=-20))[n], pulso(t, .0, .2, 4.2, 4.5)) for n in 'DI'}, alas=dict(D=ala(cierra=.12, vuelo=1 + .35*re + .4*ar, abre=.0), I=ala(cierra=.12, vuelo=1 + .35*re + .4*ar)), arana=dict(puntaje(t, 2.52, 3.95, '9', mira=(0, 0)), patas=t), viento=(.2, 0, -.3 - .8*ar),
              fx=junta(ting(t, 1.62, en_esp, 1.5), brillos(t, 1.55, (0, .95, .3), 4, 1, .5, .55, .08, 1.0), *[puff(t, a, (.055*(-1)**i, .02, .06), (2*i) % 10, 2, .55, .16) for i, a in enumerate(ps)], aviso(t, 3.05, (.0, 1.36, .06), .7), lambda e: {f'FxHumo{j}': dict(p=en_pza(e, 'Oreja' + 'DI'[j], e.m.oreja_punta['DI'[j]]) + V(0, .20*u, 0), s=max(.002, .5*(.5 + u)*lim(u*8)*lim((1 - u)*3))) for j in range(2) for u in [((t - 3.15)/.42) % 1.0] if 3.15 < t < 4.10}))

# ------------------------------------------------------------------------------ la muerte: la única vez que no actuó
T_MUE = 10.4
def _echado():
    """Tendido de espaldas, la cabeza hacia la izquierda de la cámara, la capa abierta debajo."""
    y, z = uni(V(-1, .06, 0)), uni(V(.06, 1, .10)); z = uni(z - y*np.dot(y, z)); return np.column_stack([np.cross(y, z), y, z])
G_FIN = _echado(); P_FIN = V(.42, .125, .05)          # P_FIN: dónde quedan los pies del cuerpo (la raíz) ya tendido
ESP_F = mu((.50, .040, .62), rx(rad(90)) @ np.eye(3)); COPA_F = V(-.05, .040, .74)
def tirada(t, a, T, A, B, alto):
    """Se le cae de la mano: arco corto y dos rebotes."""
    u = lim((t - a)/T); w = max(0, t - a - T); return A if u <= 0 else [(1 - u, A), (u, dict(B, p=tuple(np.asarray(B['p']) + V(0, 4*alto*u*(1 - u) + .06*abs(math.sin(math.pi*w/.18))*math.exp(-9*w), 0))))]
def p_muerte(t):
    """Un golpe. Se mira el pecho. Se le cae la espada. Empieza el desmayo de siempre: levanta la mano hacia la frente... y no llega. Cae
    sin gracia, de verdad. La araña baja y saca un 3, como todos los días. Espera. Lo toca con una patita. Baja el cartel. Toca despacito,
    le arrima la frutilla de peluche y le pone, por fin, un 10. Él abre un ojo, lo ve, sonríe y ahí sí."""
    ho = K(t, (0, 0), (.07, 1, 'd'), (.45, .35), (.9, .2), (1.2, 0)); mira = pulso(t, .35, .60, 1.05, 1.30); ma = K(t, (1.20, 0), (1.75, .74, 's'), (1.95, .74), (2.30, 0, 'a')); ro = K(t, (1.98, 0), (2.28, 1, 'a')); ca = K(t, (2.42, 0), (2.95, 1, 'a'), (3.03, .955, 'd'), (3.12, 1, 'a')); fl = lim(ca*1.1)
    ojo = pulso(t, 8.55, 8.75, 9.45, 9.85); son = K(t, (8.80, 0), (9.05, 1)); fin = sube(t, 9.45, 9.9); vivo = 1 - sube(t, 2.6, 2.9)
    G1 = giro(9*ro - 9*ho, -24*(1 - sube(t, .1, .5)), 3*ro); G = mezcla_giro(G1, G_FIN, ca) if ca > 0 else G1; RZ = mz(V(0, -.028*(1 - sube(t, .1, .5)) - .135*ro, -.04*ho), P_FIN, ca)
    ka = lambda g, x: mezp(mezp(mezp(P_G['D' if g > 0 else 'I'], pie(giro_=g*10), sube(t, .1, .45)), pie(x=g*.01, y=.020, z=-.150, talon=74, giro_=g*8), ro), pie(giro_=g*24, talon=34), 0)
    pf = lambda g: dict(pie(x=g*.030, y=0, z=.02, talon=38, giro_=g*22), en='cuerpo')
    pies = {l: (ka(g, 0) if ca < .02 else dict(pf(g), z=.02 - .15*(1 - lim(ca*1.6)), talon=74 - 36*lim(ca*1.6))) for l, g in (('D', 1), ('I', -1))}
    # la araña
    ba = sube(t, 3.35, 3.95); toc = campana(t, 5.15, .13) + campana(t, 5.50, .13); vio = pulso(t, 6.05, 6.25, 7.30, 7.45); AR0 = KV(t, (3.35, (-.04, .66, .46)), (3.95, (.02, .085, .54)), (4.85, (.02, .085, .54)), (5.05, (-.10, .085, .46)), (5.70, (-.10, .085, .46)), (5.95, (.02, .085, .54)), (7.45, (.02, .085, .54)), (7.62, (.10, .085, .60)), (8.0, (.06, .085, .54)))
    c3 = K(t, (4.05, 0), (4.22, 1.6, 'd'), (4.32, 1.4), (5.62, 1.4), (5.80, 0, 'a')); c10 = K(t, (8.02, 0), (8.22, 2.0, 'd'), (8.34, 1.75), (20, 1.75)); num = '3' if t < 7 else '10'; yaw = K(t, (3.95, 20), (4.85, 20), (5.0, -110), (5.70, -110), (5.90, 10), (7.45, 10), (7.55, -40), (8.0, 14)); baj = pulso(t, 5.62, 5.85, 6.05, 6.25) + .55*sube(t, 7.40, 7.60)*(1 - sube(t, 7.95, 8.1)) + .35*sube(t, 9.5, 9.9)
    def fx(e):
        o = {}
        if t > 7.42: u = lim((t - 7.42)/.45); o['FxPeluche'] = dict(p=mz(V(.20, .10, .84), V(-.165, .100, .400), suave(u)) + V(0, .05*math.sin(math.pi*u), 0), g=giro(-14, -10, 16 - 40*(1 - u)), s=max(.002, 1.0*lim((t - 7.42)*8)))
        return o
    D_A = mano((.13, .60 + .20*ma, .16 + .06*ma), codo=(1.3, .1, .1), g=palma(1, (-.8, .8, .3), (0, .2, 1)))
    fd = mano((.285, .500, .0), codo=(1, 0, -.4)); fi = mano((-.285, .520, .0), codo=(1, 0, -.4)); caeD = sube(t, 2.0, 2.35)
    return g_(girar=G, eje=(0, 0, 0), raiz=tuple(RZ), cadg=(0, 0, 0), pecho=(14*mira + 10*ro*(1 - ca), 0, 0), cab=((-3 - 12*ho + 30*mira + 16*ro*(1 - ca) - 4*ca + 6*ma), 14*(1 - sube(t, .1, .5)) - 74*fl + 4*son, 4*mira + 8*ro*(1 - ca) - 6*fl), parp=(lim(.17 + .55*ho*(t < .3) + .10*mira + .30*ro + .60*ca) - .88*ojo, lim(.17 + .55*ho*(t < .3) + .10*mira + .30*ro + .60*ca) - .35*ojo), pup=1 - .3*mira, mira=(-14*ojo*1.0, -20*mira - 8*ojo), ceno=(13*(1 - lim(t*4)),)*2, boca=20*ho*(t < .4) + 6*mira + 9*ma + 8*ro + 3*fl*(1 - son) + 1.5*son, cejas=((.004 + .03*lim(t*3), -14*lim(t*3)),)*2, feliz=(.95*fin, .95*fin), respira=.4*vivo + .30*ojo, cuello=.35 - .7*sube(t, .1, .6), orejas=((14*mira + 24*ro + 14*fin, 14 + 10*fin), (14*mira + 24*ro + 14*fin, 14 + 10*fin)),
              espada=mv(t, ESP_G, (.05, .60, pe((.23, .37, .14), (118, 20, 0)))) if t < .88 else tirada(t, .88, .30, pe((.23, .37, .14), (118, 20, 0)), ESP_F, .02), manos=dict(D=mv(t, T_ESP, (.86, 1.10, D_BAJA), (1.20, 1.72, D_A), (2.0, 2.32, D_BAJA), (2.45, 2.85, fd)), I=mv(t, I_ALTA, (.05, .35, I_PECHO), (2.10, 2.40, I_BAJA), (2.45, 2.85, fi))), copa=COPA_B if t < 2.86 else [(1 - lim((t - 2.86)/.5), COPA_B), (lim((t - 2.86)/.5) + 1e-6, mu(COPA_F, ry(rad(K(t, (2.86, -40), (3.9, 60, 'd')))) @ rx(rad(90))))],
              pies=pies, alas=dict(D=ala(cierra=.12, abre=sube(t, 2.55, 2.95), grande=1.0, fan=8), I=ala(cierra=.12, abre=sube(t, 2.55, 2.95), grande=1.0, fan=8)), firme=1.0,
              arana=dict(lugar=mu(AR0, (0, yaw, 0)) if t > 3.35 else None, w=1.0 if t > 3.42 else lim((t - 3.35)/.07), techo=2.6 if 3.35 < t < 4.05 else ('sin' if t >= 4.05 else None), mira=(0, 10*mira - 16*baj), inclina=20*baj + 6*vio*math.sin(TAU*.8*t), ladea=5*vio*math.sin(TAU*.8*t), patas=1.6*t*(ba*(1 - ba)*4 + pulso(t, 4.85, 4.9, 5.05, 5.1) + pulso(t, 5.7, 5.72, 5.9, 5.95) + pulso(t, 7.45, 7.5, 7.95, 8.0)), violin=lim(vio*3), arco=1.6*(t - 6.05)*(vio > 0), cartel=c3 if t < 7 else c10, num=num if (c3 > .01 or t > 8.02) else None, brazos=((70*toc + 10 + 14*vio, 10*vio), (66*min(1, c3 + c10) + 14*vio, 14*vio))), viento=(.05, 0, -.05),
              fx=junta(fx, estrella(t, 0, V(.04, .60, .34), 0, 1.4, .30), puff(t, 1.20, (.50, .02, .62), 0, 3, .45, .16), puff(t, 2.30, (0, .02, -.05), 3, 4, .7, .2), polvo(t, 2.95, V(-.20, .02, .05), 0, 10, .55, .9, .7), notas(t, 6.15, 6, VIO, (-.05, .34, .04), .22, 0, .60, .9), brillos(t, 8.2, V(-.36, .36, .52), 3, 0, .16, .6, .08, .8)))
T_DRR = 2.0
def p_derrotado(t):
    """Ya no se mueve. La araña sigue con el diez en alto."""
    p = p_muerte(T_MUE); p['arana'] = dict(p['arana'], ladea=2.5*seno(t, 2)); p['viento'] = (.05, 0, -.05); return p


# ------------------------------------------------------------------------------ unir, mezclar y hornear
LUGARES = ('espada', 'copa')
def _funde(a, b, w, k=None):
    """Mezcla dos posturas: números y listas se interpolan; lugares y manos se mezclan con peso, cada uno en su espacio."""
    if k in LUGARES:
        x, y = (ENV_() if q is None and k == 'espada' else q for q in (a, b)); return [(q[0]*(1 - w), q[1]) for q in _lista(x)] + [(q[0]*w, q[1]) for q in _lista(y)]
    if k == 'manos': return {n: [(q[0]*(1 - w), q[1]) for q in _lista(a[n])] + [(q[0]*w, q[1]) for q in _lista(b[n])] for n in b}
    if k == 'pies': return {n: (mezp(a[n], b[n], w) if a[n]['en'] == b[n]['en'] else (b[n] if w > .5 else a[n])) for n in b}
    if k == 'arana':
        x, y = dict(ARA0), dict(ARA0); x.update(a); y.update(b); r = {n: (_funde(x[n], y[n], w) if n not in ('lugar', 'num', 'techo') else None) for n in ARA0}; r['lugar'] = y['lugar'] if y['lugar'] is not None else x['lugar']; r['w'] = (0 if x['lugar'] is None else x['w'])*(1 - w) + (0 if y['lugar'] is None else y['w'])*w
        for n in ('num', 'techo'): r[n] = y[n] if y[n] is not None else x[n]
        return r
    if k == 'ataja': return b if w > .5 else a
    if k in ('fx', 'final'): return b
    if k == 'girar' and (isinstance(a, np.ndarray) or isinstance(b, np.ndarray)): return mezcla_giro(mat(a), mat(b), w)
    if k == 'viento': f = lambda q: np.asarray(q, float) if np.ndim(q) else V(0, 0, -float(q)); return tuple(f(a)*(1 - w) + f(b)*w)
    if isinstance(b, dict) and isinstance(a, dict): return {n: (_funde(a[n], v, w, n) if n in a else v) for n, v in b.items()}
    if isinstance(b, (int, float)) and isinstance(a, (int, float)) and not isinstance(b, bool): return a*(1 - w) + b*w
    if isinstance(b, (tuple, list, np.ndarray)) and isinstance(a, (tuple, list, np.ndarray)) and len(a) == len(b): return type(b)(_funde(x, y, w) for x, y in zip(a, b)) if not isinstance(b, np.ndarray) else np.asarray(a, float)*(1 - w) + np.asarray(b, float)*w
    return b if w > .5 else a
def desde(f, base, entra=.0, sale=.0, T=None, base2=None):
    """Que el clip salga de una postura de reposo (Idle o Guardia) y vuelva a ella (o a base2) sin salto. El reposo no se congela: sigue
    andando mientras se mezcla, y a la vuelta llega justo a su segundo 0, con la misma velocidad que trae el bucle."""
    TB = DURA[base]; fin = base2 or base; TF = DURA[fin]
    def g(t):
        p = f(t)
        if entra and t < entra: return _funde(base(t % TB), p, suave(t/entra))
        if sale and T and t > T - sale: return _funde(fin((t - T) % TF), p, suave((T - t)/sale))
        return p
    g.__doc__ = f.__doc__; g.previo = (base, TB); g.vuelve = (fin, TF) if sale else None; return g
DURA = {p_idle: T_IDLE, p_guardia: T_GUA}

CLIPS = [('Idle_loop', T_IDLE, p_idle), ('Luciernaga', T_LUC, desde(p_luciernaga, p_idle, .15, .35, T_LUC)), ('Sangre', T_SAN, desde(p_sangre, p_idle, .10, .35, T_SAN)), ('Capa', T_CAP, desde(p_capa, p_idle, .10, .30, T_CAP)), ('Duerme_loop', T_DOR, p_duerme),
         ('Caminar_loop', T_CAM, p_caminar), ('Correr_loop', T_CRR, p_correr), ('Volar_loop', T_VOL, p_volar), ('Retrocede_loop', T_RTR, p_retrocede), ('Te_vio', T_VIO, desde(p_te_vio, p_idle, .16, .20, T_VIO, p_guardia)), ('Guardia_loop', T_GUA, p_guardia),
         ('Golpe', T_GOL, desde(p_golpe, p_guardia, 0, .20, T_GOL)), ('Golpe_fuerte', T_FUE, desde(p_golpe_fuerte, p_guardia, 0, .25, T_FUE)), ('Mareado_loop', T_MAR, p_mareado), ('Celebra', T_CEL, desde(p_celebra, p_guardia, .10, .30, T_CEL)), ('Muerte', T_MUE, desde(p_muerte, p_guardia, .05)), ('Derrotado_loop', T_DRR, p_derrotado)]

def _uno(k):
    """Hornea un clip en un proceso aparte y devuelve sus cuadros."""
    m, lista = _uno.datos; n, T, f = lista[k]; r = Resortes(Conde(m)); g = []
    class Copia:
        def clip(s, nombre, dur, pose, fps=30): g.append((nombre, dur, [pose(min(dur, i/fps)) for i in range(int(round(dur*fps)) + 1)], fps))
    hornear(Copia(), r, n, T, f); return g[0]
def animar(m, solo=None, lista=None, procesos=4):
    """Hornea los clips, varios a la vez (los más largos primero)."""
    import multiprocessing as mp
    OFF['env'] = Conde(m).env
    L = [c for c in (lista or CLIPS) if solo is None or c[0] in solo]; _uno.datos = (m, L); orden = sorted(range(len(L)), key=lambda k: -L[k][1]*(2.5 if L[k][0].endswith('_loop') else 1.2))
    if procesos > 1 and len(L) > 1:
        with mp.get_context('fork').Pool(min(procesos, len(L))) as p: hechos = dict(zip(orden, p.map(_uno, orden, chunksize=1)))
    else: hechos = {k: _uno(k) for k in orden}
    for k in range(len(L)): n, T, Q, fps = hechos[k]; m.clip(n, T, lambda t, Q=Q, fps=fps: Q[min(len(Q) - 1, int(round(t*fps)))], fps)
