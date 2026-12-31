"""El video del Tigre Muay Thai: quién es, sus 17 ataques contra el que sigue, el desafío con la Pantera y cómo termina. Filmado con la luz de pantera_luz.py, de noche, en el patio de la tormenta.

    python3 herramientas/tigre_video.py mirar 4 salida.jpg [escenas] [t0,t1]     cuadros chicos de cada escena
    python3 herramientas/tigre_video.py prueba <escena> 0.5,1.2 salida.jpg       cuadros enteros
    python3 herramientas/tigre_video.py rodar [escenas] | junta salida.mp4       cada escena queda en SALIDA y se puede retomar
Una escena es una animación con una o varias tomas; cada toma mueve la cámara por puntos C(segundo, giro, altura, distancia, x, y, z), con el foco en el lugar de Ocho (o en el mundo, si la escena es de los dos).
"""
import math, os, subprocess, sys, time
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI)
import numpy as np, cv2
import tigre_lamina2 as P2
from tigre_lamina2 import *
from actor import ks as claves, sube, pulso, campana, lim
import caracol_rival as RR, desafio_clips as DC
from caracol_rival import pose, en_guardia, QUIETO, GUARDIA as RG_, TIRADO, SUSTO, MAREADO, camina, mareado
NIN = os.environ.get('NIN', '/tmp/pantera_desafio.glb')          # la Pantera con sus tres animaciones del desafío y su marcha
OUT = os.environ.get('SALIDA', '/tmp/tigre_video'); W, H, FPS = 1280, 720, 30; G = AT.GOLPES; h = lambda c, i=0: G[c][i]
def C(t, g, a, d, x, y, z, *f): return (t, (g, a, d, x, y, z), *f)
def T_(*q, W=None, ojo=None, solo=False, agua=None, **luz): return dict(q=list(q), W=W, ojo=ojo, solo=solo, agua=agua, luz=luz)          # solo: sin el rival, que taparía; ojo: (corrido, altura, radio) del ojo de la tormenta; agua: cuánto llueve
def E_(texto, clip, t0, t1, *tomas, vuelta=False, **k):
    """vuelta: Ocho a la derecha, pegando hacia la izquierda (la misma escena vista desde el otro costado)."""
    e = dict(texto=texto, clip=clip, t0=t0, t1=t1, tomas=[q if isinstance(q, dict) else T_(*q) for q in tomas], **k)
    if vuelta: da = lambda w: w and (-w[0], w[1], -w[2]); e['W'] = da(e['W']); [q.update(W=da(q['W']), q=[(c[0], (-c[1][0], *c[1][1:3], -c[1][3], *c[1][4:]), *c[2:]) for c in q['q']]) for q in e['tomas']]
    return e
def est(c, *q): return [(TB.texto_estado(TB.DE[c]['estados'][i]), TB.color(TB.DE[c]['estados'][i]), a, b) for i, a, b in q]

# ------------------------------------------------------------------------------ los que no son Ocho
RONDA = dict(r=2.55, a0=-2.75, v=2.75)          # la vuelta al patio en cuatro patas: radio, desde dónde y radianes por segundo
def ronda(t): a = RONDA['a0'] + RONDA['v']*t; return RONDA['r']*math.sin(a), -.30 + RONDA['r']*math.cos(a), math.degrees(a) + 90
def r_vueltas(t):          # él corre alrededor; el muñeco lo sigue con la cabeza hasta que no da más. Está en el centro del patio
    a = math.degrees(RONDA['a0'] + RONDA['v']*t); k = sube(t, 1.2, 1.9); P = RR.mezcla(en_guardia(t), pose(SUSTO, brazo_d=(-60, 0, 30), brazo_i=(-60, 0, -30)), sube(t, .1, .3)); P = RR.mezcla(P, mareado(t), k); return [pose(P, lugar=(0, 0, 0), mira=a - 26*k, girar=(0, 0, 7*math.sin(5*t)*k))]
def r_caido(t):          # se quedó en el suelo; cuando le hacen seña, mira y empieza a pararse
    k = sube(t, 1.35, 1.75); u = sube(t, 1.9, 2.7); T1 = pose(TIRADO, ojos=5 if k < .3 else 0, boca=3 if k < .5 else 0, brazo_d=(-24 - 40*k, 0, 74 - 50*k), brazo_i=(-8 - 60*k, 0, -80 + 50*k), cuerpo=(4 + 40*k, 0, 0), cabeza=(14 + 8*k, 0, 0)); P = pose(T1, lugar=(0, -.27, 1.95), mira=180, girar=(-88 + 22*k, 0, 0), piso=False); return [P if u <= 0 else RR.se_para(t, 1.9, P, pose(en_guardia(t), lugar=(0, 0, 1.95)), .85)]
def r_perdio(t): return [pose(TIRADO, lugar=(1.35, -.27, 1.25), mira=-128, girar=(-88, 0, 0), piso=False, brazo_d=(-24, 0, 74 + 5*math.sin(2.2*t)), pierna_d=(-14 + 4*math.sin(3*t), 0, 12))]
def r_gana(t):
    """Le acertó y no lo puede creer. Cuando él lo saluda, le devuelve el saludo."""
    b = pose(RG_, cuerpo=(26, 34, 0), cabeza=(-8, -30, 0), brazo_i=(-96, 0, 4), codo_i=(-4, 0, 0), brazo_d=(-30, 0, 12), pierna_i=(-40, 0, -4), rod_i=30, ojos=2, boca=2); no = pose(QUIETO, brazo_d=(-30, 0, 10), brazo_i=(-30, 0, -10), codo_d=(-40, 0, 0), codo_i=(-40, 0, 0), ojos=1, boca=4); w = pulso(t, 5.75, 6.05, 6.35, 6.65); wai = pose(QUIETO, brazo_d=(-70, 0, -16), brazo_i=(-70, 0, 16), codo_d=(-76, 0, 0), codo_i=(-76, 0, 0), cuerpo=(26*w, 0, 0), cabeza=(16*w, 0, 0), ojos=3 if w > .4 else 0, boca=0); su = pose(no, cuerpo=(-10, 0, 0), brazo_d=(-110, 0, 20), brazo_i=(-110, 0, -20), ojos=1, boca=5); pe = pose(wai, cabeza=(20, 0, 0), ojos=0)
    Q_ = RR.claves(t, (0, b), (.30, b), (.70, en_guardia(.4)), (1.45, no), (5.3, no), (5.7, wai), (6.7, wai), (6.92, su, 'a'), (7.5, su), (8.4, no), (9.6, no), (10.2, pe), (20, pe)); z = float(claves(t, (0, 1.42), (.25, 1.42), (.8, 1.95))); return [pose({**Q_, 'ojos': int(round(Q_['ojos'])), 'boca': int(round(Q_['boca']))}, lugar=(0, 0, z))]
