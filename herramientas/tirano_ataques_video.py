"""Video de los ataques del Cocodrilo tirano: 7 físicos, la rabieta y 6 mágicos, con muñecos de práctica que actúan (vuelan, quedan de
panqueque, dan vueltas en los dientes, flotan en la burbuja...).

Uso: igual que tirano_video.py: prueba | mirar | rodar | junta
"""
import math, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault('ARDILLA', os.environ.get('TIRANO', os.path.join(RAIZ, 'arte3d/pruebas/cocodrilo/Cocodrilo_tirano.glb'))); os.environ.setdefault('SALIDA', '/tmp/tirano_ataques')
import ardilla_video as AV
from ardilla_video import C, E, ks, bamboleo
from lamina_personaje import *
from actor import suave
from prismas import *
import tirano_ataques as A
from tirano_ataques import GOLPES, K, arco, LLU_T, LLU_P, R_BUR, FAU
from tirano_efectos import VELOS
NIVEL, TITULO = 'Nv 19', 'COCODRILO TIRANO'; TAU = 2*math.pi; CEN = V(0, .42, 0)          # el centro del muñeco


# ------------------------------------------------------------------------------ cómo actúan los muñecos
def rota(eje, g):
    k = uni(np.asarray(eje, float)); a = math.radians(g); x, y, z = k; Q = np.array([[0, -z, y], [z, 0, -x], [-y, x, 0]]); return np.eye(3) + math.sin(a)*Q + (1 - math.cos(a))*Q @ Q
def lugar_m(c, R=np.eye(3), s=(1, 1, 1)):
    """Matriz del muñeco con su CENTRO en c."""
    M = np.eye(4); M[:3, :3] = R @ np.diag(np.asarray(s, float)); M[:3, 3] = np.asarray(c, float) - M[:3, :3] @ CEN; return M
def cara_a(x, z): return ry(math.atan2(-x, -z))          # mirando al rey
def vuela(t, t0, T, a, b, alto, eje, g, R0, rebote=.22):
    """Sale volando de a, da vueltas y queda tirado en b (g termina en 80 o -80 de más: acostado), con dos rebotes."""
    u = min(1, max(0, (t - t0)/T)); c = arco(a, b, u, alto); q = g*u; w = t - t0 - T
    if w > 0: c = c + V(0, rebote*abs(math.sin(math.pi*w/.26))*math.exp(-6*w), 0); q = g + 7*math.exp(-6*w)*math.sin(TAU*3*w)
    return lugar_m(c, rota(eje, q) @ R0)
def aplastado(t, t0, t1, c, R0, k=.12):
    """Panqueque entre t0 y t1; después salta de vuelta a su forma como un resorte."""
    h = K(t, (t0 - .03, 1), (t0 + .02, k), (t1, k), (t1 + .10, 1.35, 'd'), (t1 + .20, .82), (t1 + .30, 1.08), (t1 + .40, 1)); y = .30*math.sin(math.pi*min(1, max(0, (t - t1)/.26)))*(t > t1); M = np.eye(4); M[:3, :3] = R0 @ np.diag([1/math.sqrt(h), h, 1/math.sqrt(h)]); M[:3, 3] = V(c[0], y + .005, c[2]); return M
def M4(R, p): M = np.eye(4); M[:3, :3] = R; M[:3, 3] = p; return M
D = lambda x, z, golpes=(), **k: dict(p=(x, z), golpes=list(golpes) if not callable(golpes) else golpes, **k)

REMA = lambda t: (float(ks(t, (.745, 0), (.775, 76), (.815, 87, 'd'), (1.32, 84), (1.42, 58), (1.56, -28, 'd'), (1.68, 14), (1.84, -5))), 0.0)
def mordido(s, t):
    """Mira pasar dos tarascones; el tercero lo agarra de la cabeza, lo sacude y lo revolea."""
    b = GOLPES['Mordida'][2]; R0 = cara_a(0, 1)
    if t < b: return None
    H0 = s.pieza_en('Cabeza', b); M0 = lugar_m(V(-.10, .42, 2.46), R0); q = min(t, 1.50); M = s.pieza_en('Cabeza', q) @ np.linalg.inv(H0) @ M0
    if t > 1.50: a = (M @ np.append(CEN, 1))[:3]; M = vuela(t, 1.50, .50, a, V(.2, .17, 4.7), .75, (1, 0, 0), 440, M[:3, :3])
    return M
