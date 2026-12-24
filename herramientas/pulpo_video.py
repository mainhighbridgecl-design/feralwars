"""Video del Pulpo vanidoso: sus gracias, sus marchas, los 16 ataques (8 físicos y 8 mágicos), el berrinche y la muerte en tres actos.
Los muñecos de práctica actúan: es lo que cuenta cuánto dolió cada golpe.

Uso: prueba <escena> <t,t,..> [salida.jpg] | mirar <salida.jpg> [escenas] | tira <escena> <por segundo> <salida.jpg> | rodar [escenas] | junta <salida.mp4>
     PULPO=<modelo.glb>  SALIDA=<carpeta>  PULPO_CLIPS=<carpeta con c_<Clip>.glb> (para probar un solo clip)
"""
import math, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault('ARDILLA', os.environ.get('PULPO', os.path.join(RAIZ, 'arte3d/pruebas/pulpo/Pulpo_vanidoso.glb'))); os.environ.setdefault('SALIDA', '/tmp/pulpo_video')
import ardilla_video as AV
from ardilla_video import C, E, ks, bamboleo
from lamina_personaje import *
from actor import suave
from prismas import *
import pulpo_ataques as A
import pulpo_clips as PC
from pulpo_ataques import GOLPES, K, LOOK, HIP, OVA, ZE, ZF, ZA, ZP, ZD, ZB, ZH1, CS, CP, CA, CR_, REF
from pulpo_efectos import VELOS
TEATRO = os.environ.get('TEATRO', os.path.join(os.environ['SALIDA'], 'teatro.glb'))          # el escenario se arma solo la primera vez (TEATRO='' = sin escenario)
if TEATRO and not os.path.exists(TEATRO): os.makedirs(os.path.dirname(TEATRO), exist_ok=True); import pulpo_teatro; pulpo_teatro.teatro(TEATRO)
NIVEL, TITULO = 'Nv 17', 'PULPO VANIDOSO'; TAU = 2*math.pi; CEN = V(0, .42, 0)          # el centro del muñeco


# ------------------------------------------------------------------------------ cómo actúan los muñecos
def arco(a, b, u, alto): a, b = np.asarray(a, float), np.asarray(b, float); return a*(1 - u) + b*u + V(0, 4*alto*u*(1 - u), 0)
def rota(eje, g): return eje_giro(uni(np.asarray(eje, float)), math.radians(g))
def M4(R, p): M = np.eye(4); M[:3, :3] = R; M[:3, 3] = p; return M
def lugar_m(c, R=np.eye(3), s=(1, 1, 1)):
    M = np.eye(4); M[:3, :3] = R @ np.diag(np.asarray(s, float)); M[:3, 3] = np.asarray(c, float) - M[:3, :3] @ CEN; return M
def cara_a(x, z): return ry(math.atan2(-x, -z))          # mirando al pulpo
R0 = cara_a(0, 1)
def vuela(t, t0, T, a, b, alto, eje, g, R0=R0, rebote=.22):
    """Sale volando de a, da vueltas y queda tirado en b (g termina acostado: 80 de más), con dos rebotes."""
    u = min(1, max(0, (t - t0)/T)); c = arco(a, b, u, alto); q = g*u; w = t - t0 - T
    if w > 0: c = c + V(0, rebote*abs(math.sin(math.pi*w/.26))*math.exp(-6*w), 0); q = g + 7*math.exp(-6*w)*math.sin(TAU*3*w)
    return lugar_m(c, rota(eje, q) @ R0)
def aplastado(t, t0, t1, c, R=R0, k=.12):
    h = K(t, (t0 - .02, 1), (t0 + .02, k), (t1, k), (t1 + .10, 1.35, 'd'), (t1 + .20, .82), (t1 + .30, 1.08), (t1 + .40, 1)); y = .30*math.sin(math.pi*min(1, max(0, (t - t1)/.26)))*(t > t1); M = np.eye(4); M[:3, :3] = R @ np.diag([1/math.sqrt(h), h, 1/math.sqrt(h)]); M[:3, 3] = V(c[0], y + .005, c[2]); return M
D = lambda x, z, golpes=(), **k: dict(p=(x, z), golpes=list(golpes) if not callable(golpes) else golpes, **k)
G_ = lambda c, *f: [(a, *q) for a, q in zip(GOLPES[c], f)]
def pie_(z, g=0.0, lado=0.0, x=0.0, y=0.0): return M4(rota((1, 0, 0), g) @ rz(math.radians(lado)) @ R0, V(x, y, z))

