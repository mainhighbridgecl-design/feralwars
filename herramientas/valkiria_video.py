"""Video del Águila valkiria: sus gracias, sus marchas, los 16 ataques (8 físicos y 8 mágicos), la rabieta por la palabra prohibida y el puente de la muerte.
Los muñecos de práctica actúan: reciben cada golpe, y en cuatro ataques uno de ellos muestra cómo se esquiva. Lo que dicen ella y Chisme sale en globos, como en
el juego. El escenario es la cumbre de los Picos del Aullido, donde tiene su nido (valkiria_cumbre.py).

Uso: prueba <escena> <t,t,..> [salida.jpg] | mirar <salida.jpg> [escenas] | tira <escena> <por segundo> <salida.jpg> | rodar [escenas] | junta <salida.mp4>
     VALKIRIA=<modelo.glb>  SALIDA=<carpeta>
"""
import math, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault('ARDILLA', os.environ.get('VALKIRIA', os.path.join(RAIZ, 'arte3d/pruebas/aguila/Aguila_valkiria.glb'))); os.environ.setdefault('SALIDA', '/tmp/valkiria_video')
import estudio_piel
import ardilla_video as AV
from ardilla_video import C, E, ks, bamboleo
from lamina_personaje import *
from estudio import hx, dire
from actor import suave, campana
from prismas import *
import valkiria_cumbre as MT
from valkiria_ataques import GOLPES, K, D as ZD, digno_rival, ojo_sigue, AVANCE, RU, LL
from valkiria_efectos import VELOS
for n_ in ('cumbre', 'cosas', 'camino'):          # el escenario se arma solo la primera vez
    if not os.path.exists(os.path.join(os.environ['SALIDA'], n_ + '.glb')): os.makedirs(os.environ['SALIDA'], exist_ok=True); getattr(MT, n_)(os.path.join(os.environ['SALIDA'], n_ + '.glb'))
NIVEL, TITULO = 'Nv 20', 'ÁGUILA VALKIRIA'; TAU = 2*math.pi; ES = 1.25; CEN = V(0, .42*ES, 0); Y_ = V(0, 1, 0); TI = .165*ES          # ES: tamaño del muñeco (1,25 = lo que mide un gato del juego al lado de ella); TI: a qué altura queda tirado


# ------------------------------------------------------------------------------ cómo actúan los muñecos
def lim_(t, a=0.0, b=1.0): return min(1.0, max(0.0, (t - a)/(b - a)))
def arco(a, b, u, alto): a, b = np.asarray(a, float), np.asarray(b, float); return a*(1 - u) + b*u + V(0, 4*alto*u*(1 - u), 0)
def rota(eje, g): return eje_giro(uni(np.asarray(eje, float)), math.radians(g))
def M4(R, p): M = np.eye(4); M[:3, :3] = R; M[:3, 3] = p; return M
def lugar_m(c, R=np.eye(3), s=(1, 1, 1)):
    M = np.eye(4); M[:3, :3] = R @ np.diag(np.asarray(s, float)); M[:3, 3] = np.asarray(c, float) - M[:3, :3] @ CEN; return M
def cara_a(x, z): return ry(math.atan2(-x, -z))          # mirándola a ella
R0 = ry(math.radians(68)) @ cara_a(0, 1)          # de medio lado, para que se le vea la cara
def vuela(t, t0, T, a, b, alto, eje, g, R0=R0, rebote=.22):
    """Sale volando de a, da vueltas y queda tirado en b (g termina acostado: 80 de más), con dos rebotes."""
    u = min(1, max(0, (t - t0)/T)); c = arco(a, b, u, alto); q = g*u; w = t - t0 - T
    if w > 0: c = c + V(0, rebote*abs(math.sin(math.pi*w/.26))*math.exp(-6*w), 0); q = g + 7*math.exp(-6*w)*math.sin(TAU*3*w)
    return lugar_m(c, rota(eje, q) @ R0)
def aplastado(t, t0, t1, c, R=R0, k=.12, ancho=None):
    h = K(t, (t0 - .02, 1), (t0 + .02, k), (t1, k), (t1 + .10, 1.35, 'd'), (t1 + .20, .82), (t1 + .30, 1.08), (t1 + .40, 1)); y = .30*math.sin(math.pi*min(1, max(0, (t - t1)/.26)))*(t > t1); w = 1/math.sqrt(h) if ancho is None else 1 + (ancho - 1)*(1 - h)/(1 - k); M = np.eye(4); M[:3, :3] = R @ np.diag([w, h, w]); M[:3, 3] = V(c[0], y + .005, c[2]); return M
D = lambda x, z, golpes=(), **k: dict(p=(x, z), golpes=list(golpes) if not callable(golpes) else golpes, **k)
def pie_(z, g=0.0, lado=0.0, x=0.0, y=0.0, yaw=0.0, k=1.0): w = 1/math.sqrt(k); return M4(rota((1, 0, 0), g) @ rz(math.radians(lado)) @ ry(math.radians(yaw)) @ R0 @ np.diag([w, k, w]), V(x, y, z))
def tirado(x, z, yaw, g=84): return lambda s, t: lugar_m(V(x, TI, z), ry(math.radians(yaw)) @ rota((1, 0, 0), g))
def tiembla_(t, f=13, a=2.0): return a*math.sin(TAU*f*t)
def sac(t, H, F, ap=6.0, f=3.0): return sum(q*math.exp(-ap*(t - h))*math.sin(TAU*f*(t - h) + .5) for h, q in zip(H, F) if t >= h)
def brinco(t, a, b, p, q, alto=.35, vuelta=0.0): u = lim_(t, a, b); c = arco(V(p[0], 0, p[1]), V(q[0], 0, q[1]), u, alto); return c, vuelta*u
TIZNE = lambda t0, q=.72, T=.12: (lambda t: (rgb('#2a2028'), q*suave(lim_(t, t0, t0 + T))))          # queda chamuscado
MAREO = lambda t, t0, z, x=0.0, y=0.0: pie_(z, 9*math.exp(-2.2*(t - t0))*math.sin(TAU*1.6*(t - t0)), 13*math.exp(-1.6*(t - t0))*math.sin(TAU*1.2*(t - t0)), x, y)
def se_corre(p, q, t0, t1, luego=1.0):
    """El que sabe: mira la marca, da un salto al costado y queda bailando."""
    def f(s, t):
        c, _ = brinco(t, t0, t1, p, q, .32); w = lim_(t, t1, t1 + .2)*luego; return pie_(c[2], 0, 11*math.sin(TAU*1.8*(t - t1))*w + tiembla_(t)*(t0 - .5 < t < t0), c[0], .07*abs(math.sin(TAU*1.8*(t - t1)))*w, 0, 1 - .25*campana(t, t0 - .03, .08) - .25*campana(t, t1 + .03, .10))
    return f
def pinchado(s, t):
    H = GOLPES['Tres_estocadas']
    return pie_(ZD + .10*sum(suave(lim_(t, h, h + .1)) for h in H[:2]), sac(t, H[:2], (26, 30), 6, 2.6) - 15*suave(lim_(t, 1.25, 1.5)), tiembla_(t)*(t > 1.15), 0, .06*max(campana(t, h + .05, .07) for h in H[:2]), sac(t, H[:2], (24, -30), 6, 2)) if t < H[2] else vuela(t, H[2], .95, V(0, CEN[1], ZD + .2), V(.35, TI, 4.9), 1.05, (1, .3, .2), 800)
def barrido_(s, t):
    a, b = GOLPES['Media_luna']
    if t < a: return pie_(ZD, -12*suave(lim_(t, .5, .8)), tiembla_(t)*(t > .4))
    if t < b: u = suave(lim_(t, a, a + .4)); return pie_(ZD, 0, 34*campana(t, a + .06, .16) + sac(t, (a + .1,), (16,), 4, 2), -.34*u, .16*campana(t, a + .10, .10), 720*u*(1 - .0*t))
    return vuela(t, b, .95, V(-.34, CEN[1], ZD), V(1.55, TI, 3.3), 1.15, (.3, .2, -1), 800)
