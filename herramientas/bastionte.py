"""Bastionte, el rinoceronte bastión: mascota protectora (V4).

Quién es: un rinoceronte chico que se cree una fortaleza, y lo es. Lleva encima lo que tiene un bastión de verdad: muros, una torre con su vigía (un
picabuey, el pajarito que en la vida real acompaña a los rinocerontes) y la llave de la casa colgada al cuello, porque se la confiaron. Cada veta de
oro de sus piedras es una grieta: un golpe que recibió por su dueño, reparado con oro como se reparan las tazas buenas. No las esconde. Cuando protege,
el oro se enciende.

Es el esqueleto de Bastionte V3 (los mismos nombres, los mismos padres y los mismos ejes), con hueso nuevo donde hacía falta para que esté vivo: pecho,
grupa y panza que respiran, párpados, cejas de piedra, orejas en dos tramos, cada losa suelta, la llave, la torre, el pajarito y la bandera.

Ejes: y arriba, +z adelante; R = +x. Uso: python3 herramientas/bastionte.py salida.glb
"""
import math, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from prismas import *
from piel_suave import Suave, cadena, linea

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); TAU = 2*math.pi
X, Y, Z = V(1, 0, 0), V(0, 1, 0), V(0, 0, 1)

# ------------------------------------------------------------------ colores
C = {k: rgb(v) for k, v in dict(
    S0='#8c80b0', S1='#6a5f92', S2='#4d4472', S3='#362e55',                 # piel: lomo, costado, sombra, pliegue
    V0='#c4b4d2', V1='#9f8eba', H0='#9889b4', H1='#b98aac', R='#d987a8',     # panza, hocico, labio, rubor
    P0='#ded6ec', P1='#c0b5d8', P2='#a094bf', P3='#7f73a1', P4='#5c5180',     # piedra: canto iluminado, cara, costado, sombra, junta
    PA='#b9c0de', PB='#cdb5d2',                                             # piedra: vetas azulada y rosada
    M0='#a9cf74', M1='#6fa352', M2='#466f3c',                               # musgo
    F0='#fff3f7', F1='#ff9fc0', F2='#ffd860',                               # flor
    O0='#ffe8a6', O1='#f7bd4a', O2='#cc8526', O3='#7d480f', OG='#ffd463',                 # oro
    C0='#fff6dc', C1='#ecd9b0', C2='#c6a877', C3='#8d6c4b',                 # marfil
    E0='#170b06', E1='#5a2606', E2='#f08a12', E3='#ffd75a',                 # ojo
    B0='#e0708c', B1='#b2456a', B2='#7c264e', L0='#ff93a2', L1='#e26079',   # boca y lengua
    OR0='#f0a3bb', OR1='#b9648a',                                           # oreja por dentro
    Q0='#8a5a34', Q1='#5b3820',                                             # cordón
    G0='#3a3059', G1='#6a5a96',                                             # mecha de la cola
    A0='#38c5bb', A1='#1e8f98', A2='#12606f', A3='#fff2d4', A4='#ff7440', A5='#ffc27a',   # el vigía
    N0='#e9cf8d', N1='#b98f4c', T0='#d8385a', T1='#8f1f43', PES='#2b1b3d').items()}
TINTA = (.56, .56, .56)          # el sol del juego dobla lo que ilumina

# ------------------------------------------------------------------ esqueleto
ESC, BAJA = .45440801978111267, -.011
def W3(x, y, z): return (-ESC*z, ESC*y + BAJA, ESC*x)          # del V3 (x adelante, sin escala) al mundo
OJO = np.array((.214, .742, .672)); OJO_N = uni((.70, .15, .70)); R_OJO = .092
H = {}
H['Rig_Torso'] = (W3(0, 1.25, 0), None)
H['Pecho'] = ((0, .600, .120), 'Rig_Torso'); H['Grupa'] = ((0, .600, -.220), 'Rig_Torso'); H['Panza'] = ((0, .420, -.060), 'Rig_Torso')
H['Rig_Cuello'] = (W3(.62, 1.29, 0), 'Rig_Torso'); H['Rig_Cabeza'] = (W3(.91, 1.40, 0), 'Rig_Cuello')
H['Rig_Mandibula'] = ((0, .560, .590), 'Rig_Cabeza'); H['Lengua'] = ((0, .520, .690), 'Rig_Mandibula'); H['Lengua_Punta'] = ((0, .522, .800), 'Lengua'); H['Nariz'] = ((0, .640, .840), 'Rig_Cabeza'); H['Cuerno'] = ((0, .770, .790), 'Rig_Cabeza')
OREJA = {'base': (.196, .868, .462), 'medio': (.262, .990, .438), 'punta': (.300, 1.100, .446)}
for l, q, v in (('R', 1, '1'), ('L', -1, '-1')):
    m = np.array((q, 1, 1.0)); H['Rig_Oreja_' + v] = (tuple(m*OREJA['base']), 'Rig_Cabeza'); H['Oreja_Punta_' + l] = (tuple(m*OREJA['medio']), 'Rig_Oreja_' + v)
    H['Rig_Parpadeo_' + v] = (tuple(OJO*m), 'Rig_Cabeza'); H['Parpado_' + l] = (tuple(OJO*m), 'Rig_Cabeza'); H['ParpadoBajo_' + l] = (tuple(OJO*m), 'Rig_Cabeza'); H['Ceja_' + l] = ((q*.175, .845, .668), 'Rig_Cabeza')
H['Rig_Cola'] = (W3(-1.42, 1.17, 0), 'Rig_Torso'); H['Rig_Cola_Punta'] = (W3(-1.67, .90, 0), 'Rig_Cola'); H['Cola_Mecha'] = ((0, .318, -.792), 'Rig_Cola_Punta')
PATAS = {'FL': (-1, 1), 'FR': (1, 1), 'RL': (-1, -1), 'RR': (1, -1)}          # (lado, adelante)
_P = {1: ((.41, 1.29, .554), (.50, .70, .59), (.68, .21, .59)), -1: ((-.92, 1.34, .466), (-1.22, .76, .53), (-.99, .21, .53))}
for k, (q, ad) in PATAS.items():
    a, b, c = (np.array(W3(x, y, -q*z)) for x, y, z in _P[ad]); H[f'Rig_{k}_Muslo'] = (tuple(a), 'Rig_Torso'); H[f'Rig_{k}_Pierna'] = (tuple(b), f'Rig_{k}_Muslo'); H[f'Rig_{k}_Pie'] = (tuple(c), f'Rig_{k}_Pierna')
H['Llave'] = ((0, .352, .420), 'Rig_Cuello')

# ------------------------------------------------------------------ perfiles del cuerpo
CUERPO = [(.530, .200, .205, .215, .628), (.470, .243, .246, .252, .622), (.400, .286, .290, .284, .616), (.330, .326, .336, .312, .610), (.250, .362, .376, .336, .605), (.160, .388, .401, .352, .602), (.060, .402, .412, .361, .600), (-.050, .410, .416, .366, .598),
          (-.160, .410, .412, .366, .598), (-.270, .402, .400, .358, .600), (-.370, .385, .378, .341, .604), (-.460, .350, .342, .311, .608), (-.540, .292, .285, .262, .612), (-.600, .215, .212, .200, .612), (-.645, .125, .125, .122, .608), (-.668, .026, .026, .026, .605), (-.671, .0008, .0008, .0008, .605)]
_CZ = [c[0] for c in CUERPO][::-1]
def cue(z): return tuple(float(np.interp(z, _CZ, [c[k] for c in CUERPO][::-1])) for k in (1, 2, 3, 4))          # ancho, arriba, abajo, centro
def _c(z, *k): return curva(sorted(k), z)
Z0C, Z1C, ZB = .400, .952, .640          # dónde empieza la cabeza, la punta del hocico y la comisura
def cab(z):
    """Cabeza en z: medio ancho, y de arriba, y de la boca, y de abajo."""
    f = max(0.0, (z - .855)/(Z1C - .855)); r = max(0, 1 - f**2.3)**(1/2.1)
    w = _c(min(z, .855), (.36, .235), (.44, .268), (.52, .288), (.60, .288), (.67, .266), (.74, .238), (.80, .226), (.855, .222))*r
    yb = .548 + .062*min(1, max(0, (.93 - z)/.30))**1.4; ys = _c(min(z, .87), (.36, .870), (.44, .902), (.52, .916), (.60, .898), (.67, .850), (.74, .796), (.80, .768), (.87, .752))
    g = max(0.0, (z - .87)/(Z1C - .87)); ys = yb + (ys - yb)*max(0, 1 - g**2.5)**(1/2.1)
    yi = _c(min(z, .82), (.36, .372), (.44, .378), (.52, .392), (.60, .408), (.70, .424), (.82, .444)); h = max(0.0, (z - .82)/(Z1C - .012 - .82)); yi = yb - (yb - yi)*max(0, 1 - min(1, h)**2.3)**(1/2.0); return w, ys, yb, yi

ESPALDA = ['Grupa', 'Rig_Torso', 'Pecho', 'Rig_Cuello', 'Rig_Cabeza']
_cad = cadena(ESPALDA, (-.36, -.06, .17, .335, .47), sube=True)
def PESO(P):
    """La piel del cuerpo: cada hueso en su tramo, y la panza cuelga del suyo."""
    P = np.asarray(P, float); h, W = _cad(P); b = np.exp(-(((P[:, 1] - .235)/.17)**2 + ((P[:, 2] + .07)/.27)**2 + (P[:, 0]/.34)**2))*.85; W = W*(1 - b[:, None]); return [*h, 'Panza'], np.concatenate([W, b[:, None]], 1)
def largo(P): return np.clip((.96 - np.asarray(P)[:, 2])/1.78, 0, 1)          # 0 en la nariz, 1 en la cola
def _m(a, b, t): t = np.clip(t, 0, 1)[:, None]; return a*(1 - t) + b*t
def ruido(P, esc, sem=0):
    """Manchas suaves de -1 a 1: azar en una grilla, mezclado entre esquinas."""
    Q = np.asarray(P, float)*esc + 100.0; I = np.floor(Q).astype(np.int64); F = Q - I; F = F*F*(3 - 2*F); out = np.zeros(len(Q))
    for dx in (0, 1):
        for dy in (0, 1):
            for dz in (0, 1):
                h = ((I[:, 0] + dx)*374761393 + (I[:, 1] + dy)*668265263 + (I[:, 2] + dz)*2147483647 + sem*1274126177) & 0xffffffff; h = ((h ^ (h >> 13))*1274126177) & 0xffffffff; v = ((h ^ (h >> 16)) & 0xffff)/32767.5 - 1; out += v*(F[:, 0] if dx else 1 - F[:, 0])*(F[:, 1] if dy else 1 - F[:, 1])*(F[:, 2] if dz else 1 - F[:, 2])
    return out
