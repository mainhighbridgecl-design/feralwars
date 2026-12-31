"""El estudio de la película del Labrador: el del gato negro (negro_pelicula/estudio.py) con sus datos, sus maleficios y su lugar, el claro de las piedras paradas, de noche."""
import os, sys, importlib.util
_A = os.path.dirname(os.path.abspath(__file__)); _H = os.path.dirname(_A); os.environ['NEGRO_DATOS'] = os.environ.get('LABRADOR_DATOS', '/tmp/evk'); sys.path[:0] = [_H]
import labrador_maleficios as LM, labrador_conjuros as LC, labrador_magia as MG, json
try: import labrador_juego, labrador_tonos; sys.modules.update(negro_juego=labrador_juego, negro_tonos=labrador_tonos)
except ImportError as _e: print('sin colores de rareza todavía:', _e)
sys.modules.update(negro_trucos=LM)
_s = importlib.util.spec_from_file_location('estudio_negro', _H + '/negro_pelicula/estudio.py'); N_ = importlib.util.module_from_spec(_s); sys.modules['estudio_negro'] = N_; _s.loader.exec_module(N_)
from estudio_negro import *
from estudio_negro import RO, CI, ES, F
if _A in sys.path: sys.path.remove(_A)
sys.path[:0] = [_A]
import numpy as np, math
N_.PORTE.update(el=2.0, ella=1.9)
def _plaza():
    if 'p' not in RO._A: RO._A['p'] = F.abre(F.TMP + '/M/claro_t.npz')
    return RO._A['p']
RO.plaza = plaza = N_.plaza = _plaza
LUZ_Q = dict(el=dict(S='9a5cff', A='5cff7a', E='6cc8ff', P='c8ccdc'), ella=dict(S='ff5cb0', A='5cffc0', E='6cc8ff', P='c8ccdc'))
for q_, d_ in LUZ_Q.items(): CI.LUZ_P.update({k + q_: v for k, v in d_.items()})
getattr(RO, 'LUZ_P', CI.LUZ_P).update(CI.LUZ_P)
# ------------------------------------------------------------------------------ los maleficios: los mismos del juego (labrador_conjuros.py)
MEC = {h['id'].split('__')[1]: h.get('mecanica', {}) for h in (lambda o: (lambda f: f(f, o))(lambda f, o: ([o] if isinstance(o, dict) and str(o.get('id', '')).startswith('labrador__') else []) + [x for v in (o.values() if isinstance(o, dict) else o if isinstance(o, list) else ()) for x in f(f, v)]))(json.load(open(os.path.dirname(_H) + '/juego/datos/habilidades.json')))}
SALE = {k.lower(): float(v[0]) for k, v in json.load(open(CI.DATOS + '/sale_el.json')).items()}
def hech(q='el'):
    if ('h', q) not in RO._A:
        v = LM.mallas; LM.mallas = lambda *a: v(q == 'ella')
        try: RO._A['h', q] = N_.Hechizos()
        finally: LM.mallas = v
    return RO._A['h', q]
def contexto(q, clip, blancos, aliados=None):
    """De dónde sale todo: la palma, la luna del báculo y los ojos, en el marco del perro."""
    k = {}; f = lambda h, d=(0, 0, 0): (lambda t: lugar(q, clip, h, t, d)); oj = lambda t: (lugar(q, clip, 'OjoD', t) + lugar(q, clip, 'OjoI', t))/2
    return MG.De(mano=f('DedosD'), luna=f('LuzB'), cara=oj, blancos=blancos or ((0, 4.0, 1.6),))
def pegan(c, mec, bl, hb, ts, vuela, C):
    """Lo que en el juego decide lanzador.gd: a quién le pega y en qué segundo. [(segundo, dónde, alto)]"""
    fo, R, A = mec.get('forma'), float(mec.get('radio', 0)), float(mec.get('alcance', 0)); L = []
    if fo == 'proyectil': L = [(ts + vuela, b, h) for b, h in zip(bl, hb) if np.linalg.norm(b - bl[0]) < R + .4]
    elif fo == 'linea': L = [(ts + vuela, b, h) for b, h in zip(bl, hb) if abs(b[0]) < float(mec.get('ancho', 1.2))/2 + .45 and 0 < b[2] < A + .4]
    elif fo == 'objetivo': L = [(ts + vuela, bl[0], hb[0])]
    elif fo == 'circulo': L = [(ts, b, h) for b, h in zip(bl, hb) if np.linalg.norm(b) < R + .4]
    elif fo == 'area': L = [(ts + vuela, b, h) for b, h in zip(bl, hb) if np.linalg.norm(b - bl[0]) < R + .4]
    return sorted(L, key=lambda x: x[0])
