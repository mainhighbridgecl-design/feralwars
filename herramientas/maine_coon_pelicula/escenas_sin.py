"""Los guiones del video del Maine Coon sin nada puesto (los deja en /tmp/peli/e). Ropa: una letra por parte (casco, armadura, pantalones, zapatos, arma); 0 = nada, S = superior."""
import json
def g(nombre, **k): json.dump(dict(nombre=nombre, **k), open(f'/tmp/peli/e/{nombre}.json', 'w'), ensure_ascii=False)
def cam(t, a, b=None, d=0): return [[t, 'cine', *a, 0]] + ([[round(t + .03, 2), 'cine', *b, d]] if b else [])
P = dict(lugar=[214, 522], hora=.15, mira=180); C = dict(lugar=[543, 275], hora=.33)
g('sin_titulo', dura=4.4, espera=2.0, ropa='0', cosas=[[0, 'proxima', 60], [0, 'cine', 20, 14, 4.2, .95, 40, 0], [.03, 'cine', 204, 4, 2.9, 1.02, 40, 3.6]], **P)
g('sin_corre', dura=3.8, ropa='0', mira=180, cosas=[[0, 'cine', 335, 6, 3.3, .85, 42, 0], [0, 've', 150], [.1, 'cine', 300, 9, 3.6, .9, 42, 1.9], [1.8, 've', 60], [2.0, 'cine', 28, 7, 3.2, .95, 42, 1.6], [2.9, 've']], **C)
g('sin_garras', dura=3.6, ropa='0', mira=60, semilla=3, espera=2.0, cosas=[[0, 'bicho', 'r1', 'raton_ladron', 1.5, .9, {'vida': 6, 'quieto': 1}], [0, 'cineR', 62, 7, 3.7, .9, 42, 0], [.03, 'cineR', 40, 5, 3.3, .95, 42, 3.4], [.05, 'trae', 'r1', 1.35, 0], [.1, 'encara', 'r1'], [.2, 'pegando', True]], **C)
E = cam(0, [204, 4, 2.9, 1.05, 38], [198, 4, 2.6, 1.10, 38], 2.6) + [[.02, 'emo', 'Se_lame']] + cam(2.7, [208, 6, 3.1, 1.02, 38], [202, 4, 2.8, 1.05, 38], 1.9) + [[2.72, 'emo', 'Risa']] + cam(4.7, [204, 6, 3.4, .75, 38], [198, 5, 3.0, .68, 38], 2.4) + [[4.72, 'quieto', 34.5]]
g('sin_emo', dura=7.2, espera=2.0, ropa='0', semilla=2, cosas=E, **P)
E = [[0, 'proxima', 60]] + cam(0, [150, 7, 3.7, 1.0, 40], [214, 6, 3.3, 1.0, 40], 6.6) + [[1.2, 'ropa', '0000S'], [2.3, 'ropa', '000SS'], [3.4, 'ropa', '00SSS'], [4.5, 'ropa', '0SSSS'], [5.6, 'ropa', 'S']]
g('sin_viste', dura=7.2, espera=2.0, ropa='0', semilla=2, cosas=E, **P)
