"""Los guiones del Mastín tibetano Berserker y Chamán, en /tmp/peli/e: c_hachas, c_rabia, c_aguante, c_vida, c_agua, c_bosque y las de quiénes son. Los lee maine_coon_pelicula/peli.gd.
Ver LEEME.md; las órdenes y sesion() son las de escenas.py."""
import escenas as S
from escenas import atras, frente, lado, sesion, g, PRADO, NIEVE, CIELO, SOL, AMIGOS
CHICOS = [('a', 'raton_ladron', 3, 1), ('b', 'raton_ladron', 4, 2), ('c', 'raton_ladron', 2, 3)]
LEJOS = [('a', 16, 180), ('b', 16, 170), ('c', 16, 190)]
SOLO = [('Bruno', 16, 176, 0), ('Lola', 16, 184, 0), ('Tomi', 16, 192, 0)]
B, CH = dict(PRADO, clase='berserker'), dict(PRADO, clase='chaman')
HACHAS = [('doble_hachazo', 1.60, lado(-52, -40, 5.2, x=.2), [('a', 1.75, 0), ('b', 5, 70), ('c', 6, 120)], 3, 3),
          ('torbellino_de_hachas', 1.90, atras(-36, -18, 6.4, 24), [('a', 1.95, 10), ('b', 2.1, -100), ('c', 2.1, 130)], 3, 3),
          ('hachazo_de_lado', 1.60, lado(-46, -34, 6.0, 20), [('a', 2.3, 0), ('b', 2.4, 42), ('c', 2.4, -42)], 3, 3),
          ('hacha_voladora', 1.80, lado(-120, -108, 6.6, 15, 48, .95, 1.9), [('a', 5.2, 0), ('b', 7.2, -24), ('c', 7, 30)], 3, 3),
          ('ejecutar', 2.10, lado(-44, -30, 5.5, x=.2), [('a', 1.8, 0), ('b', 5, 80), ('c', 6, 130)], 3, 3)]
RABIA = [('rabia', 2.80, frente(-24, -4, 5.3), LEJOS, 3, 3),
         ('salto_furioso', 1.90, lado(-74, -60, 8.4, 9, 54, 1.75, 1.6), [('a', 4.3, 0), ('b', 4.9, 18), ('c', 5.0, -20)], 3, 3),
         ('cabezazo', 1.70, lado(-66, -52, 5.0, x=.3), [('a', 1.7, 0), ('b', 5, 90), ('c', 6, 120)], 3, 3),
         ('pisoton_furioso', 2.10, atras(-34, -16, 7.0, 28), [('a', 2.0, 20), ('b', 2.3, -70), ('c', 2.4, 130)], 3, 3),
         ('frenesi', 3.90, frente(-26, 8, 5.7), LEJOS, 4, 4, [(2.2, 'encara'), (2.25, 've', SOL + 30), (3.3, 've')])]
AGUANTE = [('grunido', 2.10, atras(-40, -24, 6.4, 20), [('a', 2.6, 12), ('b', 2.9, -30), ('c', 3.2, 48)], 3, 3),
           ('segundo_aire', 2.30, frente(-44, -20, 4.9), LEJOS, 3, 3),
           ('rugido_de_reto', 2.10, lado(-40, -26, 6.6, 15, x=.4), [('a', 2.6, 6), ('b', 2.9, -32), ('c', 3.2, 40)], 3, 3),
           ('aguante_de_hierro', 2.90, frente(-30, -6, 5.2), LEJOS, 3, 3),
           ('imparable', 3.40, frente(-22, 6, 5.6), LEJOS, 4, 4, [(1.75, 've', SOL + 20), (3.0, 've')])]
BRUNO, LOLA, TOMI = ('Bruno', 2.0, -66, 40), ('Lola', 2.3, 70, -40), ('Tomi', 3.0, 170, 0)
VIDA = [('totem_de_vida', 3.60, frente(-34, -14, 7.2, 13, 46), LEJOS, 4, 4, [], [BRUNO, LOLA, ('Tomi', 14, 180, 0)]),
        ('toque_sanador', 3.00, atras(-48, -30, 5.8, 13), LEJOS, 3, 3, [(-.12, 'carga', 'toque_sanador', 1.0)], [('Bruno', 2.3, 10, 180), ('Lola', 14, 180, 0), ('Tomi', 14, 180, 0)]),
        ('semilla_de_vida', 2.90, lado(-62, -46, 5.8, 10, x=.6), LEJOS, 3, 3, [], [('Lola', 2.7, 6, 180), ('Bruno', 14, 180, 0), ('Tomi', 14, 180, 0)]),
        ('circulo_ancestral', 3.60, ([-30, 30, 9.0, .7, 50], [-8, 26, 8.6, .8, 50]), LEJOS, 4, 4, [], [BRUNO, LOLA, TOMI])]
