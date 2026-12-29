"""Escribe los guiones de la película del Mastín tibetano en /tmp/peli/e. Los lee maine_coon_pelicula/peli.gd (el mismo que filmó al Maine Coon). Ver LEEME.md."""
import json, os
os.makedirs('/tmp/peli/e', exist_ok=True)
YO = dict(raza='perro_mastin_tibetano', ropa='S')
NIEVE = dict(lugar=[1250, -616], hora=.17, nubes=.20); CIELO = 268                                                      # la meseta nevada del Espinazo del Titán: de mañana, con la cámara a esos grados, atrás queda el cielo y no el cerro
PRADO = dict(lugar=[2134, 168], hora=.33, nubes=.30); SOL = 112                                                       # al pie de los Picos del Aullido: pasto, para que se vea la nieve. El sol pega bien con la cámara a esos grados
def g(nombre, **k): json.dump({**YO, **dict(nombre=nombre), **k}, open(f'/tmp/peli/e/{nombre}.json', 'w'), ensure_ascii=False)
def cam(t, a, b=None, d=0): return [[t, 'cine', *a, 0]] + ([[t + .03, 'cine', *b, d]] if b else [])
def sesion(nombre, L, bichos, vida=30, amigos=(), **k):
    """Una habilidad detrás de otra, cada una mirando hacia donde la cámara queda con el sol a la espalda. L: (habilidad, cuánto dura, (cámara de, cámara a) contando desde hacia dónde mira él,
    [(bicho, a qué distancia, a cuántos grados)], segundos sin que lo ataquen, segundos sin que se muevan de donde están [, lo que pasa mientras: (segundo desde que la lanza, orden…) [, sus amigos alrededor]])."""
    cosas = [[0, 'bicho', b[0], b[1], *b[2:4], {'vida': vida}] for b in bichos] + list(amigos); t = .25; T = {}
    for hab, dur, ca, pone, paz, clavados, *mas in L:
        cosas += [[t, 'calma'], [t, 'limpia'], [t, 'paz', paz], [t, 'clavados', clavados], [t, 'lleva', 0, 0], [t + .001, 'mira', SOL - (ca[0][0] + ca[1][0])/2]] + [[t + .002 + .001*i, 'trae', p[0], p[1], p[2]] for i, p in enumerate(pone)]
        if len(mas) > 1: cosas += junto(t, *mas[1])
        cosas += [[t + .02, 'cineR', *ca[0][:5], 0, *ca[0][5:]], [t + .05, 'cineR', *ca[1][:5], dur*.9, *ca[1][5:]], [t + .18, 'hab', hab]] + [[t + .18 + x[0], *x[1:]] for x in (mas[0] if mas else [])]; T[hab] = round(t + .18, 2); t += dur
    g(nombre, dura=round(t + .05, 2), cosas=cosas, **k); return T
atras = lambda g1, g2, d=5.6, a=17, f=46, y=1.05: ([180 + g1, a, d, y, f], [180 + g2, a - 3, d - .5, y, f])
frente = lambda g1, g2, d=5.0, a=8, f=44, y=1.15: ([g1, a, d, y, f], [g2, a, d - .5, y, f])
lado = lambda g1, g2, d=5.6, a=11, f=44, y=1.10, x=0: ([g1, a, d, y, f, x], [g2, a - 2, d - .5, y, f, x])             # g > 0: por el lado de la puerta; g < 0: por el de la maza. x: cuánto se corre la cámara hacia lo que tiene adelante
def junto(t, *L): return [[t + .003 + .001*i, 'amigo_pon', *x] for i, x in enumerate(L)]                                 # sus amigos alrededor: (nombre, distancia, a cuántos grados, cuánto se giran)
ESCUDO = [('portazo', 1.60, lado(60, 46, 5.4, x=.2), [('a', 1.75, 0), ('b', 3.6, 60)], 3, 0),
          ('puerta_voladora', 2.30, lado(-128, -114, 6.4, 21, 48, .85, 1.7), [('a', 2.9, 2), ('b', 4.7, -5), ('c', 6.6, 3)], 3, 2.2),
          ('echar_la_tranca', 2.70, frente(-36, -16, 5.4), [('a', 2.0, 16), ('b', 2.2, -28), ('c', 6, 120)], 3, 2.6, [(1.35, 'bloquea', 'a'), (1.95, 'bloquea', 'b')]),
          ('aldabazo', 2.90, frente(-34, -12, 5.6), [('a', 2.1, 12), ('b', 2.3, -30), ('c', 6, 120)], 3, 2.8, [(1.35, 'devuelve', 'a', 60), (2.05, 'devuelve', 'b', 60)]),
          ('cinco_portazos', 2.50, lado(56, 38, 5.8, x=.3), [('a', 1.7, 0), ('b', 4.2, 70), ('c', 5, -100)], 3, 0)]
