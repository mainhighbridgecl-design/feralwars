"""El video de la Pantera Muay Thai: quién es, sus 17 ataques contra el retador 1001 y cómo termina. Filmado con la luz de pantera_luz.py.

    python3 herramientas/pantera_video.py mirar 4 salida.jpg [escenas] [t0,t1]     cuadros chicos de cada escena
    python3 herramientas/pantera_video.py prueba <escena> 0.5,1.2 salida.jpg       cuadros enteros
    python3 herramientas/pantera_video.py rodar [escenas] | junta salida.mp4       cada escena queda en SALIDA y se puede retomar
Una escena es una animación con una o varias tomas; cada toma mueve la cámara por puntos C(segundo, giro, altura, distancia, x, y, z), con el foco en el lugar de Nin.
"""
import math, os, subprocess, sys, time
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI)
import numpy as np, cv2
import pantera_lamina2 as P2
from pantera_lamina2 import *
from actor import ks as claves, sube, pulso, campana, lim
import caracol_rival as RR
from caracol_rival import pose, en_guardia, QUIETO, GUARDIA as RG, TIRADO, SUSTO
OUT = os.environ.get('SALIDA', '/tmp/pantera_video'); W, H, FPS = 1280, 720, 30; G = AT.GOLPES; h = lambda c, i=0: G[c][i]
def C(t, g, a, d, x, y, z, *f): return (t, (g, a, d, x, y, z), *f)
def T_(*q, W=None, luna=None, corr=None, abre=None, solo=False, **luz): return dict(q=list(q), W=W, luna=luna, corr=corr, abre=abre, solo=solo, luz=luz)          # solo: sin el retador, que taparía
def E_(texto, clip, t0, t1, *tomas, vuelta=False, **k):
    """vuelta: Nin a la derecha, pegando hacia la izquierda (la misma escena vista desde el otro costado)."""
    e = dict(texto=texto, clip=clip, t0=t0, t1=t1, tomas=[q if isinstance(q, dict) else T_(*q) for q in tomas], **k)
    if vuelta: da = lambda w: w and (-w[0], w[1], -w[2]); e['W'] = da(e['W']); [q.update(W=da(q['W']), q=[(c[0], (-c[1][0], *c[1][1:]), *c[2:]) for c in q['q']]) for q in e['tomas']]
    return e
def est(c, *q): return [(TB.texto_estado(TB.DE[c]['estados'][i]), TB.color(TB.DE[c]['estados'][i]), a, b) for i, a, b in q]

# ------------------------------------------------------------------------------ lo que hace el retador cuando no lo están golpeando
def r_ven(t): P = en_guardia(t); s = .5 + .5*math.sin(26*t); return [pose(P, lugar=(-.78, 0, 2.45 + .25*sube(t, 1.1, 1.5)), mira=164, pierna_d=(P['pierna_d'][0] - 5*s, 0, 4), pierna_i=(P['pierna_i'][0] + 5*s, 0, -4), brazo_d=(P['brazo_d'][0] - 4*s, 0, 6), ojos=1 if t > .9 else 0, boca=3)]
def r_pega(t):          # el único golpe que le acierta
    a, b = pose(RG, cuerpo=(-6, -34, 0), brazo_i=(20, 0, -20), codo_i=(-90, 0, 0), ojos=2, boca=2), pose(RG, cuerpo=(26, 34, 0), cabeza=(-8, -30, 0), brazo_i=(-96, 0, 4), codo_i=(-4, 0, 0), brazo_d=(-30, 0, 12), pierna_i=(-40, 0, -4), rod_i=30, ojos=2, boca=2); w = sube(t, .30, .65); P = RR.mezcla(b, en_guardia(t), w); k = sube(t, .8, 1.0); return [pose(RR.mezcla(P, SUSTO, .7*k), lugar=(0, 0, .92 + .85*sube(t, .25, .7)))]
def r_caido(t):          # en el piso, y se para mientras lo esperan
    L = (-.86, 0, 2.05)
    if t < 1.15: k = math.sin(9*t)*.5; return [pose(TIRADO, cuerpo=(-88, 0, 0), lugar=L, ojos=5, boca=3, brazo_d=(-150 + 6*k, 0, 40), brazo_i=(-140, 0, -46), pierna_d=(4 + 5*k, 0, 10), pierna_i=(6, 0, -10))]
    P1 = pose(QUIETO, lugar=L, ojos=0 if t < 2.45 else 4, boca=1); return [RR.se_para(t, 1.15, pose(TIRADO, cuerpo=(-88, 0, 0), lugar=L, ojos=5, boca=3), P1, .95)] if t < 2.12 else [pose(P1, brazo_d=(-20*sube(t, 2.2, 2.5) - 76*sube(t, 2.3, 2.6), 0, 10), codo_d=(-60*sube(t, 2.3, 2.6), 0, 0))]
