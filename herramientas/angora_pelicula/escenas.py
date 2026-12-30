"""Escribe los guiones de la película del Angora en /tmp/peli/e. Los lee maine_coon_pelicula/peli.gd (el mismo que filmó a los demás). Ver LEEME.md."""
import json, os
os.makedirs('/tmp/peli/e', exist_ok=True)
YO = dict(raza='gato_angora', ropa='S')
PRADO = dict(lugar=[2134, 168], hora=.33, nubes=.30); SOL = 112                                                        # al pie de los Picos del Aullido: pasto. El sol pega bien con la cámara a esos grados
def g(nombre, **k): json.dump({**YO, **dict(nombre=nombre), **k}, open(f'/tmp/peli/e/{nombre}.json', 'w'), ensure_ascii=False)
CARGA = dict(luz_curativa=.8, oracion=1.5, bola_de_fuego=.6, muro_de_llamas=.6, columna_de_fuego=1.0, meteoro=1.5, lanza_de_hielo=.6, prision_de_hielo=1.0, ventisca=1.5, descarga=.6, campo_estatico=1.0, tormenta_electrica=1.5, disparo_cargado=1.6)      # lo que de verdad demora cada uno
def sesion(nombre, L, bichos, vida=30, amigos=(), **k):
    """Una habilidad detrás de otra, cada una mirando hacia donde la cámara queda con el sol a la espalda. L: (habilidad, cuánto dura desde que sale, (cámara de, cámara a) contando desde hacia
    dónde mira él, [(bicho, a qué distancia, a cuántos grados)] [, lo que pasa mientras: (segundo desde que sale, orden…) [, sus amigos alrededor]])."""
    cosas = [[0, 'bicho', b[0], b[1], *b[2:4], {'vida': vida}] for b in bichos] + list(amigos); t = .25; T = {}
    for hab, dur, ca, pone, *mas in L:
        ca_ = CARGA.get(hab, 0); dur += ca_; cam = (ca[0][0] + ca[1][0])/2; tras = lambda i: (26, cam - 8 + 5*i)      # los que no salen en esta toma esperan detrás de la cámara
        cosas += [[t, 'calma'], [t, 'limpia'], [t, 'paz', dur + .1], [t, 'clavados', dur + .1], [t, 'lleva', 0, 0], [t + .001, 'mira', SOL - cam]] + [[t + .002 + .001*i, 'trae', p[0], *(p[1:3] if p[1] < 12 else tras(i))] for i, p in enumerate(pone)]
        if amigos: cosas += [[t + .005 + .001*i, 'amigo_pon', x[0], *(x[1:3] if x[1] < 12 else tras(i)), x[3]] for i, x in enumerate(mas[1] if len(mas) > 1 else NADIE)]
        cosas += [[t + .02, 'cineR', *ca[0][:5], 0, *ca[0][5:]], [t + .05, 'cineR', *ca[1][:5], dur*.9, *ca[1][5:]]] + ([[t + .16, 'tensa', hab], [t + .18 + ca_, 'suelta']] if hab == 'disparo_cargado' else ([[t + .16, 'carga', hab, ca_]] if ca_ else []) + [[t + .18 + ca_, 'hab', hab]]) + [[max(t + .006, t + .18 + ca_ + x[0]), *x[1:]] for x in (mas[0] if mas else [])]; T[hab] = round(t + .18, 2); t += dur
    g(nombre, dura=round(t + .05, 2), cosas=cosas, **k); return T
