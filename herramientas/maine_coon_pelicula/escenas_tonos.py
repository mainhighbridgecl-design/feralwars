"""Los guiones del video de los colores del Maine Coon (los deja en /tmp/peli/e). «tn_pantalla» se filma con pantalla.tscn (la pantalla de verdad, con un dedo que toca); las demás, con peli.tscn."""
import json
def g(nombre, **k): json.dump(dict(nombre=nombre, **k), open(f'/tmp/peli/e/{nombre}.json', 'w'), ensure_ascii=False)
def cam(t, a, b=None, d=0): return [[t, 'cine', *a, 0]] + ([[round(t + .03, 2), 'cine', *b, d]] if b else [])
PLAZA = dict(lugar=[218, 531], hora=.15, mira=180, semilla=2)
SUYO = [7, 1, 3, 8]                                                       # el que se arma en la pantalla: blanco con parches negros y un ojo de cada color
# de uno a otro, sin cortar
V = [[1, 4, 4, 2], [3, 1, 1, 1], [8, 2, 0, 7], [5, 1, 5, 1], [11, 2, 0, 5], [6, 2, 6, 2], [10, 10, 1, 0], SUYO]
g('tn_titulo', dura=5.0, espera=2.0, ropa='0', cosas=[[0, 'proxima', 60], *cam(0, [140, 7, 3.9, 1.10, 40], [212, 4, 3.2, 1.20, 40], 4.8)] + [[round(.75 + .44*i, 2), 'tonos', *v] for i, v in enumerate(V)], **PLAZA)
L = [[1.0, 'personalizar'], [2.5, 'azar', 141], [3.2, 'azar', 170], [3.9, 'azar', 143], [4.9, 'op', 5], [5.6, 'op', 3], [6.3, 'op', 7], [7.2, 'pestana', 1], [8.0, 'op', 7], [8.7, 'op', 8], [9.4, 'op', 1],
     [10.3, 'pestana', 2], [11.2, 'op', 1], [12.0, 'op', 5], [12.8, 'op', 3], [13.5, 'gira', 330, 1.0], [15.1, 'pestana', 3], [16.0, 'op', 2], [16.7, 'op', 5], [17.4, 'op', 8], [18.7, 'pestana', 0], [19.7, 'listo']]
g('tn_pantalla', dura=21.2, semilla=8, cosas=L)
# nueve gatos, un modelo de rayas cada uno, en corrillo
A = [('Rayo', [0, 0, 0, 0], -1.45, .55, 160, 'Risa'), ('Tigre', [3, 1, 1, 1], 1.45, .55, 200, 'Orgullo'), ('Miel', [2, 4, 2, 2], -2.85, 1.35, 145, 'Baile'), ('Conde', [1, 4, 4, 4], 2.85, 1.35, 215, 'Saludo'), ('Bandido', [5, 1, 5, 1], -.78, 1.95, 170, 'Saludo'),
     ('Noche', [6, 2, 6, 2], .78, 1.95, 190, 'Carino'), ('Humo', [7, 3, 7, 5], -2.1, 2.75, 155, 'Victoria'), ('Mora', [9, 5, 8, 0], 2.1, 2.75, 205, 'Risa')]
g('tn_grupo', dura=5.4, espera=2.5, ropa='0', tonos=SUYO, cosas=[[0, 'proxima', 60]] + [[0, 'amigo', n, 'gato_maine_coon', 'macho', '0', x, z, m, False, t] for n, t, x, z, m, _ in A]
  + cam(0, [203, 9, 6.6, 1.25, 40], [166, 7, 5.6, 1.25, 40], 5.2) + [[.5, 'emo', 'Saludo']] + [[round(.35 + .28*i, 2), 'amigo_emo', a[0], a[5]] for i, a in enumerate(A)], **PLAZA)
# jugando: de espaldas, con dos amigos al lado y el sol detrás de la cámara
CAMPO = dict(lugar=[543, 275], hora=.27)
g('tn_corre', dura=3.8, espera=1.4, ropa='0', tonos=SUYO, mira=330, semilla=4, cosas=[[0, 'amigo', 'Bandido', 'gato_maine_coon', 'macho', '0', 1.05, 1.4, 330, False, [5, 1, 5, 1]], [0, 'amigo', 'Azulino', 'gato_maine_coon', 'macho', '0', -1.65, -.35, 330, False, [8, 2, 0, 7]],
  *cam(0, [160, 11, 4.9, 1.0, 44], [140, 12, 5.0, 1.05, 44], 3.7), [.02, 've', 330], [.02, 'amigo_ve', 'Bandido', 330, 3.0], [.02, 'amigo_ve', 'Azulino', 330, 3.0]], **CAMPO)
# vestidos y peleando juntos: ellos de espaldas y el lobo de frente
g('tn_pelea', dura=5.0, espera=2.5, ropa='S', tonos=SUYO, mira=240, semilla=3, nivel=30, cosas=[[0, 'bicho', 'l', 'lobo_alfa', -1.9, -1.1, {'quieto': 1, 'vida': 9}], [.02, 'trae', 'l', 2.15, 0], [.03, 'encara', 'l'], [.04, 'foco', 'l', .4],
  [0, 'amigo', 'Bandido', 'gato_maine_coon', 'macho', 'E', -.35, -2.35, 310, False, [5, 1, 5, 1]], [0, 'amigo', 'Fogon', 'gato_maine_coon', 'macho', 'L', -2.2, 1.0, 170, False, [3, 1, 1, 1]],
  [0, 'cineR', 206, 13, 6.6, 1.5, 44, 0], [.05, 'cineR', 168, 11, 6.2, 1.5, 44, 4.9], [.5, 'pegando', True], [.6, 'amigo_pega', 'Bandido'], [.85, 'amigo_pega', 'Fogon'], [1.5, 'amigo_pega', 'Bandido'], [1.8, 'amigo_pega', 'Fogon'], [2.4, 'amigo_pega', 'Bandido'], [2.6, 'amigo_pega', 'Fogon'],
  [2.8, 'pegando', False], [2.85, 'encara', 'l'], [2.9, 'hab', 'corte_del_rey'], [3.5, 'amigo_pega', 'Bandido'], [3.6, 'amigo_pega', 'Fogon'], [4.4, 'amigo_pega', 'Bandido'], [4.5, 'amigo_pega', 'Fogon']], **CAMPO)
