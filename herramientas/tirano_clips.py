"""Lo que hace el Cocodrilo tirano: sus acciones con el motor de tirano_actor.py.

Todo sale del adjetivo. Mira a los demás por encima del hocico, usa a un sapo de trono y al otro de cepillo de dientes, y se da vuelta
muy despacio cuando se les cae la cola. La corona siempre se le vuelve a torcer y él hace como que no pasó nada. Pelea como manda: remazo,
mordida, un coletazo en redondo (los sapos se agarran como banderas) y el ataque grande, «que el pantano te trague»: abre la mano, marca
el suelo, y cuando la cierra se cierran dos quijadas de barro. Si gana, dicta sentencia con el pulgar. Si pierde, los sapos lo coronan
a uno de ellos y las luciérnagas de la jaula quedan libres.
"""
import math
import numpy as np
from prismas import *
from tirano_actor import *
from actor import polvo, estrella, _lista
X, Y, Z = X_, Y_, Z_

PARA_JUEGO = False          # True: la marca, el barro y las fauces las pone el juego, no el clip

#             pieza      Hz  freno tope aire peso piso
CUELGA = [[('CapaA', 2.4, .30, 24, 1.6, .55, .02), ('CapaB', 2.5, .30, 26, 1.6, .55, .02), ('CapaC', 2.45, .30, 26, 1.6, .55, .02), ('Medalla', 2.6, .20, 40, .4, 1.8, .02), ('Llave', 2.3, .16, 55, .3, 2.4, .02), ('Anzuelo', 3.2, .18, 60, .5, 1.8, .02), ('Jaula', 1.5, .12, 70, .2, 3.0, .02)],
          [('CapaD', 2.6, .30, 24, 1.8, .55, .02), ('CapaE', 2.55, .30, 24, 1.8, .55, .02), ('CapaF', 2.7, .30, 26, 1.8, .55, .02), ('CapaG', 2.65, .30, 26, 1.8, .55, .02)],
          [('CapaH', 2.8, .30, 26, 2.0, .55, .02), ('CapaJ', 2.75, .30, 26, 2.0, .55, .02), ('CapaK', 2.9, .30, 28, 2.0, .55, .02), ('CapaL', 2.85, .30, 28, 2.0, .55, .02)]]

# ------------------------------------------------------------------------------ posturas de base
CETRO_SUELO = lugar('mundo', (.83, .970, .42), (0, -12, -3))
PIES = dict(D=pie(.02, 0, .03, 0, 8), I=pie(-.02, 0, -.02, 0, -12))
PANZA_I = mano((-.46, .84, .36), 'pecho', palma(-1, (.75, -.25, .6), (.55, .1, -.7)), codo=(1, -.2, -.6))          # la izquierda descansa en la panza
QUIETA = con(dedos=dict(D=(.95, .95, .8), I=(.52, .55, .40)), pies=PIES, manos=dict(D=toma(.02, -38), I=PANZA_I), cetro=CETRO_SUELO, cadg=(-3, -3, 0), pecho=(-4, 4, 0), cuello=(2, 0, 0), cab=(-4, 2, 0), boca=2, mira=(0, -8), parp=(.10, .10), ceno=(7, 7), cejas=((0, 8), (.006, 4)), viento=.2)
CETRO_GUARDIA = lugar('pecho', (.06, 1.00, .70), (12, 0, -46))
QG = con(pies=dict(D=pie(.10, 0, .14, 0, 16), I=pie(-.10, 0, -.12, 0, -22)), manos=dict(D=toma(.26, -10, codo=(1, -.2, -.3)), I=toma(-.30, 20, codo=(1, -.5, -.3))), dedos=dict(D=(.95, .95, .8), I=(.95, .95, .8)), cetro=CETRO_GUARDIA,
         cad=(0, -.07, 0), cadg=(6, -8, 0), pecho=(6, 8, 0), cuello=(4, 0, 0), cab=(-6, 0, 0), boca=9, mira=(0, 0), parp=(.12, .12), ceno=(18, 18), cejas=((-.010, 18), (-.004, 16)), viento=.4,
         pajes=dict(A=paje(mira=(10, 0)), B=paje(mira=(-10, 0))))
def q_(b=None, **k): return con(QUIETA if b is None else b, **k)
def g_(**k): return con(QG, **k)
def resp(t, T=2.8, f=0.0): return .5 - .5*math.cos(TAU*(t/T + f))
def parpadea(t, *cuando): return max([campana(t, c, .09) for c in cuando] + [0.0])
def temb(t, f=17, a=1.0): return a*math.sin(TAU*f*t)
def pulsos(t, *P): return max([a*math.sin(math.pi*lim((t - c)/d))**.6 for c, d, a in P] + [0.0])
def K(t, *k): return float(ks(t, *k))
def junta(*F):
    def f(e):
        o = {}
        for x in F: o.update(x(e) if callable(x) else x)
        return o
    return f
PUNO, ABIERTA, SUELTA, SENALA = (.95, .95, .8), (.02, .0, .0), (.52, .55, .40), (.95, .0, .8)
def dedos(a, b, w): return tuple(x*(1 - w) + y*w for x, y in zip(a, b))
def recorre(t, *P):
    """Un sapo que se suelta de la cola y corre: P = (segundo, (x, y, z), hacia dónde mira en grados[, forma]). Devuelve el lugar."""
    p = ks(t, *[(q[0], np.array([*q[1], q[2]], float)) + tuple(q[3:]) for q in P]); return lugar('mundo', tuple(p[:3]), (0, float(p[3]), 0))
def corre_(t, on, hz=6.0): return dict(paso=TAU*hz*t if on > .05 else None, zancada=34*on, salta=.045*on*abs(math.sin(TAU*hz*t)))


# ------------------------------------------------------------------------------ efectos
def aviso(t, t0, c=(0, 2.78, .10), dura=1.0):
    u = (t - t0)/dura
    if not 0 <= u <= 1: return {}
    return {'FxAviso': dict(p=V(*c) + V(0, .06*math.sin(u*TAU*2), 0), g=(0, 0, 10*math.sin(u*TAU*3)), s=K(u, (0, .2), (.12, 1.25, 'r'), (.25, 1.0), (.8, 1.0), (1, .002)))}
def zetas(t, T, c=(.25, 2.15, .30)):
    out = {}
    for i in range(3): u = (t/T + i/3) % 1.0; out[f'FxZeta{i}'] = dict(p=V(*c) + V(.22*u + .05*math.sin(u*TAU), .62*u, 0), g=(0, -20, 14*math.sin(u*TAU)), s=(.6 + .8*u)*lim(u*6)*lim((1 - u)*4))
    return out
def notas(t, t0, dura, c, d=(0, .5, -.1), cada=.26, n=3):
    out = {}
    for i in range(n):
        u = ((t - t0 - i*cada)/.85)
        if u > 1 and t < t0 + dura - .85: u = u % 1.0
        if 0 <= u <= 1: out[f'FxNota{i}'] = dict(p=V(*c) + V(*d)*u + V(.10*math.sin(u*5 + i*2), 0, 0), g=(0, -10 + 20*(i % 2), 12*math.sin(u*9)), s=K(u, (0, .2), (.15, 1.15, 'r'), (.7, 1.0), (1, .002)))
    return out
def salpica(t, t0, c, n0=0, n=8, fuerza=2.4, abre=1.0, semi=0, g=9.0, dura=1.1, tam=1.0):
    """Goterones de barro que saltan en ronda y caen, siempre con la punta para atrás."""
    out = {}; u = t - t0
    if not 0 <= u <= dura: return out
    for i in range(n):
        a = TAU*(i/n + .11*semi) + .3*math.sin(i*5.1); f = fuerza*(.75 + .5*((i*37 + semi*13) % 10)/10); v = V(math.sin(a)*abre*(.7 + .5*(i % 2)), f, math.cos(a)*abre*(.7 + .5*(i % 2))); p = np.asarray(c, float) + v*u - V(0, .5*g*u*u, 0); w = v - V(0, g*u, 0)
        if p[1] < .02: continue
        out[f'FxBarro{n0 + i}'] = dict(p=p, g=lleva(Y, -uni(w)), s=tam*(.8 + .3*(i % 3))*lim((dura - u)*8)*lim(u*30 + .3))
    return out
def vapor(t, t0, dura, c, d, n=2, n0=0, cada=.10, tam=1.0):
    """Bufido: nubecitas que salen a chorro y se deshacen."""
    out = {}
    for i in range(n):
        u = (t - t0 - i*cada)/dura
        if 0 <= u <= 1: out[f'FxVapor{n0 + i}'] = dict(p=np.asarray(c, float) + np.asarray(d, float)*(1 - (1 - u)**2.2), g=(0, 50*i + 40*u, 30*u), s=tam*(.35 + 1.0*u)*(1 - u**2)*sube(u, 0, .10))
    return out
def onda(t, t0, c, R=1.3, dura=.5):
    u = (t - t0)/dura
    if not 0 <= u <= 1: return {}
    r = R*(.25 + .75*(1 - (1 - u)**2.4)); return {'FxOnda': dict(p=V(*c), g=(0, 30*u, 0), s=np.array([r, max(.05, 1.4*(1 - u)), r]))}
def marca(t, t0, t1, c, s=1.0):
    u = lim((t - t0)/.30)*(1 - lim((t - t1)/.20)); return {'FxMarca': dict(p=V(*c), g=(0, 14*math.sin(t*3), 0), s=max(.002, s*u*(1 + .05*math.sin(t*20))))} if u > 0 else {}
def nariz(e, l=0): g = 1 if l == 0 else -1; return e.pos['Cabeza'] + e.W['Cabeza'] @ (V(g*.15, 1.68, 1.03) - e.P['Cabeza'])
def bufido(t, t0, dura=.55, n0=0, tam=1.0):
    def f(e):
        o = {}
        for k in range(2): g = 1 if k == 0 else -1; o.update(vapor(t, t0, dura, nariz(e, k), e.W['Cabeza'] @ V(g*.34, .10, .42), 2, n0 + 2*k, .10, tam))
        return o
    return f
def ting(t, t0, tam=1.0):
    u = (t - t0)/.55
    if not 0 <= u <= 1: return {}
    def f(e): p = e.pos['Cabeza'] + e.W['Cabeza'] @ (e.m.diente_oro + V(.05, 0, .05) - e.P['Cabeza']); return {'FxBrillo0': dict(p=p, g=(0, 24, 90*u), s=max(.002, tam*math.sin(math.pi*u)**.7))}
    return f


# ------------------------------------------------------------------------------ en calma
T_IDLE = 5.6
def p_idle(t):
    """Quieto: respira hondo con la papada, tamborilea los dedos en la panza y pasa revista de un lado al otro sin bajar la nariz. Atrás,
    los sapos aguantan la cola: al gordo le tiemblan las patas y el heraldo se asoma a mirar."""
    b = resp(t, T_IDLE/2); s = seno(t, T_IDLE)
    y = K(t, (0, 2), (1.10, 2), (1.55, 24), (2.70, 22), (3.10, -20), (4.45, -18), (4.90, 2), (5.6, 2)); p = parpadea(t, 1.30, 2.92, 4.95); ta = pulso(t, 1.6, 1.8, 2.5, 2.7) + pulso(t, 3.3, 3.5, 4.3, 4.5)
    tam = lambda k: .30 + .26*ta*max(0, math.sin(TAU*(2.5*t - k)))
    return q_(respira=b, papada=.22*b, cad=(.012*s, .006*b, 0), cadg=(-3, -3 + y*.05, 1.2*s), pecho=(-4 - 2.2*b, 4 + y*.14, -1.0*s), cuello=(2, y*.20, 0), cab=(-4 - 1.5*b, y*.62, 2.5*s), mira=(y*.42, -10), parp=(.10 + p, .10 + p), boca=2 + 2.5*b,
              dedos=dict(D=PUNO, I=(tam(.0) + .08, tam(.28) + .08, .30)), cejas=((.004*b, 8), (.006 + .012*campana(t, 2.05, .30), 4 - 6*campana(t, 2.05, .30))), cola=dict(lado=5*s, onda=4, fase=t/T_IDLE),
              pajes=dict(A=paje(mira=(34*pulso(t, .5, .8, 1.9, 2.2) - 30*pulso(t, 3.4, 3.7, 4.6, 4.9), 6), ladea=4*s), B=paje(mira=(-12*s, -4), aplasta=1 - .05*pulso(t, 2.3, 2.7, 3.6, 3.9), temblor=pulso(t, 2.4, 2.7, 3.5, 3.8), cierra=pulso(t, 2.5, 2.6, 3.4, 3.5))), viento=.25 + .15*s,
              fx=(lambda e: {'FxSudor0': dict(p=e.pos['PajeB'] + e.W['PajeB'] @ V(.24, .56 + .10*math.sin(math.pi*lim((t - 2.7)/.7)) - .35*lim((t - 3.0)/.6)**2, .10), s=lim((t - 2.7)*8)*lim((3.6 - t)*8)*1.4)}) if 2.7 < t < 3.6 else {})

