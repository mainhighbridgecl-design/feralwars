"""cerro.py: el escenario del Labrador nuevo: el cerro donde una noche mordió la luna. Todo facetado, como los personajes.

  cielo(luna)   la noche; luna=(azimut, altura, radio en grados) pone la luna, con su mordisco. Sin eso, solo estrellas
  lejos()       los cerros, los árboles redondos y las ventanas encendidas del pueblo
  cima()        el pasto donde está parado, los hoyos que ha cavado, lo que ha ido encontrando y el farol
  fondo()       todo junto, ya guardado para las fotos de foto.py
  aire(n)       migas de luna flotando
"""
import math, os, random, sys
import numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__)); HERR = os.path.dirname(AQUI); sys.path[:0] = [HERR, os.path.join(HERR, 'golden_retriever_boceto'), os.path.join(HERR, 'maine_coon_hembra_boceto')]
import orilla as O                                                                                                      # del Golden, solo sus ayudantes: mallas y ruido
from orilla import F, malla, ruido, normal, lista, junta, mez
from prismas import *
from raton_ladron import bola, disco, cuerda, aro
import labrador_luna as L, labrador_luna_ropa as R
F.TMP = os.path.join(os.path.dirname(F.TMP), 'labrador'); [os.makedirs(os.path.join(F.TMP, q), exist_ok=True) for q in 'MS']
X, Y, Z = V(1, 0, 0), V(0, 1, 0), V(0, 0, 1)
c_ = lambda *h: [rgb(q) for q in h]
PASTO = c_('#b6f0a0', '#62b97c', '#2f7f72', '#1c4f5c'); TIERRA = c_('#a8774f', '#74492f', '#472b22', '#2a1a1a'); COPA = c_('#7fd29a', '#3a8f86', '#255f74', '#1b3c5c'); PIEDRA = c_('#c6cdf0', '#8a8fc8', '#555a96', '#343763')
HOYOS = ((1.95, -.55, .36), (-2.05, -.95, .32), (2.75, .85, .28), (-2.75, .75, .30), (.95, -2.1, .34))

# ------------------------------------------------------------------------------ el cielo
_E = {}
def _estrellas(W=2048, H=1024):
    if 'E' not in _E:
        az = np.random.default_rng(3); E = np.zeros((H, W), np.float32)
        for _ in range(1100):
            x, y = az.integers(3, W - 3), az.integers(40, H - 3); b = az.random()**4; E[y, x] += .5 + 1.5*b
            if b > .40: E[y - 1:y + 2, x] += .55*b; E[y, x - 1:x + 2] += .55*b
        _E['E'] = E
    return _E['E']
def cielo(luna=None, fuerza=1.0, ang=48, rb=.60, dientes=4, h=.085):
    A, M, B, P = c_('#1a1556', '#4038a0', '#6a78d6', '#a9efc0'); E = _estrellas(); H, W = E.shape; sm = lambda x: (lambda t: t*t*(3 - 2*t))(np.clip(x, 0, 1))
    def f(d):
        e = d[:, 1:2]; c = B*(1 - sm((e + .03)/.26)) + M*sm((e + .03)/.26); b = sm((e - .10)/.62); c = c*(1 - b) + A*b; hz = np.exp(-(np.maximum(0, e + .02)/.07)); c = c*(1 - .55*hz) + P*.55*hz
        az, el = np.degrees(np.arctan2(d[:, 0], -d[:, 2])), np.degrees(np.arcsin(np.clip(d[:, 1], -1, 1))); i, j = np.clip(((az + 70)/140*(W - 1)).astype(int), 0, W - 1), np.clip(((el + 10)/90*(H - 1)).astype(int), 0, H - 1); st = E[j, i][:, None]*np.array([.92, 1.0, .95])
        if luna is None: return (c*fuerza + st).astype(np.float32)
        a0, e0, Rg = luna; u, v = (az - a0)*math.cos(math.radians(e0))/Rg, (el - e0)/Rg; r = np.hypot(u, v); a = math.radians(ang); dc = 1.02; cx, cy = math.cos(a)*dc, math.sin(a)*dc; db = np.hypot(u - cx, v - cy); fi = np.arctan2(v - cy, u - cx); me = a + math.pi; fi = (fi - me + math.pi) % (2*math.pi) - math.pi; de = math.acos((1 + dc*dc - rb*rb)/(2*dc)); bo = [math.atan2(math.sin(a + s*de) - cy, math.cos(a + s*de) - cx) for s in (1, -1)]; lim = max(abs((q - me + math.pi) % (2*math.pi) - math.pi) for q in bo); s = np.clip((fi + lim)/(2*lim), 0, 1); mord = rb + h*np.abs(np.sin(dientes*math.pi*s))**.7
        en = np.clip((1 - r)/.012 + .5, 0, 1)*np.clip((db - mord)/.012 + .5, 0, 1); co = mez(R.LU1, R.LU0, np.clip(.45 + .45*v - .25*u, 0, 1)[:, None]); fa = np.floor((np.sin(u*7.1 + v*3.3) + np.sin(v*8.3 - u*2.1))*2.2)/2.2; co = co*(1 + .022*fa)[:, None]
        for x, y, q in R.CRATERES:
            w = np.hypot(u - x, v - y)/q; co = co*(1 - .20*np.clip((1 - w)/.06, 0, 1))[:, None] if False else np.where((w < 1)[:, None], co*np.array([.80, .90, .68]), co); an = (w >= 1) & (w < 1.16); co = np.where(an[:, None], np.minimum(1.0, co*1.06), co)
        canto = np.clip((mord + .035 - db)/.02, 0, 1)*en; co = co*(1 - .16*canto[:, None]); halo = np.exp(-np.maximum(0, r - 1)/.16)*.34 + np.exp(-np.maximum(0, r - 1)/.75)*.30; G_ = rgb('#9df0a4'); c = c + (G_*halo[:, None])*.85*fuerza
        return (c*(1 - en[:, None]) + co*1.16*en[:, None] + st*(1 - np.clip(en + halo*1.6, 0, 1))[:, None]).astype(np.float32)
    return f