def r_perdio(t): return [pose(TIRADO, cuerpo=(-88, 0, 0), lugar=(1.15, 0, .85), mira=150, ojos=5, boca=3, brazo_d=(-150, 0, 40), brazo_i=(-140, 0, -46), pierna_d=(4 + 4*math.sin(3*t), 0, 10), pierna_i=(6, 0, -10))]
def r_gana(t):
    """Le acertó, no lo puede creer, le devuelve el saludo y mira subir el farol."""
    b = pose(RG, cuerpo=(26, 34, 0), cabeza=(-8, -30, 0), brazo_i=(-96, 0, 4), codo_i=(-4, 0, 0), brazo_d=(-30, 0, 12), pierna_i=(-40, 0, -4), rod_i=30, ojos=2, boca=2); no = pose(QUIETO, brazo_d=(-96, 0, 10), brazo_i=(-96, 0, -10), codo_d=(-70, 0, 0), codo_i=(-70, 0, 0), cuerpo=(-6, 0, 0), ojos=1, boca=4); wai = pose(QUIETO, brazo_d=(-70, 0, -16), brazo_i=(-70, 0, 16), codo_d=(-76, 0, 0), codo_i=(-76, 0, 0), cuerpo=(26*pulso(t, 3.5, 3.85, 4.2, 4.6), 0, 0), cabeza=(16*pulso(t, 3.5, 3.85, 4.2, 4.6), 0, 0), ojos=3 if 3.6 < t < 4.35 else 0, boca=0); mi = pose(QUIETO, cabeza=(-4 - 26*sube(t, 7.3, 8.6), 0, 5), brazo_d=(-6, 0, 6), brazo_i=(-6, 0, -6), ojos=0 if t < 7.4 else 1 if t < 8.2 else 4, boca=0 if t < 7.4 else 4 if t < 8.4 else 1)
    ad = pose(QUIETO, cabeza=(18, 30, 0), cuerpo=(8, 0, 0), brazo_d=(-6, 0, 6), brazo_i=(-6, 0, -6), ojos=3, boca=1)          # y al final baja la cabeza por él
    Q_ = RR.claves(t, (0, b), (.35, b), (.85, en_guardia(.4)), (1.45, no), (2.9, no), (3.4, wai), (4.5, wai), (5.1, mi), (10.3, mi), (10.9, ad), (20, ad))
    if t < 2.30: x, z, gi = 0.0, float(claves(t, (0, .95), (.3, .95), (.9, 1.75))), 180.0          # primera toma: frente a frente
    else: x, z, gi = (float(claves(t, *q)) for q in (((2.3, -1.02), (4.5, -1.02), (4.6, -1.50), (6.9, -1.50), (7.7, -1.12), (20, -1.12)), ((2.3, 1.45), (4.6, 1.45), (6.6, .75), (7.7, .30), (20, .30)), ((2.3, 150.0), (5.2, 150.0), (6.8, 60.0), (9.0, 26.0), (10.6, 10.0), (20, 10.0))))          # las demás: a un lado, para no tapar
    if 6.7 < t < 7.6: s = math.sin(11*t); Q_ = pose(Q_, pierna_d=(-22*s, 0, 4), pierna_i=(22*s, 0, -4), rod_d=16 + 14*max(0, -s), rod_i=16 + 14*max(0, s))
    return [pose({**Q_, 'ojos': int(round(Q_['ojos'])), 'boca': int(round(Q_['boca']))}, lugar=(x, 0, z), mira=gi)]

