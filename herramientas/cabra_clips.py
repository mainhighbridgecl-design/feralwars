"""Lo que hace la Cabra montañista: sus acciones con el motor de cabra_actor.py.

Su tic es la montaña: mira lejos con el catalejo, clava la banderita en cualquier piedra que le parezca una cumbre, canta a la tirolesa
y no le teme a nada que esté más abajo que ella. Pelea con los cuernos (el izquierdo es el piolet) y tiene dos ataques grandes: tira la
cuerda con el garfio y te trae de un tirón, o salta altísimo, se baja las gafas en el aire y cae con las pezuñas donde marca el suelo.
Antes del salto se agacha, raspa el suelo y se baja las gafas: el jugador lo ve venir. La pica se esconde en la mochila cuando hay pelea.
"""
import math
import numpy as np
from prismas import *
from cabra_actor import *
import cabra_actor as CA
X, Y, Z = X_, Y_, Z_

PARA_JUEGO = False          # True (cabra_juego.py): la marca roja del salto y la estrella de los golpes normales las pone el juego, no el clip

#            pieza       Hz  freno tope aire peso piso
CUELGA = [('BufandaA', 3.2, .22, 46, 2.8, 1.4, .02), ('BufandaB', 3.6, .22, 46, 2.8, 1.4, .02), ('Brujula', 3.0, .18, 42, .6, 2.6, .02), ('Perilla', 4.4, .26, 34, 1.4, 1.0, .02),
          ('OrejaD', 6.8, .30, 30, .8, .35, .04), ('OrejaI', 6.6, .30, 30, .8, .35, .04)]

PIES = dict(D=pie(.014, 0, .022, 0, 14), I=pie(-.018, 0, -.012, 0, -18)); JUNTOS = dict(D=pie(.004, 0, 0, 0, 8), I=pie(-.004, 0, 0, 0, -8))
def m_lado(g, y=.322, z=.098, x=.214, codo=(1, -.55, -.75)): return mano((g*x, y, z), 'pecho', None, codo=codo)
LADOS = dict(D=m_lado(1), I=m_lado(-1))
JARRA = dict(D=mano((.168, .300, .020), 'pecho', None, codo=(1, .4, -.4)), I=mano((-.168, .300, .020), 'pecho', None, codo=(1, .4, -.4)))          # manos en la cintura
QUIETA = con(pies=PIES, manos=LADOS, cad=(.006, -.006, 0), cadg=(0, -4, 2), pecho=(-1, 5, -3), cab=(2, -4, 4), cuello=(0, 0, 0), orejas=((4, 6), (2, 8)), boca=2, viento=.4, tela=8)
def q_(b=None, **k): return con(QUIETA if b is None else b, **k)
def resp(t, T=2.4, f=0.0): return .5 - .5*math.cos(TAU*(t/T + f))
def parpadea(t, *cuando): return max([campana(t, c, .085) for c in cuando] + [0.0])
def temb(t, f=17, a=1.0): return a*math.sin(TAU*f*t)
def pulsos(t, *P): return max([a*math.sin(math.pi*lim((t - c)/d))**.6 for c, d, a in P] + [0.0])
def mezcla_manos(a, b, w): return {l: mano(np.asarray(a[l]['p'])*(1 - w) + np.asarray(b[l]['p'])*w, a[l]['en'], None, codo=tuple(np.asarray(a[l]['codo'])*(1 - w) + np.asarray(b[l]['codo'])*w)) for l in 'DI'}
def junta(*F):
    def f(e):
        o = {}
        for x in F: o.update(x(e) if callable(x) else x)
        return o
    return f


# ------------------------------------------------------------------------------ lo que agarra: el objeto manda y la mano lo sigue
def punto(L, h):
    """El punto del objeto a h bloques sobre su pivote, en el mismo espacio del lugar."""
    return tuple(np.asarray(L['p'], float) + mat(L['g']) @ (Y*h if np.ndim(h) == 0 else np.asarray(h, float)))
def toma(L, h, codo=(1, -.55, -.75), atras=.030):
    """Mano que agarra el objeto: la palma un poco detrás del palo para que el mitón lo envuelva."""
    R = mat(L['g']); p = np.asarray(L['p'], float) + R @ (Y*h) - R @ (Z*atras if np.ndim(h) == 0 else 0); return mano(tuple(p), L['en'], None, codo=codo)

CAT_OJO = lugar('cabeza', (.112, .726, .300), (90, 0, 0))                    # el catalejo en el ojo derecho (+y pasa a +z)
CAT_SACA = lugar('pecho', (.250, .560, -.080), (20, 0, -18))
BAN_ALTO = lugar('pecho', (-.140, .560, .200), (-6, 0, -6))
def ban_suelo(x=-.170, z=.330, g=(0, 0, 6)): return lugar('mundo', (x, -.040, z), g)
BRU_MIRA = lugar('pecho', (-.010, .470, .240), (-62, 0, 0))                  # la brújula en la mano, para leerla


# ------------------------------------------------------------------------------ efectos
def aviso(t, t0, c=(0, 1.22, .02), dura=.9):
    u = (t - t0)/dura
    if not 0 <= u <= 1: return {}
    e = float(ks(u, (0, .2), (.12, 1.25, 'r'), (.25, 1.0), (.8, 1.0), (1, .002))); return {'FxAviso': dict(p=V(*c) + V(0, .04*math.sin(u*TAU*2), 0), g=(0, 0, 10*math.sin(u*TAU*3)), s=e)}

def zetas(t, T, c=(.10, 1.02, .05)):
    out = {}
    for i in range(3):
        u = (t/T + i/3) % 1.0; out[f'FxZeta{i}'] = dict(p=V(*c) + V(.10*u + .03*math.sin(u*TAU), .40*u, 0), g=(0, -20, 14*math.sin(u*TAU)), s=(.5 + .7*u)*lim(u*6)*lim((1 - u)*4))
    return out

def notas(t, t0, dura, c=(.04, .98, .30), cada=.36, n=3):
    """Las notas del canto tirolés: salen de la boca, suben meciéndose y se apagan."""
    out = {}
    for i in range(n):
        u = (t - t0 - i*cada)/.95
        if not 0 <= u <= 1 or t > t0 + dura: continue
        out[f'FxNota{i}'] = dict(p=V(*c) + V(.06*math.sin(u*5 + i*2) + .05*i - .05, .32*u, .10*u), g=(0, -10 + 20*(i % 2), 12*math.sin(u*9)), s=float(ks(u, (0, .2), (.15, 1.15, 'r'), (.7, 1.0), (1, .002))))
    return out

