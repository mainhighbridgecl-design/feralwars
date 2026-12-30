"""El estudio de la película del Siamés: el del gato negro (negro_pelicula/estudio.py) con sus datos, sus trucos y su lugar, el templo de Siam."""
import os, sys, importlib.util
_A = os.path.dirname(os.path.abspath(__file__)); _H = os.path.dirname(_A); os.environ['NEGRO_DATOS'] = os.environ.get('SIAMES_DATOS', '/tmp/evj'); sys.path[:0] = [_H]
import siames_juego, siames_tonos, siames_trucos; sys.modules.update(negro_trucos=siames_trucos, negro_juego=siames_juego, negro_tonos=siames_tonos)
_s = importlib.util.spec_from_file_location('estudio_negro', _H + '/negro_pelicula/estudio.py'); N_ = importlib.util.module_from_spec(_s); sys.modules['estudio_negro'] = N_; _s.loader.exec_module(N_)
from estudio_negro import *
from estudio_negro import RO, CI, ES, F
if _A in sys.path: sys.path.remove(_A)
sys.path[:0] = [_A]
def _plaza():
    if 'p' not in RO._A: RO._A['p'] = F.abre(F.TMP + '/M/siam.npz')
    return RO._A['p']
RO.plaza = plaza = N_.plaza = _plaza
# ------------------------------------------------------------------------------ la tarde: el sol bajo detrás del templo, cielo de durazno a violeta y luces tibias
import numpy as np, math
SOL = np.array([-.30, .13, -.94]); SOL = SOL/np.linalg.norm(SOL)
def _cielo(d):
    u = d/np.maximum(1e-9, np.linalg.norm(d, axis=-1, keepdims=True)); y = u[..., 1]; hx = lambda c: np.asarray(F.hx(c), np.float32); c = np.zeros(d.shape, np.float32); pas = ((-1, '6a4a5c'), (-.02, 'ffb27a'), (.10, 'ff9c86'), (.26, 'c878ac'), (.52, '7a66c0'), (1.0, '4a4a9c'))
    for (a, k0), (b, k1) in zip(pas[:-1], pas[1:]): q = (y >= a) & (y <= b); t = ((y - a)/(b - a))[..., None]; c = np.where(q[..., None], hx(k0)*(1 - t) + hx(k1)*t, c)
    m = u @ SOL; c = c + hx('ffd08a')*(np.clip((m - .75)/.25, 0, 1)**3*.65)[..., None]; di = np.clip((m - math.cos(math.radians(4.6)))/(math.cos(math.radians(4.1)) - math.cos(math.radians(4.6))), 0, 1)[..., None]; return (c*(1 - di) + hx('fff2c8')*1.25*di).astype(np.float32)
def _luces(clave=-38, el=38, k=1.0, contra=1.0, cie=.74, bajo=.36):
    L = F.luz; return dict(luces=[L(clave, el, 'fff0dc', 2.70*k, True, espec=.45, deja=.10), L(150, 30, 'ffb070', 1.9*contra, solo=True), L(214, 24, 'b088ff', 1.5*contra, solo=True), L(clave + 100, 14, 'ffc8b0', .8*k, solo=True), L(0, -14, 'ffd8c0', bajo, solo=True, espec=0)], cielo='e8c8f0', cielo_e=cie*1.12, suelo='d8a888', suelo_e=.50, borde='ffd8b0', borde_e=.42, refleja='ffe8dc', refleja_e=1.05)
ES.cielo = lambda *a: _cielo; ES.luces = _luces; ES.NIEBLA = ('e8a8a0', 12.0, 74.0, .55)
