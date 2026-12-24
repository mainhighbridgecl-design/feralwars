"""Lo que hace la Gaviota chillona: sus acciones con el motor de gaviota_actor.py.

Su tic es el cucurucho: lo lleva siempre en el ala derecha y lo usa para todo (anunciar, burlarse, gritar, bailar). Antes de un grito
toma aire, se le infla el buche y echa la cabeza atrás: el jugador lo ve venir. El cangrejito capitán también lo sabe, y se aprieta las
orejeras con las pinzas. Las gaviotas miran con un ojo, ladeando la cabeza, y zapatean el suelo para que salgan los gusanos: eso también.
"""
import math, random
import numpy as np
from prismas import *
from gaviota_actor import *
import gaviota_actor as GA

PARA_JUEGO = False          # True (gaviota_juego.py): la bandada y las ondas largas las pone el juego, no el clip

#            pieza      Hz  freno tope aire peso piso
CUELGA = [('Copete', 6.0, .26, 34, 1.6, .4, .03), ('PuntaA', 4.2, .22, 40, 2.6, 1.2, .02), ('PuntaB', 4.6, .22, 40, 2.6, 1.2, .02), ('Pito', 3.4, .20, 40, .8, 2.4, .02), ('Cabo', 2.6, .22, 44, 1.2, 2.8, .01)]

PIES = dict(D=pie(.010, 0, .020, 0, 14), I=pie(-.012, 0, -.010, 0, -18)); JUNTOS = dict(D=pie(.002, 0, 0, 0, 8), I=pie(-.002, 0, 0, 0, -8))
M_LADO = mano((.218, .292, .066), 'pecho', None, codo=(1, -.2, -.9))                 # el ala derecha con el cucurucho al costado
M_PLEGADA = mano((-.206, .290, -.070), 'pecho', None, codo=(1, .1, -.9))             # el ala izquierda plegada, las primarias hacia la cola
M_GRITA = mano((.080, .468, .262), 'pecho', None, codo=(1, -.4, -.5))                # el ala derecha estirada: sostiene el cucurucho con las primarias
M_JARRA = mano((-.200, .330, .040), 'pecho', None, codo=(1, .5, -.3))                # el ala izquierda en jarra, en la cadera
ALAS = dict(D=M_LADO, I=M_PLEGADA)
MEGA_LADO = lugar('D', (0, 0, 0), (34, 0, 6))                                       # prep() lo corrige con el agarre del modelo
MEGA_BOCA = lugar('cabeza', (0, .560, .506), (2, 0, 0))                             # justo delante del pico
MEGA_ARRIBA = lugar('cabeza', (0, .700, .470), (-38, 0, 0))                         # apuntando al cielo
AGARRE = dict(D=(6, 26, 0), I=(0, 0, 0)); SOSTIENE = dict(D=(18, 48, 0), I=(0, 0, 0))
QUIETA = con(pies=PIES, manos=ALAS, cad=(.004, -.006, 0), cadg=(0, -6, 2), pecho=(-2, 6, -3), cab=(2, -6, 4), alas=AGARRE, boca=3, ceno=(4, 4))
def q_(b=None, **k): return con(QUIETA if b is None else b, **k)
def resp(t, T=2.4, f=0.0): return .5 - .5*math.cos(TAU*(t/T + f))
def parpadea(t, *cuando): return max([campana(t, c, .085) for c in cuando] + [0.0])
def temb(t, f=17, a=1.0): return a*math.sin(TAU*f*t)
def mezcla_alas(a, b, w): return {l: tuple(np.asarray(a[l], float)*(1 - w) + np.asarray(b[l], float)*w) for l in 'DI'}
def mega(t, *pasos): return cadena(t, MEGA_LADO, *pasos)
def pulsos(t, *P):
    """Gritos cortos: (inicio, duración, alto)."""
    return max([a*math.sin(math.pi*lim((t - c)/d))**.6 for c, d, a in P] + [0.0])
def ala_abierta(g, alto=.420, z=-.020, codo=(1, .6, -.3)): return mano((g*.320, alto, z), 'pecho', None, codo=codo)

def prep(m):
    g = m.mega_lugar; MEGA_LADO['p'] = g['p']; QUIETA['mega'] = MEGA_LADO


# ------------------------------------------------------------------------------ efectos
def ondas(t, t0, dur, n=4, alcance=1.6, tam=1.0, cada=.18):
    """Las ondas del grito: salen de la boca del cucurucho una tras otra, crecen y se apagan. Devuelve una función del actor."""
    def f(e):
        out = {}; R = e.W['Megafono']; b = e.pos['Megafono'] + R @ V(0, 0, .150); d = R @ Z_
        for i in range(n):
            u = (t - t0 - i*cada)/max(.2, dur - (n - 1)*cada)
            if not 0 <= u <= 1: continue
            k = 1 - (1 - u)**1.8; s = (.22 + 1.5*k)*tam*(1 - .25*i/n); out[f'FxOnda{i}'] = dict(p=b + d*(alcance*k*.55 - .30*s*.92), g=lleva(Z_, d), s=s*(1 - suave(lim((u - .62)/.38))*.92))
        return out
    return f

def junta(*F):
    def f(e):
        o = {}
        for x in F: o.update(x(e) if callable(x) else x)
        return o
    return f

def aviso(t, t0, c=(0, 1.06, .02), dura=.9):
    u = (t - t0)/dura
    if not 0 <= u <= 1: return {}
    e = float(ks(u, (0, .2), (.12, 1.25, 'r'), (.25, 1.0), (.8, 1.0), (1, .002))); return {'FxAviso': dict(p=V(*c) + V(0, .04*math.sin(u*TAU*2), 0), g=(0, 0, 10*math.sin(u*TAU*3)), s=e)}

def plumas_sueltas(t, t0, c, n=4, dura=1.2, fuerza=1.0, semi=0):
    """Plumas que saltan y bajan meciéndose como hojas."""
    out = {}; u = t - t0
    if not 0 <= u <= dura: return out
    for i in range(n):
        a = TAU*(i/n + .17*semi) + .6; v = V(math.sin(a)*.7, 1.0 + .3*(i % 2), math.cos(a)*.5 - .2)*fuerza; caida = .45*u*u
        p = np.asarray(c, float) + v*.35*(1 - math.exp(-3*u)) - V(0, caida*.6, 0) + V(.05*math.sin(u*7 + i), 0, .04*math.cos(u*6 + i))
        p[1] = max(.02, p[1]); out[f'FxPluma{i}'] = dict(p=p, g=(30*math.sin(u*6 + i), i*80 + u*90, 40*math.sin(u*5 + i*2)), s=(1 - suave(lim((u - dura*.7)/(dura*.3))))*(.9 + .2*(i % 2)))
    return out

