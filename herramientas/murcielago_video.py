"""Video del Murciélago dramático: sus gracias, sus marchas, los 16 ataques (8 físicos y 8 mágicos), la rabieta por el 3 y su gran muerte.
Los muñecos de práctica actúan: es lo que cuenta cuánto dolió cada golpe. El escenario es la torre de la Fortaleza del Huargo, de noche.

Uso: prueba <escena> <t,t,..> [salida.jpg] | mirar <salida.jpg> [escenas] | tira <escena> <por segundo> <salida.jpg> | rodar [escenas] | junta <salida.mp4>
     MURCIELAGO=<modelo.glb>  SALIDA=<carpeta>  MURCI_CLIPS=<carpeta con c_<Clip>.glb> (para probar un solo clip)
"""
import math, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault('ARDILLA', os.environ.get('MURCIELAGO', os.path.join(RAIZ, 'arte3d/pruebas/murcielago/Murcielago_dramatico.glb'))); os.environ.setdefault('SALIDA', '/tmp/murcielago_video')
import estudio_piel
import ardilla_video as AV
from ardilla_video import C, E, ks, bamboleo
from lamina_personaje import *
from estudio import hx, dire
from actor import suave
from prismas import *
import murcielago_torre as MT
import murcielago_ataques as A
import murcielago_clips as PC
from murcielago_ataques import GOLPES, K, ZT, ZA, ZN, ZC, CB, CS_, CJ_, CR, CL_, CQ, CM, CJ, COL, RAS
from murcielago_efectos import VELOS
for n_ in ('torre', 'muralla'):          # el escenario se arma solo la primera vez
    if not os.path.exists(os.path.join(os.environ['SALIDA'], n_ + '.glb')): os.makedirs(os.environ['SALIDA'], exist_ok=True); getattr(MT, n_)(os.path.join(os.environ['SALIDA'], n_ + '.glb'))
NIVEL, TITULO = 'Nv 19', 'MURCIÉLAGO DRAMÁTICO'; TAU = 2*math.pi; CEN = V(0, .42, 0); Y_ = V(0, 1, 0)          # CEN: el centro del muñeco


# ------------------------------------------------------------------------------ cómo actúan los muñecos
def lim_(t, a, b): return min(1.0, max(0.0, (t - a)/(b - a)))
def arco(a, b, u, alto): a, b = np.asarray(a, float), np.asarray(b, float); return a*(1 - u) + b*u + V(0, 4*alto*u*(1 - u), 0)
def rota(eje, g): return eje_giro(uni(np.asarray(eje, float)), math.radians(g))
def M4(R, p): M = np.eye(4); M[:3, :3] = R; M[:3, 3] = p; return M
def lugar_m(c, R=np.eye(3), s=(1, 1, 1)):
    M = np.eye(4); M[:3, :3] = R @ np.diag(np.asarray(s, float)); M[:3, 3] = np.asarray(c, float) - M[:3, :3] @ CEN; return M
def cara_a(x, z): return ry(math.atan2(-x, -z))          # mirando al conde
R0 = cara_a(0, 1)
def vuela(t, t0, T, a, b, alto, eje, g, R0=R0, rebote=.22):
    """Sale volando de a, da vueltas y queda tirado en b (g termina acostado: 80 de más), con dos rebotes."""
    u = min(1, max(0, (t - t0)/T)); c = arco(a, b, u, alto); q = g*u; w = t - t0 - T
    if w > 0: c = c + V(0, rebote*abs(math.sin(math.pi*w/.26))*math.exp(-6*w), 0); q = g + 7*math.exp(-6*w)*math.sin(TAU*3*w)
    return lugar_m(c, rota(eje, q) @ R0)
def aplastado(t, t0, t1, c, R=R0, k=.12, ancho=None):
    h = K(t, (t0 - .02, 1), (t0 + .02, k), (t1, k), (t1 + .10, 1.35, 'd'), (t1 + .20, .82), (t1 + .30, 1.08), (t1 + .40, 1)); y = .30*math.sin(math.pi*min(1, max(0, (t - t1)/.26)))*(t > t1); w = 1/math.sqrt(h) if ancho is None else 1 + (ancho - 1)*(1 - h)/(1 - k); M = np.eye(4); M[:3, :3] = R @ np.diag([w, h, w]); M[:3, 3] = V(c[0], y + .005, c[2]); return M
D = lambda x, z, golpes=(), **k: dict(p=(x, z), golpes=list(golpes) if not callable(golpes) else golpes, **k)
G_ = lambda c, *f: [(a, *q) for a, q in zip(GOLPES[c], f)]
def pie_(z, g=0.0, lado=0.0, x=0.0, y=0.0, yaw=0.0): return M4(rota((1, 0, 0), g) @ rz(math.radians(lado)) @ ry(math.radians(yaw)) @ R0, V(x, y, z))
def cae(t, t0, z, x=0.0, g=86, yaw=0.0): return M4(rota((1, 0, 0), K(t, (t0, 0), (t0 + .30, g, 'a'), (t0 + .38, g - 11, 'd'), (t0 + .48, g), (99, g))) @ ry(math.radians(yaw)) @ R0, V(x, 0, z))
def tirado(x, z, yaw, g=84): return lambda s, t: lugar_m(V(x, .17, z), ry(math.radians(yaw)) @ rota((1, 0, 0), g))
def tiembla_(t, f=13, a=2.0): return a*math.sin(TAU*f*t)