PLIEGUES = [(.318, .020, 1.0), (.262, .013, .55), (-.470, .018, .8)]          # surcos de rinoceronte: z, ancho, hondo
def pinta(P, N):
    P, N = np.asarray(P, float), np.asarray(N, float); arr = N[:, 1]*.5 + .5; q = _m(C['S2'], C['S1'], (arr - .20)/.32); q = _m(q, C['S0'], (arr - .56)/.38)
    ba = np.clip((.47 - P[:, 1])/.20, 0, 1)*np.clip((.56 - arr)/.26, 0, 1)*np.clip((.62 - np.abs(P[:, 2] + .05))/.12, 0, 1); q = _m(q, C['V1'], ba*1.15); q = _m(q, C['V0'], (ba - .55)*1.3)
    z = P[:, 2]; ho = np.clip((z - .70)/.20, 0, 1); q = _m(q, C['H0'], ho*.75); la = np.exp(-(((P[:, 1] - .548)/.050)**2))*np.clip((z - .68)/.16, 0, 1); q = _m(q, C['H1'], la*.60)
    ch = np.exp(-(((np.abs(P[:, 0]) - .262)/.060)**2 + ((P[:, 1] - .628)/.040)**2 + ((z - .735)/.060)**2)); q = _m(q, C['R'], ch*.85)
    for zp, an, ho_ in PLIEGUES: q = _m(q, C['S3'], np.exp(-((z - zp)/(an*1.1))**2)*.55*ho_*np.clip((P[:, 1] - .30)/.2, 0, 1)*(np.abs(P[:, 0]) > .04))
    q = _m(q, C['S2'], np.clip(ruido(P, 7.5, 3) - .25, 0, 1)*.42*(1 - ho*.7)); return q*(1 + .075*ruido(P, 16, 1) + .045*ruido(P, 41, 2))[:, None]


# ------------------------------------------------------------------ losas: piedra hexagonal con marco de oro y grietas reparadas
# nombre: (ángulo desde la horizontal, z, radio, de qué hueso cuelga, a qué se engancha)
LOSAS = {'Lomo_1': (90, .190, .160, 'Pecho'), 'Lomo_2': (90, -.100, .176, 'Rig_Torso'), 'Lomo_3': (90, -.388, .160, 'Grupa')}
for l, q in (('R', 1), ('L', -1)):
    ad, at = ('FR', 'RR') if q > 0 else ('FL', 'RL'); LOSAS.update({f'Alta_1_{l}': (50, .046, .150, 'Pecho'), f'Alta_2_{l}': (50, -.246, .150, 'Grupa'), f'Hombro_{l}': (10, .188, .158, 'Pecho'), f'Flanco_{l}': (12, -.100, .146, 'Rig_Torso'), f'Cadera_{l}': (12, -.390, .152, 'Grupa'), f'Nuca_{l}': (52, .328, .088, 'Rig_Cuello'), f'Rabo_{l}': (42, -.545, .098, 'Grupa')})
LOSAS['Rabo_C'] = (None, -.628, .104, 'Grupa')          # la de arriba de la cola mira hacia atrás
def centro_losa(n):
    an, z, r, _ = LOSAS[n]
    if an is None: return V(0, .762, z), uni((0, .58, -.82))
    q = -1 if n.endswith('_L') else 1; w, t, b, yc = cue(z); a = math.radians(an); d = np.array((math.cos(a)*q, math.sin(a), 0.0)); k = 1/((abs(d[0])/w)**2.25 + (abs(d[1])/(t if d[1] > 0 else b))**2.25)**(1/2.25)
    p = V(0, yc, z) + d*k; e = .03; f = lambda z_: cue(z_); dz = (f(z + e)[1] - f(z - e)[1])/(2*e)*abs(d[1]) + (f(z + e)[0] - f(z - e)[0])/(2*e)*abs(d[0]); g = np.array((np.sign(d[0])*(abs(d[0])*k/w)**1.25/w, np.sign(d[1])*(abs(d[1])*k/t)**1.25/t, 0)); nn = uni(uni(g) - Z*dz); return p, nn
for n in LOSAS: H['Placa_' + n] = (tuple(centro_losa(n)[0]), LOSAS[n][3])
_t2 = centro_losa('Lomo_2')[0]; TORRE = _t2 + V(0, .080, 0)
H['Torre'] = (tuple(TORRE), 'Placa_Lomo_2'); H['Vigia'] = (tuple(TORRE + V(0, .062, 0)), 'Torre'); H['Vigia_Cabeza'] = (tuple(TORRE + V(0, .128, .012)), 'Vigia'); H['Vigia_Cola'] = (tuple(TORRE + V(0, .082, -.056)), 'Vigia')
for l, q in (('R', 1), ('L', -1)): H['Vigia_Ala_' + l] = (tuple(TORRE + V(q*.050, .108, .004)), 'Vigia')
H['Bandera'] = (tuple(TORRE + V(0, .030, -.088)), 'Torre'); H['Bandera_Tela'] = (tuple(TORRE + V(0, .300, -.088)), 'Bandera')

def piedra(az, base=None):
    """Color de una cara de piedra: más clara arriba, con vetas azuladas o rosadas y alguna mancha."""
    veta = C['PA'] if az.uniform() < .5 else C['PB']; tv = az.uniform(.10, .34)
    def f(u, k, c, n): a = n[1]*.5 + .5; q = mz(C['P3'], C['P2'], min(1, a/.45)); q = mz(q, C['P1'], min(1, max(0, (a - .40)/.35))); q = mz(q, C['P0'], min(1, max(0, (a - .74)/.26))*.8); q = mz(q, veta, tv); return q*(1 + az.uniform(-.075, .075))
    return f

def trozos(P):
    """Triángulos de Delaunay de unos pocos puntos del plano (para que la piedra quede tallada en caras de cualquier forma)."""
    P = np.asarray(P, float); n = len(P); Q = np.concatenate([P, [(-60, -50), (60, -50), (0, 80)]]); T = [(n, n + 1, n + 2)]
    def cir(t):
        a, b, c = Q[t[0]], Q[t[1]], Q[t[2]]; d = 2*(a[0]*(b[1] - c[1]) + b[0]*(c[1] - a[1]) + c[0]*(a[1] - b[1])); d = d if abs(d) > 1e-12 else 1e-12; A, B, G = a @ a, b @ b, c @ c
        o = np.array(((A*(b[1] - c[1]) + B*(c[1] - a[1]) + G*(a[1] - b[1]))/d, (A*(c[0] - b[0]) + B*(a[0] - c[0]) + G*(b[0] - a[0]))/d)); return o, float((a - o) @ (a - o))
    K = {T[0]: cir(T[0])}
    for i in range(n):
        ma = [t for t in T if (Q[i] - K[t][0]) @ (Q[i] - K[t][0]) < K[t][1]*(1 + 1e-9)]; bo = {}
        for t in ma:
            for e in ((t[0], t[1]), (t[1], t[2]), (t[2], t[0])): k = tuple(sorted(e)); bo[k] = None if k in bo else e
        T = [t for t in T if t not in ma]
        for e in bo.values():
            if e: t = (e[0], e[1], i); T.append(t); K[t] = cir(t)
    return [t for t in T if max(t) < n]

def losa(m, hueso, c, n, u, r, sobre, sem, n_, d=1.0, alto=1.0, k_oro=1.0, lados=6, estira=(1, 1), fase=30.0, grietas=2, muesca=True, largo_=None, plana=0.0):
    """c, n: centro y hacia dónde mira. u: el eje de los lados planos. sobre: en qué piezas se apoya. plana: radio de una cara lisa en el medio, para
    poner algo encima. Devuelve (altura de arriba, marco)."""
    az = np.random.RandomState(sem); n = uni(n); u = uni(np.asarray(u, float) - n*np.dot(u, n)); v = np.cross(n, u); ns = 3 if d > .8 else 1; esq = []
    for i in range(lados): a = math.radians(fase + 360*i/lados + az.uniform(-3.5, 3.5)); esq.append(np.array((math.cos(a)*estira[0], math.sin(a)*estira[1]))*r*az.uniform(.94, 1.05))
    if muesca and az.uniform() < .55: i = az.randint(lados); esq[i] = esq[i]*.86
    bor = np.array([mz(esq[i], esq[(i + 1) % lados], j/ns) for i in range(lados) for j in range(ns)]); N = len(bor); hs = r/.16*alto
    ani = [(1.045, -.034, 'o'), (1.03, .012, 'o'), (.990, .031, 'o'), (.905, .035, 'o'), (.880, .017, 'j'), (.852, .036, 'p'), (.765, .066, 'p')]
    if d < .8: ani = [ani[0], ani[2], ani[3], ani[5], ani[6]]
    # lo de adentro: una meseta corrida del centro y unas caras más bajas alrededor
    if plana: den = [np.array((math.cos(a), math.sin(a)))*plana*r for a in np.arange(6)*TAU/6 + .5]; hd = [.080]*6
    else:
        ce = az.uniform(-.13, .13, 2)*r; k = az.randint(4, 6) if d > .8 else 3; a0 = az.uniform(0, TAU); den = [ce + np.array((math.cos(a), math.sin(a)))*r*az.uniform(.26, .40) for a in a0 + np.arange(k)*TAU/k]; hm = .083; ta = az.uniform(-.045, .045, 2); hd = [hm + float(ta @ q)/r*.5 for q in den]
        if d > .8:
            for a in a0 + .6 + np.arange(5)*TAU/5: q = np.array((math.cos(a + az.uniform(-.2, .2)), math.sin(a + az.uniform(-.2, .2))))*r*az.uniform(.53, .63); den.append(q); hd.append(.0735 + az.uniform(-.005, .005))
    pu = [(b*f, h, t) for f, h, t in ani for b in bor] + [(q, h, 'p') for q, h in zip(den, hd)]; O = [c + u*q[0] + v*q[1] + n*.34 for q, _, _ in pu]; R_ = m.pegar(sobre, O, [-n]*len(O), 1.2); W = []
    for (q, h, t), o, e in zip(pu, O, R_):
        f = np.linalg.norm(q)/r; b = np.dot(e[0] - c, n) if e else -9; b = max(b, -.55*r) if e else -.35*r*f*f; j = az.uniform(-1, 1)*(.0040 if t == 'p' and not plana else .0010); W.append(o - n*np.dot(o - c, n) + n*(b*(1.0 if t != 'p' else .55 + .45*min(1, f/.85)) + (h + j)*hs))
    G = [W[i*N:(i + 1)*N] for i in range(len(ani))]; Wd = W[len(ani)*N:]
    if plana: hm_ = max(np.dot(w - c, n) for w in Wd); Wd = [w + n*(hm_ - np.dot(w - c, n)) for w in Wd]
    m.en(hueso); dentro = c - n*.4; lg = largo_ if largo_ is not None else largo; cor = max(i for i, a in enumerate(ani) if a[2] == 'o')
    with m.con(suav=.45, grupo=f'marco{sem}', pliegue=50, col=lambda P, N_: _m(_m(C['O2'], C['O1'], np.asarray(N_)[:, 1]*.5 + .80), C['O0'], (np.asarray(N_) @ n - .80)/.2), canta=.62*k_oro, par=2, largo=lg): m.manto(G[:cor + 1], C['O1'], 'Oro', fuera=lambda q: dentro, cerrado=True, jit=.02)
    with m.con(largo=lg, par=2, canta=.0):
        pi = piedra(az); i0 = cor
        if d > .8: m.manto(G[cor:cor + 3], C['P4'], 'Piedra', fuera=lambda q: dentro, cerrado=True, jit=.03); i0 = cor + 2
        m.manto(G[i0:], lambda a, k, p, nn: pi(a, k, p, nn)*1.06, 'Piedra', fuera=lambda q: dentro, cerrado=True, jit=.0); P2 = [b*ani[-1][0] for b in bor] + den; W3_ = list(G[-1]) + list(Wd)
        for t in trozos(P2):
            p = np.array([W3_[i] for i in t]); nn = np.cross(p[1] - p[0], p[2] - p[0]); l = np.linalg.norm(nn)
            if l < 1e-9: continue
            nn = nn/l
            if np.dot(nn, n) < 0: p = p[::-1]; nn = -nn
            m.cara(p, nn, np.clip(pi(0, 0, p.mean(0), nn), 0, 1), 'Piedra')
    # grietas reparadas con oro: nacen en el marco y se meten a la piedra, con alguna rama
    if d > .5:
        for g in range(grietas):
            a = az.uniform(0, TAU); p = np.array((math.cos(a), math.sin(a)))*.88; di = -p*.6 + az.uniform(-.5, .5, 2); T_ = [p.copy()]; ram = []
            for s in range(az.randint(5, 8)):
                di = di/np.linalg.norm(di) + az.uniform(-.80, .80, 2); p = p + di/np.linalg.norm(di)*az.uniform(.14, .24)
                if np.linalg.norm(p) > .85: break
                T_.append(p.copy())
                if s in (1, 3) and az.uniform() < .70: q = di/np.linalg.norm(di); q = np.array((-q[1], q[0]))*(1 if az.uniform() < .5 else -1) + q*.6; ram.append([p.copy(), p + q*az.uniform(.12, .20), p + q*.32 + az.uniform(-.06, .06, 2)])
            for L_, an in [(T_, .0092)] + [(x, .0060) for x in ram]:
                pts = []
                for a_, b_ in zip(L_, L_[1:]): pts += [mz(a_, b_, t) for t in np.linspace(0, 1, 7)[:-1]]
                pts.append(L_[-1]); pts = [q for q in pts if np.linalg.norm(q) < .90]
                if len(pts) < 3: continue
                e = m.pegar([hueso], [c + (u*q[0]*estira[0] + v*q[1]*estira[1])*r + n*.30 for q in pts], [-n]*len(pts), 1.0)
                e = [(x[0], uni(x[1] + n*1.5)) for x in e if x]
                with m.con(suav=.3, grupo=f'g{sem}{g}{an}{len(pts)}', col=lambda P, N_: np.repeat(C['OG'][None], len(P), 0), canta=1.0*k_oro, par=1, largo=lg): m.trazo(e, an*(r/.16)**.5, .0075*(r/.16)**.3, C['O0'], 'Oro', perfil=lambda q: .40 + .60*math.sin(math.pi*min(1, .22 + .75*q)))
    return max(float(np.dot(w - c, n)) for w in W3_), u, v