T_COR = 5.0
def p_corona(t):
    """Se le resbala la corona sobre una ceja. La endereza con dos dedos, se admira, sonríe y brilla el diente de oro... y la corona se
    vuelve a torcer. Él hace como que no pasó nada."""
    ca = K(t, (0, 0), (.30, 0), (.48, 1, 'a'), (.62, .86), (.74, 1)); le = pulso(t, .75, 1.20, 2.30, 2.70); en = K(t, (1.25, 0), (1.55, 1, 'r')); orgu = pulso(t, 1.75, 2.10, 3.15, 3.40); ca2 = K(t, (3.42, 0), (3.60, 1, 'R'), (4.6, .2), (5.0, 0)); lado = pulso(t, 3.62, 3.72, 4.45, 4.70)
    z = 16*ca*(1 - en) - 13*en*(1 - sube(t, 3.42, 3.50)) + 9*ca2; x = 14*ca*(1 - en) + 10*en*(1 - sube(t, 3.42, 3.50)) + 6*ca2; dy = K(t, (1.25, 0), (1.42, .05), (1.55, 0))
    arriba = mano((-.300, 1.900, .230), 'pecho', palma(-1, (.55, .80, -.15), (.80, -.35, -.40)), codo=(1, -.25, .35))
    return q_(manos=dict(D=toma(.02, -38), I=cadena(t, PANZA_I, (.72, 1.20, arriba), (2.30, 2.75, dict(PANZA_I)))), hombros=((0, 0, 0), (0, .06*le, 0)), dedos=dict(D=PUNO, I=dedos(SUELTA, (.55, .10, .15), le)),
              coronag=(x, 0, z), coronap=(-.03*ca*(1 - en), dy - .02*ca*(1 - en), .03*ca*(1 - en)), cab=(-4 + 6*ca*(1 - orgu) - 3*orgu, 2 - 8*le - 6*orgu, -7*ca*(1 - en) - 9*le + 5*orgu), cuello=(2 - 2*orgu, 0, -4*le), pecho=(-4 - 4*orgu, 4, 3*le), cadg=(-3 - 3*orgu, -3, 0),
              mira=(-6*ca - 34*lado, -8 + 26*pulso(t, .50, .62, 1.30, 1.55)), parp=(.10 + .30*orgu*0 + parpadea(t, .52, 4.6), .10 + parpadea(t, .52, 4.6)), feliz=(.92*orgu, .92*orgu), ceno=(7 - 7*orgu, 7 - 7*orgu), cejas=((.012*orgu + .010*lado, 8 - 14*orgu), (.012*orgu + .020*lado, 4 - 12*orgu)),
              boca=2 + 8*pulso(t, 2.35, 2.55, 3.05, 3.3), respira=.3 + .7*orgu, papada=.5*orgu, cola=dict(lado=4*seno(t, 5), onda=4, fase=t/5),
              pajes=dict(A=paje(mira=(20*orgu, 14*ca), cierra=0), B=paje(mira=(-26*lado, 10*ca))), fx=ting(t, 2.55, 1.2))

T_TRO = 6.8; SILLA = V(0, 0, .44)
def p_trono(t):
    """Chasquea los dedos y el sapo gordo corre a ponerse abajo: es el trono. Se sienta (el sapo queda como panqueque), se acomoda, bosteza
    mostrando toda la boca y al pararse el sapo vuelve a inflarse de golpe y corre a su puesto."""
    se = K(t, (1.45, 0), (1.95, 1, 'a'), (2.10, .90), (2.25, 1), (5.10, 1), (5.45, 0, 's')); alto = pulso(t, .10, .40, .70, 1.05); snap = campana(t, .55, .06); bo = K(t, (3.0, 0), (3.55, 1), (4.15, 1), (4.45, 0)); br = pulso(t, 2.3, 2.7, 4.9, 5.2)
    I_snap = mano((-.60, 1.36, .42), 'pecho', palma(-1, (.10, .85, .45), (.85, .1, .3)), codo=(1, -.4, -.3)); I_apoya = mano((-.56, .74, .34), 'pecho', palma(-1, (.35, -.55, .7), (.7, .2, -.3)), codo=(1, .5, -.5)); I_boca = mano((-.34, 1.22, .66), 'pecho', palma(-1, (.55, .75, .2), (.5, -.1, .8)), codo=(1, -.3, -.1))
    B = [(0, (0, 0, -1.49), 0), (.62, (0, 0, -1.49), 0), (.80, (-.60, 0, -1.10), -30), (1.12, (-.62, 0, -.20), 0), (1.36, tuple(SILLA), 60), (1.45, tuple(SILLA), 0), (5.62, tuple(SILLA), 0), (5.90, (-.62, 0, -.30), 200), (6.25, (-.55, 0, -1.25), 160), (6.45, (0, 0, -1.49), 0), (6.8, (0, 0, -1.49), 0)]
    va = pulso(t, .62, .70, 1.36, 1.42) + pulso(t, 5.60, 5.66, 6.42, 6.46); w = sube(t, .60, .66)*(1 - sube(t, 6.42, 6.55)); pop = K(t, (5.10, 0), (5.35, 1, 'r'), (5.7, 0))
    ap = (1 - .54*se)*(1 + .30*pop*(1 - se)) + .03*temb(t, 9)*se
    return q_(manos=dict(D=toma(.02 - .16*se, -38), I=cadena(t, PANZA_I, (.08, .40, I_snap), (.75, 1.15, dict(PANZA_I)), (2.2, 2.7, I_apoya), (2.95, 3.35, I_boca), (4.25, 4.60, dict(I_apoya)), (5.0, 5.4, dict(PANZA_I)))),
              dedos=dict(D=PUNO, I=dedos(dedos(SUELTA, (.75*(snap > .3) + .30, .55 + .4*snap, .55), alto), (.15, .10, .10), bo)), cad=(0, -.235*se + .03*campana(t, 1.35, .15), -.12*se), cadg=(-3 - 9*se, -3, 0), pecho=(-4 - 5*br, 4 - 6*alto, 0), cuello=(2 + 4*br, 0, 0),
              cab=(-4 - 6*se - 22*bo, 2 - 14*alto + 10*br, 3*br), pies=dict(D=pie(.10*se, .05*math.sin(math.pi*lim((t - 1.5)/.3)), .03 + .30*se, -24*pulso(t, 2.0, 2.3, 4.9, 5.2), 8 + 16*se), I=pie(-.10*se, .05*math.sin(math.pi*lim((t - 1.6)/.3)), -.02 + .34*se, -28*pulso(t, 2.2, 2.5, 4.9, 5.2), -12 - 16*se)), aplasta=1 - .05*campana(t, 1.97, .10),
              mira=(-16*alto + 14*br, -10), parp=(.10 + .26*br + .7*bo + parpadea(t, .9, 5.3), .10 + .26*br + .7*bo + parpadea(t, .9, 5.3)), boca=2 + 42*bo, lengua=1.2*bo, papada=.9*bo, cejas=((.016*bo, 8 - 14*bo),)*2, respira=.3 + .7*bo, cola=dict(sube=-2 + 8*se, lado=4*seno(t, 6.8), onda=4, fase=t/6.8), colaf=1.0,
              pajes=dict(A=paje(mira=(24*alto + 10*br, 10), aplasta=1 - .08*w, temblor=.7*w, cierra=pulso(t, 3.2, 3.3, 3.9, 4.0)), B=paje(lugar=recorre(t, *B), w=w, alza=1 - w, brazos=((.5, -.8, .5), (-.5, -.8, .5)) if se < .05 else ((.9, -.25, .5), (-.9, -.25, .5)), aplasta=ap if 1.3 < t < 5.8 else 1.0, boca=14*se + 10*pop, cierra=pulso(t, 1.9, 1.95, 2.3, 2.5) + .0, mira=(0, 14*se), **corre_(t, va, 5.5))),
              fx=junta(polvo(t, 1.97, V(0, .02, .25), 0, 5, .45, .8, .5), estrella(t, .55, V(-.62, 1.80, .62), 1, .55, .22), (lambda e: {f'FxSudor{i}': dict(p=e.pos['PajeB'] + V((-1)**i*(.30 + .16*u), .34 + .22*math.sin(math.pi*u), .22), g=(0, 0, (-1)**i*-40), s=1.5*math.sin(math.pi*u)) for i in range(2) for u in [((t - 2.4)/.7 + .5*i) % 1.0]}) if 2.4 < t < 4.9 else {}))

T_CAE = 5.4
def p_se_les_cae(t):
    """A los sapos se les cae la cola. Silencio. Él se da vuelta despacio, muy despacio; el heraldo silba mirando para otro lado y el gordo
    saluda sudando. La levantan a las corridas y él resopla."""
    su = pulso(t, .72, .80, 3.05, 3.40); gi = K(t, (1.15, 0), (2.25, 1, 's'), (3.70, 1), (4.45, 0)); alerta = pulso(t, .82, .90, 1.10, 1.45); fu = pulso(t, 1.7, 2.2, 3.5, 4.0); fr = pulso(t, .88, .95, 2.9, 3.0); le = pulso(t, 3.0, 3.1, 3.6, 3.9)
    cae = 1 - .975*su
    A = lugar('mundo', (.44, 0, -2.02), (0, -22 + 34*pulso(t, 1.5, 1.8, 2.7, 2.9), 0)); B = lugar('mundo', (.46, 0, -1.40), (0, 26, 0)); w = pulso(t, .80, .92, 2.95, 3.12)
    return q_(cadg=(-3, -3 + 16*gi, 0), pecho=(-4 + 4*fu, 4 + 26*gi, -3*gi), cuello=(2, 30*gi, 0), cab=(-4 + 9*gi, 2 + 48*gi, -5*gi), mira=(30*gi, -4 - 16*gi), abre=1 + .10*alerta, pup=1 - .35*alerta - .2*fu, parp=(.10 - .15*alerta + .32*fu, .10 - .15*alerta + .22*fu), ceno=(7 + 15*fu, 7 + 15*fu),
              cejas=((.016*alerta - .012*fu, 8 + 14*fu), (.016*alerta + .014*fu, 4 + 2*fu)), boca=2 + 7*fu + 3*temb(t, 14)*pulso(t, 2.3, 2.5, 3.0, 3.2), papada=.7*pulso(t, 2.3, 2.5, 3.0, 3.2), manos=dict(D=toma(.02, -38), I=PANZA_I), dedos=dict(D=PUNO, I=dedos(SUELTA, PUNO, fu)), aplasta=1 + .02*alerta,
              colaf=cae, cola=dict(lado=2*seno(t, 5.4), onda=3*(1 - su), fase=t/5.4),
              pajes=dict(A=paje(lugar=A, w=w, alza=1 - w, aplasta=1 - .06*campana(t, .72, .1) + .04*le, brazos=((.25, -.7, -.65), (-.25, -.7, -.65)), mira=(46*pulso(t, 1.3, 1.5, 2.7, 2.9), 14*fr), boca=9*pulso(t, 1.6, 1.7, 2.7, 2.8), ladea=5*seno(t, .8)*fr),
                         B=paje(lugar=B, w=w, alza=1 - w, temblor=1.2*pulso(t, .30, .5, 2.8, 3.0), aplasta=1 - .20*pulso(t, .35, .70, .78, .90) - .10*fr, brazos=((.35, 1.25, .45 + .35*math.sin(t*TAU*3)*fr), (-.3, -.7, .7)), mira=(-14, 18*fr), boca=16*fr, cierra=pulso(t, .4, .5, .72, .80))),
              fx=junta(polvo(t, .93, V(0, .03, -1.5), 0, 8, .75, 1.0, .6), notas(t, 1.6, 1.1, (.56, .62, -1.80), (.10, .45, .15), .30, 2), bufido(t, 4.35, .60), (lambda e: {'FxSudor0': dict(p=V(.74, .62 - .30*u, -1.36), s=1.5*math.sin(math.pi*u)) for u in [((t - 1.0)/.8) % 1.0]}) if 1.0 < t < 2.8 else {}))