def ensartado(s, t): h = GOLPES['Estocada'][2]; return None if t < h else vuela(t, h, .56, V(0, .42, ZT), V(.35, .17, 3.0), .60, (1, 0, -.2), 440)
XC = -.40
def toro(s, t):
    """Escarba, embiste, pasa de largo por debajo de la capa, se queda buscándolo... y lo pinchan por detrás."""
    H = GOLPES['Capotazo']; h = H[1]
    if t < .30: return pie_(2.30, 0, 0, XC)
    if t < .84: return pie_(2.30 + .05*math.sin(TAU*3.6*t), -15*suave((t - .30)/.15), 5*math.sin(TAU*3.6*t), XC, .03*abs(math.sin(TAU*1.8*t)))
    if t < 1.46: u = lim_(t, .84, 1.46); z = 2.30 - 3.22*(u**1.5); return pie_(z, -30*(1 - .6*lim_(t, 1.3, 1.46)), 7*math.sin(TAU*4*t), XC + .14*u, .10*abs(math.sin(TAU*3.4*(t - .84))))
    if t < h: return pie_(-.92, 0, 4*math.sin(TAU*3*t), XC + .14, 0, 46*math.sin(TAU*2.2*(t - 1.46)))
    return vuela(t, h, .74, V(XC + .14, .42, -.92), V(-1.05, .17, -2.7), 1.25, (-1, .3, .2), 800)
def atornillado(s, t):
    """El taladro lo enrosca en el piso: queda hasta el cuello, dando vueltas."""
    H = GOLPES['Taladro']
    if t < .9: return None
    if t < H[0]: return pie_(ZT, 12*suave((t - .9)/.2), tiembla_(t, 12, 2.4)*(t > 1.2))
    y = -K(t, (H[0], 0), (H[0] + .06, .10), (H[1], .12), (H[1] + .06, .24), (H[2], .26), (H[2] + .06, .37), (H[3], .39), (H[3] + .06, .50, 'd'), (9, .50)); g = K(t, (H[0], 0), (H[3], 1500), (H[3] + .7, 1980, 'd'), (9, 1980)); return M4(rz(math.radians(9*math.exp(-1.6*max(0, t - H[3]))*math.sin(TAU*1.6*t)*(t > H[3]))) @ ry(math.radians(g)) @ R0, V(0, y, ZT))
def abrazado(s, t):
    if t < .55: return pie_(ZN, 9*suave((t - .2)/.2), tiembla_(t)*(t > .3))
    if t < 2.00: return 'nada' if t > .82 else pie_(ZN, 9, tiembla_(t))
    g = 40*math.exp(-1.6*(t - 2.0)); return M4(rota((1, 0, .3), K(t, (2.0, 0), (2.72, 4), (3.02, 86, 'a'), (3.10, 76, 'd'), (3.2, 86), (9, 86))) @ rz(math.radians(13*math.sin(TAU*1.5*(t - 2.0))*(t < 2.8))) @ ry(math.radians(700*suave((t - 2.0)/.9))) @ R0, V(0, 0, ZN + .10))
def aplanado(s, t): h = GOLPES['Ataudazo'][0]; return pie_(ZA, 10*suave((t - .5)/.2), tiembla_(t)*(t > .55)) if t < h - .02 else aplastado(t, h, 3.62, V(0, 0, ZA), k=.09, ancho=1.75)
def encajonado(s, t):
    """Adentro de la caja no hay nadie: cae del cielo cuando ya se fueron todos."""
    H = GOLPES['Caja_espadas']
    if t < H[0] - .02: return pie_(CJ[2] + .02, 5*suave((t - .3)/.2), tiembla_(t, 12, 2)*(t > .35))
    if t < 3.36: return 'nada'
    c = V(.20, 0, 2.15); u = lim_(t, 3.36, 3.74); w = max(0, t - 3.74); return lugar_m(c + V(0, .17 + 3.4*(1 - u*u) + .30*abs(math.sin(math.pi*w/.28))*math.exp(-5*w), 0), rota((1, 0, .3), 84 + 360*(1 - u)) @ R0)
def curioso(s, t):
    h = GOLPES['Finge'][0]; z = K(t, (.95, 1.95), (1.20, 1.62), (1.30, 1.62), (1.55, 1.30), (1.62, 1.30), (1.80, ZC + .04), (9, ZC + .04)); y = .05*abs(math.sin(TAU*2.6*t))*(.95 < t < 1.8)
    if t < h: return pie_(z, -K(t, (1.70, 0), (1.90, 26), (2.05, 26), (h, 12)), 6*math.sin(TAU*1.3*t)*(.95 < t < 1.8), .06, y)
    return vuela(t, h, .92, V(.06, .42, ZC), V(.5, .17, 3.5), 1.65, (1, 0, -.3), 1160)
def arrollado(i):
    h, a = GOLPES['Rasante'][i], RAS[i]; b = V((-1.5, 1.6, -1.1)[i], .17, (.9, 2.3, 3.4)[i]); return lambda s, t: None if t < h else vuela(t, h, .60, a + V(0, .42, 0), b, (.75, .95, 1.15)[i], ((.3, 0, 1), (.3, 0, -1), (1, 0, .4))[i], 440)
