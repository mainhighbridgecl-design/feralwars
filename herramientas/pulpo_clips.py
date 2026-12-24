"""Lo que hace el Pulpo vanidoso cuando no está atacando: sus gracias, sus marchas, los golpes que recibe y la muerte (motor: pulpo_actor.py).

Todo sale del adjetivo. Tiene ocho brazos y casi todos trabajan para él: uno sostiene el espejo, otro el abanico, otro lo peina y otro lo
perfuma. Se le van los ojos al espejo en cualquier momento, también en plena pelea. La peluca tapa un secreto (tres pelos y un percebe) y
el camarón peluquero vive arriba, en el velero, retocándolo. Muere como en la ópera: tres veces.
"""
import math
import numpy as np
import actor
from prismas import *
from pulpo_actor import *
from actor import polvo, estrella, _lista, vuela, cae
X, Y, Z = X_, Y_, Z_
_viajes = actor._sin_viajes; actor._sin_viajes = lambda out, piezas, bucle, **k: _viajes(out, [n for n in piezas if n != 'FxPlumon'], bucle, **k)          # la pluma que escribe sola va rápido: no hay que esconderla
PARA_JUEGO = False          # True: la marca, la firma, los espejos de pie y las rosas las pone el juego, no el clip
rad = math.radians

# ------------------------------------------------------------------------------ dónde va cada cosa en reposo
def piso(x, z, d=None, g=7.6, rizo=26, eje=None, y=.10, **k):
    """Brazo que descansa en el suelo: baja, se acuesta y enrosca la punta."""
    d = d or (x, -.10, z); q = dict(rizo=rizo, eje=eje or (d[2]*-.75, .65 if x > 0 else -.65, d[0]*.75), sal=(1, -.10, 0), onda=.016, fija=.30); q.update(k); return br((x, y, z), d, g, **q)
def aire(p, d, g=9, **k):
    """Brazo que gesticula en el aire (medidas del cuerpo)."""
    q = dict(en='cuerpo', rizo=24, sal=(1, .30, 0), onda=.014, fija=.40); q.update(k); return br(p, d, g, **q)
ESP_Q = lugar('cuerpo', (.86, 1.16, .62), (-4, -52, -7)); ABA_Q = lugar('cuerpo', (-.74, 1.02, .66), (-10, 24, 24)); PEI_Q = lugar('cuerpo', (.74, 1.66, -.12), (10, 30, 22)); PER_Q = lugar('cuerpo', (-.86, 1.52, .02), (0, 30, 12))
T_ESP = toma('Espejo', .0, 150, giro=1); T_ABA = toma('Abanico', -.03, 200, giro=-1, r=.02); T_PEI = toma('Peine', -.02, 200, giro=1, r=.014); T_PER = toma('Perfume', -.02, 150, giro=-1, r=.085)
B_Q = dict(D0=piso(.62, .98, (.45, -.12, 1)), I0=piso(-.50, 1.02, (-.75, -.12, .8), rizo=30), D3=piso(.78, -.92, (1, -.1, -.5)), I3=piso(-.80, -.88, (-1, -.1, -.35)), D1=T_ESP, I1=T_ABA, D2=T_PEI, I2=T_PER)
COSAS = dict(espejo=ESP_Q, abanico=ABA_Q, peine=PEI_Q, perfume=PER_Q)
QUIETA = con(brazos=B_Q, **COSAS, abre_ab=.85, cab=(-3, 16, 4), cuello=(0, 4, 0), mira=(20, 2), parp=(.30, .30), cejas=((.022, -8), (.008, -4)), camaron=dict(mira=(10, 14), brazos=((40, 20), (20, 10)), corta=.2), viento=.2)
# en guardia: más bajo y más ancho, los brazos de adelante a medio alzar como quien va a bailar, el peine de florete
ESP_G = lugar('cuerpo', (.90, 1.10, .74), (-6, -40, -12)); ABA_G = lugar('cuerpo', (-.86, 1.02, .80), (-16, 30, 30)); PEI_G = lugar('cuerpo', (1.02, 1.52, .10), (24, 10, -34)); PER_G = lugar('cuerpo', (-1.00, 1.46, .06), (0, 34, 16))
B_G = dict(D0=br((.46, .13, .92), (.25, .62, .85), 6.0, rizo=17, eje=(-1, .25, .1), sal=(1, -.10, 0), onda=.02), I0=br((-.40, .13, .95), (-.35, .62, .85), 6.0, rizo=19, eje=(-1, -.3, -.1), sal=(1, -.10, 0), onda=.02, hz=.35), D3=piso(.92, -.90, (1, -.1, -.35)), I3=piso(-.94, -.86, (-1, -.1, -.25)), D1=T_ESP, I1=T_ABA, D2=T_PEI, I2=T_PER)
COSAS_G = dict(espejo=ESP_G, abanico=ABA_G, peine=PEI_G, perfume=PER_G)
QG = con(brazos=B_G, **COSAS_G, abre_ab=1.0, base=(0, -.06, .04), baseg=(5, 0, 0), cuello=(2, 0, 0), cab=(-4, 0, 0), mira=(0, 0), parp=(.16, .16), ceno=(16, 16), cejas=((.004, 12), (.012, 8)), bigote=(-6, 0), camaron=dict(mira=(0, -6), brazos=((60, 30), (60, 30)), corta=.5), viento=.4)
PEL_C = lugar('cabeza', (0, 1.80, -.04))
def q_(b=None, **k): return con(QUIETA if b is None else b, **k)
def g_(**k): return con(QG, **k)
def mv(t, A, *pasos): return cadena(t, A, *pasos)
def resp(t, T=2.8, f=0.0): return .5 - .5*math.cos(TAU*(t/T + f))
def parpadea(t, *cuando): return max([campana(t, c, .10) for c in cuando] + [0.0])
def temb(t, f=17, a=1.0): return a*math.sin(TAU*f*t)
def K(t, *k): return float(ks(t, *k))
def KV(t, *k): return tuple(float(x) for x in ks(t, *k))
def cu(p=(0, 0, 0), g=(0, 0, 0), s=1.0): return lugar('cuerpo', p, g, s)
def mu(p=(0, 0, 0), g=(0, 0, 0), s=1.0): return lugar('mundo', tuple(p), g, s)
def junta(*F):
    def f(e):
        o = {}
        for x in F: o.update(x(e) if callable(x) else x)
        return o
    return f
def en_cab(e, p): return e.pos['Cabeza'] + e.W['Cabeza'] @ (e.sq*(np.asarray(p, float) - e.P['Cabeza']))
def en_pza(e, n, p): return e.pos[n] + e.W[n] @ (float(np.max(e.S.get(n, 1.0)))*(np.asarray(p, float) - e.P[n]))
def vidrio(e): return en_pza(e, 'Espejo', e.m.espejo['c'] + V(0, 0, .05))
def boca_(e): return en_cab(e, (0, 1.22, .60))
def boquilla(e): return en_pza(e, 'Perfume', e.m.boquilla)
def recuerda(e, clave, t, t0, fn):
    """Mide algo una sola vez, en el momento t0 (de dónde salió el tiro, por ejemplo), y lo sigue contestando después."""
    M = e.__dict__.setdefault('mem', {})
    if t < t0: M.pop(clave, None); return fn()
    if clave not in M: M[clave] = fn()
    return M[clave]


# ------------------------------------------------------------------------------ efectos
def aviso(t, t0, c=(0, 3.25, .10), dura=.9, tam=1.0):
    u = (t - t0)/dura
    if not 0 <= u <= 1: return {}
    return {'FxAviso': dict(p=V(*c) + V(0, .06*math.sin(u*TAU*2), 0), g=(0, 0, 10*math.sin(u*TAU*3)), s=tam*K(u, (0, .2), (.12, 1.25, 'r'), (.25, 1.0), (.8, 1.0), (1, .002)))}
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
def corazones(t, t0, c, n=4, n0=0, d=(0, .75, .2), cada=.10, dura=.9, tam=1.0, abre=.25):
    out = {}
    for i in range(n):
        u = (t - t0 - i*cada)/dura
        if 0 <= u <= 1: out[f'FxCorazon{n0 + i}'] = dict(p=np.asarray(c, float) + V(*d)*u + V(abre*math.sin(i*2.4)*u + .05*math.sin(u*9 + i), 0, abre*.4*math.cos(i*2.4)*u), g=(0, -15 + 20*(i % 2), 14*math.sin(u*8 + i)), s=max(.002, tam*(.8 + .3*(i % 2))*K(u, (0, .2), (.16, 1.2, 'r'), (.7, 1.0), (1, .002))))
    return out
def brillos(t, t0, c, n=3, n0=0, R=.4, dura=.5, cada=.08, tam=1.0):
    out = {}
    for i in range(n):
        u = (t - t0 - i*cada)/dura
        if 0 <= u <= 1: a = 2.4*i + .7; out[f'FxBrillo{(n0 + i) % 5}'] = dict(p=np.asarray(c, float) + V(math.sin(a)*R, math.cos(a)*R*.8, .1), g=(0, -20, 90*u), s=max(.002, tam*(1 - .22*(i % 3))*math.sin(math.pi*u)**.7))
    return out