T_DEN = 7.0
def p_dentista(t):
    """Abre la bocaza y el sapo gordo se mete adentro a lustrarle los colmillos. Al rey se le van los ojos... y la boca se empieza a cerrar.
    El sapo la ataja con las manos, salta afuera y ¡CLAC!, por un pelo."""
    ab = K(t, (.35, 0), (.95, 1), (3.55, 1), (4.35, .68, 's'), (4.60, .78), (4.86, .72), (4.96, 0, 'a')); mal = pulso(t, 3.30, 3.70, 4.90, 5.0); des = pulso(t, 5.25, 5.55, 6.3, 6.6); lam = pulso(t, 5.15, 5.35, 5.85, 6.05)
    d0 = lugar('Mandibula', (0, 1.425, .66), (0, 0, 0))
    va = [(0, (0, 0, -1.49), 0), (.30, (0, 0, -1.49), 0), (.52, (-.80, 0, -1.15), -20), (.92, (-1.10, 0, .30), 10), (1.18, (-.70, 0, 1.42), 90), (1.30, (-.40, 0, 1.52), 150)]; vu = [(4.72, (0, 1.10, 1.10), 0), (5.02, (.10, 0, 1.95), 0), (5.55, (.14, 0, 1.95), 180), (5.80, (-.95, 0, 1.30), 230), (6.25, (-1.05, 0, -.60), 180), (6.62, (-.40, 0, -1.40), 90), (6.75, (0, 0, -1.49), 0), (7.0, (0, 0, -1.49), 0)]
    L = recorre(t, *va) if t < 1.30 else (cadena(t, recorre(1.30, *va), (1.30, 1.62, d0)) if t < 4.66 else (cadena(t, d0, (4.66, 4.80, recorre(max(t, 4.72), *vu))) if t < 4.80 else recorre(t, *vu)))
    hop = .55*math.sin(math.pi*lim((t - 1.30)/.32)) + .40*math.sin(math.pi*lim((t - 4.68)/.34)); en = 1.62 <= t < 4.68; w = sube(t, .26, .34)*(1 - sube(t, 6.70, 6.85)); lus = pulso(t, 1.80, 1.95, 3.30, 3.45); ata = pulso(t, 3.75, 3.95, 4.62, 4.70); corr = pulso(t, .28, .34, 1.26, 1.32) + pulso(t, 5.52, 5.58, 6.70, 6.76); r_ = math.sin(TAU*4.2*t)
    gi = K(t, (1.65, 0), (1.9, 52), (2.55, 52), (2.75, -52), (3.40, -52), (3.65, 0))
    br = ((.4, -.8, .4), (-.4, -.8, .4)) if not (en or t < 1.3) else (((.75 + .2*r_, .55, .75), (-.10 + .3*r_, .65, .85)) if lus > .4 else (((.35, 1.45, .10), (-.35, 1.45, .10)) if ata > .3 else ((.6, .3, .5), (-.6, .3, .5))))
    return q_(boca=2 + 48*ab + 9*lam, cab=(-4 - 17*ab + 5*des, 2 - 6*des, 4*mal), cuello=(2 + 7*ab, 0, 0), pecho=(-4 + 3*ab, 4, 0), cadg=(-3 + 2*ab, -3, 0), lengua=1.6*lam, papada=.5*ab + .6*campana(t, 5.0, .12), mira=(0, -10 - 14*ab),
              parp=(.10 + .55*pulso(t, 1.0, 1.4, 3.1, 3.4) - .10*mal + .25*des, .10 + .55*pulso(t, 1.0, 1.4, 3.1, 3.4) - .10*mal + .25*des), pup=1 + .30*mal, cejas=((.016*mal - .006*des, 8 - 22*mal), (.020*mal, 4 - 18*mal)), ceno=(7 - 7*mal, 7 - 7*mal), aplasta=1 - .025*campana(t, 5.0, .08), cola=dict(lado=5*seno(t, 7) + 8*mal*math.sin(TAU*1.4*t), onda=4, fase=t/7),
              pajes=dict(A=paje(mira=(-24, 16*ab), aplasta=1 - .06*w, temblor=.5*w, cierra=pulso(t, 4.8, 4.85, 5.2, 5.4)), B=paje(lugar=L, w=w, alza=1 - w, giro=gi if en else 0.0, brazos=br, inclina=10*lus - 8*ata, boca=22*ata + 14*pulso(t, 4.9, 5.0, 5.5, 5.6), mira=(0, 10*lus + 10*ata), aplasta=1 + .10*ata - .14*campana(t, 5.05, .08), **{**corre_(t, corr, 5.8), 'salta': hop + corre_(t, corr, 5.8)['salta']})),
              fx=junta(estrella(t, 4.97, V(0, 1.62, 1.30), 0, 1.0, .26), polvo(t, 5.03, V(.10, .02, 1.95), 0, 3, .22, .6, .4), (lambda e: {f'FxBrillo{i}': dict(p=e.pos['Mandibula'] + e.W['Mandibula'] @ (V((1, -1)[i]*.31, 1.66, .90) - e.P['Mandibula']), g=(0, 0, 200*u), s=.75*math.sin(math.pi*u)**.7) for i, t1 in ((0, 2.45), (1, 3.30)) for u in [(t - t1)/.5] if 0 < u < 1})))

T_DOR = 5.2
def p_duerme(t):
    """Duerme parado, apoyado en el remo, con la corona en la nariz y una burbuja que crece y se achica con cada ronquido. Los sapos también
    duermen, sin soltar la cola."""
    b = resp(t, T_DOR/2); ca = seno(t, T_DOR); ins = sube(b, .1, .9)
    C_ = lugar('mundo', (.36, .970, .70), (-4, -6, 6))
    return q_(cetro=C_, manos=dict(D=toma(.10, -36, codo=(1, -.2, -.4)), I=toma(-.10, 40, codo=(1, -.2, -.4))), dedos=dict(D=PUNO, I=PUNO), cad=(.01*ca, -.05 + .012*b, .03), cadg=(4, 0, 1.5*ca), pecho=(6 - 3*b, 0, 1.5*ca), cuello=(5 - 3*b, 0, 0), cab=(6 - 5*b, -6, 9 + 2*ca), parp=(1, 1), ceno=(0, 0), cejas=((-.004, -4), (-.004, -4)), boca=5 + 9*b, papada=.6*b, respira=b,
              coronag=(14, 0, 10), coronap=(-.02, -.03, .06), cola=dict(sube=-3, lado=3*ca, onda=2, fase=t/T_DOR), viento=.15,
              pajes=dict(A=paje(cierra=1, ladea=8 + 4*ca, mira=(-10, -16), boca=6*b, aplasta=.97 + .03*b), B=paje(cierra=1, ladea=-9 - 4*ca, mira=(14, -18), boca=10*(1 - b), aplasta=.94 + .04*(1 - b))),
              fx=junta(zetas(t, T_DOR, (.36, 2.30, .35)), (lambda e: {'FxMoco': dict(p=nariz(e, 1) + e.W['Cabeza'] @ V(-.05, .05, .06) + V(0, .02, .03)*(1 + ins), g=(0, 0, 0), s=.45 + .95*ins)})))


# ------------------------------------------------------------------------------ andar
T_CAM = 1.24; D_CAM = .66
def paso_pie(u, f, x, y0, D, g, apoya=.56, alza=.12, tal=26, z0=.02):
    w = (u + f) % 1.0
    if w < apoya: z = (.5 - w/apoya)*D; al = 0.0; ta = 14*max(0, (w/apoya - .72)/.28) - 10*max(0, 1 - w/.10)
    else: k = (w - apoya)/(1 - apoya); z = (suave(k) - .5)*D; al = math.sin(math.pi*k)*alza; ta = -tal*math.sin(math.pi*k)*.4 + 14*(1 - k)**3 - 10*k**4
    return pie(x, y0 + al, z + z0, ta, g)
def p_caminar(t):
    """Paso de desfile: la panza adelante, la nariz arriba, se balancea como un barco y planta el remo de bastón cada dos pasos. Los sapos
    trotan atrás con la cola en andas."""
    a = TAU*t/T_CAM; s, c = math.sin(a), math.cos(a); u = (t/T_CAM) % 1.0; w = (u + .02) % 1.0
    zc = .42 + (.5 - w/.56)*D_CAM if w < .56 else .42 + (suave((w - .56)/.44) - .5)*D_CAM; yc = 0 if w < .56 else .15*math.sin(math.pi*(w - .56)/.44); ap = max(0.0, 1 - w/.10) if w < .10 else 0.0
    return q_(pies=dict(D=paso_pie(u, .5, .02, 0, D_CAM, 10), I=paso_pie(u, 0, -.02, 0, D_CAM, -12)), cad=(-.045*s, .018*abs(c), 0), cadg=(-6, 7*s, 5.5*s), pecho=(-6 + 2*abs(s), -8*s, -4.5*s), cuello=(1, 0, 0), cab=(-7 + 2.5*math.cos(2*a), 4*s, -2.5*s), mira=(0, -10), boca=3, papada=.15 + .15*abs(c), aplasta=1 - .012*abs(s),
              cetro=lugar('mundo', (.86, .970 + yc, zc), ((zc - .42)*-26, -12, -3)), manos=dict(D=toma(.02, -38), I=mano((-.62, .86 - .02*c, .20 + .15*s), 'pecho', palma(-1, (-.1, -.35, 1), (.9, -.3, 0)), codo=(1, -.4, -.8))), dedos=dict(D=PUNO, I=(.45, .30, .3)),
              coronag=(0, 0, 3*s), cola=dict(lado=-7*s, onda=5, fase=t/T_CAM), viento=.7, parp=(.14 + parpadea(t, .9),)*2,
              pajes=dict(A=paje(paso=2*a, salta=.03*abs(math.sin(2*a)), mira=(0, 8), ladea=5*math.sin(2*a)), B=paje(paso=2*a + 1.2, salta=.025*abs(math.sin(2*a + 1.2)), mira=(0, 6), ladea=-6*math.sin(2*a + 1.2))))

