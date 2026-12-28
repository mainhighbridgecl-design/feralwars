"""lamina.py carpeta_de_salida [poster] [lamina]: arma el póster y la lámina del Angora con las fotos de poster.py, tomas.py y nieve.py."""
import math, os, random, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops
import comun as CM; FU = os.path.join(os.path.dirname(CM.HERR), 'juego', 'fuentes', ''); SAL = sys.argv[1]
F = lambda t: ImageFont.truetype(FU + 'Cardo-Bold.ttf', t)
def mo(t, w=600): f = ImageFont.truetype(FU + 'Montserrat.ttf', t); f.set_variation_by_axes([w]); return f
ORO, NOCHE, TX, OR, MARCO = ((255, 250, 226), (248, 184, 76), (38, 20, 72)), (24, 19, 50), (240, 238, 252), (255, 214, 126), (198, 156, 92)
def titulo(im, xy, txt, fu, c0=ORO[0], c1=ORO[1], borde=ORO[2], g=8, ancla='mm', sombra=14, corte=.30):
    W, H = im.size; m = Image.new('L', (W, H), 0); ImageDraw.Draw(m).text(xy, txt, font=fu, fill=255, anchor=ancla); b = Image.new('L', (W, H), 0); ImageDraw.Draw(b).text(xy, txt, font=fu, fill=255, anchor=ancla, stroke_width=g); s = b.filter(ImageFilter.GaussianBlur(sombra)); im.paste((20, 12, 52), (0, sombra//2), s.point(lambda v: int(v*.62))); im.paste(borde, (0, 0), b); y0, y1 = m.getbbox()[1], m.getbbox()[3]; gr = Image.new('RGB', (1, y1 - y0))
    for i in range(y1 - y0): t = max(0, (i/max(1, y1 - y0 - 1) - corte)/(1 - corte)); gr.putpixel((0, i), tuple(int(a*(1 - t) + q*t) for a, q in zip(c0, c1)))
    G = Image.new('RGB', (W, H)); G.paste(gr.resize((W, y1 - y0)), (0, y0)); im.paste(G, (0, 0), m)
def rayos(im, cx, cy, mascara, fuerza=.30):
    """La luz que entra por el vitral: haces suaves, por detrás de los personajes."""
    W, H = im.size; c = Image.new('L', (W//2, H//2), 0); d = ImageDraw.Draw(c); az = random.Random(12)
    for i in range(13): a = math.radians(-62 + 124*(i + az.uniform(-.3, .3))/12); w = math.radians(az.uniform(1.6, 4.6)); L = H*1.2; P = [(cx/2, cy/2)] + [(cx/2 + math.sin(b)*L/2, cy/2 + math.cos(b)*L/2) for b in (a - w, a + w)]; q = Image.new('L', c.size, 0); ImageDraw.Draw(q).polygon(P, fill=int(255*az.uniform(.35, 1))); c = ImageChops.lighter(c, q)
    c = np.asarray(c.filter(ImageFilter.GaussianBlur(W*.008)).resize((W, H), Image.BILINEAR)).astype(np.float32)/255; y, x = np.mgrid[0:H, 0:W].astype(np.float32); r = np.hypot((x - cx)/W, (y - cy)/H); k = c*np.clip(1.05 - r*1.25, 0, 1)*fuerza*(1 - .72*np.asarray(mascara.resize((W, H))).astype(np.float32)/255); a = np.asarray(im).astype(np.float32)/255; return Image.fromarray(((1 - (1 - a)*(1 - k[..., None]*np.array([.92, .95, 1.0], np.float32)))*255).clip(0, 255).astype('uint8'))
def poster():
    im = Image.open(CM.S('poster')).convert('RGB'); W, H = im.size; k = W/1600; im = rayos(im, W*.5, H*.285, Image.open(CM.S('poster_mascara')).convert('L')); a = np.asarray(im).astype(np.float32); y = np.linspace(0, 1, H, dtype=np.float32)[:, None, None]; x = np.linspace(-1, 1, W, dtype=np.float32)[None, :, None]
    a *= 1 - .50*np.clip((.22 - y)/.22, 0, 1)**.8; a *= 1 - .22*np.clip(np.abs(x) - .62, 0, 1)/.38; g = .84*np.clip((y - .885)/.115, 0, 1)**1.2; a = a*(1 - g) + np.array([20, 14, 48], np.float32)*g; im = Image.fromarray(a.clip(0, 255).astype('uint8'))
    titulo(im, (W//2, int(166*k)), 'ANGORA', F(int(262*k)), g=int(12*k), sombra=int(20*k)); titulo(im, (W//2, int(352*k)), 'corazón de ángel', F(int(96*k)), (255, 255, 255), (206, 224, 255), borde=(30, 24, 78), g=int(6*k), sombra=int(10*k), corte=0)
    d = ImageDraw.Draw(im); [d.text((int(W*f), H - int(112*k)), t, font=mo(int(42*k), 800), fill=OR, anchor='mm', stroke_width=int(5*k), stroke_fill=(24, 14, 52)) for f, t in ((.205, 'ARQUERO'), (.5, 'CLÉRIGO'), (.775, 'MAGO'))]; d.text((W//2, H - int(48*k)), 'BOCETO  ·  UN GATO, TRES CLASES', font=mo(int(34*k), 650), fill=(246, 244, 255), anchor='mm'); im.save(SAL + '/Angora_1_Poster.jpg', quality=93); print(im.size)
def caja(o, im, x, y, w, h, tit=None, txt=None, r=18, tt=30, tx=22):
    q = im.convert('RGB'); e = max(w/q.width, h/q.height); q = q.resize((round(q.width*e), round(q.height*e)), Image.LANCZOS) if abs(e - 1) > .002 else q; a, b = (q.width - w)//2, (q.height - h)//2; q = q.crop((a, b, a + w, b + h)); m = Image.new('L', (w, h), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, w - 1, h - 1), r, fill=255); o.paste(q, (x, y), m); d = ImageDraw.Draw(o)
    if tit:
        n = txt.count('\n') + 1 if txt else 0; hh = 24 + tt + (12 + n*(tx + 7) if n else 0) + 16; al = hh + 46; g = Image.new('L', (w, al), 0); gd = ImageDraw.Draw(g)
        for i in range(al): gd.line((0, i, w, i), fill=int(238*min(1, i/72)))
        gm = Image.new('L', (w, al), 0); ImageDraw.Draw(gm).rounded_rectangle((0, -60, w - 1, al - 1), r, fill=255); o.paste(Image.new('RGB', (w, al), (22, 16, 48)), (x, y + h - al), ImageChops.multiply(g, gm)); d.text((x + 24, y + h - hh + 6), tit, font=mo(tt, 800), fill=OR)
        if txt: d.multiline_text((x + 24, y + h - hh + 6 + tt + 12), txt, font=mo(tx, 550), fill=TX, spacing=6)
    d.rounded_rectangle((x, y, x + w - 1, y + h - 1), r, outline=MARCO, width=3)
def lamina():
    W, M, S = 2400, 48, 24; o = Image.new('RGB', (W, 14000), NOCHE); I = lambda n: Image.open(CM.S(n)); y = M; w3 = (W - 2*M - 2*S)//3; h3 = 960; w4 = (W - 2*M - 3*S)//4; w5 = (W - 2*M - 4*S)//5; h5 = 520; hh = 860
    titulo(o, (W//2, y + 74), 'ANGORA, CORAZÓN DE ÁNGEL', F(122), g=7, sombra=10); ImageDraw.Draw(o).text((W//2, y + 174), 'Mi boceto del gato blanco y de sus tres clases', font=mo(37, 600), fill=TX, anchor='mm'); y += 230
    def tres(L):
        nonlocal y
        for i, (n, t, x) in enumerate(L): caja(o, I(n), M + i*(w3 + S), y, w3, h3, t, x, tt=36, tx=25)
        y += h3 + S
    def cuatro(L):
        nonlocal y
        for i, (n, t, x) in enumerate(L): caja(o, I(n), M + i*(w4 + S), y, w4, w4, t, x, tt=32, tx=23)
        y += w4 + S
    def cinta(t):
        nonlocal y
        d = ImageDraw.Draw(o); f = F(62); l = d.textlength(t, font=f); d.line((M, y + 44, W//2 - l/2 - 40, y + 44), fill=MARCO, width=3); d.line((W//2 + l/2 + 40, y + 44, W - M, y + 44), fill=MARCO, width=3); titulo(o, (W//2, y + 44), t, f, g=4, sombra=6); y += 104
    # su historia
    caja(o, I('gatito'), M, y, W - 2*M, hh); q = o.crop((0, y, W, y + hh)); titulo(q, (M + 62, 132), 'SU HISTORIA', F(98), g=6, sombra=9, ancla='lm'); o.paste(q, (0, y))
    ImageDraw.Draw(o).multiline_text((M + 64, y + 218), 'Nació tan blanco que en la nieve\nnadie lo encontraba.\n\nUna pluma dorada le cayó en la nariz,\nestornudó, y así lo hallaron.\n\nDesde ese día quiere saber\nde quién era la pluma.\nSus tres clases son tres respuestas.', font=mo(38, 700), fill=(34, 32, 86), spacing=13, stroke_width=5, stroke_fill=(236, 244, 255)); y += hh + S
    def ancha(n, L):
        nonlocal y
        caja(o, I(n), M, y, W - 2*M, hh); d = ImageDraw.Draw(o); [d.text((M + int((W - 2*M)*f), y + hh - 36), t, font=mo(34, 800), fill=OR, anchor='mm', stroke_width=6, stroke_fill=(26, 14, 54)) for f, t in L]; y += hh + S
    cinta('Sin nada puesto'); tres((('solo', 'De frente', 'El mismo pelaje del Maine Coon, en blanco. Más\ndelgado y más chico, sin dibujos en el pecho.'), ('solo_e', 'Por detrás', 'En la espalda el pelo se le peina solo como dos\nalitas. Por eso dicen que es un ángel.'), ('solo_r', 'La cara', 'Un ojo azul y uno ámbar, como hoy. Del lado del\nazul no oye: por eso lleva caída esa oreja.')))
    for i, (n, t) in enumerate((('c_sereno', 'Tranquilo'), ('c_contento', 'Contento'), ('c_curioso', 'Curioso'), ('c_pluma', '¡Una pluma!'), ('c_enojo', 'Enojado'))): caja(o, I(n), M + i*(w5 + S), y, w5, h5, t, None, tt=30)
    y += h5 + S
    ancha('pelaje', ((.175, 'Maine Coon'), (.372, 'Angora'), (.602, 'Maine Coon'), (.812, 'Angora')))
    cinta('Sus tres clases'); tres((('clerigo', 'Clérigo', 'Cree que era de un ángel. Cura a los demás\ny espera a que vuelva a buscarla.'), ('mago', 'Mago', 'La estudia y escribe con ella. Un lado le arde y\nel otro se le congela, como sus ojos.'), ('arquero', 'Arquero', 'Encontró al dueño: era un halcón. Desde\nentonces cazan juntos.')))
    tres((('clerigo_e', 'Clérigo, como lo ves al jugar', 'La capa son dos alas plegadas, hechas con\nretazos que le dieron los que curó.'), ('mago_e', 'Mago, como lo ves al jugar', 'Medio sol y media luna en la espalda, y un\nsombrero con ojales para las orejas.'), ('arquero_e', 'Arquero, como lo ves al jugar', 'Una rama cosida en la capucha y el carcaj\nlleno de plumas que fue encontrando.')))
    cinta('Cuando pelea'); tres((('renace', 'Renacer', 'Las alitas de la espalda se le encienden, se\nabren enormes y levantan al compañero caído.'), ('elementos', 'Fuego, hielo y rayo', 'El fuego sale del lado del ojo ámbar, el hielo del\nlado del azul, y en el medio salta el rayo.'), ('dispara', 'Disparo cargado', 'Apunta con el ojo ámbar, y el halcón sale\nvolando junto a la flecha.')))
    cinta('De cerca')
    cuatro((('d_corona', 'La corona', 'El aro de una lámpara de la capilla,\ncon sus velas. Le queda grande.'), ('d_cayado', 'El cayado', 'Abedul blanco, dos alitas de oro\ny una estrella que cuelga.'), ('d_capa', 'La capa', 'Cada pluma es un retazo de alguien\nque curó. Hay unas que no combinan.'), ('d_cinto', 'El cinto', 'Frasquitos para el dolor y la fiebre,\ny la estola con la pata de los gatos.')))
    cuatro((('d_sombrero', 'El sombrero', 'En la cinta lleva la primera pluma,\nla dorada de punta azul.'), ('d_baston', 'El bastón', 'Una brasa y un hielo que no se tocan.\nEntre los dos salta la chispa.'), ('d_tunica', 'La túnica', 'Llamas de un lado, carámbanos del\notro. Hasta las babuchas cambian.'), ('d_emblema', 'El emblema', 'Medio sol y media luna con nieve,\nbordados en la capa.')))
    cuatro((('d_halcon', 'El halcón', 'El dueño de la pluma. En la cola\ndorada todavía le falta una.'), ('d_arco', 'El arco', 'Madera viva: cada pala es un ala\ny le siguen saliendo hojas.'), ('d_carcaj', 'El carcaj', 'La flecha dorada no la dispara\nnunca: lleva la primera pluma.'), ('d_hojas', 'Las botas', 'Blandas, para no hacer ruido.\nLa falda es de hojas.')))
    caja(o, I('secreto'), M, y, W - 2*M, hh); q = o.crop((0, y, W, y + hh)); titulo(q, (M + 60, 160), 'SU SECRETO', F(104), g=6, sombra=10, ancla='lm'); o.paste(q, (0, y)); ImageDraw.Draw(o).multiline_text((M + 62, y + 256), 'Todos lo ven tranquilo y perfecto,\ncomo un ángel.\n\nPero pasa una pluma\ny se le olvida todo.', font=mo(41, 700), fill=(255, 252, 244), spacing=15, stroke_width=6, stroke_fill=(30, 16, 62)); y += hh + S
    cinta('Hoy y el boceto'); ancha('hoy', ((.095, 'Hoy'), (.225, 'Boceto'), (.420, 'Hoy'), (.560, 'Boceto'), (.700, 'Hoy'), (.838, 'Boceto'))); cinta('Al lado del Maine Coon'); ancha('pareja', ((.185, 'Maine Coon: 2,3 bloques'), (.655, 'Angora: 2,0 bloques con las orejas')))
    y += M - S; o = o.crop((0, 0, W, y)); o.save(SAL + '/Angora_2_Lamina.jpg', quality=89); print(o.size)
if len(sys.argv) < 3 or 'poster' in sys.argv: poster()
if len(sys.argv) < 3 or 'lamina' in sys.argv: lamina()