def coleteado(i):
    a, b, t0 = ((V(1.9, .42, .6), V(2.8, .17, 1.7), .76), (V(-1.4, .42, 1.5), V(-3.0, .17, -.1), .88))[i]; return lambda s, t: None if t < t0 else vuela(t, t0, .62, a, b, .95, ((1, 0, -.6), (.2, 0, 1))[i], 440, cara_a(a[0], a[2]))
def tundido(s, t): return None if t < 1.70 else vuela(t, 1.70, .70, V(0, .42, 2.30), V(1.1, .17, 4.3), 1.15, (1, 0, -.7), 800, cara_a(0, 1))
def girado(s, t):
    b = GOLPES['Giro_muerte'][0]
    if t < b: return None
    H0 = s.pieza_en('Cabeza', b); M0 = lugar_m(V(0, .42, 2.52), cara_a(0, 1)); M = s.pieza_en('Cabeza', min(t, 2.12)) @ np.linalg.inv(H0) @ M0
    if t > 2.12: a = (M @ np.append(CEN, 1))[:3]; M = vuela(t, 2.12, .55, np.maximum(a, V(-9, .3, -9)), V(.7, .17, 4.2), .85, (1, 0, -.3), 440, M[:3, :3])
    return M
def panqueque(s, t): return None if t < 2.02 else aplastado(t, 2.05, 3.42, V(0, 0, 1.85), cara_a(0, 1), .10)
def empujado(s, t):
    """El rugido lo arrastra por el piso, tieso, hasta que se cae de espaldas."""
    if t < 1.72: return None
    z = K(t, (1.72, 2.3), (2.55, 4.1, 'd'), (2.75, 4.2)); g = K(t, (1.72, 0), (1.85, 34, 'd'), (2.40, 40), (2.62, 84, 'a'), (2.70, 76), (2.78, 84)); return M4(rota((1, 0, 0), g + 3*math.sin(TAU*14*t)*(t < 2.45)) @ cara_a(0, 1), V(0, 0, z))
def tragado(s, t):
    if t < 1.80: return None
    y = K(t, (1.80, 0), (2.10, .98, 'd'), (2.2, .95)); return 'nada' if t > 2.14 else M4(rota((1, 0, .3), 14*math.sin(TAU*5*t)) @ cara_a(0, 1), FAU + V(0, y, 0))
def picoteado(s, t): return None if t < 3.115 else vuela(t, 3.115, .55, V(0, .42, 2.80), V(.3, .17, 4.2), .85, (1, 0, .2), 440, cara_a(0, 1))
def embotellado(s, t):
    if t < 2.05: return None
    y = K(t, (2.05, .42), (2.40, R_BUR), (3.05, R_BUR + .78, 's'), (3.38, R_BUR + .82)); g = K(t, (2.05, 0), (3.38, 150)); R = rota((.3, .2, 1), g) @ cara_a(0, 1)
    if t <= 3.38: return lugar_m(V(.03*math.sin(t*5), y + .04*math.sin(t*4), 2.80), R)
    u = min(1, (t - 3.38)/.34); w = max(0, t - 3.72); return lugar_m(V(0, y + (.17 - y)*u*u + .20*abs(math.sin(math.pi*w/.26))*math.exp(-6*w), 2.80), rota((.3, .2, 1), 150*(1 - u)) @ rota((1, 0, 0), 84*u) @ cara_a(0, 1))
