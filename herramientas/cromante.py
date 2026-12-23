"""Cromante, el camaleón mago: la mascota que pega desde lejos.

Quién es: nació sin color, blanco como una perla, y cada color que tiene se lo presta un elemento. Si se pone rojo viene fuego; celeste, hielo; amarillo,
rayo. La cola en espiral es su báculo y al centro flota un prisma. La luz se la pone Chispa, una luciérnaga que vive con él: él jura que es su mejor amiga,
pero la boca se le hace agua cada vez que la mira. En la cinta del sombrero lleva tres gemas, una por elemento: se encienden con cada hechizo, y con las
tres encendidas puede lanzarlos juntos. En el costado derecho lleva su libro de colores y en el izquierdo tres frascos, por si se le olvida alguno.

Todo es nuevo: cuerpo, esqueleto y animaciones. La piel cambia de color en el sombreador (piel_cromante.gdshader); acá va blanca, con su sombra.
Lo que el modelo le cuenta al sombreador:
  COLOR.a  1 piel · 0.9 mojado (ojos, boca) · 0.8 oro · 0.7 tela y cuero · 0.6 cristal · menos de 0.55 brilla
  UV       el lugar del dibujo sobre la piel (rayas, manchas y escamas): el costado, visto de lado
  UV2      (recorrido: 0 en la punta de la cola, 1 en la nariz: por ahí corre el cambio de color,
            grupo: 0 piel, 1 lo que lleva el color fuerte, 3 iris, 4 5 6 fuego hielo rayo (gemas y frascos), 7 estrellas del sombrero, 8 la luz de Chispa, 9 prisma)

Ejes: y arriba, +z adelante; R = +x. Uso: python3 herramientas/cromante.py salida.glb [detalle]
"""
import math, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from prismas import *
from piel_suave import Suave, linea

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); TAU = 2*math.pi; X, Y, Z = V(1, 0, 0), V(0, 1, 0), V(0, 0, 1)

# ------------------------------------------------------------------ colores
C = {k: rgb(v) for k, v in dict(
    P0='#fdfaff', P1='#eee8f8', P2='#d3c8ea', P3='#a99acb', P4='#7a6aa6',                 # perla: lomo, cuerpo, sombra
    V0='#fffaf0', V1='#f3e9ee',                                                        # panza
    A0='#ffb3cf', A1='#ffd9b0', A2='#fff2a8', A3='#bdf2d2', A4='#b6dcff', A5='#d5c2ff',   # un arcoíris muy lavado: la cresta, los lóbulos, las cejas
    O0='#0b0714', O1='#241540', B0='#e8748e', B1='#c04a70', B2='#7d2350', L0='#ff8fa3', L1='#e0567c', L2='#b8305f',
    S0='#251a52', S1='#392a80', S2='#5642ab', S3='#7c66d6',                              # el sombrero
    M0='#ffdc8a', M1='#e0a038', M2='#8f5a18', K0='#93603a', K1='#5e3921', K2='#c08a58',    # oro y cuero
    G0='#ff3d2e', G1='#5fd0ff', G2='#ffd12a', CO='#d2a679',                               # fuego, hielo, rayo; corcho
    T0='#7c2440', T1='#a8375a', PA='#fff1d0',                                           # el libro
    H0='#2c2034', H1='#4a3550', H2='#ff9a3d', LU='#f4ff9c', W0='#d8f4ff').items()}
IRIS = [C[k] for k in ('A0', 'A1', 'A2', 'A3', 'A4', 'A5')]
def arco_iris(u, L=IRIS): u = (u % 1.0)*len(L); i = int(u); return mz(L[i % len(L)], L[(i + 1) % len(L)], u - i)
TINTA = (.56, .56, .56)          # el sol del juego dobla lo que ilumina

# ------------------------------------------------------------------ la cola: una espiral que se cierra alrededor del prisma
LC, NB = 1.80, 12; _K = [(0, 1.6), (.2, .8), (.45, .42), (.9, .26), (1.3, .175), (1.8, .125)]; P0C = V(0, .465, -.40)
CS = np.linspace(0, LC, 721); CR = np.exp(np.interp(CS, [k[0] for k in _K], [math.log(k[1]) for k in _K])); CTH = .15 + np.concatenate([[0], np.cumsum((1/CR[1:] + 1/CR[:-1])/2*np.diff(CS))])
_d = np.stack([np.zeros(721), np.sin(CTH), -np.cos(CTH)], 1); CP = P0C + np.concatenate([[[0, 0, 0]], np.cumsum((_d[1:] + _d[:-1])/2*np.diff(CS)[:, None], 0)])
def pc(s): return np.array([np.interp(s, CS, CP[:, k]) for k in range(3)])
def th(s): return float(np.interp(s, CS, CTH))
PRISMA = CP[-1] + CR[-1]*V(0, math.cos(CTH[-1]), math.sin(CTH[-1])) + V(0, .028, .006)          # el centro de la última vuelta
def rc(s): return curva([(0, .100), (.15, .090), (.35, .077), (.65, .061), (1.0, .047), (1.35, .034), (1.62, .024), (1.76, .017), (1.80, .004)], s)

# ------------------------------------------------------------------ esqueleto
H = {}          # nombre -> (pivote, madre)
H['Raiz'] = ((0, 0, 0), None); H['Cuerpo'] = ((0, .495, -.06), 'Raiz'); H['Cadera'] = ((0, .480, -.24), 'Cuerpo'); H['Pecho'] = ((0, .525, .13), 'Cuerpo'); H['Panza'] = ((0, .410, -.04), 'Cuerpo')
H['Cuello'] = ((0, .575, .29), 'Pecho'); H['Cabeza'] = ((0, .640, .37), 'Cuello'); H['Mandibula'] = ((0, .690, .470), 'Cabeza'); H['Garganta'] = ((0, .525, .52), 'Cabeza')
YL = .630; LEN = [('Lengua', .600), ('Lengua_1', .650), ('Lengua_2', .705), ('Lengua_3', .760), ('Lengua_Punta', .820)]          # adentro va recogida; al lanzarla, cada hueso viaja hacia adelante y el tubo se estira
for n_, z_ in LEN: H[n_] = ((0, YL, z_), 'Cabeza' if n_ == 'Lengua' else 'Lengua')
OJO = np.array((.204, .786, .632)); OJO_N = uni((.70, .10, .71)); R_OJO = .138; AP = .84          # AP: hasta qué ángulo se ve el ojo; el resto lo tapa la torreta
for l, q in (('R', 1), ('L', -1)):
    c_ = tuple(OJO*(q, 1, 1)); H['Torreta_' + l] = (c_, 'Cabeza'); H['Parpado_' + l] = (c_, 'Torreta_' + l); H['ParpadoBajo_' + l] = (c_, 'Torreta_' + l); H['Ceja_' + l] = (c_, 'Cabeza')
    H['Lobulo_' + l] = ((q*.172, .755, .400), 'Cabeza'); H['Lobulo_' + l + '_Punta'] = ((q*.300, .782, .348), 'Lobulo_' + l)
SOM = [V(0, .905, .432), V(0, 1.006, .412), V(0, 1.112, .376), V(.004, 1.205, .320), V(.026, 1.264, .238), V(.060, 1.266, .150), V(.090, 1.216, .082)]; SOM_N = uni((0, math.cos(.20), -math.sin(.20)))
H['Sombrero'] = (tuple(SOM[0]), 'Cabeza'); H['Sombrero_2'] = (tuple(SOM[2]), 'Sombrero'); H['Sombrero_3'] = (tuple(SOM[4]), 'Sombrero_2'); H['Estrella'] = (tuple(SOM[6]), 'Sombrero_3')
for l, q in (('R', 1), ('L', -1)): H['Ala_' + l] = ((q*.150, .900, .432), 'Sombrero')
pa = 'Cadera'
for i in range(NB): H[f'Cola_{i + 1}'] = (tuple(pc(i*LC/NB)), pa); pa = f'Cola_{i + 1}'
H['Prisma'] = (tuple(PRISMA), pa); H['Aro'] = (tuple(PRISMA), 'Prisma')
PATAS = {'Brazo': (V(.135, .385, .155), V(.262, .240, .098), V(.248, .084, .166), uni((.30, 0, 1)), 'Pecho'), 'Muslo': (V(.125, .375, -.245), V(.296, .240, -.180), V(.262, .084, -.290), uni((.46, 0, 1)), 'Cadera')}
HOM = {'Brazo': 'Hombro', 'Muslo': 'Anca'}; TRAMO = {'Brazo': ('Brazo', 'Antebrazo', 'Mano', 'Dedos', 'Pulgar'), 'Muslo': ('Muslo', 'Pierna', 'Pie', 'DedosPie', 'PulgarPie')}
for k, (a, b, c_, e_, t_) in PATAS.items():
    for l, q in (('R', 1), ('L', -1)):
        s_ = np.array((q, 1, 1.0)); n1, n2, n3, n4, n5 = (f'{x}_{l}' for x in TRAMO[k]); H[HOM[k] + '_' + l] = (tuple(a*s_), t_); H[n1] = (tuple(a*s_), HOM[k] + '_' + l); H[n2] = (tuple(b*s_), n1); H[n3] = (tuple(c_*s_), n2); H[n4] = (tuple(c_*s_ + (0, -.020, 0)), n3); H[n5] = (tuple(c_*s_ + (0, -.020, 0)), n3)
