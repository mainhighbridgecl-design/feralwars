"""Video del Escorpión pistolero: sus gracias, sus marchas, los 16 ataques (8 físicos y 8 mágicos), la rabieta por el sombrero y la muerte de película.
Los muñecos de práctica actúan: reciben cada golpe, y en tres ataques uno de ellos muestra cómo se esquiva. Lo que él dice sale en globos, como en el juego.
El escenario es Dos Ánimas, su pueblo fantasma en el desierto.

Uso: prueba <escena> <t,t,..> [salida.jpg] | mirar <salida.jpg> [escenas] | tira <escena> <por segundo> <salida.jpg> | rodar [escenas] | junta <salida.mp4>
     PISTOLERO=<modelo.glb>  SALIDA=<carpeta>
"""
import math, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault('ARDILLA', os.environ.get('PISTOLERO', os.path.join(RAIZ, 'arte3d/pruebas/pistolero/Escorpion_pistolero.glb'))); os.environ.setdefault('SALIDA', '/tmp/pistolero_video')
import estudio_piel
import ardilla_video as AV
from ardilla_video import C, E, ks, bamboleo
from lamina_personaje import *
from estudio import hx, dire
from actor import suave, campana
from prismas import *
import pistolero_desierto as MT
import pistolero_clips as PC
from pistolero_ataques import GOLPES, K, D as LEJOS
from pistolero_efectos import VELOS
for n_ in ('pueblo', 'cosas', 'camino'):          # el escenario se arma solo la primera vez
    if not os.path.exists(os.path.join(os.environ['SALIDA'], n_ + '.glb')): os.makedirs(os.environ['SALIDA'], exist_ok=True); getattr(MT, n_)(os.path.join(os.environ['SALIDA'], n_ + '.glb'))
NIVEL, TITULO = 'Nv 38', 'ESCORPIÓN PISTOLERO'; TAU = 2*math.pi; ES = 1.0; CEN = V(0, .42*ES, 0); Y_ = V(0, 1, 0); TI = .165; ZD = LEJOS          # ES: tamaño del muñeco; TI: a qué altura queda tirado; ZD: distancia de pelea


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
TIZNE = lambda t0, q=.72, T=.12: (lambda t: (rgb('#2a2028'), q*suave(lim_(t, t0, t0 + T))))          # queda chamuscado
MAREO = lambda t, t0, z, x=0.0, y=0.0: pie_(z, 9*math.exp(-2.2*(t - t0))*math.sin(TAU*1.6*(t - t0)), 13*math.exp(-1.6*(t - t0))*math.sin(TAU*1.2*(t - t0)), x, y)
def baleado(s, t):
    """Esquiva los seis bamboleándose, se seca la frente... y no contaba con la cola."""
    H = GOLPES['Tiro_rapido']; L = [22, -20, 8, -26, 18, -8]
    if t < H[6]: return pie_(ZD, sac(t, (H[2], H[5]), (13, 16)) - 13*suave(lim_(t, 1.44, 1.60))*(1 - suave(lim_(t, 1.84, 1.96))), sum(q*campana(t, h + .015, .085) for h, q in zip(H, L)) + tiembla_(t)*(.3 < t < H[0]), .10*sum((1 if q > 0 else -1)*campana(t, h, .08) for h, q in zip(H, L)), .04*max(campana(t, h, .07) for h in H[:6]), 0)
    return vuela(t, H[6] + .02, .95, V(0, CEN[1], ZD), V(.35, TI, 4.6), 1.05, (1, .3, .2), 800)
def culateado(s, t):
    a, b, c = GOLPES['Culatazo']; z = ZD - .05 + .05*suave(lim_(t, a, a + .1)) + .06*suave(lim_(t, b, b + .1))
    return pie_(z, sac(t, (a, b), (14, 18)) - 14*suave(lim_(t, c - .35, c - .1)), sac(t, (a, b), (30, -34)) + tiembla_(t)*(t > c - .4), 0, 0, sac(t, (a, b), (30, -40), 7, 2)) if t < c - .02 else vuela(t, c - .02, 1.05, V(0, CEN[1], z), V(-.30, TI, 4.5), 1.35, (1, .3, .2), 1160)
def enlazado(s, t):
    a, b = GOLPES['El_lazo']; su = 2.80; z = ZD - .52*K(t, (b - .08, 0), (b + .16, 1, 'd'))
    if t < a: return pie_(ZD, -10*suave(lim_(t, .7, 1.1)), tiembla_(t)*(t > .5))
    if t < su: k = K(t, (a, 1), (a + .12, .74), (su, .78)); M = pie_(z, 30*campana(t, b, .10) + sac(t, (b,), (20,), 4, 2.2), 7*math.sin(TAU*2.2*t)*lim_(t, b + .2, b + .4)); M[:3, :3] = M[:3, :3] @ np.diag([k, 1.10, k]); return M
    return MAREO(t, su, z) if t > su + .12 else pie_(z, 0, 0, 0, 0, 0, 1 + .15*campana(t, su + .05, .07))
def bailarin(s, t):
    """Un saltito por tiro, cada vez más alto."""
    H = GOLPES['Baila']; X = [.13, -.13]*3
    if t < H[0] - .10: return pie_(ZD, -8*suave(lim_(t, .2, .5)), tiembla_(t)*(t > .4))
    i = max([j for j, h in enumerate(H) if t >= h - .10]); a = H[i] - .10; u = lim_(t, a, a + .27); x0 = X[i - 1] if i else 0.0
    if t > H[5] + .20: return MAREO(t, H[5] + .20, ZD, X[5])
    return pie_(ZD, -7*math.sin(math.pi*u), (20 if i % 2 else -20)*math.sin(math.pi*u), x0 + (X[i] - x0)*u, (.24 + .035*i)*4*u*(1 - u), 40*math.sin(math.pi*u)*(1 if i % 2 else -1), 1 - .22*campana(t, a + .30, .05))
def atropellado(s, t): a, b = GOLPES['Rodeo']; return pie_(ZD, -14*suave(lim_(t, 1.2, 1.6)), tiembla_(t, 15, 3)*(t > .8)) if t < a - .05 else (aplastado(t, a, b - .22, V(0, 0, ZD), k=.10, ancho=1.65) if t < b - .05 else aplastado(t, b, 3.62, V(0, 0, ZD), k=.06, ancho=1.85))
def rebotado(s, t):
    """Sigue la moneda con la vista... y las esquirlas le caen por la espalda."""
    h = GOLPES['La_moneda'][0]; return pie_(ZD, -20*suave(lim_(t, .55, .9)), 6*math.sin(TAU*1.2*t)*(t < h)) if t < h else (lambda w: pie_(ZD - .10*w, -86*K(t, (h, .0), (h + .30, 1, 'a'), (h + .40, .93), (h + .50, 1)), 0, 0, .20*4*lim_(t, h, h + .26)*(1 - lim_(t, h, h + .26))))(lim_(t, h, h + .3))
