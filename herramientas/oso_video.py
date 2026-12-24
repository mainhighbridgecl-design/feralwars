"""Video del Oso forzudo: sus gracias, sus marchas, los 16 ataques (8 físicos y 8 mágicos), la rabieta por Gramo y la muerte.
Los muñecos de práctica actúan: es lo que cuenta cuánto dolió cada golpe. El escenario es su ring, en la cumbre de los Picos del Aullido.

Uso: prueba <escena> <t,t,..> [salida.jpg] | mirar <salida.jpg> [escenas] | tira <escena> <por segundo> <salida.jpg> | rodar [escenas] | junta <salida.mp4>
     OSO=<modelo.glb>  SALIDA=<carpeta>
"""
import math, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault('ARDILLA', os.environ.get('OSO', os.path.join(RAIZ, 'arte3d/pruebas/oso/Oso_forzudo.glb'))); os.environ.setdefault('SALIDA', '/tmp/oso_video')
import estudio_piel
import ardilla_video as AV
from ardilla_video import C, E, ks, bamboleo
from lamina_personaje import *
from estudio import hx, dire
from actor import suave, campana
from prismas import *
import oso_dohyo as MT
import oso_ataques as A
import oso_clips as PC
from oso_ataques import GOLPES, K, ZT, ZE, ZR, ZM, ZS, ZA, ZO, XL
from oso_efectos import VELOS
for n_ in ('cumbre', 'publico', 'sendero'):          # el escenario se arma solo la primera vez
    if not os.path.exists(os.path.join(os.environ['SALIDA'], n_ + '.glb')): os.makedirs(os.environ['SALIDA'], exist_ok=True); getattr(MT, n_)(os.path.join(os.environ['SALIDA'], n_ + '.glb'))
NIVEL, TITULO = 'Nv 19', 'OSO FORZUDO'; TAU = 2*math.pi; ES = 1.22; CEN = V(0, .42*ES, 0); Y_ = V(0, 1, 0); TI = .19          # ES: el muñeco, un poco más grande que con los mobs chicos; TI: a qué altura queda tirado


# ------------------------------------------------------------------------------ cómo actúan los muñecos
def lim_(t, a, b): return min(1.0, max(0.0, (t - a)/(b - a)))
def arco(a, b, u, alto): a, b = np.asarray(a, float), np.asarray(b, float); return a*(1 - u) + b*u + V(0, 4*alto*u*(1 - u), 0)
def rota(eje, g): return eje_giro(uni(np.asarray(eje, float)), math.radians(g))
def M4(R, p): M = np.eye(4); M[:3, :3] = R; M[:3, 3] = p; return M
def lugar_m(c, R=np.eye(3), s=(1, 1, 1)):
    M = np.eye(4); M[:3, :3] = R @ np.diag(np.asarray(s, float)); M[:3, 3] = np.asarray(c, float) - M[:3, :3] @ CEN; return M
def cara_a(x, z): return ry(math.atan2(-x, -z))          # mirando al oso
R0 = cara_a(0, 1)
def vuela(t, t0, T, a, b, alto, eje, g, R0=R0, rebote=.22):
    """Sale volando de a, da vueltas y queda tirado en b (g termina acostado: 80 de más), con dos rebotes."""
    u = min(1, max(0, (t - t0)/T)); c = arco(a, b, u, alto); q = g*u; w = t - t0 - T
    if w > 0: c = c + V(0, rebote*abs(math.sin(math.pi*w/.26))*math.exp(-6*w), 0); q = g + 7*math.exp(-6*w)*math.sin(TAU*3*w)
    return lugar_m(c, rota(eje, q) @ R0)
def aplastado(t, t0, t1, c, R=R0, k=.12, ancho=None):
    h = K(t, (t0 - .02, 1), (t0 + .02, k), (t1, k), (t1 + .10, 1.35, 'd'), (t1 + .20, .82), (t1 + .30, 1.08), (t1 + .40, 1)); y = .30*math.sin(math.pi*min(1, max(0, (t - t1)/.26)))*(t > t1); w = 1/math.sqrt(h) if ancho is None else 1 + (ancho - 1)*(1 - h)/(1 - k); M = np.eye(4); M[:3, :3] = R @ np.diag([w, h, w]); M[:3, 3] = V(c[0], y + .005, c[2]); return M
D = lambda x, z, golpes=(), **k: dict(p=(x, z), golpes=list(golpes) if not callable(golpes) else golpes, **k)
def pie_(z, g=0.0, lado=0.0, x=0.0, y=0.0, yaw=0.0): return M4(rota((1, 0, 0), g) @ rz(math.radians(lado)) @ ry(math.radians(yaw)) @ R0, V(x, y, z))
def tirado(x, z, yaw, g=84): return lambda s, t: lugar_m(V(x, TI, z), ry(math.radians(yaw)) @ rota((1, 0, 0), g))
def tiembla_(t, f=13, a=2.0): return a*math.sin(TAU*f*t)
def sac(t, H, F, ap=6.0, f=3.0): return sum(q*math.exp(-ap*(t - h))*math.sin(TAU*f*(t - h) + .5) for h, q in zip(H, F) if t >= h)
def mudo(t0, z, x=0.0, a=2.0): return lambda t: pie_(z, 9*suave((t - t0)/.2)*(t > t0), tiembla_(t, 13, a)*(t > t0), x)

def palmeado(s, t):
    H = GOLPES['Palmadas']; z = 1.44 + sum(.055*suave((t - h)/.10) for h in H[:6]); return pie_(z, sac(t, H[:6], [26]*6), sac(t, H[:6], [12, -12]*3)) if t < H[6] else vuela(t, H[6], .78, V(0, CEN[1], z), V(.25, TI, 4.0), .75, (1, 0, -.2), 440)