for i, z_ in enumerate((.255, .085, -.085, -.255)): H[f'Cresta_{i + 1}'] = ((0, 0, z_), ('Pecho', 'Pecho', 'Cuerpo', 'Cadera')[i])          # la altura se completa abajo
H['Libro'] = ((.236, .505, -.055), 'Cuerpo'); H['Frascos'] = ((-.230, .505, -.055), 'Cuerpo')
# Chispa va un poco más grande que una luciérnaga de verdad, para que se vea
LUCI = V(.350, 1.075, .560); EC = 1.28; H['Chispa'] = (tuple(LUCI), 'Raiz'); H['Chispa_Cabeza'] = (tuple(LUCI + EC*V(0, .004, .034)), 'Chispa'); H['Chispa_Luz'] = (tuple(LUCI + EC*V(0, -.006, -.020)), 'Chispa')
for l, q in (('R', 1), ('L', -1)): H['Chispa_Ala_' + l] = (tuple(LUCI + EC*V(q*.012, .020, .006)), 'Chispa')

# ------------------------------------------------------------------ el tronco y la cola son un solo tubo que cambia de forma
_ZC = [-.40, -.32, -.22, -.10, .02, .14, .24, .34, .42]
_YC = [.465, .463, .475, .492, .503, .520, .545, .580, .612]; _W = [.108, .154, .196, .218, .218, .202, .174, .146, .128]; _T = [.106, .158, .222, .262, .262, .226, .180, .144, .130]; _B = [.104, .168, .236, .272, .272, .250, .212, .170, .130]
def tron(z): return tuple(curva(list(zip(_ZC, q)), z) for q in (_YC, _W, _T, _B))
ESP = [V(0, tron(z)[0], z) for z in np.linspace(.42, -.40, 42)] + [pc(s) for s in CS[8::8]]          # la línea del espinazo, del cuello a la punta de la cola
_l = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(np.array(ESP), axis=0), axis=1))]); LARGO = _l[-1]; L_TR = float(_l[41])
def _u(z): return float(np.interp(-z, -np.linspace(.42, -.40, 42), _l[:42]))/LARGO          # en qué parte del espinazo cae cada altura del tronco
_hue = ['Cuello', 'Pecho', 'Cuerpo', 'Cadera'] + [f'Cola_{i + 1}' for i in range(NB)]; _cen = [_u(.36), _u(.16), _u(-.06), _u(-.27)] + [(L_TR + (i + .5)*LC/NB)/LARGO for i in range(NB)]
PESO = linea(_hue, ESP, _cen)
for i in range(4): p_, pa_ = H[f'Cresta_{i + 1}']; q_ = tron(p_[2]); H[f'Cresta_{i + 1}'] = ((0, q_[0] + q_[2]*.94, p_[2]), pa_)
_peso = PESO
def PESO_T(P):
    P = np.asarray(P, float); h, W = _peso(P); yc = np.interp(P[:, 2], _ZC, _YC); b = np.interp(P[:, 2], _ZC, _B); p = .85*np.clip((yc + .04 - P[:, 1])/b, 0, 1)**.8*np.exp(-((P[:, 2] + .04)/.20)**4); return list(h) + ['Panza'], np.concatenate([W*(1 - p[:, None]), p[:, None]], 1)
def recorrido(P): return .80*(1 - PESO.largo(P))          # 0 en la punta de la cola, .80 en el cuello; la cabeza va de .80 a 1
def dib(P): P = np.asarray(P, float); a = np.abs(P[:, 0]); return P[:, 2] + .52*a, P[:, 1] + .42*a          # dónde cae cada punto en el dibujo de la piel
DU, DV = (lambda P: dib(P)[0]), (lambda P: dib(P)[1])
# El dibujo se envuelve a la forma de cada parte (a lo largo y alrededor), así las llamas, los copos y las rayas no se estiran en el pecho, el hocico ni las patas.
def envuelto(f):          # f(puntos) -> (u, v); devuelve los dos por separado sin hacer la cuenta dos veces
    gu = [None, None]
    def q(P, i):
        if gu[0] is not P: gu[0], gu[1] = P, f(np.asarray(P, float))
        return gu[1][i]
    return dict(largo=lambda P: q(P, 0), canta=lambda P: q(P, 1))
_ESP = np.array(ESP); _arr = np.array([V(0, 1, 0)]*42 + [V(0, math.cos(th(s)), math.sin(th(s))) for s in CS[8::8]]); _rho = np.array([.235 - .10*max(0, (i - 26)/15) for i in range(42)] + [max(.010, rc(s)*1.02) for s in CS[8::8]])
def _tubo(P):
    s = PESO.largo(P)*LARGO; I = lambda A: np.stack([np.interp(s, _l, A[:, k]) for k in range(3)], 1); d = P - I(_ESP); a = np.arctan2(np.abs(P[:, 0]), np.einsum('ij,ij->i', d, I(_arr))); return .42 - s, .60 - a*np.interp(s, _l, _rho)
def _craneo(P):          # del cuello a los ojos es un tubo; de ahí a la nariz se cierra como una pelota
    d = P - V(0, .645, .62); a = np.arctan2(np.abs(P[:, 0]), d[:, 1]); e = np.arctan2(np.hypot(d[:, 0], d[:, 1]*1.15), np.maximum(d[:, 2], 1e-6)); return np.where(d[:, 2] < 0, .62 + d[:, 2], .62 + .30*(math.pi/2 - e)), .92 - a*.215
def _pata(Q, q):          # alrededor de la pata, desde el frente para los dos lados; el camino va bien redondeado para que el codo no estire las escamas
    L0 = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))]); en = lambda x: np.array([np.interp(x, L0, Q[:, k]) for k in range(3)]); Q = np.array([np.mean([en(np.clip(x + h, 0, L0[-1])) for h in np.linspace(-.055, .055, 7)], 0) for x in np.linspace(0, L0[-1], 30)]); f = linea(['a', 'b'], Q, (0, 1))
    L_ = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))]); tt = [uni(Q[min(i + 1, len(Q) - 1)] - Q[max(i - 1, 0)]) for i in range(len(Q))]; fr = np.array([uni(Z - t*np.dot(Z, t)) for t in tt]); la = np.array([np.cross(t, x) for t, x in zip(tt, fr)])
    def g(P):
        s = f.largo(P)*L_[-1]; I = lambda A: np.stack([np.interp(s, L_, A[:, k]) for k in range(3)], 1); d = P - I(Q); a = np.arctan2(np.abs(np.einsum('ij,ij->i', d, I(la))), np.einsum('ij,ij->i', d, I(fr))); return .15 + q*.31 + a*np.interp(s, [0, .20, .40], [.095, .072, .055]), .55 - s*1.05
    return g
def _bola(c, n, R, q):          # la torreta del ojo: anillos
    s_, t_ = marco(n, Y)
    def g(P): d = (P - c)/np.linalg.norm(P - c, axis=1)[:, None]; return q*np.abs(np.arctan2(d @ s_, d @ t_))*R*.86, .95 - np.arccos(np.clip(d @ n, -1, 1))*R
    return g
_mano = lambda P: (P[:, 0]*1.7, P[:, 2]*1.7 + P[:, 1]*1.0)          # en las manos, escamas más chicas
PIEL = dict(suav=.88, grupo='piel', pliegue=64, mezcla=.85, largo=DU, canta=DV)

# ------------------------------------------------------------------ cómo se pinta
def _m(a, b, t): t = np.clip(t, 0, 1)[:, None]; return a*(1 - t) + b*t
def pinta(P, N):
    """Perla: el lomo casi blanco, los costados con sombra lila, la panza crema."""
    P, N = np.asarray(P, float), np.asarray(N, float); ar = np.clip(N[:, 1]*.5 + .5, 0, 1); q = _m(C['P2'], C['P1'], (ar - .20)/.32); q = _m(q, C['P0'], (ar - .55)/.38); q = _m(q, C['V1'], (.34 - ar)/.16); return _m(q, C['V0'], (.16 - ar)/.16)
def acento(f):          # un arcoíris lavado que avanza con f(puntos)
    return lambda P, N: np.array([arco_iris(x) for x in np.atleast_1d(f(np.asarray(P, float)))])*(.90 + .10*np.clip(np.asarray(N)[:, 1:2] + .4, 0, 1))
liso = lambda c: (lambda P, N: np.repeat(np.asarray(c)[None], len(P), 0))
def solo(h): return lambda P: ([h], np.ones((len(P), 1)))
def fijo(f, p0):          # todo el pedazo sigue al punto donde nace
    n, w = f(np.asarray(p0, float)[None]); return lambda P: (n, np.repeat(w, len(P), 0))

# ------------------------------------------------------------------ gestos que se arman con los huesos
def parpados(l, arriba=1.0, abajo=1.0, ladeo=0.0):
    """1 = abierto, 0 = cerrado; más de 1 = bien abierto; abajo menos de 0 = sonríe con los ojos. ladeo > 0: enojo."""
    q = 1 if l == 'R' else -1; n = OJO_N*(q, 1, 1); t = marco(n, (0, 1, 0))[1]; e = np.cross(n, t); la = eje_giro(n, q*ladeo)
    return {f'Parpado_{l}': dict(r=la @ eje_giro(e, 1.16*arriba)), f'ParpadoBajo_{l}': dict(r=eje_giro(e, -1.04*abajo))}
def torreta(l, lado=0.0, sube=0.0):
    """Hacia dónde mira ese ojo, en grados desde su lugar: lado > 0 = hacia adelante, sube > 0 = hacia arriba."""
    q = 1 if l == 'R' else -1; n = OJO_N*(q, 1, 1); s, t = marco(n, (0, 1, 0)); return {f'Torreta_{l}': dict(r=eje_giro(t, -q*math.radians(lado)) @ eje_giro(np.cross(n, t), math.radians(sube)))}