def navajeado(s, t): h = GOLPES['Abanico'][2]; return None if t < h else vuela(t, h, .62, V(0, .42, 1.90), V(.5, .17, 3.9), .85, (1, 0, -.4), 440)
def cacheteado(s, t):
    h = GOLPES['Cachetadas'][8]
    if t >= h: return vuela(t, h, .72, V(0, .42, 1.82), V(-.7, .17, 4.2), 1.25, (1, .5, .5), 800)
    f = np.array(GOLPES['Cachetadas'][:8]); k = int((f <= t).sum())
    if not k: return None
    yaw = sum((-1)**i*46*math.exp(-6*(t - a))*(1 - math.exp(-60*(t - a))) for i, a in enumerate(f[:k])); return M4(ry(math.radians(yaw)) @ rota((1, 0, 0), 5*k*.6) @ R0, V(0, 0, 1.72 + .012*k))
def barrido(i):
    a, b, h = ((V(1.62, .42, .35), V(3.1, .17, 1.5), GOLPES['Pirueta'][0]), (V(-1.50, .42, .85), V(-3.0, .17, 1.9), GOLPES['Pirueta'][1]), (V(.10, .42, 1.75), V(.9, .17, 3.8), GOLPES['Pirueta'][2]))[i]; return lambda s, t: None if t < h else vuela(t, h, .62, a, b, .95, ((.4, 0, -1), (.4, 0, 1), (1, 0, -.3))[i], 440, cara_a(a[0], a[2]))
CAE_AND = lambda t: (float(ks(t, (1.33, 0), (1.38, 16, 'd'), (1.50, 4), (1.533, 6), (1.58, 24, 'd'), (1.70, 14), (1.733, 14), (1.98, 86, 'a'), (2.06, 72, 'd'), (2.16, 86, 'a'), (3.2, 86))), 0.0)
def peinado(s, t):
    z, g, y = LOOK(t)
    if t < .50: return None
    if .82 < t < 2.56: return 'nada'
    return M4(rota((1, 0, 0), g) @ ry(math.radians(180 + (y if t > 2.5 else 0))), V(0, 0, z))
def tragado(s, t):
    h, e = GOLPES['Falda'][0], GOLPES['Falda'][4]
    if t < h - .02: return None
    return 'nada' if t < e else vuela(t, e, .62, V(0, .50, ZF + .85), V(.4, .17, 4.7), .80, (1, 0, -.2), 440)
def espejado(s, t): h = GOLPES['Espejazo'][0]; return None if t < h - .02 else aplastado(t, h, 9.0, V(0, 0, ZE), k=.16)
def sacudido(s, t):
    """Con cada pisotón salta; el grito lo arrastra tieso y el último lo tumba."""
    H = GOLPES['Berrinche']; y = sum(.16*max(0, math.sin(math.pi*min(1, max(0, (t - h)/.18)))) for h in H[:5]); z = 2.35 + .75*suave((t - 1.8)/1.1); g = 16*suave((t - 1.8)/.2)
    if t < H[0]: return None
    if t < H[5]: return pie_(z, g + 3*math.sin(TAU*13*t), 5*math.sin(TAU*4*t), 0, y)
    return vuela(t, H[5], .60, V(0, .42, 3.10), V(.5, .17, 4.7), .95, (1, 0, -.3), 440)
def rebotado(s, t):
    H = GOLPES['Devuelve']
    if t < .60: return pie_(ZD, 14*math.sin(math.pi*min(1, t/.42))*(1 if t < .30 else -1)*.8 if t < .42 else 0)
    return None if t < H[2] else vuela(t, H[2], .66, V(0, .42, ZD + .05), V(-.5, .17, 4.7), 1.05, (1, 0, .4), 800)
def encerrado(s, t):
    h = GOLPES['Salon'][7]
    if t < h: return None
    y = K(t, (h, .42), (h + .36, 1.75, 'd'), (h + .72, .17, 'a')); w = max(0, t - h - .72); return lugar_m(CS + V(.10*lim_(t, h, h + .7), y + .20*abs(math.sin(math.pi*w/.26))*math.exp(-6*w), .15*lim_(t, h, h + .7)), rota((1, 0, .2), 804*lim_(t, h, h + .72)) @ R0)