# ------------------------------------------------------------------ piezas
def construir(d=1.0, hornear=True, pajaro=True):
    """d: cuánto detalle (1 = el modelo entero; .45 = el liviano para celulares viejos)."""
    m = Suave('Bastionte', 23); m.jit, m.jit_p = .014, .012; n_ = lambda k, mi=3: max(mi, int(round(k*d)))
    m.material('Piel', TINTA); m.material('Mojado', (.62, .62, .62), alfa=.9); m.material('Oro', (.60, .60, .60), met=.6, alfa=.8); m.material('Piedra', (.52, .52, .52), alfa=.7)
    m.material('Mate', (.54, .54, .54), alfa=.6); m.material('Brillo', emis=(1, 1, 1), fuerza=1.15)
    for n, (p, pa) in H.items(): m.pieza(n, p, pa)
    cuerpo(m, d, n_); cabeza(m, d, n_)
    for k in PATAS: pata(m, k, d, n_)
    cola(m, d, n_); losas(m, d, n_); ojos(m, d, n_); boca(m, d, n_); cuerno(m, d, n_)
    for l, q in (('R', 1), ('L', -1)): oreja(m, l, q, d, n_)
    torre(m, d, n_); vigia(m, d, n_); llave(m, d, n_); jardin(m, d, n_); arrugas(m, d, n_)
    if hornear:          # párpados y cejas quedan sin sombra propia: en reposo están medio metidos en la cabeza, y al moverse mostrarían una mancha
        par = [(f, np.array(f[2])) for n in H if n.startswith(('Parpado', 'Ceja')) for f in m.piezas[n]['caras']]
        m.hornear_luz(sin_mats=('Brillo',), dist=.30, minimo=.46, gama=.95, tinte=(.96, .90, 1.0), suelo=-9.0)
        for f, c in par: f[2] = c*.96
    return m


def cuerpo(m, d, n_):
    n = 2*n_(15, 7); m.en('Rig_Torso'); piel = dict(suav=.86, grupo='piel', pliegue=62, col=pinta, mezcla=.85, largo=largo, peso=PESO); zz = []; z = .530
    while z > -.60: zz.append(z); z -= .030/max(.45, d)
    zz += [-.600, -.632, -.654, -.668, -.671]
    if d > .8: zz = [z for z in zz if min(abs(z - p[0]) for p in PLIEGUES) > .016] + [p[0] + e for p in PLIEGUES for e in (-.014, -.005, .005, .014)]
    zz = sorted(set(zz), reverse=True); S = []
    for z in zz:
        w, t, b, yc = cue(z); q = ovalo((0, yc, z), X, Y, w, t, b, n=n, p=2.25); h = sum(ho*.062*math.exp(-((z - zp)/(an*.62))**2) for zp, an, ho in PLIEGUES); c = V(0, yc, z); f = np.clip((q[:, 1] - .30)/.18, 0, 1); q = c + (q - c)*(1 - h*f)[:, None]; q[:, 2] -= .034*np.exp(-(((np.abs(q[:, 0]) - .165)/.10)**2 + ((q[:, 1] - .50)/.14)**2))*np.clip((-z - .44)/.16, 0, 1); q[:, 2] += .030*np.exp(-((q[:, 0]/.035)**2 + ((q[:, 1] - .43)/.10)**2))*np.clip((-z - .50)/.12, 0, 1); S.append(q)
    with m.con(**piel): m.manto(S, C['S1'], fuera=lambda c: (0, cue(c[2])[3], min(.45, max(-.55, c[2]))), cerrado=True)


def _arcos(z, ns, ni):
    """Media vuelta de arriba (de la comisura derecha a la izquierda) y la de abajo para una rebanada de la cabeza."""
    w0, ys, yb, yi = cab(z); h = suave((z - .70)/.18); px, py = 2.3 + .45*h, 2.10 + .45*h; sup, inf = [], []
    for k in range(ns + 1):
        a = math.pi*k/ns; c, s = math.cos(a), math.sin(a); x = math.copysign(abs(c)**(2/px), c); y = abs(s)**(2/py); mej = 1 + .060*math.sin(min(math.pi, 2*min(a, math.pi - a)))*(1 - .5*h); sup.append((w0*x*mej, yb + (ys - yb)*y, z))
    for k in range(ni + 1):
        a = math.pi + math.pi*k/ni; c, s = math.cos(a), math.sin(a); x = math.copysign(abs(c)**(2/2.5), c); y = abs(s)**(2/2.1); inf.append((w0*x*.985, yb - (yb - yi)*y, z))
    return np.array(sup), np.array(inf)

def peso_quijada(P):
    """El cuero de abajo de la boca se estira entre la cabeza y la mandíbula."""
    z = np.asarray(P, float)[:, 2]; ma = np.clip((z - (ZB - .11))/.15, 0, 1); ma = ma*ma*(3 - 2*ma); return ['Rig_Cabeza', 'Rig_Mandibula'], np.stack([1 - ma, ma], 1)
def cabeza(m, d, n_):
    ns, ni = 2*n_(14, 6), 2*n_(8, 4); at = list(np.linspace(.36, ZB, n_(8, 4) + 1)); u = np.linspace(0, 1, n_(14, 6) + 1)[1:]; Zs = at + list(ZB + (Z1C - ZB)*np.sin(u*math.pi/2)**.94); S = [_arcos(z, ns, ni) for z in Zs]
    piel = dict(suav=.86, grupo='cab', pliegue=62, col=pinta, mezcla=.85, largo=largo); cen = lambda c: (0, .60, min(c[2], .78)); m.en('Rig_Cabeza')
    with m.con(**piel): m.manto([s[0] for s in S], C['S1'], fuera=cen)
    pq = peso_quijada
    with m.con(**{**piel, 'peso': pq}): m.manto([s[1] for s in S], C['V1'], fuera=cen)
    # labios hacia adentro y la línea de la boca, que sube en las puntas
    F = [s for z, s in zip(Zs, S) if z >= ZB - 1e-6]
    for lado in (0, 1):
        ex = lambda s, k: s[lado][0 if (k == 0) == (lado == 0) else -1]; borde = np.array([ex(s, 0) for s in F] + [ex(s, 1) for s in F[::-1][1:]]); den = borde*(.93, 1, 1) + (0, .016 if lado == 0 else -.013, -.016); den[:, 2] = np.maximum(den[:, 2], ZB - .02)
        with m.con(suav=.6, grupo='labio' + str(lado), peso=pq if lado else None): m.manto([borde, den], C['B1'], fuera=lambda c, q=lado: (0, c[1] + (.3 if q == 0 else -.3), .7), jit=0)
    up = np.array([s_[0][0] for s_ in F]); Q = [p*(-1, 1, 1) for p in up] + [p for p in up[::-1][1:]]; L_ = []
    for k, p in enumerate(Q): t = uni(Q[min(k + 1, len(Q) - 1)] - Q[max(k - 1, 0)]); nn = uni(np.cross(t, (0, 1, 0))); nn = nn if np.dot(nn, p - V(0, p[1], .55)) > 0 else -nn; L_.append((p + nn*.0015 + V(0, .001, 0), nn))
    lin = mz(C['S3'], C['B2'], .35); m.en('Rig_Cabeza')
    with m.con(suav=0): m.trazo(L_, .0070, .0040, lin, 'Piel', perfil=lambda u: .35 + .65*min(1, 5.5*min(u, 1 - u))**.7)
    for q in (1, -1):          # la comisura: una sonrisa chica que no se le borra
        e = L_[-1] if q > 0 else L_[0]; r = m.pegar(['Rig_Cabeza'], [e[0] + V(q*(.30 + .004*t), .030*t - .010*t*t, -.030*t) for t in (0, .35, .7, 1.0)], [(-q, 0, 0)]*4); r = [x for x in r if x]
        with m.con(suav=0): m.trazo([(p_ + n2*.001, n2) for p_, n2 in r], .0066, .0036, lin, 'Piel', perfil=lambda u: 1.0 - .7*u)
    # narices: el borde de cada ollar nace del mismo hocico, más alto por afuera
    for q in (1, -1):
        r = m.pegar(['Rig_Cabeza'], [(q*.100, .690, 1.5)], [(0, 0, -1)])[0]
        if not r: continue
        p, n = r; n = uni(n + V(q*.30, .22, 0)); s, t = marco(n, (q*-.55, 1, 0)); s = s*q; m.en('Nariz'); k = n_(16, 8); an = np.arange(k)*TAU/k; go = lambda a, w: (s*(math.cos(a)*1.10 - .22*math.sin(a)**2) + t*math.sin(a)*.80)*w; G = [[p + n*(h + (.0065*max(0, math.cos(a)) if .02 < w < .056 else 0)) + go(a, w) for a in an] for w, h in ((.066, -.016), (.056, -.001), (.046, .0085), (.036, .0105), (.028, .0045), (.021, -.012), (.001, -.020))]
        with m.con(suav=.95, grupo=f'nar{q}', mezcla=.6, largo=0.0, col=lambda P, N: _m(pinta(P, N), C['H1'], np.full(len(P), .22))): m.manto(G[:5], C['H0'], fuera=lambda c, p=p, n=n: p - n*.06, cerrado=True, jit=0)
        with m.con(suav=.8, grupo=f'nad{q}', largo=0.0): m.manto(G[4:], C['B2']*.42, fuera=lambda c, p=p, n=n: p - n*.3, cerrado=True, jit=0)