# ------------------------------------------------------------------------------ lo lejano
BRUMA = rgb('#7c9ad8')
def loma(P): x, z = P[:, 0], -P[:, 1]; return -3.4 + 1.5*np.sin(x*.11 + .6)*np.clip((z - 8)/20, 0, 1) + 1.1*np.sin(x*.23 + z*.15 + 1) + .055*np.maximum(0, z - 12) + 2.2*np.exp(-((x + 21)/9)**2 - ((z - 30)/11)**2) + 2.8*np.exp(-((x - 24)/10)**2 - ((z - 36)/12)**2)
def arbol(m, c, h, az, mat='Lejos', bruma=0.0, n=8):
    """Un árbol redondo: tres bolas de hojas y un tronco."""
    c = np.asarray(c, float); br = lambda q: mz(q, BRUMA*.9, bruma); m.tubo([c - Y*.3, c + Y*h*.45], [h*.060, h*.045], br(TIERRA[2]), mat, n=5); co = lambda u, k, cc, nn: br(mz(COPA[3], COPA[1], min(1, max(0, .40 + .45*nn[1] - .25*nn[0] + .1*nn[2]))))
    for i in range(3): a = az.uniform(0, 6.28); r = h*az.uniform(.22, .31); bola(m, c + Y*h*(.60 + .17*i) + V(math.cos(a), 0, math.sin(a))*h*(.16 - .06*i), (r, r*.86, r), co, mat, n=n, filas=(-.92, -.5, .1, .62, .95), jit=.07)
def lejos():
    L_ = []; az = np.random.default_rng(8); T = malla(np.arange(-52, 52.1, .9), np.arange(-76, -5.2, .9), loma, 3, .34); n = normal(T); c = T.mean(1); d = -c[:, 2:3]; t = np.clip(.42 + .55*n[:, 1:2] - .55*n[:, 0:1] + .30*n[:, 2:3] - .35 + az.uniform(-.08, .08, (len(T), 1)), 0, 1); q = np.clip((d - 9)/62, 0, 1)**.7*.72; L_.append(lista(T, mez(PASTO[3], PASTO[1], t)*.34*(1 - q) + BRUMA*q*.40))
    m = Modelo('Lejos', 6); m.material('Lejos', (.40, .42, .48), rug=1.0); m.material('Ventana', (.3, .22, .1), emis=(1.0, .66, .26), fuerza=1.3); m.pieza('B', (0, 0, 0)); r = random.Random(6); k = 0
    while k < 210:
        z = -9.5 - r.random()**1.2*50; x = r.uniform(-1, 1)*(9 + -z*.62); y = float(loma(np.array([[x, z]]))[0])
        if abs(x) < 5 and z > -20: continue
        arbol(m, V(x, y - .1, z), r.uniform(1.5, 2.6), r, 'Lejos', min(.66, .08 + (-z - 9)/70), n=6); k += 1
    for x, z, g, s in ((-9.5, -27, .3, 1.0), (-7.0, -28.5, -.2, 1.2), (-11.5, -30, .1, 1.1), (-5.2, -31, .5, .9), (10.5, -33, -.4, 1.1), (13.0, -32, .2, 1.0), (8.4, -35, .0, 1.2)):                                                                  # el pueblo: él jura que no fue
        y = float(loma(np.array([[x, z]]))[0]); a, b = V(math.cos(g), 0, -math.sin(g)), V(math.sin(g), 0, math.cos(g)); p = V(x, y, z); br = lambda q: mz(q, BRUMA*.8, .34); m.caja(p + Y*.55*s, a, Y, b, (.85*s, .75*s, .65*s), br(rgb('#c9b7d8')), 'Lejos', b=.04); m.loft([np.array([p + a*sx*s + b*sz*s + Y*yy*s for sx, sz in P]) for yy, P in ((1.25, ((1.05, .85), (-1.05, .85), (-1.05, -.85), (1.05, -.85))), (2.15, ((.9, .05), (-.9, .05), (-.9, -.05), (.9, -.05))))], br(rgb('#8a4a72')), 'Lejos')
        for dx in (-.38, .38): m.caja(p + a*dx*s + Y*.62*s + b*.66*s, a, Y, b, (.15*s, .19*s, .02), V(1, 1, 1), 'Ventana', b=.1)
    return junta(*L_, F.de_modelo(m))