def atropellado(s, t): h = GOLPES['Embestida'][0]; return mudo(.9, ZE + .86)(t) if t < h - .02 else vuela(t, h - .02, .95, V(0, CEN[1], ZE + .9), V(-.55, TI, 5.6), 1.5, (1, .3, .2), 800)
def panqueque(s, t): h = GOLPES['Panzazo'][0]; return pie_(1.30, -26*suave((t - .75)/.2), tiembla_(t)*(t > .5)) if t < h - .03 else aplastado(t, h, 3.0, V(0, 0, 1.30), k=.08, ancho=1.75)
def espantado(s, t):
    h = GOLPES['Enganagatos'][0]
    if t < h: return pie_(1.46, -8*suave((t - .4)/.2))
    u = 1 - (1 - lim_(t, h, h + .9))**2.4; w = max(0, t - h - .95); return pie_(1.46 + 1.75*u, 24*(1 - u) + 11*math.exp(-3*w)*math.sin(TAU*2*w) + (86*suave((t - 2.0)/.24)), 0, 0, .03*abs(math.sin(TAU*6*t))*(1 - u), 900*u)
def revoleado(s, t):
    """La llave: va agarrado entre las dos manos, se estira con la vuelta y sale despedido."""
    ga, su, _ = GOLPES['Llave']
    if t < ga: return pie_(1.24, 8*suave((t - .4)/.2), tiembla_(t)*(t > .45))
    if t < su:
        a, b = s.pieza_en('ManoD', t)[:3, 3], s.pieza_en('ManoI', t)[:3, 3]; m = (a + b)/2; d = uni(V(m[0], 0, m[2])); q = suave(lim_(t, .98, 1.45)); R = lleva_(d, q); return M4(R, m + d*(.20 + .10*q) + V(0, .06, 0) - R @ V(0, .52*ES, 0))
    p = revoleado(s, su - 1/60)[:3, 3]; return vuela(t, su, .95, p + V(0, .45, .2), V(.5, TI, 5.7), 1.25, (1, .4, .2), 1160)
def lleva_(d, q): return rota(np.cross(Y_, d), -64*q) @ ry(math.atan2(-d[0], -d[2]))
def volcado(s, t):
    h, h2 = GOLPES['Losa']
    if t < .94: return mudo(.55, 1.34)(t)
    if t < h: u = K(t, (.94, 0), (h, 1, 'a')); return M4(rota((1, 0, 0), 74*u*.8) @ R0, V(0, .02 + .50*u, 1.34 + .12*u))
    return vuela(t, h, 1.05, V(0, .95, 1.55), V(-.25, TI, 4.35), 2.0, (1, .2, .1), 1160)
def apedreado(s, t): h = GOLPES['Roca'][0]; return pie_(ZR + .12, -14*suave((t - 1.0)/.3), tiembla_(t)*(t > 1.1)) if t < h - .03 else vuela(t, h - .03, .85, V(0, CEN[1], ZR + .1), V(.95, TI, 4.75), 1.05, (1, .2, -.5), 800)
def martillado(s, t): h = GOLPES['Montanazo'][0]; return pie_(ZM, -20*suave((t - 1.2)/.3), tiembla_(t, 14, 2.6)*(t > 1.25)) if t < h - .05 else aplastado(t, h - .02, 3.06, V(0, 0, ZM), k=.07, ancho=1.9)
def asustado(s, t):
    H = GOLPES['Rabieta']
    if t < 2.24: return 'nada'
    if t < H[0] + .10: return pie_(1.45 + .25*suave((t - 2.0)/.3), 10*suave((t - 2.0)/.2), tiembla_(t, 15, 3))
    if t < H[1] + .16: u = lim_(t, H[0] + .10, H[0] + .46); return lugar_m(arco(V(0, CEN[1], 1.70), V(.10, CEN[1], 2.05), u, .45), rota((1, 0, 0), 360*u) @ R0) if u < 1 else pie_(2.05, 6, tiembla_(t, 15, 3), .10)
    if t < H[2] + .22: u = lim_(t, H[1] + .16, H[1] + .56); return lugar_m(arco(V(.10, CEN[1], 2.05), V(-.05, CEN[1], 2.65), u, .70), rota((1, .2, 0), 360*u) @ R0) if u < 1 else pie_(2.65, 8, tiembla_(t, 15, 3), -.05)
    return vuela(t, H[2] + .22, 1.05, V(-.05, CEN[1], 2.65), V(.5, TI, 5.9), 1.7, (1, .3, .2), 1160)
def pinchado(s, t):
    H = GOLPES['Pisoton']; P = [(H[1], 1.42), (H[2] + .22, 1.95), (H[4] + .24, 2.55), (H[5] + .52, 3.9)]
    if t < P[0][0]: return mudo(.7, 1.42)(t)
    for (a, z0), (b, z1), al in zip(P[:-1], P[1:], (.55, .70, .60)):
        if t < b: u = lim_(t, a, b); return lugar_m(arco(V(0, CEN[1] + .25*(a > P[0][0]), z0), V(0, CEN[1] + .25*(b < P[3][0]), z1), u, al), rota((1, .1, 0), 360*u) @ R0)
    return lugar_m(V(0, TI + .16*abs(math.sin(math.pi*(t - P[3][0])/.26))*math.exp(-6*(t - P[3][0])), 3.9), rota((1, 0, 0), 84) @ R0)
