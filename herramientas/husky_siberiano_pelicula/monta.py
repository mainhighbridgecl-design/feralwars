"""Une el video del Husky siberiano con las herramientas de maine_coon_pelicula/monta.py. Los guiones los escribe escenas.py.
    python3 monta.py ninja|brujo|berserker|vida salida.mp4 [crf]"""
import json, os, sys
AQUI = os.path.dirname(os.path.abspath(__file__)); RAIZ = os.path.dirname(os.path.dirname(AQUI)); BASE = os.path.join(os.path.dirname(AQUI), 'maine_coon_pelicula', 'monta.py'); cual = sys.argv[1]; sys.argv = [sys.argv[0], sys.argv[2], '', *(sys.argv[3:4])]
def fuente_():
    """monta.py sin su lista de escenas y sin arrancar; sin fundido al empezar, porque el primer cuadro es la portada. Cada video con sus archivos de paso."""
    s = open(BASE).read().replace('/home/claude/gatos-vs-perros', RAIZ).replace('/tmp/peli/mudo.mp4', f'/tmp/peli/mudo_{cual}.mp4').replace('/tmp/peli/mezcla.wav', f'/tmp/peli/mezcla_{cual}.wav').replace('\nmain()\n', '\n').replace('if ie == 0 and i < 10', 'if False and i < 10')
    a = s.index("T = {'titulo'"); b = s.index('ORDEN = ['); s = s[:a] + s[b:]; a = s.index('ORDEN = ['); b = s.index('CRUZ ='); return s[:a] + s[b:]
exec(fuente_())
CASAS = {r['id']: r for r in json.load(open(os.path.join(RAIZ, 'juego/datos/habilidades.json')))['razas']}
QUE = {'abanico_de_shuriken': 'copos de acero, con veneno en las puntas', 'bomba_de_sapo': 'el sapo pone el resto', 'dardo_de_sapo': 'por la cerbatana, sin hacer ruido', 'niebla_toxica': 'tres sapos cantando adentro', 'lluvia_de_mil_estrellas': 'nieva para todos lados',
       'corte_relampago': 'deja su imagen donde ya no está', 'iaido': 'espera el golpe, y contesta', 'corte_rapido': 'dos tajos antes de que lo vean', 'tajo_del_viento_norte': 'por donde pasa, crece el hielo', 'danza_de_la_luna': 'seis cortes bajo la luna llena',
       'kawarimi': 'le pegaron a Don Tronco', 'kunai_con_cuerda': 'con la cuerda roja del trineo', 'humo_ninja': 'nadie ve nada, menos él', 'clones_de_sombra': 'la última se queda presumiendo', 'pacto_sombra': 'firma con la pata',
       'orbe_sombrio': 'se le escapa un secreto', 'garras_del_abismo': 'la aurora sale del suelo', 'rayo_oscuro': 'todo lo que se calló, de una vez', 'vacio': 'el hoyo donde los entierra', 'eclipse': 'apaga el cielo para contarlos',
       'maldicion_de_pulgas': 'y además le pican', 'mirada_de_piedra': 'un ojo miel, un ojo celeste', 'mal_de_ojo': 'se le nubla el día', 'plaga': 'pulgas y mal olor', 'maldicion_ancestral': 'le cuentan secretos al oído',
       'hueso_fantasma': 'rebota de uno en uno', 'sello_de_piedra': 'el copo los deja hechos hielo', 'espiritu_guardian': 'el lobo que lleva adentro', 'aullido_fantasma': 'el cielo le contesta', 'manada_espectral': 'los que tiraban el trineo con él',
       'doble_hachazo': 'un freno en cada mano', 'torbellino_de_hachas': 'nunca aprendió a frenar', 'hachazo_de_lado': 'barre la nieve, y a todos', 'hacha_voladora': 'va, pega y vuelve', 'ejecutar': 'la mordida de hielo',
       'rabia': 'le sale el lobo', 'salto_furioso': 'cae con los dos frenos', 'cabezazo': 'con el copete congelado', 'pisoton_furioso': 'el hielo revienta', 'frenesi': 'más rápido con cada golpe',
       'grunido': 'se les pasan las ganas', 'segundo_aire': 'come nieve y sigue', 'rugido_de_reto': '¡conmigo!', 'aguante_de_hierro': 'las planchas del trineo', 'imparable': 'una vez que parte, no para'}
QUITA = .30                                                  # lo que tarda la primera habilidad en acomodar la cámara y a los rivales: no se muestra
SESIONES = ('hs_lejos', 'hs_veneno', 'hs_espada', 'hs_sombra', 'hs_brujo1', 'hs_brujo2', 'hs_brujo3', 'hs_furia', 'hs_saltos', 'hs_aguante')
_leer = leer
def leer(n):
    it = _leer(n); q = int(round(QUITA*F)) if n in SESIONES else 0; yield next(it) + q
    for k, c in enumerate(it):
        if k >= q: yield c