def asustado(s, t):
    """Lo mira morirse; cuando se levanta, se arrepiente de haber venido."""
    H = GOLPES['Un_tres']
    if t < 1.62: return pie_(1.55, -8*suave((t - .7)/.3), 5*math.sin(TAU*1.2*t)*(t > .7))
    if t < H[0]: return pie_(1.55 + .35*suave((t - 1.7)/.6), 13*suave((t - 1.66)/.12), tiembla_(t, 14, 3), 0, .10*math.sin(math.pi*lim_(t, 1.62, 1.82)))
    if t < H[2]: return pie_(1.90 + .40*lim_(t, H[0], H[2]), 24 + 14*math.exp(-9*(t - (H[0] if t < H[1] else H[1]))), tiembla_(t, 14, 5))
    return vuela(t, H[2], .66, V(0, .42, 2.30), V(-.4, .17, 4.2), 1.05, (1, 0, .3), 440)
def mordido(s, t):
    H = GOLPES['Bandada']
    if t < H[0] - .1: return pie_(CB[2], 6*suave((t - .5)/.2), tiembla_(t, 12, 2)*(t > .55))
    if t < H[4]: k = sum(t >= h for h in H); q = max([h for h in H if h <= t], default=H[0] - .1); return pie_(CB[2], 9*math.exp(-6*(t - q))*(1 if k % 2 else -1), 24*math.exp(-6*(t - q))*(-1)**k + 4*math.sin(TAU*5*t), 0, .10*math.sin(math.pi*lim_(t, H[0], H[4])), 760*lim_(t, H[0] - .1, H[4]))
    return vuela(t, H[4], .60, CB + V(0, .46, 0), CB + V(.7, -.0, 1.3)*V(1, 0, 1) + V(0, .17, 0), .8, (1, 0, -.5), 440)
def zarpado(s, t):
    H = GOLPES['Sombra']
    if t < 1.0: return None
    if t < H[2]: a = 11*suave((t - 1.05)/.3); return M4(rota((1, 0, 0), a + sum(q*math.exp(-3.4*(t - h))*math.sin(TAU*2.6*(t - h)) for h, q in zip(H[:2], (26, 26)) if t >= h)) @ rz(math.radians(tiembla_(t, 13, 2.4) + sum(q*math.exp(-3.0*(t - h))*math.sin(TAU*2.2*(t - h)) for h, q in zip(H[:2], (46, -52)) if t >= h))) @ R0, CS_)
    return vuela(t, H[2], .66, CS_ + V(0, .42, 0), CS_*V(1, 0, 1) + V(1.3, .17, 1.5), 1.05, (1, 0, -.7), 800)
def chupado(s, t):
    H = GOLPES['Brindis']; z = CJ_[2]
    if t < H[0]: return pie_(z, 8*suave((t - 1.05)/.15), 0)
    if t < 2.75: q = max(h for h in H if h <= t); return M4(rz(math.radians(20*math.exp(-6*(t - q))*math.sin(TAU*4*(t - q)) + 3*math.sin(TAU*9*t))) @ R0 @ np.diag([1 - .20*lim_(t, H[0], 2.4)]*1 + [1 + .06*lim_(t, H[0], 2.4), 1 - .20*lim_(t, H[0], 2.4)]), V(0, 0, z))
    M = cae(t, 2.75, z); M[:3, :3] = M[:3, :3] @ np.diag([.80, 1.06, .80]); return M
def amarrado(s, t):
    H = GOLPES['Serenata']; z = CR[2]
    if t < .95: return None
    if t < H[5]: q = max([h for h in H if h <= t], default=t); k = sum(t >= h for h in H); return pie_(z, 0, 9*math.exp(-7*(t - q))*(-1)**k*math.cos(TAU*4*(t - q)) + 2.0*math.sin(TAU*9*t), 0, .05*math.sin(math.pi*min(1, (t - q)/.2)))
    u = lim_(t, H[5], H[5] + .9); return M4(ry(math.radians(1800*(1 - (1 - u)**2))) @ R0, V(0, 0, z)) if t < H[5] + .9 else M4(ry(math.radians(1800)) @ rota((1, 0, .4), K(t, (H[5] + .9, 0), (H[5] + 1.05, -9), (H[5] + 1.32, 86, 'a'), (H[5] + 1.40, 76, 'd'), (H[5] + 1.5, 86), (9, 86))) @ R0, V(0, 0, z))
def lampareado(s, t):
    h = GOLPES['Lampara'][0]
    if t < h - .02: return M4(ry(math.radians(0)) @ rota((1, 0, 0), K(t, (.9, 0), (1.05, 6), (1.20, 0), (1.42, 0), (1.56, 24), (h, 24))) @ R0, V(0, 0, CL_[2]))
    return aplastado(t, h, 9.0, CL_, k=.13, ancho=1.9)
def llevado(s, t):
    """Se lo lleva la ola, gira en la espuma y queda estilando."""
    h = GOLPES['Lagrimas'][0]
    if t < h: return pie_(CQ[2], 14*suave((t - 1.5)/.3), tiembla_(t, 13, 2.4)*(t > 1.45), 0, .0)
    u = lim_(t, h, h + 1.0); z = CQ[2] + 2.75*(1 - (1 - u)**1.7); y = .17 + .42*math.sin(math.pi*min(1, u*1.02)) + .10*math.sin(TAU*2*u)*(1 - u); return lugar_m(V(.45*u, max(.17, y), z), ry(math.radians(420*u)) @ rota((1, 0, .3), 84*lim_(t, h, h + .18) + 24*math.sin(TAU*1.6*u)*(1 - u)) @ R0)