CRUZ = [('mazazo_en_cruz', 1.60, lado(-46, -32, 5.2, x=.2), [('a', 1.8, 0), ('b', 4.4, 70), ('c', 5, -90)], 3, 0),
        ('luz_del_farol', 2.20, frente(-30, -10, 5.8, 10), [('a', 14, 180), ('b', 14, 170), ('c', 14, 190)], 3, 2, [], [('Bruno', 2.0, -72, 40), ('Lola', 9, 180, 0)]),
        ('pisoton_de_luz', 1.80, atras(-42, -24, 6.8, 26), [('a', 2.0, 10), ('b', 2.3, -60), ('c', 2.2, 120)], 3, 0, [], [('Bruno', 15, 186, 0)]),
        ('gran_cruz', 3.10, ([-34, 22, 8.8, .85, 50], [-20, 30, 10.2, .55, 50]), [('a', 3.6, 0), ('b', 3.6, 90), ('c', 3.8, -90)], 3.1, 3.0),
        ('cae_la_cumbre', 3.00, lado(-128, -116, 7.7, 5, 56, 2.35, 1.9), [('a', 4.8, 0), ('b', 9, 60), ('c', 9, -70)], 3, 2.8)]
DEVOCION = [('provocar', 2.10, atras(-38, -20, 6.6, 20), [('a', 3.0, 20), ('b', 3.4, -24), ('c', 4.2, 2)], 1.2, 1.0, [], [('Bruno', 13, 180, 0), ('Lola', 13, 170, 0), ('Tomi', 13, 190, 0)]),
            ('cordada', 3.40, frente(-22, 4, 7.4, 14, 46), [('a', 14, 180), ('b', 14, 170), ('c', 14, 190)], 3.4, 3.4, [(2.0, 'tiron', 'Bruno'), (2.55, 'tiron', 'Lola')], [('Bruno', 2.7, -84, 20), ('Lola', 2.8, 96, -20), ('Tomi', 2.9, 158, 0)]),
            ('refugio', 3.20, ([-52, 14, 7.8, 1.15, 46], [-18, 10, 7.0, 1.15, 46]), [('a', 6.6, 14), ('b', 7.0, -16), ('c', 14, 170)], 3.2, 3.2, [(1.5, 'bloquea', 'a', True), (2.05, 'bloquea', 'b', True)], [('Bruno', 1.7, 158, 0), ('Lola', 1.9, -140, 0), ('Tomi', 2.7, 178, 0)]),
            ('sacrificio', 4.10, ([-22, 11, 5.6, 1.15, 44], [0, 10, 5.2, 1.15, 44]), [('a', 1.7, 0), ('b', 6.0, 80), ('c', 6.5, -110)], 4.1, 4.1, [(1.30, 'cineR', -54, 10, 5.6, 1.12, 44, 0, .3), (1.33, 'cineR', -36, 9, 5.0, 1.12, 44, 2.6, .3), (1.45, 'encara', 'a'), (1.50, 'pegando', True), (3.85, 'pegando', False)], [('Bruno', 13, 180, 0), ('Lola', 13, 170, 0), ('Tomi', 13, 190, 0)]),
            ('canto_de_la_montana', 7.10, ([-46, 9, 8.4, 1.45, 46], [-14, 7, 7.2, 1.45, 46]), [('a', 3.4, 40), ('b', 3.8, 64), ('c', 4.3, 24)], 7.1, 7.1, [], [('Bruno', 2.4, -118, 30), ('Lola', 2.4, 122, -30), ('Tomi', 3.4, 172, 0)])]
