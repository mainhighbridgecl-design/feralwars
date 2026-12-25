"""Los guiones del video del Maine Coon sin armadura (los deja en /tmp/peli/e). Ropa: una letra por parte (casco, armadura, pantalones, zapatos, arma); 0 = nada, S = superior."""
import json
def g(nombre, **k): json.dump(dict(nombre=nombre, **k), open(f'/tmp/peli/e/{nombre}.json', 'w'), ensure_ascii=False)
def cam(t, a, b=None, d=0): return [[t, 'cine', *a, 0]] + ([[round(t + .03, 2), 'cine', *b, d]] if b else [])
P = dict(lugar=[214, 522], hora=.15, mira=180); C = dict(lugar=[543, 275], hora=.33)
g('sin_titulo', dura=4.8, espera=2.0, ropa='0000S', cosas=[[0, 'cine', 20, 15, 4.4, 1.0, 40, 0], [.03, 'cine', 206, 4, 2.95, 1.08, 40, 3.7], [2.7, 'emo', 'Orgullo']], **P)
g('sin_corre', dura=4.4, ropa='0000S', mira=180, cosas=[[0, 'cine', 335, 5, 3.3, .85, 42, 0], [0, 've', 150], [.1, 'cine', 300, 8, 3.6, .9, 42, 2.0], [2.1, 've', 60], [2.3, 'cine', 28, 7, 3.2, .95, 42, 1.7], [3.4, 've']], **C)
g('sin_pelea', dura=6.4, ropa='0000S', mira=60, nivel=16, hud=True, incl=-12, dist=3.5, cam=-26, barra=['corte_del_rey', 'torbellino_de_acero', 'rugido', 'salto_aplastante'], semilla=3, espera=5.0, esconde=['PanelChat', 'Bendiciones', 'Caja', 'Aventura', 'Nombre', 'Clase'],
  cosas=[[0, 'juego'], [0, 'bicho', 'r1', 'raton_ladron', 3.2, .5, {'vida': 1.6}], [0, 'bicho', 'e', 'erizo', 4.4, 2.6, {'vida': .55}], [0, 'bicho', 'r2', 'raton_ladron', 5.0, .4, {'vida': 1.6}], [.35, 'caza', True], [2.5, 'caza', False], [2.5, 'encara'], [2.53, 'hab', 'torbellino_de_acero'], [1.0, 'giracam', 52, 5.0], [4.5, 'caza', True]], **C)
g('sin_garras', dura=3.6, ropa='0', mira=60, semilla=3, espera=2.0, cosas=[[0, 'bicho', 'r1', 'raton_ladron', 1.5, .9, {'vida': 6, 'quieto': 1}], [0, 'cineR', 62, 7, 3.7, .9, 42, 0], [.03, 'cineR', 40, 5, 3.3, .95, 42, 3.4], [.05, 'trae', 'r1', 1.35, 0], [.1, 'encara', 'r1'], [.2, 'pegando', True]], **C)
E = cam(0, [202, 8, 3.5, .85, 38], [212, 7, 3.0, .86, 38], 4.2) + [[.02, 'emo', 'Ovillo']] + cam(4.4, [208, 6, 3.1, 1.02, 38], [202, 4, 2.8, 1.05, 38], 2.1) + [[4.42, 'emo', 'Risa']] + cam(6.6, [204, 6, 3.4, .75, 38], [198, 5, 3.0, .68, 38], 2.6) + [[6.62, 'quieto', 34.5]]
g('sin_emo', dura=9.4, espera=2.0, ropa='0000S', semilla=2, cosas=E, **P)
E = cam(0, [140, 7, 3.9, 1.0, 40], [214, 6, 3.4, 1.0, 40], 5.8) + [[1.3, 'ropa', '000SS'], [2.5, 'ropa', '00SSS'], [3.7, 'ropa', '0SSSS'], [4.9, 'ropa', 'S']]
g('sin_viste', dura=6.6, espera=2.0, ropa='0000S', semilla=2, cosas=E, **P)
