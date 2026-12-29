"""Une los videos de la Golden Retriever hembra con las herramientas de maine_coon_pelicula/monta.py. Los guiones los escribe escenas.py.
    python3 monta.py ataques salida.mp4 [crf]      quién es y las habilidades de sus tres clases
    python3 monta.py vida salida.mp4 [crf]         lo que siente, lo que hace cuando nadie la apura y lo que lleva puesto"""
import json, os, sys
AQUI = os.path.dirname(os.path.abspath(__file__)); RAIZ = os.path.dirname(os.path.dirname(AQUI)); BASE = os.path.join(os.path.dirname(AQUI), 'maine_coon_pelicula', 'monta.py'); cual = sys.argv[1]; sys.argv = [sys.argv[0], sys.argv[2], '', *(sys.argv[3:4])]
def fuente_():
    """monta.py sin su lista de escenas (que pide los guiones del Maine Coon) y sin arrancar; sin fundido al empezar, porque el primer cuadro es la portada. Cada video con sus archivos de paso: armando dos a la vez, uno le pisaba el video al otro."""
    s = open(BASE).read().replace('/home/claude/gatos-vs-perros', RAIZ).replace('/tmp/peli/mudo.mp4', f'/tmp/peli/mudo_{cual}.mp4').replace('/tmp/peli/mezcla.wav', f'/tmp/peli/mezcla_{cual}.wav').replace('\nmain()\n', '\n').replace('if ie == 0 and i < 10', 'if ie == 0 and i < 0'); return s[:s.index('\nT = {')] + s[s.index('\nCRUZ'):]
exec(fuente_())
CASAS = {r['id']: r for r in json.load(open(os.path.join(RAIZ, 'juego/datos/habilidades.json')))['razas']}
QUE = {'toque_sanador': 'sopla pétalos, y curan', 'semilla_de_vida': 'le tira un hueso al amigo, y le crece una flor de sombrilla', 'totem_de_vida': 'planta un copihue de campana', 'circulo_ancestral': 'ocho huesos enterrados, ocho flores: limpia y protege', 'gran_espiritu': 'todo lo que enterró despierta y revive al amigo',
       'espiritu_del_rio': 'pesca un salmón con el cayado', 'lluvia_sanadora': 'dos abejorros cargan la regadera', 'ola': 'los moja y los empuja', 'torrente': 'la manguera viene con demasiada presión', 'tormenta_del_espiritu': 'tormenta de primavera',
       'raices_atrapantes': 'enredaderas de copihue: no los sueltan', 'piel_de_roble': 'se envuelve en hojas de nalca: le duele menos', 'espinas_del_bosque': 'quiscos con la flor de sombrero', 'furia_del_roble': 'el hueso más grande que enterró cae del cielo', 'bosque_vivo': '«perritos», así se llama la flor: ladran y muerden',
       'estocada': '', 'barrido': 'corta el pasto, y a todos', 'lanza_del_guardian': 'deja un camino de girasoles', 'embate_de_escudo': 'el caderazo', 'muro_de_escudos': 'nadie pasa', 'cubrir_aliado': 'lo que le pase, lo recibe ella', 'bandera_del_bando': 'el palo de mayo: ¡todos a la ronda!', 'silbato': 'de los que paran micros', 'persecucion': 'la flor va rodando adelante', 'esposas': 'una cadena de margaritas', 'orden_de_arresto': '«¡Sentado!», y queda plantado', 'redada': 'dibuja la ronda en la tierra', 'fortin': 'un girasol que hace sombra',
       'virote_certero': 'un sobre entero de semillas', 'rafaga': 'riega de lado a lado', 'disparo_doble': 'termina sentada', 'virote_perforante': 'siembra la hilera', 'disparo_de_caceria': 'se equivocó de sobre: eran ajíes', 'cepo': 'a la pata, sin mirar', 'red': 'lo que sube, baja', 'boleadora': 'con los ojos apretados', 'trampa_de_humo': 'un diente de león en la cara', 'campo_minado': 'zapatea y dispara', 'marcar_presa': 'manda al abejorro a ver', 'mordisco': 'la culata es una pala', 'persecucion_salvaje': 'la da vuelta para atrás', 'jauria': 'aguanta la respiración'}
def rama(n, casa, rotulo_):
    """El rótulo de cada habilidad de una escena, desde que se prepara hasta la que sigue."""
    NOM = {h['id'].split('__')[1]: h['nombre'] for q in CASAS[casa]['ramas'] for h in q['habilidades']}; d = e(n); h = [(c[0] - .02, next(x for x in d['cosas'] if x[1] in ('hab', 'carga') and x[0] > c[0])[2]) for c in d['cosas'] if c[1] == 'calma']
    return [(max(0, t), (h[k + 1][0] if k + 1 < len(h) else d['dura']) - .04, NOM[q], QUE.get(q, ''), rotulo_) for k, (t, q) in enumerate(h)]
