"""Video de la Escorpiona sobreprotectora: sus gracias, sus marchas, los 16 ataques (8 físicos y 8 mágicos), la rabieta por Siete y la muerte.
Los muñecos de práctica actúan: reciben cada golpe, y en tres ataques uno de ellos muestra cómo se esquiva. Lo que ella dice sale en globos, como en el
juego. El escenario es su patio, en la Fortaleza del Huargo.

Uso: prueba <escena> <t,t,..> [salida.jpg] | mirar <salida.jpg> [escenas] | tira <escena> <por segundo> <salida.jpg> | rodar [escenas] | junta <salida.mp4>
     ESCORPIONA=<modelo.glb>  SALIDA=<carpeta>
"""
import math, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault('ARDILLA', os.environ.get('ESCORPIONA', os.path.join(RAIZ, 'arte3d/pruebas/escorpiona/Escorpiona_sobreprotectora.glb'))); os.environ.setdefault('SALIDA', '/tmp/escorpiona_video')
import estudio_piel
import ardilla_video as AV
from ardilla_video import C, E, ks, bamboleo
from lamina_personaje import *
from estudio import hx, dire
from actor import suave, campana
from prismas import *
import escorpiona_patio as MT
import escorpiona_clips as PC
from escorpiona_ataques import GOLPES, K, D as LEJOS, LL, CZ
from escorpiona_efectos import VELOS
for n_ in ('patio', 'patio2', 'ropa', 'adarve'):          # el escenario se arma solo la primera vez
    if not os.path.exists(os.path.join(os.environ['SALIDA'], n_ + '.glb')): os.makedirs(os.environ['SALIDA'], exist_ok=True); getattr(MT, n_)(os.path.join(os.environ['SALIDA'], n_ + '.glb'))
NIVEL, TITULO = 'Nv 18', 'ESCORPIONA SOBREPROTECTORA'; TAU = 2*math.pi; ES = 1.0; CEN = V(0, .42*ES, 0); Y_ = V(0, 1, 0); TI = .165; ZD = LEJOS          # ES: tamaño del muñeco; TI: a qué altura queda tirado; ZD: distancia de pelea


# ------------------------------------------------------------------------------ cómo actúan los muñecos
def lim_(t, a, b): return min(1.0, max(0.0, (t - a)/(b - a)))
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
VERDE = lambda t0, q=.62, T=.25: (lambda t: (rgb('#7fe04a'), q*suave(lim_(t, t0, t0 + T))))          # se va poniendo verde: veneno

def pellizcado(s, t):
    a, b, c = GOLPES['Pinzazos']; z = ZD + .05*suave(lim_(t, a, a + .1)) + .06*suave(lim_(t, b, b + .1))
    if t < c - .02: return pie_(z, sac(t, (a, b), (20, 24)) - 16*suave(lim_(t, c - .35, c - .1)), sac(t, (a, b), (18, -20)) + tiembla_(t)*(t > c - .4))
    if t < c + .12: k = K(t, (c - .02, 1), (c + .02, .34), (c + .12, .42)); return lugar_m(V(0, .55, z), R0, (k, 1.25, 1.1))
    return vuela(t, c + .12, 1.0, V(0, .60, z), V(.35, TI, 3.5), 1.05, (1, .3, .2), 1160)
def aguijoneado(s, t):
    H = GOLPES['Aguijonazos']; k = 1 - sum(q*campana(t, h + .03, .10) for h, q in zip(H, (.30, .36, .55))) + sum(.16*campana(t, h + .17, .09) for h in H); z = ZD + .10*lim_(t, H[0], H[0] + .1) + .10*lim_(t, H[1], H[1] + .1); hi = 1 + .10*lim_(t, H[2] + .2, H[2] + .5)*(1 + .3*math.sin(t*30)); M = pie_(z, sac(t, H, (10, 12, 14)) + 86*K(t, (2.12, 0), (2.36, 1, 'a')), tiembla_(t, 15, 4)*(t > H[2] + .15), .04, 0, 0, max(.3, k)); M[:3, :3] = M[:3, :3]*hi; return M
def agarrado(s, t):
    a = GOLPES['Agarra_y_pican'][0]; P = GOLPES['Agarra_y_pican'][1:]; su = a + 1.0
    if t < a: return pie_(ZD, -10*suave(lim_(t, .3, .6)), tiembla_(t)*(t > .35))
    alza = suave(lim_(t, a + .05, a + .25)); p = V(0, .30 + .16*alza, ZD - .02)
    if t < su: return lugar_m(p + CEN*.0 + V(0, .30, 0), rota((1, 0, 0), -6 + sac(t, P, [9]*6, 10, 6)) @ rz(math.radians(sac(t, P, [14, -14]*3, 9, 5))) @ R0, (.90, 1.06, .95))
    u = lim_(t, su, su + .26); c = arco(p + V(0, .30, 0), V(0, .42, ZD + .22), u, .12)
    if u < 1: return lugar_m(c, R0)
    w = t - su - .26; return pie_(ZD + .22, 9*math.exp(-3*w)*math.sin(TAU*2*w), 10*math.exp(-3*w)*math.sin(TAU*1.4*w), 0, 0, 0, 1 - .45*math.exp(-9*w)*math.cos(TAU*3*w))
def chancleado(s, t):
    a, b = GOLPES['Chancla']
    if t < a: return pie_(ZD, -8*suave(lim_(t, .4, .8)), tiembla_(t)*(t > .6))
    if t < b: u = 1 - (1 - lim_(t, a, b))**1.6; return pie_(ZD + .16*u, 14*math.sin(math.pi*u), 9*math.sin(TAU*3*t), 0, .06*abs(math.sin(TAU*4*t)), 1080*u)
    u = lim_(t, b, b + .34); w = t - b - .34; return pie_(ZD + .16 - .10*u, -84*u**1.6 + (5*math.exp(-8*w)*math.sin(TAU*4*w) if w > 0 else 0), 0, 0, .10*u)
