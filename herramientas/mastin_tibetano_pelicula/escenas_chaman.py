"""Los guiones de las habilidades del Chamán del Mastín tibetano, ya las de verdad (juego3d/habilidades/chaman.gd), en /tmp/peli/e: h_*.json.
«hab» la lanza sin mirar maná, espera ni caras; el blanco lo elige el juego: el enemigo que tenga adelante. Lugares: (al lado, adelante), contando desde él.
    python3 escenas_chaman.py          las del video        python3 escenas_chaman.py mira      además, las de revisar de a varias (x_*.json)"""
import math, sys
from escenas import g, PRADO, SOL, AMIGOS
K = dict(PRADO, clase='chaman', semilla=4, espera=1.4, nubes=.04)
def en(x, z): return round(math.hypot(x, z), 3), round(math.degrees(math.atan2(x, z)), 2)
R = 'raton_ladron'; T = 4.4
RUEDA = [('a', -1.45, .55), ('b', .95, 1.55), ('c', 1.65, -.55), ('d', -.35, -1.75)]
def rueda(d=0): return [(q, R, x, z + T + d, 60) for q, x, z in RUEDA]
CERCA = ([-120, 24, 8.4, .62, 45, 2.75], [-111, 23, 7.9, .62, 45, 2.75])
LEJOS = ([-122, 24, 9.8, .8, 47, 2.9], [-112, 23, 9.2, .8, 47, 2.9])
def toma(n, dura, B, L, cam=CERCA, botones=(), mov=None, amigos=(), paz=True, quietos=True, **k):
    """B: (nombre, qué bicho, al lado, adelante, vida). amigos: (nombre, al lado, adelante, hacia dónde mira). L: (segundo, orden…)."""
    a, b = cam; c = [[0, 'bicho', q, t, 3 + i*.5, 1 + i*.4, {'vida': v}] for i, (q, t, x, z, v) in enumerate(B)]
    if amigos: c += AMIGOS + [[.003, 'amigo_pon', q, *en(x, z), m] for q, x, z, m in amigos] + [[.003, 'amigo_pon', q[2], 18, 180 + 6*i, 0] for i, q in enumerate(AMIGOS) if q[2] not in [w[0] for w in amigos]]
    c += [[0, 'paz', 99]]*bool(paz) + [[0, 'clavados', 99]]*bool(quietos) + [[0, 'lleva', 0, 0], [.001, 'mira', SOL - (a[0] + b[0])/2]] + [[.002 + .0001*i, 'trae', q, *en(x, z)] for i, (q, t, x, z, v) in enumerate(B)]
    c += [[.02, 'cineR', *a[:5], 0, *a[5:]], [.05, 'cineR', *b[:5], mov or dura*.9, *b[5:]]] + [list(x) for x in L]
    g(n, dura=dura, cosas=c, botones=[list(b) for b in botones], **{**K, **k})
def trae(t, L): return [(t + .001*i, 'trae', q, *en(x, z)) for i, (q, x, z) in enumerate(L)]
def otra(t): return [(t, 'guarda_totem')] + trae(t + .02, [(q, x, z + T) for q, x, z in RUEDA])