def atropellado(s, t):
    a, b = (h - .08 for h in GOLPES['Trineo'])          # el borde del escudo llega antes que ella
    if t < a - .02: return pie_(ZD, -14*suave(lim_(t, 1.0, 1.3)), tiembla_(t, 15, 3)*(t > .7))
    if t < a + .70: u = lim_(t, a - .02, a + .70); return lugar_m(arco(V(0, CEN[1], ZD), V(0, CEN[1], ZD), u, 1.35), rota((1, 0, 0), 720*u) @ R0)
    if t < b - .02: return pie_(ZD, 0, sac(t, (a + .70,), (18,), 3, 2), 0, 0, 180*suave(lim_(t, 2.24, 2.44)), 1 - .25*campana(t, a + .73, .06))
    return aplastado(t, b, 3.25, V(0, 0, ZD), k=.07, ancho=1.85)
def picado(s, t):
    h = GOLPES['Picada'][0]; mira = -26*suave(lim_(t, .6, .9)); busca = 50*math.sin(TAU*.75*(t - .8))*(.8 < t < 1.7)
    return pie_(ZD, mira, tiembla_(t, 14, 3)*(t > 1.3), 0, 0, busca) if t < h - .02 else aplastado(t, h, 3.10, V(0, 0, ZD), k=.06, ancho=1.9)
def enganchado(s, t):
    a, b = GOLPES['Digno']; q = digno_rival(t)
    if t < a: return pie_(ZD, -10*suave(lim_(t, .6, .9)), tiembla_(t)*(t > .4))
    if q is not None: y, z = q; cu = lim_(t, a, a + .2); return pie_(z, -8*cu + 9*math.sin(TAU*1.1*(t - a))*cu, 11*math.sin(TAU*.9*(t - a) + 1)*cu + tiembla_(t, 13, 3)*(1.5 < t < 2.3), 0, .86*y, 20*math.sin(TAU*.6*t))
    q = digno_rival(b); return vuela(t, b, 1.05, V(0, CEN[1] + q[0], q[1]), V(-.45, TI, 5.0), 1.5, (1, .3, .2), 1160)
def aventado(s, t):
    a, b = GOLPES['Golpe_de_alas']; z = ZD + .50*suave(lim_(t, a, a + .35))
    return pie_(z, -10*suave(lim_(t, .5, .8))*(t < a) + 28*math.exp(-3*max(0, t - a))*(t >= a) + 0, tiembla_(t, 15, 4)*(t > a - .3), 0, .05*campana(t, a + .1, .1)) if t < b else vuela(t, b, 1.15, V(0, CEN[1], z), V(.45, TI, 5.3), 1.9, (1, .4, .2), 1520)
def azotado(s, t):
    H = GOLPES['Latigo_de_trenzas']
    if t < H[2]: u = sum(suave(lim_(t, h, h + .20)) for h in H[:2]); return pie_(ZD + .06*u, sac(t, H[:2], (12, 14), 6, 3), 26*sum(campana(t, h + .05, .09) for h in H[:2]) + tiembla_(t)*(t < H[0]), -.05*u, .07*max(campana(t, h + .05, .07) for h in H[:2]), 360*u)
    return vuela(t, H[2], .85, V(-.10, CEN[1], ZD + .12), V(-1.35, TI, 3.5), .95, (.3, .2, 1), 800)
def por_la_espalda(s, t):
    """La esquiva casi... se ríe, le hace morisquetas. Y la lanza vuelve."""
    a, b = GOLPES['Lanza_que_vuelve']
    if t < b: u = suave(lim_(t, a, a + .35)); w = lim_(t, 1.45, 1.6)*(1 - lim_(t, 2.05, 2.15)); return pie_(ZD, sac(t, (a,), (24,), 5, 2.4) - 10*suave(lim_(t, .6, .85))*(t < a), tiembla_(t)*(t < a) + 14*math.sin(TAU*2.1*t)*w, 0, .10*campana(t, a + .08, .09) + .09*abs(math.sin(TAU*2.1*t))*w, 720*u)
    w = t - b; return pie_(ZD - .16*suave(lim_(w, 0, .3)), -86*K(w, (0, 0), (.28, 1, 'a'), (.38, .92), (.48, 1)), 0, 0, .14*4*lim_(w, 0, .26)*(1 - lim_(w, 0, .26)))
def electrizado(s, t):
    a, h = GOLPES['Rayo_en_la_lanza']
    return pie_(ZD, -18*suave(lim_(t, .5, .9)), tiembla_(t, 15, 2 + 3*(t > a)), 0, .05*campana(t, a + .06, .08)) if t < h else (pie_(ZD, tiembla_(t, 23, 9), tiembla_(t, 27, 12), 0, .10) if t < h + .20 else vuela(t, h + .20, .95, V(0, CEN[1] + .1, ZD), V(.25, TI, 5.0), 1.2, (1, .3, .2), 800))
def de_runa_en_runa(s, t):
    """Cada rayo lo manda justo a la piedra siguiente."""
    H = GOLPES['Runas_de_trueno']; P = [(-.12, ZD - .22), (RU[1][0]*.9, RU[1][2]), (RU[2][0], RU[2][2])]
    if t < H[0]: return pie_(P[0][1], -8*suave(lim_(t, .9, 1.2)), tiembla_(t, 14, 3)*(t > .8), P[0][0], 0, 70*math.sin(TAU*.9*(t - .8))*(.8 < t))
    for i in (0, 1):
        if t < H[i + 1]: u = lim_(t, H[i], H[i] + .40); return lugar_m(arco(V(P[i][0], CEN[1], P[i][1]), V(P[i + 1][0], CEN[1], P[i + 1][1]), u, .75), rota((1, 0, .4), 360*u) @ R0) if u < 1 else pie_(P[i + 1][1], 0, tiembla_(t, 16, 5), P[i + 1][0])
    return vuela(t, H[2], .60, V(P[2][0], CEN[1], P[2][1]), V(.10, TI, 3.1), 1.1, (1, .3, .2), 440)
def hilvanado(s, t):
    a, b = GOLPES['El_telar']
    if t < a: return pie_(ZD, 0, tiembla_(t, 14, 2.5)*(t > .8), 0, 0, 60*math.sin(TAU*.8*(t - .7))*(t > .7))
    if t < b: u = lim_(t, a, a + .55); return lugar_m(arco(V(0, CEN[1], ZD), V(-.56, CEN[1], ZD - .02), u, 1.05), rota((1, 0, .3), 360*u) @ R0) if u < 1 else pie_(ZD, 0, sac(t, (a + .55,), (18,), 4, 2) + tiembla_(t, 15, 3)*(t > 2.5), -.56)
    return vuela(t, b, .62, V(-.56, CEN[1], ZD), V(-1.05, TI, 2.7), 1.15, (1, .2, .5), 440)
def esquiva_telar(s, t):
    """El que sabe: parado en un cuadro, y para la segunda trama se cambia."""
    p, q, r = (.52, ZD + .54), (1.06, ZD + .02), 2.42; a, b = GOLPES['El_telar']; c, _ = brinco(t, 2.12, r, p, q, .30); w = lim_(t, a + .05, a + .15)*(1 - lim_(t, 2.02, 2.10)) + lim_(t, b + .05, b + .2); return pie_(c[2], 0, 11*math.sin(TAU*1.9*t)*w, c[0], c[1] + .07*abs(math.sin(TAU*1.9*t))*w, 0, 1 - .22*campana(t, 2.10, .07) - .22*campana(t, r + .03, .09))
def ensordecido(s, t):
    H = GOLPES['Muro_de_escudos']; h = H[3] + .17
    return pie_(ZD + .05*sum(t > q for q in H[:3]), sac(t, H[:3], (10, 12, 14), 7, 4) - 14*suave(lim_(t, 1.35, 1.6)), tiembla_(t, 16, 3 + 2*(t > 1.2))*(t > H[0]), 0, .08*max(campana(t, q + .05, .06) for q in H[:3])) if t < h else vuela(t, h, 1.05, V(0, CEN[1], ZD + .15), V(-.40, TI, 5.3), 1.45, (1, .3, .2), 1160)
