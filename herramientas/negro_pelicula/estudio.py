"""estudio.py: el estudio de la película del gato negro. Usa el del Esfinge (cámara, luces, sombras, monstruos) y le cambia lo propio: los actores, los trucos y los tejados de noche."""
import os, sys
_A0 = os.path.dirname(os.path.abspath(__file__)); _H0 = os.path.dirname(_A0); sys.path[:0] = [_A0, _H0, _H0 + '/esfinge_pelicula', _H0 + '/esfinge_boceto']
DATOS = os.environ.get('NEGRO_DATOS', '/tmp/evn'); os.environ['ESF_DATOS'] = DATOS
import cine as CI, numpy as np, math
from prismas import V, uni
CI.DATOS = DATOS; CI.LUZ_P.update(G='62ff4a'); PORTE = dict(el=1.90, ella=1.80); MODELADO = dict(el=0, ella=0)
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
        if k not in s.colores: import negro_juego as J; s.colores[k] = J.color_de_rareza(s.q, k, s)
        return s.colores[k]
    def elegido(s, tono): import negro_tonos as TO; k = 't' + repr(sorted(tono.items())); s.colores.setdefault(k, None); s.colores[k] = s.colores[k] or TO.colorea_actor(s, **tono); return s.colores[k]
    def tris(s, p, ropa='superior', x=(0, 0, 0), giro=0.0, brillo=1.0, alza=0.0, tono=None, formas=None):
        f0 = s.formas
        if tono and 'formas' in tono: formas = tono['formas']; tono = {k: v for k, v in tono.items() if k != 'formas'} or None
        if formas: s.formas = set(formas)
        r = super().tris(p, ropa, x, giro, brillo, alza, tono); s.formas = f0; return r
class Hechizos(CI.Hechizos):
    def __init__(s):
        import esfinge_hechizos as EH, negro_trucos as D; viejo = EH.mallas; EH.mallas = D.mallas
        try: super().__init__()
        finally: EH.mallas = viejo
        s.H = D
CI.Actor, CI.Hechizos = Actor, Hechizos
import rodaje as RO
from rodaje import *
RO.Actor, RO.Hechizos = Actor, Hechizos
import negro_pelea as MP
_PU = {}
def lugar(q, clip, hu, t, d=(0, 0, 0)):
    k = (q, clip, hu, round(t, 3))
    if k not in _PU: a = actor(q); W, X = a.huesos(a.pose(clip, t)); i = a.ix[hu]; n = np.linalg.norm(W[i], axis=0); _PU[k] = (X[i] + (W[i]/np.maximum(n, 1e-9) if n.max() > .01 else W[i]) @ np.asarray(d, float))*a.esc
    return _PU[k]
def punta(q, clip, l, t):
    k = (q, clip, 'filo' + l, round(t, 3))
    if k not in _PU:
        a = actor(q); W, X = a.huesos(a.pose(clip, t)); i = a.ix['Daga' + l]
        if not hasattr(a, 'fi'): a.fi = {}
        if l not in a.fi: q_ = a.T[a.hu_de == i] if hasattr(a, 'hu_de') else a.T[a.B[::3, 0] == i]; q_ = q_.reshape(-1, 3) - a.pv[i]; a.fi[l] = q_[np.linalg.norm(q_, axis=1).argmax()]
        _PU[k] = (X[i] + W[i] @ (a.fi[l]*.8))*a.esc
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
# ------------------------------------------------------------------------------ los tejados, de noche
def _plaza():
    if 'p' not in RO._A: RO._A['p'] = F.abre(F.TMP + '/M/tejados.npz')
    return RO._A['p']
RO.plaza = plaza = _plaza
_c0 = ES.cielo('141c46', '3a4a8c', '8c84c0', '3a3a5c'); LUNA = np.array([-.50, .40, -.77]); LUNA = LUNA/np.linalg.norm(LUNA)
_r = np.random.RandomState(5); _E = _r.normal(size=(420, 3)); _E[:, 1] = np.abs(_E[:, 1]) + .12; _E /= np.linalg.norm(_E, axis=1)[:, None]; _K = _r.uniform(.25, 1.0, 420)**2
def _cielo(d):
    """El cielo de siempre con una luna enorme y estrellas."""
    c = _c0(d).copy(); u = d/np.maximum(1e-9, np.linalg.norm(d, axis=-1, keepdims=True)); m = u @ LUNA; f = lambda a, b: np.clip((m - math.cos(math.radians(a)))/(math.cos(math.radians(b)) - math.cos(math.radians(a))), 0, 1); hal = np.clip((m - .80)/.20, 0, 1)**3
    c += np.asarray(F.hx('8fa8ff'), np.float32)*(hal*.55)[..., None]; di = f(7.6, 7.2)[..., None]; e1 = uni(np.cross(LUNA, V(0, 1, 0))); e2 = np.cross(e1, LUNA); x, y = u @ e1, u @ e2; cr = sum(k*np.clip(1 - np.hypot(x - a, y - b)/r, 0, 1)**.5 for a, b, r, k in ((.045, .04, .035, .16), (-.05, -.02, .045, .18), (.01, -.065, .028, .13), (-.03, .07, .022, .12), (.075, -.03, .020, .12))); c = c*(1 - di) + np.asarray(F.hx('fff4d6'), np.float32)*((1.28 - cr)[..., None])*di
    q = (u[..., 1] > .08) & (m < .985)
    if q.any(): s_ = u[q].reshape(-1, 3) @ _E.T; j = s_.argmax(1); br = np.clip((s_[np.arange(len(j)), j] - .999996)/.000004, 0, 1)*_K[j]; w = c[q].reshape(-1, 3); w += br[:, None]*1.4; c[q] = w
    return c.astype(np.float32)
