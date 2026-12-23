"""Astarco, el ciervo arquero, y Saeta, la garza que vive en sus astas: la mascota que pega de lejos.

Quiénes son: las astas de él son el arco, con una cuerda de punta a punta. Las flechas son las plumas de ella: se saca una, la apoya en la cuerda, tira con el
pico, apoyada en su cabeza, y suelta. Él apunta agachando la frente; ella manda. Él es elegante y un poco vanidoso, y cada vez que aciertan le florece un
copihue en las astas. Son ocho. Con los ocho abiertos sueltan el tiro grande. Lo malo es que Astarco es alérgico a sus propias flores.

Lo que el modelo le cuenta al sombreador (piel_astarco.gdshader):
  COLOR    en el pelo: r = la sombra · 1 - g/r = cuánto chocolate · 1 - b/r = si ahí puede llevar pintas; en lo demás, el color
  COLOR.a  1 pelo y plumas · 0.9 mojado (ojos, boca, nariz) · 0.8 pezuña, pico, dientes · 0.7 madera, hojas, cuero · 0.6 flor y cuerda · menos de 0.55 brilla
  UV       el lugar en el dibujo del pelo, que corre de la nariz a la cola (en el ojo: el lugar en la pupila)
  UV2      (madera, cuerda y flor: recorrido, de la base a la punta; ojo: 0 el de él, 1 el de ella,
            de -1 a 1: a cuánto está del borde de lo crema · 1 a 2 mechón canela, 2 a 3 mechón crema (el decimal es la altura del pelo) · 3 ojo · 4 madera ·
            5 cuerda · 6 flor · 7 lo demás · 8 a 9 plumas de Saeta (el decimal: de la base a la punta de la pluma))

Ejes: y arriba, +z adelante; R = +x. Uso: python3 herramientas/astarco.py salida.glb [detalle]
"""
import math, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from prismas import *
from piel_suave import Suave, linea

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); TAU = 2*math.pi; X, Y, Z = V(1, 0, 0), V(0, 1, 0), V(0, 0, 1)
C = {k: rgb(v) for k, v in dict(
    PES='#2a1712', PI0='#7a4a34', PI1='#a86a48', LI0='#a5633c', LI1='#d79a6c', RO0='#f0b3a6', RO1='#b9685f', NE0='#4b3a44', NE1='#1a1218',          # piel sin pelo, nariz
    B0='#e07c88', B1='#a83a55', B2='#5a1730', BO='#6e2f38', L0='#ff9aa6', L1='#dd5f77', D0='#fffaf0', D1='#e6d3ac',   # boca, lengua, dientes
    U0='#5a4a4c', U1='#241a1e',                                                                                       # pezuñas
    A0='#6b4a30', A1='#9a7148', A2='#d2ab74', A3='#f3e2ba', MU0='#7fb04a', MU1='#4a7a34',                              # astas de madera, musgo
    H0='#8fd15a', H1='#4c9a3f', H2='#2f6b35', F0='#ff6a5c', F1='#e0283f', F2='#8e1030', F3='#ffe2a8', ES='#ffd65a',      # hojas y copihues
    CU0='#3f9a78', CU1='#2a6d59', CU2='#174438', OR='#ffcf5e', OR1='#c98a2a', HI='#f2e0b4', HI1='#c0a06a',            # brazales de arquero, hilo
    G0='#ffffff', G1='#dfe6ee', G2='#ffb866', G3='#f08a34', P0='#ffc24a', P1='#ee8a24', P2='#8a4a18', GO='#ffd23f').items()}   # Saeta: plumas, copete, pico
TINTA = (.56, .56, .56); NEU = np.array((.80, .80, .80))

# ------------------------------------------------------------------ el tronco: pecho hondo, cintura y ancas
_ZC = [-.47, -.40, -.30, -.18, -.04, .10, .22, .32, .40, .44]
_YC, _W = [.655, .650, .640, .622, .608, .604, .616, .642, .674, .692], [.060, .142, .184, .178, .164, .174, .188, .176, .134, .092]
_T, _B = [.060, .132, .162, .160, .155, .160, .172, .172, .140, .100], [.060, .142, .176, .168, .160, .180, .208, .208, .168, .112]
def tron(z): return tuple(curva(list(zip(_ZC, q)), z) for q in (_YC, _W, _T, _B))
# el cuello, de adentro del pecho hasta adentro del cráneo: (y, z, medio ancho, medio hondo)
_CU = [(0, .650, .205, .150, .176), (.20, .752, .296, .143, .166), (.42, .856, .362, .122, .140), (.62, .952, .405, .106, .118), (.82, 1.048, .438, .104, .116), (1, 1.120, .468, .100, .108)]
def cue(u): return tuple(curva([(k[0], k[i]) for k in _CU], u) for i in (1, 2, 3, 4))
def cue_p(u): y, z, w, h = cue(u); return V(0, y, z)

# ------------------------------------------------------------------ la cabeza
def _c(z, *k): return curva(sorted(k), z)
ZB, ZN = .656, .846          # la comisura de la boca y la punta del hocico
def cab(z):
    """En z: medio ancho, y de arriba, y de la boca, y de abajo."""
    f = max(0.0, min(1.0, (z - .745)/(ZN - .745))); w = _c(min(z, .745), (.262, .004), (.278, .052), (.30, .088), (.36, .138), (.43, .168), (.50, .176), (.57, .164), (.63, .130), (.68, .096), (.72, .078), (.745, .072))*max(0, 1 - f**2.05)**(1/2.0)
    yb = _c(z, (.262, 1.100), (.30, 1.084), (.45, 1.062), (.58, 1.040), (ZB, 1.028), (.70, 1.004), (.75, .993), (.785, .993), (.820, 1.001), (ZN, 1.008))
    ys = _c(min(z, .775), (.262, 1.104), (.278, 1.136), (.30, 1.168), (.36, 1.234), (.43, 1.272), (.50, 1.280), (.57, 1.258), (.63, 1.212), (.68, 1.170), (.73, 1.140), (.775, 1.124)); ys = yb + (ys - yb)*max(0, 1 - max(0, (z - .775)/(ZN - .775))**2.4)**(1/2.0)
    yi = _c(min(z, .74), (.262, 1.096), (.278, 1.066), (.30, 1.045), (.38, 1.000), (.48, .968), (.58, .955), (.66, .950), (.74, .951)); return w, ys, yb, yb - (yb - yi)*max(0, 1 - max(0, (z - .74)/(ZN - .014 - .74))**2.2)**(1/1.9)
OJO = np.array((.1075, 1.144, .603)); OJO_N = uni((.56, .07, .82)); R_OJO = .080
PO = V(0, 1.273, .462)          # donde se para Saeta: la coronilla

# ------------------------------------------------------------------ las astas: el arco
def _fina(P, n=60):
    P = [np.array(p, float) for p in P]; k = np.concatenate([[0], np.cumsum([np.linalg.norm(b - a)**.5 for a, b in zip(P, P[1:])])]); return np.array([curva(list(zip(k, P)), t) for t in np.linspace(0, k[-1], n)])
ASTA = _fina([(.066, 1.235, .470), (.088, 1.300, .440), (.150, 1.372, .404), (.240, 1.442, .388), (.316, 1.532, .402), (.348, 1.628, .446), (.330, 1.712, .500)], 80); R_ASTA = lambda u: float(np.interp(u, [0, .06, .14, .35, .6, .85, 1], [.046, .037, .031, .027, .022, .0155, .0100]))
as_ = lambda u: np.array([np.interp(u, np.linspace(0, 1, 80), ASTA[:, j]) for j in range(3)])
# los candiles: dónde nacen en la viga y por dónde van
CAND = [(.13, [(0, 0, 0), (.004, .030, .058), (.014, .086, .112), (.010, .132, .140)], .0210), (.46, [(0, 0, 0), (.050, .018, -.026), (.112, .058, -.050), (.140, .104, -.058)], .0190), (.72, [(0, 0, 0), (.030, .034, -.048), (.044, .092, -.088), (.030, .140, -.108)], .0150)]
def candil(i): u, P, r = CAND[i]; return u, _fina([as_(u) + np.array(p) for p in P], 24), r
PUNTA = as_(1.0); CUERDA = V(0, PUNTA[1] - .022, PUNTA[2] + .004)          # el medio de la cuerda, con su comba
# los copihues: (en la viga, u) o (en el candil i, u). Cuatro por asta; se abren en este orden: uno a cada lado
FLOR = [('c', 1, .80), ('c', 2, .82), ('v', None, .30), ('v', None, .88)]
def flor_p(k):
    t, i, u = FLOR[k]
    if t == 'v': return as_(u) - V(0, R_ASTA(u)*.8, 0)
    b, P, r = candil(i); return np.array([np.interp(u, np.linspace(0, 1, 24), P[:, j]) for j in range(3)]) - V(0, r*.5, 0)

# ------------------------------------------------------------------ esqueleto
H = {}          # nombre -> (pivote, madre)
H['Raiz'] = ((0, 0, 0), None); H['Cuerpo'] = ((0, .610, -.05), 'Raiz'); H['Cadera'] = ((0, .625, -.24), 'Cuerpo'); H['Pecho'] = ((0, .620, .16), 'Cuerpo'); H['Panza'] = ((0, .500, -.03), 'Cuerpo'); H['Pechera'] = ((0, .800, .440), 'Cuello_1')
H['Cuello_1'] = ((0, .735, .280), 'Pecho'); H['Cuello_2'] = ((0, .900, .385), 'Cuello_1'); H['Cabeza'] = ((0, 1.060, .442), 'Cuello_2'); H['Mandibula'] = ((0, 1.050, .520), 'Cabeza'); H['Lengua'] = ((0, .990, .640), 'Mandibula'); H['Lengua_Punta'] = ((0, .988, .750), 'Lengua'); H['Nariz'] = ((0, 1.080, .815), 'Cabeza')
OREJA_UP = uni((.86, .46, -.22)); OREJA_B = np.array((.128, 1.196, .425)); L_OR = .250
for l, q in (('R', 1), ('L', -1)):
    s_ = np.array((q, 1, 1.0)); c_ = tuple(OJO*s_)
    for n in ('Ojo_', 'Parpado_', 'ParpadoBajo_', 'Ceja_'): H[n + l] = (c_, 'Cabeza')
    H['Oreja_' + l] = (tuple(OREJA_B*s_), 'Cabeza'); H['OrejaPunta_' + l] = (tuple((OREJA_B + OREJA_UP*L_OR*.50)*s_), 'Oreja_' + l)
    H[f'Asta_{l}_1'] = (tuple(as_(0)*s_), 'Cabeza'); H[f'Asta_{l}_2'] = (tuple(as_(.55)*s_), f'Asta_{l}_1')
    for k in range(4): H[f'Flor_{l}_{k + 1}'] = (tuple(flor_p(k)*s_), f'Asta_{l}_{1 if k == 2 else 2}')
H['Cuerda'] = (tuple(CUERDA), 'Cabeza'); H['Flecha'] = (tuple(CUERDA), 'Cabeza')
H['Cola_1'] = ((0, .738, -.455), 'Cadera'); H['Cola_2'] = ((0, .752, -.520), 'Cola_1')
# las patas: hombro, codo, rodilla (carpo), menudillo · cadera, babilla, corvejón, menudillo
PATAS = {'Brazo': (V(.118, .600, .215), V(.138, .432, .150), V(.128, .250, .200), V(.122, .068, .192), 'Pecho'), 'Muslo': (V(.108, .625, -.270), V(.152, .452, -.170), V(.134, .284, -.352), V(.126, .068, -.316), 'Cadera')}
HOM = {'Brazo': 'Hombro', 'Muslo': 'Anca'}; TRAMO = {'Brazo': ('Brazo', 'Antebrazo', 'Cana', 'Pezuna'), 'Muslo': ('Muslo', 'Pierna', 'Canilla', 'Pata')}
for k, (a, b, c_, e_, t_) in PATAS.items():
    for l, q in (('R', 1), ('L', -1)):
        s_ = np.array((q, 1, 1.0)); n1, n2, n3, n4 = (f'{x}_{l}' for x in TRAMO[k]); H[HOM[k] + '_' + l] = (tuple(a*s_), t_); H[n1] = (tuple(a*s_), HOM[k] + '_' + l); H[n2] = (tuple(b*s_), n1); H[n3] = (tuple(c_*s_), n2); H[n4] = (tuple(e_*s_), n3)