def reflector(s, t):
    a, h = GOLPES['Ojo_de_aguila']; x, z = ojo_sigue(max(.85, t - .07)); v = abs(ojo_sigue(t + .02)[0] - ojo_sigue(t - .02)[0])/.04; w = min(1, v*1.2)*(.9 < t < a)
    if t < h: return pie_(z, -8*w, 14*math.sin(TAU*3.2*t)*w + tiembla_(t, 17, 5)*(t > a), x*(t > .85), .12*abs(math.sin(TAU*3.2*t))*w, 80*math.copysign(1, ojo_sigue(t + .02)[0] - ojo_sigue(t - .02)[0])*w)
    return pie_(ZD, tiembla_(t, 23, 9), tiembla_(t, 27, 12), 0, .10) if t < h + .22 else pie_(ZD, 86*K(t, (h + .34, 0), (h + .62, 1, 'a'), (h + .72, .93), (h + .82, 1)), tiembla_(t, 18, 4)*(t < h + .4), 0, 0)
def abrazado(s, t):
    """¡Un pollito! Qué ternura. Se agacha a esperarlo..."""
    h = GOLPES['Huevo_de_trueno'][1]
    if t < h: w = lim_(t, 2.05, 2.3); return pie_(ZD, -12*w - 6*math.sin(TAU*1.6*t)*w, 12*math.sin(TAU*1.3*t)*w + tiembla_(t)*(.2 < t < .8), 0, .05*abs(math.sin(TAU*2.2*t))*w, 0, 1 - .16*w)
    return vuela(t, h, 1.0, V(0, CEN[1], ZD), V(.40, TI, 4.7), 1.75, (1, .4, .3), 1160)
def entre_lanzas(s, t):
    H = GOLPES['Lluvia_de_lanzas']; P = [(0, ZD), (.10, ZD - .10), (-.12, ZD + .05), (.10, ZD + .18), (-.08, ZD - .08), (.12, ZD + .02), (0, ZD), (0, ZD)]
    if t < H[6]:
        i = sum(t >= h - .08 for h in H[:6]); a = H[i - 1] - .08 if i else 0; u = lim_(t, a, a + .15) if i else 1.0; x = P[max(0, i - 1)][0]*(1 - u) + P[i][0]*u; z = P[max(0, i - 1)][1]*(1 - u) + P[i][1]*u
        return pie_(z, -20*suave(lim_(t, .7, 1.1)), tiembla_(t, 15, 2.5)*(t > .9) + (18 if i % 2 else -18)*math.sin(math.pi*u)*(i > 0), x, .20*4*u*(1 - u)*(i > 0), 360*suave(lim_(t, 2.62, 2.80)))
    return aplastado(t, H[6], 3.5, V(0, 0, ZD), k=.07, ancho=1.8)
def en_el_medio(s, t):
    """Por la izquierda no. Por la derecha tampoco. ¡Uf!... falta el del medio. Y falta ella."""
    H = GOLPES['La_cabalgata']; m = 75*suave(lim_(t, H[0] - .3, H[0]))*(1 - suave(lim_(t, H[1] - .25, H[1] - .05))) - 75*suave(lim_(t, H[1] - .25, H[1] - .05))*(1 - suave(lim_(t, H[1] + .2, H[1] + .35)))
    if t < H[2]: return pie_(ZD, -20*suave(lim_(t, 1.7, 2.1))*(1 - suave(lim_(t, 2.2, 2.4))), tiembla_(t, 14, 2.5)*(t > .7), 0, .04*abs(math.sin(TAU*3*t))*(t > 2.2), m)
    if t < H[3]: u = lim_(t, H[2], H[2] + .70); return lugar_m(arco(V(0, CEN[1], ZD), V(0, CEN[1], ZD + .30), u, 1.10), rota((1, 0, .2), 720*u) @ R0) if u < 1 else MAREO(t, H[2] + .70, ZD + .30)
    return vuela(t, H[3], 1.0, V(0, CEN[1], ZD + .3), V(.70, TI, 6.6), 2.3, (1, .4, .2), 1520)
def el_que_rie(s, t):
    """Aguanta los tres pisotones... y cuando a ella se le escapa el cacareo, se mata de la risa. Mala idea."""
    H = GOLPES['Rabieta']; z = [1.55, 1.85, 2.20, 2.70]; i = sum(t >= h + .10 for h in H[:3])
    if t < H[0]: return pie_(z[0], -8*suave(lim_(t, .9, 1.2)), tiembla_(t, 15, 3)*(t > .6))
    if i: h = H[i - 1] + .10; u = lim_(t, h, h + .38 + .06*i); 
    if i and u < 1: return lugar_m(arco(V(0, CEN[1], z[i - 1]), V(0, CEN[1] if i < 3 else TI, z[i]), u, .35 + .22*i), rota((1, 0, .2), (360 if i < 3 else 446)*u) @ R0)
    if t < 3.98 or i < 3: return pie_(z[i], sac(t, H[:i], (14,)*i, 5, 3), tiembla_(t, 15, 4), 0) if i < 3 else lugar_m(V(0, TI, z[3]), rota((1, 0, .2), 446) @ R0)
    w = K(t, (3.98, 0), (4.22, 1, 'd')); r = math.sin(TAU*4.6*t)*lim_(t, 4.2, 4.3); return lugar_m(V(0, TI + (CEN[1] - TI)*w + .05*abs(r), z[3]), rota((1, 0, .2), 86*(1 - w) + 14*r*.6 - 12*w) @ rz(math.radians(6*r)) @ R0)