def vaho(t, t0, c=(0, .62, .30), d=(0, .05, .30), n=3, cada=.12, dura=.80):
    """El vaho del frío: nubecitas que salen y se deshacen."""
    out = {}
    for i in range(n):
        u = (t - t0 - i*cada)/dura
        if not 0 <= u <= 1: continue
        out[f'FxVaho{i}'] = dict(p=V(*c) + V(*d)*(1 - (1 - u)**2)*1.0 + V(.02*math.sin(i*3), .03*u, 0), g=(0, 40*i + 30*u, 0), s=(.35 + .9*u)*(1 - u**2)*float(sube(u, 0, .12)))
    return out

def estrella_golpe(t, t0, c, tam=1.0): return estrella(t, t0, c, 0, tam, .24)

def nieve(t, t0, c, n=6, dura=1.2, alto=.5, semi=0):
    """Copos que saltan del golpe y bajan girando."""
    out = {}; u = t - t0
    if not 0 <= u <= dura: return out
    for i in range(n):
        a = TAU*(i/n + .13*semi) + .4; v = V(math.sin(a)*.55, 1.0 + .35*(i % 2), math.cos(a)*.55)
        p = np.asarray(c, float) + v*alto*(1 - math.exp(-3.2*u)) - V(0, .22*u*u, 0) + V(.04*math.sin(u*6 + i), 0, .04*math.cos(u*5 + i)); p[1] = max(.03, p[1])
        out[f'FxCopo{i}'] = dict(p=p, g=(30*math.sin(u*3 + i), i*60 + u*140, 40*math.cos(u*4 + i)), s=(1 - suave(lim((u - dura*.65)/(dura*.35))))*(.75 + .25*(i % 3)))
    return out

def rocas(t, t0, c, n=6, fuerza=1.0, semi=0):
    """Piedras con gorrito de nieve que salen disparadas del golpe y ruedan."""
    out = {}
    for i in range(n):
        a = TAU*(i/n + .11*semi) + .2; q = vuela(t, t0, np.asarray(c, float) + V(math.sin(a)*.12, .05, math.cos(a)*.12), V(math.sin(a)*(1.2 + .5*(i % 2)), 2.2 + .6*(i % 3), math.cos(a)*(1.2 + .5*(i % 2)))*fuerza, piso=.03, giro_=(400 + 90*i, 160, 220))
        if q is None: continue
        x, R = q; out[f'FxRoca{i}'] = dict(p=x, g=R, s=max(.002, 1.0 - suave(lim((t - t0 - 1.0)/.3))))
    return out

def marca(t, t0, t1, c):
    u = lim((t - t0)/.25)*(1 - lim((t - t1)/.20)); return {'FxMarca': dict(p=V(*c), g=(0, 40*t, 0), s=max(.002, u*(1 + .08*math.sin(t*20))))} if u > 0 else {}

def grieta(t, t0, c, dura=1.4):
    u = (t - t0)/dura
    if not 0 <= u <= 1: return {}
    return {'FxGrieta': dict(p=V(*c), g=(0, 20, 0), s=max(.002, float(ks(u, (0, .3), (.06, 1.05, 'r'), (.75, 1.0), (1, .002)))))}


# ------------------------------------------------------------------------------ en calma
T_IDLE = 4.8
def p_idle(t):
    """Quieta: respira, rumia (las cabras siempre mastican algo), mira lejos a un lado y al otro, mueve las orejas; la pica se asoma por
    el hombro y mira para el otro lado."""
    b = resp(t, T_IDLE/2); s = seno(t, T_IDLE)
    y = float(ks(t, (0, -4), (1.00, -4), (1.20, 26, 'd'), (2.20, 24), (2.42, -24, 'd'), (3.40, -22), (3.62, -4, 'd'), (4.8, -4)))
    ru = abs(math.sin(TAU*t*5/T_IDLE))*pulso(t, .10, .30, 3.90, 4.30); p = parpadea(t, .62, 2.30, 4.20)
    pk = pulso(t, .30, .70, 3.70, 4.30)
    return q_(respira=b, cad=(.006 + .004*s, -.006 + .004*b, 0), cadg=(0, -4 + y*.08, 2 + 1.5*s), pecho=(-1 - 1.5*b, 5 + y*.16, -3 - 1.5*s), cab=(2 - 2*b, y, 4 + 2*s), cuello=(0, y*.20, 0), mira=(-y*.25, 2), parp=(p, p),
              boca=2 + 5*ru, orejas=((4 + 14*campana(t, 1.55, .14), 6 + 4*s), (2 + 16*campana(t, 3.80, .14), 8 - 4*s)), cola=dict(sube=8*campana(t, 2.95, .10) + 6*campana(t, 3.15, .10)),
              pika=dict(asoma=.45 + .55*pk, mira=(-y*1.3 + 20*pk, 6*pk), ladea=8*s), viento=.5 + .3*s, tela=8 + 8*seno(t, 1.2))

T_CAT = 4.6
def p_catalejo(t):
    """Saca el catalejo del bolsillo de la mochila, mira el horizonte de punta a punta, ve algo (¡las orejas se le paran!), cierra el
    catalejo de un golpe y lo guarda. La pica se pone la patita de visera."""
    va = sube(t, .25, .65); ojo = pulso(t, .70, 1.05, 3.55, 3.85)
    L = cadena(t, CAT_REPOSO, (.20, .55, CAT_SACA), (.70, 1.05, CAT_OJO), (3.55, 3.85, dict(CAT_SACA)), (4.05, 4.40, dict(CAT_REPOSO)))
    y = float(ks(t, (1.05, 34), (1.50, 30), (2.50, -30, 's'), (2.70, -26), (2.85, -28), (3.60, -26), (4.0, -4, 's')))*ojo + (-4)*(1 - ojo)
    vio = pulso(t, 2.62, 2.72, 3.30, 3.60)
    return q_(manos=dict(D=cadena(t, m_lado(1), (.08, .26, mano((.215, .480, -.150), 'pecho', None, codo=(1, .6, -.4))), (.25, .55, mano((.250, .530, -.030), 'pecho', None)), (.70, 1.05, mano((.112, .690, .330), 'cabeza', None, codo=(1, -.6, -.5))), (3.55, 3.85, mano((.250, .530, -.030), 'pecho', None)), (3.95, 4.20, mano((.215, .480, -.150), 'pecho', None, codo=(1, .6, -.4))), (4.30, 4.6, m_lado(1))),
                         I=cadena(t, m_lado(-1), (.80, 1.10, mano((.010, .700, .380), 'cabeza', None, codo=(1, -.4, -.6))), (3.50, 3.85, m_lado(-1)))),
              catalejo=L if .18 < t < 4.42 else None, cab=(-4*ojo - 6*vio, y, 2), cuello=(-4*ojo, y*.2, 0), pecho=(-2 - 2*vio, 5 + y*.25, -3), cadg=(0, -4 + y*.10, 2),
              parp=(ojo*.0 + parpadea(t, .3, 4.3), .85*ojo + parpadea(t, .3, 4.3)), ceno=(0, 14*ojo), mira=(0, 0), abre=1 + .10*vio, pup=1 - .25*vio, boca=2 + 10*vio, cejas=((.012*vio, -10*vio), (-.006*ojo + .014*vio, 10*ojo - 10*vio)),
              orejas=((4 + 24*vio, 6 - 8*vio), (2 + 24*vio, 8 - 8*vio)), cola=dict(sube=18*vio), pika=dict(asoma=.4 + .6*pulso(t, .9, 1.3, 3.6, 4.1), mira=(y*1.1, 10*ojo), saluda=0.0, susto=.6*vio), tela=8 + 8*seno(t, 1.2))