# ------------------------------------------------------------------ el modelo
def construir(d=1.0, hornear=True):
    """d: cuánto detalle (1 = entero; .45 = el liviano para celulares viejos)."""
    m = Suave('Cromante', 23); m.jit, m.jit_p = .010, .010; n_ = lambda k, mi=3: max(mi, int(round(k*d)))
    m.material('Piel', TINTA); m.material('Pelo', TINTA); m.material('Mojado', (.62,)*3, alfa=.9); m.material('Oro', (.62,)*3, met=.4, alfa=.8); m.material('Tela', TINTA, alfa=.7); m.material('Cristal', (.62,)*3, alfa=.6); m.material('Brillo', emis=(1, 1, 1), fuerza=1.15)
    for n, (p, pa) in H.items(): m.pieza(n, p, pa)
    tronco(m, d, n_); cabeza(m, d, n_); boca(m, d, n_); ojos(m, d, n_); lobulos(m, d, n_)
    for k in PATAS:
        for l, q in (('R', 1), ('L', -1)): pata(m, k, l, q, d, n_)
    cresta(m, d, n_); sombrero(m, d, n_); alforja(m, d, n_); prisma(m, d, n_); chispa(m, d, n_)
    if hornear:
        par = [(f, np.array(f[2])) for n in H if n.startswith('Parpado') for f in m.piezas[n]['caras']]; sueltas = [n for n in H if n.startswith('Chispa')]
        m.hornear_luz(sin_piezas=sueltas, sin_mats=('Brillo',), dist=.40, minimo=.50, gama=.9, tinte=(.97, .90, 1.0), suelo=0.0)
        for f, c in par: f[2] = c*.95
    return m


def tronco(m, d, n_):
    """Del cuello a la punta de la cola, con el lomo en quilla."""
    n = 4*n_(8, 4); S = []; m.en('Cuerpo')          # múltiplo de 4: así hay una arista justo en el medio de la panza
    for z in np.linspace(.42, -.40, n_(34, 14)):
        yc, w, t, b = tron(z); g = curva([(-.40, 0), (-.30, .4), (-.10, 1), (.10, 1), (.30, .5), (.42, .2)], z); q = ovalo((0, yc, z), X, Y, w, t, b, n=n, p=2.2); v = np.clip((q[:, 1] - yc)/t, 0, 1); q[:, 0] *= 1 - .34*g*v**2.2; S.append(q)
    for s in np.concatenate([np.linspace(.03, 1.70, n_(74, 26)), np.linspace(1.72, LC, n_(8, 4))]):
        r = rc(s); a = th(s); up = V(0, math.cos(a), math.sin(a)); S.append(ovalo(pc(s), X, up, r*.92, r*1.04, r*1.02, n=n, p=2.15))
    f = lambda c: ESP[int(np.argmin(np.linalg.norm(np.array(ESP) - c, axis=1)))]
    with m.con(**{**PIEL, **envuelto(_tubo)}, col=pinta, peso=PESO_T, vuela=recorrido, par=0): m.manto(S, C['P1'], fuera=f, cerrado=True)


def domo(m, p, n, r, h, tono, d, n_, largo=1.0, dirige=(0, 1, 0), mat='Piel', caras=9, **k):
    """Escama grande: una gota aplastada sobre la piel."""
    s, t = marco(n, dirige); nc = n_(caras, 5)
    with m.con(**{**dict(suav=.95, pliegue=80, grupo=f'domo{len(m.piezas[m.act]["caras"])}', largo=DU, canta=DV), **k}): m.loft([ovalo(p + n*z, s, t, r*f, r*f*largo, n=nc, p=2) for z, f in ((-.25*h, 1.04), (.30*h, .96), (.72*h, .66), (.96*h, .24), (1.0*h, .02))], tono, mat, (False, False), jit=0)


def cresta(m, d, n_):
    """La fila de púas blandas del lomo (se paran con el rayo) y los lunares del costado: lo que más se enciende."""
    k = 0; N = 21
    for i in range(N):
        u = i/(N - 1); z = .305 - .87*u; al = .092*math.sin(math.pi*(.10 + .82*u))**.8 + .010
        if z > -.40: yc, w, t, b = tron(z); c = V(0, yc + t*.975, z); up, atr = Y, V(0, 0, -1); h = f'Cresta_{1 if z > .17 else 2 if z > 0 else 3 if z > -.17 else 4}'; pe = solo(h)
        else: s = -.40 - z; a = th(s); up = V(0, math.cos(a), math.sin(a)); atr = V(0, math.sin(a), -math.cos(a)); c = pc(s) + up*rc(s)*.98; pe = fijo(PESO, pc(s))
        e = uni(up*math.cos(.50) + atr*math.sin(.50)); m.en('Cuerpo'); S = []; b0 = .024 + .16*al; rec = float(recorrido(c[None])[0])
        for q, f in ((-.18, 1.0), (.15, .97), (.45, .74), (.72, .46), (.92, .20), (1.0, .02)): S.append(ovalo(c + e*al*q + atr*al*.35*max(0, q)**2, X, atr, .0135*(.35 + .65*f), b0*f, n=n_(9, 5), p=2))
        with m.con(suav=.9, grupo=f'pua{i}', pliegue=75, largo=DU, canta=DV, vuela=rec, par=1, peso=pe, col=acento(lambda P, u=u, c=c, al=al: u*.95 + .10*np.linalg.norm(P - c, axis=1)/al)): m.loft(S, C['A0'], jit=0)
    # lunares: una hilera de cada lado, de la paleta a la cola, y pecas sueltas alrededor
    az = np.random.RandomState(8); T_ = [(z, .10 + .05*math.sin(9*z), .034 - .020*abs(z + .02)) for z in np.linspace(.20, -.34, 8)] + [(az.uniform(-.30, .20), az.uniform(-.05, .19), az.uniform(.008, .014)) for _ in range(n_(26, 8))]
    for z, h, r in T_:
        yc, w, t, b = tron(z)
        for q in (1, -1):
            a = m.pegar(['Cuerpo'], [(q*.6, yc + h, z)], [(-q, 0, 0)])[0]
            if a is None: continue
            p, n = a; domo(m, p, n, r, r*.30, C['A4'], d, n_, largo=1.25, caras=11 if r > .02 else 6, vuela=float(recorrido(p[None])[0]), par=1, peso=fijo(PESO, p), col=acento(lambda P, z=z: np.full(len(P), .15 - z)))
    for s in np.linspace(.10, 1.15, 9):          # en la cola siguen, cada vez más chicos
        a = th(s); r = rc(s)
        for q in (1, -1): domo(m, pc(s) + X*q*r*.90, X*q, r*.30, r*.10, C['A4'], d, n_, largo=1.2, dirige=(0, math.sin(a), -math.cos(a)), vuela=float(recorrido(pc(s)[None])[0]), par=1, peso=fijo(PESO, pc(s)), col=acento(lambda P, s=s: np.full(len(P), .55 + s*.5)))


# ------------------------------------------------------------------ la cabeza
def _c(z, *k): return curva(sorted(k), z)
ZB, ZN = .500, .962          # la comisura de la boca y la punta de la nariz
def cab(z):
    """En z: medio ancho, y de arriba (el casco queda bajo el sombrero), y de la boca, y de abajo."""
    f = max(0.0, min(1.0, (z - .70)/(ZN - .70))); w = _c(min(z, .70), (.29, .108), (.35, .166), (.42, .214), (.50, .243), (.57, .250), (.64, .238), (.70, .214))*max(0, 1 - f**2.05)**(1/1.75)
    yb = _c(z, (.29, .700), (.44, .716), (ZB, .712), (.56, .678), (.64, .650), (.74, .637), (.84, .636), (ZN, .643))
    ys = _c(min(z, .76), (.29, .690), (.35, .836), (.41, .920), (.47, .932), (.54, .914), (.62, .880), (.70, .842), (.76, .818)); ys = yb + (ys - yb)*max(0, 1 - max(0, (z - .76)/(ZN - .76))**2.2)**(1/1.8)
    yi = _c(min(z, .74), (.29, .470), (.35, .424), (.42, .432), (.50, .450), (.58, .470), (.66, .491), (.74, .514)); return w, ys, yb, yb - (yb - yi)*max(0, 1 - max(0, (z - .74)/(ZN - .014 - .74))**2.1)**(1/1.8)
def _arcos(z, ns, ni):
    w, ys, yb, yi = cab(z); A, B = [], []
    for k in range(ns + 1): a = math.pi*k/ns; c, s = math.cos(a), math.sin(a); A.append((w*math.copysign(abs(c)**(2/2.35), c)*(1 + .03*math.sin(min(math.pi, 2*min(a, math.pi - a)))), yb + (ys - yb)*abs(s)**(2/2.05), z))
    for k in range(ni + 1): a = math.pi + math.pi*k/ni; c, s = math.cos(a), math.sin(a); B.append((w*math.copysign(abs(c)**(2/2.5), c), yb - (yb - yi)*abs(s)**(2/2.0), z))
    return np.array(A), np.array(B)
