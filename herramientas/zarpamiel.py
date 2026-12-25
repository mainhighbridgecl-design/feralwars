"""Zarpamiel, el tejón de la miel: la mascota que pelea de cerca.

Quién es: el animal que no le tiene miedo a nada, y se nota en lo golpeado que anda: una curita en el hocico, una oreja mordida, un colmillo de menos y
la mano vendada. Una vez lo mordió una cobra. Durmió la siesta, se levantó y se la puso de bufanda; desde entonces son amigos y ella se llama Bufanda.
Ella es la que piensa: le lleva el jarro de miel colgado de la cola, porque si lo tuviera él no duraría nada, y pone los ojos en blanco cada vez que él
desafía a alguien diez veces más grande. La franja blanca del lomo es otro jarro: cada golpe la va llenando de miel encendida, de la cola a la frente.
Cuando se llena, hierve.

Lo que el modelo le cuenta al sombreador (piel_zarpamiel.gdshader):
  COLOR    en el pelo solo la sombra (gris): el blanco, el negro y la miel los pone el sombreador; en lo demás, el color
  COLOR.a  1 pelo y escamas · 0.9 mojado (ojos, boca, nariz) · 0.8 marfil (garras y dientes) · 0.7 tela, greda, madera y cuero · 0.6 miel · menos de 0.55 brilla
  UV       el lugar en el dibujo del pelo, que corre de la nariz a la cola (en el ojo: el lugar en la pupila)
  UV2      (recorrido: 0 en la punta de la cola, 1 en la frente: por ahí sube la miel,
            de -1 a 1: a cuánto está del borde de la franja, más de 0 es blanco · 1 a 2 mechón negro, 2 a 3 mechón blanco: el decimal es la altura del pelo ·
            3 ojo · 4 garra · 5 miel · 6 escamas de Bufanda · 7 lo demás)

Ejes: y arriba, +z adelante; R = +x. Uso: python3 herramientas/zarpamiel.py salida.glb [detalle]
"""
import math, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from prismas import *
from piel_suave import Suave, linea

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); TAU = 2*math.pi; X, Y, Z = V(1, 0, 0), V(0, 1, 0), V(0, 0, 1)
C = {k: rgb(v) for k, v in dict(
    PES='#1a1216', PI0='#3a2a30', PI1='#5c434a', RO0='#c98088', RO1='#8d4a58',                     # piel sin pelo: párpados, almohadillas, oreja por dentro
    N0='#4a363f', N1='#22161c', B0='#d9657c', BO='#a4586a', B1='#a83a55', B2='#5a1730', L0='#ff93a0', L1='#dd5f77',   # nariz, boca, lengua
    G0='#fff6df', G1='#f0d6a0', G2='#b98645', D0='#fffaf0', D1='#e6d3ac',                           # garras y dientes
    V0='#fff0cf', V1='#e0c08c', V2='#b08d5c', CU='#f0bd92', CU1='#fbe3cc', CU2='#c98a5e',              # vendas y curita
    K0='#f0604a', K1='#c92f36', K2='#8a1a2c', K3='#ffe3b0', K4='#e9b878', K5='#2c1220',              # Bufanda: lomo, costado, bandas, panza
    J0='#4fc0bd', J1='#23848f', J2='#125463', J3='#fdf0d3', M0='#ffc93f', M1='#ff9a14', M2='#c4600a',     # el jarro y la miel
    W0='#c99a62', W1='#8a5f34', W2='#5d3d20', OV='#d8f06a').items()}
TINTA = (.56, .56, .56); NEU = np.array((.80, .80, .80))          # el sol del juego dobla lo que ilumina; el pelo va en gris y lo pinta el sombreador

# ------------------------------------------------------------------ el tronco y la cola
_ZC = [-.45, -.38, -.29, -.175, -.045, .10, .22, .33, .42, .47]
_YC, _W = [.395, .395, .401, .408, .415, .427, .450, .484, .516, .530], [.060, .148, .206, .234, .243, .252, .246, .220, .178, .140]
_T, _B = [.060, .132, .178, .200, .207, .211, .204, .184, .160, .130], [.060, .140, .194, .219, .230, .242, .238, .222, .188, .150]
def tron(z): return tuple(curva(list(zip(_ZC, q)), z) for q in (_YC, _W, _T, _B))
LC, NB, P0C = .37, 5, V(0, .478, -.375); CS = np.linspace(0, LC, 186); CTH = np.radians(16 + 62*(CS/LC)**.8); _d = np.stack([np.zeros(186), np.sin(CTH), -np.cos(CTH)], 1); CP = P0C + np.concatenate([[[0, 0, 0]], np.cumsum((_d[1:] + _d[:-1])/2*np.diff(CS)[:, None], 0)])
def pc(s): return np.array([np.interp(s, CS, CP[:, k]) for k in range(3)])
def th(s): return float(np.interp(s, CS, CTH))
def rc(s): return curva([(0, .052), (.06, .064), (.16, .074), (.26, .064), (.33, .036), (LC, .004)], s)

# ------------------------------------------------------------------ esqueleto
H = {}          # nombre -> (pivote, madre)
H['Raiz'] = ((0, 0, 0), None); H['Cuerpo'] = ((0, .410, -.05), 'Raiz'); H['Cadera'] = ((0, .405, -.23), 'Cuerpo'); H['Pecho'] = ((0, .435, .15), 'Cuerpo'); H['Panza'] = ((0, .315, -.03), 'Cuerpo')
H['Cuello'] = ((0, .510, .320), 'Pecho'); H['Cabeza'] = ((0, .612, .425), 'Cuello'); H['Mandibula'] = ((0, .640, .515), 'Cabeza'); H['Lengua'] = ((0, .580, .640), 'Mandibula'); H['Lengua_Punta'] = ((0, .580, .770), 'Lengua'); H['Nariz'] = ((0, .690, .880), 'Cabeza')
OJO = np.array((.143, .757, .680)); OJO_N = uni((.40, .05, .915)); R_OJO = .088
for l, q in (('R', 1), ('L', -1)):
    c_ = tuple(OJO*(q, 1, 1)); H['Ojo_' + l] = (c_, 'Cabeza'); H['Parpado_' + l] = (c_, 'Cabeza'); H['ParpadoBajo_' + l] = (c_, 'Cabeza'); H['Ceja_' + l] = (c_, 'Cabeza'); H['Oreja_' + l] = ((q*.222, .838, .500), 'Cabeza'); H['Mejilla_' + l] = ((q*.190, .610, .560), 'Cabeza')
H['Copete'] = ((0, .898, .610), 'Cabeza'); pa = 'Cadera'
for i in range(NB): H[f'Cola_{i + 1}'] = (tuple(pc(i*LC/NB)), pa); pa = f'Cola_{i + 1}'
PATAS = {'Brazo': (V(.158, .362, .205), V(.290, .234, .150), V(.252, .086, .230), uni((-.10, 0, 1)), 'Pecho'), 'Muslo': (V(.142, .345, -.245), V(.280, .238, -.165), V(.238, .078, -.285), uni((.16, 0, 1)), 'Cadera')}
HOM = {'Brazo': 'Hombro', 'Muslo': 'Anca'}; TRAMO = {'Brazo': ('Brazo', 'Antebrazo', 'Mano', 'Dedos', 'Garras'), 'Muslo': ('Muslo', 'Pierna', 'Pie', 'DedosPie', 'GarrasPie')}; LM = {'Brazo': .162, 'Muslo': .142}
for k, (a, b, c_, e_, t_) in PATAS.items():
    for l, q in (('R', 1), ('L', -1)):
        s_ = np.array((q, 1, 1.0)); n1, n2, n3, n4, n5 = (f'{x}_{l}' for x in TRAMO[k]); e_l = e_*s_; H[HOM[k] + '_' + l] = (tuple(a*s_), t_); H[n1] = (tuple(a*s_), HOM[k] + '_' + l); H[n2] = (tuple(b*s_), n1); H[n3] = (tuple(c_*s_), n2); H[n4] = (tuple(c_*s_ + e_l*LM[k]*.42 + (0, -.040, 0)), n3); H[n5] = (tuple(c_*s_ + e_l*LM[k]*.93 + (0, -.056, 0)), n4)
H['Venda'] = ((.336, .196, .170), 'Antebrazo_R')

# Bufanda: de la punta de la cola (que sostiene el jarro) a la nuca. Da la vuelta al cuello y se asoma por el hombro derecho.
def _sobre(z, a, h):          # un punto a h de la piel del tronco; a: 0 arriba, hacia la derecha
    yc, w, t, b = tron(z); s, c = math.sin(a), math.cos(a); f = lambda v: math.copysign(abs(v)**(2/2.25), v); r = t if c > 0 else b; x, y = f(s), f(c); return V(x*w, yc + y*r, z) + uni(V(math.copysign(abs(x)**1.25, x)/w, math.copysign(abs(y)**1.25, y)/r, 0))*h
_BUF = [(.312, .372, -.058), (.306, .424, -.030), _sobre(.010, 1.16, .036), _sobre(.085, .92, .040), _sobre(.155, .56, .048), _sobre(.215, .08, .050), _sobre(.262, -.55, .048), _sobre(.305, -1.15, .040), _sobre(.352, -1.80, .036), _sobre(.402, -2.45, .036), _sobre(.430, -3.05, .036), _sobre(.424, 2.62, .036), _sobre(.388, 2.05, .038), _sobre(.345, 1.55, .046), (.300, .640, .330), (.340, .745, .345), (.352, .855, .385), (.344, .950, .440)]
def _fina(P, n=600):
    P = [np.array(p, float) for p in P]; k = np.concatenate([[0], np.cumsum([np.linalg.norm(b - a)**.5 for a, b in zip(P, P[1:])])]); Q = np.array([curva(list(zip(k, P)), t) for t in np.linspace(0, k[-1], n)]); l = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))]); L = np.linspace(0, l[-1], n); return np.stack([np.interp(L, l, Q[:, j]) for j in range(3)], 1), l[-1]
