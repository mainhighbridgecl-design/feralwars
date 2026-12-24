"""Los ataques del Cocodrilo tirano: los cuatro de siempre, mejorados, y nueve nuevos (cuatro físicos y cinco mágicos).

Cada uno es una imagen distinta y todas salen de lo mismo: un rey que se nombró solo, con un remo, una corona robada, dos sapos y un pantano.

  Físicos   Tunda        tres remazos seguidos: derecha, revés y una vuelta entera con remo y panza
            Sapazo       golf: el sapo gordo es la pelota
            Giro_muerte  lo que hace un cocodrilo de verdad: muerde y gira; la corona queda en el aire y la ataja el heraldo
            Panzazo      usa al sapo de trampolín y cae de panza desde arriba
  Mágicos   Corona_pesada  tira la corona al cielo, crece y le cae encima: así pesa
            Luciernagas    abre la jaula: las presas forman una corona de luz y salen una por una
            Burbuja        la burbuja de la nariz (la de cuando duerme) encierra al rival, lo levanta y la pincha
            Marea          clava el remo y rema el suelo: se levanta una ola de barro con corona
            Lluvia_sapos   pide sapos y llueven sapos; el último le cae a él

Reglas: todo lo que cae avisa antes en el suelo; el segundo de cada golpe está en GOLPES (video, sonido y juego lo leen de ahí).
"""
import math
import numpy as np
from prismas import *
import tirano_clips as TC
from tirano_clips import *
from actor import polvo, estrella, _lista

GOLPES = dict(Remazo=[.755], Mordida=[.30, .567, .933], Coletazo=[.76, .88], Fauces=[2.14, 2.46, 2.72], Tunda=[.44, .90, 1.70], Sapazo=[1.895, 2.14], Giro_muerte=[.60, 2.12], Panzazo=[2.08], Corona_pesada=[2.05, 2.50, 2.86],
              Luciernagas=[2.17 + .105*i for i in range(10)], Burbuja=[2.22, 3.38, 3.72], Marea=[2.20], Lluvia_sapos=[1.50 + .24*i for i in range(6)] + [3.10])
rad = math.radians
def hoja(psi, e=0.0, roll=90.0):
    """Giro del remo con la pala apuntando a psi grados del frente (+ hacia su derecha, x) y e grados hacia arriba; roll 90 = pega de plano."""
    return ry(rad(psi)) @ rx(rad(90 - e)) @ ry(rad(roll))
def mirando(d): return lleva(Z, uni(np.asarray(d, float)))
def arco(a, b, u, alto): a, b = np.asarray(a, float), np.asarray(b, float); return a*(1 - u) + b*u + V(0, 4*alto*u*(1 - u), 0)
def rueda(c, R, h=.30):
    """El sapo hecho pelota: gira alrededor de su panza, no de sus pies."""
    return lugar('mundo', tuple(np.asarray(c, float) - R @ V(0, h, 0)), R)
HUG = ((-.25, -.35, 1.0), (.25, -.35, 1.0))          # abrazado a sus rodillas
CABEZA_CORONA = lambda: lugar('Cabeza', (-.025, 1.992, .04), (-10, 6, 13))
EN_MANOS = lugar('PajeA', (0, .60, -2.02), (8, 0, 4))

# ------------------------------------------------------------------------------ efectos
def grieta(t, t0, c, R=1.3, fin=1.6, yaw=0):
    u = t - t0
    return {'FxGrieta': dict(p=V(*c), g=(0, yaw, 0), s=max(.002, R*K(u, (0, .25), (.07, 1.06, 'd'), (.14, 1.0))*(1 - sube(u, fin - .45, fin))))} if 0 <= u <= fin else {}
def rocas(t, t0, c, n=6, n0=0, fuerza=4.0, abre=1.4, tam=1.0, dura=1.0, semi=0, g=11.0):
    out = {}; u = t - t0
    if not 0 <= u <= dura: return out
    for i in range(n):
        a = TAU*(i/n + .13*semi) + .5*math.sin(i*3.7); f = fuerza*(.70 + .5*((i*29 + semi*11) % 10)/10); r = abre*(.6 + .5*((i*17) % 7)/7); p = np.asarray(c, float) + V(math.sin(a)*r*u, f*u - .5*g*u*u, math.cos(a)*r*u)
        if p[1] < .05: p[1] = .05
        out[f'FxRoca{n0 + i}'] = dict(p=p, g=(280*u*(1 + i % 2) + 40*i, 70*i, 190*u), s=tam*(.7 + .22*(i % 3))*lim((dura - u)*5))
    return out
def chispas(t, t0, c, n=8, n0=0, fuerza=2.6, dura=.7, tam=1.0, sub=1.2):
    out = {}; u = (t - t0)/dura
    if not 0 <= u <= 1: return out
    for i in range(n): a = TAU*i/n + .4*(i % 2); r = fuerza*dura*(1 - (1 - u)**2.2)*(.7 + .3*(i % 3)); out[f'FxChispa{n0 + i}'] = dict(p=np.asarray(c, float) + V(math.sin(a)*r, sub*(.4 + .5*(i % 3))*(1 - (1 - u)**2) - .6*u*u, math.cos(a)*r), g=(0, 160*u, 40*i), s=tam*math.sin(math.pi*min(1, u*1.0 + .12))**.6)
    return out
def flor(t, t0, c, i=0, tam=1.0, dura=.26):
    u = (t - t0)/dura; return {f'FxFlor{i}': dict(p=V(*c), g=(40*i, 90*u + 50*i, 30*i), s=max(.002, tam*K(u, (0, .35), (.22, 1.15, 'd'), (.45, 1.0), (1, .02, 'a'))))} if 0 <= u <= 1 else {}
def gotas(t, t0, c, R=.8, fuerza=2.0, dura=.75, n=8):
    out = {}; u = t - t0
    if not 0 <= u <= dura: return out
    for i in range(n):
        a = TAU*i/n + .3; h = (-.5, .2, .8)[i % 3]; d = uni(V(math.sin(a), h, math.cos(a))); v = d*fuerza; p = np.asarray(c, float) + d*R + v*u - V(0, 4.5*u*u, 0); w = v - V(0, 9*u, 0)
        if p[1] > .03: out[f'FxGota{i}'] = dict(p=p, g=lleva(Y, -uni(w)), s=(.8 + .3*(i % 2))*lim((dura - u)*7))
    return out
def tajo(t, a, b, yaw, s=1.9, y=.95, z=0.0, izq=False, e=0.0, k=0):
    """Medialuna del remo: aparece entre a y b y se va girando con el golpe (izq: va de derecha a izquierda)."""
    if not a < t < b: return {}
    return {f'FxTajo{k}': dict(p=V(0, y, z), g=ry(rad(yaw)) @ rx(rad(-e)) @ (rz(math.pi) if izq else np.eye(3)), s=s*lim((t - a)*26)*lim((b - t)*9))}
def sombra(t, a, b, c, r0=.25, r1=1.1):
    return {'FxSombra': dict(p=V(*c), s=max(.002, (r0 + (r1 - r0)*suave((t - a)/(b - a)))*lim((t - a)*8)))} if a < t < b else {}
def dientes(t, a, b, c, g=(0, 0, 0), tam=1.0, abre=.55):
    """Quijada de luz: aparece abierta, se cierra de golpe en b y se deshace."""
    if not a < t < b + .22: return {}
    h = abre*K(t, (a, .55), (b - .07, 1.0, 'd'), (b, 0, 'a')); s = tam*lim((t - a)*14)*(1 + .18*campana(t, b + .02, .05))*lim((b + .22 - t)*9); G = mat(g)
    return {'FxColmilloA': dict(p=V(*c) + G @ V(0, h*tam + .10*tam, 0), g=G, s=max(.002, s)), 'FxColmilloB': dict(p=V(*c) - G @ V(0, h*tam + .10*tam, 0), g=G, s=max(.002, s))}
def ecos(t, t0, c, d, n=3, cada=.22, R=1.5, largo=2.4, dura=.60):
    """Anillos del rugido que salen de la boca y se abren."""
    out = {}; G = mirando(d); d = uni(np.asarray(d, float))
    for i in range(n):
        u = (t - t0 - cada*i)/dura
        if 0 <= u <= 1: out[f'FxEco{i}'] = dict(p=V(*c) + d*largo*u, g=G @ rz(1.2*u + i), s=max(.002, (.16 + (R - .16)*u**.8)*lim((1 - u)*5)))
    return out
def boca_(e): return e.pos['Cabeza'] + e.W['Cabeza'] @ (V(0, 1.45, 1.05) - e.P['Cabeza'])
PIES_AIRE = lambda k=1.0, ab=.12, s=0.0: dict(D=pie(ab*k, .10*k, .12*k, (58 + 16*s)*k, 16, 0, en='cadera'), I=pie(-ab*k, .06*k, .14*k, (64 - 16*s)*k, -18, 0, en='cadera'))
def acostado(c, z, alto=.56, roll=0.0, ang=80.0, y=0.0):
    """De panza al suelo con la cabeza hacia +z; roll = vuelta sobre su propio eje. c = cuánto está acostado."""
    g = (ang*c, 0, 0) if abs(roll) < 1e-6 else rz(rad(roll)) @ rx(rad(ang*c)); return dict(girar=g, eje=(0, 1.0, 0), raiz=(0, (alto - 1.0)*c + y, z))
def sapo_corre(P, t, hz=6.0):
    """Lugar y carrera de un sapo que va de punto en punto: corre solo cuando se está moviendo."""
    v = 0.0
    for a, b in zip(P, P[1:]):
        if a[0] <= t < b[0] and np.linalg.norm(np.subtract(a[1], b[1])) > .12: v = lim((t - a[0])*14)*lim((b[0] - t)*14)
    return dict(lugar=recorre(t, *P), **corre_(t, v, hz))