# Saeta. Se dibuja parada en la coronilla: g(x, y, z) es su medida, desde sus patas
EG = 1.22; g = lambda x, y, z: PO + V(x, y, z)*EG
G_CUE = _fina([(0, .128, .040), (0, .160, .078), (0, .192, .070), (0, .222, .050), (0, .252, .058), (0, .270, .078)], 40)          # el cuello en S
gc = lambda u: np.array([np.interp(u, np.linspace(0, 1, 40), G_CUE[:, j]) for j in range(3)])
H['Garza'] = (tuple(g(0, .110, -.010)), 'Cabeza'); H['G_Cuello_1'] = (tuple(g(*gc(0))), 'Garza'); H['G_Cuello_2'] = (tuple(g(*gc(.52))), 'G_Cuello_1'); H['G_Cabeza'] = (tuple(g(*gc(1))), 'G_Cuello_2'); H['G_Pico'] = (tuple(g(0, .268, .096)), 'G_Cabeza'); H['G_Copete'] = (tuple(g(0, .292, .070)), 'G_Cabeza'); H['G_Cola'] = (tuple(g(0, .090, -.070)), 'Garza')
OJG = V(.0195, .279, .094)
for l, q in (('R', 1), ('L', -1)):
    s_ = np.array((q, 1, 1.0)); H['G_Parpado_' + l] = (tuple(g(*(OJG*s_))), 'G_Cabeza'); H['G_AlaP_' + l] = (tuple(g(q*.034, .138, .022)), 'Garza'); H[f'G_Ala_{l}_1'] = (tuple(g(q*.034, .138, .022)), 'Garza'); H[f'G_Ala_{l}_2'] = (tuple(g(q*.128, .150, .010)), f'G_Ala_{l}_1')
    H[f'G_Pata_{l}_1'] = (tuple(g(q*.016, .088, -.006)), 'Garza'); H[f'G_Pata_{l}_2'] = (tuple(g(q*.018, .046, -.020)), f'G_Pata_{l}_1'); H[f'G_Dedos_{l}'] = (tuple(g(q*.018, .004, 0)), f'G_Pata_{l}_2')

ESP = [V(0, tron(z)[0], z) for z in np.linspace(.42, -.44, 44)]; PESO = linea(['Pecho', 'Cuerpo', 'Cadera'], ESP, [(.42 - z)/.86 for z in (.170, -.050, -.250)])
def PESO_T(P):
    P = np.asarray(P, float); h, W = PESO(P); yc = np.interp(P[:, 2], _ZC, _YC); b = np.interp(P[:, 2], _ZC, _B); p = .85*np.clip((yc + .03 - P[:, 1])/b, 0, 1)**.8*np.exp(-((P[:, 2] + .04)/.19)**4); return list(h) + ['Panza'], np.concatenate([W*(1 - p[:, None]), p[:, None]], 1)
LIN_C = [cue_p(u) for u in np.linspace(0, 1, 26)]; PESO_U = linea(['Pecho', 'Cuello_1', 'Cuello_2', 'Cabeza'], LIN_C, (.06, .36, .66, .97))

# ------------------------------------------------------------------ dónde va lo crema (más de 0), lo chocolate y las pintas
def _sm(a, b, x): u = np.clip((x - a)/(b - a), 0, 1); return u*u*(3 - 2*u)
def claro_t(P):          # la panza, el pecho y el escudo de atrás
    P = np.asarray(P, float); yc = np.interp(P[:, 2], _ZC, _YC); b = np.interp(P[:, 2], _ZC, _B); return np.clip(np.maximum(yc - .092 + .02*np.sin(P[:, 2]*9) - P[:, 1], np.maximum((-.415 - P[:, 2])*1.2 - np.maximum(0, np.abs(P[:, 0]) - .085) - np.maximum(0, P[:, 1] - .735), (P[:, 2] - .300) - np.maximum(0, np.abs(P[:, 0]) - .095)*1.3 - np.maximum(0, P[:, 1] - .73))), -.9, .9)
def claro_u(P): P = np.asarray(P, float); u = PESO_U.largo(P); c = np.stack([np.interp(u, np.linspace(0, 1, 26), np.array(LIN_C)[:, j]) for j in range(3)], 1); d = P - c; return np.clip(d[:, 2]*.78 - d[:, 1]*.55 - np.abs(d[:, 0])*.52 - .020, -.9, .9)          # la garganta
def claro_h(P):          # mentón y mejillas, los anteojos claros
    P = np.asarray(P, float); q = P*(1, 1, 1); q[:, 0] = np.abs(q[:, 0]); yb = np.interp(P[:, 2], [.30, .45, .58, .65, .72, .80, .87], [1.02, 1.010, 1.012, 1.030, 1.050, 1.062, 1.070]); an = .101 - np.linalg.norm(q - (OJO + OJO_N*.01 + V(-.006, .006, 0)), axis=1); return np.clip(np.maximum(yb - P[:, 1], an), -.9, .9)
def oscuro_t(P): P = np.asarray(P, float); yc = np.interp(P[:, 2], _ZC, _YC); return .90*np.exp(-(P[:, 0]/.022)**2)*(P[:, 1] > yc)
def oscuro_u(P): P = np.asarray(P, float); u = PESO_U.largo(P); c = np.stack([np.interp(u, np.linspace(0, 1, 26), np.array(LIN_C)[:, j]) for j in range(3)], 1); d = P - c; return .90*np.exp(-(P[:, 0]/.026)**2)*((d[:, 1]*.55 - d[:, 2]*.78) > 0)
def oscuro_h(P): P = np.asarray(P, float); return np.clip(.75*np.exp(-(P[:, 0]/.030)**2)*_sm(.55, .66, P[:, 2])*(1 - _sm(.78, .84, P[:, 2]))*(P[:, 1] > 1.09) + .55*np.exp(-((P[:, 0])/.055)**2)*(1 - _sm(.40, .50, P[:, 2]))*(P[:, 1] > 1.18), 0, 1)
def pinta_t(P): P = np.asarray(P, float); yc = np.interp(P[:, 2], _ZC, _YC); return _sm(-.050, .000, P[:, 1] - yc)*(1 - _sm(.27, .34, P[:, 2]))
def pinta_a(P): P = np.asarray(P, float); yc = np.interp(P[:, 2], _ZC, _YC); return _sm(-.125, -.075, P[:, 1] - yc)*_sm(-.44, -.40, P[:, 2])
def pinto(osc=None, pin=None):
    def f(P, N):
        s = .80*(.92 + .10*np.clip(np.asarray(N, float)[:, 1], -1, 1)); o = osc(P) if osc else np.zeros(len(P)); p = pin(P) if pin else np.zeros(len(P)); return np.stack([s, s*(1 - np.clip(o, 0, 1)), s*(1 - np.clip(p, 0, 1))], 1)
    return f

# ------------------------------------------------------------------ por dónde corre el pelo: se envuelve a cada parte
def envuelto(f):
    gu = [None, None]
    def q(P, i):
        if gu[0] is not P: gu[0], gu[1] = P, f(np.asarray(P, float))
        return gu[1][i]
    return dict(largo=lambda P: q(P, 0), canta=lambda P: q(P, 1))
def _tubo(P): yc = np.interp(P[:, 2], _ZC, _YC); return .50 - P[:, 2], .50 + np.arctan2(P[:, 0], P[:, 1] - yc)*.168
def _tubo_u(P): u = PESO_U.largo(P); c = np.stack([np.interp(u, np.linspace(0, 1, 26), np.array(LIN_C)[:, j]) for j in range(3)], 1); d = P - c; return 1.7 - u*.56, .50 + np.arctan2(d[:, 0], d[:, 1]*.55 - d[:, 2]*.78)*.118
def _craneo(P): d = P - V(0, 1.120, .60); a = np.arctan2(d[:, 0], d[:, 1]); e = np.arctan2(np.hypot(d[:, 0], d[:, 1]), np.maximum(d[:, 2], 1e-6)); return np.where(d[:, 2] < 0, .36 - d[:, 2], .23*e), .10 + a*np.interp(np.hypot(d[:, 0], d[:, 1]), [0, .08, .17], [.025, .085, .150])
def _pata(Q, q):
    L0 = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))]); en = lambda x: np.array([np.interp(x, L0, Q[:, k]) for k in range(3)]); Q = np.array([np.mean([en(np.clip(x + h, 0, L0[-1])) for h in np.linspace(-.04, .04, 7)], 0) for x in np.linspace(0, L0[-1], 30)]); f = linea(['a', 'b'], Q, (0, 1))
    L_ = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))]); tt = [uni(Q[min(i + 1, len(Q) - 1)] - Q[max(i - 1, 0)]) for i in range(len(Q))]; fr = np.array([uni(Z - t*np.dot(Z, t)) for t in tt]); la = np.array([np.cross(t, x) for t, x in zip(tt, fr)])
    def g_(P): s = f.largo(P)*L_[-1]; I = lambda A: np.stack([np.interp(s, L_, A[:, k]) for k in range(3)], 1); d = P - I(Q); return q*.37 + s, np.arctan2(np.einsum('ij,ij->i', d, I(la)), np.einsum('ij,ij->i', d, I(fr)))*np.interp(s, [0, .20, .40], [.090, .056, .044])
    return g_
def _bola(c, n, R):
    s_, t_ = marco(n, Y)
    def g_(P): d = P - c; r = np.linalg.norm(d, axis=1)[:, None]; d = d/r; return np.arccos(np.clip(d @ n, -1, 1))*R + .3, np.arctan2(d @ s_, d @ t_)*R*.7
    return g_
PELO = dict(suav=.95, grupo='pelo', pliegue=75, mezcla=.85)

# ------------------------------------------------------------------ tronco, cuello, ancas y muslos se iluminan como un solo cuerpo: la luz sale de la suma suave de todos
RAD = {'Brazo': [.114, .110, .090, .072, .056, .0520, .0415, .0465, .042], 'Muslo': [.120, .128, .124, .102, .068, .0540, .0430, .0470, .042]}
def _eje_pata(k, q=1):
    a, b, c, e = (np.array(x)*(q, 1, 1) for x in PATAS[k][:4]); Q = np.array([a + (a - b)*.30 + V(-q*.035, .02, 0), a, a*.5 + b*.5, b, b*.5 + c*.5, c, c*.5 + e*.5, e, e + V(0, -.012, .004)]); la = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))]); return Q, la/la[-1]
def bola_anca(k, q=1): a, b = PATAS[k][0]*(q, 1, 1), PATAS[k][1]*(q, 1, 1); return a + (V(0, .005, 0) if k == 'Brazo' else V(-q*.026, -.006, .006)), (.100 if k == 'Brazo' else .140), uni(b - a)
def _campo(P):
    x = np.abs(P[:, 0]); y, z = P[:, 1], P[:, 2]; zc = np.clip(z, _ZC[0], _ZC[-1]); yc, w, t, b = (np.interp(zc, _ZC, q) for q in (_YC, _W, _T, _B)); h = np.where(y > yc, t, b); D = [(np.sqrt((x/w)**2 + ((y - yc)/h)**2 + ((z - zc)/.06)**2 + 1e-9) - 1)*np.minimum(w, h)]
    L = np.array(LIN_C); u = PESO_U.largo(P); c = np.stack([np.interp(u, np.linspace(0, 1, 26), L[:, j]) for j in range(3)], 1); D.append(np.sqrt(x*x + ((P - c)[:, 1:]**2).sum(1) + 1e-9) - np.interp(u, [q[0] for q in _CU], [q[3] for q in _CU]))
    Pp = np.stack([x, y, z], 1)
    for k in PATAS:
        c, R, e = bola_anca(k); d = Pp - c; al = d @ e; D.append((np.sqrt((d*d).sum(1) - al*al*(0 if k == 'Brazo' else .20) + 1e-9) - R*.98)); Q, la = _eje_pata(k); f = _LEJ[k]; u = f.largo(Pp); D.append(np.linalg.norm(Pp - np.stack([np.interp(u, la, Q[:, j]) for j in range(3)], 1), axis=1) - np.interp(u, la, RAD[k]))
    D = np.array(D); K = .050; m_ = D.min(0); return m_ - K*np.log(np.exp(-(D - m_)/K).sum(0))
_LEJ = {k: linea(['a', 'b'], _eje_pata(k)[0], (0, 1)) for k in PATAS}
def cuerpo_n(P):
    P = np.asarray(P, float); h = .006; G = np.concatenate([P + h*e*q for e in np.eye(3) for q in (1, -1)]); f = _campo(G).reshape(6, -1); n = np.stack([f[0] - f[1], f[2] - f[3], f[4] - f[5]], 1); return n/np.maximum(1e-9, np.linalg.norm(n, axis=1, keepdims=True))

