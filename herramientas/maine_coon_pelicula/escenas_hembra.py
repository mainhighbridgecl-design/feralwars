"""Los guiones de la Maine Coon hembra (los deja en /tmp/peli/e): ella y él parados juntos, sus ataques y lo que siente. Se filman con filma.sh y los une monta_hembra.py.
En el juego sigue apagada: peli.gd la prende solo si el guion dice «sexo hembra» o «hembras»."""
import json, os
E = '/tmp/peli/e/'; os.makedirs(E, exist_ok=True)
def g(nombre, **k): json.dump({'nombre': nombre, 'sexo': 'hembra', 'hembras': True, **k}, open(f'{E}{nombre}.json', 'w'), ensure_ascii=False)
PLAZA = dict(lugar=[218, 531], hora=.15, mira=180, semilla=2); PRADO = dict(lugar=[543, 275], hora=.33, mira=60)

# ------------------------------------------------------------------ los dos parados juntos, y la fila con las demás razas
def con_el(x, z=0, mira=180): return [0, 'amigo', 'Él', 'gato_maine_coon', 'macho', 'S', x, z, mira]
g('h_juntos', dura=5.6, espera=3.6, ropa='S', cosas=[[0, 'proxima', 60], con_el(-1.72), [0, 'cine', 196, 5, 6.4, 1.10, 36, 0, .86], [.03, 'cine', 178, 3, 5.5, 1.16, 36, 5.2, .86], [1.3, 'emo', 'Risa']], **PLAZA)
g('h_camara', dura=4.6, espera=3.6, ropa='S', cam=0, cosas=[[0, 'proxima', 60], con_el(1.72, 0, 0), [0, 'juego'], [1.6, 've', 0], [1.6, 'amigo_ve', 'Él', 0, 3.0], [3.4, 've'], [3.4, 'amigo_ve', 'Él']], **{**PLAZA, 'lugar': [218, 526], 'mira': 0})          # mirando al fondo de la plaza: así el sol les da en la espalda
R = [('gato_siames', 'hembra'), ('gato_angora', 'hembra'), None, ('gato_maine_coon', 'macho'), ('gato_gato_rubio', 'hembra'), ('gato_gato_negro', 'macho')]; X = [2.85, 1.55, 0, -1.55, -3.0, -4.2]
g('h_fila', dura=1.0, espera=2.5, ropa='S', cosas=[[0, 'proxima', 60]] + [[0, 'amigo', f'a{i}', r[0], r[1], 'S', X[i], 0, 180] for i, r in enumerate(R) if r] + [[0, 'cine', 180, 0, 11.4, 1.18, 30, 0, .70]], **PLAZA)

# ------------------------------------------------------------------ quién es
g('h_titulo', dura=4.6, espera=2.0, ropa='S', cosas=[[0, 'cine', 158, 9, 4.0, 1.06, 40, 0], [.03, 'cine', 206, 4, 3.1, 1.12, 40, 3.7], [2.7, 'emo', 'Orgullo']], **{**PLAZA, 'lugar': [214, 522]})
g('h_corre', dura=5.2, ropa='S', cosas=[[0, 'cine', 25, 8, 4.4, 1.15, 42, 0], [0, 've', 150], [.1, 'cine', 70, 8, 5.2, 1.45, 42, 1.4], [1.6, 'cine', 62, 8, 4.6, 1.1, 42, 1.0], [1.2, 'salta'], [2.2, 've', 60], [2.6, 'cine', 28, 7, 3.4, 1.0, 42, 2.2], [3.8, 've']], **{**PRADO, 'mira': 180})
barra = ['corte_del_rey', 'torbellino_de_acero', 'rugido', 'salto_aplastante']
g('h_pelea', dura=7.4, nivel=16, hud=True, incl=-12, dist=3.7, cam=-26, barra=barra, semilla=3, espera=5.0, esconde=['PanelChat', 'Bendiciones', 'Caja', 'Aventura', 'Nombre', 'Clase'], ropa='S',
  cosas=[[0, 'juego'], [0, 'bicho', 'r1', 'raton_ladron', 3.2, .5, {'vida': 1.6}], [0, 'bicho', 'e', 'erizo', 4.4, 2.6, {'vida': .55}], [0, 'bicho', 'r2', 'raton_ladron', 5.0, .4, {'vida': 1.6}],
  [.35, 'caza', True], [2.7, 'caza', False], [2.7, 'encara'], [2.73, 'hab', 'torbellino_de_acero'], [1.0, 'giracam', 52, 5.0], [4.75, 'caza', True], [5.5, 'caza', False], [5.5, 'encara'], [5.53, 'hab', 'corte_del_rey'], [6.6, 'caza', True]], **PRADO)
g('h_golpes', dura=3.7, espera=2.5, ropa='S', semilla=3, cosas=[[0, 'bicho', 'r', 'oso_nieves', 1.6, .9, {'vida': 30, 'quieto': 1}], [.02, 'trae', 'r', 2.2, 0], [.03, 'encara', 'r'], [.04, 'cineR', 74, 8, 5.0, 1.05, 42, 0], [.08, 'cineR', 48, 6, 4.3, 1.08, 42, 3.4], [.30, 'pegando', True]], **PRADO)