frente = lambda g1, g2, d=5.0, a=8, f=44, y=1.15: ([g1, a, d, y, f], [g2, a, d - .5, y, f])
lado = lambda g1, g2, d=5.6, a=11, f=44, y=1.10, x=0: ([g1, a, d, y, f, x], [g2, a - 2, d - .5, y, f, x])             # g > 0: por su izquierda; g < 0: por el lado del arma. x: cuánto se corre la cámara hacia lo que tiene adelante
LEJOS = [('a', 14, 180), ('b', 14, 170), ('c', 14, 190)]; UNO = lambda d, an=0: [('a', d, an), ('b', 12, 170), ('c', 12, 190)]
SALTAN = [('a', 2.8, 6), ('b', 4.2, 26), ('c', 5.2, -4)]                                                              # para lo que salta de uno en uno: que se vean los tres
TRES = lambda d: [('a', d, 0), ('b', d + .2, -28), ('c', d + .5, 26)]
NADIE = [('Bruno', 14, 180, 0), ('Tomi', 14, 170, 0)]
SANA = [('luz_curativa', 1.9, lado(-70, -56, 6.0, 8, 42, 1.15, 1.1), LEJOS, [(-.9, 'amigo_vida', 'Bruno', .35), (.25, 'amigo_vida', 'Bruno', .85)], [('Bruno', 2.7, 0, 180), ('Tomi', 14, 180, 0)]),
        ('circulo_de_luz', 2.7, ([-40, 20, 7.6, .9, 46], [-20, 24, 7.0, .8, 46]), LEJOS, [], [('Bruno', 2.2, 82, -30), ('Tomi', 2.2, -92, 30)]),
        ('bendicion', 2.3, ([-26, 9, 6.6, 1.35, 46], [-8, 12, 6.2, 1.30, 46]), LEJOS, [], [('Bruno', 2.3, 90, -20), ('Tomi', 2.3, -90, 20)]),
        ('oracion', 2.6, ([-62, 8, 7.0, 1.35, 46, 1.2], [-48, 7, 7.4, 1.55, 48, 1.2]), LEJOS, [(-1.4, 'amigo_vida', 'Bruno', .2), (.35, 'amigo_vida', 'Bruno', 1.0)], [('Bruno', 3.0, 0, 180), ('Tomi', 14, 180, 0)]),
        ('renacer', 3.0, ([-58, 10, 7.0, 1.10, 46, 1.1], [-40, 8, 6.6, 1.25, 46, 1.2]), LEJOS, [(.03, 'amigo_ko', 'Pelusa', False)], [('Pelusa', 2.7, 0, 180), *NADIE])]
PROTEGE = [('escudo_de_luz', 1.9, frente(-34, -14, 5.4, 8, 42), LEJOS),
           ('purificar', 2.0, lado(-66, -52, 6.2, 9, 44, 1.10, 1.0), LEJOS, [], [('Bruno', 2.7, 0, 180), ('Tomi', 14, 180, 0)]),
           ('luz_cegadora', 1.9, lado(-54, -40, 7.0, 13, 46, 1.15, .6), TRES(2.3)),
           ('barrera_sagrada', 2.1, frente(-30, -6, 5.6, 8, 42), LEJOS),
           ('santuario', 3.4, ([-46, 12, 9.4, 1.55, 50], [-22, 9, 8.6, 1.60, 50]), LEJOS, [], [('Bruno', 2.4, 84, -40), ('Tomi', 2.5, -84, 40)])]
CASTIGA = [('rayo_sagrado', 1.5, lado(-60, -48, 6.8, 9, 44, 1.00, 2.0), UNO(4.0)),
           ('martillo_de_luz', 2.2, lado(-62, -46, 7.0, 11, 46, 1.30, 1.2), [('a', 2.0, 0), ('b', 2.9, -34), ('c', 3.0, 34)]),
           ('chispas_santas', 1.8, lado(-58, -46, 7.0, 11, 46, 1.05, 1.9), SALTAN),
           ('estrella_fugaz', 2.6, lado(-60, -46, 8.4, 8, 50, 1.80, 1.8), TRES(4.0)),
           ('juicio', 3.4, ([-56, 9, 9.6, 1.90, 52, 1.6], [-40, 8, 10.4, 2.30, 54, 1.6]), TRES(3.8))]
FUEGO = [('bola_de_fuego', 1.5, lado(-62, -50, 7.0, 9, 46, 1.00, 2.3), TRES(4.2)),
         ('muro_de_llamas', 2.2, lado(-56, -40, 7.4, 14, 46, 1.0, 1.4), TRES(3.0)),
         ('dardo_de_fuego', 1.3, lado(-56, -46, 6.4, 9, 44, 1.00, 1.8), UNO(3.7)),
         ('columna_de_fuego', 2.2, lado(-60, -46, 8.4, 9, 48, 1.60, 1.8), TRES(4.4)),
         ('meteoro', 3.6, ([-58, 12, 10.6, 1.8, 52, 1.8], [-44, 11, 10.0, 1.7, 52, 1.8]), TRES(4.4))]
