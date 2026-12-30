"""lamina.py carpeta_de_salida [poster] [lamina]: arma el póster y la lámina de la Angora con las fotos de poster.py y tomas.py. El armado es el de la lámina de él (angora_boceto/lamina.py)."""
import importlib.util, math, os, sys
import numpy as np
from PIL import Image, ImageDraw
import comun as CM
S = lambda n: os.path.join(CM.TMP, 'S', n + '.png'); SAL = sys.argv[1]; QUE = sys.argv[2:]
def _de_el():
    """Sus ayudas para escribir títulos y cajas, sin que arme la de él."""
    r = os.path.join(CM.HERR, 'angora_boceto', 'lamina.py'); t = open(r).read(); t = t[:t.index("\nif len(sys.argv) < 3")]; d = {'__name__': 'de_el', '__file__': r}; CM.S = S; exec(compile(t, r, 'exec'), d); return d
D_ = _de_el(); titulo, rayos, caja, F, mo, OR, TX = (D_[k] for k in ('titulo', 'rayos', 'caja', 'F', 'mo', 'OR', 'TX')); NOCHE, MARCO = (38, 15, 44), (214, 160, 104); BORDE = (64, 14, 58)
D_.update(NOCHE=NOCHE, MARCO=MARCO); ORO0, ORO1 = (255, 250, 230), (255, 186, 92); ROSA0, ROSA1 = (255, 255, 255), (255, 190, 214)
def caja_(o, im, *a, **k): caja(o, im, *a, **k)
def poster():
    im = Image.open(S('poster')).convert('RGB'); W, H = im.size; k = W/1600; im = rayos(im, W*.5, H*.33, Image.open(S('poster_mascara')).convert('L'), .16); a = np.asarray(im).astype(np.float32); y = np.linspace(0, 1, H, dtype=np.float32)[:, None, None]; x = np.linspace(-1, 1, W, dtype=np.float32)[None, :, None]
    a *= 1 - .62*np.clip((.25 - y)/.25, 0, 1)**.8; a *= 1 - .24*np.clip(np.abs(x) - .62, 0, 1)/.38; g = .84*np.clip((y - .885)/.115, 0, 1)**1.2; a = a*(1 - g) + np.array([44, 10, 48], np.float32)*g; im = Image.fromarray(a.clip(0, 255).astype('uint8'))
    titulo(im, (W//2, int(166*k)), 'ANGORA', F(int(262*k)), ORO0, ORO1, BORDE, g=int(12*k), sombra=int(20*k)); titulo(im, (W//2, int(352*k)), 'corazón de bailarina', F(int(96*k)), ROSA0, ROSA1, borde=(74, 18, 66), g=int(6*k), sombra=int(10*k), corte=0)
    d = ImageDraw.Draw(im); [d.text((int(W*f), H - int(112*k)), t, font=mo(int(42*k), 800), fill=OR, anchor='mm', stroke_width=int(5*k), stroke_fill=(54, 12, 50)) for f, t in ((.215, 'ARQUERA'), (.5, 'CLÉRIGA'), (.765, 'MAGA'))]; d.text((W//2, H - int(48*k)), 'BOCETO  ·  UNA GATA, TRES CLASES', font=mo(int(34*k), 650), fill=(255, 244, 250), anchor='mm'); im.save(SAL + '/Angora_ella_1_Poster.jpg', quality=93); print(im.size)
def lamina():
    W, M, G = 2400, 48, 24; o = Image.new('RGB', (W, 14600), NOCHE); I = lambda n: Image.open(S(n)); y = M; w3 = (W - 2*M - 2*G)//3; h3 = 960; w4 = (W - 2*M - 3*G)//4; w5 = (W - 2*M - 4*G)//5; h5 = 520; hh = 860
    titulo(o, (W//2, y + 74), 'ANGORA, CORAZÓN DE BAILARINA', F(116), ORO0, ORO1, BORDE, g=7, sombra=10); ImageDraw.Draw(o).text((W//2, y + 174), 'Mi boceto de la gata blanca y de sus tres clases', font=mo(37, 600), fill=TX, anchor='mm'); y += 230
    def tres(L):
        nonlocal y
        for i, (n, t, x) in enumerate(L): caja(o, I(n), M + i*(w3 + G), y, w3, h3, t, x, tt=36, tx=25)
        y += h3 + G
    def cuatro(L):
        nonlocal y
        for i, (n, t, x) in enumerate(L): caja(o, I(n), M + i*(w4 + G), y, w4, w4, t, x, tt=32, tx=23)
        y += w4 + G
    def cinta(t):
        nonlocal y
        d = ImageDraw.Draw(o); f = F(62); l = d.textlength(t, font=f); d.line((M, y + 44, W//2 - l/2 - 40, y + 44), fill=MARCO, width=3); d.line((W//2 + l/2 + 40, y + 44, W - M, y + 44), fill=MARCO, width=3); titulo(o, (W//2, y + 44), t, f, ORO0, ORO1, BORDE, g=4, sombra=6); y += 104
    def ancha(n, L):
        nonlocal y
        caja(o, I(n), M, y, W - 2*M, hh); d = ImageDraw.Draw(o); [d.text((M + int((W - 2*M)*f), y + hh - 36), t, font=mo(34, 800), fill=OR, anchor='mm', stroke_width=6, stroke_fill=(50, 10, 48)) for f, t in L]; y += hh + G
    def cuento(n, t, x):
        nonlocal y
        caja(o, I(n), M, y, W - 2*M, hh); q = o.crop((0, y, W, y + hh)); titulo(q, (M + 62, 140), t, F(100), ORO0, ORO1, BORDE, g=6, sombra=10, ancla='lm'); o.paste(q, (0, y)); ImageDraw.Draw(o).multiline_text((M + 64, y + 236), x, font=mo(39, 700), fill=(255, 250, 246), spacing=14, stroke_width=6, stroke_fill=(44, 14, 62)); y += hh + G
    cuento('historia', 'SU HISTORIA', 'Aprendió a bailar mirando a la\nmuñequita de una caja de música.\n\nUn día la caja enmudeció. Para que la\nmuñequita no se pusiera triste,\nella bailó en su lugar.\n\nDesde entonces lleva la llave en la\nespalda, y cada clase es un baile.')
    cinta('Sin nada puesto'); tres((('solo', 'De frente', 'El mismo pelaje del Maine Coon, en blanco nácar.\nCon cintura de bailarina y sin dibujos en el pecho.'), ('solo_e', 'Por detrás', 'El pelo de las caderas se le abre como un tutú, y\nla cola es una pluma de cisne.'), ('solo_r', 'La cara', 'Los ojos como los elegiste para él, con pestañas.\nUn moño, y dos mechones que se mueven.')))
    for i, (n, t) in enumerate((('c_serena', 'Serena'), ('c_contenta', 'Contenta'), ('c_escucha', '¿Oíste eso?'), ('c_suena', '¡Música!'), ('c_enojo', 'Enojada'))): caja(o, I(n), M + i*(w5 + G), y, w5, h5, t, None, tt=30)
    y += h5 + G; ancha('pelaje', ((.090, 'Maine Coon'), (.262, 'Él'), (.402, 'Ella'), (.592, 'Maine Coon'), (.762, 'Él'), (.918, 'Ella')))
    cinta('Sus tres clases'); tres((('cleriga', 'Clériga', 'La bailarina de la caja. Cura bailando, y su cayado\nes un carrusel con otra bailarina adentro.'), ('maga', 'Maga', 'El cisne y el pájaro de fuego. Un ala se le congela\ny la otra le arde, como sus ojos.'), ('arquera', 'Arquera', 'La ninfa del bosque. Un ruiseñor le hizo el nido en\nel moño, y no tuvo corazón para sacarlo.')))
    tres((('cleriga_e', 'Clériga, como la ves al jugar', 'La llave de cuerda gira cuando baila, y las cintas\ndel lazo se mueven solas.'), ('maga_e', 'Maga, como la ves al jugar', 'Las alas le cuelgan de los brazos y se abren\nenteras cuando lanza un hechizo.'), ('arquera_e', 'Arquera, como la ves al jugar', 'El carcaj es una zampoña: cada caña guarda una\nflecha, y cada flecha es una nota.')))
    cinta('Cuando pelea'); tres((('renace', 'Renacer', 'La llave se le enciende, se abre como alas de\nmariposa y le da cuerda al compañero caído.'), ('cisnes', 'Fuego, hielo y rayo', 'De un brazo le nace un ala de fuego, del otro una\nde hielo, y el rayo salta entre las dos.'), ('zampona', 'Flecha múltiple', 'La zampoña toca un acorde y sale una flecha por\ncada nota, con su pentagrama detrás.')))
    cinta('De cerca')
    cuatro((('d_tiara', 'La tiara', 'Oro, perlas y una estrella, justo\nentre las orejas.'), ('d_carrusel', 'El carrusel', 'Su cayado. Adentro baila una\nmuñequita igual a ella.'), ('d_llave', 'La llave', 'La misma en las tres clases, con\nun lazo y dos cintas largas.'), ('d_corpino', 'El corpiño', 'Raso azul, cinta rosada y un\ncamafeo en el cuello.')))
    cuatro((('d_sombrero', 'El sombrerito', 'De maga, a la medida del moño, con\nuna pluma de cada elemento.'), ('d_clave', 'El bastón', 'Una clave de sol, con un hielo\narriba y una brasa abajo.'), ('d_tutu', 'El tutú', 'De un lado escarcha, del otro\nllamas, y estrellitas en el medio.'), ('d_alas', 'Las alas', 'Plumas cosidas del hombro\na la muñeca.')))
    cuatro((('d_ruisenor', 'El ruiseñor', 'Le canta mientras apunta. En la\nfrente, la luna de las cazadoras.'), ('d_arpa', 'El arco', 'También es un arpa: entre tiro\ny tiro, le toca las cuerdas.'), ('d_zampona', 'La zampoña', 'Las cañas van de la más grave a\nla más aguda, con hojas y una flor.'), ('d_zapatillas', 'Las zapatillas', 'De punta, con las cintas cruzadas\npor la pierna.')))
    cuento('secreto', 'SU SECRETO', 'La caja sigue muda.\n\nLa música que todos oyen\nla tararea ella, bajito.\n\nNadie se atreve a decírselo.')
    cinta('Hoy y el boceto'); ancha('hoy', ((.090, 'Hoy'), (.230, 'Boceto'), (.405, 'Hoy'), (.555, 'Boceto'), (.745, 'Hoy'), (.900, 'Boceto'))); cinta('Al lado de los demás'); ancha('pareja', ((.105, 'Maine Coon: 2,3 bloques'), (.555, 'Los Angora, él y ella: 1,8 bloques con las orejas')))
    y += M - G; o = o.crop((0, 0, W, y)); o.save(SAL + '/Angora_ella_2_Lamina.jpg', quality=88); print(o.size)
if not QUE or 'poster' in QUE: poster()
if not QUE or 'lamina' in QUE: lamina()
