"""Escribe los guiones de la película de la Golden Retriever hembra en /tmp/peli/e. Los lee maine_coon_pelicula/peli.gd. Las ayudas (sesion, escena, cámaras) son las de la del macho
(../golden_retriever_pelicula/escenas.py); lo que se filma es de ella. Ver LEEME.md."""
import importlib.util, os
AQUI = os.path.dirname(os.path.abspath(__file__)); sp = importlib.util.spec_from_file_location('peli_del_macho', os.path.join(os.path.dirname(AQUI), 'golden_retriever_pelicula', 'escenas.py')); E = importlib.util.module_from_spec(sp); sp.loader.exec_module(E)
E.YO = dict(raza='perro_golden_retriever', sexo='hembra', ropa='S'); g, sesion, escena, atras, frente, lado, LEJOS, UNO, TRES, NADIE, PRADO, SOL, P, CHICOS = E.g, E.sesion, E.escena, E.atras, E.frente, E.lado, E.LEJOS, E.UNO, E.TRES, E.NADIE, E.PRADO, E.SOL, E.P, E.CHICOS
PRADO, P = ({**q, 'nubes': .10} for q in (PRADO, P))                                            # ella es de primavera: cielo despejado (y DESFASE en filma.sh, ver LEEME.md)
def amigos(otra): return [[0, 'amigo', n, 'perro_golden_retriever', s, 'S', dx, -12, 0, False, [], cl] for n, s, cl, dx in (('Bruno', 'macho', '', -2), ('Lila', 'hembra', otra, 2))]      # el macho, y ella misma con otra clase
def cambia(L): return [tuple([(('Lila' if a[0] == 'Tomi' else a[0]), *a[1:]) for a in x] if isinstance(x, list) and x and isinstance(x[0], tuple) and x[0][0] in ('Bruno', 'Tomi') else x for x in q) for q in L]
VIDA = cambia([('toque_sanador', 1.9, lado(-78, -62, 5.4, 7, 42, 1.1, .8), LEJOS, [], [('Bruno', 1.9, 0, 180), ('Tomi', 14, 180, 0)], .95),
         ('semilla_de_vida', 2.4, lado(-72, -58, 7.2, 7, 46, 1.35, 1.5), LEJOS, [], [('Bruno', 3.6, 4, 180), ('Tomi', 14, 180, 0)]),
         ('totem_de_vida', 2.8, frente(-66, -48, 7.0, 11, 46, 1.05), LEJOS, [], [('Bruno', 2.5, 84, -50), ('Tomi', 2.6, -84, 50)]),
         ('circulo_ancestral', 2.6, ([-58, 22, 8.0, .9, 46], [-42, 25, 7.6, .8, 46]), LEJOS, [], [('Bruno', 2.6, 80, 0), ('Tomi', 2.6, -90, 0)]),
         ('gran_espiritu', 3.4, ([-46, 3, 8.4, 2.5, 50], [-32, 1, 9.8, 3.0, 52]), LEJOS, [], [('Bruno', 3.0, 84, -60), ('Tomi', 3.0, -84, 60)])])
RIO = cambia([('espiritu_del_rio', 1.9, lado(-76, -64, 6.9, 9, 48, 1.1, 2.2), UNO(4.6), [], NADIE),
       ('lluvia_sanadora', 2.8, lado(-148, -134, 7.0, 0, 50, 2.05, 1.8), LEJOS, [], [('Bruno', 3.1, 14, 180), ('Tomi', 4.8, 22, 160)]),
       ('ola', 2.0, lado(-60, -46, 6.8, 13, 48, .95, 1.5), TRES(3.0), [], NADIE),
       ('torrente', 2.0, lado(-66, -52, 7.4, 9, 50, 1.1, 2.4), [('a', 4.0, 0), ('b', 5.6, 2), ('c', 7.0, -2)], [], NADIE),
       ('tormenta_del_espiritu', 2.7, lado(-64, -48, 9.2, 14, 52, 1.7, 2.2), TRES(4.4), [], NADIE)])