HIELO = [('lanza_de_hielo', 1.6, lado(-64, -52, 7.0, 9, 46, 1.05, 2.1), [('a', 3.4, 0), ('b', 4.8, 1), ('c', 6.2, -1)]),
         ('nova_helada', 1.9, ([-46, 20, 7.6, .95, 46], [-28, 22, 7.2, .90, 46]), [('a', 2.3, 0), ('b', 2.4, 120), ('c', 2.4, -120)]),
         ('fragmentos_de_hielo', 1.5, lado(-56, -44, 6.6, 12, 46, 1.0, 1.4), TRES(2.8)),
         ('prision_de_hielo', 2.0, lado(-60, -46, 6.8, 9, 46, 1.10, 1.5), UNO(3.6)),
         ('ventisca', 3.4, ([-56, 14, 10.2, 1.5, 52, 1.8], [-42, 12, 9.6, 1.4, 52, 1.8]), TRES(4.2))]
RAYO = [('chispa', 1.4, lado(-58, -46, 7.0, 11, 46, 1.05, 1.9), SALTAN),
        ('teletransporte', 1.6, lado(-90, -84, 9.0, 9, 48, 1.10, 3.0), LEJOS),
        ('descarga', 1.9, lado(-62, -50, 7.0, 9, 46, 1.00, 2.1), UNO(3.7)),
        ('campo_estatico', 3.2, ([-58, 11, 10.0, 1.9, 52, 1.8], [-44, 10, 9.6, 1.8, 52, 1.8]), TRES(4.2)),
        ('tormenta_electrica', 3.0, ([-46, 11, 10.0, 1.9, 52, .6], [-30, 10, 9.4, 1.8, 52, .6]), [('a', 3.6, 0), ('b', 4.0, -48), ('c', 4.0, 46)])]
PUNTERIA = [('disparo_cargado', 1.7, lado(-62, -52, 6.6, 8, 44, 1.10, 1.8), [('a', 4.0, 0), ('b', 5.6, 2), ('c', 7.2, -1)]),
            ('flecha_perforante', 1.3, lado(-62, -50, 8.0, 9, 46, 1.05, 2.6), [('a', 3.4, 0), ('b', 4.8, 1), ('c', 6.2, -1)]),
            ('tiro_rapido', 1.1, lado(-60, -50, 6.8, 9, 44, 1.05, 1.9), UNO(3.7)),
            ('flecha_explosiva', 1.7, lado(-60, -48, 8.4, 10, 46, 1.05, 2.1), TRES(4.2)),
            ('ojo_del_halcon', 1.9, ([-26, 3, 5.0, 1.55, 46], [-8, 2, 5.4, 1.75, 48]), LEJOS)]
LLUVIA = [('flecha_multiple', 1.4, lado(-56, -44, 8.0, 13, 46, .95, 1.7), TRES(3.4)),
          ('salto_atras', 1.7, lado(-88, -82, 7.8, 9, 46, 1.20, .4), UNO(2.0)),
          ('disparo_de_retirada', 1.4, lado(-56, -44, 6.6, 12, 46, 1.0, 1.4), TRES(2.8)),
          ('tormenta_de_flechas', 2.7, ([-58, 12, 9.4, 1.7, 50, 1.8], [-44, 11, 9.0, 1.6, 50, 1.8]), TRES(4.4)),
          ('lluvia_de_flechas', 2.8, ([-58, 13, 9.8, 1.7, 52, 1.8], [-42, 12, 9.4, 1.6, 52, 1.8]), TRES(4.4))]
BOSQUE = [('flecha_de_enredadera', 2.0, lado(-60, -48, 6.8, 10, 46, 1.05, 1.7), UNO(4.2)),
          ('trampa_de_espinas', 2.6, lado(-54, -40, 6.0, 13, 44, .85, 1.0), UNO(4.6), [(1.0, 'trae', 'a', 1.9, 0)]),
          ('flecha_de_savia', 2.0, lado(-66, -54, 6.8, 7, 46, 1.35, 1.2), LEJOS, [], [('Bruno', 3.0, 0, 180), ('Tomi', 14, 180, 0)]),
          ('enjambre_de_escarabajos', 2.6, lado(-56, -42, 7.4, 12, 48, 1.1, 1.6), TRES(3.8)),
          ('halcon_companero', 3.2, ([-50, 5, 8.0, 1.75, 50, 1.2], [-36, 5, 7.4, 1.55, 50, 1.2]), UNO(4.0))]
