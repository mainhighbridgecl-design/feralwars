"""El estudio de la película del Beagle: el del gato negro (negro_pelicula/estudio.py) con sus datos, sus tiros y su lugar, el bosque de otoño al atardecer."""
import os, sys, importlib.util
_A = os.path.dirname(os.path.abspath(__file__)); _H = os.path.dirname(_A); os.environ['NEGRO_DATOS'] = os.environ.get('BEAGLE_DATOS', '/tmp/bvk'); sys.path[:0] = [_H]
import beagle_disparos as BD, beagle_tiros as BT, beagle_magia as MG, json
try: import beagle_juego, beagle_tonos; sys.modules.update(negro_juego=beagle_juego, negro_tonos=beagle_tonos)
except ImportError as _e: print('sin colores de rareza todavía:', _e)
sys.modules.update(negro_trucos=BD)
_s = importlib.util.spec_from_file_location('estudio_negro', _H + '/negro_pelicula/estudio.py'); N_ = importlib.util.module_from_spec(_s); sys.modules['estudio_negro'] = N_; _s.loader.exec_module(N_)
from estudio_negro import *
from estudio_negro import RO, CI, ES, F
if _A in sys.path: sys.path.remove(_A)
sys.path[:0] = [_A]
import numpy as np, math
N_.PORTE.update(el=1.85, ella=1.75)
# ------------------------------------------------------------------------------ el arma que cambia de forma: la dice el clip
FORMA_ = dict(Rodilla=1, Plomo=1, Eagle=1, Cegadora=1, Danza=1, Mira=2, Supresion=2, Culatazo=2, Alto_calibre=2, Tiro_cabeza=2, Apunta=2); ARMAS = ('arma', 'arma_pistolas', 'arma_rifle')
def forma_de(c): return FORMA_.get(c, 1 if c.endswith('_p') or c.endswith('_p_loop') else 0)
class Pose(dict): forma = 0
_sigue = RO.sigue
def sigue(q, L, t, une=.16, forma=None):
    p, c, w = _sigue(q, L, t, une); p = Pose(p); p.forma = forma_de(c) if forma is None else forma; return p, c, w
RO.sigue = N_.sigue = sigue
def _caras(s, ropa, arma=True):
    fo = getattr(s, '_fo', 0); k = repr(ropa) + repr(sorted(s.formas)) + str(fo)
    if k not in s.cache:
        va = CI.puesta(ropa) | s.formas; va |= {'con_' + r for r in va if r in CI.RAN}
        if 'arma' in va: va = (va - set(ARMAS)) | {ARMAS[fo]}
        s.cache[k] = np.isin(s.R, [i for i, r in enumerate(s.RA) if r in va])
    return s.cache[k]
Actor.caras = _caras; _tris = Actor.tris
def _tris2(s, p, *a, **k): s._fo = getattr(p, 'forma', 0); return _tris(s, p, *a, **k)
Actor.tris = _tris2
# ------------------------------------------------------------------------------ el lugar
def _plaza():
    if 'p' not in RO._A: f = F.TMP + '/M/bosque_b.npz'; RO._A['p'] = F.abre(f if os.path.exists(f) else F.TMP + '/M/claro_t.npz')
    return RO._A['p']
RO.plaza = plaza = N_.plaza = _plaza
LUZ_Q = dict(el=dict(F='ff9a3c', B='8cff4a', E='6cc8ff', R='ff3038'), ella=dict(F='ff6a5c', B='4cf0d4', E='6cc8ff', R='ff3038'))
for q_, d_ in LUZ_Q.items(): CI.LUZ_P.update({k + q_: v for k, v in d_.items()})
getattr(RO, 'LUZ_P', CI.LUZ_P).update(CI.LUZ_P)
# ------------------------------------------------------------------------------ los tiros: los mismos del juego (beagle_tiros.py)
CLIPS = dict(Escopetazo='virote_certero', Rafaga='rafaga', Doble='disparo_doble', Perforante='virote_perforante', Aliento='disparo_de_caceria', Rodilla='cepo', Plomo='red', Eagle='boleadora', Cegadora='trampa_de_humo', Danza='campo_minado', Mira='marcar_presa', Supresion='aullido_de_caceria', Culatazo='mordisco', Alto_calibre='persecucion_salvaje', Tiro_cabeza='jauria')
MEC = {h['id'].split('__')[1]: h.get('mecanica') or {} for h in (lambda o: (lambda f: f(f, o))(lambda f, o: ([o] if isinstance(o, dict) and str(o.get('id', '')).startswith('beagle__') else []) + [x for v in (o.values() if isinstance(o, dict) else o if isinstance(o, list) else ()) for x in f(f, v)]))(json.load(open(os.path.dirname(_H) + '/juego/datos/habilidades.json')))}
SALE, CASTEO = .20, 1.0          # todos salen a los .20 de su clip; el Tiro a la cabeza, después de un segundo apuntando
def hech(q='el'):
    if ('h', q) not in RO._A:
        v = BD.mallas; BD.mallas = lambda *a: v(q == 'ella')
        try: RO._A['h', q] = N_.Hechizos()
        finally: BD.mallas = v
    return RO._A['h', q]
