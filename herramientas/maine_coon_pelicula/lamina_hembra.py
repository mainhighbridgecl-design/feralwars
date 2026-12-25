"""Las láminas de la Maine Coon hembra con fotos sacadas dentro del juego.  python3 lamina_hembra.py quien salida.jpg | ataques salida.jpg | siente salida.jpg
«quien» usa las fotos f_* (muestra.sh); las otras dos, cuadros de los videos ya filmados."""
import glob, os, sys
AQUI = os.path.dirname(os.path.abspath(__file__)); cual, SAL = sys.argv[1], sys.argv[2]
if cual == 'quien':
    import math
    sys.path.insert(0, os.path.join(AQUI, '../maine_coon_hembra_boceto')); sys.argv = ['x', '/tmp', 'nada']
    SALE = SAL; import lamina as L
    from lamina import *
    def foto(n, c=None): im = Image.open(sorted(glob.glob(f'/tmp/peli/m_f_{n}/*.jpg'))[-1]).convert('RGB'); return im.crop(c) if c else im
    W, M, S = 2400, 48, 24; o = Image.new('RGB', (W, 7000), NOCHE); L.d = d = ImageDraw.Draw(o); y = M
    titulo(o, (W//2, y + 70), 'MAINE COON, CORAZÓN DE LEONA', F(112), g=7, sombra=10); d = L.d = ImageDraw.Draw(o); d.text((W//2, y + 166), 'Terminada y probada dentro del juego, al lado de él', font=mo(36, 600), fill=TX, anchor='mm'); y += 222
    # los dos, con sus alturas marcadas
    FOV, DIST, ALTO, CX = 30, 7.4, 1.16, .86; im = foto('dos'); k = im.height/(2*DIST*math.tan(math.radians(FOV/2))); py = lambda m: im.height/2 - (m - ALTO)*k; px = lambda m: im.width/2 - (m + CX)*k; q = Image.new('RGBA', im.size); dq = ImageDraw.Draw(q)      # +X queda a la izquierda de la foto
    for alto, col, x0, x1, t, lado in ((2.20, (255, 170, 214), px(1.15), px(-.70), 'Ella: 2,2', 'l'), (2.29, (255, 205, 104), px(-.80), px(-2.75), 'Él: 2,3', 'r')):
        yy = py(alto)
        for x in range(int(x0), int(x1), 26): dq.line([(x, yy), (x + 14, yy)], fill=(*col, 240), width=5)
        dq.text((x0 - 16 if lado == 'l' else x1 + 16, yy), t, font=mo(46, 800), fill=(*col, 255), anchor='rm' if lado == 'l' else 'lm', stroke_width=6, stroke_fill=(24, 12, 44, 255))
    im = im.convert('RGBA'); im.alpha_composite(q); im = im.convert('RGB'); h = 1000; b = min(im.height, int(py(0)) + 90); im = im.crop((0, max(0, b - h), im.width, max(h, b))); L.caja(o, im, M, y, W - 2*M, h); y += h + S
    h = 1240; L.caja(o, foto('juego'), M, y, W - 2*M, h, 'Con la cámara del juego', 'Así se ven los dos cuando juegas. Ella es la de la derecha.', tt=38, tx=28); y += h + S
    w3 = (W - 2*M - 2*S)//3; h3 = 1000
    for fila in ((('frente', 'De frente', 'Placas de acero en forma de hoja, el broche\nde leona y las orejas siempre atentas.'), ('atras', 'Por detrás', 'La trenza, la cortina remendada con oro\ny la cola de punta blanca.'), ('cara', 'La cara', 'Pestañas, una peca en la nariz\ny la tiara de hojas.')),
                 (('nada', 'Sin nada puesto', 'Solo su pelaje.'), ('normal', 'Equipo normal', 'Lo primero que se encuentra.'), ('espalda_leg', 'Equipo legendario', 'Alas de luz, una media luna y la hoja de oro.'))):
        for i, (n, t, x) in enumerate(fila): L.caja(o, foto(n), M + i*(w3 + S), y, w3, h3, t, x, tt=36, tx=26)
        y += h3 + S
    y += M - S; o.crop((0, 0, W, y)).save(SALE, quality=91); print((W, y), os.path.getsize(SALE)//1024, 'KB'); sys.exit()
src = open(os.path.join(AQUI, 'laminas.py')).read(); src = src[src.index('def cuadros'):src.index("\nhoja('MAINE COON")]
q = open(os.path.join(AQUI, 'monta.py')).read().replace('/home/claude/gatos-vs-perros', os.path.dirname(os.path.dirname(AQUI))).replace('\nmain()\n', '\n'); exec(q[:q.index('\nT = {')] + q[q.index('\nCRUZ'):]); exec(src)
if cual == 'ataques':
    h = {c[2]: (n, c[0]) for n in ('h_mandoble', 'h_defensa', 'h_furia') for c in e(n)['cosas'] if c[1] == 'hab'}
    D = {'tajo_giratorio': (.36, 640, 400, 900), 'embestida': (.40, 640, 400, 900), 'estocada_del_leon': (.20, 640, 380, 960), 'golpe_partidor': (.30, 640, 380, 900), 'corte_del_rey': (.34, 640, 360, 960), 'grito_de_guerra': (.40, 640, 360, 960), 'muro_de_acero': (.60, 660, 380, 900), 'golpe_de_pomo': (.24, 620, 360, 900), 'segundo_aliento': (.30, 640, 340, 860),
         'fortaleza': (.85, 640, 380, 960), 'rugido': (.80, 620, 330, 1000), 'salto_aplastante': (.56, 640, 420, 960), 'tajo_doble': (.24, 640, 380, 900), 'torbellino_de_acero': (.80, 640, 380, 960), 'furia_del_bosque': (.80, 640, 340, 900)}
    hoja('MAINE COON, ELLA · sus 15 habilidades', 'mandoble · defensa · furia   (cuadros del juego)', [(h[k][0], round(h[k][1] + v[0], 3), N[k], *v[1:]) for k, v in D.items()], SAL)
else:
    t = lambda n: [c[0] for c in e(n)['cosas'] if c[1] == 'calma']; a, b = t('h_emo1'), t('h_ocio1')
    hoja('MAINE COON, ELLA · lo que siente', 'todo pasa solo, según lo que le ocurre en el juego', [('h_emo1', round(a[i] + x, 3), n, 620, 320, w) for i, x, n, w in ((0, .5, 'Se asusta', 860), (1, .7, 'Se enoja', 860), (2, 1.2, 'Se ríe', 860), (3, 1.6, 'Posa orgullosa', 900), (4, 1.9, 'Se pone triste', 900))]
         + [('h_emo2', 1.9, 'Saluda a un amigo', 660, 380, 960), ('h_emo2', 5.9, 'Ronronea', 640, 350, 960), ('h_baile', 2.2, 'Baila', 640, 360, 1000)] + [('h_ocio1', round(b[i] + x, 3), n, 620, 330, w) for i, x, n, w in ((0, 1.6, 'Se lame', 860), (1, 1.5, 'Se afila las uñas en la hoja', 960), (2, 1.7, 'Acecha una polilla', 960))] + [('h_ocio2', 4.6, 'Su secreto: las cajas', 640, 420, 900)], SAL)