# ------------------------------------------------------------------ cómo se pinta lo demás
def _m(a, b, t): t = np.clip(t, 0, 1)[:, None]; return a*(1 - t) + b*t
liso = lambda c: (lambda P, N: np.repeat(np.asarray(c)[None], len(P), 0))
def solo(h): return lambda P: ([h], np.ones((len(P), 1)))
def fijo(f, p0): n, w = f(np.asarray(p0, float)[None]); return lambda P: (n, np.repeat(w, len(P), 0))
def pin(a, b, eje=1): return lambda P, N: _m(C[a], C[b], np.asarray(N)[:, eje]*.55 + .45)

# ------------------------------------------------------------------ gestos que se arman con los huesos
def parpados(l, arriba=1.0, abajo=1.0, ladeo=0.0):
    """1 = abierto, 0 = cerrado; más de 1 = bien abierto; abajo menos de 0 = sonríe con los ojos. ladeo > 0: enojo."""
    q = 1 if l == 'R' else -1; n = OJO_N*(q, 1, 1); t = marco(n, Y)[1]; e = np.cross(n, t); la = eje_giro(n, q*ladeo); return {f'Parpado_{l}': dict(r=la @ eje_giro(e, 1.12*arriba)), f'ParpadoBajo_{l}': dict(r=eje_giro(e, -.98*abajo))}
def mirada(x=0.0, y=0.0): return ry(math.radians(x)) @ rx(math.radians(-y))


# ------------------------------------------------------------------ las proporciones: se modela estirado y al final se acomoda, hueso por hueso, como si lo moviera el esqueleto
def _cuelga(n, n0):
    while n:
        if n == n0: return True
        n = H[n][1]
    return False
ESC_CAB = 1.15; _NUCA = np.array(H['Cabeza'][0])
def acomodo(n):
    """(escala, corrida) de cada hueso: cabeza más grande, cuello y patas más cortos, tronco más ancho y corto."""
    if _cuelga(n, 'Cabeza'): return np.ones(3)*ESC_CAB, _NUCA*(1 - ESC_CAB) + V(0, -.134, -.016)
    if n == 'Cuello_2': return np.ones(3), V(0, -.110, -.018)
    if n in ('Cuello_1', 'Pechera'): return np.ones(3), V(0, -.086, -.018)
    if any(n.startswith(x) for t in TRAMO.values() for x in t): return V(1.05, .88, .94), V(0, 0, 0)
    return (V(1.05, 1.0, .94), V(0, -.072, 0)) if n != 'Raiz' else (np.ones(3), V(0, 0, 0))
def final(n, p): e, t = acomodo(n); return np.asarray(p, float)*e + t          # dónde queda, en la figura terminada, un punto del hueso n
class Ciervo(Suave):
    def _armar(s, nombres, ix):
        P, N, C_, J, W, U, V2, I = super()._armar(nombres, ix); A = {i: acomodo(n) for n, i in ix.items()}; E = np.array([A[i][0] for i in range(len(ix))]); T = np.array([A[i][1] for i in range(len(ix))]); w = W.astype(float)/255; e = np.einsum('ij,ijk->ik', w, E[J])
        P = P*e + np.einsum('ij,ijk->ik', w, T[J]); N = N/e; return P, N/np.linalg.norm(N, axis=1, keepdims=True), C_, J, W, U, V2, I


# ------------------------------------------------------------------ el modelo
def construir(d=1.0, hornear=True):
    """d: cuánto detalle (1 = entero; .5 = el liviano para celulares viejos)."""
    m = Ciervo('Astarco', 41); m.jit, m.jit_p = .008, .008; n_ = lambda k, mi=3: max(mi, int(round(k*d)))
    m.material('Piel', TINTA); m.material('Pelo', TINTA); m.material('Mojado', (.62,)*3, alfa=.9); m.material('Marfil', TINTA, alfa=.8); m.material('Tela', TINTA, alfa=.7); m.material('Flor', (.62,)*3, alfa=.6); m.material('Pluma', (.60,)*3); m.material('Brillo', emis=(1, 1, 1), fuerza=1.15)
    for n in orden_h(): m.pieza(n, *H[n])
    tronco(m, d, n_); cuello(m, d, n_); cabeza(m, d, n_); boca(m, d, n_); ojos(m, d, n_); nariz(m, d, n_); orejas(m, d, n_)
    for k in PATAS:
        for l, q in (('R', 1), ('L', -1)): pata(m, k, l, q, d, n_)
    pelaje(m, d, n_); brazales(m, d, n_); astas(m, d, n_); cuerda(m, d, n_); flecha(m, d, n_); copihues(m, d, n_); saeta(m, d, n_)
    if hornear:
        par = [(f, np.array(f[2])) for n in H if 'Parpado' in n for f in m.piezas[n]['caras']]; sin = [n for n in H if n.startswith(('Flor_', 'G_Ala_', 'Flecha', 'Cuerda', 'Oreja'))]; fl = [(f, np.array(f[2])) for n in sin for f in m.piezas[n]['caras']]
        ap = {n: m.piezas[n]['caras'] for n in sin}
        for n in sin: m.piezas[n]['caras'] = []          # lo que aparece y desaparece no le hace sombra a nadie
        m.hornear_luz(sin_mats=('Brillo',), dist=.30, minimo=.48, gama=.9, tinte=(1.0, 1.0, 1.0), suelo=0.0)
        for n in sin: m.piezas[n]['caras'] = ap[n]
        for f, c in par: f[2] = c*1.12 if f[3] == 'Pelo' else c*.95
    for n in H: m.piezas[n]['pivote'] = final(n, H[n][0])
    return m
def orden_h():          # las madres primero
    r = []
    def pon(n):
        if n in r: return
        if H[n][1]: pon(H[n][1])
        r.append(n)
    for n in H: pon(n)
    return r


def tronco(m, d, n_):
    n = 4*n_(8, 4); m.en('Cuerpo'); S = []
    for z in np.concatenate([.42 + .05*np.sin(np.linspace(1, 0, n_(4, 2) + 1)[:-1]*math.pi/2), np.linspace(.42, -.41, n_(34, 14)), -.41 - .062*np.sin(np.linspace(0, 1, n_(6, 3) + 1)[1:]*math.pi/2)]): yc, w, t, b = tron(min(.42, max(-.41, z))); f = math.sqrt(max(.0004, 1 - max(0, (-z - .41)/.0622, (z - .42)/.0502)**2)); S.append(ovalo((0, yc, z), X, Y, w*f, t*f, b*f, n=n, p=2.2))
    with m.con(**{**PELO, **envuelto(_tubo)}, nor=(cuerpo_n, .92), col=pinto(oscuro_t, pinta_t), peso=PESO_T, vuela=0, par=claro_t): m.manto(S, NEU, fuera=lambda c: (0, tron(min(.40, max(-.38, c[2])))[0], min(.40, max(-.38, c[2]))), cerrado=True)


def cuello(m, d, n_):
    m.en('Cuello_1'); n = 4*n_(7, 4); S = []
    for u in np.linspace(0, 1, n_(22, 10)): y, z, w, h = cue(u); T = uni(cue_p(min(1, u + .03)) - cue_p(max(0, u - .03))); ar = uni(np.cross(T, X)); ar = ar if ar[2] > 0 else -ar; S.append(ovalo((0, y, z), X, ar, w, h, h*.92, n=n, p=2.15))
    L = np.array(LIN_C)
    with m.con(**{**PELO, **envuelto(_tubo_u), 'grupo': 'cuello'}, nor=(cuerpo_n, .85), col=pinto(oscuro_u), peso=PESO_U, vuela=0, par=claro_u): m.manto(S, NEU, fuera=lambda c: L[int(np.argmin(np.linalg.norm(L - c, axis=1)))], cerrado=True)


def _arcos(z, ns, ni):
    w, ys, yb, yi = cab(z); A, B = [], []; mo = math.exp(-((z - .80)/.05)**2)
    for k in range(ns + 1): a = math.pi*k/ns; c, s = math.cos(a), math.sin(a); g_ = 1 + .06*math.sin(min(math.pi, 2.0*min(a, math.pi - a)))*(1 - mo) + .10*mo*math.exp(-((min(a, math.pi - a) - .35)/.35)**2); A.append((w*g_*math.copysign(abs(c)**(2/2.25), c), yb + (ys - yb)*abs(s)**(2/2.0), z))
    for k in range(ni + 1): a = math.pi + math.pi*k/ni; c, s = math.cos(a), math.sin(a); B.append((w*math.copysign(abs(c)**(2/2.5), c), yb - (yb - yi)*abs(s)**(2/2.1), z))
    return np.array(A), np.array(B)
def cabeza(m, d, n_):
    ns, ni = 2*n_(16, 6), 2*n_(9, 4); u = np.linspace(0, 1, n_(14, 7) + 1)[1:]; Zs = [.262, .278] + list(np.linspace(.30, ZB, n_(14, 6) + 1)) + list(ZB + (ZN - ZB)*np.sin(u*math.pi/2)**.92); S = [_arcos(z, ns, ni) for z in Zs]; cen = lambda c: (0, 1.05 if c[2] > .60 else 1.09, min(max(c[2], .38), .74)); m.en('Cabeza')
    ca = dict(PELO, **{**envuelto(_craneo), 'grupo': 'cab', 'col': pinto(oscuro_h), 'vuela': 0, 'par': claro_h})
    with m.con(**ca): m.manto([s[0] for s in S], NEU, fuera=cen)
    def pq(P): P = np.asarray(P, float); ma = np.clip((P[:, 2] - (ZB - .12))/.15, 0, 1); ma = ma*ma*(3 - 2*ma); return ['Cabeza', 'Mandibula'], np.stack([1 - ma, ma], 1)
    m.pq = pq
    with m.con(**{**ca, 'peso': pq}): m.manto([s[1] for s in S], NEU, fuera=cen)
    F = [s for z, s in zip(Zs, S) if z >= ZB - 1e-6]
    for lado in (0, 1):          # los labios, hacia adentro
        bo = np.array([[s[lado][0 if k == 0 else -1] if lado == 0 else s[1][-1 if k == 0 else 0] for s in F] for k in (0, 1)]); bo = np.concatenate([bo[0], bo[1][::-1][1:]]); den = bo*(.93, 1, 1) + (0, .012 if lado == 0 else -.010, -.012); den[:, 2] = np.maximum(den[:, 2], ZB - .02)
        with m.con(suav=.6, grupo=f'labio{lado}', peso=pq if lado else None, par=7): m.manto([bo, den], C['PES'], mat='Mojado', fuera=lambda c, q=lado: (0, c[1] + (.3 if q == 0 else -.3), .70), jit=0)
    up = np.array([s[0][0] for s in F]); Q = [p*(-1, 1, 1) for p in up] + [p for p in up[::-1][1:]]; L = []
    for k, p in enumerate(Q): t = uni(Q[min(k + 1, len(Q) - 1)] - Q[max(k - 1, 0)]); nn = uni(np.cross(t, Y)); nn = nn if np.dot(nn, p - V(0, p[1], .62)) > 0 else -nn; L.append((p + nn*.0012, nn))
    with m.con(suav=0, par=7): m.trazo(L, .0055, .0036, C['BO'], 'Mojado', perfil=lambda u: .45 + .55*min(1, 5.5*min(u, 1 - u))**.7)
    r = [x for x in m.pegar(['Cabeza'], [(0, y, 1.2) for y in np.linspace(1.068, 1.0145, 6)], [(0, 0, -1)]*6) if x]
    with m.con(suav=0, par=7): m.trazo([(p + n*.0012, n) for p, n in r], .0050, .0034, C['BO'], 'Mojado', perfil=lambda u: .75)
    for q in (1, -1):
        e = L[-1] if q > 0 else L[0]; r = [x for x in m.pegar(['Cabeza'], [e[0] + V(q*.3, .026*t, -.003 - .036*t) for t in (0, .35, .7, 1)], [(-q, 0, 0)]*4) if x]
        with m.con(suav=0, par=7): m.trazo([(p + n*.001, n) for p, n in r], .0062, .0034, C['BO'], 'Mojado', perfil=lambda u: 1.0 - .75*u)