def pata(m, k, d, n_):
    q, ad = PATAS[k]; a, b, c = (np.array(H[f'Rig_{k}_{x}'][0]) for x in ('Muslo', 'Pierna', 'Pie')); nom = ['Rig_Torso', f'Rig_{k}_Muslo', f'Rig_{k}_Pierna', f'Rig_{k}_Pie']; pie = V(c[0], 0, c[2] - (.030 if ad > 0 else -.004))
    Q = np.array([a + V(-q*.02, .13, 0), a, (a + b)/2 + V(q*.012, 0, 0), b, (b*.45 + pie*.55 + V(0, .075, 0)*.55), pie + V(0, .115, 0), pie + V(0, .060, 0)]); la = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))]); la /= la[-1]
    f = linea(nom, Q, ((la[0] + la[1])*.4, (la[1] + la[3])/2, (la[3] + la[5])/2, la[5] + .03)); pt = lambda u: np.array([np.interp(u, la, Q[:, j]) for j in range(3)])
    R1 = (.150, .160, .152, .128, .114, .116, .124) if ad > 0 else (.150, .168, .160, .130, .112, .114, .122); rad = lambda u: np.interp(u, la, R1); pro = lambda u: np.interp(u, la, [x*y for x, y in zip(R1, (1.05, 1.12, 1.10, 1.02, .98, 1.0, 1.04))]); S = []
    pl = ((la[3] - .035, .050), (la[3] + .040, .070), (la[3] + .115, .055), (la[5] - .035, .060)); surco = lambda u: sum(h*math.exp(-((u - x)/.011)**2) for x, h in pl); us = list(np.linspace(0, 1, n_(17, 8)))
    if d > .8: us = sorted([u for u in us if min(abs(u - x) for x, _ in pl) > .022] + [x + e for x, _ in pl for e in (-.017, -.006, .006, .017)])
    for u in us:
        T = uni(pt(min(1, u + .04)) - pt(max(0, u - .04))); T = uni(T*(.35, 1, .55)); L = uni(np.cross(T, (0, 0, 1))); s = 1 - surco(u); S.append(ovalo(pt(u), L, np.cross(L, T), rad(u)*s, pro(u)*s, n=2*n_(8, 4), p=2.25))
    m.en(nom[1]); pin = lambda P, N: _m(pinta(P, N), C['S2'], np.clip(sum(np.exp(-((f.largo(P) - x)/.011)**2) for x, _ in pl), 0, .80))
    lg = .42 if ad > 0 else .72
    with m.con(peso=f, suav=.86, grupo='pata' + k, pliegue=62, col=pin, mezcla=.8, largo=lg): m.loft(S, C['S1'], 'Piel', (True, False), jit=0)
    # el pie: redondo y ancho, con almohadilla y tres uñas de marfil
    m.en(nom[3]); r0 = R1[-1]; pp = [(.075, 1.00, 0), (.052, 1.06, .003), (.030, 1.09, .006), (.012, 1.05, .006), (.0, .90, .004)]; K = [ovalo(pie + V(0, y, z_), X, Z, r0*w, r0*w*1.05, n=2*n_(8, 4), p=2.2) for y, w, z_ in pp]
    with m.con(suav=.86, grupo='pata' + k, pliegue=62, col=lambda P, N: _m(pinta(P, N), C['S2'], np.clip((.06 - np.asarray(P)[:, 1])/.06, 0, 1)*.6), largo=lg): m.loft(K, C['S1'], 'Piel', (False, True), jit=0)
    for j, an in enumerate((-43, 0, 43)):
        a_ = math.radians(an - q*6); di = V(math.sin(a_), 0, math.cos(a_)); o = pie + di*r0*.985 + V(0, .0, .004); lad = np.cross(Y, di); w = .043 if j == 1 else .037; U = [ovalo(o + V(0, y, 0) + di*z_, lad, di, w*f1, .021*f2, .040, n=n_(10, 6), p=2.4) for y, f1, f2, z_ in ((.0, .98, .98, .012), (.022, 1.04, 1.05, .012), (.046, .92, .86, .005), (.063, .62, .46, -.006), (.070, .20, .05, -.014))]
        with m.con(suav=.55, grupo=f'una{k}{j}', pliegue=48, largo=lg, col=lambda P, N: _m(C['C2'], C['C0'], np.asarray(P)[:, 1]/.045)): m.loft(U, C['C1'], 'Mate', jit=.02)


def cola(m, d, n_):
    a, b, c = (np.array(H[x][0]) for x in ('Rig_Cola', 'Rig_Cola_Punta', 'Cola_Mecha')); Q = np.array([a + V(0, .030, .060), a, (a + b)/2 + V(0, .010, -.012), b, (b + c)/2 + V(0, 0, -.004), c]); la = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))]); la /= la[-1]; f = linea(['Rig_Torso', 'Rig_Cola', 'Rig_Cola_Punta', 'Cola_Mecha'], Q, (.05, .36, .78, 1.05)); m.en('Rig_Cola'); us = np.linspace(0, 1, n_(11, 5))
    with m.con(peso=f, suav=.88, grupo='cola', col=pinta, mezcla=.6, largo=.93): m.tubo([[np.interp(u, la, Q[:, j]) for j in range(3)] for u in us], [np.interp(u, (0, .3, .7, 1), (.062, .044, .030, .025)) for u in us], C['S1'], 'Piel', n=n_(10, 5), arriba=(0, 0, 1), jit=0)
    e = uni(c - b); s, t = marco(e, (0, 0, 1)); m.en('Cola_Mecha'); n = n_(12, 6); an = np.arange(n)*TAU/n
    with m.con(suav=.6, grupo='aroc', pliegue=50, par=2, canta=.7, largo=.96, col=lambda P, N: _m(C['O2'], C['OG'], np.asarray(N)[:, 1]*.5 + .55)): m.manto([[c + e*z_ + (s*math.cos(x) + t*math.sin(x))*r for x in an] for r, z_ in ((.022, -.016), (.034, -.014), (.037, .000), (.034, .014), (.022, .017))], C['O1'], 'Oro', fuera=lambda p: c, cerrado=True, jit=0)
    az = np.random.RandomState(3)
    nm = n_(26, 9)
    for j in range(nm):          # la mecha: mechones finos en tres vueltas, los de adentro más largos
        x = j*2.39996; de = j/nm; rr = .026 - .018*de; di = uni(e + (s*math.cos(x) + t*math.sin(x))*(.52 - .44*de)); lg = (.105 + .075*de)*az.uniform(.90, 1.1)
        with m.con(suav=.45, largo=1.0): m.mechon(c + e*.008 + (s*math.cos(x) + t*math.sin(x))*rr, di, lg, .0165, .0085, C['G0'], C['G1'], arriba=tuple(s*math.cos(x) + t*math.sin(x)), dobla=(e - di)*.62, mat='Mate', perfil=((0, .7), (.28, 1.0), (.62, .80), (.86, .42), (1, 0)))


