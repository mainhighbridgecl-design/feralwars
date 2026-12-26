"""Une los videos de la Maine Coon hembra con las herramientas de monta.py.
    python3 monta_hembra.py ataques salida.mp4 [crf]      ella y él parados juntos, y sus ataques
    python3 monta_hembra.py vida salida.mp4 [crf]         lo que siente y lo que hace cuando nadie la apura"""
import os, sys
AQUI = os.path.dirname(os.path.abspath(__file__)); cual = sys.argv[1]; sys.argv = [sys.argv[0], sys.argv[2], '', *(sys.argv[3:4])]
def fuente():
    """monta.py sin su lista de escenas (que pide los guiones del macho) y sin arrancar; sin fundido al empezar, porque el primer cuadro es la portada."""
    s = open(os.path.join(AQUI, 'monta.py')).read().replace('/home/claude/gatos-vs-perros', os.path.dirname(os.path.dirname(AQUI))).replace('\nmain()\n', '\n').replace('if ie == 0 and i < 10', 'if ie == 0 and i < 0'); return s[:s.index('\nT = {')] + s[s.index('\nCRUZ'):]
exec(fuente())
S = 'LO QUE SIENTE'; O = 'CUANDO NADIE LA APURA'
def seguidas(n, L, sec):
    """Los rótulos de una escena hecha con varias cosas seguidas: (nombre, explicación); el segundo en que parte cada una sale del guion."""
    t = [c[0] for c in e(n)['cosas'] if c[1] == 'calma'] + [e(n)['dura']]; return [(t[i] + .15, t[i + 1] - .05, a, b, sec) for i, (a, b) in enumerate(L)]
if cual == 'ataques':
    T = {'h_titulo': [(.4, 4.3, 'MAINE COON', 'ella: corazón de leona', '', 'centro', 78)],
         'h_juntos': [(.3, 5.2, 'ELLA Y ÉL', '2,2 y 2,3 bloques', '', 'izq', 50)],
         'h_camara': [(.2, 4.3, 'Con la cámara del juego', 'así se ven jugando', '', 'izq', 44)],
         'h_corre': [(.2, 4.9, 'Corre, salta y frena', 'la trenza, la cola y la cortina van detrás', '')],
         'h_golpes': [(.2, 3.5, 'Golpe básico', 'tres tajos encadenados', '')],
         'h_mandoble': habs('h_mandoble', 'MANDOBLE', N), 'h_defensa': habs('h_defensa', 'DEFENSA', N), 'h_furia': habs('h_furia', 'FURIA', N),
         'h_pelea': [(.2, 7.1, 'Jugando', 'con la cámara del juego', '', 'izq', 44)]}
    ORDEN = ['h_titulo', 'h_juntos', 'h_camara', 'h_golpes', 'h_mandoble', 'h_defensa', 'h_furia', 'h_pelea']; MUSICA = [('titulo.ogg', 'h_titulo', 0), ('jefe.ogg', 'h_golpes', 0)]
    GAN = {'h_titulo': 1.7, 'h_juntos': 1.7, 'h_camara': 1.2, 'h_golpes': .9, 'h_mandoble': .95, 'h_defensa': .8, 'h_furia': .88, 'h_pelea': .62}
else:
    T = {'h_corre': [(.2, 4.9, 'Corre, salta y frena', 'la trenza, la cola y la cortina van detrás', '')],
         'h_emo1': seguidas('h_emo1', [('Se asusta', 'si le pegan cuando está tranquila'), ('Se enoja', 'si la pelea la dejó mal parada'), ('Se ríe', 'y se tapa la boca'), ('Posa orgullosa', 'cuando derrota a un jefe'), ('Se pone triste', 'y se tapa con su cartón')], S),
         'h_emo2': [(.9, 3.9, 'Saluda', 'al amigo que llega', S), (4.2, 7.3, 'Ronronea', 'si se quedan juntos un rato', S)],
         'h_baile': [(.2, 4.4, 'Baila', 'clava el mandoble y le da la vuelta', S)],
         'h_ocio1': seguidas('h_ocio1', [('Se lame', ''), ('Se afila las uñas', 'en la hoja del mandoble'), ('Acecha', 'una polilla que se le escapa')], O),
         'h_ocio2': [(.15, 6.4, 'Su secreto', 'no puede ver una caja sin meterse adentro', O)],
         'h_ropa': [(.1, 1.36, 'Normal', '', 'LO QUE LLEVA PUESTO'), (1.44, 2.76, 'Superior', '', 'LO QUE LLEVA PUESTO'), (2.84, 4.16, 'Épico', '', 'LO QUE LLEVA PUESTO'), (4.24, 5.56, 'Legendario', '', 'LO QUE LLEVA PUESTO'), (5.64, 6.9, 'Sin nada', '', 'LO QUE LLEVA PUESTO')]}
    ORDEN = ['h_corre', 'h_emo1', 'h_emo2', 'h_baile', 'h_ocio1', 'h_ocio2', 'h_ropa']; MUSICA = [('pueblo.ogg', 'h_corre', 0), ('puerto.ogg', 'h_ocio1', 0)]
    GAN = {'h_corre': 1.15, 'h_emo1': 1.05, 'h_emo2': 1.7, 'h_baile': 1.2, 'h_ocio1': 1.8, 'h_ocio2': 1.6, 'h_ropa': 1.3}
main()