# ------------------------------------------------------------------------------ guion
FI, MA, RA, RI = ('FÍSICO', (226, 82, 58)), ('MÁGICO', (64, 150, 226)), ('RABIETA', (236, 120, 30)), None
H_ = GOLPES; no_ = lambda a, b, c, d, q=1.0: (lambda t: q*suave(lim_(t, a, b))*(1 - suave(lim_(t, c, d)))); DE_NOCHE = lambda t: 1.0
G = lambda t0, t1, texto, quien='el', lado=1: (t0, t1, texto, quien, lado)
ESCENAS = [
    E('La última valkiria de los Picos del Aullido', 'Idle_loop', 5.6, C(0, -36, 6, 2.1, -.02, .18, .10), C(.9, -36, 5, 2.1, .0, .34, .10), C(2.2, -30, 3, 2.5, .0, 1.16, .10), C(3.0, -28, 3, 2.7, -.02, 1.18, .08), C(5.6, -26, 6, 6.6, .30, 1.06, -.20), titulo=True, tipo=RI),
    E('Lustra su escudo. No sabe lo que le dibujaron adentro', 'Lustra', 6.4, C(0, -30, 6, 4.4, 0, .96, .10), C(1.2, -36, 6, 3.6, -.05, .92, .15), C(2.4, -34, 6, 3.4, -.05, .92, .15), C(2.95, -30, 5, 2.9, -.06, .96, .18), C(3.7, -26, 5, 3.0, -.08, 1.02, .15), C(5.0, -26, 5, 3.6, -.05, 1.0, .10), C(6.4, -30, 6, 4.4, 0, .96, .10), tipo=RI),
    E('Chisme le trae noticias. La mitad las inventa', 'Cuento', 5.6, C(0, -22, 5, 4.0, 0, 1.06, .05), C(.8, -14, 3, 2.3, -.06, 1.26, .05), C(2.7, -12, 3, 2.1, -.06, 1.26, .06), C(3.05, -18, 4, 3.4, 0, 1.10, .08, 'd'), C(5.6, -24, 5, 4.0, 0, 1.04, .05), tipo=RI, globos=[G(.35, 1.75, 'Y el dragón dijo...', 'chisme', 1), G(3.10, 4.30, '¿¡GALLINA!?', 'el', 1)], tiembla=[(3.12, .014)]),
    E('Trescientos años tomando examen. Aprobados: cero', 'Lista', 7.0, C(0, -32, 6, 4.6, 0, .98, .10), C(1.0, -34, 7, 4.8, .05, .86, .30), C(1.9, -38, 9, 4.6, .05, .76, .45), C(2.6, -30, 5, 3.2, 0, 1.08, .20), C(4.4, -26, 4, 2.9, 0, 1.12, .18), C(4.9, -34, 7, 3.3, .02, .98, .25), C(5.45, -28, 5, 3.4, 0, 1.06, .15), C(7.0, -28, 6, 4.4, 0, .98, .10), tipo=RI, globos=[G(3.30, 4.25, 'Mmm...', 'el', 1), G(5.42, 6.40, 'No digno', 'el', 1)]),
    E('Canta a los cerros. Los cerros le contestan', 'Canto', 6.6, C(0, -34, 6, 5.0, 0, 1.0, .05), C(.9, -36, 4, 4.8, 0, 1.08, .05), C(1.9, -40, 3, 7.6, .4, 1.36, -.2), C(3.2, -38, 4, 7.4, .4, 1.34, -.2), C(3.75, -26, 4, 3.0, 0, 1.14, .08, 'd'), C(5.6, -24, 4, 2.8, 0, 1.14, .08), C(6.6, -26, 5, 3.4, 0, 1.08, .06), tiembla=[(1.80, .016), (2.36, .010)], rayos=[(1.80, 1.0), (1.93, .6), (2.36, .5)], tipo=RI, globos=[G(1.02, 2.85, '¡HO-JO-TO-HÓOO!', 'el', 1), G(3.55, 4.95, 'co-co-co-cóoo...', 'eco', 1)]),
    E('Duerme parada, con una sola pata', 'Duerme_loop', 3.6, C(0, -4, 5, 4.8, .10, .90, 0), C(1.6, 8, 4, 3.6, .02, .98, .02), C(3.6, 20, 4, 3.0, -.02, 1.02, .04), noche=DE_NOCHE, tipo=RI),
    E('Camina como si la mirara un ejército', 'Caminar_loop', 2.13, C(0, 62, 7, 4.8, 0, .86, 0), C(2.13, 38, 6, 4.6, 0, 1.0, 0), vel=AVANCE['Caminar_loop'], tipo=RI, fondo='camino'),
    E('Corre con la lanza por delante', 'Correr_loop', 1.68, C(0, 70, 8, 5.4, 0, .92, .05), C(1.68, 42, 6, 5.0, 0, .98, 0), vel=AVANCE['Correr_loop'], tiembla=[(.07 + .14*k, .003) for k in range(12)], tipo=RI, fondo='camino'),
    E('Y cuando se cansa del suelo, abre la aurora', 'Volar_loop', 3.6, C(0, 40, 9, 6.6, 0, 1.45, 0), C(1.6, 24, 4, 6.0, 0, 1.55, 0), C(3.6, 158, 17, 6.4, 0, 1.55, 0), vel=AVANCE['Volar_loop'], tipo=RI, fondo='camino'),
    E('¡Te vio! Empieza el examen', 'Te_vio', 2.9, C(0, -26, 4, 3.4, 0, 1.10, .08), C(.55, -24, 3, 2.7, 0, 1.18, .10), C(1.15, -26, 4, 3.0, 0, 1.14, .10), C(1.55, -34, 5, 6.2, 0, 1.22, .10, 'd'), C(2.9, -30, 5, 5.0, 0, 1.08, .10), tiembla=[(1.60, .030)], rayos=[(1.60, 1.0), (1.74, .5)], tipo=RI, sigue='Guardia_loop', globos=[G(.62, 1.42, '¿Eres digno?', 'el', 1)]),
    E('Así te reprueba', 'Burla', 3.8, C(0, -24, 4, 3.6, .05, 1.08, .10), C(.60, -20, 4, 2.9, .08, 1.08, .14), C(1.35, -20, 4, 2.9, .05, 1.10, .14), C(1.60, -16, 3, 2.3, -.12, 1.26, .06, 'd'), C(2.20, -16, 3, 2.4, -.10, 1.24, .06), C(3.8, -24, 5, 3.6, 0, 1.08, .08), tipo=RI, globos=[G(.78, 1.46, '¡NO DIGNO!', 'el', 1), G(1.50, 2.20, 'co, co, coó', 'chisme', -1)]),
    # físicos
    E('Tres estocadas', 'Tres_estocadas', 2.6, C(0, -46, 8, 6.4, 0, .92, .80), C(.95, -50, 8, 5.9, 0, .88, 1.00), C(1.45, -52, 7, 6.0, 0, .92, 1.00), C(1.72, -54, 9, 7.8, 0, 1.02, 1.80, 'd'), C(2.6, -50, 9, 7.6, 0, .94, 1.70), munecos=[D(0, ZD, mueve=pinchado)], tiembla=[(H_['Tres_estocadas'][0], .012), (H_['Tres_estocadas'][1], .014), (H_['Tres_estocadas'][2], .040)], tipo=FI),
    E('Media luna', 'Media_luna', 2.6, C(0, -42, 9, 6.6, 0, .92, .75), C(.75, -40, 10, 6.6, .05, .88, .85), C(1.4, -38, 11, 6.6, .05, .86, .95), C(1.80, -36, 11, 7.4, .20, .92, 1.10, 'd'), C(2.6, -38, 10, 7.2, .20, .88, 1.05), munecos=[D(0, ZD, mueve=barrido_)], tiembla=[(H_['Media_luna'][0], .022), (H_['Media_luna'][1], .034)], tipo=FI),
    E('El trineo', 'Trineo', 3.7, C(0, -44, 7, 5.8, 0, .92, .50), C(.90, -46, 7, 5.8, 0, .92, .70), C(1.35, -54, 8, 7.4, 0, 1.08, 1.45), C(2.0, -58, 9, 8.0, 0, 1.10, 1.85), C(2.55, -54, 9, 7.2, 0, .92, 1.40), C(3.7, -46, 8, 6.4, 0, .88, .90), munecos=[D(0, ZD, mueve=atropellado)], tiembla=[(H_['Trineo'][0], .034), (H_['Trineo'][1], .040)], tipo=FI, globos=[G(1.02, 1.80, '¡YUJUUU!', 'chisme', -1)]),
    E('La picada de la valkiria', 'Picada', 3.7, C(0, -42, 7, 5.6, 0, .98, .45), C(.50, -44, 4, 6.8, 0, 1.40, .60), C(.95, -46, 3, 9.4, 0, 2.30, .90), C(1.60, -46, 10, 8.4, 0, 1.30, 1.30), C(1.95, -48, 12, 7.8, 0, 1.10, 1.45), C(2.10, -48, 11, 6.8, 0, .90, 1.45, 'd'), C(3.0, -46, 9, 6.6, 0, .92, 1.25), C(3.7, -44, 8, 6.4, 0, .92, .90), munecos=[D(0, ZD, mueve=picado), D(.42, 2.45, mueve=se_corre((.36, 2.35), (1.62, 2.45), 1.30, 1.72))], tiembla=[(.46, .010), (H_['Picada'][0], .080)], rayos=[(H_['Picada'][0], .8)], tipo=FI),
    E('¿Digno?', 'Digno', 3.9, C(0, -44, 8, 6.2, 0, .94, .75), C(.95, -48, 7, 5.6, 0, 1.0, .95), C(1.40, -52, 5, 4.7, 0, 1.20, .95), C(2.25, -52, 5, 4.6, 0, 1.22, .95), C(2.55, -52, 8, 7.8, 0, 1.24, 1.70, 'd'), C(3.9, -46, 8, 7.0, 0, .98, 1.40), munecos=[D(0, ZD, mueve=enganchado)], tiembla=[(H_['Digno'][0], .016), (H_['Digno'][1], .030)], tipo=FI, globos=[G(1.36, 2.00, '¿Digno?', 'el', -1), G(2.26, 3.05, '¡NO DIGNO!', 'el', -1)]),
    E('Golpe de alas', 'Golpe_de_alas', 2.7, C(0, -40, 8, 6.4, 0, 1.04, .60), C(.80, -38, 8, 6.4, 0, 1.06, .70), C(1.40, -42, 8, 6.6, 0, 1.06, 1.00), C(1.75, -48, 9, 8.8, 0, 1.20, 2.10, 'd'), C(2.7, -46, 9, 8.8, 0, 1.06, 2.60), munecos=[D(0, ZD, mueve=aventado)], tiembla=[(H_['Golpe_de_alas'][0], .022), (H_['Golpe_de_alas'][1], .040)], tipo=FI, sigue='Guardia_loop'),
    E('Látigo de trenzas', 'Latigo_de_trenzas', 2.7, C(0, -42, 8, 6.2, 0, .94, .70), C(.80, -44, 10, 6.2, 0, .90, .95), C(1.45, -44, 10, 6.4, -.05, .88, 1.05), C(1.80, -44, 10, 6.8, -.15, .88, 1.10), C(2.7, -40, 8, 6.4, 0, .92, .90), munecos=[D(0, ZD, mueve=azotado)], tiembla=[(h, .016 + .008*i) for i, h in enumerate(H_['Latigo_de_trenzas'])], tipo=FI),
    E('La lanza que vuelve', 'Lanza_que_vuelve', 3.4, C(0, -44, 7, 6.2, 0, 1.0, .65), C(.85, -48, 7, 6.6, 0, 1.0, .95), C(1.30, -50, 8, 7.2, 0, .98, 1.45), C(1.62, -38, 5, 4.4, 0, 1.06, .35), C(1.98, -38, 5, 4.4, 0, 1.06, .35), C(2.18, -48, 8, 6.8, 0, .96, 1.20, 'd'), C(3.4, -42, 8, 6.0, 0, .92, .85), munecos=[D(0, ZD, mueve=por_la_espalda)], tiembla=[(H_['Lanza_que_vuelve'][0], .024), (H_['Lanza_que_vuelve'][1], .032)], tipo=FI, sigue='Guardia_loop', globos=[G(1.50, 2.10, 'Ya vuelve', 'el', -1)]),
    # mágicos
    E('Rayo en la lanza', 'Rayo_en_la_lanza', 3.2, C(0, -42, 6, 6.0, 0, 1.12, .55), C(.60, -40, 4, 6.2, 0, 1.40, .45), C(1.10, -40, 3, 6.6, 0, 1.56, .45), C(1.60, -44, 5, 6.0, 0, 1.16, .70), C(2.0, -50, 9, 7.6, 0, 1.06, 1.60, 'd'), C(3.2, -46, 9, 7.4, 0, .94, 1.50), munecos=[D(0, ZD, mueve=electrizado, tinte=TIZNE(H_['Rayo_en_la_lanza'][1]))], tiembla=[(H_['Rayo_en_la_lanza'][0], .034), (H_['Rayo_en_la_lanza'][1], .060)], rayos=[(H_['Rayo_en_la_lanza'][0], 1.1), (H_['Rayo_en_la_lanza'][0] + .12, .6), (H_['Rayo_en_la_lanza'][1], 1.0)], noche=no_(.10, .70, 2.3, 3.0, .62), tipo=MA),
    E('Runas de trueno', 'Runas_de_trueno', 3.4, C(0, -40, 8, 6.0, 0, .96, .65), C(.70, -42, 9, 6.0, 0, .92, .85), C(1.5, -42, 13, 6.8, 0, .84, 1.25), C(2.7, -42, 14, 7.0, 0, .90, 1.35), C(3.4, -40, 11, 6.8, 0, .88, 1.15), munecos=[D(0, ZD, mueve=de_runa_en_runa, tinte=TIZNE(H_['Runas_de_trueno'][2]))], tiembla=[(h, .028) for h in H_['Runas_de_trueno']], rayos=[(h, .8) for h in H_['Runas_de_trueno']], noche=no_(.6, 1.4, 2.8, 3.4, .55), tipo=MA),
    E('El telar', 'El_telar', 3.7, C(0, -38, 7, 5.6, 0, 1.02, .45), C(.80, -38, 11, 6.4, 0, .90, .85), C(1.65, -40, 17, 7.4, .10, .72, 1.40), C(3.0, -40, 17, 7.4, .10, .74, 1.45), C(3.7, -38, 11, 6.8, .05, .84, 1.05), munecos=[D(0, ZD, mueve=hilvanado), D(.52, 2.3, mueve=esquiva_telar)], tiembla=[(h, .026) for h in H_['El_telar']], noche=no_(.3, 1.0, 3.0, 3.6, .55), tipo=MA),
    E('Muro de escudos', 'Muro_de_escudos', 3.0, C(0, -38, 6, 5.4, 0, 1.02, .45), C(1.15, -38, 8, 5.8, 0, .98, .60), C(1.55, -42, 10, 6.8, 0, .94, .90), C(1.90, -46, 10, 8.2, 0, 1.08, 1.60, 'd'), C(3.0, -44, 9, 7.8, 0, .98, 1.50), munecos=[D(0, ZD, mueve=ensordecido)], tiembla=[(H_['Muro_de_escudos'][0], .012), (H_['Muro_de_escudos'][1], .014), (H_['Muro_de_escudos'][2], .016), (H_['Muro_de_escudos'][3], .040)], noche=no_(.2, .8, 2.2, 2.9, .45), tipo=MA),
    E('Ojo de águila', 'Ojo_de_aguila', 3.7, C(0, -30, 4, 3.0, 0, 1.18, .12), C(.45, -30, 4, 2.7, 0, 1.22, .12), C(.80, -38, 9, 7.2, 0, 1.0, 1.15, 'd'), C(2.0, -40, 10, 7.0, 0, .96, 1.20), C(2.65, -42, 9, 6.6, 0, .96, 1.25), C(2.9, -44, 10, 7.2, 0, 1.0, 1.25, 'd'), C(3.7, -40, 9, 6.6, 0, .92, 1.05), munecos=[D(0, ZD, mueve=reflector, tinte=TIZNE(H_['Ojo_de_aguila'][1]))], tiembla=[(H_['Ojo_de_aguila'][1], .060)], rayos=[(H_['Ojo_de_aguila'][1], 1.1), (H_['Ojo_de_aguila'][1] + .13, .5)], noche=no_(.2, .75, 3.0, 3.6, .85), tipo=MA, globos=[G(2.12, 2.66, 'Te vi', 'el', -1)]),
    E('Huevo de trueno (no es suyo)', 'Huevo_de_trueno', 4.1, C(0, -36, 7, 5.2, 0, .92, .40), C(.60, -40, 8, 4.8, 0, .80, .60), C(1.25, -40, 8, 4.4, 0, .76, .65), C(1.60, -38, 9, 2.9, 0, .32, .85, 'd'), C(2.10, -38, 9, 2.8, 0, .32, .90), C(2.45, -44, 9, 4.6, 0, .60, 1.25), C(2.95, -46, 9, 5.2, 0, .66, 1.35), C(3.25, -46, 9, 7.6, 0, 1.12, 1.70, 'd'), C(4.1, -42, 9, 7.6, 0, .98, 2.00), munecos=[D(0, ZD, mueve=abrazado, tinte=TIZNE(H_['Huevo_de_trueno'][1]))], tiembla=[(H_['Huevo_de_trueno'][1], .064)], rayos=[(H_['Huevo_de_trueno'][1], .9)], noche=no_(.2, .9, 3.4, 4.2, .35), tipo=MA, sigue='Guardia_loop', globos=[G(.92, 1.50, '¡No es mío!', 'el', -1)]),
    E('Lluvia de lanzas', 'Lluvia_de_lanzas', 4.0, C(0, -40, 5, 6.2, 0, 1.30, .50), C(.80, -40, 5, 7.4, 0, 1.56, .75), C(1.45, -42, 12, 7.4, 0, .98, 1.35), C(2.5, -42, 13, 7.2, 0, .92, 1.45), C(2.80, -44, 9, 7.8, 0, 1.24, 1.45), C(3.08, -44, 11, 6.8, 0, .90, 1.45, 'd'), C(4.0, -42, 9, 6.6, 0, .92, 1.10), munecos=[D(0, ZD, mueve=entre_lanzas)], tiembla=[(h, .014) for h in H_['Lluvia_de_lanzas'][:6]] + [(H_['Lluvia_de_lanzas'][6], .060)], rayos=[(H_['Lluvia_de_lanzas'][6], .7)], noche=no_(.2, 1.0, 3.2, 3.9, .60), tipo=MA, globos=[G(2.52, 2.98, 'Y la mía', 'el', -1)]),
    E('La cabalgata', 'La_cabalgata', 6.4, C(0, -34, 5, 4.4, 0, 1.08, .20), C(.75, -32, 3, 4.0, 0, 1.16, .20), C(1.60, -34, 2, 5.8, 0, 1.44, .10), C(2.30, -36, 7, 8.2, 0, 1.24, .90), C(2.90, -38, 9, 8.6, .10, 1.10, 1.25), C(3.85, -38, 9, 8.4, .10, 1.10, 1.25), C(4.45, -36, 4, 7.6, 0, 1.50, .60), C(4.90, -40, 7, 9.0, 0, 1.30, 1.10), C(5.20, -46, 9, 9.6, 0, 1.24, 1.90, 'd'), C(6.4, -40, 8, 7.8, 0, 1.0, 1.30), munecos=[D(0, ZD, mueve=en_el_medio), D(.95, 2.8, mueve=se_corre((.95, 2.8), (-.95, 3.0), 2.66, 3.02))], tiembla=[(h, .030) for h in H_['La_cabalgata'][:3]] + [(H_['La_cabalgata'][3], .090)], rayos=[(1.46, .7), (2.10, .5)] + [(h, .5) for h in H_['La_cabalgata'][:3]] + [(H_['La_cabalgata'][3], 1.2), (H_['La_cabalgata'][3] + .14, .6)], noche=no_(.6, 1.6, 5.6, 6.4, 1.0), tipo=MA, globos=[G(2.36, 3.05, '¡HERMANAS!', 'el', -1)]),
    E('La palabra prohibida', 'Rabieta', 5.8, C(0, -24, 4, 3.5, 0, 1.36, .12), C(1.2, -22, 4, 3.1, 0, 1.36, .12), C(1.55, -34, 7, 5.6, 0, 1.0, .60), C(2.5, -38, 9, 6.6, 0, .92, 1.00), C(3.3, -40, 10, 7.6, 0, .92, 1.25), C(3.80, -30, 5, 3.6, 0, 1.10, .20), C(4.50, -28, 5, 3.3, 0, 1.12, .20), C(4.85, -44, 8, 6.6, 0, .82, 1.30, 'd'), C(5.8, -44, 8, 6.2, 0, .82, 1.30), munecos=[D(0, 1.55, mueve=el_que_rie)], tiembla=[(H_['Rabieta'][0], .030), (H_['Rabieta'][1], .046), (H_['Rabieta'][2], .070)], rayos=[(H_['Rabieta'][0], .5), (H_['Rabieta'][1], .7), (H_['Rabieta'][2], 1.1), (H_['Rabieta'][2] + .13, .6)], noche=no_(1.0, 1.7, 3.6, 4.1, .72), tipo=RA, sigue='Guardia_loop', globos=[G(.10, 1.0, '...gallina...', 'eco', 1), G(1.52, 2.20, '¡NO SOY...', 'el', -1), G(2.24, 2.92, '...UNA...', 'el', -1), G(2.96, 3.72, '...GALLINA!', 'el', -1), G(4.0, 4.85, 'co-co-coó', 'el', -1)]),
    # el resto
    E('Si le pegan fuerte, se le escapa', 'Golpe_fuerte', 1.9, C(0, -26, 5, 4.4, 0, 1.02, 0), C(.35, -24, 4, 3.6, 0, 1.08, -.05), C(1.9, -24, 4, 3.6, 0, 1.06, 0), tiembla=[(.03, .030)], tipo=RI, sigue='Guardia_loop', globos=[G(.36, .95, '¡COC!', 'el', 1)]),
    E('Mareada ve gallinas. Justo ella', 'Aturdida_loop', 2.0, C(0, -24, 5, 3.8, 0, 1.10, 0), C(2.0, -8, 5, 3.4, 0, 1.14, 0), tipo=RI),
    E('Cuando gana, fanfarria. Y a la última nota...', 'Celebra', 6.4, C(0, -34, 5, 5.0, .05, 1.04, .15), C(.9, -34, 4, 4.8, .05, 1.10, .10), C(2.1, -36, 3, 6.4, .05, 1.30, .05), C(3.0, -32, 5, 4.6, .05, 1.0, .10), C(3.35, -30, 6, 3.2, .05, .92, .20), C(4.4, -28, 6, 3.2, .03, .92, .18), C(5.2, -26, 5, 3.6, 0, .96, .12), C(6.4, -28, 5, 4.2, 0, 1.0, .10), munecos=[D(0, 1.75, mueve=tirado(.95, .95, 40))], tiembla=[(2.24, .014), (2.62, .010)], rayos=[(2.24, .9), (2.62, .5)], tipo=RI, globos=[G(4.95, 6.10, 'Nadie vio nada', 'el', 1)]),
    E('Buscó trescientos años a alguien digno', 'Muerte', 3.0, C(0, -30, 6, 5.0, 0, .98, .05), C(1.0, -30, 7, 4.4, 0, .78, .10), C(1.7, -32, 9, 4.6, .05, .56, .50), C(3.0, -34, 12, 4.0, .05, .44, .80), tiembla=[(.05, .026), (.95, .014)], tipo=RI),
    E('En la lista quedaba un nombre sin tachar', 'Muerte', 1.7, C(0, 10, 32, 2.5, -.02, .06, .92), C(.55, 7, 40, 1.05, -.02, .02, 1.33), C(1.7, 6, 42, .80, -.015, .01, 1.38), ini=2.8, tipo=RI, noche=lambda t: .55*suave(lim_(t, .1, 1.7))),
    E('Era el suyo', 'Muerte', 6.7, C(0, -38, 9, 5.0, 0, .84, .05), C(.8, -40, 7, 7.0, .10, 1.00, -.20), C(1.6, -44, 4, 9.4, -.40, 1.90, -1.0), C(3.1, -46, 3, 10.2, -.60, 2.30, -1.4), C(4.1, -38, 7, 5.4, -.05, .70, .10), C(6.7, -26, 7, 3.6, -.06, .66, .10), ini=4.3, apaga=1.0, noche=lambda t: .55 + .40*suave(lim_(t, 0, .8)), tipo=RI, globos=[G(.15, 1.15, 'Eras tú...', 'chisme', -1)]),
]
N = 0
for e in ESCENAS:
    e['corte'] = True; e['num'] = None
    if e['tipo'] in (FI, MA): N += 1; e['num'] = N