def losas(m, d, n_):
    """Los muros: once en el cuerpo por lado y medio, cuatro en las patas, y las chicas de la cara. Cada una con su propio hueso o el de su pata."""
    for i, (n, (an, z, r, h)) in enumerate(LOSAS.items()):
        c, nn = centro_losa(n); lomo = n.startswith('Lomo'); u = (0, 0, 1) if not lomo and n != 'Rabo_C' else (1, 0, 0); al = 1.12 if lomo else .92 if n.startswith(('Nuca', 'Rabo')) else 1.0
        ho = n.startswith('Hombro'); ar, u_, v_ = losa(m, 'Placa_' + n, c, nn, u, r, ['Rig_Torso'], 100 + i, n_, d, alto=al, fase=30 if lomo else 0, estira=(1.0, 1.0) if not lomo else (1.12, .98), grietas=0 if n == 'Lomo_2' or ho else (2 if r > .12 else 1), plana=.52 if ho else .46 if n == 'Lomo_2' else 0)
        if ho:          # el emblema de la casa, en oro: una torre
            up = uni(Y - nn*np.dot(Y, nn)); la = uni(np.cross(up, nn)); o = c + nn*(ar - .003); e = .92
            with m.con(suav=.2, canta=.85, par=2, largo=largo, col=lambda P, N: _m(np.repeat(C['O1'][None], len(P), 0), C['O0'], np.asarray(N) @ nn)):
                for x0, x1, y0, y1 in ((-.034, -.0125, -.048, .012), (.0125, .034, -.048, .012), (-.0130, .0130, -.012, .012), (-.043, .043, .012, .026), (-.043, -.021, .026, .046), (-.010, .010, .026, .046), (.021, .043, .026, .046)): m.caja(o + (la*(x0 + x1)/2 + up*((y0 + y1)/2))*e, la, up, nn, ((x1 - x0)/2*e, (y1 - y0)/2*e, .0085), C['O1'], 'Oro', b=.22, jit=0)
    for k, (q, ad) in PATAS.items():          # rodilleras y grebas
        mu, pi = f'Rig_{k}_Muslo', f'Rig_{k}_Pierna'; a, b, c = (np.array(H[x][0]) for x in (mu, pi, f'Rig_{k}_Pie')); s = 200 + 7*list(PATAS).index(k)
        if ad > 0: P = [(mu, b + V(q*.070, .050, .085), (q*.62, .10, .78), .088), (pi, (b + c)/2 + V(q*.050, -.015, .055), (q*.45, .05, .89), .070)]
        else: P = [(mu, (a + b)/2 + V(q*.120, -.050, .010), (q*.97, .08, .22), .100), (pi, (b + c)/2 + V(q*.070, .012, -.020), (q*.90, .06, -.42), .066)]
        for j, (h, p, nn, r) in enumerate(P): losa(m, h, p, nn, (0, 1, 0), r, [mu], s + j, n_, d, alto=1.05, fase=0, grietas=1, largo_=.42 if ad > 0 else .72, k_oro=.9)
    # la frente, el puente de la nariz y los pómulos
    r = m.pegar(['Rig_Cabeza'], [(0, 1.5, .545), (0, 1.4, .800)] + [(q*.8, .652, .545) for q in (1, -1)], [(0, -1, -.05), (0, -1, -.25), (-1, 0, 0), (1, 0, 0)])
    if r[0]: losa(m, 'Rig_Cabeza', r[0][0], r[0][1], (1, 0, 0), .112, ['Rig_Cabeza'], 301, n_, d, alto=1.10, fase=30, estira=(1.05, 1.0), grietas=1, muesca=False, largo_=.18)
    if r[1]: losa(m, 'Rig_Cabeza', r[1][0], r[1][1], (1, 0, 0), .052, ['Rig_Cabeza'], 302, n_, d, alto=1.2, fase=30, grietas=0, muesca=False, largo_=.12)
    for e, q, s in zip(r[2:], (1, -1), (303, 304)):
        if e: losa(m, 'Rig_Cabeza', e[0], uni(e[1] + V(0, 0, .15)), (0, 0, 1), .062, ['Rig_Cabeza'], s, n_, d, alto=1.0, fase=0, grietas=1 if q > 0 else 0, muesca=False, largo_=.20)
    # cejas: dos piedras largas que se mueven con su hueso
    for l, q in (('R', 1), ('L', -1)):
        az = np.random.RandomState(310 + (q > 0)); m.en('Ceja_' + l); c = OJO*(q, 1, 1); n = OJO_N*(q, 1, 1); s, t = marco(n, (0, 1, 0)); G = []; us = np.linspace(-1, 1, 7 if d > .8 else 5)
        for x in us:
            al = x*.98; f = (1 - abs(x)**3.0)*.92 + .08; dr = uni(n*math.cos(al) + s*math.sin(al)*q*-1); p = c + (dr*math.cos(1.06) + Y*math.sin(1.06))*R_OJO*1.215; ou = uni(p - c); ar = uni(np.cross(ou, np.cross(Y, ou))); hh = (.030 + .007*x)*f*az.uniform(.92, 1.08); th = .027*f
            G.append([p + ar*hh*.9 + ou*th*.2, p + ar*hh*.45 + ou*th, p - ar*hh*.45 + ou*th*1.05, p - ar*hh + ou*th*.35, p - ar*hh*.8 - ou*th, p + ar*hh*.7 - ou*th])
        pc = piedra(az)
        with m.con(suav=.15, largo=.15): m.loft([np.array(g) for g in G], lambda *q: pc(*q)*.80, 'Piedra', jit=0)
        with m.con(suav=.3, grupo='cejo' + l, canta=.7, par=2, largo=.15, col=lambda P, N: np.repeat(C['O1'][None], len(P), 0)): m.tubo([(g[3]*.62 + g[2]*.38) + uni(g[2] - c)*.001 for g in map(np.array, G)], [.0058]*len(G), C['O1'], 'Oro', n=4, jit=0)


def _casco(c, n, arr, r, a0, a1, b0, b1, na, nb):
    n = uni(n); s, t = marco(n, arr); return np.array([[c + r*(n*math.cos(al)*math.cos(be) + s*math.sin(al)*math.cos(be) + t*math.sin(be)) for al in np.linspace(a0, a1, nb + 1)] for be in np.linspace(b0, b1, na + 1)])

def ojos(m, d, n_):
    for l, q in (('R', 1), ('L', -1)):
        c = OJO*(q, 1, 1); n = OJO_N*(q, 1, 1); s, t = marco(n, (0, 1, 0)); R = R_OJO; na = 2*n_(15, 7); m.en('Rig_Parpadeo_' + ('1' if q > 0 else '-1')); S = []
        for u in np.linspace(0, 1, n_(17, 7)): be = u*1.75; S.append(np.array([c + R*(n*math.cos(be) + (s*math.cos(a) + t*math.sin(a))*math.sin(be)) for a in np.arange(na)*TAU/na]))
        def co(P, N, c=c, n=n, t=t):          # ámbar: pupila grande, rayitas hacia afuera, borde oscuro y más luz abajo
            v = (np.asarray(P, float) - c)/R; h = v @ t; e = np.sqrt(np.maximum(0, 1 - (v @ n)**2)); an = np.arctan2(h, v @ s); ra = .5 + .5*np.sin(an*13) ; q_ = _m(C['E2'], C['E3'], np.clip(-h*1.15 + .42, 0, 1)); q_ = _m(q_, C['E1'], np.clip((e - .70)/.16, 0, 1)); q_ = _m(q_, C['E1'], ra*.18*np.clip((e - .45)/.1, 0, 1)); q_ = _m(q_, C['E0'], np.clip((e - .86)/.05, 0, 1)); return _m(q_, C['E0'], np.clip((.53 - e)/.045, 0, 1))
        with m.con(suav=1.0, grupo='ojo' + l, col=co, mezcla=0.0): m.loft(S, C['E0'], 'Mojado', (False, False), jit=0, jit_p=0)
        for x, y, rx_, ry_ in ((.27*-q, .34, .270, .250), (-.36*-q, -.32, .110, .100), (-.02*-q, .02, .050, .050)):
            ce = uni(n + s*x + t*y); s2, t2 = marco(ce, (0, 1, 0)); K = [np.array([c + (R*1.004 + .0016*(1 - f))*uni(ce + (s2*math.cos(a)*rx_ + t2*math.sin(a)*ry_)*f) for a in np.arange(n_(12, 8))*TAU/n_(12, 8)]) for f in (1.0, .55, .02)]
            m.loft(K, (1, 1, 1), 'Brillo', (False, False), jit=0, jit_p=0)
        m.en('Rig_Cabeza'); pie = lambda P, N: _m(pinta(P, N), C['S2'], np.full(len(P), .60)); an = np.arange(na)*TAU/na; A = [c + R*(n*math.cos(1.40) + (s*math.cos(a) + t*math.sin(a))*math.sin(1.40))*1.03 for a in an]; ra = [.014 + .012*max(0, math.sin(a))**1.5 for a in an]; sec = []
        for k in range(na): r_ = uni(A[k] - c - n*np.dot(A[k] - c, n)); sec.append([A[k] + ra[k]*(r_*math.cos(b) + n*math.sin(b)) for b in np.arange(n_(8, 5))*TAU/n_(8, 5)])
        sec.append(sec[0])
        with m.con(suav=.95, grupo='reb' + l, col=pie, largo=.15): m.manto(np.array(sec), C['S1'], fuera=lambda p, A=np.array(A): A[np.argmin(np.linalg.norm(A - p, axis=1))], cerrado=True, jit=0)
        pin = lambda P, N: _m(pinta(P, N), C['S2'], np.full(len(P), .30))
        for nom, b0, b1, r_ in ((f'Parpado_{l}', .0, 1.62, 1.050), (f'ParpadoBajo_{l}', -2.15, .0, 1.034)):
            m.en(nom); G = _casco(c, n, (0, 1, 0), R*r_, -1.52, 1.52, b0, b1, n_(11, 4), 2*n_(12, 4)); arriba = nom.startswith('Parpado_')
            with m.con(suav=1.0, grupo=nom, col=pin, largo=.15): m.manto(G, C['S1'], fuera=lambda p, c=c: c, jit=0); bo = G[0] if arriba else G[-1]; de = c + (bo - c)*.950
            with m.con(suav=.5, grupo=nom + 'b'): m.manto([bo, de], C['PES'], fuera=lambda p, ar=arriba, t=t: p + t*(1 if ar else -1), jit=0)
            nb = 2*n_(9, 5); a_ = np.linspace(-1.40, 1.40, nb + 1); s1, t1 = marco(n, (0, 1, 0)); sg = 1 if arriba else -1; an2 = lambda al: .012 + (.105 if arriba else .070)*max(0, math.cos(al*1.09))**.55
            fila = lambda f: [c + R*(r_ + .012)*(n*math.cos(al)*math.cos(f*an2(al)*sg) + s1*math.sin(al)*math.cos(f*an2(al)*sg) + t1*math.sin(f*an2(al)*sg)) for al in a_]
            with m.con(suav=.8, grupo=nom + 'p'): m.manto([fila(0.0), fila(.5), fila(1.0)], C['PES'], fuera=lambda p, c=c: c, jit=0)


def boca(m, d, n_):
    Zs = np.linspace(ZB - .07, .920, n_(8, 4)); na = 2*n_(8, 4); arr, aba = [], []
    for z in Zs:
        w, ys, yb, yi = cab(max(z, .50)); w *= .955; A, B = [], []
        for k in range(na + 1): a = math.pi*k/na; q_ = min(1, max(0, (abs(math.cos(a)) - .30)/.30)); A.append((w*math.cos(a), yb + .006 + min(.050, (ys - yb)*.4)*math.sin(a)*(1 - q_*q_*(3 - 2*q_)), z))
        for k in range(na + 1): a = math.pi*k/na; B.append((w*math.cos(a), yb - .008 - min(.070, (yb - yi)*.60)*math.sin(a), z))
        arr.append(A); aba.append(B)
    osc = lambda P, N: _m(C['B2'], C['B0'], (np.asarray(P)[:, 2] - .60)/.28); m.en('Rig_Cabeza')
    with m.con(suav=.8, grupo='paladar', col=osc, mezcla=.5): m.manto(arr, C['B1'], fuera=lambda c: (c[0]*2.2, c[1] + .5, c[2]), jit=0)
    z0 = Zs[0]; w, ys, yb, yi = cab(z0); G = [[(w*.95*f*math.cos(a), yb - .03 + .13*f*math.sin(a), z0 - .03*(1 - f)) for a in np.linspace(0, TAU, 2*n_(8, 5) + 1)] for f in (1.0, .6, .02)]
    with m.con(suav=.8, grupo='fondo', col=lambda P, N: np.repeat(C['B2'][None], len(P), 0)): m.manto(G, C['B2'], fuera=lambda c: (c[0], c[1], c[2] - 1), jit=0)
    m.en('Rig_Mandibula')
    with m.con(suav=.8, grupo='piso', col=osc, mezcla=.5): m.manto(aba, C['B1'], fuera=lambda c: (c[0]*2.2, c[1] - .5, c[2]), jit=0)
    m.en('Lengua'); S = [ovalo((0, .522 + .004*math.sin(3*u), .640 + .245*u), X, Y, .118*max(.02, 1 - abs(2*u - .82)**3.2)**.5 if u < .999 else .01, .026*max(.05, 1 - u**4), .016, n=n_(12, 6), p=2.2) for u in np.linspace(0, 1, n_(11, 5))]
    with m.con(suav=.9, grupo='lengua', peso=cadena(['Lengua', 'Lengua_Punta'], (.775, .840), sube=True), col=lambda P, N: _m(C['L1'], C['L0'], np.asarray(N)[:, 1])): m.loft(S, C['L0'], 'Mojado', jit=0)