T_CRR = .64; D_CRR = 1.30
def p_correr(t):
    """Carga con el remo en alto y la boca abierta: el suelo tiembla en cada paso, y los sapos van agarrados de la cola, volando como banderas."""
    a = TAU*t/T_CRR; s, c = math.sin(a), math.cos(a); u = (t/T_CRR) % 1.0; h = abs(math.sin(a + .5))
    col = lambda k: lugar(f'Cola{k}', (0, .0, 0), (0, 0, 0))
    def suj(k, dx, z): return lugar(f'Cola{k}', (dx, .62, z), (80 + 10*math.sin(2*a + k), 0, 8*math.sin(a*2 + k)))
    return q_(QG, pies=dict(D=paso_pie(u, .5, -.02, 0, D_CRR, 5, .42, .24, 60, -.05), I=paso_pie(u, 0, .02, 0, D_CRR, -5, .42, .24, 60, -.05)), cad=(-.03*s, .02 + .06*h, .03), cadg=(17, 8*s, 5*s), pecho=(13, -9*s, -4*s), cuello=(-8, 0, 0), cab=(-20 + 4*math.cos(2*a), 0, -2*s), mira=(0, 4), boca=20 + 7*math.cos(2*a), lengua=.6, papada=.4,
              cetro=lugar('pecho', (.62, 1.62 + .03*c, .34), (-26 + 8*c, 10, -14)), manos=dict(D=toma(-.02, -20, codo=(1, -.2, -.2)), I=mano((-.66, 1.02 + .05*s, .22 - .26*s), 'pecho', palma(-1, (.1, .1, 1), (.9, 0, .2)), codo=(1, -.2, -.9))), dedos=dict(D=PUNO, I=PUNO),
              coronag=(-6, 0, 5*s), coronap=(0, .03*h, 0), cola=dict(sube=12, lado=-9*s, onda=9, fase=t/T_CRR), viento=3.4, aplasta=1 + .03*h, parp=(.05, .05),
              pajes=dict(A=paje(lugar=lugar('Cola6', (.05, .74, -2.02), (78 + 9*math.sin(2*a), 12*s, 0)), alza=0, brazos=((.30, 1.35, .35), (-.30, 1.35, .35)), boca=20, mira=(0, 30), paso=2*a, zancada=40), B=paje(lugar=lugar('Cola4', (-.04, .62, -1.62), (74 + 9*math.sin(2*a + 1), -12*s, 0)), alza=0, brazos=((.30, 1.35, .35), (-.30, 1.35, .35)), boca=26, mira=(0, 30), cierra=1, paso=2*a + 1, zancada=36)),
              fx=junta(*[polvo(((t - t0) % T_CRR), 0, V(x, .03, .30), n0, 4, .40, .85, .46, .20, k, (0, .3, -1)) for k, (t0, x, n0) in enumerate(((.0, -.30, 0), (.32, .30, 4)))]))

T_RET = 1.0
def p_retrocede(t):
    """Retrocede sin dejar de amenazar: pasos cortos y el remo por delante."""
    a = TAU*t/T_RET; s, c = math.sin(a), math.cos(a); u = (t/T_RET) % 1.0
    def pp(f, x, g): w = (u + f) % 1.0; z = (w/.6 - .5)*.26 if w < .6 else (.5 - suave((w - .6)/.4))*.26; return pie(x, .07*math.sin(math.pi*(w - .6)/.4) if w >= .6 else 0.0, z + (.06 if x > 0 else -.06), 0, g)
    return g_(pies=dict(D=pp(0, .09, 14), I=pp(.5, -.09, -18)), cad=(-.025*s, -.05 + .012*abs(c), 0), cadg=(5, -6 + 4*s, 3*s), pecho=(5, 8 - 4*s, -3*s), cab=(-6, 0, 1.5*s), cola=dict(lado=8*s, onda=5, fase=t/T_RET), pajes=dict(A=paje(paso=2*a, salta=.02*abs(s), mira=(16*s, 10)), B=paje(paso=2*a + 1, salta=.02*abs(c), mira=(-16*s, 10))))


# ------------------------------------------------------------------------------ combate
T_GUA = 1.8
def p_guardia(t):
    """En guardia: gordo pero listo, el remo cruzado, la cola que azota despacio y los sapos asomados atrás, uno por cada lado."""
    b = resp(t, T_GUA); s = seno(t, T_GUA)
    return g_(respira=b, cad=(.02*s, -.07 + .018*b, 0), cadg=(6, -8 + 2*s, 1.5*s), pecho=(6 - 2*b, 8 - 2*s, -1.5*s), cab=(-6 - 2*b, 0, 2*s), boca=8 + 4*b, papada=.25*b, cola=dict(sube=3, lado=9*s, onda=8, fase=t/T_GUA), pajes=dict(A=paje(mira=(30, 8), ladea=10 + 3*s, aplasta=1 - .03*b), B=paje(mira=(-30, 8), ladea=-10 - 3*s, aplasta=1 - .03*(1 - b))))

T_VIO = 2.4; TOCA = lugar('PajeACab', (0, .33, -1.90), (0, 0, 0))
def p_te_vio(t):
    """¡Te vio! Se le achica la pupila, el heraldo saca el caracol y toca la fanfarria, y él te apunta con el remo: de rodillas."""
    al = pulso(t, .05, .16, .55, .85); sal = campana(t, .13, .10); ap = pulso(t, .75, 1.05, 1.75, 2.10); toca = pulso(t, .15, .35, 1.35, 1.55); ru = pulso(t, 1.00, 1.12, 1.50, 1.75)
    L = cadena(t, CETRO_SUELO, (.60, .84, lugar('mundo', (.86, 1.14, .46), (-6, -12, -8))), (.90, .99, lugar('mundo', (.86, .968, .46), (0, -12, -3))), (1.72, 2.12, CETRO_GUARDIA))
    atras = mano((-.70, 1.18, .02), 'pecho', palma(-1, (-.1, .3, .95), (.1, -.95, .3)), codo=(1, .1, -.9)); apunta = mano((-.90, 1.30, .84), 'cuerpo', palma(-1, (.10, .12, 1), (.85, -.50, 0)), codo=(1, -.4, -.3))
    return q_(cetro=L, manos=dict(D=cadena(t, toma(.02, -38), (1.72, 2.12, toma(.26, -10, codo=(1, -.2, -.3)))), I=cadena(t, PANZA_I, (.62, .86, atras), (.90, 1.02, apunta), (1.75, 2.12, toma(-.30, 20, codo=(1, -.5, -.3))))), dedos=dict(D=PUNO, I=dedos(dedos(SUELTA, (.95, .0, .75), pulso(t, .66, .84, 1.75, 1.95)), PUNO, sube(t, 1.8, 2.05))),
              raiz=(0, .05*sal, 0), aplasta=1 + .04*sal - .03*campana(t, 1.03, .1), abre=1 + .14*al, pup=1 - .45*al - .15*ap, parp=(.10 - .22*al, .10 - .22*al), ceno=(7 - 7*al + 15*ap, 7 - 7*al + 15*ap), cejas=((.028*al - .012*ap, 8 - 20*al + 16*ap),)*2, boca=2 + 10*al + 20*ru, papada=.8*ru,
              cad=(0, -.02*ap, .05*ap), cadg=(-3 + 7*ap, -3 + 12*ap, 0), pecho=(-4 - 6*al + 12*ap, 4 + 16*ap, 0), cuello=(2 - 4*al + 2*ap, -10*ap, 0), cab=(-4 - 6*al - 8*ap, 2 - 18*ap, 0), mira=(0, -4), coronap=(0, .04*sal, 0), cola=dict(sube=8*al, lado=6*seno(t, 1.2)*ap, onda=5, fase=t/2.4), pies=dict(D=pie(.02 + .08*sube(t, 1.7, 2.1), .06*campana(t, .90, .12), .03 + .20*pulso(t, .82, .98, 1.75, 2.1) + .11*sube(t, 1.7, 2.1), 0, 8), I=pie(-.02 - .08*sube(t, 1.7, 2.1), 0, -.02 - .10*sube(t, 1.7, 2.1), 0, -12 - 10*sube(t, 1.7, 2.1))),
              caracola=None if toca < .02 else [(1 - toca, CARACOLA_REPOSO), (toca, CARACOLA_TOCA)],
              pajes=dict(A=paje(alza=1 - toca, brazos=((.20, .55, .80), (-.35, .25, .75)), mira=(0, 22*toca), aplasta=1 + .05*toca*abs(math.sin(t*14)), boca=4*toca, cierra=pulso(t, .38, .42, 1.32, 1.36), inclina=-8*toca), B=paje(mira=(-20*al, 10), salta=.06*sal, temblor=.6*al)),
              fx=junta(aviso(t, .08), polvo(t, .99, V(.86, .03, .46), 0, 5, .40, .9, .45), notas(t, .36, 1.3, (.0, .95, -2.0), (.25, .75, .35), .22, 3)))

T_REM = 1.7
def p_remazo(t):
    """Remazo: lo levanta con las dos manos por encima de la corona, se pone en puntas de pie y lo deja caer con toda la panza."""
    su = K(t, (0, 0), (.10, -.10), (.46, 1, 'd'), (.60, 1.04), (.74, 0, 'a')); go = K(t, (.62, 0), (.76, 1, 'a'), (.84, .96), (1.12, 1), (1.50, 0)); reb = campana(t, .82, .07); T1 = .755
    L = cadena(t, CETRO_GUARDIA, (.04, .46, lugar('pecho', (.20, 1.98, .06), (-24, 0, -20))), (.62, .76, lugar('cuerpo', (.06, .80, .98), (124, 0, 0))), (1.14, 1.52, CETRO_GUARDIA))
    imp = V(.05, .03, 1.86)
    return g_(cetro=L, manos=dict(D=toma(.16, -10, codo=(1, -.1, .1)), I=toma(-.22, 14, codo=(1, -.1, .1))), raiz=(0, .05*lim(su)*(t < .74), .10*go), cad=(0, -.07 + .06*su - .06*go, -.05*su + .10*go), cadg=(6 - 12*su + 18*go, -8 + 8*go, 0), pecho=(6 - 16*su + 26*go, 8 - 6*go, 0), cuello=(4 - 6*su - 4*go, 0, 0), cab=(-6 - 6*su - 40*go, 0, 0),
              hombros=((0, .08*su, 0), (0, .08*su, 0)), boca=9 + 18*su + 12*go, ceno=(22, 22), parp=(.10 + .5*campana(t, .78, .1), .10 + .5*campana(t, .78, .1)), papada=.4*su + .5*reb, aplasta=1 + .04*su - .07*reb, pies=dict(D=pie(.10, 0, .14 + .16*go, 24*lim(su)*(t < .74), 16), I=pie(-.10, 0, -.12, 24*lim(su)*(t < .74) + 14*go, -22)), coronap=(0, .05*reb, 0), coronag=(6*go, 0, 0),
              cola=dict(sube=10*su - 6*go, lado=0, onda=4, fase=t/1.7), viento=.4 + 2*go, pajes=dict(A=paje(mira=(0, 20*su), salta=.12*math.sin(math.pi*lim((t - .77)/.30)), boca=12*go, cierra=campana(t, .85, .15)), B=paje(mira=(0, 20*su), salta=.16*math.sin(math.pi*lim((t - .79)/.34)), boca=14*go, cierra=campana(t, .87, .17))),
              fx={} if PARA_JUEGO else junta(onda(t, T1, V(.05, .02, 1.75), 1.35, .5), polvo(t, T1, imp, 0, 8, .75, 1.2, .55), salpica(t, T1, imp, 0, 8, 2.6, 1.2, 1), estrella(t, T1, imp + V(0, .22, .05), 0, 1.6, .26),
                       (lambda e: {'FxTajo0': dict(p=V(.10, 1.05, .55), g=ry(math.radians(4)) @ rz(math.radians(90)) @ ry(math.radians(-20 + 46*lim((t - .66)/.12))), s=1.28*lim((t - .655)*20)*lim((.90 - t)*9))}) if .655 < t < .90 else {}))

