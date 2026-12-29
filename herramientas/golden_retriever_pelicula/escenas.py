"""Escribe los guiones de la película del Golden Retriever en /tmp/peli/e. Los lee maine_coon_pelicula/peli.gd (el mismo que filmó al Maine Coon). Ver LEEME.md."""
import json, os
os.makedirs('/tmp/peli/e', exist_ok=True)
YO = dict(raza='perro_golden_retriever', ropa='S')
PRADO = dict(lugar=[2134, 168], hora=.33, nubes=.30); SOL = 112                                                        # al pie de los Picos del Aullido: pasto. El sol pega bien con la cámara a esos grados
def g(nombre, **k): json.dump({**YO, **dict(nombre=nombre), **k}, open(f'/tmp/peli/e/{nombre}.json', 'w'), ensure_ascii=False)
def sesion(nombre, L, bichos, vida=30, amigos=(), **k):
    """Una habilidad detrás de otra, cada una mirando hacia donde la cámara queda con el sol a la espalda. L: (habilidad, cuánto dura, (cámara de, cámara a) contando desde hacia dónde mira él,
    [(bicho, a qué distancia, a cuántos grados)], [, lo que pasa mientras: (segundo desde que la lanza, orden…) [, sus amigos alrededor [, cuánto la carga antes]]])."""
    cosas = [[0, 'bicho', b[0], b[1], *b[2:4], {'vida': vida}] for b in bichos] + list(amigos); t = .25; T = {}
    for hab, dur, ca, pone, *mas in L:
        ca_ = mas[2] if len(mas) > 2 else 0; dur += ca_
        cosas += [[t, 'calma'], [t, 'limpia'], [t, 'paz', dur + .1], [t, 'clavados', dur + .1], [t, 'lleva', 0, 0], [t + .001, 'mira', SOL - (ca[0][0] + ca[1][0])/2]] + [[t + .002 + .001*i, 'trae', p[0], p[1], p[2]] for i, p in enumerate(pone)]
        if len(mas) > 1: cosas += [[t + .003 + .001*i, 'amigo_pon', *x] for i, x in enumerate(mas[1])]
        cosas += [[t + .02, 'cineR', *ca[0][:5], 0, *ca[0][5:]], [t + .05, 'cineR', *ca[1][:5], dur*.9, *ca[1][5:]]] + ([[t + .16, 'carga', hab, ca_]] if ca_ else []) + [[t + .18 + ca_, 'hab', hab]] + [[t + .18 + ca_ + x[0], *x[1:]] for x in (mas[0] if mas else [])]; T[hab] = round(t + .18, 2); t += dur
    g(nombre, dura=round(t + .05, 2), cosas=cosas, **k); return T
atras = lambda g1, g2, d=5.6, a=17, f=46, y=1.05: ([180 + g1, a, d, y, f], [180 + g2, a - 3, d - .5, y, f])
frente = lambda g1, g2, d=5.0, a=8, f=44, y=1.15: ([g1, a, d, y, f], [g2, a, d - .5, y, f])
lado = lambda g1, g2, d=5.6, a=11, f=44, y=1.10, x=0: ([g1, a, d, y, f, x], [g2, a - 2, d - .5, y, f, x])             # g > 0: por su izquierda; g < 0: por el lado del bastón. x: cuánto se corre la cámara hacia lo que tiene adelante
LEJOS = [('a', 14, 180), ('b', 14, 170), ('c', 14, 190)]; UNO = lambda d, an=0: [('a', d, an), ('b', 12, 170), ('c', 12, 190)]
TRES = lambda d: [('a', d, 0), ('b', d + .2, -28), ('c', d + .5, 26)]
NADIE = [('Bruno', 14, 180, 0), ('Tomi', 14, 170, 0)]
TOTEM = [('toque_sanador', 1.6, lado(-78, -62, 5.4, 7, 42, 1.1, .8), LEJOS, [], [('Bruno', 1.9, 0, 180), ('Tomi', 14, 180, 0)], .95),
         ('semilla_de_vida', 2.1, lado(-72, -58, 7.2, 7, 46, 1.35, 1.5), LEJOS, [], [('Bruno', 3.6, 4, 180), ('Tomi', 14, 180, 0)]),
         ('totem_de_vida', 2.4, frente(-66, -48, 7.0, 11, 46, 1.05), LEJOS, [], [('Bruno', 2.5, 84, -50), ('Tomi', 2.6, -84, 50)]),
         ('circulo_ancestral', 2.3, ([-58, 22, 8.0, .9, 46], [-42, 25, 7.6, .8, 46]), LEJOS, [], [('Bruno', 2.6, 80, 0), ('Tomi', 2.6, -90, 0)]),
         ('gran_espiritu', 3.2, ([-52, 2, 6.8, 1.9, 50], [-38, 3, 8.2, 2.3, 52]), LEJOS, [], [('Bruno', 3.0, 84, -60), ('Tomi', 3.0, -84, 60)])]