BUF, L_B = _fina(_BUF); bu = lambda s: np.array([np.interp(s, np.linspace(0, L_B, 600), BUF[:, j]) for j in range(3)])
def _cerca(p): return float(np.argmin(np.linalg.norm(BUF - np.array(p), axis=1))/599*L_B)
S_COLA, S_CUE = _cerca(_BUF[4]), _cerca(_BUF[13])          # hasta acá es cola suelta; desde acá se levanta el cuello
pa = 'Pecho'
for i in range(3): H[f'Cobra_Cola_{i + 1}'] = (tuple(bu(S_COLA*(1 - i/3))), pa); pa = f'Cobra_Cola_{i + 1}'
H['Jarro'] = ((.312, .368, -.058), pa); H['Palo'] = ((.308, .324, -.066), 'Jarro'); pa = 'Cuello'
for i in range(3): H[f'Cobra_{i + 1}'] = (tuple(bu(S_CUE + (L_B - S_CUE)*i/3)), pa); pa = f'Cobra_{i + 1}'
CAB = bu(L_B); H['Cobra_Cabeza'] = (tuple(CAB), pa); H['Capucha'] = (tuple(bu(L_B - .060)), pa); H['Cobra_Boca'] = (tuple(CAB + (0, .010, .012)), 'Cobra_Cabeza'); OJB = V(.036, .028, .046); OJB_N = uni((.80, .20, .56))
for l, q in (('R', 1), ('L', -1)): H['Cobra_Parpado_' + l] = (tuple(CAB + OJB*(q, 1, 1)*1.22), 'Cobra_Cabeza')
H['Cobra_Boca'] = H['Cobra_Boca']; H['Cobra_Lengua'] = (tuple(CAB + (0, .012*1.22, .085*1.22)), 'Cobra_Cabeza'); EB = 1.22          # la cara de Bufanda va más grande que la de una cobra de verdad, para que se le lea el gesto

ESP = [V(0, tron(z)[0], z) for z in np.linspace(.42, -.42, 43)]; ESC = [pc(s) for s in CS[::6]]
PESO = linea(['Cuello', 'Pecho', 'Cuerpo', 'Cadera'], ESP, [(.42 - z)/.84 for z in (.350, .170, -.050, -.240)]); PESO_C = linea(['Cadera'] + [f'Cola_{i + 1}' for i in range(NB)], ESC, [.0] + [(i + .55)/NB for i in range(NB)])
def PESO_T(P):
    P = np.asarray(P, float); h, W = PESO(P); yc = np.interp(P[:, 2], _ZC, _YC); b = np.interp(P[:, 2], _ZC, _B); p = .85*np.clip((yc + .03 - P[:, 1])/b, 0, 1)**.8*np.exp(-((P[:, 2] + .04)/.21)**4); return list(h) + ['Panza'], np.concatenate([W*(1 - p[:, None]), p[:, None]], 1)
rec_t = lambda P: .22 + .58*np.clip((np.asarray(P)[:, 2] + .42)/.82, 0, 1); rec_c = lambda P: .22*(1 - PESO_C.largo(P)); rec_h = lambda P: np.clip(.80 + .20*(np.asarray(P)[:, 2] - .38)/.33, .78, 1.0)

# ------------------------------------------------------------------ hasta dónde llega el blanco (más de 0: adentro de la franja)
def borde_cab(z): return np.interp(z, [.36, .42, .48, .55, .62, .68, .72, .80], [.705, .738, .782, .816, .838, .836, .815, .860])
def manto_h(P): P = np.asarray(P, float); return np.clip(P[:, 1] - borde_cab(P[:, 2]) - .10*np.clip(np.abs(P[:, 0])/.13, 0, 1)**1.5*np.clip((P[:, 2] - .60)/.08, 0, 1)*.45, -.9, .9)
def manto_t(P):
    P = np.asarray(P, float); yc = np.interp(P[:, 2], _ZC, _YC); a = np.arctan2(np.abs(P[:, 0]), P[:, 1] - yc); a0 = np.interp(P[:, 2], [-.45, -.36, -.18, .05, .25, .42], [2.2, 1.45, 1.22, 1.16, 1.24, 1.30]); return np.clip((a0 - a)*.21, -.9, .9)
def manto_c(P): P = np.asarray(P, float); s = PESO_C.largo(P)*LC; c = np.stack([np.interp(s, CS, CP[:, k]) for k in range(3)], 1); a = np.interp(s, CS, CTH); return np.clip(((P - c)[:, 1]*np.cos(a) + (P - c)[:, 2]*np.sin(a))*1.4 + .035, -.9, .9)

# ------------------------------------------------------------------ por dónde corre el pelo: se envuelve a cada parte
def envuelto(f):
    gu = [None, None]
    def q(P, i):
        if gu[0] is not P: gu[0], gu[1] = P, f(np.asarray(P, float))
        return gu[1][i]
    return dict(largo=lambda P: q(P, 0), canta=lambda P: q(P, 1))
def _tubo(P): yc = np.interp(P[:, 2], _ZC, _YC); return .42 - P[:, 2], .30 + np.arctan2(P[:, 0], P[:, 1] - yc)*.215
def _tubo_c(P): s = PESO_C.largo(P)*LC; c = np.stack([np.interp(s, CS, CP[:, k]) for k in range(3)], 1); d = P - c; a = np.interp(s, CS, CTH); return .9 + s, np.arctan2(d[:, 0], d[:, 1]*np.cos(a) + d[:, 2]*np.sin(a))*.055
def _craneo(P): d = P - V(0, .665, .66); a = np.arctan2(d[:, 0], d[:, 1]); e = np.arctan2(np.hypot(d[:, 0], d[:, 1]), np.maximum(d[:, 2], 1e-6)); return np.where(d[:, 2] < 0, .42 - d[:, 2], .26*e), .10 + a*np.interp(np.hypot(d[:, 0], d[:, 1]), [0, .10, .22], [.03, .11, .20])
def _pata(Q, q):
    L0 = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))]); en = lambda x: np.array([np.interp(x, L0, Q[:, k]) for k in range(3)]); Q = np.array([np.mean([en(np.clip(x + h, 0, L0[-1])) for h in np.linspace(-.05, .05, 7)], 0) for x in np.linspace(0, L0[-1], 26)]); f = linea(['a', 'b'], Q, (0, 1))
    L_ = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))]); tt = [uni(Q[min(i + 1, len(Q) - 1)] - Q[max(i - 1, 0)]) for i in range(len(Q))]; fr = np.array([uni(Z - t*np.dot(Z, t)) for t in tt]); la = np.array([np.cross(t, x) for t, x in zip(tt, fr)])
    def g(P): s = f.largo(P)*L_[-1]; I = lambda A: np.stack([np.interp(s, L_, A[:, k]) for k in range(3)], 1); d = P - I(Q); return q*.37 + s, np.arctan2(np.einsum('ij,ij->i', d, I(la)), np.einsum('ij,ij->i', d, I(fr)))*np.interp(s, [0, .20, .40], [.105, .088, .078])
    return g
def _bola(c, n, R):
    s_, t_ = marco(n, Y)
    def g(P): d = P - c; r = np.linalg.norm(d, axis=1)[:, None]; d = d/r; return np.arccos(np.clip(d @ n, -1, 1))*R + .3, np.arctan2(d @ s_, d @ t_)*R*.7
    return g
PELO = dict(suav=.92, grupo='pelo', pliegue=70, mezcla=.85)

# ------------------------------------------------------------------ cómo se pinta
def _m(a, b, t): t = np.clip(t, 0, 1)[:, None]; return a*(1 - t) + b*t
def tono(P, N): return NEU[None]*(.90 + .12*np.clip(np.asarray(N, float)[:, 1:2], -1, 1))          # la panza, un poco más oscura
liso = lambda c: (lambda P, N: np.repeat(np.asarray(c)[None], len(P), 0))
def solo(h): return lambda P: ([h], np.ones((len(P), 1)))
def fijo(f, p0): n, w = f(np.asarray(p0, float)[None]); return lambda P: (n, np.repeat(w, len(P), 0))          # todo el pedazo sigue al punto donde nace
def pin(a, b, eje=1): return lambda P, N: _m(C[a], C[b], np.asarray(N)[:, eje]*.55 + .45)          # abajo a, arriba b

# ------------------------------------------------------------------ gestos que se arman con los huesos
def parpados(l, arriba=1.0, abajo=1.0, ladeo=0.0):
    """1 = abierto, 0 = cerrado; más de 1 = bien abierto; abajo menos de 0 = sonríe con los ojos. ladeo > 0: enojo."""
    q = 1 if l == 'R' else -1; n = OJO_N*(q, 1, 1); t = marco(n, Y)[1]; e = np.cross(n, t); la = eje_giro(n, q*ladeo); return {f'Parpado_{l}': dict(r=la @ eje_giro(e, 1.12*arriba)), f'ParpadoBajo_{l}': dict(r=eje_giro(e, -.98*abajo))}
def mirada(x=0.0, y=0.0): return ry(math.radians(x)) @ rx(math.radians(-y))          # grados: x hacia su derecha, y hacia arriba


# ------------------------------------------------------------------ el modelo
def construir(d=1.0, hornear=True):
    """d: cuánto detalle (1 = entero; .45 = el liviano para celulares viejos)."""
    m = Suave('Zarpamiel', 31); m.jit, m.jit_p = .010, .010; n_ = lambda k, mi=3: max(mi, int(round(k*d)))
    m.material('Piel', TINTA); m.material('Pelo', TINTA); m.material('Mojado', (.62,)*3, alfa=.9); m.material('Marfil', TINTA, alfa=.8); m.material('Tela', TINTA, alfa=.7); m.material('Miel', (.62,)*3, alfa=.6); m.material('Brillo', emis=(1, 1, 1), fuerza=1.15)
    for n, (p, pa) in H.items(): m.pieza(n, p, pa)
    tronco(m, d, n_); cuello(m, d, n_); cabeza(m, d, n_); boca(m, d, n_); ojos(m, d, n_); nariz(m, d, n_); orejas(m, d, n_)
    for k in PATAS:
        for l, q in (('R', 1), ('L', -1)): pata(m, k, l, q, d, n_)
    pelaje(m, d, n_); vendas(m, d, n_); bufanda(m, d, n_); jarro(m, d, n_)
    if hornear:
        par = [(f, np.array(f[2])) for n in H if n.startswith('Parpado') for f in m.piezas[n]['caras']]
        m.hornear_luz(sin_mats=('Brillo',), dist=.34, minimo=.46, gama=.9, tinte=(1.0, 1.0, 1.0), suelo=0.0)
        for f, c in par: f[2] = c*.95
    return m