def alunado(s, t):
    """La luz lo levanta, lo da vueltas y lo suelta de cabeza."""
    H = GOLPES['Luna_roja']; y = K(t, (1.30, 0), (H[0], .16), (H[4], .92, 's'), (3.02, 1.02), (H[5], 0, 'a')); z = CM[2]
    if t < 1.30: return pie_(z, 9*suave((t - 1.0)/.2), tiembla_(t, 12, 2))
    if t < H[5]: q = max([h for h in H if h <= t], default=t); return lugar_m(CM + V(0, .42 + y, 0), ry(math.radians(420*lim_(t, 1.30, H[5]))) @ rota((1, 0, .3), 14*math.sin(TAU*.8*(t - 1.3)) + 172*lim_(t, 2.55, 3.05)) @ rz(math.radians(24*math.exp(-6*(t - q))*math.sin(TAU*4*(t - q)))) @ R0)
    w = t - H[5]; return lugar_m(CM + V(.25*lim_(t, H[5], H[5] + .5), .17 + .42*abs(math.sin(math.pi*w/.34))*math.exp(-3.6*w), .55*lim_(t, H[5], H[5] + .7)), rota((1, 0, .3), 172 - 88*lim_(t, H[5], H[5] + .3)) @ R0)
TOPE = 1.05
def rebotando(s, t):
    """De tubo en tubo, como una pelota; el acorde final lo manda a la luna."""
    H = GOLPES['Tocata']; P = [COL[i] for i in range(7)] + [COL[0]]
    if t < H[0]: return pie_(P[0][2], K(t, (.55, 0), (.72, 14), (H[0], 6)), tiembla_(t, 12, 2)*(t > .6), P[0][0])
    k = max(i for i, h in enumerate(H) if h <= t); n = 2.0
    if k < len(H) - 1:
        T_ = H[k + 1] - H[k]; u = (t - H[k])/T_; a, b = P[k], P[k + 1]; al = max(.35, 1.05*min(1.0, T_/.7)*.95); c = arco(a + V(0, .42, 0), b + V(0, .30, 0), u, al*1.15); return lugar_m(c, rota((1, .2, (-1)**k*.6), 360*(1 + (T_ > .5))*u) @ R0)
    return vuela(t, H[-1], 1.35, P[-1] + V(0, .42, 0), V(1.1, .17, 3.4), 3.4, (1, .3, -.3), 1880, rebote=.34)


