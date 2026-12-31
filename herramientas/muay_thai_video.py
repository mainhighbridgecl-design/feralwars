"""Los videos del Tigre (fuego) y de la Pantera (electricidad): sus ataques, la ulti a varias cámaras y el desafío entre los dos. Con la luz de rayos de pantera_luz.py y los efectos de muay_thai_efectos.py.

    python3 herramientas/muay_thai_video.py mirar 4 salida.jpg [escenas] [t0,t1]      cuadros chicos de cada escena
    python3 herramientas/muay_thai_video.py prueba <escena> 0.5,1.2 salida.jpg        cuadros enteros
    python3 herramientas/muay_thai_video.py rodar [escenas] | lista | junta <video> salida.mp4       cada escena queda en SALIDA y se puede retomar
Una escena es una animación con una o varias tomas; cada toma mueve la cámara por puntos C(segundo, giro, altura, distancia, x, y, z), con el foco en el lugar del mob.
"""
import math, os, subprocess, sys, time
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI)
import numpy as np, cv2
from PIL import Image, ImageDraw
import muay_thai_pelea as MP, muay_thai_fx as F, pantera_luz as L
from muay_thai_pelea import donde, lleva, mueve, camara, hx, _una
from actor import ks as claves, sube, pulso, campana, lim
from lamina_personaje import letra, ORO, CLARO
from caracol_lamina import rgb_
import caracol_rival as RR, desafio_clips as DC, pantera_ataques as AP, tigre_ataques as AT, pantera_tabla as TP, tigre_tabla as TT
from caracol_rival import pose, en_guardia, QUIETO, GUARDIA as RG_, TIRADO, SUSTO, MAREADO
OUT = os.environ.get('SALIDA', '/tmp/muay_thai_video'); W, H, FPS = 1280, 720, 30
hp, ht = (lambda c, i=0: AP.GOLPES[c][i]), (lambda c, i=0: AT.GOLPES[c][i])
def C(t, g, a, d, x, y, z, *f): return (t, (g, a, d, x, y, z), *f)
def T_(*q, W=None, solo=False, luna=None, **luz): return dict(q=list(q), W=W, solo=solo, luna=luna, luz=luz)
def E_(q, texto, clip, t0, t1, *tomas, vuelta=False, gira=0, **k):
    """q: tigre, pantera o duo. vuelta: la misma escena vista desde el otro costado. gira: se le suma al giro de todas las cámaras."""
    e = dict(q=q, texto=texto, clip=clip, t0=t0, t1=t1, tomas=[x if isinstance(x, dict) else T_(*x) for x in tomas], **k)
    if vuelta: da = lambda w: w and (-w[0], w[1], -w[2]); e['W'] = da(e['W']); [x.update(W=da(x['W']), q=[(c[0], (-c[1][0], *c[1][1:3], -c[1][3], *c[1][4:]), *c[2:]) for c in x['q']]) for x in e['tomas']]
    if gira: [x.update(q=[(c[0], (c[1][0] + gira, *c[1][1:]), *c[2:]) for c in x['q']]) for x in e['tomas']]
    return e
def est(T, c, *q): return [(T.texto_estado(T.DE[c]['estados'][i]), T.color(T.DE[c]['estados'][i]), a, b) for i, a, b in q]
A9 = lambda x, z=-.3: (x, z, 90)
WN, WO = (-DC.MED, 0, 90), (DC.MED, 0, -90)          # dónde se paran para el desafío: Nin a la izquierda y Ocho a la derecha
def r_perdio(t): return [pose(TIRADO, lugar=(1.35, -.27, 1.25), mira=-128, girar=(-88, 0, 0), piso=False, brazo_d=(-24, 0, 74 + 5*math.sin(2.2*t)), pierna_d=(-14 + 4*math.sin(3*t), 0, 12))]
def r_metido(t):          # se metió entre los dos: les pegó, y recién ahora se da cuenta. En coordenadas del mundo
    PU = pose(RG_, cuerpo=(26, 34, 0), cabeza=(-8, -30, 0), brazo_i=(-96, 0, 4), codo_i=(-4, 0, 0), pierna_i=(-40, 0, -4), rod_i=30, ojos=2, boca=2); k = sube(t, .05, .4); q = sube(t, .55, .8); u = sube(t, 1.2, 1.45); P = RR.mezcla(PU, en_guardia(t), k); P = RR.mezcla(P, pose(QUIETO, ojos=1, boca=0), q); P = RR.mezcla(P, SUSTO, u); te = .015*math.sin(60*t)*sube(t, 1.7, 1.8); return [pose(P, lugar=(te, 0, 1.55 + .25*k + .35*sube(t, 1.6, 2.4)), mira=180, cabeza=(P['cabeza'][0], 34*math.sin(5.2*(t - .8))*q*(1 - u), 0))]

# ------------------------------------------------------------------------------ guion
def _ulti(q, clip, W, g, s, M, n, T, ini=0.10):
    """Seis cámaras: las ocho armas, lo que junta, la salida, el rugido arriba, la caída y lo que queda. s: de qué lado curva el dragón."""
    h, b = M.GOLPES[clip][8:10]
    return E_(q, {'tigre': 'LA ULTI: Dragón de fuego', 'pantera': 'LA ULTI: Dragón de rayo'}[q], clip, ini, 6.75,
        T_(C(ini, 30*s, 3, 5.4, 0, 1.24, .25), C(1.40, 8*s, 0, 4.9, 0, 1.30, .25), C(2.40, -10*s, -2, 4.6, 0, 1.32, .20), solo=True),
        T_(C(2.40, -36*s, -3, 4.5, 0, 1.36, .20), C(h - .13, -31*s, -5, 3.6, 0, 1.36, .28), solo=True),
        T_(C(h - .13, 24*s, 2, 7.0, 0, 1.45, 1.5), C(h + .16, 27*s, 2, 8.4, .1*s, 1.55, 2.2, 'd'), C(h + .92, 40*s, 4, 13.8, .1*s, 2.1, 5.2)),
        T_(C(h + .92, 60*s, -6, 14.0, 0, 3.5, 7.8), C(h + 1.32, 54*s, -9, 13.5, 0, 5.5, 8.6), C(h + 1.75, 48*s, -11, 12.5, 0, 6.3, 8.0)),
        T_(C(h + 1.75, 98*s, -9, 12.4, 0, 4.3, 7.4), C(b - .02, 104*s, -6, 11.6, 0, 3.0, 6.9)),
        T_(C(b - .02, 44*s, 2, 12.6, 0, 2.1, 4.6), C(b + .25, 42*s, 2, 13.4, 0, 2.2, 4.6, 'd'), C(6.75, 34*s, 3, 14.2, 0, 2.2, 4.4)), W=W, gira=g, ataque=n, est=est(T, clip, (0, h + .45, h + .92), (0, b + .08, 9)), ulti=True)