# ------------------------------------------------------------------ las quince habilidades
def sesion(nombre, L, bichos, **k):
    cosas = [[0, 'bicho', b[0], b[1], *b[2:5], {'vida': 30}] for b in bichos]; t = .25
    for hab, dur, cam, pone in L:
        cosas += [[t, 'calma'], [t, 'lleva', 0, 0]] + [[t + .001*i, 'trae', p[0], p[1], p[2]] for i, p in enumerate(pone)] + [[t + .01, 'mira', k['mira']], [t + .02, 'cineR', *cam[0], 0], [t + .05, 'cineR', *cam[1], dur*.9], [t + .18, 'hab', hab]]; t += dur
    g(nombre, dura=round(t + .05, 2), cosas=cosas, **k); return t
atras = lambda g1, g2, d=4.1, a=16, f=46: ([180 + g1, a, d, .95, f], [180 + g2, a - 3, d - .5, .95, f])
frente = lambda g1, g2, d=3.7, a=7, f=44: ([g1, a, d, 1.05, f], [g2, a, d - .5, 1.05, f])
lado = lambda g1, g2, d=4.2, a=9, f=44, y=1.08: ([g1, a, d, y, f], [g2, a - 2, d - .5, y, f])
A = [('tajo_giratorio', 1.45, atras(-35, -15), [('a', 1.7, -35), ('b', 1.6, 40), ('c', 2.2, 5)]), ('embestida', 1.45, lado(62, 96, 5.0, 8), [('a', 3.6, 0), ('b', 2.6, 60), ('c', 3.0, -70)]), ('estocada_del_leon', 1.45, lado(92, 74, 4.3, 7), [('a', 2.3, 0), ('b', 3.4, 60), ('c', 3.4, -60)]),
     ('golpe_partidor', 1.65, lado(62, 42, 4.3, 8), [('a', 2.0, 0), ('b', 2.6, 70), ('c', 2.6, -60)]), ('corte_del_rey', 1.75, atras(-20, 10), [('a', 1.9, 0), ('b', 2.1, 42), ('c', 2.1, -42)])]
sesion('h_mandoble', A, [('a', 'mapache', 3, 1), ('b', 'raton_ladron', 4, 2), ('c', 'raton_ladron', 2, 3)], lugar=[549, 281], hora=.33, ropa='S', mira=60, semilla=4)
B = [('grito_de_guerra', 1.6, lado(62, 48), [('a', 2.6, 14), ('b', 2.8, -24)]), ('muro_de_acero', 1.75, lado(-60, -44, 4.3), [('a', 2.5, 16), ('b', 2.7, -20)]), ('golpe_de_pomo', 1.4, lado(98, 80, 3.8, 8), [('a', 1.6, 0), ('b', 4.6, -30)]),
     ('segundo_aliento', 1.85, frente(20, 5, 3.3), [('a', 6.5, 150), ('b', 6.5, -150)]), ('fortaleza', 1.75, lado(50, 32, 4.2), [('a', 2.5, 16), ('b', 2.7, -22)])]
sesion('h_defensa', B, [('a', 'mapache', 3, 1), ('b', 'raton_ladron', 4, 2)], lugar=[1511, 671], hora=.33, ropa='E', mira=60, semilla=5, nubes=.5)
C = [('rugido', 1.8, ([34, 4, 5.9, 1.70, 44], [22, 2, 5.3, 1.70, 44]), [('a', 3.6, 62), ('b', 4.0, -58)]), ('salto_aplastante', 1.6, lado(62, 80, 5.2, 8), [('a', 2.4, 0), ('b', 3.2, -80)]), ('tajo_doble', 1.4, lado(98, 78, 4.2, 8), [('a', 1.9, 0), ('b', 3.4, -60)]),
     ('torbellino_de_acero', 2.4, atras(-30, 20, 4.7, 16), [('a', 2.0, 25), ('b', 2.0, -60)]), ('furia_del_bosque', 2.5, frente(28, 2, 4.0), [('a', 6.0, 120), ('b', 6.0, -120)])]
t = sesion('h_furia', C, [('a', 'oso_nieves', 3, 1), ('b', 'cabra_montes', 4, 2)], lugar=[543, 275], hora=.43, ropa='L', mira=60, semilla=6, nubes=.3)
d = json.load(open(E + 'h_furia.json')); d['cosas'] += [[t, 'saca', 'b'], [t, 'trae', 'a', 2.3, 0], [t, 'encara', 'a'], [t + .02, 'cineR', 100, 9, 4.8, 1.0, 46, 0], [t + .05, 'cineR', 74, 7, 4.3, 1.0, 46, 2.6], [t + .1, 'caza', True]]; d['dura'] = round(t + 2.7, 2); json.dump(d, open(E + 'h_furia.json', 'w'))

