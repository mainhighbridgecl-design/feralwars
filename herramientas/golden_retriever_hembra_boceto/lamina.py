"""lamina.py carpeta [poster] [quien] [clases]: arma el póster y las dos láminas del boceto de la hembra con las fotos de tomas.py y poster.py."""
import sys, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops
import numpy as np
import jardin; foto = jardin.F; FU = os.path.join(os.path.dirname(foto.HERR), 'juego', 'fuentes', ''); D = foto.TMP + '/S/'; SAL = sys.argv[1]
F = lambda t: ImageFont.truetype(FU + 'Cardo-Bold.ttf', t)
def mo(t, w=600): f = ImageFont.truetype(FU + 'Montserrat.ttf', t); f.set_variation_by_axes([w]); return f
ORO, NOCHE, TX, OR, MARCO = ((255, 250, 240), (255, 158, 190), (110, 22, 66)), (46, 18, 38), (252, 240, 245), (255, 214, 128), (232, 150, 178)
def titulo(im, xy, txt, fu, c0=ORO[0], c1=ORO[1], borde=ORO[2], g=8, ancla='mm', sombra=14, corte=.30):
    W, H = im.size; m = Image.new('L', (W, H), 0); ImageDraw.Draw(m).text(xy, txt, font=fu, fill=255, anchor=ancla); b = Image.new('L', (W, H), 0); ImageDraw.Draw(b).text(xy, txt, font=fu, fill=255, anchor=ancla, stroke_width=g); s = b.filter(ImageFilter.GaussianBlur(sombra)); im.paste((58, 10, 40), (0, sombra//2), s.point(lambda v: int(v*.62))); im.paste(borde, (0, 0), b); y0, y1 = m.getbbox()[1], m.getbbox()[3]; gr = Image.new('RGB', (1, y1 - y0))
    for i in range(y1 - y0): t = max(0, (i/max(1, y1 - y0 - 1) - corte)/(1 - corte)); gr.putpixel((0, i), tuple(int(a*(1 - t) + q*t) for a, q in zip(c0, c1)))
    G = Image.new('RGB', (W, H)); G.paste(gr.resize((W, y1 - y0)), (0, y0)); im.paste(G, (0, 0), m)
def caja(o, im, x, y, w, h, tit=None, txt=None, r=18, tt=30, tx=22):
    q = im.convert('RGB'); e = max(w/q.width, h/q.height); q = q.resize((round(q.width*e), round(q.height*e)), Image.LANCZOS) if abs(e - 1) > .002 else q; a, b = (q.width - w)//2, (q.height - h)//2; q = q.crop((a, b, a + w, b + h)); m = Image.new('L', (w, h), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, w - 1, h - 1), r, fill=255); o.paste(q, (x, y), m); d = ImageDraw.Draw(o)
    if tit:
        n = txt.count('\n') + 1 if txt else 0; hh = 24 + tt + 14 + n*(tx + 7) + 14; al = hh + 46; g = Image.new('L', (w, al), 0); gd = ImageDraw.Draw(g)
        for i in range(al): gd.line((0, i, w, i), fill=int(234*min(1, i/78)))
        gm = Image.new('L', (w, al), 0); ImageDraw.Draw(gm).rounded_rectangle((0, -60, w - 1, al - 1), r, fill=255); o.paste(Image.new('RGB', (w, al), (42, 14, 34)), (x, y + h - al), ImageChops.multiply(g, gm)); d.text((x + 24, y + h - hh + 6), tit, font=mo(tt, 800), fill=OR)
        if txt:
            for l in txt.split('\n'): assert mo(tx, 550).getlength(l) < w - 34, (l, mo(tx, 550).getlength(l), w - 34)
            d.multiline_text((x + 24, y + h - hh + 6 + tt + 12), txt, font=mo(tx, 550), fill=TX, spacing=6)
    d.rounded_rectangle((x, y, x + w - 1, y + h - 1), r, outline=MARCO, width=3)
W, M, S = 2400, 48, 24; I = lambda n: Image.open(D + n + '.png'); w3 = (W - 2*M - 2*S)//3; w4 = (W - 2*M - 3*S)//4; w5 = (W - 2*M - 4*S)//5; w6 = (W - 2*M - 5*S)//6
def fila(o, y, L, w, h, tt, tx):
    for i, (n, t, x) in enumerate(L): caja(o, I(n), M + i*(w + S), y, w, h, t, x, tt=tt, tx=tx)
    return y + h + S
def marcas(o, y, hh, L, t=34):
    d = ImageDraw.Draw(o); [d.text((M + int((W - 2*M)*f), y + hh - 32), s, font=mo(t, 800), fill=OR, anchor='mm', stroke_width=6, stroke_fill=(58, 16, 42)) for f, s in L]
def poster():
    im = Image.open(D + 'poster.png').convert('RGB'); W, H = im.size; a = np.asarray(im).astype(np.float32); y = np.linspace(0, 1, H, dtype=np.float32)[:, None, None]; a *= 1 - .10*np.clip((.16 - y)/.16, 0, 1) - .62*np.clip((y - .90)/.10, 0, 1); im = Image.fromarray(a.clip(0, 255).astype('uint8')); k = W/1600; t = 200
    while F(int(t*k)).getlength('GOLDEN RETRIEVER') > W - 130*k: t -= 2
    titulo(im, (W//2, int(134*k)), 'GOLDEN RETRIEVER', F(int(t*k)), g=int(10*k), sombra=int(18*k)); titulo(im, (W//2, int(268*k)), 'corazón de primavera', F(int(92*k)), (255, 254, 248), (255, 222, 170), g=int(6*k), sombra=int(10*k), corte=0)
    ImageDraw.Draw(im).text((W//2, H - int(58*k)), 'LA SANADORA DE LOS PERROS  ·  BOCETO', font=mo(int(38*k), 700), fill=(255, 250, 244), anchor='mm'); im.save(SAL + '/Golden_Retriever_hembra_1_Poster.jpg', quality=93); print(im.size)
def franja(o, y, t, sub=None, tam=86):
    h = 140 + (52 if sub else 0); q = o.crop((0, y, W, y + h)); titulo(q, (W//2, 66), t, F(tam), g=6, sombra=10); o.paste(q, (0, y)); sub and ImageDraw.Draw(o).text((W//2, y + 146), sub, font=mo(34, 600), fill=TX, anchor='mm'); return y + h
def quien():
    o = Image.new('RGB', (W, 9400), NOCHE); d = ImageDraw.Draw(o); y = M; titulo(o, (W//2, y + 70), 'GOLDEN RETRIEVER, CORAZÓN DE PRIMAVERA', F(84), g=7, sombra=10); d.text((W//2, y + 168), 'Mi boceto de la sanadora de los perros', font=mo(36, 600), fill=TX, anchor='mm'); y += 224
    y = fila(o, y, (('quieta', 'De frente', 'Más chica y más clara que él, de cintura\nmarcada y con la puntita de la lengua afuera.'), ('lado', 'De lado', 'Hocico más corto, orejas con la punta dada\nvuelta y la cola siempre en alto.'), ('espalda', 'Como la ves al jugar', 'Su capa es una hoja de nalca. Las gotas de\nrocío le dibujan una huella.')), w3, 960, 34, 25)
    y = fila(o, y, (('cara', 'La cara', 'Ojos de Brillo de sol, pestañas y tierra\nen el cachete, siempre.'), ('corona', 'La corona', 'Flores de su jardín y un abejorro que\nla confunde con una de ellas.'), ('baston', 'El bastón', 'Un copihue que suena como campana.\nAdentro guarda la piedra verde.'), ('semillas', 'Las semillas', 'Una no aguantó la espera y brotó en\nla bolsa.')), w4, w4, 32, 23)
    y = fila(o, y, (('pie_baston', 'De dónde salió', 'De un hueso que enterró y olvidó. Cuando\nvolvió, era un bastón.'), ('capa', 'La capa', 'Una hoja de nalca entera. Si llueve, le\nsirve de paraguas.'), ('patas', 'Las patas', 'Cafés de tanto cavar. No es su color: es\ntierra que ya no sale.'), ('cola', 'La cola', 'Un plumero que lleva en alto y a un\nlado, para no barrer las flores.')), w4, w4, 32, 23)
    y = fila(o, y, (('f_calma', 'Tranquila', 'Cuando riega.'), ('f_contenta', 'Contenta', 'Cuando algo brota.'), ('f_curiosa', 'Curiosa', 'Cuando huele algo abajo.'), ('f_preocupada', 'Preocupada', 'Cuando no llueve.'), ('f_decidida', 'Decidida', 'Cuando pisan una flor.')), w5, 520, 30, 22)
    y = franja(o, y, 'SEIS OJOS PARA ELEGIR'); y = fila(o, y, (('e_sol', 'Brillo de sol', 'Los que trae puestos.'), ('e_cachorro', 'Cachorro', 'Con la punta caída.'), ('e_luna', 'Luna', 'Con la luna adentro.'), ('e_eclipse', 'Eclipse', 'Con su anillo de luz.'), ('e_clasico', 'Clásico', 'Negros y brillantes.'), ('e_grande', 'Grande', 'Los que lleva él.')), w6, 430, 28, 21)
    hh = 860; caja(o, I('secreto'), M, y, W - 2*M, hh); q = o.crop((0, y, W, y + hh)); titulo(q, (M + 60, 130), 'SU SECRETO', F(100), g=6, sombra=10, ancla='lm'); o.paste(q, (0, y)); d = ImageDraw.Draw(o)
    d.multiline_text((M + 62, y + 214), 'Entierra sus huesos para después\ny siempre se le olvida dónde.\n\nDe cada uno sale una flor.\n\nPor eso el reino está lleno de flores,\ny nadie sabe que es por ella.', font=mo(38, 700), fill=(255, 254, 250), spacing=14, stroke_width=6, stroke_fill=(96, 22, 62)); y += hh + S
    y = fila(o, y, (('sola', 'Sin nada puesto', 'Solo su pelaje, sin objetos ni dibujos. La ropa\nse le pone y se le saca por partes.'), ('sola_e', 'Sin nada, por detrás', 'Espalda angosta, caderas anchas y la cola a un\nlado: la capa y las skins se ven.'), ('cava', 'Cuando nadie la ve', 'Medio cuerpo en el hoyo y la tierra volando.\nBusca un hueso que enterró ayer.')), w3, 960, 34, 25)
    y = franja(o, y, 'LOS DOS JUNTOS', 'Él encuentra lo que se pierde. Ella pierde lo que entierra, y por eso hay flores.'); caja(o, I('pareja'), M, y, W - 2*M, hh); marcas(o, y, hh, ((.362, 'Él: 2,1 bloques'), (.640, 'Ella: 2,0 bloques'))); y += hh + S
    caja(o, I('hoy'), M, y, W - 2*M, hh); marcas(o, y, hh, ((.372, 'La de hoy'), (.634, 'El boceto'))); y += hh + M; o = o.crop((0, 0, W, y)); o.save(SAL + '/Golden_Retriever_hembra_2_Lamina.jpg', quality=90); print(o.size)
def clases():
    o = Image.new('RGB', (W, 9000), NOCHE); d = ImageDraw.Draw(o); y = M; titulo(o, (W//2, y + 70), 'SUS TRES CLASES', F(118), g=7, sombra=10); d.text((W//2, y + 168), 'La misma Golden Retriever: una sana, otra protege y otra sigue el rastro', font=mo(36, 600), fill=TX, anchor='mm'); y += 224
    y = fila(o, y, (('c_ch', 'Chamán', 'La suya. Su vestido es un copihue dado\nvuelta.'), ('c_ch_e', 'Chamán, de espaldas', 'La hoja de nalca y, en el cinto, el hueso que\ntodavía no entierra.'), ('sana', 'Cuando sana', 'Suena la campana y el pasto florece en\nronda.')), w3, 900, 34, 25)
    y = fila(o, y, (('c_gu', 'Guardián', 'Armadura de greda cocida en su horno, con\nlas guardas pintadas a mano.'), ('c_gu_e', 'Guardián, de espaldas', 'Lleva la reja del jardín con su enredadera:\nnadie pasa por atrás.'), ('protege', 'Cuando protege', 'Se planta detrás del girasol. Lo que ella\nplanta no se mueve.')), w3, 900, 34, 25)
    y = fila(o, y, (('g_casco', 'El casco', 'Un macetero dado vuelta. Por el hoyo le\nsalió una margarita.'), ('g_escudo', 'El escudo', 'Un girasol que siempre mira al sol. Las\nsemillas le dibujan una huella.'), ('g_maceta', 'La hombrera', 'Es un macetero con plantas de verdad.\nLo riega todos los días.'), ('g_reja', 'La reja', 'De ahí cuelgan los copihues que no se\nquisieron quedar en la casa.')), w4, w4, 32, 23)
    y = fila(o, y, (('c_ra', 'Rastreador', 'Sale cuando llueve, porque la tierra mojada\nhuele más.'), ('c_ra_e', 'Rastreador, de espaldas', 'La pala cruzada y, de capa, el mapa de\nsus huesos.'), ('apunta', 'Cuando apunta', 'Donde yerra el tiro, sale una flor.')), w3, 900, 34, 25)
    y = fila(o, y, (('r_cara', 'El sombrero', 'Con el ala larga atrás, para que no le\nentre agua al cuello.'), ('r_escopeta', 'La escopeta', 'Termina en una regadera, y por eso\nreparte los perdigones.'), ('r_mapa', 'El mapa', 'Una cruz por cada hueso que enterró.\nEn ninguna está.'), ('r_botas', 'Las botas', 'Un número más grandes: adentro guarda\nsus piedras preferidas.')), w4, w4, 32, 23)
    y = franja(o, y, 'LAS CUATRO RAREZAS', tam=92)
    for n in ('z_ch', 'z_gu', 'z_ra'): caja(o, I(n), M, y, W - 2*M, 760); marcas(o, y, 760, ((.192, 'Normal'), (.397, 'Superior'), (.603, 'Épico'), (.808, 'Legendario'))); y += 760 + S
    o = o.crop((0, 0, W, y - S + M)); o.save(SAL + '/Golden_Retriever_hembra_3_Sus_tres_clases.jpg', quality=90); print(o.size)
for n, f in (('poster', poster), ('quien', quien), ('clases', clases)):
    if len(sys.argv) < 3 or n in sys.argv: f()