RIO = [('espiritu_del_rio', 1.8, lado(-76, -64, 6.9, 9, 48, 1.1, 2.2), UNO(4.6), [], NADIE),
       ('lluvia_sanadora', 2.6, lado(-148, -134, 7.0, 0, 50, 2.25, 1.8), LEJOS, [], [('Bruno', 3.1, 14, 180), ('Tomi', 4.8, 22, 160)]),
       ('ola', 1.9, lado(-60, -46, 6.8, 13, 48, .95, 1.5), TRES(3.0), [], NADIE),
       ('torrente', 1.9, lado(-66, -52, 7.4, 9, 50, 1.1, 2.4), [('a', 4.0, 0), ('b', 5.6, 2), ('c', 7.0, -2)], [], NADIE),
       ('tormenta_del_espiritu', 2.6, lado(-64, -48, 9.2, 14, 52, 1.7, 2.2), TRES(4.4), [], NADIE)]
BOSQUE = [('raices_atrapantes', 2.2, lado(-60, -46, 7.0, 13, 46, .9, 1.7), TRES(4.0)),
          ('piel_de_roble', 1.9, frente(-34, -12, 4.8, 8, 42), UNO(3.4, 20)),
          ('espinas_del_bosque', 2.0, lado(-62, -48, 6.8, 13, 46, .85, 1.7), TRES(4.2)),
          ('furia_del_roble', 2.1, lado(-64, -50, 7.6, 13, 48, 1.4, 1.0), [('a', 2.0, 24), ('b', 2.1, -80), ('c', 2.2, 120)]),
          ('bosque_vivo', 3.2, lado(-52, -34, 8.6, 14, 50, 1.2, 1.6), TRES(3.6))]
GUARDIAN = [('estocada', 1.3, lado(-52, -40, 5.2, 9, 42, 1.05, .6), UNO(2.1)),
            ('barrido', 1.5, frente(-30, -12, 5.6, 14), [('a', 1.8, 0), ('b', 1.8, 60), ('c', 1.8, -62)]),
            ('lanza_arrojadiza', 2.0, lado(-66, -52, 6.8, 9, 46, 1.0, 1.7), UNO(5.0)),
            ('embate_de_escudo', 1.4, lado(56, 42, 5.4, 9, 42, 1.05, .6), UNO(1.7)),
            ('muro_de_escudos', 1.9, frente(-30, -8, 6.6, 9, 44), UNO(4.2, 14)),
            ('silbato', 1.7, lado(-48, -34, 5.2, 7, 42, 1.1, .7), UNO(2.6)),
            ('persecucion', 1.5, lado(-62, -52, 8.0, 11, 48, 1.0, 2.2), UNO(5.6)),
            ('esposas', 1.8, lado(-56, -44, 5.8, 9, 44, 1.05, 1.1), UNO(3.2)),
            ('redada', 1.9, frente(-34, -10, 6.8, 17, 46), [('a', 2.2, 30), ('b', 2.3, -80), ('c', 2.4, 150)]),
            ('fortin', 3.0, ([-40, 10, 7.6, 1.35, 46], [-12, 7, 6.6, 1.40, 46]), LEJOS, [], [('Bruno', 2.2, 95, -40), ('Tomi', 2.2, -95, 40)])]