def r_metido(t):          # se metió entre los dos: les pegó, y recién ahora se da cuenta. En coordenadas del mundo
    PU = pose(RG_, cuerpo=(26, 34, 0), cabeza=(-8, -30, 0), brazo_i=(-96, 0, 4), codo_i=(-4, 0, 0), pierna_i=(-40, 0, -4), rod_i=30, ojos=2, boca=2); k = sube(t, .05, .4); q = sube(t, .55, .8); u = sube(t, 1.2, 1.45); P = RR.mezcla(PU, en_guardia(t), k); P = RR.mezcla(P, pose(QUIETO, ojos=1, boca=0), q); P = RR.mezcla(P, SUSTO, u); te = .015*math.sin(60*t)*sube(t, 1.7, 1.8); return [pose(P, lugar=(te, 0, 1.55 + .25*k + .35*sube(t, 1.6, 2.4)), mira=180, cabeza=(P['cabeza'][0], 34*math.sin(5.2*(t - .8))*q*(1 - u), 0))]
A9 = lambda x, z=-.3: (x, z, 90)
WN, WO = (-DC.MED, 0, 90), (DC.MED, 0, -90)          # dónde se paran para el desafío: Nin a la izquierda y Ocho a la derecha
def _viene(s, t, T=2.35, desde=2.55): return s*(DC.MED + desde*(1 - t/T)), 0, -90*s          # caminando uno hacia el otro
# ------------------------------------------------------------------------------ guion
def guion():
    N0 = (0, -.4, 0)
    return [
        E_('Siete veces lo tumbaron. Ocho se levantó', 'Idle_loop', 0, 3.7, T_(C(0, 16, -9, 6.6, .10, 1.45, 0), C(3.7, 7, -6, 3.9, .08, 1.66, 0), agua=.8), titulo=True, W=N0),
        E_('Cada raya de oro es una vez que cayó', 'Cuenta_rayas', .55, 2.95, T_(C(.55, 20, 5, 3.9, .08, 1.26, .15), C(2.95, 8, 1, 3.5, .04, 1.34, .15), agua=.5), W=N0),
        E_('La octava está vacía', 'Cuenta_rayas', 2.95, 4.55, T_(C(2.95, -10, -2, 3.4, .06, 1.74, .10), C(4.55, -4, -3, 2.9, .04, 1.86, .10), agua=.35), W=N0),
        E_('Honra a su maestro', 'Wai_khru', .95, 2.95, T_(C(.95, 26, 5, 4.3, 0, 1.0, .10), C(2.95, 16, 3, 3.9, 0, .92, .15), agua=.7), W=N0),
        E_('Se amarra bien la soga', 'Aprieta_soga', .70, 2.62, T_(C(.70, 26, 2, 3.7, .02, 1.42, .20), C(1.75, 18, 1, 3.3, .02, 1.46, .25), C(2.10, 14, 0, 3.6, 0, 1.36, .25), C(2.62, 12, 0, 3.8, 0, 1.34, .25), agua=.5), W=N0),
        E_('Y entrena contra la lluvia', 'Sombra', .06, 2.60, T_(C(.06, -24, 0, 5.0, 0, 1.22, .20), C(1.40, -14, -1, 4.7, 0, 1.24, .25), C(2.10, -8, -3, 4.8, .05, 1.38, .25), C(2.60, -6, -2, 5.0, 0, 1.30, .20), agua=1.0), W=N0),
        E_('Pelea parado. Corre como tigre', 'Correr_loop', 0, 2.3, T_(C(0, 6, 9, 8.2, 0, .85, 0), C(2.3, -10, 7, 7.0, 0, .85, 0), agua=.7), W=(0, -.30, 0), mueve=ronda, rival=r_vueltas, eventos=()),
        E_('Te vio', 'Te_vio', .55, 2.95, T_(C(.55, 12, -1, 3.8, .05, 1.42, .10), C(1.40, 9, -4, 4.0, .05, 1.55, .10), C(1.74, 6, -9, 5.6, .05, 1.95, .10, 'a'), C(2.30, 3, -7, 5.2, .02, 1.78, .10), C(2.95, 0, -4, 4.2, 0, 1.46, .15), agua=.8), W=N0, eventos=[(52/30, 'trueno', (.30, 2.7, .1), (0, 1, 0), 2.0), (52/30, 'agua', (0, .1, 0), (0, 1, 0), 1.0), (52/30 + .72, 'ruge', (0, 1.4, .4), (0, 1, 0), .9)]),
        # ---- cuerpo a cuerpo
        E_('Uno, dos y volado', 'Volado', .08, 2.06, T_(C(.08, 12, 2, 5.4, 0, 1.18, .80), C(.80, 15, 1, 5.1, 0, 1.22, .88), C(1.45, 23, -1, 5.2, 0, 1.30, .90), C(1.62, 26, -1, 5.6, 0, 1.26, 1.05), C(2.06, 30, 2, 5.8, 0, 1.08, 1.30)), W=A9(-1.15), ataque=1),
        E_('Tres canillas', 'Tres_canillas', .22, 3.32, T_(C(.22, 26, 3, 4.7, 0, 1.12, .45), C(1.10, 22, 2, 5.0, 0, 1.15, .75), C(2.45, 18, -1, 5.3, 0, 1.24, .95), C(2.75, 17, -1, 6.0, -.2, 1.30, 1.2, 'd'), C(3.32, 16, 2, 6.5, -.3, 1.10, 1.5)), W=A9(-1.15), ataque=2, est=est('Tres_canillas', (0, h('Tres_canillas') + .05, 9), (1, h('Tres_canillas', 2) + .05, 9))),
        E_('Paso del tigre', 'Paso_del_tigre', .12, 2.08, T_(C(.12, 28, 3, 6.4, 0, 1.0, 1.35), C(.90, 24, 0, 6.3, 0, 1.12, 1.9), C(1.37, 15, -3, 5.9, 0, 1.42, 3.05), C(2.08, 9, 1, 6.6, 0, 1.12, 3.6)), W=A9(-2.95), vuelta=True, ataque=3, est=est('Paso_del_tigre', (0, h('Paso_del_tigre') + .05, 9))),
        E_('Codo en picada', 'Codo_en_picada', .20, 2.62, T_(C(.20, 24, 3, 5.0, 0, 1.14, .75), C(1.05, 28, 0, 5.2, 0, 1.30, .95), C(1.45, 34, -5, 6.2, 0, 1.85, .95, 'd'), C(1.77, 36, -3, 5.9, 0, 1.52, 1.10, 'a'), C(2.62, 30, 2, 5.8, 0, 1.05, 1.30)), W=A9(-1.3), ataque=4, est=est('Codo_en_picada', (0, h('Codo_en_picada', 1) + .05, 9))),
        E_('La novena arma', 'La_novena', .25, 2.60, T_(C(.25, 12, 6, 5.3, 0, 1.12, .55), C(1.15, 14, 6, 5.6, 0, 1.10, .70), C(1.55, 17, 4, 6.3, 0, 1.12, .95, 'd'), C(2.60, 26, 4, 6.4, 0, 1.08, 1.15)), W=A9(-1.0), ataque=5, est=est('La_novena', (0, h('La_novena', 1) + .05, 9))),
        E_('Clinch: su único agarre', 'Clinch', .45, 3.95, T_(C(.45, 24, 2, 5.2, 0, 1.18, .80), C(1.30, 20, 1, 4.8, 0, 1.18, .85), C(2.30, 14, 0, 4.7, 0, 1.18, .85), C(2.95, 10, -2, 5.5, 0, 1.30, .85), C(3.33, 8, 1, 5.8, .1, 1.16, .95, 'a'), C(3.95, 2, 4, 6.0, .2, .98, 1.05)), W=A9(-1.0), vuelta=True, ataque=6, est=est('Clinch', (0, h('Clinch') + .10, 9))),
        E_('Codos que suben', 'Codos_que_suben', .30, 2.92, T_(C(.30, 24, 6, 5.0, .1, .95, .45), C(1.10, 17, 1, 5.0, 0, 1.12, .50), C(1.58, 14, -5, 7.0, 0, 1.80, .55, 'd'), C(2.10, 12, -3, 7.0, 0, 1.60, .60), C(2.92, 8, 2, 5.8, 0, 1.10, .80)), W=A9(-.6), ataque=7, est=est('Codos_que_suben', (0, h('Codos_que_suben', 1) + .10, 9))),
        E_('Caída del rayo', 'Caida_del_rayo', .20, 2.72, T_(C(.20, 26, 6, 6.6, 0, .95, 1.1), C(.66, 24, 4, 6.8, 0, 1.15, 1.2), C(1.08, 20, -9, 9.0, 0, 3.05, 1.6, 'd'), C(1.62, 18, -8, 8.8, 0, 2.95, 1.9), C(1.92, 16, 6, 8.2, 0, 1.15, 2.6, 'a'), C(2.72, 10, 5, 7.4, 0, 1.05, 2.8)), W=A9(-2.2, -.4), vuelta=True, ataque=8, est=est('Caida_del_rayo', (0, h('Caida_del_rayo') + .05, 9))),
        E_('Al caído no le pega', 'Parate', .15, 2.75, T_(C(.15, 28, 5, 5.0, 0, 1.12, .75), C(1.32, 22, 3, 4.6, 0, 1.18, .70), C(2.75, 14, 2, 4.8, 0, 1.18, .70), agua=.7), W=A9(-.9), rival=r_caido, eventos=()),
        # ---- la tormenta
        E_('Dos olas: agáchate y salta', 'Dos_olas', .30, 3.02, T_(C(.30, 28, 4, 6.6, 0, 1.12, 1.70), C(1.20, 25, 2, 6.5, 0, 1.18, 1.85), C(1.60, 21, 4, 6.7, 0, 1.05, 1.95), C(2.33, 18, 6, 6.6, 0, .95, 1.95), C(3.02, 13, 5, 6.7, 0, 1.0, 2.4)), W=A9(-2.1), ataque=9, est=est('Dos_olas', (0, h('Dos_olas', 1) + .20, 9))),
        E_('Garra de tormenta', 'Garra_de_tormenta', .30, 2.92, T_(C(.30, 26, 3, 5.8, 0, 1.30, .8), C(1.40, 24, -3, 9.4, .1, 2.40, 1.0), C(1.70, 26, 0, 9.4, .1, 2.20, 1.2), C(1.90, 31, 8, 8.8, .1, 1.20, 1.5, 'a'), C(2.92, 20, 6, 7.8, -.2, 1.05, 1.9)), W=A9(-1.6, -.6), ataque=10, est=est('Garra_de_tormenta', (0, h('Garra_de_tormenta') + .05, 9))),
        E_('Siete truenos: donde ya cayó, no cae otro', 'Siete_truenos', .30, 4.10, T_(C(.30, 20, 6, 6.6, 0, 1.35, .9), C(1.30, 20, 5, 8.6, 0, 1.55, 1.7), C(1.75, 20, 11, 9.2, 0, 1.20, 2.4), C(3.30, 12, 12, 8.8, 0, 1.10, 2.5), C(3.60, 10, 11, 8.4, 0, 1.10, 2.6, 'a'), C(4.10, 8, 10, 8.0, 0, 1.10, 2.6)), W=A9(-2.3, -.5), ataque=11),
        E_('Rayas sueltas', 'Rayas_sueltas', .25, 4.75, T_(C(.25, 8, 0, 4.6, 0, 1.42, .15), C(.95, 4, -2, 5.6, 0, 1.62, .10), C(1.40, 2, -2, 5.8, 0, 1.62, .15), W=(-.2, -.9, 8), solo=True), T_(C(1.40, 22, 1, 6.6, 0, 1.36, 1.45), C(3.30, 12, 2, 6.0, 0, 1.32, 1.55)), T_(C(3.30, -10, -1, 4.0, 0, 1.45, .10), C(4.30, -4, -2, 3.9, 0, 1.46, .10), C(4.75, -2, -2, 4.6, 0, 1.40, .10), W=(-.2, -.9, 0), solo=True), W=A9(-1.7, -.5), ataque=12, est=est('Rayas_sueltas', (0, h('Rayas_sueltas') + .05, 3.2)) + [('Sin rayas: recibe 30 % más', '#ffd45e', 1.9, 4.52)]),
        E_('Juramento: pégale antes de que lo termine', 'Juramento', .55, 4.12, T_(C(.55, 30, 1, 4.3, 0, 1.40, .45), C(2.30, 24, 1, 4.6, 0, 1.36, .60), C(3.42, 18, 0, 4.2, 0, 1.36, .50), C(3.62, 18, 1, 5.8, 0, 1.28, .75, 'a'), C(4.12, 14, 3, 6.2, 0, 1.15, 1.05)), W=A9(-.95), vuelta=True, ataque=13, est=[('Si termina: 25 % más rápido, 8 s', '#ffd45e', h('Juramento', 2) + .05, 9)]),
        E_('Las ocho armas', 'Las_ocho', .10, 4.70, T_(C(.10, 24, 4, 5.2, 0, 1.15, .45), C(2.30, 14, 7, 5.6, 0, 1.12, .55), C(2.50, 15, 6, 5.9, 0, 1.08, .55), C(2.68, 16, 0, 7.0, 0, 1.90, .45, 'd'), C(2.87, 18, 6, 6.8, 0, 1.15, .65, 'a'), C(3.00, 26, 16, 8.2, 0, .85, 1.35, 'a'), C(3.70, 20, 13, 7.9, 0, .85, 1.5)), T_(C(3.70, 38, 1, 4.5, 0, 1.12, .25), C(4.70, 46, 0, 4.0, 0, 1.16, .28)), W=A9(-1.1, -.4), ataque=14, est=est('Las_ocho', (0, h('Las_ocho', 8) + .10, 3.70))),
        E_('Cola que corta', 'Cola_que_corta', .20, 3.02, T_(C(.20, 26, 5, 6.2, 0, .98, 1.1), C(.98, 20, -1, 6.6, 0, 1.55, 1.4), C(1.24, 18, 4, 6.7, 0, 1.05, 1.9, 'a'), C(2.18, 16, 3, 6.9, 0, 1.10, 2.2), C(2.45, 14, -2, 7.6, 0, 1.62, 2.4, 'd'), C(3.02, 10, 0, 7.4, 0, 1.45, 2.4)), W=A9(-2.3), ataque=15, est=est('Cola_que_corta', (0, h('Cola_que_corta', 1) + .05, 9))),
        E_('Tigres gemelos: por el medio no pasan', 'Tigres_gemelos', .40, 3.20, T_(C(.40, 28, 3, 5.2, 0, 1.05, .70), C(1.12, 24, 5, 6.4, 0, 1.0, 1.35), C(1.75, 18, 9, 8.0, 0, .95, 2.35), C(2.28, 14, 7, 7.8, 0, 1.05, 2.9), C(2.50, 13, 3, 8.0, 0, 1.45, 3.1, 'd'), C(3.20, 9, 5, 7.8, 0, 1.25, 3.1)), W=A9(-2.6, -.4), vuelta=True, ataque=16, est=est('Tigres_gemelos', (0, h('Tigres_gemelos', 1) + .05, 9))),
        # ---- la rabieta
        E_('La octava', 'La_octava', .0, 9.55, T_(C(0, 20, 2, 5.4, 0, 1.22, .70), C(.55, 16, 3, 5.6, 0, 1.0, .85), C(2.36, 10, 6, 5.0, 0, .85, .75), W=A9(-1.2, -.3)), T_(C(2.36, -36, 0, 7.2, 0, 1.35, .5), C(2.80, -33, -4, 8.2, 0, 1.95, .5), C(3.42, -29, -5, 8.2, 0, 2.05, .5), W=(0, -1.6, 0), agua=.9), T_(C(3.42, 22, 9, 7.4, 0, .95, 1.9), C(3.80, 18, 11, 7.0, 0, .95, 2.4), C(6.02, -8, 13, 6.6, 0, .95, 2.45), W=(-2.4, -.3, 90)), T_(C(6.02, -30, -2, 9.0, 0, 2.05, .9), C(7.10, -27, -3, 8.6, 0, 2.15, 1.1), C(7.60, -24, -2, 8.2, 0, 1.75, 1.8, 'a'), C(8.42, -20, 3, 8.0, 0, 1.35, 1.8), W=(0, -2.3, 0), agua=.8), T_(C(8.42, 34, 3, 4.4, 0, .92, .20), C(9.55, 46, 2, 3.9, 0, .96, .22), W=A9(-1.0)), W=A9(-1.2, -.3), ataque=17, est=est('La_octava', (0, h('La_octava') + .05, 6.0))),
        # ---- el desafío
        E_('Cuando la Pantera y el Tigre se ven...', 'Caminar_loop', 0, 2.35, T_(C(0, -4, -1, 8.6, 0, 1.35, 0), C(2.35, 0, -3, 6.4, 0, 1.40, 0), agua=.8), W=(0, 0, 0), duo=True, viene=True, eventos=()),
        E_('...se desafían', 'Desafio', .10, 7.75, T_(C(.10, 0, -2, 5.6, 0, 1.45, 0), C(1.05, 0, -3, 5.0, 0, 1.52, 0), C(1.46, 0, -3, 4.6, 0, 1.44, 0, 'a'), C(3.25, 5, -4, 3.7, 0, 1.40, 0), agua=.7), T_(C(3.25, 3, -1, 4.9, 0, 1.46, 0), C(5.30, -3, -2, 4.4, 0, 1.58, 0), agua=.5), T_(C(5.30, 0, 0, 5.6, 0, 1.30, 0), C(6.45, 0, -1, 5.9, 0, 1.28, 0), C(6.70, 0, -3, 6.2, 0, 1.40, 0, 'a'), C(7.75, 0, 1, 6.8, 0, 1.25, 0), agua=.8), W=(0, 0, 0), duo=True),
        E_('Ninguno gana', 'Duelo_loop', .05, 5.75, T_(C(.05, 14, 2, 5.4, 0, 1.24, 0), C(2.60, -4, 0, 5.2, 0, 1.28, 0), C(3.15, -8, -1, 5.6, 0, 1.32, 0, 'a'), C(4.60, -14, 0, 5.2, 0, 1.32, 0), C(5.15, -12, 0, 5.7, 0, 1.30, 0, 'a'), C(5.75, -10, 2, 6.0, 0, 1.24, 0), agua=.8), W=(0, 0, 0), duo=True),
        E_('Si te metes, te atacan los dos', 'Los_dos', .02, 2.60, T_(C(.02, 2, 6, 6.8, 0, 1.15, .6), C(.52, 1, 5, 6.4, 0, 1.18, .5), agua=.6), T_(C(.52, 6, -3, 5.0, 0, 1.48, 0), C(1.60, 2, -5, 4.6, 0, 1.46, 0), C(1.72, 2, -5, 5.2, 0, 1.40, 0, 'a'), C(2.60, 0, -5, 4.8, 0, 1.42, 0), solo=True, agua=.7), W=(0, 0, 0), duo='frente', rival=r_metido),
        # ---- cómo termina
        E_('Si gana, la tormenta le deja otra marca', 'Victoria', 2.05, 5.20, T_(C(2.05, 12, -5, 5.6, .05, 1.90, .05), C(2.85, 9, -8, 6.0, .05, 2.05, .05), C(3.40, 8, -4, 4.6, .10, 1.66, .10), C(5.20, 2, -3, 3.8, .10, 1.62, .10), agua=.8), W=N0, rival=r_perdio, eventos=[(86/30, 'trueno', (.4, 2.9, 0), (0, 1, 0), 2.0), (86/30, 'agua', (0, .1, 0), (0, 1, 0), .9)]),
        E_('Y el día que pierde...', 'Muerte', 0, 13.0, T_(C(0, 20, 1, 5.2, 0, 1.25, .55), C(.75, 16, 3, 5.0, 0, .95, .45), C(2.20, 12, 2, 4.8, 0, 1.02, .45), C(2.85, 10, 4, 4.5, 0, .88, .45), C(3.70, 8, 3, 4.2, 0, .92, .35), W=A9(-.9)), T_(C(3.70, 14, 1, 4.0, 0, 1.10, .15), C(5.20, 6, -1, 3.3, 0, 1.36, .12), C(6.66, 2, -2, 3.4, 0, 1.32, .15), solo=True), T_(C(6.66, 0, -7, 7.2, 0, 2.00, .10), C(7.05, 0, -7, 7.6, 0, 2.05, .10), C(7.46, -1, -6, 7.3, 0, 1.96, .10), solo=True), T_(C(7.46, 0, 35, 2.95, 0, 1.45, .12), C(7.95, 0, 38, 2.45, 0, 1.47, .10), C(8.55, 0, 42, 2.75, 0, 1.36, .00), solo=True), T_(C(8.55, -46, 20, 5.3, 0, .70, -.10), C(9.42, -36, 29, 5.2, 0, .36, -.30), C(9.90, -33, 32, 5.1, 0, .30, -.35), solo=True, W=(0, -.35, 0)), T_(C(9.90, 0, 74, 2.9, 0, .30, -.62), C(10.40, 0, 76, 3.3, 0, .22, -.54), C(13.0, 0, 85, 6.7, 0, 0, -.06), solo=True, W=(0, -.35, 0)), W=(0, -.5, 0), octava=(10.15, 11.14), rival=r_gana, eventos=[(0.0, 'golpe', (0, 1.42, .78), (0, .2, -1), 1.5), (.70, 'piso', (-.4, 0, .5), (0, 0, 1), .8), (2.80, 'piso', (-.4, 0, .5), (0, 0, 1), .8), (VI.T_LLENA, 'trueno', (0, 2.0, .3), (0, 1, 0), 2.4), (VI.T_LLENA, 'agua', (0, .1, 0), (0, 1, 0), 1.2), (9.42, 'cae', (0, 0, -.6), (0, 0, -1), 1.0)], calma=(VI.T_LLENA + .5, 9.2), final=[(10.3, 'La octava eras tú.')], apaga=1.0)]