# ------------------------------------------------------------------ el cuerno: una vez se le quebró, y lo pegaron con oro
CU0, CUD, CUG, CUL = V(0, .735, .792), uni((0, .74, .68)), V(0, .12, -.36), .505
def pcu(u): return CU0 + CUL*(CUD*u + CUG*u*u)
def rcu(u): return .088*max(0, 1 - u)**.78 + .0035
def marco_cu(u): T = uni(CUD + 2*CUG*u); return T, X, uni(np.cross(T, X))
def cuerno(m, d, n_):
    m.en('Cuerno'); n = 2*n_(6, 4); az = np.random.RandomState(17); us = [0]; u = .0
    for k in range(n_(10, 5)): u = .06 + .60*(k/n_(10, 5))**1.12; us += [u, u + .030]
    us = sorted(set(us + list(np.linspace(.68, .97, n_(7, 4))) + [1.0])); S = []
    for i, u in enumerate(us):
        T, L, A = marco_cu(u); an = (1.055 if i % 2 == 0 else .960) if .03 < u < .67 else 1.0; an = 1 + (an - 1)*(1 - u/.75); r = rcu(u)*an; S.append(np.array([pcu(u) + (L*math.cos(a) + A*math.sin(a)*1.10)*r*(1 + az.uniform(-.02, .02)) for a in np.arange(n)*TAU/n]))
    tono = lambda u, k, c, nn: mz(mz(C['C3'], C['C2'], min(1, u/.16)), mz(C['C1'], C['C0'], min(1, max(0, u - .45)/.45)), min(1, max(0, (u - .10)/.30)))*(1 + az.uniform(-.05, .05))
    with m.con(suav=.30, grupo='cuerno', pliegue=38, largo=.10, par=3, canta=0.0): m.loft(S, tono, 'Mate', jit=0, jit_p=0)
    # la costura: da la vuelta entera en zigzag, con dos ramas
    N = n_(26, 14); zig = [az.uniform(-1, 1) for _ in range(N)]; zig[-1] = zig[0]; L_ = []
    def en(u, a, h=.0012): T, L, A = marco_cu(u); nn = uni(L*math.cos(a) + A*math.sin(a)*1.10); p0 = pcu(u); r = m.pegar(['Cuerno'], [p0 + nn*.2], [-nn], .4)[0]; return (r[0] + nn*h, nn) if r else (p0 + nn*rcu(u), nn)
    for k in range(N + 1): L_.append(en(.545 + .030*zig[k % N] + .030*math.sin(TAU*k/N), TAU*k/N))
    with m.con(suav=.3, grupo='cos', canta=1.0, par=3, largo=.05, col=lambda P, N_: np.repeat(C['OG'][None], len(P), 0)):
        m.trazo(L_, .0078, .0062, C['O0'], 'Oro', perfil=lambda u: 1.0)
        for a0, u0, sg in ((1.2, .53, -1), (2.5, .57, 1), (4.4, .53, -1), (5.4, .57, 1)): m.trazo([en(u0 + sg*.030*j, a0 + .16*math.sin(j*2.1 + a0)) for j in range(6 if sg < 0 else 5)], .0052, .0048, C['O0'], 'Oro', perfil=lambda u: 1.0 - .85*u)
    # la base: un cordón de piel gruesa
    m.en('Rig_Cabeza'); T, L, A = marco_cu(.09); o = pcu(.085); k = n_(18, 10); sec = []
    for i in range(k + 1): a = TAU*i/k; e = L*math.cos(a) + A*math.sin(a)*1.12; sec.append([o + e*.090 + (e*math.cos(b) + T*math.sin(b)*.8)*.021*(1 + .10*math.sin(a*5)) for b in np.arange(n_(8, 5))*TAU/n_(8, 5)])
    cc = np.array([np.mean(s_, 0) for s_ in sec])
    with m.con(suav=.9, grupo='basec', largo=.08, col=lambda P, N: _m(pinta(P, N), C['S2'], np.full(len(P), .45))): m.manto(np.array(sec), C['S1'], fuera=lambda p: cc[np.argmin(np.linalg.norm(cc - p, axis=1))], cerrado=True, jit=0)


def oreja(m, l, q, d, n_):
    a, b, c = (np.array(OREJA[k])*(q, 1, 1) for k in ('base', 'medio', 'punta')); hu = ['Rig_Cabeza', 'Rig_Oreja_' + ('1' if q > 0 else '-1'), 'Oreja_Punta_' + l]; Q = np.array([a - uni(b - a)*.045, a, b, c]); la = np.array([0, .16, .58, 1.0]); pt = lambda u: curva(list(zip(la, Q)), u); F0 = uni((q*.50, .10, .86)); f = linea(hu, Q, (.02, .34, .80)); us = np.linspace(0, 1, n_(13, 6)); fu, de = [], []
    an = lambda u: np.interp(u, (0, .16, .42, .66, .86, 1), (.040, .056, .078, .070, .042, .003)); ab = lambda u: np.interp(u, (0, .16, .35, .8, 1), (2.9, 2.55, 2.05, 1.9, 1.9)); k = 2*n_(8, 4)
    for u in us:
        T = uni(pt(min(1, u + .03)) - pt(max(0, u - .03))); S = uni(np.cross(T, F0)); B = -np.cross(S, T); B = B if np.dot(B, F0) < 0 else -B; w = an(u); A = np.linspace(-ab(u), ab(u), k + 1); p = pt(u)
        if l == 'L': w *= 1 - .0*u
        fu.append([p + S*math.sin(x)*w + B*(math.cos(x)*w*.72 + .004) for x in A]); wi = max(.001, w - .013); de.append([p + S*math.sin(x)*wi*.98 + B*(math.cos(x)*wi*.62) - B*.002 for x in A])
    m.en(hu[1]); pf = lambda P, N: _m(pinta(P, N), C['S2'], np.clip((f.largo(P) - .72)/.28, 0, 1)*.7)
    with m.con(peso=f, suav=.88, grupo='ore' + l, col=pf, mezcla=.6, largo=.22): m.manto(fu, C['S1'], fuera=lambda p: np.array(pt(float(f.largo([p])[0]))) + F0*.03, jit=0)
    with m.con(peso=f, suav=.88, grupo='ori' + l, col=lambda P, N: _m(C['OR0'], C['OR1'], np.clip(1.15 - f.largo(P)*1.0, 0, 1)*.9), mezcla=.4, largo=.22): m.manto(de, C['OR0'], fuera=lambda p: p*2 - np.array(pt(float(f.largo([p])[0]))) - F0*.05, jit=0)
    bo = [(np.array(fu[i])[j], np.array(de[i])[j]) for j in (0, -1) for i in (range(len(us)) if j == 0 else range(len(us) - 1, -1, -1))]
    with m.con(peso=f, suav=.7, grupo='orb' + l, col=lambda P, N: _m(C['S0'], C['H1'], np.full(len(P), .30)), largo=.22): m.manto(np.array([[x[0] for x in bo], [x[1] for x in bo]]), C['S0'], fuera=lambda p: p - F0*.1, jit=0)
    if l == 'L':          # un tajo viejo en el borde, también con su puntada de oro
        for h in (.52, .60, .68):
            i = int(round(h*(len(us) - 1))); p1, p2 = np.array(fu[i])[-1], np.array(de[i])[-1]; cn = (p1 + p2)/2; T = uni(pt(min(1, h + .03)) - pt(max(0, h - .03)))
            with m.con(peso=f, suav=.4, grupo=f'pun{h}', canta=1.0, par=1, largo=.22): m.tubo([cn + (p1 - p2)*1.0 - F0*.012, cn + F0*.007 + (p1 - p2)*.35, cn + F0*.007 - (p1 - p2)*.35, cn - (p1 - p2)*1.0 - F0*.012], [.0052]*4, C['OG'], 'Oro', n=4, arriba=tuple(T), jit=0)