def atropellado(s, t): h = GOLPES['Estampida'][0]; return pie_(ZD + .05, -10*suave(lim_(t, .5, .8)), tiembla_(t)*(t > .3)) if t < h - .03 else vuela(t, h - .03, 1.0, V(0, CEN[1], ZD + .1), V(.40, TI, 5.0), 1.35, (1, .3, .2), 800)
def barrido(x, z, tq, b, alto): return lambda s, t: pie_(z, 0, tiembla_(t)*(t > .3), x) if t < tq else vuela(t, tq, .85, V(x, CEN[1], z), b, alto, (.6, .2, 1), 800)
def bajo_siete(s, t): h = GOLPES['Lanzame_mama'][0]; return pie_(ZD, -22*suave(lim_(t, .95, 1.2)), tiembla_(t)*(t > .8)) if t < h - .03 else aplastado(t, h, 9.0, V(0, 0, ZD), k=.14, ancho=1.55)
def desde_abajo(s, t):
    h = GOLPES['Por_abajo'][0]; mira = 26*math.sin(TAU*.9*(t - .5))*(.5 < t < 1.3)
    if t < h - .02: return pie_(ZD, 12*suave(lim_(t, 1.25, 1.45)), tiembla_(t, 15, 3)*(t > 1.0), 0, .05*abs(math.sin(TAU*7*t))*(t > 1.35), mira)
    return vuela(t, h - .02, 1.20, V(0, CEN[1], ZD), V(.55, TI, 3.7), 1.95, (1, .4, .2), 1160)
def mojado(k): return lambda s, t: (lambda h, p: pie_(p[2], sac(t, (h,), (12,)) + 86*K(t, (h + .78 + .12*k, 0), (h + 1.02 + .12*k, 1, 'a')), tiembla_(t, 14, 4)*(t > h + .15) + tiembla_(t)*(.6 < t < h), p[0], 0, 0, 1 - .45*campana(t, h + .04, .12)))(GOLPES['Lluvia_de_veneno'][k], LL[k])
def se_corre(p, q, t0, t1, luego=1.0):
    """El que sabe: mira la marca, da un salto al costado y queda bailando."""
    def f(s, t):
        c, _ = brinco(t, t0, t1, p, q, .32); w = lim_(t, t1, t1 + .2)*luego; return pie_(c[2], 0, 11*math.sin(TAU*1.8*(t - t1))*w + tiembla_(t)*(t0 - .5 < t < t0), c[0], .07*abs(math.sin(TAU*1.8*(t - t1)))*w, 0, 1 - .25*campana(t, t0 - .03, .08) - .25*campana(t, t1 + .03, .10))
    return f
def dormido(s, t):
    h = GOLPES['Cancion_de_cuna'][0]; fin = h + 1.05
    if t < h: return pie_(ZD, 0, 13*math.sin(TAU*.9*(t - .35))*lim_(t, .4, .9), 0, 0, 0)
    if t < fin: u = suave(lim_(t, h, h + .30)); q = V(0, TI*u + CEN[1]*(1 - u), ZD + .12*u); return lugar_m(q, rota((1, .12, 0), 84*u) @ R0, (1, 1, 1 + .06*math.sin(TAU*1.6*t)*u))
    u = lim_(t, fin, fin + .30); return lugar_m(arco(V(0, TI, ZD + .12), V(0, CEN[1], ZD + .12), u, .35), rota((1, .12, 0), 84*(1 - u)) @ R0) if u < 1 else pie_(ZD + .12, 0, 7*math.exp(-3*(t - fin - .3))*math.sin(TAU*2.4*t), 0, 0, 22*math.sin(TAU*1.6*(t - fin - .3))*math.exp(-1.2*(t - fin - .3)))
def alumbrado(s, t): h = GOLPES['Brillo_de_luna'][0]; return pie_(ZD, -12*suave(lim_(t, .4, .9)), tiembla_(t)*(t > .7)) if t < h else vuela(t, h, .95, V(0, CEN[1], ZD), V(-.55, TI, 4.9), 1.25, (1, .3, .2), 800)
def entre_rayos(s, t):
    a, b = GOLPES['Brillo_de_luna']; q = lambda g: (1.72*math.sin(math.radians(g)), 1.72*math.cos(math.radians(g))); return se_corre(q(22.5), q(45.0), a + .22, b - .14)(s, t)
def enrollado(s, t):
    a = GOLPES['Ovillo'][0]; z = lambda q: ZD - .42 + 2.6*(1 - math.exp(-2.6*(q - a)))*.78; fin = 2.34; r = .45*(1 - .25*suave(lim_(min(t, fin), a, 2.3)))
    if t < a - .02: return pie_(ZD + .12, 14*suave(lim_(t, .86, 1.05)), tiembla_(t)*(t > .5))
    q = min(t, fin); an = (z(q) - z(a))/.45; d = V(0, -math.sin(an), math.cos(an)); c = V(0, r + .02, z(q)) + d*(r + .05)
    if t < fin: return lugar_m(V(c[0], max(.10, c[1]), c[2]), rota((1, 0, 0), math.degrees(an)) @ R0, (1.1, 1.0, .55))
    c = V(0, max(.10, c[1]), c[2]); u = lim_(t, fin, fin + .2); return lugar_m(c*(1 - u) + V(0, TI, z(fin) + .45)*u, rota((1, 0, 0), math.degrees(an) + (math.ceil((math.degrees(an) - 84)/360)*360 + 84 - math.degrees(an))*u) @ R0)
def cosido(s, t):
    H = GOLPES['Punto_cruz']; Zs = [1.36, 1.62, 1.86, 2.02]; xs = [-.12, .16, -.10, 0.0]
    if t < H[3] - .02:
        for i in range(3):
            if t < H[i] + .02: return pie_(Zs[i], 0, tiembla_(t)*(t > .45), xs[i])
            if t < H[i] + .20: c, _ = brinco(t, H[i] + .02, H[i] + .20, (xs[i], Zs[i]), (xs[i + 1], Zs[i + 1]), .32); return pie_(c[2], -8, 0, c[0], c[1])
        return pie_(Zs[3], -18*suave(lim_(t, 1.58, 1.66)), tiembla_(t, 15, 3))
    return aplastado(t, H[3], 2.74, V(0, 0, 2.02), k=.055, ancho=1.75)