def tronco(m, d, n_):
    n = 4*n_(8, 4); m.en('Cuerpo'); S = []
    for z in np.concatenate([.47 + .05*np.sin(np.linspace(1, 0, n_(4, 2) + 1)[:-1]*math.pi/2), np.linspace(.47, -.38, n_(35, 14)), -.38 - .07*np.sin(np.linspace(0, 1, n_(6, 3) + 1)[1:]*math.pi/2)]): yc, w, t, b = tron(z) if -.38 <= z <= .47 else tron(-.38 if z < 0 else .47); f = math.sqrt(max(.0004, 1 - max(0, (-z - .38)/.0702, (z - .47)/.0502)**2)); S.append(ovalo((0, yc, z), X, Y, w*f, t*f, b*f, n=n, p=2.25))
    f_ = lambda c: ESP[int(np.argmin(np.linalg.norm(np.array(ESP) - c, axis=1)))]
    with m.con(**{**PELO, **envuelto(_tubo)}, col=tono, peso=PESO_T, vuela=rec_t, par=manto_t): m.manto(S, NEU, fuera=lambda c: (0, tron(min(.44, max(-.36, c[2])))[0], min(.44, max(-.36, c[2]))), cerrado=True)
    S = [ovalo(pc(s), X, V(0, math.cos(th(s)), math.sin(th(s))), rc(s)*1.05, rc(s), rc(s)*.95, n=n_(16, 8), p=2.1) for s in np.linspace(0, LC, n_(18, 8))]; E_ = np.array(ESC)
    with m.con(**{**PELO, **envuelto(_tubo_c), 'grupo': 'cola'}, col=tono, peso=PESO_C, vuela=rec_c, par=manto_c): m.manto(S, NEU, fuera=lambda c: E_[int(np.argmin(np.linalg.norm(E_ - c, axis=1)))], cerrado=True)


def cuello(m, d, n_):
    """Un tramo que va escondido entre el tronco y la cabeza: cuando se para en dos patas y agacha la cara, se ve nuca y no un hueco."""
    m.en('Cuello'); n = 4*n_(7, 4); Zs = np.linspace(.20, .56, n_(12, 6)); f = lambda z: (np.interp(z, [.20, .34, .44, .56], [.475, .535, .610, .675]), np.interp(z, [.20, .34, .44, .56], [.200, .196, .188, .170]), np.interp(z, [.20, .34, .44, .56], [.165, .180, .200, .185]), np.interp(z, [.20, .34, .44, .56], [.190, .190, .165, .150])); pe = linea(['Pecho', 'Cuello', 'Cabeza'], [(0, 0, .20), (0, 0, .56)], (.10, .42, .78)); q = lambda P: pe(np.asarray(P, float)*(0, 0, 1))
    with m.con(**{**PELO, **envuelto(_tubo), 'grupo': 'cuello'}, col=tono, peso=q, vuela=.80, par=lambda P: np.clip((np.asarray(P)[:, 1] - np.array([f(z)[0] for z in np.asarray(P)[:, 2]]) - .02)*1.5, -.9, .9)): m.manto([ovalo((0, f(z)[0], z), X, Y, *f(z)[1:], n=n, p=2.2) for z in Zs], NEU, fuera=lambda c: (0, f(c[2])[0], c[2]), cerrado=True)


# ------------------------------------------------------------------ la cabeza
def _c(z, *k): return curva(sorted(k), z)
ZB, ZN = .640, .930          # la comisura de la boca y la punta del hocico
def cab(z):
    """En z: medio ancho, y de arriba, y de la boca, y de abajo."""
    f = max(0.0, min(1.0, (z - .835)/(ZN - .835))); w = _c(min(z, .835), (.36, .150), (.42, .212), (.49, .256), (.56, .272), (.63, .262), (.69, .230), (.75, .180), (.80, .148), (.835, .138))*max(0, 1 - f**2.2)**(1/2.0)
    yb = _c(z, (.36, .640), (.50, .642), (.58, .640), (ZB, .632), (.70, .612), (.78, .600), (.86, .601), (ZN, .610))
    ys = _c(min(z, .84), (.36, .765), (.42, .864), (.49, .918), (.56, .934), (.63, .916), (.69, .868), (.74, .806), (.79, .764), (.84, .750)); ys = yb + (ys - yb)*max(0, 1 - max(0, (z - .84)/(ZN - .84))**2.3)**(1/2.0)
    yi = _c(min(z, .80), (.36, .455), (.44, .436), (.52, .438), (.60, .454), (.70, .482), (.80, .510)); return w, ys, yb, yb - (yb - yi)*max(0, 1 - max(0, (z - .80)/(ZN - .020 - .80))**2.2)**(1/1.9)
def _arcos(z, ns, ni):
    w, ys, yb, yi = cab(z); A, B = [], []; mo = math.exp(-((z - .85)/.07)**2)          # mo: los cachetes del bigote
    for k in range(ns + 1): a = math.pi*k/ns; c, s = math.cos(a), math.sin(a); g = 1 + .05*math.sin(min(math.pi, 2.2*min(a, math.pi - a)))*(1 - mo) + .12*mo*math.exp(-((min(a, math.pi - a) - .35)/.35)**2); A.append((w*g*math.copysign(abs(c)**(2/2.35), c), yb + (ys - yb)*abs(s)**(2/2.05), z))
    for k in range(ni + 1): a = math.pi + math.pi*k/ni; c, s = math.cos(a), math.sin(a); B.append((w*math.copysign(abs(c)**(2/2.6), c), yb - (yb - yi)*abs(s)**(2/2.1), z))
    return np.array(A), np.array(B)
def cabeza(m, d, n_):
    ns, ni = 2*n_(16, 6), 2*n_(9, 4); u = np.linspace(0, 1, n_(14, 7) + 1)[1:]; Zs = list(np.linspace(.36, ZB, n_(12, 5) + 1)) + list(ZB + (ZN - ZB)*np.sin(u*math.pi/2)**.92); S = [_arcos(z, ns, ni) for z in Zs]; cen = lambda c: (0, .66, min(c[2], .74)); m.en('Cabeza')
    ca = dict(PELO, **{**envuelto(_craneo), 'grupo': 'cab', 'col': tono, 'vuela': rec_h, 'par': manto_h})
    with m.con(**ca): m.manto([s[0] for s in S], NEU, fuera=cen)
    def pq(P): P = np.asarray(P, float); ma = np.clip((P[:, 2] - (ZB - .14))/.17, 0, 1); ma = ma*ma*(3 - 2*ma); return ['Cabeza', 'Mandibula'], np.stack([1 - ma, ma], 1)          # el cuero se estira entre la cabeza y la mandíbula
    m.pq = pq
    with m.con(**{**ca, 'peso': pq}): m.manto([s[1] for s in S], NEU, fuera=cen)
    F = [s for z, s in zip(Zs, S) if z >= ZB - 1e-6]
    for lado in (0, 1):          # los labios, hacia adentro
        ex = lambda s, k: s[0][0 if k == 0 else -1]; bo = np.array([ex(s, 0)*((1/1.0) if lado == 0 else 1.0) for s in F] + [ex(s, 1) for s in F[::-1][1:]]); bo = np.array([[s[lado][0 if k == 0 else -1] if lado == 0 else s[1][-1 if k == 0 else 0] for s in F] for k in (0, 1)]); bo = np.concatenate([bo[0], bo[1][::-1][1:]]); den = bo*(.945, 1, 1) + (0, .016 if lado == 0 else -.012, -.014); den[:, 2] = np.maximum(den[:, 2], ZB - .02)
        with m.con(suav=.6, grupo=f'labio{lado}', peso=pq if lado else None, par=7): m.manto([bo, den], C['PES'], mat='Mojado', fuera=lambda c, q=lado: (0, c[1] + (.3 if q == 0 else -.3), .76), jit=0)
    # la línea de la boca, rosa viejo para que se lea sobre el negro; en la comisura sube, porque siempre anda con media sonrisa
    up = np.array([s[0][0] for s in F]); Q = [p*(-1, 1, 1) for p in up] + [p for p in up[::-1][1:]]; L = []
    for k, p in enumerate(Q): t = uni(Q[min(k + 1, len(Q) - 1)] - Q[max(k - 1, 0)]); nn = uni(np.cross(t, Y)); nn = nn if np.dot(nn, p - V(0, p[1], .66)) > 0 else -nn; L.append((p + nn*.0015 + V(0, .001, 0), nn))
    with m.con(suav=0, par=7): m.trazo(L, .0085, .0050, C['BO'], 'Mojado', perfil=lambda u: .45 + .55*min(1, 5.5*min(u, 1 - u))**.7)
    for q in (1, -1):
        e = L[-1] if q > 0 else L[0]; r = [x for x in m.pegar(['Cabeza'], [e[0] + V(q*.3, .040*t - .004*t*t, -.004 - .046*t) for t in (0, .35, .7, 1)], [(-q, 0, 0)]*4) if x]
        with m.con(suav=0, par=7): m.trazo([(p + n*.001, n) for p, n in r], .0095, .0046, C['BO'], 'Mojado', perfil=lambda u: 1.0 - .75*u)


def diente(m, p, d_, L, r, n, cur=0.0, roto=False):
    d_ = uni(d_); at = V(0, 0, -1); us = ((-.25, .9), (0, 1.0), (.35, .84), (.62, .60)) + (((.66, .02),) if roto else ((.85, .30), (1.0, .03)))
    with m.con(suav=.8, grupo=f'die{len(m.piezas[m.act]["caras"])}', par=7, col=lambda P, N: _m(C['D1'], C['D0'], np.abs((np.asarray(P) - p) @ d_)/L*1.4)): m.loft([ovalo(p + d_*L*u + at*cur*L*u*u, X, Z, r*f*.86, r*f, n=n, p=2.1) for u, f in us], C['D0'], 'Marfil', (False, False), jit=0)