# ------------------------------------------------------------------------------ físicos
T_TUN = 2.9
def p_tunda(t):
    """Tunda real: remazo de derecha, revés de izquierda y, con el envión, una vuelta entera del remo con toda la panza atrás."""
    psi = K(t, (0, 20), (.28, 104, 'd'), (.34, 108), (.52, -98, 'a'), (.62, -112, 'd'), (.76, -108), (.98, 92, 'a'), (1.12, 104, 'd'), (1.38, -34), (1.60, -40), (1.80, 78, 'a'), (1.98, 96, 'd'), (2.25, 88), (2.70, 20))
    gi = K(t, (1.04, 0), (1.34, 118, 'a'), (1.70, 336, 'l'), (1.90, 372, 'd'), (2.12, 360)); gi = 0.0 if t > 2.12 else gi; el = K(t, (0, 40), (.28, 16), (.44, -10), (.62, 14), (.78, 8), (.90, -4), (1.12, 16), (1.45, -4), (1.70, -2), (1.95, 40, 'd'), (2.25, 38), (2.70, 40))
    gu = pulso(t, .04, .26, 2.30, 2.75); h1, h2, h3 = campana(t, .44, .12), campana(t, .90, .12), campana(t, 1.70, .16); z = K(t, (.30, 0), (.46, .22), (.78, .22), (.94, .42), (1.30, .42), (1.72, .80, 's'), (2.22, .80), (2.66, 0)); sp = pulso(t, 1.16, 1.28, 1.74, 1.92)
    p1, p2 = math.sin(math.pi*lim((t - .30)/.16)), math.sin(math.pi*lim((t - .78)/.16)); hop = .10*abs(math.sin(TAU*2.6*(t - 1.14)))*sp + .08*math.sin(math.pi*lim((t - 2.24)/.42)); q = rad(.40*psi); H_ = V(.10 + .34*math.sin(q), 1.02 + .10*lim(el/40), .40 + .30*math.cos(q)); inc = 12 + 12*(h1 + h2) + 11*h3; M = hoja(.44*psi, el + inc*math.cos(rad(.44*psi))); L = lugar('pecho', tuple(H_ + (M @ Y)*.34), M)
    CE = cadena(t, CETRO_GUARDIA, (.02, .24, L), (2.32, 2.76, CETRO_GUARDIA)) if not .24 <= t <= 2.32 else L
    def suj(n, sa): c = TC.CARGA_POS[n]; return lugar(f'Cola{c[0]}', (sa, c[1] - .42, c[2] - .02), (4, 90, 84))
    colg = pulso(t, 1.12, 1.24, 1.84, 2.02); mar = pulso(t, 2.0, 2.15, 2.5, 2.7)
    return g_(cetro=CE, manos=dict(D=cadena(t, toma(.26, -10, codo=(1, -.2, -.3)), (.02, .24, toma(-.14, -100, codo=(1, -.3, -.2))), (2.32, 2.76, toma(.26, -10, codo=(1, -.2, -.3)))), I=cadena(t, toma(-.30, 20, codo=(1, -.5, -.3)), (.02, .24, toma(-.52, -70, codo=(1, -.3, -.2))), (2.32, 2.76, toma(-.30, 20, codo=(1, -.5, -.3))))),
              girar=(0, gi, 0), eje=(0, .6, 0), raiz=(0, .05*p1 + .05*p2 + hop, z), cad=(0, -.07 - .04*(h1 + h2 + h3), 0), cadg=(6 + 6*(h1 + h2 + h3), -8*(1 - gu) + .16*psi*gu, -5*sp), pecho=(6 + 6*(h1 + h2) + 5*h3, 8*(1 - gu) + .30*psi*gu, (4*h1 - 4*h2)), cuello=(4, -.12*psi*gu, 0), cab=(-8 - 5*(h1 + h2 + h3), -.22*psi*gu, 0),
              pies=dict(D=pie(.10, .16*p2 + .10*max(0, math.sin(TAU*2.6*(t - 1.14)))*sp + hop*.6, .14, 6*sp, 16, en='cuerpo'), I=pie(-.10, .16*p1 + .10*max(0, -math.sin(TAU*2.6*(t - 1.14)))*sp + hop*.6, -.12, 6*sp, -22, en='cuerpo')),
              boca=9 + 20*(h1 + h2) + 30*sp, ceno=(24, 24), cejas=((-.014, 24),)*2, mira=(-.10*psi*gu, 2), parp=(.08, .08), papada=.4*(h1 + h2) + .6*sp, aplasta=1 - .035*(h1 + h2) - .05*h3, coronag=(0, 0, -.10*psi*gu), viento=.6 + 2.2*sp, cola=dict(lado=.12*psi*gu*(1 - sp), sube=4, onda=5, fase=t/2.9),
              pajes={n: paje(lugar=suj(n, sa), w=colg, alza=1 - colg, brazos=((.35, 1.25, .30), (-.35, 1.25, .30)) if colg > .3 else None, boca=24*colg + 8*mar, paso=TAU*5*t if colg > .3 else None, ladea=14*mar*math.sin(TAU*1.4*t + sa*9), mira=(20*mar*math.sin(TAU*1.3*t + sa*9), 10), salta=.05*(h1 + h2)) for n, sa in (('A', .02), ('B', -.02))},
              fx={} if PARA_JUEGO else junta(tajo(t, .37, .58, -10 - 420*(t - .44), 1.95, .92, .20, True, -9), tajo(t, .83, 1.05, 420*(t - .90), 1.95, .90, .40, False, 12), tajo(t, 1.50, 1.92, gi + psi - 30, 2.15, .92, .70, False, 9, 1), estrella(t, .44, V(0, .82, 2.05), 0, 1.3, .22), estrella(t, .90, V(0, .82, 2.25), 1, 1.4, .22), estrella(t, 1.70, V(0, .90, 2.55), 2, 2.1, .28), polvo(t, .44, V(-.1, .03, .5), 0, 3, .35, .8, .4), polvo(t, .90, V(.1, .03, .7), 3, 2, .35, .8, .4), rocas(t, 1.70, V(0, .30, 2.2), 6, 0, 3.4, 1.6, .7, .9), onda(t, 1.72, V(0, .03, .85), 1.7, .5)))

T_SAP = 3.9; B0 = V(-1.27, .30, .224); B1_ = V(0, .86, 2.62)
def p_sapazo(t):
    """Golf real: chasquea y el sapo gordo se hace pelota. Mide, saca la lengua, guiña un ojo... ¡y le pega! El sapo vuela gritando, rebota en
    la cabeza del rival y vuelve corriendo mareado a sostener la cola. Él se queda admirando el tiro."""
    gi = K(t, (.02, 0), (.52, -80, 's'), (2.95, -80), (3.45, 0, 's')); ph = K(t, (.55, 0), (.72, 0), (.86, -16), (1.00, 6), (1.14, -14), (1.28, 0), (1.72, -158, 's'), (1.78, -162), (1.90, 20, 'a'), (2.10, 158, 'd'), (2.30, 150), (2.80, 152)); gu = pulso(t, .20, .56, 2.85, 3.35); T1 = 1.895
    be = 46 - 14*lim(abs(ph)/150); M = rx(rad(-be)) @ rz(math.pi + rad(ph)); d = M @ Y; H_ = V(.40*math.sin(rad(ph)), 1.06 - .12*math.cos(rad(ph)) + .22*lim((abs(ph) - 90)/70), .56 - .10*lim((abs(ph) - 90)/70)); L = lugar('cuerpo', tuple(H_ + d*.22), M)
    CE = L if .56 <= t <= 2.85 else cadena(t, CETRO_GUARDIA, (.16, .56, L), (2.85, 3.38, CETRO_GUARDIA)); mide = pulso(t, .60, .72, 1.24, 1.36); im = campana(t, T1 + .02, .09); adm = pulso(t, 2.12, 2.30, 2.80, 2.95); ojo = pulso(t, .92, 1.0, 1.25, 1.36); mira = pulso(t, .62, .72, .92, 1.0)
    vis = mano((-.36, 1.88, .52), 'pecho', palma(-1, (.90, .20, .1), (0, -.7, .7)), codo=(1, .1, .1))
    B_ = [(0, (0, 0, -1.49), 0), (.06, (0, 0, -1.49), 0), (.26, (-.85, 0, -1.05), -30), (.52, (-1.27, 0, .10), 10), (.60, tuple(B0*V(1, 0, 1)), 20)]
    if t < .60: b = sapo_corre(B_, t, 7); bola_ = {}
    elif t < T1: b = dict(lugar=rueda(B0 + V(0, .02*campana(t, .80, .06) - .05, 0), ry(rad(20)) @ rx(rad(24*sube(t, .60, .74))), .30)); bola_ = dict(brazos=HUG, cierra=float(t < .90 or t > 1.4), aplasta=.86 + .04*temb(t, 12)*pulso(t, 1.3, 1.4, 1.8, 1.89), mira=(-40*pulso(t, .92, 1.0, 1.34, 1.42), 30), temblor=.8*pulso(t, 1.2, 1.4, 1.8, 1.89), zancada=0)
    elif t < 2.14: u = (t - T1)/.245; b = dict(lugar=rueda(arco(B0, B1_, u, .16), ry(rad(27)) @ rx(rad(900*u)), .30)); bola_ = dict(brazos=((.6, 1.1, .4), (-.6, 1.1, .4)), boca=30, aplasta=1 + .22*campana(u, .15, .3))
    elif t < 2.66: u = (t - 2.14)/.52; b = dict(lugar=rueda(arco(B1_, (-.95, .30, 1.75), u, .75), ry(rad(27)) @ rx(rad(-540*u)), .30)); bola_ = dict(brazos=((1, .5, .2), (-1, .5, .2)), boca=26, cierra=1.0, aplasta=1 - .28*campana(t, 2.14, .06))
    else:
        b = sapo_corre([(2.66, (-.95, 0, 1.75), 20), (3.05, (-.95, 0, 1.75), 60), (3.48, (-.95, 0, -.60), 190), (3.72, (0, 0, -1.49), 60), (3.80, (0, 0, -1.49), 0), (3.9, (0, 0, -1.49), 0)], t, 7); bola_ = dict(aplasta=1 - .30*campana(t, 2.68, .10), ladea=16*math.sin(TAU*1.6*t)*pulso(t, 2.7, 2.8, 3.05, 3.15), brazos=((.5, -.5, .5), (-.5, -.5, .5)), boca=10)
    w = sube(t, .04, .12)*(1 - sube(t, 3.74, 3.86))
    return g_(girar=(0, gi, 0), eje=(0, .6, 0), cetro=CE, manos=dict(D=cadena(t, toma(.26, -10, codo=(1, -.2, -.3)), (.16, .52, toma(-.08, 180, codo=(1, -.4, -.1), dado=True)), (2.85, 3.38, toma(.26, -10, codo=(1, -.2, -.3)))), I=cadena(t, toma(-.30, 20, codo=(1, -.5, -.3)), (.16, .52, toma(-.36, 180, codo=(1, -.4, -.1), dado=True)), (2.12, 2.32, vis), (2.85, 3.38, toma(-.30, 20, codo=(1, -.5, -.3))))), dedos=dict(D=PUNO, I=dedos(PUNO, (.05, .05, .3), adm)),
              cad=(.05*math.sin(rad(ph))*gu, -.07 - .05*im, 0), cadg=(6 + 6*gu, -8*(1 - gu) + .10*ph*gu, 0), pecho=(6 + 9*gu*(1 - adm), 8*(1 - gu) + .26*ph*gu, -.03*ph*gu), cuello=(4 + 6*gu*(1 - adm), 26*(mira + adm), 0), cab=(-6 + 6*gu*(1 - mira - adm), 34*(mira + adm) - .20*ph*gu*(1 - adm), 6*ojo), pies=dict(D=pie(.14, .07*abs(math.sin(TAU*2.0*t))*(pulso(t, .02, .08, .44, .52) + pulso(t, 2.95, 3.0, 3.4, 3.46)), .10, 0, 16, en='cuerpo'), I=pie(-.14, .07*abs(math.cos(TAU*2.0*t))*(pulso(t, .02, .08, .44, .52) + pulso(t, 2.95, 3.0, 3.4, 3.46)) + .0, -.06, 30*pulso(t, 1.95, 2.1, 2.7, 2.9), -18, en='cuerpo')),
              mira=(30*(mira + adm), -14*gu*(1 - mira - adm)), parp=(.12 + .88*ojo, .12), ceno=(18 - 14*adm, 18 - 14*adm), feliz=(0, 0), cejas=((-.010 + .020*adm - .012*ojo, 18 - 20*adm), (-.004 + .026*(ojo + adm), 16 - 22*(ojo + adm))), boca=9 + 5*mide + 24*im + 6*adm, lengua=1.8*mide, papada=.5*im, aplasta=1 - .03*im, coronag=(0, 0, .05*ph), viento=.6, cola=dict(lado=-10*gu + .05*ph, onda=5, fase=t/3.9),
              pajes=dict(A=paje(mira=(30*pulso(t, .6, .8, 1.8, 1.9) - 30*pulso(t, 1.95, 2.05, 2.6, 2.8), 12), cierra=pulso(t, 1.62, 1.70, 1.96, 2.04), aplasta=1 - .10*pulso(t, .1, .3, 3.5, 3.8), temblor=.8*pulso(t, .1, .3, 3.5, 3.8)), B=paje(w=w, alza=1 - w, **{**b, **bola_})),
              fx=junta({} if PARA_JUEGO else junta(tajo_vertical(t, 1.80, 2.06, gi, ph), estrella(t, T1, B0 + V(0, .05, 0), 0, 1.7, .24), polvo(t, T1, V(-1.27, .03, .22), 0, 6, .5, .9, .5), estrella(t, 2.14, B1_, 1, 1.9, .26), polvo(t, 2.67, V(-.95, .03, 1.75), 0, 4, .35, .8, .4)),
                       (lambda e: {f'FxPolvo{i}': dict(p=arco(B0, B1_, lim((t - T1)/.245 - .13*i), .16), s=.9*lim(1 - (t - T1 - .03*i)/.42)) for i in range(1, 6)}) if T1 + .03 < t < 2.40 else {}, (lambda e: {f'FxEstrella{i}': dict(p=e.pos['PajeB'] + V(.24*math.sin(t*7 + i*TAU/3), .80, .24*math.cos(t*7 + i*TAU/3)), g=(0, 200*t, 0), s=.42*pulso(t, 2.72, 2.82, 3.25, 3.4)) for i in range(3)}) if 2.72 < t < 3.4 else {}))
def tajo_vertical(t, a, b, yaw, ph):
    if not a < t < b: return {}
    return {'FxTajo0': dict(p=ry(rad(yaw)) @ V(0, 1.06, .56), g=ry(rad(yaw)) @ rx(rad(-40)) @ rz(rad(ph - 40)) @ rx(math.pi/2) , s=1.42*lim((t - a)*22)*lim((b - t)*9))}