def boca(m, d, n_):
    Zs = np.linspace(ZB - .05, ZN - .022, n_(8, 4)); na = 2*n_(7, 4); A, B = [], []
    for z in Zs:
        w, ys, yb, yi = cab(z); w *= .93; a_, b_ = [], []
        for k in range(na + 1): a = math.pi*k/na; a_.append((w*math.cos(a), yb + .004 + min(.026, (ys - yb)*.28)*math.sin(a), z)); b_.append((w*math.cos(a), yb - .005 - min(.040, (yb - yi)*.62)*math.sin(a), z))
        A.append(a_); B.append(b_)
    osc = lambda P, N: _m(C['B2'], C['B0'], (np.asarray(P)[:, 2] - .62)/.18); bo = dict(suav=.8, col=osc, mezcla=.5, par=7); m.en('Cabeza')
    with m.con(**bo, grupo='paladar'): m.manto(A, C['B1'], mat='Mojado', fuera=lambda c: (c[0]*2.2, c[1] + .5, c[2]), jit=0)
    z0 = Zs[0]; w, ys, yb, yi = cab(z0); G = [[(w*.95*f*math.cos(a), yb - .012 + .060*f*math.sin(a), z0 + .010 - .02*(1 - f)) for a in np.linspace(0, TAU, 2*n_(8, 5) + 1)] for f in (1.0, .6, .02)]
    with m.con(**{**bo, 'col': liso(C['B2'])}, grupo='fondo'): m.manto(G, C['B2'], mat='Mojado', fuera=lambda c: (c[0], c[1], c[2] - 1), jit=0)
    m.en('Mandibula')
    with m.con(**bo, grupo='piso'): m.manto(B, C['B1'], mat='Mojado', fuera=lambda c: (c[0]*2.2, c[1] - .5, c[2]), jit=0)
    for j in range(4):          # solo dientes de abajo, como los ciervos
        x = (j - 1.5)*.0118; p = V(x, .988, .816 - abs(x)*.5)
        with m.con(suav=.8, grupo=f'di{j}', par=7, col=liso(C['D0'])): m.loft([ovalo(p + Y*y, X, Z, .0062*f, .0040*f, n=n_(8, 5), p=2.6) for y, f in ((-.006, 1), (.006, 1.0), (.013, .85), (.015, .3))], C['D0'], 'Marfil', (False, True), jit=0)
    m.en('Lengua'); pl = linea(['Mandibula', 'Lengua', 'Lengua_Punta'], [V(0, .980, .60), V(0, .982, .81)], (.05, .45, .86))
    S = [ovalo((0, y_, z), X, Y, w_, h_, n=n_(12, 7), p=2.2) for z, y_, w_, h_ in ((.610, .980, .034, .011), (.655, .982, .040, .012), (.710, .984, .039, .012), (.760, .985, .035, .010), (.790, .985, .026, .008), (.807, .984, .012, .005), (.813, .984, .002, .002))]
    with m.con(suav=.95, grupo='lengua', pliegue=80, peso=pl, par=7, col=lambda P, N: _m(C['L1'], C['L0'], np.asarray(N)[:, 1]*.6 + .4)): m.loft(S, C['L0'], 'Mojado', (True, False), jit=0)


def nariz(m, d, n_):
    m.en('Nariz'); c = V(0, 1.084, .828); k = 2*n_(10, 5); G = []
    for be in np.linspace(.02, 2.0, n_(9, 5)):
        fi = []
        for a in np.arange(k)*TAU/k: co, si = math.cos(a), math.sin(a); r = math.sin(be); fi.append(c + V(.043*r*co*(1 + .18*max(0, si)), .031*r*si*(1.0 if si > 0 else 1.15 - .40*co*co) + .003, .030*math.cos(be) - .010*max(0, -si)*r))
        G.append(fi)
    with m.con(suav=.95, grupo='nariz', pliegue=80, par=7, col=pin('NE1', 'NE0')): m.manto(G, C['NE0'], mat='Mojado', fuera=lambda p: c, cerrado=True, jit=0)
    for q in (1, -1):
        with m.con(suav=.5, grupo=f'oll{q}', par=7): m.loft([ovalo(c + V(q*.021, -.004, .0225 + z), uni((1, 0, -q*.35)), uni((q*.45, 1, 0)), .0100*f, .0072*f, n=n_(10, 6), p=2) for z, f in ((-.010, 1.0), (-.001, 1.0), (.0015, .80), (-.004, .30), (-.006, .02))], C['PES']*.5, 'Mojado', (False, False), jit=0)


# ------------------------------------------------------------------ los ojos
def _casco(c, n, r, a0, a1, b0, b1, na, nb):
    s, t = marco(n, Y); return np.array([[c + r*(n*math.cos(al)*math.cos(be) + s*math.sin(al)*math.cos(be) + t*math.sin(be)) for al in np.linspace(a0, a1, nb + 1)] for be in np.linspace(b0, b1, na + 1)])
def ojos(m, d, n_):
    """Ojos verdes, grandes y tranquilos, con pestañas. El iris y la pupila los dibuja el sombreador."""
    for l, q in (('R', 1), ('L', -1)):
        c, n = OJO*(q, 1, 1), OJO_N*(q, 1, 1); s, t = marco(n, Y); R = R_OJO; na = 2*n_(15, 8); m.en('Ojo_' + l); cor = lambda be, r: np.array([c + r*(n*math.cos(be) + (s*math.cos(a) + t*math.sin(a))*math.sin(be)) for a in np.arange(na)*TAU/na])
        with m.con(suav=1.0, grupo='ojo' + l, par=3, vuela=0, largo=lambda P, c=c, s=s: (np.asarray(P) - c) @ s/R, canta=lambda P, c=c, t=t: (np.asarray(P) - c) @ t/R): m.loft([cor(be, R) for be in np.linspace(.0, 2.0, n_(20, 8))], np.ones(3), 'Mojado', (False, False), jit=0, jit_p=0)
        m.en('Cabeza')
        for x, y, rx_, ry_ in ((.28*-q, .34, .225, .205), (-.30*-q, -.30, .100, .090)):
            ce = uni(n + s*x + t*y); s2, t2 = marco(ce, Y); k_ = n_(12, 8)
            with m.con(suav=0, par=7): m.loft([np.array([c + (R*1.006 + .0010*(1 - f))*uni(ce + (s2*math.cos(a)*rx_ + t2*math.sin(a)*ry_)*f) for a in np.arange(k_)*TAU/k_]) for f in (1.0, .55, .02)], (1, 1, 1), 'Brillo', (False, False), jit=0, jit_p=0)
        an = np.arange(na)*TAU/na; A = [c + R*1.02*(n*math.cos(1.17) + (s*math.cos(a) + t*math.sin(a))*math.sin(1.17)) for a in an]; ra = [.0062 + .0030*max(0, math.sin(a))**1.5 for a in an]; sec = []
        for k in range(na): r_ = uni(A[k] - c - n*np.dot(A[k] - c, n)); sec.append([A[k] + ra[k]*(r_*math.cos(b) + n*math.sin(b)) for b in np.arange(n_(8, 5))*TAU/n_(8, 5)])
        sec.append(sec[0])
        with m.con(suav=.95, grupo='reb' + l, par=7, col=pin('PI0', 'LI0')): m.manto(np.array(sec), C['LI0'], mat='Tela', fuera=lambda p, A=np.array(A): A[np.argmin(np.linalg.norm(A - p, axis=1))], cerrado=True, jit=0)
        for nom, b0, b1, r_ in (('Parpado_' + l, .0, 1.62, 1.050), ('ParpadoBajo_' + l, -2.05, .0, 1.034)):
            m.en(nom); G = _casco(c, n, R*r_, -1.50, 1.50, b0, b1, n_(12, 5), 2*n_(12, 5)); ar = nom.startswith('Parpado_')
            with m.con(**{**PELO, 'grupo': nom, 'col': pinto(), 'vuela': 0, 'par': -.5, **envuelto(lambda P, c=c, s=s, t=t: (.7 - (P - c) @ t*.9, .3 + (P - c) @ s*.9))}): m.manto(G, NEU, fuera=lambda p, c=c: c, jit=0)
            bo = G[0] if ar else G[-1]; de = c + (bo - c)*.950
            with m.con(suav=.5, grupo=nom + 'b', par=7): m.manto([bo, de], C['PES'], mat='Mojado', fuera=lambda p, ar=ar, t=t: p + t*(1 if ar else -1), jit=0)
            nb = 2*n_(9, 5); an_ = np.linspace(-1.36, 1.36, nb + 1); sg = 1 if ar else -1; an2 = lambda al: .010 + (.085 if ar else .016)*max(0, math.cos(al*1.09))**.55; fila = lambda f: [c + R*(r_ + .010)*(n*math.cos(al)*math.cos(f*an2(al)*sg) + s*math.sin(al)*math.cos(f*an2(al)*sg) + t*math.sin(f*an2(al)*sg)) for al in an_]
            with m.con(suav=.8, grupo=nom + 'p', par=7): m.manto([fila(0), fila(.5), fila(1)], C['PES'], mat='Mojado', fuera=lambda p, c=c: c, jit=0)
            if ar:          # pestañas largas hacia afuera: es coqueto
                for i, (al, L) in enumerate(((.62, .034), (.86, .043), (1.08, .046), (1.27, .038))):
                    al *= q if np.dot(s, X*q) > 0 else -q; al = al if np.dot(s*math.sin(al), X*q) > 0 else -al; r0 = uni(n*math.cos(al) + s*math.sin(al)); p0 = c + R*1.055*r0; dr = uni(r0*.9 + t*(.42 - .10*i) + X*q*.25)
                    with m.con(suav=.6, grupo=f'pes{l}{i}', par=7): m.tubo([p0 - dr*.004, p0 + dr*L*.45 + t*.002, p0 + dr*L*.8 + t*.008, p0 + dr*L + t*.016], [.0050, .0040, .0024, .0004], C['PES'], 'Mojado', n=n_(6, 4), jit=0)


# ------------------------------------------------------------------ las orejas: hojas largas
def orejas(m, d, n_):
    for l, q in (('R', 1), ('L', -1)):
        s_ = np.array((q, 1, 1.0)); b0 = OREJA_B*s_; up = OREJA_UP*s_; nn = uni((q*.22, -.06, .95)); nn = uni(nn - up*np.dot(nn, up)); la = np.cross(up, nn); L = L_OR; us = np.linspace(0, 1, n_(18, 8)); xs = np.linspace(-1, 1, 2*n_(8, 4) + 1); w = lambda u: .066*math.sin(math.pi*min(1, .10 + .90*u)**.80)**.85*(1 if u < .97 else .6) + .004; ho = lambda u: .034*(1 - u)**.7 + .006; do = lambda u: -.030*u*u          # la punta cae un poco hacia atrás
        pt = lambda u, x, k: b0 + up*L*u + nn*(do(u) - ho(u)*(1 - x*x) - (.013*(1 - .5*u) if k else 0)*(1 - x*x*x*x)) + la*w(u)*x
        A, B = [[pt(u, x, 0) for x in xs] for u in us], [[pt(u, x, 1) for x in xs] for u in us]; pe = linea(['Oreja_' + l, 'OrejaPunta_' + l], [b0, b0 + up*L], (.30, .72)); m.en('Oreja_' + l); h_ = lambda P: (np.asarray(P, float) - b0) @ up/L; x_ = lambda P: np.abs((np.asarray(P, float) - b0) @ la)
        with m.con(suav=.95, grupo='ori' + l, pliegue=85, par=7, peso=pe, col=lambda P, N: _m(C['RO0'], C['RO1'], np.exp(-(x_(P)/.026)**2)*(1.05 - h_(P)))): m.manto(A, C['RO0'], mat='Tela', fuera=lambda p: p - nn, jit=0)
        with m.con(**{**PELO, 'grupo': 'ore' + l, 'col': pinto(lambda P: _sm(.62, .95, h_(P))*.9), 'peso': pe, 'vuela': 0, 'par': -.5, **envuelto(lambda P: ((P - b0) @ up + .2, (P - b0) @ la))}): m.manto(B, NEU, fuera=lambda p: p + nn, jit=0); [m.manto([[a[k] for a in A], [b[k] for b in B]], NEU, fuera=lambda p, k=k: p - la*(1 if k else -1), jit=0) for k in (0, -1)]
        for i, (u, x, Lm) in enumerate(((.03, -.62, .100), (.02, -.30, .130), (.02, .0, .140), (.02, .30, .132), (.04, .62, .104), (.13, -.45, .110), (.12, -.12, .128), (.12, .20, .126), (.14, .50, .106))[::1 if d > .8 else 2]): p = pt(u, x, 0); mecha(m, p, nn, uni(up + la*x*.42 + nn*.10), Lm, .0105 if d > .8 else .016, .0060, 2, 0, fijo(pe, p), alza=.13, sube=.0, nk=5 if d > .8 else 4)