def onda(t, t0, c, R=1.3, dura=.5):
    u = (t - t0)/dura
    if not 0 <= u <= 1: return {}
    r = R*(.25 + .75*(1 - (1 - u)**2.4)); return {'FxOnda': dict(p=V(*c), g=(0, 30*u, 0), s=np.array([r, max(.05, 1.3*(1 - u)), r]))}
def marca(t, t0, t1, c, s=1.0):
    u = lim((t - t0)/.30)*(1 - lim((t - t1)/.20)); return {'FxMarca': dict(p=V(*c), g=(0, 14*math.sin(t*3), 0), s=max(.002, s*u*(1 + .05*math.sin(t*20))))} if u > 0 else {}
def chispas(t, t0, c, n=8, n0=0, fuerza=2.6, dura=.7, tam=1.0, sub=1.2):
    out = {}; u = (t - t0)/dura
    if not 0 <= u <= 1: return out
    for i in range(n): a = TAU*i/n + .4*(i % 2); r = fuerza*dura*(1 - (1 - u)**2.2)*(.7 + .3*(i % 3)); out[f'FxChispa{(n0 + i) % 10}'] = dict(p=np.asarray(c, float) + V(math.sin(a)*r, sub*(.4 + .5*(i % 3))*(1 - (1 - u)**2) - .6*u*u, math.cos(a)*r), g=(0, 160*u, 40*i), s=tam*math.sin(math.pi*min(1, u + .12))**.6)
    return out
def gotas(t, t0, c, n=12, n0=0, fuerza=2.6, dura=.9, abre=1.0, tam=1.0, semi=0, g=9.0):
    """Goterones de tinta que saltan en ronda y caen con la punta para atrás."""
    out = {}; u = t - t0
    if not 0 <= u <= dura: return out
    for i in range(n):
        a = TAU*(i/n + .11*semi) + .3*math.sin(i*5.1); f = fuerza*(.75 + .5*((i*37 + semi*13) % 10)/10); v = V(math.sin(a)*abre*(.7 + .5*(i % 2)), f, math.cos(a)*abre*(.7 + .5*(i % 2))); p = np.asarray(c, float) + v*u - V(0, .5*g*u*u, 0); w = v - V(0, g*u, 0)
        if p[1] < .02: continue
        out[f'FxGota{(n0 + i) % 12}'] = dict(p=p, g=lleva(Y, -uni(w)), s=tam*(.8 + .3*(i % 3))*lim((dura - u)*8)*lim(u*30 + .3))
    return out
def tajo(t, a, b, yaw, s=1.6, y=1.0, z=0.0, izq=False, e=0.0, k=0):
    if not a < t < b: return {}
    return {f'FxTajo{k}': dict(p=V(0, y, z), g=ry(rad(yaw)) @ rx(rad(-e)) @ (rz(math.pi) if izq else np.eye(3)), s=s*lim((t - a)*26)*lim((b - t)*9))}
def sombra(t, a, b, c, r0=.25, r1=1.1): return {'FxSombra': dict(p=V(*c), s=max(.002, (r0 + (r1 - r0)*suave((t - a)/(b - a)))*lim((t - a)*8)))} if a < t < b else {}
def mirando(d): return lleva(Z, uni(np.asarray(d, float)))
def ecos(t, t0, c, d, n=3, cada=.22, R=1.5, largo=2.4, dura=.60):
    out = {}; G = mirando(d); d = uni(np.asarray(d, float))
    for i in range(n):
        u = (t - t0 - cada*i)/dura
        if 0 <= u <= 1: out[f'FxEco{i}'] = dict(p=np.asarray(c, float) + d*largo*u, g=G @ rz(1.2*u + i), s=max(.002, (.16 + (R - .16)*u**.8)*lim((1 - u)*5)))
    return out
def bruma(t, t0, c0, c1, i, r0=.15, r1=.6, dura=1.0, gira=40):
    """Una nubecita de perfume que sale del frasco, crece y se deshace."""
    u = (t - t0)/dura
    if not 0 <= u <= 1: return {}
    p = mz(c0, c1, 1 - (1 - u)**2.2) + V(0, .06*math.sin(u*5 + i), 0); return {f'FxNube{i}': dict(p=p, g=(0, gira*u + 50*i, 20*u), s=max(.002, (r0 + (r1 - r0)*(1 - (1 - u)**2))*lim(u*12)*lim((1 - u)*3.5)))}
def nube_polvo(t, t0, c, n0=0, n=3, tam=1.0): return polvo(t, t0, np.asarray(c, float), n0, n, .22, tam, .55, .16)
def ting(t, t0, pt=(.40, 1.62, .62), tam=1.0, i=0):
    u = (t - t0)/.55
    if not 0 <= u <= 1: return {}
    return lambda e: {f'FxBrillo{i}': dict(p=en_cab(e, pt), g=(0, -20, 90*u), s=max(.002, tam*math.sin(math.pi*u)**.7))}


# ------------------------------------------------------------------------------ en calma
def abanica(t, f=1.0, a=1.0, L=ABA_Q):
    """El vaivén del abanico: gira la muñeca, no el brazo entero."""
    s = math.sin(TAU*f*t); g = L['g']; return dict(L, p=tuple(np.asarray(L['p']) + V(.02*s, .012*s, 0)*a), g=(g[0] + 5*s*a, g[1] + 12*s*a, g[2] + 9*s*a))
def peina(t, T, a=1.0, L=PEI_Q):
    """Una pasada del peine: baja apretado contra la peluca y vuelve arriba separado."""
    u = (t/T) % 1.0; y = K(u, (0, .16), (.55, -.14), (1, .16)); fu = K(u, (0, .05), (.10, 0), (.50, 0), (.62, .07), (.92, .07), (1, .05)); return dict(L, p=tuple(np.asarray(L['p']) + V(fu, y, 0)*a), g=(L['g'][0], L['g'][1], L['g'][2] - 14*y*a))
T_IDLE = 6.0
def p_idle(t):
    """No hace nada: se mira. Se abanica, el peine le repasa la peluca y el camarón le corta un pelito. De repente se acuerda de que hay
    alguien, revisa que lo estén mirando, sube una ceja y vuelve al espejo."""
    b = resp(t, 3.0); s = seno(t, 6); v = pulso(t, 3.25, 3.50, 4.70, 5.05); cej = pulso(t, 3.85, 3.98, 4.35, 4.55); p = parpadea(t, 1.2, 3.30, 5.0); ti = pulso(t, 1.6, 1.7, 2.6, 2.7)*max(0, math.sin(TAU*3*t))
    return q_(respira=b, base=(.014*s, -.016*b, 0), baseg=(0, 2*s, 1.2*s), cuello=(0, 4 - 12*v, 0), cab=(-3 - 1.5*b - 3*v, 16 - 34*v + 2.5*seno(t, 3), 4 - 9*v + 1.5*s), mira=(20 - 26*v, 2 + 3*seno(t, 2)*(1 - v)), parp=(.30 + .12*v + p, .30 + .12*v - .26*cej + p), cejas=((.022 - .006*v, -8), (.008 + .050*cej, -4 - 10*cej)),
              boca=4*pulso(t, 1.7, 1.9, 2.5, 2.8), beso=.0, bigote=(4*cej, 0), espejo=dict(ESP_Q, g=(-4 + 2*s, -52 + 3*s, -7 - 3*b)), abanico=abanica(t, 5/6), peine=peina(t, 2.0), perfume=dict(PER_Q, g=(0, 30, 12 + 4*s)),
              brazos=dict(D0=piso(.62, .98, (.45, -.12, 1), rizo=26 + 5*s), I0=piso(-.50, 1.02, (-.75, -.12, .8), rizo=30 - 14*pulso(t, 2.2, 2.6, 3.0, 3.4))), camaron=dict(mira=(10 + 20*seno(t, 3) - 30*v, 14 - 20*v), brazos=((40 + 50*pulso(t, 1.4, 1.6, 2.6, 2.8), 20), (20, 10)), corta=(.2 + .8*ti, .2), ladea=5*s), viento=.2 + .1*s)