RASTREADOR = [('virote_certero', 1.4, lado(-50, -38, 5.6, 9, 44, 1.05, .8), TRES(2.8)),
              ('rafaga', 1.6, lado(48, 36, 5.6, 9, 44, 1.05, .8), UNO(3.4)),
              ('disparo_de_caceria', 1.8, lado(-54, -40, 6.6, 11, 46, 1.0, 1.2), TRES(3.6)),
              ('cepo', 1.4, frente(-32, -16, 4.8, 7, 42), UNO(4.0)),
              ('boleadora', 1.6, frente(24, 8, 4.8, 7, 42), UNO(4.2)),
              ('campo_minado', 2.7, ([-20, 18, 7.0, 1.0, 46], [10, 16, 6.4, 1.0, 46]), [('a', 3.0, 40), ('b', 3.0, -70), ('c', 3.2, 170)]),
              ('marcar_presa', 1.7, frente(-30, -14, 4.6, 6, 40), UNO(6.0, 4)),
              ('mordisco', 1.3, lado(50, 38, 5.0, 9, 42, 1.05, .5), UNO(1.6)),
              ('jauria', 1.8, lado(-44, -34, 5.2, 6, 42, 1.0, .7), UNO(8.0), [], [], .95)]
AMIGOS, AMIGOS_G = [[[0, 'amigo', n, YO['raza'], 'macho', 'S', dx, -12, 0, False, [], cl] for n, cl, dx in (('Bruno', otro, -2), ('Tomi', 'rastreador', 2))] for otro in ('guardian', '')]           # él mismo con sus otras dos clases
def escena(nombre, L, **k):
    """Lo que siente y lo que hace solo, una cosa detrás de otra. L: (qué, cuánto dura, cámara al empezar, cámara al terminar), con la cámara contada desde hacia dónde mira él."""
    c = []; t = 0.0
    for q, dur, a, b in L: c += [[t, 'calma'], [t, 'cineR', *a, 0], [t + .03, 'cineR', *b, dur - .1]] + ([[t + .06, 'emo', q]] if q else []); t += dur
    g(nombre, dura=round(t, 2), cosas=c, **{**P, **k}); return t