_KL = [1.0]
def _luces(clave=-38, el=38, k=1.0, contra=1.0, cie=.74, bajo=.36):
    L = F.luz; return dict(luces=[L(clave, el, 'fff0dc', 2.55*k, True, espec=.50, deja=.10), L(150, 30, '9db8ff', 3.3*contra*_KL[0], solo=True), L(214, 24, 'ffa86a', 2.1*contra*_KL[0], solo=True), L(clave + 100, 14, 'a8b4ff', .9*k, solo=True), L(0, -14, 'c8c8ff', bajo, solo=True, espec=0)], cielo='aab4f4', cielo_e=cie*1.12*(.72 + .28*_KL[0]), suelo='8088b8', suelo_e=.50, borde='b8c8ff', borde_e=.46*(.35 + .65*_KL[0]), refleja='dce4ff', refleja_e=1.05)
ES.cielo = lambda *a: _cielo; ES.luces = _luces; ES.NIEBLA = ('4c5496', 10.0, 64.0, .60)
sys.path[:0] = [_A0]                                             # cine y rodaje ponen delante la carpeta del Esfinge
# ------------------------------------------------------------------------------ hacerse invisible: el cuerpo se deshace en un velo desde los pies, y quedan los ojos
def velado(T, C, E, M, alto, cam, k=1.0, x=(0, 0, 0)):
    """(macizo, velo): lo que está bajo `alto` se vuelve un velo con el canto morado."""
    ce = T.mean(1); b = ce[:, 1] - x[1] < alto + .05*np.sin(ce[:, 0]*23 + ce[:, 2]*17); g, al = math.radians(cam['giro']), math.radians(cam['alt']); ojo = np.asarray(cam['mira'], float) + cam['dist']*np.array([math.sin(g)*math.cos(al), math.sin(al), math.cos(g)*math.cos(al)])
    n = np.cross(T[b][:, 1] - T[b][:, 0], T[b][:, 2] - T[b][:, 0]); n /= np.maximum(1e-9, np.linalg.norm(n, axis=1))[:, None]; v = ojo - ce[b]; v /= np.linalg.norm(v, axis=1)[:, None]; f = (n*v).sum(1); vis = f > 0; ca = (1 - np.clip(f, 0, 1))**2.2; bo = np.exp(-np.abs(ce[b][:, 1] - x[1] - alto)/.05)
    co = np.array([.30, .10, 1.0], np.float32)*(k*(.012 + .34*ca + .5*bo))[:, None]; co = co*vis[:, None]; s = ~b; return (T[s], C[s], E[s], M[s]), (T[b][vis], co[vis].astype(np.float32), np.full(int(vis.sum()), .10, np.float32), 'Velo')
_cuadro0 = RO.cuadro
def cuadro(P, *a, **k):
    g = abs((P['cam']['giro'] + 180) % 360 - 180); _KL[0] = float(np.interp(g, (80, 150), (1.0, .15)))          # visto por la espalda, la luz de contra le daba de lleno y el negro salía lila
    Q = [q for q in P.get('quien', ()) if 'velo' in q]
    if Q:
        P = dict(P); P['quien'] = [q for q in P['quien'] if 'velo' not in q]; P['extra'] = list(P.get('extra', ())); P['hechizos'] = list(P.get('hechizos', ()))
        for q in Q:
            ac = actor(q['q']); t = ac.tris(q['p'], q.get('ropa', 'superior'), q.get('x', (0, 0, 0)), q.get('giro', 0), q.get('brillo', 1.0)); oj = ac.ojos_(q.get('ropa', 'superior')); s, v = velado(*t, q['velo'], P['cam'], x=q.get('x', (0, 0, 0))); P['extra'].append(s); P['extra'].append(tuple(z[oj] for z in t)); P['hechizos'].append(([], [v], dict(luces=())))
    return _cuadro0(P, *a, **k)
RO.cuadro = cuadro
def _ojos(s, ropa):
    q = np.nonzero(s.caras(ropa) & (np.abs(s.W_).max((1, 2)) > .01)[s.B[::3, 0]])[0]
    if not hasattr(s, 'pz_'): s.pz_ = np.array([str(x) for x in np.load(f'{DATOS}/piel_{s.q}.npz')['hu']])[np.load(f'{DATOS}/piel_{s.q}.npz')['PZ']]
    return np.isin(s.pz_[q], ('OjoD', 'OjoI', 'PupilaD', 'PupilaI', 'PupilaGD', 'PupilaGI'))
Actor.ojos_ = _ojos
def con_ojos(mo, carpeta, malla='ojos_siempre_0'):
    """Los ojos nuevos de los Maine Coon van en un archivo aparte (ojos.glb): sin él salen con las cuencas vacías."""
    import json, struct, tempfile
    b = open(carpeta + '/ojos.glb', 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; j = json.loads(b[20:20 + n]); j['animations'] = []; js = json.dumps(j).encode(); js += b' '*(-len(js) % 4); re = b[20 + n:]; f = tempfile.NamedTemporaryFile(suffix='.glb', delete=False); f.write(struct.pack('<III', 0x46546C67, 2, 20 + len(js) + len(re)) + struct.pack('<II', len(js), 0x4E4F534A) + js + re); f.close(); o = CI.Mob(f.name, malla=malla); os.unlink(f.name)
    nm = [mo.no[x].get('name') for x in mo.jo]; va = np.array([nm.index(o.no[x].get('name')) for x in o.jo], np.int16); mo.J = np.ascontiguousarray(np.concatenate([mo.J, va[o.J]])); mo.T, mo.W, mo.C, mo.E, mo.M = (np.ascontiguousarray(np.concatenate([getattr(mo, k), getattr(o, k)])) for k in 'TWCEM'); return mo