def boca(m, d, n_):
    Zs = np.linspace(ZB - .07, .905, n_(9, 4)); na = 2*n_(8, 4); A, B = [], []
    for z in Zs:
        w, ys, yb, yi = cab(z); w *= .945; a_, b_ = [], []
        for k in range(na + 1): a = math.pi*k/na; q_ = min(1, max(0, (abs(math.cos(a)) - .30)/.30)); a_.append((w*math.cos(a), yb + .005 + min(.044, (ys - yb)*.32)*math.sin(a)*(1 - q_*q_*(3 - 2*q_)), z)); b_.append((w*math.cos(a), yb - .007 - min(.070, (yb - yi)*.62)*math.sin(a), z))
        A.append(a_); B.append(b_)
    osc = lambda P, N: _m(C['B2'], C['B0'], (np.asarray(P)[:, 2] - .60)/.30); bo = dict(suav=.8, col=osc, mezcla=.5, par=7); m.en('Cabeza')
    with m.con(**bo, grupo='paladar'): m.manto(A, C['B1'], mat='Mojado', fuera=lambda c: (c[0]*2.2, c[1] + .5, c[2]), jit=0)
    z0 = Zs[0]; w, ys, yb, yi = cab(z0); G = [[(w*.96*f*math.cos(a), yb - .030 + .115*f*math.sin(a), z0 + .012 - .03*(1 - f)) for a in np.linspace(0, TAU, 2*n_(8, 5) + 1)] for f in (1.0, .6, .02)]
    with m.con(**{**bo, 'col': liso(C['B2'])}, grupo='fondo'): m.manto(G, C['B2'], mat='Mojado', fuera=lambda c: (c[0], c[1], c[2] - 1), jit=0)
    k_ = n_(8, 5)
    for q in (1, -1):          # arriba: el colmillo izquierdo está quebrado
        diente(m, V(q*.074, .612, .872), (q*.05, -1, .05), .050, .0150, k_, .10, roto=q < 0); diente(m, V(q*.100, .616, .820), (0, -1, 0), .026, .0110, n_(6, 4)); diente(m, V(q*.114, .620, .776), (0, -1, 0), .022, .0110, n_(6, 4))
        for j in range(2): diente(m, V(q*(.014 + .024*j), .610, .902 - .006*j), (0, -1, .05), .020, .0105, n_(6, 4))
    m.en('Mandibula')
    with m.con(**bo, grupo='piso'): m.manto(B, C['B1'], mat='Mojado', fuera=lambda c: (c[0]*2.2, c[1] - .5, c[2]), jit=0)
    diente(m, V(.137, .590, .838), (.14, 1, .12), .064, .0165, k_, .22)          # el que se le asoma siempre, sobre el labio
    diente(m, V(-.062, .586, .864), (-.05, 1, .05), .042, .0140, k_, .10)
    for q in (1, -1):
        for j in range(3): diente(m, V(q*(.100 + .008*j), .592 + .004*j, .826 - .042*j), (0, 1, 0), .020, .0100, n_(6, 4))
        diente(m, V(q*.016, .588, .888), (0, 1, .05), .018, .0100, n_(6, 4)); diente(m, V(q*.040, .588, .884), (0, 1, .05), .018, .0100, n_(6, 4))
    m.en('Lengua'); pl = linea(['Mandibula', 'Lengua', 'Lengua_Punta'], [V(0, .575, .58), V(0, .578, .88)], (.05, .45, .86))
    S = [ovalo((0, y_, z), X, Y, w_, h_, n=n_(14, 7), p=2.2) for z, y_, w_, h_ in ((.590, .560, .050, .016), (.640, .570, .060, .020), (.720, .576, .064, .018), (.790, .577, .060, .015), (.840, .576, .046, .012), (.868, .575, .026, .009), (.878, .574, .004, .003))]
    with m.con(suav=.95, grupo='lengua', pliegue=80, peso=pl, par=7, col=lambda P, N: _m(_m(C['L1'], C['L0'], np.asarray(N)[:, 1]*.6 + .4), C['L1'], np.exp(-(np.asarray(P)[:, 0]/.008)**2)*.8*(np.asarray(N)[:, 1] > .2))): m.loft(S, C['L0'], 'Mojado', (True, False), jit=0)


def nariz(m, d, n_):
    """El cuero de la nariz: ancho, con dos ollares; y los bigotes."""
    m.en('Nariz'); c = V(0, .700, .905); k = 2*n_(10, 5); G = []
    for be in np.linspace(.02, 2.0, n_(9, 5)):
        fi = []
        for a in np.arange(k)*TAU/k: co, si = math.cos(a), math.sin(a); r = math.sin(be); fi.append(c + V(.056*r*co*(1 + .16*max(0, si)), .038*r*si*(1.0 if si > 0 else 1.10 - .35*co*co) + .004, .036*math.cos(be) - .010*max(0, -si)*r))
        G.append(fi)
    with m.con(suav=.95, grupo='nariz', pliegue=80, par=7, col=pin('N1', 'N0')): m.manto(G, C['N0'], mat='Mojado', fuera=lambda p: c, cerrado=True, jit=0)
    for q in (1, -1):
        with m.con(suav=.5, grupo=f'oll{q}', par=7): m.loft([ovalo(c + V(q*.026, -.003, .0275 + z), uni((1, 0, -q*.35)), uni((q*.35, 1, 0)), .0135*f, .0095*f, n=n_(10, 6), p=2) for z, f in ((-.012, 1.0), (-.002, 1.0), (.0015, .80), (-.004, .30), (-.006, .02))], C['PES']*.5, 'Mojado', (False, False), jit=0)
    m.en('Cabeza'); az = np.random.RandomState(6)
    for q in (1, -1):
        for j in range(n_(5, 3)):
            r = m.pegar(['Cabeza'], [(q*.5, .640 + .014*(j % 3), .868 - .016*j)], [(-q, 0, 0)])[0]
            if r is None: continue
            p, n = r; dr = uni(V(q*1.0, .20 - .12*j + az.uniform(-.05, .05), -.30 - .10*j)); L = .150 - .012*j; m.act = 'Nariz'
            with m.con(par=7): m.tubo([p - n*.004, p + dr*L*.35, p + dr*L*.7 + V(0, -.004, 0), p + dr*L + V(0, -.016, 0)], [.0026, .0021, .0014, .0004], C['V1']*.75, 'Tela', n=3, jit=0)
            m.act = 'Cabeza'


# ------------------------------------------------------------------ los ojos
def _casco(c, n, r, a0, a1, b0, b1, na, nb):
    s, t = marco(n, Y); return np.array([[c + r*(n*math.cos(al)*math.cos(be) + s*math.sin(al)*math.cos(be) + t*math.sin(be)) for al in np.linspace(a0, a1, nb + 1)] for be in np.linspace(b0, b1, na + 1)])
def ojos(m, d, n_):
    """Ojos color miel. El iris y la pupila los dibuja el sombreador, así se achican de rabia y se agrandan de cariño."""
    for l, q in (('R', 1), ('L', -1)):
        c, n = OJO*(q, 1, 1), OJO_N*(q, 1, 1); s, t = marco(n, Y); R = R_OJO; na = 2*n_(15, 8); m.en('Ojo_' + l); cor = lambda be, r: np.array([c + r*(n*math.cos(be) + (s*math.cos(a) + t*math.sin(a))*math.sin(be)) for a in np.arange(na)*TAU/na])
        with m.con(suav=1.0, grupo='ojo' + l, par=3, largo=lambda P, c=c, s=s: (np.asarray(P) - c) @ s/R, canta=lambda P, c=c, t=t: (np.asarray(P) - c) @ t/R): m.loft([cor(be, R) for be in np.linspace(.0, 2.0, n_(20, 8))], np.ones(3), 'Mojado', (False, False), jit=0, jit_p=0)
        m.en('Cabeza')
        for x, y, rx_, ry_ in ((.30*-q, .34, .235, .215), (-.30*-q, -.30, .100, .090)):          # los brillos se quedan quietos cuando el ojo gira
            ce = uni(n + s*x + t*y); s2, t2 = marco(ce, Y); k_ = n_(12, 8)
            with m.con(suav=0, par=7): m.loft([np.array([c + (R*1.006 + .0010*(1 - f))*uni(ce + (s2*math.cos(a)*rx_ + t2*math.sin(a)*ry_)*f) for a in np.arange(k_)*TAU/k_]) for f in (1.0, .55, .02)], (1, 1, 1), 'Brillo', (False, False), jit=0, jit_p=0)
        an = np.arange(na)*TAU/na; A = [c + R*1.02*(n*math.cos(1.22) + (s*math.cos(a) + t*math.sin(a))*math.sin(1.22)) for a in an]; ra = [.0085 + .006*max(0, math.sin(a))**1.5 for a in an]; sec = []          # el reborde
        for k in range(na): r_ = uni(A[k] - c - n*np.dot(A[k] - c, n)); sec.append([A[k] + ra[k]*(r_*math.cos(b) + n*math.sin(b)) for b in np.arange(n_(8, 5))*TAU/n_(8, 5)])
        sec.append(sec[0])
        with m.con(suav=.95, grupo='reb' + l, par=7, col=pin('PES', 'PI0')): m.manto(np.array(sec), C['PI0'], mat='Tela', fuera=lambda p, A=np.array(A): A[np.argmin(np.linalg.norm(A - p, axis=1))], cerrado=True, jit=0)
        for nom, b0, b1, r_ in (('Parpado_' + l, .0, 1.62, 1.050), ('ParpadoBajo_' + l, -2.05, .0, 1.034)):
            m.en(nom); G = _casco(c, n, R*r_, -1.50, 1.50, b0, b1, n_(12, 5), 2*n_(12, 5)); ar = nom.startswith('Parpado_')
            with m.con(suav=1.0, grupo=nom, par=7, col=pin('PES', 'PI1' if ar else 'PI0')): m.manto(G, C['PI0'], mat='Tela', fuera=lambda p, c=c: c, jit=0)
            bo = G[0] if ar else G[-1]; de = c + (bo - c)*.950
            with m.con(suav=.5, grupo=nom + 'b', par=7): m.manto([bo, de], C['PES'], mat='Mojado', fuera=lambda p, ar=ar, t=t: p + t*(1 if ar else -1), jit=0)
            nb = 2*n_(9, 5); an_ = np.linspace(-1.36, 1.36, nb + 1); sg = 1 if ar else -1; an2 = lambda al: .012 + (.090 if ar else .050)*max(0, math.cos(al*1.09))**.55; fila = lambda f: [c + R*(r_ + .010)*(n*math.cos(al)*math.cos(f*an2(al)*sg) + s*math.sin(al)*math.cos(f*an2(al)*sg) + t*math.sin(f*an2(al)*sg)) for al in an_]
            with m.con(suav=.8, grupo=nom + 'p', par=7): m.manto([fila(0), fila(.5), fila(1)], C['PES'], mat='Mojado', fuera=lambda p, c=c: c, jit=0)