def pisado(s, t):
    H = GOLPES['Voltereta']; h = H[3]
    if t < h - .03: return pie_(ZD, -20*suave(lim_(t, .55, .85)), tiembla_(t, 14, 3)*(t > .3) + sac(t, H[:3], (14, -14, 12), 9, 4), .06*math.sin(TAU*4*t)*(.85 < t), .10*max(campana(t, q + .05, .07) for q in H[:3]))
    return aplastado(t, h, 2.62, V(0, 0, ZD), k=.08, ancho=1.75)
def dinamitado(s, t):
    """Mira el cartucho, Rulo se lo lleva: ¡qué alivio! Le baila en la cara... y se lo mandan de vuelta."""
    h = GOLPES['Dinamita'][0]
    if t < 1.26: return pie_(ZD, -10*suave(lim_(t, .8, 1.0)), tiembla_(t)*(t > .8))
    if t < 1.75: u = lim_(t, 1.28, 1.52); return pie_(ZD + .10*u, 0, -16*math.sin(math.pi*u) + tiembla_(t, 16, 4), -.30*u, .30*4*u*(1 - u), -50*u)
    if t < 2.72: w = lim_(t, 1.75, 1.95); return pie_(ZD + .10, 0, 15*math.sin(TAU*2.1*t)*w, -.30 + .06*math.sin(TAU*2.1*t)*w, .10*abs(math.sin(TAU*2.1*t))*w, -50 + 40*w)
    if t < h: return pie_(ZD + .10, -20*suave(lim_(t, 2.72, 2.9)), tiembla_(t, 16, 4), -.30, 0, -10)
    return vuela(t, h, 1.15, V(-.30, CEN[1], ZD + .1), V(-1.0, TI, 5.0), 2.0, (1, .4, .3), 1160)
def duelista(s, t): h = GOLPES['Duelo'][0]; return pie_(ZD, -5*suave(lim_(t, .5, 1.0)) - 9*suave(lim_(t, 2.3, 2.5)), tiembla_(t, 14, .8 + .9*sum(t > q for q in (.6, 1.0, 1.4, 1.8, 2.2)))*(t > .5)) if t < h else vuela(t, h, .85, V(0, CEN[1], ZD), V(.25, TI, 6.6), .95, (1, .3, .2), 1160)
def espejado(s, t):
    H = GOLPES['Espejismos']; mira = 60*math.sin(TAU*.9*(t - .5))*(.55 < t < 1.5)
    return pie_(ZD, sac(t, H[:4], (12, -14, 12, -14), 7, 3.4), sac(t, H[:4], (26, -28, 26, -28), 7, 3) + tiembla_(t, 14, 2.5)*(t > .6), 0, .07*max(campana(t, q + .05, .07) for q in H[:4]), mira + 90*sum(suave(lim_(t, q, q + .16)) for q in H[:4])) if t < H[4] + .06 else vuela(t, H[4] + .06, 1.0, V(0, CEN[1], ZD), V(.35, TI, 4.7), 1.25, (1, .3, .2), 800)
def pinchado(s, t):
    """El cactus lo levanta, da una vuelta... y cae sentado arriba. No fue buena idea."""
    H = GOLPES['Manos_arriba']; h = H[2]; top = 1.10
    if t < h - .02: return pie_(ZD + .10*suave(lim_(t, 1.1, 1.5)), -14*suave(lim_(t, .9, 1.2)), tiembla_(t, 14, 1.5 + 1.5*(t > H[0]) + 1.5*(t > H[1]))*(t > .4))
    if t < h + .62: u = lim_(t, h - .02, h + .62); return lugar_m(arco(V(0, CEN[1], ZD), V(0, top + CEN[1], ZD), u, 1.25), rota((1, 0, 0), 360*u) @ R0)
    y = top*(1 - suave(lim_(t, 2.76, 2.98))); o_ = sum(.20*campana(t, q, .10) for q in (h + .72, h + .94)); return pie_(ZD, 0, 10*math.sin(TAU*5*t)*(t < 2.8), 0, y + o_, 0, 1 - .12*campana(t, h + .64, .06))
def encerrado(s, t):
    a, b = GOLPES['Espuelas_de_sol']
    if t < a: return pie_(ZD, -9*suave(lim_(t, .6, .9)), tiembla_(t, 14, 3)*(t > .5), 0, 0, 50*math.sin(TAU*1.1*(t - .6))*(t > .7))
    if t < b: M = pie_(ZD, 0, sac(t, (a,), (26,), 5, 3) + tiembla_(t)*(t > a + .3), 0, .12*campana(t, a + .08, .10), 720*suave(lim_(t, a, a + .45))); k = 1 - .45*campana(t, a + .02, .07); M[:3, :3] = M[:3, :3] @ np.diag([k, 1.0, k]); return M
    return vuela(t, b, .95, V(0, CEN[1], ZD), V(-.40, TI, 4.7), 1.25, (1, .3, .2), 1160)
def arremolinado(s, t):
    h = GOLPES['Remolino'][0]
    if t < h - .06: return pie_(ZD, -13*suave(lim_(t, 1.3, 1.7)), tiembla_(t, 14, 3)*(t > .7))
    q = min(t, 3.10); u = lim_(q, h - .06, 2.55); z = K(q, (h, ZD, 's'), (2.7, ZD), (3.3, ZD + 1.0)); an = TAU*2.4*(q - h); y = .25 + 1.15*suave(u); r = .10 + .22*u; p = V(r*math.sin(an), y + CEN[1]*.6, z + r*math.cos(an))
    if t < 3.10: return lugar_m(p, ry(an*1.5) @ rota((1, 0, .3), 40 + 300*u) @ R0)
    u2 = lim_(t, 3.10, 3.48); b_ = .16*abs(math.sin(math.pi*max(0, t - 3.48)/.22))*math.exp(-6*max(0, t - 3.48)); return lugar_m(arco(p, V(.35, TI, z + .55), u2, .12) + V(0, b_, 0), ry(an*1.5*(1 - u2)) @ rota((1, 0, .3*(1 - u2)), 340 + 104*u2) @ R0)
def asado(s, t):
    H = GOLPES['Aliento_de_aji']
    if t < H[0] - .02: return pie_(ZD, 6*math.sin(TAU*1.0*t)*(t < 1.2), 0, 0, 0, 14*math.sin(TAU*.8*t)) if t < 1.05 else pie_(ZD, -14*suave(lim_(t, 1.05, 1.35)), tiembla_(t, 15, 3))
    fin = 2.50; z = ZD + .22*lim_(t, H[0], fin); return pie_(z, 17*lim_(t, H[0], H[0] + .1)*(1 - lim_(t, fin, fin + .15)) + 86*K(t, (2.86, 0), (3.08, 1, 'a'), (3.16, .94), (3.24, 1)), tiembla_(t, 17, 6)*(t < fin) + tiembla_(t, 9, 3)*(fin < t < 2.86), 0, .05*abs(math.sin(TAU*6*t))*(t < fin))