def guion():
    t, p = 'tigre', 'pantera'; N0 = (0, -.4, 0); eT, eP = (lambda c, *q: est(TT, c, *q)), (lambda c, *q: est(TP, c, *q))
    return [
        # ---- 0 a 18: el Tigre
        E_(t, 'Ahora pelea con fuego', 'Te_vio', .62, 2.95, T_(C(.62, 14, -1, 4.2, .05, 1.42, .10), C(1.40, 9, -4, 4.4, .05, 1.55, .10), C(1.74, 6, -8, 6.0, .05, 1.85, .10, 'a'), C(2.30, 3, -6, 5.6, .02, 1.70, .10), C(2.95, 0, -4, 4.4, 0, 1.46, .15)), W=N0, titulo=True),
        E_(t, 'Uno, dos y volado', 'Volado', .30, 2.02, T_(C(.30, 13, 2, 5.4, 0, 1.18, .80), C(1.45, 23, -1, 5.2, 0, 1.30, .90), C(1.62, 26, -1, 5.7, 0, 1.26, 1.05), C(2.02, 30, 2, 5.8, 0, 1.08, 1.30)), W=A9(-1.15), ataque=1),
        E_(t, 'Tres canillas', 'Tres_canillas', .95, 3.22, T_(C(.95, 24, 2, 5.0, 0, 1.12, .65), C(2.45, 18, -1, 5.4, 0, 1.24, .95), C(2.75, 17, -1, 6.0, -.2, 1.30, 1.2, 'd'), C(3.22, 16, 2, 6.5, -.3, 1.10, 1.5)), W=A9(-1.15), ataque=2, est=eT('Tres_canillas', (0, ht('Tres_canillas') + .05, 9), (1, ht('Tres_canillas', 2) + .05, 9))),
        E_(t, 'Paso del tigre', 'Paso_del_tigre', .45, 2.10, T_(C(.45, 27, 2, 6.6, 0, 1.0, 1.6), C(.90, 24, 0, 6.5, 0, 1.12, 1.9), C(1.37, 15, -2, 6.0, 0, 1.38, 3.05), C(2.10, 9, 1, 6.7, 0, 1.12, 3.6)), W=A9(-2.95), vuelta=True, ataque=3, est=eT('Paso_del_tigre', (0, ht('Paso_del_tigre') + .05, 9))),
        E_(t, 'Codo en picada', 'Codo_en_picada', .62, 2.55, T_(C(.62, 26, 1, 5.2, 0, 1.18, .85), C(1.45, 34, -5, 6.4, 0, 1.85, .95, 'd'), C(1.77, 36, -3, 6.0, 0, 1.52, 1.10, 'a'), C(2.55, 30, 2, 5.9, 0, 1.05, 1.30)), W=A9(-1.3), ataque=4, est=eT('Codo_en_picada', (0, ht('Codo_en_picada', 1) + .05, 9))),
        E_(t, 'La novena arma', 'La_novena', .60, 2.52, T_(C(.60, 12, 6, 5.5, 0, 1.12, .6), C(1.15, 14, 6, 5.7, 0, 1.10, .70), C(1.55, 17, 4, 6.4, 0, 1.12, .95, 'd'), C(2.52, 26, 4, 6.5, 0, 1.08, 1.15)), W=A9(-1.0), ataque=5, est=eT('La_novena', (0, ht('La_novena', 1) + .05, 9))),
        E_(t, 'Clinch: su único agarre', 'Clinch', .85, 3.85, T_(C(.85, 22, 1, 5.0, 0, 1.18, .82), C(2.30, 14, 0, 4.7, 0, 1.18, .85), C(2.95, 10, -2, 5.5, 0, 1.30, .85), C(3.33, 8, 1, 5.9, .1, 1.16, .95, 'a'), C(3.85, 2, 4, 6.1, .2, .98, 1.05)), W=A9(-1.0), vuelta=True, ataque=6, est=eT('Clinch', (0, ht('Clinch') + .10, 9))),
        E_(t, 'Codos que suben', 'Codos_que_suben', .55, 2.75, T_(C(.55, 22, 4, 5.2, .1, 1.0, .45), C(1.10, 17, 1, 5.3, 0, 1.12, .50), C(1.58, 14, -4, 7.2, 0, 1.75, .55, 'd'), C(2.10, 12, -2, 7.2, 0, 1.60, .60), C(2.75, 8, 2, 6.2, 0, 1.15, .80)), W=A9(-.6), ataque=7, est=eT('Codos_que_suben', (0, ht('Codos_que_suben', 1) + .10, 9))),
        E_(t, 'Puño meteoro', 'Puno_meteoro', .48, 2.72, T_(C(.48, 25, 4, 6.8, 0, 1.05, 1.1), C(1.08, 20, -8, 9.2, 0, 3.0, 1.6, 'd'), C(1.62, 18, -7, 9.0, 0, 2.9, 1.9), C(1.92, 16, 5, 8.4, 0, 1.35, 2.6, 'a'), C(2.72, 10, 4, 7.8, 0, 1.25, 2.8)), W=A9(-2.2, -.4), vuelta=True, ataque=8, est=eT('Puno_meteoro', (0, ht('Puno_meteoro') + .05, 9))),
        E_(t, 'Dos llamaradas: la segunda se salta', 'Dos_llamaradas', .72, 2.98, T_(C(.72, 27, 3, 6.8, 0, 1.15, 1.80), C(1.60, 21, 3, 6.9, 0, 1.10, 1.95), C(2.33, 18, 5, 6.8, 0, 1.0, 1.95), C(2.98, 13, 5, 6.9, 0, 1.05, 2.4)), W=A9(-2.1), ataque=9, est=eT('Dos_llamaradas', (0, ht('Dos_llamaradas', 1) + .20, 9))),
        E_(t, 'Zarpazo de fuego', 'Zarpazo_de_fuego', .85, 2.75, T_(C(.85, 26, 1, 6.4, 0, 1.40, .8), C(1.55, 25, 1, 7.6, .1, 1.45, 1.3), C(1.90, 31, 6, 7.8, .1, 1.20, 1.6, 'a'), C(2.75, 22, 5, 7.6, -.2, 1.10, 1.9)), W=A9(-1.6, -.6), ataque=10, est=eT('Zarpazo_de_fuego', (0, ht('Zarpazo_de_fuego') + .05, 9))),
        E_(t, 'Siete puños: donde ya cayó, no cae otro', 'Siete_punos', .95, 4.00, T_(C(.95, 22, 4, 6.6, 0, 1.30, 1.1), C(1.60, 20, 7, 8.0, 0, 1.20, 2.0), C(3.10, 13, 9, 8.2, 0, 1.10, 2.3), C(3.47, 10, 8, 8.0, 0, 1.15, 2.4, 'a'), C(4.00, 8, 7, 7.6, 0, 1.15, 2.4)), W=A9(-2.3, -.5), ataque=11, est=eT('Siete_punos', (0, ht('Siete_punos') + .05, 2.6))),
        E_(t, 'Molino de fuego: después queda mareado', 'Molino_de_fuego', .85, 4.35, T_(C(.85, 24, 4, 6.0, 0, 1.12, .8), C(1.60, 20, 4, 6.4, 0, 1.15, 1.3), C(3.10, 10, 5, 6.6, 0, 1.10, 2.4), C(4.35, 2, 1, 5.0, 0, 1.30, 2.2)), W=A9(-1.9, -.5), ataque=12, est=[('Mareado: recibe 30 % más', '#ffd45e', 3.45, 9)]),
        E_(t, 'Juramento: pégale antes de que lo termine', 'Juramento', 2.05, 4.12, T_(C(2.05, 26, 1, 4.6, 0, 1.36, .55), C(3.42, 18, 0, 4.6, 0, 1.36, .50), C(3.62, 18, 0, 6.4, 0, 1.40, .75, 'a'), C(4.12, 14, 2, 6.8, 0, 1.30, 1.05)), W=A9(-.95), vuelta=True, ataque=13, est=[('Si termina: 25 % más rápido, 8 s', '#ffd45e', ht('Juramento', 2) + .05, 9)]),
        E_(t, 'Cola que corta', 'Cola_que_corta', .45, 2.95, T_(C(.45, 24, 2, 6.6, 0, 1.15, 1.2), C(.98, 20, -1, 7.0, 0, 1.55, 1.4), C(1.24, 18, 3, 7.0, 0, 1.15, 1.9, 'a'), C(2.18, 16, 3, 7.4, 0, 1.15, 2.3), C(2.45, 14, -1, 8.0, 0, 1.55, 2.5, 'd'), C(2.95, 10, 0, 7.8, 0, 1.45, 2.5)), W=A9(-2.3), ataque=14, est=eT('Cola_que_corta', (0, ht('Cola_que_corta', 1) + .05, 9))),
        E_(t, 'Dos palmas: por el medio no pasan', 'Dos_palmas', .55, 3.10, T_(C(.55, 27, 3, 5.6, 0, 1.15, .80), C(1.12, 24, 5, 6.6, 0, 1.05, 1.35), C(1.75, 18, 9, 8.2, 0, .95, 2.35), C(2.28, 14, 7, 8.4, 0, 1.15, 2.9), C(2.55, 13, 3, 8.6, 0, 1.45, 3.1, 'd'), C(3.10, 9, 5, 8.2, 0, 1.25, 3.1)), W=A9(-2.6, -.4), vuelta=True, ataque=15, est=eT('Dos_palmas', (0, ht('Dos_palmas', 1) + .05, 9))),
        E_(t, 'La octava: la rabieta', 'La_octava', 1.55, 8.75, T_(C(1.55, 12, 5, 5.2, 0, .95, .75), C(2.36, 10, 5, 5.0, 0, .95, .75), W=A9(-1.2, -.3)), T_(C(2.36, -30, 0, 7.4, 0, 1.45, .6), C(3.42, -24, -2, 7.2, 0, 1.45, .8), W=(0, -1.6, 0)), T_(C(3.42, 22, 8, 7.6, 0, 1.0, 1.9), C(3.80, 18, 9, 7.2, 0, 1.0, 2.4), C(6.02, -8, 11, 6.9, 0, 1.0, 2.45), W=(-2.4, -.3, 90)), T_(C(6.02, -28, -1, 7.6, 0, 1.7, .9), C(7.30, -25, -2, 7.4, 0, 1.75, 1.2), C(7.74, -24, 1, 9.4, 0, 1.85, 1.8, 'a'), C(8.75, -18, 2, 9.6, 0, 1.75, 1.8), W=(0, -2.3, 0)), W=A9(-1.2, -.3), ataque=17, est=eT('La_octava', (0, ht('La_octava') + .05, 6.0))),
        _ulti(t, 'Dragon_de_fuego', (0, -3.0, 0), 0, -1, AT, 16, TT),
        E_(t, 'Tigre Muay Thai: fuego', 'Victoria', 2.30, 4.55, T_(C(2.30, 12, -4, 6.0, .05, 1.85, .05), C(2.85, 9, -6, 6.4, .05, 1.95, .05), C(3.40, 8, -4, 5.6, .10, 1.75, .10), C(4.55, 2, -3, 4.4, .10, 1.62, .10)), W=N0, rival=r_perdio),
        # ---- 19 a 37: la Pantera
        E_(p, 'Ahora pelea con electricidad', 'Prueba_la_chispa', .40, 3.05, T_(C(.40, -20, 1, 4.6, 0, 1.36, .15), C(1.0, -14, 0, 3.9, 0, 1.34, .25), C(2.6, -6, 0, 3.3, 0, 1.36, .30), C(3.05, -4, 0, 3.8, 0, 1.40, .20)), W=N0, titulo=True),
        E_(p, 'Uno, dos... codo', 'Uno_dos', .15, 1.85, T_(C(.15, 14, 1, 5.0, 0, 1.12, .72), C(1.20, 19, 0, 4.6, 0, 1.18, .85), C(1.85, 24, 2, 5.0, 0, 1.08, 1.0)), W=A9(-.95), ataque=1),
        E_(p, 'Canillazo', 'Canillazo', .25, 1.95, T_(C(.25, 30, 0, 5.0, 0, 1.08, .70), C(.93, 23, -1, 4.7, 0, 1.18, .82), C(1.95, 14, 1, 5.3, 0, 1.05, 1.0)), W=A9(-.95), ataque=2, est=eP('Canillazo', (0, hp('Canillazo') + .05, 9))),
        E_(p, 'Patada de freno', 'Teep', .20, 1.80, T_(C(.20, 7, 1, 5.0, 0, 1.12, .75), C(.80, 9, 0, 5.0, 0, 1.12, 1.1), C(1.30, 14, 2, 6.2, 0, .98, 1.85, 'd'), C(1.80, 16, 3, 6.4, 0, .92, 1.95)), W=A9(-1.5), ataque=3, est=eP('Teep', (0, hp('Teep') + .05, 9))),
        E_(p, 'Rodillazo volador', 'Rodillazo_volador', .40, 2.15, T_(C(.40, 28, -1, 6.4, 0, 1.2, 1.8), C(.72, 26, -3, 6.0, 0, 1.32, 2.0), C(1.17, 14, -2, 5.4, 0, 1.38, 3.15), C(2.15, 9, 1, 6.2, 0, 1.10, 3.5)), W=A9(-2.95), vuelta=True, ataque=4, est=eP('Rodillazo_volador', (0, hp('Rodillazo_volador') + .05, 9))),
        E_(p, 'Codo giratorio', 'Codo_giratorio', .35, 1.85, T_(C(.35, 8, 3, 5.0, 0, 1.12, .70), C(.97, 16, 2, 4.6, 0, 1.22, .85), C(1.85, 25, 2, 5.0, 0, 1.10, 1.1)), W=A9(-.95), ataque=5, est=eP('Codo_giratorio', (0, hp('Codo_giratorio') + .05, 9))),
        E_(p, 'Clinch: su único agarre', 'Clinch', .55, 2.95, T_(C(.55, 13, 1, 4.7, 0, 1.12, .70), C(1.97, 28, 0, 4.1, 0, 1.12, .70), C(2.37, 22, 2, 4.8, .15, 1.10, .85), C(2.95, 14, 4, 5.8, .55, .95, 1.25)), W=A9(-.85), vuelta=True, ataque=6, est=eP('Clinch', (0, hp('Clinch') + .10, 9))),
        E_(p, 'Barrida', 'Barrida', .55, 2.05, T_(C(.55, 10, 7, 5.3, 0, .98, .60), C(1.13, 14, 5, 5.0, 0, .90, .80), C(2.05, 23, 5, 5.6, 0, .85, 1.2)), W=A9(-.85), ataque=7, est=eP('Barrida', (0, hp('Barrida') + .05, 9))),
        E_(p, 'Contragolpe: no le pegues ahora', 'Contragolpe', .55, 2.35, T_(C(.55, 19, 5, 4.8, 0, 1.12, .70), C(1.05, 15, 5, 4.5, 0, 1.14, .66), C(1.40, 18, 2, 4.6, 0, 1.22, .74, 'a'), C(2.35, 24, 3, 5.1, 0, 1.10, 1.0)), W=A9(-.85), vuelta=True, ataque=8, est=eP('Contragolpe', (0, hp('Contragolpe') + .05, 9))),
        E_(p, 'Rayo alto', 'Rayo_alto', .30, 2.12, T_(C(.30, 34, 0, 4.8, 0, 1.25, .60), C(.90, 31, 0, 5.2, 0, 1.25, .95), C(1.28, 18, 3, 7.2, 0, 1.15, 2.65, 'd'), C(2.12, 11, 4, 8.2, 0, 1.0, 3.0)), W=A9(-2.95), ataque=9, est=eP('Rayo_alto', (0, hp('Rayo_alto', 1) + .05, 9))),
        E_(p, 'Rayo bajo: ¡salta!', 'Rayo_bajo', .40, 2.60, T_(C(.40, 27, 5, 6.8, 0, 1.05, 2.0), C(1.0, 24, 5, 6.6, 0, 1.0, 2.0), C(1.45, 15, 6, 7.0, 0, 1.25, 2.8), C(2.60, 8, 8, 6.4, 0, .9, 3.0)), W=A9(-2.45), vuelta=True, ataque=10, est=eP('Rayo_bajo', (0, hp('Rayo_bajo') + .80, 9))),
        E_(p, 'Gancho de trueno', 'Gancho_de_trueno', .20, 2.25, T_(C(.20, 21, 0, 5.2, 0, 1.12, .70), C(.86, 16, -2, 5.0, 0, 1.15, .78), C(1.16, 14, -4, 7.2, 0, 1.85, 1.0, 'd'), C(1.62, 12, -2, 7.2, 0, 1.70, 1.35), C(2.25, 10, 1, 6.6, 0, 1.20, 1.6)), W=A9(-1.05), ataque=11, est=eP('Gancho_de_trueno', (0, hp('Gancho_de_trueno') + .05, 9))),
        E_(p, 'El sello de las ocho armas', 'Ocho_armas', .25, 2.55, T_(C(.25, 13, 11, 6.6, 0, .95, .60), C(.80, 16, 15, 7.0, 0, .75, .60), C(1.67, 23, 17, 7.4, 0, .75, .75), C(2.55, 30, 14, 7.6, 0, .90, 1.2)), W=(0, 0, 90), vuelta=True, ataque=12, est=eP('Ocho_armas', (0, hp('Ocho_armas', 1) + .05, 9))),
        E_(p, 'Cien patadas', 'Cien_patadas', .62, 4.00, T_(C(.62, 24, 1, 5.0, 0, 1.15, .75), C(1.40, 18, 0, 4.6, 0, 1.16, .85), C(2.55, 10, 0, 4.4, 0, 1.16, .85), C(3.10, 14, 0, 4.9, 0, 1.18, .90), C(3.35, 16, 0, 5.6, 0, 1.22, 1.2, 'd'), C(4.00, 19, 2, 6.4, -.2, 1.05, 1.8)), W=A9(-1.0), ataque=13, est=eP('Cien_patadas', (0, hp('Cien_patadas', 8) + .05, 9))),
        E_(p, 'Paso del rayo', 'Paso_del_rayo', .50, 3.60, T_(C(.50, 32, 3, 5.8, 0, 1.12, 1.3), C(1.10, 29, 7, 7.2, 0, 1.25, 2.0), C(2.40, 19, 8, 7.0, 0, 1.25, 2.4), C(2.72, 17, 4, 7.6, 0, 1.55, 2.4, 'a'), C(3.60, 13, 7, 7.2, 0, 1.10, 2.2)), W=(-1.9, -.3, 90), vuelta=True, ataque=14, est=eP('Paso_del_rayo', (0, hp('Paso_del_rayo') + .08, 9))),
        E_(p, 'Wai khru: pégale tres veces y lo cortas', 'Wai_khru', 1.05, 3.45, T_(C(1.05, 22, 3, 4.8, 0, 1.0, .45), C(2.45, 14, 3, 4.6, 0, 1.0, .62), C(2.75, 12, 0, 6.2, 0, 1.40, .62, 'd'), C(3.45, 9, 2, 6.8, 0, 1.20, 1.5)), W=A9(-.85), ataque=15, est=eP('Wai_khru', (0, hp('Wai_khru', 1) + .05, 9))),
        E_(p, '¡Por fin!: la rabieta', 'Por_fin', .58, 5.70, T_(C(.58, -32, -1, 3.4, 0, 1.46, .12), C(1.05, -24, -2, 3.2, 0, 1.56, .12), C(1.50, -16, -4, 2.9, 0, 1.66, .12), W=(0, -.5, 0), solo=True), T_(C(1.50, 16, 1, 5.2, 0, 1.18, 1.0), C(3.55, 23, 0, 5.0, 0, 1.20, 2.0), C(4.14, 18, -3, 5.0, 0, 1.18, 2.15), C(4.48, 13, -4, 7.4, 0, 1.90, 2.4, 'd'), C(5.70, 9, 0, 7.4, 0, 1.40, 2.6)), W=A9(-1.6), ataque=17),
        _ulti(p, 'Dragon_de_rayo', (-2.15, -2.45, 45), 45, 1, AP, 16, TP),
        E_(p, 'Pantera Muay Thai: electricidad', 'Victoria', 1.45, 3.75, T_(C(1.45, -20, -1, 5.4, .02, 1.45, .10), C(1.98, -16, -3, 5.8, .02, 1.70, .10), C(2.20, -14, -5, 7.0, .02, 2.05, .10, 'd'), C(3.75, -8, -4, 6.2, .02, 1.95, .05)), W=N0, rival=r_perdio),
        # ---- 38 a 40: los dos
        E_('duo', 'Cuando el Tigre y la Pantera se ven, se desafían', 'Desafio', .55, 7.75, T_(C(.55, 0, -2, 6.0, 0, 1.45, 0), C(1.05, 0, -3, 5.6, 0, 1.52, 0), C(1.46, 0, -3, 5.0, 0, 1.44, 0, 'a'), C(3.25, 5, -4, 4.1, 0, 1.40, 0)), T_(C(3.25, 3, -1, 5.4, 0, 1.42, 0), C(4.20, 1, -2, 4.8, 0, 1.46, 0), C(5.30, -3, -2, 4.4, 0, 1.48, 0)), T_(C(5.30, 0, 0, 6.0, 0, 1.30, 0), C(6.45, 0, -1, 6.3, 0, 1.35, 0), C(6.70, 0, -4, 8.2, 0, 1.95, 0, 'd'), C(7.75, 0, 0, 7.8, 0, 1.50, 0)), W=(0, 0, 0)),
        E_('duo', 'Fuego contra rayo: ninguno gana', 'Duelo_loop', .05, 5.75, T_(C(.05, 14, 2, 5.6, 0, 1.24, 0), C(2.60, -4, 0, 5.4, 0, 1.28, 0), C(3.15, -8, -1, 5.9, 0, 1.32, 0, 'a'), C(4.60, -14, 0, 5.5, 0, 1.32, 0), C(5.15, -12, 0, 6.2, 0, 1.36, 0, 'a'), C(5.75, -10, 2, 6.4, 0, 1.28, 0)), W=(0, 0, 0)),
        E_('duo', 'Si te metes, te atacan los dos', 'Los_dos', .02, 2.60, T_(C(.02, 2, 6, 7.0, 0, 1.15, .6), C(.52, 1, 5, 6.6, 0, 1.18, .5)), T_(C(.52, 6, -3, 5.2, 0, 1.48, 0), C(1.60, 2, -5, 4.8, 0, 1.46, 0), C(1.72, 2, -5, 5.6, 0, 1.45, 0, 'a'), C(2.60, 0, -5, 5.2, 0, 1.46, 0), solo=True), W=(0, 0, 0), frente=True, rival=r_metido)]
