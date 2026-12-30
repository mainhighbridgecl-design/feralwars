"""Une los videos del Angora con las herramientas de maine_coon_pelicula/monta.py. Los guiones los escribe escenas.py.
    python3 monta.py habilidades salida.mp4 [crf]      quién es y sus tres clases, con las cuarenta y cinco habilidades
    python3 monta.py vida salida.mp4 [crf]             lo que siente, lo que hace cuando nadie lo apura y lo que lleva puesto"""
import json, os, sys
AQUI = os.path.dirname(os.path.abspath(__file__)); BASE = os.path.join(os.path.dirname(AQUI), 'maine_coon_pelicula', 'monta.py'); cual = sys.argv[1]; sys.argv = [sys.argv[0], sys.argv[2], '', *(sys.argv[3:4])]
def fuente():
    """monta.py sin su lista de escenas (que pide los guiones del Maine Coon) y sin arrancar; sin fundido al empezar, porque el primer cuadro es la portada."""
    s = open(BASE).read().replace('/home/claude/gatos-vs-perros', os.path.dirname(os.path.dirname(AQUI))).replace('\nmain()\n', '\n').replace('if ie == 0 and i < 10', 'if ie == 0 and i < 0').replace('t = i/F', 't = (i + SALTA(n))/F'); return s[:s.index('\nT = {')] + s[s.index('\nCRUZ'):]