# ------------------------------------------------------------------ patas
def pata(m, k, l, q, d, n_):
    a, b, c, e, tr = PATAS[k]; s = np.array((q, 1, 1.0)); a, b, c, e = a*s, b*s, c*s, e*s; de = k == 'Brazo'; n1, n2, n3, n4 = (f'{x}_{l}' for x in TRAMO[k]); ini = a + (a - b)*.30 + V(-q*.035, .02, 0); fin = e + V(0, -.012, .004); Q = np.array([ini, a, a*.5 + b*.5, b, b*.5 + c*.5, c, c*.5 + e*.5, e, fin]); la = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))]); la /= la[-1]
    f = linea([tr, HOM[k] + '_' + l, n1, n2, n3], Q, (la[1]*.35, la[1]*1.05, la[1]*.52 + la[3]*.48, (la[3] + la[5])/2, la[5] + .055)); P_ = lambda u: np.array([np.interp(u, la, Q[:, j]) for j in range(3)])
    us = np.linspace(0, 1, n_(34, 14)); PT = np.array([np.mean([P_(min(1, max(0, u + h))) for h in (-.035, -.018, 0, .018, .035)], 0) for u in us]); ra = lambda u: np.interp(u, la, RAD[k]); S = []
    for i, u in enumerate(us): T = uni(PT[min(i + 1, len(us) - 1)] - PT[max(i - 1, 0)]); la_, ar = marco(T, (0, 0, 1)); an = 1.0 + (0 if de else .22*math.exp(-((u - la[2])/.13)**2)); S.append(ovalo(PT[i], la_, ar, ra(u)*.90, ra(u)*1.06*an, n=2*n_(8, 4), p=2.15))
    yo = c[1] + .070; osc = lambda P: _sm(yo, yo - .11, np.asarray(P)[:, 1])*.95; m.en(n1)
    def nor_p(P): P = np.asarray(P, float); return cuerpo_n(P) if P[:, 1].mean() > .40 else None
    with m.con(**{**PELO, **envuelto(_pata(Q, q)), 'nor': (nor_p, .90), 'grupo': 'pata' + k + l, 'col': pinto(osc), 'peso': f, 'vuela': 0, 'par': lambda P: np.clip((.105 if de else .085) - np.abs(np.asarray(P)[:, 0]) - .4*np.maximum(0, .34 - np.asarray(P)[:, 1]), -.9, .9)}): m.loft(S, NEU, jit=0)
    ca, rh, _ = bola_anca(k, q); ej = marco(uni(b - a), Y)
    with m.con(**{**PELO, **envuelto(_tubo), 'nor': (cuerpo_n, .95), 'grupo': 'hom' + k + l, 'col': pinto(None, pinta_t if de else pinta_a), 'peso': solo(HOM[k] + '_' + l), 'vuela': 0, 'par': -.6}): m.loft([np.array([ca + rh*(uni(b - a)*-math.cos(be)*(1 if de else 1.12) + (ej[0]*math.cos(x)*.86 + ej[1]*math.sin(x))*math.sin(be)) for x in np.arange(2*n_(9, 4))*TAU/(2*n_(9, 4))]) for be in np.linspace(.03, math.pi - .03, n_(10, 5))], NEU, jit=0)
    m.brazo = getattr(m, 'brazo', {}); m.brazo[k + l] = (f, PT, us, ra, la)
    # la pezuña, partida en dos, y los dos deditos de atrás
    m.en(n4); lt = X; ad = uni((q*.10, 0, 1.0))
    for x in (1, -1):
        o = V(e[0], 0, e[2]) + lt*x*.0228; sec = []
        for y, zc, w, h1, h2, cu in ((.0585, .004, .0250, .029, .029, 0), (.044, .012, .0272, .039, .031, 0), (.020, .021, .0283, .053, .031, 0), (.003, .026, .0283, .061, .031, 0), (.0, .026, .0250, .056, .027, 0)):
            sec.append(ovalo(o + ad*zc + Y*y + lt*x*.004*(1 - y/.06), lt, ad, w*.82, h1, h2, n=n_(12, 6), p=2.3))
        with m.con(suav=.85, grupo=f'pez{n4}{x}', pliegue=50, par=7, col=lambda P, N: _m(C['U1'], C['U0'], np.asarray(P)[:, 1]/.05)): m.loft(sec, C['U1'], 'Marfil', (True, True), jit=0)
        with m.con(suav=.9, grupo=f'ded{n4}{x}', par=7): m.gema(e + V(lt[0]*x*.021, -.004, -.034), uni((x*.2, -1, -.35)), .0095, .013, C['U1'], 'Marfil', n=n_(8, 5), jit=0)


# ------------------------------------------------------------------ el pelaje largo: pechera, crin, cola, mejillas y puños
def mecha(m, p, n, d_, L, w, g_, tipo, osc=0.0, peso=None, alza=.13, sube=.06, cae=(0, 0, 0), nk=5, to=1.0, comba=.42, base=.55):
    p, n = np.asarray(p, float), uni(n); d_ = uni(np.asarray(d_, float) - n*np.dot(d_, n)); cae = np.asarray(cae, float); S0 = np.cross(n, d_); o1, o2 = m.az.uniform(0, 2), m.az.uniform(0, 2)
    cen = lambda u: p - n*g_*.9 + d_*L*u + n*L*(alza*2*u*(1.15 - u) + sube*u*u) + cae*L*u*u; sec = []
    for u, f in ((0, base), (.25, .95), (.52, 1.0), (.78, .66), (.94, .27), (1.0, .02)):
        T = uni(cen(u + .02) - cen(u - .02)); N_ = uni(n - T*np.dot(n, T)); S_ = np.cross(N_, T); sec.append(np.array([cen(u) + S_*w*f*math.cos(a) + N_*g_*(.45 + .55*f)*(1.0 if math.sin(a) > 0 else .45)*math.sin(a) for a in (TAU*(k + .25)/nk for k in range(nk))]))
    h = lambda P: np.clip((np.asarray(P, float) - p) @ d_/L, 0, 1); id_ = f'me{len(m.piezas[m.act]["caras"])}{m.act}'; c0 = .80*to*np.array((1, 1 - osc, 1))
    luz = lambda P: n + S0*np.clip((np.asarray(P, float) - p) @ S0/w, -1, 1)[:, None]*comba + d_*(.28*h(P) - .10)[:, None]
    with m.con(suav=.92, grupo=id_, pliegue=85, largo=lambda P: o1 + (np.asarray(P, float) - p) @ d_, canta=lambda P: o2 + (np.asarray(P, float) - p) @ S0*.8, vuela=0, par=lambda P: tipo + .9*h(P), nor=(luz, 1.0), peso=peso): m.loft(sec, c0, 'Piel', (False, False), jit=0, jit_p=.035)
def pelaje(m, d, n_):
    az = np.random.RandomState(21); fl = d < .8; nk = 4 if fl else 5; gr = 1.35 if fl else 1.0; J = lambda q=.12: 1 + az.uniform(-q, q)
    # la pechera: una bufanda de pelo crema que cae de la garganta al pecho
    filas = [(u, a) for i, u in enumerate(np.arange(.84, .02, -.082*(1.35 if fl else 1))) for a in np.linspace(-1, 1, max(3, int(round((8 if i > 1 else 6)/gr)))) + (.10 if i % 2 else 0)]; O, D, I = [], [], []
    for u, a in filas: y, z, w, h = cue(u); T = uni(cue_p(min(1, u + .03)) - cue_p(max(0, u - .03))); ar = uni(np.cross(T, X)); ar = ar if ar[2] > 0 else -ar; b = a*1.22; dr = uni(ar*math.cos(b) + X*math.sin(b)); O.append(cue_p(u) + dr*.5); D.append(-dr); I.append((u, a, T))
    for r, (u, a, T) in zip(m.pegar(['Cuello_1', 'Cuerpo'], O, D), I):
        if r is None: continue
        p, n = r; ce = 1 - abs(a); m.en('Pechera'); pe = lambda P, w0=min(.72, .25 + .6*ce), q=fijo(PESO_U, p): (lambda h, W: (list(h) + ['Pechera'], np.concatenate([W*(1 - w0*np.clip((p[1] - np.asarray(P)[:, 1])/.10, 0, 1))[:, None], (w0*np.clip((p[1] - np.asarray(P)[:, 1])/.10, 0, 1))[:, None]], 1)))(*q(P))
        mecha(m, p, n, uni(-T + X*a*.42 + n*.10), (.120 + .046*ce)*gr**.6*J(), .0248*gr**.7*J(), .0125, 2, 0, pe, alza=.17, sube=.12, cae=(-a*.10, -.12, 0), nk=nk, to=J(.05))
    # y sigue por el pecho
    Q = [(x*.040*gr, .705 - .042*gr*j - abs(x)*.010) for j in range(int(round(6/gr))) for x in np.arange(-3, 3.1) + (.5 if j % 2 else 0) if abs(x)*gr < 3.2 - .25*j]
    for r, (x, y) in zip(m.pegar(['Cuerpo'], [(x*1.6, y, 1.0) for x, y in Q], [(-x*.8, 0, -1) for x, y in Q]), Q):
        if r and r[1][2] > .22: m.en('Cuerpo'); mecha(m, r[0], r[1], uni(V(x*1.8, -1, .10)), .112*gr**.6*J(), .0235*gr**.7, .0115, 2, 0, fijo(PESO_T, r[0]), alza=.15, sube=.10, cae=(0, -.10, 0), nk=nk, to=J(.05))
    # la crin: corta y parada, de la nuca a la cruz
    O, D, I = [], [], []
    for i, u in enumerate(np.linspace(.90, .08, 10 if fl else 17)):
        for x in ((0,) if i % 2 else (-.020, .020)): c_ = cue_p(u); T = uni(cue_p(min(1, u + .03)) - cue_p(max(0, u - .03))); at = uni(np.cross(T, X)); at = at if at[2] < 0 else -at; O.append(c_ + at*.5 + X*x); D.append(-at); I.append((T, at))
    for r, (T, at) in zip(m.pegar(['Cuello_1', 'Cuerpo'], O, D), I):
        if r: m.en('Cuello_1'); mecha(m, r[0], uni(r[1] + T*.2), uni(-T*.9 + at*.30), .070*gr**.5*J(), .0210*gr**.5, .0110, 1, .80, fijo(PESO_U, r[0]), alza=.20, sube=.12, nk=nk, to=J(.06))
    for r in m.pegar(['Cuerpo'], [(.012*(-1)**i, 1.2, z) for i, z in enumerate(np.linspace(.20, -.36, 6 if fl else 10))], [(0, -1, 0)]*(6 if fl else 10)):
        if r: m.en('Cuerpo'); mecha(m, r[0], r[1], (0, .05, -1), .066*gr**.6*J(), .0190*gr**.6, .0080, 1, .80, fijo(PESO_T, r[0]), alza=.07, sube=.03, nk=nk)
    # la cola: por arriba oscura, por abajo blanca como bandera
    c1, c2 = np.array(H['Cola_1'][0]), np.array(H['Cola_2'][0]); fin = c2 + V(0, -.020, -.055); pc_ = linea(['Cadera', 'Cola_1', 'Cola_2'], [c1 + V(0, 0, .05), c1, c2, fin], (.10, .45, .80)); m.en('Cola_1')
    S = [ovalo(p, X, uni((0, 1, -.35)), w, h, n=2*n_(7, 4), p=2.1) for p, w, h in ((c1 + V(0, -.004, .040), .036, .030), (c1, .044, .034), (c1*.5 + c2*.5, .046, .033), (c2, .038, .027), (c2*.45 + fin*.55, .023, .017), (fin, .003, .003))]
    with m.con(**{**PELO, 'grupo': 'cola', 'col': pinto(lambda P: np.ones(len(P))*.6), 'peso': pc_, 'vuela': 0, 'par': lambda P: np.clip((c1[1] - .012 - np.asarray(P)[:, 1]) - (c1[2] - np.asarray(P)[:, 2])*.18, -.9, .9), **envuelto(lambda P: (1.2 - P[:, 2], P[:, 0]))}): m.loft(S, NEU, jit=0)
    for i, t in enumerate(np.linspace(0, .88, 5 if fl else 7)):
        ce = curva([(0, c1), (.55, c2), (1, fin)], t); w = float(np.interp(t, [0, .3, .7, 1], [.040, .044, .032, .010])); N = 6 if fl else 8
        for k in range(N): b = TAU*(k + (.5 if i % 2 else 0))/N; n = X*math.sin(b) + uni(V(0, 1, -.35))*math.cos(b); arr = math.cos(b) > .15; m.en('Cola_1'); mecha(m, ce + n*w*.86, n, uni(V(math.sin(b)*.42, .10 if arr else -.62, -1)), (.082 if arr else .112)*gr**.5*J(), .0220*gr**.5, .0100, 1 if arr else 2, .55 if arr else 0, fijo(pc_, ce), alza=.20, sube=.14, nk=nk, to=1.0 if arr else 1.12)
    # la coronilla, entre las astas; las mejillas y las cejas
    for x, z, L in ((0, .560, .075), (.026, .535, .078), (-.026, .535, .078), (.012, .505, .070), (-.014, .500, .070)):
        r = m.pegar(['Cabeza'], [(x, 1.6, z)], [(0, -1, 0)])[0]; m.en('Cabeza'); mecha(m, r[0], r[1], uni(V(x*6, .20, 1)), L*J(), .0200, .0100, 1, .35, None, alza=.22, sube=.06, cae=(0, -.12, 0), nk=nk)
    for q, l in ((1, 'R'), (-1, 'L')):
        for i, (y, z, L) in enumerate(((1.085, .470, .078), (1.050, .485, .086), (1.018, .505, .084), (1.060, .525, .072), (1.028, .545, .070), (1.110, .445, .072))):
            r = m.pegar(['Cabeza'], [(q*.8, y, z)], [(-q, 0, 0)])[0]
            if r: m.en('Cabeza'); mecha(m, r[0], r[1], uni(V(q*.12, -.45, -1)), L*gr**.4*J(), .0215*gr**.5, .0095, 2 if y < 1.055 else 1, 0, None, alza=.14, sube=.14, nk=nk)
        c, n = OJO*(q, 1, 1), OJO_N*(q, 1, 1); s, t = marco(n, Y); m.en('Ceja_' + l); ar_ = lambda fi: c + uni(n*math.cos(1.17) + (s*q*math.sin(fi) + t*math.cos(fi))*math.sin(1.17))*R_OJO*1.15
        for i, fi in enumerate((-.95, -.58, -.18)): o = ar_(fi); ta = uni(ar_(fi + .3) - o); no = uni((o - c)*.7 + n*.05); mecha(m, o - ta*.010, no, uni(ta + t*.14 + n*.10), (.050 + .005*i)*J(.05), .0125, .0075, 1, .62, None, alza=.08, sube=.02, cae=(0, -.04, 0), nk=nk + 1, comba=.6, base=.7)
        for k in PATAS:          # los puños sobre la pezuña
            c, e = PATAS[k][2]*(q, 1, 1), PATAS[k][3]*(q, 1, 1); m.en(TRAMO[k][2] + '_' + l)
            for i, a in enumerate(np.linspace(0, TAU, (6 if fl else 9) + 1)[:-1]): n = V(math.sin(a), 0, math.cos(a)); at = max(0, -math.cos(a)); mecha(m, e + V(0, .022 + .010*at, 0) + n*.034, n, uni(V(0, -1, 0) + n*(.42 + .15*at)), (.054 + .018*at)*J(), .0190*gr**.4, .0085, 2, 0, None, alza=.12, sube=.06, nk=nk)
        for (z, y, L) in ((-.05, .470, .075), (-.13, .478, .078), (-.21, .490, .080), (.03, .462, .075), (.11, .450, .080)):          # flecos de la panza
            r = m.pegar(['Cuerpo'], [(q*.8, y + .02, z)], [(-q, 0, 0)])[0]
            if r: m.en('Cuerpo'); mecha(m, r[0], r[1], uni(V(-q*.15, -.9, -1)), L*gr**.5*J(), .0230*gr**.5, .0095, 2, 0, fijo(PESO_T, r[0]), alza=.12, sube=.08, nk=nk)