rec_cab = lambda P: np.clip(.80 + .20*(np.asarray(P)[:, 2] - .36)/.60, .78, 1.0)
def cabeza(m, d, n_):
    ns, ni = 2*n_(15, 6), 2*n_(9, 4); u = np.linspace(0, 1, n_(15, 7) + 1)[1:]; Zs = list(np.linspace(.29, ZB, n_(9, 4) + 1)) + list(ZB + (ZN - ZB)*np.sin(u*math.pi/2)**.90); S = [_arcos(z, ns, ni) for z in Zs]; cen = lambda c: (0, .68, min(c[2], .72)); m.en('Cabeza')
    rub = lambda P, N: _m(pinta(P, N), C['A0'], .85*np.exp(-(((np.abs(np.asarray(P)[:, 0]) - .230)/.075)**2 + ((np.asarray(P)[:, 1] - .672)/.034)**2 + ((np.asarray(P)[:, 2] - .652)/.060)**2)))          # el rubor, bajo el ojo
    ca = dict(PIEL, **{**envuelto(_craneo), 'grupo': 'cab', 'col': rub, 'vuela': rec_cab, 'par': 0})
    with m.con(**ca): m.manto([s[0] for s in S], C['P1'], fuera=cen)
    def pq(P):          # la quijada: el cuero se estira entre la cabeza, la mandíbula y la bolsa de la garganta
        P = np.asarray(P, float); z = P[:, 2]; yb = np.array([cab(q)[2] for q in z]); ma = np.clip((z - (ZB - .10))/.15, 0, 1); ma = ma*ma*(3 - 2*ma); ba = np.clip((yb - P[:, 1])/.10, 0, 1); ga = np.exp(-(((z - .53)/.15)**2))*ba*.9; return ['Cabeza', 'Mandibula', 'Garganta'], np.stack([(1 - ma)*(1 - ga), ma*(1 - ga), ga], 1)
    with m.con(**{**ca, 'peso': pq}): m.manto([s[1] for s in S], C['V0'], fuera=cen)
    F = [s for z, s in zip(Zs, S) if z >= ZB - 1e-6]
    for lado in (0, 1):          # los labios, hacia adentro
        ex = lambda s, k: s[0][0 if k == 0 else -1]; bo = np.array([ex(s, 0) for s in F] + [ex(s, 1) for s in F[::-1][1:]]); den = bo*(.955, 1, 1) + (0, .016 if lado == 0 else -.014, -.014); den[:, 2] = np.maximum(den[:, 2], ZB - .02)
        with m.con(suav=.6, grupo=f'labio{lado}', peso=pq if lado else None, vuela=.9, largo=0, canta=0, par=2): m.manto([bo, den], C['B0'], mat='Mojado', fuera=lambda c, q=lado: (0, c[1] + (.3 if q == 0 else -.3), .7), jit=0)
    # la sonrisa: una línea fina que termina en un hoyuelo
    up = np.array([s[0][0] for s in F]); Q = [p*(-1, 1, 1) for p in up] + [p for p in up[::-1][1:]]; L = []
    for k, p in enumerate(Q): t = uni(Q[min(k + 1, len(Q) - 1)] - Q[max(k - 1, 0)]); nn = uni(np.cross(t, Y)); nn = nn if np.dot(nn, p - V(0, p[1], .60)) > 0 else -nn; L.append((p + nn*.0015 + V(0, .001, 0), nn))
    with m.con(suav=0, vuela=.9, par=2): m.trazo(L, .0070, .0040, C['B1'], 'Mojado', perfil=lambda u: .35 + .65*min(1, 5.5*min(u, 1 - u))**.7)
    for q in (1, -1):
        e = L[-1] if q > 0 else L[0]; r = [x for x in m.pegar(['Cabeza'], [e[0] + V(q*.3, .030*t - .012*t*t, -.004 - .034*t) for t in (0, .35, .7, 1)], [(-q, 0, 0)]*4) if x]
        with m.con(suav=0, vuela=.9, par=2): m.trazo([(p + n*.001, n) for p, n in r], .0075, .0036, mz(C['B1'], C['P3'], .30), 'Mojado', perfil=lambda u: 1.0 - .75*u)
    # la nariz: dos ollares y tres escamas redondas, y la cresta que va del hocico al casco por encima de cada ojo
    for q in (1, -1):
        r = m.pegar(['Cabeza'], [(q*.050, .735, 1.5)], [(0, 0, -1)])[0]
        if r:
            p, n = r
            with m.con(vuela=.99, par=2, suav=.5, grupo=f'oll{q}'): m.gema(p - n*.003, n, .0125, .006, C['P4']*.60, 'Tela', n=n_(8, 5), h2=.004, aplana=.72)
        ca_ = [V(q*.040, 1.4, .925), V(q*.076, 1.4, .888), V(q*.104, 1.4, .848), V(q*.122, 1.4, .806), V(q*.130, 1.4, .764), V(q*.128, 1.4, .722)]; R_ = m.pegar(['Cabeza'], ca_, [(0, -1, 0)]*6)          # el canto del hocico: seis escamas que se pisan, de la nariz a la ceja
        for k, r in enumerate(R_):
            if r: di = ca_[min(k + 1, 5)] - ca_[max(k - 1, 0)]; domo(m, r[0], uni(r[1] + V(q*.35, .25, 0)), .0150 + .0016*k, .012, C['A2'], d, n_, largo=1.75, dirige=di, vuela=.97 - .008*k, par=1, col=acento(lambda P, k=k: np.full(len(P), .12 + .075*k)))
    for k, (z, r_) in enumerate(((.928, .015), (.890, .020), (.846, .016), (.806, .012))):
        r = m.pegar(['Cabeza'], [(0, 1.4, z)], [(0, -1, 0)])[0]
        if r: domo(m, r[0], r[1], r_, .013, C['A2'], d, n_, vuela=.98, par=1, col=acento(lambda P, k=k: np.full(len(P), .30 + .10*k)))
    for k in range(11):          # las púas de la garganta, de la pera al pecho
        u = k/10; z = .800 - .43*u; yi = cab(z)[3]; al = .012 + .030*math.sin(math.pi*(.18 + .72*u)); S_ = [ovalo((0, yi + .006 - al*t, z - al*.45*t*t), X, Z, .0085*(.4 + .6*f), .0150*f, n=n_(8, 5), p=2) for t, f in ((-.2, 1.0), (.25, .90), (.60, .56), (.88, .22), (1.0, .02))]
        with m.con(suav=.9, grupo=f'gul{k}', pliegue=75, largo=DU, canta=DV, vuela=.90, par=1, peso=fijo(pq, (0, yi, z)), col=acento(lambda P, u=u: np.full(len(P), .1 + .8*u))): m.loft(S_, C['A0'], 'Piel', jit=0)
    az = np.random.RandomState(3)          # pecas de escama en las mejillas
    for i in range(n_(12, 5)):
        z, y = az.uniform(.44, .60), az.uniform(.56, .74); r_ = az.uniform(.006, .011)
        for q in (1, -1):
            r = m.pegar(['Cabeza'], [(q*.6, y, z)], [(-q, 0, 0)])[0]
            if r: domo(m, r[0], r[1], r_, r_*.35, C['A4'], d, n_, caras=6, vuela=.86, par=1, peso=fijo(pq, r[0]) if y < .68 else None, col=acento(lambda P, z=z: np.full(len(P), z*2)))


def boca(m, d, n_):
    Zs = np.linspace(ZB - .06, .930, n_(9, 4)); na = 2*n_(8, 4); A, B = [], []
    for z in Zs:
        w, ys, yb, yi = cab(z); w *= .955; a_, b_ = [], []
        for k in range(na + 1): a = math.pi*k/na; q_ = min(1, max(0, (abs(math.cos(a)) - .30)/.30)); a_.append((w*math.cos(a), yb + .005 + min(.034, (ys - yb)*.30)*math.sin(a)*(1 - q_*q_*(3 - 2*q_)), z)); b_.append((w*math.cos(a), yb - .007 - min(.080, (yb - yi)*.62)*math.sin(a), z))
        A.append(a_); B.append(b_)
    osc = lambda P, N: _m(C['B2'], C['B0'], (np.asarray(P)[:, 2] - .50)/.40); bo = dict(suav=.8, col=osc, mezcla=.5, vuela=.9, par=2)
    m.en('Cabeza')
    with m.con(**bo, grupo='paladar'): m.manto(A, C['B1'], mat='Mojado', fuera=lambda c: (c[0]*2.2, c[1] + .5, c[2]), jit=0)
    z0 = Zs[0]; w, ys, yb, yi = cab(z0); G = [[(w*.985*f*math.cos(a), yb - .035 + .122*f*math.sin(a), z0 + .012 - .03*(1 - f)) for a in np.linspace(0, TAU, 2*n_(8, 5) + 1)] for f in (1.0, .6, .02)]
    with m.con(**{**bo, 'col': liso(C['B2'])}, grupo='fondo'): m.manto(G, C['B2'], mat='Mojado', fuera=lambda c: (c[0], c[1], c[2] - 1), jit=0)
    m.en('Mandibula')
    with m.con(**bo, grupo='piso'): m.manto(B, C['B1'], mat='Mojado', fuera=lambda c: (c[0]*2.2, c[1] - .5, c[2]), jit=0)
    # la lengua: un tubo que se estira entre cinco huesos y termina en una ventosa
    m.en('Lengua'); zz = [z for _, z in LEN]; hs = [n for n, _ in LEN]; pl = linea(hs, [V(0, .700, z) for z in zz], [(min(z, .784) - zz[0])/(zz[-1] - zz[0]) for z in zz]); y0 = YL
    S = [ovalo((0, y0, z), X, Y, r*1.15, r*.95, n=n_(10, 6), p=2.1) for z, r in [(.575, .020)] + [(z, .027 - .006*(z - .60)/.20) for z in np.linspace(.60, .795, n_(24, 9))]]
    with m.con(suav=.9, grupo='lengua', peso=pl, col=lambda P, N: _m(C['L1'], C['L0'], np.asarray(N)[:, 1]*.6 + .4), vuela=.9, par=2): m.loft(S, C['L0'], 'Mojado', (True, False), jit=0)
    P_ = [(.790, .021), (.803, .030), (.822, .040), (.845, .044), (.866, .040), (.882, .029), (.880, .014), (.872, .002)]
    with m.con(suav=.95, grupo='ventosa', peso=solo('Lengua_Punta'), pliegue=80, col=lambda P, N: _m(C['L1'], C['L2'], (np.asarray(P)[:, 2] - .80)/.08), vuela=.9, par=2): m.loft([ovalo((0, y0, z), X, Y, r*1.12, r, n=n_(12, 7), p=2.1) for z, r in P_], C['L1'], 'Mojado', (False, False), jit=0)