AMIGOS = lambda a, b: [[0, 'amigo', 'Bruno', *a, -2, -12, 0, False, []], [0, 'amigo', 'Tomi', *b, 2, -12, 0, False, []]]
A1, A2, A3 = AMIGOS(('gato_maine_coon', 'macho', 'S'), ('gato_siames', 'macho', 'S')) + [[0, 'amigo', 'Pelusa', 'gato_mau_egipcio', 'macho', 'S', 0, -12, 0, False, []], [.01, 'amigo_ko', 'Pelusa', True]], AMIGOS(('gato_gato_rubio', 'macho', 'S'), ('gato_maine_coon', 'hembra', 'S')), AMIGOS(('gato_gato_negro', 'macho', 'S'), ('gato_esfinge', 'macho', 'S'))
CHICOS = [('a', 'raton_ladron', 3, 1), ('b', 'raton_ladron', 4, 2), ('c', 'raton_ladron', 2, 3)]
SESIONES = (('a_sana', SANA, A1, {}), ('a_protege', PROTEGE, A2, dict(hembras=True)), ('a_castiga', CASTIGA, [], {}), ('a_fuego', FUEGO, [], dict(clase='mago')), ('a_hielo', HIELO, [], dict(clase='mago')), ('a_rayo', RAYO, [], dict(clase='mago')),
            ('a_punteria', PUNTERIA, [], dict(clase='arquero')), ('a_lluvia', LLUVIA, [], dict(clase='arquero')), ('a_bosque', BOSQUE, A3, dict(clase='arquero')))
def escena(nombre, L, **k):
    """Lo que siente y lo que hace solo, una cosa detrás de otra. L: (qué, cuánto dura, cámara al empezar, cámara al terminar), con la cámara contada desde hacia dónde mira él."""
    c = []; t = 0.0
    for q, dur, a, b in L: c += [[t, 'calma'], [t, 'proxima', 60], [t, 'cineR', *a, 0], [t + .03, 'cineR', *b, dur - .1]] + ([[t + .06, 'emo', q]] if q else []); t += dur
    g(nombre, dura=round(t, 2), cosas=c, **{**P, **k}); return t