T_CUM = 4.6
def p_cumbre(t):
    """¡Cumbre!: saca la banderita de la mochila, la levanta, la clava en el suelo de un golpe, se pone las manos en la cintura, saca pecho
    y canta a la tirolesa. Después la arranca y la guarda."""
    B0 = BAN_REPOSO; S_ = ban_suelo()
    L = cadena(t, B0, (.30, .70, BAN_ALTO), (1.15, 1.32, S_), (3.55, 3.90, dict(BAN_ALTO)), (4.10, 4.45, dict(B0)))
    hI = cadena(t, m_lado(-1), (.10, .32, mano((-.170, .700, -.150), 'pecho', None, codo=(1, .5, -.6))), (.30, .70, toma(BAN_ALTO, .30)), (1.15, 1.32, toma(S_, .40)), (1.45, 1.70, JARRA['I']), (3.30, 3.55, toma(S_, .40)), (3.55, 3.90, toma(BAN_ALTO, .30)), (4.10, 4.40, mano((-.170, .700, -.150), 'pecho', None, codo=(1, .5, -.6))), (4.40, 4.6, m_lado(-1)))
    clava = campana(t, 1.32, .08); orgu = pulso(t, 1.50, 1.80, 3.20, 3.50); canta = pulsos(t, (2.00, .40, .9), (2.48, .32, .8), (2.86, .58, 1.1))
    return q_(bandera=L if .25 < t < 4.5 else None, manos=dict(D=cadena(t, m_lado(1), (1.45, 1.75, dict(JARRA['D'])), (3.30, 3.60, m_lado(1))), I=hI),
              cadg=(4*clava - 6*orgu, -4 + 6*sube(t, .3, .7)*(1 - orgu), 2), pecho=(-1 + 10*clava - 12*orgu + 3*canta, 5, -3), cab=(2 - 16*orgu - 8*canta, -4 - 10*sube(t, .4, .8)*(1 - sube(t, 1.3, 1.6)), 4), cuello=(-6*orgu, 0, 0), estira=.020*orgu,
              cad=(0, -.012*clava, 0), aplasta=1 - .03*clava + .02*orgu, respira=.3 + .7*orgu, boca=2 + 30*canta + 3*temb(t, 9)*canta, feliz=(.9*orgu*(1 - canta*.6), .9*orgu*(1 - canta*.6)), parp=(.5*canta, .5*canta), cejas=((.012*orgu, -8*orgu),)*2,
              orejas=((4 + 10*orgu, 6), (2 + 10*orgu, 8)), cola=dict(sube=20*orgu), pika=dict(asoma=.5 + .5*orgu, saluda=orgu, mira=(10, 10*orgu)), tela=10 + 14*seno(t, .8), viento=.8 + 1.2*orgu,
              fx=junta(polvo(t, 1.32, V(-.17, .02, .33), 0, 4, .20, .6, .45), notas(t, 2.0, 1.4, (.03, 1.00, .26))))

T_FRI = 3.8
def p_frio(t):
    """Hace frío allá arriba: se frota los mitones, sopla adentro (sale vaho), tirita y zapatea. La pica se mete en la mochila."""
    fr = pulso(t, .15, .40, 1.40, 1.60); fro = math.sin(t*TAU*4.4)*fr; so = pulso(t, 1.55, 1.75, 2.35, 2.55); ti = pulso(t, 2.45, 2.60, 3.30, 3.55); zz = math.sin(t*TAU*5.5)*ti
    M_JUNTAS = dict(D=mano((.040 + .024*fro, .430, .210), 'pecho', None, codo=(1, -.3, -.7)), I=mano((-.040 + .024*fro, .430 - .010*fro, .210), 'pecho', None, codo=(1, -.3, -.7)))
    M_BOCA = dict(D=mano((.044, .600, .190), 'pecho', None, codo=(1, -.3, -.6)), I=mano((-.044, .600, .190), 'pecho', None, codo=(1, -.3, -.6)))
    M_ABRAZA = dict(D=mano((-.100, .420, .130), 'pecho', None, codo=(1, -.2, -.6)), I=mano((.100, .420, .130), 'pecho', None, codo=(1, -.2, -.6)))
    ma = LADOS if t < .15 else (mezcla_manos(LADOS, M_JUNTAS, fr) if t < 1.50 else (mezcla_manos(M_JUNTAS, M_BOCA, so) if t < 2.45 else mezcla_manos(M_BOCA, M_ABRAZA, ti) if t < 3.3 else mezcla_manos(LADOS, M_ABRAZA, ti)))
    sop = pulsos(t, (1.85, .22, 1), (2.15, .22, 1))
    return q_(manos=ma, pies=dict(D=pie(.014, .020*max(0, zz), .022, 8*max(0, zz), 14), I=pie(-.018, .020*max(0, -zz), -.012, 8*max(0, -zz), -18)), cad=(.004*zz, -.010*ti - .006*abs(zz), 0), cadg=(4*fr, -4, 2 + 3*zz),
              pecho=(6*fr + 6*so + 4*ti + 1.5*temb(t, 15)*ti, 5, -3), cab=(10*fr + 12*so + 3*temb(t, 15)*ti, -4 + 6*fro, 4 + 3*temb(t, 13)*ti), boca=2 + 16*sop + 3*temb(t, 15)*ti, parp=(.4*sop + .3*ti, .4*sop + .3*ti), ceno=(-6*ti, -6*ti), cejas=((.010*ti, -12*ti),)*2,
              orejas=((-14*ti - 6*so, 14*ti), (-14*ti - 6*so, 14*ti)), aplasta=1 - .03*ti, pika=dict(asoma=1 - .9*pulso(t, .3, .6, 3.2, 3.6), susto=.3*ti), viento=.8, fx=vaho(t, 1.85, (0, .60, .30), (0, .02, .14), 2, .30, .70))

