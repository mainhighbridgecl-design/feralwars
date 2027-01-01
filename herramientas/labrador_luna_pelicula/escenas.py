"""Escribe los guiones de la película del Labrador en /tmp/peli/e. Los lee maine_coon_pelicula/peli.gd. Las ayudas (sesion, escena, cámaras) son las del Golden Retriever macho
(../golden_retriever_pelicula/escenas.py); lo que se filma es de él. Ver LEEME.md."""
import importlib.util, json, os, sys
AQUI = os.path.dirname(os.path.abspath(__file__)); sp = importlib.util.spec_from_file_location('peli_del_golden', os.path.join(os.path.dirname(AQUI), 'golden_retriever_pelicula', 'escenas.py')); E = importlib.util.module_from_spec(sp); sp.loader.exec_module(E)
E.YO = dict(raza='perro_labrador', ropa='S'); E.SOL = SOL = int(os.environ.get('SOL_', '112')); DIA = dict(lugar=[2134, 168], hora=float(os.environ.get('HORA', '.33')), nubes=.30)
TARDE = dict(DIA, hora=float(os.environ.get('HORA_B', '.715')), nubes=.20)                                          # el Brujo, recién caída la noche: su luna se ve más
E.PRADO.clear(); E.PRADO.update(DIA); P = E.P = dict(DIA, mira=SOL, semilla=2, espera=2.0); _g = E.g
def g_(nombre, **k):
    """Las cámaras se escribieron para uno de 2,1 y él mide 2,3: un poco más lejos. Cuando hay rivales, más cerca, más de costado y mirando más abajo: son chicos y salían cortados, y él se tiene que ver grande."""
    def mueve(c):
        if c[1] != 'cineR': return c
        rival = any(q[1] == 'bicho' for q in k['cosas']) and 28 < abs(c[2]) < 100
        return [*c[:2], c[2] + (12 if c[2] > 0 else -12)*rival, c[3], round(c[4]*(.93 if rival else 1.05), 3), round(c[5]*1.10 - .30*rival, 3), *c[6:]]
    k['cosas'] = [mueve(c) for c in k.get('cosas', [])]; _g(nombre, **k)
E.g = g_
g, sesion, escena, atras, frente, lado, LEJOS, UNO = E.g, E.sesion, E.escena, E.atras, E.frente, E.lado, E.LEJOS, E.UNO; TRES = lambda d: [('a', d, 3), ('b', d + 1.2, -7), ('c', d + .7, 28)]          # ninguno entre él y la cámara
NADIE = E.NADIE
# lado: g < 0, por el lado del báculo (su derecha); g > 0, por el de la mano libre
SOMBRA = [('orbe_sombrio', 2.0, lado(-62, -50, 6.8, 10, 46, 1.05, 1.7), TRES(4.0), [], [], .5),
          ('garras_del_abismo', 2.3, lado(-58, -44, 7.2, 14, 48, .95, 1.9), [('a', 2.4, 0), ('b', 3.6, 4), ('c', 4.8, -4)], [], [], .5),
          ('rayo_oscuro', 2.1, lado(-66, -54, 7.6, 10, 48, 1.0, 2.2), [('a', 3.0, 0), ('b', 4.6, 3), ('c', 6.2, -2)]),
          ('vacio', 3.3, lado(-52, -36, 8.0, 19, 48, .85, 1.8), TRES(3.8)),
          ('eclipse', 3.8, ([-46, 4, 8.6, 2.1, 62], [-34, 2, 9.0, 2.4, 64]), TRES(4.0))]
MALDICION = [('maldicion_de_pulgas', 2.3, lado(-56, -42, 6.4, 9, 45, 1.05, 1.5), UNO(3.2)),
             ('mirada_de_piedra', 2.6, lado(-54, -40, 7.0, 7, 48, 1.15, 1.6), UNO(3.6)),
             ('mal_de_ojo', 2.1, lado(-60, -46, 6.6, 9, 46, 1.15, 1.6), UNO(3.6)),
             ('plaga', 2.9, lado(-52, -36, 7.8, 17, 48, .90, 1.7), TRES(3.8)),
             ('maldicion_ancestral', 2.9, lado(-50, -34, 8.0, 15, 48, 1.0, 1.7), TRES(3.8))]
ESPIRITU = [('hueso_fantasma', 2.2, lado(-60, -46, 7.0, 11, 46, 1.0, 1.7), TRES(3.4)),
            ('sello_de_piedra', 2.4, lado(-44, -28, 7.6, 18, 48, .90, .6), [('a', 2.0, 0), ('b', 2.1, 70), ('c', 2.1, -80)]),
            ('espiritu_guardian', 2.6, frente(-28, -10, 6.2, 7, 46, 1.25), LEJOS),
            ('aullido_fantasma', 2.3, lado(-46, -32, 7.6, 11, 48, 1.1, .8), [('a', 2.8, 0), ('b', 3.0, 50), ('c', 3.0, -50)]),
            ('manada_espectral', 3.8, lado(-50, -30, 8.8, 12, 50, 1.0, 1.5), TRES(4.0))]