def rama(n, casa, rotulo_):
    NOM = {h['id'].split('__')[1]: h['nombre'] for q in CASAS[casa]['ramas'] for h in q['habilidades']}; d = e(n); h = [(c[0] - .02, next(x for x in d['cosas'] if x[1] in ('hab', 'carga') and x[0] > c[0])[2]) for c in d['cosas'] if c[1] == 'calma']
    return [(max(0, t - QUITA), (h[k + 1][0] if k + 1 < len(h) else d['dura']) - .04 - QUITA, NOM[q], QUE.get(q, ''), rotulo_) for k, (t, q) in enumerate(h)]
def seguidas(n, L, sec):
    t = [c[0] for c in e(n)['cosas'] if c[1] == 'calma'] + [e(n)['dura']]; return [(t[i] + .15, t[i + 1] - .05, a, b, sec) for i, (a, b) in enumerate(L)]
S = 'CÓMO ES'; ROPA = lambda c: [(.08, 1.06, 'Normal', '', c), (1.14, 2.16, 'Superior', '', c), (2.24, 3.26, 'Épico', '', c), (3.34, 4.3, 'Legendario', '', c)]
TODO = {'ninja': ({'hs_titulo': [(.4, 4.4, 'HUSKY SIBERIANO', 'corazón de aurora', '', 'centro', 78)], 'hs_lejos': [(.1, 1.75, 'De lejos, copos de acero', 'su golpe de siempre', 'NINJA'), (1.95, 4.0, 'De cerca, el ninjatō', 'cambia solo, según la distancia', 'NINJA')],
                   'hs_veneno': rama('hs_veneno', 'husky_siberiano', 'NINJA · VENENO'), 'hs_espada': rama('hs_espada', 'husky_siberiano', 'NINJA · ESPADA'), 'hs_sombra': rama('hs_sombra', 'husky_siberiano', 'NINJA · SOMBRA')}, [('titulo.ogg', 'hs_titulo', 0), ('jefe.ogg', 'hs_veneno', 0)]),
        'brujo': ({f'hs_brujo{k}': rama(f'hs_brujo{k}', 'labrador', 'BRUJO') for k in (1, 2, 3)}, [('jefe.ogg', 'hs_brujo1', 0)]),
        'berserker': ({n: rama(n, 'rottweiler', 'BERSERKER') for n in ('hs_furia', 'hs_saltos', 'hs_aguante')}, [('jefe.ogg', 'hs_furia', 0)]),
        'vida': ({'hs_vecinos': [(.35, 2.5, 'Husky siberiano', 'entre el Maine Coon y el Golden', 'SU PORTE'), (2.7, 4.3, 'Grande y fuerte', '2,5 bloques: el perro más alto', 'SU PORTE'), (4.5, 6.5, 'Como lo ves al jugar', '', 'SU PORTE')],
                  'hs_emo1': seguidas('hs_emo1', [('Se ríe', ''), ('Le contaron un secreto', 'y no aguanta'), ('Orgulloso', '')], S), 'hs_tronco': seguidas('hs_tronco', [('Don Tronco', 'su doble, según él'), ('Borra sus huellas', 'con la cola')], S), 'hs_baile': [(.15, 3.8, 'Baila', '', S)],
                  'hs_aulla': [(.15, 5.1, 'De noche se los cuenta a la luna', 'la única que no repite nada', S)], 'hs_brujo_g': [(.15, 4.9, 'Se los cuenta al frasco', 'cuando es Brujo', S)], 'hs_bers_g': [(.15, 4.5, 'Le pasa la lengua al hacha', 'cuando es Berserker', S)],
                  'hs_ropa': ROPA('NINJA'), 'hs_ropa_b': ROPA('BRUJO'), 'hs_ropa_k': ROPA('BERSERKER')}, [('pueblo.ogg', 'hs_vecinos', 0), ('puerto.ogg', 'hs_ropa', 0)])}
if cual == 'habilidades': T = {k: v for c in ('ninja', 'brujo', 'berserker') for k, v in TODO[c][0].items()}; MUSICA = [('titulo.ogg', 'hs_titulo', 0), ('jefe.ogg', 'hs_veneno', 0)]
else: T, MUSICA = TODO[cual]
ORDEN = list(T)
def parejo(n, meta=-21.0):
    """Cuánto subir o bajar lo que suena en una escena para que quede a la altura de las demás."""
    r = subprocess.run(['ffmpeg', '-hide_banner', '-i', f'{V}/{n}.avi', '-vn', '-af', 'ebur128', '-f', 'null', '-'], capture_output=True, text=True).stderr; i = float(r[r.rindex('I:') + 2:].split('LUFS')[0]); return round(float(np.clip(10**((meta - i)/20), .45, 2.4)), 2)
if __name__ == '__main__': GAN = {n: parejo(n) for n in ORDEN}; print(GAN); main()