def zetas(t, T, c=(.10, .90, .05)):
    out = {}
    for i in range(3):
        u = (t/T + i/3) % 1.0; out[f'FxZeta{i}'] = dict(p=V(*c) + V(.10*u + .03*math.sin(u*TAU), .40*u, 0), g=(0, -20, 14*math.sin(u*TAU)), s=(.5 + .7*u)*lim(u*6)*lim((1 - u)*4))
    return out

def estrella_golpe(t, t0, c, tam=1.0): return estrella(t, t0, c, 0, tam, .24)


# ------------------------------------------------------------------------------ en calma
T_IDLE = 4.6
def p_idle(t):
    """Quieta: respira, mira con un ojo ladeando la cabeza (como las gaviotas de verdad), chasquea el pico y el capitán vigila el horizonte."""
    b = resp(t, T_IDLE/2); s = seno(t, T_IDLE)
    la = pulso(t, 1.10, 1.30, 2.10, 2.35); y = float(ks(t, (0, -6), (1.05, -6), (1.25, 22, 'd'), (2.15, 20), (2.35, -26, 'd'), (3.25, -24), (3.45, -6, 'd'), (4.6, -6)))
    cl = campana(t, 2.75, .05) + campana(t, 2.92, .05); p = parpadea(t, .55, 2.40, 4.10)
    return q_(respira=b, cad=(.004 + .004*s, -.006 + .004*b, 0), cadg=(0, -6 + y*.08, 2 + 1.5*s), pecho=(-2 - 1.5*b, 6 + y*.18, -3 - 1.5*s), cab=(2 - 3*b - 6*la, y, 4 + 26*la), cuello=(0, y*.15, 0), mira=(-y*.25 - 8*la, 6*la), parp=(p, p), boca=3 + 14*cl + 2*b,
              cejas=((.006*la, 4 - 8*la), (.004*la, 4 + 6*la)), cola=dict(lado=3*s, sube=2*b), cang=dict(mira=(-y*.6, 8*la), gira=12*seno(t, T_IDLE, .25), ladea=4*s), buche=.08*b)

T_ANU = 4.4
def p_anuncia(t):
    """Anuncia algo al muelle: levanta el cucurucho, carraspea, golpecito, y tres gritos cortos. El capitán se tapa las orejeras."""
    arr = pulso(t, .30, .62, 3.60, 4.00); ej = campana(t, .95, .10) + campana(t, 1.20, .10); g = pulsos(t, (1.75, .32, 1), (2.25, .30, .9), (2.75, .62, 1.25))
    golpe = campana(t, 1.42, .07); p = parpadea(t, .2, 1.55, 3.9) if g < .2 else .4*g
    return q_(respira=.4 + .6*pulso(t, 1.45, 1.62, 1.68, 1.75), manos=dict(D=cadena(t, M_LADO, (.30, .62, M_GRITA), (3.60, 4.00, M_LADO)), I=cadena(t, M_PLEGADA, (1.30, 1.40, mano((-.040, .440, .300), 'pecho', None, codo=(1, .2, -.6))), (1.48, 1.62, M_JARRA), (3.6, 4.0, M_PLEGADA))),
              alas=mezcla_alas(AGARRE, SOSTIENE, arr), mega=mega(t, (.30, .62, MEGA_BOCA), (3.60, 4.00, MEGA_LADO)), cab=(-2*arr - 6*ej - 4*g + 3*golpe, -4, 2), cuello=(0, 0, 0), estira=.020*g, pecho=(-2 - 2*g + 3*ej, 4, -2), cadg=(0, -4, 1),
              boca=3 + 8*ej + 34*g + 4*temb(t, 21)*g, buche=.25*ej + .2*g, parp=(p, p), ceno=(4 - 10*g, 4 - 10*g), cejas=((.010*g, -6*g), (.010*g, -6*g)), abre=1 + .06*g, aplasta=1 + .02*g,
              cang=dict(tapa=lim(g*3), susto=.4*g, mira=(0, -10*g)), viento=1.5*g, fx=junta(ondas(t, 1.75, .55, 2, .9, .6), ondas(t, 2.25, .55, 2, .9, .6), ondas(t, 2.75, .95, 3, 1.3, .8)))

T_ACI = 3.8
def p_acicala(t):
    """Se acicala: abre el ala izquierda, mete el pico entre las plumas, se le suelta una y la sopla lejos."""
    ab = pulso(t, .25, .55, 2.90, 3.30); dig = pulso(t, .60, .80, 2.30, 2.55); rasca = dig*math.sin(t*26); sop = campana(t, 2.95, .14)
    return q_(manos=dict(D=M_LADO, I=cadena(t, M_PLEGADA, (.25, .55, mano((-.300, .420, -.020), 'pecho', None, codo=(1, .6, -.3))), (2.9, 3.3, M_PLEGADA))),
              alas=dict(D=AGARRE['D'], I=(30*ab, -10*ab, 30*ab)), cab=(36*dig + 4*rasca, 58*dig, -10*dig + 6*rasca), cuello=(18*dig, 26*dig, 0), cabp=(-.030*dig, -.020*dig, -.020*dig), pecho=(-2 + 6*dig, 6 + 14*dig, -3 - 10*ab), cadg=(0, -6 + 8*dig, 2 - 4*ab),
              parp=(.55*dig + parpadea(t, .3, 3.5), .55*dig + parpadea(t, .3, 3.5)), boca=3 + 10*dig*abs(math.sin(t*13)) + 18*sop, mira=(30*dig, -20*dig), cang=dict(mira=(40*dig, -10*dig), gira=-20*dig, ladea=8*rasca), fx=plumas_sueltas(t, 2.40, V(-.20, .40, .05), 1, 1.3, .7, 2))