def orejas(m, d, n_):
    """Chicas, redondas y gordas. A la izquierda le falta un mordisco."""
    for l, q in (('R', 1), ('L', -1)):
        b0 = np.array(H['Oreja_' + l][0]); nn = uni((q*.42, .10, .90)); up = uni(V(q*.55, 1, -.10) - nn*np.dot(V(q*.55, 1, -.10), nn)); la = np.cross(up, nn)*q; R = .080; c = b0 + up*R*.55; k = 2*n_(15 if q > 0 else 24, 8 if q > 0 else 12); m.en('Oreja_' + l)
        ro = lambda a: R*(1 - (.50*math.exp(-((a - .86)/.25)**2) - .13*math.exp(-((a - .84)/.085)**2) if q < 0 else 0)); pe = lambda a, r, z: c + (la*math.sin(a)*1.04 + up*math.cos(a))*r*ro(a)/R + nn*z
        an = np.arange(k)*TAU/k; PR = [(.0, -.030), (.022, -.028), (.044, -.018), (.058, -.001), (.067, .010), (.0755, .013), (.0805, .005), (.079, -.010), (.066, -.028), (.040, -.042), (.012, -.048), (.0, -.048)]; S = [[pe(a, max(r, .0005), z) for a in an] for r, z in PR]
        with m.con(suav=.95, grupo='ori' + l, pliegue=85, par=7, mezcla=.5, col=lambda P, N: _m(C['RO0'], C['RO1'], (np.linalg.norm(np.asarray(P, float) - c, axis=1)/R - .30)/.45)): m.manto(S[:5], C['RO0'], mat='Tela', fuera=lambda p: p - nn, cerrado=True, jit=0)
        with m.con(**{**PELO, 'grupo': 'ore' + l, 'col': tono, 'vuela': .9, 'par': -.5, **envuelto(lambda P: ((P - b0) @ up + .2, (P - b0) @ la))}): m.manto(S[4:], NEU, fuera=lambda p: c - nn*.015, cerrado=True, jit=0)
        for i, x in enumerate((-.030, .0, .028)): mecha(m, b0 + la*x + up*.004 + nn*.006, nn, uni(up + la*x*6 + nn*.25), .066*(1 - .15*abs(i - 1)), .0165, .008, 2, .92, None, alza=.10, sube=.10, nk=5 if d > .8 else 4)          # pelitos claros adentro


# ------------------------------------------------------------------ patas
def pata(m, k, l, q, d, n_):
    a, b, c, e, tr = PATAS[k]; s = np.array((q, 1, 1.0)); a, b, c, e = a*s, b*s, c*s, uni(e*s); del_ = k == 'Brazo'; n1, n2, n3, n4, n5 = (f'{x}_{l}' for x in TRAMO[k]); ini = a + (a - b)*.42 + V(-q*.03, .02, 0); fin = c + V(0, -.030, .010); Q = np.array([ini, a, a*.55 + b*.45, b, b*.45 + c*.55, c, fin]); la = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))]); la /= la[-1]
    f = linea([tr, HOM[k] + '_' + l, n1, n2, n3], Q, (la[1]*.38, la[1]*1.12, la[1]*.55 + la[3]*.45, (la[3] + la[5])/2, la[5] + .03)); P_ = lambda u: np.array([np.interp(u, la, Q[:, j]) for j in range(3)])
    us = np.linspace(0, 1, n_(24, 10)); PT = np.array([np.mean([P_(min(1, max(0, u + h))) for h in (-.05, -.025, 0, .025, .05)], 0) for u in us]); ra = lambda u: np.interp(u, [0, la[1], la[2], la[3], la[4], la[5], 1], [.134, .132, .116, .104, .096, .088, .076] if del_ else [.144, .142, .118, .094, .080, .074, .066]); S = []
    for i, u in enumerate(us): T = uni(PT[min(i + 1, len(us) - 1)] - PT[max(i - 1, 0)]); la_, ar = marco(T, (0, 0, 1)); S.append(ovalo(PT[i], la_, ar, ra(u)*.94, ra(u)*1.05, n=2*n_(8, 4), p=2.2))
    m.en(n1); ENV = envuelto(_pata(Q, q))
    with m.con(**{**PELO, **ENV, 'grupo': 'pata' + k + l, 'col': tono, 'peso': f, 'vuela': .5, 'par': -.6}): m.loft(S, NEU, jit=0)
    rh = .118 if del_ else .124; ej = marco(uni(b - a), Y)          # la bola del hombro: rellena el hueco cuando la pata se alza
    with m.con(**{**PELO, **envuelto(_bola(a, uni(b - a), rh)), 'grupo': 'hom' + k + l, 'col': tono, 'peso': solo(HOM[k] + '_' + l), 'vuela': .5, 'par': -.6}): m.loft([np.array([a + rh*(uni(b - a)*-math.cos(be) + (ej[0]*math.cos(x) + ej[1]*math.sin(x))*math.sin(be)) for x in np.arange(2*n_(8, 4))*TAU/(2*n_(8, 4))]) for be in np.linspace(.03, math.pi - .03, n_(9, 5))], NEU, jit=0)
    m.brazo = getattr(m, 'brazo', {}); m.brazo[k + l] = (f, PT, us, ra, la)
    # la zarpa: un mitón ancho con cuatro dedos y sus garras
    lt = uni(np.cross(Y, e)); L = LM[k]; an = .092 if del_ else .076; al = .064 if del_ else .054; m.en(n3); W0 = c + V(0, -.018, 0); top = lambda t: c[1] - .018 - (c[1] - .046)*min(1, max(0, t*1.1 + .05))**.8
    pz = lambda P: ([n3, n4], np.stack([1 - np.clip(((np.asarray(P, float) - c) @ e/L - .28)/.30, 0, 1), np.clip(((np.asarray(P, float) - c) @ e/L - .28)/.30, 0, 1)], 1)); zar = envuelto(lambda P: ((P - c) @ e + .2, (P - c) @ lt))
    with m.con(**{**PELO, **zar, 'grupo': 'zar' + n3, 'col': tono, 'peso': pz, 'vuela': .5, 'par': -.6}): m.loft([ovalo(V(c[0], top(t), c[2]) + e*L*t, lt, Y, an*w, al*h, al*h2, n=2*n_(9, 5), p=2.3) for t, w, h, h2 in ((-.42, .50, .50, .60), (-.32, .78, .95, .95), (-.08, .90, 1.18, 1.0), (.18, .97, 1.08, .92), (.42, 1.0, .92, .80), (.62, .96, .72, .70), (.74, .80, .45, .50))], NEU, jit=0)
    with m.con(suav=.8, grupo='alm' + n3, peso=pz, par=7, col=pin('PI0', 'PI1')): m.loft([ovalo(V(c[0], .012, c[2]) + e*L*t, lt, Y, an*w, .012*h, .010*h, n=n_(12, 7), p=2.4) for t, w, h in ((-.36, .30, .4), (-.24, .62, 1), (.20, .74, 1), (.40, .60, .9), (.50, .30, .3))], C['PI0'], 'Mojado', (True, True), jit=0)
    for j in range(4):
        x = (j - 1.5)*an*.50; o = V(c[0], 0, c[2]) + e*L*(.70 - .10*abs(j - 1.5)/1.5) + lt*x + V(0, .036 if del_ else .032, 0); dd = uni(e + lt*x*1.9); r_ = (.0290 if del_ else .0250)*(1.0 if j in (1, 2) else .93); m.en(n4)
        with m.con(**{**PELO, **zar, 'grupo': f'ded{n3}{j}', 'col': tono, 'vuela': .5, 'par': -.6}): m.loft([ovalo(o + dd*z_*L, uni(np.cross(Y, dd)), Y, r_*w, r_*w*1.08, r_*w*1.05, n=n_(12, 6), p=2.15) for z_, w in ((-.24, .70), (-.05, .98), (.08, 1.04), (.18, .92), (.25, .62), (.275, .05))], NEU*1.08, jit=0)
        m.en(n5); Lg = (.134 if del_ else .056)*(1.0 if j in (1, 2) else .86); g0 = o + dd*L*.17 + V(0, .012, 0); rg = .0178 if del_ else .0120; T_ = [(-.15, .72, 0), (0, 1.0, .000), (.22, .94, .012), (.46, .78, .012), (.70, .55, .000), (.88, .30, -.016), (1.0, .03, -.030)]; k_ = n_(9, 5)
        cen = lambda t, h: g0 + dd*Lg*t + V(0, h*(Lg/.118), 0); sec = [ovalo(cen(t, h), uni(np.cross(Y, dd)), uni(Y + dd*.25*t), rg*f*.72, rg*f*1.10, rg*f*.90, n=k_, p=2.0) for t, f, h in T_]
        with m.con(suav=.92, grupo=f'gar{n3}{j}', pliegue=80, par=4 if del_ else 7, vuela=lambda P, g0=g0, dd=dd, Lg=Lg: np.clip((np.asarray(P) - g0) @ dd/Lg, 0, 1), col=lambda P, N, g0=g0, dd=dd, Lg=Lg: _m(_m(C['G2'], C['G1'], ((np.asarray(P) - g0) @ dd)/Lg/.22), C['G0'], (((np.asarray(P) - g0) @ dd)/Lg - .22)/.55)): m.loft(sec, C['G1'], 'Marfil', (False, False), jit=0)


# ------------------------------------------------------------------ el pelaje: mechones peinados, en filas que se pisan
def mecha(m, p, n, d_, L, w, g_, tipo, rec, peso=None, alza=.13, sube=.06, cae=(0, 0, 0), nk=5, to=1.0, comba=.42, base=.55):
    p, n = np.asarray(p, float), uni(n); d_ = uni(np.asarray(d_, float) - n*np.dot(d_, n)); cae = np.asarray(cae, float); S0 = np.cross(n, d_); o1, o2 = m.az.uniform(0, 2), m.az.uniform(0, 2)
    cen = lambda u: p - n*g_*.9 + d_*L*u + n*L*(alza*2*u*(1.15 - u) + sube*u*u) + cae*L*u*u; sec = []
    for u, f in ((0, base), (.25, .95), (.52, 1.0), (.78, .66), (.94, .27), (1.0, .02)):
        T = uni(cen(u + .02) - cen(u - .02)); N_ = uni(n - T*np.dot(n, T)); S_ = np.cross(N_, T); sec.append(np.array([cen(u) + S_*w*f*math.cos(a) + N_*g_*(.45 + .55*f)*(1.0 if math.sin(a) > 0 else .45)*math.sin(a) for a in (TAU*(k + .25)/nk for k in range(nk))]))
    h = lambda P: np.clip((np.asarray(P, float) - p) @ d_/L, 0, 1); id_ = f'me{len(m.piezas[m.act]["caras"])}{m.act}'
    luz = lambda P: n + S0*np.clip((np.asarray(P, float) - p) @ S0/w, -1, 1)[:, None]*comba + d_*(.28*h(P) - .10)[:, None]
    with m.con(suav=.92, grupo=id_, pliegue=85, largo=lambda P: o1 + (np.asarray(P, float) - p) @ d_, canta=lambda P: o2 + (np.asarray(P, float) - p) @ S0*.8, vuela=rec, par=lambda P: tipo + .9*h(P), nor=(luz, 1.0), peso=peso): m.loft(sec, NEU*to, 'Piel', (False, False), jit=0, jit_p=.035)