def rodeado(s, t):
    """No está quieto por obligación: duda, mira cada bala... y se queda."""
    h = GOLPES['Se_para_el_reloj'][0]; TT = [.96, 1.16, 1.36, 1.56, 1.76, 1.96]; ya = [0, 60, -60, 120, -120, 180]; y0 = K(t, (.9, 0), *[(a + .12, q, 'd') for a, q in zip(TT, ya)]); return pie_(ZD, 0, tiembla_(t, 14, 1 + .7*sum(t > a for a in TT))*(t > .9), -.16, .06*max(campana(t, a + .08, .07) for a in TT), y0) if t < h + .07 else vuela(t, h + .07, 1.0, V(-.16, CEN[1], ZD), V(-.55, TI, 4.4), 1.55, (1, .3, .2), 1160)
def se_escapa(s, t):
    """El que sabe: las balas quietas no hacen nada. Sale caminando entre dos."""
    if t < 1.95: return pie_(ZD + .12, 0, tiembla_(t)*(1.0 < t < 1.9), .30, 0, 40*math.sin(TAU*.7*t)*(t > 1.0))
    c, _ = brinco(t, 1.95, 2.45, (.30, ZD + .12), (1.55, ZD + .02), .22); w = lim_(t, 2.6, 2.8); return pie_(c[2], 0, 11*math.sin(TAU*1.8*(t - 2.6))*w, c[0], c[1] + .07*abs(math.sin(TAU*1.8*(t - 2.6)))*w)
def septimo(s, t):
    H = GOLPES['Septimo_tiro']; h = H[6] + .06
    if t < 2.45: n = sum(t >= q for q in H[:6]); return pie_(ZD, 0, tiembla_(t, 14, 1 + .7*n)*(t > .4), 0, .09*max(campana(t, q + .06, .08) for q in H[:6]), 60*sum(suave(lim_(t, q + .02, q + .18)) for q in H[:6]))
    if t < h: w = lim_(t, 2.5, 2.7)*(1 - lim_(t, 3.0, 3.1)); return pie_(ZD, -24*suave(lim_(t, 3.05, 3.2)), 14*math.sin(TAU*1.9*t)*w + tiembla_(t, 16, 4)*(t > 3.1), 0, .08*abs(math.sin(TAU*1.9*t))*w)
    return vuela(t, h, 1.30, V(0, CEN[1], ZD), V(.60, TI, 4.9), 2.55, (1, .4, .2), 1520)
def acusado(s, t):
    H = GOLPES['Rabieta']; z0, z1, z2 = 1.55, 1.95, 2.35
    if t < H[0]: return pie_(z0, -10*suave(lim_(t, 1.0, 1.2)), tiembla_(t, 15, 3)*(t > .5), 0, 0, 60*math.sin(TAU*1.4*t)*(.5 < t < 1.1))
    if t < H[2]: u = lim_(t, H[0], H[0] + .34); return lugar_m(arco(V(0, CEN[1], z0), V(.10, CEN[1], z1), u, .45), rota((1, 0, 0), 360*u) @ R0) if u < 1 else pie_(z1, sac(t, (H[1] + .15,), (12,)), tiembla_(t, 15, 4), .10)
    if t < H[9] + .08: u = lim_(t, H[2], H[2] + .36); n = max(campana(t, q + .05, .08) for q in H[3:9]); return lugar_m(arco(V(.10, CEN[1], z1), V(-.05, CEN[1], ZD), u, .55), rota((1, .2, 0), 360*u) @ R0) if u < 1 else pie_(ZD, sac(t, H[5:9], (12, -12, 12, -12), 8, 4) - 8*suave(lim_(t, 3.7, 3.9)), sac(t, H[3:9], (20, -20)*3, 8, 4) + tiembla_(t, 15, 3), -.05, .12*n)
    return vuela(t, H[9] + .08, 1.1, V(-.05, CEN[1], ZD), V(.45, TI, 5.3), 1.75, (1, .3, .2), 1160)

def se_corre(p, q, t0, t1, luego=1.0):
    """El que sabe: mira la marca, da un salto al costado y queda bailando."""
    def f(s, t):
        c, _ = brinco(t, t0, t1, p, q, .32); w = lim_(t, t1, t1 + .2)*luego; return pie_(c[2], 0, 11*math.sin(TAU*1.8*(t - t1))*w + tiembla_(t)*(t0 - .5 < t < t0), c[0], .07*abs(math.sin(TAU*1.8*(t - t1)))*w, 0, 1 - .25*campana(t, t0 - .03, .08) - .25*campana(t, t1 + .03, .10))
    return f