RO.hech = N_.hech = hech
EJES = {}; LARGO = ((.927, .121), (.520, .120), (1.319, .107)); _BO = {}
def boca(q, clip, t, izq=False, x=None):
    """La boca del arma (o lo que esté a x del puño), en el marco del perro."""
    k = (q, clip, round(t, 3), izq, x)
    if k not in _BO:
        if q not in EJES: EJES[q] = {a: np.array(b) for a, b in json.load(open(f'{CI.DATOS}/bocas_{q}.json')).items()}
        a = actor(q); W, X = a.huesos(a.pose(clip, t)); i = a.ix['PistolaD' if izq else 'Baston']; l, al = x or LARGO[forma_de(clip)]; e = EJES[q]; _BO[k] = (X[i] + W[i] @ ((e['fD'] if izq else e['f'])*l + (e['aD'] if izq else e['a'])*al))*a.esc
    return _BO[k]
def contexto(q, clip, blancos, aliados=None):
    """De dónde sale todo: la boca del arma y la mira. El Tiro a la cabeza cuenta desde que empieza a apuntar."""
    d = CASTEO if clip == 'Tiro_cabeza' else 0.0; de = lambda t: (clip, t - d) if t >= d else ('Apunta', t)
    return MG.De(boca=lambda t, izq=False: boca(q, *de(t), izq), mira=lambda t: boca(q, *de(t), False, (.44, .235)), blancos=blancos or ((0, 4.0, 1.6),))
def pegan(mec, bl, hb, ts, vuela):
    """Lo que en el juego decide lanzador.gd: a quién le pega y en qué segundo. [(segundo, dónde, alto)]"""
    fo, R, A = mec.get('forma'), float(mec.get('radio', 0)), float(mec.get('alcance', 0)); T = [ts + float(mec.get('retraso', 0)) + i*float(mec.get('cada', 0)) for i in range(int(mec.get('golpes', 1)))]
    if fo == 'proyectil': S_ = [(b, h) for b, h in zip(bl, hb) if np.linalg.norm(b - bl[0]) < R + .4]; T = [ts + vuela]
    elif fo == 'linea': S_ = [(b, h) for b, h in zip(bl, hb) if abs(b[0]) < 1.05 and 0 < b[2] < A + .4]
    elif fo == 'cono': an = math.radians(float(mec.get('angulo', 60)))/2; S_ = [(b, h) for b, h in zip(bl, hb) if abs(math.atan2(b[0], b[2])) < an + .1 and np.linalg.norm(b) < A + .4]
    elif fo == 'circulo': S_ = [(b, h) for b, h in zip(bl, hb) if np.linalg.norm(b) < R + .4]
    elif fo == 'area': S_ = [(b, h) for b, h in zip(bl, hb) if np.linalg.norm(b - bl[0]) < R + .4]
    else: S_ = [(bl[0], hb[0])]
    return sorted([(t, b, h) for t in T for b, h in S_], key=lambda x: x[0])
CAM = [0.0]                                                                                                              # el giro de la cámara del plano, en grados
def conjura(q, clip, t, blancos=None, **k):
    C = contexto(q, clip, blancos); C.camara = math.radians(CAM[0] - k.pop('giro_', 0.0)); ella = q == 'ella'; n = CLIPS.get(clip); mec = {**MEC.get(n, {}), **k}; bl, hb = C.bl, C.hb; d = dict(sale=SALE, pega=[], luces=[])
    if n is None and not clip.startswith('Ataque'): return BT.Tiros('nada', t, 0.0, C, mec, ella), d
    if n is None:                                                                                                       # los ataques básicos
        ts = .32; m = BT.Tiros('basico', t - ts, 0.0, C, mec, ella); m.forma = forma_de(clip)
        if t < ts: return m, d
        m.b = MG.v3(bl[0]) + MG.Y*hb[0]*.58; L = []
        for i, izq in enumerate((False, True) if clip == 'Ataque3_p' else (clip == 'Ataque2_p',)): m.a = MG.v3(C.boca(ts, izq)); m.k0 = int(clip[6]) + i; m.vuela = MG.largo(m.b - m.a)/(26., 24., 45.)[m.forma]; m._basico()
        d['pega'] = [ts + m.vuela]; d['quien'] = [0]; return m, d
    ts = SALE + (CASTEO if clip == 'Tiro_cabeza' else 0); m = BT.Tiros(n, t, ts, C, mec, ella); d['sale'] = ts; m.a = MG.v3(C.boca(ts)); m.vuela = max(.06, float(np.linalg.norm(bl[0]))/16.0) if mec['forma'] == 'proyectil' else .06
    G_ = pegan(mec, bl, hb, ts, m.vuela); d['pega'] = [g[0] for g in G_]; d['quien'] = [next(i for i, b in enumerate(bl) if b is g[1]) for g in G_]
    m.golpes = [[g[0], g[1], g[2]] for g in G_ if t >= g[0]]; m.b = MG.v3(bl[0]) + MG.Y*hb[0]*.58
    f = getattr(m, ('_' if t >= ts else '_carga_') + n, None)
    if f: f()
    return m, d