T_BRU = 3.8
def p_brujula(t):
    """Revisa la brújula: la levanta del mosquetón, la mira, le da golpecitos (no le cree), se encoge de hombros y apunta para allá."""
    le = pulso(t, .20, .50, 2.30, 2.65); tap = pulsos(t, (1.05, .12, 1), (1.30, .12, 1), (1.55, .12, 1)); enc = pulso(t, 1.85, 2.00, 2.20, 2.40); ap = pulso(t, 2.55, 2.85, 3.40, 3.70)
    w = le; brj = None if w < .02 else [(1 - w, BRU_REPOSO), (w, BRU_MIRA)]
    hI = cadena(t, m_lado(-1), (.10, .40, mano((-.010, .440, .230), 'pecho', None, codo=(1, -.4, -.7))), (2.30, 2.65, m_lado(-1)))
    hD = cadena(t, m_lado(1), (.80, 1.00, mano((.040, .510 + .016*tap, .250), 'pecho', None, codo=(1, -.4, -.6))), (1.75, 1.90, mano((.210, .400, .110), 'pecho', None, codo=(1, .2, -.5))), (2.55, 2.85, mano((.380, .560, .300), 'pecho', None, codo=(1, -.3, -.3))), (3.40, 3.70, m_lado(1)))
    return q_(brujula=brj, manos=dict(D=hD, I=hI), hombros=((0, .020*enc, 0), (0, .020*enc, 0)),
              cab=(18*le - 10*enc - 4*ap, -4 + 6*enc + 30*ap, 4 - 8*enc + 4*ap), cuello=(8*le, 8*ap, 0), pecho=(4*le, 5 + 14*ap, -3), mira=(10*ap, -18*le), ceno=(10*le*(1 - enc), 10*le*(1 - enc)), cejas=((.016*enc - .004*le, 10*le - 16*enc), (.016*enc, -16*enc)),
              boca=2 + 8*enc + 6*ap, parp=(parpadea(t, .5, 3.5), parpadea(t, .5, 3.5)), orejas=((4 - 10*enc, 6), (2 - 10*enc, 8)), pika=dict(asoma=.6 + .4*ap, mira=(30*ap, 0), ladea=10*enc), tela=8 + 8*seno(t, 1.2))

T_DOR = 4.0
def p_duerme(t):
    """Duerme parada, con las gafas bajadas de antifaz y la cabeza que se le cae; la pica también duerme en la mochila."""
    b = resp(t, T_DOR/2); ca = .5 + .5*math.sin(TAU*t/T_DOR)
    return q_(pies=JUNTOS, cad=(.004, -.016 + .004*b, 0), cadg=(4, 0, -2), pecho=(8 + 2*b, 0, 2), cab=(22 + 10*ca + 3*b, -8, 8 + 4*ca), cuello=(10, 0, 0), parp=(1, 1), boca=4 + 4*b, gafas=1.0, respira=.4 + .6*b, manos=dict(D=mano((.080, .330, .190), 'pecho', None), I=mano((-.080, .330, .190), 'pecho', None)),
              orejas=((-18, 10), (-18, 10)), pika=dict(asoma=.55, duerme=1.0, ladea=14 + 6*b), viento=.3, fx=zetas(t, T_DOR, (.05, 1.04, .10)))


# ------------------------------------------------------------------------------ andar
T_CAM = .84; D_CAM = .36
def p_caminar(t):
    """Camina con paso firme de cabra: cada pezuña se planta y el cuerpo da un saltito; los brazos van al revés de las piernas."""
    a = TAU*t/T_CAM; s, c = math.sin(a), math.cos(a); u = (t/T_CAM) % 1.0
    def pp(f, x, g):
        w = (u + f) % 1.0
        if w < .5: z = (.5 - w/.5)*D_CAM; al = 0.0; ta = 0.0
        else: k = (w - .5)/.5; z = (k - .5)*D_CAM; al = math.sin(math.pi*k)*.060; ta = -22*math.sin(math.pi*k)
        return pie(x, al, z - D_CAM*.5 + .012, ta, g)
    return q_(pies=dict(D=pp(0, .012, 8), I=pp(.5, -.016, -10)), cad=(.010*s, -.008 + .016*abs(c), 0), cadg=(6, -4 + 8*s, 2 + 4*s), pecho=(4, 5 - 8*s, -3 - 4*s), cab=(-2 + 3*abs(c), -4 + 5*s, 4 - 4*s), cuello=(3*c, 0, 0),
              manos=dict(D=m_lado(1, .330 + .012*s, .098 - .070*s), I=m_lado(-1, .330 - .012*s, .098 + .070*s)), cola=dict(sube=4*abs(c)), orejas=((4 - 4*abs(c), 6), (2 - 4*abs(c), 8)), pika=dict(asoma=.8, ladea=-8*s), aplasta=1 - .02*abs(c), parp=(parpadea(t, .6),)*2, moch=abs(c))

T_COR = .48; D_COR = .80
def p_correr(t):
    """Corre a saltos, como bajando un cerro: pasos largos que casi vuelan, la bufanda flameando y la pica agarrada al gorrito."""
    a = TAU*t/T_COR; s, c = math.sin(a), math.cos(a); u = (t/T_COR) % 1.0
    def pp(f, x, g):
        w = (u + f) % 1.0
        if w < .42: z = (.5 - w/.42)*D_COR; al = 0.0; ta = 0.0
        else: k = (w - .42)/.58; z = (k - .5)*D_COR; al = math.sin(math.pi*k)*.110; ta = -36*math.sin(math.pi*k)
        return pie(x, al, z + .040, ta, g)
    return q_(pies=dict(D=pp(0, .016, 6), I=pp(.5, -.016, -6)), cad=(.008*s, .010 + .026*abs(c), .012), cadg=(16, -3 + 6*s, 5*s), pecho=(12, 4 - 6*s, -4*s), cab=(-16, -4 + 3*s, -4*s), cuello=(-10, 0, 0),
              manos=dict(D=mano((.190, .400 + .050*s, .040 - .150*s), 'pecho', None, codo=(1, .3, -.8)), I=mano((-.190, .400 - .050*s, .040 + .150*s), 'pecho', None, codo=(1, .3, -.8))), orejas=((-14, 26), (-14, 26)), cola=dict(sube=16),
              pika=dict(asoma=.6, susto=.4, ladea=-10*s), viento=3.0, tela=20 + 16*math.sin(a*2), aplasta=1 - .03*abs(c), boca=8, mira=(0, 4), moch=abs(c)*1.5)

T_RET = .80; A_RET = .060
def p_retrocede(t):
    """Retrocede a saltitos, de frente, con los cuernos bajos apuntándote."""
    u = (t/T_RET) % 1.0; w = (2*u) % 1.0; h = math.sin(math.pi*w); z = A_RET*(.5 - w)
    return q_(pies=dict(D=pie(.014, .030*h, .022 + z, -10*h, 14), I=pie(-.018, .030*h, -.012 + z, -10*h, -18)), cad=(0, -.010 + .040*h, 0), aplasta=1 + .04*h - .05*(1 - h)**8, cadg=(8, -4, 2), pecho=(8, 5, -3), cab=(16, -4, 4), cuello=(6, 0, 0),
              mira=(0, 16), ceno=(16, 16), cejas=((-.006, 16),)*2, boca=4, orejas=((-10, 20), (-10, 20)), manos=dict(D=m_lado(1, .350, .130, .230, (1, .3, -.6)), I=m_lado(-1, .350, .130, .230, (1, .3, -.6))), pika=dict(asoma=.2), moch=h)


