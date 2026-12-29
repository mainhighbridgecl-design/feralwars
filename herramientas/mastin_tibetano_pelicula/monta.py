"""Une los videos del Mastín tibetano con las herramientas de maine_coon_pelicula/monta.py. Los guiones los escribe escenas.py.
    python3 monta.py ataques salida.mp4 [crf]      quién es y sus quince habilidades de Paladín
    python3 monta.py vida salida.mp4 [crf]         lo que siente, lo que hace cuando nadie lo apura y lo que lleva puesto
    python3 monta.py clases salida.mp4 [crf]       el Berserker y el Chamán, con sus treinta habilidades (escenas_clases.py)"""
import json, os, sys
AQUI = os.path.dirname(os.path.abspath(__file__)); BASE = os.path.join(os.path.dirname(AQUI), 'maine_coon_pelicula', 'monta.py'); cual = sys.argv[1]; sys.argv = [sys.argv[0], sys.argv[2], '', *(sys.argv[3:4])]
TR = {}                                                                                                                # de una escena, qué tramos se usan: [(desde, hasta), …] en segundos. Las que no están, enteras
def fuente():
    """monta.py sin su lista de escenas (que pide los guiones del Maine Coon) y sin arrancar; sin fundido al empezar, porque el primer cuadro es la portada."""
    s = open(BASE).read().replace('/home/claude/gatos-vs-perros', os.path.dirname(os.path.dirname(AQUI))).replace('\nmain()\n', '\n').replace('if ie == 0 and i < 10', 'if ie == 0 and i < 0').replace('a = a[int(ini/F*SR):int((ini + i)/F*SR)].copy()', 'a = pedazos(a, n, ini, i, SR)'); return s[:s.index('\nT = {')] + s[s.index('\nCRUZ'):]
exec(fuente())
_e, _leer, ENTERA = e, leer, False
def e(n):
    d = _e(n); d['dura'] = d['dura'] if ENTERA or n not in TR else round(sum(b - a for a, b in TR[n]), 3); return d
def leer(n):
    """Los cuadros de la escena, solo los de sus tramos."""
    global ENTERA; ENTERA = True; it = _leer(n); ini = next(it); ENTERA = False; yield ini; q = [(round(a*F), round(b*F)) for a, b in TR[n]] if n in TR else None
    for k, c in enumerate(it):
        if q is None or any(a <= k < b for a, b in q): yield c