VIDEOS = dict(tigre=list(range(0, 19)), pantera=list(range(19, 38)), desafio=[38, 39, 40], ultis=[17, 36])
NIVEL_, TITULO_ = dict(tigre='Nv 46', pantera='Nv 34'), dict(tigre='Tigre Muay Thai', pantera='Pantera Muay Thai')

# ------------------------------------------------------------------------------ el cielo del patio, que se mueve
class FilmaT(L.Filma):
    """Las nubes giran despacio alrededor de la luna; el horizonte queda quieto."""
    def __init__(s, w, h_, TM, oj, mira, tenue=.60, **k):
        c = _una(('cielo', oj), lambda: TM.cielo(oj, sem=5, rayo=0.0, lejos=0.0)); super().__init__(w, h_, cielo=c.tenue(tenue), mira=mira, **k); q = {n: _una((n, oj), lambda n=n: TM.cielo(oj, sem=5, solo=n)) for n in ('nubes', 'montes')}; s.eje = np.asarray(TM._dir(oj[0], oj[1]), float); s.eje /= np.linalg.norm(s.eje); s.gi, s.fl = 0.0, 0.0; s.nu, s.mo = (s._pan(q[n], q[n].E*tenue) for n in ('nubes', 'montes')); s.am = s._pan(q['montes'], np.ones_like(q['montes'].E))[..., :1]
    def _pan(s, c, E):
        Q_ = L._lib(); T, E = L.f32(c.T), L.f32(E); a = Q_.arbol(len(T), L.ptr(T)); H_, W_ = s.pa.shape[:2]; F_ = np.zeros((H_, W_, 3), np.float32); Q_.panorama(W_, H_, *s.a, *s.e, a, L.ptr(E), L.ptr(F_)); Q_.suelta(a); return L._disco(F_, 1.4*s.h/1000)
    def fondo(s, CA):
        w, h_ = s.w//8 + 1, s.h//8 + 1; x, y = np.meshgrid((np.arange(w)*8 + .5 - s.w/2)/CA[12], -(np.arange(h_)*8 + .5 - s.h/2)/CA[12]); d = CA[9:12] + x[..., None]*CA[3:6] + y[..., None]*CA[6:9]; me = (s.a[0] + s.a[1])/2; H_, W_ = s.pa.shape[:2]; M = np.float32([[8, 0, 0], [0, 8, 0]]); g = lambda q: cv2.warpAffine(q.astype(np.float32), M, (s.w, s.h), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        def mapa(d): az = np.arctan2(d[..., 0], d[..., 2]); el = np.arctan2(d[..., 1], np.hypot(d[..., 0], d[..., 2])); az = (az - me + math.pi) % (2*math.pi) - math.pi + me; return g((az - s.a[0])/(s.a[1] - s.a[0])*W_ - .5), g((s.e[1] - el)/(s.e[1] - s.e[0])*H_ - .5)
        c, sn = math.cos(-s.gi), math.sin(-s.gi); k = s.eje; dr = d*c + np.cross(np.broadcast_to(k, d.shape), d)*sn + k*(d @ k)[..., None]*(1 - c); mp = lambda P, uv: cv2.remap(P, uv[0], uv[1], cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE); q0, q1 = mapa(d), mapa(dr); al = mp(s.am, q0); al = al[..., None] if al.ndim == 2 else al; return mp(s.nu, q1)*(1 + s.fl)*(1 - al) + mp(s.mo, q0)*(1 + s.fl*.5)