T_GIR = 4.0; PLANTADO = lugar('mundo', (1.04, .955, -.10), (0, -24, -4)); Z_GIR = 1.05
def p_giro_muerte(t):
    """El giro de la muerte: clava el remo, salta con la bocaza abierta, ¡CLAC!, y da tres vueltas sobre sí mismo con el rival en los dientes. La
    corona se quedó en el aire: el heraldo la ataja y se la devuelve. Los sapos miran con la cabeza dando vueltas."""
    c = K(t, (.32, 0), (.58, 1, 's'), (2.36, 1), (2.80, 0, 's')); z = K(t, (.32, 0), (.60, Z_GIR, 'd'), (2.34, Z_GIR), (2.82, 0, 's')); roll = K(t, (.80, 0), (1.02, -110, 'a'), (1.86, -960, 'l'), (2.10, -1080, 'd')); roll = 0.0 if t >= 2.10 else roll; gir = pulso(t, .82, 1.0, 1.95, 2.12)
    y = .34*math.sin(math.pi*lim((t - .32)/.27)) + .55*math.sin(math.pi*lim((t - 2.34)/.48)) + .05*abs(math.sin(rad(roll)))*gir; ag = pulso(t, .08, .26, .28, .36); ab = K(t, (.06, 0), (.34, 1, 'd'), (.53, 1), (.60, -.16, 'a'), (.72, 0), (2.06, 0), (2.14, .55, 'd'), (2.34, 0)); sac = math.sin(TAU*6*t)*pulso(t, .62, .66, .78, .84); lan = pulso(t, 2.02, 2.12, 2.20, 2.34); q = acostado(c, z, .56, roll, 80.0, y); air = c > .30
    alto = K(t, (.38, 0), (.95, 1, 'd'), (1.52, 0, 'a')); co = lugar('mundo', tuple(ks(t, (.38, V(0, 2.02, .55)), (1.52, V(-1.25, .70, -.20)))*V(1, 0, 1) + V(0, 2.02*(1 - suave((t - .38)/1.14)) + .66*suave((t - .38)/1.14) + 1.55*alto, 0)), (K(t, (.38, 0), (1.52, 720)), 200*t, 0))
    cor = None if t < .38 or t > 3.22 else (co if t < 1.52 else cadena(t, EN_MANOS, (2.84, 3.02, lugar('mundo', (-.62, 2.55, -.10), (-160, 0, 0))), (3.02, 3.22, CABEZA_CORONA())))
    A_ = [(0, (0, 0, -2.10), 0), (.06, (0, 0, -2.10), 0), (.62, (-1.25, 0, -.52), 30), (1.10, (-1.25, 0, -.52), 40), (1.36, (-1.25, 0, -.26), 40), (3.10, (-1.25, 0, -.26), 40), (3.62, (0, 0, -2.10), 0), (4.0, (0, 0, -2.10), 0)]; B_ = [(0, (0, 0, -1.49), 0), (.08, (0, 0, -1.49), 0), (.52, (-1.05, 0, -1.55), 30), (3.05, (-1.05, 0, -1.55), 40), (3.56, (0, 0, -1.49), 0), (4.0, (0, 0, -1.49), 0)]
    wa = sube(t, .05, .12)*(1 - sube(t, 3.62, 3.78)); rr = rad(roll); ma, mb = (26*math.sin(rr), 14 + 20*math.cos(rr)); ata = pulso(t, 1.30, 1.44, 3.0, 3.10); tir = pulso(t, 2.72, 2.80, 2.90, 3.05)
    D1 = mano((.34, .98, .52), 'pecho', palma(1, (-.6, .2, .7), (-.6, 0, -.7)), codo=(1, -.3, -.6)); I1 = mano((-.34, .90, .52), 'pecho', palma(-1, (.6, .2, .7), (.6, 0, -.7)), codo=(1, -.3, -.6))
    return g_(**q, cetro=cadena(t, CETRO_GUARDIA, (.04, .24, PLANTADO), (3.16, 3.52, CETRO_GUARDIA)), manos=dict(D=cadena(t, toma(.26, -10, codo=(1, -.2, -.3)), (.26, .42, D1), (2.86, 3.12, toma(.26, -30, codo=(1, -.2, -.3))), (3.20, 3.52, toma(.26, -10, codo=(1, -.2, -.3)))), I=cadena(t, toma(-.30, 20, codo=(1, -.5, -.3)), (.10, .34, I1), (3.20, 3.56, toma(-.30, 20, codo=(1, -.5, -.3))))), dedos=dict(D=dedos(PUNO, SUELTA, pulso(t, .26, .36, 2.9, 3.1)), I=dedos(PUNO, SUELTA, pulso(t, .14, .30, 3.3, 3.5))),
              cad=(0, -.07 - .12*ag, -.08*ag), cadg=(6*(1 - c) + 10*ag, -8*(1 - c), 0), pecho=(6*(1 - c) + 6*ag - 4*c, 8*(1 - c), 0), cuello=(4 - 8*ag - 32*c, 10*sac, 0), cab=(-6 - 14*ag - 34*c - 18*max(0, ab)*(1 - c*.4) - 16*lan, 16*sac + 26*lan, 10*sac), cabp=(0, 0, .06*c), boca=9*(1 - c) + 46*max(0, ab) + 4*c*(ab <= 0),
              pies=PIES_AIRE(c, .10, .5*math.sin(rr)) if air else dict(D=pie(.10, .0, .14, 14*ag, 16), I=pie(-.10, 0, -.12, 20*ag, -22)), ceno=(26*(1 - lan), 26*(1 - lan)), cejas=((-.014, 26),)*2, parp=(.06 + .5*campana(t, .61, .06) + .45*gir,)*2, mira=(0, 8*c), pup=1 - .25*c, papada=.7*max(0, ab), lengua=.3*max(0, ab), aplasta=1 - .05*ag - .05*campana(t, .62, .08),
              corona=cor, coronag=(0, 0, 14*pulso(t, 3.24, 3.30, 3.7, 3.95)), cola=dict(sube=-88*c + 8*ag, lado=0, onda=5 + 7*gir, fase=t*1.6), colaf=1.0 if c > .1 or t > 3.4 else 1 - .8*pulso(t, .06, .12, .3, .4), viento=.5 + 2.5*pulso(t, .34, .44, .56, .62),
              pajes=dict(A=paje(w=wa, alza=1 - wa, brazos=((.20, 1.35, .30), (-.20, 1.35, .30)) if ata > .2 or .95 < t < 1.5 else ((.40, -.5, .6), (-.40, -.5, .6)), mira=(ma*gir*(1 - ata*.4), mb*gir + 30*pulso(t, .8, .95, 1.3, 1.45)), boca=14*gir, inclina=-14*tir, ladea=8*math.sin(rr)*gir, **sapo_corre(A_, t, 6.5)), B=paje(w=wa, alza=1 - wa, brazos=((.25, .95, .75), (-.25, .95, .75)) if gir > .2 else ((.40, -.5, .6), (-.40, -.5, .6)), mira=(ma*gir, mb*gir), boca=20*gir, ladea=10*math.sin(rr + .6)*gir, aplasta=1 - .06*gir, **sapo_corre(B_, t, 6.5))),
              fx={} if PARA_JUEGO else junta(dientes(t, .40, .60, V(0, .62, Z_GIR + 1.40), (0, 0, 0), 1.25, .36), estrella(t, .60, V(0, .66, Z_GIR + 1.45), 0, 1.9, .24), polvo(t, .60, V(0, .03, Z_GIR + .1), 0, 8, 1.1, 1.2, .5), espiral(t, roll, gir), polvo(t, 2.82, V(0, .03, .1), 0, 6, .6, .9, .45), onda(t, 2.12, V(0, .03, Z_GIR + .9), 1.6, .45), estrella(t, 2.12, V(0, .95, Z_GIR + 1.5), 1, 1.3, .22)))
def espiral(t, roll, g):
    """El remolino del giro: dos medialunas alrededor del cuerpo, barro que sale por la tangente y polvo pegado al piso."""
    if g < .02: return {}
    o = {}; r = rad(roll)
    for k, (z, s, f) in enumerate(((Z_GIR + .55, 1.02, 0), (Z_GIR - .25, .92, math.pi))): o[f'FxTajo{k}'] = dict(p=V(0, .62, z), g=rz(r + f) @ rx(-math.pi/2), s=s*g)
    for i in range(12):
        u = (t*2.4 + i*.381) % 1.0; a = r - u*1.3 + i*2.1; d = V(math.cos(a), math.sin(a), 0); w = V(math.sin(a), -math.cos(a), .15*(-1)**i); p = V(0, .60, Z_GIR - .35 + .32*(i % 5)) + d*.62 + w*1.25*u - V(0, 1.1*u*u, 0)
        if p[1] > .03: o[f'FxBarro{i}'] = dict(p=p, g=lleva(Y, -uni(w)), s=1.55*g*math.sin(math.pi*min(1, u + .1)))
    for i in range(6): u = (t*2.0 + i/6) % 1.0; s = (-1)**i; o[f'FxRoca{i}'] = dict(p=V(s*(.55 + .8*u), .06 + .9*u*(1 - u)*2, Z_GIR - .4 + .35*i), g=(300*u, 60*i, 200*u), s=.95*g*math.sin(math.pi*min(1, u + .08)))
    return o