def rodado(x, L):
    """La bola se lo traga y se lo lleva girando; cuando revienta, sale."""
    def f(s, t):
        T1 = 1.05; zB = lambda q: .84 + 3.3*lim_(q, L, L + T1)**1.25; rB = lambda q: .46*(.42 + .62*lim_(q, L, L + T1)); z0 = 2.22
        if zB(t) + rB(t) < z0 - .10: return pie_(z0, 8*suave((t - L)/.2)*(t > L), tiembla_(t)*(t > L), x)
        tq = next(q/120 for q in range(int(L*120), 600) if zB(q/120) + rB(q/120) >= z0 - .10)
        if t < L + T1: a = (zB(t) - zB(tq))/rB(t)*.9; r = rB(t); d = V(0, math.cos(a + math.pi/2 - .15), math.sin(a + math.pi/2 - .15)); return lugar_m(V(x, r, zB(t)) + d*(r + .02), rota((1, 0, 0), math.degrees(a) + 8) @ R0)
        return vuela(t, L + T1, .70, V(x, .6, 4.2), V(x*1.25, TI, 5.5), 1.0, (1, .2, .2), 440)
    return f
def salado(s, t): H = GOLPES['Sal']; return pie_(ZS, sac(t, H, [16, -14, 15, -16, 14, -15]) + 86*K(t, (2.62, 0), (2.92, 1, 'a')), sac(t, H, [-14, 16, -15, 13, -16, 14]), .02, 0, 14*suave((t - .9)/.3)*(t < 1.5))
def aplaudido(s, t):
    """Queda como estampilla entre las dos manos y después cae flotando, como una hoja."""
    h = GOLPES['Aplauso'][0]
    if t < h - .06: return pie_(ZA, 0, tiembla_(t)*(t > .9), 0, 0, 40*math.sin(TAU*1.1*(t - .6))*(.6 < t < 1.6))
    k = K(t, (h - .06, 1), (h, .10), (2.95, .10), (3.06, 1.3, 'd'), (3.18, .9), (3.3, 1)); w = 1 + .32*(1 - k)/.9; f = lim_(t, h + .55, 2.90); y = CEN[1] + .22*(1 - f)*(t > h - .04) - (CEN[1] - .10)*f; ba = 62*math.sin(TAU*1.5*(t - h - .55))*(1 - f)*(t > h + .55); g = 90*suave(lim_(t, h + .7, 2.85)); R = rz(math.radians(ba + g)) @ R0
    if t > 2.95: return lugar_m(V(.05, .10 + CEN[1]*0 + .30*math.sin(math.pi*lim_(t, 2.95, 3.25)) + (TI - .10), ZA), rz(math.radians(90)) @ R0, (k, 1, 1))
    return lugar_m(V(.16*math.sin(TAU*1.5*(t - h - .55) + 1)*f*(1 - f)*2, y, ZA), R, (k, w, w))
def escarchado(s, t):
    H = GOLPES['Ventisca']; z = 1.95 + 1.15*suave(lim_(t, H[0], H[5] + .2)); return ('nada' if t < 2.70 else pie_(1.95)) if t < H[0] else pie_(z, 16*lim_(t, H[0], H[0] + .1)*(1 - lim_(t, H[5], H[5] + .2)) + sac(t, H, [12]*6) + 86*K(t, (4.25, 0), (4.6, 1, 'a')), tiembla_(t, 16, 4)*(t < H[5] + .3) + 5*math.sin(TAU*1.4*t)*(H[5] + .3 < t < 4.3), .06*math.sin(t*9)*(t < H[5]))
def torneado(s, t):
    H = GOLPES['Abanicazo']; z = lambda q: .95 + 2.9*lim_(q, H[1], H[1] + 1.15)**1.1; t0 = H[1] + .42; t1 = H[1] + 1.12
    if t < H[0]: return pie_(2.10, 0, 0, 0)
    if t < t0: return pie_(2.10 + .12*sum(math.exp(-3*(t - h)) for h in H[:1]), sac(t, H[:1], [20]) + 12*lim_(t, H[1], t0), tiembla_(t)*(t > H[1]))
    if t < t1: u = lim_(t, t0, t1); a = TAU*2.6*u + math.pi; r = .20 + .42*u; return lugar_m(V(math.sin(a)*r, CEN[1] + 1.25*u, z(t) + math.cos(a)*r), ry(TAU*3.4*u) @ rota((0, 0, 1), 55*u) @ R0)
    p = torneado(s, t1 - 1e-3); q = p[:3, 3] + p[:3, :3] @ CEN; return vuela(t, t1, .72, q, V(-.9, TI, 5.6), .35, (1, .3, .4), 440)
def auroreado(s, t):
    H = GOLPES['Aurora']; z = 1.52 + sum(.05*suave((t - h)/.10) for h in H[:7]); return pie_(z, sac(t, H[:7], [20]*7) + 10*lim_(t, .9, 1.2)*(t < H[0]), sac(t, H[:7], [16, -16]*4) + tiembla_(t)*(1.0 < t < H[0])) if t < H[7] else vuela(t, H[7], 1.0, V(0, CEN[1], z), V(.35, TI, 5.7), 1.35, (1, .4, .2), 1160)
def estrellado(s, t): h = GOLPES['Osa_Mayor'][0]; return pie_(ZO, -24*suave((t - .9)/.5), 2*math.sin(TAU*.6*t), 0, 0, 0) if t < h - .04 else aplastado(t, h - .02, 4.62, V(0, 0, ZO), k=.07, ancho=1.85)