# ------------------------------------------------------------------------------ rodaje
PARA = dict(golpe=(.80, .09), piso=(1.0, .05), choca=(1.0, .11), cae_dragon=(1.0, .10), dragon=(1.0, .06), estalla=(1.2, .05))          # desde qué fuerza se congela un instante, y cuánto
TIEMBLA = dict(golpe=.015, piso=.030, cae=.012, ruge=.022, toc=.005, nota=.004, trueno=.024, estalla=.022, choca=.020, lanza=.008, dragon=.050, rugido=.030, cae_dragon=.075, junta=.0)
LENTO = ('Siete_punos', 'Molino_de_fuego', 'Paso_del_rayo', 'Cien_patadas')          # muchos golpes seguidos: ahí el tiempo no se detiene
_P = {}
def pelea(q):
    if q not in _P: _P[q] = MP.Pelea(q)
    return _P[q]
class Rodaje:
    def __init__(s, i, e=None):
        os.makedirs(OUT, exist_ok=True); s.i, s.e = i, e or guion()[i]; s.duo = s.e['q'] == 'duo'; s.p = pelea('tigre' if s.duo else s.e['q']); s.b = pelea('pantera') if s.duo else None; s.clip = s.e['clip']; s.dc = s.p.dur[s.clip]; s.ini = [q['q'][0][0] for q in s.e['tomas']]; s.k = -1; s.F = None
        s.ev = DC.EVENTOS.get(s.clip, ()) if s.duo else s.p.EV.get(s.clip, ()); s.riv = s.e.get('rival', s.p.A.RIVAL.get(s.clip) if s.e.get('ataque') else None)
        if s.clip == 'Te_vio' and not s.duo: s.ev = [(52/30, 'estalla', (.3, 2.4, .1), (0, 1, 0), 1.6)]
        if s.clip == 'Victoria': s.ev = [((86/30 if s.p.tig else 2.02), 'estalla' if s.p.tig else 'trueno', (.3, 2.4, .1), (0, 1, 0), 1.5)]
        if s.clip == 'Prueba_la_chispa': s.ev = [(.75, 'golpe', (0, 1.18, .78), (0, 0, 1), .7), (2.84, 'golpe', (0, 1.18, .78), (0, 0, 1), .6)]
        fr = {}
        for t, q, _, _, k in s.ev:
            if q in PARA and k >= PARA[q][0] and t >= s.e['t0'] and s.clip not in LENTO: fr[round(t, 3)] = max(fr.get(round(t, 3), 0), PARA[q][1]*min(1.7, k))
        s.fre = sorted(fr.items()); s._letras()
    def reloj(s, tv):
        """Segundo del clip para el segundo tv de la escena: en los golpes fuertes el tiempo se detiene casi del todo un instante."""
        x = tv + s.e['t0']
        for a, d in s.fre: a = a + .02; x = a + max(.10*min(x - a, d), x - a - d*.90) if x > a else x
        return x
    def largo(s): return s.e['t1'] - s.e['t0'] + sum(.90*d for a, d in s.fre if a < s.e['t1'] - .05)
    def cuadros(s): return int(round(s.largo()*FPS))
    def toma(s, t): return max(0, int(np.searchsorted(s.ini, t + 1e-6, side='right')) - 1)
    def pone(s, k):
        """Al cambiar de toma: el lugar, el cielo y las luces."""
        T = s.e['tomas'][k]; s.W0 = donde(*(T['W'] or s.e['W'])); gs = [q[1][0] for q in T['q']]; me = (min(gs) + max(gs))/2; s.me = me; s.k = k; s.ant = None; ms = int(os.environ.get('MUESTRAS', 4)); z = {**T['luz'], **s.e.get('luz', {})}
        if s.F is not None: s.F.suelta()
        if s.p.tig: oj = (180 + me + 1.0, 17.5, 12.5); s.F = FilmaT(W, H, s.p.TM, oj, 180 + me, muestras=ms, caminos=2, vueltas=3); s.lz = lambda LU: s.p.TM.tormenta(me, oj, extra=LU, **{**dict(clave=.78, contra=.92, relleno=.78), **z}); s.lug = s.p.LA.lugar(); s.nie = L.nubes(s.p.LA.NIEBLA)
        else: lu = (180 + me + (T['luna'] or ((5 if s.i % 2 else -5), 11.5))[0], (T['luna'] or (0, 11.5))[1], 10.5); s.F = L.Filma(W, H, _una(('cp', lu), lambda: s.p.S.cielo(luna=lu, faroles=0.0, sem=5)).tenue(.60), mira=180 + me, muestras=ms, caminos=2, vueltas=3); s.lz = lambda LU: s.p.S.noche(me, lu, extra=LU, **{**dict(clave=.95, contra=1.4, relleno=1.10, faroles=.5), **z}); la = tuple(MP._lados(me)); s.lug = [_una(('ring', la), lambda: MP.abre_ring(s.p.LA.ring(), la, s.p.S))]; s.nie = None
    def cam(s, t):
        v = claves(t, *s.e['tomas'][s.k]['q']); dx = dy = 0.0
        for a, q, p, d, k in s.ev:
            if t >= a and q in TIEMBLA: u = t - a; am = TIEMBLA[q]*k; f = math.exp(-(3.2 if q in ('ruge', 'dragon', 'rugido', 'cae_dragon') else 8.5)*u); dy += am*f*math.sin(u*68 + 1.3); dx += am*.7*f*math.sin(u*55)
        return v[0], v[1], v[2]*(1 + .10*dx), np.asarray(lleva(s.W0, v[3:6])) + np.array([dx, dy, 0])
    def cuadro(s, tv, letrero=True, solo=False):
        t = s.reloj(tv); k = s.toma(t)
        if k != s.k or solo: s.pone(k)
        an = s.ant if s.ant is not None else max(s.ini[k], t - 1/FPS); lp = s.clip.endswith('_loop'); tc = (lambda x: x % s.dc) if lp else (lambda x: min(s.dc, x)); g, a, d, fo = s.cam(t); cm = camara(giro=math.radians(g), altura=math.radians(a), distancia=d, foco=tuple(fo)); ojo = np.asarray(cm[0], float); tn = s.e['tomas'][k].get('solo'); riv = None if tn else s.riv
        if s.duo:
            fr_ = s.e.get('frente'); WA, WB = (donde(.98, 0, 0), donde(-.98, 0, 0)) if fr_ else (donde(*WO), donde(*WN)); K, _, LU, ex, _, _ = s.p.arma(s.clip, tc(t), WA, antes=tc(an), rival=False, ojo=ojo, eventos=s.ev); K2, _, LU2, ex2, _, _ = s.b.arma(s.clip, tc(t), WB, antes=tc(an), rival=False, ojo=ojo, eventos=()); K, LU, MA = K + K2, LU + LU2, (); R = F.Rayos().suma(ex[2]).suma(ex2[2]); ex = (F.junta(ex[0], ex2[0]), [*ex[1], *ex2[1]], R); jn = dict(techo=2.0, tapa=.82, llama=.75)
            if riv: K += [s.p.reta().cosas(p, q) for p, q in zip(riv(t), riv(an))]
        else: K, MA, LU, ex, _, _ = s.p.arma(s.clip, tc(t), s.W0, antes=tc(an), rival=riv or False, ojo=ojo); jn = MP.JUNTA[s.p.cual]
        lz, am = s.lz(LU)
        if s.p.tig: s.F.gi = .030*(tv + 5*s.i)
        fr = max([0.0] + [(.95 if q not in ('pie', 'cae', 'nota') else .5)*math.exp(-9*(t - a_)) for a_, q, _, _, _ in s.ev if t >= a_ - .001] + ([.42] if ex[2] is not None and len(ex[2].P) else [.22]) + ([.60] if s.e.get('ulti') and t > s.ev[8][0] - .7 else []))
        U = s.F.cuadro(K + s.lug, cm, s.e.get('fov', 30 if not s.e.get('ulti') else 38), lz, am, marcas=MA if s.e.get('ataque') else (), extra=F.pintor(ex[0], ex[1], ex[2], antes=s.nie, **jn), fresco=min(1.0, fr), vineta=.28, espejo_cielo=MP.ESPEJO['fuego' if s.p.tig else 'rayo'], mezcla=.22, saturacion=1.10); s.ant = t; return s.letras(U, tv, t) if letrero else U
    # ---- letreros, como los demás videos
    def _letras(s):
        e = s.e; num = f"{e['ataque']}" if e.get('ataque') else ''; p = letra(27, 600); fn = letra(25, 850); d = ImageDraw.Draw(Image.new('L', (4, 4))); w1 = d.textlength(num, font=fn) + 16 if num else 0; w, hh = int(w1 + d.textlength(e['texto'], font=p) + 46), 48; k = 4; s.R = Image.new('RGBA', (w, hh), (24, 27, 40, 0)); ma = Image.new('L', (w*k, hh*k), 0); ImageDraw.Draw(ma).rounded_rectangle((0, 0, w*k - 1, hh*k - 1), hh*k//2, fill=226); s.R.putalpha(ma.resize((w, hh), Image.LANCZOS)); d = ImageDraw.Draw(s.R)
        if num: d.text((22, hh/2), num, font=fn, fill=(*ORO, 255), anchor='lm')
        d.text((22 + w1, hh/2), e['texto'], font=p, fill=(*CLARO, 255), anchor='lm'); s.R = np.array(s.R); s.Fi = [(s._ficha(tx, c), a, b) for tx, c, a, b in e.get('est', [])]
        if e.get('titulo'):
            T = Image.new('RGBA', (1100, 82), (0, 0, 0, 0)); f = letra(52, 900); d = ImageDraw.Draw(T); w1 = d.textlength(NIVEL_[e['q']], font=f)
            for dx, dy, c1, c2 in ((2, 3, (16, 18, 28, 210), (16, 18, 28, 210)), (0, 0, (*ORO, 255), (*CLARO, 255))): d.text((2 + dx, 4 + dy), NIVEL_[e['q']], font=f, fill=c1); d.text((2 + w1 + 24 + dx, 4 + dy), TITULO_[e['q']], font=f, fill=c2)
            s.Tt = np.array(T)
    @staticmethod
    def _ficha(tx, col):
        f = letra(27, 800); w, h_, k = int(ImageDraw.Draw(Image.new('L', (4, 4))).textlength(tx, font=f)) + 66, 48, 4; R = Image.new('RGBA', (w, h_), (*rgb_(col), 0)); ma = Image.new('L', (w*k, h_*k), 0); ImageDraw.Draw(ma).rounded_rectangle((0, 0, w*k - 1, h_*k - 1), h_*k//2, fill=248); R.putalpha(ma.resize((w, h_), Image.LANCZOS)); d = ImageDraw.Draw(R); d.ellipse((20, h_/2 - 6, 32, h_/2 + 6), fill=(30, 22, 46, 255)); d.text((44, h_/2), tx, font=f, fill=(30, 22, 46, 255), anchor='lm'); return np.array(R)
    def letras(s, U, tv, t):
        U = U.copy(); D_ = s.largo(); e = s.e
        if e.get('titulo'): pega(U, s.Tt, 32, 24, 1 - sube(tv, D_ - .45, D_ - .05))
        pega(U, s.R, 30, H - 30 - s.R.shape[0], (1.0 if e.get('titulo') else sube(tv, -.05, .11))*(1 - sube(tv, D_ - .12, D_))); y = H - 30 - 48
        for R_, a, b in s.Fi:
            al = sube(t, a, a + .10)*(1 - sube(t, min(b, e['t1'] - .12), min(b, e['t1'] - .12) + .12))
            if al > 0: k = 1 + .22*campana(t, a + .07, .07); im = R_ if k < 1.01 else cv2.resize(R_, None, fx=k, fy=k, interpolation=cv2.INTER_AREA); pega(U, im, max(0, min(W - 30 - (R_.shape[1] + im.shape[1])//2, W - im.shape[1])), y - (im.shape[0] - R_.shape[0])//2, al); y -= 58
        return U
def pega(U, q, x, y, al):
    """Pone un letrero con transparencia."""
    if al <= .004: return
    x, y = int(x), int(y); h_, w = q.shape[:2]; x0, y0 = max(0, x), max(0, y); x1, y1 = min(U.shape[1], x + w), min(U.shape[0], y + h_)
    if x1 <= x0 or y1 <= y0: return
    q = q[y0 - y:y1 - y, x0 - x:x1 - x]; a = q[..., 3:4].astype(np.float32)/255*al; v = U[y0:y1, x0:x1]; v[:] = (v*(1 - a) + q[..., :3]*a + .5).astype(np.uint8)
def _grabador(f, crf=15): return subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'medium', '-crf', str(crf), '-pix_fmt', 'yuv420p', f], stdin=subprocess.PIPE)
def rodar(cuales=None):
    os.makedirs(OUT, exist_ok=True); G_ = guion(); orden = cuales if cuales is not None else [*VIDEOS['ultis'], *[i for i in range(len(G_)) if i not in VIDEOS['ultis']]]
    for i in orden:
        f = f'{OUT}/e_{i:02d}.mp4'; c = f'{OUT}/e_{i:02d}.rodando'
        if os.path.exists(f): continue
        try: os.close(os.open(c, os.O_CREAT | os.O_EXCL))
        except FileExistsError: continue
        r = Rodaje(i); t0 = time.time(); t = f'{f}.{os.getpid()}.mp4'; p = _grabador(t); N = r.cuadros()
        for k in range(N): p.stdin.write(r.cuadro(k/FPS).tobytes())
        p.stdin.close(); p.wait(); os.replace(t, f); os.remove(c); print('lista', i, r.clip, N, 'cuadros', round(time.time() - t0), 's', round((time.time() - t0)/N, 2), 's por cuadro', flush=True)
def _chico(r, tv, w, h_, ms):
    global W, H
    a, b = W, H; W, H = w, h_; os.environ['MUESTRAS'] = str(ms); r.k = -1; r.ant = None
    try: im = r.cuadro(tv, letrero=False, solo=True)
    finally: W, H = a, b; os.environ.pop('MUESTRAS')
    return im
def mirar(n, salida, cuales=None, w=int(os.environ.get('ANCHO', 384)), tramo=None, ms=4):
    I = []; h_ = w*9//16
    for i in (cuales if cuales is not None else range(len(guion()))):
        r = Rodaje(i); D_ = r.largo(); a, b = tramo or (0, D_)
        for k in range(n): tv = a + (b - a)*(k + .5)/n; im = _chico(r, tv, w, h_, ms); cv2.putText(im, f'{i} {r.clip} {r.reloj(tv):.2f}', (6, h_ - 8), 0, .42, (255, 255, 255), 1, cv2.LINE_AA); I.append(im)
        print(i, r.clip, round(D_, 2), flush=True)
    c = n if (cuales is None or len(cuales) > 1) and n <= 6 else min(4, n); I += [np.zeros_like(I[0])]*((-len(I)) % c); Image.fromarray(np.concatenate([np.concatenate(I[k:k + c], 1) for k in range(0, len(I), c)])).save(salida, quality=88)
if __name__ == '__main__':
    a = sys.argv[1:]
    if a[0] == 'mirar': mirar(int(a[1]), a[2], [int(x) for x in a[3].split(',')] if len(a) > 3 and a[3] != '-' else None, tramo=tuple(float(x) for x in a[4].split(',')) if len(a) > 4 else None)
    elif a[0] == 'prueba': r = Rodaje(int(a[1])); ims = [Image.fromarray(r.cuadro(float(t), solo=True)) for t in a[2].split(',')]; o = Image.new('RGB', (W, H*len(ims))); [o.paste(q, (0, k*H)) for k, q in enumerate(ims)]; o.save(a[3], quality=92)
    elif a[0] == 'rodar': rodar([int(x) for x in a[1:]] or None)
    elif a[0] == 'lista': L_ = [(i, e['clip'], round(Rodaje(i).largo(), 2)) for i, e in enumerate(guion())]; print(L_); print({k: round(sum(L_[i][2] for i in v), 1) for k, v in VIDEOS.items()}, 's')
    elif a[0] == 'junta': import muay_thai_sonido; muay_thai_sonido.junta(a[1], a[2])