def _luces_nin(e, M):
    import pantera_pelea as PP; return PP.luces_de(e, M)

# ------------------------------------------------------------------------------ el cielo que se mueve
class Filma(L.Filma):
    """El cielo en capas: las nubes giran despacio alrededor del ojo, los rayos tiritan y cada trueno enciende todo. El horizonte queda quieto."""
    def __init__(s, w, h_, oj, sem, mira, **k):
        c = P2._una(('cielo', oj, sem), lambda: TM.cielo(oj, sem=sem)); super().__init__(w, h_, cielo=c, mira=mira, **k); q = {n: P2._una((n, oj, sem), lambda n=n: TM.cielo(oj, sem=sem, solo=n)) for n in ('nubes', 'rayos', 'montes')}; s.eje = np.asarray(TM._dir(oj[0], oj[1]), float); s.eje = s.eje/np.linalg.norm(s.eje); s.gi, s.fl, s.ra = 0.0, 0.0, 1.0; s.nu, s.ry, s.mo = (s._pan(q[n], q[n].E) for n in ('nubes', 'rayos', 'montes')); s.am = s._pan(q['montes'], np.ones_like(q['montes'].E))[..., :1]
    def _pan(s, c, E):
        Q_ = L._lib(); T, E = L.f32(c.T), L.f32(E); a = Q_.arbol(len(T), L.ptr(T)); H_, W_ = s.pa.shape[:2]; F = np.zeros((H_, W_, 3), np.float32); Q_.panorama(W_, H_, *s.a, *s.e, a, L.ptr(E), L.ptr(F)); Q_.suelta(a); return L._disco(F, 1.4*s.h/1000)
    def fondo(s, CA):
        w, h_ = s.w//8 + 1, s.h//8 + 1; x, y = np.meshgrid((np.arange(w)*8 + .5 - s.w/2)/CA[12], -(np.arange(h_)*8 + .5 - s.h/2)/CA[12]); d = CA[9:12] + x[..., None]*CA[3:6] + y[..., None]*CA[6:9]; me = (s.a[0] + s.a[1])/2; H_, W_ = s.pa.shape[:2]; M = np.float32([[8, 0, 0], [0, 8, 0]]); g = lambda q: cv2.warpAffine(q.astype(np.float32), M, (s.w, s.h), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        def mapa(d): az = np.arctan2(d[..., 0], d[..., 2]); el = np.arctan2(d[..., 1], np.hypot(d[..., 0], d[..., 2])); az = (az - me + math.pi) % (2*math.pi) - math.pi + me; return g((az - s.a[0])/(s.a[1] - s.a[0])*W_ - .5), g((s.e[1] - el)/(s.e[1] - s.e[0])*H_ - .5)
        c, sn = math.cos(-s.gi), math.sin(-s.gi); k = s.eje; dr = d*c + np.cross(np.broadcast_to(k, d.shape), d)*sn + k*(d @ k)[..., None]*(1 - c); mp = lambda P, uv: cv2.remap(P, uv[0], uv[1], cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE); q0, q1 = mapa(d), mapa(dr)
        F = np.maximum(mp(s.nu, q1)*(1 + s.fl), mp(s.ry, q0)*(s.ra + s.fl*.6)); al = mp(s.am, q0); al = al[..., None] if al.ndim == 2 else al; return F*(1 - al) + mp(s.mo, q0)*(1 + s.fl*.5)