T_PIS = 3.6
def p_pisotea(t):
    """El zapateo de las gaviotas: pisotea rápido para que suban los gusanos, mira el suelo, pica, saca uno y se lo traga de un viaje."""
    z = pulso(t, .15, .30, 1.55, 1.70); paso = math.sin(t*TAU*5.5)*z; mira = pulso(t, .10, .40, 2.10, 2.40); pica = campana(t, 1.92, .14); saca = pulso(t, 2.00, 2.10, 2.55, 2.70); trago = pulso(t, 2.55, 2.75, 2.95, 3.25)
    gu = {}
    if 1.95 < t < 2.70: q = V(0, .02 + .30*sube(t, 2.05, 2.40), .30 - .06*sube(t, 2.05, 2.40)); gu = {'FxGusano': dict(p=q + V(.01*math.sin(t*30), 0, 0), g=(70 - 60*sube(t, 2.05, 2.4), 0, 20*math.sin(t*25)), s=1.0)}
    return q_(pies=dict(D=pie(.010, .016*max(0, paso), .020, 10*max(0, paso), 14), I=pie(-.012, .016*max(0, -paso), -.010, 10*max(0, -paso), -18)), cad=(.004, -.010 - .006*abs(paso), 0), cadg=(4*mira, -6 + 4*paso, 2 + 4*paso),
              pecho=(18*mira + 26*pica - 10*trago, 6, -3 - 3*paso), cab=(30*mira + 20*pica - 40*trago, -6, 4 + 10*paso*z), cuello=(10*mira + 16*pica - 24*trago, 0, 0), estira=.04*pica + .05*trago, mira=(0, -22*mira), boca=3 + 26*campana(t, 1.80, .08) + 10*saca*abs(math.sin(t*20)),
              buche=.9*campana(t, 3.02, .16), parp=(parpadea(t, 3.4) + .5*campana(t, 3.05, .10),)*2, feliz=(.9*pulso(t, 3.10, 3.25, 3.40, 3.55),)*2, aplasta=1 - .02*abs(paso), cang=dict(salta=.15*abs(paso)*z, mira=(0, -30*mira), pinza=.6*z), fx=gu)

T_LAD = 2.8
def p_ladea(t):
    """Te mira con un ojo: ladea la cabeza de golpe, acerca un ojo, entrecierra, ladea al otro lado y chasquea el pico."""
    a = pulso(t, .12, .24, 1.20, 1.32); b = pulso(t, 1.32, 1.44, 2.40, 2.62); ac = pulso(t, .40, .70, 1.05, 1.20)
    return q_(cab=(-4*ac, 26*a - 24*b, 42*a - 40*b), cabp=(0, 0, .030*ac), estira=.030*ac, cuello=(0, 8*a - 6*b, 0), mira=(-14*a + 12*b, 10*a + 8*b), parp=(.30*ac + parpadea(t, 1.35), .30*ac + parpadea(t, 1.35)), bajo=(.4*ac, .4*ac), ceno=(10*ac, 10*ac),
              boca=3 + 16*(campana(t, 2.05, .05) + campana(t, 2.20, .05)), cang=dict(ladea=-30*a + 30*b, mira=(20*a - 20*b, 0)), pecho=(-2, 6 + 8*a - 8*b, -3))

T_RIE = 2.6
def p_rie(t):
    """Se ríe de ti: echa la cabeza atrás y suelta el "ja-ja-ja" de las gaviotas, a sacudones. El capitán pone los ojitos en blanco."""
    r = pulso(t, .12, .30, 2.10, 2.40); j = abs(math.sin(TAU*4.2*t))*r
    notas = {}
    for i in range(3):
        u = (t - .35 - i*.42)/.9
        if 0 <= u <= 1: notas[f'FxNota{i}'] = dict(p=V(.06 + .05*i - .12*(i % 2), .92 + .30*u, .30 + .10*u), g=(0, -10 + 20*(i % 2), 10*math.sin(u*9)), s=float(ks(u, (0, .2), (.15, 1.15, 'r'), (.7, 1.0), (1, .002))))
    return q_(cab=(-34*r - 10*j, -4, 6*math.sin(t*9)*r), cuello=(-14*r, 0, 0), estira=.040*r, pecho=(-12*r + 6*j, 4, -2), cadg=(-6*r, -4, 2), boca=3 + 30*r + 14*j, feliz=(r*.95, r*.95), lengua=.8*r, aplasta=1 + .03*j, respira=.5 + .5*j,
              manos=dict(D=M_LADO, I=cadena(t, M_PLEGADA, (.2, .4, M_JARRA), (2.1, 2.4, M_PLEGADA))), cang=dict(mira=(0, 40*r), susto=-.3*r, gira=10*math.sin(t*3)*r), fx=notas)

T_DOR = 4.0
def p_duerme(t):
    """Duerme parada en una pata, con el pico entre las plumas de la espalda. El capitán también cabecea."""
    b = resp(t, T_DOR/2)
    return q_(pies=dict(D=pie(.020, 0, .010, 0, 8), I=pie(-.030, .110, -.020, -40, -10)), cad=(.016, -.020 + .004*b, 0), cadg=(0, 0, -4), pecho=(-2 + 2*b, 0, 2), cab=(30 + 4*b, 150, 10), cuello=(30, 40, 0), cabp=(0, -.060, -.080), parp=(1, 1), boca=0,
              respira=.4 + .6*b, manos=dict(D=M_LADO, I=M_PLEGADA), cang=dict(ladea=12 + 8*b, sube=-.3), buche=.1*b, fx=zetas(t, T_DOR, (-.05, .88, -.05)))


# ------------------------------------------------------------------------------ andar
T_CAM = .80; D_CAM = .36          # dos pasos por vuelta
def p_caminar(t):
    """Camina bamboleándose como pato: cada pie palmeado golpea el suelo y el cuerpo se ladea hacia el pie que pisa."""
    a = TAU*t/T_CAM; s, c = math.sin(a), math.cos(a); u = (t/T_CAM) % 1.0
    def pp(f, x, g):
        w = (u + f) % 1.0
        if w < .5: z = (.5 - w/.5)*D_CAM; al = 0.0; ta = 0.0
        else: k = (w - .5)/.5; z = (k - .5)*D_CAM; al = math.sin(math.pi*k)*.050; ta = -26*math.sin(math.pi*k)
        return pie(x, al, z - D_CAM*.5 + .010, ta, g)
    return q_(pies=dict(D=pp(0, .010, 10), I=pp(.5, -.012, -14)), cad=(.018*s, -.010 + .010*abs(c), 0), cadg=(4, -6 + 8*s, 2 + 8*s), pecho=(4, 6 - 6*s, -3 - 6*s), cab=(-2 + 3*abs(c), -6 + 4*s, 4 - 6*s), cuello=(4*c, 0, 0),
              mira=(0, -4), cola=dict(lado=-10*s, sube=4*abs(c)), cang=dict(ladea=-8*s, sube=.3*abs(c)), aplasta=1 - .02*abs(c), parp=(parpadea(t, .7),)*2)

