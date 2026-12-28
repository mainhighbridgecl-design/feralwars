"""lamina.py salida [poster|armadura|sin]: arma el póster y las dos láminas con las fotos de poster.py y tomas.py."""
import sys, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops
import numpy as np
import foto; FU = os.path.join(os.path.dirname(foto.HERR), 'juego', 'fuentes', ''); D = foto.TMP + '/S/'; SAL = sys.argv[1]
F = lambda t: ImageFont.truetype(FU + 'Cardo-Bold.ttf', t)
def mo(t, w=600): f = ImageFont.truetype(FU + 'Montserrat.ttf', t); f.set_variation_by_axes([w]); return f
ORO, NOCHE, TX, OR, MARCO = ((255, 247, 206), (240, 172, 62), (44, 18, 84)), (17, 20, 52), (232, 238, 255), (255, 214, 122), (212, 160, 74)
def titulo(im, xy, txt, fu, c0=ORO[0], c1=ORO[1], borde=ORO[2], g=8, ancla='mm', sombra=14, corte=.30):
    W, H = im.size; m = Image.new('L', (W, H), 0); ImageDraw.Draw(m).text(xy, txt, font=fu, fill=255, anchor=ancla); b = Image.new('L', (W, H), 0); ImageDraw.Draw(b).text(xy, txt, font=fu, fill=255, anchor=ancla, stroke_width=g); s = b.filter(ImageFilter.GaussianBlur(sombra)); im.paste((22, 12, 60), (0, sombra//2), s.point(lambda v: int(v*.66))); im.paste(borde, (0, 0), b); y0, y1 = m.getbbox()[1], m.getbbox()[3]; gr = Image.new('RGB', (1, y1 - y0))
    for i in range(y1 - y0): t = max(0, (i/max(1, y1 - y0 - 1) - corte)/(1 - corte)); gr.putpixel((0, i), tuple(int(a*(1 - t) + q*t) for a, q in zip(c0, c1)))
    G = Image.new('RGB', (W, H)); G.paste(gr.resize((W, y1 - y0)), (0, y0)); im.paste(G, (0, 0), m)
def poster():
    im = Image.open(D + 'poster.png').convert('RGB'); W, H = im.size; a = np.asarray(im).astype(np.float32); y = np.linspace(0, 1, H, dtype=np.float32)[:, None, None]; a *= 1 - .18*np.clip((.16 - y)/.16, 0, 1) - .60*np.clip((y - .90)/.10, 0, 1); im = Image.fromarray(a.clip(0, 255).astype('uint8')); k = W/1600
    titulo(im, (W//2, int(170*k)), 'ESFINGE', F(int(262*k)), g=int(13*k), sombra=int(20*k)); titulo(im, (W//2, int(352*k)), 'los magos de los gatos', F(int(92*k)), (255, 254, 244), (255, 232, 176), g=int(8*k), sombra=int(12*k), corte=0)
    ImageDraw.Draw(im).text((W//2, H - int(58*k)), 'FUEGO  ·  HIELO  ·  ELECTRICIDAD  ·  BOCETO', font=mo(int(38*k), 700), fill=(240, 242, 255), anchor='mm'); im.save(SAL + '/Esfinge_1_Poster.jpg', quality=93); print(im.size)
def caja(o, im, x, y, w, h, tit=None, txt=None, r=18, tt=30, tx=22):
    q = im.convert('RGB'); e = max(w/q.width, h/q.height); q = q.resize((round(q.width*e), round(q.height*e)), Image.LANCZOS) if abs(e - 1) > .002 else q; a, b = (q.width - w)//2, (q.height - h)//2; q = q.crop((a, b, a + w, b + h)); m = Image.new('L', (w, h), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, w - 1, h - 1), r, fill=255); o.paste(q, (x, y), m); d = ImageDraw.Draw(o)
    if tit:
        n = txt.count('\n') + 1 if txt else 0; hh = 24 + tt + 14 + n*(tx + 7) + 14; al = hh + 46; g = Image.new('L', (w, al), 0); gd = ImageDraw.Draw(g)
        for i in range(al): gd.line((0, i, w, i), fill=int(236*min(1, i/78)))
        gm = Image.new('L', (w, al), 0); ImageDraw.Draw(gm).rounded_rectangle((0, -60, w - 1, al - 1), r, fill=255); o.paste(Image.new('RGB', (w, al), (14, 14, 44)), (x, y + h - al), ImageChops.multiply(g, gm)); d.text((x + 24, y + h - hh + 6), tit, font=mo(tt, 800), fill=OR)
        if txt: d.multiline_text((x + 24, y + h - hh + 6 + tt + 12), txt, font=mo(tx, 550), fill=TX, spacing=6)
    d.rounded_rectangle((x, y, x + w - 1, y + h - 1), r, outline=MARCO, width=3)
W, M, S_ = 2400, 48, 24; I = lambda n: Image.open(D + n + '.png'); w3, h3, w4 = (W - 2*M - 2*S_)//3, 960, (W - 2*M - 3*S_)//4
def hoja(tit, sub):
    o = Image.new('RGB', (W, 9000), NOCHE); titulo(o, (W//2, M + 74), tit, F(122), g=7, sombra=10); ImageDraw.Draw(o).text((W//2, M + 174), sub, font=mo(36, 600), fill=TX, anchor='mm'); return o, M + 230
def tres(o, y, L):
    for i, (n, t, x) in enumerate(L): caja(o, I(n), M + i*(w3 + S_), y, w3, h3, t, x, tt=34, tx=25)
    return y + h3 + S_
def cuatro(o, y, L, h=w4):
    for i, (n, t, x) in enumerate(L): caja(o, I(n), M + i*(w4 + S_), y, w4, h, t, x, tt=32, tx=23)
    return y + h + S_
def ancha(o, y, n, L, hh=900):
    caja(o, I(n), M, y, W - 2*M, hh); d = ImageDraw.Draw(o)
    for f, t in L: d.multiline_text((M + int((W - 2*M)*f), y + hh - 58), t, font=mo(33, 800), fill=OR, anchor='mm', align='center', stroke_width=6, stroke_fill=(20, 14, 56))
    return y + hh + S_
def armadura():
    o, y = hoja('ESFINGE, CON ARMADURA', 'Él y ella, los magos de los gatos')
    y = tres(o, y, (('el', 'Él, de frente', 'Piel rosada sin pelo, ojos celestes y ceño. Morado\ny oro, con la capucha de la Gran Esfinge.'), ('el_e', 'Como lo ves al jugar', 'La capucha cae en punta y el manto lleva el ojo\nbordado. La cola sale por el tajo.'), ('el_m', 'Bola de fuego', 'La enciende en la palma abierta, con el bastón\nplantado al lado.')))
    y = tres(o, y, (('ella', 'Ella, de frente', 'Más delgada y de orejas más largas. Lila y rosado,\ny todo lo suyo sale de la flor de loto.'), ('ella_e', 'Como la ves al jugar', 'En vez de capucha lleva diadema y un velo largo,\ncon rayos de oro que se ven de lejos.'), ('ella_m', 'Lanza de hielo', 'La arma en el aire, sobre la mano, con la fuerza\nque le llega desde el bastón.')))
    y = cuatro(o, y, (('cara', 'Capucha', 'Tela rayada, banda de oro y un tercer\nojo en la frente. Las orejas, libres.'), ('baston', 'Bastón', 'Un ojo de oro. El cubo de fuego de\nsiempre es la pupila.'), ('signos', 'Túnica', 'La franja dorada de hoy, ahora con sus\ntres magias: fuego, hielo y rayo.'), ('manga', 'Mangas', 'Anchas y con la noche por dentro. Se\nve cuando levanta el brazo.')))
    y = cuatro(o, y, (('ella_cara', 'Capucha de ella', 'Diadema de loto, aros y velo, con el\nmismo tercer ojo en la frente.'), ('vara', 'Bastón de ella', 'Un loto abierto. El cubo rosado de\nsiempre flota sobre la flor.'), ('petalos', 'Túnica y falda', 'Collar, hombreras y falda de pétalos.\nEl cinto se cierra con el mismo ojo.'), ('velo', 'El velo', 'Morado arriba y casi blanco abajo,\nliviano para que se mueva.')))
    o = o.crop((0, 0, W, y - S_ + M)); o.save(SAL + '/Esfinge_2_Con_armadura.jpg', quality=90); print(o.size)
def sin():
    o, y = hoja('ESFINGE, SIN ARMADURA', 'Sin equipo no llevan nada: cada cosa aparece con su pieza')
    y = cuatro(o, y, (('el_s', 'Él, de frente', 'Sin pelo, con pliegues en la frente,\nel cuello y las rodillas.'), ('el_se', 'Él, por detrás', 'Orejas enormes y cola de látigo con\nun mechoncito en la punta.'), ('ella_s', 'Ella, de frente', 'Cintura marcada, pestañas largas y\npiel más rosada y más lisa.'), ('ella_se', 'Ella, por detrás', 'Espalda más angosta y cuello más\nlargo que los de él.')), 860)
    w2 = (W - 2*M - S_)//2; caja(o, I('el_sc'), M, y, w2, 760, 'La cara de él', 'Ceño de piel oscura, sonrisa de medio lado y un colmillo.', tt=34, tx=25); caja(o, I('ella_sc'), M + w2 + S_, y, w2, 760, 'La cara de ella', 'Párpados pintados por su propia piel y sonrisa pareja.', tt=34, tx=25); y += 760 + S_
    d = ImageDraw.Draw(o); d.text((W//2, y + 34), 'El porte, al lado de los Maine Coon', font=mo(40, 800), fill=OR, anchor='mm'); y += 78; y = ancha(o, y, 'porte', PORTE)
    d = ImageDraw.Draw(o); d.text((W//2, y + 34), 'Los de hoy y el boceto', font=mo(40, 800), fill=OR, anchor='mm'); y += 78; y = ancha(o, y, 'hoy', HOY); o = o.crop((0, 0, W, y - S_ + M)); o.save(SAL + '/Esfinge_3_Sin_armadura.jpg', quality=90); print(o.size)
PORTE = ((.248, 'Maine Coon\n2,3 bloques'), (.424, 'Maine Coon hembra\n2,2 bloques'), (.605, 'Esfinge\n2,0 bloques'), (.768, 'Esfinge hembra\n1,9 bloques'))
HOY = ((.235, 'Él, hoy'), (.415, 'Él, boceto'), (.605, 'Ella, hoy'), (.755, 'Ella, boceto'))
N = sys.argv[2:] or ['poster', 'armadura', 'sin']
for n in N: globals()[n]()
