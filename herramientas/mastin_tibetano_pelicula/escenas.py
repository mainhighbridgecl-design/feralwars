"""Escribe los guiones de la película del Mastín tibetano en /tmp/peli/e. Los lee maine_coon_pelicula/peli.gd (el mismo que filmó al Maine Coon). Ver LEEME.md."""
import json, os
os.makedirs('/tmp/peli/e', exist_ok=True)
YO = dict(raza='perro_mastin_tibetano', ropa='S')
NIEVE = dict(lugar=[1250, -616], hora=.17, nubes=.20); CIELO = 268                                                      # la meseta nevada del Espinazo del Titán: de mañana, con la cámara a esos grados, atrás queda el cielo y no el cerro
PRADO = dict(lugar=[2146, 156], hora=.33, nubes=.30); SOL = 112                                                       # al pie de los Picos del Aullido: pasto, para que se vea la nieve. El sol pega bien con la cámara a esos grados
def g(nombre, **k): json.dump({**YO, **dict(nombre=nombre), **k}, open(f'/tmp/peli/e/{nombre}.json', 'w'), ensure_ascii=False)
def cam(t, a, b=None, d=0): return [[t, 'cine', *a, 0]] + ([[t + .03, 'cine', *b, d]] if b else [])
def sesion(nombre, L, bichos, vida=30, **k):
    """Una habilidad detrás de otra, cada una mirando hacia donde la cámara queda con el sol a la espalda. L: (habilidad, cuánto dura, (cámara de, cámara a) contando desde hacia dónde mira él,
    [(bicho, a qué distancia, a cuántos grados)], segundos sin que lo ataquen, segundos sin que se muevan de donde están)."""
    cosas = [[0, 'bicho', b[0], b[1], *b[2:4], {'vida': vida}] for b in bichos]; t = .25; T = {}
    for hab, dur, ca, pone, paz, clavados in L:
        cosas += [[t, 'calma'], [t, 'limpia'], [t, 'paz', paz], [t, 'clavados', clavados], [t, 'lleva', 0, 0], [t + .001, 'mira', SOL - (ca[0][0] + ca[1][0])/2]] + [[t + .002 + .001*i, 'trae', p[0], p[1], p[2]] for i, p in enumerate(pone)]
        cosas += [[t + .02, 'cineR', *ca[0][:5], 0, *ca[0][5:]], [t + .05, 'cineR', *ca[1][:5], dur*.9, *ca[1][5:]], [t + .18, 'hab', hab]]; T[hab] = round(t + .18, 2); t += dur
    g(nombre, dura=round(t + .05, 2), cosas=cosas, **k); return T
atras = lambda g1, g2, d=5.6, a=17, f=46, y=1.05: ([180 + g1, a, d, y, f], [180 + g2, a - 3, d - .5, y, f])
frente = lambda g1, g2, d=5.0, a=8, f=44, y=1.15: ([g1, a, d, y, f], [g2, a, d - .5, y, f])
lado = lambda g1, g2, d=5.6, a=11, f=44, y=1.10, x=0: ([g1, a, d, y, f, x], [g2, a - 2, d - .5, y, f, x])             # g > 0: por el lado de la puerta; g < 0: por el de la maza. x: cuánto se corre la cámara hacia lo que tiene adelante
PUERTA = [('golpe_de_escudo', 1.50, lado(62, 48, 5.2, x=-.3), [('a', 1.75, 0), ('b', 3.6, 60)], 3, 0), ('provocar', 2.10, atras(-38, -20, 6.6, 20), [('a', 3.0, 20), ('b', 3.4, -24), ('c', 4.2, 2)], 1.2, 1.0),
          ('empujon', 1.50, lado(74, 58, 6.0, 14, x=-.6), [('a', 2.0, 12), ('b', 2.3, -24), ('c', 2.6, -4)], 3, 0), ('coraza_de_montana', 2.30, frente(-34, -14, 5.4), [('a', 2.2, 24), ('b', 5.6, -60), ('c', 6, 90)], .7, 0),
          ('bastion', 3.40, ([-46, 13, 7.4, 1.15, 46], [-16, 10, 6.6, 1.15, 46]), [('a', 3.9, 30), ('b', 3.9, -52), ('c', 4.6, 70)], 1.3, .8)]