T_COR = .44; D_COR = .78
def p_correr(t):
    """Corre con las alas medio abiertas y el cuello estirado, como despegando."""
    a = TAU*t/T_COR; s, c = math.sin(a), math.cos(a); u = (t/T_COR) % 1.0
    def pp(f, x, g):
        w = (u + f) % 1.0
        if w < .45: z = (.5 - w/.45)*D_COR; al = 0.0; ta = 0.0
        else: k = (w - .45)/.55; z = (k - .5)*D_COR; al = math.sin(math.pi*k)*.090; ta = -40*math.sin(math.pi*k)
        return pie(x, al, z + .030, ta, g)
    return q_(pies=dict(D=pp(0, .016, 8), I=pp(.5, -.016, -8)), cad=(.010*s, -.004 + .022*abs(c), .010), cadg=(18, -4 + 6*s, 6*s), pecho=(14, 4 - 4*s, -4*s), cab=(-24, -4, -4*s), cuello=(-18, 0, 0), estira=.04,
              manos=dict(D=ala_abierta(1, .420 + .040*s), I=ala_abierta(-1, .420 - .040*s)), alas=dict(D=(40, 30, 24, 1.2), I=(40, 0, 24, 1.2)), mega=lugar('D', MEGA_LADO['p'], (60, 0, 20)), cola=dict(sube=8, abre=.6), cang=dict(susto=.5, tapa=.3, ladea=-6*s), viento=2.0, aplasta=1 - .03*abs(c), boca=14, mira=(0, 4))

T_RET = .80; A_RET = .060
def p_retrocede(t):
    """Retrocede a saltitos, de frente, con el cucurucho apuntándote."""
    u = (t/T_RET) % 1.0; w = (2*u) % 1.0; h = math.sin(math.pi*w); z = A_RET*(.5 - w)
    return q_(pies=dict(D=pie(.010, .030*h, .020 + z, -10*h, 14), I=pie(-.012, .030*h, -.010 + z, -10*h, -18)), cad=(0, -.010 + .040*h, 0), aplasta=1 + .04*h - .05*(1 - h)**8, cadg=(-6, -6, 2), pecho=(-6, 6, -3), cab=(4, -6, 4),
              manos=dict(D=M_GRITA, I=M_JARRA), alas=SOSTIENE, mega=MEGA_BOCA, ceno=(14, 14), cejas=((-.006, 14),)*2, boca=6, cang=dict(salta=.3*h))

T_VUE = .60
def p_volar(t):
    """Vuela en el sitio: aletazos amplios, patas recogidas, la cola de timón y el cucurucho firme en el ala."""
    a = TAU*t/T_VUE; s, c = math.sin(a), math.cos(a); y = .58 + .045*math.sin(a - 1.2)
    al = lambda g: mano((g*.300, .470 + .200*s, -.040 - .040*c), 'pecho', None, codo=(1, .6, -.3))
    tuck = lambda x, g: pie(x, .100, -.060, -70, g, 0, en='cadera')
    return q_(raiz=(0, y, 0), pies=dict(D=tuck(.008, 6), I=tuck(-.008, -6)), cadg=(10 + 4*c, -4, 0), pecho=(6 - 4*c, 4, 0), cab=(-14 + 3*c, -4, 2), cuello=(-6, 0, 0), manos=dict(D=al(1), I=al(-1)), alas=dict(D=(56 - 24*s, 10, 34 - 10*s, 1.45), I=(56 - 24*s, 0, 34 - 10*s, 1.45)),
              mega=lugar('D', MEGA_LADO['p'], (60, 0, 10)), cola=dict(sube=-6 + 4*c, abre=.8), viento=2.0 + 1.0*c, cang=dict(tapa=.5, sube=.4*c, ladea=6*c), boca=5, aplasta=1 + .02*s)


# ------------------------------------------------------------------------------ combate
T_VIO = 1.7
def p_te_vio(t):
    """¡Te vio!: da un respingo, estira el cuello, un graznido corto y te apunta con el cucurucho."""
    sal = campana(t, .16, .10); al = pulso(t, .08, .20, 1.30, 1.65); g = pulsos(t, (.30, .28, 1))
    return q_(raiz=(0, .050*sal, 0), aplasta=1 + .06*sal - .04*campana(t, .30, .06), estira=.060*al, cab=(-10*al - 12*g, 0, 0), cuello=(-8*al, 0, 0), pecho=(-6*al, 6, -3), abre=1 + .14*al, pup=1 - .32*al, boca=3 + 38*g, buche=.4*g, cejas=((.020*al, -14*al),)*2,
              manos=dict(D=cadena(t, M_LADO, (.70, 1.0, M_GRITA), (1.35, 1.65, M_LADO)), I=cadena(t, M_PLEGADA, (.1, .25, ala_abierta(-1, .460, .030)), (1.3, 1.6, M_PLEGADA))), alas=dict(D=SOSTIENE['D'], I=(30*al, 0, 20*al)),
              mega=mega(t, (.70, 1.0, MEGA_BOCA), (1.35, 1.65, MEGA_LADO)), cang=dict(susto=al, salta=sal, tapa=.6*g), fx=aviso(t, .10, (0, 1.10, .02)))