def pelaje(m, d, n_):
    az = np.random.RandomState(12); flaco = d < .8; nk = 5 if not flaco else 4; salto = 1 if not flaco else 2; gr = 1.0 if not flaco else 1.45; J = lambda q=.12: 1 + az.uniform(-q, q)
    # el lomo
    O, D, I = [], [], []
    for i, z in enumerate(np.arange(.370, -.425, -.046*(1 if not flaco else 1.5))):
        a0 = float(np.interp(z, [-.42, -.34, -.18, .05, .25, .36], [1.75, 1.40, 1.20, 1.14, 1.22, 1.28])); yc, w, t, b = tron(z); N = max(3, int(round(2*a0*.21/(.054*gr))))
        for k in range(N + 1): a = -a0 + 2*a0*(k + (.5 if i % 2 else 0))/N; (O.append(V(0, yc, z) + V(math.sin(a), math.cos(a), 0)), D.append(-V(math.sin(a), math.cos(a), 0)), I.append((z, a, a0))) if a <= a0 + .02 else None
    for r, (z, a, a0) in zip(m.pegar(['Cuerpo'], O, D), I):
        if r is None: continue
        p, n = r; bo = max(0, abs(a)/a0 - .72)/.28; sg = 1 if a > 0 else -1; fl = uni(V(0, 0, -1) + V(sg*.25, -1, 0)*(.10 + .75*bo)*min(1, abs(a)*1.6)); m.en('Cuerpo'); L = (.158 + .034*bo)*gr*J()
        mecha(m, p, n, fl, L, (.036 + .002*bo)*gr*J(), .0125, 2, float(rec_t(p[None])[0]), fijo(PESO_T, p), alza=.10, sube=.05 + .04*bo, cae=(0, -.10*bo, 0), nk=nk, to=1.0*J(.05))
    # la nuca: mechones largos que tapan la unión con la cabeza
    pn = linea(['Pecho', 'Cuello', 'Cabeza'], [(0, 0, .20), (0, 0, .56)], (.10, .42, .78))
    for i, z in enumerate((.345, .385, .425)):
        for a in np.linspace(-1.15, 1.15, n_(9, 5)) + (.12 if i % 2 else 0): cy, w, t = float(np.interp(z, [.34, .44], [.535, .610])), float(np.interp(z, [.34, .44], [.196, .188])), float(np.interp(z, [.34, .44], [.180, .200])); p = V(w*math.sin(a), cy + t*math.cos(a), z); m.en('Cuello'); mecha(m, p, uni(V(math.sin(a)/w, math.cos(a)/t, 0)), uni(V(math.sin(a)*.20, -.10, -1)), .150*gr**.5*J(), .036*gr**.5, .0120, 2, .80, fijo(lambda P: pn(np.asarray(P, float)*(0, 0, 1)), p), alza=.08, sube=.05, nk=nk)
    # la cola: un escobillón
    for i, s in enumerate(np.linspace(.015, .330, n_(8, 5))):
        N = n_(8, 5); a_ = th(s); up = V(0, math.cos(a_), math.sin(a_)); atr = V(0, math.sin(a_), -math.cos(a_)); r = rc(s)
        for k in range(N): b = TAU*(k + (.5 if i % 2 else 0))/N; n = X*math.sin(b) + up*math.cos(b); m.en('Cuerpo'); bl = math.cos(b) > -.45; mecha(m, pc(s) + n*r*.96, n, uni(atr + n*.10), (.150 + .02*math.sin(i))*gr**.5*J(), .031*gr**.5, .012, 2 if bl else 1, float(rec_c(pc(s)[None])[0]), fijo(PESO_C, pc(s)), alza=.12, sube=.10, nk=nk)
    # la coronilla
    c0 = V(0, .700, .550); O, D, I = [], [], []
    for i, e in enumerate(np.radians(np.arange(47, 158, 13.5*(1 if not flaco else 1.5)))):
        N = max(3, int(round(2.3*.205/(.050*gr))))
        for k in range(N + 1): a = -1.15 + 2.3*(k + (.5 if i % 2 else 0))/N; dr = uni(X*math.sin(a) + (Z*math.cos(e) + Y*math.sin(e))*math.cos(a)); O.append(c0 + dr); D.append(-dr); I.append((e, a, uni(-Z*math.sin(e) + Y*math.cos(e))))
    for r, (e, a, t_) in zip(m.pegar(['Cabeza'], O, D), I):
        if r is None: continue
        p, n = r; q = float(manto_h(p[None])[0])
        if q < .006 or p[2] < .37: continue
        bo = max(0, 1 - q/.05); m.en('Cabeza'); mecha(m, p, n, uni(t_ + X*math.copysign(.32*bo + .10, a)*min(1, abs(a)*2) - Y*.25*bo), (.118 + .020*bo)*gr*J(), .032*gr*J(), .0115, 2, float(rec_h(p[None])[0]), None, alza=.12, sube=.06, nk=nk, to=J(.05))
    # el copete: una cresta que nunca se le aplasta
    for z, x, L, at in ((.700, .000, .105, .35), (.668, .016, .140, .25), (.640, -.014, .168, .30), (.606, .012, .182, .42), (.570, -.010, .172, .60), (.534, .010, .150, .80), (.500, .0, .125, 1.0), (.655, -.036, .118, .30), (.612, .038, .128, .45), (.572, -.040, .120, .60)):
        r = m.pegar(['Cabeza'], [(x, 1.4, z)], [(0, -1, 0)])[0]; m.en('Copete'); up = uni(r[1] + V(x*7, .4, -.10 - .15*at)); mecha(m, r[0] - up*.012, uni(V(0, .35, 1)), up, L*J(.05), .0300, .0190, 2, .97, None, alza=-.06, sube=-.30 - .28*at, nk=nk + 1, comba=.8, base=.80)
    # las cejas: el borde de la franja, sobre cada ojo
    for l, q in (('R', 1), ('L', -1)):
        c, n = OJO*(q, 1, 1), OJO_N*(q, 1, 1); s, t = marco(n, Y); m.en('Ceja_' + l)
        ar_ = lambda fi: (lambda b: c + uni(n*math.cos(b) + (s*q*math.sin(fi) + t*math.cos(fi))*math.sin(b))*R_OJO*1.16)(1.06 + .17*(fi + 1.0))          # fi: -1 junto al hocico, 1 afuera
        for i, fi in enumerate((-1.02, -.70, -.34, .04, .42)):
            o = ar_(fi); ta = uni(ar_(fi + .3) - o); no = uni((o - c)*.7 + n*.05); mecha(m, o - ta*.012, no, uni(ta + t*.20 + n*.16), (.104 + .010*i)*J(.05), .0300 - .0015*abs(i - 1.5), .0190, 2, .99, None, alza=.12, sube=.04 + .02*i, cae=(0, -.06, 0), nk=nk + 2, comba=.65, base=.72)
    # negros: patillas, pecho, codos, muslos, panza y puños
    for q, l in ((1, 'R'), (-1, 'L')):
        for i, (y, z, L) in enumerate(((.735, .500, .085), (.690, .515, .098), (.645, .530, .108), (.600, .545, .112), (.560, .565, .104), (.525, .600, .088), (.705, .560, .080), (.655, .585, .088), (.605, .610, .086), (.560, .635, .074))):
            r = m.pegar(['Cabeza'], [(q*.8, y, z)], [(-q, 0, 0)])[0]
            if r: m.en('Mejilla_' + l); mecha(m, r[0], r[1], uni(V(q*.10, -.35 - .3*(y < .62), -1)), L*J(), .0270*gr**.5, .0120, 1, .85, None, alza=.14, sube=.16, nk=nk)
        for i, (z, y) in enumerate([(z, y) for z in np.linspace(.28, -.32, 8) for y in (.250,)] + [(z, .305) for z in np.linspace(.24, -.28, 7)][::salto]):
            r = m.pegar(['Cuerpo'], [(q*.8, y, z)], [(-q, .12, 0)])[0]
            if r: m.en('Cuerpo'); mecha(m, r[0], r[1], uni(V(0, -.55, -1)), .098*gr**.5*J(), .0290*gr**.5, .0115, 1, .5, fijo(PESO_T, r[0]), alza=.12, sube=.10, nk=nk)
        for k, U, Ls in (('Brazo', ((.18, 2.6), (.30, 2.9), (.42, 3.1), (.52, 2.5), (.36, 2.2), (.56, 3.5)), .092), ('Muslo', ((.14, 2.7), (.26, 2.9), (.38, 3.1), (.50, 3.0), (.32, 2.3), (.20, 3.5)), .096)):
            f, PT, us, ra, la = m.brazo[k + l]; m.en(TRAMO[k][0] + '_' + l)
            for u, a in U:
                i = int(u*(len(us) - 1)); T = uni(PT[i + 1] - PT[i - 1]); fr = uni(Z - T*np.dot(Z, T)); la_ = uni(np.cross(Y, fr))*q; n = fr*math.cos(a) + la_*math.sin(a); mecha(m, PT[i] + n*ra(us[i])*.98, n, uni(T + n*.10), Ls*gr**.5*J(), .0280*gr**.5, .0115, 1, .5, fijo(f, PT[i]), alza=.12, sube=.14, nk=nk)
        for k in PATAS:          # los puños, sobre la zarpa
            c, e = PATAS[k][2]*(q, 1, 1), uni(PATAS[k][3]*(q, 1, 1)); f, PT, us, ra, la = m.brazo[k + l]; lt = uni(np.cross(Y, e)); m.en(TRAMO[k][2] + '_' + l)
            for a in np.linspace(-1.9, 1.9, n_(6, 3)): n = uni(e*math.cos(a) + lt*math.sin(a) + Y*.25); mecha(m, c + V(0, .006, 0) + n*(.070 if k == 'Brazo' else .061), n, uni(V(0, -1, 0) + n*.45), .062*J(), .0260, .0110, 1, .5, None, alza=.10, sube=.05, nk=nk)
    for i, (x, y, z) in enumerate(((0, .30, .355), (.055, .305, .350), (-.055, .305, .350), (.105, .32, .335), (-.105, .32, .335), (.03, .26, .315), (-.03, .26, .315), (.085, .27, .305), (-.085, .27, .305))):
        r = m.pegar(['Cuerpo'], [(x*2.2, y - .10, 1.2)], [(-x*1.3, .12, -1)])[0]
        if r: m.en('Cuerpo'); mecha(m, r[0], r[1], uni(V(x*1.5, -1, .25)), .100*J(), .0300, .0130, 1, .5, fijo(PESO_T, r[0]), alza=.12, sube=.12, nk=nk)