def _casco(c, n, r, a0, a1, b0, b1, na, nb):
    s, t = marco(n, Y); return np.array([[c + r*(n*math.cos(al)*math.cos(be) + s*math.sin(al)*math.cos(be) + t*math.sin(be)) for al in np.linspace(a0, a1, nb + 1)] for be in np.linspace(b0, b1, na + 1)])
def ojos(m, d, n_):
    """El globo, la torreta de escamas que lo envuelve (gira entera, cada una por su lado) y los párpados, que van guardados adentro."""
    for l, q in (('R', 1), ('L', -1)):
        c, n = OJO*(q, 1, 1), OJO_N*(q, 1, 1); s, t = marco(n, Y); R = R_OJO; na = 2*n_(17, 8); m.en('Torreta_' + l); cor = lambda be, r: np.array([c + r*(n*math.cos(be) + (s*math.cos(a) + t*math.sin(a))*math.sin(be)) for a in np.arange(na)*TAU/na])
        def co(P, N, c=c, n=n, t=t, s=s):          # negro violeta, con un anillo que tiene todos los colores
            v = (np.asarray(P, float) - c)/R; e = np.sqrt(np.maximum(0, 1 - (v @ n)**2)); h = v @ t; k = np.clip((e - .425)/.050, 0, 1)*np.clip((.700 - e)/.060, 0, 1); an = np.arctan2(v @ t, v @ s)/TAU; col = np.array([mz(arco_iris(x), rgb('#ffffff'), 0) for x in an]); col = col*col*.95; q_ = _m(C['O0'], C['O1'], np.clip(-h*1.4 + .1, 0, 1)); return _m(q_, col, k*np.clip(.95 - .55*h, .35, 1))
        with m.con(suav=1.0, grupo='ojo' + l, col=co, vuela=.92, par=3): m.loft([cor(be, R) for be in np.linspace(.0, 1.25, n_(20, 8))], C['O0'], 'Mojado', (False, False), jit=0, jit_p=0)
        for x, y, rx_, ry_ in ((.27*-q, .33, .245, .225), (-.31*-q, -.26, .100, .090), (.05*-q, .02, .040, .040)):          # brillos
            ce = uni(n + s*x + t*y); s2, t2 = marco(ce, Y); k_ = n_(12, 8)
            with m.con(suav=0, vuela=.92, par=2): m.loft([np.array([c + (R*1.004 + .0010*(1 - f))*uni(ce + (s2*math.cos(a)*rx_ + t2*math.sin(a)*ry_)*f) for a in np.arange(k_)*TAU/k_]) for f in (1.0, .55, .02)], (1, 1, 1), 'Brillo', (False, False), jit=0, jit_p=0)
        # la torreta: anillos de escamas, cada uno un escalón más atrás
        pr = [(AP - .015, 1.010), (AP - .030, 1.052), (AP + .010, 1.092), (AP + .075, 1.104), (AP + .140, 1.082), (AP + .165, 1.060)]
        for i in range(4): b0 = AP + .165 + i*.215; pr += [(b0 + .030, 1.078 + .006*i), (b0 + .100, 1.100 + .004*i), (b0 + .170, 1.080 + .004*i), (b0 + .200, 1.058)]
        an = lambda P, N, c=c, n=n: _m(_m(pinta(P, N), C['P3'], np.clip((1.072 - np.linalg.norm(np.asarray(P, float) - c, axis=1)/R)/.03, 0, 1)*.8), C['A4'], np.clip((AP + .13 - np.arccos(np.clip(((np.asarray(P, float) - c) @ n)/np.linalg.norm(np.asarray(P, float) - c, axis=1), -1, 1)))/.05, 0, 1)*.40)
        borde = lambda P, c=c, n=n: np.clip((AP + .14 - np.arccos(np.clip(((np.asarray(P, float) - c) @ n)/np.linalg.norm(np.asarray(P, float) - c, axis=1), -1, 1)))/.04, 0, 1)
        G = [cor(be, R*r) for be, r in pr]
        with m.con(**{**PIEL, **envuelto(_bola(c, n, R, q)), 'grupo': 'tor' + l, 'suav': .9, 'pliegue': 70, 'col': an, 'vuela': .92, 'par': borde}): m.manto(G, C['P1'], fuera=lambda p, c=c: c, cerrado=True, jit=0)
        with m.con(suav=.8, grupo='torb' + l, vuela=.92, par=2): m.manto([cor(AP - .02, R*1.004), G[1]], C['O1'], mat='Mojado', fuera=lambda p, c=c, n=n: p + (p - c - n*np.dot(p - c, n)), cerrado=True, jit=0)          # el canto de adentro, oscuro como una pestaña
        pin = lambda P, N: _m(pinta(P, N), C['P2'], np.full(len(P), .65))
        for nom, b0, b1, r_ in (('Parpado_' + l, .0, 1.62, 1.034), ('ParpadoBajo_' + l, -1.90, .0, 1.022)):
            m.en(nom); G = _casco(c, n, R*r_, -1.42, 1.42, b0, b1, n_(12, 5), 2*n_(12, 5)); ar = nom.startswith('Parpado_')
            with m.con(**{**PIEL, **envuelto(_bola(c, n, R, q)), 'suav': 1.0, 'grupo': nom, 'col': pin, 'vuela': .92, 'par': 0}): m.manto(G, C['P1'], fuera=lambda p, c=c: c, jit=0)
            bo = G[0] if ar else G[-1]; de = c + (bo - c)*.965
            with m.con(suav=.5, grupo=nom + 'b', vuela=.92, par=2): m.manto([bo, de], C['O1'], mat='Mojado', fuera=lambda p, ar=ar, t=t: p + t*(1 if ar else -1), jit=0)
            nb = 2*n_(9, 5); an_ = np.linspace(-1.30, 1.30, nb + 1); sg = 1 if ar else -1; an2 = lambda al: .012 + (.085 if ar else .060)*max(0, math.cos(al*1.15))**.55
            fila = lambda f: [c + R*(r_ + .008)*(n*math.cos(al)*math.cos(f*an2(al)*sg) + s*math.sin(al)*math.cos(f*an2(al)*sg) + t*math.sin(f*an2(al)*sg)) for al in an_]
            with m.con(suav=.8, grupo=nom + 'p', vuela=.92, par=2): m.manto([fila(0), fila(.5), fila(1)], C['O1'], mat='Mojado', fuera=lambda p, c=c: c, jit=0)          # la pestaña
        m.en('Ceja_' + l)          # la ceja: cinco escamas gordas
        for k in range(-2, 3):
            fi = k*.31; b = 1.13 - .035*k*k; dr = uni(n*math.cos(b)*math.cos(fi) + s*q*math.sin(fi)*math.cos(b)*1.35 + t*math.sin(b)); r_ = .0330 - .0042*abs(k); ta = uni(np.cross(dr, t)); domo(m, c + dr*R*1.150, dr, r_*.80, .021, C['A5'], d, n_, largo=1.22, dirige=ta, caras=10, vuela=.93, par=1, col=acento(lambda P, k=k: np.full(len(P), .62 + .06*k)))


def lobulos(m, d, n_):
    """Las dos orejitas de piel de atrás de la cabeza: se abren como abanicos cuando algo le llama la atención."""
    for l, q in (('R', 1), ('L', -1)):
        b0 = np.array(H['Lobulo_' + l][0]); e = uni((q*.90, .20, -.36)); up = uni(V(q*-.10, 1, .10) - e*np.dot(V(q*-.10, 1, .10), e)); nn = np.cross(e, up)*q; nn = nn if nn[2] > 0 else -nn; Lg = .300; f = linea(['Cabeza', 'Lobulo_' + l, 'Lobulo_' + l + '_Punta'], [b0 - e*.05, b0 + e*Lg], (.12, .38, .80)); us, vs = np.linspace(0, 1, n_(12, 6)), np.linspace(-1, 1, 2*n_(10, 5) + 1)
        def pto(u, v, cara):
            an = (.050 + .092*math.sin(math.pi*min(1, u*.78 + .08)))*(1 - .08*u); on = 1 + .055*math.cos(v*math.pi*2.5)*u; r = u*Lg*on*(1 - .26*v*v*u); return b0 - e*.03 + e*r + up*an*v*(.55 + .45*u + .25*u*u) + nn*(.050*v*v*u - .030*u*u + cara*.0070*(1 - .55*u))
        bo = lambda P, b0=b0, e=e: np.clip((np.linalg.norm(np.asarray(P, float) - b0, axis=1)/Lg - .30)/.45, 0, 1); co = lambda P, N, bo=bo, up=up, b0=b0: _m(pinta(P, N), acento(lambda Q: .05 + .5*((Q - b0) @ up + .08)/.16)(P, N), bo(P)*1.0); m.en('Lobulo_' + l)
        with m.con(suav=.85, grupo='lob' + l, pliegue=80, col=co, mezcla=.5, peso=f, **envuelto(lambda P, b0=b0, e=e, up=up: (.30 + (P - b0) @ e, .45 + (P - b0) @ up)), vuela=.80, par=bo):
            A, B = ([[pto(u, v, s_) for v in vs] for u in us] for s_ in (1, -1)); m.manto(A, C['A0'], fuera=lambda c: c - nn, jit=0); m.manto(B, C['A0'], fuera=lambda c: c + nn, jit=0); m.manto([[A[i][-1] for i in range(len(us))], [B[i][-1] for i in range(len(us))]], C['A0'], fuera=lambda c: c - up, jit=0); m.manto([[A[i][0] for i in range(len(us))], [B[i][0] for i in range(len(us))]], C['A0'], fuera=lambda c: c + up, jit=0); m.manto([A[-1], B[-1]], C['A0'], fuera=lambda c: c - e, jit=0)