# ------------------------------------------------------------------------------ la cima
def suelo_alto(x, z):
    r = math.hypot(x*.85, z + .1); y = .060*float(ruido(np.array([[x, z]]), 21, .95)[0])*min(1, max(0, (r - .95)/1.2)) - .034*max(0, r - 1.6)**2*1.0
    for hx_, hz, s in HOYOS: d = math.hypot(x - hx_, z - hz)/s; y += -.26*math.exp(-d**4) + .11*math.exp(-((d - 1.45)/.30)**2)
    return y
def farol(m, p, k=1.0):
    p = np.asarray(p, float); f = lambda y, r: ovalo(p + Y*y*k, X, Z, r*k, r*k, n=8, p=2.2, fase=.5); hi = lambda u, kk, c, n: mz(rgb('#3b2c5c'), rgb('#9d88c8'), min(1, max(0, .35 + .5*n[1] + .2*n[2]))); m.loft([f(0, .100), f(.02, .108), f(.05, .100), f(.065, .080)], hi, 'Metal'); m.loft([f(.070, .072), f(.12, .082), f(.21, .076), f(.24, .060)], V(1, 1, 1), 'Vela'); m.loft([f(.24, .098), f(.262, .098), f(.31, .050), f(.335, .030)], hi, 'Metal')
    for i in range(4): a = math.pi*(i + .5)/2; m.tubo([p + V(math.cos(a)*.094, .06, math.sin(a)*.094)*k, p + V(math.cos(a)*.090, .25, math.sin(a)*.090)*k], [.008*k]*2, rgb('#3b2c5c'), 'Metal', n=4)
    m.tubo([p + V(math.cos(a)*.075, .325 + math.sin(a)*.085, 0)*k for a in np.linspace(0, math.pi, 9)], [.0075*k]*9, rgb('#3b2c5c'), 'Metal', n=5)