CAIDOS = [(q, 'amigo_ko', n, q < .5) for n in ('Bruno', 'Lola') for q in (-.17, 1.12)]                                    # los encuentra en el suelo, y con el aullido se levantan
GRAN = [('gran_espiritu', 3.50, ([-22, 7, 9.6, 2.3, 52], [-4, 6, 9.0, 2.4, 52]), LEJOS, 4, 4, CAIDOS, [('Bruno', 2.7, -62, 40), ('Lola', 2.8, 64, -40), ('Tomi', 14, 180, 0)])]
AGUA = [('espiritu_del_rio', 1.70, lado(-116, -102, 6.6, 14, 48, 1.0, 1.9), [('a', 5.0, 0), ('b', 7.0, 24), ('c', 7.2, -26)], 3, 3, [], SOLO),
        ('lluvia_sanadora', 5.20, ([-34, 9, 9.6, 1.9, 48], [-8, 8, 8.8, 1.9, 48]), LEJOS, 6, 6, [], [('Bruno', 3.4, -14, 180), ('Lola', 4.4, 14, 180), ('Tomi', 14, 180, 0)]),
        ('ola', 1.80, lado(-50, -38, 7.0, 19, 48, x=.7), [('a', 2.4, 0), ('b', 2.8, 30), ('c', 2.8, -30)], 3, 3, [], SOLO),
        ('torrente', 2.00, lado(-122, -108, 7.8, 13, 52, 1.05, 2.9), [('a', 4.5, 0), ('b', 6.0, 3), ('c', 7.4, -3)], 3, 3, [], SOLO),
        ('tormenta_del_espiritu', 2.60, ([-142, 9, 8.4, 1.8, 52, 1.8], [-126, 8, 7.8, 1.8, 52, 1.8]), [('a', 4.6, 0), ('b', 5.4, 16), ('c', 5.2, -18)], 3, 3, [], SOLO)]
BOSQUE = [('raices_atrapantes', 2.70, lado(-140, -124, 7.4, 20, 48, .9, 1.4), [('a', 4.4, 0), ('b', 5.4, 14), ('c', 5.0, -20)], 3, 3),
          ('piel_de_roble', 2.90, frente(-30, -4, 5.2), LEJOS, 3, 3),
          ('espinas_del_bosque', 1.90, lado(-128, -114, 7.2, 17, 48, .9, 1.8), [('a', 5.0, 0), ('b', 5.9, 10), ('c', 5.6, -14)], 3, 3),
          ('furia_del_roble', 2.20, atras(-32, -16, 7.6, 24, 50), [('a', 2.2, 10), ('b', 2.5, -80), ('c', 2.6, 120)], 3, 3),
          ('bosque_vivo', 5.00, ([62, 13, 9.4, 1.35, 50, -2.6], [44, 11, 8.8, 1.35, 50, -2.2]), [('a', 4.2, 4), ('b', 4.8, 14), ('c', 4.6, -14)], 6, 6)]
def quienes():
    """Cada uno, de entrada: primero los ojos, después entero; y los tres golpes básicos."""
    P = dict(PRADO, mira=SOL - 6, semilla=2, espera=2.0); ojos = lambda s, em: [[0, 'proxima', 60], [0, 'cineR', 4, 1, 2.0, 1.86, 34, 0], [.8, 'cineR', 14, 4, 4.9, 1.30, 42, 2.4], [s, 'emo', em]]
    g('c_soy_b', dura=4.8, clase='berserker', cosas=ojos(2.05, 'Victoria'), **P); g('c_soy_c', dura=4.8, clase='chaman', cosas=ojos(1.95, 'Orgullo'), **P)
    for n, k, sg in (('c_golpes_b', B, -1), ('c_golpes_c', CH, 1)):                                # el tótem va en la derecha: a él se lo filma por el otro lado, para que no le tape la cara
        g(n, dura=3.4, semilla=3, cosas=[[0, 'bicho', 'r', 'raton_ladron', 1.6, .9, {'vida': 30}], [0, 'bicho', 's', 'raton_ladron', 1.6, 2, {'vida': 30}], [0, 'paz', 9], [0, 'clavados', 9], [.02, 'trae', 'r', 1.75, 4], [.02, 'trae', 's', 2.2, -44*sg], [.03, 'encara', 'r'], [.04, 'cineR', 58*sg, 9, 5.6, 1.15, 42, 0], [.08, 'cineR', 40*sg, 7, 5.0, 1.15, 42, 3.2], [.10, 'pegando', True]], **{**k, 'mira': SOL - 50*sg})
def todo():
    T = {}; quienes()
    for n, L, am, k in (('c_hachas', HACHAS, [], B), ('c_rabia', RABIA, [], B), ('c_aguante', AGUANTE, [], B), ('c_vida', VIDA, AMIGOS, CH), ('c_gran', GRAN, AMIGOS, CH), ('c_agua', AGUA, AMIGOS, CH), ('c_bosque', BOSQUE, [], CH)): T[n] = sesion(n, L, CHICOS, amigos=am, semilla=4, **k)
    return T
if __name__ == '__main__':
    for n, q in todo().items(): print(n, q)