T_MOR = 1.5
def p_mordida(t):
    """Mordida: echa la cabeza atrás, abre todo, da un paso y la cierra de golpe (¡CLAC!); sacude lo que agarró."""
    pr = pulso(t, .04, .34, .42, .52); ab = K(t, (0, 0), (.08, 0), (.40, 1, 'd'), (.50, 1), (.565, -.12, 'a'), (.72, 0)); av = K(t, (.40, 0), (.55, 1, 'a'), (1.02, .92), (1.42, 0)); sac = pulso(t, .66, .72, 1.02, 1.14)*math.sin(TAU*4.2*t); T1 = .56
    return g_(raiz=(0, 0, .42*av), boca=9*(1 - pr) + 46*max(0, ab) - 5*(ab < 0), cab=(-6 - 22*pr - 36*av, 20*sac, -10*sac), cuello=(4 - 20*pr + 12*av, 8*sac, 0), pecho=(6 - 12*pr + 16*av, 8 - 6*av, 0), cadg=(6 - 8*pr + 12*av, -8, 0), cad=(0, -.07 - .02*pr, -.06*pr), cabp=(0, 0, .10*av),
              pies=dict(D=pie(.10, .10*math.sin(math.pi*lim((t - .40)/.16)) + .06*math.sin(math.pi*lim((t - 1.12)/.24)), .14 + (.50*av if t < 1.12 else .50*(1 - sube(t, 1.12, 1.36))) - .0, 0, 16), I=pie(-.10, .05*math.sin(math.pi*lim((t - .48)/.18)), -.12 + .30*av, 14*av, -22)), ceno=(24, 24), cejas=((-.014, 24),)*2, parp=(.05 + .45*campana(t, .58, .08) + .12*av,)*2, mira=(0, 6*av), papada=.9*max(0, ab), aplasta=1 - .04*campana(t, .58, .07),
              coronap=(0, .05*campana(t, .62, .08), 0), coronag=(0, 0, 8*sac), cetro=lugar('pecho', (.30, 1.00, .56), (12, 0, -62)), manos=dict(D=toma(.20, -10, codo=(1, -.1, -.5)), I=toma(-.24, 20, codo=(1, -.4, -.4))), cola=dict(sube=6 + 14*pr, lado=16*sac, onda=6, fase=t/1.5), viento=.4 + 2*av,
              pajes=dict(A=paje(mira=(0, 10), ladea=8*sac, temblor=.5*av), B=paje(mira=(0, 10), ladea=-10*sac, boca=10*av)), fx={} if PARA_JUEGO else junta(estrella(t, T1, V(-.05, 1.14, 1.86), 0, 1.9, .28, vuelta=40), estrella(t, T1 + .03, V(.32, 1.36, 1.70), 1, .8, .22), polvo(t, .56, V(.35, .03, .75), 0, 4, .4, .8, .45)))

T_COL = 2.0
def p_coletazo(t):
    """Coletazo en redondo: se enrolla para un lado y suelta una vuelta entera con la cola estirada. Los sapos van agarrados de la cola a los
    gritos y al final quedan mareados."""
    en = pulso(t, .04, .42, .46, .60); g = K(t, (0, 0), (.42, 42, 's'), (.50, 42), (1.14, -362, 's'), (1.22, -366), (1.36, -360)); g = 0.0 if t > 1.36 else g; T0, T1 = .52, 1.10; v = pulso(t, .50, .60, 1.05, 1.22); ba = pulso(t, .10, .40, 1.10, 1.45)
    ang = math.radians(g); mar = pulso(t, 1.25, 1.40, 1.80, 1.98); hop = .06*abs(math.sin(TAU*3.2*(t - .5)))*v
    forma = (lambda k: (-(26*v)*k, 4.0 + 2*k)) if v > .01 else None
    colg = pulso(t, .46, .56, 1.16, 1.30)
    def suj(L, sa): q = CARGA_POS[L]; return lugar(f'Cola{q[0]}', (sa, q[1] - .42, q[2] - .02), (4, 90, 84))
    return g_(girar=(0, g, 0), eje=(0, .6, 0), raiz=(0, hop, 0), pies=dict(D=pie(.08, .05*abs(math.sin(TAU*1.6*t))*v, .06, 8*v, 12, en='cuerpo'), I=pie(-.08, .05*abs(math.cos(TAU*1.6*t))*v, -.04, 8*v, -14, en='cuerpo')), cad=(0, -.07 - .07*ba, 0), cadg=(6 + 6*ba, -8 + 14*en, -8*v), pecho=(6 + 4*ba, 8 + 26*en - 22*v, 6*v), cuello=(4, 14*en - 18*v, 0), cab=(-8, 22*en - 26*v + 8*mar*math.sin(TAU*1.5*t), 4*v), mira=(18*en - 24*v, 4),
              cetro=lugar('pecho', (.10, 1.05, .70), (12, 0, -64)), manos=dict(D=toma(.24, -10, codo=(1, -.2, -.4)), I=toma(-.28, 20, codo=(1, -.4, -.4))), boca=9 + 20*v, ceno=(22, 22), cejas=((-.012, 22),)*2, coronag=(0, 0, 12*v), cola=dict(lado=-26*en, sube=2*v, onda=4*(1 - v), fase=t/2, forma=forma, peso=v), viento=.6 + 1.5*v, papada=.3*v,
              pajes={L: paje(lugar=suj(L, sa), w=colg, alza=(1 - colg)*(1 - mar*.0), brazos=((.35, 1.25, .30), (-.35, 1.25, .30)) if colg > .3 else None, boca=26*colg + 8*mar, cierra=0, paso=TAU*5*t if colg > .3 else None, zancada=30, ladea=16*mar*math.sin(TAU*1.3*t + sa*9), mira=(20*mar*math.sin(TAU*1.3*t + sa*9), 12*colg)) for L, sa in (('A', .02), ('B', -.02))},
              fx={} if PARA_JUEGO else junta(polvo(t, .62, V(0, .03, -.2), 0, 8, 1.7, 1.2, .60), (lambda e: {'FxTajo1': dict(p=V(0, .74, 0), g=(0, g + 180 + 62, 0), s=np.array([2.25, 2.2, 2.25])*lim((t - .56)*12)*lim((1.20 - t)*7))}) if .56 < t < 1.20 else {}, estrella(t, .76, V(1.9, .85, .6), 0, 1.3, .24), estrella(t, .88, V(-1.4, .85, 1.5), 1, 1.3, .24),
                       (lambda e: {f'FxEstrella{i}': dict(p=e.pos['PajeB'] + V(.24*math.sin(t*7 + i*TAU/3), .78, .24*math.cos(t*7 + i*TAU/3)), g=(0, 200*t, 0), s=.40*mar) for i in range(3)}) if t > 1.26 else {}))

T_FAU = 4.2; FAU = V(0, 0, 2.75)
def p_fauces(t):
    """¡Que el pantano te trague! Levanta el remo, el heraldo toca, abre la mano hacia ti: el suelo se marca con su corona y se vuelve barro.
    Golpea el piso, salen dos quijadas de barro y, cuando cierra el puño, se cierran. Mastican dos veces y se hunden. Él se ríe."""
    al = K(t, (0, 0), (.50, 1, 'd'), (.98, 1), (1.12, 0, 'a')); go = campana(t, 1.13, .09); man = pulso(t, .55, .90, 2.75, 3.05); ci = K(t, (2.02, 0), (2.14, 1, 'a'), (2.34, .72), (2.46, 1), (2.62, .78), (2.72, 1), (3.0, 1)); ri = pulso(t, 2.75, 2.95, 3.75, 3.95); ja = abs(math.sin(TAU*2.6*(t - 2.8)))*ri; toca = pulso(t, .10, .30, 1.35, 1.55); te = pulso(t, 1.15, 1.25, 2.0, 2.1)
    L = cadena(t, CETRO_GUARDIA, (.04, .46, lugar('pecho', (.72, 1.62, .26), (-6, 0, -8))), (.98, 1.12, lugar('mundo', (.90, .968, .44), (0, -12, -2))), (3.55, 4.0, CETRO_GUARDIA))
    abre = mano((-.52, 1.16, .56), 'pecho', palma(-1, (.10, .45, .9), (.25, -.9, .35)), codo=(1, -.35, -.4)); garra = mano((-.50, 1.24, .58), 'pecho', palma(-1, (.10, .62, .78), (.35, -.62, .70)), codo=(1, -.35, -.4))
    hI = cadena(t, toma(-.30, 20, codo=(1, -.5, -.3)), (.08, .40, mano((-.60, .95, .25), 'pecho', palma(-1, (0, -.2, 1), (.9, -.3, 0)))), (.55, .90, abre), (1.90, 2.04, garra), (2.08, 2.18, dict(abre)), (2.80, 3.10, mano((-.44, .90, .42), 'pecho', palma(-1, (.75, -.1, .6), (.55, .1, -.7)), codo=(1, -.1, -.5))), (3.55, 4.0, toma(-.30, 20, codo=(1, -.5, -.3))))
    dI = dedos(dedos(PUNO, ABIERTA, pulso(t, .55, .80, 2.03, 2.13)), SUELTA, pulso(t, 2.85, 3.05, 3.5, 3.8))
    vi = pulso(t, 2.8, 3.0, 3.7, 4.0)
    def fx(e):
        if PARA_JUEGO: return {}
        o = {}; o.update(marca(t, .55, 2.0, FAU + V(0, .012, 0), 1.18)); o.update(onda(t, 1.12, V(.90, .02, .44), 1.0, .5)); o.update(polvo(t, 1.12, V(.90, .02, .44), 0, 4, .4, .9, .45))
        ch = K(t, (1.15, .0), (1.75, 1.0, 'd'), (3.05, 1.0), (3.65, 0, 's'))
        if 1.15 < t < 3.65: o['FxCharco'] = dict(p=FAU, g=(0, 40*t, 0), s=np.array([1.30*ch, 1, 1.30*ch]))
        for i in range(5):
            u = ((t - 1.30)/.62 + i*.37) % 1.0; a = i*2.4 + 1
            if 1.35 < t < 2.0 or 2.95 < t < 3.45: o[f'FxBurbuja{i}'] = dict(p=FAU + V(math.sin(a)*.62, -.05 + .10*u, math.cos(a)*.62), s=(.5 + 1.2*u)*(u < .92)*ch)
        if 1.70 < t < 3.30:
            y = K(t, (1.70, -.42), (1.98, -.02, 'r'), (2.72, -.02), (3.25, -1.35, 'a')); cc = K(t, (1.70, 0), (2.00, .06), (2.02, .0), (2.14, 1, 'a'), (2.34, .80), (2.46, 1), (2.62, .84), (2.72, 1), (3.25, 1)); tb = .02*temb(t, 15)
            for nm, sg in (('FxFauceA', -1), ('FxFauceB', 1)): o[nm] = dict(p=FAU + V(tb, y, 0), g=(sg*84*cc, 0, 0), s=1.42)
        o.update(salpica(t, 1.74, FAU, 0, 6, 2.2, 1.1, 2, tam=1.1)); o.update({f'FxBarro{int(k[7:]) + 6}': v for k, v in salpica(t, 2.14, FAU + V(0, 1.0, 0), 0, 6, 2.0, 1.3, 5, tam=1.3).items()}); o.update(estrella(t, 2.14, FAU + V(0, 1.15, .1), 0, 2.2, .28))
        o.update(notas(t, .32, 1.1, (.0, .95, -2.0), (.25, .75, .35), .22, 3)(e) if callable(notas(t, .32, 1.1, (.0, .95, -2.0))) else notas(t, .32, 1.1, (.0, .95, -2.0), (.25, .75, .35), .22, 3))
        return o
    return g_(cetro=L, manos=dict(D=cadena(t, toma(.26, -10, codo=(1, -.2, -.3)), (.04, .40, toma(.0, -26, codo=(1, -.2, -.1))), (3.6, 4.0, toma(.26, -10, codo=(1, -.2, -.3)))), I=hI), dedos=dict(D=PUNO, I=dI), hombros=((0, .08*al, 0), (0, 0, 0)), raiz=(0, 0, 0), cad=(0, -.07 + .07*al - .05*go + .03*ja, 0), cadg=(6 - 11*al + 2*man - 8*ri, -8 + 10*man, 0),
              pecho=(6 - 15*al + 4*man - 12*ri + 3*ja, 8 + 8*man*(1 - ri), 0), cuello=(4 - 2*al, 0, 0), cab=(-6 - 6*al - 6*man*(1 - ri) - 2*ri + 6*ja, 4*man, 0), boca=9 + 20*al + 16*campana(t, 2.10, .14) + 22*ja, papada=.7*al + .6*ja, ceno=(20*(1 - ri), 20*(1 - ri)), feliz=(.95*ri, .95*ri), cejas=((-.010 + .022*ri, 20 - 30*ri),)*2, parp=(.05, .05), pup=1 - .35*man, abre=1 + .06*al, respira=.5 + .5*al,
              aplasta=1 + .02*al - .035*go - .02*campana(t, 2.14, .08) + .02*ja, pies=dict(D=pie(.10, 0, .14, 0, 16), I=pie(-.10, 0, -.12 + .06*man, 0, -22)), coronap=(0, .05*go + .025*ja, 0), cola=dict(sube=8*al + 4*te, lado=7*math.sin(TAU*1.1*t)*man, onda=6, fase=t/4.2), viento=.5 + 1.2*te,
              caracola=None if toca < .02 else [(1 - toca, CARACOLA_REPOSO), (toca, CARACOLA_TOCA)], pajes=dict(A=paje(alza=1 - toca, brazos=((.20, .55, .80), (-.35, .25, .75)), mira=(0, 22*toca), aplasta=1 + .05*toca*abs(math.sin(t*14)), cierra=pulso(t, .34, .38, 1.28, 1.32), inclina=-8*toca, salta=.05*ja), B=paje(temblor=.9*te + .4*al, mira=(-22*man, 14), cierra=pulso(t, 2.0, 2.05, 2.7, 2.9), salta=.06*ja)), fx=fx)