T_PAN = 4.0; TRA = .80; Z_PAN = 1.70
def p_panzazo(t):
    """Panzazo real: el sapo gordo es el trampolín. Lo pisa, el sapo queda hecho panqueque, ¡boing!, y él sube con los brazos abiertos, se da
    vuelta arriba y cae de panza. El suelo se parte. Se queda un momento ahí, muy cómodo."""
    u1 = lim((t - .52)/.32); uv = lim((t - 1.08)/1.0); T1 = 2.08; vu = .92*4*uv*(1 - uv)*2.45 if 0 < uv < 1 else 0.0; c = K(t, (1.12, 0), (1.32, -.16), (2.02, 1, 's'), (3.00, 1), (3.42, 0, 's')); z = K(t, (.52, 0), (.84, TRA, 'l'), (1.08, TRA), (2.08, Z_PAN, 'l'), (2.98, Z_PAN), (3.44, 0, 's'))
    sob = K(t, (.70, 0), (.84, .32), (.98, .10, 'd'), (1.08, .34, 'a'), (1.20, 0)); y = .62*math.sin(math.pi*u1)*(t < .84) + sob*(.70 < t) + vu + .52*math.sin(math.pi*lim((t - 2.98)/.46)); q = acostado(c, z, .52, 0, 80.0, y); air = t > 1.10 and c > .22 or uv > 0 and t < 2.6; ag = pulso(t, .30, .46, .50, .58) + pulso(t, .82, .96, 1.0, 1.08); es = pulso(t, 1.10, 1.30, 1.90, 2.06); im = campana(t, 2.12, .10); reb = math.exp(-5*max(0, t - 2.08))*math.sin(TAU*3.0*(t - 2.08)) if t > 2.08 else 0.0; com = pulso(t, 2.24, 2.42, 2.86, 3.00)
    LE = lugar('pecho', (.98, 1.42, .10), (0, 0, -66)); LS = lugar('pecho', (.92, 1.50, .46), (0, 0, -84)); I_es = mano((-1.10, 1.46, .10), 'pecho', palma(-1, (-1, .25, .1), (0, -.1, 1)), codo=(1, 0, -.3)); I_me = mano((-.30, 1.18, .74), 'pecho', palma(-1, (.35, .85, .3), (.5, .0, -.8)), codo=(1, -.2, .5))
    PB = [(0, (0, 0, -1.49), 0), (.05, (0, 0, -1.49), 0), (.24, (-.66, 0, -.90), 0), (.42, (-.40, 0, .60), 60), (.48, (0, 0, TRA), 180), (1.18, (0, 0, TRA), 180), (1.30, (0, 0, TRA), 20), (1.72, (-1.25, 0, .30), -60), (3.05, (-1.25, 0, .30), 30), (3.50, (-.55, 0, -1.10), 200), (3.68, (0, 0, -1.49), 0), (4.0, (0, 0, -1.49), 0)]; PA = [(0, (0, 0, -2.10), 0), (1.0, (0, 0, -2.10), 0), (1.45, (-1.05, 0, -1.15), 30), (3.20, (-1.05, 0, -1.15), 40), (3.62, (0, 0, -2.10), 0), (4.0, (0, 0, -2.10), 0)]
    ap = K(t, (.70, 1), (.84, .62), (.98, .20, 'd'), (1.06, .22), (1.14, 1.42, 'a'), (1.24, .88), (1.34, 1)); wb, wa = sube(t, .04, .12)*(1 - sube(t, 3.68, 3.82)), sube(t, .98, 1.08)*(1 - sube(t, 3.62, 3.80)); bra = ((.9, -.10, .45), (-.9, -.10, .45)); arr = pulso(t, 1.14, 1.26, 1.90, 2.05); fie = pulso(t, 2.35, 2.5, 3.0, 3.15)
    return g_(**q, cetro=cadena(t, CETRO_GUARDIA, (1.06, 1.26, LE), (2.10, 2.40, LS), (3.02, 3.50, CETRO_GUARDIA)), manos=dict(D=cadena(t, toma(.26, -10, codo=(1, -.2, -.3)), (1.06, 1.26, toma(-.05, -30, codo=(1, 0, -.3))), (3.02, 3.50, toma(.26, -10, codo=(1, -.2, -.3)))), I=cadena(t, toma(-.30, 20, codo=(1, -.5, -.3)), (1.06, 1.26, I_es), (2.22, 2.46, I_me), (2.92, 3.02, dict(I_es)), (3.10, 3.50, toma(-.30, 20, codo=(1, -.5, -.3))))), dedos=dict(D=PUNO, I=dedos(PUNO, ABIERTA, pulso(t, 1.08, 1.2, 3.2, 3.45))),
              cad=(0, -.07 - .12*ag, -.06*ag), cadg=(6 + 8*ag - 6*c, -8*(1 - lim(c)), 0), pecho=(6 + 6*ag - 10*lim(c), 8*(1 - lim(c)), 0), cuello=(4 - 26*lim(c), 0, 0), cab=(-6 - 8*ag - 30*lim(c) - 14*com, 0, 10*com), boca=9 + 22*es + 20*im + 4*com, lengua=.5*es, ceno=(16 - 14*com, 16 - 14*com), feliz=(.85*com, .85*com), cejas=((.018*es + .012*com, 10 - 18*es - 14*com),)*2, parp=(.10 + .8*im, .10 + .8*im), abre=1 + .06*es, mira=(0, -10*arr), papada=.9*im + .4*com,
              pies=(dict(D=pie(.20*es + .12, .10 + .05*es, .10, 40 + 18*lim(c), 26, 0, en='cadera'), I=pie(-.20*es - .12, .08 + .05*es, .12, 44 + 18*lim(c), -28, 0, en='cadera')) if air and c < .98 and t < 2.08 else PIES_AIRE(1.0, .12, .8*math.sin(TAU*1.5*t)*com) if c > .30 else dict(D=pie(.10 - .04*sob, y, .14 + z - .02 - .06*(t > .6)*(t < 1.12), 18*ag, 16), I=pie(-.10 + .04*sob, y, -.12 + z + .12*(t > .6)*(t < 1.12), 18*ag, -22))),
              aplasta=1 - .06*ag + .05*es*(uv < .3) - .16*im + .05*reb, corona=None, coronap=(0, .10*campana(t, 1.62, .35) + .10*campana(t, 2.20, .10), 0), coronag=(0, 30*campana(t, 1.62, .35), 8*com), viento=.5 + 3.0*pulso(t, 1.60, 1.75, 2.02, 2.10) - 1.0*es, colaf=1.0, cola=dict(sube=-84*lim(c) + 18*es*(1 - lim(c)), lado=8*math.sin(TAU*1.2*t)*com, onda=6, fase=t/1.6),
              pajes=dict(A=paje(w=wa, alza=1 - wa, mira=(0, 34*arr), brazos=(tuple(V(.32*abs(math.sin(TAU*2*t)) + .03, .15, 1.0)), tuple(V(-.32*abs(math.sin(TAU*2*t)) - .03, .15, 1.0))) if fie > .3 else ((.4, -.5, .6), (-.4, -.5, .6)), boca=16*arr + 10*fie, cierra=campana(t, 2.12, .16), salta=0.0, **{k: v for k, v in sapo_corre(PA, t, 6.5).items() if k != 'salta'}),
                         B=paje(w=wb, alza=1 - wb, aplasta=ap - .22*pulso(t, 2.06, 2.10, 2.14, 2.4), brazos=bra if .5 < t < 1.2 else ((.45, .9, .3), (-.45, .9, .3)) if arr > .3 else ((.4, -.5, .6), (-.4, -.5, .6)), mira=(0, 30*pulso(t, .46, .52, .70, .84) + 36*arr), boca=16*pulso(t, .5, .6, .8, .9) + 24*arr + 10*fie, cierra=pulso(t, .84, .88, 1.10, 1.16) + campana(t, 2.12, .16), temblor=pulso(t, .50, .56, .74, .82), **sapo_corre(PB, t, 7))),
              fx=junta({} if PARA_JUEGO else junta(marca(t, .98, 2.04, V(0, .014, Z_PAN + .20), 1.25), sombra(t, 1.12, 2.08, V(0, .010, Z_PAN + .20), .30, 1.05), onda(t, T1, V(0, .03, Z_PAN + .1), 3.1, .65), grieta(t, T1, V(0, .0, Z_PAN + .1), 1.75, 1.7, 20), rocas(t, T1, V(0, .15, Z_PAN + .1), 6, 0, 5.0, 2.6, 1.25, 1.1), salpica(t, T1, V(0, .05, Z_PAN + .1), 0, 12, 3.4, 2.6, 3, tam=1.3), estrella(t, T1, V(0, .5, Z_PAN + 1.3), 0, 2.2, .28)), polvo(t, .84, V(0, .05, TRA), 0, 5, .5, .8, .4) if t < 1.05 else polvo(t, 1.08, V(0, .05, TRA), 0, 6, .7, 1.0, .5) if t < 2.0 else polvo(t, T1, V(0, .04, Z_PAN), 0, 8, 2.0, 1.9, .8) if t < 2.95 else polvo(t, 3.44, V(0, .03, 0), 0, 6, .5, .9, .4)))


# ------------------------------------------------------------------------------ mágicos
T_CPE = 4.7; BL = V(0, 0, 2.80)
def p_corona_pesada(t):
    """El peso de la corona: se saca la corona, la tira al cielo y señala. Suena la corneta, baja un haz de oro y la corona vuelve del tamaño de
    una casa: ¡PUM!, el rival queda adentro. Empuja con la palma dos veces más. Después la llama con el dedo y se la pone... torcida."""
    al = pulso(t, .10, .42, .52, .66); tira = K(t, (.58, 0), (.72, -1, 's'), (.86, 1, 'a'), (1.15, .6), (1.4, 0)); ap = pulso(t, .95, 1.20, 1.82, 2.0); em = pulso(t, 1.90, 2.02, 2.95, 3.12); pu = campana(t, 2.05, .10) + campana(t, 2.50, .10) + campana(t, 2.86, .10); lla = pulso(t, 3.08, 3.22, 3.60, 3.80); tuerce = K(t, (3.92, 0), (4.0, 1, 'R'), (4.45, .3), (4.7, 0)); lado = pulso(t, 4.02, 4.10, 4.4, 4.6); toca = pulso(t, .85, 1.0, 1.95, 2.1)
    saca = mano((-.300, 1.900, .230), 'pecho', palma(-1, (.55, .80, -.15), (.80, -.35, -.40)), codo=(1, -.25, .35)); abajo = mano((-.62, .84, .46), 'pecho', palma(-1, (.1, -.2, 1), (.2, 1, .2)), codo=(1, -.3, -.6)); arriba = mano((-.62, 2.02, .26), 'pecho', palma(-1, (.0, 1, .15), (.1, -.1, 1)), codo=(1, .1, -.1))
    apunta = mano((-.62, 1.36, .84), 'cuerpo', palma(-1, (.16, .02, 1), (.85, -.50, 0)), codo=(1, -.4, -.3)); empuja = mano((-.54, 1.26 - .26*pu, .82), 'cuerpo', palma(-1, (.12, .22 - .5*pu, 1), (.1, -1, .2)), codo=(1, -.2, -.3)); llama = mano((-.52, 1.32, .66), 'pecho', palma(-1, (.1, .92, .35), (.25, -.1, -1)), codo=(1, -.5, -.3)); recibe = mano((-.34, 1.92, .30), 'pecho', palma(-1, (.5, .85, 0), (.8, -.4, -.3)), codo=(1, -.2, .35)); dob = .5 + .5*math.sin(TAU*3.2*(t - 3.2))
    en_I = lugar('I', (.10, .02, .10), (-6, 0, -10)); sub = lugar('mundo', tuple(ks(t, (.86, V(-.55, 2.30, .45)), (1.25, V(.1, 8.5, 1.4), 'l'))), (500*(t - .86), 0, 120*(t - .86)))
    caida = K(t, (1.72, 8.8), (2.05, 0, 'a'), (2.12, .16, 'd'), (2.20, 0, 'a')); hund = .10*campana(t, 2.50, .10) + .10*campana(t, 2.86, .10); gig = lugar('mundo', (BL[0], .05 + caida - hund, BL[2]), (4*campana(t, 2.12, .1), 12 + 500*max(0, 2.05 - t), 5*math.sin(TAU*4*t)*math.exp(-6*max(0, t - 2.05))*(t > 2.05)))
    vu = K(t, (3.22, 0), (3.82, 1, 's')); vuel = lugar('mundo', tuple(arco(BL + V(0, .05, 0), (0, 2.35, .20), vu, .9)), (720*vu, 12, 0))
    cor = None if t < .42 or t > 3.94 else cadena(t, CABEZA_CORONA(), (.42, .56, en_I)) if t < .86 else sub if t < 1.45 else gig if t < 3.22 else vuel if t < 3.82 else cadena(t, vuel, (3.82, 3.94, CABEZA_CORONA()))
    tam = K(t, (.86, 1), (1.25, 2.4), (1.45, 4.3), (3.22, 4.3), (3.80, 1.0, 's')); LE = lugar('pecho', (.86, 1.10, .30), (4, 0, -12))
    def fx(e):
        if PARA_JUEGO: return {}
        o = junta(marca(t, 1.0, 2.04, BL + V(0, .014, 0), 1.28), sombra(t, 1.15, 2.05, BL + V(0, .008, 0), .35, 1.12), onda(t, 2.05, BL + V(0, .03, 0), 3.0, .60) if t < 2.48 else onda(t, 2.50, BL + V(0, .03, 0), 1.9, .34) if t < 2.85 else onda(t, 2.86, BL + V(0, .03, 0), 2.1, .40), grieta(t, 2.05, BL, 1.95, 1.75, 10), rocas(t, 2.05, BL + V(0, .1, 0), 6, 0, 4.6, 2.6, 1.15, .95), chispas(t, 2.05, BL + V(0, .5, 0), 8, 0, 3.0, .8, 1.7, 1.5) if t < 2.86 else chispas(t, 2.86, BL + V(0, .9, 0), 8, 0, 3.0, .55, 1.2, .8),
                  polvo(t, 2.05, BL + V(0, .04, 0), 0, 8, 2.1, 1.8, .7) if t < 2.80 else polvo(t, 2.86, BL + V(0, .04, 0), 0, 8, 1.5, 1.1, .5), estrella(t, .86, V(-.55, 2.35, .45), 0, .8, .24) if t < 1.3 else estrella(t, 2.05, BL + V(0, 1.0, .5), 0, 2.6, .28) if t < 3.0 else estrella(t, 3.93, V(0, 2.25, .3), 0, .9, .24), notas(t, .95, 1.1, (.0, .95, -2.0), (.25, .75, .35), .22, 3))(e)
        h = K(t, (1.30, 0), (1.52, 1, 'd'), (2.02, .92), (2.14, 0, 'a'))
        if h > .01: o['FxHaz'] = dict(p=BL + V(0, .02, 0), g=(0, 30*t, 0), s=1.08*h)
        return o
    return g_(cetro=cadena(t, CETRO_GUARDIA, (.04, .34, LE), (4.05, 4.45, CETRO_GUARDIA)), manos=dict(D=cadena(t, toma(.26, -10, codo=(1, -.2, -.3)), (.04, .34, toma(.0, -26, codo=(1, -.2, -.4))), (4.05, 4.45, toma(.26, -10, codo=(1, -.2, -.3)))), I=cadena(t, toma(-.30, 20, codo=(1, -.5, -.3)), (.06, .38, saca), (.56, .72, abajo), (.74, .86, arriba), (1.00, 1.22, apunta), (1.88, 2.00, empuja), (3.02, 3.20, llama), (3.62, 3.80, recibe), (4.10, 4.48, toma(-.30, 20, codo=(1, -.5, -.3))))),
              dedos=dict(D=PUNO, I=dedos(dedos(dedos(dedos(PUNO, SUELTA, pulso(t, .08, .2, 4.2, 4.4)), ABIERTA, pulso(t, .80, .88, .98, 1.1) + em), SENALA, ap), (.95, .15 + .75*dob, .8), lla)), hombros=((0, 0, 0), (0, .07*al, 0)), cad=(0, -.07 - .06*max(0, -tira) + .05*max(0, tira) - .04*pu, 0), cadg=(6 - 6*max(0, tira) + 5*pu, -8 + 8*(ap + em), 0),
              pecho=(6 + 8*max(0, -tira) - 14*max(0, tira) + 8*pu, 8 + 10*(ap + em)*(1 - .3*em), 0), cuello=(4 - 6*max(0, tira), -6*(ap + em), 0), cab=(-6 - 26*pulso(t, .84, .96, 1.10, 1.30) - 6*pu - 14*pulso(t, 3.55, 3.70, 3.86, 4.0), -8*(ap + em), -5*al + 6*lado), mira=(-34*lado, -4 + 26*al - 26*pulso(t, .84, .96, 1.1, 1.3)), boca=9 + 12*max(0, tira) + 14*pu + 6*em, ceno=(18 + 6*em - 12*lla, 18 + 6*em - 12*lla), cejas=((-.008 + .016*lla + .012*lado, 18 - 18*lla),)*2, papada=.4*pu, parp=(.10 + parpadea(t, 4.35), .10 + parpadea(t, 4.35)),
              pies=dict(D=pie(.10, 0, .14, 0, 16), I=pie(-.10, 0, -.12 + .10*em, 0, -22)), aplasta=1 - .03*pu + .02*max(0, tira) - .025*campana(t, 3.96, .06), corona=cor, coronas=tam, coronag=(4*tuerce, 0, 12*tuerce), cola=dict(sube=6*max(0, tira) + 6*pu, lado=7*math.sin(TAU*1.0*t), onda=6, fase=t/2.3), viento=.6 + 1.4*pulso(t, 2.04, 2.08, 2.2, 2.5),
              caracola=None if toca < .02 else [(1 - toca, TC.CARACOLA_REPOSO), (toca, TC.CARACOLA_TOCA)], pajes=dict(A=paje(alza=1 - toca, brazos=((.20, .55, .80), (-.35, .25, .75)), mira=(0, 26*toca), aplasta=1 + .05*toca*abs(math.sin(t*14)), cierra=campana(t, 2.10, .16), inclina=-8*toca, salta=.10*campana(t, 2.12, .08)), B=paje(mira=(-20*em, 30*pulso(t, .84, 1.0, 1.7, 1.95)), cierra=campana(t, 2.10, .18), salta=.13*campana(t, 2.13, .09), boca=12*pulso(t, .9, 1.1, 1.8, 2.0))), fx=fx)

