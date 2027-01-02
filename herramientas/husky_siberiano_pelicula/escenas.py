"""Escribe los guiones de la película del Husky siberiano en /tmp/peli/e. Los lee maine_coon_pelicula/peli.gd. Las ayudas (sesion, escena, cámaras) son las del Golden Retriever macho
(../golden_retriever_pelicula/escenas.py); lo que se filma es de él. Ver LEEME.md."""
import importlib.util, json, os, sys
AQUI = os.path.dirname(os.path.abspath(__file__)); sp = importlib.util.spec_from_file_location('peli_del_golden', os.path.join(os.path.dirname(AQUI), 'golden_retriever_pelicula', 'escenas.py')); E = importlib.util.module_from_spec(sp); sp.loader.exec_module(E)
E.YO = dict(raza='perro_husky_siberiano', ropa='S'); LUGAR = [int(q) for q in os.environ.get('LUGAR', '1013,-13').split(',')]; E.SOL = SOL = int(os.environ.get('SOL_', '95'))
NIEVE = dict(lugar=LUGAR, hora=float(os.environ.get('HORA', '.75')), nubes=.22); E.PRADO.clear(); E.PRADO.update(NIEVE); P = E.P = dict(NIEVE, mira=SOL, semilla=2, espera=2.0)
_g = E.g
def g_(nombre, **k):
    """Las cámaras se escribieron cuando medía 2,05. Ahora mide 2,5 y se tiene que notar: van un poco más cerca, más abajo y mirando más arriba. Alejarlas para que cupiera lo achicaba."""
    k['cosas'] = [[*c[:3], round(c[3]*.72, 2), round(c[4]*(.90 if c[4] > 5.6 else 1.08), 3), round(c[5]*1.20, 3), *c[6:]] if c[1] == 'cineR' else c for c in k.get('cosas', [])]; _g(nombre, **k)
E.g = g_
g, sesion, escena, atras, frente, lado, LEJOS, UNO = E.g, E.sesion, E.escena, E.atras, E.frente, E.lado, E.LEJOS, E.UNO; TRES = lambda d: [('a', d, 3), ('b', d + 1.2, -7), ('c', d + .7, 28)]          # ninguno entre él y la cámara
def lado(a, b, r, el, fov, alto=1.0, ade=0.0):
    """La de siempre, pero más de costado y con la mira más abajo: así el rival, que es chico, queda a la misma distancia que él y entra entero."""
    c = 17 if ade >= 1.4 else 20
    return E.lado(a - c, b - c, r + .35, el, fov, alto - .36, ade + (.1 if ade >= 1.4 else .25))
def frente(a, b, r, el, fov, alto=1.0): return E.frente(a, b, r, el, fov, alto - (.30 if r >= 6 else .10))
# lado: g < 0, por el lado de la espada (su derecha); g > 0, por el del copo
VENENO = [('abanico_de_shuriken', 1.7, lado(-60, -46, 6.6, 12, 46, 1.0, 1.6), TRES(3.6)),
          ('bomba_de_sapo', 2.6, lado(-56, -40, 7.0, 15, 46, .95, 1.7), TRES(3.4)),
          ('dardo_de_sapo', 1.8, lado(-68, -56, 6.0, 8, 44, 1.10, 1.7), UNO(4.0)),
          ('niebla_toxica', 3.0, lado(-54, -36, 7.8, 17, 48, .90, 1.8), TRES(3.8)),
          ('lluvia_de_mil_estrellas', 3.4, ([-44, 13, 7.6, 1.25, 50], [-26, 11, 7.0, 1.30, 50]), [('a', 3.0, 20), ('b', 3.2, -70), ('c', 3.2, 140)])]
