"""lamina_rasgos.py salida.jpg : la segunda lámina de lo que se puede cambiar (melena, pecho y patas, nariz, marcas) y la peluquería de Miraluna.
Primero las fotos: lamina_rasgos.py --planes deja en /tmp/tn/l los planes (me, pa, na, ma); cada uno se saca con tonos.tscn (PLAN=…json SALIDA=…png, con xvfb-run).
Las del puesto (/tmp/tn/hd/puesto.jpg, rulo.jpg) son del juego (peli.tscn, orden «fija») y la de la pantalla (/tmp/tn/hd/pelu.jpg), una captura de 1920x1080."""
import json, math, os, sys
AQUI = os.path.dirname(os.path.abspath(__file__)); FO = '/tmp/tn/l/'; HD = '/tmp/tn/hd/'
T = json.load(open(os.path.join(AQUI, '../../arte3d/vivos/gato_maine_coon/datos.json')))['tonos']
# el look completo de cada foto: [pelaje, rayas, modelo, ojos, patas, nariz, marcas, melena]
ME = [[3, 1, 1, 1, 0, 0, 0, 0], [0, 0, 0, 0, 0, 0, 0, 1], [8, 2, 0, 7, 0, 0, 0, 2], [6, 2, 0, 4, 0, 0, 0, 3]]
PA = [[0, 0, 0, 0, i, 0, 0, 0] for i in range(7)]
NA = [[p, r, d, o, 0, i, 3, 0] for i, (p, r, d, o) in enumerate(((0, 0, 0, 0), (7, 3, 0, 4), (5, 1, 0, 1), (4, 5, 0, 3), (2, 4, 2, 2), (9, 5, 8, 7)))]
MA = [[0, 0, 0, 0, 0, 0, i, 0] for i in range(4)]
if '--planes' in sys.argv:
    os.makedirs(FO, exist_ok=True); g = lambda n, **k: json.dump(dict(sin_fondo=True, **k), open(FO + n + '.json', 'w'))
    g('me', celda=[286, 430], columnas=8, fotos=[dict(t=t, g=a, clip='Libre', s=1.0, cam=[1.62, 4.2, 1.32]) for t in ME for a in (14, 194)])
    g('pa', celda=[328, 430], columnas=7, fotos=[dict(t=t, g=14, clip='Libre', s=1.0, cam=[1.36, 5.25, 1.08]) for t in PA])
    g('na', celda=[380, 430], columnas=6, fotos=[dict(t=t, g=4, clip='Sentado', s=1.0, cam=[1.06, 3.55, .84]) for t in NA])
    g('ma', celda=[330, 420], columnas=8, fotos=[f for t in MA for f in (dict(t=t, g=38, clip='Libre', s=1.0, cam=[1.80, 1.9, 1.72], lado=-.08), dict(t=t, g=42, clip='Se_estira', s=1.0, cam=[1.16, 1.9, 1.08], lado=-.06))]); sys.exit()
SAL = sys.argv[1]; sys.path.insert(0, os.path.join(AQUI, '../maine_coon_boceto')); sys.argv = ['x', 'nada']
import lamina as L
from lamina import *

W, M, S = 2400, 48, 24; o = Image.new('RGB', (W, 6000), NOCHE); d = ImageDraw.Draw(o); y = M
def panel(h):
    """Una placa violeta con luz al medio."""
    w = W - 2*M; yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); k = np.clip(1 - np.hypot((xx - w/2)/(w*.62), (yy - h*.55)/(h*.85)), 0, 1)[..., None]; a = np.array([24, 18, 50], np.float32) + (np.array([88, 62, 128], np.float32) - np.array([24, 18, 50], np.float32))*k**1.1
    m = Image.new('L', (w, h), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, w - 1, h - 1), 18, fill=255); o.paste(Image.fromarray(a.astype('uint8')), (M, y), m); ImageDraw.Draw(o).rounded_rectangle((M, y, M + w - 1, y + h - 1), 18, outline=MARCO, width=3)
def rotulo(t, x=''): d = ImageDraw.Draw(o); f = mo(40, 800); d.text((M + 34, y + 26), t, font=f, fill=OR); d.text((M + 34 + d.textlength(t, font=f) + 22, y + 34), x, font=mo(30, 550), fill=TX)
def nombre(cx, cy, t, n=28): d = ImageDraw.Draw(o); d.text((cx, cy), t, font=mo(n, 750), fill=TX, anchor='mm', stroke_width=4, stroke_fill=(24, 12, 44))
def pegar(im, x, y_, sombra=None):
    if sombra: s = Image.new('L', im.size, 0); cx, cy, a, b = sombra; ImageDraw.Draw(s).ellipse((cx - a, cy - b, cx + a, cy + b), fill=150); s = s.filter(ImageFilter.GaussianBlur(9)); o.paste((14, 8, 30), (x, y_), s)
    o.paste(im, (x, y_), im)