def pedazos(a, n, ini, i, SR):
    """Y su sonido, con los cortes suavizados."""
    L = []
    for x, y in [(round(p*F), round(q*F)) for p, q in TR[n]] if n in TR else [(0, i)]:
        p = a[int((ini + x)/F*SR):int((ini + y)/F*SR)].copy(); r = min(len(p)//2, int(.02*SR)); p[:r] *= np.linspace(0, 1, r)[:, None]; p[-r:] *= np.linspace(1, 0, r)[:, None]; L.append(p)
    return np.concatenate(L)
def cortado(n, t):
    """En qué segundo queda, después de cortar, lo que en la escena pasa en t."""
    return t if n not in TR else sum(max(0, min(t, b) - a) for a, b in TR[n])
DATOS = json.load(open(os.path.join(os.path.dirname(os.path.dirname(AQUI)), 'juego/datos/habilidades.json'))); YO = next(r for r in DATOS['razas'] if r['id'] == 'mastin_tibetano')
QUE = {'portazo': 'lo empuja y lo deja mareado', 'puerta_voladora': 'pega de ida y pega de vuelta', 'echar_la_tranca': '10 segundos: algunos golpes no entran', 'aldabazo': 'al que le pega de cerca, se lo devuelve', 'cinco_portazos': 'y el último lo bota',
       'mazazo_en_cruz': 'dos golpes, y queda la cruz', 'luz_del_farol': 'cura al que esté peor', 'pisoton_de_luz': 'golpea y empuja a todos los de alrededor', 'gran_cruz': 'cuatro golpes a los cuatro lados; le cuesta vida', 'cae_la_cumbre': 'lo sigue hasta que cae, y no hay defensa que valga',
       'provocar': 'tres portazos, y todos lo atacan a él', 'cordada': 'la mitad de lo que les peguen lo recibe él', 'refugio': 'lo que viene de lejos pega menos', 'sacrificio': 'da su vida para pegar más fuerte', 'canto_de_la_montana': 'bendice a los suyos y maldice a los demás'}
QUE |= {'doble_hachazo': 'dos hachazos rápidos', 'torbellino_de_hachas': 'gira y les pega tres veces a todos', 'hachazo_de_lado': 'uno solo, ancho, para todos los de adelante', 'hacha_voladora': 'la lanza, pega fuerte y le vuelve a la mano', 'ejecutar': 'el doble, si al rival le queda poca vida',
        'rabia': 'pega más fuerte, y también recibe más', 'salto_furioso': 'le cae encima y lo derriba', 'cabezazo': 'lo derriba y lo deja viendo estrellas', 'pisoton_furioso': 'derriba a todos los de alrededor', 'frenesi': '10 segundos más rápido, y cada golpe lo cura',
        'grunido': 'los que están cerca pegan menos', 'segundo_aire': 'recupera un cuarto de su vida', 'rugido_de_reto': 'todos lo atacan a él', 'aguante_de_hierro': 'aguanta más, y se va curando', 'imparable': '6 segundos: nada lo frena ni lo derriba',
        'totem_de_vida': 'cura de a poco a los que estén cerca', 'toque_sanador': 'lo junta un segundo, y cura a un amigo', 'semilla_de_vida': 'cura a un amigo al instante', 'circulo_ancestral': 'cura a todos los que estén adentro', 'gran_espiritu': 'levanta a los amigos caídos',
        'espiritu_del_rio': 'un pez de agua que pega y empuja', 'lluvia_sanadora': 'cura a los suyos y frena a los demás', 'ola': 'pega y empuja a los de adelante', 'torrente': 'un chorro que los atraviesa a todos', 'tormenta_del_espiritu': 'un remolino que pega, y cura a los suyos',
        'raices_atrapantes': 'los amarra al suelo 2 segundos', 'piel_de_roble': 'se cubre de corteza y aguanta más', 'espinas_del_bosque': 'pegan, y los dejan más lentos', 'furia_del_roble': 'los brazos de un roble derriban a todos', 'bosque_vivo': 'los árboles pelean por él 6 segundos'}
def tramos(n, L):
    d = _e(n); t = [c[0] - .18 for c in d['cosas'] if c[1] == 'hab'] + [d['dura']]; return [(t[k] + .06, min(t[k + 1] - .05, t[k] + (x or 99))) for k, x in enumerate(L)]
def rama(n, i, yo=YO):
    L = _rama(n, i, yo); return [(cortado(n, a), cortado(n, b), *q) for a, b, *q in L]
def _rama(n, i, yo):
    r = yo['ramas'][i]; NOM = {h['id'].split('__')[1]: h['nombre'] for h in r['habilidades']}; d = _e(n); h = [(c[0] - .18, c[2]) for c in d['cosas'] if c[1] == 'hab']
    return [(max(0, t + .02), (h[k + 1][0] if k + 1 < len(h) else d['dura']) - .04, NOM[q], QUE[q], r['nombre'].upper()) for k, (t, q) in enumerate(h)]
def seguidas(n, L, sec):
    """Los rótulos de una escena con varias cosas seguidas: (nombre, explicación); el segundo en que parte cada una sale del guion."""
    t = [c[0] for c in e(n)['cosas'] if c[1] == 'calma'] + [e(n)['dura']]; return [(t[i] + .15, t[i + 1] - .05, a, b, sec) for i, (a, b) in enumerate(L)]
S = 'LO QUE SIENTE'; O = 'CUANDO NADIE LO APURA'; R = 'LO QUE LLEVA PUESTO'
if cual == 'ataques':
    T = {'m_titulo': [(.4, 5.1, 'MASTÍN TIBETANO', 'Paladín', '', 'centro', 78)], 'm_corre': [(.2, 5.2, 'Corre, salta y frena', 'la melena, la capa y la cola van detrás', '')], 'm_golpes': [(.2, 3.5, 'Golpe básico', 'maza, portazo y maza', '')],
         'm_escudo': rama('m_escudo', 0), 'm_cruz': rama('m_cruz', 1), 'm_devocion': rama('m_devocion', 2), 'm_pelea': [(.2, 7.3, 'Jugando', 'con la cámara del juego', '', 'izq', 44)]}
    ORDEN = ['m_titulo', 'm_escudo', 'm_cruz', 'm_devocion', 'm_pelea']; MUSICA = [('titulo.ogg', 'm_titulo', 0), ('jefe.ogg', 'm_escudo', 0)]
elif cual == 'clases':
    # cuánto se usa de cada habilidad (0: toda), sin el cuadro del cambio, en que él ya se dio vuelta y la cámara todavía no
    TR = {n: tramos(n, L) for n, L in (('c_hachas', (0, 0, 0, 0, 0)), ('c_rabia', (2.6, 1.8, 0, 1.95, 0)), ('c_aguante', (0, 0, 0, 0, 0)), ('c_vida', (3.4, 2.1, 2.35, 3.3)), ('c_gran', (0,)), ('c_agua', (0, 3.7, 0, 1.8, 2.15)), ('c_bosque', (0, 0, 0, 0, 0)))}
    RO, GO = (next(r for r in DATOS['razas'] if r['id'] == q) for q in ('rottweiler', 'golden_retriever'))         # sus habilidades son las de estas dos razas
    T = {'c_soy_b': [(.4, 4.5, 'BERSERKER', 'Mastín tibetano', '', 'centro', 84)], 'c_golpes_b': [(.2, 3.2, 'Golpe básico', 'un hacha, la otra y las dos juntas', '')], 'c_hachas': rama('c_hachas', 0, RO), 'c_rabia': rama('c_rabia', 1, RO), 'c_aguante': rama('c_aguante', 2, RO),
         'c_soy_c': [(.4, 4.5, 'CHAMÁN', 'Mastín tibetano', '', 'centro', 84)], 'c_golpes_c': [(.2, 3.2, 'Golpe básico', 'tótem, palma y tótem contra el suelo', '')], 'c_vida': rama('c_vida', 0, GO), 'c_gran': rama('c_gran', 0, GO), 'c_agua': rama('c_agua', 1, GO), 'c_bosque': rama('c_bosque', 2, GO)}
    ORDEN = list(T); MUSICA = [('titulo.ogg', 'c_soy_b', 0), ('jefe.ogg', 'c_golpes_b', 0), ('bosque.ogg', 'c_soy_c', 0)]
else:
    T = {'m_emo1': seguidas('m_emo1', [('Se asusta', 'y trata de esconderse detrás de la puerta'), ('Se enoja', 'si la pelea lo dejó mal parado'), ('Se ríe', 'como un trueno'), ('Se pone triste', 'cuando lo reviven')], S),
         'm_emo2': [(.9, 3.9, 'Saluda', 'al amigo que llega', S), (4.2, 7.4, 'Abraza', 'si se quedan juntos un rato', S)], 'm_baile': [(.15, 4.1, 'Baila', 'se le olvida que es una montaña', S)],
         'm_ocio1': seguidas('m_ocio1', [('Se sacude la nieve', ''), ('Roe su hueso', 'y si lo miran, disimula')], O), 'm_ocio2': seguidas('m_ocio2', [('Espía por la mirilla', 'cree que no se le ve nada'), ('Se rasca', '')], O),
         'm_duerme': [(.15, 2.4, 'Se sienta', '', O), (2.6, 8.0, 'Y se duerme', 'abrazado al farol de su casa', O)],
         'm_ropa': [(.1, 1.36, 'Normal', '', R), (1.44, 2.76, 'Superior', '', R), (2.84, 4.16, 'Épico', '', R), (4.24, 5.56, 'Legendario', '', R), (5.64, 6.9, 'Sin nada', '', R)], 'm_monta': [(.2, 3.4, 'Montado', '', '')]}
    ORDEN = ['m_emo1', 'm_emo2', 'm_baile', 'm_ocio1', 'm_ocio2', 'm_duerme', 'm_ropa', 'm_monta']; MUSICA = [('pueblo.ogg', 'm_emo1', 0), ('montana.ogg', 'm_ocio1', 0), ('puerto.ogg', 'm_ropa', 0)]
def parejo(n, meta=-21.0):
    """Cuánto subir o bajar lo que suena en una escena para que quede a la altura de las demás."""
    r = subprocess.run(['ffmpeg', '-hide_banner', '-i', f'{V}/{n}.avi', '-vn', '-af', 'ebur128', '-f', 'null', '-'], capture_output=True, text=True).stderr; i = float(r[r.rindex('I:') + 2:].split('LUFS')[0]); return round(float(np.clip(10**((meta - i)/20), .45, 2.4)), 2)
if __name__ == '__main__': GAN = {n: parejo(n) for n in ORDEN}; print(GAN); main()