# ------------------------------------------------------------------------------ rodaje
PARA = dict(golpe=(.80, .09), piso=(1.0, .05), choca=(1.0, .11))          # desde qué fuerza se congela un instante, y cuánto
TIEMBLA = dict(golpe=.015, piso=.030, cae=.013, ruge=.026, toc=.005, nota=.003, trueno=.022, muerde=.040, choca=.020, lanza=.007)
LENTO = ('Rayas_sueltas', 'Siete_truenos')          # muchos golpes seguidos: ahí el tiempo no se detiene
class Rodaje:
    def __init__(s, i, e=None):
        os.makedirs(OUT, exist_ok=True); s.i, s.e = i, e or guion()[i]; s.a = escena(VIVO); s.b = escena(NIN) if s.e.get('duo') else None; s.clip = s.e['clip']; s.ev = (DC.EVENTOS.get(s.clip, ()) if s.b else Q.EVENTOS.get(s.clip, ())) if 'eventos' not in s.e else s.e['eventos']; s.ini = [q['q'][0][0] for q in s.e['tomas']]; s.k = -1; s.F = None; s.riv = s.e.get('rival', AT.RIVAL.get(s.clip) if s.e.get('ataque') else None); s.dc = s.a.anims[s.clip][1]; s.sem = 5 + s.i % 3
        fr = {}
        for t, q, _, _, k in s.ev:
            if q in PARA and k >= PARA[q][0] and t >= s.e['t0'] and s.clip not in LENTO: fr[round(t, 3)] = max(fr.get(round(t, 3), 0), PARA[q][1]*min(1.7, k))
        s.fre = sorted(fr.items()) if s.e.get('ataque') or s.e.get('eventos') or s.b else []; s._letras()
    def reloj(s, tv):
        """Segundo del clip para el segundo tv de la escena: en los golpes fuertes el tiempo se detiene casi del todo un instante."""
        x = tv + s.e['t0']
        for a, d in s.fre: a = a + .02; x = a + max(.10*min(x - a, d), x - a - d*.90) if x > a else x
        return x
    def largo(s): return s.e['t1'] - s.e['t0'] + sum(.90*d for a, d in s.fre if a < s.e['t1'] - .05)
    def cuadros(s): return int(round(s.largo()*FPS))
    def toma(s, t): return max(0, int(np.searchsorted(s.ini, t + 1e-6, side='right')) - 1)
    def pone(s, k):
        """Al cambiar de toma: el lugar de los dos, el cielo y las luces."""
        T = s.e['tomas'][k]; s.W0 = T['W'] or s.e['W']; gs = [q[1][0] for q in T['q']]; me = (min(gs) + max(gs))/2; s.me = me; oj = T['ojo'] or (1.0, 17.5, 12.5); s.oj = (180 + me + oj[0], oj[1], oj[2]); z = {**dict(clave=1.12, contra=1.05, relleno=1.05), **T['luz'], **s.e.get('luz', {})}; s.lz = lambda LU, q: TM.tormenta(me, s.oj, extra=LU, **{**z, 'contra': z['contra']*(1 + .15*q), 'clave': z['clave']*(1 + .10*q)})
        if s.F is not None: s.F.suelta()
        s.F = Filma(W, H, s.oj, s.sem, 180 + me, muestras=int(os.environ.get('MUESTRAS', 4)), caminos=2, vueltas=3); s.agua = T['agua'] if T['agua'] is not None else .75; s.k = k; s.ant = None
    def lugar_(s, t): m = s.e.get('mueve'); return Q.donde(*(m(t) if m else s.W0))
    def cam(s, t):
        v = claves(t, *s.e['tomas'][s.k]['q']); dx = dy = 0.0
        for a, q, p, d, k in s.ev:
            if t >= a and q in TIEMBLA: u = t - a; am = TIEMBLA[q]*k; f = math.exp(-(4.2 if q in ('ruge', 'muerde') else 8.5)*u); dy += am*f*math.sin(u*68 + 1.3); dx += am*.7*f*math.sin(u*55)
        return v[0], v[1], v[2]*(1 + .10*dx), Q.lleva(Q.donde(*s.W0), v[3:6]) + np.array([dx, dy, 0])
    def flash(s, t): return max([0.0] + [.55*k*Q.late(t - a, .55) for a, q, _, _, k in s.ev if q == 'trueno' and a - .001 <= t < a + .55])
    def calma(s, t): c = s.e.get('calma'); return 0.0 if not c else sube(t, *c)
    def duo(s, t, an, clip, tc):
        """Los dos: Ocho y Nin, cada uno en su lugar."""
        frente = s.e['duo'] == 'frente'
        if s.e.get('viene'): lu = [Q.donde(*_viene(q, t)) for q in (1, -1)]; la = [Q.donde(*_viene(q, an)) for q in (1, -1)]; tc = lambda x: (x*1.18) % s.dc
        elif frente: lu = la = [Q.donde(.98, 0, 0), Q.donde(-.98, 0, 0)]
        else: lu = la = [Q.donde(*WO), Q.donde(*WN)]
        ev = s.ev; K, MA, LU, N, M = Q.arma(s.a, None, clip, tc(t), lu[0], antes=tc(an) if la is lu else None, rival=False, eventos=ev, te=t)
        if la is not lu: K[0] = L.de_modelo(s.a, M, antes=Q.mundo(s.a, clip, tc(an), la[0]))
        if s.e.get('viene'): d2 = s.b.anims[clip][1]; tb = lambda x: (x*1.18 + .35) % d2
        else: tb = tc
        M2 = Q.mundo(s.b, clip, tb(t), lu[1]); K.append(L.de_modelo(s.b, M2, antes=Q.mundo(s.b, clip, tb(an), la[1]))); s.fNin(M2, LU); return K, (), LU, N, M
    def fNin(s, M, LU):
        """La luz de sus tatuajes y del farol que muestra."""
        for i, q in enumerate(s.b.nodos):
            n = q['name']
            if i in M and n == 'FxPapel' and np.linalg.norm(M[i][:3, :3], axis=0).max() > .05: LU.append(L.farol(M[i][:3, 3] + np.array([0, .28, 0]), hx('ffd9a0')*1.25, .16))
        LU.extend(_luces_nin(s.b, M))
    def cuadro(s, tv, letrero=True, solo=False):
        t = s.reloj(tv); k = s.toma(t)
        if k != s.k or solo: s.pone(k)
        an = s.ant if s.ant is not None else max(s.ini[k], t - 1/FPS); clip, tc = s.clip, lambda x: min(s.dc, x)
        if clip.endswith('_loop'): tc = lambda x: x % s.dc
        elif clip == 'Muerte' and an > s.dc: clip = 'Derrotado_loop'; tc = lambda x: (x - s.dc) % 4.0          # ya cayó: sigue respirando la soga y la cola
        W_, Wa = s.lugar_(t), s.lugar_(an); riv = None if s.e['tomas'][k].get('solo') else s.riv; g, a, d, fo = s.cam(t); cm = camara(giro=math.radians(g), altura=math.radians(a), distancia=d, foco=tuple(fo))
        if s.b is not None:
            K, MA, LU, N, M = s.duo(t, an, clip, tc)
            if riv: K += [P2._reta().cosas(p, q) for p, q in zip(riv(t), riv(an))]
        elif s.e.get('mueve'):          # él se mueve por el patio: el rival y los eventos van en el lugar fijo
            M = Q.mundo(s.a, clip, tc(t), W_); K = [L.de_modelo(s.a, M, antes=Q.mundo(s.a, clip, tc(an), Wa))]; W0 = Q.donde(*s.W0); MA, LU, N = (), Q.luces_de(s.a, M), []; [K.append(Q.mueve(P2._reta().cosas(p, q), W0)) for p, q in zip(riv(t), riv(an))]; Mo = Q.Agua()
            for i in range(10):
                T0_ = math.floor(t*12 - i)/12; b = Q.donde(*ronda(T0_)); Q.evento(t, (T0_, 'corre', (b[0, 3], 0, b[2, 3]), tuple(-b[:3, 2]), .75), Mo, N, LU, sem=i)
            q = Mo.cosas(); K += [q] if q is not None else []
        else: K, MA, LU, N, M = Q.arma(s.a, P2._reta(), clip, tc(t), W_, antes=tc(an), rival=(lambda x, f=riv: f(x if clip != 'Derrotado_loop' else x + s.dc)) if riv else False, eventos=s.ev, te=t)
        ca = s.calma(t); fl = s.flash(t)*(1 - ca); K += lugar(); oc = s.e.get('octava')
        if oc and t > oc[0]: q8 = sube(t, *oc); K.append(octava(q8)); LU.append(L.farol((1.04, .16, TM.CZ), hx('ffc850')*.55*q8, .10))
        lz, am = s.lz(LU, fl); s.F.gi = .030*(tv + 5*s.i)*(1 - .6*ca); s.F.fl = fl; s.F.ra = (.78 + .16*math.sin(7.3*tv + s.i)*math.sin(3.1*tv) + .55*max(0.0, math.sin(2.2*tv + 1.7*s.i))**24)*(1 - ca)
        fr = max([0.0] + [(.95 if q in ('golpe', 'ruge', 'muerde', 'agua', 'trueno', 'choca') else .6)*math.exp(-9*(t - a_)) for a_, q, _, _, k_ in s.ev if t >= a_ - .001 and q in ('golpe', 'ruge', 'muerde', 'agua', 'piso', 'nota', 'trueno', 'choca')] + ([.30] if s._fx(M) else [])); cu = s.agua*(1 - ca); Ce = [i for i, q in enumerate(s.a.nodos) if q['name'] == 'Cabeza'][0]; cz = M[Ce][:3, 3] + np.array([0, .2, 0])
        N = N + [(p, r, co, al*.75) for p, r, co, al in NIEBLA]; ll = TM.lluvia(cu*.62, sem=1000*s.i + int(round(tv*FPS)), cuerpo=(d*.50, d*1.45), moja=min(1.0, cu*1.2), libre=[(cz, .40)]) if cu > .03 else None
        U = s.F.cuadro(K, cm, 30, lz, am, marcas=MA if s.e.get('ataque') else (), extra=TM.juntos(L.nubes(N), ll), fresco=min(1.0, fr), vineta=.28, espejo_cielo=1.35); s.ant = t; return s.letras(U, tv, t) if letrero else U
    def _fx(s, M): return any(i in M and np.linalg.norm(M[i][:3, :3], axis=0).max() > .05 for i in s.fxi)
    # ---- letreros, como los demás videos
    def _letras(s):
        s.fxi = [i for i, q in enumerate(s.a.nodos) if q['name'].rstrip('0123456789') in ('FxZarpa', 'FxCaraA', 'FxTajo', 'FxEnso', 'FxRemolino', 'FxTrueno', 'FxFel0C', 'FxFel')]; e = s.e; num = f"{e['ataque']}" if e.get('ataque') else ''; p = letra(27, 600); fn = letra(25, 850); d = ImageDraw.Draw(Image.new('L', (4, 4))); w1 = d.textlength(num, font=fn) + 16 if num else 0; w, hh = int(w1 + d.textlength(e['texto'], font=p) + 46), 48; k = 4; s.R = Image.new('RGBA', (w, hh), (24, 27, 40, 0)); ma = Image.new('L', (w*k, hh*k), 0); ImageDraw.Draw(ma).rounded_rectangle((0, 0, w*k - 1, hh*k - 1), hh*k//2, fill=226); s.R.putalpha(ma.resize((w, hh), Image.LANCZOS)); d = ImageDraw.Draw(s.R)
        if num: d.text((22, hh/2), num, font=fn, fill=(*ORO, 255), anchor='lm')
        d.text((22 + w1, hh/2), e['texto'], font=p, fill=(*CLARO, 255), anchor='lm'); s.R = np.array(s.R); T = Image.new('RGBA', (1000, 82), (0, 0, 0, 0)); f = letra(52, 900); d = ImageDraw.Draw(T); w1 = d.textlength(NIVEL, font=f)
        for dx, dy, c1, c2 in ((2, 3, (16, 18, 28, 210), (16, 18, 28, 210)), (0, 0, (*ORO, 255), (*CLARO, 255))): d.text((2 + dx, 4 + dy), NIVEL, font=f, fill=c1); d.text((2 + w1 + 24 + dx, 4 + dy), TITULO, font=f, fill=c2)
        s.Tt = np.array(T); s.Fi = [(s._ficha(tx, c), a, b) for tx, c, a, b in e.get('est', [])]; s.Fn = []
        for a, tx in e.get('final', ()): f = letra(48, 800); w = int(d.textlength(tx, font=f)) + 12; q = Image.new('RGBA', (w, 64), (0, 0, 0, 0)); d2 = ImageDraw.Draw(q); [d2.text((6 + dx, 6 + dy), tx, font=f, fill=c) for dx, dy, c in ((2, 3, (16, 18, 28, 220)), (0, 0, (*CLARO, 255)))]; s.Fn.append((a, np.array(q)))
    @staticmethod
    def _ficha(tx, col):
        f = letra(27, 800); w, h_, k = int(ImageDraw.Draw(Image.new('L', (4, 4))).textlength(tx, font=f)) + 66, 48, 4; R = Image.new('RGBA', (w, h_), (*rgb_(col), 0)); ma = Image.new('L', (w*k, h_*k), 0); ImageDraw.Draw(ma).rounded_rectangle((0, 0, w*k - 1, h_*k - 1), h_*k//2, fill=248); R.putalpha(ma.resize((w, h_), Image.LANCZOS)); d = ImageDraw.Draw(R); d.ellipse((20, h_/2 - 6, 32, h_/2 + 6), fill=(30, 22, 46, 255)); d.text((44, h_/2), tx, font=f, fill=(30, 22, 46, 255), anchor='lm'); return np.array(R)
    def letras(s, U, tv, t):
        U = U.copy(); D_ = s.largo(); e = s.e
        if e.get('titulo'): pega(U, s.Tt, 32, 24, 1 - sube(tv, D_ - .45, D_ - .05))
        pega(U, s.R, 30, H - 30 - s.R.shape[0], (1.0 if s.i == 0 else sube(tv, -.05, .11))*(1 - sube(tv, D_ - .12, D_) if not e.get('final') else 1 - sube(t, 5.8, 6.2))); y = H - 30 - 48
        for R_, a, b in s.Fi:
            al = sube(t, a, a + .10)*(1 - sube(t, min(b, e['t1'] - .12), min(b, e['t1'] - .12) + .12))
            if al > 0: k = 1 + .22*campana(t, a + .07, .07); im = R_ if k < 1.01 else cv2.resize(R_, None, fx=k, fy=k, interpolation=cv2.INTER_AREA); pega(U, im, max(0, min(W - 30 - (R_.shape[1] + im.shape[1])//2, W - im.shape[1])), y - (im.shape[0] - R_.shape[0])//2, al); y -= 58
        for j, (a, q) in enumerate(s.Fn):          # la última frase, abajo y sobre una sombra suave, para que no pelee con lo que hay detrás
            al = sube(t, a, a + .5)
            if al > 0: n = 200; U[H - n:] = (U[H - n:]*(1 - .74*al*np.clip(np.arange(n)/(n*.62), 0, 1)**1.4)[:, None, None]).astype(np.uint8); pega(U, q, (W - q.shape[1])//2, H - 88 + 62*j, al)
        if e.get('apaga') and tv > D_ - e['apaga']: U = cv2.convertScaleAbs(U, alpha=max(0.0, 1 - sube(tv, D_ - e['apaga'], D_ - .08)))
        return U
def octava(k=1.0, alto=.016):
    """La octava raya del piso llena de oro vivo: en el patio está vacía, como la de su frente. Va creciendo de adentro hacia afuera (k de 0 a 1)."""
    def arma():
        m = TM.Modelo('Octava', 5); TM.materiales_t(m); m.pieza('Octava', (0, 0, 0)); [TM.mancha(m, lambda x, y, h=0.0: TM._suelo(y, x, h), q, TM.BLANCO, 'SelloVivo', alto) for q in TM.raya_tigre([(0, 1.245), (.03, 1.05), (0, .825)], .064, sem=40, ramas=0)]; return L.de_mundo(m)
    q = P2._una('octava', arma); T = q.T.copy(); T[..., 0] = .825 + (T[..., 0] - .825)*max(.001, k); return L.Cosas(T, q.C, q.E, q.M, q.nombres)
def pega(U, q, x, y, al):
    """Pone un letrero con transparencia."""
    if al <= .004: return
    x, y = int(x), int(y); h_, w = q.shape[:2]; x0, y0 = max(0, x), max(0, y); x1, y1 = min(U.shape[1], x + w), min(U.shape[0], y + h_)
    if x1 <= x0 or y1 <= y0: return
    q = q[y0 - y:y1 - y, x0 - x:x1 - x]; a = q[..., 3:4].astype(np.float32)/255*al; v = U[y0:y1, x0:x1]; v[:] = (v*(1 - a) + q[..., :3]*a + .5).astype(np.uint8)
def retoma(i, k):
    """Filma de nuevo una escena desde la toma k (0 es la primera) y deja lo de antes como estaba."""
    r = Rodaje(i); f, t = f'{OUT}/e_{i:02d}.mp4', f'{OUT}/r_{i:02d}.{os.getpid()}.mp4'; n0 = next(n for n in range(r.cuadros()) if r.toma(r.reloj(n/FPS)) >= k); v = cv2.VideoCapture(f); p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'medium', '-crf', '13', '-pix_fmt', 'yuv420p', t], stdin=subprocess.PIPE); t0 = time.time()
    for n in range(n0): ok, q = v.read(); assert ok; p.stdin.write(q[..., ::-1].tobytes())
    for n in range(n0, r.cuadros()): p.stdin.write(r.cuadro(n/FPS).tobytes())
    p.stdin.close(); p.wait(); os.replace(f, f'{OUT}/antes_{i:02d}.mp4'); os.replace(t, f); print('retoma', i, r.clip, 'desde el cuadro', n0, 'de', r.cuadros(), round(time.time() - t0), 's', flush=True)
def remienda(i, t0, t1, antes=8):
    """Filma de nuevo solo un pedazo de una escena (de t0 a t1, en segundos de la escena) y deja lo demás como estaba. Arranca unos cuadros antes, para que la luz se asiente."""
    r = Rodaje(i); f, t = f'{OUT}/e_{i:02d}.mp4', f'{OUT}/r_{i:02d}.{os.getpid()}.mp4'; n0, n1 = int(round(t0*FPS)), int(round(t1*FPS)); v = cv2.VideoCapture(f); p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'medium', '-crf', '12', '-pix_fmt', 'yuv420p', t], stdin=subprocess.PIPE); T0 = time.time()
    for n in range(r.cuadros()):
        ok, q = v.read(); assert ok
        if n == n0: [r.cuadro(k/FPS) for k in range(max(0, n0 - antes), n0)]
        p.stdin.write((r.cuadro(n/FPS) if n0 <= n < n1 else q[..., ::-1]).tobytes())
    p.stdin.close(); p.wait(); os.replace(f, f'{OUT}/antes_{i:02d}.mp4'); os.replace(t, f); print('remienda', i, r.clip, n0, 'a', n1, 'de', r.cuadros(), round(time.time() - T0), 's', flush=True)
def sin_motas(f, cerca=26, solos=1):
    """Los puntitos sueltos que deja la luz en los bordes que se mueven: un punto que casi no se parece a ninguno de sus ocho vecinos toma el valor del medio. Las líneas finas (bigotes, hebras) quedan."""
    h, w = f.shape[:2]; g = cv2.copyMakeBorder(f, 1, 1, 1, 1, cv2.BORDER_REPLICATE); n = np.zeros((h, w), np.uint8)
    for dy, dx in ((0, 0), (0, 1), (0, 2), (1, 0), (1, 2), (2, 0), (2, 1), (2, 2)): a, b, c = cv2.split(cv2.absdiff(f, g[dy:dy + h, dx:dx + w])); n += cv2.threshold(cv2.max(cv2.max(a, b), c), cerca, 1, cv2.THRESH_BINARY_INV)[1]
    o = f.copy(); cv2.copyTo(cv2.medianBlur(f, 3), (n <= solos).astype(np.uint8), o); return o
def limpias():
    """Las escenas filmadas, sin puntitos: c_NN.mp4. Solo rehace las que cambiaron."""
    L_ = []
    for i in range(len(guion())):
        e, c = f'{OUT}/e_{i:02d}.mp4', f'{OUT}/c_{i:02d}.mp4'
        if not os.path.exists(e): continue
        L_.append(c)
        if os.path.exists(c) and os.path.getmtime(c) > os.path.getmtime(e): continue
        v = cv2.VideoCapture(e); p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '11', '-pix_fmt', 'yuv420p', c + '.tmp.mp4'], stdin=subprocess.PIPE); k = 0
        while True:
            ok, f = v.read()
            if not ok: break
            p.stdin.write(sin_motas(f).tobytes()); k += 1
        p.stdin.close(); p.wait(); os.replace(c + '.tmp.mp4', c); print('limpia', i, k, flush=True)
    return L_
