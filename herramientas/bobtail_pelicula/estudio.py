"""estudio.py: el estudio de la película del Bobtail japonés. Usa el del Esfinge (cámara, luces, sombras, monstruos) y le cambia lo propio: los actores, los trucos y el jardín de los cerezos."""
import os, sys
_A0 = os.path.dirname(os.path.abspath(__file__)); _H0 = os.path.dirname(_A0); sys.path[:0] = [_A0, _H0, _H0 + '/esfinge_pelicula', _H0 + '/esfinge_boceto']
DATOS = os.environ.get('BOBTAIL_DATOS', '/tmp/evb'); os.environ['ESF_DATOS'] = DATOS
import cine as CI, numpy as np, math
from prismas import V, uni
CI.DATOS = DATOS; CI.LUZ_P.update(R='ff86b8', O='ffc03c', B='d8eaff', K='ff4426'); PORTE = dict(el=1.95, ella=1.85); MODELADO = dict(el=0, ella=0)
_Base = CI.Actor
class Actor(_Base):
    ALTO = dict(el=1.0, ella=1.0)
    def __init__(s, q, esc=None):
        super().__init__(q, esc); s.formas = {'var_entera'}; W, X = s.huesos(s.pose('Idle', 0.0)); s.esc = PORTE[q]/s.alto_(); s.formas = {'var_entera'}; s.tinta = None
    def alto_(s): """De la planta a la punta de las orejas, sin nada puesto."""; e = s.esc; s.esc = 1.0; T = s.tris(s.pose('Idle', 0.0), '')[0]; s.esc = e; return float(T[..., 1].max())
    def caras(s, ropa, arma=True):
        k = repr(ropa) + repr(sorted(s.formas))
        if k not in s.cache: va = CI.puesta(ropa) | s.formas; va |= {'con_' + r for r in va if r in CI.RAN}; s.cache[k] = np.isin(s.R, [i for i, r in enumerate(s.RA) if r in va])
        return s.cache[k]
    def color(s, ropa):
        k = ropa if ropa in ('normal', 'epico', 'legendario') else ''
        if not k: return s.C
        if k not in s.colores: import bobtail_juego as J; s.colores[k] = J.color_de_rareza(s.q, k, s)
        return s.colores[k]
    def elegido(s, tono): import bobtail_tonos as TO; k = 't' + repr(sorted(tono.items())); s.colores.setdefault(k, None); s.colores[k] = s.colores[k] or TO.colorea_actor(s, **tono); return s.colores[k]
    def tris(s, p, ropa='superior', x=(0, 0, 0), giro=0.0, brillo=1.0, alza=0.0, tono=None, formas=None):
        f0 = s.formas
        if tono and 'formas' in tono: formas = tono['formas']; tono = {k: v for k, v in tono.items() if k != 'formas'} or None
        if formas: s.formas = set(formas)
        r = super().tris(p, ropa, x, giro, brillo, alza, tono); s.formas = f0; return r
class Hechizos(CI.Hechizos):
    def __init__(s):
        import esfinge_hechizos as EH, bobtail_trucos as D; viejo = EH.mallas; EH.mallas = D.mallas
        try: super().__init__()
        finally: EH.mallas = viejo
        s.H = D
CI.Actor, CI.Hechizos = Actor, Hechizos
import rodaje as RO
from rodaje import *
RO.Actor, RO.Hechizos = Actor, Hechizos
import bobtail_pelea as MP
_PU = {}
def lugar(q, clip, hu, t, d=(0, 0, 0)):
    k = (q, clip, hu, round(t, 3))
    if k not in _PU: a = actor(q); W, X = a.huesos(a.pose(clip, t)); i = a.ix[hu]; n = np.linalg.norm(W[i], axis=0); _PU[k] = (X[i] + (W[i]/np.maximum(n, 1e-9) if n.max() > .01 else W[i]) @ np.asarray(d, float))*a.esc
    return _PU[k]
def punta(q, clip, l, t):
    k = (q, clip, 'filo', round(t, 3))
    if k not in _PU:
        a = actor(q); W, X = a.huesos(a.pose(clip, t)); i = a.ix['Mandoble']
        if not hasattr(a, 'fi'): w = a.T[a.B[::3, 0] == i].reshape(-1, 3) - a.pv[i]; a.fi = w[np.linalg.norm(w, axis=1).argmax()]
        _PU[k] = (X[i] + W[i] @ (a.fi*.8))*a.esc
    return _PU[k]
def contexto(q, clip, blancos):
    """De dónde sale todo: las puntas de las dagas y las palmas, en el marco del gato."""
    return hech().H.De(filo=lambda t, l='D': punta(q, clip, l, t), mano=lambda t, l='D': lugar(q, clip, 'Dedos' + l, t), blancos=blancos, ella=q == 'ella')
