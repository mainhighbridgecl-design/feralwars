"""lamina_porte.py salida.jpg : la lámina del porte (el Maine Coon es el más grande de los gatos). Usa las fotos que deja muestra.sh en /tmp/peli/m_lp_*; los guiones los escribe con --guiones."""
import json, os, subprocess, sys
AQUI = os.path.dirname(os.path.abspath(__file__)); E = '/tmp/peli/e/'
RAZAS = [('gato_siames', 'Siamés', 1.79), ('gato_gato_negro', 'Gato negro', 1.71), ('gato_angora', 'Angora', 1.71), (None, 'MAINE COON', 2.29), ('gato_mau_egipcio', 'Mau egipcio', 1.71), ('gato_esfinge', 'Esfinge', 1.79), ('gato_gato_rubio', 'Gato rubio', 1.83)]
SEP = lambda i: 0 if i == 3 else (1 if i < 3 else -1)*(1.60 + 1.28*(abs(i - 3) - 1))            # en el mundo: a la izquierda de la foto está +X, porque la cámara mira hacia +Z
FOV, DIST, ALTO = 30, 11.4, 1.18
def guiones():
    exec(open(os.path.join(AQUI, 'escenas_porte.py')).read(), {}); lee = lambda n: json.load(open(E + n + '.json'))
    def g(n, **k): json.dump(dict(k, nombre=n), open(f'{E}{n}.json', 'w'), ensure_ascii=False)
    g('lp_fila', dura=1.0, espera=2.5, ropa='S', lugar=[218, 531], hora=.15, mira=180, semilla=2, msaa=2, cosas=[[0, 'proxima', 60]] + [[0, 'amigo', r, r, 'macho', 'S', SEP(i), 0, 180] for i, (r, _, _) in enumerate(RAZAS) if r] + [[0, 'cine', 180, 0, DIST, ALTO, FOV, 0]])
    for t in 'ab': g('lp_' + t, **{**lee('gr_' + t), 'msaa': 2})
    p = lee('gr_pecho'); g('lp_pecho', **{**p, 'msaa': 2, 'cosas': [[0, 'proxima', 60], [0, 'cine', 192, 2, 4.0, 1.12, 36, 0]], 'dura': 1.0})
    g('lp_sentado', **{**p, 'msaa': 2, 'cosas': [[0, 'quieto', 34.5], [0, 'cine', 200, 6, 3.6, .84, 36, 0]], 'dura': 3.4})
    g('lp_lobo', dura=1.0, espera=2.5, ropa='S', lugar=[543, 275], hora=.33, mira=60, semilla=3, nivel=30, msaa=2, cosas=[[0, 'bicho', 'l', 'lobo_alfa', 1.9, 1.1, {'quieto': 1, 'vida': 9}], [.02, 'trae', 'l', 2.5, 0], [.02, 'encara', 'l'], [.03, 'foco', 'l', .5], [0, 'cineR', -74, 2, 10.2, 1.80, 34, 0]])
    print('ahora: varias.sh "lp_fila|0.5|1|/tmp/ch/x.jpg|2400x1080" "lp_a|2.45|1|/tmp/ch/x.jpg|1920x1080" "lp_b|2.45|1|/tmp/ch/x.jpg|1920x1080" "lp_pecho|0.6|1|/tmp/ch/x.jpg|1200x1200" "lp_sentado|3.0|1|/tmp/ch/x.jpg|1200x1200" "lp_lobo|0.7|1|/tmp/ch/x.jpg|1200x1200"')
if '--guiones' in sys.argv: guiones(); sys.exit()
import glob, math
SAL = sys.argv[1]; sys.path.insert(0, os.path.join(AQUI, '../maine_coon_boceto')); sys.argv = ['x', 'nada']
import lamina as L
from lamina import *
def foto(n, caja=None):
    im = Image.open(sorted(glob.glob(f'/tmp/peli/m_{n}/*.jpg'))[-1]).convert('RGB'); return im.crop(caja) if caja else im
W, M, S = 2400, 48, 24; o = Image.new('RGB', (W, 5000), NOCHE); L.d = d = ImageDraw.Draw(o); y = M
titulo(o, (W//2, y + 66), 'EL MÁS GRANDE DE LOS GATOS', F(C9, 100), g=7, sombra=10); d = L.d = ImageDraw.Draw(o); d.text((W//2, y + 160), 'De 1,9 a 2,3 bloques, y sin el corazón en el pecho', font=mo(36, 600), fill=TX, anchor='mm'); y += 216
# la fila, con las dos alturas marcadas
h = 860; im = foto('lp_fila'); k = im.height/(2*DIST*math.tan(math.radians(FOV/2))); py = lambda m: im.height/2 - (m - ALTO)*k; px = lambda m: im.width/2 - m*k                 # +X queda a la izquierda
q = Image.new('RGBA', im.size); dq = ImageDraw.Draw(q)
for alto, col, x0, x1 in ((2.29, (255, 205, 104), px(SEP(0)) - 150, px(SEP(6)) + 150), (1.73, (190, 220, 255), px(SEP(0)) - 150, px(SEP(6)) + 150)):
    yy = py(alto)
    for x in range(int(x0), int(x1), 26): dq.line([(x, yy), (x + 14, yy)], fill=(*col, 235), width=4)
    dq.text((x0 - 14, yy), f'{math.floor(alto*10 + .5)/10:.1f}'.replace('.', ','), font=mo(40, 800), fill=(*col, 255), anchor='rm', stroke_width=5, stroke_fill=(24, 12, 44, 255))
for i, (r, n, a) in enumerate(RAZAS): dq.text((px(SEP(i)), py(0) + (62 if r is None else 58)), n, font=mo(36 if r is None else 30, 800 if r is None else 700), fill=(255, 205, 104, 255) if r is None else (240, 236, 250, 255), anchor='mm', stroke_width=5, stroke_fill=(24, 12, 44, 255))
im = im.convert('RGBA'); im.alpha_composite(q); im = im.convert('RGB'); b = int(py(0)) + 116; im = im.crop((0, b - h, im.width, b)); L.caja(o, im, M, y, W - 2*M, h); y += h + S
# antes y ahora, con la cámara del juego
w2 = (W - 2*M - S)//2; h2 = 800
for i, (n, t, x) in enumerate((('lp_a', 'Antes', 'Con la cámara del juego se veía\nde la altura de los demás.'), ('lp_b', 'Ahora', 'Se nota quién es el más grande.\nLa cámara sube un poco con él.'))): L.caja(o, foto(n, (230, 60, 230 + 1330, 60 + 922)), M + i*(w2 + S), y, w2, h2, t, x, tt=36, tx=26)
y += h2 + S; w3 = (W - 2*M - 2*S)//3; h3 = 900
for i, (n, t, x) in enumerate((('lp_pecho', 'Sin el corazón', 'En el pecho queda solo su pelo,\nlargo hasta la panza.'), ('lp_sentado', 'Sentado', 'Tampoco queda ninguna marca\nal sentarse.'), ('lp_lobo', 'Con el Lobo feroz', 'Los jefes no cambiaron: siguen\nsiendo mucho más grandes.'))): L.caja(o, foto(n, (225, 110, 1105, 1164) if n == 'lp_lobo' else None), M + i*(w3 + S), y, w3, h3, t, x, tt=34, tx=25)
y += h3 + M; o.crop((0, 0, W, y)).save(SAL, quality=91); print((W, y), os.path.getsize(SAL)//1024, 'KB')