# ------------------------------------------------------------------------------ guion
FI, MA, RA, RI = ('FÍSICO', (226, 82, 58)), ('MÁGICO', (96, 112, 236)), ('RABIETA', (236, 120, 30)), None
H_ = GOLPES; no_ = lambda a, b, c, d, q=1.0: (lambda t: q*suave(lim_(t, a, b))*(1 - suave(lim_(t, c, d))))
ESCENAS = [
    E('Tonelada, campeón de los Picos del Aullido. Arriba, Gramo, su entrenador', 'Idle_loop', 5.2, C(0, -24, 3, 3.5, -.42, 1.28, -.10), C(1.4, -22, 4, 4.3, -.62, 1.14, -.16), C(5.2, -16, 6, 6.6, -1.0, .96, -.16), titulo=True, ini=.5, tipo=RI),
    E('Hace pesas con una montaña. Gramo, con una piedrita', 'Pesas', 7.2, C(0, -22, 5, 6.0, 0, 1.06, 0), C(1.0, -22, 5, 6.7, .05, 1.20, 0), C(3.4, -22, 5, 6.5, 0, 1.12, .05), C(3.9, -30, 7, 3.6, -.30, .40, .30), C(5.0, -32, 7, 3.0, -.45, .26, .40), C(5.7, -30, 7, 3.4, -.40, .36, .35), C(6.3, -22, 5, 6.0, 0, 1.10, 0), C(7.2, -20, 5, 6.0, 0, 1.04, 0), tipo=RI),
    E('Hora del té (no mide su fuerza)', 'Te', 5.8, C(0, -20, 5, 5.2, 0, 1.06, 0), C(1.1, -18, 4, 3.3, .05, 1.20, .15), C(2.9, -18, 4, 3.0, .04, 1.18, .18), C(3.5, -18, 4, 3.3, .02, 1.20, .15), C(4.4, -16, 4, 4.2, 0, 1.14, .05), C(5.8, -16, 4, 4.0, 0, 1.18, .05), tiembla=[(3.07, .010)], tipo=RI),
    E('Pisotón y nieve de la suerte', 'Ritual', 6.4, C(0, -18, 5, 5.4, 0, 1.00, 0), C(1.7, -20, 5, 5.8, -.05, .98, 0), C(2.9, -20, 7, 6.1, -.05, .90, 0), C(4.0, -20, 4, 5.8, 0, 1.10, 0), C(4.9, -18, 4, 3.2, .02, 1.46, .05), C(6.4, -18, 4, 3.6, 0, 1.36, .05), tiembla=[(.96, .005), (1.36, .005), (2.88, .034)], tipo=RI),
    E('Se ríe, y Gramo aprovecha', 'Trampolin', 5.0, C(0, -26, 5, 5.0, 0, 1.06, 0), C(1.0, -28, 5, 4.9, 0, 1.10, .05), C(3.0, -26, 5, 5.0, 0, 1.24, .05), C(5.0, -20, 4, 4.4, 0, 1.14, 0), tipo=RI),
    E('Siesta con respaldo', 'Duerme_loop', 3.4, C(0, -30, 7, 5.6, 0, .74, .05), C(3.4, -20, 6, 4.4, 0, .78, .10), tipo=RI),
    E('Pasea con la montaña puesta', 'Caminar_loop', 2.8, C(0, -58, 5, 6.4, 0, .98, 0), C(2.8, -36, 5, 5.8, 0, 1.00, 0), vel=PC.AVANCE['Caminar_loop'], tiembla=[(.72, .010), (1.42, .010), (2.12, .010)], tipo=RI, fondo='sendero'),
    E('Y a la carga, en cuatro patas', 'Correr_loop', 2.1, C(0, -66, 6, 6.6, 0, .80, .05), C(2.1, -38, 6, 5.8, 0, .84, .05), vel=PC.AVANCE['Correr_loop'], tiembla=[(.05 + .35*k, .008) for k in range(6)], tipo=RI, fondo='sendero'),
    E('¡Te vio! Se saca el peso de encima', 'Te_vio', 5.0, C(0, -20, 4, 4.0, .02, 1.26, .05), C(.55, -18, 4, 3.7, .02, 1.28, .05), C(1.4, -30, 7, 6.6, 0, .92, -.10), C(1.9, -36, 10, 6.8, 0, .80, -.20), C(3.3, -38, 12, 6.4, 0, .80, -.20), C(3.8, -24, 5, 5.6, 0, 1.0, 0), C(5.0, -28, 5, 5.4, 0, .98, 0), tiembla=[(1.62, .050), (3.12, .016), (4.46, .014)], tipo=RI),
    E('¿Y? Ven, ven', 'Burla', 2.8, C(0, -28, 5, 5.2, 0, .98, 0), C(1.2, -24, 4, 4.4, 0, 1.06, .05), C(2.8, -22, 4, 4.2, 0, 1.08, .05), tiembla=[(.42, .007), (.74, .007)], tipo=RI),
    E('Lluvia de palmadas', 'Palmadas', 2.7, C(0, -46, 7, 6.6, 0, .84, .60), C(.9, -52, 7, 6.1, 0, .84, .80), C(1.6, -52, 7, 6.2, 0, .84, .85), C(1.95, -52, 8, 7.4, 0, .84, 1.35, 'd'), C(2.7, -42, 6, 6.6, 0, .90, .60), munecos=[D(0, 1.44, mueve=palmeado)], tiembla=[(h, .008) for h in H_['Palmadas'][:6]] + [(H_['Palmadas'][6], .030)], tipo=FI),
    E('Embestida', 'Embestida', 3.4, C(0, -44, 6, 6.8, 0, .76, .80), C(.8, -42, 5, 6.2, 0, .74, .80), C(1.14, -42, 5, 6.0, 0, .76, .80), C(1.5, -54, 7, 8.2, 0, .82, 2.1, 'd'), C(2.2, -50, 7, 8.0, 0, .84, 2.0), C(3.4, -40, 6, 6.6, 0, .92, .50), munecos=[D(0, ZE + .86, mueve=atropellado)], tiembla=[(1.18, .012), (H_['Embestida'][0], .046)], tipo=FI),
    E('Panzazo', 'Panzazo', 3.5, C(0, -46, 7, 6.8, 0, .88, .70), C(.7, -46, 5, 7.6, 0, 1.24, .80), C(1.1, -46, 5, 7.6, 0, 1.26, .90), C(1.36, -50, 10, 6.6, 0, .60, 1.05, 'd'), C(2.3, -48, 10, 6.4, 0, .60, 1.00), C(2.9, -44, 8, 6.8, 0, .86, .60), C(3.5, -42, 8, 6.6, 0, .82, .70), munecos=[D(0, 1.30, mueve=panqueque)], tiembla=[(H_['Panzazo'][0], .070), (H_['Panzazo'][1], .024)], tipo=FI),
    E('El engañagatos', 'Enganagatos', 2.5, C(0, -44, 6, 5.8, 0, .92, .55), C(.8, -46, 6, 5.4, 0, .92, .70), C(1.1, -50, 7, 6.6, 0, .88, 1.10, 'd'), C(1.7, -40, 6, 5.8, 0, .92, .70), C(2.5, -30, 5, 5.0, 0, 1.00, .15), munecos=[D(0, 1.46, mueve=espantado)], tiembla=[(H_['Enganagatos'][0], .022)], tipo=FI),
    E('Llave, y a volar', 'Llave', 4.0, C(0, -44, 7, 6.6, 0, .84, .60), C(.9, -46, 7, 6.2, 0, .82, .60), C(1.3, -44, 13, 7.6, 0, .74, .30), C(1.85, -46, 13, 7.6, 0, .78, .50), C(2.2, -50, 8, 8.0, 0, .90, 1.5, 'd'), C(2.8, -30, 5, 5.2, 0, 1.06, .10), C(4.0, -26, 5, 5.0, 0, 1.04, .05), munecos=[D(0, 1.24, mueve=revoleado)], tiembla=[(H_['Llave'][0], .012), (H_['Llave'][1], .024)], tipo=FI),
    E('Da vuelta el piso', 'Losa', 3.6, C(0, -46, 8, 6.6, 0, .74, .70), C(.95, -48, 8, 6.4, 0, .74, .85), C(1.2, -50, 8, 8.0, 0, 1.10, 1.4, 'd'), C(1.7, -50, 9, 8.2, 0, .96, 1.7), C(2.4, -46, 8, 7.6, 0, .84, 1.4), C(3.6, -38, 7, 6.6, 0, .86, .70), munecos=[D(0, 1.34, mueve=volcado)], tiembla=[(.58, .010), (.96, .020), (H_['Losa'][0], .018), (H_['Losa'][1], .048)], tipo=FI),
    E('Roca de hielo (y la piedrita de Gramo)', 'Roca', 3.9, C(0, -42, 6, 6.8, 0, .96, .60), C(1.0, -42, 4, 7.6, 0, 1.24, .90), C(1.75, -42, 4, 7.8, 0, 1.24, 1.1), C(2.22, -50, 7, 8.0, 0, .84, 1.7, 'd'), C(2.6, -46, 7, 7.4, 0, .86, 1.4), C(3.0, -34, 7, 5.6, 0, 1.04, .35), C(3.9, -32, 8, 4.9, 0, .92, .40), munecos=[D(0, ZR + .12, mueve=apedreado)], tiembla=[(.56, .020), (H_['Roca'][0], .050)], tipo=FI),
    E('El montañazo', 'Montanazo', 4.6, C(0, -38, 7, 6.8, 0, .92, .30), C(.8, -40, 8, 6.8, 0, .96, .20), C(1.35, -42, 3, 8.4, 0, 1.40, .50), C(1.72, -42, 3, 8.4, 0, 1.38, .60), C(1.98, -48, 8, 8.0, 0, .94, 1.0, 'd'), C(2.8, -46, 8, 7.8, 0, .96, .95), C(3.3, -40, 5, 8.4, 0, 1.30, .40), C(4.6, -30, 6, 6.2, 0, 1.0, .10), munecos=[D(0, ZM, mueve=martillado)], tiembla=[(.92, .016), (H_['Montanazo'][0], .100), (3.66, .022)], tipo=FI),
    E('¡CON GRAMO NO!', 'Rabieta', 6.0, C(0, -26, 5, 4.6, .05, 1.20, .10), C(.5, -22, 6, 2.9, .10, 1.14, .25), C(1.6, -20, 5, 2.7, .08, 1.18, .25), C(1.95, -22, 4, 3.2, .02, 1.28, .10), C(2.18, -26, 4, 4.4, 0, 1.16, .10, 'd'), C(2.5, -40, 9, 8.0, 0, .84, .60, 'd'), C(3.6, -44, 11, 9.4, 0, .80, 1.1), C(4.3, -40, 9, 8.6, 0, .86, .90), C(4.8, -24, 5, 4.2, 0, 1.24, .05), C(6.0, -22, 5, 4.0, 0, 1.26, .05), munecos=[D(0, 1.45, mueve=asustado)], tiembla=[(H_['Rabieta'][0], .046), (H_['Rabieta'][1], .062), (H_['Rabieta'][2], .085)], tipo=RA),
    E('Pisotón de hielo', 'Pisoton', 3.2, C(0, -40, 8, 6.8, 0, .86, .60), C(1.0, -40, 8, 6.8, 0, .86, .70), C(1.3, -46, 11, 8.0, 0, .80, 1.4, 'd'), C(2.2, -46, 11, 8.2, 0, .80, 1.5), C(3.2, -38, 8, 7.2, 0, .86, .80), munecos=[D(0, 1.42, mueve=pinchado)], tiembla=[(H_['Pisoton'][0], .044)] + [(h, .010) for h in H_['Pisoton'][1:]], tipo=MA),
    E('Avalancha', 'Avalancha', 4.2, C(0, -34, 8, 6.4, 0, .82, .60), C(.9, -36, 9, 6.8, 0, .78, .90), C(1.6, -42, 12, 9.0, 0, .74, 1.7), C(2.6, -42, 13, 9.8, 0, .80, 2.1), C(3.2, -34, 9, 7.4, 0, .90, .90), C(4.2, -28, 6, 5.6, 0, 1.0, .15), munecos=[D(0, 2.22, mueve=rodado(0.0, .96)), D(XL, 2.22, mueve=rodado(XL, 1.66)), D(-XL, 2.22, mueve=rodado(-XL, 1.66))], tiembla=[(h, .014) for h in H_['Avalancha']] + [(2.02, .030), (2.72, .040)], tipo=MA),
    E('La sal de la suerte', 'Sal', 3.6, C(0, -32, 6, 5.4, 0, 1.0, .20), C(.8, -34, 5, 5.8, 0, 1.08, .30), C(1.3, -40, 6, 7.4, 0, 1.10, .85), C(2.3, -44, 9, 7.0, 0, .84, 1.0), C(3.0, -30, 5, 4.8, .02, 1.10, .20), C(3.6, -28, 5, 4.7, 0, 1.08, .15), munecos=[D(0, ZS, mueve=salado)], tiembla=[(h, .010) for h in H_['Sal']], tipo=MA),
    E('El aplauso de la montaña', 'Aplauso', 3.6, C(0, -36, 7, 6.6, 0, .92, .50), C(.9, -36, 7, 7.6, 0, .92, .90), C(1.7, -36, 7, 7.4, 0, .92, .90), C(1.95, -40, 8, 8.0, 0, .92, 1.0, 'd'), C(3.6, -34, 8, 6.8, 0, .80, .80), munecos=[D(0, ZA, mueve=aplaudido)], tiembla=[(.48, .018), (H_['Aplauso'][0], .062), (2.4, .012)], tipo=MA),
    E('Cerebro congelado', 'Ventisca', 5.2, C(0, -28, 5, 5.4, 0, 1.04, .20), C(.9, -26, 5, 4.6, 0, 1.12, .20), C(1.8, -24, 4, 4.0, 0, 1.18, .15), C(2.6, -26, 4, 4.0, 0, 1.20, .15), C(2.9, -46, 7, 7.6, 0, .84, 1.2, 'd'), C(3.9, -48, 7, 7.8, 0, .84, 1.3), C(4.4, -34, 6, 6.0, 0, .96, .50), C(5.2, -28, 5, 5.4, 0, 1.0, .20), munecos=[D(0, 1.95, mueve=escarchado)], tiembla=[(h, .010) for h in H_['Ventisca']], tipo=MA),
    E('Abanicazo', 'Abanicazo', 3.8, C(0, -34, 4, 6.4, 0, 1.18, .20), C(.7, -36, 5, 6.8, 0, 1.12, .40), C(1.3, -42, 6, 7.2, 0, .96, .80), C(2.0, -46, 7, 8.6, 0, 1.0, 1.6, 'd'), C(2.8, -46, 7, 9.0, 0, 1.06, 2.0), C(3.8, -30, 5, 6.0, 0, 1.08, .25), munecos=[D(0, 2.10, mueve=torneado)], tiembla=[(H_['Abanicazo'][0], .012), (H_['Abanicazo'][1], .028)], tipo=MA),
    E('Ocho brazos de aurora', 'Aurora', 4.4, C(0, -26, 5, 5.0, 0, 1.08, .10), C(.8, -26, 4, 6.0, 0, 1.12, .10), C(1.4, -30, 4, 6.8, 0, 1.06, .30), C(1.8, -46, 6, 7.0, 0, .96, .80, 'd'), C(2.7, -50, 6, 6.8, 0, .96, .90), C(3.0, -50, 7, 8.6, 0, .98, 1.7, 'd'), C(4.4, -32, 5, 6.2, 0, 1.0, .20), munecos=[D(0, 1.52, mueve=auroreado)], tiembla=[(h, .009) for h in H_['Aurora'][:7]] + [(H_['Aurora'][7], .044)], noche=no_(.35, 1.05, 3.5, 4.2), tipo=MA),
    E('La Osa Mayor', 'Osa_Mayor', 5.4, C(0, -20, 3, 6.4, 0, 1.24, 0), C(.7, -18, 2, 8.6, 0, 1.52, 0), C(2.7, -18, 2, 8.8, 0, 1.54, 0), C(3.4, -30, 3, 9.6, 0, 1.50, .60), C(3.76, -42, 9, 9.0, 0, .92, 1.1, 'd'), C(4.5, -38, 8, 7.8, 0, .90, .90), C(5.4, -30, 6, 6.2, 0, .98, .30), munecos=[D(0, ZO, mueve=estrellado)], tiembla=[(H_['Osa_Mayor'][0], .090)], noche=no_(.15, .75, 4.3, 5.2), tipo=MA),
    E('Si le pegan muy fuerte, se cae sentado', 'Golpe_fuerte', 3.0, C(0, -32, 5, 5.6, 0, .98, 0), C(.7, -30, 5, 6.4, 0, 1.06, -.10), C(1.5, -26, 6, 5.0, 0, .92, -.10), C(3.0, -26, 5, 5.2, 0, .96, 0), tiembla=[(0.0, .030), (.68, .050)], tipo=RI),
    E('Si gana, el campeón es otro', 'Celebra', 6.0, C(0, -22, 5, 5.4, 0, 1.06, 0), C(1.8, -20, 4, 4.0, .06, 1.24, .15), C(2.5, -18, 2, 5.0, .06, 1.34, .10), C(3.9, -16, 2, 4.4, .08, 1.42, .10), C(4.5, -20, 6, 5.6, 0, 1.0, .10), C(6.0, -20, 5, 5.2, 0, 1.04, 0), munecos=[D(1.45, -.25, mueve=tirado(1.45, -.25, 60)), D(-1.5, -.45, mueve=tirado(-1.5, -.45, -70))], tipo=RI),
    E('Se le pasó: a buscar la montaña', 'Se_calma', 4.2, C(0, -34, 7, 6.2, 0, .96, -.10), C(1.2, -38, 9, 6.0, 0, .80, -.20), C(2.0, -34, 4, 8.0, 0, 1.40, -.10), C(2.9, -28, 4, 7.4, 0, 1.30, 0), C(4.2, -22, 5, 5.8, 0, 1.08, 0), tiembla=[(1.70, .028), (3.14, .012)], tipo=RI),
    E('Y cuando cae el más fuerte...', 'Muerte', 13.0, C(0, -26, 5, 5.6, 0, 1.0, 0), C(1.2, -26, 5, 5.8, 0, .96, 0), C(1.8, -26, 7, 6.2, -.05, .60, 0), C(2.4, -26, 6, 4.6, -.30, .44, .10), C(3.0, -24, 5, 3.0, -.85, .30, -.20), C(4.5, -24, 5, 2.6, -.85, .26, -.20), C(5.0, -24, 5, 3.2, -.10, .34, .20), C(6.2, -23, 4, 2.8, -.05, .32, .15), C(7.4, -23, 4, 3.6, 0, .42, .05), C(8.6, -23, 4, 5.4, .05, .62, 0), C(9.8, -23, 4, 5.4, .05, .62, 0), C(11.4, -22, 3, 2.5, .02, .28, .20), C(13.0, -22, 3, 2.2, .02, .27, .22), tiembla=[(0.0, .022), (1.72, .075), (3.10, .003), (3.42, .003), (3.78, .003), (5.54, .012)], apaga=.9, tipo=RI),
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
def velo_de(n): return next((v for k, v in VELOS.items() if n.startswith(k)), None)
def luces(g, noche=0.0):
    """Atardecer: la clave blanca y tibia de este lado, el sol naranja por detrás, y las sombras lavanda de la nieve. noche: 0 a 1."""
    a = taller(g, 40, 42, False); m = lambda h, q: hx(h)*(1 - noche) + hx(q)*noche; a['clave'] = (a['clave'][0], m('fff1de', 'a9bcff')*(1.66 - .74*noche)); a['relleno'] = (a['relleno'][0], m('9ea4ff', '5ee0c0')*(.34 + .06*noche)); a['contraluz'] = (dire(MT.SOL[0], 20), m('ff9a5c', '7a8cff')*(1.20 - .3*noche)); a['amb'] = (m('b4a4e0', '5a62b0')*.56, m('a0708c', '2c3060')*.36); a['borde'] = m('ffc49a', '9ad8ff')*.24
    k = np.array([.02, .015, .03]); a['piso'] = dict(a['piso'], piedra=k, junta=k, oro=k, reflejo=0.0, niebla=500.0); return a
_cielos = {}
def cielo(noche=0.0):
    k = round(noche*16)/16
    if k not in _cielos: _cielos[k] = MT.cielo(k)
    return _cielos[k]
def salto(t, T, f):
    """Cuánto saltan los monos de nieve: cada temblor los levanta, a cada uno un poco distinto."""
    y = 0.0
    for a, am in T:
        q = t - a - .03 - .05*(f % 3); d = .34 + .05*(f % 4); h = min(.55, am*7.5)*(.75 + .35*((f*5) % 7)/6)
        if 0 < q < d: y = max(y, 4*h*(q/d)*(1 - q/d))
        elif d <= q < d + .16: y = max(y, h*.22*math.sin(math.pi*(q - d)/.16))
    return y

class Rodaje(AV.Rodaje):
    limpio = False          # sin rótulos (para la lámina)
    ss = 2
    def __init__(s, i):
        AV.GLB = os.environ['ARDILLA']; super().__init__(i); s.R = rotulo(s.e); s.nom = {n['name']: k for k, n in enumerate(s.a.nodos)}; s.vel = {n: v for n in s.nom for v in [velo_de(n)] if v}
        T = Image.new('RGBA', (1100, 74), (242, 238, 252, 0)); d = ImageDraw.Draw(T); f = letra(48, 900); k = dict(stroke_width=4, stroke_fill=(30, 20, 44, 255)); d.text((6, 6), NIVEL, font=f, fill=(*ORO, 255), **k); d.text((6 + d.textlength(NIVEL, font=f) + 26, 6), TITULO, font=f, fill=(*CLARO, 255), **k); s.T = np.array(T); s.st = Estudio(W, H, ss=s.ss, R=3072)
        s.fondo = s.e.get('fondo', 'cumbre'); a = Escena(os.path.join(os.environ['SALIDA'], s.fondo + '.glb')); s.casa = s.st.triangulos(a, a.pose('Quieto', 0), **LUZ_JUEGO); s.pub = Escena(os.path.join(os.environ['SALIDA'], 'publico.glb')) if s.fondo == 'cumbre' else None
        q = s.e.get('tiembla', []); s.tem = [q] if isinstance(q, tuple) else q
    def pose(s, t):
        t = t + s.e.get('ini', 0); D_ = s.a.duracion(s.e['clip'])
        if s.e['clip'] == 'Muerte' and t > D_: return s.a.componer(s.a.locales('Derrotado_loop', (t - D_) % s.a.duracion('Derrotado_loop')))
        return super().pose(t)
    def pieza_en(s, n, t): return s.pose(t)[s.nom[n]]
    def gente(s, t):
        P = s.pub.locales('Quieto', 0)
        for k, n in enumerate(s.pub.nodos):
            if n['name'].startswith('Mono'): f = int(n['name'][4:]); y = salto(t, s.tem, f); P[k][0] = P[k][0] + V(0, y + .012*abs(math.sin(TAU*(.5*t + .13*f))), 0); P[k][1] = cuat(giro(0, 0, 2.6*math.sin(TAU*(.5*t + .13*f))))
            elif n['name'].startswith('Cabeza'): f = int(n['name'][6:]); P[k][0] = P[k][0] + V(0, .45*salto(t - .06, s.tem, f), 0); P[k][1] = cuat(giro(0, 7*math.sin(TAU*(.21*t + .37*f)), 5*math.sin(TAU*(.33*t + .21*f))))
        return s.st.triangulos(s.pub, s.pub.componer(P), **LUZ_JUEGO)
    def cuadro(s, t):
        e = s.e; P = s.pose(t); vel = [k for k in s.vel if np.linalg.norm(P[s.nom[k]][:3, :3], axis=0).min() > .02]; otros = []; av = s.avance(t); no = float(e['noche'](t)) if e.get('noche') else 0.0
        for q in e.get('munecos', []):
            L = s.m.locales(None, 0); x, z = q['p']; M = q['mueve'](s, t) if q.get('mueve') else None
            if isinstance(M, str): continue
            if M is None: bx, bz = bamboleo(t, q['golpes']); L[s.ix['Palo']][1] = cuat(giro(-min(88, bx), 0, bz)); M = M4(cara_a(x, z), V(x, 0, z))
            M = M @ np.diag([ES, ES, ES, 1.0]); tr = s.st.triangulos(s.m, {k: M @ v for k, v in s.m.componer(L).items()}, **LUZ_JUEGO); otros.append(s.st.sobre_piso(tr))
        c, g = s.cam(t); f = c['foco']; dz = -(av - .5*e['vel']*e['dur']) if e.get('vel') else 0.0; D_ = np.array([0, 0, dz])
        PL_ = [(p + D_, hx('ff9a4c')*(.9 + .06*math.sin(t*7 + k*2)), 1.0, 2.2) for k, p in enumerate(MT.FAROLES[s.fondo])]; ge = s.gente(t) if s.pub else None
        def foto(oc):
            L = [s.st.sobre_piso(s.st.triangulos(s.a, P, ocultar=oc, **LUZ_JUEGO))] + otros; q = [np.full(len(x[0]), .6) for x in L]; casa = (s.casa[0] + D_, *s.casa[1:]) if dz else s.casa
            for x in (casa, ge, cielo(no)):          # el escenario recibe sombras pero no las hace
                if x is not None: L.append(x); q.append(np.full(len(x[0]), -1.0))
            s.st.sin_sombra = np.concatenate(q); return s.st.dibujar(L, camara(**c), fov=26, amb=luces(g, no), luces=PL_, centro=(f[0], .8, max(-.4, min(2.2, f[2]))), radio=4.2 if c['distancia'] > 6.9 else 2.9, vineta=.26, glow=1.0)
        U0 = foto(tuple(vel)).astype(np.float32); U = U0.copy()          # cada velo se suma a la foto sin velos: mezclados uno tras otro, el segundo borraba al primero
        for a in sorted({s.vel[k] for k in vel}): U += (foto(tuple(k for k in vel if s.vel[k] != a)).astype(np.float32) - U0)*a
        U = (U + .5).clip(0, 255).astype(np.uint8)
        if s.limpio: return U
        if e.get('titulo'): s._pega(U, s.T, 32, H - 162, 1.0)
        s._pega(U, s.R, 30, H - 88 if e.get('titulo') else 28, suave((t + .05)/.12)*(1 - suave((t - e['dur'] + .10)/.10)))
        if e.get('apaga') and t > e['dur'] - e['apaga']: U = AV.cv2.convertScaleAbs(U, alpha=max(0.0, 1 - suave((t - e['dur'] + e['apaga'])/(e['apaga'] - .1))))
        return U
AV.Rodaje = Rodaje

def tira(i, ps, sal):
    """Una escena entera en chico, para revisarla."""
    r = Rodaje(i); r.st = Estudio(W//2, H//2, ss=2, R=2048); r.limpio = True; n = int(r.e['dur']*ps); w, h = 480, 270; o = Image.new('RGB', (w*5, h*math.ceil(n/5))); d = ImageDraw.Draw(o)
    for k in range(n): t = (k + .5)/ps; o.paste(Image.fromarray(r.cuadro(t)).resize((w, h), Image.LANCZOS), ((k % 5)*w, (k//5)*h)); d.text(((k % 5)*w + 6, (k//5)*h + 4), f"{r.e['clip']} {t:.2f}", fill='white')
    o.save(sal, quality=86)

if __name__ == '__main__':
    a = sys.argv[1:]
    if a[0] == 'junta':
        import oso_sonido as S; S.junta(a[1])
    elif a[0] == 'tira': tira(int(a[1]), float(a[2]), a[3])
    else:
        sys.argv = [AV.__file__] + a; exec(compile(open(AV.__file__).read().split("if __name__ == '__main__':")[1].replace('\n    ', '\n'), AV.__file__, 'exec'), vars(AV))