T_IRA = 3.0
def p_ira(t):
    """Rabieta real: patea el suelo tres veces, le sale humo por la nariz, la corona salta y suelta un rugido que le infla el buche y manda a
    los sapos a esconderse abajo de la capa. De aquí en adelante pelea enojado."""
    pi = lambda a: math.sin(math.pi*lim((t - a)/.24)); p1, p2, p3 = pi(.18), pi(.50), pi(.82); im = campana(t, .42, .06) + campana(t, .74, .06) + campana(t, 1.06, .06); to = pulso(t, 1.10, 1.45, 1.50, 1.62); ru = pulso(t, 1.52, 1.66, 2.45, 2.70); v = temb(t, 13)*ru; s = math.sin(TAU*1.55*t)*pulso(t, .1, .2, 1.0, 1.1)
    L = cadena(t, CETRO_GUARDIA, (.05, .30, lugar('pecho', (.66, 1.12, .30), (6, 0, -20))), (1.45, 1.66, lugar('pecho', (.86, 1.42, .10), (-14, 0, -44))), (2.55, 2.9, CETRO_GUARDIA))
    fuera = mano((-.98, 1.30, .22), 'pecho', palma(-1, (-.7, .5, .5), (.3, .1, .9)), codo=(1, -.2, -.5)); esc = pulso(t, 1.30, 1.55, 2.35, 2.75)
    return g_(cetro=L, manos=dict(D=toma(.05, -20, codo=(1, -.2, -.4)), I=cadena(t, toma(-.30, 20, codo=(1, -.5, -.3)), (.05, .30, mano((-.68, .96, .30), 'pecho', palma(-1, (0, .2, 1), (.9, 0, .1)))), (1.45, 1.66, fuera), (2.55, 2.9, toma(-.30, 20, codo=(1, -.5, -.3))))), dedos=dict(D=PUNO, I=dedos(PUNO, (.30, .25, .05), ru)),
              pies=dict(D=pie(.10, .20*p1 + .24*p3, .14, -10*(p1 + p3), 16), I=pie(-.10, .20*p2, -.12, -10*p2, -22)), cad=(-.05*p2 + .05*(p1 + p3), -.07 - .04*im + .05*to - .05*ru, 0), cadg=(6 - 6*to + 8*ru, -8, 5*s), pecho=(6 - 16*to + 16*ru + 1.5*v, 8, -6*s), cuello=(4 - 12*to - 4*ru, 0, 0), cab=(-6 - 2*to - 44*ru + 2*v, 6*s, -5*s + 1.5*v),
              boca=9 + 4*abs(s) - 6*to + 36*ru + 4*v, lengua=.7*ru, papada=1.2*ru + .25*v + .8*to, respira=to, ceno=(26, 26), cejas=((-.016, 28),)*2, parp=(.12 + .10*ru, .12 + .10*ru), pup=.55, mira=(0, 8*ru), aplasta=1 - .05*im + .05*to - .05*ru, coronap=(0, .13*math.sin(math.pi*lim((t - 1.06)/.34)) + .02*abs(v), 0), coronag=(0, 60*math.sin(math.pi*lim((t - 1.06)/.34))*.5, 6*s),
              cola=dict(sube=14*to + 16*ru, lado=10*s, onda=6 + 5*ru, fase=t*1.0), viento=.6 - 1.6*ru, pajes=dict(A=paje(lugar=lugar('mundo', (.34, 0, -.98), (0, 0, 0)), w=esc, alza=1 - esc, brazos=((.25, .55, .55), (-.25, .55, .55)), aplasta=1 - .28*esc, cierra=pulso(t, 1.55, 1.62, 2.4, 2.5), temblor=1.4*esc, salta=.08*im, **{k: w for k, w in corre_(t, pulso(t, 1.30, 1.34, 1.52, 1.56) + pulso(t, 2.40, 2.45, 2.72, 2.76), 6).items() if k != 'salta'}),
                         B=paje(lugar=lugar('mundo', (-.36, 0, -.92), (0, 0, 0)), w=esc, alza=1 - esc, brazos=((.25, .55, .55), (-.25, .55, .55)), aplasta=1 - .28*esc, cierra=pulso(t, 1.57, 1.64, 2.4, 2.5), temblor=1.4*esc, salta=.10*im)),
              fx=junta(polvo(t, .42, V(.45, .03, .25), 0, 4, .45, .9, .4), polvo(t, .74, V(-.45, .03, .0), 4, 4, .45, .9, .4, semi=1) if t < 1.06 else polvo(t, 1.06, V(.45, .03, .25), 0, 8, .6, 1.1, .5), bufido(t, .56, .5) if t < 1.2 else bufido(t, 1.20, .45), {} if PARA_JUEGO else onda(t, 1.66, V(0, .04, .4), 2.6, .7),
                       (lambda e: {f'FxBarro{i}': dict(p=e.pos['Cabeza'] + e.W['Cabeza'] @ (V((-1)**i*.10*(1 + i % 3), 1.45, 1.0) - e.P['Cabeza']) + (e.W['Cabeza'] @ V((-1)**i*.25*(1 + i % 3), .15 - .2*(i % 2), 1.3))*u - V(0, .9*u*u, 0), g=(60*u, 40*i, 0), s=.42*math.sin(math.pi*u)) for i in range(6) for u in [((t - 1.66)/.5 + i*.17) % 1.0]}) if 1.70 < t < 2.45 else {}))


# ------------------------------------------------------------------------------ recibir
T_GOL = .70
def p_golpe(t):
    g = K(t, (0, 0), (.07, 1, 'd'), (.70, 0)); return g_(cad=(0, -.07 - .02*g, -.05*g), cadg=(6 - 11*g, -8 + 5*g, 0), pecho=(6 - 12*g, 8 + 8*g, 5*g), cuello=(4 - 8*g, 0, 0), cab=(-6 - 6*g, 14*g, 8*g), parp=(.12 + .85*g, .12 + .85*g), boca=9 + 16*g, aplasta=1 - .035*g, papada=.6*g, coronag=(0, 0, 12*g), coronap=(0, .04*g, 0), cola=dict(sube=8*g, lado=6*g), pajes=dict(A=paje(cierra=g, salta=.05*g, mira=(10, 0)), B=paje(cierra=g, salta=.06*g, mira=(-10, 0))),
                                                                       fx=salpica(t, .04, V(0, 1.0, .55), 0, 4, 1.6, .9, 3, dura=.60, tam=.6))

T_FUE = 2.0
def p_golpe_fuerte(t):
    """Golpe fuerte: trastabilla, la panza le queda bailando y la corona se le cae sobre los ojos. Se la levanta con un dedo, furioso."""
    g = K(t, (0, 0), (.08, 1, 'd'), (.55, .55), (1.0, 0)); at = pulso(t, .08, .22, 1.45, 1.80); ta = K(t, (.18, 0), (.34, 1, 'a'), (1.18, 1), (1.40, 0, 'r')); le = pulso(t, .75, 1.10, 1.45, 1.75); cie = pulso(t, .30, .36, 1.2, 1.3)
    dedo = mano((-.20, 1.60, .52), 'pecho', palma(-1, (.35, .92, .05), (.55, -.2, .8)), codo=(1, -.2, .1))
    return g_(raiz=(0, 0, -.22*at), cad=(0, -.07 - .03*g, -.06*g), cadg=(6 - 18*g, -8, 6*g), pecho=(6 - 18*g + 4*ta, 8, 8*g), cuello=(4 - 10*g, 0, 0), cab=(-6 - 8*g + 12*ta, 12*g, 10*g - 6*le), parp=(.12 + .85*g*(1 - ta) + .3*cie, .12 + .85*g*(1 - ta) + .3*cie), boca=9 + 24*g, papada=.9*g, aplasta=1 - .05*campana(t, .12, .1), ceno=(18 + 8*le, 18 + 8*le), cejas=((-.010, 18 + 8*le),)*2,
              coronap=(.03*ta, .10*campana(t, .12, .10) - .135*ta, .250*ta), coronag=(26*ta, 0, 14*g - 8*ta), coronas=1 + .16*ta, pies=dict(D=pie(.10, .10*math.sin(math.pi*lim((t - .10)/.16)), .14 - .0*at, 0, 16), I=pie(-.10, .10*math.sin(math.pi*lim((t - .24)/.18)), -.12 - .20*at, 0, -22)),
              manos=dict(D=toma(.26, -10, codo=(1, -.2, -.3)), I=cadena(t, toma(-.30, 20, codo=(1, -.5, -.3)), (.06, .16, mano((-.88, 1.16, .20), 'pecho', None, codo=(1, .1, -.5))), (.70, 1.08, dedo), (1.45, 1.80, toma(-.30, 20, codo=(1, -.5, -.3))))), dedos=dict(D=PUNO, I=dedos(dedos(PUNO, ABIERTA, pulso(t, .06, .16, .6, .8)), SENALA, le)),
              cola=dict(sube=14*g, lado=12*g, onda=6, fase=t/2), pajes=dict(A=paje(boca=16*g, salta=.08*g, mira=(0, 16)), B=paje(boca=18*g, salta=.10*g, aplasta=1 - .10*pulso(t, .15, .25, .9, 1.2), temblor=at)), fx=junta(salpica(t, .04, V(0, 1.0, .55), 0, 6, 2.0, 1.2, 4, dura=.75, tam=.75), polvo(t, .32, V(-.4, .03, -.35), 0, 4, .4, .9, .5), bufido(t, 1.34, .42)))

T_ATU = 2.0
def p_aturdido(t):
    """Aturdido: los ojos en espiral, la lengua afuera, se bambolea y los sapos corren de un lado al otro para que no se les caiga encima."""
    a = TAU*t/T_ATU; s = math.sin(a)
    est = {f'FxEstrella{i}': dict(p=V(.52*math.sin(a + TAU*i/3), 2.48 + .05*math.sin(2*a + i), .10 + .52*math.cos(a + TAU*i/3)), g=(0, math.degrees(a)*2, 0), s=.85) for i in range(3)}
    return q_(cetro=lugar('mundo', (.86 + .02*s, .965, .46), (0, -12, -4 - 4*s)), manos=dict(D=toma(.02, -38), I=mano((-.64, .72, .18 + .06*s), 'pecho', None, codo=(1, -.3, -.6))), dedos=dict(D=PUNO, I=(.2, .2, .1)), pies=dict(D=pie(.06, 0, .06, 0, 14), I=pie(-.06, 0, -.04, 0, -20)), cad=(.07*s, -.04, .02*math.cos(a)), cadg=(2, -3 + 6*s, 7*s), pecho=(4, 4, -9*s), cuello=(5, 0, 0), cab=(3 + 5*math.cos(2*a), 12*math.sin(a + 1), 15*math.sin(a + .5)),
              mareo=1.0, parp=(.02, .02), boca=17 + 4*math.sin(2*a), lengua=2.4, papada=.2, cejas=((.016, -14), (.004, 8)), ceno=(0, 0), coronag=(0, 0, 12*math.sin(a + .2)), cola=dict(lado=-14*s, onda=6, fase=t/T_ATU), ritmo=dict(BASE['ritmo'], mareo=TAU*2/T_ATU, lengua=TAU*3/T_ATU, bichos=TAU/T_ATU),
              pajes=dict(A=paje(paso=TAU*3*t/T_ATU*2, salta=.03*abs(math.sin(TAU*6*t/T_ATU)), mira=(26*s, 22), boca=14, giro=-20*math.cos(a)), B=paje(paso=TAU*3*t/T_ATU*2 + 1, salta=.03*abs(math.cos(TAU*6*t/T_ATU)), mira=(-26*s, 22), boca=18, giro=-20*math.cos(a))), fx=est)