T_RET_ = 5.2
def p_retoque(t):
    """¡Un brillo en la nariz! Se acerca al espejo espantado. El camarón se descuelga, lo empolva, el pez lo rocía dos veces, y él aprueba
    con la boca de beso y un destello."""
    ve = pulso(t, .25, .45, 4.0, 4.5); sus = pulso(t, .55, .65, 1.35, 1.6); po = pulso(t, 1.45, 1.65, 2.55, 2.75); to = max(0, math.sin(TAU*3.4*(t - 1.6)))*po; r1, r2 = campana(t, 2.95, .12), campana(t, 3.30, .12); ap = pulso(t, 3.60, 3.85, 4.60, 4.95); cierra = pulso(t, 1.55, 1.7, 2.5, 2.6)*.7 + pulso(t, 2.85, 2.92, 3.40, 3.50)
    ESP = cu((.40, 1.10, .98), (-4, -168, -4)); ESP2 = cu((.62, 1.13, .90), (-4, -80, -9)); PER = cu((-.62, 1.28, .74), (0, 62, 10))
    return q_(espejo=mv(t, ESP_Q, (.20, .55, ESP2), (4.2, 4.8, ESP_Q)), perfume=mv(t, PER_Q, (2.45, 2.80, PER), (3.45, 3.95, PER_Q)), pez=1 - .42*(r1 + r2) + .25*campana(t, 2.75, .12) + .22*campana(t, 3.13, .10), abanico=abanica(t, 4/5.2, 1 - ve), peine=PEI_Q,
              cab=(-3 + 7*ve - 2*to - 5*ap, 16 + 8*ve - 10*(r1 + r2), 4 - 6*sus + 5*ap), cuello=(3*ve, 4 + 6*ve, 0), base=(.05*ve, -.02*ve, .04*ve), baseg=(4*ve, 4*ve, 0), mira=(20 + 8*ve, 2 - 2*ve), parp=(.30*(1 - ve) + .10*ve - .1*sus + cierra, .30*(1 - ve) + .10*ve - .1*sus + cierra), pup=1 - .35*sus, cejas=((.022 + .05*sus + .02*ap, -8 - 14*sus),)*2,
              boca=26*sus, beso=1.0*pulso(t, 3.70, 3.90, 4.40, 4.65), feliz=(.0, .0), bigote=(-10*sus + 12*ap, 0), brazos=dict(I0=mv(t, B_Q['I0'], (.45, .75, aire((-.46, 1.18, .72), (.6, .7, .1), 9, rizo=16)), (1.6, 2.1, B_Q['I0']))),
              camaron=dict(mira=(16*ve, -24*ve), inclina=46*po, salta=.02*to, brazos=((30 + 80*po + 34*to, 10), (30 + 60*po - 20*to, 10)), corta=.2), tono=dict(P=0),
              fx=junta(aviso(t, .55, (.05, 3.25, .1), .8, .8), *[lambda e, i=i, a=a: {k: v for k, v in nube_polvo(t, a, en_cab(e, (.10*(-1)**i, 1.52, .60)), 3*i, 3, .55).items()} for i, a in enumerate((1.72, 2.02, 2.31))], *[lambda e, i=i, a=a: bruma(t, a, boquilla(e), en_cab(e, (-.10, 1.45, .75)), i, .10, .40, .58) for i, a in enumerate((2.95, 3.02, 3.30, 3.37))], ting(t, 4.05, (.40, 1.72, .60), 1.3), corazones(t, 3.95, (.20, 1.45, 1.0), 2, 0, (.3, .5, .1), .14, .8, .7)))

T_COLR = 6.0
def p_colores(t):
    """Se prueba colores como quien se prueba ropa: rojo (no), blanco papel (¡horror!), oro (¡OBVIO!)... y al final se queda con el suyo."""
    R = K(t, (.35, 0), (.70, 1, 'l'), (1.35, 1), (1.60, 0, 'l')); P = K(t, (1.62, 0), (1.95, 1, 'l'), (2.55, 1), (2.78, 0, 'l')); G = K(t, (2.80, 0), (3.20, 1, 'l'), (4.75, 1), (5.15, 0, 'l')); no = pulso(t, .85, .98, 1.32, 1.45); ho = pulso(t, 2.0, 2.1, 2.50, 2.65); si = pulso(t, 3.10, 3.35, 4.65, 5.1); th = temb(t, 2.6)*no
    return q_(tono=dict(R=R, P=P, G=G), cab=(-3 - 8*si + 4*no, 16 + 14*th*1.0 - 14*si, 4 + 10*si), cuello=(0, 4, 0), base=(0, .03*si - .04*ho, 0), baseg=(-5*si, -4*si, 0), mira=(20 - 8*si, 2 + 3*si), parp=(.30 + .25*no - .28*ho + .28*si + parpadea(t, .5, 1.72, 2.90, 5.0), .30 + .25*no - .28*ho + parpadea(t, .5, 1.72, 2.90, 5.0) + .1*si), pup=1 - .4*ho,
              cejas=((.022 - .02*no + .05*ho + .02*si, -8 + 22*no - 16*ho), (.008 - .01*no + .06*ho + .05*si, -4 + 22*no - 18*ho)), boca=34*ho + 5*si, beso=.8*pulso(t, 3.65, 3.85, 4.25, 4.45), bigote=(-12*no - 14*ho + 14*si, 0), aplasta=1 - .04*ho + .03*si,
              espejo=mv(t, dict(ESP_Q, g=(-4, -52, -7)), (3.0, 3.4, cu((.92, 1.34, .55), (-4, -52, -14))), (4.8, 5.4, ESP_Q)), abanico=mv(t, abanica(t, 1/1.2), (3.0, 3.35, cu((-1.02, 1.42, .48), (-10, 12, 46))), (4.8, 5.4, ABA_Q)), abre_ab=.85 + .15*si, peine=PEI_Q,
              brazos=dict(D0=mv(t, B_Q['D0'], (.80, 1.00, aire((.58, 1.12, .86), (-.2, .9, .2), 9, rizo=14, onda=.02 + .03*no)), (1.45, 1.80, B_Q['D0']), (3.0, 3.35, aire((.78, .62, .98), (.7, .8, .3), 8, rizo=26)), (4.8, 5.4, B_Q['D0'])), I0=mv(t, B_Q['I0'], (1.92, 2.10, aire((-.42, 1.10, .74), (.7, .6, .1), 9, rizo=18)), (2.6, 2.9, B_Q['I0']), (3.0, 3.35, aire((-.72, .60, 1.00), (-.6, .8, .4), 8, rizo=26)), (4.8, 5.4, B_Q['I0']))),
              camaron=dict(mira=(10, -18), brazos=((40 + 100*si, 20 + 20*si), (20 + 120*si, 10 + 20*si)), corta=.2 + .8*si*max(0, math.sin(TAU*3*t)), salta=.05*abs(math.sin(TAU*2*t))*si, giro=-16*th), fx=junta(brillos(t, 3.25, (0, 1.5, .8), 5, 0, .85, .55, .16, 1.0), corazones(t, 3.9, (0, 1.5, .9), 3, 0, (0, .8, .1), .16, .9, .8, .5)))

T_EST = 5.4; PEL_CAE = lugar('mundo', (.72, .05, 1.36), (0, 26, 0))
def p_estornudo(t):
    """Se perfuma de más. La nariz le pica... se aguanta... ¡ACHÍS! La peluca sale volando y queda pelado: tres pelos y un percebe. Mira a
    los lados: ¿alguien vio? La recoge de un latigazo, se la pone chueca y se abanica como si nada."""
    r = [campana(t, a, .09) for a in (.35, .60, .85)]; pi = pulso(t, 1.0, 1.2, 1.86, 1.94); ah = K(t, (1.05, 0), (1.35, .45), (1.45, .35), (1.80, 1.0), (1.93, -1, 'a'), (2.25, 0, 'd')); atch = pulso(t, 1.90, 1.97, 2.10, 2.35); pel = pulso(t, 1.95, 1.99, 3.72, 3.74); miro = pulso(t, 2.35, 2.5, 3.2, 3.35); lad = K(t, (2.4, 0), (2.58, 1), (2.82, 1), (2.98, -1), (3.18, -1), (3.32, 0)); ya = pulso(t, 3.80, 4.0, 4.85, 5.2)
    fl = arco_(t, 1.95, 2.42, (.06, 1.40, .80), PEL_CAE['p'], .80); PE = PEL_C if t < 1.95 or t >= 3.74 else (lugar('mundo', fl, (rx(rad(K(t, (1.95, 62), (2.42, 360, 'l')))) @ ry(rad(26*lim((t - 1.95)/.4))))) if t < 2.42 else mv(t, dict(PEL_CAE, p=(.72, .05 + .10*abs(math.sin(math.pi*(t - 2.42)/.24))*math.exp(-5*(t - 2.42)), 1.36)), (3.40, 3.72, lugar('cabeza', (0, 1.84, -.04), (0, 0, 14)))))
    chu = 14*sube(t, 3.70, 3.74)*(1 - sube(t, 4.55, 4.95)); toma_p = aire((.40, .34, 1.20), (.6, -.5, .5), 10, rizo=30, en='mundo')
    return q_(peluca=PE if 1.95 <= t < 3.74 else None, pelucag=(0, 0, chu), pelucap=(0, .05*campana(t, 3.80, .06), 0), perfume=mv(t, PER_Q, (.08, .30, cu((-.62, 1.30, .74), (0, 62, 10))), (1.0, 1.5, PER_Q)), pez=1 - .4*sum(r) + .5*atch, espejo=mv(t, ESP_Q, (1.9, 2.05, cu((1.02, 1.02, .36), (0, -50, -30))), (3.8, 4.3, ESP_Q)), abanico=mv(t, abanica(t, 1.2, .4), (2.0, 2.2, cu((-.98, .80, .60), (-30, 30, 60))), (3.4, 3.7, ABA_Q)) if t < 3.8 else abanica(t, 2.2, 1.0*ya), peine=PEI_Q,
              cab=(-3 - 20*max(0, ah) - 34*min(0, ah) + 4*miro, 16*(1 - atch) - 16*miro + 34*lad*miro - 30*ya*(1 - pulso(t, 4.5, 4.7, 5, 5.2)), 4*(1 - atch) + 4*lad), cuello=(-6*max(0, ah) - 16*min(0, ah), 4, 0), base=(0, .05*max(0, ah) + .10*min(0, ah), .10*atch), baseg=(-6*max(0, ah) - 14*min(0, ah), 0, 0), aplasta=1 + .07*max(0, ah) + .10*min(0, ah), mira=(20*(1 - pi) - 20*miro + 40*lad*miro - 26*ya, 2 + 8*pi),
              parp=(.30 + .35*sum(r) + .42*pi + .6*atch - .28*miro + .22*ya + parpadea(t, 3.35), .30 + .35*sum(r) + .42*pi + .6*atch - .28*miro + .22*ya + parpadea(t, 3.35)), pup=1 - .45*miro, cejas=((.022 + .035*pi + .05*miro, -8 - 14*pi - 14*miro), (.008 + .035*pi + .05*miro, -4 - 14*pi - 14*miro)), boca=3 + 26*max(0, ah) + 46*atch + 10*miro, lengua=1.0, bigote=(8*pi*temb(t, 9) - 16*atch, 10*atch), beso=.7*pulso(t, 4.1, 4.25, 4.9, 5.1),
              brazos=dict(D0=mv(t, B_Q['D0'], (2.95, 3.38, toma_p), (3.40, 3.72, aire((.42, 1.95, .42), (-.7, .5, 0), 10, rizo=24)), (3.95, 4.4, B_Q['D0'])), I0=mv(t, B_Q['I0'], (2.25, 2.42, br((-.16, 2.02, .20), (.9, .25, -.2), 9, en='cabeza', rizo=26, eje=(0, 0, -1), sal=(1, .4, 0), fija=.6)), (3.5, 3.72, B_Q['I0'])), D3=B_Q['D3'], I3=B_Q['I3']),
              camaron=dict(mira=(30*seno(t, .7)*pel, 0), brazos=((40 + 110*pel, 20), (20 + 120*pel, 10)), ladea=20*pel*temb(t, 3), corta=.2 + .6*pel), viento=.2 + 3*atch,
              fx=junta(*[lambda e, i=i, a=a: bruma(t, a, boquilla(e), en_cab(e, (-.10, 1.45, .80)), i, .10, .5, .8) for i, a in enumerate((.35, .42, .60, .67, .85, .92))], *[lambda e, i=i: bruma(t, 1.95 + .02*i, en_cab(e, (0, 1.25, .6)), V(.35*(i - 1), .75, 2.0), 6 + i, .12, .6, .6) for i in range(3)], polvo(t, 2.42, V(.72, .02, 1.36), 0, 6, .5, .9, .5), aviso(t, 2.40, (0, 2.55, .1), .8, .8), estrella(t, 3.73, V(0, 2.0, .5), 0, .9, .2), ting(t, 4.55, (.40, 1.72, .60), 1.0), (lambda e: {f'FxSudor{i}': dict(p=en_cab(e, ((-1)**i*.42, 1.80 - .35*u*u + .08*math.sin(math.pi*u), .30)), g=(0, 0, (-1)**i*-40), s=1.8*math.sin(math.pi*u)) for i in range(2) for u in [((t - 2.5)/.55 + .5*i) % 1.0]}) if 2.5 < t < 3.3 else {}))