def cima(pies=((.27, .10), (-.27, .10)), sin=()):
    m = Modelo('Cima', 7); [m.material(n, (.60, .60, .60), rug=.9) for n in ('Pelo', 'Tela', 'Cuero', 'Piel')]; m.material('Metal', (.55, .55, .58), rug=.4, met=.4); m.material('Vela', (.3, .25, .1), emis=(1.0, .66, .28), fuerza=1.2); m.material('Luna', (.20, .20, .15), emis=(.72, .92, .50), fuerza=.9); m.material('Brillo', (.1, .1, .1), emis=(1, 1, 1), fuerza=1.1); m.pieza('A', (0, 0, 0)); az = random.Random(12); S_ = suelo_alto
    for x, z, h in ((-3.9, -2.4, 3.4), (-5.3, -1.0, 3.0), (4.2, -2.8, 3.7), (5.5, -1.2, 3.1)):
        c = V(x, S_(x, z) - .1, z); m.tubo([c - Y*.1, c + V(.06, h*.25, 0), c + V(-.04, h*.5, .05)], [h*.070, h*.052, h*.040], lambda u, k, cc, n: mz(TIERRA[3], TIERRA[1], min(1, max(0, .4 + .4*n[2] - .2*n[0]))), 'Pelo', n=8)
        for i in range(7): a = 6.28*i/7 + .4; r = h*az.uniform(.17, .23); q = c + Y*h*(.58 + .30*(i % 3)/2) + V(math.cos(a), 0, math.sin(a))*h*(.20 if i % 3 < 2 else .06); bola(m, q, (r, r*.86, r), lambda u, k, cc, nn: mz(COPA[3], COPA[0], min(1, max(0, .30 + .42*nn[1] - .22*nn[0] + .18*nn[2]))), 'Pelo', n=10, jit=.07)
    if 'cosas' not in sin:
        x, z, s = HOYOS[0]; y = S_(x + .48, z); R.huesito(m, V(x + .36, S_(x + .36, z + .10) + .13, z + .10), uni(V(.45, .9, .1)), 2.3, col=lambda u, k, c, n: mz(R.K2, R.K0, min(1, max(0, .5 + .4*n[1] + .2*n[2])))); x2 = x - .46; R.huesito(m, V(x2, S_(x2, z + .34) + .05, z + .34), uni(V(1, .08, .5)), 1.5)
        x, z, s = HOYOS[1]; c = V(x - .42, S_(x - .42, z + .15) + .02, z + .15); e = uni(V(-.5, .85, .2)); S, N = marco(e, Z); m.loft([ovalo(c + e*yy, S, N, r, r, n=14, p=2, fase=.5) for yy, r in ((-.10, .15), (.05, .20), (.17, .19), (.25, .11), (.33, .085), (.37, .11), (.39, .10))], lambda u, k, cc, n: mz(rgb('#a8402e'), R.K0, .9) if .55 < u < .63 else mz(rgb('#6b2a24'), rgb('#e07a52'), min(1, max(0, .45 + .45*n[1] + .2*n[2]))), 'Cuero', (True, False), jit=.05)           # un jarro viejo
        x, z = -1.32, -.50; y = S_(x, z); K = [az.uniform(.85, 1.15) for _ in range(9)]; an = lambda k, h: np.array([V(x + math.cos(t)*.27*k*K[i], y + h*.27, z + math.sin(t)*.24*k*K[i]) for i, t in enumerate(2*math.pi*j/9 for j in range(9))]); m.loft([an(1.1, -.2), an(1.12, .30), an(.84, .74), an(.2, .84)], lambda u, k, c, n: mz(PIEDRA[3], PIEDRA[0], min(1, max(0, .36 + .4*n[1] - .2*n[0] + .2*n[2]))), 'Pelo', jit=.07); farol(m, V(x, y + .215, z), 1.15)
        for x, z, k in ((1.28, -.95, 1.6), (1.45, -1.05, 1.1), (-1.75, .45, 1.3), (-1.90, .58, .9), (2.3, .35, 1.2), (-3.0, -.1, 1.5), (3.3, .1, 1.6), (.35, -1.75, 1.2)): R.hongo(m, V(x, S_(x, z) - .005, z), uni(V(az.uniform(-.2, .2), 1, az.uniform(-.2, .2))), k)
    for x, z, s in ((-2.3, 1.45, .20), (2.15, 1.55, .17), (3.5, .9, .28), (-3.6, .55, .30)):
        y = S_(x, z); K = [az.uniform(.85, 1.15) for _ in range(9)]; an = lambda k, h: np.array([V(x + math.cos(t)*s*k*K[i], y + h*s, z + math.sin(t)*s*k*K[i]*.85) for i, t in enumerate(2*math.pi*j/9 for j in range(9))]); m.loft([an(1.1, -.2), an(1.12, .25), an(.86, .66), an(.25, .84)], lambda u, k, c, n: mz(PIEDRA[3], PIEDRA[0], min(1, max(0, .36 + .4*n[1] - .2*n[0] + .2*n[2]))), 'Pelo', jit=.08)
    for _ in range(520):                                                                                                   # pasto
        x, z = az.uniform(-4.6, 4.6), az.uniform(-3.2, 2.9); r = math.hypot(x, z - .1)
        if r < .72 or any(math.hypot(x - a, z - b) < 1.55*s for a, b, s in HOYOS) or az.random() > min(1, .30 + .32*r): continue
        y = S_(x, z) - .02
        for i in range(az.randint(3, 5)): a = az.uniform(0, 6.28); u_ = uni(V(math.cos(a)*.45, 1, math.sin(a)*.45)); t = az.random(); m.mechon(V(x + math.cos(a)*.02, y, z + math.sin(a)*.02), u_, az.uniform(.07, .17), .018, .008, mz(PASTO[3], PASTO[2], t), mz(PASTO[1], PASTO[0], t*.7), arriba=V(-math.cos(a), .4, -math.sin(a)), dobla=V(math.cos(a), -.4, math.sin(a))*.3, mat='Pelo')
    m.hornear_luz(dirs=26, dist=.6, suelo=-9); Q = F.de_modelo(m)
    T = malla(np.arange(-7.4, 7.5, .115), np.arange(-5.2, 6.4, .115), lambda P: np.array([suelo_alto(*q) for q in P]), 4, .26); n = normal(T); c = T.mean(1); q = np.random.default_rng(6); u = q.uniform(0, 1, (len(T), 1)); C = mez(PASTO[3], PASTO[1], np.clip(.52 + u*.30 - 1.1*n[:, 0:1] + .8*n[:, 2:3] - 1.8*(1 - n[:, 1:2]) + .18*ruido(c[:, [0, 2]], 5, .8)[:, None], 0, 1)); so = np.ones((len(T), 1)); tz = mez(TIERRA[2], TIERRA[0], np.clip(.35 + .5*u - .8*n[:, 0:1], 0, 1)); w = np.zeros(len(T)); ho = np.ones(len(T))
    for a, b, s in HOYOS: d = np.hypot(c[:, 0] - a, c[:, 2] - b)/s; w = np.maximum(w, np.clip((1.95 + .25*u[:, 0] - d)/.22, 0, 1)); ho *= 1 - .66*np.exp(-(d/.95)**4)
    for x0, z0 in pies: so *= 1 - .44*np.exp(-(((c[:, 0] - x0)/.24)**2 + ((c[:, 2] - z0)/.30)**2))[:, None]
    C = (C*(1 - w[:, None]) + tz*w[:, None])*ho[:, None]; return junta(Q, lista(T, C*.46*so))