HUERTA = [('raices_atrapantes', 2.3, lado(-60, -46, 7.0, 13, 46, .9, 1.7), TRES(4.0)),
          ('piel_de_roble', 2.0, frente(-34, -12, 4.8, 8, 42), UNO(3.4, 20)),
          ('espinas_del_bosque', 2.1, lado(-62, -48, 6.8, 13, 46, .85, 1.7), TRES(4.2)),
          ('furia_del_roble', 2.2, lado(-64, -50, 7.6, 13, 48, 1.4, 1.0), [('a', 2.0, 24), ('b', 2.1, -80), ('c', 2.2, 120)]),
          ('bosque_vivo', 3.3, lado(-52, -34, 8.6, 14, 50, 1.2, 1.6), TRES(3.6))]
GUARDIANA = cambia([('estocada', 1.4, lado(-52, -40, 5.2, 9, 42, 1.05, .6), UNO(2.1)),
            ('barrido', 1.6, frente(-30, -12, 5.6, 14), [('a', 1.8, 0), ('b', 1.8, 60), ('c', 1.8, -62)]),
            ('lanza_del_guardian', 2.4, lado(-62, -48, 8.4, 11, 50, 1.0, 2.6), [('a', 3.6, 0), ('b', 5.6, 3), ('c', 7.4, -2)], [], NADIE),
            ('embate_de_escudo', 1.5, lado(56, 42, 5.4, 9, 42, 1.05, .6), UNO(1.7)),
            ('silbato', 1.7, lado(-48, -34, 6.0, 8, 43, 1.05, 1.2), UNO(2.6)),
            ('persecucion', 1.6, lado(-62, -52, 8.0, 11, 48, 1.0, 2.2), UNO(5.6)),
            ('esposas', 1.9, lado(-56, -44, 6.6, 10, 45, 1.0, 1.5), UNO(3.2)),
            ('orden_de_arresto', 2.4, lado(-58, -44, 7.2, 10, 45, 1.05, 1.7), UNO(3.6)),
            ('redada', 2.1, frente(-34, -10, 6.8, 17, 46), [('a', 2.2, 30), ('b', 2.3, -80), ('c', 2.4, 150)]),
            ('fortin', 3.4, ([-40, 10, 7.8, 1.45, 48], [-12, 7, 6.8, 1.55, 48]), LEJOS, [], [('Bruno', 2.2, 95, -40), ('Tomi', 2.2, -95, 40)])])
BANDO = cambia([('muro_de_escudos', 2.2, frente(-30, -8, 6.6, 9, 44), UNO(4.2, 14)),
        ('cubrir_aliado', 1.9, lado(-60, -44, 6.0, 8, 44, 1.05, 1.1), LEJOS, [], [('Bruno', 3.0, 0, 180), ('Tomi', 14, 180, 0)]),
        ('bandera_del_bando', 3.2, ([-44, 9, 7.8, 1.40, 48], [-16, 8, 7.2, 1.45, 48]), LEJOS, [], [('Bruno', 2.4, 95, -40), ('Tomi', 2.4, -95, 40)])])                                                     # aparte: la bandera dura, y tapaba todo lo que venía después