# ------------------------------------------------------------------ lo que siente
P = dict(lugar=[214, 522], hora=.15, ropa='S', mira=180, semilla=2, espera=2.0)
def cam(t, a, b=None, d=0): return [[t, 'cine', *a, 0]] + ([[t + .03, 'cine', *b, d]] if b else [])
def escena(nombre, L, **k):
    """L: (qué, cuánto dura, cámara al empezar, cámara al terminar)"""
    c = []; t = 0.0
    for q, dur, a, b in L: c += [[t, 'calma']] + cam(t, a, b, dur - .1) + [[t + .06, *(q if isinstance(q[0], str) else ())] if isinstance(q, (list, tuple)) else [t + .06, 'emo', q]]; t += dur
    g(nombre, dura=round(t, 2), cosas=c, **{**P, **k}); return t
escena('h_emo1', [('Sorpresa', 1.75, [212, 5, 3.0, 1.15, 38], [206, 4, 2.7, 1.2, 38]), ('Enojo', 2.4, [196, 5, 3.0, 1.1, 38], [190, 4, 2.7, 1.12, 38]), ('Risa', 2.55, [222, 6, 3.1, 1.1, 38], [214, 5, 2.7, 1.15, 38]), ('Orgullo', 3.0, [204, 2, 3.4, 1.05, 38], [198, 3, 3.0, 1.1, 38]), ('Tristeza', 3.7, [204, 4, 3.0, 1.1, 38], [198, 3, 2.6, 1.1, 38])])
c = [[0, 'amigo', 'Luna', 'gato_maine_coon', 'macho', 'E', -.2, 5.4, 180]] + cam(0, [62, 7, 4.9, 1.05, 40], [74, 6, 4.3, 1.08, 40], 3.6) + [[.02, 'foco', 'Luna', .5], [.05, 'amigo_ve', 'Luna', 180, 2.6], [1.42, 'amigo_ve', 'Luna'], [1.43, 'amigo_mira', 'Luna', 174]] + cam(4.0, [80, 6, 3.9, 1.12, 38], [88, 5, 3.4, 1.15, 38], 3.4) + [[4.05, 'emo', 'Carino'], [4.45, 'amigo_emo', 'Luna', 'Carino']]
g('h_emo2', dura=7.5, cosas=c, **{**P, 'mira': 0})
escena('h_ocio1', [('Se_lame', 3.65, [208, 4, 2.9, 1.1, 38], [202, 4, 2.6, 1.15, 38]), ('Se_afila', 3.25, [222, 6, 3.4, 1.0, 38], [214, 6, 3.0, 1.0, 38]), ('Acecha', 5.25, [214, 8, 3.8, .85, 38], [204, 8, 3.4, .85, 38])])
escena('h_ocio2', [('Caja', 6.7, [204, 8, 4.3, 1.02, 38], [196, 6, 3.8, 1.0, 38])])
c = cam(0, [206, 7, 4.2, 1.0, 38], [214, 6, 3.8, 1.0, 38], 4.4) + [[.05, 'emo', 'Baile']]
g('h_baile', dura=4.6, cosas=c, **P)
c = [[0, 'ropa', 'N']] + cam(0, [140, 7, 3.9, 1.0, 40], [214, 6, 3.6, 1.0, 40], 6.6) + [[1.4, 'ropa', 'S'], [2.8, 'ropa', 'E'], [4.2, 'ropa', 'L'], [5.6, 'ropa', '0']]
g('h_ropa', dura=7.0, cosas=c, **{**P, 'ropa': 'N'})

# ------------------------------------------------------------------ fotos para la lámina (lamina_hembra.py): muestra.sh e/f_x.json 0.6 1 salida ANCHOxALTO
FO = dict(lugar=[218, 531], hora=.15, mira=180, semilla=2, espera=3.2, dura=1.4, msaa=2)
def foto(n, *c, ropa='S', extra=(), **k): g('f_' + n, ropa=ropa, cosas=[[0, 'proxima', 60], *extra, [0, 'cine', *c]], **{**FO, **k})
foto('dos', 180, 1, 7.4, 1.16, 30, 0, .86, extra=[con_el(-1.72)])
g('f_juego', ropa='S', cosas=[[0, 'proxima', 60], con_el(1.72, 0, 0), [0, 'juego']], **{**FO, 'lugar': [218, 531], 'mira': 0})
foto('frente', 194, 4, 4.7, 1.10, 32, 0); foto('atras', 200, 7, 4.8, 1.08, 32, 0, mira=0); foto('cara', 200, 3, 2.35, 1.58, 30, 0); foto('nada', 196, 4, 4.7, 1.10, 32, 0, ropa='0')
foto('normal', 200, 4, 4.7, 1.10, 32, 0, ropa='N'); foto('epico', 200, 4, 4.7, 1.10, 32, 0, ropa='E'); foto('legendario', 200, 4, 4.7, 1.10, 32, 0, ropa='L'); foto('espalda_leg', 200, 8, 4.8, 1.08, 32, 0, ropa='L', mira=0)
print('ok')