ESPADA = [('corte_relampago', 1.7, lado(-74, -64, 8.0, 9, 48, 1.0, 2.6), [('a', 2.4, 0), ('b', 3.6, 6), ('c', 4.8, -6)]),
          ('iaido', 2.0, lado(-48, -36, 5.0, 7, 42, 1.10, .5), UNO(1.8), [(.55, 'contra')]),
          ('corte_rapido', 1.4, lado(-52, -40, 5.0, 8, 42, 1.10, .6), UNO(1.8)),
          ('tajo_del_viento_norte', 2.2, lado(-58, -44, 7.4, 13, 48, 1.0, 1.8), TRES(2.9)),
          ('danza_de_la_luna', 3.1, ([-36, 12, 7.8, 1.5, 48], [-14, 10, 7.4, 1.6, 48]), [('a', 2.0, 10), ('b', 2.2, -70), ('c', 2.2, 120)])]
SOMBRA = [('kawarimi', 2.6, lado(-44, -34, 6.2, 9, 44, 1.05, .6), UNO(1.7), [(.75, 'sustituye')]),
          ('kunai_con_cuerda', 1.9, lado(-66, -54, 7.2, 9, 46, 1.0, 1.9), UNO(5.4)),
          ('humo_ninja', 2.4, frente(-34, -14, 6.6, 11, 46), TRES(2.4)),
          ('clones_de_sombra', 2.4, lado(-50, -34, 7.0, 12, 46, 1.0, 1.4), UNO(3.0)),
          ('pacto_sombra', 2.4, frente(-22, -8, 5.0, 6, 44, 1.25), UNO(7.0, 8))]
BRUJO1 = [('orbe_sombrio', 1.9, lado(-62, -50, 6.8, 10, 46, 1.05, 1.7), TRES(4.0), [], [], .5),
          ('garras_del_abismo', 2.1, lado(-58, -44, 7.2, 14, 48, .95, 1.9), [('a', 2.4, 0), ('b', 3.6, 4), ('c', 4.8, -4)], [], [], .5),
          ('rayo_oscuro', 2.0, lado(-66, -54, 7.6, 10, 48, 1.0, 2.2), [('a', 3.0, 0), ('b', 4.6, 3), ('c', 6.2, -2)]),
          ('vacio', 3.2, lado(-52, -36, 8.0, 19, 48, .85, 1.8), TRES(3.8)),
          ('eclipse', 3.4, ([-46, 4, 8.6, 2.1, 62], [-34, 2, 9.0, 2.4, 64]), TRES(4.0))]
BRUJO2 = [('maldicion_de_pulgas', 2.2, lado(-56, -42, 6.4, 9, 45, 1.05, 1.5), UNO(3.2)),
          ('mirada_de_piedra', 2.6, lado(-58, -46, 7.6, 6, 50, 1.55, 1.8), UNO(3.6)),
          ('mal_de_ojo', 2.0, lado(-60, -46, 6.6, 9, 46, 1.15, 1.6), UNO(3.6)),
          ('plaga', 2.8, lado(-52, -36, 7.8, 17, 48, .90, 1.7), TRES(3.8)),
          ('maldicion_ancestral', 2.8, lado(-50, -34, 8.0, 15, 48, 1.0, 1.7), TRES(3.8))]
BRUJO3 = [('hueso_fantasma', 1.8, lado(-60, -46, 7.0, 11, 46, 1.0, 1.7), TRES(3.4)),
          ('sello_de_piedra', 2.4, lado(-44, -28, 7.6, 18, 48, .90, .6), [('a', 2.0, 0), ('b', 2.1, 70), ('c', 2.1, -80)]),
          ('espiritu_guardian', 2.2, frente(-28, -10, 6.2, 7, 46, 1.35), LEJOS),
          ('aullido_fantasma', 2.2, lado(-46, -32, 7.6, 11, 48, 1.1, .8), [('a', 2.8, 0), ('b', 3.0, 50), ('c', 3.0, -50)]),
          ('manada_espectral', 3.6, lado(-50, -30, 8.8, 12, 50, 1.0, 1.5), TRES(4.0))]