T_PIC = 1.0
def p_picotazo(t):
    """Picotazo: se echa atrás, toma impulso y lanza el pico como lanza, con el cuello estirado; vuelve sacudiendo la cabeza."""
    pr = pulso(t, .05, .30, .38, .44); ga = float(ks(t, (0, 0), (.38, 0), (.47, 1, 'a'), (.60, 1), (.82, 0, 'd'), (1.0, 0))); sac = campana(t, .80, .08)*math.sin(t*40)
    return q_(cadg=(-10*pr + 12*ga, -6, 2), pecho=(-10*pr + 10*ga, 6, -3), cab=(-14*pr + 2*ga, 10*sac, 4 + 10*sac), cuello=(-10*pr + 4*ga, 0, 0), estira=.10*ga - .02*pr, cabp=(0, -.020*ga, .060*ga), cad=(0, -.010 - .020*pr, .040*ga - .020*pr),
              pies=dict(D=pie(.010, 0, .020 + .050*ga, 0, 14), I=pie(-.012, 0, -.030, 0, -18)), boca=3 + 22*pr - 3*ga, ceno=(20, 20), cejas=((-.008, 20),)*2, parp=(.1 + .2*ga, .1 + .2*ga), aplasta=1 - .04*pr,
              manos=dict(D=M_LADO, I=cadena(t, M_PLEGADA, (.05, .30, ala_abierta(-1, .430, -.050)), (.70, .98, M_PLEGADA))), alas=dict(D=AGARRE['D'], I=(30*max(pr, ga), 0, 30*max(pr, ga), 1 + .2*max(pr, ga))), cola=dict(sube=-8*pr + 10*ga, abre=.5*ga), cang=dict(salta=.4*campana(t, .47, .06), susto=.5*ga, ladea=-10*ga),
              fx={} if PARA_JUEGO else estrella_golpe(t, .47, V(0, .54, .72)))

T_ALE = 1.05
def p_aletazo(t):
    """Aletazo: abre el ala izquierda como abanico, gira el cuerpo y te barre con las primarias negras."""
    pr = pulso(t, .05, .32, .40, .46); ga = float(ks(t, (0, 0), (.40, 0), (.52, 1, 'a'), (.66, 1), (.90, 0, 'd'), (1.05, 0)))
    M_ATRAS = mano((-.330, .460, -.120), 'pecho', None, codo=(1, .6, -.2)); M_BARRE = mano((-.060, .430, .360), 'pecho', None, codo=(1, .6, .4))
    return q_(cadg=(4*ga, -6 - 30*pr + 40*ga, 2 - 6*ga), pecho=(4, 6 - 20*pr + 34*ga, -3), cab=(4, -6 + 10*pr - 30*ga, 4), manos=dict(D=M_LADO, I=cadena(t, M_PLEGADA, (.05, .32, M_ATRAS), (.40, .52, M_BARRE), (.70, 1.0, M_PLEGADA))),
              alas=dict(D=AGARRE['D'], I=(60*max(pr, ga), -8, 40*max(pr, ga), 1 + .35*max(pr, ga))), ceno=(22, 22), cejas=((-.008, 22),)*2, boca=3 + 18*ga, parp=(.15, .15), aplasta=1 - .03*pr, pies=dict(D=pie(.010, 0, .020 + .030*ga, 0, 14), I=pie(-.030, 0, -.030, 0, -30)),
              cola=dict(lado=-14*ga, abre=.4*ga), cang=dict(gira=-30*ga, salta=.3*campana(t, .52, .06)), viento=2*ga, fx={} if PARA_JUEGO else estrella_golpe(t, .54, V(-.10, .46, .70)))

T_GRI = 2.7
def p_grito(t):
    """EL GRITO: toma aire hinchando el buche y echando la cabeza atrás (el aviso), el capitán se aprieta las orejeras, y lo suelta por el
    cucurucho: cuatro ondas que salen disparadas, el cuerpo le tiembla, se le levanta el gorro y las plumas se le alborotan. Después tose."""
    aire = pulso(t, .10, .85, .92, 1.00); g = pulso(t, .95, 1.03, 2.05, 2.25); tos = campana(t, 2.38, .06) + campana(t, 2.52, .06); tr = temb(t, 23)*g
    return q_(respira=.3 + 1.0*aire, aplasta=1 + .05*aire - .03*g, buche=1.0*aire + .35*g, estira=.030*aire + .030*g, cuello=(-22*aire + 4*g, 0, 0), cab=(-22*aire - 8*g + 3*tr, -6*aire, 0), pecho=(-12*aire + 2*g, 4, -2), cadg=(-6*aire, -4, 1), cad=(0, .008*aire, -.020*g),
              manos=dict(D=cadena(t, M_LADO, (.70, 1.00, M_GRITA), (2.20, 2.65, M_LADO)), I=cadena(t, M_PLEGADA, (.20, .60, ala_abierta(-1, .480, -.040)), (2.20, 2.65, M_PLEGADA))), alas=dict(D=SOSTIENE['D'], I=(56*max(aire, g), 0, 40*max(aire, g), 1 + .3*max(aire, g))),
              mega=mega(t, (.70, 1.00, MEGA_BOCA), (2.20, 2.65, MEGA_LADO)), boca=3 + 10*aire + 44*g + 5*tr + 14*tos, abre=1 + .10*g - .1*aire, pup=1 - .35*g, parp=(.4*aire, .4*aire), ceno=(26*g - 6*aire, 26*g - 6*aire), cejas=((.012*aire - .008*g, 24*g), (.012*aire - .008*g, 24*g)),
              gorro=(0, .030*g + .006*tr, 0), gorrog=(0, 0, 8*g*math.sin(t*14)), cang=dict(tapa=lim(aire*2.5) if t < 2.2 else 1 - sube(t, 2.25, 2.55), susto=.8*g + .3*aire, sube=.4*g), viento=4*g, cola=dict(abre=g, sube=10*g), pies=dict(D=pie(.010, 0, .020, 0, 14), I=pie(-.020, 0, -.040, 0, -22)),
              fx=junta({} if PARA_JUEGO else ondas(t, 1.00, 1.15, 4, 2.4, 1.0, .20), plumas_sueltas(t, 1.15, V(0, .80, -.05), 2, 1.3, .8, 1)))

T_BAN = 3.4; MARCA = V(0, .004, 1.70)
def marca(t, t0, t1):
    u = lim((t - t0)/.25)*(1 - lim((t - t1)/.30)); return {'FxMarca': dict(p=MARCA, g=(0, 40*t, 0), s=max(.002, u*(1 + .08*math.sin(t*20))))} if u > 0 else {}