RASTREADORA = [('virote_certero', 1.4, lado(-50, -38, 5.6, 9, 44, 1.05, .8), TRES(2.8)),
              ('rafaga', 1.6, lado(48, 36, 5.6, 9, 44, 1.05, .8), UNO(3.4)),
              ('disparo_doble', 1.8, lado(-56, -42, 6.0, 9, 44, 1.0, .6), [('a', 2.4, 0), ('b', 2.8, -18), ('c', 2.9, 18)]),
              ('virote_perforante', 1.7, lado(-62, -48, 7.0, 12, 48, .95, 2.2), [('a', 2.6, 0), ('b', 4.2, 2), ('c', 5.8, -2)]),
              ('disparo_de_caceria', 1.9, lado(-54, -40, 6.6, 11, 46, 1.0, 1.2), TRES(3.6)),
              ('cepo', 1.6, frente(-32, -16, 4.8, 7, 42), UNO(4.0)),
              ('red', 2.1, lado(-58, -44, 7.4, 10, 50, 1.4, 2.0), TRES(4.0)),
              ('boleadora', 1.6, frente(24, 8, 4.8, 7, 42), UNO(4.2)),
              ('trampa_de_humo', 2.2, lado(-60, -46, 6.8, 8, 46, 1.15, 2.0), UNO(4.0)),
              ('campo_minado', 2.7, ([-20, 18, 7.0, 1.0, 46], [10, 16, 6.4, 1.0, 46]), [('a', 3.0, 40), ('b', 3.0, -70), ('c', 3.2, 170)]),
              ('marcar_presa', 1.9, frente(-30, -14, 4.6, 6, 40), UNO(6.0, 4)),
              ('mordisco', 1.3, lado(50, 38, 5.0, 9, 42, 1.05, .5), UNO(1.6)),
              ('persecucion_salvaje', 1.9, lado(-56, -44, 6.6, 8, 48, 1.0, 1.8), UNO(5.0)),
              ('jauria', 2.0, lado(-44, -34, 5.2, 6, 42, 1.0, .7), UNO(8.0), [], [], .95)]