# ------------------------------------------------------------------------------ guion
A9 = lambda x, z=-.2: (x, z, 90)
def guion():
    N0 = (0, 0, 0)
    return [
        E_('El campeón del ring de los mil faroles', 'Idle_loop', 0, 3.7, T_(C(0, -16, -7, 6.0, 0, 1.20, 0), C(3.7, -10, -5, 3.3, 0, 1.52, 0), luna=(17, 13), corr=1), titulo=True, W=N0),
        E_('Mil peleas, mil faroles. Nunca perdió', 'Cuenta_faroles', .15, 4.05, T_(C(.15, -38, -9, 5.2, .10, 1.65, 0), C(2.42, -26, -11, 4.2, .12, 1.80, 0)), T_(C(2.42, -20, 1, 2.9, -.10, 1.18, .10), C(3.0, -14, 0, 2.6, -.03, 1.44, .10), C(4.05, -10, 0, 2.4, 0, 1.55, .10)), W=N0),
        E_('Nada lo saca de su calma', 'Medita', 1.0, 5.1, T_(C(1.0, -24, 5, 4.4, 0, .85, 0), C(2.45, -34, 3, 3.0, .02, 1.05, .06), C(3.2, -38, 2, 2.6, .10, 1.24, .12), C(5.1, -30, 1, 2.6, .10, 1.30, .12)), W=N0),
        E_('Se venda con los dientes', 'Se_venda', .5, 2.8, T_(C(.5, -28, 0, 2.7, .02, 1.42, .10), C(2.8, -16, -1, 2.2, .02, 1.54, .12)), W=N0),
        E_('Entrena hasta cansar a su sombra', 'Sombra', 0, 3.55, T_(C(0, -34, 1, 5.0, 0, 1.12, .12), C(3.55, 16, -2, 5.2, 0, 1.18, .22)), W=N0),
        E_('Saluda antes de pegar. Siempre', 'Saluda', .15, 2.55, T_(C(.15, 0, -4, 4.3, 0, 1.36, 0), C(2.55, 0, -4, 3.5, 0, 1.44, 0), luna=(13, 12), corr=0), W=N0),
        E_('Te vio: la corona, al poste', 'Te_vio', 0, 3.17, T_(C(0, -12, 0, 2.5, 0, 1.66, .06), C(1.0, -8, 0, 2.1, 0, 1.70, .06)), T_(C(1.0, -10, 0, 5.4, .45, 1.45, 0), C(2.0, -13, -1, 5.6, .85, 1.52, 0), C(2.78, -15, -1, 5.3, 1.20, 1.62, 0), C(3.17, -14, -1, 5.0, 1.0, 1.60, 0)), W=N0, corona=False, abre=0),
        E_('Llega el retador 1001', 'Te_invita', .05, 2.15, T_(C(.05, 4, 3, 5.6, -.20, 1.12, 1.25), C(2.15, -3, 0, 4.7, -.18, 1.26, 1.05)), W=(0, -.7, 0), rival=r_ven),
        # ---- a golpes
        E_('Uno, dos... codo', 'Uno_dos', 0, 1.95, T_(C(0, 2, 3, 5.3, 0, 1.10, .72), C(.63, 8, 2, 4.9, 0, 1.15, .80), C(1.20, 17, 1, 4.5, 0, 1.20, .88), C(1.95, 21, 2, 5.0, 0, 1.12, 1.05)), W=A9(-.95), vuelta=True, ataque=1),
        E_('Canillazo', 'Canillazo', 0, 2.10, T_(C(0, 32, 0, 4.9, 0, 1.05, .70), C(.93, 23, -2, 4.5, 0, 1.18, .82), C(2.10, 13, 1, 5.2, 0, 1.05, 1.0)), W=A9(-.95), ataque=2, est=est('Canillazo', (0, h('Canillazo') + .05, 9))),
        E_('Patada de freno', 'Teep', 0, 1.85, T_(C(0, 6, 1, 4.9, 0, 1.12, .75), C(.80, 9, 0, 4.7, 0, 1.12, 1.0), C(1.30, 14, 2, 6.0, 0, .98, 1.85, 'd'), C(1.85, 16, 3, 6.3, 0, .92, 1.95)), W=A9(-1.5), ataque=3, est=est('Teep', (0, h('Teep') + .05, 9))),
        E_('Rodillazo volador', 'Rodillazo_volador', 0, 2.75, T_(C(0, 30, 0, 6.4, 0, 1.15, 1.65), C(.72, 26, -3, 5.8, 0, 1.32, 2.0), C(1.17, 14, -3, 5.0, 0, 1.38, 3.25), C(1.85, 8, 1, 5.8, 0, 1.10, 3.7), C(2.75, 14, 2, 6.6, 0, 1.10, 2.1)), W=A9(-2.95), vuelta=True, ataque=4, est=est('Rodillazo_volador', (0, h('Rodillazo_volador') + .05, 9))),
        E_('Codo giratorio', 'Codo_giratorio', 0, 2.05, T_(C(0, 6, 4, 5.0, 0, 1.12, .70), C(.97, 16, 2, 4.4, 0, 1.22, .85), C(2.05, 26, 2, 4.9, 0, 1.10, 1.1)), W=A9(-.95), ataque=5, est=est('Codo_giratorio', (0, h('Codo_giratorio') + .05, 9))),
        E_('Clinch: su único agarre', 'Clinch', 0, 3.10, T_(C(0, 10, 2, 4.9, 0, 1.12, .70), C(.80, 15, 1, 4.3, 0, 1.12, .72), C(1.97, 28, 0, 3.8, 0, 1.12, .70), C(2.37, 22, 2, 4.6, .15, 1.10, .85), C(3.10, 14, 4, 6.0, .55, .90, 1.3)), W=A9(-.85), vuelta=True, ataque=6, est=est('Clinch', (0, h('Clinch') + .10, 9))),
        E_('Barrida', 'Barrida', 0, 2.20, T_(C(0, 8, 8, 5.2, 0, .95, .60), C(1.13, 14, 5, 4.6, 0, .82, .85), C(2.20, 24, 5, 5.4, 0, .80, 1.2)), W=A9(-.85), ataque=7, est=est('Barrida', (0, h('Barrida') + .05, 9))),
        E_('Si te caes, te espera', 'Espera', .25, 3.15, T_(C(.25, 6, -2, 5.6, -.24, 1.05, 1.1), C(3.15, -2, -4, 4.7, -.20, 1.20, .95)), W=(0, -.9, 0), rival=r_caido),
        E_('Contragolpe: no le pegues ahora', 'Contragolpe', 0, 2.65, T_(C(0, 22, 6, 4.9, 0, 1.12, .70), C(1.05, 15, 5, 4.4, 0, 1.14, .66), C(1.40, 18, 2, 4.4, 0, 1.22, .74, 'a'), C(2.65, 25, 3, 5.0, 0, 1.08, 1.05)), W=A9(-.85), vuelta=True, ataque=8, est=est('Contragolpe', (0, h('Contragolpe') + .05, 9))),
        # ---- de magia
        E_('Rugido alto', 'Rugido_alto', 0, 2.35, T_(C(0, 36, 0, 4.2, 0, 1.25, .55), C(.90, 32, 0, 4.6, 0, 1.25, .85), C(1.28, 16, 3, 7.2, 0, 1.15, 2.75), C(1.75, 13, 4, 8.3, 0, 1.0, 3.0), C(2.35, 10, 4, 8.4, 0, 1.0, 3.05)), W=A9(-2.95), ataque=9, est=est('Rugido_alto', (0, h('Rugido_alto', 1) + .05, 9))),
        E_('Rugido bajo: ¡salta!', 'Rugido_bajo', 0, 2.60, T_(C(0, 28, 6, 6.8, 0, 1.0, 2.0), C(1.0, 24, 5, 6.4, 0, 1.0, 2.0), C(1.45, 15, 5, 6.8, 0, 1.30, 2.8), C(2.60, 8, 6, 5.8, 0, .98, 3.2)), W=A9(-2.45), vuelta=True, ataque=10, est=est('Rugido_bajo', (0, h('Rugido_bajo') + .80, 9))),
        E_('Gancho de luna', 'Gancho_de_luna', 0, 2.55, T_(C(0, 22, 0, 4.9, 0, 1.10, .70), C(.86, 16, -3, 4.6, 0, 1.12, .78), C(1.16, 14, -5, 6.4, 0, 1.80, 1.0, 'd'), C(1.62, 12, -3, 6.8, 0, 1.70, 1.35), C(2.55, 10, 2, 6.4, 0, 1.10, 1.6)), W=A9(-1.05), ataque=11, est=est('Gancho_de_luna', (0, h('Gancho_de_luna') + .05, 9))),
        E_('El sello de las ocho armas', 'Ocho_armas', 0, 2.75, T_(C(0, 12, 9, 6.2, 0, 1.0, .60), C(.80, 16, 13, 6.4, 0, .90, .70), C(1.67, 23, 16, 6.6, 0, .90, .85), C(2.75, 30, 14, 7.2, 0, .95, 1.3)), W=(0, 0, 90), vuelta=True, ataque=12, est=est('Ocho_armas', (0, h('Ocho_armas', 1) + .05, 9))),
        E_('Lluvia de faroles', 'Lluvia_de_faroles', 0, 3.90, T_(C(0, 32, 1, 6.0, 0, 1.45, 1.15), C(1.2, 28, 4, 6.5, 0, 1.70, 1.40), C(3.15, 19, 10, 6.6, 0, 1.12, 1.95), C(3.90, 15, 9, 6.4, 0, 1.0, 2.1)), W=(-1.7, -.3, 90), ataque=13, est=est('Lluvia_de_faroles', (0, h('Lluvia_de_faroles', 8) + .05, 9))),
        E_('Los cinco maestros', 'Cinco_maestros', 0, 3.60, T_(C(0, 34, 4, 5.8, 0, 1.12, 1.25), C(.85, 30, 8, 7.2, 0, 1.26, 1.95), C(2.50, 17, 9, 6.6, 0, 1.12, 2.45), C(3.60, 13, 8, 6.8, 0, 1.0, 2.45)), W=(-1.7, -.3, 90), vuelta=True, ataque=14, est=est('Cinco_maestros', (0, h('Cinco_maestros') + .08, 9))),
        E_('Wai khru: reza, y nada lo mueve', 'Wai_khru', 0, 3.60, T_(C(0, 26, 3, 4.6, 0, 1.0, .40), C(2.45, 14, 3, 4.3, 0, .98, .62), C(2.75, 12, 0, 4.8, 0, 1.18, .62), C(3.60, 9, 3, 6.4, 0, 1.08, 1.75)), W=A9(-.85), ataque=15, est=est('Wai_khru', (0, h('Wai_khru', 1) + .05, 9))),
        E_('El último rugido: cuenta hasta ocho', 'Ultimo_rugido', 0, 5.70, T_(C(0, 30, 9, 7.6, 0, 1.08, 2.0), C(2.30, 25, 10, 6.8, 0, 1.02, 1.8), C(2.86, 25, 5, 5.4, 0, 1.25, .90), C(3.02, 27, 4, 7.8, 0, 1.45, 2.40, 'a'), C(4.05, 17, 6, 8.6, 0, 1.30, 3.3)), T_(C(4.05, 24, 0, 3.7, 0, 1.18, .30), C(5.70, 15, 0, 3.1, 0, 1.28, .30)), W=A9(-2.1), vuelta=True, ataque=16, est=est('Ultimo_rugido', (0, h('Ultimo_rugido', 8) + .30, 4.05))),
        # ---- la rabieta
        E_('Alguien, por fin, le pega bien', 'Golpe_fuerte', 0, 1.62, T_(C(0, 2, 0, 3.9, 0, 1.36, .35), C(.30, 8, 0, 3.8, 0, 1.36, .15), C(.80, 24, 0, 3.0, 0, 1.46, -.30), C(1.25, 23, -1, 2.35, 0, 1.58, -.36), C(1.62, 20, -1, 2.4, 0, 1.56, -.08)), W=A9(-.6), rival=r_pega, eventos=[(0.0, 'golpe', (0, 1.42, .72), (0, .2, -1), 1.2), (.40, 'pie', (0, 0, -.2), (0, 0, -1), .8)]),
        E_('¡POR FIN!', 'Por_fin', 0, 7.0, T_(C(0, 6, 0, 4.1, 0, 1.32, .45), C(.58, 14, 0, 3.7, 0, 1.36, .40)), T_(C(.58, -32, -1, 3.0, 0, 1.46, .12), C(1.05, -24, -2, 2.7, 0, 1.54, .12), C(1.50, -16, -4, 2.15, 0, 1.62, .12), W=(0, -.5, 0), solo=True, luna=(13, 12)), T_(C(1.50, 16, 1, 5.0, 0, 1.15, 1.0), C(3.55, 23, 0, 4.7, 0, 1.18, 2.0), C(4.14, 18, -4, 4.7, 0, 1.15, 2.15), C(4.48, 13, -6, 6.6, 0, 1.90, 2.4, 'd'), C(5.30, 9, 0, 7.0, 0, 1.30, 2.6)), T_(C(5.30, 26, 1, 3.7, 0, 1.12, .20), C(7.0, 15, 0, 3.0, 0, 1.22, .22)), W=A9(-1.6), ataque=17, est=est('Por_fin', (0, h('Por_fin') + .05, 5.3))),
        E_('Si gana, suelta un farol con tu huella', 'Victoria', .30, 4.50, T_(C(.30, -26, -1, 3.9, .02, 1.15, .20), C(1.7, -18, -2, 3.0, .02, 1.25, .30), C(2.9, -12, -6, 3.8, .02, 1.65, .20), C(4.50, -6, -14, 5.2, .05, 2.55, .0)), W=(0, -.4, 0), rival=r_perdio, eventos=()),
        E_('Y el día que pierde...', 'Muerte', 0, 13.7, T_(C(0, 24, 0, 4.6, 0, 1.25, .45), C(1.42, 16, 1, 4.6, 0, 1.0, .45), C(2.30, 14, 1, 4.2, 0, .95, .45), W=A9(-.8)), T_(C(2.30, 12, -1, 3.5, .02, 1.10, .15), C(3.10, 7, -1, 2.6, .02, 1.22, .10), C(4.55, 4, 0, 3.0, 0, 1.05, .10)), T_(C(4.55, 20, 3, 2.8, 0, .92, .35), C(5.90, 13, 3, 1.95, .04, .95, .50), C(7.00, 8, 0, 2.9, 0, 1.18, .30)), T_(C(7.00, -8, -5, 4.4, -.2, 1.35, .20), C(8.60, -2, -11, 6.0, -.2, 2.15, 0), C(10.1, 1, -4, 5.6, -.34, 1.18, 0), C(13.7, 6, -1, 3.35, -.17, .95, .20), luna=(17, 14), corr=0, W=(0, -1.7, 0)), W=(0, -.6, 0), rival=r_gana, eventos=[(0.0, 'golpe', (0, 1.42, .72), (0, .2, -1), 1.5), (1.40, 'pie', (0, 0, .2), (0, 0, 1), .8), (2.28, 'pie', (0, 0, 0), (0, 0, 1), .6)], final=[(10.2, 'Mil una peleas. Una derrota.'), (11.2, 'Y su primera sonrisa.')], apaga=.9)]

