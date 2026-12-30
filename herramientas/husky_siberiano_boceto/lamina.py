"""lamina.py carpeta [poster] [quien] [clases]: arma el póster y las dos láminas del boceto del Husky con las fotos de tomas.py y poster.py."""
import sys, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops
import numpy as np
import norte; foto = norte.F; FU = os.path.join(os.path.dirname(foto.HERR), 'juego', 'fuentes', ''); D = foto.TMP + '/S/'; SAL = sys.argv[1]
F = lambda t: ImageFont.truetype(FU + 'Cardo-Bold.ttf', t)
def mo(t, w=600): f = ImageFont.truetype(FU + 'Montserrat.ttf', t); f.set_variation_by_axes([w]); return f
ORO, NOCHE, TX, OR, MARCO = ((255, 255, 255), (132, 240, 222), (18, 26, 84)), (13, 17, 46), (236, 243, 255), (138, 246, 206), (112, 150, 232)
def titulo(im, xy, txt, fu, c0=ORO[0], c1=ORO[1], borde=ORO[2], g=8, ancla='mm', sombra=14, corte=.30):
    W, H = im.size; m = Image.new('L', (W, H), 0); ImageDraw.Draw(m).text(xy, txt, font=fu, fill=255, anchor=ancla); b = Image.new('L', (W, H), 0); ImageDraw.Draw(b).text(xy, txt, font=fu, fill=255, anchor=ancla, stroke_width=g); s = b.filter(ImageFilter.GaussianBlur(sombra)); im.paste((8, 10, 44), (0, sombra//2), s.point(lambda v: int(v*.62))); im.paste(borde, (0, 0), b); y0, y1 = m.getbbox()[1], m.getbbox()[3]; gr = Image.new('RGB', (1, y1 - y0))
    for i in range(y1 - y0): t = max(0, (i/max(1, y1 - y0 - 1) - corte)/(1 - corte)); gr.putpixel((0, i), tuple(int(a*(1 - t) + q*t) for a, q in zip(c0, c1)))
    G = Image.new('RGB', (W, H)); G.paste(gr.resize((W, y1 - y0)), (0, y0)); im.paste(G, (0, 0), m)
def caja(o, im, x, y, w, h, tit=None, txt=None, r=18, tt=30, tx=22):
    q = im.convert('RGB'); e = max(w/q.width, h/q.height); q = q.resize((round(q.width*e), round(q.height*e)), Image.LANCZOS) if abs(e - 1) > .002 else q; a, b = (q.width - w)//2, (q.height - h)//2; q = q.crop((a, b, a + w, b + h)); m = Image.new('L', (w, h), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, w - 1, h - 1), r, fill=255); o.paste(q, (x, y), m); d = ImageDraw.Draw(o)
    if tit:
        n = txt.count('\n') + 1 if txt else 0; hh = 24 + tt + 14 + n*(tx + 7) + 14; al = hh + 46; g = Image.new('L', (w, al), 0); gd = ImageDraw.Draw(g)
        for i in range(al): gd.line((0, i, w, i), fill=int(236*min(1, i/78)))
        gm = Image.new('L', (w, al), 0); ImageDraw.Draw(gm).rounded_rectangle((0, -60, w - 1, al - 1), r, fill=255); o.paste(Image.new('RGB', (w, al), (12, 16, 46)), (x, y + h - al), ImageChops.multiply(g, gm)); d.text((x + 24, y + h - hh + 6), tit, font=mo(tt, 800), fill=OR)
        if txt:
            for l in txt.split('\n'): assert mo(tx, 550).getlength(l) < w - 34, (l, mo(tx, 550).getlength(l), w - 34)
            d.multiline_text((x + 24, y + h - hh + 6 + tt + 12), txt, font=mo(tx, 550), fill=TX, spacing=6)
    d.rounded_rectangle((x, y, x + w - 1, y + h - 1), r, outline=MARCO, width=3)
W, M, S = 2400, 48, 24; I = lambda n: Image.open(D + n + '.png'); w3 = (W - 2*M - 2*S)//3; w4 = (W - 2*M - 3*S)//4; w5 = (W - 2*M - 4*S)//5; w6 = (W - 2*M - 5*S)//6
def fila(o, y, L, w, h, tt, tx):
    for i, (n, t, x) in enumerate(L): caja(o, I(n), M + i*(w + S), y, w, h, t, x, tt=tt, tx=tx)
    return y + h + S
def marcas(o, y, hh, L, t=34):
    d = ImageDraw.Draw(o); [d.text((M + int((W - 2*M)*f), y + hh - 32), s, font=mo(t, 800), fill=OR, anchor='mm', stroke_width=6, stroke_fill=(12, 18, 60)) for f, s in L]
def poster():
    im = Image.open(D + 'poster.png').convert('RGB'); W, H = im.size; a = np.asarray(im).astype(np.float32); y = np.linspace(0, 1, H, dtype=np.float32)[:, None, None]; a *= 1 - .22*np.clip((.16 - y)/.16, 0, 1) - .62*np.clip((y - .90)/.10, 0, 1); im = Image.fromarray(a.clip(0, 255).astype('uint8')); k = W/1600; t = 200
    while F(int(t*k)).getlength('HUSKY SIBERIANO') > W - 130*k: t -= 2
    titulo(im, (W//2, int(134*k)), 'HUSKY SIBERIANO', F(int(t*k)), g=int(10*k), sombra=int(18*k)); titulo(im, (W//2, int(268*k)), 'corazón de aurora', F(int(92*k)), (255, 255, 255), (232, 190, 255), g=int(6*k), sombra=int(10*k), corte=0)
    ImageDraw.Draw(im).text((W//2, H - int(58*k)), 'EL NINJA MÁS CALLADO DEL NORTE  ·  BOCETO', font=mo(int(38*k), 700), fill=(240, 246, 255), anchor='mm'); im.save(SAL + '/Husky_Siberiano_1_Poster.jpg', quality=93); print(im.size)
def franja(o, y, t, sub=None, tam=86):
    h = 140 + (52 if sub else 0); q = o.crop((0, y, W, y + h)); titulo(q, (W//2, 66), t, F(tam), g=6, sombra=10); o.paste(q, (0, y)); sub and ImageDraw.Draw(o).text((W//2, y + 146), sub, font=mo(34, 600), fill=TX, anchor='mm'); return y + h
def quien():
    o = Image.new('RGB', (W, 9400), NOCHE); d = ImageDraw.Draw(o); y = M; titulo(o, (W//2, y + 70), 'HUSKY SIBERIANO, CORAZÓN DE AURORA', F(88), g=7, sombra=10); d.text((W//2, y + 168), 'Mi boceto del ninja más callado del norte, hasta que abre la boca', font=mo(36, 600), fill=TX, anchor='mm'); y += 224
    y = fila(o, y, (('quieto', 'De frente', 'La cara blanca en forma de corazón, un ojo\nmiel y el otro celeste.'), ('lado', 'De lado', 'Orejas paradas, hocico firme y la cola en\nhoz. Con ella borra sus huellas.'), ('espalda', 'Como lo ves al jugar', 'El que te mira desde su espalda es Don\nTronco, su doble.')), w3, 960, 34, 25)
    y = fila(o, y, (('cara', 'La cara', 'Tiene la nariz de nieve: a muchos husky\nles sale esa raya rosada en invierno.'), ('mascara', 'La máscara', 'No es para esconderse. Es para acordarse\nde no hablar.'), ('tronco', 'Don Tronco', 'Le pintó la cara él mismo. Está seguro de\nque nadie los distingue.'), ('espada', 'El ninjatō', 'Hoja recta y helada. La borla es de su\npropio pelo.')), w4, w4, 32, 23)
    y = fila(o, y, (('copo', 'Los shuriken', 'Copos de nieve de acero, con el veneno\nen las puntas.'), ('sapo', 'El veneno', 'Se lo regaló un sapo. El frasco también\nes un sapo.'), ('cascabel', 'Los cascabeles', 'Los del trineo. Un ninja no puede sonar,\nasí que los amordazó.'), ('botas', 'Las botas', 'De perro de trineo, con el dedo aparte\npara no resbalar.')), w4, w4, 32, 23)
    y = fila(o, y, (('f_calma', 'Tranquilo', 'Cuando nadie le cuenta nada.'), ('f_contento', 'Contento', 'Cuando empieza a nevar.'), ('f_aguantando', 'Con un secreto', 'Se le inflan los cachetes.'), ('f_curioso', 'Curioso', 'Cuando oye un chisme.'), ('f_decidido', 'Decidido', 'Máscara arriba: a pelear.')), w5, 520, 30, 22)
    y = franja(o, y, 'SEIS OJOS PARA ELEGIR', 'Uno miel y uno celeste, sea cual sea la forma'); y = fila(o, y, (('e_clasico', 'Clásico', 'Los que trae puestos.'), ('e_cachorro', 'Cachorro', 'Con la punta caída.'), ('e_luna', 'Luna', 'Con la luna adentro.'), ('e_eclipse', 'Eclipse', 'Con su anillo de luz.'), ('e_sol', 'Brillo de sol', 'Con una estrella.'), ('e_grande', 'Grande', 'Un poco más abiertos.')), w6, 430, 28, 21)
    hh = 860; caja(o, I('secreto'), M, y, W - 2*M, hh); q = o.crop((0, y, W, y + hh)); titulo(q, (M + 60, 130), 'SU SECRETO', F(100), g=6, sombra=10, ancla='lm'); o.paste(q, (0, y)); d = ImageDraw.Draw(o)
    d.multiline_text((M + 62, y + 214), 'No sabe guardar secretos.\n\nDe día se los aguanta como puede.\nDe noche, cuando cree que nadie lo oye,\nse los aúlla al cielo.\n\nY el cielo se enciende.\nLa aurora son sus secretos.', font=mo(38, 700), fill=(255, 255, 255), spacing=14, stroke_width=6, stroke_fill=(16, 24, 84)); y += hh + S
    y = fila(o, y, (('aguanta', 'De día', 'Alguien le contó algo hace una hora. No sabe\ncuánto más va a poder.'), ('solo', 'Sin nada puesto', 'Solo su pelaje, sin objetos ni dibujos. La ropa\nse le pone y se le saca por partes.'), ('solo_e', 'Sin nada, por detrás', 'El lomo gris y la cola gorda a un lado: la capa\ny las skins se ven.')), w3, 960, 34, 25)
    y = franja(o, y, 'AL LADO DE LOS OTROS', 'Un poco más bajo que el Golden y que el Maine Coon, sin contar ramas ni coronas'); caja(o, I('trio'), M, y, W - 2*M, hh); marcas(o, y, hh, ((.292, 'Golden: 2,1 bloques'), (.500, 'Husky: 2,05 bloques'), (.708, 'Maine Coon: 2,3 bloques'))); y += hh + S
    caja(o, I('hoy'), M, y, W - 2*M, hh); marcas(o, y, hh, ((.372, 'El de hoy, agrandado para comparar'), (.634, 'El boceto'))); y += hh + M; o = o.crop((0, 0, W, y)); o.save(SAL + '/Husky_Siberiano_2_Lamina.jpg', quality=90); print(o.size)
def clases():
    o = Image.new('RGB', (W, 9400), NOCHE); d = ImageDraw.Draw(o); y = M; titulo(o, (W//2, y + 70), 'SUS TRES CLASES', F(118), g=7, sombra=10); d.text((W//2, y + 168), 'Antes tiraba un trineo. De ese trineo salió todo lo que lleva, y la cuerda roja va siempre con él', font=mo(36, 600), fill=TX, anchor='mm'); y += 224
    y = fila(o, y, (('c_ni', 'Ninja', 'La suya. Traje acolchado, bufanda roja y una\nsola hombrera.'), ('c_ni_e', 'Ninja, de espaldas', 'La espada cruzada y Don Tronco amarrado\ncon la cuerda.'), ('tajo', 'Cuando pelea', 'De lejos, los copos. De cerca, un tajo que\ndeja escarcha en el aire.')), w3, 900, 34, 25)
    y = fila(o, y, (('c_br', 'Brujo', 'Su magia son los secretos que se guardó.\nCada banda del ruedo es uno.'), ('c_br_e', 'Brujo, de espaldas', 'En la capa lleva bordada la constelación\ndel trineo.'), ('hechiza', 'Cuando hechiza', 'Abre el frasco y los secretos salen solos.\nEllos son los que pegan.')), w3, 900, 34, 25)
    y = fila(o, y, (('b_frasco', 'El báculo', 'Un patín del trineo. En el frasco guarda\nlo que se calló.'), ('b_libro', 'El cuaderno', 'Tiene candado. La llave se le perdió el\nprimer día.'), ('b_capa', 'La capucha', 'La punta se le cae a un lado, con una\nestrella colgando.'), ('b_ruedo', 'Las botas', 'De fieltro, redondas y sin ruido, con su\nestrella en la punta.')), w4, w4, 32, 23)
    y = fila(o, y, (('c_be', 'Berserker', 'Era el perro de punta y nunca aprendió a\nfrenar.'), ('c_be_e', 'Berserker, de espaldas', 'El manto se lo hizo con todo el pelo que\nbotó en primavera.'), ('golpea', 'Cuando pelea', 'Salta con los dos frenos en alto. Frenar,\nno va a frenar.')), w3, 900, 34, 25)
    y = fila(o, y, (('z_casco', 'El copete', 'Se le congeló un invierno y no se lo\npiensa sacar.'), ('z_hacha', 'Las hachas', 'Son los dos frenos del trineo. Los\narrancó de un tirón.'), ('z_arnes', 'El arnés', 'Es lo único que no se quiso quitar: con\nél supo que era fuerte.'), ('z_grampon', 'Los grampones', 'Para agarrarse al hielo y partir más\nrápido.')), w4, w4, 32, 23)
    y = franja(o, y, 'LAS CUATRO RAREZAS', 'En el legendario lleva la noche puesta y la aurora lo sigue', tam=92)
    for n in ('r_ni', 'r_br', 'r_be'): caja(o, I(n), M, y, W - 2*M, 760); marcas(o, y, 760, ((.192, 'Normal'), (.397, 'Superior'), (.603, 'Épico'), (.808, 'Legendario'))); y += 760 + S
    o = o.crop((0, 0, W, y - S + M)); o.save(SAL + '/Husky_Siberiano_3_Sus_tres_clases.jpg', quality=90); print(o.size)
for n, f in (('poster', poster), ('quien', quien), ('clases', clases)):
    if len(sys.argv) < 3 or n in sys.argv: f()