def seguidas(n, L, sec):
    t = [c[0] for c in e(n)['cosas'] if c[1] == 'calma'] + [e(n)['dura']]; return [(t[i] + .15, t[i + 1] - .05, a, b, sec) for i, (a, b) in enumerate(L)]
S = 'LO QUE SIENTE'; O = 'CUANDO NADIE LA APURA'; ROPA = lambda c: [(.08, 1.06, 'Normal', '', c), (1.14, 2.16, 'Superior', '', c), (2.24, 3.26, 'Épico', '', c), (3.34, 4.3, 'Legendario', '', c)]
if cual == 'ataques':
    T = {'gh_titulo': [(.4, 4.4, 'GOLDEN RETRIEVER', 'corazón de primavera', '', 'centro', 78)], 'gh_vida': rama('gh_vida', 'golden_retriever', 'CHAMÁN · TÓTEM'), 'gh_rio': rama('gh_rio', 'golden_retriever', 'CHAMÁN · ESPÍRITUS'), 'gh_huerta': rama('gh_huerta', 'golden_retriever', 'CHAMÁN · NATURALEZA'),
         'gh_guardiana': rama('gh_guardiana', 'pastor_aleman', 'GUARDIÁN'), 'gh_bando': rama('gh_bando', 'pastor_aleman', 'GUARDIÁN'), 'gh_rastreadora': rama('gh_rastreadora', 'beagle', 'RASTREADOR'), 'gh_pelea': [(.2, 6.2, 'Jugando', 'con la cámara del juego', '', 'izq', 44)]}
    ORDEN = ['gh_titulo', 'gh_vida', 'gh_rio', 'gh_huerta', 'gh_guardiana', 'gh_bando', 'gh_rastreadora', 'gh_pelea']; MUSICA = [('titulo.ogg', 'gh_titulo', 0), ('jefe.ogg', 'gh_rio', 0)]
else:
    T = {'gh_dos': [(.2, 4.4, 'Él busca, ella entierra', '', '')], 'gh_corre': [(.2, 5.1, 'Corre, salta y frena', 'la falda es un copihue dado vuelta', '')],
         'gh_emo1': seguidas('gh_emo1', [('Se ríe', ''), ('Se enoja', 'le pisaron las flores'), ('Se pone triste', ''), ('Cariñosa', ''), ('Orgullosa', '')], S), 'gh_baile': [(.15, 3.8, 'Baila', 'cueca, con pañuelo', S)],
         'gh_ocio1': seguidas('gh_ocio1', [('Entierra un hueso', 'y se le olvida dónde'), ('Riega', 'por si acaso')], O), 'gh_ocio2': seguidas('gh_ocio2', [('Su abejorro', 'cree que ella es una flor'), ('Me quiere, no me quiere', ''), ('Un charco', '')], O),
         'gh_mapa': [(.15, 6.0, 'El mapa de sus huesos', 'cuando es Rastreador', O)], 'gh_girasol': [(.15, 6.3, 'Su girasol', 'cuando es Guardián', O)], 'gh_duerme': [(.15, 2.4, 'Se sienta', '', O), (2.6, 7.6, 'Y se duerme', '', O)],
         'gh_ropa': ROPA('CHAMÁN'), 'gh_ropa_g': ROPA('GUARDIÁN'), 'gh_ropa_r': ROPA('RASTREADOR'), 'gh_monta': [(.2, 3.2, 'Montada', '', '')]}
    ORDEN = ['gh_dos', 'gh_corre', 'gh_emo1', 'gh_baile', 'gh_ocio1', 'gh_ocio2', 'gh_mapa', 'gh_girasol', 'gh_duerme', 'gh_ropa', 'gh_ropa_g', 'gh_ropa_r', 'gh_monta']; MUSICA = [('pueblo.ogg', 'gh_dos', 0), ('montana.ogg', 'gh_ocio1', 0), ('puerto.ogg', 'gh_ropa', 0)]
def parejo(n, meta=-21.0):
    """Cuánto subir o bajar lo que suena en una escena para que quede a la altura de las demás."""
    r = subprocess.run(['ffmpeg', '-hide_banner', '-i', f'{V}/{n}.avi', '-vn', '-af', 'ebur128', '-f', 'null', '-'], capture_output=True, text=True).stderr; i = float(r[r.rindex('I:') + 2:].split('LUFS')[0]); return round(float(np.clip(10**((meta - i)/20), .45, 2.4)), 2)
if __name__ == '__main__': GAN = {n: parejo(n) for n in ORDEN}; print(GAN); main()