# ------------------------------------------------------------------ la torre, el vigía y la bandera
def torre(m, d, n_):
    o = TORRE; m.en('Torre'); az = np.random.RandomState(9); nb = 9 if d > .8 else 6; c = lambda a, r, y: o + V(math.sin(a)*r, y, math.cos(a)*r)
    with m.con(largo=.55):
        filas = [(-.012, .018, .078, .074), (.019, .045, .073, .070), (.046, .070, .071, .080)]          # y de abajo, y de arriba, radio abajo y arriba
        for i, (y0, y1, r0, r1) in enumerate(filas):
            for k in range(nb):
                a0 = TAU*(k + .5*(i % 2))/nb + .03; a1 = TAU*(k + 1 + .5*(i % 2))/nb - .03; e = az.uniform(-.0025, .0025); G = []
                for y, r in ((y0, r0 - .003), (y0 + .003, r0), (y1 - .003, r1), (y1, r1 - .003)): G.append(np.array([c(a0, r + e, y), c((a0 + a1)/2, r + e + .001, y), c(a1, r + e, y), c(a1, .040, y), c(a0, .040, y)]))
                m.loft(G, piedra(az), 'Piedra', jit=.03)
        for k in range(6 if d > .8 else 5):          # almenas
            n6 = 6 if d > .8 else 5; a = TAU*(k + .5)/n6; w = .30; G = [np.array([c(a - w, r_, y), c(a, r_ + .002, y), c(a + w, r_, y), c(a + w, .056, y), c(a - w, .056, y)]) for y, r_ in ((.068, .080), (.090, .081), (.096, .076))]; m.loft(G, piedra(az), 'Piedra', jit=.03)
    n = n_(20, 10); an = np.arange(n)*TAU/n
    with m.con(suav=.6, grupo='aro_t', pliegue=50, canta=.8, par=2, largo=.55, col=lambda P, N: _m(C['O2'], C['OG'], np.asarray(N)[:, 1]*.5 + .55)): m.manto([[c(a, r, y) for a in an] for r, y in ((.066, .0455), (.0775, .0445), (.0790, .0475), (.0670, .0480))], C['O1'], 'Oro', fuera=lambda p: (o[0], p[1], o[2]), cerrado=True, jit=0)
    # la puerta: chica, con marco de oro
    if d > .5:
        pu = [(-.013, -.004), (-.013, .020), (-.008, .030), (0, .034), (.008, .030), (.013, .020), (.013, -.004)]; q = [np.array([math.sin(x/.075)*.0795, y, math.cos(x/.075)*.0795]) + o for x, y in pu]
        with m.con(suav=0, largo=.55): m.cara(np.array(q[::-1]), V(0, 0, 1), C['PES']*.6, 'Mate')
        with m.con(suav=.3, grupo='pu', canta=.8, par=2, largo=.55): m.tubo(q, [.0032]*7, C['O1'], 'Oro', n=4, arriba=(0, 0, 1), jit=0)
    # el nido: ramitas y paja cruzadas
    with m.con(suav=.2, largo=.55):
        m.cara(np.array([c(-a, .060, .066) for a in np.arange(8)*TAU/8][::-1]), V(0, 1, 0), C['N1']*.45, 'Mate')
        for k in range(n_(30, 10)):
            a = az.uniform(0, TAU); r = az.uniform(.046, .062); y = .070 + az.uniform(0, .018); e = az.uniform(.45, .80); P = [c(a - e, r + az.uniform(-.004, .006), y + az.uniform(-.005, .005)), c(a, r + .004, y + .003), c(a + e, r + az.uniform(-.004, .010), y + az.uniform(-.004, .010))]; m.tubo(P, [.0026, .0034, .0016], mz(C['N1'], C['N0'], az.uniform()), 'Mate', n=3, jit=0)
    # la bandera
    b = np.array(H['Bandera'][0]); m.en('Bandera')
    with m.con(suav=.6, grupo='asta', largo=.6): m.tubo([b + V(0, -.040, .012), b + V(0, .10, .004), b + V(0, .318, 0)], [.0068, .0062, .0052], C['Q0'], 'Mate', n=6, jit=0)
    with m.con(suav=.4, grupo='bola', canta=.8, par=2, largo=.6): m.gema(b + V(0, .328, 0), (0, 1, 0), .0125, .016, C['O1'], 'Oro', n=6, jit=0)
    m.en('Bandera_Tela'); t0 = np.array(H['Bandera_Tela'][0]); nx, ny = n_(9, 5), 4; an_ = .200; al = .112
    def P(i, j, z): u = i/nx; v = j/ny; al_ = al*(1 - .50*u); y = .004 - v*al_ - (al - al_)*.32; y += (.028*(1 - abs(2*v - 1))*(u**6)); return t0 + V(z, y + .004*math.sin(u*5), -.004 - an_*u + .040*(1 - abs(2*v - 1))*(u**5)*1.0)          # termina en dos puntas
    vu = lambda Q: .030*np.clip((t0[2] - .02 - np.asarray(Q)[:, 2])/.18, 0, 1)**1.2
    cf = lambda Q, N: _m(C['T0'], C['T1'], np.clip((t0[2] - np.asarray(Q)[:, 2])/.2, 0, 1)*.8)
    for z, s in ((.0018, 1), (-.0018, -1)):
        with m.con(suav=.6, grupo=f'tela{s}', col=cf, vuela=vu, par=5, largo=.6): m.manto([[P(i, j, z) for j in range(ny + 1)] for i in range(nx + 1)], C['T0'], 'Mate', fuera=lambda p, s=s: p - V(s, 0, 0), jit=0)
        if d > .5:
            ce = t0 + V(z*2.2, -.052, -.066)          # el escudo de la casa: una torre de oro
            with m.con(suav=0, vuela=vu, par=5, largo=.6, canta=.5):
                for x0, x1, y0, y1 in ((-.019, .019, -.030, .010), (-.023, .023, .010, .017), (-.023, -.012, .017, .028), (-.0055, .0055, .017, .028), (.012, .023, .017, .028)): R4 = np.array([ce + V(0, y0, x0), ce + V(0, y0, x1), ce + V(0, y1, x1), ce + V(0, y1, x0)]); R4 = R4[::-1] if s > 0 else R4; m.cara(R4, V(s, 0, 0), C['OG'], 'Mate')


def vigia(m, d, n_):
    """El picabuey que vive en la torre: avisa antes que nadie. Entero, con patitas, porque a veces sale volando."""
    o = np.array(H['Vigia'][0]); m.en('Vigia'); pin = lambda P, N: _m(_m(C['A1'], C['A0'], np.asarray(N)[:, 1]*.6 + .5), C['A3'], np.clip((np.asarray(P)[:, 2] - o[2] - .012)/.016, 0, 1)*np.clip((o[1] + .056 - np.asarray(P)[:, 1])/.02, 0, 1))
    S = [ovalo(o + V(0, y, z), X, Z, r, r*1.10, r*1.02, n=2*n_(7, 4), p=2.1) for y, z, r in ((-.004, .000, .010), (.004, .001, .028), (.018, .003, .041), (.034, .004, .044), (.050, .004, .038), (.064, .006, .029), (.076, .008, .018))]
    with m.con(suav=.9, grupo='vic', col=pin, mezcla=.4, par=6, largo=.5): m.loft(S, C['A0'], 'Mate', jit=0)
    for q in (1, -1):
        with m.con(suav=.3, par=6, largo=.5): m.tubo([o + V(q*.016, .004, .004), o + V(q*.018, -.012, .008), o + V(q*.019, -.018, .022)], [.0036, .0030, .0014], C['A5']*.8, 'Mate', n=4, jit=0)
    h = np.array(H['Vigia_Cabeza'][0]); m.en('Vigia_Cabeza'); ce = h + V(0, .022, .004); R = .0365
    ph = lambda P, N: _m(_m(C['A1'], C['A0'], np.asarray(N)[:, 1]*.5 + .6), C['A3'], np.clip((ce[1] - .004 - np.asarray(P)[:, 1])/.010, 0, 1)*np.clip((np.asarray(P)[:, 2] - ce[2] - .004)/.012, 0, 1))
    with m.con(suav=.95, grupo='vih', col=ph, mezcla=.3, par=6, largo=.5): m.loft([ovalo(ce + V(0, R*math.sin(b)*.95, 0), X, Z, max(.0006, R*math.cos(b)), max(.0006, R*math.cos(b)*1.02), n=2*n_(8, 4), p=2.05) for b in np.linspace(-1.5, 1.5, n_(11, 6))], C['A0'], 'Mate', jit=0)
    for q in (1, -1):          # ojos grandes, con su aro amarillo
        n = uni((q*.72, .16, .68)); p = ce + n*R*.96; s, t = marco(n, (0, 1, 0)); k = n_(12, 7); an = np.arange(k)*TAU/k; an_ = lambda r, z: np.array([p + n*z + (s*math.cos(a) + t*math.sin(a))*r for a in an])
        with m.con(suav=0, par=6): m.loft([an_(.0150, -.002), an_(.0142, .0012), an_(.0115, .0022)], C['A5'], 'Mate', (False, True), jit=0)
        with m.con(suav=.9, grupo=f'vio{q}', par=6): m.loft([an_(.0118, .001), an_(.0108, .0042), an_(.0070, .0066), an_(.0008, .0074)], C['E0'], 'Mojado', (False, True), jit=0)
        with m.con(suav=0, par=6): m.loft([an_(.0042, .0072) + t*.0040 - s*.0030*q, an_(.0004, .0084) + t*.0040 - s*.0030*q], (1, 1, 1), 'Brillo', (False, False), jit=0)
    with m.con(suav=.35, grupo='pico', pliegue=45, par=6, largo=.5): m.loft([np.array([ce + V(x*w, y*g - .006 - .010*z*z*900*.012, .030 + z) for x, y in ((1, 0), (.55, 1), (-.55, 1), (-1, 0), (-.55, -.9), (.55, -.9))]) for z, w, g in ((0, .0125, .0100), (.012, .0100, .0085), (.026, .0050, .0050), (.036, .0008, .0010))], lambda u, k, c, nn: mz(C['A4'], C['T0'], max(0, u - .2)), 'Mate', jit=0)
    for j, (x, a, lg) in enumerate(((0, .0, .040), (.008, .3, .032), (-.008, -.3, .032))):          # el copete
        with m.con(suav=.3, par=6, largo=.5): m.mechon(ce + V(x, R*.80, -.010), (a*.5, .92, -.55), lg, .0085, .0040, C['A0'], C['A4'] if j == 0 else C['A1'], arriba=(0, .5, .9), dobla=(0, -.10, -.35), mat='Mate')
    for l, q in (('R', 1), ('L', -1)):          # alas: tres hileras de plumas
        w = np.array(H['Vigia_Ala_' + l][0]); m.en('Vigia_Ala_' + l)
        for j, (y, lg, col) in enumerate(((.004, .066, C['A2']), (.000, .054, C['A1']), (-.002, .036, C['A0']))):
            for k in range(3 if d > .5 else 2):
                with m.con(suav=.3, par=6, largo=.5): m.mechon(w + V(q*(.002 + .0035*j), y - .006*k, .004 - .004*k), (q*.10, -.55 + .16*k, -.80), lg*(1 - .10*k), .0125, .0032, col, col*.80, arriba=(q, .1, 0), dobla=(q*-.10, .12, 0), mat='Mate')
    t = np.array(H['Vigia_Cola'][0]); m.en('Vigia_Cola')
    for x in (-.5, 0, .5):
        with m.con(suav=.3, par=6, largo=.5): m.mechon(t + V(x*.012, 0, .014), (x*.36, .42, -.88), .070, .011, .0035, C['A1'], C['A4'] if x == 0 else C['A2'], arriba=(0, .9, .4), dobla=(0, .10, 0), mat='Mate')