exec(fuente())
def _calma(n): return [int(np.ceil(c[0]*F - 1e-6)) for c in e(n)['cosas'] if c[1] == 'calma']
def SALTA(n): return next(iter(_calma(n)), 0)                                                                         # antes de la primera habilidad la cámara todavía está en la espalda
def leer(n):
    """Los cuadros de una escena, desde el magenta. Al cambiar de habilidad hay un cuadro con la cámara vieja y los monstruos nuevos: ahí se repite el anterior."""
    p = subprocess.Popen(['ffmpeg', '-v', 'fatal', '-i', f'{V}/{n}.avi', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE, bufsize=10**8); mal = {q - 1 for q in _calma(n)}; sa = SALTA(n); largo = int(round(e(n)['dura']*F)); k = j = 0; vio = False; antes = None
    while j < largo:
        b = p.stdout.read(W*H*3)
        if len(b) < W*H*3: break
        c = np.frombuffer(b, np.uint8).reshape(H, W, 3); m = c[::60, ::60].reshape(-1, 3).mean(0)
        if m[0] > 215 and m[1] < 45 and m[2] > 215: vio = True
        elif vio:
            if j == sa: yield k
            if j >= sa: antes = antes if j in mal and antes is not None else c; yield antes.copy()
            j += 1
        k += 1
    p.stdout.close(); p.terminate(); p.wait()
DATOS = json.load(open(os.path.join(os.path.dirname(os.path.dirname(AQUI)), 'juego/datos/habilidades.json'))); CASAS = {r['id']: r for r in DATOS['razas']}
QUE = {'luz_curativa': 'una llamita en la zarpa, y cura al amigo', 'circulo_de_luz': 'seis velas: cura hasta que se apaga la última', 'bendicion': 'un puñado de plumas para todos', 'oracion': 'cierra los ojos, y el cielo contesta', 'renacer': 'unas alas lo abrazan y lo ponen de pie',
       'escudo_de_luz': 'una burbuja que recibe los golpes por él', 'purificar': 'agua bendita: le lava lo malo', 'luz_cegadora': '¡flash! Quedan viendo estrellas', 'barrera_sagrada': 'seis runas: una por cada segundo', 'santuario': 'doce plumas gigantes los tapan a todos',
       'rayo_sagrado': 'derechito desde la estrella del cayado', 'martillo_de_luz': 'más grande que él, y aturde', 'chispas_santas': 'una campanita en cada cabeza', 'estrella_fugaz': 'cae y se parte en estrellitas', 'juicio': 'baja la palma, y baja el cielo entero',
       'bola_de_fuego': 'el fuego, con la izquierda', 'muro_de_llamas': 'lo escribe con la pluma, y se prende', 'dardo_de_fuego': 'rápido, y los deja quemándose', 'columna_de_fuego': 'sale del suelo, debajo de ellos', 'meteoro': 'seis, uno detrás de otro',
       'lanza_de_hielo': 'el hielo, con la derecha: los atraviesa a todos', 'nova_helada': 'los que están cerca, congelados', 'fragmentos_de_hielo': 'un abanico de esquirlas', 'prision_de_hielo': 'lo encierra en un bloque', 'ventisca': 'un torbellino que los congela',
       'chispa': 'salta de uno a otro', 'teletransporte': 'se deshace aquí y se arma allá', 'descarga': 'no lo suelta', 'campo_estatico': 'cuatro oleadas de rayos', 'tormenta_electrica': 'una nube para cada uno',
       'disparo_cargado': 'mientras más tensa, más fuerte', 'flecha_perforante': 'atraviesa toda la fila', 'tiro_rapido': 'sin cargar', 'flecha_explosiva': 'revienta donde cae', 'ojo_del_halcon': 'mira como su halcón',
       'flecha_multiple': 'cinco de una vez', 'salto_atras': 'se va, y deja la flecha', 'disparo_de_retirada': 'un abanico que los frena', 'tormenta_de_flechas': 'cinco oleadas seguidas', 'lluvia_de_flechas': 'llueven cinco segundos',
       'flecha_de_enredadera': 'lo amarra al suelo', 'trampa_de_espinas': 'la planta, y espera', 'flecha_de_savia': 'esta cura', 'enjambre_de_escarabajos': 'pican y envenenan', 'halcon_companero': 'el dueño de la pluma'}
CLASE = {'angora': 'CLÉRIGO', 'esfinge': 'MAGO', 'mau_egipcio': 'ARQUERO'}
def rama(n, casa, i):
    q = CASAS[casa]['ramas'][i]; NOM = {h['id'].split('__')[1]: h['nombre'] for h in q['habilidades']}; d = e(n); h = [(c[0] - .02, c[2]) for c in d['cosas'] if c[1] == 'calma' for c in [next(x for x in d['cosas'] if x[1] in ('hab', 'carga', 'tensa') and x[0] > c[0])]]
    return [(max(0, t), (h[k + 1][0] - .16 if k + 1 < len(h) else d['dura']) - .04, NOM[k_], QUE[k_], CLASE[casa] + ' · ' + q['nombre'].upper()) for k, (t, k_) in enumerate(h)]
def seguidas(n, L, sec):
    """Los rótulos de una escena con varias cosas seguidas: (nombre, explicación); el segundo en que parte cada una sale del guion."""
    t = [c[0] for c in e(n)['cosas'] if c[1] == 'calma'] + [e(n)['dura']]; return [(t[i] + .15, t[i + 1] - .05, a, b, sec) for i, (a, b) in enumerate(L)]
S = 'LO QUE SIENTE'; O = 'CUANDO NADIE LO APURA'; ROPA = lambda c: [(.10, 1.04, 'Sin nada puesto', '', c), (1.16, 2.14, 'Normal', '', c), (2.26, 3.24, 'Superior', '', c), (3.36, 4.34, 'Épico', '', c), (4.46, 5.5, 'Legendario', '', c)]
PORTADA = lambda a, b: [(.15, 1.95, a, b, 'ANGORA', 'izq', 70), (2.12, 4.5, 'Golpe normal', '', a)]
if cual == 'habilidades':
    T = {'a_titulo': [(.4, 4.4, 'ANGORA', 'corazón de ángel', '', 'centro', 84)], 'a_clerigo': PORTADA('CLÉRIGO', 'cree que la pluma era de un ángel'), 'a_mago': PORTADA('MAGO', 'estudia la pluma, y escribe con ella'), 'a_arquero': PORTADA('ARQUERO', 'encontró al dueño de la pluma')}
    for casa, L in (('angora', ('a_sana', 'a_protege', 'a_castiga')), ('esfinge', ('a_fuego', 'a_hielo', 'a_rayo')), ('mau_egipcio', ('a_punteria', 'a_lluvia', 'a_bosque'))):
        for i, n in enumerate(L): T[n] = rama(n, casa, i)
    T['a_pelea'] = [(.2, 6.2, 'Jugando', 'con la cámara del juego', '', 'izq', 44)]
    ORDEN = ['a_titulo', 'a_clerigo', 'a_sana', 'a_protege', 'a_castiga', 'a_mago', 'a_fuego', 'a_hielo', 'a_rayo', 'a_arquero', 'a_punteria', 'a_lluvia', 'a_bosque', 'a_pelea']; MUSICA = [('titulo.ogg', 'a_titulo', 0), ('jefe.ogg', 'a_mago', 0), ('montana.ogg', 'a_arquero', 0), ('jefe.ogg', 'a_pelea', 0)]
else:
    T = {'a_corre': [(.2, 5.1, 'Corre, salta y frena', 'la cola llega después que él', '')],
         'a_emo1': seguidas('a_emo1', [('Se ríe', ''), ('Se enoja', 'le dura poco'), ('Se pone triste', 'cuando lo reviven'), ('Se asusta', '')], S), 'a_emo2': seguidas('a_emo2', [('Ronronea', 'si el amigo se queda un rato'), ('Orgulloso', 'cuando cae un jefe'), ('Baila', '')], S),
         'a_pluma': [(.15, 7.0, 'Pasa una pluma', 'y se le olvida todo lo demás', O)], 'a_reza': [(.15, 5.6, 'Reza', 'cuando es Clérigo', O)], 'a_pez': [(.15, 6.7, 'Un pez de luz', 'cuando es Mago', O)], 'a_halcon': [(.15, 6.8, 'Su halcón', 'cuando es Arquero', O)],
         'a_lame': seguidas('a_lame', [('Se lame', ''), ('Se estira', '')], O), 'a_duerme': [(.15, 2.4, 'Se sienta', '', O), (2.6, 8.2, 'Y se duerme', 'tapado con su propia cola', O)],
         'a_ropa': ROPA('CLÉRIGO'), 'a_ropa_m': ROPA('MAGO'), 'a_ropa_a': ROPA('ARQUERO'), 'a_monta': [(.2, 3.2, 'Montado', '', '')]}
    ORDEN = ['a_corre', 'a_emo1', 'a_emo2', 'a_pluma', 'a_reza', 'a_pez', 'a_halcon', 'a_lame', 'a_duerme', 'a_ropa', 'a_ropa_m', 'a_ropa_a', 'a_monta']; MUSICA = [('pueblo.ogg', 'a_corre', 0), ('montana.ogg', 'a_pluma', 0), ('puerto.ogg', 'a_ropa', 0)]
def parejo(n, meta=-21.0):
    """Cuánto subir o bajar lo que suena en una escena para que quede a la altura de las demás."""
    r = subprocess.run(['ffmpeg', '-hide_banner', '-i', f'{V}/{n}.avi', '-vn', '-af', 'ebur128', '-f', 'null', '-'], capture_output=True, text=True).stderr; i = float(r[r.rindex('I:') + 2:].split('LUFS')[0]); return round(float(np.clip(10**((meta - i)/20), .45, 2.4)), 2)
if __name__ == '__main__':
    if os.environ.get('ROTULOS'):                                                                                      # ROTULOS=1: solo dice qué va a escribir y cuándo
        for n in ORDEN: print(n, e(n)['dura'], *[f'\n    {a:5.2f} {b:5.2f}  {g} | {c}' for a, b, g, c, *_ in T[n]])
        sys.exit()
    GAN = {n: parejo(n) for n in ORDEN}; print(GAN); main()