# ------------------------------------------------------------------------------ guion
FI, MA, RA, RI = ('FÍSICO', (226, 82, 58)), ('MÁGICO', (64, 150, 226)), ('RABIETA', (236, 120, 30)), None
H_ = GOLPES; no_ = lambda a, b, c, d, q=1.0: (lambda t: q*suave(lim_(t, a, b))*(1 - suave(lim_(t, c, d)))); DE_NOCHE = lambda t: 1.0
G = lambda t0, t1, texto, quien='el', lado=1: (t0, t1, texto, quien, lado)
ESCENAS = [
    E('En Dos Ánimas queda un solo pistolero', 'Idle_loop', 6.0, C(0, -40, 5, 2.0, -.10, .16, .30), C(1.0, -40, 5, 2.0, .10, .16, .30), C(2.1, -30, 2, 2.5, .02, 1.12, .10), C(3.1, -28, 2, 2.6, .0, 1.12, .10), C(6.0, -24, 4, 7.2, -.75, 1.10, -.30), titulo=True, tipo=RI),
    E('Practica su truco. Casi siempre le sale', 'Malabares', 6.0, C(0, -34, 6, 4.4, .10, 1.05, .05), C(1.4, -34, 6, 4.4, .12, 1.10, .05), C(2.0, -32, 8, 4.8, .20, .95, .15), C(3.0, -30, 9, 4.2, .28, .80, .30), C(3.7, -30, 9, 4.0, .32, .78, .30), C(4.7, -30, 8, 3.7, .24, .82, .30), C(6.0, -32, 6, 4.3, .05, 1.02, .05), tipo=RI, globos=[G(2.45, 3.25, 'Ejem...', 'el', -1), G(3.45, 4.35, '¡Guau!', 'rulo', 1), G(4.80, 5.75, 'Buen perro', 'el', -1)]),
    E('Lo buscan por un peso', 'Cartel', 6.2, C(0, -28, 6, 4.6, .15, 1.0, .10), C(1.0, -44, 7, 5.0, .45, .92, .30), C(2.3, -44, 7, 4.8, .45, .94, .30), C(2.6, -44, 7, 5.0, .50, .90, .30), C(3.8, -44, 7, 5.0, .50, .90, .30), C(4.25, -52, 5, 2.2, 1.18, .40, .54), C(5.0, -52, 5, 2.1, 1.18, .40, .54), C(5.5, -20, 6, 4.2, .25, .98, .15), C(6.2, -26, 6, 4.4, .10, 1.0, .10), tiembla=[(h, .010) for h in (2.7, 3.2, 3.7)], tipo=RI, globos=[G(1.72, 2.48, '¿¡UN PESO!?', 'el', -1), G(5.30, 6.10, 'Así está mejor', 'el', -1)]),
    E('Extraña a alguien (no se lo diga a nadie)', 'Retrato', 5.6, C(0, -34, 5, 3.4, 0, 1.08, .10), C(.85, -34, 5, 3.4, 0, 1.08, .10), C(1.45, -50, 24, 2.3, -.14, .92, .42), C(2.6, -50, 25, 2.0, -.15, .88, .45), C(3.7, -48, 22, 2.2, -.12, .94, .40), C(4.12, -28, 4, 3.0, 0, 1.10, .10, 'd'), C(5.6, -28, 4, 3.0, 0, 1.10, .10), tipo=RI, globos=[G(1.75, 2.75, 'Mi vieja...', 'el', -1), G(4.60, 5.45, '¿Qué mira?', 'el', -1)]),
    E('De noche, una milonga a dos voces', 'Armonica', 5.2, C(0, -24, 5, 6.2, .55, 1.05, -.20), C(1.6, -26, 5, 4.4, .25, 1.04, -.05), C(3.2, -34, 7, 3.4, .0, 1.06, -.05), C(5.2, -30, 5, 4.6, .2, 1.05, -.05), noche=DE_NOCHE, tipo=RI, globos=[G(1.95, 2.75, '¡Auuuu!', 'rulo', -1), G(3.35, 4.15, '¡Auuuu!', 'rulo', -1)]),
    E('Duerme él. La cola, no', 'Duerme_loop', 4.0, C(0, -58, 5, 5.0, .15, .92, -.05), C(1.6, -62, 4, 4.2, .05, .98, -.05), C(2.6, -46, 2, 3.6, 0, 1.46, -.20), C(4.0, -46, 2, 3.4, 0, 1.52, -.20), noche=DE_NOCHE, tipo=RI),
    E('Nunca tiene apuro', 'Caminar_loop', 2.56, C(0, -66, 6, 4.4, 0, .62, .05), C(1.0, -58, 6, 4.6, 0, .90, 0), C(2.56, -40, 5, 4.8, 0, 1.0, 0), vel=PC.VEL['Caminar_loop'][0], tipo=RI, fondo='camino'),
    E('Bueno, a veces sí', 'Correr_loop', 1.8, C(0, -72, 7, 5.6, 0, .98, -.10), C(1.8, -44, 6, 5.0, 0, 1.0, 0), vel=PC.VEL['Correr_loop'][0], tiembla=[(.05 + .15*k, .004) for k in range(12)], tipo=RI, fondo='camino'),
    E('¡Te vio! Se echa el poncho al hombro: va en serio', 'Te_vio', 3.0, C(0, -30, 4, 3.2, 0, 1.16, .08), C(.75, -30, 4, 2.9, 0, 1.16, .10), C(1.25, -34, 6, 4.4, 0, 1.06, .05), C(1.75, -34, 5, 4.8, 0, 1.06, .10), C(3.0, -28, 4, 3.8, .0, 1.08, .10), tiembla=[(1.80, .012)], tipo=RI, sigue='Guardia_loop', globos=[G(1.90, 2.85, 'Desenfunde', 'el', -1)]),
    E('Y encima, se burla', 'Burla', 3.4, C(0, -30, 5, 3.6, .05, 1.10, .10), C(1.0, -28, 4, 3.2, .05, 1.12, .12), C(1.6, -30, 5, 3.9, 0, 1.08, .05), C(3.4, -30, 5, 3.9, 0, 1.08, .05), tipo=RI, globos=[G(1.48, 2.70, '¿Eso es todo?', 'el', -1)]),
    # físicos
    E('Tiro rápido', 'Tiro_rapido', 3.0, C(0, -44, 8, 6.2, 0, .96, .75), C(.75, -48, 7, 5.9, 0, .96, .85), C(1.42, -44, 6, 5.5, 0, 1.02, .75), C(1.80, -42, 6, 5.6, 0, 1.12, .70), C(2.10, -50, 9, 7.4, 0, 1.0, 1.60, 'd'), C(3.0, -46, 9, 7.4, 0, .92, 1.60), munecos=[D(0, ZD, mueve=baleado)], tiembla=[(h, .010) for h in H_['Tiro_rapido'][:6]] + [(H_['Tiro_rapido'][6], .036)], tipo=FI, globos=[G(1.62, 1.96, '¿Y la cola?', 'el', -1)]),
    E('Culatazo y espuelas', 'Culatazo', 2.6, C(0, -44, 8, 5.9, 0, .90, .75), C(.55, -50, 7, 5.3, 0, .88, 1.05), C(1.40, -52, 7, 5.2, 0, .86, 1.10), C(1.90, -52, 9, 7.2, 0, 1.0, 1.85, 'd'), C(2.6, -48, 9, 7.2, 0, .92, 1.75), munecos=[D(0, ZD - .05, mueve=culateado)], tiembla=[(H_['Culatazo'][0], .014), (H_['Culatazo'][1], .018), (H_['Culatazo'][2], .036)], tipo=FI),
    E('El lazo', 'El_lazo', 3.8, C(0, -42, 6, 6.2, 0, 1.16, .65), C(1.15, -44, 6, 6.2, 0, 1.16, .75), C(1.50, -50, 9, 5.6, 0, .90, 1.00), C(1.9, -50, 9, 5.0, 0, .86, .95), C(3.0, -48, 9, 5.0, 0, .84, .95), C(3.8, -44, 8, 5.6, 0, .92, .80), munecos=[D(0, ZD, mueve=enlazado)], tiembla=[(H_['El_lazo'][0], .012), (H_['El_lazo'][1], .024)], tipo=FI, globos=[G(.50, 1.15, '¡Yiiiha!', 'el', -1), G(1.98, 2.75, 'Quietito', 'el', -1)]),
    E('¡Baila!', 'Baila', 3.2, C(0, -44, 8, 5.9, 0, .92, .80), C(.75, -50, 9, 5.5, 0, .82, 1.00), C(2.4, -54, 10, 5.2, 0, .78, 1.10), C(3.2, -46, 9, 5.6, 0, .86, .95), munecos=[D(0, ZD, mueve=bailarin)], tiembla=[(h, .012) for h in H_['Baila']], tipo=FI, globos=[G(.30, .95, '¡BAILA!', 'el', -1)]),
    E('Rodeo en Rulo', 'Rodeo', 4.6, C(0, -36, 6, 5.4, 0, .95, .30), C(.70, -38, 7, 6.2, 0, 1.05, .60), C(1.30, -46, 7, 7.2, 0, 1.30, .90), C(1.80, -58, 8, 8.4, 0, 1.25, 1.70), C(2.70, -60, 8, 8.4, 0, 1.25, 1.70), C(3.10, -46, 8, 6.8, 0, 1.10, 1.00), C(4.6, -40, 8, 5.8, 0, .96, .70), munecos=[D(0, ZD, mueve=atropellado), D(.55, 2.75, mueve=se_corre((.30, 2.62), (1.30, 2.45), 1.30, 1.75))], tiembla=[(.98, .012), (H_['Rodeo'][0], .046), (H_['Rodeo'][1], .040)], tipo=FI, globos=[G(.10, .60, '¡Fiuuu!', 'el', -1), G(1.42, 2.20, '¡YIIIHA!', 'el', -1)]),
    E('La moneda', 'La_moneda', 3.0, C(0, -42, 5, 5.0, 0, 1.06, .60), C(.50, -42, 5, 5.2, 0, 1.12, .60), C(.95, -46, 6, 6.8, 0, 1.36, .90), C(1.38, -48, 7, 6.6, 0, 1.24, .95), C(1.75, -46, 8, 6.0, 0, .98, .85), C(2.2, -34, 5, 3.6, -.05, 1.06, .20), C(3.0, -32, 5, 3.4, -.05, 1.08, .20), munecos=[D(0, ZD, mueve=rebotado)], tiembla=[(1.30, .010), (H_['La_moneda'][0], .026)], tipo=FI, globos=[G(2.30, 2.90, 'Mua', 'el', -1)]),
    E('Voltereta', 'Voltereta', 2.9, C(0, -46, 8, 6.2, 0, .96, .75), C(.50, -48, 7, 6.6, 0, 1.10, .85), C(.95, -52, 7, 7.6, 0, 1.45, 1.10), C(1.42, -52, 8, 7.4, 0, 1.15, 1.20), C(1.65, -52, 11, 6.6, 0, .85, 1.35, 'd'), C(2.9, -46, 9, 6.2, 0, .88, .95), munecos=[D(0, ZD, mueve=pisado)], tiembla=[(h, .010) for h in H_['Voltereta'][:3]] + [(H_['Voltereta'][3], .060)], tipo=FI),
    E('Dinamita (gracias, Rulo)', 'Dinamita', 4.6, C(0, -42, 8, 5.8, 0, .96, .70), C(1.2, -46, 9, 5.8, .15, .84, .90), C(1.75, -40, 9, 4.8, .10, .84, .60), C(2.45, -40, 8, 4.7, .05, .86, .55), C(2.70, -46, 8, 6.2, 0, .98, .95), C(3.05, -50, 9, 7.6, 0, 1.10, 1.40), C(3.6, -48, 9, 8.0, 0, 1.12, 1.60), C(4.6, -44, 9, 7.2, 0, .98, 1.30), munecos=[D(0, ZD, mueve=dinamitado, tinte=TIZNE(H_['Dinamita'][0]))], tiembla=[(H_['Dinamita'][0], .090)], tipo=FI, globos=[G(1.90, 2.60, '¡NO, RULO, NO!', 'el', -1)]),
    # mágicos
    E('Duelo al mediodía', 'Duelo', 4.2, C(0, -40, 14, 6.6, 0, .86, .60), C(.60, -38, 5, 4.2, 0, 1.06, .20), C(1.40, -34, 3, 2.7, .0, 1.12, .12), C(1.85, -34, 3, 2.5, .0, 1.12, .12), C(2.15, -48, 15, 6.4, 0, .80, .80), C(2.62, -50, 14, 6.6, 0, .82, .90), C(2.82, -56, 9, 8.8, 0, .98, 2.10, 'd'), C(4.2, -50, 9, 8.0, 0, .92, 1.70), munecos=[D(0, ZD, mueve=duelista, tinte=TIZNE(H_['Duelo'][0], .5)), D(.24, 2.55, mueve=se_corre((.22, 2.55), (1.25, 2.50), 2.02, 2.42))], tiembla=[(H_['Duelo'][0], .070)], noche=no_(.05, .45, 3.0, 3.8, -1.0), matojo=(.70, 3.2, (3.8, -1.2), (-3.6, -1.9)), tipo=MA, globos=[G(3.05, 3.95, 'Las doce', 'el', -1)]),
    E('Espejismos', 'Espejismos', 3.6, C(0, -36, 8, 6.4, 0, .98, .70), C(.45, -34, 9, 7.6, 0, .98, .90), C(1.5, -28, 11, 8.0, 0, .92, 1.05), C(2.3, -34, 10, 7.4, 0, .92, 1.05), C(2.75, -44, 9, 7.4, 0, .98, 1.50, 'd'), C(3.6, -42, 9, 7.2, 0, .92, 1.45), munecos=[D(0, ZD, mueve=espejado)], tiembla=[(h, .012) for h in H_['Espejismos'][:4]] + [(H_['Espejismos'][4], .034)], noche=no_(.05, .5, 2.6, 3.4, -.55), tipo=MA),
    E('¡Manos arriba!', 'Manos_arriba', 3.4, C(0, -40, 7, 6.0, 0, 1.02, .65), C(.80, -42, 8, 6.0, 0, .98, .75), C(1.60, -46, 9, 6.6, 0, 1.02, 1.00), C(1.95, -46, 8, 7.4, 0, 1.36, 1.15), C(2.5, -46, 8, 6.8, 0, 1.18, 1.15), C(3.4, -44, 9, 6.4, 0, 1.0, 1.0), munecos=[D(0, ZD, mueve=pinchado)], tiembla=[(.84, .014), (H_['Manos_arriba'][0], .016), (H_['Manos_arriba'][1], .022), (H_['Manos_arriba'][2], .038)], tipo=MA, globos=[G(.18, .95, '¡MANOS ARRIBA!', 'el', -1), G(2.45, 3.10, 'Usted no, Rulo', 'el', -1)]),
    E('Espuelas de sol', 'Espuelas_de_sol', 3.4, C(0, -40, 10, 6.0, 0, .86, .70), C(.55, -38, 13, 6.2, 0, .76, .85), C(1.60, -40, 14, 6.2, 0, .72, 1.05), C(2.25, -46, 10, 6.4, 0, .84, 1.15), C(2.55, -50, 9, 7.6, 0, 1.0, 1.80, 'd'), C(3.4, -46, 9, 7.4, 0, .92, 1.70), munecos=[D(0, ZD, mueve=encerrado)], tiembla=[(.60, .008), (.80, .008), (H_['Espuelas_de_sol'][0], .024), (H_['Espuelas_de_sol'][1], .036)], tipo=MA),
    E('Remolino', 'Remolino', 3.8, C(0, -40, 8, 5.8, 0, 1.0, .50), C(1.30, -42, 8, 6.0, 0, 1.02, .65), C(2.0, -48, 8, 6.8, 0, 1.12, 1.20), C(2.6, -48, 7, 7.4, 0, 1.34, 1.30), C(3.8, -46, 9, 7.4, 0, .98, 1.55), munecos=[D(0, ZD, mueve=arremolinado)], tiembla=[(H_['Remolino'][0], .024)] + [(H_['Remolino'][0] + .12*k, .006) for k in range(1, 6)], tipo=MA),
    E('Aliento de ají', 'Aliento_de_aji', 3.6, C(0, -38, 5, 4.2, 0, 1.06, .20), C(.70, -34, 4, 3.2, 0, 1.10, .15), C(1.35, -34, 4, 3.0, 0, 1.12, .15), C(1.62, -46, 8, 5.8, 0, .92, .95, 'd'), C(2.4, -48, 8, 5.8, 0, .90, 1.05), C(2.62, -40, 6, 4.8, 0, 1.0, .60), C(3.6, -40, 7, 5.6, 0, .92, .90), munecos=[D(0, ZD, mueve=asado, tinte=TIZNE(H_['Aliento_de_aji'][0], .74, .7))], tiembla=[(H_['Aliento_de_aji'][0] - .06, .026)] + [(h, .010) for h in H_['Aliento_de_aji'][1:]], tipo=MA, globos=[G(.80, 1.42, '¡Pica!', 'el', -1), G(2.72, 3.30, '¡Agua!', 'el', -1)]),
    E('Se para el reloj', 'Se_para_el_reloj', 4.2, C(0, -36, 5, 4.0, -.10, 1.02, .30), C(.62, -34, 5, 3.2, -.12, 1.02, .35), C(1.05, -44, 11, 6.4, .20, .86, .95), C(1.95, -48, 14, 6.0, .25, .76, 1.30), C(2.65, -46, 14, 5.9, .25, .76, 1.30), C(2.95, -48, 10, 7.0, .10, 1.02, 1.45, 'd'), C(4.2, -44, 9, 6.6, .15, .90, 1.25), munecos=[D(-.16, ZD, mueve=rodeado), D(.30, ZD + .12, mueve=se_escapa)], tiembla=[(H_['Se_para_el_reloj'][0] + .07, .044)], noche=no_(.52, .62, 2.62, 2.72, .62), tipo=MA, globos=[G(.62, .98, 'Clic', 'el', -1), G(2.25, 2.68, 'Hora', 'el', -1)]),
    E('El séptimo tiro', 'Septimo_tiro', 5.0, C(0, -42, 10, 6.4, 0, .92, .80), C(1.2, -40, 13, 6.6, 0, .82, 1.00), C(2.1, -38, 13, 6.6, 0, .82, 1.00), C(2.55, -36, 5, 4.6, 0, 1.12, .40), C(2.90, -36, 5, 4.6, 0, 1.18, .40), C(3.12, -36, 4, 5.4, 0, 1.36, .45), C(3.38, -38, 6, 5.8, 0, 1.36, .60), C(3.62, -44, 10, 8.4, 0, 1.30, 1.35, 'd'), C(5.0, -40, 10, 7.6, 0, 1.0, 1.20), munecos=[D(0, ZD, mueve=septimo)], tiembla=[(h, .010) for h in H_['Septimo_tiro'][:6]] + [(H_['Septimo_tiro'][6] + .06, .100)], noche=no_(.3, 1.8, 3.7, 4.6, .62), tipo=MA, globos=[G(2.56, 3.02, '¿Seis?', 'el', -1), G(3.06, 3.50, '¡SIETE!', 'el', -1)]),
    E('¡MI SOMBRERO!', 'Rabieta', 6.0, C(0, -28, 4, 3.6, -.05, 1.06, .20), C(.90, -28, 4, 3.4, -.05, 1.04, .22), C(1.20, -38, 7, 4.4, -.05, 1.10, .10), C(1.60, -40, 8, 5.4, 0, 1.0, .60), C(2.55, -46, 9, 6.8, 0, .94, 1.15), C(3.60, -46, 10, 7.2, 0, .92, 1.25), C(3.85, -40, 6, 5.4, 0, 1.10, .70), C(4.30, -40, 6, 5.6, 0, 1.18, .70), C(4.60, -48, 9, 8.0, 0, 1.12, 1.60, 'd'), C(5.05, -92, 13, 4.2, -.05, .92, -.10), C(6.0, -104, 15, 3.6, -.05, .92, -.14), munecos=[D(0, 1.55, mueve=acusado)], tiembla=[(h, .012 + .002*j) for j, h in enumerate(H_['Rabieta'][:9])] + [(H_['Rabieta'][9] + .08, .070)], tipo=RA, globos=[G(.40, 1.10, '¡MI SOMBRERO!', 'el', -1), G(1.14, 1.72, '¿¡QUIÉN FUE!?', 'el', -1), G(5.10, 5.90, 'Ya, ya... sí, perrito', 'el', -1)]),
    # el resto
    E('Le vuela el sombrero. Abajo tenía otro', 'Golpe_fuerte', 2.0, C(0, -32, 6, 4.6, 0, 1.10, 0), C(.30, -32, 6, 4.4, 0, 1.24, 0), C(2.0, -30, 5, 4.4, 0, 1.12, 0), tiembla=[(.03, .034)], tipo=RI, sigue='Guardia_loop'),
    E('Ganó, y el truco le sale perfecto. ¿Quién lo vio?', 'Celebra', 5.6, C(0, -36, 6, 5.0, .05, 1.08, .20), C(1.6, -36, 5, 5.0, .05, 1.20, .10), C(2.2, -36, 4, 5.4, .05, 1.46, .05), C(2.9, -34, 5, 4.6, .05, 1.14, .05), C(3.6, -32, 5, 3.9, .05, 1.10, .05), C(5.6, -40, 9, 5.6, 0, .90, .60), munecos=[D(0, 1.75, mueve=tirado(-.35, 1.95, 30))], tipo=RI, globos=[G(3.10, 3.70, '¡TA-DÁ!', 'el', -1), G(4.45, 5.35, '...¿Nadie?', 'el', -1)]),
    E('Y si te pierde de vista, a otra cosa', 'Se_calma', 2.2, C(0, -34, 6, 4.6, 0, 1.06, 0), C(2.2, -28, 5, 4.0, 0, 1.08, .05), tipo=RI, sigue='Idle_loop'),
    E('Se muere como en las películas: tres veces', 'Muerte', 11.8, C(0, -30, 6, 5.0, .10, 1.0, .05), C(1.0, -28, 6, 4.6, .05, .92, .10), C(1.6, -26, 5, 4.4, 0, .82, .15), C(2.3, -24, 3, 3.6, -.05, .98, .15), C(3.0, -24, 3, 3.6, -.05, .98, .15), C(3.8, -26, 5, 4.4, 0, .82, .15), C(4.5, -24, 3, 3.6, -.05, 1.0, .15), C(5.1, -26, 5, 4.4, -.10, .90, .10), C(5.7, -28, 10, 4.6, -.15, .56, .20), C(6.6, -20, 12, 4.0, -.20, .44, .35), C(7.8, -16, 13, 3.6, -.05, .52, .30), C(8.25, -20, 8, 4.0, 0, .84, .15), C(8.55, -20, 8, 3.8, 0, .86, .15), C(9.4, -18, 10, 3.2, .02, .74, .25), C(11.8, -20, 12, 4.4, -.05, .62, .25), tiembla=[(.05, .024), (1.35, .016), (3.45, .018), (5.48, .040), (8.55, .012)], apaga=1.1, noche=lambda t: .45*suave(lim_(t, 5.4, 8.2)), tipo=RI, globos=[G(2.12, 3.02, 'Díganle a mi vieja...', 'el', -1), G(4.36, 5.06, '...que puse la ropa a lavar', 'el', -1), G(6.10, 6.75, '¿Guau?', 'rulo', -1)]),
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
def luces(g, q=0.0):
    """La tarde: la clave dorada de este lado y el sol por detrás. q: 0 a 1 la noche (luna y fogata), 0 a -1 el mediodía (el sol cae derecho)."""
    no, me = max(0.0, q), max(0.0, -q); a = taller(g, 40, 42, False); m = lambda h, n, d: hx(h)*(1 - no - me) + hx(n)*no + hx(d)*me; a['clave'] = (dire(g + 40, 42 + 34*me), m('ffe6c0', 'aebeff', 'fff6e0')*(1.62 - .72*no + .38*me)); a['relleno'] = (a['relleno'][0], m('9a90f0', '6a7ae0', 'a8c4e8')*(.36 + .10*no)); a['contraluz'] = (dire(MT.SOL[0] + 30*no, 24), m('ffb068', '7aa4ff', 'fff0d0')*(1.35 - .35*no - .7*me)); a['amb'] = (m('b8a4dc', '6470c8', 'b8cce0')*.54, m('b07c68', '3a3c74', 'c8a074')*.40); a['borde'] = m('ffd49a', '8ab8ff', 'fff4d8')*.26
    k = hx('d8a26c')*.42*(1 - .8*no); a['piso'] = dict(a['piso'], piedra=k, junta=k, oro=k, reflejo=0.0, niebla=500.0); return a
_cielos = {}
def cielo(q=0.0):
    k = round(q*16)/16
    if k not in _cielos: _cielos[k] = MT.cielo(k)
    return _cielos[k]
def mece(t, T, f):
    """Cuánto se mece cada cosa: la brisa, y un sacudón con cada temblor."""
    return 4*math.sin(TAU*(.42*t + .11*f)) + 2.5*math.sin(TAU*(.93*t + .23*f)) + sum(min(30, am*620)*math.exp(-2.4*(t - a - .04))*math.sin(TAU*1.7*(t - a - .04) + .3*f) for a, am in T if t > a + .04)

class Rodaje(AV.Rodaje):
    limpio = False          # sin rótulos ni globos (para la lámina)
    ss = 2
    def __init__(s, i):
        AV.GLB = os.environ['ARDILLA']; super().__init__(i); s.R = rotulo(s.e); s.nom = {n['name']: k for k, n in enumerate(s.a.nodos)}; s.vel = {n: v for n in s.nom for v in [velo_de(n)] if v}
        T = Image.new('RGBA', (760, 128), (242, 238, 252, 0)); d = ImageDraw.Draw(T); f = letra(48, 900); k = dict(stroke_width=4, stroke_fill=(30, 20, 44, 255)); d.text((6, 4), NIVEL, font=f, fill=(*ORO, 255), **k); a, b = TITULO.split(' '); d.text((6 + d.textlength(NIVEL, font=f) + 24, 4), a, font=f, fill=(*CLARO, 255), **k); d.text((6, 62), b, font=f, fill=(*CLARO, 255), **k); s.T = np.array(T); s.st = Estudio(W, H, ss=s.ss, R=3072)
        s.fondo = s.e.get('fondo', 'pueblo'); ab = lambda n: Escena(os.path.join(os.environ['SALIDA'], n + '.glb')); a = ab(s.fondo); s.casa = s.st.triangulos(a, a.pose('Quieto', 0), **LUZ_JUEGO); s.ropa = ab('cosas') if s.fondo == 'pueblo' else None
        q = s.e.get('tiembla', []); s.tem = [q] if isinstance(q, tuple) else q; s.glo = [(g, globo(g[2], g[2].upper() == g[2])) for g in s.e.get('globos', [])]
    def pose(s, t):
        t = t + s.e.get('ini', 0); D_ = s.a.duracion(s.e['clip']); si = 'Derrotado_loop' if s.e['clip'] == 'Muerte' else s.e.get('sigue')
        if si and t > D_: return s.a.componer(s.a.locales(si, (t - D_) % s.a.duracion(si)))
        return super().pose(t)
    def pieza_en(s, n, t): return s.pose(t)[s.nom[n]]
    def cuelga(s, t, q=0.0):
        """El molino gira, las puertas y los letreros se mecen, la fogata arde de noche y, en el duelo, pasa rodando un matojo."""
        P = s.ropa.locales(None, 0); ej = uni(MT.pol(0, 0) - MT.MOL); no = max(0.0, q)
        for k, n in enumerate(s.ropa.nodos):
            nm = n['name']; m_ = lambda f, a=1.0: a*mece(t + 3, s.tem, f)
            if nm == 'Molino': P[k][1] = cuat(rota(V(ej[0], 0, ej[2]), 62*t + 8*math.sin(t)))
            elif nm == 'Veleta': P[k][1] = cuat(giro(0, 0, 0))
            elif nm.startswith('Puerta'): P[k][1] = cuat(giro(0, (1 if nm[-1] == 'D' else -1)*(4 + m_(1 + (nm[-1] == 'D'), 1.8)), 0))
            elif nm.startswith('Letrero'): a = MT.CASAS['correo' if nm[-1] == '2' else 'saloon'][0]; P[k][1] = cuat(rota(uni(np.cross(Y_, MT.pol(a, 1, 0, 0))), m_(5 + (nm[-1] == '2'), 1.2)))
            elif nm == 'Fuego': f = max(.002, lim_(no, .25, .7)); P[k][2] = np.array([1 + .10*math.sin(t*17), 1 + .16*math.sin(t*23 + 1), 1 + .10*math.sin(t*19 + 2)])*f; P[k][1] = cuat(giro(5*math.sin(t*9), 40*math.sin(t*3), 5*math.sin(t*11)))
            elif nm == 'Matojo':
                j = s.e.get('matojo')
                if j and j[0] < t < j[1]: u = (t - j[0])/(j[1] - j[0]); a, b = V(j[2][0], 0, j[2][1]), V(j[3][0], 0, j[3][1]); d = b - a; L = float(np.linalg.norm(d)); P[k][0] = a + d*u + V(0, .24 + .22*abs(math.sin(math.pi*u*5.5)), 0); P[k][1] = cuat(rota(np.cross(Y_, uni(d)), math.degrees(L*u/.26))); P[k][2] = np.ones(3)
        return s.st.triangulos(s.ropa, s.ropa.componer(P), **LUZ_JUEGO)
    def _globos(s, U, P, cam, t):
        pos, r, u, f = cam; foc = (H/2)/math.tan(math.radians(13.0))
        for (t0, t1, _, quien, lado), im in s.glo:
            if not t0 <= t < t1: continue
            b = P[s.nom[dict(el='Cabeza', rulo='Rulo', punta='Aguijon')[quien]]]; p = b[:3, 3] + V(0, dict(el=.20, rulo=.10, punta=.05)[quien], 0); q = p - pos; z = q @ f; x, y = W/2 + (q @ r)/z*foc, H/2 - (q @ u)/z*foc; px = foc/z          # px: pixeles por metro ahí
            k = K(t, (t0, .3), (t0 + .10, 1.10, 'd'), (t0 + .18, 1.0)) if t < t1 - .12 else max(.02, (t1 - t)/.12); g = im.resize((max(2, int(im.width*k)), max(2, int(im.height*k))), Image.LANCZOS); ancla = (x + lado*(.30 if quien == 'el' else .16)*px, y); cx = ancla[0] + lado*(im.width/2 + .16*px); cy = ancla[1] - .16*px - im.height*.35; cx = min(W - im.width/2 - 14, max(im.width/2 + 14, cx)); cy = min(H - 60, max(100 + im.height/2, cy))
            L = Image.new('RGBA', (W*2, H*2), (48, 26, 40, 0)); d = ImageDraw.Draw(L); bx, by = cx - lado*min(im.width*.30, im.width/2 - 24)*k, cy + im.height*.22*k; n = uni(V(ancla[0] - bx, ancla[1] - by, 0)); m = V(-n[1], n[0], 0); pu = V(bx, by, 0) + n*min(np.hypot(ancla[0] - bx, ancla[1] - by), 95)*k
            for an, co, ad in ((15*k, (48, 26, 40, 255), 0), (10.5*k, (255, 251, 240, 255), 7*k)): a, c, e_ = V(bx, by, 0) + m*an, V(bx, by, 0) - m*an, pu - n*ad; d.polygon([(2*v[0], 2*v[1]) for v in (a, c, e_)], fill=co)
            L = L.resize((W, H), Image.LANCZOS); L2 = Image.new('RGBA', (W, H), (0, 0, 0, 0)); L2.paste(g, (int(cx - g.width/2), int(cy - g.height/2))); s._pega(U, np.array(Image.alpha_composite(L, L2)), 0, 0, 1.0)
    def cuadro(s, t):
        e = s.e; P = s.pose(t); vel = [k for k in s.vel if np.linalg.norm(P[s.nom[k]][:3, :3], axis=0).min() > .02]; otros = []; av = s.avance(t); no = float(e['noche'](t)) if callable(e.get('noche')) else 0.0
        for q in e.get('munecos', []):
            L = s.m.locales(None, 0); x, z = q['p']; M = q['mueve'](s, t) if q.get('mueve') else None
            if isinstance(M, str): continue
            if M is None: bx, bz = bamboleo(t, q['golpes']); L[s.ix['Palo']][1] = cuat(giro(-min(88, bx), 0, bz)); M = M4(cara_a(x, z), V(x, 0, z))
            M = M @ np.diag([ES, ES, ES, 1.0]); tr = s.st.triangulos(s.m, {k: M @ v for k, v in s.m.componer(L).items()}, **LUZ_JUEGO)
            if q.get('tinte'): co, w = q['tinte'](t); tr = (tr[0], tr[1]*(1 - w) + (tr[1].mean(1, keepdims=True)*.6 + .4*tr[1])*np.where(co <= .04045, co/12.92, ((co + .055)/1.055)**2.4)*1.9*w, *tr[2:])
            otros.append(s.st.sobre_piso(tr))
        c, g = s.cam(t); f = c['foco']; dz = -(av - .5*e['vel']*e['dur']) if e.get('vel') else 0.0; D_ = np.array([0, 0, dz]); cam = camara(**c)
        PL_ = [(MT.FOG + V(0, .38, 0), hx('ff9238')*1.5*lim_(no, .25, .7)*(1 + .10*math.sin(t*19) + .06*math.sin(t*31)), 1.0, 3.0)] if no > .25 and s.ropa else []; ge = s.cuelga(t, no) if s.ropa else None
        def foto(oc):
            L = [s.st.sobre_piso(s.st.triangulos(s.a, P, ocultar=oc, **LUZ_JUEGO))] + otros; q = [np.full(len(x[0]), .6) for x in L]; casa = (s.casa[0] + D_, *s.casa[1:]) if dz else s.casa
            for x in (casa, ge, cielo(no)):          # el escenario recibe sombras pero no las hace
                if x is not None: L.append(x); q.append(np.full(len(x[0]), -1.0))
            s.st.sin_sombra = np.concatenate(q); return s.st.dibujar(L, cam, fov=26, amb=luces(g, no), luces=PL_, centro=(f[0], .8, max(-.4, min(2.2, f[2]))), radio=4.6 if c['distancia'] > 7.5 else (4.0 if c['distancia'] > 5.9 else 2.9), vineta=.26, glow=1.0)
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
        import pistolero_sonido as S; S.junta(a[1])
    elif a[0] == 'tira': tira(int(a[1]), float(a[2]), a[3], *[int(x) for x in a[4:]])
    else:
        sys.argv = [AV.__file__] + a; exec(compile(open(AV.__file__).read().split("if __name__ == '__main__':")[1].replace('\n    ', '\n'), AV.__file__, 'exec'), vars(AV))
