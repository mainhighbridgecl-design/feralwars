"""Los guiones de las habilidades del Chamán nuevo que faltaba mostrar (previa_chaman_b.gd), en /tmp/peli/e: q_*.json. Una habilidad por escena, con el botón que toca.
Lugares: (al lado, adelante), contando desde él. Las pasivas no llevan botón: funcionan solas."""
from escenas import g, SOL, AMIGOS
from escenas_previa import K, en, T, RUEDA, planta
R = 'raton_ladron'
def toma(n, dura, B, L, cam, botones=(), mov=None, amigos=(), paz=True, quietos=True, **k):
    """B: (nombre, qué bicho, al lado, adelante, vida). amigos: (nombre, al lado, adelante, hacia dónde mira)."""
    a, b = cam; c = [[0, 'bicho', q, t, 3 + i*.5, 1 + i*.4, {'vida': v}] for i, (q, t, x, z, v) in enumerate(B)]
    if amigos: c += AMIGOS + [[.003, 'amigo_pon', q, *en(x, z), m] for q, x, z, m in amigos] + [[.003, 'amigo_pon', q[2], 18, 180 + 6*i, 0] for i, q in enumerate(AMIGOS) if q[2] not in [w[0] for w in amigos]]
    c += [[0, 'paz', 99]]*bool(paz) + [[0, 'clavados', 99]]*bool(quietos) + [[0, 'lleva', 0, 0], [.001, 'mira', SOL - (a[0] + b[0])/2]] + [[.002 + .0001*i, 'trae', q, *en(x, z)] for i, (q, t, x, z, v) in enumerate(B)]
    c += [[.010, 'previa', 'guarda'], [.011, 'previa', 'limpio'], [.012, 'previa', 'pelea', 99], [.013, 'previa', 'espera'], [.02, 'cineR', *a[:5], 0, *a[5:]], [.05, 'cineR', *b[:5], mov or dura*.9, *b[5:]]] + [list(x) for x in L]
    g(n, dura=dura, cosas=c, botones=[list(b) for b in botones], **{**K, **k})