def arco_(t, a, b, p0, p1, alto): u = lim((t - a)/(b - a)); p0, p1 = np.asarray(p0, float), np.asarray(p1, float); return tuple(p0*(1 - u) + p1*u + V(0, 4*alto*u*(1 - u), 0))

T_DOR = 4.8
def p_duerme(t):
    """Duerme de belleza: dos rodajas de pepino de mar en los ojos, el abanico sube y baja con el ronquido y arriba, en el velero, el
    camarón cabecea."""
    b = resp(t, 4.8); s = seno(t, 4.8)
    return q_(respira=1.6*b, base=(0, -.17 - .015*b, 0), baseg=(3, 0, -3 + 1.0*s), cuello=(6, 0, -5), cab=(9 - 5*b, -6, -9 + 1.5*s), aplasta=.955 + .03*b, parp=(1, 1), pepinos=1.0, cejas=((.012 + .006*b, -10),)*2, boca=3 + 9*b, bigote=(3*math.sin(TAU*t/4.8*4)*b, 0), espejo=cu((.94, .72, .66), (34, -40, -24)), abanico=cu((-.42, .93 + .03*b, .74), (-52 - 6*b, 12, 18)), abre_ab=.75, peine=cu((1.02, .62, -.34), (60, 20, -60)), perfume=cu((-1.02, .62, .10), (0, 30, 22)), pez=1 + .12*b,
              brazos=dict(D0=piso(.72, .92, (.9, -.1, .7), rizo=34), I0=piso(-.62, 1.0, (-.9, -.1, .5), rizo=36), D3=piso(.86, -.82, (1, -.1, -.3), rizo=34), I3=piso(-.88, -.80, (-1, -.1, -.2), rizo=34)), camaron=dict(mira=(0, -34 + 10*b), ladea=9*s, inclina=18 - 8*b, brazos=((4, 6), (4, 6)), corta=0), barcog=(0, 0, 3*s), viento=.05, fx=zetas(t, 4.8, (-.22, 2.75, .30)))


# ------------------------------------------------------------------------------ marchas (en el sitio; avance por segundo en AVANCE)
AVANCE = dict(Caminar_loop=.90, Correr_loop=2.05, Retrocede_loop=-.80)
def paso_br(u, x, z0, v, T, ap=.60, alto=.26, rizo=30, g=7.6, abre=0.0):
    """Un brazo que da el paso: apoyado se queda clavado mientras el cuerpo avanza; en el aire se enrosca y vuelve adelante."""
    u = u % 1.0; L = v*T*ap
    if u < ap: z = z0 + L/2 - L*u/ap; y = .095; c = 0.0
    else: w = (u - ap)/(1 - ap); z = z0 - L/2 + L*suave(w); y = .095 + alto*math.sin(math.pi*w); c = math.sin(math.pi*w)
    return br((x*(1 + abre*c), y, z), (x*.55, -.12 - .4*c*(1 if v > 0 else -1), .9 if z0 > 0 else (.35 if v > 0 else -.6)), g, rizo=rizo + 18*c, eje=(-.8, .55 if x > 0 else -.55, 0), sal=(1, -.05 + .2*c, 0), onda=.006, fija=.72)
T_CAM = 1.2
def p_caminar(t):
    """Pasarela: cruza los brazos de adelante uno frente al otro, la cadera de lado a lado, y no mira por dónde va: se mira."""
    f = t/T_CAM; s, c = math.sin(TAU*f), math.cos(TAU*f); v = AVANCE['Caminar_loop']; b2 = abs(math.sin(TAU*f + .5))
    return q_(base=(.075*s, .02 + .030*b2, 0), baseg=(2, 9*c, -6.5*s), cuello=(-2, 4 - 5*c, 4.5*s), cab=(-6, 14 - 4*c, 3.5*s), mira=(20, 2), parp=(.34, .34), boca=2, cejas=((.024, -9), (.012, -5)), respira=.4,
              brazos=dict(D0=paso_br(f, .20, .78, v, T_CAM), I0=paso_br(f + .5, -.20, .78, v, T_CAM), D3=paso_br(f + .5 + .10, .62, -.72, v, T_CAM), I3=paso_br(f + .10, -.62, -.72, v, T_CAM)),
              espejo=cu((.88, 1.18 + .02*b2, .60), (-4, -52 + 5*c, -7)), abanico=abanica(t, 1/T_CAM, 1.2), peine=dict(PEI_Q, g=(10, 30, 22 + 5*s)), perfume=dict(PER_Q, g=(0, 30, 12 - 6*s)), camaron=dict(mira=(14*s, 6), ladea=-7*s, brazos=((40, 20), (20 + 20*b2, 10)), corta=.2), viento=.9)
T_CRR = .72
def p_correr(t):
    """Corre afirmándose la peluca, a pasitos cortos y rápidos, con el espejo siempre a la altura de la cara."""
    f = t/T_CRR; s, c = math.sin(TAU*f), math.cos(TAU*f); v = AVANCE['Correr_loop']; b2 = math.sin(TAU*2*f)
    return q_(base=(.04*s, .055 + .055*b2, .05), baseg=(15 + 3*b2, 5*c, -4*s), cuello=(-3, -3*c, 3*s), cab=(-13 - 3*b2, 12 - 2*c, 2*s), mira=(16, 6), parp=(.06, .06), pup=.9, boca=12 + 6*b2, cejas=((.030, -14),)*2, respira=.8, aplasta=1 + .035*b2,
              brazos=dict(D0=paso_br(f, .30, .66, v, T_CRR, .42, .34), I0=paso_br(f + .5, -.30, .66, v, T_CRR, .42, .34), D3=paso_br(f + .58, .56, -.50, v, T_CRR, .42, .30), I3=paso_br(f + .08, -.56, -.50, v, T_CRR, .42, .30), I2=br((-.26, 2.36, .10), (.85, .35, .2), 9.4, en='peluca', rizo=20, eje=(0, 0, -1), sal=(1, .5, 0), fija=.7)),
              espejo=cu((.84, 1.24 + .03*b2, .72), (-4, -58, -7)), abanico=cu((-1.10, .92, -.02), (-10, -30 + 10*s, 64)), abre_ab=.55, peine=cu((1.02, 1.30, -.42), (-10, 20, -40 + 8*s)), perfume=cu((-.95, 1.0, -.62), (0, 0, 30 + 10*s), .8), pez=1 + .15*b2,
              camaron=dict(mira=(0, 10), inclina=-10, brazos=((140 + 20*b2, 30), (140 - 20*b2, 30)), corta=.6, salta=.03*max(0, b2)), viento=2.6)