# ------------------------------------------------------------------ patas y manos de pinza
def pata(m, k, l, q, d, n_):
    a, b, c, e, tr = PATAS[k]; s = np.array((q, 1, 1.0)); a, b, c, e = a*s, b*s, c*s, uni(e*s); del_ = k == 'Brazo'; n1, n2, n3, n4, n5 = (f'{x}_{l}' for x in TRAMO[k]); ini = a + (a - b)*.40 + V(-q*.02, .02, 0); fin = c + V(0, -.030, 0); Q = np.array([ini, a, a*.55 + b*.45, b, b*.45 + c*.55, c, fin]); la = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))]); la /= la[-1]
    f = linea([tr, HOM[k] + '_' + l, n1, n2, n3], Q, (la[1]*.38, la[1]*1.12, la[1]*.55 + la[3]*.45, (la[3] + la[5])/2, la[5] + .03)); P_ = lambda u: np.array([np.interp(u, la, Q[:, j]) for j in range(3)])
    # el codo se redondea: puntos suavizados a lo largo
    us = np.linspace(0, 1, n_(24, 10)); PT = np.array([np.mean([P_(min(1, max(0, u + h))) for h in (-.045, -.02, 0, .02, .045)], 0) for u in us]); k0 = 1.0 if del_ else 1.10; ra = lambda u: k0*np.interp(u, [0, la[1], la[2], la[3], la[4], la[5], 1], [.104, .098, .078, .068, .057, .054, .050]); S = []
    for i, u in enumerate(us): T = uni(PT[min(i + 1, len(us) - 1)] - PT[max(i - 1, 0)]); la_, ar = marco(T, (0, 0, 1)); S.append(ovalo(PT[i], la_, ar, ra(u)*.94, ra(u)*1.06, n=2*n_(8, 4), p=2.15))
    rb = .50 if del_ else .60; m.en(n1); re = lambda P: rb + .10*f.largo(P)
    with m.con(**{**PIEL, **envuelto(_pata(Q, q)), 'grupo': 'pata' + k + l, 'col': pinta, 'peso': f, 'vuela': re, 'par': 0}): m.loft(S, C['P1'], jit=0)
    # la bola del hombro (o del anca): escondida en reposo, rellena el hueco cuando la pata se alza
    rh = .0915 if del_ else .098; ej = marco(uni(b - a), Y); ho = HOM[k] + '_' + l
    with m.con(**{**PIEL, **envuelto(_bola(a, uni(b - a), rh, q)), 'grupo': 'hom' + k + l, 'col': pinta, 'peso': solo(ho), 'vuela': rb + .02, 'par': 0}): m.loft([np.array([a + rh*(uni(b - a)*-math.cos(be) + (ej[0]*math.cos(x) + ej[1]*math.sin(x))*math.sin(be)) for x in np.arange(2*n_(8, 4))*TAU/(2*n_(8, 4))]) for be in np.linspace(.03, math.pi - .03, n_(9, 5))], C['P1'], jit=0)
    for t_, r_ in ((.36, .019), (.50, .015), (.66, .012)):          # tres escamas en el canto de afuera
        i = int(t_*(len(us) - 1)); o = uni(V(q, .15, .25)); domo(m, PT[i] + o*ra(us[i])*.96, o, r_, r_*.40, C['A4'], d, n_, largo=1.2, vuela=rb + .05, par=1, peso=fijo(f, PT[i]), col=acento(lambda P, t_=t_: np.full(len(P), .4 + t_)))
    # la pinza: tres dedos juntos adelante y dos atrás, como guantes
    lad = uni(np.cross(Y, e)); yem = lambda P, N: _m(C['P2'], C['A5'], np.clip((.040 - np.asarray(P)[:, 1])/.030, 0, 1)*.8)
    for nom, dr, nd, L_, an in ((n4, e, 3, .118 if del_ else .124, .074), (n5, uni(-e*.80 - lad*q*.45), 2, .086, .055)):
        lt = uni(np.cross(Y, dr)); m.en(nom); W0 = c + V(0, -.006, 0); pf = lambda t: W0 + dr*L_*t + V(0, -.046*math.sin(min(1, t*1.25)*math.pi/2) - .002, 0)
        with m.con(**{**PIEL, **envuelto(_mano), 'grupo': 'pin' + nom, 'col': pinta, 'vuela': rb + .11, 'par': 0}): m.loft([ovalo(pf(t), lt, Y, an*w, .037*h, .031*h, n=2*n_(8, 4), p=2.3) for t, w, h in ((-.12, .62, 1.25), (.10, .78, 1.22), (.35, .92, 1.08), (.60, 1.0, .98), (.80, .96, .88), (.92, .70, .62))], C['P1'], jit=0)
        for j in range(nd):
            x = (j - (nd - 1)/2)*an*.66; o = pf(.66) + lt*x; r_ = .0310 if nd == 3 else .0285; dd = uni(dr + lt*x*3.2)
            with m.con(**{**PIEL, **envuelto(_mano), 'grupo': f'ded{nom}{j}', 'col': yem, 'vuela': rb + .13, 'par': lambda P: np.clip((.034 - np.asarray(P)[:, 1])/.02, 0, 1)}): m.loft([ovalo(o + dd*z_*L_, uni(np.cross(Y, dd)), Y, r_*w, r_*w*1.02, n=n_(11, 6), p=2.1) for z_, w in ((-.10, .75), (.08, .97), (.22, 1.0), (.33, .82), (.40, .48), (.425, .05))], C['P2'], jit=0)
            u0 = o + dd*L_*.385 + V(0, .002, 0)
            with m.con(suav=.6, grupo=f'una{nom}{j}', vuela=rb + .14, par=2, col=lambda P, N: _m(C['P3'], C['P4'], np.asarray(N)[:, 1]*-.5 + .3)): m.tubo([u0, u0 + dd*.013 + V(0, -.002, 0), u0 + dd*.023 + V(0, -.009, 0)], [.0095, .0068, .0008], C['P3'], 'Tela', n=n_(6, 4), jit=0)


# ------------------------------------------------------------------ el sombrero
def estrella(m, p, n, r, d, giro_=0.0, gr=.007, puntas=5, col='M0', par=7, arriba=(0, 1, 0)):
    s, t = marco(n, arriba); P = [p + (s*math.sin(a) + t*math.cos(a))*(r if i % 2 == 0 else r*.45) for i, a in enumerate(giro_ + np.arange(2*puntas)*math.pi/puntas)]
    with m.con(suav=0, vuela=.95, par=par): m.loft([np.array(P) - n*gr*.6, np.array(P) + n*gr*.35, np.array([p + (x - p)*.30 + n*gr for x in P])], C[col], 'Oro', (False, True), jit=0, jit_p=0)