def rebotado(s, t):
    a = GOLPES['Todos_adentro'][0]
    if t < .92: z = K(t, (.30, 2.55), (.92, 1.72, 'a')); return pie_(z, -16*lim_(t, .35, .6), 9*math.sin(TAU*4*t)*(t > .35), 0, .07*abs(math.sin(TAU*4*t))*(t > .35))
    if t < a: u = lim_(t, .92, 1.25); w = t - 1.25; return lugar_m(arco(V(0, CEN[1], 1.72), V(0, CEN[1], 2.02), u, .28), rota((1, 0, 0), 360*u) @ R0) if u < 1 else pie_(2.02, 0, 12*math.exp(-3*w)*math.sin(TAU*3*w))
    return vuela(t, a, 1.0, V(0, CEN[1], 2.02), V(.45, TI, 5.0), 1.2, (1, .3, .2), 800)
def estrellado(s, t): H = GOLPES['Siete_colas']; return pie_(ZD + sum(.04*suave(lim_(t, h, h + .08)) for h in H), sac(t, H, [20]*6, 7, 3.4) + 86*K(t, (1.78, 0), (2.04, 1, 'a')), sac(t, H, [17, -17]*3, 7, 3.4) + tiembla_(t)*(.4 < t < H[0]), 0, .05*max(campana(t, h + .05, .07) for h in H))
def clavado(s, t):
    h = GOLPES['Hasta_tres'][0]; N = (.42, .96, 1.50); return pie_(ZD, -26*suave(lim_(t, 1.80, 2.0)), tiembla_(t, 14, 1.0 + .9*sum(t > n for n in N))*(t > .42), 0, sum(.10*campana(t, n + .06, .09) for n in N)) if t < h - .03 else aplastado(t, h - .02, 3.32, V(0, 0, ZD), k=.08, ancho=1.75)
def asustado(s, t):
    H = GOLPES['Rabieta']; z0 = 1.55
    if t < H[0] + .06: return pie_(z0, 8*suave(lim_(t, .3, .6)), tiembla_(t, 15, 2.5)*(t > .3), 0, 0, 30*math.sin(TAU*.8*t)*(t < 1.0))
    if t < H[1] + .10: u = lim_(t, H[0] + .06, H[0] + .42); return lugar_m(arco(V(0, CEN[1], z0), V(.10, CEN[1], 1.95), u, .50), rota((1, 0, 0), 360*u) @ R0) if u < 1 else pie_(1.95, 6, tiembla_(t, 15, 3), .10)
    if t < H[2] + .14: u = lim_(t, H[1] + .10, H[1] + .50); return lugar_m(arco(V(.10, CEN[1], 1.95), V(-.05, CEN[1], 2.45), u, .75), rota((1, .2, 0), 360*u) @ R0) if u < 1 else pie_(2.45, 8, tiembla_(t, 15, 3), -.05)
    return vuela(t, H[2] + .14, 1.1, V(-.05, CEN[1], 2.45), V(.5, TI, 6.0), 1.9, (1, .3, .2), 1160)


