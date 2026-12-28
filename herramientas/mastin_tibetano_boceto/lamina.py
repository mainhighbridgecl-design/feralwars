"""lamina.py carpeta_de_salida [poster] [lamina] [desnudo] [detalles] [cola]: arma el póster y las láminas con las fotos de tomas.py y poster.py."""
import sys, os, random
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops
import cumbre; F_ = cumbre.F; FU = os.path.join(os.path.dirname(F_.HERR), 'juego', 'fuentes', ''); D = F_.TMP + '/S/'; SAL = sys.argv[1]
F = lambda t: ImageFont.truetype(FU + 'Cardo-Bold.ttf', t)
def mo(t, w=600): f = ImageFont.truetype(FU + 'Montserrat.ttf', t); f.set_variation_by_axes([w]); return f
ORO, NOCHE, TX, OR, MARCO = ((255, 247, 214), (247, 176, 70), (46, 24, 22)), (20, 28, 52), (236, 243, 252), (255, 212, 122), (196, 152, 84)
def titulo(im, xy, txt, fu, c0=ORO[0], c1=ORO[1], borde=ORO[2], g=8, ancla='mm', sombra=14, corte=.30):
    W, H = im.size; m = Image.new('L', (W, H), 0); ImageDraw.Draw(m).text(xy, txt, font=fu, fill=255, anchor=ancla); b = Image.new('L', (W, H), 0); ImageDraw.Draw(b).text(xy, txt, font=fu, fill=255, anchor=ancla, stroke_width=g); s = b.filter(ImageFilter.GaussianBlur(sombra)); im.paste((22, 26, 58), (0, sombra//2), s.point(lambda v: int(v*.55))); im.paste(borde, (0, 0), b); y0, y1 = m.getbbox()[1], m.getbbox()[3]; gr = Image.new('RGB', (1, y1 - y0))
    for i in range(y1 - y0): t = max(0, (i/max(1, y1 - y0 - 1) - corte)/(1 - corte)); gr.putpixel((0, i), tuple(int(a*(1 - t) + q*t) for a, q in zip(c0, c1)))
    G = Image.new('RGB', (W, H)); G.paste(gr.resize((W, y1 - y0)), (0, y0)); im.paste(G, (0, 0), m)
def nevada(im, n, semilla=5):
    """Copos cerca de la cámara, grandes y desenfocados."""
    W, H = im.size; az = random.Random(semilla); c = Image.new('L', (W, H), 0); d = ImageDraw.Draw(c)
    for _ in range(n): x, y, r = az.uniform(0, W), az.uniform(0, H), az.uniform(.0035, .0085)*W; d.ellipse((x - r*1.5, y - r, x + r*1.5, y + r), fill=int(az.uniform(60, 150)))
    c = c.filter(ImageFilter.GaussianBlur(W*.0030)); im.paste((255, 255, 255), (0, 0), c)
def poster():
    im = Image.open(D + 'poster.png').convert('RGB'); W, H = im.size; nevada(im, 34); a = np.asarray(im).astype(np.float32); y = np.linspace(0, 1, H, dtype=np.float32)[:, None, None]; a *= 1 - .26*np.clip((.24 - y)/.24, 0, 1); g = .86*np.clip((y - .88)/.12, 0, 1)**1.2; a = a*(1 - g) + np.array([24, 36, 78], np.float32)*g; im = Image.fromarray(a.clip(0, 255).astype('uint8')); k = W/1600
    titulo(im, (W//2, int(170*k)), 'MASTÍN TIBETANO', F(int(150*k)), g=int(9*k), sombra=int(18*k)); titulo(im, (W//2, int(312*k)), 'corazón de montaña', F(int(88*k)), (255, 255, 255), (206, 226, 250), borde=(26, 34, 66), g=int(6*k), sombra=int(10*k), corte=0)
    ImageDraw.Draw(im).text((W//2, H - int(56*k)), 'EL TANQUE DE LOS PERROS  ·  BOCETO', font=mo(int(38*k), 700), fill=(248, 250, 255), anchor='mm'); im.save(SAL + '/Mastin_tibetano_1_Poster.jpg', quality=93); print(im.size)
def caja(o, im, x, y, w, h, tit=None, txt=None, r=18, tt=30, tx=22):
    q = im.convert('RGB'); e = max(w/q.width, h/q.height); q = q.resize((round(q.width*e), round(q.height*e)), Image.LANCZOS) if abs(e - 1) > .002 else q; a, b = (q.width - w)//2, (q.height - h)//2; q = q.crop((a, b, a + w, b + h)); m = Image.new('L', (w, h), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, w - 1, h - 1), r, fill=255); o.paste(q, (x, y), m); d = ImageDraw.Draw(o)
    if tit:
        n = txt.count('\n') + 1 if txt else 0; hh = 24 + tt + (12 + n*(tx + 7) if n else 0) + 16; al = hh + 46; g = Image.new('L', (w, al), 0); gd = ImageDraw.Draw(g)
        for i in range(al): gd.line((0, i, w, i), fill=int(236*min(1, i/72)))
        gm = Image.new('L', (w, al), 0); ImageDraw.Draw(gm).rounded_rectangle((0, -60, w - 1, al - 1), r, fill=255); o.paste(Image.new('RGB', (w, al), (18, 24, 46)), (x, y + h - al), ImageChops.multiply(g, gm)); d.text((x + 24, y + h - hh + 6), tit, font=mo(tt, 800), fill=OR)
        if txt: d.multiline_text((x + 24, y + h - hh + 6 + tt + 12), txt, font=mo(tx, 550), fill=TX, spacing=6)
    d.rounded_rectangle((x, y, x + w - 1, y + h - 1), r, outline=MARCO, width=3)
def lamina():
    W, M, S = 2400, 48, 24; o = Image.new('RGB', (W, 9000), NOCHE); d = ImageDraw.Draw(o); I = lambda n: Image.open(D + n + '.png'); y = M
    titulo(o, (W//2, y + 70), 'MASTÍN TIBETANO, CORAZÓN DE MONTAÑA', F(94), g=7, sombra=10); d.text((W//2, y + 166), 'Mi boceto del tanque de los perros', font=mo(36, 600), fill=TX, anchor='mm'); y += 222
    w3 = (W - 2*M - 2*S)//3; h3 = 960; w4 = (W - 2*M - 3*S)//4; w5 = (W - 2*M - 4*S)//5; h5 = 520; hh = 860
    def tres(L):
        for i, (n, t, x) in enumerate(L): caja(o, I(n), M + i*(w3 + S), y, w3, h3, t, x, tt=34, tx=25)
    tres((('quieto', 'De frente', 'El mismo de hoy: chocolate con marcas de fuego,\nojos de botón, armadura gris con oro y maza cuadrada.'), ('espalda', 'Como lo ves al jugar', 'La melena, la montaña bordada en la capa, la cola\nque cae a un lado y el farol detrás de su puerta.'), ('portazo', 'Cuando pelea', 'Golpe de escudo: mete el hombro y le cierra\nla puerta en la cara al rival.'))); y += h3 + S
    for i, (n, t, x) in enumerate((('cara', 'La cara', 'Dos manchas de fuego le hacen de cejas.\nCon ellas dice casi todo.'), ('casco', 'El casco', 'Es la cumbre. La banderita se la clavó el\nprimer cachorro que logró escalarlo.'), ('puerta', 'El escudo', 'La puerta del refugio, con mirilla y una\naldaba que tiene su misma cara.'), ('dentro', 'El escudo por detrás', 'El farol siempre prendido y las marcas\nde cuánto crecían los cachorros.'),
                                   ('collar', 'La hombrera', 'Una cordillera nevada, al lado del\ncollar de lana roja que le tejieron.'), ('capa', 'La capa', 'La frazada del refugio, con su montaña,\nsu sol y la casita bordados.'), ('maza', 'La maza', 'Era el mazo con que tocaba la campana\npara avisar que venía la nieve.'), ('cinto', 'El cinto', 'Tejas del techo cosidas con lana, la\nllave de la casa y un hueso.'))): caja(o, I(n), M + (i % 4)*(w4 + S), y + (i//4)*(w4 + S), w4, w4, t, x, tt=32, tx=23)
    y += 2*(w4 + S); caja(o, I('noche'), M, y, W - 2*M, hh); q = o.crop((0, y, W, y + hh)); titulo(q, (M + 60, 130), 'SU SECRETO', F(100), g=6, sombra=10, ancla='lm'); o.paste(q, (0, y)); d = ImageDraw.Draw(o)
    d.multiline_text((M + 62, y + 214), 'Se cree una montaña, y las montañas\nno se mueven.\n\nUna avalancha se llevó el refugio que\ncuidaba. Solo quedó en pie la puerta, y\nél pasó la noche a oscuras bajo la nieve.\n\nDesde entonces, donde planta su puerta\nhay casa. No le teme a nada…\npero duerme con el farol prendido.', font=mo(36, 650), fill=(246, 249, 255), spacing=12, stroke_width=4, stroke_fill=(14, 20, 46)); y += hh + S
    for i, (n, t) in enumerate((('f_calma', 'Tranquilo'), ('f_contento', 'Contento'), ('f_enojo', 'Enojado'), ('f_ladra', 'Ladrando'), ('f_miedo', 'Con miedo'))): caja(o, I(n), M + i*(w5 + S), y, w5, h5, t, None, tt=30)
    y += h5 + S; tres((('mirilla', '¿Quién es?', 'Tocaron la aldaba. Él cree que detrás de la\npuerta no se le ve nada.'), ('solo', 'Sin nada puesto', 'Solo su pelo, sin dibujos en el pecho ni en la\npanza. La ropa se le pone y se le saca por partes.'), ('solo_e', 'Sin nada, por detrás', 'La melena hasta los hombros y la cola de su raza:\npelo largo que cae a un lado, dorado por debajo.'))); y += h3 + S
    def par(n, L):
        nonlocal y, d
        caja(o, I(n), M, y, W - 2*M, hh); d = ImageDraw.Draw(o)
        for f, t in L: d.text((M + int((W - 2*M)*f), y + hh - 34), t, font=mo(34, 800), fill=OR, anchor='mm', stroke_width=6, stroke_fill=(18, 24, 46))
        y += hh + S
    par('hoy', ((.355, 'El de hoy'), (.635, 'El boceto'))); par('pareja', ((.355, 'Maine Coon: 2,3 bloques'), (.640, 'Mastín: 2,3 bloques y más ancho')))
    y += M - S; o = o.crop((0, 0, W, y)); o.save(SAL + '/Mastin_tibetano_2_Lamina.jpg', quality=90); print(o.size)
def vivo():
    """El modelo de verdad, con las fotos de vivo.py."""
    W, M, S = 2400, 48, 24; o = Image.new('RGB', (W, 6000), NOCHE); I = lambda n: Image.open(D + 'v_' + n + '.png'); y = M; titulo(o, (W//2, y + 70), 'EL MASTÍN YA SE MUEVE', F(104), g=7, sombra=10); ImageDraw.Draw(o).text((W//2, y + 170), 'El modelo de verdad: 60 animaciones, y la ropa se pone y se saca por partes', font=mo(36, 600), fill=TX, anchor='mm'); y += 226
    for h, L in ((900, (('quieto', 'Quieto', 'Planta la puerta y deja el brazo encima.\nLa cara, de piedra; la cola lo delata.'), ('corre', 'Corriendo', 'La lengua afuera y la puerta en el brazo.\nMelena, cola y capa se mueven solas.'), ('espalda', 'Como lo ves al jugar', 'La cola nueva sale por la abertura de la capa,\ny el farol se mece detrás de la puerta.'))),
                 (640, (('portazo', 'Golpe de escudo', 'Mete el hombro y cierra la puerta.'), ('mazazo', 'Mazazo', 'De lo más alto, con todo el cuerpo.'), ('provocar', 'Provocar', 'Golpea el suelo tres veces y ladra.'), ('himalaya', 'Guardián del Himalaya', 'Clava la puerta y aúlla.'))),
                 (580, (('risa', 'Se ríe', None), ('triste', 'Le nieva solo a él', None), ('sacude', 'Se sacude la nieve', None), ('hueso', 'Su hueso secreto', None), ('mirilla', '¿Quién es?', None))),
                 (900, (('orgullo', 'Orgulloso', 'Después de ganar: la cumbre de la montaña.'), ('dormido', 'Dormido', 'Si lo dejan solo, se duerme abrazado al farol.'), ('desnudo', 'Sin nada puesto', 'Solo su pelo. Todo lo demás es equipo.')))):
        n = len(L); w = (W - 2*M - (n - 1)*S)//n; [caja(o, I(k), M + i*(w + S), y, w, h, t, x, tt=34 if n < 5 else 28, tx=25 if n < 4 else 22) for i, (k, t, x) in enumerate(L)]; y += h + S
    y += M - S; o = o.crop((0, 0, W, y)); o.save(SAL + '/Mastin_tibetano_7_Vivo.jpg', quality=90); print(o.size)
def ojos():
    """Los ojos de botón: la cara grande, la pantalla del juego donde se eligen (pantalla_ojos.png, con pruebas/mastin_tibetano.tscn PANTALLA=) y seis cosas que siente."""
    W, M, S = 2400, 48, 24; o = Image.new('RGB', (W, 7000), NOCHE); I = lambda n: Image.open(D + 'v_' + n + '.png'); y = M; titulo(o, (W//2, y + 70), 'OJOS DE BOTÓN', F(112), g=7, sombra=10); ImageDraw.Draw(o).text((W//2, y + 168), 'Trae puestos los de botón, los grandes, y cada jugador elige entre seis al personalizar', font=mo(36, 600), fill=TX, anchor='mm'); y += 224
    def fila(h, L, tt):
        nonlocal y
        n = len(L); w = (W - 2*M - (n - 1)*S)//n; [caja(o, I(k), M + i*(w + S), y, w, h, t, None, tt=tt) for i, (k, t) in enumerate(L)]; y += h + S
    fila(1000, (('o_cara', 'De frente'), ('o_medio', 'Serio, como siempre')), 42)
    if os.path.exists(D + 'pantalla_ojos.png'): q = Image.open(D + 'pantalla_ojos.png'); h = round((W - 2*M)*q.height/q.width); caja(o, q, M, y, W - 2*M, h); y += h + S
    fila(640, (('o_risa', 'Contento'), ('o_enojo', 'Enojado'), ('o_susto', 'Asustado')), 36); fila(640, (('o_triste', 'Triste'), ('o_carino', 'Con cariño'), ('o_dormido', 'Dormido')), 36)
    y += M - S; o = o.crop((0, 0, W, y)); o.save(SAL + '/Mastin_tibetano_8_Ojos.jpg', quality=91); print(o.size)
def clases():
    """Sus otras dos clases, con las fotos de clases.py."""
    W, M, S = 2400, 48, 24; o = Image.new('RGB', (W, 9000), NOCHE); I = lambda n: Image.open(D + 'k_' + n + '.png'); y = M; titulo(o, (W//2, y + 70), 'EL MASTÍN TIBETANO CAMBIA DE OFICIO', F(100), g=7, sombra=10); ImageDraw.Draw(o).text((W//2, y + 168), 'Es el mismo de siempre: cambian la ropa, las armas y la historia que cuentan.', font=mo(35, 600), fill=TX, anchor='mm'); y += 224
    w = (W - 2*M - S)//2; hh = 1240
    for i, (n, t, x) in enumerate((('b_heroe', 'BERSERKER', 'La avalancha le partió la puerta en dos.\nCon cada mitad se hizo un hacha.'), ('c_heroe', 'CHAMÁN', 'El viejo del refugio le enseñó a escuchar a la montaña.\nLleva su tótem y un pajarito que le hizo nido en la cabeza.'))): caja(o, I(n), M + i*(w + S), y, w, hh, t, x, tt=62, tx=33)
    y += hh + S
    def fila(h, L, tt, tx):
        nonlocal y
        n = len(L); w = (W - 2*M - (n - 1)*S)//n; [caja(o, I(k), M + i*(w + S), y, w, h, t, x, tt=tt, tx=tx) for i, (k, t, x) in enumerate(L)]; y += h + S
    fila(900, (('b_frente', 'Berserker, de frente', 'A pelo, con dos correas y la cadena\nde la puerta enrollada en el brazo.'), ('b_espalda', 'Como lo ves al jugar', 'De la frazada le quedó esto. No la\ncambia por nada.'), ('b_ataca', 'Peleando', 'Se tira encima con todo el peso.')), 34, 25)
    fila(640, (('b_hachas', 'Las dos mitades', 'Una se quedó con la mirilla;\nla otra, con las rayas de los cachorros.'), ('b_aldaba', 'La aldaba', 'Lo único que quedó entero.\nLa lleva en el pecho.'), ('b_hombro', 'Los clavos', 'Los de la puerta, para afuera.'), ('b_cuernos', 'Los cuernos', 'De yak, uno quebrado. Y en el\ncachete, la patita de un cachorro.')), 30, 22)
    fila(900, (('c_frente', 'Chamán, de frente', 'Se apoya en el tótem y no se apura.\nEl pajarito se asoma a mirar.'), ('c_espalda', 'Como lo ves al jugar', 'Un árbol, sus raíces y el río,\ntejidos en la manta.'), ('c_ataca', 'Escuchando la tierra', 'Le pide permiso, y la tierra agarra.')), 34, 25)
    fila(640, (('c_totem', 'El tótem', 'El oso duerme, la lechuza mira\ny el yak empuja.'), ('c_nido', 'El inquilino', 'Camina derecho para no despertarlo.'), ('c_manto', 'La manta', 'La misma frazada, en verde.'), ('c_tunica', 'La túnica', 'Los cerros con su nieve y, más abajo,\nel río.')), 30, 22)
    y += M - S; o = o.crop((0, 0, W, y)); o.save(SAL + '/Mastin_tibetano_12_Clases.jpg', quality=91); print(o.size)
def desnudo():
    """Sin armadura: al lado del Maine Coon, por los cuatro lados y en dos poses."""
    W, M, S = 2400, 48, 24; o = Image.new('RGB', (W, 6000), NOCHE); d = ImageDraw.Draw(o); I = lambda n: Image.open(D + n + '.png'); y = M
    titulo(o, (W//2, y + 74), 'MASTÍN TIBETANO, SIN ARMADURA', F(112), g=7, sombra=10); y += 172
    h = 1200; caja(o, I('d_par'), M, y, W - 2*M, h); d = ImageDraw.Draw(o); [d.text((M + int((W - 2*M)*f), y + h - 44), t, font=mo(46, 800), fill=OR, anchor='mm', stroke_width=7, stroke_fill=(18, 24, 46)) for f, t in ((.315, 'Maine Coon'), (.690, 'Mastín tibetano'))]; y += h + S
    w = (W - 2*M - 3*S)//4
    for i, (n, t) in enumerate((('d_frente', 'De frente'), ('d_34', 'Tres cuartos'), ('d_lado', 'De costado'), ('d_atras', 'Como lo ves al jugar'))): caja(o, I(n), M + i*(w + S), y, w, 800, t, None, tt=36)
    y += 800 + S; w = (W - 2*M - S)//2
    for i, (n, t, x) in enumerate((('d_sentado', 'Sentado y contento', 'Saluda con la lengua afuera y se le ven las almohadillas.'), ('d_ladra', 'El ladrido', 'Se le eriza la melena entera y retumba el valle.'))): caja(o, I(n), M + i*(w + S), y, w, 1010, t, x, tt=42, tx=31)
    y += 1010 + M; o = o.crop((0, 0, W, y)); o.save(SAL + '/Mastin_tibetano_4_Sin_armadura.jpg', quality=91); print(o.size)
def detalles():
    """De cerca, seis cosas suyas."""
    W, M, S = 2400, 48, 24; o = Image.new('RGB', (W, 4000), NOCHE); I = lambda n: Image.open(D + n + '.png'); y = M; w = (W - 2*M - 2*S)//3
    titulo(o, (W//2, y + 74), 'LOS DETALLES, DE CERCA', F(112), g=7, sombra=10); y += 172
    for i, (n, t, x) in enumerate((('x_cara', 'La cara', 'Ojos de botón, cejas de fuego, barbita\ny un lunar en cada mejilla.'), ('x_oreja', 'La oreja con muesca', 'Dice que se la mordió un oso.\nSe la apretó con su propia puerta.'), ('x_blanco', 'El mechón blanco', 'Le quedó de la noche de la avalancha.\nVa de la frente hasta la nuca.'),
                                   ('x_mano', 'Las manos', 'Guantes color fuego y almohadillas\ngordas, para sujetar bien la puerta.'), ('x_pata', 'Las patas', 'Anchas para la nieve, con una raya negra\nen cada dedo, como los de verdad.'), ('x_cola', 'La cola', 'Da una vuelta floja sobre el lomo y cae\npara un lado, dorada por debajo.'))): caja(o, I(n), M + (i % 3)*(w + S), y + (i//3)*(w + S), w, w, t, x, tt=40, tx=29)
    y += 2*w + S + M; o = o.crop((0, 0, W, y)); o.save(SAL + '/Mastin_tibetano_5_Detalles.jpg', quality=91); print(o.size)
def cola():
    """La cola de la raza, y por dónde sale de la capa."""
    W, M, S = 2400, 48, 24; o = Image.new('RGB', (W, 4000), NOCHE); I = lambda n: Image.open(D + n + '.png'); y = M; w = (W - 2*M - S)//2; h = 1010
    titulo(o, (W//2, y + 74), 'LA COLA NUEVA', F(118), g=7, sombra=10); y += 172
    for i, (n, t, x) in enumerate((('c_atras', 'Como la de la raza', 'Nace alta, da una vuelta floja sobre el lomo y cae para un lado.'), ('c_lado', 'De costado', 'Pelo larguísimo que chorrea, dorado por debajo. Ya no es un tubo.'), ('c_capa', 'Con la capa', 'La capa va abierta atrás y la cola sale por ahí. Nada se atraviesa.'), ('c_tajo', 'La abertura', 'Ribeteada en lana, con puntadas rojas y un botón de oro.'))): caja(o, I(n), M + (i % 2)*(w + S), y + (i//2)*(h + S), w, h, t, x, tt=42, tx=31)
    y += 2*h + S + M; o = o.crop((0, 0, W, y)); o.save(SAL + '/Mastin_tibetano_6_Cola.jpg', quality=91); print(o.size)
if len(sys.argv) < 3 or 'poster' in sys.argv: poster()
if len(sys.argv) < 3 or 'lamina' in sys.argv: lamina()
if len(sys.argv) < 3 or 'desnudo' in sys.argv: desnudo()
if len(sys.argv) < 3 or 'detalles' in sys.argv: detalles()
if len(sys.argv) < 3 or 'cola' in sys.argv: cola()
if len(sys.argv) < 3 or 'vivo' in sys.argv: vivo()
if 'clases' in sys.argv: clases()                              # las fotos: clases.py 1
if 'ojos' in sys.argv: ojos()                                  # las fotos: vivo.py horno.pkl 1 o_cara o_medio o_risa o_enojo o_susto o_triste o_carino o_dormido; la pantalla, PANTALLA=…/S/pantalla_ojos.png con pruebas/mastin_tibetano.tscn