def lo_demas():
    g('gh_titulo', dura=4.8, cosas=[[0, 'proxima', 60], [0, 'cineR', 6, 1, 2.0, 1.52, 34, 0], [.8, 'cineR', 14, 4, 4.4, 1.05, 40, 2.4], [2.0, 'emo', 'Saludo']], **{**P, 'espera': 3.4})      # a esa altura el abejorro no le tapa el ojo
    g('gh_corre', dura=5.4, cosas=[[0, 'lleva', 4, 5], [0, 'cine', SOL + 14, 7, 5.6, 1.05, 42, 0], [0, 've', 206], [.05, 'cine', SOL - 10, 7, 5.6, 1.15, 42, 2.2], [1.15, 'salta'], [2.35, 've', SOL - 6], [2.5, 'cine', SOL - 6, 10, 4.9, 1.0, 42, 2.0], [4.15, 've']], **{**PRADO, 'mira': 206, 'espera': 1.0, 'semilla': 2})
    g('gh_pelea', dura=6.4, nivel=16, hud=True, incl=-19, dist=5.3, cam=-34, barra=['ola', 'raices_atrapantes', 'espiritu_del_rio', 'totem_de_vida'], semilla=3, espera=5.0, esconde=['PanelChat', 'Bendiciones', 'Caja', 'Aventura', 'Nombre', 'Clase'], mira=292,
      cosas=[[0, 'juego'], [0, 'bicho', 'r1', 'cabra_montes', -4.4, 2.6, {'vida': 1.8}], [0, 'bicho', 'e', 'erizo', -5.0, -.6, {'vida': 2.5}], [0, 'bicho', 'r2', 'raton_ladron', -6.2, 1.2, {'vida': 2.2}],
      [0, 'clavados', 1.9], [.10, 'pegando', True], [2.0, 'pegando', False], [2.0, 'encara'], [2.03, 'hab', 'raices_atrapantes'], [1.0, 'giracam', -14, 5.0], [3.7, 'pegando', True], [4.5, 'pegando', False], [4.5, 'encara'], [4.53, 'hab', 'ola'], [5.7, 'pegando', True]], **PRADO)
    escena('gh_emo1', [('Risa', 2.4, [-10, 5, 3.9, 1.00, 38], [-4, 4, 3.4, 1.05, 38]), ('Enojo', 2.7, [12, 5, 3.9, 1.00, 38], [4, 4, 3.4, 1.05, 38]), ('Tristeza', 3.5, [-10, 6, 3.9, .85, 40], [-4, 5, 3.6, .80, 40]), ('Carino', 3.3, [10, 4, 3.6, 1.05, 38], [2, 3, 3.1, 1.10, 38]), ('Orgullo', 3.0, [16, 4, 4.4, 1.10, 40], [4, 3, 3.9, 1.15, 40])])
    escena('gh_baile', [('Baile', 3.9, [-10, 7, 5.0, 1.10, 40], [6, 6, 4.5, 1.12, 40])])
    escena('gh_ocio1', [('Entierra', 7.5, [-22, 8, 4.6, .80, 40], [-4, 6, 4.0, .90, 38]), ('Riega', 4.7, [-26, 7, 4.4, .85, 40], [-10, 6, 3.9, .90, 38])])
    escena('gh_ocio2', [('Abejorro', 5.0, [-10, 5, 3.6, 1.15, 38], [2, 4, 2.9, 1.25, 36]), ('Deshoja', 5.5, [8, 5, 3.7, 1.05, 38], [-4, 4, 3.2, 1.10, 38]), ('Charco', 3.7, [-18, 7, 4.8, .85, 40], [-6, 6, 4.3, .85, 40])])
    escena('gh_mapa', [('Mapa', 6.3, [-12, 5, 4.3, 1.22, 38], [8, 4, 3.9, 1.30, 38])], clase='rastreador')
    escena('gh_girasol', [('Girasol', 6.5, [18, 5, 4.6, 1.00, 40], [4, 4, 4.0, 1.05, 40])], clase='guardian')
    c = [[.05, 'quieto', 34.5], [0, 'cineR', 10, 7, 4.9, .80, 38, 0], [.03, 'cineR', 6, 7, 4.5, .70, 38, 2.2], [2.5, 'cineR', 24, 9, 4.4, .50, 38, 0], [2.53, 'cineR', 8, 8, 3.8, .45, 38, 5.0], [2.4, 'quieto', 91.0]]
    g('gh_duerme', dura=8.0, cosas=c, **P)
    for cl, n in (('', 'gh_ropa'), ('guardian', 'gh_ropa_g'), ('rastreador', 'gh_ropa_r')):
        g(n, dura=4.4, cosas=[[0, 'proxima', 60], [0, 'ropa', 'N'], [0, 'cineR', -40, 7, 5.0, 1.05, 40, 0], [.03, 'cineR', 22, 6, 4.6, 1.05, 40, 4.2], [1.1, 'ropa', 'S'], [2.2, 'ropa', 'E'], [3.3, 'ropa', 'L']], **{**P, 'ropa': 'N', **(dict(clase=cl) if cl else {})})
    g('gh_dos', dura=4.6, cosas=[[0, 'proxima', 60], [0, 'amigo', 'Bruno', 'perro_golden_retriever', 'macho', 'S', -.62, -1.53, SOL, False, [], ''], [0, 'cineR', 14, 4, 5.9, 1.10, 40, 0, -.35], [.03, 'cineR', -6, 4, 5.3, 1.12, 40, 4.2, -.35], [.5, 'emo', 'Carino']], **{**P, 'espera': 3.4})
    g('gh_monta', dura=3.4, ropa='E', antes=[[0, 'monta', 'lobo']], cosas=[[0, 'lleva', 4, 5], [0, 'cine', SOL + 4, 7, 6.4, 1.45, 42, 0], [.03, 'cine', SOL + 52, 8, 5.8, 1.45, 42, 3.2], [0, 've', 206]], **{**PRADO, 'mira': 206, 'espera': 1.0, 'semilla': 2})
SESIONES = (('gh_vida', VIDA, amigos('guardian'), {}), ('gh_rio', RIO, amigos('guardian'), {}), ('gh_huerta', HUERTA, [], {}), ('gh_guardiana', GUARDIANA, amigos('rastreador'), dict(clase='guardian')), ('gh_bando', BANDO, amigos('rastreador'), dict(clase='guardian')), ('gh_rastreadora', RASTREADORA, [], dict(clase='rastreador')))
if __name__ == '__main__':
    for n, L, am, k in SESIONES: print(n, sesion(n, L, CHICOS, amigos=am, **{**PRADO, 'semilla': 4, **k}))
    lo_demas()