def llave(m, d, n_):
    """La llave de la casa: se la confiaron a él. Cordón de cuero al cuello."""
    m.en('Rig_Cuello'); k = n_(28, 14); pts = []
    for i in range(k + 1): a = TAU*i/k; y = math.sin(a); z = .372 + .052*(-y*.5 + .5)**1.2; w, t, b, yc = cue(z); pts.append((w*1.035*math.cos(a), yc + (t if y > 0 else b)*1.035*y, z))
    pc = lambda P: (lambda h, W: (h, W))(*_cad(np.asarray(P, float)))
    with m.con(suav=.8, grupo='cordon', peso=pc, largo=.3): m.tubo(pts, [.0135]*(k + 1), C['Q0'], 'Mate', n=5, tapas=(False, False), arriba=(0, 0, 1), jit=.05)
    o = np.array(H['Llave'][0]) + V(0, -.010, .012); m.en('Llave'); oro = lambda P, N: _m(C['O2'], C['OG'], np.asarray(N)[:, 1]*.45 + .60)
    with m.con(suav=.5, grupo='llave', pliegue=45, canta=.8, par=2, largo=.3, col=oro):
        m.tubo([o + V(math.sin(a)*.014, -.012 + math.cos(a)*.014, 0) for a in np.linspace(0, TAU, n_(10, 6))], [.0045]*n_(10, 6), C['O1'], 'Oro', n=4, tapas=(False, False), jit=0)
        for x, y in ((0, -.040), (-.019, -.056), (.019, -.056)): m.tubo([o + V(x + math.sin(a)*.0155, y + math.cos(a)*.0155, 0) for a in np.linspace(0, TAU, n_(12, 7))], [.0062]*n_(12, 7), C['O1'], 'Oro', n=5, tapas=(False, False), jit=0)          # el ojo de la llave: un trébol
        m.tubo([o + V(0, -.068, 0), o + V(0, -.150, 0)], [.0085, .0075], C['O1'], 'Oro', n=6, jit=0); m.tubo([o + V(0, -.072, 0), o + V(0, -.080, 0)], [.0135, .0135], C['O1'], 'Oro', n=6, jit=0)
        for y, w in ((-.118, .024), (-.138, .030)): m.caja(o + V(w/2 + .004, y, 0), X, Y, Z, (w/2, .0065, .0055), C['O1'], 'Oro', jit=0)
        m.caja(o + V(.028, -.128, 0), X, Y, Z, (.0055, .0100, .0055), C['O1'], 'Oro', jit=0)


def jardin(m, d, n_):
    """Musgo entre las piedras y una flor que le nació en el hombro: hace años que no se mueve de ahí."""
    az = np.random.RandomState(41)
    def musgo(hu, sobre, o, n, r, sem):
        n = uni(n); s, t = marco(n, (0, 0, 1)); R0 = np.random.RandomState(sem); k = max(4, n_(int(6 + r*330))); Q = [(R0.uniform(-1, 1)*r*1.25, R0.uniform(-1, 1)*r*.55) for _ in range(k)]; Q = [q for q in Q if (q[0]/(r*1.25))**2 + (q[1]/(r*.55))**2 < 1.0] or Q[:3]
        for j, (e, q) in enumerate(zip(m.pegar(sobre, [o + s*q[0] + t*q[1] + n*.25 for q in Q], [-n]*len(Q), .6), Q)):
            if not e: continue
            p, nn = e[0], uni(e[1] + n); a = r*R0.uniform(.42, .68)*(1.12 - .55*abs(q[0])/(r*1.25)); ex, ey = marco(nn, (0, 0, 1)); g0 = R0.uniform(0, TAU); L_ = 7 if d > .8 else 5; m.en(hu); tono = R0.uniform(.25, 1)
            with m.con(suav=.45, grupo=f'mus{sem}{j}', pliegue=60, largo=largo): m.loft([np.array([p + nn*h*a + (ex*math.cos(g0 + x) + ey*math.sin(g0 + x))*w*a*R0.uniform(.92, 1.08) for x in np.arange(L_)*TAU/L_]) for h, w in ((-.25, 1.0), (.28, .95), (.62, .62), (.76, .06))], lambda u, k, c, nr: mz(mz(C['M2'], C['M1'], tono), C['M0'], max(0, nr[1])*.75), 'Mate', (False, False), jit=.05)
    def borde(n, a, f=.95): c, nn = centro_losa(n); r = LOSAS[n][2]; s, t = marco(nn, (0, 0, 1)); return c + (s*math.cos(a) + t*math.sin(a))*r*f, nn
    for i, (n, a, r) in enumerate((('Lomo_1', 2.55, .040), ('Lomo_1', 2.10, .024), ('Lomo_3', .35, .042), ('Lomo_3', -.10, .026), ('Alta_2_L', .9, .036), ('Alta_1_R', 2.3, .032), ('Cadera_R', 1.75, .034), ('Hombro_L', 1.9, .030), ('Flanco_L', 1.4, .024))): p, nn = borde(n, a); musgo('Placa_' + n, ['Placa_' + n, 'Rig_Torso'], p, nn, r, 60 + i)
    # la flor, y dos botones
    p, nn = borde('Lomo_1', 2.50, .93); r = m.pegar(['Placa_Lomo_1', 'Rig_Torso'], [p + nn*.3], [-nn])[0]; m.en('Placa_Lomo_1')
    for (dx, al, es, abre) in ((V(0, 0, 0), .066, 1.0, True), (V(.022, 0, .016), .040, .55, False), (V(-.020, 0, .020), .034, .5, False)):
        b = (r[0] if r else p) + dx; ap = uni(nn + V(-.12 + dx[0]*9, .15, .20 + dx[2]*6)); e = b + ap*al
        with m.con(suav=.3, largo=.4, vuela=lambda P, b=b: .006*np.clip((np.asarray(P)[:, 1] - b[1])/.06, 0, 1), par=5): m.tubo([b - nn*.01, b + ap*al*.5 + V(.003, 0, 0), e], [.0042, .0034, .0030], C['M1'], 'Mate', n=4, jit=0)
        s, t = marco(ap, (0, 0, 1))
        with m.con(suav=.3, largo=.4, vuela=.006, par=5):
            if abre:
                for k in range(6): a = TAU*k/6; di = s*math.cos(a) + t*math.sin(a); m.mechon(e, uni(di + ap*.35), .040, .0165, .0040, C['F0'], C['F1'], arriba=tuple(ap), dobla=-ap*.10, mat='Mate', perfil=((0, .35), (.45, 1.0), (.80, .80), (1, .15)))
                m.gema(e + ap*.005, ap, .0110, .0070, C['F2'], 'Mate', n=7, jit=.05)
            else: m.gema(e + ap*.004*es, ap, .0125*es*1.4, .020*es*1.2, C['F1'], 'Mate', n=5, h2=.010, jit=.05)
    for k in range(3):
        a = 1.2 + k*1.9; di = uni(V(math.cos(a), .35, math.sin(a)))
        with m.con(suav=.3, largo=.4, par=5, vuela=.004): m.mechon((r[0] if r else p) + di*.004, di, .040, .0100, .0030, C['M2'], C['M0'], arriba=(0, 1, 0), dobla=(0, -.35, 0), mat='Mate')


def arrugas(m, d, n_):
    """Lo que tiene un cuero de rinoceronte: la ojera y los granitos (los pliegues de las patas y el cuello van en su propia forma)."""
    if d < .8: return
    az = np.random.RandomState(77); f = lambda P, N: _m(pinta(P, N), C['S3'], np.full(len(P), .62))
    def raya(pz, pts, di, an, peso=None, lg=largo, perfil=None):
        e = [x for x in m.pegar(pz, pts, di, 1.2) if x]
        if len(e) < 3: return
        with m.con(suav=0, col=f, peso=peso, largo=lg): m.trazo([(p + n*.0008, n) for p, n in e], an, .0022, C['S3'], 'Piel', perfil=perfil or (lambda u: math.sin(math.pi*min(1, .10 + .85*u))))
    for l, q in (('R', 1), ('L', -1)):          # ojeras
        c = OJO*(q, 1, 1); n = OJO_N*(q, 1, 1); s, t = marco(n, (0, 1, 0)); s = s*(-q); m.en('Rig_Cabeza')          # s: hacia la nariz
        P = [c + (s*math.cos(a) + t*math.sin(a))*R_OJO*1.44 for a in np.linspace(-2.30, -1.00, 11)]; raya(['Rig_Cabeza'], [p + n*.25 for p in P], [-n]*11, .0026)
    # granitos del cuero
    pun = []
    for _ in range(170):
        q = 1 if az.uniform() < .5 else -1; t = az.uniform()
        if t < .34: pun.append(('Rig_Torso', V(q*1.2, az.uniform(.36, .60), az.uniform(-.50, .30)), V(-q, 0, 0)))
        elif t < .56: pun.append(('Rig_Torso', V(q*az.uniform(.06, .30), az.uniform(.42, .84), -1.4), V(0, 0, 1)))
        elif t < .78: pun.append(('Rig_Cabeza', V(q*1.0, az.uniform(.52, .86), az.uniform(.45, .80)), V(-q, 0, 0)))
        else: pun.append(('Rig_Cabeza', V(q*az.uniform(.02, .20), 1.5, az.uniform(.58, .74)), V(0, -1, 0)))
    for pz in ('Rig_Torso', 'Rig_Cabeza'):
        L_ = [x for x in pun if x[0] == pz]
        for (_, o, di), e in zip(L_, m.pegar([pz], [x[1] for x in L_], [x[2] for x in L_])):
            if not e or (pz == 'Rig_Cabeza' and min(np.linalg.norm(e[0] - OJO*(q, 1, 1)) for q in (1, -1)) < R_OJO*1.5): continue
            p, n = e; r = az.uniform(.0050, .0105); s, t = marco(n, (0, 0, 1)); g = az.uniform(0, 6); m.en(pz)
            with m.con(suav=.6, grupo=f'gr{p[0]:.4f}{p[1]:.4f}', peso=PESO if pz == 'Rig_Torso' else peso_quijada if p[1] < cab(p[2])[2] else None, largo=largo, col=lambda P, N: _m(pinta(P, N), C['S0'], np.full(len(P), .35))): m.loft([np.array([p + n*h*r + (s*math.cos(a) + t*math.sin(a))*r*w for a in g + np.arange(6)*TAU/6]) for w, h in ((1.15, -.15), (.80, .34), (.05, .52))], C['S1'], 'Piel', (False, False), jit=0)


# ------------------------------------------------------------------ gestos que se arman con los huesos nuevos
def parpados(l, arriba=1.0, abajo=1.0, ladeo=0.0):
    """1 = abierto, 0 = cerrado (cada uno tapa medio ojo); más de 1 = bien abierto; abajo menos de 0 = sonríe con los ojos. ladeo > 0 = enojo."""
    q = 1 if l == 'R' else -1; n = OJO_N*(q, 1, 1); t = marco(n, (0, 1, 0))[1]; e = np.cross(n, t); lad = eje_giro(n, ladeo*q)
    return {f'Parpado_{l}': dict(r=lad @ eje_giro(e, 1.12*min(1.28, max(-.02, arriba)))), f'ParpadoBajo_{l}': dict(r=eje_giro(e, -1.02*min(1.15, max(-.46, abajo))))}


if __name__ == '__main__':
    import time
    t = time.time(); m = construir(float(sys.argv[2]) if len(sys.argv) > 2 else 1.0); m.clip('quieto', 1.0, lambda t: {**parpados('R'), **parpados('L')}); print(m.escribir_suave(sys.argv[1] if len(sys.argv) > 1 else '/tmp/bastionte/reposo.glb'), round(time.time() - t, 1), 's')