OSO = (1.66, .02)                                                                                                # la coronilla del Oso forzudo: a qué altura, y cuánto más adelante que el hueso
def todo():
    toma('q_tormenta', 6.6, [(q, R, x, z + T, 60) for q, (x, z) in zip('abcd', RUEDA)], planta(.7, 'rayo') + [(1.75, 'previa', 'truenos', .42, 5), (4.35, 'gesto', 'torrente'), (4.47, 'previa', 'vuelve', False, 'aturdido')],
         ([-120, 18, 8.9, 1.12, 46, 2.75], [-111, 17, 8.4, 1.12, 46, 2.75]), [(.65, 0), (4.30, 0)])
    toma('q_gran', 6.7, [('a', R, -3.35, 1.75, 60), ('b', R, 3.45, 1.70, 60)], [(.004, 'amigo_ko', 'Bruno', True), (.004, 'amigo_ko', 'Lola', True), (1.0, 'hab', 'gran_espiritu'), (2.12, 'amigo_ko', 'Bruno', False), (2.12, 'amigo_ko', 'Lola', False), (2.45, 'previa', 'protege', 4.6),
         (2.5, 'previa', 'contra', 'a', 'Bruno'), (2.5, 'previa', 'contra', 'b', 'Lola'), (3.95, 'previa', 'nocae', 'a', 'Bruno'), (4.75, 'previa', 'nocae', 'b', 'Lola'), (5.6, 'previa', 'nocae', 'a', 'Bruno')],
         ([-20, 9, 11.0, 2.15, 51, 0], [-4, 8, 10.2, 2.05, 51, 0]), [(.95, 0)], amigos=[('Bruno', -2.35, 1.25, 40), ('Lola', 2.45, 1.25, -40)], paz=False)
    D = 5.7                                                                                                      # la ballena cae ahí; los amigos, detrás de los ratones, para que se vean todos
    toma('q_ballena', 4.7, [('a', R, -.33, D - 1.23, 60), ('b', R, -1.32, D + .28, 60), ('c', R, -1.38, D - .80, 60)], [(.02, 'previa', 'lugar', D), (.03, 'amigo_vida', 'Bruno', .3), (.03, 'amigo_vida', 'Lola', .3), (.9, 'gesto', 'espiritu_del_rio'), (1.05, 'previa', 'ballena', 'totem'), (2.10, 'previa', 'cura', 4.4)],
         ([-120, 19, 9.9, 1.05, 47, 3.9], [-111, 18, 9.4, 1.05, 47, 3.9]), [(.85, 0)], amigos=[('Bruno', 1.97, D - .82, -140), ('Lola', .14, D + 2.16, 160)])
    toma('q_cuervo', 6.8, [('a', 'oso_nieves', 0, 2.15, 9)], [(.9, 'gesto', 'semilla_de_vida'), (1.10, 'previa', 'cuervo', 'a', *OSO, .85), (3.0, 'previa', 'ataca', 'a', '-10'), (5.0, 'previa', 'ataca', 'a', '-10')],
         ([-104, 11, 6.9, 1.02, 43, 1.25], [-94, 10, 6.3, 1.05, 43, 1.25]), [(.85, 0)], paz=False)
    toma('q_raton', 6.3, [('a', 'bisonte_blindado', 0, 6.0, 30)], [(.02, 'previa', 'lugar', 6.0), (.9, 'gesto', 'semilla_de_vida'), (1.10, 'previa', 'raton', 'a', 1.5), (3.5, 'gesto', 'espiritu_del_rio'), (3.65, 'previa', 'yak'), (3.30, 'cineR', -110, 7, 10.8, 2.25, 49, .75, 2.9), (3.97, 'previa', 'patea', 'a')],
         ([-120, 11, 8.2, 1.15, 45, 3.5], [-112, 10, 7.7, 1.15, 45, 3.5]), [(.85, 0), (3.45, 1)], mov=3.2)
    toma('q_sombra', 6.4, [('a', R, 0, 3.7, 60)], [(.9, 'gesto', 'semilla_de_vida'), (1.05, 'previa', 'clava', 'a', -150, 5.6), (2.35, 'previa', 'huye', 'a', -12, 1.9), (4.40, 'previa', 'huye', 'a', 14, 2.1)],
         ([-121, 27, 7.6, .45, 45, 2.7], [-113, 26, 7.1, .45, 45, 2.7]), [(.85, 0)])
    toma('q_lechuza', 6.1, [('o', 'oso_nieves', .86, 4.04, 9), ('a', R, -.97, 3.04, 60), ('b', R, .75, 5.88, 60)], [(.02, 'previa', 'cuervo', 'o', *OSO, .01), (.02, 'previa', 'clava', 'o', -84, 6.6), (.03, 'previa', 'hilo', 3.85), (2.35, 'gesto', 'circulo_ancestral'), (2.55, 'previa', 'lechuza', [['a', 1], ['b', 1], ['o', 3]])],
         ([-68, 13, 10.6, 1.72, 50, 1.7], [-60, 12, 9.8, 1.72, 50, 1.7]), [(2.30, 0)])                             # el oso se asusta y suelta su montaña en el primer segundo y medio: se corta
    toma('q_mas', 6.8, [('a', 'oso_nieves', 0, 2.9, 9), ('b', R, -2.3, 4.2, 60), ('c', R, 1.9, 4.9, 60)], [(.02, 'previa', 'cuervo', 'a', *OSO, .01), (2.0, 'previa', 'pica', 'a', '-10', 1.0), (2.75, 'gesto', 'semilla_de_vida'), (2.9, 'previa', 'clava', 'a', -125, 4.0), (3.85, 'previa', 'pica', 'a', '-20', 1.35), (4.45, 'gesto', 'semilla_de_vida'), (4.6, 'previa', 'hilo', 2.4), (5.55, 'previa', 'pica', 'a', '-30', 1.8)],
         ([-108, 17, 8.2, 1.0, 45, 1.9], [-99, 16, 7.5, 1.0, 45, 1.9]))
    toma('q_vuelve', 5.8, [('a', R, -1.7, 1.2, 60), ('b', R, 1.6, 1.5, 60), ('c', R, .1, 2.4, 60)], [(.02, 'vida', .05), (.55, 'ko'), (2.15, 'previa', 'alma', 1.75), (3.90, 'levanta')], ([-40, 17, 8.2, .85, 46, 0], [-22, 15, 7.6, .9, 46, 0]))
    toma('q_luz', 5.1, [('a', R, -.8, -1.8, 60), ('b', R, .8, -2.0, 60), ('c', R, 0, -2.9, 60)], [(.02, 'vida', .10), (.05, 'previa', 'persigue', 3.3), (.35, 've', None), (1.75, 'previa', 'luz', 2.6, 1.9)], ([-62, 13, 8.6, 1.0, 50, -.6], [-54, 12, 9.4, 1.0, 50, -1.4]), quietos=False)
if __name__ == '__main__':
    todo()
    import json                                                                                                    # «ve» va con los grados del mundo: hacia donde él mira
    p = '/tmp/peli/e/q_luz.json'; d = json.load(open(p)); m = next(x[2] for x in d['cosas'] if x[1] == 'mira')
    for x in d['cosas']:
        if x[1] == 've': x[2] = m
    json.dump(d, open(p, 'w'), ensure_ascii=False)