def lanza(q, clip, t, x, giro, blancos, aliados=None, **k):
    m, d = conjura(q, clip, t, blancos, giro_=giro, **k); O, Vv = hech(q).tris(m.L, x, giro); R = ry_(giro); d['luces'] = [(R @ np.asarray(p, float) + np.asarray(x, float), c_ + q, min(e, 4.5)*.8) for p, c_, e in m.luces if e > .01]; d['sones'] = m.sones; return O, Vv, d
RO.contexto, RO.lanza, N_.lanza, N_.contexto = contexto, lanza, lanza, contexto
# lo que en el juego hace el sombreador: los bordes que solo se ven de canto y las columnas de luz
def _velo(v, ojo):
    T, c, a, n = v
    if n.startswith(('Borde', 'Domo')) and len(T):
        q = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); q = q/np.maximum(1e-9, np.linalg.norm(q, axis=1))[:, None]; d = ojo - T.mean(1); d = d/np.linalg.norm(d, axis=1)[:, None]; f = np.abs((q*d).sum(1)); k = .05 + 1.15*(1 - f)**2.6; return T, c*BD.FI.get(n, 1.0)*k[:, None].astype(np.float32), a, n
    return (T, c*BD.FI[n], a, n) if n in BD.FI else v
_cuadro1 = N_._cuadro0
def cuadro(P, *a, **k):
    CAM[0] = P['cam']['giro']
    if P.get('hechizos'): c = P['cam']; g, al = math.radians(c['giro']), math.radians(c['alt']); ojo = np.asarray(c['mira'], float) + c['dist']*np.array([math.sin(g)*math.cos(al), math.sin(al), math.cos(g)*math.cos(al)]); P = dict(P); P['hechizos'] = [(O, [_velo(v, ojo) for v in V_], d) for O, V_, d in P['hechizos']]
    return _cuadro1(P, *a, **k)
RO.cuadro = cuadro
# ------------------------------------------------------------------------------ el atardecer de otoño: dorado abajo, lila arriba, con el sol bajo detrás de los árboles y nubes largas
SOL = np.array([-.46, .20, -.86]); SOL = SOL/np.linalg.norm(SOL)
def _cielo(d):
    u = d/np.maximum(1e-9, np.linalg.norm(d, axis=-1, keepdims=True)); y = u[..., 1]; hx = lambda c: np.asarray(F.hx(c), np.float32); c = np.zeros(d.shape, np.float32); pas = ((-1, 'b07c5c'), (-.02, 'ffd9a4'), (.07, 'ffc088'), (.18, 'f59a86'), (.36, 'b884b4'), (.62, '7c82c8'), (1.0, '5a6ec0'))
    for (a, k0), (b, k1) in zip(pas[:-1], pas[1:]): q = (y >= a) & (y <= b); t = ((y - a)/(b - a))[..., None]; c = np.where(q[..., None], hx(k0)*(1 - t) + hx(k1)*t, c)
    m = u @ SOL; c = c + hx('ffc070')*(np.clip((m - .72)/.28, 0, 1)**3*.55)[..., None]; di = np.clip((m - math.cos(math.radians(5.6)))/(math.cos(math.radians(5.2)) - math.cos(math.radians(5.6))), 0, 1)[..., None]
    az = np.arctan2(u[..., 0], u[..., 2]); nu = np.clip(np.sin(az*3.1 + y*9) * .5 + np.sin(az*7.3 - y*22 + 1.3)*.35 + np.sin(y*46 + np.sin(az*2.2)*2.4)*.55 - .55, 0, 1)*np.clip((y - .05)/.10, 0, 1)*np.clip((.62 - y)/.25, 0, 1); c = c*(1 - .55*nu[..., None]) + hx('ffe2c4')*(.55*nu)[..., None]
    return (c*(1 - di) + hx('fff2cc')*1.25*di).astype(np.float32)
def _luces(clave=-38, el=38, k=1.0, contra=1.0, cie=.74, bajo=.36):
    L = F.luz; return dict(luces=[L(clave, el, 'ffe9c8', 2.75*k, True, espec=.45, deja=.10), L(150, 30, 'ffb878', 2.3*contra*N_._KL[0], solo=True), L(214, 24, 'ff8f78', 1.7*contra*N_._KL[0], solo=True), L(clave + 100, 14, 'c4b8ff', .85*k, solo=True), L(0, -14, 'ffd8b8', bajo, solo=True, espec=0)], cielo='d4c4f0', cielo_e=cie*1.10, suelo='c89c74', suelo_e=.55, borde='ffe0c0', borde_e=.34, refleja='fff0e0', refleja_e=1.05)
ES.cielo = lambda *a: _cielo; ES.luces = _luces; ES.NIEBLA = ('e8b094', 14.0, 74.0, .55)