P = dict(PRADO, mira=SOL, semilla=2, espera=2.0)
def lo_demas():
    g('a_titulo', dura=4.8, cosas=[[0, 'proxima', 60], [0, 'cineR', 7, 1, 2.1, 1.80, 34, 0], [.8, 'cineR', 14, 4, 5.0, 1.20, 40, 2.6], [2.0, 'emo', 'Saludo']], **P)
    for cl, n in (('', 'a_clerigo'), ('mago', 'a_mago'), ('arquero', 'a_arquero')):                                    # la portada de cada clase: la vuelta entera, y sus tres golpes
        g(n, dura=4.6, cosas=[[0, 'proxima', 60], [0, 'bicho', 'a', 'raton_ladron', 3, 1, {'vida': 30}], [0, 'paz', 9], [0, 'clavados', 9], [.001, 'mira', SOL + 20], [.002, 'trae', 'a', 26, 0], [1.98, 'trae', 'a', 1.9 if not cl else 3.6, 0], [0, 'cineR', 26, 5, 4.6, 1.15, 40, 0], [.03, 'cineR', -30, 6, 4.8, 1.15, 42, 1.9],
          [2.0, 'cineR', -58, 9, 5.8 if not cl else 6.4, 1.10, 42, .5, .7 if not cl else 1.4], [2.55, 'cineR', -46, 9, 5.6 if not cl else 6.2, 1.10, 42, 2.0, .7 if not cl else 1.4], [2.1, 'pega'], [2.92, 'pega'], [3.74, 'pega']], **{**P, **(dict(clase=cl) if cl else {})})
    g('a_corre', dura=5.4, cosas=[[0, 'lleva', 4, 5], [0, 'cine', SOL + 14, 7, 6.4, 1.10, 44, 0], [0, 've', 206], [.05, 'cine', SOL - 10, 7, 6.8, 1.08, 46, 2.2], [1.15, 'salta'], [2.35, 've', SOL - 6], [2.5, 'cine', SOL - 6, 10, 5.2, 1.15, 42, 2.0], [4.15, 've']], **{**PRADO, 'mira': 206, 'espera': 1.0, 'semilla': 2})
    escena('a_emo1', [('Risa', 2.6, [-10, 5, 4.2, 1.15, 38], [-4, 4, 3.7, 1.20, 38]), ('Enojo', 2.8, [12, 5, 4.2, 1.15, 38], [4, 4, 3.7, 1.20, 38]), ('Tristeza', 3.6, [-10, 5, 4.6, 1.35, 40], [-4, 4, 4.2, 1.35, 40]), ('Sorpresa', 1.9, [8, 5, 4.6, 1.30, 40], [2, 4, 4.2, 1.30, 40])])
    escena('a_emo2', [('Carino', 3.7, [24, 6, 4.2, 1.10, 38], [6, 5, 3.6, 1.15, 38]), ('Orgullo', 3.1, [-18, 3, 5.0, 1.35, 42], [-4, 2, 4.6, 1.40, 42]), ('Baile', 4.8, [-10, 7, 5.4, 1.10, 40], [8, 6, 4.9, 1.12, 40])])
    escena('a_pluma', [('Pluma', 7.2, [-14, 4, 4.8, 1.40, 40], [6, 4, 3.8, 1.38, 38])])
    escena('a_reza', [('Reza', 5.8, [-22, 5, 3.9, 1.45, 38], [2, 4, 3.3, 1.50, 38])])
    escena('a_pez', [('Pez_m', 6.9, [-4, 4, 4.6, 1.45, 40], [18, 4, 4.0, 1.45, 40])], clase='mago')
    escena('a_halcon', [('Halcon_a', 7.0, [26, 3, 4.6, 1.50, 42], [4, 4, 4.0, 1.50, 42])], clase='arquero')
    escena('a_lame', [('Se_lame', 4.0, [10, 5, 3.9, 1.25, 38], [0, 5, 3.4, 1.30, 38]), ('Se_estira', 3.6, [-16, 5, 4.8, 1.25, 40], [-4, 5, 4.4, 1.25, 40])])
    c = [[.05, 'quieto', 34.5], [0, 'cineR', 10, 7, 5.2, .90, 38, 0], [.03, 'cineR', 6, 7, 4.8, .82, 38, 2.2], [2.5, 'cineR', 24, 9, 4.8, .80, 38, 0], [2.53, 'cineR', 8, 8, 4.3, .86, 38, 5.0], [2.4, 'quieto', 91.0]]
    g('a_duerme', dura=8.4, cosas=c, **P)
    for cl, n in (('', 'a_ropa'), ('mago', 'a_ropa_m'), ('arquero', 'a_ropa_a')):
        g(n, dura=5.6, cosas=[[0, 'proxima', 60], [0, 'ropa', '0'], [0, 'cineR', -46, 7, 4.9, 1.22, 40, 0], [.03, 'cineR', 30, 6, 4.6, 1.22, 40, 5.4], [1.1, 'ropa', 'N'], [2.2, 'ropa', 'S'], [3.3, 'ropa', 'E'], [4.4, 'ropa', 'L']], **{**P, 'ropa': '0', **(dict(clase=cl) if cl else {})})
    g('a_monta', dura=3.4, ropa='E', antes=[[0, 'monta', 'lobo']], cosas=[[0, 'lleva', 4, 5], [0, 'cine', SOL + 4, 7, 6.8, 1.55, 42, 0], [.03, 'cine', SOL + 52, 8, 6.2, 1.55, 42, 3.2], [0, 've', 206]], **{**PRADO, 'mira': 206, 'espera': 1.0, 'semilla': 2})
    for cl, n, barra, usa in (('', 'a_pelea', ['chispas_santas', 'martillo_de_luz', 'rayo_sagrado', 'juicio'], ('martillo_de_luz', 'juicio')), ):      # con la cámara y los botones del juego
        g(n, dura=7.0, nivel=20, hud=True, incl=-19, dist=5.3, cam=-34, barra=barra, semilla=3, espera=5.0, esconde=['PanelChat', 'Bendiciones', 'Caja', 'Aventura', 'Nombre', 'Clase'], mira=292,
          cosas=[[0, 'juego'], [0, 'bicho', 'r1', 'cabra_montes', -4.4, 2.6, {'vida': 1.8}], [0, 'bicho', 'e', 'erizo', -5.0, -.6, {'vida': 2.5}], [0, 'bicho', 'r2', 'raton_ladron', -6.2, 1.2, {'vida': 2.2}],
          [0, 'clavados', 1.9], [.10, 'pegando', True], [2.0, 'pegando', False], [2.0, 'encara'], [2.03, 'hab', usa[0]], [1.0, 'giracam', -58, 5.0], [3.5, 'pegando', True], [4.4, 'pegando', False], [4.4, 'encara'], [4.43, 'hab', usa[1]], [6.2, 'pegando', True]], **{**PRADO, **(dict(clase=cl) if cl else {})})
if __name__ == '__main__':
    for n, L, am, k in SESIONES: print(n, sesion(n, L, CHICOS, amigos=am, **{**PRADO, 'semilla': 4, **k}))
    lo_demas()
