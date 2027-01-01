"""lamina.py carpeta [comparacion] [poster] [quien] [clases]: arma las cuatro imágenes del Labrador nuevo con las fotos de tomas.py y poster.py."""
import sys, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops
import numpy as np
import cerro; foto = cerro.F; FU = os.path.join(os.path.dirname(foto.HERR), 'juego', 'fuentes', ''); D = foto.TMP + '/S/'; SAL = sys.argv[1]
F = lambda t: ImageFont.truetype(FU + 'Cardo-Bold.ttf', t)
def mo(t, w=600): f = ImageFont.truetype(FU + 'Montserrat.ttf', t); f.set_variation_by_axes([w]); return f
ORO, NOCHE, TX, OR, MARCO = ((255, 255, 246), (186, 240, 130), (38, 22, 96)), (19, 14, 50), (240, 238, 255), (190, 244, 138), (132, 112, 214)
def titulo(im, xy, txt, fu, c0=ORO[0], c1=ORO[1], borde=ORO[2], g=8, ancla='mm', sombra=14, corte=.30):
    W, H = im.size; m = Image.new('L', (W, H), 0); ImageDraw.Draw(m).text(xy, txt, font=fu, fill=255, anchor=ancla); b = Image.new('L', (W, H), 0); ImageDraw.Draw(b).text(xy, txt, font=fu, fill=255, anchor=ancla, stroke_width=g); s = b.filter(ImageFilter.GaussianBlur(sombra)); im.paste((16, 8, 50), (0, sombra//2), s.point(lambda v: int(v*.62))); im.paste(borde, (0, 0), b); y0, y1 = m.getbbox()[1], m.getbbox()[3]; gr = Image.new('RGB', (1, y1 - y0))
    for i in range(y1 - y0): t = max(0, (i/max(1, y1 - y0 - 1) - corte)/(1 - corte)); gr.putpixel((0, i), tuple(int(a*(1 - t) + q*t) for a, q in zip(c0, c1)))
    G = Image.new('RGB', (W, H)); G.paste(gr.resize((W, y1 - y0)), (0, y0)); im.paste(G, (0, 0), m)
def caja(o, im, x, y, w, h, tit=None, txt=None, r=18, tt=30, tx=22):
    q = im.convert('RGB'); e = max(w/q.width, h/q.height); q = q.resize((round(q.width*e), round(q.height*e)), Image.LANCZOS) if abs(e - 1) > .002 else q; a, b = (q.width - w)//2, (q.height - h)//2; q = q.crop((a, b, a + w, b + h)); m = Image.new('L', (w, h), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, w - 1, h - 1), r, fill=255); o.paste(q, (x, y), m); d = ImageDraw.Draw(o)
    if tit:
        n = txt.count('\n') + 1 if txt else 0; hh = 24 + tt + 14 + n*(tx + 7) + 14; al = hh + 46; g = Image.new('L', (w, al), 0); gd = ImageDraw.Draw(g)
        for i in range(al): gd.line((0, i, w, i), fill=int(236*min(1, i/78)))
        gm = Image.new('L', (w, al), 0); ImageDraw.Draw(gm).rounded_rectangle((0, -60, w - 1, al - 1), r, fill=255); o.paste(Image.new('RGB', (w, al), (20, 14, 52)), (x, y + h - al), ImageChops.multiply(g, gm)); d.text((x + 24, y + h - hh + 6), tit, font=mo(tt, 800), fill=OR)
        if txt:
            for l in txt.split('\n'): assert mo(tx, 550).getlength(l) < w - 34, (l, mo(tx, 550).getlength(l), w - 34)
            d.multiline_text((x + 24, y + h - hh + 6 + tt + 12), txt, font=mo(tx, 550), fill=TX, spacing=6)
    d.rounded_rectangle((x, y, x + w - 1, y + h - 1), r, outline=MARCO, width=3)
W, M, S = 2400, 48, 24; I = lambda n: Image.open(D + n + '.png'); w2 = (W - 2*M - S)//2; w3 = (W - 2*M - 2*S)//3; w4 = (W - 2*M - 3*S)//4; w6 = (W - 2*M - 5*S)//6
def fila(o, y, L, w, h, tt, tx):
    for i, (n, t, x) in enumerate(L): caja(o, I(n), M + i*(w + S), y, w, h, t, x, tt=tt, tx=tx)
    return y + h + S
def marcas(o, y, hh, L, t=34):
    d = ImageDraw.Draw(o); [d.text((M + int((W - 2*M)*f), y + hh - 34), s, font=mo(t, 800), fill=OR, anchor='mm', stroke_width=6, stroke_fill=(26, 16, 66)) for f, s in L]
def franja(o, y, t, sub=None, tam=86):
    h = 140 + (52 if sub else 0); q = o.crop((0, y, W, y + h)); titulo(q, (W//2, 66), t, F(tam), g=6, sombra=10); o.paste(q, (0, y)); sub and ImageDraw.Draw(o).text((W//2, y + 146), sub, font=mo(34, 600), fill=TX, anchor='mm'); return y + h
def poster():
    im = Image.open(D + 'poster.png').convert('RGB'); W, H = im.size; a = np.asarray(im).astype(np.float32); y = np.linspace(0, 1, H, dtype=np.float32)[:, None, None]; a *= 1 - .18*np.clip((.16 - y)/.16, 0, 1) - .62*np.clip((y - .90)/.10, 0, 1); im = Image.fromarray(a.clip(0, 255).astype('uint8')); k = W/1600; t = 262
    while F(int(t*k)).getlength('LABRADOR') > W - 190*k: t -= 2
    titulo(im, (W//2, int(150*k)), 'LABRADOR', F(int(t*k)), g=int(12*k), sombra=int(18*k)); titulo(im, (W//2, int(318*k)), 'corazón de luna', F(int(100*k)), (255, 255, 255), (214, 190, 255), g=int(8*k), sombra=int(10*k), corte=0)
    ImageDraw.Draw(im).text((W//2, H - int(58*k)), 'EL BRUJO QUE SE COMIÓ LA LUNA  ·  BOCETO', font=mo(int(38*k), 700), fill=(244, 242, 255), anchor='mm'); im.save(SAL + '/Labrador_Nuevo_1_Poster.jpg', quality=93); print(im.size)
def comparacion():
    o = Image.new('RGB', (W, 4000), NOCHE); y = M; titulo(o, (W//2, y + 66), 'EL DE HOY Y EL NUEVO', F(112), g=7, sombra=10); ImageDraw.Draw(o).text((W//2, y + 160), 'Junto al Golden y al Husky nuevo, todos al tamaño del juego', font=mo(38, 650), fill=TX, anchor='mm'); y += 216
    hh = 980; caja(o, I('trio'), M, y, W - 2*M, hh); marcas(o, y, hh, ((.163, 'El de hoy: 2,0 bloques'), (.405, 'El nuevo: 2,3'), (.622, 'Golden: 2,1'), (.826, 'Husky: 2,5'))); y += hh + S
    y = franja(o, y, 'COMO LO VES AL JUGAR', 'Los dos con la cámara del juego, a la misma distancia'); y = fila(o, y, (('j_antes', 'Hoy', 'Una capa oscura lo tapa entero.'), ('j_ahora', 'Nuevo', 'Se ven los brazos, las orejas y la cola, y su luna se reconoce de lejos.')), w2, 720, 36, 26)
    o = o.crop((0, 0, W, y - S + M)); o.save(SAL + '/Labrador_Nuevo_0_Comparacion.jpg', quality=90); print(o.size)
def quien():
    o = Image.new('RGB', (W, 11000), NOCHE); d = ImageDraw.Draw(o); y = M; titulo(o, (W//2, y + 70), 'LABRADOR, CORAZÓN DE LUNA', F(112), g=7, sombra=10); d.text((W//2, y + 168), 'Siempre tiene hambre. Una noche confundió la luna con un queso y la mordió: de ahí le viene la magia', font=mo(36, 650), fill=TX, anchor='mm'); y += 224
    y = fila(o, y, (('solo', 'De frente', 'Cuello ancho, pecho hondo y brazos de perro\nde trabajo. Más macizo que el Golden.'), ('solo_l', 'De lado', 'El hocico parejo y cuadrado, sin nada de gato,\ny la oreja que le llega a la mandíbula.'), ('solo_e', 'Por detrás', 'La cola gruesa, como de nutria. Cuando está\ncontento bota lo que pille.')), w3, 960, 34, 25)
    y = fila(o, y, (('cara', 'La cara', 'Ojos de botón con un brillo de miel, y\nla frente ancha de los Labradores.'), ('oreja', 'Las orejas', 'Caídas, en triángulo. Las levanta si\nalguien abre una bolsa.'), ('pecho', 'El pelo', 'Corto y pegado, para que se le note\nel cuerpo. Solo en el pecho se alarga.'), ('cola', 'La cola', 'Parte gruesa y termina en punta, sin\nflecos. Así es la de verdad.')), w4, w4, 32, 23)
    y = fila(o, y, (('f_calma', 'Tranquilo', 'Recién comido.'), ('f_contento', 'Contento', 'Oyó la palabra «pollo».'), ('f_hambre', 'Con hambre', 'Su cara de siempre.'), ('f_pena', 'Pidiendo', '«No he comido nada».'), ('f_alerta', 'Atento', 'Se cayó algo al piso.'), ('f_bravo', 'Bravo', 'Le tocaron el plato.')), w6, 430, 28, 21)
    y = franja(o, y, 'SUS TRES PELAJES', 'Los tres que existen de verdad. Yo lo dejé chocolate, para que no se confunda con el Golden'); hh = 940; caja(o, I('pelajes'), M, y, W - 2*M, hh); marcas(o, y, hh, ((.214, 'Chocolate'), (.500, 'Amarillo'), (.786, 'Negro'))); y += hh + S
    hh = 860; caja(o, I('secreto'), M, y, W - 2*M, hh); q = o.crop((0, y, W, y + hh)); titulo(q, (M + 60, 130), 'SU SECRETO', F(100), g=6, sombra=10, ancla='lm'); o.paste(q, (0, y)); d = ImageDraw.Draw(o)
    d.multiline_text((M + 62, y + 214), 'Todos creen que se comió\nel pedazo de luna entero.\n\nNo es verdad: guardó la mitad.\n\nDe noche sube al cerro y la comparte\ncon los cachorros que nadie ve.', font=mo(38, 700), fill=(255, 255, 255), spacing=14, stroke_width=6, stroke_fill=(34, 20, 84)); y += hh + M
    o = o.crop((0, 0, W, y)); o.save(SAL + '/Labrador_Nuevo_2_Lamina.jpg', quality=90); print(o.size)
def clases():
    o = Image.new('RGB', (W, 9400), NOCHE); d = ImageDraw.Draw(o); y = M; titulo(o, (W//2, y + 70), 'SUS TRES CLASES', F(118), g=7, sombra=10); d.text((W//2, y + 168), 'Todo lo que lleva está mordido: lo prueba antes de usarlo', font=mo(38, 650), fill=TX, anchor='mm'); y += 224
    y = fila(o, y, (('c_br', 'Brujo', 'Toga abierta y sin mangas: los brazos y el\npecho quedan a la vista.'), ('c_br_e', 'Brujo, de espaldas', 'Su luna en la capa, y en el ruedo las noches\nen que fue perdiendo pedazos.'), ('hechiza', 'Cuando hechiza', 'Lanza una bola de sombra que deja migas de\nluna por el camino.')), w3, 940, 34, 25)
    y = fila(o, y, (('b_sombrero', 'El sombrero', 'Al ala le falta un pedazo. Lo probó el\ndía que se lo regalaron.'), ('b_baculo', 'El báculo', 'Una rama que agarra el pedazo de luna\nde verdad. También tiene sus dientes.'), ('b_libro', 'El libro', 'Le faltan tres hechizos. Se los comió, y\nno sabe cuáles eran.'), ('b_bota', 'Las botas', 'La izquierda le duró un día: por ahí se\nle asoman los dedos.')), w4, w4, 32, 23)
    y = fila(o, y, (('c_ch', 'Chamán', 'Todo lo que lleva lo desenterró él. Cavar\nes lo que mejor hace.'), ('c_ch_e', 'Chamán, de espaldas', 'El tambor con la luna que pintó, con\nmordisco y todo.'), ('raices', 'Cuando pelea', 'Golpea el suelo y el cerro le contesta con\nraíces que enredan.')), w3, 940, 34, 25)
    y = fila(o, y, (('h_mascara', 'La máscara', 'Una luna dormida, de madera. La lleva\narriba porque le da calor.'), ('h_raiz', 'El báculo', 'Una raíz con una piedra verde agarrada.\nLos hongos salieron solos.'), ('h_collar', 'El collar', 'Un hueso, un caracol de piedra, una\nmoneda, una llave y un diente suyo.'), ('h_tambor', 'El tambor', 'Lo encontró sin cuero. Lo arregló y le\ncolgó plumas.')), w4, w4, 32, 23)
    y = fila(o, y, (('c_ra', 'Rastreador', 'Detective de noche. Casi todos los rastros\nterminan en una cocina.'), ('c_ra_e', 'Rastreador, de espaldas', 'El hueso de la suerte: lleva años\nenterrándolo y desenterrándolo.'), ('dispara', 'Cuando pelea', 'Dispara galletas duras, de a dos, y mira si\nalguna cayó cerca.')), w3, 940, 34, 25)
    y = fila(o, y, (('s_gorra', 'La gorra', 'De detective, con visera adelante y atrás.\nLa de adelante ya la probó.'), ('s_trabuco', 'El trabuco', 'Dos cañones de bronce y un embudo con\ngalletas. La culata, mordida.'), ('s_lupa', 'La lupa', 'Para él, todo rastro es de comida hasta\nque se demuestre otra cosa.'), ('s_hueso', 'El hueso', 'Va con dos correas. Es lo único que no\nse ha comido.')), w4, w4, 32, 23)
    o = o.crop((0, 0, W, y - S + M)); o.save(SAL + '/Labrador_Nuevo_3_Sus_tres_clases.jpg', quality=90); print(o.size)
for n, f in (('comparacion', comparacion), ('poster', poster), ('quien', quien), ('clases', clases)):
    if len(sys.argv) < 3 or n in sys.argv: f()
