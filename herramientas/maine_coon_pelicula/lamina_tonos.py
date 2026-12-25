"""lamina_tonos.py salida.jpg : la lámina de lo que se puede cambiar al crear al Maine Coon (pelaje, rayas, modelo de rayas y ojos).
Primero las fotos: lamina_tonos.py --planes deja en /tmp/tn/l los tres planes (pe, mo, oj); cada uno se saca con tonos.tscn (PLAN=…json SALIDA=…png, con xvfb-run).
Las de la pantalla (/tmp/tn/hd/*_modelo.jpg, *_ojos.jpg, *_rayas.jpg) son capturas de 1920x1080 de juego3d/escenas/personalizar.gd."""
import glob, json, math, os, sys
AQUI = os.path.dirname(os.path.abspath(__file__)); FO = '/tmp/tn/l/'; HD = '/tmp/tn/hd/'
T = json.load(open(os.path.join(AQUI, '../../arte3d/vivos/gato_maine_coon/datos.json')))['tonos']
# [pelaje, rayas, modelo, ojos], animación, segundo, giro
PE = [([0, 0, 0, 0], 'Saludo', .95, 20), ([1, 4, 0, 2], 'Orgullo', 1.6, 18), ([2, 4, 1, 0], 'Risa', 1.15, 24), ([3, 1, 1, 1], 'Enojo', 1.0, 16), ([4, 5, 0, 3], 'Se_lame', 1.5, 26), ([5, 1, 5, 1], 'Sorpresa', .55, 18),
      ([6, 3, 0, 6], 'Guardia_libre', .5, 22), ([7, 3, 0, 4], 'Carino', 1.6, 18), ([8, 2, 0, 7], 'Victoria', .95, 20), ([9, 5, 2, 2], 'Baile', .75, 18), ([10, 10, 1, 0], 'Se_peina', 1.5, 24), ([11, 2, 0, 5], 'Libre', 1.0, 20)]
MO = [[0, 0, 0, 0], [3, 1, 1, 1], [2, 4, 2, 2], [7, 1, 3, 4], [1, 4, 4, 4], [5, 1, 5, 1], [6, 2, 6, 2], [7, 3, 7, 5], [4, 0, 8, 0]]
OJ = [[0, 0, 0, 0], [5, 1, 5, 1], [1, 4, 2, 2], [4, 5, 0, 3], [7, 1, 4, 4], [6, 3, 0, 5], [3, 1, 1, 6], [8, 2, 0, 7], [7, 1, 3, 8], [5, 2, 0, 9]]
if '--planes' in sys.argv:
    os.makedirs(FO, exist_ok=True); g = lambda n, **k: json.dump(dict(sin_fondo=True, **k), open(FO + n + '.json', 'w'))
    g('pe', celda=[384, 470], columnas=6, fotos=[dict(t=t, g=a, clip=c, s=s, cam=[1.42, 5.15, 1.13]) for t, c, s, a in PE])
    g('mo', celda=[256, 330], columnas=9, fotos=[dict(t=t, g=-32, clip='Libre', s=1.0, cam=[1.36, 5.25, 1.10], lado=.17) for t in MO] + [dict(t=t, g=150, clip='Caminar_libre', s=.3, cam=[1.36, 5.25, 1.10], lado=-.12) for t in MO])
    g('oj', celda=[448, 300], columnas=5, fotos=[dict(t=t, g=(16, -14)[i % 2], clip='Libre', s=1.0, cam=[1.74, 2.45, 1.70]) for i, t in enumerate(OJ)]); sys.exit()
SAL = sys.argv[1]; sys.path.insert(0, os.path.join(AQUI, '../maine_coon_boceto')); sys.argv = ['x', 'nada']
import lamina as L
from lamina import *