def sin_pie(im, n=60): a = np.asarray(im).copy(); a[-n:, :, 3] = (a[-n:, :, 3]*np.linspace(1, 0, n)[:, None]).astype('uint8'); return Image.fromarray(a)

titulo(o, (W//2, y + 66), 'MÁS RASGOS, Y PELUQUERÍA', F(C9, 104), g=7, sombra=10); d = ImageDraw.Draw(o)
d.text((W//2, y + 162), 'Cuatro cosas más para elegir al crearlo. Y en Miraluna, Rulo te cambia el look cuando quieras.', font=mo(36, 600), fill=TX, anchor='mm'); y += 218
# el puesto, el peluquero y la pantalla
P = lambda n: Image.open(HD + n + '.jpg').convert('RGB'); h1 = 900; w1 = 1540; w2 = W - 2*M - S - w1; h2 = (h1 - S)//2
L.caja(o, P('puesto'), M, y, w1, h1); L.caja(o, P('rulo'), M + w1 + S, y, w2, h2); L.caja(o, P('pelu').crop((140, 70, 1781, 1011)), M + w1 + S, y + h2 + S, w2, h1 - h2 - S); y += h1 + S
def leyenda(t, x, y_, w): d = ImageDraw.Draw(o); d.rounded_rectangle((x, y_, x + w, y_ + 66), 14, fill=(20, 14, 42)); d.text((x + w//2, y_ + 33), t, font=mo(30, 700), fill=TX, anchor='mm')
leyenda('La peluquería de Miraluna: 50 de oro por cambio', M + 26, y - S - 92, 860); leyenda('Rulo, el peluquero', M + w1 + S + 20, y - S - h1 + h2 - 86, 330)
# melena
f = Image.open(FO + 'me.png'); cw, ch = f.width//8, f.height; h = ch + 122; panel(h); rotulo('Melena', 'Suelta o con trenzas, nunca corta. Las trenzas cuelgan y se mueven con él')
for i, q in enumerate(T['melena']):
    for k in (0, 1): j = 2*i + k; pegar(sin_pie(f.crop((j*cw, 0, (j + 1)*cw, ch)), 50), M + 6 + j*cw, y + 66)
    nombre(M + 6 + (2*i + 1)*cw, y + h - 34, q['n'], 30)
y += h + S
# pecho y patas
f = Image.open(FO + 'pa.png'); cw, ch = f.width//7, f.height; h = ch + 116; panel(h); rotulo('Pecho y patas', 'El pecho, los guantes y los calcetines')
for i, q in enumerate(T['claro']): pegar(f.crop((i*cw, 0, (i + 1)*cw, ch)), M + 4 + i*cw, y + 60, (cw//2, ch - 40, 92, 16)); nombre(M + 4 + i*cw + cw//2, y + h - 34, q['n'], 28)
y += h + S
# nariz
f = Image.open(FO + 'na.png'); cw, ch = f.width//6, f.height; h = ch + 140; panel(h); rotulo('Nariz y almohadillas', 'La de siempre va con el pelaje; las demás, con cualquiera')
for i, q in enumerate(T['nariz']): pegar(f.crop((i*cw, 0, (i + 1)*cw, ch)), M + 12 + i*cw, y + 82, (cw//2, ch - 50, 130, 18)); nombre(M + 12 + i*cw + cw//2, y + h - 34, q['n'], 28)
y += h + S
# marcas
f = Image.open(FO + 'ma.png'); cw, ch = f.width//8, f.height; h = ch + 140; panel(h); rotulo('Marcas', 'La cicatriz de la ceja, los tajos del costado y el mordisco de la oreja')
for i, q in enumerate(T['marca']):
    x = M + 34 + i*560
    for k, x0, a in ((0, 0, 316), (1, 328, 204)):
        l = f.crop(((2*i + k)*cw + (cw - a)//2, 0, (2*i + k)*cw + (cw + a)//2, ch - 20)); b = Image.new('RGB', l.size, (58, 40, 90)); b.paste(l, (0, 0), l); L.caja(o, b, x + x0, y + 88, a, ch - 20)
    nombre(x + 266, y + h - 34, q['n'], 30)
y += h + M; o.crop((0, 0, W, y)).save(SAL, quality=90); print((W, y), os.path.getsize(SAL)//1024, 'KB')
