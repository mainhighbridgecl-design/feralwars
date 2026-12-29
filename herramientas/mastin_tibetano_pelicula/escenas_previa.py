"""Los guiones para mostrar cómo se jugaría el Chamán nuevo (previa_chaman.gd), en /tmp/peli/e: p_*.json. Un paso a la vez, siempre desde el mismo lado, con los botones que toca.
«botones»: [segundo, cuál]; los dibuja monta_previa.py."""
import math
from escenas import g, PRADO, SOL
K = dict(PRADO, clase='chaman', semilla=4, espera=1.4, nubes=.04, previa=True)                              # previa: con las habilidades de antes, que es de donde salen estos gestos
def en(x, z): return round(math.hypot(x, z), 3), round(math.degrees(math.atan2(x, z)), 2)                     # de (al lado, adelante) a (distancia, grados)
T = 4.4                                                                                                          # a cuántos pasos planta el tótem
RUEDA = [(-1.45, .55), (.95, 1.55), (1.65, -.55), (-.35, -1.75)]                                               # dónde están los cuatro ratones, contando desde el tótem
CERCA = ([-120, 24, 8.4, .62, 45, 2.75], [-111, 23, 7.9, .62, 45, 2.75])
def toma(n, dura, L, cam=CERCA, rueda=RUEDA, botones=(), mov=None, **k):
    a, b = cam; c = [[0, 'bicho', q, 'raton_ladron', 3 + i*.5, 1 + i*.4, {'vida': 60}] for i, q in enumerate('abcd')]
    c += [[0, 'paz', 99], [0, 'clavados', 99], [0, 'lleva', 0, 0], [.001, 'mira', SOL - (a[0] + b[0])/2]] + [[.002 + .001*i, 'trae', q, *en(x, z + T)] for i, (q, (x, z)) in enumerate(zip('abcd', rueda))]
    c += [[.010, 'previa', 'guarda'], [.012, 'previa', 'pelea', 99], [.02, 'cineR', *a[:5], 0, *a[5:]], [.05, 'cineR', *b[:5], mov or dura*.9, *b[5:]]] + [list(x) for x in L]
    g(n, dura=dura, cosas=c, botones=[list(b) for b in botones], **{**K, **k})
def planta(t, e): return [(t, 'gesto', 'totem_de_vida'), (t + .16, 'previa', 'planta', e, T)]
def aguila(t, r): return [(t, 'gesto', 'bosque_vivo'), (t + .34, 'previa', 'aguila', 'totem', r)]
def todo():
    toma('p_uno', 9.4, planta(1.1, 'agua') + aguila(4.7, 'corriente'), botones=[(1.05, 0), (4.65, 1)])
    toma('p_dos', 6.2, planta(.7, 'fuego') + aguila(2.5, 'estallido'), botones=[(.65, 0), (2.45, 1)])
    toma('p_tres', 6.2, planta(.7, 'tierra') + aguila(2.5, 'iman'), botones=[(.65, 0), (2.45, 1)])
    toma('p_def', 5.4, [(.05, 'previa', 'planta', 'tierra', T), (1.2, 'gesto', 'gran_espiritu'), (1.5, 'previa', 'estampida')], cam=([-128, 24, 10.8, 1.35, 48, 2.2], [-116, 21, 10.4, 1.45, 48, 2.6]), botones=[(1.1, 2)])
    toma('p_vuelve', 5.2, [(.05, 'previa', 'planta', 'tierra', T), (1.5, 'gesto', 'torrente'), (1.62, 'previa', 'vuelve', True)], botones=[(1.45, 0)])
    toma('p_barro', 3.9, [(.05, 'previa', 'planta', 'agua', T), (.8, 'gesto', 'espiritu_del_rio'), (.95, 'previa', 'yak', '', 'barro')], botones=[(.75, 1)])
    toma('p_lava', 3.9, [(.05, 'previa', 'planta', 'fuego', T), (.8, 'gesto', 'espiritu_del_rio'), (.95, 'previa', 'yak', '', 'lava')], botones=[(.75, 1)])
    toma('p_vapor', 3.9, [(.05, 'previa', 'planta', 'agua', T), (.8, 'gesto', 'espiritu_del_rio'), (.95, 'previa', 'zorro', '', 'vapor')], botones=[(.75, 1)])
    lejos = [(-.27, -1.54), (-3.45, 2.17), (-.05, 4.48), (2.69, 3.75)]                                       # solo el primero queda adentro del círculo; los otros tres, bien afuera y a la vista
    toma('p_hilo', 7.6, [(.05, 'previa', 'planta', 'agua', T), (1.3, 'gesto', 'semilla_de_vida'), (1.52, 'previa', 'hilo', 5.6)] + aguila(3.3, 'corriente'), rueda=lejos, cam=([-123, 27, 9.7, .55, 47, 4.2], [-115, 26, 9.3, .55, 47, 4.2]), botones=[(1.25, 0), (3.25, 1)])
    # todo junto, con los cuatro botones que caben en la barra: tótem de agua, águila, tótem de tierra y la definitiva
    L = planta(.55, 'agua') + aguila(1.9, 'corriente') + [(4.2, 'gesto', 'circulo_ancestral'), (4.35, 'previa', 'cambia', 'tierra')] + aguila(5.2, 'iman') + [(7.4, 'gesto', 'torrente'), (7.52, 'previa', 'vuelve', True), (8.3, 'cineR', -117, 21, 9.4, 1.25, 48, .9, 1.9), (8.9, 'gesto', 'gran_espiritu'), (9.2, 'previa', 'estampida')]
    toma('p_pelea', 12.2, L, cam=([-122, 24, 8.2, .62, 45, 2.75], [-111, 23, 7.7, .62, 45, 2.75]), mov=7.8, rueda=[(-1.7, .6), (1.2, 1.7), (2.0, -.7), (-.5, -1.8)], botones=[(.5, 0), (1.85, 1), (4.15, 2), (5.15, 1), (7.35, 2), (8.85, 3)])
    toma('p_caras', 1.2, [(.05, 'previa', 'planta', 'agua', 1.9), (.8, 'cineR', 14, 2, 2.5, 1.55, 40, 0)], rueda=[(-1.4, 9), (1.4, 9), (2.4, 9), (-2.4, 9)])
if __name__ == '__main__': todo()