# la cola de la muestra, igual que Muestra.cola en personalizar.gd
def bez(t):
    a, b, c, e = (np.array(p, float) for p in ((-1.02, .10), (-.45, 1.10), (.72, .92), (.50, -.98))); u = 1 - t; v = 3*u*u*(b - a) + 6*u*t*(c - b) + 3*t*t*(e - c); v /= np.linalg.norm(v)
    an = .17 + .27*math.sin(math.pi*min(1, max(0, (t + .10)/1.06)))**.8; an *= 1 - (t - .80)/.20*.72 if t > .80 else 1; return u**3*a + 3*u*u*t*b + 3*u*t*t*c + t**3*e, v, np.array([v[1], -v[0]]), an
def cola(o, cx, cy, r, pelo, raya, S=4):
    col = lambda c: [np.array([min(255, 255*x/.774) for x in q]) for q in c]; pelo, raya = col(pelo), col(raya); w = int(r*2.6); im = Image.new('RGBA', (w*S, w*S)); d = ImageDraw.Draw(im); mz = lambda a, b, t: tuple(int(x) for x in a + (b - a)*t); P = lambda p: tuple((np.asarray(p)*r + w/2)*S); n = 13
    for i in range(n, -1, -1):
        p, v, q, an = bez(i/n*.90); c = raya if i >= n - 2 or i % 4 in (1, 2) else pelo
        if i < n: p2, _, q2, a2 = bez((i + 1)/n*.90); d.polygon([P(p + q*an*.8), P(p - q*an*.8), P(p2 - q2*a2*.8), P(p2 + q2*a2*.8)], fill=mz(c[1], c[2], .6))
        m = 5 if an > .33 else 4 if an > .24 else 3; l = .40 if i < n else .46
        for k in sorted(range(m), key=lambda k: -abs(k - (m - 1)/2)):
            s = (k - (m - 1)/2)/((m - 1)/2); b = p + q*s*an*.80; dd = v + q*s*(.42 if i < n - 1 else .10); dd /= np.linalg.norm(dd); qq = np.array([dd[1], -dd[0]]); h = an*1.15/(m - 1); up, tip = b - dd*l*.42, b + dd*l*.72; os_ = .15*((i*5 + k*3) % 3)
            A, B = mz(c[0], c[1], .25 + os_), mz(c[1], c[2], .45 + os_); luz = qq @ [-.6, -.8] > 0; d.polygon([P(up), P(b - qq*h - dd*.02), P(tip)], fill=B if luz else A); d.polygon([P(up), P(tip), P(b + qq*h - dd*.02)], fill=A if luz else B)
    im = im.resize((w, w), Image.LANCZOS); o.paste(im, (int(cx - w/2), int(cy - w/2)), im)

