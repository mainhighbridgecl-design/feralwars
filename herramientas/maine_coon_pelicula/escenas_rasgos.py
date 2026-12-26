"""Los guiones del video de los rasgos nuevos y la peluquería (los deja en /tmp/peli/e). «rg_pantalla» se filma con pantalla.tscn; las demás, con peli.tscn, en el juego entero.
La peluquería está en [249, 504.2] y mira al norte: en sus medidas, x = 249 - x del mundo y z = 504.2 - z del mundo."""
import json
def g(nombre, **k): json.dump(dict(nombre=nombre, **k), open(f'/tmp/peli/e/{nombre}.json', 'w'), ensure_ascii=False)
def cam(t, a, b=None, d=0): return [[t, 'cine', *a, 0]] + ([[round(t + .03, 2), 'cine', *b, d]] if b else [])
def aca(x, z, ox, oz): return round(249 - x - ox, 2), round(504.2 - z - oz, 2)                                    # de las medidas del puesto a las del guion (desde donde empieza el jugador)
NUEVO = [6, 2, 0, 4, 0, 0, 0, 3]                                                                                     # como sale de la peluquería: negro con rayas blancas, ojos celestes y tres trenzas
g('rg_pantalla', dura=16.4, semilla=8, tonos=[3, 1, 1, 1, 0, 0, 0, 0], cosas=[[1.0, 'personalizar'], [2.3, 'pestana', 4], [3.2, 'op', 1], [4.0, 'op', 6], [4.8, 'op', 5], [5.7, 'pestana', 5], [6.6, 'op', 4], [7.4, 'op', 2], [8.3, 'pestana', 6], [9.3, 'op', 3], [10.1, 'op', 0],
  [11.0, 'pestana', 7], [11.9, 'op', 1], [12.8, 'op', 3], [13.6, 'gira', 300, 1.0], [15.2, 'listo']])
# llega caminando desde la plaza; el gato gigante abre un ojo para mirarlo
o = (240.5, 498.5)
g('rg_llega', dura=5.6, espera=5.0, lugar=[240, 498], hora=.305, nubes=.08, ropa='S', mira=80, semilla=3, cosas=[[0, 'proxima', 60], [0, 'puesto', 11.1], [0, 'saluda', False], [3.7, 'saluda', True], [0, 'fija', [-4.4, 2.3, 10.2, .7, 2.35, 0, 44], [-2.3, 2.0, 8.3, .55, 2.2, 0, 43], 5.4], [.02, 'a', *aca(-.6, 3.7, *o)]])
# le habla a Rulo, se arma el look y paga
g('rg_corte', dura=13.4, espera=5.0, lugar=[249, 500], hora=.305, nubes=.08, ropa='S', mira=0, semilla=6, oro=320, muestra=['Aventura'], cosas=[[0, 'proxima', 60], [0, 'puesto', 1.0], [0, 'saluda', False], [9.12, 'sin_hud'], [0, 'fija', [-2.6, 2.3, 8.6, .4, 1.75, 0, 40]], [1.1, 'toca', 'hablar'], [2.5, 'toca', 'op', 6], [3.4, 'toca', 'pestana', 1],
  [4.2, 'toca', 'op', 2], [5.0, 'toca', 'pestana', 3], [5.8, 'toca', 'op', 4], [6.6, 'toca', 'pestana', 7], [7.6, 'toca', 'op', 3], [8.6, 'fija', [.6, 1.65, 8.6, .1, 1.35, 2.5, 38], [.5, 1.55, 7.6, .1, 1.35, 2.5, 38], 4.5], [9.0, 'toca', 'pagar']])
CAMPO = dict(lugar=[543, 275], hora=.27)
g('rg_corre', dura=4.4, espera=1.4, ropa='S', tonos=NUEVO, mira=330, semilla=4, cosas=[[0, 'amigo', 'Fogon', 'gato_maine_coon', 'macho', '0', 1.05, 1.4, 330, False, [3, 1, 1, 1, 5, 2, 0, 2]], [0, 'amigo', 'Azulino', 'gato_maine_coon', 'macho', '0', -1.65, -.35, 330, False, [8, 2, 0, 7, 0, 5, 3, 3]],
  *cam(0, [166, 10, 4.6, 1.1, 44], [142, 10, 4.7, 1.1, 44], 4.2), [.02, 've', 330], [.02, 'amigo_ve', 'Fogon', 330, 3.0], [.02, 'amigo_ve', 'Azulino', 330, 3.0]], **CAMPO)
# los clientes, con todo lo que se puede elegir
o = (249.5, 500.5); A = [('Rayo', [0, 0, 0, 0, 0, 0, 0, 1], -2.25, 3.4, 'Risa'), ('Fogon', [3, 1, 1, 1, 5, 2, 0, 2], 2.2, 3.4, 'Orgullo'), ('Miel', [2, 4, 2, 2, 1, 3, 3, 3], -1.55, 5.0, 'Saludo'), ('Azulino', [8, 2, 0, 7, 2, 5, 3, 1], 1.15, 5.1, 'Baile'), ('Conde', [7, 3, 4, 4, 4, 1, 2, 3], -3.5, 4.7, 'Victoria'), ('Mora', [9, 5, 8, 0, 3, 4, 1, 1], 3.2, 4.8, 'Risa')]
g('rg_grupo', dura=6.2, espera=5.0, lugar=[249, 500], hora=.305, nubes=.08, ropa='0', tonos=NUEVO, mira=180, semilla=5, cosas=[[0, 'proxima', 60], [0, 'puesto', 9.4], [0, 'saluda', False]] + [[0, 'amigo', n, 'gato_maine_coon', 'macho', '0', *aca(x, z, *o), 180 - 7*x, False, t] for n, t, x, z, _ in A]
  + [[0, 'fija', [-1.5, 1.8, 11.4, -.1, 1.95, 1.5, 44], [1.2, 1.9, 10.6, -.1, 2.0, 1.5, 44], 6.0], [.6, 'emo', 'Saludo'], [1.6, 'rulo', 'Saludo']] + [[round(.4 + .3*i, 2), 'amigo_emo', a[0], a[4]] for i, a in enumerate(A)])
