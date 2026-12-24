"""lamina.py [poster] [lamina] : arma el póster y la lámina del boceto del Maine Coon con las tomas de /tmp/mc (L_<variante>.png, hechas con tomas.py)"""
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops
import numpy as np, sys
D = '/tmp/mc/L_'; FU = '/tmp/lobo/fuentes/'; C9 = FU + 'cinzel-latin-900-normal.ttf'; C7 = FU + 'cinzel-latin-700-normal.ttf'; MO = '/usr/share/fonts/truetype/google-fonts/ofl/montserrat/Montserrat[wght].ttf'
F = lambda p, t: ImageFont.truetype(p, t)
def mo(t, w=600): f = ImageFont.truetype(MO, t); f.set_variation_by_axes([w]); return f
ORO, NOCHE = ((255, 244, 196), (244, 146, 40), (44, 20, 62)), (23, 20, 52)
TX, OR, MARCO = (240, 236, 250), (255, 205, 104), (196, 142, 62)

def titulo(im, xy, txt, fu, c0=ORO[0], c1=ORO[1], borde=ORO[2], g=8, ancla='mm', sombra=14, corte=.30):
    """Letras de oro que bajan a naranjo, con borde de noche y sombra."""
    W, H = im.size; m = Image.new('L', (W, H), 0); ImageDraw.Draw(m).text(xy, txt, font=fu, fill=255, anchor=ancla); b = Image.new('L', (W, H), 0); ImageDraw.Draw(b).text(xy, txt, font=fu, fill=255, anchor=ancla, stroke_width=g); s = b.filter(ImageFilter.GaussianBlur(sombra)); im.paste((22, 10, 40), (0, sombra//2), s.point(lambda v: int(v*.70))); im.paste(borde, (0, 0), b); y0, y1 = m.getbbox()[1], m.getbbox()[3]; gr = Image.new('RGB', (1, y1 - y0))
    for i in range(y1 - y0): t = max(0, (i/max(1, y1 - y0 - 1) - corte)/(1 - corte)); gr.putpixel((0, i), tuple(int(a*(1 - t) + q*t) for a, q in zip(c0, c1)))
    G = Image.new('RGB', (W, H)); G.paste(gr.resize((W, y1 - y0)), (0, y0)); im.paste(G, (0, 0), m)

def poster():
    im = Image.open(D + 'poster.png').convert('RGB'); W, H = im.size; a = np.asarray(im).astype(np.float32); y = np.linspace(0, 1, H, dtype=np.float32)[:, None, None]; a *= 1 - .30*np.clip((.20 - y)/.20, 0, 1) - .60*np.clip((y - .88)/.12, 0, 1); im = Image.fromarray(a.clip(0, 255).astype('uint8')); k = W/1600
    titulo(im, (W//2, int(150*k)), 'MAINE COON', F(C9, int(202*k)), g=int(11*k), sombra=int(18*k)); titulo(im, (W//2, int(292*k)), 'corazón de león', F(C7, int(70*k)), (255, 250, 236), (255, 226, 168), g=int(6*k), sombra=int(10*k), corte=0)
    ImageDraw.Draw(im).text((W//2, H - int(58*k)), 'EL GUERRERO DE LOS GATOS  ·  BOCETO', font=mo(int(38*k), 700), fill=(246, 238, 255), anchor='mm'); im.save('/tmp/mc/Maine_Coon_1_Poster.jpg', quality=93); print(im.size)

def caja(o, im, x, y, w, h, tit=None, txt=None, r=18, tt=30, tx=22, foco=(.5, .5)):
    q = im.convert('RGB'); e = max(w/q.width, h/q.height); q = q.resize((round(q.width*e), round(q.height*e)), Image.LANCZOS); a, b = round((q.width - w)*foco[0]), round((q.height - h)*foco[1]); q = q.crop((a, b, a + w, b + h)); m = Image.new('L', (w, h), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, w - 1, h - 1), r, fill=255); o.paste(q, (x, y), m); d = ImageDraw.Draw(o)
    if tit:
        n = txt.count('\n') + 1 if txt else 0; hh = 24 + tt + 14 + n*(tx + 7) + 14; al = hh + 46; g = Image.new('L', (w, al), 0); gd = ImageDraw.Draw(g)
        for i in range(al): gd.line((0, i, w, i), fill=int(232*min(1, i/78)))
        gm = Image.new('L', (w, al), 0); ImageDraw.Draw(gm).rounded_rectangle((0, -60, w - 1, al - 1), r, fill=255); o.paste(Image.new('RGB', (w, al), (17, 13, 40)), (x, y + h - al), ImageChops.multiply(g, gm)); d.text((x + 24, y + h - hh + 6), tit, font=mo(tt, 800), fill=OR)
        if txt: d.multiline_text((x + 24, y + h - hh + 6 + tt + 12), txt, font=mo(tx, 550), fill=TX, spacing=6)
    d.rounded_rectangle((x, y, x + w - 1, y + h - 1), r, outline=MARCO, width=3)

def lamina():
    W, M, S = 2400, 48, 24; o = Image.new('RGB', (W, 6400), NOCHE); d = ImageDraw.Draw(o); I = lambda n: Image.open(D + n + '.png'); y = M
    titulo(o, (W//2, y + 66), 'MAINE COON, CORAZÓN DE LEÓN', F(C9, 104), g=7, sombra=10); d.text((W//2, y + 160), 'Mi boceto del guerrero de los gatos', font=mo(36, 600), fill=TX, anchor='mm'); y += 216
    w3 = (W - 2*M - 2*S)//3; h3 = 960
    for i, (n, t, x) in enumerate((('quieto', 'De frente', 'Sigue siendo el tuyo: naranjo a rayas, pinceles en\nlas orejas, armadura azul con oro y mandoble.'), ('espalda', 'Como lo ves al jugar', 'La espalda es lo que más se mira: melena hasta los\nhombros, la capa y una cola enorme.'), ('furia', 'Furia del bosque', 'La habilidad que ya tiene: se le prende la melena, el\nfilo arde y las hojas le giran alrededor.'))): caja(o, I(n), M + i*(w3 + S), y, w3, h3, t, x, tt=34, tx=25)
    y += h3 + S; w4 = (W - 2*M - 3*S)//4
    for i, (n, t, x) in enumerate((('cara', 'La cara', 'Media sonrisa con un colmillo afuera, un\ntajo en el ojo y una oreja mordida.'), ('leon', 'La hombrera', 'Un león de oro que le muerde el hombro.\nEs su héroe.'), ('mantita', 'La capa', 'Es su mantita de cuando era gatito. Le\nquedó chica y no la piensa cambiar.'), ('mandoble', 'El mandoble', 'Patas de león en la guarda, tres zarpazos\ngrabados y dos mellas de pelea.'),
                                   ('cascabel', 'El cascabel', 'El de su primer collar, amarrado al pomo.\nSuena con cada espadazo.'), ('ovillo', 'El ovillo', 'Lo lleva al cinto. Dice que es para\nremendar la capa.'), ('patas', 'Las patotas', 'Botas sin punta: todavía no hay zapato\nque le quede.'), ('trenza', 'La trenza', 'Se la hace solo todas las mañanas, con\ndos anillos de oro.'))): caja(o, I(n), M + (i % 4)*(w4 + S), y + (i//4)*(w4 + S), w4, w4, t, x, tt=32, tx=23)
    y += 2*(w4 + S); hh = 860; caja(o, I('tierno'), M, y, W - 2*M, hh); q = o.crop((0, y, W, y + hh)); titulo(q, (M + 60, 150), 'SU SECRETO', F(C9, 88), g=6, sombra=10, ancla='lm'); o.paste(q, (0, y)); d = ImageDraw.Draw(o)
    d.multiline_text((M + 62, y + 238), 'De chico le contaron que los Maine Coon\nvienen de los leones, y se lo creyó entero.\nSe peina la melena, ensaya el rugido\ny pelea como un rey.\n\nY cuando nadie lo mira,\nsigue siendo un gatito.', font=mo(37, 650), fill=TX, spacing=13, stroke_width=4, stroke_fill=(24, 12, 44))
    y += hh + S; hh = 800; caja(o, I('hoy'), M, y, W - 2*M, hh); d = ImageDraw.Draw(o)
    for f, t in ((.338, 'El de hoy'), (.652, 'El boceto')): d.text((M + int((W - 2*M)*f), y + hh - 50), t, font=mo(34, 800), fill=OR, anchor='mm', stroke_width=5, stroke_fill=(20, 14, 44))
    y += hh + M; o = o.crop((0, 0, W, y)); o.save('/tmp/mc/Maine_Coon_2_Lamina.jpg', quality=91); print(o.size)
if 'poster' in sys.argv or len(sys.argv) == 1: poster()
if 'lamina' in sys.argv or len(sys.argv) == 1: lamina()