def gaviotines(t):
    """Tres gaviotas que bajan del cielo en picada al círculo marcado, una tras otra, y vuelven a subir."""
    out = {}
    for i in range(3):
        t0 = 1.30 + .26*i; u = (t - t0)/.85
        if not 0 <= u <= 1: continue
        a = TAU*(i/3) + .5; ini = V(math.sin(a)*1.6, 2.4, 1.7 + math.cos(a)*1.4); fin = MARCA + V(math.sin(a)*.10, .12, math.cos(a)*.10); sal = V(-math.sin(a)*1.4, 2.0, 1.7 - math.cos(a)*1.4)
        if u < .55: k = (u/.55)**1.7; p = mz(ini, fin, k); v = fin - ini
        else: k = (u - .55)/.45; p = mz(fin, sal, k**1.5); v = sal - fin
        out[f'FxGaviotin{i}'] = dict(p=p, g=lleva(Z_, uni(v)), s=1.0 - .9*suave(lim((u - .85)/.15)))
        out.update(polvo(t, t0 + .55*.85, MARCA, 2*i, 2, .30, .8, .45))
    return out

def p_bandada(t):
    """Llama a la bandada: grita al cielo con el cucurucho para arriba y tres gaviotas bajan en picada donde marca el suelo."""
    lev = pulso(t, .10, .45, 2.60, 3.10); g = pulsos(t, (.55, .55, 1.1), (1.25, .40, .9))
    fx = {} if PARA_JUEGO else dict(gaviotines(t), **marca(t, .55, 2.40))
    return q_(cab=(-40*lev - 6*g, 0, 0), cuello=(-20*lev, 0, 0), estira=.050*lev, pecho=(-14*lev, 4, -2), cadg=(-6*lev, -4, 1), boca=3 + 40*g + 4*temb(t, 21)*g, buche=.5*pulso(t, .10, .45, .55, .65) + .3*g, abre=1 + .08*g, ceno=(16*g, 16*g), mira=(0, 24*lev),
              manos=dict(D=cadena(t, M_LADO, (.10, .45, mano((.090, .560, .160), 'pecho', None, codo=(1, -.2, -.6))), (2.6, 3.1, M_LADO)), I=cadena(t, M_PLEGADA, (1.70, 1.90, mano((-.250, .500, .260), 'pecho', None, codo=(1, .5, -.2))), (2.6, 3.0, M_PLEGADA))),
              alas=dict(D=SOSTIENE['D'], I=(50*pulso(t, 1.7, 1.9, 2.6, 3.0), 0, 20, 1 + .25*pulso(t, 1.7, 1.9, 2.6, 3.0))), mega=mega(t, (.10, .45, MEGA_ARRIBA), (2.60, 3.10, MEGA_LADO)), cang=dict(tapa=lim(g*3), mira=(0, 40*lev), susto=.5*g),
              fx=junta(fx, {} if PARA_JUEGO else ondas(t, .55, .65, 3, 1.4, .8, .14), {} if PARA_JUEGO else ondas(t, 1.25, .50, 2, 1.1, .7, .14)))

T_PIC2 = 2.2
def p_picada(t):
    """Picada: dos aletazos para subir, se da vuelta en el aire y cae en picada con el pico por delante; rebota y vuelve a su lugar a saltitos."""
    sube_ = float(ks(t, (0, 0), (.20, 0), (.70, 1.0, 'd'), (.90, 1.05))); cae_ = float(ks(t, (.90, 0), (1.18, 1.0, 'a'))); vuelta = float(ks(t, (1.18, 0), (1.50, 1, 'd'))); reg = float(ks(t, (1.50, 0), (2.10, 1, 's')))
    y = .70*sube_*(1 - cae_) + .03*campana(t, 1.35, .06) + .06*math.sin(math.pi*lim((t - 1.55)/.22)) + .06*math.sin(math.pi*lim((t - 1.80)/.22))
    z = -.10*sube_*(1 - cae_) + .80*cae_*(1 - reg)
    fl = math.sin(TAU*t/.30)*pulso(t, .15, .25, .80, .92); al = lambda g: mano((g*.300, .470 + .200*fl, -.040), 'pecho', None, codo=(1, .6, -.3))
    vol = pulso(t, .12, .25, 1.20, 1.30); tuck = lambda x, g: pie(x, .100, -.060, -70, g, 0, en='cadera')
    pies = PIES if vol < .5 else dict(D=tuck(.008, 6), I=tuck(-.008, -6))
    if t < .92: alas_m = dict(D=al(1), I=al(-1))
    elif t < 1.25: alas_m = dict(D=mano((.200, .380, -.160), 'pecho', None, codo=(1, .4, -.3)), I=mano((-.200, .380, -.160), 'pecho', None, codo=(1, .4, -.3)))
    else: alas_m = dict(D=M_LADO, I=M_PLEGADA)
    return q_(raiz=(0, y, z), girar=(60*cae_*(1 - vuelta) - 10*sube_*(1 - cae_), 0, 0), eje=(0, .45, 0), pies=pies, manos=alas_m, alas=dict(D=(56*vol, 10, 34*vol, 1 + .45*vol), I=(56*vol, 0, 34*vol, 1 + .45*vol)), mega=lugar('D', MEGA_LADO['p'], (60, 0, 10)) if .2 < t < 1.3 else MEGA_LADO,
              cab=(-10*sube_*(1 - cae_) + 10*cae_*(1 - vuelta), -4, 0), estira=.06*cae_*(1 - vuelta), ceno=(24, 24), cejas=((-.008, 24),)*2, boca=3 + 20*cae_*(1 - vuelta), aplasta=1 - .10*campana(t, 1.22, .07), viento=3*vol + 4*cae_*(1 - vuelta),
              cang=dict(tapa=.8*vol, susto=.6*vol, salta=.6*campana(t, 1.22, .08)), cola=dict(abre=vol, sube=10*vol), fx={} if PARA_JUEGO else junta(polvo(t, 1.18, V(0, .02, .95), 0, 6, .40, 1.0, .5), estrella_golpe(t, 1.20, V(0, .20, 1.05), 1.3)))


# ------------------------------------------------------------------------------ recibir
T_GOL = .60
def p_golpe(t):
    g = float(ks(t, (0, 0), (.06, 1, 'd'), (.60, 0, 's')))
    return q_(cad=(0, -.010*g, -.030*g), cadg=(-12*g, -6, 2), pecho=(-14*g, 6, -3 + 6*g), cab=(-18*g, 10*g, 10*g), parp=(.9*g, .9*g), ceno=(10*g, 10*g), boca=3 + 26*g, aplasta=1 - .04*g, cang=dict(salta=.5*campana(t, .10, .06), susto=g), fx=plumas_sueltas(t, .04, V(0, .46, .10), 3, .56, .7))