T_LUC = 4.4; N_LUZ = 10; BLU = V(0, .78, 2.75)
def _puesto(i, t):
    """Lugar de cada luciérnaga en la corona de luz: cinco puntas y cinco valles, sobre su cabeza."""
    a = -1.30 + 2.60*i/(N_LUZ - 1); r = .92; h = .0 if i % 2 else (.36, 0, .44, 0, .66, 0, .50, 0, .38)[i]; return V(math.sin(a)*r, 2.62 + h + .10*math.cos(a) + .03*math.sin(t*7 + i), -.10 + .10*math.cos(a))
def p_luciernagas(t):
    """Las presas del rey: le da un toque a la jaula, salen las luciérnagas y forman una corona de luz sobre su cabeza. Baja el remo como
    director de orquesta y salen una por una, cada una por su lado, hasta el rival. Un silbido y vuelven solitas a la jaula."""
    le = pulso(t, .06, .34, .62, .80); alto = pulso(t, .70, .98, 1.55, 1.72); baja = pulso(t, 1.66, 1.80, 3.05, 3.30); pul = sum(campana(t, 1.86 + .105*i, .06) for i in range(N_LUZ)); sil = pulso(t, 3.20, 3.32, 3.62, 3.78); cie = pulso(t, 3.86, 3.96, 4.05, 4.2)
    L1 = lugar('pecho', (.44, 1.30, .72), (6, 10, 14)); L2 = lugar('pecho', (.66, 1.66, .34), (-8, 0, -10)); L3 = lugar('cuerpo', (.36, 1.22, .86 + .05*pul), (74 + 7*pul, -6, -8)); L4 = lugar('pecho', (.46, 1.26, .70), (4, 10, 12))
    toque = mano((.02, 1.36 + .03*campana(t, .55, .05), .82), 'pecho', palma(-1, (.75, .35, .5), (.4, -.8, .2)), codo=(1, -.3, -.2)); batuta = mano((-.80, 1.52 + .12*math.sin(TAU*1.6*t), .36), 'pecho', palma(-1, (-.2, .8, .5), (.2, -.4, .9)), codo=(1, -.2, -.3)); manda = mano((-.70, 1.24, .60), 'cuerpo', palma(-1, (-.05, .15, 1), (.3, -1, 0)), codo=(1, -.3, -.4))
    vacia = K(t, (.60, 0), (.66, 1), (3.86, 1), (3.96, 0))
    def fx(e):
        o = {}; J = e.pos['Bichos']
        for i in range(N_LUZ):
            t0, t1, t2 = .62 + .040*i, 1.18 + .030*i, 1.86 + .105*i; t3 = t2 + .31; t4 = 3.30 + .035*i; t5 = t4 + .46; s = 0.0; d = None; ang = i*2.4
            def en(q):
                if q < t1: u = suave((q - t0)/(t1 - t0)); a = ang + 6.5*u; return J*(1 - u) + _puesto(i, q)*u + V(math.sin(a), .25*math.sin(a*1.3), math.cos(a))*.55*math.sin(math.pi*u)
                if q < t2: return _puesto(i, q)
                if q < t3: u = ((q - t2)/(t3 - t2))**1.35; P0 = _puesto(i, t2); la = V((-1)**i*(.75 + .10*(i % 3)), .30 + .16*(i % 4), 0); return P0*(1 - u) + (BLU + V(0, .10*((i % 3) - 1), -.20))*u + la*4*u*(1 - u)*.9
                if q < t4: a = ang + 5.5*(q - t3); u = lim((q - t3)*4); return BLU + V(math.sin(a), .35*math.sin(a*.7 + i) + .25, math.cos(a))*(.35 + .42*u)
                u = suave((q - t4)/(t5 - t4)); a = ang + 5.5*(t4 - t3); P0 = BLU + V(math.sin(a), .35*math.sin(a*.7 + i) + .25, math.cos(a))*.77; return P0*(1 - u) + J*u + V((-1)**i*.35, .75, 0)*4*u*(1 - u)*.6
            if t0 < t < t5: s = lim((t - t0)*10)*lim((t5 - t)*10)*(1.25 if t < t2 else 1.35); p = en(t); d = p - en(t - .02)
            if s <= .01 or d is None: continue
            v = float(np.linalg.norm(d))/.02; o[f'FxLuz{i}'] = dict(p=p, g=(0, math.degrees(math.atan2(d[0], d[2])), 14*math.sin(t*34 + i)), s=s)
            if v > .9 and not PARA_JUEGO: o[f'FxCola{i}'] = dict(p=p, g=mirando(d), s=min(1.9, .16*v + .25)*lim((t - t0)*6)*s*.8)
            if t2 <= t < t3 + .3 and not PARA_JUEGO: o.update(flor(t, t3, BLU + V(.16*math.sin(i*2.1), .16*math.cos(i*1.7), -.22), i % 3, (1.05 if i < N_LUZ - 1 else 1.95), .26 if i < N_LUZ - 1 else .40))
        if t > .54: o.update(estrella(t, .55, J + V(0, .05, .12), 0, .6, .20)(e) if callable(estrella(t, .55, J, 0, .6, .20)) else estrella(t, .55, J + V(0, .05, .12), 0, .6, .20))
        if not PARA_JUEGO: o.update(marca(t, 1.10, 2.10, V(0, .014, 2.75), .85)); o.update(onda(t, 3.115, V(0, .03, 2.75), 1.8, .45))
        o.update(notas(t, 3.22, .5, (.25, 1.62, 1.15), (.2, .55, .1), .16, 2)); return o
    return g_(cetro=cadena(t, CETRO_GUARDIA, (.04, .34, L1), (.68, .96, L2), (1.62, 1.80, L3), (3.02, 3.30, L4), (4.02, 4.32, CETRO_GUARDIA)), manos=dict(D=cadena(t, toma(.26, -10, codo=(1, -.2, -.3)), (.04, .34, toma(-.16, -26, codo=(1, -.3, -.4))), (4.02, 4.32, toma(.26, -10, codo=(1, -.2, -.3)))), I=cadena(t, toma(-.30, 20, codo=(1, -.5, -.3)), (.10, .46, toque), (.66, .96, batuta), (1.62, 1.82, manda), (3.10, 3.34, dict(batuta)), (3.74, 3.92, dict(toque)), (4.04, 4.32, toma(-.30, 20, codo=(1, -.5, -.3))))),
              dedos=dict(D=PUNO, I=dedos(dedos(PUNO, SENALA, le + pulso(t, 3.70, 3.86, 4.02, 4.15)), ABIERTA, pulso(t, .70, .95, 3.5, 3.72))), jaula_vacia=vacia, cad=(0, -.07 + .03*alto - .02*pul*baja, 0), cadg=(6 - 6*alto + 2*baja, -8 + 8*baja, 0), pecho=(6 - 8*alto + 3*baja + 3*pul, 8 - 4*le + 6*baja, 0), cuello=(4 - 3*alto, 0, 0), cab=(-6 + 8*le - 16*alto + 4*pul - 6*sil, 10*le - 4*baja + 10*cie, -5*le), mira=(16*le + 12*cie, -8*le - 22*alto + 4*baja), boca=9 - 6*le + 10*alto + 12*pul - 6*sil, ceno=(18 - 14*alto, 18 - 14*alto), cejas=((-.008 + .024*alto, 18 - 22*alto),)*2, parp=(.10 + .25*sil, .10 + .25*sil), papada=.3*alto + .3*pul,
              aplasta=1 + .015*alto - .012*pul, coronag=(0, 0, 4*math.sin(TAU*1.6*t)*alto), cola=dict(sube=5*alto, lado=9*math.sin(TAU*.9*t), onda=6, fase=t/2.2), viento=.5, pajes=dict(A=paje(mira=(10*math.sin(t*2), 30*alto + 10*baja), boca=12*alto, salta=.03*pul), B=paje(mira=(-10*math.sin(t*2), 34*alto + 10*baja), boca=16*alto, salta=.03*pul)), fx=fx)