# ------------------------------------------------------------------ brazales de arquero: cuero verde amarrado con hilo
def brazales(m, d, n_):
    for l, q in (('R', 1), ('L', -1)):
        f, PT, us, ra, la = m.brazo['Brazo' + l]; P_ = lambda u: np.array([np.interp(u, us, PT[:, j]) for j in range(3)]); na = 2*n_(12, 7); m.en('Antebrazo_' + l); u0, u1 = la[3] + .062, la[5] - .022
        def ring(u, h, on=0.0):
            c = P_(u); T = uni(P_(min(1, u + .02)) - P_(max(0, u - .02))); s, t = marco(T, (0, 0, 1)); return [c + s*math.cos(a)*(ra(u) + h)*.93 + t*math.sin(a)*(ra(u) + h)*1.08 - T*on*max(0, math.sin(a))**3 for a in np.arange(na)*TAU/na]
        G = [ring(u0, .000, .02), ring(u0, .0065, .022), ring(u0 + .010, .0090, .020)] + [ring(u, .0072, .012*(1 - (u - u0)/(u1 - u0))) for u in np.linspace(u0 + .022, u1 - .018, n_(7, 3))] + [ring(u1 - .008, .0090), ring(u1, .0065), ring(u1, .0)]; ce = P_((u0 + u1)/2)
        with m.con(suav=.7, grupo='bz' + l, pliegue=45, peso=f, par=7, col=lambda P, N: _m(C['CU1'], C['CU0'], np.asarray(N)[:, 1]*.4 + .55)): m.manto(G, C['CU1'], mat='Tela', fuera=lambda c, P_=P_: P_((u0 + u1)/2)*(1, 0, 1) + V(0, c[1], 0), cerrado=True, jit=0)
        for u in (u0 + .012, u1 - .010):          # ribete dorado
            G = [[p + w for p in ring(u + du, h)] for du, h, w in ((-.007, .0078, 0), (-.005, .0118, 0), (.005, .0118, 0), (.007, .0078, 0))]
            with m.con(suav=.8, grupo=f'rib{l}{u:.2f}', peso=f, par=7, col=liso(C['OR'])): m.manto(G, C['OR'], mat='Tela', fuera=lambda c, P_=P_, u=u: P_(u), cerrado=True, jit=0)
        for i in range(4 if d > .8 else 3):          # el amarre cruzado, por afuera
            for sg in (1, -1):
                ua, ub = u0 + .026 + .024*i, u0 + .046 + .024*i; pts = []
                for t in np.linspace(0, 1, 5): u = ua + (ub - ua)*t; a = (0 if q > 0 else math.pi) + sg*(.42 - .84*t); c = P_(u); T = uni(P_(min(1, u + .02)) - P_(max(0, u - .02))); s, w = marco(T, (0, 0, 1)); pts.append(c + s*math.cos(a)*(ra(u) + .0098)*.93 + w*math.sin(a)*(ra(u) + .0098)*1.08)
                with m.con(suav=.8, grupo=f'am{l}{i}{sg}', peso=f, par=7): m.tubo(pts, [.0034]*5, C['HI'], 'Tela', n=n_(5, 4), jit=0)


# ------------------------------------------------------------------ las astas
def _madera(P, N, base, u): return _m(_m(C['A0'], C['A1'], np.asarray(N)[:, 1]*.4 + .5), C['A3'], _sm(.72, 1.0, u)*.85)
def rama(m, P, R, l, i0, u0, u1, peso, n, mu=.0):
    """Una rama: tubo con nudos. u0, u1: su parte del recorrido de la savia."""
    P = np.asarray(P, float); K = len(P); S = []; N = Z; az = np.random.RandomState(int(abs(P[0][0])*1e4) + i0*7 + (3 if l == 'L' else 0)); fa = az.uniform(0, 6, 3)
    for i, p in enumerate(P): T = uni(P[min(i + 1, K - 1)] - P[max(i - 1, 0)]); s, N = marco(T, N); u = i/(K - 1); r = R(u); S.append(np.array([p + (s*math.cos(a) + N*math.sin(a))*r*(1 + .10*math.sin(3*a + fa[0] + u*9) + .07*math.sin(5*a + fa[1] - u*14)) for a in np.arange(n)*TAU/n]))
    li = linea(['a', 'b'], P, (0, 1)); rec = lambda Q: u0 + (u1 - u0)*li.largo(Q)
    def co(Q, Nn): u = li.largo(Q); q = _madera(Q, Nn, 0, u*(1 if u1 > .8 else .9)); nu = .5 + .5*np.sin(np.asarray(Q)[:, 0]*61 + np.asarray(Q)[:, 1]*47 + np.asarray(Q)[:, 2]*83); return _m(q, _m(C['MU1'], C['MU0'], nu), mu*_sm(.25, .75, np.asarray(Nn)[:, 1] + .25*(nu - .5))*(1 - _sm(.45, .75, u)))          # musgo por arriba
    cen = P
    with m.con(suav=.9, grupo=f'as{l}{i0}', pliegue=70, par=4, vuela=rec, peso=peso, col=co, largo=lambda Q: li.largo(Q)*np.linalg.norm(np.diff(P, axis=0), axis=1).sum(), canta=lambda Q: np.arctan2(*[(np.asarray(Q, float) - np.stack([np.interp(li.largo(Q), np.linspace(0, 1, K), P[:, j]) for j in range(3)], 1)) @ e for e in (X, Z)])*.03): m.loft(S, C['A1'], 'Tela', (True, True), jit=0)
def astas(m, d, n_):
    for l, q in (('R', 1), ('L', -1)):
        s_ = np.array((q, 1, 1.0)); V_ = np.array([as_(u) for u in np.linspace(0, 1, n_(30, 14))])*s_; pe = linea([f'Asta_{l}_1', f'Asta_{l}_2'], V_, (.36, .72)); m.en(f'Asta_{l}_1'); k_ = 2*n_(6, 4); rama(m, V_, R_ASTA, l, 0, 0.0, 1.0, pe, k_, .95)
        b = V_[0]; T = uni(V_[2] - V_[0]); s, t = marco(T, Z)          # la roseta de la base
        with m.con(suav=.8, grupo='ros' + l, par=4, vuela=0, col=lambda P, N: _m(C['A0'], C['A2'], np.asarray(N)[:, 1]*.4 + .4)): m.loft([np.array([b + T*h + (s*math.cos(a) + t*math.sin(a))*r*(1 + .13*math.sin(a*5 + 1)) for a in np.arange(k_)*TAU/k_]) for h, r in ((-.004, .040), (.010, .054), (.022, .050), (.030, .036))], C['A1'], 'Tela', (False, False), jit=0)
        for i in range(3):
            u, P, r = candil(i); u_ = lambda x, r=r: float(np.interp(x, [0, .2, .7, 1], [r*1.05, r*.86, r*.52, r*.10])); w = pe(np.asarray([as_(u)*s_])); rama(m, P[::1 if d > .8 else 2]*s_, u_, l, i + 1, u, min(1, u + .35), lambda Q, w=w: (w[0], np.repeat(w[1], len(Q), 0)), 2*n_(5, 3), .8 if i == 1 else .4)
        # la enredadera del copihue, enrollada en la viga, y sus hojas
        pts, no = [], []
        for t in np.linspace(.10, .93, n_(46, 22)): c = as_(t)*s_; T = uni(as_(min(1, t + .02))*s_ - as_(max(0, t - .02))*s_); a1, a2 = marco(T, Z); fa = q*t*TAU*3.1 + .6; nn = a1*math.cos(fa) + a2*math.sin(fa); pts.append(c + nn*(R_ASTA(t) + .0030)); no.append(nn)
        with m.con(suav=.9, grupo='enr' + l, par=7, peso=pe, col=liso(C['H2'])): m.tubo(pts, [.0042]*(len(pts) - 1) + [.001], C['H2'], 'Tela', n=n_(5, 4), jit=0)
        az = np.random.RandomState(8 if q > 0 else 9)
        for j, t in enumerate(np.linspace(.08, .94, 10 if d > .8 else 7)):
            i = int(t*(len(pts) - 1)); p, nn = np.array(pts[i]), no[i]; dr = uni(nn*.8 + V(az.uniform(-.4, .4), .25 - .5*(j % 2), az.uniform(-.3, .6))); hoja(m, p, dr, .050*az.uniform(.8, 1.2), .0165, fijo(pe, p), f'{l}{j}')
        # el nudo de la cuerda en la punta
        p = as_(.965)*s_; T = uni(as_(1.0)*s_ - as_(.92)*s_); a1, a2 = marco(T, Z)
        for j in range(3):
            c = p + T*(.012 - .0105*j); G = [[c + (a1*math.cos(a) + a2*math.sin(a))*(R_ASTA(.97) + .003 + .0040*math.cos(b)) + T*.0050*math.sin(b) for b in np.arange(5)*TAU/5] for a in np.linspace(0, TAU, n_(12, 7) + 1)]
            with m.con(suav=.9, grupo=f'nud{l}{j}', par=5, vuela=0, peso=solo(f'Asta_{l}_2'), col=liso(C['HI'])): m.manto(G, C['HI'], mat='Flor', fuera=lambda x, c=c: c + (lambda v: uni(v - T*np.dot(v, T))*R_ASTA(.97))(x - c), cerrado=True, jit=0)
