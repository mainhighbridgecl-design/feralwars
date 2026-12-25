"""Los guiones del video del porte: el Maine Coon es el más grande de los gatos (los deja en /tmp/peli/e). «porte» cambia el tamaño solo en esa escena (1 = como estaba antes)."""
import json
def g(nombre, **k): json.dump(dict(nombre=nombre, **k), open(f'/tmp/peli/e/{nombre}.json', 'w'), ensure_ascii=False)
PLAZA = dict(lugar=[218, 531], hora=.15, mira=180, semilla=2)
g('gr_pecho', dura=3.8, espera=2.0, ropa='0', cosas=[[0, 'proxima', 60], [0, 'cine', 206, 4, 3.6, 1.22, 38, 0], [.03, 'cine', 188, 3, 3.1, 1.22, 38, 3.6], [.9, 'emo', 'Risa']], **PLAZA)
R = ['gato_siames', 'gato_gato_negro', 'gato_angora', None, 'gato_mau_egipcio', 'gato_esfinge', 'gato_gato_rubio']
FILA = [[0, 'amigo', r, r, 'macho', 'S', (1 if i < 3 else -1)*(1.55 + 1.2*(abs(i - 3) - 1)), 0, 180] for i, r in enumerate(R) if r]
g('gr_fila', dura=4.6, espera=2.5, ropa='S', cosas=[[0, 'proxima', 60]] + FILA + [[0, 'cine', 197, 5, 10.4, 1.15, 36, 0], [.03, 'cine', 176, 3, 8.6, 1.22, 36, 4.4], [1.0, 'emo', 'Orgullo']], **PLAZA)
def paseo(*q): return [[0, 'amigo', n, r, s, 'S', x, z, a] for n, r, s, x, z, a in q]
A = paseo(('Mishi', 'gato_gato_rubio', 'macho', 1.6, -3.2, 170), ('Nube', 'gato_angora', 'hembra', -1.5, -4.4, 190), ('Sombra', 'gato_gato_negro', 'macho', 1.2, -6.6, 180))
for k, t in ((1.0, 'a'), (1.22, 'b')): g('gr_' + t, dura=2.9, espera=2.0, ropa='S', lugar=[218, 540], hora=.15, mira=180, porte=k, semilla=2, cosas=[[0, 'proxima', 60]] + A + [[0, 'juego'], [.7, 've', 180]])
B = paseo(('Mishi', 'gato_gato_rubio', 'macho', 2.2, 3.6, 0), ('Nube', 'gato_angora', 'hembra', -1.9, 5.0, 20), ('Sombra', 'gato_gato_negro', 'macho', 2.6, 7.4, -30))
g('gr_puerta', dura=4.4, espera=2.0, ropa='S', lugar=[218, 561], hora=.15, mira=0, semilla=2, cosas=[[0, 'proxima', 60]] + B + [[0, 'juego'], [.15, 've', 0]])
g('gr_lobo', dura=4.6, espera=2.5, ropa='S', lugar=[543, 275], hora=.33, mira=60, semilla=3, nivel=30, cosas=[[0, 'bicho', 'l', 'lobo_alfa', 1.9, 1.1, {'quieto': 1, 'vida': 9}], [.05, 'trae', 'l', 2.15, 0], [.05, 'encara', 'l'], [.06, 'foco', 'l', .45],
    [0, 'cineR', 74, 5, 8.6, 1.75, 42, 0], [.03, 'cineR', 46, 4, 7.6, 1.75, 42, 4.8], [.9, 'pegando', True]])