def revolcado(s, t):
    if t < 2.20: return None
    z = K(t, (2.20, 2.80), (2.40, 3.15), (3.05, 4.75, 'l')); R0 = cara_a(0, 1)
    if t < 3.05: return lugar_m(V(.10*math.sin(t*6), .42 + .55*suave((t - 2.2)/.35) + .10*math.sin(t*9), z), rota((1, 0, .15), 520*(t - 2.20)) @ R0)
    return vuela(t, 3.05, .30, V(.10*math.sin(3.05*6), .97 + .10*math.sin(3.05*9), 4.75), V(.1, .17, 5.7), .15, (1, 0, .15), 1160 - 520*.85 - 716 + 360, rota((1, 0, .15), 520*.85) @ R0)
def ensapado(i):
    c, a = LLU_P[i], LLU_T[i]; return lambda s, t: None if t < a - .04 else aplastado(t, a, a + .72, c, cara_a(c[0], c[2]), .14)
def clavado(s, t):
    """La corona le cae encima; cada palmada lo clava más. Al final le queda afuera solo la cabeza."""
    if t < 2.05: return None
    if t < 3.24: return 'nada'
    w = t - 3.24; return M4(rota((.4, 0, 1), 13*math.exp(-1.6*w)*math.sin(TAU*3.2*w)) @ cara_a(0, 1), V(0, -.50, 2.80))
def tirado(x, z, yaw, g=84): return lambda s, t: lugar_m(V(x, .17, z), ry(math.radians(yaw)) @ rota((1, 0, 0), g))