def hoja(m, p, dr, L, w, peso, id_):
    dr = uni(dr); s, n = marco(dr, Y); S = []
    for u, f in ((0, .12), (.18, .72), (.42, 1.0), (.70, .72), (.90, .28), (1, .02)): c = p + dr*L*u + n*L*(.22*u - .42*u*u); S.append(np.array([c + s*w*f, c + n*w*.10*f - n*w*.28*f, c - s*w*f, c - n*w*.42*f]))
    with m.con(suav=.55, grupo='ho' + id_, pliegue=40, par=7, peso=peso, col=lambda P, N: _m(_m(C['H2'], C['H1'], np.asarray(N)[:, 1]*.5 + .5), C['H0'], ((np.asarray(P) - p) @ dr)/L*.8*(np.asarray(N)[:, 1] > -.2))): m.loft(S, C['H1'], 'Tela', (True, True), jit=0)


def cuerda(m, d, n_):
    """La cuerda: de punta a punta de las astas. El medio lo mueve el hueso Cuerda."""
    a = PUNTA*(1, 1, 1) + V(0, -.004, 0); K = n_(11, 6); m.en('Cuerda')
    for l, q in (('R', 1), ('L', -1)):
        p0 = a*(q, 1, 1); P = [p0 + (CUERDA - p0)*t for t in np.linspace(0, 1, K)]; f = lambda Q, q=q, p0=p0: (lambda t: ([f'Asta_{l}_2', 'Cuerda'], np.stack([1 - t, t], 1)))(np.clip(((np.asarray(Q, float) - p0) @ (CUERDA - p0))/np.dot(CUERDA - p0, CUERDA - p0), 0, 1)); f = (lambda Q, l=l, p0=p0: (lambda t: ([f'Asta_{l}_2', 'Cuerda'], np.stack([1 - t, t], 1)))(np.clip(((np.asarray(Q, float) - p0) @ (CUERDA - p0))/np.dot(CUERDA - p0, CUERDA - p0), 0, 1)))
        with m.con(suav=.9, grupo='cu' + l, par=5, peso=f, vuela=lambda Q, p0=p0: np.clip(np.linalg.norm(np.asarray(Q, float) - p0, axis=1)/np.linalg.norm(CUERDA - p0), 0, 1), col=liso(C['OR'])): m.tubo(P, [.0050]*(K - 1) + [.0052], C['OR'], 'Flor', n=n_(6, 4), tapas=(False, False), jit=0)
    with m.con(suav=.9, grupo='cumed', par=5, vuela=1.0, col=liso(C['HI'])): m.tubo([CUERDA + X*x for x in (-.026, -.024, 0, .024, .026)], [.0045, .0078, .0085, .0078, .0045], C['HI'], 'Flor', n=n_(8, 5), jit=0)          # el forro donde se apoya la flecha


L_FL = .56
def flecha(m, d, n_):
    """Una pluma de Saeta: el cañón va adelante y corta como punta de flecha; las barbas, atrás. Nace en el culatín y apunta a +z."""
    m.en('Flecha'); o = CUERDA; pluma(m, o, Z, Y, L_FL, d, n_, 'fl')
def pluma(m, o, ej, ar, L, d, n_, id_, w=.030, peso=None):
    ej, ar = uni(ej), uni(ar); la = np.cross(ar, ej)
    with m.con(suav=.9, grupo=id_ + 'c', par=8.0, vuela=2.0, peso=peso, col=lambda P, N: _m(C['HI'], C['OR'], ((np.asarray(P) - o) @ ej)/L)): m.tubo([o + ej*L*t for t in (0, .3, .6, .86, .93)], [.0050, .0056, .0060, .0060, .0050], C['HI'], 'Pluma', n=n_(7, 4), jit=0)
    with m.con(suav=.5, grupo=id_ + 'p', pliegue=30, par=7, peso=peso, col=liso(C['OR'])): m.loft([np.array([o + ej*L*t + (la*math.cos(a)*.55 + ar*math.sin(a))*r for a in np.arange(4)*TAU/4]) for t, r in ((.86, .0085), (.90, .0185), (1.0, .0010))], C['OR'], 'Marfil', (True, True), jit=0)
    for k in range(3):          # tres hileras de barbas, para que se vea de cualquier lado
        a = TAU*k/3 + math.pi/2; n = la*math.cos(a) + ar*math.sin(a); b = np.cross(ej, n); us = np.linspace(.03, .74, n_(12, 6)); wi = lambda u: w*math.sin(math.pi*min(1, (u + .04)/.80))**.55*(1.15 - .55*u)
        for cara in (1, -1):
            G = [[o + ej*L*(u - .055*v*v) + n*wi(u)*v + b*cara*.0018*(1 - v) for v in np.linspace(0, 1, 5)] for u in us]
            with m.con(suav=.9, grupo=f'{id_}{k}{cara}', par=lambda P, n=n: 8 + .9*np.clip(((np.asarray(P, float) - o) @ n)/w, 0, 1), vuela=2.0, peso=peso, largo=lambda P, n=n: ((np.asarray(P, float) - o) @ ej)*.9 + ((np.asarray(P, float) - o) @ n)*1.6, canta=lambda P, n=n: ((np.asarray(P, float) - o) @ ej), col=lambda P, N: _m(C['G0'], C['G2'], _sm(.20, .0, ((np.asarray(P, float) - o) @ ej)/L)*.9)): m.manto(G, C['G0'], mat='Pluma', fuera=lambda p, b=b, cara=cara: p - b*cara, jit=0)


# ------------------------------------------------------------------ los copihues
def copihues(m, d, n_):
    for l, q in (('R', 1), ('L', -1)):
        for k in range(4): copihue(m, flor_p(k)*(q, 1, 1), l, k, d, n_)
def copihue(m, p, l, k, d, n_, L=.092):
    az = np.random.RandomState(k*3 + (l == 'L')); fa = az.uniform(0, 1); na = 6*n_(4, 2); pa = f'Asta_{l}_{1 if k == 2 else 2}'
    m.en(pa); tallo = p + V(0, -.012, 0)          # el botón verde, que está siempre
    with m.con(suav=.9, grupo=f'bot{l}{k}', par=7, peso=solo(pa), col=lambda P, N: _m(C['F1'], C['H1'], (np.asarray(P)[:, 1] - p[1] + .030)/.012)): m.tubo([p + V(0, .006, 0), tallo], [.0036, .0030], C['H2'], 'Tela', n=n_(5, 4), jit=0); m.loft([ovalo(tallo + V(0, -y, 0), X, Z, r, r, n=n_(8, 5), p=2) for y, r in ((-.002, .0030), (.004, .0075), (.012, .0088), (.020, .0062), (.026, .0008))], C['H1'], 'Tela', (True, True), jit=0)
    m.en(f'Flor_{l}_{k + 1}'); o = p + V(0, -.012, 0); R = lambda t: float(np.interp(t, [0, .08, .25, .50, .75, .90, 1.0], [.010, .021, .0285, .0290, .0300, .0350, .0430])); pic = lambda a: abs(math.cos(3*(a + fa)))          # seis pétalos
    def pt(t, a, dn): pp = pic(a); y = -L*t*(1 + .17*(pp - .5)*_sm(.55, 1.0, np.array([t]))[0]); r = (R(t) - dn)*(1 + .10*(pp - .5)*(1 + 1.4*t)); return o + V(math.cos(a)*r, y, math.sin(a)*r)
    ts = np.linspace(0, 1, n_(11, 6)); h = lambda P: np.clip((o[1] - np.asarray(P)[:, 1])/L, 0, 1); ang = lambda P: np.arctan2(np.asarray(P)[:, 2] - o[2], np.asarray(P)[:, 0] - o[0])
    co = lambda P, N: _m(_m(C['F2'], C['F1'], h(P)*2.4), C['F0'], _sm(.35, 1.0, h(P))*.75 + .25*np.abs(np.cos(3*(ang(P) + fa)))**4)
    petalo = lambda P: np.abs(np.cos(3*(ang(P) + fa)))
    with m.con(suav=.95, grupo=f'pe{l}{k}', pliegue=80, par=6, vuela=h, largo=petalo, canta=0.0, col=co): m.manto([[pt(t, a, 0) for a in np.arange(na)*TAU/na] for t in ts], C['F1'], mat='Flor', fuera=lambda c: V(o[0], c[1], o[2]), cerrado=True, jit=0)
    with m.con(suav=.95, grupo=f'pi{l}{k}', pliegue=80, par=6, vuela=h, largo=petalo, canta=1.0, col=lambda P, N: _m(C['F2'], C['F3'], _sm(.15, .95, h(P))*.8)): m.manto([[pt(t, a, .0022*(1 - .8*t)) for a in np.arange(na)*TAU/na] for t in ts], C['F2'], mat='Flor', fuera=lambda c: c + (c - V(o[0], c[1], o[2])), cerrado=True, jit=0)
    for j in range(3 if d > .8 else 2): a = TAU*j/3 + fa; e = o + V(math.cos(a)*.011, -L*.93, math.sin(a)*.011); _estambre(m, o, e, L, l, k, j, n_)
def _estambre(m, o, e, L, l, k, j, n_):
    with m.con(suav=.9, grupo=f'es{l}{k}{j}', par=6, vuela=1.0, col=liso(C['ES'])): m.tubo([o + V(0, -L*.25, 0), e], [.0018, .0018], C['ES'], 'Flor', n=4, jit=0); m.gema(e, (0, -1, 0), .0052, .0068, C['ES'], 'Flor', n=n_(6, 4), jit=0)