# ------------------------------------------------------------------ vendas, curita y rasguños
def vendas(m, d, n_):
    te = lambda P, N: _m(C['V2'], C['V0'], np.asarray(N)[:, 1]*.35 + .75); az = np.random.RandomState(5)
    for k, U in (('BrazoR', (.560, .628, .690, .752, .814, .872)), ('BrazoL', (.800, .858))):
        f, PT, us, ra, la = m.brazo[k]; P_ = lambda u: np.array([np.interp(u, us, PT[:, j]) for j in range(3)]); na = 2*n_(11, 6); m.en('Antebrazo_' + k[-1])
        for i, u0 in enumerate(U):
            G = []; ti = .030*(1 if i % 2 else -1)
            for du, h in ((-.034, .000), (-.032, .0085), (.030, .0105), (.033, .000)):
                fi = []
                for a in np.arange(na)*TAU/na: u = min(.985, max(.02, u0 + du + ti*math.cos(a + i))); c = P_(u); T = uni(P_(min(1, u + .03)) - P_(max(0, u - .03))); s, t = marco(T, (0, 0, 1)); r = ra(u) + h + .0016*(i % 3); fi.append(c + s*math.cos(a)*r*.94 + t*math.sin(a)*r*1.05)
                G.append(fi)
            with m.con(suav=.6, grupo=f'ven{k}{i}', pliegue=50, peso=f, par=7, col=te): m.manto(G, C['V0']*az.uniform(.90, 1.04), mat='Tela', fuera=lambda c, P_=P_, u0=u0: P_(u0), cerrado=True, jit=0)
    p = np.array(H['Venda'][0]); m.en('Venda'); T_ = [(0, 0), (.04, .012), (.085, .010), (.13, .024), (.165, .020)]; w = .019          # la punta suelta
    for cara in (1, -1): 
        with m.con(suav=.8, grupo=f'pun{cara}', par=7, col=te): m.manto([[p + V(.006 + z*.5 + cara*.0022, -y_ - (.010 if (s > 0 and y_ > .16) else 0), -.010 - y_*.45 + s*w*(1 - .2*(y_ > .1)) + z) for s in (-1, 0, 1)] for y_, z in T_], C['V0'], mat='Tela', fuera=lambda c, cara=cara: c - X*cara, jit=0)
    # la curita, en cruz, bajo el ojo derecho
    m.en('Cabeza'); r = m.pegar(['Cabeza'], [(.8, .682, .745)], [(-1, 0, -.12)])[0]
    if r:
        p0, n = r; s, t = marco(n, Y)
        for i, an in enumerate((.60, -.85)):
            a, b = s*math.cos(an) + t*math.sin(an), -s*math.sin(an) + t*math.cos(an); G = []; us, vs = np.linspace(-1, 1, n_(9, 5)), np.linspace(-1, 1, 5); O = [p0 + a*u*.050 + b*v*.0165*math.sqrt(max(.05, 1 - max(0, abs(u) - .75)**2/.0625)) + n*.2 for u in us for v in vs]; R = m.pegar(['Cabeza'], O, [-n]*len(O)); j = 0
            for u in us: fi = []; [fi.append(None) for _ in vs]; [fi.__setitem__(kk, (R[j + kk][0] if R[j + kk] else O[j + kk] - n*.2) + n*(.0050 + .0016*i + .0018*(abs(u) < .34) - .0040*(abs(vs[kk]) > .9))) for kk in range(5)]; j += 5; G.append(fi)
            with m.con(suav=.6, grupo=f'cur{i}', pliegue=50, par=7, col=lambda P, N, a=a: _m(C['CU'], C['CU1'], (np.abs((np.asarray(P) - p0) @ a) < .0185)*1.0)): m.manto(G, C['CU'], mat='Tela', fuera=lambda c: c - n, jit=0)
    for i, (dy, L) in enumerate(((0, 1.0), (-.022, 1.15), (-.044, .9))):          # tres rasguños del otro lado
        R = [x for x in m.pegar(['Cabeza'], [(-.8, .700 + dy - .030*t*L, .800 - .060*t*L - .010*i) for t in (0, .25, .5, .75, 1)], [(1, 0, -.35)]*5) if x]
        with m.con(suav=0, par=7): m.trazo([(p + n*.0015, n) for p, n in R], .0050, .0034, C['RO0'], 'Tela')


# ------------------------------------------------------------------ Bufanda, la cobra
def rb(s):
    u = s/L_B; return float(np.interp(u, [0, .02, .08, .20, .36, .60, .78, .90, 1.0], [.006, .013, .022, .032, .040, .042, .040, .036, .033]))
_arr = None
def lomo_b(s):          # hacia dónde mira el lomo de la cobra en cada parte del recorrido
    p = bu(s); yc = np.interp(min(p[2], .42), _ZC, _YC); af = uni(V(p[0], p[1] - yc - .02, 0)); u = np.clip((s - S_CUE)/(L_B - S_CUE), 0, 1); return uni(af*(1 - u)**1.5 + V(.10, .55, -.85)*min(1, u*1.8))
def peso_b(P):
    s = LIN_B.largo(P)*L_B; hc, wc = COL_B.reparte(1 - s/S_COLA); hn, wn = CUE_B.reparte((s - S_CUE)/(L_B - S_CUE)); ht, wt = PESO(P); k = lambda x: x*x*(3 - 2*x); a = k(np.clip((S_COLA + .03 - s)/.07, 0, 1)); b = k(np.clip((s - S_CUE + .03)/.08, 0, 1))
    return list(ht) + hc + hn, np.concatenate([wt*(1 - a - b)[:, None], wc*a[:, None], wn*b[:, None]], 1)
LIN_B = linea(['a', 'b'], BUF[::4], (0, 1)); COL_B = linea([f'Cobra_Cola_{i + 1}' for i in range(3)], [(0, 0, 0), (0, 0, 1)], (.16, .50, .84)); CUE_B = linea([f'Cobra_{i + 1}' for i in range(3)] + ['Cobra_Cabeza'], [(0, 0, 0), (0, 0, 1)], (.10, .42, .75, 1.02))
def bufanda(m, d, n_):
    n = 2*n_(9, 5); K = n_(110, 44); ss = np.linspace(0, L_B, K); FR = []; m.en('Cobra_1')
    for s in ss: T = uni(bu(min(L_B, s + .012)) - bu(max(0, s - .012))); a = lomo_b(s); a = uni(a - T*np.dot(a, T)); FR.append((np.cross(a, T), a))
    for _ in range(3): FR = [FR[0]] + [(None, uni(FR[i - 1][1] + 2*FR[i][1] + FR[i + 1][1])) for i in range(1, K - 1)] + [FR[-1]]
    FR = [(uni(np.cross(a, uni(bu(min(L_B, s + .012)) - bu(max(0, s - .012))))), a) for s, (_, a) in zip(ss, FR)]; B = np.array([bu(s) for s in ss]); AR = np.array([a for _, a in FR]); S = [ovalo(bu(s), la, ar, rb(s)*1.06, rb(s)*.98, n=n, p=2.1) for s, (la, ar) in zip(ss, FR)]
    def co(P, N):          # coral, con la panza crema y bandas granate; la de la garganta es más ancha
        s = LIN_B.largo(P)*L_B; I = lambda A: np.stack([np.interp(s, ss, A[:, k]) for k in range(3)], 1); h = np.einsum('ij,ij->i', np.asarray(P, float) - I(B), I(AR))/np.interp(s, ss, [rb(x) for x in ss]); q = _m(C['K1'], C['K0'], h*.7 + .3); ba = np.clip((np.cos(s*TAU/.155) - .52)/.14, 0, 1)*(s < L_B - .20) + np.exp(-((s - (L_B - .115))/.026)**4); q = _m(q, C['K2'], ba*np.clip((h + .55)/.2, 0, 1)*.92); q = _m(q, _m(C['K4'], C['K3'], np.clip(-h, 0, 1)), np.clip((-h - .30)/.16, 0, 1)); return _m(q, C['K5'], np.exp(-((s - (L_B - .115))/.020)**4)*np.clip((-h - .2)/.2, 0, 1)*.8)
    uv = envuelto(lambda P: (LIN_B.largo(P)*L_B*1.0, np.arctan2(*[np.einsum('ij,ij->i', np.asarray(P, float) - np.stack([np.interp(LIN_B.largo(P)*L_B, ss, B[:, k]) for k in range(3)], 1), np.stack([np.interp(LIN_B.largo(P)*L_B, ss, np.array([f[j] for f in FR])[:, k]) for k in range(3)], 1)) for j in (0, 1)])*.040))
    with m.con(suav=.95, grupo='cobra', pliegue=80, mezcla=.7, peso=peso_b, col=co, par=6, vuela=lambda P: LIN_B.largo(P), **uv): m.manto(S, C['K1'], fuera=lambda c: B[int(np.argmin(np.linalg.norm(B - c, axis=1)))], cerrado=True, jit=0)
    # la capucha: dos alas que se abren al costado del cuello
    la, ar = FR[-8 if d > .8 else -4]; T = uni(np.cross(la, ar)); T = T if T[1] > 0 else -T; o = bu(L_B - .060); m.en('Capucha')
    for q in (1, -1):
        def pto(u, v, cara): an = math.sin(math.pi*min(1, max(0, (u + .02)*.98)))**.75; return bu(L_B - .150 + .150*u) + la*q*(.020 + v*.050*an) + ar*(-.010*v*v*an + cara*.008*(1 - .75*v))
        us, vs = np.linspace(0, 1, n_(13, 7)), np.linspace(0, 1, n_(6, 3)); GA, GB = ([[pto(u, v, s_) for v in vs] for u in us] for s_ in (1, -1)); cc = lambda P, N: _m(_m(C['K1'], C['K0'], .5 + .5*np.asarray(N) @ ar), C['K2'], np.exp(-((np.abs((np.asarray(P, float) - o) @ la) - .044)/.012)**2)*.85); cp = lambda P, N: _m(C['K4'], C['K3'], .6 - np.asarray(N) @ ar*.4)
        uvc = dict(largo=lambda P: (np.asarray(P, float) - o) @ T, canta=lambda P: (np.asarray(P, float) - o) @ la)
        with m.con(suav=.9, grupo=f'cap{q}', pliegue=70, par=6, vuela=1.0, col=cc, **uvc): m.manto(GA, C['K1'], fuera=lambda c: c - ar, jit=0)
        with m.con(suav=.9, grupo=f'cap{q}', pliegue=70, par=6, vuela=1.0, col=cp, **uvc): m.manto(GB, C['K3'], fuera=lambda c: c + ar, jit=0); m.manto([[g[-1] for g in GA], [g[-1] for g in GB]], C['K2'], fuera=lambda c: c - la*q, jit=0)
    cabeza_b(m, d, n_)