def mira():
    """De a varias por escena, para revisar cómo se ven."""
    B = rueda()
    toma('x_totems', 17.6, B, [(.5, 'hab', 'totem_de_agua'), (2.9, 'hab', 'totem_de_agua')] + trae(2.2, [('a', -.3, 3.0), ('b', .5, 1.9)]) + otra(4.4) +
         [(4.6, 'hab', 'totem_de_fuego'), (5.6, 'pega'), (6.5, 'pega'), (7.4, 'hab', 'totem_de_fuego')] + trae(7.0, [('a', -.3, 3.0), ('b', .5, 1.9)]) + otra(10.2) +
         [(10.4, 'hab', 'totem_de_tierra'), (12.0, 'hab', 'totem_de_tierra')] + trae(11.6, [('a', -.4, 3.9), ('b', .5, 3.2)]) + otra(13.4) +
         [(13.6, 'hab', 'totem_de_tormenta'), (16.0, 'hab', 'totem_de_tormenta')] + trae(15.6, [('a', -.3, 3.0), ('b', .5, 1.9)]), mov=.1, amigos=[('Bruno', -1.9, 2.2, 20), ('Lola', 2.3, 2.6, -30)])
    mz = [('agua', 'aguila_del_trueno'), ('agua', 'yak_de_tierra'), ('agua', 'zorro_de_fuego'), ('fuego', 'yak_de_tierra'), ('fuego', 'aguila_del_trueno'), ('tormenta', 'yak_de_tierra')]
    for k in (0, 1):
        L = []
        for i, (to, an) in enumerate(mz[3*k:3*k + 3]): t = 4.2*i; L += (otra(t) if i else []) + [(t + .3, 'hab', f'totem_de_{to}'), (t + 1.5, 'hab', an)]
        toma(f'x_mezclas{k + 1}', 12.6, B, L, LEJOS, mov=.1)
    L = []
    for i, (to, an) in enumerate((('agua', 'ballena'), ('fuego', 'zorro_de_fuego'), ('tierra', 'yak_de_tierra'), ('tormenta', 'aguila_del_trueno'))): t = 3.8*i; L += (otra(t) if i else []) + [(t + .2, 'hab', f'totem_de_{to}'), (t + 1.3, 'hab', an)]
    toma('x_gigantes', 15.2, B, L, LEJOS, mov=.1)
    L = []
    for i, an in enumerate(('zorro_de_fuego', 'yak_de_tierra', 'ballena', 'aguila_del_trueno')): t = 2.6*i; L += (otra(t) if i else []) + [(t + .4, 'hab', an)]
    toma('x_animales', 10.6, B, L, LEJOS, mov=.1)
    toma('x_maldiciones', 13.0, [('o', 'oso_nieves', 0, 3.0, 12), ('a', R, -2.4, 4.6, 60), ('b', R, 2.2, 4.9, 60), ('c', R, .4, 6.6, 60)],
         [(.4, 'hab', 'cuervo_en_la_cabeza'), (2.4, 'hab', 'sombra_clavada'), (4.4, 'hab', 'hilo_maldito'), (6.6, 'hab', 'vuelvete_raton'), (9.4, 'hab', 'ojos_de_la_lechuza')], ([-112, 17, 9.6, 1.1, 47, 2.4], [-104, 16, 9.2, 1.1, 47, 2.4]), mov=.1)
    toma('x_definitivas', 9.6, B, [(.2, 'hab', 'totem_de_agua'), (1.4, 'caras', 3), (1.5, 'hab', 'estampida')] + otra(5.2) + [(5.25, 'amigo_ko', 'Bruno', True), (5.8, 'hab', 'gran_espiritu'), (6.9, 'amigo_ko', 'Bruno', False)],
         ([-126, 20, 11.0, 1.5, 49, 2.4], [-116, 18, 10.6, 1.5, 49, 2.4]), mov=.1, amigos=[('Bruno', -2.35, 1.25, 40), ('Lola', 2.45, 1.25, -40)])
    toma('x_pasivas', 9.4, B, trae(.1, [('a', -1.3, 1.0), ('b', 1.2, 1.2), ('c', .1, 2.0)]) + [(.3, 'vida', .02), (.6, 'duele', 1.0), (3.4, 'vida', 1.0), (4.6, 'vida', .3), (5.2, 've', None), (5.3, 'emo', 'Saludo')],
         ([-60, 15, 8.0, 1.0, 47, .4], [-50, 14, 7.6, 1.0, 47, .4]), mov=.1, pasivas=['vuelta_del_otro_lado', 'paso_de_espiritu'])


def atras2():
    """El Gran espíritu y las que faltaba mirar desde ahí."""
    sitio = [('a', -1.9, 4.6), ('b', 1.7, 5.0), ('o', .3, 5.6)]
    L = [(.3, 'hab', 'gran_espiritu'), (3.2, 'hab', 'totem_de_tierra'), (4.2, 'hab', 'yak_de_tierra'), (6.4, 'hab', 'totem_de_tierra'), (8.0, 'hab', 'totem_de_fuego'), (9.0, 'hab', 'zorro_de_fuego'), (10.6, 'hab', 'ballena'), (12.6, 'hab', 'totem_de_fuego')]
    g('x_atras2', dura=14.4, cosas=[[0, 'juego'], [0, 'mira', SOL + 150], [0, 'paz', 99], [0, 'clavados', 99]] + [[0, 'bicho', q, t, 3 + i, 2, {'vida': v}] for i, (q, t, v) in enumerate((('a', R, 60), ('b', R, 60), ('o', 'oso_nieves', 12)))] +
      [list(x) for x in trae(.01, sitio) + L], **dict(K, mira=SOL + 150, cam=-8, espera=3.0))