def lim_(t, a, b): return min(1.0, max(0.0, (t - a)/(b - a)))
def besado(s, t):
    """Los dos primeros lo mecen; el tercero lo deja tieso, temblando... y se desmaya de amor."""
    h = GOLPES['Beso'][2]
    if t < h: return None
    return M4(rota((1, 0, 0), K(t, (h, 0), (h + .05, 5, 'd'), (h + .2, 0), (2.48, 0), (2.76, 86, 'a'), (2.82, 78, 'd'), (2.9, 86))) @ rz(math.radians(1.6*math.sin(TAU*11*t))) @ R0, V(0, 0, ZB))
def hipnotizado(s, t):
    h = GOLPES['Hipnosis'][0]
    if t >= h: return vuela(t, h, .66, V(0, .42, ZH1 + .02), V(-1.5, .17, 3.6), 1.1, (.8, .4, 1), 800)
    a = 1.0 if 1.15 < t < 2.80 else 0.0; f = math.sin(TAU*1.5*(t - 1.15))*a; pre = suave((t - .8)/.3); return pie_(HIP(t), 7*pre, 13*f + 4*pre*math.sin(TAU*.8*t), .10*f, .07*abs(f))
def ahogado(s, t):
    H = GOLPES['Perfume']
    if t < 1.60: return None
    return M4(rota((1, 0, 0), K(t, (1.60, 0), (H[3], 0), (H[3] + .30, 86, 'a'), (H[3] + .38, 74, 'd'), (H[3] + .48, 86), (4.2, 86)) + 10*sum(math.exp(-7*(t - h))*math.sin(TAU*4*(t - h)) for h in H if t >= h)) @ rz(math.radians(12*math.sin(TAU*1.5*t)*(t < H[3]))) @ R0, V(0, 0, CP[2]))
def firmado(s, t):
    h = GOLPES['Autografo'][0]
    if t < 1.0: return None
    if t < h: return pie_(CA[2] + .0, 0, 7*math.sin(TAU*(3 if t < 2.45 else 9)*t)*(.4 + .6*(t > 2.45)))
    return vuela(t, h, .95, CA + V(0, .42, 0), V(1.0, .17, 3.7), 1.75, (1, 0, -.4), 1160)
def reflejado(s, t):
    H = GOLPES['Reflejos']
    if t < H[0]: return None
    if t >= H[3]: return vuela(t, H[3], .85, CR_ + V(0, .42, 0), CR_ + V(-.25, .17, .55), 1.35, (1, .4, .2), 1160)
    x = V(0, 0, 0); g = 0.0; ej = V(1, 0, 0)
    for h, c in zip(H[:3], REF):
        if t >= h: d = uni(CR_ - c); q = math.exp(-5*(t - h))*math.sin(TAU*2.6*(t - h)); x = x + d*q; 
    n = float(np.linalg.norm(x)); return M4((rota(np.cross(Y_, x/n), 62*n) if n > 1e-4 else np.eye(3)) @ R0, V(*CR_))
Y_ = V(0, 1, 0)
def arrosado(i):
    h, c = GOLPES['Ovacion'][i], OVA[i] + V(.0, 0, .12); s_ = (-1)**i; return lambda s, t: None if t < h else M4(rota((1, 0, .5*s_), K(t, (h, 0), (h + .06, 22, 'd'), (h + .22, -8), (h + .34, 6), (h + .60, 85, 'a'), (h + .68, 76, 'd'), (h + .78, 85), (9, 85))) @ cara_a(c[0], c[2]), c)
def tirado(x, z, yaw, g=84): return lambda s, t: lugar_m(V(x, .17, z), ry(math.radians(yaw)) @ rota((1, 0, 0), g))