def cabeza_b(m, d, n_):
    """Cara de «ya va a empezar otra vez»: párpados a media asta."""
    c = CAB; k = 2*n_(9, 5); ini = {h: len(m.piezas[h]['caras']) for h in ('Cobra_Cabeza', 'Cobra_Boca', 'Cobra_Lengua', 'Cobra_Parpado_R', 'Cobra_Parpado_L')}; m.en('Cobra_Cabeza'); PR = [(-.040, .026, .026, .024), (-.018, .034, .032, .026), (.012, .046, .037, .026), (.040, .050, .036, .024), (.066, .045, .030, .020), (.092, .036, .023, .016), (.112, .026, .016, .012), (.124, .014, .009, .007), (.128, .002, .002, .002)]; y0 = .010
    co = lambda P, N: _m(_m(C['K1'], C['K0'], np.asarray(N)[:, 1]*.6 + .5), C['K2'], np.exp(-(((np.abs(np.asarray(P)[:, 0] - c[0]) - .020)/.007)**2 + ((np.asarray(P)[:, 2] - c[2] - .004)/.030)**2))*(np.asarray(N)[:, 1] > .2)); uv = dict(largo=lambda P: np.asarray(P)[:, 2], canta=lambda P: np.asarray(P)[:, 0]*.9 + np.asarray(P)[:, 1]*.5)
    def arco(sg): return [[c + V(w*math.copysign(abs(math.cos(a))**.9, math.cos(a)), y0 + sg*(h if sg > 0 else b)*abs(math.sin(a))**.9, z) for a in np.linspace(0, math.pi, n_(16, 9) + 1)] for z, w, h, b in PR]
    with m.con(suav=.95, grupo='cocab', pliegue=70, par=6, vuela=1.0, col=co, **uv): m.manto(arco(1), C['K1'], fuera=lambda p: c + V(0, y0, min(p[2] - c[2], .09)), jit=0)
    with m.con(suav=.9, grupo='copal', par=7, col=liso(C['B0'])): m.manto([[c + V(x*w*.96, y0 + .001, z) for x in np.linspace(-1, 1, 5)] for z, w, h, b in PR], C['B1'], mat='Mojado', fuera=lambda p: p + Y, jit=0)
    m.en('Cobra_Boca')
    with m.con(suav=.95, grupo='coboca', pliegue=70, par=6, vuela=1.0, col=lambda P, N: _m(C['K1'], C['K3'], .3 - np.asarray(N)[:, 1]*1.2), **uv): m.manto(arco(-1), C['K3'], fuera=lambda p: c + V(0, y0, min(p[2] - c[2], .09)), jit=0)
    with m.con(suav=.9, grupo='copis', par=7, col=liso(C['B1'])): m.manto([[c + V(x*w*.96, y0 - .001, z) for x in np.linspace(-1, 1, 5)] for z, w, h, b in PR], C['B1'], mat='Mojado', fuera=lambda p: p - Y, jit=0)
    m.en('Cobra_Cabeza')
    for q in (1, -1):
        m.en('Cobra_Cabeza'); e = c + OJB*(q, 1, 1); n = OJB_N*(q, 1, 1); s, t = marco(n, Y); R = .0195; g = lambda be, r: np.array([e + r*(n*math.cos(be) + (s*math.cos(a) + t*math.sin(a))*math.sin(be)) for a in np.arange(n_(14, 8))*TAU/n_(14, 8)])
        def ojo(P, N, e=e, n=n, s=s, t=t): v = (np.asarray(P, float) - e)/R; x, y = v @ s, v @ t; r = np.hypot(x, y); q_ = _m(C['OV'], C['J2']*.6, (r - .62)/.18); return _m(q_, C['PES']*.4, np.clip((1 - np.hypot(x/.20, y/.70))/.25, 0, 1))
        with m.con(suav=1.0, grupo=f'coo{q}', par=7, col=ojo): m.loft([g(be, R) for be in np.linspace(.02, 1.75, n_(13, 7))], C['OV'], 'Mojado', (False, False), jit=0, jit_p=0)
        with m.con(suav=0, par=7): ce = uni(n + s*-q*.32 + t*.30); s2, t2 = marco(ce, Y); m.loft([np.array([e + (R*1.01 + .0006*(1 - f))*uni(ce + (s2*math.cos(a) + t2*math.sin(a))*.24*f) for a in np.arange(7)*TAU/7]) for f in (1, .02)], (1, 1, 1), 'Brillo', (False, False), jit=0, jit_p=0)
        m.en(f'Cobra_Parpado_{"R" if q > 0 else "L"}')
        with m.con(suav=.95, grupo=f'cop{q}', par=6, vuela=1.0, col=pin('K2', 'K0'), **uv): m.manto(_casco(e, uni(n + t*.10), R*1.16, -1.45, 1.45, .22, 1.75, n_(6, 3), n_(12, 6)), C['K0'], fuera=lambda p, e=e: e, jit=0)          # el párpado, siempre medio caído
        with m.con(suav=.5, grupo=f'cope{q}', par=7): m.manto([x for x in (lambda G: [G[0], e + (G[0] - e)*.86])(_casco(e, uni(n + t*.10), R*1.16, -1.45, 1.45, .22, 1.75, n_(6, 3), n_(12, 6)))], C['K5'], mat='Mojado', fuera=lambda p, t=t: p + t, jit=0)
        m.en('Cobra_Cabeza')
        with m.con(par=7): m.gema(c + V(q*.011, y0 + .012, .116), uni((q*.5, .4, 1)), .0034, .002, C['K5'], 'Mojado', n=5, jit=0); m.tubo([c + V(q*.020, y0 + .002, .092), c + V(q*.020, y0 - .010, .094), c + V(q*.018, y0 - .022, .090)], [.0042, .0030, .0006], C['D0'], 'Marfil', n=n_(6, 4), jit=0)
    m.en('Cobra_Lengua'); o = CAB + (0, .012, .085)
    with m.con(par=7): m.tubo([o, o + V(0, -.001, .030), o + V(0, -.004, .052)], [.0042, .0034, .0028], C['B1'], 'Mojado', n=5, aplana=.5, jit=0); [m.tubo([o + V(0, -.004, .050), o + V(q*.007, -.005, .064), o + V(q*.016, -.002, .078)], [.0026, .0020, .0004], C['B1'], 'Mojado', n=4, aplana=.6, jit=0) for q in (1, -1)]


    for h, i0 in ini.items():
        for f in m.piezas[h]['caras'][i0:]: f[0] = c + (f[0] - c)*EB


# ------------------------------------------------------------------ el jarro de miel
def jarro(m, d, n_):
    p = np.array(H['Jarro'][0]); m.en('Jarro'); c = p + V(.004, -.104, 0); k = 2*n_(11, 6); ej = lambda y, r: ovalo(c + Y*y, X, Z, r, r, n=k, p=2)
    def co(P, N): y = np.asarray(P)[:, 1] - c[1]; q = _m(C['J2'], C['J1'], (y + .080)/.05); q = _m(q, C['J0'], (y - .000)/.060); return _m(q, C['J3'], np.exp(-((y - .004)/.0125)**4))          # vidriado verde agua, con una franja crema
    with m.con(suav=.95, grupo='jarro', pliegue=60, par=7, col=co): m.loft([ej(y, r) for y, r in ((-.080, .002), (-.080, .044), (-.074, .052), (-.050, .068), (-.018, .076), (.014, .073), (.038, .060), (.050, .050), (.058, .050), (.064, .057), (.073, .058), (.077, .053), (.072, .046), (.050, .044))], C['J1'], 'Tela', (False, False), jit=0)
    with m.con(suav=.9, grupo='miel', par=5, vuela=.0, col=liso(C['M0'])): m.loft([ej(y, r) for y, r in ((.056, .046), (.064, .044), (.069, .030), (.071, .002))], C['M0'], 'Miel', (False, False), jit=0)
    for a, L, r in ((.55, .062, .0125), (1.25, .036, .0100), (-.10, .088, .0135), (2.6, .050, .0110), (4.0, .070, .0125), (5.2, .040, .0100)):          # chorrea por el borde
        o = lambda y, rr: c + V(math.cos(a)*rr, y, math.sin(a)*rr); R_ = lambda y: float(np.interp(y, [-.074, -.050, -.018, .014, .038, .050, .058, .064, .073, .077], [.052, .068, .076, .073, .060, .050, .050, .057, .058, .053])); ys = [.076] + list(np.linspace(.070, .070 - L, n_(7, 4))); P = [o(.074, .046)] + [o(y, R_(y) + .003) for y in ys]
        with m.con(suav=.95, grupo=f'cho{a}', pliegue=80, par=5, vuela=lambda P_: np.clip((c[1] + .076 - np.asarray(P_)[:, 1])/.09, 0, 1), col=lambda P_, N: _m(C['M1'], C['M0'], np.asarray(N)[:, 1]*.5 + .6)): m.tubo(P, [r*.7, r*.95] + [r*(.78 - .10*i/len(ys)) for i in range(len(ys) - 3)] + [r*1.05, r*.55], C['M1'], 'Miel', n=n_(8, 5), arriba=(math.cos(a), 0, math.sin(a)), jit=0)
    G = [[c + V((.050 + .0)*math.cos(b)*0 + .058*math.cos(t), .050 + .054*math.sin(t), 0) + (V(math.cos(t), math.sin(t), 0)*math.cos(b) + Z*math.sin(b))*.0055 for b in np.arange(n_(7, 4))*TAU/n_(7, 4)] for t in np.linspace(.12, math.pi - .12, n_(14, 7))]
    with m.con(suav=.9, grupo='asa', par=7, col=pin('W2', 'W0')): m.manto(G, C['W1'], mat='Tela', fuera=lambda q, B=np.array(G).mean(1): B[np.argmin(np.linalg.norm(B - q, axis=1))], cerrado=True, jit=0)          # el asa de cordel
    m.en('Palo'); q0 = np.array(H['Palo'][0]); di = uni((-.10, 1, -.42)); e1, e2 = marco(di, X)
    with m.con(suav=.9, grupo='palo', par=7, col=pin('W1', 'W0')): m.tubo([q0 - di*.02, q0 + di*.06, q0 + di*.135], [.0066, .0062, .0070], C['W0'], 'Tela', n=n_(8, 5), jit=0); m.gema(q0 + di*.140, di, .0110, .009, C['W0'], 'Tela', n=n_(8, 6), jit=0)


if __name__ == '__main__':
    import time
    t = time.time(); m = construir(float(sys.argv[2]) if len(sys.argv) > 2 else 1.0); m.clip('quieto', 1.0, lambda t: {**parpados('R', 1, 1, .10), **parpados('L', 1, 1, .10)}, 4); print(m.escribir_suave(sys.argv[1] if len(sys.argv) > 1 else '/tmp/zarpa/reposo.glb'), round(time.time() - t, 1), 's')