def lanza(q, clip, t, x, giro, blancos, **k):
    H = hech().H; C = contexto(q, clip, blancos)
    if clip in H.TODOS: L, d = H.TODOS[clip][0](t, C, **k)
    else: L, d = H.tiro(t, C, clip=clip, **k)
    O, Vv = hech().tris(L, x, giro); R = ry_(giro); d['luces'] = [(R @ np.asarray(p, float) + np.asarray(x, float), c, e) for p, c, e in d.get('luces', ()) if e > .01]; return O, Vv, d
RO.contexto, RO.lanza = contexto, lanza
# ------------------------------------------------------------------------------ el jardín, a la hora dorada
def _plaza():
    if 'p' not in RO._A: RO._A['p'] = F.abre(F.TMP + '/M/jardin.npz')
    return RO._A['p']
RO.plaza = plaza = _plaza
_c0 = ES.cielo('5a8ed0', 'bcd0ea', 'ffdcc8', 'd8c8c0'); SOL = np.array([-.42, .30, -.86]); SOL = SOL/np.linalg.norm(SOL)
_r = np.random.RandomState(8); _N = [(uni(np.array([math.sin(a), e, math.cos(a)])), w, h) for a, e, w, h in zip(_r.uniform(0, 6.28, 30), _r.uniform(.10, .55, 30), _r.uniform(.10, .26, 30), _r.uniform(.018, .045, 30))]
def _cielo(d):
    """Celeste arriba y durazno abajo, con un sol pálido y nubes alargadas como de grabado."""
    c = _c0(d).copy(); u = d/np.maximum(1e-9, np.linalg.norm(d, axis=-1, keepdims=True)); m = np.clip(u @ SOL, -1, 1); c += np.asarray(F.hx('ffc890'), np.float32)*(np.clip((m - .75)/.25, 0, 1)**3*.38)[..., None]; di = np.clip((m - math.cos(math.radians(5.6)))/(math.cos(math.radians(5.3)) - math.cos(math.radians(5.6))), 0, 1)[..., None]; c = c*(1 - di) + np.asarray(F.hx('ffb48c'), np.float32)*1.25*di
    for n, w, h in _N:
        e = np.cross([0, 1, 0], n); e /= np.linalg.norm(e); g = np.cross(n, e); x, y = (u @ e)/w, (u @ g)/h; z = (u @ n) > 0; q = np.zeros(x.shape, bool)
        for dx, dy, r in ((-.45, -.3, .55), (.1, .15, .62), (.55, -.35, .45)): xx = np.maximum(0, np.abs(x - dx) - r*.6); q |= (xx/.3)**2 + ((y - dy)/.5)**2 < 1
        q &= z; c[q] = c[q]*.35 + np.asarray(F.hx('fff2ea'), np.float32)*.68
    return c.astype(np.float32)
def _luces(clave=-38, el=40, k=1.0, contra=1.0, cie=.74, bajo=.36):
    L = F.luz; return dict(luces=[L(clave, el, 'fff0d8', 2.45*k, True, espec=.50, deja=.12), L(150, 30, 'ffd0a0', 2.5*contra, solo=True), L(214, 24, 'ffb4c8', 1.6*contra, solo=True), L(clave + 100, 14, 'c8d4ff', .8*k, solo=True), L(0, -14, 'ffe4d0', bajo, solo=True, espec=0)], cielo='c4d4f8', cielo_e=cie*1.05, suelo='d8bca0', suelo_e=.52, borde='ffe4d0', borde_e=.42, refleja='fff4e4', refleja_e=1.05)
ES.cielo = lambda *a: _cielo; ES.luces = _luces; ES.NIEBLA = ('f0d4cc', 12.0, 60.0, .62)
sys.path[:0] = [_A0]                                             # cine y rodaje ponen delante la carpeta del Esfinge
def con_ojos(mo, carpeta, malla='ojos_siempre_0'):
    """Los ojos nuevos de los Maine Coon van en un archivo aparte (ojos.glb): sin él salen con las cuencas vacías."""
    import json, struct, tempfile
    b = open(carpeta + '/ojos.glb', 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; j = json.loads(b[20:20 + n]); j['animations'] = []; js = json.dumps(j).encode(); js += b' '*(-len(js) % 4); re = b[20 + n:]; f = tempfile.NamedTemporaryFile(suffix='.glb', delete=False); f.write(struct.pack('<III', 0x46546C67, 2, 20 + len(js) + len(re)) + struct.pack('<II', len(js), 0x4E4F534A) + js + re); f.close(); o = CI.Mob(f.name, malla=malla); os.unlink(f.name)
    nm = [mo.no[x].get('name') for x in mo.jo]; va = np.array([nm.index(o.no[x].get('name')) for x in o.jo], np.int16); mo.J = np.ascontiguousarray(np.concatenate([mo.J, va[o.J]])); mo.T, mo.W, mo.C, mo.E, mo.M = (np.ascontiguousarray(np.concatenate([getattr(mo, k), getattr(o, k)])) for k in 'TWCEM'); return mo