def manada(M, t, ts, bl, hb, mec):
    """Los cuatro lobos: salen del remolino, corren hasta un enemigo y muerden cada tanto (en el juego los mueve lanzador.gd)."""
    L = []; cada = 1.0
    for i in range(4):
        p0 = np.array([(-.85, .85, -1.9, 1.9)[i], 0, (-1.5, -1.5, -.75, -.75)[i]]); b = bl[i % len(bl)]; g = TAU_*(i*.382 + .15); d = b - p0; d = d/max(1e-6, np.linalg.norm(d)); lado = np.array([d[2], 0, -d[0]])*(-1 if i % 2 else 1); meta = b - d*(.95 + .2*(i//len(bl))) + lado*.55*(1 if i >= len(bl) else .25)
        w = t - ts - .95 - .10*i; D = np.linalg.norm(meta - p0); v = 5.0; s = min(D, max(0, v*w)); p = p0 + (meta - p0)*(s/max(1e-6, D)); mu = -9.0; llega = ts + .95 + .10*i + D/v
        if t > llega: n = int((t - llega - .05*i)/cada); mu = llega + .05*i + n*cada if t >= llega + .05*i else -9.0
        dd = (meta - p0) if s < D else b - meta; co = min(1, max(0, w/.15))*(1 - min(1, max(0, (s - D + .25)/.25)) if s > D - .25 else 1); L.append([MG.V(*p), math.atan2(dd[0], dd[2]), co, mu, s/1.55 + .3*i])
    return L
TAU_ = 2*math.pi
CAM = [0.0]                                                                                                              # el giro de la cámara del plano, en grados
def conjura(q, clip, t, blancos=None, **k):
    c = clip.lower(); C = contexto(q, clip, blancos); C.camara = math.radians(CAM[0] - k.pop('giro_', 0.0)); ella = q == 'ella'; mec = {**MEC.get(c, {}), **k}; tiro = c not in MEC; ts = SALE.get(c, .32); m = LC.Conjuros(c, t, ts, C, mec, ella); bl, hb = C.bl, C.hb; d = dict(sale=ts, pega=[], luces=[])
    if tiro:
        if t < ts: return m, d
        m.t = t - ts; m.a = MG.v3(C.luna(ts)); m.vuela = MG.largo(m.b - m.a)/22.0; m._tiro(); d['pega'] = [ts + m.vuela]; return m, d
    m.a = MG.v3(C.luna(ts) if c == 'rayo_oscuro' else C.mano(ts)); fo = mec['forma']; m.vuela = float(mec.get('retraso', 0)) + (float(np.linalg.norm(bl[0]))/16.0 if fo == 'proyectil' else 0) or .06
    G_ = [(ts + .12 + .18*i, b, h) for i, (b, h) in enumerate(list(zip(bl, hb))[:int(mec.get('rebotes', 0)) + 1])] if fo == 'cadena' else pegan(c, mec, bl, hb, ts, float(mec.get('retraso', 0)) if fo != 'proyectil' else m.vuela, C); d['pega'] = [g[0] for g in G_]; d['quien'] = [next(i for i, b in enumerate(bl) if b is g[1]) for g in G_]
    if fo == 'cadena': m.puntos = [[g[0], g[1] + MG.Y*g[2]*.6] for g in G_ if t >= g[0]] if t < ts + .55 else [[g[0], g[1] + MG.Y*g[2]*.6] for g in G_]
    if fo == 'cadena': m.puntos = [[g[0], g[1] + MG.Y*g[2]*.6] for g in G_]                                              # en la película ya se sabe a quiénes les va a llegar
    if fo == 'invocar': m.lobos = manada(m, t, ts, bl, hb, mec) if t >= ts else []
    m.golpes = [[g[0], g[1], g[2]] for g in G_ if t >= g[0]]; m.b = MG.v3(bl[0]) + MG.Y*(1.0 if fo == 'proyectil' else hb[0]*.55)
    f = getattr(m, ('_' if t >= ts else '_carga_') + c, None)
    if f: f()
    return m, d
def lanza(q, clip, t, x, giro, blancos, aliados=None, **k):
    m, d = conjura(q, clip, t, blancos, giro_=giro, **k); O, Vv = hech(q).tris(m.L, x, giro); R = ry_(giro); d['luces'] = [(R @ np.asarray(p, float) + np.asarray(x, float), c_ + q, min(e, 4.0)*.8) for p, c_, e in m.luces if e > .01]; d['sones'] = m.sones; return O, Vv, d
RO.contexto, RO.lanza, RO.hech, N_.hech, N_.lanza, N_.contexto = contexto, lanza, hech, hech, lanza, contexto
# lo que en el juego hace el sombreador: los bordes que solo se ven de canto y las columnas de luz
FILM = dict(HazS=.50, HazA=.38, HazE=.38, HazP=.42, FulgorS=.42, FulgorA=.55, FulgorP=.30, BordeE=.75)
def _velo(v, ojo):
    T, c, a, n = v
    if n.startswith(('Borde', 'Domo', 'Burbuja')) and len(T):
        c = c*FILM.get(n, 1.0)
        q = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); q = q/np.maximum(1e-9, np.linalg.norm(q, axis=1))[:, None]; d = ojo - T.mean(1); d = d/np.linalg.norm(d, axis=1)[:, None]; f = np.abs((q*d).sum(1)); k = .05 + 1.15*(1 - f)**2.6; return T, c*k[:, None].astype(np.float32), a, n
    return (T, c*FILM[n], a, n) if n in FILM else v
_cuadro1 = N_._cuadro0
def cuadro(P, *a, **k):
    VERDE[0] = P.get('verde', 1.0)
    if P.get('hechizos'): c = P['cam']; g, al = math.radians(c['giro']), math.radians(c['alt']); ojo = np.asarray(c['mira'], float) + c['dist']*np.array([math.sin(g)*math.cos(al), math.sin(al), math.cos(g)*math.cos(al)]); P = dict(P); P['hechizos'] = [(O, [_velo(v, ojo) for v in V_], d) for O, V_, d in P['hechizos']]
    return _cuadro1(P, *a, **k)
RO.cuadro = cuadro
# ------------------------------------------------------------------------------ la noche: verdosa abajo, morada arriba, con una luna enorme y estrellas
LUNA = np.array([-.42, .34, -.84]); LUNA = LUNA/np.linalg.norm(LUNA); _r = np.random.RandomState(9); _E = _r.normal(size=(460, 3)); _E[:, 1] = np.abs(_E[:, 1]) + .10; _E /= np.linalg.norm(_E, axis=1)[:, None]; _K = _r.uniform(.25, 1.0, 460)**2
def _cielo(d):
    u = d/np.maximum(1e-9, np.linalg.norm(d, axis=-1, keepdims=True)); y = u[..., 1]; hx = lambda c: np.asarray(F.hx(c), np.float32); c = np.zeros(d.shape, np.float32); pas = ((-1, '2c2848'), (-.02, '6c8c94'), (.07, '5c6c98'), (.20, '4c4a8c'), (.45, '33296c'), (1.0, '1c1444'))
    for (a, k0), (b, k1) in zip(pas[:-1], pas[1:]): q = (y >= a) & (y <= b); t = ((y - a)/(b - a))[..., None]; c = np.where(q[..., None], hx(k0)*(1 - t) + hx(k1)*t, c)
    m = u @ LUNA; f = lambda a, b: np.clip((m - math.cos(math.radians(a)))/(math.cos(math.radians(b)) - math.cos(math.radians(a))), 0, 1); c = c + hx('8cffb4')*(np.clip((m - .80)/.20, 0, 1)**3*.40)[..., None]; di = f(8.2, 7.8)[..., None]; e1 = uni(np.cross(LUNA, V(0, 1, 0))); e2 = np.cross(e1, LUNA); x, yy = u @ e1, u @ e2; cr = sum(k*np.clip(1 - np.hypot(x - a, yy - b)/r, 0, 1)**.5 for a, b, r, k in ((.05, .045, .038, .16), (-.055, -.02, .05, .18), (.012, -.07, .030, .13), (-.03, .078, .024, .12), (.082, -.032, .022, .12)))
    q = (y > .07) & (m < .985)
    if q.any(): s_ = u[q].reshape(-1, 3) @ _E.T; j = s_.argmax(1); br = np.clip((s_[np.arange(len(j)), j] - .999996)/.000004, 0, 1)*_K[j]; w = c[q].reshape(-1, 3); w += br[:, None]*1.4; c[q] = w
    return (c*(1 - di) + hx('e4ffd8')*((1.22 - cr)[..., None])*di).astype(np.float32)
VERDE = [1.0]                                                                                                            # cuánta luz verde llega por detrás: de espaldas, poca, o el pelo café se ve musgoso
def _luces(clave=-38, el=38, k=1.0, contra=1.0, cie=.74, bajo=.36):
    L = F.luz; return dict(luces=[L(clave, el, 'fff0dc', 2.60*k, True, espec=.45, deja=.10), L(150, 30, 'b49cff', 2.2*contra, solo=True), L(214, 24, '7cffb0', 1.25*contra*VERDE[0], solo=True), L(clave + 100, 14, 'b8b8ff', .85*k, solo=True), L(0, -14, 'c8c8ff', bajo, solo=True, espec=0)], cielo='b4b8f0', cielo_e=cie*1.05, suelo='7c8cac', suelo_e=.50, borde='c4ccff', borde_e=.38, refleja='e4ecff', refleja_e=1.05)
ES.cielo = lambda *a: _cielo; ES.luces = _luces; ES.NIEBLA = ('4c5c84', 11.0, 60.0, .58)