# ------------------------------------------------------------------------------ combate
T_VIO = 1.6
def p_te_vio(t):
    """¡Te vio!: respingo, las orejas para arriba, la pica se esconde en la mochila de un salto; baja los cuernos y raspa el suelo."""
    sal = campana(t, .14, .09); al = pulso(t, .06, .18, .55, .80); ba = pulso(t, .60, .85, 1.30, 1.55); ras = campana(t, 1.00, .10)
    return q_(raiz=(0, .050*sal, 0), aplasta=1 + .06*sal, cab=(-8*al + 18*ba, 0, 0), cuello=(-6*al + 8*ba, 0, 0), estira=.040*al, pecho=(-6*al + 8*ba, 5, -3), abre=1 + .14*al, pup=1 - .30*al, boca=2 + 20*al, cejas=((.020*al - .010*ba, -14*al + 18*ba),)*2, ceno=(18*ba, 18*ba),
              orejas=((30*al - 10*ba, -6*al + 20*ba), (30*al - 10*ba, -6*al + 20*ba)), cola=dict(sube=24*al), pies=dict(D=pie(.014, .030*ras, .022 - .040*ras, 10*ras, 14), I=PIES['I']),
              manos=dict(D=cadena(t, m_lado(1), (.08, .20, m_lado(1, .420, .100, .260)), (.70, 1.0, m_lado(1, .350, .130, .230, (1, .3, -.6)))), I=cadena(t, m_lado(-1), (.08, .20, m_lado(-1, .420, .100, .260)), (.70, 1.0, m_lado(-1, .350, .130, .230, (1, .3, -.6))))),
              pika=dict(asoma=1 - sube(t, .10, .30), susto=1.0, salta=campana(t, .12, .06)), fx=junta(aviso(t, .08, (0, 1.24, .02)), polvo(t, 1.02, V(.02, .02, .10), 0, 2, .14, .45, .40)))

T_CAB = 1.0
def p_cabezazo(t):
    """Cabezazo: se echa atrás tomando impulso y embiste con la cabeza gacha, los dos cuernos por delante; queda temblando un instante."""
    pr = pulso(t, .04, .30, .36, .42); ga = float(ks(t, (0, 0), (.36, 0), (.46, 1, 'a'), (.62, 1), (.86, 0, 'd'), (1.0, 0))); tr = temb(t, 22)*campana(t, .52, .08)
    return q_(cadg=(-10*pr + 22*ga, -4, 2), pecho=(-12*pr + 18*ga, 5, -3), cab=(-14*pr + 30*ga + 3*tr, -4, 4 + 4*tr), cuello=(-8*pr + 14*ga, 0, 0), cad=(0, -.010 - .016*pr, -.030*pr + .080*ga), estira=.02*ga,
              pies=dict(D=pie(.014, 0, .022 + .110*ga, 0, 14), I=pie(-.018, 0, -.040, 0, -18)), boca=2 + 14*pr, ceno=(22, 22), cejas=((-.010, 22),)*2, parp=(.15 + .4*ga, .15 + .4*ga), mira=(0, 20*ga), aplasta=1 - .04*pr,
              manos=dict(D=m_lado(1, .330 + .040*ga, .030 - .060*ga, .220), I=m_lado(-1, .330 + .040*ga, .030 - .060*ga, .220)), orejas=((-6*pr - 16*ga, 20 + 10*ga), (-6*pr - 16*ga, 20 + 10*ga)), cola=dict(sube=-8*pr + 20*ga), pika=dict(asoma=0.0),
              viento=2*ga, fx={} if PARA_JUEGO else estrella_golpe(t, .47, V(-.02, .74, .70)))

T_GAN = 1.1
def p_gancho(t):
    """Gancho de piolet: gira el cuerpo, baja la cabeza al costado y la levanta de un tirón, enganchando con el cuerno-piolet hacia arriba."""
    pr = pulso(t, .04, .34, .40, .46); ga = float(ks(t, (0, 0), (.40, 0), (.52, 1, 'a'), (.68, 1), (.92, 0, 'd'), (1.1, 0)))
    return q_(cadg=(6*pr - 4*ga, -4 + 24*pr - 26*ga, 2 + 6*pr - 8*ga), pecho=(10*pr - 10*ga, 5 + 20*pr - 24*ga, -3 + 10*pr - 16*ga), cab=(26*pr - 30*ga, -4 + 16*pr - 20*ga, 4 + 34*pr - 40*ga), cuello=(10*pr - 10*ga, 6*pr, 0),
              cad=(0, -.012*pr + .010*ga, .040*ga), pies=dict(D=pie(.020, 0, .060*ga, 0, 20), I=pie(-.024, 0, -.030, 0, -24)), boca=2 + 12*ga, ceno=(22, 22), cejas=((-.010, 22),)*2, parp=(.15, .15), mira=(-14*pr + 14*ga, 10*pr - 16*ga),
              manos=dict(D=m_lado(1, .350, .100 - .080*pr, .230), I=m_lado(-1, .350 + .060*ga, .100 + .100*ga, .230)), orejas=((-10*pr, 20), (-10*pr, 20)), pika=dict(asoma=0.0), viento=2*ga,
              fx={} if PARA_JUEGO else estrella_golpe(t, .55, V(-.20, 1.08, .52)))

T_GAR = 2.6; GARFIO_A = V(0, .55, 2.10)
def cuerda_fx(e, a, b, flojo, onda=0.0, fase=0.0, desde=0, hasta=None):
    """Los tramos de la cuerda entre a y b, colgando (flojo) y ondulando; cada tramo apunta al siguiente."""
    out = {}; n = CA_N = 16; a, b = np.asarray(a, float), np.asarray(b, float); L = float(np.linalg.norm(b - a)); k = max(.55, min(1.35, L/(n*.142)))
    P = []
    for i in range(n + 1):
        u = i/n; q = mz(a, b, u) - Y*flojo*4*u*(1 - u) + X*onda*math.sin(u*TAU*1.5 - fase)*math.sin(math.pi*u); P.append(q)
    for i in range(n):
        if hasta is not None and i >= hasta: break
        d = P[i + 1] - P[i]; out[f'FxCuerda{i}'] = dict(p=(P[i] + P[i + 1])/2, g=lleva(Z_, uni(d)), s=k)
    return out