T_CEL = 5.6
def p_celebra(t):
    """Te ganó y dicta sentencia: estira el puño con el pulgar de costado, se hace esperar, mira a los sapos... y pulgar abajo. Después se ríe
    con toda la panza mientras los sapos aplauden por obligación."""
    ex = pulso(t, .20, .60, 2.75, 3.05); ab = K(t, (1.70, 0), (1.86, -.10), (2.02, 1, 'r'), (2.9, 1)); du = pulso(t, .80, 1.0, 1.55, 1.70); ri = pulso(t, 2.70, 2.95, 4.95, 5.25); ja = abs(math.sin(TAU*1.9*(t - 2.9)))*ri; wob = temb(t, 5, 4)*du
    ph = 90 + 118*ab
    puno = mano((-1.00, 1.30, .46), 'pecho', giro(6, 4, -ph), codo=(1, -.5, -.3)); panza = mano((-.40, .86, .44), 'pecho', palma(-1, (.80, -.10, .55), (.5, .1, -.8)), codo=(1, .1, -.5))
    apl = pulso(t, 2.35, 2.6, 5.0, 5.3); cl = .5 + .5*math.sin(TAU*3.8*t)
    return q_(manos=dict(D=toma(.02, -38), I=cadena(t, PANZA_I, (.15, .60, puno), (2.65, 3.0, panza), (5.0, 5.4, dict(PANZA_I)))), dedos=dict(D=PUNO, I=dedos(SUELTA, (.95, .95, -.15), ex)), cadg=(-3 - 5*ri, -3 + 6*ex, 0), pecho=(-4 + 5*ex*(1 - ri) - 5*ri + 5*ja, 4 + 8*ex, 0), cuello=(2 + 3*ex - 2*ri, 0, 0), cab=(-4 + 6*ex*(1 - ri) - 4*ri + 8*ja, 2 - 8*ex + 26*du*0 + 24*pulso(t, 1.05, 1.2, 1.45, 1.6), 4*du),
              mira=(26*pulso(t, 1.0, 1.1, 1.5, 1.6), -14*ex*(1 - ri) - 4), parp=(.10 + .24*du + parpadea(t, .5), .10 + .10*du + parpadea(t, .5)), ceno=(7 + 11*ab*(1 - ri) - 7*ri, 7 + 11*ab*(1 - ri) - 7*ri), feliz=(.95*ri, .95*ri), cejas=((.014*du + .016*ri - .008*ab*(1 - ri), 8 - 12*du - 14*ri + 10*ab*(1 - ri)), (-.004*du + .016*ri, 4 + 8*du - 12*ri + 10*ab*(1 - ri))),
              boca=2 + 5*ab*ex + 24*ja, lengua=.5*ja, papada=.7*ja, respira=.3 + .7*ri, cad=(0, .025*ja, 0), aplasta=1 + .022*ja - .02*campana(t, 2.02, .08), coronap=(0, .03*ja, 0), coronag=(0, 0, 5*math.sin(TAU*1.9*t)*ri), cola=dict(sube=4*ri, lado=6*seno(t, 1.4)*ri, onda=5, fase=t/1.4),
              colaf=1.0, pajes=dict(A=paje(lugar=lugar('mundo', (.62, 0, -1.55), (0, 14, 0)), w=apl, alza=1 - apl, brazos=((.32*cl + .02, .10, 1.0), (-.32*cl - .02, .10, 1.0)), salta=.09*abs(math.sin(TAU*1.9*t))*apl, boca=16*apl, mira=(-20*du, 12)), B=paje(mira=(20*du, 12), salta=.05*ja, boca=14*apl, temblor=.8*apl, aplasta=1 - .07*apl)), fx=estrella(t, 2.02, V(-1.04, 1.06, .62), 0, .75, .24))

T_MUE = 5.2; CAIDA = dict(girar=74.0, eje=(0, .10, .30), raiz=(0, .0, -.42))
def tumbado(c, t=0.0):
    """La postura de bruces: apoyado en la panza, el mentón en el suelo mirando al frente, las patas para atrás. c = cuánto cayó."""
    return dict(girar=(CAIDA['girar']*c, 0, 0), eje=CAIDA['eje'], raiz=tuple(np.array(CAIDA['raiz'])*c), pecho=(-4 + 0*c, 0, 0), cuello=(-26*c, 0, 0), cab=(-34*c, 0, 7*c), cabp=(0, 0, 0))
def bichos_libres(t, t0, dura=2.2, c=(.95, .45, .55)):
    out = {}
    for i in range(6):
        u = (t - t0 - .10*i)/dura
        if 0 <= u <= 1: a = i*1.05 + u*(5 + i % 3); r = .15 + .95*u; out[f'FxLuz{i}'] = dict(p=V(*c) + V(math.sin(a)*r - .35*u, 1.9*u**.8 + .10*math.sin(u*22 + i), math.cos(a)*r - .4*u), g=(0, math.degrees(a), 12*math.sin(u*30 + i)), s=1.15*lim(u*12)*lim((1 - u)*5))
    return out
def ronda(t, k=1.0):
    """Tres luciérnagas agradecidas que se quedan dando vueltas sobre el nuevo rey."""
    a = TAU*t/3.0; return {f'FxLuz{i}': dict(p=V(.02 + .75*math.sin(a + i*TAU/3), 1.95 + .16*math.sin(2*a + i*2), -.02 + .75*math.cos(a + i*TAU/3)), g=(0, math.degrees(a) + 120*i, 12*math.sin(6*a + i)), s=1.1*k) for i in range(3)} if k > .01 else {}
SOBRE = V(.02, 1.02, -.02)          # arriba de su espalda, donde bailan los sapos
def p_muerte(t):
    """Cae el tirano: manotea, suelta el remo y se va de panza al suelo; la corona sale volando y rueda. Silencio. Los sapos se asoman, se
    miran, el heraldo se sube a su espalda y se prueba la corona (le queda enorme). La jaula se abrió: las luciérnagas se van."""
    tam = pulso(t, .02, .14, .60, .95); s = math.sin(TAU*2.1*t)*pulso(t, .10, .30, .85, 1.05); c = K(t, (.92, 0), (1.42, 1, 'a'), (1.52, .95, 'd'), (1.64, 1, 'a')); T1 = 1.42; q = tumbado(c)
    P0 = (0, 1.985, .035); co = lugar('mundo', tuple(ks(t, (.95, V(-.02, 2.02, .40)), (1.30, V(-.25, 2.75, .95), 'd'), (1.72, V(-.62, .10, 1.55), 'a'), (1.86, V(-.72, .30, 1.62), 'd'), (2.0, V(-.82, .10, 1.62), 'a'), (2.45, V(-1.10, .10, 1.10)), (2.75, V(-1.12, .02, .90)))), (K(t, (.95, 0), (1.72, -330), (2.0, -360), (2.75, -360)), K(t, (1.72, 0), (2.75, 240)), K(t, (.95, 13), (1.72, 80), (2.45, 82), (2.60, 20), (2.70, -8), (2.75, 0))))
    A_ = [(0, (0, 0, -2.10), 0), (.85, (0, 0, -2.10), 0), (1.20, (.75, 0, -2.35), 0), (2.30, (.75, 0, -2.35), 0), (2.75, (-1.25, 0, .10), 20), (2.92, (-1.18, 0, .52), 10), (3.15, (-1.18, 0, .52), 10), (3.55, tuple(SOBRE + V(0, 0, 0)), 0), (5.2, tuple(SOBRE), 0)]
    B_ = [(0, (0, 0, -1.49), 0), (.80, (0, 0, -1.49), 0), (1.15, (-.95, 0, -1.75), 0), (2.70, (-.95, 0, -1.75), 0), (3.35, (1.25, 0, .55), -40), (5.2, (1.25, 0, .55), -58)]
    wA, wB = sube(t, .84, .92), sube(t, .78, .86); toma_ = K(t, (2.92, 0), (3.10, 1)); pone = K(t, (3.62, 0), (3.95, 1)); alza_ = pulso(t, 3.0, 3.15, 3.60, 3.95); hopA = .45*math.sin(math.pi*lim((t - 3.15)/.40)) + .12*abs(math.sin(TAU*1.6*(t - 4.1)))*sube(t, 4.1, 4.2); corA = pulso(t, 2.28, 2.34, 2.88, 2.94); corB = pulso(t, 2.70, 2.76, 3.30, 3.36); feA = sube(t, 4.05, 4.2)
    en_manos = lugar('PajeA', (0, .60, -2.02), (8, 0, 4)); puesta = lugar('PajeACab', tuple(CORONA_SAPO), (10, 0, 12), .78)
    cor = None if t < .95 else (co if t < 2.92 else cadena(t, co, (2.92, 3.10, en_manos), (3.62, 3.95, puesta)))
    re = K(t, (.45, 0), (1.05, 1, 'a'), (1.16, .94), (1.26, 1)); cet = lugar('mundo', tuple(mz(V(.83, .970, .42), V(1.02, .200, .62), re)), (80*re, -12 + 60*re, -3 - 20*re*(1 - re)))
    man = dict(D=cadena(t, toma(.02, -38), (.28, .45, mano((.95, 1.25, .25), 'pecho', None, codo=(1, .2, -.4))), (1.10, 1.42, mano((.80, .13, .92), 'mundo', palma(1, (.35, -.05, 1), (0, -1, 0)), codo=(1, .5, -.2)))), I=cadena(t, PANZA_I, (.08, .30, mano((-.95, 1.25, .25), 'pecho', None, codo=(1, .2, -.4))), (1.10, 1.42, mano((-.78, .13, .98), 'mundo', palma(-1, (-.35, -.05, 1), (0, -1, 0)), codo=(1, .5, -.2)))))
    patas = dict(D=pie(.12, .10*c, .12*c, 58*c, 16, 0, en='cadera'), I=pie(-.12, .06*c, .14*c, 64*c, -18, 0, en='cadera')) if c > .35 else dict(D=pie(.04, .08*max(0, s), .05, 10*max(0, -s), 10), I=pie(-.04, .08*max(0, -s), -.02, 10*max(0, s), -12))
    fin = lambda e, o: None
    return q_(**{**q, 'girar': (q['girar'][0] - 7*tam*(1 - c) + 0*s, 0, 6*s), 'pecho': (-4 - 10*tam*(1 - c), 4*(1 - c), -6*s), 'cab': (q['cab'][0] - 4*(1 - c) - 12*tam*(1 - c), 2*(1 - c), q['cab'][2] + 10*s)}, cad=(.05*s, 0, 0), cadg=(-3*(1 - c), -3*(1 - c), 0), pies=patas, manos=man, dedos=dict(D=dedos(PUNO, (.10, .10, .0), sube(t, .25, .35)), I=dedos(SUELTA, (.10, .10, .0), sube(t, .1, .3))), cetro=cet, jaula_vacia=sube(t, 1.10, 1.16),
              corona=cor, coronag=(0, 0, 10*tam), abre=1 + .12*tam*(1 - c), pup=1 - .4*tam, parp=(-.10*tam + .9*campana(t, 1.42, .15), -.10*tam + .9*campana(t, 1.42, .15)), ceno=(0, 0), cejas=((.022*tam, -14*tam),)*2, equis=sube(t, 1.42, 1.50), boca=2 + 24*tam*(1 - c) + 7*c, lengua=2.6*sube(t, 1.45, 1.6), papada=.6*campana(t, 1.45, .12), aplasta=1 - .07*campana(t, 1.45, .10), respira=.2,
              colaf=1 - .94*sube(t, .85, 1.0), cola=dict(sube=-68*c, lado=4*s, onda=3*(1 - c), fase=t/3), viento=.2 + 2.0*campana(t, 1.2, .3),
              pajes=dict(A=paje(lugar=recorre(t, *A_), w=wA, alza=1 - wA, brazos=((.25, 1.30, .35), (-.25, 1.30, .35)) if .5*alza_ + feA*(math.sin(TAU*1.6*(t - 4.1)) > -.3) > .3 else ((.45, -.55, .6), (-.45, -.55, .6)), mira=(-30*pulso(t, 2.0, 2.1, 2.25, 2.3) + 0, 16*pulso(t, .7, .8, 1.2, 1.4)), boca=20*pulso(t, .75, .85, 1.3, 1.5) + 14*feA, cierra=pulso(t, 1.35, 1.42, 1.8, 1.95), aplasta=1 - .20*pulso(t, 1.30, 1.42, 1.8, 2.0), **{**{k: w for k, w in corre_(t, corA, 6).items() if k != 'salta'}, 'salta': hopA}),
                         B=paje(lugar=recorre(t, *B_), w=wB, alza=1 - wB, brazos=((.10 + .30*abs(math.sin(TAU*2.2*t)), .15, 1.0), (-.10 - .30*abs(math.sin(TAU*2.2*t)), .15, 1.0)) if t > 3.5 else ((.35, .75, .45), (-.35, .75, .45)) if t < 2.0 else ((.4, -.6, .5), (-.4, -.6, .5)), mira=(34*pulso(t, 2.0, 2.1, 2.4, 2.6), 14*pulso(t, .7, .8, 1.2, 1.4) + 22*sube(t, 3.4, 3.7)), boca=22*pulso(t, .70, .80, 1.3, 1.5) + 12*sube(t, 3.9, 4.1), cierra=pulso(t, 1.35, 1.42, 1.9, 2.05), aplasta=1 - .20*pulso(t, 1.30, 1.42, 1.9, 2.1), **{**{k: w for k, w in corre_(t, corB, 6).items() if k != 'salta'}, 'salta': .06*abs(math.sin(TAU*1.6*t))*sube(t, 4.0, 4.2)})),
              fx=junta(polvo(t, T1, V(0, .03, .55), 0, 8, 1.35, 1.7, .75), {} if PARA_JUEGO else onda(t, T1, V(0, .03, .5), 2.4, .6), salpica(t, T1, V(0, .05, .9), 0, 10, 2.6, 1.9, 6, tam=1.1), estrella(t, T1, V(-.2, .75, 1.6), 0, 1.6, .28), bichos_libres(t, 1.18, 2.6), ronda(t - T_MUE, sube(t, 4.45, 4.85))))