def desde_atras():
    """Todas las grandes con la cámara de siempre, a tres bloques de la espalda: nada tiene que tapar la pantalla."""
    B = [(q, t, 60 if t == R else 12) for q, t in (('a', R), ('b', R), ('o', 'oso_nieves'))]
    sitio = [('a', -1.9, 4.6), ('b', 1.7, 5.0), ('o', .3, 5.6)]
    L = [(.3, 'hab', 'totem_de_agua'), (1.4, 'caras', 3), (1.5, 'hab', 'estampida'), (4.6, 'guarda_totem')] + trae(4.7, sitio) + [(4.8, 'hab', 'gran_espiritu'), (7.6, 'hab', 'hilo_maldito'), (8.6, 'hab', 'cuervo_en_la_cabeza'), (9.8, 'hab', 'ojos_de_la_lechuza')] + \
        trae(13.0, sitio) + [(13.1, 'hab', 'ballena'), (15.0, 'hab', 'aguila_del_trueno'), (16.6, 'hab', 'zorro_de_fuego'), (18.2, 'hab', 'yak_de_tierra')]
    g('x_atras', dura=20.0, cosas=[[0, 'juego'], [0, 'mira', SOL + 150], [0, 'paz', 99], [0, 'clavados', 99]] + [[0, 'bicho', q, t, 3 + i, 2, {'vida': v}] for i, (q, t, v) in enumerate(B)] + [list(x) for x in trae(.01, sitio) + L],
      **dict(K, mira=SOL + 150, cam=-8, espera=3.0))


ESCONDE = ['PanelChat', 'Bendiciones', 'Caja', 'Aventura', 'Nombre', 'Clase']
def jugando():
    """Con la cámara y los botones de quien juega. «boton»: toca ese botón, con su maná, su espera y sus caras de verdad."""
    base = dict(K, hud=True, incl=-15, dist=5.0, cam=-14, espera=5.0, esconde=ESCONDE, nivel=30, mira=SOL + 150)
    g('h_jugando', dura=13.6, barra=['totem_de_agua', 'zorro_de_fuego', 'yak_de_tierra', 'estampida'], cosas=[[0, 'juego'], [0, 'mira', SOL + 150], [.02, 'pegando', True]] +
      [[0, 'bicho', q, t, 3 + i, 2, {'vida': v}] for i, (q, t, v) in enumerate((('a', R, 60), ('b', R, 60), ('c', R, 60), ('o', 'oso_nieves', 12)))] + [list(x) for x in trae(.01, [('a', -1.9, 5.2), ('b', 1.7, 5.6), ('c', .2, 6.6), ('o', .5, 4.4)])] +
      [[1.2, 'boton', 0], [2.3, 'boton', 1], [4.2, 'boton', 2], [8.6, 'boton', 1], [10.2, 'boton', 3]], **base)
    g('h_malditos', dura=9.0, barra=['cuervo_en_la_cabeza', 'sombra_clavada', 'hilo_maldito', 'ojos_de_la_lechuza'], cosas=[[0, 'juego'], [0, 'mira', SOL + 150], [0, 'caras', 1], [0, 'paz', 1.2]] +
      [[0, 'bicho', q, t, 3 + i, 2, {'vida': v}] for i, (q, t, v) in enumerate((('o', 'oso_nieves', 12), ('a', R, 60), ('b', R, 60)))] + [list(x) for x in trae(.01, [('o', 0, 3.4), ('a', -2.3, 5.4), ('b', 2.2, 5.8)])] +
      [[1.0, 'boton', 0], [2.6, 'boton', 1], [4.0, 'boton', 2], [5.8, 'boton', 3]], **base)


def lista(n, dura, tot, L, cam=CERCA, **k):
    """El tótem ya está plantado cuando empieza: lo planta antes de que se empiece a dibujar."""
    a, b = cam; pone = [[0, 'lleva', 0, 0], [0, 'mira', SOL - (a[0] + b[0])/2]]
    k['antes'] = [[0, 'bicho', q, t, 3 + i*.5, 1 + i*.4, {'vida': v}] for i, (q, t, x, z, v) in enumerate(rueda())] + pone + [[0, 'trae', q, *en(x, z)] for q, t, x, z, v in rueda()] + [[0, 'hab', f'totem_de_{tot}']]
    c = [[0, 'paz', 99], [0, 'clavados', 99]] + [[.001 + .0001*i, 'trae', q, *en(x, z)] for i, (q, t, x, z, v) in enumerate(rueda())] + [[.02, 'cineR', *a[:5], 0, *a[5:]], [.05, 'cineR', *b[:5], dura*.9, *b[5:]]] + [list(x) for x in L]
    g(n, dura=dura, cosas=c, botones=[], **{**K, **k})