# ------------------------------------------------------------------------------ guion
FI, MA, RA, RI = ('FÍSICO', (226, 82, 58)), ('MÁGICO', (64, 150, 226)), ('RABIETA', (236, 120, 30)), None
H_ = GOLPES; no_ = lambda a, b, c, d, q=1.0: (lambda t: q*suave(lim_(t, a, b))*(1 - suave(lim_(t, c, d))))
G = lambda t0, t1, texto, quien='ella', lado=1: (t0, t1, texto, quien, lado)
ESCENAS = [
    E('Doña Ponzoña se mudó a la fortaleza con sus siete hijos', 'Idle_loop', 5.4, C(0, -30, 4, 2.9, .0, 1.08, .0), C(1.6, -28, 5, 3.7, -.35, .96, -.15), C(5.4, -24, 7, 5.6, -.78, .76, -.32), titulo=True, tipo=RI),
    E('Los cuenta a cada rato. Siempre falta uno', 'Cuenta', 5.4, C(0, -50, 9, 4.2, 0, 1.02, -.10), C(.7, -86, 13, 3.9, 0, 1.02, -.28), C(2.15, -94, 14, 3.8, 0, 1.02, -.28), C(2.5, -24, 5, 3.1, 0, 1.12, .05, 'd'), C(3.8, -18, 5, 3.1, 0, 1.18, .05), C(4.3, -22, 7, 2.6, 0, 1.36, .05), C(5.4, -24, 7, 3.0, 0, 1.22, 0), tipo=RI, globos=[G(.50, 1.05, 'Uno, dos...'), G(1.10, 1.70, 'tres, cuatro...'), G(1.74, 2.34, 'cinco, seis...'), G(2.44, 3.80, '¿¡Y SIETE!?', 'ella', -1), G(4.10, 5.25, '¡Aquí!', 'siete', 1)]),
    E('Teje chalecos, haga frío o no', 'Teje', 5.0, C(0, -26, 6, 3.5, 0, 1.04, 0), C(1.4, -20, 5, 2.7, .02, 1.04, .15), C(2.5, -20, 5, 2.8, 0, 1.16, .10), C(3.4, -18, 5, 2.7, 0, 1.30, .08), C(4.3, -20, 5, 3.0, 0, 1.14, .05), C(5.0, -22, 5, 3.3, 0, 1.06, 0), tipo=RI, globos=[G(.7, 2.3, 'Se va a resfriar...'), G(3.55, 4.75, '¡Pica!', 'siete', 1)]),
    E('Limpieza de emergencia', 'Limpia', 3.8, C(0, 6, 5, 3.3, 0, 1.06, 0), C(.9, 20, 5, 2.4, .05, 1.10, .18), C(2.5, 24, 5, 2.3, .06, 1.10, .20), C(3.8, 8, 5, 3.0, 0, 1.08, .05), tipo=RI, globos=[G(.95, 2.35, 'Quieto, una manchita', 'ella', -1)]),
    E('Les canta para dormir', 'Arrulla', 4.0, C(0, 14, 8, 4.0, 0, 1.06, -.05), C(1.4, 44, 13, 3.5, 0, 1.04, -.22), C(4.0, 36, 12, 3.8, 0, 1.04, -.15), tipo=RI, globos=[G(.8, 3.3, 'Arrorró, mis siete...')]),
    E('Duerme entera... menos los ojos de la nuca', 'Duerme_loop', 4.0, C(0, -30, 10, 4.3, 0, .74, .05), C(1.5, -24, 9, 3.7, 0, .74, .08), C(1.52, 140, 24, 3.6, .0, .78, -.05), C(4.0, 128, 22, 2.7, .0, .84, .0), tipo=RI, corta=1.51, fondo2=True),
    E('De paseo, con pantuflas y sin correr', 'Caminar_loop', 2.88, C(0, -62, 8, 4.7, 0, .92, -.05), C(2.88, -40, 8, 4.2, 0, .96, 0), vel=PC.VEL['Caminar_loop'], tipo=RI, fondo='adarve'),
    E('Si hay que correr, corre', 'Correr_loop', 1.84, C(0, -70, 8, 5.0, 0, .84, -.10), C(1.84, -42, 8, 4.5, 0, .88, 0), vel=PC.VEL['Correr_loop'], tiembla=[(.05 + .23*k, .004) for k in range(8)], tipo=RI, fondo='adarve'),
    E('¡Te vio! Le saca el corcho al aguijón', 'Te_vio', 2.9, C(0, -30, 6, 3.6, 0, 1.12, .05), C(.55, -28, 6, 3.2, 0, 1.16, .10), C(.98, -24, 5, 2.9, .02, 1.36, .12), C(1.10, -24, 5, 2.9, .02, 1.38, .12), C(1.35, -34, 7, 4.8, 0, 1.04, 0, 'd'), C(2.9, -28, 6, 4.4, 0, 1.02, 0), tiembla=[(1.12, .010)], tipo=RI, sigue='Guardia_loop', globos=[G(.12, .80, '¡Niños, atrás!', 'ella', -1), G(1.14, 1.75, '¡POP!', 'punta', 1)]),
    E('Primero avisa', 'Burla', 2.6, C(0, -26, 6, 4.4, 0, 1.0, 0), C(1.0, -22, 5, 3.6, 0, 1.06, .05), C(2.6, -22, 5, 3.6, 0, 1.06, .05), tipo=RI, globos=[G(.40, 2.15, '¡No, no y no!', 'ella', -1)]),
    # físicos
    E('Pinzazos', 'Pinzazos', 2.6, C(0, -44, 8, 5.8, 0, .84, .75), C(.95, -48, 8, 5.5, 0, .86, .85), C(1.25, -48, 8, 5.7, 0, .88, .90), C(1.50, -50, 8, 7.0, 0, .98, 1.55, 'd'), C(2.6, -46, 8, 6.8, 0, .88, 1.50), munecos=[D(0, ZD, mueve=pellizcado)], tiembla=[(H_['Pinzazos'][0], .008), (H_['Pinzazos'][1], .010), (H_['Pinzazos'][2], .038)], tipo=FI, globos=[G(1.30, 1.95, '¡CLAC!', 'ella', -1)]),
    E('Aguijonazos', 'Aguijonazos', 2.7, C(0, -46, 8, 5.7, 0, .92, .75), C(1.1, -48, 8, 5.5, 0, .95, .85), C(1.36, -48, 7, 5.6, 0, 1.00, .85), C(1.60, -50, 11, 5.0, 0, .74, 1.10, 'd'), C(2.7, -46, 10, 5.6, 0, .74, 1.15), munecos=[D(0, ZD, mueve=aguijoneado, tinte=VERDE(H_['Aguijonazos'][2]))], tiembla=[(h, .012) for h in H_['Aguijonazos'][:2]] + [(H_['Aguijonazos'][2], .030)], tipo=FI),
    E('¡Te agarra, y a picar!', 'Agarra_y_pican', 3.0, C(0, -44, 8, 5.6, 0, .84, .75), C(.60, -46, 8, 5.3, 0, .85, .85), C(.90, -52, 9, 3.9, 0, .84, 1.15, 'd'), C(1.65, -56, 9, 3.7, 0, .84, 1.15), C(2.0, -46, 8, 4.9, 0, .82, .95), C(3.0, -42, 8, 5.5, 0, .84, .80), munecos=[D(0, ZD, mueve=agarrado)], tiembla=[(H_['Agarra_y_pican'][0], .016)], tipo=FI, globos=[G(.72, 1.02, '¡Quieto!', 'ella', -1), G(1.05, 1.70, '¡Pica, pica, pica!', 'crias', 1)]),
    E('¡La chancla!', 'Chancla', 2.5, C(0, -46, 8, 5.6, 0, .82, .75), C(.55, -48, 8, 5.4, 0, .90, .75), C(.90, -56, 9, 6.6, 0, .84, 1.45, 'd'), C(1.65, -54, 9, 6.4, 0, .84, 1.35), C(1.95, -40, 9, 5.3, 0, .80, .75), C(2.5, -38, 9, 5.3, 0, .80, .70), munecos=[D(0, ZD, mueve=chancleado)], tiembla=[(h, .018) for h in H_['Chancla']], tipo=FI, globos=[G(.70, 1.30, '¡LA CHANCLA!', 'ella', -1)]),
    E('Estampida de pantuflas', 'Estampida', 2.6, C(0, -46, 8, 5.8, 0, .82, .75), C(.62, -46, 7, 5.6, 0, .84, .80), C(1.05, -56, 9, 7.8, 0, .80, 2.2, 'd'), C(1.8, -54, 9, 8.2, 0, .78, 2.5), C(2.6, -48, 9, 8.0, 0, .78, 2.1), munecos=[D(0, ZD + .05, mueve=atropellado)], tiembla=[(H_['Estampida'][0], .040)] + [(.72 + .075*k, .005) for k in range(8)], tipo=FI, globos=[G(.62, 1.30, '¡A UN LADO!', 'ella', -1)]),
    E('Barrida con la cola', 'Coletazo', 2.2, C(0, -40, 14, 6.2, 0, .74, .55), C(.55, -40, 15, 6.4, 0, .72, .60), C(1.0, -42, 17, 7.6, 0, .70, 1.0, 'd'), C(2.2, -40, 16, 7.2, 0, .66, 1.05), munecos=[D(0, ZD, mueve=barrido(0, ZD, H_['Coletazo'][0], V(-.75, TI, 2.75), .95)), D(1.62, .40, mueve=barrido(1.62, .40, .79, V(2.15, TI, 2.6), .85))], tiembla=[(.79, .014), (H_['Coletazo'][0], .026)], tipo=FI),
    E('¡Lánzame, mamá!', 'Lanzame_mama', 3.3, C(0, -38, 8, 5.6, 0, 1.02, .55), C(.80, -40, 7, 5.4, 0, 1.08, .55), C(1.02, -42, 7, 5.8, 0, 1.12, .75), C(1.48, -48, 9, 5.9, 0, .88, 1.05, 'd'), C(2.0, -44, 8, 5.4, 0, 1.0, .80), C(2.35, -26, 6, 3.4, .05, 1.06, .25), C(3.3, -26, 6, 3.4, .03, 1.08, .20), munecos=[D(0, ZD, mueve=bajo_siete)], tiembla=[(H_['Lanzame_mama'][0], .046)], tipo=FI, globos=[G(.52, 1.02, '¡Lánzame, mamá!', 'siete', 1), G(1.06, 1.75, '¡NOOO!', 'ella', -1)]),
    E('Por abajo', 'Por_abajo', 3.4, C(0, -44, 9, 5.6, 0, .74, .70), C(.66, -46, 10, 5.4, 0, .58, .80), C(1.40, -48, 9, 4.9, 0, .60, 1.35), C(1.66, -48, 9, 5.1, 0, .70, 1.40), C(1.95, -50, 8, 7.8, 0, 1.16, 1.95, 'd'), C(2.6, -48, 8, 7.4, 0, .96, 2.0), C(3.4, -44, 9, 7.2, 0, .80, 1.75), munecos=[D(0, ZD, mueve=desde_abajo)], tiembla=[(.34, .010), (.50, .010), (H_['Por_abajo'][0], .050), (H_['Por_abajo'][0] + .46, .024)], tipo=FI),
    # mágicos
    E('Lluvia de veneno', 'Lluvia_de_veneno', 3.1, C(0, -36, 8, 5.8, .20, .98, .60), C(.62, -34, 7, 5.8, .20, 1.10, .60), C(1.10, -38, 12, 6.6, .30, .86, .95), C(1.5, -40, 14, 6.4, .35, .76, 1.05), C(3.1, -38, 13, 6.2, .35, .72, 1.05), munecos=[D(*LL[0][[0, 2]], mueve=mojado(0), tinte=VERDE(H_['Lluvia_de_veneno'][0] + .02)), D(*LL[1][[0, 2]], mueve=mojado(1), tinte=VERDE(H_['Lluvia_de_veneno'][1] + .02)), D(*LL[2][[0, 2]], mueve=se_corre((LL[2][0], LL[2][2]), (1.88, 2.45), 1.02, 1.34))], tiembla=[(h, .012) for h in H_['Lluvia_de_veneno']], tipo=MA),
    E('Canción de cuna', 'Cancion_de_cuna', 3.4, C(0, -36, 7, 5.6, 0, .94, .65), C(.8, -38, 6, 6.4, 0, 1.16, .80), C(1.3, -42, 7, 6.0, 0, 1.06, 1.00), C(2.2, -40, 7, 5.8, 0, 1.04, 1.00), C(3.4, -38, 8, 5.7, 0, .92, .85), munecos=[D(0, ZD, mueve=dormido)], noche=no_(.15, .7, 2.4, 3.1, .55), tipo=MA, globos=[G(.45, 1.35, 'Duérmete ya...')]),
    E('Brillo de luna', 'Brillo_de_luna', 3.1, C(0, -32, 7, 5.8, 0, 1.06, .50), C(.70, -32, 7, 6.4, 0, 1.24, .45), C(1.05, -36, 13, 6.9, 0, .98, .65), C(1.30, -38, 15, 7.6, 0, .90, 1.05, 'd'), C(3.1, -36, 14, 7.2, 0, .86, 1.00), munecos=[D(0, ZD, mueve=alumbrado), D(.66, 1.59, mueve=entre_rayos)], tiembla=[(h, .024) for h in H_['Brillo_de_luna']], noche=no_(.10, .60, 2.3, 3.0, .82), tipo=MA),
    E('Ovillo gigante', 'Ovillo', 2.8, C(0, -36, 7, 5.6, 0, 1.00, .60), C(.40, -36, 6, 6.2, 0, 1.22, .50), C(.76, -38, 6, 6.2, 0, 1.20, .55), C(1.0, -52, 9, 6.4, 0, .84, 1.25, 'd'), C(2.2, -54, 9, 7.4, 0, .74, 2.20), C(2.8, -50, 9, 7.2, 0, .74, 2.05), munecos=[D(0, ZD + .12, mueve=enrollado)], tiembla=[(.97, .012), (H_['Ovillo'][0], .024)], tipo=MA),
    E('Punto cruz', 'Punto_cruz', 3.0, C(0, -38, 9, 5.6, 0, .90, .70), C(.75, -42, 12, 5.9, 0, .84, .95), C(1.6, -44, 13, 5.8, 0, .78, 1.20), C(1.9, -46, 15, 4.9, 0, .62, 1.45, 'd'), C(3.0, -44, 13, 5.5, 0, .68, 1.25), munecos=[D(0, 1.36, mueve=cosido)], tiembla=[(h, .012) for h in H_['Punto_cruz'][:3]] + [(H_['Punto_cruz'][3], .030)], noche=no_(.1, .5, 2.2, 2.8, .40), tipo=MA),
    E('¡Todos adentro!', 'Todos_adentro', 3.0, C(0, -36, 8, 6.4, 0, .92, .90), C(.50, -36, 9, 6.4, 0, .90, .85), C(1.55, -38, 10, 6.2, 0, .86, .85), C(1.85, -44, 12, 8.0, 0, .86, 1.70, 'd'), C(3.0, -42, 11, 8.0, 0, .78, 1.95), munecos=[D(0, 2.55, mueve=rebotado)], tiembla=[(.94, .012), (H_['Todos_adentro'][0], .055)], noche=no_(.2, .6, 1.8, 2.5, .50), tipo=MA, globos=[G(.12, .85, '¡TODOS ADENTRO!', 'ella', -1)]),
    E('Siete colas (Cinco dispara dormido)', 'Siete_colas', 2.9, C(0, -38, 10, 5.4, 0, .92, .60), C(.62, -40, 10, 5.0, 0, .94, .55), C(.95, -48, 9, 5.6, 0, .90, .90, 'd'), C(1.8, -48, 9, 5.6, 0, .88, .95), C(2.9, -44, 10, 5.8, 0, .74, 1.10), munecos=[D(0, ZD, mueve=estrellado)], tiembla=[(h, .009) for h in H_['Siete_colas']], tipo=MA, globos=[G(.32, .85, '¡Ahora, niños!', 'ella', -1)]),
    E('Voy a contar hasta tres', 'Hasta_tres', 4.0, C(0, -28, 5, 4.6, .10, 1.38, .15), C(.9, -28, 5, 5.0, .10, 1.44, .20), C(1.45, -28, 5, 5.6, .10, 1.52, .30), C(1.95, -32, 5, 6.6, 0, 1.44, .70), C(2.22, -38, 6, 7.6, 0, 1.38, 1.00), C(2.40, -42, 9, 7.8, 0, 1.12, 1.15, 'd'), C(4.0, -40, 9, 6.9, 0, .96, 1.00), munecos=[D(0, ZD, mueve=clavado)], tiembla=[(.42, .006), (.96, .010), (1.50, .016), (H_['Hasta_tres'][0], .095)], noche=no_(.2, 1.4, 2.7, 3.6, .50), tipo=MA, globos=[G(.40, .90, '¡Uno!', 'ella', -1), G(.94, 1.44, '¡Dos!', 'ella', -1), G(1.48, 2.15, '¡TRES!', 'ella', -1)]),
    E('¿¡Y SIETE!?', 'Rabieta', 4.8, C(0, -26, 5, 4.7, 0, 1.36, .10), C(.5, -25, 5, 4.4, 0, 1.36, .10), C(1.0, -24, 5, 3.8, 0, 1.28, .10), C(1.20, -34, 9, 5.6, 0, .92, .50, 'd'), C(2.30, -42, 12, 7.4, 0, .82, .95), C(2.9, -36, 9, 6.0, 0, .96, .50), C(3.3, -22, 6, 2.9, 0, 1.34, .08), C(4.8, -20, 6, 2.8, 0, 1.36, .06), munecos=[D(0, 1.55, mueve=asustado)], tiembla=[(H_['Rabieta'][0], .040), (H_['Rabieta'][1], .060), (H_['Rabieta'][2], .090)], tipo=RA, globos=[G(.18, 1.15, '¿¡Y SIETE!?', 'ella', -1), G(2.78, 3.30, '¡Aquí!', 'siete', 1), G(3.55, 4.60, 'Ay, mi amor...', 'ella', -1)]),
    # el resto
    E('Si le pegan fuerte, tapa la cuna con los brazos', 'Golpe_fuerte', 1.8, C(0, -34, 7, 4.8, 0, .98, 0), C(.4, -38, 8, 4.4, 0, .96, -.20), C(1.8, -32, 7, 4.8, 0, .98, 0), tiembla=[(.03, .030)], tipo=RI, sigue='Guardia_loop'),
    E('Si te gana, igual te tapa', 'Celebra', 4.2, C(0, -38, 9, 5.4, 0, .84, .60), C(1.2, -44, 11, 4.6, 0, .70, .95), C(2.8, -46, 11, 4.4, 0, .70, 1.00), C(4.2, -36, 8, 5.2, 0, .86, .50), munecos=[D(0, 1.62, mueve=tirado(0, 1.66, 8))], tipo=RI, globos=[G(1.50, 2.80, 'Ya, ya... a dormir', 'ella', -1)]),
    E('Y si te pierde de vista, pasa revista', 'Se_calma', 2.3, C(0, -34, 8, 4.6, 0, 1.0, 0), C(1.1, -40, 10, 3.8, 0, 1.04, -.10), C(2.3, -26, 6, 3.6, 0, 1.08, 0), tipo=RI, sigue='Idle_loop', globos=[G(1.25, 2.05, '¿Están todos?')]),
    E('Al final, son ellos los que la cuidan', 'Muerte', 9.8, C(0, -30, 7, 4.8, 0, 1.0, 0), C(1.0, -30, 8, 4.6, 0, .86, .05), C(1.9, -28, 11, 4.4, 0, .56, .15), C(3.2, -24, 13, 4.2, .05, .46, .25), C(4.2, -16, 11, 3.8, .22, .42, .35), C(4.75, -10, 10, 3.1, .36, .34, .42), C(5.5, -14, 11, 3.5, .20, .40, .38), C(7.4, -20, 12, 3.7, .02, .44, .30), C(9.8, -22, 13, 4.3, 0, .50, .20), tiembla=[(.05, .022), (1.74, .012)], apaga=1.0, tipo=RI, globos=[G(1.05, 1.95, 'Pórtense bien...', 'ella', -1), G(5.35, 7.0, 'Buenas noches, mamá', 'siete', 1)]),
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
    """El globo de lo que dice: papel claro, borde ciruela; si grita, más grande y colorado."""
    k = 3; f = letra((42 if grito else 31)*k, 900 if grito else 700); d = ImageDraw.Draw(Image.new('L', (4, 4))); x0, y0, x1, y1 = d.textbbox((0, 0), texto, font=f); w, h = x1 - x0 + 40*k, y1 - y0 + 26*k; R = Image.new('RGBA', (w + 8*k, h + 8*k), (58, 20, 50, 0)); d = ImageDraw.Draw(R); r = min(h//2, 24*k)
    d.rounded_rectangle((2*k, 2*k, w + 5*k, h + 5*k), r + 2*k, fill=(58, 20, 50, 255)); d.rounded_rectangle((5*k, 5*k, w + 2*k, h + 2*k), r, fill=(255, 251, 240, 255)); d.text(((w + 7*k)/2 - (x0 + x1)/2, (h + 7*k)/2 - (y0 + y1)/2), texto, font=f, fill=(208, 40, 58, 255) if grito else (62, 24, 52, 255)); return R.resize((R.width//k, R.height//k), Image.LANCZOS)
def velo_de(n): return next((v for k, v in VELOS.items() if n.startswith(k)), None)
def luces(g, noche=0.0):
    """Recién se fue el sol: la clave tibia de este lado, el resplandor rosado por detrás y las sombras lavanda. noche: 0 a 1 (luz de luna)."""
    a = taller(g, 40, 42, False); m = lambda h, q: hx(h)*(1 - noche) + hx(q)*noche; a['clave'] = (a['clave'][0], m('fff0da', '9fb4ff')*(1.66 - .92*noche)); a['relleno'] = (a['relleno'][0], m('979cff', '40d8d0')*(.34 + .08*noche)); a['contraluz'] = (dire(MT.SOL[0] - 24*noche, 22), m('ff9a7c', '7aa4ff')*(1.15 - .15*noche)); a['amb'] = (m('aa9ce0', '4e58ac')*.56, m('8c6c98', '282c5c')*.36); a['borde'] = m('ffc0a8', '8ae8ff')*(.24 + .06*noche)
    k = np.array([.02, .015, .03]); a['piso'] = dict(a['piso'], piedra=k, junta=k, oro=k, reflejo=0.0, niebla=500.0); return a
_cielos = {}
def cielo(noche=0.0):
    k = round(noche*16)/16
    if k not in _cielos: _cielos[k] = MT.cielo(k)
    return _cielos[k]
def mece(t, T, f):
    """Cuánto se mece cada cosa colgada: la brisa, y un sacudón con cada temblor."""
    return 5*math.sin(TAU*(.42*t + .11*f)) + 2.5*math.sin(TAU*(.93*t + .23*f)) + sum(min(30, am*620)*math.exp(-2.4*(t - a - .04))*math.sin(TAU*1.7*(t - a - .04) + .3*f) for a, am in T if t > a + .04)

class Rodaje(AV.Rodaje):
    limpio = False          # sin rótulos ni globos (para la lámina)
    ss = 2
    def __init__(s, i):
        AV.GLB = os.environ['ARDILLA']; super().__init__(i); s.R = rotulo(s.e); s.nom = {n['name']: k for k, n in enumerate(s.a.nodos)}; s.vel = {n: v for n in s.nom for v in [velo_de(n)] if v}
        T = Image.new('RGBA', (760, 128), (242, 238, 252, 0)); d = ImageDraw.Draw(T); f = letra(48, 900); k = dict(stroke_width=4, stroke_fill=(30, 20, 44, 255)); d.text((6, 4), NIVEL, font=f, fill=(*ORO, 255), **k); a, b = TITULO.split(' '); d.text((6 + d.textlength(NIVEL, font=f) + 24, 4), a, font=f, fill=(*CLARO, 255), **k); d.text((6, 62), b, font=f, fill=(*CLARO, 255), **k); s.T = np.array(T); s.st = Estudio(W, H, ss=s.ss, R=3072)
        s.fondo = s.e.get('fondo', 'patio'); ab = lambda n: Escena(os.path.join(os.environ['SALIDA'], n + '.glb')); a = ab(s.fondo); s.casa = s.st.triangulos(a, a.pose('Quieto', 0), **LUZ_JUEGO); s.ropa = ab('ropa') if s.fondo == 'patio' else None
        if s.e.get('fondo2'): a = ab('patio2'); s.casa = tuple(np.concatenate(q) for q in zip(s.casa, s.st.triangulos(a, a.pose('Quieto', 0), **LUZ_JUEGO)))
        q = s.e.get('tiembla', []); s.tem = [q] if isinstance(q, tuple) else q; s.glo = [(g, globo(g[2], g[2].upper() == g[2])) for g in s.e.get('globos', [])]
    def pose(s, t):
        t = t + s.e.get('ini', 0); D_ = s.a.duracion(s.e['clip']); si = 'Derrotado_loop' if s.e['clip'] == 'Muerte' else s.e.get('sigue')
        if si and t > D_: return s.a.componer(s.a.locales(si, (t - D_) % s.a.duracion(si)))
        return super().pose(t)
    def pieza_en(s, n, t): return s.pose(t)[s.nom[n]]
    def cuelga(s, t):
        P = s.ropa.locales('Quieto', 0)
        for k, n in enumerate(s.ropa.nodos):
            if n['name'].startswith('Ropa'): f = int(n['name'][4:]); P[k][1] = cuat(rota(uni(MT.pol(MT.CORDEL[1], 1, 0, 0) - MT.pol(MT.CORDEL[0], 1, 0, 0)), mece(t, s.tem, f)))
            elif n['name'].startswith('Farol'): f = int(n['name'][5:]); P[k][1] = cuat(giro(.7*mece(t, s.tem, 3*f), 0, .6*mece(t + .4, s.tem, 2*f)))
        return s.st.triangulos(s.ropa, s.ropa.componer(P), **LUZ_JUEGO)
    def _globos(s, U, P, cam, t):
        pos, r, u, f = cam; foc = (H/2)/math.tan(math.radians(13.0))
        for (t0, t1, _, quien, lado), im in s.glo:
            if not t0 <= t < t1: continue
            b = P[s.nom[dict(ella='Cabeza', siete='C6', crias='C0', punta='Aguijon')[quien]]]; p = b[:3, 3] + V(0, dict(ella=.30, siete=.16, crias=.20, punta=.05)[quien], 0); q = p - pos; z = q @ f; x, y = W/2 + (q @ r)/z*foc, H/2 - (q @ u)/z*foc; px = foc/z          # px: pixeles por metro ahí
            k = K(t, (t0, .3), (t0 + .10, 1.10, 'd'), (t0 + .18, 1.0)) if t < t1 - .12 else max(.02, (t1 - t)/.12); g = im.resize((max(2, int(im.width*k)), max(2, int(im.height*k))), Image.LANCZOS); ancla = (x + lado*(.26 if quien == 'ella' else .10)*px, y); cx = ancla[0] + lado*(im.width/2 + .16*px); cy = ancla[1] - .16*px - im.height*.35; cx = min(W - im.width/2 - 14, max(im.width/2 + 14, cx)); cy = min(H - 60, max(100 + im.height/2, cy))
            L = Image.new('RGBA', (W*2, H*2), (58, 20, 50, 0)); d = ImageDraw.Draw(L); bx, by = cx - lado*min(im.width*.30, im.width/2 - 24)*k, cy + im.height*.22*k; n = uni(V(ancla[0] - bx, ancla[1] - by, 0)); m = V(-n[1], n[0], 0); pu = V(bx, by, 0) + n*min(np.hypot(ancla[0] - bx, ancla[1] - by), 95)*k
            for an, co, ad in ((15*k, (58, 20, 50, 255), 0), (10.5*k, (255, 251, 240, 255), 7*k)): a, c, e_ = V(bx, by, 0) + m*an, V(bx, by, 0) - m*an, pu - n*ad; d.polygon([(2*v[0], 2*v[1]) for v in (a, c, e_)], fill=co)
            L = L.resize((W, H), Image.LANCZOS); L2 = Image.new('RGBA', (W, H), (0, 0, 0, 0)); L2.paste(g, (int(cx - g.width/2), int(cy - g.height/2))); s._pega(U, np.array(Image.alpha_composite(L, L2)), 0, 0, 1.0)
    def cuadro(s, t):
        e = s.e; P = s.pose(t); vel = [k for k in s.vel if np.linalg.norm(P[s.nom[k]][:3, :3], axis=0).min() > .02]; otros = []; av = s.avance(t); no = float(e['noche'](t)) if e.get('noche') else 0.0
        for q in e.get('munecos', []):
            L = s.m.locales(None, 0); x, z = q['p']; M = q['mueve'](s, t) if q.get('mueve') else None
            if isinstance(M, str): continue
            if M is None: bx, bz = bamboleo(t, q['golpes']); L[s.ix['Palo']][1] = cuat(giro(-min(88, bx), 0, bz)); M = M4(cara_a(x, z), V(x, 0, z))
            M = M @ np.diag([ES, ES, ES, 1.0]); tr = s.st.triangulos(s.m, {k: M @ v for k, v in s.m.componer(L).items()}, **LUZ_JUEGO)
            if q.get('tinte'): co, w = q['tinte'](t); tr = (tr[0], tr[1]*(1 - w) + (tr[1].mean(1, keepdims=True)*.6 + .4*tr[1])*np.where(co <= .04045, co/12.92, ((co + .055)/1.055)**2.4)*1.9*w, *tr[2:])
            otros.append(s.st.sobre_piso(tr))
        c, g = s.cam(t); f = c['foco']; dz = -(av - .5*e['vel']*e['dur']) if e.get('vel') else 0.0; D_ = np.array([0, 0, dz]); cam = camara(**c)
        PL_ = [(p + D_, hx('ff9a4c')*(.85 + .05*math.sin(t*7 + k*2)), 1.0, 2.2) for k, p in enumerate(MT.FAROLES[s.fondo])]; ge = s.cuelga(t) if s.ropa else None
        def foto(oc):
            L = [s.st.sobre_piso(s.st.triangulos(s.a, P, ocultar=oc, **LUZ_JUEGO))] + otros; q = [np.full(len(x[0]), .6) for x in L]; casa = (s.casa[0] + D_, *s.casa[1:]) if dz else s.casa
            for x in (casa, ge, cielo(no)):          # el escenario recibe sombras pero no las hace
                if x is not None: L.append(x); q.append(np.full(len(x[0]), -1.0))
            s.st.sin_sombra = np.concatenate(q); return s.st.dibujar(L, cam, fov=26, amb=luces(g, no), luces=PL_, centro=(f[0], .8, max(-.4, min(2.2, f[2]))), radio=4.0 if c['distancia'] > 5.9 else 2.7, vineta=.26, glow=1.0)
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
        import escorpiona_sonido as S; S.junta(a[1])
    elif a[0] == 'tira': tira(int(a[1]), float(a[2]), a[3], *[int(x) for x in a[4:]])
    else:
        sys.argv = [AV.__file__] + a; exec(compile(open(AV.__file__).read().split("if __name__ == '__main__':")[1].replace('\n    ', '\n'), AV.__file__, 'exec'), vars(AV))