T_DRR = 3.0
def p_derrotado(t):
    """Derrotado: el rey de panza con las X en los ojos y una pata que tiritea; arriba baila el nuevo rey, con la corona hasta los ojos, y el
    gordo lo aplaude."""
    q = tumbado(1.0); a = TAU*t/T_DRR; h = abs(math.sin(3*a)); tir = .5*campana(t, .9, .07) + .7*campana(t, 1.1, .07) + .4*campana(t, 1.28, .06); b = resp(t, T_DRR)
    return q_(**q, cadg=(0, 0, 0), pies=dict(D=pie(.12, .10, .12, 58 + 24*tir, 16, 0, en='cadera'), I=pie(-.12, .06, .14, 64, -18, 0, en='cadera')), manos=dict(D=mano((.80, .13, .92), 'mundo', palma(1, (.35, -.05, 1), (0, -1, 0)), codo=(1, .5, -.2)), I=mano((-.78, .13, .98), 'mundo', palma(-1, (-.35, -.05, 1), (0, -1, 0)), codo=(1, .5, -.2))), dedos=dict(D=(.1, .1, 0), I=(.1, .1, 0)),
              cetro=lugar('mundo', (1.02, .200, .62), (80, 48, -3)), jaula_vacia=1.0, corona=lugar('PajeACab', tuple(CORONA_SAPO), (10 + 6*math.sin(3*a), 0, 12), .78), equis=1.0, boca=9 + 2*b, lengua=2.6, ceno=(0, 0), parp=(0, 0), cejas=((0, -6),)*2, respira=.5*b, colaf=.06, cola=dict(sube=-68), viento=.2,
              pajes=dict(A=paje(lugar=lugar('mundo', tuple(SOBRE), (0, 26*math.sin(a), 0)), alza=0, salta=.13*h, aplasta=1 + .06*h - .03, ladea=9*math.sin(3*a), brazos=((.35, 1.20, .25 + .5*math.sin(3*a)), (-.35, 1.20, .25 - .5*math.sin(3*a))), boca=14 + 6*h, paso=3*a, zancada=18),
                         B=paje(lugar=lugar('mundo', (1.25, 0, .55), (0, -58, 0)), alza=0, salta=.05*abs(math.sin(3*a + .6)), brazos=((.08 + .32*abs(math.sin(6*a)), .15, 1.0), (-.08 - .32*abs(math.sin(6*a)), .15, 1.0)), mira=(-8, 24), boca=12)),
              fx=ronda(t))


# ------------------------------------------------------------------------------ mezclas entre reposos
def _funde(a, b, w, k=None):
    """Mezcla dos posturas: números y listas se interpolan; los lugares y las manos se mezclan como lugares (cada uno en su espacio)."""
    if k in ('cetro', 'caracola', 'corona'): 
        if a is None or b is None: return b if w > .5 else a
        return [(q[0]*(1 - w), q[1]) for q in _lista(a)] + [(q[0]*w, q[1]) for q in _lista(b)]
    if k == 'manos': return {l: [(q[0]*(1 - w), q[1]) for q in _lista(a[l])] + [(q[0]*w, q[1]) for q in _lista(b[l])] for l in 'DI'}
    if k == 'pajes':
        o = {}
        for L in 'AB':
            x, y = dict(PAJE0), dict(PAJE0); x.update(a.get(L, {})); y.update(b.get(L, {})); r = {n: (_funde(x[n], y[n], w) if n not in ('lugar', 'paso', 'brazos') else (y[n] if y[n] is not None else x[n])) for n in PAJE0}
            r['w'] = (0 if x['lugar'] is None else x['w'])*(1 - w) + (0 if y['lugar'] is None else y['w'])*w; o[L] = r
        return o
    if k == 'fx': return b
    if k == 'pies' and any(a[l]['en'] != b[l]['en'] for l in 'DI'): return b if w > .5 else a
    if isinstance(b, dict) and isinstance(a, dict): return {n: (_funde(a[n], v, w, n) if n in a else v) for n, v in b.items()}
    if isinstance(b, (int, float)) and isinstance(a, (int, float)) and not isinstance(b, bool): return a*(1 - w) + b*w
    if isinstance(b, (tuple, list, np.ndarray)) and isinstance(a, (tuple, list, np.ndarray)) and len(a) == len(b):
        try: return type(b)(_funde(x, y, w) for x, y in zip(a, b)) if not isinstance(b, np.ndarray) else np.asarray(a, float)*(1 - w) + np.asarray(b, float)*w
        except TypeError: return b if w > .5 else a
    return b if w > .5 else a
def desde(f, base, entra=.0, sale=.0, T=None, base2=None):
    """Que el clip salga de una postura de reposo (Idle o Guardia) y vuelva a ella (o a base2) sin salto."""
    def g(t):
        p = f(t)
        if entra and t < entra: return _funde(base(0.0), p, suave(t/entra))
        if sale and T and t > T - sale: return _funde((base2 or base)(0.0), p, suave((T - t)/sale))
        return p
    g.__doc__ = f.__doc__; return g

CLIPS = [('Idle_loop', T_IDLE, p_idle), ('Corona', T_COR, desde(p_corona, p_idle, .15, .30, T_COR)), ('Trono', T_TRO, desde(p_trono, p_idle, .15, .30, T_TRO)), ('Se_les_cae', T_CAE, desde(p_se_les_cae, p_idle, .15, .30, T_CAE)), ('Dentista', T_DEN, desde(p_dentista, p_idle, .15, .25, T_DEN)), ('Duerme_loop', T_DOR, p_duerme),
         ('Caminar_loop', T_CAM, p_caminar), ('Correr_loop', T_CRR, p_correr), ('Retrocede_loop', T_RET, p_retrocede), ('Te_vio', T_VIO, desde(p_te_vio, p_idle, .06, .30, T_VIO, p_guardia)), ('Guardia_loop', T_GUA, p_guardia),
         ('Remazo', T_REM, desde(p_remazo, p_guardia, .06, .22, T_REM)), ('Mordida', T_MOR, desde(p_mordida, p_guardia, .08, .22, T_MOR)), ('Coletazo', T_COL, desde(p_coletazo, p_guardia, .08, .25, T_COL)), ('Fauces', T_FAU, desde(p_fauces, p_guardia, .08, .25, T_FAU)), ('Ira', T_IRA, desde(p_ira, p_guardia, .10, .25, T_IRA)),
         ('Golpe', T_GOL, desde(p_golpe, p_guardia, 0, .20, T_GOL)), ('Golpe_fuerte', T_FUE, desde(p_golpe_fuerte, p_guardia, 0, .25, T_FUE)), ('Aturdido_loop', T_ATU, p_aturdido), ('Celebra', T_CEL, desde(p_celebra, p_idle, .15, .30, T_CEL)), ('Muerte', T_MUE, desde(p_muerte, p_idle, .06)), ('Derrotado_loop', T_DRR, p_derrotado)]
CLIPS_JUEGO = CLIPS

def prep(m):
    """Lugares que se miden en el modelo: la corneta colgada y en la boca, y la corona en la cabeza del sapo."""
    global CARACOLA_REPOSO, CARACOLA_TOCA, CORONA_SAPO, CARGA_POS
    P = m.piezas; CARACOLA_REPOSO = lugar('PajeA', tuple(P['Caracola']['pivote'])); hc = m.sapo['A']['hc']; CARACOLA_TOCA = lugar('PajeACab', tuple(hc + V(0, .02, .20)), (0, 0, 0)); CORONA_SAPO = hc + V(0, .055, -.01)
    CARGA_POS = dict(A=(6, float(P['Cola6']['pivote'][1]), -2.02), B=(4, float(P['Cola4']['pivote'][1]), -1.52))

def _uno(k):
    """Hornea un clip en un proceso aparte y devuelve sus cuadros."""
    m, lista = _uno.datos; n, T, f = lista[k]; a = Tirano(m); r = Resortes(a, CUELGA); g = []
    class Copia:
        def clip(s, nombre, dur, pose, fps=30): g.append((nombre, dur, [pose(min(dur, i/fps)) for i in range(int(round(dur*fps)) + 1)], fps))
    hornear(Copia(), r, n, T, f); return g[0]

def animar(m, solo=None, lista=None, procesos=4):
    """Hornea los clips, varios a la vez (los más largos primero)."""
    import multiprocessing as mp
    prep(m); L = [c for c in (lista or CLIPS) if solo is None or c[0] in solo]; _uno.datos = (m, L); orden = sorted(range(len(L)), key=lambda k: -L[k][1]*(2.5 if L[k][0].endswith('_loop') else 1.2))
    if procesos > 1 and len(L) > 1:
        with mp.get_context('fork').Pool(min(procesos, len(L))) as p: hechos = dict(zip(orden, p.map(_uno, orden, chunksize=1)))
    else: hechos = {k: _uno(k) for k in orden}
    for k in range(len(L)): n, T, Q, fps = hechos[k]; m.clip(n, T, lambda t, Q=Q, fps=fps: Q[min(len(Q) - 1, int(round(t*fps)))], fps)