OSO = 'oso_nieves'
def video():
    """Una por habilidad, con las de verdad: lo que pasa lo hace el juego, aquí solo se toca el botón."""
    A2 = [('Bruno', -2.35, T - 1.75, 25), ('Lola', 2.55, T - 1.95, -30)]
    toma('h_agua', 5.6, rueda(), [(.03, 'amigo_vida', 'Bruno', .30), (.03, 'amigo_vida', 'Lola', .42), (.6, 'hab', 'totem_de_agua'), (2.25, 'amigo_vida', 'Bruno', .36), (3.25, 'amigo_vida', 'Bruno', .42), (3.7, 'hab', 'totem_de_agua'), (4.35, 'amigo_vida', 'Bruno', .60), (4.35, 'amigo_vida', 'Lola', .60)] +
         trae(3.4, [('a', -.5, 3.2)]), LEJOS, amigos=A2)
    toma('h_fuego', 6.2, rueda(), [(.6, 'hab', 'totem_de_fuego'), (1.9, 'pega'), (2.8, 'pega'), (3.7, 'hab', 'totem_de_fuego')] + trae(3.3, [('a', -.55, 3.4), ('d', .35, 2.2)]), CERCA)
    toma('h_tierra', 5.6, rueda(), [(.6, 'hab', 'totem_de_tierra'), (3.2, 'hab', 'totem_de_tierra')] + trae(2.9, [('a', -.6, 3.9), ('d', .45, 3.3), ('b', -.1, 3.0)]), CERCA)
    toma('h_tormenta', 5.8, rueda(), [(.6, 'hab', 'totem_de_tormenta'), (4.2, 'hab', 'totem_de_tormenta')] + trae(3.9, [('a', -.5, 3.1), ('d', .4, 2.2)]), CERCA)
    for n, tot, an, d in (('corriente', 'agua', 'aguila_del_trueno', 3.6), ('estallido', 'fuego', 'aguila_del_trueno', 3.5), ('iman', 'tierra', 'aguila_del_trueno', 3.5), ('barro', 'agua', 'yak_de_tierra', 3.3), ('lava', 'fuego', 'yak_de_tierra', 3.6), ('vapor', 'agua', 'zorro_de_fuego', 3.4)):
        lista(f'h_{n}', d, tot, [(.35, 'hab', an)], ([-120, 24, 9.0, .75, 46, 2.9], [-111, 23, 8.4, .75, 46, 2.9]))
    lista('h_gigante', 4.0, 'tierra', [(.45, 'hab', 'yak_de_tierra')], ([-124, 17, 11.2, 1.5, 49, 3.2], [-114, 16, 10.8, 1.5, 49, 3.6]))
    B = [('a', R, -1.9, 4.2, 60), ('b', R, .9, 5.4, 60), ('c', R, 1.7, 7.0, 60), ('d', R, -.9, 7.4, 60)]
    toma('h_zorro', 3.4, B, [(.5, 'hab', 'zorro_de_fuego')], ([-116, 17, 9.4, 1.0, 47, 3.7], [-108, 16, 8.9, 1.0, 47, 3.9]))
    toma('h_yak', 3.2, [('a', R, -.45, 3.4, 60), ('b', R, .5, 4.9, 60), ('c', R, -.2, 6.4, 60)], [(.5, 'hab', 'yak_de_tierra')], ([-116, 14, 9.6, 1.1, 47, 3.7], [-108, 13, 9.2, 1.1, 47, 4.1]))
    D = 5.6
    toma('h_ballena', 4.2, [('a', R, -.35, D - .9, 60), ('b', R, -1.3, D + .35, 60), ('c', R, .5, D + .5, 60)], [(.03, 'amigo_vida', 'Bruno', .3), (.03, 'amigo_vida', 'Lola', .4), (.5, 'hab', 'ballena'), (1.72, 'amigo_vida', 'Bruno', .6), (1.72, 'amigo_vida', 'Lola', .7)],
         ([-120, 19, 9.9, 1.05, 47, 3.9], [-111, 18, 9.4, 1.05, 47, 3.9]), amigos=[('Bruno', 2.1, D - .8, -140), ('Lola', .2, D + 2.4, 160)])
    toma('h_aguila', 3.2, [('a', R, -.2, 5.0, 60), ('b', R, 1.1, 5.7, 60), ('c', R, -1.2, 5.9, 60)], [(.5, 'hab', 'aguila_del_trueno')], ([-120, 15, 9.6, 1.5, 48, 3.2], [-111, 14, 9.2, 1.5, 48, 3.2]))
    toma('h_estampida', 5.0, rueda(1.0), [(.05, 'hab', 'totem_de_agua'), (1.1, 'caras', 3), (1.2, 'hab', 'estampida')], ([-128, 20, 11.0, 1.35, 49, 2.6], [-116, 18, 10.6, 1.45, 49, 3.0]))
    toma('h_gran', 5.6, [('a', R, -3.35, 1.75, 60), ('b', R, 3.45, 1.70, 60)], [(.004, 'amigo_ko', 'Bruno', True), (.004, 'amigo_ko', 'Lola', True), (.7, 'hab', 'gran_espiritu'), (1.8, 'amigo_ko', 'Bruno', False), (1.8, 'amigo_ko', 'Lola', False), (1.8, 'amigo_vida', 'Bruno', .4), (1.8, 'amigo_vida', 'Lola', .4)],
         ([-20, 9, 11.0, 2.15, 51, 0], [-4, 8, 10.2, 2.05, 51, 0]), amigos=[('Bruno', -2.35, 1.25, 40), ('Lola', 2.45, 1.25, -40)])
    toma('h_cuervo', 6.4, [('o', OSO, 0, 2.3, 12)], [(.5, 'hab', 'cuervo_en_la_cabeza')], ([-104, 11, 6.9, 1.02, 43, 1.25], [-94, 10, 6.3, 1.05, 43, 1.25]), paz=False)
    toma('h_raton', 5.2, [('o', 'bisonte_blindado', 0, 5.6, 30)], [(.5, 'hab', 'vuelvete_raton'), (2.1, 'cineR', -110, 7, 10.8, 2.25, 49, .75, 2.9), (2.2, 'hab', 'yak_de_tierra')], ([-120, 11, 8.2, 1.15, 45, 3.5], [-114, 10, 7.9, 1.15, 45, 3.5]), mov=1.6)
    toma('h_sombra', 6.2, [('a', R, 0, 3.6, 60)], [(.5, 'hab', 'sombra_clavada'), (1.7, 'clavados', 0), (1.75, 've', SOL + 117 + 180), (3.1, 've'), (3.15, 'encara', 'a')], ([-121, 27, 8.6, .45, 46, 1.4], [-113, 26, 8.2, .45, 46, 1.0]))
    lejos = [('a', R, -.27, T - 1.54, 60), ('b', R, -3.2, T + 1.9, 60), ('c', R, -.05, T + 3.9, 60), ('d', R, 2.6, T + 3.0, 60)]
    toma('h_hilo', 6.0, lejos, [(.5, 'hab', 'hilo_maldito'), (2.4, 'hab', 'totem_de_agua'), (3.6, 'hab', 'aguila_del_trueno')], ([-123, 27, 9.7, .55, 47, 4.2], [-115, 26, 9.3, .55, 47, 4.2]))
    toma('h_ojos', 7.6, [('o', OSO, .3, 3.9, 14), ('a', R, -1.9, 5.0, 60), ('b', R, 2.1, 5.4, 60)], [(.02, 'hab', 'cuervo_en_la_cabeza'), (.9, 'hab', 'sombra_clavada'), (2.0, 'hab', 'hilo_maldito'), (3.3, 'caras', 3), (3.6, 'hab', 'ojos_de_la_lechuza')],
         ([-62, 13, 10.8, 1.72, 50, 1.7], [-54, 12, 10.0, 1.72, 50, 1.7]))
    toma('h_vuelta', 4.8, [('a', R, -1.7, 1.2, 60), ('b', R, 1.6, 1.5, 60), ('c', R, .1, 2.4, 60)], [(.02, 'vida', .02), (.7, 'duele', 1.0)], ([-40, 17, 8.2, .85, 46, 0], [-22, 15, 7.6, .9, 46, 0]), pasivas=['vuelta_del_otro_lado'])
    toma('h_luz', 4.6, [('a', R, -.8, -1.6, 60), ('b', R, .8, -1.8, 60), ('c', R, 0, -2.6, 60)], [(.03, 'vida', .6), (.4, 've', SOL + 58), (1.3, 'vida', .3)], ([-62, 13, 8.6, 1.0, 50, -.6], [-54, 12, 9.4, 1.0, 50, -1.4]), quietos=False, pasivas=['paso_de_espiritu'])


if __name__ == '__main__':
    if 'mira' in sys.argv: mira(); desde_atras(); atras2()
    video(); jugando()