def sombrero(m, d, n_):
    n = 2*n_(17, 8); L = [0]; [L.append(L[-1] + np.linalg.norm(SOM[i + 1] - SOM[i])) for i in range(6)]; L = np.array(L)/L[-1]; P = lambda u: np.array([curva([(L[i], SOM[i][k]) for i in range(7)], u) for k in range(3)])
    fw = linea(['Sombrero', 'Sombrero_2', 'Sombrero_3'], [P(u) for u in np.linspace(0, 1, 30)], (.18, .52, .84)); rad = lambda u: np.interp(u, L, [.166, .140, .110, .082, .056, .034, .010]); az = np.random.RandomState(4); us = np.linspace(0, 1, n_(27, 11)); S = []; N_ = SOM_N; s0, t0 = marco(N_, (0, 0, 1))
    tela = lambda P_, N: _m(_m(C['S1'], C['S0'], .55 - .75*np.asarray(N)[:, 1]), C['S2'], np.clip(np.asarray(N)[:, 1]*1.1 - .15, 0, 1))
    for i, u in enumerate(us):          # arrugas: el sombrero ya tiene sus años
        T = uni(P(min(1, u + .03)) - P(max(0, u - .03))) if u > .06 else N_; a, b = marco(T, (0, 0, 1)); ar = 1 + (.040*math.sin(u*41) + .022*math.sin(u*67 + 1))*min(1, u*6)*(1 - u*.4); sec = [];
        for k in range(n): al = TAU*k/n; r = rad(u)*ar*(1 + .018*math.sin(3*al + u*9)*min(1, u*4)); sec.append(P(u) + (a*math.cos(al) + b*math.sin(al))*r)
        S.append(sec)
    m.en('Sombrero')
    with m.con(suav=.92, grupo='copa', pliegue=80, col=tela, mezcla=.6, peso=fw, vuela=.95, par=2): m.loft(S, C['S1'], 'Tela', (False, True), jit=0)
    # el ala: ancha, blanda, caída a los lados y con el borde dorado
    def alzo(al, f): c, s = math.cos(al), math.sin(al); return f*f*(-.060*c*c*(1 - .75*max(0, s)) - .004*max(0, s)**2 + .012*max(0, -s) + .010*math.sin(3*al + .7) + .006*math.sin(5*al + 2))
    def ala_(al, f, cara): r = .150 + (.308 + .016*math.sin(2*al + 1) + .010*math.sin(5*al) - .150)*f; return SOM[0] + (s0*math.cos(al) + t0*math.sin(al))*r + N_*(alzo(al, f) + cara*.0055*(1 - .2*f) + .004)
    pa_ = lambda P_: (['Sombrero', 'Ala_R', 'Ala_L'], np.stack([1 - np.clip((np.abs(np.asarray(P_)[:, 0]) - .13)/.17, 0, 1), np.clip((np.asarray(P_)[:, 0] - .13)/.17, 0, 1), np.clip((-np.asarray(P_)[:, 0] - .13)/.17, 0, 1)], 1)); fs = np.linspace(0, 1, n_(8, 4)); na = 2*n_(26, 11); G = {c: [[ala_(TAU*k/na, f, c) for k in range(na)] for f in fs] for c in (1, -1)}
    with m.con(suav=.92, grupo='ala', pliegue=80, col=tela, mezcla=.5, peso=pa_, vuela=.95, par=2): m.manto(G[1], C['S1'], mat='Tela', fuera=lambda c: c - N_, cerrado=True, jit=0); m.manto(G[-1], C['S0'], mat='Tela', fuera=lambda c: c + N_, cerrado=True, jit=0)
    with m.con(suav=.5, grupo='forro', vuela=.95, par=2): m.manto([[SOM[0] + (s0*math.cos(TAU*k/n) + t0*math.sin(TAU*k/n))*.156*f + N_*(.004 + .05*(1 - f)) for k in range(n)] for f in (1.0, .5, .01)], C['S0']*.6, mat='Tela', fuera=lambda c: c + N_, cerrado=True, jit=0)          # el forro
    bo = []
    for k in range(na):
        p = (np.array(G[1][-1][k]) + np.array(G[-1][-1][k]))/2; o = uni(p - SOM[0] - N_*np.dot(p - SOM[0], N_)); bo.append([p + (o*math.cos(b) + N_*math.sin(b))*.0092 for b in np.arange(n_(6, 4))*TAU/n_(6, 4)])
    with m.con(suav=.8, grupo='ribete', peso=pa_, vuela=.95, par=2, col=lambda P_, N: _m(C['M1'], C['M0'], np.asarray(N)[:, 1])): m.manto(np.array(bo + [bo[0]]), C['M1'], mat='Oro', fuera=lambda p, B=np.array(bo).mean(1): B[np.argmin(np.linalg.norm(B - p, axis=1))], cerrado=True, jit=0)
    # la cinta y sus tres gemas: fuego, hielo y rayo
    ci = []
    for u in (.045, .050, .150, .155): p = P(u); T = uni(P(u + .03) - P(max(0, u - .03))) if u > .06 else N_; a, b = marco(T, (0, 0, 1)); r = rad(u)*(1.045 if u in (.050, .150) else 1.0) + (.006 if u in (.050, .150) else -.004); ci.append([p + (a*math.cos(TAU*k/n) + b*math.sin(TAU*k/n))*r for k in range(n)])
    with m.con(suav=.6, grupo='cinta', pliegue=50, vuela=.95, par=2, col=lambda P_, N: _m(C['K1'], C['K0'], np.asarray(N)[:, 1]*.6 + .6)): m.manto(ci, C['K0'], mat='Tela', fuera=lambda c: P(.10), cerrado=True, jit=0)
    for k, (g, cg) in enumerate((('G0', 4), ('G1', 5), ('G2', 6))):
        al = math.pi/2 + (1 - k)*.50; p0 = P(.10); a, b = marco(uni(P(.13) - P(.07)), (0, 0, 1)); o = a*math.cos(al) + b*math.sin(al); r = m.pegar(['Sombrero'], [p0 + o*.5], [-o])[0]
        if r is None: continue
        p, nn = r; nn = uni(nn + o); s, t = marco(nn, Y); k_ = n_(14, 8)
        with m.con(suav=.8, grupo=f'eng{k}', vuela=.95, par=2): m.loft([ovalo(p + nn*z, s, t, r_, r_*1.18, n=k_, p=2) for z, r_ in ((-.006, .031), (.004, .032), (.010, .029), (.008, .024))], C['M1'], 'Oro', (False, False), jit=0)
        with m.con(suav=.25, grupo=f'gem{k}', vuela=.95, par=cg, col=lambda P_, N, g=g: _m(C[g]*.80, mz(C[g], rgb('#ffffff'), .16), np.asarray(N)[:, 1]*.8 + .2)): m.loft([ovalo(p + nn*z, s, t, r_, r_*1.18, n=8, p=2, fase=.5) for z, r_ in ((.000, .0245), (.009, .0245), (.0185, .0155), (.0200, .001))], C[g], 'Cristal', (False, False), jit=0)
    # estrellas bordadas: siete grandes y un polvo de chicas; juntas hacen la espiral de su cola
    for u, al, r in ((.27, 1.35, .024), (.36, 2.35, .018), (.40, .55, .020), (.52, 1.55, .016), (.33, -.5, .021), (.30, 3.7, .022), (.47, 4.9, .017), (.60, 2.6, .012), (.43, -1.6, .015), (.24, 5.3, .013)):
        p0 = P(u); a, b = marco(uni(P(u + .02) - P(u - .02)), (0, 0, 1)); o = a*math.cos(al) + b*math.sin(al); r_ = m.pegar(['Sombrero'], [p0 + o*.45], [-o])[0]
        if r_: m.en('Sombrero'); bak = m.ctx; m.ctx = {**bak, 'peso': fijo(fw, p0)}; estrella(m, r_[0] + r_[1]*.002, r_[1], r, d, giro_=al*3); m.ctx = bak
    for k, (al, f, r) in enumerate(((.9, .60, .019), (2.4, .66, .016), (3.6, .55, .018), (4.9, .62, .021), (5.8, .60, .015), (1.62, .72, .013))):
        p = ala_(al, f, 1); nn = uni(np.cross(ala_(al, f + .05, 1) - p, ala_(al + .05, f, 1) - p)); nn = nn if nn[1] > 0 else -nn; bak = m.ctx; m.ctx = {**bak, 'peso': fijo(pa_, p)}; estrella(m, p + nn*.002, nn, r, d, giro_=k, arriba=(0, 0, 1)); m.ctx = bak
    m.en('Estrella'); p = SOM[6]          # la estrella que cuelga de la punta
    with m.con(suav=.8, grupo='cordel', vuela=.95, par=2): m.tubo([p + V(-.002, .006, .003), p + V(.004, -.010, -.004), p + V(.006, -.030, -.006)], [.006, .004, .004], C['M1'], 'Oro', n=n_(6, 4), jit=0)
    c = p + V(.006, -.072, -.006); P5 = [c + (X*math.sin(a) + Y*math.cos(a))*(.046 if i % 2 == 0 else .021) for i, a in enumerate(np.arange(10)*math.pi/5)]
    with m.con(suav=0, vuela=.95, par=7):
        for z in (1, -1): m.loft([np.array(P5), np.array([c + Z*z*.017]*10) + (np.array(P5) - c)*.02], C['M0'], 'Oro', (False, False), jit=0, jit_p=0)


# ------------------------------------------------------------------ la correa, el libro de colores y los tres frascos
def alforja(m, d, n_):
    na = 2*n_(20, 9); m.en('Cuerpo'); G = []
    for dz, h in ((-.024, .002), (-.023, .011), (.023, .011), (.024, .002)):
        fi = []
        for k in range(na):
            al = TAU*k/na; z = -.055 + dz + .035*math.sin(al)*-1; yc, w, t, b = tron(z); q = ovalo((0, yc, z), X, Y, w + h, t + h, b + h, n=na, p=2.2)[k]; v = max(0, (q[1] - yc)/t); g = curva([(-.40, 0), (-.30, .4), (-.10, 1), (.10, 1), (.30, .5), (.42, .2)], z); q[0] *= 1 - .34*g*min(1, v)**2.2; q[0] += math.copysign(h*.4*min(1, v), q[0]); fi.append(q)
        G.append(fi)
    with m.con(suav=.6, grupo='correa', pliegue=50, peso=PESO_T, vuela=.4, par=2, col=lambda P, N: _m(C['K1'], C['K0'], np.asarray(N)[:, 1]*.6 + .55)): m.manto(G, C['K0'], mat='Tela', fuera=lambda c: (0, tron(c[2])[0], c[2]), cerrado=True, jit=0)
    # el libro
    p = np.array(H['Libro'][0]); m.en('Libro'); o = p + V(.026, -.098, 0); hx, hy, hz = .021, .072, .056; te = lambda P, N: _m(C['T0'], C['T1'], np.asarray(N)[:, 1]*.5 + np.asarray(N)[:, 0]*.4 + .2)
    with m.con(suav=.3, vuela=.4, par=2):
        with m.con(col=te, grupo='tapa', suav=.5): m.caja(o + X*(hx - .0035), Z, Y, X, (hz, hy, .0055), C['T1'], 'Tela', b=.5, jit=0); m.caja(o - X*(hx - .0035), Z, Y, X, (hz, hy, .0055), C['T0'], 'Tela', b=.5, jit=0); m.caja(o - Z*(hz - .004), X, Y, Z, (hx, hy*.99, .0075), C['T0'], 'Tela', b=.6, jit=0)
        m.caja(o + Z*.003, Z, Y, X, (hz - .007, hy - .007, hx - .008), C['PA'], 'Tela', b=.1, jit=0)
        for sy in (1, -1):
            for sz in (1, -1): m.caja(o + X*hx + Y*sy*(hy - .015) + Z*sz*(hz - .014), Z, Y, X, (.0150, .0160, .0055), C['M1'], 'Oro', b=.6, jit=0)
        m.trazo([(o + X*(hx + .0025) + (Y*math.sin(a) + Z*math.cos(a))*.030*(1 - i/26), X) for i, a in enumerate(np.linspace(-.4, 9.0, n_(24, 14)))], .0036, .0040, C['M0'], 'Oro', perfil=lambda u: 1 - .4*u)          # la espiral de su cola, en oro
        for k in range(5): z0 = .034 - .017*k; m.loft([np.array([o + V(-.006, -hy + .004, z0 + s*.0062), o + V(.006, -hy + .004, z0 + s*.0062)][::1] + [o + V(.006, -hy + .004, z0 - s*.0062), o + V(-.006, -hy + .004, z0 - s*.0062)]) + V(0, y_, 0) for s in (1,) for y_ in (0, -.022 - .005*(k % 2))], arco_iris(k/5)*.95, 'Tela', jit=0)          # cintas para no perder la página
        m.tubo([p + V(-.012, .010, -.030), p + V(.012, -.006, -.030), o + V(0, hy, -.030)], [.0062]*3, C['K1'], 'Tela', n=n_(6, 4), jit=0); m.tubo([p + V(-.012, .010, .030), p + V(.012, -.006, .030), o + V(0, hy, .030)], [.0062]*3, C['K1'], 'Tela', n=n_(6, 4), jit=0)
    # los frascos
    p = np.array(H['Frascos'][0]); m.en('Frascos')
    for k, (g, cg) in enumerate((('G0', 4), ('G1', 5), ('G2', 6))):
        z = .050 - .050*k; o = p + V(-.024 - .004*(k == 1), -.100 - .012*(k == 1), z); k_ = n_(12, 7); ej = lambda y, r: ovalo(o + Y*y, X, Z, r, r, n=k_, p=2)
        with m.con(suav=.85, grupo=f'fra{k}', vuela=.4, par=cg, pliegue=60, col=lambda P, N, g=g, o=o: _m(C[g]*.85, mz(C[g], rgb('#ffffff'), .55), np.clip((np.asarray(P)[:, 1] - o[1] - .012)/.012, 0, 1)*.75)): m.loft([ej(y, r) for y, r in ((-.044, .001), (-.043, .015), (-.034, .0215), (.004, .0225), (.020, .0185), (.030, .0105), (.042, .0100))], C[g], 'Cristal', (False, False), jit=0)
        with m.con(suav=.7, grupo=f'cor{k}', vuela=.4, par=2): m.loft([ej(y, r) for y, r in ((.036, .0135), (.042, .0140), (.056, .0125), (.058, .001))], C['CO'], 'Tela', (False, False), jit=0); m.loft([ej(y, r) for y, r in ((-.010, .0232), (-.008, .0252), (.002, .0252), (.004, .0232))], C['K1'], 'Tela', (False, False), jit=0); m.tubo([p + V(.010, .008, z*.9), p + V(-.014, -.010, z), o + V(0, .034, 0)], [.0055]*3, C['K1'], 'Tela', n=n_(5, 4), jit=0)