def p_garfio(t):
    """El garfio: hace girar la cuerda con el garfio sobre la cabeza, lo lanza, engancha y te trae de dos tirones; recoge la cuerda."""
    gi = pulso(t, .10, .30, .78, .86); lanza = sube(t, .84, 1.10); tira = pulsos(t, (1.40, .30, 1), (1.85, .30, 1)); rec = sube(t, 2.10, 2.45); a_ = TAU*t*2.6
    giro_m = V(.060*math.cos(a_), .860 + .020*math.sin(a_*2), .060*math.sin(a_) + .040)
    hD = cadena(t, m_lado(1), (.06, .26, mano(tuple(giro_m), 'pecho', None, codo=(1, -.4, -.4))), (.80, .92, mano((.150, .640, .360), 'pecho', None, codo=(1, -.4, -.3))), (1.10, 1.25, mano((.150, .440, .260), 'pecho', None, codo=(1, -.3, -.6))), (2.30, 2.55, m_lado(1)))
    if .26 < t < .80: hD = mano(tuple(giro_m), 'pecho', None, codo=(1, -.4, -.4))
    hI = cadena(t, m_lado(-1), (1.10, 1.25, mano((.030, .420, .300), 'pecho', None, codo=(1, -.3, -.6))), (2.30, 2.55, m_lado(-1)))
    tir = tira
    def fx(e):
        out = {}
        mano_d = e.pos['ManoD'] + e.W['ManoD'] @ (e.palma['D'] - e.P['ManoD'])
        if .14 < t < .86:          # gira: el garfio da vueltas sobre la cabeza con un tramo de cuerda
            g = mano_d + V(.32*math.cos(a_*1.0), .10 + .05*math.sin(a_), .32*math.sin(a_*1.0)); out.update(cuerda_fx(e, mano_d, g, .02, 0, 0, hasta=4)); out['FxGarfio'] = dict(p=g, g=lleva(Z_, uni(g - mano_d)), s=1.0)
        elif .86 <= t < 2.45:
            lj = GARFIO_A + V(0, .05*math.sin(t*6), 0); w = lanza*(1 - rec)
            g = mz(mano_d, lj, min(1, w*1.0)) + V(0, .45*math.sin(math.pi*min(1, lanza))*(1 - lanza)*0, 0)
            if lanza < 1: g = mz(mano_d, lj, lanza) + V(0, .35*math.sin(math.pi*lanza), 0)
            if rec > 0: g = mz(lj, mano_d, rec**1.5) + V(0, .20*math.sin(math.pi*rec), 0)
            fl = .10*(1 - lanza) + .04*(1 - tir) + .02 - .02*tir; n_ = 16 if rec < .02 else max(1, int(round(16*(1 - rec))))
            out.update(cuerda_fx(e, mano_d, g, fl*(1 + 2*rec), .03*(1 - lanza) + .02*tir, t*14, hasta=n_)); out['FxGarfio'] = dict(p=g, g=lleva(Z_, uni(g - mano_d)) if rec < .9 else giro(0, 0, 0), s=1.0 - suave(lim((rec - .85)/.15)))
        return out
    return q_(manos=dict(D=hD, I=hI), cadg=(-6*gi + 10*lanza*(1 - lanza)*2 - 10*tir, -4 - 6*gi + 10*lanza - 10*tir, 2), pecho=(-6*gi + 12*lanza*(1 - rec) - 14*tir, 5 + 14*lanza*(1 - rec), -3), cab=(-10*gi + 4*lanza, -4 - 10*lanza*(1 - rec), 4), cuello=(-4*gi, 0, 0),
              cad=(0, -.010*tir, -.040*tir), pies=dict(D=pie(.014, 0, .022 + .060*lanza*(1 - rec), 0, 14), I=pie(-.018, 0, -.040, 0, -18)), boca=2 + 16*gi*abs(math.sin(t*8)) + 14*tir, ceno=(20, 20), cejas=((-.008, 20),)*2, mira=(0, -12*gi + 4*lanza),
              orejas=((-6, 20), (-6, 20)), pika=dict(asoma=.0 + .4*pulso(t, 1.2, 1.4, 2.2, 2.5), susto=.6), viento=.8 + 1.5*gi, fx=fx)

T_SAL = 2.8; MARCA_S = V(0, .004, 1.55)
def p_salto(t):
    """Salto de cumbre: se agacha, raspa el suelo, se baja las gafas, salta altísimo hacia adelante, encoge las patas arriba y cae con las
    dos pezuñas donde marca el suelo: nieve, piedras y una grieta. Vuelve a su lugar a saltitos."""
    ag = pulso(t, .05, .40, .52, .60); ras = campana(t, .22, .08); gaf = sube(t, .30, .44)*(1 - sube(t, 2.10, 2.35))
    T0, T1 = .58, 1.38; u = lim((t - T0)/(T1 - T0)); vuelo = 0.0 < u < 1.0; fl = 1.0 if vuelo else 0.0
    y = 1.20*4*u*(1 - u) if T0 < t < T1 else 0.0; z = MARCA_S[2]*u if t < T1 else MARCA_S[2]*(1 - sube(t, 1.80, 2.60))
    hop = .06*math.sin(math.pi*lim((t - 1.85)/.22)) + .06*math.sin(math.pi*lim((t - 2.12)/.22)) + .05*math.sin(math.pi*lim((t - 2.38)/.20))
    cae_ = campana(t, T1, .10); tuck = math.sin(math.pi*u) if vuelo else 0.0; estira = sube(t, 1.05, 1.30)*fl
    girar = (-20*tuck + 26*estira*fl, 0, 0) if vuelo else (0, 0, 0)
    pies_v = dict(D=pie(.020, .110*tuck - .040*estira, -.030 + .060*estira, -40*tuck, 10, 0, en='cadera'), I=pie(-.020, .110*tuck - .040*estira, -.030 + .060*estira, -40*tuck, -10, 0, en='cadera')) if vuelo and .15 < u < .92 else dict(D=pie(.014, .030*ras, .022 - .050*ras, 12*ras, 14), I=PIES['I'])
    if vuelo and (u <= .15 or u >= .92): pies_v = PIES
    brazos = dict(D=mano((.260, .640 - .200*estira, .050 + .100*estira), 'pecho', None, codo=(1, .4, -.4)), I=mano((-.260, .640 - .200*estira, .050 + .100*estira), 'pecho', None, codo=(1, .4, -.4))) if vuelo else dict(D=m_lado(1, .350 + .06*cae_, .130, .250, (1, .3, -.6)), I=m_lado(-1, .350 + .06*cae_, .130, .250, (1, .3, -.6)))
    imp = V(0, .02, MARCA_S[2] + .05)
    fx = junta({} if PARA_JUEGO else marca(t, .20, T1, MARCA_S), polvo(t, T1, imp, 0, 8, .55, 1.2, .60), rocas(t, T1, imp, 6, 1.0), nieve(t, T1 + .02, imp, 6, 1.3, .7), grieta(t, T1, MARCA_S + V(0, .002, 0), 1.3), estrella_golpe(t, T1 + .02, imp + V(0, .26, 0), 1.4))
    return q_(raiz=(0, y + hop, z), girar=girar, eje=(0, .42, 0), cad=(0, -.050*ag - .030*cae_, 0), aplasta=1 - .10*ag - .12*cae_ + .05*tuck, cadg=(10*ag + 8*tuck, -4, 2), pecho=(10*ag - 6*tuck, 5, -3), cab=(14*ag - 14*tuck + 10*estira, -4, 4), cuello=(6*ag, 0, 0),
              pies=pies_v, manos=brazos, gafas=gaf, ceno=(24, 24), cejas=((-.010, 24),)*2, boca=2 + 20*tuck + 26*cae_, mira=(0, 14*estira), parp=(.1, .1), orejas=((-10 + 30*tuck, 26*tuck), (-10 + 30*tuck, 26*tuck)), cola=dict(sube=30*tuck),
              pika=dict(asoma=.5*tuck, susto=1.0, salta=.4*cae_), viento=1 + 4*fl, tela=30*fl, moch=2*cae_, fx=fx)


