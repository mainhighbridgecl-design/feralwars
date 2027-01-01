"""Une los videos del Labrador con las herramientas de maine_coon_pelicula/monta.py. Los guiones los escribe escenas.py.
    python3 monta.py brujo|chaman|rastreador|vida salida.mp4 [crf]"""
import json, os, sys
AQUI = os.path.dirname(os.path.abspath(__file__)); RAIZ = os.path.dirname(os.path.dirname(AQUI)); BASE = os.path.join(os.path.dirname(AQUI), 'maine_coon_pelicula', 'monta.py'); cual = sys.argv[1]; sys.argv = [sys.argv[0], sys.argv[2], '', *(sys.argv[3:4])]
def fuente_():
    """monta.py sin su lista de escenas y sin arrancar; sin fundido al empezar, porque el primer cuadro es la portada. Cada video con sus archivos de paso."""
    s = open(BASE).read().replace('/home/claude/gatos-vs-perros', RAIZ).replace('/tmp/peli/mudo.mp4', f'/tmp/peli/mudo_{cual}.mp4').replace('/tmp/peli/mezcla.wav', f'/tmp/peli/mezcla_{cual}.wav').replace('\nmain()\n', '\n').replace('if ie == 0 and i < 10', 'if False and i < 10')
    a = s.index("T = {'titulo'"); b = s.index('ORDEN = ['); s = s[:a] + s[b:]; a = s.index('ORDEN = ['); b = s.index('CRUZ ='); return s[:a] + s[b:]
exec(fuente_())
CASAS = {r['id']: r for r in json.load(open(os.path.join(RAIZ, 'juego/datos/habilidades.json')))['razas']}
QUE = {'orbe_sombrio': 'se le escapa un eructo de noche', 'garras_del_abismo': 'escarba, y sale lo que enterró', 'rayo_oscuro': 'toda la luz que se comió', 'vacio': 'su plato no tiene fondo', 'eclipse': 'se come la luna de a mordiscos',
       'maldicion_de_pulgas': 'se sacude, y cambian de perro', 'mirada_de_piedra': 'la de cuando hay pollo en la mesa', 'mal_de_ojo': 'le echa el ojo, con hambre', 'plaga': 'la olla de la abuela', 'maldicion_ancestral': 'lee la página que no se comió',
       'hueso_fantasma': 'y el cachorro lo va a buscar', 'sello_de_piedra': 'se sienta con toda la panza', 'espiritu_guardian': 'el cachorro al que le convidó', 'aullido_fantasma': 'lo que ruge es la panza', 'manada_espectral': '¡a comer!',
       'totem_de_vida': 'abajo, él de cachorro', 'toque_sanador': 'con luna en las almohadillas', 'semilla_de_vida': 'le planta una galleta en la cabeza', 'circulo_ancestral': 'la luna, según cuánto le faltaba', 'gran_espiritu': 'aúlla él mismo, enorme',
       'espiritu_del_rio': 'el pescado que se comió', 'lluvia_sanadora': 'llueve tibio y salen hongos', 'ola': 'se sacude el agua de encima', 'torrente': 'abre la llave del patio', 'tormenta_del_espiritu': 'se le cae la luna al agua',
       'raices_atrapantes': 'escarba acá, salen allá', 'piel_de_roble': 'se pone lo que tiene enterrado', 'espinas_del_bosque': 'hongos, y abajo dientes', 'furia_del_roble': 'el hueso que nunca le contó a nadie', 'bosque_vivo': 'a sombrerazos',
       'virote_certero': 'un puñado de galletas duras', 'rafaga': 'galletas sin parar', 'disparo_doble': 'los dos cañones a la vez', 'virote_perforante': 'la galleta del abuelo', 'disparo_de_caceria': 'galletas de ají',
       'cepo': 'el cachorro va y agarra la pierna', 'red': 'hora del postre', 'boleadora': 'una, la otra, una, la otra', 'trampa_de_humo': 'la de harina', 'campo_minado': 'convida a todos, a la fuerza',
       'marcar_presa': 'lo busca con la lupa', 'aullido_de_caceria': 'le pasa silbando por la oreja', 'mordisco': 'culatazo, y le roba un mordisco', 'persecucion_salvaje': 'la galleta entera', 'jauria': 'un segundo sin relamerse'}
QUITA = .30                                                  # lo que tarda la primera habilidad en acomodar la cámara y a los rivales: no se muestra
SESIONES = ('lb_golpes', 'lb_sombra', 'lb_maldicion', 'lb_espiritu', 'lb_cura', 'lb_rio', 'lb_bosque', 'lb_tiros', 'lb_postre', 'lb_caza')
NOCHE = ('lb_sombra', 'lb_maldicion', 'lb_espiritu', 'lb_ocio2', 'lb_duerme'); ACLARA = np.clip(255*(np.arange(256)/255)**.80, 0, 255).astype(np.uint8)      # de noche, en un celular casi no se veía
_leer = leer
def leer(n):
    it = _leer(n); q = int(round(QUITA*F)) if n in SESIONES else 0; yield next(it) + q
    for k, c in enumerate(it):
        if k >= q: yield ACLARA[c] if n in NOCHE else c