CURA = [*E.TOTEM[:2], ('gran_espiritu', 3.2, ([-52, 2, 6.6, 1.75, 52], [-38, 3, 7.8, 2.2, 54]), LEJOS, [], NADIE), ('totem_de_vida', 2.4, lado(-64, -48, 6.4, 11, 46, 1.05, 1.2), LEJOS, [], NADIE),
        ('circulo_ancestral', 2.4, ([-58, 20, 7.4, .9, 46], [-42, 23, 7.0, .8, 46]), LEJOS, [], NADIE)]      # con los amigos alrededor no se entendía qué hacía él
RIO, BOSQUE = E.RIO, [*E.BOSQUE[:4], ('bosque_vivo', 3.2, lado(-116, -102, 7.8, 21, 50, 1.3, 2.0), TRES(3.6))]      # por detrás de él: de lado, los hongos lo tapaban
TIROS = [('virote_certero', 1.6, lado(-50, -38, 5.8, 9, 44, 1.05, .8), TRES(2.8)),
         ('rafaga', 1.8, lado(-50, -38, 6.0, 9, 44, 1.05, 1.0), UNO(3.4)),
         ('disparo_doble', 1.9, lado(-52, -40, 6.0, 9, 45, 1.05, 1.0), TRES(3.0)),
         ('virote_perforante', 1.9, lado(-62, -50, 7.4, 10, 47, 1.0, 2.2), [('a', 3.2, 0), ('b', 4.8, 2), ('c', 6.4, -2)]),
         ('disparo_de_caceria', 2.1, lado(-54, -40, 6.8, 11, 46, 1.0, 1.2), TRES(3.6))]
POSTRE = [('cepo', 2.1, lado(-56, -44, 6.4, 8, 45, 1.0, 1.5), UNO(4.0)),
          ('red', 2.3, lado(-54, -42, 6.8, 11, 46, 1.0, 1.5), TRES(3.6)),
          ('boleadora', 1.9, frente(-30, -14, 5.2, 7, 43), UNO(4.2)),
          ('trampa_de_humo', 2.3, lado(-54, -40, 7.0, 11, 47, 1.0, 1.5), TRES(3.4)),
          ('campo_minado', 2.9, ([-20, 18, 7.0, 1.0, 46], [10, 16, 6.4, 1.0, 46]), [('a', 3.0, 40), ('b', 3.0, -70), ('c', 3.2, 170)])]
CAZA = [('marcar_presa', 2.0, lado(-52, -40, 6.8, 8, 45, 1.05, 1.8), UNO(4.6)),
        ('aullido_de_caceria', 2.0, lado(-56, -44, 6.8, 9, 46, 1.05, 1.7), TRES(4.0)),
        ('mordisco', 1.5, lado(-50, -38, 5.2, 9, 42, 1.05, .6), UNO(1.6)),
        ('persecucion_salvaje', 1.9, lado(-58, -46, 7.0, 9, 46, 1.05, 1.5), UNO(4.0)),
        ('jauria', 2.3, lado(-66, -54, 7.4, 8, 48, 1.0, 2.4), UNO(5.2), [], [], .95)]
CHICOS = [(x, 'raton_ladron', n, i + 1) for i, (x, n) in enumerate((('a', 3), ('b', 4), ('c', 2)))]      # sin el erizo: se hace bola, le pasa por entre las patas y arruina la toma
AMIGOS = [[0, 'amigo', n, 'perro_labrador', 'macho', 'S', dx, -12, 0, False, [], cl] for n, cl, dx in (('Bruno', '', -2), ('Tomi', 'rastreador', 2))]
SESIONES = (('lb_sombra', SOMBRA, [], {**TARDE}), ('lb_maldicion', MALDICION, [], {**TARDE}), ('lb_espiritu', ESPIRITU, [], {**TARDE}), ('lb_cura', CURA, AMIGOS, dict(clase='chaman')), ('lb_rio', RIO, AMIGOS, dict(clase='chaman')),
            ('lb_bosque', BOSQUE, [], dict(clase='chaman')), ('lb_tiros', TIROS, [], dict(clase='rastreador')), ('lb_postre', POSTRE, [], dict(clase='rastreador')), ('lb_caza', CAZA, [], dict(clase='rastreador')))