# ------------------------------------------------------------------ el prisma y su aro
def prisma(m, d, n_):
    c = PRISMA; m.en('Prisma'); r, h = .070, .122; an = lambda f, y: np.array([c + Y*y + (X*math.cos(a) + Z*math.sin(a))*r*f for a in (TAU*(k + .5)/3 for k in range(3))])
    with m.con(suav=0, vuela=.0, par=9): m.loft([an(.001, -h), an(1, -h*.46), an(1, h*.46), an(.001, h)], lambda u, k, p, n: mz(arco_iris(k/3 + .3*u), rgb('#ffffff'), .35), 'Cristal', (False, False), jit=0, jit_p=0)
    with m.con(suav=.5, grupo='mont', vuela=0, par=2):          # dos casquillos de oro
        for s in (1, -1): m.loft([np.array([c + Y*s*y + (X*math.cos(a) + Z*math.sin(a))*r_ for a in (TAU*(k + .5)/6 for k in range(6))]) for y, r_ in ((h*.80, .017), (h*.84, .021), (h*1.04, .011), (h*1.16, .001))], C['M1'], 'Oro', (False, False), jit=0)
    m.en('Aro'); R = .106; K = 2*n_(18, 9); q = eje_giro(X, .42); G = []
    for i in range(K): a = TAU*i/K; o = V(math.cos(a), 0, math.sin(a)); G.append([c + q @ (o*(R + .0055*math.cos(b)) + Y*.0055*math.sin(b)) for b in np.arange(n_(6, 4))*TAU/n_(6, 4)])
    with m.con(suav=.8, grupo='aro', vuela=0, par=2, col=lambda P, N: _m(C['M1'], C['M0'], np.asarray(N)[:, 1]*.6 + .5)): m.manto(np.array(G + [G[0]]), C['M0'], mat='Oro', fuera=lambda p, B=np.array(G).mean(1): B[np.argmin(np.linalg.norm(B - p, axis=1))], cerrado=True, jit=0)
    for k in range(3): a = TAU*k/3; o = c + q @ (V(math.cos(a), 0, math.sin(a))*R); g = ('G0', 'G1', 'G2')[k]; m.en('Aro'); bak = m.ctx; m.ctx = {**bak, 'suav': .2, 'grupo': f'pie{k}', 'vuela': 0, 'par': 4 + k}; m.gema(o, q @ Y, .0135, .016, C[g], 'Cristal', n=6, jit=0); m.ctx = bak


# ------------------------------------------------------------------ Chispa, la luciérnaga
def chispa(m, d, n_):
    ini = {h: len(m.piezas[h]['caras']) for h in H if h.startswith('Chispa')}; c = LUCI; k_ = n_(14, 7); ej = lambda z, r, y=0.0, rx_=1.0: ovalo(c + V(0, y, z), X, Y, r*rx_, r, n=k_, p=2.1)
    m.en('Chispa_Luz')          # la panza: pura luz
    with m.con(suav=1.0, grupo='chl', par=8, col=lambda P, N: _m(C['LU'], C['H2'], np.clip(((np.asarray(P)[:, 2] - c[2])/EC + .024)/.030, 0, 1)*.8)): m.loft([ej(z, r, -.006) for z, r in ((-.092, .001), (-.088, .015), (-.074, .029), (-.054, .036), (-.034, .034), (-.016, .024))], C['LU'], 'Cristal', (False, False), jit=0)
    m.en('Chispa')
    os_ = lambda P, N: _m(C['H0'], C['H1'], np.asarray(N)[:, 1]*.6 + .4)
    with m.con(suav=.95, grupo='cht', par=2, col=os_):
        m.loft([ej(z, r) for z, r in ((-.024, .021), (-.010, .025), (.008, .025), (.022, .019), (.030, .010))], C['H1'], 'Tela', jit=0)
        for q in (1, -1): m.loft([ovalo(c + V(q*(.010 + .010*t), .021 - .004*t, .012 - .062*t), uni((1, -q*.35, 0)), uni((q*.35, 1, 0)), .014*w, .006*w, n=n_(9, 5), p=2) for t, w in ((0, .35), (.12, .9), (.45, 1.1), (.8, .85), (1, .15))], C['H0'], 'Tela', jit=0)          # los élitros
    with m.con(suav=.9, grupo='chc', par=2): m.loft([ej(z, r, .006, 1.25) for z, r in ((.016, .024), (.024, .0275), (.034, .024), (.040, .012))], C['H2'], 'Tela', jit=0)          # el escudo naranjo del cuello
    m.en('Chispa_Cabeza'); h = c + V(0, .004, .046)
    with m.con(suav=.95, grupo='chh', par=2, col=os_): m.loft([ovalo(h + Z*z, X, Y, r*1.10, r, n=k_, p=2.1) for z, r in ((-.014, .012), (-.006, .0215), (.006, .0235), (.017, .018), (.023, .006))], C['H1'], 'Tela', jit=0)
    for q in (1, -1):
        e = h + V(q*.0135, .006, .0125); nn = uni((q*.45, .15, 1)); s, t = marco(nn, Y)
        with m.con(suav=.9, grupo=f'che{q}', par=2): m.loft([ovalo(e + nn*z, s, t, r, r*1.15, n=n_(10, 6), p=2) for z, r in ((-.004, .0105), (.002, .0108), (.006, .0080), (.0078, .001))], rgb('#fffdf4'), 'Mojado', (False, False), jit=0); m.loft([ovalo(e + nn*(z + .0062) + s*-q*.0015, s, t, r, r*1.2, n=n_(8, 5), p=2) for z, r in ((0, .0062), (.0014, .0050), (.0018, .0008))], C['O0'], 'Mojado', (False, False), jit=0)
        with m.con(suav=.8, grupo=f'cha{q}', par=2): m.tubo([h + V(q*.008, .016, .002), h + V(q*.016, .036, .010), h + V(q*.028, .050, .024)], [.0022, .0018, .0016], C['H0'], 'Tela', n=4, jit=0); m.gema(h + V(q*.029, .051, .026), (0, 1, 0), .0046, .0046, C['H2'], 'Tela', n=6, jit=0)
        m.en(f'Chispa_Ala_{"R" if q > 0 else "L"}'); b = c + V(q*.012, .020, .006); dr = uni((q*.92, .30, -.26)); la = uni(np.cross(dr, Y)); nn = np.cross(la, dr)
        with m.con(suav=.4, grupo=f'chw{q}', par=10, col=liso(C['W0'])):
            P = [b + dr*.086*u + la*w for u, w in ((0, .003), (.25, .018), (.6, .026), (.88, .019), (1, 0), (.88, -.012), (.6, -.014), (.25, -.008), (0, -.003))]; m.loft([np.array(P) - nn*.0008, np.array(P) + nn*.0008], C['W0'], 'Cristal', jit=0)
        m.en('Chispa_Cabeza')
    for h in ini:
        for f in m.piezas[h]['caras']: f[0] = c + (f[0] - c)*EC


if __name__ == '__main__':
    import time
    t = time.time(); m = construir(float(sys.argv[2]) if len(sys.argv) > 2 else 1.0); m.clip('quieto', 1.0, lambda t: {**parpados('R'), **parpados('L')}, 4); print(m.escribir_suave(sys.argv[1] if len(sys.argv) > 1 else '/tmp/cromante/reposo.glb'), round(time.time() - t, 1), 's')
