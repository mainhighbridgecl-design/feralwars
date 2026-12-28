"""Une los videos del Golden Retriever con las herramientas de maine_coon_pelicula/monta.py. Los guiones los escribe escenas.py.
    python3 monta.py ataques salida.mp4 [crf]      quién es, sus quince habilidades de Chamán y lo mejor de sus otras dos clases
    python3 monta.py vida salida.mp4 [crf]         lo que siente, lo que hace cuando nadie lo apura y lo que lleva puesto"""
import json, os, sys
AQUI = os.path.dirname(os.path.abspath(__file__)); BASE = os.path.join(os.path.dirname(AQUI), 'maine_coon_pelicula', 'monta.py'); cual = sys.argv[1]; sys.argv = [sys.argv[0], sys.argv[2], '', *(sys.argv[3:4])]
def fuente():
    """monta.py sin su lista de escenas (que pide los guiones del Maine Coon) y sin arrancar; sin fundido al empezar, porque el primer cuadro es la portada."""
    s = open(BASE).read().replace('/home/claude/gatos-vs-perros', os.path.dirname(os.path.dirname(AQUI))).replace('\nmain()\n', '\n').replace('if ie == 0 and i < 10', 'if ie == 0 and i < 0'); return s[:s.index('\nT = {')] + s[s.index('\nCRUZ'):]
exec(fuente())
DATOS = json.load(open(os.path.join(os.path.dirname(os.path.dirname(AQUI)), 'juego/datos/habilidades.json'))); CASAS = {r['id']: r for r in DATOS['razas']}
QUE = {'totem_de_vida': 'el bastón echa raíces y cura a los de alrededor', 'toque_sanador': 'pone la patita y cura', 'semilla_de_vida': 'se la lanza al amigo, y florece', 'circulo_ancestral': 'limpia lo malo y protege', 'gran_espiritu': 'aúlla, y alguien le contesta: revive al amigo',
       'espiritu_del_rio': 'saca un pez viejo del río', 'lluvia_sanadora': 'una nube con cara de perro', 'ola': 'los moja y los empuja', 'torrente': 'atraviesa toda la fila', 'tormenta_del_espiritu': 'levanta el agua entera y la deja caer',
       'raices_atrapantes': 'salen de la tierra y los sujetan', 'piel_de_roble': 'se cubre de corteza: le duele menos', 'espinas_del_bosque': 'zarzas bajo los pies', 'furia_del_roble': 'cae con todo su tronco', 'bosque_vivo': 'arbolitos que pelean por él',
       'estocada': '', 'barrido': 'todos para atrás', 'lanza_arrojadiza': 'la lanza, y vuelve a su mano', 'embate_de_escudo': 'con la tabla de surf', 'muro_de_escudos': 'nadie pasa', 'fortin': 'aquí se está bien', 'silbato': '¡afuera del agua!', 'persecucion': '¡voy!', 'esposas': 'con el flotador', 'redada': '¡todos quietos!',
       'virote_certero': '', 'rafaga': '', 'disparo_de_caceria': 'se asusta de lo que hizo, y le encanta', 'cepo': '', 'boleadora': 'vacía los dos cargadores', 'campo_minado': 'gira disparando, y termina mareado', 'marcar_presa': 'primero con la nariz', 'mordisco': '', 'jauria': 'aguanta la respiración'}
def rama(n, casa, i=None):
    r = CASAS[casa]; L = r['ramas'] if i is None else [r['ramas'][i]]; NOM = {h['id'].split('__')[1]: (h['nombre'], q['nombre']) for q in L for h in q['habilidades']}; d = e(n); h = [(c[0] - .02, c[2]) for c in d['cosas'] if c[1] == 'calma' for c in [next(x for x in d['cosas'] if x[1] in ('hab', 'carga') and x[0] > c[0])]]
    CL = {'pastor_aleman': 'GUARDIÁN', 'beagle': 'RASTREADOR'}.get(casa); return [(max(0, t), (h[k + 1][0] - .16 if k + 1 < len(h) else d['dura']) - .04, NOM[q][0], QUE[q], CL or 'CHAMÁN · ' + NOM[q][1].upper()) for k, (t, q) in enumerate(h)]
