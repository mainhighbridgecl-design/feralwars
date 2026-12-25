"""lamina.py: arma el póster y la lámina del boceto con las fotos de tomas.py y poster.py. Mismo orden que los del macho, para verlos de a dos."""
import sys, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops
import numpy as np
import foto; FU = os.path.join(os.path.dirname(foto.HERR), 'juego', 'fuentes', ''); D = foto.TMP + '/S/'; SAL = sys.argv[1]
F = lambda t: ImageFont.truetype(FU + 'Cardo-Bold.ttf', t)
def mo(t, w=600): f = ImageFont.truetype(FU + 'Montserrat.ttf', t); f.set_variation_by_axes([w]); return f
ORO, NOCHE, TX, OR, MARCO = ((255, 246, 214), (246, 160, 74), (66, 22, 62)), (34, 20, 48), (246, 238, 250), (255, 208, 124), (206, 150, 84)
def titulo(im, xy, txt, fu, c0=ORO[0], c1=ORO[1], borde=ORO[2], g=8, ancla='mm', sombra=14, corte=.30):
    W, H = im.size; m = Image.new('L', (W, H), 0); ImageDraw.Draw(m).text(xy, txt, font=fu, fill=255, anchor=ancla); b = Image.new('L', (W, H), 0); ImageDraw.Draw(b).text(xy, txt, font=fu, fill=255, anchor=ancla, stroke_width=g); s = b.filter(ImageFilter.GaussianBlur(sombra)); im.paste((58, 16, 58), (0, sombra//2), s.point(lambda v: int(v*.62))); im.paste(borde, (0, 0), b); y0, y1 = m.getbbox()[1], m.getbbox()[3]; gr = Image.new('RGB', (1, y1 - y0))
    for i in range(y1 - y0): t = max(0, (i/max(1, y1 - y0 - 1) - corte)/(1 - corte)); gr.putpixel((0, i), tuple(int(a*(1 - t) + q*t) for a, q in zip(c0, c1)))
    G = Image.new('RGB', (W, H)); G.paste(gr.resize((W, y1 - y0)), (0, y0)); im.paste(G, (0, 0), m)
def poster():
    im = Image.open(D + 'poster.png').convert('RGB'); W, H = im.size; a = np.asarray(im).astype(np.float32); y = np.linspace(0, 1, H, dtype=np.float32)[:, None, None]; a *= 1 - .22*np.clip((.18 - y)/.18, 0, 1) - .62*np.clip((y - .90)/.10, 0, 1); im = Image.fromarray(a.clip(0, 255).astype('uint8')); k = W/1600
    titulo(im, (W//2, int(158*k)), 'MAINE COON', F(int(196*k)), g=int(11*k), sombra=int(18*k)); titulo(im, (W//2, int(318*k)), 'corazón de leona', F(int(88*k)), (255, 252, 242), (255, 226, 190), g=int(6*k), sombra=int(10*k), corte=0)
    ImageDraw.Draw(im).text((W//2, H - int(58*k)), 'LA CAZADORA DE LOS GATOS  ·  BOCETO', font=mo(int(38*k), 700), fill=(250, 240, 252), anchor='mm'); im.save(SAL + '/Maine_Coon_hembra_1_Poster.jpg', quality=93); print(im.size)
def caja(o, im, x, y, w, h, tit=None, txt=None, r=18, tt=30, tx=22):
    q = im.convert('RGB'); e = max(w/q.width, h/q.height); q = q.resize((round(q.width*e), round(q.height*e)), Image.LANCZOS) if abs(e - 1) > .002 else q; a, b = (q.width - w)//2, (q.height - h)//2; q = q.crop((a, b, a + w, b + h)); m = Image.new('L', (w, h), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, w - 1, h - 1), r, fill=255); o.paste(q, (x, y), m); d = ImageDraw.Draw(o)
    if tit:
        n = txt.count('\n') + 1 if txt else 0; hh = 24 + tt + 14 + n*(tx + 7) + 14; al = hh + 46; g = Image.new('L', (w, al), 0); gd = ImageDraw.Draw(g)
        for i in range(al): gd.line((0, i, w, i), fill=int(234*min(1, i/78)))
        gm = Image.new('L', (w, al), 0); ImageDraw.Draw(gm).rounded_rectangle((0, -60, w - 1, al - 1), r, fill=255); o.paste(Image.new('RGB', (w, al), (30, 14, 42)), (x, y + h - al), ImageChops.multiply(g, gm)); d.text((x + 24, y + h - hh + 6), tit, font=mo(tt, 800), fill=OR)
        if txt: d.multiline_text((x + 24, y + h - hh + 6 + tt + 12), txt, font=mo(tx, 550), fill=TX, spacing=6)
    d.rounded_rectangle((x, y, x + w - 1, y + h - 1), r, outline=MARCO, width=3)
def lamina():
    W, M, S = 2400, 48, 24; o = Image.new('RGB', (W, 8000), NOCHE); d = ImageDraw.Draw(o); I = lambda n: Image.open(D + n + '.png'); y = M
    titulo(o, (W//2, y + 70), 'MAINE COON, CORAZÓN DE LEONA', F(118), g=7, sombra=10); d.text((W//2, y + 168), 'Mi boceto de la cazadora de los gatos', font=mo(36, 600), fill=TX, anchor='mm'); y += 224
    w3 = (W - 2*M - 2*S)//3; h3 = 960; w4 = (W - 2*M - 3*S)//4
    def tres(L):
        for i, (n, t, x) in enumerate(L): caja(o, I(n), M + i*(w3 + S), y, w3, h3, t, x, tt=34, tx=25)
    tres((('quieto', 'De frente', 'Durazno a rayas, guantes crema, una peca en la\nnariz y placas de acero con forma de hoja.'), ('espalda', 'Como la ves al jugar', 'La espalda es lo que más se mira: la trenza, la\ncapa remendada y la cola de punta blanca.'), ('salto', 'Cuando pelea', 'Él ruge y arremete. Ella espera callada en el\npasto, salta una sola vez y acierta.'))); y += h3 + S
    for i, (n, t, x) in enumerate((('cara', 'La cara', 'Tranquila, de ojos grandes, y sin una sola\ncicatriz: a ella no la tocan.'), ('trenza', 'La trenza', 'Toda la melena va atrás, para que no\nle tape los ojos cuando acecha.'), ('cortina', 'La capa', 'Es una cortina, su primera presa. Los tres\nrasguños los cosió con hilo de oro.'), ('broche', 'El broche', 'Una leona de oro que duerme. Abre los\nojos cuando ella ruge.'),
                                   ('mandoble', 'El mandoble', 'Como el de él, pero sin una mella. Cada\nrayita es una pelea ganada.'), ('juguete', 'El juguete', 'Plumas con cascabel, colgadas del pomo.\nLa única presa que se le escapó.'), ('carton', 'La caja plegada', 'Va siempre en el cinto, al revés, por si\nencuentra dónde armarla.'), ('cola', 'La cola', 'Más larga que la de él. La punta blanca es\npara que la sigan en el pasto alto.'))): caja(o, I(n), M + (i % 4)*(w4 + S), y + (i//4)*(w4 + S), w4, w4, t, x, tt=32, tx=23)
    y += 2*(w4 + S); hh = 860; caja(o, I('caja'), M, y, W - 2*M, hh); q = o.crop((0, y, W, y + hh)); titulo(q, (M + 60, 150), 'SU SECRETO', F(100), g=6, sombra=10, ancla='lm'); o.paste(q, (0, y)); d = ImageDraw.Draw(o)
    d.multiline_text((M + 62, y + 238), 'Es la que de verdad gana las peleas,\ny no se lo dice a nadie.\n\nPero si ve una caja, se acabó la caza.\nSi cabe, se sienta.\nSi no cabe, también.', font=mo(37, 650), fill=(255, 248, 252), spacing=13, stroke_width=4, stroke_fill=(56, 18, 58)); y += hh + S
    caja(o, I('pareja'), M, y, W - 2*M, hh); d = ImageDraw.Draw(o)
    for f, t in ((.365, 'Él: 2,3 bloques'), (.632, 'Ella: 2,1 bloques')): d.text((M + int((W - 2*M)*f), y + hh - 32), t, font=mo(34, 800), fill=OR, anchor='mm', stroke_width=6, stroke_fill=(46, 16, 50))
    y += hh + S; tres((('sola', 'Sin nada puesto', 'Solo su pelaje, sin dibujos en el pecho ni en la\npanza. La ropa se le pone y se le saca por partes.'), ('sola_e', 'Sin nada, por detrás', 'La trenza queda siempre, porque es su pelo.\nLas argollas de oro vienen con el casco.'), ('acecho', 'Al acecho', 'Su manera de esperar: una mano en el suelo,\nla espada atrás y los ojos bien abiertos.'))); y += h3 + S
    caja(o, I('hoy'), M, y, W - 2*M, hh); d = ImageDraw.Draw(o)
    for f, t in ((.375, 'La de hoy'), (.622, 'El boceto')): d.text((M + int((W - 2*M)*f), y + hh - 32), t, font=mo(34, 800), fill=OR, anchor='mm', stroke_width=6, stroke_fill=(46, 16, 50))
    y += hh + M; o = o.crop((0, 0, W, y)); o.save(SAL + '/Maine_Coon_hembra_2_Lamina.jpg', quality=90); print(o.size)
if len(sys.argv) < 3 or 'poster' in sys.argv: poster()
if len(sys.argv) < 3 or 'lamina' in sys.argv: lamina()