# ------------------------------------------------------------------------------ recibir
T_GOL = .60
def p_golpe(t):
    g = float(ks(t, (0, 0), (.06, 1, 'd'), (.60, 0, 's')))
    return q_(cad=(0, -.010*g, -.030*g), cadg=(-12*g, -4, 2), pecho=(-14*g, 5, -3 + 6*g), cab=(-18*g, 10*g, 10*g), parp=(.9*g, .9*g), ceno=(10*g, 10*g), boca=2 + 24*g, aplasta=1 - .04*g, orejas=((-12 - 20*g, 22 + 10*g), (-12 - 20*g, 22 + 10*g)), pika=dict(asoma=0.0, susto=g), moch=g, fx=nieve(t, .04, V(0, .55, .12), 3, .56, .3))

T_FUE = 1.05
def p_golpe_fuerte(t):
    g = float(ks(t, (0, 0), (.07, 1, 'd'), (.45, .7), (1.05, 0, 's'))); paso = pulso(t, .10, .25, .70, .95)
    return q_(raiz=(0, 0, -.10*paso), cad=(0, -.016*g, -.040*g), cadg=(-22*g, -4, 6*g), pecho=(-20*g, 5, -3 + 10*g), cab=(-24*g, 14*g, 14*g), parp=(.9*g, .9*g), boca=2 + 32*g, abre=1 + .1*g, aplasta=1 - .06*campana(t, .12, .08),
              manos=dict(D=cadena(t, m_lado(1), (.04, .12, m_lado(1, .460, .040, .280)), (.6, .95, m_lado(1))), I=cadena(t, m_lado(-1), (.04, .12, m_lado(-1, .460, .040, .280)), (.6, .95, m_lado(-1)))), gafas=.3*campana(t, .16, .12),
              orejas=((-26*g, 16*g), (-26*g, 16*g)), pika=dict(asoma=.5*campana(t, .3, .2), susto=1.0, salta=campana(t, .14, .08)), moch=2*g, fx=nieve(t, .05, V(0, .55, .12), 5, 1.0, .5, 1))

T_ATU = 1.6
def p_aturdida(t):
    """Aturdida: se tambalea con los ojos en espiral y tres estrellas que le dan vueltas entre los cuernos; la pica, mareada, se ladea."""
    a = TAU*t/T_ATU; s = math.sin(a)
    est = {f'FxEstrella{i}': dict(p=V(.22*math.sin(a + TAU*i/3), 1.14 + .03*math.sin(2*a + i), .22*math.cos(a + TAU*i/3)), g=(0, math.degrees(a)*2, 0), s=.55) for i in range(3)}
    return q_(cad=(.020*s, -.010, 0), cadg=(0, -4 + 8*s, 8*s), pecho=(4, 5, -10*s), cab=(10, -4 + 14*math.sin(a + 1), 18*math.sin(a + .5)), mareo=1.0, boca=16, lengua=1.0, parp=(.1, .1), pies=dict(D=pie(.024, 0, .022, 0, 20), I=pie(-.032, 0, -.012, 0, -26)),
              manos=dict(D=m_lado(1, .330 + .03*s, .100), I=m_lado(-1, .380 - .03*s, .060, .250)), orejas=((-20 + 10*s, 10), (-20 - 10*s, 10)), pika=dict(asoma=.7, ladea=20*math.sin(a + 2), mira=(30*s, 0)), fx=est, ritmo=dict(BASE['ritmo'], mareo=TAU*2/T_ATU, lengua=TAU*3/T_ATU))

T_BAI = 3.6
def p_baila(t):
    """Te ganó: canta a la tirolesa con las manos en la boca y zapatea con las pezuñas; la pica sale y la acompaña saludando."""
    a = TAU*t*4/T_BAI; s, c = math.sin(a), math.cos(a); h = abs(s); canta = pulsos(t, (.30, .55, .9), (1.05, .55, .9), (1.80, .55, .9), (2.55, .85, 1.15))
    M_BOCA = dict(D=mano((.080, .640, .270), 'pecho', None, codo=(1, -.2, -.3)), I=mano((-.080, .640, .270), 'pecho', None, codo=(1, -.2, -.3)))
    return q_(raiz=(0, .030*h, 0), pies=dict(D=pie(.014, .040*max(0, s), .022, 20*max(0, s), 14), I=pie(-.018, .040*max(0, -s), -.012, 20*max(0, -s), -18)), cadg=(0, -4 + 12*s, 8*s), pecho=(-6, 5 - 8*s, -8*s), cab=(-18 - 4*c, -4 + 10*s, 12*s), cuello=(-6, 0, 0), estira=.02,
              manos=M_BOCA, boca=2 + 30*canta, feliz=(.92, .92), aplasta=1 + .03*h, orejas=((14 + 10*s, 0), (14 - 10*s, 0)), cola=dict(sube=20 + 10*h), pika=dict(asoma=1.0, saluda=1.0, salta=.4*h, ladea=12*c), tela=16 + 10*math.sin(a),
              fx=notas(t, .30, 3.0, (.02, 1.02, .30), .45, 3), moch=h)

T_MUE = 2.8
def bandera_muerte(t):
    """La pica saca la banderita de la mochila, da un salto con ella y la deja clavada arriba de la mochila: cumbre."""
    if t < 1.20: return None
    return cadena(t, BAN_REPOSO, (1.20, 1.45, lugar('mundo', (-.070, .860, .420), (30, 0, 20))), (1.45, 1.70, lugar('mundo', (-.050, .470, .470), (0, 0, 5))))