FURIA = [('doble_hachazo', 1.4, lado(-48, -36, 5.0, 8, 42, 1.05, .6), UNO(1.7)),
         ('torbellino_de_hachas', 1.9, frente(-34, -14, 6.4, 14, 46), [('a', 1.8, 0), ('b', 1.8, 110), ('c', 1.8, -120)]),
         ('hachazo_de_lado', 1.6, frente(-36, -18, 6.0, 12, 45), [('a', 1.9, 0), ('b', 2.0, 45), ('c', 2.0, -45)]),
         ('hacha_voladora', 2.2, lado(-64, -52, 7.6, 10, 48, 1.0, 2.1), UNO(5.0)),
         ('ejecutar', 1.9, lado(-50, -38, 5.4, 8, 43, 1.10, .7), UNO(1.7), [(-.17, 'casi')])]
SALTOS = [('rabia', 2.1, frente(-20, -6, 5.6, 4, 45, 1.45), UNO(6.0, 6)),
          ('salto_furioso', 2.0, lado(-62, -50, 8.0, 12, 48, 1.1, 2.0), TRES(4.2)),
          ('cabezazo', 1.5, lado(-52, -42, 4.8, 6, 42, 1.10, .7), UNO(1.6)),
          ('pisoton_furioso', 2.0, frente(-34, -16, 7.0, 16, 47), [('a', 2.0, 10), ('b', 2.0, 130), ('c', 2.0, -110)]),
          ('frenesi', 1.9, frente(-24, -8, 5.0, 6, 43, 1.15), UNO(6.0, 6))]
AGUANTE = [('grunido', 2.0, frente(-30, -14, 6.4, 8, 45), [('a', 2.4, 0), ('b', 2.6, 45), ('c', 2.6, -45)]),
           ('segundo_aire', 2.2, frente(-24, -8, 4.8, 6, 42, 1.10), UNO(6.0, 6)),
           ('rugido_de_reto', 2.1, lado(-40, -28, 6.8, 9, 46, 1.1, .8), [('a', 2.6, 0), ('b', 2.8, 40), ('c', 2.8, -40)]),
           ('aguante_de_hierro', 2.1, frente(-28, -10, 5.4, 8, 43, 1.10), UNO(2.6)),
           ('imparable', 2.3, frente(-26, -8, 5.6, 7, 44, 1.10), UNO(6.0, 6))]
CHICOS = [('a', 'raton_ladron', 3, 1), ('b', 'erizo', 4, 2), ('c', 'raton_ladron', 2, 3)]
SESIONES = (('hs_veneno', VENENO, {}), ('hs_espada', ESPADA, {}), ('hs_sombra', SOMBRA, {}), ('hs_brujo1', BRUJO1, dict(clase='brujo')), ('hs_brujo2', BRUJO2, dict(clase='brujo')), ('hs_brujo3', BRUJO3, dict(clase='brujo')),
            ('hs_furia', FURIA, dict(clase='berserker')), ('hs_saltos', SALTOS, dict(clase='berserker')), ('hs_aguante', AGUANTE, dict(clase='berserker')))