# ------------------------------------------------------------------------------ guion
FI, MA, RA, RI = ('FÍSICO', (226, 82, 58)), ('MÁGICO', (150, 92, 236)), ('RABIETA', (236, 120, 30)), None
H_ = GOLPES
ESCENAS = [
    E('El conde', 'Idle_loop', 4.4, C(0, -26, 4, 2.40, -.34, .78, -.12), C(1.5, -24, 4, 2.85, -.44, .68, -.18), C(4.4, -18, 5, 3.35, -.50, .60, -.16), titulo=True, tipo=RI, ini=.4),
    E('¡Una luciérnaga! Para él, el SOL', 'Luciernaga', 5.6, C(0, -20, 5, 3.2, .05, .66, 0), C(1.4, -16, 4, 2.7, .08, .76, .05), C(2.3, -20, 5, 3.4, 0, .60, 0), C(3.2, -22, 7, 2.9, 0, .52, -.05), C(4.4, -22, 6, 2.5, 0, .56, -.02), C(5.6, -20, 5, 3.0, 0, .62, 0), tipo=RI),
    E('Ve «sangre» y se desmaya (es jugo de frutilla)', 'Sangre', 5.4, C(0, -20, 5, 2.9, 0, .66, 0), C(1.2, -14, 4, 2.2, 0, .74, .05), C(2.2, -18, 5, 2.9, 0, .60, 0), C(3.4, -24, 6, 2.7, -.05, .56, 0), C(5.4, -20, 5, 3.0, 0, .62, 0), tipo=RI),
    E('Ensaya la vuelta de capa', 'Capa', 4.2, C(0, -18, 6, 3.3, 0, .62, 0), C(1.5, -20, 7, 3.6, 0, .60, 0), C(2.6, -18, 6, 3.4, 0, .60, 0), C(4.2, -16, 4, 2.8, 0, .68, 0), tipo=RI),
    E('Duerme parado, con su frutilla de peluche', 'Duerme_loop', 3.0, C(0, -34, 5, 3.9, 0, .80, 0), C(3.0, -26, 4, 3.2, 0, .82, 0), tipo=RI),
    E('Al acecho, discretísimo', 'Caminar_loop', 2.4, C(0, -62, 6, 3.4, 0, .62, 0), C(2.4, -34, 5, 3.0, 0, .64, 0), vel=PC.AVANCE['Caminar_loop'], tipo=RI, fondo='muralla'),
    E('Corre: primero la copa', 'Correr_loop', 1.8, C(0, -72, 6, 3.7, 0, .58, 0), C(1.8, -46, 6, 3.4, 0, .60, 0), vel=PC.AVANCE['Correr_loop'], tipo=RI, fondo='muralla'),
    E('Vuela', 'Volar_loop', 2.0, C(0, -78, 3, 4.2, 0, .86, 0), C(2.0, -42, 6, 3.9, 0, .84, 0), vel=PC.AVANCE['Volar_loop'], tipo=RI, fondo='muralla'),
    E('¡Te vio!', 'Te_vio', 2.5, C(0, -18, 4, 2.6, .05, .72, .05), C(.45, -14, 3, 2.1, .05, .80, .10, 'd'), C(1.3, -18, 4, 2.7, 0, .68, .05), C(1.7, -26, 5, 3.4, 0, .62, .05, 'd'), C(2.5, -28, 5, 3.4, 0, .62, .05), tiembla=(.30, .010), tipo=RI),
    E('Tres estocadas y a fondo', 'Estocada', 2.6, C(0, -46, 7, 3.9, 0, .56, .50), C(.8, -50, 7, 3.7, 0, .54, .60), C(1.28, -52, 7, 4.2, 0, .54, .75, 'd'), C(1.9, -38, 5, 3.6, 0, .60, .40), C(2.6, -28, 5, 3.0, 0, .64, .10), munecos=[D(0, ZT, G_('Estocada', (15, -8), (17, 10)), mueve=ensartado)], tiembla=[(H_['Estocada'][0], .008), (H_['Estocada'][1], .009), (H_['Estocada'][2], .022)], tipo=FI),
    E('¡Olé!', 'Capotazo', 3.7, C(0, -26, 9, 5.0, -.10, .56, .70), C(.84, -30, 9, 4.7, -.12, .56, .55), C(1.35, -48, 9, 4.4, -.15, .54, .0), C(1.75, -82, 7, 4.2, -.15, .54, -.45), C(2.3, -34, 7, 4.2, -.05, .62, -.10), C(2.7, -18, 4, 3.0, 0, .70, 0), C(3.7, -18, 4, 3.0, 0, .68, 0), munecos=[D(XC, 2.30, mueve=toro)], tiembla=[(H_['Capotazo'][1], .018)], tipo=FI),
    E('Taladro de capa', 'Taladro', 3.9, C(0, -46, 6, 4.0, 0, .70, .45), C(.7, -48, 3, 4.5, 0, 1.02, .70), C(1.45, -46, 3, 4.2, 0, 1.02, .85), C(1.70, -50, 9, 4.0, 0, .62, .85, 'd'), C(2.2, -50, 9, 4.2, 0, .62, .75), C(3.0, -40, 7, 3.8, 0, .56, .50), C(3.9, -36, 7, 3.7, 0, .56, .45), munecos=[D(0, ZT, mueve=atornillado)], tiembla=[(h, .016) for h in H_['Taladro']], tipo=FI),
    E('Abrazo con mordisco (¡puaj!)', 'Abrazo', 3.9, C(0, -46, 7, 4.2, 0, .62, .50), C(.5, -46, 6, 4.4, 0, .72, .50), C(.9, -44, 6, 3.3, 0, .62, .50), C(1.9, -42, 6, 3.2, 0, .62, .50), C(2.3, -30, 5, 3.3, 0, .64, .35), C(3.9, -28, 5, 3.3, 0, .60, .35), munecos=[D(0, ZN, mueve=abrazado)], tiembla=[(h, .012) for h in H_['Abrazo']], tipo=FI),
    E('Ataudazo', 'Ataudazo', 4.1, C(0, -46, 7, 4.2, 0, .66, .40), C(.80, -46, 4, 4.6, 0, .92, .35), C(1.14, -48, 8, 4.0, 0, .54, .50, 'd'), C(1.9, -56, 6, 3.4, 0, .56, .50), C(3.1, -54, 6, 3.3, 0, .58, .50), C(4.1, -42, 6, 3.7, 0, .56, .45), munecos=[D(0, ZA, mueve=aplanado)], tiembla=[(H_['Ataudazo'][0], .050)], tipo=FI),
    E('La caja de las espadas', 'Caja_espadas', 4.6, C(0, -48, 7, 4.8, 0, .74, .60), C(.9, -50, 7, 4.5, 0, .76, .65), C(2.0, -46, 7, 4.4, 0, .76, .65), C(2.9, -40, 7, 4.6, 0, .78, .70), C(3.5, -40, 7, 5.0, 0, .74, .95), C(4.6, -38, 7, 4.9, 0, .62, .95), munecos=[D(0, CJ[2], mueve=encajonado)], tiembla=[(h, .012) for h in H_['Caja_espadas'][:4]] + [(H_['Caja_espadas'][4], .016), (3.74, .018)], tipo=FI),
    E('Se hace el muerto', 'Finge', 4.1, C(0, -36, 7, 3.9, 0, .56, .50), C(.9, -40, 8, 3.9, 0, .48, .60), C(1.75, -40, 8, 3.0, 0, .46, .45), C(1.98, -40, 8, 2.9, 0, .46, .45), C(2.18, -48, 6, 4.6, 0, .82, .70, 'd'), C(2.9, -36, 5, 4.0, 0, .66, .45), C(4.1, -24, 5, 3.2, 0, .64, .05), munecos=[D(.06, 1.95, mueve=curioso)], tiembla=[(H_['Finge'][0], .026)], tipo=FI),
    E('Vuelo rasante', 'Rasante', 3.3, C(0, -44, 9, 5.4, 0, .56, 1.0), C(.6, -48, 9, 5.4, 0, .56, 1.1), C(1.1, -54, 8, 6.3, 0, .86, 1.5), C(1.55, -50, 6, 6.4, 0, 1.12, 1.4), C(1.85, -46, 6, 5.8, 0, .96, 1.0), C(2.4, -34, 6, 4.0, 0, .66, .30), C(3.3, -30, 5, 3.4, 0, .64, .10), munecos=[D(RAS[i][0], RAS[i][2], mueve=arrollado(i)) for i in range(3)], tiembla=[(h, .016) for h in H_['Rasante']], tipo=FI),
    E('¿¡Le pusieron un TRES!?', 'Un_tres', 5.0, C(0, -36, 6, 4.0, 0, .58, .55), C(.9, -30, 7, 3.2, 0, .50, .20), C(1.5, -26, 6, 2.4, -.08, .58, .05), C(1.95, -24, 4, 2.5, -.03, .72, .05, 'd'), C(2.45, -26, 4, 2.9, 0, .72, .10), C(2.66, -40, 9, 5.2, 0, .70, .70, 'd'), C(3.4, -42, 9, 5.4, 0, .66, .85), C(4.0, -26, 5, 3.0, 0, .66, .05), C(5.0, -24, 5, 2.9, 0, .66, .05), munecos=[D(0, 1.55, mueve=asustado)], tiembla=[(h, .034) for h in H_['Un_tres']], tipo=RA),
    E('Bandada', 'Bandada', 4.0, C(0, -42, 7, 4.4, 0, .62, .60), C(.6, -44, 8, 4.8, 0, .66, .80), C(2.1, -48, 9, 4.8, 0, .62, 1.05), C(2.8, -40, 7, 4.4, 0, .70, .50), C(3.4, -26, 5, 3.0, 0, .70, .05), C(4.0, -24, 5, 3.0, 0, .66, .05), munecos=[D(0, CB[2], mueve=mordido)], tiembla=[(h, .010) for h in H_['Bandada']], tipo=MA),
    E('Que pelee su sombra', 'Sombra', 4.6, C(0, -36, 8, 4.3, .10, .56, .60), C(.95, -40, 10, 5.0, .10, .56, .85), C(1.35, -40, 7, 5.8, .15, .92, .90, 'd'), C(2.6, -44, 7, 5.6, .15, .84, 1.0), C(3.1, -34, 6, 4.4, .10, .78, .50), C(4.6, -28, 5, 3.4, 0, .64, .10), munecos=[D(CS_[0], CS_[2], mueve=zarpado)], tiembla=[(1.12, .014)] + [(h, .022) for h in H_['Sombra']], tipo=MA),
    E('¡A su salud!', 'Brindis', 4.0, C(0, -36, 5, 3.6, 0, .66, .40), C(.8, -36, 5, 3.3, 0, .68, .35), C(1.2, -46, 7, 4.8, 0, .72, .75, 'd'), C(2.1, -48, 7, 4.6, 0, .66, .85), C(2.9, -38, 6, 3.8, 0, .62, .55), C(4.0, -26, 5, 3.0, 0, .66, .10), munecos=[D(0, CJ_[2], mueve=chupado)], tiembla=[(h, .012) for h in H_['Brindis']], tipo=MA),
    E('Serenata para araña y espada', 'Serenata', 4.5, C(0, -26, 5, 2.7, -.05, .72, .10), C(.7, -28, 5, 2.9, -.05, .70, .15), C(1.2, -44, 7, 4.4, 0, .60, .65), C(2.4, -46, 7, 4.2, 0, .58, .70), C(2.75, -46, 7, 4.8, 0, .62, .75, 'd'), C(4.5, -34, 6, 3.7, 0, .60, .50), munecos=[D(0, CR[2], mueve=amarrado)], tiembla=[(h, .009) for h in H_['Serenata'][:5]] + [(H_['Serenata'][5], .026)], tipo=MA),
    E('La lámpara', 'Lampara', 4.3, C(0, -34, 5, 3.7, .05, .66, .35), C(1.0, -38, 5, 4.0, 0, .66, .55), C(1.60, -40, 5, 4.4, 0, .80, .65), C(1.76, -44, 9, 4.6, 0, .58, .80, 'd'), C(2.6, -40, 7, 4.2, 0, .58, .65), C(4.3, -32, 6, 3.6, 0, .60, .45), munecos=[D(0, CL_[2], mueve=lampareado)], tiembla=[(H_['Lampara'][0], .048), (H_['Lampara'][1], .012), (H_['Lampara'][2], .012)], tipo=MA),
    E('Mar de lágrimas', 'Lagrimas', 4.7, C(0, -32, 5, 3.1, 0, .60, .10), C(.9, -34, 6, 3.4, 0, .54, .30), C(1.7, -42, 10, 5.2, 0, .54, .90), C(2.2, -48, 10, 6.2, 0, .60, 1.35, 'd'), C(3.1, -46, 9, 5.8, 0, .54, 1.40), C(3.8, -30, 6, 3.4, 0, .58, .15), C(4.7, -26, 5, 3.0, 0, .62, .05), munecos=[D(0, CQ[2], mueve=llevado)], tiembla=[(H_['Lagrimas'][0], .034)], tipo=MA),
    E('Luna de sangre', 'Luna_roja', 5.0, C(0, -28, 4, 3.6, .05, .72, .20), C(.8, -32, 4, 5.4, .20, .92, .50), C(1.6, -36, 6, 5.9, .15, .84, .75), C(2.8, -42, 6, 5.7, .10, .86, .85), C(3.3, -44, 7, 5.6, .10, .74, .90, 'd'), C(4.1, -32, 5, 4.6, .05, .74, .40), C(5.0, -26, 5, 3.4, 0, .66, .10), munecos=[D(0, CM[2], mueve=alunado)], tiembla=[(h, .009) for h in H_['Luna_roja'][:5]] + [(H_['Luna_roja'][5], .040)], tinte=lambda t: suave((t - .45)/.7)*(1 - suave((t - 3.9)/.7)), tipo=MA),
    E('Tocata y fuga', 'Tocata', 6.6, C(0, -34, 6, 3.7, 0, .68, .15), C(.45, -36, 6, 4.4, 0, .82, .10), C(1.0, -44, 9, 5.6, .10, .90, .50), C(2.0, -50, 9, 5.6, .15, .92, .75), C(2.35, -40, 8, 5.2, .10, .92, .55), C(3.5, -52, 10, 5.8, .15, .95, .80), C(4.10, -52, 10, 5.7, .15, .95, .80), C(4.26, -54, 9, 7.2, .15, 1.30, .85, 'd'), C(5.2, -46, 9, 6.2, .10, .90, .85), C(5.8, -38, 7, 5.0, .05, .72, .75), C(6.6, -32, 6, 4.0, 0, .64, .40), munecos=[D(COL[0][0], COL[0][2], mueve=rebotando)], tiembla=[(.45, .014)] + [(h, .018) for h in H_['Tocata'][:7]] + [(H_['Tocata'][7], .062), (5.55, .022)], tipo=MA),
    E('Si le pegan fuerte... actúa', 'Golpe_fuerte', 2.3, C(0, -30, 5, 3.4, 0, .62, .05), C(.9, -26, 6, 3.0, 0, .54, 0), C(1.5, -22, 6, 2.5, -.05, .54, 0), C(2.3, -24, 5, 3.1, 0, .62, 0), tiembla=(0.0, .026), tipo=RI),
    E('Si gana, espera el diez', 'Celebra', 4.6, C(0, -18, 6, 3.7, 0, .60, 0), C(1.5, -16, 5, 3.4, 0, .62, 0), C(2.6, -16, 4, 2.4, -.06, .76, .03), C(3.3, -18, 5, 3.0, 0, .64, 0), C(4.6, -20, 5, 3.2, 0, .62, 0), munecos=[D(1.05, .15, mueve=tirado(1.05, .15, 60)), D(-1.00, -.35, mueve=tirado(-1.00, -.35, -70))], tipo=RI),
    E('Su muerte de verdad', 'Muerte', 11.6, C(0, -26, 5, 3.4, 0, .62, 0), C(1.4, -22, 4, 2.6, 0, .70, .02), C(2.1, -26, 7, 3.4, 0, .48, 0), C(3.4, -30, 14, 3.0, 0, .34, 0), C(4.6, -30, 18, 2.8, 0, .30, .10), C(6.4, -30, 22, 2.5, 0, .28, .15), C(7.8, -30, 26, 2.1, 0, .22, .25), C(9.4, -30, 28, 1.9, 0, .20, .28), C(11.6, -30, 28, 2.0, 0, .22, .28), tiembla=[(0.0, .018), (2.25, .020)], apaga=.8, queda=10.36, tipo=RI),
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
def luces(g, tinte=0.0):
    """La luz del juego, con la luna por detrás. tinte: 0 a 1, luna de sangre."""
    a = taller(g, 40, 44, False); m = lambda h, q: hx(h)*(1 - tinte) + hx(q)*tinte; a['clave'] = (a['clave'][0], m('fff0dc', 'ffb4a4')*(1.75 - .25*tinte)); a['relleno'] = (a['relleno'][0], m('8f9cff', 'ff5a78')*.40); a['contraluz'] = (dire(MT.LUNA[0], 24), m('ffe2b0', 'ff3a3a')*(1.05 + .5*tinte)); a['amb'] = (m('a49ce0', 'b8607c')*.60, m('7a5a8c', '70203c')*.36); a['borde'] = m('ffe6c8', 'ff8a7a')*.24
    k = np.array([.004, .003, .008]); a['piso'] = dict(a['piso'], piedra=k, junta=k, oro=k, reflejo=0.0, niebla=500.0); return a
_cielos = {}
def cielo(tinte=0.0):
    k = round(tinte*24)/24
    if k not in _cielos: _cielos[k] = MT.cielo(max(0.0, 1 - 1.25*k), ('#e0405a', .80*k) if k else None)
    return _cielos[k]

class Rodaje(AV.Rodaje):
    limpio = False          # sin rótulos (para la lámina)
    ss = 2
    def __init__(s, i):
        p = os.path.join(os.environ.get('MURCI_CLIPS', '-'), f"c_{ESCENAS[i]['clip']}.glb"); AV.GLB = p if os.path.exists(p) else os.environ['ARDILLA']
        super().__init__(i); s.R = rotulo(s.e); s.nom = {n['name']: k for k, n in enumerate(s.a.nodos)}; s.vel = {n: v for n in s.nom for v in [velo_de(n)] if v}
        T = Image.new('RGBA', (1100, 74), (242, 238, 252, 0)); d = ImageDraw.Draw(T); f = letra(48, 900); d.text((2, 4), NIVEL, font=f, fill=(*ORO, 255)); d.text((2 + d.textlength(NIVEL, font=f) + 26, 4), TITULO, font=f, fill=(*CLARO, 255)); s.T = np.array(T); s.st = Estudio(W, H, ss=s.ss, R=3072)
        s.fondo = s.e.get('fondo', 'torre'); a = Escena(os.path.join(os.environ['SALIDA'], s.fondo + '.glb')); s.casa = s.st.triangulos(a, a.pose('Quieto', 0), **LUZ_JUEGO)
    def pose(s, t): return super().pose(min(t + s.e.get('ini', 0), s.e.get('queda', 1e9)))
    def pieza_en(s, n, t): return s.pose(t)[s.nom[n]]
    def cuadro(s, t):
        e = s.e; P = s.pose(t); vel = [k for k in s.vel if np.linalg.norm(P[s.nom[k]][:3, :3], axis=0).min() > .02]; otros = []; av = s.avance(t); tin = float(e['tinte'](t)) if e.get('tinte') else 0.0
        for q in e.get('munecos', []):
            L = s.m.locales(None, 0); x, z = q['p']; M = q['mueve'](s, t) if q.get('mueve') else None
            if isinstance(M, str): continue
            if M is None: bx, bz = bamboleo(t, q['golpes']); L[s.ix['Palo']][1] = cuat(giro(-min(88, bx), 0, bz)); L[s.ix['Cara']][1] = cuat(giro(-.5*bamboleo(t - .05, q['golpes'])[0], 0, .5*bamboleo(t - .05, q['golpes'])[1])); M = M4(cara_a(x, z), V(x, 0, z))
            tr = s.st.triangulos(s.m, {k: M @ v for k, v in s.m.componer(L).items()}, **LUZ_JUEGO); otros.append(tr if M[1, 3] < -.05 else s.st.sobre_piso(tr))
        c, g = s.cam(t); f = c['foco']; dz = -(av - .5*e['vel']*e['dur']) if e.get('vel') else 0.0; D_ = np.array([0, 0, dz])
        PL = [(p + D_, hx('ff8a3c')*(1 + .10*math.sin(t*17 + k*2) + .06*math.sin(t*29 + k)), 2.0, 2.4) for k, p in enumerate(MT.BRASAS[s.fondo])]
        def foto(oc):
            L = [s.st.sobre_piso(s.st.triangulos(s.a, P, ocultar=oc, **LUZ_JUEGO))] + otros; q = [np.full(len(x[0]), .6) for x in L]; ci = cielo(tin); casa = (s.casa[0] + D_, *s.casa[1:]) if dz else s.casa
            for x in (casa, ci): L.append(x); q.append(np.full(len(x[0]), -1.0))          # el escenario recibe sombras pero no las hace
            s.st.sin_sombra = np.concatenate(q); return s.st.dibujar(L, camara(**c), fov=26, amb=luces(g, tin), luces=PL, centro=(f[0], .6, max(-.4, min(1.6, f[2]))), radio=3.0 if c['distancia'] > 4.4 else 2.2, vineta=.26, glow=1.0)
        U = foto(tuple(vel)).astype(np.float32)
        for a in sorted({s.vel[k] for k in vel}): U = U*(1 - a) + foto(tuple(k for k in vel if s.vel[k] != a)).astype(np.float32)*a
        U = (U + .5).clip(0, 255).astype(np.uint8)
        if s.limpio: return U
        if e.get('titulo'): s._pega(U, s.T, 32, H - 162, 1.0)
        s._pega(U, s.R, 30, H - 88 if e.get('titulo') else 28, suave((t + .05)/.12)*(1 - suave((t - e['dur'] + .10)/.10)))
        if e.get('apaga') and t > e['dur'] - e['apaga']: U = AV.cv2.convertScaleAbs(U, alpha=max(0.0, 1 - suave((t - e['dur'] + e['apaga'])/(e['apaga'] - .1))))
        return U
AV.Rodaje = Rodaje

def tira(i, ps, sal):
    """Una escena entera en chico, para revisarla."""
    r = Rodaje(i); r.st = Estudio(W//2, H//2, ss=2, R=2048); r.casa = r.casa; r.limpio = True; n = int(r.e['dur']*ps); w, h = 480, 270; o = Image.new('RGB', (w*5, h*math.ceil(n/5))); d = ImageDraw.Draw(o)
    for k in range(n): t = (k + .5)/ps; o.paste(Image.fromarray(r.cuadro(t)).resize((w, h), Image.LANCZOS), ((k % 5)*w, (k//5)*h)); d.text(((k % 5)*w + 6, (k//5)*h + 4), f"{r.e['clip']} {t:.2f}", fill='white')
    o.save(sal, quality=86)

if __name__ == '__main__':
    a = sys.argv[1:]
    if a[0] == 'junta':
        import murcielago_sonido as S; S.junta(a[1])
    elif a[0] == 'tira': tira(int(a[1]), float(a[2]), a[3])
    else:
        sys.argv = [AV.__file__] + a; exec(compile(open(AV.__file__).read().split("if __name__ == '__main__':")[1].replace('\n    ', '\n'), AV.__file__, 'exec'), vars(AV))