def lo_demas():
    T = {**P, **TARDE}
    g('lb_titulo', dura=4.6, cosas=[[0, 'proxima', 60], [0, 'cineR', 18, 4, 4.7, 1.02, 40, 0], [.05, 'cineR', 4, 4, 3.7, 1.10, 40, 4.4], [.35, 'emo', 'Saludo']], **P)
    g('lb_golpes', dura=4.6, cosas=[[0, 'bicho', 'a', 'raton_ladron', 0, 5, {'vida': 40}], [0, 'clavados', 9], [0, 'paz', 9], [0, 'mira', SOL], [.02, 'trae', 'a', 1.6, 0], [.03, 'encara'], [.04, 'cineR', -58, 9, 5.6, 1.0, 44, 0, .8], [.06, 'cineR', -40, 8, 5.0, 1.0, 44, 4.4, .7], [.2, 'pegando', True]], **P)
    escena('lb_emo1', [('Risa', 2.5, [-10, 5, 4.6, 1.10, 38], [-4, 4, 4.2, 1.14, 38]), ('Enojo', 2.8, [12, 5, 4.6, 1.10, 38], [4, 4, 4.2, 1.14, 38]), ('Tristeza', 3.8, [-10, 5, 4.5, 1.05, 38], [-4, 4, 4.1, 1.08, 38]), ('Orgullo', 2.8, [14, 4, 4.7, 1.10, 40], [4, 3, 4.3, 1.14, 40])])
    escena('lb_baile', [('Baile', 3.9, [-10, 7, 5.0, 1.02, 38], [6, 6, 4.5, 1.05, 38])])
    escena('lb_ocio1', [('Olfatea', 4.5, [-34, 7, 5.3, .95, 40], [-14, 6, 4.9, 1.0, 40]), ('Cava', 5.3, [-26, 9, 5.0, .88, 40], [-6, 8, 4.8, .95, 40])])
    escena('lb_ocio2', [('Comparte', 6.3, [-26, 6, 4.9, .95, 40], [-8, 5, 4.5, .95, 40]), ('Pide', 3.7, [-8, 4, 4.5, 1.05, 38], [4, 4, 4.1, 1.08, 38])], **TARDE)
    escena('lb_investiga', [('Investiga', 4.6, [-16, 5, 4.5, 1.05, 38], [6, 4, 4.3, 1.14, 38])], clase='rastreador')
    c = [[.05, 'quieto', 34.5], [0, 'cineR', 10, 7, 4.9, .80, 38, 0], [.03, 'cineR', 6, 7, 4.5, .72, 38, 2.2], [2.5, 'cineR', 24, 9, 4.6, .55, 38, 0], [2.53, 'cineR', 8, 8, 4.0, .50, 38, 5.0], [2.4, 'quieto', 91.0]]
    g('lb_duerme', dura=8.0, cosas=c, **T)
    g('lb_corre', dura=5.4, cosas=[[0, 'lleva', 4, 5], [0, 'cine', SOL + 14, 7, 5.9, 1.10, 42, 0], [0, 've', 206], [.05, 'cine', SOL - 10, 7, 6.9, 1.55, 42, 2.2], [1.15, 'salta'], [2.35, 've', SOL - 6], [2.5, 'cine', SOL - 6, 10, 5.2, 1.10, 42, 2.0], [4.15, 've']], **{**DIA, 'mira': 206, 'espera': 1.0, 'semilla': 2})
    for cl, n in (('', 'lb_ropa'), ('chaman', 'lb_ropa_c'), ('rastreador', 'lb_ropa_r')):
        g(n, dura=4.4, cosas=[[0, 'proxima', 60], [0, 'ropa', 'N'], [0, 'cineR', -40, 7, 5.0, 1.05, 40, 0], [.03, 'cineR', 22, 6, 4.6, 1.05, 40, 4.2], [1.1, 'ropa', 'S'], [2.2, 'ropa', 'E'], [3.3, 'ropa', 'L']], **{**P, 'ropa': 'N', **(dict(clase=cl) if cl else {})})
    g('lb_monta', dura=3.4, ropa='E', antes=[[0, 'monta', 'lobo']], cosas=[[0, 'lleva', 4, 5], [0, 'cine', SOL + 4, 7, 6.4, 1.45, 42, 0], [.03, 'cine', SOL + 52, 8, 5.8, 1.45, 42, 3.2], [0, 've', 206]], **{**DIA, 'mira': 206, 'espera': 1.0, 'semilla': 2})
def vecinos():
    """Él entre el Golden y el Husky, los tres con la ropa superior: de frente y casi de frente, de lejos y con lente larga para que ninguno se vea más grande por estar más cerca, y con la cámara del juego, por la espalda."""
    am = [[0, 'amigo', 'Golden', 'perro_golden_retriever', 'macho', 'S', -2.15, 0, 0], [0, 'amigo', 'Husky', 'perro_husky_siberiano', 'macho', 'S', 2.15, 0, 0]] + [[x, 'amigo_pon', n, 1.85, gi] for x in (.02, .3) for n, gi in (('Golden', -90), ('Husky', 90))]
    _g('lb_vecinos', dura=6.6, cosas=am + [[0, 'proxima', 60], [0, 'cineR', 0, 2, 9.4, 1.22, 24, 0], [2.6, 'cineR', 16, 3, 9.4, 1.22, 24, 0], [4.4, 'cineR', 180, 10, 5.6, 1.35, 44, 0]], **P)
if __name__ == '__main__':
    for n, L, am, k in SESIONES: print(n, sesion(n, L, CHICOS, amigos=am, **{**DIA, 'semilla': 4, **k}))
    lo_demas(); vecinos()