# ------------------------------------------------------------------ Saeta, la garza
def saeta(m, d, n_):
    e = EG; pl = lambda ej, w: dict(largo=lambda P: (np.asarray(P, float) - PO) @ ej*1.3, canta=lambda P: (np.asarray(P, float) - PO) @ w*1.3); blanco = lambda P, N: _m(C['G1'], C['G0'], np.asarray(N)[:, 1]*.45 + .62); PLU = dict(suav=.95, pliegue=80, vuela=.5, col=blanco)
    # el cuerpo: un huevo inclinado
    ej = uni((0, .62, .78)); ar = uni(np.cross(ej, X)); ar = ar if ar[1] > 0 else -ar; k = 2*n_(10, 5); c0 = V(0, .112, -.012); S = [ovalo(g(*(c0 + ej*t)), X, ar, w*e, h*e, h2*e, n=k, p=2.1) for t, w, h, h2 in ((-.082, .004, .004, .004), (-.074, .022, .018, .016), (-.050, .040, .032, .030), (-.015, .049, .041, .042), (.020, .046, .040, .045), (.046, .034, .030, .036), (.064, .018, .017, .020), (.070, .003, .003, .003))]; m.en('Garza')
    with m.con(**PLU, grupo='gcu', par=8.35, **pl(-ej, X)): m.loft(S, C['G0'], 'Pluma', jit=0)
    # el cuello en S, el pecho con el buche naranjo y la cabeza
    pn = linea(['Garza', 'G_Cuello_1', 'G_Cuello_2', 'G_Cabeza'], [g(*gc(u)) for u in np.linspace(0, 1, 20)], (.02, .30, .70, 1.0)); rr = lambda u: float(np.interp(u, [0, .15, .4, .75, 1], [.030, .0235, .0165, .0145, .0165])); S = []; N = Z; m.en('G_Cuello_1')
    for u in np.linspace(0, 1, n_(20, 9)): T = uni(gc(min(1, u + .03)) - gc(max(0, u - .03))); s, N = marco(T, N); S.append(ovalo(g(*gc(u)), s, N, rr(u)*e*.95, rr(u)*e, n=2*n_(7, 4), p=2.05))
    with m.con(**{**PLU, 'col': lambda P, N_: _m(blanco(P, N_), C['G2'], np.clip(np.asarray(N_)[:, 2]*1.1 - .10, 0, 1)*_sm(.55, .0, pn.largo(P))*.95)}, grupo='gne', par=8.35, peso=pn, **pl(-Y, X)): m.loft(S, C['G0'], 'Pluma', (False, False), jit=0)
    cab_ = V(0, .276, .082); m.en('G_Cabeza'); S = [ovalo(g(0, y, z), X, Y, w*e, h*e, h2*e, n=2*n_(8, 5), p=2.1) for z, y, w, h, h2 in ((.044, .272, .003, .003, .003), (.048, .273, .013, .012, .011), (.062, .276, .0225, .0225, .0185), (.080, .278, .0260, .0245, .0205), (.096, .275, .0225, .0205, .0175), (.108, .271, .0150, .0125, .0120), (.114, .269, .0090, .0080, .0080))]
    with m.con(**{**PLU, 'col': lambda P, N_: _m(blanco(P, N_), C['G2'], _sm(.293, .303, (np.asarray(P)[:, 1] - PO[1])/e)*.9)}, grupo='gca', par=8.35, **pl(-Z, X)): m.loft(S, C['G0'], 'Pluma', (False, False), jit=0)
    # el pico: largo y derecho, como una lanza
    pc = lambda P, N_: _m(_m(C['P1'], C['P0'], np.asarray(N_)[:, 1]*.5 + .5), C['P2'], _sm(.165, .205, (np.asarray(P)[:, 2] - PO[2])/e)*.75)
    for hu, sg, y0 in (('G_Cabeza', 1, .2705), ('G_Pico', -1, .2685)):
        m.en(hu)
        with m.con(suav=.9, grupo='pi' + hu, pliegue=50, par=7, col=pc): m.loft([np.array([g(w*math.cos(a), y - .010*t*t + sg*h*max(0, math.sin(a))**.9 - (0 if math.sin(a) >= 0 else 0), z) for a in np.linspace(0, math.pi, n_(8, 5) + 1)] + [g(-w*.5, y - .010*t*t, z), g(w*.5, y - .010*t*t, z)]) for t, z, w, h, y in ((0, .098, .0112, .0105 if sg > 0 else .0075, y0), (.12, .108, .0118, .0105 if sg > 0 else .0075, y0), (.35, .133, .0088, .0078 if sg > 0 else .0055, y0), (.65, .166, .0056, .0052 if sg > 0 else .0036, y0), (.90, .193, .0028, .0027 if sg > 0 else .0018, y0), (1.0, .204, .0006, .0006, y0))], C['P0'], 'Marfil', (True, True), jit=0)
    # los ojos: amarillos y severos
    for l, q in (('R', 1), ('L', -1)):
        m.en('G_Cabeza'); c = g(*(OJG*(q, 1, 1))); n = uni((q*.90, .10, .42)); s, t = marco(n, Y); R = .0148*e; k_ = n_(14, 8)
        with m.con(suav=1.0, grupo='go' + l, par=3, vuela=1.0, largo=lambda P, c=c, s=s: (np.asarray(P) - c) @ s/R, canta=lambda P, c=c, t=t: (np.asarray(P) - c) @ t/R): m.loft([np.array([c + R*(n*math.cos(be) + (s*math.cos(a) + t*math.sin(a))*math.sin(be)) for a in np.arange(k_)*TAU/k_]) for be in np.linspace(0, 1.8, n_(11, 6))], np.ones(3), 'Mojado', (False, False), jit=0, jit_p=0)
        ce = uni(n + s*-q*.30 + t*.34); s2, t2 = marco(ce, Y)
        with m.con(suav=0, par=7): m.loft([np.array([c + (R*1.012 + .0004*(1 - f))*uni(ce + (s2*math.cos(a) + t2*math.sin(a))*.25*f) for a in np.arange(7)*TAU/7]) for f in (1, .02)], (1, 1, 1), 'Brillo', (False, False), jit=0, jit_p=0)
        m.en('G_Parpado_' + l)
        with m.con(suav=.95, grupo='gp' + l, par=8.35, vuela=0, col=lambda P, N_: _m(C['G1'], C['G0'], np.asarray(N_)[:, 1]*.5 + .6)): m.manto(_casco(c, n, R*1.14, -1.5, 1.5, .15, 1.75, n_(6, 3), n_(12, 6)), C['G0'], mat='Pluma', fuera=lambda p, c=c: c, jit=0)
        with m.con(suav=.5, grupo='gpb' + l, par=7): m.manto((lambda G: [G[0], G[1], c + (G[0] - c)*.9])(_casco(c, n, R*1.18, -1.42, 1.42, .06, .26, 1, n_(12, 6)))[:2], C['PES'], mat='Mojado', fuera=lambda p, c=c: c, jit=0)
    # el copete: tres plumas naranjas peinadas hacia atrás
    m.en('G_Copete')
    for x, y, L, a in ((0, .300, .082, .50), (.007, .296, .066, .28), (-.007, .296, .066, .28), (0, .288, .058, .05)): plumita(m, g(x, y, .066), uni((x*8, a, -1)), uni((0, 1, .3)), L*e, .0085*e, 'G2', 'G3', f'co{x}{y}', n_, cae=(0, -.25, 0))
    # la cola y las plumas largas del lomo
    m.en('G_Cola')
    for i in range(5): x = (i - 2)*.012; plumita(m, g(x, .094, -.062), uni((x*9, -.42, -1)), uni((0, 1, -.4)), .085*e, .0140*e, 'G0', 'G1', f'ct{i}', n_)
    m.en('Garza')
    for i, (x, y, z, L) in enumerate(((0, .158, -.018, .115), (.016, .152, -.014, .105), (-.016, .152, -.014, .105), (.008, .140, -.046, .098), (-.008, .140, -.046, .098))): plumita(m, g(x, y, z), uni((x*6, -.52, -1)), uni((0, 1, -.6)), L*e, .0085*e, 'G0', 'G2' if i < 3 else 'G1', f'lo{i}', n_, cae=(0, -.12, 0))
    for i, (x, y, z) in enumerate(((0, .140, .048), (.013, .134, .044), (-.013, .134, .044), (0, .120, .050))): plumita(m, g(x, y, z), uni((x*8, -1, .35)), uni((0, .3, 1)), .052*e, .0085*e, 'G2', 'G0', f'pe{i}', n_)
    for l, q in (('R', 1), ('L', -1)): ala_plegada(m, l, q, d, n_); ala_abierta(m, l, q, d, n_); zanco(m, l, q, d, n_)
def plumita(m, p, dr, n, L, w, c0, c1, id_, n_, cae=(0, 0, 0), peso=None):
    dr = uni(dr); n = uni(n - dr*np.dot(n, dr)); s = np.cross(n, dr); cae = np.asarray(cae, float); S = []
    for u, f in ((0, .35), (.2, .85), (.5, 1.0), (.8, .72), (.95, .34), (1, .03)): c = p + dr*L*u + cae*L*u*u; S.append(np.array([c + s*w*f, c + n*w*.24*f, c - s*w*f, c - n*w*.18*f]))
    with m.con(suav=.8, grupo='pt' + id_, pliegue=60, par=lambda P: 8 + .9*np.clip(((np.asarray(P, float) - p) @ dr)/L, 0, 1), vuela=0, peso=peso, largo=lambda P: ((np.asarray(P, float) - p) @ dr) + np.abs((np.asarray(P, float) - p) @ s)*1.4, canta=lambda P: ((np.asarray(P, float) - p) @ dr), col=lambda P, N: _m(C[c0], C[c1], ((np.asarray(P, float) - p) @ dr)/L)): m.loft(S, C[c0], 'Pluma', (True, False), jit=0)
def ala_plegada(m, l, q, d, n_):
    m.en('G_AlaP_' + l); e = EG; o = V(q*.034, .138, .022)
    for i, (dx, dy, dz, L, w, a) in enumerate(((.012, -.012, .010, .070, .0225, -.30), (.015, -.024, -.006, .072, .0230, -.34), (.012, -.038, -.018, .072, .0215, -.36), (.007, -.006, -.018, .098, .0205, -.44), (.009, -.018, -.036, .098, .0205, -.46), (.005, -.032, -.046, .092, .0185, -.46), (.003, -.012, -.052, .094, .0150, -.50))): plumita(m, g(*(o + V(q*dx, dy, dz))), uni((-q*.10 - q*.05*i*.5, a, -1)), uni((q, .25, .1)), L*e, w*e, 'G0', 'G1' if i < 3 else 'G2' if i == 6 else 'G1', f'ap{l}{i}', n_)
    with m.con(suav=.95, grupo='aph' + l, par=8.3, vuela=0, col=liso(C['G0'])): m.loft([ovalo(g(*(o + V(q*(x_), y, z))), X, uni((0, .8, .6)), w*e, h*e, n=n_(10, 6), p=2) for z, y, x_, w, h in ((.030, .002, -.004, .004, .008), (.018, -.002, .004, .012, .024), (-.004, -.014, .006, .014, .034), (-.030, -.028, .003, .011, .030), (-.055, -.040, -.002, .003, .010))], C['G0'], 'Pluma', jit=0)
def ala_abierta(m, l, q, d, n_):
    """Abierta de lado a lado: se guarda chica dentro del cuerpo y crece cuando la abre."""
    e = EG; h1 = V(q*.034, .138, .022); h2 = V(q*.128, .150, .010); fin = V(q*.215, .150, -.010); P = [h1 + V(-q*.012, -.004, 0), h1*.5 + h2*.5 + V(0, .010, .012), h2, fin]; pe = linea([f'G_Ala_{l}_1', f'G_Ala_{l}_2'], [g(*p) for p in P], (.20, .62)); m.en(f'G_Ala_{l}_1')
    with m.con(suav=.95, grupo='aab' + l, par=8.3, vuela=0, peso=pe, col=liso(C['G0'])): m.loft([ovalo(g(*curva(list(zip((0, .33, .66, 1), P)), t)), Y, Z, .0105*e*f, .0165*e*f, .0200*e*f, n=n_(9, 5), p=2) for t, f in ((0, .9), (.2, 1.1), (.45, 1.0), (.7, .8), (.9, .5), (1, .1))], C['G0'], 'Pluma', jit=0)
    for fila, (N, L0, L1, w, y, c1) in enumerate(((10, .100, .150, .0165, 0.0, 'G1'), (8, .058, .078, .0180, .0052, 'G0'))):
        for i in range(N if d > .8 else int(N*.7)):
            u = i/((N if d > .8 else int(N*.7)) - 1); p = curva(list(zip((0, .33, .66, 1), P)), .04 + .95*u); dr = uni(V(q*(.02 + 1.25*max(0, u - .42)**1.15*1.6), -.03, -1 + .95*max(0, u - .55)*1.6)); plumita(m, g(*(p + V(0, y, -.004))), dr, (0, 1, 0), (L0 + (L1 - L0)*u**.8)*e, w*e, 'G0', 'G2' if (fila == 0 and u > .55) else c1, f'aa{l}{fila}{i}', n_, peso=fijo(pe, g(*p)))
def zanco(m, l, q, d, n_):
    e = EG; a, b, c = (np.array(H[f'G_Pata_{l}_1'][0]), np.array(H[f'G_Pata_{l}_2'][0]), np.array(H[f'G_Dedos_{l}'][0])); f = linea([f'G_Pata_{l}_1', f'G_Pata_{l}_2'], [a, b, c], (.28, .72)); m.en(f'G_Pata_{l}_1'); col = pin('P1', 'P0')
    with m.con(suav=.9, grupo='za' + l, par=7, peso=f, col=col): m.tubo([a + V(0, .012, 0), a*.5 + b*.5, b, b*.5 + c*.5, c], [.0072*e, .0045*e, .0052*e, .0036*e, .0040*e], C['P0'], 'Marfil', n=n_(7, 4), jit=0)
    m.en(f'G_Dedos_{l}')
    for x, L in ((-.55, .026), (0, .032), (.55, .026), (math.pi, .018)):
        dr = V(math.sin(x), 0, math.cos(x))
        with m.con(suav=.9, grupo=f'dg{l}{x:.1f}', par=7, col=col): m.tubo([c + V(0, .001, 0), c + dr*L*.5*e + V(0, .002, 0), c + dr*L*e - V(0, .002, 0)], [.0040*e, .0030*e, .0008*e], C['P0'], 'Marfil', n=n_(6, 4), jit=0)


if __name__ == '__main__':
    import time
    t = time.time(); d = float(sys.argv[2]) if len(sys.argv) > 2 else 1.0; m = construir(d, len(sys.argv) < 4)
    m.clip('quieto', 1.0, lambda t: {**parpados('R', 1, 1, 0), **parpados('L', 1, 1, 0), 'G_Ala_R_1': dict(s=.01), 'G_Ala_L_1': dict(s=.01), 'Flecha': dict(s=.01)}, 4); m.clip('abierto', 1.0, lambda t: {**parpados('R', 1, 1, 0), **parpados('L', 1, 1, 0), 'G_AlaP_R': dict(s=.01), 'G_AlaP_L': dict(s=.01)}, 4)
    print(m.escribir_suave(sys.argv[1] if len(sys.argv) > 1 else '/tmp/astar/reposo.glb'), round(time.time() - t, 1), 's')