AMIGOS = [[0, 'amigo', n, r, x, 'E', dx, -12, 0] for n, r, x, dx in (('Bruno', 'perro_beagle', 'macho', -2), ('Lola', 'perro_golden_retriever', 'hembra', 0), ('Tomi', 'perro_husky_siberiano', 'macho', 2))]
def escena(nombre, L, **k):
    """Lo que siente y lo que hace solo, una cosa detrás de otra. L: (qué, cuánto dura, cámara al empezar, cámara al terminar), con la cámara contada desde hacia dónde mira él."""
    c = []; t = 0.0
    for q, dur, a, b in L: c += [[t, 'calma'], [t, 'cineR', *a, 0], [t + .03, 'cineR', *b, dur - .1]] + ([[t + .06, 'emo', q]] if q else []); t += dur
    g(nombre, dura=round(t, 2), cosas=c, **{**P, **k}); return t
P = dict(NIEVE, mira=CIELO, semilla=2, espera=2.0)
def lo_demas():
    # ---- quién es: primero los ojos, después entero, y posa con la pata en la maza
    g('m_titulo', dura=5.4, cosas=[[0, 'proxima', 60], [0, 'cineR', 4, 1, 2.0, 1.86, 34, 0], [.9, 'cineR', 14, 4, 4.5, 1.22, 40, 2.6], [2.35, 'emo', 'Orgullo']], **P)
    g('m_corre', dura=5.4, cosas=[[0, 'lleva', 4, 5], [0, 'cine', SOL + 14, 7, 5.6, 1.15, 42, 0], [0, 've', 206], [.05, 'cine', SOL - 10, 7, 5.6, 1.30, 42, 2.2], [1.15, 'salta'], [2.35, 've', SOL + 176], [2.5, 'cine', SOL - 6, 10, 4.9, 1.15, 42, 2.0], [4.15, 've']], **{**PRADO, 'mira': 206, 'espera': 1.0, 'semilla': 2})
    g('m_golpes', dura=3.7, semilla=3, cosas=[[0, 'bicho', 'r', 'raton_ladron', 1.6, .9, {'vida': 30}], [0, 'bicho', 's', 'erizo', 1.6, 2, {'vida': 30}], [0, 'paz', 9], [0, 'clavados', 9], [.02, 'trae', 'r', 1.85, 4], [.02, 'trae', 's', 2.0, -30], [.03, 'encara', 'r'], [.04, 'cineR', -66, 9, 5.6, 1.15, 42, 0], [.08, 'cineR', -46, 7, 4.9, 1.18, 42, 3.4], [.30, 'pegando', True]], **{**PRADO, 'mira': SOL + 56, 'espera': 2.5})
    g('m_pelea', dura=7.6, nivel=16, hud=True, incl=-14, dist=5.0, cam=-74, barra=['mazazo_en_cruz', 'pisoton_de_luz', 'puerta_voladora', 'portazo'], semilla=3, espera=5.0, esconde=['PanelChat', 'Bendiciones', 'Caja', 'Aventura', 'Nombre', 'Clase'], mira=292,
      cosas=[[0, 'juego'], [0, 'bicho', 'r1', 'oso_nieves', -3.6, 1.4, {'vida': 1.6}], [0, 'bicho', 'e', 'erizo', -4.4, -1.2, {'vida': 2.5}], [0, 'bicho', 'r2', 'cabra_montes', -5.4, 2.4, {'vida': 1.2}],
      [.35, 'caza', True], [2.5, 'caza', False], [2.5, 'encara'], [2.53, 'hab', 'pisoton_de_luz'], [1.0, 'giracam', 34, 5.0], [4.75, 'caza', True], [5.6, 'caza', False], [5.6, 'encara'], [5.63, 'hab', 'puerta_voladora'], [6.7, 'caza', True]], **PRADO)
    # ---- lo que siente
    escena('m_emo1', [('Sorpresa', 1.80, [-6, 5, 4.0, 1.15, 38], [4, 4, 3.6, 1.10, 38]), ('Enojo', 2.40, [-20, 5, 3.9, 1.15, 38], [-10, 4, 3.4, 1.25, 38]), ('Risa', 2.50, [10, 5, 3.9, 1.10, 38], [4, 4, 3.4, 1.15, 38]), ('Tristeza', 3.70, [-10, 5, 3.9, 1.05, 38], [-4, 4, 3.3, 1.05, 38])])
    c = [[0, 'amigo', 'Nube', 'perro_mastin_tibetano', 'macho', 'E', -.81, 5.74, 172], [0, 'cine', CIELO + 10, 7, 6.0, 1.10, 40, 0], [.03, 'cine', CIELO - 4, 6, 5.4, 1.12, 40, 3.6], [.02, 'foco', 'Nube', .5], [.05, 'amigo_ve', 'Nube', 172, 2.6], [1.42, 'amigo_ve', 'Nube'], [1.43, 'amigo_mira', 'Nube', 166],
      [4.0, 'cine', CIELO - 10, 6, 4.8, 1.15, 38, 0], [4.03, 'cine', CIELO + 2, 5, 4.3, 1.18, 38, 3.4], [4.05, 'emo', 'Carino'], [4.45, 'amigo_emo', 'Nube', 'Carino']]
    g('m_emo2', dura=7.6, cosas=c, **{**P, 'mira': 352})
    escena('m_baile', [('Baile', 4.2, [-10, 7, 5.0, 1.10, 38], [6, 6, 4.5, 1.12, 38])])
    # ---- cuando nadie lo apura
    escena('m_ocio1', [('Se_sacude', 3.3, [-16, 6, 4.4, 1.05, 38], [-6, 5, 4.0, 1.08, 38]), ('Hueso', 5.3, [6, 5, 4.1, 1.15, 38], [-6, 5, 3.6, 1.20, 38])])
    escena('m_ocio2', [('Mirilla', 5.4, [-16, 5, 4.4, .92, 38], [8, 5, 3.8, .84, 38]), ('Se_rasca', 3.1, [-8, 5, 4.0, 1.12, 38], [-2, 5, 3.6, 1.16, 38])])
    c = [[.05, 'quieto', 34.5], [0, 'cineR', 8, 7, 4.9, .92, 38, 0], [.03, 'cineR', 4, 7, 4.5, .84, 38, 2.2], [2.5, 'cineR', 14, 8, 4.3, .74, 38, 0], [2.53, 'cineR', 2, 7, 3.7, .68, 38, 5.0], [2.4, 'quieto', 91.0]]
    g('m_duerme', dura=8.4, cosas=c, **{**P, 'hora': .085, 'nubes': .12})
    # ---- lo que lleva puesto, y montado
    g('m_ropa', dura=7.0, ropa='N', cosas=[[0, 'proxima', 60], [0, 'ropa', 'N'], [0, 'cineR', -44, 7, 5.1, 1.10, 40, 0], [.03, 'cineR', 18, 6, 4.6, 1.10, 40, 6.6], [1.4, 'ropa', 'S'], [2.8, 'ropa', 'E'], [4.2, 'ropa', 'L'], [5.6, 'ropa', '0']], **P)
    g('m_monta', dura=3.6, ropa='E', antes=[[0, 'monta', 'lobo']], cosas=[[0, 'cine', SOL + 24, 7, 6.6, 1.55, 42, 0], [.03, 'cine', SOL - 30, 9, 6.0, 1.50, 42, 3.4], [0, 've', 206]], **{**PRADO, 'mira': 206, 'espera': 1.0, 'semilla': 2})
if __name__ == '__main__':
    CHICOS = [('a', 'erizo', 3, 1), ('b', 'raton_ladron', 4, 2), ('c', 'raton_ladron', 2, 3)]
    HERIDO = [[0, 'amigo_vida', 'Bruno', .25]]
    for n, L, am, k in (('m_escudo', ESCUDO, [], dict(semilla=4)), ('m_cruz', CRUZ, AMIGOS[:2] + HERIDO, dict(semilla=5)), ('m_devocion', DEVOCION, AMIGOS, dict(semilla=6))): print(n, sesion(n, L, CHICOS, amigos=am, **{**PRADO, **k}))
    lo_demas()