def rodar(cuales=None):
    os.makedirs(OUT, exist_ok=True)
    n = len(guion())
    L_ = [Rodaje(i).largo() for i in range(n)]
    for i in (cuales if cuales is not None else sorted(range(n), key=lambda i: -L_[i])):          # las largas primero, para que las dos cámaras terminen juntas
        f = f'{OUT}/e_{i:02d}.mp4'
        if os.path.exists(f): continue
        c = f'{OUT}/e_{i:02d}.rodando'
        try: os.close(os.open(c, os.O_CREAT | os.O_EXCL))
        except FileExistsError: continue
        r = Rodaje(i); t0 = time.time(); t = f'{f}.{os.getpid()}.mp4'; p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'medium', '-crf', '15', '-pix_fmt', 'yuv420p', t], stdin=subprocess.PIPE); N = r.cuadros()
        for k in range(N): p.stdin.write(r.cuadro(k/FPS).tobytes())
        p.stdin.close(); p.wait(); os.replace(t, f); os.remove(c); print('lista', i, r.clip, N, 'cuadros', round(time.time() - t0), 's', round((time.time() - t0)/N, 2), 's por cuadro', flush=True)
def _chico(r, tv, w, h_, ms):
    """Un cuadro suelto, chico y rápido, para mirar la puesta en escena."""
    global W, H
    a, b = W, H; W, H = w, h_; os.environ['MUESTRAS'] = str(ms); r.k = -1; r.ant = None
    try: im = r.cuadro(tv, letrero=False, solo=True)
    finally: W, H = a, b; os.environ.pop('MUESTRAS')
    return im