T_FUE = 1.05
def p_golpe_fuerte(t):
    g = float(ks(t, (0, 0), (.07, 1, 'd'), (.45, .7), (1.05, 0, 's'))); paso = pulso(t, .10, .25, .70, .95)
    return q_(raiz=(0, 0, -.10*paso), cad=(0, -.016*g, -.040*g), cadg=(-22*g, -6, 6*g), pecho=(-20*g, 6, -3 + 10*g), cab=(-24*g, 14*g, 14*g), parp=(.9*g, .9*g), boca=3 + 34*g, abre=1 + .1*g, aplasta=1 - .06*campana(t, .12, .08),
              manos=dict(D=M_LADO, I=cadena(t, M_PLEGADA, (.04, .12, ala_abierta(-1, .480, .020)), (.6, .95, M_PLEGADA))), alas=dict(D=AGARRE['D'], I=(40*g, 0, 30*g)), gorro=(0, .030*campana(t, .14, .10), 0), gorrog=(0, 0, -14*g),
              cang=dict(salta=.8*campana(t, .14, .08), susto=g, tapa=.4*g), fx=plumas_sueltas(t, .05, V(0, .46, .10), 5, 1.0, 1.0, 1))

T_ATU = 1.6
def p_aturdida(t):
    """Aturdida: se tambalea con los ojos en espiral, el pico abierto y tres estrellas que le dan vueltas; el capitán, mareado, se ladea."""
    a = TAU*t/T_ATU; s = math.sin(a)
    est = {f'FxEstrella{i}': dict(p=V(.20*math.sin(a + TAU*i/3), 1.00 + .03*math.sin(2*a + i), .20*math.cos(a + TAU*i/3)), g=(0, math.degrees(a)*2, 0), s=.55) for i in range(3)}
    return q_(cad=(.020*s, -.010, 0), cadg=(0, -6 + 8*s, 8*s), pecho=(4, 6, -10*s), cab=(10, -6 + 14*math.sin(a + 1), 18*math.sin(a + .5)), mareo=1.0, boca=16, lengua=1.0, parp=(.1, .1), pies=dict(D=pie(.020, 0, .020, 0, 20), I=pie(-.030, 0, -.010, 0, -26)),
              manos=dict(D=M_LADO, I=ala_abierta(-1, .380 + .04*s, .030)), alas=dict(D=AGARRE['D'], I=(20, 0, 20)), cang=dict(ladea=20*math.sin(a + 2), gira=30*s, susto=-.4), fx=est, ritmo=dict(BASE['ritmo'], mareo=TAU*2/T_ATU, lengua=TAU*3/T_ATU))

T_BAI = 3.6
def p_baila(t):
    """Te ganó: baila zapateando con el cucurucho en alto y canta; el capitán baila arriba del gorro moviendo las pinzas."""
    a = TAU*t*4/T_BAI; s, c = math.sin(a), math.cos(a); h = abs(s)
    canta = pulsos(t, (.4, .5, .9), (1.2, .5, .9), (2.0, .5, .9), (2.8, .6, 1.1))
    return q_(raiz=(0, .025*h, 0), pies=dict(D=pie(.010, .030*max(0, s), .020, 20*max(0, s), 14), I=pie(-.012, .030*max(0, -s), -.010, 20*max(0, -s), -18)), cadg=(0, -6 + 14*s, 10*s), pecho=(-6, 6 - 10*s, -10*s), cab=(-16 - 4*c, -6 + 12*s, 14*s), cuello=(-6, 0, 0), estira=.02,
              manos=dict(D=mano((.120, .640, .120), 'pecho', None, codo=(1, -.2, -.5)), I=ala_abierta(-1, .450 + .05*s, .040)), alas=dict(D=SOSTIENE['D'], I=(30, 0, 20)), mega=lugar('D', MEGA_LADO['p'], (-60, 0, 0)),
              boca=3 + 30*canta, feliz=(.95, .95), aplasta=1 + .03*h, cang=dict(salta=.4*h, pinza=1.0, gira=40*s, ladea=10*c), cola=dict(lado=14*s), fx={f'FxNota{i}': dict(p=V(.25*math.sin(a/3 + i*2), .95 + .25*((t*.7 + i/3) % 1), .20), g=(0, 0, 10*s), s=.8*canta) for i in range(2)})

T_MUE = 2.6
def saluda(t, a, b):
    """El capitán hace el saludo militar con la pinza grande: se hunde con su barco."""
    w = pulso(t, a, a + .15, b - .15, b)
    def f(e, o):
        if w <= 0: return
        f_, x_ = e.m.cang['f'], e.m.cang['x']; o['PinzaD'] = dict(o.get('PinzaD', {}), r=eje_giro(f_, math.radians(-120*w)) @ eje_giro(x_, math.radians(-40*w)))
    return f

def caidas(t):
    mp, mR = cae(t, .30, V(.26, .45, .12), V(.8, 1.6, .5), final=(90, 0, 30), piso=.10, giro_=(600, 120, 200)); cp, cR = cae(t, .55, V(0, .86, -.10), V(-.3, .9, -.8), final=(0, 30, 0), piso=.002, tarda=.8, giro_=(200, 300, 80))
    return mp, mR, cp, cR

def p_muerte(t):
    """Cae de espaldas con las patas para arriba; el cucurucho sale volando y rueda, el gorro se le cae con el capitán, que hace un saludo."""
    c = float(ks(t, (0, 0), (.30, 0), (.85, 1, 'a'), (1.0, .93, 's'), (1.12, 1.0, 's'))); tam = campana(t, .08, .08); mp, mR, cp, cR = caidas(t)
    return q_(girar=(-86*c, 0, 0), eje=(0, .05, -.18), raiz=(0, .03*campana(t, 1.00, .06), -.02*c), cad=(0, 0, 0), cadg=(0, 0, 0), pecho=(-10*tam, 0, 0), cab=(-20*tam + 26*c, 0, 0), boca=3 + 30*tam + 20*c, parp=(.9*tam, .9*tam), equis=sube(t, .95, 1.10), lengua=sube(t, 1.0, 1.2),
              pies=dict(D=pie(.030, .060*c, .230*c, -60*c, 14, 0, en='cadera') if c > .4 else PIES['D'], I=pie(-.030, .040*c, .200*c, -50*c, -18, 0, en='cadera') if c > .4 else PIES['I']),
              manos=dict(D=ala_abierta(1, .420, .040), I=ala_abierta(-1, .420, .040)), alas=dict(D=(30, 0, 20), I=(30, 0, 20)),
              mega=lugar('mundo', mp, mR) if t > .30 else MEGA_LADO, casco=lugar('mundo', cp, cR) if t > .55 else None, cang=dict(susto=pulso(t, .6, .7, 1.3, 1.5)), fx=plumas_sueltas(t, .40, V(0, .40, -.10), 6, 1.8, 1.1, 3), final=saluda(t, 1.70, 2.55))

