"""Lo que comparten los guiones del boceto del Angora: dónde se guardan los modelos y con qué se saca la foto (foto.py, el de la Maine Coon hembra)."""
import os, sys, tempfile
AQUI = os.path.dirname(os.path.abspath(__file__)); HERR = os.path.dirname(AQUI); sys.path[:0] = [HERR, os.path.join(HERR, 'maine_coon_hembra_boceto')]
import foto as F
TMP = os.path.join(tempfile.gettempdir(), 'angora_boceto'); [os.makedirs(os.path.join(TMP, q), exist_ok=True) for q in 'MS']
M = lambda n: os.path.join(TMP, 'M', n + '.npz'); S = lambda n: os.path.join(TMP, 'S', n + '.png')
# luz de estudio: la principal, cálida; el relleno, celeste. Con un gato blanco la forma sale de esa diferencia
ESTUDIO = dict(luces=[F.luz(-34, 44, 'fff0dc', 1.85, True), F.luz(150, 32, 'ffd9b0', 1.1, solo=True), F.luz(72, 10, 'a9baff', .50, solo=True)], cielo='b9c6f2', cielo_e=.62, suelo='8f86b0', suelo_e=.40, borde='ffffff', borde_e=.20, refleja='f2f6ff', refleja_e=1.0)
ESC = .884                                                    # a la escala del boceto del Maine Coon: él mide 2,31 bloques y el Angora, 2,0