P = dict(PRADO, mira=SOL, semilla=2, espera=2.0)
def lo_demas():
    g('g_titulo', dura=4.6, cosas=[[0, 'proxima', 60], [0, 'cineR', 6, 1, 2.0, 1.66, 34, 0], [.8, 'cineR', 14, 4, 4.4, 1.10, 40, 2.4], [2.0, 'emo', 'Saludo']], **P)
    g('g_corre', dura=5.4, cosas=[[0, 'lleva', 4, 5], [0, 'cine', SOL + 14, 7, 5.6, 1.05, 42, 0], [0, 've', 206], [.05, 'cine', SOL - 10, 7, 5.6, 1.20, 42, 2.2], [1.15, 'salta'], [2.35, 've', SOL - 6], [2.5, 'cine', SOL - 6, 10, 4.9, 1.05, 42, 2.0], [4.15, 've']], **{**PRADO, 'mira': 206, 'espera': 1.0, 'semilla': 2})
    g('g_pelea', dura=6.4, nivel=16, hud=True, incl=-19, dist=5.3, cam=-34, barra=['ola', 'raices_atrapantes', 'espiritu_del_rio', 'totem_de_vida'], semilla=3, espera=5.0, esconde=['PanelChat', 'Bendiciones', 'Caja', 'Aventura', 'Nombre', 'Clase'], mira=292,
      cosas=[[0, 'juego'], [0, 'bicho', 'r1', 'cabra_montes', -4.4, 2.6, {'vida': 1.8}], [0, 'bicho', 'e', 'erizo', -5.0, -.6, {'vida': 2.5}], [0, 'bicho', 'r2', 'raton_ladron', -6.2, 1.2, {'vida': 2.2}],
      [0, 'clavados', 1.9], [.10, 'pegando', True], [2.0, 'pegando', False], [2.0, 'encara'], [2.03, 'hab', 'raices_atrapantes'], [1.0, 'giracam', -14, 5.0], [3.7, 'pegando', True], [4.5, 'pegando', False], [4.5, 'encara'], [4.53, 'hab', 'ola'], [5.7, 'pegando', True]], **PRADO)
    escena('g_emo1', [('Risa', 2.45, [-10, 5, 3.9, 1.05, 38], [-4, 4, 3.4, 1.10, 38]), ('Enojo', 2.75, [12, 5, 3.9, 1.05, 38], [4, 4, 3.4, 1.10, 38]), ('Tristeza', 3.5, [-10, 5, 3.8, 1.0, 38], [-4, 4, 3.3, 1.0, 38]), ('Orgullo', 3.0, [16, 4, 5.0, 1.35, 42], [4, 3, 4.6, 1.40, 42])])
    escena('g_baile', [('Baile', 3.9, [-10, 7, 5.0, 1.05, 38], [6, 6, 4.5, 1.08, 38])])
    escena('g_ocio1', [('Se_sacude', 3.0, [-16, 6, 4.4, 1.00, 38], [-6, 5, 4.0, 1.02, 38]), ('Perdidas', 5.7, [6, 5, 3.9, 1.05, 38], [-6, 5, 3.4, 1.12, 38])])
    escena('g_ocio2', [('Palo', 4.7, [-28, 6, 4.8, .90, 40], [-10, 5, 4.2, .95, 40]), ('Mariposa', 5.3, [-10, 5, 3.6, 1.20, 38], [2, 4, 3.0, 1.30, 36])])
    escena('g_juega', [('Juega', 3.1, [-34, 8, 5.4, .75, 42], [-14, 7, 5.0, .75, 42])])
    escena('g_pato', [('Pato', 5.1, [-12, 5, 3.9, 1.08, 38], [6, 4, 3.4, 1.12, 38])], clase='rastreador')
    c = [[.05, 'quieto', 34.5], [0, 'cineR', 10, 7, 4.9, .80, 38, 0], [.03, 'cineR', 6, 7, 4.5, .72, 38, 2.2], [2.5, 'cineR', 24, 9, 4.6, .55, 38, 0], [2.53, 'cineR', 8, 8, 4.0, .50, 38, 5.0], [2.4, 'quieto', 91.0]]
    g('g_duerme', dura=8.0, cosas=c, **P)
    for cl, n in (('', 'g_ropa'), ('guardian', 'g_ropa_g'), ('rastreador', 'g_ropa_r')):
        g(n, dura=4.4, cosas=[[0, 'proxima', 60], [0, 'ropa', 'N'], [0, 'cineR', -40, 7, 5.0, 1.05, 40, 0], [.03, 'cineR', 22, 6, 4.6, 1.05, 40, 4.2], [1.1, 'ropa', 'S'], [2.2, 'ropa', 'E'], [3.3, 'ropa', 'L']], **{**P, 'ropa': 'N', **(dict(clase=cl) if cl else {})})
    g('g_monta', dura=3.4, ropa='E', antes=[[0, 'monta', 'lobo']], cosas=[[0, 'lleva', 4, 5], [0, 'cine', SOL + 4, 7, 6.4, 1.45, 42, 0], [.03, 'cine', SOL + 52, 8, 5.8, 1.45, 42, 3.2], [0, 've', 206]], **{**PRADO, 'mira': 206, 'espera': 1.0, 'semilla': 2})
CHICOS = [('a', 'erizo', 3, 1), ('b', 'raton_ladron', 4, 2), ('c', 'raton_ladron', 2, 3)]
SESIONES = (('g_totem', TOTEM, AMIGOS, {}), ('g_rio', RIO, AMIGOS, {}), ('g_bosque', BOSQUE, [], {}), ('g_guardian', GUARDIAN, AMIGOS_G, dict(clase='guardian')), ('g_rastreador', RASTREADOR, [], dict(clase='rastreador')))
if __name__ == '__main__':
    for n, L, am, k in SESIONES: print(n, sesion(n, L, CHICOS, amigos=am, **{**PRADO, 'semilla': 4, **k}))
    lo_demas()