# ------------------------------------------------------------------------------ rodaje
PARA = dict(golpe=(.75, .10), piso=(1.0, .06), fuego=(1.1, .08))          # desde qué fuerza se congela un instante, y cuánto
TIEMBLA = dict(golpe=.016, piso=.034, cae=.013, fuego=.022, ruge=.036, toc=.005, nota=.004)
_CI = {}
class Rodaje:
    def __init__(s, i, e=None):
        os.makedirs(OUT, exist_ok=True); s.i, s.e = i, e or guion()[i]; s.a = escena(VIVO); s.clip = s.e['clip']; s.ev = Q.EVENTOS.get(s.clip, ()) if 'eventos' not in s.e else s.e['eventos']; s.ini = [q['q'][0][0] for q in s.e['tomas']]; s.k = -1; s.F = None; s.riv = s.e.get('rival', AT.RIVAL.get(s.clip) if s.e.get('ataque') else None)
        s.fre = [(t, PARA[q][1]*min(1.6, k)) for t, q, _, _, k in s.ev if q in PARA and k >= PARA[q][0] and t >= s.e['t0'] and not (s.clip == 'Cinco_maestros')] if s.e.get('ataque') or s.e.get('eventos') else []; s.dc = s.a.anims[s.clip][1]; s._letras()
    def reloj(s, tv):
        """Segundo del clip para el segundo tv de la escena: en los golpes fuertes el tiempo se detiene casi del todo un instante."""
        x = tv + s.e['t0']
        for a, d in sorted(s.fre): a = a + .02; x = a + max(.10*min(x - a, d), x - a - d*.90) if x > a else x
        return x
    def largo(s): return s.e['t1'] - s.e['t0'] + sum(.90*d for _, d in s.fre)
    def cuadros(s): return int(round(s.largo()*FPS))
    def toma(s, t): return max(0, int(np.searchsorted(s.ini, t + 1e-6, side='right')) - 1)
    def pone(s, k):
        """Al cambiar de toma: el lugar de los dos, la luna, el cielo y las luces."""
        T = s.e['tomas'][k]; s.W = Q.donde(*(T['W'] or s.e['W'])); g0 = T['q'][0][1][0]; s.g0 = g0; gs = [q[1][0] for q in T['q']]; me = (min(gs) + max(gs))/2; lu = T['luna'] or (12, 11); co = T['corr'] if T['corr'] is not None else (4 if s.i % 2 else -5); s.lu = (180 + me + co, *lu); s.me = me
        c = (s.lu, s.i % 7); z = {**dict(clave=1.25, contra=1.6, relleno=1.35), **T['luz'], **s.e.get('luz', {})}; s.lz = lambda LU: S.noche(me, s.lu, extra=LU, **z)
        if s.F is not None: s.F.suelta()
        s.F = L.Filma(W, H, S.cielo(luna=s.lu, faroles=1.0, sem=5 + s.i % 3).tenue(.80), mira=180 + me, muestras=int(os.environ.get('MUESTRAS', 4)), caminos=2, vueltas=3); ab = T['abre'] if T['abre'] is not None else s.e.get('abre'); la = (1 if me > 0 else -1) if ab is None else ab; s.ring = P2._una(('ring', la), lambda: Q.abre_ring(ring(), la)); s.k = k; s.ant = None
    def cam(s, t):
        v = claves(t, *s.e['tomas'][s.k]['q']); dx = dy = 0.0
        for a, q, p, d, k in s.ev:
            if t >= a and q in TIEMBLA: u = t - a; am = TIEMBLA[q]*k; f = math.exp(-(4.2 if q == 'ruge' else 8.5)*u); dy += am*f*math.sin(u*68 + 1.3); dx += am*.7*f*math.sin(u*55)
        d = v[2]*(1 + .10*dx); return v[0], v[1], d, Q.lleva(s.W, v[3:6]) + np.array([dx, dy, 0])
    def cuadro(s, tv, letrero=True, solo=False):
        t = s.reloj(tv); k = s.toma(t)
        if k != s.k or solo: s.pone(k)
        an = s.ant if s.ant is not None else max(s.ini[k], t - 1/FPS); lp = s.clip.endswith('_loop'); tc = lambda x: (x % s.dc) if lp else min(s.dc, x); clip = s.clip; W_ = s.W; M = Q.mundo(s.a, clip, tc(t), W_); Ma = Q.mundo(s.a, clip, tc(an), W_)
        if clip == 'Muerte' and t > 9.6: s._sube(M, t); s._sube(Ma, an)
        K = [L.de_modelo(s.a, M, antes=Ma), s.ring]; Mo, N, LU = Q.Monton(), [], []; RI = []
        if s.riv and not s.e['tomas'][k].get('solo'): RI = s.riv(t); RA = s.riv(an); K += [Q.mueve(P2._reta().cosas(p, a), W_) for p, a in zip(RI, RA)]
        for ev in s.ev: Q.evento(t, ev, Mo, N, LU, sem=s.i)
        for p in RI:
            ti = float(np.mean(p['tinte']))
            if ti < .8: [N.append((np.asarray(p['lugar'], float) + np.array([.10*math.sin(5*i + 2*t), .55 + 1.0*((t*1.3 + i/7) % 1), .10*math.cos(4*i)]), .10 + .26*((t*1.3 + i/7) % 1), '#3a3440', .42*(1 - (t*1.3 + i/7) % 1)*min(1, ((t*1.3 + i/7) % 1)*5)*(1 - ti)*1.5)) for i in range(7)]
        q = Mo.cosas(); K += [Q.mueve(q, W_)] if q is not None else []; N = [(Q.lleva(W_, c), r, co, al) for c, r, co, al in N]; LU = [(l[0], *Q.lleva(W_, l[1:4]), *l[4:]) for l in LU] + Q.luces_de(s.a, M); g, a, d, fo = s.cam(t); cm = camara(giro=math.radians(g), altura=math.radians(a), distancia=d, foco=tuple(fo)); K.append(Q.pavesas(tv + 3.0 + 5*s.i, ojo=cm[0]))
        if s.e.get('corona', s.clip not in ('Idle_loop', 'Cuenta_faroles', 'Medita', 'Se_venda', 'Saluda', 'Te_vio')): K.append(P2._una('co', lambda: Q.corona_en_poste(s.a, 'Te_vio')))
        lz, am = s.lz(LU); fr = max([0.0] + [(.95 if q in ('golpe', 'fuego', 'ruge') else .6)*math.exp(-9*(t - a_)) for a_, q, _, _, k_ in s.ev if t >= a_ - .001] + ([.35] if any(n[:8] in ('FxRugido', 'FxLuna') for n in s._fx(M)) else []))
        U = s.F.cuadro(K, cm, 30, lz, am, marcas=Q._marcas(clip, t, W_) if s.e.get('ataque') else (), extra=L.nubes(N) if N else None, fresco=min(1.0, fr), vineta=.26); s.ant = t; return s.letras(U, tv, t) if letrero else U
    def _fx(s, M): return [s.a.nodos[i]['name'] for i in s.fxi if i in M and np.linalg.norm(M[i][:3, :3], axis=0).max() > .02]
    fxi = ()
    def _sube(s, M, t):
        """En el .glb el farol se achica a lo lejos al terminar la muerte; acá sigue subiendo entero mientras salen los rótulos."""
        i = next(i for i, q in enumerate(s.a.nodos) if q['name'] == 'FxFarolN'); u0, u = 9.6 - 7.42, t - 7.42; f = lambda u: np.array([.06*math.sin(1.5*u), .16*u + .20*u*u, .02*u])
        if t <= 9.6: return
        if getattr(s, '_mf', (None,))[0] != s.k: s._mf = (s.k, Q.mundo(s.a, s.clip, 9.6, s.W)[i].copy())
        m = s._mf[1].copy(); m[:3, 3] += f(u) - f(u0); M[i] = m
    # ---- letreros, como los demás videos
    def _letras(s):
        s.fxi = [i for i, q in enumerate(s.a.nodos) if q['name'][:8] in ('FxRugido', 'FxLuna')]; e = s.e; num = f"{e['ataque']}" if e.get('ataque') else ''; p = letra(27, 600); fn = letra(25, 850); d = ImageDraw.Draw(Image.new('L', (4, 4))); w1 = d.textlength(num, font=fn) + 16 if num else 0; w, hh = int(w1 + d.textlength(e['texto'], font=p) + 46), 48; k = 4; s.R = Image.new('RGBA', (w, hh), (24, 27, 40, 0)); ma = Image.new('L', (w*k, hh*k), 0); ImageDraw.Draw(ma).rounded_rectangle((0, 0, w*k - 1, hh*k - 1), hh*k//2, fill=226); s.R.putalpha(ma.resize((w, hh), Image.LANCZOS)); d = ImageDraw.Draw(s.R)
        if num: d.text((22, hh/2), num, font=fn, fill=(*ORO, 255), anchor='lm')
        d.text((22 + w1, hh/2), e['texto'], font=p, fill=(*CLARO, 255), anchor='lm'); s.R = np.array(s.R); T = Image.new('RGBA', (1000, 82), (0, 0, 0, 0)); f = letra(52, 900); d = ImageDraw.Draw(T); w1 = d.textlength(NIVEL, font=f)
        for dx, dy, c1, c2 in ((2, 3, (16, 18, 28, 210), (16, 18, 28, 210)), (0, 0, (*ORO, 255), (*CLARO, 255))): d.text((2 + dx, 4 + dy), NIVEL, font=f, fill=c1); d.text((2 + w1 + 24 + dx, 4 + dy), TITULO, font=f, fill=c2)
        s.Tt = np.array(T); s.Fi = [(s._ficha(tx, c), a, b) for tx, c, a, b in e.get('est', [])]; s.Fn = []
        for a, tx in e.get('final', ()): f = letra(44, 800); w = int(d.textlength(tx, font=f)) + 12; q = Image.new('RGBA', (w, 64), (0, 0, 0, 0)); d2 = ImageDraw.Draw(q); [d2.text((6 + dx, 6 + dy), tx, font=f, fill=c) for dx, dy, c in ((2, 3, (16, 18, 28, 220)), (0, 0, (*CLARO, 255)))]; s.Fn.append((a, np.array(q)))
    @staticmethod
    def _ficha(tx, col):
        f = letra(27, 800); w, h_, k = int(ImageDraw.Draw(Image.new('L', (4, 4))).textlength(tx, font=f)) + 66, 48, 4; R = Image.new('RGBA', (w, h_), (*rgb_(col), 0)); ma = Image.new('L', (w*k, h_*k), 0); ImageDraw.Draw(ma).rounded_rectangle((0, 0, w*k - 1, h_*k - 1), h_*k//2, fill=248); R.putalpha(ma.resize((w, h_), Image.LANCZOS)); d = ImageDraw.Draw(R); d.ellipse((20, h_/2 - 6, 32, h_/2 + 6), fill=(30, 22, 46, 255)); d.text((44, h_/2), tx, font=f, fill=(30, 22, 46, 255), anchor='lm'); return np.array(R)
    def letras(s, U, tv, t):
        U = U.copy(); D_ = s.largo(); e = s.e
        if e.get('titulo'): pega(U, s.Tt, 32, 24, 1 - sube(tv, D_ - .45, D_ - .05))
        pega(U, s.R, 30, H - 30 - s.R.shape[0], (1.0 if s.i == 0 else sube(tv, -.05, .11))*(1 - sube(tv, D_ - .12, D_) if not e.get('final') else 1 - sube(t, 6.6, 7.0))); y = H - 30 - 48
        for R_, a, b in s.Fi:
            al = sube(t, a, a + .10)*(1 - sube(t, min(b, e['t1'] - .12), min(b, e['t1'] - .12) + .12))
            if al > 0: k = 1 + .22*campana(t, a + .07, .07); im = R_ if k < 1.01 else cv2.resize(R_, None, fx=k, fy=k, interpolation=cv2.INTER_AREA); pega(U, im, max(0, min(W - 30 - (R_.shape[1] + im.shape[1])//2, W - im.shape[1])), y - (im.shape[0] - R_.shape[0])//2, al); y -= 58
        for j, (a, q) in enumerate(s.Fn): al = sube(t, a, a + .5); al > 0 and pega(U, q, (W - q.shape[1])//2, H - 176 + 62*j, al)
        if e.get('apaga') and tv > D_ - e['apaga']: U = cv2.convertScaleAbs(U, alpha=max(0.0, 1 - sube(tv, D_ - e['apaga'], D_ - .08)))
        return U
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
    elif a[0] == 'limpias': limpias()
    elif a[0] == 'junta': import pantera_sonido; pantera_sonido.junta(a[1])
