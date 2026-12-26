"""Los huesos de Ocho: dónde está cada articulación, el esqueleto de bipedo.py y las posturas.

pose(**cambios) -> P(W, pos): el giro y el lugar de cada hueso, con los huesos de por medio (Abdomen, Rodilla, Codo...) que giran la mitad para que el músculo no se aplaste."""
from tigre_formas import *
from bipedo import Bipedo, posturas, pie, mano, espejo, M_, mezcla_giro, lleva
K = dict(Ocho=V(0, 0, 0), Cadera=V(0, .955, 0), Torso=V(0, 1.050, -.005), Pecho=V(0, 1.200, -.01), Cuello=V(0, 1.450, -.005), Cabeza=V(0, 1.515, .035), Mandibula=V(0, 1.590, .060), Nariz=V(0, 1.68, .30))
for l, s in (('D', 1), ('I', -1)):
    e = V(s, 1, 1); K.update({'Hombro' + l: V(.080, 1.440, -.005)*e, 'Brazo' + l: V(.300, 1.420, -.014)*e, 'Antebrazo' + l: V(.512, 1.222, -.024)*e, 'Mano' + l: V(.708, 1.024, .005)*e, 'Muslo' + l: V(.112, .915, 0)*e, 'Canilla' + l: V(.140, .500, .028)*e, 'Pie' + l: V(.155, .105, -.018)*e, 'Garra' + l: V(.160, .030, .105)*e,
                                    'Oreja' + l: V(.115, 1.875, .010)*e, 'Ojo' + l: V(.075, 1.765, .165)*e, 'Pupila' + l: V(.075, 1.765, .165)*e, 'Parpado' + l: V(.075, 1.765, .165)*e, 'Ceja' + l: V(.075, 1.80, .19)*e, 'Dedos' + l: V(.782, .950, .010)*e, 'Puntas' + l: V(.822, .910, .012)*e, 'Pulgar' + l: V(.735, 1.000, .055)*e, 'Bigote' + l: V(.05, 1.67, .28)*e})
# ---- proporciones de mob: cabeza de un tercio del alto, espalda ancha, brazos y puños enormes, piernas cortas. Todo se esculpe en las medidas de antes (K0) y se lleva a las nuevas con mapa()
K0 = {n: v.copy() for n, v in K.items()}; HC0, HU0 = V(0, 1.722, .066), .188
HC, HU = V(0, 1.590, .185), .262                                                             # centro y medida de la cabeza
_YO = (.60, .80, .945, 1.09, 1.25, 1.40, 1.49, 1.59, 1.80); _YN = (.42, .595, .735, .900, 1.080, 1.262, 1.330, 1.392, 1.52); _FX = (1.25, 1.25, 1.28, 1.34, 1.46, 1.46, 1.36, 1.30, 1.30); _FZ = (1.2, 1.2, 1.26, 1.34, 1.42, 1.38, 1.32, 1.28, 1.28); _DZ = (0, 0, 0, .004, -.002, .006, .050, .095, .12)
def tronco_(p): p = np.asarray(p, float); f = lambda T: float(np.interp(p[1], _YO, T)); return V(p[0]*f(_FX), f(_YN), p[2]*f(_FZ) + f(_DZ))
def _d_tronco(y): e = .01; return V(np.interp(y, _YO, _FX), (np.interp(y + e, _YO, _YN) - np.interp(y - e, _YO, _YN))/(2*e), np.interp(y, _YO, _FZ))
GB, GA, GM, GP, GC, GF = 1.42, 1.62, 1.62, 1.34, 1.40, 1.36                                  # grosor de brazo, antebrazo, mano, muslo, canilla y pie
LB, LA, LP, LC = 1.10, 1.06, .78, .60                                                        # largos: brazo, antebrazo, muslo y canilla
for n in ('Cadera', 'Torso', 'Pecho'): K[n] = tronco_(K0[n])
K['Cuello'] = V(0, 1.290, .050); K['Cabeza'] = HC + (K0['Cabeza'] - HC0)*(HU/HU0); K['Mandibula'] = HC + (K0['Mandibula'] - HC0)*(HU/HU0); K['Nariz'] = HC + (K0['Nariz'] - HC0)*(HU/HU0)
for l, s in (('D', 1), ('I', -1)):
    for n in ('Oreja', 'Ojo', 'Pupila', 'Parpado', 'Ceja', 'Bigote'): K[n + l] = HC + (K0[n + l] - HC0)*(HU/HU0)
    K['Hombro' + l] = V(s*.110, 1.300, -.004); K['Brazo' + l] = V(s*.410, 1.295, -.004); K['Antebrazo' + l] = K['Brazo' + l] + (K0['Antebrazo' + l] - K0['Brazo' + l])*LB; K['Mano' + l] = K['Antebrazo' + l] + (K0['Mano' + l] - K0['Antebrazo' + l])*LA
    for n in ('Dedos', 'Puntas', 'Pulgar'): K[n + l] = K['Mano' + l] + (K0[n + l] - K0['Mano' + l])*GM
    K['Muslo' + l] = V(s*.158, .712, .004); K['Canilla' + l] = K['Muslo' + l] + (K0['Canilla' + l] - K0['Muslo' + l])*LP; y0 = K0['Pie' + l][1]*GF; k = (K['Canilla' + l][1] - y0)/(K0['Canilla' + l][1] - K0['Pie' + l][1]); LC = k; K['Pie' + l] = K['Canilla' + l] + (K0['Pie' + l] - K0['Canilla' + l])*k
    K['Garra' + l] = K['Pie' + l] + (K0['Garra' + l] - K0['Pie' + l])*GF
