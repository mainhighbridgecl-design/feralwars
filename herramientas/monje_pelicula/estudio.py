"""El estudio de la película del monje: el del gato negro (negro_pelicula/estudio.py) con sus datos, sus trucos y su lugar, el patio del templo."""
import os, sys, importlib.util
_A = os.path.dirname(os.path.abspath(__file__)); _H = os.path.dirname(_A); os.environ['NEGRO_DATOS'] = os.environ.get('MONJE_DATOS', '/tmp/evj'); sys.path[:0] = [_H]
import monje_juego, monje_trucos; sys.modules['negro_trucos'] = monje_trucos
_s = importlib.util.spec_from_file_location('estudio_negro', _H + '/negro_pelicula/estudio.py'); N_ = importlib.util.module_from_spec(_s); sys.modules['estudio_negro'] = N_; _s.loader.exec_module(N_)
from estudio_negro import *
from estudio_negro import RO, CI, ES, F
if _A in sys.path: sys.path.remove(_A)
sys.path[:0] = [_A]
def _plaza():
    if 'p' not in RO._A: RO._A['p'] = F.abre(F.TMP + '/M/templo.npz')
    return RO._A['p']
RO.plaza = plaza = N_.plaza = _plaza
