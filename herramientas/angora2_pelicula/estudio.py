"""El estudio de la película del Angora: el del gato negro (negro_pelicula/estudio.py) con sus datos, sus milagros y su lugar, el jardín de los tulipanes al amanecer."""
import os, sys, importlib.util
_A = os.path.dirname(os.path.abspath(__file__)); _H = os.path.dirname(_A); os.environ['NEGRO_DATOS'] = os.environ.get('ANGORA_DATOS', '/tmp/evj'); sys.path[:0] = [_H]
import angora2_juego, angora2_tonos, angora2_milagros as MI; sys.modules.update(negro_trucos=MI, negro_juego=angora2_juego, negro_tonos=angora2_tonos)
_s = importlib.util.spec_from_file_location('estudio_negro', _H + '/negro_pelicula/estudio.py'); N_ = importlib.util.module_from_spec(_s); sys.modules['estudio_negro'] = N_; _s.loader.exec_module(N_)
from estudio_negro import *
from estudio_negro import RO, CI, ES, F
if _A in sys.path: sys.path.remove(_A)
sys.path[:0] = [_A]
import numpy as np, math
def _plaza():
    if 'p' not in RO._A: RO._A['p'] = F.abre(F.TMP + '/M/jardin_t.npz')
    return RO._A['p']
RO.plaza = plaza = N_.plaza = _plaza; CI.LUZ_P.update(O='ffd070', B='e8f0ff', C='7adcff'); getattr(RO, 'LUZ_P', CI.LUZ_P).update(CI.LUZ_P)
# ------------------------------------------------------------------------------ los milagros: cada uno con sus vidrios, él en azules y ella en rosados
def hech(q='el'):
    if ('h', q) not in RO._A:
        v = MI.mallas; MI.mallas = lambda *a: v(q == 'ella')
        try: RO._A['h', q] = N_.Hechizos()
        finally: MI.mallas = v
    return RO._A['h', q]
def contexto(q, clip, blancos, aliados=None):
    """De dónde sale todo: la palma y la luz del bastón, en el marco del gato."""
    return MI.De(mano=lambda t: lugar(q, clip, 'DedosD', t), estrella=lambda t: lugar(q, clip, 'LuzB', t), blancos=blancos or ((0, 4.0, 1.6),), aliados=aliados or ((0, 0, 1.9),))
def lanza(q, clip, t, x, giro, blancos, aliados=None, **k):
    C = contexto(q, clip, blancos, aliados); c = clip.lower(); L, d = MI.TODOS[c](t, C, **k) if c in MI.TODOS else MI.tiro(t, C, **k)
    O, Vv = hech(q).tris(L, x, giro); Vv = [(T, c_*APAGA.get((c, n), APAGA.get((c, ''), 1)), al, n) for T, c_, al, n in Vv] if c in ('santuario', 'renacer') else Vv; R = ry_(giro); d['luces'] = [(R @ np.asarray(p, float) + np.asarray(x, float), c_, e*(.30 if c == 'renacer' else .35 if c == 'santuario' else 1)) for p, c_, e in d.get('luces', ()) if e > .01]; return O, Vv, d
RO.contexto, RO.lanza, RO.hech, N_.hech, N_.lanza, N_.contexto = contexto, lanza, hech, hech, lanza, contexto
# lo que en el juego hace el sombreador (los bordes que solo se ven de canto, las columnas de luz) y el vidrio, que aquí se dibuja por los dos lados
APAGA = {('santuario', ''): .55, ('santuario', 'HazB'): .25, ('santuario', 'HazO'): .30, ('santuario', 'BordeDomo'): .45, ('santuario', 'BordeB'): .45, ('santuario', 'Vitral'): 1, ('santuario', 'PlumaDomo'): .9, ('renacer', ''): .75, ('renacer', 'HazB'): .4, ('renacer', 'HazO'): .5}          # con tanta luz junta, en la película se iba todo a blanco
FILM = dict(HazO=.36, HazB=.36, HazC=.45, Fulgor=.8)
def _velo(v, ojo):
    T, c, a, n = v
    if n.startswith('Borde'):
        q = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); q = q/np.maximum(1e-9, np.linalg.norm(q, axis=1))[:, None]; d = ojo - T.mean(1); d = d/np.linalg.norm(d, axis=1)[:, None]; f = np.abs((q*d).sum(1)); k = .05 + 1.15*(1 - f)**2.6; return T, c*k[:, None].astype(np.float32), a, n
    if n in FILM: return T, c*FILM[n], a, n
    if n in ('Vitral', 'PlumaDomo'): return T, c, a*(.62 if n == 'Vitral' else .50), n
    return v
_cuadro1 = N_.cuadro
def cuadro(P, *a, **k):
    if P.get('hechizos'): c = P['cam']; g, al = math.radians(c['giro']), math.radians(c['alt']); ojo = np.asarray(c['mira'], float) + c['dist']*np.array([math.sin(g)*math.cos(al), math.sin(al), math.cos(g)*math.cos(al)]); P = dict(P); P['hechizos'] = [(O, [_velo(v, ojo) for v in V_], d) for O, V_, d in P['hechizos']]
    return _cuadro1(P, *a, **k)
RO.cuadro = cuadro
# ------------------------------------------------------------------------------ el amanecer: horizonte de durazno, arriba celeste, y el sol bajo a un lado
SOL = np.array([-.62, .20, -.76]); SOL = SOL/np.linalg.norm(SOL)
def _cielo(d):
    u = d/np.maximum(1e-9, np.linalg.norm(d, axis=-1, keepdims=True)); y = u[..., 1]; hx = lambda c: np.asarray(F.hx(c), np.float32); c = np.zeros(d.shape, np.float32); pas = ((-1, '8a7a8c'), (-.02, 'ffd4a8'), (.08, 'ffc0b4'), (.20, 'c8b4dc'), (.42, '7cacdc'), (1.0, '3c78c0'))
    for (a, k0), (b, k1) in zip(pas[:-1], pas[1:]): q = (y >= a) & (y <= b); t = ((y - a)/(b - a))[..., None]; c = np.where(q[..., None], hx(k0)*(1 - t) + hx(k1)*t, c)
    m = u @ SOL; c = c + hx('ffe0a0')*(np.clip((m - .80)/.20, 0, 1)**3*.55)[..., None]; di = np.clip((m - math.cos(math.radians(3.6)))/(math.cos(math.radians(3.1)) - math.cos(math.radians(3.6))), 0, 1)[..., None]; return (c*(1 - di) + hx('fff6d8')*1.2*di).astype(np.float32)
def _luces(clave=-38, el=38, k=1.0, contra=1.0, cie=.74, bajo=.36):
    L = F.luz; return dict(luces=[L(clave, el, 'fff2e0', 2.55*k, True, espec=.40, deja=.12), L(150, 30, 'ffc890', 1.7*contra, solo=True), L(214, 24, '90b8ff', 1.5*contra, solo=True), L(clave + 100, 14, 'd8e0ff', .8*k, solo=True), L(0, -14, 'ffe4d8', bajo, solo=True, espec=0)], cielo='c4d8fa', cielo_e=cie*1.10, suelo='c8b0a4', suelo_e=.50, borde='ffe8cc', borde_e=.40, refleja='f4f0ff', refleja_e=1.0)
ES.cielo = lambda *a: _cielo; ES.luces = _luces; ES.NIEBLA = ('d8c0c8', 14.0, 84.0, .50)