W, M, S = 2400, 48, 24; o = Image.new('RGB', (W, 6000), NOCHE); d = ImageDraw.Draw(o); y = M
titulo(o, (W//2, y + 66), 'TU MAINE COON, A TU GUSTO', F(C9, 104), g=7, sombra=10); d = ImageDraw.Draw(o)
d.text((W//2, y + 162), 'Se elige al crear el personaje. Cambia cómo se ve: su raza, su clase y sus habilidades quedan igual.', font=mo(36, 600), fill=TX, anchor='mm'); y += 218
def panel(h):
    """Una placa violeta con luz al medio."""
    w = W - 2*M; yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); k = np.clip(1 - np.hypot((xx - w/2)/(w*.62), (yy - h*.55)/(h*.85)), 0, 1)[..., None]; a = np.array([24, 18, 50], np.float32) + (np.array([88, 62, 128], np.float32) - np.array([24, 18, 50], np.float32))*k**1.2
    m = Image.new('L', (w, h), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, w - 1, h - 1), 18, fill=255); o.paste(Image.fromarray(a.astype('uint8')), (M, y), m); ImageDraw.Draw(o).rounded_rectangle((M, y, M + w - 1, y + h - 1), 18, outline=MARCO, width=3)
def rotulo(t, x=''): d = ImageDraw.Draw(o); f = mo(40, 800); d.text((M + 34, y + 26), t, font=f, fill=OR); d.text((M + 34 + d.textlength(t, font=f) + 22, y + 34), x, font=mo(30, 550), fill=TX)
def nombre(cx, cy, t, n=28): d = ImageDraw.Draw(o); d.text((cx, cy), t, font=mo(n, 750), fill=TX, anchor='mm', stroke_width=4, stroke_fill=(24, 12, 44))
def pegar(im, x, y_, sombra=None):
    if sombra: s = Image.new('L', im.size, 0); cx, cy, a, b = sombra; ImageDraw.Draw(s).ellipse((cx - a, cy - b, cx + a, cy + b), fill=150); s = s.filter(ImageFilter.GaussianBlur(9)); o.paste((14, 8, 30), (x, y_), s)
    o.paste(im, (x, y_), im)
# la pantalla
P = lambda n: Image.open(sorted(glob.glob(HD + f'*_{n}.jpg'))[-1]).convert('RGB').crop((140, 70, 1781, 1011)); w2 = 746; h2 = 428; w1 = W - 2*M - S - w2; h1 = 2*h2 + S
L.caja(o, P('modelo'), M, y, w1, h1); L.caja(o, P('rayas'), M + w1 + S, y, w2, h2); L.caja(o, P('ojos'), M + w1 + S, y + h2 + S, w2, h1 - h2 - S); y += h1 + S
# pelajes
f = Image.open(FO + 'pe.png'); cw, ch = f.width//6, f.height//2; h = 2*(ch + 34) + 78; panel(h); rotulo(f"{len(T['pelaje'])} pelajes", 'De los de verdad y de los que solo existen aquí')
for i, q in enumerate(T['pelaje']): cx, cy = M + (i % 6)*cw, y + 62 + (i//6)*(ch + 34); pegar(f.crop((i % 6*cw, i//6*ch, (i % 6 + 1)*cw, (i//6 + 1)*ch)), cx, cy, (cw//2, ch - 46, 112, 20)); nombre(cx + cw//2, cy + ch - 2, q['n'])
y += h + S
# colores de rayas
h = 330; panel(h); rotulo(f"{len(T['raya'])} colores de rayas", 'La muestra es su cola, con el pelaje que lleva puesto'); n = len(T['raya']); cw = (W - 2*M - 60)/n
for i, q in enumerate(T['raya']): cx = M + 30 + cw*(i + .5); cola(o, cx + 4, y + 176, 72, T['pelaje'][(0, 1, 5, 7)[i % 4] if i not in (2, 3, 5) else (0, 0, 3, 2, 0, 4)[i]]['c'][1:4], q['c']); nombre(cx, y + h - 36, q['n'], 26)
y += h + S
# modelos
f = Image.open(FO + 'mo.png'); cw, ch = f.width//9, f.height//2; h = 2*ch + 120; panel(h); rotulo(f"{len(T['dibujo'])} modelos de rayas", 'Por delante y por detrás')
for i, q in enumerate(T['dibujo']):
    for k in (0, 1): pegar(f.crop((i*cw, k*ch, (i + 1)*cw, (k + 1)*ch)), M + i*cw, y + 62 + k*(ch - 6), (cw//2 + (-18, 12)[k], ch - 32, 66, 12))
    nombre(M + i*cw + cw//2, y + h - 38, q['n'])
y += h + S
# ojos
f = Image.open(FO + 'oj.png'); cw, ch = f.width//5, f.height//2; an = (W - 2*M - 34*2)//5; h = 2*(ch + 58) + 86; panel(h); rotulo(f"{len(T['ojo'])} colores de ojos", 'Dos de ellos, con un ojo de cada color')
for i, q in enumerate(T['ojo']):
    cx, cy = M + 34 + (i % 5)*an + (an - cw)//2, y + 84 + (i//5)*(ch + 58); im = f.crop((i % 5*cw, i//5*ch, (i % 5 + 1)*cw, (i//5 + 1)*ch)); a = np.asarray(im).copy(); a[-60:, :, 3] = (a[-60:, :, 3]*np.linspace(1, 0, 60)[:, None]).astype('uint8'); pegar(Image.fromarray(a), cx, cy); nombre(cx + cw//2, cy + ch + 14, q['n'])
y += h + M; o.crop((0, 0, W, y)).save(SAL, quality=90); print((W, y), os.path.getsize(SAL)//1024, 'KB')