MAZA = [('mazazo', 1.50, lado(58, 44, 5.2, x=-.3), [('a', 1.8, 0), ('b', 4.4, 70), ('c', 5, -90)], 3, 0), ('temblor', 1.80, atras(-42, -24, 6.8, 24), [('a', 2.2, 10), ('b', 2.5, -50), ('c', 2.4, 120)], 3, 0),
        ('golpe_sismico', 1.70, lado(-100, -80, 7.0, 13, 48, x=1.9), [('a', 2.4, 0), ('b', 4.6, 3), ('c', 3.4, -6)], 3, .4), ('terremoto', 2.20, lado(-52, -34, 7.2, 20, 48), [('a', 2.4, 20), ('b', 3.0, -46), ('c', 2.8, 130)], 3, 0),
        ('avalancha', 1.70, lado(-116, -84, 7.4, 12, 48, x=1.0), [('a', 5.6, 0), ('b', 6.4, 8), ('c', 6.6, -7)], 3, 1.6)]
LEJOS = [('a', 15, 180), ('b', 15, 150)]                        # el oso y la cabra tiran cosas: que no se metan en la foto
AIRE = [('pelaje_de_nieve', 2.60, frente(-24, 2, 5.0), [('a', 2.5, 62), ('b', 15, 180), ('c', 15, 170), ('d', 15, 190)], .7, .3), ('aullido_helado', 2.10, lado(-68, -50, 6.0, 9, x=.9), [('c', 2.6, 10), ('d', 3.0, -20), *LEJOS], 3, 1.6),
        ('bola_de_nieve', 1.60, lado(-88, -70, 6.8, 10, 48, x=2.0), [('c', 4.8, 0), ('d', 5.6, 12), *LEJOS], 3, 1.6), ('alud', 2.60, lado(-134, -116, 8.4, 17, 50, 1.5, 1.7), [('a', 4.8, 4), ('c', 5.6, -12), ('d', 4.1, -12), ('b', 15, 180)], 3, 2.6),
        ('guardian_del_himalaya', 5.6, ([30, 3, 10.2, 2.45, 48], [8, 2, 9.4, 2.35, 48]), [('a', 4.2, 100), ('b', 4.4, -100), ('c', 5.0, 130), ('d', 5.0, -130)], 2.4, 2.2)]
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
    g('m_pelea', dura=7.6, nivel=16, hud=True, incl=-14, dist=5.0, cam=-74, barra=['mazazo', 'terremoto', 'empujon', 'golpe_de_escudo'], semilla=3, espera=5.0, esconde=['PanelChat', 'Bendiciones', 'Caja', 'Aventura', 'Nombre', 'Clase'], mira=292,
      cosas=[[0, 'juego'], [0, 'bicho', 'r1', 'oso_nieves', -3.6, 1.4, {'vida': 1.6}], [0, 'bicho', 'e', 'erizo', -4.4, -1.2, {'vida': 2.5}], [0, 'bicho', 'r2', 'cabra_montes', -5.4, 2.4, {'vida': 1.2}],
      [.35, 'caza', True], [2.5, 'caza', False], [2.5, 'encara'], [2.53, 'hab', 'terremoto'], [1.0, 'giracam', 34, 5.0], [4.75, 'caza', True], [5.6, 'caza', False], [5.6, 'encara'], [5.63, 'hab', 'empujon'], [6.7, 'caza', True]], **PRADO)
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
    for n, L, B, k in (('m_escudo', PUERTA, CHICOS, dict(semilla=4)), ('m_maza', MAZA, CHICOS, dict(semilla=5)), ('m_nieve', AIRE, [('a', 'oso_nieves', 3, 1), ('b', 'cabra_montes', 4, 2), ('c', 'erizo', 5, 3), ('d', 'raton_ladron', 6, 1)], dict(semilla=6))): print(n, sesion(n, L, B, **{**PRADO, **k}))
    lo_demas()