T_RTR = 1.2
def p_retrocede(t):
    """Se va para atrás tapándose media cara con el abanico: el que se retira con estilo no huye."""
    f = t/T_RTR; s, c = math.sin(TAU*f), math.cos(TAU*f); v = AVANCE['Retrocede_loop']; b2 = abs(s)
    return g_(base=(.05*s, -.02 + .025*b2, -.04), baseg=(-7, 6*c, -4*s), cuello=(3, -3*c, 3*s), cab=(2, -4*c, 2*s), mira=(4*c, 2), parp=(.30, .30), ceno=(10, 10), cejas=((.012, 6), (.030, -4)),
              brazos=dict(D0=paso_br(f, .36, .82, v, T_RTR, .60, .20), I0=paso_br(f + .5, -.36, .82, v, T_RTR, .60, .20), D3=paso_br(f + .60, .66, -.70, v, T_RTR, .60, .20), I3=paso_br(f + .10, -.66, -.70, v, T_RTR, .60, .20)),
              abanico=cu((-.34, .92, .90), (-10, 4 + 5*s, 8 + 6*s)), abre_ab=1.0, espejo=dict(ESP_G, g=(-6, -40 + 6*c, -12)), camaron=dict(mira=(10*c, -8), brazos=((60, 30), (60, 30)), corta=.5 + .5*s), viento=-.8)


# ------------------------------------------------------------------------------ pelea
T_VIO = 2.6
def p_te_vio(t):
    """Te descubre por el espejo. Primero no lo cree, el vidrio hace un destello, y se da vuelta despacio: te mira de arriba abajo, abre el
    abanico de golpe y se planta."""
    ve = pulso(t, .15, .28, .95, 1.25); vu = sube(t, 1.00, 1.42); des = pulso(t, 1.35, 1.50, 1.95, 2.15); pl = K(t, (1.98, 0), (2.14, 1, 'r'), (2.6, 1)); ba = pulso(t, 1.45, 1.60, 1.72, 1.90)
    ESP = cu((.70, 1.14, .84), (-4, -70, -7))
    b = {n: mv(t, B_Q[n], (1.90, 2.16, B_G[n])) for n in ('D0', 'I0', 'D3', 'I3')}
    return q_(brazos=b, espejo=mv(t, ESP_Q, (.12, .34, ESP), (1.10, 1.5, ESP_G)), abanico=mv(t, abanica(t, 1.0, 1 - sube(t, 0, .2)), (1.70, 1.94, cu((-.62, 1.22, .74), (-6, 20, -30))), (1.98, 2.14, ABA_G)), abre_ab=K(t, (0, .85), (.2, .85), (.30, 0, 'a'), (1.98, 0), (2.10, 1.0, 'r'), (2.6, 1.0)), peine=mv(t, PEI_Q, (1.9, 2.2, PEI_G)), perfume=mv(t, PER_Q, (1.9, 2.2, PER_G)), destello=.9*campana(t, .52, .16),
              cab=(-3 + 4*ve - 10*des - 4*pl*(1 - des) + 5*ba, 16 + 8*ve - (24 + 16)*vu + 16*pl*vu*1.0, 4 - 4*vu + 6*des), cuello=(2*vu, 4*(1 - vu), 0), base=(.03*ve, .03*des - .06*pl, .04*pl), baseg=(4*ve - 5*des + 5*pl, 0, 0), aplasta=1 - .05*campana(t, .22, .10) + .05*campana(t, .34, .10) - .05*campana(t, 2.12, .10),
              mira=(20*(1 - vu) + 8*ve, 2 - 2*ve + 6*des - 14*ba), pup=1 - .45*ve, parp=(.30 - .28*ve + .22*des*(1 - pl) - .14*pl + parpadea(t, 1.12), .30 - .28*ve + .30*des*(1 - pl) - .14*pl + parpadea(t, 1.12)), ceno=(16*pl, 16*pl), cejas=((.022 + .05*ve + .03*des - .018*pl, -8 - 12*ve + 20*pl), (.008 + .05*ve + .004*pl, -4 - 12*ve + 12*pl)), boca=16*ve + 4*des, bigote=(-8*ve + 8*des - 6*pl, 0),
              camaron=dict(mira=(20*ve - 10*vu, -6), brazos=((40 + 90*ve + 20*pl, 20), (20 + 90*ve + 40*pl, 20)), corta=.2 + .3*pl, salta=.06*campana(t, .26, .12)), fx=junta(aviso(t, .20, (0, 3.30, .10), .85), (lambda e: brillos(t, .42, vidrio(e), 2, 0, .16, .45, .06, .9)), brillos(t, 2.08, (-.95, 1.55, .85), 1, 3, 0, .4, .1, .8), polvo(t, 2.12, V(0, .02, .3), 0, 6, .85, .8, .5)))
T_GUA = 2.4
def p_guardia(t):
    """En guardia, pero sin perder la pose: se mece, abre y cierra el abanico, y cada tanto los ojos se le van al espejo."""
    b = resp(t, 1.2); s = seno(t, 2.4); e = pulso(t, 1.45, 1.55, 1.95, 2.08)
    return g_(respira=.4 + .5*b, base=(.045*s, -.06 - .02*b, .04), baseg=(5 + 1.5*b, 3*s, -2.5*s), cuello=(2, -2*s, 1.5*s), cab=(-4 - 1.5*b, 2*s + 8*e, 2*s), mira=(28*e, 0), parp=(.16 + .10*e + parpadea(t, 1.42, 2.12), .16 + .10*e + parpadea(t, 1.42, 2.12)), ceno=(16 - 14*e, 16 - 14*e), cejas=((.004 + .02*e, 12 - 18*e), (.012 + .02*e, 8 - 12*e)), bigote=(-6 + 6*e, 0),
              abanico=abanica(t, 1/1.2, .7, ABA_G), espejo=dict(ESP_G, g=(-6, -40 + 4*s, -12 + 2*b)), peine=dict(PEI_G, p=(1.02, 1.52 + .03*s, .10), g=(24, 10, -34 + 6*s)), perfume=dict(PER_G, g=(0, 34, 16 - 5*s)), pez=1 + .06*b, camaron=dict(mira=(0, -6), brazos=((60 + 10*s, 30), (60 - 10*s, 30)), corta=.3 + .6*max(0, math.sin(TAU*t/.6)), salta=.02*b), viento=.4)

T_GOL = .80
def p_golpe(t):
    """¡En la cara no! Se le hunde la gelatina, la peluca salta y lo primero que hace es mirarse."""
    h = K(t, (0, 0), (.05, 1, 'd'), (.18, .75), (.42, 0)); m = pulso(t, .30, .42, .62, .78); w = math.exp(-7*t)*math.sin(TAU*4.2*t)
    return g_(base=(0, -.06 - .03*h, .04 - .20*h), baseg=(5 - 15*h, 0, 6*w), cuello=(2 - 8*h, 0, 0), cab=(-4 - 15*h + 5*m, 10*h + 20*m, 8*w), aplasta=1 - .13*h + .07*campana(t, .24, .10), pelucap=(0, .07*campana(t, .14, .12), 0), pelucag=(-10*h, 0, 9*w), parp=(.16 + .75*h, .16 + .75*h - .1*m), ceno=(16*(1 - h), 16*(1 - h)), mira=(26*m, 0), pup=1 - .3*m, cejas=((.004 + .03*h + .04*m, 12 - 26*h - 22*m),)*2, boca=30*h + 6*m, bigote=(14*w - 6, 8*h),
              espejo=mv(t, ESP_G, (.26, .44, cu((.76, 1.14, .84), (-4, -66, -7))), (.60, .80, ESP_G)), camaron=dict(mira=(0, 10*h), brazos=((60 + 80*h, 30), (60 + 80*h, 30)), corta=.5, salta=.10*campana(t, .16, .13)), viento=.4 + 1.5*h, fx=junta(estrella(t, .0, V(0, 1.45, .95), 0, 1.1, .22), polvo(t, .02, V(0, .02, -.3), 0, 3, .4, .6, .4)))