def mirar(n, salida, cuales=None, w=int(os.environ.get('ANCHO', 384)), h_=int(os.environ.get('ANCHO', 384))*9//16, tramo=None, ms=6):
    I = []
    for i in (cuales if cuales is not None else range(len(guion()))):
        r = Rodaje(i); D_ = r.largo(); a, b = tramo or (0, D_)
        for k in range(n):
            tv = a + (b - a)*(k + .5)/n; im = _chico(r, tv, w, h_, ms); cv2.putText(im, f'{i} {r.clip} {r.reloj(tv):.2f}', (6, h_ - 8), 0, .42, (255, 255, 255), 1, cv2.LINE_AA); I.append(im)
        print(i, r.clip, round(D_, 2), flush=True)
    c = n if (cuales is None or len(cuales) > 1) and n <= 6 else min(6, n); I += [np.zeros_like(I[0])]*((-len(I)) % c); Image.fromarray(np.concatenate([np.concatenate(I[k:k + c], 1) for k in range(0, len(I), c)])).save(salida, quality=88)
if __name__ == '__main__':
    a = sys.argv[1:]
    if a[0] == 'mirar': mirar(int(a[1]), a[2], [int(x) for x in a[3].split(',')] if len(a) > 3 and a[3] != '-' else None, tramo=tuple(float(x) for x in a[4].split(',')) if len(a) > 4 else None)
    elif a[0] == 'prueba': r = Rodaje(int(a[1])); ims = [Image.fromarray(r.cuadro(float(t), solo=True)) for t in a[2].split(',')]; o = Image.new('RGB', (W*len(ims), H)); [o.paste(q, (k*W, 0)) for k, q in enumerate(ims)]; o.save(a[3], quality=92)
    elif a[0] == 'rodar': rodar([int(x) for x in a[1:]] or None)
    elif a[0] == 'largo': L_ = [(e['clip'], round(Rodaje(i).largo(), 2)) for i, e in enumerate(guion())]; print(L_, round(sum(q[1] for q in L_), 2), 's')
    elif a[0] == 'retoma': retoma(int(a[1]), int(a[2]))
    elif a[0] == 'remienda': remienda(int(a[1]), float(a[2]), float(a[3]))
    elif a[0] == 'limpias': limpias()
    elif a[0] == 'junta': import tigre_sonido; tigre_sonido.junta(a[1])
