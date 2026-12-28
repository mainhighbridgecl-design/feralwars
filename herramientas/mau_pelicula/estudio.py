"""estudio.py: el estudio de la película del Mau. Usa el del Esfinge (cámara, luces, sombras, monstruos) y le cambia lo propio: los actores, los disparos y el patio."""
import os, sys
_A0 = os.path.dirname(os.path.abspath(__file__)); _H0 = os.path.dirname(_A0); sys.path[:0] = [_A0, _H0, _H0 + '/esfinge_pelicula', _H0 + '/esfinge_boceto']
DATOS = os.environ.get('MAU_DATOS', '/tmp/evm'); os.environ['ESF_DATOS'] = DATOS
import cine as CI, numpy as np, math
from prismas import V
CI.DATOS = DATOS; CI.LUZ_P.update(G='58ff6a'); PORTE = dict(el=1.95, ella=1.85); MODELADO = dict(el=2.278*.78, ella=2.289*.78)
_Base = CI.Actor
class Actor(_Base):
    ALTO = {q: PORTE[q]/MODELADO[q] for q in PORTE}
    def __init__(s, q, esc=None): super().__init__(q, esc); s.formas = {'var_entera'}; s.tinta = None
    def caras(s, ropa, arma=True):
        k = repr(ropa) + repr(sorted(s.formas))
        if k not in s.cache: va = CI.puesta(ropa) | s.formas; va |= {'con_' + r for r in va if r in CI.RAN}; s.cache[k] = np.isin(s.R, [i for i, r in enumerate(s.RA) if r in va])
        return s.cache[k]
    def color(s, ropa):
        k = ropa if ropa in ('normal', 'epico', 'legendario') else ''
        if not k: return s.C
        if k not in s.colores: import mau_juego as J; s.colores[k] = J.color_de_rareza(s.q, k, s)
        return s.colores[k]
    def elegido(s, tono): import mau_tonos as TO; k = 't' + repr(sorted(tono.items())); s.colores.setdefault(k, None); s.colores[k] = s.colores[k] or TO.colorea_actor(s, **tono); return s.colores[k]
    def tris(s, p, ropa='superior', x=(0, 0, 0), giro=0.0, brillo=1.0, alza=0.0, tono=None, formas=None):
        f0 = s.formas
        if tono and 'formas' in tono: formas = tono['formas']; tono = {k: v for k, v in tono.items() if k != 'formas'} or None
        if formas: s.formas = set(formas)
        r = super().tris(p, ropa, x, giro, brillo, alza, tono); s.formas = f0; return r
class Hechizos(CI.Hechizos):
    def __init__(s):
        import esfinge_hechizos as EH, mau_disparos as D; viejo = EH.mallas; EH.mallas = D.mallas
        try: super().__init__()
        finally: EH.mallas = viejo
        s.H = D
CI.Actor, CI.Hechizos = Actor, Hechizos
import rodaje as RO
from rodaje import *
RO.Actor, RO.Hechizos = Actor, Hechizos
import mau_pelea as MP
_PU = {}
def lugar(q, clip, hu, t, d=(0, 0, 0)):
    k = (q, clip, hu, round(t, 3))
    if k not in _PU: a = actor(q); W, X = a.huesos(a.pose(clip, t)); i = a.ix[hu]; n = np.linalg.norm(W[i], axis=0); _PU[k] = (X[i] + (W[i]/np.maximum(n, 1e-9) if n.max() > .01 else W[i]) @ np.asarray(d, float))*a.esc
    return _PU[k]
def contexto(q, clip, blancos):
    """De dónde sale todo: el centro de la cuerda y la palma derecha, en el marco del arquero."""
    def mu(t): return (lugar(q, clip, 'CuerdaA', t) + lugar(q, clip, 'CuerdaB', t))/2 if False else lugar(q, clip, 'Arco', t)
    return hech().H.De(mu=mu, mano=lambda t: lugar(q, clip, 'DedosI', t), blancos=blancos, ella=q == 'ella')
def lanza(q, clip, t, x, giro, blancos, **k):
    H = hech().H; C = contexto(q, clip, blancos)
    if clip in H.TODOS: L, d = H.TODOS[clip][0](t, C, **k)
    else: L, d = H.tiro(t, C, e=1.5 if clip == 'Ataque3' else 1.0, **k)
    O, Vv = hech().tris(L, x, giro); R = ry_(giro); d['luces'] = [(R @ np.asarray(p, float) + np.asarray(x, float), c, e) for p, c, e in d.get('luces', ()) if e > .01]; return O, Vv, d
RO.contexto, RO.lanza = contexto, lanza
# ------------------------------------------------------------------------------ el patio, al caer la tarde
def _plaza():
    if 'p' not in RO._A: RO._A['p'] = F.abre(F.TMP + '/M/patio.npz')
    return RO._A['p']
RO.plaza = plaza = _plaza
_cielo = ES.cielo('1c2a62', 'b0567e', 'ffb46c', 'b8895a')
def _luces(clave=-38, el=34, k=1.0, contra=1.0, cie=.74, bajo=.36):
    L = F.luz; return dict(luces=[L(clave, el, 'ffe6c4', 2.45*k, True, espec=.45, deja=.10), L(158, 26, 'ffb07a', 1.7*contra, solo=True), L(206, 26, '9ad8ff', 1.15*contra, solo=True), L(clave + 100, 14, 'c0c8ff', .65*k, solo=True), L(0, -14, 'ffe6d0', bajo, solo=True, espec=0)], cielo='c4c0ee', cielo_e=cie, suelo='a08a78', suelo_e=.44, borde='ffe6cc', borde_e=.30, refleja='fff0dc', refleja_e=1.0)
ES.cielo = lambda *a: _cielo; ES.luces = _luces; ES.NIEBLA = ('d89a78', 9.0, 60.0, .62)
sys.path[:0] = [_A0]                                             # cine y rodaje ponen delante la carpeta del Esfinge: sin esto se importaban su película y su música