T_FUE = 2.1
def p_golpe_fuerte(t):
    """Le dan tan fuerte que se dobla para atrás y la peluca se le baja hasta la nariz. A ciegas, tantea; la sube con dos brazos y sopla."""
    h = K(t, (0, 0), (.08, 1, 'd'), (.30, .85), (.62, 0)); ci = pulso(t, .16, .30, 1.36, 1.52); ta = pulso(t, .62, .80, 1.05, 1.20); su = pulso(t, 1.06, 1.26, 1.60, 1.85); so = pulso(t, 1.56, 1.66, 1.86, 2.0); w = math.exp(-3.4*t)*math.sin(TAU*3.0*t); s2 = math.sin(TAU*2.4*t)*ta
    bD = br((.42, 1.86, .30), (-.5, .75, .1), 9.4, en='cabeza', rizo=22, sal=(1, .4, 0), fija=.55); bI = br((-.42, 1.86, .30), (.5, .75, .1), 9.4, en='cabeza', rizo=22, sal=(1, .4, 0), fija=.55)
    return g_(base=(.04*s2, -.06 - .08*h, .04 - .42*h + .10*campana(t, .72, .2)), baseg=(5 - 26*h, 0, 8*w), cuello=(2 - 12*h, 0, 0), cab=(-4 - 18*h + 8*ci, 26*s2, 10*w), aplasta=1 - .15*h, pelucag=(-14*h + 27*ci*(1 - .0*su), 0, 9*w + 6*s2), pelucap=(0, .10*campana(t, .16, .14) - .16*ci, .07*ci), parp=(.16 + .8*h, .16 + .8*h), ceno=(16*(1 - ci), 16*(1 - ci)), cejas=((.004, 12 - 20*h),)*2, boca=36*h + 14*ta + 5*so, beso=.9*so, bigote=(16*w - 6, 10*h),
              brazos=dict(D0=mv(t, B_G['D0'], (.55, .75, aire((.50 + .2*s2, .95, 1.05), (.1, .5, .8), 9, rizo=16)), (1.02, 1.24, bD), (1.60, 1.92, B_G['D0'])), I0=mv(t, B_G['I0'], (.60, .80, aire((-.45 + .2*s2, .92, 1.05), (-.1, .5, .8), 9, rizo=16)), (1.04, 1.26, bI), (1.62, 1.94, B_G['I0']))),
              espejo=mv(t, ESP_G, (0, .14, cu((1.12, 1.30, .20), (-20, -40, -40))), (.7, 1.1, ESP_G)), abanico=mv(t, ABA_G, (0, .14, cu((-1.16, 1.26, .20), (-20, 30, 50))), (.7, 1.1, ABA_G)), camaron=dict(mira=(0, 10), brazos=((60 + 90*h, 40), (60 + 90*h, 40)), corta=.9*h + .3, salta=.16*campana(t, .20, .18), ladea=14*w), viento=.4 + 2.4*h,
              fx=junta(estrella(t, .0, V(0, 1.45, .95), 0, 1.7, .28), estrella(t, .10, V(.30, 1.75, .75), 1, .9, .22), polvo(t, .10, V(0, .02, -.45), 0, 7, .7, .9, .6), onda(t, .02, V(0, .8, .7), .8, .3) if False else {}, *[lambda e, i=i: {f'FxHumo{i}': dict(p=en_cab(e, (0, 1.24, .62)) + V(.10*(i - 1), .10*u, .55*u), g=(0, 60*u, 0), s=max(.002, 1.5*math.sin(math.pi*u)*(.8 + .2*i)))} if 0 <= (u := (t - 1.55 - .05*i)/.38) <= 1 else {} for i in range(3)]))
T_ATU = 2.0
def p_aturdido(t):
    """Mareado: espirales en los ojos, la peluca de lado, estrellas dando vueltas y el camarón, arriba, con mal de mar."""
    f = t/T_ATU; s, c = math.sin(TAU*f), math.cos(TAU*f)
    return g_(base=(.10*s, -.12, .06*c), baseg=(7*c, 0, -8*s), cuello=(6*c, 0, -6*s), cab=(8 + 5*c, 8*c, -9*s), aplasta=.97 + .02*s, parp=(.04, .04), ceno=(0, 0), mareo=1.0, pup=.002, cejas=((.03, -16),)*2, boca=14 + 4*c, lengua=1.2, bigote=(-14 + 4*s, 0), pelucag=(6, 0, 17), pelucap=(.05, -.02, 0),
              brazos=dict(D0=piso(.70, .95, (.8, -.1, .8), rizo=34 + 8*s), I0=piso(-.62, .98, (-.9, -.1, .6), rizo=34 - 8*s)), espejo=cu((1.00, .84, .60), (24, -40, -40 + 6*s)), abanico=cu((-.98, .78, .62), (-30, 30, 74 + 6*s)), abre_ab=.35, peine=cu((1.12, 1.02, -.12), (60, 10, -70 + 6*s)), perfume=cu((-1.12, 1.0, .0), (0, 34, 50 - 6*s)), camaron=dict(mira=(10*s, -30), ladea=16*s, inclina=16, brazos=((30, 10), (30, 10)), corta=0), viento=.2,
              fx=lambda e: {f'FxEstrella{i}': dict(p=en_cab(e, (0, 2.12, 0)) + V(.72*math.cos(TAU*(f + i/4)), .05*math.sin(TAU*(2*f + i/4)), .72*math.sin(TAU*(f + i/4))), g=(0, 360*f, 0), s=.62) for i in range(4)})
T_CEL = 5.6
def p_celebra(t):
    """Aplausos (que no hay). Se vuelve de oro de la peluca a las puntas, abre los ocho brazos como un pavo real, saluda a la platea y tira
    besos mientras le llueven rosas."""
    G = K(t, (.20, 0), (.60, 1, 'l'), (4.6, 1), (5.1, 0, 'l')); ab = pulso(t, .15, .50, 1.55, 1.85); re = pulso(t, 1.75, 2.10, 2.60, 2.95); b1, b2 = pulso(t, 3.05, 3.20, 3.32, 3.50), pulso(t, 3.62, 3.77, 3.89, 4.07); so1, so2 = pulso(t, 3.30, 3.45, 3.6, 3.75), pulso(t, 3.87, 4.02, 4.3, 4.6); po = pulso(t, 4.1, 4.35, 4.9, 5.3); s = math.sin(TAU*1.2*t)
    def pav(x, y, z, d, g=11): return aire((x, y, z), d, g, rizo=34, sal=(1, .35, 0), onda=.03)
    PB = dict(D0=pav(.95, .55, .85, (.8, .5, .3), 9), I0=pav(-.95, .55, .85, (-.8, .5, .3), 9), D3=pav(.80, 2.05, -.62, (.3, 1, 0)), I3=pav(-.80, 2.05, -.62, (-.3, 1, 0)))
    m1 = br((.10, 1.24, .66), (-.7, .5, .2), 11, en='cabeza', rizo=8, sal=(1, .4, 0), fija=.6); m2 = br((-.10, 1.24, .66), (.7, .5, .2), 11, en='cabeza', rizo=8, sal=(1, .4, 0), fija=.6)
    rs = [(-1.0, .75), (.95, .95), (-.35, 1.35), (.42, 1.30), (-1.25, .1), (1.28, .2)]
    return q_(tono=dict(G=G), base=(0, .06*ab - .10*re + .03*po, 0), baseg=(-7*ab + 26*re - 5*po, 6*so1 - 6*so2, 2*s*ab), cuello=(-2*ab + 10*re, 0, 0), cab=(-10*ab + 14*re - 6*po, 16*(1 - sube(t, .1, .4)) + 16*sube(t, 5.0, 5.4) + 14*so1 - 16*so2 - 10*po, 4 + 6*po), mira=(20*(1 - sube(t, .1, .4)) + 20*sube(t, 5.0, 5.4), 4*ab), aplasta=1 + .03*ab - .03*re, parp=(.30 + .5*re + .6*campana(t, 3.42, .1) + .35*po, .30 + .5*re + .0*po), feliz=(.95*ab, .95*ab), cejas=((.030, -12), (.030 + .03*po, -12)), boca=22*ab, beso=1.0*max(b1, b2, .9*po), bigote=(12*ab + 8*po, 0),
              brazos=dict(D0=mv(t, B_Q['D0'], (.12, .50, PB['D0']), (1.60, 2.05, aire((.12, .86, .78), (-.8, -.1, .3), 10, rizo=18)), (2.95, 3.12, m1), (3.32, 3.52, aire((.70, 1.40, 1.15), (.4, .5, .8), 10, rizo=12)), (4.05, 4.4, PB['D0']), (5.0, 5.4, B_Q['D0'])), I0=mv(t, B_Q['I0'], (.12, .50, PB['I0']), (1.60, 2.05, aire((-.95, .75, .10), (-.8, .5, -.4), 9, rizo=26)), (3.52, 3.70, m2), (3.89, 4.09, aire((-.70, 1.40, 1.15), (-.4, .5, .8), 10, rizo=12)), (4.2, 4.5, PB['I0']), (5.0, 5.4, B_Q['I0'])),
                          D3=mv(t, B_Q['D3'], (.12, .50, PB['D3']), (1.60, 2.0, B_Q['D3']), (4.1, 4.45, PB['D3']), (5.0, 5.4, B_Q['D3'])), I3=mv(t, B_Q['I3'], (.12, .50, PB['I3']), (1.60, 2.0, B_Q['I3']), (4.1, 4.45, PB['I3']), (5.0, 5.4, B_Q['I3']))),
              espejo=mv(t, ESP_Q, (.12, .50, cu((1.18, 1.52, .30), (-4, -30, -34))), (1.6, 2.0, ESP_Q), (4.1, 4.4, cu((.98, 1.34, .52), (-4, -46, -16))), (5.0, 5.4, ESP_Q)), abanico=mv(t, ABA_Q, (.12, .50, cu((-1.16, 1.52, .34), (-10, 14, 52))), (1.6, 2.0, ABA_Q)), abre_ab=.85 + .15*ab, peine=mv(t, PEI_Q, (.12, .5, cu((1.06, 1.86, -.20), (0, 10, -30))), (1.6, 2.0, PEI_Q)), perfume=mv(t, PER_Q, (.12, .5, cu((-1.10, 1.86, -.16), (0, 30, 34))), (1.6, 2.0, PER_Q)),
              camaron=dict(mira=(0, 10), brazos=((60 + 90*ab + 20*max(0, s), 30), (60 + 90*ab - 20*min(0, s), 30)), corta=.5 + .5*s, salta=.06*abs(math.sin(TAU*2*t))*ab, inclina=40*re), viento=.3,
              fx=junta(brillos(t, .45, (0, 1.6, .7), 5, 0, .95, .6, .12, 1.2), *[{f'FxRosa{i}': rosa_cae(t, .55 + .20*i, V(x, 0, z), 5.0, i)} if t > .55 + .20*i and t < 5.0 else {} for i, (x, z) in enumerate(rs)], corazones(t, 3.42, (.45, 1.42, 1.05), 3, 0, (.5, .5, .9), .08, .9, 1.1, .2), corazones(t, 3.99, (-.45, 1.42, 1.05), 3, 3, (-.5, .5, .9), .08, .9, 1.1, .2), ting(t, 4.50, (.40, 1.72, .60), 1.6), {f'FxPetalo{i}': dict(p=V(1.5*math.sin(i*2.4), 3.6 - 3.5*u, .2 + 1.0*math.cos(i*2.4)) + V(.18*math.sin(u*9 + i), 0, .1*math.cos(u*7 + i)), g=(200*u + 40*i, 90*u + 60*i, 150*u), s=1.0*lim(u*8)*lim((1 - u)*8)) for i in range(10) for u in [((t - .3)/2.6 + i*.1) % 1.0] if .3 + .26*i < t < 4.9}))
