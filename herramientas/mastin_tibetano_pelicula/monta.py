"""Une los videos del Mastín tibetano con las herramientas de maine_coon_pelicula/monta.py. Los guiones los escribe escenas.py.
    python3 monta.py ataques salida.mp4 [crf]      quién es, cómo se mueve, el golpe básico y sus quince habilidades
    python3 monta.py vida salida.mp4 [crf]         lo que siente, lo que hace cuando nadie lo apura y lo que lleva puesto"""
import json, os, sys
AQUI = os.path.dirname(os.path.abspath(__file__)); BASE = os.path.join(os.path.dirname(AQUI), 'maine_coon_pelicula', 'monta.py'); cual = sys.argv[1]; sys.argv = [sys.argv[0], sys.argv[2], '', *(sys.argv[3:4])]
def fuente():
    """monta.py sin su lista de escenas (que pide los guiones del Maine Coon) y sin arrancar; sin fundido al empezar, porque el primer cuadro es la portada."""
    s = open(BASE).read().replace('/home/claude/gatos-vs-perros', os.path.dirname(os.path.dirname(AQUI))).replace('\nmain()\n', '\n').replace('if ie == 0 and i < 10', 'if ie == 0 and i < 0'); return s[:s.index('\nT = {')] + s[s.index('\nCRUZ'):]
exec(fuente())
DATOS = json.load(open(os.path.join(os.path.dirname(os.path.dirname(AQUI)), 'juego/datos/habilidades.json'))); YO = next(r for r in DATOS['razas'] if r['id'] == 'mastin_tibetano')
QUE = {'golpe_de_escudo': 'le da con la puerta y lo deja mareado', 'provocar': 'tres portazos, y todos lo atacan a él', 'empujon': 'los barre a todos con una ola de nieve', 'coraza_de_montana': 'cinco lajas de piedra le paran los golpes',
       'bastion': 'levanta una cordillera delante de sus amigos', 'mazazo': 'su golpe más fuerte', 'temblor': 'levanta el suelo a su alrededor y los frena', 'golpe_sismico': 'una grieta que corre y derriba', 'terremoto': 'dos pisotones y la maza: tres golpes',
       'avalancha': 'corre detrás de la puerta y los arrastra', 'pelaje_de_nieve': 'la nieve que le cae encima es su escudo', 'aullido_helado': 'los enfría, y pegan menos', 'bola_de_nieve': 'la batea con la maza, y frena', 'alud': 'llama a la nieve de la cumbre',
       'guardian_del_himalaya': 'la montaña que está convencido de ser'}
def rama(n, i):
    r = YO['ramas'][i]; NOM = {h['id'].split('__')[1]: h['nombre'] for h in r['habilidades']}; d = e(n); h = [(c[0] - .18, c[2]) for c in d['cosas'] if c[1] == 'hab']
    return [(max(0, t + .02), (h[k + 1][0] if k + 1 < len(h) else d['dura']) - .04, NOM[q], QUE[q], r['nombre'].upper()) for k, (t, q) in enumerate(h)]
def seguidas(n, L, sec):
    """Los rótulos de una escena con varias cosas seguidas: (nombre, explicación); el segundo en que parte cada una sale del guion."""
    t = [c[0] for c in e(n)['cosas'] if c[1] == 'calma'] + [e(n)['dura']]; return [(t[i] + .15, t[i + 1] - .05, a, b, sec) for i, (a, b) in enumerate(L)]
S = 'LO QUE SIENTE'; O = 'CUANDO NADIE LO APURA'; R = 'LO QUE LLEVA PUESTO'
if cual == 'ataques':
    T = {'m_titulo': [(.4, 5.1, 'MASTÍN TIBETANO', 'corazón de montaña', '', 'centro', 78)], 'm_corre': [(.2, 5.2, 'Corre, salta y frena', 'la melena, la capa y la cola van detrás', '')], 'm_golpes': [(.2, 3.5, 'Golpe básico', 'maza, portazo y maza', '')],
         'm_escudo': rama('m_escudo', 0), 'm_maza': rama('m_maza', 1), 'm_nieve': rama('m_nieve', 2), 'm_pelea': [(.2, 7.3, 'Jugando', 'con la cámara del juego', '', 'izq', 44)]}
    ORDEN = ['m_titulo', 'm_corre', 'm_golpes', 'm_escudo', 'm_maza', 'm_nieve', 'm_pelea']; MUSICA = [('titulo.ogg', 'm_titulo', 0), ('jefe.ogg', 'm_golpes', 0)]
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