T_BUR = 4.9; BB = V(0, 0, 2.80); R_BUR = .88
def p_burbuja(t):
    """La burbuja calabozo: toma aire hasta que no le cabe más y de la nariz le sale la misma burbuja de cuando duerme, pero enorme. Se
    desprende, encierra al rival y lo sube despacito. Él la mira flotar, se acerca con un clavo del remo y... ¡pop!"""
    ins = pulso(t, .06, .62, .72, .92); sop = pulso(t, .72, .92, 1.60, 1.78); adm = pulso(t, 2.25, 2.50, 2.95, 3.10); est = K(t, (3.10, 0), (3.26, -.5, 'd'), (3.38, 1, 'a'), (3.62, .9), (3.98, 0)); ri = pulso(t, 3.62, 3.80, 4.45, 4.65); ja = abs(math.sin(TAU*2.4*(t - 3.66)))*ri; s0 = math.sin(TAU*1.1*t)
    LA = lugar('pecho', (.80, 1.02, .30), (8, 0, -16)); LP = lugar('cuerpo', (.34, 1.06, .52 + .62*est), (90 - 14*lim(est), -4, -4)); hin = mano((-.50, .90, .40), 'pecho', palma(-1, (.75, -.1, .6), (.55, .1, -.7)), codo=(1, -.1, -.5)); ate = mano((-.72, 1.10, .20), 'pecho', palma(-1, (.0, .3, .95), (.5, -.8, 0)), codo=(1, -.2, -.6)); abraza = mano((-.44, .92, .44), 'pecho', palma(-1, (.75, -.1, .6), (.55, .1, -.7)), codo=(1, -.1, -.5))
    def donde(e):
        r = K(t, (.74, .05), (1.62, R_BUR, 's'), (1.74, R_BUR*1.03), (2.3, R_BUR)); n = nariz(e, 1); d = uni(V(0, .10, 1)); p0 = n + d*(r*.98)
        P1 = K(t, (1.70, 0), (2.22, 1, 's')); y = K(t, (1.70, .0), (2.22, R_BUR + .02, 's'), (2.40, R_BUR), (3.05, R_BUR + .78, 's'), (3.38, R_BUR + .82)); q = V(BB[0], y, BB[2]); p = p0*(1 - P1) + q*P1 + V(.03*math.sin(t*5), .02*math.sin(t*4), 0)*P1; p[1] = max(p[1], r*.98); return p, r
    def fx(e):
        o = {}; p, r = donde(e)
        if .74 < t < 3.38:
            w = .05*math.sin(TAU*2.6*t)*(1 - .5*lim((t - 2.4)*2)) + .12*campana(t, 1.78, .12) - .12*campana(t, 2.24, .12); s = r*np.array([1 + w*.5, 1 - w, 1 + w*.5]); o['FxPompa'] = dict(p=p, g=(0, 0, 0), s=s); o['FxPompaB'] = dict(p=p, g=(0, 0, 0), s=s*1.004)
        if PARA_JUEGO: return {k: v for k, v in o.items() if t < 1.70}
        o.update(marca(t, 1.30, 2.20, BB + V(0, .014, 0), 1.0)); C_ = V(0, R_BUR + .82, 2.80); o.update(gotas(t, 3.38, C_, .75, 2.4, .8)); o.update(junta(estrella(t, 3.38, C_ + V(0, 0, -.7), 0, 2.4, .26), ecos(t, 3.38, C_, (0, 1, .001), 1, .1, 1.7, .15, .34), polvo(t, 3.73, BB + V(0, .04, 0), 0, 6, .7, 1.1, .5), onda(t, 3.72, BB + V(0, .03, 0), 1.4, .4))(e))
        if t < .75: o.update(vapor_in(t, .10, .60, nariz(e, 1)))
        return o
    return g_(respira=.3 + .7*ins, cetro=cadena(t, CETRO_GUARDIA, (.04, .36, LA), (3.04, 3.24, LP), (3.70, 4.02, LA), (4.45, 4.80, CETRO_GUARDIA)), manos=dict(D=cadena(t, toma(.26, -10, codo=(1, -.2, -.3)), (.04, .36, toma(.0, -26, codo=(1, -.2, -.4))), (3.04, 3.24, toma(-.30, -20, codo=(1, -.2, -.4))), (3.70, 4.02, toma(.0, -26, codo=(1, -.2, -.4))), (4.45, 4.80, toma(.26, -10, codo=(1, -.2, -.3)))), I=cadena(t, toma(-.30, 20, codo=(1, -.5, -.3)), (.06, .40, hin), (2.20, 2.50, ate), (3.06, 3.28, toma(-.62, 20, codo=(1, -.4, -.4))), (3.66, 3.92, abraza), (4.45, 4.80, toma(-.30, 20, codo=(1, -.5, -.3))))), dedos=dict(D=PUNO, I=dedos(dedos(PUNO, SUELTA, pulso(t, .1, .3, 3.0, 3.2) + pulso(t, 3.7, 3.9, 4.4, 4.6)), (.35, .05, .1), adm)),
              cad=(0, -.07 + .05*ins - .03*sop + .03*ja, 0), raiz=(0, 0, .34*lim(est)), cadg=(6 - 10*ins + 4*sop + 8*lim(est) - 8*ri, -8 + 6*sop, 0), pecho=(6 - 16*ins + 8*sop + 8*lim(est) - 10*ri + 3*ja, 8 - 6*sop - 10*lim(est), 0), cuello=(4 - 8*ins + 4*sop, 0, 0), cab=(-6 - 14*ins + 4*sop - 12*adm - 14*lim(est) + 6*ja, -5*sop, 7*adm*s0), boca=9*(1 - sop)*(1 - ins*.6) - 3*sop + 6*adm + 14*campana(t, 3.38, .1) + 22*ja, papada=1.25*ins + .5*sop + .6*ja, ceno=(14 + 8*sop - 14*ri, 14 + 8*sop - 14*ri), feliz=(.95*ri, .95*ri), parp=(.10 + .55*sop + .5*campana(t, .62, .1), .10 + .55*sop + .5*campana(t, .62, .1)), cejas=((.018*ins + .016*adm + .014*ri, 14 - 26*ins - 12*adm - 26*ri),)*2, pup=1 + .20*adm, mira=(0, -10*adm + 10*sop),
              pies=dict(D=pie(.10, .06*math.sin(math.pi*lim((t - 3.24)/.16)) + .05*math.sin(math.pi*lim((t - 3.74)/.2)), .14 + .46*lim(est), 0, 16), I=pie(-.10, 0, -.12, 26*lim(est), -22)), aplasta=1 + .035*ins - .02*sop + .02*ja, coronap=(0, .05*campana(t, 1.72, .08) + .025*ja, 0), cola=dict(sube=8*ins, lado=8*s0*(adm + .3), onda=6, fase=t/2.4), viento=.4,
              pajes=dict(A=paje(mira=(8*s0, 6 + 24*pulso(t, 2.2, 2.6, 3.3, 3.45)), boca=8*adm, cierra=campana(t, 3.42, .14), salta=.08*campana(t, 3.42, .08) + .05*ja, ladea=6*s0*adm), B=paje(mira=(-8*s0, 6 + 28*pulso(t, 2.2, 2.6, 3.3, 3.45)), boca=14*adm + 10*ri, cierra=campana(t, 3.42, .16), salta=.10*campana(t, 3.42, .08) + .06*ja, aplasta=1 + .06*ins, ladea=-6*s0*adm)), fx=fx)
def vapor_in(t, t0, dura, c):
    """Aire que entra por la nariz: nubecitas que vienen de afuera y se achican."""
    out = {}
    for i in range(4):
        u = ((t - t0)/dura*1.6 + i/4) % 1.0; a = i*1.7
        if t0 < t < t0 + dura: out[f'FxVapor{i}'] = dict(p=np.asarray(c, float) + V(.35*math.sin(a), .30*math.cos(a), .75)*(1 - u)**1.4 + V(0, .02, .04), g=(0, 60*i, 90*u), s=.8*math.sin(math.pi*u)**.8*(1 - .5*u))
    return out

T_MAR = 4.2
def p_marea(t):
    """Rema el pantano: da vuelta el remo, lo clava en el suelo y rema como si fuera agua. Con la segunda remada se levanta una ola de barro
    con cresta de corona y ojos rojos que se lleva todo por delante. Los sapos reman también, con las manos."""
    re = pulso(t, .10, .42, 2.05, 2.40); al = K(t, (.10, 30), (.46, 54), (.92, -46, 's'), (1.18, -30), (1.34, 56), (1.82, -52, 'a'), (2.05, -58), (2.4, -40)); lv = campana(t, 1.14, .20) + pulso(t, 1.98, 2.10, 2.4, 2.6)*.7; tr1, tr2 = pulso(t, .46, .60, .84, .96), pulso(t, 1.36, 1.52, 1.76, 1.90); go = pulso(t, 2.10, 2.40, 3.40, 3.80); b = K(t, (.10, 0), (.46, 1), (.92, -1, 's'), (1.34, 1.1), (1.82, -1.2, 's'), (2.3, 0))
    M = rx(rad(-al)) @ rz(math.pi); d = M @ Y; H_ = V(.66, 1.06 + .26*lv, .30 + .10*b); L = lugar('cuerpo', tuple(H_ + d*.36), M); LV = lugar('mundo', (.92, .965, .40), (0, -12, -4))
    CE = L if .42 < t < 2.05 else cadena(t, CETRO_GUARDIA, (.06, .42, L), (2.05, 2.36, LV), (3.66, 4.05, CETRO_GUARDIA)); jarra = mano((-.52, .80, .20), 'pecho', palma(-1, (.75, -.25, .6), (.55, .1, -.7)), codo=(1, -.1, -.8))
    zo = K(t, (1.44, .95), (1.85, 1.25), (3.05, 4.20, 'l'), (3.30, 4.6)); ho = K(t, (1.44, .0), (1.86, .80, 's'), (2.25, 1.42), (2.95, 1.50), (3.30, .02, 'a')); an = K(t, (1.44, .3), (1.86, .85), (2.3, 1.18), (3.0, 1.22), (3.30, .9))
    def fx(e):
        if PARA_JUEGO: return {}
        o = {}; bl = e.pos['Cetro'] + e.W['Cetro'] @ (Y*.98)
        ch = pulso(t, .44, .60, 1.98, 2.25)
        if ch > .01: o['FxCharco'] = dict(p=V(.74, .002, .40), g=(0, 0, 0), s=np.array([.42*ch, 1, .95*ch]))
        if 1.44 < t < 3.30: o['FxOla'] = dict(p=V(0, 0, zo), g=(0, 0, 0), s=np.array([an, max(.01, ho), an*.95]))
        o.update(salpica(t, .55, V(.74, .05, .95), 0, 6, 2.0, .8, 1, tam=1.1) if t < 1.30 else salpica(t, 1.48, V(.74, .05, .95), 0, 6, 2.8, 1.0, 2, tam=1.3) if t < 2.35 else salpica(t, 3.10, V(0, .25, 4.5), 0, 12, 3.2, 2.2, 5, tam=1.5))
        if 1.60 < t < 3.25:
            for i in range(6): u = (t*2.6 + i/6) % 1.0; s = (-1)**i; o[f'FxRoca{i}'] = dict(p=V(s*(1.05*an + .45*u), .12 + 1.2*u*(1 - u), zo + .2 - .5*u - .1*(i % 3)), g=(300*u, 60*i, 0), s=.75*math.sin(math.pi*min(1, u + .08))*lim((t - 1.6)*5))
            for i in range(8): u = (t*2.0 + i/8) % 1.0; o[f'FxPolvo{i}'] = dict(p=V((i/7 - .5)*2.4*an, .08, zo - .55 - .8*u), s=1.2*math.sin(math.pi*min(1, u + .1))*lim((t - 1.6)*5)*(1 - u*.4))
        for i in range(5):
            u = ((t - .6)*1.8 + i*.37) % 1.0; a = i*2.4
            if .6 < t < 1.95: o[f'FxBurbuja{i}'] = dict(p=V(.74 + math.sin(a)*.26, -.05 + .10*u, .40 + math.cos(a)*.65), s=(.5 + 1.1*u)*(u < .92)*ch)
        o.update(marca(t, .50, 2.15, V(0, .014, 2.80), 1.05)); o.update(estrella(t, 2.20, V(0, .8, 2.70), 0, 1.9, .26)(e) if callable(estrella(t, 2.20, V(0, .8, 2.70), 0, 1.9, .26)) else estrella(t, 2.20, V(0, .8, 2.70), 0, 1.9, .26)); return o
    rem = math.sin(math.radians(al*1.6)); br = lambda q: ((.55, -.25 + .35*q, .75*q + .2), (-.55, -.25 + .35*q, .75*q + .2)); w = pulso(t, .30, .50, 2.0, 2.3)
    return g_(cetro=CE, manos=dict(D=cadena(t, toma(.26, -10, codo=(1, -.2, -.3)), (.06, .40, toma(-.16, 160, codo=(1, -.2, -.5), dado=True)), (2.05, 2.36, toma(.02, -38)), (3.66, 4.05, toma(.26, -10, codo=(1, -.2, -.3)))), I=cadena(t, toma(-.30, 20, codo=(1, -.5, -.3)), (.06, .40, toma(-.66, 200, codo=(1, -.2, -.1), dado=True)), (2.02, 2.34, jarra), (3.66, 4.05, toma(-.30, 20, codo=(1, -.5, -.3))))), dedos=dict(D=PUNO, I=dedos(PUNO, SUELTA, go)),
              cad=(.04*re, -.07 - .05*(tr1 + tr2), .06*b*re), cadg=(6 + 11*b*re, -8*(1 - re) + 8*b*re, -4*re), pecho=(6 + 13*b*re - 6*go, 8*(1 - re) + 14*b*re + 6*re, -5*re), cuello=(4 - 5*b*re, 0, 0), cab=(-6 - 17*b*re - 4*go, -14*re, 3*re), hombros=((0, .04*re, 0), (0, .06*re, .04*re)), boca=9 + 18*(tr1 + tr2) + 5*go, ceno=(22 - 8*go, 22 - 8*go), cejas=((-.012 + .012*go, 22 - 18*go),)*2, mira=(-6*re, 0), papada=.5*(tr1 + tr2), parp=(.08 + .16*go, .08 + .16*go),
              pies=dict(D=pie(.12, 0, .20*re + .14*(1 - re), 12*max(0, -b)*re, 16), I=pie(-.12, 0, -.20*re - .12*(1 - re), 18*max(0, b)*re, -22)), aplasta=1 - .035*(tr1 + tr2) + .01*go, coronag=(0, 0, -5*b*re), cola=dict(lado=-14*b*re, sube=3, onda=6, fase=t/2.1), viento=.6 + 1.2*tr2, girar=(0, 0, 0),
              pajes=dict(A=paje(alza=1 - w, brazos=br(rem), inclina=12*rem*w, mira=(0, 8), boca=8*w), B=paje(alza=1 - w, brazos=br(rem), inclina=14*rem*w, mira=(0, 8), boca=12*w, cierra=(tr1 + tr2)*.99 if tr1 + tr2 > .6 else 0)), colaf=1 - .55*w, fx=fx)