T_DRR = 2.0
def p_derrotada(t):
    """Derrotada: de espaldas, con los ojos en cruz; una pata le tiritea y el capitán, al lado, sigue saludando."""
    mp, mR, cp, cR = caidas(T_MUE); tir = .5*campana(t, .62, .07) + .7*campana(t, .80, .07) + .4*campana(t, .96, .06)
    return q_(girar=(-86, 0, 0), eje=(0, .05, -.18), raiz=(0, 0, -.02), cad=(0, 0, 0), cadg=(0, 0, 0), cab=(26, 0, 0), boca=23, equis=1.0, lengua=1.0, pies=dict(D=pie(.030, .060, .230, -60 - 20*tir, 14, 0, en='cadera'), I=pie(-.030, .040, .200, -50, -18, 0, en='cadera')),
              manos=dict(D=ala_abierta(1, .420, .040), I=ala_abierta(-1, .420, .040)), alas=dict(D=(30, 0, 20), I=(30, 0, 20)), mega=lugar('mundo', mp, mR), casco=lugar('mundo', cp, cR), final=saluda(1.0, 0, 3))


# ------------------------------------------------------------------------------ solo para el juego
T_GUA = 1.2
def p_guardia(t):
    """En guardia: agachada, alas medio abiertas para verse más grande, pico abierto siseando y el cucurucho listo."""
    a = TAU*t/T_GUA; s1, c2 = math.sin(a), math.cos(2*a)
    return q_(pies=dict(D=pie(.030, 0, .030, 4 + 4*max(0, s1), 20), I=pie(-.030, 0, -.040, 4 + 4*max(0, -s1), -20)), aplasta=1 + .014*c2, cad=(.006*s1, -.026 + .008*c2, 0), cadg=(10, -4 + 2*s1, 2*s1), pecho=(10, 4, -2 - 2*s1), cab=(-6, -6, 3), cuello=(-10, 0, 0),
              manos=dict(D=mano((.300, .400, .060), 'pecho', None, codo=(1, .5, -.4)), I=ala_abierta(-1, .420 + .01*c2, .020)), alas=dict(D=(40, 30, 30, 1.15), I=(56, 0, 36, 1.25)), boca=16 + 4*c2, ceno=(24, 24), cejas=((-.008, 22),)*2, parp=(.12, .12),
              cola=dict(abre=.7, sube=6), cang=dict(pinza=1.0, susto=.2), respira=.5 + .4*c2, buche=.15 + .1*c2)

def _funde(a, b, w):
    """Mezcla dos posturas (o partes de una): números y listas se interpolan; lo que no se puede mezclar cambia a la mitad."""
    if isinstance(b, dict) and isinstance(a, dict): return {k: (_funde(a[k], v, w) if k in a and k != 'fx' else v) for k, v in b.items()}
    if isinstance(b, (int, float)) and isinstance(a, (int, float)) and not isinstance(b, bool): return a*(1 - w) + b*w
    if isinstance(b, (tuple, list, np.ndarray)) and isinstance(a, (tuple, list, np.ndarray)) and len(a) == len(b):
        try: return type(b)(_funde(x, y, w) for x, y in zip(a, b)) if not isinstance(b, np.ndarray) else np.asarray(a, float)*(1 - w) + np.asarray(b, float)*w
        except TypeError: return b if w > .5 else a
    return b if w > .5 else a
def desde_quieta(f, entra=.0, sale=.0, T=None):
    """Que el clip salga de la postura de Idle (y vuelva a ella) sin salto: mezcla con QUIETA al principio y al final."""
    def g(t):
        p = f(t); w = 1.0
        if entra: w = min(w, suave(t/entra))
        if sale and T: w = min(w, suave((T - t)/sale))
        return p if w >= 1 else _funde(p_idle(0.0), p, w)
    g.__doc__ = f.__doc__; return g

CLIPS = [('Idle_loop', T_IDLE, p_idle), ('Anuncia', T_ANU, p_anuncia), ('Acicala', T_ACI, p_acicala), ('Pisotea', T_PIS, p_pisotea), ('Ladea', T_LAD, p_ladea), ('Rie', T_RIE, p_rie), ('Duerme_loop', T_DOR, p_duerme),
         ('Caminar_loop', T_CAM, p_caminar), ('Correr_loop', T_COR, p_correr), ('Retrocede_loop', T_RET, p_retrocede), ('Volar_loop', T_VUE, p_volar),
         ('Te_vio', T_VIO, p_te_vio), ('Picotazo', T_PIC, p_picotazo), ('Aletazo', T_ALE, p_aletazo), ('Grito', T_GRI, p_grito), ('Bandada', T_BAN, p_bandada), ('Picada', T_PIC2, desde_quieta(p_picada, .16)),
         ('Golpe', T_GOL, p_golpe), ('Golpe_fuerte', T_FUE, p_golpe_fuerte), ('Aturdida_loop', T_ATU, p_aturdida), ('Baila', T_BAI, desde_quieta(p_baila, .30, .30, T_BAI)), ('Muerte', T_MUE, desde_quieta(p_muerte, .10)), ('Derrotada_loop', T_DRR, p_derrotada)]
CLIPS_JUEGO = CLIPS + [('Guardia_loop', T_GUA, p_guardia)]

def animar(m, solo=None, lista=None):
    prep(m); a = Ave(m); r = Resortes(a, CUELGA)
    for n, T, f in (lista or CLIPS):
        if solo is None or n in solo: hornear(m, r, n, T, f)