def _hueso(h):
    """(ancla de antes, ancla nueva, eje, largo, grosor) de un hueso de brazo o pierna; None si es del tronco."""
    n, l = h[:-1], h[-1]
    if l not in 'DI' or n + l not in K0 and n not in ('Deltoide', 'Codo', 'Nalga', 'Rodilla'): return None
    u = lambda a, b: uni(K0[b + l] - K0[a + l]); T = {'Brazo': ('Brazo', u('Brazo', 'Antebrazo'), LB, GB), 'Antebrazo': ('Antebrazo', u('Antebrazo', 'Mano'), LA, GA), 'Muslo': ('Muslo', u('Muslo', 'Canilla'), LP, GP), 'Canilla': ('Canilla', u('Canilla', 'Pie'), LC, GC), 'Hombro': ('Brazo', Y, GB, GB), 'Deltoide': ('Brazo', Y, GB, GB), 'Codo': ('Antebrazo', Y, 1.5, 1.5), 'Nalga': ('Muslo', Y, 1.26, 1.30), 'Rodilla': ('Canilla', Y, 1.34, 1.34)}.get(n)
    return None if T is None else (K0[T[0] + l], K[T[0] + l], T[1], T[2], T[3])
def mapa(h, p):
    """Punto en las medidas de antes -> en las de mob, según de qué hueso cuelga."""
    q = _hueso(h); p = np.asarray(p, float)
    if q is None: return tronco_(p)
    a0, a1, u, L, g = q; v = p - a0; t = float(v @ u); return a1 + u*t*L + (v - u*t)*g
def crece(h, p, R):
    """Cuánto crece un radio en cada eje de R."""
    q = _hueso(h); R = np.asarray(R, float)
    if q is None: d = _d_tronco(p[1]); return np.array([np.linalg.norm(d*R[:, i]) for i in range(3)])
    _, _, u, L, g = q; return np.array([math.hypot(abs(R[:, i] @ u)*L, math.sqrt(max(0, 1 - (R[:, i] @ u)**2))*g) for i in range(3)])
PADRE = dict(Ocho=None, Cadera='Ocho', Torso='Cadera', Pecho='Torso', Cuello='Torso', Cabeza='Cuello', Mandibula='Cabeza', Nariz='Cabeza')
for l in 'DI': PADRE.update({'Hombro' + l: 'Torso', 'Brazo' + l: 'Hombro' + l, 'Antebrazo' + l: 'Brazo' + l, 'Mano' + l: 'Antebrazo' + l, 'Dedos' + l: 'Mano' + l, 'Puntas' + l: 'Dedos' + l, 'Pulgar' + l: 'Mano' + l, 'Muslo' + l: 'Cadera', 'Canilla' + l: 'Muslo' + l, 'Pie' + l: 'Canilla' + l, 'Garra' + l: 'Pie' + l, **{q + l: 'Cabeza' for q in ('Oreja', 'Ojo', 'Pupila', 'Parpado', 'Ceja', 'Bigote')}})
ORDEN = ['Ocho', 'Cadera', 'Torso', 'Pecho', 'Cuello', 'Cabeza', 'Mandibula', 'Nariz'] + [n + l for l in 'DI' for n in ('Oreja', 'Ojo', 'Pupila', 'Parpado', 'Ceja', 'Bigote', 'Hombro', 'Brazo', 'Antebrazo', 'Mano', 'Dedos', 'Puntas', 'Pulgar', 'Muslo', 'Canilla', 'Pie', 'Garra')]
# ejes de la mano en reposo: d hacia los dedos, n la palma, s el pulgar
EJES_MANO, EJE_OJO = {}, {}
for l, sg in (('D', 1), ('I', -1)):
    d = uni(K['Mano' + l] - K['Antebrazo' + l]); n = uni(-X*sg - d*np.dot(-X*sg, d)); EJES_MANO[l] = (d, n, np.cross(n, d)*sg)
    n_ = uni(V(sg*.34, .10, 1)); s_ = uni(np.cross(Y, n_)); EJE_OJO[l] = (K['Ojo' + l], n_, s_, np.cross(n_, s_), .06)