def rama(n, casa, rotulo_):
    NOM = {h['id'].split('__')[1]: h['nombre'] for q in CASAS[casa]['ramas'] for h in q['habilidades']}; d = e(n); h = [(c[0] - .02, next(x for x in d['cosas'] if x[1] in ('hab', 'carga') and x[0] > c[0])[2]) for c in d['cosas'] if c[1] == 'calma']
    return [(max(0, t - QUITA), (h[k + 1][0] if k + 1 < len(h) else d['dura']) - .04 - QUITA, NOM[q], QUE.get(q, ''), rotulo_) for k, (t, q) in enumerate(h)]
def seguidas(n, L, sec):
    t = [c[0] for c in e(n)['cosas'] if c[1] == 'calma'] + [e(n)['dura']]; return [(t[i] + .15, t[i + 1] - .05, a, b, sec) for i, (a, b) in enumerate(L)]
S = 'CÓMO ES'; ROPA = lambda c: [(.08, 1.06, 'Normal', 'sin luna', c), (1.14, 2.16, 'Superior', 'la luna que se comió', c), (2.24, 3.26, 'Épico', 'luna de eclipse', c), (3.34, 4.3, 'Legendario', 'luna llena', c)]
TODO = {'brujo': (lambda: {'lb_titulo': [(.4, 4.4, 'LABRADOR', 'corazón de luna', '', 'centro', 92)], 'lb_golpes': [(.1, 4.1, 'Martillo, barrigazo y mordisco', 'y con cada golpe, un pedazo de noche', 'BRUJO')],
                   **{n: rama(n, 'labrador', f'BRUJO · {r}') for n, r in (('lb_sombra', 'SOMBRA'), ('lb_maldicion', 'MALDICIONES'), ('lb_espiritu', 'ESPÍRITUS'))}}, [('titulo.ogg', 'lb_titulo', 0), ('jefe.ogg', 'lb_sombra', 0)]),
        'chaman': (lambda: {n: rama(n, 'golden_retriever', f'CHAMÁN · {r}') for n, r in (('lb_cura', 'TÓTEMS'), ('lb_rio', 'RÍO'), ('lb_bosque', 'BOSQUE'))}, [('jefe.ogg', 'lb_cura', 0)]),
        'rastreador': (lambda: {n: rama(n, 'beagle', f'RASTREADOR · {r}') for n, r in (('lb_tiros', 'TRABUCO'), ('lb_postre', 'BIZCOCHERAS'), ('lb_caza', 'RIFLE'))}, [('jefe.ogg', 'lb_tiros', 0)]),
        'vida': (lambda: {'lb_vecinos': [(.35, 2.5, 'Labrador', 'entre el Golden y el Husky', 'SU PORTE'), (2.7, 4.3, 'Ancho y macizo', '2,3 bloques', 'SU PORTE'), (4.5, 6.5, 'Como lo ves al jugar', '', 'SU PORTE')],
                  'lb_ocio2': seguidas('lb_ocio2', [('Le convida la mitad', 'al cachorro que nadie más ve'), ('Pide', 'nadie resiste')], S), 'lb_ocio1': seguidas('lb_ocio1', [('Sigue un olor', 'y estornuda'), ('Desentierra un hueso', 'y lo vuelve a guardar')], S),
                  'lb_emo1': seguidas('lb_emo1', [('Se ríe', ''), ('Se enoja', ''), ('La olla está vacía', 'su mayor tristeza'), ('Orgulloso', 'de su panza')], S), 'lb_baile': [(.15, 3.8, 'Baila', '', S)], 'lb_investiga': [(.15, 4.5, 'Busca pistas', 'cuando es Rastreador', S)],
                  'lb_duerme': [(.15, 2.3, 'Si lo dejas solo, se sienta', '', S), (2.7, 7.9, 'Y se duerme', 'soñando que come', S)], 'lb_corre': [(.15, 5.3, 'Corre y salta', '', S)], 'lb_monta': [(.15, 3.3, 'Monta', '', S)],
                  'lb_ropa': ROPA('BRUJO'), 'lb_ropa_c': ROPA('CHAMÁN'), 'lb_ropa_r': ROPA('RASTREADOR')}, [('pueblo.ogg', 'lb_vecinos', 0), ('puerto.ogg', 'lb_ropa', 0)])}
T, MUSICA = TODO[cual][0](), TODO[cual][1]
ORDEN = list(T)
def parejo(n, meta=-21.0):
    """Cuánto subir o bajar lo que suena en una escena para que quede a la altura de las demás."""
    r = subprocess.run(['ffmpeg', '-hide_banner', '-i', f'{V}/{n}.avi', '-vn', '-af', 'ebur128', '-f', 'null', '-'], capture_output=True, text=True).stderr; i = float(r[r.rindex('I:') + 2:].split('LUFS')[0]); return round(float(np.clip(10**((meta - i)/20), .45, 2.4)), 2)
if __name__ == '__main__': GAN = {n: parejo(n) for n in ORDEN}; print(GAN); main()