# ------------------------------------------------------------------------------ guion
FI, MA, RA, RI = ('FÍSICO', (226, 82, 58)), ('MÁGICO', (150, 92, 236)), ('BERRINCHE', (236, 120, 30)), None
ESCENAS = [
    E('Se mira', 'Idle_loop', 3.6, C(0, -24, 5, 5.6, .10, 1.62, .2), C(1.4, -22, 5, 6.6, 0, 1.42, .1), C(3.6, -18, 6, 7.8, 0, 1.38, 0), titulo=True, tipo=RI, ini=1.5),
    E('Un retoque', 'Retoque', 4.6, C(0, -18, 6, 7.6, .05, 1.42, .1), C(.62, -12, 5, 5.6, .20, 1.58, .3), C(1.5, -14, 6, 5.2, .15, 1.80, .3), C(3.0, -18, 5, 5.2, .10, 1.52, .3), C(4.6, -22, 5, 6.2, .10, 1.50, .2), tipo=RI),
    E('Se prueba colores', 'Colores', 5.0, C(0, -22, 6, 7.4, 0, 1.36, 0), C(2.8, -18, 5, 7.0, 0, 1.38, 0), C(3.4, -12, 5, 7.8, 0, 1.40, 0), C(5.0, -10, 5, 7.8, 0, 1.40, 0), tipo=RI),
    E('Estornudo', 'Estornudo', 5.2, C(0, -20, 5, 6.0, 0, 1.50, .2), C(1.6, -18, 4, 5.4, 0, 1.56, .3), C(1.98, -20, 7, 8.6, .15, 1.45, .4, 'd'), C(2.7, -16, 6, 7.4, .20, 1.20, .4), C(3.5, -18, 6, 8.0, .10, 1.35, .3), C(5.2, -20, 5, 6.6, 0, 1.45, .1), tiembla=[(1.95, .035), (2.42, .015)], tipo=RI),
    E('Pasarela', 'Caminar_loop', 2.4, C(0, -34, 6, 8.0, 0, 1.35, 0), C(2.4, -20, 5, 7.2, 0, 1.38, 0), vel=PC.AVANCE['Caminar_loop'], tipo=RI),
    E('Corre afirmándose la peluca', 'Correr_loop', 1.8, C(0, -52, 7, 8.2, 0, 1.35, 0), C(1.8, -34, 6, 8.2, 0, 1.35, 0), vel=PC.AVANCE['Correr_loop'], tipo=RI),
    E('Sueño de belleza', 'Duerme_loop', 2.4, C(0, -26, 8, 6.4, 0, 1.25, .2), C(2.4, -18, 7, 5.8, 0, 1.28, .2), tipo=RI),
    E('Te ve por el espejo', 'Te_vio', 2.6, C(0, -20, 5, 6.4, .20, 1.45, .2), C(.42, -14, 4, 5.0, .45, 1.52, .4, 'd'), C(1.0, -14, 4, 5.4, .30, 1.50, .3), C(1.9, -20, 5, 6.6, 0, 1.45, .2), C(2.15, -24, 6, 8.0, 0, 1.36, .1, 'd'), C(2.6, -24, 6, 8.0, 0, 1.36, .1), tiembla=(2.12, .014), tipo=RI),
    E('Abanico de navajas', 'Abanico', 2.5, C(0, -46, 8, 9.2, 0, 1.22, .8), C(.9, -48, 8, 9.4, 0, 1.20, .9), C(1.2, -46, 6, 9.6, 0, 1.40, .8), C(1.46, -50, 9, 9.8, 0, 1.12, 1.4, 'd'), C(2.5, -36, 7, 9.0, 0, 1.30, .6), munecos=[D(0, 1.80, [(.433, 12, -46), (.80, 12, 50)], mueve=navajeado)], tiembla=[(.433, .016), (.80, .018), (1.433, .030)], tipo=FI),
    E('Ocho cachetadas', 'Cachetadas', 3.4, C(0, -44, 8, 9.0, 0, 1.32, .7), C(.36, -46, 5, 10.8, 0, 1.75, .7), C(.75, -52, 9, 9.0, 0, 1.18, 1.0), C(1.9, -56, 9, 8.6, 0, 1.12, 1.1), C(2.30, -50, 10, 10.2, 0, 1.15, 1.5, 'd'), C(2.6, -34, 6, 10.2, 0, 1.55, .5), C(3.4, -24, 5, 8.0, 0, 1.45, .2), munecos=[D(0, 1.72, mueve=cacheteado)], tiembla=[(h, .010) for h in GOLPES['Cachetadas'][:8]] + [(GOLPES['Cachetadas'][8], .042)], tipo=FI),
    E('Pirueta de ocho brazos', 'Pirueta', 3.4, C(0, -26, 9, 9.4, 0, 1.25, .2), C(.6, -28, 10, 10.0, 0, 1.20, .3), C(1.6, -24, 12, 11.2, 0, 1.15, .4), C(2.1, -20, 6, 8.6, 0, 1.38, .1), C(3.4, -20, 6, 8.2, 0, 1.38, 0), munecos=[D(1.62, .35, mueve=barrido(0)), D(-1.50, .85, mueve=barrido(1)), D(.10, 1.75, mueve=barrido(2))], tiembla=[(h, .020) for h in GOLPES['Pirueta']], tipo=FI),
    E('Andanada de la peluca', 'Andanada', 3.2, C(0, -44, 7, 9.0, 0, 1.40, .6), C(.72, -50, 5, 7.4, 0, 1.95, .5), C(.95, -54, 8, 9.8, 0, 1.45, 1.2), C(2.0, -52, 9, 9.8, 0, 1.30, 1.3), C(2.5, -36, 6, 7.4, 0, 1.45, .4), C(3.2, -32, 6, 7.6, 0, 1.42, .2), munecos=[D(0, ZA, CAE_AND)], tiembla=[(a, .016) for a in (.98, 1.18, 1.38)] + [(h, .022) for h in GOLPES['Andanada']], tipo=FI),
    E('Cambio de look', 'Cambio_look', 4.6, C(0, -44, 8, 9.2, 0, 1.25, .8), C(.8, -44, 9, 8.8, 0, 1.18, .9), C(2.4, -34, 9, 8.0, 0, 1.15, .9), C(2.72, -44, 7, 6.4, .05, .98, 1.1), C(3.40, -46, 7, 6.2, .05, .95, 1.15), C(3.95, -44, 8, 8.4, 0, 1.12, 1.1), C(4.6, -38, 7, 8.4, 0, 1.25, .7), munecos=[D(0, A.ZL0, mueve=peinado)], tiembla=[(.80, .014)] + [(h, .010) for h in GOLPES['Cambio_look'][1:]] + [(2.60, .024), (3.8, .016)], tipo=FI),
    E('Se lo come con la falda', 'Falda', 4.0, C(0, -46, 8, 9.6, 0, 1.25, .7), C(.5, -46, 6, 10.4, 0, 1.6, .8), C(.88, -46, 1, 12.0, 0, 2.35, 1.0), C(1.35, -50, 9, 9.6, 0, 1.25, 1.5, 'a'), C(2.4, -48, 8, 8.6, 0, 1.12, 1.7), C(2.75, -50, 9, 10.8, 0, 1.12, 2.2, 'd'), C(4.0, -40, 7, 10.0, 0, 1.30, .8), munecos=[D(0, ZF, mueve=tragado)], tiembla=[(GOLPES['Falda'][0], .060)] + [(h, .014) for h in GOLPES['Falda'][1:4]] + [(GOLPES['Falda'][4], .020)], tipo=FI),
    E('Peinazo de ida y vuelta', 'Peinazo', 2.9, C(0, -42, 7, 8.6, 0, 1.38, .6), C(.6, -48, 8, 9.4, 0, 1.25, 1.1), C(1.1, -52, 9, 10.4, 0, 1.15, 1.5), C(1.75, -46, 7, 9.0, 0, 1.30, .8), C(2.9, -26, 5, 7.4, 0, 1.45, .1), munecos=[D(0, ZP, G_('Peinazo', (18, -34), (-16, 40)))], tiembla=[(h, .020) for h in GOLPES['Peinazo']], tipo=FI),
    E('Espejazo', 'Espejazo', 3.6, C(0, -48, 7, 9.0, 0, 1.40, .6), C(.6, -50, 6, 9.6, 0, 1.55, .6), C(.82, -52, 9, 8.6, 0, 1.12, 1.0, 'd'), C(1.15, -30, 5, 6.6, .20, 1.45, .4), C(2.2, -22, 4, 5.6, .25, 1.52, .4), C(3.6, -24, 5, 6.8, .10, 1.45, .3), munecos=[D(0, ZE, mueve=espejado)], tiembla=[(.80, .050)], tipo=FI),
    E('Se le cayó la peluca', 'Berrinche', 4.8, C(0, -28, 6, 7.6, .10, 1.42, .2), C(.9, -22, 5, 6.6, .20, 1.30, .3), C(1.4, -20, 5, 5.8, .10, 1.42, .3), C(1.80, -42, 8, 10.2, 0, 1.18, 1.0, 'd'), C(2.95, -44, 9, 10.6, 0, 1.15, 1.2), C(3.4, -28, 6, 8.6, 0, 1.45, .3), C(4.8, -24, 5, 7.4, 0, 1.42, .1), munecos=[D(0, 2.35, mueve=sacudido)], tiembla=[(h, .026) for h in GOLPES['Berrinche'][:5]] + [(GOLPES['Berrinche'][5], .070), (3.5, .020)], tipo=RA),
    E('Te devuelve el hechizo', 'Devuelve', 3.6, C(0, -48, 7, 9.8, 0, 1.25, 1.3), C(.9, -46, 6, 8.6, 0, 1.40, .9), C(1.25, -28, 5, 6.2, .15, 1.48, .4), C(1.7, -28, 5, 6.4, .10, 1.45, .5), C(1.95, -50, 7, 9.8, 0, 1.25, 1.4, 'd'), C(2.6, -52, 8, 10.4, 0, 1.15, 1.6), C(3.6, -34, 6, 8.0, 0, 1.38, .4), munecos=[D(0, ZD, G_('Devuelve', (12, -20), (14, 20)), mueve=rebotado)], tiembla=[(1.0, .016), (2.2, .014), (2.333, .018), (2.467, .036)], tipo=MA),
    E('Salón de espejos', 'Salon', 4.4, C(0, -44, 8, 9.4, 0, 1.25, .9), C(.55, -46, 10, 11.4, 0, 1.20, 1.6), C(1.3, -46, 13, 11.2, 0, 1.05, 1.8), C(2.2, -40, 15, 11.0, 0, 1.0, 1.9), C(2.68, -42, 11, 12.0, 0, 1.15, 1.8, 'd'), C(3.4, -40, 8, 11.0, 0, 1.25, 1.3), C(4.4, -30, 6, 8.6, 0, 1.38, .4), munecos=[D(0, CS[2], [(h, 9, 14*(-1)**i) for i, h in enumerate(GOLPES['Salon'][:7])], mueve=encerrado)], tiembla=[(.50, .012)] + [(h, .008) for h in GOLPES['Salon'][:7]] + [(GOLPES['Salon'][7], .055)], tipo=MA),
    E('Beso de tinta', 'Beso', 2.9, C(0, -36, 6, 7.2, 0, 1.45, .4), C(.6, -44, 6, 8.6, 0, 1.35, 1.0), C(1.7, -50, 7, 9.6, 0, 1.18, 1.4), C(2.3, -50, 7, 8.6, 0, 1.12, 1.6), C(2.9, -46, 7, 9.2, 0, 1.20, 1.2), munecos=[D(0, ZB, G_('Beso', (12, -14), (16, 18)), mueve=besado)], tiembla=[(1.1, .010), (1.367, .014), (1.667, .032)], tipo=MA),
    E('Hipnosis de colores', 'Hipnosis', 4.4, C(0, -30, 5, 7.0, 0, 1.45, .4), C(.7, -44, 6, 9.8, 0, 1.28, 1.3), C(2.6, -52, 7, 9.0, 0, 1.18, 1.1), C(3.0, -52, 7, 8.4, 0, 1.18, 1.0), C(3.14, -48, 8, 9.6, 0, 1.18, 1.3, 'd'), C(4.4, -36, 6, 8.6, 0, 1.35, .5), munecos=[D(0, 2.95, mueve=hipnotizado)], tiembla=[(3.1, .044)], tipo=MA),
    E('Agua de Pulpo', 'Perfume', 4.2, C(0, -34, 6, 7.6, 0, 1.42, .5), C(.6, -42, 7, 8.8, 0, 1.30, 1.0), C(1.6, -36, 8, 10.4, 0, 1.25, 1.4), C(3.0, -28, 8, 10.0, 0, 1.22, 1.4), C(4.2, -30, 6, 8.6, 0, 1.35, .6), munecos=[D(0, CP[2], mueve=ahogado)], tiembla=[(h, .014) for h in GOLPES['Perfume']], tipo=MA),
    E('Autógrafo', 'Autografo', 4.4, C(0, -32, 6, 7.4, 0, 1.50, .4), C(.6, -24, 18, 10.4, 0, 1.10, 1.3), C(2.0, -10, 30, 10.8, 0, .95, 1.6), C(2.6, -20, 22, 10.8, 0, 1.05, 1.5), C(2.82, -36, 12, 11.6, 0, 1.25, 1.7, 'd'), C(3.4, -36, 10, 11.0, 0, 1.25, 1.5), C(4.4, -28, 6, 8.6, 0, 1.38, .4), munecos=[D(0, CA[2], mueve=firmado)], tiembla=[(2.8, .065)], tipo=MA),
    E('Sus tres reflejos', 'Reflejos', 4.4, C(0, -30, 6, 7.8, .05, 1.48, .4), C(.7, -40, 8, 10.4, 0, 1.30, 1.2), C(1.8, -44, 12, 10.8, 0, 1.10, 1.7), C(2.8, -40, 12, 10.6, 0, 1.10, 1.7), C(2.96, -42, 11, 11.4, 0, 1.18, 1.7, 'd'), C(3.6, -36, 8, 10.6, 0, 1.25, 1.2), C(4.4, -28, 6, 8.6, 0, 1.38, .4), munecos=[D(0, CR_[2], mueve=reflejado)], tiembla=[(h, .016) for h in GOLPES['Reflejos'][:3]] + [(GOLPES['Reflejos'][3], .044)], tipo=MA),
    E('Ovación con espinas', 'Ovacion', 4.8, C(0, -24, 5, 8.6, 0, 1.50, .2), C(1.3, -28, 5, 8.6, 0, 1.48, .3), C(1.7, -40, 10, 12.0, 0, 1.45, 1.4), C(2.9, -38, 10, 11.6, 0, 1.25, 1.5), C(3.5, -28, 7, 9.6, 0, 1.25, .8), C(4.8, -22, 5, 8.0, 0, 1.40, .1), munecos=[D(OVA[i][0], OVA[i][2] + .12, mueve=arrosado(i)) for i in (0, 3, 6)], tiembla=[(h, .012) for h in GOLPES['Ovacion']], tipo=MA),
    E('¡En la cara no!', 'Golpe_fuerte', 2.1, C(0, -34, 6, 7.8, 0, 1.40, .2), C(.10, -36, 6, 7.4, 0, 1.40, .1, 'd'), C(2.1, -24, 5, 6.6, 0, 1.45, .1), tiembla=(0.0, .045), tipo=RI),
    E('Si gana', 'Celebra', 4.7, C(0, -20, 6, 9.0, 0, 1.40, 0), C(1.6, -14, 5, 8.8, 0, 1.42, 0), C(3.1, -12, 5, 7.2, 0, 1.42, .2), C(4.7, -16, 5, 8.0, 0, 1.42, .1), munecos=[D(1.75, .95, mueve=tirado(1.75, .95, 50)), D(-1.70, 1.05, mueve=tirado(-1.70, 1.05, -70))], tipo=RI),
    E('Muere tres veces', 'Muerte', 10.0, C(0, -24, 6, 8.0, 0, 1.38, .1), C(1.3, -22, 7, 7.6, 0, 1.15, .2), C(2.7, -16, 5, 6.8, 0, 1.35, .3), C(3.8, -18, 7, 7.6, 0, 1.10, .3), C(5.0, -16, 5, 5.8, .20, 1.38, .4), C(6.2, -18, 5, 6.2, .15, 1.30, .3), C(7.0, -16, 9, 8.8, -.15, .95, .5, 'd'), C(8.1, -12, 8, 7.4, -.10, .92, .6), C(9.0, -8, 6, 5.0, .02, .72, .8), C(10.0, -8, 6, 4.8, .02, .72, .8), tiembla=[(0.0, .030), (1.10, .018), (3.55, .018), (6.75, .036)], apaga=.7, queda=8.96, tipo=RI),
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

class Rodaje(AV.Rodaje):
    limpio = False          # sin rótulos (para la lámina)
    ss = 2
    def __init__(s, i):
        p = os.path.join(os.environ.get('PULPO_CLIPS', '-'), f"c_{ESCENAS[i]['clip']}.glb"); AV.GLB = p if os.path.exists(p) else os.environ['ARDILLA']
        super().__init__(i); s.R = rotulo(s.e); s.nom = {n['name']: k for k, n in enumerate(s.a.nodos)}; s.vel = {n: v for n in s.nom for v in [velo_de(n)] if v}
        T = Image.new('RGBA', (900, 74), (242, 238, 252, 0)); d = ImageDraw.Draw(T); f = letra(48, 900); d.text((2, 4), NIVEL, font=f, fill=(*ORO, 255)); d.text((2 + d.textlength(NIVEL, font=f) + 26, 4), TITULO, font=f, fill=(*CLARO, 255)); s.T = np.array(T); s.st = Estudio(W, H, ss=s.ss, R=3072); s.st.sin_sombra = .6
        s.teatro = None
        if TEATRO: a = Escena(TEATRO); s.teatro = s.st.triangulos(a, a.pose('Quieto', 0), **LUZ_JUEGO)
    def pose(s, t): return super().pose(min(t + s.e.get('ini', 0), s.e.get('queda', 1e9)))
    def pieza_en(s, n, t): return s.pose(t)[s.nom[n]]
    def luces(s, g):
        a = taller(g, 40, 44, s.teatro is None)
        if s.teatro is not None: k = np.array([.020, .011, .009]); a['piso'] = dict(a['piso'], piedra=k, junta=k, oro=k, reflejo=0.0, niebla=500.0)          # entre tabla y tabla se ve lo oscuro de abajo
        return a
    def cuadro(s, t):
        e = s.e; P = s.pose(t); vel = [k for k in s.vel if np.linalg.norm(P[s.nom[k]][:3, :3], axis=0).min() > .02]; otros = []; av = s.avance(t)
        for q in e.get('munecos', []):
            L = s.m.locales(None, 0); x, z = q['p']; M = q['mueve'](s, t) if q.get('mueve') else None
            if isinstance(M, str): continue
            if M is None: bx, bz = bamboleo(t, q['golpes']); L[s.ix['Palo']][1] = cuat(giro(-min(88, bx), 0, bz)); L[s.ix['Cara']][1] = cuat(giro(-.5*bamboleo(t - .05, q['golpes'])[0], 0, .5*bamboleo(t - .05, q['golpes'])[1])); M = M4(cara_a(x, z), V(x, 0, z))
            otros.append(s.st.sobre_piso(s.st.triangulos(s.m, {k: M @ v for k, v in s.m.componer(L).items()}, **LUZ_JUEGO)))
        c, g = s.cam(t); f = c['foco']
        def foto(oc):
            L = [s.st.sobre_piso(s.st.triangulos(s.a, P, ocultar=oc, **LUZ_JUEGO))] + otros; q = [np.full(len(x[0]), .6) for x in L]
            if s.teatro is not None: L.append(s.teatro if not s.e.get('vel') else (s.teatro[0] - np.array([0, 0, av - .5*s.e['vel']*s.e['dur'] + .15]), *s.teatro[1:])); q.append(np.full(len(s.teatro[0]), -1.0))          # el teatro recibe sombras pero no las hace
            s.st.sin_sombra = np.concatenate(q); return s.st.dibujar(L, camara(**c), fov=26, amb=s.luces(g), corre=(0, av), centro=(f[0], .9, max(-.4, min(1.6, f[2]))), radio=4.9 if c['distancia'] > 8.8 else 4.0, vineta=.26, glow=1.0)
        U = foto(tuple(vel)).astype(np.float32); hechos = list(vel)
        for a in sorted({s.vel[k] for k in vel}): gr = [k for k in vel if s.vel[k] == a]; U = U*(1 - a) + foto(tuple(k for k in vel if k not in gr)).astype(np.float32)*a
        U = (U + .5).clip(0, 255).astype(np.uint8)
        if s.limpio: return U
        if e.get('titulo'): s._pega(U, s.T, 32, H - 162, 1.0)
        s._pega(U, s.R, 30, H - 88 if e.get('titulo') else 28, suave((t + .05)/.12)*(1 - suave((t - e['dur'] + .10)/.10)))
        if e.get('apaga') and t > e['dur'] - e['apaga']: U = AV.cv2.convertScaleAbs(U, alpha=max(0.0, 1 - suave((t - e['dur'] + e['apaga'])/(e['apaga'] - .1))))
        return U
AV.Rodaje = Rodaje

if __name__ == '__main__':
    a = sys.argv[1:]
    if a[0] == 'junta':
        import pulpo_sonido as S; S.junta(a[1])
    elif a[0] == 'tira':          # para revisar una escena entera
        Rodaje.ss = 1; r = Rodaje(int(a[1])); r.st = Estudio(W//2, H//2, ss=2, R=2048); r.st.sin_sombra = .6; r.limpio = True; n = int(r.e['dur']*float(a[2])); w, h = 480, 270; o = Image.new('RGB', (w*5, h*math.ceil(n/5))); d = ImageDraw.Draw(o)
        for k in range(n): t = (k + .5)/float(a[2]); o.paste(Image.fromarray(r.cuadro(t)).resize((w, h), Image.LANCZOS), ((k % 5)*w, (k//5)*h)); d.text(((k % 5)*w + 6, (k//5)*h + 4), f"{r.e['clip']} {t:.2f}", fill='white')
        o.save(a[3], quality=86)
    else:
        sys.argv = [AV.__file__] + a; exec(compile(open(AV.__file__).read().split("if __name__ == '__main__':")[1].replace('\n    ', '\n'), AV.__file__, 'exec'), vars(AV))