BASE = dict(cadera=(0, -.030, -.005), giro=(4, 0, 0), torso=(6, 0, 0), cabeza=(2, 0, 0), manoD=mano((.60, 1.02, .10), (0, .2, 1), (.3, -1, .1), .75), manoI=mano((-.60, 1.02, .10), (0, .2, 1), (-.3, -1, .1), .75), pieD=pie(.04, 0, 0, 0, 14), pieI=pie(-.04, 0, 0, 0, -14))
con, mas, claves = posturas(BASE, {})

class Hueso_:
    """Un esqueleto resuelto: W[n] giro, pos[n] lugar. lleva(n, p): a dónde va el punto p (en reposo) si es del hueso n."""
    def __init__(s, o, W, pos, p): s.o, s.W, s.pos, s.p = o, dict(W), dict(pos), p; s.P = dict(K); s.esc = {n: np.asarray(q['s'], float)*np.ones(3) for n, q in o.items() if 's' in q}
    def pone(s, n, x0, W, pos): s.P[n], s.W[n], s.pos[n] = np.asarray(x0, float), W, np.asarray(pos, float)
    def lleva(s, n, p): return s.pos[n] + (np.asarray(p, float) - s.P[n]) @ s.W[n].T
def modelo_huesos():
    m = Modelo('Ocho', 8); materiales(m)
    for n in ORDEN: m.pieza(n, K[n], PADRE[n])
    return m
_M = modelo_huesos()
def resuelve(p, m=None):
    b = Bipedo(m or _M, 'Ocho', EJES_MANO, EJE_OJO, centro=(0, .78, 0), planta=(0, -.080*GF, .125*GF), parpado=62, rodillas=.24); o, W, pos = b.resolver(p); H = Hueso_(o, W, pos, p)
    def medio(n, a, b_, f, x0, cerca): R = mezcla_giro(W[a], W[b_], f); H.pone(n, x0, R, H.lleva(cerca, x0))
    ab = tronco_(V(0, 1.10, 0)); medio('Abdomen', 'Cadera', 'Torso', .5, ab, 'Torso'); H.pos['Abdomen'] = (H.lleva('Cadera', ab) + H.lleva('Torso', ab))/2
    medio('Cogote', 'Torso', 'Cabeza', .5, tronco_(V(0, 1.50, 0)), 'Torso')
    for l, sg in (('D', 1), ('I', -1)):
        medio('Rodilla' + l, 'Muslo' + l, 'Canilla' + l, .5, K['Canilla' + l], 'Canilla' + l); medio('Codo' + l, 'Brazo' + l, 'Antebrazo' + l, .5, K['Antebrazo' + l], 'Antebrazo' + l)
        medio('Deltoide' + l, 'Hombro' + l, 'Brazo' + l, .62, K['Brazo' + l], 'Brazo' + l); medio('Nalga' + l, 'Cadera', 'Muslo' + l, .40, K['Muslo' + l], 'Muslo' + l)
    H.dobla = {n + l: float(np.degrees(np.arccos(np.clip(np.dot(uni(H.pos[b_ + l] - H.pos[a + l]), uni(H.pos[c + l] - H.pos[b_ + l])), -1, 1)))) for l in 'DI' for n, a, b_, c in (('codo', 'Brazo', 'Antebrazo', 'Mano'), ('rodilla', 'Muslo', 'Canilla', 'Pie'))}
    return H