T_LLU = 4.9; LLU_T = [1.50 + .24*i for i in range(6)]; LLU_P = [V(-.55, 0, 1.95), V(.50, 0, 2.45), V(-.10, 0, 3.05), V(.85, 0, 3.30), V(-.95, 0, 2.85), V(.05, 0, 2.30)]
def p_lluvia_sapos(t):
    """Decreto real: ¡que lluevan sapos! Levanta el remo, ruge al cielo, y caen sapos de barro uno tras otro donde avisa la marca. Hacen splat,
    croan, saltan y se deshacen. El último le cae a él en la corona. Los dos se miran."""
    al = pulso(t, .08, .46, 1.10, 1.42); ru = pulso(t, .46, .58, 1.02, 1.22); T7 = 3.10; dir_ = pulso(t, 1.36, 1.60, 2.85, 3.05); gol = campana(t, T7 + .03, .09); alza = pulso(t, 3.42, 3.62, 3.98, 4.10); sac = math.sin(TAU*5*(t - 4.08))*pulso(t, 4.08, 4.12, 4.34, 4.44); toca = pulso(t, .15, .32, 1.15, 1.35); lat = sum(campana(t, a, .07) for a in LLU_T)
    LU = lugar('pecho', (.70, 1.70, .20), (-10, 0, -10)); abre_ = mano((-.86, 1.76, .16), 'pecho', palma(-1, (-.4, .9, .1), (.3, .2, .95)), codo=(1, 0, -.2)); guia = mano((-.74, 1.30 + .10*lat, .56), 'cuerpo', palma(-1, (-.1, .4, .9), (.2, -.9, .3)), codo=(1, -.3, -.4)); LG = lugar('pecho', (.84, 1.12, .34), (4, 0, -14))
    def fx(e):
        o = {}; top = e.pos['Corona'] + e.W['Corona'] @ V(0, .24, 0)
        for i in range(7):
            ult = i == 6; a = T7 if ult else LLU_T[i]; C_ = top if ult else LLU_P[i]; u = t - a; k = 1.55 if not ult else 1.15
            if not ult and not PARA_JUEGO: q = lim((t - a + .85)/.22)*(1 - lim((t - a)/.12)); o.update({f'FxMira{i}': dict(p=C_ + V(0, .012, 0), g=(0, 40*i, 0), s=max(.002, 1.35*q))} if q > 0 else {})
            if PARA_JUEGO and not ult: continue
            fin = 1.10 if ult else 1.15
            if -.36 < u < fin:
                if u < 0: p = C_ + V(0, 5.2*(1 - (1 + u/.36)**1.6), 0); s = k*np.array([.86, 1.25, .86]); g = (0, 30*(i % 3 - 1), 0)
                else:
                    ap = K(u, (0, .30), (.10, 1.25, 'd'), (.20, .88), (.30, 1.0)); h1 = lim((u - .48)/.34); dd = uni(V((-1)**i*.8, 0, .5 + .3*(i % 2))); p = C_ + V(0, 0, 0); g = (0, 30*(i % 3 - 1) + math.degrees(math.atan2(dd[0], dd[2]))*sube(u, .34, .48)*(not ult), 0)
                    if ult:
                        vo = lim((t - 4.16)/.42); s = k*np.array([1/math.sqrt(ap), ap, 1/math.sqrt(ap)])*(1 - .9*sube(vo, .7, 1)); p = p + V(-1.7*vo, 1.5*vo - 3.4*vo*vo, .5*vo)
                    else: s = k*np.array([1/math.sqrt(ap), ap, 1/math.sqrt(ap)])*(1 + .08*math.sin(u*30)*(u < .4)); p = p + dd*.62*h1 + V(0, .55*4*h1*(1 - h1), 0); m_ = sube(u, .84, fin); s = s*np.array([1 + .5*m_, 1 - .96*m_, 1 + .5*m_])*(1 if m_ < 1 else 0)
                o[f'FxSapito{i}'] = dict(p=p, g=g, s=np.maximum(.003, s))
        for j, a in enumerate(LLU_T):          # cada caída salpica con dos goterones, un terrón y polvo
            u = t - a
            if 0 <= u < .55 and not PARA_JUEGO:
                for q in range(2): an = 2.1*j + math.pi*q; p = LLU_P[j] + V(math.sin(an)*1.5*u, 3.0*u - 6.0*u*u, math.cos(an)*1.5*u); o[f'FxBarro{(2*j + q) % 12}'] = dict(p=p + V(0, .05, 0), g=(200*u, 0, 90*q), s=1.35*lim((.55 - u)*7))
                o[f'FxPolvo{j}'] = dict(p=LLU_P[j] + V(.30*(-1)**j, .07 + .1*u, -.15), s=1.0*math.sin(math.pi*min(1, u/.55 + .15)))
                o[f'FxRoca{j}'] = dict(p=LLU_P[j] + V(-.9*u*(-1)**j, 2.6*u - 5.4*u*u + .06, .8*u), g=(300*u, 0, 200*u), s=.7*lim((.55 - u)*7))
                if u < .24: o.update(estrella(t, a, LLU_P[j] + V(0, .25, .05), j % 3, 1.15, .20)(e) if callable(estrella(t, a, LLU_P[j], j % 3, 1.15, .20)) else estrella(t, a, LLU_P[j] + V(0, .25, .05), j % 3, 1.15, .20))
        o.update(notas(t, .30, .9, (.0, .95, -2.0), (.25, .75, .35), .22, 3)); f_ = ecos(t, .56, V(.02, 2.25, .24), V(0, .94, .40), 3, .16, .95, 1.9, .50); o.update(f_)          # salen de donde estaba la boca al rugir: si la siguen, los anillos saltan cuando baja la cabeza
        if 3.46 < t < 4.0: o['FxSudor0'] = dict(p=e.pos['Cabeza'] + e.W['Cabeza'] @ V(.42, .52 - .20*lim((t - 3.46)/.5), .30), s=1.5*math.sin(math.pi*lim((t - 3.46)/.54)))
        return o
    return g_(cetro=cadena(t, CETRO_GUARDIA, (.04, .44, LU), (1.12, 1.44, LG), (4.38, 4.75, CETRO_GUARDIA)), manos=dict(D=cadena(t, toma(.26, -10, codo=(1, -.2, -.3)), (.04, .40, toma(-.10, -26, codo=(1, 0, -.2))), (4.38, 4.75, toma(.26, -10, codo=(1, -.2, -.3)))), I=cadena(t, toma(-.30, 20, codo=(1, -.5, -.3)), (.08, .46, abre_), (1.14, 1.50, guia), (2.95, 3.15, PANZA_I), (4.38, 4.75, toma(-.30, 20, codo=(1, -.5, -.3))))), dedos=dict(D=PUNO, I=dedos(dedos(PUNO, ABIERTA, pulso(t, .15, .40, 2.9, 3.1)), SUELTA, pulso(t, 2.95, 3.15, 4.3, 4.5))),
              hombros=((0, .07*al, 0), (0, .05*al, 0)), cad=(0, -.07 + .06*al - .04*gol, 0), cadg=(6 - 12*al, -8 + 6*dir_, 0), pecho=(6 - 16*al + 2*lat, 8 + 6*dir_, 0), cuello=(4 - 14*al, 0, 0), cab=(-6 - 24*al - 2*dir_ + 14*gol - 13*alza, 24*sac, 6*alza + 6*sac), mira=(0, -6*al - 26*alza - 12*pulso(t, 3.2, 3.3, 3.42, 3.6)), boca=9 + 36*ru + 5*dir_ + 7*lat - 5*pulso(t, 3.1, 3.2, 4.0, 4.1), lengua=.6*ru, papada=1.0*ru + .2*lat,
              ceno=(20 - 20*alza, 20 - 20*alza), cejas=((-.008 + .022*alza, 20 - 24*alza), (-.008 + .010*alza, 20 - 10*alza)), abre=1 + .06*alza, parp=(.10 + .85*campana(t, T7 + .06, .10) + parpadea(t, 3.72), .10 + .85*campana(t, T7 + .06, .10) + parpadea(t, 3.72)), aplasta=1 + .02*al - .05*gol, coronap=(0, -.03*pulso(t, T7, T7 + .05, 4.1, 4.2), 0), coronag=(6*pulso(t, T7, T7 + .05, 4.1, 4.2), 0, 8*pulso(t, T7, T7 + .05, 4.1, 4.2) + 12*sac), pies=dict(D=pie(.10, 0, .14, 0, 16), I=pie(-.10, 0, -.12, 0, -22)),
              cola=dict(sube=10*al, lado=8*math.sin(TAU*1.0*t)*(1 - alza), onda=6, fase=t/2.4), viento=.5 + .8*ru, caracola=None if toca < .02 else [(1 - toca, TC.CARACOLA_REPOSO), (toca, TC.CARACOLA_TOCA)], pajes=dict(A=paje(alza=1 - toca, brazos=((.20, .55, .80), (-.35, .25, .75)), mira=(0, 24*toca + 20*alza), aplasta=1 + .05*toca*abs(math.sin(t*14)), inclina=-8*toca, salta=.03*lat, boca=14*alza), B=paje(mira=(-14*dir_, 24*al + 24*alza), boca=16*alza + 10*dir_, salta=.03*lat, cierra=campana(t, T7 + .05, .12))), fx=fx)


# ------------------------------------------------------------------------------ los de siempre, mejorados
T_REM2 = 1.95
def p_remazo2(t):
    """Remazo: ahora salta de verdad. Se agacha, sube con el remo atrás de la corona y cae con todo el peso: el piso se parte."""
    ag = pulso(t, .02, .20, .24, .36); u = lim((t - .29)/.45); sa = .50*4*u*(1 - u); su = K(t, (0, 0), (.12, -.12), (.46, 1, 'd'), (.60, 1.06), (.745, 0, 'a')); go = K(t, (.62, 0), (.76, 1, 'a'), (.86, .96), (1.28, 1), (1.72, 0)); reb = campana(t, .82, .07); T1 = .755; aire = lim(sa/.12); enc = pulso(t, .34, .46, .56, .72)
    L = cadena(t, CETRO_GUARDIA, (.04, .44, lugar('pecho', (.20, 1.98, .02), (-34, 0, -20))), (.62, .76, lugar('cuerpo', (.06, .80, .98), (124, 0, 0))), (1.30, 1.72, CETRO_GUARDIA)); imp = V(.05, .03, 1.96)
    return g_(cetro=L, manos=dict(D=toma(.16, -10, codo=(1, -.1, .1)), I=toma(-.22, 14, codo=(1, -.1, .1))), raiz=(0, sa, .20*sube(t, .30, .72)*(1 - sube(t, 1.30, 1.66))), cad=(0, -.07 - .16*ag + .06*su - .08*go, -.05*su + .06*go), cadg=(6 + 8*ag - 14*su + 18*go, -8 + 8*go, 0), pecho=(6 + 8*ag - 18*su + 26*go, 8 - 6*go, 0), cuello=(4 - 6*su - 4*go, 0, 0), cab=(-6 - 10*ag - 4*su - 40*go, 0, 0),
              hombros=((0, .08*su, 0), (0, .08*su, 0)), boca=9 + 24*lim(su) + 14*go - 4*ag, ceno=(24, 24), parp=(.08 + .5*campana(t, .78, .1),)*2, papada=.4*su + .7*reb, aplasta=1 - .05*ag + .05*su - .09*reb, pies=dict(D=pie(.10, sa*1.0 + .12*enc, .14 + .20*sube(t, .30, .72)*(1 - sube(t, 1.48, 1.68)) - .12*enc, 34*enc, 16), I=pie(-.10, sa*1.0 + .06*enc + .05*math.sin(math.pi*lim((t - 1.30)/.2)), -.12 + .20*sube(t, .30, .72)*(1 - sube(t, 1.30, 1.50)) - .20*enc, 46*enc + 12*go*(1 - enc), -22)),
              coronap=(0, .10*campana(t, .60, .09) + .07*reb, 0), coronag=(6*go, 0, 9*reb), cola=dict(sube=14*su - 6*go, lado=0, onda=4, fase=t/1.95), viento=.4 + 1.4*aire + 2*go, colaf=1 - .5*aire, pajes=dict(A=paje(mira=(0, 24*su), salta=.18*math.sin(math.pi*lim((t - .77)/.32)), boca=12*go, cierra=campana(t, .85, .15)), B=paje(mira=(0, 24*su), salta=.24*math.sin(math.pi*lim((t - .79)/.38)), boca=14*go, cierra=campana(t, .87, .17))),
              fx={} if PARA_JUEGO else junta(polvo(t, .29, V(0, .03, 0), 0, 6, .55, .9, .42) if t < .74 else polvo(t, T1, imp, 0, 8, 1.0, 1.5, .60), onda(t, T1, V(.05, .02, 1.85), 2.1, .5), salpica(t, T1, imp, 0, 8, 3.0, 1.5, 1), grieta(t, T1, V(.05, .012, 1.96), 1.35, 1.10, 15), rocas(t, T1, imp, 6, 0, 4.4, 1.9, 1.05, .85, 2), chispas(t, T1, imp + V(0, .15, 0), 8, 0, 2.6, .45, 1.2, .9), estrella(t, T1, imp + V(0, .25, .05), 0, 2.1, .26),
                       (lambda e: {'FxTajo0': dict(p=V(.10, 1.05, .60), g=ry(rad(4)) @ rz(rad(90)) @ ry(rad(-20 + 46*lim((t - .66)/.12))), s=1.5*lim((t - .655)*20)*lim((.92 - t)*9))}) if .655 < t < .92 else {}))