def seguidas(n, L, sec):
    """Los rótulos de una escena con varias cosas seguidas: (nombre, explicación); el segundo en que parte cada una sale del guion."""
    t = [c[0] for c in e(n)['cosas'] if c[1] == 'calma'] + [e(n)['dura']]; return [(t[i] + .15, t[i + 1] - .05, a, b, sec) for i, (a, b) in enumerate(L)]
S = 'LO QUE SIENTE'; O = 'CUANDO NADIE LO APURA'; ROPA = lambda c: [(.08, 1.06, 'Normal', '', c), (1.14, 2.16, 'Superior', '', c), (2.24, 3.26, 'Épico', '', c), (3.34, 4.3, 'Legendario', '', c)]
if cual == 'ataques':
    T = {'g_titulo': [(.4, 4.4, 'GOLDEN RETRIEVER', 'el que trae todo de vuelta', '', 'centro', 78)], 'g_totem': rama('g_totem', 'golden_retriever', 0), 'g_rio': rama('g_rio', 'golden_retriever', 1), 'g_bosque': rama('g_bosque', 'golden_retriever', 2),
         'g_guardian': rama('g_guardian', 'pastor_aleman'), 'g_rastreador': rama('g_rastreador', 'beagle'), 'g_pelea': [(.2, 7.1, 'Jugando', 'con la cámara del juego', '', 'izq', 44)]}
    ORDEN = ['g_titulo', 'g_totem', 'g_rio', 'g_bosque', 'g_guardian', 'g_rastreador', 'g_pelea']; MUSICA = [('titulo.ogg', 'g_titulo', 0), ('jefe.ogg', 'g_totem', 0)]
else:
    T = {'g_corre': [(.2, 5.1, 'Corre, salta y frena', 'las orejas llegan después que él', '')],
         'g_emo1': seguidas('g_emo1', [('Se ríe', 'con la guata'), ('Intenta enojarse', 'no le sale, y pide perdón'), ('Se pone triste', 'cuando lo reviven'), ('Orgulloso', 'su bastón se acuerda de cuando era árbol')], S), 'g_baile': [(.15, 3.8, 'Baila', '', S)],
         'g_ocio1': seguidas('g_ocio1', [('Se sacude', ''), ('Busca al dueño', 'de cada cosa perdida')], O), 'g_ocio2': seguidas('g_ocio2', [('¿Me lo tiras?', 'ofrece su palo a quien haya'), ('Una mariposa', 'en la nariz')], O), 'g_juega': [(.15, 3.0, '¡A jugar!', '', O)],
         'g_pato': [(.15, 5.0, 'Su pato de madera', 'cuando es Rastreador', O)], 'g_duerme': [(.15, 2.4, 'Se sienta', '', O), (2.6, 7.6, 'Y se duerme', 'sueña que persigue algo', O)],
         'g_ropa': ROPA('CHAMÁN'), 'g_ropa_g': ROPA('GUARDIÁN'), 'g_ropa_r': ROPA('RASTREADOR'), 'g_monta': [(.2, 3.2, 'Montado', '', '')]}
    ORDEN = ['g_corre', 'g_emo1', 'g_baile', 'g_ocio1', 'g_ocio2', 'g_juega', 'g_pato', 'g_duerme', 'g_ropa', 'g_ropa_g', 'g_ropa_r', 'g_monta']; MUSICA = [('pueblo.ogg', 'g_corre', 0), ('montana.ogg', 'g_ocio1', 0), ('puerto.ogg', 'g_ropa', 0)]
def parejo(n, meta=-21.0):
    """Cuánto subir o bajar lo que suena en una escena para que quede a la altura de las demás."""
    r = subprocess.run(['ffmpeg', '-hide_banner', '-i', f'{V}/{n}.avi', '-vn', '-af', 'ebur128', '-f', 'null', '-'], capture_output=True, text=True).stderr; i = float(r[r.rindex('I:') + 2:].split('LUFS')[0]); return round(float(np.clip(10**((meta - i)/20), .45, 2.4)), 2)
if __name__ == '__main__': GAN = {n: parejo(n) for n in ORDEN}; print(GAN); main()