def p_muerte(t):
    """Cae de bruces, con la mochila para arriba. La pica sale, saca la banderita y se la clava en la mochila, como en una cumbre, y la saluda."""
    c = float(ks(t, (0, 0), (.30, 0), (.85, 1, 'a'), (1.0, .93, 's'), (1.12, 1.0, 's'))); tam = campana(t, .10, .10)
    return q_(girar=(84*c, 0, 0), eje=(0, .05, .14), raiz=(0, .03*campana(t, 1.00, .06), .02*c), cad=(0, 0, 0), cadg=(0, 0, 0), pecho=(10*tam, 0, 0), cab=(-20*tam - 18*c, 0, 6*c), cuello=(-10*c, 0, 0), boca=2 + 26*tam + 12*c, parp=(.9*tam, .9*tam), equis=sube(t, .95, 1.10), lengua=sube(t, 1.0, 1.2),
              pies=dict(D=pie(.030, .060*c, -.200*c, 40*c, 14, 0, en='cadera') if c > .4 else PIES['D'], I=pie(-.030, .040*c, -.180*c, 30*c, -18, 0, en='cadera') if c > .4 else PIES['I']),
              manos=dict(D=m_lado(1, .500*c + .330*(1 - c), .160 + .100*c, .260), I=m_lado(-1, .500*c + .330*(1 - c), .160 + .100*c, .260)), gafas=.6*sube(t, .85, 1.0), orejas=((-24*c, 10), (-24*c, 10)),
              bandera=bandera_muerte(t), tela=10*seno(t, 1.0) + 6, pika=dict(asoma=sube(t, 1.0, 1.25), salta=campana(t, 1.15, .10) + .3*campana(t, 1.75, .08), mira=(20, 84*c), saluda=pulso(t, 1.95, 2.10, 2.65, 2.80)),
              fx=junta(polvo(t, .98, V(0, .02, .55), 0, 6, .40, 1.0, .5), nieve(t, 1.0, V(0, .10, .55), 4, 1.2, .4, 2)))

T_DRR = 2.0
def p_derrotada(t):
    """Derrotada: de bruces con la banderita clavada en la mochila; una pezuña le tiritea y la pica sigue saludando."""
    tir = .5*campana(t, .62, .07) + .7*campana(t, .80, .07) + .4*campana(t, .96, .06)
    return q_(girar=(84, 0, 0), eje=(0, .05, .14), raiz=(0, 0, .02), cad=(0, 0, 0), cadg=(0, 0, 0), cab=(-18, 0, 6), cuello=(-10, 0, 0), boca=14, equis=1.0, lengua=1.0, gafas=.6,
              pies=dict(D=pie(.030, .060, -.200, 40 + 20*tir, 14, 0, en='cadera'), I=pie(-.030, .040, -.180, 30, -18, 0, en='cadera')), manos=dict(D=m_lado(1, .500, .260, .260), I=m_lado(-1, .500, .260, .260)), orejas=((-24, 10), (-24, 10)),
              bandera=bandera_muerte(T_MUE), tela=10*seno(t, 1.0) + 6, pika=dict(asoma=1.0, saluda=1.0, mira=(20, 84)))


# ------------------------------------------------------------------------------ solo para el juego
T_GUA = 1.2
def p_guardia(t):
    """En guardia: agachada, la cabeza baja con los cuernos al frente, las orejas atrás y una pezuña que raspa de vez en cuando."""
    a = TAU*t/T_GUA; s1, c2 = math.sin(a), math.cos(2*a); ras = campana(t, .70, .10)
    return q_(pies=dict(D=pie(.030, .020*ras, .030 - .040*ras, 4 + 8*ras, 20), I=pie(-.030, 0, -.040, 4, -20)), aplasta=1 + .014*c2, cad=(.006*s1, -.026 + .008*c2, 0), cadg=(10, -4 + 2*s1, 2*s1), pecho=(10, 4, -2 - 2*s1), cab=(14, -4, 3), cuello=(6, 0, 0),
              manos=dict(D=m_lado(1, .350, .130, .240, (1, .3, -.6)), I=m_lado(-1, .350, .130, .240, (1, .3, -.6))), boca=6 + 3*c2, ceno=(22, 22), cejas=((-.008, 20),)*2, parp=(.12, .12), mira=(0, 16), orejas=((-12, 22), (-12, 22)), cola=dict(sube=10), pika=dict(asoma=.0), respira=.5 + .4*c2)

def _funde(a, b, w):
    """Mezcla dos posturas (o partes de una): números y listas se interpolan; lo que no se puede mezclar cambia a la mitad."""
    if isinstance(b, dict) and isinstance(a, dict): return {k: (_funde(a[k], v, w) if k in a and k != 'fx' else v) for k, v in b.items()}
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
def desde_quieta(f, entra=.0, sale=.0, T=None):
    """Que el clip salga de la postura de Idle (y vuelva a ella) sin salto: mezcla con la de Idle al principio y al final."""
    def g(t):
        p = f(t); w = 1.0
        if entra: w = min(w, suave(t/entra))
        if sale and T: w = min(w, suave((T - t)/sale))
        return p if w >= 1 else _funde(p_idle(0.0), p, w)
    g.__doc__ = f.__doc__; return g

CLIPS = [('Idle_loop', T_IDLE, p_idle), ('Catalejo', T_CAT, p_catalejo), ('Cumbre', T_CUM, p_cumbre), ('Frio', T_FRI, p_frio), ('Brujula', T_BRU, p_brujula), ('Duerme_loop', T_DOR, p_duerme),
         ('Caminar_loop', T_CAM, p_caminar), ('Correr_loop', T_COR, p_correr), ('Retrocede_loop', T_RET, p_retrocede),
         ('Te_vio', T_VIO, desde(p_te_vio, p_idle, .06, .30, T_VIO, p_guardia)), ('Cabezazo', T_CAB, desde(p_cabezazo, p_guardia, .10, .20, T_CAB)), ('Gancho', T_GAN, desde(p_gancho, p_guardia, .10, .20, T_GAN)),
         ('Garfio', T_GAR, desde(p_garfio, p_guardia, .12, .25, T_GAR)), ('Salto_cumbre', T_SAL, desde(p_salto, p_guardia, .12, .25, T_SAL)),
         ('Golpe', T_GOL, desde(p_golpe, p_guardia, 0, .20, T_GOL)), ('Golpe_fuerte', T_FUE, desde(p_golpe_fuerte, p_guardia, 0, .25, T_FUE)), ('Guardia_loop', T_GUA, p_guardia), ('Aturdida_loop', T_ATU, p_aturdida), ('Baila', T_BAI, desde_quieta(p_baila, .30, .30, T_BAI)), ('Muerte', T_MUE, desde_quieta(p_muerte, .10)), ('Derrotada_loop', T_DRR, p_derrotada)]
CLIPS_JUEGO = CLIPS

def prep(m):
    """Los lugares de reposo del catalejo y la bandera, medidos en el modelo."""
    global CAT_REPOSO, BAN_REPOSO, BRU_REPOSO
    CAT_REPOSO = lugar('Mochila', tuple(m.piezas['Catalejo']['pivote'])); BAN_REPOSO = lugar('Mochila', tuple(m.piezas['Bandera']['pivote'])); BRU_REPOSO = lugar('pecho', tuple(m.piezas['Brujula']['pivote']))

def animar(m, solo=None, lista=None):
    prep(m); a = Cabra(m); r = Resortes(a, CUELGA)
    for n, T, f in (lista or CLIPS):
        if solo is None or n in solo: hornear(m, r, n, T, f)
