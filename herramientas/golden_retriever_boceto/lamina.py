"""lamina.py carpeta [poster] [quien] [clases]: arma el póster y las dos láminas del boceto con las fotos de tomas.py y poster.py."""
import sys, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops
import numpy as np
import orilla; foto = orilla.F; FU = os.path.join(os.path.dirname(foto.HERR), 'juego', 'fuentes', ''); D = foto.TMP + '/S/'; SAL = sys.argv[1]
F = lambda t: ImageFont.truetype(FU + 'Cardo-Bold.ttf', t)
def mo(t, w=600): f = ImageFont.truetype(FU + 'Montserrat.ttf', t); f.set_variation_by_axes([w]); return f
ORO, NOCHE, TX, OR, MARCO = ((255, 249, 214), (250, 186, 66), (20, 62, 52)), (14, 42, 42), (238, 248, 240), (255, 216, 116), (214, 172, 84)
def titulo(im, xy, txt, fu, c0=ORO[0], c1=ORO[1], borde=ORO[2], g=8, ancla='mm', sombra=14, corte=.30):
    W, H = im.size; m = Image.new('L', (W, H), 0); ImageDraw.Draw(m).text(xy, txt, font=fu, fill=255, anchor=ancla); b = Image.new('L', (W, H), 0); ImageDraw.Draw(b).text(xy, txt, font=fu, fill=255, anchor=ancla, stroke_width=g); s = b.filter(ImageFilter.GaussianBlur(sombra)); im.paste((8, 44, 44), (0, sombra//2), s.point(lambda v: int(v*.62))); im.paste(borde, (0, 0), b); y0, y1 = m.getbbox()[1], m.getbbox()[3]; gr = Image.new('RGB', (1, y1 - y0))
    for i in range(y1 - y0): t = max(0, (i/max(1, y1 - y0 - 1) - corte)/(1 - corte)); gr.putpixel((0, i), tuple(int(a*(1 - t) + q*t) for a, q in zip(c0, c1)))
    G = Image.new('RGB', (W, H)); G.paste(gr.resize((W, y1 - y0)), (0, y0)); im.paste(G, (0, 0), m)
def poster():
    im = Image.open(D + 'poster.png').convert('RGB'); W, H = im.size; a = np.asarray(im).astype(np.float32); y = np.linspace(0, 1, H, dtype=np.float32)[:, None, None]; a *= 1 - .16*np.clip((.18 - y)/.18, 0, 1) - .62*np.clip((y - .90)/.10, 0, 1); im = Image.fromarray(a.clip(0, 255).astype('uint8')); k = W/1600; t = 200
    while F(int(t*k)).getlength('GOLDEN RETRIEVER') > W - 130*k: t -= 2
    titulo(im, (W//2, int(150*k)), 'GOLDEN RETRIEVER', F(int(t*k)), g=int(10*k), sombra=int(18*k)); titulo(im, (W//2, int(292*k)), 'corazón de sol', F(int(92*k)), (255, 254, 244), (255, 232, 178), g=int(6*k), sombra=int(10*k), corte=0)
    ImageDraw.Draw(im).text((W//2, H - int(58*k)), 'EL SANADOR DE LOS PERROS  ·  BOCETO', font=mo(int(38*k), 700), fill=(248, 252, 240), anchor='mm'); im.save(SAL + '/Golden_Retriever_1_Poster.jpg', quality=93); print(im.size)
def caja(o, im, x, y, w, h, tit=None, txt=None, r=18, tt=30, tx=22):
    q = im.convert('RGB'); e = max(w/q.width, h/q.height); q = q.resize((round(q.width*e), round(q.height*e)), Image.LANCZOS) if abs(e - 1) > .002 else q; a, b = (q.width - w)//2, (q.height - h)//2; q = q.crop((a, b, a + w, b + h)); m = Image.new('L', (w, h), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, w - 1, h - 1), r, fill=255); o.paste(q, (x, y), m); d = ImageDraw.Draw(o)
    if tit:
        n = txt.count('\n') + 1 if txt else 0; hh = 24 + tt + 14 + n*(tx + 7) + 14; al = hh + 46; g = Image.new('L', (w, al), 0); gd = ImageDraw.Draw(g)
        for i in range(al): gd.line((0, i, w, i), fill=int(234*min(1, i/78)))
        gm = Image.new('L', (w, al), 0); ImageDraw.Draw(gm).rounded_rectangle((0, -60, w - 1, al - 1), r, fill=255); o.paste(Image.new('RGB', (w, al), (10, 36, 36)), (x, y + h - al), ImageChops.multiply(g, gm)); d.text((x + 24, y + h - hh + 6), tit, font=mo(tt, 800), fill=OR)
        if txt:
            for l in txt.split('\n'): assert mo(tx, 550).getlength(l) < w - 34, (l, mo(tx, 550).getlength(l), w - 34)
            d.multiline_text((x + 24, y + h - hh + 6 + tt + 12), txt, font=mo(tx, 550), fill=TX, spacing=6)
    d.rounded_rectangle((x, y, x + w - 1, y + h - 1), r, outline=MARCO, width=3)
W, M, S = 2400, 48, 24; I = lambda n: Image.open(D + n + '.png'); w3 = (W - 2*M - 2*S)//3; w4 = (W - 2*M - 3*S)//4; w5 = (W - 2*M - 4*S)//5
def fila(o, y, L, w, h, tt, tx):
    for i, (n, t, x) in enumerate(L): caja(o, I(n), M + i*(w + S), y, w, h, t, x, tt=tt, tx=tx)
    return y + h + S
def marcas(o, y, hh, L, t=34):
    d = ImageDraw.Draw(o); [d.text((M + int((W - 2*M)*f), y + hh - 32), s, font=mo(t, 800), fill=OR, anchor='mm', stroke_width=6, stroke_fill=(12, 44, 42)) for f, s in L]
def quien():
    o = Image.new('RGB', (W, 9000), NOCHE); d = ImageDraw.Draw(o); y = M; titulo(o, (W//2, y + 70), 'GOLDEN RETRIEVER, CORAZÓN DE SOL', F(108), g=7, sombra=10); d.text((W//2, y + 168), 'Mi boceto del sanador de los perros', font=mo(36, 600), fill=TX, anchor='mm'); y += 224
    y = fila(o, y, (('quieto', 'De frente', 'Dorado de verdad: pecho crema, lengua afuera\ny una corona de ramas que le brotó sola.'), ('lado', 'De lado', 'Hocico recto, orejas cortas pegadas a la mejilla\ny las plumas largas de la raza.'), ('espalda', 'Como lo ves al jugar', 'La nuca ondeada, el sol con su huella y una\ncola que casi no se queda quieta.')), w3, 960, 34, 25)
    y = fila(o, y, (('cara', 'La cara', 'Ojos de botón, negros y brillantes, y\nuna peca en la lengua.'), ('corona', 'La corona', 'Ramitas del mismo palo que el bastón, con\nuna bellota, una flor y una piedra del río.'), ('baston', 'El bastón', 'Es el primer palo que le tiraron. De tanto\ncuidarlo, le salieron hojas.'), ('bolsa', 'Las cosas perdidas', 'Un ovillo, una llave, un botón y una pluma:\na todo le está buscando el dueño.')), w4, w4, 32, 23)
    y = fila(o, y, (('capa', 'La capa', 'Un sol con su huella y, abajo, las olas del\nrío donde aprendió a nadar.'), ('calabaza', 'La calabaza', 'Agua del río, para el que llegue cansado.\nLa hebilla es otro sol.'), ('patas', 'Patas de nadador', 'Con membrana entre los dedos, como\nlos Golden de verdad.'), ('cola', 'La cola', 'Gruesa, con una bandera de plumas claras.\nNo sabe disimular: si está feliz, se nota.')), w4, w4, 32, 23)
    y = fila(o, y, (('f_calma', 'Tranquilo', 'Así anda casi siempre.'), ('f_contento', 'Contento', 'Cuando alguien vuelve.'), ('f_curioso', 'Curioso', 'Cuando oye un ruidito.'), ('f_preocupado', 'Preocupado', 'Cuando cae un amigo.'), ('f_decidido', 'Decidido', 'Cuando va a buscarlo.')), w5, 520, 30, 22)
    q = o.crop((0, y, W, y + 140)); titulo(q, (W//2, 66), 'CINCO OJOS PARA ELEGIR', F(86), g=6, sombra=10); o.paste(q, (0, y)); y += 140
    y = fila(o, y, (('e_grande', 'Grande', 'Los que trae puestos.'), ('e_chiquito', 'Chiquito', 'Como de peluche.'), ('e_ovalado', 'Ovalado', 'De dibujo animado.'), ('e_sol', 'Brillo de sol', 'Con un solcito adentro.'), ('e_clasico', 'Botón clásico', 'El primero de todos.')), w5, 520, 30, 22)
    hh = 860; caja(o, I('secreto'), M, y, W - 2*M, hh); q = o.crop((0, y, W, y + hh)); titulo(q, (M + 60, 130), 'SU SECRETO', F(100), g=6, sombra=10, ancla='lm'); o.paste(q, (0, y)); d = ImageDraw.Draw(o)
    d.multiline_text((M + 62, y + 214), 'Todo lo que se pierde, él lo trae de vuelta:\nun botón, una flecha o un amigo caído.\n\nEmpezó con un palo. Lo trajo corriendo\ny nadie se lo recibió.\n\nTodavía espera que se lo tiren de nuevo.', font=mo(37, 650), fill=(255, 254, 244), spacing=13, stroke_width=5, stroke_fill=(12, 58, 60)); y += hh + S
    y = fila(o, y, (('solo', 'Sin nada puesto', 'Solo su pelaje, sin objetos ni dibujos. La ropa\nse le pone y se le saca por partes.'), ('solo_e', 'Sin nada, por detrás', 'Espalda ancha, patas grandes y la cola libre:\nhay lugar de sobra para la ropa y las skins.'), ('juega', 'Cuando quiere jugar', 'Pecho al suelo y cola arriba. Así invita\na todos, también a los gatos.')), w3, 960, 34, 25)
    caja(o, I('pareja'), M, y, W - 2*M, hh); marcas(o, y, hh, ((.371, 'Maine Coon: 2,3 bloques'), (.632, 'Golden: 2,1 bloques'))); y += hh + S
    caja(o, I('hoy'), M, y, W - 2*M, hh); marcas(o, y, hh, ((.365, 'El de hoy'), (.632, 'El boceto'))); y += hh + M; o = o.crop((0, 0, W, y)); o.save(SAL + '/Golden_Retriever_2_Lamina.jpg', quality=90); print(o.size)
def clases():
    o = Image.new('RGB', (W, 9000), NOCHE); d = ImageDraw.Draw(o); y = M; titulo(o, (W//2, y + 70), 'SUS TRES CLASES', F(118), g=7, sombra=10); d.text((W//2, y + 168), 'El mismo Golden Retriever: uno sana, otro protege y otro sigue el rastro', font=mo(36, 600), fill=TX, anchor='mm'); y += 224
    y = fila(o, y, (('c_ch', 'Chamán', 'La suya. Sana con el agua del río y con el\nbastón que le brotó.'), ('c_ch_e', 'Chamán, de espaldas', 'Hojas sobre los hombros, el sol en la capa\ny la cola siempre afuera.'), ('sana', 'Cuando sana', 'Levanta el bastón y el pasto se llena de\npatitas verdes.')), w3, 900, 34, 25)
    y = fila(o, y, (('c_gu', 'Guardián', 'El salvavidas del río: coraza azul, conchas en\nlos hombros y una ola en el casco.'), ('c_gu_e', 'Guardián, de espaldas', 'Su capa es una toalla a rayas, porque siempre\nsale mojado.'), ('aguanta', 'Cuando protege', 'Pone el escudo entre el golpe y el amigo\nque está detrás.')), w3, 900, 34, 25)
    y = fila(o, y, (('g_casco', 'El casco', 'Deja las orejas afuera, para oír al que\npide ayuda.'), ('g_escudo', 'El escudo', 'Es una tabla de rescate: flota y tiene\ncuerdas para agarrarse.'), ('g_lanza', 'La lanza', 'Lleva dos flotadores, por si se le cae\nal agua.'), ('g_toalla', 'Las conchas', 'Las encontró en el fondo del río y nunca\napareció el dueño.')), w4, w4, 32, 23)
    y = fila(o, y, (('c_ra', 'Rastreador', 'Cuero, verde musgo y el pañuelo rojo que no\npuede faltarle a un Golden.'), ('c_ra_e', 'Rastreador, de espaldas', 'La cama enrollada, la mochila y un catalejo\npara mirar lejos.'), ('apunta', 'Cuando apunta', 'Dispara, y después va corriendo a buscar\nla bala.')), w3, 900, 34, 25)
    y = fila(o, y, (('r_cara', 'El sombrero', 'Con dos plumas que encontró y que nadie\nha reclamado.'), ('r_pato', 'El pato de madera', 'Lo sacó del agua creyendo que se ahogaba.\nQuedaron amigos.'), ('r_escopeta', 'La escopeta', 'Dos cañones, culata de nogal y una\ncinta roja.'), ('r_mochila', 'La mochila', 'Ahí va guardando todo lo que encuentra\npor el camino.')), w4, w4, 32, 23)
    q = o.crop((0, y, W, y + 150)); titulo(q, (W//2, 74), 'LAS CUATRO RAREZAS', F(92), g=6, sombra=10); o.paste(q, (0, y)); y += 150
    for n in ('z_ch', 'z_gu', 'z_ra'): caja(o, I(n), M, y, W - 2*M, 760); marcas(o, y, 760, ((.192, 'Normal'), (.397, 'Superior'), (.603, 'Épico'), (.808, 'Legendario'))); y += 760 + S
    o = o.crop((0, 0, W, y - S + M)); o.save(SAL + '/Golden_Retriever_3_Sus_tres_clases.jpg', quality=90); print(o.size)
for n, f in (('poster', poster), ('quien', quien), ('clases', clases)):
    if len(sys.argv) < 3 or n in sys.argv: f()