# ------------------------------------------------------------------------------ guion
FI, MA, RA = ('FÍSICO', (226, 82, 58)), ('MÁGICO', (150, 92, 236)), ('RABIETA', (236, 160, 40))
G_ = lambda c, *f: [(a, q) for a, q in zip(GOLPES[c], f)]
ESCENAS = [
    E('Todos sus ataques', 'Te_vio', 2.4, C(0, -16, 3, 6.6, 0, 1.24, 0), C(.12, -16, 2, 7.8, 0, 1.54, 0, 'd'), C(.80, -30, 5, 7.0, -.10, 1.24, -.10), C(1.10, -8, 2, 5.6, -.04, 1.22, .20, 'd'), C(2.4, -22, 4, 6.8, 0, 1.14, .10), tiembla=(.99, .010), titulo=True, tipo=None),
    E('Remazo con salto', 'Remazo', 1.95, C(0, -50, 7, 8.4, 0, 1.15, .70), C(.38, -50, 5, 10.2, 0, 1.72, .60), C(.60, -51, 6, 10.2, 0, 1.70, .65), C(.78, -54, 9, 7.8, 0, .92, .95, 'd'), C(1.95, -48, 7, 8.3, 0, 1.05, .70), munecos=[D(.05, 1.93, REMA)], tiembla=(.755, .050), tipo=FI),
    E('Mordida triple', 'Mordida', 2.1, C(0, -60, 6, 8.0, 0, 1.14, .95), C(.84, -60, 6, 8.0, 0, 1.22, 1.0), C(.97, -62, 6, 7.0, 0, .98, 1.3, 'd'), C(1.42, -60, 7, 8.2, 0, 1.12, 1.4), C(2.1, -54, 8, 9.8, 0, 1.12, 1.75), munecos=[D(-.10, 2.46, [(.30, 9, 4), (.567, 14, -6)], mueve=mordido)], tiembla=[(.30, .010), (.567, .014), (.933, .036)], tipo=FI),
    E('Coletazo de barro', 'Coletazo', 2.0, C(0, -26, 14, 10.0, 0, .95, .10), C(.55, -28, 15, 10.6, 0, .92, .15), C(1.3, -22, 13, 10.6, 0, .95, .20), C(2.0, -26, 10, 9.4, 0, 1.0, 0), munecos=[D(1.90, .60, mueve=coleteado(0)), D(-1.40, 1.50, mueve=coleteado(1))], tiembla=[(.76, .022), (.88, .024)], tipo=FI),
    E('Tunda real', 'Tunda', 2.9, C(0, -46, 8, 8.8, 0, 1.08, .95), C(.9, -44, 8, 8.8, 0, 1.02, 1.05), C(1.42, -40, 11, 9.8, 0, 1.0, 1.0), C(1.74, -44, 10, 10.0, 0, 1.0, 1.55, 'd'), C(2.9, -40, 9, 10.6, 0, 1.0, 1.55), munecos=[D(0, 2.25, [(.44, 14, -58), (.90, 14, 62)], mueve=tundido)], tiembla=[(.44, .020), (.90, .022), (1.70, .042)], tipo=FI, nuevo=True),
    E('Sapazo de golf', 'Sapazo', 3.9, C(0, -34, 9, 9.4, 0, 1.08, .4), C(.62, -44, 7, 7.8, -.40, 1.04, .35), C(1.45, -46, 6, 7.3, -.45, 1.06, .35), C(1.80, -44, 7, 8.4, -.30, 1.10, .50), C(1.98, -40, 9, 10.2, 0, 1.08, 1.25, 'd'), C(2.7, -36, 9, 10.0, 0, 1.08, 1.1), C(3.9, -28, 8, 9.0, 0, 1.08, .35), munecos=[D(0, 2.88, lambda t: (float(ks(t, (2.14, 0), (2.36, 84, 'a'), (2.44, 70, 'd'), (2.54, 85, 'a'), (3.9, 85))), 0.0))], tiembla=[(1.895, .024), (2.14, .026)], tipo=FI, nuevo=True),
    E('Giro de la muerte', 'Giro_muerte', 4.0, C(0, -40, 8, 9.4, 0, 1.25, .7), C(.48, -44, 8, 10.4, 0, 1.62, 1.0), C(.95, -48, 9, 10.2, -.1, 1.50, 1.1), C(1.55, -42, 10, 9.0, -.15, 1.05, 1.1), C(2.1, -40, 10, 9.2, 0, 1.05, 1.5), C(2.7, -36, 9, 10.2, 0, 1.25, 1.1), C(4.0, -28, 7, 9.0, 0, 1.30, .2), munecos=[D(0, 2.52, mueve=girado)], tiembla=[(.60, .034), (1.2, .012), (1.6, .012), (2.12, .026)], tipo=FI, nuevo=True),
    E('Panzazo desde el sapo', 'Panzazo', 4.0, C(0, -44, 9, 9.4, 0, 1.15, .6), C(.95, -44, 8, 9.6, 0, 1.40, .8), C(1.45, -46, 3, 12.6, 0, 2.75, 1.1), C(1.72, -47, 4, 12.6, 0, 2.60, 1.3), C(2.10, -50, 11, 10.6, 0, 1.15, 1.5, 'a'), C(3.0, -46, 11, 9.4, 0, 1.0, 1.4), C(3.35, -44, 9, 9.8, 0, 1.3, 1.1), C(4.0, -38, 9, 9.6, 0, 1.15, .85), munecos=[D(0, 1.85, mueve=panqueque)], tiembla=[(.84, .010), (2.08, .070)], tipo=FI, nuevo=True),
    E('Rabieta real', 'Ira', 3.0, C(0, -34, 7, 8.8, 0, 1.08, .7), C(1.05, -32, 6, 8.2, 0, 1.15, .7), C(1.45, -32, 5, 7.4, 0, 1.30, .6), C(1.76, -46, 7, 9.8, 0, 1.18, 1.4, 'd'), C(3.0, -44, 8, 10.2, 0, 1.12, 1.6), munecos=[D(0, 2.3, mueve=empujado)], tiembla=[(.42, .016), (.74, .016), (1.06, .030), (1.66, .040), (1.95, .028), (2.2, .018)], tipo=RA),
    E('Fauces de barro', 'Fauces', 4.2, C(0, -34, 7, 9.0, 0, 1.12, .7), C(.55, -38, 7, 9.0, 0, 1.28, .7), C(1.0, -58, 11, 11.2, 0, 1.18, 1.35), C(1.75, -56, 11, 11.0, 0, 1.2, 1.5), C(2.14, -54, 9, 10.8, 0, 1.45, 1.6, 'd'), C(2.55, -52, 10, 10.6, 0, 1.12, 1.45), C(3.3, -30, 6, 7.6, 0, 1.22, .3), C(4.2, -24, 6, 7.0, 0, 1.18, 0), munecos=[D(0, 2.75, [(1.50, 8, 10)], mueve=tragado)], tiembla=[(1.12, .018), (1.76, .030), (2.14, .044), (2.46, .034), (2.72, .016)], tipo=MA),
    E('La corte de luz', 'Luciernagas', 4.4, C(0, -34, 7, 8.6, 0, 1.12, .7), C(.6, -32, 6, 8.2, 0, 1.22, .7), C(1.2, -26, 5, 10.0, 0, 1.60, .5), C(1.66, -28, 5, 10.2, 0, 1.60, .6), C(2.02, -48, 8, 10.8, 0, 1.42, 1.3), C(3.1, -48, 9, 10.2, 0, 1.20, 1.45), C(3.5, -44, 8, 9.8, 0, 1.20, 1.2), C(4.4, -28, 6, 7.8, 0, 1.22, .3), munecos=[D(0, 2.80, [(a, 11, 13*(-1)**i) for i, a in enumerate(GOLPES['Luciernagas'][:-1])], mueve=picoteado)], tiembla=[(a, .006) for a in GOLPES['Luciernagas'][:-1]] + [(3.115, .030)], tipo=MA, nuevo=True),
    E('Burbuja calabozo', 'Burbuja', 4.9, C(0, -38, 7, 8.6, 0, 1.12, .7), C(.7, -40, 6, 8.2, 0, 1.22, .7), C(1.0, -42, 6, 8.7, 0, 1.08, .9), C(1.7, -50, 7, 9.8, 0, 1.18, 1.25), C(2.3, -52, 8, 10.4, 0, 1.22, 1.45), C(3.3, -52, 6, 10.2, 0, 1.36, 1.45), C(3.74, -50, 8, 10.0, 0, 1.14, 1.3), C(4.9, -38, 7, 8.4, 0, 1.18, .7), munecos=[D(0, 2.80, mueve=embotellado)], tiembla=[(3.38, .026), (3.72, .016)], tipo=MA, nuevo=True),
    E('Marea real', 'Marea', 4.2, C(0, 44, 8, 9.0, 0, 1.08, .7), C(1.3, 50, 9, 9.8, 0, 1.02, 1.15), C(2.2, 54, 10, 11.8, 0, 1.0, 2.0), C(3.1, 54, 11, 12.8, 0, 1.0, 2.6), C(4.2, 46, 8, 11.0, 0, 1.05, 1.7), munecos=[D(0, 2.80, mueve=revolcado)], tiembla=[(.55, .012), (1.50, .022), (2.20, .030), (3.10, .028)], tipo=MA, nuevo=True),
    E('Lluvia de sapos', 'Lluvia_sapos', 4.9, C(0, -34, 7, 9.4, 0, 1.18, .8), C(.6, -34, 5, 9.8, 0, 1.52, .8), C(1.3, -44, 10, 11.4, 0, 1.28, 1.5), C(2.85, -44, 10, 11.0, 0, 1.22, 1.4), C(3.16, -22, 5, 7.4, 0, 1.70, .3), C(3.9, -14, 4, 5.8, 0, 1.86, .15), C(4.9, -22, 5, 7.0, 0, 1.50, .2), munecos=[D(LLU_P[i][0], LLU_P[i][2], mueve=ensapado(i)) for i in (1, 3, 4)], tiembla=[(a, .014) for a in LLU_T] + [(3.10, .016)], tipo=MA, nuevo=True),
    E('Corona pesada', 'Corona_pesada', 4.7, C(0, -32, 6, 8.6, 0, 1.15, .7), C(.62, -34, 5, 8.4, 0, 1.30, .7), C(.98, -38, 4, 11.2, 0, 1.95, .9), C(1.42, -52, 9, 12.0, 0, 1.62, 1.45), C(1.98, -52, 10, 11.8, 0, 1.45, 1.5), C(2.10, -54, 11, 10.8, 0, 1.18, 1.55, 'd'), C(3.2, -50, 10, 10.8, 0, 1.25, 1.4), C(3.62, -42, 7, 10.2, 0, 1.55, 1.1), C(4.7, -28, 6, 8.6, 0, 1.30, .7), munecos=[D(0, 2.80, mueve=clavado)], tiembla=[(2.05, .080), (2.50, .034), (2.86, .034)], tipo=MA, nuevo=True),
    E('Y se ríe último', 'Celebra', 4.0, C(0, -12, 3, 5.4, -.12, 1.50, .22), C(.5, -10, 3, 4.7, -.20, 1.52, .28, 'd'), C(1.0, -10, 3, 4.8, -.18, 1.52, .28), C(1.5, -22, 5, 6.2, 0, 1.20, .1), C(4.0, -34, 9, 8.8, 0, 1.02, .2), munecos=[D(1.55, 1.35, mueve=tirado(1.55, 1.35, 50)), D(-1.25, 1.75, mueve=tirado(-1.25, 1.75, -70)), D(.35, 2.25, mueve=tirado(.35, 2.25, 160))], tiembla=(.47, .010), ini=1.55, apaga=.8, tipo=None),
]
N = 0
for e in ESCENAS:
    e['corte'] = True
    if e['tipo']: N += 1; e['num'] = N