AV.ESCENAS = ESCENAS; FPS = AV.FPS; OUT = AV.OUT; W, H = AV.W, AV.H

def rotulo(e):
    """Número, si es físico o mágico (con su color) y el nombre."""
    p, b = letra(28, 700), letra(17, 900); d = ImageDraw.Draw(Image.new('L', (4, 4))); P = []; x = 20; tipo = e['tipo']
    if e['num']: P.append(('n', str(e['num']), x)); x += int(d.textlength(str(e['num']), font=letra(26, 900))) + 14
    if tipo: w = int(d.textlength(tipo[0], font=b)) + 24; P.append(('t', tipo, x, w)); x += w + 14
    P.append(('x', e['texto'], x)); x += int(d.textlength(e['texto'], font=p))
    w, h, k = x + 22, 54, 4; R = Image.new('RGBA', (w, h), (22, 25, 38, 0)); ma = Image.new('L', (w*k, h*k), 0); ImageDraw.Draw(ma).rounded_rectangle((0, 0, w*k - 1, h*k - 1), h*k//2, fill=226); R.putalpha(ma.resize((w, h), Image.LANCZOS))
    for q in P:
        if q[0] == 't': c = Image.new('L', (q[3]*k, 30*k), 0); ImageDraw.Draw(c).rounded_rectangle((0, 0, q[3]*k - 1, 30*k - 1), 15*k, fill=255); c = c.resize((q[3], 30), Image.LANCZOS); R.paste(Image.new('RGBA', (q[3], 30), (*q[1][1], 255)), (q[2], 12), c)
    d = ImageDraw.Draw(R)
    for q in P:
        if q[0] == 'n': d.text((q[2], h/2), q[1], font=letra(26, 900), fill=(*ORO, 255), anchor='lm')
        elif q[0] == 't': d.text((q[2] + q[3]/2, h/2), q[1][0], font=b, fill=(255, 255, 255, 255), anchor='mm')
        else: d.text((q[2], h/2), q[1], font=p, fill=(247, 245, 252, 255), anchor='lm')
    return np.array(R)
def globo(texto, grito):
    """El globo de lo que dice: papel claro, borde café; si grita, más grande y colorado."""
    k = 3; f = letra((42 if grito else 31)*k, 900 if grito else 700); d = ImageDraw.Draw(Image.new('L', (4, 4))); x0, y0, x1, y1 = d.textbbox((0, 0), texto, font=f); w, h = x1 - x0 + 40*k, y1 - y0 + 26*k; R = Image.new('RGBA', (w + 8*k, h + 8*k), (48, 26, 40, 0)); d = ImageDraw.Draw(R); r = min(h//2, 24*k)
    d.rounded_rectangle((2*k, 2*k, w + 5*k, h + 5*k), r + 2*k, fill=(48, 26, 40, 255)); d.rounded_rectangle((5*k, 5*k, w + 2*k, h + 2*k), r, fill=(255, 251, 240, 255)); d.text(((w + 7*k)/2 - (x0 + x1)/2, (h + 7*k)/2 - (y0 + y1)/2), texto, font=f, fill=(200, 44, 30, 255) if grito else (62, 34, 30, 255)); return R.resize((R.width//k, R.height//k), Image.LANCZOS)
def velo_de(n): return next((v for k, v in VELOS.items() if n.startswith(k)), None)
def luces(g, q=0.0, f=0.0):
    """El amanecer: la clave dorada de este lado y el sol por detrás. q: de 0 a 1, la noche de tormenta (luna y aurora). f: el fogonazo de un rayo."""
    no = max(0.0, q); a = taller(g, 40, 42, False); m = lambda h, n: hx(h)*(1 - no) + hx(n)*no; bl = hx('dff0ff'); a['clave'] = (dire(g + 40, 42), m('fff0d6', 'b4c4ff')*(1.66 - .52*no) + bl*1.5*f); a['relleno'] = (a['relleno'][0], m('a0a4f4', '5fb8d8')*(.38 + .08*no) + bl*.4*f); a['contraluz'] = (dire(MT.SOL[0] + 40*no, 26), m('ffc890', '74e8d8')*(1.30 - .35*no) + bl*.8*f); a['amb'] = (m('b4bce8', '6474d0')*.56 + bl*.35*f, m('a08a98', '3a4084')*.40); a['borde'] = m('ffe0b0', '8ad8ff')*.26
    k = hx('a8a0b4')*.40*(1 - .75*no); a['piso'] = dict(a['piso'], piedra=k, junta=k, oro=k, reflejo=0.0, niebla=500.0); return a
_cielos = {}
def cielo(q=0.0):
    k = round(q*16)/16
    if k not in _cielos: _cielos[k] = MT.cielo(k)
    return _cielos[k]
def mece(t, T, f):
    """Cuánto se mece cada cosa: el viento de la cumbre, y un sacudón con cada temblor."""
    return 5*math.sin(TAU*(.42*t + .11*f)) + 3*math.sin(TAU*(.93*t + .23*f)) + sum(min(30, am*560)*math.exp(-2.4*(t - a - .04))*math.sin(TAU*1.7*(t - a - .04) + .3*f) for a, am in T if t > a + .04)
class Rodaje(AV.Rodaje):
    limpio = False          # sin rótulos ni globos (para la lámina)
    ss = 2
    def __init__(s, i):
        AV.GLB = os.environ['ARDILLA']; super().__init__(i); s.R = rotulo(s.e); s.nom = {n['name']: k for k, n in enumerate(s.a.nodos)}; s.vel = {n: v for n in s.nom for v in [velo_de(n)] if v}
        T = Image.new('RGBA', (760, 128), (242, 238, 252, 0)); d = ImageDraw.Draw(T); f = letra(48, 900); k = dict(stroke_width=4, stroke_fill=(30, 20, 44, 255)); d.text((6, 4), NIVEL, font=f, fill=(*ORO, 255), **k); a, b = TITULO.split(' '); d.text((6 + d.textlength(NIVEL, font=f) + 24, 4), a, font=f, fill=(*CLARO, 255), **k); d.text((6, 62), b, font=f, fill=(*CLARO, 255), **k); s.T = np.array(T); s.st = Estudio(W, H, ss=s.ss, R=3072)
        s.fondo = s.e.get('fondo', 'cumbre'); ab = lambda n: Escena(os.path.join(os.environ['SALIDA'], n + '.glb')); a = ab(s.fondo); s.casa = s.st.triangulos(a, a.pose('Quieto', 0), **LUZ_JUEGO); s.ropa = ab('cosas') if s.fondo == 'cumbre' else None
        q = s.e.get('tiembla', []); s.tem = [q] if isinstance(q, tuple) else q; s.glo = [(g, globo(g[2], g[2].upper() == g[2])) for g in s.e.get('globos', [])]
    def pose(s, t):
        t = t + s.e.get('ini', 0); D_ = s.a.duracion(s.e['clip']); si = 'Derrotado_loop' if s.e['clip'] == 'Muerte' else s.e.get('sigue')
        if si and t > D_: return s.a.componer(s.a.locales(si, (t - D_) % s.a.duracion(si)))
        return super().pose(t)
    def pieza_en(s, n, t): return s.pose(t)[s.nom[n]]
    def cuelga(s, t, q=0.0):
        """Los estandartes ondean por tramos, los banderines aletean y las llamas de los braseros arden."""
        P = s.ropa.locales(None, 0); no = max(0.0, q); vi = 1 + .5*no
        for k, n in enumerate(s.ropa.nodos):
            nm = n['name']; m_ = lambda f, a=1.0: a*mece(t + 3, s.tem, f)
            if nm.startswith('Pano'): c, i = int(nm[5]), int(nm[6]); a, r = MT.MASTILES[c][:2]; S = uni(np.cross(Y_, -MT.pol(math.radians(a), 1, 0, 0))); P[k][1] = cuat(rota(S, -(7*vi + 9*vi*math.sin(TAU*(.62*t - .17*i + .4*c)) + 4*math.sin(TAU*(1.37*t - .23*i + .3*c)))*(.55 if i == 0 else 1.0) + .25*m_(i + c)))
            elif nm.startswith('Bandera'): c, j = int(nm[7]), int(nm[8:]); (a, r, _), (b, r2, _), _ = MT.CUERDAS[c]; S = uni((MT.pol(math.radians(b), r2) - MT.pol(math.radians(a), r))); P[k][1] = cuat(rota(S, 22*vi + 26*vi*math.sin(TAU*(1.25*t - .21*j + .3*c)) + m_(j)))
            elif nm.startswith('Fuego'): f = .62 + .38*no; i = int(nm[5]); P[k][2] = np.array([1 + .10*math.sin(t*17 + i), 1 + .16*math.sin(t*23 + 1 + i), 1 + .10*math.sin(t*19 + 2)])*f; P[k][1] = cuat(giro(5*math.sin(t*9 + i), 40*math.sin(t*3), 5*math.sin(t*11)))
        return s.st.triangulos(s.ropa, s.ropa.componer(P), **LUZ_JUEGO)
    def _globos(s, U, P, cam, t):
        pos, r, u, f = cam; foc = (H/2)/math.tan(math.radians(13.0))
        for (t0, t1, _, quien, lado), im in s.glo:
            if not t0 <= t < t1: continue
            p = V(3.2, 2.5, -4.6) if quien == 'eco' else P[s.nom[dict(el='Cabeza', chisme='ChCab')[quien]]][:3, 3] + V(0, dict(el=.12, chisme=.06)[quien], 0); q = p - pos; z = q @ f; x, y = W/2 + (q @ r)/z*foc, H/2 - (q @ u)/z*foc; px = foc/z          # px: pixeles por metro ahí
            k = K(t, (t0, .3), (t0 + .10, 1.10, 'd'), (t0 + .18, 1.0)) if t < t1 - .12 else max(.02, (t1 - t)/.12); g = im.resize((max(2, int(im.width*k)), max(2, int(im.height*k))), Image.LANCZOS); ancla = (x + lado*dict(el=.26, chisme=.12, eco=0.0)[quien]*px, y); cx = ancla[0] + lado*(im.width/2 + .16*px); cy = ancla[1] - .16*px - im.height*.35; cx = min(W - im.width/2 - 14, max(im.width/2 + 14, cx)); cy = min(H - 60, max(100 + im.height/2, cy))
            L = Image.new('RGBA', (W*2, H*2), (48, 26, 40, 0)); d = ImageDraw.Draw(L); bx, by = cx - lado*min(im.width*.30, im.width/2 - 24)*k, cy + im.height*.22*k; n = uni(V(ancla[0] - bx, ancla[1] - by, 0)); m = V(-n[1], n[0], 0); pu = V(bx, by, 0) + n*min(np.hypot(ancla[0] - bx, ancla[1] - by), 95)*k
            for an, co, ad in ((15*k, (48, 26, 40, 255), 0), (10.5*k, (255, 251, 240, 255), 7*k)): a, c, e_ = V(bx, by, 0) + m*an, V(bx, by, 0) - m*an, pu - n*ad; d.polygon([(2*v[0], 2*v[1]) for v in (a, c, e_)], fill=co)
            L = L.resize((W, H), Image.LANCZOS); L2 = Image.new('RGBA', (W, H), (0, 0, 0, 0)); L2.paste(g, (int(cx - g.width/2), int(cy - g.height/2))); s._pega(U, np.array(Image.alpha_composite(L, L2)), 0, 0, 1.0)
    def cuadro(s, t):
        e = s.e; P = s.pose(t); vel = [k for k in s.vel if np.linalg.norm(P[s.nom[k]][:3, :3], axis=0).min() > .02]; otros = []; av = s.avance(t); no = float(e['noche'](t)) if callable(e.get('noche')) else 0.0; ray = min(1.2, sum(q_*math.exp(-(t - a)/.075) for a, q_ in e.get('rayos', []) if t >= a))
        for q in e.get('munecos', []):
            L = s.m.locales(None, 0); x, z = q['p']; M = q['mueve'](s, t) if q.get('mueve') else None
            if isinstance(M, str): continue
            if M is None: bx, bz = bamboleo(t, q['golpes']); L[s.ix['Palo']][1] = cuat(giro(-min(88, bx), 0, bz)); M = M4(cara_a(x, z), V(x, 0, z))
            M = M @ np.diag([ES, ES, ES, 1.0]); tr = s.st.triangulos(s.m, {k: M @ v for k, v in s.m.componer(L).items()}, **LUZ_JUEGO)
            if q.get('tinte'): co, w = q['tinte'](t); tr = (tr[0], tr[1]*(1 - w) + (tr[1].mean(1, keepdims=True)*.6 + .4*tr[1])*np.where(co <= .04045, co/12.92, ((co + .055)/1.055)**2.4)*1.9*w, *tr[2:])
            otros.append(s.st.sobre_piso(tr))
        c, g = s.cam(t); f = c['foco']; dz = -(av - .5*e['vel']*e['dur']) if e.get('vel') else 0.0; D_ = np.array([0, 0, dz]); cam = camara(**c)
        PL_ = [(b + V(0, .95, 0), hx('ff9a48')*1.3*lim_(no, .2, .6)*(1 + .10*math.sin(t*19 + i) + .06*math.sin(t*31)), 1.0, 3.0) for i, b in enumerate(MT.BRASEROS)] if no > .2 and s.ropa else []; ge = s.cuelga(t, no) if s.ropa else None; ci = cielo(no); ci = (ci[0], ci[1], ci[2]*(1 + .75*ray) + np.array([.10, .14, .22])*ray, ci[3]) if ray > .02 else ci
        def foto(oc):
            L = [s.st.sobre_piso(s.st.triangulos(s.a, P, ocultar=oc, **LUZ_JUEGO))] + otros; q = [np.full(len(x[0]), .6) for x in L]; casa = (s.casa[0] + D_, *s.casa[1:]) if dz else s.casa
            for x in (casa, ge, ci):          # el escenario recibe sombras pero no las hace
                if x is not None: L.append(x); q.append(np.full(len(x[0]), -1.0))
            s.st.sin_sombra = np.concatenate(q); return s.st.dibujar(L, cam, fov=26, amb=luces(g, no, ray), luces=PL_, centro=(f[0], .8, max(-.4, min(2.2, f[2]))), radio=4.6 if c['distancia'] > 7.5 else (4.0 if c['distancia'] > 5.9 else 2.9), vineta=.26, glow=1.0)
        U0 = foto(tuple(vel)).astype(np.float32); U = U0.copy()          # cada velo se suma a la foto sin velos: mezclados uno tras otro, el segundo borraba al primero
        for a in sorted({s.vel[k] for k in vel}): U += (foto(tuple(k for k in vel if s.vel[k] != a)).astype(np.float32) - U0)*a
        U = (U + .5).clip(0, 255).astype(np.uint8)
        if s.limpio: return U
        s._globos(U, P, cam, t)
        if e.get('titulo'): s._pega(U, s.T, 32, H - 222, 1.0)
        s._pega(U, s.R, 30, H - 88 if e.get('titulo') else 28, suave((t + .05)/.12)*(1 - suave((t - e['dur'] + .10)/.10)))
        if e.get('apaga') and t > e['dur'] - e['apaga']: U = AV.cv2.convertScaleAbs(U, alpha=max(0.0, 1 - suave((t - e['dur'] + e['apaga'])/(e['apaga'] - .1))))
        return U
AV.Rodaje = Rodaje

def tira(i, ps, sal, w=480):
    """Una escena entera en chico, para revisarla."""
    r = Rodaje(i); n = int(r.e['dur']*ps); h = w*9//16; c = 6; o = Image.new('RGB', (w*c, h*math.ceil(n/c))); d = ImageDraw.Draw(o)
    for k in range(n): t = (k + .5)/ps; o.paste(Image.fromarray(r.cuadro(t)).resize((w, h), Image.LANCZOS), ((k % c)*w, (k//c)*h)); d.text(((k % c)*w + 6, (k//c)*h + h - 16), f"{r.e['clip']} {t:.2f}", fill='white')
    o.save(sal, quality=86)

if __name__ == '__main__':
    a = sys.argv[1:]
    if a[0] == 'junta':
        import valkiria_sonido as S; S.junta(a[1])
    elif a[0] == 'tira': tira(int(a[1]), float(a[2]), a[3], *[int(x) for x in a[4:]])
    else:
        sys.argv = [AV.__file__] + a; exec(compile(open(AV.__file__).read().split("if __name__ == '__main__':")[1].replace('\n    ', '\n'), AV.__file__, 'exec'), vars(AV))