def rosa_cae(t, t0, c, fin, i, alto=3.6, dura=.42):
    """Rosa que cae de punta y queda clavada, cimbrándose."""
    u = lim((t - t0)/dura); w = max(0, t - t0 - dura); y = .42 + alto*(1 - u*u*.6 - .4*u) if u < 1 else .36; inc = 16*math.sin(i*2.1); vib = 16*math.exp(-6*w)*math.sin(TAU*7*w)*(u >= 1); return dict(p=c + V(0, y, 0), g=(inc*.6 + vib, 50*i, inc + vib*.5), s=max(.002, 1.15*lim((t - t0)*20)*lim((fin - t)*6)))


# ------------------------------------------------------------------------------ la muerte (ópera en tres actos)
T_MUE = 9.0; PEL_F = lugar('mundo', (-1.36, .06, 1.06), (0, -30, 0)); ESP_F = lugar('mundo', (1.10, .10, 1.02), (-82, 24, 0)); ABA_F = lugar('mundo', (-.70, .07, 1.28), (-88, 30, 20)); PEI_F = lugar('mundo', (1.25, .05, -.20), (88, 40, 0)); PER_F = lugar('mundo', (-1.20, .11, -.25), (0, 30, 0))
def tirada(t, t0, dur, A, B, alto=.35, vueltas=(0, 0, 0)):
    """Una cosa que se suelta de A (medidas del cuerpo) y cae en B (mundo), rebota apenas y se queda."""
    if t < t0: return A
    u = lim((t - t0)/dur); w = max(0, t - t0 - dur); a, b = np.asarray(A['p'], float), np.asarray(B['p'], float); p = a*(1 - u) + b*u + V(0, 4*alto*u*(1 - u) + .10*abs(math.sin(math.pi*w/.22))*math.exp(-6*w), 0); v = 1 - u; R = mezcla_giro(mat(A['g']), mat(B['g']), suave(u)) @ giro(*(x*360*u if u < 1 else 0 for x in vueltas)); return lugar('mundo', tuple(p), R)
def p_muerte(t):
    """Primer acto: se lleva un brazo a la frente y se desploma. Segundo: se levanta, tiene algo más que decir. Tercero: se mira por última
    vez, se tira un beso, se destiñe, la peluca se le va... y el espejo, que nunca le falló, se triza. El camarón le tapa la pelada con el
    abanico y se saca el sombrero que no tiene."""
    d1 = K(t, (.35, 0), (.85, 1), (1.02, 1), (1.45, 0, 's')); d1b = K(t, (.75, 0), (1.10, 1, 'a'), (1.22, .92), (1.34, 1), (1.90, 1), (2.35, 0)); d2 = pulso(t, 2.25, 2.55, 3.10, 3.35); d2b = K(t, (3.15, 0), (3.55, 1, 'a'), (3.67, .94), (3.78, 1), (4.20, 1), (4.62, 0)); fin = K(t, (6.15, 0), (6.75, 1, 'a'), (6.90, .95), (7.02, 1)); besos = pulso(t, 5.25, 5.40, 5.60, 5.85); espe = pulso(t, 4.50, 4.85, 5.85, 6.10)
    P = K(t, (4.70, 0), (6.6, 1, 'l')); ab = max(d1b, d2b, fin); ho = K(t, (0, 0), (.10, 1, 'd'), (.35, 0)); mue = sube(t, 6.45, 6.7); pel = t >= 6.62; tt = max(0, t - 6.62)
    fr = br((.02, 1.80, .62), (-1, .15, .05), 9, en='cabeza', rizo=28, eje=(0, 0, -1), sal=(1, .4, 0), fija=.55); dedo = aire((.42, 1.62, .86), (0, 1, .1), 10, rizo=-6, sal=(1, .4, 0)); floj = lambda x, z, d: piso(x, z, d, rizo=16, fija=.15)
    b0 = dict(D0=mv(t, B_Q['D0'], (.28, .62, fr), (1.05, 1.35, floj(.86, .98, (.7, -.1, .8))), (2.10, 2.45, dedo), (3.25, 3.55, floj(.80, 1.02, (.7, -.1, .8))), (4.45, 4.85, B_Q['D0']), (6.35, 6.75, floj(.88, 1.05, (.6, -.1, .9)))),
              I0=mv(t, B_Q['I0'], (.80, 1.20, floj(-.62, 1.12, (-.7, -.1, .8))), (2.0, 2.4, B_Q['I0']), (3.15, 3.55, floj(-.62, 1.12, (-.7, -.1, .8))), (4.3, 4.7, B_Q['I0']), (4.95, 5.25, br((-.08, 1.24, .66), (.7, .5, .2), 11, en='cabeza', rizo=8, sal=(1, .4, 0), fija=.6)), (5.52, 5.80, aire((.30, 1.34, 1.00), (.8, .3, .3), 10, rizo=12)), (6.35, 6.75, floj(-.42, 1.22, (-.3, -.1, 1)))),
              D3=mv(t, B_Q['D3'], (6.35, 6.75, floj(.98, -.86, (1, -.1, -.3)))), I3=mv(t, B_Q['I3'], (6.35, 6.75, floj(-1.0, -.82, (-1, -.1, -.2)))),
              D1=mv(t, T_ESP, (6.55, 6.70, floj(1.10, .52, (1, -.1, .35)))), I1=mv(t, T_ABA, (6.45, 6.60, floj(-1.20, .30, (-1, -.1, .1)))), D2=mv(t, T_PEI, (6.45, 6.60, floj(1.20, -.30, (1, -.1, -.1)))), I2=mv(t, T_PER, (6.45, 6.60, floj(-1.22, -.22, (-1, -.1, -.05)))))
    E2 = cu((.62, 1.14, .88), (-4, -78, -9)); caen = max(d1b, d2b)
    ESP = mv(t, ESP_Q, (.75, 1.1, cu((1.02, .80, .62), (16, -40, -30))), (1.95, 2.35, ESP_Q), (3.15, 3.5, cu((1.02, .80, .62), (16, -40, -30))), (4.2, 4.85, E2)) if t < 6.55 else tirada(t, 6.55, .40, E2, ESP_F, .12)
    ABA = mv(t, ABA_Q, (.75, 1.1, cu((-.92, .74, .66), (-30, 30, 60))), (1.95, 2.35, ABA_Q), (3.15, 3.5, cu((-.92, .74, .66), (-30, 30, 60))), (4.2, 4.7, ABA_Q)) if t < 6.45 else tirada(t, 6.45, .42, ABA_Q, ABA_F, .10)
    tapa = K(t, (7.55, 0), (8.15, 1, 's'), (9, 1)); ABA = ABA if tapa <= 0 else [(1 - tapa, ABA_F), (tapa, lugar('cabeza', (0, 1.90, .30), (-30, 0, 0), .9))]
    PE = lugar('mundo', arco_(t, 6.62, 7.05, (0, 1.40, .10), PEL_F['p'], .25), (rx(rad(-14*math.exp(-5*max(0, t - 7.05))*math.cos(TAU*2.4*(t - 7.05))*(t > 7.05))) @ ry(rad(-30*lim((t - 6.62)/.43)))) ) if pel else None
    cam = sube(t, 7.10, 7.45); CL = lugar('mundo', KV(t, (7.10, (-1.36, .96, 1.06)), (7.45, (-.55, .02, 1.42)), (7.75, (.02, .02, 1.18)), (9, (.02, .02, 1.18))) if t > 7.1 else (-1.36, .96, 1.06), (0, K(t, (7.4, 60), (7.8, 180), (8.35, 180), (8.6, 178)), 0)); sal = K(t, (8.30, 0), (8.55, 1), (9, 1))
    vis = mue
    return q_(brazos=b0, espejo=ESP, abanico=ABA, abre_ab=.85 + .15*tapa, peine=PEI_Q if t < 6.45 else tirada(t, 6.45, .40, PEI_Q, PEI_F, .1), perfume=PER_Q if t < 6.45 else tirada(t, 6.45, .42, PER_Q, PER_F, .1), grietas=K(t, (6.98, 0), (7.02, 1.0, 'a')), pez=1 - .25*mue, tono=dict(P=P), peluca=PE, pelucag=(0, 0, 9*caen), pepinos=0,
              base=(0, .03*d1*(1 - d1b) - .27*ab, .10*d1b + .08*d2b - .22*ho), baseg=(-10*d1*(1 - d1b) + 10*d1b + 12*d2b + 9*fin - 10*ho - 5*d2, 10*d2*0, 5*d1b - 6*d2b), cuello=(-6*d1*(1 - d1b) + 10*ab, 0, 6*d1b - 7*d2b), cab=(-3 - 12*d1*(1 - d1b) + 24*d1b + 20*d2b - 5*d2 + 14*fin, 16*(1 - max(d1, d1b, d2, d2b)) + 6*espe, 4 + 12*d1b - 14*d2b + 5*espe - 4*fin), aplasta=1 - .10*ab - .08*campana(t, 1.12, .1) - .08*campana(t, 3.57, .1) - .10*campana(t, 6.78, .12),
              mira=(20*(1 - max(d1, d1b, d2, d2b)) + 6*espe, 2 + 8*d2), parp=(lim(.30 + .6*ho + .5*d1 + .7*d1b - .15*d2 + .7*d2b + .22*espe - .1*besos + .75*fin), lim(.30 + .6*ho + .5*d1 + .7*d1b - .15*d2 + .7*d2b + .22*espe + .75*fin)), equis=K(t, (6.80, 0), (6.92, 1.0, 'r')), cejas=((.022 + .03*max(d1, d2, espe) - .01*fin, -8 - 14*max(d1, d2, espe) - 8*fin),)*2,
              boca=26*ho + 30*d1*(1 - d1b) + 10*d1b + 20*d2*(1 + .5*math.sin(TAU*4*t)) + 10*d2b + 9*fin, lengua=1.0 + .3*fin, beso=1.0*besos, bigote=(-10*ab + 6*d2 - 6*fin, 0), respira=.3*(1 - fin),
              camaron=dict(mira=(10*(1 - mue), -14 - 10*mue), brazos=((40 + 100*max(caen, .5*pulso(t, 6.4, 6.6, 7, 7.2)), 20), (20 + 100*caen + 0*sal, 10)) if t < 7.6 else ((20 + 125*sal, 24*(1 - sal)), (20 + 90*pulso(t, 7.6, 7.75, 8.1, 8.3), 10)), corta=.2 + .6*caen, salta=.08*abs(math.sin(TAU*2.5*(t - 7.1)))*pulso(t, 7.15, 7.2, 7.7, 7.75), lugar=CL if t > 7.10 else None, w=1.0 if t > 7.10 else 0.0, inclina=14*sal, tam=1.0), viento=.2,
              fx=junta(estrella(t, .0, V(0, 1.45, .95), 0, 1.5, .26), polvo(t, 1.10, V(0, .02, .2), 0, 7, 1.0, 1.0, .6), polvo(t, 3.55, V(0, .02, .2), 0, 7, 1.0, 1.0, .6), polvo(t, 6.75, V(0, .02, .2), 0, 10, 1.2, 1.2, .7), corazones(t, 5.55, (.45, 1.42, .95), 1, 0, (.35, .10, .0), .1, .9, 1.4, 0), brillos(t, 7.00, V(1.10, .20, .55), 3, 0, .22, .4, .05, .8), polvo(t, 7.05, V(-1.36, .02, 1.06), 7, 3, .4, .8, .5) if t > 7.5 or t < 6.7 else {}, {f'FxPetalo{i}': dict(p=V(1.2*math.sin(i*2.4), 2.9 - 2.86*min(1, u), .4 + .9*math.cos(i*2.4)) + V(.18*math.sin(min(1, u)*9 + i), 0, .1*math.cos(min(1, u)*7 + i)), g=(80*min(1, u) + 5*i, 90*min(1, u) + 60*i, 90*min(1, u)), s=lim(u*8)) for i in range(10) for u in [(t - 7.0 - .10*i)/1.0] if u > 0}))