def lo_demas():
    g('hs_titulo', dura=4.6, cosas=[[0, 'proxima', 60], [0, 'cineR', 6, 1, 2.0, 1.66, 34, 0], [.8, 'cineR', 14, 4, 4.4, 1.10, 40, 2.4], [2.0, 'emo', 'Saludo']], **P)
    g('hs_lejos', dura=4.4, cosas=[[0, 'bicho', 'a', 'raton_ladron', 0, 5, {'vida': 40}], [0, 'clavados', 9], [0, 'paz', 9], [0, 'mira', SOL], [.02, 'trae', 'a', 4.6, 0], [.03, 'encara'], [.04, 'cineR', -72, 9, 6.9, 0.63, 46, 0, 1.7], [.06, 'cineR', -60, 8, 6.3, 0.63, 46, 4.2, 1.2], [.2, 'pegando', True], [2.1, 'pegando', False], [2.15, 'trae', 'a', 1.6, 0], [2.3, 'pegando', True]], **P)
    escena('hs_emo1', [('Risa', 2.45, [-10, 5, 3.9, 1.05, 38], [-4, 4, 3.4, 1.10, 38]), ('Secreto', 5.2, [-14, 5, 4.2, 1.10, 38], [6, 4, 3.6, 1.12, 38]), ('Orgullo', 3.0, [16, 4, 4.3, 1.15, 40], [4, 3, 3.7, 1.18, 40])])
    escena('hs_tronco', [('Don_tronco', 5.0, [-16, 6, 4.2, .95, 38], [4, 5, 3.7, .98, 38]), ('Huellas', 4.6, [150, 12, 5.6, .70, 42], [196, 14, 5.0, .65, 42])])
    escena('hs_aulla', [('Aulla', 5.2, [-40, 1, 3.9, 1.28, 42], [-16, 0, 4.6, 1.45, 46])], hora=.86)
    escena('hs_baile', [('Baile', 3.9, [-10, 7, 5.0, 1.05, 38], [6, 6, 4.5, 1.08, 38])])
    escena('hs_brujo_g', [('Cuenta_secretos', 5.0, [-20, 5, 4.4, 1.15, 40], [4, 4, 3.9, 1.18, 40])], clase='brujo')
    escena('hs_bers_g', [('Lame_hielo', 4.6, [-66, 5, 4.2, 1.15, 40], [-44, 4, 3.6, 1.22, 40])], clase='berserker')
    for cl, n in (('', 'hs_ropa'), ('brujo', 'hs_ropa_b'), ('berserker', 'hs_ropa_k')):
        g(n, dura=4.4, cosas=[[0, 'proxima', 60], [0, 'ropa', 'N'], [0, 'cineR', -40, 7, 5.0, 1.05, 40, 0], [.03, 'cineR', 22, 6, 4.6, 1.05, 40, 4.2], [1.1, 'ropa', 'S'], [2.2, 'ropa', 'E'], [3.3, 'ropa', 'L']], **{**P, 'ropa': 'N', **(dict(clase=cl) if cl else {})})
def vecinos():
    """Él entre el Maine Coon y el Golden, los tres con la ropa superior: de frente y casi de frente, de lejos y con lente larga para que ninguno se vea más grande por estar más cerca, y con la cámara del juego, por la espalda."""
    am = [[0, 'amigo', 'Maine', 'gato_maine_coon', 'macho', 'S', -2.15, 0, 0], [0, 'amigo', 'Golden', 'perro_golden_retriever', 'macho', 'S', 2.15, 0, 0]] + [[x, 'amigo_pon', n, 1.75, g] for x in (.02, .3) for n, g in (('Maine', -90), ('Golden', 90))]
    _g('hs_vecinos', dura=6.6, cosas=am + [[0, 'proxima', 60], [0, 'cineR', 0, 2, 9.2, 1.22, 24, 0], [2.6, 'cineR', 16, 3, 9.2, 1.22, 24, 0], [4.4, 'cineR', 180, 10, 5.6, 1.35, 44, 0]], **{**P, 'hora': float(os.environ.get('HORA_V', P['hora']))})
if __name__ == '__main__':
    if 'lugares' in sys.argv: json.dump({**E.YO, 'nombre': 'hs_lugares', 'lugar': LUGAR, 'hora': .33, 'nubes': .22, 'lejos': 7.0, 'lugares': [[x, z, [60, 180, 300]] for x, z in ((870, -20), (930, -20), (990, -40), (900, 60), (860, -90), (960, 110))]}, open('/tmp/peli/e/hs_lugares.json', 'w'))
    for n, L, k in SESIONES: print(n, sesion(n, L, CHICOS, **{**NIEVE, 'semilla': 4, **k}))
    lo_demas(); vecinos()