T_MOR2 = 2.1
def p_mordida2(t):
    """Mordida: clac, clac, ¡CLAC! Tres tarascones avanzando, cada uno más grande; al tercero agarra, sacude y lo revolea."""
    B1, B2, B3 = GOLPES['Mordida']; ab = K(t, (0, 0), (.17, .62, 'd'), (.24, .62), (B1, -.12, 'a'), (.44, .78, 'd'), (.50, .78), (B2, -.12, 'a'), (.64, .0), (.80, 1.0, 'd'), (.85, 1.0), (B3, -.10, 'a'), (1.42, -.10), (1.52, .75, 'd'), (1.72, 0)); av = K(t, (.18, 0), (B1, .22, 'a'), (.44, .24), (B2, .52, 'a'), (.80, .50), (B3, 1, 'a'), (1.52, .95), (1.95, 0))
    pr = pulso(t, .04, .16, .22, .28)*.45 + pulso(t, .34, .44, .48, .54)*.5 + pulso(t, .64, .80, .84, .91)*1.0; mu = campana(t, B1 + .02, .06)*.55 + campana(t, B2 + .02, .06)*.7 + pulso(t, .87, B3, 1.36, 1.50); sac = pulso(t, .98, 1.03, 1.30, 1.40)*math.sin(TAU*4.4*(t - .98)); rev = pulso(t, 1.40, 1.52, 1.62, 1.82); la = .5*pulso(t, .10, .26, .36, .46) - .5*pulso(t, .40, .54, .64, .76)
    def fx(e):
        C1, C2, C3 = V(.09, 1.00, 1.74), V(-.20, .95, 2.04), V(-.12, .74, 2.50)          # dónde está la boca en cada clac (medido)
        o = dientes(t, .17, B1, C1, (0, 10, 10), .66, .44) if t < .40 else dientes(t, .43, B2, C2, (0, -10, -10), .84, .46) if t < .74 else dientes(t, .76, B3, C3, (0, 0, 0), 1.18, .38)
        o.update(junta(estrella(t, B1, C1 + V(0, 0, .12), 1, 1.0, .16) if t < .5 else estrella(t, B2, C2 + V(0, 0, .12), 2, 1.3, .18) if t < .8 else estrella(t, B3, C3 + V(0, 0, .14), 0, 2.5, .30, vuelta=40), chispas(t, B3, C3, 8, 0, 2.4, .42, 1.1, .7), polvo(t, B1, V(.35, .03, .55), 0, 3, .3, .7, .35) if t < .56 else polvo(t, B2, V(-.35, .03, .70), 0, 3, .3, .7, .35) if t < .91 else polvo(t, B3, V(.35, .03, .95), 0, 6, .55, 1.0, .5))(e)); return o
    pasoD = math.sin(math.pi*lim((t - .20)/.10)) + math.sin(math.pi*lim((t - .82)/.10)) + math.sin(math.pi*lim((t - 1.60)/.16)); pasoI = math.sin(math.pi*lim((t - .46)/.10)) + math.sin(math.pi*lim((t - 1.78)/.16))
    zD = .14 + K(t, (.20, 0), (.30, .34), (.82, .34), (.92, .82), (1.60, .82), (1.76, 0)); zI = -.12 + K(t, (.46, 0), (.56, .44), (1.78, .44), (1.94, 0))
    return g_(raiz=(0, 0, .74*av), boca=9*(1 - min(1, pr*1.6)) + 48*max(0, ab) - 5*(ab < 0), cab=(-6 - 18*pr - 34*mu - 6*rev, 22*sac + 9*la, -11*sac + 8*la), cuello=(4 - 18*pr + 12*mu - 14*rev, 9*sac, 0), pecho=(6 - 12*pr + 16*mu - 10*rev, 8 - 6*av + 6*la, 0), cadg=(6 - 8*pr + 12*mu - 4*rev, -8, 0), cad=(0, -.07 - .03*pr - .02*mu, -.06*pr), cabp=(0, 0, .12*mu),
              pies=dict(D=pie(.10, .09*pasoD, zD, 0, 16), I=pie(-.10, .08*pasoI, zI, 14*lim(av*(t < 1.7)), -22)), ceno=(26, 26), cejas=((-.016, 26),)*2, parp=(.04 + .45*(campana(t, B1 + .02, .05) + campana(t, B2 + .02, .05) + campana(t, B3 + .02, .07)) + .10*av,)*2, mira=(0, 6*av), papada=.9*max(0, ab), aplasta=1 - .035*campana(t, B1 + .02, .05) - .04*campana(t, B2 + .02, .05) - .06*campana(t, B3 + .02, .06),
              coronap=(0, .04*campana(t, B1 + .06, .06) + .05*campana(t, B2 + .06, .06) + .10*campana(t, B3 + .07, .08), 0), coronag=(-6*rev, 0, 10*sac), cetro=cadena(t, CETRO_GUARDIA, (.03, .20, lugar('pecho', (.30, 1.00, .56), (12, 0, -62))), (1.72, 2.05, CETRO_GUARDIA)), manos=dict(D=toma(.20, -10, codo=(1, -.1, -.5)), I=toma(-.24, 20, codo=(1, -.4, -.4))), cola=dict(sube=6 + 14*pr, lado=16*sac, onda=6, fase=t/2.1), viento=.4 + 2*av,
              colaf=1 - .35*lim(av), pajes=dict(A=paje(mira=(0, 10), ladea=8*sac, temblor=.5*av, salta=.05*mu), B=paje(mira=(0, 10), ladea=-10*sac, boca=14*mu, salta=.06*mu)), fx={} if PARA_JUEGO else fx)

def p_coletazo2(t):
    """Coletazo: la misma vuelta entera, pero ahora barre un anillo de barro, terrones y viento a todo su alrededor."""
    P = TC.p_coletazo(t); f0 = P['fx']; g = P['girar'][1]
    if PARA_JUEGO: return P
    def anillo(e):
        o = {}; k = lim((t - .56)*12)*lim((1.22 - t)*7); q = e.pos['Cola7'] if 'Cola7' in e.pos else V(0, .5, -2)
        if k > .01: o['FxTajo1'] = dict(p=V(0, .62, 0), g=(0, g + 180 + 62, 0), s=2.65*k); o['FxTajo0'] = dict(p=V(0, 1.02, 0), g=(8, g + 180 + 118, 0), s=2.15*k)
        for i in range(12):          # barro que sale despedido de la punta de la cola, cada pedazo en su momento
            a0 = .60 + .045*i; u = t - a0
            if 0 <= u < .60: gg = K(a0, (.50, 42), (1.14, -362, 's')); a = rad(gg + 180); d = V(math.sin(a), 0, math.cos(a)); la = V(-d[2], 0, d[0]); p = d*(1.75 + 2.4*u) + la*1.1*u + V(0, .55 + 1.9*u - 5.2*u*u, 0); o[f'FxBarro{i}'] = dict(p=np.maximum(p, V(-99, .05, -99)), g=(300*u, 40*i, 200*u), s=1.35*(.8 + .25*(i % 3))*lim((.60 - u)*7))
        for i in range(6):
            a0 = .64 + .08*i; u = t - a0
            if 0 <= u < .62: gg = K(a0, (.50, 42), (1.14, -362, 's')); a = rad(gg + 172); d = V(math.sin(a), 0, math.cos(a)); p = d*(1.9 + 1.7*u) + V(0, .10 + 3.0*u - 6.4*u*u, 0); o[f'FxRoca{i}'] = dict(p=np.maximum(p, V(-99, .05, -99)), g=(260*u, 60*i, 180*u), s=.85*lim((.62 - u)*7))
        return o
    P['fx'] = junta(f0, anillo, onda(t, .74, V(0, .025, 0), 3.0, .55), estrella(t, .76, V(1.9, .85, .6), 0, 1.7, .24), estrella(t, .88, V(-1.4, .85, 1.5), 1, 1.7, .24)); P['boca'] = 9 + 28*pulso(t, .50, .60, 1.05, 1.22); return P

def p_fauces2(t):
    """Fauces de barro: ahora saltan. Las quijadas revientan el charco como un cocodrilo que caza, se cierran en el aire y vuelven a hundirse."""
    P = TC.p_fauces(t); f0 = P['fx']; E = 1.72
    if PARA_JUEGO: return P
    def fx(e):
        o = f0(e); ch = K(t, (1.15, .0), (1.75, 1.0, 'd'), (3.05, 1.0), (3.65, 0, 's')); o.update(marca(t, .55, 2.0, FAU + V(0, .012, 0), 1.45))
        if 1.15 < t < 3.65: o['FxCharco'] = dict(p=FAU, g=(0, 40*t, 0), s=np.array([1.62*ch, 1, 1.62*ch]))
        if 1.62 < t < 3.30:
            y = K(t, (1.62, -1.15), (1.80, -.55), (2.10, .78, 'd'), (2.20, .72), (2.44, -.03, 'a'), (2.50, .06, 'd'), (2.58, -.03), (2.72, -.03), (3.25, -1.60, 'a')); cc = K(t, (1.62, .22), (1.95, .0), (2.02, -.03), (2.14, 1, 'a'), (2.32, .82), (2.46, 1, 'a'), (2.60, .80), (2.72, 1, 'a'), (3.30, 1)); tb = .025*temb(t, 15)*(t > 2.4)
            for nm, sg in (('FxFauceA', -1), ('FxFauceB', 1)): o[nm] = dict(p=FAU + V(tb, y, 0), g=(sg*84*cc, 0, 0), s=E)
        o.update(grieta(t, 1.72, FAU + V(0, .010, 0), 2.0, 1.9, 30)); o.update(rocas(t, 1.74, FAU, 6, 0, 5.4, 2.4, 1.2, 1.0, 3)); o.update(salpica(t, 1.74, FAU, 0, 6, 3.6, 1.6, 2, tam=1.5) if t < 2.44 else salpica(t, 2.45, FAU, 0, 6, 2.6, 1.7, 4, tam=1.4))
        o.update(estrella(t, 2.14, FAU + V(0, 2.05, .1), 0, 2.8, .28)); o.update(onda(t, 2.45, FAU + V(0, .03, 0), 2.3, .5) if t > 2.3 else {}); o.update(polvo(t, 2.45, FAU + V(0, .04, 0), 0, 8, 1.3, 1.3, .55) if t > 2.3 else {}); return o
    P['fx'] = fx; P['pajes']['B'] = dict(P['pajes']['B'], salta=P['pajes']['B'].get('salta', 0) + .12*campana(t, 2.48, .09)); return P

def p_ira2(t):
    """Rabieta: cada patada quiebra el piso y el rugido se ve: anillos que salen de la boca y levantan todo."""
    P = TC.p_ira(t); f0 = P['fx']
    if PARA_JUEGO: return P
    P['fx'] = junta(f0, ecos(t, 1.66, V(-.04, 1.38, 1.53), V(0, .16, 1), 3, .24, 1.35, 2.4, .62), rocas(t, .42, V(.45, .03, .25), 3, 0, 2.4, 1.0, .55, .5) if t < .73 else rocas(t, .74, V(-.45, .03, .0), 3, 0, 2.4, 1.0, .55, .5, 1) if t < 1.05 else rocas(t, 1.06, V(.45, .03, .25), 6, 0, 3.8, 1.5, .85, .8, 2), grieta(t, 1.06, V(.42, .012, .28), 1.05, 1.7, 40), chispas(t, 1.68, V(0, .06, 1.0), 8, 0, 3.2, .7, 1.0, .5)); return P


# ------------------------------------------------------------------------------ la lista completa (los de siempre, mejorados, y los nuevos)
def _p(n, T, f, a=.08, b=.25): return (n, T, desde(f, p_guardia, a, b, T))
G_ = globals(); NUEVOS = [_p(n, G_[T], G_[f], *r) for n, T, f, *r in (('Tunda', 'T_TUN', 'p_tunda', .04), ('Sapazo', 'T_SAP', 'p_sapazo', .05), ('Giro_muerte', 'T_GIR', 'p_giro_muerte', .05), ('Panzazo', 'T_PAN', 'p_panzazo', .05), ('Corona_pesada', 'T_CPE', 'p_corona_pesada', .05), ('Luciernagas', 'T_LUC', 'p_luciernagas', .05), ('Burbuja', 'T_BUR', 'p_burbuja', .05), ('Marea', 'T_MAR', 'p_marea', .05), ('Lluvia_sapos', 'T_LLU', 'p_lluvia_sapos', .05)) if f in G_]
MEJORES = {n: _p(n, G_[T], G_[f], *r) for n, T, f, *r in (('Remazo', 'T_REM2', 'p_remazo2', .06, .22), ('Mordida', 'T_MOR2', 'p_mordida2', .05, .22), ('Coletazo', 'T_COL', 'p_coletazo2'), ('Fauces', 'T_FAU', 'p_fauces2'), ('Ira', 'T_IRA', 'p_ira2', .10)) if f in G_}
CLIPS = []
for _c in TC.CLIPS:
    CLIPS.append(MEJORES.get(_c[0], _c))
    if _c[0] == 'Ira': CLIPS += NUEVOS
def animar(m, solo=None, lista=None, procesos=4): TC.animar(m, solo, lista or CLIPS, procesos)