AV.ESCENAS = ESCENAS; FPS = AV.FPS; OUT = AV.OUT

def rotulo(e):
    """Número, si es físico o mágico (con su color), el nombre y si es nuevo."""
    p, b = letra(28, 700), letra(17, 900); d = ImageDraw.Draw(Image.new('L', (4, 4))); P = []; x = 20; tipo = e['tipo']
    if tipo: P.append(('n', str(e['num']), x)); x += int(d.textlength(str(e['num']), font=letra(26, 900))) + 14; w = int(d.textlength(tipo[0], font=b)) + 24; P.append(('t', tipo, x, w)); x += w + 14
    P.append(('x', e['texto'], x)); x += int(d.textlength(e['texto'], font=p))
    if e.get('nuevo'): w = int(d.textlength('NUEVO', font=b)) + 22; x += 16; P.append(('w', 'NUEVO', x, w)); x += w
    w, h, k = x + 22, 54, 4; R = Image.new('RGBA', (w, h), (22, 25, 38, 0)); ma = Image.new('L', (w*k, h*k), 0); ImageDraw.Draw(ma).rounded_rectangle((0, 0, w*k - 1, h*k - 1), h*k//2, fill=226); R.putalpha(ma.resize((w, h), Image.LANCZOS))
    def pastilla(x, w, col):
        c = Image.new('L', (w*k, 30*k), 0); ImageDraw.Draw(c).rounded_rectangle((0, 0, w*k - 1, 30*k - 1), 15*k, fill=255); c = c.resize((w, 30), Image.LANCZOS); R.paste(Image.new('RGBA', (w, 30), (*col, 255)), (x, 12), c)
    for q in P:
        if q[0] == 't': pastilla(q[2], q[3], q[1][1])
        if q[0] == 'w': pastilla(q[2], q[3], ORO)
    d = ImageDraw.Draw(R)
    for q in P:
        if q[0] == 'n': d.text((q[2], h/2), q[1], font=letra(26, 900), fill=(*ORO, 255), anchor='lm')
        elif q[0] == 't': d.text((q[2] + q[3]/2, h/2), q[1][0], font=b, fill=(255, 255, 255, 255), anchor='mm')
        elif q[0] == 'w': d.text((q[2] + q[3]/2, h/2), q[1], font=b, fill=(40, 26, 10, 255), anchor='mm')
        else: d.text((q[2], h/2), q[1], font=p, fill=(247, 245, 252, 255), anchor='lm')
    return np.array(R)

class Rodaje(AV.Rodaje):
    limpio = False          # sin rótulos (para la lámina)
    def __init__(s, i):
        super().__init__(i); s.R = rotulo(s.e); s.nom = {n['name']: k for k, n in enumerate(s.a.nodos)}
        T = Image.new('RGBA', (900, 74), (242, 238, 252, 0)); d = ImageDraw.Draw(T); f = letra(48, 900); d.text((2, 4), NIVEL, font=f, fill=(*ORO, 255)); d.text((2 + d.textlength(NIVEL, font=f) + 26, 4), TITULO, font=f, fill=(*CLARO, 255)); s.T = np.array(T); s.st = Estudio(AV.W, AV.H, ss=2, R=3072); s.st.sin_sombra = .6
    def pose(s, t): return super().pose(t + s.e.get('ini', 0))
    def pieza_en(s, n, t): return s.pose(t)[s.nom[n]]
    def cuadro(s, t):
        e = s.e; P = s.pose(t); vel = [k for k in VELOS if np.linalg.norm(P[s.nom[k]][:3, :3], axis=0).min() > .03]; otros = []
        for q in e.get('munecos', []):
            L = s.m.locales(None, 0); x, z = q['p']; M = q['mueve'](s, t) if q.get('mueve') else None
            if isinstance(M, str): continue
            if M is None: bx, bz = bamboleo(t, q['golpes']); L[s.ix['Palo']][1] = cuat(giro(-min(88, bx), 0, bz)); L[s.ix['Cara']][1] = cuat(giro(-.5*bamboleo(t - .05, q['golpes'])[0], 0, .5*bamboleo(t - .05, q['golpes'])[1])); M = M4(cara_a(x, z), V(x, 0, z))
            otros.append(s.st.sobre_piso(s.st.triangulos(s.m, {k: M @ v for k, v in s.m.componer(L).items()}, **LUZ_JUEGO)))
        c, g = s.cam(t); f = c['foco']
        def foto(oc): return s.st.dibujar([s.st.sobre_piso(s.st.triangulos(s.a, P, ocultar=oc, **LUZ_JUEGO))] + otros, camara(**c), fov=26, amb=taller(g, 40, 44, True), corre=(0, 0), centro=(f[0], .9, max(-.4, min(1.6, f[2]))), radio=4.9 if c['distancia'] > 8.8 else 4.0, vineta=.26, glow=1.0)
        U = foto(tuple(vel))
        if vel: a = VELOS[vel[0]]; U = (U*(1 - a) + foto(())*a + .5).astype(np.uint8)
        if s.limpio: return U
        if e.get('titulo'): s._pega(U, s.T, 32, 26, 1.0)
        s._pega(U, s.R, 30, 104 if e.get('titulo') else 28, suave((t + .05)/.12)*(1 - suave((t - e['dur'] + .10)/.10)))
        if e.get('apaga') and t > e['dur'] - e['apaga']: U = AV.cv2.convertScaleAbs(U, alpha=max(0.0, 1 - suave((t - e['dur'] + e['apaga'])/(e['apaga'] - .1))))
        return U
AV.Rodaje = Rodaje

if __name__ == '__main__':
    a = sys.argv[1:]
    if a[0] == 'junta':
        import tirano_ataques_sonido as S; S.junta(a[1])
    elif a[0] == 'tira':          # tira <escena> <por segundo> salida.jpg : para revisar una escena entera
        r = Rodaje(int(a[1])); n = int(r.e['dur']*float(a[2])); w, h = 480, 270; o = Image.new('RGB', (w*5, h*math.ceil(n/5)))
        for k in range(n): o.paste(Image.fromarray(r.cuadro((k + .5)/float(a[2]))).resize((w, h), Image.LANCZOS), ((k % 5)*w, (k//5)*h))
        o.save(a[3], quality=88)
    else:
        sys.argv = [AV.__file__] + a; exec(compile(open(AV.__file__).read().split("if __name__ == '__main__':")[1].replace('\n    ', '\n'), AV.__file__, 'exec'), vars(AV))