def fondo(pies=True, sin=()):
    r = F.TMP + f"/M/cima{'' if pies else '_sp'}{''.join('_' + s for s in sin)}.npz"; l = F.TMP + '/M/lejos.npz'
    if not os.path.exists(l): np.savez(l + '.tmp.npz', *lejos()); os.replace(l + '.tmp.npz', l)
    if not os.path.exists(r): np.savez(r + '.tmp.npz', *junta(cima(((.27, .10), (-.27, .10)) if pies else (), sin), F.abre(l))); os.replace(r + '.tmp.npz', r)
    return F.abre(r)
def aire(n, semilla=3, caja_=((-3.4, 3.4), (.15, 3.8), (-3.0, 1.6)), k=1.0):
    az = random.Random(semilla); m = Modelo('Aire', 3); m.material('Miga', (.4, .4, .3), emis=(.75, .95, .48), fuerza=.95); m.pieza('A', (0, 0, 0))
    for i in range(n): p = V(*(az.uniform(a, b) for a, b in caja_)); r = az.uniform(.005, .014)*k; m.gema(p, uni(V(az.uniform(-1, 1), 1, az.uniform(-1, 1))), r, r*.9, V(1, 1, 1), 'Miga', n=5, jit=0, jit_p=0)
    return F.de_modelo(m)
def luces(clave=-36, el=40, k=1.0, contra=1.0):
    L_ = F.luz; return dict(luces=[L_(clave, el, 'fff2e2', 2.35*k, True, espec=.5, deja=.14), L_(200, 34, 'c6ffb0', 1.75*contra, True, espec=.5), L_(146, 28, 'b08cff', 1.35*contra, solo=True), L_(clave + 105, 14, 'b6bcff', .85*k, solo=True)], cielo='bcbcff', cielo_e=.92, suelo='b6e6c8', suelo_e=.62, borde='d4ffc8', borde_e=.40, refleja='ecfff0', refleja_e=1.0)
NIEBLA = ('6f86d2', 12.0, 78.0, .24); FAROL = (V(-1.30, .62, -.28), 'ffc06a', 1.0, 1.4, True)
LUNA = (0, 10.5, 12.5)
if __name__ == '__main__':                                                                                              # una mirada al lugar, con él puesto
    f = sys.argv[1:]; fo = fondo(); c = [(fo, 0), (aire(120), 0)] + ([(F.pon(F.abre(F.TMP + f'/M/{f[0]}.npz'), 10), 1)] if f else []); I = []
    for cam, lu in ((dict(giro=0, alt=2, dist=9.2, mira=(0, 1.35, 0), fov=28), None), (dict(giro=0, alt=-4, dist=7.9, mira=(0, 1.62, 0), fov=31), LUNA)): I.append(F.foto(c, cam, 760, 980, luces(), ss=1, fondo=cielo(lu), abre=1.6, centro=(0, 1.3, 0), radio=3.4, niebla=NIEBLA, glow=.55, satura=1.08, puntos=[FAROL]))
    F.tira(I, 2).save('/tmp/lab/cerro.jpg', quality=90)