T_DRR = 2.0
def p_derrotado(t):
    """Ya no se mueve. El camarón sigue firme, con la tijera en la frente."""
    p = p_muerte(T_MUE); p['camaron'] = dict(p['camaron'], inclina=14 + 2*seno(t, 2)); p['viento'] = .15; return p


# ------------------------------------------------------------------------------ unir, mezclar y hornear
LUGARES = ('espejo', 'abanico', 'peine', 'perfume', 'peluca')
def _funde(a, b, w, k=None):
    """Mezcla dos posturas: números y listas se interpolan; lugares y brazos se mezclan con peso, cada uno en su espacio."""
    if k in LUGARES:
        if a is None and b is None: return None
        x, y = (PEL_C if q is None and k == 'peluca' else q for q in (a, b))
        if x is None or y is None: return y if w > .5 else x
        return [(q[0]*(1 - w), q[1]) for q in _lista(x)] + [(q[0]*w, q[1]) for q in _lista(y)]
    if k == 'brazos': return {n: [(q[0]*(1 - w), q[1]) for q in _lista(a[n])] + [(q[0]*w, q[1]) for q in _lista(b[n])] for n in b}
    if k == 'tono': return {n: a.get(n, 0.0)*(1 - w) + b.get(n, 0.0)*w for n in set(a) | set(b)}
    if k == 'camaron':
        x, y = dict(CAM0), dict(CAM0); x.update(a); y.update(b); r = {n: (_funde(x[n], y[n], w) if n not in ('lugar', 'corta') else None) for n in CAM0}; r['lugar'] = y['lugar'] if y['lugar'] is not None else x['lugar']; r['w'] = (0 if x['lugar'] is None else x['w'])*(1 - w) + (0 if y['lugar'] is None else y['w'])*w; f = lambda c: np.ones(2)*c; r['corta'] = tuple(f(x['corta'])*(1 - w) + f(y['corta'])*w); return r
    if k in ('fx', 'final'): return b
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

CLIPS = [('Idle_loop', T_IDLE, p_idle), ('Retoque', T_RET_, desde(p_retoque, p_idle, .15, .30, T_RET_)), ('Colores', T_COLR, desde(p_colores, p_idle, .15, .30, T_COLR)), ('Estornudo', T_EST, desde(p_estornudo, p_idle, .10, .30, T_EST)), ('Duerme_loop', T_DOR, p_duerme),
         ('Caminar_loop', T_CAM, p_caminar), ('Correr_loop', T_CRR, p_correr), ('Retrocede_loop', T_RTR, p_retrocede), ('Te_vio', T_VIO, desde(p_te_vio, p_idle, .08, .25, T_VIO, p_guardia)), ('Guardia_loop', T_GUA, p_guardia),
         ('Golpe', T_GOL, desde(p_golpe, p_guardia, 0, .20, T_GOL)), ('Golpe_fuerte', T_FUE, desde(p_golpe_fuerte, p_guardia, 0, .25, T_FUE)), ('Aturdido_loop', T_ATU, p_aturdido), ('Celebra', T_CEL, desde(p_celebra, p_idle, .10, .30, T_CEL)), ('Muerte', T_MUE, desde(p_muerte, p_idle, .05)), ('Derrotado_loop', T_DRR, p_derrotado)]

def _uno(k):
    """Hornea un clip en un proceso aparte y devuelve sus cuadros."""
    m, lista = _uno.datos; n, T, f = lista[k]; r = Resortes(Pulpo(m)); g = []
    class Copia:
        def clip(s, nombre, dur, pose, fps=30): g.append((nombre, dur, [pose(min(dur, i/fps)) for i in range(int(round(dur*fps)) + 1)], fps))
    hornear(Copia(), r, n, T, f); return g[0]
def animar(m, solo=None, lista=None, procesos=4):
    """Hornea los clips, varios a la vez (los más largos primero)."""
    import multiprocessing as mp
    L = [c for c in (lista or CLIPS) if solo is None or c[0] in solo]; _uno.datos = (m, L); orden = sorted(range(len(L)), key=lambda k: -L[k][1]*(2.5 if L[k][0].endswith('_loop') else 1.2))
    if procesos > 1 and len(L) > 1:
        with mp.get_context('fork').Pool(min(procesos, len(L))) as p: hechos = dict(zip(orden, p.map(_uno, orden, chunksize=1)))
    else: hechos = {k: _uno(k) for k in orden}
    for k in range(len(L)): n, T, Q, fps = hechos[k]; m.clip(n, T, lambda t, Q=Q, fps=fps: Q[min(len(Q) - 1, int(round(t*fps)))], fps)
